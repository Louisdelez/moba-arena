"""Basile, le Porc-epic : tireur du Vieux-Rouvre, garde-chasse herisse et arquebuse a souffle (voir CHAMPIONS_60.md, 46).

Lancer : pool.ps1 'h_basile:croquis46' | 'h_basile:champion46' | 'h_basile:arme46'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from lot10 import *
from h_ferreol import anneau_membre, boulons, poche_, rayures
from h_hilda import trace_peau
from h_marla import baudrier, gaine, seul, tourne, tournee

brancher(sys.modules[__name__])
SQUELETTE = "Manny"
BRUN, SOMBRE, FAUVE, CREME, PALE = A3(.105, .056, .032), A3(.034, .020, .016), A3(.260, .150, .080), A3(.760, .600, .310), A3(.920, .810, .520)
ZC = 11.0


# ------------------------------------------------------------------ Matieres
def cotele(res=256):
    x = (np.arange(res) + .5) / res
    motif("cotele", np.tile(np.clip((np.abs((x * 8) % 1 - .5) - .30) * 14, 0, 1)[None], (res, 1)).astype(np.float32))


def matieres_():
    cotele()
    mats3(gilet=S_((.034, .086, .046)), giletf=S_((.150, .130, .062)), chemise=S_((.400, .345, .245)), velours=S_((.125, .072, .040)), foulard=S_((.330, .185, .040)), corde_=S_((.300, .200, .095)), papier=S_((.640, .560, .400)), feuille=S_((.150, .190, .045)),
          cuirb=CUIR_((.150, .072, .034)), cuirn=CUIR_((.052, .034, .026)), laiton=LAITON_((.560, .350, .105)), lueur=GLOW_((1.0, .78, .22)), eclat=GLOW_((1.0, .95, .74)),
          corne=((.060, .045, .040), dict(rough=.34, edge=1.6, scale=.06, ao=6, bump=.1, cavity=.9)), croc=((.700, .430, .170), dict(rough=.35, edge=1.2, scale=.06, ao=5, bump=.05, cavity=.8)), truffe=((.022, .016, .018), dict(rough=.22, edge=1.6, scale=.1, ao=5, bump=.15, cavity=.8)),
          if_=((.340, .140, .050), dict(rough=.40, edge=1.9, scale=.05, ao=7, bump=.14, cavity=.95)), if2=((.135, .054, .026), dict(rough=.46, edge=1.8, scale=.05, ao=7, bump=.20, cavity=.95)), encre=((.020, .024, .050), dict(rough=.18, edge=1.2, ao=4, bump=0, cavity=.5)),
          trou=((.010, .008, .010), dict(rough=1.0, edge=0, lo=1, hi=1, ao=0, cavity=0, bump=0)))
    acier_("tranchant", (.420, .420, .440), rough=.22, lo=.75, hi=1.3)
    acier_("fer", (.120, .115, .115), rough=.40, lo=.5, hi=1.9)
    braise_("braise", (1.0, .80, .26))
    brode("gilet", "cotele", 3.4, (.022, .058, .032), None, .0, 1.0)
    brode("velours", "cotele", 3.0, (.080, .046, .028), None, .0, 1.0)
    M["crin"].diffuse_color = (.45, .33, .20, 1)
    for n, c in (("gilet", (.11, .25, .13)), ("velours", (.26, .17, .11)), ("laiton", (.72, .52, .22)), ("if_", (.55, .29, .13)), ("if2", (.28, .14, .08)), ("fer", (.27, .26, .26)), ("tranchant", (.62, .62, .64)), ("braise", (1, .85, .40)), ("corne", (.13, .11, .10)), ("croc", (.8, .55, .25)), ("truffe", (.05, .04, .045)), ("encre", (.05, .06, .12)), ("trou", (.02, .02, .02))):
        M[n].diffuse_color = (*c, 1)


# ------------------------------------------------------------------ Piquants
BANDES = [(0, .60, SOMBRE), (.10, .95, SOMBRE * 1.3), (.13, 1.0, CREME * .85), (.33, 1.02, CREME), (.36, 1.0, BRUN), (.62, .84, SOMBRE * 1.3), (.65, .80, PALE), (.90, .34, PALE), (1.0, .02, PALE * 1.1)]
POILS = [(0, .8, SOMBRE * .7), (.35, 1.05, SOMBRE * 1.5), (.75, .6, BRUN * 1.5), (1.0, .03, FAUVE)]


def piquants(P, D, L, R, seed=1, t="chest", bandes=BANDES, seg=5, chute=.10, ecart=.12, lueur=0.0, aplat=1.0, wave=None):
    """Un paquet de piquants en un seul maillage : P pieds, D directions, L longueurs, R rayons ; bandes = [(t, rayon, couleur)]."""
    g = np.random.default_rng(seed)
    P = np.asarray(P, float)
    m, n = len(P), len(bandes)
    D = unit(np.broadcast_to(np.asarray(D, float), (m, 3)) + g.normal(0, ecart, (m, 3)))
    L = np.broadcast_to(np.asarray(L, float), (m,)) * g.uniform(.84, 1.14, m)
    R = np.broadcast_to(np.asarray(R, float), (m,)) * g.uniform(.88, 1.14, m)
    s = np.array([b[0] for b in bandes])
    # les bandes ne tombent pas toutes a la meme hauteur
    S = np.clip(s[None] + np.where((s > .05) & (s < .95), 1, 0)[None] * g.uniform(-.06, .06, (m, 1)), 0, 1)
    r = np.array([b[1] for b in bandes])
    C = np.array([b[2] for b in bandes])
    u = unit(np.cross(D, (.13, .21, 1.0)))
    w = np.cross(D, u)
    X = P[:, None] + D[:, None] * (L[:, None] * S)[..., None] + A3(0, 0, -1) * (chute * L[:, None] * S ** 2)[..., None]
    a = np.arange(seg) * TAU / seg
    V = X[:, :, None] + (u[:, None, None] * np.cos(a)[None, None, :, None] + w[:, None, None] * np.sin(a)[None, None, :, None] * aplat) * (R[:, None] * r[None])[..., None, None]
    i, b, q = np.meshgrid(np.arange(m), np.arange(n - 1), np.arange(seg), indexing="ij")
    o0, q = (i * n * seg + b * seg).ravel(), q.ravel()
    F = np.stack([o0 + q, o0 + (q + 1) % seg, o0 + seg + (q + 1) % seg, o0 + seg + q], 1)
    o = mesh("piquants", V.reshape(-1, 3), F, M["crin"])
    bpy_normales(o)
    K = np.clip(C[None] * g.uniform(.82, 1.16, (m, 1, 1)), 0, 1)
    lum = np.where(s > .80, lueur, 0)[None, :, None] * np.ones((m, n, 1))
    set_col(o, "peint", np.repeat(np.concatenate([np.broadcast_to(K, (m, n, 3)), lum], 2)[:, :, None], seg, 2).reshape(-1, 4).astype(np.float32))
    set_col(o, "champ", np.full((m * n * seg, 4), -9, np.float32))
    o = net(o, 44)
    return o if t is None else tag(o, t) if wave is None else tag(o, t, wave)


def feuille_(c, d, n, l, mat="feuille", nerv="laiton"):
    """Feuille de chene : limbe lobe, nervure."""
    c, d, n = np.asarray(c, float), unit(d), unit(n)
    n = unit(n - d * (n @ d))
    e = np.cross(d, n)
    U, W = np.meshgrid(np.linspace(-1, 1, 7), np.linspace(0, 1, 15))
    lob = np.sin(W * PI) ** .6 * (.30 + .10 * np.sin(W * TAU * 3.2 - .6))
    G = c + d * (W * l)[..., None] + e * (U * lob * l)[..., None] + n * ((-.10 * U ** 2 - .12 * W ** 2) * l)[..., None]
    return [coque(G, mat, None, tuple(c - n * 20), .3, .2, .05, .05, 0, 6, 14, False, (0, 0, 0, 0), True, angle=26), net(tube([c - d * l * .22, c + d * l * .4 + n * .3 - n * .02 * l, c + d * l * .93 - n * .10 * l], [.32, .30, .08], 5, M[nerv]), 24)]


def gland_(c, d, r=1.6):
    """Un gland de chene en laiton et bois."""
    c, d = np.asarray(c, float), unit(d)
    return [net(tube([c - d * .4 * r, c, c + d * .9 * r, c + d * 1.9 * r, c + d * 2.3 * r], [.8 * r, .98 * r, r, .55 * r, .06], 9, M["if_"]), 26), net(tube([c - d * 1.1 * r, c - d * .9 * r, c - d * .2 * r, c + d * .15 * r], [.2 * r, .85 * r, 1.22 * r, 1.12 * r], 9, M["laiton"]), 24)]


# ------------------------------------------------------------------ L'arme
def arquebuse():
    """Arquebuse a souffle : tronc d'if creuse, cercles de laiton, embouchure de sarbacane, soufflet, roue de piquants."""
    L = []
    T_ = lambda pr, m_, seg=16, an=22, dx=0, dz=0: L.append(tournee(pr, m_, (dx, 0, ZC + dz), seg, an))
    # Crosse d'if, d'un seul morceau avec la poignee
    co = [(-1, .45, "if2"), (-.72, 1.0, "if_"), (.55, 1.0, "laiton"), (.68, 1.05, "if2"), (1, .5, None)]
    L.append(tailler(poutre([(0, -7, ZC - 1.5), (0, 4, ZC - .5), (0, 14, ZC - 1.8), (0, 24, ZC - 4.5), (0, 35, ZC - 7.0)], [3.6, 3.4, 2.7, 3.0, 3.6], [4.8, 4.6, 4.2, 6.2, 8.8], "if_", (0, 0, 1), 2.7, 14, 26, 22), 4.0, .5, 12))
    L.append(poutre([(0, 33.6, ZC - 6.7), (0, 36.4, ZC - 7.3)], [3.9], [9.3], "laiton", (0, 0, 1), 2.8, 14, 3, 20))
    L.append(poutre([(0, 1.8, ZC - 2), (0, 1.0, 3.0), (0, 1.2, -4.0), (0, 3.6, -9.5)], [2.2, 1.9, 1.95, 2.5], [3.2, 2.6, 2.6, 3.4], "if2", (0, 1, 0), 2.6, 12, 14, 24))
    for z in (3.6, 1.2, -1.2, -3.6):
        L.append(poutre([(0, 1.0, z + .85), (0, 1.0, z - .85)], [2.35], [3.0], "cuirb", (0, 1, 0), 3, 12, 3, 22))
    L.append(net(H.blob((0, 4.2, -10.6), (2.9, 3.7, 1.6), "laiton", sub=2), 22))
    L.append(net(tube(spline([(0, -3.4, 5.6), (0, -9.4, 4.2), (0, -10.0, -2.0), (0, -5.0, -6.6), (0, .6, -7.6)], 18), .70, 6, M["laiton"]), 22))
    L.append(net(pointe([(0, -3.4, 5.2), (0, -5.6, 2.0), (0, -4.0, -1.4)], .8, .15, "fer", 7, 5), 16))
    for s in (1, -1):                                                              # feuille de chene incrustee dans la crosse
        L += feuille_((s * 3.5, 30.5, ZC - 8.4), (0, -1, .30), (s, 0, 0), 13.0, "laiton", "if2")
        L += boulons([(s * 3.4, 9.0, ZC - .6), (s * 3.7, -1.0, ZC - 4.0)], [(s, 0, 0)] * 2, 1.0, "laiton")
    # Culasse de laiton : fenetres ou couve la lumiere
    T_([(3.0, -10), (4.6, -9.4), (6.4, -6), (6.9, -3), (6.9, 8), (6.2, 10.4), (5.0, 11.4)], "laiton", 18, 20, 0, 3.0)
    for av in (-2.6, 7.6):
        T_([(6.8, av - 1.1), (7.5, av - .7), (7.5, av + .7), (6.8, av + 1.1)], "fer", 18, 20, 0, 3.0)
    for i in range(7):
        a = PI / 2 + (i - 3) * .52
        p = A3(math.cos(a) * 6.75, -2.5, ZC + 3 + math.sin(a) * 6.75)
        L.append(net(H.blob(tuple(p), (.95 + .3 * abs(math.sin(a)), 3.0, .95 + .3 * abs(math.cos(a))), "braise", sub=2), 0))
    # Embouchure de sarbacane, en corne, qui remonte vers la bouche
    P = spline([(0, 8, ZC + 3.5), (0, 14, ZC + 5.5), (0, 19, ZC + 10.5), (0, 21.5, ZC + 17.0)], 16)
    L.append(net(tube(P, np.interp(np.linspace(0, 1, 16), [0, 1], [2.3, 1.7]), 9, M["laiton"]), 24))
    d = unit(P[-1] - P[-2])
    L.append(net(tube([P[-1] - d * 1.4, P[-1] + d * .4, P[-1] + d * 3.4, P[-1] + d * 4.6, P[-1] + d * 4.4], [2.3, 2.1, 2.5, 3.3, 2.0], 10, M["corne"]), 24))
    for i in (4, 9):
        e = unit(P[i + 1] - P[i])
        L.append(net(tube([P[i] - e * .7, P[i] + e * .7], [2.75, 2.65], 9, M["fer"]), 22))
    # Canon : tronc d'if, noueux, a pans
    prof = [(4.6, 9), (5.0, 11), (4.5, 24), (4.7, 38), (4.2, 52), (4.6, 64), (5.2, 70)]
    q = tournee(prof, "if_", (0, 0, ZC + 3), 10, 14)
    V = getV(q)
    a = np.arctan2(V[:, 2] - ZC - 3, V[:, 0])
    k = 1 + .05 * np.sin(a * 3 + V[:, 1] * .10) + .03 * np.sin(V[:, 1] * .33 + a * 2)
    V[:, 0] *= k
    V[:, 2] = ZC + 3 + (V[:, 2] - ZC - 3) * k
    setV(q, V)
    L.append(tailler(q, 5.0, .4, 14, 4))
    for av, r in ((12.0, 5.5), (30.0, 5.25), (47.0, 5.05), (62.0, 5.25)):
        T_([(r - .9, av - 1.6), (r, av - 1.2), (r + .25, av), (r, av + 1.2), (r - .9, av + 1.6)], "laiton", 16, 20, 0, 3)
    for y, z_, s in ((-21, 1.0, 1), (-38, -1.4, -1), (-55, 1.8, 1)):               # noeuds du bois
        L.append(net(H.blob((s * 4.4, y, ZC + 3 + z_), (1.3, 2.6, 1.9), "if2", sub=2), 24))
    # Bouche en tromblon
    T_([(5.0, 68), (5.6, 69), (5.7, 72), (6.6, 77), (8.8, 82), (10.8, 85.2), (11.4, 85.8), (11.2, 86.8), (10.2, 86.6), (7.6, 82.0), (5.2, 77.5), (4.0, 74), (.1, 74)], "laiton", 20, 22, 0, 3)
    T_([(5.7, 72.6), (6.5, 73.0), (6.9, 74.6), (6.5, 75.2)], "fer", 18, 20, 0, 3)
    T_([(.05, 79.0), (3.0, 78.6), (5.2, 77.8), (5.6, 77.0)], "braise", 14, 0, 0, 3)
    for i in range(8):                                                             # petales graves sur le pavillon
        a = (i + .5) * TAU / 8
        n_ = A3(math.cos(a), 0, math.sin(a))
        c = A3(0, 0, ZC + 3)
        L.append(net(tube([c + n_ * 7.0 - (0, 77.0, 0), c + n_ * 9.4 - (0, 81.8, 0), c + n_ * 11.2 - (0, 84.6, 0)], [.18, .42, .20], 5, M["if2"]), 20))
    L.append(piquants([(0, -66, ZC + 3), (1.4, -68, ZC + 4.4), (-1.3, -68, ZC + 2.0)], [(0, -1, .01), (.10, -1, .06), (-.09, -1, -.05)], [44, 31, 28], [2.0, 1.4, 1.4], 3, None, ecart=0, chute=0, lueur=.55, seg=7))
    # Roue de piquants a gauche : le magasin
    c = A3(10.0, -9.0, ZC + 4.0)
    L += [tour([(1.0, -4.2), (5.4, -4.0), (6.0, -3.2), (6.0, 3.0), (5.2, 3.9), (1.2, 4.3)], "laiton", "x", c, 18), tour([(5.9, -1.8), (6.8, -1.4), (6.8, 1.4), (5.9, 1.8)], "if2", "x", c, 18), tour([(.8, 4.0), (2.6, 4.3), (2.6, 5.3), (1.4, 6.0), (.05, 6.1)], "fer", "x", c, 10)]
    A = np.arange(11) * TAU / 11 + .1
    D = np.stack([0 * A + .06, np.cos(A), np.sin(A)], 1)
    L.append(piquants(c + D * 5.4, D, [15 - 3.0 * (math.sin(a) < -.5) for a in A], 1.15, 5, None, ecart=.03, chute=.02, lueur=.20))
    L += boulons([c + (4.0, math.cos(a) * 4.0, math.sin(a) * 4.0) for a in A[::2]], [(1, 0, 0)] * 6, .6, "fer")
    # Soufflet de cuir sous le canon, tringle
    pr = [(.1, 6.4)]
    for i in range(6):
        pr += [(3.4, 6.2 - i * 2.1), (5.0, 5.2 - i * 2.1)]
    pr += [(3.4, -6.6), (.1, -6.8)]
    c = A3(0, -26.5, ZC - 8.6)
    L.append(tour(pr[::-1], "cuirb", "z", c, 14, (1, 1.35), angle=18))
    for z, r in ((7.0, 5.2), (-7.6, 5.4)):
        L.append(tour([(.1, -.9), (r - .5, -.9), (r, -.4), (r, .4), (r - .5, .9), (.1, .9)], "if2", "z", c + (0, 0, z), 14, (1, 1.35)))
    for s in (1, -1):
        L.append(net(tube([c + (s * 5.6, 0, 7.4), c + (s * 6.0, 1.2, 0), c + (s * 5.6, 0, -8.0)], [.55, .7, .55], 6, M["laiton"]), 22))
    L.append(net(tube(spline([c + (0, 3, -8.6), c + (0, 12, -7.0), c + (0, 17.5, -2.0)], 9), .7, 6, M["laiton"]), 24))
    # Hausse en bois de cerf
    for s in (1, -1):
        L.append(net(pointe([(0, -50, ZC + 8.0), (s * 1.6, -50.5, ZC + 11.0), (s * 3.2, -51.5, ZC + 13.4), (s * 2.6, -53.0, ZC + 16.6)], 1.0, .08, "croc", 10, 6, None, [1, .9, .6, .05]), 22))
    # Ficelle, glands, feuille, chiffon rouge
    for i, (y, l) in enumerate(((-60.5, 7), (-62.5, 11))):
        p = A3((-1) ** i * 2.6, y, ZC - 2.2)
        L.append(net(tube([p, p + (0, .6, -l)], .28, 4, M["corde_"]), 24))
        L += gland_(p + (0, .7, -l - 1.4), (0, .1, -1), 1.7)
    a = np.linspace(0, TAU * 3, 46)
    L.append(net(tube(np.stack([np.cos(a) * 5.4, -58.6 - a / TAU * 1.25, ZC + 3 + np.sin(a) * 5.4], 1), .55, 5, M["corde_"]), 24))
    L += feuille_((3.6, -61.0, ZC - .4), (.30, -.10, -1), (1, -.4, .2), 9.0)
    return L


