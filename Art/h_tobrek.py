"""Tobrek, le Ferrailleur : blaireau de la cite de Kesh-Morrin, sa chaudiere et sa cle a molette (voir CHAMPIONS.md, numero 8).

Lancer : pool.ps1 -Max 2 'h_tobrek:croquis8' | 'h_tobrek:champion8' | 'h_tobrek:arme8'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from heros4 import *
from h_odile import voir_arme
from h_nerys import barre, cadre_, couronne, disque, tourne

brancher(sys.modules[__name__])

LUEUR = (.022, 1.0, .235)
VERDI = (.075, .330, .240)
NOIR, GRIS, CENDRE, BLANC = A3(.034, .031, .036), A3(.150, .138, .135), A3(.330, .310, .295), A3(.800, .755, .680)


# ------------------------------------------------------------------ Outils
def patine(nom, force=.85, seuil=(.46, .74), ech=.16):
    """Vert-de-gris dans les creux et par plaques."""
    p = PASS[M[nom].name]
    k = object.__new__(Nodes)
    k.m, k.t = M[nom], p["tree"]
    a = k.n("AmbientOcclusion", samples=12)
    a.inputs["Distance"].default_value = 5
    c = k.math("SUBTRACT", 1.0, a.outputs["AO"])
    f = k.ramp(k.math("ADD", k.math("MULTIPLY", c, .75), k.math("MULTIPLY", k.noise(ech, 5), .80)), *seuil)
    p["C"] = k.mix(k.math("MULTIPLY", f, force), p["C"], VERDI)


def polyg(v, pts):
    """Distance signee a un polygone du plan (y, z), sur la grille de v."""
    y, z = np.broadcast_arrays(v.Y, v.Z)
    y, z = y[0], z[0]
    P = np.asarray(pts, float)
    d, ins = np.full(y.shape, 1e9), np.zeros(y.shape, bool)
    for a, b in zip(P, np.roll(P, -1, 0)):
        e = b - a
        t = np.clip(((y - a[0]) * e[0] + (z - a[1]) * e[1]) / (e @ e + 1e-9), 0, 1)
        d = np.minimum(d, (y - a[0] - e[0] * t) ** 2 + (z - a[1] - e[1] * t) ** 2)
        c = (a[1] > z) != (b[1] > z)
        with np.errstate(divide="ignore", invalid="ignore"):
            ins ^= c & (y < (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1] + 1e-12) + a[0])
    return (np.sqrt(d) * np.where(ins, -1, 1))[None]


def rond_(c, r, n=24, tour=0.0):
    a = np.linspace(0, TAU, n, endpoint=False) + tour
    return [(c[0] + math.cos(q) * r, c[1] + math.sin(q) * r) for q in a]


def forgee(pts, h, mats, trous=(), faces=5200, retrait=2.4, pente=.95, pas=.42):
    """Piece forgee decoupee : tranche biseautee, panneau rapporte en cuivre, filet de lumiere entre les deux."""
    P = np.asarray(pts, float)
    v = Vol((-h - 2.5, P[:, 0].min() - 2, P[:, 1].min() - 2), (h + 2.5, P[:, 0].max() + 2, P[:, 1].max() + 2), pas)
    d = polyg(v, P)
    for t in trous:
        d = np.maximum(d, -polyg(v, t))
    x = np.abs(v.X)
    q = np.maximum(-d, 0)
    full = lambda D: np.broadcast_to(D, v.n).astype(np.float32).copy()
    L = [net(v.mesh(full(np.maximum(d, x - h * .35 - np.minimum(h * .65, q * pente))), M[mats[0]], faces), 26)]
    if mats[1]:
        L.append(net(v.mesh(full(np.maximum(d + retrait, x - h - .55 + .25 * np.clip(d + retrait + .6, 0, 1))), M[mats[1]], int(faces * .55)), 26))
    if mats[2]:
        L.append(net(v.mesh(full(np.maximum(np.abs(d + retrait - .42) - .30, x - h - .30)), M[mats[2]], int(faces * .5)), 0))
    return L


def tour_(prof, c, axe, mat, seg=20, angle=20, haut=(0, 1, .2)):
    """Piece tournee posee en c, son axe dans la direction axe."""
    return tourne([net(lathe(prof, seg, M[mat], "tour"), angle)], c, cadre_(axe, haut))[0]


# ------------------------------------------------------------------ L'arme
def cle():
    """Cle a molette de chantier naval : machoire fixe, machoire mobile, molette et niveau qui luisent."""
    from armes import acier_, bagues, braise_, matieres, poignee, tranche
    matieres()
    braise_("vert_a", LUEUR)
    acier_("fer_a", (.205, .215, .245), rough=.34)
    acier_("noir_a", (.050, .050, .060), rough=.42)
    acier_("cuivre_b", (.520, .185, .070), rough=.30)
    mk("cuir_c", (.110, .046, .022), .55, 0.0, lo=.6, hi=1.8, edge=1.6, scale=.08, ao=4, bump=.08, cavity=.9, genre=None)
    L = []
    # Machoire fixe et tete
    fixe = [(-3.6, 47), (-8.5, 56), (-14.5, 64), (-18.0, 76), (-17.4, 89), (-13.0, 100), (-6.4, 107), (-5.4, 101), (-6.6, 97), (-5.4, 93), (-6.6, 89), (-5.4, 85), (-5.4, 78.5), (12.6, 78.5), (12.6, 73.5), (3.0, 73.5), (3.0, 63.5), (12.6, 63.5), (11.0, 57), (6.0, 52), (3.6, 47)]
    L += forgee(fixe, 4.3, ("fer_a", "cuivre_b", "vert_a"), faces=4300, retrait=2.6)
    mobile = [(2.6, 80), (3.2, 85), (4.4, 89), (3.2, 93), (4.4, 97), (3.4, 101.5), (5.2, 104), (10.6, 99), (15.4, 91), (17.4, 81), (16.6, 72), (14.2, 66), (13.4, 71), (13.4, 80)]
    L += forgee(mobile, 3.6, ("fer_a", "noir_a", None), faces=2300, retrait=1.9)
    # La molette dans sa fenetre
    L.append(tour_([(.02, -4.9), (2.0, -4.9)] + [(r, z) for i in range(7) for r, z in ((3.7, -4.4 + i * 1.30), (3.7, -3.95 + i * 1.30), (2.9, -3.7 + i * 1.30), (2.9, -3.35 + i * 1.30))] + [(2.0, 4.9), (.02, 4.9)], (0, 7.8, 68.5), (0, 1, 0), "cuivre_b", 16, 14))
    L.append(net(tube([(0, 3.0, 68.5), (0, 12.8, 68.5)], [3.12, 3.12], 12, M["vert_a"]), 0))
    for s in (1, -1):                                                             # rivets, boulon d'axe
        for y, z in ((-14.6, 84), (-13.4, 73), (-9.6, 63), (-10.2, 95.5)):
            L.append(net(H.blob((s * 4.7, y, z), (.8, 1.15, 1.15), "cuivre_b", sub=2), 20))
        L.append(tour_([(.02, 1.6), (2.2, 1.6), (2.9, .9), (2.9, -.6), (3.6, -.7), (3.6, -1.2)], (s * 5.2, -3.4, 66), (s, 0, 0), "fer_a", 6, 14))
        L.append(tour_([(.02, .6), (1.0, .5), (1.2, 0)], (s * 6.6, -3.4, 66), (s, 0, 0), "vert_a", 10, 0))
    # Manche : poutrelle evidee
    co = [(-1, .25, "tranchant"), (-.80, 1.0, "fer_a"), (-.46, 1.0, "cuivre_b"), (-.34, .45, "vert_a"), (.34, .45, "cuivre_b"), (.46, 1.0, "fer_a"), (.80, 1.0, "tranchant"), (1, .25, None)]
    L += tranche([(0, 0, 17), (0, 0, 52)], [(0, 2.9), (.5, 3.2), (1, 4.3)], [(0, 2.9), (.5, 3.2), (1, 4.3)], [(0, 2.4), (1, 3.2)], co, 14, angle=16)
    L += tranche([(0, 0, -39), (0, 0, -16)], [(0, 3.5), (1, 2.8)], [(0, 3.5), (1, 2.8)], [(0, 2.7), (1, 2.3)], co, 9, angle=16)
    for z in (24, 31.5, 39, 46):                                                  # traverses
        L.append(poutre([(0, 0, z - .8), (0, 0, z + .8)], [3.3 + (z - 24) * .035], [2.75 + (z - 24) * .02], "fer_a", (0, 1, 0), 4, 8, 2, 20))
    L.append(net(tube([(0, 0, -17), (0, 0, 18)], [2.0, 2.0], 10, M["noir_a"]), 24))
    poignee(L, -14, 15.5, 2.35, "cuir_c", "cuivre_b", 1.5, .55)
    bagues(L, [(-15.6, 1.4, 3.5), (17.2, 1.5, 3.6), (51.0, 2.0, 5.0), (-38.0, 1.6, 4.2)], "cuivre_b")
    # Talon : oeil a douze pans
    L += forgee(rond_((0, -50), 11.0, 12, PI / 12), 3.4, ("fer_a", "cuivre_b", None), [rond_((0, -50), 5.2, 6)], 2300, 1.7)
    L.append(net(tube([(0, math.cos(a) * 6.0, -50 + math.sin(a) * 6.0) for a in np.linspace(0, TAU, 25)], .55, 5, M["vert_a"]), 0))
    # Tuyau de cuivre et niveau d'eau le long du manche
    P = [(2.6, 3.2, -40), (4.6, 4.6, -33), (4.9, 4.4, -24), (4.0, 3.2, -18.5)]
    L.append(net(tube(spline(P, 14), .75, 7, M["cuivre_b"]), 24))
    P = [(3.6, -3.0, 20), (5.0, -4.2, 26), (5.2, -4.6, 40), (5.0, -7.0, 50), (4.4, -8.5, 57)]
    L.append(net(tube(spline(P, 22), .85, 8, M["cuivre_b"]), 24))
    L.append(net(tube([(5.1, -4.3, 29), (5.2, -4.5, 37)], [1.25, 1.25], 9, M["vert_a"]), 0))
    for z in (28.4, 37.6):
        L.append(net(tube([(5.15, -4.4, z - .7), (5.15, -4.4, z + .7)], [1.65, 1.65], 9, M["fer_a"]), 24))
    # Chainette et ecrou porte-bonheur
    bas_ = unit(A3(-.71, -.62, -.33))
    p = A3(0, -9.0, -56)
    for i in range(6):
        c = p + bas_ * (1.2 + i * 2.1)
        t = np.linspace(0, TAU, 11)
        w = unit(np.cross(bas_, (0, 1, .3 if i % 2 else -2)))
        L.append(net(tube(c + bas_ * np.cos(t)[:, None] * 1.5 + w * np.sin(t)[:, None] * .85, .32, 4, M["fer_a"]), 24))
    c = p + bas_ * 15.8
    L += tourne([net(lathe([(1.5, -1.0), (2.9, -1.0), (2.9, 1.0), (1.5, 1.0), (1.5, -1.0)], 6, M["cuivre_b"], "ecrou", cap=False), 14)], c, cadre_(np.cross(bas_, (1, 0, 0)), bas_))
    return L


# ------------------------------------------------------------------ La tete
RAIE = np.array([(1.7, -15.2, -2.8), (2.8, -11.0, -.7), (4.5, -6.8, 1.9), (6.4, -2.0, 4.6), (7.6, 3.0, 6.6), (6.6, 9.5, 4.0)])


def tete_blaireau():
    """Tete de blaireau : museau long, deux raies noires, sourire en coin, un boulon entre les dents."""
    e = lambda x, y, z: tuple(E0 + (x, y, z))
    v = Vol(E0 + (-14, -21, -16), E0 + (14, 16, 14), .21)
    w = v.new()
    w.add(ell(e(0, 3.6, 1.9), (8.4, 9.4, 7.5)))
    w.add(limb([e(0, -2, -1.2), e(0, -8.6, -3.0), e(0, -14.2, -4.0)], [6.4, 4.5, 2.7]), 2.6)
    w.add(limb([e(0, .5, -6.2), e(0, -6.5, -8.0), e(0, -11.8, -7.9)], [5.6, 3.5, 2.1]), 1.0)
    w.add(mir(ell(e(5.4, -.6, -3.4), (4.4, 5.2, 4.8))), 1.8)
    w.add(mir(limb([e(1.4, -7.6, 1.9), e(4.0, -6.8, 3.7), e(7.4, -2.2, 4.2)], [1.0, 1.50, .8])), 1.1)
    w.sub(mir(ell(e(4.5, -7.6, .9), (2.5, 2.6, 1.9))), .7)
    w.sub(mir(limb([e(0, -17.2, -6.4), e(2.9, -13.6, -6.8), e(5.4, -7.6, -6.4), e(7.0, -5.4, -4.4)], [.42, .44, .42, .12])), .35)
    w.add(ell(e(0, -16.4, -3.0), (2.5, 1.6, 1.8)), .5)
    w.sub(mir(ell(e(1.15, -17.7, -3.3), (.6, .8, .5))), .2)
    w.add(mir(ell(e(8.0, 3.8, 7.6), (3.3, 1.5, 3.5), rot(0, 24, 0))), .8)              # petites oreilles rondes
    w.sub(mir(ell(e(8.5, 2.3, 8.0), (2.2, 1.3, 2.4), rot(0, 24, 0))), .4)
    v.nu = w.D
    o = v.mesh(w.D, M["crin"], 11000)
    tailler(o, 1.7, .42, 16, 3, lambda P: sstep(3.4, 2.0, np.hypot(np.abs(P[:, 0]) - 4.5, P[:, 2] - E0[2] - .9)) * (P[:, 1] < E0[1] - 3))
    R_ = spline(RAIE, 40)
    W = np.interp(np.linspace(0, 1, 40), [0, .2, .42, .7, 1], [.8, 1.7, 3.05, 3.5, 4.0])

    def f(p):
        q = np.abs(p) * (1, 0, 0) + p * (0, 1, 1)
        d = np.min(np.linalg.norm(q[:, None] - R_[None], axis=2) - W[None], axis=1)
        x, y, z = q.T
        c = np.tile(BLANC, (len(p), 1))
        c = melange(c, CENDRE * 1.15, sstep(-3, 3, y) * sstep(3.0, 6.5, x) * .8)
        c = melange(c, GRIS, sstep(4, 9, y + .4 * np.abs(x)))
        c = melange(c, NOIR, sstep(.45, -.25, d))
        c = melange(c, NOIR * 1.3, sstep(-7.5, -9.6, z) * sstep(-9.5, -5.5, y))        # gorge sombre
        c = melange(c, A3(.028, .022, .026), sstep(-14.9, -15.5, y) * sstep(-5.4, -4.7, z))
        c = melange(c, BLANC, sstep(9.4, 10.3, z) * (x > 5.5))                        # ourlet clair des oreilles
        return c
    pelage(o, f)
    T = [net(o, 22)]
    for s in (1, -1):
        T += oeil_bete(e(s * 4.35, -5.7, .85), (s * .36, -.93, .06), 2.15, "iris", .70, .34, paup=(20, -26, -7, NOIR * 2.2))
        T.append(meche4([e(s * 2.2, -8.8, 3.0), e(s * 4.6, -8.2, 4.8), e(s * 7.6, -5.0, 5.0), e(s * 9.8, -2.6, 3.8)], 1.05, NOIR * 2.2, CENDRE * 1.2, 9, (.5, 1, .9, .6, .03), ep=.55))          # gros sourcils blancs
        T.append(net(pointe([e(s * 2.5, -14.0, -6.4), e(s * 2.6, -14.4, -4.9), e(s * 2.4, -14.2, -3.6)], .60, .04, "croc", 8, 7), 0))      # crocs du bas
        for i in range(3):                                                                # moustaches
            p = E0 + A3(s * 2.6, -13.4 + i * .8, -4.4 - i * .3)
            T.append(net(tube(spline([p, p + (s * 4.5, -.6, .4 - i * .5), p + (s * 9.0, 1.0, -.6 - i * 1.5)], 8), np.linspace(.13, .03, 8), 4, M["croc"]), 0))
    # Le boulon au coin des dents
    d = unit(A3(.62, -.74, -.16))
    p = E0 + A3(4.3, -10.6, -6.7)
    T.append(net(tube([p - d * 2, p + d * 4.2], [.55, .55], 8, M["cuivre"]), 24))
    T.append(tour_([(.02, 1.0), (1.05, 1.0), (1.35, .7), (1.35, 0), (.02, 0)], p + d * 4.0, d, "cuivre", 6, 14))
    # Lunettes de soudeur, relevees
    C = E0 + A3(0, 2.0, .8)
    f_, x_, w_ = unit(A3(0, -.80, .60)), A3(1, 0, 0), unit(A3(0, .60, .80))

    def crane(dr, off):
        t = np.linspace(20, 3, 200)
        k_ = int(np.argmax(v.at(v.nu, C + dr * t[:, None]) < 0))
        return C + dr * (t[k_] + off)
    a = np.linspace(0, TAU, 56, endpoint=False)
    G = np.array([[crane(unit(f_ * math.cos(q) + x_ * math.sin(q) + w_ * h_), .55) for q in a] for h_ in (.13, .04, -.05, -.14)])
    T.append(coque(G, "cuirb", None, tuple(C), .7, .3, .1, .1, 0, 44, 3, True, (0, 0, 0, 0), True, angle=24))
    for s in (1, -1):
        n = unit(A3(s * .30, -.80, .60))
        c = crane(unit(f_ + x_ * s * .50 + w_ * .02), .4)
        T += tourne([net(lathe([(4.3, -1.2), (4.5, .6), (4.0, 1.5), (4.0, 2.6), (3.4, 3.1), (3.0, 2.7), (3.0, 1.6)], 18, M["cuivre"], "lunette", cap=False), 20), disque(3.2, .5, "verre", 18, 1.0), couronne(4.0, 4.6, .35, "fer", 18, .1)], c, cadre_(n, (0, .4, 1)))
        q = c + n * 2.9
        h_ = unit(A3(0, .6, .8) - n * (A3(0, .6, .8) @ n))
        T.append(net(tube([q + h_ * 1.7 - np.cross(h_, n) * 1.5, q + h_ * .4 - np.cross(h_, n) * 2.1], [.30, .22], 5, M["eclat"]), 0))
        for i in range(6):                                                                # ecrous du cerclage
            b = i * TAU / 6
            T.append(net(H.blob(tuple(c + n * 1.0 + (h_ * math.cos(b) + np.cross(h_, n) * math.sin(b)) * 4.4), (.55,) * 3, "fer", sub=1), 20))
    a_, b_ = [crane(unit(f_ + x_ * s * .13 + w_ * .02), 2.2) for s in (1, -1)]
    T.append(net(tube([a_, (a_ + b_) / 2 + f_ * .4, b_], [.8, .9, .8], 7, M["cuivre"]), 24))
    # Poils : favoris, crete, nuque
    r = np.random.default_rng(6)
    for s in (1, -1):
        for i in range(11):
            t = i / 10
            p = A3(s * (6.4 + 1.0 * math.sin(t * 3)), -2.8 + 3.0 * t + .6 * (i % 2), 1.4 - 10.5 * t)
            q = p + A3(s * (3.4 + .8 * t), 3.0, -2.2 - 1.2 * t)
            z_ = q + A3(s * (1.8 - .8 * t) + r.uniform(-.5, .5), 2.8, -3.2 - 1.3 * t)
            T.append(meche4([E0 + p, E0 + (p + q) / 2 + (s * .8, -.4, .5), E0 + q, E0 + z_], 1.9 * r.uniform(.8, 1.2), CENDRE * r.uniform(.9, 1.2), BLANC * r.uniform(.8, 1.0), 6, (.6, 1, .95, .6, .02), dehors=(s, -.5, .2), ep=.42))
    for i in range(6):
        a0 = 1.25 - i * .34
        for k_ in range(8):
            b = (k_ - 3.5 + .5 * (i % 2)) * .34
            n = A3(math.sin(b) * math.cos(a0), math.cos(b) * math.cos(a0), math.sin(a0))
            if i == 0 and abs(n[0]) > .7:
                continue
            p = A3(0, 3.6, 1.9) + n * A3(8.2, 9.3, 7.4)
            t_ = unit(A3(n[0] * .5, .55, -1.0 - .3 * n[2]) - n * (A3(n[0] * .5, .55, -1.0 - .3 * n[2]) @ n) * .7)
            c = NOIR * 1.6 if 3.0 < abs(p[0]) < 7.2 and i < 4 else GRIS * r.uniform(.8, 1.3)
            if abs(p[0]) < 2.4:
                c = BLANC * .7
            T.append(meche4([E0 + p - t_ * 1.0, E0 + p + t_ * 2.6 + n * .9, E0 + p + t_ * 6.4 + n * 1.2], 2.1 * r.uniform(.85, 1.2), c, c + (BLANC - c) * .35, 5, (.6, 1, .95, .55, .02), dehors=n, ep=.42))
    T = [tag(q, "head") for q in T]
    c = E0 + (0, 3.0, -9.0)
    for q in T:
        setV(q, c + (getV(q) - c) * 1.13)
    log("tete")
    return v, T


# ------------------------------------------------------------------ La chaudiere
def chaudiere():
    """Sac a dos-chaudiere : cuve de cuivre rivetee, foyer vert, manometre, volant, deux cheminees inegales."""
    L = []
    C = A3(0, 28.5, 0)
    prof = [(3.0, 95.0), (8.0, 95.6), (11.6, 98.0), (13.2, 102), (13.4, 122), (13.2, 141), (11.8, 146.5), (8.0, 150.4), (3.4, 151.8), (.02, 152.0)]
    q = lathe(prof, 26, M["cuivre"], "cuve")
    setV(q, getV(q) * (1.10, .92, 1) + C)
    L.append(tailler(q, 5.0, .35, 18, 4))
    for z, r in ((103.0, 13.9), (122.5, 14.1), (140.5, 13.9)):                            # cercles et rivets
        q = lathe([(r - .8, z - 1.7), (r + .2, z - 1.5), (r + .4, z), (r + .2, z + 1.5), (r - .8, z + 1.7)], 26, M["fer"], "cercle", cap=False)
        setV(q, getV(q) * (1.10, .92, 1) + C)
        L.append(net(q, 20))
        for i in range(16):
            a = (i + .5) * TAU / 16
            if math.sin(a) > -.55:
                L.append(net(H.blob((C[0] + math.cos(a) * (r + .5) * 1.10, C[1] + math.sin(a) * (r + .5) * .92, z), (.85, .85, .85), "cuivre", sub=1), 20))
    # Porte du foyer
    c, R_ = C + A3(0, 12.4, 112.0), cadre_((0, 1, 0), (0, 0, 1))
    L += tourne([disque(8.0, .9, "fer", 24), couronne(6.4, 8.0, 1.6, "cuivre", 24, .3), disque(6.2, 1.0, "lueur", 20)], c, R_)
    for i in range(5):                                                                    # grille devant le feu
        x = -4.8 + i * 2.4
        h = math.sqrt(max(0, 6.7 ** 2 - x * x))
        L += tourne([barre((x, -h, 1.7), (x, h, 1.7), .60, .60, .55, "fer")], c, R_)
    L += tourne([barre((-6.6, 1.3, 1.9), (6.6, 1.3, 1.9), .5, .5, .5, "fer")], c, R_)
    for s in (1, -1):
        L += tourne([net(tube([(s * 8.6, 3.5 * k_ - 1.4, 1.0), (s * 8.6, 3.5 * k_ + 1.4, 1.0)], [1.0, 1.0], 8, M["fer"]), 24) for k_ in (1, -1)] if s > 0 else [net(tube(spline([(-7.4, 0, 1.2), (-9.4, 0, 2.6), (-10.4, -2.4, 2.8)], 8), .75, 6, M["cuivre"]), 24)], c, R_)
    # Manometre
    c = C + A3(5.2, 11.2, 131.5)
    R_ = cadre_((.25, .95, .20), (0, 0, 1))
    L += tourne([disque(5.0, .9, "cuivre", 22), disque(4.1, 1.25, "ivoire", 22), couronne(4.1, 5.0, 1.5, "fer", 22, .2), barre((-.6, -.7, 1.5), (2.3, 2.6, 1.5), .45, .12, .25, "noir"), net(H.blob((0, 0, 1.5), (.7, .7, .5), "noir", sub=1), 20)], c, R_)
    for i in range(7):
        a = math.radians(-120 + i * 40)
        L += tourne([barre((math.sin(a) * 2.8, math.cos(a) * 2.8, 1.35), (math.sin(a) * 3.7, math.cos(a) * 3.7, 1.35), .3, .3, .2, "lueur" if i > 4 else "noir")], c, R_)
    # Volant de purge
    c = C + A3(-7.0, 12.0, 131.0)
    R_ = cadre_((-.45, .88, .15), (0, 0, 1))
    a = np.linspace(0, TAU, 25)
    L += tourne([net(tube(np.stack([np.cos(a) * 4.2, np.sin(a) * 4.2, 0 * a + 4.0], 1), .72, 6, M["verdi"]), 24), net(tube([(0, 0, -1), (0, 0, 4.6)], [1.1, .9], 7, M["fer"]), 24)] + [net(tube([(math.cos(b) * .6, math.sin(b) * .6, 4.0), (math.cos(b) * 4.0, math.sin(b) * 4.0, 4.0)], [.5, .5], 5, M["verdi"]), 24) for b in (.3, .3 + TAU / 3, .3 + 2 * TAU / 3)], c, R_)
    # Deux cheminees
    for s, h, r in ((1, 191.0, 4.5), (-1, 178.0, 3.9)):
        P = spline([(s * 8.2, 27.5, 143), (s * 11.6, 28.0, 152), (s * 14.4, 28.4, 163), (s * 15.6, 28.6, h - 8)], 14)
        L.append(net(tube(P, r, 12, M["cuivre"]), 24))
        d = unit(P[-1] - P[-2])
        top = P[-1]
        L.append(tour_([(r * .94, -1.0), (r * 1.30, 0), (r * 1.30, 1.6), (r * 1.05, 2.2), (r * 1.10, 5.0), (r * 1.55, 7.6), (r * 1.62, 8.6), (r * 1.38, 8.8), (r * 1.02, 6.4), (.02, 5.6)], top, d, "fer", 14, 20))
        L.append(tour_([(.02, 6.4), (r * .9, 6.3), (r * 1.0, 6.0)], top, d, "lueur", 12, 0))
        for i in range(5):                                                                # dents du chapeau
            b = i * TAU / 5 + .3
            u = A3(math.cos(b), math.sin(b), 0)
            q = pointe([(u * r * 1.5) + (0, 0, 7.4), (u * r * 1.62) + (0, 0, 10.5), (u * r * 1.45) + (0, 0, 13.4)], 1.0, .1, "fer", 6, 5, None, [1, .7, .06])
            L += tourne([q], top, cadre_(d, (0, 1, .2)))
        for t in (.30, .62):
            i = int(t * 13)
            q, e_ = P[i], unit(P[i + 1] - P[i])
            L.append(net(tube([q - e_ * 1.0, q - e_ * .6, q + e_ * .6, q + e_ * 1.0], [r * 1.02, r * 1.18, r * 1.18, r * 1.02], 12, M["fer"]), 20))
        L.append(tour_([(.02, .9), (1.4, .7), (1.8, 0)], P[8] + A3(0, -r * .98, 0), (s * .1, -1, .15), "lueur", 9, 0))     # hublot vers l'avant
        L += tourne([couronne(1.7, 2.5, .5, "fer", 12, .1)], P[8] + A3(0, -r * .98, 0), cadre_((s * .1, -1, .15)))
    # Reservoirs, tuyaux
    for s, r, z0, z1 in ((1, 4.6, 102, 134), (-1, 3.8, 104, 124)):
        x, y = s * 17.6, 25.0
        q = net(tube([(x, y, z0), (x, y, z0 + 1.4), (x, y, z0 + 3.4), (x, y, z1 - 3.4), (x, y, z1 - 1.4), (x, y, z1)], [r * .35, r * .82, r, r, r * .82, r * .35], 12, M["verdi" if s > 0 else "cuivre"]), 24)
        L.append(q)
        for z in (z0 + 6, z1 - 6):
            L.append(net(tube([(x, y, z - 1), (x, y, z + 1)], [r * 1.10, r * 1.10], 12, M["fer"]), 24))
        L.append(net(tube([(x + s * r * .72, y + r * .72, z0 + 8), (x + s * r * .72, y + r * .72, z1 - 8)], [.75, .75], 6, M["lueur"]), 0))       # niveau
        P = [(x, y, z1 - .5), (x, y, z1 + 4.5), (x - s * 3.0, y + 1, z1 + 7.5), (x - s * 7, y + 1.5, z1 + 6)]
        L.append(net(tube(spline(P, 12), 1.05, 7, M["cuivre"]), 24))
    for a_, b_ in (((-10.5, 38.5, 108), (-3, 41.0, 100)), ((9.5, 39.0, 106), (3, 41.0, 100))):
        L.append(net(tube(spline([a_, ((a_[0] + b_[0]) / 2 + (1 if a_[0] > 0 else -1) * 2, 41.5, 101.5), b_], 9), .95, 7, M["cuivre"]), 24))
    # Dosseret de cuir
    L.append(net(tailler(poutre([(0, 15.6, 100), (0, 16.2, 120), (0, 15.6, 143)], [11.5, 13.0, 12.0], [2.2, 2.4, 2.2], "cuirn", (0, 1, 0), 4, 12, 5, 20), 3, .6), 24))
    return [tag(q, "chest") for q in L]


def main_fer(k):
    """Gantelet : dos de main, phalanges articulees, avant-bras a piston, coude et canons de bras."""
    q = k.peau(MAIN, lambda p: p[:, 0] > 0, "cuirn", nom="gant")
    setV(q, getV(q) + getN(q) * .25)
    apply_mod(q, "DECIMATE", ratio=.30)
    tag(net(q, 26), "hand_l")
    out = [q]
    c = A3(*j("hand_l"))
    m1 = [A3(*j(d + "_01", 1)) for d in ("index", "middle", "ring", "pinky")]
    paume = unit(np.cross(m1[0] - c, m1[3] - c))                                          # normale au dos de la main
    dos = paume if paume @ A3(.6, .5, .3) > 0 else -paume
    for d, w in (("index", 1.55), ("middle", 1.6), ("ring", 1.5), ("pinky", 1.35), ("thumb", 1.6)):
        P = [A3(*j(d + "_0%d" % i, 1)) for i in (1, 2, 3)]
        P.append(P[2] + unit(P[2] - P[1]) * 3.4)
        e_ = unit(P[2] - P[0])
        n = unit(dos - e_ * (dos @ e_)) if d != "thumb" else unit(np.cross(e_, np.cross(A3(.2, -.9, .4), e_)))
        for i in range(3):
            a, b = P[i], P[i + 1]
            u = unit(b - a)
            out.append(tag(poutre([a + u * .1 + n * .55, a + u * .8 + n * .75, b - u * .45 + n * .7, b + u * .15 + n * .4], [w * .90, w, w * .92, w * (.45 if i == 2 else .85)], [1.10, 1.30, 1.15, .8 if i < 2 else .5], "fer" if i % 2 == 0 else "cuivre", tuple(n), 3, 8, 4, 18), "hand_l"))
    a, b = c, (m1[1] + m1[2]) / 2
    out.append(tag(tailler(poutre([a - unit(b - a) * 1.0 + dos * 1.4, a + (b - a) * .4 + dos * 2.4, b + dos * 1.9], [4.0, 5.0, 5.2], [1.4, 1.7, 1.2], "fer", tuple(dos), 4, 12, 5, 18), 2.4, .5), "hand_l"))
    out += [tag(x, "hand_l") for x in tourne([disque(2.1, .5, "cuivre", 14), disque(1.4, .9, "lueur", 12)], a + (b - a) * .42 + dos * 4.2, cadre_(dos, b - a))]
    o = []
    for t0, t1, r0, r1, m_ in ((.05, .30, 6.0, 6.8, "fer"), (.28, .58, 7.1, 8.0, "fer"), (.56, .90, 8.2, 8.6, "fer")):
        o.append((fourreau(k.c, k.b, (t0, t1), ([t0, t1], [r0, r1]), m_, "cuivre", 0, 0, 6, 28, .8, .9, (1, 1), dos=True, nv=5), "lowerarm_l"))
    ax = k.b - k.c
    d_ = unit(ax)
    for ang, m_ in ((0.5, "cuivre"), (-0.9, "fer")):                                      # pistons
        ext = unit(A3(math.sin(ang + .9), math.cos(ang + .9) * .8, .35) - d_ * (A3(math.sin(ang + .9), math.cos(ang + .9) * .8, .35) @ d_))
        p0, p1 = k.c + ax * .16 + ext * 7.6, k.c + ax * .92 + ext * 10.2
        o += [(net(tube([p0, p0 + (p1 - p0) * .55], [.80, .80], 8, M["acier_v"]), 24), "lowerarm_l"), (net(tube([p0 + (p1 - p0) * .45, p0 + (p1 - p0) * .47, p1 - d_ * .6, p1], [1.2, 1.7, 1.7, 1.2], 9, M[m_]), 24), "lowerarm_l"), (net(H.blob(tuple(p0), (1.5,) * 3, "fer", sub=2), 20), "lowerarm_l")]
    ext = unit(A3(.80, .55, .1))
    for q in tourne([disque(5.4, 1.2, "cuivre", 20), couronne(3.4, 4.2, 1.7, "fer", 20, .2), disque(2.6, 2.0, "lueur", 14)], k.b + ext * 6.6, cadre_(ext, (0, 0, 1))):
        o.append((q, "lowerarm_l"))
    for t0, t1, r0, r1 in ((.10, .36, 8.4, 9.2), (.34, .62, 9.4, 10.2)):
        o.append((fourreau(k.b, k.a, (t0, t1), ([t0, t1], [r0, r1]), "fer", "cuivre", 0, 0, 6, 28, .8, .9, (1, 1), dos=True, nv=5), "upperarm_l"))
    for q, t in o:
        k.membre(q, t, "l")
    return out


def epauliere(k):
    """Demi-chaudron de cuivre en guise d'epauliere, cercle de fer, events lumineux."""
    n = unit(A3(.70, -.10, .72))
    R_ = cadre_(n, (0, 1, .1))
    S = k.a + A3(2.0, -.3, 1.6)
    L = [tailler(net(lathe([(13.2, -4.4), (13.0, -1.0), (12.0, 3.2), (9.6, 6.8), (6.0, 9.2), (2.4, 10.2), (.02, 10.4)], 24, M["cuivre"], "chaudron"), 20), 4.0, .4, 18, 6), net(lathe([(12.6, -5.4), (13.8, -5.2), (14.1, -3.6), (13.8, -2.0), (12.6, -1.8)], 24, M["fer"], "bord", cap=False), 20)]
    for i in range(14):
        a = i * TAU / 14
        L.append(net(H.blob((math.cos(a) * 14.0, math.sin(a) * 14.0, -3.6), (.9, .9, .9), "cuivre", sub=1), 20))
    for i in range(5):                                                                    # ouies vers l'avant
        a = -PI / 2 + (i - 2) * .30
        u = A3(math.cos(a), math.sin(a), 0)
        L.append(net(tube([u * 11.9 + (0, 0, 3.4), u * 10.3 + (0, 0, 6.4), u * 8.0 + (0, 0, 8.3)], [.30, .85, .30], 6, M["lueur"]), 0))
    L += [couronne(3.0, 4.4, .8, "fer", 16, .2)]
    setV(L[-1], getV(L[-1]) + (0, 0, 10.4))
    L.append(net(tube([(0, 0, 9), (0, 0, 13.4), (0, 0, 13.6)], [1.7, 1.7, .4], 8, M["verdi"]), 24))
    L.append(net(tube([(-3.2, 0, 12.6), (3.2, 0, 12.6)], [.8, .8], 6, M["verdi"]), 24))
    for q in tourne(L, S, R_):
        k.membre(q, "pad_l", "l")


