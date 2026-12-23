"""Ravane, l'Encre Vivante : voleuse de livres des Archives de Noctaine (voir CHAMPIONS.md, numero 14).

Lancer : blender -b --factory-startup -P Art/h_ravane.py -- croquis14 | champion14
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from heros4 import *
import armes
from armes import tranche, miroir, filet_, bagues, poignee, ruban_, acier_, braise_

brancher(sys.modules[__name__])
_coque = bd._coque

TEINT = (.470, .300, .225)
ENCRE, BLEU, CIRE, PAGE = A3(.026, .028, .046), A3(.120, .150, .270), A3(.520, .030, .045), A3(.620, .545, .420)


# ------------------------------------------------------------------ Dessins : ecriture inventee, trait de pinceau
class Page:
    """Petite feuille ou l'on trace a la plume. Pixels, origine en bas a gauche."""
    def __init__(s, w, h=None):
        s.w, s.h = w, h or w
        s.A = np.zeros((s.h, s.w), np.float32)

    def trait(s, P, R, val=1.0, n=10, boucle=False):
        P = np.asarray(P, float)
        if len(P) > 2:
            P = spline(np.c_[P[:, 0], 0 * P[:, 0], P[:, 1]], n)[:, (0, 2)]
        if callable(R):                                                         # plume large : pleins et delies selon la direction
            d = np.gradient(P, axis=0)
            W = R(np.arctan2(d[:, 1], d[:, 0]))
        else:
            W = np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(np.atleast_1d(R))), np.atleast_1d(R))
        for dx in ((-s.w, 0, s.w) if boucle else (0,)):
            for a, b, r0, r1 in zip(P, P[1:], W, W[1:]):
                a, b = a + (dx, 0), b + (dx, 0)
                m = max(r0, r1) + 2
                x0, x1 = int(max(0, min(a[0], b[0]) - m)), int(min(s.w, max(a[0], b[0]) + m + 1))
                y0, y1 = int(max(0, min(a[1], b[1]) - m)), int(min(s.h, max(a[1], b[1]) + m + 1))
                if x1 <= x0 or y1 <= y0:
                    continue
                y, x = np.mgrid[y0:y1, x0:x1] + .5
                d = b - a
                t = np.clip(((x - a[0]) * d[0] + (y - a[1]) * d[1]) / (d @ d + 1e-9), 0, 1)
                q = np.clip(r0 + (r1 - r0) * t - np.hypot(x - a[0] - t * d[0], y - a[1] - t * d[1]) + .5, 0, 1)
                s.A[y0:y1, x0:x1] = np.maximum(s.A[y0:y1, x0:x1], q) if val > 0 else s.A[y0:y1, x0:x1] * (1 - q)

    def image(s, nom):
        img = bpy.data.images.new(nom, s.w, s.h, alpha=False, float_buffer=True)
        img.colorspace_settings.name = "Non-Color"
        img.pixels.foreach_set(np.repeat(np.clip(s.A, 0, 1)[..., None], 4, 2).astype(np.float32).ravel())
        img.update()
        return img


SIGNES = [[[(0, .48), (.13, .50), (.17, .06), (.32, 0), (.44, .14)]], [[(.40, .40), (.20, .52), (.02, .25), (.18, 0), (.42, .14), (.42, .50)]], [[(0, .12), (.20, .62), (.26, 1.0), (.12, .95), (.12, .05), (.30, 0)]],
          [[(0, .48), (.16, .08), (.36, .48)], [(.36, .48), (.28, -.28), (.02, -.36)]], [[(0, 0), (.05, .48), (.20, .50), (.24, 0)], [(.24, .34), (.38, .52), (.46, .02)]], [[(.16, .92), (.13, .08), (.32, 0)], [(0, .52), (.34, .56)]],
          [[(.05, .02), (.20, .50), (.36, .02)], [(.20, .72), (.21, .78)]], [[(.40, .46), (.10, .50), (.10, .28), (.36, .22), (.34, .02), (.02, .02)]], [[(.02, .50), (.30, .50), (.04, -.02), (.40, .04)]], [[(.22, 1.0), (.04, .7), (.30, .35), (.18, 0), (.0, .12)]]]


def ecriture(nom, lignes=8, res=1024, seed=3, gras=1.0, marge=.0, penche=.20):
    """Lignes d'une ecriture inventee, a la plume large ; motif qui se repete."""
    g, p = np.random.default_rng(seed), Page(res)
    H_ = res / lignes
    k = H_ * .52
    plume = lambda a: gras * H_ * (.018 + .040 * np.abs(np.sin(a - .75)))
    for i in range(lignes):
        y = (i + .30) * H_
        x = g.uniform(0, H_)
        fin = res - H_ * g.uniform(.2, .6)
        while x < fin:
            for _ in range(g.integers(2, 7)):
                S = SIGNES[g.integers(len(SIGNES))]
                l = max(q[0] for t in S for q in t)
                for t in S:
                    p.trait([(x + (a + b * penche) * k * 1.15, y + b * k) for a, b in t], plume, boucle=True)
                x += (l + .16) * k * 1.15
            x += k * g.uniform(.35, .6)
            if g.random() < .10:
                p.trait([(x, y + k * .25), (x + k * .5, y + k * .32)], plume)
                x += k * .8
    return p.image(nom)


