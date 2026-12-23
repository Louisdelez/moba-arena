"""Lazare, le Mort Mal Enterre : revenant elegant de Noctaine, frac bordeaux recousu dans le dos, pistolet-harmonium a trois canons (voir CHAMPIONS_60.md, 49).

Lancer : pool.ps1 'h_lazare:croquis49' | 'h_lazare:champion49' | 'h_lazare:arme49'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from lot40 import *

brancher(sys.modules[__name__])
_coque = bd._coque

SQUELETTE = "Manny"
TEINT = (.405, .385, .390)
CENDRE, CLAIR = A3(.090, .082, .096), A3(.560, .540, .570)
SANG = (.95, .06, .14)


def damas(nom="damas", res=512):
    """Motif de gilet : ronces et goutte, en quinconce."""
    x, y, aa = toile_(res, 2.0)
    A = np.zeros_like(x)
    pl = lambda d: np.clip(.5 - d / aa, 0, 1)
    for cx, cy, s in ((.5, .5, 1), (1.5, 1.5, -1)):
        u, w = (x - cx) * s, y - cy
        r, a = np.hypot(u, w), np.arctan2(u, w)
        g = np.hypot(u, w + .06) - .13 + .10 * np.clip(w, 0, .3) * 2 * (np.abs(u) < .2)
        A = np.maximum(A, pl(np.abs(np.hypot(u * (1 + 1.6 * np.clip(w + .05, 0, 1)), w) - .20) - .022))
        for q in (1, -1):
            R = np.abs(np.hypot(u - q * .30, w + .05) - .24) - .018
            A = np.maximum(A, pl(R) * (u * q > .12))
            for e, f in ((.50, .14), (.55, -.14), (.36, .24), (.36, -.32)):
                A = np.maximum(A, pl(np.abs(u - q * e) * 1.0 + np.abs(w - f) * .45 - .055))
        A = np.maximum(A, pl(np.maximum(np.abs(u) - .014, np.abs(w + .42) - .16)))
    motif(nom, A.astype(np.float32))


def matieres_():
    matieres()
    acier_("fer_s", (.060, .052, .062), rough=.40, lo=.45, hi=2.1, edge=2.2, bump=.10, scale=.06)
    acier_("argent_v", (.400, .390, .410), rough=.30, lo=.42, hi=1.75, edge=1.9, bump=.08, scale=.05)
    acier_("laiton_v", (.420, .270, .120), rough=.32, lo=.42, hi=1.75, edge=1.9, bump=.08, scale=.05)
    mk("os", (.560, .490, .370), .52, .0, lo=.42, hi=1.55, edge=1.5, scale=.10, ao=8, bump=.16, cavity=.9)
    mk("os_n", (.080, .064, .060), .40, .0, lo=.5, hi=1.7, edge=1.6, scale=.08, ao=6, bump=.06, cavity=.9)
    mk("terre", (.095, .062, .040), .96, .0, lo=.45, hi=1.7, edge=.9, scale=.22, ao=8, bump=.45, cavity=1.0)
    mk("racine", (.230, .165, .105), .82, .0, lo=.45, hi=1.7, edge=1.3, scale=.10, ao=8, bump=.30, cavity=1.0)
    braise_("sang", (.78, .008, .028))
    braise_("sang_c", (1.0, .13, .10))
    braise_("lune", (.90, .84, .92))
    for n, c in (("fer_s", (.17, .15, .18)), ("argent_v", (.56, .55, .58)), ("laiton_v", (.62, .43, .22)), ("os", (.74, .66, .52)), ("os_n", (.14, .12, .12)), ("terre", (.22, .15, .10)), ("racine", (.36, .27, .18)), ("sang", (.95, .10, .16)), ("sang_c", (1, .42, .38)), ("lune", (.95, .90, .96))):
        M[n].diffuse_color = (*c, 1)
    if "velours" not in M:
        mk("velours", (.190, .022, .040), .80, .0, lo=.45, hi=1.9, edge=1.6, scale=.07, ao=7, bump=.05, cavity=.9)
    if "cuir_n" not in M:
        mk("cuir_n", (.050, .034, .038), .44, .0, lo=.5, hi=1.9, edge=1.7, scale=.07, ao=6, bump=.1, cavity=.9)


# ------------------------------------------------------------------ L'arme
def harmonium():
    """Pistolet-harmonium : barillet de trois canons (os, sang, lune), tuyaux d'orgue, clavier au flanc, soufflet derriere."""
    L = []
    z0, R = 13.6, 4.5
    an = [PI / 2, PI / 2 + TAU / 3, PI / 2 - TAU / 3]                               # sang en haut, os a gauche (-X), lune a droite
    P = lambda i, y, r=R: A3(math.cos(an[i]) * r, y, z0 + math.sin(an[i]) * r)
    ax = (0, -1, 0)
    # Axe et plateaux du barillet
    L.append(net(tube([(0, -6, z0), (0, -41, z0)], [1.35, 1.1], 8, M["fer_s"]), 16))
    L.append(net(pointe([(0, -40, z0), (0, -43, z0), (0, -49, z0)], 1.7, .05, "argent_v", 8, 6, None, [1, .8, .03]), 14))
    for y, r_, e in ((-9.5, 8.2, 1.5), (-32.0, 6.6, 1.0)):
        th = np.linspace(0, TAU, 48, endpoint=False)
        ra = r_ * (1 + .10 * np.cos((th - PI / 2) * 3))
        G = [np.stack([np.cos(th) * ra * k_, np.full(48, y + dy), z0 + np.sin(th) * ra * k_], 1) for dy, k_ in ((e, .30), (e, .92), (e * .55, 1), (-e * .55, 1), (-e, .92), (-e, .30))]
        V = np.concatenate(G)
        F = [(i * 48 + j_, i * 48 + (j_ + 1) % 48, (i + 1) * 48 + (j_ + 1) % 48, (i + 1) * 48 + j_) for i in range(5) for j_ in range(48)]
        o = mesh("plateau", V, F, M["fer_s"])
        bpy_normales(o)
        L.append(net(o, 22))
        X = np.stack([np.cos(th) * ra * 1.01, np.full(48, y), z0 + np.sin(th) * ra * 1.01], 1)
        L.append(net(tube(np.concatenate([X, X[:1]]), .38, 5, M["laiton_v"]), 24))
        for i in range(3):
            q = an[i] + PI / 3
            L.append(net(H.blob((math.cos(q) * r_ * .62, y - e, z0 + math.sin(q) * r_ * .62), (.85, .6, .85), "laiton_v", sub=2), 22))
    # Canon de sang : tube de verre, griffes de fer, gouttes
    p = lambda y: P(0, y)
    L.append(net(tube([p(-9), p(-14), p(-36), p(-41)], [1.9, 2.15, 2.0, 1.75], 12, M["sang"]), 24))
    t = np.linspace(0, 1, 34)
    for s in (0, PI):
        X = np.array([p(-10 - 30 * q) + A3(math.cos(q * TAU * 1.5 + s), 0, math.sin(q * TAU * 1.5 + s)) * 2.45 for q in t])
        L.append(net(tube(X, .42, 5, M["fer_s"]), 24))
    L.append(bague_(p(-39.5), [(1.5, -.4), (2.7, -.2), (3.3, 1.6), (2.8, 3.4), (1.6, 3.8), (1.5, -.4)], "fer_s", 14, ax, 20))
    L.append(net(H.blob(tuple(p(-42.6)), (1.4, .8, 1.4), "sang_c", sub=2), 0))
    for i in range(4):                                                             # gouttes figees au bord
        q = -PI / 2 + (i - 1.5) * .55
        e = A3(math.cos(q), 0, math.sin(q))
        a = p(-42.4) + e * 2.6
        L.append(net(pointe([a, a - (0, 0, 1.6 + i % 2), a - (0, 0, 2.8 + 1.4 * (i % 2))], .30, .52, "sang", 7, 6, None, [.5, .6, 1.2]), 24))
    # Canon d'os : femur creux, tetes articulaires, fentes
    p = lambda y: P(1, y)
    L.append(tailler(net(tube([p(-9), p(-11), p(-15), p(-24), p(-33), p(-38), p(-41.5), p(-43.5)], [2.5, 2.7, 2.0, 1.65, 1.8, 2.3, 2.9, 2.2], 11, M["os"]), 24), 2.0, .4, 18))
    e1, e2 = A3(math.cos(an[1]), 0, math.sin(an[1])), A3(-math.sin(an[1]), 0, math.cos(an[1]))
    for s in (1, -1):
        L.append(tailler(H.blob(tuple(p(-41.0) + e2 * s * 1.9 + e1 * .4), (1.9, 2.5, 1.9), "os", sub=3), 1.4, .5, 18))
        L.append(net(tube([p(-16) + e1 * 1.9 + e2 * s * .3, p(-20) + e1 * 1.75 - e2 * s * .3, p(-27) + e1 * 1.75 + e2 * s * .5, p(-30) + e1 * 1.8], [.05, .20, .16, .03], 4, M["os_n"]), 0))
    L.append(net(H.blob(tuple(p(-43.2)), (1.5, .8, 1.5), "os_n", sub=2), 20))
    for y in (-18.0, -29.0):
        L.append(bague_(p(y), [(1.5, -.8), (2.25, -.6), (2.4, 0), (2.25, .6), (1.5, .8), (1.5, -.8)], "laiton_v", 12, ax, 20))
    # Canon de lune : argent, phases percees, croissant a la bouche
    p = lambda y: P(2, y)
    L.append(net(tube([p(-9), p(-12), p(-38), p(-41)], [2.4, 2.0, 1.75, 2.0], 10, M["argent_v"]), 16))
    e1 = A3(math.cos(an[2]), 0, math.sin(an[2]))
    for i, w in enumerate((.45, .75, 1.05, .75, .45)):
        L += [net(q, 0) for q in cabochon(tuple(p(-15.5 - 4.6 * i) + e1 * 1.75), .35 + w * .75, 1.1, "lune", None, tuple(e1), .4, 10)]
    q = croissant3((0, 0, 0), 4.6, 1.9, "argent_v", None, 2.45, 1.0, "xz")
    L.append(place(q, tuple(p(-41.0)), (0, 120, 0)))
    L.append(net(H.blob(tuple(p(-41.8)), (1.5, .8, 1.5), "lune", sub=2), 0))
    # Coffre de l'harmonium : bois noir, filets de laiton
    L.append(poutre([(0, 5.5, 13.0), (0, 2.0, 13.2), (0, -7.6, 13.4)], [3.9, 4.3, 4.1], [3.8, 4.6, 4.4], "os_n", (0, 0, 1), 5, 14, 8, 20))
    for y in (4.8, -6.8):
        L.append(poutre([(0, y + .55, 13.2), (0, y - .55, 13.2)], [4.6], [4.9], "laiton_v", (0, 0, 1), 5, 14, 3, 20))
    # Clavier de chaque cote : touches d'os et touches noires
    for s in (1, -1):
        L.append(poutre([(s * 4.6, 3.8, 12.2), (s * 4.6, -5.8, 12.2)], [1.5], [.6], "fer_s", (0, 0, 1), 5, 8, 3, 20))
        for i in range(7):
            y = 3.3 - 1.36 * i
            b = .55 if i == 3 and s > 0 else 0
            L.append(poutre([(s * 4.4, y, 13.3 - b), (s * 7.0, y, 13.1 - b * 1.6)], [.60], [.36], "os", (0, 0, 1), 5, 8, 3, 18))
            if i in (0, 1, 3, 4, 5):
                L.append(poutre([(s * 4.3, y - .68, 14.0), (s * 6.0, y - .68, 13.9)], [.32], [.42], "os_n", (0, 0, 1), 4, 8, 3, 18))
        L.append(net(tube([(s * 4.6, 4.2, 15.0), (s * 4.6, -6.2, 15.0)], .42, 5, M["laiton_v"]), 22))
    # Tuyaux d'orgue sur le coffre, en rang qui descend
    for i in range(6):
        y, h = 4.6 - 2.1 * i, (10.5, 13.5, 11.5, 9.0, 7.0, 5.2)[i]
        for s in ((1, -1) if i < 5 else (0,)):
            x = s * 1.35
            a = A3(x, y, 17.2)
            tp = a + (s * .5, .9, h)
            L.append(net(tube([a, a + (0, 0, 1.6), a + (0, 0, 1.7), tp], [.35, 1.0, 1.08, 1.08], 8, M["argent_v" if (i + (s > 0)) % 2 else "laiton_v"]), 20))
            L.append(net(tube([tp, tp + (0, .02, .25)], [1.25, 1.25], 8, M["fer_s"]), 20))
            L.append(net(tube([tp + (0, 0, .2), tp + (0, 0, .5)], [.78, .5], 8, M["sang"]), 0))
            L.append(net(H.blob(tuple(a + (s * 1.0, -.2, 2.9)), (.35, .55, .75), "os_n", sub=1), 20))
    # Soufflet derriere : plis de cuir rouge sombre
    n = 6
    for i in range(n):
        y = 6.2 + 1.55 * i
        k_ = 1 - .035 * i
        L.append(poutre([(0, y - .70, 13.2 + .30 * i), (0, y, 13.2 + .30 * i), (0, y + .70, 13.3 + .30 * i)], [3.0 * k_, 4.4 * k_, 3.0 * k_], [3.2 * k_, 4.7 * k_, 3.2 * k_], "velours", (0, 0, 1), 4, 12, 5, 26))
    L.append(poutre([(0, 15.2, 15.0), (0, 16.8, 15.3)], [4.2, 4.0], [4.5, 4.3], "os_n", (0, 0, 1), 5, 14, 3, 20))
    L += [net(q, 18) for q in cabochon((0, 16.9, 15.3), 1.9, 1.9, "sang", "laiton_v", (0, 1, .1), .9, 12, .5)]
    # Crosse, garde, detente
    L.append(poutre([(0, 1.6, 9.4), (0, 1.0, 4.0), (0, 1.2, -3.0), (0, 3.8, -10.0)], [1.9, 1.55, 1.65, 2.0], [3.0, 2.25, 2.35, 3.0], "os_n", (0, 1, 0), 3, 12, 14, 24))
    for z in (4.6, 1.8, -1.0, -3.8):
        L.append(poutre([(0, 1.1, z + .5), (0, 1.1, z - .5)], [1.80], [2.55], "laiton_v" if z in (4.6, -3.8) else "cuir_n", (0, 1, 0), 3, 12, 3, 22))
    L.append(net(H.blob((0, 4.1, -10.6), (2.5, 3.2, 1.7), "os", sub=2), 22))
    for s in (1, -1):                                                              # pommeau : petite tete de mort
        L.append(net(H.blob((s * 1.15, 1.35, -10.4), (.75, .6, .80), "sang", sub=2), 0))
    L.append(net(pointe([(0, .9, -11.0), (0, .7, -11.8)], .45, .2, "os_n", 5, 5), 20))
    L.append(net(tube(spline([(0, -4.8, 8.8), (0, -8.8, 5.6), (0, -7.6, 1.2), (0, -3.0, -1.4), (0, -.8, -2.6)], 16), .62, 6, M["laiton_v"]), 22))
    L.append(net(pointe([(0, -3.0, 8.8), (0, -4.6, 5.8), (0, -3.6, 3.6)], .65, .12, "argent_v", 6, 5), 20))
    # Registres et ressort de barillet, chapelet qui pend
    for i, m_ in enumerate(("os", "sang", "lune")):
        a = A3(-3.6 + .0 * i, 3.8 - 3.4 * i, 9.4)
        L.append(net(tube([a, a - (1.8, 0, .9)], .34, 5, M["fer_s"]), 22))
        L.append(net(H.blob(tuple(a - (2.3, 0, 1.1)), (.95, .95, .95), m_, sub=2), 22 if m_ == "os" else 0))
    L += chaine_([(0, 6.4, -10.6), (0, 8.2, -14.0), (0, 8.0, -19.0)], .52, "argent_v", .7, 4, 7)
    c = A3(0, 8.0, -21.0)
    L += [tournage(c, [(0, 2.3), (.7, 2.2), (1.2, 1.4), (1.5, -.4), (2.3, -1.9), (2.1, -2.2), (1.2, -.6), (0, .6)], "laiton_v", 12, (0, 0, 1), 24), net(H.blob(tuple(c - (0, 0, 2.3)), (.65, .65, .65), "fer_s", sub=2), 22)]   # la clochette des enterres vivants
    return L


