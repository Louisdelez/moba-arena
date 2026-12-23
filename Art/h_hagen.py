"""Hagen, le Bourreau Repenti : colosse de Hautegarde, tablier brique, cagoule rabattue, hache ebrechee (voir CHAMPIONS_60.md, 60).

Lancer : pool.ps1 'h_hagen:croquis60' | 'h_hagen:champion60' | 'h_hagen:arme60'
Les outils du debut (tirets, tatoue, epauliere_, crane_rase...) servent aussi a h_bodil, h_anatole, h_jinpa et h_esteban.
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from lot10 import *
from h_hilda import chair_ as chairm_
from h_hilda import image_motif, mailles, repere_etoffe, repere_membre, toison, trace_peau, tresse, xy

brancher(sys.modules[__name__])


# ------------------------------------------------------------------ Outils communs a mes cinq champions
def taches(nom="taches", seed=3, res=512, f=6, lo=.05, hi=.75):
    """Grandes salissures douces qui se repetent sans couture : evite les matieres d'une seule couleur."""
    y, x, _ = xy(res)
    g = np.random.default_rng(seed)
    h = 0
    for _ in range(26):
        a, b = g.integers(-f, f + 1, 2)
        if a or b:
            h = h + np.sin(TAU * (a * x + b * y) + g.uniform(0, TAU)) / (.6 + math.hypot(a, b)) ** .8
    return image_motif(nom, sstep(lo, hi, h / h.std() * .5))


def entailles(res=512):
    """Comptes graves : quatre batons et une barre, repetes."""
    y, x, aa = xy(res)
    A, g = np.zeros_like(x), np.random.default_rng(4)

    def seg_(x0, y0, x1, y1, r):
        t = np.clip(((x - x0) * (x1 - x0) + (y - y0) * (y1 - y0)) / ((x1 - x0) ** 2 + (y1 - y0) ** 2), 0, 1)
        return np.clip(.5 - (np.hypot(x - x0 - t * (x1 - x0), y - y0 - t * (y1 - y0)) - r * (1 - .5 * t)) / (aa * 1.5), 0, 1)
    for j_ in range(3):
        for i in range(2):
            cx, cy = .27 + .5 * i + .04 * g.normal(), .17 + .333 * j_
            for q in range(4):
                A = np.maximum(A, seg_(cx - .13 + q * .075 + .01 * g.normal(), cy + .10, cx - .13 + q * .075 + .012 * g.normal(), cy - .10, .013))
            A = np.maximum(A, seg_(cx - .18, cy - .05, cx + .15, cy + .06, .012))
    return image_motif("entailles", A)


