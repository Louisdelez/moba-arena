"""Ferreol, le Chasseur de Trains : tireur des Marches, fusil-locomotive et jambe de fer a bielles (voir CHAMPIONS_60.md, 42).

Lancer : pool.ps1 'h_ferreol:croquis42' | 'h_ferreol:champion42' | 'h_ferreol:arme42'
Les outils du debut (roue, sangle_, boulons, poche_) servent aussi a h_calixte, h_rhodia, h_tomoe et h_basile.
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import anatomie
from lot10 import *
from h_marla import baudrier, colle_a, gaine, seul, tendre, tourne, tournee

brancher(sys.modules[__name__])

TEINT = (.560, .330, .220)
GRIS, BLANC = A3(.170, .160, .158), A3(.560, .545, .520)
ZC = 10.0                                                                       # axe du canon au-dessus du poing


# ------------------------------------------------------------------ Outils communs a mes cinq champions
def roue(c, n, R, e, jante, rais, moyeu, nb=8, a0=0.0, contrepoids=True):
    """Roue de locomotive : jante a boudin, rayons, moyeu, contrepoids. n = axe vers l'exterieur. Rend (pieces, f(rayon, angle, ecart))."""
    c, n = np.asarray(c, float), unit(n)
    u = unit(np.cross(n, (0, 0, 1)) if abs(n[2]) < .9 else np.cross(n, (0, 1, 0)))
    w = np.cross(n, u)
    p = lambda r, a, h=0.0: c + (u * math.cos(a) + w * math.sin(a)) * r + n * h
    A_ = np.linspace(0, TAU, 29)[:-1]
    V, F = [], []
    pr = [(R * .80, -e * .7), (R, -e), (R * 1.06, -e * .55), (R * 1.0, -e * .2), (R * .985, e), (R * .80, e * .8)]
    for a in A_:
        V += [p(r, a, h) for r, h in pr]
    m = len(pr)
    F = [(i * m + q, ((i + 1) % 28) * m + q, ((i + 1) % 28) * m + (q + 1) % m, i * m + (q + 1) % m) for i in range(28) for q in range(m)]
    o = mesh("jante", V, F, M[jante])
    bpy_normales(o)
    L = [net(o, 24)]
    for i in range(nb):
        a = a0 + i * TAU / nb
        L.append(poutre([p(R * .16, a), p(R * .86, a)], [R * .085, R * .060], [e * .62, e * .5], rais, tuple(n), 3, 7, 2, 22))
    L.append(net(tube([c - n * e * 1.1, c - n * e, c + n * e * 1.5, c + n * e * 1.9], [R * .16, R * .24, R * .22, R * .13], 10, M[moyeu]), 22))
    if contrepoids:
        q = np.linspace(-.62, .62, 9) + a0 + PI
        G = np.array([[p(r, a, e * .62) for a in q] for r in (R * .82, R * .70, R * .56)])
        L.append(coque(G, rais, None, tuple(c - n * 9), e * .35, .2, .1, .1, -e * .9, 8, 2, False, (0, 0, 0, 0), angle=22))
    return L, p


def boulons(P, N, r, mat="laiton"):
    return [net(tube([np.asarray(p, float) - unit(n) * r * .4, np.asarray(p, float) + unit(n) * r * .45, np.asarray(p, float) + unit(n) * r * .75], [r, r, r * .62], 6, M[mat]), 18) for p, n in zip(P, N)]


def poche_(c, sx, sy, sz, mat, rabat, bouton="laiton", t="pelvis", rz=None):
    """Sacoche rigide a rabat, tournee vers l'exterieur."""
    x, y, z = c
    rz = math.degrees(math.atan2(-x, -y)) if rz is None else rz
    L = [poutre([(0, 0, -sz), (0, 0, sz)], [sx], [sy], mat, (0, 1, 0), 3.4, 12, 4, 20), poutre([(0, -.4, sz * .08), (0, -.4, sz * 1.06)], [sx * 1.08], [sy * 1.15], rabat, (0, 1, 0), 3.4, 12, 3, 20), net(H.blob((0, -sy * 1.32, sz * .16), (.95, .65, .95), bouton, sub=2), 22)]
    return [tag(place(tailler(q, 2.6, .5) if i < 2 else q, c, (0, 0, -rz)), t) for i, q in enumerate(L)]


def anneau_membre(k, V_, F, a, b, t, larg, off, mat, trim=None, ep=.55, bord=.3, tg="calf_l", cotes="lr", m=34, incl=0.0, far=20):
    """Bande qui fait le tour d'un membre a-b a la position t."""
    L = np.linalg.norm(np.asarray(b, float) - np.asarray(a, float))
    TH = np.linspace(-PI, PI, m, endpoint=False)[None]
    G = enroule(V_, F, tuple(a), tuple(b), TH, t + np.linspace(larg, -larg, 5)[:, None] / L + incl * np.sin(TH) / L, off, far, .8, True)
    k.membre(coque(G, mat, trim, tuple((np.asarray(a) + np.asarray(b)) / 2), ep, bord, .16, .12, -.3, m, 4, True, (1, 1, 0, 0) if trim else (0, 0, 0, 0), angle=26), tg, cotes)


def rayures(nom="rayures", n=2, larg=.16, res=256, travers=False):
    x = np.broadcast_to((np.arange(res) + .5) / res, (res, res))
    A = np.abs((x * n) % 1 - .5) < larg
    motif(nom, (A.T if travers else A).astype(np.float32))


# ------------------------------------------------------------------ Matieres
def matieres_():
    mats3(manteau=S_((.500, .375, .215)), manche=S_((.500, .375, .215)), doublure=S_((.120, .056, .034)), gilet=S_((.052, .060, .078)), chemise=S_((.440, .400, .330)), foulard=S_((.900, .520, .035)), salopette=S_((.062, .082, .125)), papier=S_((.780, .600, .240)),
          feutre=((.070, .056, .052), dict(rough=.72, edge=1.7, scale=.06, ao=7, bump=.14, cavity=.95)), cuirb=CUIR_((.200, .092, .040)), trou=((.010, .008, .010), dict(rough=1.0, edge=0, lo=1, hi=1, ao=0, cavity=0, bump=0)), botte=CUIR_((.085, .042, .026)), gant=CUIR_((.300, .165, .070)),
          laiton=LAITON_((.520, .300, .080)), lueur=GLOW_((1.0, .70, .10)), eclat=GLOW_((1.0, .97, .80)))
    acier_("tranchant", (.420, .440, .500), rough=.20, lo=.78, hi=1.30)
    acier_("corps", (.040, .042, .054), rough=.34)
    acier_("fonte", (.058, .058, .066), rough=.42, lo=.5, hi=2.0, edge=2.2)
    acier_("fer", (.170, .172, .190), rough=.36, lo=.5, hi=1.8)
    acier_("rouille_", (.235, .088, .036), metal=.6, rough=.5, lo=.45, hi=1.8)
    acier_("cuivre_", (.420, .160, .070), rough=.30)
    braise_("phare", (1.0, .72, .14))
    braise_("phare2", (1.0, .95, .66))
    rayures("hickory", 2, .13)
    y, x = np.meshgrid((np.arange(256) + .5) / 128 - 1, (np.arange(256) + .5) / 128 - 1, indexing="ij")
    motif("pois", ((np.hypot(x - .5, y - .5) < .17) | (np.hypot(x + .5, y + .5) < .17) | (np.abs(np.hypot(x - .5, y + .5) - .20) < .05)).astype(np.float32))
    brode("salopette", "hickory", 3.4, (.330, .345, .360), None, .0, .85)
    brode("foulard", "pois", 5.0, (.320, .070, .020), None, .0, .9)
    M["laiton"].diffuse_color, M["crin"].diffuse_color, M["phare"].diffuse_color = (.66, .42, .14, 1), (.6, .6, .58, 1), (1, .8, .2, 1)
    M["fonte"].diffuse_color, M["corps"].diffuse_color, M["fer"].diffuse_color = (.13, .13, .15, 1), (.09, .09, .11, 1), (.30, .31, .34, 1)


