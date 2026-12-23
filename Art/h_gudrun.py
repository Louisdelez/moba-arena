"""Gudrun, la Porteuse de Murs : tailleuse de pierre de Grom, immense, une porte de forteresse au bras gauche et une masse de carrier dans la main droite (voir CHAMPIONS_60.md, 76).

Lancer : pool.ps1 'h_gudrun:croquis76' | 'h_gudrun:champion76' | 'h_gudrun:arme76'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from lot76 import *
from h_basile import tronc

brancher(sys.modules[__name__])
_coque = bd._coque

SQUELETTE = "Quinn"
TEINT = (.560, .330, .235)
NOIR, GRIS = A3(.026, .022, .026), A3(.260, .250, .255)
CIEL = (.22, .62, 1.0)
RUNES = ([[(0, -1), (0, 1)], [(0, 1), (.7, .4)], [(0, .35), (.7, -.25)]], [[(-.55, -1), (-.55, 1), (.55, .3), (.55, -1)]], [[(0, -1), (0, 1)], [(-.7, .3), (0, 1), (.7, .3)]], [[(-.6, -1), (-.6, 1)], [(.6, -1), (.6, 1)], [(-.6, .35), (.6, -.35)]],
         [[(-.5, 1), (.45, .45), (-.45, -.1), (.5, -1)]], [[(0, -1), (0, 1)], [(-.65, .75), (.65, -.05)]], [[(-.6, -.9), (0, .9), (.6, -.9)], [(-.35, -.15), (.35, -.15)]], [[(0, 1), (.65, 0), (0, -1), (-.65, 0), (0, 1)]], [[(-.6, 1), (.6, -1)], [(.6, 1), (-.6, -1)]], [[(-.5, -1), (-.5, 1)], [(-.5, .9), (.6, .5), (-.5, 0), (.6, -1)]])


def matieres_():
    matieres()
    acier_("fer_g", (.115, .125, .155), rough=.42, lo=.42, hi=2.1, edge=2.2, bump=.12, scale=.06)
    acier_("fer_c", (.300, .325, .380), rough=.30, lo=.55, hi=1.6, edge=1.7, bump=.06, scale=.05)
    mk("pierre", (.200, .222, .265), .90, .0, lo=.50, hi=1.65, edge=1.5, scale=.10, ao=7, bump=.45, bump_scale=1.4, cavity=1.0, genre=None)
    mk("pierre_b", (.105, .135, .185), .88, .0, lo=.50, hi=1.75, edge=1.6, scale=.10, ao=7, bump=.40, bump_scale=1.4, cavity=1.0, genre=None)
    mk("mortier", (.330, .315, .290), .95, .0, lo=.6, hi=1.4, edge=.8, scale=.10, ao=6, bump=.5, cavity=.9, genre=None)
    for n, c in (("planche", (.036, .078, .130)), ("planche2", (.050, .100, .160)), ("planche3", (.028, .060, .105))):
        mk(n, c, .72, .0, lo=.42, hi=2.2, edge=2.4, scale=.09, ao=7, bump=.35, cavity=1.0, streak=(1, 1, .10), genre=None)
    mk("bois_g", (.150, .088, .046), .75, .0, lo=.45, hi=1.8, edge=1.6, scale=.08, ao=6, bump=.3, cavity=.95, streak=(1, 1, .12), genre=None)
    mk("cordeb", (.330, .265, .180), .85, .0, lo=.45, hi=1.7, edge=1.2, scale=.05, ao=7, bump=.15, cavity=1.0, genre=None)
    braise_("rune", CIEL)
    braise_("rune_c", (.70, .90, 1.0))
    for n, c in (("fer_g", (.24, .26, .31)), ("fer_c", (.48, .51, .58)), ("pierre", (.40, .43, .48)), ("pierre_b", (.24, .29, .37)), ("mortier", (.56, .54, .50)), ("planche", (.11, .21, .32)), ("planche2", (.15, .26, .38)), ("planche3", (.09, .17, .27)), ("bois_g", (.32, .21, .13)), ("cordeb", (.55, .47, .36)), ("rune", (.35, .72, 1)), ("rune_c", (.8, .95, 1))):
        M[n].diffuse_color = (*c, 1)
    if "cuir_o" not in M:
        mk("cuir_o", (.140, .070, .040), .52, .0, lo=.5, hi=1.8, edge=1.8, scale=.07, ao=6, bump=.1, cavity=.9)


def bloc(c, h, mat="pierre", r=(0, 0, 0), seed=1, s=3.2, force=.8):
    """Pierre taillee, aretes cassees. h = demi-dimensions."""
    q = poutre([(0, 0, -h[2]), (0, 0, h[2])], [h[1]], [h[0]], mat, (1, 0, 0), 9, 16, 7, 24)
    tailler(q, s, force, 15, seed)
    return place(q, tuple(c), r)


def rune(i, f, s, mat="rune", r=.42):
    """Signe grave : f(x, z) -> point 3D."""
    return [net(tube([f(x * s, z * s) for x, z in P], [r] * len(P), 4, M[mat]), 0) for P in RUNES[i % len(RUNES)]]


# ------------------------------------------------------------------ La porte
LP, HP = 31.0, 60.0


def porte():
    """Porte de forteresse : six madriers bleus, trois pentures, un heurtoir, un judas ; les gonds ont garde des morceaux du mur. Face vers -Y, haut +Z."""
    g = np.random.default_rng(7)
    L = []
    haut = lambda x: HP - 9.5 * (np.abs(np.asarray(x, float)) / LP) ** 2.2
    n = 6
    for i in range(n):                                                              # madriers, chacun a sa largeur et ses blessures
        x = -LP + (i + .5) * 2 * LP / n
        w = LP / n - .08
        zt, zb = float(haut(abs(x) + w * .3)), -HP + g.uniform(-.6, 1.8)
        q = poutre([(x, 0, zb), (x, 0, zt)], [w], [2.5 + g.uniform(-.2, .3)], ("planche", "planche2", "planche3")[(i * 2) % 3], (0, 1, 0), 7, 12, 13, 22)
        L.append(tailler(q, 4.2, .55, 14, 20 + i))
    L.append(poutre([(0, 0, -HP + 2), (0, 0, 46)], [LP - .5], [1.7], "creux", (0, 1, 0), 9, 8, 5, 24))      # fond sombre : pas de jour entre les madriers
    for x, z0, z1 in ((-20.6, -52, -20), (10.4, 6, 33), (0.2, -30, -6), (20.8, -8, 24)):       # fentes du bois
        P = [(x + .5 * math.sin(t * 5), -2.8, z0 + (z1 - z0) * t) for t in np.linspace(0, 1, 7)]
        L.append(net(tube(P, [.04, .20, .28, .30, .24, .18, .04], 4, M["creux"]), 0))
    # Cadre de fer
    A = np.linspace(-LP, LP, 15)
    top = [(x, 0, float(haut(x)) + .6) for x in A]
    L.append(poutre(np.array(top), [2.0], [3.6], "fer_g", (0, 1, 0), 6, 10, 15, 24))
    for s in (1, -1):
        L.append(poutre([(s * (LP + .4), 0, -HP), (s * (LP + .4), 0, -10), (s * (LP + .4), 0, float(haut(LP)) + .4)], [1.7], [3.4], "fer_g", (0, 1, 0), 6, 10, 12, 24))
        for z in np.linspace(-HP + 6, float(haut(LP)) - 5, 8):
            L.append(net(H.blob((s * (LP + .4), -3.6, z), (1.0, .7, 1.0), "fer_c", sub=1), 16))
    L.append(poutre([(-LP - 1.4, 0, -HP - .6), (LP + 1.4, 0, -HP - .6)], [1.9], [3.8], "fer_g", (0, 1, 0), 6, 10, 9, 24))
    # Pentures : grandes langues de fer, clous a tete carree
    for j_, z in enumerate((36.0, 1.0, -37.0)):
        for y, k_ in ((-3.1, 1), (3.1, -1)):
            P = [(-LP - 1.5, y, z), (-10, y, z), (12, y, z), (LP - 5.5, y, z)]
            if j_ == 1 and k_ > 0:                                                  # celle du milieu est coupee par la serrure
                L.append(poutre([(-LP - 1.5, y, z), (-9.5, y, z)], [4.0, 3.4], [.75], "fer_g", (0, 1, 0), 7, 10, 7, 20))
                L.append(poutre([(9.5, y, z), (LP + 1, y, z)], [3.4, 3.8], [.75], "fer_g", (0, 1, 0), 7, 10, 7, 20))
            else:
                L.append(poutre(P, [4.4, 3.8, 3.3, 2.7], [.8], "fer_g", (0, 1, 0), 7, 10, 12, 20))
                L.append(net(petale((LP - 6.5, y, z), (1, 0, 0), (0, -k_, 0), 9.0, 4.4, "fer_g", None, .02, 1.0, .06, 7, 7), 18))
                for e_ in (1, -1):                                                 # volutes de la pointe
                    b = np.linspace(0, 1, 9)
                    L.append(net(tube(np.stack([LP - 9.0 - 3.6 * np.sin(b * 2.8), 0 * b + y - k_ * .4, z + e_ * (2.0 + 3.0 * (1 - np.cos(b * 2.8)) * .8)], 1), np.interp(b, [0, 1], [1.0, .40]), 5, M["fer_g"]), 24))
            if k_ > 0:
                for x in (-26, -18.5, -11.5, 13, 20.5):
                    if j_ == 1 and abs(x) < 12:
                        continue
                    L.append(net(pointe([(x, y - .3, z), (x, y - 2.0, z)], 1.35, .5, "fer_c", 3, 4, None, [1, .75, .1]), 8))
                P = [(x, y - .95, z + e_ * 2.9) for e_ in (1,) for x in np.linspace(-LP, -13 if j_ == 1 else 16, 9)]
                L.append(net(tube(P, [.05, .3, .3, .3, .3, .3, .3, .3, .05], 4, M["fer_c"]), 22))
    # Gonds arraches : deux blocs du mur sont venus avec
    for z, bl in ((36.0, ((-39.5, .6, 40.5, 6.4, 6.0, 6.4, 3), (-41.5, -.6, 27.8, 7.8, 5.2, 5.4, 4), (-47.5, .8, 41.0, 3.4, 4.6, 4.4, 5))), (-37.0, ((-40.0, .2, -40.5, 7.2, 5.8, 5.8, 6), (-38.8, 0, -28.6, 5.4, 5.2, 5.2, 8)))):
        L.append(net(tube([(-LP - 2.6, 0, z - 6), (-LP - 2.6, 0, z + 6)], [2.5, 2.5], 10, M["fer_c"]), 24))
        L.append(net(H.blob((-LP - 2.6, 0, z + 6.6), (2.7, 2.7, 1.6), "fer_g", sub=2), 20))
        for x, y, zz, a, b, c, sd in bl:
            L.append(bloc((x, y, zz), (a, b, c), "pierre" if sd % 2 else "pierre_b", (g.uniform(-6, 6), g.uniform(-8, 8), g.uniform(-8, 8)), sd, 3.4, .9))
        L.append(tailler(H.blob((-39.5, .3, z - 3.0), (6.4, 4.2, 2.0), "mortier", sub=2), 2.0, 1.0, 14, 5))
    # Judas grille, au-dessus
    zj = 48.5
    L.append(poutre([(-7.5, -3.0, zj), (7.5, -3.0, zj)], [4.6], [.9], "fer_g", (0, 1, 0), 9, 12, 5, 22))
    L.append(poutre([(-5.6, -3.7, zj), (5.6, -3.7, zj)], [2.9], [.35], "rune", (0, 1, 0), 9, 10, 4, 22))
    for x in (-3.8, -1.3, 1.3, 3.8):
        L.append(net(tube([(x, -4.4, zj - 3.6), (x, -4.4, zj + 3.6)], [.62, .62], 6, M["fer_c"]), 24))
    # Serrure et heurtoir : un anneau dans la gueule d'une cle de voute
    L.append(tailler(poutre([(0, -3.8, -11.5), (0, -4.6, 3), (0, -3.9, 12.5)], [6.6, 8.6, 10.2], [2.0, 2.8, 2.0], "pierre_b", (0, 1, 0), 6, 14, 9, 20), 3.0, .7, 14, 9))
    for s in (1, -1):                                                              # deux yeux clos et une moue : la porte a son caractere
        L.append(net(tube(spline([(s * 1.8, -7.6, 6.6), (s * 3.9, -7.5, 5.7), (s * 6.2, -7.0, 6.9)], 7), [.1, .5, .62, .62, .55, .45, .1], 5, M["rune"]), 0))
        L.append(poutre([(s * 1.2, -7.4, 9.4), (s * 4.2, -7.5, 9.0), (s * 7.4, -6.6, 10.2)], [1.0], [1.1], "pierre_b", (0, 1, 0), 4, 8, 7, 18))
        for z in (-9.0, 11.2):
            L.append(net(H.blob((s * 6.0 * (1.2 if z > 0 else .8), -5.8, z), (.9, .7, .9), "fer_c", sub=1), 16))
    L.append(tailler(H.blob((0, -7.8, 3.4), (2.0, 1.7, 2.6), "pierre_b", sub=2), 1.6, .8, 14, 4))
    a = np.linspace(-.25, PI + .25, 15)
    L.append(net(tube(np.stack([np.cos(a) * 6.6, -7.6 - 1.4 * np.sin(a), -1.4 - np.sin(a) * 8.6], 1), np.interp(np.linspace(0, 1, 15), [0, .5, 1], [1.0, 1.7, 1.0]), 8, M["fer_c"]), 24))
    L.append(net(H.blob((0, -9.4, -10.0), (2.4, 2.0, 2.1), "fer_g", sub=2), 16))
    for s in (1, -1):
        L.append(net(H.blob((s * 6.7, -6.8, -.6), (1.9, 1.7, 1.9), "fer_g", sub=2), 18))
    # Runes : une par nuit d'hiver, il reste une place en bas a droite
    k_ = 0
    for z in (22.5, 13.8, -12.8, -21.2, -47.0):
        for x in (-25.6, -15.4, 15.6, 25.8) if abs(z) < 23 else (-25.6, -15.4, -5.0, 5.2, 15.6):
            if abs(z) > 11 and not (z == -21.2 and x > 20):
                k_ += 1
                L += rune(k_ * 3 + k_ // 4, lambda u, v, x=x, z=z: (x - u, -2.95, z + v), 2.75, "rune" if k_ % 5 else "rune_c", .40)
    # Dos : traverses, bride de cuir pour le bras, poignee
    for z in (20, -20):
        L.append(tailler(poutre([(-LP + 2, 3.4, z), (LP - 2, 3.4, z)], [3.6], [1.3], "planche3", (0, 1, 0), 7, 10, 9, 22), 3.6, .5, 14, 3))
    L.append(tailler(poutre([(-LP + 5, 3.3, -17), (LP - 5, 3.3, 17)], [3.2], [1.1], "planche2", (0, 1, 0), 7, 10, 9, 22), 3.6, .5, 14, 6))
    return L


N_P = unit(A3(.88, -.47, .06))


def pose_porte(L, c=(57.6, -21.0, 88.0), n=N_P):
    """Gonds vers l'exterieur : les pierres du mur depassent du cote ou il n'y a personne."""
    n = unit(n)
    for q in L:
        setV(q, getV(q) * (-1, 1, 1))
        q.data.flip_normals()
        bpy_normales(q)
        net(q, 24)
    z = unit(A3(0, 0, 1) - n * n[2])
    x = np.cross(-n, z) * -1
    x = np.cross(z, n) * -1
    R = np.stack([x, -n, z])                                                        # X = largeur, -Y = face, Z = haut
    if np.linalg.det(R) < 0:
        R[0] *= -1
    for q in L:
        setV(q, getV(q) @ R + np.asarray(c, float))
    return L


# ------------------------------------------------------------------ La masse
def masse():
    """Masse de carrier : manche de frene, tete de pierre bleue frettee de fer, une rune par face."""
    L = [poutre([(0, .3, -34), (0, -.3, -8), (0, .2, 20), (0, 0, 50)], [1.9, 1.7, 1.8, 2.1], [1.9, 1.7, 1.8, 2.1], "bois_g", (1, 0, 0), 3, 9, 14, 20)]
    poignee(L, -13, 12, 1.9, "cuir_o", "fer_c", 1.9, 1.1)
    bagues(L, [(-32, 1.5, 2.9), (-15, 1.0, 2.7), (14.5, 1.1, 2.8), (32, 1.3, 2.9)], "fer_g", seg=9)
    z0 = 47.0
    L.append(tailler(poutre([(0, -15.5, z0), (0, 15.5, z0)], [8.2], [7.8], "pierre_b", (1, 0, 0), 5, 16, 11, 20), 3.6, .7, 14, 2))
    for s in (1, -1):
        L.append(poutre([(0, s * 13.4, z0), (0, s * 15.6, z0), (0, s * 20.0, z0), (0, s * 21.4, z0)], [8.4, 9.3, 9.3, 8.0], [8.0, 8.9, 8.9, 7.6], "fer_g", (1, 0, 0), 5, 16, 8, 20))
        L.append(poutre([(0, s * 13.2, z0), (0, s * 14.4, z0)], [9.7], [9.3], "fer_c", (1, 0, 0), 5, 16, 3, 20))
        L.append(poutre([(0, s * 20.8, z0), (0, s * 23.0, z0)], [7.6, 6.9], [7.2, 6.5], "fer_c", (1, 0, 0), 5, 14, 3, 20))
        for a in range(8):                                                          # clous du frettage
            t = a * TAU / 8 + PI / 8
            L.append(net(H.blob((math.cos(t) * 8.7, s * 17.8, z0 + math.sin(t) * 9.0), (.95, .95, .95), "fer_c", sub=1), 16))
        L += rune(1 if s > 0 else 3, lambda u, v, s=s: (s * 8.05, u, z0 + v), 5.2, "rune", .62)
        L.append(anneau_((s * 7.7, 0, z0), (0, 1, 0), (0, 0, 1), 7.2, .45, "rune_c", 25, 4))
    L.append(poutre([(0, 0, z0 + 7.5), (0, 0, z0 + 10.6)], [3.6, 2.8], [3.2, 2.6], "fer_c", (1, 0, 0), 4, 10, 4, 20))
    for i in range(3):                                                              # coins qui tiennent le manche
        L.append(poutre([(0, (i - 1) * 1.7, z0 + 10), (0, (i - 1) * 1.7, z0 + 12.2)], [.6], [1.6], "bois_g", (1, 0, 0), 4, 8, 3, 18))
    L.append(net(lathe([(.05, -37.5), (2.2, -36.6), (2.7, -35), (2.1, -33)], 9, M["fer_c"], "talon"), 18))
    L += [net(q, 0) for q in corde([(0, 0, -36.6), (1.6, 1.4, -41), (.4, 3.4, -45), (-1.4, 1.4, -41.5), (0, 0, -36.8)], .5, "cordeb", None, 24, 2, 5)]
    return L


def arme_seule():
    return porte() + bouge(incline(masse(), (0, 0, 1)), (62, 0, 0))


def vues_arme(c, h):
    return [("a", -90, 2, 420, (1000, 1000), (12, 0, 5)), ("b", -58, 14, 420, (1000, 1000), (12, 0, 5)), ("c", 78, 10, 420, (1000, 1000), (12, 0, 5))]


# ------------------------------------------------------------------ La tete
def coiffure(v, T):
    """Cheveux noirs courts, coupes au couteau, une meche grise ; un fichu bleu roule sur le front."""
    g = np.random.default_rng(5)
    T.append(tag(crane_cheveux(v, NOIR * 1.3, 6.3, 1.6, -5.4, .45, 1.0, 6.0, faces=2600, gonfle=.55, pointe_=.2), "head"))
    r = g.uniform
    for lay, (n, el, le, l1, w) in enumerate(((16, -.30, .62, 1.6, 1.9), (17, .12, .66, 2.2, 1.9), (13, .55, .60, 2.6, 1.7), (8, .95, .50, 2.8, 1.5))):     # rangs de la nuque vers le sommet
        for i in range(n):
            a = math.radians(-180 + 360 * (i + .5 * (lay % 2) + r(-.25, .25)) / n)
            dv = abs(math.degrees(math.atan2(math.sin(a), math.cos(a))))
            if dv < 62 and lay < 2:                                                # le visage reste degage
                continue
            bas = el - (.18 if dv > 120 else 0) + (.30 if dv < 80 else 0)
            tw = .30 + .20 * math.sin(i * 2.1)
            K = [(math.sin(a - tw * t) * math.cos(bas + le * (1 - t)), -math.cos(a - tw * t) * math.cos(bas + le * (1 - t)), math.sin(bas + le * (1 - t))) for t in (0, .5, 1)]
            q = sur_crane(v, v.nu, K, .5 + .12 * lay, l1 * r(.7, 1.25), n=6)
            cc = NOIR * r(.8, 2.0)
            gris = (math.sin(a) > .5 and lay == 2 and i % 4 == 0) or r(0, 1) > .93
            T.append(tag(meche4(q, w * r(.8, 1.2), cc if not gris else GRIS * .5, (cc * 1.7 if not gris else GRIS * 1.4), 7, (.55, 1, 1.05, .7, .05), ep=.42, vrille=r(-.3, .3)), "head"))
    for i, (x, l) in enumerate(((-.52, .10), (-.36, .02), (-.22, .10), (-.06, .22), (.40, .20), (.56, .06))):      # meches qui s'echappent du fichu sur le front
        y = -math.sqrt(1 - x * x)
        q = sur_crane(v, v.nu, [(x * .9 + .06, y, .58), (x * 1.02, y, .38), (x * 1.16 - .04, y * .98, l)], .5, .9, n=6)
        T.append(tag(meche4(q, 1.05 * r(.8, 1.2), NOIR * 1.5 if i != 2 else GRIS * .6, NOIR * 2.4 if i != 2 else GRIS * 1.5, 7, (.7, 1, .9, .6, .04), ep=.45, vrille=r(-.3, .3)), "head"))
    for s in (1, -1):                                                                # cotes : elles couvrent le haut des oreilles
        for i in range(5):
            a = math.radians(66 + 13 * i)
            q = sur_crane(v, v.nu, [(s * math.sin(a), -math.cos(a), .44 - .05 * i), (s * math.sin(a + .06), -math.cos(a + .06), .12), (s * math.sin(a + .16), -math.cos(a + .16), -.24 - .05 * i + r(-.05, .05))], .7, 1.7 + .15 * (i % 2), n=6)
            cc = NOIR * r(1.0, 2.0) if i != 1 or s < 0 else GRIS * .5
            T.append(tag(meche4(q, 1.7 * r(.8, 1.2), cc, cc * 1.7, 7, (.6, 1, 1.05, .75, .05), ep=.42, vrille=r(-.3, .3)), "head"))
    n = 40
    az = np.linspace(0, TAU, n, endpoint=False)                                      # fichu roule
    R = np.array([sur_crane(v, v.nu, [(math.sin(a), -math.cos(a), .66 - .66 * (1 - math.cos(a)) / 2 + .05 * math.sin(a))] * 2, 2.0, 2.0, n=2)[0] for a in az])
    R = flou(R, 1.2, 0, True)
    ex = unit((R - (E0 + CR)) * (1, 1, .25))
    G = np.stack([R + ex * d + A3(0, 0, h) + A3(0, 0, .25) * np.sin(az * 7 + h * 2)[:, None] for h, d in ((1.55, -.7), (1.0, .10), (.35, .42), (-.35, .40), (-1.0, .05), (-1.55, -.7))])
    T.append(tag(coque(G, "fichu", None, tuple(E0 + CR), .4, .3, .1, .1, -.3, n, 7, True, (0, 0, 0, 0), angle=26), "head"))
    p = R[n // 2 - 3] + ex[n // 2 - 3] * 1.2
    T += [tag(q, "head") for q in noue(p, tuple(ex[n // 2 - 3]), (0, 0, 1), "fichu", 1.15, (11, 8), "head", 1.5)]
    p = E0 + A3(-8.1, .8, 2.0)                                                       # une craie derriere l'oreille
    T.append(tag(poutre([p + (.3, -4.4, 1.0), p + (0, 3.4, .3)], [.52], [.52], "craie", (0, 0, 1), 4, 8, 4, 20), "head"))


def tete(k):
    sk = A3(*TEINT)
    pou = (.62, .60, .56)                                                            # poussiere de pierre
    v, T = tete4(k, TEINT, dict(joue=(1.30, -.75, .05), pommette=(.70, -.75, .20), angle=(.30, -.25, .30), menton=(0, .05, .40), menton2=(.25, -.05, .20), nez=(0, .30, .45), base_nez=(0, .10, .30), aile=(.35, -.10, .15), racine=(.10, .65, -.10), arcade=(-.05, .65, .35), bouche=(.30, -.15, .20), levre=(0, -.90, .0), front=(0, -.20, .10), tempe=(.25, 0, 0), coin_ext=(.30, .0, -.12), coin_int=(0, 0, .02), haut=(0, 0, .2)), 12000, .97,
                 iris=(.090, .180, .270), sourcil=tuple(NOIR * 1.6), levres=(.450, .165, .135), cils=True, fronce=-.14, epais=.95, trait_=1.15, regard=(0, -.03), taches=34, retouche=vieux(.26),
                 sourcils=[(1.35, 2.35), (2.6, 2.95), (4.1, 3.10), (5.4, 2.55), (6.3, 1.65)],
                 marques=traits_age(TEINT, .42) + [([(-5.0, -2.2), (-3.4, -3.2), (-2.6, -4.6)], [.10, .55, .12], pou, .30, False), ([(2.8, 5.2), (4.6, 4.6), (6.0, 3.0)], [.10, .50, .10], pou, .28, False), ([(-1.4, -9.6), (.8, -9.9)], [.20, .30], pou, .25, False),
                                                   ([(3.9, -5.0), (4.7, -6.2)], [.05, .02], tuple(sk * .55), .7, False)])
    coiffure(v, T)
    log("tete")
    return v, T


# ------------------------------------------------------------------ Le champion
def champion76():
    reset()
    rig("Quinn")
    axes_main()
    taches()
    tissage()
    veines()
    rayures("cotes", ((.25, .10), (.75, .10)))
    motif_frises("runes_b", [(.10, .16, "plein", 1, 1), (.22, .78, "chevron", 6, .9), (.84, .90, "plein", 1, 1)], 512)
    mats3(toile=S_((.058, .118, .190), lo=.5, hi=1.6), toile_f=S_((.028, .052, .088), lo=.5, hi=1.6), toile_c=S_((.200, .265, .345), lo=.55, hi=1.45), lin=S_((.360, .345, .315), lo=.6, hi=1.35), panta=S_((.110, .108, .118), lo=.5, hi=1.6), fichu=S_((.095, .245, .420), lo=.5, hi=1.55), fil=S_((.520, .540, .560)), craie=S_((.720, .720, .700), lo=.8, hi=1.15),
          cuir_o=CUIR_((.140, .070, .040)), cuir_n=CUIR_((.058, .036, .030)), botte=CUIR_((.090, .055, .040)), eclat=GLOW_((1, 1, 1)))
    matieres_()
    for m_ in ("toile", "toile_c", "panta"):
        brode(m_, "tissage", 5.0, dict(toile=(.080, .150, .230), toile_c=(.260, .330, .410), panta=(.150, .148, .158))[m_], None, .0, .55)
    brode("toile", "taches", 30.0, (1.55, 1.45, 1.35), None, .0, .55, ton=True)
    brode("panta", "taches", 26.0, (2.1, 2.0, 1.9), None, .0, .60, ton=True)
    brode("lin", "cotes", 1.7, (.270, .260, .245), None, .0, .6)
    brode("cuir_o", "taches", 20.0, (1.7, 1.6, 1.5), None, .0, .5, ton=True)
    brode("fichu", "taches", 9.0, (.55, .60, .66), None, .0, .6, ton=True)
    brode("toile", "runes_b", 6.2, (.300, .420, .560), (1.6, 7.8), .0, .85)
    M["crin"].diffuse_color = (.09, .08, .09, 1)
    bd.PLANS.clear()
    bd.PLANS.update(cuir_o=5.0, botte=4.5)
    o = []
    k = Chair(o, "femme", {"pelvis": 1.20, "spine": 1.12, "chest": 1.14, "clav": 1.15, "neck": 1.14, "upper": 1.40, "fore": 1.38, "mi": 1.36, "hand": 1.24, "thigh": 1.17, "shin": 1.20, "foot": 1.12, "toes": 1.10})
    carrure(k, 4.6, 1.16, 5.6, 8.0)
    cotes_(k)
    v, T = tete(k)
    tv, D = grosse_betes(k, [(ell((0, -3.0, 118), (13.0, 8.0, 22)), 3)], (-40, -36, 72), (40, 32, 164), 9)      # tronc sans les bras : la toile ne s'accroche plus aux coudes
    o.append(chair_(k, TRONC, lambda p: p[:, 2] > 141, TEINT, "gorge", .4))
    # Tricot de lin, tunique de toile bleue croisee, manches roulees
    q, _ = tronc(k, D, -1.15, 1.15, lambda a: 149.0 - 2.4 * np.exp(-(a / .45) ** 2), 118, "lin", "lin", .7, 0, 27, 10, (1, 0, 0, 0), .7, .5, None, "auto", .25)
    o.append(q)
    o.append(col_montant(147.0, 155.5, 11.0, 12.0, "toile", "toile_f", y=.8, ouv=1.75, ep=.7, bord=1.0, t="neck", m=48, doublure="toile_f"))
    sur = lambda z: np.interp(z, [78, 100, 112, 124, 136, 146, 151], [-.42, -.42, -.36, -.12, .22, .56, .70])
    sous = lambda z: np.interp(z, [78, 100, 112, 124, 136, 146, 151], [.20, .20, .20, .06, -.26, -.58, -.70])
    q, G = croisee(D, tv, 152.0, 78.0, sur, sous, "toile", "toile_f", "toile_f", 1.7, (4.5, 6.5), 9, 1.7, lambda u: 1.6 * np.sin(u * 11 + 1), taille=101.0, seed=3, bord=1.3, dessus=1.2, nu=78, nv=22)
    o.append(fixe(q))
    o += [suit(x, 101, 78, .40) for x in cousu(G, .56, .30, 5.6, 5.2, 1.3, "toile_c", None, "carre", .10, (0, -1, 125), points="fil") + cousu(G, .72, .82, 4.4, 4.6, 1.3, "panta", None, "carre", -.12, (0, -1, 90), points="fil") + cousu(G, .30, .22, 3.4, 4.4, 1.3, "toile_f", None, "carre", .16, (0, -1, 125), points="fil")]
    for u_ in (.27, .50, .73):                                                       # coutures
        P = bil(G, np.full((1, 24), u_), np.linspace(.03, .97, 24)[None])[0]
        o.append(suit(tirets(P + unit((P - (0, -1, 0)) * (1, 1, 0)) * .75, lambda p: (p - (0, -1.0, p[2])) * (1, 1, 0), "fil", 2.1, 1.25, .18), 101, 78, .40))
    for c_, T0 in (("l", .60), ("r", .55)):
        k.membre(fourreau(k.b, k.a, (T0, 1.24), ([T0, T0 + .06, .82, 1.0, 1.12, 1.24], [11.0, 11.2, 10.8, 10.4, 9.0, 6.0]), "toile", None, 6, .9, 18, 40, .7, 1.0, (0, 0), ((T0 + .14, .09, 30, .7),), seed=5, dos=True, nv=13), "auto", c_)
        k.membre(fourreau(k.b, k.a, (T0 - .05, T0 + .09), ([T0 - .05, T0, T0 + .05, T0 + .09], [11.4, 12.4, 12.4, 11.4]), "toile_c", None, 5, .5, 9, 40, 1.0, 1.0, (0, 0), seed=8, dos=True, nv=6), "auto", c_)     # revers roule
    harnais(o, k)
    # Bras nus de carriere, avant-bras sangles de cuir
    o.append(chair_(k, BRAS + AVANT, lambda p: np.abs(p[:, 0]) < 90, TEINT, "bras", .45))
    k.membre(gaine(k.vb, k.A, k.c, k.b, (.10, .72), ([.10, .4, .72], [1.0, 1.1, 1.3]), "cuir_o", "cuir_n", 0, 0, (), 12, 36, .8, .9, (1, 1), dos=True, nv=9), "lowerarm_l", "lr")
    for t in (.20, .40, .60):
        for c_ in ("l", "r"):
            G2 = enroule(k.vb, k.A, k.c, k.b, np.linspace(-PI, PI, 30, endpoint=False)[None], t + .032 * np.linspace(1, -1, 4)[:, None], 1.9, 18, 1.0, True)
            k.membre(coque(G2, "cuir_n", None, tuple(k.c + (k.b - k.c) * t), .5, .3, .12, .1, -.2, 30, 3, True, (0, 0, 0, 0), angle=24), "lowerarm_l", c_)
            p, n, d = sur_bras(k, t, .5, 0)
            p = enroule(k.vb, k.A, k.c, k.b, np.array([[.5]]), np.array([[t]]), 2.5, 18, 0)[0, 0]
            for x in boucle4(tuple(p), tuple(n), tuple(np.cross(n, d)), 1.4, 1.2, "fer_c", .30):
                k.membre(x, "lowerarm_l", c_)
    for s in (1, -1):                                                               # mitaines
        o.append(main_(k, -1, "chair", TEINT, 0, .5) if s < 0 else poing_g(k, "chair", TEINT, 0, .5))
        q = k.peau(MAIN, lambda p: (p[:, 0] < 0) & (np.linalg.norm(p - k.c * (-1, 1, 1), axis=1) < 8.6), "cuir_n", nom="mitaine")
        setV(q, getV(q) + getN(q) * .45)
        apply_mod(q, "DECIMATE", ratio=.4)
        if s > 0:
            setV(q, getV(q) * (-1, 1, 1))
            q.data.flip_normals()
            bpy_normales(q)
        o.append(tag(net(q, 24), "hand_l" if s > 0 else "hand_r"))
    # Epaule droite : deux lames de fer sur du cuir, une rune
    f, S, nn_ = epauliere_(k, "r", 3, 5.6, "fer_g", "fer_c", "cuir_o", 1.16, 5.4, -6.0, 1.6, 1.32, 1.0, 1.0, None)
    for u in (.10, .5, .90):
        for s_ in (-3.4, 2.2, 7.8):
            p = f(u, s_, .9)
            k.membre(net(H.blob(tuple(p), (.75, .75, .75), "fer_c", sub=1), 16), "pad_l", "r")
    jambes_(o, k)
    # La porte et la masse
    P_ = pose_porte(porte())
    allege(P_, ("fer_g",), .75)
    o += tags(P_, "lowerarm_l")
    mid = k.c + (k.b - k.c) * .45                                                    # la bride qui passe autour de l'avant-bras
    plan = float(N_P @ A3(57.6, -21.0, 88.0)) - 4.6                                  # dos de la porte
    m0 = monde((0, 0, 0), 1)[0]                                                       # poignee de fer dans le poing gauche
    ax = unit(monde((0, 0, 1), 1)[0] - m0)
    pr = lambda p: p + N_P * (plan - float(p @ N_P))
    P = [pr(m0 - ax * 10), m0 - ax * 9.0, m0, m0 + ax * 9.0, pr(m0 + ax * 10)]
    o += tags([net(tube(spline([P[0], P[1], m0 - ax * 6, m0 + ax * 6, P[3], P[4]], 24), 1.35, 8, M["fer_g"]), 24)] + [net(tube([m0 - ax * 5.4, m0 + ax * 5.4], [1.75, 1.75], 8, M["cuir_n"]), 24)] + [net(H.blob(tuple(P[i]), (3.0, 3.0, 3.0), "fer_g", sub=2), 18) for i in (0, 4)], "lowerarm_l")
    d_ = unit(k.b - k.c)
    c = k.c + (k.b - k.c) * .62                                                      # large bride de cuir et ses deux potences de fer
    an = np.linspace(0, TAU, 22, endpoint=False)
    f_, l_ = unit(N_P - d_ * (N_P @ d_)), None
    l_ = np.cross(d_, f_)
    G = np.array([[c + d_ * h + (f_ * math.cos(a) + l_ * math.sin(a)) * (9.4 + .3 * abs(h) / 3.4) for a in an] for h in (3.4, 1.2, -1.2, -3.4)])
    o.append(tag(coque(G, "cuir_n", "fer_c", tuple(c), 1.0, .8, .2, .14, -.3, 22, 3, True, (1, 1, 0, 0), True, angle=22), "lowerarm_l"))
    for s in (1, -1):
        p = c + (f_ * math.cos(.9) + l_ * math.sin(.9) * s) * 10.2
        o.append(tag(poutre([p, p * .4 + pr(p) * .6 + l_ * s * 2.5, pr(p) + l_ * s * 5], [1.5, 1.2, 2.2], [.8], "fer_g", tuple(d_), 4, 8, 7, 20), "lowerarm_l"))
        o.append(tag(net(H.blob(tuple(p), (1.5, 1.5, 1.5), "fer_c", sub=1), 16), "lowerarm_l"))
    o += [to_hand(q, -1) for q in incline(masse(), vers_main(unit(A3(-.30, -.72, .62))) * .9 + A3(0, 0, .5))]
    allege(o, ("lin", "chair"), .8)
    log("corps")
    return o, T


def harnais(o, k):
    """Harnais de carriere : deux bretelles, un anneau devant, un X dans le dos, la corde lovee, les coins et les pointerolles."""
    tv, D = k.vt, k.T
    pts = []
    for s in (1, -1):
        q, pt = baudrier(tv, D, (0, -1.0, 122.0), (s * .52, 0, .86), 2.5, 3.6, "cuir_o", "cuir_n")
        o.append(tag(q, "chest"))
        pts.append(pt)
        for a in (PI / 2 - .35, PI / 2 + .42, 3 * PI / 2 - .4, 3 * PI / 2 + .4):
            p, n, d = pt(a, .7)
            for e_ in (-1.5, 1.5):
                o.append(tag(net(H.blob(tuple(p + np.cross(n, d) * e_ * .85), (.62, .62, .62), "fer_c", sub=1), 16), "chest"))
        p, n, d = pt(PI / 2 - .72, .9)
        o += tags(boucle4(p, n, d, 3.0, 2.6, "fer_c", .50), "chest")
    c = tv.onto(D, [(0, 0, 122)], (0, -1, 0), 5.4)[0]                               # anneau de poitrine
    o.append(tag(tailler(H.blob(tuple(c + (0, .8, 0)), (4.4, 1.4, 4.4), "cuir_n", sub=3), 2.0, .4), "chest"))
    o.append(tag(anneau_(c + (0, -.9, 0), (1, 0, 0), (0, 0, 1), 3.4, .85, "fer_c", 25, 7), "chest"))
    o += tags(rune(7, lambda u, w: c + A3(u, -.8, w), 1.6, "rune", .34), "chest")
    c = tv.onto(D, [(0, 0, 124)], (0, 1, 0), 5.6)[0]                                 # croisillon du dos : plaque et crochet
    o.append(tag(tailler(poutre([c + (0, 0, 5.5), c + (0, .3, 0), c - (0, 0, 5.5)], [3.6, 5.2, 3.6], [1.1], "fer_g", (0, 1, 0), 4, 12, 7, 20), 2.6, .4), "chest"))
    o += tags(rune(2, lambda u, w: c + A3(-u, 1.35, w), 3.0, "rune", .42), "chest")
    for x, z in ((-2.6, 3.6), (2.6, 3.6), (-2.6, -3.6), (2.6, -3.6)):
        o.append(tag(net(H.blob(tuple(c + (x, 1.1, z)), (.75, .6, .75), "fer_c", sub=1), 16), "chest"))
    # Ceinturon large et boucle
    o.append(bague(tv, D, 101.5, 4.2, .5, .3, "cuir_o", "cuir_n", 3.6, 1.0, t="pelvis", bord=.8))
    o.append(bague(tv, D, 101.3, 1.5, .5, .3, "cuir_n", None, 4.8, .5, t="pelvis"))
    p = tv.onto(D, [(1.0, 0, 101.4)], (0, -1, 0), 5.8)[0]
    o += tags([poutre([p - (4.6, 0, 0), p + (4.6, 0, 0)], [4.0], [.8], "fer_g", (0, -1, 0), 6, 12, 5, 20)] + [net(q, 24) for q in boucle4(tuple(p + (0, -.8, 0)), (0, -1, 0), (1, 0, 0), 3.3, 2.6, "fer_c", .55)] + rune(6, lambda u, w: p + A3(u, -1.0, w), 1.7, "rune", .30), "pelvis")
    # Corde lovee a la hanche droite, un peu en arriere
    c0 = tv.onto(D, [(-22, 6.0, 95)], unit((-1, .35, 0)), 4.8)[0]
    n = unit(A3(-1, .42, .10))
    e, h = unit(np.cross((0, 0, 1), n)), unit(np.cross(n, np.cross((0, 0, 1), n)))
    w = lambda P: .22 * np.clip((100 - P[:, 2]) / 40, 0, 1)
    for i in range(4):
        a = np.linspace(0, TAU, 25)
        r1, r2 = 6.6 + .8 * (i % 2), 11.0 + 1.0 * math.sin(i * 2)
        P = c0 + n * (1.5 * (i % 3) - .4) + np.outer(np.cos(a) * r1, e) + np.outer(np.sin(a) * r2 - 9.0, h)
        P[-1] = P[0]
        o += tags([net(q, 0) for q in corde(P, .95, "cordeb", None, 44, 2, 5)], "skirt", w)
    P = [c0 + n * 3.2 + h * 1.4 + e * 3.0, c0 + n * 4.0 - h * 3, c0 + n * 3.2 - h * 5.0 - e * 3.0]
    o.append(tag(ruban(P, 1.7, "cuir_n", None, tuple(e), "pelvis", 0, .6, .3, 14, dehors=tuple(c0 - n * 10)), "pelvis"))
    # Trousse a gauche derriere : pointerolles, coin de fer, maillet
    c1 = tv.onto(D, [(15, 12, 96)], unit((.75, 1, 0)), 4.6)[0]
    n = unit(A3(.62, 1, .05))
    e = unit(np.cross((0, 0, 1), n))
    o.append(tag(tailler(poutre([c1 + (0, 0, 4), c1 - (0, 0, 9)], [6.6, 5.6], [2.2, 1.8], "cuir_o", tuple(n), 5, 12, 6, 20), 3.0, .5), "pelvis"))
    o.append(tag(poutre([c1 + n * 2.2 + (0, 0, 1.6), c1 + n * 2.2 - (0, 0, .8)], [6.9], [.5], "cuir_n", tuple(n), 5, 10, 3, 20), "pelvis"))
    for i, (x, l, m_) in enumerate(((-4.4, 9.5, "fer_c"), (-1.6, 12.5, "fer_g"), (1.4, 8.0, "fer_c"), (4.4, 11.0, "bois_g"))):
        q0 = c1 + e * x + n * .2
        o.append(tag(poutre([q0 + (0, 0, 2), q0 + (0, 0, 2 + l)], [.95], [.95], m_, tuple(n), 3 if i % 2 else 5, 8, 4, 18), "pelvis"))
        o.append(tag(poutre([q0 + (0, 0, 1.6 + l), q0 + (0, 0, 2.6 + l)], [1.35], [1.35], "fer_c", tuple(n), 3, 8, 3, 18), "pelvis"))


def jambes_(o, k):
    """Pantalon de grosse toile, tabliers de cuir sur les cuisses, genouilleres de pierre et de fer, brodequins ferres."""
    o.append(bassin(k, "panta", 78, 101, 1.3, .35, .3))
    jb, a, b = pantalon(k, "panta", 17, ([0, .06, .18, .36, .60, .82, 1], [6.8, 8.6, 9.6, 10.0, 11.4, 11.6, 10.4]), 6, 1.0, ((.10, .08, 42, .9), (.34, .10, 30, .7), (.84, .10, 30, .6)), 4)
    for a_ in (1.57, PI + .1):
        k.membre(couture_sur(jb, a, b, a_, .08, .92, pas=2.3, l=1.4, w=.18), "auto")
    pieces_jambe(k, jb, [(PI - .3, 58, 5.6, 6.0, "toile_f", None, "carre", .08, "r"), (PI + .5, 30, 4.6, 5.4, "toile_c", None, "carre", -.10, "l"), (2.3, 74, 4.8, 5.0, "toile", None, "carre", .12, "l")], a, b)
    k.membre(jb)
    TH = lambda a0, a1, m=17: np.linspace(a0, a1, m)[None]
    # Tabliers de cuir, deux pans separes : rien ne traverse les jambes
    for c_, z0, sd in (("l", 58.5, 3), ("r", 56.0, 9)):
        W = np.linspace(1, 0, 12)[:, None]
        U = TH(-1.0, 1.35)
        Z = z0 + (95 - z0) * W + 1.4 * np.sin(U * 4 + sd) * (1 - W)
        A_, B_ = k.g, k.h
        G = enroule(k.vj, k.L, A_, B_, U, (Z - A_[2]) / (B_[2] - A_[2]), 0, 20, .8)
        C = A_ + (B_ - A_) * ((Z - A_[2]) / (B_[2] - A_[2]))[..., None]
        G = C + unit(G - C) * (12.6 + 1.2 * (1 - W) + .5 * np.sin(U * 5 + sd))[..., None]
        k.membre(coque(G, "cuir_o", "cuir_n", tuple((A_ + B_) / 2), .8, 1.1, .25, .16, -.2, 17, 13, False, (0, 1, 1, 1), True, fil=(.8, .4), angle=24), "auto", c_)
        for z in (66, 84):                                                          # sangle derriere la cuisse
            t = (z - A_[2]) / (B_[2] - A_[2])
            C0 = A_ + (B_ - A_) * t
            d, f, l = repere(A_, B_)
            an = np.linspace(1.2, TAU - .9, 20)
            P = np.array([[C0 + (f * math.cos(q) + l * math.sin(q)) * 12.7 + d * h for q in an] for h in (1.4, .5, -.5, -1.4)])
            k.membre(coque(P, "cuir_n", None, tuple(C0), .5, .3, .1, .1, -.2, 20, 3, False, (0, 0, 0, 0), True, angle=24), "auto", c_)
            q = C0 + (f * math.cos(2.3) + l * math.sin(2.3)) * 13.4
            for x in boucle4(tuple(q), tuple(f * math.cos(2.3) + l * math.sin(2.3)), tuple(-f * math.sin(2.3) + l * math.cos(2.3)), 1.9, 1.7, "fer_c", .36):
                k.membre(x, "auto", c_)
    # Genouilleres : coque de fer, coin de pierre a gauche
    g_ = k.g + (0, 0, 1.0)
    for c_ in "lr":
        for i, (z0, z1, r, m_) in enumerate(((-9.5, -2.5, 11.4, "fer_g"), (2.5, 9.5, 11.6, "fer_g"), (-5.6, 6.0, 12.2, "fer_g" if c_ == "r" else "pierre_b"))):
            U, W = TH(-1.15, 1.15, 13), np.linspace(1, 0, 8)[:, None]
            zz = z0 + (z1 - z0) * W
            dom = (2.6 if i == 2 else .6) * np.cos(U / 1.15 * PI / 2) * np.sin(W * PI) ** .7
            G = np.stack([np.sin(U) * (r + dom), -np.cos(U) * (r + dom) * 1.04, zz + 1.6 * np.cos(U * 1.3) * (1 if z0 > 0 else -1 if i == 0 else 0)], 2) + (g_[0], g_[1] + 1.4, g_[2])
            q = coque(G, m_, "fer_c", (g_[0], g_[1] + 4, g_[2]), 1.0, .9, .28, .18, -.5, 13, 8, False, (1, 1, 1, 1), angle=22)
            k.membre(tailler(q, 3.4, .5, 14, 4) if m_ == "pierre_b" else q, "calf_l", c_)
        for s in (1, -1):
            k.membre(net(H.blob((g_[0] + s * 10.6, g_[1] - 4.2, g_[2]), (1.4, 1.6, 1.6), "fer_c", sub=1), 16), "calf_l", c_)
    for q in rune(5, lambda u, w: (g_[0] + u, g_[1] - 14.9 + .05 * u * u, g_[2] + w), 3.0, "rune", .40):
        k.membre(q, "calf_l", "l")
    # Brodequins
    F = chausse(k, "botte", "sombre", 25, 0, 1.06)
    semelle(k, F, "cuir_n", 3.0)
    bout(k, F, "fer_g", 11.0)
    sangles_nettes(k, F, (20.0, 13.0), "cuir_n", "fer_c", 1.1)
    couture_jambe(k, F, PI, "fil", 1.0, 11, 24, "calf_l")
    k.membre(bague_(k.p + (0, 0, 18.5), [(9.2, -2.2), (10.2, -1.4), (10.3, 1.2), (9.4, 2.2), (8.4, 1.6), (8.4, -1.6), (9.2, -2.2)], "toile_c", 24), "calf_l")


if __name__ == "__main__":
    principal2(globals())
