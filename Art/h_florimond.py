"""Florimond, le Menestrel : grand sourire, courtes locks, veste de voyage verte cent fois rapiecee, echarpes de quatre royaumes, tambourin a la cuisse, vielle a roue enchantee a la hanche, archet-lame (voir CHAMPIONS_60.md, 84).

Lancer : pool.ps1 'h_florimond:croquis84' | 'h_florimond:champion84' | 'h_florimond:arme84'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from lot80 import *

brancher(sys.modules[__name__])
_tube = tube


def tube(P, r, seg, mat):
    """Tube dont les rayons s'etalent tout seuls sur la longueur."""
    r = np.atleast_1d(np.asarray(r, float))
    return _tube(P, r if len(r) in (1, len(P)) else np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(r)), r), seg, mat)


SQUELETTE = "Manny"
TEINT = (.185, .092, .054)
LOCK, LOCKC = A3(.034, .024, .022), A3(.150, .088, .050)


# ------------------------------------------------------------------ Matieres
def note_(x, y, r=.10, h=.42, crochet=True):
    """Une note de musique : tete penchee, hampe, crochet."""
    t = [(x + r * 1.15 * math.cos(a) * math.cos(.4) - r * .80 * math.sin(a) * math.sin(.4), y + r * 1.15 * math.cos(a) * math.sin(.4) + r * .80 * math.sin(a) * math.cos(.4)) for a in np.linspace(0, TAU, 15)[:-1]]
    L = [([(x + r * .92, y + .03), (x + r * .92, y + h)], [.022, .022], 1)]
    if crochet:
        L.append(([(x + r * .92, y + h), (x + r * 1.9, y + h * .72), (x + r * 1.75, y + h * .42)], [.05, .035, .012], 1))
    return (t, 1), L


def matieres_():
    tissage("lin_", 256, 14)
    taches()
    veines()
    carreaux()
    rayures("raies", ((.25, .10), (.75, .04)), 0)
    rayures("liteau", ((.10, .07), (.28, .03), (.42, .03), (.78, .10)), 1)
    F, L = [], [([(-1.05, y), (0, y), (1.05, y)], [.016] * 3, .9) for y in np.linspace(-.40, .40, 5)]
    for x, y, c in ((-.78, -.30, 1), (-.36, .02, 0), (.04, -.10, 1), (.44, .20, 1), (.80, -.22, 0)):
        f, l = note_(x, y, crochet=bool(c))
        F.append(f)
        L += l
    dessin("portee", L, plein=F)
    dessin("spirale", [([(r * math.cos(a), r * math.sin(a)) for a, r in zip(np.linspace(0, 4.2 * PI, 60), np.linspace(.03, .66, 60))], [.05, .075, .06, .03], 1), ([(math.cos(a) * .88, math.sin(a) * .88) for a in np.linspace(0, TAU, 40)], [.03] * 3, 1)])
    mats3(vert=S_((.062, .230, .105)), vert2=S_((.030, .105, .058)), chemise=S_((.660, .580, .420)), gilet=S_((.420, .235, .050)), gilet2=S_((.180, .090, .030)), or_e=S_((.760, .480, .100)), rouille=S_((.430, .130, .048)), creme=S_((.680, .600, .440)), prune=S_((.210, .070, .130)), menthe=S_((.260, .640, .430)),
          panta=S_((.200, .145, .105)), panta2=S_((.310, .235, .150)), feutre=S_((.150, .098, .062)), laine=S_((.270, .255, .200)), fil=S_((.880, .760, .480)), corde=S_((.480, .350, .190)), botte=CUIR_((.235, .130, .070)), botte2=CUIR_((.330, .205, .115)), cuirb=CUIR_((.210, .095, .042)), cuirn=CUIR_((.080, .046, .034)),
          bois_=((.420, .180, .060), dict(rough=.30, edge=1.7, scale=.06, ao=7, bump=.10, cavity=.95)), bois2=((.130, .060, .032), dict(rough=.34, edge=1.7, scale=.06, ao=7, bump=.10, cavity=.95)), ivoire=((.800, .720, .560), dict(rough=.34, edge=1.3, scale=.06, ao=5)), peau_t=((.760, .640, .450), dict(rough=.55, edge=1.4, scale=.07, ao=5)), papier=((.780, .690, .500), dict(rough=.6, edge=1.4, scale=.06, ao=5)),
          laiton=LAITON_((.720, .470, .130)), menthel=GLOW_((.22, 1.0, .58)), menthec=GLOW_((.70, 1.0, .82)), plume=((.560, .240, .070), dict(rough=.5, edge=1.4, scale=.05, ao=4)), plume2=((.100, .360, .220), dict(rough=.5, edge=1.4, scale=.05, ao=4)))
    acier_("acier_f", (.420, .450, .440), rough=.24, lo=.5, hi=1.7, edge=2.0, bump=.06, scale=.05)
    acier_("acier_s", (.110, .130, .125), rough=.32, lo=.5, hi=2.2, edge=2.0, bump=.08, scale=.05)
    brode("vert", "taches", 24.0, (.62, .66, .50), None, .0, .85, ton=True)
    brode("vert", "raies", 3.6, (.036, .150, .070), None, .0, .8)
    brode("vert", "portee", 21.0, (.800, .560, .170), (2.0, 21.0), .3, .95)
    brode("vert2", "lin_", 3.0, (.018, .068, .038), None, .0, .8)
    brode("gilet", "carreaux", 5.0, (.200, .100, .024), None, .0, .8)
    brode("gilet", "taches", 20.0, (.62, .54, .46), None, .0, .8, ton=True)
    brode("chemise", "taches", 24.0, (.72, .64, .52), None, .0, .8, ton=True)
    brode("or_e", "liteau", 13.0, (.330, .090, .036), None, .0, .95)
    brode("or_e", "taches", 20.0, (.70, .60, .50), None, .0, .7, ton=True)
    brode("rouille", "carreaux", 8.0, (.620, .270, .090), None, .0, .60)
    brode("rouille", "taches", 18.0, (.62, .54, .50), None, .0, .8, ton=True)
    brode("creme", "liteau", 9.0, (.110, .330, .230), None, .0, .95)
    brode("panta", "raies", 4.4, (.100, .068, .050), None, .0, .9)
    brode("panta", "taches", 22.0, (1.35, 1.30, 1.20), None, .0, .6, ton=True)
    brode("laine", "carreaux", 11.0, (.110, .105, .080), None, .0, .9)
    brode("botte", "taches", 17.0, (1.75, 1.80, 1.85), None, .0, .75, ton=True)
    brode("botte2", "taches", 14.0, (1.45, 1.50, 1.55), None, .0, .7, ton=True)
    brode("feutre", "taches", 15.0, (.60, .56, .52), None, .0, .8, ton=True)
    brode("bois_", "veines", 9.0, (.230, .085, .028), None, .0, .85)
    for n, c in (("menthel", (.36, 1, .66)), ("menthec", (.78, 1, .88)), ("laiton", (.86, .64, .28)), ("acier_f", (.66, .69, .68)), ("acier_s", (.30, .33, .32)), ("vert", (.20, .44, .27)), ("vert2", (.12, .28, .18)), ("botte", (.44, .30, .19)), ("bois_", (.60, .33, .15))):
        M[n].diffuse_color = (*c, 1)


