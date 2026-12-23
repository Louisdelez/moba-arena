"""Ombeline, la Dame aux Miroirs : portraitiste de cour de Hautegarde, carre d'argent coupe de travers, robe-manteau a facettes, miroir a main grand comme une lance (voir CHAMPIONS_60.md, 41).

Lancer : pool.ps1 'h_ombeline:croquis41' | 'h_ombeline:champion41' | 'h_ombeline:arme41'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from lot40 import *
from h_calixte import bil

brancher(sys.modules[__name__])
_coque = bd._coque

SQUELETTE = "Quinn"
TEINT = (.655, .455, .400)
ARG, ARGC = A3(.180, .186, .225), A3(.720, .730, .800)
ROSE = (1.0, .45, .90)


def matieres_():
    matieres()
    acier_("argent_m", (.300, .315, .370), rough=.24, lo=.35, hi=1.95, edge=2.2, bump=.06, scale=.05)
    acier_("argent_f", (.150, .150, .190), rough=.34, lo=.50, hi=1.9)
    for n, c, r, e in (("glace", (.360, .440, .570), .06, .03), ("glace_f", (.065, .075, .145), .06, .02), ("glace_r", (.720, .250, .560), .07, .06), ("glace_c", (.860, .900, .950), .06, .08)):
        mk(n, c, r, .55, emis=e, lo=.45, hi=1.70, edge=1.5, scale=.045, ao=4, cavity=.5, genre=None)
    braise_("lueur_m", (.950, .130, .680))
    braise_("lueur_p", (1.0, .55, .90))
    for n, c in (("argent_m", (.66, .68, .74)), ("argent_f", (.27, .27, .33)), ("glace", (.62, .72, .84)), ("glace_f", (.20, .23, .33)), ("glace_r", (.90, .52, .78)), ("glace_c", (.93, .96, 1.0)), ("lueur_m", (1, .45, .90)), ("lueur_p", (1, .82, .97))):
        M[n].diffuse_color = (*c, 1)
    if "gant" not in M:
        mk("gant", (.085, .045, .080), .46, .0, lo=.5, hi=1.9, edge=1.7, scale=.07, ao=6, bump=.1, cavity=.9)
    if "rose" not in M:
        mk("rose", (.640, .270, .480), .52, .0, lo=.55, hi=1.5, edge=1.1, scale=.06, ao=6, bump=.05, cavity=.9)


# ------------------------------------------------------------------ Verre brise
def cellules(C, n, seed, jeu=.18, centre=None):
    """Casse un contour convexe du plan en n morceaux (Voronoi), plus petits autour de centre."""
    g = np.random.default_rng(seed)
    C = np.asarray(C, float)
    lo, hi = C.min(0), C.max(0)
    S = []
    ec, essais = min(.13, .42 / math.sqrt(n)) * np.linalg.norm(hi - lo), 0
    while len(S) < n and essais < 20000:
        essais += 1
        p = lo + (hi - lo) * g.uniform(.04, .96, 2)
        if centre is not None and g.random() < .55:
            p = np.asarray(centre) + g.normal(0, 1, 2) * (hi - lo) * .17
        s = 0
        for i in range(len(C)):
            a, b = C[i], C[(i + 1) % len(C)]
            s += 1 if (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) > 0 else -1
        if abs(s) == len(C) and all(np.linalg.norm(p - q) > ec * (1 if centre is None else .72) for q in S):
            S.append(p)
    out, n = [], len(S)
    for i in range(n):
        P = C.copy()
        for q in range(n):
            if q == i or len(P) < 3:
                continue
            d = S[q] - S[i]
            d = d / np.linalg.norm(d)
            a, Q = (S[i] + S[q]) / 2 - d * jeu, []
            for r in range(len(P)):
                p0, p1 = P[r], P[(r + 1) % len(P)]
                x, y = (p0 - a) @ d, (p1 - a) @ d
                if x <= 0:
                    Q.append(p0)
                if x * y < 0:
                    Q.append(p0 + (p1 - p0) * (x / (x - y)))
            P = np.array(Q)
        if len(P) >= 3:
            out.append(P)
    return out


def etoile(C, choc, rayons_=13, anneaux=(3.2, 8.5, 16.0), seed=1, jeu=.10):
    """Glace fendue par un coup : rayons irreguliers et anneaux decales, coupes par le contour convexe C."""
    g = np.random.default_rng(seed)
    C, o = np.asarray(C, float), np.asarray(choc, float)
    if (np.cross(C[1] - C[0], C[2] - C[1])) < 0:
        C = C[::-1]

    def coupe(P):
        for i in range(len(C)):
            a, d = C[i], C[(i + 1) % len(C)] - C[i]
            n, Q = np.array([d[1], -d[0]]) / np.linalg.norm(d), []
            for r in range(len(P)):
                p, q = P[r], P[(r + 1) % len(P)]
                x, y = (p - a) @ n, (q - a) @ n
                if x <= 0:
                    Q.append(p)
                if x * y < 0:
                    Q.append(p + (q - p) * (x / (x - y)))
            P = np.array(Q)
            if len(P) < 3:
                return P
        return P
    A = np.sort((np.arange(rayons_) + g.uniform(-.34, .34, rayons_)) * TAU / rayons_)
    out = []
    for i in range(rayons_):
        a0, a1 = A[i], A[(i + 1) % rayons_] + (TAU if i == rayons_ - 1 else 0)
        L = [0.0] + [r * g.uniform(.72, 1.35) for r in anneaux if g.random() < .80] + [90.0]
        for r0, r1 in zip(L, L[1:]):
            k0, k1 = g.uniform(.80, 1.2, 2)
            pt = lambda a, r: o + np.array([math.cos(a), math.sin(a)]) * r
            P = [pt(a0, r0), pt(a0, r1), pt(a1, r1 * (k1 if r1 < 90 else 1)), pt(a1, r0 * k0)] if r0 > 0 else [o, pt(a0, r1), pt(a1, r1 * k1)]
            P = np.array(P)
            if np.cross(P[1] - P[0], P[2] - P[1]) < 0:
                P = P[::-1]
            P = coupe(P)
            if len(P) < 3:
                continue
            c = P.mean(0)
            d = np.linalg.norm(P - c, axis=1, keepdims=True)
            if d.max() < .9:
                continue
            out.append(c + (P - c) * np.maximum(.3, 1 - jeu * 1.6 / np.maximum(d, .1)))
    return out


def ovale(a, b, n=28, pw=2.0, y=0.0, z=0.0):
    t = np.linspace(0, TAU, n, endpoint=False)
    c, s = np.cos(t), np.sin(t)
    return np.stack([y + a * np.sign(c) * np.abs(c) ** (2 / pw), z + b * np.sign(s) * np.abs(s) ** (2 / pw)], 1)


def morceau(P, f, mat, ep, biseau=.8, tours=3, dense=2.2):
    """Morceau de verre : contour P du plan, releve par f(points) -> xyz ; dessus biseaute, tranche, dos."""
    c = P.mean(0)
    L = []
    for i in range(len(P)):
        a, b = P[i], P[(i + 1) % len(P)]
        k = max(1, int(np.linalg.norm(b - a) / dense))
        L += [a + (b - a) * q / k for q in range(k)]
    P = np.array(L)
    m = len(P)
    r = np.linalg.norm(P - c, axis=1, keepdims=True)
    S = [P] + [c + (P - c) * np.maximum(.2, 1 - biseau / np.maximum(r, .1)) * q for q in np.linspace(1, 0, tours + 1)[:-1]]
    V0 = np.array([f(q) for q in S])                                               # (tours + 1, m, 3)
    o_ = f(c[None])[0]
    d = f.dehors
    V = [*(V0[0] - d * ep * .6), *V0[0], *(V0[1] + d * ep * .45)]
    for q in range(2, tours + 1):
        V += [*(V0[q] + d * ep * .45)]
    V.append(o_ + d * ep * .45)
    F = [tuple(range(m))[::-1]]
    for q in range(tours + 1):
        F += [(q * m + i, q * m + (i + 1) % m, (q + 1) * m + (i + 1) % m, (q + 1) * m + i) for i in range(m)]
    F += [((tours + 1) * m + i, (tours + 1) * m + (i + 1) % m, len(V) - 1) for i in range(m)]
    o = mesh("verre", np.array(V), F, M[mat])
    bpy_normales(o)
    return net(o, 14)


# ------------------------------------------------------------------ L'arme
def miroir_lance():
    """Miroir a main au long manche : glace fendue, cadre d'argent ouvert d'un cote ou les eclats s'envolent."""
    L = []
    zc, a, b = 74.0, 14.6, 23.0
    C = ovale(a, b, 30, 2.15, 0, zc)
    g = np.random.default_rng(8)
    choc = (-6.5, zc + 9.5)
    L.append(net(tube([(-.35, 0, zc), (.35, 0, zc)], [1, 1], 30, M["lueur_m"]), 20))
    V = getV(L[0])
    q = np.arctan2(V[:, 2] - zc, V[:, 1])
    rr = np.hypot(V[:, 1], V[:, 2] - zc) > .5
    V[:, 1], V[:, 2] = np.where(rr, np.cos(q) * a * .97, V[:, 1]), zc + np.where(rr, np.sin(q) * b * .97, V[:, 2] - zc)
    setV(L[0], V)
    for i, P in enumerate(etoile(C, choc, 13, (3.6, 9.5, 19.0), 5, .13)):
        c = P.mean(0)
        k = np.exp(-np.hypot(c[0] - choc[0], c[1] - choc[1]) / 9.0)
        m_ = ("glace", "glace_f", "glace", "glace_c", "glace", "glace_r")[int(g.integers(0, 6))]
        for s in (1, -1):
            def f(Q, s=s, c=c, t=g.normal(0, .035 + .09 * k, 2)):
                x = s * (.75 + (Q[:, 0] - c[0]) * t[0] + (Q[:, 1] - c[1]) * t[1])
                return np.stack([x, Q[:, 0], Q[:, 1]], 1)
            f.dehors = A3(s, 0, 0)
            L.append(morceau(P, f, m_ if s > 0 else ("glace_f" if m_ == "glace" and i % 3 == 0 else m_), .7, .42, 1, 8.0))
    # Cadre : deux moulures, une torsade ; il s'interrompt en haut a gauche
    t = np.linspace(math.radians(152), math.radians(152 - 322), 66)
    bo = lambda e, t=t: np.stack([0 * t, np.sign(np.cos(t)) * np.abs(np.cos(t)) ** (2 / 2.15) * (a + e), zc + np.sign(np.sin(t)) * np.abs(np.sin(t)) ** (2 / 2.15) * (b + e)], 1)
    ta = np.interp(np.linspace(0, 1, 66), [0, .05, .95, 1], [.15, 1, 1, .15])
    P = bo(1.2)
    L.append(poutre(P, 1.75 * ta, 1.55 * ta, "argent_m", (1, 0, 0), 4, 9, 66, 24))
    L.append(net(tube(bo(2.9), .62 * ta, 6, M["argent_f"]), 24))
    for s in (1, -1):
        X = bo(.35)
        X[:, 0] = s * 1.55
        L.append(net(tube(X, .42 * ta, 5, M["argent_m"]), 24))
    n_ = lambda q: unit(A3(0, math.cos(q) / a, math.sin(q) / b))
    p_ = lambda q, e: A3(0, np.sign(math.cos(q)) * abs(math.cos(q)) ** (2 / 2.15) * (a + e), zc + np.sign(math.sin(q)) * abs(math.sin(q)) ** (2 / 2.15) * (b + e))
    # Feuilles d'argent : grandes du cote plein, rares de l'autre
    for q, l, w in ((95, 13, 3.0), (72, 10, 2.6), (50, 12.5, 3.0), (30, 9, 2.4), (12, 11, 2.7), (-8, 8, 2.2), (-26, 10, 2.5), (-154, 9.5, 2.5), (-172, 7.0, 2.0), (172, 9.0, 2.3)):
        q_ = math.radians(q)
        d, tg = n_(q_), A3(0, -math.sin(q_), math.cos(q_))
        s = 1 if abs(q) < 90 else -1
        L.append(petale(p_(q_, 1.6), unit(d * .55 + tg * s * .85), A3(1, 0, 0), l, w * 1.15, "argent_m", None, .10, .60, .45, 9, 6, .2))
        L.append(net(H.blob(tuple(p_(q_, 3.0)), (1.25, 1.25, 1.25), "argent_f", sub=2), 22))
    # Volutes du sommet et du pied
    for y0, z0, r, s, tr_ in ((4.0, zc + b + 3.0, 4.6, 1, 1.35), (-4.5, zc - b - 1.5, 4.0, -1, 1.2), (4.5, zc - b - 1.5, 4.0, 1, 1.2)):
        u = np.linspace(0, 1, 30)
        an = (PI * .5 if z0 > zc else -PI * .5) + s * (1 if z0 > zc else -1) * -u * tr_ * TAU
        R = r * (1 - .80 * u)
        P = np.stack([0 * u, y0 + s * r * .9 + np.cos(an) * R, z0 + np.sin(an) * R], 1)
        L.append(poutre(P, 1.0 - .55 * u, .9 - .5 * u, "argent_m", (1, 0, 0), 4, 8, 30, 24))
        L.append(net(H.blob(tuple(P[-1]), (.95, .95, .95), "lueur_m", sub=2), 22))
    # Eclats envoles du cote casse
    for i, (y, z, r, x) in enumerate(((-13.5, zc + 21, 3.6, .6), (-18.0, zc + 15.5, 2.6, -1.4), (-10.0, zc + 28.5, 2.7, 1.6), (-19.5, zc + 24.0, 3.1, -.4), (-15.2, zc + 31.5, 1.9, .9), (-24.0, zc + 18.5, 1.7, 1.2), (-22.5, zc + 31.0, 1.5, -1.0))):
        an = np.sort(g.uniform(0, TAU, 5)) * .5 + np.arange(5) * TAU / 5 * .5
        P = np.stack([y + np.cos(an * 2 % TAU) * r * g.uniform(.6, 1.1, 5), z + np.sin(an * 2 % TAU) * r * 1.5 * g.uniform(.7, 1.1, 5)], 1)
        c = P.mean(0)
        P = P[np.argsort(np.arctan2(P[:, 1] - c[1], P[:, 0] - c[0]))]
        t_ = g.normal(0, .35, 2)
        f = lambda Q, x=x, c=c, t_=t_: np.stack([x + (Q[:, 0] - c[0]) * t_[0] + (Q[:, 1] - c[1]) * t_[1], Q[:, 0], Q[:, 1]], 1)
        f.dehors = A3(1, 0, 0)
        L.append(morceau(P, f, ("glace_c", "glace_r", "glace", "glace", "glace_r", "lueur_m", "glace_c")[i], .8, .8, 1, 9.0))
    # Col du manche : une bague, une pierre, un petit masque
    L.append(net(lathe([(1.7, 28), (3.0, 29.5), (3.3, 31.5), (2.2, 33.5), (2.3, 36), (4.4, 42), (5.0, 45.5), (3.6, 48.6), (2.0, 49.6)], 12, M["argent_m"], "col"), 18))
    for i in range(6):
        q = i * TAU / 6
        d = A3(math.cos(q), math.sin(q), 0)
        L.append(petale(d * 2.0 + (0, 0, 35), unit(d * .5 + A3(0, 0, 1)), d, 9.5, 1.9, "argent_f" if i % 2 else "argent_m", None, .30, .45, .3, 7, 5, .2))
    for s in (1, -1):
        L += [net(q, 18) for q in cabochon((s * 4.3, 0, 45.2), 2.5, 2.9, "lueur_m", "argent_m", (s, 0, .1), 1.2, 12, .6)]
    # Manche torse, poignee, talon en aiguille
    L.append(net(lathe([(1.2, -72), (1.5, -60), (1.75, -30), (1.55, -13), (1.55, 13), (1.8, 29)], 8, M["argent_f"], "manche"), 14))
    for z0, z1, tr_ in ((-68, -15, 3.2), (15, 29, .8)):
        z = np.linspace(z0, z1, 46 if z1 < 0 else 14)
        for s in (0, PI):
            q = s + (z - z0) / (z1 - z0) * tr_ * TAU
            r = np.interp(z, [-72, -60, -30, -13, 13, 29], [1.3, 1.6, 1.85, 1.65, 1.65, 1.9])
            L.append(net(tube(np.stack([np.cos(q) * r, np.sin(q) * r, z], 1), .46, 5, M["argent_m"]), 20))
    poignee(L, -12, 12, 1.75, "gant", "argent_m", 1.7, 1.0)
    bagues(L, [(-14, 1.8, 2.9), (14, 1.8, 2.9), (-44, 1.6, 2.8), (-69, 1.8, 2.5)], "argent_m")
    for z in (-41.8, -46.2):
        L.append(anneau_((0, 0, z), (1, 0, 0), (0, 1, 0), 2.25, .5, "lueur_m", 17, 5))
    L.append(net(pointe([(0, 0, -70), (0, 0, -75), (0, 0, -92)], 2.3, .05, "argent_m", 9, 6, None, [.8, 1, .02]), 10))
    # Ruban de soie noue au col
    ruban_(L, (0, 2.2, 30.5), 34, 2.6, "rose", None, 3, (.15, .55, -.8))
    ruban_(L, (0, 2.0, 30.0), 22, 2.1, "rose", None, 6, (-.2, .8, -.55))
    return L