def outils():
    """Marteau, pince, tournevis, clefs, a la ceinture."""
    L = []
    def au(q, c, d, h=(0, -1, 0)):
        L.extend(tourne(q, c, cadre_(d, h)))
    au([net(tube([(0, 0, -15), (0, 0, -4), (0, 0, 5)], [1.15, 1.0, .8], 8, M["bois"]), 24), poutre([(-4.6, 0, 5), (-1, 0, 5), (2.4, 0, 5), (5.0, 0, 5)], [1.5, 1.9, 1.9, 1.9], [1.5, 1.9, 1.9, 1.9], "fer", (0, 0, 1), 3, 8, 4, 18)], A3(-19.6, -7.6, 91.5), (.12, .10, 1), (-.7, -.7, 0))
    au([net(tube([(0, 0, -7), (0, 0, -5), (0, 0, 1), (0, 0, 2.2)], [1.0, 1.7, 1.5, .8], 8, M["verdi"]), 24), net(tube([(0, 0, -7), (0, 0, -17)], [.5, .45], 6, M["acier_v"]), 24)], A3(-14.8, -13.4, 95.5), (-.06, 0, 1))
    for s in (1, -1):                                                                     # pince
        au([net(tube(spline([(s * .5, 0, -6), (s * 1.0, 0, -9), (s * .2, 0, -13)], 8), np.linspace(1.0, .35, 8), 6, M["fer"]), 24), net(tube(spline([(-s * .4, 0, -6), (-s * 1.8, 0, -1), (-s * 1.5, 0, 5)], 9), .75, 6, M["cuivre"]), 24)], A3(18.6, -8.8, 93.0), (.05, .10, 1), (.6, -.8, 0))
    a = np.linspace(0, TAU, 19)
    c = A3(20.6, 2.0, 86.0)
    L.append(net(tube(c + np.stack([0 * a + .5, np.cos(a) * 4.2, np.sin(a) * 4.2], 1), .40, 5, M["fer"]), 24))
    for i, (b, l) in enumerate(((-2.1, 7.5), (-1.6, 9.0), (-1.1, 7.0), (-.7, 8.0))):      # trousseau de clefs plates
        p = c + A3(.6 + .3 * i, math.cos(b) * 4.2, math.sin(b) * 4.2)
        d = unit(A3(.1, math.cos(b) * .5, -1))
        L += [poutre([p, p + d * l], [.75], [.35], ("cuivre", "fer", "verdi", "acier_v")[i], (1, 0, 0), 3, 8, 2, 20), tour_([(1.0, -.4), (1.9, -.4), (1.9, .4), (1.0, .4)], p + d * (l + 1.2), (1, 0, 0), ("cuivre", "fer", "verdi", "acier_v")[i], 6, 14)]
    return [tag(q, "pelvis", .05) for q in L]


