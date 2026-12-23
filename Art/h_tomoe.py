"""Tomoe, la Danseuse aux Eventails : tireuse de Hoshira, theatre et lames d'acier (voir CHAMPIONS_60.md, 45).

Lancer : pool.ps1 'h_tomoe:croquis45' | 'h_tomoe:champion45' | 'h_tomoe:arme45'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from lot10 import *
from h_ferreol import anneau_membre, boulons
from h_hilda import chair_ as chair_h, repere_etoffe
from h_marla import gaine, tourne, tournee

brancher(sys.modules[__name__])
SQUELETTE = "Quinn"
FARD = (.830, .745, .715)                                                       # blanc de scene : visage et cou
PEAU = (.640, .430, .335)                                                       # les mains gardent leur vraie couleur
NOIR, NOIRC = A3(.016, .015, .022), A3(.085, .075, .105)
ROUGE = (.560, .022, .012)


# ------------------------------------------------------------------ Matieres
def vagues_scene(res=384):
    """Grandes ecailles de vague, trait plein et trait fin."""
    y, x = np.meshgrid((np.arange(res) + .5) / res, (np.arange(res) + .5) / res, indexing="ij")
    A, aa = np.zeros_like(x), 1.6 / res
    fait = np.zeros_like(x, bool)
    for cy, cxs in ((0, (0, 1)), (.25, (-.5, .5, 1.5)), (.5, (0, 1)), (.75, (-.5, .5, 1.5)), (1.0, (0, 1))):
        for cx in cxs:                                                             # le rang du bas recouvre celui du dessus
            r = np.hypot(x - cx, (y - cy) * 1.0)
            d = (r < .52) & (y >= cy - 1e-6) & ~fait
            t = np.zeros_like(x)
            for R, e in ((.50, .020), (.37, .011), (.24, .011), (.11, .011)):
                t = np.maximum(t, np.clip(.5 - (np.abs(r - R) - e) / aa, 0, 1))
            A = np.where(d, t, A)
            fait |= d
    motif("houle", A.astype(np.float32))


def matieres_():
    mats3(kimono=S_((.034, .031, .042)), cinabre=S_((.620, .062, .022)), cinabref=S_((.330, .022, .014)), blanc=S_((.640, .600, .550)), obi_=S_((.560, .050, .020)), hakama=S_((.060, .056, .074)), corde_=S_((.700, .420, .120)),
          tabi=S_((.600, .570, .530)), laque=((.024, .021, .028), dict(rough=.20, metal=.10, edge=1.6, scale=.05, ao=6, bump=.03, cavity=.8)), laquer=((.420, .030, .014), dict(rough=.20, metal=.10, edge=1.8, scale=.05, ao=6, bump=.03, cavity=.8)),
          orm=((.560, .360, .110), dict(rough=.28, metal=1.0, edge=1.8, scale=.05, ao=5, bump=.05, cavity=.9)), lueur=GLOW_((1.0, .20, .06)), eclat=GLOW_((1.0, .62, .40)))
    acier_("tranchant", (.480, .490, .540), rough=.18, lo=.78, hi=1.30)
    acier_("corps", (.060, .060, .078), rough=.30)
    acier_("acierc", (.230, .235, .270), rough=.28, lo=.6, hi=1.7)
    vagues_scene()
    brode("kimono", "houle", 12.5, (.215, .024, .016), None, .0, .85)
    brode("obi_", "asanoha", 5.6, (.640, .230, .060), None, .3, .55)
    brode("hakama", "houle", 9.0, (.105, .094, .125), None, .0, .8)
    brode("cinabre", "asanoha", 4.4, (.760, .110, .040), None, .0, .6)
    M["crin"].diffuse_color = (.09, .085, .11, 1)
    for n, c in (("laque", (.07, .065, .08)), ("laquer", (.60, .08, .05)), ("orm", (.72, .50, .20)), ("corps", (.12, .12, .15)), ("tranchant", (.66, .67, .72)), ("acierc", (.40, .41, .46)), ("lueur", (1, .35, .18))):
        M[n].diffuse_color = (*c, 1)


# ------------------------------------------------------------------ L'eventail
def lame_ev(l=33.0, w=3.5, r0=9.0, grave=True):
    """Une lame de l'eventail, dressee selon Z : feuille d'acier laquee, deux fils, nervure de cinabre."""
    C = [(0, 0, r0), (0, 0, r0 + l * .5), (0, 0, r0 + l)]
    W = [(0, 1.0), (.35, w * .66), (.68, w), (.80, w * .92), (.90, w * .50), (1, 0)]
    L = tranche(C, W, W, [(0, .34), (.7, .42), (1, .10)], [(-1, .05, "tranchant"), (-.58, 1, "laque"), (-.13, 1.25, "orm"), (.13, 1.25, "laque"), (.58, 1, "tranchant"), (1, .05, None)], 13, angle=16)
    if grave:                                                                      # une fente en goutte, la lueur dedans
        for s in (1, -1):
            L.append(net(pointe([(s * .46, 0, r0 + l * .62), (s * .50, 0, r0 + l * .74), (s * .40, 0, r0 + l * .90)], .80, .04, "lueur", 6, 6, ((1, 0, 0), .3), [.05, 1, .05]), 0))
    return L


def eventail(soie="cinabre", n=11, ouv=74.0, z0=8.0, seed=1):
    """Eventail de guerre a manche : onze lames d'acier, feuille de soie plissee, gros rivet, cordon et gland."""
    L = []
    # Manche laque, gaine tressee
    L.append(poutre([(0, .3, -11), (0, 0, -4), (0, 0, 4), (0, 0, z0 + 1)], [1.25, 1.1, 1.1, 1.3], [1.7, 1.4, 1.4, 2.0], "laquer", (0, 1, 0), 2.8, 12, 12, 24))
    poignee(L, -8.6, 4.8, 1.5, "laque", "orm", 1.7, .9)
    bagues(L, [(-10.0, 1.1, 2.0), (5.6, .9, 2.1)], "orm", seg=10)
    L.append(anneau_((0, .4, -12.6), (0, 1, 0), (0, 0, 1), 1.5, .38, "orm", 17, 6))
    A = np.radians(np.linspace(-ouv, ouv, n))
    for i, a in enumerate(A):
        bord = i in (0, n - 1)
        for q in lame_ev(35.0 if bord else 33.0 + 1.6 * (i % 2), 3.1 if bord else 3.5):
            V = getV(q)
            V[:, 0] += (i - (n - 1) / 2) * .20
            y, z = V[:, 1].copy(), V[:, 2].copy()
            V[:, 1], V[:, 2] = y * math.cos(a) + z * math.sin(a), z0 + z * math.cos(a) - y * math.sin(a)
            setV(q, V)
            L.append(q)
        d = A3(0, math.sin(a), math.cos(a))
        x = (i - (n - 1) / 2) * .20
        L.append(poutre([A3(x, 0, z0) + d * 1.0, A3(x, 0, z0) + d * 10.5], [.75, 1.1], [.42], "orm" if bord else "corps", (1, 0, 0), 3, 7, 4, 22))
    # Feuille de soie plissee entre les lames
    m = 4 * (n - 1) + 1
    a = np.linspace(A[0], A[-1], m)[None]
    R = np.linspace(11.0, 27.5, 7)[:, None]
    zig = (np.abs(((np.linspace(0, n - 1, m)[None]) % 1) - .5) - .25) * 4
    k = 1 - .05 * (1 - np.abs(zig)) * (R > 26)
    G = np.stack([zig * 1.0 * (R / 27) + (a / A[-1]) * (n - 1) / 2 * .20, np.sin(a) * R * k, z0 + np.cos(a) * R * k], 2)
    L.append(coque(G, soie, "orm", (-80, 0, 20), .16, .5, .10, .06, -.05, m - 1, 7, False, (0, 1, 0, 0), True, angle=12))
    # Rivet, cordon, gland
    for s in (1, -1):
        L += [net(q, 20) for q in cabochon((s * 1.5, 0, z0), 2.5, 2.5, "laquer", "orm", (s, 0, 0), 1.0, 14, .6)]
        L += [net(q, 0) for q in cabochon((s * 2.5, 0, z0), .95, .95, "lueur", None, (s, 0, 0), .5, 8)]
    P = [(0, .4, -14), (1.0, 2.0, -17), (.4, 4.0, -20.5)]
    L.append(net(tube(spline(P, 9), .38, 5, M["corde_"]), 24))
    L += [net(q, 26) for q in gland(P[-1], 13, "cinabre", "orm", 1.35, (.05, .35, -1))]
    return L


