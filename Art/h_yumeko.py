"""Yumeko, la Gardienne des Reves : somnambule aux longs cheveux lavande, masque de nuit releve, manteau-couverture matelasse bleu nuit plein d'etoiles, oreiller-sac, mobile attrape-reves au bout d'une crosse (voir CHAMPIONS_60.md, 83).

Lancer : pool.ps1 'h_yumeko:croquis83' | 'h_yumeko:champion83' | 'h_yumeko:arme83'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from lot80 import *

brancher(sys.modules[__name__])
SQUELETTE = "Quinn"
TEINT = (.760, .545, .440)
LAV, LAVC, LAVS = A3(.330, .235, .520), A3(.780, .660, .960), A3(.150, .100, .270)


# ------------------------------------------------------------------ Matieres
def etoile_2d(x, y, r, t=0.0, n=5, k=.45):
    return [(x + math.cos(t + PI / 2 + i * PI / n) * (r if i % 2 == 0 else r * k), y + math.sin(t + PI / 2 + i * PI / n) * (r if i % 2 == 0 else r * k)) for i in range(2 * n)]


def matieres_():
    tissage("lin_", 256, 14)
    taches()
    veines()
    matelas("piqure", 512, 3)
    g = np.random.default_rng(12)
    E, F = [], []
    pts = [(-.72, .60), (-.34, .74), (-.06, .46), (.30, .62), (.66, .40), (.44, -.02), (-.50, -.10), (-.18, -.44), (.20, -.66), (.70, -.56), (-.76, -.68)]
    for i, (x, y) in enumerate(pts):
        E.append((etoile_2d(x, y, .115 if i % 3 == 0 else .070, g.uniform(-.4, .4), 5 if i % 3 else 4, .45 if i % 3 else .30), 1))
    for a, b in ((0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (6, 7), (7, 8), (8, 9)):       # constellations au fil
        p, q = np.array(pts[a]), np.array(pts[b])
        F.append(([tuple(p + (q - p) * .22), tuple((p + q) / 2), tuple(p + (q - p) * .78)], [.012, .012, .012], .75))
    dessin("astres", F, plein=E)
    dessin("lunes", [([(x + .13 * math.cos(a), y + .13 * math.sin(a)) for a in np.linspace(t + .7, t + TAU - .7, 14)], [.004, .028, .045, .028, .004], 1) for x, y, t in ((-.5, .5, .3), (.5, .1, -.4), (-.3, -.6, .8))], plein=[(etoile_2d(.35, .70, .07), 1), (etoile_2d(-.75, -.12, .05), 1), (etoile_2d(.45, -.62, .06), 1)])
    dessin("yeux", [([(s * .50 + .34 * math.cos(a), .10 + .30 * math.sin(a)) for a in np.linspace(PI + .25, TAU - .25, 9)], [.01, .05, .055, .05, .01], 1) for s in (1, -1)] + [([(s * .50 + .34 * math.cos(a), .10 + .30 * math.sin(a)), (s * .50 + .47 * math.cos(a), .10 + .46 * math.sin(a))], [.035, .012], 1) for s in (1, -1) for a in (PI + .55, PI + 1.05, PI * 1.5, TAU - 1.05, TAU - .55)])
    rayures("coutil", ((.12, .06), (.24, .015), (.62, .06), (.74, .015)), 0)
    mats3(nuit=S_((.030, .036, .165)), nuit2=S_((.052, .050, .240)), encre=S_((.016, .018, .075)), lav=S_((.500, .390, .740)), lavs=S_((.240, .170, .420)), pyj=S_((.640, .580, .720)), pyj2=S_((.360, .300, .500)), blanc=S_((.780, .720, .780)), peluche=S_((.430, .330, .640)), feutre=S_((.200, .150, .340)),
          fil=S_((.860, .800, .960)), filo=S_((.900, .660, .260)), cordon=S_((.820, .610, .280)), rose=S_((.760, .380, .520)), satin=S_((.740, .610, .860)), cuirb=CUIR_((.190, .095, .080)), argent=ARG_((.620, .600, .700)) if "ARG_" in globals() else LAITON_((.560, .540, .640)), laiton=LAITON_((.640, .430, .150)),
          bois_=((.330, .200, .130), dict(rough=.48, edge=1.8, scale=.06, ao=7, bump=.16, cavity=.95)), plume=((.700, .620, .840), dict(rough=.55, edge=1.5, scale=.05, ao=5, bump=.10, cavity=.8)), cire=((.840, .760, .640), dict(rough=.36, edge=1.4, scale=.06, ao=5)),
          reve=GLOW_((.62, .40, 1.0)), reve2=GLOW_((1.0, .56, .86)), astre=GLOW_((1.0, .82, .42)), toile_=GLOW_((.80, .68, 1.0)))
    brode("nuit", "astres", 46.0, (.860, .720, .420), None, .15, .95)
    brode("nuit2", "astres", 34.0, (.780, .660, .980), None, .1, .95)
    brode("lav", "taches", 20.0, (.70, .66, .74), None, .0, .7, ton=True)
    brode("lav", "lin_", 3.4, (.390, .290, .620), None, .0, .6)
    brode("pyj", "coutil", 6.0, (.420, .320, .640), None, .0, .85)
    brode("pyj", "taches", 24.0, (.80, .74, .80), None, .0, .6, ton=True)
    brode("pyj2", "lunes", 17.0, (.780, .690, .900), None, .0, .95)
    brode("pyj2", "taches", 22.0, (.66, .60, .68), None, .0, .8, ton=True)
    brode("peluche", "lunes", 13.0, (.700, .610, .860), None, .0, .9)
    brode("peluche", "taches", 20.0, (.70, .64, .74), None, .0, .8, ton=True)
    brode("blanc", "coutil", 11.0, (.440, .340, .700), None, .0, .85)
    brode("blanc", "taches", 22.0, (.74, .68, .72), None, .0, .7, ton=True)
    brode("feutre", "taches", 15.0, (.60, .54, .62), None, .0, .85, ton=True)
    brode("bois_", "veines", 9.0, (.150, .080, .055), None, .0, .8)
    for n, c in (("reve", (.68, .46, 1)), ("reve2", (1, .62, .88)), ("astre", (1, .86, .46)), ("toile_", (.86, .76, 1)), ("argent", (.72, .70, .80)), ("laiton", (.80, .60, .28)), ("nuit", (.13, .14, .40)), ("nuit2", (.18, .17, .48)), ("encre", (.10, .10, .25))):
        M[n].diffuse_color = (*c, 1)


# ------------------------------------------------------------------ Outils
def piqure_(nc, nr, h=1.4, k=.42, bords=0.0):
    """Relief d'une couette : losanges gonfles, creux aux piqures. nc, nr : carreaux en travers et en hauteur."""
    def f(u, w):
        A, B_ = u * nc, w * nr
        e = np.clip(np.minimum(w, 1 - w) / bords, 0, 1) if bords else 1
        return h * e * np.abs(np.sin(PI * (A + B_)) * np.sin(PI * (A - B_))) ** k
    return f


