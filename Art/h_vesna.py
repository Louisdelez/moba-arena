"""Vesna, la Double Aurore : tireuse des postes-frontieres de Skarn, un oeil bleu un oeil dore, deux pistolets d'argent, le froid et le chaud (voir CHAMPIONS_60.md, 47).

Lancer : pool.ps1 'h_vesna:croquis47' | 'h_vesna:champion47' | 'h_vesna:arme47'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from lot40 import *
from h_hilda import cristal_
from h_tomoe import poing_g

brancher(sys.modules[__name__])
_coque = bd._coque

SQUELETTE = "Quinn"
TEINT = (.760, .565, .500)
BLOND, BLONDC = A3(.255, .205, .150), A3(.760, .680, .540)
AURORE = (1.0, .50, .72)
GIVRE = ((.260, .150, .300), (.700, .560, .860), (.960, .930, 1.0))


def aurore_(res=768):
    """Motif : un rideau d'aurore boreale, rayons serres qui montent d'une vague."""
    x, y, aa = toile_(res)
    g = np.random.default_rng(3)
    A = np.zeros_like(x)
    for k, (b, h, f) in enumerate(((.10, .62, 1), (.24, .70, 2))):
        base = b + .055 * np.sin(TAU * x * f + k * 2.0) + .030 * np.sin(TAU * x * 3 + k)
        ray = .5 + .5 * np.sin(TAU * (x * 17 + .8 * np.sin(TAU * x * 2 + k)))
        ha = h * (.55 + .30 * np.sin(TAU * x * 5 + k * 1.7) * .5 + .30 * np.sin(TAU * x * 11 + k) * .5)
        t = np.clip((y - base) / np.maximum(ha, .05), 0, 1)
        A = np.maximum(A, (y > base) * (1 - t) ** 1.5 * (.35 + .65 * ray ** 2) * (1 - .25 * k))
        A = np.maximum(A, np.clip(.5 - (np.abs(y - base) - .007) / aa, 0, 1))
    for _ in range(26):                                                            # etoiles
        a, b, r = g.uniform(0, 1), g.uniform(.55, .97), g.uniform(.004, .010)
        A = np.maximum(A, np.clip(.5 - (np.abs(x - a) + np.abs(y - b) - r) / aa, 0, 1))
    motif("aurore", A.astype(np.float32))


def matieres_():
    matieres()
    acier_("argent_m", (.340, .345, .395), rough=.24, lo=.36, hi=1.95, edge=2.1, bump=.06, scale=.05)
    acier_("argent_f", (.165, .165, .190), rough=.34, lo=.50, hi=1.9)
    acier_("argent_r", (.480, .205, .190), rough=.28, lo=.42, hi=1.85)
    braise_("lueur_r", (1.0, .170, .420))
    braise_("lueur_v", (.460, .250, 1.0))
    braise_("lueur_o", (1.0, .330, .160))
    for n, c in (("argent_m", (.70, .70, .74)), ("argent_f", (.29, .29, .33)), ("argent_r", (.74, .47, .45)), ("lueur_r", (1, .50, .72)), ("lueur_v", (.90, .82, 1)), ("lueur_o", (1, .66, .52))):
        M[n].diffuse_color = (*c, 1)
    if "cuir_n" not in M:
        mk("cuir_n", (.060, .042, .042), .46, .0, lo=.5, hi=1.9, edge=1.7, scale=.07, ao=6, bump=.1, cavity=.9)
    if "ivoire" not in M:
        mk("ivoire", (.560, .500, .440), .36, .0, lo=.5, hi=1.5, edge=1.3, scale=.05, ao=5, bump=.05, cavity=.9)


# ------------------------------------------------------------------ Les armes
def pistolet(chaud):
    """Pistolet long a deux canons superposes. Canon vers -Y, crosse le long de Z. Le froid porte des cristaux, le chaud un manchon ajoure."""
    L = []
    z = 12.8
    coeur, clair = ("lueur_r", "lueur_o") if chaud else ("lueur_r", "lueur_v")
    ar = "argent_r" if chaud else "argent_m"
    L.append(net(tube([(0, -1, z), (0, -14, z), (0, -38, z)], [2.0, 1.75, 1.35], 8, M["argent_m"]), 14))
    L.append(bague_((0, -37.2, z), [(1.0, 0), (1.9, 0), (2.5, 1.2), (2.2, 2.6), (1.2, 3.0), (1.0, 0)], ar, 12, (0, -1, 0), 18))
    L.append(net(H.blob((0, -39.2, z), (1.1, .8, 1.1), clair, sub=2), 0))
    L.append(net(tube([(0, -6, 9.5), (0, -25, 9.9), (0, -28, 9.9)], [1.25, 1.10, .5], 8, M["argent_f"]), 14))
    L.append(poutre([(0, 1, z + 2.1), (0, -36, z + 1.65)], [.50], [.42], "argent_f", (0, 0, 1), 4, 8, 6, 20))
    for y in (-12.5, -26.0):
        L.append(poutre([(0, y + .9, 11.4), (0, y - .9, 11.4)], [2.15], [3.6], ar, (0, 0, 1), 3, 14, 4, 20))
    # Carcasse gravee, platine, coeur visible des deux cotes
    L += tranche([(0, 7.2, 11.2), (0, 1, 11.8), (0, -6, 11.7), (0, -13.5, 11.5)], [(0, .8), (.25, 3.1), (.7, 3.1), (1, 1.3)], [(0, .8), (.25, 3.4), (.7, 3.0), (1, 1.6)], [(0, 1.2), (.3, 2.5), (.8, 2.3), (1, 1.6)], [(-1, .3, "argent_m"), (-.72, 1, "argent_f"), (.72, 1, "argent_m"), (1, .3, None)], 20, angle=18)
    for s in (1, -1):
        L += [net(q, 16) for q in cabochon((s * 2.35, -.6, 11.8), 2.15, 2.15, coeur, "argent_m", (s, 0, 0), .8, 16, .55)]
        for a in range(6):
            q = a * TAU / 6 + (.3 if chaud else 0)
            L.append(net(tube([(s * 3.05, -.6 + math.cos(q) * .5, 11.8 + math.sin(q) * .5), (s * 2.8, -.6 + math.cos(q) * 2.0, 11.8 + math.sin(q) * 2.0)], [.20, .12], 4, M["argent_m"]), 0))
        t = np.linspace(0, 1, 18)
        L.append(net(tube(np.stack([np.full(18, s * 2.45), -4.2 - 8.0 * t, 11.6 + 1.3 * np.sin(t * PI * 2.6) * (1 - .6 * t)], 1), np.interp(t, [0, .15, .8, 1], [.04, .28, .22, .03]), 5, M[ar]), 24))
    # Chien, crosse, pontet
    L += tranche([(0, 5.4, 12.6), (0, 8.4, 15.0), (0, 8.6, 18.0), (0, 5.8, 19.6)], [(0, 1.1), (.5, .8), (1, .1)], [(0, 1.1), (.5, .9), (1, .1)], [(0, .9), (1, .35)], [(-1, .3, ar), (0, 1, ar), (1, .3, None)], 12, angle=20)
    L.append(poutre([(0, 1.6, 9.8), (0, 1.0, 4.5), (0, 1.3, -3.0), (0, 3.8, -10.5)], [1.55, 1.45, 1.6, 1.9], [2.6, 2.15, 2.3, 3.1], "cuir_n" if chaud else "ivoire", (0, 1, 0), 3, 12, 14, 24))
    L.append(poutre([(0, 4.3, 9.6), (0, 3.4, 4.5), (0, 3.8, -3.0), (0, 7.0, -10.5)], [.62], [.45], "argent_m", (0, 1, 0), 4, 8, 14, 22))
    for h in (7.6, -8.2):
        y = 1.1 if h > 0 else 2.7
        L.append(poutre([(0, y, h + .55), (0, y + (.2 if h < 0 else 0), h - .55)], [1.95 if h > 0 else 2.1], [2.75], "argent_m", (0, 1, 0), 3, 12, 3, 20))
    L += [net(q, 20) for q in (H.blob((0, 4.2, -11.4), (2.2, 3.4, 1.5), "argent_m", sub=2),)]
    L.append(net(pointe([(0, 3.4, -11.8), (0, 3.0, -13.6), (0, .8, -15.6)], 1.3, .05, ar, 7, 6, None, [.9, 1, .03]), 14))
    L.append(net(tube(spline([(0, -3.6, 8.9), (0, -7.4, 6.4), (0, -7.2, 2.6), (0, -3.0, .6), (0, -.6, .8)], 16), .52, 6, M["argent_m"]), 22))
    L.append(net(pointe([(0, -2.6, 8.8), (0, -4.0, 6.0), (0, -3.2, 4.0)], .55, .10, ar, 6, 5), 20))
    if chaud:                                                                      # manchon ajoure, braise dessous, soleil de visee
        L.append(net(tube([(0, -14.2, z), (0, -36, z)], [2.05, 1.65], 8, M["lueur_r"]), 14))
        for i in range(8):
            y = -14.6 - 2.72 * i
            r = 2.75 - .07 * i
            L.append(bague_((0, y, z), [(r - .9, -.62), (r, -.50), (r + .20, 0), (r, .50), (r - .9, .62), (r - .9, -.62)], "argent_r", 14, (0, -1, 0), 20))
        for a in (PI / 4, 3 * PI / 4, -PI / 4, -3 * PI / 4):
            L.append(net(tube([(math.cos(a) * 2.95, -13.6, z + math.sin(a) * 2.95), (math.cos(a) * 2.35, -36.2, z + math.sin(a) * 2.35)], .42, 5, M["argent_f"]), 24))
        L.append(anneau_((0, -31, z + 5.0), (1, 0, 0), (0, 0, 1), 1.35, .30, "argent_r", 17, 5))
        for i in range(8):
            a = i * TAU / 8
            d = A3(math.cos(a), 0, math.sin(a))
            L.append(net(pointe([A3(0, -31, z + 5.0) + d * 1.4, A3(0, -31, z + 5.0) + d * 2.1, A3(0, -31, z + 5.0) + d * (3.0 if i % 2 else 2.4)], .34, .03, "argent_r", 5, 4), 14))
        L.append(net(tube([(0, -31, z + 1.5), (0, -31, z + 3.7)], [.55, .32], 6, M["argent_f"]), 22))
        for i, (a, l) in enumerate(((.2, 6.5), (2.2, 5.0), (4.2, 5.8))):              # langues de feu a la bouche
            e = A3(math.cos(a), 0, math.sin(a))
            L.append(net(pointe([A3(0, -38.6, z) + e * 1.5, A3(0, -41.5, z + .4) + e * 2.3, A3(0, -39.0 - l, z + 1.6) + e * 1.2], .75, .03, "lueur_o", 7, 5, None, [.7, 1, .03]), 14))
    else:                                                                          # aiguilles de glace, flocon de visee
        g = np.random.default_rng(12)
        for i in range(17):
            a, y = i * 2.39996 + .4, -16.5 - 21.0 * (i / 16) ** .8
            e = A3(math.cos(a), 0, math.sin(a))
            if abs(e[0]) < .35 and e[2] > .8:
                e = unit(e + A3(.6, 0, 0))
            l = g.uniform(3.4, 7.2) * (1.15 if i > 9 else .85)
            p = A3(0, y, z) + e * 1.1
            d = unit(e * .85 + A3(0, -.75, 0) + g.normal(0, .12, 3))
            L.append(cristal_([p, p + d * l * .4, p + d * l], .55 + .11 * l, GIVRE, i, None, 5))
        for i in range(3):
            a = i * PI / 3
            d = A3(math.cos(a), 0, math.sin(a)) * 2.5
            c = A3(0, -31, z + 5.4)
            L.append(net(tube([c - d, c + d], .24, 4, M["argent_m"]), 0))
            for s in (1, -1):
                for b in (.6, -.6):
                    e = A3(math.cos(a + b), 0, math.sin(a + b)) * s
                    L.append(net(tube([c + d * s * .55, c + d * s * .55 + e * .95], .18, 4, M["argent_m"]), 0))
        L.append(net(tube([(0, -31, z + 1.5), (0, -31, z + 3.2)], [.55, .32], 6, M["argent_f"]), 22))
        for i in range(5):                                                         # givre sur la crosse
            L.append(cristal_([(0, 5.6 + .3 * i, 9.0 - 1.4 * i), (0, 7.0 + .3 * i, 9.6 - 1.4 * i), (0, 8.6 + .2 * i - .5 * i, 10.8 - 1.6 * i)], .62 - .06 * i, GIVRE, 30 + i, None, 5))
    for q in L:                                                                    # le haut de l'arme est plus fort que la crosse
        V = getV(q)
        k_ = 1 + .24 * sstep(7.5, 11.0, V[:, 2:3])
        setV(q, (V - (0, 0, 9.0)) * k_ + (0, 0, 9.0))
    # Dragonne
    L += chaine_([(0, 4.6, -12.2), (0, 7.4, -15.6), (0, 7.6, -20.0)], .52, "argent_m", .7, 4, 7)
    c = A3(0, 7.6, -22.4)
    for i in range(5 if chaud else 6):
        a = i * TAU / (5 if chaud else 6)
        d = A3(0, math.sin(a), math.cos(a))
        L.append(net(pointe([c, c + d * 1.0, c + d * 2.6], .75, .03, ar, 5, 4, ((1, 0, 0), .5), [.9, 1, .03]), 14))
    ruban_(L, (0, 7.4, -19.5), 15, 1.5, "rose_s" if "rose_s" in M else "bande", None, 4 + chaud, (.05, .5, -.9))
    return L


def retourne(q):
    """Main gauche : le repere de l'os est tourne d'un demi-tour autour de X."""
    setV(q, getV(q) * (1, -1, -1))
    return q


def paire():
    a, b = pistolet(False), pistolet(True)
    for q in b:
        setV(q, getV(q) + (0, 0, 46))
    return a + b


arme_seule = paire


def vues_arme(c, h):
    return [("a", 0, 4, 300, (900, 1000), (0, -16, 24)), ("b", 180, 4, 300, (900, 1000), (0, -16, 24)), ("c", -50, 14, 300, (900, 1000), (0, -16, 24))]


# ------------------------------------------------------------------ La tete
def tete(k):
    sk = A3(*TEINT)
    rs = tuple(np.minimum(sk * (1.28, .84, .84), 1))
    v, T = tete4(k, TEINT, dict(menton=(0, .20, .10), menton2=(-.60, -.05, .05), angle=(-.75, .10, .45), joue=(.20, -.55, .15), pommette=(.45, -.40, .20), tempe=(.05, 0, 0), nez=(0, .45, .60), base_nez=(0, .25, .40), aile=(-.14, .08, .25), racine=(.10, .55, -.15), bouche=(-.08, -.10, .15), levre=(0, -.62, .04), arcade=(0, .20, .05), coin_ext=(-.02, .05, -.12), front=(.10, -.15, -.35), oreille=(.35, 0, 0)), 13000, 1.02,
                 iris=(.120, .330, .560), iris_g=(.720, .400, .040), sourcil=(.190, .130, .085), levres=(.600, .170, .200), cils=True, fronce=.08, epais=1.15, fard=(.470, .230, .250), taches=60, regard=(.03, -.02),
                 sourcils=[(1.10, 2.05), (2.6, 2.75), (4.2, 3.05), (5.4, 2.75), (6.3, 2.05)],
                 marques=[([(4.4, -2.5), (4.9, -2.7), (5.6, -2.5)], [.55, .85, .30], rs, .30, True), ([(-1.0, -3.3), (1.0, -3.3)], [.45, .45], rs, .28, False),
                          ([(3.3, 3.75), (3.75, 2.9), (3.95, 2.1)], [.03, .11, .03], (.86, .62, .56), .95, False), ([(4.35, -1.2), (4.7, -2.3)], [.05, .02], (.86, .62, .56), .85, False), ([(1.75, -2.9), (2.45, -4.3)], [.02, .05], tuple(sk * .6), .35, True)])
    T += coupe_(v)
    log("tete")
    return v, T


def coupe_(v):
    """Cheveux courts tailles au couteau : tempe droite rasee, masse rabattue vers la gauche, nuque en pointes."""
    cap, C = v.nu - .8, E0 + CR
    r = np.random.default_rng(47)
    T = [tag(tailler(crane_cheveux(v, BLOND * .75, 7.0, 2.0, -7.2, .45, -2.6, 5.0, gonfle=.45, faces=4000, pointe_=.7), 2.2, .8), "head")]
    pe = lambda K, w, s, l0, l1, **kw: peignees(v, cap, K, BLOND * kw.pop("k", 1.0), BLONDC, w, s, l0=l0, l1=l1, **kw)
    K = []
    for i in range(13):                                                            # dessus : de la raie droite vers la gauche
        y = -.62 + .105 * i
        K.append([(-.42, y, .88), (.02, y - .06, 1.06), (.60, y - .12 + .02 * i, .84), (.98, y - .10 + .03 * i, .42), (1.05, y - .02 + .04 * i, .02 - .02 * i)])
    T += pe(K, 2.0, 1, .7, 2.3, larg=(.35, 1.0, 1.1, .85, .04), ep=.50, n=10)
    K = []
    for i in range(9):                                                             # dessous, plus court
        y = -.50 + .17 * i
        K.append([(.55, y, .80), (.92, y, .45), (1.02, y + .03, .05), (1.0, y + .06, -.22)])
    T += pe(K, 1.7, 2, .3, 1.4, larg=(.4, 1, 1, .8, .04), k=.85)
    # frange : balayee, quelques pointes devant le front
    for i, (x, dx, dz, w) in enumerate(((-2.4, 7.4, 3.0, 1.7), (-1.6, 8.6, 2.2, 1.6), (-2.8, 5.4, 3.9, 1.5), (-1.0, 8.8, .6, 1.4), (-3.2, 3.2, 4.6, 1.3), (-3.4, 1.0, 5.2, 1.1))):
        P = [e0(x, -4.2 + .3 * i, 10.0 - .15 * i), e0(x + dx * .30, -8.3 + .15 * i, 9.7), e0(x + dx * .68, -9.3 + .25 * i, 7.2), e0(x + dx * .98, -8.7 + .30 * i, 4.6 + dz * .25), e0(x + dx * 1.10, -8.5 + .32 * i, dz)]
        c = BLOND * r.uniform(.9, 1.3)
        T.append(tag(meche4(P, w, c, BLONDC * r.uniform(.9, 1.08), 12, (.4, 1.05, 1.0, .65, .03), dehors=(.25, -.9, .35), ep=.52, vrille=.25), "head"))
    for i, (y, l, w) in enumerate(((-4.6, -5.4, 1.35), (-3.6, -7.0, 1.5), (-2.4, -8.0, 1.45), (-1.0, -6.6, 1.3))):       # devant l oreille gauche : quelques meches longues
        P = [e0(6.4, y * .9, 8.2), e0(8.2, y - .4, 4.6), e0(8.7, y - .2, .4), e0(8.0, y - .9, l * .6), e0(7.3 + .15 * i, y - 1.6, l)]
        c = BLOND * r.uniform(.9, 1.25)
        T.append(tag(meche4(P, w, c, BLONDC * r.uniform(.9, 1.08), 12, (.4, 1.05, 1.0, .75, .04), dehors=(.9, -.3, .2), ep=.5, vrille=.3), "head"))
    K = []
    for i in range(13):                                                            # arriere et nuque, en ecailles
        x = -.90 + .15 * i
        K.append([(x * .55, .35, .98), (x * .95, .80, .62), (x * 1.10, 1.0, .12), (x * 1.0, .98, -.36), (x * 1.05, 1.02, -.62)])
    T += pe(K, 1.9, 3, .5, 1.9, larg=(.4, 1, 1.05, .8, .04), ep=.50)
    K = [[(x, .85, -.05), (x * .95, .98, -.42), (x * .85, 1.0, -.78)] for x in (-.66, -.42, -.18, .06, .30, .54, .76)]
    T += pe(K, 1.35, 4, .2, 1.7, larg=(.5, 1, .9, .6, .03), k=.8)
    K = []
    for i in range(8):                                                             # tempe droite : ras
        y = -.60 + .15 * i
        K.append([(-.55, y, .76), (-.86, y + .10, .46), (-1.0, y + .22, .10)])
    T += pe(K, 1.25, 5, -.05, .35, larg=(.5, 1, 1, .8, .10), ep=.30, k=.75)
    for i in range(5):                                                             # epis
        p = sur_crane(v, cap, [(-.15 + .16 * i, .30 + .08 * i, 1.0)] * 2, 1.5, 1.5, n=2)[0]
        T.append(tag(meche4([p, p + (.8, 1.0, 1.0), p + (2.4, 2.4, 1.2), p + (4.0, 3.4, .3)], 1.0, BLOND * 1.2, BLONDC, 8, (.6, 1, .8, .45, .03), dehors=(.3, .2, 1), ep=.55), "head"))
    for i in range(3):                                                             # anneaux a l'oreille droite
        q = e0(-8.0 - .1 * i, 1.6 + .5 * i, -3.1 + 1.5 * i)
        T.append(tag(anneau_(q - (0, 0, .7), (.4, 1, 0), (0, 0, 1), .72 - .12 * i, .17, "argent_m", 13, 4), "head"))
    return T


# ------------------------------------------------------------------ Le champion
def champion47():
    reset()
    rig("Quinn")
    aurore_()
    rayures("fines", ((.5, .10),))
    mats3(ardoise=S_((.108, .126, .160), lo=.55, hi=1.55), rose_s=S_((.720, .215, .350), lo=.50, hi=1.5), blanc=S_((.640, .600, .570), lo=.68, hi=1.28), pantal=S_((.060, .064, .084)), gilet=S_((.250, .110, .140)), cuir_n=CUIR_((.060, .042, .042)), cuir_b=CUIR_((.150, .092, .062)), botte=CUIR_((.075, .054, .050)), fil=S_((.620, .420, .420)), eclat=GLOW_((1, 1, 1)))
    matieres_()
    taches()
    brode("ardoise", "aurore", 34.0, (.900, .280, .460), (.9, 33.0), .0, 1.0, 6.0)
    brode("ardoise", "taches", 60.0, (.70, .66, .66), None, .0, .45, ton=True)
    brode("rose_s", "nuages", 11.0, (.920, .480, .540), None, .0, .55)
    brode("pantal", "fines", 2.6, (.115, .120, .150), None, .0, .8)
    brode("gilet", "ecailles", 3.4, (.480, .250, .270), None, .0, .8)
    M["crin"].diffuse_color = (.62, .50, .34, 1)
    bd.PLANS.clear()
    bd.PLANS.update(ardoise=6.5, gilet=5.0, pantal=6.0)
    o = []
    k = Chair(o, "femme", {"chest": .95, "clav": .98, "spine": .90, "pelvis": .96, "neck": 1.0, "upper": .95, "fore": .94, "mi": .95, "thigh": .96, "shin": .95})
    carrure(k, 3.2, 1.08)
    v, T = tete(k)
    tv, D = k.vt, k.T
    corsage(k, D, lambda a: 147.0 + 0 * a, lambda a: 90.0 + 0 * a, "gilet", "argent_m", .6, .5, 0, .2, None, .4, lisse=1.0)
    o += echarpe([(150.4, 8.6, 2.1, .9), (153.6, 7.6, 1.9, .5)], "blanc", 6)
    for i, (x1, l, w_) in enumerate(((-.8, 131.5, 2.9), (2.6, 136.5, 2.6))):          # cravate blanche : deux bouts plisses, un noeud
        q, _ = drape([(.6, -10.2, 150.8), (.7 + x1 * .3, -13.0 - .5 * i, 147.0), (.6 + x1 * .8, -15.2 - .6 * i, 141.0), (.6 + x1, -16.4 - .4 * i, l)], [1.2, w_ * .8, w_, w_ * 1.12], (0, 4, 138), "blanc", None, None, 3.5, 1.0, .4 + i * 2, .35, .4, 14, 21, "chest", (0, 0, 0, 0), 28, bombe=.02, ourlet=lambda u, i=i: 1.8 * u * (1 if i else -1) + .5 * np.sin(u * 14))
        o.append(q)
    o.append(tag(tailler(H.blob((.6, -11.4, 150.4), (2.3, 1.5, 1.7), "blanc", sub=3), 1.3, .7), "neck"))
    # Le manteau : croise sur la poitrine, bas coupe en jaquette, fente dans le dos
    zh, zb, ta = 149.5, 20.0, 101.0
    tr = lambda z: np.interp(z, [20, 50, 82, 96, 106, 128, 142, 150], [-.86, -.68, -.40, -.04, .20, .40, .20, -.10])
    tl = lambda z: np.interp(z, [20, 50, 82, 96, 106, 128, 142, 150], [.90, .72, .44, .10, .10, .18, .32, .40])
    ch = dechire(20, 9, (0, 1.4), 2)
    q, G = manteau(D, tv, zh, zb, tr, tl, "ardoise", "argent_m", "rose_s", 1.8, (9, 20), 7, 2.3, lambda u: 40 * np.exp(-(np.abs(u - .5) / .030) ** 1.6) + 5 * np.abs(np.cos(PI * u)) ** 2 + .5 * ch(u), seed=21, bord=.75, taille=ta, nu=96)
    o.append(q)
    n_, m_ = G.shape[:2]
    o += coutures(G, (24, 71), 3, n_ - 1, "argent_f", .30, ta, zb) + coutures(G, (46, 49), 3, 24, "argent_f", .26, ta, zb)
    # Deux rangs de boutons, brandebourgs
    for i in range(1, 16, 3):
        A = []
        for j_ in (3, 13):
            p, n = dessus(G, i, j_, 1.2)
            A.append((p, n))
            o += bouton(p, n, 1.05, "argent_m", "chest" if p[2] > 122 else "belly", "argent_f")
        (p, n), (p2, n2) = A
        for e in (.42, -.42):
            o.append(tag(net(tube(spline([p + (0, 0, e), (p + p2) / 2 + (n + n2) * .5 - (0, 0, .5 - e), p2 + (0, 0, e)], 7), .27, 5, M["rose_s"]), 24), "chest" if p[2] > 122 else "belly"))
    revers_rose(o, G)
    # Grand col releve, double de rose
    o.append(tag(col_montant(147.5, 159.6, 11.2, 14.6, "ardoise", "argent_m", 1.6, 1.20, h=lambda u: 3.2 * np.sin(PI * u) - 1.6 + .5 * np.sin(u * 17), doublure="rose_s", evase=1.35, bord=.6), "neck"))
    epaules_(o, k)
    bras_(o, k)
    ceintures_(o, tv, D, G, ta, zb)
    dos_(o, tv, D, G, ta, zb)
    jambes_(o, k)
    allege(o, ("botte", "cuir_n", "cuir_b", "sombre"), .55)
    allege(o, ("rose_s", "blanc", "pantal", "gilet"), .65)
    o += [to_hand(q, -1) for q in pistolet(False)] + [to_hand(retourne(q), 1) for q in pistolet(True)]
    log("corps")
    return o, T


def revers_rose(o, G):
    """Plastron rabattu : un seul grand revers rose, a droite, retenu par un bouton."""
    n = 11
    Q = G[1:1 + n, :10][:, ::-1]
    d = unit((Q - (0, -1, 0)) * (1, 1, 0))
    u, w = np.linspace(0, 1, 10)[None, :, None], np.linspace(0, 1, n)[:, None, None]
    a = 1.15 * np.sin(np.clip(w * .92 + .08, 0, 1) * PI) ** .55
    C = Q[:, -1:] + (Q - Q[:, -1:]) * a + d * (1.5 + 1.2 * np.sin(u * PI * .7))
    o.append(tag(coque(C, "rose_s", "argent_m", (0, -1, 130), .55, .6, .22, .14, -.4, 9, n, False, (0, 1, 1, 1), True, doublure="ardoise", angle=24), "chest"))


def epaules_(o, k):
    # Gauche : epaulette de fourrure blanche, plaque d'argent dessus
    ax = A3(0, 1.0, 146)
    P = [(7.5, 9.4, 148.0), (13.0, 9.4, 149.4), (19.0, 6.6, 149.6), (22.6, .6, 149.0), (20.6, -6.4, 147.4), (14.6, -9.8, 146.2), (8.6, -10.4, 145.6)]
    o += fourrure(P, lambda p: p - ax, lambda f: 6.8 + 2.0 * math.sin(f * PI), 6, 24, 1.75, (.330, .300, .330), (.930, .895, .900), 5, "pad_l", 3.6, gonfle=1.25)
    ce = A3(14.6, .2, 148.4)
    o += fourrure([ce + (A3(*p) - ce) * .50 + (0, 0, 1.6) for p in P], lambda p: p - ax + (0, 0, 3), 5.4, 4, 14, 1.75, (.330, .300, .330), (.930, .895, .900), 9, "pad_l", 2.6, gonfle=1.25)
    q = k.vb
    R_ = np.maximum(np.hypot((q.X - k.a[0] + .5) / 6.6, (q.Y - k.a[1]) / 5.4) * 6 - 6, k.a[2] + 1.5 - q.Z)
    k.membre(tailler(plaque(q, k.A, 4.6, 5.8, R_, "argent_m", 900, .4), 3.4, .7), "pad_l", "l")
    # Droite : epaulette d'officier a franges, aiguillettes jusqu'au plastron
    R_ = np.maximum(np.hypot((q.X - k.a[0] - 1.0) / 7.6, (q.Y - k.a[1]) / 6.0) * 6.6 - 6.6, k.a[2] - 1.0 - q.Z)
    k.membre(tailler(plaque(q, k.A, 2.2, 3.5, R_, "argent_f", 1100, .4), 3.6, .7), "pad_l", "r")
    a = np.linspace(-1.9, 1.9, 21)
    for i, t in enumerate(a):
        p = A3(k.a[0] + 1.6 + math.cos(t) * 8.4, k.a[1] + math.sin(t) * 7.0, k.a[2] + 3.4 - 1.2 * math.cos(t))
        e = A3(math.cos(t), math.sin(t), 0)
        k.membre(net(tube([p - e * 1.2 + (0, 0, .6), p + e * .5, p + e * 1.0 - (0, 0, 2.5), p + e * .8 - (0, 0, 5.6)], [.45, .55, .50, .32], 5, M["argent_m" if i % 3 else "rose_s"]), 24), "pad_l", "r")
    P = k.vb.onto(k.A, np.stack([k.a[0] + 1.0 + np.cos(a) * 7.4, k.a[1] + np.sin(a) * 5.9, 0 * a + k.a[2]], 1), (0, 0, 1), 3.7)
    k.membre(net(tube(flou(P, 1.0, 0), .62, 6, M["argent_m"]), 26), "pad_l", "r")
    for (x0, z0), (x1, z1), h in (((-14.5, 147.5), (-1.0, 138.5), 6.5), ((-15.5, 146.0), (-.6, 132.0), 7.5)):
        p, q_ = A3(x0, -8.6, z0), A3(x1, -18.4, z1)
        S = spline([p, p * .62 + q_ * .38 + (0, -5.6, -h), p * .28 + q_ * .72 + (0, -3.6, -h * .8), q_], 40)
        T_ = unit(np.gradient(S, axis=0))
        u = unit(np.cross(T_, (0, 1, .2)))
        w = np.cross(T_, u)
        t = np.linspace(0, 1, 40) * 30
        for b in (0, PI):
            o.append(tag(net(tube(S + (u * np.cos(t + b)[:, None] + w * np.sin(t + b)[:, None]) * .42, .40, 5, M["argent_m" if b else "rose_s"]), 26), "chest"))
    c = A3(-.8, -18.8, 133.0)
    for i in (0, 1):                                                               # ferrets
        o.append(tag(net(pointe([c + (i * 1.2, 0, 0), c + (i * 1.4, -.2, -3), c + (i * 1.6, 0, -8 - i)], .62, .08, "argent_m", 7, 6, None, [.7, 1, .1]), 16), "chest"))


def bras_(o, k):
    """Manches de manteau a large parement ; brassard de givre a droite, brassard de cuivre chaud a gauche."""
    manche_(k, "ardoise", "lr", ((-.06, .10, .55, 1.0), (2.2, 2.4, 2.1, 1.7)))
    avant_(k, "ardoise", "lr", ((.30, .60, 1.10), (2.2, 2.3, 2.0)), (.30, 1.10))
    k.membre(gaine(k.vb, k.A, k.c, k.b, (.34, .74), ([.34, .60, .74], [4.0, 3.2, 2.9]), "rose_s", "argent_m", 0, 0, (), 8, 38, .7, .7, (1, 1), dos=True, nv=6, far=20), "lowerarm_l")
    for i in range(3):
        p, n, _ = sur_bras(k, .44 + .10 * i, 2.3, 9.4 - .5 * i)
        k.membre(net(H.blob(tuple(p), (.75, .75, .75), "argent_m", sub=2), 22), "lowerarm_l")
    k.membre(gaine(k.vb, k.A, k.c, k.b, (-.03, .42), ([-.03, .20, .42], [.9, 1.3, 1.8]), "cuir_b", "argent_m", 0, 0, ((.05, .06, 60, .4),), 10, 34, .5, .45, (1, 1), dos=True, nv=8, far=18), "lowerarm_l")
    for t in (.10, .24):
        for c_ in "lr":
            menotte(k, c_, "cuir_n", "argent_m", t, .026, 1.9, .5, .22)
    d, f, l = repere(k.c, k.b)
    g = np.random.default_rng(9)
    for i in range(9):                                                             # a droite : la glace a pris sur le cuir
        p, n, _ = sur_bras(k, .06 + .035 * i, -.9 + .75 * math.sin(i * 1.9), 5.0)
        e = unit(n * .8 + d * .6 + g.normal(0, .15, 3))
        h = g.uniform(2.4, 5.0)
        k.membre(cristal_([p, p + e * h * .4, p + e * h], .85, GIVRE, 60 + i, None, 5), "lowerarm_l", "r")
    for i in range(5):                                                             # a gauche : ouies de cuivre rougies
        c = k.c + (k.b - k.c) * (.055 + .065 * i)
        P = [c + (f * math.cos(a) + l * math.sin(a)) * (5.8 + .16 * i) for a in np.linspace(-1.0, 1.0, 9)]
        k.membre(net(poutre(P, [.2, .6, .7, .6, .2], [.2, .45, .5, .45, .2], "lueur_r" if i % 2 else "argent_r", tuple(f), 4, 8, 9, 24), 24), "lowerarm_l", "l")
    o.append(gant_(k, -1, "cuir_b", .16, .5))
    q = poing_g(k, "cuir_n", None, .16)
    apply_mod(q, "DECIMATE", ratio=.75)
    o.append(tag(net(q, 26), "hand_l"))


def ceintures_(o, tv, D, G, ta, zb):
    """Ceinturon, sangle de hanche a deux etuis vides, bandouliere de fioles."""
    o.append(bague(tv, D, 102.0, 2.7, .5, 0, "cuir_n", "argent_m", 3.0, .8, t="belly", bord=.4))
    p = tv.onto(D, [(1.0, 0, 102)], (0, -1, 0), 4.6)[0]
    o += tags(boucle4(p, (0, -1, 0), (1, 0, 0), 3.0, 2.8, "argent_m", .5), "belly")
    o.append(bague(tv, D, 95.5, 1.7, 3.0, 2.4, "cuir_b", "argent_m", 4.0, .6, t="pelvis", bord=.3))
    for s, j_ in ((-1, 17), (1, -18)):                                             # etuis
        i = int(np.argmin(np.abs(G[:, j_, 2] - 88)))
        p, n = dessus(G, i, j_, 1.6)
        q, n2 = dessus(G, min(i + 9, len(G) - 1), j_, 1.6)
        e = unit(np.cross(n, (0, 0, 1)))
        dd = unit(q - p)
        L = [poutre([p - dd * 5 + n * 1.4, p + dd * 4 + n * 1.2, p + dd * 15 + n * .9, p + dd * 24 + n * .6], [3.6, 3.5, 2.7, 1.7], [1.7, 1.8, 1.5, 1.0], "cuir_b", tuple(n), 3, 14, 10, 24)]
        L.append(poutre([p + dd * 21.5 + n * .65, p + dd * 25.5 + n * .55, p + dd * 28 + n * .5], [2.15, 1.7, .3], [1.45, 1.2, .3], "argent_m", tuple(n), 3, 12, 5, 22))
        for t in (-1.0, 9.0):
            L.append(poutre([p + dd * (t - .9) + n * 1.25, p + dd * (t + .9) + n * 1.2], [3.85 - .04 * t * 3], [2.1], "cuir_n", tuple(n), 3, 14, 3, 22))
            L += [net(x, 20) for x in cabochon(tuple(p + dd * t + n * 3.4), .9, .9, "lueur_r" if s > 0 else "lueur_v", "argent_m", tuple(n), .5, 9, .4)]
        L.append(poutre([p - dd * 5 + n * 2.6 + e * 1.0, p - dd * 9.5 + n * 1.6 + e * .6], [1.3], [.35], "cuir_n", tuple(n), 4, 8, 4, 22))
        o += tags(L, "skirt", lambda P: .30 * np.clip((ta - P[:, 2]) / (ta - zb), 0, 1) ** 1.2)
    q, pt = baudrier(tv, D, (0, -1.0, 125.0), (-.62, 0, .78), 1.6, 3.4, "cuir_b", "argent_m")
    o.append(tag(q, "chest"))
    for i in range(6):                                                             # fioles d'aurore
        p, n, d = pt(PI / 2 - .62 + .27 * i, 1.4)
        w = np.cross(n, d)
        h = 2.6
        m = "lueur_r" if i % 2 else "lueur_v"
        o += tags([net(tube([p - w * h, p + w * h * .55], [.95, .95], 8, M[m]), 20), net(tube([p + w * h * .5, p + w * h * .9, p + w * h * 1.25], [1.05, 1.05, .6], 8, M["argent_m"]), 20), net(tube([p - w * h * 1.2, p - w * h * .9], [.7, 1.05], 8, M["argent_m"]), 20)], "chest")


def dos_(o, tv, D, G, ta, zb):
    """Martingale a deux boutons, longue etole rose nouee sous le col qui flotte dans le dos."""
    G2 = enroule(tv, D, (0, -1.2, 70), (0, -1.2, 160), PI + np.linspace(-.55, .55, 14)[None], (108.0 + np.linspace(1.9, -1.9, 4)[:, None] - 70) / 90, 3.9, 34, 1.4)
    o.append(tag(coque(G2, "ardoise", "argent_m", (0, -1, 108), .6, .4, .2, .12, -.3, 14, 4, False, (1, 1, 1, 1), angle=24), "belly"))
    for s in (1, -1):
        p = tv.onto(D, [(s * 5.8, 0, 108)], (0, 1, 0), 5.2)[0]
        o += bouton(p, (s * .25, 1, 0), 1.25, "argent_m", "belly", "argent_f")
    ond = lambda P: (np.where(P[:, 2] > ta - 2, H.ID["chest"], H.ID["skirt"]), .55 * np.clip((ta - P[:, 2]) / 60, 0, 1) ** 1.2)
    for x0, x1, l, s_ in ((5.0, 11.0, 86, 1), (1.0, 2.5, 66, 2)):
        P = [(x0, 13.6, 151.0), (x0 + .5, 15.4, 144.0), (x0 + 1.0, 15.0, 130.0), (x0 + (x1 - x0) * .5, 15.4, 114.0), (x1, 20.0, 151 - l * .55), (x1 + 1.0, 27.0, 151 - l * .80), (x1 + .5, 31.0, 151 - l)]
        q, B_ = drape(P, [2.2, 3.4, 4.0, 3.8, 4.4, 5.0, 5.4], (0, -8, 110), "rose_s", "argent_m", "ardoise", 4, .8, s_, .45, .5, 30, 15, "chest", (0, 1, 1, 1), 28, 0.0, .06, lambda u: 1.4 * np.sin(u * 7 + s_))
        o.append(etiquette(q, ond))
    o += [tag(q, "neck") for q in [tailler(H.blob((3.2, 13.8, 151.6), (3.4, 1.9, 2.1), "rose_s", sub=3), 1.4, .8)]]


def jambes_(o, k):
    """Pantalon d'uniforme a double bande, genouilleres de cuir cousues, bottes a boucles et revers de fourrure."""
    jambe_(k, "pantal", ((-.02, .12, .45, .80, 1.0), (1.0, 1.7, 1.7, 1.4, 1.1)))
    piece_jambe(k, k.L, 56, 90, 1.36, 1.78, "rose_s", "argent_m", 1.9, "lr", "auto", 5, 10, .3, .22, "g", "h")
    piece_jambe(k, k.L, 53, 65, -.95, .95, "cuir_b", None, 1.9, "lr", "auto", 12, 7, .5, .3, "g", "h", .5)
    for z in (53.6, 64.4):
        a = np.linspace(-.88, .88, 14)
        P = enroule(k.vj, k.L, k.g, k.h, a[None], np.full((1, 14), (z - k.g[2]) / (k.h[2] - k.g[2])), 2.6, 20, 0)[0]
        k.membre(tirets(P, lambda p: p - (k.g + (0, 0, p[2] - k.g[2])), "fil", 1.5, .8, .22, .2), "auto")
    F = chausse(k, "botte", "sombre", 44, talon=1.2, pointe_=1.04)
    semelle(k, F, "sombre", 2.2)
    bout(k, F, "argent_f", 14.4, 700)
    sangles_nettes(k, F, (11, 19, 27, 35), "cuir_n", "argent_m", 1.1)
    piece_jambe(k, F, 12, 41, 2.75, 3.53, "cuir_b", None, .75, n=7, m=6, bord=.2)
    couture_jambe(k, F, 2.70, "fil", .9, 12, 42, "calf_l", pas=1.7, l=.9, w=.2, h=.2)
    couture_jambe(k, F, -2.70, "fil", .9, 12, 42, "calf_l", pas=1.7, l=.9, w=.2, h=.2)
    c = k.p + (k.g - k.p) * ((43.0 - k.p[2]) / (k.g[2] - k.p[2]))
    for s, t in ((1, "calf_l"), (-1, "calf_r")):                                    # revers de fourrure
        C = c * (s, 1, 1)
        P = [C + (math.cos(a) * 7.4, math.sin(a) * 7.0 + .6, 0) for a in np.linspace(0, TAU, 15)]
        o.extend(fourrure(P, lambda p, C=C: p - C, 4.2, 3, 18, 1.6, (.300, .270, .290), (.880, .840, .840), 8 + s, t, 1.6, 1.3, -.4))


if __name__ == "__main__":
    principal2(globals())