arme_seule = eventail


def vues_arme(c, h):
    c = (0, 0, 16)
    return [("a", 0, 4, 210, (900, 820), c), ("b", -40, 14, 210, (900, 820), c), ("c", 180, 10, 120, (900, 820), (0, 6, 26))]


# ------------------------------------------------------------------ Tete
def peigne(c, n, haut, R, mat="laquer", dents=True, L=None):
    """Peigne en demi-lune, dos large ourle d'or."""
    c, n, h = np.asarray(c, float), unit(n), unit(haut)
    h = unit(h - n * (h @ n))
    s = np.cross(h, n)
    f = lambda u, w: np.moveaxis(c + s * (np.cos(PI * (1 - u)) * R * (.35 + .65 * (1 - w)))[..., None] + h * (np.sin(PI * u) ** .8 * R * .78 * (1 - w) - 0 * u)[..., None] + n * (.5 * np.sin(PI * u))[..., None], -1, 0)
    U, W = np.meshgrid(np.linspace(0, 1, 17), np.linspace(0, .72, 5))
    G = np.moveaxis(np.array(f(U, W)), 0, -1)
    out = [coque(G, mat, "orm", tuple(c - n * 8), .55, .5, .2, .14, -.15, 16, 5, False, (1, 0, 0, 0), True, angle=24)]
    for i in range(3):
        a = PI * (.28 + .22 * i)
        out += [net(q, 16) for q in cabochon(tuple(c + s * math.cos(a) * R * .64 + h * math.sin(a) * R * .54 + n * .9), R * .10, R * .10, "orm", None, tuple(n), .3, 8)]
    return out