def coup_de_pinceau(res=1400):
    """Le trait d'encre qui barre le masque : plein, poils secs a la fin, coulures. Repere : 1 = 12 cm, centre au milieu des yeux."""
    p = Page(res)
    g = np.random.default_rng(8)
    X = lambda q: [((a / 12 + 1) * res / 2, (b / 12 + 1) * res / 2) for a, b in q]
    u = res / 24
    K = spline(np.array([(-6.9, 0, 8.4), (-3.2, 0, 5.2), (.6, 0, 2.3), (3.6, 0, -.6), (6.4, 0, -4.6)], float), 40)[:, (0, 2)]
    d = unit(np.gradient(K, axis=0))
    N = np.c_[-d[:, 1], d[:, 0]]
    larg = np.interp(np.linspace(0, 1, 40), [0, .08, .35, .7, 1], [.5, 1.25, 1.45, 1.35, 1.15])
    for q in np.linspace(-1, 1, 25):                                             # poils du pinceau : chacun s'arrete ou il veut
        n0, n1 = int(g.uniform(0, 3)), int(40 - (g.uniform(0, 5) + 7 * (g.random() < .28)))
        P = K[n0:n1] + N[n0:n1] * (q * larg[n0:n1] + .04 * np.sin(np.arange(n1 - n0) * .7 + q * 9))[:, None]
        p.trait(X(P[::3]), [u * .05, u * .125, u * .13, u * .12, u * .03], n=40)
    for x, z, l, r in ((-4.6, 5.0, 3.0, .15), (-1.7, 3.0, 5.6, .20), (1.4, .4, 2.6, .13), (3.1, -1.4, 6.8, .22), (4.6, -3.0, 3.4, .14)):       # coulures
        p.trait(X([(x, z), (x + .06, z - l * .5), (x, z - l)]), [u * r * 1.5, u * r * .72, u * r * .80, u * r * 1.5])
    for i in range(16):                                                          # eclaboussures
        a, b = g.normal(0, 4.0), g.normal(1, 4.4)
        p.trait(X([(a, b), (a + .02, b)]), [u * g.uniform(.03, .15)])
    return p.image("coup")


def coulures(n=11, seed=1, l=(4, 20), w=(.018, .040)):
    """Bas d'etoffe qui coule : langues arrondies de longueurs differentes (valeurs negatives)."""
    g = np.random.default_rng(seed)
    c = (np.arange(n) + .5 + g.uniform(-.28, .28, n)) / n
    L, W = g.uniform(*l, n), g.uniform(*w, n)
    f = lambda u: -np.max([b * np.exp(-np.abs((np.asarray(u, float) - a) / e) ** 2.6) for a, b, e in zip(c, L, W)], axis=0)
    f.c, f.L = c, L
    return f


def goutte(c, r, mat, l=2.6, d=(0, 0, -1)):
    """Goutte d'encre qui tombe."""
    c, d = np.asarray(c, float), unit(d)
    return net(pointe([c - d * r * l, c - d * r * .9, c, c + d * r], r, .03, mat, 9, 8, None, [.03, .30, .72, 1.0, .75, .05]), 50)


def cachet(c, n, r=2.4, seed=1, mat="cire", creux="cire_f"):
    """Sceau de cire : galette irreguliere, bord baveux, plume frappee au centre."""
    c, n = np.asarray(c, float), unit(n)
    f = A3(0, 0, 1) if abs(n[2]) < .9 else A3(0, -1, 0)
    h = unit(f - n * (f @ n))
    e = np.cross(h, n)
    g = np.random.default_rng(seed)
    m = 26
    a = np.linspace(0, TAU, m, endpoint=False)
    R = r * (1 + .07 * np.sin(a * 3 + g.uniform(0, 6)) + .06 * np.sin(a * 5 + g.uniform(0, 6)) + .04 * np.sin(a * 9 + 1))
    V, prof = [], ((1.0, -.05), (1.06, .22), (.97, .44), (.80, .46), (.72, .26), (0, .26))
    for q, z in prof[:-1]:
        V += [c + (e * math.cos(b) + h * math.sin(b)) * k * q + n * z * r * .42 for b, k in zip(a, R)]
    V.append(c + n * prof[-1][1] * r * .42)
    F = [(i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k) for i in range(4) for k in range(m)] + [(4 * m + k, 4 * m + (k + 1) % m, 5 * m) for k in range(m)]
    o = mesh("cachet", V, F, M[mat])
    bpy_normales(o)
    L = [net(o, 34)]
    z0 = c + n * r * .42 * .30
    q = lambda x, y: z0 + e * x * r + h * y * r + n * .03 * r
    L.append(net(tube([q(-.34, -.48), q(-.05, -.02), q(.30, .50)], [.05 * r, .075 * r, .03], 5, M[creux]), 0))
    for t in (.25, .48, .70):                                                    # barbes de la plume frappee
        x, y = -.34 + .64 * t, -.48 + .98 * t
        L.append(net(tube([q(x, y), q(x + .30 * (1.1 - t), y + .06)], [.05 * r, .02], 4, M[creux]), 0))
        L.append(net(tube([q(x, y), q(x - .06, y + .34 * (1.1 - t))], [.05 * r, .02], 4, M[creux]), 0))
    return L


