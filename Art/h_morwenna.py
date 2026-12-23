"""Morwenna, la Reine des Corneilles : dame en deuil du Val d'Orsombre, corset d'os, col de plumes et corneille sur l'epaule (voir CHAMPIONS_60.md, 31).

Lancer : pool.ps1 'h_morwenna:croquis31' | 'h_morwenna:champion31' | 'h_morwenna:arme31'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from lot30 import *
import h_corvan
from h_corvan import sur_grille

brancher(sys.modules[__name__])
_coque = bd._coque

TEINT = (.690, .560, .500)
NOIR, BLANC = A3(.040, .040, .050), A3(.640, .640, .640)
NUIT, SAPIN, REFLET = A3(.020, .025, .034), A3(.012, .066, .054), A3(.040, .215, .150)
VERT = (.05, .95, .20)
F_ = (0, -1, 0)


_plume = h_corvan.plume


def plume(c, d, haut, L, w, courbe=.12, c0=NUIT, c1=SAPIN, n=8, accroc=0, seed=0, creux=.16, larg=(.26, .74, .98, 1.0, .82, .50, .04), mat="crin", lueur=0.0):
    """Plume de corneille : bout arrondi, barbes ouvertes, tige claire, pointe a reflet vert."""
    o = _plume(c, d, haut, L, w, courbe, c0, c1, n, max(accroc, 1 if L > 9 else 0) + (seed % 3 == 0), seed, creux, larg, mat, lueur)
    C = np.empty(len(o.data.vertices) * 4, np.float32)
    a = o.data.color_attributes["peint"].data
    a.foreach_get("color", C)
    C = C.reshape(-1, 4)
    t = np.linspace(0, 1, len(C) // 4)[:, None]
    C[1::4, :3] = np.asarray(c0) * 1.6 + A3(.050, .062, .066) * (1 - .55 * t)
    a.foreach_set("color", C.ravel())
    return o


h_corvan.plume = plume


# ------------------------------------------------------------------ Matieres
def matieres_():
    matieres()
    mk("bois_n", (.062, .050, .058), .42, .0, lo=.45, hi=2.0, edge=2.6, scale=.16, ao=5, bump=.12, cavity=.95)
    mk("os_a", (.560, .485, .365), .46, .0, lo=.52, hi=1.30, edge=1.3, scale=.14, ao=6, bump=.06, cavity=1.0)
    acier_("argent_n", (.235, .270, .265), rough=.30, lo=.5, hi=1.8)
    braise_("vert_a", (.03, .88, .13))
    braise_("vert_b", (.42, 1.0, .46))
    M["bois_n"].diffuse_color, M["os_a"].diffuse_color, M["argent_n"].diffuse_color, M["vert_a"].diffuse_color, M["vert_b"].diffuse_color = (.075, .062, .075, 1), (.62, .55, .42, 1), (.32, .36, .35, 1), (.1, .95, .45, 1), (.65, 1, .78, 1)


def plumes_motif(res=512):
    """Motif : plumes tombantes, aretes et barbes."""
    x, y, aa = toile_(res, 2.0)
    A = np.zeros_like(x)
    for cx, cy, a in ((.5, .5, .35), (1.5, 1.5, -.35), (1.5, .45, .9), (.5, 1.55, -.9)):
        X_, Y_ = x - cx, y - cy
        u, w = X_ * math.sin(a) + Y_ * math.cos(a), X_ * math.cos(a) - Y_ * math.sin(a)
        t = (u + .42) / .84
        W = .15 * np.sin(np.clip(t, 0, 1) ** .7 * PI) ** .7
        barbes = np.clip(.5 + np.sin((u * 1.0 - np.abs(w) * 1.5) * TAU * 13) * .9, 0, 1)
        m = np.clip((W - np.abs(w)) / aa + .5, 0, 1) * (t > 0) * (t < 1)
        A = np.maximum(A, m * np.where(np.abs(w) < .014, 1, barbes * .85))
        A = np.maximum(A, np.clip((.011 - np.abs(w)) / aa + .5, 0, 1) * (t > -.18) * (t < 1))
    motif("plumes", A)


def noir_vert(g, k=.5):
    return SAPIN * g.uniform(.6, 1.2) if g.random() < k else NUIT * g.uniform(1.4, 2.6)


# ------------------------------------------------------------------ Le crane d'oiseau
def crane_oiseau(c, f, h, s=1.0, mat="os_a", oeil="vert_a", ouv=.30, faces=4200, fin=.30):
    """Crane de corneille : boite ronde, orbites vides ou luit une braise, bec entrouvert. f = vers le bec, h = vers le haut."""
    c, f = np.asarray(c, float), unit(f)
    h = unit(np.asarray(h, float) - f * (np.asarray(h, float) @ f))
    x_ = np.cross(f, h)
    v = Vol((-8, -10, -9), (8, 30, 9), fin)
    w = v.new()
    w.add(ell((0, 0, .6), (5.3, 6.6, 5.2)))
    w.add(limb([(0, 2, .2), (0, 6.5, -.1), (0, 9.5, .1)], [4.6, 3.7, 3.0]), 1.6)
    w.add(limb([(0, 7, .5), (0, 13, 1.0), (0, 20, -.4), (0, 25.6, -3.6), (0, 27.4, -6.4)], [3.1, 2.6, 1.9, 1.0, .12]), .8)
    w.add(mir(limb([(2.6, 6.6, 3.2), (4.9, 4.0, 3.5), (5.6, .2, 2.4)], [.7, 1.05, .6])), .8)          # arcades
    w.add(mir(limb([(4.4, 5.8, -2.6), (5.0, 1.5, -3.0), (4.4, -2.2, -2.2)], [.55, .75, .9])), .6)      # pommettes
    w.sub(mir(ell((4.9, 3.0, .4), (2.9, 3.1, 2.7))), .5)
    w.sub(mir(limb([(1.9, 9.6, 1.5), (1.5, 13.4, 1.7)], [.85, .25])), .3)
    w.sub(limb([(0, -8, 5.6), (0, 0, 6.2), (0, 6, 4.2)], [.10, .32, .10]), .4)
    pl = -1.7 - .0052 * np.clip(v.Y - 8, 0, 30) ** 2
    L = [tailler(v.mesh(smax(w.D, B(v, np.where(v.Y > 3, pl - v.Z, -9.0)), .25).astype(np.float32), M[mat], faces), 2.2, .55)]
    w = v.new()                                                                     # mandibule
    w.add(mir(limb([(3.6, .5, -4.0), (2.2, 8, -3.8), (.5, 16, -3.6)], [.9, 1.0, .9])))
    w.add(limb([(0, 13.5, -3.6), (0, 18, -3.9), (0, 23.2, -5.6)], [1.5, 1.2, .12]), .8)
    q = v.mesh(w.D, M[mat], 1000)
    P = getV(q)
    a = -ouv
    P[:, 1:] = np.stack([P[:, 1] * math.cos(a) - (P[:, 2] + 3) * math.sin(a), P[:, 1] * math.sin(a) + (P[:, 2] + 3) * math.cos(a) - 3], 1)
    setV(q, P)
    L.append(tailler(q, 2.0, .5))
    for sx in (1, -1):
        L += [net(H.blob((sx * 3.1, 3.0, .4), (1.9, 2.0, 1.8), "sombre", sub=2), 0), net(H.blob((sx * 4.5, 3.4, .4), (1.05, 1.15, 1.15), oeil, sub=2), 0)]
        for K, r in (([(sx * 2.0, 7.4, 3.3), (sx * 3.4, 1.0, 5.0), (sx * 2.4, -4.6, 4.6)], .16), ([(sx * 2.5, 9.6, -.8), (sx * 2.0, 15, -.6), (sx * 1.2, 21, -1.6)], .15)):
            Q_ = np.array(spline(K, 12))                                            # gravures qui luisent
            L.append(net(tube(Q_, r * 1.6, 5, M[oeil]), 0))
    for q in L:
        P = getV(q) * s
        setV(q, c + P[:, :1] * x_ + P[:, 1:2] * f + P[:, 2:] * h)
    return L


# ------------------------------------------------------------------ L'arme
def sceptre():
    """Baton d'aubepine noire : un crane de corneille y tient une ame dans son bec."""
    g = np.random.default_rng(6)
    L = []
    z = np.linspace(-64, 46, 30)
    P = np.stack([.55 * np.sin(z * .09 + 1), .75 * np.sin(z * .075), z], 1)
    R = np.interp(z, [-64, -58, -20, 12, 34, 46], [1.1, 1.8, 1.75, 1.75, 2.3, 3.3]) * (1 + .10 * np.sin(z * .55))
    L.append(tailler(net(tube(P, R, 8, M["bois_n"]), 18), 2.6, .5))
    a = np.linspace(0, TAU * 2.2, 40)                                                # rameau qui s'enroule
    zz = np.linspace(13, 44, 40)
    L.append(net(tube(np.stack([np.cos(a) * 2.6 + .3, np.sin(a) * 2.6, zz], 1), np.interp(zz, [13, 20, 44], [.2, .85, .7]), 6, M["bois_n"]), 22))
    a = np.linspace(0, TAU * 1.6, 28)
    zz = np.linspace(-52, -14, 28)
    L.append(net(tube(np.stack([np.cos(a) * 2.1, np.sin(a) * 2.1, zz], 1), .34, 5, M["vert_a"]), 0))
    poignee(L, -9.5, 9.5, 1.95, "cuirb" if "cuirb" in M else "cuir", "argent_n", 1.5, .95)
    bagues(L, [(-11, 1.5, 2.9), (11, 1.5, 2.9), (-56, 1.3, 2.7)], "argent_n")
    # Talon : serre d'oiseau refermee sur une pierre
    L.append(net(H.blob((0, 0, -70.5), (3.2, 3.2, 3.4), "vert_a", sub=3), 0))
    for i in range(4):
        b = i * TAU / 4 + .4
        d = A3(math.cos(b), math.sin(b), 0)
        L.append(net(pointe([d * 1.0 + (0, 0, -62), d * 4.0 + (0, 0, -66), d * 4.2 + (0, 0, -71.5), d * 1.6 + (0, 0, -78)], 1.15, .08, "os_a" if i % 2 else "argent_n", 11, 6, None, [.9, 1.05, .8, .05]), 18))
    # Tete : le crane, sa collerette, l'ame
    c = A3(0, -2.0, 55.0)
    f, h = unit(A3(0, 1, -.16)), A3(0, .16, 1)
    L += crane_oiseau(c, f, h, 1.18, ouv=.34)
    am = c + f * 21.5 + h * -4.6
    L += [net(H.blob(tuple(am), (3.5, 3.5, 3.5), "vert_b", sub=3), 0)]
    for i in range(3):                                                              # volutes de l'ame
        t = np.linspace(0, 1, 16)
        b = t * 2.6 + i * TAU / 3
        L.append(net(tube(np.stack([am[0] + np.cos(b) * (3.7 - 1.2 * t), am[1] + np.sin(b) * (3.7 - 1.2 * t) + 3.5 * t ** 2, am[2] - 1.0 + 9 * t], 1), np.interp(t, [0, .3, 1], [.1, .75, .04]), 5, M["vert_a"]), 0))
    # Trois cornes de bois noir, bordees de clair, qui s'ouvrent derriere le crane
    for K, w, e in (([(0, -3, 44), (0, -12, 52), (0, -16, 66), (0, -11, 82), (0, -14, 96)], 2.7, 2.2), ([(0, -1, 60), (0, -5, 72), (0, -1, 84), (0, 5, 94)], 2.1, 1.8), ([(0, 1, 42), (0, 10, 39), (0, 17, 42), (0, 19, 49)], 1.9, 1.7)):
        W = [(0, w), (.35, w * .9), (.7, w * .55), (1, 0)]
        L += tranche(K, W, W, [(0, e), (.6, e * .7), (1, .1)], [(-1, .06, "tranchant"), (-.55, .75, "bois_n"), (0, 1.0, "bois_n"), (.55, .75, "os_a"), (1, .06, None)], 26, angle=18)
    for s in (1, -1):                                                               # epines de cote
        for K, w in (([(s * 2, -3, 46), (s * 9, -7, 54), (s * 11, -9, 66), (s * 8, -8, 78)], 1.5), ([(s * 2, 0, 40), (s * 7, 1, 44), (s * 9.5, 2, 52)], 1.1)):
            L.append(net(pointe(K, w, .06, "bois_n", 14, 6, None, [1, .95, .6, .04]), 18))
    for i in range(11):                                                             # collerette de plumes sous le crane
        b = i * TAU / 11
        d = A3(math.cos(b), math.sin(b), 0)
        L.append(plume(d * 2.6 + (0, 0, 44.5), d * .55 + A3(0, 0, -1), d, 15 + 3 * math.sin(i * 2.3), 2.3, .10, NUIT * 1.4, noir_vert(g, .6), 7, 1, i))
    for i in range(7):                                                              # et derriere, en eventail
        b = -.95 + 1.9 * i / 6
        d = unit(A3(math.sin(b), -.55, .75 * math.cos(b)))
        L.append(plume(c + d * 4 + (0, -3, 0), d, (0, -1, .2), 24 - 5 * abs(b), 2.9, .10, NUIT * 1.4, SAPIN * 1.1 if i % 2 else REFLET * .55, 8, 1, 30 + i))
    bagues(L, [(41.5, 1.8, 4.0)], "argent_n")
    return L