def epingle(a, b, boule=1.0, pend=0, mat="acierc"):
    """Longue epingle : tige plate, tete ronde, pendeloques d'acier."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = unit(b - a)
    L = [net(tube([a, b], [.34, .42], 6, M[mat]), 22), net(H.blob(tuple(b + d * boule * .6), (boule,) * 3, "laquer", sub=2), 24), net(tube([b - d * .6, b + d * .1], [.75, .75], 7, M["orm"]), 20)]
    for i in range(pend):
        p = b + d * (.2 - 1.3 * i) + (0, 0, -.5)
        for j_ in range(4):
            q = p + (0, 0, -1.2 - 1.9 * j_)
            L.append(net(H.blob(tuple(q), (.42, .16, .80), "tranchant" if j_ % 2 else "laquer", sub=1), 20))
        L.append(net(tube([p, p + (0, 0, -7.0)], [.09, .09], 3, M["corde_"]), 0))
    return L


def coiffure(v):
    r = np.random.default_rng(45)
    T = [tag(tailler(crane_cheveux(v, NOIR, 7.6, 1.6, -7.2, .8, 0, 5.0, gonfle=1.2), 2.4, .85), "head")]
    cap, C = v.nu - 1.0, E0 + A3(0, 1.7, 1.5)
    B_ = E0 + A3(0, 6.6, 14.6)                                                     # le chignon
    N_ = unit(B_ - C)
    for i in range(13):                                                            # devant releve en vague vers le chignon
        x = -.80 + 1.60 * i / 12
        q = sur_crane(v, cap, [(x, -.92 + .34 * x * x, .56 - .20 * abs(x) ** 1.5), (x * 1.02, -.52, .88 - .22 * abs(x)), (x * .80, .10, 1.04 - .12 * abs(x)), (x * .34, .52, 1.0)], .3, 2.4, n=10)
        q += A3(0, 0, 1) * (np.sin(np.linspace(0, PI, 10)) * (1.4 - .9 * abs(x)))[:, None]
        T.append(tag(meche4(q, 1.75 * r.uniform(.9, 1.1), NOIR * r.uniform(.8, 1.8), NOIRC * r.uniform(.5, 1.0), 13, (.45, 1.05, 1.1, .95, .5), ep=.60, vrille=r.uniform(-.12, .12)), "head"))
    for s in (1, -1):                                                              # coques laterales, roulees derriere l'oreille
        for i in range(4):
            q = sur_crane(v, cap, [(s * (.72 + .06 * i), -.66 + .20 * i, .36 - .22 * i), (s * 1.0, -.02 + .12 * i, .30 - .24 * i), (s * .86, .62, .24 - .12 * i), (s * .30, .92, .62)], .3, 2.5 - .3 * i, n=9)
            T.append(tag(meche4(q, 2.1 - .15 * i, NOIR * r.uniform(.8, 1.6), NOIRC * r.uniform(.5, .9), 11, (.35, 1.05, 1.15, .95, .3), ep=.70, vrille=s * .10), "head"))
        for i in range(3):
            q = sur_crane(v, cap, [(s * (.95 - .22 * i), .10 + .28 * i, -.45), (s * (.70 - .20 * i), .80, -.18), (s * .16, .98, .45)], .1, 1.4, n=7)
            T.append(tag(meche4(q, 1.8, NOIR * r.uniform(.7, 1.2), NOIRC * .7, 9, (.4, 1, 1, .8, .2), ep=.5), "head"))
    u = unit(np.cross(N_, (1, 0, 0)))
    w = A3(1, 0, 0)
    for i, (h, R, wd) in enumerate(((-1.6, 4.6, 2.3), (1.0, 5.0, 2.5), (3.6, 4.2, 2.2))):      # trois anneaux de cheveux
        for d in range(3):
            a = np.linspace(d * TAU / 3 + i, (d + 1.18) * TAU / 3 + i, 12)
            q = B_ + N_ * (h + .5 * np.sin(a * 2 + i))[:, None] + (u * np.cos(a)[:, None] + w * np.sin(a)[:, None]) * (R * .62)
            T.append(tag(meche4(q, wd, NOIR * r.uniform(.9, 1.9), NOIRC * r.uniform(.6, 1.0), 13, (.35, 1, 1.05, 1, .35), axe=tuple(B_ + N_ * h), ep=1.05), "head"))
    q = H.blob(tuple(B_ + N_ * 2.0), (4.4, 4.4, 5.0), "crin", sub=2)
    set_col(q, "peint", np.tile((*NOIR, 0), (len(q.data.vertices), 1)).astype(np.float32))
    T.append(tag(net(q, 24), "head"))
    for s in (1, -1):                                                              # deux coques dressees au sommet
        P = [B_ + N_ * 4.0, B_ + N_ * 8.5 + w * s * 1.6, B_ + N_ * 9.8 + w * s * 5.0 - u * 1.0, B_ + N_ * 6.6 + w * s * 6.0, B_ + N_ * 4.6 + w * s * 2.0]
        T.append(tag(meche4(P, 1.9, NOIR * 1.4, NOIRC, 15, (.6, 1.1, 1.2, 1, .4), dehors=-u, ep=.45), "head"))
    # Soie nouee a la base, deux pans
    a = np.linspace(0, TAU, 25)
    P = B_ - N_ * 2.6 + (u * np.cos(a)[:, None] + w * np.sin(a)[:, None]) * 4.9
    T.append(tag(net(tube(P, 1.0, 7, M["cinabre"]), 24), "head"))
    for s, l in ((1, 17), (-1, 13)):
        p = B_ - N_ * 2.4 - u * -4.6
        p = B_ + A3(s * 1.8, 5.2, -3.0)
        T.append(ruban([p, p + (s * 2.0, 3.4, -1.0), p + (s * 4.2, 4.6, -l * .55), p + (s * 5.0, 3.6, -l)], 2.0, "cinabre", "orm", (1, .2, 0), "hair", .35, .32, .35, 18, [.4, .9, 1.05, 1.0, .85], vrille=[0, .4 * s, .1, .5 * s], dehors=(0, -30, 160)))
    # Peignes : un grand devant, deux sur les cotes ; epingles en eventail
    T += tags(peigne(E0 + A3(0, -3.4, 11.8), (0, -1, .42), (0, .42, 1), 6.0), "head")
    for s in (1, -1):
        T += tags(peigne(E0 + A3(s * 8.4, .4, 7.6), (s * 1, -.35, .40), (s * .30, .1, 1), 3.4, "laque"), "head")
    for i, (x, z, b_, pd) in enumerate(((-1.0, .30, 1.0, 2), (-.82, .85, 1.15, 0), (-.30, 1.18, .95, 0), (.30, 1.18, .95, 0), (.82, .85, 1.15, 0), (1.0, .30, 1.0, 2))):
        d = unit(A3(x, .05, z))
        T += tags(epingle(B_ + N_ * .5 + d * 2.0, B_ + N_ * .5 + d * (13.0 + 1.5 * (i in (1, 4))), b_, pd), "head")
    return T


# ------------------------------------------------------------------ Le champion
def poing_g(k, mat, teint=None, gonfle=0.0):
    """Le poing ferme de la main droite, retourne pour la main gauche."""
    q = main_(k, -1, mat, teint, gonfle, .7)
    setV(q, getV(q) * (-1, 1, 1))
    q.data.flip_normals()
    bpy_normales(q)
    return tag(net(q, 24), "hand_l")


def champion45():
    reset()
    rig("Quinn")
    matieres_()
    bd.PLANS.clear()
    bd.PLANS.update(cinabre=6.0, blanc=5.0, obi_=6.0, laque=5.0, tabi=4.0)
    o = []
    k = Chair(o, "femme", {"chest": .95, "neck": .90, "spine": .92, "upper": .95, "fore": .95, "mi": .95, "thigh": .97, "shin": .95})
    RG = ROUGE
    v, T = tete4(k, FARD, dict(menton=(0, .20, .85), menton2=(-.65, .15, .75), angle=(-.70, 0, .65), arcade=(0, .65, .20), racine=(.05, .45, -.10), nez=(-.10, .55, .65), base_nez=(0, .35, .50), aile=(-.18, .25, .45), pommette=(.35, -.30, .15), joue=(-.05, -.05, .20), bouche=(-.35, 0, .50), levre=(0, -.35, .55), coin_ext=(.25, .10, .26), front=(0, -.20, 0)), 14500, 1.02,
                 iris=(.170, .055, .030), sourcil=(.020, .015, .022), levres=(.520, .020, .014), fard=(.600, .030, .016), cils=True, fronce=.40, epais=.95,
                 marques=[([(1.55, 1.0), (2.8, 1.75), (4.6, 1.75), (6.6, 3.7)], [.05, .20, .40, .04], RG, .95, True), ([(4.75, -.10), (5.7, .25), (6.9, 1.7)], [.05, .24, .03], RG, .95, True),
                          ([(6.2, -2.0), (4.9, -3.1), (4.0, -4.9), (3.7, -6.3)], [.04, .30, .20, .02], RG, .92, True), ([(0, 4.4), (0, 5.6), (0, 7.4)], [.05, .34, .05], RG, .95, False), ([(1.15, 4.7), (1.55, 5.8), (1.35, 7.2)], [.04, .20, .03], RG, .92, True),
                          ([(0, -8.5), (0, -9.3), (0, -10.3)], [.05, .22, .03], RG, .9, False), ([(.62, 1.2), (.78, 2.6)], [.10, .02], RG, .75, True)])
    T += coiffure(v)
    log("tete")
    tv, D = k.vt, k.T
    # Col de coton blanc, veste noire croisee, revers de cinabre
    q = chair_(k, TRONC + TETE, lambda p: (p[:, 2] > 127) & (p[:, 2] < 152) & (np.abs(p[:, 0]) < 2.6 + np.clip(p[:, 2] - 127, 0, 14) * .42) & (p[:, 1] < 3), FARD, "gorge", .7)
    P = getV(q)
    setV(q, P - getN(q) * (.55 * sstep(143.5, 146.5, P[:, 2]))[:, None])           # glisse sous la peau du cou
    o.append(q)
    q = chair_h(k, TRONC, lambda p: (p[:, 2] > np.where(np.abs(p[:, 0]) > 11.5, 142.5, 138)) & (p[:, 2] < 153) & (np.abs(p[:, 0]) > np.where(p[:, 1] < 2, 8.0, -1)) & ~((p[:, 2] > 147.5) & (np.abs(p[:, 0]) < 8.5)), FARD, "auto", .8, "kimono", "empiecement", 0)
    P = getV(q)
    setV(q, P + getN(q) * (1.45 * sstep(140.5, 144.5, P[:, 2]) - .2)[:, None])     # son bord passe sous la veste
    o.append(repere_etoffe(q, (0, -1), 14.0))                                                                    # empiecement : la veste couvre les epaules
    corsage(k, D, lambda a: 145.5 - 13.0 * np.exp(-(a / .42) ** 2) + 1.0 * sstep(1.2, 1.9, np.abs(a)), lambda a: 99.0 + 0 * a, "kimono", "cinabref", .8, .6, 0, .3, None, .5, lisse=1.6)
    for i, (s, of, m_, tr, w_, dw) in enumerate(((-1, 1.0, "blanc", None, 2.2, 1.9), (-1, 2.1, "cinabre", "orm", 2.9, 0), (1, 1.7, "blanc", None, 2.2, 1.9), (1, 3.0, "cinabre", "orm", 3.1, 0))):       # le pan gauche passe par-dessus
        b = [(s * (8.6 - dw * .6), 0, 145.5), (s * (6.2 - dw * .8), 0, 138.0), (s * (2.6 - dw * .8), 0, 129.0), (-s * 1.6 - s * dw * .5, 0, 120.0), (-s * 4.6, 0, 113.0)]
        q = tv.onto(D, b, (0, -1, 0), of)
        q[-1] = tv.onto(D, b[-1:], (0, -1, 0), .5)[0]                              # le bout se glisse sous l'obi
        P = np.vstack([[(s * 1.5, 9.4 + of, 147.2), (s * 6.6, 7.6 + of, 148.6), (s * 9.6, 2.2, 149.4 + of), (s * (9.6 - dw * .6), -4.0 - of * .3, 148.6 + of)], q])
        o.append(ruban(P, w_, m_, tr, (1, 0, 0), "chest", 0, .6, .42, 44, dehors=(0, 1, 128)))
    # Cordon de cou, trois petales d'acier
    th = np.linspace(-PI, PI, 49)[None]
    zc = 145.9 + 1.9 * (1 - np.cos(th))
    Q = enroule(tv, D, (0, -1, 70), (0, -1, 170), th, (zc - 70) / 100, .35, 40, 1.0)[0]
    o.append(tag(net(tube(Q, .62, 7, M["cinabre"]), 24), "chest"))
    for i in (-1, 0, 1):
        p = Q[24 + 2 * i] + (0, -.5, -.3)
        o.append(tag(net(H.blob(tuple(p + (0, 0, .1)), (.55, .55, .55), "orm", sub=2), 22), "chest"))
        o.append(tag(net(pointe([p, p + (i * .35, -.35, -1.5), p + (i * .7, -.3, -3.4 + .7 * abs(i))], .72, .05, "acierc", 7, 6, ((0, 1, 0), .35), [.35, 1, .05]), 18), "chest"))
    # Obi large, cordon, medaillon ; noeud et lames de rechange au dos
    obi(k, 107.0, 7.4, "obi_", "orm", 2.2, .9, "belly", 64)
    obi(k, 107.0, 1.0, "laque", None, 2.9, .6, "belly", 56)
    p = tv.onto(D, [(2.0, 0, 107.0)], (0, -1, 0), 4.6)[0]
    o += tags([net(q, 20) for q in cabochon(tuple(p), 2.7, 2.7, "laque", "orm", (0, -1, .05), 1.0, 14, .6)], "belly")
    for i in range(5):                                                             # petit eventail grave sur le medaillon
        a = math.radians(-52 + 26 * i)
        o.append(tag(net(tube([p + (0, -1.0, -1.2), p + (math.sin(a) * 2.6, -.9, -1.2 + math.cos(a) * 2.6)], [.16, .34], 4, M["tranchant"]), 18), "belly"))
    o += traine(o)
    # Basques courtes de la veste
    ond = lambda P: .30 * np.clip((101 - P[:, 2]) / 24, 0, 1) ** 1.3
    for a0, a1, l in ((.10, 1.75, 21), (1.62, 3.20, 26), (3.08, 4.66, 26), (4.53, 6.18, 21)):
        def bsq(u, w, a0=a0, a1=a1, l=l):
            a = a0 + (a1 - a0) * u
            x = u * 2 - 1
            R = 15.4 + 11.0 * w ** .72 + .8 * pli(a * 6 + 1) * w
            return np.sin(a) * R, -1.4 - np.cos(a) * R * .84, 101.5 - (l - 3.5 * np.abs(x) ** 2.5) * w
        o.append(pan(bsq, "kimono", "cinabre", 13, 17, .7, 1.5, (0, -1.4, 80), "skirt", ond, (0, 1, 1, 1), "cinabref", None))
    # Bras gauche : grande manche de cour ; bras droit : manche courte, epaule laquee, brassard
    k.membre(gaine(k.vb, k.A, k.b, k.a, (-.05, .52), .9, "blanc", None, 3, .3, ((.05, .10, 40, .6),), 14, 34, cotes=(0, 0), seed=3, nv=10), "auto", "r")
    k.membre(fourreau(k.b, k.a, (.30, 1.04), ([.30, .55, .85, 1.04], [8.6, 7.8, 6.8, 4.6]), "kimono", "cinabre", 5, .8, 16, 44, .7, 1.2, (1, 0), dos=True, seed=5, nv=14), "auto", "r")
    k.membre(fourreau(k.b, k.a, (-.10, 1.04), ([-.10, .25, .60, .85, 1.04], [8.8, 8.2, 7.4, 6.6, 4.6]), "kimono", None, 5, .7, 22, 44, seed=6, nv=18), "auto", "l")
    manche_cour(k, "kimono", "cinabre", "cinabre", (6.4, 8.0, 10.6, 13.0), 21, (-.30, .98), 4, .8, 1.5, None, 3, "l")
    kote(k)
    o.append(main_(k, -1, "chair", PEAU))
    o.append(poing_g(k, "chair", PEAU))
    # Pantalon large a grands plis, tabi, hautes sandales
    demi_hakama(k)
    sandales(k)
    for s, soie in ((-1, "cinabre"), (1, "cinabre")):
        o += [to_hand(q, s) for q in eventail(soie)]
    log("corps")
    return o, T


def traine(o):
    """Au dos de l'obi : neuf lames de rechange en roue, et un noeud plat de soie noire."""
    L = []
    c = A3(0, 16.5, 104.0)
    n = 9
    for i in range(n):
        a = math.radians(-84 + 168 * i / (n - 1))
        l = 27.0 + 5.0 * math.cos(a) - 2.0 * (i % 2)
        for q in lame_ev(l, 3.5, 7.0, i % 2 == 0):
            V = getV(q)                                                            # lame : Z = longueur, Y = largeur, X = epaisseur
            x, y, z = V[:, 0], V[:, 1], V[:, 2]
            e = z * math.cos(a) - y * math.sin(a)
            setV(q, np.stack([c[0] + z * math.sin(a) + y * math.cos(a), c[1] + x + .30 * (i - 4) + .22 * z + .1 * abs(i - 4), c[2] + e * .97], 1))
            L.append(q)
    m = A3(0, 17.4, 104.0)
    L += [net(q, 20) for q in cabochon(tuple(m + (0, 1.6, 0)), 4.0, 4.0, "laquer", "orm", (0, 1, .1), 1.4, 16, .7)]
    L.append(poutre([m + (-7.2, -1.0, -1.5), m + (0, .8, 0), m + (7.2, -1.0, -1.5)], [3.2, 2.4, 3.2], [1.5], "laque", (0, 1, 0), 3, 12, 9, 22))
    for s in (1, -1):
        L += [net(q, 26) for q in gland(m + (s * 5.0, 1.6, -3.0), 15, "cinabre", "orm", 1.2)]
    out = tags(L, "pelvis")
    out.append(ruban([m + (0, 1, -1), m + (1.4, 5.5, -14), m + (2.0, 8.0, -30), m + (3.0, 9.5, -47)], 5.4, "obi_", "orm", (1, 0, 0), "skirt", .40, .5, .8, 26, [.7, 1.0, 1.05, 1.05], dehors=(0, -30, 80)))
    out.append(ruban([m + (-1, .6, -1), m + (-4.6, 5.0, -13), m + (-6.0, 7.2, -26), m + (-7.6, 8.4, -38)], 4.8, "kimono", "cinabre", (1, 0, 0), "skirt", .40, .5, .8, 24, [.7, 1.0, 1.05, 1.05], dehors=(0, -30, 80)))
    return out


