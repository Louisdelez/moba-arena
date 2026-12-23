"""Vauquelin, l'Artificier Royal : homme rond aux favoris roux, habit de cour cerise deja brule trois fois, tablier de cuir, fusees en bandouliere et lance-fusees a gueule de lion (voir CHAMPIONS_60.md, 37).

Lancer : pool.ps1 'h_vauquelin:croquis37' | 'h_vauquelin:champion37' | 'h_vauquelin:arme37'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from lot30 import *
from h_ferreol import anneau_membre, poche_
from h_grimald import bilan, drape, fonte, rapiece
from h_marla import sourire
from h_olga import rayons
from h_perle import _noeuds, cadre_, couture_, couture_m, irise, morceau, piece_, pose_, trapeze, use_

brancher(sys.modules[__name__])
_coque = bd._coque
TEINT = (.640, .375, .275)
ROUX, ROUXC, SUIE = A3(.330, .085, .018), A3(.780, .300, .070), A3(.022, .016, .016)
ZC = 17.0
TEINTES = (("cerise", "creme"), ("turq", "jaune"), ("viol", "rosef"), ("jaune", "cerise"), ("vertf", "creme"), ("rosef", "jaune"), ("creme", "turq"))


# ------------------------------------------------------------------ Matieres
def matieres_():
    matieres()
    N = dict(genre=None)
    for n, c in (("cerise", (.560, .022, .050)), ("rosef", (.830, .150, .290)), ("turq", (.020, .400, .440)), ("jaune", (.900, .480, .040)), ("viol", (.230, .060, .430)), ("vertf", (.060, .380, .110)), ("creme", (.760, .640, .440))):
        mk(n, c, .46, .0, lo=.45, hi=1.5, edge=1.6, scale=.06, ao=6, bump=.07, cavity=.9, **N)
        M[n].diffuse_color = (*np.clip(A3(*c) * 1.25 + .04, 0, 1), 1)
    mk("bronze_l", (.420, .195, .070), .34, .95, lo=.35, hi=1.9, edge=2.2, scale=.06, ao=7, bump=.09, cavity=1.0, **N)
    mk("bronze_c", (.680, .380, .120), .28, .95, lo=.45, hi=1.7, edge=2.0, scale=.05, ao=6, bump=.06, cavity=.95, **N)
    mk("orb", (.820, .500, .130), .26, .95, lo=.5, hi=1.7, edge=2.0, scale=.05, ao=6, bump=.05, cavity=.9, **N)
    mk("laqueR", (.420, .014, .030), .24, .08, lo=.5, hi=1.7, edge=1.8, scale=.06, ao=6, bump=.05, cavity=.95, **N)
    mk("ivoire", (.760, .640, .430), .34, .0, lo=.5, hi=1.4, edge=1.5, scale=.05, ao=6, bump=.05, cavity=.95, **N)
    mk("cuivrs", (.560, .230, .110), .30, .95, lo=.45, hi=1.8, edge=2.0, scale=.05, ao=6, bump=.08, cavity=.95, **N)
    mk("eau_s", (.060, .240, .280), .06, .05, emis=.08, lo=.6, hi=1.5, edge=1.2, scale=.05, ao=3, bump=.05, cavity=.4, **N)
    if "rubanr" not in M:                                                            # l'arme montree seule
        mk("rubanr", (.520, .020, .050), .38, .0, lo=.5, hi=1.5, edge=1.2, scale=.06, ao=5, bump=.05, cavity=.7, **N)
    use_("bronze_l", (.030, .150, .120), (.56, .68), .16, .55)
    use_("bronze_c", (.120, .040, .020), (.58, .70), .14, .60, graine=3)
    use_("laqueR", (.030, .014, .014), (.58, .68), .12, .80, graine=2)
    braise_("meche_a", (1.0, .30, .12))
    braise_("meche_b", (1.0, .80, .45))
    braise_("rubis", (1.0, .10, .18))
    for n, c in (("bronze_l", (.54, .28, .12)), ("bronze_c", (.80, .50, .20)), ("orb", (.95, .64, .24)), ("laqueR", (.56, .04, .06)), ("ivoire", (.86, .76, .56)), ("cuivrs", (.70, .33, .18)), ("eau_s", (.10, .36, .42)), ("meche_a", (1, .42, .18)), ("meche_b", (1, .86, .55)), ("rubis", (1, .16, .24))):
        M[n].diffuse_color = (*c, 1)


def fusee(c, d, L_, R, coul=("cerise", "creme"), pointe_="orb", baton=1.0, meche=1, seg=12, haut=(0, 0, 1), seed=1):
    """Fusee de fete : tube de papier a raies torses, ogive, collerettes, baguette et meche. c = culot, d = sens du vol."""
    d = unit(d)
    haut = haut if abs(d @ unit(haut)) < .9 else (0, 1, 0)
    F_ = cadre_(d, haut)
    m1, m2 = coul
    L = [net(lathe([(R * .72, 0), (R, .02 * L_), (R, L_ * .72), (R * 1.0, L_ * .74)], seg, M[m1], "tube"), 24)]
    og = lathe([(R * 1.02, L_ * .72), (R * 1.24, L_ * .735), (R * 1.20, L_ * .76), (R * .82, L_ * .86), (R * .36, L_ * .96), (.02, L_)], seg, M[m2 if pointe_ is None else pointe_], "ogive")
    L.append(net(og, 24))
    for z in (.05, .66):
        L.append(net(lathe([(R, (z - .022) * L_), (R * 1.10, (z - .016) * L_), (R * 1.10, (z + .016) * L_), (R, (z + .022) * L_)], seg, M[m2], "bague", cap=False), 24))
    for j_ in range(2):
        z = np.linspace(.08, .63, 13)
        a = z * 8.4 + j_ * PI
        L.append(net(tube(np.stack([np.cos(a) * R * .99, np.sin(a) * R * .99, z * L_], 1), R * .20, 4, M[m2]), 0))
    if baton:
        L.append(net(tube([(0, -R * 1.18, L_ * .60), (0, -R * 1.18, -L_ * .85 * baton)], [R * .17, R * .13], 5, M["ivoire"]), 20))
    if meche:
        g = np.random.default_rng(seed)
        q = [(0, 0, .02 * L_), (R * .3, R * .2, -R * .8), (R * g.uniform(-1, 1), R * .7, -R * 1.9), (R * g.uniform(-1.2, 1.2), R * g.uniform(.3, 1.4), -R * 3.0)]
        L.append(net(tube(spline(q, 8), max(.16, R * .13), 5, M["corde"]), 0))
        if meche > 1:
            L += [net(H.blob(q[-1], (R * .34,) * 3, "meche_b", sub=2), 0)] + [net(pointe([A3(*q[-1]), A3(*q[-1]) + unit(e) * R * 1.0], R * .13, .02, "meche_a", 3, 4), 0) for e in ((1, .3, -.6), (-1, .4, -.3), (.2, 1, -.5), (.1, -.8, -.9))]
    return pose_(L, c, F_)


def sangle(P, w, mat, trim, t="chest", n=44, ep=.6, bord=.32, ax=-1.2, haut=146.0, N=None):
    """Sangle posee a plat sur le corps : sa largeur suit la surface, devant, sur l'epaule et dans le dos."""
    S_ = spline(np.asarray(P, float), n)
    T = unit(np.gradient(S_, axis=0))
    if N is None:
        N = unit(np.stack([S_[:, 0] * (.9 - .7 * sstep(haut - 5, haut + 4, S_[:, 2])), (S_[:, 1] - ax) * (1 - .6 * sstep(haut - 2, haut + 5, S_[:, 2])), 16 * sstep(haut - 6, haut + 5, S_[:, 2])], 1))
    N = unit(N - T * (N * T).sum(1)[:, None])
    G = S_[:, None] + np.cross(T, N)[:, None] * (np.linspace(-1, 1, 5) * w)[None, :, None]
    return tag(coque(G, mat, trim, tuple(S_.mean(0)), ep, bord, .14, .12, -.3, 5, n - 6, False, (1, 1, 1, 1), True, fil=(.7, .28), angle=26), t)


