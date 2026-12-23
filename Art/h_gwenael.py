"""Gwenael, le Cerf Couronne : roi des betes du Vieux-Rouvre, manteau de mousse, lance de tournoi en bois vivant (voir CHAMPIONS_60.md, 65).

Lancer : pool.ps1 'h_gwenael:croquis65' | 'h_gwenael:champion65' | 'h_gwenael:arme65'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from lot65 import *
from h_basile import gland_
from h_marla import colle_a
from h_cheneval import champignon, feuilles, racine

brancher(sys.modules[__name__])
SQUELETTE = "Manny"
ROUX, SOMBRE, CLAIR, CREME = A3(.250, .098, .038), A3(.075, .032, .018), A3(.420, .215, .100), A3(.700, .530, .340)
BOIS, IVOIRE = A3(.205, .118, .060), A3(.800, .640, .400)
MOUSSE, MOUSSE2 = A3(.040, .072, .018), A3(.210, .300, .060)
VERT, VERTC = A3(.075, .250, .040), A3(.330, .560, .100)


# ------------------------------------------------------------------ Matieres
def matieres_():
    veines()
    taches()
    matelas()
    dessin("couronne", [([(s * .06, -.10), (s * .30, .06), (s * .50, .34), (s * .42, .78)], [.045, .060, .050, .006], 1) for s in (1, -1)] + [([(s * .36, .12), (s * .62, .16), (s * .82, .40)], [.042, .036, .005], 1) for s in (1, -1)]
           + [([(s * .49, .40), (s * .68, .52), (s * .74, .74)], [.036, .028, .004], 1) for s in (1, -1)] + [([(s * .14, -.02), (s * .16, .22), (s * .06, .40)], [.036, .028, .004], 1) for s in (1, -1)]
           + [([(0, -.86), (0, -.45), (0, -.12)], [.012, .030, .040], 1)] + [([(0, -.36 - .16 * i), (s * .18, -.26 - .16 * i), (s * .34, -.30 - .16 * i)], [.02, .055, .006], 1) for s in (1, -1) for i in range(3)])
    mats3(velours=S_((.020, .098, .032)), doublure=S_((.150, .084, .030)), culotte=S_((.070, .052, .032)), gamb=S_((.120, .088, .046)), ruban=S_((.060, .330, .070)), rubanc=S_((.640, .500, .240)), fil=S_((.500, .370, .170)),
          ecorce=((.120, .066, .036), dict(rough=.62, edge=1.9, scale=.07, ao=7, bump=.20, cavity=.95)), bois1=((.340, .165, .062), dict(rough=.42, edge=1.8, scale=.06, ao=7, bump=.12, cavity=.95)), bois2=((.150, .064, .028), dict(rough=.46, edge=1.8, scale=.05, ao=7, bump=.16, cavity=.95)),
          or_=LAITON_((.620, .390, .100)), laiton=LAITON_((.520, .320, .085)), if_=((.340, .140, .050), dict(rough=.40, edge=1.9, scale=.05, ao=7, bump=.14, cavity=.95)), cuirb=CUIR_((.140, .066, .030)), cuirn=CUIR_((.050, .032, .024)),
          corne=((.050, .038, .034), dict(rough=.34, edge=1.6, scale=.06, ao=6, bump=.1, cavity=.9)), truffe=((.020, .016, .018), dict(rough=.22, edge=1.6, scale=.1, ao=5, bump=.15, cavity=.8)), feuille=S_((.075, .260, .045)),
          seve=GLOW_((.30, .95, .20)), seve2=GLOW_((.80, 1.0, .52)), iris=GLOW_((.34, .30, .030)), eclat=GLOW_((1.0, 1.0, .88)))
    brode("bois1", "veines", 13.0, (.150, .062, .026), None, .0, .85)
    brode("bois2", "veines", 10.0, (.060, .026, .014), None, .0, .8)
    brode("velours", "taches", 30.0, (.42, .55, .42), None, .0, .8, ton=True)
    brode("velours", "feuilles", 11.0, (.560, .360, .090), (1.8, 14.0), .7, .95, 1.0)
    brode("culotte", "taches", 24.0, (1.9, 1.7, 1.4), None, .0, .6, ton=True)
    brode("gamb", "matelas", 9.0, (.050, .034, .018), None, .0, .9)
    embleme("velours", "couronne", (41.0, 76.0), 62.0, (.720, .470, .120), .7, .4)
    for n, c in (("bois1", (.55, .30, .13)), ("bois2", (.30, .15, .08)), ("ecorce", (.26, .17, .10)), ("or_", (.80, .58, .22)), ("velours", (.05, .24, .09)), ("corne", (.14, .11, .10)), ("truffe", (.05, .04, .045)), ("seve", (.45, 1, .35)), ("seve2", (.85, 1, .65)), ("iris", (.75, .95, .25))):
        M[n].diffuse_color = (*c, 1)


# ------------------------------------------------------------------ La lance
def lance_():
    """Lance de tournoi qui pousse encore : brins tordus, seve dans les creux, garde en feuilles, epine d'or et de seve."""
    L = []
    R = [(0, 5.4), (.10, 5.0), (.55, 3.5), (1, 1.55)]
    tresses_(L, 13, 132, R, ("bois1", "bois2", "bois1"), 2.6, .60, .56, 60, 8, 3, .07)
    t = np.linspace(0, 1, 60)
    r = np.interp(t, *zip(*R))
    for i in range(3):                                                             # la seve coule entre les brins
        a = (i + .5) * TAU / 3 + 2.6 * TAU * t
        L.append(net(tube(np.stack([np.cos(a) * r * .86, np.sin(a) * r * .86, 13 + 119 * t], 1), r * .17 * (1 + .35 * np.sin(t * 40 + i * 2)), 5, M["seve"]), 0))
    # Talon : souche tournee, racines qui la serrent
    L.append(net(lathe([(1.7, -7.5), (2.8, -9), (4.2, -12), (4.6, -18), (4.0, -30), (3.4, -42), (3.9, -48), (4.9, -51), (4.4, -54), (2.0, -56), (.1, -56.5)][::-1], 12, M["bois2"], "talon"), 20))
    for i in range(4):
        a = i * TAU / 4 + np.linspace(0, 1.5, 12)
        z = np.linspace(-10, -50, 12)
        q = np.interp(z, [-50, -42, -30, -18, -10], [4.6, 3.7, 4.3, 4.9, 3.6])
        L.append(net(tube(np.stack([np.cos(a) * q, np.sin(a) * q, z], 1), [.9, 1.1, 1.2, 1.1, 1, .9, .9, .8, .8, .8, .7, .3], 6, M["bois1"]), 26))
    bagues(L, [(-9.4, 1.3, 3.8), (9.6, 1.5, 4.2), (-46.0, 1.2, 4.6)], "or_", seg=14)
    L.append(net(H.blob((0, 0, -57.0), (2.4, 2.4, 2.8), "or_", sub=2), 24))
    poignee(L, -7.8, 8.0, 1.85, "cuirb", "or_", 1.7, 1.0)
    # Garde : huit grandes feuilles de bois en deux rangs, ourlees d'or
    for rg, (n, l, w, z, inc, m_) in enumerate(((5, 17.0, 6.6, 15.5, .30, "bois2"), (5, 14.0, 5.6, 17.5, .52, "bois1"))):
        for i in range(n):
            a = (i + .5 * rg) * TAU / n + .3
            d = A3(math.cos(a), math.sin(a), 0)
            c = d * 3.4 + A3(0, 0, z)
            U, W = np.meshgrid(np.linspace(-1, 1, 9), np.linspace(0, 1, 11))
            lob = np.interp(W, [0, .2, .42, .52, .74, .84, 1], [.50, .95, 1.05, .86, .82, .50, .03])
            f = unit(d * math.cos(inc) - A3(0, 0, 1) * math.sin(inc) * .55)
            e = np.cross((0, 0, 1), d)
            G = c + f * (W * l)[..., None] + e * (U * lob * w)[..., None] + A3(0, 0, 1) * (3.4 * W ** 2.2 - 1.5 * U ** 2 + .5 * np.cos(U * 9) * (W < .9) * .4)[..., None]
            L.append(coque(G, m_, "or_", (0, 0, z - 30), .8, .55, .25, .16, -.5, 6, 7, False, (0, 1, 1, 1), True, angle=24, simple=True))
            L.append(net(tube([c + f * .5 + (0, 0, 1.2), c + f * l * .5 + (0, 0, 1.9), c + f * l * .95 + (0, 0, 3.6)], [.55, .42, .10], 5, M["or_"]), 24))
    # Bagues de croissance, noeuds, rameaux
    for z, rr in ((27, 6.0), (30, 5.9), (98, 3.3)):
        L.append(net(lathe([(rr * .84, z - 1.1), (rr, z - .6), (rr, z + .6), (rr * .84, z + 1.1)], 14, M["or_"], "bague"), 22))
    g = np.random.default_rng(5)
    F = []
    for i, z in enumerate((36, 47, 58, 69, 80, 90, 104, 113)):
        a = i * 2.39996 + .7
        rr = float(np.interp((z - 13) / 119, *zip(*R)))
        d = A3(math.cos(a), math.sin(a), 0)
        p, l = d * rr * 1.0 + A3(0, 0, z), 9.5 - .045 * z
        q = p + d * l * .55 + A3(0, 0, l * .75)
        L.append(racine([p - d * 1.2, p + d * l * .32 + (0, 0, l * .22), q], [rr * .30, rr * .20, .16], BOIS * 1.5, CLAIR * 1.2, 7, 6, .1, i))
        for _ in range(3):
            F.append((q + g.normal(0, .5, 3), unit(d * .5 + A3(0, 0, .9) + g.normal(0, .55, 3)), unit(d + g.normal(0, .4, 3)), g.uniform(5.0, 7.5), (VERT if g.random() < .5 else VERTC) * g.uniform(.8, 1.2)))
    q = feuilles(F, 3, "head")
    q.data.color_attributes.remove(q.data.color_attributes["skin"])
    L.append(q)
    # Fer : epine d'or a trois aretes autour d'un coeur de seve
    L.append(net(lathe([(1.5, 128), (2.9, 129.5), (3.3, 132), (2.6, 134.5), (1.4, 135.5)], 12, M["or_"], "virole"), 20))
    L.append(net(pointe([(0, 0, 134), (0, 0, 144), (0, 0, 157)], 1.9, .05, "seve", 11, 6, None, [.7, 1, .8, .45, .03]), 0))
    for i in range(3):
        a = i * TAU / 3
        d, e = A3(math.cos(a), math.sin(a), 0), A3(-math.sin(a), math.cos(a), 0)
        L += tranche([d * 1.6 + (0, 0, 132.5), d * 4.4 + (0, 0, 140), d * 3.2 + (0, 0, 150), d * .8 + (0, 0, 162)], [(0, .9), (.4, 1.7), (1, .05)], [(0, .9), (.4, 1.3), (1, .05)], [(0, .9), (.5, .8), (1, .1)], [(-1, .15, "or_"), (0, 1, "or_"), (1, .1, None)], 16, tuple(e), 18)
    # Ruban noue sous la garde et une clochette
    for l, w, sd, d in ((27, 2.1, 1, (.25, -.75, -.7)), (19, 1.7, 3, (-.3, -.85, -.45))):
        ruban_(L, (0, -5.0, 12.5), l, w, "ruban", "or_", sd, d)
    L += clochette((1.8, -7.6, 8.0), 2.0)
    return L


