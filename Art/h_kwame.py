"""Kwame, le Javelot de l'Orage : coureur et lanceur d'Ombare, crane rase a ligne blanche, etoffe orange et indigo, fers forges (voir CHAMPIONS_60.md, 48).

Lancer : pool.ps1 'h_kwame:croquis48' | 'h_kwame:champion48' | 'h_kwame:arme48'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from lot40 import *
from h_thessaly import eclair_

brancher(sys.modules[__name__])
_coque = bd._coque

SQUELETTE = "Manny"
TEINT = (.112, .058, .038)
BLANC, NOIR = A3(.800, .800, .820), A3(.022, .016, .016)
ORAGE = (.45, .55, 1.0)


# ------------------------------------------------------------------ Etoffes tissees
def tissage(nom, reste, res=640, seed=2):
    """Bande tissee en carres : zigzags, degres, damiers, raies. reste = 0 -> premiere couleur, 1 -> la seconde."""
    x, y, aa = toile_(res, 4.0)
    g = np.random.default_rng(seed)
    A = np.zeros_like(x)
    pl = lambda d: np.clip(.5 - d / aa, 0, 1)
    K = [[0, 1, 2, 3], [3, 4, 0, 5], [1, 2, 5, 0], [4, 0, 3, 1]]
    for i in range(4):
        for j_ in range(4):
            u, w = x - j_ - .5, y - i - .5
            m = (np.abs(u) < .5) & (np.abs(w) < .5)
            k = K[i][j_]
            B = np.zeros_like(x)
            if k == 0:                                                             # degres en losange
                q = np.round(np.abs(u) * 9) / 9 + np.round(np.abs(w) * 9) / 9
                B = pl(q - .40) - pl(q - .18) if reste == 0 else pl(q - .16) + (pl(.80 - q))
            elif k == 1:                                                           # raies hautes
                B = pl(np.abs(((u * 5 + .5) % 1) - .5) / 5 - (.055 if reste == 0 else .012)) if reste == 0 else pl(np.abs((((u * 5) + 1.0) % 1) - .5) / 5 - .012)
            elif k == 2:                                                           # zigzags
                z = w + .16 * (np.abs(((u * 3) % 1) - .5) * 4 - 1) * .8
                B = pl(np.abs(((z * 4 + .5) % 1) - .5) / 4 - .045) if reste == 0 else pl(np.abs(((z * 4 + 1.0) % 1) - .5) / 4 - .014)
            elif k == 3:                                                           # damier
                B = ((np.floor(u * 6 + 30) + np.floor(w * 6 + 30)) % 2 == reste) * 1.0 * (1 if reste == 0 else (np.maximum(np.abs(u), np.abs(w)) < .17))
            elif k == 4:                                                           # raies couchees
                B = pl(np.abs(((w * 4 + .5) % 1) - .5) / 4 - .060) if reste == 0 else pl(np.abs(((w * 4 + 1.0) % 1) - .5) / 4 - .016)
            else:                                                                  # eclair dans un carre
                P = [(-.12, .42), (.14, .06), (-.10, .04), (.12, -.42)]
                d = np.full_like(x, 9.0)
                for (a, b), (c, e) in zip(P, P[1:]):
                    t = np.clip(((u - a) * (c - a) + (w - b) * (e - b)) / ((c - a) ** 2 + (e - b) ** 2), 0, 1)
                    d = np.minimum(d, np.hypot(u - a - (c - a) * t, w - b - (e - b) * t))
                B = pl(np.abs(np.maximum(np.abs(u), np.abs(w)) - .40) - .045) if reste == 0 else pl(d - .060)
            A = np.where(m, np.maximum(A, B), A)
            if reste == 1:                                                         # filet entre les carres
                A = np.maximum(A, m * pl(.485 - np.maximum(np.abs(u), np.abs(w))) * .8)
    motif(nom, (A * (.92 + .08 * np.sin(x * 160) * np.sin(y * 160))).astype(np.float32))


def matieres_():
    matieres()
    acier_("fer_n", (.070, .076, .098), rough=.42, lo=.45, hi=2.1, edge=2.2, bump=.12, scale=.06)
    acier_("fer_b", (.185, .200, .255), rough=.30, lo=.42, hi=2.0, edge=2.0)
    acier_("tranchant", (.560, .600, .700), rough=.18, lo=.78, hi=1.30)
    braise_("arc_i", (.120, .170, 1.0))
    braise_("arc_b", (.86, .90, 1.0))
    for n, c in (("fer_n", (.19, .20, .25)), ("fer_b", (.46, .48, .55)), ("tranchant", (.78, .82, .92)), ("arc_i", (.48, .56, 1)), ("arc_b", (.93, .95, 1))):
        M[n].diffuse_color = (*c, 1)
    if "cuir_f" not in M:
        mk("cuir_f", (.150, .070, .034), .50, .0, lo=.5, hi=1.9, edge=1.8, scale=.07, ao=6, bump=.12, cavity=.9)
    for n, c in (("orange_c", (.600, .190, .030)), ("indigo_c", (.040, .048, .215)), ("tisse", (.036, .042, .190))):
        if n not in M:
            mk(n, c, .80, .0, lo=.6, hi=1.4, edge=1.0, scale=.06, ao=6, bump=.05, cavity=.9)
    if "blanc" not in M:
        mk("blanc", (.640, .630, .640), .70, .0, lo=.6, hi=1.3, edge=.9, scale=.06, ao=6, bump=.05, cavity=.9)


# ------------------------------------------------------------------ L'arme
def torsade(z0, z1, prof, tours, mat, lobes=3, n=34, creux=.42, seg=4, dy=0.0):
    """Pointe forgee puis tordue a chaud : section a lobes aigus qui tourne en montant. prof = [(t, rayon)]."""
    m = lobes * seg
    t = np.linspace(0, 1, n)
    R = np.interp(t, *zip(*prof))
    a = np.arange(m) * TAU / m
    f = 1 - creux * (np.abs(((a / TAU * lobes) % 1) - .5) * 2 < .75) * (1 - np.abs(((a / TAU * lobes) % 1) - .5) * 2 / 1.2)
    V = [(math.cos(b + q * tours * TAU) * r * g_, math.sin(b + q * tours * TAU) * r * g_ + dy * q ** 2, z0 + (z1 - z0) * q) for q, r in zip(t, R) for b, g_ in zip(a, f)]
    F = [(i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k) for i in range(n - 1) for k in range(m)] + [tuple(range(m))[::-1], tuple(range((n - 1) * m, n * m))]
    o = mesh("torsade", np.array(V), F, M[mat])
    bpy_normales(o)
    return net(o, 26)


def javelot(simple=False):
    """Javelot de fer forge : talon fourchu, hampe martelee, trois barres tressees autour d'un coeur d'orage, pointe torsadee."""
    L = []
    if simple:
        L.append(net(lathe([(1.0, -62), (1.15, -20), (1.0, 40), (1.3, 58)], 7, M["fer_n"], "hampe"), 20))
        L.append(torsade(56, 92, [(0, 1.5), (.18, 2.9), (.5, 2.0), (1, .05)], 1.1, "fer_b", 3, 18, .42, 3))
        t = np.linspace(.04, .80, 16)                                              # un filet d'orage dans une gorge
        a, r = .5 * TAU / 3 + t * 1.1 * TAU, np.interp(t, [0, .18, .5, 1], [1.5, 2.9, 2.0, .05]) * .66 + .06
        L.append(net(tube(np.stack([np.cos(a) * r, np.sin(a) * r, 56 + 36 * t], 1), np.interp(t, [0, .2, .8], [.10, .42, .05]), 4, M["arc_i"]), 0))
        L.append(net(lathe([(1.2, 52), (2.1, 53), (2.1, 55.4), (1.2, 56.5)], 8, M["fer_n"], "bague"), 20))
        L.append(net(tube([(0, 0, 38), (0, 0, 50)], [1.55, 1.55], 7, M["orange_c"]), 20))
        return L
    L.append(net(lathe([(1.5, -80), (1.25, -72), (1.15, -50), (1.45, -34), (1.15, -28), (1.35, -14), (1.35, 14), (1.15, 26), (1.5, 33), (1.35, 38), (1.8, 44)], 8, M["fer_n"], "hampe"), 16))
    poignee(L, -12, 12, 1.5, "cuir_f", "blanc", 1.6, 1.0)
    bagues(L, [(-13.6, 1.4, 2.4), (13.6, 1.4, 2.4), (-32, 1.2, 2.2), (43.5, 2.0, 2.9), (72.5, 1.8, 3.2)], "fer_b", seg=9)
    # Trois barres tressees, le coeur luit dedans
    z = np.linspace(43, 73, 40)
    for i in range(3):
        a = i * TAU / 3 + (z - 43) / 30 * TAU * 1.15
        r = 1.3 + 1.75 * np.sin((z - 43) / 30 * PI) ** .8
        L.append(net(tube(np.stack([np.cos(a) * r, np.sin(a) * r, z], 1), 1.02, 6, M["fer_b" if i == 0 else "fer_n"]), 22))
    L.append(net(tube([(0, 0, 44), (0, 0, 50), (0, 0, 58), (0, 0, 66), (0, 0, 72)], [.6, 1.5, 1.9, 1.5, .6], 8, M["arc_i"]), 0))
    # Barbillons, puis la pointe torsadee avec ses filets de lumiere
    for i in range(3):
        a = i * TAU / 3 + .5
        d, n = A3(math.cos(a), math.sin(a), 0), A3(-math.sin(a), math.cos(a), 0)
        L += tranche([d * 1.6 + (0, 0, 74), d * 5.6 + (0, 0, 76.5), d * 7.6 + (0, 0, 70.5), d * 7.2 + (0, 0, 63.5)], [(0, 1.7), (.4, 1.35), (1, 0)], [(0, 1.7), (.4, 1.35), (1, 0)], [(0, .95), (1, .12)], [(-1, .1, "tranchant"), (-.4, 1, "fer_n"), (.4, 1, "tranchant"), (1, .1, None)], 16, nrm=tuple(n), angle=18)
    prof = [(0, 2.4), (.10, 4.3), (.26, 4.7), (.60, 2.9), (1, .04)]
    L.append(torsade(72.5, 124, prof, 1.55, "fer_b", 3, 46, .50, 6))
    t = np.linspace(.03, .90, 40)
    for i in range(3):
        a = (i + .5) * TAU / 3 + t * 1.55 * TAU
        r = np.interp(t, *zip(*prof)) * .60 + .04
        L.append(net(tube(np.stack([np.cos(a) * r, np.sin(a) * r, 72.5 + 51.5 * t], 1), np.interp(t, [0, .1, .7, .9], [.12, .50, .30, .04]), 4, M["arc_b" if i == 0 else "arc_i"]), 0))
        a = i * TAU / 3 + t * 1.55 * TAU                                           # aretes affutees
        r = np.interp(t, *zip(*prof)) * 1.01
        L.append(net(tube(np.stack([np.cos(a) * r, np.sin(a) * r, 72.5 + 51.5 * t], 1), np.interp(t, [0, .1, .7, .9], [.12, .30, .20, .04]), 3, M["tranchant"]), 20))
    # Etincelles : peu, blanches
    for i, (a, z0, l, m) in enumerate(((.4, 84, 15, "arc_b"), (2.6, 92, 13, "arc_i"), (4.5, 101, 12, "arc_b"), (1.6, 60, 11, "arc_i"), (3.7, 66, 9, "arc_b"))):
        d = A3(math.cos(a), math.sin(a), 0)
        L += eclair_([d * 2.6 + (0, 0, z0), d * 8.2 + (0, 0, z0 + l * .35), d * 6.2 + (0, 0, z0 + l * .8), d * 2.0 + (0, 0, z0 + l * 1.1)], .30, m, i + 3, .20, 9, 4, 2)
    # Talon fourchu, etoffe nouee
    for s in (1, -1):
        L += tranche([(0, s * .6, -78), (0, s * 3.6, -83), (0, s * 3.3, -90), (0, s * 1.2, -97)], [(0, 1.3), (.5, 1.2), (1, 0)], [(0, 1.3), (.5, 1.0), (1, 0)], [(0, 1.0), (1, .15)], [(-1, .1, "tranchant"), (-.3, 1, "fer_n"), (.5, 1, "fer_b"), (1, .1, None)], 16, angle=18)
    L.append(net(H.blob((0, 0, -79.5), (2.1, 2.1, 1.9), "fer_b", sub=2), 20))
    for i in range(5):
        L.append(anneau_((0, 0, 36.0 + 1.05 * i), (1, 0, 0), (0, 1, 0), 1.75 + .1 * (i % 2), .52, "orange_c" if i % 2 == 0 else "indigo_c", 13, 5))
    ruban_(L, (0, 1.6, 37.0), 27, 2.3, "tisse", None, 3, (.2, .6, -.75))
    ruban_(L, (0, 1.4, 38.5), 19, 1.7, "blanc", None, 6, (-.25, .8, -.5))
    return L


arme_seule = javelot


def vues_arme(c, h):
    return [("a", 0, 2, 590, (520, 1100), (0, 0, 14)), ("b", -48, 12, 590, (520, 1100), (0, 0, 14)), ("c", 0, 2, 200, (700, 1000), (0, 0, 88))]


# ------------------------------------------------------------------ La tete
def tete(k):
    sk = A3(*TEINT)
    v, T = tete4(k, TEINT, dict(menton=(0, -.35, -.55), menton2=(.30, -.20, -.40), angle=(.55, .10, -.25), joue=(-.60, .55, -.10), pommette=(.55, -.45, .25), tempe=(-.45, .15, 0), nez=(.10, .05, -.05), base_nez=(.10, -.10, 0), aile=(.85, -.15, .05), racine=(.25, .35, -.05), bouche=(.45, -.20, -.05), levre=(0, -.70, -.05), arcade=(.05, -.40, .05), front=(0, .10, .35), haut=(-.10, 0, .20), nuque=(0, .35, 0), cote=(-.15, 0, .1), oreille=(-.15, 0, 0)), 13000, 1.0,
                 iris=(.130, .062, .025), sourcil=tuple(NOIR), poil=tuple(NOIR), levres=(.150, .060, .050), barbe=.42, fronce=.24, epais=1.35, regard=(.06, 0),
                 sourcils=[(1.00, 1.95), (2.4, 2.45), (4.2, 3.10), (5.5, 2.80), (6.3, 1.95)],
                 marques=[([(4.2, -1.9), (5.7, -2.2)], [.17, .13], tuple(BLANC), .95, True), ([(4.35, -2.75), (5.6, -3.05)], [.14, .10], tuple(BLANC), .95, True), ([(4.5, -3.55), (5.3, -3.80)], [.11, .06], tuple(BLANC), .9, True), ([(0, -8.7), (0, -9.7)], [.14, .10], tuple(BLANC), .95, False),
                          ([(1.75, -2.8), (2.8, -4.4), (3.5, -6.0)], [.02, .10, .02], tuple(sk * .42), .55, True), ([(-4.4, 4.6), (-3.7, 3.0)], [.04, .11, .03], tuple(sk * 2.0), .8, False)])
    q = T[0]
    crane_rase(q, NOIR * 1.3, .62, 7.8, 3.0, -6.2)
    P, C = getV(q) - E0, get_col(q, "peint").copy()                                 # la ligne blanche : du front a la nuque, tracee au doigt
    r = np.random.default_rng(4)
    b = .06 * np.sin(P[:, 1] * 2.3 + P[:, 2]) + .05 * np.sin(P[:, 2] * 3.1)
    x = P[:, 0]
    dos = P[:, 1] > 2
    ok = np.where(dos, P[:, 2] > -5.0, P[:, 2] > 5.2)
    w = sstep(.78, .56, np.abs(x + b)) * ok
    w = np.maximum(w, sstep(.34, .20, np.abs(np.abs(x) - 1.55 + b)) * np.where(dos, P[:, 2] > -1.5, P[:, 2] > 6.6))
    C[:, :3] = melange(C[:, :3], BLANC, w * .95)
    set_col(q, "peint", C.astype(np.float32))
    for i, (x0, l) in enumerate(((0, 3.2), (.7, 2.5), (-.7, 2.7), (.35, 3.0), (-.35, 2.8), (1.05, 2.0), (-1.05, 2.1), (1.5, 1.4), (-1.5, 1.5))):         # barbiche
        p = e0(x0, -8.2 + .35 * abs(x0), -9.5 + .15 * abs(x0))
        T.append(tag(meche4([p, p + (0, -.5, -l * .45), p + (-x0 * .35, -.2, -l)], .42, NOIR * 1.2, BRUN_ * 1.3, 7, (.7, 1.05, .7, .05), dehors=(x0 * .2, -1, 0), ep=.8), "head"))
    for s, n in ((1, 3), (-1, 1)):                                                 # anneaux de fer aux oreilles
        for i in range(n):
            q = e0(s * (7.8 + .1 * i), 1.6 + .6 * i, -3.0 + 1.5 * i)
            T.append(tag(anneau_(q - (0, 0, .7), (.4, 1, 0), (0, 0, 1), .85 - .12 * i, .22, "fer_b", 13, 4), "head"))
    log("tete")
    return v, T


BRUN_ = A3(.075, .050, .042)


# ------------------------------------------------------------------ Le champion
def champion48():
    reset()
    rig("Manny")
    tissage("tisse_a", 0)
    tissage("tisse_b", 1)
    rayures("fines", ((.5, .12),))
    mats3(tisse=S_((.036, .042, .190), lo=.6, hi=1.4), indigo_c=S_((.040, .048, .215)), orange_c=S_((.600, .190, .030)), blanc=S_((.640, .630, .640), lo=.66, hi=1.28), pantal=S_((.060, .058, .105)), piece=S_((.150, .080, .055)), cuir_f=CUIR_((.150, .070, .034)), cuir_s=CUIR_((.058, .036, .030)), botte=CUIR_((.110, .056, .032)), fil=S_((.700, .640, .560)), eclat=GLOW_((1, 1, 1)))
    matieres_()
    taches()
    for m_, t in (("tisse", 25.0),):
        brode(m_, "tisse_a", t, (.680, .215, .030), None, .0, .95)
        brode(m_, "tisse_b", t, (.720, .690, .640), None, .0, .85)
    brode("indigo_c", "fines", 1.8, (.085, .100, .340), None, .0, .8)
    brode("indigo_c", "tisse_b", 34.0, (.300, .340, .700), (1.0, 9.5), .0, .9)
    brode("pantal", "fines", 1.5, (.105, .100, .170), None, .0, .7)
    brode("pantal", "taches", 40.0, (.62, .52, .44), None, .0, .6, ton=True)
    brode("cuir_f", "taches", 26.0, (.70, .62, .56), None, .0, .5, ton=True)
    bd.PLANS.clear()
    bd.PLANS.update(tisse=7.0, indigo_c=6.5, pantal=6.0, cuir_f=6.0)
    o = []
    k = Chair(o, "homme", {"chest": .98, "clav": 1.0, "spine": .90, "pelvis": .94, "neck": .96, "upper": 1.0, "fore": .98, "mi": .98, "thigh": .97, "shin": .97})
    v, T = tete(k)
    tv, D = k.vt, k.T
    o.append(chair_(k, TRONC, lambda p: p[:, 2] > 128, TEINT, "gorge", .7))
    # Tunique sans manches, indigo, bord orange ; echarpe tissee en travers
    corsage(k, D, lambda a: 145.0 - 9.0 * np.exp(-(a / .55) ** 2) + 1.0 * np.cos(a * 2), lambda a: 92.0 + 0 * a, "indigo_c", "orange_c", .8, .55, 0, .3, None, .8, lisse=1.0, m=96, nv=16)
    for a0, m_ in ((-1.42, "fil"), (1.42, "fil"), (-.62, "orange_c"), (2.55, "fil"), (-2.55, "fil")):      # coutures de la tunique, au gros fil
        z = np.linspace(97, 119 if abs(abs(a0) - 1.42) < .1 else 137, 22)
        G = enroule(tv, D, (0, -1.2, 70), (0, -1.2, 170), (a0 + .05 * np.sin(z * .4))[None], ((z - 70) / 100)[None], 1.75, 34, .3)[0]
        o.append(tirets(G, lambda p: p - A3(0, -1.2, p[2]), m_, 1.9, 1.05, .27, .24, "auto"))
    for a0, z0, z1, w_ in ((-1.05, 101, 112, .26), (2.05, 104, 118, .30)):          # deux pieces rapportees
        A = a0 + np.linspace(-w_, w_, 9)
        G = enroule(tv, D, (0, -1.2, 70), (0, -1.2, 170), np.tile(A, (6, 1)), np.tile(((np.linspace(z1, z0, 6) - 70) / 100)[:, None], (1, 9)) + .008 * np.sin(A * 9), 1.75, 34, .3)
        o.append(tag(coque(G, "piece", None, (0, -1, (z0 + z1) / 2), .4, .5, .2, .14, -.3, 9, 6, False, (1, 1, 1, 1), angle=24), "belly"))
        for q_ in (G[0] * 1.0, G[-1] * 1.0):
            o.append(tirets(q_ + unit((q_ - (0, -1.2, 0)) * (1, 1, 0)) * .55, lambda p: p - A3(0, -1.2, p[2]), "fil", 1.5, .9, .25, .22, "belly"))
    echarpe_tissee(o, tv, D)
    q, pt = baudrier(tv, D, (0, -1.0, 126.0), (.66, 0, .75), 2.0, 3.3, "cuir_f", "fer_b")
    o.append(tag(q, "chest"))
    p, n, d = pt(PI / 2 - .25, 1.0)
    o += tags([anneau_(p + n * .8, d, np.cross(n, d), 3.0, .62, "fer_b", 19, 6)] + [net(q, 0) for q in cabochon(tuple(p + n * .4), 1.7, 1.7, "arc_i", "fer_n", tuple(n), .8, 12, .5)], "chest")
    for a in (PI / 2 + .55, PI / 2 + .85, PI / 2 - .75):
        p, n, d = pt(a, 1.0)
        o += bouton(p, n, .8, "fer_b", "chest", "fer_n")
    collier_(o)
    epaules_(o, k)
    bras_(o, k)
    taille_(o, tv, D)
    carquois(o)
    jambes_(o, k)
    allege(o, ("botte", "cuir_f", "cuir_s", "sombre"), .58)
    allege(o, ("chair", "chair_brasd", "chair_brasg"), .75)
    o += pour_arme(javelot())
    log("corps")
    return o, T


def echarpe_tissee(o, tv, D):
    """Grande etoffe tissee : de l'epaule gauche a la hanche droite, un pan qui flotte dans le dos."""
    c, u = A3(0, -1.0, 122.0), unit(A3(-.52, 0, .85))
    q, pt = baudrier(tv, D, tuple(c), (-.50, 0, .86), 6.2, 1.9, "tisse", "orange_c", 84, .55, .6, 2.4)
    o.append(tag(q, "chest"))
    P = [(-9.5, 9.6, 150.4), (-12.0, 14.2, 144.0), (-12.5, 14.8, 130.0), (-12.0, 14.6, 114.0), (-12.5, 19.0, 98.0), (-14.0, 25.0, 80.0), (-15.0, 28.0, 64.0)]
    w = lambda P: (np.where(P[:, 2] > 98, H.ID["chest"], H.ID["skirt"]), .55 * np.clip((98 - P[:, 2]) / 40, 0, 1) ** 1.2)
    ch = dechire(9, 4, (0, 1.6), 1)
    q, B_ = drape(P, [4.0, 6.0, 6.6, 6.4, 7.0, 7.6, 7.8], (0, -8, 110), "tisse", "orange_c", "indigo_c", 4, .9, 1, .5, .6, 26, 19, "chest", (0, 1, 1, 1), 28, 0.0, .05, lambda u: ch(u) * .4)
    o.append(etiquette(q, w))
    for i in range(9):                                                             # franges
        a = B_[int(round((i + .5) / 9 * (len(B_) - 1)))]
        o.append(etiquette(net(tube([a, a + (0, .4, -3.2), a + (.2, .3, -6.4)], [.30, .36, .12], 5, M["orange_c" if i % 2 else "blanc"]), 22), w))


