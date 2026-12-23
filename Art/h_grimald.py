"""Grimald, le Mycologue : vieil homme voute de Sel-Morne, chapeau moussu ou niche un oiseau, cape de feuilles mortes, hotte d'osier pleine de champignons (voir CHAMPIONS_60.md, 36).

Lancer : pool.ps1 'h_grimald:croquis36' | 'h_grimald:champion36' | 'h_grimald:arme36'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from lot30 import *
from h_ferreol import anneau_membre, poche_
from h_perle import _noeuds, cadre_, couture_, couture_m, irise, morceau, piece_, pose_, reflet_boule, trapeze, use_
from h_cheneval import nid, racine
from h_olga import rayons

brancher(sys.modules[__name__])
_coque = bd._coque
TEINT = (.470, .292, .205)
BARBE, BARBEC = A3(.300, .235, .125), A3(.740, .640, .420)
MOU, MOUC = A3(.040, .068, .016), A3(.215, .260, .060)
FEUILLES = [A3(.300, .120, .030), A3(.420, .185, .040), A3(.180, .070, .028), A3(.500, .270, .070), A3(.240, .105, .050), A3(.110, .055, .030), A3(.200, .170, .060)]


# ------------------------------------------------------------------ Outils
def drape(tv, D, TH, Z, off=1.4, evase=0.0, ax=-1.2, lisse=1.8, bas=100.0, plis=None):
    """Etoffe qui tombe : elle suit le corps, puis descend sans jamais rentrer."""
    TH, Z = np.broadcast_arrays(TH, Z)
    G = enroule(tv, D, (0, ax, 70), (0, ax, 160), TH, (np.maximum(Z, bas) - 70) / 90, off, 40, lisse)
    R = np.maximum.accumulate(np.linalg.norm(G[..., :2] - (0, ax), axis=2), axis=0)
    k = np.clip((Z.max() - Z) / (Z.max() - Z.min()), 0, 1)
    R = R + evase * k ** 1.3 + (plis(TH, k) if plis else 0)
    return np.stack([np.sin(TH) * R, ax - np.cos(TH) * R, Z], 2)


def rapiece(G, i0, i1, j0, j1, mat, trim, taille, zb, h=.95, n=8, m=8, fil=None, wave=.45, ep=.4, bord=.35, tourne=0.0):
    """Piece cousue sur une etoffe deja posee (grille G), avec ses gros points."""
    u, w = np.meshgrid(np.linspace(0, 1, m), np.linspace(0, 1, n))
    u, w = u + tourne * (w - .5), w - tourne * (u - .5)
    I_, J_ = i0 + (i1 - i0) * w, j0 + (j1 - j0) * u
    a, b = np.floor(I_).astype(int), np.floor(J_).astype(int)
    fa, fb = (I_ - a)[..., None], (J_ - b)[..., None]
    g = lambda x, y: G[np.clip(x, 0, G.shape[0] - 1), np.clip(y, 0, G.shape[1] - 1)]
    Q = (g(a, b) * (1 - fb) + g(a, b + 1) * fb) * (1 - fa) + (g(a + 1, b) * (1 - fb) + g(a + 1, b + 1) * fb) * fa
    d = unit((Q - (0, -1, 0)) * (1, 1, 0))
    Q = Q + d * h
    out = [suit(coque(Q, mat, trim, tuple(Q.mean((0, 1)) - d.mean((0, 1)) * 20), ep, bord, .18, .12, -.3, m, n, False, (1, 1, 1, 1) if trim else (0, 0, 0, 0), True, angle=26), taille, zb, wave)]
    if fil:
        B = np.concatenate([Q[0, ::2], Q[::2, -1], Q[-1, ::-2], Q[::-2, 0]])
        c = Q.mean((0, 1))
        for p in B:
            e, o = unit(p - c), unit((p - (0, -1, p[2])) * (1, 1, 0))
            out.append(suit(net(tube([p - e * 1.0 + o * (ep + .1), p + o * (ep + .5), p + e * .9 - o * .2], [.15, .22, .12], 4, M[fil]), 0), taille, zb, wave))
    return out


def champi(c, axe, h, R, m="chap1", bombe=.62, seg=14, courbe=(0, 0), pied="pied", dessous="lamelle", verrues=0, seed=1, leve=.0):
    """Champignon : pied renfle, chapeau tourne, lamelles qui luisent dessous."""
    c, n = np.asarray(c, float), unit(axe)
    F_ = cadre_(n, (0, 0, 1) if abs(n[2]) < .9 else (0, 1, 0))
    s, f = F_[0], F_[1]
    t = c + n * h + s * courbe[0] + f * courbe[1]
    r = min(R * .34, h * .30)
    L = [net(tube(spline([c - n * h * .15, c + n * h * .30, c + n * h * .72 + (t - c - n * h) * .5, t + n * R * .1], 7), [r * 1.25, r * 1.15, r * .85, r * .75, r * .72, r * .72, r * .8], 7, M[pied]), 40)]
    H_ = R * bombe
    q = [(.02, H_), (R * .34, H_ * .94), (R * .66, H_ * .72), (R * .90, H_ * .36), (R, H_ * (.02 + leve)), (R * .985, -H_ * .16 + leve * H_), (R * .90, -H_ * .10 + leve * H_ * .8)]
    ch = [net(lathe(q[::-1], seg, M[m], "chapeau"), 34), net(lathe([(r * .9, H_ * .16), (R * .55, -H_ * .02 + leve * H_ * .3), (R * .93, -H_ * .06 + leve * H_ * .85)][::-1], seg, M[dessous], "lames"), 0)]
    for x in ch:
        bpy_normales(x)
    if verrues:
        g = np.random.default_rng(seed)
        for i in range(verrues):
            a, k = i * 2.4 + g.uniform(-.3, .3), math.sqrt((i + .6) / verrues) * .86
            z = np.interp(k, [0, .34, .66, .90, 1], [H_, H_ * .94, H_ * .72, H_ * .36, 0])
            w = R * g.uniform(.055, .105)
            ch.append(net(H.blob((math.cos(a) * k * R, math.sin(a) * k * R, z), (w, w, w * .7), "verrue", sub=1), 30))
    F2 = cadre_(unit(n + s * courbe[0] / max(h, 1) * .8 + f * courbe[1] / max(h, 1) * .8), (0, 0, 1) if abs(n[2]) < .9 else (0, 1, 0))
    return L + pose_(ch, t, F2)


def feuille(c, d, haut, L_, w, coul, seed=1, courbe=.22, creux=.30):
    """Feuille morte : recroquevillee, nervure claire, bords brules."""
    g = np.random.default_rng(seed)
    d, h = unit(d), np.asarray(haut, float)
    h = unit(h - d * (h @ d))
    s = np.cross(d, h)
    n, X_ = 8, np.array([-1, -.52, 0, .52, 1])
    v = np.linspace(0, 1, n)
    W = w * np.interp(v, [0, .10, .32, .60, .85, 1], [.10, .50, 1, .90, .50, .05]) * (1 + .20 * np.sin(v * TAU * 2.6 + g.uniform(0, 6)))                      # bord lobe, comme le chene
    cb, cr, tw = courbe * g.uniform(.2, 1.8), creux * g.uniform(-.5, 1.7), g.uniform(-.5, .5)
    V, C = [], []
    for e in (.13, -.13):
        for i in range(n):
            for x in X_:
                z = L_ * cb * v[i] ** 2 + cr * W[i] * x * x + tw * x * W[i] * v[i] + (e if abs(x) < 1 else 0) + (.22 if x == 0 and e > 0 else 0)
                V.append(np.asarray(c, float) + d * L_ * (v[i] - .10 * abs(x) * (i % 2)) + s * x * W[i] + h * z)
                C.append(np.asarray(coul) * (1.45 if x == 0 else .62 if abs(x) == 1 else (.85, 1.18)[i % 2]) * (1 - .30 * v[i]) * (1 if e > 0 else .7))
    m = len(X_)
    F = [(i * m + j_, i * m + j_ + 1, (i + 1) * m + j_ + 1, (i + 1) * m + j_) for i in range(n - 1) for j_ in range(m - 1)]
    F += [tuple(q + n * m for q in f_[::-1]) for f_ in F]
    o = mesh("feuille", np.array(V), F, M["crin"])
    A = (V[1] - V[0]) @ d, np.cross(V[F[8][1]] - V[F[8][0]], V[F[8][3]] - V[F[8][0]]) @ h
    if A[1] < 0:
        o.data.flip_normals()
    return reteint(net(o, 40), np.array(C))


def tapis(f, n, m, h, seuil=.0, seed=1, ferme=True, freq=.55, c0=None, c1=None):
    """Mousse : une nappe bosselee au-dessus de la surface f(i, j) -> (point, normale) ; la ou le bruit est bas elle rentre dessous."""
    g = np.random.default_rng(seed)
    K = g.uniform(-1, 1, (9, 3)) * freq * np.linspace(.6, 2.2, 9)[:, None]
    ph = g.uniform(0, TAU, 9)
    V, C = [], []
    c0, c1 = MOU if c0 is None else c0, MOUC if c1 is None else c1
    for i in range(n):
        for j_ in range(m):
            p, e, b = f(i / (n - 1), j_ / (m if ferme else m - 1))
            r = np.sin(K @ p + ph).sum() / 3.6
            V.append(p + e * (h * np.clip(r - seuil, -.28, .9) + b))
            k = np.clip(.5 + .75 * (r - seuil), 0, 1.25)
            C.append((c0 + (c1 - c0) * k) * g.uniform(.75, 1.25))
    F = [(i * m + j_, i * m + (j_ + 1) % m, (i + 1) * m + (j_ + 1) % m, (i + 1) * m + j_) for i in range(n - 1) for j_ in range(m if ferme else m - 1)]
    o = mesh("mousse", np.array(V), F, M["crin"])
    bpy_normales(o)
    return reteint(net(o, 16), np.array(C))


def barbe_de_mousse(p, n, l, seed=1, w=.7):
    g = np.random.default_rng(seed)
    n = unit(n)
    return meche4([p, p + n * .8 + (0, 0, -l * .25), p + n * .7 + (g.uniform(-.8, .8), 0, -l * .65), p + n * .4 + (g.uniform(-1.4, 1.4), 0, -l)], w * g.uniform(.7, 1.3), MOU * g.uniform(1.2, 2.2), MOUC * g.uniform(.8, 1.3), 6, (.7, 1, .8, .5, .03), dehors=tuple(n), ep=.5, vrille=g.uniform(-.8, .8))


def bilan(o, T=()):
    """Ou passent les triangles : compte par matiere, les plus lourdes d'abord."""
    N = {}
    for q in list(o) + list(T):
        q.data.calc_loop_triangles()
        m = q.data.materials[0].name.split(".")[0] if q.data.materials else "?"
        a = N.setdefault(m, [0, 0])
        a[0] += 1
        a[1] += len(q.data.loop_triangles)
    log("bilan", sum(x[1] for x in N.values()), *("%s %dx %d" % (m, *x) for m, x in sorted(N.items(), key=lambda q: -q[1][1])[:16]))


