"""Mireille, la Veuve Blanche : elfe des Canopees d'Ilune, robe de mariee devenue tenue de chasse, deux longues aiguilles de soie (voir CHAMPIONS_60.md, 53).

Lancer : pool.ps1 'h_mireille:croquis53' | 'h_mireille:champion53' | 'h_mireille:arme53'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from lot50 import *

brancher(sys.modules[__name__])
_coque = bd._coque
SQUELETTE = "Quinn"

TEINT = (.690, .545, .560)
MAUVE = (.92, .78, 1.0)
BLANC, NACRE = A3(.540, .510, .560), A3(.930, .900, .960)


# ------------------------------------------------------------------ Matieres
def matieres_():
    matieres()
    acier_("nacre_t", (.780, .710, .840), rough=.18, lo=.78, hi=1.28)
    acier_("prune_a", (.075, .042, .100), rough=.30)
    acier_("argent_m", (.470, .440, .510), rough=.28, lo=.5, hi=1.5)
    braise_("mauve_a", (.560, .200, 1.0))
    braise_("mauve_b", (.850, .600, 1.0))
    mk("lune", (.560, .400, .800), .14, 0.0, lo=.70, hi=1.55, edge=1.5, scale=.30, ao=3, bump=.02, cavity=.9, genre=None)      # pierre de lune : elle brille sans eclairer
    mk("cuir_p", (.090, .040, .080), .48, 0.0, lo=.6, hi=1.9, edge=1.8, scale=.08, ao=4, bump=.08, cavity=.9, genre=None)
    mk("soie_t", (.760, .700, .800), .30, .10, lo=.60, hi=1.25, edge=1.0, scale=.05, ao=5, bump=.05, cavity=.95, genre=None)
    mk("perle", (.800, .740, .840), .16, .15, lo=.80, hi=1.15, edge=.8, scale=.1, ao=4, bump=.0, cavity=.6, genre=None)
    for n, c in (("nacre_t", (.88, .84, .93)), ("prune_a", (.20, .13, .25)), ("argent_m", (.62, .60, .68)), ("mauve_a", (.70, .42, 1)), ("mauve_b", (.90, .76, 1)), ("cuir_p", (.17, .09, .15)), ("soie_t", (.84, .80, .88)), ("perle", (.90, .86, .93))):
        M[n].diffuse_color = (*c, 1)


def enroule_fil(P, tours, rx, ry, r, mat, n=None, seg=5, phase=0.0):
    """Fil enroule autour d'un trajet P ; rx, ry : demi-axes le long du trajet."""
    n = n or int(tours * 14)
    S = spline(np.asarray(P, float), n)
    T = unit(np.gradient(S, axis=0))
    u = unit(np.cross(T, (0, 1, 0)))
    w = np.cross(T, u)
    k = np.linspace(0, 1, n)
    a = k * tours * TAU + phase
    x, y = (np.interp(k, np.linspace(0, 1, len(q)), q) for q in (rx, ry))
    return net(tube(S + u * (np.cos(a) * x)[:, None] + w * (np.sin(a) * y)[:, None], r, seg, M[mat]), 30)