def demi_hakama(k):
    """Jambe gauche ample jusqu'a la cheville ; jambe droite retroussee au genou, mollet serre dans des bandes."""
    def dedans(q, x0=.5):                                                          # les deux jambes ne se traversent pas
        V = getV(q)
        V[:, 0] = x0 + np.logaddexp(0, (V[:, 0] - x0) / 1.5) * 1.5
        setV(q, V)
        return q
    haut = k.h + (.4, 0, 0)
    k.membre(dedans(fourreau(k.g + (0, 0, -25), haut, (0, 1), ([0, .10, .35, .70, 1], [13.8, 13.6, 12.6, 10.9, 8.8]), "hakama", "cinabre", 10, 1.7, 34, 72, .6, 1.8, (1, 0), dos=True, seed=3, nv=24)), "auto", "l")
    k.membre(dedans(fourreau(k.g + (0, 0, -9), haut, (0, 1), ([0, .05, .14, .30, .65, 1], [6.4, 8.8, 11.2, 12.2, 11.2, 8.8]), "hakama", None, 10, 1.4, 30, 72, .6, 1.0, (0, 0), dos=True, seed=7, nv=22, fronce=((.10, .10, 34, 1.3), (.30, .08, 30, .7)))), "auto", "r")
    a = k.g + (0, 0, -9)
    k.membre(net(tube([tuple(a + (math.cos(q) * 6.9, math.sin(q) * 6.9 - .6, .5 * math.sin(q * 2))) for q in np.linspace(0, TAU, 25)], 1.15, 7, M["cinabre"]), 24), "calf_l", "r")
    n0 = a + A3(6.6, -3.4, 0)                                                      # le lien noue sur le cote
    for dx, dz in ((2.6, -8.5), (4.4, -6.0)):
        k.membre(ruban([n0, n0 + (dx * .5, -1.0, dz * .4), n0 + (dx, -.8, dz)], 1.5, "cinabre", None, (.3, 1, 0), "calf_l", .1, .4, .3, 10, [.5, 1, .9]), "calf_l", "r")
    k.membre(gaine(k.vj, k.L, k.p + (0, 0, 2.0), k.g, (0, .92), .5, "kimono", None, 0, 0, (), 16, 36, cotes=(0, 0), seed=2, nv=10), "calf_l", "r")
    for q in bandage(k.vj, k.L, k.p, k.g, .12, .78, 5, 1.5, "cinabre", 2.0, 4, dt=1.0):
        k.membre(q, "calf_l", "r")


