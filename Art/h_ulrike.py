"""Ulrike, la Faucheuse des Bles : grand chapeau de paille troue, corset de cuir, epis noirs, faux immense a lame noire veinee d'or (voir CHAMPIONS_60.md, 68).

Lancer : pool.ps1 'h_ulrike:croquis68' | 'h_ulrike:champion68' | 'h_ulrike:arme68'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from lot65 import *

brancher(sys.modules[__name__])
SQUELETTE = "Quinn"
TEINT = (.690, .445, .330)
BLE, BLEC, BLES = A3(.480, .270, .080), A3(.900, .640, .270), A3(.210, .105, .034)
PAILLE, PAILLEC = A3(.560, .350, .115), A3(.900, .660, .300)


# ------------------------------------------------------------------ Matieres
def matieres_():
    tissage()
    taches()
    veines()
    y, x, _ = xy(256)
    r = np.abs(((y * 4) % 1) - .5) * 2                                             # tresse de paille : rangs et brins en biais
    b = np.abs((((x * 6 + np.where((y * 4).astype(int) % 2, 1, -1) * y * 4) % 1)) - .5) * 2
    image_motif("paille", np.maximum(sstep(.74, .98, r), sstep(.78, .98, b) * .8))
    rayures("raies", ((.25, .13), (.75, .05)), 1)
    K = [([(0, -.92), (.02, -.3), (0, .30)], [.020, .026, .016], 1)]
    for i in range(5):
        for s in (1, -1):
            K.append(([(s * .03, .12 + .15 * i), (s * .13, .22 + .15 * i), (s * .09, .36 + .15 * i)], [.02, .062, .008], 1))
    K += [([(0, .85), (s * .10, 1.0)], [.012, .004], 1) for s in (-1, 0, 1)] + [([(0, -.55), (s * .28, -.30), (s * .42, .12)], [.016, .050, .004], 1) for s in (1, -1)]
    dessin("epi", K)
    mats3(lin=S_((.560, .465, .330)), lin2=S_((.400, .310, .200)), jupe=S_((.120, .064, .058)), foul=S_((.052, .044, .056)), chale=S_((.560, .310, .062)), bas=S_((.300, .215, .150)), bande=S_((.560, .470, .350)), rubann=S_((.040, .030, .036)),
          paille=((.560, .345, .110), dict(rough=.62, edge=1.5, scale=.05, ao=6, bump=.25, cavity=.9)), corset=CUIR_((.170, .066, .030)), cuirn=CUIR_((.052, .032, .026)), cuir_=CUIR_((.300, .150, .062)), fil=S_((.760, .520, .200)), corde=S_((.500, .330, .130)),
          bois_=((.250, .130, .060), dict(rough=.5, edge=1.8, scale=.06, ao=7, bump=.16, cavity=.95)), sabot_=((.330, .190, .090), dict(rough=.42, edge=1.8, scale=.06, ao=7, bump=.12, cavity=.95)), corne=((.420, .330, .220), dict(rough=.34, edge=1.6, scale=.06, ao=6, bump=.1, cavity=.9)),
          ble=((.034, .026, .030), dict(rough=.32, edge=2.0, scale=.08, ao=5, bump=.05, cavity=.8)), or_=LAITON_((.660, .410, .100)), laiton=LAITON_((.480, .300, .090)), pierre=((.260, .270, .280), dict(rough=.7)), seve=GLOW_((1.0, .56, .06)), seve2=GLOW_((1.0, .84, .38)))
    acier_("nuit", (.028, .024, .030), rough=.30, lo=.5, hi=2.4, edge=2.6, bump=.08, scale=.05)
    acier_("nuit2", (.072, .062, .070), rough=.24, lo=.6, hi=2.0)
    acier_("fer_c", (.240, .225, .215), rough=.34, lo=.6, hi=1.7)
    brode("paille", "paille", 6.0, (.190, .098, .026), None, .0, .85)
    brode("paille", "taches", 26.0, (.62, .56, .46), None, .0, .8, ton=True)
    brode("lin", "taches", 22.0, (.62, .56, .48), None, .0, .8, ton=True)
    brode("jupe", "taches", 28.0, (1.9, 1.7, 1.6), None, .0, .6, ton=True)
    brode("jupe", "epi", 9.0, (.620, .380, .090), (2.0, 11.0), .5, .95, .6)
    brode("jupe", "raies", 8.5, (.215, .118, .088), None, .0, .75)
    brode("lin", "raies", 7.0, (.78, .72, .64), None, .0, .6, ton=True)
    brode("foul", "raies", 3.6, (.420, .270, .090), None, .0, .7)
    brode("corset", "taches", 20.0, (.42, .38, .40), None, .0, .8, ton=True)
    brode("chale", "raies", 5.0, (.300, .120, .030), None, .0, .85)
    brode("bas", "raies", 4.0, (.110, .060, .046), None, .0, .85)
    brode("bois_", "veines", 9.0, (.110, .050, .022), None, .0, .8)
    brode("sabot_", "veines", 10.0, (.150, .076, .034), None, .0, .8)
    for n, c in (("nuit", (.13, .12, .14)), ("nuit2", (.25, .23, .25)), ("or_", (.86, .64, .24)), ("laiton", (.70, .50, .22)), ("paille", (.78, .60, .28)), ("seve", (1, .68, .16)), ("seve2", (1, .90, .56)), ("ble", (.15, .13, .14)), ("fer_c", (.5, .48, .46))):
        M[n].diffuse_color = (*c, 1)


# ------------------------------------------------------------------ Bles
def epis_(E, seed=1, t=None, barbes=5):
    """Epis noirs : E = [(pied, direction, longueur)]. Trois pieces en tout : tiges, grains, barbes."""
    g = np.random.default_rng(seed)
    V, F, K, tiges = [], [], [], []
    for p, d, l in E:
        p, d = np.asarray(p, float), unit(d)
        c = unit(np.cross(d, g.normal(size=3)))
        S = np.array([p + d * l * s + c * l * .10 * s * s for s in np.linspace(0, 1, 7)])
        tiges.append(tube(S, [.30, .28, .26, .24, .22, .18, .10], 4, M["laiton"]))
        a, b = S[3], S[6]
        e = unit(b - a)
        u = unit(np.cross(e, c + e * .1))
        w = np.cross(e, u)
        n = 5
        for i in range(n):
            q = a + (b - a) * (i / (n - 1)) * 1.02
            for s in (1, -1):
                o_ = unit((u if i % 2 else w) * s)
                m, h, r = q + o_ * .62 + e * .5, unit(e + o_ * .42), l * .052
                x, z = unit(np.cross(h, o_ + e * .1)), None
                z = np.cross(h, x)
                i0 = len(V)
                V += [m - h * r * 1.5, m + x * r, m + z * r * .8, m - x * r, m - z * r * .8, m + h * r * 2.1]
                F += [(i0, i0 + 2, i0 + 1), (i0, i0 + 3, i0 + 2), (i0, i0 + 4, i0 + 3), (i0, i0 + 1, i0 + 4), (i0 + 5, i0 + 1, i0 + 2), (i0 + 5, i0 + 2, i0 + 3), (i0 + 5, i0 + 3, i0 + 4), (i0 + 5, i0 + 4, i0 + 1)]
        for i in range(barbes):
            o_ = unit(u * math.cos(i * TAU / barbes) + w * math.sin(i * TAU / barbes))
            q = a + (b - a) * (.45 + .11 * i)
            K.append(([q + o_ * .7, q + o_ * 1.5 + e * l * .12, q + o_ * 2.1 + e * l * .24, q + o_ * 2.5 + e * l * .40], .17, BLES * .7, BLEC, o_))
    q = mesh("grains", np.array(V), F, M["ble"], False)
    bpy_normales(q)
    L = [net(join(tiges, "tiges"), 26), net(q, 10), poils(K)]
    if t is None:
        for q in L:
            if "skin" in q.data.color_attributes:
                q.data.color_attributes.remove(q.data.color_attributes["skin"])
        return L
    return tags(L, t)


# ------------------------------------------------------------------ La faux
def faux_():
    """Faux immense : hampe a double courbure, lame noire ou l'or court comme des racines, bles noirs lies au collet."""
    L = []
    H_ = [(0, 0, -78), (0, 2.6, -52), (0, 1.0, -20), (0, 0, 10), (0, -1.4, 50), (0, 1.0, 88), (0, 3.4, 102)]
    L.append(net(tube(spline(np.array(H_, float), 34), np.interp(np.linspace(0, 1, 34), [0, .4, .8, 1], [1.9, 1.75, 1.85, 2.3]), 9, M["bois_"]), 26))
    poignee(L, -9.5, 10, 1.85, "cuirn", "or_", 1.8, 1.0)
    poignee(L, 34, 46, 1.95, "bande", "fil", 1.7, 1.0)
    bagues(L, [(-11.5, 1.2, 2.8), (12, 1.2, 2.8), (70, 1.4, 3.0)], "or_", seg=10)
    # Seconde poignee, talon ferre
    K = spline(np.array([(0, 1.9, -44), (0, -4.5, -42), (0, -10.5, -43.5), (0, -16.0, -42.5)], float), 12)
    L += [net(tube(K, [1.0, 1.1, 1.1, 1.2, 1.3, 1.35, 1.35, 1.35, 1.35, 1.35, 1.45, .9], 8, M["bois_"]), 26), net(tube(K[5:10], 1.55, 8, M["cuirn"]), 24), net(lathe([(1.7, -72), (2.8, -73), (3.1, -77), (2.2, -81), (.1, -92)][::-1], 7, M["nuit2"], "talon"), 18)]
    L.append(net(tube([(0, 2.2, -46.5), (0, 2.2, -41.5)], [2.7, 2.7], 10, M["or_"]), 22))
    # Lame
    C = [(0, -2.0, 104), (0, 20, 113), (0, 46, 115), (0, 72, 105), (0, 95, 80)]
    n = 72
    wa = [(0, 4.0), (.06, 8.5), (.16, 14.5), (.36, 15.5), (.60, 12.5), (.82, 7.0), (1, 0)]
    wb = [(0, 4.0), (.10, 5.0), (.30, 4.2), (.60, 3.2), (.85, 1.8), (1, 0)]
    ep = [(0, 2.2), (.12, 1.9), (.5, 1.3), (.85, .8), (1, .15)]
    L += tranche(C, wa, wb, ep, [(-1, .45, "nuit2"), (-.62, 1.0, "nuit2"), (-.40, 1.25, "nuit"), (-.20, 1.25, "nuit"), (.02, .92, "nuit"), (.55, .66, "seve"), (.60, .60, "nuit2"), (.84, .34, "fer_c"), (1, 0, None)], n, angle=15)
    t_ = np.linspace(0, 1, n)
    P, WA, WB, EP = spline(np.array(C, float), n), courbe(wa, t_), courbe(wb, t_), courbe(ep, t_)
    T = unit(np.gradient(P, axis=0))
    N = np.stack([0 * t_, T[:, 2], -T[:, 1]], 1)                                    # vers le fil (wa)

    def sur(t, f, s, e=.12):
        """f : -1 (dos) .. 1 (fil)."""
        x = t * (n - 1)
        i = int(min(x, n - 2))
        k_ = x - i
        m_ = lambda A: A[i] * (1 - k_) + A[i + 1] * k_
        w = float(m_(WA)) * f if f > 0 else float(m_(WB)) * f
        h = float(m_(EP)) * float(np.interp(f, [-1, -.62, -.40, -.20, .02, .55, .84, 1], [.45, 1, 1.25, 1.25, .92, .66, .34, 0]))
        q = m_(P) + m_(N) * w
        return A3(s * (h + e), q[1], q[2])
    g = np.random.default_rng(8)
    for s in (1, -1):                                                              # l'or part du collet et se ramifie
        t = np.linspace(.03, .93, 30)
        f = .02 + .10 * np.sin(t * 17) + .05 * np.sin(t * 41 + 1)
        L.append(net(tube([sur(a, b, s, .10) for a, b in zip(t, f)], 1.0 * np.interp(t, [0, .3, 1], [1.0, .72, .10]), 5, M["seve"]), 0))
        for i in range(9):
            a0 = .07 + i * .088
            b0 = .02 + .10 * math.sin(a0 * 17) + .05 * math.sin(a0 * 41 + 1)
            l, b1 = g.uniform(.07, .11), (.50 if i % 3 else -.62)
            Q = [sur(a0 + l * q, b0 + (b1 - b0) * q + .05 * math.sin(q * 7 + i), s, .10) for q in np.linspace(0, 1, 8)]
            L.append(net(tube(Q, np.linspace(.55, .05, 8), 4, M["seve2" if i % 2 else "seve"]), 0))
            a1, c0 = a0 + l * .5, b0 + (b1 - b0) * .5
            L.append(net(tube([sur(a1 + .05 * q, c0 - .22 * q * np.sign(b1), s, .10) for q in np.linspace(0, 1, 5)], np.linspace(.34, .04, 5), 4, M["seve"]), 0))
        for t0 in (.045, .085):                                                    # rivets du collet
            L.append(net(H.blob(tuple(sur(t0, -.05, s, .5)), (.9, 1.3, 1.3), "or_", sub=1), 20))
    # Collet : douille de fer, corde de paille, crochet du dos
    L.append(net(lathe([(2.3, 92), (3.6, 93), (3.9, 97), (3.6, 101), (4.4, 103), (4.6, 108), (3.0, 111), (.1, 112)], 10, M["nuit2"], "douille"), 20))
    for i in range(3):
        L.append(anneau_((0, 1.6 + .2 * i, 88.5 + 1.8 * i), (1, 0, 0), (0, 1, .12), 2.9, .95, "corde", 15, 6))
    L.append(net(pointe([(0, -3.4, 105), (0, -10.5, 109), (0, -15.5, 104), (0, -16.5, 97)], 2.4, .05, "nuit2", 12, 6, None, [1, .95, .6, .04]), 16))
    L += epis_([((0.6, .6, 86), unit(A3(.45 * x, .30 * y, -1)), l) for x, y, l in ((1, .5, 21), (-1, .3, 24), (.6, -1.6, 19), (-.5, -1.9, 23), (.1, 1.6, 17))], 4)
    for l, w, sd, d, m_ in ((34, 1.9, 1, (.2, -.75, -.7), "chale"), (24, 1.5, 3, (-.3, -.85, -.45), "rubann")):
        ruban_(L, (0, -1.0, 84), l, w, m_, None, sd, d)
    return L


