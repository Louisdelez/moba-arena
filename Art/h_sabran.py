"""Sabran, le Lancier du Couchant : cimier de cuir en demi-soleil, demi-armure de bronze patine, bouclier rond, lance longue (voir CHAMPIONS_60.md, 67).

Lancer : pool.ps1 'h_sabran:croquis67' | 'h_sabran:champion67' | 'h_sabran:arme67'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from lot65 import *

brancher(sys.modules[__name__])
SQUELETTE = "Manny"
TEINT = (.355, .185, .108)
NOIR_, REFLET = A3(.026, .017, .015), A3(.150, .085, .055)


# ------------------------------------------------------------------ Matieres
def matieres_():
    tissage()
    taches()
    taches("vertdegris", 9, 512, 9, .25, .60)
    a = np.linspace(0, PI, 25)
    dessin("couchant", [([(math.cos(q) * .48, math.sin(q) * .48 - .08), (math.cos(q) * r, math.sin(q) * r - .08)], [.050, .006], 1) for q, r in zip(np.linspace(.08, PI - .08, 11), (.72, .86) * 6)]
           + [([(x, y + .045 * math.sin(x * 9 + i * 1.4)) for x in np.linspace(-.92 + .13 * i, .92 - .13 * i, 9)], [.006, .040, .046, .040, .006], 1) for i, y in enumerate((-.22, -.38, -.54, -.69))],
           plein=[([(math.cos(q) * .38, math.sin(q) * .38 - .08) for q in a], 1)])
    x, y, tr = plan2(256)
    motif("grecque", np.maximum(tr(np.abs(y) - .10), tr(np.maximum(np.abs(np.abs(x) - .5) - .12, np.abs(y - .42) - .42))).astype(np.float32))
    mats3(petrole=S_((.012, .165, .205)), petrole2=S_((.010, .082, .108)), lin=S_((.420, .315, .195)), sirwal=S_((.170, .110, .070)), fil=S_((.640, .430, .180)), raye=S_((.480, .330, .170)),
          cuir_=CUIR_((.225, .092, .040)), cuirn=CUIR_((.064, .038, .030)), cimier=CUIR_((.420, .110, .026)), cimier2=CUIR_((.016, .135, .165)), bois_=((.110, .050, .026), dict(rough=.45, edge=1.8, scale=.06, ao=7, bump=.16, cavity=.95)),
          bronze=LAITON_((.430, .215, .082)), bronze2=LAITON_((.250, .115, .052)), or_=LAITON_((.640, .390, .120)), ambre=GLOW_((1.0, .42, .07)), ambre2=GLOW_((1.0, .80, .40)))
    acier_("tranchant", (.340, .235, .140), rough=.26, lo=.5, hi=1.9, edge=2.0)
    brode("bronze", "vertdegris", 21.0, (.085, .235, .200), None, .1, .62)
    brode("bronze2", "vertdegris", 17.0, (.060, .190, .165), None, .1, .60)
    brode("petrole", "taches", 26.0, (.46, .55, .58), None, .0, .8, ton=True)
    brode("petrole", "grecque", 6.0, (.640, .390, .130), (1.6, 7.4), .6, .95, .6)
    brode("petrole2", "taches", 24.0, (.50, .55, .58), None, .0, .8, ton=True)
    brode("lin", "taches", 22.0, (.50, .46, .42), None, .0, .8, ton=True)
    brode("sirwal", "taches", 24.0, (1.8, 1.6, 1.4), None, .0, .6, ton=True)
    embleme("petrole", "couchant", (31.0, 44.0), 48.0, (.780, .400, .090), .5, .4)
    for n, c in (("bronze", (.64, .40, .20)), ("bronze2", (.40, .25, .15)), ("or_", (.84, .60, .27)), ("ambre", (1, .58, .16)), ("ambre2", (1, .90, .62)), ("tranchant", (.80, .66, .48))):
        M[n].diffuse_color = (*c, 1)


# ------------------------------------------------------------------ Armes
def lance_():
    """Lance longue : fer en feuille fendu d'ambre, garde en demi-soleil, hampe gainee, talon lourd."""
    L = [net(lathe([(1.35, -84), (1.6, -60), (1.75, 0), (1.65, 50), (1.5, 78)], 9, M["bois_"], "hampe"), 24)]
    poignee(L, -11, 12, 1.75, "cuirn", "or_", 1.8, 1.0)
    poignee(L, 40, 54, 1.65, "petrole2", "or_", 1.7, .95)
    bagues(L, [(-13, 1.2, 2.7), (14, 1.2, 2.7), (38, 1.0, 2.5), (56, 1.0, 2.5), (-40, 1.0, 2.5), (-62, 1.4, 2.9)], "bronze", seg=10)
    # Fer : feuille large, ame d'ambre, nervures de bronze
    w = [(0, 1.6), (.08, 3.0), (.17, 5.8), (.30, 6.6), (.55, 5.0), (.80, 2.7), (1, 0)]
    L += tranche([(0, 0, 84), (0, 0, 106), (0, 0, 137)], w, w, [(0, 1.7), (.25, 1.6), (.7, 1.1), (1, .1)],
                 [(-1, .04, "tranchant"), (-.66, .62, "bronze2"), (-.60, .80, "bronze"), (-.24, 1.0, "bronze2"), (-.17, .72, "ambre"), (.17, .72, "bronze2"), (.24, 1.0, "bronze"), (.60, .80, "bronze2"), (.66, .62, "tranchant"), (1, .04, None)], 40, angle=16)
    # Garde : disque du soleil a moitie couche, sept rayons
    L.append(net(lathe([(1.6, 66), (3.0, 67.5), (3.3, 70), (2.4, 72.5), (2.6, 80), (3.4, 82), (2.9, 85), (1.5, 88)], 12, M["bronze"], "douille"), 22))
    for s in (1, -1):
        L += [net(q, 20) for q in cabochon((s * 2.5, 0, 76.5), 2.7, 2.7, "ambre", "or_", (s, 0, 0), 1.3, 14, .8)]
    for i, a in enumerate(np.radians((8, 35, 145, 172))):
        d = A3(0, math.cos(a), math.sin(a))
        e = np.cross((1, 0, 0), d)
        c = A3(0, 0, 76.5)
        l = 13.5 if i in (0, 3) else 11.5
        L += tranche([c + d * 2.6, c + d * 7.5 + (0, 0, .8), c + d * l + (0, 0, 2.6)], [(0, 1.5), (.45, 1.35), (1, 0)], [(0, 1.5), (.45, 1.35), (1, 0)], [(0, 1.1), (1, .2)], [(-1, .15, "or_"), (0, 1, "bronze"), (1, .15, None)], 12, (1, 0, 0), 18)
    L.append(net(tube([A3(0, math.cos(a) * 7.6, 76.5 + math.sin(a) * 7.6) for a in np.linspace(-.05, PI + .05, 22)], .62, 6, M["or_"]), 24))
    # Talon : contrepoids et pointe
    L += [net(lathe([(1.4, -80), (2.9, -82), (3.4, -86), (2.7, -91), (1.6, -93), (1.9, -95), (.1, -106)][::-1], 8, M["bronze"], "talon"), 20)]
    for l, wd, sd, d, m_ in ((30, 2.1, 1, (.2, -.75, -.7), "petrole"), (22, 1.7, 3, (-.3, -.85, -.45), "cimier"), (17, 1.5, 5, (.1, .8, -.6), "petrole")):
        ruban_(L, (0, -1.0, 63), l, wd, m_, None, sd, d)
    return L


