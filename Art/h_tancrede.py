"""Tancrede, le Chevalier de l'Aube : jeune chevalier de Hautegarde, boucles brunes, armure blanche cabossee au soleil efface, manteau d'ecuyer bleu, etendard court dans le dos, masse-soleil (voir CHAMPIONS_60.md, 89).

Lancer : pool.ps1 'h_tancrede:croquis89' | 'h_tancrede:champion89' | 'h_tancrede:arme89'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import atelier as AT
from lot85 import *
from h_ferrante import canon, dome
from h_hagen import entailles, epauliere_

brancher(sys.modules[__name__])
SQUELETTE = "Manny"
TEINT = (.640, .405, .300)
CHAT, CHATC = A3(.050, .022, .010), A3(.330, .150, .058)
SOLEIL = ((0, (.55, .26, .03)), (.30, (1.0, .62, .14)), (.70, (1.0, .84, .42)), (1, (1.0, .95, .74)))
AXE = lambda: vers_main(unit(A3(.03, -.55, .83)))


# ------------------------------------------------------------------ Matieres
def soleil_peint(nom, rayons_=16, visage=True, use=0.0, seed=1):
    """Soleil peint a la main : disque, visage calme, rayons droits et flammes en alternance ; use = part de peinture partie."""
    P = []
    for i in range(rayons_):
        a = i * TAU / rayons_ + PI / 2
        u, w = np.array((math.cos(a), math.sin(a))), np.array((-math.sin(a), math.cos(a)))
        if i % 2 == 0:
            P.append(([tuple(u * .46 - w * .085), tuple(u * .46 + w * .085), tuple(u * .96)], 1))
        else:
            P.append(([tuple(u * .46 - w * .07), tuple(u * .60 - w * .10), tuple(u * .72 - w * .01), tuple(u * .88 + w * .03), tuple(u * .74 + w * .07), tuple(u * .60 + w * .02), tuple(u * .46 + w * .07)], 1))
    c = np.linspace(0, TAU, 41)[:-1]
    P.append(([(math.cos(a) * .40, math.sin(a) * .40) for a in c], 1))
    P.append(([(math.cos(a) * .345, math.sin(a) * .345) for a in c], -1))
    P.append(([(math.cos(a) * .305, math.sin(a) * .305) for a in c], 1))
    L = []
    if visage:
        L = [([(-.17, .07), (-.10, .03), (-.04, .07)], [.012, .022, .012], -1), ([(.04, .07), (.10, .03), (.17, .07)], [.012, .022, .012], -1), ([(-.02, .06), (-.035, -.04), (.02, -.05)], [.008, .013, .008], -1), ([(-.10, -.12), (0, -.165), (.10, -.12)], [.008, .022, .008], -1), ([(-.19, .14), (-.10, .165), (-.03, .13)], [.006, .015, .008], -1), ([(.03, .13), (.10, .165), (.19, .14)], [.008, .015, .006], -1)]
    dessin(nom, L, plein=P)
    im = AT.MOTIFS[nom]
    if use:
        g = np.random.default_rng(seed)
        n = im.size[0]
        A = np.empty(n * n * 4, np.float32)
        im.pixels.foreach_get(A)
        A = A.reshape(n, n, 4)
        x, y = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, n))
        B = np.zeros((n, n))
        for k in range(26):
            f, a = g.uniform(5, 34), g.uniform(0, PI)
            B += np.sin((x * math.cos(a) + y * math.sin(a)) * f + g.uniform(0, TAU)) / 26 ** .5
        A[..., :3] *= np.clip((B - np.quantile(B, use)) * 7 + .55, .10, 1)[..., None]
        im.pixels.foreach_set(A.ravel())
        im.update()
    return im


def matieres_():
    taches()
    tissage("sergé", 256, 16)
    entailles()
    veines()
    soleil_peint("soleil_p", 16, True, .22, 5)
    soleil_peint("soleil_b", 16, False)
    motif_frises("chevrons", ((.05, .12, "plein", 1, 1), (.22, .78, "chevron", 9, 1), (.88, .95, "plein", 1, 1)))
    rayures("coutures", ((.5, .05),), 0)
    mats3(bleu=S_((.030, .100, .300), lo=.45, hi=2.0), bleu2=S_((.016, .048, .150), lo=.5, hi=2.0), creme=S_((.560, .490, .370), lo=.5, hi=1.5), creme2=S_((.340, .290, .220), lo=.5, hi=1.6), banniere=S_((.040, .140, .390), lo=.5, hi=1.9), fil=S_((.920, .740, .360)), filc=S_((.760, .690, .540)),
          cuirb=CUIR_((.190, .092, .042)), cuirn=CUIR_((.072, .038, .026)), corde=((.440, .320, .175), dict(rough=.88, edge=1.2, scale=.08, ao=4, bump=.16, cavity=1.0)), boisc=((.250, .150, .080), dict(rough=.60, edge=1.7, scale=.07, ao=7, bump=.20, cavity=.95)),
          laiton=LAITON_((.560, .360, .110)), or_p=LAITON_((.760, .560, .230)), sol_l=GLOW_((.78, .47, .11)))
    for n in ("blanc", "plastron", "dossiere"):
        acier_(n, (.740, .720, .670), metal=.10, rough=.42, lo=.74, hi=1.22, edge=1.35, bump=.12, scale=.05, cool=.15)
    acier_("acier", (.330, .335, .350), rough=.36, lo=.45, hi=1.9, edge=2.0, bump=.12, scale=.05)
    acier_("acier_n", (.110, .115, .130), rough=.48, lo=.45, hi=2.0, edge=2.2, bump=.14, scale=.06)
    for n in ("blanc", "plastron", "dossiere"):
        brode(n, "taches", 26.0, (.80, .775, .74), None, .0, .60, ton=True)
        brode(n, "entailles", 9.0, (.300, .285, .270), None, .5, .30)
    brode("bleu", "taches", 34.0, (.50, .56, .70), None, .0, .85, ton=True)
    brode("bleu", "sergé", 2.6, (.014, .050, .160), None, .0, .45)
    brode("bleu", "taches", 26.0, (.300, .230, .160), (.0, 14.0), .0, .40, 12.0)
    brode("bleu2", "taches", 20.0, (.55, .60, .72), None, .0, .8, ton=True)
    brode("banniere", "taches", 26.0, (.50, .56, .70), None, .0, .8, ton=True)
    brode("banniere", "chevrons", 5.0, (.900, .720, .350), (1.0, 5.4), .0, .9, .2)
    brode("creme", "taches", 18.0, (.58, .53, .48), None, .0, .7, ton=True)
    brode("creme", "sergé", 5.5, (.300, .250, .180), None, .0, .55)
    brode("creme2", "taches", 18.0, (.55, .50, .46), None, .0, .7, ton=True)
    brode("cuirb", "taches", 12.0, (.55, .50, .46), None, .0, .8, ton=True)
    for n, c in (("laiton", (.76, .56, .24)), ("or_p", (.90, .74, .38)), ("blanc", (.80, .78, .73)), ("plastron", (.80, .78, .73)), ("dossiere", (.80, .78, .73)), ("acier", (.55, .56, .58)), ("acier_n", (.27, .28, .31)), ("sol_l", (1, .90, .55)), ("boisc", (.40, .26, .15))):
        M[n].diffuse_color = (*c, 1)


def cabosse(q, n=5, seed=1, r=(2.2, 4.2), prof=(.5, 1.2), centre=(0, -1, 0)):
    """Coups recus : creux ronds enfonces vers l'axe du corps."""
    g = np.random.default_rng(seed)
    V = getV(q)
    N = getN(q)
    c = np.asarray(centre, float)
    out = (N * ((V - c) * (1, 1, 0))).sum(1) > 0
    i = g.choice(np.flatnonzero(out), n)
    W = V.copy()
    for k in i:
        rr, p = g.uniform(*r), g.uniform(*prof)
        d = np.linalg.norm(V - V[k], axis=1)
        W -= N[k] * (p * np.exp(-(d / rr * 1.3) ** 2) - .25 * p * np.exp(-((d / rr - 1.25) / .3) ** 2))[:, None]
    setV(q, W)
    return q