def tirets(P, N, mat, pas=1.7, l=1.0, w=.17, h=.16, t="chest", wave=0.0, biais=0.0, n=160):
    """Points de couture : petits tirets poses le long d'un trajet. N : normale (vecteur ou fonction du point)."""
    P = spline(np.asarray(P, float), n)
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    V, F = [], []
    m = max(1, int(L[-1] / pas))
    T = unit(np.gradient(P, axis=0))
    for i in range(m):
        s = (i + .5) / m * L[-1]
        c, d = (np.array([np.interp(s, L, Q[:, k]) for k in range(3)]) for Q in (P, T))
        q = unit(np.asarray(N(c) if callable(N) else N, float))
        q = unit(q - d * (q @ d))
        e = np.cross(d, q)
        d, e = d * math.cos(biais) + e * math.sin(biais), e * math.cos(biais) - d * math.sin(biais)
        o0 = len(V)
        V += [c + d * a * l / 2 + e * b * w + q * z for z in (-.1, h) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        F += [tuple(o0 + k for k in f) for f in ((4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]
    o = mesh("tirets", V, F, M[mat])
    return tag(net(o, 20), t, wave) if wave else tag(net(o, 20), t)


def rayon_(p, y=-1.0):
    """Direction qui s'eloigne de l'axe du corps."""
    return unit(A3(p[0], p[1] - y, 0))


def tatoue(q, a, b, nom, dessin, coupe=PI, tour=0.0):
    """Peint une image sur la peau d'un membre : x = angle autour de l'axe (-9..9), z = position de a vers b (12.5 .. -13.5)."""
    t = visages_.Toile(1024)
    dessin(t)
    vis = t.image("tat_" + nom)
    t.C, t.A = np.zeros_like(t.C), np.ones_like(t.A)
    M["chair_" + nom] = peau4("chair_" + nom, vis, t.image("tat_m_" + nom))
    P = getV(q)
    a, b = np.asarray(a, float), np.asarray(b, float)
    d, f, l = repere(a, b)
    X = P - a
    s = X @ d / np.linalg.norm(b - a)
    X = X - (X @ d)[:, None] * d
    th = (np.arctan2(X @ l, X @ f) - tour + PI) % TAU - PI
    W = np.stack([th / PI * 9, 12.5 - 26 * s, sstep(PI, PI - .25, np.abs(th)) * (s > -.02) * (s < 1.02)], 1)
    at = q.data.attributes.new("vis", "FLOAT_VECTOR", "POINT")
    at.data.foreach_set("vector", W.astype(np.float32).ravel())
    q.data.materials.clear()
    q.data.materials.append(M["chair_" + nom])
    return q


import visages as visages_


def crane_rase(o, c, k_=.55, front=7.6, tempe=2.6, nuque=-5.5, freq=0.0):
    """Ombre d'un crane rase : la peau se grise sous la ligne des cheveux."""
    P, C = getV(o) - E0, get_col(o, "peint").copy()
    th = np.degrees(np.arctan2(np.abs(P[:, 0]), -(P[:, 1] + .5)))
    zl = np.interp(th, [0, 14, 34, 50, 66, 80, 94, 112, 142, 180], [front - .4, front, front + .4, front - .8, (front + tempe) / 2, tempe, tempe - 1.4, -1.0, (nuque - 1) / 2 - 1, nuque])
    k = sstep(-.5, .7, P[:, 2] - zl) * (np.abs(P[:, 0]) < 7.9)
    C[:, :3] = melange(C[:, :3], np.asarray(c, float), k * k_)
    set_col(o, "peint", C.astype(np.float32))
    return o


def epauliere_(k, cote, n, h, mat, trim, prem=None, sc=1.3, haut=8.6, s0=-8.0, pt=1.6, ouv=1.18, ep=1.0, bord=1.1, fil=(.7, .4), S=None, bas_=None):
    """Lames d'epaule qui se recouvrent, du cou vers le bras. Rend f(u, s, e) pour y poser des rivets."""
    S = k.a + A3(3.4, 0, 2.6) if S is None else A3(*S)
    dd, nn_ = unit(A3(.66, 0, -.76)), unit(A3(.76, 0, .66))

    def f(u, s, e):
        a_ = (u * 2 - 1) * ouv
        R, x = 11.8 * sc, s * sc / 1.55 * 1.3
        so = 1.0 + e + .0075 * np.maximum(x, 0) ** 2 - .060 * np.clip(5 - x, 0, 20) ** 1.7
        P = S + dd * np.asarray(x)[..., None] * np.ones(3) + nn_ * (R * np.cos(a_) - R + haut + so)[..., None]
        return P[..., 0], P[..., 1] + np.sin(a_) * R, P[..., 2]
    for q in rangs(f, n, h, mat, trim, tuple(S - nn_ * 12 + dd * 8), pt, 1.6, 1.6, s0, ep, bord, prem=prem, bas_=bas_, fil=fil):
        k.membre(q, "pad_l", cote)
    return (lambda u, s, e: np.array([float(x) for x in f(np.array(float(u)), np.array(float(s)), e)])), S, nn_


def menotte(k, cote, mat, trim, t=.10, h=.060, off=1.0, ep=1.2, bord=.5):
    """Bracelet de fer rive autour du poignet."""
    TH = np.linspace(-PI, PI, 24, endpoint=False)[None]
    G = enroule(k.vb, k.A, k.c, k.b, TH, t + h * np.linspace(1, -1, 5)[:, None], off, 18, 1.0, True)
    G = G.mean(1, keepdims=True) + unit(G - G.mean(1, keepdims=True)) * np.linalg.norm(G - G.mean(1, keepdims=True), axis=2, keepdims=True).mean() * 1.04
    k.membre(coque(G, mat, trim, tuple(k.c + (k.b - k.c) * t), ep, bord, .3, .2, -.6, 24, 4, True, (1, 1, 0, 0), angle=24), "lowerarm_l", cote)


def cuir_plat(k, D, z0, z1, a0, a1, mat, trim, off=1.6, n=16, m=34, bord=.9, ep=.8, fil=(.7, .3), t="chest", haut=None, lisse=1.8, ax=-1.0, centre=0.0):
    """Plaque souple posee sur le tronc : demi-angles a0 (haut) et a1 (bas)."""
    w, u = np.linspace(0, 1, n)[:, None], np.linspace(-1, 1, m)[None]
    Z = z0 + (z1 - z0) * w + (haut(u, w) if haut else 0)
    a = a0(w) if callable(a0) else a0 + (a1 - a0) * w
    G = enroule(k.vt, D, (0, ax, 70), (0, ax, 170), centre + u * a, (Z - 70) / 100, off, 34, lisse)
    return tag(coque(G, mat, trim, (0, ax, (z0 + z1) / 2), ep, bord, .26, .16, -.5, m - 4, n, False, (1, 1, 1, 1), fil=fil, angle=22), t), G


# ------------------------------------------------------------------ Hagen
TEINT = (.560, .335, .235)
GRISON, ROUILLE = A3(.105, .068, .052), A3(.500, .430, .385)
SQUELETTE = "Manny"


def matieres_():
    matieres()
    acier_("fer_h", (.075, .072, .086), rough=.40, lo=.50, hi=2.0, edge=2.2, bump=.10, scale=.06)
    acier_("fer_c", (.260, .262, .300), rough=.32, lo=.60, hi=1.7)
    braise_("brique", (.92, .085, .030))
    braise_("brique2", (1.0, .42, .20))
    M["brique"].diffuse_color, M["brique2"].diffuse_color = (.9, .16, .08, 1), (1, .55, .35, 1)


def hache_sentence():
    """Hache de bourreau : grand fer noir ebreche, breche incandescente, comptes graves, crochet au dos."""
    L = [poutre([(0, .5, -62), (0, -.6, -18), (0, .5, 30), (0, 0, 112)], [1.9, 1.8, 1.8, 2.1], [2.3, 2.1, 2.2, 2.6], "bois", (1, 0, 0), 2.6, 9, 20, 20)]
    poignee(L, -24, 18, 2.1, "tabb" if "tabb" in M else "cuir", "fer_c", 1.9, 1.05)
    bagues(L, [(-26, 1.4, 3.1), (20, 1.4, 3.1), (-50, 1.2, 2.9), (50, 1.8, 3.6)], "fer_c", seg=8)
    # Fer : un seul tranchant, tres haut, trois breches
    C = [(0, 15.0, 42), (0, 10.5, 60), (0, 8.5, 80), (0, 9.5, 101), (0, 14.0, 124)]
    base_ = [(0, 13.0), (.05, 20.0), (.14, 25.0), (.32, 29.5), (.55, 31.5), (.78, 30.0), (.92, 25.0), (1, 16.5)]
    wb = [(0, 1.5), (.12, 3.0), (.28, 6.5), (.45, 7.5), (.62, 7.5), (.78, 6.0), (.92, 3.0), (1, 1.5)]
    ep = [(0, 1.0), (.2, 2.3), (.5, 3.0), (.8, 2.3), (1, .9)]
    n = 110
    t_ = np.linspace(0, 1, n)
    WB = courbe(base_, t_)
    ent = np.zeros(n)
    for c, w, d in ((.225, .018, 4.4), (.47, .042, 13.5), (.52, .022, 7.5), (.70, .014, 3.2), (.865, .024, 5.5)):    # dents du fil
        ent = np.maximum(ent, d * np.clip(1 - np.abs(t_ - c) / w, 0, 1) ** .8)
    WA = WB - ent
    dense = lambda f: [(a, b) for a, b in zip(t_, f)]
    U = lambda cm: dense(np.clip((WB - cm - .30 * ent) / WA, .05, .97))              # ligne parallele au tranchant
    coupe = [(-1, .8, "fer_h"), (.02, 1.0, "fer_h"), (U(22.6), 1.0, "fer_c"), (U(21.8), 1.0, "creux"), (U(14.6), .90, "fer_h"), (U(13.5), 1.0, "fer_c"), (U(12.6), 1.08, "brique"), (U(11.8), 1.08, "fer_c"), (U(10.9), 1.0, "fer_h"), (U(5.8), .72, "tranchant"), (1, 0, None)]
    L += tranche(C, dense(WA), wb, ep, coupe, n, angle=14)
    P = spline(np.array(C, float), n)
    EP = courbe(ep, t_)

    def sur(t, cm, s, e=.05):
        """Point de la face, a cm centimetres du fil d'origine."""
        i = int(np.clip(t * (n - 1), 0, n - 1))
        f = (WB[i] - cm) / WB[i]
        return A3(s * (EP[i] * float(np.interp(f, [0, 1 - 6 / WB[i], 1], [1, .74, 0])) + e), P[i][1] + WB[i] * f, P[i][2])
    r = np.random.default_rng(6)
    for s in (1, -1):
        for a, l0, l1 in ((-1.7, 13.0, 21), (-.7, 14.0, 26), (.15, 14.0, 30), (.95, 14.0, 24), (2.0, 12.5, 19)):               # fissures rouges qui partent de la breche
            K = [sur(.474 + a * .013 * j_ + .004 * r.normal() * (j_ > 0), l0 + (l1 - l0) * j_ / 5, s, .12) for j_ in range(6)]
            L.append(net(tube(K, [.75, .60, .50, .38, .24, .03], 4, M["brique2" if abs(a) < .8 else "brique"]), 0))
        for i, t in enumerate((.13, .22, .31, .63, .72, .81)):                              # comptes graves : quatre batons, une barre
            for q in range(4):
                L.append(net(tube([sur(t + .014 * q, 15.4 + .3 * (q % 2), s, .1), sur(t + .014 * q + .003, 21.0, s, .1)], [.42, .30], 4, M["fer_c"]), 0))
            L.append(net(tube([sur(t - .010, 20.0, s, .2), sur(t + .054, 16.4, s, .2)], [.24, .42], 4, M["brique"]), 0))
        # Joues de fer qui tiennent le manche, gros rivets
        L += tranche([(s * 3.0, -2.5, 62), (s * 3.3, 6, 63.5), (s * 2.9, 17, 58)], [(0, 3.4), (.5, 2.6), (1, 0)], [(0, 3.4), (.5, 2.6), (1, 0)], [(0, 1.1), (1, .3)], [(-1, .2, "fer_c"), (-.7, 1, "fer_h"), (.7, 1, "fer_c"), (1, .2, None)], 16, angle=16)
        L += tranche([(s * 3.0, -2.5, 100), (s * 3.3, 6, 100.5), (s * 2.9, 17, 106)], [(0, 3.4), (.5, 2.6), (1, 0)], [(0, 3.4), (.5, 2.6), (1, 0)], [(0, 1.1), (1, .3)], [(-1, .2, "fer_c"), (-.7, 1, "fer_h"), (.7, 1, "fer_c"), (1, .2, None)], 16, angle=16)
        for y, z in ((0, 62.4), (7, 63), (0, 100.4), (7, 101.2)):
            L.append(net(H.blob((s * 4.2, y, z), (.9, 1.2, 1.2), "fer_c", sub=2), 20))
        L += [net(q, 24) for q in cabochon((s * 3.0, 10.2, 81.5), 3.4, 3.4, "brique", "fer_c", (s, 0, 0), 1.4, 12, .9)]
        for i in range(4):                                                             # croix de Hautegarde autour du coeur
            a = i * TAU / 4 + PI / 4
            L.append(net(pointe([(s * 3.4, 10.2 + math.cos(a) * 4.0, 81.5 + math.sin(a) * 4.0), (s * 3.1, 10.2 + math.cos(a) * 8.0, 81.5 + math.sin(a) * 8.0)], .8, .05, "fer_c", 5, 4), 14))
    L.append(tailler(poutre([(0, 0, 54), (0, 0, 62), (0, 0, 82), (0, 0, 101), (0, 0, 109)], [2.9, 3.5, 3.9, 3.5, 2.7], [3.5, 5.2, 6.6, 5.2, 3.4], "fer_h", (1, 0, 0), 5, 12, 12, 20), 4.2, .7, 14))
    # Crochet de saisie au dos, pointe au sommet
    K = [(0, -3.0, 84), (0, -12.0, 88.5), (0, -21.0, 85.0), (0, -25.5, 74.5), (0, -21.5, 64.0), (0, -15.5, 62.5)]
    L += tranche(K, [(0, 6.0), (.25, 3.6), (.65, 2.8), (1, 0)], [(0, 6.0), (.25, 3.4), (.65, 2.6), (1, 0)], [(0, 3.0), (.5, 2.2), (1, .2)], [(-1, .05, "tranchant"), (-.55, .86, "fer_c"), (-.36, 1.0, "fer_h"), (.6, 1.0, "fer_c"), (1, .35, None)], 36, angle=18)
    L.append(net(pointe([(0, 0, 108), (0, .4, 117), (0, 0, 130)], 2.6, .05, "fer_c", 10, 4, None, [1, 1.15, .7, .03]), 12))
    bagues(L, [(111, 1.4, 3.2)], "fer_c", seg=8)
    # Chaine rompue enroulee sous le fer, talon lourd
    q = np.linspace(0, 1, 40)
    X = np.stack([np.cos(q * TAU * 2.6) * 3.5, np.sin(q * TAU * 2.6) * 3.8, 27 + 17 * q], 1)
    L += chaine_(X, 1.45, "fer_c", .66, 5, 9)
    L += chaine_([X[0], X[0] + (0, 2.6, -4), X[0] + (-.6, 4.0, -10), X[0] + (-.4, 4.2, -15)], 1.45, "fer_c", .66, 5, 9)
    L.append(tailler(net(lathe([(1.6, -58), (3.2, -59), (4.2, -62), (4.2, -66), (2.6, -69.5), (.4, -71)][::-1], 8, M["fer_h"], "talon"), 18), 2.6, .6, 14))
    L.append(net(tube([(0, 0, -70), (0, 0, -74), (0, 0, -80)], [1.8, 1.3, .05], 4, M["fer_c"]), 12))
    for l, w, sd, d in ((30, 1.9, 1, (.2, -.75, -.7)), (21, 1.5, 3, (-.2, -.85, -.45))):
        ruban_(L, (0, -.8, 49), l, w, "tablier" if "tablier" in M else "cuir", None, sd, d)
    return L


arme_seule = hache_sentence


def barbe_(v):
    """Barbe grisonnante : moustache tombante, joues fournies, une grosse natte cerclee de fer et deux petites."""
    T, r = [], np.random.default_rng(60)
    for s in (1, -1):
        for rang, (dz, dy, w, nb) in enumerate(((0, 0, 1.5, 9), (-1.2, -.7, 1.55, 8), (-2.2, -.2, 1.4, 6))):
            for i in range(nb):
                f = (i + .5 * (rang % 2)) / (nb - 1)
                a = E0 + A3(*[np.interp(f, [0, .25, .5, .75, 1], q) for q in ((7.1, 6.9, 5.9, 3.6, .8), (1.0, -1.4, -4.4, -7.2, -8.4), (-1.5, -5.6, -8.4, -9.6, -9.4))]) * (s, 1, 1) + (0, dy, dz)
                c = E0 + A3(s * np.interp(f, [0, .5, 1], [4.6, 2.4, .5]), np.interp(f, [0, 1], [-6.0, -9.6]), np.interp(f, [0, 1], [-14.0, -16.5]))
                m_ = (a + c) / 2 + A3(s * np.interp(f, [0, 1], [1.4, .3]), -1.2, -.3) + r.normal(0, .25, 3)
                k = r.uniform(.8, 1.5)
                T.append(tag(meche4([a, m_, c], w * r.uniform(.85, 1.15), GRISON * k, ROUILLE * r.uniform(.6, 1.0) if r.random() < .45 else GRISON * k * 2.0, 8, (.55, 1, 1, .7, .15), dehors=(s * np.interp(f, [0, 1], [.9, .15]), -1, .1), ep=.5), "head"))
        for i, (x, l) in enumerate(((.55, 5.4), (1.3, 7.2), (2.1, 8.6))):               # moustache
            T.append(tag(meche4([E0 + (s * x * .6, -9.0 + .1 * i, -5.1), E0 + (s * (x + 1.6), -9.0 + .2 * i, -5.9), E0 + (s * (x + 2.5), -8.2 + .1 * i, -8.0), E0 + (s * (x * .8 + 2.6), -8.4, -5.4 - l)], .92, GRISON * r.uniform(1.0, 1.6), ROUILLE * .8, 9, (.5, 1, 1, .7, .03), dehors=(s * .3, -1, .2), ep=.55), "head"))
        P = [E0 + (s * 3.4, -8.0, -13.0), E0 + (s * 4.4, -9.4, -18.0), E0 + (s * 4.6, -11.4, -24.0)]
        T += tresse(P, [1.05, 1.0, .75], GRISON * 1.3, ROUILLE * .8, 7, "head", (1,), .8, 7 + s)
        T.append(tag(net(tube([P[-1] + (0, 0, 1.2), P[-1] - (0, 0, 1.0)], [1.25, 1.25], 7, M["fer_c"]), 22), "head"))
    P = [E0 + (0, -8.4, -11.5), E0 + (0, -10.4, -17.0), E0 + (0, -13.2, -25.0), E0 + (0, -15.8, -33.0)]
    T += tresse(P, [2.3, 2.6, 2.3, 1.6], GRISON * 1.35, ROUILLE * .95, 10, "head", (1,), .85, 3)
    e, d = P[-1], unit(P[-1] - P[-2])
    T.append(tag(net(tube([e - d * 2.0, e - d * 1.3, e + d * .9, e + d * 1.4], [2.0, 2.3, 2.3, 1.9], 8, M["fer_c"]), 22), "head"))
    for i in range(7):
        a = i * TAU / 7
        f = A3(math.cos(a), .5 * math.sin(a), 0)
        T.append(tag(meche4([e + d * .8 + f * .7, e + d * 3.4 + f * 1.4, e + d * 6.6 + f * .5], 1.0, GRISON * 1.4, ROUILLE, 6, (.6, 1, .7, .03), dehors=f), "head"))
    return T


def champion60():
    reset()
    rig("Manny")
    mats3(tablier=CUIR_((.300, .040, .020)), tabb=CUIR_((.082, .030, .022)), lin=S_((.150, .135, .128)), culotte=S_((.062, .050, .052)), cagoule=S_((.052, .026, .030)), bande=S_((.430, .355, .265)), parch=S_((.600, .480, .310)),
          encre=((.030, .020, .026), dict(rough=.7)))
    matieres_()
    taches()
    entailles()
    brode("tablier", "taches", 34.0, (.42, .36, .42), None, .0, .85, ton=True)
    brode("tablier", "entailles", 9.0, (.115, .020, .014), None, .0, .75)
    brode("lin", "taches", 22.0, (.50, .48, .52), None, .0, .8, ton=True)
    brode("culotte", "taches", 26.0, (1.9, 1.6, 1.5), None, .0, .6, ton=True)
    brode("parch", "entailles", 5.2, (.120, .045, .025), None, .0, .85)
    M["crin"].diffuse_color = (.16, .10, .08, 1)
    bd.PLANS.clear()
    bd.PLANS.update(tablier=6.5, tabb=4.5, lin=5.0, culotte=6.0, cagoule=4.5, fer_h=5.0)
    o = []
    k = Chair(o, "homme", {"chest": 1.24, "clav": 1.24, "spine": 1.24, "pelvis": 1.13, "neck": 1.34, "upper": 1.36, "fore": 1.34, "mi": 1.30, "hand": 1.16, "thigh": 1.16, "shin": 1.16, "foot": 1.10, "toes": 1.10})
    v, T = tete4(k, TEINT, dict(menton=(0, -.45, -.10), menton2=(.45, -.25, -.10), angle=(.75, 0, -.35), arcade=(.10, -.45, -.30), racine=(.10, .25, 0), nez=(.25, -.10, -.10), base_nez=(.1, -.05, 0), aile=(.28, 0, .05), pommette=(.40, -.20, -.05), joue=(.25, .25, .10), tempe=(-.15, 0, 0), front=(0, .10, .1), haut=(0, 0, -.45)), 15000, 1.05,
                 iris=(.25, .27, .27), sourcil=GRISON * .9, levres=(.350, .165, .130), poil=GRISON, barbe=.95, fronce=.40, epais=1.45, regard=(0, -.06),
                 marques=[([(-4.6, 5.8), (-4.0, 3.6), (-3.7, 1.6)], [.03, .18, .08], (.74, .44, .35), .95, False), ([(-3.7, -1.0), (-4.0, -2.6), (-4.6, -4.2)], [.10, .16, .02], (.74, .44, .35), .95, False),
                          ([(-1.6, -.55), (0, -.80), (1.4, -.35)], [.03, .13, .02], (.42, .19, .15), .9, False), ([(-3.4, 6.2), (0, 5.8), (3.4, 6.25)], [.02, .07, .02], (.31, .15, .11), .8, False), ([(-3.0, 7.5), (0, 7.15), (3.0, 7.55)], [.02, .06, .02], (.31, .15, .11), .7, False),
                          ([(1.75, -2.9), (2.75, -4.6), (3.2, -6.4)], [.02, .09, .02], (.30, .14, .10), .75, True), ([(5.1, -.2), (6.0, -.8)], [.06, .02], (.30, .14, .10), .7, True), ([(5.1, .2), (6.1, .3)], [.05, .02], (.30, .14, .10), .7, True), ([(2.0, -1.2), (3.4, -1.65), (4.6, -1.2)], [.02, .08, .02], (.33, .16, .13), .7, True)])
    crane_rase(T[0], (.260, .175, .150), .60)
    T += barbe_(v)
    T.append(tag(anneau_(E0 + (8.3, 2.0, -3.7), (0, 1, 0), (0, 0, 1), 1.15, .30, "fer_c", 13, 5), "head"))
    log("tete")
    tv, D = k.vt, k.T
    # Peau : cou, epaules, bras nus ; comptes des condamnes tatoues sur le bras droit
    col_ = lambda p, m=0.0: (p[:, 2] < 146.5 - m) & ((p[:, 1] > 1.5 + m) | (p[:, 2] < 132.5 - m + 1.15 * np.abs(p[:, 0])))
    o.append(chairm_(k, TRONC, lambda p: (p[:, 2] > 122) & ~col_(p, 1.6), TEINT, "auto", .6, nom="gorge"))
    o.append(chairm_(k, BRAS + AVANT, lambda p: p[:, 0] > 0, TEINT, "auto", .6, nom="bras"))

    def comptes(t):
        r = np.random.default_rng(3)
        for bloc, (x0, z0, nx, nz) in enumerate(((-1.5, 6.5, 3, 4), (2.0, -5.2, 2, 4))):
            for i in range(nx):
                for j_ in range(nz):
                    cx, cz = x0 + i * 2.6 + r.normal() * .08, z0 - j_ * 2.05
                    if r.random() < .06:
                        continue
                    for q in range(4):
                        x = cx - .72 + q * .48 + r.normal() * .03
                        t.trace([(x, cz + .72), (x + r.normal() * .05, cz - .72)], [.12, .07], (.055, .040, .060), .85, False)
                    t.trace([(cx - 1.05, cz - .30), (cx + 1.05, cz + .32)], [.08, .13], (.42, .050, .030), .92, False)
    q = chairm_(k, BRAS + AVANT, lambda p: p[:, 0] < 0, TEINT, "auto", .75, nom="bras")
    o.append(tatoue(q, k.a * (-1, 1, 1), k.c * (-1, 1, 1), "comptes", comptes, tour=-.6))
    for c_, t in ((1, "hand_l"), (-1, "hand_r")):
        o.append(chairm_(k, MAIN, lambda p, c_=c_: p[:, 0] * c_ > 0, TEINT, t, .6, nom="main"))
    # Tunique de lin sans manches, emmanchures dechirees
    q = chairm_(k, TRONC, lambda p: (p[:, 2] > 90) & col_(p), TEINT, "auto", .55, "lin", "tunique", .9)
    o.append(repere_etoffe(q))
    for s in (1, -1):
        P = tv.onto(D, [(0, 0, 132.8), (s * 5, 0, 138.6), (s * 9.5, 0, 143.6), (s * 12.0, 0, 146.4)], (0, -1, 0), 1.3)
        o.append(ruban(np.concatenate([P, [(s * 13.6, 2.0, 151.6)]]), 1.25, "lin", None, (1, 0, -.8 * s), "chest", 0, .5, .3, 24, dehors=(0, 20, 130)))
    TH = np.linspace(-PI, PI, 36, endpoint=False)[None]
    for t0, w_, m_, tr in ((.44, .055, "tabb", "fer_c"), (.44, .022, "tablier", None)):    # brassard de cuir au bras droit
        G = enroule(k.vb, k.A, k.a, k.b, TH, t0 + w_ * np.linspace(-1, 1, 5)[:, None] + .02 * np.sin(TH), .4 + (.75 if tr is None else 0), 18, 1.0, True)
        k.membre(coque(G, m_, tr, tuple(k.a + (k.b - k.a) * t0), .7, .4, .18, .12, -.2, 34, 4, True, (1, 1, 0, 0) if tr else (0, 0, 0, 0), angle=26), "upperarm_l", "r")
    # Tablier : bavette, bretelles croisees, long pan fendu
    q, G = cuir_plat(k, D, 139.5, 98.0, lambda w: np.interp(w, [0, .10, .32, .7, 1], [.52, .60, 1.02, 1.36, 1.42]), 0, "tablier", "tabb", 1.7, 18, 40, 1.0, 1.0, (.8, .28), haut=lambda u, w: -1.6 * (1 - np.abs(u) ** 1.6) * (1 - w) ** 3)
    o.append(q)
    for i_, s in ((2, 1), (-3, -1)):
        o.append(tirets(G[1:-1, i_] + rayon_(G[8, i_]) * 1.25, rayon_, "bande", 1.9, 1.1, .20, .18))
    dos = lambda P, e=1.6: tv.onto(D, P, (0, 1, 0), e)
    av = lambda P, e=1.6: tv.onto(D, P, (0, -1, 0), e)
    for s in (1, -1):                                                              # bretelles : anneau de fer, epaule, croisement dans le dos
        P = np.concatenate([av([(s * 9.2, 0, 137.5), (s * 11.0, 0, 144.0)], 2.2), [(s * 12.6, -4.0, 152.2), (s * 12.4, 4.0, 153.8)], dos([(s * 11.5, 0, 146), (s * 4, 0, 130), (-s * 6, 0, 114), (-s * 12, 0, 103)], 1.5 + .5 * (s > 0))])
        o.append(ruban(P, 2.3, "tabb", "tablier", (1, 0, 0), "auto", 0, .8, .4, 60, dehors=(0, 0, 130)))
        p = av([(s * 9.3, 0, 137.4)], 3.4)[0]
        o += [tag(anneau_(p, (1, 0, 0), (0, -.15, 1), 2.1, .52, "fer_c", 15, 6), "chest"), tag(net(H.blob(tuple(p + (0, .2, -4.0)), (1.1, .7, 1.1), "fer_c", sub=2), 22), "chest")]
    bas_ = dechire(20, 12, (.2, 3.0), 2)

    def pan_(u, w, s=1):
        """Demi-tablier : bord interieur au milieu, il s'ouvre en bas pour laisser passer la jambe."""
        a = s * (.02 + .10 * w ** 2 + (1.30 - .02 - .10 * w ** 2) * u)
        r = np.interp(w, [0, .25, 1], [19.0, 21.0, 27.5]) + 1.0 * pli(a * 7 + s) * w
        return np.sin(a) * r, -1.2 - np.cos(a) * r * .86, 100.5 - (64.5 - bas_(np.clip(.5 + .5 * s * u, 0, 1)) - 9.0 * u ** 2) * w
    ond = lambda P: .30 * np.clip((100 - P[:, 2]) / 62, 0, 1) ** 1.4
    for s in (1, -1):
        o.append(pan(lambda u, w, s=s: pan_(u, w, s), "tablier", "tabb", 22, 20, .8, 1.0, (0, -1, 70), "skirt", ond, (0, 1, 1, 1), "tabb", (.8, .28), 18, 20))
        Q = np.array([[float(x) for x in pan_(np.array(.10), np.array(w_), s)] for w_ in np.linspace(.04, .94, 10)])
        o.append(tirets(Q + (0, -1.0, 0), (0, -1, 0), "bande", 1.9, 1.1, .20, .18, "skirt", ond))
    # Pan arriere de la tunique
    dh = dechire(30, 7, (.3, 5), 3)

    def arr(u, w):
        a = .95 + (TAU - 1.9) * u
        r = np.interp(w, [0, .3, 1], [17.5, 19.0, 23.0]) + 1.5 * pli(a * 8 + .7 * np.sin(a * 2)) * w
        return np.sin(a) * r, -1.0 - np.cos(a) * r * .84, 100 - (38 - dh(u)) * w
    o.append(pan(arr, "lin", None, 14, 70, .5, .8, (0, -1, 80), "skirt", lambda P: .3 * np.clip((100 - P[:, 2]) / 40, 0, 1) ** 1.4, (0, 0, 0, 0), None, None, 60, 11))
    # Cagoule rabattue : bourrelet au cou, visage vide qui pend dans le dos, a l'envers
    o += echarpe(((150.6, 12.0, 3.0, 2.0), (154.4, 10.4, 2.5, -1.0)), "cagoule", 6)

    def cag(u, w):
        x = u * 2 - 1
        l = np.interp(w, [0, .12, .35, .62, .85, 1], [8.5, 12.0, 13.2, 11.0, 6.0, .7])
        z = 153.0 - 41.0 * w + 2.2 * x * x * (1 - w)
        b = np.interp(z, [108, 118, 128, 138, 146, 153], [17.0, 18.0, 18.0, 17.0, 14.5, 12.0])
        y = b + (4.2 * np.sin(np.clip(w * 1.15, 0, 1) * PI) + .8) * (1 - x * x) ** .7 - 3.0 * x * x + .55 * pli(x * 7 + 3 * w)
        return x * l + 1.2 * np.sin(w * 3) * w, y, z
    ondc = lambda P: .25 * np.clip((150 - P[:, 2]) / 40, 0, 1)
    o.append(pan(cag, "cagoule", "tabb", 22, 26, .7, .8, (0, 0, 130), "chest", 0, (0, 1, 1, 1), None, (.7, .25), 24, 20))
    for s in (1, -1):                                                              # les deux trous des yeux, cousus de brique
        g_ = lambda u, w: A3(*[float(x) for x in cag(np.array(u), np.array(w))])
        c = g_(.5 + s * .20, .46)
        N = unit(np.cross(g_(.5 + s * .20 + .03, .46) - c, g_(.5 + s * .20, .49) - c))
        N = N if N[1] > 0 else -N
        o += tags(cabochon(tuple(c + N * .55), 3.2, 2.0, "noir", None, tuple(N), .35, 18), "chest")
        e1 = unit(np.cross((0, 0, 1), N))
        e2 = np.cross(N, e1)
        a = np.linspace(0, TAU, 25)
        o.append(tirets([c + N * .75 + e1 * math.cos(x) * 3.9 + e2 * math.sin(x) * 2.7 for x in a], N, "brique", 1.35, 1.5, .24, .25, biais=PI / 2))
    # Epauliere de fer a gauche
    f_, S, nn_ = epauliere_(k, "l", 3, 7.2, "fer_h", "fer_c", "tablier", 1.42, 10.2, -8.5, 2.2, 1.16, 1.2, 1.2)
    for i in range(3):
        for u_ in (.12, .88):
            p = f_(u_, -8.5 + i * 7.2 + 4.0, 2.6)
            k.membre(rivets([p], [p - (S - nn_ * 6)], 1.05, "fer_c")[0], "pad_l", "l")
    for s_ in (.34, .66):                                                          # deux entailles de lame dans le fer
        k.membre(net(tube([f_(s_ - .05, 1.0, 2.2), f_(s_ + .02, 3.2, 2.5), f_(s_ + .06, 5.8, 2.8)], [.03, .42, .03], 4, M["brique"]), 0), "pad_l", "l")
    P = np.concatenate([[(21.0, -2.0, 151.5)], av([(16.5, 0, 142), (6, 0, 134), (-7, 0, 124), (-15, 0, 114)], 3.2), tv.onto(D, [(0, -1.0, 106.5)], (-1, 0, 0), 2.6)])          # sangle de l'epauliere
    o.append(ruban(P, 1.7, "tabb", "fer_c", (.4, 0, 1), "chest", 0, .7, .35, 40, dehors=(0, 0, 128)))
    P = np.concatenate([[(21.0, 4.0, 151.0)], dos([(16.0, 0, 142), (5, 0, 133), (-7, 0, 121), (-14, 0, 112)], 3.0), tv.onto(D, [(0, 1.0, 105.5)], (-1, 0, 0), 2.6)])
    o.append(ruban(P, 1.7, "tabb", "fer_c", (.4, 0, 1), "chest", 0, .7, .35, 40, dehors=(0, 0, 128)))
    # Fers rompus aux poignets
    menotte(k, "lr", "fer_h", "fer_c", .15, .070, 1.0, 1.3, .55)
    for c_ in "lr":
        p = k.c + (k.b - k.c) * .15 + A3(2.6, -2.0, -6.0)
        k.membre(anneau_(p + (0, 0, .6), (1, 0, 0), (0, 0, 1), 1.9, .55, "fer_c", 13, 6), "lowerarm_l", c_)
        for q in chaine_([p + (0, 0, -1.0), p + (.4, .6, -9.0), p + (1.6, 1.6, -18.0 if c_ == "l" else -11.0)], 1.55, "fer_c", .62, 6, 11):
            k.membre(q, "lowerarm_l", c_)
        a = np.linspace(.5, TAU - .9, 12)                                          # dernier maillon, ouvert
        e = p + (1.8, 1.8, -20.5 if c_ == "l" else -13.4)
        k.membre(net(tube([e + (math.sin(x) * 1.3, 0, math.cos(x) * 2.1) for x in a], [.45] * 12, 6, M["brique"]), 22), "lowerarm_l", c_)
    for q in bandage(k.vb, k.A, k.c, k.b, .30, .92, 6, 1.9, "bande", .5, 4):
        k.membre(q, "lowerarm_l", "l")
    for q in bandage(k.vb, k.A, k.c, k.c + (k.c - k.b) * .28, -.05, .85, 3, 1.7, "bande", .5, 6):
        k.membre(q, "hand_l", "lr")
    # Ceinture large, boucle carree, cles du geolier, rubans de noms cachetes
    o.append(bague(tv, D, 101.0, 4.2, .3, .8, "tabb", "fer_c", 2.8, 1.1, t="pelvis", bord=.55))
    p = av([(0, 0, 101)], 4.4)[0]
    o += tags(boucle4(p, (0, -1, 0), (1, 0, 0), 5.0, 4.6, "fer_c", .75), "pelvis")
    for x in (-13, -9, 9, 13):
        q_ = av([(x, 0, 101)], 4.1)[0]
        o.append(tag(net(H.blob(tuple(q_), (1.1, .8, 1.1), "fer_c", sub=2), 22), "pelvis"))
    c = A3(-19.5, -7.0, 95.0)
    o.append(tag(anneau_(c, unit(A3(-.4, 1, 0)), (0, 0, 1), 3.2, .45, "fer_c", 21, 6), "pelvis"))
    for i, (a, l) in enumerate(((-.42, 10), (-.05, 13), (.36, 9))):                 # trois cles
        e = unit(A3(-.18, math.sin(a) * .8, -1))
        s_ = unit(np.cross(e, (1, .4, 0)))
        q = c + e * 3.0 + A3(-.5 * i, 0, 0)
        o += tags([anneau_(q + e * 1.5, e, s_, 1.6, .36, "fer_c", 13, 5), net(tube([q + e * 3.0, q + e * l], [.45, .40], 6, M["fer_h"]), 22), poutre([q + e * (l - .3), q + e * (l - .3) + s_ * 2.4], [.9], [.35], "fer_h", tuple(np.cross(e, s_)), 5, 6, 2, 20), poutre([q + e * (l - 2.4), q + e * (l - 2.4) + s_ * 1.8], [.6], [.35], "fer_h", tuple(np.cross(e, s_)), 5, 6, 2, 20)], "pelvis")
    for i, (a, l, w_) in enumerate(((.98, 34, 2.4), (1.22, 26, 2.1), (1.44, 38, 2.5), (1.70, 23, 2.0))):
        d = A3(math.sin(a), -math.cos(a), 0)
        P = [A3(0, -1, 98) + d * 19.2, A3(0, -1, 98 - l * .3) + d * 22.6, A3(0, -1, 98 - l * .65) + d * (24.8 + .8 * math.sin(i * 2)), A3(0, -1, 98 - l) + d * (27.4 + .8 * math.cos(i))]
        o.append(ruban(P, w_, "parch", None, tuple(np.cross(d, (0, 0, 1))), "skirt", .45, .25, .3, 22, [.95, 1, 1, .95], vrille=[0, .18 * (-1) ** i, -.2 * (-1) ** i], dehors=(0, -1, 80)))
        q = P[0] + d * 1.0 + (0, 0, -2.4)                                           # cachet de cire
        o += tags(cabochon(tuple(q), 1.7, 1.7, "brique", None, tuple(d), .8, 10), "skirt")
    # Jambes : culotte, bottes ferrees, greve de fer a droite, bandes a gauche
    k.membre(fourreau(k.g + (0, 0, -8), k.h + (.4, 0, 0), (0, 1), ([0, .10, .30, .62, 1], [7.6, 8.8, 10.2, 11.6, 11.8]), "culotte", None, 5, .8, 28, 52, fronce=((.12, .10, 40, 1.0), (.80, .12, 34, .8)), seed=3, nv=24))
    F = chausse(k, "tabb", "sombre", 43, 0, 1.08)
    vj = k.vj
    k.membre(tailler(plaque(vj, F, .1, 1.3, np.maximum(vj.Z - 2.4, .02 - vj.Z), "sombre", 1500, .3), 3.0, .6), "foot_l")
    k.membre(tailler(plaque(vj, F, .2, 1.3, np.maximum(vj.Y + 12.0 + .3 * vj.Z, 1.6 - vj.Z), "fer_h", 1300, .3), 3.0, .8), "foot_l")
    for q in bandage(vj, F, k.p, k.g, .30, .80, 6, 1.7, "bande", .5, 4):
        k.membre(q, "calf_l", "l")
    n0 = len(o)
    jambiere(k, F, "fer_h", "fer_c", 9, 43, 1.50, 1.8, 1.6, 7.0, .95, fil=(.6, .4))
    bpy.data.objects.remove(o.pop(n0))                                            # la gauche n'en a pas
    sangles_nettes(k, F, (14, 25), "tabb", "fer_c", 1.1)
    k.membre(tailler(H.blob(tuple(k.g + (.4, -6.4, 1.0)), (6.6, 4.6, 7.0), "tabb", sub=3), 4.2, 1.0), "calf_l", "l")
    o += [to_hand(q, -1) for q in hache_sentence()]
    log("corps")
    return o, T


if __name__ == "__main__":
    principal2(globals())