def bouclier_():
    """Bouclier rond : soleil d'ambre qui se couche sur trois lignes de dunes. Repere local : +Z dehors, +Y haut."""
    R, L = 29.0, []
    bomb = lambda r: 6.2 * (1 - (np.asarray(r) / R) ** 2)
    L.append(net(lathe([(.05, 6.2)] + [(r, float(bomb(r))) for r in (7, 13, 19, 23.5)] + [(24.2, 2.6), (25.0, 3.0), (28.4, 1.8), (29.4, .6), (29.0, -.8), (24.0, .2), (12, 3.4), (.05, 4.4)], 36, M["bronze"], "ecu"), 20))
    P = lambda x, y, e=.0: A3(x, y, float(bomb(math.hypot(x, y))) + e)
    a = np.linspace(0, PI, 24)                                                     # demi-disque
    r_ = np.linspace(.02, 1, 5)
    G = np.array([[P(math.cos(q) * 9.2 * r, math.sin(q) * 9.2 * r - 1.0, .2 + 1.3 * math.sqrt(max(0, 1 - r * r))) for q in a] for r in r_])
    L.append(net(coque(G, "ambre", None, (0, 0, -30), .6, .1, .05, .05, -.2, 22, 4, False, (0, 0, 0, 0), angle=30), 0))
    L.append(net(tube([P(math.cos(q) * 10.0, math.sin(q) * 10.0 - 1.0, .4) for q in a] + [P(-10.0 + 20 * t, -1.6, .4) for t in np.linspace(0, 1, 9)], .85, 6, M["or_"]), 26))
    for i, q in enumerate(np.linspace(.10, PI - .10, 11)):                          # rayons en relief
        d = A3(math.cos(q), math.sin(q), 0)
        l = 22.6 if i % 2 else 18.5
        L.append(net(tube([P(*(d * t)[:2] - (0, 1.0), .25) for t in np.linspace(11.6, l, 5)], [1.15, 1.2, .95, .60, .06], 5, M["or_" if i % 2 else "bronze2"]), 24))
    for i, (y, x0) in enumerate(((-6.4, 21.0), (-11.6, 18.6), (-16.6, 14.6))):      # dunes
        X = np.linspace(-x0, x0, 24)
        L.append(net(tube([P(x, y + 1.5 * math.sin(x * .33 + i * 1.7), .3) for x in X], .95 * np.sin(np.linspace(.12, PI - .12, 24)) ** .5, 5, M["or_" if i == 0 else "bronze2"]), 24))
    for i in range(16):                                                            # clous du bord
        q = (i + .5) * TAU / 16
        L.append(net(H.blob((math.cos(q) * 26.8, math.sin(q) * 26.8, 2.9), (1.05, 1.05, .8), "or_", sub=1), 20))
    for q, l in ((2.2, 9), (5.3, 7), (.7, 6)):                                      # coups recus
        c, t = A3(math.cos(q) * 20, math.sin(q) * 20, 0), A3(math.cos(q + .9), math.sin(q + .9), 0)
        L.append(net(tube([P(*(c + t * u)[:2], .12) for u in np.linspace(-l, l, 7)], [.03, .30, .42, .46, .42, .30, .03], 4, M["noir"]), 0))
    # Dos : cuir, brassards, clous
    L.append(net(lathe([(.05, 3.2), (12, 2.4), (22, .2), (27, -1.4), (27, -.9), (22, 1.0), (12, 3.0), (.05, 3.9)], 24, M["cuir_"], "dos"), 22))
    for y in (-7.5, 7.5):
        L.append(ruban([(-7.5, y, 2.2), (-6.4, y, -3.4), (0, y, -6.8), (6.4, y, -3.4), (7.5, y, 2.2)], 2.0, "cuirn", None, (0, 1, 0), "chest", 0, .6, .3, 16, dehors=(0, y, 4)))
        for x in (-7.8, 7.8):
            L.append(net(H.blob((x, y, 1.6), (1.1, 1.1, .8), "or_", sub=1), 20))
    return L