def collier_(o):
    """Rangs de perles de fer et de verre blanc ; au milieu une fulgurite."""
    for z, r, y, e, m1, m2 in ((150.6, 9.2, 9.4, .75, "fer_b", "arc_i"), (147.8, 11.4, 11.6, .85, "orange_c", "blanc"), (144.4, 13.6, 13.4, .95, "fer_n", "fer_b")):
        n = int(r * 3.3)
        for i in range(n):
            a = i * TAU / n
            av = .5 + .5 * math.cos(a)
            p = A3(math.sin(a) * r, 1.4 - math.cos(a) * y, z + 1.6 * (1 - av) * (1 if z < 150 else .5) - 1.8 * av + (2.0 * abs(math.sin(a)) ** 2 if z < 150 else 0))
            o.append(tag(net(H.blob(tuple(p), (e, e, e * .9), m1 if i % 3 else m2, sub=1), 24), "neck" if z > 150 else "chest"))
    p = A3(0, -13.2, 140.6)
    o += tags(eclair_([p, p + (.8, -.6, -2.6), p + (-.7, -.5, -5.2), p + (.3, -.3, -8.6)], .85, "blanc", 5, .10, 8, 6, 2, .2), "chest")
    o += tags([net(tube([p + (0, 0, 1.4), p + (0, -.1, -.6)], [1.25, 1.25], 8, M["fer_b"]), 22)], "chest")


