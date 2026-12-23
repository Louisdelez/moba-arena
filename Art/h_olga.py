"""Olga, la Mere Ourse : ourse brune de Skarn, chale de laine rouge brode, marmite sur le dos, gants d'os et de fer (voir CHAMPIONS_60.md, numero 72).

Lancer : pool.ps1 -Max 2 'h_olga:croquis72' | 'h_olga:champion72' | 'h_olga:arme72'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from h_hilda import *
import h_hilda as HH
from h_nerys import couronne, disque
from h_theodule import boulons, dans, ferme_, plein
from h_tobrek import patine

brancher(sys.modules[__name__])
armes.coque = bd.coque

BRUN, BRUNC = A3(.105, .050, .026), A3(.430, .240, .120)                        # racines, pointes
FAUVE, GRIS = A3(.420, .265, .155), A3(.420, .370, .320)
ROUGE = A3(.520, .035, .030)
TE = A3(0, -4.2, 171.0)                                                        # origine de la tete


# ------------------------------------------------------------------ Outils
def rayons(v, D, C, N, off=0.0, far=45.0, pas=.35):
    """Dernier point du volume rencontre en venant du dehors le long de N depuis C."""
    C, N = np.broadcast_arrays(np.asarray(C, float), unit(np.asarray(N, float)))
    K = np.arange(far, 0, -pas)
    W = v.at(D, (C[..., None, :] + N[..., None, :] * K[:, None]).reshape(-1, 3)).reshape(*C.shape[:-1], len(K))
    i = np.maximum(np.argmax(W < 0, -1), 1)
    A, B_ = np.take_along_axis(W, (i - 1)[..., None], -1)[..., 0], np.take_along_axis(W, i[..., None], -1)[..., 0]
    r = K[i - 1] - pas * np.clip(A / (A - B_ + 1e-6), 0, 1)
    return r + off


def brun(p, g=None):
    """Couleur du pelage selon l'endroit : dos sombre, ventre et poitrine plus fauves."""
    q = np.sin(np.asarray(p, float) @ A3(.21, .16, .13) + .7) * .5 + .5
    k = sstep(4, -12, p[1]) * sstep(60, 100, p[2]) * .5
    return BRUN * (.75 + .5 * q) * (1 - k) + FAUVE * .45 * k, BRUNC * (.70 + .45 * q) * (1 - k) + FAUVE * 1.15 * k


def pelisse(v, D, a, b, ts, par, L, w=2.0, seed=1, t="auto", th=(-PI, PI), leve=.9, garde=None, far=34.0, n=5, ep=.36, coul=brun, bas=0.0):
    """Poil couche de a vers b (rangs de b vers a, les rangs du haut couvrent ceux du bas). bas : part de pesanteur."""
    g = np.random.default_rng(seed)
    a, b = np.asarray(a, float), np.asarray(b, float)
    d, f, l = repere(a, b)
    Lg = np.linalg.norm(b - a)
    out = []
    for i, t0 in enumerate(sorted(ts, reverse=True)):
        N = par(t0) if callable(par) else par
        A = th[0] + (th[1] - th[0]) * (np.arange(N) + .5 + .5 * (i % 2) - .25 + g.uniform(-.28, .28, N)) / N
        lo = (L(t0) if callable(L) else L) * g.uniform(.78, 1.25, N)
        S = np.array([-.12, .25, .65, 1.0])
        T = t0 + g.uniform(-.25, .25, N)[:, None] * (max(ts) - min(ts) + .01) / max(1, len(ts)) + lo[:, None] * S / Lg
        P = enroule(v, D, a, b, A[:, None] + g.uniform(-.12, .12, N)[:, None] * S, np.clip(T, -.4, 1.6), 0, far, 0)
        C = a + (b - a) * T[..., None]
        E = unit(P - C)
        P = P + E * (np.array([-.4, .75, 1.15, .95]) * leve + np.stack([0 * lo, 0 * lo, 0 * lo, g.uniform(0, 1.0, N)], 1))[..., None]
        P[:, 3, 2] -= bas * lo
        for q in range(N):
            if garde and not garde(P[q, 1]):
                continue
            c0, c1 = coul(P[q, 1])
            k = g.uniform(.72, 1.28)
            out.append(tag(meche4(P[q], w * g.uniform(.8, 1.25), c0 * k, c0 * k + (c1 - c0 * k) * g.uniform(.5, 1.0), n, (.75, 1.05, .92, .55, .02), dehors=E[q, 1], ep=ep, vrille=g.uniform(-.5, .5)), t))
    return out


def broderie():
    """Broderie de Skarn : losanges, croix de points, dents de loup."""
    y, x = xy()[:2]
    pl = lambda d, e=.006: np.clip(.5 - d / e, 0, 1)
    X, Y = np.abs((x * 2) % 1 - .5), np.abs(y - .5)
    lo = X * 2 + Y * 4.2
    A = np.maximum(pl(np.abs(lo - .80) - .085, .03), pl(lo - .30, .03))
    A = np.maximum(A, pl(np.maximum(np.minimum(np.abs(X - .5) - .030, Y - .012), np.maximum(np.abs(X - .5) - .09, Y - .05)), .02))
    z = np.abs((x * 6) % 1 - .5) * 2
    A = np.maximum(A, pl(np.maximum(Y - .33 - .09 * z, .33 - Y), .012))
    A = np.maximum(A, pl(np.abs(Y - .47) - .014, .008))
    return A * (.75 + .25 * (np.sin(x * TAU * 48) * np.sin(y * TAU * 48) > -.35))     # grain des points