def fonte(o, T, W=(), cible=124000, mini=100, garde=("peau", "chair")):
    """Ramene le modele sous la limite de triangles : toutes les pieces maigrissent dans la meme proportion, sauf le visage et les tres petites.

    Tient compte de l'allegement que heros4.lance fait ensuite sur les grandes pieces du corps."""
    nt = lambda q: len(q.data.loops) - 2 * len(q.data.polygons)
    ap = lambda n: n if n <= 700 else max(700, .5 * n) if n < 2500 else .55 * n
    libre = lambda q: nt(q) > mini and q.data.materials[0].name.split(".")[0] not in garde
    fixe = sum(ap(nt(q)) for q in list(W) + [q for q in o if not libre(q)]) + sum(nt(q) for q in T if not libre(q))
    for passe in range(4):
        A, B_ = [(q, nt(q)) for q in o if libre(q)], [(q, nt(q)) for q in T if libre(q)]
        tot = lambda r: fixe + sum(ap(max(mini, n * r)) for _, n in A) + sum(max(mini, n * r) for _, n in B_)
        r, t0 = 1.0, int(tot(1.0))
        while tot(r) > cible and r > .45:
            r -= .01
        log("fonte", "%.2f" % r, "avant", t0, "vise", int(tot(r)))
        if r > .995:
            break
        for q, n in A + B_:
            if n * r > mini:
                apply_mod(q, "DECIMATE", ratio=r)

# ------------------------------------------------------------------ Matieres
def matieres_():
    matieres()
    N = dict(genre=None)
    mk("chap1", (.500, .165, .026), .36, .02, lo=.45, hi=1.7, edge=1.5, scale=.07, ao=6, bump=.10, cavity=.9, **N)
    mk("chap2", (.300, .052, .026), .40, .02, lo=.45, hi=1.8, edge=1.6, scale=.07, ao=6, bump=.10, cavity=.9, **N)
    mk("chap3", (.480, .330, .150), .52, .0, lo=.5, hi=1.6, edge=1.4, scale=.07, ao=6, bump=.12, cavity=.9, **N)
    mk("chapl", (1.0, .400, .045), .34, .0, emis=.55, lo=.6, hi=1.5, edge=1.2, scale=.07, ao=5, bump=.05, cavity=.6, **N)
    mk("pied", (.600, .490, .320), .62, .0, lo=.45, hi=1.4, edge=1.3, scale=.05, ao=6, bump=.14, cavity=.9, **N)
    mk("verrue", (.860, .700, .420), .60, .0, emis=.12, lo=.6, hi=1.3, edge=1.2, scale=.05, ao=5, bump=.05, cavity=.6, **N)
    mk("lamelle", (1.0, .480, .080), .50, .0, emis=.75, lo=.6, hi=1.4, edge=1.0, scale=.05, ao=3, bump=0, cavity=.3, **N)
    mk("osier", (.330, .195, .080), .60, .0, lo=.35, hi=1.7, edge=1.8, scale=.05, ao=7, bump=.20, cavity=1.0, **N)
    mk("osierc", (.480, .310, .140), .58, .0, lo=.35, hi=1.6, edge=1.8, scale=.05, ao=7, bump=.20, cavity=1.0, **N)
    mk("lentille", (.560, .660, .600), .05, .1, emis=.12, lo=.7, hi=1.4, edge=1.2, scale=.08, ao=3, bump=0, cavity=.3, **N)
    mk("laitonv", (.420, .250, .080), .36, .92, lo=.4, hi=1.9, edge=2.0, scale=.06, ao=6, bump=.08, cavity=.95, **N)
    mk("papier", (.640, .540, .360), .75, .0, lo=.5, hi=1.3, edge=1.3, scale=.05, ao=6, bump=.08, cavity=.9, **N)
    mk("noir", (.012, .010, .010), .25, .0, **N)
    mk("fiole", (.100, .150, .110), .08, .0, emis=.05, lo=.6, hi=1.5, edge=1.4, scale=.06, ao=4, bump=0, cavity=.4, **N)
    use_("laitonv", (.060, .180, .130), (.54, .68), .20, .6)
    use_("chap1", (.780, .400, .100), (.50, .72), .14, .5)
    use_("chap1", (.230, .045, .014), (.55, .67), .085, .8, graine=6)
    use_("chapl", (.700, .150, .012), (.52, .70), .16, .6, graine=2)
    braise_("spore_a", (1.0, .46, .06))
    braise_("spore_b", (1.0, .76, .28))
    for n, c in (("chap1", (.66, .27, .06)), ("chap2", (.45, .10, .05)), ("chap3", (.62, .45, .24)), ("chapl", (1, .56, .10)), ("pied", (.74, .62, .43)), ("verrue", (.95, .82, .55)), ("lamelle", (1, .62, .16)), ("osier", (.44, .28, .13)), ("osierc", (.60, .41, .20)), ("lentille", (.72, .84, .78)), ("laitonv", (.55, .36, .14)), ("papier", (.78, .68, .48)), ("fiole", (.18, .28, .20)), ("spore_a", (1, .60, .12)), ("spore_b", (1, .85, .42))):
        M[n].diffuse_color = (*c, 1)


