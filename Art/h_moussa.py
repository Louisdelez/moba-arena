"""Moussa, le Belier des Orages : belier d'Ombare, cornes enroulees cerclees de cuivre, laine sombre pleine d'etincelles, tenue de tambour-major, deux mailloches de fer (voir CHAMPIONS_60.md, 78).

Lancer : pool.ps1 'h_moussa:croquis78' | 'h_moussa:champion78' | 'h_moussa:arme78'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from lot76 import *
from h_basile import tronc
from h_marla import colle_a

brancher(sys.modules[__name__])
_coque = bd._coque

SQUELETTE = "Manny"
LAINE0, LAINE1, LAINE2 = A3(.022, .022, .034), A3(.120, .125, .175), A3(.260, .290, .380)      # creux, boucles, bouts charges
POIL0, POIL1, MUFLE = A3(.070, .050, .046), A3(.235, .178, .152), A3(.430, .350, .315)
TE = A3(0, -4.6, 171.0)


def matieres_():
    taches()
    tissage()
    dessin("orage", [([(-.10, .90), (.22, .30), (-.16, .16), (.16, -.40), (-.06, -.92)], [.05, .10, .085, .07, .004], 1)] + [([(s * .34, .62), (s * .62, .20), (s * .56, -.30), (s * .28, -.62)], [.012, .055, .055, .012], 1) for s in (1, -1)]
           + [([(s * .74, .36), (s * .90, .0), (s * .74, -.36)], [.010, .042, .010], 1) for s in (1, -1)])
    motif_frises("galon", [(.08, .16, "plein", 1, 1), (.24, .76, "chevron", 5, 1), (.84, .92, "plein", 1, 1)], 512)
    mats3(indigo=S_((.030, .036, .150), lo=.45, hi=1.7), indigo2=S_((.046, .052, .135), lo=.45, hi=1.9), doublure=S_((.420, .215, .095)), galon_=S_((.360, .165, .060)), fil=S_((.620, .400, .190)), parch=S_((.560, .480, .350), lo=.6, hi=1.3),
          cuirb=CUIR_((.120, .058, .034)), cuirn=CUIR_((.042, .032, .036)), blanc=CUIR_((.400, .350, .280)), cuivre=LAITON_((.620, .270, .115)), cuivre2=LAITON_((.350, .145, .070)),
          corne=((.055, .046, .050), dict(rough=.34, edge=1.6, scale=.06, ao=6, bump=.1, cavity=.9)), spire=((.215, .165, .130), dict(rough=.42, edge=1.8, scale=.07, ao=8, bump=.14, cavity=1.0)), fut=((.035, .045, .190), dict(laque=1)),
          iris=GLOW_((.09, .34, .62)), eclat=GLOW_((1.0, 1.0, 1.0)))
    braise_("etin", (.16, .58, 1.0))
    braise_("etin2", (.70, .90, 1.0))
    acier_("fer_m", (.120, .122, .140), rough=.38, lo=.42, hi=2.2, edge=2.3, bump=.12, scale=.06)
    acier_("fer_p", (.330, .335, .360), rough=.28, lo=.6, hi=1.5)
    brode("indigo", "taches", 28.0, (.55, .55, .62), None, .0, .7, ton=True)
    brode("indigo2", "taches", 24.0, (.50, .50, .58), None, .0, .75, ton=True)
    brode("galon_", "galon", 3.6, (.720, .360, .140), None, .5, .9)
    brode("indigo", "galon", 5.0, (.620, .280, .105), (1.2, 6.2), .5, .9)
    for n, c in (("cuivre", (.80, .46, .26)), ("cuivre2", (.52, .28, .17)), ("indigo", (.10, .12, .34)), ("indigo2", (.08, .09, .20)), ("fer_m", (.27, .28, .31)), ("fer_p", (.52, .53, .56)), ("spire", (.42, .35, .29)), ("corne", (.15, .13, .14)), ("fut", (.11, .14, .38)), ("etin", (.35, .75, 1)), ("etin2", (.8, .95, 1)), ("parch", (.74, .68, .55)), ("iris", (.35, .78, 1)), ("galon_", (.68, .40, .22))):
        M[n].diffuse_color = (*c, 1)


# ------------------------------------------------------------------ Les mailloches
def mailloche(i=0):
    """Mailloche de fer : manche court, tete en bulbe a huit cotes, deux cercles de cuivre, l'orage pris dedans."""
    L = [poutre([(0, 0, -21), (0, 0, -6), (0, 0, 14), (0, 0, 34)], [1.9, 1.7, 1.8, 2.4], [1.9, 1.7, 1.8, 2.4], "fer_m", (1, 0, 0), 2.4, 8, 12, 20)]
    poignee(L, -11, 11, 1.85, "cuirb", "cuivre", 1.8, 1.05)
    bagues(L, [(-20.5, 1.4, 3.0), (-12.8, 1.1, 2.7), (13, 1.2, 2.8), (24, 1.1, 2.9)], "cuivre2", seg=10)
    L.append(net(lathe([(.05, -29), (1.6, -28), (2.9, -25.6), (3.1, -23.6), (2.2, -21.6)], 8, M["cuivre"], "pommeau", smooth=False), 14))
    L.append(anneau_((0, 0, -30.0), (0, 1, 0), (0, 0, 1), 1.7, .42, "cuivre2", 15, 5))
    # Tete : noyau de lumiere, huit cotes de fer
    L.append(net(lathe([(.05, 34), (5.0, 35.5), (8.4, 41), (9.4, 47), (8.6, 53.5), (5.6, 58.6), (.05, 60.5)], 16, M["etin"], "noyau"), 0))
    for k_ in range(8):
        a = (k_ + .5) * TAU / 8
        d, e = A3(math.cos(a), math.sin(a), 0), A3(-math.sin(a), math.cos(a), 0)
        prof = [(3.2, 32.6), (6.8, 35.2), (10.2, 41), (11.3, 47), (10.4, 53.6), (6.8, 59.4), (2.6, 61.6)]
        P = [d * r + (0, 0, z) for r, z in prof]
        q = poutre(P, [1.5, 2.5, 3.40, 3.65, 3.4, 2.4, 1.1], [1.5], "fer_m", tuple(d), 4, 9, 13, 20)
        L.append(tailler(q, 3.0, .5, 14, 3 + k_))
    for z, r, m_ in ((41.2, 11.7, "cuivre"), (53.2, 11.8, "cuivre"), (35.6, 8.6, "cuivre2"), (59.2, 8.4, "cuivre2")):
        L.append(net(lathe([(r - 1.6, z - 1.3), (r + .5, z - 1.1), (r + .9, z), (r + .5, z + 1.1), (r - 1.6, z + 1.3)], 24, M[m_], "cercle"), 22))
        if m_ == "cuivre":
            for k_ in range(8):
                a = (k_ + .5) * TAU / 8
                L.append(net(H.blob((math.cos(a) * (r + .9), math.sin(a) * (r + .9), z), (.85, .85, .85), "cuivre2", sub=1), 16))
    L.append(net(lathe([(.05, 65.2), (1.6, 64.6), (2.7, 62.6), (3.0, 60.8)][::-1], 8, M["cuivre"], "bouton", smooth=False), 14))
    for n_, l in enumerate((13, 9)):                                                 # deux lanieres au pommeau
        L.append(net(tube(spline([(0, 0, -31.4), (.6, 1.4 - 2.8 * n_, -31 - l * .5), (.2, .8 - 1.6 * n_, -31 - l)], 7), [.42, .46, .46, .44, .42, .42, .36], 5, M["cuirn"]), 24))
        L.append(net(H.blob((.2, .8 - 1.6 * n_, -31.6 - l), (.95, .95, 1.2), "cuivre", sub=1), 20))
    return L