# ------------------------------------------------------------------ Le fusil
def terminus():
    """Fusil interminable bati comme une locomotive : chaudiere rivetee, bielles, boite a fumee, phare et chasse-boeuf."""
    L = []
    T_ = lambda pr, m_, seg=16, an=22, dx=0, dz=0: L.append(tournee(pr, m_, (dx, 0, ZC + dz), seg, an))
    # Crosse de noyer, sa plaque et ses deux tampons
    L.append(tailler(poutre([(0, 1, ZC - .6), (0, 9, ZC - 1.8), (0, 22, ZC - 5.0), (0, 40, ZC - 8.0)], [2.5, 2.3, 2.5, 2.7], [4.6, 3.2, 4.3, 6.4], "bois", (0, 0, 1), 2.8, 12, 20, 22), 4.0, .55, 16))
    L.append(poutre([(0, 39.2, ZC - 7.9), (0, 41.6, ZC - 8.2)], [3.1], [7.0], "laiton", (0, 0, 1), 4, 12, 3, 20))
    for dz in (-3.7, 3.4):
        L.append(tour([(1.1, 41), (1.1, 43.6), (2.5, 44.0), (2.7, 44.9), (2.2, 45.7), (.05, 46.1)], "fer", "y", (0, 0, ZC - 8.2 + dz), 12))
    for s in (1, -1):                                                             # plaque de crosse : rail et traverse
        L += tranche([(s * 2.35, 12, ZC - 2.6), (s * 2.6, 24, ZC - 5.5), (s * 2.75, 35, ZC - 7.4)], [(0, 1.0), (.5, 2.2), (1, 3.4)], [(0, 1.0), (.5, 2.2), (1, 3.4)], .4, [(-1, .3, "laiton"), (-.74, 1, "corps"), (.74, 1, "laiton"), (1, .3, None)], 14)
        for i in range(4):
            y = 18 + i * 4.6
            z = ZC - 4.1 - (y - 18) * .24
            L.append(net(tube([(s * 3.05, y, z + 1.1 + .25 * i), (s * 3.05, y + .6, z - 1.1 - .25 * i)], .30, 4, M["laiton"]), 20))
    # Poignee, pontet-levier
    L.append(poutre([(0, 1.6, 6.2), (0, .6, 2.0), (0, .5, -4.0), (0, 2.2, -9.6)], [2.0, 1.75, 1.85, 2.1], [3.2, 2.4, 2.5, 3.0], "bois", (0, 1, 0), 2.8, 12, 14, 24))
    for z in (3.4, .9, -1.6, -4.1):
        L.append(poutre([(0, .55, z + .85), (0, .55, z - .85)], [2.12], [2.75], "cuirb", (0, 1, 0), 3, 12, 3, 22))
    L.append(poutre([(0, 2.0, -9.0), (0, 2.5, -10.8)], [2.3], [3.2], "laiton", (0, 1, 0), 3, 12, 3, 20))
    L.append(net(tube(spline([(0, -4.0, 4.6), (0, -8.6, 2.6), (0, -9.4, -2.8), (0, -6.0, -7.4), (0, -1.0, -8.6)], 18), .66, 6, M["laiton"]), 22))
    L += tranche([(0, -2.6, 4.8), (0, -4.6, 2.2), (0, -3.4, -.4)], [(0, .9), (1, .15)], [(0, .9), (1, .15)], .6, [(-1, .2, "fer"), (0, 1, "fer"), (1, .2, None)], 8)
    # Chaudiere : virole rivetee, cercles de laiton, dome
    T_([(2.6, -7), (4.7, -6), (5.5, -4.2), (5.6, 38), (5.2, 40), (3.4, 41.5)], "fonte", 18)
    for av, w in ((-2.6, 1.0), (9.0, .8), (22.0, .8), (36.0, 1.1)):
        T_([(5.5, av - w), (6.15, av - w * .7), (6.15, av + w * .7), (5.5, av + w)], "laiton", 18)
    for av in (.4, 7.0, 34.0):
        for i in range(12):
            a = (i + .5) * TAU / 12
            e = A3(math.cos(a), 0, math.sin(a))
            L.append(net(H.blob(tuple(A3(0, -av, ZC) + e * 5.6), (.42, .42, .42), "fer", sub=1), 20))
    L.append(tour([(2.9, 4.6), (2.7, 6.0), (2.5, 7.0), (1.7, 7.9), (.05, 8.2)], "laiton", "z", (0, -15.5, ZC), 14))
    L.append(net(tube(spline([(0, -28, ZC + 5.2), (0, -28.0, ZC + 7.4), (1.6, -28, ZC + 8.4), (3.4, -28, ZC + 8.4)], 10), [.9, .8, .7, .7, .7, .7, .7, .75, 1.0, 1.0], 7, M["cuivre_"]), 24))      # sifflet
    # Manometre a gauche, regulateur (levier d'armement) a droite
    c = A3(6.1, -2.8, ZC + 1.2)
    L += [net(q, 22) for q in cabochon(tuple(c), 3.0, 3.0, "papier", "laiton", (1, 0, 0), .5, 18, 1.1)]
    for i in range(7):
        a = -.6 + i * (PI + 1.2) / 6
        e = A3(0, -math.cos(a), math.sin(a))
        L.append(net(tube([c + (.62, 0, 0) + e * 2.0, c + (.50, 0, 0) + e * 2.7], .17, 4, M["corps"]), 0))
    L.append(net(pointe([c + (.75, .3, -.5), c + (.7, -1.6, 1.7)], .34, .05, "rouille_", 4, 4), 10))
    L.append(net(tube([(-5.4, .5, ZC + .5), (-8.2, .8, ZC + .8), (-11.0, 2.4, ZC + .4)], [1.2, .8, .7], 8, M["fer"]), 24))
    L.append(net(H.blob((-11.8, 2.9, ZC + .3), (1.7, 1.7, 1.7), "laiton", sub=2), 22))
    # Essieux : trois roues par cote, bielle d'accouplement, cylindre a vapeur
    zr, ys = ZC - 3.4, (-13.5, -23.0, -32.5)
    for s in (1, -1):
        a0 = .9 if s > 0 else 2.2
        P = []
        for y in ys:
            q, p = roue((s * 6.3, y, zr), (s, 0, 0), 4.5, .75, "fer", "rouille_", "laiton", 8, a0)
            L += q
            P.append(p(2.1, a0 * s if s > 0 else PI - a0, 1.5))
        P = np.array(P)
        L.append(poutre([P[0] + (0, 1.6, 0), P[-1] - (0, 1.6, 0)], [.62], [.95], "laiton", (0, 0, 1), 4, 8, 8, 22))
        L += boulons(P, [(s, 0, 0)] * 3, 1.05, "fer")
        cy = A3(s * 6.4, -45.5, ZC - 2.4)
        L.append(net(tube([P[1] + (s * .7, 0, 0), cy + (0, 4.0, 0)], .62, 6, M["fer"]), 22))
        L.append(tour([(1.4, 4.6), (2.7, 4.2), (2.9, 3.0), (2.5, 2.4), (2.5, -3.6), (2.9, -4.2), (2.7, -5.4), (1.0, -5.9)], "fonte", "y", cy, 12))
        for y in (3.4, -4.6):
            L.append(tour([(2.4, y - .5), (3.15, y - .3), (3.15, y + .3), (2.4, y + .5)], "laiton", "y", cy, 12))
        L.append(net(tube(spline([cy + (0, -2.0, 2.2), cy + (-s * 1.0, -2.0, 5.4), (s * 2.0, -41.0, ZC + 4.2)], 9), .75, 6, M["cuivre_"]), 24))
        L.append(poutre([(s * 5.4, -2, ZC - 1.0), (s * 5.4, -43, ZC - 1.0)], [.7], [.8], "corps", (0, 0, 1), 4, 8, 6, 22))
    # Canon octogonal, colliers, tuyau de vapeur, bipied en rails
    T_([(4.3, 40), (4.1, 43), (3.0, 45), (2.75, 70), (2.45, 95)], "corps", 8, 12)
    for av, r in ((46.5, 3.9), (62.0, 3.5), (79.0, 3.35)):
        T_([(r - .7, av - 1.4), (r, av - 1.0), (r, av - .3), (r - .3, av), (r, av + .3), (r, av + 1.0), (r - .7, av + 1.4)], "laiton", 12)
        L.append(net(tube([(0, -av + .9, ZC - 4.4), (0, -av - .9, ZC - 4.4)], 1.55, 9, M["laiton"]), 22))
    L.append(net(tube([(0, -38, ZC - 4.4), (0, -96, ZC - 4.4)], .95, 8, M["cuivre_"]), 24))
    for s in (1, -1):
        L += filet_([(2.55, -49, ZC + 1.2), (2.5, -60, ZC + 1.2)], .20, "laiton", (s,))
        b = [(s * 2.0, -58.0, ZC - 6.2), (s * 3.4, -42, ZC - 7.6), (s * 3.9, -30.5, ZC - 9.3)]
        L.append(poutre(b, [.95, .8, .7], [.55], "fer", (0, 0, 1), 3, 8, 8, 22))
        L.append(net(H.blob(b[-1], (1.5, 1.5, .9), "fer", sub=1), 20))
        L.append(net(H.blob(b[0], (1.4, 1.4, 1.4), "laiton", sub=1), 20))
    # Boite a fumee : la gueule du fusil est la face d'une locomotive
    T_([(2.4, 90), (4.6, 91), (5.8, 93), (5.9, 108), (6.5, 108.8), (6.5, 110.4), (5.6, 111.4), (4.4, 112.6), (3.1, 113.4)], "fonte", 20)
    T_([(6.0, 92.6), (6.55, 93.0), (6.55, 94.2), (6.0, 94.6)], "laiton", 20)
    T_([(4.9, 111.6), (5.5, 111.7), (5.4, 112.5), (4.8, 112.7)], "laiton", 20)
    T_([(3.2, 113.0), (3.5, 114.6), (3.0, 115.6), (2.2, 115.4), (2.0, 112.0), (.05, 110.8)], "laiton", 14)
    L.append(net(H.blob((0, -112.4, ZC), (1.6, .5, 1.6), "phare", sub=2), 0))
    for i in range(10):
        a = (i + .5) * TAU / 10
        L.append(net(H.blob((math.cos(a) * 6.0, -110.9, ZC + math.sin(a) * 6.0), (.55, .5, .55), "laiton", sub=1), 20))
    for dz in (1.9, -1.9):                                                        # pentures de la porte
        L.append(poutre([(-6.6, -110.6, ZC + dz), (-3.0, -113.2, ZC + dz)], [.42], [.7], "fer", (0, 0, 1), 4, 7, 4, 22))
    L.append(tour([(2.1, 5.2), (1.75, 6.4), (1.65, 10.2), (2.3, 11.0), (3.2, 12.6), (3.3, 13.6), (2.6, 13.9), (2.1, 12.8), (.05, 11.0)], "fonte", "z", (0, -97.5, ZC), 12))
    L.append(tour([(1.8, 9.4), (2.35, 9.6), (2.35, 10.4), (1.8, 10.6)], "laiton", "z", (0, -97.5, ZC), 12))
    f = A3(0, -106.5, ZC + 9.6)                                                   # le phare
    L.append(poutre([(0, -105.5, ZC + 5.0), (0, -105.5, ZC + 6.8)], [2.0], [2.2], "corps", (0, 1, 0), 4, 8, 3, 20))
    L.append(tour([(1.0, 4.6), (2.4, 4.0), (3.4, 2.4), (3.6, -2.4), (4.2, -2.9), (4.2, -4.0), (3.5, -4.4)], "laiton", "y", f, 16))
    L.append(net(H.blob(tuple(f - (0, 3.4, 0)), (3.5, 1.7, 3.5), "phare", sub=3), 0))
    L.append(net(H.blob(tuple(f - (0, 4.7, 0)), (1.7, .9, 1.7), "phare2", sub=2), 0))
    L.append(tour([(1.1, 3.2), (.9, 4.6), (1.4, 5.0), (.05, 5.6)], "laiton", "z", f, 8))
    # Chasse-boeuf : une grille en coin dont l'arete basse coupe
    for x in np.linspace(-6.6, 6.6, 9):
        k_ = 1 - abs(x) / 6.6
        L.append(poutre([(x * .82, -107.6, ZC - 5.4), (x * .95, -110.2 - 4.5 * k_, ZC - 8.8), (x, -110.6 - 13.0 * k_, ZC - 13.4)], [.46], [.62], "rouille_", (0, 0, 1), 4, 6, 6, 22))
    L.append(poutre([(-6.4, -107.4, ZC - 5.2), (6.4, -107.4, ZC - 5.2)], [1.0], [.9], "fer", (0, 0, 1), 4, 8, 4, 20))
    for s in (1, -1):
        L += tranche([(s * 7.4, -108.6, ZC - 13.4), (s * 3.6, -116.5, ZC - 13.6), (0, -124.5, ZC - 14.2)], [(0, 1.0), (1, .9)], [(0, 1.0), (1, .9)], [(0, .75), (1, .3)], [(-1, .05, "tranchant"), (0, 1, "fer"), (1, .7, None)] if s > 0 else [(-1, .7, "fer"), (0, 1, "tranchant"), (1, .05, None)], 10, nrm=(0, 0, 1))
        L.append(poutre([(s * 6.6, -106.0, ZC - 5.0), (s * 7.0, -108.6, ZC - 13.2)], [.7], [.7], "fer", (0, 1, 0), 4, 7, 4, 22))
    # Lunette : longue-vue de laiton sur deux pieds
    zl = 12.6
    T_([(1.2, -23), (2.5, -22.6), (2.7, -20.5), (2.0, -19.0), (1.75, -6), (1.75, 12), (2.0, 13), (2.35, 25), (3.0, 27), (3.1, 34), (2.6, 34.4), (2.4, 32.6)], "laiton", 14, 22, 0, zl)
    for av in (-12.0, 2.0, 20.0):
        r = 2.35 if av < 10 else 2.65
        T_([(r - .5, av - 1.2), (r, av - .8), (r, av + .8), (r - .5, av + 1.2)], "corps", 14, 22, 0, zl)
    for av in (-1.0, 22.0):
        L.append(poutre([(0, -av, ZC + 5.0), (0, -av, ZC + zl - 1.6)], [.8, .7], [1.7, 1.2], "corps", (0, 1, 0), 4, 8, 4, 22))
    L.append(net(H.blob((0, -33.2, ZC + zl), (2.45, .7, 2.45), "phare", sub=2), 0))
    L.append(net(H.blob((0, 22.8, ZC + zl), (1.7, .5, 1.7), "phare2", sub=2), 0))
    L.append(tour([(1.0, 1.6), (1.5, 2.0), (1.5, 3.2), (.05, 3.5)], "laiton", "z", (0, -8, ZC + zl), 10))
    # Fanion de signal et etiquettes de bagages
    ruban_(L, (0, -80, ZC - 5.4), 24, 2.6, "foulard", None, 2, (.12, .42, -.9))
    ruban_(L, (0, -80, ZC - 5.4), 16, 2.0, "foulard", None, 4, (-.2, .62, -.75))
    for i, (x, y) in enumerate(((1.6, 30.0), (-1.4, 27.0))):
        p = A3(x, y, ZC - 11.4)
        L.append(net(tube([p + (0, 0, 2.4), p], .16, 4, M["corde"]), 0))
        L.append(place(poutre([(0, 0, 0), (0, 0, -5.4)], [1.6], [.16], "papier", (1, 0, 0), 6, 8, 2, 20), tuple(p), (0, 0, 30 * (1 - 2 * i))))
    return L


