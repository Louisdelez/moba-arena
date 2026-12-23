"""Octave, le Chat de Gouttiere : assassin de Hautegarde, ramoneur trop bien informe, griffes d'acier et grappin (voir CHAMPIONS_60.md, 56).

Lancer : pool.ps1 'h_octave:croquis56' | 'h_octave:champion56' | 'h_octave:arme56'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from lot55 import *

brancher(sys.modules[__name__])
_coque = bd._coque
SQUELETTE = "Manny"
SUIE, CENDRE, POUSSE, BLANC = A3(.034, .035, .050), A3(.105, .108, .135), A3(.210, .212, .245), A3(.560, .545, .520)
JAUNE = (1.0, .80, .05)


# ------------------------------------------------------------------ Matieres
def matieres_():
    matieres()
    acier_("acier_o", (.075, .076, .088), rough=.38, lo=.5, hi=1.9)
    acier_("acier_p", (.250, .250, .270), rough=.34, lo=.5, hi=1.7)
    acier_("laiton_o", (.420, .260, .070), rough=.34, lo=.5, hi=1.6)
    braise_("jaune_a", (1.0, .62, .010))
    braise_("jaune_b", (1.0, .86, .22))
    mk("cuir_o", (.120, .062, .032), .52, 0.0, lo=.55, hi=1.9, edge=1.7, scale=.08, ao=4, bump=.08, cavity=.9, genre=None)
    for n, c in (("tranchant", (.72, .74, .78)), ("acier_o", (.15, .15, .17)), ("acier_p", (.42, .42, .45)), ("laiton_o", (.58, .40, .14)), ("jaune_a", (1, .80, .08)), ("jaune_b", (1, .93, .40)), ("cuir_o", (.22, .12, .07))):
        M[n].diffuse_color = (*c, 1)


# ------------------------------------------------------------------ Les armes
def griffes_acier():
    """Griffes de ramoneur, sanglees sur le poing : quatre racloirs courbes, plaque rivee, un oeil de chat sur le dos de la main."""
    L = []
    for i, (z, l) in enumerate(((4.1, .90), (1.4, 1.04), (-1.4, 1.0), (-4.1, .84))):
        C = [(1.5, 6.2, z), (-9 * l, 8.0, z * 1.12), (-24 * l, 8.4, z * 1.42), (-39 * l, 3.6, z * 1.72), (-49 * l, -5.5, z * 1.92)]
        L += tranche(C, [(0, 1.8), (.14, 2.2), (.6, 1.9), (.88, 1.1), (1, 0)], [(0, 1.8), (.12, 2.0), (.30, 3.1), (.70, 3.2), (.90, 1.9), (1, 0)], [(0, 1.15), (.5, .95), (.9, .6), (1, .05)],
                     [(-1, 0, "tranchant"), (-.46, .74, "acier_o"), (-.12, .92, "jaune_a"), (.16, .92, "acier_o"), (.62, 1.0, "acier_p"), (1, .5, None)], 30, (0, 0, 1), 13)
        S = spline(C, 40)
        for k_ in (6, 10):                                                        # brides boulonnees
            d = unit(S[k_ + 1] - S[k_ - 1])
            L += tranche([S[k_] - d * .9, S[k_] + d * .9], 2.9, 2.9, 1.7, [(-1, .7, "laiton_o" if k_ == 6 else "acier_p"), (0, 1, "laiton_o" if k_ == 6 else "acier_p"), (1, .7, None)], 3, (0, 0, 1), 16)
        p, d = S[13], unit(S[14] - S[12])                                          # un cran d'usure sur chaque racloir
        L.append(net(pointe([p + A3(0, 2.0, 0), p + A3(1.2, 3.4, 0), p + A3(3.4, 4.2, 0)], .9, .05, "acier_p", 6, 5, ((0, 0, 1), .6)), 14))
    # Plaque de main, barre des racloirs, sangles
    L.append(tailler(poutre([(12.5, 6.6, 0), (8.5, 7.4, 0), (3.5, 7.4, 0), (-.5, 6.6, 0)], [3.4, 4.6, 5.4, 5.6], [.7, .9, .9, .7], "acier_o", (0, 1, 0), 5, 12, 10, 18), 2.8, .6, 14))
    L.append(poutre([(.3, 6.6, -6.4), (.3, 6.6, 6.4)], [1.3], [1.5], "acier_p", (0, 1, 0), 5, 10, 4, 18))
    for x, z in ((11.0, 2.0), (11.0, -2.0), (2.6, 4.2), (2.6, -4.2), (.3, 6.2), (.3, -6.2)):
        L.append(net(H.blob((x, 8.2, z), (.80, .60, .80), "laiton_o", sub=1), 18))
    c = A3(6.8, 8.3, 0)
    L += [net(q, 14) for q in cabochon(tuple(c), 2.35, 2.75, "jaune_a", "laiton_o", (0, 1, 0), 1.0, 14, .55)]
    L.append(net(H.blob(tuple(c + (0, .75, 0)), (2.0, .42, .42), "noir", sub=2), 0))      # la pupille en fente
    a = np.linspace(0, TAU, 25)
    for x, ry, rz, w in ((3.6, 6.6, 6.0, 1.0), (10.5, 5.2, 4.7, .9)):
        P = np.stack([0 * a + x, np.cos(a) * ry + .8, np.sin(a) * rz], 1)
        G = np.stack([P + A3(e, 0, 0) for e in (-w, 0, w)], 0)[:, :-1]
        L.append(coque(G, "cuir_o", None, (x, .8, 0), .5, .3, .14, .1, -.2, 24, 3, True, (0, 0, 0, 0), angle=26))
    L += boucle4((10.5, .8, 5.0), (0, 0, 1), (0, 1, 0), 2.0, 1.7, "laiton_o", .32)
    return L


def grappin():
    """Grappin de toit : manche court gaine de corde, moyeu, quatre crocs a ardillon, un seul repeint en jaune."""
    L = [net(tube([(0, 0, -13), (0, 0, 24)], [1.25, 1.35], 8, M["acier_o"]), 20)]
    poignee(L, -9.5, 8.0, 1.55, "cuir_o", "laiton_o", 1.6, .85)
    bagues(L, [(-10.6, 1.1, 2.3), (9.2, 1.1, 2.4), (15.0, .8, 2.1)], "acier_p", seg=8)
    L.append(anneau_((0, 0, -15.8), (0, 1, 0), (0, 0, 1), 2.5, .62, "acier_p", 17, 6))
    L.append(tournage((0, 0, 19.0), [(1.4, 0), (3.2, .8), (3.8, 2.4), (3.8, 5.0), (3.0, 6.6), (1.6, 7.4), (0, 7.6)], "acier_o", 10, (0, 0, 1), 16))
    for i in range(4):
        b = i * TAU / 4 + PI / 4
        d, n = A3(math.cos(b), math.sin(b), 0), A3(-math.sin(b), math.cos(b), 0)
        C = [d * 2.2 + (0, 0, 21.5), d * 5.5 + (0, 0, 29.0), d * 12.5 + (0, 0, 31.5), d * 18.2 + (0, 0, 25.5), d * 18.6 + (0, 0, 16.5), d * 15.6 + (0, 0, 10.0)]
        m_ = "jaune_p" if i == 0 and "jaune_p" in M else "acier_o"
        L += tranche(C, [(0, 1.5), (.5, 1.55), (.85, 1.3), (1, 0)], [(0, 1.5), (.5, 1.55), (.85, 1.3), (1, 0)], [(0, 1.5), (.6, 1.25), (1, .05)], [(-1, .25, "tranchant"), (-.55, 1, m_), (.45, 1, "acier_p"), (1, .5, None)], 26, tuple(n), 14)
        p = A3(*C[4])
        L.append(net(pointe([p + (0, 0, -1.2), p - d * 3.0 + (0, 0, .8), p - d * 4.6 + (0, 0, 4.0)], 1.0, .04, "tranchant", 7, 5, (tuple(n), .6)), 14))
    for i in range(4):
        b = i * TAU / 4
        L += [net(q, 0) for q in cabochon((math.cos(b) * 3.75, math.sin(b) * 3.75, 22.6), 1.0, 1.3, "jaune_a", "laiton_o", (math.cos(b), math.sin(b), 0), .5, 8, .3)]
    return L


def arme_seule():
    G = grappin()
    for q in G:
        setV(q, getV(q) + (0, -44, -8))
    return griffes_acier() + G


def vues_arme(c, h):
    c = (-14, -18, 4)
    return [("a", 90, 6, 250, (900, 820), c), ("b", 40, 24, 250, (900, 820), c), ("c", -90, 20, 230, (900, 820), c)]


# ------------------------------------------------------------------ La tete
def pelage_chat(p):
    x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
    c = np.tile(SUIE * 1.5, (len(p), 1))
    c = melange(c, CENDRE, sstep(-3.5, -7.5, y) * sstep(1.5, -2.5, z) * .75)           # museau cendre
    c = melange(c, POUSSE, sstep(2.2, .5, x) * sstep(-4.6, -6.0, z) * sstep(0, -4, y))     # menton gris
    d = np.hypot((x - 3.9) / 3.4, (z - .7) / 2.6)
    c = melange(c, SUIE * .55, sstep(1.25, .95, d) * sstep(1, -2, y))                   # cerne noir des yeux
    d = seg2(x, z, (1.6, 4.0), (5.0, 5.2))[0] - .4
    c = melange(c, CENDRE * 1.1, sstep(.6, -.1, d) * sstep(0, -3, y))                   # sourcils de suie claire
    for z0 in (-1.6, -2.9, -4.2):
        d = np.abs(z - z0 - .16 * x) - .16
        c = melange(c, CENDRE * 1.3, sstep(.25, 0, d) * sstep(4.6, 5.6, x) * .6)       # rayures fantomes des joues
    return c


def oreille_chat(s, c, haut, avant, L, w, creux, coche=None, bout=.8, seed=1):
    """Oreille large, pavillon ouvert ; coche(v) grignote le bord exterieur."""
    c, h, a = e0(*c), unit(haut), np.asarray(avant, float)
    a = unit(a - h * (a @ h))
    l = np.cross(h, a) * s
    n, m = 15, 11
    V, U = np.meshgrid(np.linspace(0, 1, n), np.linspace(-1, 1, m), indexing="ij")
    W = np.interp(V, [0, .2, .5, .8, 1], [.92, 1.0, .80, .40, .03]) * w
    if coche:
        W = np.where(U > 0, W * np.vectorize(coche)(V), W)
    G = c + h * (V * L)[..., None] + l * (U * W)[..., None] - a * (creux * (1 - U ** 2) * np.interp(V, [0, .3, .8, 1], [1, 1, .5, 0]) - .04 * L * V ** 2)[..., None]
    q = coque(G, "crin", None, tuple(c + a * 30 + h * L * .5), .7, .3, .1, .15, -.1, m + 1, n, False, (0, 0, 0, 0), True, angle=26)
    P = getV(q)
    v = np.clip((P - c) @ h / L, 0, 1)
    u = np.abs((P - c) @ l) / np.maximum(np.interp(v, [0, .2, .5, .8, 1], [.92, 1.0, .80, .40, .03]) * w, .2)
    ded = sstep(-.15, .15, getN(q) @ a)
    C = melange(np.tile(SUIE * 1.5, (len(P), 1)), CENDRE, sstep(bout - .1, bout + .1, v) * .7)
    I = melange(np.tile(A3(.300, .165, .170), (len(P), 1)), A3(.120, .060, .072), sstep(.75, .2, u) * sstep(.75, .2, v))
    C = melange(C, I, ded * sstep(1.0, .76, u))
    set_col(q, "peint", np.concatenate([np.clip(C, 0, 1), np.zeros((len(C), 1))], 1).astype(np.float32))
    out = [q]
    g = np.random.default_rng(seed)
    for i in range(5):
        x = -1 + 2 * (i + .5) / 5
        p = c + l * x * w * .55 + h * L * .08 + a * .1
        out.append(meche4([p, p + h * L * .28 + a * 1.0 - l * x * .3, p + h * L * g.uniform(.45, .66) + a * .5 - l * x * w * .25], w * .26, CENDRE, POUSSE, 5, (.6, 1, .7, .03), dehors=tuple(a), ep=.4))
    return out


def bonnet():
    """Bonnet de laine tricotee : bord replie a filet jaune, fond qui retombe en arriere, deux trous reprises pour les oreilles."""
    r = np.array([[0, 1.8, 3.6, 9.3, 9.9, .42], [0, 2.0, 6.4, 9.2, 9.7, .34], [0, 2.9, 9.4, 8.2, 8.7, .22], [0, 5.0, 11.7, 6.4, 6.8, .05], [0, 8.6, 12.0, 4.6, 4.6, -.35], [0, 12.4, 9.6, 3.2, 3.0, -1.0], [0, 14.6, 5.6, 2.2, 2.0, -1.8], [0, 15.0, 2.2, .7, .7, -2.4]])
    t = np.linspace(0, 1, len(r))
    v, a = np.linspace(0, 1, 26)[:, None], np.linspace(0, TAU, 56, endpoint=False)[None]
    f = [np.interp(v, t, r[:, i]) for i in range(6)]
    rib = 1 + .022 * np.cos(a * 22) * (v < .9) + .03 * pli(a * 5 + v * 6) * sstep(.25, .6, v)
    X, Y = np.sin(a) * f[3] * rib, -np.cos(a) * f[4] * rib
    ti = f[5]
    G = np.stack([X, f[1] + Y * np.cos(ti), f[2] - Y * np.sin(ti) + 0 * X], 2) + E0
    L = [coque(G, "bonnet", None, tuple(E0 + (0, 4, 4)), .5, .3, .14, .1, 0, 54, 22, True, (0, 0, 0, 0), True, angle=30)]
    w = np.linspace(0, 1, 7)[:, None]
    rib = 1 + .03 * np.cos(a * 22)
    X, Y = np.sin(a) * (9.9 + .5 * np.sin(w * PI)) * rib, -np.cos(a) * (10.5 + .5 * np.sin(w * PI)) * rib
    G = np.stack([X, 1.75 + Y * .92, 6.4 - 4.0 * w - Y * .40 + .3 * np.sin(a * 3 + 1)], 2) + E0
    L.append(coque(G, "bonnet_b", "bonnet", tuple(E0 + (0, 2, 3)), .8, .5, .2, .14, -.2, 54, 6, True, (1, 1, 0, 0), True, angle=30))
    return L


def tete():
    """Crane large et bas, museau tres court, joues rondes, yeux immenses."""
    e = lambda x, y, z: tuple(E0 + (x, y, z))
    v = Vol(E0 + (-13, -14, -14), E0 + (13, 15, 13), .20)
    w = v.new()
    w.add(ell(e(0, 2.6, 1.4), (8.0, 8.3, 7.0)))
    w.add(mir(ell(e(4.7, -.6, -2.9), (3.9, 4.3, 3.8))), 2.2)
    w.add(ell(e(0, -5.0, -3.0), (3.9, 3.3, 2.7)), 1.8)
    w.add(limb([e(0, -3.6, 3.4), e(0, -6.6, .6), e(0, -8.3, -1.9)], [2.0, 1.5, 1.15]), 1.2)
    w.add(mir(ell(e(1.55, -7.3, -3.5), (1.75, 1.6, 1.35))), .5)
    w.add(ell(e(0, -5.5, -5.9), (2.0, 2.0, 1.35)), .7)
    w.add(mir(limb([e(1.4, -5.6, 3.0), e(4.2, -4.9, 4.2), e(7.2, -1.4, 4.3)], [.7, 1.1, .6])), .9)
    w.sub(mir(ell(e(3.80, -6.2, .62), (2.7, 2.6, 2.05))), .5)
    w.sub(limb([e(-4.0, -5.4, -4.5), e(-2.6, -7.4, -5.15), e(-1.2, -8.6, -5.0), e(0, -8.9, -4.55), e(1.2, -8.6, -5.0), e(2.8, -7.2, -4.95), e(4.5, -5.0, -3.7)], [.12, .24, .28, .26, .28, .26, .12]), .22)
    w.sub(limb([e(0, -9.2, -3.0), e(0, -9.2, -4.6)], [.16, .18]), .15)
    v.nu = w.D
    o = v.mesh(w.D, M["crin"], 7600)
    tailler(o, 1.5, .5, 16, 3, lambda P: sstep(3.4, 2.4, np.hypot(np.abs(P[:, 0]) - 3.95, P[:, 2] - E0[2] - .7)) * (P[:, 1] < E0[1] - 2.0))
    pelage(o, pelage_chat)
    T = [net(o, 22), net(H.blob(e(0, -9.15, -2.35), (1.15, .75, .72), "truffe", sub=3), 14)]
    g = np.random.default_rng(3)
    for s in (1, -1):
        T += oeil65(e(s * 3.70, -3.75, .62), (s * .36, -.93, .02), 2.62, "iris", .30, .42, (17 if s > 0 else 7, -30, 15, tuple(SUIE * 1.5)), .86)
        for i in range(5):                                                        # moustaches, dont deux tordues
            p = E0 + A3(s * 2.2, -8.0 + .2 * i, -3.0 - .35 * i)
            u = A3(s * (8.5 + 1.2 * (i % 2)), -.6 + .5 * i, 2.4 - 1.5 * i)
            T.append(net(tube(spline([p, p + u * .4 + (0, -.8, .5), p + u * .8 + (0, -.2, .2), p + u * 1.05 + (0, .8, -.9 if i != 2 else 1.8)], 8), np.linspace(.12, .03, 8), 4, M["moustache"]), 0))
    T.append(net(pointe([e(-1.75, -8.1, -4.9), e(-1.8, -8.4, -5.8), e(-1.75, -8.2, -6.7)], .42, .04, "croc", 8, 7), 0))
    coche = lambda q: float(np.interp(q, [0, .30, .34, .46, .50, .66, .70, .80, 1], [1, 1, .50, .42, .92, .80, .10, .30, .4]))
    T += oreille_chat(1, (6.1, 3.0, 7.4), (.46, .04, 1.0), (.34, -1, .10), 11.0, 4.7, 2.0, None, seed=4)
    T += oreille_chat(-1, (-6.1, 3.0, 7.2), (-.62, .10, .92), (-.36, -1, .10), 9.6, 4.6, 1.9, coche, seed=5)
    for s in (1, -1):                                                              # ourlet reprise autour des oreilles
        c, h = e0(s * 6.6, 3.0, 8.7), unit(A3(s * .5, .05, 1))
        l = unit(np.cross(h, (0, -1, .1)))
        f = np.cross(h, l)
        a = np.linspace(0, TAU, 23)
        T.append(net(tube(c + np.outer(np.cos(a) * 5.1, l) + np.outer(np.sin(a) * 2.7, f), .62, 6, M["jaune_l"]), 24))
    p = e0(-9.6, 3.4, 11.2)                                                        # un anneau dans l'oreille dechiree
    T.append(anneau_(p, (0, -1, .1), (.4, 0, 1), 1.15, .24, "laiton_o", 15, 5))
    T += bonnet()
    K = []
    for s in (1, -1):                                                              # favoris en pointe
        for rg, (dx, l, cc, bb) in enumerate(((0, 6.2, SUIE * 1.3, CENDRE), (-.6, 5.6, SUIE * 1.6, POUSSE * .8), (-1.6, 4.4, CENDRE * .7, POUSSE))):
            for i in range(15):
                t = (i + .5 * (rg % 2)) / 15
                p = A3(s * (7.6 + dx + .8 * math.sin(t * 3)), 1.8 - 1.5 * rg + 1.6 * t, 1.6 - 8.0 * t)
                d = unit(A3(s * (1.0 - .5 * t), .35 - .15 * rg + g.uniform(-.1, .1), -.55 - 1.1 * t + g.uniform(-.12, .12)))
                l_ = l * g.uniform(.7, 1.2) * (.75 + .5 * math.sin(t * PI))
                K.append(([E0 + p - d, E0 + p + d * l_ * .30 + (s * .3, 0, .1), E0 + p + d * l_ * .66 + (s * .3, .1, .1), E0 + p + d * l_ + A3(0, .5, .3)], .80 * g.uniform(.75, 1.25), cc * g.uniform(.8, 1.3), bb * g.uniform(.85, 1.1), (s, -.6, .25)))
    for i in range(40):                                                            # nuque sous le bonnet
        a = PI + g.uniform(-1.5, 1.5)
        z = g.uniform(-6, 1.5)
        n = A3(math.sin(a), -math.cos(a), 0)
        p = A3(0, 2.4, z) + n * A3(7.8, 8.2, 1)
        l_ = g.uniform(4, 6.5)
        K.append(([E0 + p + (0, 0, 1), E0 + p + n * .8 - (0, 0, l_ * .3), E0 + p + n * 1.0 - (0, 0, l_ * .65), E0 + p + n * .8 - (0, 0, l_)], 1.0, SUIE * 1.3, CENDRE * g.uniform(.6, 1.2), n))
    for i in range(46):                                                            # barbiche et dessous de la machoire
        a = g.uniform(-1.45, 1.45)
        p = A3(math.sin(a) * g.uniform(3.0, 6.4), 1.6 - math.cos(a) * g.uniform(3.6, 7.0), g.uniform(-8.0, -5.8))
        n = unit(A3(math.sin(a), -math.cos(a), -.2))
        l_ = g.uniform(3.6, 6.0)
        K.append(([E0 + p + (0, .3, 1), E0 + p + n * .6 - (0, 0, l_ * .3), E0 + p + n * .9 - (0, 0, l_ * .65), E0 + p + n * .5 - (0, 0, l_)], .95, SUIE * 1.3, CENDRE * g.uniform(.7, 1.6), n))
    for i in range(110):                                                           # poil ras du visage, couche du nez vers les joues
        s = 1 if i % 2 else -1
        x, z = g.uniform(1.6, 7.4), g.uniform(-5.2, 5.4)
        if math.hypot((x - 3.7) / 2.9, (z - .6) / 2.4) < 1 or (x < 3.0 and z < -1.6):
            continue
        p = v.onto(v.nu, [tuple(E0 + (s * x, -30, z))], (0, -1, 0), .02)[0]
        q = v.onto(v.nu, [tuple(E0 + (s * (x + 1.7), -30, z + (.5 if z > 2 else -.9)))], (0, -1, 0), .22)[0]
        if not (np.isfinite(p).all() and np.isfinite(q).all()) or np.linalg.norm(q - p) > 4.5:
            continue
        n = unit(A3(s * x * .10, -1, .1))
        cc = SUIE * g.uniform(1.3, 2.4)
        K.append(([p, p + (q - p) * .35 + n * .22, p + (q - p) * .75 + n * .26, q + n * .05], .42 * g.uniform(.8, 1.3), cc, cc * 1.7 + CENDRE * g.uniform(0, .35), n))
    T.append(poils(K))
    T = [tag(q, "head") for q in T]
    log("tete")
    return v, T


# ------------------------------------------------------------------ Petites pieces
def herisson(o):
    """Herisson de ramoneur porte dans le dos : cannes liees, grand disque de brins d'acier qui depasse l'epaule droite."""
    A, B_ = A3(16.0, 17.5, 72.0), A3(-23.0, 17.0, 166.0)
    d = unit(B_ - A)
    n = unit(np.cross(d, (1, 0, 0)))
    n = n if n[1] > 0 else -n
    u = np.cross(d, n)
    L = []
    for i, (a, b, l0, l1) in enumerate(((0, 0, 0, 1.0), (1.7, .4, .04, .80), (-1.6, .5, -.05, .72), (.3, 1.7, .02, .64))):   # cannes de rechange
        p, q = A + (B_ - A) * l0 + u * a + n * b, A + (B_ - A) * l1 + u * a * .8 + n * b * .8
        L.append(net(tube([p, (p + q) / 2, q], [.85, .82, .80], 7, M["jonc"]), 22))
        for t in np.linspace(.08, .92, 5):
            c = p + (q - p) * t
            L.append(bague_(c, [(.7, -.35), (1.05, -.2), (1.05, .2), (.7, .35), (.7, -.35)], "laiton_o" if i == 0 else "jonc", 8, tuple(d), 20))
    for t in (.12, .46):
        c = A + (B_ - A) * t + n * .6
        P = [c + (u * math.cos(b) * 3.0 + n * math.sin(b) * 2.4) + d * (.28 * b - .8) for b in np.linspace(0, TAU * 1.0, 22)]
        L += [net(q, 26) for q in corde(P, .55, "corde_o", n=30, seg=5)]
    c = B_
    L += [tournage(c - d * 1.4, [(0, 0), (2.4, 0), (3.2, .6), (3.2, 2.2), (2.4, 2.8), (0, 2.8)], "acier_o", 12, tuple(d), 18), tournage(c + d * 1.4, [(1.3, 0), (1.3, 2.4), (.7, 3.4), (0, 3.6)], "laiton_o", 8, tuple(d), 18)]
    g = np.random.default_rng(8)
    # Le disque est tourne vers le dos, legerement penche
    e1, e2 = unit(u), unit(d * .97 + n * -.25)
    ax = np.cross(e1, e2)
    ax = ax if ax[1] > 0 else -ax
    K = []
    for r_, m_ in ((0, 66), (1, 60)):
        for i in range(m_):
            b = (i + .5 * r_) * TAU / m_ + g.uniform(-.03, .03)
            v_ = e1 * math.cos(b) + e2 * math.sin(b)
            l = g.uniform(14.5, 17.5) * (1 if r_ == 0 else .84) * (1 if not (1.2 < b < 1.5) else .72)
            dv = ax * (g.uniform(-1.0, 1.0) + (1.0 if r_ else -.2))
            cc = A3(.10, .10, .115) * g.uniform(.7, 1.4)
            K.append(([c + v_ * 1.8, c + v_ * l * .4 + dv * .3, c + v_ * l * .75 + dv * .8, c + v_ * l + dv * 1.7], .52, cc, cc + (A3(.42, .42, .46) - cc) * g.uniform(.3, 1), tuple(ax)))
    q = poils(K, .5, "crin", 0.0, (1.0, .9, .7), 14)
    L += [q, tournage(c - ax * 1.0, [(0, 0), (4.2, 0), (4.6, .5), (4.6, 1.5), (4.2, 2.0), (0, 2.0)], "acier_p", 14, tuple(ax), 18)]
    L += [net(x, 0) for x in cabochon(tuple(c + ax * 1.2), 1.6, 1.6, "laiton_o", None, tuple(ax), .7, 9)]
    o += tags(L, "chest")


def boite_sardines(c, n, s=1.0):
    """Une boite de sardines a moitie ouverte, sa clef encore dessus."""
    c, n = np.asarray(c, float), unit(n)
    u = unit(np.cross((0, 0, 1), n))
    z = np.cross(n, u)
    L = [poutre([c - u * 4.4 * s, c + u * 4.4 * s], [2.7 * s], [1.1 * s], "acier_p", tuple(n), 6, 14, 4, 20), poutre([c - u * 1.2 * s + n * .8 * s, c + u * 4.1 * s + n * .8 * s], [2.4 * s], [.55 * s], "jaune_p", tuple(n), 6, 12, 3, 20)]
    a = np.linspace(0, TAU * 1.6, 22)
    k = np.linspace(1.5, .6, 22)
    G = np.stack([c - u * 1.6 * s + n * 2.2 * s + np.outer(np.cos(a) * k * s, u) + np.outer(np.sin(a) * k * s, n) + z * e * 2.5 * s for e in (-1, 0, 1)], 0)
    L.append(coque(G, "acier_p", None, tuple(c - u * 1.6 * s + n * 2.2 * s), .15, .2, .05, .05, 0, 20, 3, False, (0, 0, 0, 0), True, angle=30))
    L += [net(tube([c - u * 1.6 * s + n * 2.2 * s - z * 3.0 * s, c - u * 1.6 * s + n * 2.2 * s + z * 4.2 * s], [.28, .28], 5, M["laiton_o"]), 20), anneau_(c - u * 1.6 * s + n * 2.2 * s + z * 5.2 * s, u, z, 1.0 * s, .26 * s, "laiton_o", 13, 5)]
    return L


def arete(c, d, l=8.0):
    """Une arete de poisson en pendeloque."""
    c, d = np.asarray(c, float), unit(d)
    u = unit(np.cross(d, (0, 1, 0)))
    L = [net(tube([c, c + d * l], [.26, .20], 5, M["croc"]), 20), net(pointe([c - d * .2, c - d * 1.6 + u * .1, c - d * 2.8], 1.25, .3, "croc", 6, 6, ((0, 1, 0), .5), [.7, 1, .35]), 16)]
    for i in range(5):
        p = c + d * (1.2 + i * 1.2)
        r = 1.9 - .26 * i
        L.append(net(tube([p - u * r + d * r * .5, p, p + u * r + d * r * .5], [.05, .20, .05], 4, M["croc"]), 20))
    L.append(net(tube([c + d * l + u * 1.5 + d * 1.6, c + d * l, c + d * l - u * 1.5 + d * 1.6], [.06, .30, .06], 4, M["croc"]), 20))
    return L


# ------------------------------------------------------------------ Le champion
def dessins():
    x, y, pl = plan2(768)
    X = np.abs(x)
    T = poly2(X, y, [(0, .36), (.34, .40), (.62, .92), (.80, .22), (.74, -.20), (.40, -.62), (0, -.74)])
    A = pl(np.abs(T + .02) - .045)
    d = np.hypot((X - .36) / .23, (y - .06) / .24) - 1
    A = np.maximum(A, pl(d * .2) * (1 - pl(np.hypot((X - .36) / .05, (y - .06) / .20) * .1 - .1)))
    for i in range(3):
        A = np.maximum(A, pl(ligne2(X, y, [(.22, -.30 - .06 * i), (.98, -.18 - .19 * i)], .020)))
    A = np.maximum(A, pl(poly2(X, y, [(0, -.32), (.10, -.22), (-.1, -.22)])))
    motif("chat", A)
    rayures("cotes", ((.5, .22),))
    rayures("filet_j", ((.30, .07), (.70, .07)), 1)
    x, y, aa = toile_(512, 1.0)
    a, b = (x * 3) % 1, (y * 5) % 1
    motif("briques", np.maximum(np.clip((.035 - np.abs(((y * 6) % 1) - .5) * .5) / aa * .4, 0, 1), np.clip((.03 - np.abs((((x * 3) + .5 * (np.floor(y * 6 + .5) % 2)) % 1) - .5) * .5) / aa * .4, 0, 1)) * .8)


def champion56():
    reset()
    rig("Manny")
    dessins()
    taches("usure", 6)
    taches("cendres", 11, lo=.35, hi=1.0)
    mats3(suie=S_((.090, .080, .076), lo=.5, hi=1.9), suie_t=S_((.150, .130, .112)), cire=((.620, .400, .012), dict(rough=.36, lo=.45, hi=1.4, edge=1.2, scale=.05, ao=7, bump=.05, cavity=.9)), gilet=S_((.150, .092, .055), lo=.55, hi=1.6), jersey=S_((.250, .235, .215), lo=.6, hi=1.4), pant=S_((.085, .080, .090), lo=.55, hi=1.7),
          bonnet=S_((.115, .108, .118), lo=.5, hi=1.7), bonnet_b=S_((.075, .070, .080), lo=.5, hi=1.8), jaune_l=S_((.720, .460, .018), lo=.6, hi=1.35), jaune_p=((.700, .440, .015), dict(rough=.42, metal=.2, edge=2.2, scale=.05, ao=5, bump=.10, cavity=.9)), mitaine=S_((.660, .410, .016), lo=.55, hi=1.35), bande=S_((.230, .200, .170)), corde_o=S_((.420, .310, .170)),
          jonc=((.330, .215, .095), dict(rough=.45, edge=1.5, scale=.08, ao=4, bump=.06, cavity=.9)), fil=S_((.560, .500, .400)), cuirb=CUIR_((.135, .066, .034)), truffe=((.170, .085, .090), dict(rough=.25, edge=1.1)), moustache=S_((.700, .690, .670)), croc=((.620, .570, .460), dict(rough=.35, edge=1.3)), iris=((1.0, .62, .010), dict(glow=1, emis=.45)), eclat=GLOW_((1, 1, 1)))
    matieres_()
    M["crin"].diffuse_color = (.10, .10, .13, 1)
    brode("suie", "usure", 26.0, (.040, .036, .040), None, .0, .75)
    brode("suie", "cendres", 34.0, (.215, .200, .192), None, .0, .45)
    brode("cire", "cendres", 24.0, (.240, .150, .020), None, .0, .7)
    brode("gilet", "usure", 16.0, (.070, .040, .028), None, .0, .6)
    brode("jersey", "cotes", 1.5, (.150, .138, .128), None, .0, .6)
    brode("bonnet", "cotes", 1.9, (.055, .050, .058), None, .0, .65)
    brode("bonnet_b", "filet_j", 4.6, (.720, .460, .018), None, .0, .92)
    brode("bonnet_b", "cotes", 1.9, (.045, .040, .048), None, .0, .4)
    brode("mitaine", "cotes", 1.3, (.420, .240, .010), None, .0, .6)
    brode("mitaine", "cendres", 14.0, (.180, .110, .030), None, .0, .6)
    brode("pant", "briques", 9.0, (.140, .130, .140), None, .0, .45)
    brode("pant", "usure", 18.0, (.040, .038, .046), None, .0, .6)
    brode("bande", "usure", 9.0, (.100, .085, .075), None, .0, .7)
    bd.PLANS.clear()
    bd.PLANS.update(suie=6.5, pant=5.5, gilet=5.5, cuirb=5.0)
    o = []
    k = Chair(o, "homme", {"chest": .78, "clav": .86, "neck": .98, "spine": .74, "upper": .76, "fore": .84, "mi": .88, "hand": .96, "thigh": .76, "shin": .78})
    carrure(k, 2.0, 1.0)
    v, T = tete()
    tv, D = k.vt, k.T
    nn = lambda p: (p - (0, -1.0, p[2])) * (1, 1, 0)
    # Cou : fourrure noire, medaillon blanc
    cou = k.peau(TRONC + TETE, lambda p: (p[:, 2] < E0[2] - 10.6 + .5 * np.clip(p[:, 1] - E0[1] - 1, 0, 6)) & (p[:, 2] > 141) & (np.abs(p[:, 0]) < 14), "crin", nom="cou")
    apply_mod(cou, "DECIMATE", ratio=.18)
    T.append(tag(net(pelage(cou, lambda p: np.tile(SUIE * 1.4, (len(p), 1))), 24), "auto"))
    a = np.linspace(-PI, PI, 17)[:-1]
    T += fourrure_(np.stack([np.sin(a) * 6.6, .8 - np.cos(a) * 7.2, 157.6 - 1.2 * np.cos(a)], 1), lambda p: A3(p[0], p[1] - .8, 0), 5.2, 5, 36, .92, tuple(SUIE * 1.4), tuple(CENDRE), seed=9, base=2.3, a0=2.4, a1=-.6, ferme=True)
    g = np.random.default_rng(2)
    K = []
    for i in range(34):
        x, z = g.normal(0, 2.0), g.uniform(139, 152)
        p = tv.onto(D, [(x, 0, z)], (0, -1, 0), 1.6)[0]
        l = g.uniform(3.4, 5.6)
        K.append(([p + (0, .8, 1), p + (0, -.8, -l * .3), p + (-x * .1, -1.1, -l * .65), p + (-x * .25, -.5, -l)], .85, CENDRE if abs(x) > 2.2 else BLANC * .55, POUSSE if abs(x) > 2.2 else BLANC, (x * .1, -1, .2)))
    T.append(tag(poils(K), "chest"))
    # Tricot echancre, gilet de cuir lace, rapiece
    q = peau_torse(k, "jersey", 92, 147, 21, 12, .7, .40)
    o.append(repere_etoffe(q))
    sur = lambda z: np.interp(z, [84, 100, 118, 132, 146], [-.62, -.34, -.16, .10, .62])
    sous = lambda z: np.interp(z, [84, 100, 118, 132, 146], [.20, .26, .14, -.10, -.62])
    q, G = croisee(D, tv, 145.5, 86.0, sur, sous, "gilet", "suie_t", "suie", 1.3, (1.6, 2.0), 6, .6, lambda u: 5.0 * np.exp(-((u - .06) / .05) ** 2) * -1, taille=100.0, seed=4, bord=.8, dessus=.9)
    o.append(q)
    for z_ in (128, 120.5, 113, 105.5):                                            # brandebourgs de ficelle
        p, r_ = (tv.onto(D, [(x, 0, z_)], (0, -1, 0), 3.4)[0] for x in (-3.8, 2.8))
        o.append(tag(net(tube(spline([p, (p + r_) / 2 + (0, -.6, .9 * (-1) ** int(z_)), r_], 9), .42, 5, M["corde_o"]), 24), "auto"))
        o += bouton(r_ + (0, -.2, 0), (0, -1, .1), .95, "laiton_o", "auto")
    # Le manteau de ramoneur, beaucoup trop long, double de cire jaune
    tr = lambda z: np.interp(z, [18, 60, 99, 125, 148], [-1.02, -.86, -.66, -.60, -.74])
    tl = lambda z: np.interp(z, [18, 60, 99, 125, 148], [.92, .78, .62, .58, .74])
    dc = dechire(30, 5, (0, 5.5), 6)
    q, G = manteau(D, tv, 147.5, 19.0, tr, tl, "suie", "suie_t", "cire", 3.0, (8.0, 14.0), 9, 3.4, lambda u: dc(u) + 7.0 * np.exp(-((u - .5) / .05) ** 2), taille=101.0, seed=7, bord=1.3, nu=100, nv=36, cotes=(0, 1, 1, 1), wave=.50)
    o.append(q)
    q, _ = manteau(D, tv, 151.0, 137.5, lambda z: -.80 + .010 * (z - 144), lambda z: .80 - .010 * (z - 144), "suie", "suie_t", "cire", 4.3, (1.0, 2.2), 7, .9, lambda u: 2.4 * np.abs(np.sin(u * 17)) ** 2 + 3.5 * np.exp(-((u - .30) / .03) ** 2), taille=152.0, seed=9, bord=1.0, nu=84, nv=9, cotes=(0, 1, 1, 1))
    o.append(tag(q, "auto"))                                                       # petite pelerine d'epaules
    ID = lambda L, w=.42: [etiquette(x, lambda P: (np.where(P[:, 2] > 99, H.ID["auto"], H.ID["skirt"]), .50 * np.clip((101 - P[:, 2]) / 82, 0, 1) ** 1.4)) for x in L]
    a0, b0 = float(tr(128)), float(tl(128)) - TAU
    centre_sur("suie", "chat", G, (-PI + .30 - a0) / (b0 - a0), (147.5 - 58.0) / 128.5, 30.0, (.700, .440, .020), force=.8)      # le chat, peint au pochoir au bas du dos
    for u_, v_, w_, h_, m_, a_ in ((.20, .62, 6.0, 7.0, "pant", .12), (.34, .84, 5.0, 6.0, "gilet", -.12), (.74, .80, 6.5, 6.0, "cire", .10), (.84, .58, 5.0, 6.0, "pant", -.08), (.56, .30, 4.6, 5.0, "gilet", .16)):
        o += ID(cousu(G, u_, v_, w_, h_, .5, m_, None, "carre", a_, points="fil", sur=q))
    for u_ in (.30, .46, .70):
        P = bil(G, np.full((1, 30), u_), np.linspace(.08, .94, 30)[None])[0]
        o += ID([tirets(P + unit(nn(P[0]) if False else (P - (0, -1.0, 0)) * (1, 1, 0)) * .95, nn, "fil", 2.6, 1.5, .18)])
    P = np.array([bil(G, np.array([[(-PI + x - a0) / (b0 - a0)]]), np.array([[(147.5 - 106.0) / 128.5]]))[0, 0] for x in np.linspace(-1.0, 1.0, 13)])
    P = P + unit((P - (0, -1.0, 0)) * (1, 1, 0)) * 1.4
    o.append(ruban(P, 1.9, "cuirb", None, (0, 0, 1), "auto", 0, .5, .3, 18, [1] * 4, dehors=(0, 0, 106)))
    o += tags(boucle4(P[6] + (0, .9, 0), (0, 1, 0), (0, 0, 1), 4.2, 3.6, "laiton_o", .45), "auto")
    for j_, n_ in ((3, 4), (-4, 4)):                                              # gros boutons depareilles
        for i in range(n_):
            p, n = dessus(G, 7 + 4 * i, j_, 1.1)
            o += bouton(p, n, 1.35, ("laiton_o", "jaune_p", "acier_p", "laiton_o")[i], "auto")
    o.append(col_montant(143.6, 159.6, 11.6, 13.4, "suie", "suie_t", .4, 1.30, 1.0, .8, 1.0, "neck", lambda u: 1.4 * np.abs(2 * u - 1) ** 2 - 8.5 * np.abs(2 * u - 1) ** 9 + 1.0 * np.sin(u * 9), 46, "cire", evase=.7))
    # Manches trop longues, revers jaunes
    ml = fourreau(k.b, k.a, (-.12, 1.13), ([-.12, .2, .60, .85, 1.02, 1.13], [8.0, 8.4, 8.5, 8.6, 8.0, 3.8]), "suie", None, 6, 1.0, 26, 44, fronce=((.0, .10, 40, .9), (.5, .1, 30, .6)), seed=8, nv=20)
    k.membre(couture_sur(ml, k.b, k.a, 2.7, .1, .95, pas=2.3, l=1.4), "auto")
    k.membre(ml, "auto")
    k.membre(fourreau(k.c, k.b, (.06, 1.12), ([.06, .3, .7, 1.12], [9.0, 8.4, 7.8, 7.6]), "suie", None, 6, 1.0, 20, 44, fronce=((.9, .12, 40, .9), (.35, .12, 34, .8)), seed=9, dos=True, nv=16), "lowerarm_l")
    k.membre(fourreau(k.c, k.b, (.02, .30), ([.02, .18, .30], [9.8, 9.9, 9.2]), "cire", "suie_t", 3, .5, 10, 44, .7, .8, (1, 1), seed=2, dos=True, nv=7), "lowerarm_l")
    for q in cousu(gaine_grille(k.vb, k.A, k.b, k.a, 3.0), (1.6 + PI) / TAU, .86, 4.4, 5.0, .4, "gilet", None, "carre", .1, tuple((k.a + k.b) / 2), points="fil", sur=ml):
        k.membre(q, "auto", "r")
    # Epaule gauche : coussin de cuir ou frotte la corde
    vb = k.vb
    R_ = np.maximum(np.hypot((vb.X - k.a[0] - .4) / 8.4, (vb.Y - k.a[1]) / 8.0) * 8.0 - 8.0, k.a[2] - 1.5 - vb.Z)
    k.membre(tailler(plaque(vb, k.A, 4.2, 5.4, R_, "cuirb", 1500, .4), 3.6, .7), "pad_l", "l")
    # Mains : mitaines de laine, griffes
    for c_ in (-1, 1):
        q = main_(k, -1, "mitaine", None, .22, .42)
        if c_ > 0:
            setV(q, getV(q) * (-1, 1, 1))
            q.data.flip_normals()
            bpy_normales(q)
        o.append(tag(net(repere_etoffe(q), 24), "hand_l" if c_ > 0 else "hand_r"))
        for z, g_ in ((2.85, 1.0), (.85, 1.05), (-1.25, 1.0), (-3.2, .88)):
            o.append(to_hand(pointe([(-3.6 * g_, -1.4 * g_, z), (-1.6 * g_, -3.4 * g_, z), (.2, -4.1 * g_, z), (1.9, -3.9 * g_, z - .1)], .92, .04, "croc", 8, 6, None, [1.1, 1, .75, .04], 20), c_))
    # Corde en bandouliere : quatre tours
    for i, (dx, of, sd) in enumerate(((-2.6, 5.2, 0), (-.8, 5.8, 1), (1.0, 5.4, 2), (2.8, 5.0, 3))):
        q, pt = baudrier(tv, D, (.5, -1.0, 121), (.62, 0, 1.0), 1.2, of, "cuirb")
        bpy.data.objects.remove(q)
        P = np.array([pt(a_, dx + .6 * math.sin(a_ * 2 + sd))[0] for a_ in np.linspace(-PI, PI, 40, endpoint=False)])
        P = np.concatenate([P, P[:1]])
        o += tags([net(x, 26) for x in corde(P, .80, "corde_o", n=74, seg=5)], "auto")
    # Ceinture de corde, outils, boite de sardines
    for z_, of in ((99.6, 2.6), (97.2, 2.9)):
        P = enroule(tv, D, (0, -1.2, 70), (0, -1.2, 170), np.linspace(-PI, PI, 40, endpoint=False)[None], np.full((1, 40), (z_ - 70) / 100), of, 30, 1.2, True)[0]
        o += tags([net(x, 26) for x in corde(np.concatenate([P, P[:1]]), .80, "corde_o", n=70, seg=5)], "pelvis")
    p = tv.onto(D, [(-7.5, 0, 98)], (0, -1, 0), 4.4)[0]
    for i, l in enumerate((16, 12)):
        P = [p, p + (.6 - 1.4 * i, -1.6, -l * .3), p + (.2 - 1.8 * i, -1.9, -l * .7), p + (.6 - 2.0 * i, -1.5, -l)]
        o += tags([net(x, 26) for x in corde(P, .75, "corde_o", n=18, seg=5)], "skirt", .2)
        o.append(tag(net(H.blob(tuple(P[-1]), (1.3, 1.3, 1.5), "corde_o", sub=2), 20), "skirt", .2))
    n_ = unit(A3(.34, -1, 0))
    p = tv.onto(D, [(6.2, 0, 93.5)], tuple(n_), 4.6)[0]
    o += tags(boite_sardines(p, n_, .95), "pelvis", .05)
    o += tags(arete(tv.onto(D, [(1.2, 0, 96)], (0, -1, 0), 4.6)[0] - (0, 0, 2.4), (.05, 0, -1), 7.5), "pelvis", .08)
    for x, m_ in ((-3.8, "acier_p"), (-.6 - 10.5, "acier_o")):                       # raclette et brosse
        q = tv.onto(D, [(x, 0, 95)], (0, -1, 0), 4.6)[0]
        o += tags([net(tube([q + (0, 0, 5), q + (0, 0, -7)], [.7, .8], 6, M["jonc"]), 22), poutre([q + (0, 0, -7), q + (0, 0, -8.5), q + (0, 0, -12)], [.8, 2.2, 2.6], [.7, .6, .25], m_, (0, -1, 0), 4, 8, 4, 18)], "pelvis", .06)
    herisson(o)
    # Queue maigre, cassee, qui sort par un trou reprise du manteau
    P = [(0, 8, 90), (3, 22, 86), (11, 35, 76), (24, 43, 74), (36, 45, 84), (42, 41, 99), (38, 38, 112), (43, 37, 121)]
    o += toison(P, (2.6, 2.7, 2.7, 2.6, 2.7, 2.8, 2.6, 1.0), lambda s_: SUIE * 1.4 + (CENDRE - SUIE * 1.4) * max(0, s_ - .75) * 3, 7.6, 46, 12, .80, 3, .15, wave=lambda V: .5 * np.clip((V[:, 1] - 12) / 30, 0, 1) ** 1.3)
    c = A3(1.0, 19.5, 87.0)
    a = np.linspace(0, TAU, 21)
    o.append(tag(net(tube(c + np.stack([np.cos(a) * 4.4, 0 * a + .5 * np.cos(a), np.sin(a) * 4.8], 1), .85, 6, M["jaune_l"]), 24), "skirt", .06))
    P = spline(np.array(P0 := [(42, 41, 99), (40, 39.5, 105.5), (38, 38, 112)], float), 5)
    # Pantalon de grosse toile, genoux rapieces ; chiffons aux pieds, pour le silence
    A_, H_ = k.p + (0, 0, 13), k.h + A3(.4, 0, 0)
    jb = fourreau(A_, H_, (0, 1), ([0, .10, .30, .48, .64, .82, 1], [7.4, 7.2, 7.4, 7.8, 8.4, 9.2, 9.6]), "pant", None, 7, 1.3, 34, 54, fronce=((.06, .08, 44, 1.1), (.45, .07, 36, .8), (.93, .08, 40, .7)), seed=3, nv=28)
    for a_ in (1.57, PI - .15):
        k.membre(couture_sur(jb, A_, H_, a_, .08, .95, pas=2.1, l=1.25), "auto")
    pieces_jambe(k, jb, [(.10, 51, 5.0, 5.8, "gilet", None, "carre", .10, "l"), (-.05, 53, 4.6, 5.4, "cire", None, "carre", -.05, "r"), (.3, 72, 4.0, 4.6, "suie", None, "carre", .12, "r"), (2.8, 40, 4.0, 4.8, "jersey", None, "carre", -.14, "l")], A_, H_)
    k.membre(jb)
    k.membre(fourreau(A_, H_, (-.05, .06), ([-.05, .0, .06], [7.9, 8.5, 8.3]), "suie_t", "pant", 2, .4, 8, 40, .7, .5, (1, 1), seed=5, dos=True, nv=6), "calf_l")
    F = chausse(k, "cuirb", "sombre", 15, 0, 1.05)
    semelle(k, F, "sombre", 1.8)
    vj = k.vj
    for q in bandage(vj, F, k.p + (0, 0, -2), k.p + (0, 0, 14), .05, .95, 6, 1.6, "bande", .5, 7, r=16):
        k.membre(q, "calf_l")
    for y_, w_ in ((-4.5, 1.5), (-8.0, 1.5), (-11.0, 1.3)):                       # chiffons croises sur le pied
        k.membre(tailler(plaque(vj, F, .35, 1.0, np.maximum(np.abs(vj.Y - y_ + .35 * (vj.Z - 4) * (1 if y_ > -5 or y_ < -10 else -1)) - w_, .3 - vj.Z), "bande", 700, .3), 2.6, .6), "foot_l")
    for i in range(4):
        x = (i - 1.5) * 1.7
        p = k.e + A3(x + .2, -5.4 + .28 * x * x, 2.0)
        k.membre(net(pointe([p, p + (x * .1, -2.4, .3), p + (x * .15, -4.4, -1.6)], .85, .05, "croc", 7, 6), 18), "foot_l")
    allege(o, ("cuirb",), .5)
    allege(o, ("suie", "gilet", "pant"), .78)
    leger(o, ("corde_o",), .55)
    o += pour_arme(griffes_acier())
    o += [to_hand(q, 1) for q in grappin()]
    r0 = monde(np.array([[0, 0, -18.0]]), 1)[0]                                      # la corde du grappin, lovee sous la main
    P = [r0, r0 + (1.0, 1.0, -4)]
    for i in range(30):
        b = i / 30 * TAU * 2.6
        P.append(r0 + A3(math.sin(b) * 1.2 + 1.2 + .05 * i, 1.0 - math.sin(b) * 5.2, -13.0 + math.cos(b) * (9.0 + .6 * math.sin(b * .5))))
    P.append(r0 + (2.5, 5.0, -30))
    o += tags([net(x, 26) for x in corde(P, .62, "corde_o", n=90, seg=5)], "hand_l")
    log("corps")
    return o, T


if __name__ == "__main__":
    principal2(globals())
