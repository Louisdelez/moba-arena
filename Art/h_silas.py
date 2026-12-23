"""Silas, le Fossoyeur d'Argent : chasseur de revenants des cimetieres de Noctaine, arbalete-cercueil a deux arcs (voir CHAMPIONS.md, 19).

Lancer : blender -b --factory-startup -P Art/h_silas.py -- croquis19 | champion19 | arme19
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from heros4 import *
from armes import acier_, bagues, braise_, courbe, filet_, miroir, poignee, ruban_, tranche
from h_marla import baudrier, gaine, motif, seul, tendre, tourne, tournee, trouer, voir

brancher(sys.modules[__name__])

TEINT = (.580, .455, .420)
CENDRE, GIVRE = A3(.250, .265, .300), A3(.640, .690, .780)


# ------------------------------------------------------------------ Outils
def chaine(P, r, mat="argent", seg=4, pas=1.55):
    """Chaine a maillons alternes le long de P."""
    P = np.asarray(P, float)
    n = max(4, int(np.linalg.norm(np.diff(spline(P, 40), axis=0), axis=1).sum() / (r * pas)))
    P = spline(P, n)
    out = []
    for i in range(n - 1):
        d = unit(P[i + 1] - P[i])
        u = unit(np.cross(d, (.95, .3, .1) if i % 2 else (.1, .95, .3)))
        out.append(net(tube([(P[i] + P[i + 1]) / 2 + d * math.sin(a) * r * 1.15 + u * math.cos(a) * r * .70 for a in np.linspace(0, TAU, 9)], r * .30, seg, M[mat]), 24))
    return out


def boite(C, z0, z1, b, mat, axe=(0, 1, 2), angle=14):
    """Prisme a bords biseautes : C = contour (a, b), entre z0 et z1. axe = ordre des coordonnees."""
    C = np.asarray(C, float)
    m = len(C)
    e = np.roll(C, -1, 0) - C
    n = np.stack([e[:, 1], -e[:, 0]], 1) / np.linalg.norm(e, axis=1)[:, None]
    if (n * (C - C.mean(0))).sum() < 0:
        n = -n
    q = n + np.roll(n, 1, 0)
    I = C - q / np.maximum((q * n).sum(1), .3)[:, None] * b
    V = np.concatenate([np.c_[I, np.full(m, z0)], np.c_[C, np.full(m, z0 + b)], np.c_[C, np.full(m, z1 - b)], np.c_[I, np.full(m, z1)]])
    F = [(r * m + i, r * m + (i + 1) % m, (r + 1) * m + (i + 1) % m, (r + 1) * m + i) for r in range(3) for i in range(m)] + [tuple(range(m)), tuple(range(3 * m, 4 * m))]
    W = np.empty_like(V)
    for i, a in enumerate(axe):
        W[:, a] = V[:, i]
    o = mesh("boite", W, F, M[mat])
    bpy_normales(o)
    return net(o, angle)


def cercueil(l, w0, w1, w2, k=.30):
    """Contour de cercueil : tete w0, epaules w1, pied w2, longueur l (tete vers +b)."""
    return [(w0, l / 2), (w1, l / 2 - l * k), (w2, -l / 2), (-w2, -l / 2), (-w1, l / 2 - l * k), (-w0, l / 2)]


def fiole(c, d, l, r, liquide="lueur"):
    """Fiole d'eau benite : verre plein de lumiere, collier et bouchon."""
    c, d = np.asarray(c, float), unit(d)
    p = lambda t: c + d * l * t
    return [net(tube([p(0), p(.06), p(.55), p(.68), p(.74)], [r * .6, r, r, r * .55, r * .42], 8, M[liquide]), 16), net(tube([p(.70), p(.80)], [r * .72, r * .72], 8, M["argent"]), 22), net(tube([p(.80), p(1.0)], [r * .46, r * .55], 7, M["bois"]), 22),
            net(tube([p(.16), p(.24)], [r * 1.16, r * 1.16], 8, M["argent"]), 22)]


# ------------------------------------------------------------------ Matieres
def matieres_():
    mats3(manteau=((.118, .142, .200), dict(soie=1)), manche=((.118, .142, .200), dict(soie=1)), doublure=((.030, .060, .150), dict(soie=1)), pelerine=((.062, .078, .120), dict(soie=1)), echarpe=((.024, .024, .034), dict(soie=1)), gilet=((.034, .044, .080), dict(soie=1)), toile=((.050, .050, .062), dict(soie=1)), linge=((.400, .400, .410), dict(soie=1)), bleu=((.060, .140, .360), dict(soie=1)),
          chapeau=((.050, .052, .066), dict(rough=.70, edge=1.7, scale=.06, ao=7, bump=.12, cavity=.9)), cuirb=((.080, .060, .056), dict(rough=.5, edge=1.8, scale=.07, ao=6, bump=.1, cavity=.9)), botte=((.046, .038, .042), dict(rough=.44, edge=1.9, scale=.07, ao=6, bump=.12, cavity=.9)),
          argent=((.430, .470, .570), dict(rough=.27, metal=1.0, edge=2.0, scale=.05, ao=5, bump=.05, cavity=.95)), cire=((.560, .540, .480), dict(rough=.5, edge=1.0, cavity=.6)), lueur=((.10, .34, .90), dict(glow=1)), flamme=((.80, .92, 1.0), dict(glow=1)), eclat=((1.0, 1.0, 1.0), dict(glow=1)))
    y, x = np.meshgrid((np.arange(512) + .5) / 256 - 1, (np.arange(512) + .5) / 256 - 1, indexing="ij")
    lune = (np.hypot(x, y) < .52) & (np.hypot(x - .20, y - .14) > .44)            # croissants, clous et filets au bas du manteau
    clou = np.zeros_like(lune)
    for i in range(5):
        a = i * TAU / 5 + .3
        clou |= np.hypot(x - .24 - .17 * math.cos(a) * (i % 2 + .6), y - .16 - .17 * math.sin(a) * (i % 2 + .6)) < .045
    bout = (np.abs(np.abs(x) - 1) < .06) & (np.abs(y) < .55) | (np.abs(np.abs(x) - 1) < .20) & (np.abs(y - .22) < .06)
    motif("lunes", (lune | clou | bout).astype(np.float32))
    brode("manteau", "lunes", 15.0, (.430, .570, .860), (1.0, 14.8), .3, .95, .6)
    brode("gilet", "asanoha", 3.4, (.20, .26, .40), None, .4, .6)
    brode("bleu", "vagues", 5.0, (.30, .42, .66), None, .3, .5)
    acier_("tranchant", (.460, .500, .590), rough=.18, lo=.78, hi=1.30)
    acier_("corps", (.040, .048, .076), rough=.32)
    acier_("argent_a", (.480, .530, .640), rough=.24)
    acier_("ebene", (.026, .026, .038), metal=.2, rough=.34)
    braise_("lune_b", (.30, .56, 1.0))
    braise_("lune_c", (.84, .93, 1.0))
    M["argent"].diffuse_color, M["crin"].diffuse_color = (.60, .65, .75, 1), (.5, .55, .6, 1)