arme_seule = terminus


def vues_arme(c, h):
    c = (0, -40, 9)
    return [("a", 180, 4, 430, (1100, 460), c), ("b", -130, 26, 430, (1100, 460), c), ("c", -60, 12, 250, (900, 620), (0, -96, 10)), ("d", 160, 16, 230, (900, 620), (0, -14, 8))]


# ------------------------------------------------------------------ Piege a rail, porte dans le dos
def piege():
    """Machoires forgees dans deux rails cintres, dents en tire-fonds, ressorts et chaine."""
    L = []
    C = A3(5.0, 25.5, 122.0)
    n = unit(A3(.10, 1, .10))
    u = unit(np.cross(n, (0, 0, 1)))
    w = np.cross(u, n)
    w = w if w[2] > 0 else -w
    P = lambda r, a, h=0.0: C + (u * math.cos(a) + w * math.sin(a)) * r + n * h
    R = 22.0
    for s, m_, h in ((1, "rouille_", 1.6), (-1, "fonte", 0.0)):                      # deux machoires, l'une devant l'autre
        q = np.linspace(.10, PI - .10, 26) if s > 0 else np.linspace(PI + .10, TAU - .10, 26)
        L.append(poutre([P(R, a, h) for a in q], [1.1], [2.1], m_, tuple(n), 3, 9, 26, 24))
        L.append(poutre([P(R + 1.3, a, h) for a in q], [.55], [2.7], "fer", tuple(n), 4, 8, 26, 24))
        for i in range(9):
            a = q[2] + (q[-3] - q[2]) * i / 8
            L.append(net(pointe([P(R - .6, a, h), P(R - 4.4, a + .02, h + .4), P(R - 7.8, a + .05, h + 1.2)], 1.45, .04, "fer", 6, 5, None, [1, .8, .03]), 14))
    L.append(poutre([P(R + 3, 0, .8), P(-R - 3, 0, .8)], [1.7], [.9], "fonte", tuple(n), 4, 9, 10, 22))
    L += [net(x, 20) for x in cabochon(tuple(P(0, 0, 2.0)), 5.6, 5.6, "rouille_", "fer", tuple(n), .8, 16, 1.0)]
    L += boulons([P(3.6, i * TAU / 6, 2.6) for i in range(6)], [n] * 6, .7)
    for a in (0, PI):                                                             # ressorts
        t_ = np.linspace(0, TAU * 5, 60)
        c = P(R + 1.5, a, 1.0)
        L.append(net(tube([c + w * (h - .5) * 9 + u * math.cos(b) * 2.1 + n * math.sin(b) * 2.1 for h, b in zip(np.linspace(0, 1, 60), t_)], .55, 5, M["fer"]), 24))
        L.append(net(tube([c - w * 5.6, c + w * 5.6], .95, 8, M["laiton"]), 22))
    L += chaine_([P(R + 2, -1.1, 2), P(R + 6, -1.35, 4), P(R + 13, -1.5, 3), P(R + 20, -1.45, 2)], 1.6, "fer", .60)
    L.append(net(pointe([P(R + 21, -1.45, 2), P(R + 25, -1.44, 2), P(R + 32, -1.42, 1)], 1.3, .1, "rouille_", 7, 5, None, [1.5, 1, .8, .05]), 16))
    return tags(L, "chest")