def epaules_(o, k):
    """Epaule gauche : trois plaques de fer martele sur un cuir, bord torsade. La droite reste nue pour lancer."""
    q = k.vb
    R_ = np.maximum(np.hypot((q.X - k.a[0] - 1.5) / 8.8, (q.Y - k.a[1]) / 8.0) * 8 - 8, k.a[2] - 5.0 - q.Z)
    k.membre(tailler(plaque(q, k.A, .9, 2.1, R_, "cuir_f", 1300, .4), 4.0, .7), "pad_l", "l")
    epauliere_(k, "l", 3, 6.4, "fer_n", "fer_b", None, .90, 7.4, -7.0, 1.4, 1.02, .9, .9, (.6, .4))
    c = k.a + A3(4.2, -2.2, 9.6)
    n = unit(A3(.50, -.45, .75))
    for x in [net(q_, 20) for q_ in cabochon(tuple(c), 2.5, 2.5, "arc_i", "fer_b", tuple(n), 1.3, 14, .8)]:
        k.membre(x, "pad_l", "l")
    e = unit(np.cross(n, (0, 0, 1)))
    w = np.cross(e, n)
    for i in range(8):                                                             # rayons forges
        a = i * TAU / 8
        d = e * math.cos(a) + w * math.sin(a)
        k.membre(net(pointe([c + d * 2.8 - n * .3, c + d * 4.0 - n * .4, c + d * (6.4 if i % 2 else 5.0) - n * 1.4], .72, .05, "fer_b", 6, 4, None, [1, .8, .05]), 14), "pad_l", "l")
    # Droite : cordon tisse autour du biceps, noeud blanc
    for t, m_, r in ((.50, "orange_c", .62), (.545, "indigo_c", .62), (.59, "orange_c", .62)):
        G = enroule(k.vb, k.A, k.b, k.a, np.linspace(-PI, PI, 26, endpoint=False)[None], np.full((1, 26), t), .35, 18, 1.0, True)[0]
        k.membre(net(tube(np.concatenate([G, G[:1]]), r, 6, M[m_]), 26), "upperarm_l", "r")
    p = sur_bras(k, .545, PI / 2 + .3, 7.6, 0)[0] * (-1, 1, 1)
    for q_ in noue(p, (-1, .3, 0), (0, 0, 1), "blanc", .95, (13, 9), "upperarm_r", 1.5):
        o.append(tag(q_, "upperarm_r"))


