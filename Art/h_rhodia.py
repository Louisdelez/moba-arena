"""Rhodia, la Mitrailleuse : tireuse de Cindrefer, bras de cuivre et canon rotatif double d'un mortier (voir CHAMPIONS_60.md, 44).

Lancer : pool.ps1 'h_rhodia:croquis44' | 'h_rhodia:champion44' | 'h_rhodia:arme44'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from lot10 import *
from h_calixte import bil, reflet_
from h_ferreol import anneau_membre, boulons, poche_, roue
from h_hilda import chair_ as chair_h, trace_peau
from h_marla import baudrier, gaine, sourire, tourne, tournee

brancher(sys.modules[__name__])
SQUELETTE = "Quinn"
TEINT = (.560, .325, .225)
FEU_, FEUC = A3(.440, .105, .014), A3(.950, .330, .050)
ZC = 12.0


def matieres_():
    mats3(debardeur=S_((.150, .150, .165)), toile=S_((.135, .110, .092)), piece=S_((.250, .190, .130)), bande=S_((.430, .385, .310)), chiffon=S_((.560, .140, .030)),
          tole=((.400, .040, .022), dict(rough=.42, metal=.35, edge=2.3, scale=.05, ao=7, bump=.12, cavity=.95)), craie=((.640, .590, .500), dict(rough=.8, edge=.6, scale=.08, ao=3, bump=.1, cavity=.4)),
          cuirb=CUIR_((.130, .062, .032)), cuirn=CUIR_((.050, .034, .030)), encre=S_((.030, .034, .050)), lueur=GLOW_((1.0, .34, .05)), eclat=GLOW_((1.0, .80, .40)), trou=((.010, .008, .010), dict(rough=1.0, edge=0, lo=1, hi=1, ao=0, cavity=0, bump=0)),
          laiton=LAITON_((.520, .300, .080)))
    acier_("tranchant", (.420, .430, .470), rough=.22, lo=.75, hi=1.35)
    acier_("corps", (.046, .044, .052), rough=.36)
    acier_("fonte", (.070, .066, .072), rough=.45, lo=.5, hi=2.0, edge=2.3)
    acier_("fer", (.190, .182, .185), rough=.36, lo=.5, hi=1.8)
    acier_("cuivre_", (.480, .170, .062), rough=.28, lo=.50, hi=1.7, edge=2.2)
    acier_("cuivre2", (.250, .085, .040), rough=.38, lo=.5, hi=1.8)
    braise_("braise", (1.0, .30, .035))
    braise_("braise2", (1.0, .78, .34))
    brode("toile", "asanoha", 6.0, (.110, .088, .074), None, .0, .5)
    M["crin"].diffuse_color = (.85, .30, .06, 1)
    for n, c in (("fonte", (.15, .145, .155)), ("corps", (.10, .10, .115)), ("fer", (.34, .33, .34)), ("cuivre_", (.70, .32, .15)), ("cuivre2", (.42, .18, .10)), ("tole", (.56, .09, .06)), ("braise", (1, .42, .10)), ("braise2", (1, .82, .45)), ("trou", (.02, .02, .02))):
        M[n].diffuse_color = (*c, 1)


# ------------------------------------------------------------------ Pieces
def engrenage(c, n, R, dents, e, mat, moyeu="fer", creux=True):
    """Roue dentee ajouree ; n = axe."""
    c, n = np.asarray(c, float), unit(n)
    u = unit(np.cross(n, (0, 0, 1)) if abs(n[2]) < .9 else np.cross(n, (0, 1, 0)))
    w = np.cross(n, u)
    V, m = [], dents * 4
    for i in range(m):
        a = i * TAU / m
        r = R if i % 4 in (1, 2) else R * .82
        for rr, h in ((R * .52, -e), (r, -e), (r, e), (R * .52, e)):
            V.append(c + (u * math.cos(a) + w * math.sin(a)) * rr + n * h)
    F = [(i * 4 + q, ((i + 1) % m) * 4 + q, ((i + 1) % m) * 4 + (q + 1) % 4, i * 4 + (q + 1) % 4) for i in range(m) for q in range(4)]
    o = mesh("dent", V, F, M[mat])
    bpy_normales(o)
    L = [net(o, 18), net(tube([c - n * e * 1.2, c + n * e * 1.5, c + n * e * 2.1], [R * .24, R * .24, R * .12], 9, M[moyeu]), 20)]
    for i in range(4 if creux else 0):
        a = i * PI / 2 + .3
        d = u * math.cos(a) + w * math.sin(a)
        L.append(poutre([c + d * R * .18, c + d * R * .60], [R * .11], [e * .8], mat, tuple(n), 4, 7, 2, 20))
    return L


def bande_(G, c, a, b, l0, l1, off, mat, n=7, ep=.12):
    """Peinture au pochoir : bande droite de a a b (u, w) sur la nappe G."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    t, s = np.linspace(0, 1, n)[:, None], np.linspace(-1, 1, 3)[None]
    d = b - a
    q = np.array((-d[1], d[0])) / np.linalg.norm(d)
    l = l0 + (l1 - l0) * t
    P = bil(G, a[0] + d[0] * t + q[0] * s * l, a[1] + d[1] * t + q[1] * s * l * 1.4)
    k = unit(P - np.asarray(c, float))
    return coque(P + k * off, mat, None, tuple(c), ep, .1, .03, .03, 0, 3, n, False, (0, 0, 0, 0), angle=30)


def cartouche(p, d, s=1.0):
    """Une grosse cartouche : douille de laiton, ogive de cuivre."""
    p, d = np.asarray(p, float), unit(d)
    return [net(tube([p - d * 3.4 * s, p - d * 3.0 * s, p - d * 2.7 * s, p + d * 1.4 * s, p + d * 2.0 * s], [1.05 * s, 1.05 * s, .90 * s, .90 * s, .66 * s], 8, M["laiton"]), 22), net(tube([p + d * 1.9 * s, p + d * 3.2 * s, p + d * 4.6 * s], [.66 * s, .56 * s, .06], 7, M["cuivre_"]), 22)]


def bandeau(P, dirs, s=1.0, pas=2.25):
    """Bande de cartouches le long de P ; dirs = direction des balles."""
    P = spline(np.asarray(P, float), 120)
    l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    n = int(l[-1] / (pas * s))
    L = []
    for i in range(n):
        q = np.array([np.interp((i + .5) * pas * s, l, P[:, j_]) for j_ in range(3)])
        L += cartouche(q, dirs, s)
    d = unit(np.asarray(dirs, float))
    for h in (-1.4, .6):
        L.append(net(tube(P[::5] + d * h * s, [.42 * s] * 24, 5, M["corps"]), 24))
    return L


