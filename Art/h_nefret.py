"""Nefret, la Scribe des Sables : archiviste de Sahr-Vey, voile ocre, collier de ceramique, stylet geant de bronze bleu (voir CHAMPIONS_60.md, 40).

Lancer : pool.ps1 'h_nefret:croquis40' | 'h_nefret:champion40' | 'h_nefret:arme40'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from lot40 import *

brancher(sys.modules[__name__])
_coque = bd._coque

SQUELETTE = "Quinn"
TEINT = (.250, .128, .074)
NOIR, BRUNC = A3(.030, .018, .016), A3(.120, .066, .044)
TURQ = (.10, .85, .80)
SABLE, SABLEC = A3(.560, .350, .140), A3(.860, .640, .340)


# ------------------------------------------------------------------ Matieres et ecriture
def signe(i, u, w):
    """Dix signes inventes pour le jeu (distance signee, repere -1..1)."""
    cap = lambda x0, y0, x1, y1, r=.10: np.hypot(u - x0 - (x1 - x0) * np.clip(((u - x0) * (x1 - x0) + (w - y0) * (y1 - y0)) / ((x1 - x0) ** 2 + (y1 - y0) ** 2), 0, 1), w - y0 - (y1 - y0) * np.clip(((u - x0) * (x1 - x0) + (w - y0) * (y1 - y0)) / ((x1 - x0) ** 2 + (y1 - y0) ** 2), 0, 1)) - r
    r, a = np.hypot(u, w), np.arctan2(w, u)
    mi = lambda *L: np.minimum.reduce(L)
    if i == 0:                                                                     # oeil qui pleure
        l = np.maximum(np.hypot(u, w - 1.02), np.hypot(u, w + .62)) - 1.0
        return mi(np.abs(l) - .075, np.hypot(u, w - .20) - .20, cap(.25, -.18, .15, -.85), cap(-.30, -.16, -.75, -.70, .08))
    if i == 1:                                                                     # trois vagues
        return mi(*[np.abs(w - h - .16 * (np.abs(((u * 2.2) % 1) - .5) * 4 - 1)) - .085 for h in (-.62, 0, .62)]) + np.maximum(np.abs(u) - .86, 0)
    if i == 2:                                                                     # roseau
        return mi(cap(0, -.9, 0, .9, .075), *[cap(0, .75 - .36 * q, .55 - .05 * q, .95 - .36 * q, .065) for q in range(4)])
    if i == 3:                                                                     # soleil qui se couche
        return mi(np.maximum(np.abs(np.hypot(u, w + .1) - .62) - .085, -.1 - w), np.hypot(u, w - .18) - .20, cap(-.9, -.22, .9, -.22, .085), cap(-.5, -.62, .5, -.62, .085))
    if i == 4:                                                                     # escalier
        return mi(cap(-.85, -.75, -.85, -.2), cap(-.85, -.2, -.25, -.2), cap(-.25, -.2, -.25, .3), cap(-.25, .3, .35, .3), cap(.35, .3, .35, .8), cap(.35, .8, .85, .8), cap(-.85, -.75, .85, -.75), cap(.85, -.75, .85, .8))
    if i == 5:                                                                     # peigne
        return mi(cap(-.7, .55, .7, .55, .12), *[cap(-.66 + .44 * q, .5, -.66 + .44 * q, -.75 + .12 * (q % 2), .07) for q in range(4)])
    if i == 6:                                                                     # jarre
        return mi(np.abs(np.hypot(u, (w + .22) * .92) - .58) - .085, cap(-.24, .42, -.34, .85, .08), cap(.24, .42, .34, .85, .08), cap(-.42, .88, .42, .88, .085), cap(-.45, -.1, .45, -.1, .06))
    if i == 7:                                                                     # oiseau a long bec
        return mi(np.maximum(np.hypot(u + .12, (w + .05) * 1.5) - .50, .0 - np.hypot(u, w) * 0 - 9), cap(.22, .15, .28, .70, .10), cap(.28, .74, .85, .52, .06), cap(-.05, -.3, -.1, -.9, .06), cap(.15, -.3, .15, -.9, .06), cap(-.5, .05, -.92, -.25, .09))
    if i == 8:                                                                     # corne de lune et clou
        return mi(np.maximum(np.hypot(u, w) - .80, .62 - np.hypot(u, w - .34)), cap(0, .15, 0, .85, .08))
    return mi(np.abs(np.hypot(u, w * .78) - .58) - .08, cap(0, -.7, 0, .7, .06), *[cap(s * .5, h, s * .95, h + .28, .06) for s in (1, -1) for h in (-.45, 0, .4)])


def ecriture(nom, cols=4, rangs_=5, seed=1, res=1024, regle=True, k=.36):
    """Page d'ecriture repetable : colonnes de signes separees par un filet."""
    y, x = np.meshgrid((np.arange(res) + .5) / res, (np.arange(res) + .5) / res, indexing="ij")
    g, A = np.random.default_rng(seed), np.zeros_like(x)
    cx, cy = 1.0 / cols, 1.0 / rangs_
    aa = 2.4 / res
    dern = -1
    for c in range(cols):
        for r in range(rangs_):
            i = int(g.integers(0, 10))
            i = (i + 1) % 10 if i == dern else i
            dern = i
            s = k * min(cx, cy) * g.uniform(.92, 1.1)
            u, w = (x - (c + .5) * cx) / s, (y - (r + .5) * cy) / s
            m = (np.abs(u) < 1.35) & (np.abs(w) < 1.35)
            q = np.zeros_like(A)
            q[m] = np.clip(.5 - signe(i, u[m] * g.choice((1, -1)), w[m]) * s / aa, 0, 1)
            A = np.maximum(A, q)
        if regle:
            A = np.maximum(A, np.clip(.5 - (np.abs(((x - c * cx + .5) % 1) - .5) - .0035) / aa, 0, 1))
    motif(nom, A.astype(np.float32))