arme_seule = faux_


# ------------------------------------------------------------------ Tete et chapeau
def coiffe_(v):
    """Cheveux ble : masse sous le chapeau, meches folles, natte defaite sur l'epaule gauche."""
    T = [tag(net(crane_cheveux(v, BLE, front=6.9, tempe=1.0, nuque=-8.2, ep=.8, gonfle=.7, freq=6, faces=4200, raie=.6), 26), "head")]
    g = np.random.default_rng(68)
    K = []
    for s in (1, -1):                                                              # meches qui encadrent le visage
        for i in range(9):
            f = i / 8
            a = np.radians(44 + 62 * f) * s
            p = enroule(v, v.nu, E0 + (0, .5, 0), E0 + (0, .5, 10), np.array([[a]]), np.array([[.56 - .16 * f]]), .9, 24, 0)[0, 0]
            d = A3(math.sin(a), -math.cos(a) * .8, 0)
            l = g.uniform(8, 14) * (1.25 if i in (2, 5) else 1)
            c = (BLE if i % 3 else BLES * 1.5) * g.uniform(.85, 1.25)
            T.append(tag(meche4([p, p + d * 1.5 - (0, 0, l * .28), p + d * (1.5 + g.uniform(-.4, .5)) + (0, .4, -l * .62), p + d * g.uniform(.4, 1.8) + (0, .6, -l)], g.uniform(.65, 1.05), c, BLEC * g.uniform(.75, 1.0), 8, (.5, 1, .95, .6, .03), dehors=tuple(d), ep=.45, vrille=g.uniform(-.7, .7)), "head"))
    for i, (x, l) in enumerate(((-3.4, 3.4), (-1.6, 2.2), (1.4, 2.6), (3.0, 4.2), (4.4, 5.6))):      # frange clairsemee
        p = E0 + A3(x, -7.4 + .12 * x * x, 7.6 - .08 * x * x)
        T.append(tag(meche4([p, p + (x * .06, -1.1, -l * .3), p + (x * .12, -.9, -l * .7), p + (x * .22 + .4, -.3, -l)], .62, BLE * g.uniform(.9, 1.2), BLEC * .9, 7, (.5, 1, .9, .5, .03), dehors=(0, -1, .2), ep=.45, vrille=g.uniform(-.4, .4)), "head"))
    P = [E0 + A3(3.0, 9.4, -5.0), E0 + A3(8.0, 8.0, -10.4), E0 + A3(12.2, .6, -14.8), E0 + A3(12.8, -8.4, -21.5), E0 + A3(11.4, -13.0, -31.0), E0 + A3(10.8, -13.6, -41.0)]
    T += tresse(P, 2.5, BLE * 1.1, BLEC * .95, seg=6, fin=.55)
    S = spline(np.array(P), 40)
    for i in range(34):                                                            # brins qui s'en echappent
        q = int(g.integers(3, 38))
        d = unit(g.normal(size=3) + A3(0, -.7, 0))
        t = unit(S[min(q + 1, 39)] - S[q])
        l = g.uniform(3.5, 6.5)
        K.append(([S[q] + d * 1.6, S[q] + d * 2.7 + t * l * .3, S[q] + d * 3.2 + t * l * .7, S[q] + d * g.uniform(2.6, 4.2) + t * l], .34, BLE * g.uniform(.8, 1.2), BLEC, d))
    T.append(tag(poils(K), "hair"))
    e, d = S[-1], unit(S[-1] - S[-3])
    T.append(tag(net(tube([e - d * 1.4, e + d * .6], [1.9, 1.9], 8, M["corde"]), 24), "hair"))
    for i in range(8):
        a = i * TAU / 8
        f = A3(math.cos(a), .6 * math.sin(a), 0)
        T.append(tag(meche4([e + d * .4 + f * .5, e + d * 3.0 + f * 1.5, e + d * g.uniform(6, 9) + f * .7], .95, BLE * g.uniform(.9, 1.2), BLEC, 6, (.6, 1.1, .7, .03), dehors=f), "hair"))
    return T


