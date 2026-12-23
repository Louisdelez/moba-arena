"""Sbires, colosse et statue-tour, sculptes avec l'atelier des champions : armures sombres, couleur d'equipe sur les tissus seulement.

Modeles a taille humaine face a -Y, puis reduits et tournes face a +X pour le jeu.
Lancer : blender -b --factory-startup -P Art/soldats.py -- melee | mage | siege | colosse | gardien
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import champions as C5
from champions import *
import units as U
import decor as D
from units import anim, piece
import vecu

JAMBES = set()
PARTIES = {}                                                 # nom de la piece -> numero articule (voir units.piece)


def matieres():
    U.mats()
    c = dict(ao=9, cavity=.9)
    M["cloth"] = paint("tissu", (.10, .10, .10), (.27, .27, .27), (.52, .52, .52), .05, .9, team=1, streak=(1, 1, .22), edge=.7, bump=.3, bump_scale=1.1, cav_col=(.05, .05, .05), **c)
    M["tmetal"] = paint("metal_equipe", (.09, .09, .09), (.24, .24, .24), (.52, .52, .52), .06, .42, .45, team=1, edge=1.6, bump=.2, bump_scale=.4, cav_col=(.05, .05, .05), **c)
    M["iron"] = paint("fer", (.030, .032, .044), (.098, .102, .128), (.250, .255, .290), .06, .44, .8, edge=1.8, bump=.2, bump_scale=.4, **c)
    M["dark"] = paint("fer_noir", (.012, .013, .020), (.038, .040, .056), (.110, .112, .140), .06, .46, .75, edge=1.9, bump=.2, bump_scale=.4, **c)
    M["gold"] = paint("laiton", (.070, .036, .012), (.260, .145, .046), (.600, .400, .150), .08, .40, 1.0, edge=1.4, bump=.2, bump_scale=.5, **c)
    M["robe"] = paint("robe", (.020, .015, .020), (.052, .038, .046), (.110, .082, .090), .05, .9, streak=(1, 1, .22), edge=.8, bump=.3, bump_scale=1.1, **c)
    M["leather"] = paint("cuir", (.030, .015, .010), (.090, .046, .026), (.200, .115, .064), .07, .7, edge=1.5, bump=.35, bump_scale=.6, **c)
    H.DECHIRE = 1.1
    M["fourrure_"] = M["robe"]
    vecu.matieres()
    for a, b in (("dleather", "robe"), ("steel", "iron"), ("dsteel", "dark"), ("mail", "dark"), ("crim", "cloth"), ("ember", "eye"), ("silver", "iron"), ("night", "robe")):
        M[a] = M[b]
    M["dleather"] = M["leather"]


def soldat(o, main=(22, -20, 113), coude=(27.5, 4.5, 121), fem=False):
    """Squelette de reference, coudes plies : les deux poings devant soi."""
    rig("Manny")
    for s, q in SIDES:
        J["lowerarm_" + q] = np.array(coude, float) * (s, 1, 1)
        J["hand_" + q] = np.array(main, float) * (s, 1, 1)
    JAMBES.clear()
    PARTIES.clear()
    return Corps(o, fem)


def partie(o, n, num):
    """Les pieces ajoutees depuis n suivent un bras, la tete ou le vent."""
    PARTIES.update({q.name: num for q in o[n:]})


def entraine(q, P, gros):
    """Numero et poids d'une piece qui n'est pas une jambe. P : sommets a taille humaine, face a -Y ; gros : nuage de points des armes."""
    if q.name in PARTIES:
        num = PARTIES[q.name]
        return num, (np.clip((150 - P[:, 2]) / 100, 0, 1) if num == 4 else 1.0)
    c = P.mean(0)
    if np.ptp(P, axis=0).max() < 40:                          # petit detail (fleche, chaine) : il suit l'arme ou l'ecu qu'il touche
        d = {k: float(np.linalg.norm(G - c, axis=1).min()) for k, G in gros.items()}
        k = min(d, key=d.get) if d else 0
        if d and d[k] < 6.5:
            return k, 1.0
    num, w = np.zeros(len(P)), np.zeros(len(P))
    for s, cote, n in ((-1, "r", 1), (1, "l", 2)):
        S, E, M_ = (np.array(J[b + "_" + cote], float) for b in ("upperarm", "lowerarm", "hand"))
        def proche(A, B_):
            t = np.clip(((P - A) @ (B_ - A)) / ((B_ - A) @ (B_ - A)), 0, 1)
            return t, np.linalg.norm(P - A - t[:, None] * (B_ - A), axis=1)
        t, d1 = proche(S, E)
        _, d2 = proche(E, M_)
        haut = sstep(.10, .75, t) * (d1 < 13) * sstep(13, 17, P[:, 0] * s)
        bas = (d2 < 9.5) * sstep(15, 19, np.maximum(P[:, 0] * s, 15 + 4 * (P[:, 1] < -15)))
        k = np.maximum(haut, bas)
        num, w = np.where(k > w, n, num), np.maximum(w, k)
    return num, w


def jambes_(o, n):
    """Retient les pieces ajoutees depuis n : elles marchent."""
    JAMBES.update(q.name for q in o[n:])


def poing(mat, c, s, lames=None, e=1.0, rx=0.0):
    v = Vol((-9, -8, -9), (15, 9, 10), .30)
    G, L = v.new(), v.new()
    G.add(limb([(13, 3.0, 0), (6.5, 3.2, 0)], [3.9, 4.0]))
    G.add(ell((3.6, 2.7, -.3), (4.9, 3.0, 5.0)), 1.5)
    for z, q in ((3.3, 1.0), (.95, 1.06), (-1.5, 1.0), (-3.8, .86)):
        N = [np.array(p) * (q, q, 1) + (0, 0, z) for p in ((-.2, 3.9, 0), (-5.0, 2.8, 0), (-5.0, -2.1, 0), (-1.2, -3.7, 0))]
        for a, b, r0, r1 in zip(N, N[1:], (1.55, 1.42, 1.25), (1.42, 1.25, 1.0)):
            G.add(limb([a, b], [r0 * q, r1 * q], 2), .22)
        L.add(ell(tuple((N[0] + N[1]) / 2 + (-.2, .8, 0)), (2.2 * q, 1.1, 1.3), rot(0, 0, 14)), .1)
        L.add(ell(tuple(N[1] * .5 + N[2] * .5 + (-.7, 0, 0)), (1.1, 1.9 * q, 1.25)), .15)
    G.add(limb([(7.2, 1.6, 2.8), (4.4, -1.6, 4.8), (.6, -4.0, 4.4), (-2.4, -4.3, 3.2)], [1.9, 1.65, 1.4, 1.05]), .5)
    P = [G.mesh(G.D, M[mat], 1500)] + ([L.mesh(L.D, M[lames], 900)] if lames else [])
    o = join(P, "poing")
    place(o, (0, 0, 0), (rx, 0, 90), (e, e, e))
    if s > 0:
        setV(o, getV(o) * (-1, 1, 1))
        o.data.flip_normals()
    setV(o, getV(o) + np.asarray(c, float))
    return o


def heaume(mat, trim, cimier=None, cornes=0, bas=154.0, casse=False):
    """Casque ferme : fente lumineuse, ouies, arete centrale, bandeau riveté."""
    v = Vol((-18, -22, 148), (18, 24, 202), .42)
    X, Y, Z = v.X, v.Y, v.Z
    F = v.new()
    F.add(ell((0, .4, 173.5), (10.6, 12.2, 12.6)))
    F.add(ell((0, -2.4, 163.5), (8.8, 10.2, 10.0)), 3)
    F.add(limb([(0, -12.8, 180), (0, -15.0, 168), (0, -13.0, 156)], [.9, 1.4, 1.0]), 2.6)
    F.add(limb([(0, 5, 160), (0, 9, 152)], [9.5, 10.5]), 3)
    C = F.D
    R = B(v, bas + 1.6 * np.cos(np.arctan2(X, -Y) * 2) - Z)
    fz = Z - 169.4 - .16 * np.abs(X)
    fente = B(v, np.maximum(np.maximum(np.abs(fz) - 1.25, np.abs(X) - 8.6), Y + 4))
    ouies = B(v, np.maximum(np.maximum(np.abs(np.mod(X, 2.6) - 1.3) - .48, np.abs(Z - 160.5 + .2 * np.abs(X)) - 3.0), np.maximum(np.abs(X) - 5.4, Y + 4)))
    P = smax(smax(plate(C, -1.4, .7, R, .4), -fente, .3), -ouies, .2).astype(np.float32)
    o = [v.mesh(P, M[mat], 7000), filet(v, C, .7, R + .4, .75, trim, 1300), filet(v, C, .8, Z - 177.0 - .02 * Y, .85, trim, 1500), filet(v, C, .7, fente - .7, .5, trim, 1300, Y + 5),
         H.blob((0, -.5, 168), (8.8, 10.4, 13), "void", sub=3), filet(v, C, .9, X, .75, trim, 900, np.maximum(np.maximum(-Y - 40, 172.5 - Z), Y - 13))]
    for s in (1, -1):
        o.append(H.blob((s * 3.9, -11.2, 170.0), (2.7, 1.3, 1.05), "eye", (0, s * -9, s * 18), 3))
        o.append(place(lathe([(.01, 0), (2.6, 0), (2.6, .8), (1.2, 1.5), (.01, 1.5)], 14, M[trim]), (s * 10.5, 0, 173.5), (0, 90 * s, 0)))
        if cornes:
            L = [(s * 9.5, -1, 178), (s * (15 + cornes * .3), -1, 180.5), (s * (17 + cornes * .55), -4, 187 + cornes * .3), (s * (14.5 + cornes * .5), -7.5, 192 + cornes * .7)]
            if casse and s < 0:                              # corne cassee net
                o.append(horn([L[0], tuple((np.array(L[0]) + L[1]) / 2), tuple(np.array(L[1]) * .7 + np.array(L[2]) * .3)], 3.4 + cornes * .08, 2.4 + cornes * .05, "bone", 12, 9))
            else:
                o.append(horn(L, 3.4 + cornes * .08, .15, "bone", 22, 9))
            o.append(H.limb([(s * 8.6, -1, 177.6), (s * 11.8, -1, 179.6)], [4.0 + cornes * .08, 3.8 + cornes * .08], trim, 12, 5))
    if cimier:
        an = np.arctan2(Z - 166, -Y)
        h = 8.6 * sstep(-1.0, 1.0, np.sin(np.clip(an - .55, 0, 2.5) / 2.5 * PI) * 2 - .6) - 1.6 * np.abs(np.sin(an * 11))
        P = smax(smax(C - B(v, h), .2 - C, .2), B(v, np.maximum(np.abs(X) - 1.15, 172 - Z)), .4).astype(np.float32)
        o.append(v.mesh(P, M[cimier], 2600))
        o.append(v.mesh(smax(plate(C, .2, 1.9, B(v, np.maximum(np.abs(X) - 1.9, 174 - Z)), .3), B(v, np.where((an > .5) & (an < 3.0), -9, 9)), .2).astype(np.float32), M[trim], 900))
    return o


def fini(o, nm, e, large, cible, res=1024, hanche=92, dist=420, tete=1.10, base=None):
    """Allegement, taille du jeu, demi-tour face a +X, poids de marche."""
    n = sum(sum(len(p.vertices) - 2 for p in q.data.polygons) for q in o)
    gros = {}
    for q in o:
        if PARTIES.get(q.name, 9) < 3:
            gros.setdefault(PARTIES[q.name], []).append(getV(q))
    gros = {k: np.concatenate(v) for k, v in gros.items()}
    for q in o:
        t = sum(len(p.vertices) - 2 for p in q.data.polygons)
        if t > 260 and n > cible:
            apply_mod(q, "DECIMATE", ratio=min(1, cible / n))
        P = getV(q)
        num, suit = entraine(q, P, gros)
        w = sstep(150, 160, P[:, 2])[:, None]
        P = P + (P - (0, 0, 152)) * (tete - 1) * w
        P = P * (e * large, e * large, e)
        leg = q.name in JAMBES
        x = P[:, 0].copy()
        setV(q, np.stack([-P[:, 1], x, P[:, 2]], 1))
        if leg:
            anim(q, 1.0 if x.mean() > 0 else 0.0, hanche * e)
        else:
            piece(q, num, suit)
    log("pivots", nm, {k: [round(float(v), 1) for v in (-J[k][1] * e * large, -J[k][0] * e * large, J[k][2] * e)] for k in ("upperarm_r", "upperarm_l", "hand_r")}, "hanche", round(hanche * e, 1))
    log(nm, n, "->", sum(sum(len(p.vertices) - 2 for p in q.data.polygons) for q in o), "triangles")
    U.done(o, nm, res, dist, 60)


def masse(c):
    o = [H.limb([(0, 0, -20), (0, 0, 40)], [1.5, 1.7], "wood", 10, 16), tube([(0, 0, -26), (0, 0, -22), (0, 0, -18)], [.5, 2.6, 2.0], 6, M["iron"], smooth=False)]
    zz = np.linspace(-14, 9, 40)
    o.append(tube(np.stack([0 * zz, 0 * zz, zz], 1), 1.9 + .3 * np.abs(np.sin(zz * 1.1)), 10, M["leather"]))
    o += [H.band(2.0, 27, 3.2, 1.0, "gold", seg=14), H.blob((0, 0, 43), (4.2, 4.2, 8.5), "iron", sub=3), tube([(0, 0, 49), (0, 0, 54), (0, 0, 61)], [2.6, 1.8, .1], 4, M["iron"], smooth=False)]
    for k in range(7):                                      # ailettes
        a = k * 2 * PI / 7
        V = [(2, 0, 33), (8.4, 0, 38), (9.6, 0, 44), (6.4, 0, 50.5), (2, 0, 52)]
        q = mesh("ailette", V, [(0, 1, 2, 3, 4)], M["iron"], False)
        apply_mod(q, "SOLIDIFY", thickness=1.5, offset=0)
        o.append(place(q, (0, 0, 0), (0, 0, math.degrees(a))))
    return [place(q, c, (26, -40, 0), 1.22) for q in o]


def ecu(c, rz):
    """Ecu a pointe, face d'equipe, cadre de fer, tete de belier en laiton."""
    v = Vol((-20, -9, -28), (20, 9, 22), .45)
    X, Y, Z = v.X, v.Y, v.Z
    w = np.where(Z > -2, 15.5 - .010 * np.maximum(Z, 0) ** 2, 15.5 * (1 - (np.clip(-Z - 2, 0, 26) / 25) ** 1.7))
    top = 17.5 - 2.6 * np.exp(-(X / 4.5) ** 2) + .012 * X ** 2
    R = np.maximum(np.abs(X) - w, Z - top)
    S = B(v, -(Y - .020 * X ** 2 + .006 * Z ** 2) + .8 * np.exp(-(X / 1.4) ** 2))
    o = [v.mesh(plate(S, -.9, .8, B(v, R), .4).astype(np.float32), M["cloth"], 2200), v.mesh(plate(S, -1.2, 1.5, B(v, np.abs(R + .8) - 1.5), .4).astype(np.float32), M["iron"], 2600), filet(v, S, 1.4, R + 2.8, .5, "gold", 1500), filet(v, S, 1.0, X, .9, "iron", 800, R + 2), filet(v, S, 1.0, Z - 3, .9, "iron", 800, R + 2)]
    o.append(H.blob((0, -2.6, 3), (5.2, 3.0, 5.2), "iron", sub=3))
    o.append(tube([(0, -4, 3), (0, -7, 3), (0, -10.5, 3)], [2.4, 1.6, .1], 5, M["gold"], smooth=False))
    for k in range(6):
        a = k * PI / 3
        o.append(H.blob((math.cos(a) * 4.4, -3.9, 3 + math.sin(a) * 4.4), (.8, .7, .8), "gold", sub=1))
    for s in (1, -1):
        for zz in (12, -6):
            o.append(H.blob((s * 13.4, -.2 + .02 * 180, zz), (1.1, 1.1, 1.1), "gold", sub=2))
    return [place(q, c, (0, 0, rz)) for q in o]