arme_seule = arquebuse


def vues_arme(c, h):
    c = (0, -28, 10)
    return [("a", 0, 6, 330, (1000, 560), c), ("b", -55, 22, 330, (1000, 560), c), ("c", 180, 6, 330, (1000, 560), c), ("d", -110, 10, 260, (1000, 560), (0, -20, 10))]


# ------------------------------------------------------------------ Tete
def tete_porc_epic():
    """Museau court et rond, petits yeux noirs sous un gros sourcil, moustache creme, pipe eteinte."""
    e = lambda x, y, z: tuple(E0 + (x, y, z))
    v = Vol(E0 + (-14, -20, -16), E0 + (14, 16, 14), .21)
    w = v.new()
    w.add(ell(e(0, 3.6, 1.6), (8.5, 9.2, 7.6)))
    w.add(limb([e(0, -1.5, -.8), e(0, -7.0, -2.0), e(0, -10.8, -2.7)], [6.8, 5.6, 4.3]), 2.4)
    w.add(limb([e(0, 0, -6.4), e(0, -5.6, -8.2), e(0, -9.4, -7.8)], [5.6, 3.9, 2.6]), 1.0)
    w.add(mir(ell(e(5.6, -1.6, -4.4), (4.6, 5.0, 4.6))), 1.8)                       # joues
    w.add(mir(limb([e(1.0, -8.0, 2.6), e(3.9, -7.6, 3.6), e(7.4, -3.0, 4.0)], [1.2, 1.8, 1.0])), 1.0)      # sourcils lourds, tombant vers le nez
    w.sub(mir(ell(e(4.3, -8.4, .9), (2.0, 2.4, 1.5))), .7)
    w.add(mir(ell(e(2.1, -12.2, -4.0), (2.6, 2.6, 2.1))), .9)                       # babines rondes
    w.sub(limb([e(0, -15.6, -3.2), e(0, -14.8, -5.6)], [.28, .34]), .3)
    w.sub(mir(limb([e(0, -15.0, -5.9), e(2.6, -12.8, -6.3), e(5.2, -8.4, -6.6), e(6.8, -6.0, -6.9)], [.40, .44, .40, .12])), .35)          # bouche qui tombe
    w.add(mir(ell(e(9.0, 3.4, 2.4), (1.6, 2.6, 3.1), rot(0, 14, -24))), .5)          # petites oreilles rondes
    w.sub(mir(ell(e(10.0, 2.2, 2.5), (1.2, 1.7, 2.1), rot(0, 14, -24))), .4)
    v.nu = w.D
    o = v.mesh(w.D, M["crin"], 10500)
    tailler(o, 1.7, .42, 16, 3, lambda P: sstep(3.2, 1.8, np.hypot(np.abs(P[:, 0]) - 4.2, P[:, 2] - E0[2] - .9)) * (P[:, 1] < E0[1] - 3))

    def f(p):
        x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
        c = np.tile(BRUN * 1.25, (len(p), 1))
        c = melange(c, FAUVE, sstep(-5.5, -9.5, y) * sstep(-7.0, -3.0, z) * .85)
        c = melange(c, CREME * .85, sstep(-8.6, -11.6, y) * sstep(1.0, -2.2, z))      # museau clair
        c = melange(c, SOMBRE * 1.3, np.exp(-(((x - 4.3) / 3.0) ** 2 + ((z - 1.0) / 2.2) ** 2)) * (y < -2) * .95)      # masque autour des yeux
        c = melange(c, CREME * .9, np.exp(-((z + 3.6 + .5 * (x - 4)) / 1.1) ** 2) * sstep(3.6, 5.6, x) * sstep(9.5, 7.5, x) * (y < 0) * .85)           # virgule creme sur la joue
        c = melange(c, SOMBRE * 1.4, sstep(3, 8, y))
        c = melange(c, SOMBRE, sstep(-7.4, -9.2, z) * .6)
        c = melange(c, SOMBRE * .5, np.exp(-((z + 6.2) / .55) ** 2) * (y < -6) * .8)
        return c
    pelage(o, f)
    T = [net(o, 22)]
    # Truffe
    vt = Vol(E0 + (-5, -19, -6), E0 + (5, -9, 4), .20)
    b = vt.new()
    b.add(ell(e(0, -13.9, -1.0), (3.2, 2.0, 2.0)))
    b.add(mir(ell(e(2.0, -13.6, -1.3), (1.7, 1.7, 1.5))), .7)
    b.sub(mir(limb([e(1.2, -15.9, -1.5), e(2.6, -15.2, -1.0), e(3.8, -13.9, -1.6)], [.62, .50, .15])), .25)
    T.append(net(tailler(vt.mesh(b.D, M["truffe"], 1500), 1.3, .4), 30))
    r = np.random.default_rng(46)
    for s in (1, -1):
        T += oeil_bete(e(s * 4.15, -6.75, .75), (s * .30, -.95, .02), 1.72, "corne", .80, .52, paup=(26, -30, -13, SOMBRE * 2.2))
        for i in range(5):                                                         # sourcils en broussaille
            p = E0 + A3(s * (1.7 + 1.35 * i), -9.4 + .42 * i ** 1.5, 2.9 + .42 * i - .06 * i * i)
            d = A3(s * (.42 + .13 * i), -.55 + .10 * i, .50 - .04 * i)
            T.append(meche4([p - d * .6, p + d * 1.2, p + d * 2.6 + (0, 0, .1), p + d * 4.0 + (s * .5, .8, -1.3)], .86 * r.uniform(.85, 1.15), CREME * r.uniform(.45, .8), PALE * r.uniform(.8, 1.0), 6, (.6, 1.05, .9, .5, .03), ep=.5, vrille=r.uniform(-.3, .3)))
        for i in range(8):                                                         # moustache epaisse qui cache la bouche
            a = i / 7
            p = E0 + A3(s * (.5 + 4.2 * a), -14.4 + 3.4 * a ** 1.4, -3.7 - .5 * a)
            d = unit(A3(s * (.30 + .75 * a), -.42 + .20 * a, -.95 + .28 * a))
            T.append(meche4([p - d * .5, p + d * 1.4 + (0, -.4, 0), p + d * 3.4, p + d * (5.2 + 1.6 * a) + (s * .5, .8, .5)], 1.12 * r.uniform(.85, 1.15), CREME * r.uniform(.6, .95), PALE * r.uniform(.85, 1.1), 7, (.6, 1.1, 1, .6, .03), dehors=(s * .3, -1, .1), ep=.5, vrille=r.uniform(-.2, .2)))
        for i in range(12):                                                        # favoris
            t = i / 11
            p = E0 + A3(s * (7.6 + 1.1 * math.sin(t * 3)), -2.2 + 2.6 * t + .7 * (i % 2), 1.2 - 10.0 * t)
            q = p + A3(s * (2.8 + .8 * t), 2.6, -2.2 - 1.0 * t)
            z_ = q + A3(s * (1.6 - .8 * t) + r.uniform(-.5, .5), 2.6, -3.4 - 1.2 * t)
            T.append(meche4([p, (p + q) / 2 + (s * .8, -.4, .5), q, z_], 1.75 * r.uniform(.8, 1.2), BRUN * r.uniform(.8, 1.4), (FAUVE if i % 3 else CREME) * r.uniform(.8, 1.1), 6, (.6, 1, .95, .6, .02), dehors=(s, -.5, .2), ep=.42))
        for x in (.80,):                                                           # deux grandes incisives
            T.append(net(poutre([e(s * x, -14.3, -5.2), e(s * x, -14.5, -7.0), e(s * x * .95, -14.0, -8.4)], [.72, .72, .60], [.42, .40, .16], "croc", (0, 1, 0), 3, 8, 6, 24), 24))
    for i in range(9):                                                             # barbe courte sous le menton
        a = (i - 4) / 4
        p = E0 + A3(a * 4.2, -9.6 + 2.2 * a * a, -9.6)
        T.append(meche4([p + (0, .5, 1.0), p + (a * .5, -.5, -1.6), p + (a * 1.0, .3, -4.4 + 1.4 * abs(a))], 1.3 * r.uniform(.85, 1.15), BRUN * r.uniform(.8, 1.3), CREME * r.uniform(.6, 1.0), 6, (.7, 1.05, .9, .5, .03), dehors=(a * .4, -1, 0), ep=.45))
    # Pipe eteinte, au coin gauche
    P = spline([e(4.4, -10.8, -6.4), e(7.0, -13.6, -6.9), e(10.4, -16.8, -9.6), e(12.0, -18.6, -12.2), e(12.8, -19.6, -12.6)], 14)
    T.append(net(tube(P, np.interp(np.linspace(0, 1, 14), [0, .2, 1], [.75, .62, 1.0]), 7, M["corne"]), 24))
    T.append(net(tube([P[4] - unit(P[5] - P[4]) * .5, P[4] + unit(P[5] - P[4]) * .5], [.92, .92], 8, M["laiton"]), 20))
    c = E0 + A3(13.0, -20.0, -10.4)
    T += [tour([(.1, -3.2), (1.2, -3.0), (2.0, -1.9), (2.15, 0), (1.85, 2.0), (2.0, 2.9), (1.45, 3.0), (1.3, 2.0), (.1, 1.8)], "if2", "z", c, 13), tour([(1.9, 1.1), (2.15, 1.4), (2.15, 1.9), (1.9, 2.2)], "laiton", "z", c, 13), tour([(.05, 2.25), (1.3, 2.0)], "trou", "z", c, 10, angle=0)]
    # Herse du crane : du front a la nuque
    C, R_ = E0 + A3(0, 3.6, 1.6), A3(8.3, 9.0, 7.4)
    P, D, L = [], [], []
    for i, a0 in enumerate(np.linspace(2.35, -.35, 9)):                             # a0 : pi = nez, 0 = nuque
        n = 5 + (i % 2) + (i > 2)
        for k_ in range(n):
            b = (k_ - (n - 1) / 2) * (.34 if i < 3 else .40)
            d = A3(math.sin(b), math.cos(b) * math.cos(a0), math.cos(b) * math.sin(a0))
            P.append(C + d * R_ * .93)
            D.append(unit(d * .75 + A3(d[0] * .3, .62, .42 - .10 * i * .4)))
            L.append((12.5 + 2.6 * i) * (1 - .10 * abs(k_ - (n - 1) / 2)))
    T.append(piquants(P, D, L, np.interp(np.arange(len(P)), [0, len(P)], [.62, .98]), 7, None, ecart=.09, chute=.06, lueur=.03))
    T.append(piquants(np.array(P)[:, None].repeat(2, 1).reshape(-1, 3) + r.normal(0, .9, (len(P) * 2, 3)), np.array(D).repeat(2, 0), 6.0, 1.05, 8, None, POILS, 4, .1, .22))
    # Une plume de rapport derriere l'oreille droite
    T.append(piquants([e(-9.6, 8.0, 4.4)], [(-.12, -1, .22)], [21], [.62], 2, None, ecart=0, chute=0))
    T = [tag(q, "head") for q in T]
    c = E0 + (0, 3.0, -9.0)
    for q in T:
        setV(q, c + (getV(q) - c) * 1.10)
    log("tete")
    return v, T


