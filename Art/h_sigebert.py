"""Sigebert, le Roi Sanglier : sanglier enorme du Vieux-Rouvre, couronne tordue enfoncee sur le crane, manteau d'hermine crotte, plastron cabosse, fleau a boule de fer (voir CHAMPIONS_60.md, 77).

Lancer : pool.ps1 'h_sigebert:croquis77' | 'h_sigebert:champion77' | 'h_sigebert:arme77'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from lot76 import *
from h_basile import gland_
from h_marla import colle_a

brancher(sys.modules[__name__])
_coque = bd._coque

SQUELETTE = "Manny"
SOIE0, SOIE1, SOIE2 = A3(.060, .050, .048), A3(.300, .275, .255), A3(.560, .530, .490)      # racines, pointes, vieilles soies
CUIR0, GROIN = A3(.135, .085, .070), A3(.270, .140, .115)
IVOIRE = A3(.700, .560, .340)
HERMINE, HERMINE2, BOUE = A3(.560, .500, .420), A3(.860, .810, .720), A3(.150, .095, .055)
TE = A3(0, -7.0, 171.5)


def matieres_():
    taches()
    matelas()
    tissage()
    dessin("roi", [([(s * .62, -.50), (s * .80, -.05), (s * .52, .34)], [.075, .070, .004], 1) for s in (1, -1)] + [([(-.62, -.52), (0, -.62), (.62, -.52)], [.05, .06, .05], 1), ([(0, -.10), (0, .80)], [.05, .006], 1)]
           + [([(s * .24, -.16), (s * .34, .52)], [.045, .006], 1) for s in (1, -1)] + [([(-.42, -.24), (0, -.30), (.42, -.24)], [.05, .06, .05], 1)])
    mats3(velours=S_((.185, .014, .026), lo=.45, hi=1.7), doublure=S_((.300, .185, .070)), gamb=S_((.120, .016, .024), lo=.45, hi=1.7), culotte=S_((.072, .048, .040), lo=.5, hi=1.6), fil=S_((.560, .400, .160)), ruban=S_((.300, .020, .034)),
          cuirb=CUIR_((.130, .064, .032)), cuirn=CUIR_((.048, .030, .024)), or_=LAITON_((.720, .460, .105)), or_v=LAITON_((.430, .270, .085)),
          corne=((.055, .042, .036), dict(rough=.34, edge=1.6, scale=.06, ao=6, bump=.1, cavity=.9)), ivoire=((.660, .520, .300), dict(rough=.34, edge=1.3, scale=.06, ao=6, bump=.08, cavity=.9)),
          iris=GLOW_((.95, .50, .06)), grenat=GLOW_((.75, .03, .06)), eclat=GLOW_((1.0, 1.0, .90)))
    acier_("fer_s", (.105, .100, .110), rough=.44, lo=.40, hi=2.2, edge=2.3, bump=.14, scale=.06)
    acier_("fer_p", (.310, .300, .310), rough=.28, lo=.6, hi=1.5)
    mk("bois1", (.150, .082, .042), .55, .0, lo=.45, hi=1.8, edge=1.7, scale=.07, ao=6, bump=.25, cavity=.95, streak=(1, 1, .12), genre=None)
    mk("plast", (.360, .235, .085), .36, .85, lo=.38, hi=1.9, edge=2.2, scale=.055, ao=8, bump=.10, cavity=1.0, genre=None)
    M["if_"], M["laiton"] = M["bois1"], M["or_"]
    brode("velours", "taches", 30.0, (.45, .42, .42), None, .0, .8, ton=True)
    brode("velours", "roi", 13.0, (.560, .350, .085), (2.0, 15.0), .7, .95, 1.0)
    brode("gamb", "matelas", 11.0, (.045, .008, .012), None, .0, .9)
    brode("culotte", "taches", 22.0, (1.9, 1.7, 1.5), None, .0, .6, ton=True)
    embleme("velours", "roi", (45.0, 84.0), 58.0, (.660, .420, .100), .7, .4)
    for n, c in (("or_", (.88, .63, .20)), ("or_v", (.62, .43, .17)), ("plast", (.56, .40, .18)), ("velours", (.38, .06, .09)), ("gamb", (.28, .06, .08)), ("fer_s", (.25, .24, .26)), ("fer_p", (.50, .49, .50)), ("ivoire", (.78, .66, .44)), ("corne", (.15, .12, .11)), ("iris", (1, .65, .15)), ("grenat", (.85, .10, .14)), ("bois1", (.32, .20, .12))):
        M[n].diffuse_color = (*c, 1)


# ------------------------------------------------------------------ Le fleau
def manche_f():
    """Manche court et lourd : frene noirci, trois frettes, poignee gainee, pommeau a tete de gland."""
    L = [poutre([(0, .2, -25), (0, -.3, -8), (0, .3, 14), (0, 0, 44)], [2.5, 2.2, 2.4, 2.9], [2.5, 2.2, 2.4, 2.9], "bois1", (1, 0, 0), 2.7, 10, 16, 20)]
    poignee(L, -12, 12, 2.5, "cuirb", "or_", 2.0, 1.1)
    bagues(L, [(-24, 1.6, 3.6), (-14, 1.3, 3.4), (14.5, 1.5, 3.6), (28, 1.4, 3.7)], "fer_s", seg=10)
    L.append(net(lathe([(.05, -34), (1.6, -33), (3.2, -30.5), (3.6, -28.5), (4.4, -27.6), (4.4, -26.2), (2.8, -25.2)], 12, M["or_"], "pommeau"), 20))
    q = np.linspace(15.5, 27, 26)                                                  # lien de cuir croise entre deux frettes
    for s in (1, -1):
        L.append(net(tube(np.stack([np.cos(q * .75 * s) * 2.85, np.sin(q * .75 * s) * 2.85, q], 1), .55, 5, M["cuirn"]), 24))
    L.append(net(lathe([(2.8, 36), (4.0, 37), (4.4, 40), (4.0, 45), (4.8, 47.5), (4.6, 50), (2.6, 51.5), (.05, 52)], 10, M["fer_s"], "coiffe"), 18))
    for z in (38.5, 48.7):
        L.append(net(lathe([(4.1, z - .7), (4.9, z - .4), (4.9, z + .4), (4.1, z + .7)], 14, M["or_"], "filet"), 20))
    for i in range(4):                                                             # languettes rivees sur le bois
        a = i * TAU / 4 + .4
        d = A3(math.cos(a), math.sin(a), 0)
        L.append(poutre([d * 3.1 + (0, 0, 38), d * 3.3 + (0, 0, 32), d * 3.2 + (0, 0, 29.8)], [1.5, 1.2, .5], [.5], "fer_s", tuple(d), 4, 8, 5, 20))
        L.append(net(H.blob(tuple(d * 3.8 + (0, 0, 32.4)), (.7, .7, .7), "or_", sub=1), 16))
    return L


def boule(c, haut, r=11.6):
    """Boule de fer martelee, ceinte d'or, a pointes courtes ; une pointe manque."""
    c, h = np.asarray(c, float), unit(haut)
    u = unit(np.cross(h, (.2, 1, .1)))
    w = np.cross(h, u)
    L = [tailler(H.blob(tuple(c), (r, r, r), "fer_s", sub=4), 4.2, .75, 14, 8)]
    for e_, x_, y_ in ((h, u, w), (u, h, w)):
        L.append(net(tube([c + (x_ * math.cos(a) + y_ * math.sin(a)) * r * 1.0 for a in np.linspace(0, TAU, 33)], 1.05, 6, M["or_v"]), 24))
    K = [u, -u, w, -w, -h]
    K += [unit(h * a + u * b + w * d) for a in (.75, -.75) for b in (1, -1) for d in (1, -1)]
    for i, d in enumerate(K):
        L.append(net(tube([c + d * r * .92, c + d * (r + .9)], [3.3, 2.9], 9, M["or_v" if i < 5 else "fer_s"]), 20))
        if i == 7:                                                                 # pointe cassee net
            L.append(net(pointe([c + d * r, c + d * (r + 2.6)], 2.2, 1.4, "fer_p", 3, 4, None, [1, .8, .7]), 12))
        else:
            L.append(net(pointe([c + d * r, c + d * (r + 3.4), c + d * (r + 7.2)], 2.3, .06, "fer_p", 4, 4, None, [1, .62, .03]), 10))
    q = c + h * (r + .4)
    L.append(net(tube([q - h * 1.8, q, q + h * 1.4], [4.0, 3.7, 2.4], 10, M["or_v"]), 20))
    L.append(anneau_(q + h * 3.6, u, h, 2.6, .85, "fer_s", 15, 6))
    g = np.random.default_rng(3)
    for i in range(5):                                                             # entailles claires sur le fer
        d = unit(g.normal(size=3))
        t = unit(np.cross(d, g.normal(size=3)))
        L.append(net(tube([c + unit(d + t * x) * (r + .02) for x in (-.16, 0, .16)], [.05, .42, .05], 4, M["fer_p"]), 0))
    return L