# ------------------------------------------------------------------ L'arme
def aiguille_soie():
    """Aiguille d'un metre vingt : soie durcie, nacre au bord, coeur mauve ; un chas ou passe le fil ; la garde est une araignee."""
    L = []
    poignee(L, -10.0, 8.0, 1.65, "cuir_p", "argent_m", 1.3, .85)
    bagues(L, [(-11.4, 1.2, 2.6), (8.8, 1.1, 2.7)], "argent_m")
    # Pommeau : une perle tenue par quatre griffes
    L.append(net(H.blob((0, 0, -14.6), (2.7, 2.7, 2.8), "perle", sub=3), 26))
    for i in range(4):
        a = i * PI / 2 + .4
        d = A3(math.cos(a), math.sin(a), 0)
        L.append(net(pointe([d * 1.6 + (0, 0, -11.8), d * 3.0 + (0, 0, -13.6), d * 2.6 + (0, 0, -16.6)], .62, .05, "argent_m", 6, 6, None, [1, .9, .05]), 16))
    # L'araignee : corps en deux, huit pattes, les deux premieres tiennent la lame
    L.append(tailler(H.blob((0, 0, 11.6), (3.0, 3.4, 2.8), "prune_a", sub=3), 1.6, .6))
    for s in (1, -1):
        L += [net(q, 14) for q in cabochon((s * 2.6, 0, 11.6), 1.9, 2.3, "mauve_a", "argent_m", (s, 0, 0), .8, 11, .4)]
        for i, (y1, z1, y2, z2, y3, z3) in enumerate(((3.6, 14.5, 5.4, 21.0, 2.6, 27.0), (6.2, 14.6, 10.6, 18.5, 11.4, 27.0), (6.8, 12.0, 12.2, 10.5, 15.4, 16.0), (5.8, 9.6, 9.6, 4.8, 9.2, -2.0))):
            for sx in (1, -1):
                if i in (1, 3) and sx < 0:
                    continue
                x = sx * (1.3 if i in (0, 2) else 0)
                P = [(x * .6, s * 1.6, 11.4 + (1.5 - i) * .5), (x * 1.5, s * y1, z1), (x * 1.2, s * y2, z2), (x * .3, s * y3, z3)]
                L.append(net(tube(spline(P, 11), np.interp(np.linspace(0, 1, 11), [0, .3, .34, .62, .66, 1], [1.0, .82, 1.05, .70, .86, .10]), 6, M["argent_m"]), 16))
    # Le chas : deux branches, le fil au milieu
    for s in (1, -1):
        L += tranche([(0, s * 1.0, 13), (0, s * 4.4, 20.5), (0, s * 5.0, 28), (0, s * 3.2, 36), (0, s * .6, 42)], [(0, 1.5), (.5, 1.5), (1, 1.8)] , [(0, 1.5), (.5, 1.5), (1, 1.8)], [(0, 1.7), (.5, 1.35), (1, 1.6)], [(-1, .25, "nacre_t"), (-.45, .9, "prune_a"), (.0, 1.05, "argent_m"), (.4, .9, "prune_a"), (1, .25, None)], 18, angle=14)
    f = [(0, -.4, 17), (1.8, 1.6, 21), (.4, .2, 26), (-1.7, -1.4, 30), (0, .3, 35)]
    L.append(net(tube(spline(f, 26), .62, 6, M["mauve_b"]), 0))
    L.append(enroule_fil(f, 4.5, (.8, 1.1, .8), (.8, 1.1, .8), .24, "soie_t"))
    # La lame : quatre pans, tranchants de nacre, coeur qui luit
    C = [(0, 0, 40), (0, .5, 62), (0, 0, 88), (0, -.3, 124)]
    w = [(0, 3.0), (.10, 4.3), (.30, 3.9), (.70, 2.7), (.92, 1.4), (1, 0)]
    L += tranche(C, w, w, [(0, 2.2), (.10, 2.6), (.5, 2.0), (.9, .9), (1, .05)],
                 [(-1, .04, "nacre_t"), (-.52, .52, "prune_a"), (-.20, .92, "nacre_t"), (-.12, .84, "mauve_a"), (.12, .92, "nacre_t"), (.20, .92, "prune_a"), (.52, .52, "nacre_t"), (1, .04, None)], 34, angle=12)
    L.append(enroule_fil([(0, .1, 43), (0, .4, 52), (0, .4, 61)], 6.0, (2.8, 2.8, 2.5), (4.3, 4.6, 4.3), .52, "soie_t", 90, 6))
    L.append(enroule_fil([(0, .3, 64), (0, .2, 74), (0, .1, 86)], 2.2, (2.5, 2.2, 2.0), (4.3, 4.0, 3.6), .30, "mauve_b", 44, 5))
    for i, (z, y) in enumerate(((66, 4.0), (74, -3.7), (82, 3.4))):                # gouttes de rosee sur le fil
        L.append(net(H.blob((.5 * (-1) ** i, y, z), (.75, .75, .95), "perle", sub=2), 26))
    # Le fil qui pend
    P = [(0, 2.6, -13), (1.5, 6.5, -17), (-.6, 9.0, -25), (1.0, 7.0, -34), (-.4, 9.5, -42)]
    L.append(net(tube(spline(P, 22), np.linspace(.34, .16, 22), 5, M["soie_t"]), 30))
    return L


arme_seule = aiguille_soie


# ------------------------------------------------------------------ La tete
def voile_leve(v, cap):
    """Voile de mariee rabattu en arriere : bouillonne sur le sommet, chute jusqu'aux omoplates, dentelle en toile d'araignee, bord ronge."""
    n, m = 22, 49
    w, u = np.linspace(0, 1, n)[:, None], np.linspace(-1, 1, m)[None]
    a = u * np.interp(w, [0, .35, 1], [1.72, 1.40, 1.14])                           # 0 = derriere
    R = np.interp(w, [0, .12, .35, .6, 1], [8.4, 10.6, 11.4, 13.2, 17.0])
    Z = np.interp(w, [0, .10, .35, 1], [177.4, 175.6, 163.0, 126.0]) - 1.5 * np.cos(a) * (1 - w)
    dt = dechire(24, 5, (0, 6.5), 4)
    Z = Z + dt((u + 1) / 2) * w ** 4 * 1.1 + 9 * np.abs(u) ** 2.2 * w ** 2
    q = pli(a * 7 + .9 * np.sin(a * 3) + .6 * w) * (.25 + 1.35 * w)
    cy = np.interp(w, [0, .3, 1], [1.4, 2.2, 3.2])
    G = np.stack([np.sin(a) * (R + q), cy + np.cos(a) * (R * np.interp(w, [0, .3, 1], [1.0, 1.05, .92]) + q), np.broadcast_to(Z, a.shape)], 2)
    o = [coque(G, "voile", "voile_b", (0, 0, 155), .22, .55, .10, .08, 0, 54, 20, False, (0, 1, 1, 1), True, angle=30)]
    n2 = 9                                                                         # bouillonne : le voile releve, roule sur la couronne
    w, u = np.linspace(0, 1, n2)[:, None], np.linspace(-1, 1, 41)[None]
    a = u * 2.0
    bo = np.clip((1 - np.abs(u)) * 3.2, 0, 1) ** .6                               # les bouts se referment dans les cheveux
    r = 8.0 + .9 * bo + 2.6 * bo * np.clip(np.sin(w * PI), 0, 1) ** .8 + .7 * pli(a * 8 + w * 2) * np.sin(w * PI) * bo
    G2 = np.stack([np.sin(a) * r, 1.4 + np.cos(a) * r, 179.6 - 5.6 * w * (.25 + .75 * bo) - 2.6 * (1 - bo) + 1.7 * np.sin(w * PI) * bo - 1.6 * np.cos(a) + .5 * pli(a * 5 + 1) * bo], 2)
    o.append(coque(G2, "voile", None, (0, 1.4, 172), .22, .4, .10, .08, 0, 44, 8, False, (0, 0, 0, 0), True, angle=30))
    return o