arme_seule = sceptre


# ------------------------------------------------------------------ La corneille
def corneille(S, tour_=0.0, s=1.0):
    """Corneille vivante posee en S (sous ses pattes), aile du dehors entrouverte."""
    g = np.random.default_rng(12)
    v = Vol((-9, -17, -2), (9, 14, 20), .24)
    w = v.new()
    w.add(limb([(0, -4.5, 11.0), (0, -.5, 8.0), (0, 5.5, 4.8), (0, 9.5, 3.4)], [3.9, 4.7, 3.4, 1.4]))
    w.add(limb([(0, -4.6, 11.5), (.3, -6.8, 14.4)], [3.6, 3.1]), 1.6)
    w.add(ell((.5, -7.8, 15.4), (2.9, 3.5, 2.8)), 1.0)
    w.add(limb([(.6, -10, 15.2), (.8, -11.6, 15.0)], [2.0, 1.5]), .8)
    w.add(mir(limb([(1.7, -1.5, 5.0), (1.9, -1.2, 2.8)], [1.7, .8])), 1.0)
    o = v.mesh(w.D, M["crin"], 2200)
    P = getV(o)
    C = melange(np.tile(NUIT * 1.5, (len(P), 1)), SAPIN * 1.0, sstep(6, 14, P[:, 2]) * .55)
    L = [reteint(tailler(o, 1.6, .6, 18, 2), C)]
    b = A3(.7, -11.0, 15.2)                                                          # bec
    L.append(tailler(net(tube([b, b + (.15, -2.4, .1), b + (.3, -5.0, -.6), b + (.4, -6.9, -2.2)], [1.45, 1.35, .85, .08], 7, M["bec"]), 22), 1.4, .3))
    L.append(net(tube([b + (0, 0, -1.0), b + (.15, -2.6, -1.35), b + (.3, -5.0, -2.1)], [1.0, .8, .08], 6, M["bec"]), 22))
    for sx in (1, -1):
        p = A3(.5 + sx * 2.35, -9.4, 16.0)
        L += [net(H.blob(tuple(p), (.85, .95, .95), "lueur", sub=2), 0), net(H.blob(tuple(p + (sx * .55, -.42, .05)), (.42, .42, .42), "sombre", sub=1), 0)]
    PL = lambda *a_, **kw: L.append(plume(*a_, **kw))
    for i in range(7):                                                              # queue
        a = (i - 3) * .14
        PL(A3(a * 3, 8.0, 4.6 + .15 * (3 - abs(i - 3))), (a, 1, -.42), (0, .3, 1), 15.5 - .7 * abs(i - 3), 1.55, .04, NUIT * 1.3, SAPIN * 1.3 if i % 2 else REFLET * .6, 7, 0, i)
    for r, (y0, z0, n, l) in enumerate(((-4.6, 13.6, 10, 5.0), (-4.6, 11.4, 11, 5.4), (-3.2, 9.0, 10, 5.2))):   # gorge et manteau
        for i in range(n):
            a = -2.4 + 4.8 * i / (n - 1)
            d = A3(math.sin(a), -math.cos(a), 0)
            PL(A3(0, y0 + 1, z0) + d * (3.0 + .55 * r), d * .30 + A3(0, .35, -1), d, l, 1.35, .12, NUIT * 1.5, noir_vert(g, .7), 5, 0, i)
    for r, (n, l, w_) in enumerate(((7, 17, 1.7), (7, 11, 1.6), (6, 7, 1.6))):           # aile droite, repliee
        for i in range(n):
            t = i / (n - 1)
            PL(A3(-3.7 - .30 * r, -3.0 + 2.4 * r * .4 + 1.8 * t, 11.6 - 4.2 * t + .25 * r), (-.10 + .12 * t, 1, -.30 - .10 * t), (-1, 0, .25), l * (1 - .28 * t), w_, .03, NUIT * 1.3, noir_vert(g, .6), 7, 0, i)
    e0_, e1_, e2_ = A3(3.6, -2.4, 11.6), A3(9.8, .6, 17.0), A3(14.6, 1.6, 21.2)           # aile gauche, ouverte
    L.append(reteint(net(tube([e0_, e1_, e2_], [1.7, 1.25, .5], 7, M["crin"]), 20), NUIT * 1.8))
    for i in range(10):                                                             # remiges
        t = i / 9
        p = e2_ + (e1_ - e2_) * min(1, t * 1.6) if t < .62 else e1_ + (e0_ - e1_) * (t - .62) / .38
        d = unit(A3(.86 - 1.0 * t, .62 + .25 * t, .62 - 1.55 * t))
        PL(p, d, (.25, -1, .25), 21.5 - 9.0 * t, 1.85, -.05, NUIT * 1.3, SAPIN * 1.35 if i % 3 else REFLET * .75, 8, int(i % 4 == 1), i)
    for i in range(9):                                                              # couvertures
        t = i / 8
        p = e2_ + (e1_ - e2_) * min(1, t * 1.6) if t < .62 else e1_ + (e0_ - e1_) * (t - .62) / .38
        d = unit(A3(.70 - .85 * t, .60 + .25 * t, .35 - 1.3 * t))
        PL(p + (.2, -.8, .2), d, (.25, -1, .25), 11.0 - 3.5 * t, 1.7, -.05, NUIT * 1.6, noir_vert(g, .8), 6, 0, i)
    for sx in (1, -1):                                                              # pattes
        a = A3(sx * 1.9, -1.2, 3.2)
        L.append(net(tube([a, a + (0, -.3, -3.0)], [.48, .42], 6, M["bec"]), 22))
        for dx, dy in ((-.45, -1), (0, -1.1), (.45, -1), (0, .9)):
            q = a + A3(0, -.3, -3.0)
            L.append(net(pointe([q, q + A3(dx * 1.6, dy * 1.6, .1), q + A3(dx * 2.6, dy * 2.9, -1.0)], .48, .05, "bec", 6, 5, None, [1, .9, .05]), 22))
    ca, sa = math.cos(tour_), math.sin(tour_)
    for q in L:
        P = getV(q) * s
        setV(q, np.asarray(S, float) + np.stack([P[:, 0] * ca - P[:, 1] * sa, P[:, 0] * sa + P[:, 1] * ca, P[:, 2]], 1))
    return L