def fleau(axe=(0, 0, 1), bas=(0, 0, -1), l=25.0):
    axe, bas = unit(axe), unit(bas)
    L = incline(manche_f(), axe)
    p = axe * 52
    L.append(anneau_(p + axe * 1.6, unit(np.cross(axe, bas) + (1e-3, 0, 0)), axe, 2.6, .85, "fer_s", 15, 6))
    side = unit(np.cross(axe, bas) + (1e-3, 0, 0))
    P = [p + axe * 2.5, p + axe * 4.6 + bas * 5, p + axe * 4.4 + bas * l * .55 + side * 1.0, p + axe * 3.6 + bas * l]
    L += chaine_(P, 2.5, "fer_s", .78, 6, 11, .82)
    L += boule(p + axe * 3.4 + bas * (l + 16.4), -bas)
    return L


def arme_seule():
    return fleau((0, 0, 1), (.0, .55, -.84))


def vues_arme(c, h):
    return [("a", 0, 4, 300, (900, 900), c), ("b", -52, 14, 300, (900, 900), c), ("c", 0, 6, 130, (900, 900), (0, 14, 16))]


# ------------------------------------------------------------------ La tete
GUEULE = [(0, -24.6, -8.6), (3.0, -20.8, -8.5), (4.6, -14.6, -7.5), (5.8, -9.0, -6.2), (6.4, -6.0, -5.0)]