arme_seule = lance_


# ------------------------------------------------------------------ Tete
def boucles_(K, seed=1):
    """Boucles serrees : petits ressorts. K = [(depart, direction, longueur, rayon, epaisseur)]."""
    g, out = np.random.default_rng(seed), []
    for p, d, l, r, e in K:
        p, d = np.asarray(p, float), unit(d)
        u = unit(np.cross(d, (.3, 1, .2)))
        w = np.cross(d, u)
        n = 12
        t = np.linspace(0, 1, n)
        a = g.uniform(0, TAU) + t * TAU * (l / (r * 3.6)) * g.choice((-1, 1))
        R = r * np.interp(t, [0, .2, .8, 1], [.4, 1, .95, .5])
        X = p + d * (t * l)[:, None] + u * (np.cos(a) * R)[:, None] + w * (np.sin(a) * R)[:, None]
        q = tube(X, e * np.interp(t, [0, .1, .8, 1], [.7, 1, .9, .25]), 5, M["crin"])
        c = NOIR_ * g.uniform(.8, 1.7)
        k = np.repeat(t, 5) if len(q.data.vertices) == n * 5 else np.linspace(0, 1, len(q.data.vertices))
        C = melange(np.tile(c, (len(k), 1)), REFLET * g.uniform(.5, 1.1), .5 + .5 * np.sin(k * 26 + g.uniform(0, 6)))
        set_col(q, "peint", np.concatenate([C, np.zeros((len(C), 1))], 1).astype(np.float32))
        out.append(tag(net(q, 40), "head"))
    return out


