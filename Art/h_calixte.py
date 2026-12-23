"""Calixte, l'Archere de Verre : tireuse de Hautegarde, arc-cathedrale et plastron en verriere (voir CHAMPIONS_60.md, 43).

Lancer : pool.ps1 'h_calixte:croquis43' | 'h_calixte:champion43' | 'h_calixte:arme43'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from lot10 import *
from h_ferreol import anneau_membre, boulons, poche_
from h_hilda import repere_etoffe, tresse
from h_marla import baudrier, gaine, seul, tourne, tournee

brancher(sys.modules[__name__])
SQUELETTE = "Quinn"
TEINT = (.790, .565, .470)
CHAT, CHATC = A3(.105, .046, .022), A3(.370, .185, .080)
CR = A3(0, 1.7, 1.5)                                                            # centre du crane, relatif aux yeux


# ------------------------------------------------------------------ Matieres et outils du verre
def rosaces(nom="rosaces", res=384):
    """Motif repetable : une rose gothique dans un cercle, un losange aux quatre coins."""
    y, x = np.meshgrid((np.arange(res) + .5) / res * 2 - 1, (np.arange(res) + .5) / res * 2 - 1, indexing="ij")
    r, a = np.hypot(x, y), np.arctan2(y, x)
    aa = 3.0 / res
    t = lambda d, e: np.clip(.5 - (np.abs(d) - e) / aa, 0, 1)
    A = np.maximum(t(r - .74, .030), t(r - .20, .026))
    for i in range(8):
        q = i * TAU / 8
        A = np.maximum(A, t(np.hypot(x - .47 * math.cos(q), y - .47 * math.sin(q)) - .17, .024))
    for sx in (-1, 1):
        for sy in (-1, 1):
            A = np.maximum(A, np.clip(.5 - (np.abs(x - sx) + np.abs(y - sy) - .16) / aa, 0, 1))
    motif(nom, A.astype(np.float32))


def matieres_():
    mats3(cuirg=CUIR_((.085, .130, .205)), cuirn=CUIR_((.036, .050, .082)), cape=S_((.720, .765, .840)), doublure=S_((.110, .260, .480)), lin=S_((.560, .590, .640)), manche=S_((.170, .245, .365)), chausses=S_((.075, .092, .135)), botte=CUIR_((.060, .088, .140)),
          argent2=((.560, .600, .680), dict(rough=.26, metal=1.0, edge=1.8, scale=.05, ao=5, bump=.05, cavity=.9)), lueur=GLOW_((.24, .68, 1.0)), eclat=GLOW_((1, 1, 1)))
    acier_("tranchant", (.460, .500, .580), rough=.18, lo=.80, hi=1.30)
    acier_("corps", (.052, .066, .098), rough=.32)
    acier_("plomb", (.150, .175, .225), rough=.34, lo=.55, hi=1.9)
    for n, c, r, e in (("verre1", (.050, .200, .400), .12, .10), ("verre2", (.190, .470, .700), .10, .16), ("verre3", (.400, .720, .900), .10, .16), ("reflet", (.74, .89, .98), .15, .20)):
        mk(n, c, r, .05, emis=e, lo=.62, hi=1.45, edge=1.3, scale=.05, ao=4, cavity=.4, genre=None)
    rosaces()
    brode("cape", "rosaces", 9.0, (.150, .360, .620), None, .0, .85)
    brode("chausses", "asanoha", 4.2, (.120, .150, .215), None, .0, .8)
    M["crin"].diffuse_color = (.32, .17, .09, 1)
    for n, c in (("verre1", (.10, .32, .55)), ("verre2", (.32, .62, .85)), ("verre3", (.68, .90, 1)), ("reflet", (1, 1, 1)), ("plomb", (.26, .29, .35)), ("corps", (.11, .13, .17))):
        M[n].diffuse_color = (*c, 1)


def bil(G, u, w):
    """Point de la nappe G (rangs, colonnes) en u, w de 0 a 1."""
    n, m = G.shape[:2]
    a, b = np.clip(np.asarray(w, float), 0, 1) * (n - 1.001), np.clip(np.asarray(u, float), 0, 1) * (m - 1.001)
    i, j = a.astype(int), b.astype(int)
    p, q = (a - i)[..., None], (b - j)[..., None]
    return (G[i, j] * (1 - q) + G[i, j + 1] * q) * (1 - p) + (G[i + 1, j] * (1 - q) + G[i + 1, j + 1] * q) * p


def reflet_(G, c, u0, u1, w0, w1, biais=.0, off=.5, mat="reflet", n=9):
    """Reflet de fenetre pose sur un verre bombe : ruban en biais, effile aux deux bouts."""
    t = np.linspace(0, 1, n)[:, None]
    s = np.linspace(-1, 1, 3)[None]
    e = np.sin(np.clip(t * .94 + .03, 0, 1) * PI) ** .6
    P = bil(G, (u0 + u1) / 2 + s * e * (u1 - u0) / 2 + biais * (t - .5), w0 + (w1 - w0) * t + 0 * s)
    d = unit(P - np.asarray(c, float))
    return coque(P + d * off, mat, None, tuple(c), .14, .1, .04, .04, 0, 3, n, False, (0, 0, 0, 0), angle=30)


def fleche(a, b, r=.42, pointe_=True, plumes=True, L=None, taille=1.0, mat="verre3"):
    """Fleche de verre : fut clair, pointe en lancette, trois ailettes taillees."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = unit(b - a)
    u = unit(np.cross(d, (0, 0, 1)) if abs(d[2]) < .9 else np.cross(d, (0, 1, 0)))
    w = np.cross(d, u)
    out = [net(tube([a, b], [r, r], 6, M["verre2"]), 20)]
    k = taille
    if plumes:
        for i in range(3):
            q = i * TAU / 3 + .5
            e = u * math.cos(q) + w * math.sin(q)
            n_ = np.cross(d, e)
            V = [(1.0, r), (2.6, r + 2.6), (4.0, r + 2.9), (11.0, r + 1.1), (13.0, r * .8)]
            P = [a + d * x * k + e * y * k for x, y in V]
            Q = [a + d * x * k + e * r * .3 for x, y in V]
            m = len(V)
            VV = [p + n_ * .16 * k for p in P + Q] + [p - n_ * .16 * k for p in P + Q]
            F = [(j, j + 1, m + j + 1, m + j) for j in range(m - 1)] + [(2 * m + m + j, 2 * m + m + j + 1, 2 * m + j + 1, 2 * m + j) for j in range(m - 1)] + [(j, 2 * m + j, 2 * m + j + 1, j + 1) for j in range(m - 1)]
            o = mesh("aile", VV, F, M[mat if i else "reflet"])
            bpy_normales(o)
            out.append(net(o, 10))
        out.append(net(tube([a - d * .8 * k, a + d * .6 * k], [r * 1.5, r * 1.5], 6, M["plomb"]), 20))
    if pointe_:
        out.append(net(pointe([b - d * 1 * k, b + d * 2.6 * k, b + d * 10 * k], 2.1 * k, .04, "verre3", 7, 6, (tuple(u), .45), [.25, 1, .02]), 8))
        out.append(net(tube([b - d * 2.4 * k, b - d * .4 * k], [r * 1.7, r * 2.0], 7, M["argent2"]), 20))
    return out