# ------------------------------------------------------------------ Tete
def melon():
    """Chapeau melon cabosse, traverse d'une balle ; un ticket dans le ruban."""
    c, L = E0 + A3(0, 2.9, 6.3), []

    def bord(u, v):
        a = TAU * u
        r = 8.5 + 3.9 * np.sin(v * 1.9) / np.sin(1.9) * .9 + .3 * v
        z = (3.4 * np.abs(np.sin(a)) ** 1.6 + .5) * v ** 2.6 - 1.3 * np.abs(np.cos(a)) ** 2 * v ** 1.2 + .16 * np.sin(a * 5) * v ** 2
        return c[0] + np.sin(a) * r, c[1] - np.cos(a) * r * 1.12, c[2] + z
    L.append(coque(grille(bord, 9, 49)[:, :-1], "feutre", "cuirb", tuple(c - (0, 0, 60)), .8, .8, .26, .16, 0, 48, 8, True, (0, 1, 0, 0), True, doublure="sombre", angle=22))

    def dome(u, v):
        a = TAU * u
        t = np.clip(v, 0, 1) * PI / 2
        r = 8.9 * np.cos(t) ** .50 + .02
        z = 10.6 * np.sin(t) ** .92
        creux = 1.3 * np.exp(-((((a - 5.45 + PI) % TAU) - PI) / .50) ** 2 - ((v - .50) / .20) ** 2)
        r = r - creux * np.cos(t) ** .3
        return c[0] + np.sin(a) * r + .5 * v, c[1] - np.cos(a) * r * 1.12, c[2] + z
    G = grille(dome, 18, 45)[:, :-1]
    L.append(coque(G, "feutre", None, tuple(c), .6, .5, .1, .1, 0, 44, 17, True, (0, 0, 0, 0), angle=48))
    a = np.linspace(0, TAU, 44, endpoint=False)[None]
    kk = np.linspace(1, -1, 4)[:, None]
    G2 = np.stack([c[0] + np.sin(a) * (9.80 - .10 * kk), c[1] - np.cos(a) * (9.80 - .10 * kk) * 1.115, c[2] + 2.0 + 1.5 * kk + .25 * np.sin(a)], 2)
    L.append(coque(G2, "doublure", "cuirb", tuple(c), .55, .35, .16, .12, -.3, 44, 4, True, (1, 1, 0, 0), angle=30))
    for u, v in ((.075, .50), (.60, .58)):                                         # entree et sortie de la balle
        p = A3(*[float(x) for x in dome(np.array(u), np.array(v))])
        n_ = unit(p - c - (0, 0, 2.5))
        L.append(net(tube([p + n_ * .30, p + n_ * .72], [1.25, 1.10], 9, M["trou"]), 20))
        e1 = unit(np.cross(n_, (0, 0, 1)))
        e2 = np.cross(n_, e1)
        for i, (q, l) in enumerate(((.5, 2.6), (1.9, 1.7), (3.3, 3.1), (4.4, 1.5), (5.5, 2.2))):      # feutre fendu autour du trou
            d = e1 * math.cos(q) + e2 * math.sin(q)
            L.append(net(tube([p + n_ * .66 + d * .9, p + n_ * (.70 - .04 * l) + d * l * .6, p + n_ * (.62 - .12 * l) + d * l], [.30, .22, .04], 4, M["trou"]), 0))
    p = A3(*[float(x) for x in dome(np.array(.17), np.array(.18))])                 # ticket de train glisse dans le ruban
    n_ = unit((p - c) * (1, 1, 0))
    s_ = np.cross((0, 0, 1), n_)
    G = np.array([[p + n_ * (1.0 + .10 * z) + s_ * x + A3(0, 0, 1) * (z + .18 * x) for x in (-1.9, -.6, .6, 1.9)] for z in (4.6, 2.6, .8, -1.2)])
    L.append(coque(G, "papier", None, tuple(p - n_ * 9), .16, .2, .05, .05, -.05, 4, 3, False, (0, 0, 0, 0), True, angle=26))
    for z in (3.4, 2.4):
        L.append(poutre([p + n_ * (1.45 + .1 * z) - s_ * 1.2 + (0, 0, z - .2), p + n_ * (1.45 + .1 * z) + s_ * 1.2 + (0, 0, z + .22)], [.12], [.2], "sombre", (0, 0, 1), 4, 5, 2, 20))
    return [tag(q, "head") for q in tourne(L, c, (-3, 6, 4))]