arme_seule = miroir_lance


def vues_arme(c, h):
    return [("a", 0, 2, 560, (560, 1100), (0, 0, 12)), ("b", -48, 12, 560, (560, 1100), (0, 0, 12)), ("c", 0, 2, 215, (760, 1000), (0, 0, 76))]


# ------------------------------------------------------------------ La tete
def carre(v):
    """Carre d'argent coupe a la regle, mais de travers : long a gauche, court a droite, raie a droite."""
    cap, C = v.nu - .9, E0 + CR
    r = np.random.default_rng(41)
    T = [tag(tailler(crane_cheveux(v, ARG * .85, 7.6, 1.6, -7.6, .8, -2.2, 5.0, gonfle=.75, faces=4200), 2.4, .8), "head")]
    raie = -.30
    fin = lambda a: np.interp(a, [-180, -120, -80, -62, 40, 62, 90, 130, 180], [-9.5, -6.4, -4.6, -4.2, -17.5, -16.6, -14.6, -12.0, -9.5])
    for couche, (l0, w, k_) in enumerate(((.9, 2.2, .72), (1.5, 1.75, 1.0), (2.0, 1.15, 1.25))):
        N = (30, 34, 21)[couche]
        for i in range(N):
            a = np.interp((i + .35 * couche) / (N - 1), [0, .30, .55, 1], [-66, -140, -220, -316]) + r.uniform(-2.5, 2.5)
            a_ = (a + 180) % 360 - 180                                             # 0 = devant, + = gauche ; on fait le tour par la droite puis le dos
            q = math.radians(a_)
            s, c = math.sin(q), -math.cos(q)
            cote = 1 if a_ > 0 else -1
            y0 = np.interp(abs(a_), [40, 90, 180], [-.62, -.10, .55])
            D = [(raie + .06 * cote, y0, .98), (raie + (s - raie) * .55, y0 * .4 + c * .55, .86), (s * .95, c * .95, .42), (s * 1.02, c * 1.02, .02)]
            Q = sur_crane(v, cap, D, .3 + .25 * couche, l0 + .35, n=7)
            p = Q[-1]
            zf = E0[2] + float(fin(a_)) + r.uniform(-.7, .5) - (0, .3, -.9)[couche]
            o_ = A3(s, c, 0)
            h = p[2] - zf
            if h > 1.5:
                P = np.concatenate([Q, [p + o_ * (.75 + .25 * couche) - (0, 0, h * .33), p + o_ * ((1.05 if cote > 0 else .55) + .2 * couche) + A3(-s, c, 0) * r.uniform(-.5, .5) - (0, 0, h * .70), p + o_ * ((.10 if cote > 0 else -.55) - .25 * couche) + A3(-s, c, 0) * r.uniform(-.7, .7) - (0, 0, h)]])
            else:
                P = Q
            cc = ARG * r.uniform(.75, 1.25) * k_
            T.append(tag(meche4(P, w * r.uniform(.9, 1.12), cc, cc + (ARGC - cc) * r.uniform(.55, 1.0), 11, (.25, .90, 1.05, 1.05, .92, .42), dehors=tuple(o_ + A3(0, 0, .35)), ep=.50, vrille=r.uniform(-.30, .30)), "hair" if a_ > 0 or abs(a_) > 120 else "head"))
    # Grande meche de devant : de la raie jusque sur la joue gauche
    for i, (x0, dx, lg, w) in enumerate(((-2.0, 0, -17.8, 2.3), (-1.4, -.8, -16.4, 1.9), (-2.2, .9, -15.0, 1.7))):
        P = [e0(x0, -4.6 + .8 * i, 9.6 - .2 * i), e0(1.6 + dx * .5, -7.6 + .5 * i, 8.4), e0(5.0 + dx * .4, -7.6 + .6 * i, 5.4), e0(7.4 + dx * .3, -5.8 + .7 * i, .6), e0(7.9 + dx * .3, -5.6 + .7 * i, -5.5), e0(7.4 + dx * .3, -6.2 + .7 * i, -11.5), e0(6.4 + dx * .3, -6.6 + .7 * i, lg)]
        cc = ARG * (.95 + .2 * i)
        T.append(tag(meche4(P, w, cc, ARGC, 15, (.30, 1.0, 1.1, 1.05, .9, .40), dehors=(.55, -.8, .25), ep=.52), "hair"))
    for i in range(4):                                                             # a droite : plaque derriere l'oreille
        K = [(-.36, -.82 + .10 * i, .72 + .05 * i), (-.74, -.62 + .16 * i, .56 - .02 * i), (-1.0, -.12 + .12 * i, .26 - .06 * i), (-.96, .40 + .06 * i, -.08 - .10 * i)]
        T += peignees(v, cap, [K], ARG * 1.1, ARGC, 2.0, 50 + i, l0=.7, l1=1.9, larg=(.3, 1, 1.05, .9, .25), ep=.45)
    # Barrette : une rangee d'eclats au-dessus de l'oreille droite
    g = np.random.default_rng(3)
    for i in range(5):
        p = sur_crane(v, cap, [(-.82 - .04 * i, -.60 + .20 * i, .50 - .055 * i)] * 2, 2.5, 2.5, n=2)[0]
        n = unit(p - C)
        d = unit(np.cross(n, (0, .35, 1)))
        T.append(tag(net(pointe([p - d * 1.0, p + n * .35 + d * .2, p + d * (2.7 - .25 * i)], 1.0, .05, ("glace", "glace_r", "glace_c", "glace", "lueur_m")[i], 4, 4, (tuple(n), .40), [.2, 1, .03]), 8), "head"))
    for s, l in ((1, 3), (-1, 5)):                                                 # pendants d'oreille : losanges de glace
        q = e0(s * 8.1, 1.4, -3.6)
        T += tags(chaine_([q, q + (s * .1, 0, -1.4 * l * .5), q + (0, 0, -1.4 * l)], .30, "argent_m", .7, 4, 6), "head")
        e = q + (0, 0, -1.4 * l - .3)
        T.append(tag(net(pointe([e, e - (0, 0, 1.5), e - (0, 0, 4.2)], 1.05, .05, "glace_r" if s < 0 else "glace", 5, 4, ((1, 0, 0), .45), [.1, 1, .03]), 8), "head"))
    return T