def arme_seule():
    return bouge(mailloche(0), (0, -18, 0)) + bouge(mailloche(1), (0, 18, 0))


def vues_arme(c, h):
    return [("a", 0, 4, 270, (900, 900), c), ("b", -40, 18, 270, (900, 900), c), ("c", 0, 6, 105, (900, 900), (0, -18, 45))]


# ------------------------------------------------------------------ La tete
def tete_belier():
    """Belier au nez busque, yeux bleus a pupille couchee, grandes cornes en spirale cerclees de cuivre. Museau vers -Y, repere local."""
    v = Vol((-13, -27, -17), (13, 15, 15), .29)
    w = v.new()
    w.add(ell((0, 3.0, 1.8), (7.6, 8.6, 7.8)))
    w.add(limb([(0, -2, 2.2), (0, -8.0, .6), (0, -13.6, -2.8), (0, -17.0, -5.6)], [6.2, 5.2, 4.3, 3.6]), 2.4)
    w.add(limb([(0, -4, 5.8), (0, -9.6, 4.1), (0, -14.6, .3)], [2.7, 2.9, 2.3]), 1.8)             # chanfrein busque
    w.add(limb([(0, 0, -6.2), (0, -7.4, -8.6), (0, -14.0, -10.0)], [4.7, 3.6, 2.7]), .9)
    w.add(mir(ell((4.8, -1.4, -3.2), (3.3, 5.6, 5.4))), 1.8)
    w.add(mir(limb([(1.8, -6.6, 4.6), (5.0, -5.4, 5.2), (7.4, -.8, 4.6)], [1.2, 1.9, 1.1])), 1.0)
    w.sub(mir(ell((5.5, -6.2, 1.9), (2.0, 2.1, 1.55))), .6)
    w.add(ell((0, -18.2, -6.0), (3.7, 2.0, 2.6)), .7)
    w.add(mir(ell((2.0, -17.4, -8.6), (2.0, 2.2, 1.7))), .55)
    w.sub(mir(limb([(.9, -20.6, -5.4), (2.2, -20.0, -4.6), (3.7, -18.2, -5.4)], [.55, .85, .2])), .2)
    w.sub(limb([(0, -20.8, -6.0), (0, -20.2, -9.6)], [.26, .36]), .2)
    w.sub(mir(limb([(0, -19.8, -10.2), (3.0, -17.0, -10.0), (4.5, -12.4, -8.6), (5.2, -8.8, -7.2)], [.42, .55, .48, .1])), .3)
    for s in (1, -1):                                                              # plis au-dessus du naseau et de la joue
        for i in range(2):
            w.sub(limb([(s * 1.6, -18.6 + 1.4 * i, -2.6 + .9 * i), (s * 3.4, -17.0 + 1.6 * i, -3.0 + .8 * i), (s * 4.4, -14.6 + 1.6 * i, -4.6 + .6 * i)], [.10, .34, .08]), .4)
        w.sub(limb([(s * 4.9, -8.2, -1.4), (s * 5.6, -7.6, -4.4), (s * 5.4, -8.6, -7.0)], [.12, .40, .10]), .5)
    w.sub(mir(limb([(4.4, -8.4, -.4), (3.8, -11.4, -2.6)], [.40, .10])), .3)         # larmier
    for i in range(3):
        w.sub(limb([(-3.4, -10.6 - 1.9 * i, 3.4 - 1.7 * i), (0, -11.6 - 1.9 * i, 5.4 - 1.9 * i), (3.4, -10.6 - 1.9 * i, 3.4 - 1.7 * i)], [.10, .34, .10]), .4)
    v.nu = w.D
    o = v.mesh(w.D, M["crin"], 8500)
    tailler(o, 1.9, .6, 15, 5, lambda P: sstep(3.4, 2.0, np.hypot(np.abs(P[:, 0]) - 5.5, P[:, 2] - 1.9)) * (P[:, 1] < -3.5))

    def f(p):
        x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
        c = melange(np.tile(POIL0 * 1.5, (len(p), 1)), POIL1, sstep(-4, 6, z) * .6)
        c = melange(c, POIL1 * 1.3, np.exp(-(x / 1.7) ** 2) * sstep(-4, -9, y) * sstep(-3.0, 1.0, z) * .6)     # arete du nez plus claire
        c = melange(c, MUFLE, sstep(-13.8, -17.2, y + .25 * z) * .9)
        c = melange(c, MUFLE * 1.15, sstep(-9.6, -10.8, z) * sstep(-7, -11, y) * .7)
        c = melange(c, A3(.060, .040, .044), sstep(-3.2, -4.6, z) * sstep(-19.0, -19.8, y) * .75)              # truffe sombre
        c = melange(c, MUFLE * .9, sstep(3.6, 2.4, np.hypot(x - 6.0, (z - 2.2) * .8)) * (y < -2) * .55)          # tour des yeux clair
        c = melange(c, A3(.022, .018, .024), sstep(2.8, 1.8, np.hypot(x - 5.4, (z - 1.9) * 1.2)) * (y < -3))
        c = melange(c, A3(.030, .020, .024), sstep(1.35, .8, np.hypot(x - 2.2, z + 4.9)) * (y < -18.2))
        return melange(c, LAINE0 * 1.4, sstep(1, 5, y) * .8)
    peint(o, f)
    T = [net(o, 20)]
    for s in (1, -1):
        T += oeil65((s * 5.15, -6.1, 1.75), (s * .70, -.71, .05), 1.72, "iris", .26, 2.3, (17, -26, 14, POIL0 * 1.1), .74)
        T.append(meche4([(s * 2.0, -8.8, 4.0), (s * 4.4, -7.9, 5.2), (s * 7.0, -5.0, 5.8), (s * 8.6, -1.6, 5.0)], 1.0, LAINE0 * 2, LAINE2, 7, (.6, 1.1, .9, .5, .03), dehors=(s * .3, -.6, .8), ep=.8))
        q, P, r = corne_spirale(s, (0, 4.6, 1.2), -.30, 1.42 * TAU, 10.2, 4.6, 5.0, 17.5, 4.3, "spire")
        T.append(q)
        for t in (.07, .30, .50, .69):                                              # cercles de cuivre
            i = int(t * (len(P) - 1))
            d = unit(P[i + 1] - P[i - 1])
            q = r[i] * 1.06
            T.append(net(tube([P[i] - d * 1.1, P[i] - d * .85, P[i] + d * .85, P[i] + d * 1.1], [q, q * 1.13, q * 1.13, q], 12, M["cuivre"]), 24))
            for x in (-1, 1):
                T.append(net(tube([P[i] + d * x * 1.0 - d * .22, P[i] + d * x * 1.0 + d * .22], [q * 1.20, q * 1.20], 12, M["cuivre2"]), 24))
        d = unit(P[-1] - P[-4])                                                     # bout chausse de cuivre
        T.append(net(tube([P[-12], P[-8], P[-4], P[-1] + d * 1.0], [r[-12] * 1.35, r[-8] * 1.4, r[-4] * 1.5, .06], 9, M["cuivre"]), 22))
        c0 = A3(0, 4.6, 1.2)                                                        # orage pris dans la corne : fil qui suit le dehors de la spire
        X = []
        g = np.random.default_rng(5 + s)
        for i in range(26, 60, 3):
            e = unit((P[i] - c0) * (0, 1, 1) + A3(s * 3.0, 0, 0))
            X.append(P[i] + e * r[i] * 1.02 + A3(s, 0, 0) * g.uniform(-.5, .5))
        T.append(net(tube(X, np.interp(np.linspace(0, 1, len(X)), [0, .2, .8, 1], [.05, .30, .26, .04]), 4, M["etin"]), 0))
        T += oreille_(lambda x, y, z: (x, y, z), s, (s * 6.4, 4.4, .8), (s * .95, -.16, -.27), (s * .05, -.95, -.30), 15.5, 2.6, 1.5, POIL0 * 1.8, MUFLE * .55, LAINE1, 4, .7, .78, poils=4)      # l'oreille passe au milieu de la corne
        T.append(anneau_((s * 18.2, 2.2, -4.6), (0, 1, .2), (0, 0, 1), 1.6, .36, "cuivre", 13, 5))
    # Toison du front, courte et serree, et houppe
    T += boucles([(-5.6, 1.6, 7.4), (-2.6, -4.0, 8.2), (0, -5.4, 8.2), (2.6, -4.0, 8.2), (5.6, 1.6, 7.4)], 2.5, 300, 24, 1.70, .76, LAINE0 * 1.8, LAINE1 * 1.35, 3, "head", (.8, 1.1, 1.2, 1.1, .8), .42, garde=lambda p: abs(p[0]) > 2.4 or p[1] > -4.5)      # la pierre du front reste a l'air
    T += boucles([(0, 0, 8.6), (0, 5.5, 8.4), (0, 10.0, 4.0), (0, 12.0, -3.0)], 5.9, 500, 38, 2.5, 1.10, LAINE0 * 1.8, LAINE1 * 1.35, 4, "head", (.7, 1.1, 1.15, 1.1), teinte=lambda q: charge_(q, 2))
    # Barbiche de laine prise dans une bague
    K = []
    r_ = np.random.default_rng(8)
    for i in range(34):
        a, b = r_.uniform(0, TAU), r_.uniform(0, 1) ** .5
        p = A3(math.cos(a) * 2.3 * b, -14.0 + math.sin(a) * 2.6 * b, -11.0)
        q = A3(math.cos(a) * 1.0 * b, -13.6 + math.sin(a) * 1.0 * b, -15.0)
        l = r_.uniform(5.0, 9.0)
        c = LAINE0 * r_.uniform(1.5, 3)
        K.append(([p, q, q + A3(math.cos(a) * 1.3 * b, .4, -l * .5), q + A3(math.cos(a) * 1.5 * b, 1.4, -l)], .75, c, LAINE2 * r_.uniform(.6, 1.1), A3(math.cos(a), math.sin(a), 0)))
    T.append(poils(K, .6))
    T.append(net(tube([(0, -13.7, -14.0), (0, -13.6, -14.4), (0, -13.5, -15.8), (0, -13.4, -16.2)], [1.5, 1.85, 1.85, 1.5], 9, M["cuivre"]), 22))
    # Frontal de tambour-major : plaque de cuivre, eclair, houppe bleue
    L = [poutre([(0, -8.0, 4.2), (0, -7.4, 7.6), (0, -6.0, 11.0), (0, -4.6, 13.0)], [1.4, 3.0, 3.4, 1.6], [.55], "cuivre", (0, -1, .55), 3, 12, 9, 20)]
    L += [net(q, 22) for q in cabochon((0, -7.6, 8.9), 1.35, 1.9, "etin", "cuivre2", (0, -.9, .45), .8, 12, .5)]
    for s in (1, -1):
        L.append(net(tube(spline([(s * 2.6, -6.6, 8.6), (s * 5.0, -5.4, 8.8), (s * 7.0, -2.0, 9.4)], 8), .55, 6, M["cuivre2"]), 24))
    T += L
    T.append(net(lathe([(1.5, 12.0), (1.9, 12.8), (1.3, 14.2), (1.7, 15.4)], 9, M["cuivre2"], "douille"), 20))
    setV(T[-1], getV(T[-1]) + A3(0, -4.4, 0))
    K = []
    for i in range(70):                                                             # plumet d'etincelles, dresse et couche vers l'arriere
        a, b = r_.uniform(0, TAU), r_.uniform(0, 1) ** .5
        p = A3(math.cos(a) * 1.0 * b, -4.4 + math.sin(a) * 1.0 * b, 14.8)
        l = r_.uniform(10, 17)
        u = A3(math.cos(a) * b, math.sin(a) * b + .5, 0)
        c = A3(.030, .080, .290) * r_.uniform(.7, 1.4)
        K.append(([p, p + (0, .6, l * .35) + u * 1.0, p + (0, 2.4, l * .70) + u * 2.6, p + (0, 6.0, l * .92) + u * 4.4], .62, c, A3(.22, .55, .95) * r_.uniform(.7, 1.1), A3(math.cos(a), math.sin(a), .2)))
    T.append(poils(K, .5, lueur=.25))
    log("tete")
    return v, T