def raies_bras(seed, bas=False):
    """Peinture blanche : anneaux, points et chevrons au doigt."""
    def dessin(t):
        g = np.random.default_rng(seed)
        A = np.zeros_like(t.A)
        b = .10 * np.sin(t.X * 1.9 + seed) + .06 * np.sin(t.X * 5.1)
        for z, w in (((9.4, .42), (7.9, .26), (-8.8, .42), (-10.2, .22)) if not bas else ((9.0, .40), (-2.6, .24))):
            A = np.maximum(A, np.clip(.5 - (np.abs(t.Z - z + b) - w) / t.px / 2, 0, 1))
        for i in range(9):                                                         # chevrons
            x = -8 + 2 * i
            u = t.X - x
            if not bas:
                for z in (4.2, 2.4):
                    A = np.maximum(A, np.clip(.5 - (np.abs(t.Z - z - .8 * np.abs(u) + b) - .17) / t.px / 2, 0, 1) * (np.abs(u) < .85))
            A = np.maximum(A, np.clip(.5 - (np.hypot(u, t.Z - (-3.4 if not bas else 5.6)) - .36) / t.px / 2, 0, 1))
            A = np.maximum(A, np.clip(.5 - (np.hypot(u + 1, t.Z - (-5.2 if not bas else 3.0)) - .28) / t.px / 2, 0, 1))
        t.pose(tuple(BLANC), A * (.80 + .16 * np.sin(t.X * 23 + t.Z * 17)))
    return dessin