arme_seule = lance_


# ------------------------------------------------------------------ Tete
def tete_cerf():
    """Cerf elaphe : long chanfrein, larmier creuse, yeux ambre-vert, oreilles en feuille, colliers de poil."""
    e = lambda x, y, z: tuple(E0 + (x, y, z))
    v = Vol(E0 + (-13, -26, -19), E0 + (13, 15, 14), .21)
    w = v.new()
    w.add(ell(e(0, 3.0, 1.6), (7.2, 8.8, 7.4)))
    w.add(limb([e(0, -2, 1.0), e(0, -8.0, -2.2), e(0, -14.4, -6.2), e(0, -18.2, -8.6)], [6.0, 4.6, 3.35, 2.7]), 2.4)
    w.add(limb([e(0, 1, -5.6), e(0, -6.4, -8.8), e(0, -13.6, -11.4)], [5.0, 3.3, 1.9]), 1.2)
    w.add(mir(ell(e(4.4, -1.4, -3.8), (3.6, 5.4, 5.0))), 1.8)                       # joues plates
    w.add(mir(limb([e(1.5, -6.2, 3.7), e(4.5, -5.0, 4.7), e(7.4, -1.2, 4.2)], [1.1, 1.65, .9])), 1.0)
    w.sub(mir(ell(e(5.3, -5.8, 1.1), (2.2, 2.3, 1.75))), .7)
    w.add(limb([e(0, -7.4, 1.7), e(0, -12.5, -2.3), e(0, -17.4, -5.9)], [1.6, 1.35, 1.2]), 1.0)          # arete du nez
    w.add(ell(e(0, -18.7, -8.8), (3.0, 2.3, 2.5)), 1.1)
    w.add(mir(ell(e(2.0, -17.4, -10.2), (1.7, 2.6, 1.5))), .8)                      # babines
    w.sub(mir(limb([e(0, -21.2, -11.3), e(2.6, -18.0, -11.2), e(3.9, -12.6, -9.6), e(4.7, -8.8, -7.8)], [.34, .40, .36, .1])), .32)
    w.add(ell(e(0, -16.4, -12.5), (1.9, 2.5, 1.3)), .7)
    w.sub(mir(limb([e(4.0, -8.4, -.2), e(3.5, -11.0, -2.2)], [.42, .10])), .3)       # larmier
    w.add(mir(limb([e(2.7, 1.4, 6.6), e(3.5, 2.4, 10.8)], [2.5, 2.1])), 1.4)         # pivots
    v.nu = w.D
    o = v.mesh(w.D, M["crin"], 9600)
    tailler(o, 1.7, .45, 16, 3, lambda P: sstep(3.2, 1.8, np.hypot(np.abs(P[:, 0]) - 5.2, P[:, 2] - E0[2] - 1.0)) * (P[:, 1] < E0[1] - 2))

    def f(p):
        x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
        c = np.tile(ROUX * 1.12, (len(p), 1))
        c = melange(c, SOMBRE * 1.3, sstep(3.4, 1.2, x) * sstep(-1.0 + .55 * (y + 8), 1.0 + .55 * (y + 8), z) * sstep(-17.5, -15, y) * .85)      # chanfrein fonce
        c = melange(c, CLAIR * 1.15, sstep(2.5, 5.0, x) * sstep(1.0, -3.0, z) * sstep(-12, -6, y) * .75)                                # joues claires
        c = melange(c, CREME, np.exp(-(((x - 5.6) / 3.2) ** 2 + ((z - 1.0) / 2.7) ** 2)) * (y < -1.5) * .8)                              # lunettes pales
        c = melange(c, SOMBRE * .6, np.exp(-(((x - 5.5) / 2.1) ** 2 + ((z - 1.0) / 1.55) ** 2)) * (y < -2.5))                            # khol
        c = melange(c, SOMBRE * .8, sstep(.9, .3, np.hypot(x - 3.8 + (y + 9.6) * -.16, (z + 1.2) * .5 - (y + 9.6) * .38)) * (y < -7.8) * (y > -12) * .9)
        c = melange(c, A3(.115, .070, .055), sstep(-13.6, -16.5, y))                                                                       # museau gris brun
        c = melange(c, CREME * 1.05, np.exp(-((y + 15.4) / 1.5) ** 2) * sstep(1.4, 2.6, x) * .8)                                          # anneau clair derriere la truffe
        c = melange(c, CREME * 1.1, sstep(-10.9, -11.9, z) * sstep(-9, -12, y))                                                             # menton
        c = melange(c, SOMBRE * .4, np.exp(-((z + 11.1 - .22 * np.clip(-(y + 18), -9, 0) * -1) / .42) ** 2) * (y < -10) * .7)
        c = melange(c, CLAIR, sstep(-6.5, -9.5, z) * sstep(-8, 2, y) * .55)
        return c
    pelage(o, f)
    T = [net(o, 22)]
    vt = Vol(E0 + (-5, -25, -14), E0 + (5, -15, -3), .19)
    b = vt.new()
    b.add(ell(e(0, -20.2, -8.3), (2.7, 1.5, 1.9)))
    b.add(mir(ell(e(1.9, -19.7, -8.5), (1.35, 1.5, 1.45))), .7)
    b.sub(mir(limb([e(1.0, -22.2, -8.6), e(2.1, -21.4, -8.1), e(3.2, -20.0, -8.8)], [.62, .55, .15])), .25)
    b.sub(limb([e(0, -22.2, -9.0), e(0, -21.4, -10.6)], [.16, .22]), .2)
    T.append(net(tailler(vt.mesh(b.D, M["truffe"], 900), 1.3, .4), 30))
    r = np.random.default_rng(65)
    for s in (1, -1):
        T += oeil65(e(s * 5.05, -4.15, 1.05), (s * .66, -.74, .02), 1.85, "iris", .34, 1.35, (17, -27, 12, SOMBRE * .9), .74)
        T.append(meche4([e(s * 2.6, -7.6, 3.6), e(s * 4.8, -6.6, 5.0), e(s * 7.0, -3.4, 5.2), e(s * 8.2, -1.0, 4.6)], .75, SOMBRE * 1.4, ROUX, 7, (.4, 1, .9, .03), dehors=(s * .5, -.6, .6), ep=.5))
        T += oreille_(e, s, (s * 6.1, 4.4, 4.2), (s * .90, .20, .24), (s * .22, -.95, .16), 16.5, 4.7, 2.3, ROUX * .95, CREME * 1.05, SOMBRE * 1.2, 5, .7, .78, poils=5)
        for i in range(12):                                                        # favoris : le poil d'hiver commence sous la joue
            t = i / 11
            p = E0 + A3(s * (6.9 - .4 * t), -.6 + 3.4 * t + .7 * (i % 2), -.6 - 8.4 * t)
            q = p + A3(s * (2.0 + .5 * t), 2.2, -2.8 - 1.2 * t)
            z_ = q + A3(s * (.5 - .4 * t) + r.uniform(-.5, .5), 1.8, -4.0 - 1.4 * t)
            cc = (ROUX if i % 3 else CLAIR) * r.uniform(.8, 1.15)
            T.append(meche4([p, (p + q) / 2 + (s * .7, -.3, .4), q, z_], 1.7 * r.uniform(.8, 1.2), cc, (CLAIR if i % 2 else CREME * .85) * r.uniform(.9, 1.1), 6, (.6, 1, .95, .6, .02), dehors=(s, -.4, .2), ep=.42))
    for i in range(11):                                                            # toupet entre les bois
        x = (i - 5) / 5
        l = 6.5 - 2.2 * abs(x) + r.uniform(-.6, .6)
        T.append(meche4([e(x * 2.2, 1.2 + .5 * (i % 2), 8.4), e(x * 3.0, -2.6, 9.0 - .8 * abs(x)), e(x * 3.6, -5.6, 7.2 - abs(x)), e(x * 3.9 + r.uniform(-.4, .4), -6.6 - .10 * l, 7.4 - l * .75)], 1.25, ROUX * r.uniform(.6, .95), CLAIR * r.uniform(.8, 1.2), 7, (.6, 1.05, .9, .5, .03), dehors=(x * .3, -1, .5), ep=.5, vrille=r.uniform(-.3, .3)))
    for i in range(7):                                                             # barbiche
        a = (i - 3) / 3
        p = E0 + A3(a * 1.9, -12.6 + 1.2 * a * a, -12.6)
        T.append(meche4([p + (0, .5, .8), p + (a * .4, -.3, -1.6), p + (a * .8, .6, -4.6 + 1.2 * abs(a))], .95, CREME * r.uniform(.7, 1), CREME * 1.15, 6, (.7, 1.05, .9, .5, .03), dehors=(a * .4, -1, 0), ep=.45))
    K = []                                                                         # nuque : le poil descend du sommet du crane
    for i, a0 in enumerate(np.linspace(1.75, -.75, 11)):
        n = int(7 + 9 * math.sin(np.clip((1.9 - a0) / 2.7, 0, 1) * PI))
        for j_ in range(n):
            b_ = (j_ - (n - 1) / 2 + .5 * (i % 2)) * 2.5 / n
            d = A3(math.sin(b_), math.cos(b_) * math.cos(a0), math.cos(b_) * math.sin(a0))
            p = A3(0, 3.0, 1.6) + d * A3(7.2, 8.7, 7.3)
            t = unit(A3(d[0] * .3, .35, -1.0) - d * (A3(d[0] * .3, .35, -1.0) @ d))
            l = r.uniform(4.2, 6.2)
            cc = (ROUX if (i + j_) % 3 else SOMBRE * 1.8) * r.uniform(.65, 1.05)
            K.append((E0 + np.array([p - t * .6 - d * .3, p + t * l * .3 + d * .7, p + t * l * .68 + d * .9, p + t * l + d * .4]), 1.15 * r.uniform(.8, 1.2), cc, CLAIR * r.uniform(.5, .95), d))
    T.append(poils(K))
    # Couronne : bandeau d'or et feuilles de chene dressees
    TH = np.linspace(-1.5, 1.5, 34)[None]
    k_ = np.linspace(1, -1, 4)[:, None]
    B_ = enroule(v, w.D, e(0, 3.0, 0), e(0, 3.0, 10), TH, (7.0 + 1.0 * k_ - 1.8 * (np.abs(TH) / 1.5) ** 2) / 10, .35, 20, .6)
    T.append(coque(B_, "or_", None, e(0, 3, 4), .55, .3, .15, .15, -.3, 32, 3, False, (0, 0, 0, 0), True, angle=24))
    for i, h_ in ((16, 6.8), (11, 5.6), (22, 5.6), (6, 4.6), (27, 4.6)):
        p = B_[0, i]
        n = unit(p - A3(*e(0, 3, 0)) - (0, 0, p[2] - e(0, 0, 0)[2]))
        T += feuille65(p + n * .5 - (0, 0, .8), unit(n * .35 + A3(0, 0, 1)), n, h_, "or_", "bois2")
    T += [net(q, 22) for q in cabochon(tuple(B_[1:3, 16:18].mean((0, 1)) + (0, -.9, 0)), 1.35, 1.6, "seve", "or_", (0, -1, .25), 1.0, 14, .5)]
    T = [tag(q, "head") for q in T]
    log("tete")
    return v, T