# ------------------------------------------------------------------ L'arme
def escargot(c, n, s=1.0):
    """Un escargot en promenade : coquille en spirale, deux cornes."""
    c, n = np.asarray(c, float), unit(n)
    F_ = cadre_(n, (0, 0, 1))
    a = np.linspace(0, TAU * 2.4, 34)
    r = np.linspace(.15, 2.3, 34)
    L = [net(tube(np.stack([0 * a + .5 - .18 * r, np.cos(a) * r - .2, np.sin(a) * r + 2.9], 1), np.linspace(.35, 1.45, 34), 7, M["chap3"]), 40)]
    L.append(net(tube(spline([(0, -3.6, .1), (0, -1.0, .6), (0, 1.8, .7), (0, 3.8, 1.6), (0, 4.6, 2.6)], 10), [.15, .8, 1.0, 1.0, 1.0, .95, .85, .8, .75, .4], 7, M["pied"]), 40))
    for x in (.45, -.45):
        L += [net(tube([(x * .6, 4.5, 2.6), (x * 1.6, 5.4, 4.4)], [.20, .13], 5, M["pied"]), 0), net(H.blob((x * 1.6, 5.4, 4.5), (.27, .27, .27), "noir", sub=1), 0)]
    for q in L:
        setV(q, getV(q) * s)
    return pose_(L, c, F_)


def baton():
    """Baton noueux : des racines tiennent un champignon geant, lamelles phosphorescentes dessous."""
    L = [racine([(1.5, -2.0, -86), (0, .5, -68), (-1.6, -1.2, -44), (.2, .4, -20), (0, 0, 2), (.2, 0, 20), (1.8, 1.4, 40), (-1.2, -1.0, 58), (0, 0, 80)], [1.5, 2.2, 2.0, 2.3, 2.15, 2.2, 2.7, 3.1, 4.4], A3(.225, .130, .072), None, 40, 10, .16, 4, .55)]
    for i, (z, a, r) in enumerate(((-58, 1.0, 1.5), (-31, 3.6, 1.7), (31, 5.0, 1.8), (47, 2.2, 2.0))):         # noeuds et moignons
        d = A3(math.cos(a), math.sin(a), .35)
        L.append(racine([A3(0, 0, z), A3(0, 0, z) + d * 3.2, A3(0, 0, z) + d * (4.6 + r)], [r * 1.5, r, r * .7], A3(.21, .12, .065), A3(.42, .28, .15), 6, 7, .1, i))
    g = np.random.default_rng(8)
    for i in range(6):                                                               # racines qui grimpent et serrent le chapeau
        a = i * TAU / 6 + .3
        P = []
        for z, r, t in ((22 + 5 * i, 2.0, 0), (44 + 2 * i, 3.6, .9), (66, 4.6, 1.7), (80, 9.6, 2.1), (92, 15.8, 2.3), (100, 20.4, 2.45), (108, 19.8 + g.uniform(-1, 1), 2.6)):
            P.append((math.cos(a + t) * r, math.sin(a + t) * r, z))
        L.append(racine(P, [.7, 1.2, 1.35, 1.4, 1.25, 1.0, .22], A3(.205, .115, .062) * g.uniform(.8, 1.2), A3(.36, .23, .12), 20, 6, .14, 20 + i, .5))
    # Le champignon
    c, R, H_ = A3(0, 0, 95), 20.5, 13.5
    L.append(net(tube(spline([(0, 0, 70), (.4, .3, 82), (-.3, 0, 96), (0, 0, 102)], 10), [4.6, 4.9, 4.4, 4.0, 3.9, 3.9, 4.0, 4.2, 4.6, 5.0], 14, M["pied"]), 40))
    a = np.linspace(0, TAU, 40, endpoint=False)[None]
    w = np.linspace(0, 1, 6)[:, None]
    r = 4.1 + 4.6 * w ** 1.4 + .9 * w * np.cos(a * 9)
    L.append(coque(np.stack([np.cos(a) * r, np.sin(a) * r, 90.5 - 4.4 * w + .5 * w * np.sin(a * 5)], 2), "pied", None, (0, 0, 88), .35, .3, .15, .1, -.2, 40, 5, True, (0, 0, 0, 0), True, angle=34))      # l'anneau du pied
    m, n = 64, 15
    a, k = np.meshgrid(np.linspace(0, TAU, m, endpoint=False), np.linspace(.02, 1, n))
    bo = 1 + .035 * np.sin(a * 5 + 1) * k + .025 * np.sin(a * 11) * k ** 3
    r = R * k * bo
    z = c[2] + H_ * np.sqrt(np.clip(1 - (k * .985) ** 2.2, 0, 1)) - 1.2 * k ** 6 + .8 * np.sin(a * 3 + .5) * k ** 2
    G = np.stack([np.cos(a) * r + 1.6 * (1 - k), np.sin(a) * r, z], 2)
    V = [G.reshape(-1, 3)]
    F = [(i * m + j_, i * m + (j_ + 1) % m, (i + 1) * m + (j_ + 1) % m, (i + 1) * m + j_) for i in range(n - 1) for j_ in range(m)] + [tuple(range(m))[::-1]]
    b = G[-1]
    V += [b * (.985, .985, 1) - (0, 0, 1.5), b * (.93, .93, 1) - (0, 0, 1.2)]
    F += [((n - 1 + q) * m + j_, (n - 1 + q) * m + (j_ + 1) % m, (n + q) * m + (j_ + 1) % m, (n + q) * m + j_) for q in range(2) for j_ in range(m)]
    q = mesh("chapeau", np.concatenate(V), F, M["chap1"])
    bpy_normales(q)
    L.append(net(q, 40))
    for i in range(44):                                                              # lamelles
        t = i * TAU / 44
        d = A3(math.cos(t), math.sin(t), 0)
        l = 1.0 if i % 2 == 0 else .62
        zb = np.interp(t, a[0], b[:, 2])
        P = [d * (R * .95) + (0, 0, zb - .9), d * R * .68 + (0, 0, c[2] + .6), d * R * (.98 - l * .76) + (0, 0, c[2] + 3.6)]
        L.append(poutre(P, [.16, .20, .14], [.45, 2.3, 1.6], "lamelle" if i % 2 else "spore_a", (0, 0, 1), 2.4, 6, 7, 30))
    L.append(net(lathe([(R * .94, c[2] - .3), (R * .62, c[2] + 3.2), (R * .18, c[2] + 5.0)], 32, M["chap2"], "voute"), 40))
    for i in range(23):                                                              # verrues du dessus
        t, k_ = i * 2.4 + g.uniform(-.2, .2), math.sqrt((i + .7) / 23.5) * .93
        z_ = c[2] + H_ * math.sqrt(1 - (k_ * .985) ** 2.2) + .25
        s = g.uniform(.8, 1.75) * (1.15 - .45 * k_)
        L.append(tailler(net(H.blob((math.cos(t) * R * k_ + 1.6 * (1 - k_), math.sin(t) * R * k_, z_), (s, s, s * .62), "verrue" if i % 4 else "spore_b", sub=2), 24), 1.2, .5, 10, i))
    for i in range(9):                                                               # rosee phosphorescente qui goutte du bord
        t = i * TAU / 9 + .4
        zb = np.interp(t % TAU, a[0], b[:, 2])
        p, l = A3(math.cos(t) * R * .97, math.sin(t) * R * .97, zb - 1.4), g.uniform(1.6, 4.6)
        L += [net(tube([p + (0, 0, .4), p - (0, 0, l)], [.20, .12], 4, M["spore_a"]), 0), net(H.blob(tuple(p - (0, 0, l + .5)), (.55, .55, .85), "spore_b", sub=1), 0)]
    # Petits champignons, polypores, mousse, escargot
    for z, t, r, h, R_, m_ in ((60, .5, 3.0, 4.6, 3.2, "chapl"), (56, 1.1, 2.8, 3.6, 2.2, "chapl"), (63, 1.5, 3.2, 3.2, 1.8, "chap2"), (38, 3.9, 2.4, 3.6, 2.5, "chapl"), (34, 4.5, 2.2, 2.8, 1.7, "chapl"), (-40, 5.4, 2.0, 3.0, 2.0, "chap3"), (-44, 5.9, 2.0, 2.2, 1.4, "chapl")):
        d = A3(math.cos(t), math.sin(t), 0)
        L += champi(A3(0, 0, z) + d * r * .8, unit(d + (0, 0, .55)), h, R_, m_, .7, 12, (0, h * .22))
    p = A3(2.2, 1.6, 47.0)
    L += escargot(p + A3(.9, .5, 0) * 1.6, (.85, .5, .1), .95)
    f = lambda u, v: ((lambda e: (e * 2.35 + A3(-1.0, -.9, -55 + 16 * u), e, 0))(A3(math.cos(v * TAU), math.sin(v * TAU), 0)))
    L.append(tapis(f, 12, 13, 1.0, .05, 3, True, .9))
    # Poignee de corde, etiquette d'herbier
    poignee(L, -12, 12, 2.6, "cuirb" if "cuirb" in M else "cuir", "corde" if "corde" in M else "laitonv", 1.35, 1.0)
    q = A3(1.4, 2.6, 27)
    L += [net(tube(spline([q, q + (.8, 1.6, -1.5), q + (1.0, 2.0, -5)], 7), .18, 4, M["pied"]), 0), poutre([q + (1.0, 2.0, -5), q + (1.1, 2.4, -13)], [2.2], [.16], "papier", (.5, 1, 0), 6, 8, 4, 20)]
    for z in (-7, -8.5, -10):
        L.append(poutre([q + (1.0, 2.0, z) + unit(A3(1, -.5, 0)) * 1.4 + unit(A3(.5, 1, 0)) * .32, q + (1.0, 2.0, z) - unit(A3(1, -.5, 0)) * 1.3 + unit(A3(.5, 1, 0)) * .32], [.18], [.06], "noir", (.5, 1, 0), 3, 5, 2, 20))
    return L