def barbe_(v, r):
    """Barbe taillee court : meches serrees du favori au menton, moustache epaisse qui couvre la levre."""
    T = []
    D = v.D
    for rg, (e0, nb, l, w) in enumerate(((-1.08, 9, 1.9, .74), (-.99, 17, 2.5, .72), (-.90, 23, 2.7, .68), (-.80, 26, 2.8, .64), (-.70, 27, 2.7, .58), (-.61, 25, 2.4, .50), (-.53, 19, 2.0, .42))):
        for i in range(nb):
            a = ((i + r.uniform(-.25, .25)) / (nb - 1) * 2 - 1) * (.95 + .11 * rg)
            if rg >= 5 and abs(a) < (.42 if rg == 5 else .62):
                continue
            e = e0 + .19 * abs(a) ** 1.6 + r.uniform(-.06, .06)
            d = [(math.sin(b) * math.cos(f), -math.cos(b) * math.cos(f), math.sin(f)) for b, f in ((a, e), (a * 1.0, e - .10))]
            q = sur_crane(v, D, d, -.22, .26, n=3)
            t_ = unit(A3(-.42 * math.sin(a) + r.uniform(-.14, .14), -.34 * math.cos(a) - .08, -1.0))
            q = np.vstack([q, [q[-1] + t_ * l * .5 + unit(A3(*d[0]) * (1, 1, .2)) * .22, q[-1] + t_ * l * r.uniform(.85, 1.15) * (1.0 + .35 * max(0, math.cos(a)) ** 3) + unit(A3(*d[0]) * (1, 1, 0)) * .10]])
            c = GRIS * r.uniform(.7, 1.4) * (1 - .07 * rg) if abs(a) > .35 else BLANC * r.uniform(.55, .85)
            T.append(meche4(q, w * r.uniform(.8, 1.2), c, BLANC * r.uniform(.7, 1.0), 6, (.06, .8, 1, .75, .05), dehors=A3(*d[0]) * (1, 1, .2), ep=.30, vrille=r.uniform(-.5, .5)))
    for i in range(3):                                                             # favoris
        for s in (1, -1):
            q = sur_crane(v, D, [(s * .97, -.10 - .02 * i, .02 - .22 * i), (s * .95, -.16, -.20 - .22 * i)], .1, .35, n=4)
            T.append(meche4(q, 1.35, GRIS * r.uniform(.9, 1.5), BLANC * .8, 6, (.6, 1, 1, .8, .1), dehors=(s, -.2, 0), ep=.40))
    for s in (1, -1):                                                              # moustache
        for i, (x0, z0, x1, z1, w) in enumerate(((.25, -5.55, 3.9, -7.9, 1.05), (.55, -5.25, 4.3, -6.9, .95), (.15, -5.9, 2.7, -7.7, .85))):
            q = v.onto(D, [(E0[0] + s * x, 0, E0[2] + z) for x, z in ((x0, z0), (x0 + (x1 - x0) * .45, z0 - .25), (x1, z1))], (0, -1, 0), .32)
            T.append(meche4(q, w, BLANC * (.62 + .12 * i), BLANC * .95, 8, (.5, 1.05, 1.1, .8, .05), dehors=(s * .15, -1, .1), ep=.62))
    return [tag(q, "head") for q in T]