def bras_(o, k):
    """Bras nus et peints ; empilement de bracelets de fer, bandes de cuir a la main qui lance."""
    q = chairm_(k, BRAS + AVANT, lambda p: p[:, 0] < 0, TEINT, "auto", .9, nom="brasd")
    o.append(tatoue(q, k.b * (-1, 1, 1), k.a * (-1, 1, 1), "brasd", raies_bras(2), tour=.4))
    q = chairm_(k, BRAS + AVANT, lambda p: p[:, 0] > 0, TEINT, "auto", .9, nom="brasg")
    o.append(tatoue(q, k.b, k.a, "brasg", raies_bras(3, True), tour=.4))
    for i, (t, h, m_) in enumerate(((.10, .030, "fer_n"), (.17, .020, "fer_b"), (.225, .026, "fer_n"), (.285, .018, "fer_b"), (.335, .024, "fer_n"), (.39, .018, "fer_b"), (.44, .026, "fer_n"))):
        menotte(k, "l", m_, "fer_b" if m_ == "fer_n" else "fer_n", t, h, .55 + .25 * (i % 2), .85, .3)
    for q in bandage(k.vb, k.A, k.c, k.b, .04, .50, 7, 1.5, "cuir_s", .55, 4, dt=1.0, m=20, r=14):
        k.membre(q, "lowerarm_l", "r")
    for t, m_ in ((.56, "fer_b"), (.61, "fer_n")):
        menotte(k, "r", m_, "fer_n", t, .022, .45, .85, .3)
    menotte(k, "r", "fer_n", "fer_b", .05, .030, 1.0, .8, .3)
    for s in (1, -1):
        o.append(main_(k, s, "chair", TEINT, ratio=.6))
    for i, (z, g_) in enumerate(((2.85, 1.0), (.85, 1.05))):                          # anneaux de fer aux doigts qui tiennent
        o.append(to_hand(anneau_((-3.3, .6, z), (1, 0, 0), (0, 1, 0), .95, .30, "fer_b", 11, 4), -1))