# ------------------------------------------------------------------ L'arbalete
def derniere_demeure():
    """Arbalete de poing a deux arcs superposes ; le magasin est un petit cercueil d'argent, la baionnette une beche."""
    L = []
    # Fut et poignee
    L.append(poutre([(0, 20, 7.0), (0, 8, 7.6), (0, -12, 8.0), (0, -46, 8.6)], [1.7, 2.6, 2.8, 2.2], [2.4, 3.0, 2.6, 2.0], "ebene", (0, 0, 1), 3.6, 12, 14, 20))
    L.append(poutre([(0, 1.4, 6.5), (0, .4, 2.0), (0, .4, -4.0), (0, 2.4, -10.0)], [2.0, 1.75, 1.9, 2.2], [3.0, 2.3, 2.4, 2.9], "ebene", (0, 1, 0), 3.0, 12, 14, 24))
    for z in (3.8, 1.1, -1.6, -4.3):
        L.append(poutre([(0, .4, z + .95), (0, .4, z - .95)], [2.15], [2.7], "cuirb", (0, 1, 0), 3, 12, 3, 22))
    L.append(croissant3((0, 2.8, -13.2), 3.6, 1.8, "argent_a", None, 2.3, 1.6, "yz"))
    L.append(net(H.blob((0, 2.4, -10.4), (2.6, 3.2, 1.3), "argent_a", sub=2), 22))
    L.append(net(tube(spline([(0, -4.2, 5.4), (0, -8.4, 1.6), (0, -6.6, -3.6), (0, -1.6, -6.8)], 14), .62, 6, M["argent_a"]), 22))
    L += tranche([(0, -1.8, 4.6), (0, -4.0, 2.0), (0, -2.8, -.8)], [(0, .9), (1, .15)], [(0, .9), (1, .15)], .6, [(-1, .2, "tranchant"), (0, 1, "tranchant"), (1, .2, None)], 8)
    for s in (1, -1):                                                             # platines gravees
        L += tranche([(s * 2.7, 15, 7.2), (s * 2.95, 4, 7.6), (s * 2.95, -14, 8.0), (s * 2.4, -30, 8.4)], [(0, 1.6), (.35, 2.4), (.7, 1.9), (1, 0)], [(0, 1.6), (.35, 2.4), (.7, 1.9), (1, 0)], [(0, .5), (1, .35)], [(-1, .3, "argent_a"), (-.72, 1, "corps"), (.72, 1, "argent_a"), (1, .3, None)], 22)
        t = np.linspace(0, 1, 20)
        L.append(net(tube(np.stack([np.full(20, s * 3.5), 9 - 26 * t, 7.5 + .6 * t + 1.1 * np.sin(t * PI * 3.2) * (1 - t * .6)], 1), np.interp(t, [0, .1, .8, 1], [.05, .24, .20, .03]), 4, M["argent_a"]), 30))
        # Deux rails cote a cote, un carreau sur chacun
        x = s * 3.4
        L.append(poutre([(x, 10, 11.0), (x, -50, 11.4)], [1.5], [.9], "corps", (0, 0, 1), 4, 8, 6, 20))
        for e in (1, -1):
            L.append(net(tube([(x + e * 1.35, 9, 12.0), (x + e * 1.35, -50.5, 12.4)], .30, 4, M["argent_a"]), 24))
        L.append(poutre([(x, -46.5, 11.2), (x, -49.5, 11.3)], [2.2, 2.0], [1.7, 1.6], "argent_a", (0, 0, 1), 4, 8, 3, 18))
        L.append(net(tube([(x, -8, 13.0), (x, -52, 13.4)], .62, 6, M["argent_a"]), 24))
        for a in range(3):                                                        # pointe a trois ailes, lueur au coeur
            b = a * TAU / 3 + PI / 2
            n_ = A3(math.cos(b + PI / 2), 0, math.sin(b + PI / 2))
            L += tranche([(x, -50, 13.4), (x, -55, 13.5), (x, -64, 13.6)], [(0, .3), (.32, 2.3), (1, 0)], .02, [(0, .5), (1, .08)], [(0, 1, "lune_b"), (.55, .7, "tranchant"), (1, .04, None)], 10, nrm=n_)
        L.append(net(pointe([(x, -53, 13.45), (x, -58, 13.5), (x, -66, 13.6)], .85, .03, "lune_c", 7, 5, None, [.8, 1, .03]), 12))
    # Le cercueil : caisse, joint de lumiere, couvercle cloue
    cy = -4.0
    C = np.array(cercueil(34, 4.2, 6.9, 4.0)) + (0, cy)
    L.append(boite(C, 12.6, 16.2, .5, "ebene"))
    L.append(boite(C * (1.0, 1.0) * np.array((.93, .98)), 15.8, 17.4, .2, "lune_b"))
    L.append(boite(C * np.array((1.10, 1.03)), 17.0, 18.9, .7, "argent_a"))
    L.append(boite((C - (0, cy)) * np.array((.80, .88)) + (0, cy), 18.5, 19.7, .5, "corps"))
    for x, y in (C - (0, cy)) * np.array((.94, .95)) + (0, cy):
        L.append(net(H.blob((x, y, 19.0), (.75, .75, .6), "argent_a", sub=1), 18))
    L.append(croissant3((0, cy + 4.5, 20.0), 3.5, 1.7, "argent_a", None, 2.4, .7, "xy"))
    L += [net(q, 22) for q in cabochon((0, cy + 4.5, 19.7), 1.25, 1.25, "lune_c", None, (0, 0, 1), .7, 12)]
    for i in range(3):
        L.append(boite([(-1.9 + .4 * i, cy - 3.2 - 2.6 * i), (1.9 - .4 * i, cy - 3.2 - 2.6 * i), (1.9 - .4 * i, cy - 4.1 - 2.6 * i), (-1.9 + .4 * i, cy - 4.1 - 2.6 * i)], 19.4, 20.0, .15, "argent_a"))
    for y in (cy + 11, cy - 13):                                                  # ferrures
        w = 6.2 if y > cy else 5.2
        L.append(poutre([(-w, y, 12.4), (-w * 1.03, y, 19.2), (w * 1.03, y, 19.2), (w, y, 12.4)], [1.0], [.45], "corps", (0, 1, 0), 4, 6, 14, 22))
    # Deux arcs : le grand devant, le petit derriere et plus haut
    for y0, z0, k_, w_, tip in ((-42.0, 9.2, 1.0, 3.2, 1.0), (-24.0, 6.4, .74, 2.7, .8)):
        for s in (1, -1):
            K = [(2.0, y0, z0), (11 * k_, y0 - 6.0 * k_, z0 + .3), (22 * k_, y0 - 5.0 * k_, z0 + .8), (32 * k_, y0 + 4.0 * k_, z0 + 1.2), (39 * k_, y0 + 13 * k_, z0 + 1.4), (45 * k_, y0 + 12.5 * k_, z0 + 1.2)]
            b = tranche(K, [(0, w_), (.3, w_ * .95), (.75, w_ * .58), (1, .1)], [(0, w_), (.3, w_ * .80), (.75, w_ * .50), (1, .1)], [(0, 1.7), (.6, 1.1), (1, .4)],
                        [(-1, .10, "tranchant"), (-.50, .9, "corps"), (-.16, 1.0, "argent_a"), (0, 1.15, "argent_a"), (.16, 1.0, "corps"), (.55, .9, "tranchant"), (1, .10, None)], 40, nrm=(0, 0, 1))
            Q = spline(np.array(K, float), 60)
            for t0 in (.16, .50):
                for t in np.linspace(t0, t0 + .07, 4):
                    p, d = Q[int(t * 59)], unit(Q[int(t * 59) + 1] - Q[int(t * 59) - 1])
                    e = np.cross(d, (0, 0, 1))
                    r_ = w_ * np.interp(t, [0, .3, .75], [1.05, 1.0, .66])
                    b.append(net(tube([p + e * math.cos(h) * r_ + A3(0, 0, 1) * math.sin(h) * 1.75 for h in np.linspace(0, TAU, 11)], .55, 4, M["cuirb"]), 25))
            for t, l in ((.30, 6.5), (.62, 5.0)):                                 # ergots : ailes de corbeau stylisees
                p, d = Q[int(t * 59)], unit(Q[int(t * 59) + 2] - Q[int(t * 59)])
                f = np.cross((0, 0, 1), d)
                b += tranche([p + f * w_ * .6 * -1, p - f * (w_ * .6 + l * .5) * 1 + d * l * .5, p - f * (w_ * .5 + l * .75) + d * l * 1.4], [(0, 1.5), (.5, 1.1), (1, 0)], [(0, 1.5), (.5, 1.1), (1, 0)], [(0, .8), (1, .1)], [(-1, .1, "tranchant"), (0, 1, "argent_a"), (1, .1, None)], 10, nrm=(0, 0, 1), angle=16)
            p = Q[52]
            b.append(net(tube([p + (0, 0, -1.2), p + (0, 0, 1.6)], [2.1 * tip, 2.1 * tip], 10, M["argent_a"]), 22))
            b.append(net(H.blob(tuple(p + (0, 0, 1.8)), (1.1 * tip,) * 2 + (.7,), "lune_c", sub=1), 0))
            yn, zn = (6.0, 13.6) if k_ == 1 else (12.0, 12.4)
            b.append(net(tube([p + (0, .8, .4), A3(3.4, yn, zn), A3(0, yn + .6, zn)], .34, 5, M["lune_b"]), 0))
            if s < 0:
                m_ = miroir(b, 0)
                for x in b:
                    bpy.data.objects.remove(x)
                b = m_
            L += b
        L.append(poutre([(-3.6, y0, z0), (3.6, y0, z0)], [2.2 * k_ + .8], [3.0 * k_ + .6], "argent_a", (0, 0, 1), 4, 10, 4, 20))
        L += [net(q, 22) for q in cabochon((0, y0 - 2.8 * k_ - .8, z0), 1.7 * k_, 1.7 * k_, "lune_c", "argent_a", (0, -1, 0), .9, 12, .6)]
    # Baionnette : une beche d'argent sous le fut
    L.append(poutre([(0, -34, 4.8), (0, -47, 3.4)], [1.1], [1.1], "corps", (0, 0, 1), 3, 8, 5, 22))
    L += tranche([(0, -46, 3.5), (0, -52, 2.8), (0, -62, 1.6), (0, -72, .4)], [(0, 2.0), (.12, 4.6), (.55, 4.8), (.8, 3.0), (1, 0)], [(0, 2.0), (.12, 4.6), (.55, 4.8), (.8, 3.0), (1, 0)], [(0, 1.1), (.6, .8), (1, .1)], [(-1, .06, "tranchant"), (-.62, .75, "argent_a"), (-.50, .95, "corps"), (0, .55, "corps"), (.50, .95, "argent_a"), (.62, .75, "tranchant"), (1, .06, None)], 26, nrm=(0, 0, 1))
    # Crosse courte : plaque de cercueil, chaine et cle
    L.append(boite(np.array(cercueil(9, 1.8, 2.9, 1.7)) + (0, 7.0), 19.0, 21.2, .6, "argent_a", (0, 2, 1)))
    L += chaine([(0, 2.8, -15.8), (.8, 5.0, -20), (1.0, 8.0, -24)], 1.35, "argent_a")
    k_ = A3(1.0, 8.6, -27.5)
    a = np.linspace(0, TAU, 13)
    L.append(net(tube(k_ + np.stack([0 * a, np.cos(a) * 1.9, np.sin(a) * 2.2], 1), .48, 5, M["argent_a"]), 22))
    L.append(net(tube([k_ - (0, 0, 2.0), k_ - (0, 0, 10.0)], .55, 5, M["argent_a"]), 22))
    for z in (7.2, 9.4):
        L.append(poutre([k_ - (0, 0, z), k_ - (0, 2.6, z)], [.5], [.8], "argent_a", (0, 0, 1), 4, 6, 2, 20))
    ruban_(L, (0, 20.5, 6), 20, 1.3, "bleu", None, 2, (.1, .6, -.8))
    return L


