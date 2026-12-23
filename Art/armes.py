"""Les armes des six champions, deuxieme version : lames baties en zones nettes (tranchant poli, corps sombre, filets d'or, coeur qui luit).

Voir une arme seule : blender -b --factory-startup -P Art/armes.py -- arme0 .. arme5
Repere : Z = manche (lame vers +Z), Y = largeur de la lame, X = epaisseur ; la main est a l'origine.
"""
import math
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import heros4 as H4
from heros4 import *

brancher(sys.modules[__name__])


# ------------------------------------------------------------------ Outils
def courbe(K, t):
    """Courbe douce sans depassement qui passe par K = [(t, valeur)]."""
    if np.isscalar(K):
        return np.full_like(t, float(K))
    x, y = np.array(K, float).T
    h, d = np.diff(x), np.diff(y) / np.diff(x)
    m = np.zeros(len(x))
    for i in range(1, len(x) - 1):
        m[i] = 0 if d[i - 1] * d[i] <= 0 else 3 * (h[i - 1] + h[i]) / ((2 * h[i] + h[i - 1]) / d[i - 1] + (h[i] + 2 * h[i - 1]) / d[i])
    m[0], m[-1] = d[0], d[-1]
    k = np.clip(np.searchsorted(x, t, side="right") - 1, 0, len(x) - 2)
    s = (np.clip(t, x[0], x[-1]) - x[k]) / h[k]
    return y[k] * (1 + 2 * s) * (1 - s) ** 2 + h[k] * m[k] * s * (1 - s) ** 2 + y[k + 1] * s * s * (3 - 2 * s) + h[k] * m[k + 1] * s * s * (s - 1)