# ------------------------------------------------------------------ Le champion
def pied(k):
    """Grosse patte plantigrade, quatre griffes."""
    a = k.p
    v = Vol((a[0] - 12, -24, -.5), (a[0] + 14, 14, 24), .36)
    w = v.new()
    w.add(limb([a + A3(-.2, .6, 14), a + A3(0, .4, 5), a + A3(0, .4, -1.6), (a[0] + .4, -6.0, 4.4)], [6.0, 5.4, 5.4, 4.8]))
    w.add(ell((a[0], a[1] + 4.0, 3.4), (4.4, 4.4, 3.4)), 2.0)
    pts = [(-4.4, -13.6, 2.3), (-1.4, -15.8, 2.5), (2.0, -15.6, 2.4), (5.2, -13.2, 2.2)]
    for x, y, r in pts:
        w.add(limb([(a[0] + x * .6, -6, 3.6), (a[0] + x, y, 2.5)], [3.2, r]), .9)
    q = v.mesh(np.maximum(w.D, .15 - v.Z).astype(np.float32), M["crin"], 2600)
    L = [net(pelage(tailler(q, 2.2, .6, 18, 4), lambda p: melange(np.tile(BRUN * 1.2, (len(p), 1)), SOMBRE * 1.3, sstep(-150, -158, p[:, 2]))), 24)]
    for x, y, r in pts:
        L.append(net(pointe([(a[0] + x, y - r * .4, 3.2), (a[0] + x * 1.03, y - r - 1.8, 3.0), (a[0] + x * 1.05, y - r - 4.2, .7)], 1.15, .10, "corne", 7, 6, None, [1, .9, .06]), 22))
    return L


