"""Ossian, le Carillonneur : sonneur de cloches mort depuis longtemps, tout un carillon sur le dos (voir CHAMPIONS.md, numero 24).

Lancer : pool.ps1 -Max 2 'h_ossian:croquis24' | 'h_ossian:champion24' | 'h_ossian:arme24'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from h_hilda import *
import h_hilda as HH

brancher(sys.modules[__name__])
armes.coque = bd.coque

TEINT = (.215, .255, .275)
SPEC = (.35, .75, 1.0)


# ------------------------------------------------------------------ Outils
def motif_glas(res=512):
    """Broderie de l'etole : une petite cloche sous une croix, entre deux filets de losanges."""
    y, x, aa = xy(res)
    aa *= 2
    p = lambda d: np.clip(.5 - d / aa, 0, 1)
    X_ = np.abs(x - .5)
    larg = np.interp(y, [.26, .29, .33, .42, .54, .60, .63], [.235, .235, .185, .145, .125, .085, 0])
    A = p(np.maximum(X_ - larg, np.maximum(.255 - y, y - .63)))
    A = A * (1 - p(np.abs(y - .345) - .012)) * (1 - p(np.abs(y - .545) - .009))
    A = np.maximum(A, p(np.hypot(X_, y - .215) - .040))
    A = np.maximum(A, p(np.abs(np.hypot(X_, y - .665) - .035) - .013))
    A = np.maximum(A, p(np.maximum(X_ - .018, np.abs(y - .84) - .10)))
    A = np.maximum(A, p(np.maximum(X_ - .075, np.abs(y - .865) - .018)))
    for x0 in (.06, .94):
        A = np.maximum(A, p(np.abs(x - x0) * 1.6 + np.abs((y * 6) % 1 - .5) / 6 * 1.0 - .045))
    return HH.image_motif("glas", A)


def oriente(q, c, d, tour=0.0, s=1.0):
    """Pose une piece modelee avec sa bouche vers -Z : l'origine va en c, -Z devient d."""
    z = -unit(d)
    x = unit(np.cross((0, 1, .001) if abs(z[1]) < .9 else (1, 0, 0), z))
    y = np.cross(z, x)
    x, y = x * math.cos(tour) + y * math.sin(tour), y * math.cos(tour) - x * math.sin(tour)
    P = getV(q) * s
    setV(q, np.asarray(c, float) + P[:, :1] * x + P[:, 1:2] * y + P[:, 2:] * z)
    return q


PROF = [(.30, -.012), (.46, -.055), (.535, -.15), (.56, -.30), (.595, -.48), (.665, -.66), (.78, -.81), (.92, -.915), (1.0, -.965), (.99, -1.0)]


def cloche(r, h, mat="bronze", clair="bronzec", seg=16, battant=True, anse=True, bandes=1, coeur=False, cote=0.0):
    """Vraie forme de cloche : epaule, robe, pince. Bouche vers -Z, accrochee par l'origine."""
    ext = [(0.0, 0.0)] + PROF
    dedans = [(.90, -.985), (.74, -.80), (.58, -.60), (.50, -.30), (.42, -.12), (0, -.09)]
    L = [net(lathe([(a * r, b * h) for a, b in ext + dedans][::-1], seg, M[mat], "cloche"), 26)]      # profil de bas en haut : la peau regarde dehors
    R = lambda z: float(np.interp(-z, [-b for _, b in PROF], [a for a, _ in PROF])) * r
    Z = {0: (), 1: (-.19, -.80), 2: (-.17, -.225, -.62, -.80, -.845)}[bandes]
    for z in Z:                                                                    # filets en relief
        e = .028 * r + .10
        L.append(net(lathe([(R(z) - .1, z * h + e), (R(z) + e, z * h + e * .5), (R(z) + e, z * h - e * .5), (R(z) - .1, z * h - e)][::-1], seg, M[clair], "filet"), 24))
    if anse:
        a = np.linspace(0, PI, 7)
        for t in ((0, PI / 2) if r > 6 else (cote,)):                               # couronne d'anses
            e = A3(math.cos(t), math.sin(t), 0)
            L.append(net(tube(np.stack([np.cos(a) * r * .24, 0 * a, np.sin(a) * r * .34 - .2], 1) @ np.array([e, (-e[1], e[0], 0), (0, 0, 1)]), r * .065 + .12, 5, M[clair]), 24))
    if battant:
        L.append(net(tube([(0, 0, -.12 * h), (.05 * r, 0, -.62 * h), (.10 * r, 0, -.90 * h), (.11 * r, 0, -1.12 * h)], [.05 * r + .08, .05 * r + .08, .20 * r, .07 * r], 7, M["spectre" if coeur else "ferr"]), 24))
    return L