def tete_sanglier():
    """Vieux sanglier : hure en coin, boutoir, deux defenses cerclees d'or dont une cassee. Museau vers -Y, repere local."""
    v = Vol((-15, -31, -18), (15, 17, 16), .33)
    w = v.new()
    w.add(ell((0, 3.0, 1.6), (8.8, 9.8, 8.6)))
    w.add(limb([(0, -2, 1.4), (0, -9.5, -1.0), (0, -17.0, -3.6), (0, -23.4, -5.2)], [7.0, 5.7, 4.3, 3.7]), 3.0)
    w.add(limb([(0, 1, -7.2), (0, -8, -8.6), (0, -16.5, -9.8), (0, -20.4, -9.8)], [5.2, 4.0, 2.8, 2.1]), 1.0)
    w.add(mir(ell((5.8, -1.6, -3.4), (4.3, 6.6, 6.0))), 2.2)                        # joues lourdes
    w.add(mir(limb([(1.6, -8.2, 4.4), (4.8, -6.6, 5.4), (7.8, -1.4, 4.8)], [1.3, 2.1, 1.2])), 1.1)      # arcades
    w.add(limb([(0, -7, 4.4), (0, -1, 8.6), (0, 6, 9.0)], [2.4, 3.2, 3.2]), 2.4)
    w.sub(mir(ell((4.9, -8.6, 2.1), (2.0, 1.9, 1.35))), .7)
    w.add(ell((0, -25.4, -5.2), (4.5, 1.5, 3.9)), .5)                               # boutoir
    w.add(mir(ell((3.6, -18.6, -6.5), (2.0, 3.2, 1.8))), .9)                        # babines soulevees par les defenses
    w.sub(mir(ell((1.95, -27.0, -5.2), (1.20, 1.9, 1.55))), .45)
    w.sub(mir(limb(GUEULE, [.42, .55, .60, .45, .12])), .32)
    for i in range(3):                                                             # plis du groin, larges et doux
        y = -14.2 - 2.9 * i
        w.add(limb([(-4.3 + .3 * i, y + 1.6, -2.0 - .9 * i), (0, y, 1.95 - 1.07 * i), (4.3 - .3 * i, y + 1.6, -2.0 - .9 * i)], [.25, .95, .25]), 1.1)
    w.sub(limb([(2.8, -8.6, 7.2), (5.0, -9.2, 3.6), (6.9, -8.0, -1.6), (7.4, -6.0, -5.0)], [.10, .42, .40, .10]), .35)       # balafre sur l'oeil gauche
    v.nu = w.D
    o = v.mesh(w.D, M["crin"], 7000)
    tailler(o, 2.2, .75, 15, 5, lambda P: sstep(3.6, 2.2, np.hypot(np.abs(P[:, 0]) - 4.9, P[:, 2] - 2.1)) * (P[:, 1] < -5))
    G_ = spline(np.asarray(GUEULE, float), 40)

    def f(p):
        x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
        q = np.sin(p @ A3(.55, .35, .8) + 1) * .5 + .5
        c = melange(np.tile(SOIE0 * 1.8, (len(p), 1)), SOIE1 * .8, sstep(-3, 7, z) * (.25 + .5 * q))
        c = melange(c, CUIR0 * 1.25, sstep(-8.5, -14.0, y) * .9)                     # museau pele
        c = melange(c, GROIN, sstep(-21.0, -24.0, y))
        c = melange(c, SOIE2 * .8, sstep(-8.6, -10.6, z) * .6)                      # menton gris
        c = melange(c, A3(.030, .020, .020), sstep(2.9, 1.8, np.hypot(x - 4.9, (z - 2.1) * 1.2)) * (y < -5))
        c = melange(c, A3(.050, .022, .022), sstep(1.75, 1.05, np.hypot(x - 1.95, (z + 5.2) * .85)) * (y < -24.6))
        gu = np.min([np.linalg.norm(np.stack([x, y, z], 1) - a_, axis=1) for a_ in G_], 0)
        c = melange(c, A3(.090, .026, .028), sstep(1.4, .8, gu))
        ba = np.exp(-((p[:, 0] - 5.2 - .10 * (3.6 - z)) / .55) ** 2) * (z < 7) * (z > -5) * (y < -5)
        return melange(c, A3(.420, .230, .190), ba * .85)
    peint(o, f)
    T = [net(o, 20)]
    # Defenses : la gauche entiere, la droite cassee et chaussee d'or ; gres du haut
    T += pointe_ferree([(4.0, -17.6, -8.4), (7.0, -19.6, -8.2), (9.4, -20.4, -4.2), (9.6, -20.6, .8), (8.0, -21.4, 5.4)], 1.85, "ivoire", "or_", (.34, .56, .72))
    T += pointe_ferree([(-4.0, -17.6, -8.4), (-7.0, -19.6, -8.2), (-9.4, -20.4, -4.2), (-9.6, -20.6, .8), (-8.0, -21.4, 5.4)], 1.95, "ivoire", "or_", (.36,), casse=.62)
    for s in (1, -1):
        T.append(net(pointe([(s * 3.6, -20.0, -6.6), (s * 5.4, -21.8, -5.4), (s * 5.6, -22.6, -2.6)], 1.15, .06, "ivoire", 8, 6, None, [1, .85, .04]), 20))
        T += oeil65((s * 4.75, -8.5, 2.0), (s * .52, -.85, .04), 1.62, "iris", .34, 1.0, (13, -30, 22, SOIE0 * 1.1), .72)
        T.append(meche4([(s * 1.6, -11.0, 3.4), (s * 3.9, -10.2, 4.6), (s * 6.8, -7.2, 5.9), (s * 9.2, -3.4, 5.2)], 1.25, SOIE0 * 1.4, SOIE2, 7, (.6, 1.1, .9, .5, .03), dehors=(s * .3, -.6, .8), ep=.8))
        T += oreille_(lambda x, y, z: (x, y, z), s, (s * 6.6, 4.4, 6.0), (s * .74, .34, .62), (s * .30, -.92, .05), 10.5, 3.9, 1.7, SOIE0 * 1.6, GROIN * .55, SOIE1, 4, .8, .78, poils=6)
    c = A3(12.6, 5.6, 9.4)                                                          # anneau d'or dans l'oreille gauche
    T += [anneau_(c + (.4, -1.0, -2.4), (0, 1, 0), (0, 0, 1), 2.0, .42, "or_", 15, 6)]
    # Soies : couchees vers la nuque, plus longues sur les joues ; pas sur le museau
    hors = lambda p: p[1] > -11.5 + .5 * max(0, p[2]) and not (abs(abs(p[0]) - 4.9) < 2.8 and p[1] < -5.0 and -.6 < p[2] < 5.4)
    T.append(poil_sphere(v, w.D, (0, -1.0, 0), 410, lambda p: A3(p[0] * .05, .85, -.35 - .05 * max(0, -p[2])), lambda p: 3.2 + 2.6 * sstep(-10, 3, p[1]) + (2.0 if p[2] < -4 else 0), .62, SOIE0 * 1.5, lambda p: SOIE2 if p[2] < -5 or abs(p[0]) > 7 else SOIE1, 7, hors, .20))
    r = np.random.default_rng(9)
    K = []
    for i in range(46):                                                             # barbe de soies grises sous la machoire
        a = r.uniform(-1, 1)
        y = r.uniform(-17.5, -2.0)
        p = A3(a * (1.6 + .20 * (y + 18)), y, -11.6 + 1.6 * a * a + .06 * (y + 17))
        l = r.uniform(3.6, 6.4) * (1 - .3 * abs(a))
        d = unit(A3(a * .4, .30, -1) + r.normal(0, .12, 3))
        cc = SOIE0 * r.uniform(1.2, 2.4)
        K.append(([p - d * .8, p + d * l * .35, p + d * l * .7 + (0, .3, 0), p + d * l + (0, .8, 0)], .62 * r.uniform(.8, 1.2), cc, SOIE2 * r.uniform(.7, 1.1), A3(a * .5, -1, -.2)))
    for i in range(60):                                                             # crete dressee, du sommet a la nuque
        t = r.uniform(0, 1)
        x = r.normal(0, 1.3)
        p = A3(x, 2.5 + 9.0 * t, 10.6 - 5.2 * t ** 2)
        d = unit(A3(x * .10, .55 + .5 * t, .75 - .6 * t) + r.normal(0, .10, 3))
        l = r.uniform(5.5, 9.0)
        cc = SOIE0 * r.uniform(.8, 1.8)
        K.append(([p - d * 1.0, p + d * l * .35, p + d * l * .72 + (0, .4, -.1), p + d * l + (0, 1.2, -.6)], .55 * r.uniform(.8, 1.2), cc, (SOIE2 if r.random() < .5 else SOIE1) * r.uniform(.8, 1.1), A3(1 if x > 0 else -1, 0, .3)))
    T.append(poils(K, .5))
    T += couronne_tordue()
    log("tete")
    return v, T