# ------------------------------------------------------------------ Tambour
def tambour(r=11.5, h=9.0, seed=1):
    """Caisse de parade laquee indigo : cercles de cuivre, cordes en zigzag, peau claire, eclair en relief. Axe Z, peau vers +Z."""
    L = [net(lathe([(r - 1.2, -h), (r - .3, -h + .6), (r + .5, 0), (r - .3, h - .6), (r - 1.2, h)], 24, M["fut"], "fut"), 20)]
    for s in (1, -1):
        z = s * (h - .6)
        L.append(net(lathe([(r - .6, z - 1.5), (r + 1.2, z - 1.3), (r + 1.5, z), (r + 1.2, z + 1.3), (r - .4, z + 1.6), (r - .8, z + 1.0)], 24, M["cuivre"], "cercle"), 22))
        P = [(.05, s * (h + 1.30)), (r * .55, s * (h + 1.28)), (r - .5, s * (h + 1.18))]
        L.append(net(lathe(P if s < 0 else P[::-1], 24, M["parch"], "peau"), 24))
    n = 8
    A = np.linspace(0, TAU, 2 * n + 1)
    Z = np.array([(h - 2.0) * (1 if i % 2 else -1) for i in range(2 * n + 1)])
    for a0, a1, z0, z1 in zip(A, A[1:], Z, Z[1:]):                                  # cordes tendues
        b = np.linspace(a0, a1, 4)
        L.append(net(tube(np.stack([np.cos(b) * (r + 1.2), np.sin(b) * (r + 1.2), np.linspace(z0, z1, 4)], 1), .38, 5, M["blanc"]), 26))
    for i in range(n):                                                              # tirants de cuir
        a = A[2 * i + 1]
        L.append(poutre([(math.cos(a) * (r + 1.6), math.sin(a) * (r + 1.6), h - 2.2), (math.cos(a) * (r + 1.6), math.sin(a) * (r + 1.6), h - 6.0)], [1.1, .9], [.55], "cuirn", (math.cos(a), math.sin(a), 0), 4, 8, 3, 20))
    return L