arme_seule = baton


# ------------------------------------------------------------------ La tete
def chapeau(v, T):
    """Grand feutre avachi, couvert de mousse, avec ses locataires."""
    c = E0 + A3(0, 2.6, 6.2)
    pr = np.array([(0, 13.6), (3.5, 13.3), (6.8, 11.6), (8.9, 8.2), (9.8, 4.2), (10.2, .9), (11.6, -.3), (15.5, -.2), (20.5, -1.0), (25.0, -2.8), (27.2, -4.6), (27.0, -5.5), (24.5, -3.9), (20.0, -2.1), (15.0, -1.4), (10.4, -1.2), (9.4, 1.0)], float)

    def forme(P):
        P = np.array(P, float)
        r, a = np.hypot(P[..., 0], P[..., 1]), np.arctan2(P[..., 1], P[..., 0])
        k = np.clip((r - 11) / 16, 0, 1.2)
        P[..., 2] += k ** 1.4 * (2.2 * np.sin(a * 2 + .5) + 1.4 * np.sin(a * 3 + 2.0) + 2.4 * np.clip(-np.sin(a), 0, 1))      # bord mou, releve devant
        h = np.clip(P[..., 2] / 14, 0, 1) * (r < 11)
        P[..., 0] += 3.4 * h ** 2
        P[..., 1] += 2.6 * h ** 2
        P[..., 2] -= 2.2 * h ** 2 * np.clip(P[..., 0] / 6, -.6, 1)
        return P * (.96, 1.10, 1)
    m = 60
    a = np.linspace(0, TAU, m, endpoint=False)
    V = np.concatenate([forme(np.stack([np.cos(a) * max(r, .05), np.sin(a) * max(r, .05), 0 * a + z], 1)) for r, z in pr])
    n = len(pr)
    F = [(i * m + j_, i * m + (j_ + 1) % m, (i + 1) * m + (j_ + 1) % m, (i + 1) * m + j_) for i in range(n - 1) for j_ in range(m)] + [tuple(range(m))[::-1]]
    R_ = rot(-5, 4, 0)
    pl = lambda P: np.asarray(P, float) @ R_.T + c
    q = mesh("feutre", pl(V), F, M["feutre"])
    bpy_normales(q)
    T.append(tag(tailler(net(q, 34), 5.0, .5, 14, 2), "head"))

    def surf(t, b):                                                                  # t : 0 = pointe, 1 = bord
        s = t * 10.0
        f = lambda s_, b_: forme(A3(math.cos(b_ * TAU) * np.interp(s_, range(11), np.maximum(pr[:11, 0], .05)), math.sin(b_ * TAU) * np.interp(s_, range(11), np.maximum(pr[:11, 0], .05)), np.interp(s_, range(11), pr[:11, 1])))
        p = f(s, b)
        e = np.cross(f(s, b + .01) - f(s, b - .01), f(min(10, s + .1), b) - f(max(0, s - .1), b))
        e = unit(e) if np.linalg.norm(e) > 1e-9 else A3(0, 0, 1)
        e = e if (e[2] > 0 if s > 5.2 else e @ (p - A3(0, 0, 5)) > 0) else -e
        return p, e
    f = lambda i, j_: (lambda q_: (pl(q_[0]), q_[1] @ R_.T, .15))(surf(i * .97, j_))
    T.append(tag(tapis(f, 24, 64, 2.3, .02, 5, True, .42), "head"))
    r_ = [pl(forme(np.stack([np.cos(a) * q_, np.sin(a) * q_, 0 * a + z], 1))) for q_, z in ((10.6, 1.8), (10.5, 2.8))]               # ruban de corde
    for P in r_:
        T.append(tag(net(tube(np.vstack([P, P[:1]]), .52, 5, M["corde"]), 20), "head"))
    g = np.random.default_rng(12)
    for i in range(17):                                                              # la mousse pend du bord
        b = g.random()
        p, e = surf(.985, b)
        if -.9 < math.sin(b * TAU) < -.45 and abs(math.cos(b * TAU)) < .75:
            continue
        T.append(tag(barbe_de_mousse(pl(p) + (0, 0, .4), (p * (1, 1, 0)) @ R_.T, g.uniform(3.0, 8.5), i, .75), "head"))
    for t, b, h, R, m_, ve in ((.70, .30, 6.8, 4.6, "chapl", 0), (.74, .36, 4.4, 2.8, "chapl", 0), (.66, .245, 3.6, 2.2, "chapl", 0), (.30, .56, 5.2, 3.8, "chap2", 7), (.42, .66, 3.4, 2.2, "chap2", 5), (.80, .66, 4.6, 3.6, "chap3", 0), (.85, .73, 3.0, 2.2, "chapl", 0), (.16, .16, 4.0, 2.8, "chapl", 0), (.36, .07, 3.0, 1.9, "chapl", 0), (.90, .46, 3.0, 2.0, "chapl", 0)):
        p, e = surf(t, b)
        T += [tag(x, "head") for x in champi(pl(p), unit(e @ R_.T + (0, 0, .6)), h, R, m_, .66, 12, (g.uniform(-.8, .8), g.uniform(-.8, .8)), verrues=ve, seed=int(t * 99))]
    p, e = surf(.74, .985)                                                           # le nid et son locataire, sur sa gauche
    T += [tag(x, "head") for x in nid(pl(p) + (0, 0, 2.2), 5.6)]
    for i, (t, b) in enumerate(((.78, .84), (.60, .80), (.82, .56), (.50, .42))):     # feuilles tombees dessus
        p, e = surf(t, b)
        T.append(tag(feuille(pl(p) + e * 1.6, unit(np.cross(e, (g.normal(), g.normal(), .2))), e, 6.0, 2.4, FEUILLES[i], i), "head"))


