"""Isaure, la Vitrailleuse : artisane des cathedrales de Hautegarde (voir CHAMPIONS.md, fiche 11).

Lancer : pool.ps1 'h_isaure:croquis11' | 'h_isaure:champion11' | 'h_isaure:arme11'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from lot10 import *

brancher(sys.modules[__name__])

SQUELETTE = "Quinn"
TEINT = (.700, .470, .375)
ROUX, CUIVRE = A3(.330, .072, .020), A3(.800, .300, .075)


# ------------------------------------------------------------------ Le verre et le plomb
def cellules(contour, S, etire=1.0):
    """Decoupe un contour (n, 2) en cellules autour des graines S ; etire : echelle verticale du decoupage (losanges allonges)."""
    k_ = np.array((1.0, etire))
    if etire != 1:
        return [None if P is None else P / k_ for P in cellules(np.asarray(contour, float) * k_, np.asarray(S, float) * k_)]
    C, S = np.asarray(contour, float), np.asarray(S, float)
    out = []
    for i in range(len(S)):
        P = C.copy()
        for k in np.argsort(((S - S[i]) ** 2).sum(1))[1:28]:
            if len(P) < 3:
                break
            d = S[k] - S[i]
            a = (S[i] + S[k]) / 2
            Q = []
            for p, q in zip(P, np.roll(P, -1, 0)):
                x, y = (p - a) @ d, (q - a) @ d
                if x <= 0:
                    Q.append(p)
                if x * y < 0:
                    Q.append(p + (q - p) * (x / (x - y)))
            P = np.array(Q)
        if len(P) > 2:                                                          # sommets presque confondus : un seul
            g = np.linalg.norm(P - np.roll(P, 1, 0), axis=1) > .25
            P = P[g]
        out.append(P if len(P) > 2 else None)
    return out


def verre(P, mat, pose, ep=.8, jeu=.35, biseau=1.0, dos=True, sub=0.0, bombe=.35):
    """Un morceau de verre taille : bord fin, biseau, table legerement bombee a facettes. pose(P2, e) -> points 3D."""
    P = np.asarray(P, float)
    if sub:
        Q = []
        for p, q in zip(P, np.roll(P, -1, 0)):
            n = max(1, int(np.linalg.norm(q - p) / sub))
            Q += [p + (q - p) * t / n for t in range(n)]
        P = np.array(Q)
    c = P.mean(0)
    r = np.linalg.norm(P - c, axis=1, keepdims=True)
    B_ = c + (P - c) * np.maximum(.3, 1 - jeu / np.maximum(r, .1))
    I = c + (P - c) * np.maximum(.2, 1 - (jeu + biseau) / np.maximum(r, .1))
    e = ep * float(np.clip(r.min() / 2.2, .55, 1))
    m = len(P)
    V, F = [pose(B_, 0.0)], []
    for s in ((1, -1) if dos else (1,)):
        o = sum(len(q) for q in V)
        V += [pose(I, s * e), pose(c[None], s * (e + bombe))]
        for a in range(m):
            b = (a + 1) % m
            F += [(a, b, o + b, o + a), (o + a, o + b, o + m)] if s > 0 else [(b, a, o + a, o + b), (o + b, o + a, o + m)]
    q = mesh("verre", np.concatenate(V), F, M[mat])
    if dos:
        bpy_normales(q)
    else:
        n = getN(q)[-1]
        if n @ (pose(c[None], 1.0) - pose(c[None], 0.0))[0] < 0:
            q.data.flip_normals()
    return net(q, 6)


def plombs(cells, pose, r=.42, mat="plomb", e=(0.0,), pas=4.0, seg=4):
    """Baguettes de plomb sur toutes les aretes."""
    vu, L = set(), []
    for P in cells:
        if P is None:
            continue
        for p, q in zip(P, np.roll(P, -1, 0)):
            k = tuple(sorted((tuple(np.round(p * 3).astype(int)), tuple(np.round(q * 3).astype(int)))))
            if k in vu or np.linalg.norm(p - q) < .4:
                continue
            vu.add(k)
            n = max(2, int(np.linalg.norm(q - p) / pas) + 1)
            for h in e:
                L.append(net(tube(pose(p + (q - p) * np.linspace(0, 1, n)[:, None], h), [r] * n, seg, M[mat]), 26))
    return L


def vitrail(contour, S, mats_, pose, r=.42, cadre="argent", rc=.75, ep=.8, dos=True, sub=0.0, jeu=.30, biseau=.9, pas=4.0, e=(0.0,), fil=None, etire=1.0):
    """Panneau complet : verres, plombs, cadre."""
    C = cellules(contour, S, etire)
    L = [verre(P, mats_[i], pose, ep, jeu, biseau, dos, sub) for i, P in enumerate(C) if P is not None]
    L += plombs(C, pose, r, "plomb", e, pas)
    if cadre:
        K = np.concatenate([np.asarray(contour, float), [contour[0]]])
        K = np.concatenate([p + (q - p) * np.linspace(0, 1, max(2, int(np.linalg.norm(q - p) / 3.5) + 1), endpoint=False)[:, None] for p, q in zip(K, K[1:])] + [K[-1:]])
        L.append(net(tube(pose(K, 0.0), [rc] * len(K), 6, M[cadre]), 24))
        if fil:
            for h in ((1, -1) if dos else (1,)):
                L.append(net(tube(pose(K, h * rc * .9), [rc * .42] * len(K), 4, M[fil]), 24))
    return L


BLANC, OR_, AMBRE, RUBIS, SAPHIR, VERT, ROSE = "v_blanc", "v_or", "v_ambre", "v_rubis", "v_saphir", "v_vert", "v_rose"


def matieres_():
    matieres()
    for n, c, e in ((BLANC, (.600, .520, .370), .17), (OR_, (.760, .420, .070), .22), (AMBRE, (.620, .190, .018), .22), (RUBIS, (.460, .012, .022), .24), (SAPHIR, (.014, .085, .440), .26), (VERT, (.040, .290, .140), .22), (ROSE, (.540, .150, .220), .22)):
        mk(n, c, .16, .05, emis=e, lo=.55, hi=1.55, edge=1.4, scale=.09, ao=4, cavity=.5, bump=.05, genre=None)
        M[n].diffuse_color = (*np.minimum(np.array(c) * 1.2, 1), 1)
    braise_("midi", (1.0, .900, .560))
    acier_("plomb", (.052, .056, .078), rough=.42, hi=2.0)
    acier_("argent", (.500, .520, .580), rough=.24)
    acier_("or_b", (.600, .370, .110), rough=.26)


# ------------------------------------------------------------------ L'arme : crosse a rosace
def crosse():
    L = [poutre([(0, .2, -96), (0, -.3, -46), (0, .2, 0), (0, 0, 60)], [1.35, 1.25, 1.35, 1.6], [1.35, 1.25, 1.35, 1.6], "argent", (1, 0, 0), 2.6, 9, 14, 20)]
    for d in range(2):                                                            # filet d'or torsade sur la hampe
        q = np.linspace(20, 52, 60)
        a = q * .42 + d * PI
        L.append(net(tube(np.stack([np.cos(a) * 1.75, np.sin(a) * 1.75, q], 1), np.interp(q, [20, 23, 49, 52], [.05, .36, .36, .05]), 4, M["or_b"]), 22))
    poignee(L, -19, 18, 1.6, "cuirbl" if "cuirbl" in M else "cuir", "or_b")
    bagues(L, [(-94, 2.0, 2.5), (-58, 1.1, 2.2), (-21, 1.3, 2.5), (20, 1.3, 2.5), (54, 1.5, 2.8)], "or_b")
    L.append(net(pointe([(0, 0, -95), (0, 0, -103), (0, 0, -112)], 1.9, .04, SAPHIR, 7, 6, None, [.8, 1, .03], 10), 10))
    pl = lambda P, e: np.stack([np.full(len(P), float(e)), P[:, 0], P[:, 1]], 1)   # plan de la rosace
    c = np.array((0, 82.0))
    po = lambda a, r: c + np.array((math.sin(a), math.cos(a))) * r

    def secteur(a0, a1, r0, r1, n=4, pointu=0.0):
        t = np.linspace(a0, a1, n)
        ext = [po(a, r1 + pointu * (1 - abs(2 * k / (n - 1) - 1))) for k, a in enumerate(t)]
        return np.array(ext + [po(a, r0) for a in t[::-1]])
    # Coeur, petales, couronne
    cells = []
    for i in range(8):
        a = i * TAU / 8
        P = secteur(a - TAU / 16, a + TAU / 16, 4.4, 9.4, 5, 1.7)
        cells.append((P, OR_ if i % 2 == 0 else BLANC))
        b = a + TAU / 16
        cells.append((np.array([po(b - .001, 9.4), po(b - .25, 12.4), po(b, 13.6), po(b + .25, 12.4)]), RUBIS if i % 2 == 0 else SAPHIR))
    for i in range(16):
        a = (i + .5) * TAU / 16
        cells.append((secteur(a - TAU / 32, a + TAU / 32, 13.9, 17.6, 3), (AMBRE, SAPHIR, RUBIS, SAPHIR, AMBRE, VERT, ROSE, VERT)[i % 8]))
    for P, m_ in cells:
        L.append(verre(P, m_, pl, 1.0, .28, .8, True, 0, .5))
    for i in range(8):                                                            # reseau d'argent
        a = i * TAU / 8
        b = a + TAU / 16
        K = np.array([po(b, 4.2), po(b, 9.4)] + [po(b + s, r) for s, r in ((.13, 11.2), (.25, 12.6), (TAU / 16, 13.4))])
        L.append(net(tube(pl(K, 0), [.55] * 5, 5, M["argent"]), 24))
        K = np.array([po(b, 9.4)] + [po(b - s, r) for s, r in ((.13, 11.2), (.25, 12.6), (TAU / 16, 13.4))])
        L.append(net(tube(pl(K, 0), [.55] * 4, 5, M["argent"]), 24))
        for a_ in (a, b):
            L.append(net(tube(pl(np.array([po(a_, 13.7), po(a_, 17.8)]), 0), [.45, .45], 5, M["argent"]), 24))
        for s in (1, -1):
            L.append(net(H.blob((s * .6, *po(b, 13.7)), (.75, .8, .8), "or_b", sub=1), 20))
    for r, e, m_ in ((4.1, .75, "or_b"), (13.8, .50, "argent"), (18.4, 1.25, "argent")):
        L.append(anneau_((0, *c), (0, 1, 0), (0, 0, 1), r, e, m_, 33, 6))
    for s in (1, -1):
        L.append(anneau_((s * 1.15, *c), (0, 1, 0), (0, 0, 1), 18.4, .42, "or_b", 33, 4))
        L += [net(q, 24) for q in cabochon((s * .4, *c), 3.7, 3.7, "midi", None, (s, 0, 0), 2.2, 12)]
    # Pinacles gothiques
    for a, l, w in ((0, 19, 2.6), (.52, 12, 2.0), (-.52, 12, 2.0), (1.04, 8, 1.6), (-1.04, 8, 1.6)):
        p, d = po(a, 18.6), np.array((math.sin(a), math.cos(a)))
        L += tranche([(0, *p), (0, *(p + d * l * .5)), (0, *(p + d * l))], [(0, w), (.18, w * .55), (.32, w * .95), (1, 0)], [(0, w), (.18, w * .55), (.32, w * .95), (1, 0)], [(0, 1.5), (.3, 1.2), (1, .1)], [(-1, .06, "argent"), (-.3, .9, "or_b"), (0, 1.1, "or_b"), (.3, .9, "argent"), (1, .06, None)], 16, angle=14)
    # Crosse : une grande volute d'argent embrasse la rosace, crochets de feuillage au dos
    A_ = np.radians([180, 200, 225, 255, 285, 315, 345, 372, 398, 420])
    R_ = [17.5, 21.5, 24.5, 26.0, 26.5, 26.5, 26.8, 27.0, 25.4, 22.0]
    C = [(0, 0, 53)] + [(0, *(c + np.array((math.sin(a), math.cos(a))) * r)) for a, r in zip(A_[1:], R_[1:])]
    L += tranche(C, [(0, 1.7), (.3, 2.3), (.7, 1.9), (1, 0)], [(0, 1.7), (.3, 1.7), (.7, 1.5), (1, 0)], [(0, 1.8), (.4, 1.6), (1, .2)], [(-1, .06, "tranchant"), (-.45, .85, "argent"), (-.20, 1.0, "or_b"), (.10, 1.15, "or_b"), (.35, .95, "argent"), (1, .30, None)], 52, angle=20)
    Q = spline(np.array(C, float), 60)
    for i, k in enumerate((14, 21, 28, 35, 42, 49)):
        p, t = Q[k], unit(Q[k + 1] - Q[k - 1])
        n = unit(p - A3(0, *c))
        l = 7.5 - .5 * i
        L += tranche([p + n * 1.0, p + n * l * .55 + t * 1.0, p + n * l * .85 + t * l * .55, p + n * l * .55 + t * l * .85], [(0, 1.6), (.5, 1.2), (1, 0)], [(0, 1.6), (.5, 1.0), (1, 0)], [(0, 1.2), (1, .15)], [(-1, .1, "argent"), (0, 1, "argent"), (1, .1, None)], 12, angle=14)
    for a, m_ in ((-.95, AMBRE), (-1.5, SAPHIR), (-2.05, RUBIS)):                  # gouttes de verre entre la rosace et la volute
        p = po(a, 21.8)
        d = np.array((math.sin(a), math.cos(a)))
        e = np.array((d[1], -d[0]))
        L.append(verre(np.array([p + d * 1.9, p + e * 3.0, p - d * 1.9, p - e * 3.0]), m_, pl, .9, 0, .7, True, 0, .4))
    for s, y in ((1, 9.0), (-1, -8.0)):                                            # arcs-boutants
        L += tranche([(0, 0, 50), (0, s * 4.5, 55), (0, y, 64.5)], [(0, 1.5), (1, .9)], [(0, 1.5), (1, .9)], [(0, 1.4), (1, .9)], [(-1, .2, "argent"), (0, 1, "argent"), (1, .2, None)], 12, angle=16)
    ruban_(L, (0, .8, 50), 26, 1.5, "ivoire" if "ivoire" in M else "bande", None, 1, (.1, .55, -.85))
    ruban_(L, (0, 1.0, 50), 17, 1.2, "ivoire" if "ivoire" in M else "bande", None, 3, (-.2, .85, -.55))
    return L


arme_seule = crosse


# ------------------------------------------------------------------ Les ailes de vitrail
def ailes():
    out = []
    K = [(4, 66), (11, 57), (18, 44), (22.5, 28), (23, 12), (20.0, 5), (21.5, -8), (17.5, -20), (14.5, -24), (14.0, -36), (8, -50), (2, -64), (-2.5, -48), (-8, -33), (-13, -14), (-16, 6), (-16.5, 24), (-12, 42), (-4, 56)]
    r0 = np.array((3.0, 24.0))
    S, m_ = [tuple(r0)], [BLANC]
    for i in range(8):                                                            # une rosace dans l'aile
        a = (i + .5) * TAU / 8
        S.append(tuple(r0 + np.array((math.sin(a), math.cos(a))) * 7.6))
        m_.append(OR_ if i % 2 else BLANC)
    for i in range(12):
        a = i * TAU / 12
        S.append(tuple(r0 + np.array((math.sin(a) * 15.6, math.cos(a) * 15.2))))
        m_.append((SAPHIR, OR_, RUBIS, BLANC)[i % 4])
    for i, v in enumerate((3, -6.5, -16, -25.5, -35, -45)):                        # rangs de plumes en chevrons
        k = 1 - .10 * i
        S += [(3.5 - .4 * i, v + 1.5), (12.0 * k + 1, v - 3.0), (-6.5 * k, v - 2.5), (20 * k, v - 5.5), (-14 * k, v - 5.5)]
        m_ += [BLANC, (OR_, BLANC, AMBRE)[i % 3], (BLANC, OR_, BLANC)[i % 3], (AMBRE, RUBIS, SAPHIR)[i % 3], (ROSE, SAPHIR, AMBRE)[i % 3]]
    S += [(4, 47), (10.5, 48), (-3.5, 47), (4, 57), (1.5, -58)]
    m_ += [BLANC, OR_, SAPHIR, OR_, OR_]
    for s in (1, -1):
        C = A3(s * 35.0, 21.0, 140.0)
        U, N = unit(A3(s * .90, .46, -.06)), unit(A3(-s * .44, .88, -.05))
        V = unit(A3(s * .27, .05, .96))
        V = unit(V - U * (V @ U))
        N = np.cross(U, V) * s

        def pose(P, e):
            P = np.asarray(P, float)
            u, v = P[:, 0], P[:, 1]
            return C + np.outer(u, U) + np.outer(v, V) + np.outer(e + .0052 * u ** 2 + .0016 * (v - 10) ** 2, N)
        L = vitrail(K, S, m_, pose, .50, "argent", 1.05, 1.0, True, 0, .34, 1.0, 7.0, (0.0,), "or_b")
        a = np.linspace(0, TAU, 25)                                               # rosace cerclee d'argent
        L.append(net(tube(pose(r0 + np.stack([np.sin(a), np.cos(a)], 1) * 11.6, 0), [.85] * 25, 5, M["argent"]), 24))
        L.append(net(tube(pose(r0 + np.stack([np.sin(a), np.cos(a)], 1) * 3.6, 0), [.65] * 25, 5, M["or_b"]), 24))
        for (u, v, q, x, m2) in ((-20.5, 43, 4.2, .5, OR_), (-22.5, -20, 3.6, -.4, SAPHIR), (27.0, -20, 3.4, .3, RUBIS), (9.5, -66, 3.2, .1, AMBRE), (17, 63, 3.0, .7, BLANC)):          # eclats qui flottent autour
            t = np.array([(0, 1.9), (.95, .1), (.15, -1.5), (-.85, -.1)]) * q
            t = np.stack([t[:, 0] * math.cos(x) + t[:, 1] * math.sin(x), -t[:, 0] * math.sin(x) + t[:, 1] * math.cos(x)], 1) + (u, v)
            L.append(verre(t, m2, pose, .8, 0, .8, True, 0, .4))
            L += plombs([t], pose, .34, "or_b")
        out += L
    return tags(out, "chest")


# ------------------------------------------------------------------ Le champion
def coiffure(v):
    T = [tag(tailler(crane_cheveux(v, ROUX * .9, 7.6, 1.8, -7.6, .8, .4, 5.0, gonfle=.7), 2.4, .85), "head")]
    cap = v.nu - 1.0
    r = np.random.default_rng(5)
    a = np.linspace(0, TAU, 90)                                                 # la tresse en couronne
    D_ = np.stack([np.sin(a) * .98, -np.cos(a) * .92 + .05, .62 + .16 * np.cos(a)], 1)
    P = np.array([sur_crane(v, cap, [tuple(d), tuple(d * 1.01)], 1.1, 1.1, n=2)[0] for d in D_])
    P = np.stack([flou(P[:, i:i + 1], 2.5, 0, True)[:, 0] for i in range(3)], 1)
    P[-1] = P[0]
    tg = unit(np.gradient(P, axis=0))
    n_ = unit(P - (E0 + A3(0, 1.7, 1.5)))
    b_ = np.cross(tg, n_)
    for d in range(3):
        q = a * 9 + d * TAU / 3
        X = P + b_ * (np.cos(q) * 1.75)[:, None] + n_ * (np.sin(q * 2) * .75)[:, None]
        T.append(tag(tailler(meche3(X, 1.75, ROUX * (1.0 + .18 * d), CUIVRE * .75, 108, (1, 1, 1, 1, 1), .72, axe=tuple(E0 + A3(0, 1.7, 0))), 1.5, .6, 18), "head"))
    for i in range(11):                                                         # nuque relevee, chignon bas
        x = (i - 5) / 5
        X = sur_crane(v, cap, [(x * .95, .55, -.55), (x * .75, .85, -.15), (x * .35, 1.0, .25)], .2, 1.2, n=8)
        T.append(tag(meche4(X, 2.0, ROUX * r.uniform(.8, 1.5), CUIVRE * .6, 8, (.4, 1, 1, .8, .1)), "head"))
    for s, x0, x1, x2, l, w_ in ((1, 2.4, 7.5, 8.9, 12.0, 1.15), (1, 3.8, 8.0, 9.2, 7.0, .9), (-1, .2, 5.4, 7.8, 8.5, 1.25), (-1, 2.8, 7.4, 8.9, 13.5, .95)):              # meches echappees autour du visage
        X = [E0 + (s * x0, -7.2, 8.4), E0 + (s * x1, -7.6, 5.6), E0 + (s * x2, -6.4, 0), E0 + (s * (x2 + .5), -6.6, -l * .55), E0 + (s * (x2 - .9), -7.6, -l)]
        T.append(tag(meche4(X, w_, ROUX * r.uniform(1.0, 1.5), CUIVRE, 12, (.4, 1, 1, .7, .03), vrille=s * .5), "head"))
    for i in range(9):                                                          # petits frisottis au sommet et aux tempes
        a_ = -1.9 + i * .47
        d = A3(math.sin(a_) * .8, -math.cos(a_) * .7, .95)
        q = sur_crane(v, cap, [tuple(d), tuple(d * (1.2, 1.2, .9))], 1.0, 2.4, n=3)
        e = q[-1]
        T.append(tag(meche4(np.vstack([q, [e + d * (2.4, 2.4, 1.0) + r.normal(0, .6, 3), e + d * (4.5, 4.5, .2) + r.normal(0, .9, 3)]]), .75, ROUX * r.uniform(1.0, 1.7), CUIVRE, 8, (.5, 1, .8, .5, .03)), "head"))
    p = E0 + A3(-8.9, 3.0, 3.6)                                                  # crayon de verrier derriere l'oreille
    T.append(tag(net(tube([p + (.4, 7.5, 2.6), p + (0, 0, 0), p + (.6, -8.5, -2.6)], [.42, .42, .42], 6, M["v_or"]), 20), "head"))
    T.append(tag(net(pointe([p + (.6, -8.5, -2.6), p + (.75, -10.6, -3.3)], .42, .03, "plomb", 3, 6), 20), "head"))
    for s in (1, -1):                                                           # pendants : une larme de verre
        q = E0 + (s * 8.0, 1.8, -3.2)
        T += tags([net(tube([q, q + (0, 0, -1.6)], .16, 4, M["or_b"]), 20), net(pointe([q + (0, 0, -1.4), q + (0, 0, -3.4), q + (0, 0, -5.0)], .95, .04, SAPHIR if s > 0 else RUBIS, 6, 6, None, [.1, 1, .05], 10), 10)], "head")
    return T


def champion11():
    reset()
    rig("Quinn")
    mats3(ivoire=S_((.780, .665, .470)), creme=S_((.860, .800, .690)), cuirbl=CUIR_((.880, .840, .760)), cuirb=CUIR_((.170, .085, .045)), doubl=S_((.045, .085, .260)), lin=S_((.300, .250, .190)), sable=S_((.420, .330, .210)), laiton=LAITON_((.560, .350, .110)), eclat=GLOW_((1, 1, 1)))
    matieres_()
    brode("ivoire", "feuilles", 8.5, (.800, .620, .330), (2.2, 15.0), .3, .9, 5.0)
    brode("creme", "asanoha", 5.0, (.760, .560, .270), None, .1, .45)
    M["crin"].diffuse_color = (.5, .16, .05, 1)
    bd.PLANS.clear()
    bd.PLANS.update(ivoire=5.5, creme=6.0, cuirbl=5.5, cuirb=4.5, lin=6.0)
    o = []
    k = Chair(o, "femme", {"chest": .98, "neck": .97, "spine": .96, "upper": .98, "fore": 1.0, "mi": 1.0, "thigh": 1.0, "shin": 1.0})
    v, T = tete4(k, TEINT, dict(menton=(0, .30, 1.0), menton2=(-.65, .2, .95), angle=(-.60, 0, .75), arcade=(0, .60, .30), racine=(0, .30, 0), nez=(0, .55, .80), base_nez=(0, .30, .60), aile=(-.25, .20, .50), pommette=(.15, -.25, .15), joue=(.25, -.30, .25), bouche=(-.05, 0, .60), levre=(0, -.25, .60), front=(0, -.25, .1), coin_ext=(.18, 0, .16)), 14000, 1.03,
                 iris=(.330, .420, .130), sourcil=ROUX * .75, levres=(.560, .165, .130), fard=(.460, .190, .080), cils=True, fronce=.12, epais=.72, taches=170,
                 marques=[([(4.5, -3.9), (5.0, -4.9), (4.7, -5.6)], [.04, .30, .05], (.150, .140, .160), .55, False, 0), ([(-3.6, 6.4), (-2.4, 6.9), (-1.0, 6.7)], [.05, .22, .05], (.150, .140, .160), .40, False, 0)])
    T += coiffure(v)
    log("tete")
    tv, D = k.vt, k.T
    o.append(chair_(k, TRONC, lambda p: (p[:, 2] > 134) & (p[:, 2] < 151), TEINT, "gorge", .7))
    # Corsage d'ivoire, encolure carree, petit col droit
    corsage(k, D, lambda a: 142.5 - 5.0 * np.exp(-(a / .55) ** 6) + 3.0 * sstep(1.2, 1.9, np.abs(a)), lambda a: 116.0 + 0 * a, "creme", "or_b", .5, .45, 0, .1, (.5, .28), .55, lisse=.8)
    for s in (1, -1):                                                           # bretelles de cuir blanc croisees
        P = np.concatenate([tv.onto(D, [(s * 8.0, 0, 119), (s * 8.4, 0, 128), (s * 8.6, 0, 136), (s * 9.4, 0, 143)], (0, -1, 0), 1.5), [(s * 10.0, .5, 149.0), (s * 8.0, 8.5, 146), (s * 1.0, 11.0, 134), (-s * 6.5, 9.0, 121)]])
        o.append(ruban(P, 1.9, "cuirbl", "or_b", (1, 0, 0), "auto", 0, .55, .38, 36, dehors=(0, 0, 130)))
        o += tags(cabochon(tuple(tv.onto(D, [(s * 8.5, 0, 131.5)], (0, -1, 0), 2.4)[0]), 1.3, 1.3, OR_, "argent", (0, -1, .1), .6, 9, .45), "chest")
    o += tags([net(q, 24) for q in cabochon((0, -11.6, 147.0), 1.7, 2.1, "midi", "or_b", (0, -1, .25), .8, 10, .55)], "neck")
    o.append(tag(col_montant(146.4, 152.2, 8.2, 6.7, "cuirbl", "or_b", .9, .0, bord=.45, ep=.5), "neck"))
    # Corset de vitrail : verres sertis de plomb qui font le tour de la taille
    R0 = 11.5
    th, zz = np.linspace(-PI, PI, 97), np.linspace(96, 130, 40)
    Gc = enroule(tv, D, (0, -1.2, 70), (0, -1.2, 160), th[None], (zz[:, None] - 70) / 90, 1.0, 32, 1.4, True)

    def taille(P, e):
        P = np.asarray(P, float)
        q = bil(Gc, (P[:, 0] / R0 + PI) / TAU, (P[:, 1] - 96) / 34)
        d = unit(q * (1, 1, 0) + (0, 1.2, 0))
        return q + d * np.asarray(e, float)
    U_ = np.linspace(-PI * R0 + .8, PI * R0 - .8, 45)
    haut = lambda u: 121.5 - 4.5 * np.exp(-(u / 3.2) ** 2) + 2.6 * np.exp(-((np.abs(u) - 7.5) / 4.5) ** 2)
    bas = lambda u: 103.5 - 6.5 * np.exp(-(u / 4.5) ** 2) + 1.5 * np.exp(-((np.abs(u) - 13) / 5) ** 2)
    K = np.concatenate([np.stack([U_, haut(U_)], 1), np.stack([U_, bas(U_)], 1)[::-1]])
    S, m_ = [], []
    nb, dv = 13, 4.3                                                            # losanges plombes, comme aux fenetres des cathedrales
    du = TAU * R0 / nb
    for j_ in range(8):
        for i in range(-7, 8):
            u, z = (i + .5 * (j_ % 2)) * du, 95.5 + j_ * dv
            if abs(u) > PI * R0 + 1:
                continue
            S.append((u, z))
            c_ = abs(i + .5 * (j_ % 2))
            m_.append((BLANC, OR_)[j_ // 2 % 2] if c_ < .6 else (SAPHIR, OR_, BLANC, RUBIS, OR_, SAPHIR, BLANC, AMBRE)[int(2 * c_ + 3 * (j_ // 2)) % 8])
    o += tags(vitrail(K, S, m_, taille, .42, "argent", .72, .62, False, 2.6, .26, .7, 3.0, (.25,), "or_b", (du / 2) / dv), "belly")
    for z in np.linspace(106, 121, 5):                                          # lacage du dos
        for s in (1, -1):
            a = taille(np.array([(s * (PI * R0 - 2.2), z), (s * (PI * R0 - .1), z + 1.6)]), 1.4)
            o.append(tag(net(tube(a, .36, 5, M["cuirb"]), 22), "belly"))
    # Epaulieres : lames de vitrail en ecailles, trois a gauche, deux a droite
    for c_, n, k_ in (("l", 3, 1.0), ("r", 2, .82)):
        Se = k.a + A3(-1.2, 0, 1.2)
        for i in range(n):
            def dome(P, e, i=i, k_=k_):
                P = np.asarray(P, float)
                x, q = P[:, 0] / (9.0 * k_), P[:, 1] + i * 5.6 * k_ - 4.5
                rr = 9.6 * k_ + 1.5 - i * .75 + .20 * P[:, 1] + np.asarray(e, float)
                kq = np.clip(q, 0, 99)
                return Se + np.outer(q, unit(A3(.80, 0, -.60))) + np.outer(np.sin(x) * rr, (0, 1.0, 0)) + np.outer(np.cos(x) * rr - 3.2 - .035 * kq ** 2 * .3, unit(A3(.60, 0, .80)))
            u = np.linspace(-1, 1, 11)
            w_ = (11.0 - i * .8) * k_
            K = np.concatenate([np.stack([u * w_, 0 * u - 1.0 + 1.0 * u * u], 1), np.stack([u * w_, 7.0 * k_ + 2.8 * k_ * (1 - np.abs(u) ** 1.4)], 1)[::-1]])
            nb = 7
            S = [((j_ - 3) / 3.3 * w_, (4.2 - .3 * abs(j_ - 3)) * k_ + (.9 if j_ % 2 else -.9)) for j_ in range(nb)] + [((j_ - 2.5) / 3.3 * w_, .6 * k_) for j_ in (1, 4)] + [(0, 8.6 * k_)]
            pal = [(SAPHIR, BLANC, RUBIS, OR_, RUBIS, BLANC, SAPHIR, OR_, OR_, BLANC), (OR_, RUBIS, BLANC, SAPHIR, BLANC, RUBIS, OR_, BLANC, BLANC, OR_), (SAPHIR, BLANC, OR_, RUBIS, OR_, BLANC, SAPHIR, OR_, OR_, BLANC)][i]
            for q in vitrail(K, S, pal, dome, .42, "argent", .72, .75, True, 3.2, .26, .8, 3.0, (.3,), "or_b"):
                k.membre(q, "pad_l", c_)
    # Manches d'ivoire bouffantes, resserrees au coude ; gants de cuir blanc
    k.membre(fourreau(k.b + (k.c - k.b) * .18, k.a, (0, .98), ([0, .10, .30, .62, .85, 1], [5.0, 6.4, 7.6, 7.4, 6.6, 5.6]), "ivoire", None, 7, .65, 24, 48, fronce=((.10, .06, 50, .6), (.60, .12, 30, .5)), seed=5, nv=22), "auto")
    k.membre(fourreau(k.c, k.b, (.70, .94), ([.70, .80, .94], [5.3, 5.5, 5.9]), "or_b" if False else "cuirbl", "or_b", 0, 0, 8, 34, .6, .6, (1, 1), nv=5), "lowerarm_l")
    o.append(chair_(k, AVANT, None, TEINT, "bras", .6))
    o.append(main_(k, -1, "chair", TEINT))
    o.append(main_(k, 1, "cuirbl", None, .22, .42))                              # gant de verrier a gauche, manchette evasee
    k.membre(fourreau(k.c, k.b, (-.02, .66), ([-.02, .10, .40, .66], [4.3, 4.6, 6.0, 7.6]), "cuirbl", "or_b", 3, .35, 16, 40, .6, .8, (1, 1), dos=True, seed=8, nv=12), "lowerarm_l", "l")
    for t in (.22, .44):
        r_ = float(np.interp(t, [.10, .40, .66], [4.6, 6.0, 7.6])) + .7
        k.membre(fourreau(k.c, k.b, (t - .03, t + .03), ([0, 1], [r_, r_]), "cuirb", "or_b", 0, 0, 4, 32, .5, .28, (1, 1), nv=3), "lowerarm_l", "l")
    for q in bandage(k.vb, k.A, k.c, k.b, .04, .44, 5, 1.5, "creme", .5, 3):     # bandes a droite : les coupures du metier
        k.membre(q, "lowerarm_l", "r")
    # Robe : jupe fendue d'ivoire, jupon, tablier de cuir blanc plein de taches et d'outils
    ch = lambda a: 2.0 * np.sin(a * 3 + 1) + 1.2 * np.sin(a * 7)
    o.append(jupe([(11.5, 106), (16.2, 94), (19.5, 74), (24.5, 46), (29.5, 17)], 10, 2.3, "ivoire", "or_b", 1.75, .0, .86, -1.4, 3, 1.3, 1.0, 22, 110, "doubl", (.75, .35), ch, .42, nv=20, nu=92))
    vague = lambda P: .42 * np.clip((106 - np.atleast_2d(P)[:, 2]) / 89, 0, 1) ** 1.4      # etole du dos : cuir blanc et chapelet de losanges de verre
    ys = lambda z, x: -1.4 + .86 * np.sqrt(np.maximum(np.interp(-z, [-106, -94, -74, -46, -17], [11.5, 16.2, 19.5, 24.5, 29.5]) ** 2 - x ** 2, 1)) + 2.4 * np.clip((106 - z) / 89, 0, 1) ** 1.15 + 1.4

    def etole(u, w):
        x = (u * 2 - 1) * (6.0 + 5.0 * w)
        z = 101 - 70 * w - 9.0 * (1 - np.abs(u * 2 - 1)) * w ** 2
        return x, ys(z, x), z
    o.append(pan(etole, "cuirbl", "or_b", 26, 13, .8, .9, (0, -40, 60), "skirt", vague, (0, 1, 1, 1), None, (.8, .35), 12, 22))
    for i, (z, s_) in enumerate(((90, .8), (77, .95), (63, 1.1), (48, 1.25), (33, 1.4))):
        ps = lambda P, e, z=z: np.stack([P[:, 0], ys(z + P[:, 1], P[:, 0]) + 1.1 + np.asarray(e, float), z + P[:, 1]], 1)
        K = np.array([(0, 6.2), (3.4, 0), (0, -6.2), (-3.4, 0)]) * s_
        o += [tag(q, "skirt", vague) for q in vitrail(K, [(0, 0), (0, 4.6 * s_), (0, -4.6 * s_), (2.6 * s_, 0), (-2.6 * s_, 0)], [(OR_, BLANC)[i % 2], (SAPHIR, RUBIS)[i % 2], (RUBIS, SAPHIR)[i % 2], (BLANC, OR_)[i % 2], (BLANC, OR_)[i % 2]], ps, .36, "or_b", .6, .7, False, 0, .25, .6)]
    ch2 = dechire(16, 5, (0, 1.6), 1)
    f = lambda u, w: ((u * 2 - 1) * (10.5 + 5.5 * w), -12.6 - 4.2 * np.clip(w * 5, 0, 1) - 5.2 * w + 5.4 * np.abs(u * 2 - 1) ** 2 * (1 - .4 * w) + .9 * pli(u * TAU * 2.2 + 1) * w, 103.5 - 63 * w + 7.0 * np.abs(u * 2 - 1) ** 3 * w + .6 * ch2(u) * w ** 3)
    o.append(pan(f, "cuirbl", "or_b", 26, 27, .7, .9, (0, 40, 80), "skirt", .30, (0, 1, 1, 1), "doubl", (.8, .35)))
    f3 = lambda u, w: ((u * 2 - 1) * 7.0 - 1.0, -18.9 - 3.6 * w + 1.8 * np.abs(u * 2 - 1) ** 2 - 1.1 * (1 - (u * 2 - 1) ** 2), 84.5 - 14 * w)
    o.append(pan(f3, "cuirbl", "cuirb", 10, 15, .6, .7, (0, 40, 80), "skirt", .13, (1, 1, 1, 1), None, (.5, .3)))
    for x, l, m2 in ((-6.0, 6.4, "laiton"), (-3.6, 8.4, "plomb"), (-1.4, 6.0, "cuirb"), (1.0, 7.6, RUBIS), (3.4, 6.2, SAPHIR)):          # molette, pince, plombs, chutes de verre
        a, b = A3(x, -20.6, 80), A3(x + .5, -21.0, 84 + l)
        if m2 in (RUBIS, SAPHIR):
            pl = lambda P, e, x=x, l=l: np.stack([x + P[:, 0], np.full(len(P), -20.8 - float(e)), 81 + P[:, 1]], 1)
            o += tags([verre(np.array([(-1.2, 0), (1.3, 0), (1.6, l * .9), (.2, l + 3.0), (-1.4, l * .7)]), m2, pl, .45, 0, .5, True, 0, .2)], "skirt", .10)
        else:
            o.append(tag(net(tube([a, (a + b) / 2, b, b + (.1, 0, 1.4)], [.62, .55, .62, .9], 6, M[m2]), 22), "skirt", .10))
    # Ceinture d'outils : rouleau de plomb, sacoche d'eclats, fer a souder
    o.append(bague(tv, D, 98.0, 2.1, 3.6, -1.0, "cuirb", "or_b", 2.6, .8, t="pelvis", bord=.38))
    p = tv.onto(D, [(-2.5, 0, 96.0)], (0, -1, 0), 4.4)[0]
    o += tags(boucle4(p, (0, -1, 0), (1, 0, 0), 3.0, 2.8, "or_b", .48), "pelvis")
    for i in range(4):
        r_ = 5.2 - .5 * i
        a = np.linspace(0, TAU, 21)
        c = A3(18.8 + .5 * i, -1.0, 88.0)
        o.append(tag(net(tube(c + np.stack([.35 * np.sin(a * 3 + i), np.cos(a) * r_, np.sin(a) * r_], 1), .52, 5, M["plomb"]), 24), "pelvis"))
    o.append(tag(poutre([(17.6, -1.0, 97), (20.4, -1.0, 95.5), (20.4, -1.0, 91)], [1.5], [.5], "cuirb", (0, 1, 0), 4, 8, 6, 22), "pelvis"))
    for q in (poutre([(0, 0, -4.6), (0, 0, 4.2)], [4.2, 4.6], [2.7, 2.9], "cuirbl", (0, 1, 0), 3.4, 12, 4, 20), poutre([(0, -.3, -.2), (0, -.3, 1.8)], [4.8], [3.2], "cuirb", (0, 1, 0), 3.4, 12, 3, 20)):
        o.append(tag(place(tailler(q, 2.8, .5), (-17.6, -4.5, 88.5), (0, 0, 72)), "pelvis"))
    for i, (y, z, l, m2) in enumerate(((-7.6, 92, 7.0, AMBRE), (-5.4, 92, 9.0, SAPHIR), (-3.0, 92, 6.6, RUBIS), (-1.2, 92, 8.0, VERT))):
        pl = lambda P, e, y=y: np.stack([np.full(len(P), -17.8 - .4 * (i % 2) + float(e)), y + P[:, 0], 91 + P[:, 1]], 1)
        o += tags([verre(np.array([(-1.5, 0), (1.4, 0), (1.8, l * .8), (-.3, l + 1.0)]), m2, pl, .45, 0, .5, True, 0, .2)], "pelvis")
    o += tags([net(tube([(9.0, 13.2, 104), (15.5, 11.5, 92)], [.75, .9], 7, M["bois"]), 22), net(tube([(15.5, 11.5, 92), (19.0, 10.6, 85.5)], [.5, .5], 6, M["plomb"]), 22), poutre([(19.0, 10.6, 86), (20.6, 10.2, 82.5)], [1.3, .9], [1.0, .5], "laiton", (0, 1, 0), 4, 8, 3, 20)], "pelvis")
    # Jambes : chausses de lin, bottines lacees
    k.membre(fourreau(k.g + (0, 0, -12), k.h + (.4, 0, 0), (0, 1), ([0, .12, .30, .62, 1], [5.4, 6.2, 7.0, 8.6, 9.4]), "lin", None, 3, .35, 24, 44, fronce=((.16, .08, 46, .5),), seed=3, nv=20))
    F = chausse(k, "cuirbl", "cuirb", 37, pointe_=1.05)
    k.membre(tailler(plaque(k.vj, F, .1, .75, np.maximum(k.vj.Y + 11.0 + .30 * k.vj.Z, 1.2 - k.vj.Z), "cuirb", 1000, .3), 2.8, .8), "foot_l")
    for z in (12, 16, 20, 24, 28, 32):                                          # lacets
        P = k.vj.onto(F, [(k.g[0] * (z / 50) + k.p[0] * (1 - z / 50) + s * 1.9, 0, z + 1.2 * s * (-1) ** (z // 4)) for s in (-1, 0, 1)], (0, -1, 0), .8)
        k.membre(net(tube(P, .30, 5, M["cuirb"]), 22), "calf_l")
        k.membre(net(H.blob(tuple(P[0]), (.45, .45, .45), "or_b", sub=1), 20), "calf_l")
        k.membre(net(H.blob(tuple(P[2]), (.45, .45, .45), "or_b", sub=1), 20), "calf_l")
    sangles_nettes(k, F, (36,), "cuirb", "or_b", 1.0)
    o += ailes()
    o += [to_hand(q, -1) for q in crosse()]
    log("corps")
    return o, T


if __name__ == "__main__":
    principal2(globals())