BRANCHES = [([(3.9, .8, 11.6), (6.2, -5.6, 12.6), (8.4, -12.0, 17.6), (8.2, -14.8, 24.0)], 1.45), ([(9.4, 5.8, 17.0), (15.4, .2, 18.6), (20.0, -5.0, 24.6), (20.2, -6.6, 30.4)], 1.35),
            ([(24.5, 9.4, 28.6), (32.0, 5.6, 30.4), (39.0, 2.0, 35.6), (41.0, .4, 42.4)], 1.40), ([(32.6, 5.6, 42.6), (38.0, 6.0, 47.4), (40.6, 4.6, 55.0)], 1.25), ([(32.2, 3.0, 49.0), (25.6, 5.4, 53.0), (22.6, 6.4, 60.4)], 1.2), ([(32.0, 6.6, 39.6), (33.4, 13.6, 43.0), (33.8, 18.6, 50.0)], 1.15)]


def ramure(s):
    """Un bois entier : merrain, six andouillers, rubans et clochettes. A droite, l'andouiller de fer est casse et chausse d'or."""
    e = lambda q: E0 + A3(s * q[0], q[1], q[2])
    k = 1.0 if s > 0 else .96
    K = [(3.4, 2.2, 9.6), (7.4, 5.0, 14.8), (16.0, 8.8, 21.4), (26.4, 9.2, 30.0), (32.2, 6.0, 41.0), (31.8, 1.4, 51.4), (29.0, -2.6, 60.0 * k)]
    o = [racine([e(q) for q in K], [2.6, 2.35, 2.15, 2.0, 1.7, 1.2, .14], BOIS * 1.15, IVOIRE, 28, 8, .06, 3 + s, .15)]
    g = np.random.default_rng(12 + s)
    for i, (P, r) in enumerate(BRANCHES):
        if s < 0 and i == 0:
            P = P[:3]
            o.append(racine([e(q) for q in P], [r * .85, r, r * .80], BOIS * 1.2, None, 8, 8, .06, i))
            a, b = e(P[1]), e(P[2])
            d = unit(b - a)
            o += [net(tube([b - d * 2.2, b - d * 1.8, b + d * .6, b + d * 1.4, b + d * 2.6], [1.45, 1.7, 1.6, 1.0, .06], 9, M["or_"]), 24)]
            continue
        o.append(racine([e(q) for q in P], [r * .9, r, r * .72, .12], BOIS * 1.25, IVOIRE, 13, 8, .06, 20 + i))
    # Meule : couronne de perles a la base, un peu de mousse
    c, d = e((3.6, 2.4, 10.6)), unit(e(K[1]) - e(K[0]))
    u = unit(np.cross(d, (0, 1, .1)))
    for i in range(11):
        a = i * TAU / 11
        o.append(pelage(net(H.blob(tuple(c + (u * math.cos(a) + np.cross(d, u) * math.sin(a)) * 2.7), (.85, .85, .75), "crin", sub=1), 20), lambda p: np.tile(BOIS * 1.4, (len(p), 1))))
    o.append(mouton([e((8.0, 5.8, 17.2)), e((14.0, 8.6, 22.0)), e((20.0, 9.8, 26.6))], 1.0, .85, 46, 900, MOUSSE * 1.4, MOUSSE2, 5 + s, "head", .34, (.4, 1, .9, .3)))
    # Rubans noues et clochettes
    B = {"trez": BRANCHES[2][0][1], "bez": BRANCHES[1][0][2], "haut": BRANCHES[3][0][1], "mer": K[3], "dos": BRANCHES[4][0][1]}
    R = [("trez", 25, "ruban", 1.9), ("mer", 34, "rubanc", 1.7), ("bez", 17, "ruban", 1.5), ("haut", 20, "rubanc", 1.5), ("dos", 23, "ruban", 1.6)]
    for i, (n, l, m_, w_) in enumerate(R if s > 0 else [R[0], R[2], R[1], R[4]]):
        p = e(B[n])
        l = l * g.uniform(.85, 1.15)
        o.append(net(tailler(H.blob(tuple(p + (0, 0, -.2)), (2.2, 2.2, 1.7), m_, sub=2), 1.3, .7), 24))
        for q in (1, -1):
            x = g.uniform(1.0, 2.6) * q
            o.append(ruban([p + (0, -.6, 0), p + (x * .6, -1.6 * q - .6, -l * .25), p + (x * 1.3, .8 * q, -l * .62), p + (x * 1.0 + s, 1.6 * q, -l * (1 if q > 0 else .72))], w_, m_, None, (1, .3 * q, 0), "head", 0, .3, .28, 13, [.5, .9, 1, 1.05, 1.0], vrille=[0, .5 * q, -.3 * q, .5 * q]))
    for n, l, r in (("trez", 5.0, 2.5), ("mer", 7.5, 2.9), ("bez", 4.5, 2.2), ("haut", 6.0, 2.3))[:4 if s > 0 else 3]:
        p = e(B[n]) + A3(s * 1.0, -.8, -1.2)
        o.append(net(tube([p, p + (0, 0, -l)], [.22, .22], 4, M["fil"]), 0))
        o += clochette(p + (0, 0, -l - r * 1.3), r)
    return [tag(q, "head") for q in o]