# ------------------------------------------------------------------ Le champion
def champion78():
    reset()
    rig("Manny")
    axes_main()
    matieres_()
    bd.PLANS.clear()
    bd.PLANS.update(cuirb=6.0, cuirn=5.0)
    o = []
    k = Chair(o, "homme", {"pelvis": 1.14, "spine": 1.18, "chest": 1.24, "clav": 1.28, "neck": 1.45, "upper": 1.36, "fore": 1.38, "mi": 1.34, "hand": 1.26, "thigh": 1.22, "shin": 1.16})
    v, T = tete_belier()
    T = [tag(place(q, tuple(TE), (6, 0, 0), 1.04), "head") for q in T]
    tv, D = grosse_betes(k, [(ell((0, -2.5, 132), (22.0, 15.0, 15)), 6), (ell((0, -2.0, 110), (18.5, 14.0, 17)), 6), (limb([(0, 5.0, 145), (0, 3.0, 156), (0, 0.0, 165)], [15.0, 12.0, 9.0]), 4)], r=11)
    cu = lambda p: np.tile(POIL0 * 1.3, (len(p), 1)) * (1 + .3 * np.sin(p @ A3(.5, .4, .7)))[:, None]

    q = tv.mesh(np.where(B(tv, tv.Z) > 142, D, 9).astype(np.float32), M["crin"], 1500)
    o.append(tag(net(peint(q, cu), 26), "auto"))
    o += patte_(k, -1, POIL0 * 1.5, "corne", .40, 1.6, .95, poing_=True)
    o += [miroir_(q, "hand_l") for q in patte_(k, -1, POIL0 * 1.5, "corne", .40, 1.6, .95, poing_=True)]
    # Laine : collerette, poignets, jambes
    P = [(-9.0, -18.5, 141.5), (-18.5, -11.5, 147.5), (-22.5, 1.0, 151.0), (-15.0, 11.5, 154.5), (0, 15.5, 155.5), (15.0, 11.5, 154.5), (22.5, 1.0, 151.0), (18.5, -11.5, 147.5), (9.0, -18.5, 141.5), (0, -20.0, 139.0), (-9.0, -18.5, 141.5)]
    HT = spline(np.array([(-9.5, -8.5, 155.5), (-11.0, 3.0, 159.5), (0, 11.0, 162.0), (11.0, 3.0, 159.5), (9.5, -8.5, 155.5), (0, -13.0, 151.5), (-9.5, -8.5, 155.5)], float), 60)
    libre = lambda p: np.min(np.linalg.norm(HT - p, axis=1)) > 6.2 and p[2] > 133 - 2 * (p[1] > 0)
    o += boucles(P, 6.7, 1300, 165, 3.5, 1.52, LAINE0 * 1.8, LAINE1 * 1.35, 7, "chest", (1, 1.05, 1.05, 1.1, 1.15, 1.1, 1.05, 1.05, 1, .95, 1), bas_=-.75, teinte=lambda q: charge_(q, 3), garde=libre)
    o += boucles([(-9.5, -8.5, 155.5), (-11.0, 3.0, 159.5), (0, 11.0, 162.0), (11.0, 3.0, 159.5), (9.5, -8.5, 155.5), (0, -13.0, 151.5), (-9.5, -8.5, 155.5)], 5.2, 700, 62, 3.0, 1.30, LAINE0 * 1.8, LAINE1 * 1.25, 8, "neck", (1, 1), bas_=-.1, teinte=lambda q: charge_(q, 4), garde=lambda p: abs(p[0]) > 4.6 or p[1] > -11)      # et la bague de barbe aussi
    for t0, t1, b_, n_, f_, tg, A_, B_ in ((.14, .34, 7.4, 70, 1000, "lowerarm_l", k.c, k.b), (.16, .50, 8.2, 130, 1700, "calf_l", k.p, k.g)):
        S = [A_ + (B_ - A_) * t for t in (t0, (t0 + t1) / 2, t1)]
        for q in boucles([tuple(p) for p in S], b_ + .4, 260 if n_ < 100 else 400, 27 if n_ < 100 else 42, 3.0 if n_ < 100 else 3.3, 1.35, LAINE0 * 1.8, LAINE1 * 1.25, 5, "auto", (.95, 1.05, .9), .55, bas_=-.85, teinte=lambda q: charge_(q, 6)):
            k.membre(q, tg)
    log("laine")
    dolman_(o, k, tv, D)
    bras_(o, k)
    jambes_(o, k, tv, D)
    tambours_(o, k, tv, D)
    # Etincelles qui courent sur la laine
    g = np.random.default_rng(12)
    S = spline(np.asarray(P, float), 80)
    for i in range(13):
        a = int(i / 13 * 78)
        e = unit(A3(S[a][0], S[a][1] + 1.0, 0) * (1, 1, 0) + A3(0, 0, .5 * (i % 3)) * 14)
        p = S[a] + e * 8.0
        q = S[(a + 7) % 79]
        q = q + unit(A3(q[0], q[1] + 1.0, 0) + A3(0, 0, g.uniform(-6, 12))) * 8.2
        o += tags(eclair_(p, q, 1.3, .27, "etin" if i % 3 else "etin2", 7, i, i % 2 == 0), "chest")
    # Mailloches, tetes vers l'avant et le dehors
    o += [to_hand(q, -1) for q in incline(mailloche(0), vers_main(unit(A3(-.22, -.74, .63))))]
    o += [to_hand(q, 1) for q in incline(mailloche(1), vers_main(unit(A3(.20, -.80, .56)), 1))]
    log("corps")
    return o, T