def tete(k):
    v, T = tete4(k, TEINT, dict(menton=(0, -.10, -.55), menton2=(-.60, -.05, -.45), angle=(-.45, .20, -.10), joue=(-.80, .80, .05), pommette=(.34, -.46, .62), tempe=(-.40, .20, 0), nez=(-.04, -.70, -.05), base_nez=(-.08, -.15, .20), aile=(-.26, .08, .25), racine=(-.08, -.55, .20), arcade=(.04, .05, .46), bouche=(.04, 0, -.02), levre=(0, -.05, .02), coin_ext=(.26, .05, .06), coin_int=(-.05, 0, -.10), front=(0, .15, .85), haut=(0, 0, .45)), 11000, 1.0,
                 retouche=vieux(.26), iris=(.560, .360, .900), sourcil=(.420, .380, .440), levres=(.300, .085, .150), fard=(.330, .170, .420), cils=True, fronce=.05, epais=.70, regard=(0, -.03),
                 marques=traits_age(TEINT, .42) + [([(3.35 + .1 * i, -1.75 - .62 * i), (3.40 + .1 * i, -2.10 - .62 * i)], [.05, .15 - .02 * i], (.300, .120, .420), .95, False) for i in range(3)])
    cap = v.nu - 1.2
    for s in (1, -1):                                                             # longues oreilles d elfe, couchees vers l arriere, la gauche percee trois fois
        d, w_ = unit(A3(s * .78, .46, .42)), unit(A3(-s * .20, -.52, 1.0))
        w_ = unit(w_ - d * (w_ @ d))
        nn = unit(np.cross(d, w_)) * s
        nn = nn * (1 if nn[1] < 0 else -1)
        u, a = np.linspace(0, 1, 13)[:, None], np.linspace(-1, 1, 9)[None]
        W = 2.35 * np.interp(u, [0, .12, .35, .65, .88, 1], [.62, .95, 1.0, .62, .24, .02])
        C = E0 + A3(s * 7.0, 2.6, -1.7) + (d * 11.5) * u[..., None] + A3(0, .3, 1.5) * (u ** 2)[..., None]
        G = C + w_ * (a * W)[..., None] - nn * (.95 * (1 - a ** 2) * np.sin(PI * np.clip(u * .9 + .08, 0, 1)) * (1 - .4 * u))[..., None]
        T.append(tag(net(coque(G, "oreille", "oreille", tuple(E0 + (0, 6, 0)), .42, .42, .16, .10, 0, 14, 10, False, (1, 1, 0, 0), True, angle=34), 24), "head"))
        T.append(tag(net(coque(G[2:-2, 2:-2] + nn * .30, "oreille_b", None, tuple(E0 + (0, 6, 0)), .10, .1, .05, .04, 0, 8, 6, False, (0, 0, 0, 0), True, angle=34), 24), "head"))
        if s > 0:
            for i in (4, 6, 8):
                T.append(tag(anneau_(G[i, 0] + w_ * .1, tuple(nn), tuple(w_), .62, .15, "argent_m", 11, 4), "head"))
    T.append(tag(tailler(crane_cheveux(v, BLANC * .85, 7.4, 2.4, -7.0, .6, 1.0, 4.5, gonfle=.6), 2.0, .7), "head"))
    L = []
    for s in (1, -1):                                                             # tires en arriere, une vague haute au front
        for i in range(6):
            x = .10 + .15 * i
            L.append([(s * x + .06, -.66 + .11 * i, .86 - .08 * i), (s * (x + .16), -.20 + .08 * i, .95 - .13 * i), (s * (x * .8 + .20), .45, .62 - .12 * i), (s * .30, .95, .02 - .05 * i), (s * .10, 1.0, -.30)])
        for i in range(3):
            L.append([(s * .93, -.44 + .15 * i, .34 - .12 * i), (s * .98, .12 + .1 * i, .16 - .12 * i), (s * .70, .75, -.12 - .1 * i), (s * .20, 1.0, -.40)])
    T += peignees(v, cap, L, BLANC, NACRE, 1.55, 6, l0=.1, l1=.9, larg=(.25, .95, 1.05, .9, .25), ep=.46)
    for s, l in ((1, 27), (-1, 19)):                                               # deux tresses fines devant les oreilles
        P = [e0(s * 6.4, -3.6, 5.6), e0(s * 8.4, -1.6, 1.0), e0(s * 9.4, -1.8, -6.0), e0(s * 9.8, -4.0, -13.0), e0(s * 9.4, -8.2, -20.0), e0(s * 8.6, -10.2, -l - 3)]
        T += tresse(P, .78, BLANC, NACRE, pas=2.3, seed=int(5 + s), fin=.5, t="hair")
        S = spline(np.array(P), 30)
        for i in (13, 28):
            T.append(tag(bague_(S[i], [(.62, -.7), (1.0, -.55), (1.0, .55), (.62, .7), (.62, -.7)], "argent_m", 10, tuple(unit(S[min(i + 1, 29)] - S[i - 1])), 20), "hair"))
        d = unit(S[-1] - S[-3])
        T.append(tag(meche4([S[-1] - d, S[-1] + d * 2, S[-1] + d * 5], .72, BLANC, NACRE, 6, (.6, 1.1, .8, .05), dehors=(0, -1, 0), ep=.9), "hair"))
    T.append(tag(meche4([e0(1.6, -6.4, 7.8), e0(4.4, -7.6, 6.2), e0(6.6, -6.3, 2.0), e0(6.9, -6.0, -3.0), e0(6.0, -6.8, -6.6)], .62, BLANC, NACRE, 11, (.4, 1, .85, .5, .03), ep=.5), "head"))
    # Tresse geante dans le dos
    P = [e0(0, 10.6, 1.5), A3(0, 14.6, 161.0), A3(-2.0, 17.0, 146.0), A3(-5.0, 18.4, 128.0), A3(-7.0, 19.0, 110.0), A3(-8.5, 26.0, 90.0), A3(-9.5, 31.0, 70.0), A3(-7.5, 33.5, 52.0)]
    T += tresse(P, 3.3, BLANC, NACRE, pas=2.5, seed=4, fin=.55, t="hair")
    S = spline(np.array(P), 60)
    for i in (19, 33, 45, 58):
        d = unit(S[min(i + 1, 59)] - S[i - 1])
        r = float(np.interp(i / 59, np.linspace(0, 1, 8), [2.6, 3.2, 3.3, 3.2, 3.1, 2.9, 2.6, 1.5]))
        T.append(tag(net(tube(np.stack([S[i] + unit(np.cross(d, (1, 0, 0))) * math.cos(b) * r * 1.02 + unit(np.cross(d, np.cross(d, (1, 0, 0)))) * math.sin(b) * r * 1.10 + d * (1.6 * b / TAU - .8) for b in np.linspace(0, TAU * 2.2, 34)]), .46, 6, M["cuir_p"]), 28), "hair"))
    d = unit(S[-1] - S[-3])
    for i in range(5):
        b = i * TAU / 5
        q = A3(math.cos(b), math.sin(b), 0)
        T.append(tag(meche4([S[-1] - d + q * .4, S[-1] + d * 3.5 + q * 1.4, S[-1] + d * 8.5 + q * 1.0, S[-1] + d * 13 + q * .3], 1.1, BLANC * .9, NACRE, 8, (.6, 1.1, .8, .05), dehors=tuple(q), ep=.9), "hair"))
    T.append(tag(net(tube([S[40] + (-6.5, -.5, 5.0), S[40] + (5.5, 1.2, -4.0)], [.12, .42], 6, M["argent_m"]), 18), "hair"))      # une aiguille piquee dans la tresse
    T.append(tag(net(H.blob(tuple(S[40] + (6.2, 1.3, -4.6)), (1.0, 1.0, 1.0), "perle", sub=2), 26), "hair"))
    # Couronne d'epines d'argent, perles, voile
    a = np.linspace(-2.1, 2.1, 46)
    P = np.array([sur_crane(v, cap, [(math.sin(q), -math.cos(q), .72 - .30 * (1 - math.cos(q)) * .5)] * 2, .75, .75, n=2)[0] for q in a])
    for k_ in range(2):
        T.append(tag(net(tube(P + np.stack([0 * a, 0 * a, .45 * np.sin(a * 13 + PI * k_)], 1) + unit(P - E0 - (0, 2, 0)) * (.35 * np.cos(a * 13 + PI * k_))[:, None], .34, 6, M["argent_m"]), 22), "head"))
    for i, q in enumerate(np.linspace(-1.5, 1.5, 11)):
        j_ = int(np.argmin(np.abs(a - q)))
        d = unit(A3(math.sin(q) * .55, -math.cos(q) * .45 - .1, 1.0))
        l = 3.0 + 4.6 * math.exp(-(q / .62) ** 2) * (1 if i % 2 else .68)
        T.append(tag(net(pointe([P[j_] - d * .3, P[j_] + d * l * .5 + (0, -.3, 0), P[j_] + d * l], .52, .04, "argent_m", 6, 6, None, [1, .7, .03]), 14), "head"))
        if i % 2 == 0:
            T.append(tag(net(H.blob(tuple(P[j_] + unit(P[j_] - E0 - (0, 2, 0)) * .75), (.62, .62, .62), "perle", sub=2), 26), "head"))
    c = P[23] + A3(0, -1.0, -.3)
    T += tags([net(q, 14) for q in cabochon(tuple(c), 1.1, 1.6, "lune", "argent_m", (0, -1, .25), .8, 11, .34)] + [net(H.blob(tuple(c + (0, .1, -2.6)), (.45, .45, .75), "perle", sub=2), 26)], "head")
    T += tags(voile_leve(v, cap), "hair")
    for s in (1, -1):                                                             # longues boucles d'argent
        p = e0(s * 7.9, 2.4, -3.6)
        T.append(tag(net(tube([p, p + (s * .3, 0, -2.4), p + (s * .2, 0, -5.6)], [.16, .22, .06], 5, M["argent_m"]), 18), "head"))
        T.append(tag(net(H.blob(tuple(p + (s * .25, 0, -2.6)), (.48, .48, .62), "mauve_b", sub=2), 0), "head"))
    log("tete")
    return v, T