def tete(k):
    sk = A3(*TEINT)
    v, T = tete4(k, TEINT, dict(menton=(0, -.40, -.45), menton2=(-.55, -.15, -.35), angle=(-.50, .20, .15), joue=(-.22, .25, .05), pommette=(.38, -.25, .40), tempe=(-.35, .25, 0), nez=(-.05, -.35, -.05), base_nez=(-.08, -.05, 0), aile=(-.30, .15, .08), racine=(-.05, -.60, .10), bouche=(-.12, .05, -.10), levre=(0, -.38, 0), arcade=(.05, -.05, .35), coin_ext=(.15, .05, .28), coin_int=(0, 0, -.08), front=(0, .10, .75)), 13500, 1.02,
                 iris=(.380, .480, .560), sourcil=(.170, .150, .165), levres=(.420, .110, .190), cils=True, fronce=.10, epais=.80, fard=(.300, .120, .230), trait_=1.1, regard=(-.06, -.02),
                 sourcils=[(1.35, 1.75), (2.7, 2.72), (4.3, 3.62), (5.6, 3.35), (6.5, 2.45)],
                 marques=[([(-2.45, -7.35), (-2.47, -7.35)], [.15, .15], (.070, .030, .035), 1.0, False), ([(1.75, -2.8), (2.60, -4.3), (3.1, -6.0)], [.02, .085, .02], tuple(sk * (.52, .40, .42)), .5, True), ([(2.1, -1.15), (3.2, -1.62), (4.7, -1.15)], [.02, .07, .02], tuple(sk * (.60, .46, .52)), .45, True),
                          ([(4.7, -3.0), (5.3, -4.6), (5.1, -6.2)], [.02, .14, .02], tuple(sk * (.62, .48, .50)), .4, True), ([(5.1, .30), (5.9, .85)], [.05, .01], tuple(sk * .5), .45, True),
                          ([(-6.4, 2.4), (-5.6, .9), (-5.9, -.6), (-4.9, -2.2), (-5.1, -3.6)], [.03, .09, .06, .08, .02], (.86, .86, .92), .95, False), ([(-5.6, .9), (-4.8, .5)], [.06, .01], (.86, .86, .92), .9, False), ([(-4.9, -2.2), (-4.1, -2.6)], [.06, .01], (.86, .86, .92), .9, False)])
    T += carre(v)
    log("tete")
    return v, T