def pince_(R=9.0, ouv=.62):
    """Pince a ours de poche, a demi fermee. Repere local : charniere selon X, gueule vers +Z."""
    L = []
    for s in (1, -1):
        q = np.linspace(.05, PI - .05, 20)
        f = lambda a, r: A3(math.cos(a) * r, s * math.sin(a) * r * math.sin(ouv), math.sin(a) * r * math.cos(ouv))
        n_ = A3(0, s * math.cos(ouv), -math.sin(ouv))
        L.append(poutre([f(a, R) for a in q], [.75], [1.35], "tole" if s > 0 else "fonte", tuple(n_), 3, 8, 20, 22))
        for i in range(7):
            a = .38 + i * (PI - .76) / 6
            L.append(net(pointe([f(a, R - .3), f(a, R - .4) - n_ * 2.0, f(a, R - 1.2) - n_ * 4.2], 1.05, .04, "tranchant", 5, 5, None, [1, .75, .03]), 14))
    L.append(net(tube([(-R - 1.6, 0, 0), (R + 1.6, 0, 0)], [.95, .95], 8, M["fer"]), 22))
    for s in (1, -1):
        L += engrenage((s * (R + 1.0), 0, 0), (s, 0, 0), 2.6, 8, .5, "cuivre_", creux=False)
    L += [net(x, 20) for x in cabochon((0, 0, .3), 3.4, 3.4, "cuivre2", "fer", (0, 0, 1), .7, 12, .6)]
    return L