def tronc(k, D, a0, a1, zt, zb, mat, trim, off, bombe=0.0, m=33, n=15, cotes=(1, 1, 1, 1), bord=.8, ep=.8, fil=None, t="chest", plis=0.0, **kw):
    """Pan de vetement pose sur le torse, d'un angle a l'autre ; bombe = ventre."""
    u, w = np.linspace(0, 1, m)[None], np.linspace(0, 1, n)[:, None]
    th = a0 + (a1 - a0) * u
    top, bot = (f(th) if callable(f) else f + 0 * th for f in (zt, zb))
    Z = top + (bot - top) * w
    G = enroule(k.vt, D, (0, -1, 70), (0, -1, 170), th + 0 * w, (Z - 70) / 100, off, 36, 2.0)
    b = bombe * np.exp(-((Z - 106) / 15.0) ** 2) * np.clip(np.cos(th * .82), 0, 1) ** 1.2 + plis * pli(Z * .55 + th * 3) * np.exp(-((Z - 112) / 14) ** 2)
    G = G + np.stack([np.sin(th) * b * .9, -np.cos(th) * b, 0 * b], 2)
    q = coque(G, mat, trim, (0, -1, float(np.mean(Z))), ep, bord, .3, .18, -.5, m - 1, n - 1, False, cotes, True, fil=fil, angle=24, **kw)
    return tag(q, t), G


