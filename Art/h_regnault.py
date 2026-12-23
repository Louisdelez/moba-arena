"""Regnault, le Grand Roque : maitre d'echecs-automate de la cour de Hautegarde (voir CHAMPIONS.md, numero 16).

Lancer : blender -b --factory-startup -P Art/h_regnault.py -- croquis16 | champion16 | arme16
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from heros4 import *
import anatomie
import armes
from armes import tranche, miroir, filet_, bagues, poignee, ruban_, acier_, braise_

brancher(sys.modules[__name__])
_coque = bd._coque

PORC = (.770, .745, .720)
IVOIRE, EBENE, ORP = A3(.620, .565, .470), A3(.040, .038, .054), A3(.560, .330, .085)
TROU = [(1.9, 8.2), (1.2, 5.2), (2.3, 3.6), (1.0, 2.3), (1.55, .7), (1.35, -1.3), (2.9, -2.4), (2.5, -4.2), (4.3, -5.4), (5.9, -4.4), (7.6, -5.0), (9.5, -2.0), (9.5, 9.0)]


# ------------------------------------------------------------------ Outils
def damier(res=512):
    """Deux cases sur deux, un filet entre les cases."""
    y, x = np.meshgrid((np.arange(res) + .5) / res * 2, (np.arange(res) + .5) / res * 2, indexing="ij")
    A = ((np.floor(x) + np.floor(y)) % 2).astype(np.float32)
    img = bpy.data.images.new("damier", res, res, alpha=False, float_buffer=True)
    img.colorspace_settings.name = "Non-Color"
    img.pixels.foreach_set(np.repeat(A[..., None], 4, 2).astype(np.float32).ravel())
    img.update()
    return img


def dans(P, poly):
    """Points (x, z) a l'interieur d'un polygone."""
    x, z, r = P[:, 0], P[:, 1], np.zeros(len(P), bool)
    for a, b in zip(poly, poly[1:] + poly[:1]):
        r ^= ((a[1] > z) != (b[1] > z)) & (x < (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1] + 1e-9) + a[0])
    return r


def roue(c, n, r, dents, ep, mat, trou=.45, rayons_=4, tour=0.0):
    """Roue dentee ajouree ; c centre, n axe."""
    c, n = np.asarray(c, float), unit(n)
    f = A3(0, 0, 1) if abs(n[2]) < .9 else A3(0, -1, 0)
    e = unit(np.cross(f, n))
    h = np.cross(n, e)
    m = dents * 4
    a = np.arange(m) / m * TAU + tour
    R = np.where(np.arange(m) % 4 < 2, r, r * .82)
    pt = lambda R_, z: [c + (e * math.cos(b) + h * math.sin(b)) * k + n * z for b, k in zip(a, np.broadcast_to(R_, m))]
    V = pt(R, ep) + pt(R, -ep) + pt(r * .66, ep) + pt(r * .66, -ep)
    F = []
    for i in range(m):
        j_ = (i + 1) % m
        F += [(i, m + i, m + j_, j_), (i, j_, 2 * m + j_, 2 * m + i), (2 * m + i, 2 * m + j_, 3 * m + j_, 3 * m + i), (3 * m + i, 3 * m + j_, m + j_, m + i)]
    o = mesh("roue", V, F, M[mat])
    bpy_normales(o)
    L = [net(o, 20)]
    L.append(net(tube([c - n * ep * 1.5, c + n * ep * 1.5], [r * trou * .62] * 2, 10, M[mat]), 24))
    for i in range(rayons_):
        b = tour + i * TAU / rayons_
        d = e * math.cos(b) + h * math.sin(b)
        L.append(poutre([c + d * r * .2, c + d * r * .72], [r * .09 + .06], [ep * .8], mat, tuple(n), 4, 8, 2, 24))
    return L


def tournage(P, prof, mat, seg=20, ax=(0, 0, 1), angle=24):
    """Piece tournee : prof = [(rayon, hauteur)] le long de ax, posee en P."""
    o = lathe(prof, seg, M[mat], "tour")
    ax = unit(ax)
    f = unit(np.cross((0, 1, 0) if abs(ax[1]) < .9 else (1, 0, 0), ax))
    g = np.cross(ax, f)
    V = getV(o)
    setV(o, np.asarray(P, float) + V[:, :1] * f + V[:, 1:2] * g + V[:, 2:3] * ax)
    return net(o, angle)


def creneaux(c, ax, r, n, h, ep, mats_, larg=.62, a0=0.0, galb=0.0):
    """Couronne de merlons autour d'un axe."""
    c, ax = np.asarray(c, float), unit(ax)
    f = unit(A3(0, -1, 0) - ax * (A3(0, -1, 0) @ ax))
    g = np.cross(ax, f)
    L = []
    for i in range(n):
        a = a0 + (i + .5) * TAU / n
        w = TAU / n * larg

        def bloc(u, v, a=a, w=w):
            b = a + (u - .5) * w
            R = r + galb * v
            d = f * np.cos(b)[..., None] + g * np.sin(b)[..., None]
            P = c + d * R[..., None] + ax * (h * (1 - v))[..., None]
            return P[..., 0], P[..., 1], P[..., 2]
        mat, trim = mats_[i % len(mats_)]
        L.append(_coque(grille(bloc, 5, 7), mat, trim, tuple(c), ep, .45, .16, .10, -ep * .5, 5, 4, False, (1, 0, 1, 1), True, angle=26))
    return L