# ------------------------------------------------------------------ La masse-soleil
def masse():
    """Masse-soleil a long manche : un disque d'or pale au coeur allume, seize rayons forges, dont un casse et un refait."""
    L, g = [], np.random.default_rng(89)
    F = lambda *d: vers_arme(AXE(), d)
    e = F(1, 0, 0) * (1, 1, 0)
    e = e / np.linalg.norm(e)
    f = np.cross((0, 0, 1), e)
    f = f if f @ F(0, -1, 0) > 0 else -f                                             # f = vers celui qui regarde
    W = lambda x, z, y=0.0: e * x + f * y + A3(0, 0, z)
    P = [(0, 0, -74), (.3, -.2, -48), (-.3, .2, -20), (0, 0, 0), (.3, .2, 30), (0, 0, 56)]
    L.append(tailler(poutre(P, [1.9, 2.0, 1.95, 2.0, 2.05, 2.2], [1.9, 2.0, 1.95, 2.0, 2.05, 2.2], "boisc", (1, 0, 0), 2.0, 8, 22, 20), 3.4, .4, 16, 5))
    poignee(L, -13, 13, 2.2, "bleu2", "fil", 1.9, 1.05)
    bagues(L, [(-15, 1.4, 3.1), (15, 1.4, 3.1), (-58, 1.2, 2.8), (36, 1.1, 2.9)], "laiton", seg=10)
    L.append(tailler(net(lathe([(.1, -88), (1.4, -86.5), (3.4, -83), (3.8, -79.5), (2.6, -76.5), (3.1, -75), (2.4, -72.5), (2.0, -71)], 10, M["acier"], "talon"), 20), 3.0, .4, 14))
    for s in (1, -1):                                                                # langues d'acier qui serrent le bois
        L.append(tailler(poutre([W(0, 38, s * 2.0), W(0, 48, s * 2.4), W(0, 60, s * 3.0)], [1.5, 1.9, 2.6], [.5, .5, .6], "acier", tuple(f * s), 4, 8, 6, 20), 3, .4))
        for z in (41, 47, 53):
            L.append(net(H.blob(tuple(W(0, z, s * (2.8 + .05 * (z - 41)))), (.6, .6, .6), "laiton", sub=1), 18))
    L.append(net(lathe([(2.2, 54), (3.6, 55.5), (4.4, 58), (3.4, 60.5), (3.8, 62), (3.0, 64)], 12, M["or_p"], "col"), 22))
    # Le soleil
    c = W(0, 79)
    a = np.linspace(0, TAU, 33)
    disque = lambda r, y: np.array([c + e * math.cos(x) * r + A3(0, 0, 1) * math.sin(x) * r + f * y for x in a])
    for s in (1, -1):
        prof = [(12.2, .4), (11.6, 1.9), (10.2, 2.3), (9.4, 1.5), (8.4, 1.6), (7.6, 2.9)]
        G = np.array([disque(r, y * s)[:-1] for r, y in prof])
        V = G.reshape(-1, 3)
        m = 32
        Fc = [(i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k) for i in range(len(prof) - 1) for k in range(m)]
        q = mesh("disque", V, Fc, M["or_p"])
        if getN(q)[2 * m] @ (f * s) < 0:
            q.data.flip_normals()
        L.append(net(q, 24))
        L += [net(q, 40) for q in cabochon(tuple(c + f * s * 1.4), 7.6, 7.6, "sol_l", None, tuple(f * s), 3.4, 20)]
        for i in range(8):                                                          # griffes qui tiennent le coeur
            x = i * TAU / 8 + .39
            d = e * math.cos(x) + A3(0, 0, 1) * math.sin(x)
            L.append(net(tube([c + d * 10.0 + f * s * 1.8, c + d * 8.0 + f * s * 3.4, c + d * 5.2 + f * s * 4.4], [1.1, .95, .30], 5, M["or_p"]), 22))
    L.append(net(tube(disque(12.0, 0), 1.0, 6, M["laiton"]), 26))
    for i in range(16):
        x = i * TAU / 16 + PI / 2
        d, w = e * math.cos(x) + A3(0, 0, 1) * math.sin(x), -e * math.sin(x) + A3(0, 0, 1) * math.cos(x)
        if i == 8:                                                                  # la place du manche
            continue
        l = 13.5 if i % 2 == 0 else 9.5
        if i == 3:
            l = 4.5                                                                 # rayon casse
        m_ = "acier" if i == 13 else "or_p"                                         # rayon refait, en acier
        if i % 2 == 0:
            P_, wd = [c + d * 11.4, c + d * (12.0 + l * .45), c + d * (11.6 + l)], [2.3, 2.0, .12]
        else:
            P_, wd = [c + d * 11.4, c + d * (12 + l * .35) + w * 1.1, c + d * (12 + l * .7) - w * .6, c + d * (11.8 + l) + w * .9], [2.0, 1.9, 1.2, .10]
        if i == 3:
            wd = [2.0, 1.9, 1.7, 1.2]
        L.append(tailler(poutre(P_, wd, [1.7 * v / max(wd) + .12 for v in wd], m_, tuple(f), 1.25, 8, 8, 16), 3.6, .5, 13, i))
    # Ruban d'ecuyer noue sous le soleil, un second bout deja decolore
    p = W(0, 57, 2.0)
    for s, l, m_, sd in ((1, 25, "bleu", 1), (-1, 18, "creme", 3)):
        L.append(ruban([p, p + F(s * .25, -.35, -.1) * 4, p + F(s * .45, -.30, -.9) * l * .45, p + F(s * .30, -.25, -1) * l * .75, p + F(s * .5, -.2, -1.0) * l], 1.9, m_, "fil", tuple(e), "hand_r", 0, .35, .3, 18, [.5, .9, 1, 1.1], vrille=[0, .5 * s, -.4 * s, .5 * s]))
    L.append(net(H.blob(tuple(p + f * .8), (1.9, 1.6, 1.6), "bleu", sub=2), 30))
    return L


