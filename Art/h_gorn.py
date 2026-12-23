"""Gorn, le Gardien de Granit : rhinoceros humanoide, tailleur de pierre des Carrieres de Grom (voir CONCEPTS.md).

Lancer : blender -b --factory-startup -P Art/h_gorn.py -- croquis3 | champion3
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from heros4 import *

brancher(sys.modules[__name__])

CUIR_, CLAIR, FONCE, ROSE = A3(.215, .195, .190), A3(.400, .365, .325), A3(.088, .078, .088), A3(.360, .190, .165)
TC = A3(0, -9.0, 163.0)                                                       # centre de la tete, basse et en avant


def cuir_epais(o, clair=1.0):
    """Peau de rhinoceros : gris chaud, plis sombres, poussiere de pierre sur le dessus."""
    N = getN(o)
    g = np.random.default_rng(2)
    a = g.uniform(-.35, .35, (5, 3))

    def f(p):
        t = sum(np.sin(p @ q + i) for i, q in enumerate(a)) / 5
        c = melange(np.tile(CUIR_ * clair, (len(p), 1)), FONCE, .5 - .9 * t)
        c = melange(c, CLAIR, sstep(.35, .95, N[:, 2]) * .75)
        return melange(c, ROSE * .55, sstep(-.35, -.95, N[:, 2]) * .45)
    return pelage(o, f)


def tete_rhino():
    """Tete longue et basse, grande corne ebrechee cerclee de fer, petits yeux doux."""
    e = lambda x, y, z: tuple(TC + (x, y, z))
    v = Vol(TC + (-19, -31, -20), TC + (19, 22, 20), .36)
    w = v.new()
    w.add(ell(e(0, 4, 2), (11.5, 13.5, 11.5)))
    w.add(limb([e(0, 0, .5), e(0, -10, -3.0), e(0, -19.5, -6.5)], [10.5, 8.4, 7.4]), 4)
    w.add(ell(e(0, -22.0, -5.0), (7.4, 5.8, 6.8)), 3)                              # bosse de la corne
    w.add(limb([e(0, 2, -8), e(0, -9, -12.0), e(0, -18.5, -13.4)], [8.4, 6.6, 4.6]), 1.6)
    w.add(mir(ell(e(8.0, -2.0, -3.5), (5.0, 7.0, 6.2))), 2.5)                     # joues
    w.add(mir(limb([e(3.0, -11.5, 4.0), e(8.0, -8.0, 6.0), e(11.0, -1.0, 6.4)], [2.0, 2.7, 1.6])), 1.4)          # arcades lourdes
    w.add(ell(e(0, -9.0, 7.0), (4.6, 4.6, 3.6)), 2)                               # base de la petite corne
    w.sub(mir(ell(e(8.2, -11.0, 2.0), (2.4, 3.0, 2.0))), 1.0)
    w.sub(mir(limb([e(0, -27.5, -11.8), e(4.5, -22.0, -11.9), e(8.0, -13.0, -11.4), e(10.0, -7.5, -9.2)], [.55, .60, .55, .2])), .6)     # bouche
    w.add(limb([e(-3.5, -24.5, -10.2), e(0, -26.6, -11.4), e(3.5, -24.5, -10.2)], [2.4, 2.9, 2.4]), 1.0)                                   # levre pointue
    w.sub(mir(limb([e(4.6, -26.5, -6.0), e(6.0, -24.0, -5.0), e(6.6, -22.0, -6.2)], [.5, 1.35, .4])), .5)
    for i, y in enumerate((8.0, 12.0)):                                             # plis du cou
        w.sub(limb([e(-14, y, -9), e(-9, y - 1, 10), e(0, y - .5, 14), e(9, y - 1, 10), e(14, y, -9)], [.75] * 5), 1.3)
    for z, y0 in ((1.6, -14.5), (-.6, -16.5)):                                      # rides du museau
        w.sub(limb([e(-7, y0 + 3, z - 2.0), e(0, y0, z + 1.2), e(7, y0 + 3, z - 2.0)], [.35, .5, .35]), .7)
    o = v.mesh(w.D, M["crin"], 14000)
    tailler(o, 3.0, .85, 15, 4, lambda P: sstep(4.4, 2.8, np.hypot(np.abs(P[:, 0]) - 8, P[:, 2] - TC[2] - 2)) * (P[:, 1] < TC[1] - 6))
    cuir_epais(o, 1.15)
    T = [net(o, 20)]
    for s in (1, -1):
        T += oeil_bete(e(s * 7.7, -9.6, 1.9), (s * .60, -.80, .05), 2.3, "iris", .70, .34, paup=(16, -30, -8, CUIR_ * .9))
        T.append(meche4([e(s * 4.4, -13.6, 4.6), e(s * 8.0, -11.8, 6.4), e(s * 12.0, -6.0, 6.6), e(s * 14.5, -2.0, 4.8)], 1.5, FONCE * .7, CLAIR * .8, 9, (.5, 1, 1, .8, .03), dehors=(s * .4, -.6, .8), ep=.5))      # sourcils broussailleux
        for i in range(4):
            T.append(meche4([e(s * (8.0 + i), -10.5 + 2.2 * i, 6.6), e(s * (9.6 + 1.1 * i), -11.2 + 2.0 * i, 7.4 - .2 * i), e(s * (12.0 + 1.2 * i), -9.8 + 2.2 * i, 6.2 - .6 * i)], 1.0, FONCE, CLAIR, 6, (.7, 1, .6, .02), dehors=(s * .3, -.4, .9)))
        d, h = unit(A3(s * .75, .30, .62)), unit(A3(s * .10, -.95, .05))            # oreilles en cornet
        B_ = TC + (s * 9.0, 6.5, 8.0)
        h = unit(h - d * (h @ d))
        x_ = np.cross(d, h)

        def f(u, w_, s=s):
            x = u * 2 - 1
            W = 4.6 * np.interp(w_, [0, .2, .55, .85, 1], [.55, .95, 1, .55, .05])
            p = B_ + d * (13.5 * w_)[..., None] + x_ * (x * W)[..., None] - h * (W * .75 * (1 - x * x))[..., None]
            return p[..., 0], p[..., 1], p[..., 2]
        q = coque(grille(f, 12, 11), "crin", None, tuple(B_ + h * 40), .8, .4, .1, .1, 0, 9, 11, False, (0, 0, 0, 0), True, doublure="pavillon", angle=26)
        T.append(cuir_epais(q))
    # Barbe de lichen et de poils gris, trois tresses cerclees
    r = np.random.default_rng(5)
    for i in range(15):
        a = (i - 7) / 7
        p = TC + (a * 8.0, -17.5 + 9 * abs(a) ** 1.5, -15.5 + 3.5 * a * a)
        T.append(meche4([p + (0, 1, 2), p + (a * .8, -1.4, -2.5), p + (a * 1.2, -.8, -7.5 - 3 * r.random()), p + (a * .8 + r.uniform(-.8, .8), .4, -12.5 - 5 * r.random() * (1 - abs(a)))], 1.9 * r.uniform(.85, 1.2), FONCE * 1.4, CLAIR * r.uniform(.9, 1.4), 9, (.7, 1, .95, .6, .03), dehors=(a, -1, 0), ep=.5))
    # Grande corne : os use, strie, pointe reparee au fer
    C = spline([e(0, -22.5, -.5), e(0, -27.5, 7.0), e(0, -28.5, 17.0), e(0, -25.0, 28.5)], 30)
    R = np.interp(np.linspace(0, 1, 30), [0, .10, .35, .7, 1], [6.6, 5.6, 4.1, 2.4, .12]) * (1 + .035 * np.sin(np.linspace(0, 1, 30) * 60))
    q = tube(C, R, 12, M["corne"])
    tailler(q, 2.6, .7, 16, 3)
    T.append(q)
    for k0, k1, e_ in ((5, 8, .75), (13, 15, .65)):
        T.append(net(tube(C[k0:k1 + 1], R[k0:k1 + 1] + e_, 12, M["fer"]), 24))
        for i in range(6):
            a = i * TAU / 6 + .3
            c_ = (C[k0] + C[k1]) / 2 + A3(math.cos(a), math.sin(a) * .9, math.sin(a) * .25) * (R[k0] + e_)
            T.append(net(H.blob(tuple(c_), (.62,) * 3, "fer", sub=1), 20))
    T.append(net(pointe([C[9] + (3.6, -1.2, 0), C[12] + (3.4, -1.6, 0), C[17] + (2.6, -1.4, 0)], .55, .05, "lueur", 8, 5), 10))    # fente ou perce la braise de la carriere
    C2 = spline([e(0, -9.5, 8.5), e(0, -12.0, 13.0), e(0, -11.5, 18.0)], 12)
    q = tube(C2, np.interp(np.linspace(0, 1, 12), [0, .5, 1], [3.6, 2.4, .1]), 9, M["corne"])
    T.append(tailler(q, 2.0, .7, 16, 4))
    # Anneau de carrier dans l'oreille gauche, casque de cuir repousse en arriere
    a = np.linspace(0, TAU, 15)
    p = TC + (15.5, 7.5, 14.5)
    T.append(net(tube(p + np.stack([np.cos(a) * 1.9, 0 * a, np.sin(a) * 1.9 - 1.8], 1), .42, 6, M["laiton"]), 25))
    T = [tag(q, "head") for q in T]
    v.D = w.D
    log("tete")
    return v, T


def bloc(L, t, o, seed=1, n=12, faces=3000, h=.55, f=(.86, .97), mat="granit", mousse=0):
    """Eclat de granit taille a plans francs."""
    v, D, q = masse(L, mat, h, seed, n, faces, f, .5)
    set_col(q, "tint", np.full(len(q.data.vertices), .5 + np.random.default_rng(seed).uniform(-.3, .3), np.float32))
    tailler(q, 4.2, .8, 14, seed)
    o.append(tag(q, t))
    return v, D


def chaine(P, r, t, o, mat="fer", ep=.62):
    """Vrais maillons alternes le long d'un trajet."""
    P = spline(np.asarray(P, float), 200)
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    n = max(2, int(L[-1] / (r * 1.9)))
    for i in range(n):
        s = (i + .5) / n * L[-1]
        c = np.array([np.interp(s, L, P[:, k]) for k in range(3)])
        k = int(np.clip(np.searchsorted(L, s), 1, 198))
        d = unit(P[k + 1] - P[k - 1])
        u = unit(np.cross(d, (.2, 1, .3)))
        w = np.cross(d, u)
        u = u if i % 2 else w
        a = np.linspace(0, TAU, 11)
        Q = c + d * (np.cos(a) * r * 1.35)[:, None] + u * (np.sin(a) * r * .80)[:, None]
        q = net(tube(Q, r * ep * .5, 5, M[mat]), 22)
        o.append(tag(q, t) if t else q)
    return o