# ------------------------------------------------------------------ L'arc
def rosace_(c, R, nb=8, x=1.0):
    """Rose gothique ajouree dans le plan YZ : cercle, lobes de verre, coeur qui luit des deux cotes."""
    c = np.asarray(c, float)
    p = lambda r, a, h=0.0: c + A3(h, math.cos(a) * r, math.sin(a) * r)
    L = [anneau_(c, (0, 1, 0), (0, 0, 1), R, 1.05 * x, "argent2", 33, 7, 24), anneau_(c, (0, 1, 0), (0, 0, 1), R * .36, .62 * x, "plomb", 21, 6, 24)]
    for i in range(nb):
        a = i * TAU / nb
        L.append(poutre([p(R * .38, a), p(R * .95, a)], [.55 * x, .42 * x], [.9 * x], "plomb", (1, 0, 0), 4, 7, 2, 22))
        b = a + PI / nb
        q = p(R * .665, b)
        for s in (1, -1):
            L += [net(z, 12) for z in cabochon(tuple(q + (s * .20, 0, 0)), R * .185, R * .185, "verre3" if i % 2 else "verre2", None, (s, 0, 0), .55 * x, 10, .2)]
        L.append(anneau_(q, (0, 1, 0), (0, 0, 1), R * .20, .40 * x, "argent2", 13, 5, 24))
    for s in (1, -1):
        L += [net(z, 12) for z in cabochon(tuple(c + (s * .3, 0, 0)), R * .30, R * .30, "lueur", None, (s, 0, 0), .8 * x, 12, .2)]
    return L