def charge_(q, seed=1):
    """Bouts de laine charges : quelques boucles bleuissent."""
    V, C = getV(q), get_col(q, "peint")
    a = np.sin(V @ A3(.31, .27, .22) + seed) + np.sin(V @ A3(-.19, .33, .41) + 2 * seed)
    k_ = sstep(.9, 1.7, a) * sstep(.05, .13, C[:, 2])
    C[:, :3] = melange(C[:, :3], A3(.110, .260, .520), k_ * .75)
    set_col(q, "peint", C.astype(np.float32))
    return q


def dolman_(o, k, tv, D):
    """Dolman indigo : six rangs de brandebourgs de cuivre, coutures cordees dans le dos, banderole blanche, epaulettes a franges, deux basques."""
    q, G = tronc(k, D, -PI, PI, 147, 88, "indigo", "cuivre", 1.3, 0, 65, 18, (1, 1, 0, 0), .8, .9, None, "auto", .35)
    o.append(fixe(q))
    corps = q
    pt = lambda x, z, e=.35: colle_a(corps, [(x, 0, z)], (0, -1, 0), e)[0]
    dt = lambda x, z, e=.35: colle_a(corps, [(x, 0, z)], (0, 1, 0), e)[0]
    L = [net(tube([pt(0, z, .3) for z in np.linspace(140, 91, 16)], .55, 6, M["cuivre2"]), 24)]
    for i, z in enumerate((134.5, 127.5, 120.5, 113.5, 106.5, 99.5)):
        l = 12.6 - .9 * i
        for s in (1, -1):
            for dz in (.62, -.62):                                                  # deux cordons par rang, trefle au bout
                X = [(.8, z + dz), (l * .55, z + dz + .8), (l, z + dz * 1.2 + 1.6)]
                Q = np.array([pt(s * x, zz) for x, zz in spline([(x, 0, zz) for x, zz in X], 9)[:, (0, 2)]])
                L.append(net(tube(Q, .56, 5, M["cuivre"]), 26))
            c = pt(s * (l + 1.0), z + 1.8, .7)
            for a in (.4, PI / 2 + .1, PI - .2, -PI / 2 + .1):
                b = np.linspace(0, TAU, 9)
                m_ = c + A3(s * math.cos(a) * 1.5, 0, math.sin(a) * 1.5)
                L.append(net(tube([m_ + A3(math.cos(x) * 1.0, .02 * abs(m_[0]), math.sin(x) * 1.0) for x in b], .42, 4, M["cuivre"]), 28))
            if i < 5:
                L.append(net(H.blob(tuple(pt(s * l * .60, z + 1.0, .9)), (1.15, 1.0, 1.15), "cuivre", sub=2), 24))
        L.append(net(H.blob(tuple(pt(0, z, 1.1)), (1.5, 1.2, 1.5), "cuivre", sub=2), 24))
    for s in (1, -1):                                                               # dos : coutures en crosse, comme un dolman
        for x0, x1, x2 in ((3.0, 2.2, 4.0), (13.0, 7.0, 5.0)):
            Q = np.array([dt(s * x, z) for x, z in spline([(x0, 0, 137), (x1 + .12 * (x0 - x1), 0, 118), (x1, 0, 104), (x2, 0, 91)], 14)[:, (0, 2)]])
            L.append(net(tube(Q, .60, 5, M["cuivre"]), 26))
        b = np.linspace(-.4, TAU - .6, 13)
        c = dt(s * 10.2, 132.0, .5)
        L.append(net(tube([c + A3(math.cos(x) * (2.6 - .25 * x) * s, 0, math.sin(x) * (2.6 - .25 * x)) for x in b], .46, 5, M["cuivre"]), 26))
    o += tags(L, "chest")
    # Banderole blanche et plaque d'orage
    q, p = baudrier(tv, D, (0, -1.0, 119.0), (-.50, 0, .87), 3.0, 3.4, "blanc", "cuivre2")
    o.append(tag(q, "chest"))
    c, n, d = p(PI / 2 - .10, 1.0)
    w = np.cross(n, d)
    L = [poutre([c - d * 5.0, c, c + d * 5.0], [3.2, 4.4, 3.2], [.8], "cuivre", tuple(n), 3, 14, 5, 20)]
    z = [(-3.4, .8), (-.6, -1.1), (.5, .9), (3.4, -.7)]
    L.append(net(tube([c + n * 1.3 + d * a + w * b for a, b in z], [.15, .55, .50, .06], 5, M["etin"]), 0))
    for a in (.55, 2.65, 3.7, 4.4, 5.1):
        x, n_, d_ = p(a, .7)
        L.append(net(poutre([x - d_ * 1.6, x + d_ * 1.6], [2.0], [.5], "cuivre", tuple(n_), 3, 8, 3, 20), 20))
    o += tags(L, "chest")
    # Epaulettes : lame indigo, bourrelet de cuivre, franges
    f, S, nn_ = epauliere_(k, "lr", 2, 6.2, "indigo", "cuivre", "cuivre2", 1.22, 7.6, -4.0, 1.2, 1.20, 1.1, 1.2, None)
    for u in np.linspace(.02, .98, 17):
        p = f(u, 7.6, -.3)
        d = unit(p - (S - nn_ * 9))
        l = 6.4 + .6 * math.sin(u * 40)
        X = [p - d * .6, p + d * 1.2 - (0, 0, l * .35), p + d * 1.5 - (0, 0, l * .7), p + d * 1.2 - (0, 0, l)]
        k.membre(net(tube(X, [.50, .62, .62, .50], 5, M["cuivre" if int(u * 16.4) % 2 else "cuivre2"]), 26), "pad_l", "lr")
    # Basques derriere, a revers de cuivre
    ond = lambda P: .35 * np.clip((96 - P[:, 2]) / 60, 0, 1) ** 1.4
    for s in (1, -1):
        def bq(u, w, s=s):
            a = s * (PI - .06 - 1.28 * u)
            r = 17.2 + 8.5 * w ** 1.1 + 1.1 * pli(u * 5 + 1.5 * w) * w
            return np.sin(a) * r * 1.05, -1.0 - np.cos(a) * r * .92, 95.5 - (50 - 17 * u ** 1.4) * w
        o.append(fixe(pan(bq, "indigo", "cuivre", 20, 19, .6, 1.2, (0, -1, 75), "skirt", ond, (0, 1, 1, 1), "doublure", (.9, .4), 16, 14)))
        for z_ in (.12, .30, .48):                                                  # boutons
            x, y, z = (float(q) for q in bq(np.array(.10), np.array(z_)))
            o.append(tag(net(H.blob((x, y + 1.0, z), (1.15, .9, 1.15), "cuivre", sub=1), 20), "skirt", ond))