def tranche(C, wa, wb, ep, coupe, n=56, nrm=(1, 0, 0), angle=24):
    """Lame ou plat forge le long de C. wa, wb : largeurs devant et derriere ; ep : demi-epaisseur ;
    coupe : [(position -1..1, epaisseur 0..1, matiere jusqu'au point suivant)]. Chaque zone est une piece a bord franc."""
    C, nr = np.asarray(C, float), unit(nrm)
    P = spline(C, n) if len(C) > 2 else np.linspace(C[0], C[1], n)
    t = np.linspace(0, 1, n)
    T = unit(np.gradient(P, axis=0))
    N = unit(np.cross(T, nr))
    A_, B_, E = courbe(wa, t), courbe(wb, t), courbe(ep, t)
    U = [courbe(q[0], t) for q in coupe]
    Hh = [courbe(q[1], t) for q in coupe]
    out = []

    def rang(i, s):
        w = np.where(U[i] > 0, A_, B_) * U[i]
        return P + N * w[:, None] + nr * (s * E * Hh[i])[:, None]
    for i in range(len(coupe) - 1):
        V, F = [], []
        for s in (1, -1):
            a, b = rang(i, s), rang(i + 1, s)
            o0 = len(V)
            V += [*a, *b]
            for q in range(n - 1):
                f = (o0 + q, o0 + n + q, o0 + n + q + 1, o0 + q + 1)
                F.append(f if s > 0 else f[::-1])
        o = mesh("zone", V, F, M[coupe[i][2]])
        out.append(net(o, angle))
    for i, sens in ((0, 1), (len(coupe) - 1, -1)):                              # dos epais
        if np.max(Hh[i]) > .02:
            a, b = rang(i, 1), rang(i, -1)
            F = [(q, q + 1, n + q + 1, n + q) for q in range(n - 1)]
            out.append(net(mesh("dos", [*a, *b], F if sens > 0 else [f[::-1] for f in F], M[coupe[0 if i == 0 else -2][2]]), angle))
    for q in (0, n - 1):                                                        # bouts fermes
        if A_[q] + B_[q] > .3:
            V = [rang(i, 1)[q] for i in range(len(coupe))] + [rang(i, -1)[q] for i in range(len(coupe))][::-1]
            out.append(net(mesh("bout", V, [tuple(range(len(V)))[::1 if q == 0 else -1]], M[coupe[(len(coupe) - 1) // 2][2]]), 0))
    return out


def miroir(L, axe=0):
    """Copie symetrique."""
    out = []
    for o in L:
        q = o.copy()
        q.data = o.data.copy()
        bpy.context.collection.objects.link(q)
        P = getV(q)
        P[:, axe] *= -1
        setV(q, P)
        q.data.flip_normals()
        out.append(q)
    return out


def filet_(P, r, mat, xs=(1, -1), n=None, bouts=True, seg=5):
    """Filet incruste, pose des deux cotes : P = [(x, y, z)]."""
    P = np.asarray(P, float)
    if n:
        P = spline(P, n)
    R = np.full(len(P), r)
    if bouts:
        R[0] = R[-1] = .03
    return [net(tube(P * (s, 1, 1), R, seg, M[mat]), 30) for s in xs]


def bagues(L, Z, mat, e=(1, 0, 0), seg=12):
    """Anneaux tournes : Z = [(z, demi-hauteur, rayon)] avec une gorge au milieu."""
    for z, h, r in Z:
        L.append(net(lathe([(r * .82, z - h), (r, z - h * .72), (r, z - h * .30), (r * .88, z - h * .12), (r * .88, z + h * .12), (r, z + h * .30), (r, z + h * .72), (r * .82, z + h)], seg, M[mat], "bague"), 22))


def poignee(L, z0, z1, r, mat, fil=None, pas=1.55, w=.95, croise=False):
    """Manche gaine : bande large enroulee en biais, joints nets, fil d'or dans le creux."""
    L.append(net(lathe([(r * .9, z0), (r, z0 + 1), (r * 1.06, (z0 + z1) / 2), (r, z1 - 1), (r * .9, z1)], 10, M["sombre"], "ame"), 30))
    for s in ((1, -1) if croise else (1,)):
        q = np.linspace(z0 + .4, z1 - .4, int((z1 - z0) * 5.2))
        a = s * q * TAU / (pas * 2.4)
        P = np.stack([np.cos(a) * r * 1.03, np.sin(a) * r * 1.03, q], 1)
        o = tube(P, w, 6, M[mat])
        V = getV(o)                                                             # bande plate, pas un cordon rond
        d = np.hypot(V[:, 0], V[:, 1])
        k = np.clip(d, r * .9, r * 1.24 + .10 * (s < 0)) / np.maximum(d, .01)
        V[:, 0] *= k
        V[:, 1] *= k
        setV(o, V)
        L.append(net(o, 28))
        if fil:
            a2 = a + s * PI
            L.append(net(tube(np.stack([np.cos(a2) * r * 1.16, np.sin(a2) * r * 1.16, q], 1), .20, 4, M[fil]), 28))


def ruban_(L, p, l, w, mat, trim=None, seed=0, d=(0, .9, -.6)):
    """Pan de tissu qui flotte."""
    d = unit(d)
    G = np.array([[(x * w * (1 - .25 * k / 14) + 1.1 * math.sin(k * .55 + seed), 0, 0) + A3(*p) + d * (k * l / 14) + A3(0, .9 * math.sin(k * .6 + seed), .7 * math.sin(k * .8 + seed * 2)) for x in (-1, -.35, .35, 1)] for k in range(15)])
    L.append(coque(G, mat, trim, (0, -40, 0), .35, .35, .12, .10, 0, 4, 14, False, (0, 1, 1, 1) if trim else (0, 0, 0, 0), True))


def acier_(nom, c, metal=1.0, rough=.25, **kw):
    mk(nom, c, rough, metal, **{**dict(lo=.62, hi=1.5, edge=1.9, scale=.03, ao=5, bump=.03, cavity=.80, genre=None), **kw})


def braise_(nom, c, emis=1):
    mk(nom, c, .3, 0.0, emis=emis, edge=.5, cavity=.10, ao=3, cool=0, lo=.85, hi=1.35, genre=None)


def matieres():
    """Metaux et lumieres communs a toutes les armes : trois valeurs bien separees."""
    acier_("tranchant", (.420, .455, .540), rough=.20, lo=.78, hi=1.30)
    acier_("corps", (.050, .060, .092), rough=.32)
    acier_("creux", (.018, .020, .034), rough=.45)
    acier_("or_a", (.560, .310, .080), rough=.26)
    acier_("argent_a", (.480, .520, .620), rough=.24)
    acier_("cuivre_a", (.460, .165, .070), rough=.28)
    braise_("soleil", (1.0, .17, .012))
    braise_("soleil2", (1.0, .62, .16))


# ------------------------------------------------------------------ 0 : Kaldor
def soleil_couchant():
    """Grande epee de Hautegarde, forgee autour d'une coulee de soleil couchant. Finie, polie, gravee."""
    matieres()
    L = []
    z0, z1 = 17.0, 160.0
    W = [(0, 9.0), (.08, 8.2), (.22, 7.9), (.45, 8.8), (.66, 11.2), (.78, 11.9), (.87, 9.6), (.95, 4.6), (1, 0)]                       # large : vue de haut, une lame fine disparait
    co = [(0, 1.0), (.55, 1.0), (.80, .55), (.90, 0), (1, 0)]
    k = lambda q: [(t, q * v) for t, v in co]
    coupe = [(-1, 0, "tranchant"), (-.66, .84, "or_a"), (-.615, .98, "corps"), (k(-.36), 1.0, "or_a"), (k(-.29), 1.18, "or_a"), (k(-.235), .50, "soleil"), (0, .34, "soleil"),
             (k(.235), .50, "or_a"), (k(.29), 1.18, "or_a"), (k(.36), 1.0, "corps"), (.615, .98, "or_a"), (.66, .84, "tranchant"), (1, 0, None)]
    L += tranche([(0, 0, z0), (0, 0, z1)], W, W, [(0, 2.2), (.5, 2.0), (.85, 1.5), (1, .12)], coupe, 90)
    X = lambda z: float(np.interp((z - z0) / (z1 - z0), [0, .5, .85, 1], [2.2, 2.0, 1.5, .12]))
    LW = lambda z: float(courbe(W, np.array([(z - z0) / (z1 - z0)]))[0])
    # Medaillon au milieu de la lame : un petit soleil pose sur deux chevrons d'or, tout affleure
    zc = 92.0
    for s in (1, -1):
        for dz, r_ in ((-8.4, .56), (-5.4, .34), (8.4, .56), (5.4, .34)):
            k_ = 1 if dz < 0 else -1
            P = [(s * (X(zc) * .98 + .10), a * LW(zc), zc + dz + k_ * abs(a) * 7.0) for a in (-.60, -.30, 0, .30, .60)]
            L.append(net(tube(P, [.10, r_, r_, r_, .10], 5, M["or_a"]), 20))
        L += [net(x, 24) for x in cabochon((s * (X(zc) + .1), 0, zc), 2.6, 2.6, "soleil2", "or_a", (s, 0, 0), .8, 14, .75)]
        for i in range(8):
            a = i * TAU / 8
            L.append(net(pointe([(s * (X(zc) + .35), math.sin(a) * 3.1, zc + math.cos(a) * 3.1), (s * (X(zc) + .15), math.sin(a) * 5.4, zc + math.cos(a) * 5.4)], .58, .03, "or_a", 5, 4), 14))
    for i in range(8):                                                            # chevrons graves, de plus en plus petits vers la cassure
        z = 38 + i * 5.6
        u0, u1 = .40, .58
        for sy in (1, -1):
            w = LW(z)
            L += filet_([(X(z) + .03, sy * u0 * w, z), (X(z) + .03, sy * (u0 + u1) / 2 * w, z + 1.9 - .10 * i), (X(z) + .03, sy * u1 * w, z)], .20 - .010 * i, "or_a", bouts=False)
    for i in range(5):                                                            # au-dessus : rayons du soleil qui montent vers la pointe
        z = 107 + i * 6.4
        for sy in (1, -1):
            w = LW(z + 4)
            L += filet_([(X(z) + .02, sy * .43 * w, z), (X(z + 6) + .02, sy * .54 * w, z + 7.0)], .22 - .03 * i, "or_a")
    # Ergots de parade
    for s in (1, -1):
        q = tranche([(0, 6.2, 30), (0, 11.2, 31.0), (0, 15.8, 35.4), (0, 17.6, 44.0)], [(0, 2.6), (.4, 2.0), (1, 0)], [(0, 2.8), (.4, 2.2), (1, 0)], [(0, 1.5), (1, .15)], [(-1, 0, "tranchant"), (-.35, .9, "or_a"), (-.10, 1.05, "corps"), (.45, .9, "tranchant"), (1, 0, None)], 20)
        L += q if s > 0 else miroir(q, 1)
        if s < 0:
            for x in q:
                bpy.data.objects.remove(x)
    # Garde : demi-soleil d'or et deux bras releves
    for i in range(9):
        a = (i - 4) * .36
        l = 14.5 if i % 2 == 0 else 10.5
        d = A3(0, math.sin(a), math.cos(a))
        c = A3(0, 0, 13.0) + d * 3
        L += tranche([c, c + d * l * .5, c + d * l], [(0, 1.5), (.45, 1.75), (1, 0)], [(0, 1.5), (.45, 1.75), (1, 0)], [(0, 2.6), (1, .3)], [(-1, .1, "or_a"), (0, 1, "or_a"), (1, .1, None)], 10, angle=12)
    for s in (1, -1):
        bras = tranche([(0, 1.5, 12.0), (0, 8.0, 10.4), (0, 15.5, 11.4), (0, 21.5, 16.5), (0, 23.5, 25.0)], [(0, 2.9), (.35, 2.3), (.7, 2.2), (1, 0)], [(0, 3.1), (.35, 2.1), (.7, 1.9), (1, 0)], [(0, 3.0), (.5, 2.2), (1, .2)],
                       [(-1, .35, "or_a"), (-.62, .95, "corps"), (-.18, 1.0, "or_a"), (0, 1.16, "or_a"), (.18, 1.0, "corps"), (.62, .95, "or_a"), (1, .35, None)], 34)
        croc = tranche([(0, 7.0, 9.5), (0, 11.5, 6.4), (0, 13.6, 1.5), (0, 12.0, -3.5)], [(0, 1.5), (.5, 1.2), (1, 0)], [(0, 1.5), (.5, 1.3), (1, 0)], [(0, 1.6), (1, .15)], [(-1, .1, "corps"), (0, 1, "corps"), (1, .1, None)], 16, angle=14)
        bou = [net(x, 24) for x in cabochon((0, 15.6, 11.4), 1.5, 1.5, "soleil2", "or_a", (1, 0, 0), .5, 10, .5)]
        for x in bou[:]:
            P = getV(x)
            setV(x, P + (2.0, 0, 0))
        tout = bras + croc + bou + miroir(bou, 0)
        L += tout if s > 0 else miroir(tout, 1)
        if s < 0:
            for x in tout:
                bpy.data.objects.remove(x)
    L.append(poutre([(0, 0, 8.6), (0, 0, 12.5), (0, 0, 17.5), (0, 0, 20.0)], [3.0, 3.9, 3.6, 2.4], [3.2, 4.4, 4.8, 3.6], "corps", (1, 0, 0), 3.4, 12, 8, 22))
    for s in (1, -1):                                                             # l'astre au centre de la garde
        L += [net(x, 24) for x in cabochon((s * 3.9, 0, 14.2), 3.0, 3.0, "soleil", "or_a", (s, 0, 0), 1.3, 14, .9)]
        for i in range(12):
            a = i * TAU / 12
            L.append(net(pointe([(s * 4.3, math.sin(a) * 3.7, 14.2 + math.cos(a) * 3.7), (s * 4.0, math.sin(a) * 5.4, 14.2 + math.cos(a) * 5.4)], .55, .03, "or_a", 5, 4), 14))
    poignee(L, -27, 8.6, 1.85, "cuirb" if "cuirb" in M else "cuir", "or_a")
    bagues(L, [(8.2, 1.3, 2.9), (-9.5, .9, 2.55), (-27, 1.4, 2.8)], "or_a")
    # Pommeau : une braise dans une griffe
    L.append(net(H.blob((0, 0, -32.5), (2.7, 2.7, 3.1), "soleil", sub=2), 14))
    for i in range(6):
        a = i * TAU / 6
        e = A3(math.cos(a), math.sin(a), 0)
        L += tranche([e * 2.0 + (0, 0, -28), e * 3.5 + (0, 0, -31.0), e * 3.0 + (0, 0, -35.2), e * .7 + (0, 0, -38.0)], [(0, .8), (.5, .9), (1, .25)], [(0, .8), (.5, .9), (1, .25)], [(0, 1.1), (.5, 1.0), (1, .5)], [(-1, .3, "or_a"), (0, 1, "or_a"), (1, .3, None)], 12, nrm=np.cross(e, (0, 0, 1)), angle=16)
    L.append(net(pointe([(0, 0, -36.5), (0, 0, -39), (0, 0, -43)], 1.3, .05, "corps", 7, 6, None, [.9, 1, .04]), 16))
    ruban_(L, (0, .8, -28), 30, 1.7, "rouille", None, 1, (.1, .55, -.85))
    ruban_(L, (0, 1.2, -28), 21, 1.4, "rouille", None, 3, (-.2, .85, -.55))
    return L


# ------------------------------------------------------------------ 1 : Sylve
def renarde():
    """Arbalete a barillet : tete de renard en laiton au bout du canon, branches a double courbure, poulies, corde de brume."""
    matieres()
    braise_("brume_a", (.12, 1.0, .60))
    L = []
    v = Vol((-6, -34, -22), (6, 44, 9), .42)                                     # fut sculpte d'une seule piece
    w = v.new()
    w.add(limb([(0, -30, 1.2), (0, -14, 1.0), (0, 2, .4)], [2.7, 3.2, 3.2]))
    w.add(limb([(0, 2, .2), (0, 14, -2.4), (0, 27, -5.2)], [3.2, 2.3, 2.6]), 2.0)
    w.add(box((0, 34.5, -6.2), (2.0, 5.6, 7.4), 1.6), 2.5)
    w.add(limb([(0, 1.0, -1), (0, 3.4, -7), (0, 3.6, -13.6)], [2.5, 2.1, 2.5]), 2.0)
    w.add(limb([(0, 3.6, -13.0), (0, 14, -14.2), (0, 28, -11.6)], [1.7, 1.35, 1.6]), 1.4)
    w.sub(ell((0, 34.5, -6.0), (6, 2.6, 4.0)), .8)
    w.D = smax(w.D, np.abs(v.X) - 2.75, .8)
    L.append(tailler(v.mesh(w.D, M["bois"], 5200), 3.0, .85, 16, 5))
    L.append(poutre([(0, 41.0, -6.3), (0, 43.4, -6.5)], [2.7, 2.5], [8.0, 7.6], "or_a", (0, 0, 1), 4, 10, 3, 20))
    for s in (1, -1):                                                             # platine gravee, queue de renard en filigrane
        L += tranche([(s * 2.7, -9, .8), (s * 2.7, 4, .4), (s * 2.5, 13, -1.8), (s * 2.3, 22, -4.0)], [(0, 2.6), (.4, 2.2), (.75, 1.5), (1, 0)], [(0, 2.6), (.4, 2.0), (.75, 1.3), (1, 0)], [(0, .55), (1, .3)], [(-1, .3, "or_a"), (-.78, 1, "corps"), (.78, 1, "or_a"), (1, .3, None)], 24)
        for a, b in ((0, 1), (1, .72)):
            t = np.linspace(0, 1, 18)
            L.append(net(tube(np.stack([np.full(18, s * 3.32), -6 + 17 * t, .6 - 2.6 * t ** 1.4 + (1 - 2 * a) * 1.15 * b * np.sin(t * PI * 2.4) * (1 - t)], 1), np.interp(t, [0, .1, .8, 1], [.05, .22, .18, .03]), 4, M["or_a"]), 30))
        L += [net(q, 24) for q in cabochon((s * 3.2, 4.0, .2), 1.5, 1.5, "brume_a", "or_a", (s, 0, 0), .6, 10, .5)]
        L += tranche([(s * 2.75, 28.5, -.6), (s * 2.75, 34.5, 1.1), (s * 2.75, 40.5, 1.0)], .55, .55, .3, [(-1, .2, "or_a"), (0, 1, "or_a"), (1, .2, None)], 10)
    for z in (-5.2, -8.0, -10.8):                                                 # poignee gainee
        L.append(poutre([(0, 1.6 + (-z) * .13 - .2, z + 1.2), (0, 1.9 + (-z) * .13, z - 1.2)], [2.45], [2.95], "cuir", (0, 1, 0), 3, 10, 4, 22))
    L.append(net(tube(spline([(0, -3.4, -2.2), (0, -7.4, -5.4), (0, -5.8, -10.2), (0, 1.2, -10.4)], 14), .62, 6, M["or_a"]), 22))
    L += tranche([(0, -1.6, -2.4), (0, -3.6, -5.0), (0, -2.2, -7.8)], [(0, .9), (1, .1)], [(0, .9), (1, .1)], .6, [(-1, .2, "tranchant"), (0, 1, "tranchant"), (1, .2, None)], 8)
    c = A3(0, -15.0, -4.4)                                                        # barillet cannele
    m = 6
    a = np.linspace(0, TAU, 72, endpoint=False)
    r = 7.0 - 1.35 * np.clip(np.cos(a * m), 0, 1) ** 2.2
    V, F = [], []
    for y, q in ((-6.4, .86), (-5.9, 1), (5.2, 1), (5.9, .90)):
        V += [(c[0] + math.cos(i) * j_ * q, c[1] + y, c[2] + math.sin(i) * j_ * q) for i, j_ in zip(a, r)]
    for k in range(3):
        F += [(k * 72 + i, k * 72 + (i + 1) % 72, (k + 1) * 72 + (i + 1) % 72, (k + 1) * 72 + i) for i in range(72)]
    F += [tuple(range(72))[::-1], tuple(range(216, 288))]
    o = mesh("barillet", V, F, M["corps"])
    bpy_normales(o)
    L.append(net(o, 26))
    for y in (-4.4, 3.6):
        P = [(c[0] + math.cos(i) * (j_ + .12), c[1] + y, c[2] + math.sin(i) * (j_ + .12)) for i, j_ in zip([*a, a[0]], [*r, r[0]])]
        L.append(net(tube(P, .34, 4, M["or_a"]), 24))
    for i in range(6):
        b = i * TAU / 6 + PI / 6
        p = c + (math.cos(b) * 4.6, -6.4, math.sin(b) * 4.6)
        L += [net(tube([p + (0, .4, 0), p - (0, .5, 0)], [1.35, 1.35], 8, M["or_a"]), 25), net(pointe([p, p - (0, 2.6, 0), p - (0, 7.0, 0)], 1.15, .03, "brume_a", 7, 6, None, [.7, 1, .03]), 12)]
    L.append(net(tube([c + (0, 5.6, 0), c + (0, 7.8, 0)], [2.2, 1.6], 8, M["or_a"]), 24))
    # Canon et rail
    L.append(poutre([(0, -42, 3.4), (0, 1, 3.8)], [1.9], [1.15], "corps", (0, 0, 1), 5, 10, 8, 20))
    for s in (1, -1):
        L.append(net(tube([(s * 1.15, -44, 4.7), (s * 1.15, 0, 5.0)], .32, 5, M["or_a"]), 24))
    # Tete de renard : museau devant, oreilles qui tiennent les branches
    v = Vol((-11, -56, -9), (11, -28, 14), .34)
    w = v.new()
    w.add(ell((0, -39.5, .6), (5.4, 5.8, 4.6)))
    w.add(limb([(0, -42, -.4), (0, -47.5, -1.6), (0, -52.0, -2.2)], [3.5, 2.0, 1.05]), 1.6)
    for s in (1, -1):
        w.add(ell((s * 3.7, -39.5, -1.6), (2.9, 3.8, 2.6)), 1.2)
        w.sub(ell((s * 3.1, -44.2, 1.9), (1.6, 1.7, .85)), .4)
    w.D = smax(w.D, -(np.hypot(v.X, v.Z - 5.6) - 2.0), .5)
    L.append(tailler(v.mesh(w.D, M["or_a"], 3600), 2.4, .9, 14, 6))
    L.append(net(H.blob((0, -53.0, -1.9), (.95, .8, .75), "corps", sub=2), 20))
    for s in (1, -1):
        L.append(net(H.blob((s * 3.0, -43.4, 1.8), (1.0, .7, .62), "brume_a", sub=2), 0))
        L += tranche([(s * 3.2, -37.5, 3.4), (s * 4.8, -36.0, 7.4), (s * 6.0, -33.0, 12.2)], [(0, 2.2), (.35, 2.4), (1, 0)], [(0, 2.2), (.35, 2.4), (1, 0)], [(0, .9), (1, .2)], [(-1, .2, "or_a"), (-.55, 1, "corps"), (.55, 1, "or_a"), (1, .2, None)], 14, nrm=(s * .35, -.9, .25))
    # Branches
    for s in (1, -1):
        C = [(3.6, -37.0, 1.4), (12, -42.5, 1.8), (23, -42.0, 2.2), (32, -34.0, 2.6), (38, -27.5, 3.0), (45, -29.0, 3.4)]
        b = tranche(C, [(0, 2.9), (.3, 2.5), (.75, 1.7), (1, .2)], [(0, 2.9), (.3, 2.3), (.75, 1.5), (1, .2)], [(0, 1.7), (.6, 1.1), (1, .5)], [(-1, .15, "tranchant"), (-.55, .9, "corps"), (-.16, 1.0, "or_a"), (0, 1.12, "or_a"), (.16, 1.0, "corps"), (.55, .9, "tranchant"), (1, .15, None)], 46, nrm=(0, 0, 1))
        Q = spline(np.array(C, float), 60)
        for t0, t1, m_ in ((.10, .22, "cuir"), (.52, .60, "cuir")):
            for t in np.linspace(t0, t1, 6 if t0 < .3 else 4):
                p = Q[int(t * 59)]
                d = unit(Q[int(t * 59) + 1] - Q[int(t * 59) - 1])
                e = np.cross(d, (0, 0, 1))
                r_ = np.interp(t, [0, .3, .75], [3.1, 2.65, 1.85])
                P = [p + e * math.cos(h) * r_ + A3(0, 0, 1) * math.sin(h) * 1.75 for h in np.linspace(0, TAU, 13)]
                b.append(net(tube(P, .62, 5, M[m_]), 25))
        p = Q[52]                                                                  # poulie
        b.append(net(tube([p + (0, 0, -1.7), p + (0, 0, 1.9)], [3.0, 3.0], 14, M["or_a"]), 24))
        b.append(net(tube([p + (0, 0, -.5), p + (0, 0, .8)], [3.35, 3.35], 14, M["corps"]), 24))
        b.append(net(H.blob(tuple(p + (0, 0, 2.0)), (1.1, 1.1, .7), "brume_a", sub=2), 0))
        b.append(net(tube(spline([p + (0, 3.1, .2), (18, -9.0, 5.0), (0, -1.0, 6.0)], 12), .34, 5, M["brume_a"]), 0))
        b.append(net(tube(spline([p + (0, 2.9, 1.2), (20, -14.0, 3.6), (2.6, -9.0, 3.4)], 12), .20, 4, M["corde"]), 25))
        L += b if s > 0 else miroir(b, 0)
        if s < 0:
            for x in b:
                bpy.data.objects.remove(x)
    # Carreau engage
    L.append(net(tube([(0, -1, 6.4), (0, -47, 6.4)], .62, 6, M["bois"]), 25))
    for a in range(4):
        b = a * TAU / 4
        n_ = A3(math.cos(b + PI / 2), 0, math.sin(b + PI / 2))
        L += tranche([(0, -45, 6.4), (0, -50, 6.4), (0, -59, 6.4)], [(0, .3), (.30, 2.3), (1, 0)], .02, [(0, .55), (1, .1)], [(0, 1, "brume_a"), (1, .05, None)], 10, nrm=n_)
    for k in range(3):
        a = k * TAU / 3 + PI / 2
        d = A3(math.cos(a), 0, math.sin(a))
        L += tranche([A3(0, -13, 6.4) + d * 1.4, A3(0, -8, 6.4) + d * 1.8, A3(0, -4, 6.4) + d * 1.6], [(0, .1), (.6, 1.3), (1, 1.1)], [(0, .1), (.6, 1.3), (1, 1.1)], .14, [(-1, 1, "brique" if "brique" in M else "cuir"), (1, 1, None)], 8, nrm=np.cross(d, (0, 1, 0)))
    # Lunette
    for y0, y1, r0, r1 in ((-26, -22.5, 2.6, 2.3), (-22.5, -9, 1.75, 1.75), (-9, -4.5, 2.0, 2.4)):
        L.append(net(tube([(0, y0, 12.6), (0, y1, 12.6)], [r0, r1], 10, M["or_a" if y0 != -22.5 else "corps"]), 24))
    for y in (-18.5, -12.5):
        L += [net(tube([(0, y - .7, 12.6), (0, y + .7, 12.6)], [2.15, 2.15], 10, M["or_a"]), 24), poutre([(0, y, 5.8), (0, y, 11.4)], [.75], [1.3], "corps", (0, 1, 0), 4, 7, 3, 22)]
    L += [net(H.blob((0, -26.0, 12.6), (2.1, .8, 2.1), "brume_a", sub=2), 0), net(H.blob((0, -4.4, 12.6), (1.8, .5, 1.8), "creux", sub=2), 20)]
    for i in range(3):                                                            # lanieres sous la crosse
        ruban_(L, ((i - 1) * .8, 36 + i, -12.5), 15 + 4 * i, .65, "brique" if i % 2 and "brique" in M else "cuir", None, i * 1.7, (.1 * (i - 1), .25, -.95))
    return L


# ------------------------------------------------------------------ 2 : Ignara
def torchere():
    """Canne de souffleuse devenue sceptre : trois flammes d'obsidienne referment leur griffe sur un coeur de verre en fusion."""
    matieres()
    braise_("lave", (1.0, .22, .015))
    braise_("lave2", (1.0, .60, .12))
    acier_("obsid", (.030, .022, .042), metal=.35, rough=.18, hi=2.2)
    L = []
    L.append(net(lathe([(1.25, -88), (1.35, -40), (1.45, 0), (1.55, 30), (1.8, 58)], 10, M["obsid"], "hampe"), 24))
    for d in range(2):                                                            # deux coulees de verre qui montent en spirale
        q = np.linspace(20, 58, 80)
        a = q * .34 + d * PI
        L.append(net(tube(np.stack([np.cos(a) * 1.9, np.sin(a) * 1.9, q], 1), np.interp(q, [20, 26, 52, 58], [.05, .55, .75, .4]), 5, M["lave" if d else "lave2"]), 20))
    poignee(L, -19, 19, 1.75, "cuivre_a", "or_a", 2.2, 1.15)
    bagues(L, [(-86, 1.6, 2.4), (-52, 1.3, 2.3), (-21, 1.5, 2.8), (21, 1.5, 2.8), (58, 1.8, 3.4)], "or_a")
    for i in range(6):                                                            # col de petales de cuivre, retombant
        a = i * TAU / 6
        e = A3(math.cos(a), math.sin(a), 0)
        L += tranche([e * 2.2 + (0, 0, 57), e * 6.0 + (0, 0, 60.5), e * 9.2 + (0, 0, 58), e * 11.0 + (0, 0, 52.5)], [(0, 1.6), (.45, 2.5), (1, 0)], [(0, 1.6), (.45, 2.5), (1, 0)], [(0, .8), (1, .2)], [(-1, .2, "or_a"), (-.70, .8, "cuivre_a"), (0, 1.3, "cuivre_a"), (.70, .8, "or_a"), (1, .2, None)], 16, nrm=unit(e * .45 + A3(0, 0, 1)))
    c = A3(0, 0, 80)
    for i, (h, r_, tw) in enumerate(((126, 12.8, .35), (113, 12.0, .40), (105, 11.4, .45))):          # griffes en forme de flammes
        a0 = i * TAU / 3 + PI / 2
        C = []
        for z, r in ((58, 2.4), (63, 8.6), (73, r_), (86, r_ * .93), (h - 14, 6.0), (h - 5, 3.4), (h, 4.6)):
            a = a0 + tw * (z - 58) / (h - 58)
            C.append((math.cos(a) * r, math.sin(a) * r, z))
        e = A3(math.cos(a0 + tw / 2), math.sin(a0 + tw / 2), 0)
        L += tranche(C, [(0, 1.4), (.25, 3.4), (.55, 3.6), (.80, 2.0), (1, 0)], [(0, 1.4), (.25, 2.6), (.55, 2.4), (.80, 1.4), (1, 0)], [(0, 2.0), (.4, 2.1), (.8, 1.2), (1, .15)],
                     [(-1, .05, "lave2"), (-.70, .45, "lave"), (-.42, .85, "obsid"), (.05, 1.0, "obsid"), (.52, .80, "or_a"), (.70, .70, "obsid"), (1, .05, None)], 44, nrm=np.cross(e, (0, 0, 1)), angle=20)
        for k, (t, l) in enumerate(((.40, 8.5), (.56, 7.0), (.70, 5.0))):          # langues de feu sur le dos des griffes
            Q = spline(np.array(C, float), 40)
            p, d = Q[int(t * 39)], unit(Q[int(t * 39) + 2] - Q[int(t * 39)])
            o_ = unit(p * (1, 1, 0))
            L += tranche([p + o_ * .8, p + o_ * 3.6 + d * l * .45, p + o_ * 3.4 + d * l * 1.1], [(0, 1.3), (.4, 1.1), (1, 0)], [(0, 1.3), (.4, 1.1), (1, 0)], [(0, 1.0), (1, .1)], [(-1, .1, "obsid"), (0, 1, "obsid"), (1, .1, None)], 10, nrm=np.cross(o_, (0, 0, 1)), angle=14)
    v = Vol(c - 11, c + 11, .45)                                                  # le coeur
    w = v.new()
    w.add(ell(tuple(c), (7.0, 7.0, 8.6)))
    o = tailler(v.mesh(w.D, M["lave"], 1500), 4.2, .9, 12, 3)
    L.append(net(o, 12))
    for i in range(3):
        t = np.linspace(0, 1, 26)
        a = t * TAU * .8 + i * TAU / 3
        z = -8 + 17 * t
        r = np.sqrt(np.clip(1 - (z / 9.2) ** 2, .02, 1)) * 7.6
        L.append(net(tube(c + np.stack([np.cos(a) * r, np.sin(a) * r, z], 1), np.interp(t, [0, .5, 1], [.05, 1.0, .05]), 5, M["obsid" if i else "lave2"]), 20))
    L.append(net(pointe([c + (0, 0, 7.5), c + (.6, .4, 13), c + (-.8, .6, 19), c + (.4, 0, 26)], 2.6, .04, "lave2", 12, 6, None, [.8, 1, .7, .03]), 14))
    for i in range(6):                                                            # talon : larme de verre facettee
        a = i * TAU / 6
        e = A3(math.cos(a), math.sin(a), 0)
        L += tranche([e * 1.6 + (0, 0, -88), e * 2.7 + (0, 0, -92), e * 1.0 + (0, 0, -99)], .55, .55, .5, [(-1, .1, "or_a"), (0, 1, "or_a"), (1, .1, None)], 9, nrm=np.cross(e, (0, 0, 1)))
    L.append(net(pointe([(0, 0, -88), (0, 0, -95), (0, 0, -110)], 2.5, .04, "lave", 8, 6, None, [.6, 1, .03]), 12))
    for i, (l, m_) in enumerate(((20, "garance"), (28, "safran"))):
        ruban_(L, (0, 1.0, 55), l, 1.5, m_ if m_ in M else "cuir", None, i * 2.2, (.25 * (1 - 2 * i), .55, -.8))
    return L


# ------------------------------------------------------------------ 3 : Gorn
def croc_de_grue():
    """Croc de grue des Carrieres : fer forge a nervures, tranchant affute, moufle a roue de laiton, runes de braise dans la gorge."""
    matieres()
    acier_("fonte", (.075, .072, .082), rough=.42)
    acier_("fonte2", (.150, .140, .145), rough=.36)
    braise_("faille", (1.0, .42, .07))
    L = [poutre([(0, 0, -44), (0, .3, 0), (0, 0, 48)], [2.9, 3.0, 3.5], [2.9, 3.0, 3.5], "bois", (1, 0, 0), 3.4, 9, 12, 20)]
    q = np.linspace(-17, 17, 120)
    L.append(net(tube(np.stack([np.cos(q * .62) * 3.3, np.sin(q * .62) * 3.3, q], 1), .95, 5, M["corde"]), 25))
    bagues(L, [(-42, 2.6, 4.5), (-19, 1.5, 4.3), (19, 1.5, 4.3), (33, 1.8, 4.6)], "fonte2", seg=9)
    for z in (-42, 33):
        for i in range(6):
            a = i * TAU / 6 + .3
            L.append(net(H.blob((math.cos(a) * 4.5, math.sin(a) * 4.5, z), (.7, .7, .7), "or_a", sub=1), 20))
    # Moufle : deux joues ajourees, une roue
    for s in (1, -1):
        L += tranche([(s * 5.2, 0, 38), (s * 5.4, 0, 50), (s * 5.2, 0, 63), (s * 4.0, 0, 72)], [(0, 4.2), (.35, 9.0), (.65, 8.6), (1, 4.2)], [(0, 4.2), (.35, 9.0), (.65, 8.6), (1, 4.2)], [(0, 1.0), (1, 1.0)],
                     [(-1, .5, "fonte2"), (-.80, 1, "fonte"), (.80, 1, "fonte2"), (1, .5, None)], 22)
        L += [net(x, 22) for x in cabochon((s * 6.3, 0, 53.5), 3.2, 3.2, "faille", "or_a", (s, 0, 0), 1.0, 12, 1.0)]
        for i in range(8):                                                        # soleil des carriers
            a = i * TAU / 8
            L.append(net(pointe([(s * 6.5, math.sin(a) * 4.4, 53.5 + math.cos(a) * 4.4), (s * 6.4, math.sin(a) * 6.8, 53.5 + math.cos(a) * 6.8)], .75, .05, "or_a", 5, 4), 14))
        for y, z in ((-3.4, 41), (3.4, 41), (-3.4, 68.5), (3.4, 68.5)):
            L.append(net(H.blob((s * 6.0, y, z), (.8, 1.0, 1.0), "fonte2", sub=1), 20))
    L.append(net(tube([(-3.6, 0, 53.5), (3.6, 0, 53.5)], [8.4, 8.4], 16, M["or_a"]), 24))
    L.append(net(tube([(-1.6, 0, 53.5), (1.6, 0, 53.5)], [9.3, 9.3], 16, M["corde"]), 24))
    # Le croc : profil en I, nervure, gorge doree, tranchant interieur
    R = 23.0
    th = np.radians(np.linspace(-6, 236, 15))
    C = [(0, 0, 64)] + [(0, 3.5 + math.sin(a) * R, 92 - math.cos(a) * R) for a in th]
    wa = [(0, 4.0), (.12, 5.4), (.40, 7.4), (.66, 7.8), (.84, 5.4), (1, 0)]
    wb = [(0, 4.0), (.12, 4.6), (.40, 6.4), (.66, 6.4), (.84, 4.2), (1, 0)]
    L += tranche(C, wa, wb, [(0, 4.2), (.4, 4.6), (.75, 3.8), (1, .3)],
                 [(-1, .06, "tranchant"), (-.62, .74, "fonte2"), (-.50, 1.0, "fonte2"), (-.34, 1.0, "or_a"), (-.28, .62, "creux"), (.40, .62, "or_a"), (.46, 1.0, "fonte2"), (.74, 1.0, "fonte"), (1, .66, None)], 64, angle=22)
    P = spline(np.array(C, float), 64)
    T = unit(np.gradient(P, axis=0))
    N = np.cross(T, (1, 0, 0))
    for i in range(10, 52, 6):                                                    # runes dans la gorge
        e = float(np.interp(i / 63, [0, .4, .75, 1], [4.2, 4.6, 3.8, .3])) * .62 + .12
        w = float(np.interp(i / 63, [0, .12, .4, .66, .84, 1], [4, 5, 6.9, 7.1, 4.8, 0]))
        a, b, d = P[i] - N[i] * w * .16, P[i] + N[i] * w * .28, T[i] * 1.5
        for s in (1, -1):
            x = A3(s * e, 0, 0)
            for u, v_ in (((a - d) + x, (a + b) / 2 + x), ((a + b) / 2 + x, (b - d) + x), ((a + b) / 2 + x, (a + b) / 2 + d * 1.6 + x)):
                L.append(net(tube([u, v_], [.42, .42], 4, M["faille"]), 20))
    for i in range(6, 56, 5):                                                     # rivets sur la nervure
        w = float(np.interp(i / 63, [0, .12, .4, .66, .84, 1], [4, 5.4, 7.4, 7.8, 5.4, 0]))
        e = float(np.interp(i / 63, [0, .4, .75, 1], [4.2, 4.6, 3.8, .3]))
        p = P[i] + N[i] * w * .60
        for s in (1, -1):
            L.append(net(H.blob((s * e, p[1], p[2]), (.65, .85, .85), "or_a", sub=1), 20))
    t = T[50]                                                                     # ardillon
    L += tranche([P[50] + N[50] * -3.0, P[50] - N[50] * 8.0 - t * 4, P[50] - N[50] * 11.5 - t * 12], [(0, 2.8), (.5, 2.0), (1, 0)], [(0, 2.8), (.5, 2.0), (1, 0)], [(0, 2.4), (1, .2)], [(-1, .05, "tranchant"), (0, 1, "fonte2"), (1, .05, None)], 16, angle=16)
    # Chaine autour du manche, fil a plomb de macon au talon
    def chaine_(P, r):
        P = spline(np.array(P, float), max(4, int(np.linalg.norm(np.diff(np.array(P, float), axis=0), axis=1).sum() / (r * 1.55))))
        for i in range(len(P) - 1):
            d = unit(P[i + 1] - P[i])
            u = unit(np.cross(d, (1, .2, 0) if i % 2 else (0, 1, .3)))
            Q = [(P[i] + P[i + 1]) / 2 + d * math.sin(a) * r * 1.15 + u * math.cos(a) * r * .72 for a in np.linspace(0, TAU, 11)]
            L.append(net(tube(Q, r * .30, 5, M["fonte2"]), 24))
    chaine_([(0, -7.5, 46), (1, -12, 38), (1.5, -12, 28), (.5, -5.0, 20)], 2.0)
    chaine_([(0, 1, -45), (0, 4, -52), (1, 5, -61)], 1.7)
    b = A3(1, 5.2, -62)
    L.append(net(lathe([(.4, 0), (2.0, -1.2), (2.4, -2.6), (4.2, -5.0), (4.6, -8.0), (3.4, -12.5), (.05, -21)], 8, M["or_a"], "plomb"), 20))
    setV(L[-1], getV(L[-1]) + b)
    L.append(net(lathe([(4.55, -5.9), (4.95, -6.4), (4.95, -7.4), (4.55, -7.9)], 8, M["fonte"], "anneau"), 20))
    setV(L[-1], getV(L[-1]) + b)
    return L


# ------------------------------------------------------------------ 4 : Vesper
def lame_minuit(l=60):
    """Une lame de l'eventail, seule."""
    W = [(0, 1.5), (.10, 3.2), (.17, 2.2), (.42, 3.9), (.60, 4.3), (.80, 2.5), (1, 0)]
    co = [(0, .20), (.62, .20), (.80, 0), (1, 0)]
    cn = [(t, -v_) for t, v_ in co]
    q = tranche([(0, 0, 13), (0, 0, l)], W, W, [(0, 1.0), (.5, 1.15), (.85, .8), (1, .08)],
                [(-1, 0, "tranchant"), (-.56, .80, "or_a"), (-.48, .95, "lame_v"), (cn, 1.0, "velours"), (0, .7, "velours"), (co, 1.0, "lame_v"), (.48, .95, "or_a"), (.56, .80, "tranchant"), (1, 0, None)], 36)
    for s in (1, -1):                                                         # ailerons a la base de la lame
        b = tranche([(0, 1.2, 19), (0, 4.6, 19.5), (0, 6.6, 23.5)], [(0, 1.3), (1, 0)], [(0, 1.3), (1, 0)], [(0, .8), (1, .1)], [(-1, .1, "or_a"), (0, 1, "or_a"), (1, .1, None)], 9, angle=14)
        q += b if s > 0 else miroir(b, 1)
        if s < 0:
            for x in b:
                bpy.data.objects.remove(x)
    t = np.linspace(0, 1, 16)
    for s in (1, -1):                                                         # volute gravee
        q += filet_(np.stack([np.full(16, 1.12), s * (1.35 + .50 * np.sin(t * PI * 2.2)), 24 + 13 * t], 1), .15, "or_a")
    q += [poutre([(0, 0, 1.0), (0, 0, 13.5)], [1.0, 1.15], [.85, .95], "corps", (1, 0, 0), 3, 8, 4, 22), net(tube([(0, 0, 11.6), (0, 0, 13.8)], [1.55, 1.75], 8, M["or_a"]), 22), net(H.blob((0, 0, 15.4), (1.35, 1.1, 1.35), "velours", sub=2), 0)]
    return q


def eventail_minuit():
    """Eventail de cinq lames : filet d'or, ame violette, ailerons ; soie plissee, masque au rivet."""
    matieres()
    braise_("velours", (.66, .10, 1.0))
    acier_("lame_v", (.080, .060, .135), rough=.24)
    L = []
    for i, a in enumerate(np.radians([-62, -31, 0, 31, 62])):
        q = lame_minuit(60 if i == 2 else 54 if i in (0, 4) else 57)
        for x in q:
            L.append(place(x, ((i - 2) * .75, 0, 0), (-math.degrees(a), 0, 0)))
    n, m = 7, 61
    v, u = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, m), indexing="ij")
    a = np.radians(-68 + 136 * u)
    q = np.abs((u * 14) % 1 * 2 - 1) * 2 - 1
    r = 17.0 + (15.5 + 3.2 * np.abs(np.sin(u * 4 * PI))) * v
    L.append(coque(np.stack([-2.6 + 5.2 * u + q * .85 * (.4 + v), np.sin(a) * r, np.cos(a) * r], 2), "soie" if "soie" in M else "cuir", "or_a", (60, 0, 20), .25, .75, .18, .14, 0, 84, 6, False, (1, 1, 0, 0), True, fil=(.7, .30), angle=16))
    for s in (1, -1):                                                             # rivet : lune et masque
        L += [net(x, 24) for x in cabochon((s * 2.7, 0, 1.0), 2.6, 2.6, "velours", "or_a", (s, 0, 0), .8, 14, .8)]
        L.append(croissant3((s * 3.7, 0, 1.0), 3.9, 1.5, "or_a", None, 2.3, .5, "yz"))
        for i in range(5):
            b = PI + (i - 2) * .45
            L.append(net(pointe([(s * 2.8, math.sin(b) * 3.6, 1 + math.cos(b) * 3.6), (s * 2.8, math.sin(b) * 6.0, 1 + math.cos(b) * 6.0)], .6, .04, "or_a", 5, 4), 14))
    for i, l in enumerate((22, 30)):
        ruban_(L, (0, 0, -2), l, 1.15, "doublure" if "doublure" in M else "cuir", None, i * 2.0, (.2 * (1 - 2 * i), .35 - .7 * i, -.85))
    return L


# ------------------------------------------------------------------ 5 : Elwen
def gaffe_de_lune():
    """Gaffe de batelier : croc d'argent grave de vagues, et un croissant de lune entier taille dans le cristal."""
    matieres()
    mk("lune1", (.120, .300, .720), .16, .10, emis=.22, lo=.6, hi=1.6, edge=1.5, scale=.05, ao=4, cavity=.6, genre=None)
    mk("lune2", (.420, .680, 1.0), .14, .05, emis=.40, lo=.75, hi=1.4, edge=1.4, scale=.05, ao=4, cavity=.5, genre=None)
    braise_("lune3", (.72, .88, 1.0))
    braise_("flamme_a", (1.0, .52, .12))
    L = [poutre([(0, .4, -92), (0, -.4, -46), (0, .3, 0), (0, 0, 56)], [1.5, 1.4, 1.55, 1.75], [1.5, 1.4, 1.55, 1.75], "bois", (1, 0, 0), 2.4, 9, 20, 20)]
    poignee(L, -20, 18, 1.75, "bande" if "bande" in M else "cuir", "corail" if "corail" in M else None)
    bagues(L, [(-90, 2.2, 2.6), (-56, 1.1, 2.3), (-22, 1.2, 2.5), (20, 1.2, 2.5), (36, 1.0, 2.4), (52, 3.4, 3.0)], "argent_a")
    L += tranche([(0, .4, -91), (0, .4, -99), (0, .4, -110)], [(0, 1.8), (.3, 2.6), (1, 0)], [(0, 1.8), (.3, 2.6), (1, 0)], [(0, 1.6), (1, .1)], [(-1, .05, "tranchant"), (-.3, .9, "corps"), (.3, .9, "tranchant"), (1, .05, None)], 16)
    # Croc
    C = [(0, 1.0, 53), (0, 6.0, 60), (0, 13.5, 62.5), (0, 20.5, 59), (0, 22.5, 50.5), (0, 18.5, 44.0), (0, 14.0, 42.5)]
    L += tranche(C, [(0, 2.4), (.3, 2.7), (.7, 2.2), (1, 0)], [(0, 2.4), (.3, 2.2), (.7, 1.8), (1, 0)], [(0, 1.9), (.6, 1.5), (1, .15)], [(-1, .05, "tranchant"), (-.45, .9, "argent_a"), (-.30, 1.05, "corps"), (.50, .95, "argent_a"), (1, .3, None)], 44)
    P = spline(np.array(C, float), 44)
    for i in range(8, 30, 4):                                                     # ecume gravee
        for s in (1, -1):
            c = P[i] + (s * 1.85, 0, 0)
            L.append(net(tube([c + (0, math.cos(b) * .95, math.sin(b) * .95) for b in np.linspace(.2, 4.4, 9)], np.linspace(.26, .05, 9), 4, M["argent_a"]), 25))
    # Monture : deux mains d'argent qui portent la lune
    c, R = A3(0, 0, 88.6), 19.0
    L.append(net(lathe([(2.6, 55), (1.7, 58), (1.5, 61), (2.6, 64.5)], 10, M["argent_a"], "col"), 22))
    for s in (1, -1):
        b = tranche([(0, .5, 56), (0, 5.0, 61.5), (0, 11.5, 66.0), (0, 18.5, 70.5), (0, 23.0, 78.0)], [(0, 1.7), (.5, 1.5), (1, 0)], [(0, 1.7), (.5, 1.5), (1, 0)], [(0, 2.4), (.5, 2.2), (1, .3)], [(-1, .2, "argent_a"), (-.3, 1, "argent_a"), (.3, 1, "argent_a"), (1, .2, None)], 22, angle=18)
        L += b if s > 0 else miroir(b, 1)
        if s < 0:
            for x in b:
                bpy.data.objects.remove(x)
    # Croissant entier, cornes vers le haut, taille en facettes
    A_ = np.radians(np.linspace(48, 312, 23))
    C = [(0, c[1] + math.sin(a) * R, c[2] + math.cos(a) * R) for a in A_]
    W = lambda k: [(t, k * v_) for t, v_ in ((0, 0), (.10, 1.7), (.28, 4.4), (.5, 5.8), (.72, 4.4), (.90, 1.7), (1, 0))]
    L += tranche(C, W(1.0), W(1.15), [(0, .2), (.25, 2.6), (.5, 3.4), (.75, 2.6), (1, .2)], [(-1, .06, "lune3"), (-.72, .45, "lune2"), (-.15, 1.0, "lune1"), (.45, .72, "argent_a"), (.62, .95, "argent_a"), (1, .30, None)], 60, angle=9)
    for i, t in enumerate((.22, .36, .5, .64, .78)):                               # perles de maree sur la monture
        a = np.radians(48 + 264 * t)
        w = float(courbe(W(1.0), np.array([t]))[0])
        r = R + w * .80
        for s in (1, -1):
            L.append(net(H.blob((s * (1.2 + 1.7 * math.sin(PI * t)), math.sin(a) * r, c[2] + math.cos(a) * r), (.7, .9, .9), "lune3" if i % 2 == 0 else "corps", sub=1), 14))
    e = c + (0, 0, 3.5)                                                           # etoile captive
    for k in range(4):
        a = k * TAU / 4
        d = A3(0, math.sin(a), math.cos(a))
        l = 10.5 if k % 2 == 0 else 6.5
        L += tranche([e, e + d * l * .25, e + d * l], [(0, 2.4), (.25, 1.9), (1, 0)], [(0, 2.4), (.25, 1.9), (1, 0)], [(0, 2.2), (1, .1)], [(-1, .02, "lune3"), (0, 1, "lune3"), (1, .02, None)], 8, angle=8)
    for y, z, r_ in ((-9, 109, 1.3), (8, 112, 1.0), (1.5, 117, .8)):
        L.append(net(pointe([(0, y, z - 2.2 * r_), (0, y, z), (0, y, z + 2.6 * r_)], r_, .03, "lune2", 5, 4, None, [.05, 1, .05], 10), 10))
    # Lanterne au croc, ruban de l'infirmerie
    L += [net(q, 24) for q in corde([(0, 21.8, 52), (0, 22.4, 47), (0, 22.2, 42.5)], .32, "bande" if "bande" in M else "corde", n=12)]
    l0 = A3(0, 22.2, 34.5)
    L.append(net(lathe([(.4, 8.0), (1.3, 7.4), (3.9, 4.8), (3.5, 4.2), (3.0, 4.2)], 6, M["argent_a"], "toit"), 18))
    setV(L[-1], getV(L[-1]) + l0)
    L.append(net(lathe([(3.0, -4.6), (3.6, -4.8), (3.4, -5.8), (1.2, -6.8), (.05, -8.4)], 6, M["argent_a"], "fond"), 18))
    setV(L[-1], getV(L[-1]) + l0)
    L.append(net(H.blob(tuple(l0 - (0, 0, .2)), (2.4, 2.4, 4.2), "flamme_a", sub=2), 0))
    for i in range(6):
        a = i * TAU / 6
        L.append(net(tube([l0 + (math.cos(a) * 3.1, math.sin(a) * 3.1, -4.8), l0 + (math.cos(a) * 3.3, math.sin(a) * 3.3, 4.6)], .30, 4, M["argent_a"]), 22))
    for i, l in enumerate((24, 17)):
        ruban_(L, (0, -1.0, 47), l, 1.7, "corail" if "corail" in M else "cuir", None, i * 2.4, (.25 * (1 - 2 * i), -.75, -.6))
    return L


ARMES = [soleil_couchant, renarde, torchere, croc_de_grue, eventail_minuit, gaffe_de_lune]


# ------------------------------------------------------------------ Vue rapide
def tissus():
    """Matieres des champions dont les armes se servent, pour les montrer seules."""
    S = lambda c: (c, dict(soie=1))
    mats3(rouille=S((.290, .060, .016)), cuirb=((.150, .070, .034), dict(rough=.5)), brique=S((.360, .062, .024)), garance=S((.330, .030, .030)), safran=S((.600, .260, .030)), soie=S((.150, .030, .230)), doublure=S((.330, .030, .105)), corail=S((.620, .105, .085)), bande=S((.560, .500, .390)))
    M["granit"] = M["acier"]


def voir(i):
    reset()
    tissus()
    L = ARMES[i]()
    log("arme", i, "triangles", sum(len(q.data.loops) - 2 * len(q.data.polygons) for q in L))
    P = np.concatenate([getV(q) for q in L])
    lo, hi = P.min(0), P.max(0)
    c = tuple((lo + hi) / 2)
    h = max(hi[2] - lo[2], (hi[1] - lo[1]) * 1.0)
    if i == 1:                                                                    # l'arbalete se regarde de profil et de dessus
        V = [("a", 0, 8, 330, (1000, 620), c), ("b", -60, 42, 330, (1000, 620), c), ("c", 200, 25, 330, (1000, 620), c)]
    else:
        n = {4: 330}.get(i, h * 2.75)
        V = [("a", 0, 0, n, (620, 1240), c), ("b", -48, 12, n, (620, 1240), c), ("c", 0, 0, n * .42, (620, 1240), (c[0], c[1], hi[2] - h * .20)), ("d", -35, 10, n * .34, (620, 1240), (0, c[1] * .5, 14 if i in (0, 4) else 45))]
    croquis("A%d" % i, V)


if __name__ == "__main__":
    for what in sys.argv[sys.argv.index("--") + 1:]:
        voir(int(what[-1]))
    log("FINI")