# ------------------------------------------------------------------ Petites pieces
def bobine(c, ax, r=3.3, h=3.6, mats_=("argent_m", "soie_t")):
    """Bobine de soie d'araignee : deux joues ajourees, le fil range en couches, une manivelle."""
    c, ax = np.asarray(c, float), unit(ax)
    L = [tournage(c, [(r * .30, -h * .5)] + [(r * (.80 + .06 * (i % 2) - .015 * abs(i - 5)), -h * .5 + h * (i + .5) / 11) for i in range(11)] + [(r * .30, h * .5)], mats_[1], 16, tuple(ax), 22)]
    for s in (1, -1):
        L.append(tournage(c + ax * s * h * .5, [(0, -.2 * 0), (r * 1.0, 0), (r * 1.10, s * .22), (r * 1.0, s * .50), (r * .55, s * .55), (r * .34, s * 1.05), (0, s * 1.15)], mats_[0], 16, tuple(ax), 20))
    u = unit(np.cross(ax, (.3, .4, 1)))
    q = c + ax * (h * .5 + 1.1)
    L += [net(tube([q, q + u * r * .7, q + u * r * .72 + ax * 1.5], [.42, .36, .36], 6, M[mats_[0]]), 24), net(H.blob(tuple(q + u * r * .72 + ax * 1.7), (.66, .66, .66), "mauve_b", sub=2), 0)]
    return L