arme_seule = harmonium


def vues_arme(c, h):
    return [("a", 0, 4, 230, (900, 1000), (0, -14, 8)), ("b", 180, 4, 230, (900, 1000), (0, -14, 8)), ("c", -58, 16, 230, (900, 1000), (0, -14, 8))]


# ------------------------------------------------------------------ La tete
def tete(k):
    sk = A3(*TEINT)
    fil, om = (.260, .020, .030), tuple(sk * (.42, .34, .42))
    pts = [(-3.0, -6.6), (-4.0, -6.1), (-5.2, -5.0), (-6.0, -3.6)]                  # balafre recousue, du coin de la bouche a la joue droite
    croix = [([(x - .28, z + .46), (x + .24, z - .42)], [.055, .045], fil, 1, False) for x, z in ((-3.5, -6.4), (-4.2, -5.95), (-4.85, -5.4), (-5.4, -4.7), (-5.8, -4.0))]
    v, T = tete4(k, TEINT, dict(menton=(0, -.20, -.95), menton2=(-.60, .05, -.70), angle=(-.55, .25, -.15), joue=(-1.05, 1.05, .05), pommette=(.40, -.30, .20), tempe=(-.70, .40, 0), nez=(-.15, -.40, -.55), base_nez=(-.12, -.10, -.35), aile=(-.28, .10, -.10), racine=(-.12, -.40, .15), bouche=(-.05, .05, -.20), levre=(0, .30, -.10), arcade=(0, -.45, -.12), front=(0, .15, .60), coin_ext=(.05, .10, -.22), coin_int=(0, .10, 0), oreille=(-.1, 0, .2)), 13000, 1.0, retouche=vieux(.35),
                 iris=(.90, .010, .014), brillant=1, sourcil=tuple(CENDRE * .9), poil=tuple(CENDRE), levres=(.230, .110, .140), fronce=.12, epais=.95, fard=(.105, .040, .065), trait_=1.1, regard=(.0, -.05),
                 sourcils=[(1.20, 1.75), (2.6, 2.60), (4.2, 3.55), (5.4, 3.25), (6.3, 2.30)],
                 marques=traits_age(TEINT, .55, True) + [(pts, [.05, .11, .10, .03], fil, .9, False)] + croix + [([(4.3, -3.2), (4.9, -4.9), (4.4, -6.8)], [.05, .42, .05], om, .45, True), ([(1.9, -1.2), (3.2, -1.9), (4.9, -1.2)], [.08, .28, .06], (.200, .070, .100), .55, True)])
    r = np.random.default_rng(49)
    cap = v.nu - .9
    T.append(tag(tailler(crane_cheveux(v, CENDRE * .8, 8.0, 2.2, -7.4, .5, 0, 5.0, gonfle=.45, faces=4000, pointe_=2.6), 2.4, .8), "head"))
    K = []
    for i in range(15):                                                            # tires en arriere, pointe au front
        x = -.70 + .10 * i
        K.append([(x * .92, -.86 + .28 * abs(x), .62 + .16 * (1 - abs(x) / .7)), (x * 1.0, -.30, 1.02 - .30 * abs(x)), (x * 1.0, .45, .88 - .3 * abs(x)), (x * .95, .95, .25), (x * .85, 1.02, -.25)])
    for i, q in enumerate(K):
        bl = i in (10, 11)                                                         # une meche blanche
        T += peignees(v, cap, [q], (CLAIR * .9 if bl else CENDRE * 1.1), (CLAIR * 1.25 if bl else CENDRE * 3.0), 1.75, 10 + i, l0=.35, l1=1.7, larg=(.18, .9, 1.05, .95, .10), ep=.46, n=11, vr=.12)
    K = []
    for s in (1, -1):
        for i in range(6):                                                         # tempes grises
            z, y = .40 - .11 * i, -.42 + .13 * i
            K.append([(s * .90, y - .12, z), (s * 1.0, y + .28, z - .02), (s * .82, y + .78, z - .16), (s * .45, 1.0, z - .30)])
    T += peignees(v, cap, K, CENDRE * 2.0, CLAIR * .8, 1.5, 6, l0=.2, l1=1.2, larg=(.25, 1, 1, .9, .08), ep=.42)
    K = [[(x, .90, -.10), (x * 1.0, 1.0, -.45), (x * 1.1, 1.05, -.75)] for x in (-.62, -.40, -.18, .04, .26, .48, .68)]
    T += peignees(v, cap, K, CENDRE, CENDRE * 3, 1.5, 7, l0=.2, l1=1.7, larg=(.5, 1, .9, .6, .04))
    for i, (x1, l) in enumerate(((3.6, 2.4), (5.0, .8))):                             # deux meches echappees sur le front
        P = [e0(1.0 + .5 * i, -7.2, 9.4), e0(x1 * .7, -9.3, 8.0), e0(x1 * 1.05, -9.2, 5.0), e0(x1 * 1.0, -8.9, l)]
        T.append(tag(meche4(P, .62 - .1 * i, CENDRE * 1.4, CENDRE * 3.2, 11, (.5, 1, .9, .6, .03), dehors=(.2, -.9, .3), vrille=.4), "head"))
    for s in (1, -1):                                                              # fine moustache, favoris
        for dy, dz, w in ((0, 0, .34), (-.1, .22, .22)):
            P = [e0(s * .30, -9.15 + dy, -5.05 + dz), e0(s * 1.7, -8.95 + dy, -5.45 + dz), e0(s * 3.1, -7.9 + dy, -6.15 + dz), e0(s * 3.9, -7.35 + dy, -6.0 + dz)]
            T.append(tag(meche4(P, w, CENDRE * .9, CENDRE * 2.2, 9, (.5, 1.1, .8, .04), dehors=(0, -1, .2), ep=.7), "head"))
        for i in range(3):
            p = v.onto(v.nu, [e0(s * 14, -.8 - .55 * i, 1.0 - 1.2 * i)], (s, 0, 0), .25)[0]
            T.append(tag(meche4([p + (0, .2, 1.4), p + (s * .25, -.2, -.6), p + (s * .1, -.5, -2.9)], .72, CENDRE * 1.6, CLAIR * .7, 7, (.6, 1, .8, .05), dehors=(s, -.2, 0), ep=.5), "head"))
    log("tete")
    return v, T