def lambeau(G, i0, i1, j0, j1, off, mat, trim, n=4, m=7, ep=.6, bord=.7, bas=0.0, cotes=(1, 1, 1, 1), t="chest"):
    """Piece cousue sur un pan G (rangs i, colonnes j) : poche, rabat ou rapiecage qui epouse le ventre ; bas = pointe du rabat."""
    J, I_ = np.meshgrid(np.linspace(j0, j1, m), np.linspace(0, 1, n))
    I_ = i0 + (i1 - i0 + bas * (1 - np.abs(np.linspace(-1, 1, m))[None])) * I_
    a, b = np.clip(I_.astype(int), 0, G.shape[0] - 2), np.clip(J.astype(int), 0, G.shape[1] - 2)
    x, y = (I_ - a)[..., None], (J - b)[..., None]
    P = (G[a, b] * (1 - y) + G[a, b + 1] * y) * (1 - x) + (G[a + 1, b] * (1 - y) + G[a + 1, b + 1] * y) * x
    N = unit(P - np.stack([0 * J, 0 * J + 4, P[..., 2]], 2))
    P = P + N * (off + .5 * np.sin(np.linspace(0, PI, m))[None, :, None])
    return tag(coque(P, mat, trim, (0, 4, float(P[..., 2].mean())), ep, bord, .25, .18, -.4, m - 1, n - 1, False, cotes, True, angle=24), t), P