def cloche_fendue(r, h):
    """La tete du marteau : bronze epais ouvert par une grande fente en zigzag, lumiere spectrale dedans."""
    L = []
    n, m = 25, 60
    v = np.linspace(0, 1, n)
    zz = np.interp(v, np.linspace(0, 1, len(PROF)), [b for _, b in PROF]) * h
    rr = np.interp(-zz / h, [-b for _, b in PROF], [a for a, _ in PROF]) * r
    k = -zz / h
    w = np.interp(k, [0, .14, .30, .48, .62, .78, .90, 1.0], [.012, .03, .11, .13, .24, .27, .43, .58])            # demi-angle de la fente
    c = np.interp(k, [0, .14, .24, .36, .47, .60, .70, .83, 1.0], [.02, .05, -.12, .13, -.10, .16, -.06, .12, .02])   # elle zigzague
    G = np.zeros((n, m, 3))
    for i in range(n):
        a = np.linspace(c[i] + w[i], c[i] - w[i] + TAU, m)
        bosse = 1 + .012 * np.sin(a * 5 + k[i] * 9) - .05 * np.exp(-((a - 3.6) / .30) ** 2 - ((k[i] - .80) / .10) ** 2)      # un coup recu
        G[i] = np.stack([np.sin(a) * rr[i] * bosse, -np.cos(a) * rr[i] * bosse, 0 * a + zz[i] - .9 * (k[i] > .97) * np.abs(np.sin(a * 3.5 + 1)) ** 6], 1)
    q = coque(G, "bronze", "bronzec", (0, 0, -h * .5), 1.5, 1.1, .35, .25, 0, 56, 22, False, (0, 1, 1, 1), True, angle=24)
    L.append(tailler(q, 3.0, .35, 14, 6))
    L.append(net(lathe([(0, .3), (.30 * r, .25), (.42 * r, -.03 * h), (.30 * r, -.10 * h), (0, -.10 * h)][::-1], 16, M["bronze"], "calotte"), 24))
    R = lambda z: float(np.interp(-z, [-b for _, b in PROF], [a for a, _ in PROF])) * r
    for z, e in ((-.155, .50), (-.20, .32), (-.61, .55), (-.83, .62), (-.875, .34)):      # filets interrompus par la fente
        ki = float(np.interp(-z, k, w)), float(np.interp(-z, k, c))
        a = np.linspace(ki[1] + ki[0] + .03, ki[1] - ki[0] - .03 + TAU, 44)
        L.append(net(tube(np.stack([np.sin(a) * (R(z) + .12), -np.cos(a) * (R(z) + .12), 0 * a + z * h], 1), e, 5, M["bronzec"]), 26))
    for i in range(11):                                                            # croix et losanges en relief entre les filets
        a = .55 + (TAU - 1.1) * i / 10
        z = -.72
        e, t = A3(math.sin(a), -math.cos(a), 0), A3(math.cos(a), math.sin(a), 0)
        p = e * (R(z) + .35) + (0, 0, z * h)
        if i % 2:
            L.append(net(tube([p + (0, 0, 1.5), p - (0, 0, 1.7)], [.42, .42], 4, M["bronzec"]), 10))
            L.append(net(tube([p + t * 1.0 + (0, 0, .5), p - t * 1.0 + (0, 0, .5)], [.40, .40], 4, M["bronzec"]), 10))
        else:
            L.append(net(H.blob(tuple(p), (.75, .75, 1.0), "patine", sub=1), 10))
    # Lumiere : un coeur irregulier, puis le battant
    L.append(net(lathe([(0, -.12 * h), (.34 * r, -.14 * h), (.42 * r, -.34 * h), (.45 * r, -.55 * h), (.52 * r, -.72 * h), (.40 * r, -.80 * h), (0, -.74 * h)][::-1], 12, M["spectre"], "ame"), 0))
    L.append(net(tube([(0, 0, -.60 * h), (.3, .2, -.86 * h), (.5, .3, -1.02 * h), (.5, .3, -1.20 * h)], [.10 * r, .10 * r, .27 * r, .10 * r], 9, M["ferr"]), 26))
    g = np.random.default_rng(3)
    for i in range(9):                                                             # felures lumineuses qui partent de la fente
        z = -(.24 + .070 * i)
        s = 1 if i % 2 else -1
        a0 = float(np.interp(-z, k, c)) + s * float(np.interp(-z, k, w))
        A = a0 + s * np.array((.0, .10, .17, .30)) * g.uniform(.8, 1.8)
        Z_ = z * h + np.array((0, .9, -.2, 1.3)) * g.uniform(.7, 1.5) * g.choice((-1, 1))
        RR = np.array([R(q / h) for q in Z_]) + .10
        L.append(net(tube(np.stack([np.sin(A) * RR, -np.cos(A) * RR, Z_], 1), [.34, .26, .20, .03], 4, M["spectre"]), 0))
    a = np.linspace(0, PI, 9)
    for t in (0, PI / 2):
        e = A3(math.cos(t), math.sin(t), 0)
        L.append(net(tube(np.stack([np.cos(a) * r * .26, 0 * a, np.sin(a) * r * .30], 1) @ np.array([e, (-e[1], e[0], 0), (0, 0, 1)]), r * .085, 6, M["bronzec"]), 24))
    return L


def maillons(P, r, mat="ferr", ep=.60, saute=()):
    """Vrais maillons alternes le long d'un trajet ; saute = numeros absents."""
    P = spline(np.asarray(P, float), 200)
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    n = max(2, int(L[-1] / (r * 1.95)))
    out = []
    for i in range(n):
        if i in saute:
            continue
        s = (i + .5) / n * L[-1]
        c = np.array([np.interp(s, L, P[:, k]) for k in range(3)])
        k = int(np.clip(np.searchsorted(L, s), 1, 198))
        d = unit(P[k + 1] - P[k - 1])
        u = unit(np.cross(d, (.2, 1, .3)))
        w = np.cross(d, u)
        u = unit(u + w) if i % 2 else unit(u - w)
        a = np.linspace(0, TAU, 9)
        out.append(net(tube(c + d * (np.cos(a) * r * 1.35)[:, None] + u * (np.sin(a) * r * .82)[:, None], r * ep * .5, 4, M[mat]), 26))
    return out


def bougie(c, r, h, seed=1):
    """Cierge coule et sa flamme bleue."""
    g = np.random.default_rng(seed)
    c = A3(*c)
    L = [net(lathe([(0, -.4), (r * 1.7, -.3), (r * 1.5, .5), (r * 1.05, .9), (r, h * .5), (r * .96, h - .3), (r * .7, h), (0, h - .5)], 9, M["cire"], "cierge"), 28)]
    for i in range(5):                                                             # coulures
        a = i * TAU / 5 + g.uniform(-.3, .3)
        e = A3(math.cos(a), math.sin(a), 0)
        l = g.uniform(.35, .85) * h
        L.append(net(tube([e * r * .85 + (0, 0, h - .2), e * r * 1.05 + (0, 0, h - l * .5), e * r * 1.08 + (0, 0, h - l)], [.22, .30, .42], 5, M["cire"]), 28))
    L.append(net(pointe([(0, 0, h - .3), (.1, 0, h + 1.5), (.35, .2, h + 3.4), (.1, .4, h + 5.8)], r * .95, .03, "spectre", 9, 7, None, [.45, 1, .62, .03]), 0))
    L.append(net(pointe([(0, -.1, h), (.1, -.1, h + 1.3), (.2, 0, h + 2.9)], r * .55, .03, "blanc_s", 6, 6, None, [.5, 1, .03]), 0))
    for q in L:
        setV(q, getV(q) + c)
    return L