def tete(k):
    v, T = tete4(k, TEINT, dict(nez=(0, -2.35, -1.55), base_nez=(0, -1.25, -.75), aile=(.36, -.55, -.10), racine=(.05, -1.25, .10), arcade=(.05, -.45, -.35), pommette=(.10, -.50, .25), joue=(-.60, .95, .20), tempe=(-.45, 0, 0), angle=(-.85, 0, .20), menton=(0, -.70, -.85), menton2=(-.35, -.25, -.60), levre=(0, .30, -.15), bouche=(.15, .10, -.25), front=(0, .15, .30), oreille=(.45, 0, -.35), coin_ext=(0, 0, -.28), coin_int=(0, 0, .02)), 12500, 1.0, retouche=vieux(1.0),
                 iris=(.720, .400, .080), sourcil=BARBE * 1.2, levres=(.350, .180, .140), poil=BARBE, barbe=.5, fronce=.10, epais=1.3, taches=26, regard=(-.10, .05),
                 marques=traits_age(TEINT, 1.15) + [([(0, -3.0), (0, -4.2)], [.8, 1.2], (.560, .200, .140), .50, False), ([(3.6, -2.7), (5.0, -3.1)], [.8, .5], (.560, .220, .150), .30, True), ([(-3.4, 3.4), (-3.35, 3.38)], [.30, .24], (.30, .17, .11), .6, False), ([(4.9, 1.9), (4.95, 1.88)], [.36, .30], (.32, .18, .12), .5, False)])
    r = np.random.default_rng(36)
    cap = v.nu - .5
    T.append(tag(couronne_cheveux(v, BARBE * .9, ep=.4, faces=2600), "head"))
    for lay in range(2):                                                             # cheveux longs et rares sous le chapeau
        for i in range(17):
            a = 1.38 + (TAU - 2.76) * (i + .5 * lay) / 16.5
            if a > TAU - 1.34:
                continue
            s, y = math.sin(a), -math.cos(a)
            q = sur_crane(v, cap, [(s, y, .32), (s, y, -.10), (s * .96, y * .96, -.55)], .1, .7 + .5 * lay, n=5)
            l = r.uniform(7, 15) * (1 if lay else .8)
            e = q[-1]
            c = BARBE * r.uniform(.8, 1.5)
            T.append(tag(meche4(np.vstack([q, [e + (s * 1.0, y * .8 + .3, -l * .35), e + (s * 1.9 + r.uniform(-.8, .8), y * 1.6 + .5, -l * .75), e + (s * 1.6 + r.uniform(-1.4, 1.4), y * 1.8 + .4, -l)]]), 1.25 * r.uniform(.7, 1.3), c, c + (BARBEC - c) * r.uniform(.4, .9), 8, (.4, 1, 1, .85, .5, .03), dehors=(s, y, .1), ep=.42, vrille=r.uniform(-.6, .6)), "hair"))
    for s in (1, -1):                                                                # sourcils en auvent
        for i in range(6):
            x = 1.0 + .82 * i
            z = 2.30 + .40 * math.sin(i * .75)
            p = E0 + (s * x, 2 - rayons(v, v.D, E0 + (s * x, 2, z), (0, -1, 0), 0, 14), z)
            T.append(tag(meche4([p + (-s * .5, .3, -.1), p + (s * .9, -1.0, .75), p + (s * 2.4, -1.6 + .25 * i, .55 - .22 * i + r.uniform(-.4, .4)), p + (s * 3.4, -1.3 + .3 * i, -.35 - .30 * i)], .80 * r.uniform(.8, 1.2), BARBE * r.uniform(1.2, 1.8), BARBEC * 1.1, 6, (.6, 1, .85, .5, .04), dehors=(0, -1, .3), ep=.55, vrille=r.uniform(-.4, .4)), "head"))
    # La barbe : elle descend jusqu'a la ceinture et sert de sous-bois
    tv, D = k.vt, k.T
    B = []
    for lay in range(5):
        N = (15, 15, 14, 13, 11)[lay]
        for i in range(N):
            x = (i + .5 * (lay % 2)) / (N - .5) * 2 - 1
            if x > 1:
                continue
            a = 1.42 * x
            e_ = (-.98, -.78, -.60, -.46, -.36)[lay] + (.10 + .05 * lay) * abs(x) ** 1.5
            if lay >= 3 and abs(a) < .60 + .12 * (lay - 3):
                continue
            c0 = E0 + (0, .5, -4.6)
            n_ = unit(A3(math.sin(a), -math.cos(a), e_))
            p = c0 + n_ * rayons(v, v.D, c0, n_, 0, 16)
            lg = np.interp(lay, [0, 1, 2, 3, 4], [150 - 38, 150 - 33, 150 - 27, 150 - 19, 150 - 10]) + 13 * abs(x) ** 1.5 + r.uniform(-3, 3)
            xs = lambda t: math.sin(a) * (8.4 - 2.6 * t) + 1.5 * t + .9 * math.sin(i * 1.7 + 5 * t)
            zs = np.linspace(150, max(lg, 110), 4)
            w = tv.onto(D, [(xs(j_ / 3), 0, min(z, 148.5)) for j_, z in enumerate(zs)], (0, -1, 0), 3.0 + .75 * lay)
            w[:, 2] = zs
            w[0] = w[0] * .45 + (p + n_ * 1.7 + (0, 0, -5)) * .55
            c = BARBE * r.uniform(.75, 1.45) * (1 + .10 * lay)
            B.append(meche4(np.vstack([[p - n_ * .5, p + n_ * (.9 + .16 * lay) + (0, 0, -1.5)], w]), 1.75 * r.uniform(.75, 1.25), c, c + (BARBEC - c) * r.uniform(.45, 1.0), 8, (.40, 1, 1.05, 1, .8, .5, .03), dehors=tuple(unit(n_ + A3(0, -.6, 0))), ep=.52, vrille=r.uniform(-.5, .5)))
    for s in (1, -1):                                                                # moustache tombante
        for i, (x, z, l) in enumerate(((.5, -5.2, 13), (.9, -5.6, 10.5), (1.5, -5.0, 15.5), (.3, -4.9, 9.0))):
            y = -rayons(v, v.D, E0 + (s * x, 0, z), (0, -1, 0), 0, 14)
            p = E0 + (s * x, y, z)
            B.append(meche4([p + (0, .3, .2), p + (s * 2.0, -1.2, -.7), p + (s * 4.2, -1.0, -3.8), p + (s * (4.6 + .5 * i), -2.2, -l * .72), p + (s * (3.8 + .7 * i), -2.6, -l)], 1.35, BARBE * (1.3 + .15 * i), BARBEC * 1.05, 10, (.5, 1, 1, .8, .5, .03), dehors=(s * .35, -1, 0), ep=.6))
    T += [tag(q, "head" if getV(q)[:, 2].min() > 147 else "hair") for q in B]
    for x, z, h, R, m_ in ((-3.4, 146.5, 3.4, 2.5, "chapl"), (-1.2, 144.0, 2.4, 1.6, "chapl"), (4.6, 141.0, 3.6, 2.8, "chap2"), (2.2, 134.0, 3.0, 2.2, "chapl"), (-2.6, 129.5, 3.6, 2.7, "chapl"), (.2, 126.5, 2.2, 1.5, "chapl"), (4.0, 124.0, 2.4, 1.7, "chap3"), (6.6, 151.5, 2.4, 1.7, "chapl")):
        p = tv.onto(D, [(x, 0, min(z, 146.5))], (0, -1, 0), 5.6 + .16 * max(0, z - 134))[0]
        p[2] = z
        T += [tag(q, "hair" if z < 150 else "head") for q in champi(p, (x * .05, -1, .45), h, R, m_, .70, 12, (0, h * .30), verrues=5 if m_ == "chap2" else 0)]
    chapeau(v, T)
    log("tete")
    return v, T