# ------------------------------------------------------------------ Le champion
def champion49():
    reset()
    rig("Manny")
    damas()
    rayures("rayure_p", ((.5, .10), (.18, .025), (.82, .025)))
    rayures("trame", ((.25, .10), (.75, .10)), 1)
    mats3(velours=S_((.190, .022, .040), lo=.45, hi=1.9), satin=S_((.050, .026, .036)), chemise=S_((.560, .505, .430), lo=.62, hi=1.30), gilet=S_((.062, .050, .060)), pantal=S_((.130, .120, .130)), linceul=S_((.500, .455, .390), lo=.55, hi=1.4), guetre=S_((.400, .355, .300)), rouge_s=S_((.420, .024, .044)), cuir_n=CUIR_((.050, .034, .038)), botte=CUIR_((.050, .036, .036)), fil=S_((.520, .040, .060)), eclat=GLOW_((1, 1, 1)),
          rose_f=((.330, .030, .050), dict(rough=.75, lo=.4, hi=1.7, edge=1.9, scale=.06, ao=5, bump=.05, cavity=.9)))
    matieres_()
    taches("boue", 5)
    brode("velours", "damas", 9.0, (.110, .008, .018), None, .0, .65)
    brode("velours", "boue", 44.0, (.60, .46, .36), None, .0, .85, ton=True)
    brode("velours", "boue", 21.0, (.115, .078, .050), (.9, 24.0), .0, .95, 14.0)
    brode("gilet", "damas", 4.6, (.300, .030, .055), None, .1, .85)
    brode("pantal", "rayure_p", 3.0, (.060, .054, .062), None, .0, .9)
    brode("pantal", "boue", 30.0, (.56, .44, .34), None, .0, .85, ton=True)
    brode("linceul", "trame", .9, (.360, .315, .255), None, .0, .5)
    brode("linceul", "boue", 34.0, (.50, .40, .30), None, .0, .95, ton=True)
    brode("chemise", "boue", 28.0, (.72, .60, .48), None, .0, .6, ton=True)
    brode("guetre", "boue", 17.0, (.46, .36, .26), None, .0, .95, ton=True)
    bd.PLANS.clear()
    bd.PLANS.update(velours=6.5, linceul=6.5, pantal=6.0, gilet=5.0)
    o = []
    k = Chair(o, "homme", {"chest": .88, "clav": .94, "spine": .82, "pelvis": .88, "neck": .86, "upper": .84, "fore": .86, "mi": .86, "thigh": .82, "shin": .86})
    v, T = tete(k)
    tv, D = k.vt, k.T
    cou_(o, k, tv, D)
    corsage(k, D, lambda a: 141.5 - 11.0 * np.exp(-(a / .30) ** 2), lambda a: 95.0 - 5.0 * np.exp(-((np.abs(a) - .16) / .11) ** 2), "gilet", "argent_v", 1.0, .6, .3, .3, None, .45, lisse=1.0)
    for i in range(5):
        p = tv.onto(D, [(1.1, 0, 126.0 - 6.2 * i)], (0, -1, 0), 2.2)[0]
        if i != 1:                                                                 # un bouton manque
            o += bouton(p, (.05, -1, 0), .95, "os", "chest" if p[2] > 122 else "belly", "argent_v")
    L = chaine_([tv.onto(D, [(1.2, 0, 114)], (0, -1, 0), 2.6)[0], tv.onto(D, [(5.0, 0, 108.5)], (0, -1, 0), 3.6)[0], tv.onto(D, [(9.0, 0, 112.5)], (0, -1, 0), 2.8)[0]], .56, "argent_v", .7, 4, 7)
    o += tags(L, "belly")
    G, ta, zb = frac_(o, tv, D)
    rose_(o, G)
    linceul_(o, tv, D, k)
    bras_(o, k)
    champignons_(o, k)
    jambes_(o, k, tv, D)
    allege(o, ("botte", "cuir_n", "sombre", "guetre"), .58)
    allege(o, ("chair", "pantal"), .75)
    allege(o, ("rouge_s", "satin", "chemise"), .65)
    o += pour_arme(harmonium())
    log("corps")
    return o, T