def pendre(L):
    return [net(q, 24) for q in L]


def astre5(c, n, r, e, mat, haut=(0, 0, 1), k=.46, pts=5):
    """Petite etoile rembourree."""
    c, n = np.asarray(c, float), unit(n)
    h = unit(np.asarray(haut, float) - n * (n @ np.asarray(haut, float)))
    u = np.cross(h, n)
    V = [c + (u * math.sin(i * PI / pts) + h * math.cos(i * PI / pts)) * (r if i % 2 == 0 else r * k) for i in range(2 * pts)]
    m = len(V)
    q = mesh("astre", np.array(V + [c + n * e, c - n * e]), [(i, (i + 1) % m, m) for i in range(m)] + [((i + 1) % m, i, m + 1) for i in range(m)], M[mat])
    bpy_normales(q)
    if (getN(q)[m] @ n) < 0:
        q.data.flip_normals()
    return net(q, 20)


def lune_(c, n, r, e, mat, tourne=0.0, ouv=2.35):
    """Croissant en volume, dans le plan perpendiculaire a n."""
    c, n = np.asarray(c, float), unit(n)
    h = unit(A3(0, 0, 1) - n * n[2])
    u = np.cross(h, n)
    A = np.linspace(-ouv, ouv, 17) + tourne
    P = np.array([c + (u * math.cos(a) + h * math.sin(a)) * r for a in A])
    q = tube(P, np.maximum(.06, e * np.cos(np.linspace(-PI / 2, PI / 2, 17)) ** .8), 7, M[mat])
    return net(q, 26)


def plume_(p, d, n, l, w, mat="plume"):
    """Plume : hampe et deux barbes a facettes."""
    p, d, n = np.asarray(p, float), unit(d), unit(n)
    e = np.cross(d, n)
    B_ = [(0, 0), (.14, .55), (.38, 1.0), (.66, .92), (.86, .55), (1, 0)]
    V, F = [], []
    for s in (1, -1):
        o0 = len(V)
        for t, k in B_:
            V += [p + d * l * t + n * .16 * w, p + d * l * (t + .05 * k) + e * s * w * k - n * .10 * w]
        for i in range(5):
            f = (o0 + 2 * i, o0 + 2 * i + 1, o0 + 2 * i + 3, o0 + 2 * i + 2)
            F += [f if s > 0 else f[::-1], tuple(j_ for j_ in (f if s < 0 else f[::-1]))]
    q = mesh("plume", np.array(V), F[::2], M[mat])
    apply_mod(q, "SOLIDIFY", thickness=.12)
    return [net(q, 18), net(tube([p - d * .6, p + d * l * .5, p + d * l * .96], [.16, .12, .05], 4, M["blanc"]), 20)]


def oreiller_(w, h, e, mat="blanc", trim="lav", seed=1):
    """Oreiller rembourre, plan XZ, gonfle selon Y : coins tires, plis qui partent du bouton."""
    g = np.random.default_rng(seed)
    L = []
    for s in (1, -1):
        def f(u, v):
            x, z = u * 2 - 1, v * 2 - 1
            r = np.maximum(np.abs(x), np.abs(z))
            b = np.clip((1 - x ** 4) * (1 - z ** 4), 0, 1) ** .42
            q = np.hypot(x, z)
            a = np.arctan2(z, x)
            t = b * (1 - .55 * np.exp(-(q / .20) ** 2)) + .07 * b * np.sin(a * 9 + 1) * np.exp(-((q - .45) / .35) ** 2)
            k = 1 - .10 * (1 - np.abs(z) ** 2) * np.abs(x) ** 3 - 0
            m = 1 - .10 * (1 - np.abs(x) ** 2) * np.abs(z) ** 3
            return x * w * k + .5 * np.sin(z * 4) * b, s * (e * t + .05), z * h * m
        G = grille(f, 17, 19)
        q = coque(G, mat, None, (0, 0, 0), .25, .2, .1, .1, -.1, 18, 16, False, (0, 0, 0, 0), angle=40)
        L.append(q)
        L += bouton((0, s * (e * .47), 0), (0, s, 0), 1.3, "lav", "chest")
    T_ = np.linspace(0, TAU, 57)                                                       # passepoil
    sq = lambda c: np.sign(c) * np.abs(c) ** .42
    P = np.stack([sq(np.cos(T_)) * w * (1 - .10 * (1 - np.abs(sq(np.sin(T_))) ** 2)), 0 * T_, sq(np.sin(T_)) * h * (1 - .10 * (1 - np.abs(sq(np.cos(T_))) ** 2))], 1)
    L.append(net(tube(P, .52, 5, M[trim]), 24))
    for sx, sz in ((1, 1), (1, -1), (-1, 1), (-1, -1)):                              # glands aux coins
        c = A3(sx * w * .99, 0, sz * h * .99)
        L.append(net(H.blob(tuple(c), (.95,) * 3, "cordon", sub=1), 20))
        K = [([c, c + A3(sx * .5 + g.normal(0, .3), g.normal(0, .5), -1.0), c + A3(sx * .6 + g.normal(0, .5), g.normal(0, .7), -2.4), c + A3(sx * .6 + g.normal(0, .6), g.normal(0, .8), -4.2)], .30, A3(.52, .34, .12), A3(.86, .66, .34), (sx, 0, 0)) for _ in range(9)]
        L.append(poils(K))
    return L


def gland_(c, l=6.5, r=.9, seed=1, tag_="skirt"):
    """Gland de rideau : boule, collier, franges."""
    g = np.random.default_rng(seed)
    c = np.asarray(c, float)
    L = [net(H.blob(tuple(c), (r * 1.15,) * 3, "cordon", sub=1), 20), net(tour([(r * .5, -.4), (r * 1.1, -.2), (r * 1.1, .2), (r * .5, .4)], "lav", "z", c - (0, 0, r * 1.2), 8), 20)]
    K = []
    for i in range(12):
        a = i * TAU / 12
        d = A3(math.cos(a), math.sin(a), 0)
        K.append(([c + d * r * .5 - (0, 0, r), c + d * r * .9 - (0, 0, r + l * .3), c + d * r * 1.05 - (0, 0, r + l * .65), c + d * r * (1.0 + g.normal(0, .2)) - (0, 0, r + l * g.uniform(.9, 1.1))], .42, A3(.50, .32, .11), A3(.88, .68, .36), d))
    return tags(L + [poils(K)], tag_, None) if tag_ else L + [poils(K)]