def taille_(o, tv, D):
    """Ceinture de cuir ferree, corde du serment, tablier de cuir et d'etoffe devant, long pan tisse derriere."""
    ond = lambda P: .32 * np.clip((97 - P[:, 2]) / 55, 0, 1) ** 1.3
    # Jupe courte ouverte : etoffe indigo sur les cotes, plis lourds
    for a0, a1, l, e_ in ((.62, 2.10, 30, 0), (-2.10, -.62, 24, 0)):
        def cote(u, w, a0=a0, a1=a1, l=l):
            a = a0 + (a1 - a0) * u
            r = np.interp(w, [0, .25, 1], [16.4, 21.6, 26.0]) + 1.0 * pli(u * 5 + .4 * np.sin(w * 3)) * (.35 + .65 * w)
            return np.sin(a) * r, -1.0 - np.cos(a) * r * .86, 97.0 - (l + 5 * np.sin(u * PI) - 3 * u) * w
        o.append(pan(cote, "indigo_c", "orange_c", 16, 41, .6, 1.0, (0, -1, 80), "skirt", ond, (0, 1, 1, 1), "cuir_s", None, 32, 12))
    dc = dechire(7, 3, (0, 1.2), 1)

    def derr(u, w):
        x = u * 2 - 1
        a = PI + x * (.62 - .04 * w)
        r = np.interp(w, [0, .2, 1], [12.6, 16.6, 23.5]) + .8 * pli(u * 4 + .3) * w
        return np.sin(a) * r, -1.0 - np.cos(a) * r * .95, 97.5 - (62 - dc(u) * .6 - 6 * np.abs(x)) * w
    o.append(pan(derr, "tisse", "orange_c", 22, 33, .6, 1.2, (0, -4, 70), "skirt", ond, (0, 1, 1, 1), "indigo_c", (.9, .4), 26, 18))

    def cuir(u, w):
        x = u * 2 - 1
        a = x * (.52 - .10 * w)
        r = np.interp(w, [0, .25, 1], [16.0, 19.4, 22.8])
        return np.sin(a) * r, -1.0 - np.cos(a) * r * .88, 97.5 - (47 + 4.5 * (1 - np.abs(x)) - 1.5 * x) * w
    o.append(pan(cuir, "cuir_f", "cuir_s", 22, 15, .8, 1.0, (0, 20, 75), "skirt", ond, (0, 1, 1, 1), None, None, 14, 18))

    def bande(u, w):
        x = u * 2 - 1
        a = .05 + x * .235
        r = np.interp(w, [0, .25, 1], [17.2, 20.7, 24.2])
        return np.sin(a) * r, -1.0 - np.cos(a) * r * .88, 98.0 - (57 + 4 * (1 - np.abs(x))) * w
    o.append(pan(bande, "tisse", "orange_c", 24, 9, .5, .8, (0, 20, 75), "skirt", ond, (0, 1, 1, 1), "indigo_c", (.7, .3), 8, 20))
    for s in (1, -1):                                                              # coutures et rivets du cuir
        P = np.array([[float(q) for q in cuir(np.array(.5 + s * .41), np.array(w))] for w in np.linspace(.06, .94, 14)]) + (0, -.85, 0)
        o.append(tirets(P, lambda p: A3(p[0] * .5, -1, 0), "fil", 1.9, 1.05, .26, .22, "skirt", ond))
        for w in (.30, .55, .80):
            p = A3(*[float(q) for q in cuir(np.array(.5 + s * .34), np.array(w))]) + (0, -.9, 0)
            o.append(tag(net(H.blob(tuple(p), (.85, .55, .85), "fer_b", sub=2), 22), "skirt", ond))
    p = A3(*[float(q) for q in bande(np.array(.5), np.array(1.0))])
    for i in range(5):                                                             # sonnailles de fer
        a = p + ((i - 2) * 1.9, .2, .9 * abs(i - 2) * .6)
        o.append(tag(net(pointe([a, a - (0, .2, 2.4), a - (0, .3, 6.2 - .5 * abs(i - 2))], .75, .08, "fer_b", 6, 4, None, [.6, 1, .1]), 16), "skirt", ond))
    o.append(bague(tv, D, 99.0, 3.4, 1.0, .2, "cuir_s", "fer_b", 2.7, .9, t="pelvis", bord=.45))
    c = tv.onto(D, [(0, 0, 98.6)], (0, -1, 0), 4.4)[0]
    o += tags([tournage(c, [(4.4, -.6), (4.6, .2), (3.7, .8), (3.3, .5), (2.0, .7)], "fer_n", 18, (0, -1, 0), 18), anneau_(c + (0, -.7, 0), (1, 0, 0), (0, 0, 1), 4.1, .5, "fer_b", 21, 5)], "pelvis")
    P = [c + (.9, -1.4, 3.0), c + (-1.0, -1.5, .3), c + (1.0, -1.5, -.2), c + (-.8, -1.4, -3.1)]
    o += tags([net(tube(P, [.35, .75, .75, .12], 5, M["arc_b"]), 0)], "pelvis")
    # La corde blanche du serment : deux tours, neuf noeuds, un bout qui pend a gauche
    for dz, ph in ((103.2, .4), (104.6, 1.2)):
        A = np.linspace(-PI, PI, 72, endpoint=False)
        G = enroule(tv, D, (0, -1.2, 70), (0, -1.2, 170), A[None], np.full((1, 72), 0.0) + (dz + .8 * np.cos(A + ph) - 70) / 100, 2.5, 34, 1.2, True)[0]
        S = np.concatenate([G, G[:1]])
        n_ = unit((S - (0, -1.2, 0)) * (1, 1, 0))
        t = np.linspace(0, TAU * 16, len(S))
        for b in (0, PI):
            o.append(tag(net(tube(S + n_ * (np.cos(t + b) * .36)[:, None] + A3(0, 0, 1) * (np.sin(t + b) * .36)[:, None], .44, 5, M["blanc"]), 26), "belly"))
    a = tv.onto(D, [(12.0, 0, 103.6)], unit((1, -.9, 0)), 3.4)[0]
    e = unit(A3(.8, -.7, 0))
    for l, dx in ((30, 0), (21, 2.2)):
        P = [a + (dx, -.5 * dx, 0), a + e * 1.6 + (dx, 0, -4), a + e * 2.6 + (dx * 1.2, 0, -l * .55), a + e * 3.0 + (dx * 1.2, 0, -l)]
        o.append(tag(net(tube(spline(P, 14), .58, 6, M["blanc"]), 26), "skirt", ond))
        S = spline(P, 14)
        for i in (4, 7, 10, 13):
            o.append(tag(net(H.blob(tuple(S[i]), (1.05, 1.05, .95), "blanc" if i < 13 else "fer_b", sub=2), 22), "skirt", ond))
    # Pochette de craie blanche, a droite derriere
    for q in poche_craie():
        o.append(tag(q, "pelvis"))