# ------------------------------------------------------------------ Corps
def sabot(k):
    """Pied fourchu : boulet fourni, deux onglons sombres, ergots."""
    a = k.p
    v = Vol((a[0] - 11, -20, -.5), (a[0] + 12, 14, 26), .32)
    w = v.new()
    w.add(limb([a + A3(0, .6, 15), a + A3(0, .4, 6), (a[0], a[1] - 1.0, 7.4)], [5.6, 5.0, 5.4]))
    fur = v.mesh(np.maximum(w.D, 5.6 - v.Z + .10 * v.Y).astype(np.float32), M["crin"], 1500)
    L = [(net(pelage(tailler(fur, 2.2, .6, 18, 4), lambda p: np.tile(SOMBRE * 1.6, (len(p), 1))), 24), "calf_l")]
    for dx, y1 in ((-2.75, -12.2), (2.75, -12.8)):
        q = v.new()
        q.add(limb([(a[0] + dx * .92, a[1] + 1.6, 5.0), (a[0] + dx, -5.2, 4.6), (a[0] + dx * 1.18, y1, 1.8)], [4.1, 4.2, 2.3]))
        D = smax(np.maximum(q.D, .05 - v.Z), ((v.X - a[0]) * (-1 if dx > 0 else 1) + .28).astype(np.float32) * np.ones(v.n, np.float32), .5)
        D = np.maximum(D, v.Z - (8.4 + .25 * v.Y))
        L.append((net(tailler(v.mesh(D.astype(np.float32), M["corne"], 620), 2.6, .8, 16, 2), 20), "foot_l"))
        for z, m_ in ((2.0, .10),):                                               # stries de croissance
            pass
        L.append((net(pointe([(a[0] + dx * .7, a[1] + 5.6, 7.4), (a[0] + dx * .8, a[1] + 7.2, 5.0), (a[0] + dx * .8, a[1] + 6.8, 2.8)], 1.3, .1, "corne", 7, 6, None, [1, .9, .1]), 22), "foot_l"))
    g = np.random.default_rng(8)
    K = []
    for i in range(3):
        for j_ in range(17):
            t = (j_ + .5 * (i % 2)) * TAU / 17
            n = A3(math.sin(t), -math.cos(t), 0)
            p = A3(a[0], a[1] - 1.0, 11.5 - 1.7 * i) + n * A3(4.7, 5.0, 0)
            l = g.uniform(5.0, 7.0) * (1.25 if n[1] > .4 else 1)
            c = (SOMBRE * 1.7 if i % 2 else ROUX * .8) * g.uniform(.8, 1.2)
            K.append(([p + (0, 0, .8), p + n * 1.3 - (0, 0, l * .3), p + n * 2.0 - (0, 0, l * .68), p + n * 1.6 - (0, 0, l)], 1.25, c, CLAIR * g.uniform(.5, .95), n))
    L.append((poils(K), "foot_l"))
    return L