# ------------------------------------------------------------------ L'arme : le mobile attrape-reves
def mobile_():
    """Longue crosse de bois lave ; au crochet, un cerceau tresse ou luit une perle de reve, et sous lui un mobile de berceau."""
    L = []
    g = np.random.default_rng(83)
    H_ = np.array([(0, 0, -74), (.5, 0, -40), (-.4, 0, 0), (.4, 0, 40), (0, 0, 70), (1.0, 0, 86), (-4.0, 0, 100), (-15, 0, 107.5), (-27.0, 0, 103.0), (-31.0, 0, 93.0), (-27.0, 0, 87.0)])
    S = spline(H_, 60)
    r = np.interp(np.linspace(0, 1, 60), [0, .03, .25, .5, .75, .9, 1], [1.3, 1.9, 1.75, 1.75, 1.7, 1.35, .75]) + .10 * np.sin(np.arange(60) * 1.9)
    L.append(net(tube(S, r, 8, M["bois_"]), 28))
    L.append(net(H.blob(tuple(S[-1]), (1.3,) * 3, "argent", sub=2), 24))
    poignee(L, -9, 9, 1.95, "lavs", "cordon", 1.8, 1.0)
    bagues(L, [(-11, .9, 2.7), (11, .9, 2.7), (-72, 1.6, 2.7), (66, 1.1, 2.6), (-40, .7, 2.4)], "argent", seg=10)
    L.append(net(pointe([(0, 0, -73), (0, 0, -76), (0, 0, -80)], 1.9, .1, "argent", 6, 7), 20))
    L.append(lune_((0, 0, 74), (0, 1, 0), 4.6, 1.15, "argent", PI, 2.2))                 # lune a la naissance de la crosse
    L.append(astre5((0, 0, 74), (0, 1, 0), 2.2, .9, "astre"))
    ruban_(L, (0, -.8, 13.5), 26, 1.9, "lav", None, 3, (.25, -.35, -.9))
    ruban_(L, (0, .8, 12.5), 19, 1.5, "nuit2", None, 5, (-.2, .4, -.9))
    # Le cerceau
    cx, cz, R = -18.0, 74.0, 16.0
    top = A3(cx, 0, cz + R)
    L += corde([(-16, 0, 106.6), (-17.4, 0, 98), tuple(top)], .38, "cordon", None, 12, 2, 4)
    A_ = np.linspace(0, TAU, 49)
    L.append(net(tube(np.stack([cx + np.cos(A_) * R, 0 * A_, cz + np.sin(A_) * R], 1), 1.2 + .14 * np.sin(A_ * 7), 7, M["bois_"]), 26))
    for i in range(18):                                                             # ruban enroule sur le cerceau
        a = i * TAU / 18
        d, t = A3(math.cos(a), 0, math.sin(a)), A3(-math.sin(a), .35, math.cos(a))
        c = A3(cx, 0, cz) + d * R
        e = unit(np.cross(d, unit(t)))
        L.append(net(tube([c + (d * math.cos(b) + e * math.sin(b)) * 1.55 for b in np.linspace(0, TAU, 9)], .42, 4, M["lav" if i % 3 else "cordon"]), 24))
    n = 9                                                                            # la toile : noeuds decales de rang en rang
    prev = [A3(cx + math.cos(i * TAU / n) * (R - 1), 0, cz + math.sin(i * TAU / n) * (R - 1)) for i in range(n)]
    for j_, q in enumerate((.70, .47, .27)):
        cur = [A3(cx + math.cos((i + .5 * ((j_ + 1) % 2) + (0 if j_ % 2 == 0 else 0)) * TAU / n + .0) * R * q, 0, cz + math.sin((i + .5 * ((j_ + 1) % 2)) * TAU / n) * R * q) for i in range(n)]
        for i in range(n):
            for w in ((i, (i + 1) % n) if j_ % 2 == 0 else (i, (i - 1) % n)):
                L.append(net(tube([prev[w], cur[i]], [.21, .21], 4, M["toile_"]), 26))
        for i in range(0, n, 3):
            L.append(net(H.blob(tuple(cur[(i + j_) % n]), (.75,) * 3, ("argent", "reve2", "astre")[j_], sub=1), 0))
        prev = cur
    L += [net(q, 20) for q in cabochon((cx, 0, cz), 3.8, 3.8, "reve", "argent", (0, 1, 0), 2.0, 14, .8)] + [net(q, 20) for q in cabochon((cx, 0, cz), 3.8, 3.8, "reve", None, (0, -1, 0), 2.0, 14)]
    # Le mobile
    P = [(-13.4, 14.0, "plume"), (-8.4, 21.0, "lune"), (-1.6, 14.5, "mouton"), (5.0, 25.0, "etoile"), (9.6, 15.0, "grelot"), (13.4, 11.0, "plume")]
    for dx, l, quoi in P:
        n0 = len(L)
        z0 = cz - math.sqrt(max(R * R - dx * dx, 0)) - .8
        a, b = A3(cx + dx, 0, z0), A3(cx + dx * 1.02, .4 * math.sin(dx), z0 - l * .55)
        L.append(net(tube([a, b], [.14, .14], 4, M["fil"]), 20))
        L.append(net(H.blob(tuple(a * .55 + b * .45), (.62,) * 3, "reve2" if dx > 0 else "astre", sub=1), 0))
        if quoi == "plume":
            L += plume_(b, (.10 * np.sign(dx), .05, -1), (0, -1, 0), l * .62 + 4, 2.0, "plume")
            L.append(net(H.blob(tuple(b), (.9, .9, 1.1), "argent", sub=1), 20))
        elif quoi == "lune":
            L.append(lune_(b - (0, 0, 3.4), (0, 1, 0), 3.0, 1.15, "filo", .5, 2.3))
        elif quoi == "etoile":
            L.append(astre5(b - (0, 0, 3.2), (0, 1, 0), 3.6, 1.5, "lav"))
            L.append(astre5(b - (0, .3, 3.2), (0, -1, 0), 1.9, 1.7, "astre"))
        elif quoi == "grelot":
            c = b - (0, 0, 1.8)
            L.append(net(H.blob(tuple(c), (1.9,) * 3, "laiton", sub=2), 26))
            L.append(net(tour([(1.7, -.3), (2.15, -.2), (2.15, .2), (1.7, .3)], "laiton", "z", c, 12), 22))
        else:                                                                       # le mouton qu'on compte
            c = b - (0, 0, 3.0)
            for i in range(11):
                d = unit(g.normal(size=3) * (1, .8, .7))
                L.append(net(H.blob(tuple(c + d * (1.7, 1.1, 1.1)), (1.35,) * 3, "blanc", sub=1), 40))
            L.append(net(H.blob(tuple(c + (-3.0, 0, .4)), (1.1, .95, 1.25), "encre", sub=1), 26))
            for sx in (-1.4, 1.3):
                for sy in (.6, -.6):
                    L.append(net(tube([c + (sx, sy, -1.4), c + (sx, sy, -3.2)], [.36, .30], 5, M["encre"]), 20))
        for q in L[n0 + 2:]:
            setV(q, (getV(q) - b) * 1.38 + b)
    for z, m_, e in ((-30, "lavs", 2.0), (-28, "cordon", 1.95), (28, "lavs", 2.0), (30.2, "cordon", 1.95), (32, "lav", 2.0), (56, "lav", 1.95), (-52, "lav", 2.0)):       # laines enroulees le long de la hampe
        L.append(net(tour([(1.2, -.9), (e, -.7), (e + .12, 0), (e, .7), (1.2, .9)], m_, "z", (.1, 0, z), 10), 28))
    return L


arme_seule = mobile_