# ------------------------------------------------------------------ L'arme
def six_soeurs():
    """Rotative a six canons ; dessous, une bouche de mortier montee sur un arc dente qui la fait basculer."""
    L = []
    T_ = lambda pr, m_, seg=16, an=22, dx=0, dz=0: L.append(tournee(pr, m_, (dx, 0, ZC + dz), seg, an))
    # Poignee, pontet
    L.append(poutre([(0, 2.4, 6.0), (0, .8, 1.5), (0, .8, -4.5), (0, 2.6, -9.5)], [2.0, 1.8, 1.9, 2.2], [3.2, 2.5, 2.6, 3.2], "corps", (0, 1, 0), 2.8, 12, 14, 24))
    for z in (3.0, .4, -2.2, -4.8):
        L.append(poutre([(0, .8, z + .9), (0, .8, z - .9)], [2.15], [2.85], "cuirb", (0, 1, 0), 3, 12, 3, 22))
    L.append(net(tube(spline([(0, -4.6, 5.4), (0, -9.0, 3.6), (0, -9.4, -2.8), (0, -5.0, -7.6), (0, .4, -8.8)], 18), .75, 6, M["fer"]), 22))
    # Boite de culasse : tole rouge bombee, joues de fonte, events ou l'on voit la forge
    L.append(tailler(poutre([(0, 22, ZC + .5), (0, 17, ZC + 1), (0, -4, ZC + 1), (0, -13, ZC + .4)], [5.0, 6.8, 7.2, 6.8], [5.4, 7.6, 8.0, 7.6], "tole", (0, 0, 1), 3, 14, 18, 20), 5.0, .5, 14))
    for y, w_ in ((19.0, 1.0), (7.0, .8), (-6.0, .8), (-13.0, 1.2)):
        L.append(poutre([(0, y + w_, ZC + .9), (0, y - w_, ZC + .9)], [7.7 - .06 * abs(y - 4)], [8.5 - .06 * abs(y - 4)], "fonte", (0, 0, 1), 3, 14, 3, 20))
    for s in (1, -1):
        for i in range(4):
            y = 4.6 - i * 2.7
            L.append(net(H.blob((s * 6.75, y, ZC + 2.6), (.7, .85, 3.2), "braise", sub=2), 0))
            L.append(poutre([(s * 7.1, y - 1.35, ZC - 1.0), (s * 7.1, y - 1.35, ZC + 6.2)], [.55], [.45], "fer", (0, 1, 0), 4, 7, 3, 20))
        L += boulons([(s * 7.3, 17, ZC + 4), (s * 7.3, 17, ZC - 2), (s * 7.6, 9.5, ZC + 4.5), (s * 7.6, 9.5, ZC - 2.5)], [(s, 0, 0)] * 4, .9, "laiton")
    T_([(3.0, -24), (4.4, -23.4), (4.8, -21), (3.6, -20)], "cuivre_", 12)
    # Moteur : tambour a bobine de cuivre, couronne de braise
    T_([(7.0, 11), (9.2, 12), (9.6, 13.5), (9.6, 15.0), (8.6, 15.4)], "fonte", 20)
    T_([(8.9, 15.2), (9.1, 16.2), (9.1, 19.0), (8.9, 20.0)], "cuivre2", 20)
    for i in range(4):
        T_([(8.9, 15.6 + i * 1.2), (9.6, 15.9 + i * 1.2), (9.6, 16.3 + i * 1.2), (8.9, 16.6 + i * 1.2)], "cuivre_", 20)
    T_([(8.4, 20.2), (8.9, 20.6), (8.9, 21.6), (8.2, 22.0)], "braise", 20, 0)
    T_([(8.6, 21.8), (10.0, 22.4), (10.2, 24.2), (9.2, 25.6), (3.0, 26.4)], "fonte", 20)
    for i in range(10):
        a = (i + .5) * TAU / 10
        L.append(net(H.blob((math.cos(a) * 9.8, -23.4, ZC + math.sin(a) * 9.8), (.75, .75, .75), "laiton", sub=1), 20))
    # Six canons, leurs trois disques, l'arbre
    for i in range(6):
        a = i * TAU / 6 + PI / 6
        x, z = math.cos(a) * 5.4, math.sin(a) * 5.4
        T_([(1.75, 25), (1.75, 27), (2.15, 28), (2.15, 38), (1.75, 39), (1.7, 78), (2.3, 79), (2.5, 80), (2.5, 84.5), (2.0, 85.5), (1.35, 85.3), (1.25, 80)], "corps", 9, 24, x, z)
        T_([(2.52, 80.6), (2.75, 81.0), (2.75, 82.2), (2.52, 82.6)], "cuivre_", 9, 22, x, z)
        L.append(net(H.blob((x, -83.0, ZC + z), (1.35, .5, 1.35), "braise", sub=2), 0))
        T_([(1.72, 74.0), (1.95, 75.2), (1.95, 77.4), (1.72, 78.4)], "braise", 9, 0, x, z)
    T_([(1.8, 25), (1.8, 80), (2.6, 82), (1.2, 86), (.05, 89)], "fer", 8)
    for av, R, m_ in ((41, 8.3, "fonte"), (58, 8.0, "cuivre_"), (72, 8.0, "fonte")):
        T_([(1.0, av - 1.3), (R - .5, av - 1.3), (R, av - .8), (R, av + .8), (R - .5, av + 1.3), (1.0, av + 1.3)], m_, 18, 20)
        for i in range(6):
            a = i * TAU / 6
            L.append(net(H.blob((math.cos(a) * (R - .2), -av, ZC + math.sin(a) * (R - .2)), (.95, .8, .95), "laiton", sub=1), 20))
    # Capot de tole au-dessus des canons, ajoure
    U, W = np.meshgrid(np.linspace(-1.12, 1.12, 13), np.linspace(27, 55, 9))
    G = np.stack([np.sin(U) * 9.6, -W, ZC + np.cos(U) * 9.6], 2)
    L.append(coque(G, "tole", "fonte", (0, -41, ZC), .8, .9, .3, .16, -.4, 12, 8, False, (1, 1, 1, 1), angle=18))
    for i in range(3):
        for a in (-.62, 0, .62):
            y = -32.5 - i * 8.2
            p = A3(math.sin(a) * 10.35, y, ZC + math.cos(a) * 10.35)
            L.append(net(tube([p + (0, 2.4, 0), p + (0, 1.6, 0), p - (0, 1.6, 0), p - (0, 2.4, 0)], [.2, .75, .75, .2], 6, M["braise"]), 0))
    # Mortier : bouche evasee, cercles, tourillons, secteur dente
    zm = -10.5
    T_([(.1, 13.0), (3.4, 13.4), (5.6, 15.5), (6.6, 19), (6.6, 35), (7.2, 39), (8.8, 43.5), (9.4, 46.5), (9.2, 48.0), (8.0, 48.2), (7.0, 45.0), (6.0, 38), (5.6, 30), (.1, 29)], "fonte", 18, 20, 0, zm)
    for av, R in ((20.5, 7.3), (28.5, 7.3), (36.5, 7.5)):
        T_([(R - .7, av - 1.3), (R, av - .8), (R, av + .8), (R - .7, av + 1.3)], "cuivre_", 18, 20, 0, zm)
    L.append(anneau_((0, -46.4, ZC + zm), (1, 0, 0), (0, 0, 1), 9.2, 1.05, "cuivre_", 29, 7, 22))
    L.append(net(H.blob((0, -36, ZC + zm), (5.6, 2.0, 5.6), "braise", sub=2), 0))
    L.append(net(H.blob((0, -37.6, ZC + zm), (2.8, 1.0, 2.8), "braise2", sub=2), 0))
    for s in (1, -1):
        c = A3(s * 8.6, -24.5, ZC - 2.0)
        L += engrenage(c, (s, 0, 0), 5.4, 12, .7, "cuivre_", "laiton")
        L += engrenage(c + (0, 7.4, -1.8), (s, 0, 0), 2.9, 8, .7, "fer", "laiton", False)
        L.append(poutre([c + (0, 0, 1.0), c + (-s * .4, -.5, -8.6)], [1.5, 1.9], [.9], "fer", (s, 0, 0), 3, 10, 5, 20))
        L += boulons([c + (s * .6, -.5, -8.0)], [(s, 0, 0)], 1.7, "laiton")
        L.append(net(tube(spline([(s * 6.0, 12, ZC - 6.0), (s * 7.6, 2, ZC - 8.8), (s * 6.4, -10, ZC - 9.2), (s * 5.4, -17, ZC - 9.4)], 14), .8, 7, M["cuivre_"]), 24))
    # Poignee de transport, hausse
    h = ZC + 9.0
    L.append(net(tube(spline([(0, 9, h - 1), (0, 8.6, h + 5.4), (0, 4, h + 8.0), (0, -9, h + 8.0), (0, -13.6, h + 5.0), (0, -14, h - 1)], 26), 1.0, 7, M["fer"]), 24))
    L.append(poutre([(0, 3.6, h + 8.0), (0, -2.5, h + 8.5), (0, -8.6, h + 8.0)], [1.7], [1.7], "cuirb", (0, 0, 1), 3, 12, 6, 24))
    # Tambour de munitions a gauche, bande qui pend
    c = A3(12.4, 4.5, ZC - .5)
    L += [tour([(1.0, -4.6), (6.6, -4.4), (7.6, -3.4), (7.6, 3.4), (6.6, 4.4), (1.0, 4.6)], "tole", "x", c, 16, angle=20), tour([(7.4, -1.0), (8.1, -.7), (8.1, .7), (7.4, 1.0)], "fonte", "x", c, 16), tour([(1.0, 4.4), (3.0, 4.6), (3.0, 5.6), (1.0, 5.9)], "cuivre_", "x", c, 10)]
    L += boulons([c + (4.5, math.cos(a) * 5.0, math.sin(a) * 5.0) for a in np.linspace(0, TAU, 7)[:-1]], [(1, 0, 0)] * 6, .8)
    L += bandeau([(6.6, -4.5, ZC + 2), (9.6, -8.0, ZC + 4), (12.0, -10.6, ZC + 1), (12.8, -11.0, ZC - 7), (12.0, -10.4, ZC - 15), (12.6, -9.4, ZC - 23)], (.25, -1, 0), .80)
    # Deux pots d'echappement a droite
    for y, dz in ((10, 0), (4.6, 1.4)):
        L.append(net(tube(spline([(-6.0, y, ZC + 3), (-10.0, y, ZC + 4.0), (-11.6, y + 1.0, ZC + 9.0 + dz), (-12.0, y + 3.0, ZC + 14.0 + dz)], 12), [1.5] * 10 + [1.9, 2.0], 8, M["cuivre2"]), 24))
        L.append(net(H.blob((-12.0, y + 3.1, ZC + 13.9 + dz), (1.45, 1.45, .7), "braise", sub=2), 0))
    ruban_(L, (0, 21, ZC - 4), 24, 2.4, "chiffon", None, 2, (.1, .5, -.85))
    # Pochoir : six encoches de craie sur la tole
    for i in range(6):
        for s in (1, -1):
            x = s * 7.25
            y = 15.4 - i * .95
            L.append(poutre([(x, y, ZC - 3.6), (x, y - .3 * (i % 2), ZC - 1.2)], [.18], [.2], "craie", (0, 1, 0), 4, 5, 2, 20))
    return L