def cuirasse(k, mat, trim, lames="dark"):
    v, C = k.vt, k.T
    X, Y, Z = v.X, v.Y, v.Z
    em = -v.full(mir(ell((24.5, 2.0, 140), (8.4, 12, 14))))
    bas = 116.0 - 5.0 * np.exp(-(X / 6) ** 2)
    R = smax(em, B(v, np.maximum(Z - 146 + 5 * np.exp(-(X / 7) ** 2), bas - Z)), 1.0)
    F = (C - 1.2 * np.exp(-(X / 2.4) ** 2) * (Y < 0)).astype(np.float32)
    k.tronc(plaque(v, F, .4, 2.4, R, mat, 5200))
    k.tronc(filet(v, F, 2.3, R + .3, .70, trim, 2600))
    off = .6 + 1.3 * saw((119 - Z) / 5.2 + .25 * np.abs(np.cos(np.arctan2(X, -Y) * 4)))
    k.tronc(plaque(v, (C - off).astype(np.float32), -1.4, 0, np.maximum(Z - 118, 100 - Z), lames, 4200))


def melee():
    reset()
    matieres()
    o = []
    k = soldat(o)
    k.base("robe", "robe", "robe", .7)
    JAMBES.update(q.name for q in o[-2:])
    n = len(o)
    bottes(k, "leather", "gold", 40, sangles=(12, 24), genou="iron", plat="iron", talon=0)
    jambes_(o, n)
    cuirasse(k, "iron", "gold")
    o.append(skirt([(13.4, 101), (15.4, 95), (18.5, 86), (22.5, 72), (26, 58)], 8, .12, "cloth", "gold", .86, seed=1, tear=9, rows=1, gap=.7, m=80, n=20))
    o.append(skirt([(12.4, 101), (14.4, 95), (17, 86), (20, 70), (23, 52)], 8, .10, "robe", None, .86, seed=3, tear=9, gap=.3, m=72, n=18))
    o.append(panel("cloth", "gold", -15.0, 118, 50, 6.2, 8.4, 3.5, 1, 7))
    ceinture(k, 99, 2.7, "leather", None, 2.4, 0, 3.0)
    brassard(k, "iron", "gold", None, sangles=())
    epauliere(k, ((6.0, (10.5, 11.5, 10.6), 4.5, 12.5, "iron"), (.6, (12.4, 13.4, 12.0), -40, 6.0, "tmetal")), "gold", cotes="l", dents=2, feston=1.2, double=False)
    o += heaume("iron", "gold", "cloth", 4, casse=True)
    m = np.array(J["hand_l"])
    n = len(o)
    o += [poing("leather", m * (-1, 1, 1), -1, "iron")] + masse(tuple(m * (-1, 1, 1)))
    partie(o, n, 1)
    n = len(o)
    o += [poing("leather", m, 1)] + ecu(tuple(m + (4, -8, 1)), 24)
    partie(o, n, 2)
    vecu.sbire_melee(o)
    fini(o, "SM_MinionMelee", .625, 1.20, 30000)