arme_seule = masse


# ------------------------------------------------------------------ La tete
def tete_(k):
    sk = np.array(TEINT)
    v, T = tete4(k, TEINT, dict(menton=(0, -.75, -.15), menton2=(.75, -.60, -.10), angle=(.70, .10, -.10), joue=(.25, -.15, .05), pommette=(.20, -.35, .10), nez=(-.05, -.55, .15), base_nez=(0, -.20, .10), aile=(-.05, -.10, .05), racine=(.0, -.65, .0), arcade=(.10, -.35, -.10), front=(0, -.10, .15), tempe=(.05, 0, 0), bouche=(.20, -.15, .0), levre=(0, -.35, .0), coin_ext=(.10, .0, -.05), coin_int=(0, 0, 0), haut=(0, 0, .25), cote=(.05, 0, 0), nuque=(0, .2, 0)), 11600, 1.0,
                 iris=(.080, .200, .330), sourcil=(.055, .025, .012), levres=(.520, .215, .175), fronce=.06, epais=1.55, cils=False, taches=10, regard=(.0, .04), retouche=sourire(.60, .10), barbe=.16, poil=(.120, .060, .035),
                 sourcils=[(1.4, 2.35), (2.7, 2.85), (4.2, 3.00), (5.6, 2.65), (6.7, 1.90)],
                 marques=[([(3.6, 3.9), (4.3, 2.7), (4.7, 1.6)], [.04, .13, .04], tuple(sk * (1.20, .80, .76)), .75, False), ([(-4.8, -3.6), (-3.6, -4.2), (-2.7, -5.2)], [.02, .10, .02], tuple(sk * (1.05, .58, .52)), .75, False), ([(4.6, -2.7), (5.6, -2.5)], [.5, .7], tuple(sk * (1.12, .72, .66)), .5, True), ([(-1.0, -1.8), (.9, -1.6)], [.45, .5], tuple(sk * (1.10, .74, .68)), .45, False),
                          ([(-5.9, -.4), (-4.4, -1.6)], [.35, .8], (.30, .26, .24), .30, False)])
    cap = v.nu - .4
    T.append(tag(tailler(crane_cheveux(v, CHAT * 1.3, 7.2, 2.6, -8.0, .30, 0, 6.0, faces=1500, gonfle=.7, pointe_=.3), 2.2, .6), "head"))
    g = np.random.default_rng(27)
    # Boucles moyennes, en bataille : chaque meche est plate, large, et s'enroule sur elle-meme en virgule
    def virgule(p, u, f, l, K, w, h, c0, c1, creux=9.0):
        t = np.linspace(0, 1, 9)
        cote = np.cross(u, f)
        a = K * t ** 1.7                                                             # l'enroulement se resserre : une vraie boucle
        X = np.cumsum(np.cos(a)[:, None] * f + np.sin(a)[:, None] * cote, 0) * l / 9
        X = p + X + u * (h * np.interp(t, [0, .3, .7, 1], [-.1, .75, 1.15, .95]) - (X ** 2).sum(1) / (2 * creux))[:, None]
        return tag(meche4(X, w, c0, c1, 9, (.75, 1.0, 1.0, .80, .35), dehors=tuple(u), ep=.85, vrille=g.uniform(-.25, .25)), "head")
    n = 900
    i = np.arange(n) + .5
    z, a = 1 - 1.45 * i / n, i * 2.39996
    N = np.stack([np.cos(a) * np.sqrt(np.clip(1 - z * z, 0, 1)), np.sin(a) * np.sqrt(np.clip(1 - z * z, 0, 1)), z], 1)
    R = rayons(v, cap, CT, N, 0, 22)
    P = CT + N * R[:, None]
    ok = lisiere(7.0, 3.0, -8.4, .3, .3)(P - E0)
    C = np.zeros((0, 3))
    nb = 0
    for p, u in zip(P[ok], N[ok]):
        if len(C) and np.min(((C - p) ** 2).sum(1)) < 1.78 ** 2:
            continue
        C = np.vstack([C, p])
        q = p - E0
        flux = A3(q[0] * .10 + g.normal(0, .45), (-.55 if q[1] < 2 else .35) + g.normal(0, .35), -.15 if q[2] > 5 else -1.0)
        epi = abs(q[1] - 2) < 4.5 and q[2] > 4                                      # l'epi du sommet : ca pousse dans tous les sens
        if epi:
            flux = g.normal(size=3)
        flux = unit(flux - u * (flux @ u))
        T.append(virgule(p, u, flux, g.uniform(7.0, 9.4), g.choice((-1, 1)) * g.uniform(5.0, 7.4), g.uniform(.62, .84), g.uniform(.6, 1.9), CHAT * g.uniform(.8, 1.5), CHATC * g.uniform(.65, 1.2)))
        nb += 1
    for x, z_, l, K in ((-4.6, 6.9, 7.0, 5.0), (-2.3, 7.5, 8.2, 5.8), (.2, 7.7, 7.0, -5.0), (2.3, 7.6, 8.4, -6.0), (4.8, 6.9, 7.2, -5.2), (-.9, 8.3, 6.4, 6.0)):       # meches sur le front
        p = v.onto(v.nu, [tuple(E0 + A3(x, 0, z_))], (0, -1, 0), .7)[0]
        T.append(virgule(p, unit(A3(x * .06, -1, .35)), unit(A3(x * .05, -.25, -1)), l, K, .72, .9, CHAT * 1.3, CHATC, 14.0))
    log("tete %d boucles" % nb)
    return v, T