# ------------------------------------------------------------------ Le chapeau
def haut_de_forme():
    """Haut de forme cabosse, ruban d'argent, trois bougies qui brulent bleu sur le bord."""
    c, L = E0 + A3(0, 3.2, 6.8), []
    dc = dechire(26, 9, (0, 1.4), 2)

    def bord(u, v):
        a = TAU * u
        r = (8.4 + (8.6 - .20 * dc(u)) * v)
        z = 5.2 * np.abs(np.sin(a)) ** 2.4 * v ** 1.8 - 2.6 * np.abs(np.cos(a)) ** 2 * v ** 1.5 + .7 * np.sin(a * 3 + .6) * v ** 2
        return c[0] + np.sin(a) * r, c[1] - np.cos(a) * r * 1.13, c[2] + z
    L.append(coque(grille(bord, 9, 49)[:, :-1], "chapeau", "argent", tuple(c - (0, 0, 60)), .7, .7, .20, .14, 0, 48, 8, True, (0, 1, 0, 0), True, doublure="doublure", angle=22))

    def axe(v):                                                                    # le tuyau plie a mi-hauteur
        k = sstep(.42, .62, v)
        return np.stack([1.4 * v - 4.2 * k * v, 1.6 * v + 3.6 * k * v, 25.0 * v - 1.8 * k], -1)

    def tuyau(u, v):
        a = TAU * u
        r = np.interp(v, [0, .10, .30, .44, .52, .60, .80, .97, 1], [8.9, 8.6, 8.2, 8.5, 7.7, 8.6, 9.2, 10.2, 10.0])
        r = r * (1 - .13 * np.exp(-((((a - 2.2) % TAU) - .0) / .5) ** 2 - ((v - .72) / .12) ** 2)) + .22 * np.sin(a * 5 + v * 9) * np.exp(-((v - .52) / .10) ** 2)
        p = axe(v)
        t = .16 * sstep(.45, .65, v) * -1.6                                       # la moitie haute penche
        x, y = np.sin(a) * r, -np.cos(a) * r * 1.13
        return c[0] + p[..., 0] + x * np.cos(t), c[1] + p[..., 1] + y, c[2] + p[..., 2] - x * np.sin(t) + .5 * np.sin(a * 2) * v
    G = grille(tuyau, 20, 41)[:, :-1]
    q = coque(G, "chapeau", "argent", tuple(c + (0, 0, 12)), .6, .55, .16, .12, 0, 40, 20, True, (0, 0, 0, 0), True, doublure="sombre", angle=20)
    L.append(q)
    top = G[-1] if G[-1, :, 2].mean() > G[0, :, 2].mean() else G[0]
    m0 = top.mean(0)
    f = lambda u, v: np.moveaxis(m0 + (np.stack([np.interp(u, np.linspace(0, 1, 41), np.append(top[:, i], top[0, i])) for i in range(3)], -1) - m0) * np.interp(v, [0, .12, 1], [1.03, .96, .02])[..., None] + A3(0, 0, 1) * (np.interp(v, [0, .12, .5, 1], [.3, .9, -.6, -1.6]))[..., None], -1, 0)
    L.append(coque(grille(f, 6, 41)[:, :-1], "chapeau", "argent", tuple(m0 - (0, 0, 20)), .6, .7, .2, .14, 0, 40, 6, True, (1, 0, 0, 0), angle=22))
    a = np.linspace(0, TAU, 40, endpoint=False)[None]
    kk = np.linspace(1, -1, 4)[:, None]
    G2 = np.stack([c[0] + .15 + np.sin(a) * (9.15 - .12 * kk), c[1] + .2 - np.cos(a) * (9.15 - .12 * kk) * 1.13, c[2] + 3.1 + 2.1 * kk + .4 * np.sin(a)], 2)
    L.append(coque(G2, "bleu", "argent", tuple(c), .6, .45, .18, .12, -.3, 40, 4, True, (1, 1, 0, 0), angle=30))
    p = c + A3(-4.4, -10.2, 3.4)                                                   # epingle : croissant
    n_ = unit(A3(-.40, -1, .05))
    x = croissant3((0, 0, 0), 3.0, 1.5, "argent", None, 2.4, .8, "xz")
    L.append(place(x, tuple(p + n_ * .8), (0, 0, -22)))
    L += [net(x, 22) for x in cabochon(tuple(p + n_ * .4), 1.0, 1.0, "flamme", None, tuple(n_), .6, 10)]
    for i, (u, z) in enumerate(((.60, 11.5), (.66, 14.0), (.63, 16.6))):           # piece recousue
        b = [A3(*[float(q_) for q_ in tuyau(np.array(u + d), np.array(z / 25))]) for d in (-.030, .030)]
        o_ = unit((b[0] + b[1]) / 2 - c - (0, 0, z))
        L.append(net(tube([b[0] + o_ * .8, (b[0] + b[1]) / 2 + o_ * 1.4, b[1] + o_ * .8 + (0, 0, .8)], .34, 4, M["linge"]), 20))
    g = np.random.default_rng(4)
    for i, (u, v, h, r) in enumerate(((.165, .62, 6.6, 1.55), (.215, .60, 4.6, 1.35), (.262, .66, 8.0, 1.45))):       # bougies sur le bord gauche
        b = A3(*[float(q_) for q_ in bord(np.array(u), np.array(v))]) + (0, 0, .4)
        t_ = b + A3(.25, .2, h)
        L.append(net(tube([b - (0, 0, .6), b + (0, 0, .5), b + A3(.1, .1, h * .5), t_], [r * 1.7, r * 1.15, r, r * .95], 8, M["cire"]), 20))
        for j_ in range(5):
            q_ = j_ * TAU / 5 + i
            e = A3(math.cos(q_), math.sin(q_), 0)
            l = h * g.uniform(.3, .8)
            L.append(net(pointe([t_ + e * r * .85 + (0, 0, .15), t_ + e * r * 1.12 - (0, 0, l * .5), t_ + e * r * 1.10 - (0, 0, l)], .50, .3, "cire", 6, 5, None, [.6, .7, 1.0]), 18))
        L.append(net(tube([t_, t_ + (0, 0, 1.2)], .14, 4, M["noir"]), 0))
        L.append(net(pointe([t_ + (0, 0, .7), t_ + (.1, .2, 2.0), t_ + (-.2, .5, 3.6), t_ + (.2, 1.0, 5.6)], 1.05, .03, "lueur", 9, 6, None, [.45, 1, .62, .03]), 12))
        L.append(net(pointe([t_ + (0, -.35, .9), t_ + (.1, -.2, 2.0), t_ + (0, .1, 3.2)], .62, .03, "flamme", 6, 5, None, [.4, 1, .03]), 12))
    return [tag(x, "head") for x in tourne(L, c, (8, -5, 3))]