def mage():
    reset()
    matieres()
    o = []
    k = soldat(o, (13, -23, 118), (25, -1, 119), True)
    k.base("robe", "robe", "robe", .6)
    JAMBES.update(q.name for q in o[-2:])
    n = len(o)
    bottes(k, "leather", "gold", 30, sangles=(12,), talon=0)
    jambes_(o, n)
    o.append(skirt([(12.6, 101), (15, 94), (19, 80), (24, 52), (30, 16)], 10, .12, "robe", "gold", .92, seed=2, tear=8, rows=1, m=96, n=28))
    o.append(skirt([(13.4, 102), (16, 94), (20.5, 80), (25, 58), (28, 40)], 9, .12, "cloth", "gold", .92, seed=5, tear=10, rows=1, gap=1.2, m=88, n=22))
    o.append(panel("cloth", "gold", -14.0, 116, 30, 4.8, 7.4, 13, 2, 6))
    ceinture(k, 100, 2.6, "leather", "gold", 1.6, 0, 2.8)
    o += [sacoche((13.5, -9, 93), (0, 0, 46), "leather", "gold"), sacoche((-14.5, -8, 92), (0, 0, -50), "leather", "gold")]
    bv = k.vb
    t, r, dx, dy = seg(bv, k.b, k.c)
    an = np.arctan2(dy, dx)
    F = B(bv, r - np.interp(t, [-.45, 0, .5, 1.05], [5.2, 6.0, 8.0, 11.0]) * (1 + .06 * np.sin(an * 6)))
    R = np.maximum(-.45 - t, t - .92 - .05 * np.cos(an * 2)) * 28
    k.membre(plaque(bv, F, -.6, .5, R, "robe", 3200))
    k.membre(filet(bv, F, 0, R + .3, .85, "gold", 1800, .4 - t))
    capuchon(o, "cloth", "gold", "robe", 1.7, (8.6, 9.8, 12.0), 166.6, 1.4, 1.05)
    o.append(H.blob((0, -.5, 168), (9.5, 10.4, 12), "void", sub=3))
    for s in (1, -1):
        o.append(H.blob((s * 4.0, -9.9, 169.8), (2.5, 1.3, 1.15), "eye", (0, s * -12, s * 18), 3))
        o.append(tag(horn([(s * 5, -11.0, 153), (s * 11, -11.5, 151), (s * 16, -7, 149)], 1.5, .4, "gold", 12, 8), "chest"))
    o.append(tag(tdm((0, -14.0, 151), 2.6, 3.4, "eye", 1.8), "chest"))
    # Masque de laiton a bec
    v = Vol((-9, -20, 154), (9, 0, 172), .36)
    w = v.new()
    w.add(ell((0, -4.5, 163.5), (6.6, 6.2, 5.6)))
    w.add(limb([(0, -8.5, 165.4), (0, -13.5, 163.4), (0, -16.6, 158.5)], [2.6, 1.6, .2]), 2.2)
    o.append(v.mesh(smax(w.D, B(v, v.Z - 167.0 + .05 * v.X ** 2), .3).astype(np.float32), M["gold"], 1600))
    m = np.array(J["hand_l"])
    n = len(o)
    o.append(poing("leather", m, 1, rx=0))
    partie(o, n, 2)
    n = len(o)
    o.append(poing("leather", m * (-1, 1, 1), -1))
    # Baton tenu a droite, cristal dans une griffe
    X, Y = -13, -23
    S = [H.limb([(X, Y, 4), (X + .8, Y, 60), (X - .8, Y, 120), (X, Y, 176)], [1.6, 1.8, 1.8, 2.4], "wood", 10, 34, .6)]
    for z in (60, 104, 134, 172):
        S.append(place(H.band(2.2, z, 3.2, 1.0, "gold", seg=14), (X, Y, 0)))
    for q in range(4):
        a = q * PI / 2 + .6
        c, s = math.cos(a), math.sin(a)
        S.append(horn([(X + c * 2, Y + s * 2, 172), (X + c * 9.5, Y + s * 9.5, 178), (X + c * 10, Y + s * 10, 190), (X + c * 4.5, Y + s * 4.5, 200)], 2.0, .15, "gold", 20, 8))
    g = C5.cristal((X, Y, 180), 5.0, 17, (0, 0, 20), 6, "eye")
    o += S + [g]
    partie(o, n, 1)
    vecu.sbire_mage(o)
    fini(o, "SM_MinionCaster", .635, 1.14, 28000)