# ------------------------------------------------------------------ L'arme
def plume_lame():
    """Grande plume d'archiviste devenue lame : barbes d'acier, nervure de cire en feu, bec de laiton au talon."""
    armes.matieres()
    acier_("lame_e", (.056, .066, .125), rough=.26, lo=.50, hi=1.9)
    acier_("pale_e", (.430, .450, .520), rough=.22, lo=.74, hi=1.32)
    braise_("cire_l", (1.0, .035, .060))
    braise_("cire_v", (1.0, .30, .26))
    L = []
    C = np.array([(0, 0, 13), (0, -2.0, 36), (0, -2.2, 62), (0, 1.6, 86), (0, 9.5, 108)], float)
    wa, wb = [(0, 1.3), (.10, 3.6), (.45, 4.3), (.80, 3.0), (1, 0)], [(0, 1.3), (.10, 4.4), (.42, 5.8), (.78, 4.0), (1, 0)]
    L += tranche(C, wa, wb, [(0, 1.15), (.5, .95), (.85, .7), (1, .08)], [(-1, .10, "pale_e"), (-.80, .42, "lame_e"), (-.18, .95, "creux"), (-.12, .60, "creux"), (.14, .60, "creux"), (.20, .95, "lame_e"), (.78, .42, "pale_e"), (1, .10, None)], 54)
    P = spline(C, 80)
    T = unit(np.gradient(P, axis=0))
    N = np.cross(T, (1.0, 0, 0))
    t = np.linspace(0, 1, 80)
    for s in (1, -1):                                                            # nervure ardente, veines d'encre qui la traversent
        L.append(net(tube(P[2:79:2] + (s * .80, 0, 0), np.interp(t[2:79:2], [0, .06, .6, .95, 1], [.10, 1.05, .80, .35, .03]), 6, M["cire_l"]), 24))
        L.append(net(tube(P[6:50:2] + (s * 1.52, 0, 0), np.interp(t[6:50:2], [.07, .15, .45, .62], [.03, .34, .28, .03]), 5, M["cire_v"]), 0))
    g = np.random.default_rng(4)
    ENV = {1: [(0, 1.8), (.08, 5.0), (.35, 7.2), (.72, 6.0), (.92, 3.2), (1, 1.4)], -1: [(0, 2.0), (.08, 7.6), (.30, 11.6), (.66, 9.6), (.90, 4.4), (1, 1.4)]}
    lit = lambda A, q: np.stack([np.interp(q, t, A[:, i]) for i in range(3)])
    for rang, n, dq, part, xe in ((0, 17, .115, 1.0, .20), (1, 14, .085, .62, .62)):          # barbes pales, puis un rang d'encre par-dessus
        for s in (1, -1):
            for i in range(n):
                q = .03 + (.86 if rang == 0 else .74) * i / (n - 1)
                q2 = min(1.0, q + dq * (1.15 - .4 * q))
                W = float(armes.courbe(ENV[s], np.array([q2]))[0]) * part * g.uniform(.95, 1.04)
                if rang == 0 and ((s < 0 and i in (5, 6, 11)) or (s > 0 and i == 9)):         # barbes cassees : la plume a servi
                    W *= .66
                p, e = lit(P, q) + lit(N, q) * s * .35, lit(P, q2) + lit(N, q2) * s * W
                m_ = (p + e) / 2 + lit(N, q) * s * W * .13
                for cote in ((1, -1) if rang else (0,)):
                    x = A3(xe * cote if rang else xe * (1 if i % 2 else -1), 0, 0)
                    b = 2.7 if rang == 0 else 1.95
                    zones = [(-1, .05, "tranchant"), (-.45, 1.0, "pale_e"), (.25, .9, "lame_e"), (1, .05, None)] if rang == 0 else [(-1, .10, "lame_e"), (-.1, 1.0, "corps"), (1, .10, None)]
                    f_ = 1 if s > 0 else -1
                    if f_ < 0:
                        zones = [(-1, .05, "lame_e"), (-.25, .9, "pale_e"), (.45, 1.0, "tranchant"), (1, .05, None)] if rang == 0 else zones
                    L += tranche([p + x * .8, m_ + x, e + x * .5], [(0, .9), (.40, b), (.78, b * .72), (1, 0)], [(0, .9), (.40, b), (.78, b * .72), (1, 0)], [(0, .40), (.6, .30), (1, .04)], zones, 8, angle=16)
    L += tranche([P[66], P[79], P[79] + T[79] * 11], [(0, 1.8), (.45, 2.3), (1, 0)], [(0, 1.8), (.45, 2.6), (1, 0)], [(0, .85), (1, .06)], [(-1, .05, "tranchant"), (-.2, 1.0, "pale_e"), (.2, 1.0, "tranchant"), (1, .05, None)], 16)       # pointe vive
    # Duvet a la base : trois plumules d'encre
    for s in (1, -1):
        for a, l in ((.95, 9.0), (1.35, 6.5)):
            d = A3(0, s * math.sin(a), math.cos(a))
            L += tranche([(0, s * 1.0, 13.5), A3(0, s * 1.0, 13.5) + d * l * .55, A3(0, s * 1.0, 13.5) + d * l + (0, 0, l * .34)], [(0, .9), (.4, 1.35), (1, 0)], [(0, .9), (.4, 1.35), (1, 0)], [(0, .8), (1, .06)], [(-1, .1, "or_a"), (-.5, .9, "corps"), (.5, .9, "or_a"), (1, .1, None)], 12, angle=16)
    # Garde : sceau de cire des deux cotes ; manche gaine ; bec de plume
    L.append(poutre([(0, 0, 9.0), (0, 0, 12.0), (0, 0, 15.5)], [1.7, 2.3, 1.5], [1.9, 2.8, 1.7], "corps", (1, 0, 0), 3.2, 10, 5, 22))
    for s in (1, -1):
        L += cachet((s * 2.7, 0, 12.2), (s, 0, 0), 3.0, 3 + s)
    poignee(L, -17.0, 9.0, 1.45, "cuir_r", "or_a", 1.35, .85)
    bagues(L, [(8.6, 1.0, 2.1), (-17.4, 1.2, 2.2), (-20.6, .8, 1.9)], "or_a")
    B_ = [(0, 0, -20), (0, 0, -27), (0, .4, -45)]
    L += tranche(B_, [(0, 1.7), (.30, 2.9), (.62, 1.7), (1, 0)], [(0, 1.7), (.30, 2.9), (.62, 1.7), (1, 0)], [(0, 1.3), (.5, .9), (1, .06)], [(-1, .15, "or_a"), (-.55, 1.0, "or_a"), (-.10, 1.05, "creux"), (.10, 1.05, "or_a"), (.55, 1.0, "or_a"), (1, .15, None)], 22, angle=22)
    for s in (1, -1):
        L += [net(x, 24) for x in cabochon((s * 1.18, 0, -26.8), .85, .85, "cire_l", "or_a", (s, 0, 0), .35, 10, .35)]
    L.append(goutte((0, .4, -48.5), .95, "encre_l"))
    for i, l in enumerate((19, 26)):                                             # bandelettes de papier nouees au manche
        ruban_(L, (0, .8 * (1 - 2 * i), -19), l, 1.15, "papier", None, i * 2.1, (.22 * (1 - 2 * i), .5 - .8 * i, -.85))
    return L