# ------------------------------------------------------------------ Tete
def vague_(P, amp, pas, ph, n):
    """Trajet en longue vrille : la meche ondule aussi bien de face que de cote."""
    S = spline(np.asarray(P, float), n)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(S, axis=0), axis=1))])
    o = unit(S - np.stack([0 * s, 0 * s + 2.0, S[:, 2]], 1))
    w = unit(np.cross(unit(np.gradient(S, axis=0)), o))
    k, a = np.clip((s / s[-1] - .12) / .22, 0, 1), s / pas * TAU + ph
    return S + (w * np.sin(a)[:, None] + o * (.75 * np.cos(a) + .55)[:, None]) * (amp * k)[:, None]


def coiffure(v):
    """Longs cheveux flous, jamais peignes : raie perdue, epis, meches qui flottent, une natte a moitie defaite."""
    g = np.random.default_rng(29)
    T = [tag(crane_cheveux(v, LAV * .75, 6.4, 1.6, -7.4, .85, -1.2, 9.0, faces=3000, gonfle=1.1, pointe_=.3), "head")]
    z = lambda h: E0[2] - h

    def m(az, p, fin, w, amp=1.0, **kw):
        cc = LAV * g.uniform(.50, 1.35) * (1 + g.normal(0, .05), 1, 1 + g.normal(0, .05))
        P = tombee(v, az, p, fin, -1.2, **{a: kw.pop(a) for a in ("l0", "l1", "large", "recul", "haut") if a in kw})
        amp, pas_, ph, fins = amp * g.uniform(.8, 1.3), g.uniform(30.0, 40.0), kw.pop("ph", 0) + g.uniform(-.9, .9), kw.pop("fins", 1)
        n = kw.pop("n", 18)
        T.append(tag(meche4(vague_(P, amp, pas_, ph, n), w * g.uniform(.85, 1.2), cc, cc + (LAVC - cc) * g.uniform(.55, 1.0), n, (.45, 1.0, 1.1, 1.15, 1.10, .95, .72, .38, .02), None, (0, 1.0, 168), ep=.26, vrille=g.uniform(-.5, .5), lueur=0.0), "hair"))
        S = vague_(P, amp * 1.2, pas_, ph + g.uniform(-.6, .6), 18)                    # une meche folle a cote de chaque grosse meche
        o_ = unit(S - np.stack([0 * S[:, 0], 0 * S[:, 0] + 2.0, S[:, 2]], 1))
        c_ = np.cross(unit(np.gradient(S, axis=0)), o_)
        q = np.linspace(0, 1, 18)[:, None]
        for j_ in range(fins):
            Q = S + c_ * w * (g.choice((-1, 1)) * g.uniform(.8, 1.25) + g.uniform(-.3, .9) * q ** 2) + o_ * (g.uniform(.25, .7) + g.uniform(.2, 1.2) * q)
            i0, i1 = int(g.integers(2, 7)), int(g.integers(14, 19))
            T.append(tag(meche4(Q[i0:i1:2], g.uniform(.75, 1.15), cc * 1.1, LAVC * g.uniform(.75, 1.05), 11, (.10, .8, 1.0, 1.0, .85, .5, .03), None, (0, 1.0, 168), ep=.30, vrille=g.uniform(-.4, .4), lueur=0.0), "hair"))
    for lay, (n, l0, l1, L0, L1, w) in enumerate(((9, .5, 2.4, 54, 66, 5.0), (9, 1.2, 4.0, 44, 60, 4.2), (7, 2.0, 5.4, 32, 50, 3.2))):
        for i in range(n):
            f = (i + .5 * (lay % 2) + .5) / (n + .5 * (lay % 2)) * 2 - 1
            az = 180 + f * (84 - 6 * lay)
            s = math.sin(math.radians(az))
            l = g.uniform(L0, L1) - 12 * abs(f) ** 2
            m(az, .35 + .55 * (1 - abs(f)) + g.uniform(-.08, .08), (s * (14.5 + 3.0 * lay) + g.uniform(-2, 2), 19.6 - 5.0 * abs(f) ** 2 + 2.0 * lay, z(l)), w, 2.3, l0=l0, l1=l1, ph=f * 2.4 + lay * 1.3, large=2.2, recul=2.6, n=21)
    for i, (az, p, x, y, l, w) in enumerate(((56, .02, 13.0, -15.2, 38, 1.7), (66, .10, 14.8, -14.6, 47, 2.1), (78, .18, 17.0, -12.2, 50, 2.1), (90, .26, 19.4, -8.0, 42, 2.0), (-58, .04, -13.6, -14.8, 30, 1.6), (-88, .22, -19.0, -8.4, 40, 2.0), (-100, .30, -20.0, -3.0, 46, 2.0), (102, .32, 20.4, -2.0, 47, 2.0))):
        m(az, p, (x, y, z(l)), w, 1.6, l0=.7 + .2 * (i % 4), l1=2.8 + .5 * (i % 4), ph=i * .8, large=1.9, n=17)
    for i, (az, p, l) in enumerate(((180, .92, 30), (150, .84, 34), (212, .86, 32), (122, .70, 28), (238, .72, 30), (166, .72, 40), (196, .74, 38))):           # le dessus du crane, par-dessus la calotte
        s = math.sin(math.radians(az))
        m(az, p, (s * 17.0, 19.5 + 3.0 * math.cos(math.radians(az - 180)), z(l)), 3.8, 2.0, l0=2.9, l1=4.4, ph=i * 1.7, large=2.4, recul=2.8, n=17, fins=2)
    # Frange courte sous le masque, de travers
    for i, (a, l, dx) in enumerate(((-56, 6.4, -1.2), (-46, 4.6, -.9), (-37, 5.4, -.2), (-28, 4.0, .4), (-19, 5.2, .5), (-10, 3.6, -.4), (-1, 4.8, .2), (8, 5.6, .6), (17, 4.0, .9), (26, 5.0, .8), (36, 5.8, .7), (47, 7.0, 1.4), (55, 8.0, 1.8))):
        r = math.radians(a)
        q = sur_crane(v, v.nu, [(-.12 + math.sin(r) * .3, -.62, .95), (math.sin(r) * .72, -math.cos(r) * .80, .72), (math.sin(r) * .92, -math.cos(r) * .96, .40)], .9, 1.5, n=5)
        e = q[-1] + A3(dx, -.8 * math.cos(r), -l)
        cc = LAV * g.uniform(.8, 1.3)
        T.append(meche_o(np.vstack([q, [(q[-1] + e) / 2 + A3(dx * .2, -.9 * math.cos(r), 0), e]]), g.uniform(.50, .85), cc, cc + (LAVC - cc) * .6, .3, 9.0, i, 10, (.5, 1, 1.0, .8, .45, .04), .45, .25 * (-1) ** i))
    # Epis de sommeil
    for d, l, w in (((-.25, .40, 1.0), 6.0, 1.7), ((.55, .50, .75), 7.0, 1.7), ((-.62, .62, .50), 6.5, 1.6)):
        q = sur_crane(v, v.nu, [d, d], .4, .5, n=2)[0]
        d = unit(d)
        e = unit(np.cross(d, (g.normal(), g.normal(), .3)))
        for k_ in range(3):
            b = unit(d + e * (k_ - 1) * .38 + g.normal(0, .10, 3))
            T.append(meche_o([q, q + b * l * .35, q + b * l * .7 + (0, 0, .4), q + b * l + e * (k_ - 1) * 1.4 - (0, 0, 1.4)], w * g.uniform(.6, 1.0), LAV * g.uniform(.8, 1.2), LAVC * g.uniform(.7, 1), .2, 9, k_, 8, (.9, 1, .9, .6, .04), .45, .4))
    # Natte a droite, a moitie defaite, trois etoiles piquees
    q = sur_crane(v, v.nu, [(-.30, -.46, 1.0), (-.76, -.52, .58), (-.99, -.40, .05)], 1.8, 2.6, n=5)
    P = np.vstack([q, [(-11.4, -8.6, z(10)), (-12.6, -14.6, z(20)), (-11.0, -17.2, z(33))]])
    L, S_ = tresse_(P, (1.5, 1.9, 1.9, 1.7, 1.4), LAV * 1.0, LAVC * .95, 17, (-.35, -1, .15), "hair", 2, .85, 5)
    T += L
    for i in range(5):
        a = i * TAU / 5
        e = S_[-1] + A3(math.cos(a) * 1.6, math.sin(a) * 1.0, -g.uniform(6, 10))
        T.append(meche_o([S_[-1] + (0, 0, .8), S_[-1] * .6 + e * .4 + A3(math.cos(a), math.sin(a), 0) * .7, e], .8, LAVC * .7, LAVC, .5, 9, i, 9, (.8, 1, 1, .7, .04), .45, .3))
    T.append(tag(net(tube([S_[-1] + (0, 0, .9), S_[-1] - (0, 0, .3)], [1.35, 1.35], 8, M["cordon"]), 24), "hair"))
    for f in (.45, .66, .86):
        i = int(f * (len(S_) - 1))
        T.append(tag(astre5(S_[i] + unit(A3(-.25, -1, .1)) * 1.45, (-.25, -1, .1), 1.35, .7, "astre" if f != .66 else "argent"), "hair"))
    return T