# ------------------------------------------------------------------ Le visage de verre
def masque(v, o):
    """Moulage de visage en miroir brise, porte sur l'epaule droite dans un cadre d'argent."""
    X0 = ovale(6.7, 9.0, 26, 2.3, 0, -1.9)
    ax = unit(A3(-.62, -.70, .36))                                                 # ou regarde le masque
    u = unit(np.cross((0, 0, 1), ax)) * 1.0
    w = np.cross(ax, u)
    if (u @ A3(1, 0, 0)) < 0:
        u, w = -u, np.cross(ax, -u)
    w = w if w[2] > 0 else -w
    S, K = A3(-21.8, -2.0, 153.5), 1.24

    def lever(Q):
        P = np.stack([E0[0] + Q[:, 0], np.full(len(Q), E0[1] - 14.0), E0[2] + Q[:, 1]], 1)
        return v.onto(v.D, P, (0, -1, 0), 0.0) - E0
    monde_ = lambda R: S + K * (u * R[:, :1] + w * (R[:, 2:3] + 1.6) - ax * (R[:, 1:2] + 6.0))
    g = np.random.default_rng(14)
    ou = (2.6, 1.5)
    n = 0
    for i, P in enumerate(cellules(X0, 13, 23, .10, ou)):
        c = P.mean(0)
        k = math.exp(-math.hypot(c[0] - ou[0], c[1] - ou[1]) / 4.0)
        dp = ax * (.15 + 1.6 * k * g.uniform(.2, 1)) + (u * (c[0] - ou[0]) + w * (c[1] - ou[1])) * .10 * k
        f = lambda Q, dp=dp: monde_(np.maximum(lever(Q), (-99, -10.2, -99))) + dp
        f.dehors = ax
        m_ = ("glace_c", "glace", "glace_c", "glace", "glace_c", "glace_r")[i % 6]
        o.append(tag(morceau(P, f, m_, .5, .30, 6, .85), "pad_r"))
        n += 1
    q = np.linspace(0, TAU, 26, endpoint=False)                                     # derriere les fentes : la lueur
    Q = np.stack([np.cos(q) * 6.2, -1.9 + np.sin(q) * 8.4], 1)
    fo = np.concatenate([monde_(np.maximum(lever(Q), (-99, -5.0, -99)) + (0, 1.4, 0)), monde_(np.array([[0, -6.0, 3.0], [0, -6.0, -7.0]]))])
    d = mesh("fond", fo, [(i, (i + 1) % 26, 26 if fo[i][2] > fo[27][2] + 6 else 27) for i in range(26)], M["lueur_m"])
    bpy_normales(d)
    o.append(tag(net(d, 0), "pad_r"))
    for x in (2.95, -2.95):                                                        # un oeil allume, une larme de verre
        e = lever(np.array([[x, .05]]))
        if x < 0:
            o.append(tag(net(H.blob(tuple(monde_(e)[0] + ax * .30), (1.25, 1.25, .85), "lueur_m", sub=2), 0), "pad_r"))
        for i, h in enumerate((-2.2, -4.0) if x > 0 else ()):
            p = monde_(lever(np.array([[x + .1, h]])))[0] + ax * .6
            o.append(tag(net(pointe([p + w * .9, p + ax * .25, p - w * .9], .55, .1, "lueur_p", 5, 5, None, [.1, 1, .7]), 12), "pad_r"))
    t = np.linspace(0, TAU, 40, endpoint=False)                                    # cadre, epais en bas, casse en haut
    R = np.stack([np.cos(t) * 7.6, 0 * t, -1.9 + np.sin(t) * 10.0], 1)
    y = lever(np.stack([np.cos(t) * 6.5, -1.9 + np.sin(t) * 8.7], 1))[:, 1]
    R[:, 1] = np.clip(flou(y, 2.0, 0, True), -9, 1) + 1.2
    B = monde_(R)
    B = np.roll(B, -12, 0)[:37]
    ta = np.interp(np.linspace(0, 1, 37), [0, .08, .5, .92, 1], [.2, .9, 1.25, .9, .2])
    o.append(tag(poutre(B, 1.0 * ta, .95 * ta, "argent_m", tuple(ax), 4, 8, 37, 24), "pad_r"))
    o.append(tag(net(tube(B - ax * 1.1 + (B - S - 0) * .07, .55 * ta, 6, M["argent_f"]), 24), "pad_r"))
    ce = monde_(np.array([[0, 0, -1.9]]))[0]
    for i, l, w_ in ((3, 6.0, 1.8), (8, 8.0, 2.2), (13, 6.5, 1.9), (18, 9.0, 2.4), (23, 6.5, 1.9), (28, 8.0, 2.2), (33, 5.5, 1.7)):       # feuilles du cadre
        p = B[i]
        d = unit((p - ce) - ax * ((p - ce) @ ax))
        o.append(tag(petale(p, unit(d - ax * .55), ax, l, w_, "argent_m" if i % 2 else "argent_f", None, .5, .45, .3, 8, 5, .2), "pad_r"))
    return S, ax, u, w