# ------------------------------------------------------------------ L'arme
def sceptre():
    """Le roi blanc au bout d'une hampe d'ebene ; sa lumiere filtre par six meurtrieres."""
    armes.matieres()
    braise_("soleil_l", (1.0, .62, .16))
    braise_("soleil_v", (1.0, .86, .50))
    L = [tournage((0, 0, 0), [(0, -52), (1.75, -51), (1.85, -30), (1.70, 10), (2.3, 18)], "ebene", 12)]
    poignee(L, -9.0, 9.0, 1.82, "ebene_s", "or_", 1.5, .95)
    for i in range(5):                                                           # tambours en damier sur le bas de la hampe
        L.append(tournage((0, 0, -46.0 + i * 3.3), [(0, 0), (2.25, 0), (2.5, .35), (2.5, 2.95), (2.25, 3.3), (0, 3.3)], "ivoire" if i % 2 == 0 else "ebene", 8, angle=30))
    for t0 in (0, PI):                                                           # deux filets d'or qui s'enroulent entre les bagues
        a = np.linspace(0, TAU * 1.25, 26)
        L.append(net(tube([(1.92 * math.cos(q + t0), 1.92 * math.sin(q + t0), -27.0 + 15.6 * q / (TAU * 1.25)) for q in a], .30, 5, M["or_"]), 24))
    for z, r, h in ((-10.8, 2.7, 1.7), (9.2, 2.7, 1.7), (-29.3, 2.9, 1.0), (-27.6, 2.6, .8), (-47.4, 2.9, 1.2), (12.6, 2.3, .8), (16.3, 3.0, 1.5)):
        L.append(tournage((0, 0, z), [(0, 0), (r * .86, 0), (r, h * .3), (r, h * .7), (r * .86, h), (0, h)], "or_", 12))
    # Talon : un pion noir tete en bas
    L.append(tournage((0, 0, -50), [(0, 0), (3.1, 0), (3.3, 1.2), (2.7, 2.2), (2.9, 3.0), (1.6, 4.6), (1.15, 8.2), (2.2, 9.2), (2.2, 10.0), (1.2, 10.8), (0, 11)], "ebene", 14, (0, 0, -1)))
    L.append(net(H.blob((0, 0, -63.0), (2.5, 2.5, 2.5), "ebene", sub=2), 20))
    L.append(tournage((0, 0, -59.0), [(2.0, 0), (2.5, .35), (2.0, .7)], "or_", 14, (0, 0, -1)))
    # Le roi
    z0 = 20
    L.append(tournage((0, 0, z0), [(0, -2.0), (5.2, -2.0), (8.4, -.6), (8.9, 1.2), (8.6, 3.0), (6.9, 4.6), (6.5, 5.4), (7.2, 6.2), (7.0, 7.6), (5.4, 9.2), (4.35, 14), (3.75, 20), (3.65, 25), (4.3, 27.6), (0, 27.8)], "ivoire", 20))
    L.append(tournage((0, 0, z0 + 27.2), [(0, 0), (6.2, 0), (6.9, .8), (6.3, 1.7), (4.6, 2.2), (5.5, 2.9), (5.3, 3.8), (3.9, 4.5), (4.2, 7.0), (6.1, 13.5), (6.6, 14.8), (6.0, 15.8), (3.4, 17.4), (1.8, 18.2), (0, 18.4)], "ivoire", 20))
    for z, r in ((z0 + .8, 9.05), (z0 + 6.6, 7.4), (z0 + 28.0, 7.05), (z0 + 41.8, 6.85)):
        L.append(net(tube([(r * math.cos(a), r * math.sin(a), z) for a in np.linspace(0, TAU, 33)], .42, 6, M["or_"]), 24))
    pr = lambda z: float(np.interp(z, [9.2, 14, 20, 25], [5.4, 4.35, 3.75, 3.65]))
    for i in range(6):                                                           # meurtrieres
        a = (i + .5) * TAU / 6
        d = A3(math.cos(a), math.sin(a), 0)
        Q = [d * (pr(z) - .10) + (0, 0, z0 + z) for z in (10.4, 14, 19, 24.0)]
        L.append(net(tube(Q, [.30, .75, .62, .25], 6, M["soleil_l"]), 24))
        for s in (1, -1):
            t = np.cross((0, 0, 1), d) * s
            L.append(net(tube([q + t * w + d * .12 for q, w in zip(Q, (.35, 1.0, .85, .30))], [.16, .24, .22, .12], 5, M["or_"]), 24))
        Q = [d * r + (0, 0, z0 + 27.2 + z) for r, z in ((4.0, 5.2), (4.75, 8.6), (6.05, 13.2))]
        L.append(net(tube(Q, [.22, .40, .20], 5, M["or_"]), 24))
    for i in range(12):                                                          # fleurons sur le rebord de la couronne
        a = i * TAU / 12
        d = A3(math.cos(a), math.sin(a), 0)
        p = d * 6.2 + (0, 0, z0 + 42.6)
        L.append(net(pointe([p, p + d * .7 + (0, 0, 1.8), p + d * .5 + (0, 0, 3.8 if i % 2 else 2.8)], .62, .05, "or_", 6, 5, None, [.7, 1, .05]), 24))
    # Croix solaire
    c = A3(0, 0, z0 + 53.0)
    L.append(tournage((0, 0, z0 + 45.2), [(0, 0), (2.0, 0), (2.4, 1.0), (1.6, 2.2), (0, 2.4)], "or_", 14))
    for i in range(4):
        a = i * PI / 2
        d = A3(0, math.sin(a), math.cos(a))
        l = 7.0 if i != 2 else 6.2
        L += tranche([c + d * 1.2, c + d * l * .55, c + d * l], [(0, .75), (.6, 1.7), (.86, 3.0), (1, 2.5)], [(0, .75), (.6, 1.7), (.86, 3.0), (1, 2.5)], [(0, 1.25), (.8, 1.0), (1, .5)], [(-1, .25, "or_"), (-.45, 1.0, "or_"), (.45, 1.0, "or_"), (1, .25, None)], 12, angle=20)
        e = A3(0, math.sin(a + PI / 4), math.cos(a + PI / 4))
        L += tranche([c + e * 1.5, c + e * 4.0, c + e * 6.4], [(0, .8), (.4, .8), (1, 0)], [(0, .8), (.4, .8), (1, 0)], [(0, .6), (1, .05)], [(-1, .05, "ivoire"), (0, 1.0, "ivoire"), (1, .05, None)], 7, angle=16)
    for s in (1, -1):
        L += [net(x, 24) for x in cabochon(c + (s * 1.0, 0, 0), 2.0, 2.0, "soleil_v", "or_", (s, 0, 0), 1.0, 14, .5)]
    # Deux glands
    for s, l in ((1, 0), (-1, 5)):
        Q = [(0, s * 7.4, z0 + 1), (0, s * 10.5, z0 - 3.0), (0, s * 11.0, z0 - 12 - l)]
        L += [net(x, 0) for x in corde(Q, .42, "or_", n=16)]
        L += [net(x, 24) for x in gland(Q[-1], 7.0, "ebene_s", "or_", 1.1)]
    return L