def nez_rond(r=1.0, plus=None):
    """Retouche de tete4 : bout du nez en boule et ailes charnues."""
    def f(Y):
        Y = Y.copy()
        y0 = Y[:, 1].min()
        q = np.exp(-(((Y - np.array((0, y0 + .9, -3.5))) / np.array((1.25, 1.9, 1.05))) ** 2).sum(1)) * (Y[:, 1] < 0)
        Y[:, 1] -= .55 * r * q
        Y[:, 2] += .25 * r * q
        Y[:, 0] += np.sign(Y[:, 0]) * .38 * r * q * np.minimum(1, np.abs(Y[:, 0]) / .5)
        return plus(Y) if plus else Y
    return f


# ------------------------------------------------------------------ L'arme
def lion():
    """Gueule de lion en bronze, ouverte autour de la bouche du canon. Le canon file vers -Y a la hauteur ZC."""
    v = Vol((-16, -82, ZC - 21), (16, -36, ZC + 24), .42)
    w = v.new()
    P = lambda x, y, z: (x, y, ZC + z)
    w.add(ell(P(0, -48, 1), (11.6, 11, 12.0)))                                       # crane et joues
    w.add(ell(P(0, -50, 9.0), (9.0, 11, 7.0)), 3)
    w.add(limb([P(0, -54, 10.5), P(0, -66, 9.4), P(0, -73, 8.4)], [6.0, 5.2, 4.0], None, ((0, 0, 1), .82)), 2.0)      # museau
    w.add(mir(ell(P(3.3, -72, 7.0), (4.0, 4.6, 3.6))), 1.2)                           # babines
    w.add(mir(limb([P(7.8, -54, 6.0), P(7.4, -63, 6.8), P(4.6, -70, 6.6)], [3.6, 2.6, 1.8])), 1.5)
    w.add(limb([P(0, -46, -11.0), P(0, -60, -13.8), P(0, -68, -13.2)], [6.6, 5.0, 3.8], None, ((0, 0, 1), .62)), 2.0)      # machoire
    w.add(mir(limb([P(9.0, -48, -4), P(7.6, -56, -9.5), P(5.0, -65, -11.5)], [3.6, 2.8, 1.8])), 1.6)
    w.add(mir(limb([P(1.8, -61, 13.6), P(5.4, -58, 14.6), P(9.2, -52, 12.6)], [1.7, 2.1, 1.3])), 1.0)               # arcades froncees
    w.add(mir(ell(P(10.6, -46, 13.6), (3.1, 2.4, 3.9))), 1.0)                          # oreilles
    w.add(ell(P(0, -76.2, 10.6), (3.0, 1.9, 1.8)), .7)                                  # truffe
    w.sub(limb([P(0, -30, 0), P(0, -86, -2.0)], [8.4, 9.2]), .8)                        # la gueule
    w.sub(limb([P(0, -58, -2.4), P(0, -84, -4.4)], [8.6, 8.8]), 1.0)
    w.sub(mir(ell(P(5.0, -61.2, 11.2), (1.9, 1.7, 1.35))), .5)                          # orbites
    w.sub(mir(ell(P(1.3, -78.0, 10.0), (.75, 1.2, .65))), .3)
    w.sub(mir(ell(P(10.8, -48.4, 13.8), (1.7, 1.6, 2.4))), .5)
    for i in range(3):                                                               # rides du mufle
        w.sub(mir(limb([P(1.6, -69.5 + 3.2 * i, 13.6 + .5 * i), P(4.4, -69.0 + 3.2 * i, 11.4 + .3 * i)], [.42, .30])), .4)
    o = v.mesh(w.D, M["bronze_l"], 6500)
    L = [tailler(o, 2.0, .7, 16, 3)]
    for s in (1, -1):
        L += cabochon(P(s * 5.1, -61.4, 11.3), 1.45, 1.2, "rubis", "orb", (s * .62, -1, .25), 1.0, 14, .36)
        for q, l, r in ((((s * 4.6, -71.5, 5.6), (s * 4.9, -72.8, 1.8), (s * 4.3, -72.0, -1.6)), 0, 1.55), (((s * 4.4, -66.5, -10.6), (s * 5.0, -68.6, -7.4), (s * 4.7, -69.0, -4.2)), 0, 1.35)):
            L.append(net(pointe([P(*x) for x in q], r, .06, "ivoire", 9, 8), 30))
        for i in range(4):                                                           # petites dents
            y = -68.5 + 3.6 * i
            L.append(net(pointe([P(s * (6.0 + .45 * i), y, 4.6), P(s * (6.0 + .45 * i), y - .3, 2.2)], .85, .06, "ivoire", 4, 6), 24))
            L.append(net(pointe([P(s * (5.4 + .55 * i), y + 2.4, -9.0 + .5 * i), P(s * (5.4 + .55 * i), y + 2.2, -6.8 + .5 * i)], .75, .06, "ivoire", 4, 6), 24))
        for x, y, z in ((1.5, -74.8, 4.9), (1.2, -69.4, -10.4)):
            L.append(net(pointe([P(s * x, y, z), P(s * x, y - .2, z + (-1.9 if z > 0 else 1.9))], .7, .05, "ivoire", 4, 6), 24))
        for i in range(3):                                                           # moustaches : pastilles
            L.append(net(H.blob(P(s * (4.6 + 1.1 * i), -74.8 + 2.2 * i, 7.6 - .5 * (i % 2)), (.45, .45, .45), "orb", sub=1), 20))
    for rg, (n, y0, R0, l, r, m_) in enumerate(((17, -43, 11.6, 14.5, 3.1, "bronze_c"), (15, -47, 12.0, 11.0, 2.7, "orb"), (13, -51.5, 11.4, 7.6, 2.1, "bronze_c"))):      # la criniere, en flammes
        for i in range(n):
            a = (i + .5 * (rg % 2)) * TAU / n
            e, f = A3(math.sin(a), 0, math.cos(a)), A3(math.cos(a), 0, -math.sin(a))
            if rg == 2 and math.cos(a) < -.80:
                continue
            k = 1 + .16 * math.sin(i * 2.7 + rg)
            q = [A3(0, y0 - 1, ZC + .5) + e * (R0 - 2.4), A3(0, y0 + l * .30, ZC + .5) + e * (R0 + 2.0 + .20 * l), A3(0, y0 + l * .72 * k, ZC + .5) + e * (R0 + 1.6 + .22 * l) + f * 1.6, A3(0, y0 + l * 1.05 * k, ZC + .5) + e * (R0 + 2.6 + .42 * l) + f * 3.6]
            L.append(net(pointe(q, r, .06, m_, 10, 7, (tuple(e), .42), [.70, 1.05, 1.0, .72, .42, .03]), 30))
    return L