def arc_cathedrale():
    """Grand arc : poignee d'acier, rosace, deux branches de verre soutenues par des arcs-boutants, fleches de clocher aux bouts."""
    L = []
    # Poignee
    L += tranche([(0, -7.0, -31), (0, -3.2, -21), (0, 0, -9), (0, 0, 6), (0, -1.8, 15)], [(0, 3.4), (.3, 2.6), (.55, 2.1), (.8, 2.3), (1, 3.4)], [(0, 3.4), (.3, 2.8), (.55, 2.1), (.8, 2.3), (1, 3.4)], [(0, 2.2), (.3, 1.8), (1, 2.1)], [(-1, .3, "argent2"), (-.62, 1, "corps"), (.62, 1, "argent2"), (1, .3, None)], 26, angle=18)
    for i in range(9):
        z = -8.0 + 1.75 * i
        L.append(poutre([(0, 0, z - .8), (0, 0, z + .8)], [2.35], [2.75], "cuirg" if i % 3 else "lin", (0, 1, 0), 3, 12, 3, 22))
    for z in (-10.0, 8.4):
        L.append(poutre([(0, -.2, z - .8), (0, -.2, z + .8)], [2.9], [3.5], "argent2", (0, 1, 0), 4, 12, 3, 20))
    L += rosace_((0, -2.6, 21.5), 8.2)
    L += [net(x, 14) for s in (1, -1) for x in cabochon((s * 1.6, -2.8, -20), 1.4, 2.4, "lueur", "argent2", (s, 0, 0), .7, 10, .45)]
    # Branche du haut, puis son reflet vers le bas
    C = [(0, -5.5, 28), (0, -14.5, 42), (0, -17.5, 58), (0, -11.0, 76), (0, 2.5, 90), (0, 9.5, 99), (0, 8.0, 110)]
    n = 60
    wa, wb = [(0, 3.6), (.2, 4.6), (.5, 3.9), (.8, 2.6), (.93, 1.8), (1, .1)], [(0, 3.6), (.2, 4.2), (.5, 3.4), (.8, 2.2), (.93, 1.6), (1, .1)]
    ep = [(0, 2.0), (.3, 1.7), (.8, 1.1), (1, .15)]
    B = tranche(C, wa, wb, ep, [(-1, .10, "tranchant"), (-.80, .62, "verre1"), (-.30, 1.0, "verre2"), (.12, 1.0, "plomb"), (.26, 1.0, "verre2"), (.58, .75, "verre3"), (.84, .30, "tranchant"), (1, .05, None)], n, angle=14)
    P = spline(np.array(C, float), 80)
    a_, b_ = P[2], P[9]                                                            # bague de pied : le verre sort d'un manchon d'acier
    for x, e in ((0, 1.0), (.55, .8), (1.0, .8)):
        c_ = a_ + (b_ - a_) * x
        u_ = unit(P[9] - P[2])
        B.append(poutre([c_ - u_ * e, c_ + u_ * e], [5.0 + .3 * x], [2.9 - .3 * x], "argent2" if x != .55 else "corps", (1, 0, 0), 3, 12, 3, 20))
    # Arc-boutant devant la branche : quatre travees vitrees, pinacles
    Q = spline(np.array([(0, -12.0, 25.0), (0, -24.5, 40.0), (0, -28.5, 59.0), (0, -20.0, 79.0), (0, -3.5, 92.0)], float), 60)
    B.append(poutre(Q, [1.15, 1.0, .85, .55], [1.2, 1.1, .9, .5], "argent2", (1, 0, 0), 3, 9, 30, 20))
    B.append(poutre([(0, -4.0, 26.5), (0, -8.0, 25.0), (0, -12.4, 25.4)], [1.2], [1.5], "argent2", (1, 0, 0), 3, 9, 6, 20))
    T = np.linspace(.06, .92, 6)
    F_ = lambda t: P[int(np.clip(t, 0, 1) * 62)]                                  # point de la branche en face
    q_ = lambda t: Q[int(np.clip(t, 0, 1) * 59)]
    for i, t in enumerate(T):
        a, b = F_(t * .98), q_(t)
        d = unit(b - a)
        B.append(poutre([a + d * 2.0, b], [.60], [.75], "plomb", (1, 0, 0), 4, 7, 3, 20))
        if 0 < i < 5:                                                            # pinacle a crochets
            l = (0, 8.5, 11.0, 9.5, 7.0)[i]
            B.append(net(pointe([b - d * .6, b + d * l * .35, b + d * l], 1.35, .04, "tranchant", 7, 4, None, [1, .62, .02]), 10))
            B.append(net(H.blob(tuple(b + d * .4), (1.5, 1.5, 1.5), "argent2", sub=1), 20))
            for s in (1, -1):
                u = np.cross(d, (1, 0, 0)) * s
                B.append(net(pointe([b + d * l * .34, b + d * l * .42 + u * 1.3, b + d * l * .54 + u * 1.7], .42, .04, "argent2", 5, 4), 14))
    for i in range(5):                                                            # verre des travees, en lancette
        t0, t1 = T[i] + .012, T[i + 1] - .012
        g = np.linspace(t0, t1, 7)
        G = np.array([[F_(t * .98) + (q_(t) - F_(t * .98)) * x for t in g] for x in (.26, .52, .82 + 0)])
        k_ = 1 - .30 * (np.abs(np.linspace(-1, 1, 7)) ** 2.2)
        G[2] = np.array([F_(t * .98) + (q_(t) - F_(t * .98)) * .90 * a_ for t, a_ in zip(g, k_)])
        B.append(coque(G, ("verre2", "verre3", "verre2", "verre1", "verre2")[i], None, (-60, -14, 60), .34, .2, .05, .05, 0, 7, 3, False, (0, 0, 0, 0), True, angle=12))
        a, b = G[0][2], G[2][3]
        for s in (.30, -.65):
            B.append(net(tube([a + (s, 0, 0), (a + b) / 2 + (s, 0, .6), b + (s, 0, 0)], [.06, .26, .04], 4, M["reflet"]), 0))
    # Fleche de clocher au bout, oeillet de la corde
    B.append(tour([(2.4, -3.0), (2.7, -2.0), (2.0, -.6), (1.9, .6), (2.5, 1.6), (1.5, 2.8)], "argent2", "z", (0, 8.6, 105), 8))
    B.append(net(pointe([(0, 8.0, 107), (0, 6.6, 114), (0, 3.4, 126)], 1.9, .04, "verre3", 8, 6, None, [1, .7, .02]), 8))
    for a in range(4):
        e = A3(math.cos(a * PI / 2 + .78), math.sin(a * PI / 2 + .78), 0)
        B.append(net(pointe([A3(0, 8.4, 107) + e * 1.5, A3(0, 7.9, 110) + e * 2.7, A3(0, 6.8, 115) + e * 2.3], .75, .04, "argent2", 6, 4), 12))
    B.append(anneau_((0, 11.6, 100.5), (0, 1, 0), (0, 0, 1), 1.7, .5, "argent2", 13, 5))
    L += deux(B, 2)
    # Corde : trois brins qui luisent, tranche-fil au milieu
    for i in range(3):
        a = i * TAU / 3
        L.append(net(tube([(.35 * math.cos(a), 12.6 + .35 * math.sin(a), z) for z in (-101, -50, 0, 50, 101)], .22, 4, M["lueur" if i else "eclat"]), 0))
    L.append(net(tube([(0, 12.6, -5.5), (0, 12.6, 5.5)], .75, 7, M["cuirg"]), 20))
    ruban_(L, (0, 7.0, -101), 30, 2.4, "cape", None, 2, (.1, .5, -.9))
    ruban_(L, (0, 7.6, -101), 20, 1.9, "doublure", None, 5, (-.15, .75, -.7))
    return L


arme_seule = arc_cathedrale


def vues_arme(c, h):
    return [("a", 180, 4, 520, (900, 1000), (0, -4, 4)), ("b", -140, 14, 520, (900, 1000), (0, -4, 4)), ("c", -165, 8, 200, (820, 820), (0, -8, 34)), ("d", 175, 6, 200, (820, 820), (0, -4, 96))]


# ------------------------------------------------------------------ Tete
def natte_crane(P, r, c, bout, tours, centre, t="head", seg=78):
    """Natte plaquee sur le crane : trois brins qui se croisent, face tournee vers l'exterieur."""
    P = spline(np.asarray(P, float), seg)
    tg = unit(np.gradient(P, axis=0))
    n_ = unit(P - centre)
    b_ = unit(np.cross(tg, n_))
    a = np.linspace(0, TAU, seg)
    e = np.interp(np.linspace(0, 1, seg), [0, .12, .8, 1], [.35, 1, 1, .8])[:, None]
    out = []
    for d in range(3):
        q = a * tours + d * TAU / 3
        X = P + b_ * (np.cos(q) * r)[:, None] * e + n_ * (np.sin(q * 2) * r * .42)[:, None] * e
        out.append(tag(tailler(meche3(X, r * 1.02, c * (1.0 + .22 * d), bout * .85, seg + 8, (.4, 1, 1, 1, .8), .74, axe=tuple(centre)), 1.5, .6, 18), t))
    return out