def bras_(o, k):
    """Manches indigo galonnees de chevrons, crispins de cuir bordes de cuivre."""
    k.membre(fixe(fourreau(k.b, k.a, (-.06, 1.22), ([-.06, .06, .45, .82, 1.0, 1.12, 1.22], [9.0, 10.2, 10.8, 11.3, 11.0, 9.5, 6.2]), "indigo", None, 7, 1.5, 26, 38, .7, .9, (0, 0), ((.10, .11, 34, 1.5), (.48, .10, 26, 1.1)), seed=5, dos=True, nv=16)), "auto")
    G = fourreau(k.c, k.b, (.34, 1.06), ([.34, .55, .85, 1.06], [8.8, 9.6, 10.2, 9.6]), "indigo", "cuivre", 6, 1.1, 16, 38, .7, 1.0, (1, 0), ((.92, .08, 40, 1.3),), seed=9, dos=True, nv=10)
    k.membre(fixe(G), "lowerarm_l")
    for i in range(3):                                                              # chevrons sur l'avant-bras
        TH = np.linspace(-1.3, 1.3, 11) + 1.2
        P = trace_sur(G, k.c, k.b, TH, .50 + .10 * i + .09 * (1 - np.abs(TH - 1.2) / 1.3), .45)
        k.membre(net(tube(P, .60, 5, M["cuivre"]), 26), "lowerarm_l")
    for t in (.26,):
        anneau_membre(k, k.vb, k.A, k.c, k.b, t, 1.6, 2.6, "cuivre", "cuivre2", .8, .4, "lowerarm_l", "lr", 22)