def kote(k):
    """Bras droit : epauliere de lames laquees, liees de cordons ; brassard a trois plaques d'acier."""
    S = k.a + A3(-1.4, 0, 1.2)
    for i in range(4):
        U, W = np.meshgrid(np.linspace(-1.05, 1.05, 15), np.linspace(0, 1, 6))
        q = W * 5.6 + i * 4.3 - 5.0
        r_ = 9.6 - i * .15 + .9 * W
        G = S + A3(.80, 0, -.60) * q[..., None] + A3(0, 1, 0) * (np.sin(U) * r_)[..., None] + A3(.60, 0, .80) * (np.cos(U) * r_ - 2.6 - .010 * np.clip(q, 0, 99) ** 2)[..., None]
        k.membre(coque(G, "laque" if i % 2 == 0 else "laquer", "orm", tuple(S - (0, 0, 7)), .7, .55, .26, .16, -.4, 14, 5, False, (0, 1, 1, 1), angle=22), "pad_l", "r")
        N = unit(G - (S - A3(0, 0, 7)))
        for j_ in (2, 5, 9, 12):                                                   # lacets
            k.membre(net(tube([(G + N * .8)[0, j_], (G + N * 1.1)[2, j_], (G + N * .8)[4, j_]], [.34, .40, .30], 5, M["cinabre"]), 22), "pad_l", "r")
    k.membre(gaine(k.vb, k.A, k.c, k.b, (-.02, .96), .9, "kimono", "cinabre", 2, .2, (), 18, 40, .5, .7, (1, 1), dos=True, seed=4, nv=12), "lowerarm_l")
    a, b = k.c, k.b
    u = unit(b - a)
    n0 = unit(A3(0, 0, 1) - u * u[2])
    n0 = unit(n0 * .8 + A3(0, -.6, 0))
    n0 = unit(n0 - u * (n0 @ u))
    w = np.cross(u, n0)
    h = np.linalg.norm(b - a)
    for j_, x in enumerate((-.62, 0, .62)):
        d = n0 * math.cos(x) + w * math.sin(x)
        P = [a + u * h * t + d * r_ for t, r_ in ((.10, 5.0), (.45, 6.6), (.88, 8.0))]
        k.membre(poutre(P, [1.1, 1.6, 1.9], [.42], "acierc" if j_ == 1 else "corps", tuple(d), 3, 9, 9, 20), "lowerarm_l", "r")
        for t in (.0, 1.0):
            k.membre(net(H.blob(tuple(P[int(t * 2)] + d * .5), (.55, .55, .55), "orm", sub=1), 20), "lowerarm_l", "r")
    for t in (.22, .56, .84):
        anneau_membre(k, k.vb, k.A, a, b, t, .6, 1.75, "cinabre", None, .45, .2, "lowerarm_l", "r")