def chapeau_():
    """Chapeau de moissonneur : bord large qui gondole, deux echancrures, paille qui se defait, epis noirs au ruban."""
    L, g = [], np.random.default_rng(3)
    ech = lambda a: 10.5 * np.exp(-(((a - 2.25 + PI) % TAU - PI) / .10) ** 2) + 6.5 * np.exp(-(((a + 1.12 + PI) % TAU - PI) / .075) ** 2) + 3.6 * np.exp(-(((a - .55 + PI) % TAU - PI) / .05) ** 2)
    bord_ = lambda a: 24.5 + 1.1 * np.sin(3 * a + 1) + .7 * np.sin(7 * a) - ech(a)

    def f(u, w):
        a = u * TAU
        R = bord_(a)
        r = np.where(w < .46, np.interp(w, [0, .08, .20, .40, .46], [.3, 4.8, 8.0, 9.6, 10.6]), 10.6 + (R - 10.6) * np.clip((w - .46) / .54, 0, 1))
        h = np.interp(w, [0, .08, .20, .40, .46, .72, 1], [11.6, 11.3, 9.0, 2.0, .5, .2, -2.4]) + np.clip((w - .46) / .54, 0, 1) ** 1.4 * (1.5 * np.sin(2 * a + .6) + .9 * np.sin(3 * a + 2.1)) - .9 * np.exp(-(((a - 2.6 + PI) % TAU - PI) / .6) ** 2) * (w < .2)
        k = np.interp(w, [0, .46, 1], [1.14, 1.14, 1.02])
        return np.sin(a) * r, -np.cos(a) * r * k, h
    G = grille(f, 40, 97)
    L.append(coque(G, "paille", None, (0, 0, -60), .9, .4, .1, .1, -.2, 60, 18, True, (0, 0, 0, 0), True, angle=30, relief=lambda u, w: .16 * pli(w * TAU * 11)))
    B = lambda a, w: A3(*[float(np.asarray(q)) for q in f(np.array((a % TAU) / TAU), np.array(w))])
    K = []
    for i in range(150):                                                           # paille qui depasse du bord
        a = g.uniform(0, TAU) if i < 78 else (2.25 + g.normal(0, .13) if i < 116 else -1.12 + g.normal(0, .10) if i < 138 else .55 + g.normal(0, .08))
        p, q = B(a, .985), B(a, .90)
        d = unit(unit(p - q) + g.normal(0, .30, 3))
        l = g.uniform(1.8, 5.0) * (1.5 if i >= 78 else 1)
        n = A3(0, 0, 1)
        K.append(([p - d * 1.2, p + d * l * .3 + n * .15, p + d * l * .7 + n * g.uniform(-.3, .4), p + d * l + n * g.uniform(-1.2, .6)], g.uniform(.20, .38), PAILLE * g.uniform(.6, 1.0), PAILLEC * g.uniform(.7, 1.1), n))
    # Trou de la calotte : ombre, paille cassee, une meche qui passe
    c = B(2.5, .15)
    n = unit(c * (1, 1, .9) + (0, 0, 3))
    e1 = unit(np.cross((0, 0, 1), n))
    e2 = np.cross(n, e1)
    L += [net(q, 0) for q in cabochon(tuple(c + n * .55), 2.9, 2.0, "noir", None, tuple(n), .30, 14)]
    for i in range(22):
        a = i * TAU / 22 + g.normal(0, .1)
        p = c + n * .8 + e1 * math.cos(a) * 3.0 + e2 * math.sin(a) * 2.1
        d = unit((c - p) * g.uniform(-.7, 1.0) + n * g.uniform(.5, 1.6) + g.normal(0, .4, 3))
        l = g.uniform(1.6, 3.4)
        K.append(([p - d * .5, p + d * l * .3, p + d * l * .7, p + d * l], .30, PAILLE * g.uniform(.6, 1), PAILLEC, n))
    L.append(poils(K))
    for i in range(4):
        d = unit(n + e1 * (.4 * i - .6) + e2 * .5)
        L.append(meche4([c, c + d * 2.6, c + d * 4.6 + e2 * 1.4, c + d * 5.0 + e2 * (3.4 + .5 * i) - (0, 0, 1.0)], .7, BLE, BLEC, 7, (.6, 1, .8, .5, .03), dehors=tuple(n), ep=.5))
    # Ruban, noeud, epis noirs
    a = np.linspace(-PI, PI, 33)
    G = np.array([[B(q, w) * (1.045, 1.045, 1) for q in a] for w in np.linspace(.455, .325, 4)])
    L.append(coque(G, "rubann", "or_", (0, 0, 4), .4, .3, .1, .1, -.1, 30, 3, True, (1, 1, 0, 0), angle=26))
    p = B(-.95, .40) * 1.08
    d = unit(p * (1, 1, 0))
    L += tags(noue(tuple(p), tuple(d), (0, 0, 1), "rubann", 1.0, (9, 7), "head", 1.5), "head")
    L += epis_([(p + (0, 0, .4) + d * .4, unit(A3(d[0] * .5 + x, d[1] * .5 + .35 + y, z)), l) for x, y, z, l in ((-.10, .3, 1.0, 17), (-.35, .5, .8, 20), (.10, .7, .9, 18), (-.50, .1, .55, 15), (.25, .9, .5, 16))], 6)
    t = math.radians(-13)
    R = np.array([[1, 0, 0], [0, math.cos(t), -math.sin(t)], [0, math.sin(t), math.cos(t)]]) @ np.array([[math.cos(.10), 0, math.sin(.10)], [0, 1, 0], [-math.sin(.10), 0, math.cos(.10)]])
    for q in L:
        setV(q, getV(q) @ R.T + E0 + (0, 2.6, 7.2))
        tag(q, "head")
    return L