def artilleur():
    """Servant du canon : casque, tablier de cuir, bras tendus vers la culasse."""
    o = []
    k = soldat(o, (13, -26, 122), (25, -4, 122))
    k.base("robe", "robe", "robe", .7)
    for q in o[-2:]:
        bpy.data.objects.remove(q)
    del o[-2:]
    cuirasse(k, "leather", "gold", "robe")
    epauliere(k, ((.6, (12.0, 13.0, 11.6), -40, 6.0, "tmetal"),), "gold", dents=2, feston=1.2, double=False)
    o.append(skirt([(13.4, 101), (15.4, 95), (18.5, 86), (22, 72)], 8, .10, "cloth", "gold", .86, seed=1, tear=5, rows=1, m=64, n=12))
    o += heaume("iron", "gold", None, 0)
    m = np.array(J["hand_l"])
    o += [poing("leather", m * (-1, 1, 1), -1), poing("leather", m, 1)]
    L = []
    for q in o:
        if sum(len(p.vertices) - 2 for p in q.data.polygons) > 260:
            apply_mod(q, "DECIMATE", ratio=.28)
        P = getV(q) * .50
        setV(q, np.stack([-P[:, 1] - 44, P[:, 0] * 1.15, P[:, 2] - 1], 1))
        for a in list(q.data.color_attributes):
            q.data.color_attributes.remove(a)
    vecu.sbire_canon(L)
    for q in L:
        for a in list(q.data.color_attributes):
            q.data.color_attributes.remove(a)
    return o + L