def coiffe_(v):
    """Casque de bronze haut, joues relevees comme deux ailes, boucles noires ; le cimier est a part."""
    e = lambda x, y, z: E0 + A3(x, y, z)
    T = [tag(net(crane_cheveux(v, NOIR_ * 1.4, front=6.6, tempe=.4, nuque=-8.0, ep=.45, gonfle=.12, freq=9, faces=1500), 26), "head")]
    X, Y, Z = v.X - E0[0], v.Y - E0[1], v.Z - E0[2]
    TB, ZB = [0, 16, 36, 56, 72, 90, 125, 180], [7.6, 7.2, 6.4, 5.4, 4.4, 2.6, -1.0, -3.4]
    th = np.degrees(np.arctan2(np.abs(X), -(Y - .5)))
    B = np.minimum(v.nu, v.full(ell(tuple(e(0, 2.6, 5.2)), (7.4, 9.5, 8.4))))
    D = smax(B - 1.95, np.broadcast_to((np.interp(th, TB, ZB) - Z) * .8, v.n).astype(np.float32), .4).astype(np.float32)
    o = v.mesh(D, M["bronze"], 3200)
    T.append(tag(repere_etoffe(tailler(o, 3.4, .75, 16, 2), (0, float(E0[1])), 9.0), "head"))
    TH = np.linspace(-PI, PI, 45)
    zb = np.interp(np.degrees(np.abs(TH)), TB, ZB)
    for dz, off, r, m_ in ((.2, 2.15, .62, "or_"), (2.6, 2.10, .40, "bronze2")):   # ourlet et filet
        G = enroule(v, B, e(0, .5, 0), e(0, .5, 10), TH[None], (zb + dz)[None] / 10, off, 24, .5, False)[0]
        T.append(tag(net(tube(G, r, 6, M[m_]), 24), "head"))
    for b, m_ in ((-2.45, "bronze2"), (-2.8, "or_"), (PI, "bronze2"), (2.8, "or_"), (2.45, "bronze2")):      # nervures de l'arriere
        G = enroule(v, B, e(0, .5, 0), e(0, .5, 10), np.full((1, 10), b), np.linspace(-.02, 1.28, 10)[None], 2.05, 24, 0, False)[0]
        T.append(tag(net(tube(G, [.62, .66, .66, .62, .58, .52, .46, .38, .28, .06], 5, M[m_]), 24), "head"))
    for s in (1, -1):                                                              # arete du front a la nuque, en deux filets
        P = [e(s * .9, 2.6 + 11.6 * math.cos(a), 5.2 + 10.5 * math.sin(a)) for a in np.linspace(-.25, PI - .22, 22)]
        T.append(tag(net(tube(P, .42, 5, M["or_"]), 24), "head"))
    p = enroule(v, B, e(0, .5, 0), e(0, .5, 10), np.zeros((1, 1)), np.array([[.94]]), 2.1, 24, 0)[0, 0]
    T += tags([net(q, 22) for q in cabochon(tuple(p), 1.6, 1.6, "ambre", "or_", (0, -1, .35), 1.0, 14, .5)], "head")
    for s in (1, -1):                                                              # joues relevees sur leurs charnieres
        c = e(s * 8.4, -1.2, 5.6)
        a, b, n = unit(A3(s * .30, .62, .72)), unit(A3(s * .05, -.76, .64)), A3(s, -.2, 0)
        f = lambda u, w, c=c, a=a, b=b, n=n, s=s: tuple((c + (a * 10.5)[..., :] * np.asarray(w)[..., None] + b * ((np.asarray(u) - .42) * np.interp(w, [0, .3, .75, 1], [4.6, 6.8, 5.8, 1.2]))[..., None] + n * (.6 + 1.5 * np.sin(np.asarray(w) * PI * .6) - 2.0 * (np.asarray(u) - .5) ** 2)[..., None])[..., i] for i in range(3))
        T.append(ecaille(f, "bronze", "or_", tuple(e(0, 2, 5)), 5, 6, ep=.55, bord=.5, t="head"))
        T.append(tag(net(H.blob(tuple(c + n * .8), (1.0, 1.0, 1.0), "or_", sub=1), 20), "head"))
        J = list(v.onto(v.nu, [e(0, y, z) for y, z in ((-1.0, 4.4), (-1.6, 1.0), (-2.2, -2.6), (-3.2, -6.0), (-4.4, -8.6))], (s, 0, 0), .16)) + list(v.onto(v.nu, [e(s * 2.6, -5.6, -8), e(0, -5.8, -8)], (0, 0, -1), .16))
        T.append(tag(net(tube(spline(np.array(J), 22), .36, 4, M["cuirn"]), 26), "head"))      # jugulaire
    g = np.random.default_rng(67)
    K = []
    for i in range(26):                                                            # nuque et tempes
        a = np.radians(g.uniform(74, 180)) * g.choice((-1, 1))
        z = np.interp(abs(np.degrees(a)), TB, ZB) - g.uniform(.2, 2.4)
        q = enroule(v, v.nu, e(0, .5, 0), e(0, .5, 10), np.array([[a]]), np.array([[z / 10]]), .9, 24, 0)[0, 0]
        n = unit(A3(q[0] - E0[0], q[1] - E0[1] - .5, 0))
        K.append((q, n * .35 + A3(0, 0, -1), g.uniform(3.4, 6.2) * (1.15 if abs(a) > 2 else .8), g.uniform(.85, 1.15), .52))
    for x in (-4.6, -2.8, 2.2, 4.0, 5.6):                                          # front
        q = enroule(v, v.nu, e(0, .5, 0), e(0, .5, 10), np.array([[math.radians(x * 9)]]), np.array([[.70]]), .5, 24, 0)[0, 0]
        K.append((q, A3(x * .06, -.45, -1), g.uniform(2.2, 3.4), .72, .44))
    T += boucles_(K, 3)
    return T


def cimier_():
    """Eventail de lanieres de cuir, d'une tempe a l'autre : le soleil a moitie couche."""
    c, L = E0 + A3(0, 3.6, 5.4), []
    for rg, (n, r0, r1, dy, m_, w) in enumerate(((13, 9.4, 21.5, 1.0, "cimier", 2.5), (12, 9.6, 16.6, -.7, "cimier2", 2.2))):
        for i in range(n):
            a = np.radians(8 + 164 * (i + (0 if rg == 0 else .5)) / (n - 1 + rg))
            d, t = A3(math.cos(a), 0, math.sin(a)), A3(-math.sin(a), 0, math.cos(a))
            l = (r1 - r0) * (.62 + .38 * math.sin(a)) * (1.0 if i % 2 == 0 else .90)

            def f(u, v_, d=d, t=t, l=l, a=a, dy=dy, w=w, r0=r0):
                u, v_ = np.asarray(u), np.asarray(v_)
                b = w * np.interp(v_, [0, .5, .82, 1], [.62, 1.0, .92, .12])
                P = c + d * (r0 + l * v_)[..., None] + t * ((u * 2 - 1) * b)[..., None] + A3(0, 1, 0) * (dy + 2.6 * v_ ** 2 + .5 * (u * 2 - 1) ** 2)[..., None]
                return P[..., 0], P[..., 1], P[..., 2]
            L.append(ecaille(f, m_, "cuirn" if rg == 0 else None, tuple(c + (0, 40, 0)), 3, 5, ep=.45, bord=.35, t="head"))
        if rg == 0:
            for i in range(0, n, 2):                                               # clou au pied d'une laniere sur deux
                a = np.radians(8 + 164 * i / (n - 1))
                L.append(tag(net(H.blob(tuple(c + A3(math.cos(a) * 11.0, 2.0, math.sin(a) * 11.0)), (.7, .6, .7), "or_", sub=1), 20), "head"))
    for y, r, m_ in ((-1.6, 10.6, "bronze"), (2.0, 10.4, "bronze2")):                 # arceaux
        L.append(tag(net(tube([c + A3(math.cos(a) * r, y, math.sin(a) * r) for a in np.linspace(.02, PI - .02, 26)], 1.05, 7, M[m_]), 24), "head"))
    return L