def champion65():
    reset()
    rig("Manny")
    matieres_()
    bd.PLANS.clear()
    bd.PLANS.update(culotte=10.0, bois1=10.0, bois2=10.0, ecorce=7.0)
    o = []
    k = Chair(o, "homme", {"pelvis": 1.06, "spine": 1.10, "chest": 1.14, "clav": 1.12, "neck": 1.42, "upper": 1.16, "fore": 1.20, "mi": 1.12, "hand": 1.08, "thigh": 1.08, "shin": 1.08})
    carrure(k, 3.4, 1.10)
    v, T = tete_cerf()
    tv, D = k.vt, k.T
    fu = lambda p: melange(np.tile(ROUX, (len(p), 1)), SOMBRE * 1.3, sstep(2, 8, p[:, 1]) * .7)
    for z, g_, r_, t in ((TRONC + TETE, lambda p: (p[:, 2] < E0[2] - 5) & (p[:, 2] > 140) & ((p[:, 2] < 153) | (np.abs(p[:, 0]) < 12)), .15, "auto"), (BRAS + AVANT, None, .24, "auto"), (TIBIA, lambda p: p[:, 2] > 8, .14, "auto")):
        q = k.peau(z, g_, "crin", nom="poil")
        apply_mod(q, "DECIMATE", ratio=r_)
        o.append(tag(net(pelage(q, fu), 26), t))
    o += patte_(k, 1, SOMBRE * 1.5, "corne", .36, 1.9, .80) + patte_(k, -1, SOMBRE * 1.5, "corne", .36, 1.9, .70, poing_=True)
    # Criniere d'hiver : cou et poitrail
    ax0, ax1 = A3(0, .6, 143), A3(0, .8, 163)
    g = np.random.default_rng(3)
    K = []
    for i, z in enumerate(np.linspace(163, 144, 9)):
        f_ = i / 8
        n = 26 + 3 * i
        for j_ in range(n):
            a = (j_ + .5 * (i % 2) + g.uniform(-.25, .25)) * TAU / n
            d = A3(math.sin(a), -math.cos(a), 0)
            av = .5 + .5 * math.cos(a)
            R = np.interp(z, [140, 146, 150, 156, 164], [15.5, 13.2, 10.6, 9.2, 8.8]) * (1 + .10 * av)
            p = A3(0, .4 - 1.0 * av * (1 - f_), z) + d * R
            l = g.uniform(6.6, 9.6) * (1 + .55 * av * f_)
            c = melange((ROUX * .85)[None], (CLAIR * .8)[None], np.array([av * .8]))[0] * g.uniform(.65, 1.15)
            K.append(([p + (0, 0, 1.0), p + d * 1.5 - (0, 0, l * .30), p + d * 2.6 - (0, 0, l * .68), p + d * (2.6 + .8 * f_) - (0, 0, l)], 1.10 * g.uniform(.75, 1.25), c, (CREME if g.random() < .30 + .35 * av else CLAIR) * g.uniform(.75, 1.05), d))
    o.append(tag(poils(K), "neck"))
    # Gambison matelasse sous le bois
    o.append(repere_etoffe(chairm_(k, TRONC, lambda p: (p[:, 2] > 88) & (p[:, 2] < 147), CREME, "auto", .36, "gamb", "gambison", 1.0)))
    plastron(o, k, tv, D)
    bras_(o, k)
    jambes(o, k, tv, D)
    manteau_(o, k, tv, D)
    for s in (1, -1):
        o += ramure(s)
    o += [to_hand(q, -1) for q in incline(lance_(), (-.25, .13, .95))]
    log("corps")
    return o, T