def siege():
    U.ARTILLEUR = artilleur
    vrai = U.mats
    fait = []

    def mats_():
        if not fait:                                        # matieres() rappelle U.mats
            fait.append(1)
            U.mats = vrai
            matieres()
    U.mats = mats_
    U.siege()


def colosse():
    """Grand chevalier de siege : armure complete, epaules enormes, marteau a deux tetes."""
    reset()
    matieres()
    M["horn"] = M["bone"]
    o = []
    soldat(o, (25, -22, 112), (31, 4, 121))
    k = K.jambes
    n = len(o)
    k(o)
    jambes_(o, n)
    JAMBES.difference_update(q.name for q in o[n:] if TAGS[int(get_col(q, "skin")[0, 0])] == "skirt")
    K.torse(o)
    K.epaule(o)
    K.bras(o)
    o += heaume("iron", "gold", "cloth", 14, casse=True)
    o += [panel("cloth", "gold", -18.6, 98, 36, 8.6, 11.5, 3.5, 1, 7), panel("cloth", "gold", 15.6, 97, 40, 11, 14, 5, 2, 7)]
    n = len(o)
    o.append(cape("cloth", "gold", 150, 52, 21, 32, 15, 36, 14, 3.0, 12, 1, (1, 1, 0), 24, 41))
    partie(o, n, 4)
    m = np.array(J["hand_l"])
    n = len(o)
    o.append(poing("dark", m, 1, "iron", 1.15))
    partie(o, n, 2)
    n = len(o)
    o.append(poing("dark", m * (-1, 1, 1), -1, "iron", 1.15))
    A = [H.limb([(0, 0, -56), (0, 0, 66)], [2.2, 2.5], "wood", 10, 24), tube([(0, 0, -66), (0, 0, -60), (0, 0, -54)], [.4, 3.6, 2.8], 6, M["iron"], smooth=False)]
    zz = np.linspace(-20, 14, 60)
    A.append(tube(np.stack([0 * zz, 0 * zz, zz], 1), 2.6 + .35 * np.abs(np.sin(zz * .9)), 10, M["leather"]))
    v = Vol((-13, -28, 46), (13, 28, 88), .55)
    w = v.new()
    w.add(box((0, 0, 66), (8.5, 21, 11), 1.6))
    w.sub(mir(box((9.5, 0, 66), (2.0, 13, 6.5), .8)), .5)
    for s in (1, -1):
        w.add(limb([(0, s * 17, 66), (0, s * 25, 66)], [11.5, 13.0], None, ((1, 0, 0), .85)), 2)
    A.append(v.mesh(w.D, M["iron"], 5200))
    for y in (-12.5, 12.5):
        A.append(v.mesh(plate(w.D, -.2, 1.2, B(v, np.abs(v.Y - y) - 2.0), .3).astype(np.float32), M["gold"], 1300))
    for s in (1, -1):
        A += [H.blob((s * 7.6, 0, 66), (1.8, 8.5, 4.2), "eye", sub=3), H.blob((0, s * 27, 66), (6.5, 3.0, 7.5), "eye", sub=3), horn([(0, s * 7, 76), (0, s * 10, 84), (0, s * 7, 93)], 3.0, .2, "gold", 14, 7)]
    o += [place(q, tuple(m * (-1, 1, 1)), (14, -4, 0)) for q in A]
    partie(o, n, 1)
    vecu.sbire_super(o)
    fini(o, "SM_MinionSuper", .74, 1.16, 52000, 2048, 92, 560, 1.06)