# ------------------------------------------------------------------ La tete
def coiffure(v):
    """Cheveux noirs meches de blanc, tires vers un haut chignon qui se defait ; epingles d'os, couronne d'epines."""
    T = [tailler(crane_cheveux(v, NOIR * 1.1, 7.7, 2.0, -7.2, .55, 0, 6.5, gonfle=.35, pointe_=.7), 2.6, .8)]
    cap = v.nu - .75
    r = np.random.default_rng(8)
    b, e = unit(A3(0, .66, .75)), A3(1, 0, 0)
    f = np.cross(b, e)
    f = f if f[1] < 0 else -f

    def teinte(a):
        if abs(a - .62) < .20 or abs(a + .95) < .09 or r.random() < .10:               # large meche blanche a gauche
            return BLANC * r.uniform(.75, 1.05)
        return NOIR * r.uniform(1.0, 1.9)
    for rg in range(2):
        N = 28 - 4 * rg
        for i in range(N):
            a = TAU * (i + .5 * rg) / N
            am = math.atan2(math.sin(a), math.cos(a))
            th0 = math.radians(np.interp(abs(math.degrees(am)), [0, 45, 90, 135, 180], [92, 100, 111, 118, 118]) - 16 * rg)
            h = f * math.cos(a) + e * math.sin(a)
            q = sur_crane(v, cap, [tuple(b * math.cos(t) + h * math.sin(t)) for t in np.linspace(th0, .32, 6)], -.20 + .30 * rg, 1.1 + .5 * rg, n=8)
            c = teinte(am)
            T.append(meche4(q, 1.75 * r.uniform(.75, 1.25), c, c * r.uniform(1.2, 1.7), 9, (.06, .70, 1, .95, .6), ep=.46, vrille=r.uniform(-.3, .3)))
    c0 = E0 + A3(0, 1.7, 2.6) + b * 14.4
    q = H.blob(tuple(c0), (5.4, 5.4, 4.8), "crin", sub=3)
    T.append(net(reteint(q, NOIR * .8), 24))
    for rg, (r0, n, h0, h1, tw) in enumerate(((6.0, 10, -.55, .75, 1.7), (4.4, 7, .30, 1.0, 1.9))):
        for i in range(n):
            P = []
            k_ = r.uniform(.95, 1.25)
            for t in np.linspace(0, 1, 7):
                el, a = (h0 + (h1 - h0) * t) * PI / 2, TAU * i / n + tw * t + rg
                P.append(c0 + (e * math.cos(a) + f * math.sin(a)) * math.cos(el) * r0 * (1.02 + .22 * rg) * (1 + (k_ - 1) * math.sin(t * PI)) + b * math.sin(el) * (r0 * .95 + 1.3 * rg))
            c = BLANC * r.uniform(.7, 1) if i % 4 == 1 else NOIR * r.uniform(1.0, 2.0)
            T.append(meche4(P, 2.7 - .4 * rg, c, c * 1.5, 12, (.4, 1, 1.05, .85, .10), ep=.55, dehors=tuple(P[3] - c0)))
    for i in range(9):                                                              # le chignon se defait : meches qui sautent
        a = i * 2.4 + .5
        d = e * math.cos(a) + f * math.sin(a) * .8
        p = c0 + d * 4.6 + b * 2.5
        c = BLANC * .9 if i % 3 == 0 else NOIR * 1.7
        T.append(meche4([p, p + d * 3.2 + b * 2.6, p + d * 6.6 + b * 1.2, p + d * 8.0 + b * -2.8 - A3(0, 0, r.uniform(0, 4))], .95, c, c * 1.4, 9, (.5, 1, .9, .5, .03), ep=.5))
    for s, dx, l, w, bl in ((1, .3, 16, .72, 1), (1, 1.0, 12, .60, 0), (-1, .4, 12.5, .62, 0), (-1, 1.2, 8, .5, 1), (1, 1.8, 8.5, .5, 0)):    # meches le long du visage
        p = E0 + A3(s * (6.8 + dx * .3), -3.8 + dx * 1.6, 3.8)
        c = BLANC * .95 if bl else NOIR * 1.6
        T.append(meche4([p, p + (s * .9, -.5, -2.2), p + (s * .7, -1.1, -l * .42), p + (s * 1.7, -1.3, -l * .72), p + (s * .5, -2.2, -l)], w * .95, c, c * 1.3, 15, (.3, 1, 1, .7, .03), vrille=.9 * s))
    for ang, l, dy in ((-62, 25, .25), (-30, 21, -.10), (38, 22, -.1), (66, 26, .2)):       # epingles : os longs d'oiseau
        a = math.radians(ang)
        d = unit(e * math.sin(a) + (b * .86 + A3(0, .30 + dy, .55)) * math.cos(a))
        p0, p1 = c0 - d * 8.5, c0 + d * (l - 7)
        T.append(net(tube([p0, p0 + d * 4, c0, p1 - d * 2.2, p1], [.08, .34, .42, .36, .50], 6, M["argent_n"]), 24))
        if abs(ang) > 50:                                                           # une perle verte ou une plume au bout
            T += [net(H.blob(tuple(p1 + d * .8), (1.15, 1.15, 1.15), "vert_a", sub=2), 0), bague_(p1 - d * .4, [(.5, -.6), (1.0, -.4), (1.0, .2), (.5, .4), (.5, -.6)], "argent_n", 10, tuple(d))]
        else:
            for q_, l_ in ((-.30, 11), (0, 14), (.30, 11)):
                w = unit(np.cross(d, (0, 1, .2)))
                T.append(plume(p1 - d * 3, d + w * q_ + A3(0, .25, 0), (0, -1, .2), l_, 1.55, -.10, NUIT * 1.5, REFLET * .7 if q_ == 0 else SAPIN * 1.3, 7, 1, int(l_ + ang + 60)))
    # Couronne d'aubepine noire, griffes d'os
    P = np.array([sur_crane(v, v.nu, [(math.sin(a), -math.cos(a), .60 + .30 * (1 - math.cos(a)))] * 2, 1.0, 1.0, n=2)[0] for a in np.linspace(-1.95, 1.95, 25)])
    T.append(net(tube(P, .62 * np.interp(np.linspace(0, 1, 25), [0, .1, .9, 1], [.4, 1, 1, .4]), 6, M["bois_n"]), 20))
    T.append(net(tube(P + np.stack([0 * P[:, 0], -.3 * np.cos(np.linspace(0, 30, 25)), .75 + .45 * np.sin(np.linspace(0, 30, 25))], 1), .36, 5, M["argent_n"]), 22))
    for i, l in zip((2, 4, 6, 8, 10, 12, 14, 16, 18, 20, 22), (5, 9, 12.5, 9.5, 7, 10.5, 7, 9.5, 12.5, 9, 5)):
        p = P[i]
        d = unit((p - E0 - A3(0, 1.7, 0)) * (1, 1, 0))
        T.append(net(pointe([p, p + d * 1.6 + (0, 0, l * .30), p + d * 2.4 + (0, .3, l * .68), p + d * 1.2 + (0, .6, l)], .95, .05, "os_a" if i % 4 == 0 else "bois_n", 9, 6, None, [1, 1, .65, .04]), 18))
    d = unit(A3(0, -1, .35))
    T += cabochon(tuple(P[12] + d * .8), 1.25, 1.6, "vert_a", "argent_n", tuple(d), .8, 12, .4)
    return T