def jambes_(o, k, tv, D):
    """Ceinturon, pantalon a bande de cuivre et noeuds hongrois, sabots ferres."""
    q, G = tronc(k, D, -PI, PI, 98.0, 90.5, "blanc", "cuivre2", 2.6, 0, 49, 4, (1, 1, 0, 0), .7, 1.2, None, "pelvis")
    o.append(q)
    c = tv.onto(D, [(0, 0, 94.2)], (0, -1, 0), 4.2)[0]
    L = [poutre([c - (5.4, 0, 0), c + (5.4, 0, 0)], [4.6], [.9], "cuivre", (0, -1, 0), 4, 14, 5, 20)]
    L += [net(tube([c + (x, -1.4, z) for x, z in ((-1.6, 3.2), (1.3, .6), (-1.2, -.2), (1.4, -3.3))], [.2, .75, .65, .08], 5, M["etin"]), 0)]
    for s in (1, -1):
        L.append(net(H.blob(tuple(c + (s * 4.3, -1.1, 0)), (.9, .7, .9), "cuivre2", sub=1), 18))
    o += tags(L, "pelvis")
    o.append(bassin(k, "indigo2", 80, 100, 1.4, .35, .3))
    jb, a, b = pantalon(k, "indigo2", 19, ([0, .06, .20, .42, .62, .84, 1], [10.8, 10.4, 9.6, 10.4, 11.6, 12.0, 10.8]), 7, 1.6, ((.10, .08, 26, 1.1), (.40, .11, 24, 1.3), (.84, .10, 24, .9)), 4, m=48, nv=22, n=28)
    fixe(jb)
    for a_ in (1.32, 1.80):                                                         # bande : deux cordons et des points entre
        P = trace_sur(jb, a, b, np.full(22, a_), np.linspace(.03, .90, 22), .35)
        k.membre(net(tube(P, .62, 5, M["cuivre"]), 26), "auto")
    P = trace_sur(jb, a, b, np.full(12, 1.56), np.linspace(.07, .86, 12), .45)
    for p in P:
        k.membre(net(H.blob(tuple(p), (.95, .95, .95), "cuivre2", sub=1), 18), "auto")
    k.membre(couture_sur(jb, a, b, PI + .1, .08, .92, pas=2.3, l=1.4, w=.18), "auto")
    x = np.linspace(0, 1, 40)                                                       # noeud hongrois sur la cuisse
    q = x * TAU
    for th, t_ in ((.52 * np.sin(q) * (1 - .45 * np.cos(q)), .735 - .115 * np.cos(q)), (.34 * np.sin(q) * (1 - .45 * np.cos(q)), .735 - .075 * np.cos(q)),
                   (.15 * np.sin(q), .592 - .026 * np.cos(q)), (.52 + .15 * np.sin(q), .715 - .024 * np.cos(q)), (-.52 + .15 * np.sin(q), .715 - .024 * np.cos(q))):
        i = np.arange(0, 40, 2 if len(q) and np.ptp(t_) > .1 else 4)
        P = trace_sur(jb, a, b, .08 + th[i], t_[i], .85)
        k.membre(net(tube(np.concatenate([P, P[:1]]), .55, 5, M["cuivre"]), 26), "auto")
    pieces_jambe(k, jb, [(.16, 50, 5.4, 6.8, "cuirb", None, "carre", .10, "l"), (.02, 47, 5.0, 5.8, "indigo", None, "carre", -.14, "r"), (PI - .5, 40, 5.0, 6.0, "indigo", None, "carre", .10, "l"), (PI + .5, 66, 5.4, 5.6, "cuirb", None, "carre", -.10, "r")], a, b)
    k.membre(jb)
    k.membre(bague_(a + (0, 0, .8), [(11.6, -1.4), (13.1, -.9), (13.3, .8), (12.3, 1.6), (10.6, 1.0), (10.6, -1.0), (11.6, -1.4)], "cuivre", 24), "calf_l")
    for q, t in sabot_(k, LAINE0 * 1.6, LAINE1 * 1.3, "corne", 1.10, "cuivre", (5.0, 7.5)):
        k.membre(q, t)