# ------------------------------------------------------------------ Corps
def champion68():
    reset()
    rig("Quinn")
    matieres_()
    bd.PLANS.clear()
    bd.PLANS.update(corset=9.0)
    o = []
    k = Chair(o, "femme", {"chest": 1.02, "clav": 1.03, "spine": 1.02, "pelvis": 1.05, "neck": 1.02, "upper": 1.12, "fore": 1.12, "mi": 1.06, "hand": 1.04, "thigh": 1.08, "shin": 1.05})
    carrure(k, 2.0, .98)
    v, T = tete4(k, TEINT, dict(menton=(0, .05, .35), menton2=(-.70, .10, .30), angle=(-.80, .20, .30), pommette=(.38, -.34, .12), joue=(.12, -.14, .22), nez=(-.05, .32, .50), base_nez=(-.02, .25, .36), aile=(-.10, .16, .32), racine=(.0, .46, -.10), arcade=(-.05, .60, .30), front=(0, -.25, .45), tempe=(-.35, 0, .1),
                              bouche=(-.12, .02, .45), levre=(0, -.30, .52), haut=(0, 0, .2), coin_ext=(.10, .10, .22), coin_int=(-.02, 0, 0)), 14500, .995,
                 iris=(.150, .330, .200), sourcil=BLES * 1.5, levres=(.560, .215, .160), fronce=.18, epais=.95, cils=True, taches=230, regard=(0, .02),
                 marques=[([(-5.4, -2.2), (-4.4, -2.7), (-3.4, -3.2)], [.03, .09, .02], (.86, .55, .44), .8, False)])
    T += coiffe_(v)
    o += chapeau_()
    log("tete")
    tv, D = k.vt, k.T
    av = lambda P, e=1.6: tv.onto(D, P, (0, -1, 0), e)
    dos = lambda P, e=1.6: tv.onto(D, P, (0, 1, 0), e)
    # Peau, chemise de lin ouverte au col, manches roulees au coude
    col_ = lambda p, m=0.0: (p[:, 2] < 150.5 - m) & ((p[:, 1] > 1.0 + m) | (p[:, 2] < 138.5 - m + .9 * np.abs(p[:, 0])))
    o.append(chairm_(k, TRONC + TETE, lambda p: (p[:, 2] > 124) & (p[:, 2] < 152) & (np.abs(p[:, 0]) < 15) & ~col_(p, 1.6), TEINT, "auto", .55, nom="gorge", gonfle=.12))
    o.append(chairm_(k, AVANT + BRAS, None, TEINT, "auto", .45, nom="bras"))
    for c_, t in ((1, "hand_l"), (-1, "hand_r")):
        o.append(chairm_(k, MAIN, lambda p, c_=c_: p[:, 0] * c_ > 0, TEINT, t, .55, nom="main"))
    o.append(repere_etoffe(chairm_(k, TRONC, lambda p: (p[:, 2] > 90) & col_(p), TEINT, "auto", .45, "lin", "chemise", 1.1)))
    for s in (1, -1):                                                              # col rabattu, use
        P = np.concatenate([av([(s * .6, 0, 138.6), (s * 3.8, 0, 142.0), (s * 7.2, 0, 145.4)], 1.7), [(s * 9.8, -.6, 150.0), (s * 8.4, 5.6, 151.8), (s * 2.0, 8.4, 152.0)]])
        o.append(ruban(P, 2.1, "lin", "fil", (.7, 0, -.8 * s), "chest", 0, .5, .25, 20, [.5, 1.1, 1.1, 1, .9, .9], dehors=(0, 14, 128)))
    for c_ in "lr":
        manche_(k, "lin", c_, ((.24, .34, .6, 1.0), (1.5, 2.8, 2.5, 1.5)), (.24, 1.0), 5 + (c_ == "l"), None, 6, 1.4, ((.30, .08, 50, 1.2), (.7, .12, 40, .8)), dome=.75, m=36, n=20, nv=14)
        for t, e in ((.25, 2.3), (.20, 1.9)):
            anneau_membre(k, k.vb, k.A, k.b, k.a, t, 1.7, e, "lin2" if t < .22 else "lin", None, 1.0, .3, "upperarm_l", c_, 26)
    o += echarpe(((150.6, 9.8, 2.3, 1.6), (153.4, 8.7, 1.9, .3)), "foul", 5)          # mouchoir de moisson noue sur la nuque
    o += tags(noue((-6.6, -6.8, 150.6), (-.6, -.8, 0), (0, 0, 1), "foul", 1.0, (9, 7), "chest", 1.7), "chest")
    corset_(o, k, tv, D, av, dos)
    jupe_(o, k, tv, D, av, dos)
    bras_(o, k)
    jambes(o, k)
    o += [to_hand(q, -1) for q in incline(faux_(), (-.25, .13, .95))]
    log("corps")
    return o, T