# ------------------------------------------------------------------ Matieres
def matieres_olga():
    mats3(rouge=((.430, .026, .024), dict(soie=1, lo=.6, hi=1.45)), rougef=((.170, .014, .018), dict(soie=1)), creme=((.560, .450, .300), dict(soie=1)),
          cuiro=((.150, .070, .034), dict(rough=.5, edge=1.7, scale=.07, ao=6, bump=.1, cavity=.9)), cuirn=((.060, .034, .024), dict(rough=.5, edge=1.7, scale=.07, ao=6, bump=.1, cavity=.9)),
          miel=((1.0, .50, .07), dict(glow=1)), foudre=((1.0, .20, .12), dict(glow=1)), eclat=((1.0, 1.0, 1.0), dict(glow=1)))
    N = dict(genre=None)
    mk("fonte", (.030, .030, .036), .50, .75, lo=.45, hi=2.3, edge=2.4, scale=.05, ao=7, bump=.14, cavity=.95, **N)
    mk("fer", (.170, .178, .205), .36, .92, lo=.45, hi=1.9, edge=2.1, scale=.05, ao=5, bump=.08, cavity=.92, **N)
    patine("fer", .45, (.62, .85), .08)
    mk("os_", (.560, .490, .370), .55, .0, lo=.55, hi=1.4, edge=1.3, scale=.10, ao=5, bump=.12, cavity=.95, **N)
    mk("griffe", (.110, .085, .070), .28, .10, lo=.5, hi=2.4, edge=2.2, scale=.06, ao=4, bump=.06, cavity=.9, **N)
    HH.image_motif("skarn", broderie())
    brode("rouge", "skarn", 9.5, (.640, .500, .310), (1.2, 10.7), .0, .92, .3)
    for n_, c_ in (("fonte", (.09, .09, .11)), ("fer", (.32, .34, .39)), ("os_", (.62, .55, .42)), ("griffe", (.20, .16, .13)), ("miel", (1, .6, .15)), ("foudre", (1, .3, .2))):
        M[n_].diffuse_color = (*c_, 1)