# ------------------------------------------------------------------ La hotte
def hotte():
    """Hotte d'osier, repere local : fond en z = 0, bouche en z = 46, dos du porteur vers -Y."""
    L = []
    rx, ry = lambda z: 10.0 + 5.4 * (z / 46) ** .9, lambda z: 7.6 + 3.4 * (z / 46) ** .9
    n = 22
    A = np.linspace(0, TAU, n * 2 + 1)
    for i in range(15):                                                              # brins tresses
        z = 2.0 + 43 * i / 14
        q = .62 * np.cos(A * n / 2 + PI * i) * 1.0
        P = np.stack([np.cos(A) * (rx(z) + q), np.sin(A) * (ry(z) + q), 0 * A + z + .25 * np.sin(A * 3 + i)], 1)
        L.append(net(tube(P, 1.42, 5, M["osier" if i % 3 else "osierc"]), 30))
    for i in range(n):                                                               # montants
        a = i * TAU / n
        z = np.linspace(0, 47.5, 7)
        L.append(net(tube(np.stack([np.cos(a) * (rx(z) + .3), np.sin(a) * (ry(z) + .3), z], 1), .82, 5, M["osierc"]), 30))
    t = np.linspace(0, TAU, 61)
    P = np.stack([np.cos(t) * (rx(47) + .4), np.sin(t) * (ry(47) + .4), 0 * t + 47.6 + .7 * np.sin(t * 2)], 1)
    L += [net(q, 24) for q in corde(P, 2.0, "osierc", 15, 76, 2, 6)]                       # bourrelet tresse
    z = np.linspace(0, 46, 6)
    q = lathe([(9.2 + 5.2 * x / 46, x) for x in z] + [(13.0, 42), (.02, 42)], 20, M["sombre"], "fond")
    setV(q, getV(q) * (1, .72, 1))
    L.append(net(q, 30))
    g = np.random.default_rng(36)
    for i in range(26):                                                              # la recolte
        k = math.sqrt((i + .5) / 26)
        a = i * 2.4
        p = A3(math.cos(a) * k * 12.2, math.sin(a) * k * 8.0, 42 - 2 * k)
        d = unit(A3(math.cos(a) * k * .65, math.sin(a) * k * .55, 1))
        R = g.uniform(2.6, 4.2) * (1.35 if i in (2, 7, 11) else 1)
        L += champi(p, d, g.uniform(6, 11) + 6.5 * (1 - k), R, ("chapl", "chapl", "chap2", "chapl", "chap3")[i % 5], g.uniform(.5, .85), 11, (g.uniform(-1.4, 1.4), g.uniform(-1.4, 1.4)), verrues=6 if i % 5 == 2 else 0, seed=i)
    for i in range(9):                                                               # fougeres et feuilles qui depassent
        a = i * TAU / 9 + .2
        p = A3(math.cos(a) * 13.5, math.sin(a) * 9.5, 45)
        L.append(feuille(p, unit(A3(math.cos(a), math.sin(a), .35 - .5 * (i % 2))), (0, 0, 1), 9.0, 2.8, (FEUILLES + [MOUC * 1.2, MOUC])[(i * 4) % 9], i))
    for i, (a, z, h, R) in enumerate(((1.25, 22, 3.4, 2.7), (1.50, 17, 2.8, 2.0), (1.05, 14.5, 2.4, 1.6), (2.5, 31, 3.0, 2.3), (2.72, 27, 2.4, 1.6), (.35, 34, 3.0, 2.2))):      # il en pousse aussi dehors
        d = A3(math.cos(a), math.sin(a), 0)
        L += champi(A3(math.cos(a) * rx(z), math.sin(a) * ry(z), z), unit(d + (0, 0, .5)), h, R, "chapl" if i != 3 else "chap2", .7, 11, (0, h * .25))
    return L