# ------------------------------------------------------------------ Facettes
def facettes(G, n, dens, rr, mats_, seed, axe=(0, -1), h=.55, off=.75, essais=9000):
    """Petites glaces taillees cousues sur une etoffe ; dens(u, w) entre 0 et 1. Rend une piece par matiere."""
    g = np.random.default_rng(seed)
    P_, par = [], {}
    for _ in range(essais):
        if len(P_) >= n:
            break
        u, w = g.uniform(.01, .99, 2)
        if g.random() > dens(u, w):
            continue
        r = g.uniform(*rr) * (.65 + .5 * dens(u, w))
        p = bil(G, u, w)
        if any(np.linalg.norm(p - q) < .95 * (r + s) for q, s in P_):
            continue
        P_.append((p, r))
        a = bil(G, min(u + .012, 1), w) - bil(G, max(u - .012, 0), w)
        b = bil(G, u, min(w + .02, 1)) - bil(G, u, max(w - .02, 0))
        N = unit(np.cross(a, b))
        d = A3(p[0] - axe[0], p[1] - axe[1], 0)
        N = N if N @ d > 0 else -N
        t1 = unit(b - N * (b @ N))
        t2 = np.cross(N, t1)
        k = int(g.integers(4, 7))
        an = (np.arange(k) + g.uniform(-.25, .25, k)) * TAU / k + g.uniform(0, TAU)
        R = r * g.uniform(.78, 1.10, k)
        E = np.cos(an)[:, None] * t1 * R[:, None] * 1.15 + np.sin(an)[:, None] * t2 * R[:, None]
        ti = g.normal(0, .10, 2)
        haut = p + N * off + E * .70 + N * (h + E @ t1 * ti[0] + E @ t2 * ti[1])[:, None]
        par.setdefault(mats_(g, u, w), []).append((p + N * (off - .55) + E, haut))
    out = []
    for m_, L in par.items():
        V, F = [], []
        for A, B_ in L:
            q, k = len(V), len(A)
            V += [*A, *B_]
            F += [tuple(q + k + i for i in range(k))] + [(q + i, q + (i + 1) % k, q + k + (i + 1) % k, q + k + i) for i in range(k)]
        o = mesh("facettes", np.array(V), F, M[m_])
        bpy_normales(o)
        if (getN(o) * (getV(o) - A3(*axe, 90)) * (1, 1, 0)).sum() < 0:
            o.data.flip_normals()
        out.append(net(o, 12))
    return out


def mosaique(G, u1, w1, n, dens, mats_, seed, axe=(0, -1), off=.55, h=.40):
    """Glace brisee recollee sur l etoffe : pave serre ou dens est fort, trous ailleurs."""
    g = np.random.default_rng(seed)
    L0, H0 = 92.0 * u1, 134.0 * w1
    par = {}
    for P in cellules([(0, 0), (L0, 0), (L0, H0), (0, H0)], n, seed, .16):
        c = P.mean(0)
        if g.random() > dens(c[0] / L0 * u1, c[1] / H0 * w1):
            continue
        X = lambda q: bil(G, np.clip(q[..., 0] / L0 * u1, .004, 1), np.clip(q[..., 1] / H0 * w1, .004, 1))
        A = X(P)
        N = unit(np.cross(X(c + (1.5, 0)) - X(c - (1.5, 0)), X(c + (0, 1.5)) - X(c - (0, 1.5))))
        N = N if N @ A3(X(c)[0] - axe[0], X(c)[1] - axe[1], 0) > 0 else -N
        r = np.linalg.norm(P - c, axis=1, keepdims=True)
        B_ = X(c + (P - c) * np.maximum(.3, 1 - .50 / np.maximum(r, .1)))
        m0, t = B_.mean(0), g.normal(0, .07, 3)
        B_ = B_ - N * ((B_ - m0) @ N)[:, None] * .6                                 # presque plate : elle brille d un bloc
        par.setdefault(mats_(g), []).append((A + N * (off - .5), B_ + N * (off + h + (B_ - m0) @ t)[:, None]))
    out = []
    for m_, L in par.items():
        V, F = [], []
        for A, B_ in L:
            q, k = len(V), len(A)
            V += [*A, *B_]
            F += [tuple(q + k + i for i in range(k))] + [(q + i, q + (i + 1) % k, q + k + (i + 1) % k, q + k + i) for i in range(k)]
        o = mesh("mosaique", np.array(V), F, M[m_])
        bpy_normales(o)
        if (getN(o) * (getV(o) - A3(*axe, 90)) * (1, 1, 0)).sum() < 0:
            o.data.flip_normals()
        out.append(net(o, 12))
    return out


GL = lambda g, u=0, w=0: ("glace", "glace_c", "glace", "glace_f", "glace_r", "glace", "glace_f")[int(g.integers(0, 7))]