arme_seule = six_soeurs


def vues_arme(c, h):
    c = (0, -32, 9)
    return [("a", 0, 6, 330, (1000, 560), c), ("b", -55, 22, 330, (1000, 560), c), ("c", 180, 6, 330, (1000, 560), c), ("d", -110, 10, 300, (1000, 560), (0, -40, 9))]


# ------------------------------------------------------------------ Tete
def coiffure(v):
    r = np.random.default_rng(44)
    T = [tag(tailler(crane_cheveux(v, A3(*TEINT) * .52 + FEU_ * .30, 7.2, 1.7, -7.2, .18, 0, 3.0, gonfle=.05), 1.6, .4), "head")]      # cotes rases
    cap = v.nu - .4
    N_ = A3(.0, .86, .72)                                                          # la touffe se noue en haut, a l'arriere
    for i in range(13):
        x = -.62 + 1.24 * i / 12
        q = sur_crane(v, cap, [(x, -.90 + .35 * x * x, .56 - .10 * abs(x)), (x * .98, -.50, .90 - .12 * abs(x)), (x * .82, .10, 1.02 - .10 * abs(x)), (x * .42, .62, .92), tuple(N_)], .2, 2.6, n=10)
        q += A3(0, 0, 1) * (np.sin(np.linspace(0, PI, 10)) * (1.5 - 1.3 * abs(x)))[:, None]
        T.append(tag(meche4(q, 1.75 * r.uniform(.85, 1.15), FEU_ * r.uniform(.8, 1.5), FEUC * r.uniform(.6, 1.0), 14, (.40, 1.05, 1.1, .95, .5), ep=.62, vrille=r.uniform(-.15, .15)), "head"))
    for s in (1, -1):                                                              # bord de la touffe : meches qui debordent sur les tempes rasees
        for i in range(5):
            y = -.62 + i * .28
            q = sur_crane(v, cap, [(s * .58, y, .72), (s * .70, y + .26, .64), (s * .60, y + .55, .66)], .5, 1.2, n=5)
            T.append(tag(meche4(q, 1.35, FEU_ * r.uniform(.8, 1.2), FEUC * r.uniform(.6, .9), 8, (.5, 1.1, 1, .7, .05), ep=.5, vrille=s * .3), "head"))
    p = sur_crane(v, cap, [tuple(N_), tuple(N_ * 1.01)], 3.6, 3.6, n=2)[0]
    d = unit(p - (E0 + A3(0, 1.7, 1.5)) + (0, 2.5, 2.0))
    T += tags([net(tube([p - d * 1.6, p - d * .9, p + d * .9, p + d * 1.6], [2.0, 2.5, 2.5, 2.0], 9, M["cuivre_"]), 22), net(tube([p - d * .3, p + d * .3], [2.75, 2.75], 9, M["fonte"]), 22)], "head")
    u = unit(np.cross(d, (1, 0, 0)))
    w = np.cross(d, u)
    for i in range(17):                                                            # queue courte, en flamme
        a = i * 2.399
        f = (u * math.cos(a) + w * math.sin(a)) * math.sqrt((i + .5) / 17)
        l = r.uniform(9, 14.5) * (1.15 - .35 * np.linalg.norm(f))
        q = [p + f * 1.2, p + d * 2.5 + f * 2.4, p + d * l * .55 + f * 4.6 + (0, 1.0, -.4), p + d * l * .85 + f * 6.0 + (0, 3.4, -1.8), p + d * l + f * 6.4 + (0, 6.0, -3.6)]
        T.append(tag(meche4(q, 1.55 * r.uniform(.8, 1.2), FEU_ * r.uniform(1.0, 1.7), FEUC * r.uniform(.8, 1.15), 11, (.7, 1.1, 1, .6, .02), dehors=f + d * .2, ep=.55, vrille=r.uniform(-.5, .5)), "hair"))
    for x0, x1, x2, l in ((2.6, 5.4, 6.9, 5.5), (1.2, 3.6, 5.2, 3.0)):               # deux meches au front
        X = [E0 + (x0, -6.6, 9.0), E0 + (x1, -8.6, 7.8), E0 + (x2, -7.8, 4.6), E0 + (x2 + .6, -7.4, 6.0 - l)]
        T.append(tag(meche4(X, 1.0, FEU_ * 1.4, FEUC, 10, (.4, 1, .9, .6, .03), vrille=.4), "head"))
    # Lunettes de soudeuse relevees sur le front
    for s in (1, -1):
        c = E0 + A3(s * 3.35, -8.35, 6.7)
        n = unit(A3(s * .22, -1, .52))
        T += tags([net(tube([c - n * 1.8, c - n * .4, c + n * 1.0, c + n * 1.5, c + n * 1.5], [2.5, 2.75, 2.75, 2.4, 2.0], 14, M["cuivre_"]), 22), net(tube([c - n * .2, c + n * .5], [3.0, 3.0], 14, M["fonte"]), 20)], "head")
        T += tags([net(q, 0) for q in cabochon(tuple(c + n * 1.15), 2.05, 2.05, "lueur", None, tuple(n), .45, 14)], "head")
        e = unit(np.cross(n, (0, 0, 1)))
        b_ = np.cross(e, n)
        a_ = np.linspace(.5, 1.5, 7)
        T.append(tag(net(tube([c + n * 1.62 + (e * math.cos(x) + b_ * math.sin(x)) * 1.35 for x in a_], [.03, .14, .20, .22, .20, .14, .03], 5, M["eclat"]), 0), "head"))
    T.append(tag(net(tube([E0 + (-1.3, -9.3, 7.2), E0 + (1.3, -9.3, 7.2)], [.5, .5], 6, M["fer"]), 20), "head"))
    th = np.linspace(.62, TAU - .62, 40)
    P = sur_crane(v, v.nu - .7, [(math.sin(a), -math.cos(a), .52 - .10 * (1 - math.cos(a)) * .5) for a in th], .5, .5, n=40)
    T.append(tag(ruban(P, 1.15, "cuirn", None, (0, 0, 1), "head", 0, .5, .3, 40, dehors=tuple(E0 + A3(0, 1.7, 1.5))), "head"))
    for i, (z, dy) in enumerate(((-1.6, .2), (.0, 1.2), (1.4, 1.6))):                  # anneaux de cuivre a l'oreille gauche
        c = E0 + A3(8.3, 1.0 + dy, z)
        T.append(tag(anneau_(c, (1, 0, 0), (0, 0, 1), .75, .17, "laiton", 13, 5), "head"))
    return T