def masque_(v):
    """Masque de nuit releve sur le front : satin nuit, yeux clos brodes ; l'elastique plisse fait le tour."""
    L = []

    def f(u, w):
        a = (u * 2 - 1) * 1.02
        y = u * 2 - 1
        h = 5.4 * np.clip(1 - np.abs(y) ** 3.2, 0, 1) ** .5
        nez = 1.7 * np.exp(-(y / .17) ** 2)
        z0 = -h * .5 + nez
        zz = z0 + (h * .5 - z0) * w
        r = 1 + .045 * np.sin(PI * w) * np.abs(np.sin(PI * (u * 2 % 1))) ** .7
        return np.sin(a) * 9.75 * r, -np.cos(a) * 11.7 * r + 1.8 + .30 * zz * np.cos(a), zz
    G = grille(f, 11, 31)
    q = coque(G, "satin", "encre", (0, 3, 0), .75, .50, .24, .14, -.3, 34, 9, False, (1, 1, 1, 1), True, angle=34, relief=lambda u, w: .38 * np.clip(np.sin(PI * u) * np.sin(PI * w), 0, 1) ** .5)
    L.append(q)
    e = arbre_(q)

    def sur(u, w):
        p = A3(*[float(x) for x in f(np.array(u), np.array(w))])
        d = unit(p * (1, 1, 0) - (0, 1.8, 0))
        return p + d * (hauteur_(e, p, d, 8) + .06)
    for s in (1, -1):
        arc_ = lambda x, w=0.0: (.5 + s * .255 + x * .155, .60 - (.30 + w) * (1 - .75 * x * x) - w * .25)
        L.append(net(tube(np.array([sur(*arc_(x)) for x in np.linspace(-1, 1, 11)]), .30, 4, M["encre"]), 26))
        for x in (-.85, -.45, 0, .45, .85):
            L.append(net(tube(np.array([sur(*arc_(x)), sur(*arc_(x * 1.16, .19))]), .22, 4, M["encre"]), 26))
    for s in (1, -1):
        A_ = np.linspace(.98, 1.80, 12) * s
        G = np.array([[(math.sin(a) * (10.5 + .16 * math.sin(a * 34)), -math.cos(a) * (11.2 + 2.0 * max(0, -math.cos(a)) + .16 * math.sin(a * 34)) + 1.9, s_ * 1.25 + .5 * math.sin(a * 3) - 1.2 * (1 + math.cos(a + PI)) * .5) for a in A_] for s_ in (1, .33, -.33, -1)])
        L.append(coque(G, "lav", None, (0, 2, 0), .4, .2, .1, .1, -.2, 12, 3, False, (0, 0, 0, 0), True, angle=26))
    t, r_ = math.radians(-13), math.radians(-6)
    R = np.array([[1, 0, 0], [0, math.cos(t), -math.sin(t)], [0, math.sin(t), math.cos(t)]]) @ np.array([[math.cos(r_), 0, math.sin(r_)], [0, 1, 0], [-math.sin(r_), 0, math.cos(r_)]])
    for q in L:
        setV(q, getV(q) @ R.T + E0 + (0, .3, 8.2))
        tag(q, "head")
    return L


# ------------------------------------------------------------------ Le champion
def champion83():
    reset()
    rig("Quinn")
    matieres_()
    bd.PLANS.clear()
    o = []
    k = Chair(o, "femme", {"chest": 1.02, "clav": .98, "spine": 1.04, "pelvis": 1.06, "neck": .98, "upper": 1.02, "fore": 1.02, "hand": .98, "thigh": 1.04, "shin": 1.02, "foot": 1.02})
    carrure(k, 1.8, 1.0)
    paupieres(.50, 1.05, .16)
    v, T = tete4(k, TEINT, dict(menton=(0, .40, .55), menton2=(-.42, .25, .45), angle=(-.58, -.10, .10), joue=(.38, -.50, -.05), pommette=(.40, -.35, -.10), nez=(-.05, .85, .80), base_nez=(0, .55, .55), aile=(.16, .35, .40), racine=(.05, .75, -.15), arcade=(0, .75, .30), front=(0, -.35, .15), tempe=(.15, 0, 0),
                              bouche=(-.20, .05, .35), levre=(0, -.25, .20), coin_ext=(.10, .10, -.10), coin_int=(-.05, .10, -.10), haut=(0, 0, -.25)), 14500, 1.02,
                 iris=(.420, .300, .640), sourcil=LAVS * 1.1, levres=(.620, .300, .330), fronce=-.38, epais=.72, cils=True, regard=(.03, -.10), retouche=sourire(.55, .25),
                 sourcils=[(1.5, 2.55), (2.7, 3.0), (4.2, 3.05), (5.4, 2.6), (6.2, 1.95)],
                 marques=[([(1.5, -.95), (2.6, -1.75), (4.0, -1.95), (5.2, -1.30)], [.18, .62, .62, .15], (.430, .240, .380), .50, True), ([(1.7, -1.75), (3.0, -2.55), (4.6, -2.35)], [.05, .16, .04], (.400, .220, .330), .45, True),
                          ([(3.6, -3.7), (4.9, -3.5), (5.9, -3.0)], [.12, .62, .10], (.860, .400, .420), .30, True)] + [([(x, y), (x + .02, y - .02)], [r, r], (.420, .230, .330), .85, False) for x, y, r in ((4.3, -3.9, .10), (5.2, -3.3, .13), (5.7, -4.2, .08), (4.8, -4.9, .11))])
    T += coiffure(v) + masque_(v)
    log("tete")
    tv, D = k.vt, k.T
    pyjama_(o, k, tv, D)
    manteau_(o, k, tv, D)
    bras_(o, k)
    besace_(o, k, tv, D)
    pieds_(o, k)
    for q in o:
        if q.name.startswith("cou") and not q.name.startswith("coque"):
            apply_mod(q, "DECIMATE", ratio=.45)
    allege(o, ("feutre", "lav", "blanc"), .62)
    allege(o, ("cordon", "peluche"), .75)
    o += [to_hand(q, -1) for q in incline(mobile_(), (-.16, .08, .98))]
    log("corps")
    return o, T