# ------------------------------------------------------------------ L'archet-lame
def archet_():
    """Un archet dont la baguette est une lame : la meche de crin luit, la hausse sert de garde."""
    L = []
    C = [(0, -1.0, 11), (0, 1.2, 30), (0, 2.6, 52), (0, 2.4, 76), (0, -.2, 98), (0, -5.6, 114)]
    L += tranche(C, [(0, 2.0), (.10, 2.7), (.45, 3.0), (.80, 2.6), (1, .15)], [(0, 1.7), (.10, 2.0), (.5, 1.7), (.85, 1.3), (1, .10)], [(0, 1.0), (.5, .85), (1, .3)],
                 [(-1, .45, "acier_s"), (-.62, .95, "bois2"), (-.05, 1.0, "laiton"), (.06, .95, "acier_s"), (.36, .80, "acier_f"), (1, .02, None)], 40, angle=14)
    S = spline(np.array(C, float), 60)
    for i, r in ((9, .85), (17, .75), (25, .85), (33, .70), (41, .75)):                  # notes incrustees
        for s in (1, -1):
            p = S[i] + (s * .82, -.55, 0)
            L += [net(q, 0) for q in cabochon(tuple(p), r, r * .78, "menthel", None, (s, 0, 0), .35, 10)]
            L.append(net(tube([p + (s * .15, .55, .1), p + (s * .15, .62, 2.6)], [.16, .13], 4, M["menthel"]), 20))
    # Tete d'archet et meche
    t = S[-1]
    L += [net(H.blob(tuple(S[-4] + (0, -1.0, 0)), (1.0, 1.9, 1.6), "laiton", sub=1), 22)]
    a0, b0 = A3(0, -7.6, 13.0), S[-4] + (0, -2.2, -.6)
    for i in range(7):
        x, y = (i % 3 - 1) * .42, (i // 3) * -.32
        m = (a0 + b0) / 2 + A3(x * 2.2, y * 2 - .5 - .35 * (i % 2), 0)
        L.append(net(tube(spline(np.array([a0 + (x, y, 0), m, b0 + (x * .5, y * .6, 0)]), 11), .22, 4, M["menthec" if i % 2 else "menthel"]), 20))
    # Hausse : bloc de bois noir, oeil de nacre, bague
    L += tranche([(0, -4.4, 5.0), (0, -4.6, 9.5), (0, -4.8, 14.5)], [(0, 3.6), (.6, 3.3), (1, 2.0)], [(0, 3.4), (.7, 3.6), (1, 3.4)], [(0, 1.7), (1, 1.5)], [(-1, .7, "bois2"), (-.8, 1, "bois2"), (.8, 1, "bois2"), (1, .7, None)], 9, angle=16)
    for s in (1, -1):
        L += [net(q, 20) for q in cabochon((s * 1.6, -4.8, 9.8), 1.5, 1.5, "menthel", "laiton", (s, 0, 0), .6, 12, .5)]
    L.append(net(poutre([(0, -7.8, 12.0), (0, -7.6, 15.4)], [1.2, 1.2], [1.1], "laiton", (1, 0, 0), 2, 8, 3, 20), 20))
    # Poignee, bouton a vis, grelots
    poignee(L, -9.5, 6.5, 1.75, "cuirb", "or_e", 1.7, .95)
    bagues(L, [(7.6, 1.2, 2.6), (-10.8, 1.1, 2.4), (10.4, .7, 2.2)], "laiton", seg=10)
    L.append(net(lathe([(.1, -17.0), (1.3, -16.6), (1.9, -15.2), (1.5, -13.8), (2.2, -13.0), (2.2, -12.0), (.1, -11.8)], 10, M["laiton"], "bouton"), 22))
    L += [net(q, 20) for q in cabochon((0, 0, -17.0), 1.1, 1.1, "menthel", None, (0, 0, -1), .6, 10)]
    ruban_(L, (0, .8, -11.0), 22, 1.6, "or_e", None, 3, (.2, .5, -.8))
    ruban_(L, (0, -.4, -11.0), 16, 1.3, "menthe", None, 6, (-.2, .3, -.9))
    return L


arme_seule = archet_


# ------------------------------------------------------------------ La vielle a roue
def vielle_():
    """Vielle a roue, axe +X (tete), table vers -Y : caisse en huit, roue qui luit, boite a touches, manivelle, chevillier en crosse."""
    L = []
    U = np.linspace(0, TAU, 45)[:-1]
    f = lambda a: np.where(np.cos(a) > 0, 8.6 + 1.2 * np.cos(2 * a), 10.0 + .9 * np.cos(2 * a + PI)) - 1.9 * np.exp(-((np.cos(a) - .12) / .22) ** 2)
    X, Z = np.cos(U) * 15.5, np.sin(U) * f(U) / np.maximum(np.abs(np.sin(U)) ** .12, .55)
    n = len(U)
    V, F = [], []
    pr = [(-4.4, .90), (-4.6, .985), (-4.0, 1.0), (3.0, 1.0), (4.6, .90), (5.6, .62), (6.0, .02)]
    for y, k in pr:
        V += [(x * k, y, z * k) for x, z in zip(X, Z)]
    for i in range(len(pr) - 1):
        F += [(i * n + j_, i * n + (j_ + 1) % n, (i + 1) * n + (j_ + 1) % n, (i + 1) * n + j_) for j_ in range(n)]
    q = mesh("caisse", np.array(V), F, M["bois2"])
    bpy_normales(q)
    L.append(net(q, 28))
    q = mesh("table", np.array([(x * .90, -4.42, z * .90) for x, z in zip(X, Z)] + [(0, -5.0, 0)]), [(j_, (j_ + 1) % n, n) for j_ in range(n)], M["bois_"])
    bpy_normales(q)
    if getN(q)[-1][1] > 0:
        q.data.flip_normals()
    L.append(net(q, 28))
    for k, y, e, m_ in ((.965, -4.5, .55, "ivoire"), (.80, -4.75, .22, "laiton"), (1.0, 3.2, .45, "ivoire")):           # filets
        P = np.array([(x * k, y, z * k) for x, z in zip(X, Z)] + [(X[0] * k, y, Z[0] * k)])
        L.append(net(tube(P, e, 5, M[m_]), 26))
    for s in (1, -1):                                                              # ouies en croissant
        A_ = np.linspace(-1.2, 1.2, 9)
        L.append(net(tube(np.array([(7.5 + 2.0 * math.cos(a), -4.95, s * (5.4 + 0) + 2.3 * math.sin(a)) for a in A_]), .55 * np.cos(A_ * .9) + .1, 5, M["sombre"]), 24))
    # Roue
    w = net(tour([(5.2, -.85), (5.6, -.55), (5.6, .55), (5.2, .85), (.2, .95)], "menthel", "x", (-4.6, -5.6, 0), 26), 24)
    L.append(w)
    for r, m_, e in ((5.75, "menthec", .30), (3.6, "laiton", .32)):
        for dx in (-.95, .95):
            L.append(anneau_((-4.6 + dx, -5.6, 0), (0, 1, 0), (0, 0, 1), r - .35, e, m_, 27, 4))
    for z in (-6.6, 6.6):
        L.append(poutre([(-6.4, -5.4, z), (-2.8, -5.4, z)], [1.0, 1.0], [.8], "bois2", (0, 0, 1), 2, 6, 3, 20))
    # Boite a touches et touches
    L.append(poutre([(-1.0, -7.0, 0), (14.6, -6.6, 0)], [2.7, 2.2], [2.3], "bois_", (0, 0, 1), 2, 8, 4, 20))
    L.append(poutre([(-.8, -9.5, 0), (14.4, -8.9, 0)], [2.3, 1.8], [.35], "bois2", (0, 0, 1), 2, 8, 4, 20))
    for i in range(9):
        x = .6 + 1.6 * i
        L.append(poutre([(x, -6.2, -2.4), (x, -6.2, -4.9 + .05 * i)], [.55, .55], [.55], "ivoire" if i % 3 != 1 else "sombre", (1, 0, 0), 2, 6, 3, 20))
    # Cordes
    for z, y in ((-.7, -10.2), (.7, -10.2)):
        L.append(net(tube([(-12.5, -5.8, z * 1.6), (-4.6, -11.35, z), (16, -8.6, z), (22, -6.6, z)], [.13] * 4, 4, M["menthec"]), 22))
    for z in (-3.6, 3.6):
        L.append(net(tube([(-12.8, -5.6, z * .8), (-4.6, -10.0, z * .9), (15, -5.8, z * .9), (22, -5.8, z * .4)], [.16] * 4, 4, M["laiton"]), 22))
    L.append(poutre([(-13.4, -5.4, -4.4), (-13.4, -5.4, 4.4)], [.9, .9], [.8], "ivoire", (0, 1, 0), 2, 6, 3, 20))
    # Chevillier et crosse sculptee
    L.append(poutre([(14.4, -4.6, 0), (20, -4.4, 0), (25.0, -3.4, 0)], [2.6, 2.3, 1.8], [2.2, 1.9, 1.5], "bois2", (0, 1, 0), 2, 8, 6, 20))
    A_ = np.linspace(-.4, 3.6 * PI, 30)
    r = np.linspace(4.0, .7, 30)
    L.append(net(tube(np.array([(27.5 + rr * math.sin(a) * .95, -6.0 + rr * math.cos(a), 0) for a, rr in zip(A_, r)]), np.linspace(1.7, .75, 30), 7, M["bois_"]), 26))
    L += [net(q, 20) for q in cabochon((27.5, -6.0, 0), 1.0, 1.0, "menthel", "laiton", (0, 0, 1), 1.6, 10)] + [net(q, 20) for q in cabochon((27.5, -6.0, 0), 1.0, 1.0, "menthel", "laiton", (0, 0, -1), 1.6, 10)]
    for i, s in enumerate((1, -1, 1, -1)):
        x = 17.0 + 2.0 * i
        L.append(net(tube([(x, -4.4, s * 1.5), (x, -4.4, s * 4.4)], [.42, .42], 6, M["laiton"]), 24))
        L.append(net(H.blob((x, -4.4, s * 5.5), (.55, 1.15, 1.3), "ivoire", sub=1), 24))
    # Manivelle
    L.append(net(tube([(-15.0, -1.5, 0), (-18.0, -1.5, 0)], [.85, .75], 7, M["laiton"]), 24))
    L.append(net(tour([(1.0, -1.0), (2.4, -.8), (2.4, .8), (1.0, 1.0)], "laiton", "x", (-15.6, -1.5, 0), 12), 24))
    L.append(net(tube(spline(np.array([(-18.0, -1.5, 0), (-18.4, -3.2, 1.4), (-18.2, -5.8, 1.0), (-18.6, -8.2, -.6), (-19.0, -9.0, -.4)]), 13), [.80, .72, .62, .72, .8], 7, M["laiton"]), 26))
    L.append(net(lathe([(.1, -2.6), (1.0, -2.3), (1.3, -.8), (.9, .8), (1.2, 1.8), (.1, 2.2)], 9, M["ivoire"], "pommeau"), 24))
    setV(L[-1], getV(L[-1]) @ np.array([[0, 0, 1], [0, 1, 0], [-1, 0, 0]]).T * (-1, 1, 1) + (-21.0, -9.0, -.4))
    bpy_normales(L[-1])
    return L


# ------------------------------------------------------------------ Tete
def dread_(P, r, g, bague=None, n=None):
    """Une lock courte : corde irreguliere, pointe un peu roussie."""
    P = np.asarray(P, float)
    l = np.linalg.norm(np.diff(P, axis=0), axis=1).sum()
    n = n or max(7, int(l / 1.7))
    S_ = spline(P, n)
    t = np.linspace(0, 1, n)
    R = r * np.interp(t, [0, .16, .8, 1], [.45, 1.0, .95, .50]) * (1 + .15 * np.sin(t * l * 1.7 + g.uniform(0, 6)) + g.uniform(-.10, .10, n))
    o = tube(S_, R, 5, M["crin"])
    V = getV(o)
    k = np.argmin(((V[:, None] - S_[None]) ** 2).sum(-1), 1) / (n - 1)
    b = g.uniform(.75, 1.4)
    c = LOCK * b + (LOCKC * g.uniform(.5, 1.2) - LOCK * b) * sstep(.45, 1.0, k)[:, None]
    c = c * (1 + .30 * np.sin(k * l * 3.3 + V[:, 0] * 2.0))[:, None]
    set_col(o, "peint", np.concatenate([np.clip(c, 0, 1), np.zeros((len(V), 1))], 1).astype(np.float32))
    out = [net(o, 34)]
    if bague:
        i = max(1, int(.62 * (n - 1)))
        d = unit(S_[min(n - 1, i + 1)] - S_[i - 1])
        out.append(net(tube([S_[i] - d * .8, S_[i] - d * .4, S_[i] + d * .4, S_[i] + d * .8], [r * 1.1, r * 1.42, r * 1.42, r * 1.1], 7, M[bague]), 24))
    return out


def coiffure(v):
    """Locks courtes en bataille, plus longues devant et a gauche, rasees sur les tempes ; bandeau d'etoffe."""
    g = np.random.default_rng(84)
    T = [tag(crane_cheveux(v, LOCK * 1.1, 6.8, 1.6, -6.6, .30, 0, 14.0, faces=2200, gonfle=.25, pointe_=.2), "head")]
    T.append(tag(poils_ras(v, v.nu, lambda a: np.interp(a, [60, 80, 110, 180], [2.0, .4, -3.0, -6.6]), 5.0, 58, 180, 190, 1.3, .30, LOCK * 1.5, LOCKC * .8, (.05, .25, -1), 3, .25, .3), "head"))
    for rg, (nb, y0, z0, l0, l1) in enumerate(((11, -.80, .72, 6.5, 9.5), (13, -.42, .98, 7.5, 11.0), (12, .05, 1.10, 8.0, 11.5), (11, .50, .92, 7.5, 10.5), (10, .84, .52, 5.0, 8.0), (8, .96, .02, 3.6, 5.6))):
        for i in range(nb):
            x = (-1 + 2 * (i + .5 * (rg % 2) + .25) / nb) * (.80 if rg in (0, 4) else .62 if rg == 5 else .96)
            d = unit((x, y0 * (1 - .25 * abs(x)), z0 * (1 - .42 * abs(x) ** 2)) + g.normal(0, .05, 3))
            p = sur_crane(v, v.nu, [d, d], .1, .1, n=2)[0]
            l = g.uniform(l0, l1) * (1.12 if x > 0 else .95)
            ho = unit(d * (1, 1, .25) + (.10, 0, 0))
            up = g.uniform(.9, 1.5) - .1 * rg
            q1 = p + d * 1.5 * up + (0, 0, .5)
            q2 = p + ho * (2.6 + g.uniform(0, 1.3)) + (g.normal(0, .5), 0, -l * .22)
            q3 = p + ho * (3.0 + g.uniform(0, 1.6)) + (g.normal(0, .8), 0, -l * .62)
            q4 = p + ho * (2.5 + g.uniform(-.4, 1.8)) + (g.normal(0, 1.0), 0, -l)
            if rg == 0:                                                              # le front reste degage
                c = (1 if x > -.12 else -1) * (1.0 - .6 * abs(x))
                q2, q3, q4 = q2 + (c * 1.8, -.4, 1.0), q3 + (c * 3.2, .5, 2.4), q4 + (c * 4.2, 1.6, 3.4)
            for m_ in dread_([p - d * .4, q1, q2, q3, q4], g.uniform(.72, .98), g, {3: "laiton", 9: "menthel", 6: "laiton"}.get((rg * 7 + i) % 11)):
                T.append(tag(m_, "head"))
    # Bandeau noue derriere l'oreille droite
    A_ = np.linspace(0, TAU, 45)
    G = np.array([[(math.sin(a) * (8.75 + .12 * math.sin(a * 19 + s_)), -math.cos(a) * (10.35 + .12 * math.sin(a * 17)) + 1.9, 5.4 + s_ * 1.1 + 1.0 * math.cos(a) + .25 * math.sin(a * 3)) for a in A_[:-1]] for s_ in (1, .4, -.4, -1)]) + E0
    T.append(tag(coque(G, "or_e", None, tuple(E0 + (0, 2, 5)), .45, .2, .1, .1, -.2, 40, 3, True, (0, 0, 0, 0), True, angle=26), "head"))
    p = E0 + A3(-8.9, 3.4, 5.0)
    T += noue(tuple(p), (-1, .35, 0), (0, 0, 1), "or_e", 1.0, (11, 8), "head", 1.4, None, .1)
    return T


# ------------------------------------------------------------------ Le champion
def champion84():
    reset()
    rig("Manny")
    matieres_()
    bd.PLANS.clear()
    bd.PLANS.update(chemise=5.0, laine=6.0)
    o = []
    sk = np.asarray(TEINT)
    k = Chair(o, "homme", {"pelvis": 1.0, "spine": .98, "chest": .99, "neck": 1.04, "clav": .99, "upper": .98, "fore": .97, "hand": 1.02, "thigh": 1.0, "shin": .98})
    carrure(k, 2.2, 1.0)
    paupieres(.92, .82, .18)
    v, T = tete4(k, TEINT, dict(menton=(0, -.35, -.55), menton2=(-.15, -.25, -.45), angle=(-.10, .10, -.55), joue=(-.10, -.25, .30), pommette=(.65, -.55, .35), nez=(.10, .20, .05), base_nez=(.10, .25, .10), aile=(.80, .10, .10), racine=(.15, .45, 0), arcade=(.05, .05, .10), front=(0, .05, .55), tempe=(-.05, 0, 0),
                              bouche=(.55, -.05, .45), levre=(0, -.45, .05), coin_ext=(.10, 0, .05), haut=(0, 0, .35), oreille=(.10, 0, 0)), 13400, 1.0,
                 iris=(.230, .115, .035), sourcil=LOCK * .9, levres=(.300, .125, .100), poil=LOCK * 1.1, barbe=.30, fronce=-.30, epais=1.25, regard=(.04, .02), retouche=vieux(.22, sourire(1.20, .28)),
                 marques=[([(-3.05, -6.10), (-1.75, -6.98), (0, -7.28), (1.75, -6.98), (3.15, -5.95)], [.10, .50, .62, .50, .10], (.060, .014, .016), .98, False),       # la bouche ouverte, puis les dents
                          ([(-2.55, -6.32), (-1.45, -6.92), (-.10, -7.10)], [.08, .33, .40], (.820, .770, .680), .97, False), ([(.10, -7.10), (1.45, -6.92), (2.60, -6.22)], [.40, .33, .08], (.820, .770, .680), .97, False),
                          ([(1.75, -3.7), (3.1, -4.75), (3.85, -6.35)], [.03, .13, .03], tuple(sk * (.42, .36, .38)), .8, True), ([(5.0, .35), (6.2, .95)], [.06, .01], tuple(sk * .45), .75, True), ([(5.05, -.05), (6.4, .10)], [.06, .01], tuple(sk * .45), .75, True),
                          ([(0, -9.0), (0, -10.2), (0, -11.6)], [.55, .95, .75], tuple(LOCK * 1.1), .85, False), ([(-2.6, -5.05), (-1.2, -4.75), (0, -4.95), (1.2, -4.75), (2.6, -5.05)], [.05, .20, .10, .20, .05], tuple(LOCK * 1.1), .85, False),
                          ([(3.6, -2.6), (4.8, -2.4), (5.6, -2.0)], [.10, .50, .10], (.330, .130, .070), .35, True)])
    T += coiffure(v)
    P = v.onto(v.nu, [tuple(E0 + A3(x, 0, z)) for x, z in ((0, -9.8), (-.7, -10.3), (.7, -10.4), (0, -11.0), (-1.2, -10.9), (1.2, -10.9), (.4, -11.6), (-.5, -11.6))], (0, -1, 0), .0)      # barbiche
    g = np.random.default_rng(5)
    T.append(tag(poils([([p + (0, .3, 0), p + (g.normal(0, .15), -.45, -.9), p + (g.normal(0, .2), -.5, -1.9), p + (-p[0] * .35, -.3, -2.9)], .42, LOCK, LOCKC * .8, (0, -1, .1)) for p in np.repeat(P, 3, 0) + g.normal(0, .18, (24, 3))]), "head"))
    for s in (1, -1):                                                              # anneaux d'oreille
        p = E0 + A3(s * 8.05, 1.2, -4.6)
        T.append(tag(anneau_(p, (0, 1, 0), (0, 0, 1), 1.15 if s > 0 else .85, .24, "laiton", 15, 5), "head"))
    log("tete")
    tv, D = k.vt, k.T
    dessous_(o, k, tv, D)
    veste_84(o, k, tv, D)
    echarpes_(o, k, tv, D)
    bras_(o, k)
    dos_(o, k, tv, D)
    hanches_(o, k, tv, D)
    jambes_(o, k)
    for q in o:
        if q.name.startswith("cou") and not q.name.startswith("coque"):
            apply_mod(q, "DECIMATE", ratio=.33)
    allege(o, ("botte", "vert2", "laine", "feutre", "bois_"), .60)
    allege(o, ("laiton", "fil", "or_e"), .60)
    o += [to_hand(q, -1) for q in incline(archet_(), (-.26, .14, .95))]
    log("corps")
    return o, T


def dessous_(o, k, tv, D):
    """Chemise de lin, gilet a carreaux moutarde, boutons depareilles."""
    q = chairm_(k, TRONC, lambda p: (p[:, 2] > 99) & (p[:, 2] < 155), TEINT, "auto", .35, "chemise", "chemise", .8)
    apply_mod(q, "SMOOTH", factor=.6, iterations=40)
    P, N = getV(q), getN(q)
    a = np.arctan2(P[:, 0], -(P[:, 1] + 1))
    setV(q, P + N * (.7 + .28 * pli(P[:, 2] * .6 + 1.4 * np.sin(a * 2.2)))[:, None])
    o.append(repere_etoffe(tag(net(q, 30), "auto")))
    q, G = cuir_plat(k, D, 143.0, 98.5, lambda w: np.interp(w, [0, .2, .6, 1], [.42, .62, .86, .86]), 0, "gilet", "or_e", 1.6, 16, 32, .9, .6, (.6, .25), haut=lambda u, w: -7.0 * np.exp(-(u / .30) ** 2) * (1 - w) ** 2 - 3.5 * w ** 6 * np.clip(1 - np.abs(np.abs(u) - .28) / .28, 0, 1))
    o.append(q)
    for i, v_ in enumerate((.22, .36, .50, .64, .78)):
        p = bil(G, np.array([[.5]]), np.array([[v_]]))[0, 0]
        o += tags(bouton(p + (0, -.9, 0), (0, -1, .05), .95, ("laiton", "ivoire", "laiton", "menthe", "laiton")[i], "chest"), "chest")
    o.append(tag(ruban([bil(G, np.array([[.5]]), np.array([[x]]))[0, 0] + (.9, -.5, 0) for x in np.linspace(.17, .98, 9)], .45, "or_e", None, (1, 0, 0), "chest", 0, .3, .2, 16, dehors=(0, 0, 120)), "chest"))


def veste_84(o, k, tv, D):
    """Veste de voyage : corps ouvert, grands revers, basques fendues derriere, portee brodee a l'ourlet, rapiecee partout."""
    TH = np.linspace(.60, TAU - .60, 61)[None]
    Z = np.linspace(150, 101, 20)[:, None]
    TH = PI + (TH - PI) * (1 + .055 * np.sin((150 - Z) / 49 * PI))
    G = enroule(tv, D, (0, -1, 70), (0, -1, 170), TH, (Z - 70) / 100, 2.0 + .60 * pli(TH * 6 + Z * .12) * sstep(142, 112, Z) + .55 * pli(Z * .55 + 1.6 * np.abs(TH - PI)) * np.exp(-((Z - 112) / 9) ** 2) + .45 * pli(Z * .42 - 2.2 * np.abs(TH - PI)) * np.exp(-((Z - 139) / 7) ** 2), 40, .8)
    o.append(tag(coque(G, "vert", "vert2", (0, -1, 125), .7, 1.1, .26, .16, -.4, 52, 20, False, (0, 0, 1, 1), True, doublure="gilet2", fil=(.6, .25), angle=30), "chest"))
    froisse(o[-1], (0, -1, 100), (0, -1, 150), 16, .75, 3, ((.22, .06), (.80, .07), (.45, .12)), (1.1, 2.0), (.35, .9), 5.0)
    for u0, v0, w, h, m_, to in ((.18, .55, 6.5, 7.0, "rouille", .15), (.85, .62, 5.5, 6.5, "menthe", -.1), (.40, .30, 6.0, 5.5, "or_e", .2)):
        o += tags(cousu(G, u0, v0, w, h, 1.0, m_, None, "carre", to, (0, 0, 125), 7, 8, .4, points="fil"), "chest")
    for u0 in (.5, .30, .70):                                                      # coutures du dos
        P = np.array([bil(G, np.array([[u0 + (.5 - u0) * .25 * w]]), np.array([[w]]))[0, 0] for w in np.linspace(.04, .98, 14)])
        n = unit((P - (0, -1, 0)) * (1, 1, 0))
        o.append(tag(net(tube(P + n * .85, .28, 4, M["vert2"]), 24), "chest"))
    # Revers
    for s in (1, -1):
        L_ = []
        for t in np.linspace(0, 1, 13):
            z = 150 - 34 * t
            a = .62 + .02 * math.sin(t * 3)
            p = enroule(tv, D, (0, -1, 70), (0, -1, 170), np.array([[s * a]]), np.array([[(z - 70) / 100]]), 3.4, 40, 0)[0, 0]
            L_.append(p)
        L_ = flou(np.array(L_), 1.0, 0)
        larg = np.interp(np.linspace(0, 1, 13), [0, .22, .30, .34, .7, 1], [3.0, 7.0, 7.6, 6.2, 3.6, .4])
        Gr = np.array([[p + A3(s * u * w, .30 * u * w + .5 * math.sin(u * PI) * -1, .18 * u * w * (1 - t)) for u in np.linspace(0, 1, 6)] for p, w, t in zip(L_, larg, np.linspace(0, 1, 13))])
        Gr = repousse(k, Gr, 4.0, 3, 0)
        o.append(tag(coque(Gr, "vert2", "or_e", (0, 5, 135), .5, .55, .18, .12, 0, 7, 14, False, (1, 1, 0, 1), True, fil=(.5, .2), angle=30), "chest"))
        o += tags(bouton(Gr[3, 4] + (0, -.8, 0), (s * .3, -1, .1), .9, "laiton", "chest"), "chest")
    # Col droit rabattu
    C = collet(k, .55, TAU - .55, -.02, .34, np.interp(np.linspace(0, 1, 9)[:, None], [0, .4, 1], [3.0, 4.4, 3.6]), 5, .3, None, 9, 48, 2, dict(cx=(9.6, 12.4, 16.6, 22, 28.5, 33, 36.5), cz=(157.5, 156.4, 153.8, 151, 147, 142, 136), dz=(159.0, 157.2, 152.0, 145.5, 138.5, 133, 127)), 0, 0)
    o.append(fixe(tag(coque(C, "vert2", "or_e", (0, 0, 130), .6, .7, .2, .14, 0, 44, 7, False, (0, 1, 1, 1), True, fil=(.5, .2), angle=30), "chest")))
    # Basques
    ou = dechire(22, 12, (0, 2.2), 1)
    ond = lambda P: .40 * np.clip((103 - P[:, 2]) / 45, 0, 1) ** 1.3
    for s in (1, -1):
        def f(u, w):
            a = s * (.66 + .10 * w + (PI - .70 - .13 * w) * u)
            r = np.interp(w, [0, .15, .5, 1], [18.2, 20.4, 23.6, 27.5]) + 2.2 * w ** 1.1 * pli(a * 7 + .6 * np.sin(a * 2 + s))
            return np.sin(a) * r, -1.0 - np.cos(a) * r * .84, 103.5 - 44 * w + (3.0 * np.sin(u * PI * .9) * w ** 2) + ou(u if s > 0 else 1 - u) * w ** 3 - 4.0 * u * w ** 2
        G = grille(f, 24, 46)
        o.append(tag(coque(G, "vert", "vert2", (0, -1, 70), .7, 1.4, .26, .16, 0, 44, 22, False, (0, 1, 1, 1), True, doublure="gilet2", fil=(.7, .3), angle=30), "skirt", ond))
        L = ((.30, .36, 8.0, 8.5, "vert2", "poche", 0), (.62, .62, 7.5, 7.0, "or_e", "carre", .15), (.86, .40, 6.0, 7.0, "prune", "carre", -.12)) if s > 0 else ((.32, .38, 8.0, 8.5, "rouille", "poche", 0), (.60, .30, 6.0, 6.5, "menthe", "carre", .2), (.80, .66, 8.0, 7.5, "creme", "carre", -.1))
        for u0, v0, w, h, m_, fo, to in L:
            o += tags(cousu(G, u0, v0, w, h, 1.0, m_, "or_e" if fo == "poche" else None, fo, to, (0, 0, 70), 7, 9, .45, points=None if fo == "poche" else "fil", bombe=.8 if fo == "poche" else 0), "skirt", ond)


def echarpes_(o, k, tv, D):
    """Quatre royaumes, quatre echarpes : aucune ne connait les autres."""
    o.append(tour_etoffe((0, -.8, 155.6), 8.9, 9.6, 2.75, "or_e", (2.6, -2.9), 7, 3))
    o.append(tour_etoffe((.2, -.8, 152.6), 10.9, 11.4, 2.4, "rouille", (3.0, -4.6), 6, 9))
    g = np.random.default_rng(6)

    def pan_(P, w, mat, t="chest", plis=2.2, fr=True, n=24):
        P = spline(np.asarray(P, float), n)
        T_ = unit(np.gradient(P, axis=0))
        U = np.linspace(-1, 1, 9)
        out = unit(P - np.array([0, 0, 0]) - np.stack([0 * P[:, 0], 0 * P[:, 1], P[:, 2]], 1))
        S = unit(np.cross(T_, out))
        k_ = np.interp(np.linspace(0, 1, n), [0, .2, 1], [.55, .9, 1.0])
        G = np.array([[P[i] + S[i] * u * w * k_[i] + out[i] * (.55 * math.sin(u * plis * PI + i * .12) + .1) for u in U] for i in range(n)])
        o.append(tag(coque(G, mat, None, (0, 0, 120), .45, .3, .1, .1, 0, 10, n - 2, False, (0, 0, 0, 0), True, angle=32), t, lambda Q: .35 * np.clip((140 - Q[:, 2]) / 60, 0, 1)))
        if fr:
            c = {"or_e": (A3(.36, .20, .04), A3(.80, .52, .14)), "rouille": (A3(.24, .07, .03), A3(.52, .18, .07)), "creme": (A3(.42, .36, .24), A3(.74, .66, .50)), "prune": (A3(.12, .04, .07), A3(.28, .10, .18))}[mat]
            K = []
            for i in range(20):
                u = -1 + 2 * (i + .5) / 20
                p = P[-1] + S[-1] * u * w * k_[-1] + out[-1] * .55 * math.sin(u * plis * PI + n * .12)
                d = unit(T_[-1] + g.normal(0, .12, 3))
                K.append(([p - d * .4, p + d * 1.0, p + d * 2.1, p + d * g.uniform(2.8, 3.8)], .26, *c, out[-1]))
            o.append(tag(poils(K), t, lambda Q: Q[:, 2] * 0 + .35 * float(np.clip((140 - P[-1][2]) / 60, 0, 1))))
    pan_([(9.0, -12.4, 150), (10.6, -16.0, 143), (11.2, -19.2, 132), (11.8, -19.6, 120), (13.4, -19.4, 110)], 3.7, "or_e")
    pan_([(-8.0, 11.4, 153), (-10.0, 15.4, 146), (-12.0, 16.4, 132), (-13.4, 16.8, 116), (-16.4, 19.4, 97)], 4.4, "rouille", n=28)
    pan_([(10.0, 12.0, 153), (13.5, 15.2, 146), (15.0, 15.6, 134), (15.4, 15.8, 124)], 3.6, "creme", n=18)


def bras_(o, k):
    """Manches de la veste, coudes rapieces, revers doubles ; mitaines de laine, bracelets."""
    for s, c_ in ((1, "l"), (-1, "r")):
        manche_(k, "vert", c_, ((-.04, .06, .12, .60, .85, 1.0), (2.7, 2.5, 2.1, 1.9, 2.9, 3.4)), (-.04, 1.0), 11 + s, None, 4, .7, ((.08, .08, 46, .7),), dome=.62, m=40, n=26, nv=30)
        m_ = o[-1]
        a, b = k.b * (s, 1, 1), k.a * (s, 1, 1)
        froisse(m_, a, b, 13, 1.15, 5 + s, ((.10, .07), (.34, .10), (.60, .08)))
        for q in colle(m_, a, b, 1.5 if s > 0 else -.9, .52, 7.5, 8.0, "or_e" if s > 0 else "prune", None):
            o.append(tag(q, "upperarm_" + c_))
        q = gaine(k.vb, k.A, k.c, k.b, (.20, 1.08), ([.20, .5, .86, .98, 1.08], [1.4, 2.0, 1.8, 1.1, .4]), "vert", None, 4, .7, ((.88, .07, 60, .7),), 22, 40, .6, .9, seed=6 + s, nv=26, far=20)
        froisse(q, k.c, k.b, 12, 1.0, 15 + s, ((.42, .06), (.84, .07), (.66, .08)))
        n0 = len(o)
        k.membre(q, "lowerarm_l", c_)
        for p in colle(o[n0], k.c * (s, 1, 1), k.b * (s, 1, 1), 2.6 * s, .88, 8.0, 9.0, "cuirb", None):
            o.append(tag(p, "lowerarm_" + c_))
        k.membre(gaine(k.vb, k.A, k.c, k.b, (.08, .36), ([.08, .22, .36], [4.2, 3.8, 3.3]), "vert2", "or_e", 3, .5, (), 10, 44, .7, .8, seed=9 + s, nv=6, far=20, cotes=(1, 1), dos=True, doublure="gilet2", fil=(.5, .2)), "lowerarm_l", c_)
        k.membre(gaine(k.vb, k.A, k.c, k.b, (-.02, .22), ([-.02, .1, .22], [1.6, 1.3, 1.8]), "chemise", None, 7, .8, ((.03, .05, 90, .6),), 10, 36, .4, .6, seed=3 + s, nv=6, far=16), "lowerarm_l", c_)
    o.append(chairm_(k, MAIN, None, TEINT, "auto", .7, nom="mains"))
    for t in (-.035, -.066, -.097):                                                 # la gauche est bandee : la manivelle fait des ampoules
        anneau_membre(k, k.vb, k.A, k.c, k.b, t, 1.15, .75, "rouille", None, .45, .25, "hand_l", "l", 24)
    for t, r_ in ((-.055, "laiton"), (-.10, "cuirb")):
        anneau_membre(k, k.vb, k.A, k.c, k.b, t, .5, .9, r_, r_, .4, .2, "hand_l", "r", 22)


def dos_(o, k, tv, D):
    """Le chapeau des grandes occasions, pendu dans le dos ; dessous, couverture roulee et partitions."""
    L = []
    g = np.random.default_rng(8)

    def f(u, w):                                                                   # chapeau, axe +Y (dehors)
        a = TAU * u
        r = np.interp(w, [0, .08, .16, .34, .42, 1], [.3, 6.0, 8.6, 9.6, 10.2, 18.0]) + (w > .42) * (.8 * np.sin(2 * a + .4) + .5 * np.sin(5 * a)) * (w - .42) / .58
        h = np.interp(w, [0, .08, .16, .34, .42, 1], [9.0, 9.4, 8.2, 2.0, .6, .2]) - 1.6 * np.exp(-(np.cos(a) / .45) ** 2) * (w < .12) + np.clip((w - .42) / .58, 0, 1) ** 1.6 * (1.7 * np.cos(2 * a) + .8 * np.sin(3 * a + 1))
        return np.sin(a) * r, h, np.cos(a) * r * 1.05
    G = grille(f, 34, 73)
    L.append(coque(G, "feutre", "or_e", (0, -60, 0), .7, .8, .22, .15, -.3, 56, 17, True, (0, 1, 0, 0), True, angle=30))
    A_ = np.linspace(0, TAU, 41)[:-1]
    for i, (w0, w1, m_) in enumerate(((.40, .34, "menthe"), (.33, .27, "rouille"), (.26, .20, "creme"))):               # un ruban par royaume (le quatrieme est vendu)
        G2 = np.array([[A3(*[float(np.asarray(q)) for q in f(np.array(a / TAU), np.array(w))]) * (1.045, 1, 1.045) + (0, .1, 0) for a in A_] for w in np.linspace(w0, w1, 4)])
        L.append(coque(G2, m_, None, (0, -20, 0), .4, .3, .1, .1, -.2, 40, 3, True, (0, 0, 0, 0), angle=26))
    p = A3(8.6, 4.6, 3.0)
    for d, l, w, m_ in (((.55, .22, .80), 25, 2.6, "plume"), ((.80, .30, .50), 19, 2.2, "plume2")):
        d = unit(d)
        n = unit(A3(-.2, 1, 0) - d * (A3(-.2, 1, 0) @ d))
        e = np.cross(d, n)
        B_ = [(0, .08), (.10, .42), (.22, .80), (.30, .62), (.33, .98), (.48, 1.05), (.55, .74), (.58, 1.0), (.72, .92), (.78, .60), (.81, .78), (.92, .48), (1, .04)]
        V, F = [], []
        for t, q in B_:
            c = p + d * l * t + n * (1.8 * math.sin(t * PI * .6)) + e * 2.0 * t * t
            V += [c - e * w * q - d * .8 * q - n * .25, c + n * .22, c + e * w * q - d * .8 * q - n * .25]
        for i in range(len(B_) - 1):
            F += [(3 * i, 3 * i + 1, 3 * i + 4, 3 * i + 3), (3 * i + 1, 3 * i + 2, 3 * i + 5, 3 * i + 4)]
        q = mesh("plume", np.array(V), F, M[m_])
        apply_mod(q, "SOLIDIFY", thickness=.16)
        L.append(net(q, 20))
        L.append(net(tube(np.array(V)[1::3] + n * .15, [.24, .04], 4, M["ivoire"]), 20))
    L += [net(q, 20) for q in cabochon((8.8, 4.2, 2.6), 1.7, 1.7, "laiton", "or_e", (.8, .5, 0), .7, 12)]
    for a, m_ in ((2.4, "laiton"), (3.0, "menthel"), (3.6, "laiton")):                 # epingles
        c = A3(math.sin(a) * 13.6, 1.3, math.cos(a) * 13.6)
        L += [net(q, 20) for q in cabochon(tuple(c), 1.15, 1.15, m_, "laiton", (0, 1, 0), .5, 8)]
    t = math.radians(-9)
    R = np.array([[1, 0, 0], [0, math.cos(t), -math.sin(t)], [0, math.sin(t), math.cos(t)]])
    for q in L:
        setV(q, getV(q) @ R.T + (-1.5, 17.6, 133))
    o += tags(L, "chest")
    for s in (1, -1):                                                              # cordon du chapeau, glisse sous le col
        o.append(tag(net(tube(spline(np.array([(s * 9.0, 18.4, 142), (s * 9.4, 15.6, 150.5), (s * 8.8, 11.4, 156.0), (s * 7.6, 7.0, 155.5)]), 12), .42, 5, M["cuirb"]), 26), "chest"))
    # Couverture roulee, partitions
    c = A3(0, 19.0, 104.5)
    n, m = 25, 24
    TH = np.linspace(0, TAU, n)
    Gx = np.array([[(x * 19.5, 5.2 * (1 - .10 * abs(x) ** 8 + .05 * math.sin(x * 15)) * math.cos(a), 5.2 * (1 - .10 * abs(x) ** 8 + .05 * math.sin(x * 15)) * math.sin(a)) for a in TH[:-1]] for x in np.linspace(-1, 1, m)]) + c
    o.append(tag(coque(Gx, "laine", None, tuple(c), .4, .3, .1, .1, -.2, 24, 20, True, (0, 0, 0, 0), True, angle=32), "belly"))
    for s in (1, -1):
        P = [(s * 19.4, c[1] + r * math.cos(a), c[2] + r * math.sin(a)) for a, r in zip(np.linspace(0, 5.4 * PI, 40), np.linspace(.5, 4.7, 40))]
        o.append(tag(net(tube(np.array(P), .48, 4, M["laine" if s > 0 else "laine"]), 26), "belly"))
        o.append(tag(net(tour([(.1, -.2), (4.9, -.2), (4.9, .2), (.1, .2)], "gilet2", "x", (s * 19.2, c[1], c[2]), 18), 24), "belly"))
        o.append(tag(anneau_((s * 11, c[1], c[2]), (0, 1, 0), (0, 0, 1), 5.75, .85, "cuirb", 21, 5, aplat=None), "belly"))
        o += tags(boucle4((s * 11, c[1] + 6.4, c[2] + 1.0), (0, 1, .1), (1, 0, 0), 2.6, 2.4, "laiton", .4), "belly")
    for i, (dy, dz, r, l) in enumerate(((1.0, 7.0, 1.9, 17), (4.6, 5.9, 1.6, 14), (-2.0, 7.4, 1.5, 15))):
        q = c + A3((-1) ** i * 2.0, dy, dz)
        o.append(tag(net(tube([q - (l, 0, 0), q + (l, 0, 0)], [r, r], 9, M["papier"]), 30), "belly"))
        o.append(tag(net(tour([(.1, -.1), (r * .6, -.1), (r * .6, .1), (.1, .1)], "sombre", "x", q + (l + .05, 0, 0), 9), 20), "belly"))
        o.append(tag(anneau_(q + (3 * i - 3, 0, 0), (0, 1, 0), (0, 0, 1), r + .15, .35, ("menthe", "rouille", "or_e")[i], 13, 4), "belly"))


def hanches_(o, k, tv, D):
    """Ceinture, vielle a la hanche gauche et sa sangle brodee, tambourin a la cuisse droite, quatre medailles."""
    TH = np.linspace(-PI, PI, 57)[:-1]
    G2 = enroule(tv, D, (0, -1, 70), (0, -1, 170), TH[None], (np.array([103.4, 101.2, 99.0])[:, None] - 70) / 100, 3.3, 40, 1.0, True)
    o.append(tag(coque(G2, "cuirb", "cuirn", (0, -1, 101), .7, .55, .2, .14, -.6, 50, 3, True, (1, 1, 0, 0), angle=26), "pelvis"))
    o += tags(boucle4(G2[1, 28] + (-2.0, -1.1, 0), (0, -1, 0), (1, 0, 0), 3.8, 3.4, "laiton", .65), "pelvis")
    # Vielle
    L = vielle_()
    ex = unit(A3(.80, .30, .50))
    ny = unit(A3(-.42, .90, .02))                                                    # +Y local = vers le corps
    ny = unit(ny - ex * (ny @ ex))
    ez = np.cross(ex, ny)
    R = np.stack([ex, ny, ez], 1)
    c = A3(15.5, -23.5, 95.0)
    for q in L:
        setV(q, getV(q) @ R.T + c)
    o += tags(L, "pelvis")
    X = [(-12.0, 151.0), (-9.0, 143), (-5.0, 131), (-2.0, 119), (0, 108)]
    P = repousse(k, tv.onto(D, [(x, 0, z) for x, z in X], (0, -1, 0), 5.4)[None], 5.4, 2, 0)[0]
    P = np.vstack([[(-13.0, 10.0, 150.5), (-13.4, 1.0, 157.6)], P, [R @ A3(-14.5, 0, 2) + c]])
    S = spline(P, 40)
    S[:, 1] = flou(S[:, 1:2], 1.4, 0)[:, 0]
    o.append(ruban(S, 2.1, "prune", "or_e", (.8, 0, .4), "chest", 0, .6, .5, 36, dehors=(0, 0, 128)))
    P = tv.onto(D, [(x, 0, z) for x, z in ((-11, 147), (-4, 136), (5, 124), (14, 113))], (0, 1, 0), 4.2)
    P = np.vstack([[(-13.4, 1.0, 157.6)], P, [(24.5, 2, 106.5)], [R @ A3(19.0, 0, 0) + c]])
    o.append(ruban(P, 2.1, "prune", "or_e", (.7, 0, .6), "chest", 0, .6, .5, 32, dehors=(0, 0, 124)))
    for i in range(18, 36, 4):                                                       # petites notes de laiton sur la sangle
        n = unit(S[i] - A3(0, 0, S[i][2]))
        o += tags(bouton(S[i] + n * .9, n, .8, "laiton" if i % 8 else "menthel", "chest"), "chest")
    # Tambourin
    c, n = A3(-22.6, -11.0, 76.0), unit(A3(-.72, -.68, .10))
    u = unit(np.cross((0, 0, 1), n))
    w = np.cross(n, u)
    R = np.stack([u, w, n], 1)
    L = [lathe([(8.0, -2.4), (9.2, -2.4), (9.5, -2.0), (9.5, 1.6), (9.1, 2.0), (8.0, 2.0)], 28, M["bois_"], "cercle", cap=False)]
    A_ = np.linspace(0, TAU, 25)[:-1]
    q = mesh("peau", np.array([(math.cos(a) * 8.9, math.sin(a) * 8.9, 2.05) for a in A_] + [(0, 0, 1.75)]), [(i, (i + 1) % 24, 24) for i in range(24)], M["peau_t"])
    L.append(net(q, 30))
    for r, e, m_ in ((9.35, .42, "laiton"), (6.4, .20, "menthel"), (2.6, .20, "menthel")):
        L.append(anneau_((0, 0, 2.1), (1, 0, 0), (0, 1, 0), r, e, m_, 27, 4))
    for i in range(6):                                                               # portee peinte et sequins
        a = i * TAU / 6 + .3
        d = A3(math.cos(a), math.sin(a), 0)
        L.append(net(tube([d * 3.6 + (0, 0, 2.05), d * 5.6 + (0, 0, 2.1)], [.30, .22], 4, M["menthel"]), 20))
        for z in (-.75, .35):
            L.append(net(tour([(.1, -.18), (1.9, -.18), (1.9, .12), (.1, .3)], "laiton", "z", d * 9.6 + (0, 0, z), 10), 22))
    for q in L:
        setV(q, getV(q) @ R.T + c)
        o.append(tag(q, "thigh_r"))
    o.append(tag(ruban([c + w * 8.6, c + w * 14 - n * 2.5, A3(-18.6, -4.5, 100.5)], 1.4, "cuirb", "cuirn", tuple(u), "thigh_r", 0, .5, .3, 12, dehors=(0, 0, 90)), "thigh_r"))
    # Medailles des quatre royaumes
    P = np.array([(-6.0, -17.6, 99.5), (-9.0, -19.4, 93.5), (-13.0, -18.8, 93.0), (-16.6, -14.4, 99.5)])
    o += tags(chaine_(P, .75, "laiton", .62, 4, 8), "skirt")
    S = spline(P, 40)
    for i, m_ in ((9, "laiton"), (17, "etain" if "etain" in M else "acier_f"), (24, "laiton"), (31, "acier_f")):
        n = unit(S[i] * (1, 1, 0))
        o += tags(cabochon(tuple(S[i] - (0, 0, 2.2)), 1.7, 1.7, m_, "laiton", tuple(n), .45, 10, .6), "skirt")


def jambes_(o, k):
    """Culotte rayee rapiecee, rentree dans des bottes poussiereuses a revers ; ficelle a la botte gauche."""
    o.append(bassin(k, "panta", 78, 101, 1.0, .35, .3))
    jb, a, b = pantalon(k, "panta", 26, ([0, .06, .18, .36, .60, .82, 1], [7.4, 8.8, 9.6, 9.6, 10.4, 11.0, 10.4]), 6, 1.1, ((.10, .08, 46, .8),), 9, m=48, nv=34, n=34)
    froisse(jb, a, b, 22, 1.7, 4, ((.20, .07), (.32, .05), (.86, .07), (.60, .10)), (1.2, 2.4), (.5, 1.3), 3.0)
    for th, t, w, h, m_, c_ in ((.1, .30, 8.5, 9.0, "rouille", "l"), (.2, .34, 8.0, 8.0, "menthe", "r"), (2.8, .55, 8.0, 9.0, "panta2", "r"), (3.3, .26, 7.0, 7.0, "or_e", "l")):
        for p in colle(jb, a, b, th, t, w, h, m_, None):
            k.membre(p, "auto", c_)
    e = arbre_(jb)
    d = unit(b - a)
    f = unit(A3(0, -1, 0) - d * (d @ A3(0, -1, 0)))
    l = np.cross(f, d)
    l = l * (1 if l[0] > 0 else -1)
    for th in (PI / 2, PI):
        n = f * math.cos(th) + l * math.sin(th)
        P_ = np.array([a + (b - a) * t + n * (hauteur_(e, a + (b - a) * t, n, 40) + .2) for t in np.linspace(.20, .96, 16)])
        k.membre(net(tube(flou(P_, 1.0, 0), .32, 4, M["panta2"]), 24), "auto")
    k.membre(jb, "auto")
    F = chausse(k, "botte", "sombre", 34, 2.0, .55)
    q = gaine(k.vj, F, k.p, k.g, (.06, .68), ([.06, .2, .45, .68], [.9, 1.2, 1.3, 1.7]), "botte", None, 2, .5, (), 26, 46, .5, .6, seed=5, nv=22, far=20)
    froisse(q, k.p, k.g, 13, 1.0, 8, ((.13, .05), (.34, .07), (.50, .05)), (.9, 1.6), (.5, 1.2), 2.0)
    n0 = len(o)
    k.membre(q, "calf_l")
    for q, th, t0, w_, h_, m_, c_ in ((o[n0 + 1], 1.2, .44, 6.5, 7.0, "botte2", "r"), (o[n0], 2.7, .46, 6.5, 6.0, "cuirb", "l")):           # rustines
        s = 1 if c_ == "l" else -1
        for p in colle(q, k.p * (s, 1, 1), k.g * (s, 1, 1), th * s, t0, w_, h_, m_, None):
            o.append(tag(p, "calf_" + c_))
    k.membre(gaine(k.vj, F, k.p, k.g, (.56, .84), ([.56, .66, .84], [4.4, 4.0, 2.6]), "botte2", "cuirb", 3, .7, (), 12, 46, .7, .9, seed=7, nv=9, far=22, cotes=(1, 0), dos=True, doublure="cuirb", fil=(.6, .25)), "calf_l")
    anneau_membre(k, k.vj, F, k.p, k.g, .02, 1.5, 1.5, "cuirb", "cuirn", .6, .35, "calf_l", "lr", 28)
    for t in (.24, .30, .37):
        anneau_membre(k, k.vj, F, k.p, k.g, t, .55, 2.9, "corde", None, .5, .2, "calf_l", "l", 28)
    anneau_membre(k, k.vj, F, k.p, k.g, .27, 1.3, 2.9, "cuirb", "cuirn", .5, .3, "calf_l", "r", 28)
    for y0 in (-2.6, -.4):                                                        # coutures du cou-de-pied
        p0 = k.vj.onto(F, [(k.e[0] + x - .4, k.e[1] + 4.5 + y0, 30) for x in np.linspace(-3.6, 3.6, 13)], (0, 0, 1), .25)
        p0 = p0[p0[:, 2] < 14]
        if len(p0) > 4:
            k.membre(net(tube(p0, .30, 4, M["botte2"]), 24), "foot_l")


if __name__ == "__main__":
    recule(1.05, 5)
    principal2(globals())
