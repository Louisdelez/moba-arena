"""Pepin, le Chapardeur : raton laveur de Cindrefer, blouson trop grand, sac de billes et lance-pierre de cuivre (voir CHAMPIONS_60.md, 50).

Lancer : pool.ps1 'h_pepin:croquis50' | 'h_pepin:champion50' | 'h_pepin:arme50'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from lot50 import *
from h_tibalt import montre

brancher(sys.modules[__name__])
_coque = bd._coque

BLEU = (.12, .45, 1.0)
NOIR, GRIS, CENDRE, CLAIR = A3(.024, .021, .028), A3(.190, .180, .192), A3(.440, .420, .430), A3(.960, .915, .840)


# ------------------------------------------------------------------ Matieres
def matieres_():
    matieres()
    acier_("cuivre_l", (.560, .205, .080), rough=.27, lo=.50, hi=1.55)
    acier_("laiton_a", (.560, .300, .090), rough=.28, lo=.55, hi=1.45)
    acier_("bronze", (.150, .082, .046), rough=.38)
    mk("gomme", (.560, .032, .026), .46, 0.0, lo=.55, hi=1.55, edge=1.2, scale=.06, ao=4, bump=.03, cavity=.9, genre=None)
    mk("cuir_f", (.120, .056, .032), .55, 0.0, lo=.6, hi=1.8, edge=1.6, scale=.08, ao=4, bump=.08, cavity=.9, genre=None)
    mk("email", (.760, .700, .600), .42, .0, lo=.85, hi=1.20, edge=1.0, scale=.12, ao=4, bump=.02, cavity=.9, genre=None)
    braise_("bille_a", (.012, .110, 1.0))
    braise_("bille_b", (.035, .240, 1.0))
    braise_("bille_c", (.480, .740, 1.0))
    mk("bille_n", (.012, .040, .180), .12, .15, lo=.6, hi=1.8, edge=1.4, scale=.06, ao=4, bump=.0, cavity=.6, genre=None)
    for n, c in (("cuivre_l", (.70, .30, .13)), ("laiton_a", (.66, .42, .14)), ("bronze", (.24, .14, .09)), ("bille_a", (.10, .38, 1)), ("bille_b", (.30, .62, 1)), ("bille_c", (.85, .95, 1))):
        M[n].diffuse_color = (*c, 1)


# ------------------------------------------------------------------ L'arme
def grande_fronde():
    """Lance-pierre de plombier : fourche de cuivre forge, elastiques de caoutchouc rouge, chargeur a billes, volant de robinet au talon."""
    L = []
    P = lambda *q: A3(*q)
    g = np.random.default_rng(5)
    # Talon : volant de robinet
    c = P(0, 0, -27)
    L.append(net(tube([(0, 0, -16), (0, 0, -31)], [1.5, 1.5], 8, M["bronze"]), 24))
    a = np.linspace(0, TAU, 41)
    L.append(net(tube(c + np.stack([np.cos(a) * 6.4, np.sin(a) * 6.4, 0 * a], 1), 1.15 + .22 * np.cos(a * 5), 8, M["cuivre_l"]), 26))
    for i in range(5):
        b = i * TAU / 5
        d = P(math.cos(b), math.sin(b), 0)
        L.append(net(tube([c + d * 1.2 + (0, 0, .4), c + d * 6.0], [.95, .70], 6, M["bronze"]), 24))
    L.append(tournage(c, [(2.6, -2.4), (2.9, -1.2), (2.9, 1.2), (2.1, 2.2), (2.1, 3.2)], "laiton_a", 6, (0, 0, 1), 14))
    L += [net(H.blob((0, 0, -30.2), (1.7, 1.7, 1.2), "bille_a", sub=3), 0)]
    # Poignee gainee
    poignee(L, -15, 14, 1.95, "cuir_f", "laiton_a", 1.6, .95)
    bagues(L, [(-16.6, 1.5, 3.1), (15.6, 1.6, 3.4)], "laiton_a")
    # Chargeur : deux rails, trois billes
    for s in (1, -1):
        L.append(net(tube([(0, s * 1.6, 16), (0, s * 4.2, 19), (0, s * 4.6, 27), (0, s * 4.2, 35), (0, s * 2.8, 38)], [1.0, 1.15, 1.15, 1.15, 1.0], 8, M["cuivre_l"]), 26))
        L.append(net(tube([(s * 3.5, 0, 18), (s * 4.0, 0, 27), (s * 3.5, 0, 36)], [.45, .5, .45], 6, M["bronze"]), 24))
    for z in (20.6, 27.0, 33.4):
        L += bille_((0, 0, z), 3.05, ("bille_a", "bille_b"), g)
    for z in (17.6, 23.8, 30.2, 36.6):
        L.append(anneau_((0, 0, z), (1, 0, 0), (0, 1, 0), 4.35, .55, "laiton_a", 21, 6))
    # Noeud : corps de vanne, manometre, rochet
    L.append(tailler(poutre([(0, 0, 36.5), (0, 0, 40), (0, 0, 46), (0, 0, 49)], [4.6, 7.4, 7.0, 3.8], [3.4, 3.9, 3.7, 2.8], "corps", (1, 0, 0), 3.4, 14, 8, 20), 3.0, .6))
    for s in (1, -1):
        L += [tournage((s * 3.4, 0, 43.0), [(4.3, 0), (4.5, 1.0), (4.0, 1.7), (3.5, 1.6), (3.3, .9)], "laiton_a", 20, (s, 0, 0), 22), tournage((s * 3.4, 0, 43.0), [(3.4, .9), (0, 1.5)], "bille_b", 18, (s, 0, 0), 0)]
        L.append(net(tube([(s * 5.0, -.6, 42.2), (s * 4.9, 2.0, 44.8)], [.42, .10], 5, M["sombre"]), 0))
        L += roue((s * 3.0, 7.4, 41.0), (1, 0, 0), 3.6, 10, .55, "bronze", .5, 4) + boulons([(s * 3.9, y, z) for y, z in ((-6.0, 41.0), (-5.6, 45.4), (5.6, 46.0))], [(s, 0, 0)] * 3, .85, "laiton_a")
    # La fourche : deux branches forgees, tuyau dedans, epine d'acier dehors
    C = [(0, 3.4, 41), (0, 11.5, 43), (0, 21.0, 52), (0, 26.6, 67), (0, 26.4, 83), (0, 22.4, 99)]
    q = tranche(C, [(0, 2.8), (.25, 4.0), (.55, 5.0), (.8, 4.2), (1, 2.4)], [(0, 2.8), (.3, 3.0), (.7, 2.6), (1, 2.2)], [(0, 2.8), (.4, 2.5), (1, 1.9)],
                [(-1, .45, "cuivre_l"), (-.62, 1.0, "cuivre_l"), (-.10, 1.05, "laiton_a"), (.04, .86, "corps"), (.40, .80, "tranchant"), (1, .06, None)], 44, angle=18)
    L += deux(q)
    S = spline(C, 60)
    T = unit(np.gradient(S, axis=0))
    N = np.cross(T, (1, 0, 0))
    for i, m_ in ((14, "laiton_a"), (30, "bronze"), (45, "laiton_a")):             # colliers boulonnes
        L += deux([anneau_(S[i], (1, 0, 0), N[i], 3.55, .85, m_, 19, 6)] + [net(H.blob(tuple(S[i] + (s * 3.4, 0, 0)), (1.0, 1.1, 1.1), "bronze", sub=2), 20) for s in (1, -1)])
    L += deux([net(tube(S[8:52:3] - N[8:52:3] * 4.0, .95, 8, M["cuivre_l"]), 26)])
    for s in (1, -1):                                                             # rivets du plat
        L += deux([net(H.blob(tuple(S[i] + N[i] * -.9 + (s * 2.35, 0, 0)), (.6, .75, .75), "laiton_a", sub=1), 20) for i in (20, 25, 36, 40, 50)])
    # Tetes : poulie, corne d'acier, ligature de gomme
    t_ = P(0, 21.8, 101.5)
    L += deux(roue(t_, (1, 0, 0), 4.6, 12, 1.0, "bronze", .45, 5) + [tournage(t_ + (s * 1.3, 0, 0), [(3.9, 0), (4.0, .5), (3.2, .9), (0, 1.1)], "laiton_a", 18, (s, 0, 0), 22) for s in (1, -1)] + [x for s in (1, -1) for x in cabochon(tuple(t_ + (s * 2.3, 0, 0)), 1.5, 1.5, "bille_a", None, (s, 0, 0), .7, 12)])
    L += deux(tranche([(0, 24.4, 98), (0, 27.8, 105), (0, 27.0, 113), (0, 23.0, 120)], [(0, 2.4), (.4, 2.3), (1, 0)], [(0, 2.2), (.4, 2.0), (1, 0)], [(0, 1.8), (1, .1)], [(-1, .05, "tranchant"), (-.3, .9, "corps"), (.15, 1.0, "tranchant"), (1, .05, None)], 16, angle=18))
    for z in (88.5, 90.6, 92.7, 94.8):
        i = int(np.argmin(np.abs(S[:, 2] - z)))
        L += deux([anneau_(S[i], (1, 0, 0), unit(N[i] + T[i] * .25), 3.15, 1.05, "gomme", 17, 7)])
    # Elastiques : deux brins par branche, jusqu'au godet de cuir
    for x in (1.7, -1.7):
        K = [(x * .9, 22.0, 105.6), (x, 18.6, 101.0), (x * 1.05, 14.0, 88.0), (x * 1.2, 9.6, 74.0), (x * 1.5, 5.4, 62.5)]
        L += deux([net(tube(spline(K, 20), np.interp(np.linspace(0, 1, 20), [0, .12, .5, .9, 1], [1.35, 1.3, .98, 1.15, 1.4]), 8, M["gomme"]), 28)])
    b = P(0, 0, 60)
    f = lambda u, v: ((v * 2 - 1) * 4.4 * (1 - .30 * np.abs(u * 2 - 1) ** 2), (u * 2 - 1) * 8.2, 60 - 6.6 * np.cos((u * 2 - 1) * 1.45) + 2.0 * (v * 2 - 1) ** 2 + 1.0)
    L.append(net(coque(grille(f, 7, 15), "cuir_f", "laiton_a", (0, 0, 75), .55, .5, .2, .12, -.4, 16, 6, False, (1, 1, 1, 1), True, angle=24), 24))
    L += bille_(b + (0, 0, 1.2), 5.4, ("bille_b",), g, 4)
    L += deux([net(H.blob((0, 6.6, 61.6), (2.4, 1.1, 1.5), "bronze", sub=2), 20)])
    L.append(net(tube([(0, 0, 48), (0, 0, 53.4)], [1.6, 1.0], 8, M["laiton_a"]), 24))
    return L


arme_seule = grande_fronde


# ------------------------------------------------------------------ La tete
def pelage_raton(p):
    x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
    c = np.tile(GRIS, (len(p), 1))
    c = melange(c, CENDRE, sstep(1.0, 4.5, z) * sstep(6, 0, y) * .55)
    dv = sstep(5.0, 1.5, y)                                                      # la face
    bas = sstep(-3.0, -5.5, z)
    c = melange(c, CLAIR * .92, dv * bas)                                        # joues basses et menton
    d = np.min([seg2(x, z, a, b)[0] - w for a, b, w in (((1.0, 3.9), (4.4, 4.4), 1.15), ((4.4, 4.4), (7.6, 2.4), 1.35), ((7.6, 2.4), (9.6, -2.6), 1.5))], 0)
    c = melange(c, CLAIR, dv * sstep(.55, -.35, d))                              # sourcils clairs qui descendent sur les joues
    d = np.min([seg2(x, z, a, b)[0] - w for a, b, w in (((1.6, .9), (4.2, .4), 2.15), ((4.2, .4), (7.0, -2.2), 2.25), ((7.0, -2.2), (9.0, -5.4), 1.5))], 0)
    c = melange(c, NOIR, dv * sstep(.45, -.30, d))                               # le masque
    mus = sstep(-6.6, -8.0, y)                                                   # museau clair, raie noire dessus
    c = melange(c, CLAIR * 1.05, mus * sstep(-1.0, -2.2, z))
    c = melange(c, NOIR * 1.2, sstep(1.25, .55, x) * sstep(-6.6, -2.8, z + .25 * (y + 8)) * sstep(6.8, 4.8, z) * sstep(2, -2, y))
    q = np.stack([p[:, 0], p[:, 1], p[:, 2]], 1)
    d = np.min(np.linalg.norm(q[:, None] - SOURIRE[None], axis=2), 1)
    c = melange(c, NOIR * .8, sstep(.62, .22, d))                                # la fente de la bouche
    return c


SOURIRE = spline([(-3.6, -8.0, -5.5), (-1.6, -11.6, -5.75), (0, -13.4, -5.55), (1.8, -11.8, -5.75), (3.8, -8.8, -5.5), (5.6, -6.2, -4.3), (6.6, -4.9, -2.9)], 60)


def tete_raton():
    """Crane large et bas, museau court et pointu, joues touffues, masque noir ; lunettes d'aviateur sur le front."""
    e = lambda x, y, z: tuple(E0 + (x, y, z))
    v = Vol(E0 + (-14, -21, -16), E0 + (14, 16, 14), .21)
    w = v.new()
    w.add(ell(e(0, 3.4, 1.4), (8.9, 9.0, 7.4)))
    w.add(limb([e(0, -2.0, -1.6), e(0, -7.6, -3.0), e(0, -12.6, -4.0)], [5.9, 3.7, 1.75]), 2.6)
    w.add(limb([e(0, .8, -6.0), e(0, -5.4, -7.2), e(0, -10.6, -6.9)], [5.0, 3.0, 1.55]), 1.0)
    w.add(mir(ell(e(5.6, .8, -3.6), (4.2, 4.4, 4.0))), 2.6)
    w.add(mir(limb([e(1.5, -6.6, 2.5), e(4.2, -6.3, 3.4), e(7.6, -2.0, 2.9)], [.8, 1.25, .8])), 1.1)
    w.sub(mir(ell(e(3.95, -7.2, .75), (2.45, 2.5, 1.85))), .7)
    w.sub(limb([tuple(E0 + q) for q in SOURIRE[::4]], [.10] + [.40] * 12 + [.30, .12]), .30)
    v.nu = w.D
    o = v.mesh(w.D, M["crin"], 9500)
    tailler(o, 1.5, .55, 16, 3, lambda P: sstep(3.2, 1.9, np.hypot(np.abs(P[:, 0]) - 3.95, P[:, 2] - E0[2] - .75)) * (P[:, 1] < E0[1] - 3))
    pelage(o, pelage_raton)
    T = [net(o, 22)]
    T.append(net(H.blob(e(0, -14.0, -3.3), (1.65, 1.25, 1.15), "noir", sub=3), 14))
    for s in (1, -1):
        T.append(net(H.blob(e(s * .75, -14.95, -3.35), (.38, .35, .30), "sombre", sub=2), 0))
        T += oeil_bete(e(s * 3.75, -5.75, .60), (s * .34, -.94, .04), 2.05, "iris", .72, .36, paup=((24, -24, -5) if s > 0 else (13, -27, -8)) + (NOIR * 2.0,))
        T += oreille_(e, s, (s * 6.4, 2.6, 6.4), (s * .42, .10, 1.0), (s * .42, -1, .15), 7.4, 3.9, 1.5, GRIS * .9, CENDRE * 1.15, CLAIR, 3 + s, bout=.80, larg=(.80, 1.0, .98, .74, .22))
        for i in range(4):                                                        # moustaches
            p = E0 + A3(s * 1.9, -11.6 + i * .8, -4.2 - i * .25)
            T.append(net(tube(spline([p, p + (s * 4.4, -.8, .9 - i * .6), p + (s * 9.4, .6, .4 - i * 1.6)], 8), np.linspace(.12, .03, 8), 4, M["croc"]), 0))
    T.append(net(pointe([e(2.7, -10.6, -5.2), e(2.75, -10.9, -6.0), e(2.65, -10.8, -7.0)], .50, .04, "croc", 8, 7), 0))      # une canine depasse du sourire
    c = E0 + A3(9.0, 1.6, 9.4)                                                     # anneau a l'oreille gauche
    T.append(anneau_(c + (.9, -.6, -.2), (0, -1, 0), (0, 0, 1), 1.35, .26, "laiton_a", 17, 5))
    # Lunettes d'aviateur
    C = E0 + A3(0, 2.0, .8)
    f_, x_, w_ = unit(A3(0, -.72, .69)), A3(1, 0, 0), unit(A3(0, .69, .72))

    def crane(dr, off):
        t = np.linspace(20, 3, 200)
        k_ = int(np.argmax(v.at(v.nu, C + dr * t[:, None]) < 0))
        return C + dr * (t[k_] + off)
    a = np.linspace(0, TAU, 60, endpoint=False)
    G = np.array([[crane(unit(f_ * math.cos(q) + x_ * math.sin(q) + w_ * (h_ - .10 * (1 - math.cos(q)))), .55) for q in a] for h_ in (.12, .04, -.04, -.12)])
    T.append(coque(G, "cuirb", None, tuple(C), .6, .3, .1, .1, 0, 48, 3, True, (0, 0, 0, 0), True, angle=24))
    for s in (1, -1):
        n = unit(A3(s * .34, -.76, .60))
        c = crane(unit(f_ + x_ * s * .47 + w_ * .02), .2)
        up = unit(w_ - n * (w_ @ n))
        l = np.cross(up, n)
        th = np.linspace(0, TAU, 29)
        forme = np.array([(math.cos(q) * 3.75 * (1 + .10 * math.sin(q)), math.sin(q) * 3.05 - .25 * math.cos(q) ** 2) for q in th])
        for r_, h_, m_, k_ in ((1.16, .4, "cuirb", 1.0), (1.06, 1.5, "laiton_a", .62), (.98, 2.5, "laiton_a", .46)):
            T.append(net(tube(c + forme[:, :1] * r_ * l + forme[:, 1:] * r_ * up + n * h_, k_, 7, M[m_]), 24))
        V = [c + n * 2.9] + [c + (forme[i, 0] * l + forme[i, 1] * up) * .52 + n * 2.7 for i in range(28)] + [c + (forme[i, 0] * l + forme[i, 1] * up) * .97 + n * 2.1 for i in range(28)]
        q = mesh("verre", V, [(0, 1 + i, 1 + (i + 1) % 28) for i in range(28)] + [(1 + i, 29 + i, 29 + (i + 1) % 28, 1 + (i + 1) % 28) for i in range(28)], M["verre"])
        bpy_normales(q)
        T.append(net(q, 0))
        T.append(net(tube([c + n * 3.0 + l * 1.4 + up * 1.5, c + n * 3.05 + l * .1 + up * 1.9], [.30, .16], 5, M["eclat"]), 0))
        if s < 0:                                                                 # verre fele
            for P_ in (((-.2, .2), (.9, .7), (1.9, .5), (2.9, 1.3)), ((.9, .7), (1.2, 1.7), (1.0, 2.5)), ((-.2, .2), (-1.2, -.4), (-1.6, -1.6)), ((-.2, .2), (.5, -.9), (1.5, -1.5))):
                T.append(net(tube([c + n * 2.95 + l * a_ + up * b_ for a_, b_ in P_], .065, 4, M["eclat"]), 0))
        for i in range(5):
            b = i * TAU / 5 + .5
            T.append(net(H.blob(tuple(c + n * 1.55 + l * math.cos(b) * 4.35 + up * math.sin(b) * 3.65), (.42,) * 3, "bronze", sub=1), 20))
    a_, b_ = [crane(unit(f_ + x_ * s * .12 + w_ * .02), 2.0) for s in (1, -1)]
    T.append(net(tube([a_, (a_ + b_) / 2 + f_ * .3, b_], [.62, .75, .62], 7, M["laiton_a"]), 24))
    # Poils : favoris en eventail, joues, crane, toupet
    r = np.random.default_rng(6)
    K = []
    for s in (1, -1):
        for rg, (dx, l, cc, bb) in enumerate(((0, 6.8, CENDRE, CLAIR), (-.5, 6.0, GRIS, CENDRE), (-1.3, 5.0, CLAIR * .85, CLAIR), (-2.4, 3.8, CLAIR * .8, CLAIR * 1.05))):
            for i in range(17):
                t = (i + .5 * (rg % 2)) / 17
                p = A3(s * (8.2 + dx + 1.0 * math.sin(t * 3)), 1.2 - 1.3 * rg + 2.0 * t, 2.6 - 10.6 * t)
                d = unit(A3(s * (1.0 - .60 * t), .55 - .15 * rg + r.uniform(-.1, .1), -.20 - 1.2 * t + r.uniform(-.15, .15)))
                l_ = l * r.uniform(.7, 1.25)
                K.append(([E0 + p - d * 1.0, E0 + p + d * l_ * .30 + (s * .3, 0, .2), E0 + p + d * l_ * .66 + (s * .4, .2, .2), E0 + p + d * l_ + A3(0, .8, -.5)], .85 * r.uniform(.75, 1.25), cc * r.uniform(.8, 1.15), bb * r.uniform(.85, 1.1), (s, -.6, .25)))
        for i in range(34):                                                       # le masque se fond dans les joues
            t = r.uniform(0, 1)
            p = v.onto(v.nu, [E0 + A3(s * (4.6 + 4.2 * t + r.uniform(-.5, .5)), -22, -.6 - 4.0 * t + r.uniform(-1.5, 1.5))], (0, -1, 0), .05)[0]
            d = unit(A3(s * 1.0, .75, -.45 - .35 * t))
            c = NOIR * r.uniform(1.0, 1.9)
            K.append(([p - d * .5, p + d * .7 + (0, -.22, .05), p + d * 1.7 + (0, -.28, .05), p + d * 2.9], .42 * r.uniform(.8, 1.3), c, c + (GRIS - c) * r.uniform(.2, .9), (s * .5, -1, .2)))
    for i in range(8):
        a0 = 1.36 - i * .30
        for k_ in range(18):
            b = (k_ - 8.5 + .5 * (i % 2) + r.uniform(-.25, .25)) * .175
            n = A3(math.sin(b) * math.cos(a0), math.cos(b) * math.cos(a0), math.sin(a0))
            p = A3(0, 3.4, 1.4) + n * A3(8.7, 8.9, 7.3)
            t_ = unit(A3(n[0] * .5 + r.uniform(-.15, .15), .55, -1.0 - .3 * n[2]) - n * (A3(n[0] * .5, .55, -1.0 - .3 * n[2]) @ n) * .7)
            c, l = GRIS * r.uniform(.65, 1.10), r.uniform(.75, 1.25)
            K.append(([E0 + p - t_ * 1.0, E0 + p + t_ * 1.6 * l + n * .7, E0 + p + t_ * 3.6 * l + n * 1.0, E0 + p + t_ * 6.0 * l + n * 1.05], 1.05 * r.uniform(.8, 1.2), c, c + (CENDRE - c) * r.uniform(.3, 1), n))
    T.append(poils(K))
    for i, (x, l, k_) in enumerate(((-1.6, 5.0, -.5), (-.4, 6.4, -.1), (.9, 5.6, .5), (2.0, 4.0, .9))):       # toupet entre les oreilles
        p = E0 + A3(x, 2.4 + .3 * i, 8.0)
        T.append(meche4([p, p + (k_ * .6, -.6, 1.7), p + (k_ * 1.6, -.4, l * .62), p + (k_ * 2.8, 1.4, l * .86)], 1.0, GRIS * .8, CENDRE * 1.15, 7, (.7, 1, .8, .5, .03), dehors=(k_, -1, .4), ep=.5))
    T = grandit([tag(q, "head") for q in T], E0 + (0, 3.0, -9.0), 1.07)
    log("tete")
    return v, T