def tabi_(k, v, p, e, zt, ht):
    """Chausson de coton, gros orteil separe ; ht = hauteur sur le mollet."""
    w, bout = v.new(), e + A3(.4, -7.0, 0)
    w.add(limb([k.p + (k.g - k.p) * ht, k.p + (k.g - k.p) * ht * .4, (p[0], p[1] + .6, 9.4)], [4.2 + 2.2 * ht, 4.4, 4.0]))
    w.add(limb([(p[0], p[1] + 2.6, 8.2), (p[0] + .1, p[1] - 5.0, 9.0), (e[0], e[1], 7.8), (bout[0], bout[1], 7.0)], [3.7, 3.9, 3.5, 2.5]), 2.2)
    w.add(ell((p[0], p[1] + 3.0, 8.2), (3.6, 4.0, 3.2)), 1.0)
    w.D = smax(w.D, zt - .2 - v.Z, .4)
    w.sub(limb([(e[0] - 1.3, e[1] - 1.0, 11.0), (bout[0] - 1.1, bout[1] - 3.4, 8.4)], [.45, .45]), .3)      # gros orteil separe
    return net(tailler(v.mesh(w.D, M["tabi"], 2300), 3.2, .6), 24)


def sandales(k):
    """Pied en tabi releve sur une haute semelle laquee a deux dents."""
    p, e, v = k.p, k.e, k.vj
    zt = 5.4                                                                       # dessus de la semelle
    for cote, ht in (("l", .55), ("r", .18)):
        k.membre(tabi_(k, v, p, e, zt, ht), "foot_l", cote)
    bout = e + A3(.4, -7.0, 0)
    c = A3((p[0] + e[0]) / 2, (p[1] + e[1]) / 2 - 1.6, 0)
    dx = (e[0] - p[0])
    y0, y1 = p[1] + 7.2, bout[1] - 3.2
    x_ = lambda y: p[0] + dx * np.clip((p[1] - y) / (p[1] - e[1]), 0, 1.2)
    k.membre(poutre([(x_(y0), y0, zt - .9), (x_(y0 - 2), y0 - 2, zt - .9), (x_(p[1] - 6), p[1] - 6, zt - .9), (x_(e[1]), e[1], zt - .9), (x_(y1 + 2), y1 + 2, zt - .9), (x_(y1), y1, zt - .7)], [3.4, 4.4, 4.5, 5.2, 4.6, 3.4], [1.0], "laque", (0, 0, 1), 4, 14, 18, 20), "foot_l")
    k.membre(poutre([(x_(y0 + .1), y0 + .1, zt - 1.9), (x_(p[1] - 6), p[1] - 6, zt - 1.9), (x_(e[1]), e[1], zt - 1.9), (x_(y1), y1 - .1, zt - 1.8)], [3.6, 4.7, 5.4, 3.6], [.34], "laquer", (0, 0, 1), 4, 14, 16, 20), "foot_l")
    for y, l in ((p[1] + 1.0, 4.0), (e[1] + .5, 4.8)):
        k.membre(poutre([(x_(y), y, zt - 1.8), (x_(y), y - .3, 0.05)], [l, l * 1.10], [1.5, 1.8], "laque", (0, 1, 0), 4, 12, 4, 20), "foot_l")
        k.membre(poutre([(x_(y), y - .28, 1.0), (x_(y), y - .3, .30)], [l * 1.12], [1.95], "laquer", (0, 1, 0), 4, 12, 3, 20), "foot_l")
    a = A3(e[0] - 1.2, e[1] - 4.2, zt + .2)
    for s in (1, -1):                                                              # brides
        P = [a, a + (s * 1.6 + .6, 2.2, 4.2), (p[0] + s * 3.6 + .2, p[1] - 5.0, 9.4), (p[0] + s * 4.2, p[1] - 1.5, zt + .4)]
        k.membre(net(tube(spline(P, 14), [.45] + [.80] * 12 + [.5], 6, M["cinabre"]), 24), "foot_l")
    anneau_membre(k, v, k.L, p, k.g, .22, 1.0, 1.9, "cinabre", None, .6, .2, "calf_l", "l")


if __name__ == "__main__":
    heros4.VUES = heros4.VUES + (("cote", 188, 6, 560, (820, 1000), (0, 0, 98)),)
    principal2(globals())