def pelle():
    """Pelle courte de fossoyeur, sanglee dans le dos : fer d'argent en haut a gauche, poignee en D."""
    L = []
    A_, B_ = A3(23.0, 21.5, 168.0), A3(-13.0, 21.0, 86.0)
    d = unit(A_ - B_)
    L.append(poutre([B_, (A_ + B_) / 2 + (0, 1.0, 0), A_], [1.45], [1.45], "bois", (0, 1, 0), 2.6, 9, 14, 20))
    n_ = A3(0, 1, 0)
    e = np.cross(d, n_)
    L += tranche([A_ - d * 3, A_ + d * 3, A_ + d * 12, A_ + d * 21, A_ + d * 27], [(0, 1.9), (.13, 2.1), (.17, 7.4), (.60, 8.0), (.80, 6.8), (1, 0)], [(0, 1.9), (.13, 2.1), (.17, 7.4), (.60, 8.0), (.80, 6.8), (1, 0)], [(0, 1.5), (.5, 1.0), (1, .15)],
                 [(-1, .06, "tranchant"), (-.80, .6, "argent_a"), (-.68, .95, "corps"), (-.12, .75, "argent_a"), (0, 1.5, "argent_a"), (.12, .75, "corps"), (.68, .95, "argent_a"), (.80, .6, "tranchant"), (1, .06, None)], 34, nrm=n_)
    for s in (1, -1):                                                              # rebord roule ou l'on pose le pied
        L.append(net(tube([A_ + d * 2.2 + e * s * 1.6, A_ + d * 2.6 + e * s * 7.6], [1.1, .95], 7, M["argent_a"]), 22))
    for t in (.0, 6.0):
        p = A_ - d * (1 + t)
        L.append(net(tube([p - d * 1.2, p + d * 1.2], [2.2, 2.2], 9, M["argent_a"]), 22))
    P = [B_ + d * 3, B_ - d * 2 + e * 4.6, B_ - d * 8 + e * 4.6, B_ - d * 8 - e * 4.6, B_ - d * 2 - e * 4.6, B_ + d * 3]
    L.append(net(tube(spline(P, 24), 1.15, 7, M["corps"]), 24))
    L.append(net(tube([B_ - d * 8 + e * 4.8, B_ - d * 8 - e * 4.8], 1.6, 8, M["cuirb"]), 24))
    for t in (.42, .62):                                                           # sangles
        p = B_ + (A_ - B_) * t
        L.append(net(tube([p - d * 1.3, p + d * 1.3], [2.1, 2.1], 9, M["cuirb"]), 22))
        L.append(poutre([p, p + A3(0, -6.0, 0)], [1.3], [1.0], "cuirb", (0, 0, 1), 4, 8, 3, 22))
    return [tag(q, "chest") for q in L]