def cou_(o, k, tv, D):
    """Cou nu et recousu tout autour, chemise ouverte, col casse, cravate denouee."""
    q = chair_(k, TRONC, lambda p: (p[:, 2] > 132), TEINT, "gorge", .8)
    o.append(q)
    A = np.linspace(-PI, PI, 60, endpoint=False)
    Z = 153.6 + .7 * np.cos(A * 2 + .4) + .35 * np.sin(A * 5)
    G = enroule(tv, D, (0, -1.0, 70), (0, -1.0, 170), A[None], (Z - 70)[None] / 100, .12, 30, .6, True)[0]
    o.append(tag(net(tube(np.concatenate([G, G[:1]]), .30, 5, M["rouge_s"]), 0), "neck"))
    c = G.mean(0)
    for i in range(0, 60, 3):
        p, n = G[i], unit((G[i] - c) * (1, 1, 0))
        s = .25 * (1 if i % 2 else -1)
        e = np.cross((0, 0, 1), n) * s
        o.append(tag(net(tube([p + (0, 0, 1.25) + e, p + n * .42 + (0, 0, .5) + e * .4, p + n * .42 - (0, 0, .5) - e * .4, p - (0, 0, 1.25) - e], [.12, .21, .21, .12], 5, M["fil"]), 0), "neck"))
    # Chemise ouverte jusqu'au sternum
    corsage(k, D, lambda a: 148.0 - 12.5 * np.exp(-(np.abs(a) / .20) ** 2.2), lambda a: 118.0 + 0 * a, "chemise", None, .5, .4, 0, .2, None, .4, lisse=1.0)
    for s in (1, -1):                                                              # pans du col, l'un debout, l'autre tombe
        if s > 0:
            P = [(9.4, 4.6, 152.0), (8.6, -2.8, 151.0), (5.4, -7.6, 147.8), (3.6, -9.8, 143.6)]
        else:
            P = [(-9.4, 4.6, 152.2), (-9.2, -2.8, 150.6), (-7.6, -8.0, 146.8), (-7.0, -11.2, 141.6)]
        o.append(ruban(P, 2.7, "chemise", None, (s * .5, .1, .9), "neck", 0, .45, .4, 16, [.75, 1, 1.15, .75], vrille=[0, .1 * s, .35 * s, .5 * s], m=9, dehors=(0, 2, 140)))
        # cravate denouee, qui pend : soie froissee, bouts en biais, franges
        l = 27 if s > 0 else 18
        P = [(s * 8.8, 2.0, 150.6), (s * 7.6, -6.4, 147.8), (s * 4.6, -12.0, 140.6), (s * 3.4 + .6, -15.8, 132.0), (s * 2.6 + 1.4, -16.8, 146 - l - 4)]
        q_, B_ = drape(P, [1.0, 1.3, 1.7, 2.3, 2.7], (0, 6, 138), "rouge_s", None, "satin", 2.5, .55, 1.3 + s, .4, .3, 24, 13, "chest", (0, 0, 0, 0), 28, bombe=.06, ourlet=lambda u, s=s: 2.4 * u * s)
        o.append(q_)
        for i in range(7):
            a = B_[int(round((i + .5) / 7 * (len(B_) - 1)))]
            o.append(tag(net(tube([a + (0, 0, .4), a + (.1 * (i % 3 - 1), -.1, -1.6), a + (.2 * (i % 2), 0, -3.0)], [.20, .22, .05], 4, M["rouge_s"]), 20), "belly"))