# ------------------------------------------------------------------ La tete
def masque_encre(k):
    """Crane, masque blanc lisse barre d'un trait d'encre, cheveux noues haut et transperces de plumes."""
    v, T = tete4(k, TEINT, dict(menton=(0, .1, .7), menton2=(-.4, .1, .7), angle=(-.4, 0, .6), nez=(0, 1.2, .3), base_nez=(0, .9, 0)), 5200, 1.0, sourcil=ENCRE, levres=(.4, .13, .12))
    e = lambda x, y, z: tuple(E0 + (x, y, z))
    m = Vol(E0 + (-11, -16, -16), E0 + (11, 6, 13), .20)
    w = m.new()
    w.add(ell(e(0, .2, -.6), (7.9, 10.5, 12.0)))
    w.add(ell(e(0, -3.6, -6.8), (4.4, 5.5, 5.8)), 3.0)
    w.add(limb([e(0, -9.2, 4.0), e(0, -10.6, .4), e(0, -11.5, -3.4)], [.5, .75, .95]), 2.6)
    w.add(mir(limb([e(1.6, -9.6, 2.4), e(4.0, -8.8, 2.9), e(6.4, -5.8, 2.4)], [.5, .85, .5])), 1.8)
    w.sub(mir(ell(e(3.5, -10.8, .1), (2.9, 1.7, 1.5))), 1.8)
    w.sub(mir(ell(e(7.2, -9.0, -5.6), (1.9, 2.6, 3.6))), 3.0)
    D = w.D
    x, y, z = m.X - E0[0], m.Y - E0[1], m.Z - E0[2]
    bord = np.maximum(np.maximum(y + 2.6 + .16 * np.abs(z + 1), z - 8.6 + .05 * x * x), -z - 11.7)
    fente = m.full(mir(limb([e(1.45, -10, -.55), e(3.4, -9, .10), e(5.5, -7, .95)], [.10, .52, .08], None, ((0, 1, 0), 12.0))))
    R = smax(B(m, bord), -fente, .10)
    q = m.mesh(smax(smax(D - .55, -D - .10, .2), R, .22).astype(np.float32), M["masque"], 6500)
    tailler(q, 4.2, .35, 24, 5, lambda P: sstep(3.6, 2.4, np.hypot(np.abs(P[:, 0]) - 3.4, (P[:, 2] - E0[2]) * 1.3)))
    P = getV(q) - E0
    at = q.data.attributes.new("uvm", "FLOAT_VECTOR", "POINT")
    at.data.foreach_set("vector", np.stack([P[:, 0] + 20, P[:, 2] + 20, 0 * P[:, 0]], 1).astype(np.float32).ravel())
    T.append(q)
    T.append(net(m.mesh(smax(smax(D + .75, -D - 1.5, .2), B(m, bord + .5), .2).astype(np.float32), M["noir"], 900), 0))        # l'ombre derriere les fentes
    for s in (1, -1):                                                            # le regard : une braise au fond de la fente
        c = m.onto(D, [e(s * 3.15, 0, .02)], (0, -1, 0), -.62)[0]
        T += cabochon(c, .62, .62, "regard", None, (s * .22, -1, 0), .22, 14)
        T += cabochon(c + (s * .02, -.24, 0), .24, .26, "noir", None, (s * .22, -1, 0), .08, 10)
        T += cabochon(c + (-.18, -.30, .14), .10, .10, "eclat", None, (0, -1, 0), .05, 8)
    c = m.onto(D, [e(-6.0, 0, 5.6)], unit(A3(.45, 1, -.2)) * -1, .55)[0]           # sceau a la tempe, cordon du masque
    T += cachet(c, unit(A3(-.62, -1, .42)), 1.75, 7)
    for s in (1, -1):
        T.append(net(tube([e(s * 6.9, -4.4, 1.0), e(s * 8.4, -.5, 2.4), e(s * 7.6, 6.0, 4.4), e(s * 2, 10.6, 5.6)], .32, 5, M["cire"]), 0))
    # Cheveux : tires vers un noeud haut
    T.append(tailler(crane_cheveux(v, ENCRE * 1.1, 7.6, 2.2, -7.2, .7, 0, 5.0, gonfle=.7), 2.4, .85))
    cap = v.nu - 1.1
    r = np.random.default_rng(5)
    for i in range(13):
        x = -.95 + 1.9 * i / 12
        T.append(meche4(sur_crane(v, cap, [(x * .95, -.92 + .45 * x * x, .62 - .30 * abs(x)), (x * .92, -.45, .95), (x * .62, .25, 1.12), (x * .16, .80, .92)], -.1, 1.1), 1.75 * r.uniform(.85, 1.15), ENCRE * r.uniform(.9, 1.7), BLEU * .8, 11, (.4, 1, 1.05, .85, .5), vrille=r.uniform(-.3, .3)))
    for s in (1, -1):
        for i in range(5):
            z_ = .22 - i * .20
            T.append(meche4(sur_crane(v, cap, [(s * (.92 + .04 * i), -.36 + i * .26, z_), (s * .96, .32 + i * .10, z_ + .26), (s * .55, .85, .62), (s * .10, .92, .80)], -.1, .9), 1.55, ENCRE * r.uniform(.9, 1.6), BLEU * .7, 9, (.4, 1, 1, .85, .5)))
    k0 = E0 + A3(0, 10.0, 7.4)
    T += [net(tube([k0 + (0, -1.4, -1.0), k0 + (0, .4, .3), k0 + (0, 2.0, 1.4)], [2.4, 2.9, 2.5], 12, M["cire"]), 26), net(tube([k0 + (0, -.1, -.1), k0 + (0, .9, .7)], [3.15, 3.15], 12, M["papier"]), 26)]
    out = []
    for i in range(13):                                                          # queue : elle retombe comme de l'encre
        a = i / 13 * TAU
        x, y = math.cos(a), math.sin(a)
        l = 27 + 9 * math.sin(i * 2.4)
        out.append(meche4([k0 + (x * 1.0, 1.8 + y * .6, 1.4), k0 + (x * 2.6, 4.8 + y * 1.6, 3.6 - y), k0 + (x * 4.4, 8.2 + y * 1.8, -2.0), k0 + (x * 5.0 + math.sin(i) * 1.5, 9.4 + y * 2.2, -l * .55), k0 + (x * 3.0 + math.sin(i * 1.7) * 3.0, 8.6 + y * 2, -l)], 2.05 * r.uniform(.8, 1.2), ENCRE * r.uniform(.8, 1.5), CIRE if i % 3 == 0 else BLEU * .9, 14, (.5, 1.0, 1.1, .85, .03), axe=(0, 2, 170), vrille=r.uniform(-.5, .5)))
    for s, l in ((1, 15.0), (-1, 11.0)):                                         # deux meches devant l'oreille
        out.append(meche4([e(s * 5.6, -5.2, 7.2), e(s * 8.3, -5.2, 3.4), e(s * 8.7, -4.6, -3.0), e(s * 8.0, -5.4, -l)], 1.35, ENCRE * 1.3, CIRE, 12, (.5, 1, 1, .7, .03)))
    for s, d, l in ((1, (.96, .34, .20), 19.0), (1, (.80, .30, .56), 15.0), (1, (.90, .10, -.22), 13.0)):    # trois plumes a ecrire piquees de travers dans le noeud
        d = unit(A3(*d))
        c = k0 + (0, .6, .8)
        h = unit(np.cross(d, (0, 1, 0)))
        T.append(net(tube([c - d * 7.5, c - d * 6, c + d * l], [.04, .38, .22], 6, M["or_"]), 24))
        for side in (1, -1):
            for i in range(9):
                p = c + d * (3.6 + (l - 4.4) * i / 8)
                w_ = 2.9 * math.sin(.55 + 2.2 * i / 8) * (1.15 if side > 0 else .75)
                T.append(meche4([p, p + d * 1.2 + h * side * w_ * .6, p + d * (2.9 - .10 * i) + h * side * w_], .95, PAGE * .95, CIRE if i > 6 else PAGE * 1.1, 5, (.7, 1.1, .9, .6, .05), dehors=(0, -1, .1), ep=.22))
    T = [tag(q, "head") if "skin" not in q.data.color_attributes else q for q in T] + [tag(q, "hair") for q in out]
    log("tete")
    return v, T