def champion3():
    reset()
    rig("Manny")
    mats3(tablier=((.200, .095, .042), dict(rough=.55, edge=1.7, scale=.07, ao=6, bump=.1, cavity=.9)), toile=((.235, .200, .145), dict(soie=1)), ocre=((.420, .175, .030), dict(soie=1)), pavillon=((.300, .150, .140), dict(soie=1)), corne=((.360, .290, .200), dict(rough=.45, lo=.45, hi=1.6, edge=1.6, scale=.10, ao=5, bump=.1, cavity=.9)),
          laiton=((.360, .200, .055), dict(rough=.34, metal=1.0, edge=1.9, scale=.05, ao=5, bump=.05, cavity=.9)), lameg=((.30, .32, .37), dict(rough=.26, metal=1.0, edge=2.2)), lueur=((1.0, .34, .05), dict(glow=1)), iris=((.55, .34, .10), dict(soie=1)), eclat=((1.0, 1.0, 1.0), dict(glow=1)), lichen=((.150, .190, .050), dict(soie=1)))
    mk("fer", (.070, .066, .072), .42, .92, lo=.45, hi=2.2, edge=2.1, scale=.05, ao=5, bump=.08, cavity=.9, genre=None)
    M["granit"] = paint("granit", (.070, .072, .088), (.190, .190, .205), (.380, .370, .355), .045, .82, moss=.30, edge=1.9, bump=.40, bump_scale=.25, tint=.35, cavity=.95, ao=9, genre=None)
    M["granit"].diffuse_color, M["fer"].diffuse_color, M["corne"].diffuse_color = (.30, .30, .33, 1), (.14, .13, .14, 1), (.52, .43, .31, 1)
    brode("ocre", "asanoha", 9.0, (.62, .36, .10), (2.6, 14), .0, .8, 4.0)
    bd.PLANS.clear()
    bd.PLANS.update(tablier=7.0, toile=6.5, ocre=6.5)
    o = []
    k = Chair(o, "homme", {"pelvis": 1.34, "spine": 1.48, "chest": 1.42, "neck": 1.85, "clav": 1.45, "upper": 1.62, "fore": 1.60, "mi": 1.55, "hand": 1.34, "thigh": 1.36, "shin": 1.42, "foot": 1.30, "toes": 1.30}, poing=False)
    # Le torse a besoin de plus de place que le volume standard
    tv = Vol((-44, -36, 76), (44, 32, 166), .6)
    D = niveau(k.P, k.F, tv.lo, tv.n, tv.h, 12)
    d = unit(k.b - k.a)
    D = smax(D, -tv.full(mir(limb([k.a + d * 9.0, k.b, k.c], [13.0, 13.0, 13.0], 3))), 1.0).astype(np.float32)
    D = smin(D, tv.full(ell((0, -3.0, 112), (25.5, 21.0, 21))), 7).astype(np.float32)            # bon gros ventre
    D = smin(D, tv.full(ell((0, 5.0, 141), (28.0, 17.0, 17))), 6).astype(np.float32)             # bosse des epaules
    k.vt, k.T = tv, D
    v, T = tete_rhino()
    # Tronc et cou en cuir epais, plis de carapace
    w = tv.new()
    w.D = D.copy()
    w.add(limb([(0, 3, 146), (0, 0, 156), (0, -5, 163)], [15.5, 13.5, 11.5]), 5)
    for z, y, r_ in ((133, -16, .9), (127.5, -19, .7)):
        w.sub(limb([(-26, 2, z + 9), (-15, y, z + 2), (0, y - 3, z - 1), (15, y, z + 2), (26, 2, z + 9)], [r_] * 5), 1.6)
    for z in (150, 141):
        w.sub(limb([(-22, 10, z - 8), (-10, 20, z), (0, 22, z + 1), (10, 20, z), (22, 10, z - 8)], [.8] * 5), 1.5)
    k.T = w.D
    q = tv.mesh(np.where(B(tv, tv.Z) > 92, w.D, 9).astype(np.float32), M["crin"], 11000)
    tailler(q, 5.0, .85, 14, 2)
    o.append(tag(cuir_epais(q), "auto"))
    bras_ = k.peau(BRAS + AVANT, None, "crin", nom="bras")
    apply_mod(bras_, "DECIMATE", ratio=.5)
    tailler(bras_, 4.0, .85, 14, 3)
    o.append(tag(cuir_epais(bras_), "auto"))
    for c_, t in ((1, "hand_l"), (-1, "hand_r")):
        q = k.peau(MAIN, lambda p, c_=c_: p[:, 0] * c_ > 0, "crin", nom="main")
        apply_mod(q, "DECIMATE", ratio=.5)
        o.append(tag(cuir_epais(tailler(q, 2.4, .7, 16, 5), 1.05), t))
        for d_ in ("index", "middle", "ring", "pinky", "thumb"):                   # ongles de corne
            a, b = np.array(j(d_ + "_02", 1), float), np.array(j(d_ + "_03", 1), float)
            e_ = unit(b - a)
            q = net(H.blob(tuple(b + e_ * 2.6), (1.25, 1.25, 1.25), "corne", sub=2), 20)
            setV(q, (getV(q)) * (c_, 1, 1))
            if c_ < 0:
                q.data.flip_normals()
            o.append(tag(q, t))
    # Granit qui gagne la peau : epaule et bras gauches, eclats sur le dos
    S = k.a
    bloc([_eb(S + (3, 1, 5), (15.5, 15.5, 12.5)), _eb(S + (10, 0, -3), (11, 13.5, 10))], "pad_l", o, 51, 15, 4500, f=(.80, .95))
    bloc([_eb(S + (-4, 3, 13), (9.5, 10, 8.5))], "pad_l", o, 52, 11, 2000, f=(.80, .95))
    bloc([_eb(S + (5, -4, 17), (5.5, 6, 7.5))], "pad_l", o, 55, 9, 900, f=(.78, .95))
    m_ = (k.a + k.b) / 2
    bloc([_lb([k.a + d * 11, k.b - d * 2], [11.5, 10.6])], "upperarm_l", o, 53, 12, 2600, f=(.84, .96))
    for i, (x, y, z, r_) in enumerate(((3, 21, 148, 6.5), (-9, 19, 143, 5.0), (11, 20.5, 138, 5.5), (0, 20, 134, 4.2), (-16, 14, 150, 4.6))):
        bloc([_eb((x, y, z), (r_, r_ * .8, r_ * 1.25))], "chest", o, 60 + i, 9, 700, f=(.76, .94))
    for P, r_ in (([S + (16, -9, 9), S + (17, -11, 2), S + (13, -13, -4)], .75), ([S + (4, -13, 14), S + (8, -14.5, 7), S + (7, -15.0, 1)], .7), ([m_ + (8, -9, 4), m_ + (9.5, -9.5, -4), m_ + (8, -9, -10)], .6)):
        Q = spline(P, 9) + np.array([(0, 1.7 * (-1) ** q_ * (0 < q_ < 8), .5 * (-1) ** q_) for q_ in range(9)])
        o.append(tag(net(tube(Q, [.05, r_, r_ * 1.3, r_, r_ * 1.2, r_, r_ * .8, r_ * .5, .05], 5, M["lueur"]), 0), "pad_l"))
        for q_ in (2, 5):
            e_ = Q[q_] + (Q[q_] - Q[q_ + 1]) * (-1.1, 2.2, .3)
            o.append(tag(net(tube([Q[q_], (Q[q_] + e_) / 2 + (0, 0, .8), e_], [r_, r_ * .7, .04], 5, M["lueur"]), 0), "pad_l"))
    for i in range(5):                                                             # touffes de lichen
        a = i * 1.3
        q = net(H.blob(tuple(S + (math.cos(a) * 7 + 2, math.sin(a) * 7 + 2, 15.5 - 1.6 * (i % 2))), (3.4, 3.2, 1.7), "lichen", sub=2), 14)
        o.append(tag(q, "pad_l"))
    # Bloc de pierre taille, sangle a l'avant-bras gauche : son bouclier
    b, c = k.b, k.c
    d2, f2, l2 = repere(b, c)
    ext = unit(A3(.78, -.10, .55) - d2 * (A3(.78, -.10, .55) @ d2))
    cot = np.cross(d2, ext)
    m2 = b + (c - b) * .52 + ext * 13.5
    q = poutre([m2 - d2 * 19, m2 + d2 * 19], [16.5, 15.0], [7.0, 7.6], "granit", tuple(ext), 9, 16, 9, 20)
    set_col(q, "tint", np.full(len(q.data.vertices), .55, np.float32))
    r = np.random.default_rng(8)
    P = getV(q)
    for _ in range(9):                                                             # coins ebreches
        n_ = unit(r.normal(size=3))
        h_ = ((P - m2) @ n_).max() * r.uniform(.84, .95)
        P = P - n_ * np.maximum((P - m2) @ n_ - h_, 0)[:, None]
    setV(q, P)
    o.append(tag(tailler(q, 5.0, .7, 14, 3), "lowerarm_l"))
    p0 = m2 + ext * 7.6                                                            # marque de tailleur : un soleil et un compas
    for i in range(8):
        a = i * TAU / 8
        e_ = d2 * math.cos(a) + cot * math.sin(a)
        o.append(tag(net(tube([p0 + e_ * 4.6, p0 + e_ * (8.4 if i % 2 else 6.8)], [.8, .35], 4, M["lueur"]), 0), "lowerarm_l"))
    a = np.linspace(0, TAU, 17)
    o.append(tag(net(tube(p0 + d2 * np.cos(a)[:, None] * 3.2 + cot * np.sin(a)[:, None] * 3.2, .62, 5, M["lueur"]), 0), "lowerarm_l"))
    for t_ in (-12.5, 12.5):                                                       # cerclages de fer
        Q = [m2 + d2 * t_ + cot * x * 16.6 + ext * y * 7.9 for x, y in ((-1, -1), (-1, 1), (1, 1), (1, -1), (-1, -1))]
        for a, b_ in zip(Q[:3], Q[1:4]):
            o.append(tag(poutre([a, b_], [1.7], [.75], "fer", tuple(unit(np.cross(d2, b_ - a))), 5, 8, 3, 22), "lowerarm_l"))
        for x in (-.78, 0, .78):
            o += [tag(q, "lowerarm_l") for q in rivets([m2 + d2 * t_ + cot * x * 16.0 + ext * 8.5], [ext], 1.15, "laiton")]
    for t_ in (.30, .74):
        k.membre(fourreau(b, c, (t_ - .07, t_ + .07), ([0, 1], [11.6, 10.8]), "tablier", "laiton", 0, 0, 5, 30, .9, .5, (1, 1), nv=3), "lowerarm_l", "l")
    # Bras droit : manche retroussee, bandes, bracelet de force
    k.membre(fourreau(k.a + d * 17, k.a - d * 1.5, (0, 1), ([0, .2, .5, 1], [13.6, 14.6, 14.6, 15.4]), "toile", None, 5, .7, 16, 40, 1.0, .8, (0, 0), fronce=((.10, .10, 40, .9), (.3, .1, 34, .8)), dos=True, nv=12), "auto", "r")
    k.membre(fourreau(b, c, (.38, .92), ([.38, .45, .9, .92], [11.8, 12.0, 10.0, 9.6]), "tablier", "laiton", 0, 0, 10, 36, 1.0, .9, (1, 1), nv=8), "lowerarm_l", "r")
    for t_ in (.50, .65, .80):
        k.membre(fourreau(b, c, (t_ - .03, t_ + .03), ([0, 1], [13.2, 11.4]), "cuir", None, 0, 0, 4, 32, .7, .4, (0, 0), nv=3), "lowerarm_l", "r")
        p = b + (c - b) * t_ + unit(A3(.62, -.75, .2)) * 12.6
        k.membre(net(H.blob(tuple(p), (1.3, 1.3, 1.3), "laiton", sub=2), 22), "lowerarm_l", "r")
    # Tablier de cuir, bretelle croisee, foulard ocre
    n, m = 18, 44
    w_, u = np.linspace(0, 1, n)[:, None], np.linspace(-1, 1, m)[None]
    zt = 138.0 - 3.0 * np.abs(u) ** 2
    Z = zt + (97 - zt) * w_
    G = enroule(tv, k.T, (0, -1, 70), (0, -1, 170), u * (.62 + .55 * sstep(.25, .75, w_)), (Z - 70) / 100, 1.0, 40, 1.8)
    o.append(tag(coque(G, "tablier", "cuir", (0, -1, 118), .9, 1.1, .3, .2, -.5, 40, 18, False, (1, 0, 1, 1), fil=(.8, .35), angle=22), "belly"))
    ch = dechire(16, 5, (.3, 3.5), 2)
    f = lambda u, w: ((u * 2 - 1) * (19.5 + 3.5 * w), -20.5 - 5.0 * w ** 1.1 + .035 * ((u * 2 - 1) * 20) ** 2 + 1.1 * pli(u * 13 + 1) * w, 98 - (56 + ch(u)) * w)
    o.append(pan(f, "tablier", "cuir", 20, 26, .8, 1.1, (0, 30, 70), "skirt", .25, (0, 1, 1, 1), "toile", (.8, .35), 24, 18))
    for s in (1, -1):                                                              # bretelles
        P = tv.onto(k.T, [(s * 9.5, 0, z) for z in (137, 141, 145, 148.5)], (0, -1, 0), 1.6)
        P = np.concatenate([P, [(s * 11.5, 0, 158.5), (s * 11, 12, 155), (s * 8, 24.0, 145), (s * 3, 24.5, 132), (-s * 4, 21.5, 116), (-s * 9, 18.5, 97)]])
        o.append(ruban(P, 2.6, "cuir", "laiton", (1, 0, 0), "auto", 0, .7, .45, 44, dehors=(0, 0, 130)))
        o += [tag(q, "chest") for q in boucle4(P[0] + (0, -1.2, 1.0), (0, -1, .1), (1, 0, 0), 3.4, 2.8, "laiton", .5)]
    for i, (z, rx, e_) in enumerate(((150.5, 16.5, 3.6), (146.0, 18.0, 3.2))):
        a = np.linspace(0, TAU, 44, endpoint=False)[None]
        c_ = np.linspace(0, TAU, 11)[:, None]
        f_ = 1 + .15 * pli(a * 6 + c_ + i) + .10 * np.sin(a * 3 + i)
        X = np.stack([np.sin(a) * (rx + np.cos(c_) * e_ * f_), -1.0 - np.cos(a) * (rx * 1.06 + np.cos(c_) * e_ * f_), z - 6.0 * np.cos(a) + np.sin(c_) * e_ * f_], 2)
        o.append(tag(coque(X[::-1], "ocre", None, (0, -1, z), .3, .3, .1, .1, 0, 44, 10, True, (0, 0, 0, 0)), "neck"))
    f = lambda u, w: (-9 + (u * 2 - 1) * (3.0 + 4.5 * w) - 3.0 * w, -23.0 - 3.0 * np.sin(w * 2.4) + 1.0 * pli(u * 8 + 2 * w), 141 - 25 * w - 5 * u * w)
    o.append(pan(f, "ocre", None, 14, 12, .5, .6, (0, 20, 130), "chest", .15, (0, 0, 0, 0), None, None, 12, 14))
    # Ceinture d'outils : corde, burins, maillet, sacoche a cailloux
    TH = np.linspace(-PI, PI, 60, endpoint=False)
    R_ = enroule(tv, k.T, (0, -1, 80), (0, -1, 120), TH[None], np.full((1, 60), .46), 2.6, 40, 1, True)[0]
    R_ = np.concatenate([R_, R_[:1]])
    o += [tag(q, "pelvis") for q in corde(R_, 2.3, "corde", n=90, brins=3)]
    G = enroule(tv, k.T, (0, -1, 80), (0, -1, 120), TH[None], (np.linspace(95.5, 90.0, 5)[:, None] - 80) / 40, 1.5, 40, 1, True)
    o.append(tag(coque(G, "cuir", "laiton", (0, -1, 93), 1.0, .5, .2, .14, -.4, 60, 4, True, (1, 1, 0, 0)), "pelvis"))
    for i, x in enumerate((-20.5, -16.5, -12.0)):                                   # burins et ciseaux
        y = -14.5 - 5.5 * (i / 2)
        o += [tag(q, "pelvis") for q in (poutre([(x, y - 3, 100 + i * 1.5), (x - .3, y - 3.4, 86)], [1.15], [.95], "fer", (0, 1, 0), 3, 8, 3, 22), poutre([(x, y - 3, 105 + i * 1.5), (x, y - 3, 100 + i * 1.5)], [1.7, 1.4], [1.7, 1.4], "bois", (0, 1, 0), 2.6, 9, 3, 22), poutre([(x, y - 2.6, 96), (x, y - 2.8, 90)], [2.2], [1.6], "tablier", (0, 1, 0), 4, 10, 3, 22))]
    for q in (poutre([(0, 0, -5.5), (0, 0, 5.5)], [6.0, 5.4], [3.8, 3.4], "tablier", (0, 1, 0), 3.4, 14, 5, 20), poutre([(0, -.5, 1.0), (0, -.5, 6.2)], [6.3], [4.3], "cuir", (0, 1, 0), 3.4, 14, 3, 20)):
        o.append(tag(place(tailler(q, 3.4, .6), (21.0, -11.5, 86.5), (0, 0, 52)), "pelvis"))
    for i, (x, y, r_) in enumerate(((19.5, -13.0, 2.3), (22.5, -10.5, 2.0), (21.0, -14.5, 1.6))):     # ses jolis cailloux
        o.append(tag(net(H.blob((x, y, 94.0 + .4 * i), (r_, r_, r_ * .9), ("lichen", "ocre", "corne")[i], sub=1), 10), "pelvis"))
    # Pantalon de toile, genoux renforces, gros brodequins cercles
    a, b, c = k.h, k.g, k.p
    k.membre(fourreau(b + (.6, 0, -16), a + (1.6, 0, 3), (0, 1), ([0, .10, .24, .60, 1], [10.6, 11.6, 11.6, 13.0, 13.8]), "toile", None, 5, .9, 28, 52, fronce=((.06, .07, 44, 1.2), (.38, .10, 34, 1.0), (.84, .10, 30, .9)), seed=3, nv=26))
    k.membre(tailler(H.blob(tuple(b + (.4, -9.0, 1.0)), (9.2, 6.0, 9.6), "tablier", sub=3), 5.0, 1.0), "calf_l")
    k.membre(tailler(H.blob(tuple(b + (.4, -11.8, 1.5)), (5.8, 5.0, 6.2), "granit", sub=3), 4.0, 1.0), "calf_l")
    k.membre(fourreau(c + (0, 1, 3), b + (0, 0, -12), (0, 1), ([0, .2, .8, 1], [11.0, 11.4, 12.6, 13.6]), "cuir", "laiton", 3, .4, 16, 44, 1.0, .9, (0, 1), dos=True, nv=14), "calf_l")
    vj = Vol((-4, -36, -.6), (34, 22, 30), .5)
    w = vj.new()
    w.add(limb([(c[0], c[1] + 5.0, 6.5), (c[0] + .6, -7.0, 8.0), (k.e[0] + .4, k.e[1] - 2, 6.6), (k.e[0] + .6, -23.5, 5.0)], [7.4, 8.0, 8.4, 6.0]), 1.5)
    w.add(limb([c + (0, 1, 12), c + (0, 1, 0)], [9.6, 8.8]), 3)
    w.D = facettes(vj, smax(w.D, B(vj, vj.Z - 14.5 + .55 * np.maximum(-(vj.Y + 4), 0)), 2.0), 12, 4, (.84, .97), .6)      # bout carre de soulier de carriere
    q = vj.mesh(smax(w.D, B(vj, .4 - vj.Z), .5).astype(np.float32), M["cuir"], 2600)
    k.membre(tailler(q, 4.0, .8, 16, 2), "foot_l")
    k.membre(tailler(vj.mesh(plate(w.D, -.2, 1.7, B(vj, np.maximum(vj.Z - 3.6, .02 - vj.Z)), .4).astype(np.float32), M["bois"], 1200), 4.0, .6), "foot_l")
    k.membre(tailler(vj.mesh(plate(w.D, .3, 1.5, B(vj, np.maximum(vj.Y + 20.5 - .5 * vj.Z, 2.6 - vj.Z)), .4).astype(np.float32), M["fer"], 1400), 3.6, .7), "foot_l")
    for z_ in (13, 20, 28):
        T_ = (z_ - c[2]) / (b[2] - c[2])
        k.membre(fourreau(c, b, (T_ - .03, T_ + .03), ([0, 1], [13.2, 13.2]), "tablier", None, 0, 0, 4, 32, .8, .4, (0, 0), nv=3), "calf_l")
        k.membre(net(H.blob((c[0] + .6, c[1] - 14.0, z_), (1.7, 1.0, 1.9), "laiton", sub=2), 22), "calf_l")
    import armes
    o += [to_hand(q, -1) for q in armes.croc_de_grue()]
    log("corps")
    return o, T


def _eb(c, r):
    c, r = np.asarray(c, float), np.asarray(r, float)
    return (ell(tuple(c), tuple(r)), 2.0, c - r, c + r)


def _lb(P, r):
    P = np.asarray(P, float)
    return (limb([tuple(p) for p in P], r), 2.0, P.min(0) - max(r), P.max(0) + max(r))


if __name__ == "__main__":
    principal(globals())