# ------------------------------------------------------------------ Le corps
def champion89():
    reset()
    rig("Manny")
    axes_main()
    matieres_()
    bd.PLANS.clear()
    o = []
    k = Chair(o, "homme", {"chest": 1.10, "clav": 1.06, "spine": 1.06, "pelvis": 1.06, "neck": 1.04, "upper": 1.10, "fore": 1.08, "mi": 1.04, "hand": 1.04, "thigh": 1.08, "shin": 1.06})
    carrure(k, 3.6, 1.04)
    v, T = tete_(k)
    tv, D = k.vt, k.T
    torse(o, k, tv, D)
    bassin_(o, k, tv, D)
    bras_(o, k)
    jambes_(o, k)
    manteau(o, k, tv, D)
    etendard(o, k)
    o += pour_arme(incline(masse(), AXE()))
    leger(o, ("cuirn",), .45, 3000)
    leger(o, ("plastron", "dossiere"), .55, 1200)
    leger(o, ("sombre",), .5, 1200)
    for q in o + T:
        if q.name.startswith("cou"):
            apply_mod(q, "DECIMATE", ratio=.40)
    log("corps")
    return o, T


def plate_(k, D, a0, a1, zt, zb, off, mat, trim, m=29, n=12, arete=0.0, bombe=0.0, ep=.9, bord=.9, cotes=(1, 1, 1, 1), t="chest", fil=(1.0, .35), c0=0.0, lisse=2.4):
    """Tole qui epouse le buste : arete au milieu, bombe de poitrine ; bords en angle libre."""
    u, w = np.linspace(0, 1, m)[None], np.linspace(0, 1, n)[:, None]
    th = a0 + (a1 - a0) * u
    top, bot = (f(th) if callable(f) else f + 0 * th for f in (zt, zb))
    Z = top + (bot - top) * w
    G = enroule(k.vt, D, (0, -1, 70), (0, -1, 170), th + 0 * w, (Z - 70) / 100, off, 36, lisse)
    b = arete * np.exp(-((th - c0) / .16) ** 2) * np.sin(PI * np.clip(w * .9 + .08, 0, 1)) + bombe * np.exp(-((Z - 124) / 11.0) ** 2) * np.clip(np.cos((th - c0) * .9), 0, 1) ** .7
    G = G + np.stack([np.sin(th) * b, -np.cos(th) * b, 0 * b], 2)
    q = coque(G, mat, trim, (0, -1, float(Z.mean())), ep, bord, .30, .18, -.5, m - 1, n - 1, False, cotes, True, fil=fil, angle=22)
    return fixe(tag(q, t)), G


def torse(o, k, tv, D):
    """Plastron peint d'un soleil presque efface, ventre en deux lames, dossiere rapiecee, gorgerin ; gambison creme dessous."""
    q, _ = tronc(k, D, -PI, PI, lambda a: 146.0 + 0 * a, lambda a: 98.0 + 0 * a, "creme2", None, 1.0, 0, 41, 10, (0, 0, 0, 0), .5, .6, None, "auto")
    o.append(q)
    zt = lambda a: 146.0 - 2.2 * np.exp(-(a / .55) ** 2) - 15.0 * sstep(.72, 1.42, np.abs(a))
    q, G = plate_(k, D, -1.46, 1.46, zt, lambda a: 114.5 - 4.0 * np.exp(-(a / .5) ** 2), 2.6, "plastron", "laiton", 33, 13, 1.5, 1.3)
    o.append(cabosse(q, 6, 11))
    centre_sur("plastron", "soleil_p", G, .50, .47, 31.0, (.700, .360, .035), force=.96)
    q, G1 = plate_(k, D, -1.42, 1.42, lambda a: 118.0 + 2.0 * np.exp(-(a / .45) ** 2), lambda a: 106.5 - 2.5 * np.exp(-(a / .4) ** 2), 1.9, "blanc", "acier", 23, 6, 1.0, 0, .8, .7, fil=None, t="belly")
    o.append(cabosse(q, 3, 4))
    q, G2 = plate_(k, D, PI - 1.52, PI + 1.52, lambda a: 145.5 - 14.0 * sstep(.80, 1.50, np.abs(a - PI)), 106.0, 2.2, "dossiere", "laiton", 31, 12, -.5, 0, c0=PI)
    o.append(cabosse(q, 5, 7))
    for u0, v0, w, h, t_ in ((.30, .34, 4.6, 3.6, .2), (.72, .66, 3.8, 4.4, -.25)):  # rapiecages rivetes
        L = cousu(G2, u0, v0, w, h, .9, "acier", None, "carre", t_, (0, -1, 125), 5, 6, .5, bas=-.3)
        o += tags(L, "chest")
        P = getV(L[0])
        c = P.mean(0)
        n = unit((c - (0, -1, c[2])) * (1, 1, 0))
        e = np.cross((0, 0, 1), n)
        for sx in (1, -1):
            for sz in (1, -1):
                o.append(tag(net(H.blob(tuple(c + e * sx * w * .72 + A3(0, 0, sz * h * .72) + n * 1.1), (.55, .55, .55), "acier_n", sub=1), 20), "chest"))
    # Sangles des flancs
    SP = surface(o[-1] if False else [q_ for q_ in o if q_.name.startswith("coque")][0])
    for s in (1, -1):
        for z in (111.0, 119.0, 126.0):
            P = [enroule(tv, D, (0, -1, 70), (0, -1, 170), np.array([[s * a]]), np.array([[(z + dz - 70) / 100]]), off, 24, 0)[0, 0] for a, dz, off in ((1.18, -.4, 4.0), (1.40, 0, 3.8), (1.62, .3, 3.0), (1.84, .2, 3.6))]
            o.append(ruban(P, 1.15, "cuirb", None, (0, 0, 1), "chest", 0, .5, .3, 12, dehors=(0, -1, z)))
            n = unit((P[1] - (0, -1, P[1][2])) * (1, 1, 0))
            o += tags(boucle4(P[1] + n * .7, n, np.cross((0, 0, 1), n), 1.5, 1.5, "laiton", .30), "chest")
    # Gorgerin en deux lames, encolure du gambison
    o.append(col_montant(143.8, 153.4, 17.6, 12.2, "blanc", "laiton", 2.0, 0, .92, .8, .7, "neck"))
    o.append(col_montant(151.0, 157.2, 11.0, 10.9, "creme", "filc", 1.8, .34, .98, .9, .5, "neck"))
    p = tv.onto(D, [(0, 0, 146.5)], (0, -1, 0), 5.0)[0]
    # Trou de carreau d'arbalete, bouche par une cheville : le premier coup qu'il a pris pour un autre
    c = bil(G, np.array(.70), np.array(.28))
    n = unit((c - (0, -1, c[2])) * (1, 1, 0))
    o += tags([net(H.blob(tuple(c + n * 1.2), (1.25, .8, 1.25), "acier_n", sub=2), 22), net(tube([c + n * 1.7 + A3(math.cos(a), 0, math.sin(a)) * 1.7 for a in np.linspace(0, TAU, 13)], .40, 5, M["acier"]), 24)], "chest")