def poche_craie():
    b, L = A3(-17.4, 6.2, 93.0), []
    n2 = unit(A3(-.86, .5, 0))
    r_ = math.degrees(math.atan2(-n2[0], -n2[1]))
    for q in (poutre([(0, 0, -5.2), (0, 0, 0), (0, 0, 4.6)], [3.4, 4.1, 3.2], [2.2, 3.0, 2.3], "cuir_f", (0, 1, 0), 2.6, 12, 7, 22), net(tube([(0, 0, 4.2), (0, 0, 5.6)], [3.0, 3.6], 11, M["cuir_s"]), 24), net(H.blob((0, 0, 5.4), (2.7, 2.2, 1.0), "blanc", sub=2), 24), net(tube([(3.0, -1.0, 4.0), (-3.0, -1.4, 4.0)], .4, 5, M["orange_c"]), 22)):
        L.append(place(q, tuple(b), (0, 0, -r_)))
    return L


def carquois(o):
    """Carquois de cuir ferre en travers du dos ; six javelots en eventail derriere l'epaule droite."""
    A, B_ = A3(11.0, 17.6, 86.0), A3(-10.5, 18.6, 139.0)
    d = unit(B_ - A)
    w = A3(0, 1, 0)
    w = unit(w - d * (w @ d))
    u = np.cross(w, d)
    L = [net(tube([A - d * 1.0, A, A + d * 24, B_ - d * 2, B_], [3.6, 5.0, 5.9, 6.6, 7.0], 12, M["cuir_f"]), 20)]
    LG = np.linalg.norm(B_ - A)
    for t, r in ((.02, 5.6), (.34, 6.3), (.68, 6.9), (.99, 7.6)):
        c = A + d * LG * t
        L.append(bague_(c, [(r - .8, -1.3), (r, -1.1), (r + .3, 0), (r, 1.1), (r - .8, 1.3), (r - .8, -1.3)], "fer_n" if t not in (.99,) else "fer_b", 16, tuple(d), 20))
    L.append(net(pointe([A - d * .5, A - d * 3.0, A - d * 7.0], 3.6, .3, "fer_b", 7, 8, None, [1, .7, .1]), 16))
    a = np.linspace(-.9, 2.5, 30)                                                  # bande tissee cousue sur le cuir
    G = np.array([[A + d * LG * t + (w * math.cos(x) + u * math.sin(x)) * (6.0 + 1.0 * t + .5) for x in a[::3]] for t in np.linspace(.62, .40, 6)])
    L.append(coque(G, "tisse", "orange_c", tuple(A + d * LG * .5), .3, .5, .15, .12, -.2, 10, 6, False, (1, 1, 1, 1), angle=26))
    for s in (1, -1):
        P = np.array([A + d * LG * t + (w * math.cos(s * 1.35) + u * math.sin(s * 1.35)) * (5.2 + 1.5 * t) for t in np.linspace(.08, .95, 12)])
        L.append(tirets(P, lambda p: p - (A + d * ((p - A) @ d)), "fil", 2.4, 1.2, .28, .25, "chest"))
    L.append(net(tube([B_ - d * 1.0, B_ - d * .6], [6.4, 6.4], 12, M["cuir_s"]), 20))
    g = np.random.default_rng(2)
    for i, (x, y) in enumerate(((-3.6, -1.6), (-1.6, 2.4), (1.0, -2.6), (3.4, 1.4), (.6, 4.0), (-4.2, 1.8))):
        dd = unit(d + u * (x * .040) + w * (y * .022))
        c = B_ + u * x + w * y - dd * 40
        h = 0 + (i * 7 % 5) * 3.6
        f = unit(np.cross(dd, (0, 1, 0)))
        f2 = np.cross(dd, f)
        for q in javelot(True):
            V = getV(q)
            keep = V * (1, 1, 1)
            keep[:, 2] = np.maximum(keep[:, 2], 36)                                # le bas est cache dans le cuir
            setV(q, c + f * keep[:, :1] + f2 * keep[:, 1:2] + dd * (keep[:, 2:3] - 2 + h))
            L.append(q)
    c = B_ + u * 5.0 - d * 5                                                       # tissu blanc noue a l'ouverture
    o += [tag(q, "chest") for q in L]
    o += [tag(q, "chest") for q in noue(B_ + w * 7.6 - d * 2.5, tuple(w), tuple(d), "blanc", 1.2, (17, 12), "chest", 1.8)]