def corset_(o, k, tv, D, av, dos):
    """Corset de cuir baleine, lace devant, un epi repousse de chaque cote, bretelle de corde."""
    zt = lambda a: 122.5 + 4.6 * np.exp(-((np.abs(a) - .62) / .34) ** 2) - 3.0 * np.exp(-(a / .22) ** 2) + 3.0 * sstep(2.2, 2.9, np.abs(a))
    zb = lambda a: 100.0 - 4.5 * np.exp(-(a / .45) ** 2) - 2.0 * sstep(2.4, 3.0, np.abs(a))
    os_ = lambda u, w: .45 * np.clip(np.cos(u * TAU * 16) * 2.2, -.6, 1)
    q, G = tronc(k, D, -PI, PI, zt, zb, "corset", "cuir_", 1.7, 0, 65, 13, (1, 1, 0, 0), .8, .9, (.7, .25), relief=os_)
    o.append(fixe(q))
    n, m = G.shape[:2]
    c0 = m // 2
    for i in range(6):                                                             # lacage croise
        a, b = .07 + i * .155, .07 + (i + 1) * .155
        for s in (1, -1):
            if i < 5:
                P = [bil(G, np.array([[.5 + s * .020 * (1 - 2 * t)]]), np.array([[a + (b - a) * t]]))[0, 0] + (0, -1.9 - .25 * (s > 0), 0) for t in np.linspace(0, 1, 5)]
                o.append(tag(net(tube(P, .36, 5, M["fil"]), 26), "chest" if i < 2 else "belly"))
            p = bil(G, np.array([[.5 + s * .024]]), np.array([[a]]))[0, 0]
            o.append(tag(net(H.blob(tuple(p + (0, -1.35, 0)), (.72, .5, .72), "or_", sub=1), 20), "chest" if i < 2 else "belly"))
    for s, x in ((1, .30), (-1, .30)):                                              # noeud du lacage
        p = av([(0, 0, 102.0)], 3.6)[0]
        o.append(tag(net(tube(spline([p, p + (s * 2.6, -1.0, 1.2), p + (s * 3.6, -.6, -1.0), p + (s * .8, -.6, -.6), p + (s * 2.4, -.2, -7.5)], 14), .34, 5, M["fil"]), 26), "belly"))
    for s in (1, -1):                                                              # epi d'or cloue sur le cote
        a0 = s * .62
        P = [enroule(tv, D, (0, -1, 70), (0, -1, 170), np.array([[a0 + s * .10 * t]]), np.array([[(103 + 17 * t - 70) / 100]]), 3.0, 34, 0)[0, 0] for t in np.linspace(0, 1, 7)]
        o.append(tag(net(tube(P, [.3, .34, .34, .34, .3, .26, .1], 5, M["or_"]), 24), "belly"))
        for i in range(5):
            p = P[2] + (P[6] - P[2]) * i / 4
            d = unit(A3(p[0], p[1] + 1, 0))
            e = np.cross((0, 0, 1), d)
            for q_ in (1, -1):
                o.append(tag(net(pointe([p + e * q_ * .3, p + e * q_ * 1.5 + (0, 0, 1.0), p + e * q_ * 1.4 + (0, 0, 2.9)], .62, .05, "or_", 5, 4, None, [.6, 1, .1]), 16), "belly"))
    P = np.concatenate([av([(-10.6, 0, 124), (-10.8, 0, 134), (-11.0, 0, 142)], 2.4), [(-12.2, -3.4, 150.4), (-11.4, 4.0, 152.0)], dos([(-9.0, 0, 143), (-3.0, 0, 132), (3.0, 0, 122)], 2.2)])
    o.append(ruban(P, 1.6, "corset", "cuir_", (1, 0, 0), "auto", 0, .6, .3, 40, dehors=(0, 0, 130)))
    p = av([(-10.7, 0, 127.5)], 3.2)[0]
    o += tags(boucle4(p, (-.2, -1, 0), (1, 0, 0), 2.2, 1.9, "or_", .4), "chest")
    # Dos : lacage serre et piece cousue sur la chemise
    for i in range(5):
        z = 104 + i * 4.0
        P = dos([(-2.6, 0, z), (0, 0, z + 2.0), (2.6, 0, z + 4.0)], 3.2)
        o += tags([net(tube(P, .36, 5, M["fil"]), 26), net(tube(P * (-1, 1, 1) + (0, .25, 0), .36, 5, M["fil"]), 26)], "belly")
    o.append(applique(tv, D, 8.6, 135.0, 3.4, 3.8, 1.9, "lin2", "fil", .45, .3, (0, 1, 0), t="auto"))