def tete(k):
    ri = tuple(np.array(TEINT) * (.55, .42, .44))
    v, T = tete4(k, TEINT, dict(menton=(0, -.30, .10), menton2=(-.75, -.2, .05), angle=(-.85, 0, .30), arcade=(0, -.15, -.05), racine=(-.05, -.20, 0), nez=(0, -.40, -.18), base_nez=(0, -.10, -.05), aile=(-.12, 0, 0), pommette=(.25, -.40, .30), joue=(-.45, .45, .10), bouche=(.05, 0, .15), levre=(0, -.18, .02), tempe=(-.25, .15, 0), coin_ext=(.15, 0, .20), oreille=(.10, 0, 0)), 13500, 1.02, retouche=vieux(.38),
                 iris=(.05, .62, .30), iris_g=None, sourcil=tuple(NOIR * 1.1), levres=(.150, .030, .055), fronce=.10, epais=.62, cils=True, fard=(.030, .105, .080), trait_=1.1, regard=(.08, -.10),
                 sourcils=[(1.25, 1.75), (2.6, 2.75), (4.2, 3.75), (5.5, 3.55), (6.6, 2.45)],
                 marques=traits_age(TEINT, .48, False) + [([(.50, 2.0), (.40, 3.0)], [.02, .06], ri, .45, True), ([(3.2, -1.0), (3.35, -2.6), (3.25, -4.6)], [.16, .10, .01], (.035, .10, .080), .75, True), ([(0, -8.35), (0, -9.6)], [.16, .03], (.035, .10, .080), .80, False)])
    T += [tag(q, "head") for q in coiffure(v)]
    for s in (1, -1):                                                               # pendants : griffes et larmes vertes
        p = e0(s * 7.9, 1.2, -4.9)
        T += [tag(q, "head") for q in [net(pointe([p, p + (s * .7, 0, -2.0), p + (s * .2, -.6, -5.4)], .55, .04, "os_a", 7, 5, None, [.8, 1, .04]), 18)] + cabochon(tuple(p + (s * .2, -.4, .1)), .7, .7, "vert_a", "argent_n", (s, -.6, 0), .4, 9, .25)]
    log("tete")
    return v, T