def coiffure(v):
    T = [tag(tailler(crane_cheveux(v, CHAT * .95, 7.0, 1.9, -7.4, .7, .0, 5.0, gonfle=.6, faces=4600), 2.4, .85), "head")]
    cap, C = v.nu - 1.0, E0 + CR
    r = np.random.default_rng(43)
    # La grosse natte part du front, passe sur le crane, descend jusqu'a la nuque
    D_ = [(0, -.92, .62), (.02, -.55, .92), (.02, .05, 1.08), (.02, .62, .80), (.03, .95, .20), (.05, .98, -.35)]
    T += natte_crane(sur_crane(v, cap, D_, .4, 1.1, n=12), 1.95, CHAT * 1.25, CHATC, 7.5, C)
    for s in (1, -1):                                                              # cotes tires en arriere, meches larges
        for i in range(6):
            z, y = .66 - i * .19, -.78 + i * .20
            q = sur_crane(v, cap, [(s * (.44 + .10 * i), y, z), (s * (.72 + .05 * i), y + .50, z + .02), (s * .62, .72, z * .55 + .02), (s * .22, 1.0, z * .30 - .10)], .1, 1.3, n=8)
            T.append(tag(meche4(q, 2.0 * r.uniform(.85, 1.1), CHAT * r.uniform(.85, 1.5), CHATC * r.uniform(.6, .95), 10, (.35, 1, 1, .8, .25), ep=.50, vrille=s * .15), "head"))
        for i in range(4):                                                         # nuque
            q = sur_crane(v, cap, [(s * (.98 - .12 * i), .02 + .22 * i, -.42), (s * (.80 - .16 * i), .62, -.40), (s * .20, 1.0, -.42)], .0, .9, n=6)
            T.append(tag(meche4(q, 1.6, CHAT * r.uniform(.8, 1.2), CHATC * .7, 8, (.4, 1, .9, .6, .2), ep=.45), "head"))
    # petite natte de la tempe droite, une bague d'acier
    q = sur_crane(v, cap, [(-.62, -.80, .42), (-.90, -.25, .34), (-.88, .40, .12), (-.45, .92, -.22)], .7, 1.7, n=9)
    T += natte_crane(q, .92, CHAT * 1.5, CHATC * 1.15, 6, C, seg=50)
    # longue natte : de la nuque a l'epaule gauche, puis sur le devant
    P = [E0 + (.6, 10.4, -2.0), E0 + (3.0, 10.8, -8.0), E0 + (8.8, 7.4, -14.0), E0 + (12.4, -.6, -18.0), E0 + (12.6, -9.6, -23.5), E0 + (11.4, -13.0, -33.0), E0 + (10.0, -12.8, -43.0), E0 + (9.4, -12.0, -51.0)]
    T += tresse(P, [2.3, 2.7, 2.8, 2.7, 2.6, 2.3, 1.9, 1.3], CHAT * 1.25, CHATC, 16, "hair", seed=4)
    for i, h_ in ((.0, 0), (5, 0)):
        pass
    e, d = P[-1], unit(P[-1] - P[-2])
    T += tags([net(tube([e - d * 1.4, e - d * .8, e + d * .8, e + d * 1.4], [1.6, 2.0, 2.0, 1.6], 9, M["argent2"]), 22)], "hair")
    T += tags([net(pointe([e + d * 1.0, e + d * 4.0, e + d * 9.5], 1.5, .04, "verre3", 7, 6, None, [.5, 1, .02]), 8)], "hair")
    T += tags([net(q_, 20) for q_ in cabochon(tuple(A3(*P[4]) + (.3, -2.9, .4)), 1.35, 1.35, "lueur", "argent2", (.1, -1, .1), .7, 10, .4)], "hair")
    for x0, x1, x2, l, w_ in ((4.0, 7.2, 8.4, 10.0, .75), (-3.6, -7.0, -8.3, 12.5, .80), (-4.6, -7.8, -8.9, 7.0, .60)):              # meches echappees
        s = 1 if x1 > 0 else -1
        X = [E0 + (x0, -5.2, 9.0), E0 + (x1, -5.6, 6.0), E0 + (x2, -5.2, .6), E0 + (x2 + s * .4, -5.8, -l * .5), E0 + (x2 - s * .8, -6.8, -l)]
        T.append(tag(meche4(X, w_, CHAT * r.uniform(1.0, 1.6), CHATC * 1.1, 12, (.4, 1, 1, .7, .03), vrille=s * .5), "head"))
    # Diademe d'acier : un fil au front et une goutte de verre ; pendant d'oreille
    P = v.onto(v.nu, [(E0[0] + x, 0, E0[2] + 6.6 + .10 * x * x - .8 * math.exp(-(x / 1.2) ** 2)) for x in np.linspace(-5.4, 5.4, 15)], (0, -1, 0), .30)
    T.append(tag(net(tube(P, .22, 5, M["argent2"]), 24), "head"))
    T += tags([net(q_, 10) for q_ in cabochon(tuple(P[7] + (0, -.25, -.7)), .62, 1.0, "lueur", "argent2", (0, -1, .15), .5, 8, .22)], "head")
    for s in (1, -1):
        q = E0 + (s * 8.0, 1.8, -3.4)
        T += tags([net(tube([q, q + (0, 0, -1.4)], .14, 4, M["argent2"]), 20), net(pointe([q + (0, 0, -1.2), q + (0, 0, -3.0), q + (0, 0, -6.0)], .80, .04, "verre3", 6, 6, None, [.1, 1, .03]), 8)], "head")
    return T