# ------------------------------------------------------------------ Le personnage
def MATIERES():
    S_ = lambda c, **kw: (c, dict(soie=1, **kw))
    return dict(habit=S_((.034, .038, .066)), manche=S_((.034, .038, .066)), habit2=S_((.075, .080, .118)), collant=S_((.044, .046, .070)), papier=S_((.600, .520, .390), lo=.60, hi=1.30), papier2=S_((.500, .415, .290), lo=.60, hi=1.30), cire=((.430, .018, .030), dict(rough=.22, lo=.55, hi=1.9, edge=1.6, scale=.06, ao=4, bump=.05, cavity=.7)),
                cire_f=((.150, .006, .012), dict(rough=.4)), doubl=S_((.330, .016, .028)), encre_l=((.018, .020, .036), dict(rough=.14, metal=.30, edge=1.8, bump=.03, lo=.6, hi=2.6, scale=.05, ao=5, cavity=.8)), masque=((.700, .680, .650), dict(rough=.26, lo=.84, hi=1.14, edge=.8, scale=.05, ao=5, bump=.02, cavity=.6)),
                cuir_r=((.200, .030, .030), dict(rough=.5, edge=1.6, scale=.07, ao=6, bump=.1, cavity=.9)), cuirn=((.060, .046, .050), dict(rough=.46, edge=1.8, scale=.07, ao=6, bump=.1, cavity=.9)), or_=((.420, .245, .070), dict(rough=.32, metal=1.0, edge=1.9, scale=.05, ao=5, bump=.05, cavity=.9)), gris=((.160, .170, .215), dict(rough=.34, metal=.9, edge=2.0, scale=.05, ao=5, bump=.05, cavity=.9)),
                regard=((1.0, .10, .10), dict(glow=1)), eclat=((1.0, 1.0, 1.0), dict(glow=1)))