def frac_(o, tv, D):
    """Frac de velours : devants courts, deux basques qui trainent, dos fendu et recousu de fil rouge."""
    zh, zb, ta = 149.0, 30.0, 100.0
    tr = lambda z: -np.interp(z, [30, 60, 86, 93, 99, 112, 132, 150], [2.42, 2.22, 1.86, 1.40, .74, .52, .58, .62])
    tl = lambda z: np.interp(z, [30, 60, 86, 93, 99, 112, 132, 150], [2.34, 2.14, 1.78, 1.32, .70, .50, .56, .62])
    ch = dechire(18, 13, (0, 2.2), 3)
    q, G = manteau(D, tv, zh, zb, tr, tl, "velours", "satin", "rouge_s", 1.5, (6, 17), 6, 1.8, lambda u: 40 * np.exp(-(np.abs(u - .5) / .055) ** 1.8) + ch(u) * .8 - 4 * np.abs(np.cos(PI * u)) ** 2, seed=9, bord=.85, taille=ta, nu=96, wave=.55)
    o.append(q)
    L_, CC = revers(G, 8, "satin", "argent_v", 20, 1.25, 1.5, 1.2, .35, "velours", .20)
    o += L_
    n_, m_ = G.shape[:2]
    o += coutures(G, (30, 66), 3, 25, "satin", .34, ta, zb)
    # Dos ouvert pour l'enterrement, relace apres : une fente de chemise, des croix de gros fil
    TH, w = PI + np.linspace(-1, 1, 9)[None], np.linspace(1, 0, 14)[:, None]
    Z = 107 + 37 * w
    larg = .085 + .075 * np.sin(w * PI) ** .7
    G2 = enroule(tv, D, (0, -1.2, 70), (0, -1.2, 160), PI + np.linspace(-1, 1, 9)[None] * larg, (Z - 70) / 90 + 0 * TH, 0, 34, 1.0)
    G2 = G2 + (0, 2.55, 0)
    o.append(tag(coque(G2, "chemise", "satin", (0, -1, 125), .4, .5, .2, .14, -.4, 9, 14, False, (1, 1, 1, 1), angle=26), "chest"))
    for i in range(9):
        z = 109.5 + 4.0 * i
        l = float(np.interp((z - 107) / 37, [0, .2, .5, .8, 1], [2.4, 3.6, 4.2, 3.6, 2.4]))
        for s in (1, -1):
            a = tv.onto(D, [(-l * s, 0, z - 1.2), (0, 0, z + .1), (l * s, 0, z + 1.4)], (0, 1, 0), 3.3)
            a[1] += (0, .5, 0)
            o.append(tag(net(tube(spline(a, 7), [.14, .30, .34, .34, .34, .30, .14], 5, M["fil"]), 24), "belly" if z < 121 else "chest"))
    for s in (1, -1):                                                              # boutons de taille, au dos
        p = tv.onto(D, [(s * 5.4, 0, 103.0)], (0, 1, 0), 4.4)[0]
        o += bouton(p, (s * .25, 1, 0), 1.35, "os", "pelvis", "argent_v")
    # Terre prise dans l'etoffe
    g = np.random.default_rng(4)
    for i, j_ in ((40, 26), (42, 60), (43, 70), (36, 34), (12, 24), (15, 26), (41, 22), (39, 74)):
        p, n = dessus(G, min(i, n_ - 1), j_, .7)
        L = [grains(p + g.normal(0, 1, (6, 3)) * (1.7, 1.7, 1.5) * (1 - np.abs(n) * .7), g.uniform(.35, .95, 6), "terre", i * j_)]
        o += [suit(q, ta, zb, .55) for q in L]
    # Grand col releve, un cote rabattu
    o.append(tag(col_montant(147.5, 160.5, 10.8, 13.8, "velours", "satin", 2.0, 1.75, h=lambda u: 1.6 * np.sin(PI * u) - 1.6 * u, doublure="satin", evase=1.35, bord=.6), "neck"))
    for i, j_ in ((25, 12), (25, -13)):                                             # rabats de poche dechires
        Q_ = G[i - 3:i + 1, j_ - 4:j_ + 5] if j_ > 0 else G[i - 3:i + 1, j_ - 5:j_ + 4]
        d = unit((Q_ - (0, -1, 0)) * (1, 1, 0))
        o.append(tag(coque(Q_ + d * np.array([.6, 1.2, 1.5, 1.8])[:, None, None], "satin", "argent_v", (0, -1, 100), .45, .35, .2, .12, -.3, 9, 5, False, (1, 1, 1, 1), angle=26), "belly"))
    return G, ta, zb