# ------------------------------------------------------------------ Le champion
def champion43():
    reset()
    rig("Quinn")
    matieres_()
    bd.PLANS.clear()
    bd.PLANS.update(cuirg=5.0, cuirn=5.0, cape=7.0, lin=4.5, chausses=6.0, botte=5.5)
    o = []
    k = Chair(o, "femme", {"chest": .96, "neck": .92, "spine": .90, "pelvis": .98, "upper": .94, "fore": .94, "mi": .95, "thigh": .97, "shin": .95})
    marque, trait_ = (.44, .20, .16), (.30, .15, .12)
    v, T = tete4(k, TEINT, dict(menton=(0, .15, .95), menton2=(-.75, .15, .85), angle=(-.85, 0, .70), arcade=(0, .55, .25), racine=(0, .20, 0), nez=(-.05, .30, .60), base_nez=(0, .25, .50), aile=(-.28, .18, .42), pommette=(.12, -.35, .15), joue=(-.10, -.10, .20), bouche=(-.10, 0, .55), levre=(0, -.30, .55), front=(0, -.2, .1), coin_ext=(.20, 0, .14)), 11500, 1.03,
                 iris=(.200, .440, .560), sourcil=CHAT * 1.1, levres=(.470, .185, .155), fard=(.260, .230, .300), cils=True, fronce=.36, epais=1.0, taches=46,
                 marques=[([(2.4, 1.0), (3.6, 1.25), (4.9, .85)], [.03, .07, .02], trait_, .5, True), ([(1.75, -3.0), (2.35, -4.2)], [.02, .055], trait_, .35, True),
                          ([(-4.6, -1.9), (-4.1, -2.5), (-3.9, -3.2)], [.05, .20, .04], (.86, .62, .54), .95, False), ([(-5.2, -2.7), (-4.8, -3.2)], [.04, .13, .02], (.86, .62, .54), .9, False), ([(3.6, 3.4), (3.95, 2.3)], [.10, .05], TEINT, .95, False)])
    T += coiffure(v)
    log("tete")
    tv, D = k.vt, k.T
    o.append(chair_(k, TRONC, lambda p: (p[:, 2] > 136) & (p[:, 2] < 151), TEINT, "gorge", .7))
    # Pourpoint de cuir, col droit de lin
    corsage(k, D, lambda a: 143.5 - 3.0 * np.exp(-(a / .5) ** 4) + 2.0 * sstep(1.2, 1.9, np.abs(a)), lambda a: 96.0 - 2.5 * np.exp(-((np.abs(a) - .4) / .25) ** 2), "cuirg", "argent2", .6, .5, 0, .2, None, .55, lisse=.9)
    o.append(tag(col_montant(144.8, 151.6, 9.0, 7.2, "lin", "argent2", .9, .0, bord=.45, ep=.5), "neck"))
    plastron(o, tv, D)
    # Lacage du dos, sangles des flancs
    for z in (104, 109, 114, 119, 124):
        for s in (1, -1):
            a = tv.onto(D, [(s * 2.6, 0, z), (s * -.4, 0, z + 2.6)], (0, 1, 0), 1.6)
            o.append(tag(net(tube(a, .34, 5, M["lin"]), 22), "belly" if z < 121 else "chest"))
    for z, tl in ((106.0, .4), (111.5, -.3)):
        o.append(bague(tv, D, z, 1.0, tl, .5, "cuirn", "argent2", 1.6, .5, t="belly", bord=.22))
        p = tv.onto(D, [(5.0 if tl > 0 else -4.0, 0, z)], (0, -1, 0), 2.4)[0]
        o += tags(boucle4(p, (0, -1, 0), (1, 0, 0), 1.6, 1.6, "argent2", .32), "belly")
    # Bras : manche de lin a gauche, epauliere et brassard de verre a droite
    k.membre(fourreau(k.b + (k.c - k.b) * .10, k.a, (0, 1.02), ([0, .10, .32, .62, .88, 1], [4.7, 6.0, 7.0, 6.9, 6.1, 4.2]), "manche", None, 7, .65, 24, 46, fronce=((.10, .06, 50, .6), (.60, .12, 30, .5)), seed=5, nv=20), "auto", "l")
    k.membre(gaine(k.vb, k.A, k.b, k.a, (-.05, 1.0), .75, "cuirg", None, 3, .25, ((.05, .10, 40, .5),), 16, 30, cotes=(0, 0), seed=3, nv=11), "auto", "r")
    for c_ in (1, -1):
        o.append(main_(k, c_, "cuirg", None, .20, .34))
    k.membre(fourreau(k.c, k.b, (-.02, .88), ([-.02, .10, .45, .88], [4.0, 4.3, 5.9, 6.9]), "cuirg", "argent2", 3, .35, 14, 32, .6, .7, (1, 1), dos=True, seed=8, nv=8), "lowerarm_l", "l")
    for i, t in enumerate((.18, .40, .62)):
        r_ = float(np.interp(t, [.10, .45, .88], [4.3, 5.9, 6.9])) + .7
        k.membre(fourreau(k.c, k.b, (t - .032, t + .032), ([0, 1], [r_, r_]), "cuirn", "argent2", 0, 0, 4, 32, .5, .25, (1, 1), nv=3), "lowerarm_l", "l")
    k.membre(gaine(k.vb, k.A, k.c, k.b, (-.04, .98), .65, "cuirg", None, 2, .2, (), 12, 30, cotes=(0, 0), seed=4, nv=8), "lowerarm_l", "r")
    brassard_verre(k)
    epaules_verre(k)
    # Ceinture, sacoche, pointes de rechange
    o.append(bague(tv, D, 98.5, 2.0, 2.4, -.8, "cuirn", "argent2", 1.9, .8, t="pelvis", bord=.35))
    p = tv.onto(D, [(0, 0, 98.3)], (0, -1, 0), 3.2)[0]
    o += tags([net(q, 20) for q in cabochon(tuple(p), 2.9, 2.9, "verre2", "argent2", (0, -1, 0), 1.2, 12, .7)], "pelvis")
    o += tags([anneau_(p + (0, -1.0, 0), (1, 0, 0), (0, 0, 1), 1.7, .20, "plomb", 15, 4)], "pelvis")
    o += poche_((14.6, -6.6, 92.5), 3.0, 2.1, 3.9, "cuirg", "cuirn", "argent2")
    # Basques de cuir : quatre pans, plus longs derriere ; pan de lin brode devant
    ond = lambda P: .26 * np.clip((99 - P[:, 2]) / 40, 0, 1) ** 1.4
    for a0, a1, l, r1, e_ in ((.30, 1.42, 25, 7.0, .0), (1.36, 2.38, 33, 9.0, .5), (2.30, 3.98, 44, 11.0, 1.0), (3.90, 4.92, 33, 9.0, .5), (4.86, 5.98, 25, 7.0, .0)):
        def bsq(u, w, a0=a0, a1=a1, l=l, r1=r1, e_=e_):
            a = a0 + (a1 - a0) * u
            x = u * 2 - 1
            R = 13.6 + e_ + r1 * w ** 1.1 + .5 * np.cos(x * PI) * w
            return np.sin(a) * R, -1.4 - np.cos(a) * R * .84, 99.5 - (l - 7.0 * np.abs(x) ** 1.7) * w
        q = pan(bsq, "cuirg", "argent2", 14, 13, .7, .9, (0, -1.4, 80), "skirt", ond, (0, 1, 1, 1), "doublure", (.8, .35), 8, 11)
        o.append(q)
    f = lambda u, w: ((u * 2 - 1) * (4.6 + 2.2 * w), -15.4 - 4.2 * w + 1.4 * np.abs(u * 2 - 1) ** 2, 97.5 - (35 + 5.5 * (1 - np.abs(u * 2 - 1))) * w)
    o.append(repere_etoffe(pan(f, "cape", "argent2", 20, 11, .55, .9, (0, 30, 70), "skirt", .28, (0, 1, 1, 1), "doublure", (.8, .4)), (0, -1), 16))
    # Jambes : chausses matelassees, cuissardes de cuir, genoux de verre, greves d'acier
    k.membre(gaine(k.vj, k.L, k.g + (0, 0, -8), k.h + (.4, 0, 0), (0, 1), .9, "chausses", None, 3, .3, ((.14, .08, 46, .6), (.86, .10, 34, .5)), 20, 38, cotes=(0, 0), seed=3, nv=16))
    F = chausse(k, "botte", "sombre", 46, pointe_=1.04, talon=1.6)
    vj = k.vj
    k.membre(tailler(plaque(vj, F, .1, .9, np.maximum(vj.Y + 13.0 + .30 * vj.Z, 1.2 - vj.Z), "argent2", 800, .3), 2.8, .8), "foot_l")
    k.membre(fourreau(k.p, k.g, (.86, 1.10), ([.86, .92, 1.10], [6.3, 7.0, 7.6]), "cuirg", "argent2", 3, .3, 10, 42, .7, .8, (1, 0), dos=True, seed=6, nv=6), "calf_l")
    jambiere(k, F, "corps", "argent2", 9, 34, 1.25, 1.4, 1.3, 5.2, .8, fil=(.6, .35))
    sangles_nettes(k, F, (13, 23), "cuirn", "argent2", 1.0)

    def genou(u, w):
        x, z = u * 2 - 1, 5.6 - 11.0 * w
        r_ = 6.4 + 2.4 * np.cos(np.clip(z / 7, -1, 1) * PI / 2)
        return k.g[0] + .3 + np.sin(x * .95) * r_, k.g[1] - np.cos(x * .95) * r_, k.g[2] + 1.0 + z * (1 - .35 * x * x)
    G = np.stack(np.meshgrid(np.linspace(0, 1, 15), np.linspace(0, 1, 11)), 0)
    G = np.moveaxis(np.array(genou(G[0], G[1])), 0, -1)
    k.membre(coque(G, "verre2", "argent2", tuple(k.g + (0, 6, 0)), .8, .8, .3, .16, -.4, 14, 10, False, (1, 1, 1, 1), angle=22), "calf_l")
    k.membre(net(tube(G[:, 7] + (0, -.9, 0), .38, 5, M["plomb"]), 24), "calf_l")
    k.membre(reflet_(G, k.g + (0, 6, 0), .70, .77, .14, .62, -.08, 1.0), "calf_l")
    # Sangle de cuisse a droite : trois pointes de fleche
    anneau_membre(k, vj, k.L, k.g, k.h, .52, 1.3, 1.7, "cuirn", "argent2", .5, .3, "thigh_l", "r")
    for i in range(3):
        a = -.45 + i * .42 + .55
        c = k.g + (k.h - k.g) * .52
        q = c + A3(math.sin(a), -math.cos(a), 0) * 10.3
        with_ = A3(math.sin(a), -math.cos(a), 0)
        k.membre(net(pointe([q + (0, 0, 3.6), q + (0, 0, 1.4) + with_ * .3, q + (0, 0, -6.5)], 1.35, .04, "verre3", 7, 6, (tuple(with_), .5), [.3, 1, .02]), 8), "thigh_l", "r")
    cape_(o)
    carquois(o, tv, D)
    o += [to_hand(q, -1) for q in arc_cathedrale()]
    log("corps")
    return o, T