def marteau_glas():
    """Marteau du sonneur : la tete est une cloche de bronze fendue, coiffee d'un mouton de bois ferre."""
    armes.matieres()
    r, h = 15.0, 28.0
    L = [poutre([(0, .6, -66), (0, -.5, -30), (0, .4, 10), (0, 0, 50), (0, -1.0, 78)], [1.9, 1.75, 1.7, 1.9, 2.3], [1.9, 1.75, 1.7, 1.9, 2.3], "bois", (1, 0, 0), 2.6, 9, 24, 18)]
    poignee(L, -16, 17, 1.95, "cuir", "etole", 2.1, 1.15)
    bagues(L, [(-18, 1.4, 2.8), (19, 1.4, 2.8), (40, 1.6, 2.9), (57, 2.0, 3.2)], "ferr", seg=9)
    bagues(L, [(-63, 2.4, 3.3)], "ferr", seg=9)
    L.append(net(pointe([(0, .5, -65), (0, .5, -70), (0, .5, -78)], 2.3, .05, "ferc", 7, 6, None, [1, .8, .03], 12), 12))
    yc = 75.0                                                                      # axe de la tete
    # Mouton : gros bloc de chene, bandes de fer cloutees, bec de fer au dos
    q = poutre([(0, -13.5, yc), (0, -6, yc), (0, 4.5, yc)], [6.0, 6.8, 6.2], [7.2, 7.8, 7.0], "bois", (0, 0, 1), 6, 12, 12, 20)
    L.append(tailler(q, 4.0, .6, 14, 3))
    for y, w_ in ((-11.0, 1.5), (1.4, 1.5)):
        L.append(poutre([(0, y - w_, yc), (0, y + w_, yc)], [7.0], [8.1], "ferr", (0, 0, 1), 6, 12, 3, 20))
        for s in (1, -1):
            for z in (-4.5, 0, 4.5):
                L.append(net(H.blob((s * 7.0, y, yc + z), (.7, .85, .85), "ferc", sub=1), 16))
    for s in (1, -1):                                                              # etriers qui tiennent l'epaule de la cloche
        L.append(poutre([(s * 6.9, -10, yc), (s * 7.6, 2, yc), (s * 8.4, 9.0, yc), (s * 9.4, 14.0, yc)], [.8, .9, .8, .5], [2.2, 2.4, 2.1, 1.3], "ferr", (0, 0, 1), 6, 8, 12, 16))
        L.append(net(H.blob((s * 8.9, 10.0, yc), (.9, 1.1, 1.1), "ferc", sub=1), 16))
        q = poutre([(0, -10, yc + s * 7.9), (0, 2, yc + s * 8.2), (0, 9.0, yc + s * 9.0), (0, 13.5, yc + s * 9.8)], [2.0, 2.2, 1.9, 1.2], [.7, .8, .7, .5], "ferr", (0, 0, 1), 6, 8, 12, 16)
        L.append(q)
    L += tranche([(0, -13, yc), (0, -21, yc - 1), (0, -30, yc - 6.5)], [(0, 5.4), (.5, 3.6), (1, .1)], [(0, 5.4), (.5, 3.2), (1, .1)], [(0, 3.4), (.6, 2.0), (1, .15)], [(-1, .1, "ferc"), (-.5, .9, "ferr"), (.5, .9, "ferc"), (1, .1, None)], 16, angle=10) if False else [
        net(pointe([(0, -12.5, yc), (0, -20, yc - .8), (0, -31, yc - 7.0)], 4.6, .06, "ferr", 9, 6, ((1, 0, 0), .75), [1, .72, .40, .02], 12), 12), poutre([(0, -13.4, yc), (0, -15.4, yc)], [4.9], [5.6], "ferc", (0, 0, 1), 5, 12, 3, 18)]
    for q in cloche_fendue(r, h):                                                  # la bouche frappe vers +Y, la fente regarde le cote visible
        L.append(oriente(q, (0, 6.0, yc), (0, 1, 0), -1.15))
    for z in (1, -1):                                                              # deux chevilles
        L.append(net(tube([(0, -4 + z * 3.2, yc + 7.0), (0, -4 + z * 3.2, yc + 10.4)], [1.1, .9], 6, M["ferc"]), 14))
    # Chainette de clochettes et ruban violet
    P = [(0, -2.6, 55), (.4, -6.0, 49), (.2, -7.0, 40), (0, -7.4, 32)]
    L += maillons(P, .95)
    for q in cloche(3.4, 5.6, seg=10, bandes=0):
        L.append(oriente(q, (0, -7.4, 31), (0, 0, -1)))
    ruban_(L, (0, 2.0, 40), 27, 2.4, "etole", "orv", 1, (.15, .55, -.8))
    ruban_(L, (0, 2.0, 40), 19, 1.9, "etole", "orv", 4, (-.2, .75, -.6))
    return L


def matieres_ossian():
    mats3(bure=((.118, .070, .050), dict(soie=1)), burec=((.170, .092, .048), dict(soie=1)), bures=((.090, .050, .030), dict(soie=1)), bure2=((.062, .046, .042), dict(soie=1)), etole=((.185, .045, .330), dict(soie=1)), doubl=((.050, .030, .055), dict(soie=1)), lind=((.300, .285, .240), dict(soie=1)),
          cuirm=((.085, .048, .032), dict(rough=.5, edge=1.7, scale=.07, ao=6, bump=.1, cavity=.9)), peaug=((.215, .250, .268), dict(soie=1)), cire=((.520, .480, .370), dict(rough=.45, lo=.7, hi=1.3, edge=1.0)), osm=((.400, .370, .300), dict(rough=.6, lo=.5, hi=1.5, edge=1.3, scale=.1, ao=5)), page=((.480, .420, .300), dict(soie=1)))
    M["bronze"] = paint("bronze", (.050, .120, .092), (.225, .118, .038), (.420, .240, .085), .06, .36, .92, edge=2.0, bump=.08, cavity=.95, ao=6, grain=.18, genre=None)
    mk("bronzec", (.520, .310, .095), .30, .95, lo=.5, hi=1.7, edge=1.8, scale=.05, ao=5, bump=.04, cavity=.9, genre=None)
    mk("patine", (.060, .260, .215), .55, .35, lo=.55, hi=1.8, edge=1.5, scale=.06, ao=5, bump=.08, cavity=.9, genre=None)
    mk("ferr", (.060, .060, .070), .42, .90, lo=.45, hi=2.2, edge=2.2, scale=.05, ao=5, bump=.08, cavity=.95, genre=None)
    mk("ferc", (.210, .215, .240), .36, .92, lo=.45, hi=1.9, edge=2.0, scale=.05, ao=5, bump=.05, cavity=.9, genre=None)
    armes.acier_("orv", (.480, .300, .100), rough=.32)
    braise_("spectre", (.060, .420, 1.0))
    braise_("blanc_s", (.62, .92, 1.0))
    motif_glas()
    for n_, c_ in (("bronze", (.34, .20, .08)), ("bronzec", (.62, .40, .15)), ("patine", (.10, .36, .30)), ("ferr", (.13, .13, .15)), ("ferc", (.34, .35, .39))):
        M[n_].diffuse_color = (*c_, 1)
    M["crin"].diffuse_color = (.10, .08, .07, 1)