def couronne_tordue():
    """Couronne trop petite, forcee sur le crane : bandeau ovale, six fleurons dont un plie et un casse, grenats."""
    n = 60
    a = np.linspace(0, TAU, n, endpoint=False)
    ra = lambda x: 7.7 * (1 + .055 * np.cos(2 * x + .6) + .035 * np.cos(3 * x + 2.0))
    k = a * 6 / TAU
    i_ = np.floor(k).astype(int) % 6
    ht = np.array([7.6, 6.6, 7.0, 6.2, 7.2, 2.4])[i_]
    f = np.abs((k % 1) * 2 - 1)
    top = 3.4 + ht * np.clip(1 - f * 1.22, 0, 1) ** 1.05
    top = np.where(i_ == 5, np.minimum(top, 4.8 + .5 * np.sin(a * 40)), top)        # fleuron casse
    G = []
    for q in np.linspace(1, 0, 7):
        h = -1.6 + (top + 1.6) * q
        up = np.maximum(h - 3.0, 0)
        r = ra(a) + .06 * up ** 1.5
        r = r + np.where(i_ == 1, .16 * up ** 1.8, 0)                                # fleuron rabattu vers l'exterieur
        z = h - np.where(i_ == 1, .10 * up ** 1.7, 0) + .35 * np.sin(2 * a + 1)
        G.append(np.stack([np.sin(a) * r, -np.cos(a) * r * 1.05, z], 1))
    G = np.array(G)
    L = [fixe(coque(G, "or_", None, (0, 0, 0), .8, .3, .15, .15, -.3, n, 6, True, (0, 0, 0, 0), True, angle=22))]
    for h, r_ in ((-1.2, .52), (2.7, .46)):
        q = np.linspace(0, TAU, 45)
        L.append(net(tube(np.stack([np.sin(q) * (ra(q) + .75), -np.cos(q) * (ra(q) + .75) * 1.05, h + .35 * np.sin(2 * q + 1)], 1), r_, 5, M["or_v"]), 24))
    for i in range(6):
        b = (i + .5) * TAU / 6
        e = A3(math.sin(b), -math.cos(b) * 1.05, 0)
        c = e * (ra(b) + .7) + A3(0, 0, .8 + .35 * math.sin(2 * b + 1))
        L += [net(x, 22) for x in cabochon(tuple(c), 1.25 if i % 2 else 1.0, 1.25 if i % 2 else 1.5, "grenat", "or_v", tuple(e), .9, 10, .4)]
        if i != 5:
            j_ = int((i + .5) / 6 * n)
            L.append(net(H.blob(tuple(G[0, j_] + e * .2 + (0, 0, .5 if i != 1 else -.4)), (1.05, 1.05, 1.05), "or_", sub=2), 24))
    for x in (.9, 2.6, 4.9):                                                       # entailles
        e = A3(math.sin(x), -math.cos(x) * 1.05, 0)
        c = e * (ra(x) + .86)
        t = A3(math.cos(x), math.sin(x), 0)
        L.append(net(tube([c - t * 1.0 + (0, 0, .2), c + (0, 0, 1.0), c + t * .9 + (0, 0, 2.0)], [.04, .24, .04], 4, M["cuirn"]), 0))
    return [place(q, (.6, -1.6, 8.2), (-9, 11, 0), 1.0) for q in L]