# ------------------------------------------------------------------ Le champion
def champion41():
    reset()
    rig("Quinn")
    rayures("fines", ((.5, .09),))
    mats3(perle=S_((.222, .222, .300), lo=.50, hi=1.6), perle_s=S_((.250, .248, .330), lo=.50, hi=1.6), perle_f=S_((.120, .105, .150)), rose=S_((.590, .150, .410), lo=.50, hi=1.5), pantal=S_((.115, .095, .130)), dentelle=S_((.640, .600, .630)), gant=CUIR_((.085, .045, .080)), botte=CUIR_((.095, .055, .088)), eclat=GLOW_((1, 1, 1)))
    matieres_()
    taches()
    brode("perle", "feuilles", 10.5, (.420, .410, .480), None, .25, .75)
    brode("perle", "taches", 60.0, (.66, .60, .70), None, .0, .4, ton=True)
    brode("perle", "asanoha", 7.0, (.560, .200, .420), (1.2, 11.0), .3, .9, .5)
    brode("perle_s", "feuilles", 10.5, (.440, .430, .500), None, .25, .75)
    brode("rose", "feuilles", 9.0, (.800, .360, .620), None, .0, .75)
    brode("pantal", "fines", 2.2, (.200, .165, .215), None, .0, .8)
    brode("perle_f", "asanoha", 4.6, (.230, .200, .280), None, .0, .8)
    M["crin"].diffuse_color = (.62, .63, .68, 1)
    bd.PLANS.clear()
    bd.PLANS.update(perle=4.5, perle_f=6.0)
    o = []
    k = Chair(o, "femme", {"chest": .94, "clav": .96, "spine": .86, "pelvis": .96, "neck": .98, "upper": .90, "fore": .92, "mi": .92, "thigh": .93, "shin": .93})
    carrure(k, 3.0, 1.06)
    v, T = tete(k)
    tv, D = k.vt, k.T
    corsage(k, D, lambda a: 147.0 + 0 * a, lambda a: 94.0 + 0 * a, "perle_f", None, .7, .5, 0, .2, None, .4, lisse=1.0)
    # Robe-manteau : croisee a droite, fermee en biais, ouverte sur la jambe gauche
    zh, zb, ta = 149.5, 13.0, 101.0
    tr = lambda z: np.interp(z, [13, 50, 84, 101, 122, 140, 150], [-.05, .10, .26, .34, .62, .55, .30])
    tl = lambda z: np.interp(z, [13, 50, 84, 101, 122, 140, 150], [1.30, 1.05, .62, .30, .50, .42, .15])
    q, G = manteau(D, tv, zh, zb, tr, tl, "perle", "argent_m", "rose", 1.7, (9, 23), 9, 3.4, lambda u: 5.0 * np.abs(np.cos(PI * u)) ** 2 + 1.2 * np.sin(u * 31), seed=12, bord=.9, taille=ta)
    o.append(q)
    n_, m_ = G.shape[:2]
    o += coutures(G, (22, 74), 4, n_ - 1, "argent_m", .32, ta, zb) + coutures(G, (48,), 18, n_ - 1, "argent_m", .28, ta, zb)
    # Les glaces : serrees sur l'epaule et le flanc droits, puis en pluie jusqu'a l'ourlet
    serre = lambda u, w: float(np.clip(1.5 - ((u - .13) / .15) ** 2 - ((w - .10) / .27) ** 2, 0, 1))
    for q in mosaique(G, .34, .52, 105, serre, GL, 4):
        o.append(suit(q, ta, zb))
    dens = lambda u, w: float(np.clip(.55 * math.exp(-((u - (.13 + .40 * w)) / (.09 + .08 * w)) ** 2) * (1.05 - .5 * w) + .02, 0, 1)) * (serre(u, w) < .05 or u > .35 or w > .53)
    for q in facettes(G, 110, dens, (1.3, 2.7), GL, 7, h=.45):
        o.append(suit(q, ta, zb))
    ourle_ = lambda u, w: float(np.clip(1.2 * (w > .80) * (.55 + .45 * math.sin(u * 40)) + .5 * (w > .62) * (u < .5), 0, 1))
    for q in facettes(G, 90, ourle_, (1.7, 3.2), GL, 21, h=.5):                      # l ourlet : grands eclats, comme du givre
        o.append(suit(q, ta, zb))
    r = np.random.default_rng(2)
    for i in range(1, 15, 2):                                                       # boutons de fermeture, en biais
        p, n = dessus(G, i, 2, .9)
        o += bouton(p, n, .85, "glace_r" if i % 4 == 1 else "glace_c", "chest" if p[2] > 122 else "belly", "argent_m")
    # Revers de soie sur la poitrine gauche : le bord rabattu
    Q_ = G[2:15, -12:]
    d = unit((Q_ - (0, -1, 0)) * (1, 1, 0))
    k_ = np.sin(np.linspace(.10, 1, 13) * PI)[:, None, None]
    pli_ = np.linspace(1, 0, 12)[None, :, None]
    o.append(tag(coque(Q_ + d * (1.0 + 1.3 * np.sin(pli_ * PI * .6)) + (G[2:15, -12:-11] - Q_) * (pli_ * 0) - (Q_ - G[2:15, -1:]) * (1 - k_) * .75, "rose", "argent_m", (0, -1, 130), .5, .6, .2, .14, -.4, 9, 13, False, (0, 1, 1, 1), angle=26), "chest"))
    col_glace(o)
    # Col haut croise, jabot, broche
    o.append(tag(col_montant(146.0, 158.8, 9.6, 7.7, "perle_f", "argent_m", 1.0, .16, h=lambda u: 1.7 * np.sin(PI * u) - 1.0 * np.cos(TAU * u), doublure="rose", bord=.5, ep=.5), "neck"))
    for z, m__ in ((156.0, "argent_m"),):
        o.append(tag(coque(np.stack([[(math.sin(a) * (10.2 - .20 * (z + h - 146)) * 1.02, 1.0 - math.cos(a) * (10.2 - .20 * (z + h - 146)) * 1.03, z + h + .9 * math.cos(a) * -1) for a in np.linspace(0, TAU, 32, endpoint=False)] for h in (.5, 0, -.5)]), m__, None, (0, 1, z), .35, .3, .1, .1, -.2, 32, 3, True, (0, 0, 0, 0), angle=30), "neck"))
    for i, (w_, l) in enumerate(((3.4, 8.5), (4.6, 13.5), (3.2, 18.0))):             # jabot de dentelle, trois volants
        P = [(1.4, -9.6, 151.0 - 1.6 * i), (1.8, -12.6 - .2 * i, 148.0 - 2.4 * i), (2.4, -15.2, 148.0 - l * .6), (2.8, -16.0, 148.8 - l)]
        q, _ = drape(P, [1.3, w_ * .7, w_, w_ * 1.08], (0, 4, 138), "dentelle", "argent_m" if i == 2 else None, None, 5, .85, 1.3 * i, .3, .4, 12, 19, "chest", (0, 1, 0, 0), 30, bombe=.05, ourlet=lambda u: .7 * np.sin(u * 19))
        o.append(q)
    p = A3(1.3, -11.9, 150.2)
    o += tags([net(q, 16) for q in cabochon(tuple(p), 2.1, 2.5, "glace_c", "argent_m", (0, -1, .25), 1.0, 9, .6)] + [net(q, 0) for q in cabochon(tuple(p + (0, -.95, .2)), .8, 1.0, "lueur_m", None, (0, -1, .25), .5, 8, .2)], "neck")
    epaules_(o, k, v)
    bras_(o, k)
    dos_(o, tv, D, G, ta, zb)
    taille_(o, tv, D)
    jambes_(o, k)
    allege(o, ("botte", "gant", "sombre"), .55)
    allege(o, ("dentelle", "rose", "pantal"), .62)
    allege(o, ("argent_m", "argent_f"), .6)
    o += pour_arme(miroir_lance())
    log("corps")
    return o, T