def matieres_():
    matieres()
    acier_("bronze_b", (.040, .135, .175), rough=.34, lo=.42, hi=2.0, edge=2.1, bump=.08, scale=.06)
    acier_("bronze_c", (.110, .330, .370), rough=.28, lo=.55, hi=1.6)
    acier_("cuivre_n", (.440, .200, .070), rough=.30, lo=.45, hi=1.7)
    acier_("tranchant", (.420, .640, .640), rough=.18, lo=.78, hi=1.30)
    for n, c in (("email_t", (.022, .400, .375)), ("email_b", (.022, .085, .205)), ("email_o", (.600, .270, .050)), ("email_c", (.640, .560, .410))):
        mk(n, c, .20, .06, lo=.55, hi=1.5, edge=1.6, scale=.09, ao=5, bump=.05, cavity=.9, genre=None)
    mk("sable", tuple(SABLE), .95, .0, lo=.55, hi=1.55, edge=.8, scale=.35, ao=5, bump=.30, bump_scale=2.0, cavity=.9, genre=None)
    braise_("lueur_t", TURQ)
    braise_("lueur_c", (.62, 1.0, .93))
    for n, c in (("bronze_b", (.10, .24, .29)), ("bronze_c", (.26, .50, .53)), ("cuivre_n", (.62, .33, .15)), ("tranchant", (.70, .88, .87)), ("email_t", (.05, .58, .55)), ("email_b", (.06, .16, .33)), ("email_o", (.75, .38, .10)), ("email_c", (.78, .70, .55)), ("sable", (.72, .50, .24)), ("lueur_t", (.15, .95, .88)), ("lueur_c", (.7, 1, .95))):
        M[n].diffuse_color = (*c, 1)
    if "cuir_o" not in M:
        mk("cuir_o", (.200, .095, .040), .52, .0, lo=.5, hi=1.8, edge=1.8, scale=.07, ao=6, bump=.1, cavity=.9)
    if "bande_t" not in M:
        mk("bande_t", (.030, .270, .265), .62, .0, lo=.5, hi=1.7, edge=1.0, scale=.05, ao=6, bump=.05, cavity=.9)