# ------------------------------------------------------------------ Corps
def champion67():
    reset()
    rig("Manny")
    matieres_()
    bd.PLANS.clear()
    bd.PLANS.update(sirwal=9.0, bronze=11.0, cuir_=9.0)
    o = []
    k = Chair(o, "homme", {"chest": 1.13, "clav": 1.15, "spine": 1.05, "pelvis": 1.00, "neck": 1.16, "upper": 1.20, "fore": 1.18, "mi": 1.12, "hand": 1.06, "thigh": 1.06, "shin": 1.08})
    carrure(k, 2.6, 1.02)
    v, T = tete4(k, TEINT, dict(nez=(0, -1.05, -.45), racine=(-.02, -.60, .25), base_nez=(0, -.35, -.35), aile=(.02, -.10, -.15), menton=(0, .05, -.85), menton2=(.05, .05, -.80), angle=(.25, .20, -.35), pommette=(.45, -.45, .35), joue=(-.55, .20, -.10), arcade=(.10, -.50, -.15), front=(0, .35, .3), tempe=(-.25, 0, 0), bouche=(.10, .10, -.30), levre=(0, -.10, -.30), coin_ext=(.12, .05, .16)), 13000, 1.02,
                 iris=(.480, .230, .050), sourcil=NOIR_ * 1.2, levres=(.270, .105, .080), poil=NOIR_ * 1.4, barbe=.72, fronce=.32, epais=1.25, regard=(0, .02),
                 marques=[([(4.6, -1.6), (5.6, -3.4), (5.4, -5.0)], [.02, .10, .02], (.50, .26, .17), .85, False), ([(1.75, -2.9), (2.8, -4.7), (3.2, -6.3)], [.02, .08, .02], (.170, .075, .045), .6, True),
                          ([(-2.6, -1.35), (-3.5, -1.65), (-4.6, -1.3)], [.10, .15, .05], (.90, .46, .10), .9, False), ([(2.6, -1.35), (3.5, -1.65), (4.6, -1.3)], [.10, .15, .05], (.90, .46, .10), .9, False)])
    T += coiffe_(v)
    o += cimier_()
    log("tete")
    tv, D = k.vt, k.T
    dos = lambda P, e=1.6: tv.onto(D, P, (0, 1, 0), e)
    av = lambda P, e=1.6: tv.onto(D, P, (0, -1, 0), e)
    # Peau : gorge, bras droit nu, mains
    col_ = lambda p, m=0.0: (p[:, 2] < 150 - m) & (p[:, 0] > -16.5 + m)
    o.append(chairm_(k, TRONC, lambda p: (p[:, 2] > 122) & ~col_(p, 1.6), TEINT, "auto", .5, nom="gorge"))
    o.append(chairm_(k, BRAS + AVANT, None, TEINT, "auto", .45, nom="bras"))
    for c_, t in ((1, "hand_l"), (-1, "hand_r")):
        o.append(chairm_(k, MAIN, lambda p, c_=c_: p[:, 0] * c_ > 0, TEINT, t, .55, nom="main"))
    q = chairm_(k, TRONC, lambda p: (p[:, 2] > 88) & (p[:, 2] < 150) & (p[:, 0] > -20), TEINT, "auto", .42, "lin", "tunique", 1.0)
    h = coupe_plan(q, (-16.6, 0, 140), (-1, 0, .10), .62, "petrole2", lambda P: P[:, 2] > 118)
    o += [repere_etoffe(q), h]                                                     # emmanchure nette, ourlee
    anneau_membre(k, k.vb, k.A, k.b, k.a, .955, 1.5, 1.2, "petrole2", "or_", .7, .3, "upperarm_l", "r", 26)      # ourlet de l'emmanchure
    armure_(o, k, tv, D, av, dos)
    hanches_(o, k, tv, D, av)
    bras_(o, k)
    jambes(o, k)
    cape_(o, k)
    o += [to_hand(q, -1) for q in incline(lance_(), (-.25, .13, .95))]
    pose_bouclier(o, k)
    log("corps")
    return o, T