def rose_(o, G):
    """La rose fanee a la boutonniere gauche : coeur serre, petales qui tombent, tige noire."""
    c = A3(9.6, -15.6, 137.5)
    n = unit(A3(.42, -1, .22))
    u = unit(np.cross((0, 0, 1), n))
    w = np.cross(n, u)
    g = np.random.default_rng(8)
    L = [tailler(H.blob(tuple(c + n * .6), (1.5, 1.5, 1.7), "rose_f", sub=2), 1.0, .5)]
    for r_, nb, l, wi, co in ((.7, 5, 2.5, 1.5, .55), (1.2, 6, 3.4, 2.0, .35), (1.6, 6, 4.3, 2.3, -.10)):
        for i in range(nb):
            a = i * TAU / nb + r_
            d = u * math.cos(a) + w * math.sin(a)
            bas = .55 if d[2] < -.3 and r_ > 1.1 else 0
            L.append(petale(c + d * r_ * .5, unit(d * (.55 + r_ * .35) + n * (.9 - r_ * .35) - A3(0, 0, bas)), n, l * g.uniform(.85, 1.15), wi, "rose_f", None, co, .22, .5, 7, 6, .2, None, 0))
    L.append(net(tube(spline([c, c + (.6, .4, -3.5), c + (.2, .6, -7.5), c + (1.4, 1.0, -11.0)], 9), [.42, .36, .32, .30, .30, .28, .26, .22, .10], 5, M["racine"]), 22))
    for t, s in ((-3.6, 1), (-6.2, -1)):
        a = c + (.4, .3, t)
        L.append(petale(a, unit(A3(s * .9, -.3, -.5)), n, 3.6, 1.1, "racine", None, .2, .2, .3, 6, 4, .2))
    p = c + A3(2.4, -1.4, -9.5)                                                    # un petale qui tombe
    L.append(petale(p, unit(A3(.5, -.2, -.8)), A3(.2, -1, .2), 2.6, 1.5, "rose_f", None, .5, .2, .5, 6, 5, .2, None, 0))
    o += tags([net(q, 26) for q in L], "chest")


def linceul_(o, tv, D, k):
    """Le linceul : epingle a l'epaule gauche, il traverse le dos et traine jusqu'aux talons."""
    ond = lambda P: (np.where(P[:, 2] > 100, H.ID["chest"], H.ID["skirt"]), .62 * np.clip((100 - P[:, 2]) / 70, 0, 1) ** 1.25)
    ch = dechire(15, 21, (0, 5.0), 4)
    P = [(12.5, -11.8, 143.0), (17.4, -7.0, 150.6), (17.6, 2.6, 153.4), (15.0, 11.2, 148.4), (10.0, 16.8, 134.0), (5.0, 19.0, 116.0), (2.0, 22.5, 97.0), (.5, 28.0, 74.0), (-1.0, 32.0, 50.0), (-2.0, 34.5, 28.0)]
    q, B_ = drape(P, [2.6, 5.2, 6.6, 7.6, 8.0, 7.6, 8.6, 10.4, 12.0, 13.0], (0, -4, 105), "linceul", None, "linceul", 6, 1.35, 1.4, .5, .5, 44, 29, "chest", (0, 0, 0, 0), 28, 0.0, .07, lambda u: 9.0 * np.sin(u * 5 + .6) - ch(u) * 1.5)
    o.append(etiquette(q, ond))
    # bandelettes de linceul qui pendent encore a l'epaule et a la taille
    for i, (a, l, wi) in enumerate((((18.8, -4.5, 151.0), 20, 1.5), ((16.0, -8.6, 148.0), 13, 1.2))):
        a = A3(*a)
        o.append(ruban([a, a + (1.4, -1.6, -l * .3), a + (1.0, -2.6, -l * .7), a + (2.2, -2.4, -l)], wi, "linceul", None, (1, .4, 0), "chest", 0, .35, .3, 14, [.8, 1, 1.05, .8], vrille=[0, .5, -.4, .7], m=5, dehors=(0, 0, 135)))
    c, n = A3(13.6, -13.0, 144.4), unit(A3(.45, -1, .35))                           # epingle de deuil
    o += tags([net(x, 16) for x in cabochon(tuple(c), 2.0, 2.5, "sang", "argent_v", tuple(n), 1.0, 14, .6)], "chest")
    u = unit(np.cross((0, 0, 1), n))
    o.append(tag(net(tube([c - u * 5.0 + (0, 0, 1.6) + n * .3, c + u * 5.0 - (0, 0, 1.6) + n * .3], [.30, .22], 5, M["argent_v"]), 22), "chest"))
    # Le lien de l'enterrement : une corde nouee autour de la taille, racines prises dedans
    A = np.linspace(-PI, PI, 72, endpoint=False)
    for z_, ph in ((100.4, .2), (101.8, .9)):
        G = enroule(tv, D, (0, -1.2, 70), (0, -1.2, 170), A[None], (z_ + 1.0 * np.cos(A + ph) - 70)[None] / 100, 2.2, 34, 1.2, True)[0]
        S = np.concatenate([G, G[:1]])
        n_ = unit((S - (0, -1.2, 0)) * (1, 1, 0))
        t = np.linspace(0, TAU * 15, len(S))
        for b in (0, PI):
            o.append(tag(net(tube(S + n_ * (np.cos(t + b) * .34)[:, None] + A3(0, 0, 1) * (np.sin(t + b) * .34)[:, None], .42, 5, M["racine"]), 26), "belly"))
    a = tv.onto(D, [(-8.5, 0, 101)], unit((-.6, -1, 0)), 3.2)[0]
    w = lambda P: .30 * np.clip((100 - P[:, 2]) / 40, 0, 1)
    o.append(tag(tailler(H.blob(tuple(a), (1.7, 1.5, 1.6), "racine", sub=2), 1.2, .6), "pelvis"))
    for l, dx in ((23, -.6), (15, 1.4)):
        S = spline([a, a + (dx, -1.8, -4), a + (dx * 1.6, -2.2, -l * .6), a + (dx * 2.2, -2.0, -l)], 12)
        o.append(tag(net(tube(S, [.6] * 11 + [.85], 6, M["racine"]), 26), "skirt", w))