def rose_(c, d, r, mat, seed=0):
    """Rose sechee : deux rangs de petales et un coeur serre."""
    g = np.random.default_rng(seed)
    c, d = np.asarray(c, float), unit(d)
    u = unit(np.cross(d, (.2, 1, .3)))
    w = np.cross(d, u)
    L = [net(tailler(H.blob(tuple(c + d * r * .45), (r * .50, r * .50, r * .62), mat, sub=2), 1.0, .7), 14)]
    for rg, (n, l, ov) in enumerate(((5, 1.25, .55), (5, 1.15, 1.05))):
        for i in range(n):
            b = (i + .5 * rg) * TAU / n + g.uniform(-.2, .2)
            o_ = u * math.cos(b) + w * math.sin(b)
            L.append(petale(tuple(c + o_ * r * .16), tuple(d + o_ * ov), tuple(-o_ * .3 + d), r * l, r * .62, mat, None, .15 + .25 * g.random(), .16, .45, 4, 4, .1))
    return L


def bouquet():
    """Le bouquet du troisieme mariage, sec, pendu tete en bas a la hanche gauche."""
    c, L = A3(19.5, -6.5, 97.0), []
    for i, (x, y, z, r) in enumerate(((2.0, -3.2, -16.0, 2.3), (5.0, -1.0, -17.5, 2.5), (3.6, 2.4, -16.0, 2.2), (1.0, -.6, -19.5, 2.4), (6.4, -3.6, -13.0, 2.0))):
        p = c + A3(x, y, z)
        L.append(net(tube([c + A3(x * .12, y * .12, 3.0 + i * .4), c + A3(x * .10, y * .10, -4), p + (0, 0, 1.0)], [.30, .26, .22], 5, M["tige"]), 20))
        L += rose_(p, (x * .06, y * .08, -1), r, ("rose_s", "rose_m")[i % 2], i)
        L.append(petale(tuple(c + A3(x * .6, y * .6, -9.5)), (x * .14 + .3, y * .2, -.8), (1, 0, .4), 4.4, 1.3, "tige", None, .3, .14, .3, 6, 5, .1))
    for z in (-1.4, -2.6, -3.8):
        L.append(anneau_(c + (0, 0, z), (1, 0, 0), (0, 1, 0), 1.15, .42, "ruban_m", 13, 5))
    return L


def araignee(c, n, h, s=1.0):
    """Broche : une araignee d'argent agrippee, ventre mauve."""
    c, n = np.asarray(c, float), unit(n)
    h = unit(np.asarray(h, float) - n * (np.asarray(h, float) @ n))
    l = np.cross(h, n)
    P = lambda x, y, z: c + (l * x + h * y + n * z) * s
    L = [net(q, 14) for q in cabochon(tuple(P(0, -2.2, 1.2)), 2.1 * s, 2.7 * s, "mauve_a", "argent_m", tuple(n), 1.3 * s, 12, .42 * s)]
    L += [net(tailler(H.blob(tuple(P(0, 1.2, 1.3)), (1.35 * s,) * 3, "argent_m", sub=2), 1.0, .5), 16)] + [net(H.blob(tuple(P(x, 2.3, 1.9)), (.30 * s,) * 3, "mauve_b", sub=1), 0) for x in (.45, -.45)]
    for k in (1, -1):
        for i, (x1, y1, x2, y2) in enumerate(((2.8, 4.0, 4.2, 8.0), (4.2, 2.6, 7.6, 4.0), (4.2, .2, 8.0, -2.4), (3.0, -1.6, 5.4, -7.4))):
            L.append(net(tube(spline([P(k * .8, 1.6 - .4 * i, 1.2), P(k * x1, y1, 3.0), P(k * x2 * .92, y2 * .8, 1.6), P(k * x2, y2, .1)], 9), np.interp(np.linspace(0, 1, 9), [0, .45, .5, 1], [.42, .34, .44, .08]) * s, 5, M["argent_m"]), 18))
    return L


# ------------------------------------------------------------------ Le champion
def dessins():
    x, y, pl = plan2()
    r, a = np.hypot(x, y), np.arctan2(y, x)                                         # toile d'araignee
    L = [pl(np.abs(((a / TAU * 14) % 1) - .5) * r * TAU / 14 - .011)]
    for i, R in enumerate((.16, .30, .45, .61, .78, .95)):
        s = np.abs(((a / TAU * 14 + .5) % 1) - .5)
        L.append(pl(np.abs(r - R * (1 - .10 * (1 - (2 * s) ** 2) * 1.0)) - .011))
    motif("toile", np.where(r < 1.0, np.max(L, 0), 0))
    x, y, aa = toile_(512, 2.0)                                                     # dentelle : fleurs a cinq petales et mailles
    r, a = np.hypot((x % 1) - .5, (y % 1) - .5), np.arctan2((y % 1) - .5, (x % 1) - .5)
    f = r - .20 * (1 + .45 * np.cos(a * 5))
    x2, y2 = (x + .5) % 1 - .5, (y + .5) % 1 - .5
    m = np.minimum(np.abs(np.abs(x2) - np.abs(y2)), np.hypot(x2, y2) - .07)
    motif("dentelle", np.maximum(np.clip((.028 - np.abs(f)) / aa + .5, 0, 1), np.clip((.012 - m) / aa + .5, 0, 1) * (r > .30)))