def lance_fusees():
    """Lance-fusees royal : tube de laque cerise cercle de bronze, gueule de lion devant, pavillon derriere, trois fusees d'avance sur le flanc."""
    L = []
    AX = (0, -1, 0)
    T_ = lambda pr, m_, seg=22, an=22, dx=0.0, dz=0.0: L.append(bague_((dx, 0, ZC + dz), pr, m_, seg, AX, an))
    # Poignee, pontet, levier a meche
    L.append(poutre([(0, 1.8, 8.6), (0, .6, 2.0), (0, .8, -4.5), (0, 2.8, -10.0)], [2.0, 1.75, 1.85, 2.3], [3.4, 2.5, 2.6, 3.3], "bronze_l", (0, 1, 0), 2.8, 12, 14, 24))
    for z in (4.0, 1.4, -1.2, -3.8, -6.4):
        L.append(poutre([(0, .9, z + .9), (0, .9, z - .9)], [2.15], [2.95], "cuirb", (0, 1, 0), 3, 12, 3, 22))
    L.append(net(tube(spline([(0, -5.4, 8.6), (0, -9.4, 4.6), (0, -9.4, -2.6), (0, -5.2, -8.0), (0, .8, -9.4)], 18), .8, 6, M["bronze_c"]), 22))
    L.append(net(H.blob((0, 3.0, -11.6), (2.6, 3.4, 2.2), "orb", sub=2), 24))
    # Le tube : panneaux de laque entre des cercles, pavillon d'echappement
    T_([(6.6, -30), (8.0, -29), (8.0, 42), (6.6, 43), (6.6, -30)], "laqueR", 26, 20)
    for av, h, r, m_ in ((-28.5, 2.0, 9.6, "bronze_l"), (-14, 1.3, 9.1, "bronze_c"), (-1.5, 1.8, 9.4, "bronze_l"), (13.5, 1.8, 9.4, "bronze_l"), (26, 1.3, 9.1, "bronze_c"), (38.5, 2.4, 9.8, "bronze_l")):
        T_([(r - 1.5, av - h), (r - .5, av - h), (r, av - h * .55), (r, av + h * .55), (r - .5, av + h), (r - 1.5, av + h)], m_, 24, 20)
    T_([(6.4, -28), (8.0, -31), (8.2, -34), (10.0, -38.5), (13.2, -42.5), (14.0, -44.0), (13.2, -44.6), (10.6, -41.5), (7.6, -36.5), (6.2, -31), (6.4, -28)], "bronze_c", 26, 22)
    T_([(.02, -33.5), (6.6, -34.0)], "sombre", 20, 0)
    L.append(net(H.blob((0, 34.5, ZC), (4.6, 1.6, 4.6), "meche_a", sub=3), 0))
    L.append(net(H.blob((0, 35.6, ZC), (2.4, 1.0, 2.4), "meche_b", sub=2), 0))
    for i in range(8):                                                               # godrons du pavillon
        a = i * TAU / 8 + .2
        e = A3(math.sin(a), 0, math.cos(a))
        L.append(net(tube([A3(0, 32, ZC) + e * 8.7, A3(0, 37.5, ZC) + e * 10.0, A3(0, 42.4, ZC) + e * 13.7], [.5, .7, .3], 5, M["orb"]), 20))
    for y0, y1 in ((-24, -4), (15.5, 36)):                                             # bouquets d'or incrustes dans la laque
        for s in (1, -1):
            c = np.array(((-y0 - y1) / 2, 0.0))
            for i in range(9):
                a = i * TAU / 9 + .3
                q = []
                for t in np.linspace(.18, 1, 5):
                    b = s * (PI / 2) + math.sin(a) * t * .62
                    q.append((math.sin(b) * 8.15, c[0] + math.cos(a) * t * 7.6, ZC + math.cos(b) * 8.15))
                L.append(net(tube(q, [.10, .30, .34, .30, .10], 4, M["orb"]), 0))
                L.append(net(H.blob(tuple(q[-1]), (.62, .62, .62), ("turq", "jaune", "rosef")[i % 3], sub=1), 20))
            L.append(net(H.blob((s * 8.2, c[0], ZC), (.8, 1.3, 1.3), "rubis", sub=2), 0))
    # Trois fusees d'avance dans leur ratelier, a droite et dessus
    for i, (a, k) in enumerate(((-.95, 3), (-1.62, 1), (.0, 2))):
        e = A3(math.sin(a), 0, math.cos(a))
        c = A3(0, 0, ZC) + e * 11.8
        if i == 2:
            continue
        L += fusee(c + (0, 17 + 2 * i, 0), (0, -1, 0), 33, 2.7, TEINTES[k], "orb", .5, 1, 11, tuple(e), i)
        for y in (9.0, -4.0):
            L.append(bague_(c + (0, y, 0), [(2.75, -1.0), (3.5, -1.0), (3.5, 1.0), (2.75, 1.0), (2.75, -1.0)], "bronze_c", 14, AX, 20))
            L.append(poutre([c - e * 2.9 + (0, y, 0), c - e * 4.2 + (0, y, 0)], [1.0], [.9], "bronze_l", (0, 1, 0), 3, 7, 3, 20))
    # Hausse en soleil, poignee de devant, bretelle de cuir
    p = A3(0, 6.0, ZC + 9.4)
    L.append(poutre([p, p + (0, 0, 3.0)], [1.0, .6], [1.6, .8], "bronze_l", (0, 1, 0), 3, 8, 3, 20))
    L.append(anneau_(p + (0, 0, 6.2), (1, 0, 0), (0, 0, 1), 2.7, .55, "orb", 21, 6))
    for i in range(10):
        a = i * TAU / 10
        e = A3(math.cos(a), 0, math.sin(a))
        L.append(net(pointe([p + (0, 0, 6.2) + e * 2.9, p + (0, 0, 6.2) + e * (5.6 if i % 2 else 4.4)], .55, .05, "bronze_c", 4, 5), 24))
    q = A3(0, -30, ZC - 9.2)
    L += [poutre([q + (0, 0, 1.0), q + (0, -.6, -4.6), q + (0, -.4, -9.0)], [1.6, 1.5, 1.8], [1.9, 1.6, 2.1], "cuirb", (0, 1, 0), 2.6, 10, 8, 24), net(H.blob(tuple(q + (0, -.4, -10.4)), (2.1, 2.3, 1.6), "orb", sub=2), 24)]
    # Meche : du serpentin a la lumiere, l'etincelle court deja
    L.append(net(tube(spline([(3.5, 24, ZC + 8.2), (7.5, 21, ZC + 13), (4.0, 14, ZC + 16), (1.0, 12, ZC + 12.6), (2.4, 11, ZC + 9.2)], 22), .55, 6, M["corde"]), 0))
    c = A3(3.3, 24.4, ZC + 8.4)
    L.append(net(H.blob(tuple(c), (1.2, 1.2, 1.2), "meche_b", sub=2), 0))
    for i in range(7):
        a = i * TAU / 7
        L.append(net(pointe([c, c + unit(A3(math.cos(a), .5, math.sin(a) + .3)) * (3.4 if i % 2 else 2.2)], .42, .03, "meche_a", 3, 4), 0))
    L += lion()
    # La fusee monstre, engagee dans la gueule
    L += fusee((0, -40, ZC - .6), (0, -1, -.03), 45, 6.0, ("cerise", "creme"), "jaune", 0, 0, 20)
    c = A3(0, -85.4, ZC - 1.9)
    for i in range(5):
        a = i * TAU / 5 + PI / 2
        L.append(net(pointe([c, c + A3(math.cos(a), -.15, math.sin(a)) * 3.4], 1.15, .04, "orb", 4, 5, ((0, 1, 0), .5)), 20))
    ruban_(L, (0, 27, ZC - 9), 22, 2.2, "rubanr", "orb", 2, (.1, .5, -.85))
    return L


arme_seule = lance_fusees


def vues_arme(c, h):
    c = (0, -20, 14)
    return [("a", 90, 8, 330, (1000, 560), c), ("b", 32, 18, 330, (1000, 560), c), ("c", -90, 6, 330, (1000, 560), c)]