def plastron(o, k, tv, D):
    """Plastron de bois sculpte : deux ecus de poitrine, trois lames de ventre, ramure d'or en relief autour d'un coeur de seve."""
    ouv = 1.24
    zt = lambda a: 143.0 - 7.0 * np.exp(-(a / .42) ** 2) - 12.0 * sstep(.75, 1.24, np.abs(a))
    zb = lambda a: 117.0 - 5.0 * np.exp(-(a / .55) ** 2) + 3.5 * sstep(.6, 1.24, np.abs(a))
    sculpte = lambda u, w: .75 * np.exp(-((u - .5) / .018) ** 2) + .42 * pli((w * 5.2 - np.abs(u - .5) * 7.5) * TAU) * sstep(.03, .08, np.abs(u - .5)) * sstep(.5, .40, np.abs(u - .5))
    q, G = tronc(k, D, -ouv, ouv, zt, zb, "bois1", "or_", 2.0, 0, 35, 15, (1, 1, 1, 1), 1.0, 1.2, (.8, .35), relief=sculpte)
    o.append(q)
    ecu = q
    for i in range(3):                                                             # lames du ventre, chacune sous la precedente
        z = 116.5 - 6.2 * i
        q, _ = tronc(k, D, -PI, PI, z + 1.0, lambda a, z=z: z - 7.0 - 2.0 * np.exp(-(a / .5) ** 2), "bois2" if i % 2 == 0 else "bois1", "or_", np.linspace(1.3, 3.1, 5)[:, None], 0, 43, 5, (0, 1, 0, 0), .6, .9, None, "belly")
        o.append(q)
    pt = lambda x, z, e=.2: colle_a(ecu, [(x, 0, z)], (0, -1, 0), e)[0]
    for s in (1, -1):                                                              # ramure d'or sculptee dans le bois
        for P, r in (([(1.2, 127.5), (5.0, 129.0), (9.6, 133.0), (9.0, 139.0)], .85), ([(5.2, 129.2), (9.6, 127.6), (13.6, 129.8), (15.0, 134.0)], .70), ([(3.2, 128.4), (3.6, 132.6), (5.6, 136.4)], .62), ([(1.0, 122.5), (5.4, 122.0), (10.0, 124.2), (13.4, 123.2)], .70), ([(6.6, 122.6), (8.6, 119.6), (11.6, 118.8)], .55)):
            Q = np.array([pt(s * x, z, .15) for x, z in spline([(x, 0, z) for x, z in P], 12)[:, (0, 2)]])
            o.append(tag(net(tube(Q, r * np.interp(np.linspace(0, 1, 12), [0, .15, .6, 1], [.7, 1, .8, .06]), 6, M["or_"]), 24), "chest"))
        for x, z, a in ((4.6, 118.6, .5), (12.6, 137.6, -.6)):
            p = pt(s * x, z, .5)
            o += tags(feuille65(p, unit(A3(s * math.sin(a), -.05, -math.cos(a))), (0, -1, .1), 5.0, "bois2", "or_"), "chest")
    p = pt(0, 126.0, .1)
    o += tags([net(q, 22) for q in cabochon(tuple(p), 3.0, 4.0, "seve", "or_", (0, -1, .08), 1.8, 18, 1.1)], "chest")
    o += tags([net(q, 22) for q in cabochon(tuple(p + (0, -1.5, .3)), 1.3, 1.9, "seve2", None, (0, -1, .08), .9, 12)], "chest")
    for s in (1, -1):                                                              # charnieres de cuir sur le flanc
        for z in (131, 123.5):
            Q = [enroule(tv, D, (0, -1, 70), (0, -1, 170), np.array([[s * a]]), np.array([[(z - 70) / 100]]), 3.6, 34, 0)[0, 0] for a in (1.05, 1.26, 1.52, 1.80)]
            o.append(ruban(Q, 1.5, "cuirn", None, (0, 0, 1), "chest", 0, .5, .3, 12, dehors=(0, -1, z)))
            o += tags(boucle4(Q[1] + unit(A3(s, 0, 0)) * .6, (s, 0, 0), (0, 1, 0), 1.5, 1.9, "or_", .32), "chest")