def bassin_(o, k, tv, D):
    """Braconniere de quatre lames, tassettes, ceinturon d'ecuyer avec ses outils."""
    ond = lambda P: .22 * np.clip((100 - P[:, 2]) / 34, 0, 1) ** 1.4
    # Cotte de drap bleu sous les lames
    o.append(jupe([(15.8, 103), (18.8, 90), (23.0, 62)], 9, 1.7, "bleu2", "fil", ouvert=.55, centre=0, squash=.82, y=-1.0, seed=2, bord=.8, n=14, m=80, nu=66, nv=9, wave=.30, doublure="creme2", ourlet=lambda a: 1.0 * np.sin(a * 5)))
    for i in range(4):                                                              # lames de la braconniere
        z0 = 103.0 - 4.6 * i
        r0 = float(np.interp(z0, [84, 95, 104], [20.8, 19.4, 17.2]))
        TH = np.linspace(-PI, PI, 38, endpoint=False)[None]
        w = np.linspace(0, 1, 4)[:, None]
        r = r0 + 2.3 * w
        z = z0 - 6.4 * w - (1.6 * np.exp(-(TH / .35) ** 2)) * w
        G = np.stack([np.sin(TH) * r, -1.0 - np.cos(TH) * r * .87, np.broadcast_to(z, r.shape if r.shape[1] > 1 else (4, 38))], 2) if False else np.stack(np.broadcast_arrays(np.sin(TH) * r, -1.0 - np.cos(TH) * r * .84, z), 2)
        q = coque(G, "blanc", "acier" if i < 3 else "laiton", (0, -1, z0 - 3), .8, .6, .28, .16, -.5, 38, 4, True, (0, 1, 0, 0), True, angle=22)
        o.append(cabosse(tag(q, "pelvis" if i < 3 else "skirt", 0 if i < 3 else ond), 3, i + 20, (2, 3.4), (.25, .45)))
    q, _ = tronc(k, D, -PI, PI, 107.0, 101.0, "cuirb", "cuirn", 3.4, 0, 49, 4, (1, 1, 0, 0), .55, .9, (.8, .25), "pelvis")
    o.append(q)
    CE = surface(q)
    for s in (1, -1):                                                               # tassettes articulees, pendues par deux sangles
        a = s * .72
        n = A3(math.sin(a), -math.cos(a) * .87, 0)
        n = unit(n)
        e = np.cross((0, 0, 1), n)
        e = e if e[0] > 0 else -e
        for j_ in range(3):
            w_, zt_, h = 8.2 - .5 * j_, 88.0 - 8.4 * j_, 11.0
            u, w = np.meshgrid(np.linspace(-1, 1, 11), np.linspace(0, 1, 6))
            pt = 2.6 * (1 - np.abs(u) ** 1.4) * w if j_ == 2 else .8 * (1 - u ** 2) * w
            Z = zt_ - h * w - pt
            R = 22.4 + .7 * j_ + (88 - Z) * .075
            C = A3(0, -1.0, 0) + n * 0
            ang = a + u * w_ / R
            G = np.stack([np.sin(ang) * R, -1.0 - np.cos(ang) * R * .87, Z], 2) + n * (1.6 + 1.1 * np.exp(-(u / .22) ** 2)[..., None] - .8 * (u ** 2)[..., None])
            q = coque(G, "blanc", "laiton" if j_ == 2 else "acier", tuple(G.mean((0, 1)) - n * 20), .8, .65, .28, .16, -.5, 10, 6, False, (1, 1, 1, 1), True, angle=22)
            o.append(cabosse(tag(q, "skirt", ond), 1, 30 + j_ + s))
        for x in (-4.2, 4.2):
            p = CE(a + x / 24, 102.0, .6)
            b_ = CE(a + x / 26, 102.0, 4.4) * (1, 1, 0) + (0, 0, 84)
            b_ = A3(math.sin(a + x / 26) * 25.6, -1 - math.cos(a + x / 26) * 25.6 * .87, 84)
            o.append(ruban([p, (p + b_) / 2 + n * 2.2, b_ + n * .6], 1.2, "cuirb", None, tuple(e), "pelvis", 0, .5, .3, 9, dehors=(0, -1, 95)))
            o += tags(boucle4((p + b_) / 2 + n * 2.9, n, (0, 0, 1), 1.4, 1.5, "laiton", .30), "pelvis")
    c = CE(0, 104.0, 1.0)                                                           # boucle ronde : petit soleil
    L = [net(H.blob(tuple(c), (3.0, 1.0, 3.0), "or_p", sub=3), 26)]
    for i in range(12):
        x = i * TAU / 12
        L.append(net(pointe([c + A3(math.cos(x) * 3.0, 0, math.sin(x) * 3.0), c + A3(math.cos(x) * (5.0 if i % 2 else 5.8), .3, math.sin(x) * (5.0 if i % 2 else 5.8))], .85, .06, "or_p", 3, 4), 16))
    o += tags(L, "pelvis")
    # Outils d'ecuyer : etrille, burette d'huile, petit marteau a debosseler, chiffon ; bourse derriere
    a = 1.62
    p = CE(a, 98.0, 3.4)
    n = A3(math.sin(a), -math.cos(a), 0)
    e = np.cross((0, 0, 1), n)
    L = [tailler(poutre([p + (0, 0, 5), p - (0, 0, 9), p - (0, 0, 20) + e * 1.0], [.85, .75, .95], [.85, .75, .95], "boisc", tuple(n), 2.2, 8, 7, 20), 2.4, .4), tailler(poutre([p + (0, 0, 5.6) - e * 4.6, p + (0, 0, 5.6) + e * .5, p + (0, 0, 5.0) + e * 5.4], [1.9, 1.7, .5], [1.6, 1.6, .9], "acier", (0, 0, 1), 3, 8, 6, 20), 2.6, .5), net(tube([p + n * .2 + (0, 0, 2) + (n * math.cos(x) + e * math.sin(x)) * 2.0 for x in np.linspace(0, TAU, 13)], .55, 5, M["cuirn"]), 26)]
    o += tags(L, "pelvis")
    a = 2.15
    n = A3(math.sin(a), -math.cos(a), 0)
    p = CE(a, 95.0, 4.2)
    q = net(lathe([(.1, -5.5), (3.3, -5.2), (3.9, -3.0), (3.4, .6), (1.5, 2.6), (1.1, 5.2), (1.7, 5.8), (.1, 6.4)], 12, M["laiton"], "burette"), 24)
    setV(q, getV(q) + p)
    o += tags([q, net(tube([p + (0, 0, 2.0), CE(a, 103, 1.6)], .5, 5, M["cuirn"]), 26)], "pelvis")
    o += [q if "skin" in q.data.color_attributes else tag(q, "pelvis") for q in poche_(tuple(CE(-2.35, 96.0, 3.6)), 5.0, 3.0, 5.4, "cuirb", "cuirn", "laiton")]
    a = -1.55
    p = CE(a, 101, 1.4)
    n = A3(math.sin(a), -math.cos(a), 0)
    o.append(ruban([p + (0, 0, 2), p + n * 2.4 - (0, 0, 2), p + n * 2.2 - (0, 0, 11), p + n * 3.0 - (0, 0, 21)], 3.2, "creme", "filc", (0, 1, 0), "pelvis", .2, .4, .3, 14, [.55, .9, 1.1, 1.2], vrille=[0, .5, -.4, .3], dehors=(0, -1, 90)))