def champion19():
    reset()
    rig("Manny")
    matieres_()
    bd.PLANS.clear()
    M["manche"].diffuse_color = M["manteau"].diffuse_color
    bd.PLANS.update(manteau=8.0, manche=7.0, pelerine=7.0, doublure=6.0, chapeau=6.0, gilet=4.5, toile=6.0, echarpe=4.5, botte=6.0)
    o = []
    k = Chair(o, "homme", {"chest": .96, "clav": .98, "spine": .92, "neck": .96, "upper": .92, "fore": .94, "mi": .94, "thigh": .93, "shin": .96})
    v, T = tete4(k, TEINT, dict(menton=(0, -.2, -.4), angle=(-.10, 0, -.10), joue=(-.35, .30, 0), pommette=(.10, -.25, .10), arcade=(0, -.35, -.18), racine=(0, -.20, 0), nez=(0, -.35, -.05)), 9000,
                 iris=(.42, .66, 1.0), brillant=2, sourcil=CENDRE * .55, levres=(.24, .13, .12), fronce=.48, epais=1.10, fard=(.075, .060, .085),
                 marques=[([(-4.9, 4.6), (-4.2, 2.6)], [.03, .15], (.62, .46, .42), .95, False), ([(-3.4, -1.0), (-3.0, -2.4)], [.13, .04], (.62, .46, .42), .95, False), ([(1.6, -1.7), (3.2, -2.3), (4.7, -1.9)], [.02, .08, .02], (.22, .13, .13), .7, True)])
    cap = v.nu - 1.0
    T.append(tag(tailler(crane_cheveux(v, CENDRE * .8, 7.4, 2.0, -7.4, .7, 0, 4.5, gonfle=.5), 2.6, .8), "head"))
    r = np.random.default_rng(5)
    for s in (1, -1):                                                          # cheveux raides, longs sur les cotes
        for i in range(8):
            a = .92 + i * .28
            x, y = s * math.sin(a), -math.cos(a)
            q = sur_crane(v, cap, [(x * .92, y * .9, .50), (x, y, .05), (x * .97, y * .97, -.40)], .3, 1.3, n=4)
            e = q[-1]
            l = 11 + 4 * math.sin(i * 1.7) + 5 * (i > 2) + r.uniform(-1, 2)
            T.append(tag(meche4(np.vstack([q, [e + (x * 1.0, y * 1.0 + .6, -l * .45), e + (x * 1.6 - s * .4, y * 1.4 + 1.6, -l)]]), 1.75 * r.uniform(.8, 1.2), CENDRE * r.uniform(.8, 1.3), GIVRE, 10, (.4, 1, 1, .8, .03), vrille=r.uniform(-.2, .2)), "hair" if i > 2 else "head"))
    # Foulard noir : couvre le nez et la bouche, puis fait le tour du cou
    TH = np.linspace(-PI, PI, 60, endpoint=False)[None]
    w = np.linspace(0, 1, 14)[:, None]
    a0, a1 = E0 + A3(0, 1.0, -20), E0 + A3(0, 1.0, 14)
    zt = -2.0 - 1.2 * np.abs(np.sin(TH)) ** 1.5 - 3.8 * np.maximum(-np.cos(TH), 0) + 1.0 * np.exp(-(TH / .22) ** 2)
    zb = -12.0 - 1.0 * np.exp(-(TH / .5) ** 2) + 1.5 * np.maximum(-np.cos(TH), 0)
    Z = zt + (zb - zt) * w
    G = enroule(v, v.nu, a0, a1, TH, (Z + 20) / 34, .9, 20, 1.0, True)
    G = tendre(G, a0[1], .9)
    R_ = np.linalg.norm(G[..., :2] - (0, a0[1]), axis=2)                        # rien ne s'etale sur les epaules
    G[..., :2] = (0, a0[1]) + (G[..., :2] - (0, a0[1])) * (np.minimum(R_, np.interp(w, [0, .5, 1], [30, 10.8, 9.8])) / R_)[..., None]
    n_ = unit((G - (0, a0[1], 0)) * (1, 1, 0))
    G = G + n_ * (.55 * pli(Z * 1.9 + 1.3 * np.abs(np.sin(TH * 1.2)) * 2.2 + .8 * np.sin(TH * 3)) * sstep(0, .2, w) + .9 * w)[..., None]
    T.append(tag(coque(G, "echarpe", None, tuple(E0 + (0, 1, -6)), .5, .4, .1, .1, -.2, 60, 14, True, (0, 0, 0, 0), angle=24), "head"))
    for i, (z, rx, e, tl) in enumerate(((150.5, 9.6, 2.7, 1.4), (154.8, 8.5, 2.8, -1.0), (158.4, 7.8, 2.3, .3))):
        a, c = np.linspace(0, TAU, 40, endpoint=False)[None], np.linspace(0, TAU, 10)[:, None]
        f_ = 1 + .16 * pli(a * 5 + c * 1.0 + i) + .10 * np.sin(a * 3 + i)
        X = np.stack([np.sin(a) * (rx + np.cos(c) * e * f_), .6 - np.cos(a) * (rx * 1.02 + np.cos(c) * e * f_) - 1.2 * np.cos(a) * (i == 0), z + tl * np.cos(a) + np.sin(c) * e * 1.05 * f_ - 1.4 * (np.cos(a) > 0) * np.cos(a)], 2)
        o.append(tag(coque(X[::-1], "echarpe", None, (0, .6, z), .3, .3, .1, .1, 0, 40, 9, True, (0, 0, 0, 0)), "neck"))
    c0 = A3(-6.5, 11.5, 153.0)                                                  # noeud et deux pans qui flottent derriere l'epaule droite
    o.append(tag(tailler(H.blob(tuple(c0), (3.4, 2.6, 3.0), "echarpe", sub=3), 2.4, .9), "neck"))
    for i, (dx, l, w_) in enumerate(((-9.0, 58, 5.2), (2.0, 44, 4.4))):
        P = [c0, c0 + (dx * .5, 4.6, -l * .10), c0 + (dx * .9, 7.4 + i, -l * .42), c0 + (dx * 1.5, 7.0 + i, -l * .72), c0 + (dx * 1.8, 11.0 + i, -l)]
        o.append(ruban(P, w_, "echarpe", "bleu", (1, .25, 0), "cape", .55, .4, 1.6, 34, [.45, .85, 1.1, 1.2, 1.05], vrille=[0, .25, -.25, .35, .1]))
    T += haut_de_forme()
    log("tete")
    tv, D = k.vt, k.T
    # Gilet a petits motifs, chemise de lin au col
    corsage(k, D, lambda a: 146.0 - 7.0 * np.exp(-(a / .30) ** 2), lambda a: 98.0 - 4.5 * np.exp(-((np.abs(a) - .18) / .12) ** 2), "gilet", "argent", .6, .6, 0, .4, None, .5, lisse=.8)
    for z in (105, 111, 117, 123, 129, 135):
        for s in (1, -1):
            p = tv.onto(D, [(s * 2.6, 0, z)], (0, -1, 0), 1.5)[0]
            o.append(tag(net(H.blob(tuple(p), (.95, .7, .95), "argent", sub=1), 20), "belly" if z < 124 else "chest"))
    # Long manteau gris, bas dechire et boueux
    ch = dechire(38, 3, (.4, 6), 5)
    tr, tl = lambda z: -np.interp(z, [20, 80, 100, 126, 150], [.62, .44, .52, .66, .52]), lambda z: np.interp(z, [20, 80, 100, 126, 150], [.70, .50, .58, .78, .66])
    q, G = manteau(D, tv, 150.0, 21, tr, tl, "manteau", "argent", "doublure", 1.8, (9, 21), 8, 2.7, lambda u: ch(u) * .95, seed=6, m=88, n=42, nu=66, nv=26, bord=1.0)
    o.append(q)
    for bord_, larg in ((0, 6), (-1, 6)):                                       # revers
        Q = (G[:19, :larg + 1] if bord_ == 0 else G[:19, -larg - 1:][:, ::-1])[:, ::-1]
        d = unit((Q - (0, -1, 0)) * (1, 1, 0))
        t_, w_ = np.linspace(0, 1, larg + 1)[None, :, None], np.linspace(0, 1, 19)[:, None, None]
        c_ = Q[:, -1:] + (Q - Q[:, -1:]) * (1.30 * np.sin(np.clip(w_ * 1.0 + .04, 0, 1) * PI) ** .55 * (1 - .30 * (np.abs(w_ - .32) < .04))) + d * (.8 + 1.4 * np.sin(t_ * PI * .7))
        o.append(tag(coque(c_, "doublure", "argent", (0, -1, 130), .6, .55, .22, .14, -.4, 8, 18, False, (0, 1, 1, 1), True, angle=24), "chest"))
        for i in (16, 20, 24, 28):
            p = G[i, 5] if bord_ == 0 else G[i, -6]
            o.append(tag(net(H.blob(tuple(p + unit((p - (0, -1, p[2])) * (1, 1, 0)) * 1.1), (1.15, 1.15, 1.15), "argent", sub=1), 20), "chest" if p[2] > 122 else "belly"))
    o.append(tag(col_montant(148.5, 164.5, 10.6, 15.0, "manteau", "argent", 1.6, 1.75, h=lambda u: 2.6 * np.sin(PI * u) - 1.4 * np.cos(TAU * u * 2) * 0, doublure="doublure", evase=1.25, bord=.8), "neck"))
    # Pelerine courte, plus longue a gauche, le bras droit libre
    dp = dechire(30, 13, (0, 3.4), 3)

    def pel(u, w_):
        a = -.62 - 2.52 + (TAU - 1.24 - .55) * u + .55                            # du devant gauche au dos puis devant droit
        a = .50 + (TAU - 1.35) * u                                              # 0 = devant, + = gauche
        g_ = .5 + .5 * np.sin(a + .35)
        s_ = w_ * (13.5 + 17 * g_ ** 1.2 + 5 * np.maximum(-np.cos(a), 0) ** 2 + .5 * dp(u))
        fx, fy = np.interp(s_, [0, 6, 13, 22, 40], [9.6, 15.5, 22.0, 26.5, 31.5]), np.interp(s_, [0, 6, 13, 22, 40], [10.4, 14.0, 16.5, 18.0, 20.5])
        z = np.interp(s_, [0, 6, 13, 22, 40], [152.0, 150.4, 146.0, 138.0, 121.0])
        q_ = pli(a * 8 + .9 * np.sin(a * 2)) * np.interp(s_, [0, 10, 40], [.1, .5, 1.7])
        return np.sin(a) * (fx + q_), .2 - np.cos(a) * (fy + q_), z
    q = coque(grille(pel, 20, 81), "pelerine", "argent", (0, 0, 118), .6, .9, .22, .16, 0, 74, 18, False, (0, 1, 1, 1), True, doublure="doublure", angle=24)
    o.append(tag(q, "poncho", lambda P: .30 * np.clip((142 - P[:, 2]) / 28, 0, 1)))
    P0 = [np.array([float(x) for x in pel(np.array(u), np.array(.10))]) for u in (.012, .988)]          # agrafe : deux clous et une chaine
    for p in P0:
        o += [tag(net(x, 22), "chest") for x in cabochon(tuple(p + (0, -1.0, 0)), 1.7, 1.7, "lueur", "argent", (p[0] * .04, -1, .3), .9, 10, .7)]
    for h in (5.0, 8.5):
        o += [tag(x, "chest") for x in chaine([P0[0] + (0, -1.4, -.5), (P0[0] + P0[1]) / 2 + (0, -4.8, -h), P0[1] + (0, -1.4, -.5)], .95)]
    T += pelle()
    # Epaule droite : trois plaques gravees de noms, en ecaille
    S = k.a + A3(1.6, 0, 2.6)
    dd, nn = unit(A3(.70, 0, -.72)), unit(A3(.72, 0, .70))

    def plq(u, s, e):
        a__ = (u * 2 - 1) * 1.05
        R = 11.0
        P = S + dd * s[..., None] * np.ones(3) + nn * (R * np.cos(a__) - R + 7.6 + e + .004 * np.maximum(s, 0) ** 2 - .05 * np.clip(3 - s, 0, 20) ** 1.7)[..., None]
        return P[..., 0], P[..., 1] + np.sin(a__) * R, P[..., 2]
    for q in rangs(plq, 3, 6.4, "corps", "argent", tuple(S - nn * 12), 1.4, 1.5, 1.5, -6.0, .9, .85, prem="argent_a", fil=(.6, .35)):
        k.membre(q, "pad_l", "r")
    for i in range(3):
        for u_ in (.14, .86):
            p = np.array(plq(np.array(u_), np.array(-6.0 + i * 6.4 + 3.2), 2.2))
            k.membre(net(H.blob(tuple(p), (.7, .7, .7), "argent", sub=1), 20), "pad_l", "r")
    # Manches etroites, grands parements, gants ; clous de cercueil au bras gauche
    k.membre(gaine(k.vb, k.A, k.b, k.a, (-.06, 1.0), ([-.06, .10, .55, 1.0], [2.1, 2.2, 1.9, 1.6]), "manche", None, 4, .8, ((.06, .10, 55, .9), (.50, .08, 55, .5)), 24, 40, .45, seed=5, nv=18, far=16), "auto")
    k.membre(gaine(k.vb, k.A, k.c, k.b, (.20, 1.10), ([.20, .55, .95, 1.10], [1.3, 1.6, 1.9, 1.5]), "manche", None, 4, .8, ((.92, .10, 55, .9),), 20, 40, .45, seed=6, nv=15, far=16), "lowerarm_l")
    a_, b_ = k.c + (k.b - k.c) * .06, k.c + (k.b - k.c) * .52
    k.membre(fourreau(b_, a_, (0, 1), ([0, .12, 1], [6.2, 6.9, 9.0]), "doublure", "argent", 0, 0, 12, 36, .6, .9, (1, 1), dos=True, nv=9), "lowerarm_l")
    d_, f_, l_ = repere(k.c, k.b)
    ex = unit(A3(.62, .62, .48) - d_ * (A3(.62, .62, .48) @ d_))
    sd = np.cross(d_, ex)
    k.membre(poutre([k.c + (k.b - k.c) * .10 + ex * 8.6, k.c + (k.b - k.c) * .80 + ex * 9.2], [5.2, 5.8], [.9, 1.0], "cuirb", tuple(ex), 4, 12, 8, 20), "lowerarm_l", "l")
    for i in range(4):
        p = k.c + (k.b - k.c) * .02 + ex * 9.9 + sd * (i - 1.5) * 2.7
        k.membre(net(tube([p + d_ * 16.5, p + d_ * 18.0], [1.35, 1.15], 6, M["argent"]), 18), "lowerarm_l", "l")
        k.membre(net(pointe([p + d_ * 17, p + d_ * 8, p - d_ * 3.0], .72, .05, "argent", 6, 4, None, [1, .85, .05]), 14), "lowerarm_l", "l")
    for t in (.28, .62):
        p = k.c + (k.b - k.c) * t
        k.membre(net(tube([p + ex * 10.6 + sd * x for x in (-6.2, -3, 0, 3, 6.2)], .85, 5, M["cuirb"]), 22), "lowerarm_l", "l")
    for z_, nom in ((lambda p: p[:, 0] > 0, "hand_l"), (lambda p: p[:, 0] < 0, "hand_r")):
        q = k.peau(MAIN, z_, "cuirb", nom="gant")
        setV(q, getV(q) + getN(q) * .22)
        apply_mod(q, "DECIMATE", ratio=.32)
        o.append(tag(net(q, 26), nom))
    # Bandouliere de fioles, de l'epaule gauche a la hanche droite
    q, pt = baudrier(tv, D, (-1.0, -1.0, 119.0), (.50, 0, .86), 2.0, 3.6, "cuirb", "argent")
    o.append(tag(q, "chest"))
    for i, a in enumerate((.98, 1.24, 1.52, 1.82, 2.12)):
        p, n_, t_ = pt(a, 1.6)
        o += [tag(x, "chest" if a < 1.6 else "belly") for x in fiole(p - A3(0, 0, 4.6), A3(0, -.05, 1), 9.2, 1.85, "lueur" if i != 3 else "bleu")]
    # Ceinture, boucle en cercueil, cles, chaines qui pendent
    o.append(bague(tv, D, 98.5, 2.8, .4, .8, "cuirb", "argent", 2.6, .8, t="pelvis", bord=.4))
    o.append(bague(tv, D, 93.0, 1.6, 4.6, 1.2, "botte", "argent", 3.8, .7, t="pelvis", bord=.35))
    p = tv.onto(D, [(0, 0, 98.5)], (0, -1, 0), 3.6)[0]
    C = np.array(cercueil(9.5, 2.0, 3.3, 1.9))
    for z0, z1, s_, m_ in ((0, 1.1, 1.0, "argent_a"), (.9, 1.5, .74, "corps")):
        q = boite(C * s_, z0, z1, .3, m_, (0, 2, 1))
        P = getV(q)
        setV(q, P * (1, -1, 1) + p)
        q.data.flip_normals()
        o.append(tag(q, "pelvis"))
    o += [tag(net(x, 20), "pelvis") for x in cabochon(tuple(p + (0, -1.5, .8)), .95, .95, "flamme", None, (0, -1, 0), .5, 8)]
    for a, b, h in (((9.5, -13.5, 97), (16.5, -5.0, 96), 9), ((8.0, -13.8, 96.5), (17.5, -2.0, 95.5), 14), ((-9.0, -13.5, 97), (-16.5, -5.0, 96), 8)):
        a, b = A3(*a), A3(*b)
        o += [tag(x, "pelvis") for x in chaine([a, (a + b) / 2 + (0 + .10 * (a + b)[0], -3.4, -h), b], 1.15)]
    for i, (x, y, l) in enumerate(((-12.6, -13.6, 8.5), (-14.0, -12.8, 7.0), (-11.4, -14.2, 6.2))):                    # trousseau de cles des tombes
        t0 = A3(x, y, 89.5)
        a = np.linspace(0, TAU, 11)
        o.append(tag(net(tube(t0 + np.stack([np.cos(a) * 1.35, 0 * a, np.sin(a) * 1.35 - 1.2], 1), .34, 4, M["argent"]), 20), "pelvis"))
        o.append(tag(net(tube([t0 - (0, 0, 2.4), t0 + (.6 * (i - 1), 0, -2.4 - l)], .42, 5, M["argent"]), 20), "pelvis"))
        o.append(tag(poutre([t0 + (.6 * (i - 1), 0, -1.6 - l), t0 + (.6 * (i - 1) + 1.9, 0, -1.6 - l)], [.3], [.9], "argent", (0, 0, 1), 4, 6, 2, 20), "pelvis"))
    # Martingale et boutons dans le dos
    for s in (1, -1):
        o.append(tag(net(H.blob((s * 6.5, 13.6, 103), (1.4, 1.0, 1.4), "argent", sub=1), 20), "belly"))
    # Pantalon etroit, bottes hautes a boucles, genouillere a gauche
    k.membre(gaine(k.vj, k.L, k.g, k.h + (.4, 0, 0), (-.02, 1.0), ([-.02, .12, .45, .80, 1.0], [.8, 1.4, 1.3, 1.2, 1.0]), "toile", None, 4, .7, ((.08, .08, 50, .7), (.85, .08, 40, .5)), 26, 44, .45, seed=3, nv=22, far=20))
    F = chausse(k, "botte", "sombre", 47, pointe_=1.12)
    sangles_nettes(k, F, (11, 18, 25, 32), "cuirb", "argent", 1.0)
    for z in (11, 18, 25, 32):
        p = k.vj.onto(F, [(30, -3.0, z)], (1, 0, 0), .9)[0]
        k.membre(net(poutre([p - (0, 1.3, 0), p + (0, 1.3, 0)], [.45], [1.35], "argent", (0, 0, 1), 4, 6, 2, 20), 20), "calf_l")
    k.membre(gaine(k.vj, F, k.p, k.g, (.86, 1.08), ([.86, .96, 1.08], [1.0, 2.0, 2.9]), "cuirb", "argent", 0, 0, (), 7, 36, .7, .7, (1, 1), dos=True, seed=2, nv=5, far=20), "calf_l")
    k.membre(tailler(plaque(k.vj, F, .2, 1.2, np.maximum(k.vj.Y + 14.5 + .30 * k.vj.Z, 1.2 - k.vj.Z), "argent", 1200, .3), 3.0, .8), "foot_l")
    k.membre(boite(np.array(cercueil(15, 2.8, 4.6, 2.6)) + (k.g[0], k.g[2] + 1.0), -k.g[1] + 6.4, -k.g[1] + 8.4, .8, "corps", (0, 2, 1)), "calf_l", "l")
    q = o[-1]
    P = getV(q)
    setV(q, P * (1, -1, 1))
    q.data.flip_normals()
    o += [to_hand(q, -1) for q in derniere_demeure()]
    log("corps")
    return o, T


VA = [("a", 180, 6, 330, (900, 620), (0, -18, 8)), ("b", -125, 38, 330, (900, 620), (0, -18, 8)), ("c", -55, 14, 300, (900, 620), (0, -30, 8)), ("d", -90, 88, 330, (900, 620), (0, -18, 8))]

if __name__ == "__main__":
    if sys.argv[-1].startswith("arme"):
        voir(19, matieres_, derniere_demeure, VA)
        log("FINI")
    else:
        principal(globals())