def bras_(o, k):
    """Bracelets d'ecorce, garde-bras de bois a gauche, lacets a droite, epauliere de bois et champignons."""
    k.membre(poils_membre(k.vb, k.A, k.b, k.a, (.02, .92), 11, 7, 6.0, 1.45, ROUX * .95, CLAIR, 4), "upperarm_l")
    k.membre(poils_membre(k.vb, k.A, k.c, k.b, (.76, 1.02), 11, 3, 4.6, 1.3, ROUX * .85, CLAIR, 5), "lowerarm_l")
    for t in (.30, .42):
        anneau_membre(k, k.vb, k.A, k.b, k.a, t, 1.5, 1.5, "cuirn", "or_", .7, .35, "upperarm_l", "r", 20)
    lames_bras(k, "bois1", "or_", .06, .84, 3, 1.0, 1.9, bord=.6, pt=2.0)
    for t in (.14, .40, .66):
        anneau_membre(k, k.vb, k.A, k.c, k.b, t, .9, .9, "cuirn", None, .6, .3, "lowerarm_l", "lr", 18)
    f_, S, nn_ = epauliere_(k, "l", 4, 6.0, "bois1", "or_", "bois2", 1.22, 8.8, -7.6, 2.4, 1.14, 1.1, .9, bas_="bois2")
    g = np.random.default_rng(6)
    for u_, s_, r in ((.30, -4.0, 1.9), (.40, -1.6, 1.3), (.24, 0.2, 1.1), (.70, -5.0, 1.5), (.76, -2.6, 1.0)):
        p = f_(u_, s_, 1.2)
        for q in champignon(p, unit(p - (S - nn_ * 6)), r, r * 1.5, A3(.72, .42, .12), int(g.integers(99))):
            k.membre(q, "pad_l", "l")