def racine_(P, r, seed, n=16, branches=4, L=4.0):
    """Racine : tube noueux, radicelles."""
    g = np.random.default_rng(seed)
    S = spline(np.asarray(P, float), n)
    S = S + g.normal(0, 1, S.shape) * r * .35
    out = [net(tube(S, r * np.interp(np.linspace(0, 1, n), [0, .5, 1], [1, .8, .12]) * g.uniform(.8, 1.25, n), 6, M["racine"]), 26)]
    for i in g.choice(np.arange(2, n - 2), branches, replace=False):
        d = unit(unit(S[i + 1] - S[i]) * .6 + g.normal(0, .7, 3))
        l = L * g.uniform(.6, 1.2)
        out.append(net(tube([S[i], S[i] + d * l * .5 + g.normal(0, .3, 3), S[i] + d * l + g.normal(0, .6, 3)], [r * .5, r * .3, r * .06], 5, M["racine"]), 26))
    return out


def bras_(o, k):
    """Manches de velours, manchettes de dentelle terreuse ; gant blanc troue a gauche, main nue recousue a droite."""
    manche_(k, "velours", "lr", ((-.06, .10, .55, 1.0), (1.7, 1.9, 1.7, 1.6)))
    avant_(k, "velours", "lr", ((.20, .55, 1.10), (1.9, 1.8, 1.6)), (.20, 1.10), cotes=(1, 0), dos=True)
    k.membre(gaine(k.vb, k.A, k.c, k.b, (.21, .46), ([.21, .36, .46], [3.9, 3.0, 2.6]), "satin", "argent_v", 0, 0, (), 7, 36, .6, .45, (1, 1), dos=True, nv=5, far=20), "lowerarm_l")
    d, f, l = repere(k.c, k.b)
    for i in range(3):
        p = k.c + (k.b - k.c) * (.27 + .065 * i) + (f * math.cos(2.3) + l * math.sin(2.3)) * (8.0 - .45 * i)
        k.membre(net(H.blob(tuple(p), (.7, .7, .7), "os", sub=2), 22), "lowerarm_l")

    def vol(u, w):
        a = TAU * u
        r = 4.6 + 2.9 * (1 - w) ** 1.3 + .75 * (1 - w) * pli(a * 9 + .5)
        P = k.c + (k.b - k.c) * (.00 + .26 * w)[..., None] + (f * np.cos(a)[..., None] + l * np.sin(a)[..., None]) * r[..., None]
        return P[..., 0], P[..., 1], P[..., 2]
    k.membre(coque(grille(vol, 6, 73)[:, :-1], "chemise", None, tuple(k.b), .3, .3, .1, .1, 0, 64, 5, True, (0, 0, 0, 0), True, angle=30), "lowerarm_l")
    # Main droite nue, poignet recousu ; main gauche gantee, deux doigts a l'air
    o.append(main_(k, -1, "chair", TEINT, ratio=.6))
    q = main_(k, 1, "chair", TEINT, ratio=.6)
    o.append(q)
    a, b = A3(*k.c), A3(*j("middle_01", 1))
    dg = unit(b - a)
    k1, k2, k3 = A3(*j("pinky_02", 1)), A3(*j("index_02", 1)), A3(*j("ring_01", 1))
    mi = np.linalg.norm(b - a)
    ax_ = unit(k2 - k1)

    def garde(p):
        s = (p - a) @ dg
        lat = (p - b) @ ax_
        return (s < mi + 1.6) | (lat < (k3 - b) @ ax_ + 1.0) & (s < mi + 7.0)
    g_ = main_(k, 1, "chemise", None, .32, .6, garde)
    o.append(g_)
    c = k.c + (k.b - k.c) * .035
    A = np.linspace(-PI, PI, 26, endpoint=False)
    G = enroule(k.vb, k.A, k.c, k.b, A[None], np.full((1, 26), .02), .15, 18, .8, True)[0]
    k.membre(net(tube(np.concatenate([G, G[:1]]), .24, 5, M["rouge_s"]), 0), "hand_l", "r")
    for i in range(0, 26, 2):
        n = unit(G[i] - G.mean(0))
        k.membre(net(tube([G[i] + d * 1.0, G[i] + n * .3, G[i] - d * 1.0], [.10, .18, .10], 4, M["fil"]), 0), "hand_l", "r")
    # Etiquette de la morgue, ficelee au poignet gauche
    p = k.c + l * -3.8 - d * .6
    L = [net(tube(spline([p, p + (1.0, -1.0, -3.2), p + (.6, -1.6, -6.0)], 7), .15, 4, M["fil"]), 0)]
    e = p + A3(.6, -1.6, -6.0)
    L.append(poutre([e, e + (.3, -.6, -7.0)], [2.0], [.22], "guetre", (0, -1, .1), 6, 8, 4, 18))
    for i, w_ in enumerate((1.3, 1.0, 1.35)):
        z = -2.2 - 1.5 * i
        L.append(net(tube([e + (.1 - w_, -.35 + .085 * z, z), e + (.1 + w_, -.35 + .085 * z, z)], .13, 3, M["os_n"]), 0))
    o += tags(L, "hand_l")
    for s_, sd in ((1, 3), (2, 7)):                                                # racines autour de l'avant-bras gauche
        t = np.linspace(.48, 1.05, 9)
        P = [k.c + (k.b - k.c) * q + (f * math.cos(q * 9 + s_ * 2) + l * math.sin(q * 9 + s_ * 2)) * (7.2 + .3 * s_) for q in t]
        o += tags(racine_(P[::-1], .62, sd, 18, 4, 3.4), "lowerarm_l")