def plastron(o, tv, D):
    """Plastron souffle d'une piece, tenu par une armature d'acier comme une verriere."""
    n, m = 17, 41
    w, u = np.linspace(0, 1, n)[:, None], np.linspace(-1, 1, m)[None]
    zt = 142.0 - 3.6 * np.exp(-(u / .40) ** 2) - 4.5 * np.abs(u) ** 4
    zb = 115.5 - 4.2 * np.exp(-(u / .42) ** 2) + 2.6 * np.abs(u) ** 2
    G = enroule(tv, D, (0, -1, 70), (0, -1, 170), u * 1.32, (zt + (zb - zt) * w - 70) / 100, 2.0, 34, 4.0)
    b = np.cos(u * PI / 2 * .9) * np.sin(np.clip(w * .86 + .08, 0, 1) * PI) ** .8
    d = unit(G - A3(0, 2, 0) - np.stack([0 * G[..., 0], 0 * G[..., 0], G[..., 2]], 2))
    G = G + d * (2.6 * b)[..., None]
    c = A3(0, 0, 129)
    o.append(tag(coque(G, "verre2", "argent2", tuple(c), .9, 1.1, .42, .22, -.5, 40, 16, False, (1, 1, 1, 1), angle=30), "chest"))
    N = unit(G - c)
    for i in (6, 13, 20, 27, 34):                                                  # montants
        o.append(tag(net(tube((G + N * .95)[:, i], [.55 if i == 20 else .42], 6, M["plomb" if i != 20 else "argent2"]) if False else tube((G + N * .95)[:, i], [.55 if i == 20 else .42] * n, 6, M["plomb" if i != 20 else "argent2"]), 24), "chest"))
    for i in (4, 9):                                                               # traverses en arceaux
        t = np.linspace(0, 1, 49)
        P = bil(G + N * .95, t, np.clip(i / 16 - .055 * np.abs(np.sin(t * PI * 40 / 7 + .15)) ** .7, 0, 1))
        o.append(tag(net(tube(P, [.36] * 49, 5, M["plomb"]), 24), "chest"))
    for a, b_, x, y, s in ((.245, .305, .16, .60, .04), (.325, .345, .18, .46, .035), (.70, .73, .52, .88, .03), (.555, .590, .66, .92, .02)):
        o.append(tag(reflet_(G, c, a, b_, x, y, s, 1.02), "chest"))
    p = bil(G, np.array(.5), np.array(.30))                                         # rose du sternum
    n_ = unit(A3(0, -1, .15))
    o += tags([net(q, 14) for q in cabochon(tuple(p + n_ * 1.0), 2.7, 2.7, "lueur", "argent2", tuple(n_), 1.0, 14, .7)], "chest")
    for i in range(8):
        a = i * TAU / 8
        q = p + A3(math.cos(a), 0, math.sin(a)) * 4.4
        i_ = np.unravel_index(np.argmin((G[..., 0] - q[0]) ** 2 + (G[..., 2] - q[2]) ** 2), G.shape[:2])
        q, m_ = G[i_] + N[i_] * 1.0 + (q - G[i_]) * (1, 0, 1), N[i_]
        o += tags([net(q_, 14) for q_ in cabochon(tuple(q), 1.05, 1.05, "verre3", "argent2", tuple(m_), .4, 8, .28)], "chest")
        o.append(tag(net(tube([p + n_ * 1.2 + A3(math.cos(a), 0, math.sin(a)) * 2.4, q], [.30, .26], 5, M["plomb"]), 22), "chest"))