# ------------------------------------------------------------------ La tete
def tete(k):
    peau = A3(*TEINT)
    v, T = tete4(k, TEINT, dict(menton=(0, .25, .55), menton2=(1.05, -.55, -.35), angle=(1.65, -.10, -.60), arcade=(.10, .10, .30), racine=(.12, .45, -.10), nez=(0, -.05, .70), base_nez=(0, -.30, .50), aile=(.62, -.30, .30), pommette=(.85, -.85, .15), joue=(1.55, -1.10, -.10), bouche=(.25, -.05, .15), levre=(0, -.10, .10), coin_ext=(.10, 0, .10), front=(0, -.25, .55), tempe=(.55, 0, 0), oreille=(.25, 0, -.10)), 12500, 1.05, retouche=vieux(.30, nez_rond(1.2, sourire(1.05, .30))),
                 iris=(.200, .340, .420), sourcil=ROUX * .8, levres=(.500, .200, .160), poil=ROUX, barbe=.10, fronce=-.05, epais=1.9, taches=0, regard=(.10, .06), sourcils=[(1.35, 2.35), (2.5, 3.25), (4.0, 3.70), (5.3, 3.30), (6.2, 2.60)],
                 marques=[([(3.7, -2.9), (5.0, -3.3)], [1.35, 1.0], (.830, .190, .150), .62, True), ([(0, -3.0), (0, -4.0)], [.75, 1.15], (.840, .230, .170), .55, False),
                          ([(-6.4, 1.2), (-4.4, .2), (-2.4, -1.5)], [.9, 1.3, .3], (.060, .045, .045), .55, False), ([(5.6, 4.6), (3.4, 5.2)], [.9, .3], (.060, .045, .045), .50, False), ([(1.4, -9.2), (2.6, -8.7)], [.5, .2], (.060, .045, .045), .42, False),
                          ([(4.9, .30), (5.8, .85)], [.06, .02], tuple(peau * (.55, .4, .4)), .7, True), ([(4.9, -.05), (5.9, .10)], [.06, .02], tuple(peau * (.55, .4, .4)), .7, True)])
    r = np.random.default_rng(37)
    cap = v.nu - .5
    T.append(tag(tailler(crane_cheveux(v, ROUX * .8, 7.9, 2.6, -6.6, .5, 0, 5.0, gonfle=.6, pointe_=-.3), 2.4, .7), "head"))
    for lay, (el, l0, N) in enumerate(((-.55, 3.4, 13), (-.15, 4.2, 15), (.25, 5.2, 15), (.62, 6.4, 13), (.98, 7.6, 9))):       # la chevelure soufflee en arriere par le dernier essai
        for i in range(N):
            a = PI + ((i + .5 * (lay % 2)) / (N - .5) * 2 - 1) * (2.05 - .06 * lay)
            if abs(a - PI) > 2.08:
                continue
            s, y = math.sin(a), -math.cos(a)
            ce = math.sqrt(max(.05, 1 - min(.95, el) ** 2)) if el > 0 else 1
            f_ = sstep(-.2, -.8, y)                                                      # devant : les meches partent du front
            p = sur_crane(v, cap, [(s * ce, y * ce, el + .15), (s * ce * .96, y * ce + .25, el + .22)], .0, .9, n=3)
            l = l0 * r.uniform(.8, 1.25) * (1 + .25 * f_)
            d = unit(A3(s * .55, .95 + .30 * y, .30 + .55 * max(el, 0) + .25 * f_))
            e = p[-1]
            c = ROUX * r.uniform(.8, 1.5)
            brule = r.random() < .42
            T.append(tag(meche4(np.vstack([p, [e + d * l * .45 + (0, 0, .5), e + d * l * .9 + (r.uniform(-.5, .5), .4, -.1), e + d * l * 1.18 + (r.uniform(-.8, .8), .8, r.uniform(-.2, 1.0))]]), 1.65 * r.uniform(.75, 1.2), c, SUIE if brule else c + (ROUXC - c) * r.uniform(.5, 1), 8, (.45, 1, 1.1, .9, .5, .03), dehors=(s, y * .5, 1), ep=.55, vrille=r.uniform(-.4, .4)), "head"))
    for lay, (el, N, l0) in enumerate(((.52, 13, 6.0), (.70, 11, 7.2), (.86, 8, 8.4))):               # le front : tout part en arriere, comme devant une explosion
        for i in range(N):
            a = ((i + .5 * (lay % 2)) / (N - .5) * 2 - 1) * (1.12 - .10 * lay)
            s, y, ce = math.sin(a), -math.cos(a), math.sqrt(1 - el * el)
            p = sur_crane(v, cap, [(s * ce, y * ce, el - .06), (s * ce * .92, y * ce * .80, el + .10), (s * ce * .85, y * ce * .45, el + .22)], .0, 1.1, n=4)
            l = l0 * r.uniform(.75, 1.2)
            d = unit(A3(s * .35 + r.uniform(-.12, .12), .80, .62 + .12 * lay))
            c = ROUX * r.uniform(.9, 1.7)
            T.append(tag(meche4(np.vstack([p, [p[-1] + d * l * .45, p[-1] + d * l * .85 + (0, .5, -.1), p[-1] + d * l * 1.15 + (0, 1.2, -.7)]]), 1.75 * r.uniform(.8, 1.2), c, SUIE if r.random() < .25 else c + (ROUXC - c) * r.uniform(.5, 1), 10, (.35, .95, 1.1, 1.0, .75, .40, .03), dehors=(s, y * .6, 1), ep=.42, vrille=r.uniform(-.3, .3)), "head"))
    e = E0 + A3(1.0, 9.0, 17.0)                                                        # un epi fume encore
    for i in range(3):
        T.append(tag(net(H.blob(tuple(e + (-3.2 + 3.4 * i, 1.0 * i, -.9 * i)), (.42, .42, .42), "meche_a", sub=1), 0), "head"))
    for s in (1, -1):                                                                # favoris : deux nuages roux qui partent en arriere
        for lay in range(4):
            for i in range(6):
                a = .98 + .115 * i + .03 * lay
                e_ = .10 - .205 * lay - .06 * i * (lay > 1)
                c0 = E0 + (0, .5, -3.2)
                n_ = unit(A3(s * math.sin(a), -math.cos(a), e_))
                p = c0 + n_ * rayons(v, v.D, c0, n_, 0, 16)
                l = (3.9 + 1.5 * lay + .45 * i) * r.uniform(.8, 1.3)
                d = unit(A3(s * (.95 - .05 * i), .35 + .10 * i, -.42 + .16 * lay))
                c = ROUX * r.uniform(1.0, 1.7)
                T.append(tag(meche4([p - n_ * .4, p + n_ * 1.2 + d * l * .25, p + n_ * 1.3 + d * l * .65 + (0, 0, -.2), p + n_ * .9 + d * l + (0, .5, .7)], 1.22 * r.uniform(.8, 1.2), c, c + (ROUXC - c) * r.uniform(.5, 1.0), 7, (.5, 1, 1.05, .7, .03), dehors=tuple(unit(n_ + (0, 0, .3))), ep=.6, vrille=r.uniform(-.5, .5)), "head"))
    for s in (1, -1):                                                                # sourcils : le droit a brule de moitie
        for i in range(9 if s > 0 else 4):
            x = 1.35 + .56 * i
            z = 2.35 + .85 * math.sin(min(1, i / 6) * 1.7)
            p = E0 + (s * x, 2 - rayons(v, v.D, E0 + (s * x, 2, z), (0, -1, 0), 0, 14), z)
            T.append(tag(meche4([p + (-s * .5, .25, -.35), p + (s * .6, -.35, .15), p + (s * 2.0, -.15, .42 - .10 * i)], .50 * (1 - .05 * i), ROUX * r.uniform(1.1, 1.6), ROUXC * .9, 5, (.7, 1, .7, .04), dehors=(s * .3, -1, .1), ep=.45), "head"))
    p = E0 + A3(-8.8, 1.2, 1.4)                                                         # une meche d'amadou coincee sur l'oreille, comme un crayon
    P = [p + (0, -6.0, -.6), p + (-.2, -2, .3), p + (0, 3.0, .6), p + (.6, 7.0, .2)]
    T += [tag(net(tube(spline(P, 12), .50, 6, M["corde"]), 24), "head"), tag(net(H.blob(tuple(P[0]), (.72, .9, .72), "meche_b", sub=2), 0), "head")]
    for i in range(5):
        a = i * TAU / 5
        T.append(tag(net(pointe([P[0], P[0] + unit(A3(.8 * math.cos(a), -.8, .8 * math.sin(a))) * 1.9], .26, .02, "meche_a", 3, 4), 0), "head"))
    for q in T:                                                                      # visage en poire : la tete s'elargit vers le bas
        P = getV(q)
        z = P[:, 2] - E0[2]
        P[:, 0] *= 1 + .10 * np.exp(-((z + 6.0) / 4.6) ** 2) * (np.abs(P[:, 0]) < 12)
        setV(q, P)
    log("tete")
    return v, T