# ------------------------------------------------------------------ Le champion
def champion42():
    reset()
    rig("Manny")
    matieres_()
    bd.PLANS.clear()
    bd.PLANS.update(manteau=8.0, manche=7.0, doublure=6.0, gilet=4.5, salopette=6.0, botte=5.5, gant=4.0)
    o = []
    k = Chair(o, "homme", {"chest": .98, "clav": 1.0, "spine": .97, "pelvis": .97, "neck": 1.0, "upper": .96, "fore": .98, "mi": .97, "thigh": .95, "shin": .97})
    ride = tuple(A3(*TEINT) * (.58, .44, .40))
    anatomie.PAUP[:] = [(x, z * .60) for x, z in anatomie.PAUP]                   # paupieres lourdes, regard plisse de tireur
    anatomie.PLI[:] = [(x, z - .34) for x, z in anatomie.PLI]
    v, T = tete4(k, TEINT, dict(menton=(0, -.35, -.25), menton2=(.15, -.2, -.2), angle=(.20, 0, -.25), joue=(-.42, .40, 0), pommette=(.12, -.30, .10), arcade=(0, -.45, -.30), racine=(0, -.05, 0), nez=(.20, -.55, -.30), base_nez=(.10, -.20, -.10), aile=(.18, -.05, -.05), oreille=(.25, .1, -.1)), 13000,
                 iris=(.34, .25, .10), sourcil=BLANC * .42, poil=GRIS * .9, levres=(.330, .160, .125), barbe=.90, fronce=.50, epais=1.45, regard=(0, -.10),
                 marques=[([(4.7, -.45), (5.9, -1.15)], [.12, .03], ride, .9, True), ([(4.9, .05), (6.3, -.05)], [.12, .03], ride, .9, True), ([(4.7, .6), (6.0, 1.15)], [.10, .03], ride, .8, True), ([(1.3, -.95), (2.7, -1.35), (4.1, -1.0)], [.03, .13, .03], ride, .85, True), ([(-3.2, 5.6), (0, 5.95), (3.2, 5.6)], [.03, .09, .03], ride, .7, False), ([(-3.6, 6.9), (0, 7.2), (3.6, 6.9)], [.03, .08, .03], ride, .6, False),
                          ([(1.9, -3.3), (2.7, -4.6), (3.2, -5.8)], [.03, .10, .03], ride, .85, True), ([(2.3, -1.35), (3.6, -1.85), (4.6, -1.55)], [.02, .08, .02], ride, .8, True), ([(.75, 2.3), (.65, 3.6)], [.08, .02], ride, .8, True),
                          ([(-5.4, -1.6), (-4.2, -2.6), (-3.6, -3.9)], [.04, .15, .03], (.72, .46, .36), .95, False), ([(4.2, -2.2), (5.2, -3.2)], [.30, .10], (.070, .050, .045), .55, False), ([(-.6, -1.2), (.5, -1.5)], [.10, .26, .08], (.070, .050, .045), .45, False)])
    r = np.random.default_rng(42)
    cap = v.nu - 1.0
    T.append(tag(tailler(crane_cheveux(v, GRIS * .8, 7.0, 1.6, -7.4, .6, 0, 5.0, gonfle=.4), 2.4, .8), "head"))
    for s in (1, -1):                                                              # tempes et nuque, coupees court
        for i in range(9):
            a = 1.10 + i * .24
            x, y = s * math.sin(a), -math.cos(a)
            q = sur_crane(v, cap, [(x, y, .10), (x * .99, y * .99, -.18), (x * .90, y * .95, -.48)], .1, .7, n=5)
            T.append(tag(meche4(q, 1.55 * r.uniform(.8, 1.2), GRIS * r.uniform(.9, 1.8), BLANC * r.uniform(.6, .95), 7, (.5, 1, 1, .75, .05), vrille=r.uniform(-.2, .2)), "head"))
    T += barbe_(v, r)
    T += melon()
    log("tete")
    tv, D = k.vt, k.T
    # Chemise, gilet de cheminot, montre
    corsage(k, D, lambda a: 149.0 - 9.0 * np.exp(-(a / .34) ** 2), lambda a: 99.0 - 3.4 * np.exp(-((np.abs(a) - .20) / .12) ** 2), "gilet", "cuirb", .7, .6, 0, .4, None, .5, lisse=.9)
    q = tv.onto(D, [(0, 0, 152), (0, 0, 146), (0, 0, 141.0)], (0, -1, 0), .9)
    o.append(ruban(q, 5.6, "chemise", None, (1, 0, 0), "chest", 0, .4, .4, 12, [1.1, 1, .25], dehors=(0, 30, 140)))
    for z in (103, 109, 115, 121, 127, 133):
        p = tv.onto(D, [(.2, 0, z)], (0, -1, 0), 1.6)[0]
        o.append(tag(net(H.blob(tuple(p), (.95, .7, .95), "laiton", sub=2), 20), "belly" if z < 124 else "chest"))
    a, b = tv.onto(D, [(1.0, 0, 115), (9.5, 0, 113)], (0, -1, 0), 1.8)
    o += tags(chaine_([a, (a + b) / 2 + (0, -1.2, -4.0), b], .62, "laiton", .7), "belly")
    # Foulard jaune : deux tours, un noeud, deux pointes
    o += echarpe(((151.0, 9.8, 2.7, 1.6), (155.0, 8.7, 2.3, -1.0)), "foulard")
    p = A3(2.0, -13.2, 148.0)
    o.append(tag(tailler(H.blob(tuple(p), (2.6, 2.2, 2.3), "foulard", sub=3), 1.9, .8), "chest"))
    for dx, l, w_ in ((-4.5, 17, 4.2), (4.0, 13, 3.6)):
        o.append(ruban([p, p + (dx * .4, -2.2, -l * .3), p + (dx * .9, -2.6, -l * .7), p + (dx * 1.1, -1.8, -l)], w_, "foulard", None, (1, 0, .1), "chest", .15, .4, .4, 18, [.35, .9, 1.0, .10], vrille=[0, .3, -.2], dehors=(0, 30, 140)))
    # Cache-poussiere : pan droit rejete en arriere, bas troue par les etincelles
    ch = dechire(40, 12, (.4, 6), 6)
    tr, tl = lambda z: -np.interp(z, [20, 60, 92, 110, 128, 150], [1.62, 1.50, 1.02, .78, .70, .58]), lambda z: np.interp(z, [20, 60, 92, 110, 128, 150], [.52, .40, .42, .56, .72, .62])
    q, G = manteau(D, tv, 150.5, 19, tr, tl, "manteau", "cuirb", "doublure", 2.1, (11, 27), 9, 3.0, lambda u: ch(u) * .9 + 6 * np.sin(u * PI) ** 2, seed=9, m=92, n=44, nu=68, nv=28, bord=1.1)
    o.append(q)
    for bord_, larg in ((0, 6), (-1, 6)):                                          # revers
        Q = (G[:19, :larg + 1] if bord_ == 0 else G[:19, -larg - 1:][:, ::-1])[:, ::-1]
        d = unit((Q - (0, -1, 0)) * (1, 1, 0))
        t_, w_ = np.linspace(0, 1, larg + 1)[None, :, None], np.linspace(0, 1, 19)[:, None, None]
        c_ = Q[:, -1:] + (Q - Q[:, -1:]) * (1.35 * np.sin(np.clip(w_ + .04, 0, 1) * PI) ** .55) + d * (.8 + 1.5 * np.sin(t_ * PI * .7))
        o.append(tag(coque(c_, "manteau", "cuirb", (0, -1, 130), .7, .6, .22, .14, -.4, 8, 18, False, (0, 1, 1, 1), True, angle=24), "chest"))
        for i in (17, 21, 25):
            p = G[i, 5] if bord_ == 0 else G[i, -6]
            o.append(tag(net(H.blob(tuple(p + unit((p - (0, -1, p[2])) * (1, 1, 0)) * 1.1), (1.25, 1.25, 1.25), "laiton", sub=2), 20), "chest" if p[2] > 122 else "belly"))
    o.append(tag(col_montant(148.5, 160.5, 11.4, 14.6, "manteau", "cuirb", 1.4, 1.9, h=lambda u: 2.4 * np.sin(PI * u), doublure="doublure", evase=1.2, bord=.8), "neck"))
    # Manches, crispins d'ingenieur ; epaule droite matelassee contre le recul
    k.membre(fourreau(k.b, k.a, (-.06, 1.04), ([-.06, .10, .50, .80, .94, 1.04], [7.2, 7.5, 7.5, 7.7, 6.9, 4.2]), "manche", None, 5, .7, 28, 44, fronce=((.06, .11, 34, .9), (.50, .10, 34, .6)), seed=5, nv=22), "auto")
    k.membre(fourreau(k.c, k.b, (.34, 1.08), ([.34, .60, .95, 1.08], [6.4, 6.7, 7.3, 7.0]), "manche", None, 5, .6, 22, 44, fronce=((.92, .11, 34, .8),), seed=6, nv=16), "lowerarm_l")
    k.membre(fourreau(k.c, k.b, (-.02, .52), ([-.02, .06, .40, .52], [4.9, 5.0, 7.2, 8.6]), "gant", "cuirb", 0, 0, 14, 36, .6, .9, (0, 1), dos=True, nv=10, fil=None) if False else fourreau(k.b, k.c, (.48, 1.02), ([.48, .60, .94, 1.02], [8.8, 7.4, 5.2, 5.0]), "gant", "cuirb", 0, 0, 14, 36, .6, .9, (1, 0), dos=True, nv=10), "lowerarm_l")
    for c_ in (1, -1):
        o.append(main_(k, c_, "gant", None, .30, .42))
    S = k.a + A3(-.6, 0, 2.0)

    def bourre(u, w):
        x, y = u * 2 - 1, w
        q = y * 15.0
        z_ = np.cos(x * 1.25) * 8.8 + .55 * np.abs(np.sin(u * PI * 4)) * np.abs(np.sin(w * PI * 4)) ** .5 - 2.6 * w ** 2.0
        return np.moveaxis(S - A3(1.5, 0, 0) + A3(.86, 0, -.42) * (q - 4.0)[..., None] + A3(0, 1, 0) * (np.sin(x * 1.25) * 9.4)[..., None] + A3(.42, 0, .90) * z_[..., None], -1, 0)
    k.membre(coque(grille(bourre, 21, 25), "cuirb", "botte", tuple(S - (0, 0, 9)), 1.0, .9, .34, .2, -.6, 26, 18, False, (1, 1, 1, 1), angle=18), "pad_l", "r")
    for u_ in (.08, .92):
        for w_ in (.15, .5, .85):
            p = A3(*[float(x) for x in bourre(np.array(u_), np.array(w_))])
            k.membre(net(H.blob(tuple(p + unit(p - S) * 1.0), (.8, .8, .8), "laiton", sub=2), 20), "pad_l", "r")
    # Brassard de prime : une plaque de locomotive sur tissu jaune
    G = enroule(k.vb, k.A, k.a, k.b, np.linspace(-PI, PI, 36, endpoint=False)[None], .50 + np.linspace(.14, -.14, 5)[:, None] + .02 * np.sin(np.linspace(-PI, PI, 36, endpoint=False) * 2)[None], 4.7, 20, 1.4, True)
    k.membre(coque(G, "foulard", "botte", tuple((k.a + k.b) / 2), .6, .5, .2, .14, -.3, 36, 5, True, (1, 1, 0, 0), angle=26), "upperarm_l", "l")
    c_ = (k.a + k.b) / 2
    n_ = unit(np.cross(unit(k.b - k.a), (0, 1, 0)) * (1, 1, 1))
    n_ = n_ if n_[0] > 0 else -n_
    p = G[2, int(np.argmax((G[2] - c_) @ n_))] + n_ * .5
    k.membre([net(q_, 22) for q_ in cabochon(tuple(p), 3.3, 3.3, "corps", "laiton", tuple(n_), .5, 16, .8)][0], "upperarm_l", "l")
    for q_ in cabochon(tuple(p), 3.3, 3.3, "corps", "laiton", tuple(n_), .5, 16, .8)[1:]:
        k.membre(net(q_, 22), "upperarm_l", "l")
    u_ = unit(k.a - k.b)
    s_ = np.cross(n_, u_)
    for P_ in ([(-1.2, 1.3), (1.3, 1.3), (-.2, -1.7)],):                              # un 7
        k.membre(poutre([p + n_ * 1.2 + s_ * x + u_ * z for x, z in P_], [.34], [.42], "laiton", tuple(n_), 4, 6, 7, 20), "upperarm_l", "l")
    # Bandouliere de grosses cartouches
    q, pt = baudrier(tv, D, (0, -1.0, 121.0), (.52, 0, .85), 3.0, 3.4, "cuirb", "botte")
    o.append(tag(q, "chest"))
    for i in range(13):
        a = .52 + i * .160
        p, n_, t_ = pt(a, 1.7)
        b = np.cross(n_, t_)
        b = b if b[2] > 0 else -b
        tg = "chest" if p[2] > 122 else "belly"
        o.append(tag(net(tube([p - b * 4.0, p - b * 3.6, p - b * 3.3, p + b * 1.6, p + b * 2.3], [1.30, 1.30, 1.12, 1.12, .80], 9, M["laiton"]), 22), tg))
        o.append(tag(net(tube([p + b * 2.2, p + b * 3.6, p + b * 5.0], [.80, .66, .10], 8, M["cuivre_"]), 22), tg))
    p0 = np.array([pt(a, 2.6, -.5)[0] for a in np.linspace(.46, 2.50, 22)])
    o.append(tag(net(tube(p0, .5, 5, M["botte"]), 24), "chest"))
    p, n_, t_ = pt(.30, .8)
    o += tags(boucle4(p, n_, t_, 2.6, 3.6, "laiton", .5), "chest")
    # Ceinture, sacoches, tire-fonds, lanterne de signal
    o.append(bague(tv, D, 99.5, 2.7, .4, .8, "botte", "laiton", 2.2, .8, t="pelvis", bord=.4))
    p = tv.onto(D, [(0, 0, 99.5)], (0, -1, 0), 3.3)[0]
    o += tags(boucle4(p, (0, -1, 0), (1, 0, 0), 3.8, 3.2, "laiton", .6), "pelvis")
    o += poche_((-13.8, -11.5, 92.5), 3.9, 2.6, 4.8, "cuirb", "botte")
    for i in range(4):                                                             # tire-fonds passes dans la ceinture
        x = 7.0 + i * 2.5
        p = tv.onto(D, [(x, 0, 97)], (0, -1, 0), 4.2)[0]
        o.append(tag(net(tube([p + (0, 0, 6.0), p + (0, 0, 5.0), p + (0, 0, 4.4), p + (0, 0, -3.0), p + (.3, 0, -6.5)], [1.2, 1.35, .62, .58, .06], 6, M["rouille_"]), 20), "pelvis"))
    o += lanterne_(A3(21.5, -6.5, 84.0))
    # Salopette rayee, bottes ; a droite, l'appareil de fer : roue au genou, bielle, piston
    k.membre(fourreau(k.g + (0, 0, -8), k.h + (.4, 0, 0), (0, 1), ([0, .10, .28, .62, 1], [6.7, 7.2, 8.0, 9.5, 10.2]), "salopette", None, 4, .8, 28, 52, fronce=((.12, .09, 42, .9), (.82, .12, 34, .8)), seed=3, nv=24))
    F = chausse(k, "botte", "sombre", 44, pointe_=1.04)
    vj = k.vj
    k.membre(tailler(plaque(vj, F, .1, 1.3, np.maximum(vj.Z - 2.5, .02 - vj.Z), "sombre", 1400, .3), 3.0, .6), "foot_l")
    k.membre(tailler(plaque(vj, F, .1, .9, np.maximum(vj.Y + 14.0 + .30 * vj.Z, 1.4 - vj.Z), "cuirb", 1200, .3), 3.0, .8), "foot_l", "l")
    k.membre(tailler(plaque(vj, F, .15, 1.2, np.maximum(vj.Y + 11.5 + .30 * vj.Z, 1.4 - vj.Z), "fer", 1200, .3), 3.0, .8), "foot_l", "r")
    k.membre(fourreau(k.p, k.g, (.80, 1.04), ([.80, .86, 1.04], [7.4, 8.0, 7.6]), "cuirb", "botte", 3, .3, 14, 44, .8, .9, (1, 0), dos=True, seed=6, nv=8), "calf_l", "l")
    for t in (.30, .56):
        anneau_membre(k, vj, F, k.p, k.g, t, 1.2, .5, "cuirb", "laiton", cotes="l")
        k.membre(net(H.blob(tuple(vj.onto(F, [(k.p[0] + 1.5, -40, k.p[2] + (k.g[2] - k.p[2]) * t)], (0, -1, 0), 1.0)[0]), (1.3, .7, 1.6), "laiton", sub=2), 22), "calf_l", "l")
    jambe_fer(k, F)
    o += piege()
    p1 = [A3(9.5, -13.5, 141), A3(15.0, -5.5, 151.0), A3(14.0, 5.0, 152.5), A3(9.0, 16.0, 144), A3(6.0, 23.0, 134)]
    o.append(ruban(p1, 1.8, "botte", "laiton", (1, .2, .2), "chest", 0, .7, .4, 34, dehors=(0, 0, 130)))
    o += [to_hand(q, -1) for q in terminus()]
    log("corps")
    return o, T