def jupe_(o, k, tv, D, av, dos):
    """Jupe-pantalon a gros plis, chale raye noue sur la hanche, ceinture : epis noirs, corne a pierre, lien de paille."""
    for s, c_ in ((1, "l"), (-1, "r")):
        a, b = k.p + (0, .6, 15), k.h + (.6, -.4, 1.0)
        q = fourreau(a, b, (0, 1), ([0, .08, .35, .65, .88, 1], [15.4, 14.4, 13.2, 12.2, 11.0, 8.6]), "jupe", "or_", 7, 1.10, 26, 64, bord=.7, cotes=(1, 0), fronce=((.93, .06, 40, .8),), seed=3 + s, nv=17, dos=True)
        for th, t, w, h, m_ in (((.35, .22, 12, 14, "lin2"), (2.7, .50, 10, 11, "chale")) if s > 0 else ((-.10, .40, 9.5, 10, "chale"), (3.3, .20, 13, 12, "lin2"), (1.7, .30, 9, 13, "corset"))):
            for p in colle(q, a, b, th, t, w, h, m_, "cuir_"):                      # pieces cousues : le tablier de dix moissons
                k.membre(p, "auto", c_)
        k.membre(q, "auto", c_)
    ond = lambda P: .30 * np.clip((100 - P[:, 2]) / 45, 0, 1) ** 1.4

    def ch(u, w):                                                                  # chale : pointe basse derriere a gauche
        a = -.55 + (TAU - .75) * u
        r = np.interp(w, [0, .25, 1], [17.4, 21.6, 25.6]) + 1.1 * pli(a * 7) * w
        l = 9.0 + 27.0 * np.exp(-((a - 2.5) / .95) ** 2)
        return np.sin(a) * r, -1.0 - np.cos(a) * r * .86, 101.5 - l * w
    o.append(fixe(pan(ch, "chale", "or_", 12, 60, .6, .7, (0, -1, 80), "skirt", ond, (0, 1, 1, 1), "lin2", (.6, .25), 46, 9)))
    K, g = [], np.random.default_rng(5)
    for u in np.linspace(.01, .99, 74):                                            # franges
        p = A3(*[float(q) for q in ch(np.array(u), np.array(.995))])
        d = unit(A3(p[0], p[1] + 1, 0))
        l = g.uniform(3.6, 5.4)
        K.append(([p + (0, 0, .5), p + d * .2 - (0, 0, l * .3), p + d * g.uniform(-.1, .5) - (0, 0, l * .7), p + d * .3 + g.normal(0, .3, 3) - (0, 0, l)], .42, A3(.560, .330, .080), A3(.900, .640, .240), d))
    o.append(tag(poils(K), "skirt", ond))
    c = A3(-13.0, -14.6, 99.5)                                                      # noeud du chale
    o += tags(noue(tuple(c), (-.65, -.75, 0), (0, 0, 1), "chale", 1.5, (17, 13), "skirt", 2.4, "or_"), "skirt")
    q, G = tronc(k, D, -PI, PI, 101.5, 97.0, "cuirn", "cuir_", 3.3, 0, 41, 4, (1, 1, 0, 0), .5, 1.0, None, "pelvis")
    o.append(q)
    p = av([(0, 0, 99.2)], 4.8)[0]
    o += tags(boucle4(p, (0, -1, 0), (1, 0, 0), 3.6, 3.2, "or_", .6), "pelvis")
    # Gerbe d'epis noirs a gauche
    p = A3(16.6, -9.6, 97.0)
    o += epis_([(p + g.normal(0, .9, 3), unit(A3(.35 + .26 * x, -.22 + .22 * y, 1.0)), l) for x, y, l in ((0, 0, 25), (1, -.6, 23), (-1, -.8, 24), (.6, .9, 21), (-.6, .8, 26), (1.7, .1, 20), (.2, -1.7, 21), (-1.5, .2, 22))], 7, "pelvis")
    o += tags([anneau_(p + (.3, -.3, 1.6), (1, .3, 0), (0, 1, .1), 2.7, .9, "corde", 13, 6), anneau_(p + (.4, -.3, 3.2), (1, .3, 0), (0, 1, -.1), 2.6, .9, "corde", 13, 6)], "pelvis")
    # Corne de faucheur et sa pierre a droite
    c = A3(-19.6, 1.0, 95.5)
    P = [c, c + (-1.4, .2, -7), c + (-1.0, 1.6, -14), c + (.6, 4.6, -19.5)]
    o += tags([net(pointe(P, 3.5, .15, "corne", 14, 9, None, [1, .92, .62, .05]), 26), tour([(2.9, 1.2), (3.9, 1.0), (4.1, -1.0), (3.5, -1.8)], "or_", "z", c, 12), poutre([c + (.2, 0, -.6), c + (.6, -.2, 6.4)], [1.7, 1.3], [.95, .8], "pierre", (0, 1, 0), 4, 8, 3, 22), anneau_(c + (.6, 0, -6.4), (1, 0, 0), (0, 1, .1), 3.3, .4, "cuirn", 13, 5)], "pelvis")
    # Lien de paille roule derriere la hanche droite
    c = A3(-12.2, 19.6, 91.5)
    n = unit(A3(-.45, .9, 0))
    u = np.cross((0, 0, 1), n)
    a = np.linspace(0, TAU * 3.1, 60)
    X = c + u * (np.cos(a) * (5.0 + .10 * a))[:, None] + A3(0, 0, 1) * (np.sin(a) * (6.2 + .10 * a))[:, None] + n * (.35 * a / TAU + .8)[:, None]
    for b in range(2):
        t = unit(np.gradient(X, axis=0))
        w = np.cross(t, n)
        q = np.arange(60) * 1.25 + b * PI
        o.append(tag(net(tube(X + w * (np.cos(q) * .55)[:, None] + n * (np.sin(q) * .55)[:, None], .70, 5, M["corde"]), 30), "pelvis"))
    o.append(tag(ruban([c + (0, 0, 9.4) + n * -.6, c + (0, 0, 7.6) + n * 2.8, c + (0, 0, 3.6) + n * 2.4], 1.4, "cuirn", None, tuple(u), "pelvis", 0, .5, .3, 10), "pelvis"))