def armure_(o, k, tv, D, av, dos):
    """Demi-cuirasse a gauche, devant et derriere : un soleil au ras de la ceinture, ses rayons montent vers l'epaule."""
    def soleil(G, sens):
        """Rayons et disque poses en relief sur la plaque : u, w dans le repere de la grille."""
        def P(r, a, e):
            u, w = np.clip((.10 if sens > 0 else .90) + sens * math.cos(a) * r / 1.35, .03, .97), np.clip(1.0 - math.sin(a) * r, .04, .985)
            p = bil(G, np.array([[u]]), np.array([[w]]))[0, 0]
            return p + unit(A3(p[0], p[1] + 1, 0)) * e
        for i, a in enumerate(np.linspace(.06, 1.62, 9)):
            l = min((1.10, .86)[i % 2], .80 / max(math.sin(a), .1), 1.12 / max(math.cos(a), .1))
            o.append(tag(net(tube([P(r, a, 1.0) for r in np.linspace(.33, l, 6)], [1.1, 1.4, 1.3, 1.0, .65, .06], 5, M["or_" if i % 2 == 0 else "bronze2"]), 24), "chest"))
        o.append(tag(net(tube([P(.275, a, 1.0) for a in np.linspace(-.02, 1.75, 14)], .62, 5, M["or_"]), 26), "chest"))
        D_ = np.array([[P(r, a, 1.1 + 1.2 * math.sqrt(1 - (r / .235) ** 2)) for a in np.linspace(-.02, 1.75, 9)] for r in np.linspace(.01, .23, 4)])
        o.append(tag(coque(D_, "bronze2", None, (0, 0, 118), .5, .1, .05, .05, -.2, 8, 3, False, (0, 0, 0, 0), angle=26), "chest"))
    zt = lambda a: 143.5 - 5.0 * np.exp(-((a - .05) / .40) ** 2) - 17.0 * sstep(.72, 1.42, a)
    q, G = tronc(k, D, -.52, 1.50, zt, 105.0, "bronze", "or_", 3.3, 0, 21, 11, (1, 1, 1, 1), 1.0, 1.1, (.8, .3))
    o.append(fixe(q))
    soleil(G, 1)
    zt = lambda a: 142.0 - 14.0 * sstep(PI - .72, PI - 1.42, a)
    q, G2 = tronc(k, D, PI - 1.50, PI + .52, zt, 105.0, "bronze", "or_", 2.5, 0, 21, 11, (1, 1, 1, 1), 1.0, 1.1, (.8, .3))
    o.append(fixe(q))
    # Cote droit : cuir lace, sangles qui tiennent la cuirasse
    q, _ = tronc(k, D, -PI + .35, -.35, lambda a: 122.5 - 3.0 * np.sin((a + PI) * 2) - 4.5 * np.exp(-((a + PI / 2) / .55) ** 2), 102.0, "cuir_", "cuirn", 1.5, 0, 35, 9, (1, 1, 1, 1), .8, .7, (.7, .25))
    o.append(q)
    tour_ = lambda z: [enroule(tv, D, (0, -1, 70), (0, -1, 170), np.array([[a]]), np.array([[(z - 70) / 100]]), 2.6, 34, 0)[0, 0] for a in np.linspace(-.40, -PI + .40, 15)]
    bas_ = [math.hypot(p[0], p[1] + 1) for p in tour_(105.6)]
    for z in (116.0, 110.8, 105.6):
        Q = []
        for p, r in zip(tour_(z), bas_):                                           # sous l'aisselle, la sangle ne suit pas le bras
            e = min(1.0, r * (1 + .010 * (z - 105.6)) / math.hypot(p[0], p[1] + 1))
            Q.append(A3(p[0] * e, (p[1] + 1) * e - 1, p[2]))
        o.append(ruban(Q, 1.25, "cuirn", None, (0, 0, 1), "chest", 0, .5, .3, 24, dehors=(0, -1, z)))
        for i in (2, 11):
            n = unit(A3(Q[i][0], Q[i][1] + 1, 0))
            o += tags(boucle4(Q[i] + n * .5, n, np.cross((0, 0, 1), n), 1.7, 1.7, "or_", .32), "chest")
    # Baudrier du bras droit et medaillon
    P = np.concatenate([av([(-8.6, 0, 134.5), (-10.6, 0, 140.5)], 4.2), [(-14.6, -3.0, 151.2), (-13.6, 3.4, 151.4), (-12.8, 5.4, 147.6), (-12.4, 5.2, 143.0)]])      # bretelle droite
    o.append(ruban(P, 2.2, "cuir_", "or_", (1, 0, .15), "auto", 0, .7, .32, 26, dehors=(0, 0, 130)))
    p = av([(-9.0, 0, 136.0)], 5.0)[0]
    o += tags(boucle4(p, (-.2, -1, .1), (1, 0, 0), 3.0, 2.2, "or_", .5), "chest")
    # Epauliere gauche : trois lames, un croissant d'or
    f_, S, nn_ = epauliere_(k, "l", 4, 5.4, "bronze", "or_", "bronze2", 1.12, 8.0, -7.4, 2.0, 1.16, 1.0, .9, fil=(.6, .25))
    for i in range(4):
        for u_ in (.14, .86):
            p = f_(u_, -7.4 + i * 5.4 + 3.2, 2.2)
            k.membre(rivets([p], [p - (S - nn_ * 6)], .8, "or_")[0], "pad_l", "l")