def lanterne_(c):
    """Lanterne de garde-voie : verre jaune, cage de fil, chapeau perce."""
    L = [tour([(3.4, -7.2), (3.9, -6.8), (3.9, -4.8), (3.3, -4.2)], "fonte", "z", c, 14), tour([(3.0, 4.0), (3.7, 4.4), (3.5, 5.6), (2.3, 6.6), (2.2, 8.0), (2.7, 8.3), (2.4, 9.2), (.05, 9.6)], "fonte", "z", c, 14),
         tour([(2.3, -4.4), (3.2, -2.0), (3.3, .8), (2.4, 4.2)], "lueur", "z", c, 14, angle=0), tour([(.05, -3.6), (1.4, -2.4), (1.5, 0), (.6, 2.6), (.05, 3.4)], "eclat", "z", c, 8, angle=0)]
    for i in range(6):
        a = i * TAU / 6
        e = A3(math.cos(a), math.sin(a), 0)
        L.append(net(tube([c + e * 3.6 + (0, 0, -4.6), c + e * 4.2 + (0, 0, -.4), c + e * 3.4 + (0, 0, 4.6)], .24, 4, M["laiton"]), 22))
    for z in (-1.8, 1.4):
        L.append(anneau_(c + (0, 0, z), (1, 0, 0), (0, 1, 0), 4.15, .22, "laiton", 19, 4))
    t_ = np.linspace(0, PI, 15)
    L.append(net(tube(c + np.stack([0 * t_, np.cos(t_) * 4.0, 5.4 + np.sin(t_) * 8.4], 1), .34, 5, M["fer"]), 24))
    L.append(net(tube([c + (0, 0, 13.6), c + (-2.6, 1.0, 15.6)], [.9, .9], 6, M["botte"]), 24))
    return tags(L, "pelvis")