# ------------------------------------------------------------------ L'arme
def volute_sable(P, R, seed=0, n=3, r=.75, nb=46, ecart=1.5):
    """Coulee de sable : plusieurs filets effiles qui se tressent, des grains autour, quelques eclats turquoise."""
    g = np.random.default_rng(seed)
    S = spline(np.asarray(P, float), 44)
    T = unit(np.gradient(S, axis=0))
    u = unit(np.cross(T, (.2, .3, 1)))
    w = np.cross(T, u)
    t = np.linspace(0, 1, 44)
    Rk = np.interp(t, np.linspace(0, 1, len(R)), R)
    L = []
    for i in range(n):
        a = i * TAU / n + 3.2 * t + g.uniform(0, 1)
        X = S + (u * np.cos(a)[:, None] + w * np.sin(a)[:, None]) * (Rk * ecart * .5)[:, None]
        rr = Rk * r * g.uniform(.55, 1.1) * (1 + .22 * np.sin(t * 40 + i * 2) * g.uniform(.5, 1)) * np.interp(t, [0, .06, .8, 1], [.6, 1, .8, .05])
        L.append(net(tube(X, np.maximum(rr, .03), 6, M["sable"]), 24))
    i = g.integers(3, 44, nb)
    C = S[i] + g.normal(0, 1, (nb, 3)) * (Rk[i] * ecart * .75 + .3)[:, None]
    L.append(grains(C, g.uniform(.16, .42, nb), "sable", seed))
    i = g.integers(6, 44, nb // 3)
    L.append(grains(S[i] + g.normal(0, 1, (nb // 3, 3)) * (Rk[i] * ecart * .7 + .3)[:, None], g.uniform(.16, .34, nb // 3), "lueur_t", seed + 9))
    return L


def stylet():
    """Stylet de scribe a la taille d'une lance : bec taille en biais, ombelle de papyrus, spatule pour effacer."""
    L = [net(lathe([(1.5, -46), (1.8, -40), (1.6, -13), (1.6, 13), (1.9, 30), (2.3, 46)], 8, M["bronze_b"], "hampe"), 14)]
    for s in (0, PI):                                                              # deux fils de cuivre qui montent
        for z0, z1 in ((-37, -14), (14, 41)):
            z = np.linspace(z0, z1, 34)
            a = s + (z - z0) * .34
            r = np.interp(z, [-46, -40, -13, 13, 30, 46], [1.55, 1.85, 1.65, 1.65, 1.95, 2.3])
            L.append(net(tube(np.stack([np.cos(a) * r, np.sin(a) * r, z], 1), .27, 4, M["cuivre_n"]), 0))
    poignee(L, -11, 11, 1.8, "cuir_o", "cuivre_n", 1.6, 1.0)
    bagues(L, [(-13, 1.6, 2.8), (13, 1.6, 2.8), (-40, 1.5, 2.9)], "cuivre_n")
    for z, m_ in ((-16.4, "email_t"), (16.4, "email_t"), (-36.8, "email_t")):
        L.append(net(lathe([(1.8, z - 1.3), (2.5, z - .9), (2.7, z), (2.5, z + .9), (1.8, z + 1.3)], 12, M[m_], "email"), 20))
    # Spatule : pour effacer
    W = [(0, 1.7), (.25, 2.0), (.62, 5.4), (.88, 7.6), (1, 7.0)]
    L += tranche([(0, 0, -41), (0, 0, -54), (0, 0, -69)], W, W, [(0, 1.8), (.4, 1.5), (1, .22)], [(-1, .2, "tranchant"), (-.80, .85, "bronze_b"), (-.34, 1, "cuivre_n"), (-.24, 1.2, "email_t"), (.24, 1.2, "cuivre_n"), (.34, 1, "bronze_b"), (.80, .85, "tranchant"), (1, .2, None)], 20, angle=16)
    # Ombelle de papyrus
    L.append(net(lathe([(2.3, 40), (3.4, 41), (3.5, 43), (2.6, 44.5), (2.6, 46), (4.4, 51), (6.2, 55), (5.2, 56.5), (2.4, 57)], 14, M["bronze_b"], "ombelle"), 18))
    for i in range(12):
        a = i * TAU / 12
        d = A3(math.cos(a), math.sin(a), 0)
        L.append(petale(d * 2.7 + (0, 0, 45.5), unit(d * .42 + A3(0, 0, 1)), d, 13.5 if i % 2 else 11.5, 1.55, "email_t" if i % 2 else "bronze_c", None, .34, .40, .18, 7, 5, .2))
    for z, r in ((41.8, 3.75), (44.6, 2.95)):
        L.append(anneau_((0, 0, z), (1, 0, 0), (0, 1, 0), r, .48, "cuivre_n", 21, 5))
    # Le bec : large plume de bronze, une epaule pleine, l'autre entaillee en biais
    C = [(0, 0, 53), (0, .4, 80), (0, -1.6, 108), (0, -4.2, 132)]
    wa = [(0, 3.6), (.10, 7.4), (.30, 9.6), (.52, 9.0), (.76, 4.8), (.92, 1.6), (1, 0)]
    wb = [(0, 3.6), (.10, 7.4), (.28, 9.4), (.44, 8.2), (.56, 4.0), (.72, 2.4), (1, 0)]
    co = lambda q: [(0, q * .7), (.12, q), (.62, q), (.84, 0), (1, 0)]
    L += tranche(C, wa, wb, [(0, 2.6), (.2, 2.2), (.7, 1.5), (1, .10)], [(-1, .04, "tranchant"), (-.74, .74, "cuivre_n"), (-.66, .92, "bronze_b"), (co(-.24), 1.0, "cuivre_n"), (co(-.15), 1.18, "lueur_t"), (0, .55, "lueur_t"), (co(.15), 1.18, "cuivre_n"), (co(.24), 1.0, "bronze_b"), (.66, .92, "cuivre_n"), (.74, .74, "tranchant"), (1, .04, None)], 60, angle=16)
    for s in (1, -1):                                                              # l'event, comme sur une plume
        L += [net(q, 20) for q in cabochon((s * 2.1, .2, 78), 3.1, 3.1, "lueur_c", "cuivre_n", (s, 0, 0), .7, 18, .85)]
        L.append(anneau_((s * 2.3, .2, 78), (0, 1, 0), (0, 0, 1), 4.9, .36, "bronze_c", 27, 5))
    for y0, z0, i in ((5.0, 68.5, 0), (5.6, 87.5, 6), (-5.4, 68.0, 3), (-5.0, 88.5, 8), (4.4, 97.5, 4)):       # signes graves
        for s in (1, -1):
            sg = {0: [[(-1.4, 0), (0, 1), (1.4, 0), (0, -.8), (-1.4, 0)], [(.3, -.7), (.1, -2.0)]], 6: [[(-.6, 1.2), (-1.1, -.2), (0, -1.4), (1.1, -.2), (.6, 1.2)], [(-1, 1.5), (1, 1.5)]], 3: [[(-1.2, -.3), (-.8, .9), (0, 1.3), (.8, .9), (1.2, -.3)], [(-1.6, -.5), (1.6, -.5)], [(-.8, -1.3), (.8, -1.3)]],
                  8: [[(-1.3, .8), (-.8, -.7), (0, -1.1), (.8, -.7), (1.3, .8)], [(0, 0), (0, 1.5)]], 4: [[(-1.2, -1), (-1.2, -.1), (-.2, -.1), (-.2, .8), (.9, .8)]]}[i]
            for P in sg:
                L.append(net(tube([(s * 2.10, y0 + a * .95, z0 + b * .95) for a, b in P], .24, 4, M["lueur_t" if i in (0, 8) else "cuivre_n"]), 20))
    # Le sable suit le bec comme de l'encre
    t = np.linspace(0, 1, 9)
    L += volute_sable([(math.cos(4.2 * q + .8) * (7.5 - 3.6 * q), math.sin(4.2 * q + .8) * (11.5 - 7.0 * q) - 3.6 * q ** 2, 60 + 66 * q) for q in t], [.5, 1.2, 1.3, 1.0, .5], 4, 2, .72, 40, 1.4)
    # Etiquettes de ceramique au bout d'un cordon
    for l, d, m_ in ((15, (.2, .7, -1), "email_c"), (22, (-.15, .45, -1), "email_t")):
        a = A3(0, 3.0, 41.5)
        b = a + unit(d) * l
        L.append(net(tube(spline([a, (a + b) / 2 + (0, 1.6, .5), b], 9), .26, 4, M["cuir_o"]), 20))
        L.append(poutre([b, b + unit(d) * 5.2], [1.5], [.42], m_, (1, 0, 0), 4, 8, 4, 18))
        L.append(net(H.blob(tuple(b - unit(d) * .5), (.8, .8, .8), "cuivre_n", sub=1), 20))
    return L


arme_seule = stylet


def vues_arme(c, h):
    return [("a", 0, 2, 480, (520, 1000), (0, 0, 30)), ("b", -48, 12, 480, (520, 1000), (0, 0, 30)), ("c", 0, 2, 215, (700, 1000), (0, 0, 88))]


# ------------------------------------------------------------------ La tete
def voile(v):
    """Voile de lin : serre sur le crane, il passe derriere les oreilles et tombe dans le dos ; un pan revient sur l'epaule gauche."""
    c = E0 + A3(0, 1.7, 2.6)
    n, m = 40, 85
    w, u = np.linspace(0, 1, n), np.linspace(-1, 1, m)
    G = np.zeros((n, m, 3))
    K = np.arange(22, 2, -.15)
    for i, q in enumerate(w):
        el = np.interp(q, [0, .55], [86, -22])
        z_front = np.interp(q, [0, .10, .20, .28, .34, .45, .55, .70, .84, 1], [180, 180, 180, 180, 128, 112, 104, 84, 74, 66])
        a = np.radians(u * z_front)                                               # 0 = derriere
        if q <= .55:
            e = math.radians(el)
            D = np.stack([np.sin(a) * math.cos(e), np.cos(a) * math.cos(e), np.full(m, math.sin(e))], 1)
            X = c + D[:, None] * K[:, None]
            val = v.at(v.nu, X.reshape(-1, 3)).reshape(m, -1)
            r = K[np.argmax(val < 0, 1)]
            G[i] = c + D * (r + .85 + .5 * sstep(.2, .55, q))[:, None]
        else:
            z = np.interp(q, [.55, .66, .78, .90, 1], [E0[2] - 5.0, 157.5, 149.5, 139.0, 126.0])
            rx = np.interp(q, [.55, .66, .78, .90, 1], [8.9, 9.6, 14.5, 18.6, 20.5])
            ry = np.interp(q, [.55, .66, .78, .90, 1], [9.4, 9.0, 13.2, 16.8, 18.5])
            y0 = np.interp(q, [.55, .66, 1], [E0[1] + 2.4, .8, .2])
            G[i] = np.stack([np.sin(a) * rx, y0 + np.cos(a) * ry, np.full(m, z) + 2.5 * np.abs(np.sin(a)) * sstep(.7, 1, q)], 1)
    G = flou(flou(G, 1.6, 0), 1.0, 1)
    q = w[:, None]
    ax = np.stack([0 * G[..., 0], 0 * G[..., 0] + 1.0, G[..., 2]], 2)
    pl = pli(u[None] * 21 + 1.5 * np.sin(u[None] * 5) + 2.0 * q) * (.16 + 1.25 * sstep(.45, 1, q)) + .22 * pli(q * 60 + 9 * np.abs(u[None]) ** 1.5) * sstep(.05, .2, q) * sstep(.62, .5, q)
    G = G + unit((G - ax) * (1, 1, .3)) * pl[..., None]
    o = coque(G, "voile", "bande_t", tuple(E0 + (0, 2, -8)), .55, .8, .2, .14, -.1, 84, 40, False, (0, 1, 1, 1), True, doublure="ocre", fil=(.7, .35), angle=30)
    apply_mod(o, "DECIMATE", ratio=.35)
    return tag(net(o, 30), "hair"), G


def tete(k):
    sk = A3(*TEINT)
    encre = (.030, .420, .400)
    v, T = tete4(k, TEINT, dict(menton=(0, .10, -.35), menton2=(.55, -.10, -.30), angle=(.55, -.10, -.30), joue=(1.00, -.80, .05), pommette=(.35, -.45, -.20), tempe=(-.25, 0, 0), nez=(0, .45, .15), base_nez=(0, .20, .05), aile=(.95, -.05, .02), racine=(.30, .85, -.10), bouche=(.45, .0, -.05), levre=(0, -.85, -.10), arcade=(.15, .15, .30), coin_ext=(.10, .05, .10), front=(0, -.45, .20)), 12000, 1.03,
                 iris=(.200, .100, .030), sourcil=tuple(NOIR), levres=(.330, .110, .085), cils=True, fronce=.13, epais=1.15, fard=(.020, .230, .225), trait_=1.35, regard=(.05, -.03),
                 sourcils=[(1.05, 2.05), (2.5, 2.62), (4.2, 2.95), (5.6, 2.55), (6.6, 1.75)],
                 marques=[([(4.6, .05), (5.7, .20), (7.0, .95)], [.17, .15, .02], tuple(NOIR * .5), .95, True), ([(4.2, -.75), (4.7, -1.9), (4.2, -2.9), (3.7, -2.75)], [.07, .10, .09, .02], tuple(NOIR * .5), .92, True),
                          ([(0, -8.6), (0, -10.4)], [.16, .10], encre, .95, False), ([(.65, -8.9), (.55, -10.1)], [.10, .05], encre, .95, True), ([(0, 3.6), (0, 4.9)], [.05, .16], encre, .9, False), ([(5.4, -2.6), (5.42, -2.6)], [.16, .16], encre, .9, True), ([(5.9, -1.7), (5.92, -1.7)], [.11, .11], encre, .9, True), ([(4.75, -3.35), (4.77, -3.35)], [.11, .11], encre, .9, True),
                          ([(1.7, -2.9), (2.7, -4.5), (3.1, -5.9)], [.02, .075, .02], tuple(sk * .48), .45, True)])
    V, G = voile(v)
    T.append(V)
    # Le pan qui revient sur l'epaule gauche
    P = [(5.2, 9.6, 156.4), (10.0, 6.8, 156.0), (14.2, .4, 154.8), (14.6, -7.4, 152.2), (12.8, -14.8, 146.0), (11.0, -18.2, 136.0), (10.4, -18.6, 125.0), (11.2, -17.8, 113.0)]
    q, B_ = drape(P, [2.6, 5.0, 6.6, 6.4, 5.4, 4.6, 4.6, 5.0], (0, 4, 132), "voile", "bande_t", "ocre", 4.5, .75, seed=3)
    T.append(q)
    for i in range(7):
        a = B_[int(round((i + .5) / 7 * (len(B_) - 1)))]
        T += tags([net(tube([a, a + (0, -.3, -3.0)], .16, 4, M["cuir_o"]), 0), net(H.blob(tuple(a + (0, -.3, -3.4)), (.62, .62, .72), "email_t" if i % 2 else "email_o", sub=1), 20)], "chest")
    # Bandeau de turquoise : deux cordons, une file de carreaux, une grande plaque
    n = 44
    az = np.linspace(0, TAU, n, endpoint=False)
    r_ = []
    for a in az:
        h_ = .50 + .16 * math.cos(a)
        q = sur_crane(v, v.nu, [(math.sin(a) * .9, -math.cos(a) * .9, h_)] * 2, 1.55, 1.55, n=2)[0]
        r_.append(q)
    R = flou(np.array(r_), 1.2, 0, True)
    ex = unit((R - (E0 + (0, 1.7, 5))) * (1, 1, .2))
    T.append(tag(coque(np.stack([R + ex * d + A3(0, 0, h) for h, d in ((1.75, -.15), (.6, .10), (-.6, .10), (-1.75, -.1))]), "cuir_o", "cuivre_n", tuple(E0 + (0, 1.7, 5)), .45, .30, .18, .12, -.3, n, 4, True, (1, 1, 0, 0), angle=26), "head"))
    for i in range(n):
        if i in (0, 1, n - 1):
            continue
        p, x_ = R[i] + ex[i] * .75, ex[i]
        T.append(tag(poutre([p + (0, 0, 1.15), p - (0, 0, 1.15)], [.52], [.42], "email_t" if i % 3 else "email_c", tuple(x_), 5, 8, 3, 18), "head"))
    p, x_ = R[0] + ex[0] * 1.0, unit(ex[0] + A3(0, 0, .25))
    T += tags([net(q, 20) for q in cabochon(tuple(p), 2.0, 2.6, "email_t", "cuivre_n", tuple(x_), .9, 16, .55)] + [net(q, 0) for q in cabochon(tuple(p + x_ * .75), .75, 1.2, "lueur_c", "cuivre_n", tuple(x_), .4, 10, .22)], "head")
    for s in (1, -1):                                                              # aile de roseaux de chaque cote de la plaque
        for i in range(4):
            j_ = (s * (2 + i)) % n
            q = R[j_] + ex[j_] * .9
            T.append(tag(net(pointe([q + (0, 0, .6), q + ex[j_] * .5 + (s * .3, 0, 2.6), q + ex[j_] * .2 + (s * .8, 0, 5.0 - .8 * i)], .62, .05, "cuivre_n" if i % 2 else "bronze_c", 7, 5, (tuple(ex[j_]), .5), [.8, 1, .05]), 16), "head"))
        # Pendeloques de tempe
        j_ = (s * 9) % n
        for d_, l in ((0, 4), (1, 5), (2, 3)):
            q = R[(j_ + s * d_) % n] + ex[(j_ + s * d_) % n] * .9 - (0, 0, 1.4)
            for h in range(l):
                T.append(tag(net(H.blob(tuple(q - (0, 0, .9 + 1.55 * h)), (.52, .52, .74), ("email_t", "email_c", "email_o")[(h + d_) % 3], sub=1), 20), "head"))
            T.append(tag(net(tube([q, q - (0, 0, 1.5 * l + .8)], .10, 3, M["cuivre_n"]), 0), "head"))
    # Deux nattes fines qui sortent du voile, devant
    from h_thessaly import natte_
    for s, l in ((1, 17), (-1, 21)):
        p = e0(s * 7.2, -4.3, 3.2)
        o, S_, D_ = natte_([p, p + (s * .9, -.6, -3), p + (s * 1.3, -1.4, -l * .55), p + (s * .4, -3.0, -l)], .66, NOIR * 1.7, BRUNC, None, "head", 6, 0, .7, int(l))
        T.append(o)
        for q in (.55, .8, .97):
            i = int(q * (len(S_) - 1))
            T.append(tag(net(tube([S_[i] - D_[i] * .7, S_[i] + D_[i] * .7], [.98, .98], 8, M["email_t" if q > .6 else "cuivre_n"]), 22), "head"))
    log("tete")
    return v, T


# ------------------------------------------------------------------ Le champion
SF, SX, SY, SZ = [0, 3, 6, 10, 14, 18], [8.0, 11.0, 14.2, 18.2, 21.8, 24.6], [9.2, 11.2, 13.0, 14.9, 16.6, 17.9], [153.4, 153.0, 151.6, 148.8, 145.0, 140.4]


def collier(o):
    """Large collier de ceramique : cinq rangs de carreaux sur une peau de cuir."""
    def f(u, w, e=0.0):
        a = TAU * u
        s = 1.0 + 15.6 * w
        x, y, z = (np.interp(s, SF, q) for q in (SX, SY, SZ))
        av = .5 + .5 * np.cos(a)
        return np.sin(a) * (x + e * .5), .2 - np.cos(a) * (y + e * .5), z + e * .8 - 4.2 * av * w ** 1.2 - 1.0 * (1 - av) * w
    G = grille(lambda u, w: f(u, w, .1), 12, 65)[:, :-1]
    o.append(tag(coque(G, "cuir_o", "cuivre_n", (0, 0, 128), .6, .7, .3, .2, -.4, 64, 10, True, (1, 1, 0, 0), angle=30), "chest"))
    P = lambda u, w: f(u, .05 + .88 * w, .75)
    pal = (lambda j_: "email_c" if j_ % 2 else "email_b", lambda j_: "email_t", lambda j_: "email_b" if j_ % 4 == 0 else "email_o", lambda j_: "email_t" if j_ % 2 else "email_c", lambda j_: "email_t" if j_ % 3 else "email_b")
    for i, nb in enumerate((30, 34, 38, 42, 40)):
        lo, hi = (0, .17, .36, .56, .74)[i], (.155, .345, .545, .725, 1.03)[i]
        o += tuiles(lambda u, w, lo=lo, hi=hi: P(u, lo + (hi - lo) * w), 1, nb, lambda a, j_, i=i: pal[i](j_), .14, .75, .24, (0, 0, 128), coupe=.45 if i == 4 else 0)


def etui(o):
    """Botte de rouleaux portee en travers du dos, un papyrus deroule qui traine derriere."""
    A, B_ = A3(-21.5, 17.6, 143.0), A3(19.0, 17.6, 104.0)
    d = unit(B_ - A)
    w = A3(0, 1, 0)
    u = np.cross(w, d)
    LG = np.linalg.norm(B_ - A)
    L = []
    g = np.random.default_rng(3)
    ro = [(0, 0, 3.1), (4.7, .4, 2.5), (-4.9, .2, 2.7), (2.4, 4.6, 2.6), (-2.7, 4.7, 2.9), (0, -4.0, 2.2)]
    for i, (a, b, r) in enumerate(ro):
        e0_, e1_ = g.uniform(1, 9), g.uniform(0, 8)
        p, q = A - d * e0_ + u * a + w * b, B_ + d * e1_ + u * a + w * b
        L.append(net(tube([p, p + d * .5, q - d * .5, q], [r * .96, r, r, r * .96], 12, M["papyrus"]), 24))
        for c, s in ((p, -1), (q, 1)):                                             # tranche : la feuille enroulee
            th = np.linspace(0, TAU * 2.6, 34)
            x = np.cross(d, w)
            L.append(net(tube(c + d * s * .12 + (w * np.cos(th)[:, None] + x * np.sin(th)[:, None]) * np.linspace(r * .86, r * .16, 34)[:, None], .20, 4, M["papyrus_f"]), 0))
        for t in ((.10, .90) if i % 2 else (.16, .84)):
            c = p + (q - p) * t
            L.append(net(tube([c - d * .7, c + d * .7], [r + .28, r + .28], 12, M["bande_t" if i % 3 else "email_o"]), 22))
        if i in (1, 4):                                                            # sceau de ceramique
            c = p + (q - p) * .16 + w * (r + .5)
            L += [net(x, 20) for x in cabochon(tuple(c), 1.3, 1.3, "email_t", "cuivre_n", (0, 1, .1), .5, 10, .35)]
    for t, k_ in ((.20, 1.0), (.50, 1.0), (.80, 1.0)):                             # sangles qui serrent la botte
        a = np.linspace(0, TAU, 25)
        c = A + d * LG * t + w * 1.4
        G = np.stack([c + d * h + (u * np.cos(a[:-1])[:, None] * 8.0 + w * np.sin(a[:-1])[:, None] * 7.0) for h in (1.5, .5, -.5, -1.5)])
        L.append(coque(G, "cuir_o", "cuivre_n", tuple(c), .55, .4, .2, .12, -.2, 24, 4, True, (1, 1, 0, 0), angle=26))
        L += [net(x, 22) for x in boucle4(tuple(c + w * 7.4 + u * 1.0), (0, 1, 0), tuple(u), 1.9, 1.7, "cuivre_n", .34)]
    for t in (.03, .97):                                                           # plateaux de bois aux deux bouts
        c = A + d * LG * t + w * 1.2
        L.append(poutre([c - u * 9.4, c + u * 9.4], [1.0], [7.6], "bois", tuple(w), 5, 12, 5, 20))
        for x in (-6.6, 6.6):
            L += [net(q, 20) for q in cabochon(tuple(c + u * x + w * 7.7), .9, .9, "cuivre_n", None, (0, 1, 0), .5, 8)]
    o += tags(L, "chest")
    dc = dechire(12, 5, (.2, 3.0), 2)

    def feuille(x, w_):
        q = x * 2 - 1
        z = 122 - (84 - dc(x)) * w_
        return -3.5 - 3.5 * np.sin(w_ * 2.4) + q * (6.8 + .4 * np.sin(w_ * 6)), 26.0 + 6.5 * w_ ** 1.1 + 1.5 * np.sin(w_ * 7.0 + .5) * w_ + .9 * q * np.sin(w_ * 5), z
    o.append(pan(feuille, "papyrus_e", None, 34, 11, .35, .4, (0, -20, 90), "cape", .55, (0, 0, 0, 0), "papyrus", None, 12, 34))
    P = np.array([[float(q) for q in feuille(np.array(x), np.array(.012))] for x in (0, .5, 1)])
    o.append(tag(net(tube([P[0] + (-.6, .3, .8), P[1] + (0, .3, .8), P[2] + (.6, .3, .8)], [2.1, 2.1, 2.1], 11, M["papyrus"]), 24), "chest"))
    for s in (0, 2):
        o.append(tag(net(H.blob(tuple(P[s] + ((-1.6 if s == 0 else 1.6), .3, .8)), (1.2, 1.6, 1.6), "bois", sub=2), 22), "chest"))


def champion40():
    reset()
    rig("Quinn")
    ecriture("glyphes", 4, 5, 3)
    ecriture("glyphes_l", 3, 3, 8, 768, False, .40)
    rayures("fines", ((.5, .11),))
    rayures("fibres", ((.12, .03), (.31, .02), (.55, .04), (.78, .02), (.92, .03)), 1)
    mats3(lin=S_((.600, .475, .300), lo=.60, hi=1.4), ocre=S_((.330, .160, .048)), voile=S_((.540, .300, .082), lo=.55, hi=1.5), bande_t=S_((.030, .270, .265)), tablier=S_((.620, .520, .360), lo=.62, hi=1.35), jupon=S_((.165, .072, .034)), papyrus=S_((.560, .420, .210), lo=.6, hi=1.4), papyrus_e=S_((.600, .465, .250), lo=.62, hi=1.35), papyrus_f=S_((.270, .165, .070)),
          cuir_o=CUIR_((.200, .095, .040)), botte=CUIR_((.150, .076, .036)), fil=S_((.700, .560, .340)), eclat=GLOW_((1, 1, 1)))
    matieres_()
    taches()
    brode("lin", "fines", 2.1, (.500, .380, .225), None, .0, .45)
    brode("lin", "taches", 70.0, (.84, .72, .58), None, .0, .40, ton=True)
    brode("voile", "glyphes_l", 13.0, (.700, .460, .170), None, .0, .60)
    brode("voile", "taches", 30.0, (.72, .60, .48), None, .0, .55, ton=True)
    brode("tablier", "glyphes", 21.0, (.030, .270, .270), None, .0, .95)
    brode("papyrus_e", "glyphes", 19.0, (.070, .060, .055), None, .0, .92)
    brode("papyrus_e", "taches", 40.0, (.74, .60, .44), None, .0, .5, ton=True)
    brode("papyrus", "fibres", 5.0, (.430, .300, .140), None, .0, .55)
    brode("jupon", "glyphes", 24.0, (.420, .230, .085), None, .0, .85)
    brode("ocre", "glyphes_l", 9.0, (.520, .300, .110), None, .0, .7)
    M["crin"].diffuse_color = (.10, .07, .06, 1)
    bd.PLANS.clear()
    bd.PLANS.update(ocre=6.0, tablier=7.0)
    o = []
    k = Chair(o, "femme", {"chest": .97, "clav": 1.02, "spine": .93, "neck": 1.02, "upper": .98, "fore": .98, "mi": .97, "thigh": 1.0, "shin": .98})
    carrure(k, 3.4, 1.10)
    v, T = tete(k)
    tv, D = k.vt, k.T
    o.append(chair_(k, TRONC, lambda p: p[:, 2] > 144, TEINT, "gorge", .6))
    # Robe : haut plisse, large ceinture, jupe droite fendue a gauche
    corsage(k, D, lambda a: 148.0 + 0 * a, lambda a: 97.0 + 0 * a, "lin", None, .9, .4, 0, .2, None, .4, lisse=1.2, m=96)
    croise(o, tv, D)
    k.membre(gaine(k.vb, k.A, k.b, k.a, (.62, 1.04), ([.62, .85, 1.04], [1.6, 1.5, 1.5]), "lin", None, 6, .5, (), 10, 40, seed=2, nv=8), "auto")
    pr = [(14.4, 101), (19.0, 90), (20.6, 72), (21.2, 38), (22.0, 11.5)]
    o.append(jupe([(12.6, 100), (16.8, 90), (18.6, 68), (18.8, 34)], 11, 2.6, "jupon", "bande_t", .0, 0, .82, -1.5, 3, .5, 1.6, 14, 132, ourlet=None, nv=9, fil=(.8, .4)))
    q = jupe(pr, 27, 1.35, "lin", "bande_t", 1.02, .62, .84, -1.5, 5, .55, 2.0, 18, 236, doublure="ocre", fil=(1.0, .45), ourlet=lambda a: 1.6 * np.sin(a * 2 + 1), wave=.35, nv=15, nu=176)
    o.append(q)
    # Pan ecrit devant, a droite ; bordure de carreaux et de perles
    dc = dechire(8, 2, (0, .8), 1)

    def tab(u, w):
        x = u * 2 - 1
        a = -.30 + x * (.40 - .02 * w)
        r = np.interp(w, [0, .2, .55, 1], [16.4, 20.8, 22.6, 24.2])
        return np.sin(a) * r, -1.5 - np.cos(a) * r * .84 + .5 * x * x, 99.5 - (61 - dc(u) * .5) * w
    ond = lambda P: .30 * np.clip((99 - P[:, 2]) / 62, 0, 1) ** 1.4
    o.append(pan(tab, "tablier", "bande_t", 26, 13, .6, 1.2, (0, 20, 70), "skirt", ond, (0, 1, 1, 1), "ocre", (.8, .4), 12, 22))
    for i in range(10):
        p = A3(*[float(q) for q in tab(np.array(.05 + .10 * i), np.array(1.0))])
        for h, m_ in ((1.0, "email_t"), (2.9, "email_o" if i % 2 else "email_b"), (4.9, "email_t")):
            o.append(tag(net(H.blob(tuple(p - (0, 0, h)), (.68, .60, .95), m_, sub=1), 20), "skirt", ond))
    collier(o)
    # Ceinture : echarpe drapee, cordon, boucle de ceramique
    obi(k, 103.0, 5.6, "ocre", None, 1.7, .8, "belly", 60, .8, 4)
    o.append(bague(tv, D, 107.4, 1.0, .6, .3, "bande_t", "cuivre_n", 3.0, .5, t="belly", bord=.3))
    o.append(bague(tv, D, 98.8, 1.5, .9, .3, "cuir_o", "cuivre_n", 2.4, .6, t="pelvis", bord=.35))
    p = tv.onto(D, [(-1.5, 0, 103)], (0, -1, 0), 4.4)[0]
    o += tags([net(q, 20) for q in cabochon(tuple(p), 4.2, 3.2, "email_b", "cuivre_n", (0, -1, .05), 1.1, 20, .7)] + [net(q, 0) for q in cabochon(tuple(p + (0, -.9, .2)), 1.5, 1.5, "lueur_t", "cuivre_n", (0, -1, .05), .6, 12, .4)], "belly")
    for s in (1, -1):
        for i in range(3):
            o.append(tag(poutre([p + (s * (5.2 + 1.5 * i), .35 * (i + 1) - .2, 2.4 - .3 * i), p + (s * (5.2 + 1.5 * i), .35 * (i + 1) - .2, -2.4 + .3 * i)], [.60], [.5], ("email_t", "email_c", "email_o")[i], (0, -1, 0), 5, 8, 3, 18), "belly"))
    n0 = tv.onto(D, [(13.0, 0, 101.5)], unit((1, -.8, 0)), 3.6)[0]
    o += noue(n0, (1, -.7, 0), (0, 0, 1), "ocre", 1.7, (39, 30), "skirt", 2.4, "bande_t", ond)
    ecritoire(o, tv, D)
    # Bandouliere du porte-rouleaux
    q, pt = baudrier(tv, D, (0, -1.0, 124.0), (.64, 0, .77), 1.7, 2.9, "cuir_o", "cuivre_n")
    o.append(tag(q, "chest"))
    p, n, d = pt(PI / 2 + .25, 1.0)
    o += tags(boucle4(p, n, d, 2.6, 2.4, "cuivre_n", .45), "chest")
    etui(o)
    # Bras : grandes manches plissees jusqu'au coude, avant-bras ecrits, le sable en sort
    k.membre(manche_plissee(k), "auto")
    for s in (1, -1):
        q = chairm_(k, AVANT + BRAS, lambda p, s=s: p[:, 0] * s > 0, TEINT, "auto", .85, nom="bras")
        o.append(tatoue(q, k.c * (s, 1, 1), k.b * (s, 1, 1), "bras%d" % (s > 0), lignes_bras(5 + s), tour=.6 * s))
    for c_, L in (("l", ((.10, 1.5, "email_t"), (.24, 1.0, "cuivre_n"), (.32, .8, "email_o"))), ("r", ((.12, 1.0, "cuivre_n"), (.21, 1.0, "email_t"), (.30, 1.0, "cuivre_n"), (.40, 1.6, "email_b")))):
        for t, h, m_ in L:
            menotte(k, c_, m_, "cuivre_n", t, h / 24, .35, .7, .28)
    for s in (1, -1):
        q = main_(k, s, "chair", TEINT, ratio=.55)                                 # le bout des doigts reste bleu d'encre
        V = getV(q)
        dd = np.linalg.norm(V - k.c * (s, 1, 1), axis=1)
        C = get_col(q, "peint").copy()
        C[:, :3] = melange(C[:, :3], A3(.030, .260, .255), sstep(12.5, 16.5, dd) * .85)
        set_col(q, "peint", C.astype(np.float32))
        o.append(q)
    sables(o, k)
    jambes_(o, k)
    allege(o, ("botte", "sombre"), .5)
    allege(o, ("lin", "jupon", "cuir_o"), .72)
    allege(o, ("chair", "papyrus", "sable"), .55)
    allege(o, ("tablier", "ocre"), .5)
    allege(o, ("cuivre_n",), .7)
    o += pour_arme(stylet())
    log("corps")
    return o, T


def croise(o, tv, D):
    """Corsage plisse : deux pans croises qui se resserrent a la taille, un dos fronce."""
    n, m = 13, 73
    couteau = lambda a: 1.15 * (np.mod(a, 1.0) ** .8 - .5)                             # pli couche, arete vive
    u, w = np.linspace(0, 1, m)[None], np.linspace(1, 0, n)[:, None]                   # w = 1 en haut
    for i, s in enumerate((-1, 1)):
        ex_, in_ = 1.05 + .75 * w ** .7, -.62 + .85 * w
        TH = s * (ex_ + (in_ - ex_) * u)
        Z = 106.5 + 37.5 * w
        off = 1.30 + .55 * i + couteau(u * 8 + .22 * np.sin(w * 4 + i)) * (.65 + .35 * w) * sstep(0, .06, u) * sstep(1, .94, u)
        G = enroule(tv, D, (0, -1.2, 70), (0, -1.2, 160), TH, (Z - 70) / 90 + 0 * u, 0, 34, 1.2)
        d = unit((G - (0, -1.2, 0)) * (1, 1, 0))
        G = G + d * off[..., None]
        o.append(tag(coque(G, "lin", "bande_t", (0, 0, 124), .5, .9, .2, .14, -.4, m, n, False, (0, 0, 0, 1), angle=30, doublure="ocre"), "chest"))
    TH = PI + np.linspace(-1.35, 1.35, 61)[None]
    G = enroule(tv, D, (0, -1.2, 70), (0, -1.2, 160), TH, (106.5 + 37.5 * w - 70) / 90 + 0 * TH, 0, 34, 1.2)
    G = G + unit((G - (0, -1.2, 0)) * (1, 1, 0)) * (1.4 + couteau((TH - PI) * 3.0 * (1 + .12 * w)) * .9)[..., None]
    o.append(tag(coque(G, "lin", None, (0, 0, 124), .5, .5, .2, .14, -.4, 52, 12, False, (0, 0, 0, 0), angle=30), "chest"))


def manche_plissee(k):
    f = k.b + (k.a - k.b) * -.16
    d = unit(k.a - k.b)

    def F(u, v):
        t = -.16 + 1.16 * v
        dd, f_, l_ = repere(k.b, k.a)
        th = TAU * u
        r = np.interp(t, [-.16, .10, .45, .80, 1.0], [12.4, 11.2, 9.2, 7.7, 5.2]) + .85 * pli(th * 16) * np.interp(t, [-.16, .6, 1], [1, .8, .3])
        P = k.b + (k.a - k.b) * t[..., None] + (f_ * np.cos(th)[..., None] + l_ * np.sin(th)[..., None]) * r[..., None]
        P = P - A3(0, 0, 1) * (np.clip(-(f_[2] * np.cos(th) + l_[2] * np.sin(th)), 0, 1) ** 1.2 * np.interp(t, [-.16, .3], [5.5, 0]))[..., None]
        return P[..., 0], P[..., 1], P[..., 2]
    G = grille(F, 18, 129)[:, :-1]
    return coque(G, "lin", "bande_t", tuple((k.a + k.b) / 2), .5, 1.7, .18, .14, 0, 112, 12, True, (1, 0, 0, 0), True, doublure="ocre", fil=(.8, .4), angle=36)


def lignes_bras(seed):
    """Deux colonnes d'ecriture a l'encre bleue le long de l'avant-bras."""
    def dessin(t):
        g = np.random.default_rng(seed)
        A = np.zeros_like(t.A)
        for cx in (-3.0, 0.2, 3.4):
            for i in range(9):
                s = .92
                u, w = (t.X - cx) / s, (t.Z - (10.0 - 2.35 * i)) / s
                m = (np.abs(u) < 1.4) & (np.abs(w) < 1.4)
                q = np.zeros_like(A)
                q[m] = np.clip(.5 - signe(int(g.integers(0, 10)), u[m], w[m]) * s / t.px / 1.5, 0, 1)
                A = np.maximum(A, q)
            A = np.maximum(A, np.clip(.5 - (np.abs(t.X - cx - 1.6) - .05) / t.px, 0, 1) * (t.Z > -11) * (t.Z < 11.5))
        t.pose((.035, .420, .400), A * .92)
    return dessin


def ecritoire(o, tv, D):
    """Palette de scribe a la hanche droite : deux godets, trois calames ; tablettes d'argile a gauche derriere."""
    w = lambda P: .18 * np.clip((98 - P[:, 2]) / 40, 0, 1)
    a = A3(-17.2, -9.4, 95.0)
    n = unit(A3(-.82, -.62, .06))
    e = unit(np.cross((0, 0, 1), n))
    d = A3(-.02, -.05, -1)
    L = [poutre([a, a + d * 23.0], [3.0], [.95], "bois", tuple(n), 5, 12, 6, 20)]
    for i, m_ in ((0, "lueur_t"), (1, "email_o")):
        L += [net(q, 14) for q in cabochon(tuple(a + d * (4.0 + 4.4 * i) + n * .85), 1.5, 1.5, m_, "cuivre_n", tuple(n), .25, 14, .45)]
    L.append(poutre([a + d * 11.0 + n * .9, a + d * 20.5 + n * .9], [1.7], [.35], "cuir_o", tuple(n), 5, 8, 4, 20))
    for i in range(3):
        p = a + d * 10.0 + n * 1.5 + e * (i - 1) * 1.05
        L.append(net(tube([p + d * -2.6 * (i % 2), p + d * 11.0, p + d * 13.2], [.34, .34, .05], 6, M["papyrus" if i % 2 else "bronze_c"]), 20))
    L.append(net(tube(spline([a + e * 1.8, a + n * .5 + (0, 0, 2.6), a - e * 1.8], 9), .42, 5, M["cuir_o"]), 22))
    o += [tag(q, "skirt", w) for q in L]
    b = A3(-15.6, 9.4, 92.0)                                                       # sac de tablettes, derriere a droite
    n2 = unit(A3(-.8, .6, 0))
    r_ = math.degrees(math.atan2(-n2[0], -n2[1]))
    for q in (poutre([(0, 0, -5.4), (0, 0, 4.8)], [4.4, 4.9], [2.4, 2.9], "cuir_o", (0, 1, 0), 4, 12, 6, 20), poutre([(0, -.5, .6), (0, -.7, 5.4)], [5.1], [3.0], "botte", (0, 1, 0), 4, 12, 4, 20), net(H.blob((0, -3.6, 1.2), (.9, .6, .9), "cuivre_n", sub=2), 20)):
        o.append(tag(place(tailler(q, 2.6, .5), tuple(b), (0, 0, -r_)), "pelvis"))
    for i, (x, h) in enumerate(((-2.6, 3.4), (.2, 5.2), (2.8, 2.6))):
        q = poutre([(x, .4, 3.0), (x + .3, .4, 6.0 + h)], [1.35], [.55], ("email_c", "papyrus", "email_t")[i], (.6, 1, 0), 5, 8, 4, 18)
        o.append(tag(place(q, tuple(b), (0, 0, -r_)), "pelvis"))


def sables(o, k):
    """Le sable coule des manches, s'enroule autour des avant-bras et retombe en filets."""
    for s in (1, -1):
        A, B_ = k.b * (s, 1, 1), k.c * (s, 1, 1)
        d, f, l = repere(A, B_)
        t = np.linspace(-.10, 1.02, 13)
        tours, sg = (1.45, 1) if s > 0 else (1.15, -1)
        P = [A + (B_ - A) * q + (f * math.cos(sg * (tours * TAU * q + .4)) + l * math.sin(sg * (tours * TAU * q + .4))) * np.interp(q, [-.1, .15, .6, 1], [7.6, 7.2, 5.9, 5.2]) for q in t]
        L = volute_sable(P, [1.0, 1.5, 1.2, .9, .35], 11 + s, 2, .84, 44, 1.25)
        m = A + (B_ - A) * -.02 + A3(s * 2.0, -2.0, -11.5)                         # filets qui tombent du bord de la manche
        for i, (dx, dy, lg) in enumerate(((0, 0, 25), (s * 3.6, 2.6, 18), (-s * 2.8, -2.0, 15))):
            p = m + A3(dx, dy, .6 * i)
            L += volute_sable([p, p + (.4 * s, -.3, -lg * .35), p + (.9 * s, .2, -lg * .7), p + (.7 * s, .3, -lg)], [.85, .75, .5, .15], 21 + 3 * i + s, 2, .62, 18, 1.0)
        o += tags(L, "lowerarm_l" if s > 0 else "lowerarm_r")


def jambes_(o, k):
    """Bandes de lin sur les mollets, sandales montantes de cuir, anneaux de cheville."""
    k.membre(gaine(k.vj, k.L, k.g + (0, 0, -9), k.h, (0, .42), .5, "jupon", None, 4, .5, ((.12, .08, 46, .7),), 12, 30, seed=3, nv=8))
    for q in bandage(k.vj, k.L, k.p, k.g, .16, .94, 8, 1.7, "tablier", .7, 6, dt=1.0, m=22):
        k.membre(q, "calf_l")
    F = chausse(k, "tablier", "sombre", 15, pointe_=1.02)
    semelle(k, F, "cuir_o", 2.0)
    vj = k.vj
    for z, h in ((8.4, 1.0), (13.2, .9)):
        sangles_nettes(k, F, (z,), "cuir_o", "cuivre_n", h, "foot_l")
    k.membre(tailler(plaque(vj, F, .15, .9, np.maximum(np.abs(vj.Y + 9.5 + .2 * vj.Z) - 1.4, 1.8 - vj.Z), "cuir_o", 700, .3), 2.6, .6), "foot_l")
    k.membre(tailler(plaque(vj, F, .15, .9, np.maximum(np.abs(vj.Y + 14.6 + .2 * vj.Z) - 1.1, 1.8 - vj.Z), "cuir_o", 600, .3), 2.6, .6), "foot_l")
    a = np.linspace(0, TAU, 25)
    for z, r, m_ in ((17.2, 5.5, "cuivre_n"), (18.8, 5.6, "email_t"), (20.4, 5.7, "cuivre_n")):
        t = (z - k.p[2]) / (k.g[2] - k.p[2])
        c = k.p + (k.g - k.p) * t
        k.membre(net(tube([c + (math.cos(q) * r, math.sin(q) * r + .6, .3 * math.sin(q)) for q in a], .55, 6, M[m_]), 24), "calf_l")


if __name__ == "__main__":
    principal2(globals())