def tambours_(o, k, tv, D):
    """Deux caisses aux hanches, pendues au ceinturon par des chaines, peaux tournees vers le haut et le dehors."""
    for s in (1, -1):
        c = A3(s * 27.0, -1.0, 82.0)
        hh = 9.5 if s > 0 else 8.0
        z = unit(A3(s * .42, -.40, .82))
        L = pose_axe(tambour(11.0 if s > 0 else 10.0, 9.5 if s > 0 else 8.0, 3), c, z, (s * .8, -.6, 0))
        x = unit(A3(s * .8, -.6, 0) - z * (A3(s * .8, -.6, 0) @ z))
        y = np.cross(z, x)
        r = 12.4 if s > 0 else 11.4
        e = unit(x * .55 - y * s * .85) if (x * .55 - y * s * .85)[1] < 0 else unit(x * .55 + y * s * .85)
        p = c + e * r                                                               # eclair de cuivre sur la caisse
        t_ = np.cross(z, e)
        L.append(net(poutre([p + z * 5.0, p - z * 5.0], [3.0], [.6], "cuivre", tuple(e), 2.2, 10, 5, 20), 20))
        L.append(net(tube([p + e * .9 + z * a + t_ * b for a, b in ((3.8, -.9), (.5, .8), (-.4, -.8), (-3.8, .7))], [.15, .55, .50, .06], 5, M["etin"]), 0))
        for dz, dy in ((95.0, -9.0), (95.0, 6.0)):                                  # chaines
            h = tv.onto(D, [(s * 19, dy, dz)], (s, 0, 0), 3.6)[0]
            q = c + z * 8.5 + unit(A3(-s * .6, dy * .08, 0)) * 10.5
            L += chaine_([h, (h + q) / 2 - (0, 0, 1.0), q], 1.05, "cuivre2", .7, 5, 9)
        P = eclair_(c + z * (hh + 1.7) - x * 7, c + z * (hh + 1.7) + x * 7, 2.4, .34, "etin", 8, 5 + s)      # l'orage dort sur la peau
        o += tags(L + P, "pelvis")


if __name__ == "__main__":
    recule(1.05, 3)
    principal2(globals())