def brassard_verre(k):
    """Brassard d'archere a droite : gouttiere de verre sur armature, du cote de la corde."""
    a, b = k.c, k.b
    u, f, l = unit(b - a), A3(0, -1, 0), None
    f = unit(f - u * (f @ u))
    l = np.cross(u, f)
    l = l if l[0] > 0 else -l
    f2 = unit(f * .55 + l * .85)                                                    # face exterieure avant
    g2 = np.cross(u, f2)

    def g_(uu, w):
        x, t = uu * 2 - 1, .06 + .88 * w
        r_ = np.interp(t, [0, .3, .7, 1], [4.6, 5.7, 7.0, 7.9]) + .9 * np.cos(x * PI / 2)
        h = np.linalg.norm(b - a)
        q = a + u * ((t + .05 * (1 - x * x) * (w - .3)) * h)[..., None] + f2 * (np.cos(x * 1.15) * r_)[..., None] + g2 * (np.sin(x * 1.15) * r_)[..., None]
        return np.moveaxis(q, -1, 0)
    U, W = np.meshgrid(np.linspace(0, 1, 15), np.linspace(0, 1, 13))
    G = np.moveaxis(np.array(g_(U, W)), 0, -1)
    c = (a + b) / 2
    k.membre(coque(G, "verre2", "argent2", tuple(c), .7, .8, .3, .16, -.4, 14, 12, False, (1, 1, 1, 1), angle=26), "lowerarm_l", "r")
    N = unit(G - c - ((G - c) @ u)[..., None] * u)
    for i in (4, 10):
        k.membre(net(tube((G + N * .85)[:, i], [.34] * 13, 5, M["plomb"]), 24), "lowerarm_l", "r")
    for i in (4, 8):
        k.membre(net(tube((G + N * .85)[i], [.34] * 15, 5, M["plomb"]), 24), "lowerarm_l", "r")
    k.membre(reflet_(G, c, .46, .58, .10, .88, .05, .95), "lowerarm_l", "r")


def epaules_verre(k):
    """Epauliere droite : quatre feuilles de verre montees sur acier, en eventail descendant."""
    S = k.a + A3(-1.6, 0, 1.0)
    for i in range(4):
        def dome(u, w, i=i):
            x = (u * 2 - 1) * 1.10
            q = w * (9.5 - .4 * i) + i * 5.0 - 5.5 + 2.6 * (1 - np.abs(u * 2 - 1) ** 1.6) * w
            r_ = 9.0 - i * .55 + 1.7 * w
            P = S + A3(.80, 0, -.60) * q[..., None] + A3(0, 1, 0) * (np.sin(x) * r_)[..., None] + A3(.60, 0, .80) * (np.cos(x) * r_ - 2.6 - .012 * np.clip(q, 0, 99) ** 2)[..., None]
            return np.moveaxis(P, -1, 0)
        U, W = np.meshgrid(np.linspace(0, 1, 17), np.linspace(0, 1, 8))
        G = np.moveaxis(np.array(dome(U, W)), 0, -1)
        k.membre(coque(G, ("verre1", "verre2", "verre2", "verre3")[i], "argent2", tuple(S - (0, 0, 6)), .8, .75, .30, .16, -.5, 16, 7, False, (0, 1, 1, 1), angle=22), "pad_l", "r")
        N = unit(G - (S - A3(0, 0, 6)))
        for j_ in (4, 8, 12):
            k.membre(net(tube((G + N * .9)[1:7, j_], [.32] * 6, 5, M["plomb"]), 24), "pad_l", "r")
        k.membre(reflet_(G, S - (0, 0, 6), .30, .42, .30, .86, .03, 1.0), "pad_l", "r")