def champion14():
    reset()
    rig("Quinn")
    AT.MOTIFS["ecrit"], AT.MOTIFS["lettres"], AT.MOTIFS["coup"] = ecriture("ecrit"), ecriture("lettres", 6, 1024, 11, 1.7), coup_de_pinceau()
    mats3(**MATIERES())
    for m_ in ("papier", "papier2"):
        brode(m_, "ecrit", 11.0, (.050, .040, .062), None, .0, .92)
    brode("habit", "lettres", 15.0, (.075, .082, .135), None, .0, .62)
    brode("habit", "ecrit", 13.0, (.190, .195, .270), (1.6, 13.5), .0, .80, 2.0)
    embleme("masque", "coup", (20, 20), 24, (.016, .017, .030))
    M["crin"].diffuse_color = (.05, .05, .08, 1)
    M["gris"].diffuse_color, M["or_"].diffuse_color = (.28, .30, .38, 1), (.50, .32, .10, 1)
    bd.PLANS.clear()
    bd.PLANS.update(habit=6.5, manche=3.8, habit2=5.0, papier=3.4, cuirn=4.5)
    o = []
    k = Chair(o, "femme", {"chest": .97, "neck": .98, "spine": .97, "upper": 1.0, "fore": 1.02, "mi": 1.02, "thigh": 1.0, "shin": 1.0})
    v, T = masque_encre(k)
    tv, D = k.vt, k.T
    # Avant-bras tatoues : la peau elle-meme, ecrite jusqu'au poignet ; doigts trempes dans l'encre
    M["tatou"] = peau4("tatou")
    brode("tatou", "lettres", 11.5, (.030, .026, .050), None, .0, .95)
    TH = np.linspace(-PI, PI, 34, endpoint=False)[None]
    G = enroule(k.vb, k.A, k.c, k.b, TH, np.linspace(-.02, 1.05, 22)[:, None], .02, 14, .7, True)
    q = _coque(G, "tatou", None, tuple((k.b + k.c) / 2), .04, .3, .04, .04, 0, 34, 21, True, (0, 0, 0, 0), angle=0)
    set_col(q, "peint", np.tile((*TEINT, 1), (len(q.data.vertices), 1)).astype(np.float32))
    k.membre(q, "auto")
    q = k.peau(MAIN, lambda p: p[:, 0] < 0, teint=TEINT, nom="main")
    apply_mod(q, "DECIMATE", ratio=.6)
    P = getV(q)
    c = k.c * (-1, 1, 1)
    d = np.linalg.norm(P - c, axis=1)
    n_ = .8 * np.sin(P[:, 0] * 2.1 + P[:, 2] * 1.7) + .6 * np.sin(P[:, 1] * 2.6)
    set_col(q, "peint", np.concatenate([melange(np.tile(TEINT, (len(P), 1)), ENCRE * 1.3, sstep(8.2, 9.6, d + n_)), np.ones((len(P), 1))], 1).astype(np.float32))
    net(q, 24)
    o += [tag(mirror(q), "hand_l"), tag(q, "hand_r")]
    # Collant, cuissarde de cuir, bandelettes ecrites a droite
    q = k.peau(CUISSE + TIBIA, lambda p: (p[:, 2] < 100) & (p[:, 2] > 36), "collant", nom="collant")
    setV(q, getV(q) + getN(q) * .25)
    apply_mod(q, "DECIMATE", ratio=.55)
    o.append(tag(tailler(q, 5.0, .75, 18), "auto"))
    for q in bandage(k.vj, k.L, k.g, k.h, .34, .62, 5, 1.55, "papier", .75, 6, 1.5):
        k.membre(q, "thigh_l", "r")
    F = chausse(k, "cuirn", "sombre", 47, 0, 1.0, True)
    sangles_nettes(k, F, (10.5, 17, 23.5, 30, 36.5), "cire", None, .55)
    vj = k.vj
    k.membre(tailler(plaque(vj, F, .3, 1.5, np.maximum(np.maximum(np.abs(vj.X - k.g[0] - .3) - 4.6 + .10 * np.abs(vj.Z - 48), vj.Y - k.g[1] + 1.0), np.abs(vj.Z - 48.5) - 6.4 + .5 * np.abs(vj.X - k.g[0] - .3)), "habit2", 1600, .3), 3.6, .8), "calf_l")
    k.membre(tailler(plaque(vj, F, .1, .95, np.maximum(vj.Y + 12.6 + .30 * vj.Z, 1.2 - vj.Z), "gris", 1300, .3), 3.0, .8), "foot_l")
    # Habit croise d'une piece : serre jusqu'a la taille, puis pans qui coulent
    tr, tl = lambda z: np.interp(z, [40, 78, 90, 99, 118, 150], [-1.35, -.95, -.42, .34, .42, .28]), lambda z: np.interp(z, [40, 78, 90, 99, 118, 150], [1.75, 1.20, .62, .02, .06, -.04])
    u_ = np.linspace(0, 1, 110)[None]
    co = coulures(15, 5, (3, 15), (.016, .032))
    ourlet = lambda u: 20 * np.abs(np.cos(PI * u)) ** 1.6 - 13 * np.exp(-((u - .60) / .12) ** 2) + co(u)
    q, G = manteau(D, tv, 149.5, 50, tr, tl, "habit", "gris", "doubl", 1.0 + .75 * sstep(.09, .02, u_) + 0 * np.zeros((44, 1)), (5, 13), 7, 1.6, ourlet, seed=6, taille=99, bord=.7, ep=.55, m=110, nu=84, nv=26, wave=.5)
    o.append(q)
    for i in (2, 7, 12, 17):                                                     # cachets de cire en guise de boutons
        p = G[i, 5]
        o += [tag(x, "chest" if p[2] > 124 else "belly") for x in cachet(p + unit(p * (1, 1, 0) - (0, -1, 0)) * .85, unit(p * (1, 1, 0) - (0, -1, 0)), 1.75, i)]
    o.append(tag(col_montant(147.5, 156.0, 9.6, 8.6, "habit2", "gris", .4, .9, h=lambda u: 2.2 * np.sin(PI * u), doublure="doubl"), "neck"))
    # Manches courtes roulees au coude, brassiere de papier
    k.membre(fourreau(k.b, k.a, (.20, 1.14), ([.20, .36, .62, .80, .92, 1.0, 1.08, 1.14], [5.3, 5.6, 6.1, 6.3, 6.0, 5.2, 3.6, 1.2]), "manche", None, 4, .45, 34, 40, .55, .7, (0, 0), fronce=((.42, .12, 44, .6),), dos=True, seed=7, nv=26), "auto")
    k.membre(fourreau(k.b, k.a, (.12, .30), ([.12, .21, .30], [5.6, 6.3, 5.9]), "habit2", "gris", 3, .4, 8, 38, .7, .5, (1, 1), dos=True, seed=9, nv=7), "auto")
    for t0, m_ in ((.03, "papier"), (.12, "cire")):
        k.membre(fourreau(k.c, k.b, (t0, t0 + .07), ([t0, t0 + .07], [3.5, 3.8]), m_, None, 0, 0, 4, 26, .5, .3, (0, 0), nv=3), "lowerarm_l")
    # Mantelet de pages arrachees, a gauche
    g = np.random.default_rng(3)
    S = k.a + A3(-1.6, .2, 1.6)
    for r_, (ph, nb, l, w_) in enumerate(((1.50, 7, 13.0, 4.3), (1.06, 6, 12.5, 4.3), (.62, 5, 11.5, 4.2), (.12, 4, 10.5, 4.0))):
        ax = unit(A3(.42, 0, .90))
        e1 = unit(A3(0, -1, 0))
        e2 = np.cross(ax, e1)
        for i in range(nb):
            a = PI * 1.10 * ((i + .5) / nb * 2 - 1) + .16 * (r_ % 2) + g.uniform(-.08, .08) + PI / 2
            e_ = e1 * math.cos(a) + e2 * math.sin(a)
            nm = ax * math.cos(ph) + e_ * math.sin(ph)
            if nm[0] < -.40:
                continue
            c = S + nm * (8.0 + .75 * r_)
            d = unit(e_ * math.cos(ph) - ax * math.sin(ph) + g.normal(0, .06, 3))
            s_ = unit(np.cross(d, nm))
            dt = dechire(9, 20 + r_ * 11 + i, (0, 1.3), 1)

            def page(u, v_, c=c, d=d, nm=nm, s_=s_, l=l * g.uniform(.85, 1.12), w_=w_ * g.uniform(.92, 1.1), dt=dt, k_=g.uniform(-.06, .12)):
                x = u * 2 - 1
                L_ = l * v_ - np.minimum(dt(u), 2.2) * v_ ** 5
                p = c + s_ * (x * w_ * (1 - .10 * (1 - v_)))[..., None] + d * L_[..., None] + nm * (k_ * l * v_ ** 2.4 - .8 * x * x + .5)[..., None]
                return p[..., 0], p[..., 1], p[..., 2]
            q = _coque(grille(page, 9, 13), "papier" if (i + r_) % 3 else "papier2", None, tuple(S - nm * 20), .28, .3, .08, .08, 0, 8, 7, False, (0, 0, 0, 0), True, angle=30)
            k.membre(q, "pad_l", "l")
    for x in cachet(S + unit(A3(.30, -.45, 1)) * 13.0, unit(A3(.30, -.45, 1)), 2.9, 21):
        k.membre(x, "pad_l", "l")
    # Rubans de papier ecrits, noues autour du corps
    o.append(bague(tv, D, 121.0, 1.75, 10.5, .35, "papier", None, 2.5, .4, t="chest", m=60, r=20))
    o.append(bague(tv, D, 113.5, 1.65, -5.0, .2, "papier2", None, 2.3, .4, t="belly", m=60, r=20))
    o.append(bague(tv, D, 101.0, 2.5, 0, 0, "cuirn", "gris", 2.3, .7, t="pelvis", bord=.4))
    p = tv.onto(D, [(2.6, 0, 119.2)], (0, -1, 0), 3.4)[0]
    o += [tag(x, "belly") for x in cachet(p, (.12, -1, .1), 2.5, 9)]
    p = tv.onto(D, [(-4.0, 0, 101.0)], (0, -1, 0), 3.5)[0]
    o += [tag(x, "pelvis") for x in boucle4(p, (-.1, -1, 0), (1, 0, 0), 2.6, 2.5, "or_", .42)]
    for i, (x, y, l, w_, tw) in enumerate(((-8.5, -11.5, 47, 1.9, .5), (-11.2, -9.0, 34, 1.7, -.5), (9.5, -10.5, 40, 1.9, -.4), (3.0, 12.0, 52, 2.0, .4))):       # bouts libres
        s_ = 1 if y > 0 else -1
        P = [(x, y, 101.5), (x * 1.12, y + s_ * 3.0, 95), (x * 1.32 + 1.0, y + s_ * 4.2, 100 - l * .55), (x * 1.55 - 1.5, y + s_ * 7.0, 100 - l)]
        o.append(ruban(P, w_, "papier" if i % 2 == 0 else "papier2", None, (1, .2, 0), "skirt", .45, .28, .3, 30, [.8, 1, 1, 1, 1.05], vrille=[0, tw, -tw * .7, tw]))
    # Echarpe : deux tours laques, puis un long pan qui se defait en encre
    for i, (z, rx, e_, tl_) in enumerate(((150.6, 11.2, 3.0, 1.8), (154.6, 9.9, 2.6, -1.3))):
        a = np.linspace(0, TAU, 40, endpoint=False)[None]
        c = np.linspace(0, TAU, 11)[:, None]
        f_ = 1 + .17 * pli(a * 5 + c * 1.0 + i) + .10 * np.sin(a * 3 + i)
        X = np.stack([np.sin(a) * (rx + np.cos(c) * e_ * f_), .8 - np.cos(a) * (rx * 1.0 + np.cos(c) * e_ * f_) - 1.8 * np.cos(a) * (i == 0), z + tl_ * np.cos(a) + np.sin(c) * e_ * 1.05 * f_ - 2.2 * (np.cos(a) > 0) * np.cos(a)], 2)
        o.append(tag(_coque(X[::-1], "encre_l", None, (0, .6, z), .3, .3, .1, .1, 0, 40, 10, True, (0, 0, 0, 0), angle=30), "neck"))
    for (x0, x1, w0, w1, y1, zb, sd, nb, dx) in ((3.5, 13.0, 4.5, 12.5, 40, 50, 3, 6, 9.0), (-3.0, -9.0, 3.8, 9.0, 34, 66, 8, 5, -6.0)):
        c2 = coulures(nb, sd, (7, 26), (.040, .075))

        def f(u, v_):
            x = u * 2 - 1
            W = w0 + (w1 - w0) * v_ ** .8
            q = pli(x * PI * 2.3 + sd + 1.2 * v_)
            X = x0 + (x1 - x0) * v_ + dx * np.sin(v_ * 3.4) * .5 + x * W
            return X, 10.5 + (y1 - 10.5) * v_ ** 1.05 - 3.0 * x * x * (1 - v_) + q * 1.9 * v_ ** .7 + 3.0 * np.sin(v_ * 5 + sd), 152 - 3.0 * x * x * (1 - v_) + (zb - 152) * v_ + c2(u) * v_ ** 6
        o.append(tag(_coque(grille(f, 40, 61), "encre_l", None, (0, -20, 95), .42, .3, .16, .14, 0, 44, 34, False, (0, 0, 0, 0), True, doublure="doubl", angle=34), "cape", lambda P, zb=zb: np.clip((152 - P[:, 2]) / (152 - zb), 0, 1) ** 1.4))
        for a, l in zip(c2.c, c2.L):                                             # gouttes detachees sous les langues
            if l > 12:
                p = np.array([float(x_) for x_ in f(np.array(a), np.array(1.0))])
                for j_, (dz, r_) in enumerate(((5.0, 1.15), (10.5, .75), (15.0, .45))):
                    o.append(tag(goutte(p + (g.uniform(-.6, .6), .5 * j_, -dz), r_, "encre_l"), "cape", 1.0))
    # Butin : livre enchaine a droite, rouleau dans le dos, encrier a gauche
    c, a_ = A3(-17.0, -3.0, 88.0), .22
    f1, f2, up = unit(A3(-1, -.35, 0)), unit(A3(.35, -1, 0)), A3(0, 0, 1)
    pt = lambda x, y, z: c + f1 * x + f2 * y + up * z + f2 * z * a_ * .3
    for (x0, x1), mat, sy, sz in (((-1.9, -1.35), "cuir_r", 5.4, 7.4), ((1.35, 1.9), "cuir_r", 5.4, 7.4), ((-1.35, 1.35), "papier2", 4.9, 6.8)):
        o.append(tag(poutre([pt(x0, 0, 0), pt(x1, 0, 0)], [sy], [sz], mat, tuple(up), 9, 20, 2, 30), "pelvis"))
    o.append(tag(poutre([pt(0, -5.3, -7.3), pt(0, -5.3, 7.3)], [2.05], [.55], "cuir_r", tuple(f2), 5, 12, 3, 28), "pelvis"))
    for sy, sz in ((1, 1), (1, -1)):
        o.append(tag(poutre([pt(-2.1, 4.6 * sy, 6.6 * sz), pt(2.1, 4.6 * sy, 6.6 * sz)], [1.2], [1.2], "or_", tuple(up), 5, 10, 2, 26), "pelvis"))
    o += [tag(x, "pelvis") for x in cachet(pt(2.0, 0, 0), f1, 2.4, 33)]
    o.append(tag(poutre([pt(2.05, 0, -7.5), pt(2.05, 0, 7.5)], [.9], [.35], "cuirn", tuple(f1), 5, 8, 3, 28), "pelvis"))
    for s in (1, -1):
        for q in corde([pt(-1.6, s * 4.2, 7.0), pt(-1.2, s * 3.0, 10.0), pt(-3.0, s * 2.0, 12.5)], .34, "gris", n=14):
            o.append(tag(q, "pelvis"))
    a, b = A3(-11.0, 14.5, 108.0), A3(12.5, 15.0, 101.0)                             # rouleau scelle
    d = unit(b - a)
    o += [tag(net(tube([a, a + d * .2, b - d * .2, b], [2.0, 2.7, 2.7, 2.0], 12, M["papier"]), 28), "pelvis"), tag(net(tube([a + d * 10, a + d * 13], [2.95, 2.95], 12, M["cire"]), 28), "pelvis")]
    for p in (a, b):
        o.append(tag(net(tube([p - d * 2.4, p - d * 1.8, p + d * 1.8, p + d * 2.4], [.6, 1.3, 1.3, .6], 10, M["or_"]), 26), "pelvis"))
    q = lathe([(0, -4.4), (2.9, -4.2), (3.3, -3.0), (3.2, .4), (1.6, 1.9), (1.45, 3.0), (2.0, 3.2), (2.0, 4.0), (0, 4.1)], 10, M["encre_l"], "encrier")
    o.append(tag(place(net(q, 25), (15.2, -9.2, 91.0), (10, 8, 0)), "pelvis"))
    o.append(tag(place(net(lathe([(0, 3.4), (1.7, 3.3), (2.3, 4.6), (1.8, 6.0), (0, 6.3)], 10, M["cire"], "bouchon"), 25), (15.2, -9.2, 91.0), (10, 8, 0)), "pelvis"))
    o.append(tag(place(net(tube([(0, 0, -2.0), (0, 0, .2)], [3.5, 3.5], 10, M["papier"]), 25), (15.2, -9.2, 91.0), (10, 8, 0)), "pelvis"))
    # Les deux plumes
    for q in plume_lame():
        q = to_hand(q, -1)
        o += [q, tag(mirror(q), "hand_l")]
    log("corps")
    return o, T


def voir_arme(f, nom, vues=None):
    """Une arme seule, couleurs a plat : f construit les pieces (matieres comprises)."""
    reset()
    armes.tissus()
    L = f()
    P = np.concatenate([getV(q) for q in L])
    lo, hi = P.min(0), P.max(0)
    log("arme", nom, "triangles", sum(len(q.data.loops) - 2 * len(q.data.polygons) for q in L), "de", lo.round(), "a", hi.round())
    c, h = tuple((lo + hi) / 2), max(hi[2] - lo[2], (hi[1] - lo[1]) * 1.6)
    croquis("A" + str(nom), vues or [("a", 0, 0, h * 2.75, (420, 1000), c), ("b", -55, 12, h * 2.75, (420, 1000), c), ("c", 0, 0, h * 1.1, (420, 1000), (c[0], c[1], hi[2] - h * .22))])


def _essai():
    mats3(**MATIERES())
    return plume_lame()


if __name__ == "__main__":
    if sys.argv[-1].startswith("arme"):
        voir_arme(_essai, 14)
        log("FINI")
    else:
        principal(globals())