def jambes_(o, k):
    """Pantalon indigo retreci, pieces cousues, mollets serres de cordes orange, chaussures de course ferrees."""
    jambe_(k, "pantal", ((-.02, .12, .45, .80, 1.0), (1.4, 2.6, 2.6, 2.0, 1.4)), plis=5, creux=1.0, fronce=((.08, .09, 46, 1.0), (.55, .10, 30, .5), (.86, .08, 38, .7)))
    tibia_(k, "pantal", (.34, 1.03), ((.34, .55, .85, 1.03), (1.0, 2.0, 2.6, 1.8)), fronce=((.94, .10, 46, 1.0), (.42, .08, 50, .7)), creux=.9, plis=5)
    for c_, z0, z1, a0, a1, m_ in (("l", 54, 68, -.95, .80, "piece"), ("r", 66, 82, .10, 1.55, "tisse"), ("r", 53, 63, -.80, .85, "cuir_f"), ("l", 68, 84, 1.9, 3.1, "tisse"), ("r", 56, 74, 2.3, 3.6, "piece")):
        piece_jambe(k, k.L, z0, z1, a0, a1, m_, None, 3.0, c_, "auto", 10, 7, .4, .3, "g", "h")
        for z in (z0 + .8, z1 - .8):
            a = np.linspace(a0 + .06, a1 - .06, 12)
            P = enroule(k.vj, k.L, k.g, k.h, a[None], np.full((1, 12), (z - k.g[2]) / (k.h[2] - k.g[2])), 3.55, 20, .4)[0]
            k.membre(tirets(P, lambda p: p - A3(k.g[0] * .94, k.g[1], p[2]), "fil", 1.6, .9, .25, .22), "auto", c_)
    couture_jambe(k, k.L, PI / 2, "fil", 2.7, 54, 88, "auto", pas=1.8, l=1.0, w=.22, h=.2)
    F = chausse(k, "botte", "sombre", 17, pointe_=1.02)
    semelle(k, F, "cuir_s", 2.4)
    bout(k, F, "fer_n", 14.8, 700)
    vj = k.vj
    k.membre(tailler(plaque(vj, F, .1, 1.0, np.maximum(np.maximum(1.0 - vj.Y, vj.Z - 12 - .3 * vj.Y), 1.8 - vj.Z), "cuir_f", 700, .3), 2.8, .7), "foot_l")
    sangles_nettes(k, F, (7.5, 12.5), "cuir_f", "fer_b", 1.1, "foot_l")
    k.membre(tailler(plaque(vj, F, .15, .9, np.maximum(np.abs(vj.Y + 9.0 + .3 * vj.Z) - 1.5, 2.0 - vj.Z), "cuir_f", 700, .3), 2.6, .6), "foot_l")
    A, B_ = k.p, k.g                                                               # cordes croisees sur les mollets
    for s in (1, -1):
        t = np.linspace(.20, .66, 34)
        TH = s * (t - .20) / .46 * TAU * 1.5 + .2
        G = enroule(vj, k.L, A, B_, TH[None], t[None], 2.1, 20, .4)[0]
        k.membre(net(tube(G, .52, 5, M["orange_c"]), 26), "calf_l")
    for t, m_, r in ((.17, "fer_b", .62), (.205, "fer_n", .70), (.68, "orange_c", .62), (.715, "blanc", .55)):
        G = enroule(vj, k.L, A, B_, np.linspace(-PI, PI, 30, endpoint=False)[None], np.full((1, 30), t), 1.8 if t < .3 else 2.6, 20, 1.2, True)[0]
        k.membre(net(tube(np.concatenate([G, G[:1]]), r, 6, M[m_]), 26), "calf_l")


from h_hagen import epauliere_

if __name__ == "__main__":
    principal2(globals())