# ------------------------------------------------------------------ Le champion
def champion37():
    reset()
    rig("Manny")
    rayures("cotes", ((.5, .16),), 0)
    x, y, aa = toile_()
    a, r = np.arctan2(y - .5, x - .5), np.hypot(x - .5, y - .5)
    q = np.clip((.030 + .045 * r - np.abs(np.sin(a * 6)) * r * .30) / aa * .5 + .5, 0, 1) * (r < .44) * (r > .07) * (np.sin(r * TAU * 7 - .6) > -.55)
    motif("bouquet", np.maximum(q, np.clip((.05 - r) / aa + .5, 0, 1)))
    mats3(habit=S_((.300, .014, .030), lo=.45, hi=1.9, rough=.72), revers_=S_((.700, .580, .380), lo=.5, hi=1.5), doubl=S_((.640, .330, .060), lo=.5, hi=1.6), lin=S_((.700, .640, .540), lo=.5, hi=1.4), culotte=S_((.560, .480, .350), lo=.5, hi=1.5), tablier=CUIR_((.250, .130, .070)), guetre=CUIR_((.034, .030, .036)), gantn=CUIR_((.110, .078, .062)), cuirb=CUIR_((.130, .056, .036)), rubanr=S_((.520, .020, .050), rough=.38), rubanb=S_((.030, .090, .260), rough=.38), botte=CUIR_((.026, .022, .026)),
          lueur=GLOW_((1.0, .20, .35)), eclat=GLOW_((1, 1, 1)))
    matieres_()
    brode("habit", "bouquet", 9.0, (.830, .470, .110), None, .55, .85)
    brode("revers_", "feuilles", 5.0, (.760, .400, .080), None, .5, .9)
    brode("culotte", "cotes", 1.6, (.460, .380, .260), None, .0, .5)
    use_("habit", (.026, .014, .014), (.57, .66), .075, .92, graine=2)
    use_("revers_", (.120, .070, .045), (.58, .68), .10, .80, graine=4)
    use_("tablier", (.022, .014, .012), (.50, .60), .075, .92, graine=5)
    use_("tablier", (.400, .230, .130), (.60, .70), .17, .55, graine=7)
    use_("culotte", (.070, .050, .040), (.57, .67), .09, .85, graine=3)
    use_("gantn", (.014, .012, .012), (.44, .60), .14, .90)
    use_("guetre", (.140, .120, .110), (.58, .70), .18, .55)
    use_("lin", (.200, .150, .120), (.60, .70), .13, .65)
    bd.PLANS.clear()
    bd.PLANS.update(habit=8.0, revers_=5.0, tablier=6.0, culotte=6.5, guetre=5.0, gantn=4.5, cuirb=5.0, lin=4.5, doubl=8.0)
    o = []
    k = Chair(o, "homme", {"pelvis": 1.28, "spine": 1.36, "chest": 1.20, "neck": 1.34, "clav": 1.18, "upper": 1.30, "fore": 1.26, "mi": 1.22, "hand": 1.12, "thigh": 1.24, "shin": 1.24, "foot": 1.12, "toes": 1.08})
    trapeze(k, 3.6, 9.0, 5.4)
    tv = Vol((-44, -44, 70), (44, 34, 166), .6)
    D = niveau(k.P, k.F, tv.lo, tv.n, tv.h, 12)
    d = unit(k.b - k.a)
    D = smax(D, -tv.full(mir(limb([k.a + d * 8.0, k.b, k.c, k.c + unit(k.c - k.b) * 24], [11.0, 11.0, 11.0, 14.0], 3))), 1.0).astype(np.float32)
    D = smin(D, tv.full(ell((0, -8.0, 109), (24.0, 21.0, 20.0))), 7).astype(np.float32)        # le ventre, porte haut et fier
    D = smin(D, tv.full(ell((0, .5, 100), (24.0, 16.5, 14))), 6).astype(np.float32)
    k.vt, k.T = tv, D
    pt = lambda a_, z_, off: enroule(tv, D, (0, -1.2, 70), (0, -1.2, 160), np.array([[a_]]), np.array([[(z_ - 70) / 90]]), off, 48, 0)[0, 0]
    nm = lambda a_: A3(math.sin(a_), -math.cos(a_), 0)

    def sommet(x_, y_):
        """Le dessus de l'epaule a la verticale de (x, y)."""
        z_ = np.linspace(160, 138, 60)
        d_ = tv.at(D, np.stack([np.full(60, x_), np.full(60, y_), z_], 1).astype(np.float32))
        return A3(x_, y_, z_[int(np.argmax(d_ < 0))])
    v, T = tete(k)
    # Chemise, gilet, cravate noire de suie
    corsage(k, D, lambda a: 150.0 - 14.0 * sstep(.75, 1.3, np.abs(a)), lambda a: 94.0 + 0 * a, "lin", None, .5, .3, 0, .2, None, .3, lisse=1.0)
    o.append(col_montant(148.5, 156.5, 10.6, 8.9, "lin", None, .6, .0, 1.02, .8, .5, "neck", lambda u: .5 * np.cos(u * TAU * 3)))
    for i, z in enumerate((157.0, 155.0, 153.0)):
        a = np.linspace(0, TAU, 41)
        R = 9.3 + .55 * i
        o.append(tag(net(tube(np.stack([np.sin(a) * R, .6 - np.cos(a) * R * 1.02, z + .35 * np.sin(a * 2 + i)], 1), [1.25] * 41, 6, M["lin"]), 24), "neck"))
    for i, (x, l, w_) in enumerate(((-2.6, 9, 3.6), (2.4, 11, 3.8), (0, 13.5, 4.2))):      # jabot
        p = pt(x * .04, 149, 1.6)
        o.append(tag(pan(lambda u, q, x=x, l=l, w_=w_, p=p, i=i: ((u * 2 - 1) * w_ * (.45 + .75 * q) + x * (.4 + .6 * q), p[1] - 1.0 - .7 * i - 2.4 * np.sin(q * PI * .6) - .9 * pli(u * 13 + i), p[2] + 1.5 - l * q + 1.0 * np.abs(u * 2 - 1)), "lin", None, 12, 15, .35, .3, (0, 0, 140), "chest", 0, (0, 0, 0, 0), None, None, 12, 9), "chest"))
    o += tags(cabochon(tuple(pt(0, 150.5, 5.0)), 1.6, 1.9, "rubis", "orb", (0, -1, .2), 1.2, 16, .5), "chest")
    # Tablier de cuir brule, sous l'habit
    ch = dechire(17, 41, (.0, 3.4), 2)
    u, w = np.linspace(0, 1, 21)[None], np.linspace(0, 1, 26)[:, None]
    Z = 134.0 + (62 + ch(u) + 3.0 * np.abs(u * 2 - 1) ** 2 - 134.0) * w
    TH = (u * 2 - 1) * np.interp(Z, [62, 95, 118, 134], [.92, 1.02, .82, .42])
    Ga = drape(tv, D, TH, Z, 1.8, 1.5, plis=lambda t, q: .8 * pli(t * 7) * q)
    wa = lambda P: .22 * np.clip((96 - P[:, 2]) / 34, 0, 1) ** 1.3
    et = lambda q_: etiquette(q_, lambda P: (np.where(P[:, 2] > 97, H.ID["auto"], H.ID["skirt"]), wa(P)))
    o.append(et(coque(Ga, "tablier", "cuirb", (0, 0, 105), .7, .7, .24, .15, -.3, 20, 22, False, (1, 1, 1, 1), True, fil=(.8, .35), angle=28)))
    for s, i0, i1, j0, j1 in ((1, 14, 19, 12, 18), (-1, 15, 20, 3, 8)):                      # poches a outils
        Q = Ga[i0:i1 + 1, j0:j1 + 1] + unit((Ga[i0:i1 + 1, j0:j1 + 1] - (0, -1.2, 0)) * (1, 1, 0)) * 1.2
        o.append(et(coque(Q, "cuirb", "tablier", tuple(Q.mean((0, 1)) + (0, 20, 0)), .6, .5, .2, .14, -.3, 7, 6, False, (1, 1, 1, 1), True, fil=(.6, .3), angle=24)))
        p, n_ = Q[0].mean(0), unit((Q[0].mean(0) - (0, -1.2, Q[0].mean(0)[2])) * (1, 1, 0))
        e = np.cross((0, 0, 1), n_)
        for i, (dx, l, m_) in enumerate(((-2.2, 6.5, "ivoire"), (.2, 8.0, "cuivrs"), (2.4, 5.0, "bronze_c"))):
            q = p + e * dx + n_ * -.4
            o.append(et(poutre([q - (0, 0, 2), q + (0, 0, l * .7), q + (0, 0, l)], [.55, .5, .95 if i == 1 else .6], [.5, .5, .4], m_, tuple(n_), 3, 7, 5, 20)))
    for s in (1, -1):
        o.append(sangle([pt(s * .36, 133, 2.6), pt(s * .47, 140, 2.2), pt(s * .60, 146, 2.0), pt(s * .85, 150.5, 1.2)], 1.5, "cuirb", "tablier", n=16))
    # Habit de cour : ouvert sur le ventre, basques a plis retroussees sur la doublure d'or
    ouv = lambda z: float(np.interp(z, [52, 78, 96, 108, 124, 136, 151], [1.42, 1.22, 1.02, .98, .80, .62, .58]))
    cb = dechire(41, 37, (.0, 2.4), 2)
    q, G = manteau(D, tv, 150.5, 55, lambda z: -ouv(z), ouv, "habit", "orb", "doubl", 1.7, (6, 13), 7, 2.0, lambda u: cb(u) + 12 * np.exp(-((u - .5) / .022) ** 2) + 8 * np.exp(-((u - .81) / .02) ** 2), seed=12, bord=.9, taille=101, ax=-1.2)
    o.append(q)
    L_, CC = revers(G, 8, "revers_", "orb", 21, 1.15, 1.6, 1.3, .55, "habit", None)
    o += L_
    for j_, (C, s) in enumerate(zip(CC, (-1, 1))):                                      # boutons et brandebourgs
        for i in (5, 9, 13, 17):
            p, q_ = C[i, 3], C[i, -2]
            n_ = unit((p - (0, -1.2, p[2])) * (1, 1, 0))
            o += bouton(p + n_ * .9, n_, 1.15, "orb", "chest")
            o.append(tag(net(tube(spline([p + n_ * .8, (p + q_) / 2 + n_ * 1.0 + (0, 0, .9), q_ + n_ * .8], 9), .30, 5, M["orb"]), 24), "auto"))
    o += coutures(G, (30, 65), 4, 41, "orb", .34, 101, 55) + coutures(G, (24, 71), 21, 41, "orb", .28, 101, 55)
    # Le dos : un grand bouquet brode, une martingale, des pieces
    c = (PI, 129.5)
    for i in range(18):
        a = i * TAU / 18
        l = (15.5, 10.5, 13.0)[i % 3]
        P = [(c[0] + math.sin(a) * t * l / 19.5, c[1] + math.cos(a) * t * l * .86 - 2.2 * t ** 2 * abs(math.sin(a))) for t in (.16, .45, .75, 1.0)]
        if P[-1][1] > 148:
            P = P[:3]
        o.append(couture_(tv, D, P, 3.0, ("orb", "rosef", "turq", "orb", "jaune", "creme")[i % 6], .40, "chest", 14, 5))
        p = pt(P[-1][0], P[-1][1], 3.2)
        o.append(tag(net(H.blob(tuple(p), (.95, .95, .95), ("rubis", "turq", "jaune", "rosef", "vertf", "viol")[(i * 5) % 6], sub=1), 18), "chest"))
        if i % 3 == 0:
            for s in (1, -1):
                o.append(couture_(tv, D, [(P[-1][0], P[-1][1]), (P[-1][0] + s * .09, P[-1][1] - 2.6)], 3.0, "orb", .26, "chest", 5, 4))
    o += tags(cabochon(tuple(pt(PI, 129.5, 3.2)), 2.4, 2.4, "rubis", "orb", (0, 1, 0), 1.3, 18, .7), "chest")
    o.append(morceau(tv, D, PI - .80, PI + .80, lambda u: 104.5 - .5 * np.abs(u * 2 - 1), lambda u: 98.5 + .4 * np.abs(u * 2 - 1), "revers_", "orb", 3.3, .6, .5, "auto", 5, 15)[0])
    for s in (1, -1):
        p = pt(PI + s * .66, 101.5, 4.6)
        o += bouton(p, nm(PI + s * .66), 1.7, "orb", "auto", "bronze_c")
    o += rapiece(G, 27, 35, 36, 42, "tablier", "cuirb", 101, 55, fil="creme", tourne=.15) + rapiece(G, 33, 41, 58, 64, "revers_", "cuirb", 101, 55, fil="rosef", tourne=-.12)
    for s, j_ in ((1, 77), (-1, 18)):                                                  # rabats de poche brodes
        o += rapiece(G, 21, 26, j_ - 5, j_ + 5, "revers_", "orb", 101, 55, h=1.3, n=6, m=12, ep=.6, bord=.5)
        for i in (-3, 0, 3):
            p = G[27, j_ + i]
            o += [suit(x, 101, 55) for x in bouton(p + unit((p - (0, -1.2, p[2])) * (1, 1, 0)) * 1.4, p - (0, -1.2, p[2]), 1.05, "orb", "skirt")]
    # Empiecement du dos : il couvre le dessus des epaules, du col jusqu'aux epaulettes
    o.append(morceau(tv, D, PI - 1.42, PI + 1.42, 155.0, lambda u: 144.5 - 2.2 * np.abs(np.sin(u * PI * 4)), "habit", "orb", 2.5, .7, .55, "chest", 11, 29, lisse=1.4)[0])
    # Col droit brode d'or : le cou reste court
    o.append(col_montant(149.5, 158.2, 13.2, 11.4, "habit", "orb", .9, 1.75, 1.02, .8, .7, "neck", lambda u: 1.2 * np.sin(u * PI) ** 2, doublure="revers_"))
    # Epaulettes : l'une intacte, l'autre roussie
    for c_, seed, br in (("l", 3, 0), ("r", 5, 1)):
        g = np.random.default_rng(seed)
        ax_ = unit(A3(.90, 0, -.30))
        n_ = unit(A3(.32, 0, .95))
        c = k.a + A3(3.0, .4, 9.4)
        F_ = np.stack([np.cross(ax_, n_), ax_, n_])
        q = [net(lathe([(.02, 1.9), (4.0, 1.7), (6.4, 1.0), (7.4, .1), (7.2, -.7), (5.0, -.6)][::-1], 24, M["orb"], "plat"), 22), net(lathe([(4.6, 1.75), (5.2, 2.2), (5.2, 1.3)], 24, M["cerise"], "filet", cap=False), 22)]
        for x_ in q:
            bpy_normales(x_)
        for x_ in q:
            setV(x_, getV(x_) * (1.02, 1.16, 1))
        q += [poutre([(0, -3.0, 1.9), (0, -9.5, 2.0), (0, -13.0, 1.4)], [3.0, 2.5, 2.2], [.55], "orb", (0, 0, 1), 5, 10, 7, 20)]
        for x_ in pose_(q, c, F_):
            k.membre(x_, "pad_l", c_)
        for i in range(19):                                                          # franges torses
            a = (i / 18 * 2 - 1) * 1.95
            e = F_[1] * math.cos(a) * 8.2 + F_[0] * math.sin(a) * 7.2
            p = c + e - n_ * .3
            l = 9.5 * g.uniform(.9, 1.08) * (g.uniform(.30, .9) if br and i % 3 else 1)
            o_ = unit(e * (1, 1, 0)) if np.linalg.norm(e[:2]) > .1 else A3(1, 0, 0)
            k.membre(net(tube(spline([p - e * .10, p + o_ * .9, p + o_ * 1.5 - (0, 0, l * .5), p + o_ * 1.3 - (0, 0, l)], 7), [.55, .75, .75, .75, .75, .72, .60], 5, M["bronze_c" if br and i % 3 else "orb"]), 24), "pad_l", c_)
    # Manches, parements, gants noircis
    for c_, sd in (("l", 5), ("r", 8)):
        manche_(k, "habit", c_, ((-.06, .10, .55, 1.0), (1.4, 1.5, 1.3, 1.3)), seed=sd)
        avant_(k, "habit", c_, ((.24, .55, .95, 1.10), (1.5, 1.4, 1.4, 1.3)), (.24, 1.10), sd + 3)
        q = gaine(k.vb, k.A, k.c, k.b, (.14, .52), ([.14, .30, .52], [3.4, 3.3, 3.9]), "revers_", "orb", 0, 0, (), 8, 36, .8, .8, (1, 1), dos=True, nv=7, far=20)
        k.membre(q, "lowerarm_l", c_)
        for i in range(3):
            p, n_, d_ = sur_bras(k, .24 + .09 * i, 1.35, 0)
            p = enroule(k.vb, k.A, k.c, k.b, np.array([[1.75]]), np.array([[.21 + .10 * i]]), 4.6, 20, 0)[0, 0]
            m_ = unit(p - (k.c + (k.b - k.c) * (.21 + .10 * i)))
            for x_ in cabochon(tuple(p), 1.0, 1.0, "orb", None, tuple(m_), .6, 10):
                k.membre(net(x_, 22), "lowerarm_l", c_)
        k.membre(gaine(k.vb, k.A, k.c, k.b, (-.06, .20), ([-.06, .06, .20], [.9, 1.3, 2.6]), "gantn", "cuirb", 0, 0, (), 7, 32, .6, .5, (1, 1), dos=True, nv=6, far=14), "lowerarm_l", c_)
        o.append(gant_(k, 1 if c_ == "l" else -1, "gantn", .32, .42))
    # Medailles : trois couronnements, trois palais
    for i, (m1, m2) in enumerate((("rubanr", "creme"), ("rubanb", "jaune"), ("rubanr", "turq"))):
        p = pt(.80 + .185 * i, 135.5 - .6 * i, 4.5)
        n_ = nm(.80 + .185 * i)
        e = np.cross((0, 0, 1), n_)
        o.append(tag(poutre([p + (0, 0, 2.0), p + (0, 0, -3.4)], [1.5], [.28], m1, tuple(n_), 7, 8, 3, 20), "chest"))
        o.append(tag(poutre([p + (0, 0, 2.05) + n_ * .12, p + (0, 0, -3.4) + n_ * .12], [.45], [.28], m2, tuple(n_), 7, 8, 3, 20), "chest"))
        o += [tag(x_, "chest") for x_ in [tournage(p + (0, 0, -5.4) - n_ * .1, [(0, -.3), (2.0, -.3), (2.1, .1), (1.8, .5), (0, .5)], "orb", 16, tuple(n_), 22)] + cabochon(tuple(p + (0, 0, -5.4) + n_ * .4), .85, .85, ("rubis", "meche_a", "rubis")[i], None, tuple(n_), .5, 10)]
        for j_ in range(3):                                                          # la petite flamme sur le toit
            o.append(tag(net(pointe([p + (0, 0, -3.6) + e * (j_ - 1) * .8, p + (0, 0, -2.1 + (.8 if j_ == 1 else 0)) + e * (j_ - 1) * 1.1 + n_ * .4], .42, .04, "orb", 4, 5), 24), "chest"))
    # Bandouliere de fusees : devant et derriere
    a = np.linspace(0, 1, 40)
    f_av = lambda t: pt(-.98 + 1.78 * t, 103 + 43 * t ** .9, 4.4 + .8 * math.sin(t * PI))         # hanche droite -> epaule gauche
    f_ar = lambda t: pt(PI - .78 + 1.75 * t, 146 - 42 * t, 4.0)                                      # epaule gauche -> hanche droite, dans le dos
    B = [f_av(t) for t in np.linspace(0, .97, 9)] + [sommet(12.5, y_) + (0, 0, 3.6) for y_ in (-4.0, 1.5, 6.5)] + [f_ar(t) for t in np.linspace(.08, 1, 8)]
    o.append(sangle(B, 2.7, "cuirb", "orb", "auto", 64, .7, .4))
    for i, t in enumerate(np.linspace(.12, .92, 7)):
        p, n_ = f_av(t), None
        n_ = unit((p - (0, -1.2, p[2])) * (1, 1, 0))
        q = unit(np.cross(n_, f_av(min(1, t + .03)) - f_av(t - .03)))
        q = q if q[2] > 0 else -q
        o += tags(fusee(p + n_ * 2.3 - q * 5.0, q, 12.5, 1.42, TEINTES[i % 7], "orb", 0, 1, 10, tuple(n_), i), "auto")
        o.append(tag(anneau_(p + n_ * 2.1, np.cross(q, n_), n_, 1.75, .36, "cuirb", 13, 5), "auto"))
    # Carquois de fusees dans le dos, en travers
    c, d_ = A3(8.5, 25.0, 116), unit(A3(.36, .10, 1))
    F_ = cadre_(d_, (0, 1, 0))
    Q = [bague_((0, 0, 0), [(.02, -15), (6.0, -15), (6.8, -13.5), (7.4, 14), (8.0, 15), (8.0, 16.6), (6.6, 16.6), (6.4, 10), (.02, 9.5)], "cuirb", 20, (0, 0, 1), 22), bague_((0, 0, 0), [(6.9, -10.5), (7.7, -10.5), (7.8, -7.5), (7.0, -7.5)], "orb", 20), bague_((0, 0, 0), [(7.3, 8.0), (8.1, 8.0), (8.2, 11.0), (7.4, 11.0)], "orb", 20), bague_((0, 0, 0), [(.02, -17.2), (3.0, -16.6), (4.4, -15.2), (4.4, -14.6)], "orb", 16)]
    for i in range(6):
        b = i * TAU / 6
        e = A3(math.cos(b), math.sin(b), 0)
        Q.append(net(tube([e * 7.0 + (0, 0, -7.5), e * 7.5 + (0, 0, 8.0)], .50, 5, M["laqueR"]), 20))
        Q.append(net(H.blob(tuple(e * 7.5 + (0, 0, .5)), (.9, .9, .9), "orb", sub=1), 20))
    Q = pose_(Q, c, F_)
    for i, (x_, y_, h, R) in enumerate(((0, 0, 40, 2.9), (4.1, .6, 33, 2.3), (-3.9, 1.0, 35, 2.4), (.6, 4.2, 30, 2.1), (-.4, -4.2, 31, 2.2), (3.4, -3.6, 25, 1.7), (-3.6, -3.2, 27, 1.8))):
        e = F_[0] * x_ + F_[1] * y_
        q = fusee(c + e * .9 + d_ * 2, unit(d_ + e * .020), h, R, TEINTES[(i * 3) % 7], "orb" if i % 2 else None, 0, 0, 11, (0, 1, 0), i)
        for x in q:                                                                  # le bas ne se voit pas : on ne garde que ce qui depasse
            Q.append(x)
        if i in (0, 2):                                                              # petits ailerons
            for b in range(3):
                pass
    o += tags(Q, "chest")
    for z in (124.0, 109.5):
        b = np.linspace(-1.5, 1.5, 9)
        p = c + d_ * ((z - c[2]) / d_[2])
        o.append(tag(ruban([pt(PI - .15, z, 3.2) - (3, 0, 0), p + (-8.4, 1.0, -2), p + (0, 8.6, 0), p + (8.6, 1.5, 2), pt(PI - 1.0, z + 3, 3.2)], 1.3, "cuirb", "orb", (0, 0, 1), "chest", 0, .5, .3, 26, dehors=tuple(p)), "chest"))
    # Ceinture : rouleaux de meche, briquet, le petit seau d'eau
    th = np.linspace(-PI, PI, 72, endpoint=False)
    Zc = 97.0 + 2.7 * np.linspace(1, -1, 5)[:, None] + .6 * np.sin(th + .4)[None]
    Gb = enroule(tv, D, (0, -1.2, 70), (0, -1.2, 160), th[None], (Zc - 70) / 90, 4.2, 40, .8, True)
    i_ = int(np.argmin(np.abs(Ga[:, 10, 2] - 97)))
    A_, Ra = np.arctan2(Ga[i_, :, 0], -(Ga[i_, :, 1] + 1.2)), np.hypot(Ga[i_, :, 0], Ga[i_, :, 1] + 1.2)
    Rb = np.maximum(np.hypot(Gb[..., 0], Gb[..., 1] + 1.2), np.interp(th, A_, Ra, left=0, right=0) + 1.3)      # elle passe par-dessus le tablier
    Gb = np.stack([np.sin(th) * Rb, -1.2 - np.cos(th) * Rb, Zc], 2)
    o.append(tag(coque(Gb, "cuirb", "orb", (0, -1.2, 97), .9, .4, .16, .12, -.4, 72, 4, True, (1, 1, 0, 0), angle=30), "pelvis"))
    o += tags(boucle4((0, -1.2 - float(Rb[2, 36]) - .9, 97), (0, -1, 0), (1, 0, 0), 3.8, 3.4, "orb", .6), "pelvis")
    p, n_ = pt(-1.25, 92, 8.0), nm(-1.25)
    for i in range(4):
        o += tags([net(x_, 0) for x_ in corde(np.stack([p + np.cross((0, 0, 1), n_) * math.cos(b) * (5.6 - .3 * i) + A3(0, 0, 1) * math.sin(b) * (5.6 - .3 * i) + n_ * (i * 1.1 - 1.6) for b in np.linspace(0, TAU, 21)]), .95, "corde", 10, 34, 2, 5)], "pelvis")
    o.append(tag(poutre([p + (0, 0, 7.0) + n_ * .2, p + (0, 0, 4.0) + n_ * .4], [1.6], [3.0], "cuirb", tuple(np.cross((0, 0, 1), n_)), 4, 9, 3, 22), "pelvis"))
    p, n_ = pt(1.32, 84, 8.2), nm(1.32)
    ws = lambda P: .20 * np.clip((98 - P[:, 2]) / 30, 0, 1)
    S_o = [bague_(p, [(.02, -6.5), (4.6, -6.5), (5.0, -5.8), (6.2, 5.4), (6.7, 5.8), (6.4, 6.4), (5.7, 6.0), (5.4, 3.4), (.02, 3.4)], "cuivrs", 22), bague_(p, [(.02, 3.7), (5.4, 3.7)], "eau_s", 20), bague_(p, [(5.35, -2.6), (5.85, -2.6), (5.95, -1.2), (5.45, -1.2)], "orb", 22)]
    b = np.linspace(0, PI, 15)
    e = np.cross((0, 0, 1), n_)
    S_o += [net(tube(np.stack([p + e * math.cos(x_) * 6.4 + A3(0, 0, 5.4 + math.sin(x_) * 8.2) - n_ * 1.2 * math.sin(x_) for x_ in b]), .5, 6, M["bronze_l"]), 22), net(tube([p + (0, 0, 13.6) - n_ * 1.2, p + (0, 0, 15.5) - n_ * 2.6], .8, 5, M["cuirb"]), 22)]
    for i, (x_, y_) in enumerate(((1.8, -.6), (-2.0, 1.2), (.2, 2.4))):
        S_o.append(net(H.blob(tuple(p + e * x_ + n_ * y_ + (0, 0, 3.8)), (.9, .9, .3), "eclat", sub=1), 0))
    o += [tag(x_, "skirt", ws) for x_ in S_o]
    # Culotte, guetres noires a boutons, jarretieres
    jambe_(k, "culotte", ((-.02, .12, .45, .80, 1.0), (.8, 1.2, 1.0, 1.0, 1.0)))
    couture_m(k, k.vj, k.L, k.g, k.h, [(PI / 2, .02), (PI / 2, .5), (PI / 2, .92)], 1.7, "orb", .42, "thigh_l")
    couture_m(k, k.vj, k.L, k.g, k.h, [(PI, .02), (PI - .1, .45), (PI, .92)], 1.6, "revers_", .34, "thigh_l")
    piece_(k, k.vj, k.L, k.g, k.h, PI - .85, PI + .55, .30, .56, "tablier", "cuirb", 1.6, "thigh_l", "l", .45, .4, 9, 9, croix="cerise")
    piece_(k, k.vj, k.L, k.g, k.h, -.55, .60, .20, .42, "tablier", "cuirb", 1.6, "thigh_l", "r", .45, .4, 9, 9, croix="cerise")
    F = chausse(k, "botte", "sombre", 9, pointe_=1.04)
    semelle(k, F, "sombre", 2.4)
    vj = k.vj
    k.membre(tailler(plaque(vj, F, .1, 1.0, np.maximum(vj.Y + 13.5 + .30 * vj.Z, 1.2 - vj.Z), "botte", 900, .3), 3.0, .8), "foot_l")
    F2 = smin(F, k.L, 1.5).astype(np.float32)
    k.membre(gaine(vj, F2, k.p, k.g, (-.04, 1.16), ([-.04, .10, .30, .62, .92, 1.16], [1.5, 1.0, .9, 1.0, 1.4, 2.3]), "guetre", "cuirb", 3, .35, ((.98, .06, 50, .4), (.16, .05, 60, .4)), 26, 40, .6, .6, (1, 1), dos=True, nv=22, far=22), "calf_l")
    for i in range(9):                                                               # boutons du cote dehors, couture derriere
        t = .04 + .112 * i
        p = enroule(vj, F2, k.p, k.g, np.array([[1.45]]), np.array([[t]]), 1.7 + .4 * (i > 6), 22, 0)[0, 0]
        for x_ in cabochon(tuple(p), .85, .85, "orb", None, (1, .1, 0), .6, 9):
            k.membre(net(x_, 22), "calf_l")
    couture_m(k, vj, F2, k.p, k.g, [(PI, .02), (PI, .4), (PI, 1.08)], 1.6, "cuirb", .40, "calf_l", n=34)
    couture_m(k, vj, F2, k.p, k.g, [(1.22, .02), (1.22, .4), (1.22, 1.08)], 1.5, "revers_", .30, "calf_l", n=34)
    piece_(k, vj, F2, k.p, k.g, PI - .80, PI + .75, .40, .66, "tablier", "cuirb", 1.7, "calf_l", "r", .45, .4, 9, 10, croix="creme")
    piece_(k, vj, F2, k.p, k.g, PI - .70, PI + .70, .04, .20, "tablier", "cuirb", 1.7, "calf_l", "lr", .45, .4, 7, 10)
    anneau_membre(k, vj, F2, k.p, k.g, .82, 1.1, 1.9, "rubanr", "orb", .5, .3, "calf_l", "lr", 32, .4, 20)
    for i, q_ in enumerate((-.55, 0, .55)):                                            # noeud de jarretiere
        p = enroule(vj, F2, k.p, k.g, np.array([[1.0]]), np.array([[.82]]), 3.0, 22, 0)[0, 0]
        k.membre(poutre([p, p + (2.4 * math.sin(q_ * 2), -1.2 - abs(q_), -4.2 + 6.5 * abs(q_))], [.8, 1.6], [.3], "rubanr", (1, -.5, 0), 4, 8, 4, 22), "calf_l")
    b = bague_(tuple(k.e + A3(-1.2, 3.0, 5.6)), [(2.0, -.3), (2.9, -.3), (2.9, .4), (2.0, .4), (2.0, -.3)], "orb", 4, (.15, -.45, 1), 10)      # boucle de soulier
    k.membre(b, "foot_l")
    allege(o, ("botte", "sombre", "cuirb", "doubl", "gantn"), .5)
    allege(o, ("corde", "lin"), .6)
    W_ = lance_fusees()
    bilan(o)
    bilan(T)
    bilan(W_)
    fonte(o, T, W_)
    o += pour_arme(W_)
    log("corps")
    return o, T


if __name__ == "__main__":
    principal2(globals())