def champion46():
    reset()
    rig("Manny")
    matieres_()
    bd.PLANS.clear()
    bd.PLANS.update(gilet=6.5, velours=6.0, chemise=5.0, cuirb=5.0, foulard=5.0, cuirn=5.0)
    o = []
    k = Chair(o, "homme", {"pelvis": 1.22, "spine": 1.30, "chest": 1.18, "clav": 1.15, "neck": 1.45, "upper": 1.22, "fore": 1.28, "mi": 1.20, "hand": 1.16, "thigh": 1.16, "shin": 1.14})
    v, T = tete_porc_epic()
    tv, D = k.vt, k.T
    fu = lambda p: melange(np.tile(BRUN * .9, (len(p), 1)), SOMBRE, sstep(0, 8, p[:, 1]))
    for z, g_, r_, t in ((TRONC + TETE, lambda p: (p[:, 2] < E0[2] - 6) & (p[:, 2] > 90) & ((p[:, 2] < 153) | (np.abs(p[:, 0]) < 12)), .40, "auto"), (AVANT, None, .50, "auto"), (MAIN, None, .70, "auto")):
        q = k.peau(z, g_, "crin", nom="poil")
        apply_mod(q, "DECIMATE", ratio=r_)
        pelage(q, fu)
        o.append(tag(net(q, 26), t))
    # Griffes, poil des avant-bras
    for s in (1, -1):
        for d in ("thumb", "index", "middle", "ring", "pinky"):
            a, b = (A3(*j(d + "_0%d" % i, s)) for i in (2, 3))
            u = unit(b - a)
            if s < 0:                                                              # main fermee sur l'arme : les griffes suivent le poing
                continue
            o.append(tag(net(pointe([b + u * 1.6, b + u * 3.4 + (0, -.1, -.2), b + u * 5.6 + (0, -.2, -.9)], .85, .06, "corne", 6, 6, None, [1, .85, .05]), 22), "hand_l"))
    g = np.random.default_rng(4)
    ux = unit(k.b - k.c)
    e1 = unit(np.cross(ux, (0, 1, 0)))
    e2 = np.cross(ux, e1)
    P, D_ = [], []
    for i in range(70):
        a, t_ = i * 2.39996, g.uniform(.04, .80)
        n_ = e1 * math.cos(a) + e2 * math.sin(a)
        P.append(k.c + (k.b - k.c) * t_ + n_ * np.interp(t_, [0, .5, 1], [3.6, 5.2, 5.8]))
        D_.append(unit(-ux + n_ * .42))
    k.membre(piquants(P, D_, 6.5, 1.15, 9, None, [(0, .8, SOMBRE), (.4, 1.05, BRUN * 1.2), (.8, .5, FAUVE), (1, .03, CREME * .8)], 4, .05, .12, aplat=.5), "lowerarm_l")
    # Chemise de lin, gilet a cotes coupe dans le dos
    tronc_ = lambda *a, **kw: tronc(k, D, *a, **kw)
    o.append(tronc_(-1.5, 1.5, lambda a: 148.0 - 3.0 * np.exp(-(a / .35) ** 2), 100.0, "chemise", None, 1.2, 4.0, 33, 12, (0, 0, 0, 0))[0])
    zt = lambda s: lambda a: 147.5 - 23.0 * np.exp(-(np.clip(s * a, 0, 9) / .40) ** 1.6) - 6.0 * sstep(1.15, 1.6, np.abs(a))
    zb = lambda a: 91.0 - 6.5 * np.exp(-((np.abs(a) - .28) / .26) ** 2) + 2.0 * sstep(1.0, 1.8, np.abs(a))
    for s in (-1, 1):
        q, G = tronc_(-.10 * s, 1.95 * s, zt(s), zb, "gilet", "giletf", 2.4 + (.6 if s > 0 else 0), 6.0, 27, 17, (1, 1, 1, 1), 1.1, 1.0, None)
        o.append(q)
        if s > 0:
            GL = G
        # Poches basses a rabat ; a droite, une piece de cuir recousue
        if s < 0:
            o.append(lambeau(G, 10.8, 13.7, 5.6, 12.6, 1.0, "gilet", "giletf", 4, 8)[0])
            q, P = lambeau(G, 10.0, 11.5, 5.2, 13.0, 1.9, "giletf", "cuirb", 4, 8, .7, .6, .5)
            o.append(q)
            o += tags(gland_(P[2, 4] + unit(A3(P[2, 4][0], P[2, 4][1] - 4, 0)) * 1.0, (0, -.1, -1), 1.0), "chest")
            q, P = lambeau(G, 5.4, 8.6, 9.0, 15.5, .8, "cuirb", None, 4, 7, .5)
            o.append(q)
            R_ = np.vstack([P[0], P[1:, -1], P[-1, ::-1], P[::-1, 0]])
            for a, b in zip(R_[:-1], R_[1:]):                                      # points de couture
                l = np.linalg.norm(b - a)
                if l < .5:
                    continue
                c, d = (a + b) / 2, np.cross(unit(b - a), unit((a + b) / 2 - (0, 4, a[2])))
                n_ = unit(c - (0, 4, c[2])) * .55
                o.append(tag(net(tube([c + d * .95 + n_ * .6, c + n_ * 1.3, c - d * .95 + n_ * .6], [.12, .24, .12], 4, M["corde_"]), 24), "chest"))
        R = G[0, 1:9]
    pt = lambda x, z, off=0.0: (lambda i, j_: GL[i, j_] + unit(GL[i, j_] - (0, 4, GL[i, j_][2])) * (1.0 + off))(int(np.argmin(np.abs(GL[:, 4, 2] - z))), int(np.argmin(np.abs(GL[8, :, 0] - x))))
    for z in (120, 113.5, 107, 100.5, 94):                                         # boutons-glands
        p = pt(1.3, z, .3)
        o += tags([net(q, 22) for q in cabochon(tuple(p), 1.25, 1.25, "if_", "laiton", (0, -1, .04), .8, 10, .7)], "chest")
    for s in (1, -1):                                                              # revers de peau
        P = [(s * 9.2, 5.0, 150.4), (s * 10.6, -3.0, 150.0), *[tuple(x) for x in tv.onto(D, [(s * 8.4, 0, 142), (s * 5.4, 0, 133), (s * 2.0, 0, 125.5)], (0, -1, 0), 4.6)]]
        o.append(ruban(P, 2.7, "giletf", "cuirb", (1, 0, 0), "chest", 0, .7, .4, 24, [.8, 1.0, 1.25, 1.0, .35], dehors=(0, 0, 130)))
    # Foulard, plaque de garde, porte-plumes
    o += echarpe(((151.6, 10.8, 2.7, 2.2), (148.6, 11.6, 2.3, 2.6)), "foulard")
    p = A3(-1.0, -13.4, 145.0)
    o.append(tag(tailler(H.blob(tuple(p), (2.5, 2.1, 2.2), "foulard", sub=3), 1.8, .8), "chest"))
    for dx, l in ((-3.6, 11), (2.2, 9)):
        o.append(ruban([p, p + (dx * .4, -1.2, -l * .35), p + (dx * .8, -1.4, -l * .7), p + (dx, -1.2, -l)], 2.7, "foulard", None, (1, 0, .2), "chest", .10, .4, .4, 14, [.4, .9, 1.05, .12], vrille=[0, .3, -.2], dehors=(0, 30, 140)))
    p = pt(9.5, 131, .4)
    n_ = unit(A3(.30, -1, .10))
    o += tags([net(tailler(q, 9, 0), 22) for q in feuille_(p + (0, 0, 4.6), (0, -.10, -1), tuple(n_), 9.5, "laiton", "if2")], "chest")
    q0 = pt(11.5, 121, .5)
    n_ = unit(A3(.5, -1, 0))
    P = np.moveaxis(np.array([[q0 + A3(.88, .44, 0) * x + (0, 0, z) + n_ * (.5 + .4 * math.cos(x * .35)) for x in np.linspace(-4, 4, 7)] for z in (1.5, -1, -4, -6.5)]), 0, 0)
    o.append(tag(coque(P, "gilet", "giletf", tuple(q0 - n_ * 20), .6, .8, .25, .15, -.3, 6, 4, False, (1, 1, 1, 1), True, angle=24), "chest"))
    o.append(piquants([q0 + A3(.88, .44, 0) * x + (0, 0, -3) + n_ * .4 for x in (-2.4, 0, 2.2)], [(-.10, -.10, 1), (0, -.14, 1), (.14, -.08, 1)], [13, 15, 12], .62, 11, "chest", ecart=.02, chute=0))
    # Manches retroussees
    k.membre(fourreau(k.b, k.a, (.10, 1.04), ([.10, .30, .55, .85, 1.04], [9.0, 8.9, 8.6, 8.4, 6.2]), "chemise", None, 6, .9, 20, 44, .6, .8, (0, 0), dos=True, seed=5, nv=16, fronce=((.22, .10, 40, .9), (.7, .12, 36, .7))), "auto")
    for t in (.06, .15):
        anneau_membre(k, k.vb, k.A, k.b, k.a, t, 1.3, 2.6, "chemise", None, 1.1, .3, "upperarm_l", "lr")
    # Brassard gauche, cuir et trois piquants de rechange
    k.membre(gaine(k.vb, k.A, k.c, k.b, (.12, .72), 1.3, "cuirb", "cuirn", 0, 0, (), 12, 40, .7, .8, (1, 1), dos=True, nv=9), "lowerarm_l", "l")
    for t in (.24, .58):
        anneau_membre(k, k.vb, k.A, k.c, k.b, t, .9, 2.1, "cuirn", "laiton", .5, .22, "lowerarm_l", "l")
    n0 = unit(A3(.3, -.35, .9) - ux * (A3(.3, -.35, .9) @ ux))
    w0 = np.cross(ux, n0)
    k.membre(piquants([k.c + ux * 1.0 + n0 * 8.0 + w0 * x for x in (-2.2, 0, 2.2)], [tuple(ux + n0 * .10)] * 3, [20, 23, 19], .80, 12, None, ecart=.02, chute=0), "lowerarm_l", "l")
    ceinture(o, k, tv, D)
    # Culotte de velours, guetres, pattes
    k.membre(fourreau(k.g + (0, 0, -9), k.h + (.4, 0, 0), (0, 1), ([0, .08, .20, .45, .75, 1], [8.6, 10.6, 11.2, 11.8, 13.2, 13.2]), "velours", "cuirb", 6, 1.0, 28, 56, .7, 1.3, (1, 0), dos=True, fronce=((.10, .08, 40, 1.2), (.32, .10, 36, .8), (.86, .10, 32, .8)), seed=3, nv=24))
    k.membre(gaine(k.vj, k.L, k.p + (0, 0, 3.0), k.g, (.0, .86), ([0, .1, .5, .86], [2.0, 1.5, 1.3, 1.6]), "cuirb", "cuirn", 0, .2, ((.10, .10, 40, .5), (.4, .1, 40, .3)), 20, 44, .8, .9, (1, 1), dos=True, seed=2, nv=14), "calf_l")
    for i in range(6):
        z = 14.5 + i * 5.2
        q = enroule(k.vj, k.L, tuple(k.p), tuple(k.g), np.array([[.95]]), np.array([[(z - k.p[2]) / (k.g[2] - k.p[2])]]), 2.5, 22, 0)[0, 0]
        k.membre(net(H.blob(tuple(q), (.80, .80, .80), "laiton", sub=1), 20), "calf_l")
    anneau_membre(k, k.vj, k.L, k.p, k.g, .80, 1.2, 2.6, "cuirn", "laiton", .6, .3, "calf_l", "lr")
    for q in pied(k):
        k.membre(q, "foot_l")
    criniere(o, k, tv, D)
    o += [to_hand(q, -1) for q in arquebuse()]
    log("corps")
    return o, T


