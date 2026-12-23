"""Viperine, la Fiole Noire : assassin de Sel-Morne, alchimiste du marais, dame-jeanne de poison dans le dos et seringue-dague (voir CHAMPIONS_60.md, 57).

Lancer : pool.ps1 'h_viperine:croquis57' | 'h_viperine:champion57' | 'h_viperine:arme57'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from lot55 import *

brancher(sys.modules[__name__])
_coque = bd._coque
SQUELETTE = "Quinn"
TEINT = (.430, .330, .185)
VERT, ACIDE = A3(.040, .105, .022), A3(.270, .520, .045)


# ------------------------------------------------------------------ Matieres
def matieres_():
    matieres()
    acier_("laiton_v", (.330, .235, .070), rough=.36, lo=.45, hi=1.7)
    acier_("vert_gris", (.120, .190, .120), rough=.55, lo=.5, hi=1.7)
    acier_("acier_v", (.070, .078, .076), rough=.32, lo=.5, hi=1.9)
    braise_("poison", (.230, 1.0, .010))
    braise_("poison_b", (.700, 1.0, .280))
    mk("verre_v", (.060, .210, .040), .10, .25, lo=.45, hi=2.0, edge=2.4, scale=.05, ao=4, bump=.0, cavity=.7, genre=None)
    mk("fume", (.030, .040, .034), .08, .35, lo=.4, hi=2.6, edge=2.4, scale=.05, ao=3, bump=.0, cavity=.6, genre=None)
    mk("caout", (.040, .050, .046), .30, .10, lo=.5, hi=2.4, edge=1.9, scale=.05, ao=6, bump=.05, cavity=.9, genre=None)
    mk("cuir_v", (.115, .066, .034), .5, 0.0, lo=.55, hi=1.9, edge=1.7, scale=.08, ao=4, bump=.08, cavity=.9, genre=None)
    mk("osier", (.300, .200, .085), .6, 0.0, lo=.5, hi=1.7, edge=1.4, scale=.10, ao=4, bump=.08, cavity=.9, genre=None)
    for n, c in (("tranchant", (.72, .76, .74)), ("laiton_v", (.52, .40, .15)), ("vert_gris", (.26, .36, .26)), ("acier_v", (.15, .17, .165)), ("poison", (.45, 1, .10)), ("poison_b", (.78, 1, .45)), ("verre_v", (.16, .40, .12)), ("fume", (.08, .10, .09)), ("caout", (.085, .10, .095)), ("cuir_v", (.21, .13, .07)), ("osier", (.45, .32, .16))):
        M[n].diffuse_color = (*c, 1)


# ------------------------------------------------------------------ L'arme
def seringue():
    """Seringue-dague : piston a poignee en T, cage de laiton, cylindre de verre plein de poison, aiguille large comme une lame, taillee en biseau."""
    L = []
    poignee(L, -10.5, 8.5, 1.75, "cuir_v", "laiton_v", 1.5, .92)
    bagues(L, [(-11.6, 1.2, 2.7), (9.4, 1.1, 2.9)], "laiton_v")
    L.append(net(tube([(0, 0, -12), (0, 0, -21.5)], [1.0, 1.0], 8, M["acier_v"]), 20))       # tige du piston
    L.append(tailler(poutre([(0, -6.4, -22.4), (0, 0, -21.6), (0, 6.4, -22.4)], [1.5, 1.9, 1.5], [1.3, 1.6, 1.3], "laiton_v", (0, 0, 1), 4, 10, 10, 18), 2.4, .5, 14))
    for y in (-7.0, 7.0):
        L.append(net(H.blob((0, y, -22.5), (1.7, 1.2, 1.8), "caout", sub=2), 18))
    # Garde : deux anneaux pour les doigts, plateau
    for s in (1, -1):
        L.append(anneau_((0, s * 5.6, 12.4), (0, 1, 0), (0, 0, 1), 3.3, .85, "laiton_v", 21, 6))
    L.append(tournage((0, 0, 11.6), [(0, 0), (3.6, 0), (5.2, .7), (5.4, 1.8), (4.6, 2.6), (0, 2.6)], "acier_v", 16, (0, 0, 1), 18))
    # Cylindre : liquide lumineux, verre, piston, graduations
    L.append(tournage((0, 0, 14.0), [(0, 0), (3.7, 0), (3.7, 5.5), (0, 5.5)], "caout", 14, (0, 0, 1), 20))
    L.append(tournage((0, 0, 19.4), [(0, 0), (3.75, 0), (3.85, 2), (3.85, 22), (3.2, 25.5), (0, 25.6)], "poison", 16, (0, 0, 1), 20))
    for z in (18.6, 45.0):
        L.append(tournage((0, 0, z), [(3.7, -.9), (4.7, -.7), (4.9, 0), (4.7, .7), (3.7, .9)], "laiton_v", 16, (0, 0, 1), 18))
    for i in range(4):                                                            # cage
        b = i * TAU / 4 + PI / 4
        d = A3(math.cos(b), math.sin(b), 0)
        L.append(net(tube(spline([d * 4.5 + (0, 0, 13.6), d * 5.0 + (0, 0, 18), d * 5.0 + (0, 0, 44), d * 4.2 + (0, 0, 49.5)], 9), .62, 6, M["laiton_v"]), 20))
    for i in range(8):                                                            # graduations sur les deux faces
        for s in (1, -1):
            w = 1.9 if i % 4 == 0 else 1.1
            a = np.linspace(-w / 3.9, w / 3.9, 4)
            L.append(net(tube(np.stack([s * np.cos(a) * 3.98, np.sin(a) * 3.98 + 0 * a, 0 * a + 22.5 + 2.6 * i], 1), .17, 4, M["fume"]), 0))
    g = np.random.default_rng(3)
    for i in range(16):                                                           # bulles collees au verre
        b, r = g.uniform(0, TAU), g.uniform(.25, .75)
        L.append(net(H.blob((math.cos(b) * 3.75, math.sin(b) * 3.75, 21 + 23 * g.uniform(0, 1) ** .6), (r, r, r), "poison_b", sub=1), 0))
    # Nez de laiton, crochets de vipere
    L.append(tournage((0, 0, 46.0), [(4.4, 0), (4.6, 1.5), (3.6, 4.5), (3.0, 6.0), (3.0, 7.4), (2.0, 9.5), (1.6, 13.0), (0, 13.0)], "laiton_v", 14, (0, 0, 1), 18))
    for s in (1, -1):
        C = [(0, s * 2.6, 49.0), (0, s * 7.4, 53.0), (0, s * 9.2, 60.0), (0, s * 7.2, 68.5)]
        L += tranche(C, [(0, 1.9), (.4, 1.6), (1, 0)], [(0, 1.9), (.4, 1.6), (1, 0)], [(0, 1.4), (.5, 1.0), (1, .05)], [(-1, .1, "tranchant" if s < 0 else "acier_v"), (0, 1, "acier_v" if s < 0 else "tranchant"), (1, .1, None)], 18, angle=14)
        L += [net(q, 14) for q in cabochon((s * 3.1, 0, 52.7), 1.2, 1.5, "poison", "acier_v", (s, 0, 0), .6, 10, .35)]
    # Aiguille-lame : gorge creuse ou court le poison, bout en biseau
    C = [(0, 0, 55), (0, 0, 78), (0, -.2, 98), (0, -1.2, 117)]
    L += tranche(C, [(0, 2.2), (.10, 3.6), (.45, 3.0), (.74, 2.5), (.82, 2.4), (1, 0)], [(0, 2.2), (.10, 3.6), (.45, 3.0), (.80, 2.6), (1, .10)], [(0, 1.5), (.15, 1.35), (.7, 1.0), (1, .06)],
                 [(-1, 0, "tranchant"), (-.56, .72, "acier_v"), (-.20, 1.0, "poison"), (.20, 1.0, "acier_v"), (.56, .72, "tranchant"), (1, 0, None)], 44, angle=12)
    for i, z in enumerate((62.5, 68.0, 73.5)):                                    # trous d'injection
        for s in (1, -1):
            L.append(tournage((s * 1.05, 0, z), [(.55, 0), (1.05, 0), (1.05, .42), (.55, .42)], "laiton_v", 8, (s, 0, 0), 16))
    L.append(net(H.blob((0, -1.5, 121.5), (.75, .75, 1.35), "poison_b", sub=2), 0))      # la goutte
    P = [(0, 5.0, 14.5), (.4, 9.5, 10.0), (.2, 11.0, 0), (0, 8.4, -10), (0, 2.2, -12.0)]     # un petit tuyau de retour, qui protege la main
    L.append(net(tube(spline(P, 18), .80, 7, M["caout"]), 24))
    for i in (0, 17):
        L.append(net(H.blob(tuple(spline(P, 18)[i]), (1.2, 1.2, 1.2), "laiton_v", sub=2), 18))
    return L


arme_seule = seringue


# ------------------------------------------------------------------ La tete
def lunette(c, n, haut, r, verre):
    """Un oculaire : bague de laiton a vis, verre bombe."""
    c, n = np.asarray(c, float), unit(n)
    L = [bague_(c, [(r * .86, -1.5), (r * 1.10, -1.3), (r * 1.16, -.4), (r * 1.16, .5), (r * 1.02, .9), (r * .86, .8), (r * .86, -1.5)], "laiton_v", 18, tuple(n), 18)]
    L += [net(q, 0) for q in cabochon(tuple(c + n * .25), r * .92, r * .92, verre, None, tuple(n), .9, 16)]
    h = unit(np.asarray(haut, float) - n * (np.asarray(haut, float) @ n))
    e = np.cross(h, n)
    for a in (.8, 2.3, 3.9, 5.5):
        L.append(net(H.blob(tuple(c + (h * math.sin(a) + e * math.cos(a)) * r * 1.13 + n * .5), (.34, .34, .34), "acier_v", sub=1), 16))
    return L


def coiffure(v):
    r = np.random.default_rng(57)
    cap = v.nu - 1.1
    T = [tag(tailler(crane_cheveux(v, VERT, 6.8, 1.6, -7.4, .7, 1.2, 4.0, gonfle=.5, faces=3400), 2.0, .8), "head")]
    n = 40
    for i in range(n):                                                             # meches grasses, collees au crane puis pendantes
        a = math.radians(28 + 304 * (i + .5 * r.uniform(-1, 1)) / (n - 1))
        s, c = math.sin(a), -math.cos(a)
        x0 = .12 + .10 * s
        q = sur_crane(v, cap, [(x0, -.30 + .25 * c, 1.02), (x0 * .4 + s * .55, c * .52, .86), (s * .96, c * .94, .30)], .1, 1.0 + .5 * r.random(), n=6)
        l = np.interp(abs(math.degrees(a) - 180), [0, 70, 120, 152], [9.5, 13.0, 16.5, 11.0]) * r.uniform(.60, 1.30)
        if a > PI:
            l *= .72                                                               # plus court a droite, coupe au jugé
        p = q[-1]
        out = unit(A3(s, c * .8, 0))
        P = np.vstack([q, [p + out * .8 - (0, 0, 3.0), p + out * (1.0 + r.uniform(-.5, .8)) - (0, 0, 3 + l * .5), p + out * r.uniform(-.8, 1.2) + A3(r.uniform(-1, 1), 0, -3 - l)]])
        k = r.uniform(.7, 1.7)
        T.append(tag(meche4(P, 1.30 * r.uniform(.6, 1.35), VERT * k, VERT * k + (ACIDE - VERT * k) * r.uniform(.25, 1), 13, (.3, 1, 1.1, 1.0, .8, .45, .04), ep=.42, vrille=r.uniform(-.5, .5)), "head"))
    for x, l, w in ((.4, 7.6, .75), (1.9, 6.2, .62), (-1.4, 8.4, .55), (-3.0, 6.4, .7)):      # frange en stalactites
        T.append(tag(meche4([e0(x * .5 + .8, -3.6, 10.0), e0(x * .9 + .5, -6.8, 8.0), e0(x, -8.4, 4.6), e0(x * 1.05 - .3, -8.9, 9.0 - l)], w, VERT * 1.5, ACIDE, 9, (.4, 1, .9, .5, .03), ep=.5), "head"))
    # Chignon defait, traverse d'une eprouvette
    B_ = e0(-1.4, 8.4, 11.6)
    for i in range(9):
        a = i * 2.4
        u, w = unit(A3(math.cos(a), .2, math.sin(a))), unit(A3(-math.sin(a), .3, math.cos(a)))
        P = [B_ + (u * math.cos(b) + w * math.sin(b)) * (3.0 + .5 * math.sin(b * 2 + i)) + A3(0, .9 + .3 * i % 1.1, 0) for b in np.linspace(0, 3.6, 8)]
        k = r.uniform(.8, 1.9)
        T.append(tag(meche4(P, 1.35, VERT * k, ACIDE * .8, 10, (.3, 1, 1, .9, .1), axe=tuple(B_), ep=.7), "head"))
    q = H.blob(tuple(B_ + (0, .5, 0)), (3.0, 2.6, 3.0), "crin", sub=2)
    set_col(q, "peint", np.tile((*VERT, 0), (len(q.data.vertices), 1)).astype(np.float32))
    T.append(tag(net(q, 24), "head"))
    d = unit(A3(-.80, .12, .52))
    T += tags([tournage(B_ - d * 8.0, [(0, 0), (.9, .3), (1.05, 1.2), (1.05, 6.8)], "poison", 9, tuple(d), 20), tournage(B_ - d * 1.4, [(1.05, 0), (1.05, 8.4), (1.35, 8.6), (1.35, 9.3), (0, 9.3)], "verre_v", 9, tuple(d), 20), tournage(B_ + d * 7.6, [(1.0, 0), (.85, 2.2), (0, 2.3)], "cuir_v", 8, tuple(d), 20)], "head")
    return T


def tete(k):
    F = dict(pommette=(.45, -.45, .30), joue=(-.70, .35, .10), angle=(-1.15, .25, .45), menton=(0, .05, .45), menton2=(-.85, .05, .30), tempe=(-.15, .1, 0), nez=(-.10, -.85, -.10), base_nez=(-.15, -.15, .05), aile=(-.18, -.05, -.05), racine=(-.05, -.30, .20), arcade=(0, .10, .30), bouche=(.20, -.05, .25), levre=(0, -.22, .10),
             coin_ext=(.05, 0, -.10), coin_int=(-.05, 0, .05), front=(0, .20, .70))
    ri = tuple(np.array(TEINT) * (.42, .46, .40))
    v, T = tete4(k, TEINT, F, 9500, 1.0, iris=(.35, .95, .08), iris_g=(.75, 1.0, .40), sourcil=(.050, .110, .030), levres=(.110, .150, .050), fard=(.120, .160, .050), cils=False, fronce=.10, epais=.80, regard=(.05, .02), taches=16,
                 marques=[([(2.0, -1.15), (3.2, -1.75), (4.9, -1.15)], [.04, .22, .03], (.200, .130, .120), .70, True), ([(1.70, -2.5), (2.70, -4.2), (3.60, -5.6)], [.02, .11, .02], ri, .65, True), ([(4.6, -3.0), (5.0, -4.8), (4.6, -6.6)], [.02, .16, .02], ri, .50, True),
                          ([(-5.2, -2.2), (-5.5, -4.2), (-5.0, -6.8), (-5.2, -8.6)], [.10, .15, .10, .02], (.200, .520, .040), .80, False), ([(-4.5, -2.0), (-4.7, -3.4)], [.08, .02], (.200, .520, .040), .75, False),
                          ([(2.95, -5.35), (3.7, -5.05), (4.3, -4.5)], [.05, .07, .01], (.080, .100, .040), .85, False)])
    T += coiffure(v)
    # Lunettes : oculaire droit en place, oculaire gauche releve sur le front
    L = lunette(e0(-3.35, -7.7, .15), (-.24, -1, .02), (0, 0, 1), 2.75, "fume")
    c, n = e0(3.7, -8.2, 5.7), unit(A3(.22, -.80, .62))
    L += lunette(c, n, (0, .6, .8), 2.75, "fume")
    for s, z in ((-1, .15), (1, .15)):                                            # monture de cuir qui suit l'orbite
        a = np.linspace(0, TAU, 25)
        P = np.array([v.onto(v.nu, [tuple(e0(s * 3.35 + math.cos(b) * 3.35, -30, z + math.sin(b) * 3.15))], (0, -1, 0), .45)[0] for b in a])
        L.append(net(tube(P, .62, 6, M["cuir_v"]), 24))
    L.append(net(tube([e0(3.0, -8.4, 3.2), e0(3.4, -9.0, 3.6), e0(3.5, -8.6, 4.2)], [.42, .5, .42], 6, M["laiton_v"]), 18))
    L.append(net(tube([e0(-1.0, -8.6, 1.2), e0(0, -9.2, 1.6), e0(1.0, -8.6, 1.2)], [.45, .5, .45], 6, M["laiton_v"]), 18))
    th = np.linspace(1.02, TAU - 1.02, 40)
    G = np.array([[sur_crane(v, cap_, [(math.sin(b), -math.cos(b), -.22 + .10 * math.cos(b) + dz)] * 2, 1.4, 1.4, n=2)[0] for b in th] for cap_ in (v.nu - 1.4,) for dz in (.10, .035, -.035, -.10)])
    L.append(coque(G, "cuir_v", None, tuple(e0(0, 2, 0)), .4, .3, .1, .1, -.1, 38, 4, False, (0, 0, 0, 0), True, angle=26))
    T += tags(L, "head")
    log("tete")
    return v, T


# ------------------------------------------------------------------ Petites pieces
def fiole(c, d, n, h=7.6, r=1.75, plein="poison", forme=0):
    """Fiole de ceinture : ronde, droite ou conique ; bouchon cire, bride de cuir."""
    c, d, n = np.asarray(c, float), unit(d), unit(n)
    w = np.cross(d, n)
    pr = {0: [(0, -.50), (.70, -.49), (1.12, -.34), (1.15, -.12), (.85, .10), (.44, .22), (.42, .40)], 1: [(0, -.50), (.82, -.49), (.88, -.40), (.88, .22), (.55, .30), (.50, .40)], 2: [(0, -.50), (1.25, -.49), (1.30, -.42), (.55, .16), (.42, .24), (.42, .40)]}[forme]
    L = [tournage(c, [(a * r, z * h) for a, z in pr], plein, 12, tuple(d), 20), tournage(c, [(r * .44, h * .34), (r * .66, h * .35), (r * .66, h * .43), (r * .45, h * .44)], "laiton_v", 10, tuple(d), 20), tournage(c, [(r * .50, h * .42), (r * .46, h * .60), (0, h * .62)], ("cuir_v", "caout", "fume")[forme], 8, tuple(d), 20)]
    L.append(tournage(c, [(r * (pr[2][0] - .02), -h * .44), (r * (pr[2][0] + .10), -h * .42), (r * (pr[3][0] + .10), -h * .24), (r * (pr[3][0] - .02), -h * .22)], "caout", 12, tuple(d), 20) if forme == 1 else net(tube([c + w * r * 1.0 - d * h * .2, c + n * r * 1.2 - d * h * .14, c - w * r * 1.0 - d * h * .2], .2, 4, M["laiton_v"]), 22))
    return L


def dame_jeanne(o, tv, D):
    """Grosse bouteille clissee portee sur les reins et le dos : osier en bas, poison qui bout, cloche de laiton, robinet, manometre."""
    c, ax = A3(0, 22.5, 106.0), unit(A3(0, .10, 1))
    L = [tournage(c, [(0, 0), (8.6, 0), (11.6, 2.5), (12.6, 8), (12.4, 14), (12.5, 14.4)], "osier", 22, tuple(ax), 22),
         tournage(c, [(11.6, 13.0), (12.0, 19.0), (11.4, 24.0), (9.4, 28.5), (0, 28.6)], "poison", 22, tuple(ax), 20),
         tournage(c, [(9.7, 28.0), (6.4, 32.2), (3.9, 34.6), (3.5, 38.5)], "verre_v", 22, tuple(ax), 20)]
    e1, e2 = unit(np.cross(ax, (1, 0, 0))), A3(1, 0, 0)
    pr = lambda z: np.interp(z, [0, 2.5, 8, 14, 19, 24, 28.5, 32.2, 34.6], [8.8, 11.9, 12.9, 12.8, 12.3, 11.7, 9.7, 6.6, 4.2])
    at = lambda b, z, e=0: c + ax * z + (e1 * math.cos(b) + e2 * math.sin(b)) * (pr(z) + e)
    for z in (1.6, 4.4, 7.2, 10.0, 12.8):                                         # osier tresse
        for f in (0, PI):
            L.append(net(tube([at(b, z + .3 * math.sin(b * 11 + f), .35 + .45 * math.cos(b * 11 + f)) for b in np.linspace(0, TAU, 67)], .52, 4, M["osier"]), 26))
    for i in range(6):                                                            # montants qui serrent le verre
        b = i * TAU / 6 + .5
        L.append(net(tube([at(b, z, .45) for z in (12, 16, 20, 24, 28, 31.5)], [.7, .62, .6, .6, .6, .5], 6, M["laiton_v"]), 20))
    L.append(net(tube([at(b, 21.0, .5) for b in np.linspace(0, TAU, 41)], .62, 6, M["laiton_v"]), 22))
    L.append(net(tube([at(b, 31.0, .4) for b in np.linspace(0, TAU, 33)], .60, 6, M["laiton_v"]), 22))
    g = np.random.default_rng(5)
    for i in range(20):
        r = g.uniform(.4, 1.1)
        L.append(net(H.blob(tuple(at(g.uniform(0, TAU), g.uniform(15.5, 28), -.15)), (r, r, r), "poison_b", sub=1), 0))
    L += [tournage(c + ax * 38, [(3.4, 0), (4.6, .3), (4.6, 2.4), (3.4, 3.2), (3.0, 5.6), (0, 6.2)], "laiton_v", 14, tuple(ax), 18), anneau_(c + ax * 47.0, e1, e2, 3.2, .60, "vert_gris", 21, 6), net(tube([c + ax * 43, c + ax * 47.2], [.8, .8], 6, M["laiton_v"]), 20)]
    for i in range(3):
        b = i * TAU / 3
        L.append(net(tube([c + ax * 47, c + ax * 47 + (e1 * math.cos(b) + e2 * math.sin(b)) * 3.1], [.45, .40], 5, M["vert_gris"]), 20))
    m = at(-.55, 24.0, 1.6)                                                       # manometre, aiguille dans le rouge depuis longtemps
    n = unit(m - (c + ax * 24.0))
    L += [tournage(m - n * 1.2, [(0, 0), (2.9, 0), (3.2, .5), (3.2, 1.6), (2.8, 1.9), (0, 1.9)], "laiton_v", 14, tuple(n), 18), net(tube([m + n * .85, m + n * .85 + unit(np.cross(n, ax)) * 1.6 + ax * 1.2], [.30, .10], 4, M["caout"]), 0)]
    L += [net(q, 0) for q in cabochon(tuple(m + n * .55), 2.5, 2.5, "nacre", None, tuple(n), .15, 12)]
    bouts = []
    for s in (1, -1):                                                             # deux sorties
        p = c + ax * 40.0
        d = unit(A3(s * 1, -.10, .10))
        L += [tournage(p + d * 3.6, [(1.7, 0), (1.7, 1.6), (1.3, 2.0), (1.3, 3.6), (0, 3.6)], "vert_gris", 9, tuple(d), 18)]
        bouts.append(p + d * 6.6)
    o += tags(L, "chest")
    for z_, l_ in ((112.0, 1.4), (124.5, 1.4)):                                   # sangles du dos
        G = np.array([[at(b, z_ - 106.0 + e, .9 if z_ < 118 else .8) for b in np.linspace(-2.2, 2.2, 25)] for e in (-l_, 0, l_)])
        o.append(tag(coque(G, "cuir_v", None, tuple(c + ax * (z_ - 106)), .5, .3, .1, .1, -.2, 24, 3, False, (0, 0, 0, 0), angle=26), "chest"))
    return bouts


def masque(c, n):
    """Demi-masque a deux cartouches, pendu au cou."""
    c, n = np.asarray(c, float), unit(n)
    u = unit(np.cross((0, 0, 1), n))
    z = np.cross(n, u)
    L = [tailler(poutre([c - n * 2.2, c, c + n * 2.6, c + n * 3.6], [4.2, 4.4, 3.0, 1.6], [3.4, 3.5, 2.6, 1.5], "cuir_v", tuple(z), 3, 14, 8, 20), 2.2, .5)]
    L.append(tournage(c + n * 3.2 - z * .4, [(0, 0), (1.7, 0), (1.8, 1.0), (1.3, 1.5), (0, 1.5)], "laiton_v", 10, tuple(n), 18))
    for s in (1, -1):
        d = unit(u * s * .85 + n * .45 - z * .35)
        L += [tournage(c + d * 2.8, [(1.9, 0), (2.5, .5), (2.5, 3.6), (2.1, 4.2), (0, 4.2)], "vert_gris", 12, tuple(d), 18), tournage(c + d * 7.0, [(0, 0), (1.9, 0), (1.9, .3), (0, .35)], "caout", 10, tuple(d), 18)]
        L.append(net(tube([c + d * 5.0 + np.cross(d, z) * 0 + (0, 0, 2.55), c + d * 5.0 + (0, 0, 2.6)], [.2, .2], 4, M["laiton_v"]), 0))
    return L


# ------------------------------------------------------------------ Le champion
def dessins():
    x, y, pl = plan2(768)                                                          # la vipere en huit, autour d'une fiole
    t = np.linspace(0, TAU, 90)
    P = np.stack([np.sin(t * 2) * .52, np.cos(t) * .80], 1)
    q = np.min([seg2(x, y, a, b)[0] - w for a, b, w in zip(P[4:], P[5:], np.interp(np.linspace(0, 1, 86), [0, .1, .8, 1], [.085, .070, .060, .008]))], 0)
    A = pl(q)
    A = np.maximum(A, pl(poly2(x, y, [(P[4][0] - .06, P[4][1] + .10), (P[4][0] + .20, P[4][1] + .16), (P[4][0] + .24, P[4][1] - .02), (P[4][0] + .02, P[4][1] - .10)])))
    for i in range(16):
        c = P[8 + i * 5]
        A = A * (1 - pl(np.hypot(x - c[0], y - c[1]) - .024))
    motif("vipere", A)
    g = np.random.default_rng(12)
    x, y, aa = toile_(512, 1.0)
    A = np.zeros_like(x)
    for i in range(22):                                                            # coulures d'acide, de bas en haut
        c, w, h = g.uniform(0, 1), g.uniform(.008, .022), g.uniform(.25, .95)
        d = np.abs((x - c + .5) % 1 - .5)
        A = np.maximum(A, np.clip((w * (1 - .35 * y) - d) / aa + .5, 0, 1) * (y < h))
        A = np.maximum(A, np.clip((w * 1.6 - np.hypot(d, (y - h))) / aa + .5, 0, 1))
    motif("coulures", A)
    A = np.zeros_like(x)
    for i in range(60):
        cx, cy, r = g.uniform(0, 1), g.uniform(0, 1), g.uniform(.006, .035)
        A = np.maximum(A, np.clip((r - np.hypot((x - cx + .5) % 1 - .5, (y - cy + .5) % 1 - .5)) / aa + .5, 0, 1))
    motif("gouttes", A)


def champion57():
    reset()
    rig("Quinn")
    dessins()
    taches("usure", 6)
    mats3(noirv=S_((.062, .072, .070), lo=.5, hi=2.0), noirt=S_((.110, .125, .105)), venin=S_((.170, .480, .020), lo=.5, hi=1.5), tabl=CUIR_((.150, .092, .046)), chem=S_((.300, .315, .255), lo=.62, hi=1.35), pantv=S_((.085, .092, .074), lo=.55, hi=1.6), bande=S_((.360, .350, .270)), fil=S_((.420, .470, .280)),
          papier=S_((.560, .500, .360)), cuirb=CUIR_((.090, .055, .034)))
    matieres_()
    brode("noirv", "usure", 24.0, (.030, .036, .036), None, .0, .7)
    brode("noirv", "gouttes", 30.0, (.120, .300, .030), None, .0, .55)
    brode("noirv", "coulures", 24.0, (.210, .560, .030), (.6, 19), .0, .9, 9.0)
    brode("tabl", "gouttes", 15.0, (.160, .330, .040), None, .0, .8)
    brode("tabl", "usure", 14.0, (.070, .042, .024), None, .0, .6)
    brode("chem", "usure", 14.0, (.200, .230, .130), None, .0, .7)
    brode("pantv", "usure", 16.0, (.045, .055, .038), None, .0, .7)
    brode("venin", "usure", 18.0, (.070, .230, .012), None, .0, .55)
    brode("bande", "usure", 8.0, (.190, .230, .110), None, .0, .7)
    bd.PLANS.clear()
    bd.PLANS.update(noirv=6.0, tabl=5.0, pantv=5.5, chem=5.0, cuirb=5.0)
    o = []
    k = Chair(o, "femme", {"chest": .84, "neck": .92, "spine": .84, "clav": .94, "upper": .82, "fore": .88, "mi": .90, "thigh": .88, "shin": .90})
    carrure(k, 2.2, 1.0)
    v, T = tete(k)
    tv, D = k.vt, k.T
    nn = lambda p: (p - (0, -1.0, p[2])) * (1, 1, 0)
    # Chemise tachee, foulard de bande, masque pendu
    o.append(tag(peau_torse(k, "chem", 118, 150.5, 12, 5, .6, .35), "auto"))
    o += echarpe([(150.4, 9.6, 1.9, 1.6), (153.0, 8.6, 1.9, -1.2), (155.4, 7.8, 1.7, .9)], "bande", 7)
    # Redingote noire croisee, doublee de vert ; a droite l'acide en a mange la moitie
    sur = lambda z: np.interp(z, [22, 60, 100, 118, 134, 146, 150], [-.55, -.62, -.70, -.62, -.52, -.30, -.10])
    sous = lambda z: np.interp(z, [22, 60, 100, 118, 134, 146, 150], [.30, .40, .50, .42, .26, -.30, -.50])
    dc = dechire(30, 9, (0, 5.0), 5)
    ourl = lambda u: dc(u) * .8 + 43 * sstep(.60, .84, u) + 30 * sstep(.15, .0, u) + 7.0 * np.exp(-((u - .53) / .05) ** 2)
    q, G = croisee(D, tv, 149.0, 26.0, sur, sous, "noirv", "noirt", "venin", 1.5, (7.5, 13.0), 9, 3.0, ourl, taille=101.0, seed=11, bord=1.2, dessus=1.3, nu=104, nv=34)
    o.append(q)
    ID = lambda L: [etiquette(x, lambda P: (np.where(P[:, 2] > 99, H.ID["auto"], H.ID["skirt"]), .40 * np.clip((101 - P[:, 2]) / 75, 0, 1) ** 1.4)) for x in L]
    a0, b0 = float(sur(60)), TAU + float(sous(60))
    centre_sur("noirv", "vipere", G, (PI + .25 - a0) / (b0 - a0), (149.0 - 66.0) / 123.0, 27.0, (.330, .820, .050), force=.95)
    for u_, v_, w_, h_, m_, a_ in ((.34, .70, 5.6, 6.6, "pantv", .12), (.62, .56, 5.0, 5.6, "tabl", -.10), (.44, .86, 5.0, 5.0, "cuirb", .16)):
        o += ID(cousu(G, u_, v_, w_, h_, .5, m_, None, "carre", a_, points="fil", sur=q))
    for u_ in (.36, .52, .66):
        P = bil(G, np.full((1, 26), u_), np.linspace(.06, .62 if u_ > .6 else .90, 26)[None])[0]
        o += ID([tirets(P + unit((P - (0, -1.0, 0)) * (1, 1, 0)) * .9, nn, "fil", 2.4, 1.4, .17)])
    for i, z_ in enumerate((142, 134, 126, 118, 110)):                            # deux rangs de boutons, un manque
        for x in (-.42, .30):
            if (i, x) == (3, .30):
                continue
            a0, b0 = float(sur(z_)), TAU + float(sous(z_))
            p = tv.onto(D, [(bil(G, np.array([[(x - a0) / (b0 - a0)]]), np.array([[(149 - z_) / 123.0]]))[0, 0][0], 0, z_)], (0, -1, 0), 4.0)[0]
            o += bouton(p, (p[0] * .06, -1, .05), 1.05, "laiton_v", "auto")
    o.append(col_montant(145.0, 158.5, 11.4, 12.8, "noirv", "noirt", .8, 1.55, 1.0, .7, .9, "neck", lambda u: 2.2 * np.abs(2 * u - 1) ** 3 + 1.2 * np.sin(u * 8 + 1), 44, "venin", evase=.7))
    o += tags(masque(tv.onto(D, [(.6, 0, 141.0)], (0, -1, 0), 5.4)[0], (.05, -1, -.10)), "chest")
    for s in (1, -1):
        p = tv.onto(D, [(s * 4.4, 0, 142.0)], (0, -1, 0), 4.4)[0]
        o.append(tag(net(tube(spline([p, A3(s * 7.4, -9.6, 148.0), A3(s * 8.4, -2, 151.8), A3(s * 5.0, 7.0, 153.4)], 12), .55, 5, M["cuir_v"]), 24), "chest"))
    # Tablier de cuir, brule par les produits
    f = lambda u, w: (np.sin((u * 2 - 1) * (.62 + .10 * w) - .06) * (17.2 + 6.6 * w), -1.2 - np.cos((u * 2 - 1) * (.62 + .10 * w) - .06) * (17.4 + 6.2 * w) + .7 * pli(u * 8 + w) * w, 99.5 - 35.0 * w + 5.0 * np.sin(u * 7 + 1) * w ** 3 + 6 * np.exp(-((u - .78) / .06) ** 2) * w ** 3)
    ta = pan(f, "tabl", "cuirb", 18, 17, .7, .9, (0, 10, 80), "skirt", .30, (0, 1, 1, 1), None, None, 16, 14)
    o.append(ta)
    # Ceintures : fioles, carnet, bandouliere d'eprouvettes
    obi(k, 99.5, 2.7, "cuirb", "laiton_v", 4.2, .9, "pelvis", 60)
    p = tv.onto(D, [(-1.0, 0, 99.5)], (0, -1, 0), 6.2)[0]
    o += tags(boucle4(p, (0, -1, 0), (0, 0, 1), 5.0, 4.2, "laiton_v", .60), "pelvis")
    TH = np.linspace(-PI, PI, 72, endpoint=False)[None]
    zl = lambda th: 93.0 + 2.6 * np.sin(th - .4)
    G3 = enroule(tv, D, (0, -1, 70), (0, -1, 170), TH, np.full_like(TH, .26), 0, 34, 2.0, True)
    R = np.linalg.norm((G3 - (0, -1, 0))[..., :2], axis=2) + 6.4 + 1.4 * (.5 - .5 * np.cos(TH))
    G3 = np.stack([np.sin(TH) * R, -1 - np.cos(TH) * R, zl(TH)], 2)
    G3 = np.concatenate([G3 + (0, 0, e) for e in (1.4, 0, -1.4)], 0)
    o.append(tag(coque(G3, "cuirb", None, (0, -1, 93), .7, .4, .18, .12, -.5, 72, 3, True, (0, 0, 0, 0), angle=26), "pelvis"))
    for i, (th, h, pl_, fo) in enumerate(((-1.75, 8.4, "poison", 1), (-1.36, 7.4, "verre_v", 0), (-.98, 8.6, "poison", 2), (-.58, 7.0, "fume", 1), (.52, 8.0, "poison", 0), (.92, 7.2, "verre_v", 1), (1.32, 8.8, "poison", 2), (1.74, 7.2, "fume", 0), (2.15, 8.0, "poison", 1), (-2.2, 7.8, "poison", 0))):
        p = G3[1, int(round((th + PI) / TAU * 72)) % 72]
        n = unit((p - (0, -1, p[2])) * (1, 1, 0))
        o += tags(fiole(p + n * 2.6 + (0, 0, -1.6), n * .10 + A3(0, 0, 1), n, h, 1.85, pl_, fo), "pelvis", .06)
        o.append(tag(poutre([p + n * .9 + (0, 0, 1.4), p + n * 4.2 + (0, 0, .4), p + n * 4.8 + (0, 0, -1.8)], [1.1, 1.15, 1.0], [.24], "cuir_v", tuple(n), 4, 8, 6, 20), "pelvis", .06))
    q, pt = baudrier(tv, D, (-.5, -1.0, 122), (-.60, 0, 1.0), 1.8, 3.5, "cuirb", "laiton_v")
    o.append(q)
    for i, a_ in enumerate((-1.05, -.72, -.39, .30, .62, .94)):                    # eprouvettes
        p_, d_, t_ = pt(a_, 0)
        d_ = unit(d_)
        h_ = unit(A3(.40, 0, 1) - d_ * (A3(.40, 0, 1) @ d_))
        c = p_ + d_ * 1.5
        o += tags([tournage(c - h_ * 3.4, [(0, 0), (.9, .3), (1.15, 1.2), (1.15, 5.8)], ("poison", "verre_v", "poison", "poison", "fume", "poison")[i], 9, tuple(h_), 20), tournage(c + h_ * 2.4, [(1.15, 0), (1.15, 1.6), (1.45, 1.8), (1.45, 2.4), (.95, 2.5), (.90, 3.8), (0, 3.9)], "cuir_v" if i % 2 else "caout", 9, tuple(h_), 20)], "auto")
    # Carnet de notes a la hanche droite
    n = unit(A3(-.95, -.40, 0))
    c = A3(-18.5, -8.5, 96.0) + n * 4.5
    o += tags([tailler(poutre([c - (0, 0, 5.2), c + (0, 0, 5.2)], [3.9], [1.5], "cuirb", tuple(n), 7, 12, 4, 18), 3, .4), poutre([c - (0, 0, 4.9) + n * .1, c + (0, 0, 5.6) + n * .1], [3.6], [1.0], "papier", tuple(n), 8, 12, 3, 18), net(tube([c + n * 1.7 + (0, 0, 3.4) + np.cross(n, (0, 0, 1)) * 3.9, c + n * 1.7 + (0, 0, 3.4) - np.cross(n, (0, 0, 1)) * 3.9], [.5, .5], 5, M["venin"]), 20)], "pelvis", .06)
    # Manches roulees, grands gants de caoutchouc, embouts, tuyaux
    ml = fourreau(k.b, k.a, (.04, 1.13), ([.04, .3, .7, 1.0, 1.13], [7.2, 7.2, 7.0, 6.4, 3.4]), "noirv", None, 5, .8, 24, 42, fronce=((.15, .10, 40, .8),), seed=8, nv=18)
    k.membre(couture_sur(ml, k.b, k.a, 2.7, .1, .95, pas=2.1, l=1.3), "auto")
    k.membre(ml, "auto")
    k.membre(fourreau(k.b, k.a, (-.04, .16), ([-.04, .06, .16], [7.6, 8.1, 7.7]), "venin", "noirt", 3, .5, 10, 42, .7, .7, (1, 1), seed=2, dos=True, nv=7), "upperarm_l")
    k.membre(gaine(k.vb, k.A, k.c, k.b, (-.02, 1.0), ([-.02, .15, .6, 1.0], [1.0, 1.0, 1.5, 2.2]), "caout", None, 3, .3, ((.20, .16, 46, .55), (.62, .10, 40, .45)), 26, 40, .5, .6, (0, 0), nv=20, far=16, seed=4), "lowerarm_l")
    o += [gant_(k, -1, "caout", .30), gant_(k, 1, "caout", .30)]
    for t, m_ in ((.96, "laiton_v"), (.10, "cuir_v"), (.52, "laiton_v")):
        anneau_membre(k, k.vb, k.A, k.c, k.b, t, .7, 2.6 if t > .9 else 2.0, m_, None, .6, .3, "lowerarm_l", "lr", 30, far=16)
    bouts = dame_jeanne(o, tv, D)
    for s in (1, -1):
        p, n, d = sur_bras(k, .52, 2.0, 5.6)
        S_1 = A3(s, 1, 1)
        L = [tournage(p + n * 1.0, [(1.9, 0), (1.9, 1.2), (1.4, 1.6), (1.4, 3.4), (0, 3.4)], "vert_gris", 9, tuple(n), 18)]
        for q in L:
            k.membre(q, "lowerarm_l", "l" if s > 0 else "r")
        a = k.a * S_1
        b_ = (p + n * 4.4) * S_1
        P = [bouts[0 if s > 0 else 1], a + A3(s * 2.0, 13.0, 4.5), a + A3(s * 9.5, 11.5, -5.5), k.b * S_1 + A3(s * 4.0, 9.0, 3.0), b_ + n * S_1 * 3.0 + A3(0, 1.0, 1.0), b_]
        S = spline(P, 44)
        o.append(tag(net(tube(S, 1.10, 8, M["caout"]), 24), "auto"))
        for i in range(3, 42, 3):                                                 # anneaux du tuyau annele
            d = unit(S[i + 1] - S[i - 1])
            o.append(tag(bague_(S[i], [(1.0, -.42), (1.46, -.3), (1.46, .3), (1.0, .42), (1.0, -.42)], "caout" if i % 9 else "laiton_v", 8, tuple(d), 22), "auto"))
    # Epaulettes de toile ciree
    for s in ("l", "r"):
        vb = k.vb
        R_ = np.maximum(np.hypot((vb.X - k.a[0] - .8) / 7.6, (vb.Y - k.a[1]) / 7.4) * 7.6 - 7.6, k.a[2] - (3.8 if s == "l" else 2.4) - vb.Z)
        k.membre(tailler(plaque(vb, k.A, 2.2, 3.4, R_, "caout" if s == "l" else "noirt", 1300, .4), 3.2, .7), "pad_l", s)
    # Pantalon de toile, cuissarde a gauche, botte courte a droite
    A_, B_ = k.p + (0, 0, 12), k.h + (.4, 0, 0)
    jb = fourreau(A_, B_, (0, 1), ([0, .10, .30, .48, .66, .80, .90, 1], [5.3, 5.4, 5.9, 6.4, 7.6, 9.0, 9.2, 8.6]), "pantv", None, 6, 1.0, 32, 52, fronce=((.45, .07, 36, .8), (.90, .08, 40, .7), (.2, .1, 30, .6)), seed=3, nv=28)
    for a_ in (1.57, PI - .15):
        k.membre(couture_sur(jb, A_, B_, a_, .10, .95, pas=2.1, l=1.25), "auto")
    pieces_jambe(k, jb, [(.15, 54, 5.0, 6.0, "tabl", None, "carre", .10, "r"), (.9, 74, 4.4, 5.0, "bande", None, "carre", -.10, "r"), (2.7, 66, 4.0, 4.6, "noirt", None, "carre", .1, "r")], A_, B_)
    k.membre(jb)
    F = chausse(k, "caout", "sombre", 30, 0, 1.02)
    semelle(k, F, "sombre", 2.6)
    bout(k, F, "tabl")
    k.membre(gaine(k.vj, k.L, k.p + (0, 0, 14), k.h, (0, .74), ([0, .20, .40, .60, .74], [2.0, 2.4, 2.8, 2.8, 3.6]), "caout", "laiton_v", 5, .6, ((.42, .06, 60, .9), (.16, .10, 44, .6), (.66, .06, 50, .6)), 34, 46, .6, .6, (0, 1), nv=26, far=20, seed=6), "auto", "l")
    k.membre(gaine(k.vj, k.L, k.p + (0, 0, 14), k.g, (0, .72), ([0, .5, .72], [2.0, 2.4, 3.4]), "caout", "laiton_v", 4, .5, ((.3, .12, 44, .7),), 20, 44, .6, .6, (0, 1), nv=16, far=20, seed=7), "calf_l", "r")
    for z, c_ in ((21, "lr"), (33, "l"), (58, "l"), (13.5, "lr")):
        T_ = (z - k.p[2]) / (k.g[2] - k.p[2])
        A2, B2 = (k.p, k.g) if z < 48 else (k.g, k.h)
        t_ = (z - A2[2]) / (B2[2] - A2[2])
        k.membre(gaine(k.vj, k.L, A2, B2, (t_ - .022, t_ + .022), 3.2 if z > 20 else 2.8, "cuir_v", None, 0, 0, (), 5, 36, .5, .3, (0, 0), nv=3, far=20), "auto", c_)
        p = A2 + (B2 - A2) * t_
        for q in boucle4(k.vj.onto(k.L, [tuple(p)], tuple(unit(A3(.72, -.69, 0))), 3.9 if z > 20 else 3.5)[0], (.72, -.69, 0), (0, 0, 1), 2.6, 2.2, "laiton_v", .34):
            k.membre(q, "auto", c_)
    for z0, z1, a_ in ((17, 44, 1.25), (17, 44, -1.35)):                          # coutures collees du caoutchouc
        P = [k.vj.onto(k.L, [tuple(k.p + (k.g - k.p) * ((z - k.p[2]) / (k.g[2] - k.p[2])))], (math.sin(a_), -math.cos(a_), 0), 3.0 + .012 * (z - 17))[0] for z in np.linspace(z0, z1, 12)]
        k.membre(net(tube(np.array(P), .34, 5, M["caout"]), 24), "calf_l")
    allege(o, ("caout", "tabl"), .62)
    allege(o, ("noirv", "pantv"), .78)
    o += pour_arme(seringue())
    log("corps")
    return o, T


if __name__ == "__main__":
    principal2(globals())