# ------------------------------------------------------------------ Le champion
def champion77():
    reset()
    rig("Manny")
    axes_main()
    matieres_()
    bd.PLANS.clear()
    bd.PLANS.update(culotte=7.0, cuirb=6.0)
    o = []
    k = Chair(o, "homme", {"pelvis": 1.40, "spine": 1.52, "chest": 1.40, "clav": 1.45, "neck": 1.75, "upper": 1.72, "fore": 1.74, "mi": 1.62, "hand": 1.40, "thigh": 1.42, "shin": 1.52, "foot": 1.2, "toes": 1.2})
    v, T = tete_sanglier()
    T = [tag(place(q, tuple(TE), (5, 0, 0), 1.10), "head") for q in T]
    tv, D = grosse_betes(k, [(ell((0, -5.0, 109), (25.5, 20.5, 21)), 7), (ell((0, -4.0, 133), (25.0, 18.0, 14)), 6), (ell((0, 9.0, 147), (23.5, 14.5, 14)), 6), (limb([(0, 6.0, 145), (0, 3.0, 157), (0, -1.0, 166)], [17.5, 14.5, 10.5]), 4)])
    # Cuir et soies du cou, des bras et du dos
    cu = lambda p: melange(np.tile(CUIR0, (len(p), 1)), SOIE0 * 2, .35 + .35 * np.sin(p @ A3(.3, .2, .25)))
    q = tv.mesh(np.where(B(tv, tv.Z) > 141, D, 9).astype(np.float32), M["crin"], 2400)
    o.append(tag(net(peint(tailler(q, 4.0, .6, 14, 2), cu), 22), "auto"))
    q = k.peau(BRAS + AVANT, None, "crin", nom="bras")
    apply_mod(q, "DECIMATE", ratio=.30)
    o.append(tag(net(peint(tailler(q, 3.4, .5, 14, 3), cu), 22), "auto"))
    o += patte_(k, 1, CUIR0 * .75, "corne", .36, 2.2, 1.0) + patte_(k, -1, CUIR0 * .75, "corne", .36, 2.2, .9, poing_=True)
    k.membre(poils_membre(k.vb, k.A, k.b, k.a, (.0, .50), 15, 6, 6.5, .75, SOIE0 * 1.5, SOIE1 * 1.2, 4), "upperarm_l")
    k.membre(poils_membre(k.vb, k.A, k.c, k.b, (.10, .98), 14, 8, 5.6, .70, SOIE0 * 1.4, SOIE1 * 1.2, 5), "lowerarm_l")
    g = np.random.default_rng(3)
    K = []
    for i, z in enumerate(np.linspace(171, 150, 9)):                                # criniere du cou, jabot gris
        n = 34
        for j_ in range(n):
            a = (j_ + .5 * (i % 2) + g.uniform(-.25, .25)) * TAU / n
            d = A3(math.sin(a), -math.cos(a), 0)
            if z < 158 and d[1] > .2:                                               # sous le col, ils perceraient le manteau
                continue
            c = A3(0, float(np.interp(z, [145, 157, 166], [6, 3, -1])), z)
            p = c + d * float(rayons(tv, D, c, d, .1, 30))
            l = g.uniform(6.0, 9.5)
            cc = SOIE0 * g.uniform(1.0, 2.2)
            K.append(([p + (0, 0, 1.2), p + d * 1.4 - (0, 0, l * .3), p + d * 2.2 - (0, 0, l * .68), p + d * 2.0 - (0, 0, l)], .85 * g.uniform(.75, 1.25), cc, (SOIE2 if g.random() < .45 else SOIE1) * g.uniform(.8, 1.1), d))
    o.append(tag(poils(K, .5), "neck"))
    log("poil")
    # Gambison bordeaux et manches courtes
    q, _ = tronc(k, D, -PI, PI, 151, 86, "gamb", "or_v", .9, 0, 53, 14, (1, 1, 0, 0), .7, .9, None, "auto")
    o.append(q)
    for c_, T0 in (("l", .46), ("r", .50)):
        k.membre(fourreau(k.b, k.a, (T0, 1.22), ([T0, T0 + .08, .82, 1.0, 1.12, 1.22], [13.0, 13.4, 13.2, 12.6, 10.6, 7.0]), "gamb", "or_v", 4, .7, 16, 40, .8, 1.1, (1, 0), ((T0 + .14, .08, 30, .5),), seed=5, dos=True, nv=11), "auto", c_)
    plastron_(o, k, tv, D)
    bras_(o, k)
    jambes_(o, k, tv, D)
    manteau_(o, k, tv, D)
    bas = vers_main((0, 0, -1))
    o += [to_hand(q, -1) for q in fleau(vers_main(unit(A3(-.34, -.76, .55))), bas, 23.0)]
    log("corps")
    return o, T