def ceinture(o, k, tv, D):
    """Large ceinturon, besace en bandouliere, carnet au bout de sa chaine, encrier."""
    q, G = tronc(k, D, -PI, PI, 96.6, 90.2, "cuirn", "laiton", 5.4, 6.0, 65, 5, (1, 1, 0, 0), .5, 1.0, None, "pelvis")
    o.append(q)
    p = G[2, 32] + (0, -1.2, 0)
    o += tags(boucle4(p, (0, -1, 0), (1, 0, 0), 4.6, 4.0, "laiton", .72), "pelvis")
    o += tags(feuille_(p + (0, -.4, 3.0), (0, 0, -1), (0, -1, 0), 6.0, "laiton", "if2"), "pelvis")
    q, pt = baudrier(tv, D, (0, -1.0, 124.0), (-.62, 0, .78), 2.0, 5.2, "cuirb", "cuirn")
    V = getV(q)                                                                     # la sangle passe sur le ventre
    a = np.arctan2(V[:, 0], -(V[:, 1] + 1))
    b = 4.8 * np.exp(-((V[:, 2] - 106) / 15.0) ** 2) * np.clip(np.cos(a * .82), 0, 1) ** 1.2
    setV(q, V + np.stack([np.sin(a) * b, -np.cos(a) * b, 0 * b], 1))
    o.append(tag(q, "chest"))
    # Besace ventrue
    c = A3(25.5, -1.0, 84.0)
    L = [tailler(poutre([c + (0, 0, 9.0), c + (0, 0, 3), c + (.6, 0, -6), c + (0, 0, -10.0)], [8.4, 9.4, 9.8, 7.8], [4.0, 5.2, 5.6, 4.2], "cuirb", (1, 0, 0), 3.4, 16, 12, 22), 4.0, .6)]
    U, W = np.meshgrid(np.linspace(-1, 1, 13), np.linspace(0, 1, 9))
    G = np.stack([c[0] - 3.6 + 8.6 * np.sin(np.clip(W * 1.5, 0, 1) * PI / 2) + .5 * np.cos(U * 1.4) - 1.0 * W ** 3, c[1] + U * (9.0 + .6 * W), c[2] + 10.4 - 14.0 * np.clip(W - .28, 0, 1) - 3.6 * np.abs(U) ** 3 * 0 + 3.0 * np.abs(U) ** 2.5 * W], 2)
    L.append(coque(G, "cuirb", "cuirn", tuple(c), .7, .9, .3, .2, -.4, 12, 8, False, (1, 1, 1, 1), True, angle=22))
    for s in (1, -1):
        L.append(poutre([c + (5.6, s * 4.6, 6.0), c + (6.6, s * 4.6, 0), c + (6.4, s * 4.6, -5.0)], [1.0], [.35], "cuirn", (1, 0, 0), 3, 8, 6, 20))
        L += boucle4(c + (7.1, s * 4.6, -1.5), (1, 0, 0), (0, 1, 0), 1.6, 1.5, "laiton", .34)
    for i, (y, l) in enumerate(((-5, 8), (-1.5, 11), (3.0, 7))):                   # rouleaux de papier qui depassent
        a = c + A3(-.6, y, 8.0)
        d = unit(A3(.10, .12 * (i - 1), 1))
        L += [net(tube([a, a + d * l], [1.35, 1.35], 9, M["papier"]), 24), net(tube([a + d * l * .55, a + d * (l * .55 + 1.0)], [1.5, 1.5], 9, M["foulard"]), 22)]
    o += tags(L, "pelvis")
    # Carnet de proces-verbaux
    c = A3(-15.6, -17.0, 82.0)
    R = rot(6, -10, 38)
    def pose_(q):
        setV(q, c + getV(q) @ np.asarray(R).T)
        return tag(q, "pelvis")
    o += [pose_(x) for x in (poutre([(0, -1.5, 0), (0, 1.5, 0)], [4.4], [6.0], "papier", (0, 0, 1), 9, 14, 2, 20), poutre([(0, -2.1, 0), (0, -1.4, 0)], [4.8], [6.4], "foulard", (0, 0, 1), 9, 14, 2, 20), poutre([(0, 1.4, 0), (0, 2.1, 0)], [4.8], [6.4], "foulard", (0, 0, 1), 9, 14, 2, 20), poutre([(-4.4, 0, -6.3), (-4.4, 0, 6.3)], [.7], [2.2], "cuirn", (0, 1, 0), 4, 8, 3, 20), poutre([(0, -2.4, -6.6), (0, -2.5, 6.6)], [.55], [.25], "laiton", (0, 1, 0), 4, 6, 3, 20))]
    o += [pose_(x) for x in feuille_((0, -2.4, 3.6), (0, 0, -1), (0, -1, 0), 7.0, "laiton", "cuirn")]
    o += tags(chaine_([(-9.0, -19.5, 94.0), (-13.5, -20.5, 90.5), (-15.4, -17.6, 88.6)], .85, "laiton", .55), "pelvis")
    # Encrier
    c = A3(9.6, -20.4, 87.0)
    o += tags([tour([(.1, -4.2), (2.4, -4.0), (3.0, -2.8), (3.0, .6), (1.6, 2.2), (1.5, 3.2)], "encre", "z", c, 12), tour([(1.4, 3.0), (2.0, 3.2), (2.0, 4.4), (.1, 4.8)], "corne", "z", c, 10), net(tube([c + (0, 0, 4.4), c + (0, 1.0, 7.4)], [.5, .5], 5, M["cuirn"]), 22)], "pelvis")
    o.append(tag(anneau_(c + (0, 0, -1.0), (1, 0, 0), (0, 1, 0), 3.15, .42, "laiton", 15, 5), "pelvis"))