def jambes(o, k, tv, D):
    """Ceinturon, tassettes en ecailles de bois, pan royal, chausses cousues, greves d'ecorce, sabots."""
    q, G = tronc(k, D, -PI, PI, 99.5, 92.5, "cuirn", "or_", 3.0, 0, 45, 4, (1, 1, 0, 0), .55, 1.1, None, "pelvis")
    o.append(q)
    p = tv.onto(D, [(0, 0, 96)], (0, -1, 0), 4.6)[0]
    o += tags(feuille65(p + (0, -.6, 4.4), (0, 0, -1), (0, -1, 0), 9.5, "or_", "bois2"), "pelvis")
    o += tags(gland_(p + (3.4, -.9, -2.6), (.2, -.1, -1), 1.5) + gland_(p + (-3.2, -.9, -3.4), (-.2, -.1, -1), 1.35), "pelvis")
    for i, x in enumerate((-15, -10, 10, 15)):
        c = tv.onto(D, [(x, 0, 96)], (0, -1, 0), 4.3)[0]
        o.append(tag(net(H.blob(tuple(c), (1.0, .8, 1.0), "or_", sub=2), 22), "pelvis"))
    ond = lambda P: .22 * np.clip((96 - P[:, 2]) / 50, 0, 1) ** 1.4
    for rg, (z0, h_, n, r0, m0) in enumerate(((94.0, 25.0, 13, 17.0, "ecorce"), (95.0, 15.5, 13, 18.6, "bois1"))):       # deux rangs d'ecailles sur les hanches
        for i in range(n):
            a = (i + .5 * rg + .5) * TAU / n
            if abs(math.atan2(math.sin(a), math.cos(a))) < .42:
                continue

            def ec(u, w, a=a, z0=z0, h_=h_, r0=r0, n=n):
                x = u * 2 - 1
                b = a + x * (PI / n) * 1.12 * np.interp(w, [0, .55, .85, 1], [1, 1, .78, .10])
                r = r0 + 4.6 * w + .9 * (1 - x * x)
                return np.sin(b) * r, -1.2 - np.cos(b) * r * .86, z0 - h_ * w
            o.append(ecaille(ec, m0 if (i + rg) % 3 else "bois2", "or_" if rg else "cuirb", (0, -1, 80), t="skirt", wave=ond))
    for s, l, w_ in ((-1, 42, 9.6), (1, 50, 10.5)):                                # pan royal devant et derriere
        def pn(u, w, s=s, l=l, w_=w_):
            x = u * 2 - 1
            y = s * (17.0 + 5.2 * w ** 1.2 + 1.3 * (1 - x * x)) - 1.4 + .8 * pli(x * 6 + 2) * w * s
            return x * w_ * (.80 + .30 * w), y, 96 - (l - 5.0 * np.abs(x) ** 1.5 * (w > .5) * w + 3.0 * (np.abs(x) < .5) * (1 - np.abs(x) * 2)) * w
        o.append(pan(pn, "velours", "or_", 20, 13, .5, 1.0, (0, 0, 80), "skirt", lambda P: .35 * np.clip((96 - P[:, 2]) / 50, 0, 1) ** 1.4, (0, 1, 1, 1), "doublure", (.7, .3), 12, 16))
    F = k.L
    jambe_(k, "culotte", ((-.02, .12, .45, .80, 1.0), (1.0, 1.6, 1.5, 1.5, 1.2)))
    for a in (1.75, -1.6):
        couture_jambe(k, F, a, "fil", 2.6, 30, 86)
    piece_jambe(k, F, 60, 74, -.75, .55, "cuirb", "cuirn", 3.3, "l", "thigh_l", a="g", b="h", bombe=.3)
    piece_jambe(k, F, 58, 72, 2.2, 3.7, "gamb", "cuirb", 3.3, "r", "thigh_l", a="g", b="h", bombe=.3)
    jambiere(k, F, "bois1", "or_", 13, 45, 1.75, 1.6, 1.4, 6.5, .8, fil=None)
    for i, (z0, z1) in enumerate(((14, 25), (23, 35), (33, 43))):                    # molletiere d'ecorce derriere
        piece_jambe(k, F, z0, z1, 1.72, 4.56, "ecorce" if i % 2 else "bois2", "cuirb", 1.2 + .25 * i, "lr", "calf_l", 11, 4, .7, .5, bombe=.4)
    sangles_nettes(k, F, (19, 37), "cuirn", "or_", 1.0)
    for q, t in sabot(k):
        k.membre(q, t)


def manteau_(o, k, tv, D):
    """Manteau royal : velours brode, traine en feuilles, grand col de mousse vivante, agrafe a deux feuilles."""
    g = np.random.default_rng(4)
    lob = lambda u: 3.6 * np.abs(np.sin(np.asarray(u) * PI * 9)) ** .7 + 2.5 * np.sin(np.asarray(u) * 7 + 1)
    o.append(fixe(cape3("velours", "or_", 151.5, 15, 20.0, 41, 16.0, 40, 3.2, 1.45, 4, lambda u: -lob(u), "doublure", 1.1, None, 7, nu=64, nv=17)))
    P = [(-12.5, -12.5, 143.5), (-21.0, -5.5, 148.0), (-21.5, 4.0, 151.0), (-13.0, 11.5, 153.5), (0, 14.0, 154.5), (13.0, 11.5, 153.5), (21.5, 4.0, 151.0), (21.0, -5.5, 148.0), (12.5, -12.5, 143.5)]
    n = len(o)
    o.append(mouton(P, 3.9, 1.75, 230, 4600, MOUSSE * 1.5, MOUSSE2 * .95, 7, "chest", .46, (.55, 1, 1.05, 1, 1.05, 1, .55)))
    F = []
    S = spline(P, 60)
    for i in range(46):                                                            # feuilles et brins qui depassent de la mousse
        p = S[int(g.integers(4, 56))]
        d = unit(A3(p[0], p[1] - 1, 0))
        F.append((p + d * g.uniform(2.5, 4.6) + (0, 0, g.uniform(-3.5, 2.5)), unit(d * .7 + A3(0, 0, -.65) + g.normal(0, .4, 3)), unit(d + A3(0, 0, .7) + g.normal(0, .3, 3)), g.uniform(5.0, 8.5), (VERT if g.random() < .55 else VERTC if g.random() < .6 else A3(.62, .40, .06)) * g.uniform(.75, 1.2)))
    o.append(feuilles(F, 9, "chest"))
    for i in (9, 17, 26, 45, 50):
        p = S[i]
        d = unit(A3(p[0], p[1] - 1, 0) * .5 + (0, 0, 1))
        for x in range(1 + (i % 2)):
            o += tags(champignon(p + d * 4.2 + g.normal(0, .9, 3), d, g.uniform(1.0, 1.8), 2.6, A3(.70, .40, .11), i + x), "chest")
    for s in (1, -1):                                                              # agrafes et chaine de glands
        c = A3(s * 11.5, -16.6, 142.0)
        o += tags(feuille65(c + (0, 0, 4.0), (s * -.25, -.1, -1), (0, -1, .2), 9.0, "or_", "bois2"), "chest")
        o += tags([net(q, 22) for q in cabochon(tuple(c + (0, -1.0, .6)), 1.7, 1.7, "seve", "or_", (0, -1, .15), 1.1, 14, .55)], "chest")
    o += tags(chaine_([(-11, -17.2, 140.5), (-5, -18.0, 136.6), (0, -18.4, 135.4), (5, -18.0, 136.6), (11, -17.2, 140.5)], 1.15, "or_", .6), "chest")


if __name__ == "__main__":
    recule(1.13, 11)
    principal2(globals())