def hanches_(o, k, tv, D, av):
    """Ceinturon, deux rangs de lanieres ferrees, jupe courte bleu petrole, gourde et sacs."""
    ond = lambda P: .24 * np.clip((98 - P[:, 2]) / 40, 0, 1) ** 1.4
    dh = dechire(30, 5, (.2, 1.6), 0)

    def jp(u, w):
        a = PI + (TAU - .02) * (u - .5)
        r = np.interp(w, [0, .3, 1], [17.4, 21.6, 27.2]) + 1.3 * pli(a * 9) * w
        return np.sin(a) * r, -1.4 - np.cos(a) * r * .87, 99 - (39 - dh(u)) * w
    o.append(fixe(pan(jp, "petrole2", "or_", 14, 75, .5, .9, (0, -1, 80), "skirt", ond, (0, 1, 0, 0), None, (.6, .25), 54, 8)))
    g = np.random.default_rng(4)
    for rg, (z0, h_, n, r0) in enumerate(((98.0, 28.0, 16, 19.4), (99.0, 17.0, 16, 20.6))):
        for i in range(n):
            a = (i + .5 * rg) * TAU / n
            l = h_ + g.uniform(-1.0, 1.0)

            def lan(u, w, a=a, z0=z0, l=l, r0=r0, n=n, rg=rg):
                x = u * 2 - 1
                b = a + x * (PI / n) * .92
                r = r0 + (4.4 if rg else 6.4) * w + .5 * (1 - x * x)
                return np.sin(b) * r, -1.0 - np.cos(b) * r * .86, z0 - l * w + 1.2 * x * x * (w > .8)
            m_ = ("cuir_", "petrole2")[(i + rg) % 2] if rg == 0 else "cuir_"
            o.append(ecaille(lan, m_, "cuirn" if rg else None, (0, -1, 80), 3, 4, ep=.6, bord=.4, t="skirt", wave=ond))
            if rg:                                                                 # ferret de bronze au bout, clou au milieu
                d = A3(math.sin(a), -math.cos(a), 0)
                R = r0 + 4.4 * .84 + 1.1
                p = A3(math.sin(a) * R, -1.0 - math.cos(a) * R * .86, z0 - l * .84)
                e = np.cross((0, 0, 1), d)
                q = poutre([p + (0, 0, 2.0), p - (0, 0, 2.6)], [2.5], [.42], "bronze", tuple(d), 5, 8, 2, 20)
                o += [tag(q, "skirt", ond), tag(net(H.blob(tuple(p + d * (-1.2) + (0, 0, 7.6)), (.75, .75, .75), "or_", sub=1), 20), "skirt", ond)]
    q, G = tronc(k, D, -PI, PI, 104.0, 97.0, "cuirn", "or_", 4.0, 0, 41, 4, (1, 1, 0, 0), .55, 1.1, None, "pelvis")
    o.append(q)
    p = av([(0, 0, 100.4)], 5.6)[0]                                                # boucle : soleil couche
    o += tags([tour([(.1, 1.5), (3.8, 1.4), (4.6, .8), (4.6, 0), (.1, 0)][::-1], "bronze", "y", p, 16)], "pelvis")
    o += tags([net(q, 22) for q in cabochon(tuple(p + (0, -1.2, 0)), 2.1, 2.1, "ambre", "or_", (0, -1, 0), 1.2, 14, .6)], "pelvis")
    for i in range(8):
        a = i * TAU / 8 + .39
        o.append(tag(net(pointe([p + A3(math.cos(a) * 4.0, -.2, math.sin(a) * 4.0), p + A3(math.cos(a) * 6.6, .2, math.sin(a) * 6.6)], 1.0, .06, "or_", 3, 4), 16), "pelvis"))
    # Gourde a droite, sac de dattes et rouleau de tapis derriere
    c = A3(-22.4, -1.0, 90.0)
    o += tags([net(lathe([(.1, -8.0), (3.4, -7.4), (5.0, -4.2), (4.4, -.6), (2.6, 1.4), (3.0, 3.4), (2.4, 5.4), (1.3, 6.6), (1.3, 8.4), (.1, 8.6)], 12, M["raye"], "gourde"), 24)], "pelvis")
    q = o[-1]
    setV(q, getV(q) + c)
    for z, r in ((1.4, 2.9), (-4.2, 5.2)):
        o.append(tag(anneau_(c + (0, 0, z), (1, 0, 0), (0, 1, 0), r, .45, "cuirn", 15, 5), "pelvis"))
    o.append(tag(net(tube([c + (.5, 0, 1.6), c + (3.4, -.6, 6.0), c + (4.0, -.4, 9.4)], .5, 5, M["cuirn"]), 24), "pelvis"))
    o += [q if "skin" in q.data.color_attributes else tag(q, "pelvis") for q in poche_((19.0, 8.0, 93.0), 4.4, 2.8, 5.2, "cuir_", "cuirn", "or_")]


def bras_(o, k):
    """Manche courte bleu petrole a gauche, brassard ; canon de bronze a droite ; bandes aux poignets."""
    manche_(k, "petrole2", "l", ((.46, .8, 1.0), (2.2, 2.1, 1.6)), (.46, 1.0), 5, "or_", 5, .9, ((.62, .10, 50, .9),), dome=.75, m=32, n=16, nv=11, cotes=(1, 0))
    for t in (.44, .56):
        anneau_membre(k, k.vb, k.A, k.b, k.a, t, 1.4, 1.0, "bronze" if t < .5 else "cuirn", "or_", .7, .35, "upperarm_l", "r", 24)
    lames_bras(k, "bronze", "or_", .14, .86, 3, .9, 2.1, bord=.55, pt=1.6)
    for t in (.24, .62):
        anneau_membre(k, k.vb, k.A, k.c, k.b, t, .9, .8, "cuirn", None, .6, .3, "lowerarm_l", "lr", 20)
    for q in bandage(k.vb, k.A, k.c, k.b, -.02, .14, 2, 1.4, "lin", .45, 4):
        k.membre(q, "lowerarm_l", "lr")