def col_glace(o):
    """Empiecement de soie et collerette d eclats de miroir pointus, plus longs a droite."""
    pente = lambda s: 3.4 * np.clip(1 - np.asarray(s, float) / 9.5, 0, 1) ** 1.3
    G = grille(lambda u, w: pelerine(u, .4 + 7.2 * w, .35, pente(.4 + 7.2 * w) + .45 * pli(TAU * u * 17) * w), 9, 103)[:, :-1]
    o.append(tag(coque(G, "perle_s", "argent_m", (0, 0, 130), .5, .5, .25, .18, -.3, 60, 7, True, (0, 1, 0, 0), angle=36), "chest"))
    g = np.random.default_rng(17)
    n, par = 34, {}
    for i in range(2 * n):                                                         # deux rangs : les longs dessous, les courts dessus
        haut_, i = i >= n, i % n
        u = (i + .5 + .5 * haut_) / n
        a = (u + .5) % 1 - .5                                                      # 0 = devant, + = gauche
        l = float(np.interp(a, [-.5, -.30, -.18, -.05, .10, .5], [4.5, 6.5, 9.4, 6.6, 3.6, 4.5])) * g.uniform(.82, 1.15) * (.50 if haut_ else 1)
        d = .44 / n
        s0 = 3.6 if haut_ else 6.0
        c = np.array([(u - d, s0), (u + d, s0), (u + d * .9, s0 + .2 + l * .55), (u + d * g.uniform(-.6, .6), s0 + l), (u - d * .9, s0 + .2 + l * .45)])
        A = np.stack(pelerine(c[:, 0], c[:, 1], .8 + .75 * haut_, pente(c[:, 1])), 1)
        m0 = A.mean(0)
        N = unit(np.cross(A[1] - A[0], A[3] - A[0]))
        N = N if N @ (m0 - A3(0, 0, 130)) > 0 else -N
        par.setdefault(GL(g), []).append((A, m0 + (A - m0) * .80 + N * .75))
    for m_, L in par.items():
        V, F = [], []
        for A, B_ in L:
            q, k = len(V), len(A)
            V += [*A, *B_]
            F += [tuple(q + k + i for i in range(k))] + [(q + i, q + (i + 1) % k, q + k + (i + 1) % k, q + k + i) for i in range(k)]
        x = mesh("collerette", np.array(V), F, M[m_])
        bpy_normales(x)
        if (getN(x) * (getV(x) - A3(0, 0, 130))).sum() < 0:
            x.data.flip_normals()
        o.append(tag(net(x, 12), "chest"))
    P = np.stack(pelerine(np.linspace(0, 1, 49), np.full(49, 3.4), 1.7, float(pente(3.4))), 1)
    o.append(tag(net(tube(P, .45, 6, M["argent_m"]), 26), "chest"))


def epaules_(o, k, v):
    # Droite : coque d'argent sous le masque, lames en ecaille
    q = k.vb
    R_ = np.maximum(np.hypot((q.X - k.a[0] - 1.5) / 8.6, (q.Y - k.a[1]) / 7.8) * 7.6 - 7.6, k.a[2] - 4.0 - q.Z)
    k.membre(tailler(plaque(q, k.A, 1.7, 3.0, R_, "argent_f", 1300, .4), 4.0, .7), "pad_l", "r")
    masque(v, o)
    for i, (t, r_) in enumerate(((.74, 8.4), (.60, 8.0), (.47, 7.5))):                # lames de glace en dessous
        k.membre(fourreau(k.b, k.a, (t - .10, t + .06), ([0, .5, 1], [r_ + 1.2, r_ + .5, r_ - .6]), ("glace", "argent_m", "glace_r")[i], "argent_f", 0, 0, 5, 22, .6, .35, (1, 0), nv=4), "upperarm_l", "r")
    # Gauche : manche ballon froncee, crevee de rose
    k.membre(manche_ballon(k, "rose", "argent_m"), "auto", "l")
    for a in (-1.9, -.9, .1, 1.1, 2.1):
        P = [sur_bras(k, t, a, r_, 0)[0] for t, r_ in ((.52, 6.5), (.62, 8.9), (.76, 10.1), (.90, 9.5), (1.0, 7.4))]
        k.membre(net(poutre(P, [.25, .95, 1.25, .95, .25], [.5, .75, .85, .75, .5], "perle_s", tuple(P[2] - (k.b + k.a) / 2), 3, 8, 9, 26), 26), "auto", "l")


def manche_ballon(k, mat, trim):
    dd, f_, l_ = repere(k.b, k.a)

    def F(u, v):
        t, th = .44 + .64 * v, TAU * u
        r = np.interp(t, [.44, .50, .62, .78, .92, 1.08], [6.0, 6.8, 9.2, 10.4, 9.4, 4.6]) + .60 * pli(th * 13) * np.interp(t, [.44, .55, .95, 1.08], [.5, 1, 1, .4])
        P = k.b + (k.a - k.b) * t[..., None] + (f_ * np.cos(th)[..., None] + l_ * np.sin(th)[..., None]) * r[..., None]
        return P[..., 0], P[..., 1], P[..., 2]
    G = grille(F, 13, 105)[:, :-1]
    return coque(G, mat, trim, tuple((k.a + k.b) / 2), .5, .8, .18, .14, 0, 78, 11, True, (1, 0, 0, 0), True, doublure="perle_f", angle=36)


def bras_(o, k):
    """Gants longs lacees au poignet ; a gauche une chaine de reflets enroulee, a droite des bagues."""
    manche_(k, "perle_f", "lr", ((.30, .60, 1.0), (1.2, 1.4, 1.2)), (.30, 1.0), 8, None, dome=.5)
    manche_(k, "gant", "lr", ((-.06, .10, .40), (1.2, 1.6, 1.9)), (-.06, .42), 6, "argent_m", cotes=(0, 1), dome=0, n=14, nv=10, bord=.45, fronce=((.02, .09, 55, .7),))
    avant_(k, "gant", "lr", ((-.04, .15, .55, 1.10), (.9, 1.0, 1.1, 1.2)), (-.04, 1.10), fronce=((.95, .10, 55, .7), (.10, .09, 50, .5)))
    for c_ in (1, -1):
        o.append(gant_(k, c_, "gant", .15, .45))
    for i in range(7):                                                             # boutons du gant
        p, n, _ = sur_bras(k, .12 + .11 * i, 2.5, 0)
        q = p + n * float(np.interp(.12 + .11 * i, [0, .3, .7, 1], [4.1, 5.0, 5.7, 5.6]))
        k.membre(net(H.blob(tuple(q), (.55, .55, .55), "argent_m", sub=1), 20), "lowerarm_l")
    d, f, l = repere(k.c, k.b)
    P = [k.c + (k.b - k.c) * t + (f * math.cos(t * 13) + l * math.sin(t * 13)) * np.interp(t, [0, .5, 1], [5.2, 6.4, 6.9]) for t in np.linspace(.06, .92, 22)]
    o += tags(chaine_(P, .58, "argent_m", .7, 4, 7), "lowerarm_l")
    g = np.random.default_rng(6)
    for i in (1, 5, 9, 13, 17, 20):                                                # losanges de glace le long de la chaine
        p, n = P[i], unit(P[i] - (k.c + (k.b - k.c) * np.linspace(.06, .92, 22)[i]))
        o.append(tag(net(pointe([p + n * .5 + (0, 0, .4), p + n * .9 - (0, 0, 1.6), p + n * .4 - (0, 0, 4.6)], 1.25, .05, ("glace", "glace_r", "glace_c")[i % 3], 5, 4, (tuple(n), .45), [.1, 1, .03]), 8), "lowerarm_l"))
    e = P[0]
    o += tags(chaine_([e, e + (1.0, -.6, -5), e + (.4, -1.0, -11)], .58, "argent_m", .7, 4, 7), "hand_l")
    o.append(tag(net(pointe([e + (.4, -1.0, -11), e + (.4, -1.0, -13.6), e + (.4, -1.0, -19)], 1.7, .05, "lueur_m", 6, 5, ((0, 1, 0), .5), [.1, 1, .03]), 8), "hand_l"))