# ------------------------------------------------------------------ La tete
def tete_automate(k):
    """Visage de porcelaine brise : la moitie gauche ouverte sur les rouages ; perruque blanche, couronne en tour."""
    e = lambda x, y, z: tuple(E0 + (x, y, z))
    fil = (.300, .165, .040)
    noir = (.030, .024, .034)
    v, T = tete4(k, PORC, dict(menton=(0, -.35, .15), menton2=(-.15, -.2, .15), angle=(-.10, 0, .15), arcade=(0, -.15, .05), racine=(-.05, .05, 0), nez=(0, -.35, -.10), base_nez=(0, -.10, 0), pommette=(.25, -.40, .15), joue=(-.35, .45, 0), bouche=(-.10, 0, .10), levre=(0, -.05, .10), front=(0, -.10, .10)), 13000, 1.03,
                 iris=(.95, .55, .10), sourcil=noir, levres=(.330, .090, .080), fronce=.55, epais=.72, cils=True, brillant=-1, trait_=1.1,
                 marques=[([(.25, -5.75), (1.6, -5.95), (3.0, -5.65), (4.3, -4.75), (4.9, -3.9)], [.16, .30, .20, .10, .01], noir, .96, True), ([(0, -8.9), (0, -10.6)], [.34, .05], noir, .95, False),
                          ([(-3.3, -1.6), (-3.5, -4.0)], [.16, .02], noir, .92, False), ([(-3.3, 2.9), (-3.2, 5.0)], [.02, .16], noir, 0, False),
                          ([(1.35, -1.3), (.2, -2.6), (-.6, -2.3), (-1.8, -4.4), (-3.6, -4.9)], [0.149, 0.123, 0.105, 0.088, 0.018], ORP * 1.05, .95, False), ([(-.6, -2.3), (-1.2, -.6)], [0.088, 0.018], ORP * 1.05, .9, False), ([(1.2, 5.2), (-.6, 5.6), (-1.6, 7.6), (-3.4, 8.0)], [0.140, 0.123, 0.088, 0.018], ORP * 1.05, .95, False), ([(-.6, 5.6), (-1.7, 4.0), (-1.5, 3.2)], [0.088, 0.070, 0.018], ORP * 1.05, .9, False),
                          ([(4.3, -5.4), (3.9, -7.0), (4.6, -8.6), (3.8, -10.4)], [0.149, 0.123, 0.088, 0.018], ORP * 1.05, .95, False), ([(3.9, -7.0), (2.6, -8.3)], [0.088, 0.018], ORP * 1.05, .9, False), ([(-5.8, .4), (-4.9, -3.4), (-3.2, -6.8)], [.03, .045, .01], fil, .5, False)])
    # Le trou : on enleve la porcelaine, on borde la cassure
    import bmesh
    o = T[0]
    b = bmesh.new()
    b.from_mesh(o.data)
    F = list(b.faces)
    C = np.array([f.calc_center_median() for f in F]) - E0
    vire = dans(C[:, (0, 2)], [tuple(q) for q in TROU]) & (C[:, 1] < 1.5)
    bmesh.ops.delete(b, geom=[f for f, q in zip(F, vire) if q], context="FACES")
    b.to_mesh(o.data)
    b.free()
    P = np.array(TROU + TROU[:1])
    Q = np.concatenate([np.linspace(a, c, 7, endpoint=False) for a, c in zip(P[:-2], P[1:-1])])
    Q = Q[(Q[:, 0] < 6.9)]
    R = v.onto(v.D, [e(x, 1.0, z) for x, z in Q], (0, -1, 0), 0.0)               # du dedans vers la face
    T.append(net(tube(R + (0, -.06, 0), .30, 5, M["or_"]), 24))
    T.append(net(tube(R + (.16, .40, 0), .46, 5, M["porc"]), 24))
    # Dedans : coque sombre, rouages, lentille
    D = v.D
    x, y, z = v.X - E0[0], v.Y - E0[1], v.Z - E0[2]
    zone = np.maximum(np.maximum(.3 - x, y - 3.0), np.maximum(z - 9.5, -z - 7))
    T.append(net(v.mesh(smax(smax(D + 1.9, -D - 2.6, .2), B(v, zone), .2).astype(np.float32), M["ebene"], 1200), 0))
    T.append(net(v.mesh(smax(smax(D + 1.55, -D - 1.95, .1), B(v, np.maximum(zone, np.abs(np.hypot(x - 3.2, z - .1) - 3.4) - .28)), .1).astype(np.float32), M["or_"], 900), 24))
    f = unit(A3(.30, -1, .02))
    c = A3(*e(3.30, -6.2, .05))
    T.append(net(tube([c + f * -2.4, c + f * .35], [2.15, 1.9], 14, M["ebene"]), 24))
    ux, wx = unit(np.cross((0, 0, 1), f)), unit(np.cross(f, unit(np.cross((0, 0, 1), f))))
    for h_, R_, r_ in ((.80, 2.02, .34), (.25, 2.28, .22)):                       # monture : deux anneaux, le fond reste ouvert
        T.append(net(tube([c + f * h_ + (ux * math.cos(a) + wx * math.sin(a)) * R_ for a in np.linspace(0, TAU, 25)], r_, 6, M["or_"]), 24))
    T += cabochon(c + f * .85, 1.75, 1.75, "lueur", None, f, .65, 18) + cabochon(c + f * 1.44, .58, .58, "ebene", None, f, .30, 12) + cabochon(c + f * 1.72 + (-.28, 0, .30), .20, .20, "eclat", None, f, .08, 8)
    u_ = unit(np.cross((0, 0, 1), f))
    w_ = np.cross(f, u_)
    T.append(net(tube([c + f * 1.32 + (u_ * math.cos(a) + w_ * math.sin(a)) * .98 for a in np.linspace(0, TAU, 21)], .11, 5, M["ebene"]), 24))
    for i in range(6):                                                           # lames du diaphragme
        a = i * TAU / 6
        T.append(net(tube([c + f * 1.30 + (u_ * math.cos(a) + w_ * math.sin(a)) * .98, c + f * 1.08 + (u_ * math.cos(a + .55) + w_ * math.sin(a + .55)) * 1.42], [.09, .07], 4, M["ebene"]), 24))
    for (px, py, pz), n, r, d, ep in (((3.0, -6.8, 5.2), (.25, -1, .30), 1.9, 9, .24), ((5.3, -5.0, 3.8), (.55, -1, .20), 1.7, 8, .24), ((5.0, -5.6, -2.9), (.50, -1, -.10), 1.55, 8, .24), ((3.5, -7.0, -3.9), (.30, -1, -.2), 1.0, 6, .22), ((6.6, -3.0, .6), (1, -.75, 0), 1.7, 9, .22), ((4.6, -5.6, 6.8), (.45, -1, .4), 1.2, 7, .22)):
        T += roue(e(px, py, pz), n, r, d, ep, "or_" if r > 1.3 else "cuivre", tour=px)
    for A_, B2 in (((2.0, -7.0, 2.6), (2.4, -7.4, 7.2)), ((6.4, -3.6, -1.6), (4.6, -5.4, -5.0)), ((1.9, -7.2, -1.6), (3.0, -6.8, -4.6))):
        T.append(net(tube([e(*A_), e(*B2)], .22, 6, M["cuivre"]), 24))
    # Perruque : lisse, deux rouleaux sur l'oreille, catogan noue de noir
    T.append(tailler(crane_cheveux(v, IVOIRE * 1.02, 8.6, 3.0, -7.6, 1.0, 0, 4.0, gonfle=.9), 2.6, .7))
    for s in (1, -1):
        for i, (yy, zz, r_) in enumerate(((1.4, 1.6, 1.9), (2.0, -2.0, 1.75), (2.4, -5.3, 1.55))):
            t = np.linspace(0, 1, 15)
            P = np.stack([s * (6.6 + 3.6 * t), yy + 0 * t, zz + 0 * t], 1)
            T.append(net(tube([e(s * 6.6, yy, zz), e(s * 7.2, yy, zz), e(s * 9.7, yy, zz), e(s * 10.2, yy, zz)], [r_ * .8, r_, r_, r_ * .80], 12, M["perruque"]), 26))
            a = np.linspace(0, TAU * 1.6, 26)
            T.append(net(tube([e(s * 10.25, yy + math.cos(q) * r_ * .78 * (1 - q / 11), zz + math.sin(q) * r_ * .78 * (1 - q / 11)) for q in a], .20, 4, M["fil_p"]), 0))
    n0 = A3(*e(0, 11.0, -4.0))
    r = np.random.default_rng(4)
    H_ = []
    for i in range(9):
        a = i / 9 * TAU
        H_.append(meche4([n0 + (math.cos(a) * 1.2, -1.5 + math.sin(a) * .7, 1.2), n0 + (math.cos(a) * 1.9, 1.4 + math.sin(a), -2.5), n0 + (math.cos(a) * 2.3, 2.2 + math.sin(a), -10), n0 + (math.cos(a) * .9, 2.4, -19 - 2 * math.sin(i * 2))], 1.7, IVOIRE * r.uniform(.8, 1.05), IVOIRE * .7, 10, (.6, 1, 1.05, .8, .05), axe=(0, 4, 160)))
    T.append(net(tube([n0 + (0, -.6, .6), n0 + (0, .8, -1.0), n0 + (0, 1.5, -2.8)], [2.0, 2.2, 1.9], 10, M["ebene_s"]), 26))
    for s in (1, -1):
        T.append(ruban([n0 + (0, .9, -.6), n0 + (s * 3.4, 1.6, .9), n0 + (s * 6.4, 1.6, -.8), n0 + (s * 3.6, 2.0, -2.0), n0 + (0, 1.2, -1.0)], 1.4, "ebene_s", None, (0, 1, 0), "head", 0, .3, .3, 20, [.45, .9, 1.1, .95, .45]))
    # Couronne en tour : ivoire a droite, ebene a gauche
    c = A3(*e(0, 1.6, 0))
    ax = unit(A3(0, .10, 1))
    f_ = unit(A3(0, -1, 0) - ax * (A3(0, -1, 0) @ ax))
    g_ = np.cross(ax, f_)
    pro = lambda w: np.interp(w, [0, .10, .16, .24, .62, .78, .86, 1.0], [10.3, 10.5, 9.7, 9.2, 8.7, 10.4, 11.6, 12.0])
    for a0, mat in ((PI, "ivoire"), (0, "ebene")):
        def mur(u, w, a0=a0):
            a = a0 + PI * u
            w = 1 - w
            rr = pro(w)
            P = c + ax * (6.2 + 14.0 * w - 1.3 * np.cos(a) * (1 - w))[..., None] + (f_ * np.cos(a)[..., None] * 1.05 + g_ * np.sin(a)[..., None] * .94) * rr[..., None]
            return P[..., 0], P[..., 1], P[..., 2]
        T.append(_coque(grille(mur, 23, 29), mat, None, tuple(c + ax * 12), .75, .4, .1, .1, -.4, 26, 18, False, (0, 0, 0, 0), True, angle=26))
    for w, r_ in ((.05, .55), (.20, .34), (.80, .42), (.99, .34)):
        rr = float(pro(w)) + .35
        T.append(net(tube([c + ax * (6.2 + 14.0 * w - 1.3 * math.cos(a) * (1 - w)) + (f_ * math.cos(a) * 1.05 + g_ * math.sin(a) * .94) * rr for a in np.linspace(0, TAU, 45)], r_, 6, M["or_"]), 26))
    T += creneaux(c + ax * 20.0, ax, 11.4, 8, 4.6, 1.3, [("ebene", "or_")] * 0 + [("ivoire", "or_") if math.sin((i + .5) * TAU / 8) < 0 else ("ebene", "or_") for i in range(8)], .60, 0, .3)
    for i in range(6):                                                           # pierres de taille : joints graves en or, meurtrieres
        a = (i + .5) * TAU / 6
        d = f_ * math.cos(a) * 1.05 + g_ * math.sin(a) * .94
        q0, q1 = c + ax * 10.2 + d * 9.35, c + ax * 14.4 + d * 9.0
        T.append(net(tube([q0, (q0 + q1) / 2 + d * .1, q1], [.18, .62, .18], 6, M["lueur" if i in (0, 5, 1, 4) else "or_"]), 24))
    T.append(net(tube([c + ax * 15.0, c + ax * 16.6], [8.4, 8.4], 20, M["ebene_s"]), 24))
    q = c + ax * 7.2 + f_ * 11.0
    T += [net(x, 24) for x in cabochon(q, 1.6, 1.9, "lueur", "or_", tuple(f_), .9, 14, .6)]
    T = [q if "skin" in q.data.color_attributes else tag(q, "head") for q in T] + [tag(q, "hair") for q in H_]
    log("tete")
    return v, T