# ------------------------------------------------------------------ Le champion
def champion44():
    reset()
    rig("Quinn")
    matieres_()
    bd.PLANS.clear()
    bd.PLANS.update(toile=6.0, tole=5.5, debardeur=6.0, cuirb=5.0, piece=5.0, cuirn=5.0)
    o = []
    k = Chair(o, "femme", {"pelvis": 1.10, "spine": 1.14, "chest": 1.14, "clav": 1.20, "neck": 1.06, "upper": 1.50, "fore": 1.46, "mi": 1.36, "hand": 1.16, "thigh": 1.14, "shin": 1.14, "foot": 1.12, "toes": 1.10})
    suie, cic, ride = (.080, .055, .050), (.800, .500, .400), (.270, .125, .095)
    v, T = tete4(k, TEINT, dict(menton=(0, .10, .75), menton2=(-.45, .10, .65), angle=(-.45, 0, .55), arcade=(0, .50, .15), racine=(.05, .35, -.05), nez=(0, .50, .60), base_nez=(.05, .30, .45), aile=(-.08, .20, .38), pommette=(.40, -.30, .15), joue=(0, -.10, .20), bouche=(-.10, 0, .45), levre=(0, -.45, .55), coin_ext=(.22, .05, .16)), 13000, 1.04,
                 retouche=sourire(.85, .55), iris=(.420, .230, .060), sourcil=FEU_ * .62, levres=(.430, .165, .120), fard=(.120, .070, .060), cils=True, fronce=.34, epais=1.25, taches=60,
                 marques=[([(-1.05, -8.35), (-.55, -9.4), (-.95, -10.6)], [.05, .20, .05], cic, .95, False), ([(-1.0, -8.6), (-.35, -8.8)], [.07, .02], cic, .9, False), ([(-1.05, -9.6), (-.40, -9.75)], [.07, .02], cic, .9, False),
                          ([(3.6, -2.6), (5.0, -3.3), (6.2, -3.0)], [.12, .40, .10], suie, .50, False), ([(-5.6, -3.6), (-4.6, -5.0)], [.35, .12], suie, .45, False), ([(-1.2, -1.1), (.2, -1.35), (1.3, -1.0)], [.05, .20, .05], suie, .40, False),
                          ([(1.8, -3.0), (2.6, -4.6), (3.0, -5.8)], [.02, .07, .02], ride, .7, True), ([(-3.4, 3.5), (-3.75, 2.35)], [.12, .06], TEINT, .95, False)])
    T += coiffure(v)
    log("tete")
    tv, D = k.vt, k.T
    # Bras et gorge nus, debardeur epais, plastron de tole rouge
    o.append(chair_h(k, TRONC, lambda p: (p[:, 2] > 134) & ~((p[:, 2] > 146) & (np.abs(p[:, 0]) < 13)), TEINT, "auto", .6, nom="gorge"))
    o.append(chair_h(k, BRAS + AVANT, None, TEINT, "auto", .6, nom="bras"))
    corsage(k, D, lambda a: 143.0 - 4.5 * np.exp(-(a / .52) ** 4) - 7.5 * sstep(.70, 1.15, np.abs(a)) + 3.0 * sstep(2.2, 2.8, np.abs(a)), lambda a: 108.0 + 0 * a, "debardeur", "bande", .7, .5, 0, .3, None, .7, lisse=.9)
    o += echarpe(((149.6, 8.9, 2.0, 1.6),), "chiffon")
    p = A3(6.0, -8.8, 147.6)
    o.append(tag(tailler(H.blob(tuple(p), (1.9, 1.7, 1.7), "chiffon", sub=3), 1.7, .8), "chest"))
    for dx, l, w_ in ((3.4, 9.0, 2.2), (6.6, 7.0, 1.9)):
        o.append(ruban([p, p + (dx * .4, -1.4, -l * .35), p + (dx * .8, -1.6, -l * .7), p + (dx, -1.0, -l)], w_, "chiffon", None, (1, 0, .2), "chest", .10, .4, .4, 14, [.4, .9, 1.0, .10], vrille=[0, .3, -.2], dehors=(0, 30, 140)))
    plastron(o, k, tv, D)
    corsage(k, D, lambda a: 113.5 + 0 * a, lambda a: 97.0 + 0 * a, "cuirb", "cuirn", 1.3, .7, 0, .3, None, .6, lisse=.9)
    for z in (103.0, 108.6):
        o.append(bague(tv, D, z, 1.1, 0, .5, "cuirn", None, 3.2, .5, t="belly", bord=.2))
        p = tv.onto(D, [(-5.5, 0, z)], (0, -1, 0), 4.0)[0]
        o += tags(boucle4(p, (0, -1, 0), (1, 0, 0), 1.5, 1.5, "laiton", .32), "belly")
    # Bras gauche : tatouage, bandage, gant de cuir
    ax = (tuple(k.b), tuple(k.a))
    for t_, w in ((.30, .60), (.38, .32), (.72, .45)):
        trace_peau(k.vb, k.A, *ax, [(-3.4, t_), (-1.5, t_ + .012), (0, t_), (1.5, t_ + .012), (3.4, t_)], w, "encre", t="upperarm_l", k=k, cotes="l", bouts=(1, 1), n=34)
    for i in range(6):
        a = -2.6 + i * 1.02
        trace_peau(k.vb, k.A, *ax, [(a, .42), (a + .28, .50), (a + .02, .58), (a + .26, .68)], 1.0, "encre", t="upperarm_l", k=k, cotes="l", bouts=(1, .7, .05), n=11)
    for q in bandage(k.vb, k.A, k.c, k.b, .04, .30, 4, 1.7, "bande", .5, 5):
        k.membre(q, "lowerarm_l", "l")
    k.membre(gaine(k.vb, k.A, k.c, k.b, (.34, .80), .9, "cuirb", "cuirn", 0, 0, (), 12, 40, .6, .7, (1, 1), dos=True, nv=9), "lowerarm_l", "l")
    for t in (.44, .68):
        anneau_membre(k, k.vb, k.A, k.c, k.b, t, .9, 1.5, "cuirn", "laiton", .5, .22, "lowerarm_l", "l")
    o.append(main_(k, 1, "cuirb", None, .22, .45))
    o.append(main_(k, -1, "cuirn", None, .25, .45))
    exosquelette(k)
    # Ceinture d'outils
    o.append(bague(tv, D, 97.5, 2.7, 1.6, .9, "cuirn", "laiton", 2.2, .9, t="pelvis", bord=.4))
    p = tv.onto(D, [(0, 0, 97.4)], (0, -1, 0), 3.6)[0]
    o += tags(boucle4(p, (0, -1, 0), (1, 0, 0), 4.0, 3.2, "laiton", .62), "pelvis")
    o += tags(engrenage(p + (0, -.6, 0), (0, -1, 0), 2.1, 8, .35, "cuivre_", "laiton", False), "pelvis")
    o += poche_((-17.4, -5.4, 91.0), 3.4, 2.3, 4.4, "cuirb", "cuirn")
    for q in tourne([place(x, (0, 0, 0), (0, 0, 52), 1.12) for x in tourne(pince_(), (0, 0, 0), (180, 0, 0))], (0, 0, 0), (0, -8, 0)):
        o.append(tag(bouge([q], (22.5, -7.0, 88.0))[0], "pelvis"))
    o += tags(chaine_([(16.5, -5.0, 97.5), (18.8, -6.2, 95.5), (21.6, -7.0, 90.0)], .95, "fer", .62), "pelvis")
    ch = dechire(12, 4, (0, 3.5), 2)
    f = lambda u, w: ((u * 2 - 1) * (4.0 + 1.0 * w) - 10.0 - 1.5 * w, -14.8 - 4.0 * w + 1.4 * (u * 2 - 1) ** 2 + .7 * pli(u * 9) * w, 96 - (25 + 3 * ch(u) * .4) * w)      # chiffon passe dans la ceinture
    o.append(pan(f, "chiffon", None, 16, 13, .5, .7, (0, 30, 70), "skirt", .26, (0, 0, 0, 0), None, None, 12, 14))
    # Pantalon de travail, pieces aux genoux, genouilleres de tole, gros godillots
    k.membre(fourreau(k.g + (0, 0, -19), k.h + (.4, 0, 0), (0, 1), ([0, .05, .12, .26, .45, .75, 1], [7.4, 8.9, 9.6, 9.2, 9.9, 11.6, 11.8]), "toile", None, 5, .9, 34, 54, fronce=((.10, .09, 40, 1.2), (.26, .08, 44, .8), (.84, .12, 32, .8)), seed=3, nv=30))
    F = chausse(k, "cuirb", "sombre", 37, 0, 1.14)
    vj = k.vj
    k.membre(tailler(plaque(vj, F, .1, 1.5, np.maximum(vj.Z - 2.8, .02 - vj.Z), "sombre", 1500, .3), 3.0, .6), "foot_l")
    k.membre(tailler(plaque(vj, F, .2, 1.4, np.maximum(vj.Y + 11.5 + .3 * vj.Z, 1.8 - vj.Z), "fonte", 1300, .3), 3.0, .8), "foot_l")
    for z in (11.5, 15.5, 19.5, 23.5, 27.5):
        P = vj.onto(F, [(k.g[0] * (z / 50) + k.p[0] * (1 - z / 50) + s * 2.4, 0, z + 1.2 * s * (-1) ** int(z // 4)) for s in (-1, 0, 1)], (0, -1, 0), .8)
        k.membre(net(tube(P, .36, 5, M["bande"]), 22), "calf_l")
    sangles_nettes(k, F, (31.0,), "cuirn", "laiton", 1.4)

    def genou(u, w):
        x, z = u * 2 - 1, 6.6 - 13.6 * w
        r_ = 10.6 + 1.9 * np.cos(np.clip(z / 8.5, -1, 1) * PI / 2)
        return k.g[0] + .3 + np.sin(x * .86) * r_, k.g[1] - np.cos(x * .86) * r_, k.g[2] + 1.0 + z * (1 - .22 * x * x)
    U, W = np.meshgrid(np.linspace(0, 1, 15), np.linspace(0, 1, 11))
    G = np.moveaxis(np.array(genou(U, W)), 0, -1)
    k.membre(coque(G, "tole", "fonte", tuple(k.g + (0, 6, 0)), 1.0, 1.0, .34, .2, -.5, 14, 10, False, (1, 1, 1, 1), angle=18), "calf_l")
    for i, j_ in ((1, 2), (1, 12), (9, 2), (9, 12)):
        k.membre(net(H.blob(tuple(G[i, j_] + unit(G[i, j_] - k.g) * 1.1), (.85, .85, .85), "laiton", sub=1), 20), "calf_l")
    k.membre(bande_(G, k.g + (0, 6, 0), (.36, .20), (.64, .80), .05, .05, 1.05, "craie"), "calf_l", "l")
    for w_ in (-.5, .5):
        anneau_membre(k, vj, k.L, k.g + (0, 0, w_ * 11), k.g + (0, 0, w_ * 11 + 5), .5, .8, 3.0, "cuirn", None, .5, .2, "calf_l", "lr")
    # Fourreau d'outils sur la cuisse droite
    anneau_membre(k, vj, k.L, k.g, k.h, .56, 1.3, 3.0, "cuirn", "laiton", .5, .3, "thigh_l", "r")
    for i in range(3):
        a = .55 + i * .34
        q = k.g + (k.h - k.g) * .52 + A3(math.sin(a), -math.cos(a), 0) * 12.4
        for x in cartouche(q, (0, 0, 1), 1.35):
            k.membre(x, "thigh_l", "r")
    chaudiere(o, tv, D)
    o += [to_hand(q, -1) for q in six_soeurs()]
    log("corps")
    return o, T


def plastron(o, k, tv, D):
    """Une tole de chaudiere rouge, decoupee et cintree au marteau ; pochoir de craie, pieces rivetees."""
    n, m = 14, 41
    w, u = np.linspace(0, 1, n)[:, None], np.linspace(-1, 1, m)[None]
    zt = 140.0 - 4.0 * np.exp(-(u / .34) ** 4) - 5.5 * sstep(.62, 1.0, np.abs(u))
    zb = 113.5 - 1.8 * np.exp(-(u / .5) ** 2) + 2.4 * np.abs(u) ** 2
    G = enroule(tv, D, (0, -1, 70), (0, -1, 170), u * 1.36, (zt + (zb - zt) * w - 70) / 100, 3.3, 34, 2.4)
    G[..., 1] -= 1.2 * np.exp(-(u / .16) ** 2) * np.sin(w * PI * .9 + .2)
    c = A3(0, 0, 127)
    o.append(tag(coque(G, "tole", "fonte", tuple(c), 1.2, 1.3, .5, .26, -.7, 38, 14, False, (1, 1, 1, 1), angle=18), "chest"))
    N = unit(G - c)
    for i, j_ in ((1, 2), (1, 9), (1, 31), (1, 38), (6, 2), (6, 38), (12, 3), (12, 11), (12, 20), (12, 29), (12, 37)):
        o.append(tag(net(H.blob(tuple(G[i, j_] + N[i, j_] * 1.4), (1.0, 1.0, 1.0), "laiton", sub=2), 20), "chest"))
    for i in range(3):                                                             # chevrons de chantier, a droite
        x = .13 + .085 * i
        o.append(tag(bande_(G, c, (x, .84), (x + .13, .16), .017, .017, 1.32, "craie", 9), "chest"))
    P = bil(G, *np.meshgrid(np.linspace(.60, .84, 9), np.linspace(.36, .80, 6))) + 0   # piece rapportee, a gauche
    o.append(tag(coque(P + unit(P - c) * 1.1, "cuivre2", "fer", tuple(c), .6, .5, .2, .12, -.2, 9, 6, False, (1, 1, 1, 1), angle=18), "chest"))
    for i, j_ in ((0, 0), (0, 4), (0, 8), (5, 0), (5, 4), (5, 8)):
        q = P[i, j_] + (P[2 + i // 5, 4] - P[i, j_]) * .12
        o.append(tag(net(H.blob(tuple(q + unit(q - c) * 1.9), (.55, .55, .55), "fer", sub=1), 20), "chest"))
    for s in (1, -1):                                                              # bretelles, croisees derriere
        q = np.concatenate([[tuple(G[1, 20 + s * 10] + N[1, 20 + s * 10] * 1.6)], [(s * 11.5, -6.5, 146.0), (s * 11.8, 1.5, 151.0), (s * 9.5, 9.5, 147.0), (s * 3.0, 14.0, 134), (-s * 5.5, 13.6, 119), (-s * 9.0, 12.4, 109)]])
        o.append(ruban(q, 2.1, "cuirn", "laiton", (1, 0, 0), "chest", 0, .75, .4, 34, dehors=(0, 0, 128)))
        o += tags(boucle4(q[0] + (0, -1.0, .8), (s * .1, -1, .5), (1, 0, 0), 2.3, 1.9, "laiton", .42), "chest")


def exosquelette(k):
    """Bras droit : armature de cuivre a verins, modelee a gauche puis retournee."""
    a, b, c = k.a, k.b, k.c
    R = lambda q, t: k.membre(q, t, "r")
    ua, uf = unit(b - a), unit(c - b)
    f = A3(0, -1, 0)
    out = lambda u: unit(A3(0, 0, 1) - u * u[2])                                   # vers le haut et le dehors
    na, nf = out(ua), out(uf)
    na = unit(na + A3(.35, 0, 0))
    na = unit(na - ua * (na @ ua))
    # Epaule : dome de cuivre, engrenage
    S = a + A3(-1.0, 0, 1.5)

    def dome(u, w):
        x = (u * 2 - 1) * 1.28
        q = w * 17.0 - 6.0 + 1.4 * np.cos(x * 1.2) * w
        r_ = 10.6 - .016 * (q - 3) ** 2
        P = S + A3(.82, 0, -.57) * q[..., None] + f * (-np.sin(x) * r_)[..., None] + A3(.57, 0, .82) * (np.cos(x) * r_ - 2.0)[..., None]
        return np.moveaxis(P, -1, 0)
    U, W = np.meshgrid(np.linspace(0, 1, 21), np.linspace(0, 1, 13))
    G = np.moveaxis(np.array(dome(U, W)), 0, -1)
    R(coque(G, "cuivre_", "fonte", tuple(S - (0, 0, 8)), 1.1, 1.1, .42, .24, -.6, 20, 12, False, (1, 1, 1, 1), angle=18), "pad_l")
    Cg = S - A3(0, 0, 8)
    for i, j_ in ((1, 3), (1, 10), (1, 17), (11, 3), (11, 10), (11, 17)):
        R(net(H.blob(tuple(G[i, j_] + unit(G[i, j_] - Cg) * 1.3), (.95, .95, .95), "laiton", sub=1), 20), "pad_l")
    p = G[6, 5] + unit(G[6, 5] - Cg) * 1.4                                          # face avant (x < 0 : devant)
    p = p if p[1] < S[1] else G[6, 15] + unit(G[6, 15] - Cg) * 1.4
    for q in engrenage(p, unit(p - Cg), 4.4, 11, .6, "fonte", "laiton"):
        R(q, "pad_l")
    R(bande_(G, Cg, (.62, .12), (.62, .88), .035, .035, 1.15, "craie"), "pad_l")
    # Rails du bras, devant et derriere ; coude a double engrenage
    for s in (1, -1):
        A0, B0 = a + ua * 8.0 + f * s * 8.8 + na * 1.5, b + f * s * 8.2 + na * .8
        R(poutre([A0, (A0 + B0) / 2 + f * s * .7, B0], [1.0], [1.7], "cuivre_", tuple(f * s), 3, 9, 8, 20), "upperarm_l")
        for q in engrenage(B0 + f * s * .8, f * s, 5.0, 12, .75, "cuivre2" if s < 0 else "cuivre_", "laiton"):
            R(q, "lowerarm_l")
        C0 = c - uf * 2.0 + f * s * 6.6 + nf * .4
        R(poutre([B0 + f * s * .2, (B0 + C0) / 2 + f * s * .8, C0], [1.0, 1.1, .8], [1.8, 1.8, 1.3], "cuivre_", tuple(f * s), 3, 9, 8, 20), "lowerarm_l")
        for q in boulons([B0 + (C0 - B0) * t + f * s * 1.6 for t in (.42, .66, .90)], [f * s] * 3, .8):
            R(q, "lowerarm_l")
    for t, off in ((.34, 2.2), (.66, 2.0)):
        anneau_membre(k, k.vb, k.A, b, a, t, 1.4, off, "fonte", "cuivre_", .8, .35, "upperarm_l", "r")
    for t, off in ((.18, 1.9), (.52, 1.9), (.82, 2.0)):
        anneau_membre(k, k.vb, k.A, c, b, t, 1.5, off, "fonte", "cuivre_", .8, .35, "lowerarm_l", "r")
    # Verin au-dessus du bras, tuyau rougeoyant sur l'avant-bras
    P0, P1 = a + ua * 9.0 + na * 9.6, b + na * 8.0 + ua * 3.0
    d = unit(P1 - P0)
    R(net(tube([P0, P0 + d, P0 + d * 12, P0 + d * 12.8], [1.5, 2.1, 2.1, 1.3], 10, M["fonte"]), 22), "upperarm_l")
    for x in (1.5, 11.2):
        R(net(tube([P0 + d * (x - .6), P0 + d * (x + .6)], [2.45, 2.45], 10, M["cuivre_"]), 22), "upperarm_l")
    R(net(tube([P0 + d * 12, P1], [.85, .85], 7, M["tranchant"]), 22), "upperarm_l")
    R(net(H.blob(tuple(P1), (1.9, 1.9, 1.9), "laiton", sub=2), 20), "lowerarm_l")
    Q = [b + nf * 7.6 + uf * 1.0, b + nf * 9.4 + uf * 6.0, b + nf * 8.6 + uf * 13.0, c + nf * 6.4 - uf * 3.5]
    R(net(tube(spline(Q, 16), [1.0, 1.5, 1.7, 1.7, 1.7, 1.7, 1.7, 1.7, 1.7, 1.7, 1.7, 1.7, 1.6, 1.5, 1.3, 1.0], 8, M["cuivre2"]), 24), "lowerarm_l")
    S_l = spline(Q, 40)
    for i in (9, 14, 19, 24, 29):
        n_ = unit(S_l[i] - (b + uf * ((S_l[i] - b) @ uf)))
        R(net(H.blob(tuple(S_l[i] + n_ * 1.15), (1.0, .75, .9), "braise", sub=1), 0), "lowerarm_l")
    # Plaque du dos de la main
    m_ = c + uf * 5.0 + nf * 2.9
    R(poutre([m_ - uf * 3.8, m_, m_ + uf * 3.6], [3.4, 3.8, 3.2], [.7], "cuivre_", tuple(nf), 3, 10, 6, 20), "hand_l")
    for q in boulons([m_ + uf * 1.8 + f * s * 1.7 + nf * .6 for s in (1, -1)], [nf] * 2, .8):
        R(q, "hand_l")


def chaudiere(o, tv, D):
    """Petite chaudiere au dos : cuve de cuivre, foyer grille, manometre, deux cheminees."""
    c = A3(0, 23.0, 126.0)
    L = [tour([(1.0, -17.4), (6.0, -17.0), (8.8, -14.6), (9.4, -12.0), (9.4, 11.0), (8.6, 14.0), (5.6, 16.6), (2.4, 17.6), (.05, 17.8)], "cuivre_", "z", c, 18, angle=20)]
    for z, r in ((-12.6, 10.0), (-1.0, 9.9), (10.8, 10.0)):
        L.append(tour([(r - .8, z - 1.4), (r, z - .9), (r, z + .9), (r - .8, z + 1.4)], "fonte", "z", c, 18))
        for i in range(9):
            a = -.2 + i * (PI + .4) / 8
            L.append(net(H.blob(tuple(c + A3(math.cos(a) * r, math.sin(a) * r, z)), (.8, .8, .8), "laiton", sub=1), 20))
    # foyer : porte ronde, barreaux, braise
    p = c + A3(0, 9.3, -6.6)
    L += [net(tube([p - (0, 1.0, 0), p + (0, .9, 0), p + (0, 1.3, 0)], [5.0, 5.0, 4.3], 16, M["fonte"]), 20), net(H.blob(tuple(p + (0, .9, 0)), (3.9, .8, 3.9), "braise", sub=2), 0), net(H.blob(tuple(p + (0, 1.5, 0)), (1.9, .5, 1.9), "braise2", sub=2), 0)]
    for x in (-2.4, -.8, .8, 2.4):
        L.append(poutre([p + (x, 1.8, -3.9), p + (x, 1.8, 3.9)], [.34], [.42], "fonte", (0, 1, 0), 4, 6, 3, 20))
    L += roue(c + A3(5.6, 9.8, 5.4), (.45, 1, 0), 3.0, .4, "tole", "tole", "laiton", 5, .3, False)[0]
    L += [net(q, 22) for q in cabochon(tuple(c + A3(-4.6, 8.9, 5.6)), 2.6, 2.6, "craie", "laiton", (-.45, 1, 0), .5, 14, .8)]
    L.append(net(pointe([c + A3(-4.4, 9.7, 5.0), c + A3(-5.4, 9.5, 7.2)], .32, .05, "tole", 4, 4), 10))
    for s in (1, -1):                                                              # cheminees au-dessus des epaules
        P = [c + (s * 4.5, 2.0, 13.0), c + (s * 8.0, 2.4, 19.0), c + (s * 11.5, 2.6, 25.0 + 3 * s), c + (s * 13.0, 3.6, 34.0 + 5 * s)]
        q = spline(P, 18)
        L.append(net(tube(q, [2.0] * 14 + [2.2, 2.6, 2.9, 2.9], 9, M["cuivre2"]), 24))
        t = unit(q[-1] - q[-2])
        L.append(net(tube([q[-1] - t * 2.4, q[-1] - t * 1.0, q[-1] - t * .4], [3.1, 3.4, 3.1], 9, M["fonte"]), 22))
        L.append(net(H.blob(tuple(q[-1] - t * .2), (2.3, 2.3, .9), "braise", sub=2), 0))
        for i in (5, 10):
            e = unit(q[i + 1] - q[i])
            L.append(net(tube([q[i] - e * .8, q[i] + e * .8], [2.6, 2.6], 9, M["laiton"]), 22))
    o += tags(L, "chest")


if __name__ == "__main__":
    heros4.VUES = heros4.VUES + (("cote", 188, 6, 560, (820, 1000), (0, 0, 98)),)
    principal2(globals())