def plastron_(o, k, tv, D):
    """Plastron de bronze dore, cabosse et raye : creux de coups, arete, couronne en relief ; trois lames sur le ventre."""
    zt = lambda a: 145.0 - 9.0 * np.exp(-(a / .40) ** 2) - 11.0 * sstep(.75, 1.30, np.abs(a))
    zb = lambda a: 114.0 - 3.0 * np.exp(-(a / .55) ** 2) + 3.0 * sstep(.6, 1.30, np.abs(a))
    CO = [(.27, .40, .085, -1.35), (.66, .30, .075, -1.2), (.74, .66, .100, -1.6), (.40, .78, .070, -1.2), (.17, .70, .07, -1.1), (.58, .84, .06, -1.0), (.84, .40, .06, -1.1), (.36, .20, .06, -.9)]
    bosse = lambda u, w: .9 * np.exp(-((u - .5) / .022) ** 2) + sum(p * np.exp(-(((u - x) / r) ** 2 + ((w - y) / (r * 1.7)) ** 2)) + .35 * abs(p) * np.exp(-((np.hypot((u - x) / r, (w - y) / (r * 1.7)) - 1.35) / .32) ** 2) for x, y, r, p in CO)
    q, G = tronc(k, D, -1.32, 1.32, zt, zb, "plast", "or_", 2.4, 1.0, 39, 20, (1, 1, 1, 1), 1.3, 1.4, (1.1, .45), relief=bosse)
    o.append(fixe(net(q, 46)))
    ecu = q
    for i in range(3):
        z = 113.0 - 6.8 * i
        q, _ = tronc(k, D, -1.75, 1.75, z + 1.6, lambda a, z=z: z - 7.4 - 2.6 * np.exp(-(a / .5) ** 2) + .5 * np.sin(a * 5 + z), "plast" if i % 2 else "or_v", "or_", np.linspace(1.9, 3.6, 5)[:, None], 0, 33, 5, (0, 1, 1, 1), .8, 1.0, None, "belly")
        o.append(q)
        for a in (-1.5, -.9, .9, 1.5):
            p = enroule(tv, D, (0, -1, 70), (0, -1, 170), np.array([[a]]), np.array([[(z - 5.4 - 70) / 100]]), 4.4, 36, 0)[0, 0]
            o.append(tag(net(H.blob(tuple(p), (.95, .95, .95), "or_", sub=1), 16), "belly"))
    pt = lambda x, z, e=.2: colle_a(ecu, [(x, 0, z)], (0, -1, 0), e)[0]
    L = []                                                                          # couronne en relief au centre
    P = np.array([pt(x, 123.4 - .012 * x * x, .5) for x in np.linspace(-7.6, 7.6, 11)])
    L.append(poutre(P, [1.6], [.75], "or_", (0, -1, 0), 4, 8, 11, 20))
    for x, h_ in ((-6.4, 7.0), (0, 9.6), (6.4, 7.0)):
        b = pt(x, 124.0, .5)
        e = pt(x * 1.25, 124 + h_, .6)
        L.append(net(petale(tuple(b), unit(e - b), (0, -1, .1), h_, 2.6, "or_", None, .0, .8, .10, 9, 7), 20))
        L.append(net(H.blob(tuple(e + (0, -.4, .3)), (1.25, 1.1, 1.25), "or_", sub=2), 22))
    L += [net(q, 22) for q in cabochon(tuple(pt(0, 126.4, 1.1)), 1.9, 2.4, "grenat", "or_v", (0, -1, .08), 1.2, 14, .55)]
    for s in (1, -1):
        L += [net(q, 22) for q in cabochon(tuple(pt(s * 5.4, 123.4, 1.2)), 1.1, 1.1, "grenat", "or_v", (0, -1, .08), .8, 10, .4)]
    o += tags(L, "chest")
    for P in ([(-15, 137), (-11, 131.5), (-8.5, 126)], [(-13.2, 138), (-9.4, 133.0), (-7.4, 128.5)], [(9, 119.5), (13, 121.5), (17.5, 120.5)], [(10.0, 139.5), (12.6, 135.0), (13.6, 131)]):      # coups d'epee
        Q = [pt(x, z, .22) for x, z in spline([(x, 0, z) for x, z in P], 7)[:, (0, 2)]]
        o.append(tag(net(tube(Q, [.05, .34, .48, .50, .44, .30, .05], 4, M["cuirn"]), 0), "chest"))
    for s in (1, -1):                                                              # sangles de flanc
        for z in (132, 122):
            Q = [enroule(tv, D, (0, -1, 70), (0, -1, 170), np.array([[s * a]]), np.array([[(z - 70) / 100]]), 4.2 if a < 1.3 else 2.4, 38, 0)[0, 0] for a in (1.12, 1.34, 1.62, 1.95, 2.25)]
            o.append(ruban(Q, 2.0, "cuirn", None, (0, 0, 1), "chest", 0, .6, .3, 14, dehors=(0, -1, z)))
            o += tags(boucle4(Q[1] + unit(A3(s, -.3, 0)) * .7, unit(A3(s, -.35, 0)), (0, 1, 0), 2.0, 2.4, "or_", .42), "chest")


def bras_(o, k):
    """Epauliere d'or a droite, avant-bras gauche a lames, avant-bras droit sangle avec un bout de chaine."""
    f, S, nn_ = epauliere_(k, "r", 4, 7.0, "plast", "or_", "or_v", 1.42, 9.0, -8.0, 2.6, 1.30, 1.3, 1.3, None, bas_="cuirn")
    for u in (.12, .5, .88):
        for s_ in (-4.0, 4.0, 12.0):
            k.membre(net(H.blob(tuple(f(u, s_, 1.6)), (1.0, 1.0, 1.0), "or_", sub=1), 16), "pad_l", "r")
    p = f(.5, -6.5, .5)
    d = unit(p - (S - nn_ * 6))
    for q in pointe_ferree([p, p + d * 6 + (0, 0, 2), p + d * 11 + (0, 0, 7.5), p + d * 13.0 + (0, 0, 14)], 2.5, "ivoire", "or_", (.18, .42)):      # defense de l'ancien roi, montee sur l'epaule
        k.membre(q, "pad_l", "r")
    lames_bras(k, "plast", "or_", .10, .82, 3, 1.3, 1.9, bord=.8, pt=2.0)
    for t in (.18, .44, .70):
        anneau_membre(k, k.vb, k.A, k.c, k.b, t, 1.3, 1.1, "cuirn", "or_v", .7, .35, "lowerarm_l", "lr", 22)
    k.membre(gaine(k.vb, k.A, k.c, k.b, (.14, .74), ([.14, .4, .74], [.9, .9, 1.0]), "cuirb", "cuirn", 0, 0, (), 10, 34, .8, .9, (1, 1), dos=True, nv=8), "lowerarm_l", "r")
    TH = np.linspace(0, 2.2 * TAU, 60)                                              # chaine enroulee
    G = enroule(k.vb, k.A, k.c, k.b, TH[None], (.24 + .36 * TH / TH[-1])[None], 3.2, 24, 0)[0]
    for q in chaine_(G, 1.7, "fer_s", .72, 5, 9, .8):
        k.membre(q, "lowerarm_l", "r")