# ------------------------------------------------------------------ Le champion
def champion31():
    reset()
    rig("Quinn")
    plumes_motif()
    mats3(robe=S_((.017, .092, .062), lo=.45, hi=1.7), jupon=S_((.034, .042, .050), lo=.5, hi=1.9), doublure=S_((.020, .036, .038)), dentelle=S_((.050, .056, .066), lo=.5, hi=2.0), cuirb=CUIR_((.050, .044, .050)), botte=CUIR_((.040, .040, .048)),
          bec=((.050, .052, .064), dict(rough=.22, edge=2.4, lo=.5, hi=2.2)), lueur=GLOW_(VERT), eclat=GLOW_((1, 1, 1)))
    matieres_()
    brode("robe", "plumes", 15.0, (.080, .360, .235), (0, 64), .15, 1.0, 26.0)
    brode("jupon", "plumes", 8.0, (.085, .125, .125), (0, 26), .0, .8, 5.0)
    brode("dentelle", "asanoha", 3.4, (.135, .150, .160), None, .0, .8)
    brode("doublure", "ecailles", 4.5, (.030, .070, .062), None, .0, .6)
    M["robe"].diffuse_color = (.02, .13, .085, 1)
    bd.PLANS.clear()
    bd.PLANS.update(robe=6.5, jupon=6.5, dentelle=5.0)
    o = []
    k = Chair(o, "femme", {"chest": .92, "clav": .96, "spine": .88, "neck": .90, "upper": .90, "fore": .92, "mi": .93, "hand": 1.04, "thigh": .92, "shin": .94})
    v, T = tete(k)
    tv, D = k.vt, k.T
    g = np.random.default_rng(3)
    # Corsage de velours, guimpe de dentelle, haut col
    corsage(k, D, lambda a: 147.0 - 5.0 * np.exp(-(a / .42) ** 2), lambda a: 97.0 + 0 * a, "robe", "argent_n", .9, .5, .2, .2, None, .4, lisse=1.0)
    o.append(peau_torse(k, "dentelle", 141, 151, 11, 5, .45, .35))
    o.append(tag(col_montant(147.0, 155.8, 8.0, 6.6, "dentelle", "argent_n", 1.4, 0, h=lambda u: 1.0 * np.cos(TAU * u), doublure="dentelle", bord=.4), "neck"))
    p = tv.onto(D, [(0, 0, 148.6)], (0, -1, 0), 2.2)[0]
    o += [tag(q, "neck") for q in cabochon(tuple(p), 1.9, 2.3, "vert_a", "argent_n", (0, -1, .15), 1.0, 14, .5)]
    for dz, h_, r_ in ((0, 7.5, .80), (2.6, 4.2, .62)):                               # sautoirs de deuil
        P = tv.onto(D, spline([(x * 9.6, 0, 143.5 + dz * .4 - h_ * (1 - (abs(x)) ** 2)) for x in np.linspace(-1, 1, 7)], 24), (0, -1, 0), 1.9)
        o += tags(chaine_(P, r_, "argent_n", .7, 4, 7), "chest")
    q = tv.onto(D, [(0, 0, 133.8)], (0, -1, 0), 2.4)[0]
    o += tags([net(pointe([q + (0, 0, 2.2), q, q - (0, .3, 3.0)], 1.0, .05, "os_a", 7, 6, None, [.6, 1, .04]), 18)] + cabochon(tuple(q + (0, -.7, 1.0)), .8, .8, "vert_a", "argent_n", F_, .5, 9, .25), "chest")
    # Corset : busc et cotes d'os graves, lacet vert
    nappe = lambda TH, Z, off: enroule(tv, D, (0, -1.2, 70), (0, -1.2, 160), TH, (Z - 70) / 90, off, 18.0, 1.0)
    w = np.linspace(0, 1, 9)[:, None]
    u = np.linspace(-1, 1, 9)[None]
    bus = nappe(u * np.interp(w, [0, .25, .6, 1], [.20, .13, .105, .02]), 131.0 - 38.5 * w + 1.5 * np.abs(u), 2.9 + .8 * (1 - np.abs(u)))
    o.append(tag(coque(bus, "os_a", "argent_n", (0, -1, 112), .8, .35, .2, .12, -.4, 8, 14, False, (1, 1, 1, 1), angle=20), "belly"))
    for z in (125.5, 118.0, 110.5, 103.0):
        q = tv.onto(D, [(0, 0, z)], (0, -1, 0), 4.0)[0]
        o += [tag(x, "belly") for x in cabochon(tuple(q), .85, 1.15, "vert_a", None, (0, -1, .1), .7, 9)]
    for i, (z0, chute, th1, h_) in enumerate(((128.5, 1.0, 2.55, 1.75), (123.0, 3.0, 2.65, 1.65), (117.2, 4.6, 2.70, 1.55), (111.4, 5.4, 2.70, 1.45), (105.8, 5.0, 2.60, 1.35), (100.6, 3.2, 2.4, 1.2))):
        for s in (1, -1):
            t = np.linspace(0, 1, 22)[None]
            q = np.linspace(-1, 1, 5)[:, None]
            Z = z0 - chute * np.sin(t * PI * .8) + 5.5 * t ** 2 * (1 - .12 * i) - q * h_ * (1.05 - .55 * t) * np.minimum(1, 4 * t + .55)
            G = nappe(s * (.10 + (th1 - .10) * t) + 0 * q, Z, 2.3 + 1.05 * (1 - q ** 2) + .5 * (1 - t))
            o.append(tag(coque(G if s > 0 else G[:, ::-1], "os_a", None, (0, -1, z0), .7, .3, .1, .1, -.5, 20, 4, False, (0, 0, 0, 0), angle=20), "belly" if z0 < 122 else "chest"))
    for i in range(5):                                                              # lacage du dos
        z = 124 - i * 5.2
        for s in (1, -1):
            P = [tv.onto(D, [(s * a, 0, z + b)], (0, 1, 0), 2.6)[0] for a, b in ((3.6, 0), (0, -2.6), (-3.6, -5.2))]
            o.append(tag(net(tube(P, .32, 5, M["vert_a"]), 20), "belly"))
    # Jupe plissee, puis robe de velours ouverte qui finit en plumes
    o.append(jupe([(12.8, 101), (15.4, 91), (19.0, 68), (23.5, 38), (28.5, 10), (29.8, 3.0)], 19, 1.9, "jupon", "argent_n", squash=.90, y=-1.4, seed=4, ep=.5, bord=.8, n=18, m=114, doublure="doublure", wave=.30))
    ch = dechire(22, 9, (.2, 3.4), 2)
    tr, tl = lambda z: -np.interp(z, [4, 50, 80, 100, 106], [.98, .80, .50, .24, .20]), lambda z: np.interp(z, [4, 50, 80, 100, 106], [.80, .62, .40, .22, .20])
    q, G = manteau(D, tv, 104.0, 5.0, tr, tl, "robe", "argent_n", "doublure", 2.6, (19, 41), 9, 3.4, lambda u: ch(u) + 9 * np.abs(np.cos(PI * u)) ** 3, seed=6, bord=1.0, taille=101, wave=.42, nv=30)
    o.append(q)
    o += coutures(G, (22, 38, 57, 73), 1, 36, "argent_n", .26, 101, 5, wave=.42)
    kw = dict(c0=NUIT * 1.4, c1=SAPIN * 1.5, clair=0)
    for q in sur_grille(G, -1.0, [(.93, 30), (.86, 27), (.79, 23)], lambda v_: 17.0, 2.7, 5, .05, .8, **kw):
        o.append(suit(q, 101, 5, .42))
    # Basque : tablier de plumes courtes sur les hanches
    Fh = enroule(tv, D, (0, -1.2, 70), (0, -1.2, 160), np.linspace(-PI, PI, 60)[None], (101.5 - np.linspace(0, 11, 8)[:, None] - 70) / 90, 4.0 + 3.0 * np.linspace(0, 1, 8)[:, None], 36, 1.2)
    for q in sur_grille(Fh, -1.2, [(.45, 26), (.12, 26)], 11.5, 2.2, 8, .10, .4, c0=NUIT * 1.4, c1=REFLET * .55, clair=0):
        o.append(tag(q, "skirt", .10))
    o.append(bague(tv, D, 98.6, 1.9, .5, .2, "cuirb", "argent_n", 3.5, .8, t="pelvis", bord=.45))
    p = tv.onto(D, [(0, 0, 100.0)], (0, -1, 0), 6.0)[0]
    o += [tag(q, "pelvis") for q in crane_oiseau(p + (0, 1.0, 2.0), (0, -.55, -1), (0, -1, .5), .46, faces=1300, fin=.42)]
    # Medaillons d'ames a la hanche droite
    wv = lambda P: .20 * np.clip((98 - P[:, 2]) / 45, 0, 1)
    for x, y, z, l, r in ((-13.0, -15.4, 99, 14, 2.3), (-16.8, -12.4, 99, 24, 2.8), (-19.6, -8.0, 99, 17, 2.2), (-21.0, -2.6, 99, 28, 2.5)):
        a = A3(x, y, z)
        b = a * (1.22, 1.26, 1) + A3(0, -.6, -l)
        n = unit(A3(x, y * 1.4, 0))
        o += tags(chaine_([a, (a + b) / 2 + (-.6, -1.0, 0), b], .72, "argent_n", .7, 4, 7), "skirt", wv)
        c = b - (0, 0, r * 1.5)
        o += tags(cabochon(tuple(c), r, r * 1.35, "vert_a", "argent_n", tuple(n), .9, 14, .55) + [net(H.blob(tuple(c + (0, 0, r * 1.7)), (.7, .7, .7), "argent_n", sub=1), 22), net(pointe([c - (0, 0, r * 1.35), c - (0, 0, r * 2.4)], .5, .05, "argent_n", 4, 5), 20)], "skirt", wv)
    # Grand col de plumes : trois rangs dresses derriere la tete
    base_ = lambda a: A3(math.sin(a) * 12.4, .4 - math.cos(a) * (9.8 if abs(a) < PI / 2 else 8.6), 147.2 + 3.6 * (.5 - .5 * math.cos(a)))
    for rg, (n, l0, l1, w_, a0, ev) in enumerate(((21, 11, 33, 3.1, .62, .80), (18, 10, 25, 3.0, .60, .92), (16, 8, 16, 2.7, .62, 1.10))):
        for i in range(n):
            a = a0 + (TAU - 2 * a0) * (i + .5 * (rg == 1)) / (n - 1 + .5 * (rg == 1) * 2)
            dd = .5 - .5 * math.cos(a)
            d = A3(math.sin(a), -math.cos(a), 0)
            up = unit(d * ev + A3(0, .15 * dd, .25 + 1.05 * dd))
            q = plume(base_(a) + d * (.8 - .9 * rg) + (0, 0, .6 * rg), up, d * -1 + A3(0, 0, .6), (l0 + (l1 - l0) * dd ** .8) * g.uniform(.92, 1.08), w_, -.12, NUIT * 1.5, REFLET * .50 if (i + rg) % 4 == 0 else noir_vert(g, .65), 9, int(g.random() < .5), int(g.integers(9999)))
            o.append(tag(q, "chest"))
    P = np.array([base_(a) + (0, 0, .4) for a in np.linspace(.52, TAU - .52, 40)])
    o.append(tag(net(tube(P, 1.5, 7, M["cuirb"]), 22), "chest"))
    o.append(tag(net(tube(P * (.93, .93, 1) + (0, 0, 1.2), .45, 5, M["argent_n"]), 22), "chest"))
    for s in (1, -1):                                                               # le col se ferme sur deux serres d'os
        q = P[0 if s > 0 else -1]
        for i in range(3):
            o.append(tag(net(pointe([q + (0, -.4, 0), q + A3(-s * (1.0 + i), -2.4, .6 - 1.8 * i), q + A3(-s * (3.4 + .6 * i), -3.0, -1.6 - 2.8 * i)], 1.0, .05, "os_a", 8, 6, None, [1, 1, .04]), 18), "chest"))
    # Epaules emplumees ; manches ajustees, mancherons en pointe
    for c_ in ("l", "r"):
        manche_(k, "robe", c_, ((-.06, .10, .55, 1.0), (.8, .9, .9, .9)), seed=5, plis=3, creux=.35, fronce=((.03, .09, 60, .5),))
        avant_(k, "robe", c_, ((.02, .20, .55, .95, 1.10), (.5, .6, .8, .9, .7)), (.02, 1.10), 6, None, plis=3, creux=.3, fronce=((.96, .08, 60, .5),))
    ax, c = unit(A3(.62, 0, .78)), k.a + A3(1.0, 0, 1.5)
    ua, wa = unit(np.cross(ax, (0, 1, 0))), A3(0, 1, 0)
    for rg, (r0, n, l, inc) in enumerate(((7.4, 13, 21, .15), (5.6, 12, 16, .35), (3.2, 9, 12, .6))):
        for i in range(n):
            a = TAU * (i + .5 * (rg % 2)) / n
            d = ua * math.cos(a) + wa * math.sin(a)
            if d[0] < -.45:
                continue
            q = plume(c + d * r0 + ax * (2.2 + 1.5 * rg), unit(d * (.55 + inc) + A3(.25, 0, -.95)), d + ax * .5, l * g.uniform(.88, 1.12), 2.6, .10, NUIT * 1.5, REFLET * .5 if i % 5 == 0 else noir_vert(g, .6), 8, int(g.random() < .4), int(g.integers(9999)))
            k.membre(q, "pad_l")
    for t, m_ in ((.10, "argent_n"),):
        k.membre(gaine(k.vb, k.A, k.c, k.b, (-.02, .16), ([-.02, .07, .16], [1.3, 1.1, 1.5]), "dentelle", m_, 0, 0, (), 7, 36, .5, .4, (1, 1), dos=True, nv=5, far=18), "lowerarm_l")
    # Mains : gants noirs ; a gauche, griffes d'os au bout des doigts
    gant_(k, 1, "cuirb", .12, .40) if False else o.append(main_(k, 1, "cuirb", None, .12, .40))
    o.append(main_(k, -1, "cuirb", None, .12, .40))
    for d in ("thumb", "index", "middle", "ring", "pinky"):
        a, b = A3(*j(d + "_02", 1)), A3(*j(d + "_03", 1))
        e = unit(b - a)
        q = 1.12 if d == "thumb" else .90 if d == "pinky" else 1.0
        bas = unit(A3(0, 0, -1) + e * .2)
        o.append(tag(net(tube([b - e * .5, b + e * .1, b + e * 1.3], [1.18 * q, 1.32 * q, 1.12 * q], 8, M["argent_n"]), 20), "hand_l"))
        o.append(tag(net(pointe([b + e * .8, b + e * 3.0, b + e * 5.0 + bas * .9, b + e * 6.4 + bas * 2.4], 1.12 * q, .05, "os_a", 9, 6, None, [1, .95, .6, .04]), 18), "hand_l"))
    d_, f_, l_ = repere(k.c, k.b)
    for i in range(3):                                                              # bracelet : trois anneaux d'os
        k.membre(anneau_(k.c + d_ * (6.4 + 2.2 * i), f_, l_, 4.6 + .22 * i, .55, "os_a", 21, 6), "lowerarm_l", "l")
    # La corneille
    for q in corneille(k.a + A3(4.2, -2.5, 9.0), -.35, 1.12):
        k.membre(q, "pad_l", "l")
    # Bottines
    F = chausse(k, "botte", "sombre", 17, pointe_=1.12)
    semelle(k, F)
    allege(o, ("botte",), .35)
    o += pour_arme(sceptre())
    log("corps")
    return o, T


if __name__ == "__main__":
    principal2(globals())