def champion53():
    reset()
    rig("Quinn")
    dessins()
    taches("usure", 6)
    mats3(robe=S_((.680, .655, .760), lo=.70, hi=1.26), robe_b=S_((.470, .420, .570), lo=.62, hi=1.4), tulle=S_((.360, .300, .420), lo=.60, hi=1.45), voile=S_((.700, .670, .800), lo=.72, hi=1.22), voile_b=S_((.500, .420, .570)), dentelle=S_((.420, .360, .460), lo=.65, hi=1.35), ruban_m=S_((.230, .090, .320), lo=.55, hi=1.6),
          legging=S_((.070, .046, .080), lo=.6, hi=1.7), fil=S_((.330, .230, .420)), cuirb=CUIR_((.105, .046, .092)), botte=CUIR_((.076, .034, .066)), gant=CUIR_((.120, .055, .105)), rose_s=S_((.300, .110, .170), lo=.5, hi=1.7), rose_m=S_((.420, .270, .360), lo=.5, hi=1.6), tige=S_((.120, .100, .060)), oreille=S_((.640, .470, .480), lo=.7, hi=1.25), oreille_b=S_((.420, .230, .270), lo=.7, hi=1.3))
    matieres_()
    brode("robe", "dentelle", 11.0, (.400, .320, .540), None, .0, .85)
    brode("robe", "usure", 26.0, (.420, .370, .520), None, .0, .40)
    brode("robe_b", "usure", 22.0, (.270, .210, .300), None, .0, .55)
    brode("tulle", "usure", 20.0, (.230, .170, .280), None, .0, .6)
    brode("dentelle", "dentelle", 6.5, (.760, .710, .800), None, .0, .9)
    brode("legging", "usure", 14.0, (.032, .020, .040), None, .0, .6)
    bd.PLANS.clear()
    bd.PLANS.update(robe=6.0, robe_b=6.0, tulle=6.0, cuirb=5.0, botte=4.5)
    o = []
    k = Chair(o, "femme", {"chest": .92, "neck": .92, "spine": .88, "upper": .90, "fore": .92, "mi": .93, "thigh": .93, "shin": .92})
    carrure(k, 1.4, 1.03)
    v, T = tete(k)
    tv, D = k.vt, k.T
    # Col haut de dentelle, empiecement
    q = peau_torse(k, "dentelle", 129, 152, 17, 14, .5, .40)
    o.append(q)
    o.append(col_montant(147.5, 156.2, 6.4, 6.0, "dentelle", "robe", y=.9, h=lambda u: .7 * pli(u * 60) + 1.0 * np.cos(u * TAU), ep=.4, bord=.5))
    o.append(tag(anneau_((0, .9, 151.4), (1, 0, 0), (0, 1, 0), 6.75, .50, "ruban_m", 33, 6), "neck"))
    c = A3(0, -6.6, 151.0)
    o += tags([net(q, 14) for q in cabochon(tuple(c), 1.3, 1.6, "lune", "argent_m", (0, -1, .1), .7, 11, .36)], "neck")
    # Corset : baleines, lacage mauve devant et derriere
    haut = lambda a: 133.0 + 3.2 * np.exp(-((np.abs(a) - .62) / .34) ** 2) - 2.4 * np.exp(-(a / .16) ** 2) - 1.5 * sstep(1.5, 2.6, np.abs(a))
    bas = lambda a: 99.0 - 6.5 * np.exp(-(a / .36) ** 2) - 3.0 * np.exp(-((np.abs(a) - PI) / .4) ** 2)
    G = corsage(k, D, haut, bas, "robe", "robe_b", 1.6, .7, 0, .5, None, .6, lisse=1.2)
    N_ = lambda p: (p - (0, -1.0, p[2])) * (1, 1, 0)
    sur_ = lambda a, w, off=.9: (lambda p: p + unit((p - (0, -1.0, p[2])) * (1, 1, 0)) * off)(bil(G, np.array([[(a + PI) / TAU]]), np.array([[w]]))[0, 0])
    for a in (-1.55, -1.05, -.55, .55, 1.05, 1.55, 2.05, -2.05, 2.6, -2.6):
        P = np.array([sur_(a * (1 - .10 * t), t, .55) for t in np.linspace(.05, .95, 14)])
        o.append(tag(net(tube(P, .34, 5, M["robe_b"]), 28), "auto"))
    for cen, n_, dx in ((0.0, 7, .115), (PI, 6, .135)):
        for i in range(n_):
            w0, w1 = .10 + .80 * i / n_, .10 + .80 * (i + 1) / n_
            for s in (1, -1):
                o.append(tag(net(tube([sur_(((cen + s * dx + PI) % TAU) - PI, w0, .8), sur_(((cen + PI) % TAU) - PI, (w0 + w1) / 2, 1.35), sur_(((cen - s * dx + PI) % TAU) - PI, w1, .8)], .27, 5, M["ruban_m"]), 28), "auto"))
                o.append(tag(net(H.blob(tuple(sur_(((cen + s * dx + PI) % TAU) - PI, w0, .75)), (.42, .42, .42), "argent_m", sub=1), 18), "auto"))
    # Harnais de chasse par-dessus : ceinture, bretelle, trois alliances sur une chaine
    o.append(bague(tv, D, 106.5, 1.5, .10, .4, "cuirb", "argent_m", 2.0, .6, t="belly"))
    p = tv.onto(D, [(3.4, 0, 106.6)], (0, -1, 0), 3.0)[0]
    o += tags(boucle4(p, (0, -1, 0), (0, 0, 1), 3.6, 3.0, "argent_m", .42), "belly")
    P = [tv.onto(D, [(x, 0, z)], (0, -1, 0), 1.7)[0] for x, z in ((-7.4, 143.5), (-5.0, 137.5), (0, 134.0), (5.0, 137.5), (7.4, 143.5))]
    o += tags(chaine_(P, .46, "argent_m", seg=4, m=8), "chest")
    for i, x in enumerate((-1.7, 0, 1.7)):
        p = tv.onto(D, [(x, 0, 133.2 - .9 * (i == 1))], (0, -1, 0), 2.6)[0]
        o.append(tag(anneau_(p, (math.cos(.4 * (i - 1)), math.sin(.4 * (i - 1)), 0), (0, 0, 1), 1.05, .24, ("or_a", "argent_m", "or_a")[i], 15, 5), "chest"))
    # Jupes : tulle long derriere, robe dechiree, basques de dentelle
    dt, dr = dechire(40, 3, (0, 8.0), 9), dechire(34, 9, (0, 7.0), 7)
    dos = lambda a: .5 - .5 * np.cos(a)
    o.append(jupe([(13.6, 101), (18.6, 90), (24.5, 68), (29.5, 46)], 9, 2.4, "tulle", None, 1.55, .30, .84, -1.0, 4, .3, .8, 20, 100, ourlet=lambda a: dt((a % TAU) / TAU) * 1.1 + 13 * (1 - dos(a)) - 9 * dos(a) ** 2, wave=.55, nv=18, nu=80))
    o.append(jupe([(14.6, 102), (20.2, 90), (26.0, 74), (30.5, 58)], 7, 2.8, "robe", "robe_b", 2.10, .42, .84, -1.0, 7, .45, .9, 20, 100, doublure="robe_b", ourlet=lambda a: dr((a % TAU) / TAU) * 1.0 + 8 * (1 - dos(a)) - 6 * dos(a) ** 2, wave=.50, nv=18, nu=76))
    o.append(jupe([(15.0, 102.5), (19.5, 95), (22.8, 85)], 11, 1.5, "dentelle", "robe", .9, .12, .84, -1.0, 2, .35, .8, 12, 90, ourlet=lambda a: 1.4 * np.abs(np.sin(a * 7)) - 2.0, wave=.3, nv=9, nu=64))
    obi(k, 101.0, 1.5, "ruban_m", None, 2.4, .7, "pelvis", 56)
    o += noeud((0, 15.4, 100.5), "robe", "robe_b", 1.25, "pelvis", (30, 44), 1, 3.6)
    o += tags(bouquet(), "pelvis", .08)
    # Manches : ballon a droite, ballon creve a gauche, cuir dessous
    k.membre(gaine(k.vb, k.A, k.b, k.a, (-.05, .75), .55, "dentelle", None, 0, 0, (), 16, 30, .3, nv=9), "auto", "r")
    k.membre(fourreau(k.b, k.a, (.34, 1.14), ([.34, .42, .62, .84, 1.02, 1.14], [5.4, 7.2, 9.4, 9.8, 7.6, 3.6]), "robe", "robe_b", 9, .9, 22, 48, .4, .8, (1, 0), ((.42, .08, 40, .6),), seed=5, nv=18), "auto", "r")
    k.membre(gaine(k.vb, k.A, k.b, k.a, (-.05, 1.02), .8, "cuirb", None, 2, .3, ((.10, .10, 44, .5),), 18, 32, .45, nv=11), "auto", "l")
    dg, fg, lg = repere(k.b, k.a)
    for i in range(9):                                                              # le ballon gauche ne tient plus qu'en lanieres
        a = -PI + TAU * i / 9 + .12 * math.sin(i * 5)
        r_ = lambda t: float(np.interp(t, [.30, .50, .72, .92, 1.10], [5.6 + (i % 3) * 1.8, 8.6, 9.6, 8.2, 3.8]))
        t0 = (.40, .30, .52, .34)[i % 4]
        P = [k.b + (k.a - k.b) * t + (fg * math.cos(a + .25 * (1.1 - t)) + lg * math.sin(a + .25 * (1.1 - t))) * r_(t) for t in (1.10, .92, .72, .52, t0)]
        k.membre(ruban(P, 2.5, "robe" if i % 3 else "robe_b", None, tuple(np.cross(dg, fg * math.cos(a) + lg * math.sin(a))), "auto", 0, .3, .2, 13, [.7, 1.05, 1.1, .8, .08], vrille=[0, 0, .15 * (-1) ** i, .4 * (-1) ** i], dehors=tuple((k.a + k.b) / 2)), "auto", "l")
    q = k.vb                                                                        # epauliere de cuir, l'araignee dessus
    R_ = np.maximum(np.hypot((q.X - k.a[0] - 1.0) / 1.05, (q.Y - k.a[1])) - 7.0, k.a[2] - 2.4 - q.Z).astype(np.float32)
    k.membre(net(tailler(plaque(q, k.A, 3.3, 4.3, R_, "cuirb", 1600, .4), 3.2, .7), 16), "pad_l", "l")
    k.membre(net(filet(q, k.A, 4.2, R_ + .5, .40, "argent_m", 900), 20), "pad_l", "l")
    n_ = unit(A3(.50, -.42, .76))
    p = q.onto(k.A, [k.a + (0, 0, .5)], tuple(n_), 4.4)[0]
    for s_ in araignee(p, n_, (-.4, -.2, .8), 1.05):
        k.membre(s_, "pad_l", "l")
    # Avant-bras : dentelle a droite, gantelet de cuir a gauche, une bobine de chaque cote
    k.membre(gaine(k.vb, k.A, k.c, k.b, (.0, 1.05), .55, "dentelle", "robe_b", 0, 0, (), 20, 32, .3, .5, (1, 0), nv=12, far=16), "lowerarm_l", "r")
    k.membre(gaine(k.vb, k.A, k.c, k.b, (.02, .94), ([.02, .4, .94], [.8, 1.0, 1.4]), "cuirb", "argent_m", 0, 0, (), 18, 34, .6, .5, (1, 1), nv=10, far=16), "lowerarm_l", "l")
    for t in (.14, .40):
        anneau_membre(k, k.vb, k.A, k.c, k.b, t, .75, 1.35, "cuir_p", None, .5, .3, "lowerarm_l", "lr", 28, far=16)
    p, n_, d_ = sur_bras(k, .27, 1.55, 6.8)
    k.membre(tailler(poutre([p - n_ * 3.6 - d_ * 3.0, p - n_ * 3.6, p - n_ * 3.6 + d_ * 3.0], [2.2, 2.6, 2.2], [.9], "cuirb", tuple(n_), 4, 10, 5, 20), 2.0, .5), "lowerarm_l", "lr")
    for q in bobine(p, np.cross(d_, n_), 3.4, 3.8):
        k.membre(q, "lowerarm_l", "lr")
    o.append(main_(k, -1, "chair", TEINT, 0, .36))
    o.append(poing_g(k, "chair", TEINT, 0, .36))
    # Jambes : collants sombres, cuissardes lacees, porte-aiguilles
    A_, B_ = k.g, k.h
    lg_ = gaine(k.vj, k.L, A_, B_, (-.10, 1.06), .6, "legging", None, 3, .3, ((.05, .12, 40, .5), (.9, .1, 40, .5)), 28, 44, .4, nv=20)
    for a_ in (1.57, PI - .15):
        k.membre(couture_sur(lg_, A_, B_, a_, .32, .92, pas=2.1, l=1.2), "auto")
    k.membre(lg_)
    F = chausse(k, "botte", "sombre", 66, 0, 1.08)
    semelle(k, F, "sombre", 2.6)
    zg = lambda z: enroule(k.vj, F, k.p, k.h, np.array([[-.30, .30]]), np.array([[(z - k.p[2]) / (k.h[2] - k.p[2])]]), 1.0, 20, 0)[0]
    Z = np.linspace(16, 60, 11)
    for i in range(10):
        a, b = zg(Z[i]), zg(Z[i + 1])
        for P in ((a[0], (a[0] + b[1]) / 2 + (0, -.5, 0), b[1]), (a[1], (a[1] + b[0]) / 2 + (0, -.5, 0), b[0])):
            k.membre(net(tube(P, .26, 5, M["soie_t"]), 28), "auto")
        for q in a if i % 2 == 0 else ():
            k.membre(net(H.blob(tuple(q), (.56, .56, .56), "argent_m", sub=1), 18), "auto")
    G_ = [(66.0, 2.0, "cuirb", "argent_m", 1.4), (41.0, 1.1, "cuir_p", None, 1.0), (24.0, 1.1, "cuir_p", None, 1.0)]
    for z, l, m_, tr, of in G_:
        anneau_membre(k, k.vj, F, k.p, k.h, (z - k.p[2]) / (k.h[2] - k.p[2]), l, of, m_, tr, .55, .35, "auto", "lr", 36, .3)
    piece_jambe(k, F, 42.5, 56.5, -.95, .95, "cuirb", "argent_m", 1.6, "l", "auto", 13, 7, .7, .45, bombe=.7)
    m0 = k.h + (k.g - k.h) * .36                                                    # cuisse droite : aiguilles de rechange
    d = unit(A3(.90, -.42, 0))
    u = np.cross((0, 0, 1), d)
    for t in (.26, .44):
        c_ = k.h + (k.g - k.h) * t
        anneau_membre(k, k.vj, k.L, k.g, k.h, 1 - t, 1.0, 1.2, "cuirb", None, .5, .3, "thigh_l", "r", 34)
    p0 = k.vj.onto(k.L, [m0], tuple(d), 1.6)[0]
    k.membre(tailler(poutre([p0 - (0, 0, 7), p0, p0 + (0, 0, 5)], [2.4, 3.3, 3.6], [.9, 1.2, 1.1], "cuirb", tuple(d), 4, 12, 6, 20), 2.4, .5), "thigh_l", "r")
    for i in range(4):
        b = p0 + u * (i - 1.5) * 1.5 + d * (.5 + .5 * (i % 2))
        k.membre(net(tube([b - (0, 0, 3), b + (0, 0, 8.0 + 1.2 * (i % 2)), b + (0, 0, 9.5 + 1.2 * (i % 2))], [.42, .42, .12], 6, M["nacre_t"]), 14), "thigh_l", "r")
        k.membre(net(H.blob(tuple(b + (0, 0, 10.0 + 1.2 * (i % 2))), (.75, .75, .75), "perle", sub=1), 24), "thigh_l", "r")
    for a_ in (1.55, PI - .02):                                                     # coutures de la botte, dehors et derriere
        P = np.array([enroule(k.vj, F, k.p, k.h, np.array([[a_]]), np.array([[(z - k.p[2]) / (k.h[2] - k.p[2])]]), .95, 20, 0)[0, 0] for z in np.linspace(13, 62, 26)])
        k.membre(tirets(P, lambda p: (p - (k.p + k.g) / 2) * (1, 1, 0), "fil", 1.9, 1.15, .17), "auto")
    allege(o, ("botte",), .45)
    allege(o, ("robe",), .72)
    allege(o, ("tulle", "dentelle", "legging", "cuirb"), .62)
    leger(o, ("rose_s", "rose_m"), .42)
    allege(T, ("voile",), .62)
    allege(T, ("crin",), .75)
    for c_ in (-1, 1):
        W = aiguille_soie()
        allege(W, ("argent_m", "soie_t", "mauve_b", "perle", "cuir_p"), .5)
        o += [to_hand(q, c_) for q in W]
    log("corps")
    return o, T


if __name__ == "__main__":
    principal2(globals())