def jambes_(o, k, tv, D):
    """Ceinturon a boucle d'or, clefs du royaume, pan royal, tassettes de cuir, chausses, greves cabossees, sabots ferres."""
    q, G = tronc(k, D, -PI, PI, 97.5, 88.0, "cuirn", "or_v", 3.8, 0, 53, 4, (1, 1, 0, 0), .8, 1.4, None, "pelvis")
    o.append(q)
    c = tv.onto(D, [(0, 0, 92.6)], (0, -1, 0), 5.8)[0]
    o += tags([net(x, 20) for x in cabochon(tuple(c), 6.4, 5.6, "or_", "or_v", (0, -1, .05), 1.6, 22, 1.0)], "pelvis")
    for s in (1, -1):                                                              # boucle : deux defenses qui se croisent
        o.append(tag(net(pointe([c + (s * 1.0, -1.9, -3.0), c + (s * 4.2, -2.0, -1.6), c + (s * 4.4, -1.9, 1.6), c + (s * 2.0, -1.8, 4.2)], 1.05, .05, "ivoire", 9, 6, None, [1, 1, .7, .04]), 20), "pelvis"))
    for a in (-1.9, -1.45, -1.0, -.6, .6, 1.0, 1.45, 1.9, 2.5, -2.5):
        p = enroule(tv, D, (0, -1, 70), (0, -1, 170), np.array([[a]]), np.array([[(92.8 - 70) / 100]]), 5.4, 38, 0)[0, 0]
        n = unit(A3(math.sin(a), -math.cos(a), 0))
        o.append(tag(net(poutre([p + (0, 0, 2.6), p - (0, 0, 2.6)], [2.4], [.8], "or_", tuple(n), 3, 10, 3, 20), 20), "pelvis"))
    # Trousseau de clefs et glands d'or, a gauche
    a0 = .78
    p = enroule(tv, D, (0, -1, 70), (0, -1, 170), np.array([[a0]]), np.array([[(86.0 - 70) / 100]]), 6.2, 38, 0)[0, 0]
    n = unit(A3(math.sin(a0), -math.cos(a0), 0))
    e = A3(math.cos(a0), math.sin(a0), 0)
    ond = lambda P: .22 * np.clip((92 - P[:, 2]) / 50, 0, 1) ** 1.4
    L = [anneau_(p, e, (0, 0, 1), 3.6, .55, "fer_p", 21, 6)]
    for i, (dx, l) in enumerate(((-.30, 13), (0, 16), (.28, 11))):
        d = unit(A3(0, 0, -1) + e * dx)
        q0 = p + d * 3.4 + n * (.5 * (i - 1))
        x = unit(np.cross(d, n))
        L += [anneau_(q0 + d * 1.6, x, d, 1.7, .5, "or_" if i == 1 else "fer_p", 13, 5), net(tube([q0 + d * 3.2, q0 + d * l], [.62, .55], 6, M["or_" if i == 1 else "fer_p"]), 20)]
        for y in (1.2, 3.2):
            L.append(poutre([q0 + d * (l - y), q0 + d * (l - y) + x * (2.8 - .5 * (y > 2))], [.55], [.35], "or_" if i == 1 else "fer_p", tuple(n), 4, 6, 3, 20))
    o += tags(L, "skirt", ond)
    a0 = -.85
    p = enroule(tv, D, (0, -1, 70), (0, -1, 170), np.array([[a0]]), np.array([[(85.0 - 70) / 100]]), 6.0, 38, 0)[0, 0]
    o += tags(gland_(p, (0, -.1, -1), 2.1) + gland_(p + (-4.0, 1.6, -3.0), (-.1, -.1, -1), 1.8), "skirt", ond)
    # Tassettes de cuir bordees d'or, laissant les cuisses libres
    n = 9
    for i in range(n):
        a = (i + .5) * TAU / n + .001
        if abs(math.atan2(math.sin(a), math.cos(a))) < .40:
            continue

        def ec(u, w, a=a, i=i):
            x = u * 2 - 1
            b = a + x * (PI / n) * 1.10 * np.interp(w, [0, .6, .88, 1], [1, 1.02, .80, .20])
            r = 25.0 + 4.6 * w + 1.1 * (1 - x * x)
            return np.sin(b) * r, -1.6 - np.cos(b) * r * .86, 91.0 - (25.0 + 2 * math.sin(i * 2.3)) * w
        q = ecaille(ec, "cuirb", "or_v", (0, -1, 78), 6, 6, 9, 9, .9, 1.1, t="skirt", wave=ond)
        o.append(q)
        for w_ in (.30, .58):
            c = A3(*[float(x) for x in ec(np.array(.5), np.array(w_))]) + A3(math.sin(a), -math.cos(a), 0) * 1.0
            o.append(tag(net(H.blob(tuple(c), (1.1, 1.1, 1.1), "or_", sub=1), 16), "skirt", ond))
    for s, l, w_ in ((-1, 40, 10.5), (1, 38, 11.5)):                                # pan royal devant et derriere, bas dechire et crotte
        dc = dechire(14, 5 + s, (.2, 4.0), 1)

        def pn(u, w, s=s, l=l, w_=w_, dc=dc):
            x = u * 2 - 1
            y = s * (22.5 + 4.6 * w ** 1.2 + 1.6 * (1 - x * x)) - 1.6 - (1.6 if s < 0 else 0) + 1.2 * pli(x * 6 + 2) * w * s
            return x * w_ * (.82 + .26 * w), y, 91.5 - (l - 3.5 * np.abs(x) - dc(u)) * w
        o.append(pan(pn, "velours", "or_", 20, 15, .6, 1.3, (0, 0, 78), "skirt", lambda P: .35 * np.clip((92 - P[:, 2]) / 50, 0, 1) ** 1.4, (0, 1, 1, 1), "doublure", (.9, .4), 14, 15))
    F = k.L
    jambe_(k, "culotte", ((-.02, .12, .45, .80, 1.0), (1.2, 1.9, 1.8, 1.7, 1.4)), plis=6, creux=1.0)
    for a in (1.75, -1.6):
        couture_jambe(k, F, a, "fil", 2.9, 30, 82)
    piece_jambe(k, F, 60, 74, -.75, .55, "cuirb", "cuirn", 3.6, "l", "thigh_l", a="g", b="h", bombe=.3)
    piece_jambe(k, F, 58, 72, 2.3, 3.7, "gamb", "cuirb", 3.6, "lr", "thigh_l", a="g", b="h", bombe=.3)
    jambiere(k, F, "plast", "or_", 14, 46, 2.0, 1.8, 1.8, 7.5, 1.0, fil=None)
    for i, (z0, z1) in enumerate(((15, 27), (25, 36), (34, 45))):                    # cuir lace derriere le mollet
        piece_jambe(k, F, z0, z1, 1.72, 4.56, "cuirb" if i % 2 else "cuirn", "or_v", 1.4 + .25 * i, "lr", "calf_l", 11, 4, .8, .6, bombe=.4)
    sangles_nettes(k, F, (21, 39), "cuirn", "or_", 1.2)
    for q, t in sabot_(k, SOIE0 * 1.6, SOIE2, "corne", 1.22, "or_v", (5.5, 8.0)):
        k.membre(q, t)