def pyjama_(o, k, tv, D):
    """Dessous : chemise de nuit rayee a petits boutons, pantalon bouffant a lunes."""
    o.append(repere_etoffe(chairm_(k, TRONC, lambda p: (p[:, 2] > 99.5) & (p[:, 2] < 155.5), TEINT, "auto", .30, "pyj", "chemise", .9)))
    ou = dechire(18, 7, (0, 1.4), 0)
    o.append(jupe([(14.4, 103), (17.0, 94), (19.0, 82), (20.5, 71)], 11, 1.7, "pyj", "lav", 0, 0, .86, -1.2, 4, .45, 1.4, 14, 90, "pyj2", (.7, .25), lambda a: ou((a % TAU) / TAU), .35, nv=11, nu=70))
    f = lambda u, w: (np.sin(TAU * u) * (6.9 + 3.2 * w ** 2), -1.6 - np.cos(TAU * u) * (7.0 + 3.0 * w ** 2), 158.2 - 8.2 * w - 1.4 * w * np.cos(TAU * u) + .5 * np.sin(TAU * u * 14) * w)
    o.append(tag(coque(grille(f, 6, 73)[:, :-1], "blanc", "lav", (0, -1, 150), .35, .35, .12, .1, 0, 72, 4, True, (0, 1, 0, 0), True, angle=30), "chest"))
    P = tv.onto(D, [(.6, 0, z) for z in (145, 139, 133, 127, 121, 115)], (0, -1, 0), 1.6)
    o.append(tag(ruban(tv.onto(D, [(0.6, 0, z) for z in np.linspace(149, 106, 9)], (0, -1, 0), 1.1), 1.5, "pyj", "lav", (1, 0, 0), "chest", 0, .35, .25, 16, dehors=(0, 0, 125)), "chest"))
    for p in P:
        o += tags(bouton(p, (0, -1, 0), .85, "laiton", "chest"), "chest")
    c = tv.onto(D, [(.6, 0, 150.6)], (0, -1, 0), 2.4)[0]
    o += noue(tuple(c), (0, -1, .1), (0, 0, 1), "lav", 1.1, (12, 9), "chest", 1.3, "nuit2", .1)
    o.append(bassin(k, "pyj2", 80, 101, .8, .30, .3))
    jb, a, b = pantalon(k, "pyj2", 13, ([0, .05, .16, .34, .60, .82, 1], [6.4, 7.4, 9.0, 9.8, 10.0, 10.6, 10.2]), 8, 1.5, ((.08, .06, 60, 1.2), (.36, .10, 30, .8), (.80, .10, 30, .6)), 6, m=48, nv=20, n=26)
    for th, t, w, h, m_ in ((.2, .42, 8.0, 8.5, "lav"), (2.7, .22, 7.0, 7.5, "nuit2")):
        for p in colle(jb, a, b, th, t, w, h, m_, None):
            k.membre(p, "auto", "l" if th < 1 else "r")
    k.membre(jb, "auto")