# ------------------------------------------------------------------ Les ecussons voles
def dessins():
    x, y, pl = plan2()
    r, a = np.hypot(x, y), np.arctan2(y, x)
    bord = pl(np.abs(r - .90) - .030)
    motif("ec_roue", np.max([pl(np.maximum(r - .60 - .10 * np.clip(np.cos(a * 8) * 4, -1, 1), .30 - r)), pl(r - .13), bord], 0))
    motif("ec_eclair", np.maximum(pl(poly2(x, y, [(.10, .78), (-.42, -.08), (-.06, -.08), (-.22, -.78), (.44, .16), (.06, .16), (.34, .78)])), bord))
    motif("ec_cle", np.max([pl(np.abs(np.hypot(x, y - .42) - .24) - .075), pl(ligne2(x, y, [(0, .18), (0, -.70)], .065)), pl(ligne2(x, y, [(0, -.40), (.24, -.40)], .06)), pl(ligne2(x, y, [(0, -.64), (.30, -.64)], .06)), bord], 0))
    motif("ec_etoile", np.max([pl(poly2(x, y, [(math.sin(i * PI / 5) * (.70 if i % 2 == 0 else .30), math.cos(i * PI / 5) * (.70 if i % 2 == 0 else .30)) for i in range(10)])), bord], 0))
    T_ = [pl(ligne2(x, y, [(0, -.62), (0, -.05), (-.34, .28), (-.38, .62)], .085)), pl(ligne2(x, y, [(0, -.05), (.34, .28), (.38, .62)], .085)), pl(ligne2(x, y, [(-.38, .60), (-.10, .36), (.10, .36), (.38, .60)], .030)), pl(np.hypot(x, y - .40) - .15), bord, pl(np.abs(r - .80) - .015)]
    for i in range(24):
        b = i * TAU / 24
        T_.append(pl(np.hypot(x - math.cos(b) * .855, y - math.sin(b) * .855) - .018))
    motif("ec_fronde", np.max(T_, 0))
    motif("ec_main", np.max([pl(np.hypot((x + .02) / 1.0, (y + .22) / 1.0) - .27)] + [pl(ligne2(x, y, [(-.20 + .13 * i, -.10), (-.26 + .17 * i, .42 - .10 * abs(i - 1.4))], .062)) for i in range(4)] + [pl(ligne2(x, y, [(.20, -.25), (.50, .02)], .07)), bord], 0))