def manteau_(o, k, tv, D):
    """Manteau royal : velours bordeaux, large col d'hermine mouchete de noir, bas d'hermine creve de boue."""
    ou = lambda u: 3.5 * np.sin(np.asarray(u) * 9 + 1) + 2.0 * np.sin(np.asarray(u) * 23)
    a_, b_ = np.random.default_rng(4).uniform(0, TAU, 2)

    def f(u, v):                                                                   # drape epais : la doublure ne perce pas le velours
        x = u * 2 - 1
        s = x * PI * 3.6 + a_ + .7 * np.sin(x * 2.4 + b_) + .4 * v * np.sin(x * 5)
        d = (np.sin(s) + .27 * np.sin(2 * s)) * (1 - .55 * np.clip((x - .45) / .5, 0, 1))              # plis couches d'un seul cote : pas de liseres blancs
        y = 24.6 + 17.4 * v ** 1.25 - (5 + 3 * (1 - v)) * np.abs(x) ** 2.0 * (1 - .45 * v) + d * 2.0 * (.12 + .88 * v ** .8)
        return x * (27.0 + 18.0 * v ** .85), y, 150 - 5.5 * x * x * (1 - v) + (17 - 150 + ou(u)) * v
    o.append(fixe(pan(f, "velours", "or_", 30, 96, 1.0, 1.1, (0, -20, 90), "cape", lambda P: np.clip((150 - P[:, 2]) / 133, 0, 1) ** 1.4, (1, 1, 1, 1), "doublure", None, 50, 14)))
    o[-1] = net(o[-1], 62)
    g = np.random.default_rng(6)
    P = [(-10.5, -21.5, 139.5), (-22.0, -14.0, 145.5), (-28.5, 0, 150.0), (-20.0, 13.0, 155.0), (0, 18.0, 156.5), (20.0, 13.0, 155.0), (28.5, 0, 150.0), (22.0, -14.0, 145.5), (10.5, -21.5, 139.5)]
    for q in fourrure(P, 6.3, 1100, 37, 17, 5.8, 1.18, HERMINE * 1.25, HERMINE2 * 1.10, 7, "chest", (.62, .95, 1.05, 1.05, 1.1, 1.05, 1.05, .95, .62)):
        V, C = getV(q), get_col(q, "peint")
        C[:, :3] = melange(C[:, :3], BOUE * 1.7, sstep(142, 135, V[:, 2] + 2.0 * np.sin(V[:, 0] * .4)) * .55)
        set_col(q, "peint", C.astype(np.float32))
        o.append(q)
    S = spline(np.asarray(P, float), 90)
    K = []
    for i in range(40):                                                            # queues d'hermine noires
        s = int(4 + 82 * (i + .5) / 40)
        t = unit(S[min(s + 1, 89)] - S[max(s - 1, 0)])
        ou_ = unit(A3(S[s][0], S[s][1] + 1.0, 0))
        b = (-.55, .15, .75)[i % 3] + g.uniform(-.1, .1)
        n = unit(ou_ * math.cos(b) + A3(0, 0, 1) * math.sin(b))
        p = S[s] + n * (6.6 if 8 < s < 82 else 4.6)
        d = unit(A3(0, 0, -1) - n * -n[2] + t * g.uniform(-.2, .2))
        K.append(([p - d * .6 - n * .4, p + d * 1.2 + n * .3, p + d * 2.8 + n * .3, p + d * 4.4 - n * .1], .85, A3(.030, .024, .024), A3(.055, .040, .036), n))
    o.append(tag(poils(K, .7), "chest"))
    # Bas d'hermine, sale
    X = np.linspace(-.97, .97, 15)
    f = lambda x: (x * 45.5, 42.0 - 2.75 * x * x + .4, 17 + float(ou((x + 1) / 2)) + 1.0)
    for q in fourrure([f(x) for x in X], 3.4, 600, 32, 9, 4.8, 1.08, HERMINE * .95, HERMINE * 1.45, 9, "cape", (.8, 1, 1.1, 1, 1.1, 1, .8), dehors=.25):
        V, C = getV(q), get_col(q, "peint")
        C[:, :3] = melange(C[:, :3], BOUE * 1.3, sstep(18.5, 12.5, V[:, 2] - 2.5 * np.sin(V[:, 0] * .3)) * .85)
        set_col(q, "peint", C.astype(np.float32))
        o.append(tag(q, "cape", 1.0))
    for s in (1, -1):                                                              # agrafes et chaine
        c = A3(s * 12.0, -27.4, 139.0)
        o += tags([net(q, 22) for q in cabochon(tuple(c), 3.2, 3.2, "grenat", "or_", (s * .15, -1, .15), 1.6, 16, 1.0)], "chest")
    o += tags(chaine_([(-10.5, -28.2, 137.0), (-5, -28.0, 133.4), (0, -28.0, 132.4), (5, -28.0, 133.4), (10.5, -28.2, 137.0)], 1.5, "or_", .7), "chest")


if __name__ == "__main__":
    recule(1.06, 4)
    principal2(globals())