# ------------------------------------------------------------------ Le personnage
def MATIERES():
    S_ = lambda c, **kw: (c, dict(soie=1, **kw))
    lisse = dict(rough=.26, edge=1.0, scale=.05, ao=6, bump=.03, cavity=.75)
    return dict(ivoire=(tuple(IVOIRE), dict(lisse, lo=.74, hi=1.22)), ebene=(tuple(EBENE), dict(lisse, metal=.15, rough=.20, edge=2.2, lo=.55, hi=2.2)), porc=(tuple(A3(*PORC)), dict(lisse, lo=.8, hi=1.15)), perruque=S_(tuple(IVOIRE * 1.02), lo=.70, hi=1.22), fil_p=S_((.300, .255, .200)),
                drap=S_((.600, .550, .465), lo=.68, hi=1.24), ebene_s=S_((.040, .038, .056)), cape_d=S_((.036, .034, .050)), doubl=S_((.150, .082, .030)), or_=(tuple(ORP), dict(rough=.28, metal=1.0, edge=1.8, scale=.05, ao=5, bump=.05, cavity=.9)), cuivre=((.330, .130, .060), dict(rough=.32, metal=1.0, edge=1.8, scale=.05, ao=5, bump=.05, cavity=.9)),
                acier_m=((.120, .118, .135), dict(rough=.32, metal=.9, edge=2.0, scale=.05, ao=5, bump=.05, cavity=.9)), lueur=((1.0, .66, .20), dict(glow=1)), eclat=((1.0, 1.0, 1.0), dict(glow=1)))