def manteau_(o, k, tv, D):
    """La couverture devenue manteau : corps, jupe, pelerine et col, tous rembourres et piques ; cordon de rideau pour ceinture."""
    # Corps ouvert devant
    TH = np.linspace(.40, TAU - .40, 61)[None]
    Z = np.linspace(147, 100.5, 18)[:, None]
    G = enroule(tv, D, (0, -1, 70), (0, -1, 170), TH, (Z - 70) / 100, 2.0, 40, 1.2)
    o.append(tag(coque(G, "nuit", "lav", (0, -1, 125), .8, 1.3, .30, .2, -.4, 48, 18, False, (0, 0, 1, 1), True, relief=piqure_(12, 4.5, 1.5), doublure="lav", angle=36), "chest"))
    o.append(tag(piquer(o[-1], G, 12, 4.5, lambda P: P * (0, 0, 1) + (0, -1, 0)), "chest"))
    # Jupe du manteau : ourlet plus long derriere et a gauche
    our = lambda a: 6.0 * np.cos(a) - 3.5 * np.sin(a) + 1.2 * np.sin(a * 5 + 1)
    def f(u, w):
        a0 = 1.75 / 2 * (.42 + .58 * w)
        a = .06 + a0 + (TAU - 2 * a0) * u
        r = np.interp(w, [0, .12, .38, .70, 1], [15.8, 19.8, 24.4, 28.2, 31.5]) + 2.4 * w ** 1.1 * pli(a * 6 + .6 * np.sin(a * 2 + 1))
        return np.sin(a) * r, -.4 - np.cos(a) * r * .88, 104 - 77 * w + our(a) * w ** 3
    G = grille(f, 30, 100)
    ond = lambda P: .42 * np.clip((104 - P[:, 2]) / 80, 0, 1) ** 1.4
    o.append(tag(coque(G, "nuit", "lav", (0, -.4, 60), 1.0, 2.0, .35, .2, 0, 75, 37, False, (0, 1, 1, 1), True, relief=piqure_(15, 7.5, 2.1), doublure="lavs", angle=40), "skirt", ond))
    e_ = arbre_(o[-1])
    o.append(tag(piquer(o[-1], G, 15, 7.5, lambda P: P * (0, 0, 1) + (0, -.4, 0), pas=3.4), "skirt", ond))
    for (u0, v0, r, m_) in ((.16, .62, 5.4, "filo"), (.52, .70, 6.4, "lav"), (.80, .45, 4.6, "filo"), (.34, .40, 4.0, "lav")):     # etoiles de feutre cousues
        p = bil(G, np.array([[u0]]), np.array([[v0]]))[0, 0]
        n = unit((p - (0, -.4, p[2])) * (1, 1, 0) + (0, 0, .25))
        h = hauteur_(e_, p - n * 6, n, 30)
        o.append(tag(astre5(p + n * (h - 6 + .5), n, r, 1.0, m_, (math.sin(u0 * 9) * .3, 0, 1)), "skirt", ond))
    for u0, v0, w, h, m_, to in ((.24, .80, 8.5, 8.0, "pyj2", .15), (.66, .58, 8.0, 9.0, "lav", -.12), (.92, .74, 6.5, 7.5, "blanc", .1)):    # pieces
        for p in cousu(G, u0, v0, w, h, 2.7, m_, None, "carre", to, (0, 0, 60), 7, 8, .45, points="fil"):
            o.append(tag(p, "skirt", ond))
    # Pelerine-couverture, plus longue a gauche
    our2 = lambda u: .10 * np.sin(u * TAU) - .02 * np.abs(np.sin(u * PI * 7))
    C = collet(k, .36, TAU - .36, .05, .80, np.interp(np.linspace(0, 1, 16)[:, None], [0, .3, 1], [2.4, 3.6, 4.2]), 3, .5, our2, 16, 70, 6, COLLETF, .3, 2.4)
    o.append(fixe(tag(coque(C, "nuit2", "lav", (0, 0, 120), .9, 1.5, .30, .2, 0, 65, 18, False, (0, 1, 1, 1), True, relief=piqure_(13, 3.5, 1.9), doublure="lavs", angle=40), "poncho")))
    o.append(fixe(tag(piquer(o[-1], C, 13, 3.5, lambda P: P * (0, 0, .35) + (0, 0, 84), off=.40), "poncho")))
    for i, j_, r, m_ in ((11, 12, 3.0, "filo"), (12, 40, 3.6, "filo"), (10, 58, 2.6, "lav")):
        p = C[i, j_]
        n = unit(p - A3(0, 0, 128))
        o.append(tag(astre5(p + n * 3.0, n, r, .9, m_), "poncho"))
    # Gros col-traversin roule, ouvert devant
    g = np.random.default_rng(2)

    def col(u, w):
        a = .13 + (TAU - .26) * u
        b = TAU * w
        s = np.clip(np.sin(PI * u) * 7, 0, 1) ** .5 * (.90 + .10 * np.sin(PI * u))
        R = 4.3 * (.03 + .97 * s) * (1 + .13 * np.abs(np.sin(a * 5.5)) ** .6 - .08)
        z0 = 156.6 + 2.4 * np.clip(-np.cos(a), 0, 1) - 4.0 * np.clip(np.cos(a), 0, 1) ** 1.5
        q = np.cos(b) * R
        return np.sin(a) * (11.0 + q), -.2 - np.cos(a) * (11.4 + 1.6 * np.clip(np.cos(a), 0, 1) + q), z0 + np.sin(b) * R * .95
    G = grille(col, 13, 61).transpose(1, 0, 2)[:, :-1]
    o.append(tag(coque(G, "peluche", None, (0, 0, 152), .2, .2, .05, .05, 0, 12, 56, True, (0, 0, 0, 0), True, angle=40), "chest"))
    for i in (0, -1):                                                                 # un bouton cache la fronce des deux bouts
        c, d = G[i].mean(0), unit(G[i].mean(0) - G[5 if i == 0 else -6].mean(0))
        o += tags(bouton(c + d * .1, d, 1.5, "laiton", "chest"), "chest")
    # Cordon de rideau, glands ; lune d'agrafe
    for z, ph in ((103.6, .3), (100.8, 2.4)):
        o += anneau_corde(tv, D, z, 1.25, "cordon", 4.6, .5, ph, t="pelvis", n=56, seg=4)
    c = tv.onto(D, [(-3.2, 0, 102)], (0, -1, 0), 6.2)[0]
    o += tags([lune_(c, (0, -1, .05), 3.6, 1.3, "argent", PI * .5 + .5), astre5(c + (0, -.3, 0), (0, -1, 0), 1.7, 1.1, "astre")], "pelvis")
    for x, l in ((-4.2, 34), (-7.4, 26)):
        P = np.array([c + (0, .6, -1.5), (x - .6, c[1] - 2.0, 92), (x - 1.4, c[1] - 4.2, 80), (x - 1.8, c[1] - 5.2, 102 - l)])
        o += tags(corde(P, .85, "cordon", None, 26, 2, 4), "skirt", ond)
        o += [tag(q, "skirt", ond) for q in gland_(P[-1] - (0, 0, .8), 6.5, 1.0, int(l), None)]
    # Fioles de reves et bougeoir, hanche droite
    for x, y, z, r, m_ in ((-16.0, -13.6, 91.0, 2.9, "reve"), (-20.4, -9.6, 87.0, 2.4, "reve2"), (-22.8, -4.6, 92.0, 2.1, "astre")):
        c = A3(x, y, z)
        o += tags([net(H.blob(tuple(c), (r, r, r * 1.08), m_, sub=2), 24), net(lathe([(.1, r * .85), (r * .62, r * .9), (r * .62, r * 1.45), (.1, r * 1.5)], 9, M["laiton"], "bouchon"), 22), anneau_(c, (1, 0, 0), (0, 1, 0), r * 1.03, .26, "laiton", 17, 4), anneau_(c, unit(A3(1, 1, 0)), (0, 0, 1), r * 1.03, .22, "laiton", 17, 4)], "skirt", ond)
        setV(o[-3], getV(o[-3]) + c)
        o += tags(corde([c + (0, 0, r * 1.5), c * .5 + A3(x * .82, y * .82, 101) * .5, A3(x * .80, y * .80, 101.5)], .32, "cordon", None, 8, 2, 3), "skirt", ond)