def bras_(o, k):
    """Manches de gambison piquees, spallieres et brassards blancs, cubitieres en eventail, gants de cuir et gantelets."""
    manche_(k, "creme", "lr", ((-.06, .12, .55, 1.0), (1.8, 1.8, 1.6, 1.3)), (-.06, 1.0), 7, None, 4, .8, ((.50, .10, 44, .8), (.95, .08, 44, .8)), dome=.60, m=36, n=18, nv=13)
    avant_(k, "creme", "lr", ((.10, .50, .85, 1.10), (1.3, 1.6, 1.6, 1.3)), (.10, 1.10), 6, None, fronce=((.95, .10, 44, .7),), plis=3, creux=.6)
    manche_(k, "bleu", "lr", ((.32, .50, .70, 1.0), (4.4, 4.7, 4.2, 3.4)), (.32, 1.0), 11, None, 5, 1.3, ((.40, .10, 30, .8),), cotes=(1, 0), dome=.50, m=32, n=13, nv=11, doublure="creme2")    # manches courtes du manteau
    q = canon(k.b, k.a, (.12, .40), ([.12, .40], [7.0, 7.2]), "blanc", 0, 0, 5, 20, .8, .65, 1.0, 0, "laiton", None, PI * .5, .5)
    k.membre(cabosse(q, 3, 3, (1.6, 2.6), (.4, .8), tuple((k.a + k.b) / 2)), "upperarm_l")
    q = canon(k.c, k.b, (.16, .82), ([.16, .5, .82], [5.6, 6.9, 7.4]), "blanc", 0, 0, 6, 21, .8, .65, 1.6, 0, "laiton", None, PI * .5, .6)
    k.membre(cabosse(q, 4, 9, (1.6, 2.8), (.4, .9), tuple((k.b + k.c) / 2)), "lowerarm_l")
    # Cubitiere : coque et aile
    d = unit(k.b - k.a)
    ex = unit(A3(.55, .75, .10))
    ex = unit(ex - d * (ex @ d))
    q = dome(k.b + ex * 1.2, ex, 6.6, lambda t: 1.18 + .16 * np.cos(t * 2), 0, 0, "blanc", "laiton", 20, 6, .8, .7, tuple(d), .95, .06, None)
    k.membre(q, "lowerarm_l")
    k.membre(net(H.blob(tuple(k.b + ex * 7.6), (1.0, 1.0, 1.0), "laiton", sub=2), 20), "lowerarm_l")
    # Mains : gant de cuir, manchette evasee, lames sur le dos de la main
    o.append(gant_(k, 1, "cuirb", .25, .40))
    o.append(gant_(k, -1, "cuirb", .25, .40))
    q = canon(k.c, k.b, (-.02, .24), ([-.02, .06, .24], [4.8, 5.0, 7.6]), "acier", 0, 0, 5, 20, .7, .6, 0, 0, "laiton", None)
    k.membre(q, "lowerarm_l")
    # Epaulieres : grande a gauche avec garde-cou, trois lames a droite
    f_, S, nn_ = epauliere_(k, "l", 5, 5.2, "blanc", "laiton", "blanc", 1.12, 7.6, -8.0, 1.8, 1.16, .9, .8, fil=(.8, .3))
    for i in range(5):
        for u_ in (.13, .87):
            p = f_(u_, -8.0 + i * 5.2 + 3.0, 2.2)
            k.membre(rivets([p], [p - (S - nn_ * 6)], .75, "acier_n")[0], "pad_l", "l")
    a = np.linspace(-1.05, 1.05, 15)                                                # garde-cou dresse, soleil grave
    w = np.linspace(0, 1, 6)[:, None]
    c = k.a + A3(-1.6, .5, 7.2)
    G = np.stack(np.broadcast_arrays(c[0] - 3.4 * np.cos(a)[None] * 1.0 + 1.8 * w, c[1] + 12.0 * np.sin(a)[None] * (1 - .06 * w), c[2] + 9.0 * w * np.cos(a * .95)[None] ** .5 - 2.6 * (1 - np.cos(a))[None]), 2)
    q = coque(G[::-1], "blanc", "laiton", tuple(c + A3(14, 0, 0)), .9, .8, .28, .16, -.4, 14, 6, False, (1, 0, 1, 1), True, angle=22)
    o.append(cabosse(tag(q, "pad_l"), 2, 8, (2, 3), (.5, .9), tuple(c + (12, 0, 0))))
    f_, S, nn_ = epauliere_(k, "r", 3, 5.6, "blanc", "laiton", "acier", 1.0, 7.2, -6.4, 1.8, 1.12, .9, .8, fil=None)
    for i in range(3):
        for u_ in (.14, .86):
            p = f_(u_, -6.4 + i * 5.6 + 3.2, 2.2)
            k.membre(rivets([p], [p - (S - nn_ * 6)], .75, "acier_n")[0], "pad_l", "r")