def dos_(o, tv, D, G, ta, zb):
    """Dos lace, tournure de soie qui part du masque et traine jusqu'a l'ourlet."""
    for i in range(7):
        z = 107.5 + 4.6 * i
        for s in (1, -1):
            a = tv.onto(D, [(s * 2.7, 0, z), (s * -.4, 0, z + 2.6), (s * -2.7, 0, z + 4.4)], (0, 1, 0), 3.5)
            o.append(tag(net(tube(a, .36, 5, M["rose"]), 22), "belly" if z < 121 else "chest"))
            o.append(tag(net(H.blob(tuple(a[0] + (s * .3, .1, 0)), (.6, .4, .6), "argent_m", sub=1), 20), "belly" if z < 121 else "chest"))
    ond = lambda P: .50 * np.clip((ta - P[:, 2]) / 80, 0, 1) ** 1.3
    P = [(-19.0, 5.0, 148.0), (-14.5, 10.8, 143.0), (-6.5, 13.0, 132.0), (2.0, 12.8, 119.0), (8.0, 13.6, 107.0), (9.0, 17.0, 97.0), (8.0, 23.0, 82.0), (9.5, 28.5, 58.0), (12.0, 33.0, 32.0), (13.5, 35.5, 15.0)]
    q, B_ = drape(P, [3.0, 4.6, 5.2, 4.8, 3.2, 3.6, 7.0, 9.0, 10.5, 11.5], (0, -6, 95), "rose", "argent_m", "perle_f", 5, 1.9, .6, .45, .7, 40, 25, "chest", (0, 1, 1, 1), 30, 0.0, .04, lambda u: 2.2 * np.sin(u * 9) + 1.0 * np.sin(u * 23))
    o.append(etiquette(q, lambda P: (np.where(P[:, 2] > ta - 2, H.ID["chest"], H.ID["skirt"]), np.where(P[:, 2] > ta - 2, 0, ond(P)))))
    c = A3(8.6, 15.4, 101.5)                                                       # noeud qui la retient a la taille
    for s in (1, -1):
        o.append(ruban([c, c + (s * 4.0, 2.0, 2.6), c + (s * 8.2, 2.2, .8), c + (s * 4.8, 3.0, -2.0), c + (0, 1.0, -.2)], 2.7, "rose", "argent_m", (0, .3, 1), "pelvis", 0, .4, .35, 20, [.45, .95, 1.15, .95, .45]))
    o += tags([net(x, 16) for x in cabochon(tuple(c + (0, 2.4, 0)), 2.1, 2.1, "glace_c", "argent_m", (.2, 1, .1), 1.0, 9, .55)], "pelvis")
    # Longue ligne de glaces le long de la colonne
    r = np.random.default_rng(5)
    for i in range(9):
        z = 145 - 4.2 * i
        p = tv.onto(D, [(-3.4 + .75 * i * 0, 0, z)], (0, 1, 0), 3.4)[0] + (-.5 * i, 0, 0)
        if i < 6:
            o.append(tag(net(pointe([p + (0, 0, 2.0), p + (0, .4, .4), p - (0, 0, 2.6)], 1.35 - .10 * i, .05, GL(r), 5, 4, ((0, 1, 0), .45), [.1, 1, .03]), 8), "chest"))


def taille_(o, tv, D):
    """Ceinture de petits miroirs, chatelaine a gauche : un miroir de poche, un pinceau, un flacon."""
    o.append(bague(tv, D, 101.5, 2.6, .7, -.6, "gant", "argent_m", 3.0, .7, t="pelvis", bord=.4))
    for i in range(9):
        a = -2.0 + .5 * i
        q = enroule(tv, D, (0, -1.2, 70), (0, -1.2, 170), np.array([[a]]), np.array([[(101.5 + .7 * math.cos(a + .6) - 70) / 100]]), 4.4, 34, 0)[0, 0]
        n = unit((q - (0, -1.2, q[2])) * (1, 1, 0))
        o += tags([net(x, 16) for x in cabochon(tuple(q), 1.75, 1.75, "glace_c" if i % 2 else "glace", "argent_m", tuple(n), .6, 9, .42)], "pelvis")
    w = lambda P: .22 * np.clip((99 - P[:, 2]) / 40, 0, 1)
    a = A3(16.5, -9.6, 98.5)
    n = unit(A3(.72, -.70, .02))
    L = chaine_([a, a + n * 1.2 - (0, 0, 7), a + n * 1.6 - (0, 0, 14)], .70, "argent_m", .7, 4, 7)
    c = a + n * 2.0 - (0, 0, 20.5)
    L += [net(x, 16) for x in cabochon(tuple(c), 4.0, 5.0, "glace", "argent_m", tuple(n), .8, 14, .85)] + [net(x, 16) for x in cabochon(tuple(c + n * .75), 1.4, 1.8, "glace_r", None, tuple(n), .3, 8, .2)]
    L.append(poutre([c - (0, 0, 5.4), c - (0, 0, 9.0), c - (0, 0, 13.5)], [.8, .95, .55], [.6, .7, .4], "argent_m", tuple(n), 4, 8, 6, 22))
    e = unit(np.cross((0, 0, 1), n))
    b = a + e * 4.4 + (0, 0, .4)
    L += chaine_([b, b - (0, 0, 9)], .52, "argent_m", .7, 4, 7)
    L += [net(tube([b - (0, 0, 9), b - (0, 0, 17)], [.42, .55], 6, M["gant"]), 22), net(tube([b - (0, 0, 17), b - (0, 0, 19)], [.70, .70], 7, M["argent_m"]), 22), net(pointe([b - (0, 0, 19), b - (0, 0, 20.6), b - (0, 0, 24)], .85, .04, "crin_l", 6, 6, None, [.8, 1, .02]), 18)]
    o += tags(L, "skirt", w)


def jambes_(o, k):
    """Pantalon etroit a passepoil, cuissardes lacees devant, talon, revers."""
    jambe_(k, "pantal", ((-.02, .20, .60, 1.0), (.8, 1.0, 1.0, .9)))
    couture_jambe(k, k.L, PI / 2, "argent_m", 1.5, 54, 88, "auto", pas=2.2, l=1.1, w=.24, h=.2)
    F = chausse(k, "botte", "sombre", 47, talon=2.4, pointe_=1.10)
    semelle(k, F, "sombre", 1.8)
    bout(k, F, "argent_m", 14.6, 700)
    vj = k.vj
    k.membre(tailler(plaque(vj, F, .1, 1.0, np.maximum(np.maximum(.8 - vj.Y, vj.Z - 11 - .3 * vj.Y), 1.6 - vj.Z), "gant", 700, .3), 2.8, .7), "foot_l")
    piece_jambe(k, F, 12, 45, -.42, .42, "gant", "argent_m", .75, n=11, m=8, bord=.28)
    for i in range(8):                                                             # lacets
        z = 14.5 + 3.8 * i
        t = (z - k.p[2]) / (k.g[2] - k.p[2])
        A = enroule(vj, F, k.p, k.g, np.array([[-.34, 0, .34]]), np.array([[t, t + .03, t + .055]]), 1.75, 20, 0)[0]
        k.membre(net(tube(spline(A, 5), .30, 4, M["dentelle"]), 20), "calf_l")
        k.membre(net(tube(spline(A[::-1] * (1, 1, 1) + np.array([[0, 0, -1.2], [0, 0, 0], [0, 0, 1.2]]), 5), .30, 4, M["dentelle"]), 20), "calf_l")
    k.membre(gaine(vj, F, k.p, k.g, (.86, 1.06), ([.86, .94, 1.06], [1.5, 2.1, 2.7]), "perle_f", "argent_m", 5, .3, (), 7, 40, .5, .55, (1, 1), dos=True, nv=6), "calf_l")
    couture_jambe(k, F, PI, "argent_m", 1.0, 13, 44, "calf_l", pas=2.0, l=1.0, w=.22, h=.2)
    piece_jambe(k, F, 20, 33, 1.1, 2.3, "botte", "argent_m", .75, n=7, m=8, bord=.22)


if __name__ == "__main__":
    principal2(globals())