def cape_(o):
    """Demi-cape de l'epaule gauche, fermee par un oiseau de verre."""
    dc = dechire(18, 7, (0, 1.6), 1)

    def pel(u, w):
        a = -.18 + 3.62 * u                                                        # du sternum au milieu du dos, par la gauche
        s_ = w * (8.5 + 44.5 * sstep(.10, .72, u) + 24 * np.exp(-((u - .72) / .17) ** 2) - .5 * dc(u))
        fx = np.interp(s_, [0, 5, 11, 19, 34, 60, 84], [8.6, 13.0, 18.4, 22.4, 25.8, 29.0, 31.0])
        fy = np.interp(s_, [0, 5, 11, 19, 34, 60, 84], [9.4, 12.4, 14.6, 16.6, 19.0, 23.5, 28.0])
        z = np.interp(s_, [0, 5, 11, 19, 34, 60, 84], [149.6, 148.4, 144.0, 136.6, 121.8, 96.5, 73.0])
        q_ = pli(a * 7 + .9 * np.sin(a * 2)) * np.interp(s_, [0, 9, 40], [.1, .5, 2.0])
        return np.sin(a) * (fx + q_), .4 - np.cos(a) * (fy + q_), z
    q = coque(grille(pel, 22, 61), "cape", "argent2", (0, 0, 116), .6, 1.0, .24, .16, 0, 52, 20, False, (0, 1, 1, 1), True, doublure="doublure", fil=(.8, .35), angle=26)
    o.append(tag(q, "poncho", lambda P: .40 * np.clip((142 - P[:, 2]) / 66, 0, 1) ** 1.2))
    # Collet double, cuir
    U = np.linspace(0, 1, 30)
    P = np.moveaxis(np.array(pel(U, np.full(30, .10))), 0, -1)
    o.append(tag(ruban(P, 2.1, "cuirg", "argent2", (0, 0, 1), "chest", 0, .6, .35, 30, dehors=(0, 0, 120)), "chest"))
    p = P[0] + (0, -1.6, -.4)                                                        # l'oiseau : corps, ailes, queue
    B = [net(pointe([p + (0, 0, 3.4), p + (0, -.6, 1.0), p + (0, -.4, -2.6), p + (0, 0, -4.4)], 1.25, .10, "lueur", 9, 7, None, [.4, 1, .8, .1]), 10), net(pointe([p + (0, 0, 3.2), p + (0, -.6, 4.6), p + (.7, -1.0, 5.9)], .85, .04, "verre3", 6, 6, None, [.9, 1, .03]), 10)]
    for s in (1, -1):
        for i in range(5):
            l = 9.0 - 1.35 * i
            d = unit(A3(s * (1.0 - .10 * i), -.06, .62 - .34 * i))
            e = p + (s * .7, -.1, 1.6 - .55 * i)
            B.append(net(pointe([e, e + d * l * .4, e + d * l + (0, .7, -.25 * i)], 1.0, .04, "verre3" if i % 2 else "verre2", 6, 6, ((0, -1, 0), .35), [.7, 1, .02]), 8))
        B.append(net(pointe([p + (s * .3, 0, -3.6), p + (s * 1.3, 0, -6.0), p + (s * 2.8, .2, -9.2)], .75, .04, "verre2", 6, 5, ((0, -1, 0), .4), [.7, 1, .02]), 8))
    B.append(net(tube(spline([p + (-7.5, .9, 4.0), p + (0, .9, .6), p + (7.5, .9, 4.0)], 9), .45, 6, M["argent2"]), 22))
    o += tags(B, "chest")


def carquois(o, tv, D):
    """Carquois en cage de verre, sept fleches en tuyaux d'orgue au-dessus de l'epaule droite."""
    a, b = A3(5.0, 19.5, 104), A3(-13.5, 18.0, 146)
    d = unit(b - a)
    u = unit(np.cross(d, (0, 1, 0)))
    w = np.cross(d, u)
    H_ = np.linalg.norm(b - a)
    p = lambda t, an, r: a + d * t * H_ + (u * math.cos(an) + w * math.sin(an)) * r
    R = lambda t: 4.9 + 2.3 * t
    L = []
    for t, h, e in ((0, .9, "argent2"), (.30, .7, "plomb"), (.66, .7, "plomb"), (1.0, 1.1, "argent2")):
        L.append(net(tube([a + d * (t * H_ - h), a + d * (t * H_ - h * .6), a + d * (t * H_ + h * .6), a + d * (t * H_ + h)], [R(t), R(t) + .7, R(t) + .7, R(t)], 12, M[e]), 20))
    L.append(net(tube([a - d * 5.5, a - d * 3.0, a], [.5, 3.4, R(0)], 12, M["corps"]), 20))
    L.append(net(pointe([a - d * 5.0, a - d * 7, a - d * 11], 1.3, .04, "argent2", 6, 6), 12))
    L.append(net(tube([a, a + d * H_ * .30], [R(0) * .93, R(.3) * .93], 12, M["verre1"]), 14))
    L.append(net(tube([a + d * H_ * .30, a + d * H_ * .62], [R(.3) * .74, R(.62) * .74], 12, M["verre2"]), 14))
    L.append(net(tube([a + d * H_ * .62, a + d * H_], [R(.62) * .74, R(1) * .80], 12, M["verre1"]), 14))
    for i in range(6):
        an = i * TAU / 6 + .2
        L.append(net(tube([p(0, an, R(0)), p(1, an, R(1))], [.55, .55], 6, M["argent2"]), 22))
        for t0, t1 in ((.04, .27), (.36, .60), (.72, .94)):                        # reflets sur les pans
            q = an + .42
            P_ = [p(t0, q, R(t0) * 1.0), p((t0 + t1) / 2, q, R((t0 + t1) / 2) * 1.02), p(t1, q - .12, R(t1) * 1.0)]
            L.append(net(tube(P_, [.08, .42, .08], 4, M["reflet"]), 0))
    r = np.random.default_rng(6)
    for i in range(7):                                                              # fleches, les plumes en l'air
        an = i * TAU / 6 + .5
        rr = 0 if i == 6 else 4.3
        s = p(.9, an, rr)
        k_ = (i - 3) / 3
        e = unit(d + u * math.cos(an) * .10 * (rr > 0) + w * math.sin(an) * .10 * (rr > 0))
        l = 21 + (0, 5, 2, 7, 1, 4, 10)[i]
        L += fleche(s + e * l, s, .46, False, True, taille=1.25, mat="verre3" if i % 2 else "verre2")
    o += tags(L, "chest")
    q, pt = baudrier(tv, D, (0, -1.0, 121.0), (-.50, 0, .86), 1.7, 2.9, "cuirn", "argent2")
    o.append(tag(q, "chest"))


if __name__ == "__main__":
    heros4.VUES = heros4.VUES + (("cote", 188, 6, 560, (820, 1000), (0, 0, 98)),)
    principal2(globals())