def jambes_(o, k):
    """Chausses matelassees, cuissots, genouilleres, greves blanches, solerets ; cuir derriere, boucles."""
    jambe_(k, "creme2", ((-.02, .12, .45, .80, 1.0), (1.2, 1.4, 1.2, 1.1, 1.0)), plis=4, creux=.7, fronce=((.06, .08, 45, .9), (.86, .10, 44, .8)))
    tibia_(k, "creme2", (.72, 1.04), ((.72, .86, 1.04), (.3, .6, 1.2)), ((.96, .06, 46, .5),), 4, .3)
    F = chausse(k, "cuirn", "sombre", 30, 1.0, 1.0)
    # Cuissot
    G = piece_jambe(k, k.L, 57, 82, -1.25, 1.75, "blanc", "laiton", 2.3, "lr", "thigh_l", 17, 9, .8, .7, "g", "h", .8)
    for q in o[-2:]:
        cabosse(q, 3, 5, (2, 3.4), (.4, .9), (getV(q)[:, 0].mean(), 4, 0))
    for z in (62, 76):                                                             # sangles derriere la cuisse
        piece_jambe(k, k.L, z - 1.2, z + 1.2, 1.6, TAU - 1.1, "cuirb", None, 2.0, "lr", "thigh_l", 12, 3, .5, .3, "g", "h")
    # Genouillere
    c = k.g + A3(.3, -1.5, .5)
    q = dome(c, (0, -1, .08), 8.0, lambda t: 1.08 + .12 * np.cos(t * 2 + PI), 0, 0, "blanc", "laiton", 20, 6, .85, .8, (0, 0, 1), .96, .06, None)
    k.membre(cabosse(q, 2, 6, (1.8, 2.6), (.4, .8), tuple(k.g + (0, 6, 0))), "calf_l")
    for i in range(7):                                                              # petit soleil forge sur le genou
        x = PI * (i / 6)
        d = A3(math.cos(x), 0, math.sin(x))
        k.membre(net(tube([c + d * 2.0 + (0, -8.9, .6), c + d * 3.6 + (0, -8.5, .6), c + d * 5.2 + (0, -7.7, .6)], [.62, .5, .06], 5, M["or_p"]), 22), "calf_l")
    k.membre(net(H.blob(tuple(c + (0, -8.7, .6)), (1.7, .9, 1.7), "or_p", sub=2), 24), "calf_l")
    q0 = len(o)
    jambiere(k, F, "blanc", "laiton", 10.5, 42, 1.9, 1.3, 1.3, 2.0, .75, fil=(.7, .3))
    for i, q in enumerate(o[q0:]):
        cabosse(q, 4, 12 + i, (1.8, 3.0), (.4, .9), (getV(q)[:, 0].mean(), 6, 0))
    for z0, z1 in ((13, 21), (22, 30), (31, 39)):
        piece_jambe(k, F, z0, z1, 2.05, TAU - 2.05, "cuirb", "cuirn", 1.0, "lr", "calf_l", 8, 4, .5, .35, bombe=.3)
    sangles_nettes(k, F, (17, 34), "cuirn", "laiton", 1.0)
    semelle(k, F, "sombre", 2.2)
    # Soleret : quatre lames sur le pied
    vj = k.vj
    for i, y in enumerate((-14.6, -10.6, -6.6, -2.6)):
        k.membre(net(plaque(vj, F, .25, 1.0 + .20 * i, np.maximum(np.maximum(y - 3.0 - vj.Y - .10 * vj.Z, vj.Y - y - 1.7 - .10 * vj.Z), 2.4 - vj.Z), "blanc" if i % 2 else "acier", 420, .3), 30), "foot_l")
    k.membre(net(plaque(vj, F, .1, .90, np.maximum(vj.Y + 15.6 + .30 * vj.Z, 1.4 - vj.Z), "blanc", 420, .3), 30), "foot_l")


def manteau(o, k, tv, D):
    """Manteau d'ecuyer sans manches, ouvert, trop grand : soleil brode dans le dos, bas crotte et dechire, chaine a l'encolure."""
    dc = dechire(24, 9, (.0, 3.4), 3)
    ouv = lambda w: 1.02 + .20 * np.clip(1 - w * 3, 0, 1) + .10 * w
    q, G = veste_(tv, D, "bleu", "fil", "creme2", 144.6, 27.0, ouv, 5.2, lambda w: np.interp(w, [0, .22, .36, .50, 1], [.3, .9, 5.4, 9.4, 15.0]), 8, 2.1, lambda u: dc(u), n=30, m=96, bord=1.0, t="cape", ep=.65, fil=(1.3, .32), nu=66, nv=22, seed=5)
    etiquette(q, lambda P: (np.where(P[:, 2] > 104, H.ID["auto"], H.ID["skirt"]), .50 * np.clip((104 - P[:, 2]) / 76, 0, 1) ** 1.4))
    o.append(q)
    centre_sur("bleu", "soleil_b", G, .50, .36, 38.0, (.930, .740, .330), force=.92)
    w_ = lambda P: .50 * np.clip((104 - P[:, 2]) / 76, 0, 1) ** 1.4
    for u in (.24, .40, .60, .76):                                                  # coutures
        Q = np.array([bil(G, np.array(u), np.array(x)) for x in np.linspace(.03, .96, 26)])
        n = unit((Q - (0, -1, 0)) * (1, 1, 0))
        o.append(tag(net(tube(Q + n * .50, .26, 4, M["bleu2"]), 26), "cape", w_) if False else suit(net(tube(Q + n * .50, .26, 4, M["bleu2"]), 26), 104, 76, .50))
    for u0, v0, w, h, m_, t_ in ((.30, .74, 5.6, 5.0, "creme2", .16), (.68, .84, 4.8, 6.0, "bleu2", -.12), (.10, .60, 4.2, 4.6, "bleu2", .10)):
        o += [suit(x, 104, 76, .50) for x in cousu(G, u0, v0, w, h, .95, m_, None, "carre", t_, (0, -1, 80), 6, 7, .45, points="filc", sur=q, bas=-1.2)]
    # Col rabattu sur la nuque, revers
    R_, _ = revers(G, 6, "bleu2", "fil", 15, 1.25, 1.2, 1.0, .5, "creme2", t="auto")
    for q in R_:
        o.append(etiquette(q, lambda P: (np.where(P[:, 2] > 104, H.ID["auto"], H.ID["skirt"]), .50 * np.clip((104 - P[:, 2]) / 76, 0, 1) ** 1.4)))
    # Grand col rabattu dans le dos
    a_ = np.linspace(PI - 1.22, PI + 1.22, 25)[None]
    v_ = np.linspace(0, 1, 6)[:, None]
    rr = np.interp(v_, [0, .3, .7, 1], [15.0, 17.6, 20.6, 21.6])
    zz = np.interp(v_, [0, .3, .7, 1], [149.6, 148.6, 143.6, 138.4])
    C = np.stack(np.broadcast_arrays(np.sin(a_) * rr * 1.06, 1.6 - np.cos(a_) * rr * .92, zz - 1.8 * v_ * np.cos(a_ * 2 - TAU) ** 2), 2)
    C = repousse(k, C, np.array([3.0, 5.4, 7.0, 7.4, 7.4, 7.2])[:, None], 3, .7)
    o.append(tag(coque(C, "bleu2", "fil", (0, 0, 135), .65, .85, .26, .16, -.3, 26, 6, False, (0, 1, 1, 1), True, doublure="creme2", fil=(1.1, .3), angle=28), "auto"))
    # Chaine d'agrafe
    a, b = G[1, 0], G[1, -1]
    a, b = (a, b) if a[0] > b[0] else (b, a)
    m = tv.onto(D, [(0, 0, 141.0)], (0, -1, 0), 6.4)[0]
    for p in (a, b):
        n = unit((p - (0, -1, p[2])) * (1, 1, 0) + (0, -.5, 0))
        o += tags(cabochon(tuple(p + n * 1.8 + (0, 0, -.6)), 2.1, 2.1, "or_p", "laiton", tuple(n), .8, 12, .5), "chest")
    o += tags(chaine_([a + (-1.0, -2.4, -.8), m + (5, .5, .8), m, m + (-5, .5, .8), b + (1.0, -2.4, -.8)], 1.15, "or_p", .62, 5, 9), "chest")