def bras_(o, k):
    """Mains et avant-bras bandes, tache d'or au bout des doigts, bracelet de paille."""
    for c_ in "lr":
        for q in bandage(k.vb, k.A, k.c, k.b, .02, .74 if c_ == "r" else .52, 7 if c_ == "r" else 5, 1.7, "bande", .5, 4 + (c_ == "l")):
            k.membre(q, "lowerarm_l", c_)
        for q in bandage(k.vb, k.A, k.c, k.c + (k.c - k.b) * .28, .0, .92, 4, 1.4, "bande", .45, 6):
            k.membre(q, "hand_l", c_)
    anneau_membre(k, k.vb, k.A, k.c, k.b, .60, 1.4, 1.1, "corde", None, .9, .3, "lowerarm_l", "l", 24)
    anneau_membre(k, k.vb, k.A, k.c, k.b, .84, 1.6, .9, "corset", "or_", .7, .3, "lowerarm_l", "r", 24)


def jambes(o, k):
    """Bas de laine rayes, sabots de bois bourres de paille, lanieres."""
    q = chairm_(k, TIBIA, lambda p: p[:, 2] > 8, TEINT, "auto", .45, "bas", "bas", .7)
    o.append(repere_etoffe(q, (0, 0), 6.0))
    F = chausse(k, "sabot_", "sombre", 13, 1.0, 1.16)
    bout(k, F, "sabot_", 14.0, 800)
    a = k.p
    for y, w_, m_ in ((-8.2, 1.6, "corset"), (-13.4, .8, "fer_c")):                 # bride de cuir cloutee, cercle de fer
        S_1 = [k.vj.onto(F, [(a[0], y, 3.4)], (-1, 0, 0), .5)[0]] + list(k.vj.onto(F, [(a[0] + x, y, 4.0) for x in (-3.4, 0, 3.4)], (0, 0, 1), .5)) + [k.vj.onto(F, [(a[0], y, 3.4)], (1, 0, 0), .5)[0]]
        k.membre(ruban(np.array(S_1), w_, m_, "or_" if w_ > 1 else None, (0, 1, 0), "foot_l", 0, .5, .25, 16, dehors=(a[0], y, 3.0)), "foot_l")
        if w_ > 1:
            for q in (S_1[0], S_1[-1]):
                k.membre(net(H.blob(tuple(q), (.9, .9, .9), "or_", sub=1), 20), "foot_l")
    g, K = np.random.default_rng(4), []
    for i in range(46):                                                            # paille dans les sabots
        a = i * TAU / 46
        n = A3(math.sin(a), -math.cos(a), 0)
        p = A3(k.p[0], k.p[1] - .5, 12.4) + n * A3(5.6, 6.4, 0)
        l = g.uniform(3.0, 5.5)
        K.append(([p - (0, 0, 1.5), p + n * .4 + (0, 0, l * .3), p + n * 1.2 + (0, 0, l * .7), p + n * g.uniform(1.2, 2.8) + (0, 0, l)], .34, PAILLE * g.uniform(.6, 1), PAILLEC * g.uniform(.7, 1.1), n))
    k.membre(poils(K), "foot_l")
    for z in (22, 30):
        anneau_membre(k, k.vj, k.L, k.p, k.g, (z - k.p[2]) / (k.g[2] - k.p[2]), 1.0, 1.2, "cuirn", None, .6, .3, "calf_l", "lr", 24)


if __name__ == "__main__":
    recule(1.06, 5)
    principal2(globals())