# ------------------------------------------------------------------ Le champion
def champion36():
    reset()
    rig("Manny")
    rayures("cotes", ((.5, .22),), 0)
    x, y, aa = toile_()
    q = np.maximum(np.clip((.045 - np.minimum(np.abs(x - .5), np.abs(x - .30))) / aa + .5, 0, 1), np.clip((.045 - np.minimum(np.abs(y - .5), np.abs(y - .30))) / aa + .5, 0, 1))
    motif("carreaux", q * (.6 + .4 * (np.sin((x + y) * TAU * 32) > 0)))
    mats3(laine=S_((.085, .078, .040), lo=.45, hi=1.9, rough=.88), gilet=S_((.330, .185, .045), lo=.5, hi=1.7, rough=.80), lin=S_((.400, .320, .200), lo=.5, hi=1.6), braies=S_((.120, .078, .050), lo=.45, hi=1.9, rough=.85), bandes=S_((.300, .250, .160), lo=.5, hi=1.6), feutre=S_((.105, .066, .038), lo=.45, hi=1.8, rough=.9), sousc=S_((.055, .036, .024), lo=.5, hi=1.6), laineg=S_((.210, .070, .030), lo=.5, hi=1.7), cuirb=CUIR_((.130, .064, .034)), botte=CUIR_((.110, .062, .038)),
          lueur=GLOW_((1.0, .60, .12)), eclat=GLOW_((1, 1, 1)))
    matieres_()
    brode("gilet", "feuilles", 7.0, (.140, .070, .024), None, .0, .8)
    brode("braies", "cotes", 1.5, (.200, .135, .085), None, .0, .55)
    brode("laine", "carreaux", 7.5, (.150, .118, .050), None, .0, .75)
    brode("laineg", "cotes", 1.1, (.320, .125, .050), None, .0, .6)
    brode("bandes", "cotes", 1.2, (.210, .165, .100), None, .0, .5)
    use_("laine", (.165, .150, .050), (.55, .66), .10, .65)                          # lichen, puis boue
    use_("laine", (.038, .026, .016), (.60, .70), .07, .70, graine=4)
    use_("braies", (.050, .034, .022), (.54, .66), .09, .75, graine=2)
    use_("bandes", (.110, .075, .045), (.50, .64), .13, .80, graine=3)
    use_("botte", (.070, .075, .024), (.54, .64), .16, .75, graine=5)
    use_("feutre", (.040, .026, .018), (.55, .66), .11, .7)
    use_("lin", (.200, .140, .080), (.56, .68), .12, .6)
    bd.PLANS.clear()
    bd.PLANS.update(laine=8.0, gilet=5.5, lin=5.0, braies=6.5, bandes=4.0, cuirb=5.0, laineg=4.5, sousc=8.0)
    o = []
    k = Chair(o, "homme", {"spine": 1.05, "neck": 1.02, "clav": 1.02, "upper": .97, "fore": .97, "thigh": .97, "shin": .98, "hand": 1.04})
    trapeze(k, 3.2, 8.5, 5.0)
    tv = k.vt
    k.T = smin(k.T, tv.full(ell((0, 6.0, 141.5), (14.5, 9.5, 12.5))), 5).astype(np.float32)        # le dos voute
    D = k.T
    Dc = smin(D, tv.full(mir(ell((17.5, 2.5, 138.0), (11.5, 10.5, 10.5)))), 4).astype(np.float32)   # epaules sous la cape
    v, T = tete(k)
    # Gilet, manteau de laine rapiece
    corsage(k, D, lambda a: 149.0 - 5.0 * np.exp(-(a / .30) ** 2), lambda a: 95.0 - 4.0 * np.exp(-((np.abs(a) - .22) / .14) ** 2), "gilet", "cuirb", .8, .5, .3, .3, None, .45, lisse=1.0)
    for i, z in enumerate((112, 106.5, 101)):
        p = tv.onto(D, [(.6, 0, z)], (0, -1, 0), 1.9)[0]
        o += bouton(p, (0, -1, 0), 1.0, "pied", "belly", "cuirb")
    ouv = lambda z: float(np.interp(z, [44, 90, 100, 118, 136, 151], [.62, .50, .42, .52, .66, .80]))
    ch = dechire(30, 36, (.0, 4.5), 3)
    q, G = manteau(D, tv, 150.0, 45, lambda z: -ouv(z), ouv, "laine", "cuirb", "sousc", 1.5, (6, 11), 6, 2.0, lambda u: ch(u) + 7 * np.exp(-((u - .5) / .03) ** 2), seed=6, bord=.8, taille=100)
    o.append(q)
    o += coutures(G, (30, 65), 4, 41, "cuirb", .34, 100, 45) + coutures(G, (47,), 20, 41, "cuirb", .34, 100, 45)
    o += rapiece(G, 26, 34, 34, 41, "gilet", "cuirb", 100, 45, fil="lin", tourne=.12) + rapiece(G, 31, 40, 53, 59, "lin", "cuirb", 100, 45, fil="laineg", tourne=-.10) + rapiece(G, 27, 33, 74, 80, "braies", "cuirb", 100, 45, fil="lin") + rapiece(G, 33, 40, 12, 18, "lin", "cuirb", 100, 45, fil="laineg", tourne=.15)
    L_, CC = revers(G, 6, "laine", "cuirb", 17, 1.0, 1.2, 1.0, .5, "sousc")
    o += L_
    # Manches, coudes rapieces, mitaines tricotees
    for c_, sd in (("l", 5), ("r", 8)):
        manche_(k, "laine", c_, seed=sd, creux=1.0)
        avant_(k, "laine", c_, ((.14, .30, .70, 1.10), (2.2, 1.8, 1.7, 1.5)), (.14, 1.10), sd + 3, "cuirb", (1, 0), ((.24, .10, 45, .8), (.90, .10, 55, .9)), 4, .9, dos=True)
        k.membre(gaine(k.vb, k.A, k.c, k.b, (-.13, .26), ([-.13, .0, .10, .26], [.5, .7, .8, 1.0]), "laineg", "cuirb", 0, 0, ((.12, .10, 60, .3),), 9, 34, .5, .4, (1, 0), dos=True, nv=7, far=12), "lowerarm_l", c_)
        piece_(k, k.vb, k.A, k.c, k.b, PI - .75, PI + .75, .74, 1.02, "gilet" if c_ == "l" else "lin", "cuirb", 2.6, "lowerarm_l", c_, .45, .4, 8, 9, croix="lin" if c_ == "l" else "laineg")
        o.append(main_(k, 1 if c_ == "l" else -1, "chair", TEINT))
    # Cape de feuilles mortes
    am = lambda z: np.interp(z, [70, 122, 131, 140, 152], [1.30, 1.42, 1.85, 2.42, 2.52])
    zb = lambda u: 71 + 13 * np.abs(u * 2 - 1) ** 1.6 + 2.5 * np.sin(u * 17)
    n, m = 26, 48
    u, w = np.linspace(0, 1, m)[None], np.linspace(0, 1, n)[:, None]
    Z = 151.5 + (zb(u) - 151.5) * w
    TH = PI + (u * 2 - 1) * am(Z)
    Gc = drape(tv, Dc, TH, Z, 1.9, 5.0, plis=lambda t, k_: 1.1 * pli(t * 5 + 1) * k_)
    wv = lambda P: .22 * np.clip((116 - P[:, 2]) / 45, 0, 1) ** 1.3
    et = lambda q_: etiquette(q_, lambda P: (np.where(P[:, 2] > 118, H.ID["auto"], H.ID["cape"]), wv(P)))
    o.append(et(coque(Gc, "sousc", "cuirb", (0, -1.2, 115), .6, .6, .2, .14, -.2, 40, 20, False, (1, 1, 1, 1), True, angle=30)))
    f = lambda a, b: bil(Gc, np.clip(a, 0, 1), np.clip(b, 0, 1))
    g = np.random.default_rng(9)
    cache = lambda p: p[1] > 8 and abs(p[0]) < 12 and 99 < p[2] < 143                       # sous la hotte : rien
    for i in range(11):
        N = 15 + (i % 2)
        for j_ in range(N):
            a, b = np.clip((j_ + .5 + g.uniform(-.18, .18)) / N, .01, .99), i / 11 * .97 + g.uniform(-.012, .012)
            c = np.ravel(f(np.array(a), np.array(max(b, 0))))
            if cache(c):
                continue
            d = unit(np.ravel(f(np.array(a), np.array(min(1, b + .06)))) - np.ravel(f(np.array(a), np.array(max(0, b - .02)))))
            du = np.ravel(f(np.array(min(1, a + .02)), np.array(max(b, 0)))) - np.ravel(f(np.array(max(0, a - .02)), np.array(max(b, 0))))
            nm = unit(np.cross(du, d))
            nm = nm if nm @ (c - A3(0, -1.2, c[2])) > 0 else -nm
            d = unit(d + unit(du) * g.uniform(-.38, .38))
            l = g.uniform(8.5, 12.0) * (1 + .15 * b)
            o.append(et(feuille(c + nm * (.7 + .05 * (11 - i)), d, nm, l, l * g.uniform(.30, .42), FEUILLES[int(g.integers(0, 7))] * g.uniform(.7, 1.35), i * 40 + j_)))
    # Col de mousse : le cou reste court et habille
    a = np.linspace(-2.62, 2.62, 26) + PI
    P = np.array([np.ravel(f(np.array(np.clip((q_ - PI) / 2.52 * .5 + .5, 0, 1)), np.array(.02))) for q_ in a])
    P = P + unit((P - (0, -1.2, 0)) * (1, 1, 0)) * .8 + (0, 0, 1.6)
    o.append(tag(mouton(P, 3.6, 1.5, 230, 4200, tuple(MOU * 1.3), tuple(MOUC), 3, "chest"), "chest"))
    for t, h, R in ((.10, 3.2, 2.4), (.16, 2.4, 1.6), (.86, 3.4, 2.6), (.93, 2.2, 1.5), (.80, 2.4, 1.7)):
        p = P[int(t * 25)]
        n_ = unit((p - (0, -1.2, p[2])) * (1, 1, 0) + (0, 0, 14))
        o += tags(champi(p + n_ * 2.6, n_, h, R, "chapl", .7, 11), "chest")
    # Hotte, couverture roulee, bretelles
    R_ = rot(7, 0, 0)
    H_ = pose_(hotte(), (0, 0, 0), np.eye(3))
    for q in H_:
        setV(q, (getV(q) * .92) @ R_.T + (0, 26.0, 102.5))
    o += tags(H_, "chest")
    x = np.linspace(-15, 15, 11)
    q = tube(np.stack([x, 25.5 + 0 * x, 98.0 - .006 * x ** 2], 1), [3.6, 4.4, 4.6, 4.5, 4.7, 4.6, 4.7, 4.5, 4.6, 4.4, 3.6], 12, M["laineg"])
    o.append(tag(tailler(net(q, 30), 3.4, .5), "chest"))
    for s in (1, -1):
        c, t_ = A3(s * 15.2, 25.5, 97), np.linspace(0, TAU * 2.2, 26)
        o.append(tag(net(tube(np.stack([0 * t_ + c[0], c[1] + np.cos(t_) * np.linspace(.4, 3.3, 26), c[2] + np.sin(t_) * np.linspace(.4, 3.3, 26)], 1), .34, 4, M["cuirb"]), 20), "chest"))
        c = A3(s * 9.0, 25.5, 97.6)
        t_ = np.linspace(0, TAU, 21)
        o.append(tag(net(tube(np.stack([c[0] + 0 * t_, c[1] + np.cos(t_) * 4.9, c[2] + np.sin(t_) * 4.9], 1), .8, 6, M["cuirb"]), 24), "chest"))
        pt = lambda a_, z_, off, D_=D: enroule(tv, D_, (0, -1.2, 70), (0, -1.2, 160), np.array([[a_]]), np.array([[(z_ - 70) / 90]]), off, 40, 0)[0, 0]
        Sb = [A3(s * 9.5, 19.5, 143), pt(s * 2.45, 149.5, 4.6, Dc) + (0, 0, 2.2), pt(s * 1.62, 150.0, 4.4, Dc) + (0, 0, 2.6), pt(s * .92, 144, 5.0, Dc), pt(s * .82, 132, 4.4), pt(s * .98, 119, 4.4), pt(s * 1.45, 109, 4.6), A3(s * 11.5, 15.5, 106)]
        o.append(tag(ruban(Sb, 1.9, "cuirb", "lin", (s, 0, 0), "chest", 0, .6, .3, 34, dehors=(0, 2, 128)), "chest"))
        p = pt(s * .82, 131, 5.4)
        o += tags(boucle4(p, unit(A3(s * .7, -1, 0)), (0, 0, 1), 2.3, 1.9, "laitonv", .4), "chest")
    # La loupe pendue au cou
    p = tv.onto(D, [(-9.6, 0, 121.0)], (0, -1, 0), 6.4)[0]
    n_ = unit(A3(-.38, -1, .10))
    F_ = cadre_(n_, (0, 0, 1))
    Lp = [bague_((0, 0, 0), [(4.9, -.8), (6.1, -.8), (6.4, 0), (6.1, .9), (4.9, .9), (4.7, 0), (4.9, -.8)], "laitonv", 30, (0, 0, 1), 22), net(H.blob((0, 0, 0), (5.0, 5.0, 1.5), "lentille", sub=3), 0), net(lathe([(1.1, 6.0), (1.5, 7.2), (1.1, 8.0), (1.4, 11.0), (1.7, 13.6), (.9, 14.8), (.02, 15.0)], 10, M["cuirb"], "manche"), 24)]
    q = getV(Lp[2])
    setV(Lp[2], q[:, [0, 2, 1]] * (1, -1, 1))
    bpy_normales(Lp[2])
    Lp += [reflet_boule((0, 0, -3.6), 5.4, (-.45, .45, .80), "eclat", .3, .012, (-.42, .42), (0, 1, 0), 9, .05)]
    o += tags(pose_(Lp, p, F_), "chest")
    q = p + F_[1] * 6.3
    o.append(tag(net(tube(spline([q, pt(-.70, 134, 5.6), pt(-.80, 143, 6.0, Dc), P[21] + (-1.0, -1.5, 2.2)], 18), .42, 5, M["cuirb"]), 24), "chest"))
    o.append(tag(net(tube(spline([q, pt(-.34, 131, 4.6), pt(-.10, 141, 5.0), pt(.42, 147, 5.0)], 18), .42, 5, M["cuirb"]), 24), "chest"))
    # Ceinture de corde, fioles, carnet, bourse
    for z, off, tl in ((99.0, 3.0, 1.2), (96.6, 3.2, -1.0)):
        a = np.linspace(-PI, PI, 49)
        P_ = enroule(tv, D, (0, -1.2, 70), (0, -1.2, 160), a[:, None], ((z + tl * np.cos(a) - 70) / 90)[:, None], off, 40, .8)[:, 0]
        o += tags([net(x, 0) for x in corde(P_, 1.35, "corde", 26, 110)], "pelvis")
    o += [tag(q_, "skirt", .25) for q_ in corde([pt(.12, 97, 4.4), pt(.14, 90, 5.4), pt(.10, 80, 7.0), pt(.16, 70, 8.2)], 1.3, "corde", n=34) + gland(pt(.16, 70, 8.2), 6, "corde", "pied", 1.7)]
    wv2 = lambda P: .18 * np.clip((97 - P[:, 2]) / 40, 0, 1)
    for i, (a_, l) in enumerate(((-.62, 11), (-.86, 13), (-1.10, 10.5))):               # fioles de spores
        p = pt(a_, 95, 5.6)
        o += [tag(q_, "skirt", wv2) for q_ in [net(tube([p + (0, 0, 2), p + (0, 0, -3)], .28, 4, M["corde"]), 0)] + [bague_(p + (0, 0, -l), [(.02, -.6), (1.9, -.5), (2.3, .6), (2.3, l * .45), (1.1, l * .62), (1.1, l * .76), (.02, l * .76)], "spore_a" if i == 1 else "chapl", 12)] + [bague_(p + (0, 0, -l), [(1.0, l * .72), (1.5, l * .72), (1.4, l * .92), (.02, l * .95)], "osierc", 9), bague_(p + (0, 0, -l), [(2.2, 1.2), (2.65, 1.2), (2.65, 2.0), (2.2, 2.0), (2.2, 1.2)], "laitonv", 12)]]
    p = pt(.98, 91, 7.2)                                                              # le carnet de proces-verbaux, ou ils prennent des notes
    n_ = unit(A3(math.sin(.98), -math.cos(.98), 0))
    e = np.cross((0, 0, 1), n_)
    B2 = [poutre([p + (0, 0, 7), p + (0, 0, -7)], [5.2], [1.7], "papier", tuple(n_), 7, 10, 4, 24)] + [poutre([p + (0, 0, 7.6) + n_ * s * 1.9, p + (0, 0, -7.6) + n_ * s * 1.9], [5.7], [.35], "cuirb", tuple(n_), 7, 10, 4, 24) for s in (1, -1)] + [poutre([p + (0, 0, 7.6) - e * 5.5, p + (0, 0, -7.6) - e * 5.5], [.6], [2.2], "cuirb", tuple(n_), 4, 8, 4, 24)]
    B2 += [poutre([p + n_ * 2.4 + e * 5.8 + (0, 0, .4), p + n_ * 2.5 + (0, 0, .4), p + n_ * 2.4 - e * 5.8 + (0, 0, .4)], [.7], [.3], "laineg", tuple(n_), 4, 7, 6, 24), net(tube(spline([p + (0, 0, 7.4), p + (0, 0, 10) - n_ * 1.0, pt(.98, 99, 4.6)], 7), .5, 5, M["corde"]), 0)]
    B2 += champi(p + n_ * 1.9 + e * 2.6 + (0, 0, 4.0), unit(n_ + (0, 0, .7)), 3.0, 2.2, "chapl", .7, 11) + champi(p + (0, 0, 7.4) - e * 2.6, (0, 0, 1), 2.6, 1.8, "chapl", .7, 11) + [poutre([p + (0, 0, 7.0) + e * 3.2, p + (0, 0, 13) + e * 4.4 + n_ * .6], [.35, .9], [.2], "lin", tuple(n_), 3, 6, 5, 20)]
    o += [tag(q_, "skirt", wv2) for q_ in B2]
    for q_ in poche_(tuple(pt(1.62, 91, 6.0)), 4.6, 3.0, 5.6, "cuirb", "cuirb", "laitonv"):
        o.append(tag(q_, "skirt", wv2))
    # Jambes : braies de velours, bandes, bottes boueuses ou la mousse a pris
    jambe_(k, "braies", creux=.9)
    tibia_(k, "braies", (.50, 1.03), ((.50, .62, .85, 1.03), (1.2, 1.9, 1.8, 1.3)), ((.60, .08, 60, .9), (.95, .07, 60, .6)), 5, .9)
    piece_(k, k.vj, k.L, k.p, k.g, -.80, .72, .84, 1.12, "gilet", "cuirb", 2.2, "calf_l", "l", .45, .4, 9, 9, croix="lin")
    piece_(k, k.vj, k.L, k.p, k.g, -.62, .85, .88, 1.10, "lin", "cuirb", 2.2, "calf_l", "r", .45, .4, 9, 9, croix="laineg")
    couture_m(k, k.vj, k.L, k.g, k.h, [(PI, .02), (PI + .1, .5), (PI, .95)], 1.9, "cuirb", .34, "thigh_l")
    for q in bandage(k.vj, k.L, k.p, k.g, .20, .62, 7, 2.1, "bandes", .9, 5):
        k.membre(q, "calf_l")
    for c_, s in (("l", .30), ("r", -.35)):                                           # liens croises par-dessus les bandes
        for q in (1, -1):
            t_ = np.linspace(0, 1, 30)
            P_ = enroule(k.vj, k.L, k.p, k.g, (s + q * (t_ * TAU * 1.0))[:, None], (.24 + .36 * t_)[:, None], 2.2, 18, .4)[:, 0]
            k.membre(net(tube(P_, .42, 5, M["cuirb"]), 24), "calf_l", c_)
    F = chausse(k, "botte", "sombre", 19, pointe_=1.06)
    semelle(k, F, "sombre", 2.6)
    bout(k, F, "cuirb")
    vj = k.vj
    k.membre(tailler(plaque(vj, F, .2, 1.4, np.maximum(np.maximum(1.0 - vj.Y, vj.Z - 13.5), 2.0 - vj.Z), "cuirb", 900, .4), 3.2, .8), "foot_l")
    for z in (9.0, 14.0):
        T_ = (z + np.linspace(.9, -.9, 4)[:, None] - k.p[2]) / (k.g[2] - k.p[2])
        k.membre(coque(enroule(vj, F, k.p, k.g, np.linspace(-PI, PI, 32, endpoint=False)[None], T_, .8, 18, 1.0, True), "cuirb", "lin", tuple(k.p + (k.g - k.p) * (z / 45)), .5, .25, .12, .12, -.2, 32, 3, True, (0, 0, 0, 0)), "calf_l")
        q = enroule(vj, F, k.p, k.g, np.array([[.95]]), np.array([[(z - k.p[2]) / (k.g[2] - k.p[2])]]), 1.5, 20, 0)[0, 0]
        for x in boucle4(q, unit(A3(.8, -.6, 0)), (0, 0, 1), 1.4, 1.2, "laitonv", .3):
            k.membre(x, "calf_l")
    couture_m(k, vj, F, k.p, k.g, [(PI, .05), (PI, .16), (PI, .27)], 1.0, "lin", .30, "calf_l")
    g = np.random.default_rng(2)
    for i in range(3):
        k.membre(champi(k.e + A3(-1.5 + 2.6 * i, 5.5 + i, 7.2 + i), (.2 * (i - 1), -.3, 1), 2.4 - .4 * i, 1.7 - .25 * i, "chapl", .7, 10)[0], "foot_l", "l")
        for q in champi(k.e + A3(-1.5 + 2.6 * i, 5.5 + i, 7.2 + i), (.2 * (i - 1), -.3, 1), 2.4 - .4 * i, 1.7 - .25 * i, "chapl", .7, 10)[1:]:
            k.membre(q, "foot_l", "l")
    allege(o, ("botte", "sombre", "cuirb", "sousc"), .5)
    allege(o, ("corde", "chair"), .6)
    W_ = baton()
    bilan(o)
    bilan(T)
    fonte(o, T, W_)
    o += pour_arme(W_)
    log("corps")
    return o, T


if __name__ == "__main__":
    principal2(globals())