def champignons_(o, k):
    """Sur l'epaule droite, la tombe a pris : terre, mousse seche, champignons a chapeau rouge."""
    q = k.vb
    g = np.random.default_rng(12)
    R_ = np.maximum(np.hypot((q.X - k.a[0] + .5) / 7.4, (q.Y - k.a[1]) / 6.4) * 6.5 - 6.5 + 1.2 * np.sin(q.X * .9) * np.sin(q.Y * .8 + 1), k.a[2] + .5 - q.Z)
    k.membre(tailler(plaque(q, k.A, 1.2, 3.6, R_, "terre", 1500, .8), 2.2, 1.2), "pad_l", "r")
    C, R = [], []
    for i in range(34):
        a, r = g.uniform(0, TAU), g.uniform(0, 7.2)
        C.append(q.onto(k.A, [(k.a[0] + math.cos(a) * r, k.a[1] + math.sin(a) * r * .8, k.a[2])], (0, 0, 1), 3.6)[0])
        R.append(g.uniform(.35, 1.0))
    k.membre(grains(np.array(C), np.array(R), "terre", 5), "pad_l", "r")
    for i, (x, y, h, r, ti) in enumerate(((.5, -3.4, 5.6, 2.9, .5), (3.8, -1.2, 4.0, 2.2, .9), (-2.6, -1.0, 3.6, 1.9, -.5), (1.4, 2.6, 4.6, 2.3, .3), (5.2, 2.4, 2.6, 1.5, 1.0), (-1.2, -4.8, 2.4, 1.3, -.2))):
        p = q.onto(k.A, [(k.a[0] + x, k.a[1] + y, k.a[2])], (0, 0, 1), 2.8)[0]
        d = unit(A3(ti * .45, y * .07, 1))
        s = p + d * h
        k.membre(net(tube(spline([p, p + d * h * .5 + (.3, 0, 0), s], 6), [r * .30, r * .24, r * .22, r * .20, r * .20, r * .22], 7, M["os"]), 26), "pad_l", "r")
        L = [tournage(s, [(r * .30, -.35 * r), (r * .96, -.30 * r), (r * 1.02, -.10 * r), (r * .86, .30 * r), (r * .50, .60 * r), (0, .72 * r)], "sang" if i in (0, 3) else "rouge_s", 12, tuple(d), 24)]
        for j_ in range(5 if r > 1.8 else 3):
            a = j_ * 2.4 + i
            e = unit(np.cross(d, (.3, 1, 0)))
            f = np.cross(d, e)
            u = .55 if j_ else .1
            L.append(net(H.blob(tuple(s + (e * math.cos(a) + f * math.sin(a)) * r * u + d * r * (.68 - .5 * u)), (r * .15, r * .15, r * .12), "os", sub=1), 0))
        for x_ in L:
            k.membre(x_, "pad_l", "r")
    for i in range(4):                                                             # racines qui descendent sur la manche
        a = -1.2 + .75 * i
        P = [sur_bras(k, t, a + .3 * math.sin(t * 9 + i), r_, 0)[0] for t, r_ in ((1.02, 6.2), (.86, 8.2), (.66, 8.0), (.46 - .05 * (i % 2), 7.8))]
        for x_ in racine_(P, .55, 20 + i, 14, 3, 3.0):
            k.membre(x_, "upperarm_l", "r")


def jambes_(o, k, tv, D):
    """Pantalon raye use aux genoux, guetres boutonnees tachees de terre, un soulier qui baille."""
    o.append(obi_rouge(tv, D))
    jambe_(k, "pantal", ((-.03, .10, .45, .80, 1.0), (2.7, 2.5, 2.1, 1.8, 1.3)), plis=4, creux=.9, fronce=((.07, .09, 46, 1.1), (.86, .08, 38, .7)))
    tibia_(k, "pantal", (.22, 1.03), ((.22, .50, .85, 1.03), (2.4, 2.0, 1.9, 1.3)), fronce=((.94, .10, 46, 1.1), (.28, .08, 50, 1.0)), creux=.9)
    piece_jambe(k, k.L, 53, 66, -.80, .95, "velours", None, 3.95, "l", "auto", 10, 7, .4, .3, "g", "h", .3)
    piece_jambe(k, k.L, 70, 86, 1.7, 2.9, "satin", None, 3.1, "r", "auto", 10, 7, .4, .3, "g", "h")
    piece_jambe(k, k.L, 24, 36, 2.2, 3.5, "velours", None, 3.3, "l", "calf_l", 10, 7, .4, .3)
    for c_, z0, z1, a0, a1 in (("l", 53, 66, -.80, .95), ("r", 70, 86, 1.7, 2.9)):
        for z in (z0 + .7, z1 - .7):
            a = np.linspace(a0 + .05, a1 - .05, 12)
            P = enroule(k.vj, k.L, k.g, k.h, a[None], np.full((1, 12), (z - k.g[2]) / (k.h[2] - k.g[2])), 4.5 if c_ == "l" else 3.8, 20, .4)[0]
            k.membre(tirets(P, lambda p: p - A3(k.g[0] * .94, k.g[1], p[2]), "fil", 1.7, 1.2, .30, .25, biais=.9), "auto", c_)
    # genou droit creve : le caleçon de linceul dessous
    piece_jambe(k, k.L, 52, 60, -.45, .50, "linceul", None, 3.9, "r", "auto", 9, 6, .3, .3, "g", "h")
    for i in range(6):
        a = -.45 + .19 * i
        P = enroule(k.vj, k.L, k.g, k.h, np.full((1, 3), a) + np.array([[0, .02, -.03]]), np.array([[.045, .13, .225]]), 4.5, 20, .2)[0]
        k.membre(net(tube(P, [.10, .22, .10], 4, M["pantal"]), 24), "auto", "r")
    F = chausse(k, "botte", "sombre", 15, pointe_=1.14)
    semelle(k, F, "sombre", 1.9)
    vj = k.vj
    k.membre(tailler(plaque(vj, F, .15, 1.1, np.maximum(np.maximum(vj.Z - 19.5 - .12 * vj.Y, 2.9 - vj.Z), -vj.Y - 12.5 + .35 * vj.Z), "guetre", 2600, .3), 3.2, .8), "calf_l")
    for i in range(5):
        q = vj.onto(F, [(30, -3.2 + .25 * i, 5.0 + i * 3.3)], (1, 0, 0), 1.4)[0]
        k.membre(net(H.blob(tuple(q), (.45, .72, .72), "os_n", sub=2), 22), "calf_l")
    k.membre(tailler(plaque(vj, F, .1, .9, np.maximum(vj.Y + 15.2 + .30 * vj.Z, 1.2 - vj.Z), "cuir_n", 700, .3), 2.8, .7), "foot_l")
    g = np.random.default_rng(3)                                                   # terre aux chaussures, racines au mollet droit
    for s in (1, -1):
        C = np.stack([s * k.e[0] + g.uniform(-5.5, 5.5, 26), g.uniform(-21, 7, 26), g.uniform(.4, 3.4, 26)], 1)
        o.append(tag(grains(C, g.uniform(.4, 1.1, 26), "terre", 7 + s), "foot_l" if s > 0 else "foot_r"))
    for i in range(3):
        t = np.linspace(.12, .88 - .12 * i, 10)
        G = enroule(vj, k.L, k.p, k.g, (t * 7.0 + i * 2.1)[None], t[None], 3.6, 20, 0)[0]
        for x_ in racine_(G, .72, 40 + i, 22, 5, 3.6):
            k.membre(x_, "calf_l", "r")


def obi_rouge(tv, D):
    A = np.linspace(-PI, PI, 60, endpoint=False)[None]
    w = np.linspace(1, -1, 9)[:, None]
    G = enroule(tv, D, (0, -1.2, 70), (0, -1.2, 170), A, (97.0 + 5.2 * w + .6 * np.cos(A) - 70) / 100, 0, 34, 1.4, True)
    G = G + unit((G - (0, -1.2, 0)) * (1, 1, 0)) * (1.15 + .55 * pli(w * 7 + .5 * np.sin(A * 2)))[..., None]
    return tag(coque(G, "rouge_s", None, (0, -1, 97), .6, .5, .2, .14, -.3, 48, 9, True, (0, 0, 0, 0), angle=28), "pelvis")


if __name__ == "__main__":
    principal2(globals())