# ------------------------------------------------------------------ Tete
def tete_olga():
    """Tete d'ourse brune, gueule entrouverte sur un croc. Repere local : museau vers -Y."""
    v = Vol((-17, -25, -17), (17, 17, 17), .36)
    w = v.new()
    w.add(ell((0, 2.5, 2.4), (10.0, 10.2, 8.6)))
    w.add(limb([(0, -4, .6), (0, -10, -1.2), (0, -16.0, -2.0)], [6.6, 5.0, 4.0]), 3.0)
    w.add(mir(ell((6.0, -1.6, -2.8), (4.6, 6.2, 5.6))), 2.2)                        # joues lourdes
    w.add(mir(limb([(1.5, -8.6, 3.9), (4.9, -6.9, 4.7), (8.0, -1.4, 4.4)], [1.3, 2.0, 1.2])), 1.2)      # arcades
    w.add(limb([(0, -6, 5.5), (0, -1, 9.2), (0, 5, 9.6)], [2.4, 3.2, 3.2]), 2.5)    # front bombe
    w.add(limb([(0, 2, -8.2), (0, -7, -7.6), (0, -14.4, -7.0)], [4.8, 3.5, 2.7]), .9)      # machoire
    w.sub(mir(ell((4.4, -8.5, 1.9), (2.1, 2.1, 1.35))), .7)
    w.add(ell((0, -18.8, -.2), (2.8, 1.8, 2.0)), .6)                                # truffe
    w.sub(mir(ell((1.35, -20.4, -.5), (.62, .9, .60))), .2)
    w.sub(limb([(0, -20.6, -.2), (0, -20.0, -3.2)], [.22, .30]), .3)
    G = [(-6.6, -5.5, -5.4), (-5.4, -9.0, -5.0), (-4.1, -14.0, -5.0), (0, -18.6, -5.2), (4.1, -14.0, -4.6), (5.4, -9.0, -4.3), (6.8, -5.5, -5.0)]
    w.sub(limb(G, [.40, .50, .55, .60, .90, .85, .45]), .4)                        # gueule, plus ouverte a gauche
    w.sub(ell((0, -12.5, -5.0), (3.5, 5.0, .7)), .4)
    for z in (0, 1, 2):                                                            # babines froncees
        w.sub(limb([(-3.2 + z * .3, -14.4 + 2.4 * z, 1.2 + z * .7), (0, -15.2 + 2.4 * z, 2.3 + z * .7), (3.2 - z * .3, -14.4 + 2.4 * z, 1.2 + z * .7)], [.18, .42, .18]), .5)
    o = v.mesh(w.D, M["crin"], 6500)
    tailler(o, 2.4, .85, 15, 5, lambda P: sstep(3.6, 2.2, np.hypot(np.abs(P[:, 0]) - 4.4, P[:, 2] - 1.9)) * (P[:, 1] < -5))
    P = getV(o)

    def f(p):
        x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
        q = np.sin(p @ A3(.5, .3, .8) + 1) * .5 + .5
        c = melange(np.tile(BRUN * 1.5, (len(p), 1)), BRUNC * .75, sstep(-1, 7, z) * (.35 + .5 * q))
        c = melange(c, FAUVE * 1.05, sstep(-8.0, -12.5, y) * sstep(5.5, 3.5, z))      # museau fauve
        c = melange(c, GRIS, sstep(-13.5, -17, y) * sstep(-1.5, -4.5, z) * .75)      # menton grisonnant
        c = melange(c, A3(.028, .018, .020), sstep(2.8, 1.8, np.hypot(x - 4.4, (z - 1.9) * 1.2)) * (y < -5))
        c = melange(c, A3(.024, .018, .022), sstep(-17.4, -18.2, y) * sstep(-2.6, -1.9, z))      # truffe
        gu = np.min([np.linalg.norm(p - np.asarray(a_) * (1, 1, 1), axis=1) for a_ in spline(np.asarray(G, float), 40)], 0)
        return melange(c, A3(.120, .026, .030), sstep(1.5, .9, gu))
    set_col(o, "peint", np.concatenate([np.clip(f(P), 0, 1), np.zeros((len(P), 1))], 1).astype(np.float32))
    L = [net(o, 20)]
    for s in (1, -1):
        L += oeil_bete((s * 4.25, -8.3, 1.65), (s * .40, -.91, .04), 1.75, "miel", .74, .36, paup=(16, -26, 16, BRUN * .8))
        L.append(meche4([(s * 1.5, -12.2, 2.2), (s * 3.9, -11.2, 3.4), (s * 6.9, -7.6, 4.8), (s * 9.4, -3.4, 4.3)], 1.35, BRUN * .8, BRUNC, 7, (.6, 1.1, .9, .5, .03), dehors=(s * .3, -.6, .8), ep=.8))
        for i, (y, l, r_, x) in enumerate(((-16.4, 3.4, .95, 2.9), (-12.8, 1.0, .55, 3.8))):                            # crocs du haut
            L.append(net(pointe([(s * x, y, -4.0), (s * x * 1.03, y - .1, -4.2 - l * .5), (s * x * .98, y + .4, -4.4 - l)], r_, .03, "os_", 6, 6, None, [1, .85, .03]), 14))
        for y, l, r_, x in ((-15.9, 2.3 if s > 0 else 1.6, .75, 2.0),):              # crocs du bas
            L.append(net(pointe([(s * x, y, -6.2), (s * x * 1.05, y - .1, -5.8 + l * .5), (s * x * 1.05, y + .3, -5.6 + l)], r_, .03, "os_", 6, 6, None, [1, .85, .03]), 14))
        # Oreilles rondes, la droite entaillee
        g_ = lambda u, w_, s=s: (s * (8.6 + (u * 2 - 1) * 5.2 * np.sin(np.clip(w_, .02, 1) * 2.2 + .45)), 2.8 + 2.3 * (1 - (u * 2 - 1) ** 2) * w_ + .8 * w_, 6.6 + 9.6 * w_ * (1 - .32 * (u * 2 - 1) ** 2) - (3.4 * np.exp(-((u - .30) / .09) ** 2) * w_ ** 3 if s < 0 else 0))
        q = coque(grille(g_, 9, 17), "crin", None, (s * 7.2, -30, 8), .9, .4, .1, .1, 0, 14, 7, False, (0, 0, 0, 0), True, angle=26)
        V = getV(q)
        k_ = sstep(4.6, 2.6, np.hypot(V[:, 0] - s * 8.6, V[:, 2] - 11.0)) * (V[:, 1] < 6.0)
        set_col(q, "peint", np.concatenate([melange(np.tile(BRUN * 1.6, (len(V), 1)), A3(.200, .085, .065), k_), 0 * V[:, :1]], 1).astype(np.float32))
        L.append(q)
        for i in range(5):
            x = 5.2 + 1.7 * i
            L.append(meche4([(s * x, 1.4, 6.0), (s * (x + .3), 1.2, 8.0), (s * (x + .3 * (i - 1)), 2.2, 10.2 - .5 * abs(i - 2))], .95, BRUN * 1.3, BRUNC, 5, (.8, 1, .6, .02), dehors=(0, -1, .3)))
        for i in range(8):                                                        # couronne de poils derriere l'oreille
            a = .1 + 2.8 * i / 7
            p = A3(s * (8.6 + math.cos(a) * 5.0), 5.0, 8.6 + math.sin(a) * 7.4)
            e = A3(s * math.cos(a), .45, math.sin(a))
            L.append(meche4([p - e * 1.4, p + e * .4, p + e * g0.uniform(1.0, 2.0)], 1.3, BRUN, BRUNC * .9, 4, (.8, 1, .02), dehors=(0, 1, .2), ep=.4))
    # Anneaux de fer et de cuivre a l'oreille gauche, un brin de laine
    for i, (u, w_, r) in enumerate(((.86, .62, 1.9), (.95, .36, 2.3), (.70, .86, 1.6))):
        c = A3(8.6 + (u * 2 - 1) * 5.2 * math.sin(w_ * 2.2 + .45), 4.0, 6.6 + 9.6 * w_ * (1 - .32 * (u * 2 - 1) ** 2))
        a = np.linspace(0, TAU, 17)
        e = unit(c - A3(8.6, 4.0, 9.4))
        L.append(net(tube(np.stack([c[0] + e[0] * .7 + np.cos(a) * r * abs(e[0]) + 0 * a, c[1] - .2 + np.sin(a) * r, c[2] - .6 + np.cos(a) * r * .9], 1), .55, 6, M["gold" if i != 1 else "fer"]), 24))
    p = A3(14.6, 3.4, 7.0)
    for i in range(9):
        a = i * TAU / 9
        e = A3(math.cos(a) * .5, math.sin(a) * .5, -1)
        L.append(tube([p, p + e * 1.6, p + e * (4.6 + .5 * (i % 3))], [.32, .42, .18], 5, M["rouge"]))
    L.append(net(H.blob(tuple(p + (0, 0, .3)), (1.1, 1.1, 1.0), "rouge", sub=1), 20))
    g = np.random.default_rng(8)
    for i in range(96):                                                           # poil couche vers la nuque
        y, a = -10.0 + 17.0 * (i // 12) / 7 + g.uniform(-1, 1), -1.6 + 3.2 * (i % 12 + .5 * ((i // 12) % 2)) / 11.5
        q = v.onto(w.D, [(math.sin(a) * 9.6 * (.60 + .40 * sstep(-10, -2, y)), y, 0)], (0, 0, 1), 0)[0]
        if q[2] < .9 or (abs(abs(q[0]) - 4.3) < 2.4 and y < -5.5 and q[2] < 5.4):
            continue
        l = g.uniform(5.0, 7.5) * (.65 + .35 * sstep(-9, 0, y))
        c = BRUN * g.uniform(1.0, 1.7)
        lx = g.uniform(-.8, .8)
        L.append(meche4([q - (0, .8, .4), q + (q[0] * .03, l * .35, 1.25), q + (q[0] * .07 + lx * .4, l * .7, 1.2), q + (q[0] * .12 + lx, l, .5)], .95 * g.uniform(.8, 1.2), c, c + (BRUNC * 1.1 - c) * g.uniform(.45, 1), 5, (.6, 1, .85, .45, .02), dehors=(q[0] * .08, -.2, 1), ep=.42))
    r = np.random.default_rng(6)
    cj = lambda p: (BRUN * 1.1, BRUNC * 1.05)
    L += pelisse(v, w.D, (0, 3.0, 12), (0, 5.0, -14), np.linspace(.12, .60, 5), 24, lambda t: 7.0 + 4.0 * t, 1.9, 31, "head", (1.25, TAU - 1.25), 1.1, None, 17, 5, .42, cj, .12)      # nuque et tempes
    for s in (1, -1):                                                              # favoris : trois rangs de la joue vers l'arriere et le bas
        for lay in range(4):
            for i in range(5):
                q = rayons(v, w.D, A3(0, -1.0 + 2.2 * lay, -1.0), A3(s * 1.0, -.10, .50 - .42 * i - .06 * lay), 0, 16)
                n_ = unit(A3(s * 1.0, -.10, .50 - .42 * i - .06 * lay))
                p = A3(0, -1.0 + 2.2 * lay, -1.0) + n_ * q
                d = unit(A3(s * .30, .80, -.55 - .10 * i))
                l = r.uniform(5.0, 7.0) * (.70 + .14 * lay)
                c = BRUN * r.uniform(1.0, 1.6)
                L.append(meche4([p - d * 1.0 - n_ * .3, p + d * l * .35 + n_ * 1.0, p + d * l * .75 + n_ * 1.2, p + d * l + n_ * .7], 1.5 * r.uniform(.8, 1.2), c, c + (BRUNC * 1.15 - c) * r.uniform(.6, 1.0), 6, (.7, 1, .9, .5, .02), dehors=n_, ep=.45))
    for q in L:                                                                    # museau d'ours : court et large
        P = getV(q)
        k_ = sstep(-5, -13, P[:, 1])
        P[:, 1] = np.where(P[:, 1] < -5, -5 + (P[:, 1] + 5) * .74, P[:, 1])
        P[:, 0] *= 1 + .14 * k_
        P[:, 2] += .7 * k_
        setV(q, P)
    return L


g0 = np.random.default_rng(72)


# ------------------------------------------------------------------ Les gants
def gant(cote=1):
    """Gant d'os et de fer, griffes nues. Construit en place sur la main gauche du squelette."""
    L = []
    b, h = A3(*j("lowerarm_l")), A3(*j("hand_l"))
    m1 = [A3(*j(d_ + "_01", 1)) for d_ in ("index", "middle", "ring", "pinky")]
    dos = unit(np.cross(m1[0] - h, m1[3] - h))
    dos = dos if dos @ A3(.6, .5, .3) > 0 else -dos
    ax = unit(h - b)
    lat = np.cross(ax, dos)
    # Canon de fer en trois viroles, ouvert vers le coude
    for t0, t1, r0, r1, m_ in ((.52, .84, 9.6, 11.8, "fer"), (.28, .56, 8.9, 10.1, "cuirn"), (.06, .33, 8.2, 9.3, "fer")):
        L.append(("lowerarm_l", fourreau(h, b, (t0, t1), ([t0, t1], [r0, r1]), m_, "os_" if m_ == "cuirn" else "fonte", 0, 0, 8, 30, 1.0, .8, (1, 1), dos=True, nv=6)))
    # Trois os longs lies sur le dehors, noeuds de laine rouge
    d, f, l = repere(h, b)
    ex = unit(dos - d * (dos @ d))
    cr = np.cross(d, ex)
    for i, an in enumerate((-.62, 0, .62)):
        n_ = ex * math.cos(an) + cr * math.sin(an)
        R = lambda t: float(np.interp(t, [.06, .33, .56, .84], [9.0, 10.3, 11.4, 13.0]))
        P = [h + (b - h) * t + n_ * (R(t) + 1.1) for t in (.02, .10, .30, .55, .80, .90 + .06 * (i == 1))]
        q = tube(spline(P, 14), np.interp(np.linspace(0, 1, 14), [0, .08, .2, .5, .8, .93, 1], [.9, 2.0, 1.25, 1.05, 1.30, 2.1, 1.0]) * (1.15 if i == 1 else 1), 8, M["os_"])
        L.append(("lowerarm_l", tailler(q, 2.2, .6, 14, i)))
        for e_ in (P[0], P[-1]):                                                   # tetes d'os a deux lobes
            for s in (1, -1):
                L.append(("lowerarm_l", net(H.blob(tuple(e_ + cr * s * 1.0), (1.45, 1.45, 1.45), "os_", sub=2), 22)))
    for t_, r_ in ((.24, 10.1), (.66, 12.4)):
        a = np.linspace(-1.05, 1.05, 15)
        for k_ in (-.9, .9):
            P = [h + (b - h) * t_ + d * k_ + (ex * math.cos(x) + cr * math.sin(x)) * (r_ + 1.9 - .5 * math.cos(x * 7)) for x in a]
            L.append(("lowerarm_l", net(tube(P, .72, 6, M["rouge"]), 24)))
    # Dos de la main : plaque de fer, omoplate d'os, clous sur les jointures
    c = (m1[1] + m1[2]) / 2
    q = poutre([h - ax * 2.5 + dos * 3.4, h + (c - h) * .45 + dos * 4.6, c + dos * 4.0], [5.4, 6.4, 6.6], [1.3, 1.6, 1.2], "fer", tuple(dos), 4, 12, 5, 18)
    L.append(("hand_l", tailler(q, 3.0, .5)))
    q = poutre([h + (c - h) * .10 + dos * 5.6, h + (c - h) * .45 + dos * 6.4, c + dos * 5.4 + unit(c - h) * .6], [1.6, 3.2, 4.6], [.8, 1.1, .7], "os_", tuple(dos), 3, 12, 6, 18)
    L.append(("hand_l", tailler(q, 2.2, .7, 14, 4)))
    for i, a_ in enumerate(m1):
        L.append(("hand_l", net(pointe([a_ + dos * 3.0, a_ + dos * 5.0 + ax * .4, a_ + dos * 7.0 + ax * 1.4], 1.75, .08, "os_" if i % 2 else "fer", 6, 7, None, [1, .75, .05], 18), 18)))
    # Anneaux de fer aux doigts et longues griffes nues
    for i, d_ in enumerate(("index", "middle", "ring", "pinky", "thumb")):
        a, e = A3(*j(d_ + "_02", 1)), A3(*j(d_ + "_03", 1))
        u = unit(e - a)
        m = (a + e) / 2
        L.append(("hand_l", net(tube([m - u * 1.2, m - u * .9, m + u * .9, m + u * 1.2], [2.0, 2.35, 2.35, 2.0], 9, M["fer"]), 20)))
        g_ = (11.0, 12.0, 11.4, 9.6, 9.0)[i]
        bas = -dos if d_ != "thumb" else unit(-dos + u * .4)
        L.append(("hand_l", net(pointe([e + u * .2 + dos * .5, e + u * g_ * .35 + dos * 1.4, e + u * g_ * .72 + dos * .6, e + u * g_ + bas * 2.2], 2.05, .05, "griffe", 12, 8, (tuple(lat), .70), [.85, 1.0, .74, .04], 18), 18)))
    return L


def arme72():
    rig("Quinn")
    h = A3(*j("hand_l"))
    d = unit(h - A3(*j("lowerarm_l")))
    x = unit(np.cross(d, (0, 0, 1)))
    R = np.stack([x, np.cross(-d, x), -d], 1)
    L = []
    for _, q in gant():
        setV(q, (getV(q) - h) @ R * 1.8 + (0, 0, 35))
        L.append(q)
    return L


# ------------------------------------------------------------------ La marmite
def marmite():
    """Marmite de fonte. Repere local : ouverture vers +Z, dos du porteur vers -Y."""
    L = []
    q = plein([(6.0, -15.0), (11.5, -13.0), (16.0, -7.5), (17.4, -.5), (16.0, 6.5), (13.6, 10.0), (13.4, 11.4), (15.4, 12.6), (15.6, 14.2), (14.4, 14.8), (12.6, 14.0), (12.2, 10.0), (12.4, 6.0), (.02, 5.6)], 30, "fonte", 18)
    L.append(tailler(q, 5.0, .55, 15, 3))
    for z, r in ((3.4, 17.0), (-4.6, 17.0)):
        L.append(ferme_([(r - 1.0, z - .8), (r + .3, z - .6), (r + .3, z + .6), (r - 1.0, z + .8)], 30, "fer" if z > 0 else "fonte", 24))
    for i in range(3):                                                            # trois pieds
        a = i * TAU / 3 + PI / 2
        e = A3(math.cos(a), math.sin(a), 0)
        L.append(net(pointe([e * 11.5 + (0, 0, -9.0), e * 14.0 + (0, 0, -15.0), e * 15.5 + (0, 0, -20.5)], 2.6, 1.3, "fonte", 7, 7, None, [1, .7, .75], 20), 20))
    for s in (1, -1):                                                              # oreilles et anse rabattue
        a = np.linspace(0, PI, 9)
        L.append(net(tube(np.stack([s * (15.0 + np.sin(a) * 4.2), np.cos(a) * 3.2, 0 * a + 10.5], 1), 1.1, 7, M["fonte"]), 24))
    a = np.linspace(-.05, PI + .05, 25)
    P = np.stack([np.cos(a) * 18.0, 2.0 + np.sin(a) * 17.5, 10.0 - np.sin(a) * 7.5], 1)
    L.append(net(tube(P, .95, 7, M["fer"]), 24))
    L.append(net(tube(P[9:16] + (0, .1, 0), 1.75, 8, M["bois"]), 24))
    for i in range(7):                                                            # clous de reparation, une plaque rivee
        L.append(net(H.blob((math.cos(1.2 + .22 * i) * 17.2, math.sin(1.2 + .22 * i) * 17.2, .2 - 1.1 * (i % 2)), (.8,) * 3, "fer", sub=1), 18)) if i % 3 == 0 else None
    L = [q for q in L if q]
    # Ce qui depasse : une louche, une cuillere de bois, des poireaux, un os
    L.append(poutre([(5.0, 2.0, 4), (7.0, 3.0, 20), (9.0, 4.0, 34)], [1.0, .9, 1.2], [.6], "fer", (0, 1, 0), 4, 8, 6, 20))
    L += [net(tube(spline([(9.0, 4.0, 33.5), (9.6, 4.2, 36.5), (12.0, 4.6, 37.0), (12.4, 4.8, 34.5)], 9), .6, 6, M["fer"]), 24)]
    L.append(poutre([(-1.5, 4.0, 4), (-2.5, 5.0, 20), (-3.6, 6.0, 27), (-4.0, 6.4, 31), (-4.2, 6.6, 34)], [1.1, 1.0, 1.4, 3.4, 1.8], [.8, .8, .8, 1.0, .5], "bois", (0, 1, 0), 3, 9, 10, 20))
    g = np.random.default_rng(5)
    for i in range(3):
        p = A3(-7.5 + 2.4 * i, -2.0 + 1.5 * i, 5)
        d = unit(A3(-.32 + .16 * i, -.05, 1))
        q = tube([p, p + d * 9, p + d * 16], [1.4, 1.35, 1.2], 7, M["crin"])
        set_col(q, "peint", np.tile((.56, .60, .36, 0), (len(q.data.vertices), 1)).astype(np.float32))
        L.append(net(q, 24))
        for x in range(4):
            a = x * TAU / 4 + i
            e = A3(math.cos(a), math.sin(a), 0)
            l = g.uniform(9, 14)
            L.append(meche4([p + d * 14, p + d * (15 + l * .4) + e * 1.6, p + d * (15 + l * .75) + e * 3.6, p + d * (15 + l * .8) + e * 6.4], 1.5, (.090, .190, .050), (.250, .400, .110), 6, (.7, 1, .9, .5, .03), dehors=tuple(-e + d), ep=.2))
    return L


# ------------------------------------------------------------------ Champion
def champion72():
    reset()
    rig("Quinn")
    matieres_olga()
    bd.PLANS.clear()
    bd.PLANS.update(rouge=7.0, rougef=6.0, cuiro=6.5, cuirn=5.0, fer=5.5, fonte=6.0)
    o = []
    k = Chair(o, "femme", {"pelvis": 1.52, "spine": 1.62, "chest": 1.46, "neck": 1.75, "clav": 1.55, "upper": 1.95, "fore": 1.95, "mi": 1.85, "hand": 1.55, "thigh": 1.58, "shin": 1.80, "foot": 1.62, "toes": 1.60}, poing=False)
    tv = Vol((-46, -38, 76), (46, 34, 168), .6)
    D = niveau(k.P, k.F, tv.lo, tv.n, tv.h, 12)
    d = unit(k.b - k.a)
    D = smax(D, -tv.full(mir(limb([k.a + d * 10.0, k.b, k.c], [13, 13, 13], 3))), 1.0).astype(np.float32)
    D = smin(D, tv.full(ell((0, -2.5, 111), (23.5, 17.0, 20))), 7).astype(np.float32)      # ventre
    D = smin(D, tv.full(ell((0, -5.0, 132), (22.5, 17.5, 13))), 6).astype(np.float32)      # poitrine
    D = smin(D, tv.full(ell((0, 7.5, 147), (22.0, 12.5, 12.5))), 6).astype(np.float32)     # bosse des epaules
    w = tv.new()
    w.D = D.copy()
    w.add(limb([(0, 5.0, 146), (0, 4.5, 156), (0, 3.5, 165)], [15.0, 12.5, 10.0]), 4)
    D = w.D
    k.vt, k.T = tv, D
    T = [tag(place(q, tuple(TE), (4, 0, 0), 1.06), "head") for q in tete_olga()]
    log("tete")
    # Peau : base sombre sous le poil
    base = lambda q, f=.9: pelage(q, lambda p: np.array([brun(x)[0] * f for x in p + E0]))
    q = tv.mesh(np.where(B(tv, tv.Z) > 92, D, 9).astype(np.float32), M["crin"], 6000)
    o.append(tag(net(base(tailler(q, 5.0, .60, 14, 2)), 22), "auto"))
    q = k.peau(BRAS + AVANT, None, "crin", nom="bras")
    apply_mod(q, "DECIMATE", ratio=.30)
    o.append(tag(net(base(tailler(q, 4.0, .50, 14, 3)), 22), "auto"))
    q = k.peau(CUISSE + TIBIA, lambda p: p[:, 2] < 90, "crin", nom="jambes")
    apply_mod(q, "DECIMATE", ratio=.30)
    o.append(tag(net(base(tailler(q, 4.5, .70, 14, 4)), 22), "auto"))
    q = k.peau(PIED + TIBIA, lambda p: p[:, 2] < 14, "crin", nom="pieds")
    apply_mod(q, "DECIMATE", ratio=.45)
    o.append(tag(net(base(tailler(q, 3.4, .85, 14, 6), 1.2), 20), "auto"))
    for c_, t in ((1, "hand_l"), (-1, "hand_r")):
        q = k.peau(MAIN, lambda p, c_=c_: p[:, 0] * c_ > 0, "cuirn", nom="main")
        apply_mod(q, "DECIMATE", ratio=.45)
        o.append(tag(tailler(q, 2.6, .7, 16, 5), t))
    for x, r_ in ((-4.4, 1.5), (-1.6, 1.7), (1.4, 1.7), (4.2, 1.5)):                 # griffes des pieds
        p = A3(k.e[0] + x * 1.15, k.e[1] - 7.5 + abs(x) * .35, 3.6)
        k.membre(net(pointe([p, p + (x * .10, -4.0, .4), p + (x * .16, -7.6, -2.9)], r_, .06, "griffe", 9, 7, None, [.9, 1, .05], 16), 16), "foot_l")
    # Pelage
    U = lambda a, b, n: np.linspace(a, b, n)
    P = pelisse(k.vb, k.A, k.a, k.b, U(.30, .98, 6), 15, 8.5, 2.1, 3, "auto", far=26)
    for q in P:
        k.membre(q, "auto", "r")
    P = pelisse(k.vj, k.L, k.h, k.g, U(.22, .95, 7), 18, 9.5, 2.4, 5, "auto", far=26, garde=lambda p: p[2] < 84, n=4)
    P += pelisse(k.vj, k.L, k.g, k.p, (.02, .14, .82, .92), 17, 9.0, 2.2, 7, "auto", far=24, n=4)
    for q in P:
        k.membre(q, "auto")
    P = pelisse(k.vj, k.L, k.p + (0, 0, 6), k.e + (0, 4, 2), U(.0, .75, 4), 9, 6.0, 2.0, 9, "foot_l", th=(-1.6, 1.6), far=20, n=4)
    P += pelisse(k.vj, k.L, k.p + (0, 0, 9), k.p + (0, 1, -7), (.05, .40), 9, 5.5, 2.0, 10, "foot_l", th=(1.7, TAU - 1.7), far=20, n=4)
    for q in P:
        k.membre(q, "foot_l")
    o += pelisse(tv, D, (0, -1, 160), (0, -1, 88), U(.50, .82, 5), 30, 8.5, 2.4, 11, "auto", far=42, n=4)
    o += [tag(q, "neck") for q in pelisse(tv, D, (0, 3.5, 168), (0, 3.5, 144), (.18, .42, .66), 24, 9.5, 2.2, 13, "neck", far=30, leve=1.2)]
    o += [tag(q, "neck") for q in fourrure([(-9.0, 13, 159), (-15.0, 5, 156), (-15.5, -5, 152.0), (-9.0, -14.0, 148.0), (0, -17.0, 146.5), (9.0, -14.0, 148.0), (15.5, -5, 152.0), (15.0, 5, 156), (9.0, 13, 159)], lambda p: A3(p[0], p[1] - 1.0, 0), 9.5, 4, 30, 2.2, tuple(BRUN * .9), tuple(BRUNC), seed=4, base=3.4)]
    log("pelage")
    # Chale : un grand carre plie, enroule de la droite vers la droite, rabattu sur l'epaule gauche
    vs = Vol((-50, -36, 92), (50, 34, 162), .7)
    S = np.minimum(niveau(k.P, k.F, vs.lo, vs.n, vs.h, 14), 14)
    S = smin(S, vs.full(ell((0, -5.0, 128), (23.5, 18.0, 20))), 6)
    S = smin(S, vs.full(ell((0, 7.5, 147), (23.0, 13.0, 13))), 6)
    S = smin(S, vs.full(limb([(0, 4.0, 146), (0, 1.0, 156)], [15.5, 14.0])), 5).astype(np.float32)
    n, m = 26, 132
    uu, vv = np.meshgrid(np.linspace(0, 1, m), np.linspace(0, 1, n))
    a0, a1 = .40, TAU + .56
    A = a0 + (a1 - a0) * uu
    ang = [-.7, -.25, .4, 1.1, 1.6, 2.1, 2.7, 3.3, 3.9, 4.4, 4.9, 5.4, 5.9, 6.3, 6.9]
    bas = [-18, -26, -34, -26, -8, -30, -58, -62, -48, -10, 6, -16, -44, -57, -38]
    haut = [48, 47, 46, 50, 54, 54, 54, 54, 54, 54, 54, 50, 46, 46, 47]
    dcz = dechire(30, 12, (.0, 3.0), 0)
    E1 = np.radians(np.interp(A, ang, bas) - dcz(uu))
    E = np.radians(np.interp(A, ang, haut)) * (1 - vv) + E1 * vv
    N_ = np.stack([np.sin(A) * np.cos(E), -np.cos(A) * np.cos(E), np.sin(E)], 2)
    C_ = A3(0, .5, 134)
    r = rayons(vs, S, C_, N_, 0, 62)
    r = flou(flou(r, 1.6, 0), 2.2, 1)
    pl_ = pli(A * 8 + 1.1 * np.sin(A * 2) + 1.6 * vv * np.sin(A))
    ch_ = np.maximum.accumulate(np.where(np.abs(np.sin(A / 2)) < .72, r * np.cos(E), 0), 0)      # devant, l'etoffe tombe droit depuis la poitrine
    r = np.maximum(r, np.minimum(ch_ / np.maximum(np.cos(E), .30), r + 5.0) * (E < 0))
    G = C_ + N_ * (r + 2.0 + 1.9 * uu + (.35 + 2.3 * vv ** 1.1) * pl_ + 1.0 * vv ** 2)[..., None]
    o.append(tag(coque(G, "rouge", "creme", (0, 0, 130), .9, 1.0, .35, .16, -.3, 96, 18, False, (1, 1, 1, 1), True, doublure="rougef", angle=28), "poncho"))
    g = np.random.default_rng(3)
    for i in range(92):                                                            # franges
        u = (i + .5) / 92 * (m - 1)
        i0 = int(u)
        p = G[-1, i0] * (1 - u % 1) + G[-1, min(i0 + 1, m - 1)] * (u % 1)
        e = unit((p - C_) * (1, 1, 0))
        l = g.uniform(5.0, 7.5)
        X = [p - e * .4 + (0, 0, .8), p + e * .5 + (0, 0, -l * .4), p + e * .3 + (g.uniform(-.8, .8), g.uniform(-.8, .8), -l)]
        o.append(tag(tube(X, [.42, .62, .30], 5, M["creme" if i % 4 == 0 else "rouge"]), "poncho"))
    # Fibule : un anneau de fer et une dent d'ours, sur le sein gauche
    i1 = int(.985 * (m - 1))
    p, nn = G[8, i1], N_[8, i1]
    e_ = cadre_like(nn)
    for q in dans([couronne(4.2, 5.8, 1.3, "fer", 22, .3), *boulons(6, 5.0, 1.4, .6, "gold", .3), net(pointe([(-7.4, -2.0, 1.6), (0, .2, 2.6), (7.0, 1.6, 1.4)], .95, .10, "os_", 10, 7, None, [1.3, .9, .10], 18), 18)], p + nn * 1.6, nn, e_):
        o.append(tag(q, "chest"))
    for i in range(3):
        o.append(tag(net(H.blob(tuple(p + nn * 2.0 + A3(-1.8 + 1.8 * i, -.4, -7.4 - (i == 1) * 1.2)), (.95, .95, 1.2), ("os_", "foudre", "os_")[i], sub=1), 18), "chest"))
        o.append(tag(tube([p + nn * 1.4 + A3(-1.4 + 1.4 * i, 0, -4.6), p + nn * 1.9 + A3(-1.8 + 1.8 * i, -.4, -6.4)], .22, 4, M["cuirn"]), "chest"))
    log("chale")
    # Ceinture large, plaques de fer, bourse, petit ours de bois, louche d'os
    a = np.linspace(-PI, PI, 60, endpoint=False)[None]
    zc = lambda a_: 98.5 - 2.5 * np.cos(a_)
    G2 = enroule(tv, D, (0, -1, 80), (0, -1, 120), a, (zc(a) + np.linspace(4.8, -4.8, 6)[:, None] - 80) / 40, 1.4, 40, 1.2, True)
    o.append(tag(coque(G2, "cuiro", "cuirn", (0, -1, 97), 1.2, .9, .3, .16, -.5, 60, 5, True, (1, 1, 0, 0), angle=22), "pelvis"))
    pt = lambda b_, off, dz=0: enroule(tv, D, (0, -1, 80), (0, -1, 120), np.array([[b_]]), np.array([[(zc(b_) + dz - 80) / 40]]), off, 40, 0)[0, 0]
    for b_ in (-1.45, -.95, .95, 1.45, 2.1, -2.1):
        p, e = pt(b_, 2.6), A3(math.sin(b_), -math.cos(b_), 0)
        o.append(tag(tailler(poutre([p + (0, 0, 4.4), p + (0, 0, 3.4), p - (0, 0, 3.4), p - (0, 0, 4.4)], [2.4, 3.0, 3.0, 2.4], [.8, 1.1, 1.1, .8], "fer", tuple(e), 5, 12, 5, 20), 2.4, .4), "pelvis"))
        o.append(tag(net(H.blob(tuple(p + e * 1.2), (1.0,) * 3, "gold", sub=1), 18), "pelvis"))
    p = pt(0, 2.8)
    q = [disque(6.4, 1.2, "fer", 26, .5), couronne(4.9, 6.2, 1.9, "fonte", 26, .3)]
    q += [net(H.blob((x, y, 1.9), (r_, r_ * .95, .9), "gold", sub=2), 22) for x, y, r_ in ((0, -1.0, 2.3), (-2.9, 1.2, .95), (-1.05, 2.5, 1.05), (1.05, 2.5, 1.05), (2.9, 1.2, .95))]      # patte d'ours
    o += [tag(x, "pelvis") for x in dans(q, p, (0, -1, .05))]
    p, e = pt(.62, 3.8, -5.5), A3(math.sin(.62), -math.cos(.62), 0)
    o += [tag(x, "skirt", .05) for x in dans([tailler(poutre([(0, 4.2, 0), (0, 2.5, 0), (0, -4.0, 0), (0, -6.0, 0)], [3.2, 4.4, 5.0, 3.0], [1.8, 2.6, 3.0, 1.6], "cuiro", (0, 0, 1), 3, 14, 7, 22), 3.0, .6), poutre([(0, 4.6, .8), (0, .6, 1.4)], [4.6, 3.6], [2.5, 2.2], "cuirn", (0, 0, 1), 3, 12, 4, 20), net(H.blob((0, -.2, 4.4), (1.1, 1.1, .8), "os_", sub=2), 20)], p, e)]
    # petit ours de bois, au bout d'un lien rouge : jouet d'enfant
    p, e = pt(-.62, 3.4, -11.5), A3(math.sin(-.62), -math.cos(.62), 0)
    o.append(tag(tube([pt(-.62, 3.0, -3.0), p + (0, 0, 3.6)], .40, 5, M["rouge"]), "skirt", .05))
    q = [net(H.blob((0, 0, 0), (2.6, 3.0, 2.0), "bois", sub=2), 22), net(H.blob((0, 3.7, .3), (2.0, 1.8, 1.7), "bois", sub=2), 22), net(H.blob((0, 3.3, 1.9), (.95, .8, .8), "bois", sub=1), 22)]
    q += [net(H.blob((s * 1.5, 5.1, .1), (.75, .75, .6), "bois", sub=1), 22) for s in (1, -1)] + [net(H.blob((s * 2.0, y, .6), (.95, 1.3, .95), "bois", sub=1), 22) for s in (1, -1) for y in (1.0, -2.6)]
    o += [tag(x, "skirt", .06) for x in dans(q, p, e)]
    # Pagne de cuir : devant long a deux pointes, derriere, pans de cote plus courts, franges
    ch = dechire(16, 7, (.3, 3.5), 1)
    ond = lambda P: .28 * np.clip((96 - P[:, 2]) / 50, 0, 1) ** 1.4
    f = lambda u, w_: ((u * 2 - 1) * (10.5 + 3.0 * w_), -20.5 - 6.0 * w_ ** 1.1 + .034 * ((u * 2 - 1) * 14) ** 2 + .9 * pli(u * 8 + 1) * w_, 95.0 - (45 - 10 * np.abs(np.abs(u * 2 - 1) - .45) ** 1.2 * 1.6 - ch(u)) * w_)
    o.append(pan(f, "cuiro", "cuirn", 22, 24, .9, 1.2, (0, 30, 70), "skirt", ond, (0, 1, 1, 1), "cuirn", (1.0, .4), 20, 16))
    for i in range(3):                                                             # chevrons de laine cousus
        P = [A3(*[float(x) for x in f(np.array(u), np.array(.30 + .17 * i + .10 * (1 - abs(u * 2 - 1))))]) + (0, -1.3, 0) for u in np.linspace(.14, .86, 13)]
        o.append(tag(ruban(P, 1.7 - .3 * i, "rouge" if i != 1 else "creme", None, (0, 0, 1), "skirt", .2, .4, .3, 26, None, 0, 4, (0, 20, 70)), "skirt", ond))
    f2 = lambda u, w_: ((u * 2 - 1) * (15.0 + 4.0 * w_), 16.5 + 6.0 * w_ - .022 * ((u * 2 - 1) * 16) ** 2 + 1.1 * pli(u * 9) * w_, 97.0 - (44 + 5 * np.cos(u * 14)) * w_)
    o.append(pan(f2, "cuiro", "cuirn", 20, 24, .9, 1.2, (0, -30, 70), "skirt", ond, (0, 1, 1, 1), "cuirn", (1.0, .4), 18, 14))
    for x, z, r_ in ((0, .60, 5.0), (-6.4, .45, 2.0), (-2.3, .36, 2.3), (2.3, .36, 2.3), (6.4, .45, 2.0)):      # patte d'ours de laine cousue derriere
        p = A3(*[float(q) for q in f2(np.array(.5 + x / 34), np.array(z))])
        q = disque(r_, .5, "rouge", 14, .25)
        setV(q, getV(q) * ((1.15, .85, 1) if r_ > 4 else (.85, 1.15, 1)))
        o += [tag(net(q_, 22), "skirt", ond) for q_ in dans([q], p + (0, 1.0, 0), (0, 1, .12))]
    for s in (1, -1):
        def jc(u, w_, s=s):
            a_ = s * (.88 + 1.35 * u)
            r_ = 22.5 + 5.0 * w_ + 1.0 * pli(u * 9 + s) * w_
            return np.sin(a_) * r_, -1.0 - np.cos(a_) * r_ * .92, 96.0 - (27 + 4 * np.sin(u * 11 + s)) * w_
        o.append(pan(jc, "cuiro", "cuirn", 14, 20, .9, 1.0, (0, -1, 80), "skirt", ond, (0, 1, 1, 1), None, (1.0, .4), 16, 9))
        o += toison(jc, 1, 15, 8.0, 2.1, BRUN * .7, FAUVE * .9, "skirt", ond, 8 + s, (0, -1, 80), .80, 1.04, leve=.8, n=5)
    # Jambe gauche bandee de laine rouge, jambe droite : jambiere de cuir et anneau de fer
    for q in bandage(k.vj, k.L, k.p, k.g, .22, .74, 6, 2.6, "rouge", 1.5, 4, ep=.6):
        k.membre(q, "calf_l", "l")
    for q in bandage(k.vj, k.L, k.p, k.g, .30, .70, 3, 1.5, "cuirn", 2.3, 9, ep=.5):
        k.membre(q, "calf_l", "l")
    G3 = enroule(k.vj, k.L, k.p, k.g, np.linspace(-PI, PI, 32, endpoint=False)[None], np.linspace(.70, .22, 9)[:, None], 1.5, 24, 1.2, True)
    k.membre(coque(G3, "cuirn", "fer", tuple((k.p + k.g) / 2), .9, .9, .25, .16, -.3, 32, 8, True, (1, 1, 0, 0), True, angle=22), "calf_l", "r")
    for z in (.34, .58):
        k.membre(fourreau(k.p, k.g, (z - .025, z + .025), ([0, 1], [np.interp(z, [.2, .8], [9.6, 12.4])] * 2), "fer", None, 0, 0, 4, 28, .7, .4, (0, 0), nv=3), "calf_l", "r")
    # Gants
    for t, q in gant():
        k.membre(q, t)
    q0 = pelisse(k.vb, k.A, k.c, k.b, [.98], 17, 6.5, 2.3, 21, "lowerarm_l", far=22, leve=3.4)      # bourrelet de poil au coude
    for q in q0:
        k.membre(q, "lowerarm_l")
    # La marmite et ses bretelles
    R_ = (-16, 0, 6)
    for q in marmite():
        o.append(tag(place(q, (1.0, 37.0, 122), R_, 1.10), "chest"))
    def sur(a_, v_, off=1.9):                                                      # point du chale
        x, y = (a_ - a0) / (a1 - a0) * (m - 1), v_ * (n - 1)
        i, q = min(int(x), m - 2), min(int(y), n - 2)
        x, y = x - i, y - q
        P = (G[q, i] * (1 - x) + G[q, i + 1] * x) * (1 - y) + (G[q + 1, i] * (1 - x) + G[q + 1, i + 1] * x) * y
        return P + unit(P - C_) * off
    X = [A3(-9, 27, 136)] + [sur(*e_) for e_ in ((3.75, .30), (4.25, .26), (4.75, .27), (5.25, .33), (5.7, .43), (6.1, .55), (6.5, .68), (6.8, .80, 2.4), (.86, .92, 2.6), (1.10, 1.0, 2.8))]      # baudrier de la marmite
    X += [A3(26.5, -6.0, 106.0), A3(27.0, 4.0, 103.0), A3(19.0, 18.0, 104.0)]
    G4 = spline(np.asarray(X), 60)
    o.append(tag(ruban(X, 3.4, "cuirn", "cuiro", (0, 0, 1), "chest", 0, 1.0, .6, 56, None, 0, 5, tuple(C_)), "chest"))
    t_ = unit(G4[31] - G4[27])
    nn = unit(G4[29] - C_)
    o += [tag(q, "chest") for q in boucle4(G4[29] + nn * 1.0, nn, t_, 3.6, 3.0, "fer", .75)]
    for i in (18, 22, 35, 38):
        nn = unit(G4[i] - C_)
        o.append(tag(net(H.blob(tuple(G4[i] + nn * 1.3), (1.15,) * 3, "gold", sub=1), 18), "chest"))
    log("corps")
    return o, T


def cadre_like(n):
    """Vecteur haut perpendiculaire a n."""
    u = A3(0, 0, 1) - n * n[2]
    return tuple(unit(u))


if __name__ == "__main__":
    point_entree(globals(), 72, arme72, matieres_olga)