def criniere(o, k, tv, D):
    """L'enorme criniere : neuf rangs de piquants, de la nuque aux reins, et la queue en grelot."""
    r = np.random.default_rng(12)
    surf = lambda a, z, off: enroule(tv, D, (0, -1.0, 70), (0, -1.0, 170), np.asarray(a, float), (np.asarray(z, float) - 70) / 100, off, 40, 1.0)
    for i, z in enumerate(np.linspace(153, 92, 10)):
        f_ = i / 9
        n = (7, 9, 11, 11, 12, 11, 11, 10, 9, 7)[i]
        e = (.80, 1.00, 1.10, 1.12, 1.12, 1.10, 1.05, 1.0, .92, .80)[i]
        a = PI + np.linspace(-e, e, n) + r.uniform(-.05, .05, n) + .05 * (-1) ** i
        P = surf(a[None], np.full((1, n), z) + r.uniform(-1.6, 1.6, (1, n)), .2)[0]
        x = np.linspace(-1, 1, n)
        up = np.interp(f_, [0, .25, .6, 1], [1.25, .95, .38, -.25])
        d = np.stack([np.sin(a) * 1.05, -np.cos(a), up + 0 * a], 1)
        l = np.interp(f_, [0, .2, .55, 1], [36, 46, 43, 30]) * (1 - .16 * np.abs(x) ** 2)
        t = "chest" if z > 122 else "spine_02" if False else "belly" if z > 100 else "pelvis"
        o.append(piquants(P, d, l, np.interp(f_, [0, .3, 1], [1.05, 1.40, 1.15]), 20 + i, t, ecart=.085, chute=.12, lueur=.03))
        m = n * 3                                                                  # sous-poil sombre qui cache les pieds
        a = PI + np.linspace(-e - .12, e + .12, m)
        P = surf(a[None], np.full((1, m), z - 2) + r.uniform(-3, 3, (1, m)), -.3)[0]
        d = np.stack([np.sin(a) * .8, -np.cos(a) * .8, up * .5 - .35 + 0 * a], 1)
        o.append(piquants(P, d, 11.0, 1.7, 40 + i, t, POILS, 4, .15, .22, aplat=.55))
    # Longues soies souples au milieu, plus fines
    a = PI + r.uniform(-.7, .7, 26)
    P = surf(a[None], r.uniform(118, 150, (1, 26)), .2)[0]
    o.append(piquants(P, np.stack([np.sin(a) * .8, -np.cos(a), .9 + 0 * a], 1), 56, .55, 61, "chest", [(0, .8, SOMBRE), (.5, 1.0, BRUN), (.54, 1.0, CREME), (1, .03, PALE)], 4, .28, .10))
    # Queue : petits tubes creux qui cliquettent
    c = surf(np.array([[PI]]), np.array([[89.0]]), 1.0)[0, 0]
    a = np.arange(14) * 2.39996
    q = np.sqrt((np.arange(14) + .5) / 14)
    d = np.stack([np.cos(a) * q * .5, .85 + 0 * a, -.55 + np.sin(a) * q * .5], 1)
    o.append(piquants(c + d * 1.0, d, 17, 1.5, 63, "pelvis", [(0, .5, SOMBRE), (.45, .55, BRUN), (.5, .95, CREME), (.92, 1.05, PALE), (.96, .8, CREME * .4), (1, .05, SOMBRE)], 6, .1, .05))


if __name__ == "__main__":
    heros4.VUES = heros4.VUES + (("cote", 188, 6, 560, (820, 1000), (0, 0, 98)),)
    principal2(globals())