def etendard(o, k):
    """Etendard court porte dans le dos : hampe dans un etui de cuir, flamme bleue a deux pointes, soleil neuf, celui qu'il a peint lui-meme."""
    L = []
    d = unit(A3(.17, .03, 1))
    b = A3(6.0, 25.5, 92.0)
    H_ = lambda s: b + d * s
    L.append(tailler(poutre([H_(-4), H_(38), H_(76), H_(109)], [1.35, 1.35, 1.25, 1.15], [1.35, 1.35, 1.25, 1.15], "boisc", (0, 1, 0), 2.0, 8, 14, 20), 3.4, .4))
    L.append(net(tube([H_(-7), H_(-5.5), H_(8), H_(20), H_(21.5)], [1.2, 2.4, 2.6, 2.9, 3.1], 11, M["cuirb"]), 26))
    for s in (-3, 7, 19.5):
        L.append(net(tube([H_(s - .8), H_(s + .8)], [3.2, 3.3], 11, M["laiton"]), 24))
    c = H_(109)                                                                    # fer : petit soleil perce d'une lance
    L += [net(lathe([(1.2, 0), (2.0, 1), (1.4, 2.6), (.1, 3.0)], 9, M["or_p"], "douille"), 22)]
    setV(L[-1], getV(L[-1]) + c - (0, 0, 1))
    c2 = c + d * 6.2
    a = np.linspace(0, TAU, 21)
    e = A3(1, 0, 0)
    L.append(net(tube([c2 + e * math.cos(x) * 3.6 + d * math.sin(x) * 3.6 for x in a], .75, 6, M["or_p"]), 26))
    for i in range(10):
        x = i * TAU / 10 + PI / 2
        u = e * math.cos(x) + d * math.sin(x)
        L.append(net(pointe([c2 + u * 3.8, c2 + u * (9.5 if i == 0 else 6.6)], .95, .06, "or_p", 4, 4), 16))
    # Traverse et flamme
    t = H_(100)
    ex = unit(A3(1, 0, -.05))
    L.append(tailler(poutre([t - ex * 4.0 - (0, 1.6, 0), t + ex * 27.0 - (0, 1.6, 0)], [1.0, .9], [1.0, .9], "boisc", (0, 1, 0), 2.0, 8, 6, 20), 3.0, .4))
    for x in (-4.6, 27.6):
        L.append(net(H.blob(tuple(t + ex * x - (0, 1.6, 0)), (1.5, 1.5, 1.5), "or_p", sub=2), 24))
    for s in (-1, 1):
        L.append(net(tube([t + (s * 1.7, 1.2, -1.5), t + (0, -2.8, 0), t + (-s * 1.7, 1.2, 1.5)], .42, 5, M["corde"]), 26))
    o += tags(L, "chest")
    larg, haut_ = 24.0, 46.0
    nu, nv = 17, 20
    u, w = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv))
    fend = 17.0 * np.abs(np.abs(u * 2 - 1) - 0) ** 1.0
    Z = -(haut_ * w - (17.0 - fend) * w ** 2.2) - 2.0
    X = 1.2 + larg * u + 1.4 * np.sin(w * 4.2) * w
    Y = -1.6 + 1.7 * pli(u * TAU * 1.35 + 1.5 * w + .6) * (.25 + w) + 5.0 * w ** 1.6
    G = t + ex * X[..., None] + A3(0, 1, 0) * Y[..., None] + A3(0, 0, 1) * Z[..., None]
    on = lambda P: .55 * np.clip((t[2] - P[:, 2]) / 55, 0, 1) ** 1.3
    q = tag(coque(G, "banniere", "fil", tuple(G.mean((0, 1)) - (0, 40, 0)), .45, .8, .2, .14, 0, nu + 2, nv - 3, False, (0, 1, 1, 1), True, doublure="banniere", fil=(1.2, .30), angle=30), "chest", on)
    o.append(q)
    centre_sur("banniere", "soleil_b", G, .5, .40, 21.0, (.960, .800, .400), force=.95)
    for x in np.linspace(.06, .94, 6):                                              # anneaux de corde
        p = t + ex * (1.2 + larg * x) + (0, -1.6, 0)
        o.append(tag(net(tube([p + A3(0, math.cos(y) * 1.5, -.9 + math.sin(y) * 2.0) for y in np.linspace(0, TAU, 11)], .34, 4, M["corde"]), 30), "chest"))
    # Sangles qui portent l'etui
    for z, s in ((104, 1), (98, 1)):
        p = H_((z - 92) / d[2])
        o.append(ruban([p + (-3.4, .2, 0), p + (0, 3.6, 0), p + (3.4, .2, 0)], 1.2, "cuirn", None, (0, 0, 1), "chest", 0, .5, .3, 9, dehors=(p[0], p[1] - 10, z)))


if __name__ == "__main__":
    recule(1.20, 14)
    principal2(globals())