def bras_(o, k):
    """Manches de couette ; la gauche tombe large sur la main, la droite est retroussee et tenue d'un ruban ; poignets de chemise."""
    for s, c_ in ((1, "l"), (-1, "r")):
        _, G = capte(manche_, k, "nuit", c_, ((.02, .14, .55, 1.0), (2.2, 2.8, 2.4, 1.2)), (.02, 1.0), 7 + s, None, 3, .5, (), dome=.60, m=40, n=24, nv=18, relief=piqure_(5, 3.0, 1.4, bords=.16))
        a, d = k.b * (s, 1, 1), unit((k.a - k.b) * (s, 1, 1))
        o.append(tag(piquer(o[-1], G * (s, 1, 1), 5, 3.0, lambda P: a + ((P - a) @ d)[:, None] * d, ferme=True, marge=.10), "auto"))
    kb = (k.vb, k.A, k.c, k.b)
    ax = lambda P: k.c + ((P - k.c) @ unit(k.b - k.c))[:, None] * unit(k.b - k.c)
    q, G = capte(gaine, *kb, (-.10, 1.08), ([-.10, .15, .55, .9, 1.08], [5.2, 5.0, 4.4, 4.8, 4.4]), "nuit", "lav", 3, .6, (), 24, 44, .8, 1.6, seed=3, nv=22, far=26, cotes=(1, 0), dos=True, doublure="lavs", relief=piqure_(6, 3.5, 1.4, bords=.12))
    P = getV(q)
    d = unit(k.b - k.c)
    t = np.clip(1 - ((P - k.c) @ d) / (np.linalg.norm(k.b - k.c) * .7), 0, 1)
    P[:, 2] -= 11.0 * t ** 1.5 * sstep(1.0, -3.0, P[:, 2] - (k.c + d * ((P - k.c) @ d)[:, None])[:, 2])       # le bas de la manche pend
    f = piquer(q, G, 6, 3.5, ax, ferme=True, marge=.08)
    for q, P in ((q, P), (f, getV(f))):
        if q is f:
            t = np.clip(1 - ((P - k.c) @ d) / (np.linalg.norm(k.b - k.c) * .7), 0, 1)
            P[:, 2] -= 11.0 * t ** 1.5 * sstep(1.0, -3.0, P[:, 2] - (k.c + d * ((P - k.c) @ d)[:, None])[:, 2])
        setV(q, P)
        k.membre(q, "lowerarm_l", "l")
    q, G = capte(gaine, *kb, (.40, 1.08), ([.40, .5, .7, .9, 1.08], [4.6, 5.0, 3.4, 4.8, 4.4]), "nuit", "lav", 4, 1.0, ((.60, .10, 60, 1.0),), 18, 44, .8, 1.4, seed=5, nv=13, far=22, cotes=(1, 0), dos=True, doublure="lavs", relief=piqure_(6, 2.0, 1.1, bords=.15))
    f = piquer(q, G, 6, 2.0, ax, ferme=True, marge=.10)
    k.membre(q, "lowerarm_l", "r")
    k.membre(f, "lowerarm_l", "r")
    anneau_membre(k, k.vb, k.A, k.c, k.b, .62, 1.8, 4.6, "lav", "cordon", .6, .3, "lowerarm_l", "r", 30)
    k.membre(gaine(*kb, (.05, .70), ([.05, .12, .3, .7], [1.3, .9, 1.4, 1.8]), "pyj", "lav", 6, .7, ((.12, .06, 90, .5),), 14, 36, .4, .9, seed=8, nv=10, far=16, cotes=(1, 0)), "lowerarm_l")
    n0 = len(o)
    for q in noue(tuple(k.c + (k.b - k.c) * .62 + A3(3.2, -7.2, 3.5)), (.4, -1, .3), (0, 0, 1), "lav", 1.0, (9, 6), "auto", 1.1):
        k.membre(q, "lowerarm_l", "r")
    o.append(chairm_(k, MAIN, None, TEINT, "auto", .58, nom="mains"))
    o.append(chairm_(k, AVANT, lambda p: np.linalg.norm(np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], 1) - k.c, axis=1) < 9, TEINT, "auto", .4, nom="poignets"))


def besace_(o, k, tv, D):
    """L'oreiller-sac, porte en travers sur la hanche gauche ; carnet de reves glisse dans la poche."""
    L = oreiller_(17.0, 12.5, 7.0, seed=4)
    a, b_, c_ = math.radians(62), math.radians(-9), math.radians(-10)
    Rz = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
    Ry = np.array([[math.cos(b_), 0, math.sin(b_)], [0, 1, 0], [-math.sin(b_), 0, math.cos(b_)]])
    Rx = np.array([[1, 0, 0], [0, math.cos(c_), -math.sin(c_)], [0, math.sin(c_), math.cos(c_)]])
    Mx = Rz @ Ry @ Rx
    c = A3(27.5, 13.0, 84.0)
    # Poche et carnet, face dehors (-Y local apres rotation : vers +X)
    f = lambda u, w: ((u - .5) * 17.0, -(6.6 - 1.4 * (2 * u - 1) ** 2 - .6 * (2 * w - 1) ** 2) - .2, 1.5 - 11.0 * w)
    G = grille(f, 8, 11)
    L.append(coque(G, "nuit2", "lav", (0, 10, 0), .5, .9, .2, .14, -.3, 12, 8, False, (1, 1, 1, 1), True, fil=(.6, .25), angle=28))
    L.append(astre5((0, -7.6, -4.4), (0, -1, 0), 3.0, .8, "filo"))
    for dx, m_, h, e in ((-2.4, "cuirb", 5.2, 1.0), (3.4, "rose", 3.6, .7)):
        L += [poutre([(dx, -6.0, -4), (dx + .3, -6.3, 1.5 + h)], [3.0, 3.0], [e], m_, (0, 1, 0), 2, 6, 3, 20), poutre([(dx + .15, -6.0, -4), (dx + .45, -6.3, 1.1 + h)], [2.7, 2.7], [e * .72], "blanc", (0, 1, 0), 2, 6, 3, 20)]
    for q in L:
        setV(q, getV(q) @ Mx.T + c)
    o += [tag(q, "pelvis") for q in L]
    # Sangle : epaule droite -> hanche gauche, devant et dos
    X = [(-11.5, 148), (-7.0, 139), (1.0, 128), (9.5, 117), (17.0, 106)]
    P = tv.onto(D, [(x, 0, z) for x, z in X], (0, -1, 0), 5.2)
    P = np.vstack([tv.onto(D, [(-12.5, 0, 146)], (0, -1, 0), 2.8), P[1:], [Mx @ A3(-16.5, 0, 10.5) + c]])
    S = spline(P, 40)
    o.append(ruban(S, 1.6, "lav", "cordon", (.7, 0, .7), "chest", 0, .6, .4, 36, dehors=(0, 0, 128)))
    P = tv.onto(D, [(x, 0, z) for x, z in ((-12, 146), (-6, 136), (2, 125), (10, 114))], (0, 1, 0), 6.0)
    P = np.vstack([tv.onto(D, [(-11.0, 0, 143)], (0, 1, 0), 3.0), P[1:], [Mx @ A3(16.5, 0, 10.5) + c]])
    o.append(ruban(P, 1.6, "lav", "cordon", (.7, 0, .7), "chest", 0, .6, .4, 26, dehors=(0, 0, 128)))


def pieds_(o, k):
    """Bottines de feutre montantes, revers de peluche, etoile sur le bout, rubans croises."""
    F = chausse(k, "feutre", "cuirb", 24, 1.2, .35)
    q = gaine(k.vj, F, k.p, k.g, (.20, .42), ([.20, .30, .42], [1.6, 2.4, 1.8]), "peluche", None, 9, 1.0, ((.30, .1, 90, .6),), 12, 48, .5, .5, seed=5, nv=8, far=20)
    k.membre(q, "calf_l")
    for t, tl in ((.02, .6), (.13, -.6)):
        anneau_membre(k, k.vj, F, k.p, k.g, t, .8, .8, "lav", "cordon", .4, .25, "calf_l", "lr", 26)
    V = [A3(k.e[0], y, 30) for y in (k.e[1] + 3.0,)]
    p = k.vj.onto(F, V, (0, 0, 1), .5)[0]
    k.membre(astre5(p, (0, -.45, 1), 2.7, .9, "filo", (0, -1, 0)), "foot_l")
    k.membre(net(H.blob(tuple(p + (0, 6.5, 6.0)), (1.6, 1.5, 1.6), "peluche", sub=2), 40), "foot_l")


if __name__ == "__main__":
    recule(1.05, 5)
    principal2(globals())