def champion16():
    reset()
    rig("Manny")
    mats3(**MATIERES())
    AT.MOTIFS["damier"] = damier()
    brode("cape_d", "damier", 21.0, tuple(IVOIRE * .98), None, .0, 1.0)
    brode("ebene_s", "ecailles", 5.0, (.085, .080, .105), None, .0, .55)
    M["or_"].diffuse_color, M["cuivre"].diffuse_color, M["acier_m"].diffuse_color = (.62, .42, .14, 1), (.45, .22, .12, 1), (.25, .25, .28, 1)
    bd.PLANS.clear()
    bd.PLANS.update(drap=6.0, ebene_s=5.0, doubl=6.0)
    o = []
    k = Chair(o, "homme", {"chest": .92, "clav": .96, "spine": .89, "upper": .92, "fore": .93, "mi": .94, "thigh": .93, "shin": .96})
    v, T = tete_automate(k)
    tv, D = k.vt, k.T
    r = np.random.default_rng(2)
    # Pourpoint blanc
    corsage(k, D, lambda a: 149.5 - 2.0 * np.exp(-(a / .5) ** 2), lambda a: 99.5 + 0 * a, "drap", "or_", .9, .9, .9, .3, (.5, .32), .8, lisse=1.3)
    # Brandebourgs : cordons d'or, boucles en trefle, boutons
    for i, z in enumerate(np.linspace(144.0, 104.5, 8)):
        w = float(np.interp(z, [104, 118, 132, 144], [7.0, 8.4, 11.0, 9.4]))
        t = "chest" if z > 122 else "belly"
        for s in (1, -1):
            for dz in (.75, -.75):
                P = [(s * .9, 0, z + dz * .5), (s * w * .5, 0, z + dz + .8), (s * w, 0, z + dz * .8 + 1.6)]
                Q = tv.onto(D, spline(np.array(P, float), 14), (0, -1, 0), 2.45)
                o.append(tag(net(tube(Q, .36, 5, M["or_"]), 30), t))
            c = np.array((s * w, 0, z + 1.6))
            for a in (0, 2.1, -2.1):
                b = c + (s * math.cos(a) * 1.25, 0, math.sin(a) * 1.25)
                Q = tv.onto(D, [tuple(b + (math.cos(q) * .85, 0, math.sin(q) * .85)) for q in np.linspace(0, TAU, 11)], (0, -1, 0), 2.45)
                o.append(tag(net(tube(Q, .30, 5, M["or_"]), 30), t))
        p = tv.onto(D, [(0, 0, z)], (0, -1, 0), 3.0)[0]
        o.append(tag(net(H.blob(tuple(p), (1.15, .85, 1.15), "or_", sub=2), 22), t))
    # Basques en cases d'echiquier, plus longues derriere
    for rg, (z0, l, off) in enumerate(((100.5, 24, 0), (100.0, 13, 2.3))):
        nb = 9
        for i in range(nb):
            a0 = TAU * (i + .5 * rg + .5) / nb
            L_ = l * (1.0 + .75 * (.5 - .5 * math.cos(a0)) ** 1.5) * (1 if rg else 1.0)
            f = lambda u, w, a0=a0, L_=L_: (np.sin(a0 + (u - .5) * .78) * (15.6 + off + 7.5 * w * L_ / 24), -1.4 - np.cos(a0 + (u - .5) * .78) * (15.6 + off + 7.5 * w * L_ / 24) * .82, z0 - L_ * w - 2.2 * (1 - np.abs(u * 2 - 1)) * w)
            o.append(pan(f, "drap" if (i + rg) % 2 else "ebene_s", "or_", 12, 11, .5, .7, (0, 0, 90), "skirt", .4, (0, 1, 1, 1), "doubl", None, 8, 9))
    obi(k, 101.5, 3.8, "ebene_s", "or_", 4.4, .8, plis=0)
    p = tv.onto(D, [(0, 0, 101.5)], (0, -1, 0), 6.4)[0]
    o += [tag(net(x, 24), "pelvis") for x in cabochon(p, 3.0, 2.6, "lueur", "or_", (0, -1, .05), 1.0, 18, .8)]
    for i in range(8):                                                           # soleil de Hautegarde
        a = i * TAU / 8
        d = A3(math.cos(a), 0, math.sin(a))
        o.append(tag(net(pointe([p + d * 3.0, p + d * 4.0 + (0, -.3, 0), p + d * (5.6 if i % 2 else 4.9)], .75, .05, "or_", 5, 5, None, [1, .8, .05]), 22), "pelvis"))
    # Col : cravate empesee, grand col en deux moities
    for i, (z, r_) in enumerate(((151.5, 8.4), (154.0, 7.9))):
        o.append(tag(col_montant(z, z + 3.6, r_ + .5, r_, "perruque", None, 1.0, 0, ep=.7), "neck"))
    for s, m0, m1 in ((-1, "ivoire_s", "ebene_s"), (1, "ebene_s", "drap")):
        m0 = "drap" if m0 == "ivoire_s" else m0

        def col(u, w, s=s):
            a = .62 + (PI - .62) * u
            w = 1 - w
            R = 11.6 + 8.5 * w ** 1.2 * (.55 + .45 * np.sin(a / 2))
            return s * np.sin(a) * R, 2.0 - np.cos(a) * R * .95 + 2.5 * w, 147.5 + 3.0 * np.sin(a * .5) + w * (9.0 + 9.5 * np.sin(np.clip(a, 0, PI) * .5) ** 2.0)
        G = grille(col, 12, 26)
        o.append(tag(coque(G if s > 0 else G[:, ::-1], m0, "or_", (0, 2, 140), .55, .8, .2, .14, 0, 22, 9, False, (1, 0, 1, 0), True, doublure=m1, angle=28), "chest"))
    # Cravate de dentelle : trois etages en eventail, epingle en pion
    for i, (z0, l, w0, w1, y0) in enumerate(((151.0, 13.0, 1.8, 5.4, -13.6), (152.0, 9.4, 1.9, 4.8, -14.4), (153.0, 6.0, 2.0, 4.0, -15.0))):
        def etage(u, w, z0=z0, l=l, w0=w0, w1=w1, y0=y0, i=i):
            e_ = (u - .5) * 2
            R = w0 + (w1 - w0) * w ** .8
            return e_ * R, y0 - 2.2 * np.sin(w * PI * .55) + 1.9 * np.abs(e_) ** 1.6 - .55 * w * np.cos(u * TAU * 3.5 + i), z0 - l * w * (1 - .16 * np.abs(e_) ** 1.5) - .5 * w * np.cos(u * TAU * 3.5 + i)
        o.append(tag(_coque(grille(etage, 13, 27), "perruque", None, (0, 0, 140), .38, .4, .1, .1, 0, 22, 9, False, (0, 0, 0, 0), True, angle=30), "chest"))
    o += [tag(net(x, 24), "chest") for x in cabochon((0, -16.2, 151.6), 1.7, 2.0, "lueur", "or_", (0, -1, .15), .9, 14, .6)]
    # Grande cape en damier
    o.append(cape3("cape_d", "or_", 150.0, 9, 23.0, 49, 16.5, 47, 4.5, 3.6, 5, lambda u: 5.0 * np.abs(np.sin(u * PI * 4)) - 2, "doubl", bord=1.9, fil=(.9, .4), enrobe=9.5))
    for s in (1, -1):
        c = A3(s * 13.2, -9.8, 145.2)
        o += [tag(net(x, 24), "chest") for x in cabochon(c, 2.4, 2.4, "lueur" if s > 0 else "ebene", "or_", (s * .35, -1, .35), 1.0, 14, .8)]
    for z_, y_ in ((8.0, -3.4), (12.0, -3.8)):
        for x in corde([(-12.4, -11.0, 144.4), (-5, -15.6, 145.0 - z_), (5, -15.6, 145.0 - z_), (12.4, -11.0, 144.4)], .42, "or_", n=26):
            o.append(tag(x, "chest"))
    # Epaule gauche : une tour d'ebene ; epaule droite : epaulette d'or a franges
    ax = unit(A3(.62, -.05, .78))
    c = k.a + ax * 5.6 + (1.0, 0, -1.0)
    k.membre(tournage(c, [(9.6, -5.5), (10.2, -4.6), (9.2, -3.2), (8.4, 0), (8.8, 3.0), (10.4, 5.2), (10.8, 6.0), (10.6, 6.8), (8.4, 6.8), (8.0, 4.6), (0, 4.4)], "ebene", 24, tuple(ax)), "pad_l", "l")
    for z, rr in ((-4.7, 10.3), (5.6, 10.8), (-2.6, 9.1)):
        f_ = unit(np.cross((0, 1, 0), ax))
        g_ = np.cross(ax, f_)
        k.membre(net(tube([c + ax * z + (f_ * math.cos(a) + g_ * math.sin(a)) * rr for a in np.linspace(0, TAU, 37)], .42, 6, M["or_"]), 26), "pad_l", "l")
    for q in creneaux(c + ax * 6.6, ax, 10.0, 7, 3.8, 1.3, [("ebene", "or_"), ("ivoire", "or_")][:1], .58, .2, 0):
        k.membre(q, "pad_l", "l")
    for x in cabochon(tuple(c + ax * 4.6), 5.0, 5.0, "lueur", "or_", tuple(ax), 1.6, 18, .9):
        k.membre(net(x, 24), "pad_l", "l")
    ax = unit(A3(.42, 0, .90))
    c = k.a + ax * 6.4
    k.membre(tournage(c, [(0, 1.7), (4.4, 1.5), (7.4, .5), (8.0, -.4), (7.6, -1.2), (0, -1.2)], "or_", 22, tuple(ax)), "pad_r", "r")
    f_ = unit(np.cross((0, 1, 0), ax))
    g_ = np.cross(ax, f_)
    for i in range(20):
        a = i * TAU / 20
        d = f_ * math.cos(a) + g_ * math.sin(a)
        if d[0] < -.55:
            continue
        p = c + d * 7.6 - ax * .8
        k.membre(net(tube([p, p + d * 1.4 + (0, 0, -1.8), p + d * 1.7 + (0, 0, -5.4 - .8 * math.sin(i * 2.2))], [.55, .72, .42], 6, M["or_"]), 26), "pad_r", "r")
    # Manche droite : ivoire, creves noires, gant noir a crispin
    k.membre(fourreau(k.b, k.a, (-.02, 1.10), ([-.02, .18, .50, .80, .98, 1.10], [5.2, 6.0, 6.9, 6.9, 5.6, 2.0]), "drap", None, 6, .6, 28, 44, fronce=((.06, .10, 40, .7),), dos=True, seed=5, nv=20), "auto", "r")
    k.membre(fourreau(k.c, k.b, (.26, 1.10), ([.26, .55, .85, 1.0, 1.10], [4.6, 5.2, 6.0, 5.9, 5.2]), "drap", None, 4, .4, 18, 36, fronce=((.92, .10, 40, .6),), seed=8, nv=14), "auto", "r")
    k.membre(fourreau(k.c, k.b, (.02, .44), ([.02, .10, .28, .44], [3.9, 4.6, 6.2, 7.6]), "ebene_s", "or_", 0, 0, 14, 40, .6, .7, (0, 1), dos=True, nv=9), "lowerarm_l", "r")
    q = k.peau(MAIN, lambda p: p[:, 0] < 0, "ebene_s", nom="gant")
    setV(q, getV(q) + getN(q) * .16)
    apply_mod(q, "DECIMATE", ratio=.42)
    o.append(tag(net(q, 26), "hand_r"))
    # Bras gauche : manche coupee au coude, dessous la mecanique
    k.membre(fourreau(k.b, k.a, (.20, 1.10), ([.20, .36, .55, .80, .98, 1.10], [6.8, 7.0, 7.1, 6.9, 5.6, 2.0]), "ebene_s", None, 6, .6, 26, 44, fronce=((.30, .10, 40, .7),), dos=True, seed=6, nv=18), "auto", "l")
    k.membre(fourreau(k.b, k.a, (.13, .28), ([.13, .20, .28], [7.0, 7.7, 7.4]), "drap", "or_", 0, 0, 7, 36, .6, .6, (1, 1), dos=True, nv=5), "upperarm_l", "l")
    d_, f_, l_ = repere(k.c, k.b)
    k.membre(net(tube([k.c + d_ * 1.0, k.c + d_ * 8, k.b - d_ * 3, k.b + unit(k.a - k.b) * 5], [1.7, 1.9, 2.2, 2.6], 10, M["acier_m"]), 24), "auto", "l")
    for a in (0, TAU / 3, 2 * TAU / 3):                                          # trois verins
        e_ = f_ * math.cos(a + .5) + l_ * math.sin(a + .5)
        A_, B_ = k.c + d_ * 2.4 + e_ * 2.9, k.b - d_ * 2.4 + e_ * 4.2
        k.membre(net(tube([A_, A_ + (B_ - A_) * .5], [.62, .62], 8, M["acier_m"]), 24), "lowerarm_l", "l")
        k.membre(net(tube([A_ + (B_ - A_) * .42, A_ + (B_ - A_) * .46, B_], [1.0, 1.25, 1.25], 8, M["or_"]), 24), "lowerarm_l", "l")
    for t_, rr, w in ((.06, 3.9, 1.3), (.44, 4.2, 1.0), (.90, 5.4, 1.5)):
        c = k.c + (k.b - k.c) * t_
        k.membre(tournage(c, [(rr * .72, -w), (rr, -w * .8), (rr * 1.05, 0), (rr, w * .8), (rr * .72, w)], "or_" if t_ != .44 else "ebene", 18, tuple(d_)), "lowerarm_l", "l")
    n_ = unit(l_ + f_ * .3)
    s_ = 1 if n_[0] > 0 else -1
    for q in roue(k.b + n_ * s_ * 4.8, n_ * s_, 4.4, 14, .55, "or_") + roue(k.b - d_ * 6.6 + n_ * s_ * 4.6, n_ * s_, 2.8, 10, .45, "cuivre", tour=.2) + roue(k.c + d_ * 8.5 + n_ * s_ * 3.9, n_ * s_, 2.0, 8, .4, "or_", tour=.4):
        k.membre(q, "lowerarm_l", "l")
    for x in cabochon(tuple(k.b + n_ * s_ * 5.4), 1.5, 1.5, "lueur", "or_", tuple(n_ * s_), .7, 12, .5):
        k.membre(net(x, 24), "lowerarm_l", "l")
    # Main mecanique : gant d'acier sombre, phalanges d'or, rotules
    q = k.peau(MAIN, lambda p: p[:, 0] > 0, "acier_m", nom="main_m")
    setV(q, getV(q) - getN(q) * .10)
    apply_mod(q, "DECIMATE", ratio=.36)
    o.append(tag(net(q, 22), "hand_l"))
    N_ = getN(q)
    for doigt in ("thumb", "index", "middle", "ring", "pinky"):
        try:
            J_ = [np.asarray(anatomie.j("%s_0%d" % (doigt, i), 1), float) for i in (1, 2, 3)]
        except Exception:
            continue
        J_.append(J_[2] + (J_[2] - J_[1]) * .85)
        rr = {"thumb": 1.15, "pinky": .82}.get(doigt, .95)
        for i in range(3):
            a, b = J_[i], J_[i + 1]
            d = unit(b - a)
            L_ = float(np.linalg.norm(b - a))
            o.append(tag(net(tube([a + d * L_ * .22, a + d * L_ * .32, b - d * L_ * .30, b - d * L_ * .18], [rr * .9, rr * (1.10 - .06 * i), rr * (1.05 - .08 * i), rr * .80], 8, M["or_"]), 24), "hand_l"))
            o.append(tag(net(H.blob(tuple(a), (rr * .98,) * 3, "ebene", sub=2), 22), "hand_l"))
    # Jambes : ebene a gauche, ivoire a droite ; bottes de l'autre couleur
    for cote, m0, m1 in (("l", "ebene_s", "ivoire"), ("r", "drap", "ebene")):
        k.membre(fourreau(k.g + (0, 0, -4), k.h + (.4, 0, 0), (0, 1), ([0, .08, .22, .50, .80, 1], [6.1, 6.9, 7.9, 8.8, 9.2, 9.0]), m0, None, 6, .6, 26, 50, fronce=((.10, .09, 60, .6),), seed=3, nv=22), "auto", cote)
    F = chausse(k, "ebene_s", "sombre", 45, 2.0, 1.04)
    jambiere(k, F, "ebene", "or_", 9.5, 44.5, 1.7, 1.0, .7, 6.2)
    for z in (13.5, 38.0):
        sangles_nettes(k, F, (z,), "ebene_s", "or_", .9)
    # A la ceinture : pendule d'echecs a deux cadrans, pions captures
    c, n = A3(21.6, -10.2, 88.0), unit(A3(.80, -.60, 0))
    t = unit(np.cross((0, 0, 1), n))
    o.append(tag(poutre([c - n * 2.0, c + n * 2.0], [6.2], [3.7], "ebene", (0, 0, 1), 7, 20, 3, 26), "pelvis"))
    for s in (1, -1):
        p = c + t * s * 2.9 + n * 2.1
        o += [tag(net(x, 24), "pelvis") for x in cabochon(tuple(p), 2.2, 2.2, "ivoire", "or_", tuple(n), .35, 18, .5)]
        a = .7 * s
        o.append(tag(net(tube([p + n * .45, p + n * .45 + (t * math.sin(a) + A3(0, 0, 1) * math.cos(a)) * 1.6], .20, 4, M["ebene"]), 0), "pelvis"))
        o.append(tag(net(tube([c + t * s * 2.9 + (0, 0, 3.6), c + t * s * 2.9 + (0, 0, 5.2 + .5 * s)], [.8, .9], 8, M["or_"]), 24), "pelvis"))
    for x in corde([c + (0, 0, 3.6), c + (-1.6, .8, 8.0), c + (-4.6, 3.2, 12.8)], .40, "or_", n=14):
        o.append(tag(x, "pelvis"))
    for i, (x, y, z, m_) in enumerate(((-17.0, -13.6, 86.0, "ivoire"), (-21.0, -9.2, 83.0, "ebene"), (-23.2, -3.6, 87.0, "ivoire"))):
        o.append(tag(tournage((x, y, z), [(0, 0), (2.5, 0), (2.7, 1.0), (2.1, 1.9), (2.2, 2.6), (1.2, 4.0), (.95, 6.4), (1.8, 7.2), (1.7, 7.9), (.9, 8.5), (0, 8.6)], m_, 14, (0, 0, 1)), "pelvis"))
        o.append(tag(net(H.blob((x, y, z + 9.6), (1.9, 1.9, 1.9), m_, sub=2), 20), "pelvis"))
        for q in corde([(x, y, z + 11.2), (x * .97, y * .97, z + 13.5), (x * .82, y * .82, 101.5)], .30, "or_", n=12):
            o.append(tag(q, "pelvis"))
    o += [to_hand(q, -1) for q in sceptre()]
    log("corps")
    return o, T


def voir_arme(f, nom, vues=None):
    """L'arme seule, couleurs a plat."""
    reset()
    armes.tissus()
    mats3(**MATIERES())
    M["or_"].diffuse_color = (.62, .42, .14, 1)
    L = f()
    P = np.concatenate([getV(q) for q in L])
    lo, hi = P.min(0), P.max(0)
    log("arme", nom, "triangles", sum(len(q.data.loops) - 2 * len(q.data.polygons) for q in L), "de", lo.round(), "a", hi.round())
    c, h = tuple((lo + hi) / 2), max(hi[2] - lo[2], (hi[1] - lo[1]) * 1.6)
    croquis("A" + str(nom), vues or [("a", 0, 0, h * 2.75, (420, 1000), c), ("b", -55, 12, h * 2.75, (420, 1000), c), ("c", -15, 6, h * 1.25, (420, 1000), (0, 0, 50))])


if __name__ == "__main__":
    if sys.argv[-1].startswith("arme"):
        voir_arme(sceptre, 16)
        log("FINI")
    else:
        principal(globals())