def champion8():
    reset()
    rig("Manny")
    S_ = lambda c, **k: (c, dict(soie=1, **k))
    met = lambda r, **k: dict(rough=r, metal=1.0, edge=2.0, scale=.05, ao=5, bump=.06, cavity=.9, **k)
    cui = dict(rough=.52, edge=1.8, scale=.07, ao=6, bump=.12, cavity=.95)
    mats3(cuivre=((.480, .165, .062), met(.30)), verdi=((.080, .270, .205), met(.46)), fer=((.120, .125, .142), met(.40)), acier_v=((.330, .355, .410), met(.24)), ivoire=S_((.520, .480, .380)),
          cuirb=((.205, .084, .034), cui), cuirn=((.062, .036, .028), cui), botte=((.095, .046, .026), cui), chemise=S_((.330, .285, .205)), toile=S_((.118, .112, .082)), foulard=S_((.040, .130, .105)),
          croc=((.560, .490, .370), dict(rough=.35, edge=1.3)), verre=((.030, .240, .170), dict(laque=1)), lueur=(LUEUR, dict(glow=1)), iris=((.88, .40, .03), dict(glow=1)), eclat=((1.0, 1.0, 1.0), dict(glow=1)))
    M["cuivre"].diffuse_color, M["crin"].diffuse_color = (.56, .24, .11, 1), (.15, .14, .14, 1)
    patine("cuivre")
    patine("fer", .35, (.62, .92))
    bd.PLANS.clear()
    bd.PLANS.update(cuirb=5.0, toile=6.0, chemise=3.8, foulard=5.0, botte=5.0, cuirn=5.0)
    o = []
    k = Chair(o, "homme", {"chest": 1.20, "clav": 1.18, "neck": 1.42, "spine": 1.20, "upper": 1.26, "fore": 1.34, "mi": 1.15, "hand": 1.16, "thigh": 1.27, "shin": 1.18})
    v, T = tete_blaireau()
    tv, D = k.vt, k.T
    # Cou et gorge de fourrure
    cou = k.peau(TRONC + TETE, lambda p: (p[:, 2] < E0[2] - 5) & (p[:, 2] > 143) & (np.abs(p[:, 0]) < 14), "crin", nom="cou")
    apply_mod(cou, "DECIMATE", ratio=.18)
    T.append(tag(net(pelage(cou, lambda p: np.tile(NOIR * 1.5, (len(p), 1))), 24), "auto"))
    for a, b, rx, ry, L_, n_, sd in ((152.5, 3.0, 11.6, 10.4, 8.0, 27, 4), (158.5, 2.6, 8.6, 8.2, 6.0, 21, 9)):
        c_ = np.linspace(-PI + .25, PI - .25, 13)
        T += fourrure(np.stack([np.sin(c_) * rx, 1.2 + np.cos(c_) * ry, a + 2.0 * np.cos(c_)], 1), lambda p: A3(p[0], p[1] - 1.0, 0), L_, 4, n_, 2.0, tuple(NOIR * 1.6), tuple(CENDRE * 1.2), seed=sd, base=b, a0=2.4, a1=-.6)
    # Ventre rond : la salopette et la chemise en suivent le galbe
    bide = lambda TH, Z: 7.6 * np.exp(-((Z - 109) / 13.5) ** 2) * np.clip(np.cos(TH), 0, 1) ** 1.2
    tronc = lambda TH, Z, off: enroule(tv, D, (0, -1, 70), (0, -1, 170), TH, (Z - 70) / 100, off + bide(TH, Z), 40, 1.8)
    w, u = np.linspace(0, 1, 15)[:, None], np.linspace(-1, 1, 49)[None]
    o.append(tag(coque(tronc(u * PI * .999, 150.5 + (98 - 150.5) * w + 0 * u, .9), "chemise", None, (0, -1, 122), .5, .5, .1, .1, 0, 44, 13, False, (0, 0, 0, 0), True, angle=24), "auto"))
    n, m = 16, 44
    w, u = np.linspace(0, 1, n)[:, None], np.linspace(-1, 1, m)[None]
    zt = np.interp(np.abs(u), [0, .30, .36, .50, .75, 1.0], [139.5, 139.5, 138, 128, 118.5, 115.5])
    zb = 93.0 - 4.0 * np.exp(-(u / .22) ** 2)
    TH, Z = u * 2.15, zt + (zb - zt) * w
    G = tronc(TH, Z, 2.0)
    q_ = np.abs(G[..., 0])                                                              # les cotes restent au corps, sans filer vers les bras
    G[..., 0] = np.sign(G[..., 0]) * np.where(q_ > 17.5, 17.5 + 3.2 * np.tanh((q_ - 17.5) / 3.2), q_)
    o.append(tag(coque(G, "cuirb", "cuirn", (0, -1, 118), .9, 1.0, .3, .2, -.3, 44, 18, False, (1, 1, 0, 1), fil=(.8, .35), angle=24), "belly"))
    sur = lambda th, z, off: tronc(np.array([[th]]), np.array([[z]], float), off)[0, 0]
    # Poche de poitrine, rapiecages, regle et crayon
    def poche(t0, t1, z0, z1, mat, trim, off=3.2, gonf=1.2, tg="belly"):
        a_, b_ = np.meshgrid(np.linspace(0, 1, 11), np.linspace(0, 1, 7))
        g_ = tronc(t0 + (t1 - t0) * a_, z0 + (z1 - z0) * b_ - 1.6 * np.sin(a_ * PI) * b_, off + gonf * np.sqrt(np.clip(np.sin(a_ * PI), 0, 1)) * (.4 + .6 * b_))
        o.append(tag(coque(g_, mat, trim, (0, -1, (z0 + z1) / 2), .6, .7, .25, .15, -.2, 9, 6, False, (1, 1, 1, 1), fil=(.6, .3), angle=24), tg))
        for t in (t0, t1):
            for z in (z0, z1):
                p = sur(t, z - (.8 if z == z0 else -1.2), off + .9)
                o.append(tag(net(H.blob(tuple(p), (.75,) * 3, "cuivre", sub=2), 22), tg))
    poche(-.46, .10, 131.5, 120.5, "cuirn", "cuirb")
    poche(-.80, -.42, 110, 100.5, "toile", None, 3.0, .3)
    poche(.36, .92, 107.5, 97.5, "cuirn", "cuirb", 3.2, 1.6)
    for th, l, m_, r_ in ((-.36, 7.5, "verdi", .95), (-.22, 5.5, "acier_v", .75), (-.05, 6.5, "bois", .85)):
        p = sur(th, 131.0, 4.1)
        o.append(tag(net(tube([p - (0, 0, 3), p + (0, -.2, l * .7), p + (0, -.2, l * .72), p + (0, -.2, l)], [r_ * .8, r_ * .8, r_, r_ * .7], 7, M[m_]), 24), "belly"))
    for i in range(5):                                                                    # cartouches de boulons
        p = sur(.44 + i * .11, 107.0, 4.6)
        o.append(tag(tour_([(.02, 2.2), (1.0, 2.2), (1.25, 1.8), (1.25, .6), (.65, .6), (.65, -3)], p, (0, -.1, 1), "cuivre" if i % 2 else "acier_v", 6, 14), "belly"))
    # Bretelles croisees dans le dos, boucles
    for s in (1, -1):
        P = [sur(s * .50, 136.5, 3.2)] + [tv.onto(D, [(s * x, y, 135)], (0, 0, 1), 2.4)[0] for x, y in ((11.5, -8), (12.5, -1), (12.0, 6))] + [tv.onto(D, [(s * 11.0, 0, 143)], (0, 1, 0), 2.2)[0], tv.onto(D, [(s * 9.0, 0, 130)], (0, 1, 0), 2.0)[0]]
        o.append(ruban(P, 2.4, "cuirn", "cuirb", (1, 0, 0), "chest", 0, .8, .4, 40, dehors=(0, 0, 130)))
        p = sur(s * .50, 136.0, 4.0)
        o += [tag(x, "chest") for x in boucle4(p, unit(A3(s * .35, -1, .15)), (0, 0, 1), 3.0, 2.8, "cuivre", .55)]
    # Harnais de la chaudiere : sangle de poitrine et jauge
    Q = [sur(t, 124.5 + 2.0 * math.cos(t * 1.4), 3.6) for t in np.linspace(-1.15, 1.15, 19)]
    Q = [Q[0] * (0, 0, 1) + (-17.5, 13, 0), Q[0] * (0, 0, 1) + (-20.0, 3.0, 0)] + Q + [Q[-1] * (0, 0, 1) + (20.0, 3.0, 0), Q[-1] * (0, 0, 1) + (17.5, 13, 0)]
    o.append(ruban(Q, 1.9, "cuirn", None, (0, 0, 1), "belly", 0, .8, .4, 40, dehors=(0, 0, 124)))
    p = sur(.26, 126.2, 4.8)
    n_ = unit(p * (1, 1, 0) - A3(0, 2, 0))
    o += [tag(x, "belly") for x in tourne([disque(4.2, .7, "cuivre", 20), disque(3.3, 1.0, "lueur", 16), couronne(3.2, 4.0, 1.3, "fer", 20, .2)], p, cadre_(n_, (0, 0, 1)))]
    o += [tag(x, "belly") for x in tourne([barre((-2.6 + i * 2.6, -2.4 if i != 1 else -3.1, 1.6), (-2.6 + i * 2.6, 2.4 if i != 1 else 3.1, 1.6), .32, .32, .3, "fer") for i in range(3)], p, cadre_(n_, (0, 0, 1)))]
    # Foulard
    o.append(tag(col_montant(147.5, 154.0, 11.6, 9.4, "foulard", None, 1.4, 0, h=lambda u: -2.0 * np.cos(TAU * u), doublure="foulard"), "neck"))
    f = lambda u, w: ((u * 2 - 1) * 8.6 * (1 - w) ** .8 + 1.0, -13.6 - 3.2 * np.sin(w * 2.2) - 1.0 * np.cos(u * 9), 150.0 - 14.5 * w - 2.5 * np.abs(u * 2 - 1) ** 1.5 * (1 - w) * -1)
    o.append(pan(f, "foulard", "verdi", 9, 15, .5, .7, (0, 20, 146), "chest", 0, (0, 1, 1, 1), None, None, 14, 7))
    # Chaudiere
    ch = chaudiere()
    o += ch
    # Bras droit : manche roulee, poil gris, bracelet
    k.membre(fourreau(k.b, k.a, (.36, 1.14), ([.36, .50, .75, 1.0, 1.14], [8.2, 8.8, 10.2, 10.6, 5.0]), "chemise", None, 5, .6, 15, 34, fronce=((.55, .12, 30, .5),), seed=5, nv=16), "auto", "r")
    k.membre(fourreau(k.b, k.a, (.30, .46), ([.30, .38, .46], [8.8, 9.6, 9.3]), "chemise", "cuirb", 2, .3, 7, 36, .9, .7, (1, 1), seed=2, nv=6), "upperarm_l", "r")
    q = k.peau(BRAS + AVANT, lambda p: (p[:, 0] < 0) & (np.abs(p[:, 0]) < 60), "crin", nom="bras")
    apply_mod(q, "DECIMATE", ratio=.22)
    o.append(tag(net(pelage(q, lambda p: np.tile(GRIS * .8, (len(p), 1)) * (1 + .3 * np.sin(p[:, 2:3] * 1.7))), 24), "auto"))
    r = np.random.default_rng(12)
    ax = k.c - k.b
    d_, f1, l1 = repere(k.b, k.c)
    for i in range(7):
        for q_ in range(8):
            a = (q_ + .5 * (i % 2)) * TAU / 8 + r.uniform(-.1, .1)
            t = .02 + i * .105
            n = f1 * math.cos(a) + l1 * math.sin(a)
            rr = np.interp(t, [0, .25, .8], [6.4, 6.6, 4.6])
            p = k.b + ax * t + n * rr * .86
            c = GRIS * r.uniform(.7, 1.3)
            k.membre(meche4([p, p + d_ * 2.6 + n * 1.1, p + d_ * 6.4 + n * .9], 2.5 * r.uniform(.8, 1.2), c, c + (BLANC - c) * .4, 5, (.6, 1, .9, .5, .02), dehors=tuple(n * (-1, 1, 1)), ep=.4), "lowerarm_l", "r")
    k.membre(fourreau(k.c, k.b, (.02, .26), ([.02, .14, .26], [4.9, 5.4, 5.8]), "cuirb", "cuirn", 0, 0, 7, 30, .8, .8, (1, 1), fil=None, dos=True, nv=6) if 0 else fourreau(k.c, k.b, (.02, .26), ([.02, .14, .26], [4.9, 5.4, 5.8]), "cuirb", "cuirn", 0, 0, 7, 30, .8, .8, (1, 1), dos=True, nv=6), "lowerarm_l", "r")
    for t in (.08, .20):
        k.membre(fourreau(k.c, k.b, (t - .018, t + .018), ([t - .02, t + .02], [5.9 + t, 5.9 + t]), "cuivre", None, 0, 0, 4, 26, .5, .3, (0, 0), nv=3), "lowerarm_l", "r")
    # Patte droite griffue
    q = k.peau(MAIN, lambda p: p[:, 0] < 0, "crin", nom="patte")
    apply_mod(q, "DECIMATE", ratio=.4)
    o.append(tag(net(pelage(q, lambda p: np.tile(NOIR * 1.7, (len(p), 1))), 24), "hand_r"))
    for d in ("thumb", "index", "middle", "ring", "pinky"):
        a, b = A3(*j(d + "_02", 1)) * (-1, 1, 1), A3(*j(d + "_03", 1)) * (-1, 1, 1)
        e_ = unit(b - a)
        o.append(tag(pointe([b + e_ * 1.6, b + e_ * 3.4 + (0, 0, -.2), b + e_ * 5.4 + (0, 0, -1.0)], .95, .04, "croc", 8, 7, None, [1, .75, .04], 20), "hand_r"))
    # Bras gauche de fer, epauliere
    o += main_fer(k)
    epauliere(k)
    # Tuyau de la chaudiere a l'epauliere
    o.append(tag(net(tube(spline([(13.5, 23, 145), (17.0, 17, 153), (18.0, 9, 157), (19.5, 3, 155.5)], 18), 1.7, 9, M["cuivre"]), 24), "chest"))
    for t in (.25, .5, .75):
        P = spline([(13.5, 23, 145), (17.0, 17, 153), (18.0, 9, 157), (19.5, 3, 155.5)], 18)
        i = int(t * 17)
        e_ = unit(P[i + 1] - P[i])
        o.append(tag(net(tube([P[i] - e_ * .8, P[i] + e_ * .8], [2.15, 2.15], 9, M["fer"]), 24), "chest"))
    # Ceinture a outils
    o.append(bague(tv, D, 96.0, 3.0, .6, .3, "cuirn", "cuirb", 4.4, 1.0, t="pelvis", bord=.5))
    o += [tag(x, "pelvis") for x in boucle4(tv.onto(D, [(0, 0, 95.6)], (0, -1, 0), 6.2)[0], (0, -1, 0), (1, 0, 0), 4.2, 3.6, "cuivre", .7)]
    for th, w_, h_, m_ in ((-1.15, 4.4, 10.5, "cuirb"), (.95, 5.0, 9.5, "cuirb"), (2.3, 5.6, 10.0, "cuirn"), (-2.2, 5.6, 9.0, "cuirb")):      # sacoches
        d = A3(math.sin(th), -math.cos(th), 0)
        c = tv.onto(D, [(0, -1, 92.0)], tuple(d), 6.6)[0]
        o.append(tag(tailler(poutre([c + (0, 0, 3.6), c + (0, 0, 2.0), c + d * .8 - (0, 0, h_ * .45), c + d * .2 - (0, 0, h_ * .85)], [w_ * .88, w_, w_ * 1.06, w_ * .72], [1.7, 2.1, 2.7, 1.7], m_, tuple(d), 4, 12, 7, 20), 2.6, .5), "pelvis", .06))
        o.append(tag(poutre([c + d * 1.4 + (0, 0, 4.0), c + d * 2.9 + (0, 0, .5), c + d * 3.2 - (0, 0, 2.8)], [w_ * .92, w_ * 1.04, w_ * .55], [.55], "cuirn" if m_ == "cuirb" else "cuirb", tuple(d), 4, 10, 6, 20), "pelvis", .06))
        o.append(tag(net(H.blob(tuple(c + d * 3.9 - (0, 0, 1.6)), (.85,) * 3, "cuivre", sub=2), 22), "pelvis", .06))
    o += outils()
    # Pantalon de toile, genouilleres, brodequins
    k.membre(fourreau(k.g + (0, 0, -13), k.h + (.6, 0, 0), (0, 1), ([0, .08, .20, .36, .62, 1], [7.6, 8.8, 9.2, 10.0, 12.0, 12.4]), "toile", None, 6, .95, 28, 50, fronce=((.10, .08, 46, .9), (.36, .08, 40, .6), (.86, .10, 34, .6)), seed=3, nv=26))
    F = chausse(k, "botte", "sombre", 36, 0, 1.12)
    vj = k.vj
    k.membre(tailler(plaque(vj, F, .3, 1.8, np.maximum(vj.Y + 13.0 + .25 * vj.Z, .6 - vj.Z), "fer", 1500, .3), 2.6, .6), "foot_l")
    k.membre(tailler(plaque(vj, F, .1, 1.7, np.maximum(vj.Z - 2.8, .02 - vj.Z), "sombre", 1500, .3), 3.0, .6), "foot_l")
    for i in range(4):
        z = 12 + i * 6.2
        P = [vj.onto(F, [(k.p[0] + x, 0, z + dz)], (0, -1, 0), .7)[0] for x, dz in ((-3.0, 0), (0, 1.6), (3.0, 3.2))]
        k.membre(net(tube(P, .42, 5, M["cuirb"]), 24), "calf_l")
    sangles_nettes(k, F, (16, 30), "cuirn", "cuivre", 1.4)
    p = vj.onto(F, [(k.g[0], 0, k.g[2])], (0, -1, 0), 0)[0] if 0 else k.g + A3(.4, -9.4, 1.5)
    for s in ("l", "r"):
        L = tourne([net(lathe([(6.6, -2.2), (6.8, -.6), (5.6, 1.6), (3.0, 2.9), (.02, 3.2)], 16, M["cuivre" if s == "l" else "fer"], "genou"), 18), couronne(2.0, 2.9, .5, "fer" if s == "l" else "cuivre", 12, .1)], p, cadre_((.10, -1, .12), (0, 0, 1)))
        setV(L[1], getV(L[1]) + (0, -2.9, .35))
        for q in L:
            k.membre(q, "calf_l", s)
        k.membre(fourreau(k.g + (0, 0, -1.6), k.g + (0, 0, 1.6), (0, 1), ([0, 1], [9.8, 10.1]), "cuirn", None, 0, 0, 4, 30, .7, .3, (0, 0), nv=3), "calf_l", s)
    # Cuisse droite : sangle et etui a boulons ; cuisse gauche : piece rapportee
    m_ = lambda t: k.h + (k.g - k.h) * t
    for t in (.34, .52):
        k.membre(fourreau(k.g + (0, 0, -13), k.h + (.6, 0, 0), (1 - t * .80, 1 - t * .80 + .045), ([0, 1], [11.0, 13.6]), "cuirn", None, 0, 0, 4, 34, .7, .3, (0, 0), nv=3), "thigh_l", "r")
    c = m_(.44) + A3(9.6, -5.6, 0)
    d = unit(A3(.86, -.52, .04))
    k.membre(tailler(poutre([c + (0, 0, 6.5), c + (0, 0, 5.0), c + d * .6 - (0, 0, 3), c - (0, 0, 7.5)], [4.0, 4.6, 4.5, 3.4], [1.7, 2.1, 2.3, 1.5], "cuirb", tuple(d), 4, 12, 7, 20), 2.6, .5), "thigh_l", "r")
    for i in range(3):
        q = c + np.cross(d, (0, 0, 1)) * (i - 1) * 2.7 + A3(0, 0, 6.8)
        k.membre(tour_([(.02, 2.4), (1.15, 2.4), (1.45, 1.9), (1.45, .5), (.8, .5), (.8, -2)], q, (0, 0, 1), ("cuivre", "acier_v", "verdi")[i], 6, 14), "thigh_l", "r")
    o += [to_hand(q, -1) for q in cle()]
    log("corps")
    return o, T


if __name__ == "__main__":
    if sys.argv[-1].startswith("arme"):
        voir_arme(cle, 8)
        log("FINI")
    else:
        principal(globals())