def jambe_fer(k, F):
    """Appareil de la jambe droite, modele a gauche puis retourne."""
    h, g, p, vj = k.h, k.g, k.p, k.vj
    R = lambda q, t: k.membre(q, t, "r")
    for t, off in ((.34, 1.0), (.66, .9)):
        anneau_membre(k, vj, k.L, g, h, t, 1.9, 2.1, "fer", "laiton", .8, .4, "thigh_l", "r", 34, .8, 24)
    for t in (.20, .72):
        anneau_membre(k, vj, F, p, g, t, 1.7, .7, "fer", "laiton", .8, .4, "calf_l", "r")
    G0, H1, P1 = g + A3(9.6, -.6, 1.0), g + (h - g) * .70 + A3(11.8, -.4, 0), p + A3(8.0, -.4, 1.5)
    R(poutre([G0 + (-.6, 0, 0), H1], [1.3, 1.1], [.8], "fonte", (1, 0, 0), 4, 9, 8, 22), "thigh_l")
    R(poutre([G0 + (-.6, 0, 0), (G0 + P1) / 2 + (-.6, 0, 0), P1], [1.3, 1.1, 1.0], [.8], "fonte", (1, 0, 0), 4, 9, 8, 22), "calf_l")
    L, pt = roue(G0 + (.8, 0, 0), (1, 0, 0), 6.6, .95, "fer", "rouille_", "laiton", 8, .5)
    for q in L:
        R(q, "calf_l")
    L, p2 = roue(P1 + (.6, 0, 0), (1, 0, 0), 3.5, .75, "fer", "rouille_", "laiton", 6, .5, False)
    for q in L:
        R(q, "calf_l")
    a = .5 + PI + .5
    m0, m1 = pt(3.4, a, 1.9), p2(1.7, a, 1.7)
    R(poutre([m0, (m0 + m1) / 2, m1], [1.15, .75, .95], [.55], "laiton", (1, 0, 0), 4, 8, 10, 22), "calf_l")
    for q in boulons([m0, m1], [(1, 0, 0)] * 2, 1.15, "fer"):
        R(q, "calf_l")
    H2 = H1 + A3(1.2, -2.8, -1.0)                                                 # verin : cylindre a la cuisse, tige au genou
    d = unit(m0 - H2)
    R(net(tube([H2, H2 + d * .6, H2 + d * 13.0, H2 + d * 13.8], [1.4, 1.9, 1.9, 1.2], 11, M["laiton"]), 22), "thigh_l")
    R(net(tube([H2 + d * 1.4, H2 + d * 2.6], [2.2, 2.2], 11, M["fonte"]), 22), "thigh_l")
    R(net(tube([H2 + d * 11.0, H2 + d * 12.4], [2.2, 2.2], 11, M["fonte"]), 22), "thigh_l")
    R(net(tube([H2 + d * 13, m0 - d * .4 + (.7, 0, 0)], [.75, .75], 7, M["fer"]), 22), "thigh_l")

    def tibia(u, w):                                                              # tole de tibia, rivets
        x = u * 2 - 1
        z = 38.0 - 25.0 * w - 2.0 * x * x
        c = p + (g - p) * ((z - p[2]) / (g[2] - p[2]))[..., None]
        r_ = np.interp(z, [12, 26, 40], [6.6, 7.6, 8.2]) + 1.0 * np.exp(-(x / .2) ** 2)
        return c[..., 0] + np.sin(x * 1.1) * r_, c[..., 1] - np.cos(x * 1.1) * r_, z
    R(coque(grille(tibia, 12, 15), "fonte", "laiton", tuple((p + g) / 2 + (0, 5, 0)), .8, .7, .28, .16, -.5, 14, 12, False, (1, 1, 1, 1), fil=(.6, .3), angle=18), "calf_l")

    def gen(u, w):
        x = u * 2 - 1
        z = 7.4 - 14.6 * w - 2.0 * x * x * (w * 2 - 1)
        r_ = 8.4 + 1.5 * np.cos(np.clip(z / 9, -1, 1) * PI / 2) + 1.0 * np.exp(-(x / .16) ** 2)
        return g[0] + .4 + np.sin(x * .85) * r_, g[1] - np.cos(x * .85) * r_, g[2] + 1.5 + z
    R(coque(grille(gen, 9, 15), "fer", "laiton", tuple(g + (0, 6, 1)), .8, .7, .28, .16, -.5, 14, 8, False, (1, 1, 1, 1), fil=(.5, .28), angle=18), "calf_l")
    for u in (.14, .86):                                                          # rivets des deux toles
        for w in (.12, .50, .88):
            q = A3(*[float(x) for x in tibia(np.array(u), np.array(w))])
            R(net(H.blob(tuple(q + unit((q - p) * (1, 1, 0) + (0, -2, 0)) * 1.0), (.75, .75, .75), "laiton", sub=1), 20), "calf_l")
    q = A3(*[float(x) for x in gen(np.array(.5), np.array(.5))])                   # oeil de la genouillere : un tampon de wagon
    for x in cabochon(tuple(q + (0, -.6, 0)), 2.9, 2.9, "rouille_", "laiton", (.05, -1, .05), .9, 14, 1.0):
        R(net(x, 22), "calf_l")


if __name__ == "__main__":
    heros4.VUES = heros4.VUES + (("cote", 188, 6, 560, (820, 1000), (0, 0, 98)),)
    principal2(globals())