# ------------------------------------------------------------------ La statue-tour
def gardien():
    """Veilleur de pierre : robe a plis casses, cuirasse, ailes repliees, masque de corbeau, trident et cristal."""
    reset()
    D.mats()
    M["void"] = paint("ombre", (.004, .004, .008), (.008, .008, .014), (.014, .013, .022), .05, .9, edge=.2, ao=6)
    for a, b in (("robe", "sd"), ("leather", "bronze"), ("dleather", "iron"), ("dsteel", "iron"), ("steel", "st")):
        M[a] = M[b]
    c = dict(moss=.12, bump_scale=.5, cavity=.95)
    M["ps"] = paint("statue", (.060, .060, .090), (.180, .178, .230), (.380, .370, .420), .05, .82, tint=.5, edge=1.8, bump=.5, ao=11, **c)
    M["pn"] = paint("statue_sombre", (.026, .027, .048), (.080, .080, .122), (.190, .185, .240), .05, .8, tint=.5, edge=1.8, bump=.5, ao=11, **c)
    H.DECHIRE = .7
    o = []
    k = soldat(o, (23, -23, 114), (29, 3, 121))
    k.base("pn", "pn", "pn", 1.3)
    for q in o[-2:]:
        bpy.data.objects.remove(q)
    del o[-2:]
    # Robe de pierre : trois nappes de plis
    o.append(skirt([(13.2, 101), (16, 94), (20, 78), (26, 44), (36, 4)], 11, .16, "ps", "bronze", .92, seed=2, rows=1, m=200, n=54))
    o.append(skirt([(14.2, 102), (17.4, 94), (22, 78), (28.5, 50), (35, 22)], 9, .15, "pn", "bronze", .92, seed=5, rows=1, gap=1.5, tear=8, m=170, n=40))
    o.append(skirt([(15.0, 103), (18.6, 94), (23, 82), (27, 66)], 8, .13, "ps", "bronze", .92, seed=8, rows=1, gap=1.9, tear=10, m=140, n=24))
    v, C = k.vt, k.T
    X, Y, Z = v.X, v.Y, v.Z
    em = -v.full(mir(ell((24.5, 2.0, 140), (8.4, 12, 14))))
    R = smax(em, B(v, np.maximum(Z - 146 + 5 * np.exp(-(X / 7) ** 2), 112 - 7.0 * np.exp(-(X / 6) ** 2) - Z)), 1.0)
    F = (C - 1.6 * np.exp(-(X / 2.2) ** 2) * (Y < 0)).astype(np.float32)
    k.tronc(plaque(v, F, .4, 2.8, R, "ps", 9000))
    k.tronc(filet(v, F, 2.7, R + .3, .80, "bronze", 3600))
    k.tronc(filet(v, F, 2.8, R + 3.2, .50, "bronze", 3000))
    for q in volutes(v, F, [(spirale(6.6, 130, 4.0, 200, -1.35), 1.4), ([(1.0, 114), (3.4, 119), (3.0, 125), (6.6, 134.2), (10.2, 134)], 1.3)], 2.8, "bronze", .55):
        k.tronc(q)
    off = .6 + 1.4 * saw((116 - Z) / 5.2 + .25 * np.abs(np.cos(np.arctan2(X, -Y) * 4)))
    k.tronc(plaque(v, (C - off).astype(np.float32), -1.4, 0, np.maximum(Z - 115, 100 - Z), "pn", 6000))
    ceinture(k, 100, 3.0, "iron", "bronze", 2.6, 0, 3.4)
    g = gemme((0, -15.2, 127), 3.2, 4.6)
    o += [g, H.blob((0, -13.6, 126.8), (4.4, 1.8, 5.6), "bronze", sub=3)]
    # Pan central aux couleurs de l'equipe
    o.append(panel("cloth", "bronze", -16.6, 98, 12, 6.4, 9.6, 20, 1, 6))
    brassard(k, "ps", "bronze", None, sangles=())
    epauliere(k, ((9.6, (11.0, 12.0, 11.4), 8.0, 16.5, "ps"), (4.8, (12.6, 13.6, 12.8), 2.8, 12.0, "pn"), (.0, (14.4, 15.4, 14.0), -40, 6.4, "ps")), "bronze", dents=3, feston=2.0)
    capuchon(o, "ps", "bronze", "void", 1.6, (8.6, 9.8, 12.2), 167.0, 1.2, 1.0)
    # Masque de corbeau : front, orbites, long bec courbe
    w = Vol((-11, -34, 150), (11, 2, 184), .36)
    f = w.new()
    f.add(ell((0, -3.6, 168.5), (8.0, 7.6, 10.0)))
    f.add(limb([(0, -8, 170), (0, -16, 168.6), (0, -23.5, 162.5), (0, -26.5, 154)], [4.4, 3.4, 2.1, .25], None, ((1, 0, 0), .72)), 3)
    f.add(mir(limb([(1.5, -11.4, 173.4), (5.0, -9.4, 175.4), (8.2, -4.0, 176.8)], [1.0, 1.3, .6])), 1.0)
    f.sub(mir(ell((4.3, -11.0, 171.0), (2.3, 2.6, 1.7))), .6)
    f.sub(limb([(0, -12, 163.8), (0, -19, 162.2), (0, -25, 155.4)], [.8, .55, .2], None, ((1, 0, 0), 3.0)), .3)
    o.append(w.mesh(f.D, M["bronze"], 6000))
    for s in (1, -1):
        o.append(H.blob((s * 4.2, -9.9, 171.0), (1.9, 1.5, 1.35), "glow", sub=3))
        for i, (x, l, r_) in enumerate(((7.4, 34, 3.4), (9.2, 22, 2.5), (10.0, 13, 1.9))):       # couronne de cornes
            C_ = [(s * x, 1 + i * 4, 178 - i * 2.4), (s * (x + 7 + i * 2), 2 + i * 5, 183 - i * 3), (s * (x + 9 + i * 4), 6 + i * 6, 183 + l * .5 - i * 3), (s * (x + 4 + i * 4), 9 + i * 7, 180 + l)]
            o.append(horn(C_[:3] if s < 0 and i == 0 else C_, r_, 2.2 if s < 0 and i == 0 else .2, "iron", 30, 9))
            o.append(H.limb([(s * (x - 1), 1 + i * 4, 177.6 - i * 2.4), (s * (x + 2.2), 1.4 + i * 4.2, 180 - i * 2.6)], [r_ + .8, r_ + .7], "bronze", 14, 5))
    # Ailes repliees : trois rangs de plumes en manteau
    for s in (-1, 1):
        for row, (n, L, l, rr, zz, a0, da) in enumerate(((7, 104, 10.5, 27, 134, 92, 13), (6, 74, 10.2, 31, 146, 74, 16), (5, 46, 9.4, 33, 154, 64, 19))):
            for i in range(n):
                if s == 1 and (row, i) in ((0, 1), (0, 2), (0, 5), (1, 1), (1, 4), (2, 3)):       # l'aile gauche a perdu des plumes
                    continue
                an = math.radians(a0 + i * da) * s
                q = D.feather(L * (.55 if s == 1 and (row, i) in ((0, 3), (1, 2)) else 1) * (1 - .05 * i), l, 7 * row + i, "ps" if row != 1 else "pn")
                P = getV(q)
                P[:, 0] -= .45 * np.abs(np.sin(P[:, 1] * 1.4 + P[:, 2] * .55)) * (np.abs(P[:, 1]) > .8)      # barbes gravees
                setV(q, P)
                o.append(place(q, (math.sin(an) * rr, -math.cos(an) * rr * .92 + 2, zz - i * 2.2 * (row == 0)), (0, -10 - 4 * row, math.degrees(an) - 90)))
                if row == 2:
                    o.append(H.blob((math.sin(an) * rr * .98, -math.cos(an) * rr * .90 + 2, zz - 2), (2.2, 2.2, 2.6), "bronze", sub=2))
    m = np.array(J["hand_l"])
    o += [poing("iron", m * (-1, 1, 1), -1, "bronze", 1.15), poing("iron", m, 1, "bronze", 1.15)]
    # Trident a droite
    X, Y = -23, -23
    o.append(H.limb([(X, Y, -2), (X, Y, 90), (X, Y, 182)], [2.2, 2.3, 2.7], "iron", 14, 30))
    for z in (14, 60, 96, 130, 176):
        o.append(place(H.band(2.8, z, 5, 1.5, "bronze", seg=18), (X, Y, 0)))
    for i in range(4):
        a = i * PI / 2 + .5
        c_, s_ = math.cos(a), math.sin(a)
        o.append(horn([(X + c_ * 2.6, Y + s_ * 2.6, 178), (X + c_ * 13, Y + s_ * 13, 186), (X + c_ * 15.5, Y + s_ * 15.5, 201), (X + c_ * 9, Y + s_ * 9, 217)], 3.3, .2, "bronze", 30, 9))
    o.append(gemme((X, Y, 197), 4.6, 12))
    # Epee a gauche, pointe en bas
    X, Y = 23, -23
    L = [(5.2, 96), (6.4, 92), (5.4, 60), (4.8, 26), (.2, 2)]
    V, Fa = [], []
    for w_, z in L:
        V += [(X - 1.3, Y, z), (X - .8, Y - w_ * .7, z), (X, Y - w_, z), (X + .8, Y - w_ * .7, z), (X + 1.3, Y, z), (X + .8, Y + w_ * .7, z), (X, Y + w_, z), (X - .8, Y + w_ * .7, z)]
    for i in range(len(L) - 1):
        Fa += [(i * 8 + (q + 1) % 8, i * 8 + q, i * 8 + 8 + q, i * 8 + 8 + (q + 1) % 8) for q in range(8)]
    Fa += [tuple(range(8)), tuple(range(8 * len(L) - 8, 8 * len(L)))[::-1]]
    o += [mesh("lame", V, Fa, M["iron"], False), H.limb([(X, Y, 96), (X, Y, 128)], [1.9, 2.0], "iron", 12, 12), H.limb([(X, Y - 17, 104), (X, Y - 8, 97.5), (X, Y, 97), (X, Y + 8, 97.5), (X, Y + 17, 104)], [.4, 2.0, 2.8, 2.0, .4], "bronze", 12, 26), H.blob((X, Y, 130), (3.2, 3.2, 3.8), "bronze", sub=3), gemme((X, Y - 3.2, 97), 1.6, 2.2)]
    # Mise a l'echelle, face a +X, sur le puits
    e = 1.62
    for q in o:
        n = len(q.data.polygons)
        if n > 900:
            apply_mod(q, "DECIMATE", ratio=.6)
        P = getV(q) * (e * 1.06, e * 1.06, e)
        setV(q, np.stack([-P[:, 1], P[:, 0], P[:, 2] + 17], 1))
        for a in list(q.data.color_attributes):
            if a.name not in ("tint",):
                q.data.color_attributes.remove(a)
    import histoires as Hi
    lierre = [Hi.lierre([(-60, 60, 10), (-34, 30, 70), (10, 52, 130), (44, 30, 190), (30, -10, 240)], 7, 61, "root", 70, 8), Hi.lierre([(60, 50, 10), (50, 20, 60), (30, -44, 120), (-4, -54, 180), (-30, -40, 226)], 5.5, 63, "root", 70, 7)]
    o = D.puits(o + lierre)
    g = np.random.default_rng(14)
    haut = lambda x, y: max(float(getV(q)[:, 2][np.hypot(getV(q)[:, 0] - x, getV(q)[:, 1] - y) < 9].max(initial=-9)) for q in o)
    Hi.Q["wax"] = paint("cire_os", (.180, .140, .095), (.390, .320, .225), (.620, .540, .400), .06, .55, edge=.8, cavity=.7, ao=6, bump=.3, bump_scale=.6)
    for i in range(17):                                      # bougies et cranes deposes devant
        a = g.normal(0, .55)
        x, y = math.cos(a) * g.uniform(104, 122), math.sin(a) * g.uniform(104, 122)
        o += Hi.bougie((x, y, min(haut(x, y), 40) - 1), g.uniform(2.8, 4.6), g.uniform(8, 26), i)
    Hi.Q["bone"] = Hi.Q["wax"]
    for a, s_ in ((.42, 1.0), (-.36, 1.1)):
        x, y = math.cos(a) * 112, math.sin(a) * 112
        o.append(Hi.crane((x, y, min(haut(x, y), 40) + 8), s_, (0, 0, 90 + math.degrees(a))))
    o += [D.disc(92, 16, M["void"], 48), lathe([(80, 17), (81, 21), (87, 21), (88, 17)], 64, M["glow"], cap=False)]
    D.finish(o, "SM_Turret", 2048, -14, (0, 0, 190), 1150, az=-32, el=35)


def gemme(c, r, h):
    """Pierre taillee aux couleurs de l'equipe."""
    q = lathe([(.01, -h * .7), (r * .95, -h * .12), (r, h * .10), (.01, h)], 6, M["gem"], smooth=False)
    apply_mod(q, "BEVEL", width=r * .10, segments=1, limit_method="ANGLE")
    return place(q, tuple(c), (0, 0, 15))


if __name__ == "__main__":
    for what in sys.argv[sys.argv.index("--") + 1:]:
        globals()[what]()
    log("FINI")