def ecussonne(nom, img, w, h, c):
    embleme(nom, img, (w * .93, h * .94), 1.98 * max(w, h), c)


# ------------------------------------------------------------------ Le champion
def champion50():
    reset()
    rig("Manny")
    dessins()
    rayures("mariniere", ((.5, .22),), 1)
    rayures("cotes", ((.25, .10), (.75, .10)), 0)
    taches("usure", 4)
    mats3(blouson=S_((.030, .072, .175), lo=.45, hi=1.9), manche=S_((.030, .072, .175), lo=.45, hi=1.9), poche=S_((.036, .084, .200), lo=.45, hi=1.9), doublure=S_((.360, .300, .215)), cote=S_((.055, .060, .080)), pull=S_((.520, .470, .390)), toile=S_((.135, .118, .088)), revers_=S_((.215, .190, .140)), chaussette=S_((.340, .290, .220)), fil=S_((.560, .500, .400)),
          cuirb=CUIR_((.165, .074, .036)), botte=CUIR_((.110, .054, .034)), botte2=CUIR_((.062, .050, .052)), ec0=S_((.300, .062, .040)), ec1=S_((.380, .250, .070)), ec2=S_((.470, .420, .340)), ec3=S_((.080, .130, .095)), ec4=S_((.430, .355, .235)), ec5=S_((.210, .100, .060)),
          croc=((.560, .490, .370), dict(rough=.35, edge=1.3)), verre=((.030, .200, 1.0), dict(glow=1)), iris=((.030, .230, 1.0), dict(glow=1)), eclat=GLOW_((1, 1, 1)))
    matieres_()
    M["crin"].diffuse_color = (.17, .16, .17, 1)
    M["verre"].diffuse_color = (.20, .52, 1, 1)
    brode("pull", "mariniere", 5.2, (.050, .055, .075), None, .0, .95)
    brode("chaussette", "mariniere", 3.6, (.250, .050, .035), None, .0, .85)
    brode("cote", "cotes", 1.8, (.018, .020, .030), None, .0, .8)
    brode("blouson", "usure", 26.0, (.075, .125, .235), None, .0, .45)
    brode("toile", "usure", 22.0, (.070, .058, .044), None, .0, .6)
    ecussonne("ec4", "ec_fronde", 9.6, 9.6, (.030, .120, .420))
    ecussonne("ec0", "ec_roue", 4.4, 4.4, (.620, .420, .140))
    ecussonne("ec1", "ec_eclair", 3.9, 3.9, (.060, .045, .040))
    ecussonne("ec2", "ec_cle", 3.7, 4.4, (.250, .060, .040))
    ecussonne("ec3", "ec_etoile", 3.9, 3.9, (.560, .500, .380))
    ecussonne("ec5", "ec_main", 4.2, 4.2, (.600, .540, .430))
    bd.PLANS.clear()
    bd.PLANS.update(blouson=5.0, manche=5.0, toile=5.5, cuirb=5.0, botte=5.0, botte2=5.0, doublure=6.0)
    o = []
    k = Chair(o, "homme", {"chest": .90, "clav": .92, "neck": 1.16, "spine": .88, "upper": .84, "fore": .90, "mi": .92, "hand": 1.02, "thigh": .84, "shin": .88})
    carrure(k, 2.5, 1.02)
    v, T = tete_raton()
    tv, D = k.vt, k.T
    # Cou de fourrure
    cou = k.peau(TRONC + TETE, lambda p: (p[:, 2] < E0[2] - 9.5 + .6 * np.minimum(p[:, 1] - E0[1] + 2, 6)) & (p[:, 2] > 143) & (np.abs(p[:, 0]) < 14), "crin", nom="cou")
    apply_mod(cou, "DECIMATE", ratio=.18)
    T.append(tag(net(pelage(cou, lambda p: np.tile(GRIS * .8, (len(p), 1))), 24), "auto"))
    for a, b, rx, ry, L_, n_, sd, c0, c1, dv in ((149.5, 2.4, 9.6, 9.6, 7.5, 34, 4, GRIS * .7, CENDRE, 1.02), (155.8, 2.5, 7.2, 8.0, 6.4, 42, 9, GRIS * .9, CLAIR, PI)):
        c_ = np.linspace(-dv, dv, 17)[:-1] if dv > 3 else np.linspace(-dv, dv, 13)
        T += fourrure_(np.stack([np.sin(c_) * rx, .8 - np.cos(c_) * ry, a - 1.6 * np.cos(c_)], 1), lambda p: A3(p[0] * .5, p[1] - .8, 0) if dv < 3 else A3(p[0], p[1] - .8, 0), L_, 5, n_, .95, tuple(c0), tuple(c1), seed=sd, base=b, a0=2.4, a1=-.6, ferme=dv > 3)
    # Mariniere
    q = peau_torse(k, "pull", 84, 149, 16, 5, .5, .30)
    o.append(repere_etoffe(q))
    # Le blouson, trois tailles trop grand
    ouv = lambda w: np.interp(w, [0, .25, .6, 1], [.46, .52, .50, .40])
    gon = lambda w: np.interp(w, [0, .12, .35, .70, .92, 1], [.2, 1.2, 3.0, 5.6, 5.4, 3.0])
    q, G = veste_(tv, D, "blouson", None, "doublure", 150.0, 91.5, ouv, 2.0, gon, 11, 1.35, None, seed=4, nv=26)
    blouson = q
    o.append(q)
    q, G2 = veste_(tv, D, "cote", None, "cote", 93.0, 85.0, lambda w: .40, 2.2, lambda w: 3.2 + .3 * np.sin(w * PI), 3, .25, None, seed=4, t="pelvis", n=8, nv=5, ep=1.0)
    o.append(q)
    for j_ in (0, -1):                                                            # fermeture eclair
        n_ = lambda p: (p - (0, -1.2, p[2])) * (1, 1, 0)
        P = np.array([G[i, j_] + unit(n_(G[i, j_])) * .8 for i in range(1, 26)])
        o += [tag(net(tube(P, .55, 5, M["cote"]), 26), "auto"), tirets(P, n_, "laiton_a", 1.05, .55, .75, .62, t="auto")]
    dos = lambda u, v_, w, h, m_, tr="fil", **kw: tags(cousu(G, u, v_, w, h, kw.pop("off", .45), m_, tr, sur=blouson, **kw), "auto")
    o += dos(.585, .60, 9.6, 9.6, "ec4", "ec0", forme="rond", n=13, m=17, bord=.8, fil=(.5, .3), points=None)      # le grand ecusson du dos
    o += dos(.088, .34, 4.4, 4.4, "ec0", "ec2", forme="rond", tour=.12)
    o += dos(.918, .52, 3.7, 4.4, "ec2", "ec0", forme="ecu", tour=-.08)
    o += dos(.27, .56, 3.9, 3.9, "ec3", "ec1", forme="rond", tour=-.2)
    o += dos(.36, .30, 3.9, 3.9, "ec1", "ec4", forme="rond", tour=.25)
    o += dos(.45, .24, 4.2, 4.2, "ec5", "ec1", forme="rond", tour=-.3)
    for u, s in ((.14, 1), (.86, -1)):                                            # poches ventrues
        o += dos(u, .775, 6.6, 6.2, "poche", "cote", forme="poche", bombe=2.6, points="fil")
        o += dos(u, .690, 7.0, 2.6, "poche", "cote", forme="poche", bombe=1.0, off=2.4)
        p = bil(G, np.array([[u]]), np.array([[.715]]))[0, 0]
        n_ = unit((p - (0, -1.2, p[2])) * (1, 1, 0))
        o += bouton(p + n_ * (hauteur_(arbre_(blouson), p, n_) + 4.1), n_, 1.05, "laiton_a", "auto")
    for u in (.255, .745):                                                        # coutures de cote et pieces au dos
        P = bil(G, np.full((1, 20), u), np.linspace(.12, .97, 20)[None])[0]
        o.append(tirets(P + unit((P - (0, -1.2, 0)) * (1, 1, 0)) * .8, lambda p: (p - (0, -1.2, p[2])) * (1, 1, 0), "fil", 2.0, 1.2, .16, t="auto"))
    P = bil(G, np.linspace(.27, .73, 40)[None], .09 + .05 * np.cos(np.linspace(-1, 1, 40) * PI)[None] * 0)[0]
    o.append(tirets(P + unit((P - (0, -1.2, 0)) * (1, 1, 0)) * .8, lambda p: (p - (0, -1.2, p[2])) * (1, 1, 0), "fil", 2.0, 1.2, .16, t="auto"))
    o.append(tag(col_montant(147.5, 158.5, 12.0, 14.2, "blouson", "cote", 1.6, 1.05, h=lambda u: 1.6 * np.sin(PI * u) - 1.0, doublure="doublure", evase=1.2, bord=.9), "neck"))
    # Manches : la gauche mange la main, la droite est roulee au coude
    ml = fourreau(k.b, k.a, (-.10, 1.14), ([-.10, .15, .5, .85, 1.02, 1.14], [10.0, 10.0, 10.2, 10.9, 9.6, 4.6]), "manche", None, 4, .9, 26, 40, fronce=((.06, .10, 40, 1.2), (.55, .09, 34, .7)), seed=5, nv=22)
    k.membre(ml, "auto", "l")
    al = fourreau(k.c, k.b, (-.30, 1.12), ([-.30, -.16, .05, .45, .85, 1.12], [6.6, 8.6, 9.6, 10.6, 10.4, 9.2]), "manche", None, 5, 1.0, 28, 40, fronce=((.02, .12, 34, 1.5), (.95, .10, 40, 1.1)), seed=7, nv=24)
    k.membre(al, "lowerarm_l", "l")
    k.membre(fourreau(k.c, k.b, (-.55, -.24), ([-.55, -.50, -.30, -.24], [6.2, 6.6, 6.8, 6.6]), "cote", None, 0, 0, 8, 34, 1.0, .5, (0, 0), dos=True, nv=6), "lowerarm_l", "l")
    mr = fourreau(k.b, k.a, (.16, 1.14), ([.16, .3, .5, .85, 1.02, 1.14], [9.2, 10.0, 10.2, 10.9, 9.6, 4.6]), "manche", None, 4, .9, 24, 40, fronce=((.30, .08, 40, 1.2), (.62, .09, 34, .7)), seed=6, nv=20)
    for t0, t1, r_ in ((.02, .20, 10.0), (.12, .30, 10.6)):
        k.membre(fourreau(k.b, k.a, (t0, t1), ([t0, (t0 + t1) / 2, t1], [r_ - .6, r_, r_ - .4]), "doublure", "cote", 2, .4, 8, 40, 1.0, .6, (1, 1), seed=2, dos=True, nv=6), "upperarm_l", "r")
    mg = lambda A, B_, T0, T1, R: np.stack([np.stack([A + (B_ - A) * t + (repere(A, B_)[1] * math.cos(h) + repere(A, B_)[2] * math.sin(h)) * r for h in np.linspace(-PI, PI, 49)]) for t, r in zip(np.linspace(T1, T0, 12), np.linspace(R[1], R[0], 12))])
    GA, GB = mg(k.b, k.a, .1, .95, (10.0, 10.6)), mg(k.c, k.b, .0, 1.0, (9.6, 10.4))
    ext = lambda A, B_, d: (math.atan2(unit(d) @ repere(A, B_)[2], unit(d) @ repere(A, B_)[1]) + PI) / TAU
    ua, ub = ext(k.b, k.a, A3(.8, -.45, .4)), ext(k.c, k.b, A3(.7, .1, .7))
    for q in cousu(GA, ua, .42, 4.4, 4.4, .45, "ec0", "ec2", "rond", .2, tuple((k.a + k.b) / 2), sur=ml):
        k.membre(q, "upperarm_l", "l")
    for q in cousu(GA, ua, .40, 3.9, 3.9, .45, "ec3", "ec1", "rond", .1, tuple((k.a + k.b) / 2), retourne=True, sur=mr):
        k.membre(q, "upperarm_l", "r")
    for q in cousu(GB, ub, .45, 4.6, 6.0, .45, "cuirb", None, "poche", .1, tuple((k.c + k.b) / 2), points="fil", sur=al):
        k.membre(q, "lowerarm_l", "l")
    k.membre(mr, "auto", "r")
    # Avant-bras droit : poil, et quatre montres qui ne sont pas a lui
    q = k.peau(AVANT, lambda p: (p[:, 0] < 0) & (np.abs(p[:, 0]) < 60), "crin", nom="bras")
    apply_mod(q, "DECIMATE", ratio=.25)
    o.append(tag(net(pelage(q, lambda p: np.tile(GRIS * .9, (len(p), 1)) * (1 + .3 * np.sin(p[:, 2:3] * 1.7))), 24), "auto"))
    k.membre(pelisse_(k.b, k.c, (-.02, .92), (4.9, 5.0, 4.4, 3.6, 3.0), 15, 11, 4.6, .85, tuple(GRIS * .9), tuple(CENDRE)), "lowerarm_l", "r")
    dg, fg, lg = repere(k.c, k.b)
    dehors_ = A3(.45, -.55, .70)
    dehors_ = unit(dehors_ - dg * (dehors_ @ dg))
    for i, (t, m_, face, rr) in enumerate(((.12, "cuirb", "email", 2.5), (.30, "cote", "bille_b", 2.2), (.48, "cuirb", "email", 2.7))):
        anneau_membre(k, k.vb, k.A, k.c, k.b, t, 1.25, 1.3, m_, None, .55, .3, "lowerarm_l", "r", 30, far=16)
        p = k.vb.onto(k.A, [k.c + (k.b - k.c) * t + dehors_ * 12], tuple(-dehors_), 2.4)[0]
        for q in montre(p, dehors_, rr, dg, "laiton_a" if i != 1 else "bronze", face, (.6 + i, 2.2 - i), 16, False, 4):
            k.membre(q, "lowerarm_l", "r")
    o += patte_(k, -1, NOIR * 1.6, poing_=True)
    o += patte_(k, 1, NOIR * 1.6)
    # Epaule gauche : un couvercle de casserole, sangle
    n = unit(A3(.62, -.30, .74))
    S = k.a + A3(2.6, -1.0, 2.0) + n * 9.6
    R_ = [tournage(S, [(9.4, -3.4), (9.9, -2.9), (9.6, -2.0), (8.6, -1.2), (8.2, -.2), (5.0, 1.4), (2.6, 2.0), (0, 2.2)], "cuivre_l", 30, tuple(n), 16), tournage(S, [(8.4, -3.2), (0, -2.0)], "bronze", 24, tuple(n), 0), tournage(S + n * 2.0, [(1.2, 0), (1.2, 1.4), (2.3, 1.9), (2.5, 2.9), (1.7, 3.7), (0, 3.9)], "bronze", 14, tuple(n), 20)]
    u_, w_ = unit(np.cross((0, 0, 1), n)), unit(np.cross(n, np.cross((0, 0, 1), n)))
    R_ += [net(H.blob(tuple(S + (u_ * math.cos(b) + w_ * math.sin(b)) * 7.4 + n * .35), (.62,) * 3, "laiton_a", sub=2), 20) for b in np.arange(6) * TAU / 6]
    R_ += [net(tube(np.array([S + (u_ * math.cos(b) + w_ * math.sin(b)) * 5.9 + n * 1.05 for b in np.linspace(.4, 1.5, 9)]), [.05, .2, .28, .3, .3, .3, .28, .2, .05], 5, M["bronze"]), 0)]
    for q in R_:
        k.membre(q, "pad_l", "l")
    # Bandouliere et sac de billes
    ga = tv.Z
    Dj = (D - np.interp(ga, [85, 92, 97, 109, 129, 143, 150], [4.6, 5.2, 7.2, 8.2, 6.4, 4.6, 3.6])).astype(np.float32)
    q, pt = baudrier(tv, Dj, (1.0, -1.0, 121), (-.62, 0, 1.0), 2.3, .5, "cuirb", "cuir", 72, .7, .45, 2.4)
    o.append(tag(q, "auto"))
    for i, a in enumerate((.95, 1.25)):                                            # boucle, et une cuillere glissee dessous
        p, n_, t_ = pt(a, .9)
        if i == 0:
            o += tags(boucle4(p, n_, t_, 3.0, 3.0, "laiton_a", .5), "chest")
    c = A3(20.5, -13.0, 84.5)
    RS = A3(8.2, 7.4, 9.0)
    g = np.random.default_rng(8)
    B_ = []
    for p in tasse(15, RS, 3.25, 4):
        B_ += bille_(c + p, 3.2, ("bille_a", "bille_b", "bille_a", "bille_n"), g, 2)
    B_ += filet_sac(c, RS, 9.0, "corde", .30, 8)
    h_ = c + A3(0, 0, 10.6)
    B_ += [net(tube([h_ - (0, 0, 1.4), h_, h_ + (0, 0, 1.4)], [2.6, 2.2, 3.0], 10, M["cuirb"]), 24), anneau_(h_, (1, 0, 0), (0, 1, 0), 2.7, .55, "laiton_a", 17, 6), net(tube(spline([h_, h_ + (-1.0, 1.5, 4.0), h_ + (-2.8, 3.4, 8.5)], 8), .7, 6, M["corde"]), 26)]
    o += tags(B_, "pelvis", .10)
    # Ceinture : clefs volees, marteau du chef de la guilde passe dans le dos
    m0 = A3(-8.5, 19.5, 88.0)
    d = unit(A3(-.42, .10, 1))
    u = unit(np.cross(d, (0, 1, 0)))
    MR = [net(tube([m0 - d * 14, m0 - d * 4, m0 + d * 9], [1.35, 1.15, 1.0], 9, M["bois"]), 24), tailler(poutre([m0 + d * 10.5 - u * 6.6, m0 + d * 10.5 - u * 3.0, m0 + d * 10.5 + u * 2.4, m0 + d * 10.5 + u * 6.4], [2.6, 2.1, 2.1, 2.6], [2.6, 2.1, 2.1, 2.6], "bronze", tuple(d), 3.4, 12, 6, 20), 2.0, .5), poutre([m0 + d * 10.5 - u * 1.3, m0 + d * 10.5 + u * 1.3], [2.5], [2.5], "laiton_a", tuple(d), 4, 10, 2, 20)]
    MR += [anneau_(m0 - d * 13, u, np.cross(d, u), 1.7, .45, "laiton_a", 15, 5)]
    o += tags(MR, "pelvis")
    c = A3(-15.0, -13.6, 86.0)
    o += tags([anneau_(c, (1, 0, 0), (0, 0, 1), 3.4, .36, "bronze", 21, 5)], "pelvis", .08)
    for i, (b, l) in enumerate(((-2.2, 7.0), (-1.75, 8.6), (-1.3, 6.4), (-.85, 7.6))):
        p = c + A3(math.cos(b) * 3.4, -.3 * i, math.sin(b) * 3.4)
        d = unit(A3(math.cos(b) * .5, -.05, -1))
        w_ = unit(np.cross(d, (0, 1, 0)))
        m_ = ("laiton_a", "argent_a", "bronze", "cuivre_l")[i]
        o += tags([anneau_(p + d * 1.2, d, w_, 1.25, .34, m_, 13, 5), net(tube([p + d * 2.4, p + d * l], [.36, .36], 6, M[m_]), 24)] + [poutre([p + d * (l - e_), p + d * (l - e_) + w_ * 1.5], [.42], [.24], m_, (0, 1, 0), 4, 6, 2, 20) for e_ in (.4, 1.7)], "pelvis", .08)
    # Pantalon a poches, genoux rapieces, bas retrousse
    jb = fourreau(k.g + (0, 0, -15), k.h + (.6, 0, 0), (0, 1), ([0, .08, .20, .36, .62, 1], [7.4, 8.6, 8.9, 9.6, 11.2, 11.6]), "toile", None, 6, 1.0, 28, 50, fronce=((.10, .08, 46, 1.0), (.34, .08, 40, .8), (.86, .10, 34, .6)), seed=3, nv=26)
    k.membre(fourreau(k.g + (0, 0, -15), k.h + (.6, 0, 0), (-.01, .115), ([-.01, .02, .10, .115], [8.7, 9.2, 9.6, 9.2]), "revers_", None, 3, .5, 7, 44, .8, .5, (0, 0), dos=True, seed=8, nv=6), "calf_l")
    A_, H_ = k.g + (0, 0, -15), k.h + A3(.6, 0, 0)
    GJ = np.stack([np.stack([A_ + (H_ - A_) * t + A3(math.sin(h), -math.cos(h), 0) * np.interp(t, [0, .2, .36, .62, 1], [8.0, 8.9, 9.6, 11.2, 11.6]) for h in np.linspace(-PI, PI, 49)]) for t in np.linspace(1, 0, 24)])
    ce = tuple((A_ + H_) / 2)
    for th, z_, w, h, m_, fo, c__, bo, tr in ((.10, 52.5, 5.4, 6.0, "ec5", "carre", "l", .6, None), (-.05, 51.0, 5.8, 5.2, "cuirb", "carre", "r", .6, None), (1.45, 72.0, 5.6, 6.6, "toile", "poche", "lr", 2.2, "revers_"), (2.6, 60.0, 4.2, 4.6, "revers_", "carre", "r", .3, None), (-2.7, 78.0, 5.0, 5.6, "revers_", "poche", "lr", .8, None)):
        for q in cousu(GJ, (th + PI) / TAU, (H_[2] - z_) / (H_[2] - A_[2]), w, h, .4, m_, tr, fo, .08, ce, points="fil", bombe=bo, sur=jb):
            k.membre(q, "calf_l" if z_ < 56 else "thigh_l", c__)
    for q in cousu(GJ, (1.45 + PI) / TAU, (H_[2] - 78.0) / (H_[2] - A_[2]), 6.0, 2.4, 2.6, "revers_", None, "poche", .0, ce, points="fil", bombe=.8, sur=jb):
        k.membre(q, "thigh_l", "lr")
    k.membre(jb)
    # Chaussettes et brodequins depareilles
    F = chausse(k, "botte", "sombre", 21, 0, 1.10)
    vj = k.vj
    k.membre(gaine(vj, k.L, k.p, k.g, (.18, .75), .8, "chaussette", None, 3, .3, ((.45, .2, 60, .4),), 16, 40, .5, nv=12, far=18), "calf_l")
    k.membre(tailler(plaque(vj, F, .1, 1.6, np.maximum(vj.Z - 2.8, .02 - vj.Z), "sombre", 1500, .3), 3.0, .6), "foot_l")
    k.membre(tailler(plaque(vj, F, .1, 1.1, np.maximum(vj.Y + 12.5 + .30 * vj.Z, 1.2 - vj.Z), "bronze", 1300, .3), 3.0, .7), "foot_l", "l")
    k.membre(tailler(plaque(vj, F, .1, 1.1, np.maximum(vj.Y + 11.0 + .30 * vj.Z, 1.2 - vj.Z), "cuirb", 1300, .3), 3.0, .7), "foot_l", "r")
    for i in range(5):                                                            # lacets en croix d'un cote, sangles de l'autre
        z = 8.6 + i * 2.7
        P = [vj.onto(F, [(k.p[0] + x, 0, z + dz)], (0, -1, 0), .5)[0] for x, dz in ((-2.6, 0), (0, 1.3), (2.6, 2.6))]
        Q = [vj.onto(F, [(k.p[0] + x, 0, z + dz)], (0, -1, 0), .7)[0] for x, dz in ((2.6, 0), (0, 1.3), (-2.6, 2.6))]
        for W in (P, Q):
            k.membre(net(tube(W, .34, 5, M["fil"]), 24), "calf_l" if i > 1 else "foot_l", "l")
    for s in (1, -1):
        p = vj.onto(F, [(k.p[0], 0, 21.0)], (0, -1, 0), .8)[0]
        k.membre(net(tube(spline([p, p + (s * 2.4, -1.4, .9), p + (s * 4.4, -.6, -.6), p + (s * 2.0, -.7, -.4), p + (s * 3.4, -.2, -5.0)], 14), .32, 5, M["fil"]), 24), "calf_l", "l")
    for z in (10.5, 16.5):
        anneau_membre(k, vj, F, k.p, k.g, (z - k.p[2]) / (k.g[2] - k.p[2]), 1.2, .9, "cuirb", None, .55, .3, "calf_l", "r", 34)
        p = vj.onto(F, [(k.p[0] + 40, -1.0, z)], (1, 0, 0), 1.8)[0]
        for q in boucle4(p, (1, 0, 0), (0, 1, 0), 1.5, 1.5, "laiton_a", .34):
            k.membre(q, "calf_l", "r")
    # La queue annelee
    def anneaux_(s):
        if s > .90:
            return NOIR * 1.3
        return NOIR * 1.3 if (s * 5.6 + .15) % 1 < .44 else CENDRE * 1.25
    P = [(2, 9, 92), (5, 19, 84), (13, 31, 72), (24, 39, 66), (35, 41, 73), (41, 38, 87), (41, 35, 101)]
    o += toison(P, (3.0, 5.0, 6.6, 7.4, 7.6, 7.0, 5.0, 2.0), anneaux_, 7.8, 30, 18, 1.5, 3, wave=lambda V: .5 * np.clip((V[:, 1] - 12) / 30, 0, 1) ** 1.3)
    allege(o, ("botte",), .5)
    allege(o, ("blouson", "manche", "toile", "doublure"), .68)
    W = grande_fronde()
    allege(W, ("bille_b", "laiton_a", "cuivre_l", "gomme", "bronze"), .62)
    o += pour_arme(W)
    log("corps")
    return o, T


if __name__ == "__main__":
    principal2(globals())