def devant(G, y0=-1.5):
    """Fonction (x, z) -> y : face avant d'une etoffe deja posee."""
    P = np.asarray(G, float).reshape(-1, 3)
    P = P[P[:, 1] < y0]

    def f(x, z):
        d = ((P[:, 0] - x) / 1.6) ** 2 + ((P[:, 2] - z) / 2.2) ** 2
        w = np.exp(-(d - d.min()))
        return float((P[:, 1] * w).sum() / w.sum())
    return np.vectorize(f)


def dents_manche(n, seed, a, trous=2):
    """Bord de manche dechire, en fraction du bras (bd.dechire compte ses longues entailles en centimetres)."""
    g = np.random.default_rng(seed)
    x = np.sort(np.concatenate([[0, 1], g.uniform(.02, .98, n)]))
    y = np.where(np.arange(len(x)) % 2, 0, g.uniform(*a, len(x)))
    y[g.choice(np.arange(1, len(x) - 1), trous, False)] += g.uniform(.14, .30, trous)
    y[-1] = y[0]
    return lambda u: np.interp(u, x, y)


def manche(a, b, T0, T1, R, mat, plis, creux, chute, dents, doublure=None, seed=1, m=40, nv=20):
    """Manche ample a bord dechire. T0(u) = position du bord (0 = main), T1 = haut ; chute(t) = tissu qui pend."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d, f, l = repere(a, b)
    p = np.random.default_rng(seed).uniform(0, TAU, 3)

    def F(u, v):
        t0 = T0 + dents(u)
        t = T1 + (t0 - T1) * v
        th = TAU * u
        r = np.interp(t, *R) + creux * pli(th * plis + p[0] + .7 * np.sin(th * 2 + p[1])) * (.3 + .7 * v) + .5 * pli(t * 34 + 1.4 * np.sin(th + p[2])) * np.exp(-((t - T1 + .12) / .16) ** 2)
        P = a + (b - a) * t[..., None] + (f * np.cos(th)[..., None] + l * np.sin(th)[..., None]) * r[..., None]
        bas_ = np.clip(-(f[2] * np.cos(th) + l[2] * np.sin(th)), 0, 1) ** 1.2
        P = P - np.array((0, 0, 1.0)) * (chute * np.clip((T1 - t) / (T1 - T0), 0, 1.2) ** 1.5 * bas_)[..., None]
        return P[..., 0], P[..., 1], P[..., 2]
    G = grille(F, nv + 4, m + 1)[:, :-1]
    return coque(G, mat, "bures", (a + b) / 2, .5, .9, .2, .14, 0, m, nv, True, (0, 1, 0, 0), True, doublure=doublure, angle=42)


def champion24():
    reset()
    rig("Manny")
    matieres_ossian()
    brode("etole", "glas", 9.4, (.560, .370, .130), None, .55, .95)
    bd.PLANS.clear()
    bd.PLANS.update(bure=7.0, burec=7.0, bure2=7.0, bures=6.0, etole=7.0, lind=3.5)
    o = []
    k = Chair(o, "homme", {"pelvis": .96, "spine": .92, "chest": 1.02, "neck": .92, "clav": 1.04, "upper": .88, "fore": .84, "mi": .80, "hand": 1.10, "thigh": .92, "shin": .86, "foot": 1.05}, poing=False)
    r = np.random.default_rng(24)
    # ---------------------------------------------------------------- Tete : peau tendue sur l'os, bouche cousue, deux lueurs
    noir_, creux_ = (.020, .026, .045), (.075, .095, .120)
    v, T = tete4(k, (.085, .112, .140), dict(menton=(0, -.35, -.20), menton2=(-.10, -.2, 0), angle=(.10, 0, .10), arcade=(.10, -.60, -.30), racine=(0, .35, 0), nez=(.10, .35, .10), base_nez=(0, .3, .1), pommette=(.75, -.55, .05), joue=(-1.05, .55, 0), front=(0, .1, 0), coin_ext=(.15, .1, -.2)), 9000, 1.02,
                 iris=(.55, .90, 1.0), sourcil=creux_, levres=(.150, .160, .185), cils=False, fronce=.8, epais=.5, taches=60, regard=(0, .02),
                 marques=[([(3.2, .55), (3.25, -.2), (3.1, -.95)], [1.0, 1.75, .85], noir_, .92, True), ([(5.6, -2.6), (5.0, -5.0), (3.9, -7.6)], [.25, .85, .15], creux_, .85, True), ([(1.2, 3.4), (2.6, 3.1), (4.2, 3.5)], [.05, .16, .04], creux_, .8, True), ([(0, 5.6), (2.4, 5.2), (4.4, 5.8)], [.10, .16, .04], creux_, .7, True)]
                 + [([(x, -6.2), (x * 1.04, -7.9)], [.075, .055], noir_, 1, True) for x in (.35, 1.05, 1.75)] + [([(5.2, 6.4), (4.6, 4.6), (4.9, 2.4)], [.04, .13, .04], (.05, .32, .62), .9, False, .5)])
    for s in (1, -1):                                                             # les lueurs : une braise bleue dans l'orbite, une trainee de lumiere
        p = v.onto(v.nu, [(E0[0] + s * 3.15, 0, E0[2] - .05)], (0, -1, 0), .05)[0]
        T.append(tag(net(H.blob(tuple(p + (0, -.10, 0)), (1.30, .95, .80), "spectre", sub=2), 0), "head"))
        T.append(tag(net(H.blob(tuple(p + (0, -.78, .02)), (.62, .42, .42), "blanc_s", sub=2), 0), "head"))
        T.append(tag(net(pointe([p + (s * .5, -.60, .05), p + (s * 2.0, -.55, .8), p + (s * 3.2, .2, 2.4), p + (s * 3.4, .9, 4.6)], .60, .03, "spectre", 9, 5, None, [.8, 1, .55, .03]), 0), "head"))
    n0 = len(o)
    capuchon(o, "burec", "bures", "doubl", .55, (7.7, 10.6, 11.0), 166.2, 2.5, 1.04)
    T_cap = o[n0:]
    del o[n0:]
    for q in T_cap:
        apply_mod(q, "DECIMATE", ratio=.50)
        net(q, 30)
        etiquette(q, lambda P: (np.full(len(P), H.ID["hair"]), 0 * P[:, 0]))
    o += T_cap
    log("tete")
    # ---------------------------------------------------------------- Peau grise visible
    tv = k.vt
    w = tv.new()                                                                 # dos voute
    w.D = k.T.copy()
    w.add(ell((0, 10.5, 141), (16.5, 9.5, 14.5)), 6.0)
    D = w.D
    q = k.peau(TRONC, lambda p: (p[:, 2] > 112) & (p[:, 1] < 6), "chair", teint=TEINT, nom="torse")
    apply_mod(q, "DECIMATE", ratio=.5)
    o.append(tag(net(q, 24), "auto"))
    o.append(chair_(k, AVANT, None, TEINT, "auto", .6, nom="bras"))
    for c_, t in ((1, "hand_l"), (-1, "hand_r")):
        o.append(chair_(k, MAIN, lambda p, c_=c_: p[:, 0] * c_ > 0, TEINT, t, .7, nom="main"))
    for s in (1, -1):                                                             # cotes et clavicules saillantes dans l'echancrure
        for i, z in enumerate((139.5, 135.0, 130.4, 125.6, 121.0)):
            a = np.linspace(.10, 1.05, 9) * s
            G = enroule(tv, k.T, (0, -1, 70), (0, -1, 160), a[None], ((z - 5.0 * np.abs(a) ** 1.3 - 70) / 90)[None], -.12, 30, 0)[0]
            o.append(tag(net(tube(G, [.15, .62, .74, .78, .78, .74, .66, .5, .2], 6, M["peaug"]), 30), "auto"))
    P = [(.4, 143.5), (-.7, 139.0), (.8, 135.2), (-.5, 131.0), (.7, 126.6), (-.3, 122.5), (.3, 118.0)]      # le sternum fendu : le glas sonne dedans
    P = [enroule(tv, k.T, (0, -1, 70), (0, -1, 160), np.array([[x / 11.0]]), np.array([[(z - 70) / 90]]), .10, 30, 0)[0, 0] for x, z in P]
    o.append(tag(net(tube(np.array(P), [.05, .55, .85, .62, .90, .50, .05], 5, M["spectre"]), 0), "auto"))
    o.append(tag(net(tube(np.array(P[1:6]) + (0, -.42, 0), [.03, .34, .24, .36, .03], 4, M["blanc_s"]), 0), "auto"))
    for i, (s, l) in enumerate(((1, 5.0), (-1, 5.8), (1, 6.2), (-1, 4.6))):           # la lumiere court entre les cotes
        z = (137.3, 133.0, 128.6, 124.0)[i]
        A = np.linspace(.03, l / 11.0, 5) * s
        Q = enroule(tv, k.T, (0, -1, 70), (0, -1, 160), A[None], ((z + np.array((0, .6, -.5, .3, -.9)) - 70) / 90)[None], .05, 30, 0)[0]
        o.append(tag(net(tube(Q, [.42, .34, .30, .20, .02], 4, M["spectre"]), 0), "auto"))
    # ---------------------------------------------------------------- Robe
    dents = dechire(17, 24, (1.0, 13.0), 4)
    robe, G = manteau(D, tv, 149.5, 17.0, lambda z: -.50 * sstep(112, 146, z) - .26 * sstep(80, 30, z) + .03, lambda z: .46 * sstep(116, 146, z) + .10 * sstep(74, 24, z) + .03, "bure", "bures", "doubl", 1.5, (9.5, 15.0), 9, 2.5, dents, 46, 100, bord=1.1, ep=.7, nu=84, nv=26, cotes=(0, 0, 1, 1), wave=.42, seed=5)
    o.append(robe)
    d2 = dechire(15, 11, (.5, 8.0), 3)
    o.append(jupe([(14.6, 97.0), (17.5, 78), (20.0, 50), (21.6, 24)], 11, 1.8, "bure2", None, 0, 0, .86, -1.2, 9, .6, .9, 20, 100, None, None, lambda a: d2(np.mod(a, TAU) / TAU), .36))
    fy = devant(G)
    # Pieces recousues sur la robe
    for i, (x, z, w_, h_, a_, m_) in enumerate(((13.5, 60, 4.6, 6.0, .16, "bure2"), (-14.5, 74, 4.0, 5.0, -.22, "bures"), (12.5, 122, 3.6, 4.4, .3, "bure2"))):
        f = lambda u, v_, x=x, z=z, w_=w_, h_=h_, a_=a_: ((x + (u * 2 - 1) * w_ * (1 + .1 * v_) + (v_ - .5) * h_ * a_ * 2), None, z - (v_ * 2 - 1) * h_ + (u - .5) * w_ * a_ * 2)

        def F(u, v_, f=f):
            X_, _, Z_ = f(u, v_)
            return X_, fy(X_, Z_) - .75, Z_
        t_ = "skirt" if z < 95 else "chest"
        wv = (lambda P: .42 * np.clip((99 - P[:, 2]) / 82, 0, 1) ** 1.4) if z < 95 else 0.0
        o.append(pan(F, m_, None, 7, 7, .35, .3, (0, 40, z), t_, wv, (0, 0, 0, 0), None, None, 6, 6))
        for j in range(5):                                                        # gros points de couture
            for s in (1, -1):
                X_, Y_, Z_ = (np.asarray(q_, float) for q_ in F(np.array([.5 + s * .40, .5 + s * .60]), np.array([.12 + .19 * j, .16 + .19 * j])))
                o.append(tag(net(tube(np.stack([X_, Y_ - .3, Z_], 1), .20, 4, M["lind"]), 0), t_, wv))
    # Manches : gauche longue et dechiree, droite arrachee au-dessus du coude
    dl, dr = dents_manche(9, 3, (.0, .20), 2), dents_manche(8, 6, (.0, .26), 1)
    k.membre(manche(k.b, k.a, .02, 1.04, ([-.1, 0, .3, .7, 1.04], [8.2, 8.0, 8.2, 8.4, 7.6]), "bure", 5, .7, 1.0, lambda u: 0 * u, None, 2, nv=14), "upperarm_l", "l")
    k.membre(manche(k.c, k.b, .14, 1.10, ([.0, .3, .7, 1.10], [13.0, 11.2, 8.8, 8.0]), "bure", 5, 1.3, 13.0, dl, "doubl", 4), "lowerarm_l", "l")
    k.membre(manche(k.b, k.a, .08, 1.04, ([-.1, 0, .3, .7, 1.04], [9.4, 9.0, 8.6, 8.4, 7.6]), "bure", 5, 1.0, 3.0, dr, "doubl", 7, nv=16), "upperarm_l", "r")
    for q in bandage(k.vb, k.A, k.c, k.b, .30, .98, 6, 2.0, "lind", .35, 8):
        k.membre(q, "lowerarm_l", "r")
    for q in bandage(k.vb, k.A, k.c, k.b, .02, .22, 3, 1.5, "lind", .35, 5):
        k.membre(q, "lowerarm_l", "l")
    # Fers brises au poignet droit, chaine qui pend
    k.membre(fourreau(k.c, k.b, (.06, .24), ([.06, .15, .24], [5.4, 5.9, 5.6]), "ferr", "ferc", 0, 0, 6, 24, .8, .5, (1, 1), nv=4), "lowerarm_l", "r")
    c = k.c * (-1, 1, 1) + (k.b - k.c) * (-1, 1, 1) * .15
    o += [tag(q, "lowerarm_r") for q in maillons([c + (0, 0, -5.4), c + (-.5, .5, -10), c + (0, 1, -18), c + (.6, .8, -25)], 1.55, saute=())]
    # ---------------------------------------------------------------- Etole violette, brodee de cloches
    for s, bas_, sd in ((1, 40.0, 1), (-1, 48.0, 2)):
        xc = lambda z, s=s: s * (np.interp(z, [40, 97, 118, 147], [10.6, 7.8, 9.4, 12.6]))
        de = dechire(5, 30 + sd, (0, 4.5), 0)

        def F(u, v_, s=s, xc=xc, bas_=bas_, de=de):
            z = 147.0 - (147.0 - bas_ - de(u)) * v_
            X_ = xc(z) + (u * 2 - 1) * np.interp(v_, [0, .4, 1], [3.6, 4.0, 5.0])
            return X_, fy(xc(z), z) * .35 + fy(X_, z) * .65 - 1.5 - .5 * (1 - (u * 2 - 1) ** 2) - 1.2 * sstep(90, 50, z), z
        o.append(etiquette(pan(F, "etole", "orv", 34, 9, .5, .9, (0, 40, 90), "chest", 0.0, (0, 1, 1, 1), "doubl", (.8, .35), 8, 30), lambda P: (np.where(P[:, 2] > 97, H.ID["chest"], H.ID["skirt"]), .42 * np.clip((97 - P[:, 2]) / 80, 0, 1) ** 1.4)))
        for i in range(6):                                                        # franges
            u = np.array((i + .5) / 6)
            X_, Y_, Z_ = F(u, np.array(1.0))
            p = A3(float(X_), float(Y_), float(Z_))
            o.append(tag(net(tube([p + (0, 0, .5), p + (.1, -.2, -2.5), p + (.2, .1, -5.0 - (i % 3))], [.35, .5, .12], 5, M["orv"]), 24), "skirt", .26))
    # ---------------------------------------------------------------- Ceinture de corde, trousseau, registre
    for z, dz in ((99.6, .8), (97.0, -.6)):
        TH = np.linspace(-PI, PI, 60)
        Q = enroule(tv, D, (0, -1, 70), (0, -1, 160), TH[None], ((z + dz * np.sin(TH) - 70) / 90)[None], 4.6, 34, 1.0)[0]
        o += [tag(q, "pelvis") for q in corde(Q, 1.35, "corde", None, 90, 2, 5)]
    p = A3(-3.5, fy(-3.5, 98) - 4.6, 98.0)
    o.append(tag(net(H.blob(tuple(p), (2.9, 2.1, 2.6), "corde", sub=2), 20), "pelvis"))
    for x1, z1, sd in ((-5.6, 58, 0), (-1.6, 66, 1)):
        P = [p, (x1 * .8, fy(x1, 88) - 3.6, 88), (x1, fy(x1, 75) - 3.4, 75), (x1 + .5, fy(x1, z1) - 3.2, z1)]
        o += [tag(q, "skirt", lambda P_: .36 * np.clip((98 - P_[:, 2]) / 60, 0, 1) ** 1.3) for q in corde(P, 1.05, "corde", None, 34, 2, 5)]
        for q in [H.blob(tuple(A3(*P[-1]) - (0, 0, .5)), (1.8, 1.6, 1.8), "corde", sub=1)] + [tube([A3(*P[-1]) - (0, 0, 1.5), A3(*P[-1]) + (e, 0, -6)], [.5, .15], 5, M["corde"]) for e in (-1.2, 0, 1.2)]:
            o.append(tag(net(q, 24), "skirt", .16))
    c = A3(15.0, fy(15, 95) - 1.5, 94.0)                                           # trousseau de clefs a gauche
    a = np.linspace(0, TAU, 17)
    o.append(tag(net(tube(c + np.stack([np.cos(a) * 3.0, 0 * a - .3, np.sin(a) * 3.0 - 3.0], 1), .42, 5, M["ferc"]), 26), "pelvis"))
    for i, an in enumerate((-.5, -.1, .35)):
        d_ = A3(math.sin(an), -.10, -math.cos(an))
        b_ = c + (0, -.6, -3) + d_ * 2.6
        o.append(tag(net(tube([b_, b_ + d_ * 8.5], .46, 5, M["ferc"]), 24), "skirt", .10))
        s_ = np.cross(d_, (0, 1, 0))
        for e_ in (6.2, 8.0):
            o.append(tag(poutre([b_ + d_ * e_, b_ + d_ * e_ + s_ * 2.0], [.35], [.55], "ferc", tuple(d_), 6, 6, 3, 20), "skirt", .10))
    c = A3(-16.0, fy(-15.5, 86) + .5, 86.0)                                        # registre des morts, enchaine a droite
    f_, h__ = unit(A3(-.62, -.78, 0)), A3(0, 0, 1)
    q = [poutre([c - h__ * 6.0, c + h__ * 6.0], [4.3], [1.5], "page", tuple(f_), 8, 12, 3, 20)]
    for s in (1, -1):
        q.append(poutre([c + f_ * 1.7 * s - h__ * 6.6, c + f_ * 1.7 * s + h__ * 6.6], [4.8], [.42], "etole" if s < 0 else "cuirm", tuple(f_), 8, 12, 3, 20))
    e_ = np.cross(f_, h__)
    for s, t_ in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        q.append(poutre([c + f_ * 2.0 + e_ * s * 4.3 + h__ * t_ * 5.4, c + f_ * 2.0 + e_ * s * 4.3 + h__ * t_ * 6.9], [.9], [.5], "bronzec", tuple(f_), 8, 8, 3, 20))
    q += cabochon(tuple(c + f_ * 2.3), 1.5, 1.9, "spectre", "bronzec", tuple(f_), .5, 10, .5)
    o += [tag(net(x, 20), "skirt", .08) for x in q]
    o += [tag(x, "pelvis") for x in maillons([c + h__ * 6.8, c + h__ * 10 + (1.5, 0, 0), c + h__ * 13 + (3, .5, 0)], .95)]
    # ---------------------------------------------------------------- Epaule gauche : une cloche brisee en guise d'epauliere
    S = k.a + A3(1.0, .4, 10.6)
    dS = unit(A3(.42, -.06, -1))
    for q in cloche(12.6, 15.5, "bronze", "bronzec", 20, False, True, 2):
        o.append(tag(oriente(q, S, dS, .3), "pad_l"))
    e1, e2 = unit(np.cross(dS, (0, 1, 0))), None
    e2 = np.cross(dS, e1)
    for i in range(9):                                                            # felure bleue sur la face visible
        pass
    A = np.array((-.10, .12, -.08, .16, -.02, .10))
    K = np.array((.30, .42, .53, .66, .78, .93))
    R_ = np.interp(K, [-b for _, b in PROF], [a_ for a_, _ in PROF]) * 12.6 + .22
    az = 1.0                                                                       # vers l'avant, un peu dehors
    base = [S + dS * (15.5 * kk) + (unit(A3(math.sin(az + a_), -math.cos(az + a_), 0) - dS * (A3(math.sin(az + a_), -math.cos(az + a_), 0) @ dS))) * rr for a_, kk, rr in zip(A, K, R_)]
    o.append(tag(net(tube(np.array(base), [.05, .40, .50, .42, .55, .75], 5, M["spectre"]), 0), "pad_l"))
    for j, l_ in ((1, 1), (3, -1)):
        o.append(tag(net(tube(np.array([base[j], base[j] + (base[j + 1] - base[j]) * .3 + e2 * l_ * 2.2 + dS * .4 - dS * (.4 if l_ > 0 else -.2)]), [.36, .04], 4, M["spectre"]), 0), "pad_l"))
    # ---------------------------------------------------------------- Le carillon : un joug de vieux chene porte sur le dos
    Y0 = 27.0
    J = spline([(-41, Y0 - 1.5, 171), (-31, Y0 - .5, 163.5), (-14, Y0, 159.5), (6, Y0 + .3, 160.5), (24, Y0, 166.5), (35, Y0 - 1.0, 175), (41, Y0 - 2.5, 184)], 40)
    jz = lambda x: A3(x, np.interp(x, J[:, 0], J[:, 1]), np.interp(x, J[:, 0], J[:, 2]))
    q = poutre(J, np.interp(np.linspace(0, 1, 40), [0, .15, .5, .85, 1], [1.9, 2.7, 3.3, 2.7, 1.7]), np.interp(np.linspace(0, 1, 40), [0, .15, .5, .85, 1], [2.1, 3.0, 3.8, 3.0, 1.9]), "bois", (0, 0, 1), 4, 10, 40, 20)
    o.append(tag(tailler(q, 4.0, .6, 14, 8), "chest"))
    for x in (-39.5, -29, -11.5, 12.0, 27, 39.0):                                  # frettes de fer
        i = int(np.argmin(np.abs(J[:, 0] - x)))
        d_ = unit(J[min(39, i + 1)] - J[max(0, i - 1)])
        e_ = .45 + np.interp(abs(x), [0, 12, 30, 41], [3.9, 3.7, 2.9, 2.0])
        o.append(tag(poutre([J[i] - d_ * 1.3, J[i] + d_ * 1.3], [e_ * .90], [e_ * 1.04], "ferr", (0, 0, 1), 4, 10, 3, 20), "chest"))
    for x, h_, sd in ((-34.5, 6.5, 1), (32.0, 8.5, 2), (36.5, 5.0, 3)):            # cierges bleus
        p = jz(x)
        o += [tag(q, "chest") for q in bougie(p + (0, 0, np.interp(abs(x), [0, 30, 41], [3.6, 2.7, 1.8])), 1.45, h_, sd)]
    for x, r_, h_, l_, inc in ((1.0, 14.2, 25.0, 3.4, .10), (-20.0, 8.6, 15.0, 3.0, -.10), (20.5, 9.4, 16.5, 4.4, .14), (-34.0, 5.8, 10.0, 5.0, -.16), (34.5, 6.4, 11.0, 7.0, .10)):      # cinq cloches
        p = jz(x)
        c = p + (0, .6 + (r_ - 6) * .22, -3.0 - l_)
        for q in cloche(r_, h_, "bronze", "bronzec", 22 if r_ > 12 else 16, True, True, 2 if r_ > 7 else 1, r_ > 12):
            o.append(tag(oriente(q, c, unit(A3(inc, .10, -1)), .4 + x), "chest"))
        for s in (1, -1):                                                         # etriers de fer
            o.append(tag(net(tube([c + (s * r_ * .20, 0, .4), c + (s * (r_ * .20 + .5), 0, l_ * .6), p + (s * 1.6, .2, 3.6), p + (0, .1, 4.4)], [.55, .5, .5, .45], 5, M["ferr"]), 22), "chest"))
        if r_ > 7:                                                                # vert-de-gris : coulees sous l'epaule
            d_ = unit(A3(inc, .10, -1))
            for i in range(4):
                a = i * TAU / 4 + r.uniform(-.6, .6)
                e_ = A3(math.cos(a), math.sin(a), 0)
                e_ = unit(e_ - d_ * (e_ @ d_))
                ks = np.array((.86, .80, .70, .70 - r.uniform(.05, .2)))
                rr = np.interp(ks, [-b for _, b in PROF], [a_ for a_, _ in PROF]) * r_ + .02
                o.append(tag(net(tube(np.array([c + d_ * h_ * kk + e_ * q_ for kk, q_ in zip(ks, rr)]), np.array((.05, .10, .06, .01)) * r_ * r.uniform(.5, .9), 6, M["patine"]), 20), "chest"))
    # Harnais : deux sangles de cuir passent sur les epaules
    for s in (1, -1):
        zt = 104.0 if s > 0 else 112.0
        P = [(s * 12.0, Y0 - 3.5, 157.0), (s * 13.2, 15, 156.0), (s * 14.2, 4.0, 154.2), (s * 14.4, -6.5, 150.6), (s * 14.6, -14.6, 143.5)]
        P += [(s * x, float(fy(s * x, z)) - 1.4, z) for x, z in ((14.8, 134), (14.4, 122), (13.4, zt))]
        o.append(tag(ruban(P, 1.9, "cuirm", None, (1, 0, 0), "chest", 0.0, .7, .4, 40, None, 0, 5, (0, 2, 130)), "chest"))
        p, n_ = A3(*P[5]), unit(A3(s * .3, -1, .1))
        o += [tag(q, "chest") for q in boucle4(p + n_ * .9, n_, (0, 0, 1), 4.2, 3.0, "bronzec", .40)]
    # Grosse chaine en travers du buste, de l'epaule gauche a la hanche droite, qui remonte dans le dos
    P = [(17.5, -8.0, 150.5), (12.0, float(fy(12, 142)) - 3.2, 142), (5.0, float(fy(6, 131)) - 3.4, 131), (-4.0, float(fy(-4, 119)) - 3.4, 119), (-12.0, float(fy(-12, 108)) - 3.2, 108.5), (-19.5, -3.0, 103.5), (-17.0, 11.0, 106), (-8, 19.0, 116)]
    o += [tag(q, "chest") for q in maillons(P, 2.05)]
    # Clochettes pendues a des chaines : flancs et dos
    for i, (x, y, z, l, r_) in enumerate(((-24, 25, 139, 18, 3.6), (-12, 29, 134, 27, 4.4), (12, 30, 133, 22, 4.0), (24, 26, 143, 32, 3.8), (0, 33, 130, 40, 3.4))):
        P = [(x, y, z), (x * 1.02, y + 1.0, z - l * .5), (x * 1.04, y + 1.5, z - l)]
        wv = lambda Q, z=z: .30 * np.clip((z - Q[:, 2]) / 50, 0, 1) ** 1.3
        o += [tag(q, "cape", wv) for q in maillons(P, 1.15)]
        o += [tag(oriente(q, (x * 1.04, y + 1.5, z - l - .6), (0, .05, -1), i), "cape", .30 * min(1, (l + 4) / 50) ** 1.3) for q in cloche(r_, r_ * 1.75, "bronzec" if i % 2 else "bronze", "bronzec", 11, True, True, 0)]
    for i, (a_, r_, dz) in enumerate(((1.9, 2.9, 0), (2.35, 3.5, 2), (2.8, 2.7, -1), (-2.7, 3.2, 1), (-2.2, 2.6, 0))):      # a la ceinture, derriere
        Q = enroule(tv, D, (0, -1, 70), (0, -1, 160), np.array([[a_]]), np.array([[(96 - 70) / 90]]), 6.0, 34, 0)[0, 0]
        o += [tag(oriente(q, Q + (0, 0, -2 - dz), (math.sin(a_) * .2, -math.cos(a_) * .2, -1), i), "skirt", .06) for q in cloche(r_, r_ * 1.75, "bronze" if i % 2 else "bronzec", "bronzec", 10, True, True, 0)]
    # ---------------------------------------------------------------- Jambes : chausses usees, bandes, vieilles bottines
    o.append(chair_(k, CUISSE + TIBIA, lambda p: p[:, 2] < 70, (.050, .040, .040), "auto", .4, "bure2", "chausses", .5))
    chausse(k, "cuirm", "sombre", 15)
    for q in bandage(k.vj, k.L, k.p, k.g, .20, .95, 6, 2.0, "lind", .8, 4):
        k.membre(q, "calf_l")
    k.membre(fourreau(k.p, k.g, (.12, .24), ([.12, .18, .24], [6.4, 6.9, 6.6]), "ferr", "ferc", 0, 0, 5, 24, .8, .5, (1, 1), nv=4), "calf_l", "l")
    c = k.p + (5.5, 3, 8.0)
    o += [tag(q, "calf_l") for q in maillons([c, c + (2.5, 2, -3), c + (4, 5, -6.6), c + (3, 11, -7.0)], 1.5)]
    o += [to_hand(q, -1) for q in marteau_glas()]
    log("corps")
    return o, T


if __name__ == "__main__":
    point_entree(globals(), 24, marteau_glas, matieres_ossian)
