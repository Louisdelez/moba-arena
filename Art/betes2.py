"""Montures, porteurs et creatures des nouveaux champions (SM_C_...).  Avant = +X, gauche = +Y, pieds a z=0, centimetres du jeu.

Croquis (couleurs a plat) :   pool.ps1 -Max 1 'betes2:k_monture'                -> dossier d'essai (variable ATBETES2) K_SM_C_Monture.png
Version peinte, exportee :    pool.ps1 -Max 1 -Timeout 3400 'betes2:monture rig=monture'
Squelettes et mouvements :    Art/betes2_rig.py          Fiche : Art/betes2.md
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import betes2_rig                                              # ajoute ses etiquettes a la liste commune
import monstres_val as MV
import compagnons as CP
from monstres_val import *

ESSAIS = os.environ.get("ATBETES2") or CP.PREVIEW
CP.croquis_.__defaults__ = (CP.croquis_.__defaults__[0], int(os.environ.get("ATPX", 620)))


# ------------------------------------------------------------------ Outils
def grad(v, D, P):
    e = np.eye(3) * v.h * .8
    return unit(np.stack([v.at(D, P + e[i]) - v.at(D, P - e[i]) for i in range(3)], 1))


def colle(v, D, P, off=0.0, n=10):
    """Ramene des points proches sur la surface D = off : (points, normales)."""
    P = np.asarray(P, float).copy()
    for _ in range(n):
        P = P - grad(v, D, P) * (v.at(D, P) - off)[:, None]
    return P, grad(v, D, P)


def anneau(v, D, c, axe, n=24, off=0.0, far=40, a0=0.0, a1=TAU, haut=(0, 0, 1)):
    """Points d'une ceinture autour de l'axe : (points, normales radiales). Ferme si a1 - a0 = un tour (le dernier point n'est pas repete)."""
    d = unit(np.asarray(axe, float))
    u = unit(np.asarray(haut, float) - d * (np.asarray(haut, float) @ d))
    w = np.cross(d, u)
    a = np.linspace(a0, a1, n, endpoint=abs(a1 - a0 - TAU) > 1e-6)
    R = u[None] * np.cos(a)[:, None] + w[None] * np.sin(a)[:, None]
    t = np.arange(0, far, v.h * .5)
    P = []
    for r in R:
        f = v.at(D, np.asarray(c, float) + r * t[:, None]) - off
        k = np.where(f > 0)[0]
        P.append(np.asarray(c, float) + r * t[k[0] if len(k) else -1])
    return np.array(P), R


def dehors_(v, D, c, axe, n=24, off=0.0, far=30, haut=(0, 0, 1)):
    """Ceinture posee sur l'exterieur d'un volume creux : (points, normales radiales)."""
    d = unit(np.asarray(axe, float))
    u = unit(np.asarray(haut, float) - d * (np.asarray(haut, float) @ d))
    a = np.arange(n) * TAU / n
    R = u[None] * np.cos(a)[:, None] + np.cross(d, u)[None] * np.sin(a)[:, None]
    t = np.arange(0, far, v.h * .4)
    P = []
    for r in R:
        k = np.where(v.at(D, np.asarray(c, float) + r * t[:, None]) < off)[0]
        P.append(np.asarray(c, float) + r * t[k[-1] if len(k) else len(t) // 3])
    return np.array(P), R


def sangle(X, N, w, e, mat, c=None, ferme=False, angle=40, bas=.15):
    """Laniere plate : X ligne, N dehors, w demi-largeur, e epaisseur (nombres ou listes)."""
    X, N = np.asarray(X, float), np.broadcast_to(np.asarray(N, float), np.shape(X))
    n = len(X)
    T_ = np.roll(X, -1, 0) - np.roll(X, 1, 0) if ferme else np.gradient(X, axis=0)
    T_ = unit(T_)
    S_ = unit(np.cross(T_, N))
    N = unit(np.cross(S_, T_))
    w, e = (np.broadcast_to(np.asarray(q, float), (n,))[:, None] for q in (w, e))
    V = np.stack([X - S_ * w - N * e * bas, X + S_ * w - N * e * bas, X + S_ * w * .92 + N * e, X - S_ * w * .92 + N * e], 1).reshape(-1, 3)
    m = n if ferme else n - 1
    F = [(i * 4 + k, i * 4 + (k + 1) % 4, ((i + 1) % n) * 4 + (k + 1) % 4, ((i + 1) % n) * 4 + k) for i in range(m) for k in range(4)]
    if not ferme:
        F += [(3, 2, 1, 0), tuple(n * 4 - 4 + k for k in range(4))]
    o = mesh("sangle", V, F, M[mat])
    bpy_normales(o)
    if c is not None:
        teint(o, c)
    return net(o, angle)


def points_(X, N, pas, L, r, mat="fil_or", seg=4, biais=.18, seed=1, ferme=False, haut=.9):
    """Points de couture en travers d'une ligne."""
    X, N = np.asarray(X, float), np.asarray(N, float)
    if ferme:
        X, N = np.concatenate([X, X[:1]]), np.concatenate([N, N[:1]])
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]
    n = max(2, int(round(s[-1] / pas)))
    k = (np.arange(n) + .5) / n * s[-1]
    f = lambda A, q: np.stack([np.interp(q, s, A[:, i]) for i in range(3)], 1)
    C_, M_ = f(X, k), unit(f(N, k))
    T_ = unit(f(X, np.minimum(k + .6, s[-1])) - f(X, np.maximum(k - .6, 0)))
    g = np.random.default_rng(seed)
    D = unit(np.cross(T_, M_)) + T_ * (biais + g.normal(0, .16, n))[:, None]
    return poignees(C_, D, M_, L * g.uniform(.8, 1.25, n), r, mat, haut, seg)


def rapiece(v, D, c, n, a, coins, mat, robe, seed=1, nu=7, nv=5, ep=1.0, pas=4.2, L=2.1, r=.6, fil="fil_or", charniere=None, far=26, onde=.10):
    """Piece rapportee : quadrilatere irregulier tire sur la peau, bord effiloche, cousu tout autour.
    coins : quatre (a, b) en cm dans le plan tangent, dans l'ordre. charniere : cote (0 a 3) qui reste cousu quand le pan s'ouvre."""
    c, n = np.asarray(c, float), unit(np.asarray(n, float))
    a = unit(np.asarray(a, float) - n * (np.asarray(a, float) @ n))
    b = np.cross(n, a)
    K = np.asarray(coins, float)
    g = np.random.default_rng(seed)
    n1, m1 = 9, 11
    vv, uu = np.meshgrid(np.linspace(0, 1, n1), np.linspace(0, 1, m1), indexing="ij")
    Q = ((1 - vv) * (1 - uu))[..., None] * K[0] + ((1 - vv) * uu)[..., None] * K[1] + (vv * uu)[..., None] * K[2] + (vv * (1 - uu))[..., None] * K[3]
    t = float(np.linalg.norm(K[1] - K[3]))
    Q = Q + np.stack([fbm(np.stack([uu.ravel() * 2.3, vv.ravel() * 2.3, 0 * uu.ravel() + seed + 5 * i], 1), 2, seed + i).reshape(n1, m1) for i in range(2)], 2) * t * onde
    P = c + Q[..., :1] * a + Q[..., 1:] * b
    G = v.onto(D, P.reshape(-1, 3), n, .35, far).reshape(n1, m1, 3).astype(float)
    q = coque(G, mat, None, tuple(c - n * 40), ep, .8, .1, .12, -.4, nu, nv, False, (1, 1, 1, 1), False, angle=34)
    V = getV(q).astype(float)
    bord = np.concatenate([G[0], G[1:, -1], G[-1, ::-1][1:], G[::-1, 0][1:-1]])
    d = np.min(np.linalg.norm(V[:, None] - bord[None], axis=2), 1)

    def f(P_, N_):
        C = np.asarray(robe(P_, N_) if callable(robe) else np.broadcast_to(np.asarray(robe, float), (len(P_), 3)), float)
        return C * (1 + .30 * fbm(P_ / 5 + seed, 3, seed))[:, None] * (1.12 - .55 * sstep(2.2, .2, d))[:, None]
    teint(q, f)
    if charniere is not None:
        h = [G[0], G[:, -1], G[-1], G[:, 0]][charniere]
        k = np.min(np.linalg.norm(V[:, None] - h[None], axis=2), 1)
        set_col(q, "tt", (k / max(k.max(), 1e-6)).astype(np.float32))
    N = grad(v, D, bord)
    s = points_(bord + N * ep * .9, N, pas, L, r, fil, seed=seed, ferme=True)
    if charniere is not None:
        P_ = getV(s).astype(float)
        i = ((P_[:, None] - V[None]) ** 2).sum(2).argmin(1)
        w = get_col(q, "tt")[i, 0].reshape(-1, 16).mean(1)     # chaque point de fil suit le bord ou il est pique
        set_col(s, "tt", np.repeat(w, 16).astype(np.float32))
    return [fige(q), fige(s)]


def bouge(L, r, c, e=1.0):
    """Place des pieces etiquetees modelees a part."""
    for q in L:
        A_ = get_col(q, "anim")
        pose_(q, r, c, e)
        set_col(q, "anim", A_)
    return L


def matrice(r, c, e=1.0):
    R = rot(*r)
    return lambda P: np.asarray(P, float) * e @ R.T + np.asarray(c, float)


def fils():
    """Le fil d'or de la Tisseuse, et les matieres communes a toutes les betes de ce fichier."""
    mk("fil_or", (.400, .225, .060), .42, .7, lo=.55, hi=1.6, edge=1.2, ao=3, genre=None, cool=0)


# ================================================================== 1. Monture : le cerf recousu
MON = dict(EP=(40, 13.5, 122), CO=(26, 15.5, 95), CA=(35, 15.5, 51), BO=(33, 15.5, 15), HA=(-56, 12.5, 122), GE=(-38, 17, 89), JR=(-73, 15.5, 57), CH=(-66, 15.5, 15))
MON_TETE = ((0, 27, 0), (87, 0, 213), 1.06)


def monture():
    reset()
    commun()
    fils()
    PS.GR["degats"] = .6
    peinte("peint_poil", .90, streak=(.4, 1, 1), edge=.8, bump=.6, bump_scale=.6, ao=14, lo=.60, hi=1.22, genre=None)
    peinte("peint_peau", .62, edge=.9, ao=6, bump=.6, bump_scale=.6, lo=.6, hi=1.2, genre=None)
    peinte("peint_etoffe", .92, edge=.9, ao=8, bump=.5, bump_scale=1.0, streak=(1, .5, .35), lo=.55, hi=1.25, genre="tissu")
    peinte("peint_cuir", .62, edge=1.5, ao=9, bump=.5, bump_scale=.6, lo=.50, hi=1.35, genre="cuir")
    peinte("peint_tapis", .92, team=1, edge=1.0, ao=9, bump=.45, bump_scale=1.0, streak=(.35, 1, 1), lo=.55, hi=1.3, genre="tissu", cool=0)
    peinte("peint_corne", .52, edge=1.2, ao=7, bump=.6, streak=(1, 1, .5), lo=.55, hi=1.25, genre="bois")
    peinte("peint_bois", .86, edge=1.3, ao=8, bump=.9, bump_scale=.5, streak=(1, 1, .3), lo=.5, hi=1.3, genre="bois")
    peinte("peint_paille", .85, edge=.7, ao=5, bump=.3, genre=None)
    lueur("verre", (.055, .330, .270), .16, lo=.3, hi=1.8, scale=.2, grain=.5)
    o = []
    g = np.random.default_rng(61)
    gris, somb, clair, roux = np.array((.158, .134, .108)), np.array((.052, .043, .038)), np.array((.330, .288, .222)), np.array((.170, .092, .054))
    cu0, cu1 = np.array((.085, .046, .026)), np.array((.190, .110, .060))
    EP, CO, CA, BO, HA, GE, JR, CH = (np.array(MON[k], float) for k in ("EP", "CO", "CA", "BO", "HA", "GE", "JR", "CH"))
    COU = [(44, 0, 132), (64, 0, 160), (77, 0, 188), (85, 0, 209)]
    # ---- corps : grand, maigre, les cotes a fleur de peau
    L = [(ell3((34, 0, 121), (33, 20.5, 29)), 0), (ell3((47, 0, 106), (19, 14, 19)), 10), (limb3([(30, 0, 122), (0, 0, 120), (-32, 0, 124), (-58, 0, 127)], [24.5, 24.5, 20.0, 19.5]), 10), (ell3((29, 0, 141), (19, 7.5, 9.5)), 9),
         (ell3((-58, 0, 127), (24, 18, 22.5)), 10), (miy(ell3((-53, 12.0, 106), (18.5, 8.5, 27), rot(0, -18, 0))), 8), (miy(ell3((38, 13.0, 116), (15, 8.0, 26), rot(0, 16, 0))), 8),
         (limb3(COU, [24.0, 19.0, 15.0, 12.0], None, ((0, 1, 0), .82)), 12), (limb3([(-78, 0, 136), (-88, 0, 128), (-93, 0, 116)], [5.0, 4.0, 1.8]), 5),
         (miy(limb3([EP, CO], [11, 7.6])), 6), (miy(limb3([CO, (CO + CA) / 2 + (0, .4, 0), CA], [7.6, 5.8, 4.9])), 4), (miy(ell3(tuple(CA + (.6, 0, 0)), (5.4, 5.0, 6.4))), 2), (miy(limb3([CA, BO], [4.1, 3.6])), 2), (miy(ell3(tuple(BO), (4.6, 4.3, 4.8))), 2),
         (miy(limb3([HA, GE], [14, 9.4])), 8), (miy(limb3([GE, (GE + JR) / 2 + (-1, 0, -1), JR], [9.4, 5.8, 4.7])), 4), (miy(ell3(tuple(JR + (-1.5, 0, 1.5)), (5.0, 4.3, 7.0))), 2), (miy(limb3([JR, CH], [4.4, 3.6])), 2), (miy(ell3(tuple(CH), (4.6, 4.3, 4.8))), 2)]
    for x, z in ((-70, 147), (-56, 149.5), (-42, 147.0), (-28, 144.5)):          # l'echine perce
        L.append((ell3((x, 0, z), (5.0, 2.6, 3.4)), 3))
    v = fonds(L, 1.25, 6)
    D = ronge(v.D, v, 1.0, 13, 3, .9)
    corps = v.mesh(D, M["peint_poil"], 3600, 1)
    P, N = getV(corps).astype(float), getN(corps).astype(float)
    x, y, z = P.T
    fl = sstep(7, 14, np.abs(y)) * sstep(-34, -22, x) * sstep(24, 12, x) * sstep(98, 106, z) * sstep(143, 134, z)
    setV(corps, P + N * (fl * 1.1 * np.sin((x + .35 * (z - 118)) / 7.2 * TAU))[:, None])
    fige(tailler(corps, 5.0, .32, 26, 3))
    COUT = np.array((71.0, 0, 176))                            # la tete vient d'un autre cerf : couture autour du cou
    AXC = unit(np.array((.42, 0, .90)))

    def robe(P, N):
        x, y, z = P.T
        c = mel(gris, somb, sstep(.0, .30, fbm(P * (1, 1, .6) / 15, 3, 4)) * .55)
        c = mel(c, clair, sstep(-.1, -.7, N[:, 2]) * sstep(84, 98, z) * .55 + gs(P * (1, 0, 1), (-84, 0, 124), (10, 9, 16)) * .9)          # ventre et croupe pales
        c = mel(c, somb, sstep(138, 150, z) * (x < 40) * .75 + sstep(58, 30, z) * .75)      # raie du dos, bas des pattes
        q = (P - COUT) @ AXC
        c = mel(c, mel(roux, somb, sstep(-.05, .3, fbm(P / 11 + 7, 3, 8)) * .6), sstep(-1.0, 1.0, q + 2.5 * fbm(P / 7, 2, 3)) * (x > 40))
        k = (y < 0) * (x > 5) * (x < 60)                       # l'avant-main droite : un cuir roux greffe
        c = mel(c, roux * 1.25, k * sstep(54, 51, z) * .9)
        c = mel(c, np.array((.150, .085, .078)), sstep(.80, .92, fbm(P * (1, .4, .4) / 13 + 11, 2, 31, ridged=True)) * .45)      # pelades
        return c * (1 + .20 * fbm(P / 5, 2, 3))[:, None]
    o.append(teint(corps, robe))

    def partie(P):
        x, y, z = np.asarray(P, float).T
        a = np.abs(y)
        g_ = np.full(len(P), "", object)
        br = (z < 100 + .3 * (x - 26)) & (x > 6) & (a > 6)
        ja = (z < np.where(x < -62, 108 + (x + 62) * .5, 100 - .55 * (x + 50))) & (x < -22) & (a > 6)
        for q, k in ((br, "BR"), (ja, "JA")):
            g_[q & (y > 0)], g_[q & (y < 0)] = k + "G", k + "D"
        g_[(x < -79) & (a < 8) & (z > 108)] = "QUEUE"
        return g_
    eti(corps, partie)
    # ---- sabots fendus
    for c0, nm in ((BO, "BR"), (CH, "JA")):
        for s in (1, -1):
            for dy in (-2.9, 2.9):
                q = bloc_((c0[0] + 4.4, s * c0[1] + dy, 4.7), (7.0, 2.7, 4.7), int(80 + c0[0] + dy + 3 * s), (.060, .050, .042), 90, (0, 0, dy * 1.6), .45, 2, "peint_corne", .05, lambda P, N, C: mel(C, clair * .8, sstep(5, 9.4, P[:, 2]) * .55), .10, 0)
                Q = getV(q)
                Q[:, 0] -= (Q[:, 2] - 4) * .55
                Q[:, 2] = np.maximum(Q[:, 2], .05)
                setV(q, Q)
                o.append(eti(net(q, 34), nm + ("G" if s > 0 else "D")))
    # ---- poil : rude, plus long au poitrail, au cou, aux cuisses ; rien sous la selle
    def surf(x, ph, off=0.0, z0=121.0):
        """Point de la peau a la station x, angle ph (0 dessus, + gauche)."""
        d = np.array((0, math.sin(ph), math.cos(ph)))
        r = np.linspace(8, 60, 160)
        Q = np.array((x, 0, z0)) + r[:, None] * d
        k = np.where(v.at(D, Q) > 0)[0]
        return Q[k[0] if len(k) else -1] + d * off, d

    def sens(P, N):
        x, y, z = P.T
        d = np.stack([-1.0 + 0 * x, np.sign(y) * .10, -.55 + 0 * x], 1)
        d = d + (np.array((-.25, 0, -1.0)) - d) * sstep(98, 84, z)[:, None]
        d = d + (np.array((-.55, 0, -.85)) - d) * (sstep(46, 60, x) * sstep(130, 142, z))[:, None]
        return d + (np.array((-.45, 0, -.95)) - d) * sstep(-74, -80, x)[:, None]

    def ou(P):
        x, y, z = P.T
        a = np.abs(y)
        sous = (x > -45) & (x < 25) & (z > 98)                 # le tapis
        cou = (x > 42) * (z > 118)
        nu = np.ones(len(P))                                   # le poil laisse voir les pieces rapportees
        for c, r in (((-60, 13, 140), 13), ((-62, -14, 136), 13), ((40, 19, 122), 13), ((43, -18, 126), 13), ((-50, 19, 104), 10), ((62, 14, 150), 9), ((70, -12, 162), 8)):
            nu *= np.linalg.norm(P - np.array(c), axis=1) > r
        return nu * (~sous) * (z > 62) * np.where(z < 92, .45, 1.0) * (1 + 1.1 * cou * (z < 172) + 1.2 * (x < -76))
    lo = lambda P: 9.5 + 11.0 * sstep(40, 58, P[:, 0]) * sstep(178, 150, P[:, 2]) * sstep(96, 110, P[:, 2]) + 5 * sstep(-74, -82, P[:, 0]) - 3.0 * sstep(96, 82, P[:, 2])
    o.append(eti(fige(meches(corps, 478, 6.0, sens, lo, lambda P: 2.0 + .5 * (P[:, 0] > 44), ou, 6, robe, c0=.80, c1=1.45, lift=.20, arc=.22)), partie))
    # ---- coutures d'or : le cou, la patte greffee, l'epaule, l'echine
    X, N = anneau(v, D, COUT, AXC, 26, .3)
    o.append(eti(points_(X, N, 3.7, 3.0, .62, seed=2, ferme=True), ""))
    X, N = anneau(v, D, CA * (1, -1, 1) + (.4, 0, 2), (.05, 0, 1), 12, .2, 14)
    o.append(eti(points_(X, N, 2.9, 1.9, .42, seed=3, ferme=True), "BRD"))
    X, N = anneau(v, D, (GE * .35 + JR * .65), JR - GE, 12, .2, 14)
    o.append(eti(points_(X, N, 3.2, 1.9, .42, seed=5, ferme=True), "JAG"))
    # ---- pieces rapportees, cousues ; quatre peuvent s'ouvrir (Pan1 a Pan4)
    lin, bure, prune, cu = np.array((.300, .250, .175)), np.array((.115, .088, .064)), np.array((.120, .038, .048)), cu1
    raies = lambda c, d, p: (lambda P, N: mel(c, d, sstep(.2, .6, np.sin((P @ np.array(p)) * 1.0))))
    PI_ = [((-60, 13, 140), (-.15, .62, .78), (1, 0, 0), [(-13, -9), (12, -11), (15, 8), (-10, 11)], "peint_etoffe", raies(prune, prune * .45, (.9, .5, 0)), 11, "PAN1", 0),
           ((-62, -14, 136), (-.10, -.72, .69), (1, .1, 0), [(-15, -10), (10, -8), (13, 10), (-9, 8)], "peint_cuir", lambda P, N: mel(cu, cu0, sstep(-.1, .3, fbm(P / 6, 3, 4))), 12, "PAN2", 2),
           ((40, 19, 122), (.10, 1, .12), (1, 0, .25), [(-9, -15), (10, -11), (8, 14), (-11, 12)], "peint_cuir", lambda P, N: mel(cu * 1.2, cu0, sstep(-.1, .3, fbm(P / 6 + 3, 3, 4))), 13, "PAN3", 2),
           ((43, -18, 126), (.15, -1, .20), (1, 0, .1), [(-10, -13), (9, -15), (12, 10), (-9, 13)], "peint_etoffe", raies(lin, bure, (0, 0, 1.3)), 14, "PAN4", 0),
           ((-50, 19, 104), (0, 1, .05), (0, 0, 1), [(-13, -8), (11, -9), (13, 7), (-10, 9)], "peint_etoffe", lin * .8, 15, "", None),
           ((62, 12, 150), (.0, 1, .25), (.5, 0, .85), [(-10, -8), (11, -6), (9, 8), (-12, 7)], "peint_etoffe", raies(bure * 1.3, bure * .7, (1.1, 0, .3)), 16, "", None),
           ((70, -11, 162), (.05, -1, .22), (.45, 0, .9), [(-8, -6), (9, -7), (8, 6), (-9, 8)], "peint_cuir", cu * .8, 17, "", None)]
    for c, n, a, K, mat, rb, sd, nm, ch in PI_:
        for q in rapiece(v, D, c, n, a, K, mat, rb, sd, 5, 4, 1.0, 7.0, 2.8, .64, charniere=ch):
            o.append(eti(q, nm))
    # la bourre sort par les coutures
    for c, n, k, nm in (((52, 17, 133), (.4, .9, .5), 9, ""), ((-44, -18, 122), (.4, -.9, .3), 8, ""), ((66, 2, 178), (-.6, .3, .6), 7, "")):
        p, q = colle(v, D, [c], .2)
        o.append(eti(brins(p + g.normal(0, 1.0, (k, 3)), q + g.normal(0, .55, (k, 3)), g.uniform(6, 13, k), g.uniform(.35, .6, k), (.230, .170, .070), (.480, .380, .190), "peint_paille", .35, 4, 3, .5), nm))
    # ---- tapis teinte, aux couleurs de l'equipe
    lb = lambda u, s: 2.6 * np.sin(u * 31 + s) + 2.0 * np.sin(u * 13 + 2 * s)
    n1, m1 = 11, 21
    G = np.zeros((n1, m1, 3))
    for i, t in enumerate(np.linspace(0, 1, n1)):
        for k, u in enumerate(np.linspace(-1, 1, m1)):
            ph = u * (1.72 + .24 * t ** 2)
            G[i, k] = surf(24 - 68 * t - 5 * abs(u) ** 3 * (t > .5), ph, 1.5 + .7 * abs(math.sin(ph * 4 + t * 5)) * abs(u))[0]
    G[..., 0] = flou_(G[..., 0]); G[..., 2] = flou_(G[..., 2]); G[..., 1] = flou_(G[..., 1])
    q = coque(G, "peint_tapis", None, (-10, 0, 120), 1.1, .8, .1, .12, 0, 22, 9, False, (1, 1, 1, 1), True, angle=36)
    ph_ = lambda P: np.abs(np.arctan2(P[:, 1], P[:, 2] - 121))

    def tapis(P, N):
        x = P[:, 0]
        a = ph_(P)
        t = (24 - x) / 68
        c = np.full(len(P), .33)
        c = c * (1 + .5 * fbm(P / 9, 3, 5)) * (1 - .35 * sstep(1.2, 1.9, a))
        return np.clip(c, .05, .85)[:, None] * np.ones(3)
    o.append(eti(fige(teint(q, tapis)), "TAPIS"))
    ou_ = lambda t, u, off: surf(24 - 68 * t - 5 * abs(u) ** 3 * (t > .5), u * (1.72 + .24 * t ** 2), off)
    for s in (1, -1):                                          # galon et losanges rapportes
        X, N = zip(*[ou_(t, s * .93, 3.3) for t in np.linspace(.03, .97, 12)])
        o.append(eti(sangle(X, N, 1.9, .5, "peint_tapis", (.10, .10, .10)), "TAPIS"))
        for t in (.60, .74, .88):
            for u, k in ((.50, 1.0), (.71, .8)):
                p, n = ou_(t + .0 * u, s * u, 3.1)
                p2, _ = ou_(t + .03, s * u, 3.1)
                p3, _ = ou_(t, s * (u + .06), 3.1)
                a, b = unit(p2 - p), unit(p3 - p)
                n = unit(np.cross(a, b))
                n = n * np.sign(n @ (p - (0, 0, 118)))
                V = np.array([p + a * 3.6 * k, p + b * 4.8 * k, p - a * 3.6 * k, p - b * 4.8 * k, p + n * 1.3])
                q = mesh("sangle", V - n * .5, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], M["peint_tapis"])
                bpy_normales(q)
                o.append(eti(net(teint(q, (.80, .80, .80)), 20), "TAPIS"))
    X, N = zip(*[ou_(.955, u, 3.3) for u in np.linspace(-.9, .9, 19)])
    o.append(eti(sangle(X, N, 1.7, .5, "peint_tapis", (.10, .10, .10)), "TAPIS"))
    Pf, Df = [], []
    for s in (1, -1):
        for t in np.linspace(.04, .98, 26):
            p, d = surf(24 - 68 * t - 5 * (t > .5), s * (1.72 + .24 * t * t), 2.0)
            Pf.append(p)
            Df.append((g.normal(0, .12), s * .18, -1))
    o.append(eti(brins(Pf, Df, g.uniform(5, 8.5, len(Pf)), 1.0, (.24, .24, .24), (.50, .50, .50), "peint_tapis", .1, 3, 5, .5, (.8, 1, .1), .3), "TAPIS"))
    # ---- selle basse
    def assise(u, w):
        x = 19 - 42 * w
        a = 2 * u - 1
        lar = np.interp(w, [0, .12, .45, .85, 1], [10, 13.5, 15.5, 18.0, 16.5])
        x = x + 2.0 * a * a * (w > .5) * w
        z = 158 + 4.5 * sstep(.16, 0, w) + 5.5 * sstep(.72, .98, w) - 2.2 * np.abs(a) ** 2.2
        s = np.shape(z)
        Q = np.stack([np.ravel(np.broadcast_to(q, s)) for q in (x, a * lar)], 1)
        b = v.onto(D, np.column_stack([Q, np.full(len(Q), 160.0)]), (0, 0, 1), 3.4, 60)[:, 2].reshape(s)
        return x, a * lar, z + (b - z) * np.abs(a) ** 3.2
    G = grille(assise, 16, 13)
    q = coque(G, "peint_cuir", None, (0, 0, 120), 1.3, 1.0, .1, .2, -3.0, 9, 11, False, (1, 1, 1, 1), True, angle=34)
    cuir_ = lambda P, N: mel(mel(cu0, cu1, sstep(-.15, .3, fbm(P / 7, 3, 3))), cu1 * 1.45, gs(P, (0, 0, 157), (11, 9, 9)) * .8 + sstep(.75, .98, N[:, 2]) * .25)
    o.append(eti(fige(teint(q, cuir_)), "SELLE"))
    for w, r in ((.02, 1.7), (.975, 1.9)):                     # bourrelets du pommeau et du troussequin
        X = np.stack(assise(np.linspace(0, 1, 9), np.full(9, w)), 1) + (0, 0, .9)
        o.append(eti(net(teint(tube(X, [r * .7, r, r, r, r, r, r, r, r * .7], 6, M["peint_cuir"]), cu0 * .8), 40), "SELLE"))
    X = np.stack(assise(np.linspace(.04, .96, 9), np.full(9, .86)), 1) + (0, 0, 1.3)
    o.append(eti(rivets_(X, np.tile((0, 0, 1.0), (9, 1)), 1.0, "laiton", 5), "SELLE"))
    for s in (1, -1):
        G = np.zeros((9, 7, 3))                                # quartiers
        for i, t in enumerate(np.linspace(0, 1, 9)):
            for k, u in enumerate(np.linspace(-1, 1, 7)):
                w = np.interp(t, [0, .3, .75, 1], [16, 15, 12, 7])
                G[i, k] = surf(3 + 2.5 * t + u * w, s * (.42 + 1.22 * t - .08 * u * u * t), 3.2)[0]
        q = coque(G, "peint_cuir", None, (0, 0, 118), 1.0, .8, .1, .15, -.4, 6, 7, False, (0, 1, 1, 1), True, angle=34)
        o.append(eti(fige(teint(q, lambda P, N: cuir_(P, N) * .9)), "SELLE"))
        X = np.array([surf(3 + 2.5 * t, s * (.42 + 1.22 * t), 4.6)[0] for t in np.linspace(.10, .62, 6)])      # etriviere sur le quartier, puis libre
        bas_ = np.array([(4.0, s * 31.5, 104), (4.0, s * 32.5, 93)])
        o.append(eti(sangle(X, [surf(3, s * (.42 + 1.22 * t))[1] for t in np.linspace(.10, .62, 6)], 1.5, .7, "peint_cuir", cu0), "SELLE"))
        nm = "ETG" if s > 0 else "ETD"
        X = spline([X[-1], bas_[0], bas_[1]], 6)
        o.append(eti(sangle(X, (0, s, .1), 1.5, .7, "peint_cuir", cu0), nm))
        a = np.linspace(-2.45, 2.45, 13)                       # etrier : arceau de fer, semelle de bois
        c0 = np.array((4.0, s * 32.8, 84.5))
        X = np.stack([0 * a, 6.6 * np.sin(a), 8.0 * np.cos(a)], 1) @ rot(0, 0, 16 * s).T + c0
        o.append(eti(net(tube(X, [1.0] * 13, 5, M["fer"]), 40), nm))
        o.append(eti(caisses([(c0 + rot(0, 0, 16 * s) @ np.array((0, -5.6, -6.6)), c0 + rot(0, 0, 16 * s) @ np.array((0, 5.6, -6.6)), (0, 0, 1), 3.4, .8, (.130, .080, .048))], "peint_bois", 4, .04), nm))
    X, N = anneau(v, D, (6, 0, 121), (1, 0, 0), 22, 1.4, 60, 1.35, TAU - 1.35)      # sangle ventrale
    o.append(eti(sangle(X, N, 3.0, .8, "peint_cuir", lambda P, N: mel(cu0, cu1, sstep(-.1, .3, fbm(P / 5, 2, 3)))), "TAPIS"))
    X, N = anneau(v, D, (44, 0, 125), (1, 0, -.52), 28, 1.2, 60, .25, TAU - .25)    # poitrail
    X[:, 0] += 1.0
    o.append(eti(sangle(X, N, 1.9, .8, "peint_cuir", cu0 * 1.2), "TAPIS"))
    k = [4, 9, 14, 19, 23]
    o.append(eti(rivets_(X[k] + N[k] * .9, N[k], 1.5, "laiton", 6), ""))
    # couverture roulee derriere la selle
    X = np.stack([np.full(9, -31.0) - 1.5 * np.sin(np.linspace(0, PI, 9)), np.linspace(-21, 21, 9), 155.0 - 6.5 * np.abs(np.linspace(-1, 1, 9)) ** 2.4], 1)
    q = tube(X, [4.6, 5.8, 6.2, 6.0, 5.8, 6.0, 6.2, 5.8, 4.6], 9, M["peint_etoffe"])
    relief(q, .5, 5, 3, 2)
    o.append(eti(fige(net(teint(q, lambda P, N: mel(bure, lin * .8, sstep(.1, .5, np.sin(P[:, 1] * .85)) * .7) * (1 + .3 * fbm(P / 4, 3, 5))[:, None]), 40)), "SELLE"))
    for y in (-11, 11):
        a = np.linspace(0, TAU, 11)[:-1]
        c0 = np.array((-32.2, y, 153.6))
        N = np.stack([np.cos(a), 0 * a, np.sin(a)], 1)
        o.append(eti(sangle(c0 + N * 6.4, N, 1.2, .5, "peint_cuir", cu0, True), "SELLE"))
    # ---- tete
    tt = []
    Lt = [(ell3((0, 0, 0), (12, 8.4, 9.2)), 0), (limb3([(7, 0, -.5), (24, 0, -4.2), (38, 0, -6.8)], [8.2, 5.9, 4.7]), 5), (ell3((40, 0, -6.6), (4.6, 4.7, 4.4)), 2), (miy(ell3((5, 6.0, -5), (9, 3.2, 6.0))), 3), (miy(limb3([(3, 4, 7), (10, 7.0, 5.4), (15, 8.2, 1.2)], [2.6, 2.5, 1.3])), 1.8), (miy(limb3([(-3, 4.6, 6.5), (-6, 6.0, 10.5)], [3.6, 3.0])), 2),
          (limb3([(10, 0, 6.2), (26, 0, .8), (38, 0, -3.4)], [2.6, 1.9, 1.6]), 2), ("-", miy(ell3((11.6, 8.4, 1.8), (3.8, 2.8, 2.7))), 1.0), ("-", miy(ell3((23, 6.2, -3.6), (9, 1.6, 1.7))), 1.5), ("-", miy(ell3((43.6, 2.7, -5.4), (2.6, 1.2, 1.6))), .7), ("-", box((46, 0, -31), (42, 20, 20.6)), .5)]
    vt = fonds(Lt, .72, 5)
    Dt = ronge(vt.D, vt, .5, 6, 5, .6)
    crane = vt.mesh(Dt, M["peint_peau"], 2100, 1)
    vj = fonds([(limb3([(-2, 0, -11), (17, 0, -13.6), (34, 0, -13.2)], [5.0, 3.6, 2.9]), 0), (miy(limb3([(-3, 5.0, -7), (12, 4.4, -12)], [3.4, 2.4])), 3), ("-", box((46, 0, 9.0), (42, 20, 19.4)), .4)], .72, 4)
    mach = vj.mesh(ronge(vj.D, vj, .4, 6, 8, .5), M["peint_peau"], 620, 1)
    osb = np.array((.400, .345, .250))

    def tete_(P, N):
        x, y, z = P.T
        c = mel(roux * 1.05, somb, sstep(-.05, .28, fbm(P / 7, 3, 4)) * .75 + sstep(20, 34, x) * .45)
        c = mel(c, clair, sstep(-9, -13, z) * .6 + gs(P * (1, 0, 1), (12, 0, -4), (5, 9, 2)) * .5)
        nu = sstep(-.6, .5, 1.0 - np.hypot((x - 17) / 15, (y + 6.0) / 6.0) + .9 * fbm(P / 5 + 3, 3, 12)) * (y < 1.5)      # l'os a nu, cote droit
        c = mel(c, osb * (1 + .5 * fbm(P / 3, 3, 6))[:, None], nu)
        c = mel(c, somb * .6, gs(P * (1, 0, 1) + (0, 1, 0) * np.abs(y)[:, None], (11.6, 8, 1.8), (4.2, 3.2, 3.0)) * 1.3)
        return mel(c, (.022, .019, .020), sstep(39, 43, x))
    for q, nm in ((crane, "TETE"), (mach, "MACH")):
        fige(tailler(q, 2.8, .32, 26, 5))
        tt.append(eti(teint(q, tete_), nm))
    # la bouche est cousue du cote gauche, les dents a nu du cote droit
    X = np.array([(x, 5.0 - .035 * (x - 8), -10.6 - .03 * (x - 8)) for x in np.linspace(9, 36, 7)])
    tt.append(eti(poignees(X, np.tile((.12, 0, 1), (7, 1)), np.tile((.1, 1, 0), (7, 1)), 2.2, .42, "fil_or", 1.0, 4), "TETE"))
    dn = [((x, -4.4 + .03 * (x - 8), -9.6), (0, -.12, -1), 2.6, .95) for x in np.linspace(9, 27, 7)]
    tt.append(eti(epines([d[0] for d in dn], [d[1] for d in dn], 2.6, .95, "peint_corne", osb * .8, osb * 1.2, 4, 2, 0), "TETE"))
    # oeil droit de verre serti de laiton ; oeil gauche mort, voile
    c, n = np.array((11.8, -7.4, 1.8)), unit((.30, -.94, .14))
    for q in cabochon(c, 2.9, 2.7, "verre", "laiton", tuple(n), 2.0, 14, .7):
        tt.append(eti(q, "TETE"))
    tt.append(eti(net(H.blob(tuple(c + n * 1.55), (.9, .7, 1.9), "noir", sub=1), 0), "TETE"))
    b = H.blob((11.8, 6.8, 1.8), (2.7, 2.4, 2.5), "peint_peau", sub=2)
    tt.append(eti(fige(net(teint(b, lambda P, N: mel((.42, .42, .36), (.10, .10, .09), sstep(.7, .4, np.hypot(P[:, 0] - 12.4, (P[:, 2] - 1.8) * 2.2)))), 0)), "TETE"))
    tt.append(eti(poignees([(9.2, 8.4, 4.0), (12.0, 8.7, 4.4), (14.8, 8.0, 3.8)], np.tile((.2, 0, 1), (3, 1)), np.tile((.1, 1, .2), (3, 1)), 1.7, .36, "fil_or", 1.0, 4), "TETE"))
    for s in (1, -1):                                          # oreilles : la droite est de feutre recousu
        w = fonds([(limb3([(-6, s * 7.5, 5.5), (-9, s * 14, 9), (-13, s * 21, 10.5), (-17, s * 26.5, 9)], [2.6, 4.6, 4.0, .5], None, ((.75, .1, .65), .34)), 0), ("-", limb3([(-5.4, s * 10, 7.4), (-7.8, s * 15, 9.8), (-11.8, s * 21.5, 11.4)], [1.4, 3.0, 1.4], None, ((.75, .1, .65), .5)), .5)] + ([("-", ell3((-17, s * 23, 11), (3.4, 2.6, 3.0)), .3)] if s < 0 else []), .55, 3)
        q = fige(tailler(w.mesh(w.D, M["peint_poil" if s > 0 else "peint_etoffe"], 330, 1), 2.6, .3, 24))
        tt.append(eti(teint(q, lambda P, N, s=s: mel(roux if s > 0 else prune * 1.3, somb, sstep(14, 25, np.abs(P[:, 1])) * .6)), "ORG" if s > 0 else "ORD"))
    # ---- bois : a gauche un merrain d'os casse et prolonge d'une branche, a droite presque tout est branche
    BA = lambda s: spline([(-4, s * 6.0, 9.5), (-13, s * 13, 24), (-23, s * 26, 42), (-24, s * 39, 61), (-12, s * 44, 79), (-1, s * 40, 92)], 26)
    osa, osz, brc, brz = np.array((.170, .130, .088)), np.array((.470, .400, .290)), np.array((.062, .046, .036)), np.array((.165, .125, .090))
    Xg, Xd = BA(1), BA(-1) + np.stack([1.6 * np.sin(np.arange(26) * .9), 1.8 * np.cos(np.arange(26) * .75), 0 * np.arange(26)], 1) * np.linspace(0, 1, 26)[:, None]
    rg = np.interp(np.arange(26), [0, 1, 3, 12, 25], [4.6, 5.0, 3.6, 3.1, 1.4])
    Los = [(Xg[:17], rg[:17], osa, osz), (Xd[:7], rg[:7] * 1.02, osa, osz), (spline([Xg[2], Xg[2] + (10, 3, 5), Xg[2] + (20, 4, 15), Xg[2] + (23, 3, 24)], 8), [2.6, 2.2, 1.5, .25], osa, osz),
           (spline([Xg[11], Xg[11] + (11, 0, 6), Xg[11] + (19, 0, 18), Xg[11] + (20, -1, 28)], 8), [2.4, 2.0, 1.3, .2], osa, osz)]
    Lbr = [(Xg[15:] + (0, 0, .6), rg[15:] * np.linspace(1.1, .5, 11), brc, brz), (Xd[5:], np.linspace(3.9, .5, 21) * (1 + .13 * np.sin(np.arange(21) * 2.1)), brc, brz),
           (spline([Xd[4], Xd[4] + (12, -4, 3), Xd[4] + (19, -2, 13), Xd[4] + (28, -6, 20)], 8), [2.2, 1.7, 1.3, .3], brc, brz), (spline([Xd[11], Xd[11] + (12, -2, 7), Xd[11] + (14, 3, 20), Xd[11] + (24, 0, 28)], 8), [2.0, 1.7, 1.1, .25], brc, brz),
           (spline([Xd[16], Xd[16] + (-9, -8, 8), Xd[16] + (-10, -10, 20)], 6), [1.7, 1.2, .25], brc, brz), (spline([Xg[18], Xg[18] + (-10, 5, 7), Xg[18] + (-13, 5, 18)], 6), [1.4, 1.0, .2], brc, brz),
           (spline([Xd[20], Xd[20] + (9, 4, 6), Xd[20] + (15, 3, 15)], 5), [1.2, .8, .2], brc, brz), (spline([Xg[21], Xg[21] + (10, 2, 4), Xg[21] + (16, 6, 12)], 5), [1.1, .7, .2], brc, brz)]
    for Lq, mat, sg in ((Los, "peint_corne", 7), (Lbr, "peint_bois", 6)):
        q = tuyaux(Lq, mat, sg, 50)
        relief(q, .35, 4, 6, 3, .5, 5)
        q.data.color_attributes.remove(q.data.color_attributes["tt"])
        tt.append(eti(fige(q), "TETE"))
    for X, k0, k1, r in ((Xg, 14.4, 17.2, 3.4), (Xd, 4.4, 7.4, 4.3)):         # ligatures de fil d'or
        k = np.linspace(k0, k1, 34)
        C_ = np.stack([np.interp(k, np.arange(26), X[:, i]) for i in range(3)], 1)
        d = unit(X[int(k1)] - X[int(k0)])
        u = unit(np.cross(d, (0, 0, 1)))
        w = np.cross(d, u)
        a = np.linspace(0, 5 * TAU, 34)
        tt.append(eti(net(tube(C_ + (u[None] * np.cos(a)[:, None] + w[None] * np.sin(a)[:, None]) * r, [.55] * 34, 4, M["fil_or"]), 60), "TETE"))
    Pf = np.array([Xd[14], Xd[18], Xd[11] + (13, 1, 16), Xd[23], Xg[22], Xd[16] + (-10, -9, 15)])
    tt.append(eti(brins(Pf, g.normal(0, .6, (6, 3)) + (0, 0, -.5), g.uniform(6, 9, 6), 2.3, (.130, .070, .026), (.330, .180, .055), "peint_paille", .4, 5, 8, .25, (.2, .9, 1, .6, .05), .8), "TETE"))
    # ---- licol sans renes
    for c0, ax, n_, nm in (((26, 0, -4.6), (1, 0, -.10), 14, "TETE"), ((-1.5, 0, -1.0), (.86, 0, .50), 16, "TETE")):
        X, N = anneau(vt, np.minimum(Dt, vt.at(vt.D, np.zeros((1, 3)))[0] * 0 + 99), c0, ax, n_, .5, 24)
        if ax[2] < 0:                                          # la muserolle passe aussi sous la machoire
            X[:, 2] = np.where(X[:, 2] < -9.5, -17.4 + .10 * np.abs(X[:, 1]) ** 2, X[:, 2])
        tt.append(eti(sangle(X, N, 1.35, .7, "peint_cuir", cu0 * 1.1, True), nm))
    for s in (1, -1):
        X, N = colle(vt, Dt, [(26, s * 6, -6.5), (18, s * 7.2, -6.8), (10, s * 9, -6), (3, s * 9, -4)], .5)
        tt.append(eti(sangle(X, N, 1.1, .65, "peint_cuir", cu0 * 1.1), "TETE"))
        a = np.linspace(0, TAU, 9)
        tt.append(eti(net(tube(np.stack([26 + 2.2 * np.cos(a), s * 7.0 + 0 * a, -7.0 + 2.2 * np.sin(a)], 1), [.55] * 9, 4, M["laiton"]), 40), "TETE"))
    # poil long de la nuque et des joues
    P, N = surface(crane, 3000, 5, lambda P: (P[:, 0] < 8) * (P[:, 2] < 6) * 1.0 + (P[:, 0] < 0) * 1.0)
    k = espace(P, 3.4)[:52]
    tt.append(eti(touffes(P[k], np.stack([-1 + 0 * k, np.sign(P[k][:, 1]) * .25, -.55 + 0 * k], 1), N[k], g.uniform(7, 12, len(k)), 1.7, "peint_poil", roux * .7, roux * 1.7, 8, 3, .2), "TETE"))
    o += bouge(tt, *MON_TETE)
    finir(o, "SM_C_Monture", 25000, 2048, pied=(0, 100, .45), az=-38, el=18, vues=(("jeu", -38, 34), ("face", -20, 6, .50, (76, 0, 196)), ("cote", -90, 4), ("dos", 146, 28), ("gauche", 90, 4), ("dessus", -90, 78)))


def flou_(A):
    """Leger lissage d'une grille, bords gardes."""
    B = A.copy()
    B[1:-1] = (A[:-2] + 2 * A[1:-1] + A[2:]) / 4
    C_ = B.copy()
    C_[:, 1:-1] = (B[:, :-2] + 2 * B[:, 1:-1] + B[:, 2:]) / 4
    return C_


# ================================================================== 2. Porteciel : le papillon de nuit et sa passerelle
def dseg(X, L):
    """Distance de points (n, 2) a une ligne brisee."""
    X, L = np.asarray(X, float), np.asarray(L, float)[:, :2]
    d = np.full(len(X), 1e9)
    for a, b in zip(L[:-1], L[1:]):
        ab = b - a
        t = np.clip(((X - a) @ ab) / max(ab @ ab, 1e-6), 0, 1)
        d = np.minimum(d, ((X - a - t[:, None] * ab) ** 2).sum(1))
    return np.sqrt(d)


def dans(X, L):
    """Points dans un polygone ferme."""
    X, L = np.asarray(X, float), np.asarray(L, float)[:, :2]
    r = np.zeros(len(X), bool)
    for a, b in zip(L, np.roll(L, -1, 0)):
        k = (a[1] > X[:, 1]) != (b[1] > X[:, 1])
        r ^= k & (X[:, 0] < (b[0] - a[0]) * (X[:, 1] - a[1]) / (b[1] - a[1] + 1e-12) + a[0])
    return r


def sp2(L, n):
    return spline([(a, b, 0) for a, b in L], n)[:, :2]


def ronde(c, a, b, seed, n=13):
    """Trou aux bords ronges."""
    g = np.random.default_rng(seed)
    t = np.arange(n) * TAU / n
    r = 1 + g.uniform(-.28, .28, n)
    q = g.uniform(0, PI)
    P = np.stack([a * r * np.cos(t), b * r * np.sin(t)], 1)
    return P @ np.array(((math.cos(q), math.sin(q)), (-math.sin(q), math.cos(q)))) + c


AILE_AV = dict(
    avant=[(175, 90), (238, 300), (300, 600), (345, 900), (362, 1110), (345, 1235), (292, 1306)],
    marge=[(292, 1306), (205, 1288), (95, 1222), (-10, 1146), (-98, 1072), (-162, 1002), (-196, 925)],
    arriere=[(-196, 925), (-150, 750), (-108, 560), (-78, 360), (-55, 200), (-42, 90)],
    nerv=[[(150, 90), (225, 320), (288, 640), (330, 940), (346, 1170)], [(110, 95), (178, 340), (232, 620), (300, 930), (330, 1215)], [(232, 620), (268, 900), (284, 1290)], [(225, 610), (205, 900), (212, 1275)], [(168, 632), (128, 900), (112, 1226)],
          [(72, 612), (55, 860), (12, 1156)], [(66, 590), (-4, 830), (-74, 1086)], [(36, 370), (-50, 660), (-152, 1005)], [(30, 100), (24, 340), (70, 610)], [(232, 620), (168, 640), (70, 610)], [(-5, 95), (-35, 380), (-88, 640), (-160, 860)]],
    boite=(-230, 390, 70, 1330), base=(70, 40), oeil=(120, 800, 88))
AILE_AR = dict(
    avant=[(-10, 90), (-48, 300), (-100, 560), (-165, 780), (-235, 912)],
    marge=[(-235, 912), (-335, 938), (-440, 878), (-530, 786), (-594, 690), (-690, 632), (-752, 560), (-742, 502), (-650, 462), (-560, 392)],
    arriere=[(-560, 392), (-480, 280), (-380, 180), (-250, 118), (-130, 90)],
    nerv=[[(-50, 95), (-130, 320), (-222, 480)], [(-60, 95), (-190, 260), (-300, 400)], [(-222, 480), (-262, 430), (-300, 400)], [(-120, 300), (-180, 600), (-238, 905)], [(-222, 480), (-275, 700), (-338, 930)], [(-240, 465), (-360, 680), (-442, 872)],
          [(-262, 432), (-430, 600), (-534, 780)], [(-290, 408), (-520, 545), (-742, 535)], [(-300, 400), (-440, 420), (-650, 466)], [(-150, 200), (-330, 260), (-520, 345)]],
    boite=(-790, 20, 70, 960), base=(-30, 30), oeil=(-372, 560, 104))
DECHIRURES = {("AV", 1): ([(150, 1255, 95, 1010, 20), (-52, 1112, -30, 935, 24), (-176, 965, -70, 880, 16)], [((-30, 700), 34, 22), ((238, 1080), 17, 34), ((60, 1060), 20, 28)]),
              ("AV", -1): ([(248, 1300, 245, 1080, 16), (42, 1185, 30, 900, 32), (-130, 1040, -92, 940, 14)], [((95, 1090), 24, 40), ((-70, 930), 26, 18), ((205, 700), 16, 30), ((-20, 520), 22, 14)]),
              ("AR", 1): ([(-392, 906, -330, 700, 24), (-568, 730, -450, 660, 16), (-700, 482, -610, 505, 9)], [((-490, 690), 24, 32), ((-240, 780), 20, 34)]),
              ("AR", -1): ([(-290, 926, -270, 760, 16), (-488, 836, -420, 700, 30), (-640, 660, -590, 610, 12)], [((-400, 330), 34, 20), ((-560, 640), 18, 26), ((-200, 650), 16, 30)])}
RAPIECES = {("AV", 1): [([(20, 420), (30, 590), (-62, 560), (-58, 400)], 0), ([(170, 985), (262, 1000), (250, 1130), (160, 1110)], 1)],
            ("AV", -1): [([(150, 420), (205, 560), (90, 600), (62, 440)], 2), ([(-60, 760), (20, 780), (10, 905), (-85, 880)], 0)],
            ("AR", 1): [([(-150, 620), (-255, 640), (-275, 770), (-180, 800)], 2), ([(-420, 300), (-520, 330), (-470, 430), (-370, 400)], 1)],
            ("AR", -1): [([(-190, 420), (-290, 470), (-265, 600), (-165, 560)], 1), ([(-560, 480), (-660, 490), (-650, 590), (-575, 600)], 0)]}


def aile_forme(nom, s):
    """Contour dechire, trous, nervures, coutures : tout ce que partagent la toile, la peinture et les fils."""
    A = AILE_AV if nom == "AV" else AILE_AR
    sd = 11 + (nom == "AR") * 5 + (s < 0) * 23
    g = np.random.default_rng(sd)
    av, ma, ar = sp2(A["avant"], 40), sp2(A["marge"], 44), sp2(A["arriere"], 30)
    k = np.sin(np.linspace(0, PI, len(ma))) ** .5                # la marge est effrangee
    n = np.stack([-np.gradient(ma[:, 1]), np.gradient(ma[:, 0])], 1)
    n = n / np.linalg.norm(n, axis=1, keepdims=True)
    ma2 = ma + n * (k * g.uniform(-9, 9, len(ma)))[:, None]
    C_ = np.concatenate([av[:-1], ma2[:-1], ar[:-1]])
    fentes, trous = DECHIRURES[nom, s]
    coutures = []
    for x0, y0, x1, y1, w in fentes:
        i = int(((C_ - (x0, y0)) ** 2).sum(1).argmin())
        T_ = np.roll(C_, -1, 0)[i] - np.roll(C_, 1, 0)[i]
        T_ = T_ / np.linalg.norm(T_)
        q = np.array((x1, y1), float)
        d = np.linalg.norm(C_ - C_[i], axis=1)
        idx = [j for j in range(len(C_)) if d[j] >= w * .9 or abs((j - i + len(C_) // 2) % len(C_) - len(C_) // 2) > 4]
        a, b = C_[i] - T_ * w, C_[i] + T_ * w
        lab = lambda p, t, e: p * (1 - t) + q * t + g.uniform(-e, e, 2)
        ins = [a, lab(a, .3, 5), lab(a, .65, 4), q, lab(b, .65, 4), lab(b, .3, 5), b]
        j0 = next((n_ for n_, j in enumerate(idx) if j > i), len(idx))
        C_ = np.concatenate([C_[idx[:j0]], ins, C_[idx[j0:]]])
        v = (q - (x0, y0)) / np.linalg.norm(q - (x0, y0))
        m = np.array((-v[1], v[0]))
        coutures.append(np.array([q + v * t + m * 9 * math.sin(t / 34 + sd) for t in np.linspace(4, 150 if w > 14 else 90, 8)]))
    return dict(A, nom=nom, s=s, seed=sd, contour=C_, marge2=ma, trous=[ronde(np.array(c, float), a, b, sd + i) for i, (c, a, b) in enumerate(trous)], nerv2=[sp2(q, 14) for q in A["nerv"]], coutures=coutures,
                pieces=[(np.array(q, float), c) for q, c in RAPIECES[nom, s]])


def aile_z(F, x, y):
    if F["nom"] == "AV":
        t = np.clip((y - 90) / 1215, 0, 1)
        xl = np.interp(y, [90, 300, 600, 900, 1110, 1300], [175, 238, 300, 345, 362, 292])
        z = 536 + 74 * np.sin(PI * .62 * t) - .10 * (xl - x) + 10 * np.sin(y / 88 + x / 130)
    else:
        t = np.clip((y - 90) / 850, 0, 1)
        z = 500 + 46 * np.sin(PI * .6 * t) - .055 * (-20 - x) + 9 * np.sin(y / 80 + x / 95)
    return z


def aile_peinte(F, x, y):
    """La peinture des ailes : cendre, brun et ocre passes, lignes festonnees d'une nervure a l'autre, un grand oeil par aile."""
    X = np.stack([x, y], 1)
    sd = F["seed"]
    dm, dv = dseg(X, F["marge2"]), np.min([dseg(X, q) for q in F["nerv2"]], 0)
    db = np.minimum(dseg(X, np.concatenate([F["contour"], F["contour"][:1]])), np.min([dseg(X, np.concatenate([q, q[:1]])) for q in F["trous"]], 0))
    b = np.array(F["base"], float)
    r, an = np.hypot(*(X - b).T), np.arctan2(*(X - b).T)
    f3 = lambda a, c, k, o, s_: fbm(np.stack([a * k, c, 0 * a + s_], 1), o, s_)
    st, fin = f3(an, r / 260, 14, 4, sd), f3(an, r / 46, 95, 3, sd + 1)
    tache = fbm(np.stack([x / 95, y / 95, 0 * x + sd], 1), 4, sd + 2)
    cendre, pale, brun, umbre, ocre, bleu, rouille = (np.array(q) for q in ((.215, .180, .134), (.450, .385, .282), (.118, .070, .040), (.028, .019, .018), (.400, .215, .062), (.042, .092, .110), (.200, .066, .032)))
    c = mel(np.broadcast_to(cendre, (len(x), 3)), pale, sstep(-.18, .34, st + .5 * tache) * .75)
    c = mel(c, brun, sstep(360, 110, r + 60 * st) * .90)
    q = r + 34 * st + 24 * tache - .30 * np.minimum(dv, 60)
    R0 = 330 if F["nom"] == "AV" else 235
    c = mel(c, umbre, np.exp(-((q - R0) / 13) ** 2) * .92)
    c = mel(c, pale, np.exp(-((q - R0 - 27) / 9) ** 2) * .8)
    c = mel(c, brun, sstep(R0 + 130, R0 + 190, q) * sstep(R0 + 330, R0 + 240, q) * .62)
    e = dm + 16 * tache - .55 * np.minimum(dv, 64)              # feston : la ligne recule au milieu de chaque cellule
    for d0, w, co, k in ((212, 34, rouille, .60), (246, 9, umbre, .95), (226, 7, pale, .75), (176, 7, umbre, .8)):
        c = mel(c, co, np.exp(-((e - d0) / w) ** 2) * k)
    c = mel(c, umbre, sstep(118, 84, e) * .84)
    c = mel(c, ocre, np.exp(-((dm - 74) / 13) ** 2) * sstep(13, 24, dv) * .95)      # croissants d'ocre, un par cellule
    c = mel(c, pale, np.exp(-((dm - 27) / 6) ** 2) * sstep(8, 15, dv) * .6)
    # l'oeil
    cx, cy, R = F["oeil"]
    d = np.hypot((x - cx) * 1.0, (y - cy) * .90) + 16 * tache + 9 * st + 5 * fin - .10 * np.minimum(dv, 40)
    k = d / R
    ve = ((x - b[0]) * (cx - b[0]) + (y - b[1]) * (cy - b[1])) / np.hypot(cx - b[0], cy - b[1]) - np.hypot(cx - b[0], cy - b[1])      # > 0 : cote de la marge
    ve = ve / R
    c = mel(c, umbre, sstep(1.60, 1.10, k) * .80)
    c = mel(c, pale * .9, np.exp(-((k - 1.06) / .045) ** 2) * sstep(.05, .75, ve) * .9)      # croissant pale, vers la marge seulement
    c = mel(c, umbre * .8, sstep(1.00, .93, k))
    c = mel(c, mel(ocre * .95, rouille, sstep(.68, .84, k)) * (1 + 1.1 * fin + .8 * st)[:, None], sstep(.88, .82, k))
    c = mel(c, umbre * .6, sstep(.68, .60, k))
    c = mel(c, bleu * 1.5 * (1 + fin)[:, None], np.exp(-((k - .50) / .07) ** 2) * sstep(.25, -.35, ve) * .9)      # reflet froid du cote du corps
    c = mel(c, pale * .8, np.exp(-(((x - cx) * (cy - b[1]) - (y - cy) * (cx - b[0])) / np.hypot(cx - b[0], cy - b[1]) / R / .045) ** 2) * sstep(.30, .22, k) * .8)      # une fente claire    # usure : ecailles tombees, la soie nue ; taches ; poussiere le long des fibres
    nu = sstep(.17, .33, fbm(np.stack([x / 60, y / 60, 0 * x + sd + 5], 1), 4, sd + 8))
    c = mel(c, np.array((.345, .315, .255)) * (1 + .5 * fin)[:, None], nu * .62)
    c = mel(c, umbre, sstep(.24, .40, fbm(np.stack([x / 40, y / 40, 0 * x + sd + 9], 1), 3, sd + 9)) * .5)
    c = c * (1 + .55 * fin)[:, None]
    tex = [((.165, .052, .050), (.092, .030, .034)), ((.088, .112, .115), (.046, .062, .072)), ((.330, .268, .165), (.215, .155, .085))]
    for P, i in F["pieces"]:
        k = dans(X, P)
        d = dseg(X, np.concatenate([P, P[:1]]))
        u = unit(P[1] - P[0])
        t = (X - P[0]) @ u
        q = mel(np.array(tex[i][0]), tex[i][1], sstep(-.2, .5, np.sin(t / 11 * PI)) * .8) * (1 + .5 * fbm(np.stack([x / 30, y / 30, 0 * x + i], 1), 3, i))[:, None]
        q = mel(q * (1 - .55 * sstep(9, 2, d))[:, None], c, sstep(.10, .30, tache + .6 * fin) * .55)
        c = np.where(k[:, None], q, c * (1 - .5 * sstep(12, 0, d) * ~k)[:, None])
    for q in F["coutures"]:
        d = dseg(X, q)
        c = c * (1 - .55 * np.exp(-(d / 3.2) ** 2) - .35 * np.exp(-(d / 20) ** 2))[:, None]
    c = c * (1 - .62 * np.exp(-(dv / 5.5) ** 2) + .16 * np.exp(-((dv - 15) / 6) ** 2))[:, None]
    c = mel(c, np.array((.50, .45, .35)), sstep(9, 2, db) * .5)
    return np.clip(c, .004, .8)


def voile_mat(F):
    """Matiere d'une aile : la peinture, projetee de haut."""
    nom = "peint_v%s%d" % (F["nom"], F["s"])
    mk(nom, (.95, .95, .95), .88, lo=.74, hi=1.10, edge=.5, ao=26, bump=.5, bump_scale=.12, genre=None, cool=.1)
    x0, x1, y0, y1 = F["boite"]
    if not CUIT[0] and not os.environ.get("ATAILES"):
        return nom
    w, h = int((x1 - x0) / 1.3), int((y1 - y0) / 1.3)
    Y, X = np.meshgrid(np.linspace(y0, y1, h), np.linspace(x0, x1, w), indexing="ij")
    C_ = aile_peinte(F, X.ravel(), Y.ravel()).reshape(h, w, 3)
    if os.environ.get("ATAILES"):
        T_ = dans(np.stack([X.ravel(), Y.ravel()], 1), F["contour"]).reshape(h, w)
        for q in F["trous"]:
            T_ &= ~dans(np.stack([X.ravel(), Y.ravel()], 1), q).reshape(h, w)
        blib.save_png("aile_" + nom, np.where(T_[..., None], C_, .15).transpose(1, 0, 2), True, ESSAIS)
        return nom
    im = bpy.data.images.new(nom, w, h, alpha=False, float_buffer=True)
    im.colorspace_settings.name = "Non-Color"
    im.pixels.foreach_set(np.concatenate([C_, np.ones((h, w, 1))], 2).astype(np.float32).ravel())
    im.update()
    k, p = CP._noeuds(nom)
    mp = k.n("Mapping")
    k.l(k.n("TexCoord").outputs["Object"], mp.inputs[0])
    mp.inputs["Scale"].default_value = (1 / (x1 - x0), F["s"] / (y1 - y0), 0)
    mp.inputs["Location"].default_value = (-x0 / (x1 - x0), -y0 / (y1 - y0), 0)
    ti = k.n("TexImage", image=im, extension="EXTEND")
    k.l(mp.outputs[0], ti.inputs[0])
    p["C"] = k.mix(1.0, p["C"], ti.outputs[0], "MULTIPLY")
    return nom


def aile(F, pas, o):
    """Une aile : toile dechiree a deux faces, nervures en relief, coutures d'or, franges."""
    from mathutils import Vector
    from mathutils.geometry import delaunay_2d_cdt
    s, sd = F["s"], F["seed"]
    lab = {"AV": "AV", "AR": "AR"}[F["nom"]] + ("G" if s > 0 else "D")
    g = np.random.default_rng(sd + 100)
    mat = voile_mat(F)
    B = [F["contour"]] + F["trous"]
    x0, x1, y0, y1 = F["boite"]
    I = np.array([(x0 + (i + .5 * (j_ % 2)) * pas, y0 + j_ * pas * .866) for j_ in range(int((y1 - y0) / pas / .866) + 1) for i in range(int((x1 - x0) / pas) + 1)])
    I = I + g.uniform(-.2, .2, I.shape) * pas
    k = dans(I, B[0]) & (np.min([dseg(I, np.concatenate([q, q[:1]])) for q in B], 0) > pas * .45)
    for q in B[1:]:
        k &= ~dans(I, q)
    V2, E = [], []
    for q in B:
        n0 = len(V2)
        V2 += [tuple(p) for p in q]
        E += [(n0 + i, n0 + (i + 1) % len(q)) for i in range(len(q))]
    V2 += [tuple(p) for p in I[k]]
    R = delaunay_2d_cdt([Vector(p) for p in V2], E, [], 0, 1e-4)
    P = np.array([tuple(p) for p in R[0]])
    T_ = np.array([f for f in R[2] if len(f) == 3])
    c = P[T_].mean(1)
    k = dans(c, B[0])
    for q in B[1:]:
        k &= ~dans(c, q)
    T_ = T_[k]
    z = aile_z(F, P[:, 0], P[:, 1])
    dv = np.min([dseg(P, q) for q in F["nerv2"]], 0)
    dm = dseg(P, F["marge2"])
    z = z - 9 * np.sin(np.clip(dv / 55, 0, 1) * PI / 2) + sstep(150, 0, dm) * 9 * np.sin(P[:, 0] / 21 + P[:, 1] / 27)      # la soie creuse entre les nervures, la marge ondule
    n = len(P)
    H = np.column_stack([P[:, 0], P[:, 1] * s, z])
    V = np.concatenate([H + (0, 0, 1.8), H - (0, 0, 1.8)])
    a = P[T_]
    u, w = a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]
    ori = (u[:, 0] * w[:, 1] - u[:, 1] * w[:, 0]) * s
    T_ = np.where((ori < 0)[:, None], T_[:, ::-1], T_)
    ar = {}
    for t in T_:
        for i in range(3):
            ar[(int(t[i]), int(t[(i + 1) % 3]))] = 1
    bo = [(i, j_) for i, j_ in ar if (j_, i) not in ar]
    f = [tuple(int(q) for q in t) for t in T_] + [tuple(int(q) + n for q in t[::-1]) for t in T_] + [(j_, i, i + n, j_ + n) for i, j_ in bo]
    q = mesh("aile", V, f, M[mat])
    teint(q, aile_peinte(F, V[:, 0], np.abs(V[:, 1])))
    o.append(eti(fige(net(q, 70)), lab))
    # nervures
    L = []
    for i, w in enumerate(F["nerv2"]):
        z = aile_z(F, w[:, 0], w[:, 1]) + 3.5
        r0 = 8.5 if i < 2 or i == 8 else 6.0
        L.append((np.column_stack([w[:, 0], w[:, 1] * s, z + .5])[::2 if len(w) > 9 else 1], [r0, r0 * .7, 2.4], (.060, .040, .030), (.190, .130, .085)))
    e = sp2(F["avant"], 18)
    L.append((np.column_stack([e[:, 0] - 3, e[:, 1] * s, aile_z(F, e[:, 0], e[:, 1])]), [15, 11, 7, 3], (.050, .034, .028), (.170, .115, .075)))
    q = tuyaux(L, "peint_chitine", 5, 60)
    q.data.color_attributes.remove(q.data.color_attributes["tt"])
    o.append(eti(fige(q), lab))
    # coutures d'or
    W = []
    for c in F["coutures"]:
        W.append((c, False, 34))
    for c, _ in F["pieces"]:
        W.append((c, True, 40))
    for i, (c, fe, d) in enumerate(W):
        if fe:
            c = np.concatenate([np.linspace(c[j_], c[(j_ + 1) % len(c)], 5)[:-1] for j_ in range(len(c))])
        X = np.column_stack([c[:, 0], c[:, 1] * s, aile_z(F, c[:, 0], c[:, 1]) - 6])
        o.append(eti(fige(points_(X, np.tile((0, 0, 1.0), (len(X), 1)), d, 15, 2.6, seg=3, seed=sd + i, ferme=fe, haut=1.6)), lab))
    # franges de soie le long de la marge
    ma = F["marge2"]
    j_ = g.choice(np.arange(2, len(ma) - 2), 26, replace=False)
    d = np.stack([-np.gradient(ma[:, 1]), np.gradient(ma[:, 0])], 1)[j_]
    d = d * np.sign((d * (ma[j_] - np.array((F["oeil"][0], F["oeil"][1])))).sum(1))[:, None]
    p = ma[j_] - unit(d) * 12
    o.append(eti(brins(np.column_stack([p[:, 0], p[:, 1] * s, aile_z(F, p[:, 0], p[:, 1])]), np.column_stack([d[:, 0], d[:, 1] * s, g.uniform(-3, 1, len(j_))]) + g.normal(0, 1.5, (len(j_), 3)), g.uniform(26, 62, len(j_)), g.uniform(3.0, 6.0, len(j_)),
                       (.110, .070, .045), (.420, .360, .270), "peint_soie", .3, 3, sd, .18, (.9, .8, .05), .5), lab))


def lanterne_(c, e, o, lab):
    """Lanterne de fer a cage, pendue par son anneau (c)."""
    c = np.asarray(c, float)
    f = lambda z: c + np.array((0, 0, z)) * e
    q = lathe([(0, -13), (3, -14), (15, -23), (16, -26), (0, -26)], 6, M["fer"])
    q2 = lathe([(0, -56), (13, -56), (15, -53), (12, -50), (0, -50)], 6, M["fer"])
    for w in (q, q2):
        setV(w, getV(w) * e + c)
        o.append(eti(fige(net(w, 30)), lab))
    B = []
    for a in np.arange(3) * TAU / 3 + .3:
        d = np.array((math.cos(a), math.sin(a), 0)) * 12 * e
        B.append((np.array([f(-25) + d, f(-39) + d * 1.25, f(-52) + d]), 1.5 * e, (.05, .05, .055), (.07, .06, .06)))
    a = np.linspace(0, TAU, 7)
    B.append((np.array([f(-7) + np.array((math.cos(t) * 5, 0, math.sin(t) * 7)) * e for t in a]), 1.4 * e, (.06, .055, .055), (.06, .055, .055)))
    q = tuyaux(B, "peint_fer", 4, 60)
    q.data.color_attributes.remove(q.data.color_attributes["tt"])
    o.append(eti(fige(q), lab))
    o.append(eti(fige(net(H.blob(tuple(f(-39)), (8.5 * e, 8.5 * e, 11 * e), "flamme", sub=1), 0)), lab))


def feuille3(G, ep, mat):
    """Etoffe mince a deux faces sur une grille de points (n, m, 3)."""
    n, m = G.shape[:2]
    N = np.cross(np.gradient(G, axis=0), np.gradient(G, axis=1))
    N = N / np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-6)
    V = np.concatenate([(G + N * ep / 2).reshape(-1, 3), (G - N * ep / 2).reshape(-1, 3)])
    ii = lambda a, b: a * m + b
    F = [(ii(a, b), ii(a + 1, b), ii(a + 1, b + 1), ii(a, b + 1)) for a in range(n - 1) for b in range(m - 1)]
    k = n * m
    bo = [ii(0, b) for b in range(m)] + [ii(a, m - 1) for a in range(1, n)] + [ii(n - 1, b) for b in range(m - 2, -1, -1)] + [ii(a, 0) for a in range(n - 2, 0, -1)]
    F += [tuple(k + q for q in f[::-1]) for f in F] + [(bo[(i + 1) % len(bo)], bo[i], k + bo[i], k + bo[(i + 1) % len(bo)])[::-1] for i in range(len(bo))]
    q = mesh("toile", V, F, M[mat])
    bpy_normales(q)
    return net(q, 60)


def porteciel():
    reset()
    commun()
    mk("fil_or", (.400, .225, .060), .42, .7, lo=.55, hi=1.6, edge=1.2, ao=12, genre=None, cool=0)
    mk("fer", (.090, .092, .110), .5, .8, lo=.4, hi=2.2, edge=1.6, ao=20)
    PS.GR["degats"] = .5
    peinte("peint_poil", .92, streak=(.4, 1, 1), edge=.7, bump=.6, bump_scale=.12, ao=80, lo=.60, hi=1.2, genre=None)
    peinte("peint_chitine", .55, edge=1.2, ao=30, bump=.5, bump_scale=.2, lo=.55, hi=1.35, genre=None)
    peinte("peint_soie", .85, edge=.6, ao=20, bump=.3, genre=None)
    peinte("peint_oeil", .16, edge=.6, ao=30, bump=.0, lo=.7, hi=1.3, genre=None)
    peinte("peint_etoffe", .92, edge=.9, ao=30, bump=.5, bump_scale=.4, streak=(1, 1, .3), lo=.55, hi=1.25, genre="tissu")
    peinte("peint_cuir", .66, edge=1.4, ao=30, bump=.5, bump_scale=.3, lo=.50, hi=1.35, genre="cuir")
    peinte("peint_bois", .86, edge=1.3, ao=34, bump=.9, bump_scale=.25, streak=(1, .2, 1), lo=.5, hi=1.3, genre="bois")
    peinte("peint_corde", .90, edge=.9, ao=16, bump=1.0, bump_scale=.5, streak=(1, 1, .5), lo=.5, hi=1.3, genre=None)
    peinte("peint_fer", .5, .7, edge=1.4, ao=20, genre=None)
    lueur("flamme", (1.0, .50, .13), 1.5, lo=.7, hi=1.5)
    o = []
    g = np.random.default_rng(77)
    gris, somb, clair, ocre = np.array((.112, .100, .092)), np.array((.032, .026, .026)), np.array((.290, .258, .210)), np.array((.190, .112, .056))
    # ---- ailes
    for s in (1, -1):
        aile(aile_forme("AV", s), 37, o)
        aile(aile_forme("AR", s), 38, o)
    # ---- corps
    L = [(ell3((50, 0, 478), (150, 132, 118)), 0), (ell3((165, 0, 468), (82, 108, 92)), 30), (limb3([(-40, 0, 468), (-200, 0, 462), (-380, 0, 442), (-540, 0, 412), (-650, 0, 388)], [114, 114, 92, 58, 18]), 25),
         (ell3((266, 0, 452), (62, 74, 60)), 16), (miy(ell3((60, 78, 520), (95, 48, 44))), 24)]
    v = fonds(L, 7.5, 30)
    D = ronge(v.D, v, 4.0, 60, 3, .8)
    corps = v.mesh(D, M["peint_poil"], 2300, 1)
    P, N = getV(corps).astype(float), getN(corps).astype(float)
    an = np.abs(np.mod((P[:, 0] + 90) / 72, 1) - .5) * 2         # anneaux de l'abdomen
    setV(corps, P + N * ((P[:, 0] < -90) * (7 * sstep(.0, .6, an) - 6))[:, None])
    fige(tailler(corps, 30, .32, 26, 3))

    def robe(P, N):
        x, y, z = P.T
        c = mel(gris, somb, sstep(-.02, .30, fbm(P / 70, 3, 4)) * .6)
        an = np.abs(np.mod((x + 90) / 72, 1) - .5) * 2
        c = mel(c, somb, (x < -90) * sstep(.45, .05, an) * .85)
        c = mel(c, ocre, (x < -90) * sstep(.55, .9, an) * sstep(.2, .7, N[:, 2]) * .55)
        c = mel(c, clair, gs(P * (1, 0, 0), (150, 0, 0), (52, 9, 9)) * .85 + sstep(-.2, -.8, N[:, 2]) * .35)      # collerette pale
        c = mel(c, somb, gs(P * (1, 1, 0) * (1, 1, 0), (40, 0, 0), (80, 26, 9)) * .8 * (z > 520))
        c = mel(c, np.array((.150, .092, .080)), sstep(.80, .93, fbm(P * (1, .5, .5) / 66 + 11, 2, 31, ridged=True)) * .4)
        return c * (1 + .22 * fbm(P / 24, 2, 3))[:, None]
    o.append(eti(teint(corps, robe), ""))
    CE = [(118, 468), (-105, 466), (-265, 456), (-430, 432)]      # ceintures : x, z du centre
    sens = lambda P, N: np.stack([-1.0 + 0 * P[:, 0], np.sign(P[:, 1]) * .16, -.30 - .5 * (P[:, 0] > 230)], 1)

    def ou(P):
        q = np.ones(len(P))
        for x, _ in CE:
            q *= np.abs(P[:, 0] - x - 6) > 15
        return q * (1 + .7 * (P[:, 0] > 60) + 1.2 * (P[:, 2] > 520)) * (P[:, 0] < 300)
    lo = lambda P: 58 + 46 * np.exp(-((P[:, 0] - 175) / 45) ** 2) + 26 * (P[:, 0] < -560)
    o.append(eti(fige(meches(corps, 1050, 23.5, sens, lo, lambda P: 10.5, ou, 6, robe, c0=.75, c1=1.4, lift=.20, arc=.24, tir=26000)), ""))
    # ---- tete
    for s in (1, -1):
        q = H.blob((284, s * 58, 462), (32, 25, 38), "peint_oeil", rt=(0, 0, s * 24), sub=3)
        if s > 0:
            teint(q, lambda P, N: mel((.095, .020, .016), (.260, .070, .030), sstep(.1, .8, np.sin(P[:, 2] * .55) * np.sin((P[:, 0] + P[:, 1]) * .55)) * .7 + sstep(.3, .9, N[:, 2]) * .35))
        else:                                                   # l'oeil droit, voile et recousu
            teint(q, lambda P, N: mel((.300, .290, .250), (.060, .055, .055), sstep(.1, .8, np.sin(P[:, 2] * .4) * np.sin((P[:, 0] + P[:, 1]) * .4)) * .8))
            X = np.array([(x, s * (58 + 26.5 * math.sqrt(max(0, 1 - ((x - 284) / 34) ** 2))), 466) for x in np.linspace(266, 306, 4)])
            o.append(eti(poignees(X, np.tile((.1, 0, 1), (4, 1)), np.tile((.25, s, .1), (4, 1)), 13, 2.3, "fil_or", 1.5, 3), "TETE"))
        o.append(eti(fige(net(q, 0)), "TETE"))
    a = np.linspace(0, 2.2 * TAU, 26)
    r = np.linspace(34, 6, 26)
    o.append(eti(fige(cordon(np.stack([318 + r * np.sin(a) * .9, 0 * a, 392 - r * np.cos(a)], 1), [7, 5, 3, 2], "peint_chitine", (.070, .042, .034), 5, None, 2, .1, (.20, .12, .08))), "TETE"))
    o.append(eti(brins([(318, 17, 430), (318, -17, 430), (316, 30, 436), (316, -30, 436)], [(1, .2, -.3), (1, -.2, -.3), (1, .5, .0), (1, -.5, .0)], 62, 13, somb, clair, "peint_poil", .2, 4, 3, .6, (.8, 1, .7, .1), .1), "TETE"))
    for s in (1, -1):                                          # antennes plumeuses
        X = spline([(300, s * 34, 498), (392, s * 88, 548), (520, s * 178, 566), (642, s * 286, 540), (742, s * 392, 486)], 40)
        o.append(eti(fige(cordon(X[::3], [8, 6, 4.5, 2.5, 1.5], "peint_chitine", (.080, .055, .042), 5, None, 1, .1, (.30, .22, .14))), "AIG" if s > 0 else "AID"))
        T_ = unit(np.gradient(X, axis=0))
        Pb, Db, Lb = [], [], []
        for i in range(3, 39):
            for k in (1, -1):
                if s < 0 and i in (20, 21, 27, 33, 34) and k > 0 or s > 0 and i in (30, 31) and k < 0:
                    continue                                    # barbes arrachees
                b = unit(np.cross(T_[i], (0, 0, 1))) * k
                Pb.append(X[i])
                Db.append(b + T_[i] * .55 + (0, 0, -.18))
                Lb.append((24 + 78 * math.sin(PI * min(1, (i - 1) / 38)) ** .8) * g.uniform(.82, 1.1))
        o.append(eti(brins(Pb, Db, Lb, 4.6, (.130, .095, .070), (.400, .330, .240), "peint_soie", .12, 3, 5, .35, (.8, 1, .12), .1), "AIG" if s > 0 else "AID"))
    # ---- pattes agrippees aux cordages
    Lp = [[(150, 74, 400), (252, 196, 418), (318, 178, 300), (322, 150, 214)], [(50, 92, 385), (72, 262, 424), (56, 236, 306), (70, 160, 226)], [(-70, 84, 382), (-176, 238, 412), (-226, 214, 300), (-196, 156, 214)]]      # hanche, genou, talon, griffe
    vp = None
    L = []
    for q in Lp:
        q = [np.array(p, float) for p in q]
        L += [(miy(limb3([q[0], (q[0] + q[1]) / 2 + (0, 0, 8), q[1]], [20, 25, 13])), 6), (miy(ell3(tuple(q[1]), (16, 16, 16))), 3), (miy(limb3([q[1], q[1] * .7 + q[2] * .3, q[2]], [12, 16, 8.5])), 3), (miy(ell3(tuple(q[2]), (11, 11, 11))), 2), (miy(limb3([q[2], q[2] * .5 + q[3] * .5 + (0, 6, 0), q[3]], [8, 7, 5])), 2)]
    vp = fonds(L, 5.0, 16)
    q = vp.mesh(ronge(vp.D, vp, 2.5, 26, 6, .7), M["peint_poil"], 1150, 1)
    P = getV(q)
    lp = np.where(P[:, 0] > 160 + .0 * P[:, 2], "P", np.where(P[:, 0] > -40, "P", "P"))
    fige(tailler(q, 20, .32, 26, 8))
    o.append(eti(teint(q, lambda P, N: mel(gris * .9, somb, sstep(-.1, .3, fbm(P / 40, 3, 4)) * .6 + sstep(300, 230, P[:, 2]) * .5) * (1 + .3 * np.sin(P[:, 2] / 14))[:, None]), "P2"))
    P, N = surface(q, 5000, 9, lambda P: (P[:, 2] > 290) * 1.0)
    k = espace(P, 21)[:150]
    o.append(eti(fige(touffes(P[k], np.stack([0 * k, np.sign(P[k][:, 1]) * .25, -1.0 + 0 * k], 1) + N[k] * .3, N[k], g.uniform(26, 48, len(k)), 6.0, "peint_poil", somb * 1.2, gris * 1.6, 4, 3, .2)), "P2"))
    Pc = np.array([np.array(q[3]) * (1, s, 1) for q in Lp for s in (1, -1)])
    o.append(eti(epines(np.repeat(Pc, 2, 0) + (0, 0, 4), [(k * .8, -s * .7, -.7) for _ in Lp for s in (1, -1) for k in (1, -1)], 24, 4, "peint_chitine", (.05, .035, .03), (.20, .15, .11), 4, 3, .1, (0, 0, -1)), "P2"))
    # ---- ceintures de cuir et cordages
    PO = [-550, -430, -310, -190, -70, 70, 190, 310, 430]
    YR = 146
    Lc = []
    for i, (x, zc) in enumerate(CE):
        X, N = anneau(v, D, (x, 0, zc), (1, 0, 0), 24, 5, 180)
        o.append(eti(sangle(X, N, 12, 5, "peint_cuir", lambda P, N: mel((.060, .034, .022), (.170, .098, .052), sstep(-.15, .3, fbm(P / 24, 3, 3))), True), ""))
        o.append(eti(points_(X[1:12] + N[1:12] * 5, N[1:12], 46, 13, 2.6, seg=3, seed=i, haut=1.4), ""))
        for s in (1, -1):
            k = 8 if s > 0 else 16
            p = X[k] + N[k] * 6
            o.append(eti(net(tube(np.stack([p[0] + 0 * (t := np.linspace(0, TAU, 9)), p[1] + 9 * np.cos(t), p[2] - 8 + 11 * np.sin(t)], 1), [2.6] * 9, 4, M["fer"]), 50), ""))
            for dx in ((190, 310, 70), (-70, 70), (-310, -190), (-430, -550))[i]:
                b = np.array((dx, s * YR, 108))
                a_ = p - (0, 0, 16)
                t = np.linspace(0, 1, 7)[:, None]
                Lc.append((a_ * (1 - t) + b * t - np.array((0, 0, 1)) * 9 * np.sin(PI * t), 3.6, (.150, .108, .066), (.215, .160, .098)))
    q = tuyaux(Lc, "peint_corde", 5, 70)
    o.append(eti(fige(q), "P1"))
    # ---- passerelle : planches, longerons, garde-corps ; le dessus des planches est a z = 0
    bo = lambda: np.array((.150, .100, .062)) * g.uniform(.6, 1.35) * np.array((1, g.uniform(.92, 1.06), g.uniform(.85, 1.1)))
    B = []
    for x in np.arange(-545, 446, 30.0):
        a, b = g.uniform(-9, 9, 2)
        B.append(((x + g.uniform(-1, 1), -136 + a, -5 - g.uniform(0, 1.2)), (x + g.uniform(-1, 1), 136 + b, -5 - g.uniform(0, 1.2)), (0, 0, 1), 13.6, 5, bo()))
    for y in (-112, 0, 112):
        B.append(((-585, y, -19), (478, y, -19), (0, 0, 1), 9, 8.5, bo() * .7))
    for x in PO:
        B.append(((x, -166, -34), (x, 166, -34), (0, 0, 1), 7.5, 6.5, bo() * .8))
        for s in (1, -1):
            B.append(((x, s * YR, -44), (x + g.uniform(-2, 2), s * YR, 118 + g.uniform(-4, 6)), (1, 0, 0), 6, 6, bo()))
    for i in range(len(PO) - 1):
        for s in (1, -1):
            if PO[i] != -70:                                    # deux ouvertures pour sauter
                B.append(((PO[i] - 7, s * YR, 102 + g.uniform(-2, 2)), (PO[i + 1] + 7, s * YR, 102 + g.uniform(-2, 2)), (0, 0, 1), 6.5, 4.5, bo()))
    for x in (-550, 430):
        B.append(((x, -YR, 101), (x, YR, 101), (0, 0, 1), 6.5, 4.5, bo()))
    B += [((478, -112, -19), (560, 0, -2), (0, 0, 1), 7, 7, bo() * .8), ((478, 112, -19), (560, 0, -2), (0, 0, 1), 7, 7, bo() * .8), ((478, 0, -19), (574, 0, 2), (0, 0, 1), 9, 9, bo() * .8)]
    o.append(eti(fige(caisses(B, "peint_bois", 5, .05)), "FIX"))
    R_ = []
    for i in range(len(PO) - 1):
        for s in (1, -1):
            for z, r in ((56, 2.8),) if PO[i] != -70 else ((62, 3.2), (98, 3.2)):
                t = np.linspace(0, 1, 6)
                R_.append((np.stack([PO[i] + 120 * t if PO[i] != -70 else -70 + 140 * t, np.full(6, s * YR) + s * 6, z - 13 * np.sin(PI * t)], 1), r, (.165, .118, .072), (.200, .150, .092)))
    for x in PO[::2]:                                           # ligatures aux poteaux
        for s in (1, -1):
            a = np.linspace(0, 3 * TAU, 16)
            R_.append((np.stack([x + 9.5 * np.cos(a), s * YR + 9.5 * np.sin(a), 90 + a * .75], 1), 2.2, (.180, .130, .080), (.200, .150, .092)))
    q = tuyaux(R_, "peint_corde", 4, 70)
    q.data.color_attributes.remove(q.data.color_attributes["tt"])
    o.append(eti(fige(q), "FIX"))
    cols = [(.190, .046, .048), (.085, .115, .125), (.300, .245, .160), (.130, .090, .060)]
    for i, (x, s) in enumerate([(-490, 1), (-250, 1), (250, 1), (370, 1), (-370, -1), (-250, -1), (130, -1), (370, -1)]):      # toiles rapiecees sur les garde-corps
        u, t = np.meshgrid(np.linspace(-1, 1, 7), np.linspace(0, 1, 5))
        w = 52 + 6 * math.sin(i * 2.1)
        bas = 74 + 16 * np.sin(u * 5.3 + i) * t + 8 * np.sin(u * 11 + 2 * i) * t
        G = np.stack([x + u * w * (1 - .10 * t), s * (YR + 10 + 5 * np.sin(u * 6 + i) * t + 7 * t), 107 - bas * t], 2)
        q = feuille3(G, 2.2, "peint_etoffe")
        k = np.array(cols[i % 4])
        o.append(eti(fige(teint(q, lambda P, N, k=k, i=i: k * (1 + .5 * fbm(P / 22, 3, i) - .35 * sstep(60, 25, P[:, 2]) + .25 * (np.sin(P[:, 0] / 7) > .6))[:, None])), "FIX"))
    # ---- lanternes
    for i, c in enumerate(betes2_rig.PC_LANT):
        lanterne_(c, 1.0 if i < 8 else 1.5, o, "LANT")
        if i < 8:
            s = 1 if c[1] > 0 else -1
            o.append(eti(fige(caisses([((c[0], s * (YR - 4), 98), (c[0], s * (abs(c[1]) + 7), 93), (0, 0, 1), 3.4, 3.4, (.10, .066, .044))], "peint_bois", 5, .05)), "FIX"))
        else:
            o.append(eti(fige(tuyaux([(np.array([(c[0], 0, 372), (c[0], 0, 350), c]), 2.4, (.15, .11, .07), (.2, .15, .09))], "peint_corde", 4)), "P3"))
    # trois lambeaux de soie a la poupe
    o.append(eti(brins([(-592, -100, -18), (-592, 6, -18), (-592, 104, -18)], [(-1, -.1, -.15), (-1, 0, -.1), (-1, .12, -.15)], (150, 118, 165), (17, 13, 16), (.150, .040, .045), (.260, .085, .070), "peint_etoffe", .15, 8, 5, .12, (.6, 1, .9, 1, .7, .1), .15, .5), "BARBE"))
    vues = (("jeu", -38, 50), ("dessus", -90, 89), ("face", -14, 10), ("dessous", -60, -28), ("passerelle", -52, 16, .42, (-60, 0, 200)), ("cote", -90, 3, .72, (0, 0, 300)), ("tete", -28, 28, .36, (330, 0, 480)), ("aile", 60, 62, .42, (40, 760, 560)))
    if os.environ.get("ATVUES"):
        vues = tuple(q for q in vues if q[0] in os.environ["ATVUES"].split("+"))
    finir(o, "SM_C_Porteciel", 45000, 2048, pied=(-60, 330, .8), az=-38, el=44, vues=vues)

# ================================================================== 3. Dragon des sables
def braise(nom, taille, col, seuil=(.13, .03)):
    """Peau craquelee : la braise luit dans les joints, la ou la couleur de sommet porte de l'alpha."""
    k, p = CP._noeuds(nom)
    mp = k.n("Mapping")
    k.l(k.n("TexCoord").outputs["Object"], mp.inputs[0])
    mp.inputs["Scale"].default_value = (1 / taille,) * 3
    v = k.n("TexVoronoi", feature="DISTANCE_TO_EDGE")
    k.l(mp.outputs[0], v.inputs["Vector"])
    v.inputs["Scale"].default_value = 1
    a = k.n("Attribute", attribute_name="peint").outputs["Alpha"]
    m = k.math("MULTIPLY", k.ramp(v.outputs["Distance"], *seuil), a, clamp=True)
    p["C"] = k.mix(m, k.mix(k.math("MULTIPLY", k.ramp(v.outputs["Distance"], .30, .05), a), p["C"], k.mix(.5, p["C"], tuple(q * .35 for q in col))), tuple(col))
    ca = k.n("CombineColor")
    for s, q in zip(ca.inputs, (0.0, m, 0.0)):
        k.val(s, q)
    p["A"] = ca.outputs[0]


def plaques_dos(B, N, T, h, w, c0, c1, mat, couche=.5):
    """Lames osseuses plantees le long d'une echine, inclinees vers l'arriere."""
    V, F, K = [], [], []
    for b, n, t, h_, w_ in zip(B, N, T, h, w):
        s = unit(np.cross(t, n))
        n = unit(n - t * couche)
        o0 = len(V)
        for a, z in ((1.0, -.12), (.72, .45), (-.10, .82), (-.75, 1.0), (-.62, .55), (-1.0, -.12)):
            V.append(b + t * a * w_ + n * z * h_)
            K.append(mel(np.asarray(c0), c1, sstep(.25, .95, z)))
        for q in (1, -1):
            V.append(b - t * .1 * w_ + n * .28 * h_ + s * q * w_ * .34)
            K.append(np.asarray(c0) * 1.1)
        for i in range(6):
            j_ = (i + 1) % 6
            F += [(o0 + i, o0 + j_, o0 + 6), (o0 + j_, o0 + i, o0 + 7)]
    q = mesh("lames", V, F, M[mat])
    bpy_normales(q)
    return net(teint(q, np.array(K)), 25)


def dragon():
    reset()
    commun()
    PS.GR["degats"] = .6
    peinte("peint_ecaille", .56, edge=1.1, ao=16, bump=.7, bump_scale=.35, lo=.55, hi=1.3, genre=None)
    ecailles("peint_ecaille", 5.6, 1.0, (1, 1.25, 1.25), .50)
    peinte("peint_tete", .52, edge=1.2, ao=10, bump=.8, bump_scale=.5, lo=.55, hi=1.3, genre=None)
    ecailles("peint_tete", 3.0, .8, (1, 1, 1), .55)
    peinte("peint_plaque", .46, edge=1.5, ao=8, bump=.45, bump_scale=.6, lo=.55, hi=1.35, genre=None)
    peinte("peint_corne", .50, edge=1.2, ao=8, bump=.7, streak=(1, 1, .4), lo=.5, hi=1.3, genre="pierre")
    peinte("peint_membrane", .60, edge=.7, ao=9, bump=.5, bump_scale=.5, lo=.62, hi=1.3, genre=None)
    veines("peint_membrane", 13)
    BL = (.12, .46, 1.0)
    peinte("peint_gorge", .5, edge=.8, ao=9, bump=.6, lo=.6, hi=1.25, genre=None)
    braise("peint_gorge", 5.2, BL)
    peinte("peint_gueule", .32, lueur_=True, edge=.5, ao=8, bump=.5, genre=None)
    peinte("peint_oeil", .10, lueur_=True, edge=.2, ao=2, bump=0, genre=None)
    peinte("peint_etoffe", .92, edge=.9, ao=8, bump=.5, bump_scale=1.0, streak=(1, .5, .35), lo=.55, hi=1.25, genre="tissu")
    lueur("braise", BL, 1.2, lo=.45, hi=1.6, scale=.14, grain=.5)
    mk("joyau", (.030, .150, .460), .12, 0.0, emis=.22, edge=.4, cavity=.3, ao=4, cool=0, lo=.35, hi=1.9, scale=.3, grain=.6, genre=None)
    o = []
    g = np.random.default_rng(69)
    terre, terref, sable, ore, ventre, suie = (np.array(q) for q in ((.240, .088, .040), (.074, .027, .018), (.400, .245, .115), (.420, .235, .060), (.420, .285, .155), (.030, .021, .021)))
    corne, cornef = np.array((.300, .220, .135)), np.array((.055, .036, .028))
    COU = np.array([(56, 0, 140), (92, 0, 156), (122, 0, 180), (146, 0, 200), (158, 0, 205)], float)
    QUE = np.array([(-72, 0, 128), (-108, 0, 118), (-150, 0, 92), (-188, 0, 66), (-214, 0, 58)], float)
    EP, CO, CA, BO = (np.array(q, float) for q in ((60, 25, 138), (42, 36, 88), (66, 37, 32), (72, 38, 9)))
    HA, GE, JR, CH = (np.array(q, float) for q in ((-60, 23, 126), (-30, 34, 82), (-84, 33, 44), (-66, 34, 9)))
    # ---- corps
    L = [(ell3((46, 0, 132), (46, 33, 40)), 0), (ell3((0, 0, 126), (54, 29, 33)), 20), (ell3((-54, 0, 126), (40, 29, 34)), 20), (ell3((58, 0, 112), (34, 18, 24)), 14),
         (limb3(COU, [34, 25, 18, 15, 13]), 14), (limb3(QUE, [27, 20, 13, 7.5, 2.4]), 12),
         (miy(ell3((48, 27, 150), (27, 17, 23))), 12), (miy(ell3((-54, 23, 118), (28, 17, 30))), 12),
         (miy(limb3([EP, (EP + CO) / 2 + (-3, 2, 0), CO], [21, 17, 12.5])), 10), (miy(ell3(tuple(CO + (-3, 0, 0)), (12, 10.5, 12))), 4), (miy(limb3([CO, (CO + CA) / 2 + (2, 1, 0), CA], [12.5, 11, 8.2])), 5), (miy(ell3(tuple(CA), (9.0, 9.5, 9.0))), 3), (miy(limb3([CA, BO], [8.0, 8.6])), 3),
         (miy(limb3([HA, (HA + GE) / 2 + (4, 0, 0), GE], [26, 21, 14.5])), 10), (miy(limb3([GE, (GE + JR) / 2 + (-3, 0, -1), JR], [14.5, 11.5, 8.0])), 6), (miy(ell3(tuple(JR + (-3, 0, 1)), (9.5, 8.0, 10))), 3), (miy(limb3([JR, CH], [8.4, 8.2])), 3)]
    for x, z in ((34, 170), (6, 160), (-24, 157), (-54, 159)):
        L.append((ell3((x, 0, z), (13, 5.5, 5)), 6))
    v = fonds(L, 2.3, 8)
    D = ronge(v.D, v, 1.9, 22, 3, 1.4)
    corps = v.mesh(D, M["peint_ecaille"], 7600, 1)
    AX = np.concatenate([QUE[::-1], [(-30, 0, 128), (15, 0, 132)], COU])
    sa = np.r_[0, np.cumsum(np.linalg.norm(np.diff(AX, axis=0), axis=1))]
    LT = sa[-1]
    Xa = np.stack([np.interp(np.linspace(0, LT, 220), sa, AX[:, k]) for k in range(3)], 1)

    def le_long(P):
        P = np.asarray(P, float)
        return np.concatenate([((q[:, None] - Xa[None]) ** 2).sum(2).argmin(1) for q in np.array_split(P, max(1, len(P) // 4000))]) / 219 * LT

    def dessous(P, N, s):
        i = np.clip((s / LT * 219).astype(int), 1, 218)
        T_ = unit(Xa[i + 1] - Xa[i - 1])
        B_ = unit(np.stack([T_[:, 2], 0 * T_[:, 0], -T_[:, 0]], 1))
        return sstep(.50, .78, (N * B_).sum(1)) * (np.abs(P[:, 1]) < 26) * (((P - Xa[i]) * B_).sum(1) > 0) * ((np.abs(P[:, 1]) < 13) | (P[:, 2] > 84))
    P, N = getV(corps).astype(float), getN(corps).astype(float)
    s = le_long(P)
    w = dessous(P, N, s)
    f = (s / 9.5) % 1
    setV(corps, P + N * (w * (1.8 * f - .9) + (1 - w) * .8 * fbm(P / 10, 3, 5))[:, None])
    fige(tailler(corps, 6, .22, 32, 3))

    def cuir_(P, N):
        x, y, z = P.T
        s = le_long(P)
        c = mel(terre, terref, sstep(-.05, .28, fbm(P / 28, 3, 4)) * .7)
        c = mel(c, sable, sstep(.40, -.35, N[:, 2]) * (.45 + .5 * sstep(.0, .3, fbm(P / 17 + 5, 3, 9))) * .75)      # flancs de sable
        ba = sstep(.25, .75, np.sin(s / 15.5 + 1.2 * fbm(P / 24, 2, 7)))      # bandes sombres du dos et de la queue
        c = mel(c, terref * .8, ba * sstep(-.1, .55, N[:, 2]) * .75)
        c = mel(c, suie, sstep(34, 6, z) * .75)                  # pattes noircies
        w = dessous(P, N, s)
        c = mel(c, ventre * (.50 + .60 * ((s / 9.5) % 1))[:, None] * (1 + .4 * fbm(P / 7, 2, 6))[:, None], w * .92)
        cic = sstep(.80, .92, fbm(P * (1, .3, .3) / 13 + 11, 2, 31, ridged=True)) * sstep(.1, .3, fbm(P / 45, 2, 12))
        return mel(c, (.330, .190, .140), cic * .55)
    o.append(teint(corps, cuir_))

    def partie(P):
        x, y, z = np.asarray(P, float).T
        a = np.abs(y)
        g_ = np.full(len(P), "", object)
        g_[(x < -92) & (a < 25) & (z > 126 + (x + 90) * .62 - 32)] = "QUEUE"
        br = (z < 100 + .25 * (x - 50)) & (x > 14) & (a > 10)
        ja = (z < 98 - .45 * (x + 50)) & (x < -8) & (a > 10) & (g_ == "")
        for q, k in ((br, "BR"), (ja, "JA")):
            g_[q & (y > 0)], g_[q & (y < 0)] = k + "G", k + "D"
        return g_
    eti(corps, partie)
    # ---- pattes griffues
    for B, doigts, nm in ((BO, (((22, -11), 5.0, 14), ((27, -1), 5.6, 16), ((23, 10), 5.0, 14), ((3, 17), 4.2, 11)), "AV"), (CH, (((24, -9), 5.2, 13), ((29, 1), 5.8, 15), ((24, 11), 5.2, 13), ((-17, -4), 4.2, 10)), "AR")):
        pied, gr = [(ell3(tuple(B + (3, 0, -1)), (12, 11, 8)), 0)], []
        for (dx, dy), r, l in doigts:
            b, u = B + (2, 0, -1), unit(np.array((dx, dy, 0.0)))
            e_ = np.array((B[0] + dx, B[1] + dy, r * .82))
            m_ = (b + e_) / 2 + (0, 0, 3.4)
            pied += [(limb3([b, m_, e_], [6.8, r, r]), 2.5), (ell3(tuple(m_ + (0, 0, -1)), (r * 1.2, r * 1.15, r * 1.1)), 1.6), (ell3(tuple(e_), (r * 1.18, r * 1.1, r * .95)), 1.6)]
            gr.append((spline([e_ + u * 2 + (0, 0, 2.2), e_ + u * (l * .5) + (0, 0, 4.6), e_ + u * l + (0, 0, 1.8), e_ + u * l * 1.2 + (0, 0, -3.6)], 6), [r * .82, r * .72, r * .42, .22], cornef, corne))
        vp = fonds(pied, 1.15, 4)
        q = vp.mesh(ronge(vp.D, vp, .8, 7, 5, .9), M["peint_tete"], 740, 1)
        tailler(q, 3.4, .3, 28, 5)
        P = getV(q)
        P[:, 2] = np.maximum(P[:, 2], 0)
        setV(q, P)
        teint(q, lambda P, N: mel(mel(terre * .9, suie, sstep(-.15, .22, fbm(P / 7, 3, 6))), sable * .8, sstep(9, 2, P[:, 2]) * .6))
        c_ = tuyaux(gr, "peint_corne", 7, 60)
        c_.data.color_attributes.remove(c_.data.color_attributes["tt"])
        P = getV(c_)
        P[:, 2] = np.maximum(P[:, 2], .1)
        setV(c_, P)
        for w in (q, c_):
            r = reflet(w)
            o += [eti(fige(w), nm + "G"), eti(fige(r), nm + "D")]
    # ---- tete de lezard cornu : courte, large, la couronne d'epines en arriere
    tt = []
    Lt = [(ell3((4, 0, 3), (24, 21, 17)), 0), (limb3([(14, 0, 2), (40, 0, -3), (64, 0, -8)], [17.5, 13.5, 9.6]), 8), (ell3((66, 0, -6.5), (9.0, 10.5, 7.4)), 5), (miy(limb3([(6, 13, 15), (24, 14.5, 14), (40, 8, 6)], [7, 6.4, 2.4])), 4), (miy(ell3((6, 18, -5), (17, 8, 10))), 6),
          (limb3([(18, 0, 15), (42, 0, 8), (60, 0, 1)], [5, 3.4, 2.2]), 4), (miy(ell3((70, 5.6, .5), (4.6, 3.2, 3.2))), 2.5), (ell3((58, 0, 4), (6, 4, 5)), 3),
          ("-", miy(ell3((26, 18.0, 6.0), (7.6, 5, 5.0))), 2), ("-", miy(ell3((74.5, 5.8, -2.2), (4.2, 2.2, 2.4))), 1.2), ("-", ell3((40, 0, -17.5), (40, 11, 6.5)), 2), ("-", miy(ell3((42, 15, -1), (15, 3.5, 3))), 3)]
    vt = fonds(Lt, 1.15, 5)
    Dt = ronge(vt.D, vt, 1.1, 10, 5, 1.3)
    crane = vt.mesh(Dt, M["peint_tete"], 2900, 1)
    vj = fonds([(limb3([(-4, 0, -13), (28, 0, -21.5), (58, 0, -21)], [11.5, 9.6, 7.2]), 0), (ell3((59, 0, -20), (8.2, 9.2, 6)), 4), (miy(limb3([(-4, 15, -8), (20, 12, -17)], [6.5, 5.4])), 5), ("-", ell3((36, 0, -13.2), (35, 7.6, 6.0)), 2)], 1.15, 5)
    mach = vj.mesh(ronge(vj.D, vj, .9, 9, 8, 1.0), M["peint_tete"], 1150, 1)

    def peau_t(P, N):
        c = mel(terre * 1.05, terref, sstep(-.05, .28, fbm(P / 13, 3, 4)) * .75)
        c = mel(c, sable, sstep(.05, .3, fbm(P / 9 + 5, 3, 9)) * .55 + sstep(-.2, -.9, N[:, 2]) * .5)
        c = mel(c, suie, gs(P * (1, 0, 1) + (0, 1, 0) * np.abs(P[:, 1])[:, None], (28, 17, 6), (11, 9, 7)) * .9 + sstep(58, 74, P[:, 0]) * .55)
        ded = (np.abs(P[:, 1]) < 11) * sstep(-9.5, -12, P[:, 2]) * sstep(-20.5, -17, P[:, 2]) * (P[:, 0] > 2) * (P[:, 0] < 74) * (np.abs(N[:, 2]) > .3)
        return mel(c, (.090, .020, .024), ded)
    for q, nm in ((crane, "TETE"), (mach, "MACH")):
        relief(q, .5, 5, 5, 3, .5, 7)
        tailler(q, 4.4, .32, 26, 5)
        tt.append(eti(teint(fige(q), peau_t), nm))
    lu = lambda P, N: .75 * sstep(26, 2, P[:, 0])
    tt.append(eti(net(teint(H.blob((18, 0, -12.5), (22, 10, 4), "peint_gueule", sub=2), lambda P, N: mel((.110, .018, .024), BL, sstep(26, 2, P[:, 0]))[:, :3], lu), 0), "TETE"))
    tt.append(eti(teint(tuyaux([(spline([(4, 0, -15), (26, 0, -14.6), (44, 0, -14.2), (54, 0, -12.6)], 7), [5.8, 6.0, 4.4, .6], (.150, .030, .040), (.230, .050, .060))], "peint_gueule", 7), lambda P, N: mel((.190, .045, .060), BL, sstep(24, 2, P[:, 0]) * .8), lambda P, N: .5 * sstep(20, 2, P[:, 0])), "MACH"))
    dh, dj = [], []
    for i in range(20):                                         # crocs
        s = 1 if i % 2 else -1
        k = (i // 2) / 9
        a = PI * .5 * (1 - min(1, max(0, (k - .80) / .20)))
        x = 22 + 48 * min(k, .86) / .86 + 2.6 * max(0, k - .86) / .14
        y = s * (11.0 - 2.6 * k) * (1 if k < .86 else .55)
        h = g.uniform(4.5, 7.0) + 5.5 * math.exp(-((k - .76) / .08) ** 2)
        dh.append(((x, y, -9.6 - .8 * k), (.12, s * .12, -1), h))
        if i % 3:
            dj.append(((x - 3.5, y * .92, -18.0), (.16, s * .16, 1), h * .75))
    for d, nm in ((dh, "TETE"), (dj, "MACH")):
        tt.append(eti(epines([q[0] for q in d], [q[1] for q in d], [q[2] for q in d], 2.0, "peint_corne", (.150, .105, .060), (.480, .400, .270), 5, 3, .10, (-1, 0, 0)), nm))
    for s in (1, -1):
        c, n = np.array((26.0, s * 14.6, 5.6)), unit((.40, s, .18))
        b = H.blob(tuple(c), (5.4, 4.6, 4.6), "peint_oeil", sub=2)
        w = unit(np.cross((0, 0, 1), n))
        h = np.cross(n, w)

        def oeil(P, N, c=c, n=n, w=w, h=h):
            q = P - c
            a, b_ = q @ w, q @ h
            col = mel((.30, .70, 1.0), (.050, .200, .600), sstep(1.6, 3.9, np.hypot(a, b_)))
            return mel(col, (.004, .004, .006), np.maximum(sstep(1.0, .75, np.hypot(a / .85, b_ / 3.6)), 1.0 * (q @ n < 0)))
        tt.append(eti(fige(net(teint(b, oeil, lambda P, N, c=c, n=n: .8 * ((P - c) @ n > 0)), 0)), "TETE"))
        # grandes cornes couchees, baguees d'or
        X = spline([(-4, s * 14, 15), (-26, s * 23, 27), (-58, s * 30, 32), (-90, s * 29, 42), (-108, s * 24, 60)], 16)
        k = np.linspace(0, 1, 16)
        R_ = np.interp(k, [0, .2, .6, .9, 1], [10.0, 8.6, 5.8, 2.6, .4]) * (1 + .07 * np.sin(np.arange(16) * 2.6))
        c_ = tuyaux([(X, R_, cornef * 1.2, corne)], "peint_corne", 8, 40)
        relief(c_, .5, 6, 3 + s, 3, .5, 7)
        tt.append(eti(fige(c_), "TETE"))
        for i, k in ((4, 1.18), (5, 1.18), (10, 1.2)):
            d = unit(X[i + 1] - X[i - 1])
            u = unit(np.cross(d, (0, 0, 1)))
            a = np.linspace(0, TAU, 9)[:-1]
            Nn = u[None] * np.cos(a)[:, None] + np.cross(d, u)[None] * np.sin(a)[:, None]
            tt.append(eti(sangle(X[i] + Nn * R_[i] * 1.02, Nn, 1.7, 1.3, "or_p", ferme=True), "TETE"))
        ep_ = []
        for (x, y, z), d, l, r in (((-10, 17, 4), (-.90, .70, .10), 34, 6.0), ((-4, 20, -6), (-.72, .85, -.18), 27, 5.2), ((-10, 12, -14), (-.85, .55, -.45), 17, 4.0), ((8, 17, 15), (-.70, .45, .75), 13, 4.0), ((22, 15, 17), (-.65, .35, .80), 8, 2.8)):
            d = unit((d[0], d[1] * s, d[2]))
            b = np.array((x, y * s, z), float)
            ep_.append((z, tuyaux([(np.array([b - d * 4, b + d * l * .4, b + d * l * .8 + (0, 0, 2), b + d * l * 1.08 + (0, 0, 6)]), [r, r * .8, r * .4, .2], cornef * 1.3, corne)], "peint_corne", 6, 40)))
        for z, q in ep_:
            tt.append(eti(q, "MACH" if z < -10 else "TETE"))
    tt.append(eti(epines([(60, 0, 6), (-14, 0, 17), (0, 0, 19)], [(.1, 0, 1), (-.8, 0, .6), (-.6, 0, .8)], [12, 20, 14], [3.6, 4.6, 4.0], "peint_corne", cornef * 1.3, corne, 6, 3, .2, (-1, 0, 0)), "TETE"))
    # bijoux du museau : deux bandes d'or, une goutte de braise au front, chaines jusqu'aux cornes
    for x, w in ((46, 2.0), (52, 1.1)):
        X, N = anneau(vt, Dt, (x, 0, -4), (1, 0, -.15), 13, .4, 30, -1.9, 1.9)
        tt.append(eti(sangle(X, N, w, 1.2, "or_p"), "TETE"))
    p, n = colle(vt, Dt, [(17, 0, 22)], .2)
    for q in cabochon(p[0], 8, 10.5, "joyau", "or_p", tuple(n[0]), 4.0, 12, .8):
        tt.append(eti(q, "TETE"))
    for s in (1, -1):
        X = spline([p[0] + (0, s * 4, 0), (4, s * 13, 20), (-14, s * 19, 27), (-24, s * 23, 30)], 9)
        X[:, 2] -= 1.5 * np.sin(np.linspace(0, PI, 9))
        tt.append(eti(net(tube(X, [.75] * 9, 4, M["or_p"]), 50), "TETE"))
    P, N = surface(crane, 2600, 5, lambda P: (P[:, 2] > 2) * 1.0 + .5 * (P[:, 0] < 10))
    k = espace(P, 5.2)
    k = [i for i in k if np.linalg.norm(P[i] - (17, 0, 21)) > 9 and np.linalg.norm(P[i] * (1, 0, 1) + (0, abs(P[i][1]), 0) - (26, 16, 6)) > 8 and abs(P[i][0] - 48) > 7][:80]
    tt.append(eti(touffes(P[k], unit(np.array((-1, 0, .10)) - N[k] * (N[k] @ np.array((-1, 0, .10)))[:, None] * .9), N[k], g.uniform(7, 11, len(k)), g.uniform(2.6, 3.6, len(k)), "peint_plaque", terre * .9, ore * 1.0, 4, 3, .26), "TETE"))
    o += bouge(tt, (0, 14, 0), (152, 0, 205), .78)
    # ---- gorge craquelee : la braise bleue couve dessous
    vg = fonds([(limb3([(172, 0, 183), (156, 0, 182), (138, 0, 176), (116, 0, 156), (98, 0, 136)], [3, 10, 13, 13, 6]), 0)], 1.5, 5)
    q = vg.mesh(ronge(vg.D, vg, .9, 8, 4, .9), M["peint_gorge"], 900, 1)
    o.append(eti(fige(teint(q, lambda P, N: mel(ventre * .8, suie, sstep(-.1, .3, fbm(P / 8, 3, 5)) * .7), lambda P, N: sstep(12.5, 5, np.abs(P[:, 1])) * sstep(98, 116, P[:, 0]))), "GORGE"))
    # ---- ailes atrophiees : trois doigts, une voile fripee bleu nuit
    A0, A1 = np.array((34, 25, 158.0)), np.array((16, 50, 186.0))
    DG = [ligne([A1, np.array((-10, 74, 206.0)), np.array((-44, 84, 208.0))]), ligne([A1, np.array((-20, 68, 188.0)), np.array((-54, 74, 178.0))]), ligne([A1, np.array((-18, 56, 172.0)), np.array((-44, 56, 154.0))])]
    LG = [(np.array([A0, (A0 + A1) / 2 + (-2, 3, 0), A1]), [8.5, 6.5, 5.5], terre, terref)] + [(X(np.linspace(0, 1, 6)), [4.6, 3.2, 2.6, .5], terref, corne) for X in DG]
    q = tuyaux(LG, "peint_plaque", 6, 60)
    q.data.color_attributes.remove(q.data.color_attributes["tt"])
    r = reflet(q)
    o += [eti(fige(q), "AIG"), eti(fige(r), "AID")]
    for A, B, sd in ((DG[0], DG[1], 3), (DG[1], DG[2], 4)):
        q = panneau(A, B, "AIG", 7, 6, .30, .12, 1.0, sd, .20, c=(.040, .055, .130))
        r = reflet(q)
        Q = get_col(r, "anim")
        Q[:, 1] = ETIQ.index("AID") / 64
        set_col(r, "anim", Q)
        o += [q, fige(r)]
    # ---- lames de l'echine
    def dos(s):
        c = np.stack([np.interp(s, sa, AX[:, k]) for k in range(3)], -1)
        t_ = unit(np.stack([np.interp(s + 3, sa, AX[:, k]) for k in range(3)], -1) - np.stack([np.interp(s - 3, sa, AX[:, k]) for k in range(3)], -1))
        n = unit(np.stack([-t_[..., 2], 0 * t_[..., 0], t_[..., 0]], -1))
        d = np.zeros(len(c))
        for _ in range(40):
            f = v.at(D, c + n * d[:, None])
            d = d - np.minimum(f, 6) * .9 * (np.abs(f) > .3)
        return c + n * d[:, None], n, t_
    S_ = np.arange(6, LT - 8, 11.5)
    B_, N_, T_ = dos(S_)
    hh = np.interp(S_, [0, 60, 150, 220, 290, LT - 40, LT], [7, 13, 17, 21, 27, 24, 14]) * g.uniform(.85, 1.15, len(S_))
    B_[:, 1] += np.where(np.arange(len(S_)) % 2, 1.6, -1.6)
    o.append(eti(plaques_dos(B_, N_, T_, hh, hh * .48, terref * 1.1, ore * .95, "peint_plaque"), partie))
    # ---- ecailles en tuiles
    def ou(P):
        s = le_long(P)
        return np.clip(1 - dessous(P, unit(P - Xa[np.clip((s / LT * 219).astype(int), 0, 219)]), s), 0, 1) * (P[:, 2] > 50)
    P, N = surface(corps, 9000, 9, ou)
    s = le_long(P)
    i = np.clip((s / LT * 219).astype(int), 1, 218)
    T_ = unit(Xa[i + 1] - Xa[i - 1])
    pa = partie(P)
    pat = np.isin(pa, ("BRG", "BRD", "JAG", "JAD"))
    d = np.where(pat[:, None], np.array((-.30, 0, -1.0)), -T_ + (0, 0, -.25))
    d = unit(d - N * ((d * N).sum(1) * .92)[:, None])
    z_ = np.interp(s, [0, 60, 160, 260, LT - 90, LT], [4.0, 6.0, 9.5, 11, 9, 6])
    z_ = np.where(pat, np.interp(P[:, 2], [50, 80, 110], [5, 7, 9.5]), z_)
    prises, cell = [], {}
    for a in range(len(P)):
        c = tuple(np.floor(P[a] / 12).astype(int))
        vo = [b for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) for b in cell.get((c[0] + x, c[1] + y, c[2] + z), ())]
        if all(((P[b] - P[a]) ** 2).sum() > (.84 * max(z_[a], z_[b])) ** 2 for b in vo):
            cell.setdefault(c, []).append(a)
            prises.append(a)
    k = np.array(prises)[:640]
    c0 = cuir_(P[k], N[k])
    do = (sstep(.18, .34, fbm(P[k] / 26 + 3, 3, 44)) + (g.random(len(k)) < .07) * (N[k][:, 2] > .1)).clip(0, 1)      # nappes d'ecailles dorees
    c0 = mel(c0, ore * .8, do * .75)
    o.append(eti(fige(touffes(P[k] + N[k] * 1.3, d[k] + N[k] * .10, N[k], z_[k] * g.uniform(1.35, 1.75, len(k)), z_[k] * .64, "peint_plaque", c0 * .8, mel(c0 * 1.6 + .015, ore * 1.25, .25 + do * .7), 8, 3, .30)), partie))
    # ---- or et etoffe : gorgerin, bracelets, deux pans bleu nuit
    AXC = unit(np.array((.80, 0, .60)))
    c0 = np.array((104.0, 0, 164.0))
    X, N = anneau(v, D, c0, AXC, 26, 1.0, 60)
    # le gorgerin passe par-dessus la gorge
    X += N * (4.5 * sstep(.2, -.8, N[:, 2]))[:, None]
    for off, w, e in ((-6.5, 2.2, 2.2), (0, 4.2, 1.6), (6.0, 2.0, 2.0)):
        o.append(eti(sangle(X + AXC * off + N * (.10 * abs(off)), N, w, e, "or_p", ferme=True), "P1"))
    k = [i for i in range(26) if N[i][2] < .35]
    q = epines(X[k] - AXC * 7 + N[k] * 1.5, N[k] * .25 - AXC * .75 + (0, 0, -.55), 13, 3.4, "peint_plaque", ore * .8, ore * 1.3, 4, 2, .1, (0, 0, -1))
    o.append(eti(q, "P1"))
    k = int(np.argmin(X[:, 2]))
    for q in cabochon(X[k] + N[k] * 1.4, 9, 12, "joyau", "or_p", tuple(N[k]), 4.0, 12, .8):
        o.append(eti(q, "P1"))
    for s in (1, -1):
        t = np.linspace(0, 1, 11)                               # pan bleu nuit : du gorgerin a l'epaule, puis il pend au flanc
        L_ = spline([(97, s * 17, 182), (76, s * 25, 184), (52, s * 38, 172), (28, s * 42, 152), (8, s * 44, 128), (0, s * 45, 100)], 11)
        L2, N2 = colle(v, D, L_, 3.4)
        k = sstep(.85, .55, t)[:, None]
        L_, N2 = L_ * (1 - k) + L2 * k, unit(N2 * k + np.array((0, s, 0)) * (1 - k))
        S2 = unit(np.cross(np.gradient(L_, axis=0), N2))
        G = np.stack([L_ + S2 * (j_ * (6.0 + 5.5 * t))[:, None] + N2 * (1.5 * np.sin(t * 13 + j_ * 2.2))[:, None] for j_ in (-1, -.35, .35, 1)], 1)
        G[-1, :, 2] += np.array((5, -9, 3, -7))
        q = feuille3(G, 1.1, "peint_etoffe")
        teint(q, lambda P, N: np.array((.026, .040, .115)) * (1 + .6 * fbm(P / 9, 3, 5) + 1.3 * (np.abs(np.mod(P[:, 0] + P[:, 2], 17) - 8.5) < 1.0))[:, None])
        set_col(q, "tt", np.tile(np.repeat(t, 4), 2).astype(np.float32))
        o.append(eti(fige(q), "BARBE"))
        a = np.linspace(.35, 2.6, 5)
        o.append(eti(epines(np.stack([-196 - 4.5 * np.arange(5), s * (5.5 - .7 * np.arange(5)), 63 - 1.0 * np.arange(5)], 1), np.stack([-1.0 + 0 * a, s * (1.0 + 0 * a), .25 * np.sin(a * 3)], 1), [17, 21, 19, 14, 10], 3.6, "peint_corne", cornef * 1.3, corne, 5, 4, .1, (-1, 0, 0)), "QUEUE"))
        for c, ax, nm, w in ((CO * .42 + CA * .58, CA - CO, "BR", 3.4), (CO * .30 + CA * .70, CA - CO, "BR", 1.6), (JR * .55 + CH * .45, CH - JR, "JA", 3.2)):
            Y, Nn = anneau(v, D, c * (1, s, 1), ax * (1, s, 1), 12, .5, 22)
            o.append(eti(sangle(Y, Nn, w, 1.4, "or_p", ferme=True), nm + ("G" if s > 0 else "D")))
    # ---- flammes bleues, cachees dans le corps : elles n'en sortent qu'a l'appel
    for x0, z0, n_, nm in ((-52, 100, 11, "BA"), (0, 99, 12, "BB"), (46, 101, 12, "BC")):
        P = np.stack([x0 + g.uniform(-17, 17, n_), g.uniform(-9, 9, n_), z0 + g.uniform(-3, 3, n_)], 1)
        o.append(eti(fige(net(brins(P, np.stack([-.18 + 0 * P[:, 0], P[:, 1] * .02, 1 + 0 * P[:, 0]], 1), g.uniform(34, 52, n_), g.uniform(5.0, 8.0, n_), BL, BL, "braise", 0, 4, 5, .5, (.5, 1, .7, .05), .3), 0)), nm))
    o.append(eti(fige(net(brins([(108, 0, 170), (110, 3, 170), (110, -3, 171)], [(1, 0, .82), (1, .03, .84), (1, -.03, .80)], (46, 38, 36), (5.5, 4, 4), BL, BL, "braise", 0, 4, 6, .6, (.4, 1, .8, .05), .4), 0)), "BD"))
    finir(o, "SM_C_Dragon", 35000, 2048, pied=(0, 120, .5), az=-38, el=20, vues=(("jeu", -38, 34), ("face", -28, 8, .46, (150, 0, 195)), ("cote", -90, 4), ("dos", 140, 30), ("gauche", 62, 16, .8, (20, 0, 110)), ("dessus", -90, 80)))

# ================================================================== 4. Figurant : le costume vide
def raye(nom, c0, c1, rough=.86, large=.5, **kw):
    """Etoffe a rayures nettes : l'attribut champ2 porte la place en travers des raies (rouge) et leur presence (vert)."""
    peinte(nom, rough, **{**dict(edge=1.0, ao=8, bump=.45, bump_scale=1.1, streak=(1, 1, .3), lo=.55, hi=1.25, genre="tissu"), **kw})
    k, p = CP._noeuds(nom)
    sp = k.n("SeparateColor")
    k.l(k.n("Attribute", attribute_name="champ2").outputs["Color"], sp.inputs[0])
    f = k.math("MULTIPLY", k.math("ABSOLUTE", k.math("SUBTRACT", k.math("FRACT", k.math("ADD", sp.outputs[0], k.math("MULTIPLY", k.math("SUBTRACT", k.noise(.22, 2, seed=4), .5), .20))), .5)), 2.0)
    m = k.math("MULTIPLY", k.ramp(f, large - .05, large + .05), sp.outputs[1])
    p["C"] = k.mix(1.0, p["C"], k.mix(m, tuple(c0), tuple(c1)), "MULTIPLY")


def raies(o, f, g=1.0):
    P, N = getV(o).astype(float), getN(o).astype(float)
    C_ = np.zeros((len(P), 4), np.float32)
    C_[:, 0], C_[:, 1], C_[:, 3] = f(P, N), g(P, N) if callable(g) else g, 1
    set_col(o, "champ2", C_)
    return o


def autour_axe(P, X):
    """Angle plie (0 dehors, 1 dedans) et place le long d'une ligne brisee, pour tourner des raies autour d'un membre."""
    X = np.asarray(X, float)
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]
    Y = np.stack([np.interp(np.linspace(0, L[-1], 60), L, X[:, k]) for k in range(3)], 1)
    i = ((P[:, None] - Y[None]) ** 2).sum(2).argmin(1)
    T_ = unit(np.gradient(Y, axis=0))[i]
    d = P - Y[i]
    d = unit(d - T_ * (d * T_).sum(1)[:, None])
    u = unit(np.array((1.0, 0, 0)) - T_ * T_[:, :1])
    w = np.cross(T_, u)
    return np.abs(np.arctan2((d * w).sum(1), (d * u).sum(1))) / PI, i / 59


def lame2(a, b, plat, w, e, mat, c, prof=(1, .92, .8, .55, .03)):
    """Lame a losange : a garde, b pointe, plat : sens de la largeur."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = unit(b - a)
    s = unit(np.asarray(plat, float) - d * (np.asarray(plat, float) @ d))
    n = np.cross(d, s)
    V = [a + (b - a) * t + q * r for t, r in zip(np.linspace(0, 1, len(prof)), prof) for q in (s * w, n * e, -s * w, -n * e)]
    m = len(prof)
    F = [(i * 4 + k, i * 4 + (k + 1) % 4, i * 4 + 4 + (k + 1) % 4, i * 4 + 4 + k) for i in range(m - 1) for k in range(4)] + [(3, 2, 1, 0)]
    q = mesh("lame", V, F, M[mat])
    bpy_normales(q)
    return net(teint(q, c), 20)


def figurant():
    reset()
    commun()
    PS.GR["degats"] = .55
    IV, NO = (.560, .500, .390), (.026, .022, .026)
    raye("peint_raye", NO, IV)
    raye("peint_pantalon", NO, (.190, .165, .130), large=.72)
    peinte("peint_noir", .84, edge=1.3, ao=7, bump=.5, bump_scale=1.0, streak=(1, 1, .3), lo=.5, hi=1.4, genre="tissu")
    peinte("peint_blanc", .74, edge=.9, ao=5, bump=.4, bump_scale=.8, lo=.55, hi=1.15, genre="tissu")
    peinte("peint_masque", .34, edge=1.0, ao=5, bump=.25, lo=.7, hi=1.1, genre="pierre")
    peinte("peint_verni", .30, edge=1.4, ao=6, bump=.2, genre="cuir")
    peinte("peint_lame", .36, .75, edge=1.8, ao=4, genre=None)
    peinte("peint_ombre", .95, edge=.1, ao=3, bump=0, genre=None)
    lueur("rampe", (.92, .60, .24), .42, lo=.6, hi=1.3)
    o = []
    g = np.random.default_rng(34)
    noir, ivo, suie = np.array((.034, .029, .033)), np.array((.500, .440, .335)), np.array((.012, .010, .013))
    EP, CO, PO = np.array((-1, 18.5, 130.0)), np.array((-4, 26, 106.0)), np.array((8, 31, 84.0))
    HA, GE, CH = np.array((0, 8.5, 84.0)), np.array((3, 10, 46.0)), np.array((-2, 10.5, 12.0))
    # ---- le costume : un volume creux, tenu par personne
    L = [(ell3((-1, 0, 118), (12.5, 17.5, 19)), 0), (ell3((0, 0, 100), (9.8, 13, 13)), 6), (miy(ell3((-1, 16.5, 129), (8.6, 8.4, 7.2))), 5), (limb3([(-1, 0, 130), (0, 0, 139)], [10, 7.6]), 4),
         (miy(limb3([EP, EP * .5 + CO * .5 + (0, 1.0, 0), CO], [7.4, 6.8, 5.6])), 3), (miy(limb3([CO, CO * .5 + PO * .5, PO], [5.6, 5.4, 6.6])), 2), ("-", ell3((1.5, 0, 143), (6.6, 6.6, 12)), 1.2), ("-", miy(ell3(tuple(PO + (1.8, 1, -4)), (4.4, 4.4, 5.4))), .8)]
    v = fonds(L, .95, 4)
    D = ronge(v.D, v, .9, 8, 4, .5)
    haut_ = v.mesh(D, M["peint_raye"], 2300, 1)
    fige(tailler(haut_, 4.2, .25, 28, 3))
    SL = np.array([EP + (0, -2, 5), EP, CO, PO, PO + (2, 1, -5)])

    def partie(P):
        x, y, z = np.asarray(P, float).T
        a = np.abs(y)
        g_ = np.full(len(P), "", object)
        br = a > 15.5 + .10 * np.clip(118 - z, 0, 40)
        g_[br & (y > 0)], g_[br & (y < 0)] = "BRG", "BRD"
        return g_

    def ph(P, N):
        Q = P * (1, 0, 1) + (0, 1, 0) * np.abs(P[:, 1])[:, None]
        a, _ = autour_axe(Q, SL)
        return np.where(np.isin(partie(P), ("BRG", "BRD")), a * 5.0, np.abs(np.arctan2(P[:, 1], P[:, 0] + 1)) / PI * 9.0 + .25)
    creux_ = lambda P: sstep(140, 134, P[:, 2]) + (np.hypot(P[:, 0] - 1, P[:, 1]) > 7.4)
    raies(teint(haut_, lambda P, N: np.ones(3) * (.95 + .5 * fbm(P / 9, 3, 5))[:, None] * np.where((np.hypot(P[:, 0] - 1.5, P[:, 1]) < 7.0) & (P[:, 2] > 131), .05, 1.0)[:, None]), ph, lambda P, N: ((np.abs(P[:, 1]) > 4.4) | (P[:, 0] < 0)) * (np.abs(np.abs(P[:, 1]) - 15.5 - .10 * np.clip(118 - P[:, 2], 0, 40)) > 2.6) * 1.0)      # emmanchures noires
    o.append(eti(haut_, partie))
    L = [(ell3((0, 0, 88), (10.2, 13, 8.5)), 0), (miy(limb3([HA, HA * .5 + GE * .5 + (.6, .4, 0), GE], [9.0, 8.0, 6.6])), 4), (miy(limb3([GE, GE * .5 + CH * .5, CH], [6.6, 5.8, 5.0])), 2)]
    vb = fonds(L, .95, 4)
    Db = ronge(vb.D, vb, .8, 7, 5, .6)
    bas_ = vb.mesh(Db, M["peint_pantalon"], 1500, 1)
    P, N = getV(bas_).astype(float), getN(bas_).astype(float)
    setV(bas_, P + N * (.55 * np.sin(P[:, 2] * .75 + P[:, 0] * .5) * sstep(50, 22, P[:, 2]))[:, None])      # l'etoffe tire-bouchonne
    fige(tailler(bas_, 4.0, .25, 28, 5))
    JL = np.array([HA + (0, 0, 8), GE, CH])
    raies(teint(bas_, lambda P, N: np.ones(3) * (.95 + .5 * fbm(P / 9, 3, 6))[:, None]), lambda P, N: autour_axe(P * (1, 0, 1) + (0, 1, 0) * np.abs(P[:, 1])[:, None], JL)[0] * 6)
    jam = lambda P: np.where(P[:, 2] < 84, np.where(P[:, 1] > 0, "JAG", "JAD"), "").astype(object)
    o.append(eti(bas_, jam))
    # ---- souliers vernis et guetres
    vs = fonds([(limb3([(-6, 0, 4.4), (4, 0, 4.0), (13, .6, 3.2)], [4.2, 4.3, 2.8]), 0), (ell3((-2, 0, 9), (4.8, 4.2, 5)), 3), ("-", box((0, 0, -10), (40, 20, 10)), .3)], .55, 3)
    so = vs.mesh(ronge(vs.D, vs, .3, 4, 5, .4), M["peint_verni"], 300, 1)
    fige(tailler(so, 2.2, .25, 26, 5))
    teint(so, lambda P, N: mel(noir * .9, ivo * .5, sstep(.72, .9, fbm(P / 4, 3, 5, ridged=True)) * .5))
    gu = lathe([(4.9, 5.2), (5.5, 6.0), (5.1, 9), (5.0, 13), (5.4, 18.5), (4.9, 19.0)], 12, M["peint_blanc"], cap=False)
    P = getV(gu)
    P[:, 0] = P[:, 0] * 1.12 + np.where(P[:, 2] < 8, 1.6 * (P[:, 0] > 0), 0)
    setV(gu, P)
    teint(gu, lambda P, N: ivo * (1 + .5 * fbm(P / 4, 3, 4) - .45 * sstep(9, 5, P[:, 2]))[:, None])
    for s in (1, -1):
        for q in (so, gu):
            r = copy(q)
            for k in ("net", "fige"):
                if k in q:
                    r[k] = 1
            Q = getV(r) @ rot(0, 0, 8 * s).T + (CH[0] + .5, CH[1] * s, 0)
            setV(r, Q)
            o.append(eti(fige(net(r, 34)), "PIG" if s > 0 else "PID"))
        X = np.array([(CH[0] + 1.0, s * (CH[1] + 5.6), z) for z in (8, 11.2, 14.4, 17.4)])
        o.append(eti(rivets_(X, np.tile((.1, s, 0), (4, 1)), .75, "or_p", 5), "PIG" if s > 0 else "PID"))
    for q in (so, gu):
        bpy.data.objects.remove(q)
    # ---- gants blancs, vides eux aussi : le droit serre la dague, le gauche salue
    DA = unit(np.array((.93, 0, .36)))                         # axe de la dague
    MD, MG = np.array((13.5, -32.0, 75.0)), np.array((11, 33.5, 75.0))
    U_ = np.cross(DA, (0, 1, 0))
    LD = [(limb3([PO * (1, -1, 1) + (0, 0, 2), PO * (1, -1, 1) + (2, 0, -3), MD + (-1.5, 0, 2.5)], [4.6, 3.4, 3.2]), 0), (ell3(tuple(MD + (-.6, -.6, .6)), (4.4, 2.6, 3.8)), 2)]
    for i, d in enumerate((-3.0, -1.0, 1.0, 2.9)):
        c = MD + DA * d
        a = np.linspace(-.6, 3.7, 5)
        LD.append((limb3([c + (U_ * math.cos(q) + np.array((0, 1.0, 0)) * math.sin(q)) * 2.5 for q in a], [1.35, 1.3, 1.2, 1.1, .95]), .5))
    LD.append((limb3([MD + (-3, 1.5, 2.5), MD + DA * 1.5 + U_ * 1.0 + (0, 2.6, 0), MD + DA * 4.4 + U_ * .6 + (0, 2.4, 0)], [1.6, 1.3, 1.0]), .6))
    LG_ = [(limb3([PO + (0, 0, 2), PO + (1.5, .6, -3), MG + (-.6, 0, 3)], [4.6, 3.4, 3.0]), 0), (ell3(tuple(MG), (3.6, 1.9, 4.4), rot(0, 14, 0)), 2)]
    for i, (dx, l, e_) in enumerate(((-2.4, 6.6, -1.8), (-.8, 7.8, -.4), (1.0, 7.6, .8), (2.8, 6.4, 2.4))):
        b = MG + (dx + 1.0, 0, -3.4)
        LG_.append((limb3([b, b + (e_ * .5 + .8, .8, -l * .5), b + (e_ + 1.6, .2 - .5 * i * 0, -l)], [1.35, 1.2, .8]), .6))
    LG_.append((limb3([MG + (2.4, -.8, 1.5), MG + (5.6, -1.2, -1.2), MG + (7.0, -1.0, -4.2)], [1.6, 1.25, .8]), .8))
    for Lq, nm, n_ in ((LD, "AVD", 560), (LG_, "AVG", 520)):
        w = fonds(Lq, .42, 2)
        q = w.mesh(ronge(w.D, w, .22, 3, 5, .3), M["peint_blanc"], n_, 1)
        o.append(eti(fige(teint(q, lambda P, N: ivo * 1.12 * (1 + .45 * fbm(P / 3, 3, 4))[:, None] * (.62 + .38 * sstep(-.9, .2, N[:, 2]))[:, None])), nm))
    # dague de scene : lame de bois argente, garde doree, gland rouge passe
    o.append(eti(lame2(MD + DA * 6.2, MD + DA * 41, (0, 0, 1), 2.9, .9, "peint_lame", lambda P, N: mel((.330, .330, .345), (.110, .070, .040), sstep(.05, .30, fbm(P / 5, 3, 7)) * .85), (.8, 1.0, .92, .66, .03)), "AVD"))
    o.append(eti(fige(net(tube(np.array([MD + DA * t for t in (-7, -5.4, 0, 5.2, 6.4)]), [1.5, 1.0, 1.15, 1.0, 1.5], 7, M["peint_verni"]), 40)), "AVD"))
    teint(o[-1], (.070, .020, .022))
    o.append(eti(fige(net(tube(spline([MD + DA * 5.4 + U_ * 6.5 + DA * 2.4, MD + DA * 5.8 + U_ * 3.2, MD + DA * 5.6, MD + DA * 5.8 - U_ * 3.2, MD + DA * 5.4 - U_ * 6.5 + DA * 2.4], 9), [1.5, .8, .7, .8, 1.0, .8, .7, .8, 1.5], 6, M["or_p"]), 40)), "AVD"))
    o.append(eti(net(H.blob(tuple(MD - DA * 8), (1.9, 1.9, 1.9), "or_p", sub=1), 20), "AVD"))
    # ---- habit : col dresse, plastron, basques en queue-de-pie, epaulettes, jabot
    a = np.linspace(-2.45, 2.45, 17)
    G = np.zeros((4, 17, 3))
    for i, t in enumerate(np.linspace(0, 1, 4)):
        r = 8.2 + 6.8 * t ** 1.4
        h = (17.0 - 3.5 * np.abs(a / 2.45) ** 2 + 2.6 * (np.abs(np.abs(a) - 2.2) < .2) - 1.0 * (np.arange(17) % 2)) * t
        G[i] = np.stack([-1.5 - r * np.cos(a) * (.95 + .25 * t), r * 1.12 * np.sin(a), 133.5 + h - 1.6 * (np.cos(a) < 0) * (1 - t)], 1)
    q = feuille3(G, .7, "peint_noir")
    o.append(eti(fige(teint(q, lambda P, N: noir * 1.15 * (1 + .5 * fbm(P / 6, 3, 3))[:, None])), ""))
    o.append(eti(fige(net(tube(G[-1] + (0, 0, .2), [.62] * 17, 4, M["or_p"]), 60)), ""))
    o.append(eti(fige(net(tube(G[0] + (0, 0, .3), [.7] * 17, 4, M["or_p"]), 60)), ""))
    for s in (1, -1):                                           # revers noirs
        Z = np.linspace(132, 96, 7)
        X = v.onto(D, np.stack([np.full(7, 20.0), s * np.interp(Z, [96, 112, 132], [2.4, 4.6, 6.8]), Z], 1), (1, 0, 0), .9, 40)
        o.append(eti(sangle(X, np.tile((1, .25 * s, .1), (7, 1)), [2.0, 2.4, 3.2, 4.2, 4.6, 4.0, 2.6][::-1], .6, "peint_noir", noir * 1.3), ""))
        o.append(eti(rivets_(X[2:6] + (.7, s * .8, 0), np.tile((1, .2 * s, 0), (4, 1)), .85, "or_p", 5), ""))
    for i, (z, w, l) in enumerate(((133, 5.0, 9), (128, 4.4, 9), (122.5, 3.6, 9.5))):      # jabot
        y = np.linspace(-1, 1, 9)
        c = v.onto(D, [(20, 0, z)], (1, 0, 0), .8, 40)[0]
        G = np.stack([np.stack([c[0] + (.4 + 2.6 * t) + .9 * np.cos(np.arange(9) * PI) * t, y * w * (.55 + .5 * t), z - l * t + .8 * np.cos(np.arange(9) * PI) * t], 1) for t in (0, .5, 1)])
        o.append(eti(fige(teint(feuille3(G, .5, "peint_blanc"), lambda P, N: ivo * 1.1 * (1 + .5 * fbm(P / 3, 3, 4))[:, None])), ""))
    c = v.onto(D, [(20, 0, 133)], (1, 0, 0), 2.6, 40)[0]
    for q in cabochon(c, 2.2, 2.8, "rampe", "or_p", (1, 0, .15), 1.4, 10, .5):
        o.append(eti(q, ""))
    X, N = anneau(v, D, (0, 0, 94), (0, 0, 1), 20, .5, 30)     # ceinture
    o.append(eti(sangle(X, N, 2.4, .8, "peint_noir", noir * 1.2, True), ""))
    o.append(eti(fige(caisses([((X[0] * 0 + (np.max(X[:, 0]) + 1.0, -2.8, 94)), (np.max(X[:, 0]) + 1.0, 2.8, 94), (1, 0, 0), 2.6, .6, (.42, .24, .07))], "peint_lame", 3, 0)), ""))
    for s in (1, -1):                                           # basques
        t = np.linspace(0, 1, 8)
        cols_ = []
        for u in np.linspace(0, 1, 5):
            an = PI - (.10 + 1.15 * u * (1 - .35 * t))
            r = 11.5 + 9.5 * t ** 1.2 + 1.2 * np.sin(u * 9 + t * 3) * t
            z = 95 - (58 - 20 * u) * t - 3.5 * np.sin(u * 11 + s) * (t > .9)
            cols_.append(np.stack([r * np.cos(an) * .92, s * r * np.sin(an) * 1.1, z], 1))
        G = np.stack(cols_, 1)
        q = feuille3(G, .8, "peint_noir")
        teint(q, lambda P, N, s=s: mel(noir, ivo * .8, (N[:, 0] > .2) * .55) * (1 + .5 * fbm(P / 8, 3, 5))[:, None])
        tt_ = np.tile(np.repeat(t, 5), 2)
        set_col(q, "tt", tt_.astype(np.float32))
        nm = "P1" if s > 0 else "P2"
        o.append(eti(fige(q), nm))
        q = tuyaux([(G[:, 0] , .55, (.5, .3, .08), (.5, .3, .08)), (G[-1], .55, (.5, .3, .08), (.5, .3, .08))], "peint_lame", 4, 60)
        P = getV(q)
        set_col(q, "tt", np.clip((95 - P[:, 2]) / 58, 0, 1).astype(np.float32))
        o.append(eti(fige(q), nm))
        for i, (t0, e_) in enumerate(((.42, 1.0), (.62, 1.2), (.82, .9))):      # losanges de lumiere decoupes dans l'etoffe
            i0 = t0 * 7
            c = np.array([np.interp(i0, np.arange(8), (G[:, 1, k] + G[:, 2, k]) / 2) for k in range(3)])
            n = unit(np.array((c[0], c[1], 0)))
            w = np.cross((0, 0, 1), n)
            V = np.array([c + (0, 0, 4.4 * e_), c + w * 2.3 * e_, c - (0, 0, 4.4 * e_), c - w * 2.3 * e_])
            q = mesh("losange", np.concatenate([V + n * 1.1, V - n * 1.1]), [(0, 1, 2, 3), (7, 6, 5, 4)] + [((k + 1) % 4, k, k + 4, (k + 1) % 4 + 4) for k in range(4)], M["rampe"])
            bpy_normales(q)
            set_col(q, "tt", np.full(8, t0, np.float32))
            o.append(eti(net(q, 20), nm))
        c = EP * (1, s, 1) + (0, s * 1.5, 7.0)                  # epaulettes
        q = H.blob(tuple(c), (6.6, 6.2, 2.3), "peint_noir", rt=(-24 * s, 0, 0), sub=2)
        teint(q, noir * 1.3)
        o.append(eti(net(q, 30), "BRG" if s > 0 else "BRD"))
        an = np.linspace(-1.9, 1.9, 13)
        B_ = c + np.stack([6.6 * np.sin(an), s * 6.0 * np.cos(an), -1.0 - 1.8 * np.cos(an)], 1)
        o.append(eti(fige(net(tube(B_, [.75] * 13, 4, M["or_p"]), 60)), "BRG" if s > 0 else "BRD"))
        o.append(eti(brins(B_, np.stack([.25 * np.sin(an), s * .30 * np.cos(an), -1 + 0 * an], 1), 6.2, 1.0, ivo * .7, ivo * 1.2, "peint_blanc", .1, 2, 5, .7, (.9, 1), .2), "BRG" if s > 0 else "BRD"))
        X, N = anneau(v, D, PO * (1, s, 1) + (0, 0, 1.0), unit((PO - CO) * (1, s, 1)), 12, .8, 16)      # parements
        o.append(eti(sangle(X, N, 3.0, .9, "peint_noir", noir * 1.3, True), "BRG" if s > 0 else "BRD"))
        o.append(eti(rivets_(X[[1, 11, 6]] + N[[1, 11, 6]] * .9, N[[1, 11, 6]], .8, "or_p", 5), "BRG" if s > 0 else "BRD"))
    # ---- masque tragique, fendu, repare d'un filet d'or ; derriere lui, rien qu'une ombre
    C0 = np.array((5.0, 0, 151.0))
    vm = fonds([(ell3((0, 0, 0), (7.6, 8.0, 11.4)), 0), (limb3([(7.0, 0, 2.5), (9.0, 0, -1.6)], [1.1, 1.7]), 1.6), (miy(limb3([(6.6, 1.6, 4.4), (6.2, 4.0, 5.6), (4.2, 6.4, 3.6)], [1.1, 1.2, .7])), 1.4), (miy(ell3((5.2, 4.0, -2.4), (2.4, 2.4, 2.0))), 2),
                ("-", ell3((-2.4, 0, .2), (8.4, 6.9, 10.4)), .5), ("-", box((-9.4, 0, 0), (10, 20, 20)), .3), ("-", miy(limb3([(7.5, 2.0, 1.9), (6, 4.6, 2.9)], [1.05, .75], None, ((1, 0, 0), 4.0))), .3),
                ("-", limb3([(8, -3.6, -8.0), (8, -1.8, -6.2), (8, 0, -5.7), (8, 1.8, -6.2), (8, 3.6, -8.0)], [.8, 1.05, 1.1, 1.05, .8], None, ((1, 0, 0), 5.0)), .3)], .42, 2)
    q = vm.mesh(vm.D, M["peint_masque"], 1300, 1)

    def fard(P, N):
        x, y, z = P.T
        c = np.array((.640, .580, .455)) * (1 + .22 * fbm(P / 4, 3, 5))[:, None]
        c = mel(c, (.200, .150, .100), sstep(.75, .92, fbm(P / 5, 3, 9, ridged=True)) * .55)
        c = mel(c, noir, np.exp(-((np.abs(y) - 3.3 - .12 * (z + 2)) / .55) ** 2) * (z < 1.5) * (z > -5.5) * .9)      # une larme noire sous chaque oeil
        c = mel(c, (.200, .030, .032), np.exp(-(np.hypot(y / 4.2, (z + 6.8) / 1.9) - .9) ** 2 / .05) * (x > 3) * .75)
        c = mel(c, noir, sstep(3.0, 1.0, x) * .8 + (N[:, 0] < -.15) * .85)
        return c
    A = [fige(teint(q, fard))]
    X = vm.onto(vm.D, [(20, y, z) for y, z in ((2.2, 8.9), (3.0, 7.6), (1.9, 6.2), (3.4, 4.4))], (1, 0, 0), .12, 24)
    A.append(net(tube(spline(X, 10), [.34] * 10, 4, M["or_p"]), 60))
    for y in (-3.4, 3.4):
        A.append(net(H.blob((3.6, y, 2.4), (1.0, 2.0, 1.2), "rampe", sub=1), 0))
    A.append(net(teint(H.blob((-3.2, 0, .5), (6.0, 6.6, 9.4), "peint_ombre", sub=2), suie), 0))
    P = np.stack([-6 + 0 * g.random(11), g.uniform(-5, 5, 11), g.uniform(-9, 6, 11)], 1)
    A.append(brins(P, np.stack([-1 + 0 * P[:, 0], P[:, 1] * .06, .35 + 0 * P[:, 0]], 1), g.uniform(8, 17, 11), 2.1, suie, noir, "peint_ombre", -.25, 4, 5, .5, (.8, 1, .6, .05), .5))
    # tricorne cabosse, plume cassee, galon
    n1, m1 = 4, 18
    an = np.linspace(0, TAU, m1 + 1)[:-1]
    ai = np.abs(np.cos(1.5 * (an - 0)))                         # trois pointes : devant, et de chaque cote derriere
    G = np.zeros((n1, m1 + 1, 3))
    for i, t in enumerate(np.linspace(0, 1, n1)):
        r = 7.6 + (4.8 + 5.2 * ai ** 1.6) * t
        zz = 8.2 + (7.5 * (1 - ai) ** 1.1 + .4) * t ** 1.3 + .5 * np.sin(an * 5) * t
        G[i, :-1] = np.stack([-1.5 + r * np.cos(an), r * 1.04 * np.sin(an), zz], 1)
    G[:, -1] = G[:, 0]
    q = feuille3(G, .8, "peint_noir")
    A.append(fige(teint(q, lambda P, N: noir * (1.2 + .6 * fbm(P / 5, 3, 3))[:, None])))
    A.append(fige(net(tube(G[-1], [.62] * (m1 + 1), 4, M["or_p"]), 60)))
    q = lathe([(8.0, 7.6), (8.2, 10.5), (7.4, 14.4), (4.8, 16.6), (0, 17.2)], 12, M["peint_noir"])
    P = getV(q)
    P[:, 0] -= 1.5
    P[:, 2] -= 2.0 * sstep(2, 7, P[:, 1]) * (P[:, 2] > 12)
    setV(q, P)
    A.append(fige(net(teint(q, noir * 1.25), 34)))
    X = spline([(2, -8.6, 11), (-6, -11.5, 17), (-15, -12, 19), (-22, -10, 14), (-25, -8, 7)], 12)
    Pb, Db = np.repeat(X[1:], 2, 0), []
    T_ = unit(np.gradient(X, axis=0))
    for i in range(1, 12):
        b = unit(np.cross(T_[i], (0, 1, .2)))
        Db += [b + T_[i] * .9, -b + T_[i] * .9]
    A.append(brins(Pb, Db, np.repeat(np.interp(np.arange(11), [0, 3, 10], [4, 7.5, 3.5]), 2), 1.5, ivo * .75, ivo * 1.25, "peint_blanc", .1, 3, 5, .3, (.8, 1, .1), .2))
    A.append(fige(net(tube(X, np.interp(np.arange(12), [0, 11], [.6, .2]), 4, M["os"]), 60)))
    for q in A:
        eti(q, "TETE")
    o += bouge(A, (0, 4, 0), C0, 1.0)
    for s in (1, -1):                                           # rubans du masque
        t = np.linspace(0, 1, 7)
        L_ = C0 + np.stack([-6.5 - 15 * t, s * (6.8 - 2.0 * t + 1.5 * np.sin(t * 6)), 1.5 - 17 * t ** 1.4], 1)
        G = np.stack([L_ + (0, 0, j_ * 1.1) for j_ in (-1, 1)], 1)
        q = feuille3(G, .35, "peint_noir")
        teint(q, (.150, .026, .028))
        set_col(q, "tt", np.tile(np.repeat(t, 2), 2).astype(np.float32))
        o.append(eti(fige(q), "BARBE"))
    P = np.stack([g.uniform(-4, 5, 9), g.uniform(-5, 5, 9), np.full(9, 134.0)], 1)      # l'ombre fume au col
    o.append(eti(brins(P, np.stack([P[:, 0] * .05, P[:, 1] * .07, 1 + 0 * P[:, 0]], 1), g.uniform(7, 13, 9), 2.2, suie, noir, "peint_ombre", 0, 4, 9, .5, (.8, 1, .6, .05), .5), ""))
    for q in o:
        setV(q, getV(q) * betes2_rig.FIG)
    finir(o, "SM_C_Figurant", 14000, 1024, pied=(0, 60, .6), az=-32, el=14, vues=(("jeu", -38, 34), ("face", -18, 6, .42, (0, 0, 130)), ("cote", -90, 4), ("dos", 146, 22), ("trois", 40, 14), ("dessus", -90, 72)))

# ================================================================== 5. Pantin de bois laque
def ecaille_laque(nom, bois=(.200, .112, .058), seuil=(.565, .60), ech=.17):
    """La laque s'ecaille : le bois nu apparait par plaques, bordees d'un trait sombre."""
    k, p = CP._noeuds(nom)
    z = k.noise(ech, 6, seed=11)
    p["C"] = k.mix(k.ramp(z, seuil[0] - .035, seuil[0]), p["C"], k.mix(1.0, p["C"], (.45, .42, .42), "MULTIPLY"))
    p["C"] = k.mix(k.ramp(z, *seuil), p["C"], tuple(bois))


def pantin():
    reset()
    commun()
    PS.GR["degats"] = .5
    peinte("peint_laque", .30, edge=1.5, ao=6, bump=.4, lo=.5, hi=1.3, genre=None)
    ecailles("peint_laque", 3.4, .18, (1, 1, .55), .62)
    ecaille_laque("peint_laque")
    peinte("peint_fard", .40, edge=1.0, ao=5, bump=.3, lo=.62, hi=1.12, genre=None)
    ecailles("peint_fard", 2.6, .15, (1, 1, .8), .66)
    ecaille_laque("peint_fard", seuil=(.62, .645), ech=.24)
    peinte("peint_bois", .72, edge=1.4, ao=7, bump=.8, bump_scale=.6, streak=(1, 1, .2), lo=.5, hi=1.35, genre="bois")
    peinte("peint_etoffe", .90, edge=1.0, ao=7, bump=.5, bump_scale=1.0, streak=(1, 1, .35), lo=.5, hi=1.3, genre="tissu")
    peinte("peint_perruque", .92, edge=.9, ao=6, bump=.8, bump_scale=.9, streak=(.35, 1, 1), lo=.5, hi=1.2, genre=None)
    lueur("fil_lune", (.40, .50, .78), .30, lo=.8, hi=1.2)
    lueur("coeur", (.30, .46, 1.0), 1.1, lo=.6, hi=1.3)
    o = []
    g = np.random.default_rng(39)
    bleu, nuit, bois, boisf, fard, gris = (np.array(q) for q in ((.026, .058, .235), (.016, .022, .062), (.205, .118, .062), (.070, .040, .026), (.500, .470, .430), (.235, .240, .265)))
    EP, CO, PO = np.array((-1, 14.5, 111.0)), np.array((-6, 26, 92.0)), np.array((11, 30, 101.0))
    HA, GE, CH = np.array((0, 7.2, 71.0)), np.array((5.5, 8.6, 41.0)), np.array((-1, 8.8, 9.5))
    usure = lambda c, P, s=7: np.asarray(c, float) * (1 + .40 * fbm(P / s, 3, 5))[:, None]
    # ---- buste creux : une niche ou luit la bobine de fil
    v = fonds([(ell3((0, 0, 106), (9.6, 12.6, 10.4)), 0), (ell3((0, 0, 92.5), (7.0, 8.2, 7.5)), 5), (miy(ell3((-.5, 12.5, 111), (5.2, 4.4, 5.0))), 3), (limb3([(-.5, 0, 112), (0, 0, 121)], [5.0, 3.6]), 3), ("-", box((9.5, 0, 103.5), (6.2, 4.4, 5.6)), .5)], .8, 3)
    D = ronge(v.D, v, .35, 6, 4, .4)
    q = v.mesh(D, M["peint_laque"], 620, 1)
    fige(tailler(q, 3.6, .22, 28, 3))
    teint(q, lambda P, N: usure(mel(mel(bleu, bois, sstep(98, 92, P[:, 2]) * .9), boisf * .5, (np.abs(P[:, 1]) < 4.8) * (np.abs(P[:, 2] - 103.5) < 6) * (P[:, 0] > 2) * (N[:, 0] < 2)), P))
    o.append(eti(q, ""))
    B = [(np.array([(5.2, -3.8, 103.5), (5.2, -3.2, 103.5), (5.2, 3.2, 103.5), (5.2, 3.8, 103.5)]), [2.6, 2.6, 2.6, 2.6], bois, bois)]
    q = tuyaux(B, "peint_bois", 8, 60)
    o.append(eti(q, ""))
    o.append(eti(fige(net(tube(np.array([(5.2, y, 103.5) for y in (-2.6, -1.4, 0, 1.4, 2.6)]), [1.7, 2.5, 2.7, 2.5, 1.7], 8, M["coeur"]), 50)), ""))
    cad = v.onto(D, [(24, y, z) for y, z in ((-5.4, 97.3), (-5.4, 103.5), (-5.4, 109.7), (0, 110.0), (5.4, 109.7), (5.4, 103.5), (5.4, 97.3), (0, 97.0))], (1, 0, 0), .5, 40)
    o.append(eti(fige(net(tube(np.concatenate([cad, cad[:1]]), [.75] * 9, 4, M["argent"]), 60)), ""))
    for s in (1, -1):                                           # brandebourgs d'argent, boutons
        for z, w_ in ((112.0, .96), (107.5, 1.0), (102.5, .97), (98.4, .84)):
            X = v.onto(D, [(24, s * y, z + .10 * max(0, y - 6) ** 1.2) for y in np.array((6.6, 8.2, 9.8)) * w_], (1, 0, 0), .4, 40)
            o.append(eti(sangle(X, np.array([unit((1, .35 * s, 0)), unit((1, .8 * s, 0)), unit((.8, 1.2 * s, 0))]), .75, .6, "argent"), ""))
            o.append(eti(rivets_([X[0] + (.5, 0, 0)], [(1, .3 * s, 0)], .95, "argent", 6), ""))
        # tournillons des epaules et epaulettes a franges
        c = EP * (1, s, 1)
        q = H.blob(tuple(c + (0, 1.0 * s, 4.6)), (5.6, 5.0, 2.0), "peint_etoffe", rt=(-26 * s, 0, 0), sub=2)
        o.append(eti(net(teint(q, nuit * 1.4), 30), ""))
        an = np.linspace(-2.0, 2.0, 11)
        Bd = c + (0, 1.0 * s, 4.6) + np.stack([5.6 * np.sin(an), s * 4.8 * np.cos(an), -.8 - 1.7 * np.cos(an)], 1)
        o.append(eti(fige(net(tube(Bd, [.6] * 11, 4, M["argent"]), 60)), ""))
        o.append(eti(brins(Bd, np.stack([.25 * np.sin(an), s * .35 * np.cos(an), -1 + 0 * an], 1), 4.6, .85, gris * .7, gris * 1.3, "peint_perruque", .1, 2, 5, .7, (.9, 1), .2), ""))
    # ---- fraise de dentelle grise
    a = np.linspace(0, TAU, 33)
    G = np.stack([np.stack([r * np.cos(a) - .5, r * 1.03 * np.sin(a), z + h * np.sin(a * 8)], 1) for r, z, h in ((4.2, 119.6, .3), (8.0, 119.2, 1.5), (11.6 + .7 * 0, 117.8, 2.1))])
    G[2] += np.stack([np.cos(a), np.sin(a), 0 * a], 1) * (.5 * np.sin(a * 5))[:, None]
    q = feuille3(G, .45, "peint_etoffe")
    o.append(eti(fige(teint(q, lambda P, N: usure(mel(fard * .85, bleu * 1.2, sstep(10.6, 11.4, np.hypot(P[:, 0] + .5, P[:, 1]))), P, 4))), ""))
    # ---- bassin, rotule du ventre, ceinture
    q = H.blob((0, 0, 85), (5.4, 6.2, 4.6), "peint_bois", sub=2)
    o.append(eti(net(teint(q, lambda P, N: usure(bois, P)), 0), "CAGE"))
    vb = fonds([(ell3((-.5, 0, 77.5), (8.8, 11.0, 6.6)), 0), (miy(ell3((0, 7.2, 72.5), (6.4, 5.4, 5.6))), 3)], .9, 3)
    q = vb.mesh(ronge(vb.D, vb, .3, 6, 5, .3), M["peint_laque"], 230, 1)
    o.append(eti(fige(teint(tailler(q, 3.4, .22, 28, 3), lambda P, N: usure(bleu * .8, P))), "CAGE"))
    X, N = anneau(vb, vb.D, (-.5, 0, 81.5), (0, 0, 1), 18, .6, 20)
    o.append(eti(sangle(X, N, 1.7, .9, "peint_etoffe", nuit * 1.2, True), "CAGE"))
    k = int(np.argmax(X[:, 0]))
    o.append(eti(caisses([(X[k] + (.9, -2.4, 0), X[k] + (.9, 2.4, 0), (1, 0, 0), 2.0, .5, gris)], "peint_bois", 3, 0), "CAGE"))
    # ---- membres tournes au tour, rotules, viroles d'argent
    def bras(L, c0, c1, nom, mat="peint_laque", seg=8):
        q = tuyaux([(np.linspace(a_, b_, len(r)), r, c0, c1) for a_, b_, r in L], mat, seg, 34)
        teint(q, get_col(q, "peint")[:, :3] * (1 + .35 * fbm(getV(q) / 5, 3, 7))[:, None])
        q.data.color_attributes.remove(q.data.color_attributes["tt"])
        return eti(fige(q), nom)
    for s, c in ((1, "G"), (-1, "D")):
        m_ = np.array((1, s, 1))
        ep, co, po, ha, ge, ch = (q * m_ for q in (EP, CO, PO, HA, GE, CH))
        for p, r, nm in ((ep, 3.9, "BR"), (co, 3.0, "BR"), (ge, 4.3, "JA"), (ch, 2.9, "PI")):
            q = H.blob(tuple(p), (r, r, r), "peint_bois", sub=2 if r > 3.5 else 1)
            o.append(eti(net(teint(q, lambda P, N: usure(bois * 1.1, P, 4)), 0), nm + c))
            ax = np.cross((0, 0, 1.0), (1, 0, 0)) if nm in ("JA", "PI") else np.array((1.0, 0, 0))
            o.append(eti(rivets_([p + ax * r * .93, p - ax * r * .93], [ax, -ax], 1.25, "argent", 6), nm + c))
        d = unit(co - ep)
        o.append(bras([(ep + d * 2.8, co - d * 2.2, [2.3, 3.5, 3.7, 3.2, 2.7, 2.6, 3.0, 2.0])], bleu, bleu * .8, "BR" + c))
        d = unit(po - co)
        o.append(bras([(co + d * 2.2, po - d * .6, [1.9, 3.0, 3.3, 3.0, 2.4, 2.1])], fard, fard * .85, "AV" + c, "peint_fard"))
        X = co + d * 11.8
        u_ = unit(np.cross(d, (0, 0, 1)))
        a = np.linspace(0, TAU, 13)
        R_ = u_[None] * np.cos(a)[:, None] + np.cross(d, u_)[None] * np.sin(a)[:, None]
        G = np.stack([X + d * z + R_ * (r + h * np.sin(a * 6)[:, None]) for z, r, h in ((-1.2, 2.7, 0), (1.6, 4.0, .4), (4.6, 5.4, .8))])      # manchette
        o.append(eti(fige(teint(feuille3(G, .4, "peint_etoffe"), lambda P, N: usure(fard * .8, P, 3))), "AV" + c))
        Y = co + d * 11.2 + R_[:-1] * 2.7
        o.append(eti(sangle(Y[::2], R_[:-1][::2], 1.0, .8, "peint_etoffe", bleu, True), "AV" + c))
        # main molle, doigts articules
        pa = po + (3.6, .4 * s, -5.4)
        Lm = [(limb3([po, po + (1.4, .2 * s, -2.4)], [2.0, 2.0]), 0), (ell3(tuple(pa), (2.2, 3.4, 4.0), rot(0, -18, 0)), 1.5)]
        for i, y in enumerate((-2.6, -.9, .9, 2.5)):
            b = pa + (.8, y, -3.0)
            e_ = b + (1.8 - .4 * i, y * .22, -5.6 + .6 * abs(i - 1.4))
            Lm += [(limb3([b, (b + e_) / 2 + (.7, 0, 0), e_], [1.05, .95, .62]), .4), (ell3(tuple((b + e_) / 2 + (.7, 0, 0)), (1.12, 1.05, 1.0)), .25)]
        Lm.append((limb3([pa + (.6, -2.8 * s, 1.6), pa + (2.6, -4.2 * s, -1.2), pa + (3.4, -4.0 * s, -3.6)], [1.15, .95, .6]), .5))
        w = fonds(Lm, .42, 2)
        q = w.mesh(ronge(w.D, w, .12, 3, 5, .15), M["peint_fard"], 262, 1)
        o.append(eti(fige(teint(q, lambda P, N: usure(fard * 1.0, P, 3) * (.62 + .38 * sstep(-.9, .2, N[:, 2]))[:, None])), "AL" + c))
        # culotte bouffante a creves
        d = unit(ge - ha)
        vq = fonds([(ell3(tuple(ha + d * 9.5), (8.6, 7.0, 9.0)), 0), (limb3([ha + d * 15, ha + d * 19], [6.0, 4.6]), 3)], .9, 3)
        an_ = lambda P: np.arctan2((P[:, 1] - (ha + d * 9.5)[1]) * s, P[:, 0] - (ha + d * 9.5)[0])
        q = vq.mesh(vq.D, M["peint_etoffe"], 290, 1)
        P, N = getV(q).astype(float), getN(q).astype(float)
        setV(q, P + N * (.8 * np.abs(np.cos(an_(P) * 4)) - .3 + .35 * fbm(P / 4, 3, 8))[:, None])
        teint(q, lambda P, N: usure(mel(nuit * 1.5, gris * .75, sstep(.62, .80, np.abs(np.sin(an_(P) * 4))) * (P[:, 2] > 53)), P, 5))
        o.append(eti(fige(net(q, 50)), "JA" + c))
        o.append(bras([(ha + d * 16, ge - d * 2.6, [3.4, 4.3, 3.8, 3.0])], bois, bois * .8, "JA" + c, "peint_bois"))
        d = unit(ch - ge)
        o.append(bras([(ge + d * 3.0, ch - d * 1.6, [2.7, 4.0, 4.5, 4.1, 3.3, 2.7, 2.4])], fard * .95, fard * .75, "PI" + c, "peint_fard"))
        X = ge + d * 5.6
        u_ = unit(np.cross(d, (0, 1, 0)))
        R_ = u_[None] * np.cos(a[:-1:2])[:, None] + np.cross(d, u_)[None] * np.sin(a[:-1:2])[:, None]
        o.append(eti(sangle(X + R_ * 4.0, R_, 1.2, .8, "peint_etoffe", bleu, True), "PI" + c))
        nq = np.array((1.2, 4.6 * s, -.2))
        o.append(eti(brins([X + nq] * 4, [(.8, .5 * s, .5), (-.8, .5 * s, .5), (.4, .5 * s, -1), (-.4, .5 * s, -1)], (5.0, 5.0, 7.5, 6.5), 1.5, bleu * .9, bleu * 1.4, "peint_etoffe", .15, 3, 6, .3, (.4, 1, .8), .3), "PI" + c))
        vs = fonds([(limb3([ch + (-3.6, 0, -4.9), ch + (3.5, .3 * s, -5.6), ch + (11.6, .8 * s, -6.6)], [3.1, 3.4, 1.9]), 0), (ell3(tuple(ch + (-1.2, 0, -2.8)), (3.7, 3.3, 3.6)), 2), (box(tuple(ch + (-4.2, 0, -8.0)), (1.9, 1.9, 1.5)), .5), ("-", box((0, 0, -10), (60, 60, 10)), .2), ("-", box(tuple(ch + (2.2, 0, -10.2)), (4.4, 6, 2.0)), .5)], .55, 2)
        q = vs.mesh(vs.D, M["peint_laque"], 150, 1)
        P = getV(q)
        P[:, 2] = np.maximum(P[:, 2], 0)
        setV(q, P)
        o.append(eti(fige(teint(q, lambda P, N: usure(nuit * 1.3, P, 5))), "AR" + c))
        o.append(eti(caisses([(ch + (4.8, -1.9 * s, -2.7), ch + (4.8, 1.9 * s, -2.7), unit((.45, 0, 1.0)), 1.6, .5, gris * 1.1)], "peint_bois", 3, 0), "AR" + c))
        # basques
        t = np.linspace(0, 1, 7)
        G = np.stack([np.stack([-(8.4 + 6.5 * t ** 1.2) * math.cos(q_) + .8 * np.sin(t * 5 + q_ * 6), s * ((10.4 + 5.0 * t) * math.sin(q_) + .6), 83 - (39 - 15 * q_) * t - 2.4 * np.sin(q_ * 13) * (t > .9)], 1) for q_ in (.03, .40, .80, 1.20)], 1)
        q = feuille3(G, .7, "peint_etoffe")
        teint(q, lambda P, N, s=s: usure(mel(nuit, bleu * 1.1, (N[:, 0] > .15) * .8), P, 6))
        set_col(q, "tt", np.tile(np.repeat(t, 4), 2).astype(np.float32))
        o.append(eti(fige(q), "P1" if s > 0 else "P2"))
        q = tuyaux([(G[:, 0], .5, gris, gris), (G[-1], .5, gris, gris)], "peint_bois", 4, 60)
        set_col(q, "tt", np.clip((83 - getV(q)[:, 2]) / 39, 0, 1).astype(np.float32))
        o.append(eti(fige(q), "P1" if s > 0 else "P2"))
    # ---- tete : visage farde, machoire a fente, perruque poudree qui s'arrache
    C0 = np.array((1.0, 0, 131.0))
    o.append(eti(net(teint(H.blob((0, 0, 120.6), (3.7, 3.7, 3.4), "peint_bois", sub=2), lambda P, N: usure(bois, P, 4)), 0), ""))
    vm = fonds([(ell3((0, 0, .5), (8.6, 7.6, 10.2)), 0), (ell3((3.8, 0, -7.0), (4.6, 4.4, 4.0)), 3), (limb3([(7.8, 0, 3.6), (9.6, 0, .4), (10.6, 0, -1.6)], [.9, 1.15, 1.5]), 1.0), (miy(ell3((5.0, 4.4, -2.6), (2.9, 2.7, 2.4))), 1.6), (miy(limb3([(7.8, 1.0, 5.0), (7.0, 3.6, 6.2), (4.6, 6.2, 5.0)], [.9, 1.1, .6])), 1.0),
                ("-", miy(ell3((8.6, 3.3, 1.9), (2.4, 2.2, 1.5))), .5), ("-", box((7.2, 0, -9.4), (6.0, 2.7, 4.6)), .15)], .45, 2)
    q = vm.mesh(ronge(vm.D, vm, .10, 4, 5, .2), M["peint_fard"], 830, 1)

    def farde(P, N):
        x, y, z = P.T
        c = fard * (1.12 + .25 * fbm(P / 4, 3, 5))[:, None]
        c = mel(c, bois * .9, sstep(1.5, -1.0, x + .25 * z) * .95)
        lo = np.abs(y - 3.3) / 2.7 + np.abs(z - 1.6) / 7.4      # un losange bleu roi sur l'oeil gauche, une larme d'argent sous le droit
        c = mel(c, bleu * 1.1, sstep(1.06, .98, lo) * (x > 2))
        c = mel(c, nuit * .8, np.exp(-((np.hypot((y + 3.3) / 2.4, (z - 1.9) / 1.7) - 1) / .22) ** 2) * (x > 4) * .9)
        c = mel(c, (.300, .080, .090), gs(P * (1, 0, 1) + (0, 1, 0) * np.abs(P[:, 1])[:, None], (6.6, 4.8, -3.2), (2.4, 1.6, 1.5)) * .55)
        c = mel(c, nuit * .5, (np.abs(y) < 2.9) * (z < -4.9) * (z > -13.9) * (x < 7.2) * (x > .8))
        return c
    A = [eti(fige(teint(q, farde)), "TETE")]
    vj = fonds([(box((4.6, 0, -8.3), (3.3, 2.3, 2.9), .9), 0)], .42, 2)
    q = vj.mesh(vj.D, M["peint_fard"], 130, 1)
    A.append(eti(fige(teint(q, lambda P, N: mel(fard * 1.05, bleu * .9, np.exp(-((P[:, 2] + 5.7) / .55) ** 2) * (P[:, 0] > 6)))), "MACH"))
    A.append(eti(net(tube(spline([vm.onto(vm.D, [(20, y, -5.0 + .05 * y * y)], (1, 0, 0), .05, 20)[0] for y in (-3.0, -1.5, 0, 1.5, 3.0)], 7), [.25, .55, .7, .75, .7, .55, .25], 5, M["peint_laque"]), 0), "TETE"))
    teint(A[-1], bleu)
    for s in (1, -1):                                           # yeux de verre mi-clos
        c = np.array((5.7, 3.3 * s, 1.6))
        A.append(eti(net(teint(H.blob(tuple(c), (1.9, 2.0, 1.8), "peint_fard", sub=2), (.40, .40, .43)), 0), "TETE"))
        A.append(eti(net(teint(H.blob(tuple(c + (1.62, -.15 * s, -.35)), (.42, .88, .92), "peint_fard", sub=1), (.012, .020, .070)), 0), "TETE"))
        A.append(eti(net(teint(H.blob(tuple(c + (.05, 0, .95)), (2.05, 2.15, 1.25), "peint_laque", rt=(0, 14, 0), sub=2), (fard * .8 if s < 0 else bleu * 1.2)), 0), "TETE"))
    A.append(eti(net(teint(H.blob(tuple(vm.onto(vm.D, [(20, -3.5, -2.2)], (1, 0, 0), .1, 20)[0]), (.6, .75, 1.5), "argent", sub=1), gris), 0), "TETE"))
    vp = fonds([(ell3((-2.6, 0, 4.0), (9.4, 9.0, 10.0)), 0), (ell3((-1.0, 0, 12.4), (8.6, 7.8, 6.4)), 4), (ell3((-6.5, 0, -1), (5.4, 7.0, 7.5)), 3), ("-", ell3((7.6, 0, -2.2), (8.6, 8.6, 11.0)), 1.2), ("-", ell3((-1.5, -7.6, 13), (5.4, 4.6, 5.0)), .8)], .62, 2)
    Dp = ronge(vp.D, vp, .5, 4, 5, .8)
    q = vp.mesh(Dp, M["peint_perruque"], 560, 1)
    P, N = getV(q).astype(float), getN(q).astype(float)
    setV(q, P + N * (.55 * np.sin(np.arctan2(P[:, 1], P[:, 2] - 2) * 13 + 1.6 * np.sin(P[:, 0] * .5)))[:, None])
    poudre = lambda P, N: mel(np.array((.400, .390, .395)), (.130, .120, .135), sstep(-.1, .35, fbm(P / 3.5, 3, 6))) * (1 + .25 * sstep(-.2, .9, N[:, 2]))[:, None]
    A.append(eti(fige(net(teint(q, poudre), 40)), "TETE"))
    for s in (1, -1):                                           # rouleaux
        for z, x, r in ((5.0, -1.0, 2.6), (.2, -1.8, 2.4), (-4.2, -2.8, 2.1)):
            a = np.linspace(0, 1.3 * TAU, 9)
            rr = np.linspace(r, r * .45, 9)
            for w_ in (0,):
                S_ = np.stack([x + rr * np.cos(a), np.full(9, s * 9.0), z + rr * np.sin(a)], 1)
                G = np.stack([S_ + (0, s * k_, 0) for k_ in (-2.0, 1.6)], 1)
                q = feuille3(G, .55, "peint_perruque")
                A.append(eti(fige(teint(q, poudre)), "TETE"))
    t = np.linspace(0, 1, 6)
    Lq = spline([(-9.6, 0, -2.5), (-12.6, .4, -8), (-13.4, 0, -17), (-12.6, -.6, -26)], 6)
    q = tuyaux([(Lq, [2.0, 3.0, 2.7, 2.2, 1.6, .5], (.36, .35, .355), (.17, .16, .17))], "peint_perruque", 7, 50)
    A.append(eti(fige(q), "BARBE"))
    q = brins([Lq[0] + (-1.6, 0, 0)] * 4, [(-.4, 1, .5), (-.4, -1, .5), (-.3, .6, -1), (-.3, -.6, -1)], (8, 8, 11, 10), 2.4, bleu * .8, bleu * 1.5, "peint_etoffe", .2, 4, 6, .3, (.4, 1, .85, .7), .3)
    set_col(q, "tt", np.zeros(len(q.data.vertices), np.float32))
    A.append(eti(fige(q), "BARBE"))
    P = np.array([(-1, -6.2, 11.5), (1.5, -6.6, 9.5), (-3.6, -6.4, 12.5), (-.5, -4.0, 14.5), (-4.5, -4.5, 14.0)])      # meches arrachees au bord du trou
    A.append(eti(brins(P, P * (.0, .4, .06) + (-.2, -.3, .35), (6, 5, 7, 6, 5), 1.0, (.36, .35, .36), (.16, .15, .17), "peint_perruque", .7, 4, 5, .4, (.7, 1, .8, .1), .5), "TETE"))
    o += bouge(A, (0, 6, 0), C0, 1.0)
    # ---- croix du marionnettiste et fils d'argent
    o.append(eti(caisses([((-30, 0, 184.6), (32, 0, 184.6), (0, 0, 1), 2.0, 1.1, boisf * 1.6), ((8, -37, 186.8), (8, 37, 186.8), (0, 0, 1), 1.9, 1.0, boisf * 1.8), ((28, -17, 186.8), (28, 17, 186.8), (0, 0, 1), 1.7, .9, boisf * 1.5)], "peint_bois", 5, .06), "FIX"))
    for a_, b_ in (((-30, 0, 184.6), (1, 0, 0)), ((32, 0, 184.6), (-1, 0, 0)), ((8, 37, 186.8), (0, -1, 0)), ((8, -37, 186.8), (0, 1, 0)), ((28, 17, 186.8), (0, -1, 0)), ((28, -17, 186.8), (0, 1, 0))):
        a_, b_ = np.array(a_, float), np.array(b_, float)
        o.append(eti(caisses([(a_ - b_ * .6, a_ + b_ * 3.4, (0, 0, 1), 2.4, 1.5, gris * 1.1)], "peint_bois", 3, 0), "FIX"))
    lien = np.stack([8 + 2.6 * np.cos(np.linspace(0, TAU * 1.5, 9)), 2.6 * np.sin(np.linspace(0, TAU * 1.5, 9)), np.linspace(184.2, 188.6, 9)], 1)
    o.append(eti(fige(net(tube(lien, [.6] * 9, 4, M["argent"]), 60)), "FIX"))
    a = np.linspace(0, TAU, 9)
    o.append(eti(fige(net(tube(np.stack([8 + 0 * a, 3.4 * np.cos(a), 191.4 + 3.4 * np.sin(a)], 1), [.7] * 9, 5, M["argent"]), 60)), "FIX"))
    cor = {"Tete": "TETE", "Torse": "", "Avbras_G": "AVG", "Avbras_D": "AVD", "Cuisse_G": "JAG", "Cuisse_D": "JAD"}
    a = np.linspace(0, TAU, 6)
    for os_, b_, h_ in betes2_rig.PAN_FILS:
        b_, h_ = np.array(b_, float), np.array(h_, float)
        d = h_ - b_
        for A_, B_, nm in ((h_, h_ - d * .60, "P5"), (b_, b_ + d * .60, "P6")):
            q = tuyaux([(np.linspace(A_, B_, 4), [.30, .30, .30, .18], (1, 1, 1), (1, 1, 1))], "fil_lune", 3, 0)
            o.append(eti(fige(q), nm))
        o.append(eti(fige(net(tube(np.stack([b_[0] + 1.3 * np.cos(a), b_[1] + 0 * a, b_[2] - 1.0 + 1.3 * np.sin(a)], 1), [.42] * 6, 3, M["argent"]), 60)), cor[os_]))
    finir(o, "SM_C_Pantin", 10000, 1024, pied=(0, 40, .5), az=-32, el=14, vues=(("jeu", -38, 34), ("face", -20, 8, .36, (0, 0, 128)), ("cote", -90, 4), ("dos", 146, 22), ("trois", 36, 14), ("dessus", -90, 72)))


# ================================================================== 6 et 7. Les plantes de Nayeli
def flore():
    """Matieres des deux plantes : chair verte, petales fuchsia, racines, fil a broder."""
    PS.GR["degats"] = .4
    peinte("peint_tige", .66, edge=1.1, ao=8, bump=.75, bump_scale=.5, streak=(1, 1, .3), lo=.55, hi=1.3, genre=None)
    peinte("peint_feuille", .60, edge=1.1, ao=8, bump=.5, bump_scale=.5, lo=.6, hi=1.3, genre=None)
    veines("peint_feuille", 7)
    peinte("peint_petale", .56, lueur_=True, edge=1.0, ao=8, bump=.5, bump_scale=.6, lo=.45, hi=1.25, genre=None)
    veines("peint_petale", 6)
    peinte("peint_racine", .86, edge=1.3, ao=9, bump=1.0, bump_scale=.5, streak=(1, .5, .5), lo=.5, hi=1.35, genre="bois")
    peinte("peint_epine", .38, edge=1.4, ao=5, bump=.4, lo=.6, hi=1.3, genre=None)
    peinte("peint_fil", .70, edge=1.0, ao=2.5, bump=.2, lo=.6, hi=1.4, genre=None)
    lueur("pollen", (1.0, .14, .50), .60, lo=.5, hi=1.3)


VERT, VERTF, VERTC, FUCH, FUCHF, OCRE, RAC, RACF = (np.array(q) for q in ((.050, .108, .032), (.018, .040, .022), (.165, .215, .060), (.560, .035, .245), (.130, .010, .075), (.400, .240, .055), (.120, .075, .042), (.036, .024, .018)))


def limbe(c, d, haut, L, w, n=8, m=5, courbe=.5, creux=.22, dents=0.0, nd=9, seed=1, pointe=.05, larg=((0, .30), (.18, .72), (.45, 1.0), (.75, .72), (1, .05)), ep=.5, mat="peint_feuille", vrille=0.0):
    """Feuille ou petale : part de c vers d, monte vers haut puis retombe (courbe) ; bords dentes ou manges. Renvoie (piece, u en travers, t le long)."""
    g = np.random.default_rng(seed)
    c, d = np.asarray(c, float), unit(np.asarray(d, float))
    h = unit(np.asarray(haut, float) - d * (np.asarray(haut, float) @ d))
    s = np.cross(h, d)
    t = np.linspace(0, 1, n)
    a = courbe * t                                              # angle parcouru : la ligne s'enroule vers le bas
    st = L / (n - 1)
    X = c + np.concatenate([[np.zeros(3)], np.cumsum(((d * np.cos(a)[:, None] - h * np.sin(a)[:, None]) * st)[:-1], 0)])
    T_ = d * np.cos(a)[:, None] - h * np.sin(a)[:, None]
    H_ = np.cross(T_, s)
    W = np.interp(t, *zip(*larg)) * w
    u = np.linspace(-1, 1, m)
    G = np.zeros((n, m, 3))
    for i in range(n):
        q = vrille * t[i]
        s_, h_ = s * math.cos(q) + H_[i] * math.sin(q), H_[i] * math.cos(q) - s * math.sin(q)
        for k in range(m):
            e_ = W[i] * u[k]
            if abs(u[k]) > .99 and 0 < i < n - 1:
                e_ *= 1 + dents * (1 if i % 2 else -.9) + g.normal(0, .06)
            G[i, k] = X[i] + s_ * e_ + h_ * (creux * W[i] * (abs(u[k]) ** 1.5 - .35) + .06 * w * g.normal())
    q = feuille3(G, ep, mat)
    set_col(q, "tt", np.tile(np.repeat(t, m), 2).astype(np.float32))
    return fige(q), np.tile(np.tile(u, n), 2), np.tile(np.repeat(t, m), 2)


def verdir(q, u, t, c0=VERTF, c1=VERT, bord=FUCHF, cote=VERTC, seed=1):
    """Feuille peinte : nervure claire, bord fuchsia sombre, taches et brulures."""
    P = getV(q).astype(float)
    c = mel(c0, c1, sstep(.0, .5, t)) * (1 + .5 * fbm(P / 6 + seed, 3, seed))[:, None]
    c = mel(c, cote, (np.abs(u) < .1) * .75)
    c = mel(c, bord, sstep(.75, 1.0, np.abs(u)) * .85)
    c = mel(c, (.150, .085, .035), sstep(.80, 1, t) * .7)
    return teint(q, c)


def souche(o, g, n, R, h, seed):
    """Racines noueuses qui agrippent le sol, avec un peu de terre soulevee."""
    L = [(ell3((0, 0, h * .35), (h * .95, h * .95, h * .75)), 0)]
    for i in range(n):
        a = TAU * i / n + g.uniform(-.2, .2)
        l = R * g.uniform(.72, 1.0)
        b = a + g.uniform(-.55, .55)
        P = [(math.cos(a) * h * .3, math.sin(a) * h * .3, h * .62), (math.cos(a) * l * .42, math.sin(a) * l * .42, h * .42), (math.cos(b) * l * .72, math.sin(b) * l * .72, 1.8), (math.cos(b + .15) * l, math.sin(b + .15) * l, -1.6)]
        L.append((limb3(P, [h * .42, h * .30, h * .19, h * .07]), 2.5))
    L.append(("-", box((0, 0, -20), (90, 90, 20)), .3))
    v = fonds(L, .95, 3)
    q = v.mesh(ronge(v.D, v, .9, 8, seed, 1.3), M["peint_racine"], 1300, 1)
    tailler(q, 3.4, .28, 26, seed)
    P = getV(q)
    P[:, 2] = np.maximum(P[:, 2], 0)
    setV(q, P)
    teint(q, lambda P, N: mel(mel(RAC, RACF, sstep(-.1, .3, fbm(P / 6, 3, 4))), VERT * .8, sstep(h * .5, h * 1.1, P[:, 2]) * .8 + sstep(.3, .8, N[:, 2] + .5 * fbm(P / 9, 3, 8)) * .45))
    o.append(eti(fige(q), "FIX"))
    return v


def plantetir():
    reset()
    commun()
    flore()
    o = []
    g = np.random.default_rng(86)
    souche(o, g, 7, 40, 15, 4)
    # ---- tige noueuse, courbee vers l'arriere
    TI = spline(betes2_rig.TIGE, 13)
    q = tuyaux([(TI, np.interp(np.linspace(0, 1, 13), [0, .3, .7, 1], [8.5, 5.6, 5.0, 6.6]) * (1 + .10 * np.sin(np.arange(13) * 2.4)), RAC * .8, VERT)], "peint_tige", 9, 50)
    set_col(q, "tt", np.repeat(np.linspace(0, 1, 13), 9).astype(np.float32))
    P = getV(q).astype(float)
    teint(q, mel(get_col(q, "peint")[:, :3], VERTF, sstep(-.05, .3, fbm(P / 6, 3, 3)) * .8))
    o.append(eti(fige(q), "ECH"))
    # ---- le carquois : un long calice brode, creux
    A_, B_ = np.array(betes2_rig.CARQ[0], float), np.array(betes2_rig.CARQ[1], float)
    d = unit(B_ - A_)
    s_ = np.array((0, 1.0, 0))
    h_ = np.cross(d, s_)
    h_ = h_ if h_[2] > 0 else -h_
    lg = float(np.linalg.norm(B_ - A_))
    X = np.array([A_ + d * lg * k + h_ * z for k, z in ((-.06, -2), (.14, -3.2), (.40, -2.6), (.70, 0), (1.0, 0))])
    v = fonds([(limb3(X, [5.5, 11.6, 13.8, 11.0, 13.4]), 0), ("-", limb3([A_ + d * lg * .30 - h_ * 2, A_ + d * lg * .72, B_ + d * 6], [6.5, 8.4, 12.0]), .8), ("-", box(tuple(B_ + d * 15), (15, 30, 30), 0, rot(0, -math.degrees(math.asin(d[2])), 0)), .6)], .95, 3)
    D = ronge(v.D, v, .5, 8, 4, .5)
    q = v.mesh(D, M["peint_tige"], 1500, 1)
    P, N = getV(q).astype(float), getN(q).astype(float)
    co = lambda P: ((P - A_) @ d / lg, np.arctan2((P - A_) @ s_, (P - A_) @ h_), np.linalg.norm(P - A_ - ((P - A_) @ d)[:, None] * d, axis=1))
    k, a, r = co(P)
    dehors = lambda P, N: ((N * unit(P - A_ - ((P - A_) @ d)[:, None] * d)).sum(1) > -.1) * 1.0
    setV(q, P + N * (dehors(P, N) * (.9 * np.abs(np.cos(a * 4)) - .3))[:, None])      # huit cotes
    fige(tailler(q, 3.6, .22, 30, 5))

    def calice(P, N):
        k, a, r = co(P)
        c = mel(VERT * 1.1, VERTF, sstep(-.05, .3, fbm(P / 7, 3, 4)) * .8)
        c = mel(c, VERTC, sstep(.80, .98, np.abs(np.cos(a * 4))) * .6)
        c = mel(c, FUCHF * 1.5, sstep(.62, 1.0, k + .10 * fbm(P / 5, 3, 7)) * .9)
        c = mel(c, OCRE * .5, sstep(.10, -.05, k) * .6)
        return mel(c, FUCHF * .5, 1 - dehors(P, N))
    o.append(eti(teint(q, calice), "CAGE"))
    # broderies : trois galons en chevrons, au fil fuchsia et ocre
    for i, (k0, c_, n) in enumerate(((.26, FUCH, 24), (.50, OCRE * 1.2, 26), (.66, FUCH, 22))):
        Y, Nn = dehors_(v, D, A_ + d * lg * k0 - h_ * 1.5, d, n, .55)
        Y = Y + d * (np.where(np.arange(n) % 2, 1.7, -1.7))[:, None]
        q = sangle(Y, Nn, .62, .7, "peint_fil", c_, True)
        o.append(eti(fige(q), "CAGE"))
        Y2, N2 = dehors_(v, D, A_ + d * lg * (k0 + .055) - h_ * 1.5, d, n // 2, .55)
        q = points_(Y2, N2, 6.0, 1.5, .5, "peint_fil", seed=i + 2, ferme=True, biais=.0)
        o.append(eti(fige(net(teint(q, (OCRE, FUCH, OCRE)[i] * 1.2), 40)), "CAGE"))
    # bourrelet de la gueule
    Y, Nn = dehors_(v, D, B_ - d * 1.8, d, 18, .2)
    q = net(tube(np.concatenate([Y, Y[:1]]), [1.9, 2.4, 1.8] * 6 + [1.9], 6, M["peint_petale"]), 50)
    o.append(eti(fige(teint(q, lambda P, N: FUCH * (.55 + .4 * fbm(P / 4, 3, 4))[:, None])), "CAGE"))
    # ---- le faisceau d'epines, pret a partir
    P, Dd, Ll = [], [], []
    for i in range(17):
        a, r = i * 2.4, 7.6 * math.sqrt((i + .4) / 17)
        e_ = s_ * math.cos(a) * r + h_ * math.sin(a) * r
        P.append(B_ - d * 24 + e_ * .55)
        Dd.append(d * 46 + e_ * .85)
        Ll.append(np.linalg.norm(Dd[-1]) * (1.12 - .035 * r + g.uniform(-.05, .05)))
    o.append(eti(fige(epines(P, Dd, Ll, 1.9, "peint_epine", RACF * 1.2, OCRE * 1.7, 5, 4, .04, (0, 0, 1))), "P3"))
    q = brins(np.array(P)[::2] + d * 15, np.array(Dd)[::2], 8.5, 2.2, FUCH * .8, FUCH * .35, "peint_petale", .05, 3, 5, .5, (.4, 1, .1), .4)      # empennages
    q.data.color_attributes.remove(q.data.color_attributes["tt"])
    o.append(eti(fige(q), "P3"))
    o.append(eti(net(H.blob(tuple(B_ - d * 17), (8.0, 8.0, 8.0), "pollen", sub=2), 0), "CAGE"))
    # ---- petales dechires, retournes
    for i in range(7):
        a = TAU * i / 7 + .2
        e_ = s_ * math.cos(a) + h_ * math.sin(a)
        q, u, t = limbe(B_ + e_ * 11.6 - d * 1.0, e_ * .90 + d * .62, d * .90 - e_ * .62, 25 + 6 * (i % 2) + 3 * (e_[2] > .3), 9.0, 8, 5, -.85 + .30 * g.normal(), .30, .19, 9, 20 + i, larg=((0, .55), (.25, .90), (.55, 1.0), (.82, .62), (1, .06)), ep=.6, mat="peint_petale", vrille=.25 * (-1) ** i)
        P = getV(q).astype(float)
        c = mel(FUCHF * 1.2, FUCH * .74, sstep(.05, .6, t)) * (1 + .6 * fbm(P / 5, 3, i))[:, None]
        c = mel(c, FUCHF * .8, sstep(.35, 1.05, np.abs(u)) * .55 + sstep(.60, 1, t) * .8)
        c = mel(c, OCRE * 1.3, (np.abs(np.abs(u) - .5) < .06) * (t > .1) * (t < .75) * (np.sin(t * 40) > -.2) * .9)      # points brodes
        o.append(eti(teint(q, c, .10 * sstep(.45, .0, t)), "CRETE"))
    for i in range(6):                                           # sepales verts, plaques contre le calice
        a = TAU * i / 6 + .5
        e_ = s_ * math.cos(a) + h_ * math.sin(a)
        q, u, t = limbe(A_ + d * 3 + e_ * 7.5 - h_ * 2, e_ * .62 + d * .9, e_ * .9 - d * .6, 21, 5.0, 6, 3, .55, .3, .20, 7, 40 + i, ep=.6)
        o.append(eti(verdir(q, u, t, seed=i), "CAGE"))
    # ---- grandes feuilles basses, boutons clos, aiguillons, fibres
    for i, (a, l, w, z) in enumerate(((.5, 44, 12, 12), (1.75, 39, 11, 14), (2.9, 46, 12.5, 12), (4.15, 40, 11, 15), (5.4, 43, 12, 13))):
        q, u, t = limbe((8 * math.cos(a), 8 * math.sin(a), z), (math.cos(a), math.sin(a), .85), (0, 0, 1), l, w, 10, 5, 1.55, .34, .22, 9, 60 + i, ep=.7, vrille=.3 * (-1) ** i)
        P = getV(q)
        P[:, 2] = np.maximum(P[:, 2], .8)
        setV(q, P)
        o.append(eti(verdir(q, u, t, seed=i + 9), "AILES"))
    for s, nm, (x, z), l in ((1, "BA", (-13, 44), 1.0), (-1, "BB", (-15, 56), .8)):
        L_ = spline([(x + 2, 0, z), (x - 6, s * 12 * l, z + 9 * l), (x - 9, s * 21 * l, z + 5 * l), (x - 8, s * 25 * l, z - 4 * l)], 8)
        o.append(eti(fige(tuyaux([(L_, [2.2, 1.6, 1.4, 1.8], VERTF, VERT)], "peint_tige", 5, 60)), nm))
        c = L_[-1] + (1, s * .8, -6 * l)
        q = H.blob(tuple(c), (5.4 * l, 5.4 * l, 8.6 * l), "peint_petale", sub=2)
        P = getV(q).astype(float)
        an = np.arctan2(P[:, 1] - c[1], P[:, 0] - c[0])
        setV(q, P + (P - c) * (.16 * np.abs(np.sin(an * 2.5 + .12 * (P[:, 2] - c[2]))) - .06)[:, None])
        teint(q, lambda P, N, c=c: mel(FUCHF * 1.6, VERT, sstep(-1, 6 * l, P[:, 2] - c[2])), lambda P, N, c=c: .5 * sstep(-3.5 * l, -8 * l, P[:, 2] - c[2]))
        set_col(q, "tt", np.ones(len(P), np.float32))
        o.append(eti(fige(net(q, 40)), nm))
    k = np.linspace(.10, .92, 15)
    P = np.stack([np.interp(k, np.linspace(0, 1, 13), TI[:, i]) for i in range(3)], 1)
    a = np.arange(15) * 2.4
    N = np.stack([np.cos(a), np.sin(a), .35 + 0 * a], 1)
    q = epines(P + N * 4.4, N, g.uniform(9, 14, 15), 1.9, "peint_epine", VERTF, OCRE * 1.4, 4, 5, .25, (0, 0, -1))
    set_col(q, "tt", np.repeat(k, len(q.data.vertices) // 15).astype(np.float32))
    o.append(eti(fige(q), "ECH"))
    a = g.uniform(0, TAU, 16)
    P = np.stack([np.cos(a) * g.uniform(8, 24, 16), np.sin(a) * g.uniform(8, 24, 16), 2 + 0 * a], 1)
    q = brins(P, np.stack([np.cos(a) * .6, np.sin(a) * .6, 1 + 0 * a], 1), g.uniform(12, 24, 16), 1.5, VERTF, VERTC * .8, "peint_feuille", .5, 4, 5, .3, (.8, 1, .7, .05), .5)
    q.data.color_attributes.remove(q.data.color_attributes["tt"])
    o.append(eti(fige(q), "FIX"))
    finir(o, "SM_C_PlanteTir", 9000, 1024, pied=(0, 22, .8), az=-34, el=18, vues=(("jeu", -38, 42), ("face", -14, 8, .5, (24, 0, 92)), ("cote", -90, 4), ("dos", 146, 26), ("trois", 40, 20), ("dessus", -90, 80)))


def planteliane():
    reset()
    commun()
    flore()
    o = []
    g = np.random.default_rng(87)
    souche(o, g, 6, 42, 19, 9)
    n = 46
    LI = spline(betes2_rig.LIANE, 240)
    l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(LI, axis=0), axis=1))]
    ou = lambda s: np.stack([np.interp(np.asarray(s) * l[-1], l, LI[:, i]) for i in range(3)], -1)
    ray = lambda s: np.interp(s, [0, .10, .35, .65, .88, 1], [11.5, 8.8, 7.0, 5.0, 3.3, 3.0])

    def repere(s):
        """Axes transportes le long de la liane."""
        X = ou(np.linspace(0, 1, 121))
        T_ = unit(np.gradient(X, axis=0))
        U = [unit(np.cross(T_[0], (0, 1, 0)))]
        for t in T_[1:]:
            U.append(unit(U[-1] - t * (U[-1] @ t)))
        U = np.array(U)
        i = np.clip(np.round(np.asarray(s) * 120).astype(int), 0, 120)
        return T_[i], U[i], np.cross(T_[i], U[i])

    def colle_s(q, s):
        set_col(q, "tt", np.asarray(s, np.float32))
        return q
    s = np.linspace(0, 1, n)
    noue = 1 + .11 * np.sin(np.arange(n) * 1.9) + .05 * g.normal(0, 1, n)
    q = tuyaux([(ou(s), ray(s) * noue, VERTF, VERT)], "peint_tige", 10, 50)
    P = getV(q).astype(float)
    ts = np.repeat(s, 10)
    T_, U_, V_ = repere(ts)
    a = np.arctan2(((P - ou(ts)) * V_).sum(1), ((P - ou(ts)) * U_).sum(1))
    c = mel(mel(RAC * .8, VERT, sstep(0, .16, ts)), VERTF, sstep(-.05, .3, fbm(P / 7, 3, 3)) * .8)
    c = mel(c, FUCHF * 1.8, sstep(.62, 1.0, ts) * .8)
    c = mel(c, VERTC, sstep(.75, 1, np.cos(a * 2 + ts * 22)) * .45)
    colle_s(teint(q, c), ts)
    o.append(eti(fige(q), "ECH"))
    # ---- deux tiges tressees autour, un fil brode fuchsia
    for ph, r1, s1, tours, mat, c0, c1, sg, m in ((0, 3.6, .74, 4.2, "peint_tige", RAC, VERT * 1.2, 6, 48), (2.4, 2.6, .52, 3.4, "peint_tige", RACF * 1.4, VERTF * 1.6, 5, 36), (4.2, .85, .97, 9.0, "peint_fil", FUCH, FUCH * 1.1, 4, 88)):
        s = np.linspace(.0 if sg > 4 else .10, s1, m)
        T_, U_, V_ = repere(s)
        an = ph + tours * TAU * s / s1
        R_ = ray(s) * (1.12 if sg > 4 else 1.10) + r1 * (.35 if sg > 4 else .4)
        X = ou(s) + (U_ * np.cos(an)[:, None] + V_ * np.sin(an)[:, None]) * R_[:, None]
        X[:, 2] = np.maximum(X[:, 2], 2)
        q = tuyaux([(X, [r1, r1 * .92, r1 * .80, r1 * .62, r1 * .08], c0, c1)], mat, sg, 60)
        o.append(eti(fige(colle_s(q, np.repeat(s, sg))), "ECH"))
    # ---- crochets, sur le dehors de la courbe et tout autour vers la pointe
    ns = 46
    s = np.linspace(.13, .955, ns)
    T_, U_, V_ = repere(s)
    an = np.arange(ns) * 2.4
    N = U_ * np.cos(an)[:, None] + V_ * np.sin(an)[:, None]
    q = epines(ou(s) + N * ray(s)[:, None] * .85, N * .95 - T_ * .45, np.interp(s, [0, .5, 1], [11, 12, 15]) * g.uniform(.8, 1.15, ns), np.interp(s, [0, 1], [2.6, 2.1]), "peint_epine", FUCHF * 1.3, OCRE * 1.6, 5, 4, .35, (0, 0, 0))
    k = len(q.data.vertices) // ns
    P = getV(q).astype(float).reshape(ns, k, 3)
    P[:, -1] -= T_ * np.interp(s, [0, 1], [3.5, 5.0])[:, None]      # la pointe se recourbe vers la racine : elle accroche au retour
    setV(q, P.reshape(-1, 3))
    o.append(eti(fige(colle_s(q, np.repeat(s, k))), "ECH"))
    # ---- feuilles le long de la liane
    for i, s in enumerate(np.linspace(.16, .84, 11)):
        T_, U_, V_ = (q_[0] for q_ in repere(np.array([s])))
        an = 1.1 + i * 2.2
        N = U_ * math.cos(an) + V_ * math.sin(an)
        q, u, t = limbe(ou(s) + N * ray(s) * .8, N * .85 + T_ * .55, T_ * .4 + np.array((0, 0, .8)), 25 - 8 * s + 3 * g.normal(), 7.4 - 2.2 * s, 7, 5, 1.3, .32, .24, 7, 80 + i, ep=.5, vrille=.35 * (-1) ** i)
        o.append(eti(colle_s(verdir(q, u, t, seed=i), np.full(len(t), s)), "ECH"))
    # ---- la gueule au bout : cinq petales ferres de crocs, refermes en griffe
    F0 = ou(1.0)
    T_, U_, V_ = (q_[0] for q_ in repere(np.array([1.0])))
    q = H.blob(tuple(F0 + T_ * 3.5), (6.4, 6.4, 6.4), "peint_tige", sub=2)
    o.append(eti(fige(net(teint(q, lambda P, N: mel(VERT, FUCHF * 1.5, sstep(-3, 5, (P - F0) @ T_))), 0)), "TETE"))
    o.append(eti(net(H.blob(tuple(F0 + T_ * 9), (4.2, 4.2, 4.2), "pollen", sub=1), 0), "TETE"))
    for i in range(5):
        a = TAU * i / 5 + .3
        e_ = U_ * math.cos(a) + V_ * math.sin(a)
        q, u, t = limbe(F0 + T_ * 5 + e_ * 4.8, T_ * .72 + e_ * .75, e_ * .8 - T_ * .6, 25, 7.0, 8, 5, 1.25, .45, .10, 7, 120 + i, larg=((0, .55), (.3, 1.0), (.6, .85), (.85, .45), (1, .05)), ep=.7, mat="peint_petale")
        P = getV(q).astype(float)
        c = mel(FUCHF * 1.3, FUCH * .76, sstep(.05, .7, t)) * (1 + .4 * fbm(P / 4, 3, i))[:, None]
        c = mel(c, VERTF, sstep(.8, 1, np.abs(u)) * .7)
        o.append(eti(teint(q, c, .10 * sstep(.4, 0, t)), "CRETE"))
        G = P[:len(P) // 2].reshape(8, 5, 3)
        w = [(G[j_, k_], unit(G[j_, k_] - G[j_, 2]) * .8 - e_ * .7 + T_ * .3) for j_ in (3, 5, 6) for k_ in (0, 4)] + [(G[7, 2], unit(G[7, 2] - G[6, 2]))]
        q = epines([x for x, _ in w], [y for _, y in w], [6.5] * 6 + [9.0], [1.15] * 6 + [1.6], "peint_epine", OCRE * .6, OCRE * 2.0, 4, i, .1, tuple(-e_))
        set_col(q, "tt", np.repeat([3 / 7, 3 / 7, 5 / 7, 5 / 7, 6 / 7, 6 / 7, 1.0], len(q.data.vertices) // 7).astype(np.float32))
        o.append(eti(fige(q), "CRETE"))
    # ---- feuilles basses, vrilles, fibres
    for i, (a, l_, w, z) in enumerate(((.35, 46, 12.5, 13), (1.6, 40, 11, 16), (2.75, 42, 11.5, 14), (3.95, 45, 12, 13), (5.2, 41, 11.5, 15))):
        q, u, t = limbe((10 * math.cos(a), 10 * math.sin(a), z), (math.cos(a), math.sin(a), .80), (0, 0, 1), l_, w, 10, 5, 1.55, .34, .24, 9, 60 + i, ep=.7, vrille=.3 * (-1) ** i)
        P = getV(q)
        P[:, 2] = np.maximum(P[:, 2], .8)
        setV(q, P)
        o.append(eti(verdir(q, u, t, seed=i + 19), "AILES"))
    for s, nm in ((1, "BA"), (-1, "BB")):
        a = np.linspace(0, 1, 14)
        e_ = np.maximum(0, a - .55) / .45
        X = np.stack([10 + 14 * a - 6 * np.sin(e_ * 5.5) * (1 - .5 * e_), s * (8 + 16 * a), 14 + 34 * a - 7 * (1 - np.cos(e_ * 5.5)) * (1 - .45 * e_)], 1)
        o.append(eti(fige(tuyaux([(X, [2.4, 1.7, 1.2, .8, .4], VERTF, FUCHF * 2)], "peint_tige", 5, 60)), nm))
    a = g.uniform(0, TAU, 14)
    P = np.stack([np.cos(a) * g.uniform(10, 26, 14), np.sin(a) * g.uniform(10, 26, 14), 2 + 0 * a], 1)
    q = brins(P, np.stack([np.cos(a) * .6, np.sin(a) * .6, 1 + 0 * a], 1), g.uniform(12, 24, 14), 1.5, VERTF, VERTC * .8, "peint_feuille", .5, 4, 5, .3, (.8, 1, .7, .05), .5)
    q.data.color_attributes.remove(q.data.color_attributes["tt"])
    o.append(eti(fige(q), "FIX"))
    finir(o, "SM_C_PlanteLiane", 9000, 1024, pied=(0, 26, .8), az=-52, el=18, vues=(("jeu", -38, 42), ("tete", -60, 10, .42, (34, 0, 100)), ("cote", -90, 4), ("dos", 146, 26), ("face", 0, 12), ("dessus", -90, 80)))

# ------------------------------------------------------------------ Lancement
if __name__ == "__main__":
    for what in sys.argv[sys.argv.index("--") + 1:]:
        if what.startswith("rig="):
            betes2_rig.lance(what[4:].split("/"))
            continue
        CUIT[0] = not what.startswith("k_")
        CP.PREVIEW = MV.PREVIEW = ESSAIS if what.startswith("k_") else blib.PREVIEW
        globals()[what[2:] if what.startswith("k_") else what]()
    log("FINI")