def jambes(o, k):
    """Sirwal de toile serre sous le genou, bottes de cuir lacees, greves de bronze ; genou droit sangle."""
    jambe_(k, "sirwal", ((-.02, .10, .45, .80, 1.0), (1.2, 1.7, 1.6, 1.7, 1.4)), fronce=((.05, .08, 50, 1.2), (.5, .1, 40, .6), (.85, .08, 40, .7)), plis=6, creux=1.1)
    F = chausse(k, "cuir_", "sombre", 38, 1.0, 1.06)
    tibia_(k, "sirwal", (.74, 1.04), ((.74, .82, .92, 1.04), (1.0, 2.6, 2.8, 1.7)), fronce=((.80, .06, 60, .9),))
    for a in (1.75, -1.6):
        couture_jambe(k, k.L, a, "fil", 3.9, 48, 80)
    piece_jambe(k, k.L, 56, 70, 2.4, 3.8, "cuir_", "cuirn", 4.0, "l", "thigh_l", a="g", b="h", bombe=.3)
    piece_jambe(k, k.L, 58, 71, 2.5, 3.9, "lin", "cuirn", 4.0, "r", "thigh_l", a="g", b="h", bombe=.3)
    jambiere(k, F, "bronze", "or_", 11, 42, 1.45, 1.8, 1.5, 6.0, .85, fil=(.6, .25))
    c = k.g[0]                                                                     # soleil couche sur chaque greve
    su = lambda x, z, e: k.vj.onto(F, [(k.p[0] + (c - k.p[0]) * (z - k.p[2]) / (k.g[2] - k.p[2]) + x, 0, z)], (0, -1, 0), e)[0]
    for i, (x0, x1, l) in enumerate(((-1.6, -3.2, 9), (-.8, -1.7, 14), (0, 0, 19), (.8, 1.7, 14), (1.6, 3.2, 9))):
        k.membre(net(tube([su(x0 + (x1 - x0) * q, 34.5 - l * q, 3.6) for q in np.linspace(0, 1, 5)], [.62, .85, .78, .5, .06], 5, M["or_" if i % 2 == 0 else "bronze2"]), 24), "calf_l")
    for q in cabochon(tuple(su(0, 36.6, 3.6)), 2.0, 2.0, "ambre", "or_", (0, -1, .1), 1.2, 14, .7):
        k.membre(net(q, 22), "calf_l")
    for z0, z1 in ((13, 22), (21, 31), (30, 38)):                                  # molletiere lacee
        piece_jambe(k, F, z0, z1, 1.75, 4.53, "cuirn" if z0 == 21 else "cuir_", "or_" if z0 == 30 else "cuirn", 1.2, "lr", "calf_l", 9, 4, .6, .4, bombe=.4)
    sangles_nettes(k, F, (16, 33), "cuirn", "or_", 1.0)
    semelle(k, F, "sombre", 2.4)
    bout(k, F, "bronze", 13.0, 900)


def cape_(o, k):
    """Cape courte agrafee a gauche, brodee d'un soleil sur les dunes ; col roule."""
    lob = lambda u: 5.0 * np.asarray(u) + 1.6 * np.abs(np.sin(np.asarray(u) * PI * 7)) ** .8
    o.append(fixe(cape3("petrole", "or_", 150.0, 64, 17.5, 31, 17.6, 33, 3.0, 1.35, 3, lambda u: -lob(u), "raye", 1.1, None, 7, nu=46, nv=14)))
    o += echarpe(((149.6, 13.0, 3.0, 2.2), (153.0, 11.4, 2.4, 0.2)), "petrole", 6)
    for s in (1, -1):
        c = A3(s * 13.4, -11.5, 146.2)
        o += tags([net(q, 22) for q in cabochon(tuple(c), 2.0, 2.0, "ambre" if s > 0 else "bronze", "or_", (s * .3, -1, .3), 1.2, 14, .6)], "chest")


def pose_bouclier(o, k):
    """Sangle a l'avant-bras gauche, tourne vers le dehors : il ne cache pas le torse."""
    d = unit(k.b - k.c)
    n = A3(.80, -.60, .10)
    n = unit(n - d * (n @ d))                                                      # parallele a l'avant-bras : la main reste derriere
    u = unit(A3(.10, .0, 1) - n * (A3(.10, 0, 1) @ n))
    w = np.cross(u, n)
    c = k.b * .40 + k.c * .60 + n * 11.0
    for q in bouclier_():
        P = getV(q)
        setV(q, c + P[:, :1] * w + P[:, 1:2] * u + P[:, 2:3] * n)
        k.membre(q, "lowerarm_l", "l")


if __name__ == "__main__":
    recule(1.05, 5)
    principal2(globals())
