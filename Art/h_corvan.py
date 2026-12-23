"""Corvan, le Bretteur des Toits : homme-corbeau de Hautegarde, duelliste elegant (voir CHAMPIONS.md, numero 15).

Lancer : blender -b --factory-startup -P Art/h_corvan.py -- croquis15 | champion15 | arme15
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from heros4 import *
import armes
from armes import tranche, miroir, filet_, bagues, poignee, ruban_, acier_, braise_

brancher(sys.modules[__name__])
_coque = bd._coque

NUIT, BLEU, REFLET, CENDRE = A3(.026, .034, .064), A3(.072, .135, .315), A3(.170, .350, .700), A3(.200, .215, .270)
ROUGE = A3(.420, .022, .030)


# ------------------------------------------------------------------ Outils
def plume(c, d, haut, L, w, courbe=.12, c0=NUIT, c1=BLEU, n=8, accroc=0, seed=0, creux=.16, larg=(.30, .80, 1.0, 1.0, .82, .42, .03), mat="crin", lueur=0.0):
    """Une plume : arete au milieu, deux pans, bord plus clair ; part de c vers d et se recourbe vers haut. accroc : barbes ouvertes."""
    c, d, h = np.asarray(c, float), unit(d), np.asarray(haut, float)
    h = unit(h - d * (h @ d))
    s = np.cross(d, h)
    t = np.linspace(0, 1, n)
    g = np.random.default_rng(seed)
    W = np.interp(t, np.linspace(0, 1, len(larg)), larg) * w
    Wg, Wd = W.copy(), W.copy()
    for _ in range(accroc):
        k = g.integers(2, n - 2)
        (Wg if g.random() < .5 else Wd)[k] *= g.uniform(.45, .70)
    P = c + d * (L * t)[:, None] + h * (L * courbe * t ** 2)[:, None]
    cr = creux * W
    A = P - s * Wg[:, None] - h * cr[:, None] + d * (.35 * Wg)[:, None]
    B_ = P + h * (.10 * w * (1 - t) + .05)[:, None]
    C = P + s * Wd[:, None] - h * cr[:, None] + d * (.35 * Wd)[:, None]
    E = P - h * (.16 * w * (1 - t) + .06)[:, None]
    V = np.stack([A, B_, C, E], 1).reshape(-1, 3)
    F = [(i * 4 + q, i * 4 + (q + 1) % 4, (i + 1) * 4 + (q + 1) % 4, (i + 1) * 4 + q) for i in range(n - 1) for q in range(4)] + [(3, 2, 1, 0)]
    o = mesh("plume", V, F, M[mat])
    bpy_normales(o)
    c0, c1 = np.asarray(c0, float), np.asarray(c1, float)
    k = (.35 + .65 * sstep(.2, .95, t))[:, None]
    bord, ame = c0 + (c1 - c0) * k, c0 * (1 + .5 * t[:, None])
    col = np.stack([bord, ame * 1.25, bord * .8, c0[None] * .7 + 0 * bord], 1).reshape(-1, 3)
    set_col(o, "peint", np.concatenate([np.clip(col, 0, 1), np.full((len(col), 1), lueur)], 1).astype(np.float32))
    return net(o, 12)


def sur_grille(G, axe, rangs_, L, w, seed=1, courbe=.06, pose=.9, c0=NUIT, c1=BLEU, clair=.22, marge=0, **kw):
    """Rangs de plumes couchees sur une grille de manteau. rangs_ = [(rang 0..1, colonnes)], du bas vers le haut."""
    g = np.random.default_rng(seed)
    n, m = G.shape[:2]
    out = []
    for r, (v, nb) in enumerate(rangs_):
        for i in range(nb):
            u = np.clip((i + .5 * (r % 2) + .25 + g.uniform(-.12, .12)) / nb, .01, .99)
            a, b = v * (n - 1), marge + u * (m - 1 - 2 * marge)
            i0, j0 = min(int(a), n - 2), min(int(b), m - 2)
            p = G[i0, j0] + (G[i0, j0 + 1] - G[i0, j0]) * (b - j0)
            d = unit(G[min(i0 + 4, n - 1), j0] - G[max(i0 - 1, 0), j0] + (0, 0, -.5) + g.normal(0, .35, 3) * (1, 1, .1))
            h = unit((p - (0, axe, 0)) * (1, 1, 0))
            q = plume(p + h * (pose + .22 * r), d, h, (L(v) if callable(L) else L) * g.uniform(.88, 1.12), (w(v) if callable(w) else w) * g.uniform(.9, 1.12), courbe * g.uniform(.2, 1.6), c0 * g.uniform(.8, 1.3), REFLET * .8 if g.random() < clair else c1 * g.uniform(.7, 1.2), accroc=int(g.random() < .4), seed=int(g.integers(1 << 20)), **kw)
            out.append(q)
    return out


def matelasse(res=512):
    """Piqure en losanges, un clou a chaque croisement."""
    y, x = np.meshgrid((np.arange(res) + .5) / res, (np.arange(res) + .5) / res, indexing="ij")
    A = np.zeros((res, res), np.float32)
    aa = 1.8 / res
    for s in (1, -1):
        d = np.abs(((x + s * y) % 1) - .5) / math.sqrt(2)
        tirets = (np.sin((x - s * y) * TAU * 9) > -.35)
        A = np.maximum(A, np.clip(.5 - (d - .010) / aa, 0, 1) * tirets)
    for cx, cy in ((.5, 0), (0, .5), (1, .5), (.5, 1)):
        A = np.maximum(A, np.clip(.5 - (np.hypot(x - cx, y - cy) - .055) / aa, 0, 1))
    img = bpy.data.images.new("matelasse", res, res, alpha=False, float_buffer=True)
    img.colorspace_settings.name = "Non-Color"
    img.pixels.foreach_set(np.repeat(A[..., None], 4, 2).astype(np.float32).ravel())
    img.update()
    return img


# ------------------------------------------------------------------ L'arme
def rapiere():
    """Rapiere des toits : lame gravee a gouttiere bleue, garde tressee comme un nid d'argent autour d'un oeuf de lune."""
    armes.matieres()
    braise_("bleu_l", (.10, .42, 1.0))
    braise_("bleu_v", (.62, .86, 1.0))
    acier_("brindille", (.300, .325, .400), rough=.30, lo=.55, hi=1.7)
    acier_("brindille2", (.130, .145, .200), rough=.36, lo=.55, hi=1.8)
    L = []
    W = [(0, 2.9), (.06, 3.0), (.12, 2.2), (.18, 2.9), (.55, 2.45), (.90, 1.7), (1, 0)]
    co = [(0, 1.0), (.12, 1.0), (.70, .75), (.82, 0), (1, 0)]
    kk = lambda q: [(t, q * v_) for t, v_ in co]
    L += tranche([(0, 0, 15), (0, 0, 128)], W, W, [(0, 1.35), (.5, 1.05), (.9, .7), (1, .06)], [(-1, 0, "tranchant"), (-.58, .80, "argent_a"), (-.50, .96, "corps"), (kk(-.24), 1.0, "argent_a"), (kk(-.17), .55, "bleu_l"), (kk(.17), .55, "argent_a"), (kk(.24), 1.0, "corps"), (.50, .96, "argent_a"), (.58, .80, "tranchant"), (1, 0, None)], 60)
    X = lambda z: float(np.interp((z - 15) / 113, [0, .5, .9, 1], [1.35, 1.05, .7, .06]))
    for i in range(7):                                                           # plumes gravees qui montent
        z = 40 + i * 6.6
        for sy in (1, -1):
            L += filet_([(X(z) + .02, sy * .95, z), (X(z) + .02, sy * 1.45, z + 2.4), (X(z) + .02, sy * 1.0, z + 5.0)], .16, "argent_a")
    for s in (1, -1):                                                            # deux ergots en plume a la base
        for z0, l, a in ((21, 15, .55), (17.5, 11, .95)):
            d = A3(0, s * math.sin(a), math.cos(a))
            L += tranche([(0, s * 1.5, z0), A3(0, s * 1.5, z0) + d * l * .5 + (0, s * .8, 0), A3(0, s * 1.5, z0) + d * l + (0, 0, l * .22)], [(0, .9), (.4, 1.5), (1, 0)], [(0, .9), (.4, 1.5), (1, 0)], [(0, .9), (1, .06)], [(-1, .05, "tranchant"), (-.2, 1.0, "corps"), (.3, .95, "tranchant"), (1, .05, None)], 14, angle=16)
    # Le nid : une coupe de brindilles tressees qui protege la main
    g = np.random.default_rng(12)
    bol = lambda t: (2.4 + 7.6 * np.sin(np.clip(t, 0, 1) * PI * .5) ** .9, 16.5 - 12.5 * np.clip(t, 0, 1) ** 1.35)
    for i in range(34):
        n = 15
        a0, tr, sens = i * 2.39996, g.uniform(.55, 1.5), 1 if i % 2 else -1
        t0, t1 = g.uniform(0, .25), g.uniform(.72, 1.02)
        t = np.linspace(t0, t1, n)
        if i >= 22:                                                              # le bord : brindilles qui font le tour
            t = .93 + .07 * np.sin(np.linspace(0, 5, n) + i)
            tr = 3.4
        r, z = bol(t)
        a = a0 + sens * tr * np.linspace(0, 1, n)
        r = r + .55 * np.sin(np.linspace(0, 9, n) + i * 1.7) * .8
        e = g.uniform(.30, .52)
        L.append(net(tube(np.stack([np.cos(a) * r * .84, np.sin(a) * r, z + .45 * np.cos(np.linspace(0, 9, n) + i)], 1), np.interp(np.linspace(0, 1, n), [0, .12, .8, 1], [.06, e, e * .85, .05]), 5, M["brindille" if i % 3 else "brindille2"]), 26))
    for s in (1, -1):                                                            # quillons : deux branches et leurs feuilles
        Q = [(0, s * 2.0, 14.5), (0, s * 9.0, 15.8), (0, s * 14.5, 14.0), (0, s * 17.5, 9.0), (0, s * 15.8, 5.6)]
        L.append(net(pointe(Q, 1.15, .05, "brindille", 18, 7, None, [1, .95, .8, .65, .05]), 24))
        for (y, z), (dy, dz), l in (((8, 15.7), (.35, 1), 6.5), ((12.5, 14.9), (.7, .8), 5.0), ((15.6, 12.2), (1, .25), 4.2)):
            p, d = A3(0, s * y, z), unit(A3(0, s * dy, dz))
            L += tranche([p, p + d * l * .5, p + d * l], [(0, .3), (.45, 1.35), (1, 0)], [(0, .3), (.45, 1.35), (1, 0)], [(0, .45), (1, .05)], [(-1, .05, "argent_a"), (0, 1.0, "corps"), (1, .05, None)], 9, angle=14)
    L.append(net(pointe([(0, 8.6, 6.0), (0, 10.0, -3), (0, 8.0, -13), (0, 2.0, -18.5)], .85, .3, "brindille", 16, 6, None, [.8, 1, .9, .7]), 24))      # arc de jointure
    L.append(net(pointe([(1.5, 8.8, 5.0), (1.6, 9.6, -4), (.6, 6.0, -14), (0, 1.6, -18.8)], .55, .2, "brindille2", 16, 5, None, [.8, 1, .9, .6]), 24))
    for s in (1, -1):                                                            # oeuf de lune au creux du nid
        L += [net(x, 24) for x in cabochon((s * 2.0, 0, 17.0), 1.9, 2.6, "bleu_v", "argent_a", (s, 0, 0), 1.1, 14, .55)]
    L.append(poutre([(0, 0, 9.5), (0, 0, 13.5), (0, 0, 19.0)], [1.6, 2.3, 1.6], [1.8, 2.7, 2.2], "corps", (1, 0, 0), 3.0, 10, 5, 22))
    poignee(L, -17.5, 9.5, 1.45, "cuir_r", "argent_a", 1.4, .85)
    bagues(L, [(9.2, .8, 2.0), (-17.8, 1.0, 2.1)], "argent_a")
    L.append(net(H.blob((0, 0, -21.4), (2.1, 2.1, 2.7), "bleu_l", sub=2), 14))
    for i in range(5):                                                           # serre d'oiseau qui tient la pierre
        a = i * TAU / 5
        e = A3(math.cos(a), math.sin(a), 0)
        L.append(net(pointe([e * 1.4 + (0, 0, -18.2), e * 2.7 + (0, 0, -20.6), e * 2.1 + (0, 0, -23.6), e * .5 + (0, 0, -25.4)], .62, .05, "argent_a", 9, 5, None, [1, 1.1, .8, .05]), 22))
    ruban_(L, (0, .6, -24), 24, 1.5, "soie_r", None, 1, (.12, .55, -.85))
    ruban_(L, (0, 1.0, -24), 17, 1.2, "soie_r", None, 3, (-.25, .80, -.55))
    return L


# ------------------------------------------------------------------ La tete
def tete_corbeau():
    """Tete de grand corbeau : bec long et brillant, regard froid, huppe nouee d'un ruban rouge, monocle d'argent."""
    e = lambda x, y, z: tuple(E0 + (x, y, z))
    v = Vol(E0 + (-13, -20, -17), E0 + (13, 16, 13), .20)
    w = v.new()
    w.add(ell(e(0, 2.6, 2.0), (6.9, 8.8, 7.0)))
    w.add(limb([e(0, -1.0, .6), e(0, -5.4, -.2), e(0, -8.6, -1.0)], [5.7, 4.6, 3.1]), 2.6)
    w.add(limb([e(0, 0, -4.4), e(0, -4.4, -5.4), e(0, -7.6, -4.4)], [5.0, 3.6, 2.0]), 2.0)
    w.add(limb([e(0, 2.8, -6), e(0, 3.6, -16)], [5.6, 6.4]), 3.0)
    w.add(mir(limb([e(1.6, -7.2, 2.7), e(4.6, -5.4, 3.9), e(6.7, -1.0, 3.6)], [.7, 1.15, .6])), 1.2)
    w.sub(mir(ell(e(5.4, -6.6, .8), (2.4, 2.6, 1.9))), .9)
    v.nu = v.D = w.D
    o = v.mesh(w.D, M["crin"], 6500)
    tailler(o, 1.8, .7, 16, 3)

    def f(p):
        x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
        c = np.tile(NUIT * 1.2, (len(p), 1))
        c = melange(c, BLEU * .8, sstep(1, 6, z) * sstep(-4, 3, y) * .8)
        return melange(c, NUIT * .6, sstep(3.6, 2.2, np.hypot(x - 4.9, z - 1.0)) * (y < -2))
    pelage(o, f)
    T = [net(o, 22)]
    # Bec : deux mandibules, arete vive, crochet au bout
    b = Vol(E0 + (-5, -34, -11), E0 + (5, -4, 5), .16)
    h_ = b.new()
    h_.add(limb([e(0, -6.6, .2), e(0, -14.0, .6), e(0, -21.5, -.5), e(0, -28.2, -3.2), e(0, -31.0, -6.2)], [3.0, 2.85, 2.25, 1.25, .18]))
    h_.add(limb([e(0, -6.6, 2.4), e(0, -14.5, 2.7), e(0, -22.5, 1.2), e(0, -29.0, -2.4)], [.8, .78, .65, .3]), 1.4)
    pli_ = lambda q: -2.45 - .0040 * np.clip(-q - 13, 0, 24) ** 2
    y = b.Y - E0[1]
    z = b.Z - E0[2]
    haut = smax(h_.D, B(b, pli_(y) + .10 - z), .18)
    l_ = b.new()
    l_.add(limb([e(0, -6.2, -3.4), e(0, -14.0, -3.5), e(0, -21.5, -4.2), e(0, -27.2, -5.4)], [2.5, 2.05, 1.4, .15]))
    bas = smax(l_.D, B(b, z - pli_(y) + .10), .18)
    haut = haut.copy()
    na = b.full(mir(limb([e(2.4, -9.0, .9), e(2.0, -12.0, .8)], [.42, .16])))
    haut = smax(haut, -na, .25)
    for D, nf, sd in ((haut, 2600, 2), (bas, 1300, 3)):
        q = b.mesh(np.maximum(D, np.abs(b.X) - 2.95 - .3 * (y < -10)).astype(np.float32), M["bec"], nf)
        T.append(tailler(q, 2.6, .75, 16, sd))
    T += [tag(q, "head") for q in (net(tube([e(1.05 * math.cos(a) * 1.7, -24.2 + .3 * math.sin(a * 2), -1.9 + math.sin(a) * 2.25) for a in np.linspace(0, TAU, 15)], .30, 6, M["argent_"]), 26),)]        # anneau d'argent
    r = np.random.default_rng(6)
    for i in range(17):                                                          # soies raides sur la racine du bec
        a = -1.35 + 2.7 * i / 16
        p = e(math.sin(a) * 3.1, -7.2 - .6 * math.cos(a), .2 + 2.6 * math.cos(a) - .8)
        T.append(plume(p, (math.sin(a) * .20, -1, -.10 + .16 * math.cos(a)), (math.sin(a), 0, math.cos(a)), r.uniform(4.6, 7.6), .85, -.05, NUIT * .9, BLEU * .9, 6))
    for s in (1, -1):
        T += oeil_bete(e(s * 4.85, -5.35, 1.0), (s * .62, -.78, .06), 1.85, "iris", .70, .30, paup=(6, -30, 24, NUIT * 1.3))
        T.append(plume(e(s * 1.9, -8.0, 2.6), unit(A3(s * .72, .58, .30)), (0, -.4, 1), 9.0, 1.15, .10, NUIT, REFLET * .8, 8))       # sourcil
        for i in range(12):                                                      # joues : plumes couchees vers l'arriere
            f_ = i / 11
            for j_ in range(2):
                p = v.onto(v.D, [e(s * 14, -4.6 + 6.0 * f_ + 2.4 * j_, 3.0 - 9.5 * f_ + 1.0 * j_)], (s, 0, 0), .1)[0]
                T.append(plume(p, (s * .20, .74, -.62 - .4 * f_), (s, -.2, .2), r.uniform(4.6, 6.4), 1.25, .10, NUIT * r.uniform(.9, 1.5), BLEU * r.uniform(.7, 1.3), 6))
    # Barbe de plumes sous la gorge
    for rg in range(4):
        for i in range(9 - rg % 2):
            a = -1.25 + 2.5 * (i + .5 * (rg % 2)) / 8
            p = v.onto(v.D, [e(math.sin(a) * 5.0, -14, -5.6 - 2.1 * (3 - rg))], (0, -1, 0), .15)[0]
            T.append(plume(p, (math.sin(a) * .30, -.42, -1), (math.sin(a) * .5, -1, .1), r.uniform(6.0, 8.0), 1.35, .16, NUIT * r.uniform(.9, 1.5), REFLET * .55 if i % 4 == 1 else BLEU * r.uniform(.7, 1.2), 6))
    # Huppe rejetee en arriere, nouee sur la nuque
    for rg, (y0, nb, l, w_) in enumerate(((-6.4, 7, 15, 1.5), (-3.6, 8, 18, 1.7), (-.4, 8, 20, 1.9), (3.0, 7, 18, 1.9))):
        for i in range(nb):
            x = (i - (nb - 1) / 2) * 1.55 * (1 + .12 * rg)
            p = v.onto(v.D, [e(x, y0 + .06 * x * x, 14)], (0, 0, 1), .1 + .12 * rg)[0]
            T.append(plume(p, (x * -.012 + r.uniform(-.05, .05), 1, .52 - .13 * rg - .045 * abs(x)), (x * .1, -.2, 1), l * r.uniform(.85, 1.15), w_, -.05 - .10 * rg, NUIT * r.uniform(.9, 1.5), REFLET * .8 if (i + rg) % 4 == 0 else BLEU * r.uniform(.8, 1.4), 9, int(r.random() < .3), int(r.integers(9999))))
    for i in range(16):                                                          # nuque
        a = (i % 8 - 3.5) * .30
        z0 = 2.0 - 4.4 * (i // 8)
        p = v.onto(v.D, [e(math.sin(a) * 6.5, 18, z0)], (0, 1, 0), .15)[0]
        T.append(plume(p, (math.sin(a) * .15, .30, -1), (math.sin(a), 1, .1), r.uniform(8, 11), 1.7, .10, NUIT * r.uniform(.9, 1.5), BLEU * r.uniform(.7, 1.3), 7))
    n0 = A3(*e(0, 12.4, 7.6))
    for i in range(7):                                                           # longues plumes de queue qui depassent du ruban
        a = (i - 3) * .20
        T.append(plume(n0 + (math.sin(a) * 1.6, -1.0, .3 * math.cos(a * 3)), (math.sin(a) * 1.1, 1, -.10 - .1 * abs(i - 3)), (0, .15, 1), 22 - 2.2 * abs(i - 3), 1.9, -.22, NUIT * 1.2, REFLET if i % 3 == 0 else BLEU * 1.2, 10, 1, i))
    T.append(net(tube([n0 + (0, -1.6, .4), n0 + (0, .2, .2), n0 + (0, 1.8, -.2)], [2.6, 2.9, 2.5], 10, M["soie_r"]), 26))
    for s in (1, -1):                                                            # le noeud tombe a plat sur la nuque
        T.append(ruban([n0 + (0, 1.6, .6), n0 + (s * 2.8, 3.0, 1.4), n0 + (s * 5.4, 2.6, -1.6), n0 + (s * 3.2, 2.8, -2.8), n0 + (0, 1.8, -.2)], 1.15, "soie_r", None, (0, 1, .2), "head", 0.0, .3, .3, 20, [.45, .9, 1.1, .95, .45]))
        T.append(ruban([n0 + (0, 1.6, -.4), n0 + (s * 2.6, 3.6, -7), n0 + (s * 4.0, 4.2, -16), n0 + (s * 6.0, 4.0, -26 + 4 * s)], 1.35, "soie_r", None, (1, .3, 0), "hair", 0.0, .3, .3, 24, [.5, .9, 1, 1.05, 1.1], vrille=[0, .4 * s, -.3 * s, .3 * s]))
    # Monocle et sa chainette
    c, n = A3(*e(4.85, -5.35, 1.0)) + unit(A3(.62, -.78, .06)) * 2.25, unit(A3(.62, -.78, .06))
    s_ = unit(np.cross((0, 0, 1), n))
    hh = np.cross(n, s_)
    T.append(net(tube([c + s_ * math.cos(a) * 2.75 + hh * math.sin(a) * 2.75 for a in np.linspace(0, TAU, 25)], .30, 6, M["argent_"]), 26))
    T.append(net(tube(spline([c - hh * 2.75, c + (1.6, 2.6, -6.5), c + (2.6, 6.0, -8.0), c + (1.2, 10.0, -4.0)], 18), .17, 4, M["argent_"]), 0))
    T = [q if "skin" in q.data.color_attributes else tag(q, "head") for q in T]
    c = E0 + (0, 2.0, -7.0)
    for q in T:
        setV(q, c + (getV(q) - c) * 1.13)
    log("tete")
    return v, T


# ------------------------------------------------------------------ Le personnage
def MATIERES():
    S_ = lambda c, **kw: (c, dict(soie=1, **kw))
    return dict(drap=S_((.036, .046, .088)), manche=S_((.036, .046, .088)), pourpoint=S_((.085, .095, .135)), soie_r=S_((.420, .024, .034)), doubl=S_((.340, .018, .028)), lin=S_((.620, .610, .600), lo=.72, hi=1.22), culotte=S_((.050, .054, .080)),
                cuir_r=((.330, .026, .030), dict(rough=.42, edge=1.6, scale=.07, ao=6, bump=.08, cavity=.9)), cuirn=((.066, .050, .050), dict(rough=.42, edge=1.8, scale=.07, ao=6, bump=.1, cavity=.9)), revers=((.210, .042, .044), dict(rough=.5, edge=1.7, scale=.07, ao=6, bump=.1, cavity=.9)),
                bec=((.052, .058, .080), dict(rough=.20, metal=.32, edge=2.0, bump=.03, lo=.55, hi=2.2, scale=.05, ao=5, cavity=.9)), argent_=((.380, .410, .490), dict(rough=.26, metal=1.0, edge=1.9, scale=.05, ao=5, bump=.05, cavity=.85)), iris=((.30, .62, 1.0), dict(glow=1)), eclat=((1.0, 1.0, 1.0), dict(glow=1)), lueur=((.36, .66, 1.0), dict(glow=1)))


def champion15():
    reset()
    rig("Manny")
    mats3(**MATIERES())
    AT.MOTIFS["matelasse"] = matelasse()
    brode("pourpoint", "matelasse", 5.2, (.330, .355, .430), None, .4, .75)
    brode("drap", "feuilles", 9.0, (.110, .170, .330), (2.0, 15), .1, .80, 4.0)
    M["crin"].diffuse_color, M["argent_"].diffuse_color = (.05, .06, .10, 1), (.62, .66, .76, 1)
    bd.PLANS.clear()
    bd.PLANS.update(drap=7.0, manche=4.2, doubl=5.0, culotte=5.0, cuirn=4.8, revers=4.5, cuir_r=3.6)
    o = []
    k = Chair(o, "homme", {"chest": .90, "clav": .95, "spine": .87, "upper": .90, "fore": .93, "mi": .93, "thigh": .93, "shin": .96})
    v, T = tete_corbeau()
    tv, D = k.vt, k.T
    r = np.random.default_rng(2)
    # Fraise de dentelle : deux etages de tuyaux, relevee sur la nuque
    for i, (r0, r1, z0, nb, am, inc) in enumerate(((8.4, 18.6, 152.4, 21, 1.55, .09), (8.0, 15.4, 155.6, 19, 1.35, .10))):
        def f(u, w):
            a = TAU * u
            rr = r0 + (r1 - r0) * w ** .9 * (1 + .05 * np.cos(a * nb))
            x, y = np.sin(a) * rr, 1.6 - np.cos(a) * rr * .98
            return x, y, z0 + (y - 1.6) * inc + am * np.sin(a * nb + i) * (.25 + .75 * w) + .6 * w - 1.6 * w ** 3
        G = grille(f, 7, nb * 8 + 1)[:, :-1]
        o.append(tag(_coque(G, "lin", None, (0, 1.6, z0 - 30), .32, .3, .1, .1, 0, nb * 7, 5, True, (0, 0, 0, 0), True, angle=44), "neck"))
    o.append(tag(col_montant(148.0, 154.0, 9.0, 8.6, "soie_r", "argent_", 1.0, 0), "neck"))
    # Jabot : trois volants de dentelle, epingles d'une lune
    for i, (z0, l, w_) in enumerate(((139.5, 11, 6.2), (144.5, 9.5, 5.4), (149.0, 8.0, 4.2))):
        def jab(u, w, z0=z0, l=l, w_=w_, i=i):
            x = u * 2 - 1
            q = pli(x * PI * 3.2 + i)
            return x * w_ * (.45 + .55 * w ** .7), -(15.4 - 1.2 * i) - 2.2 * w + 1.8 * x * x - 1.15 * q * (.3 + .7 * w), z0 - l * w * (1 - .28 * x * x) + .7 * q * w
        o.append(tag(_coque(grille(jab, 9, 49), "lin", None, (0, 0, z0), .30, .3, .1, .1, 0, 42, 7, False, (0, 0, 0, 0), True, angle=40), "chest"))
    for x in cabochon((0, -16.6, 149.0), 1.7, 2.0, "lueur", "argent_", (0, -1, .15), .7, 14, .6):
        o.append(tag(net(x, 24), "chest"))
    # Pourpoint matelasse, busc et boutons d'argent, basques
    corsage(k, D, lambda a: 149.0 - 3.0 * np.exp(-(a / .5) ** 2), lambda a: 98.0 - 5.0 * np.exp(-(a / .28) ** 2), "pourpoint", "argent_", .7, .8, .9, .3, (.5, .32), .7, lisse=1.2)
    for z in np.linspace(142, 101, 8):
        p = tv.onto(D, [(0, 0, z)], (0, -1, 0), 2.7)[0]
        o.append(tag(net(H.blob(tuple(p), (1.0, .8, 1.0), "argent_", sub=2), 25), "chest" if z > 122 else "belly"))
    for i in range(7):
        a0 = (i - 3) * .46
        f = lambda u, w, a0=a0: (np.sin(a0 + (u - .5) * .50) * (15.0 + 3.6 * w), -1.4 - np.cos(a0 + (u - .5) * .50) * (15.0 + 3.6 * w) * .80, 99 - 10.5 * w + 1.8 * np.abs(u * 2 - 1) ** 2 * w)
        o.append(pan(f, "pourpoint", "argent_", 8, 9, .5, .6, (0, 0, 95), "skirt", .12, (0, 1, 1, 1), "doubl", None, 8, 6))
    # Redingote : drap sombre double de rouge, couverte de plumes
    tr, tl = lambda z: -np.interp(z, [34, 92, 104, 128, 150], [1.15, .95, .86, .80, .80]), lambda z: np.interp(z, [34, 92, 104, 128, 150], [1.15, .95, .86, .80, .80])
    ourlet = lambda u: 24 * np.abs(np.cos(PI * u)) ** 2.0 + 10 * np.exp(-((u - .5) / .05) ** 2)
    q, G = manteau(D, tv, 150.0, 42, tr, tl, "drap", "argent_", "doubl", 1.5, (6, 18), 7, 1.9, ourlet, seed=2, taille=101, bord=.8)
    o.append(q)
    wv = lambda P: .45 * np.clip((99 - P[:, 2]) / 57, 0, 1) ** 1.4
    for q in sur_grille(G, -1.0, ((.88, 16), (.77, 16), (.66, 15), (.55, 14), (.45, 13), (.36, 12), (.27, 11), (.18, 10), (.10, 8)), lambda v_: 11 + 15 * v_, lambda v_: 2.1 + 1.8 * v_, 4, .05, .7, marge=7):
        o.append(etiquette(q, lambda P: (np.where(P[:, 2] > 98, H.ID["auto"], H.ID["skirt"]), wv(P))))
    for b_ in (0, 1):                                                            # revers de soie rouge
        Q = (G[:24, :8] if b_ == 0 else G[:24, -8:][:, ::-1])[:, ::-1]
        d = unit((Q - (0, -1, 0)) * (1, 1, 0))
        t_, w_ = np.linspace(0, 1, 8)[None, :, None], np.linspace(0, 1, 24)[:, None, None]
        c_ = Q[:, -1:] + (Q - Q[:, -1:]) * (.92 * np.sin(np.clip(w_ * 1.05 + .06, 0, 1) * PI) ** .6)
        c_ = c_ + d * (.9 + 1.4 * np.sin(t_ * PI * .7))
        o.append(tag(coque(c_, "soie_r", "argent_", (0, -1, 130), .5, .5, .2, .12, -.4, 9, 20, False, (0, 1, 1, 1), True, angle=24), "chest"))
    # Mantelet de plumes : lourd a gauche, court a droite
    for cote, rg in (("l", ((1.66, 11, 31, 3.3), (1.40, 10, 25, 3.2), (1.05, 9, 20, 3.0), (.66, 8, 15, 2.8), (.24, 6, 11, 2.4))), ("r", ((1.10, 8, 11, 2.3), (.72, 7, 10.5, 2.2), (.30, 6, 9.5, 2.1)))):
        s = 1 if cote == "l" else -1
        S = k.a * (s, 1, 1) + (-2.2 * s, .4, .6)
        ax = unit(A3(.40 * s, .05, .91))
        e1 = unit(A3(0, -1, 0) - ax * (A3(0, -1, 0) @ ax))
        e2 = np.cross(ax, e1)
        for i_, (ph, nb, l, w_) in enumerate(rg):
            for i in range(nb):
                a = PI * 1.06 * ((i + .5) / nb * 2 - 1) + .14 * (i_ % 2) + PI / 2 * s + r.uniform(-.06, .06)
                e_ = e1 * math.cos(a) + e2 * math.sin(a)
                nm = ax * math.cos(ph) + e_ * math.sin(ph)
                if nm[0] * s < -.42:
                    continue
                d = unit(e_ * math.cos(ph) - ax * math.sin(ph) + r.normal(0, .06, 3) + (0, 0, -.12))
                q = plume(S + nm * ((9.8 if s > 0 else 7.8) + .75 * i_), d, nm, l * r.uniform(.88, 1.12), w_, -.02 + .10 * r.random(), NUIT * r.uniform(.9, 1.4), REFLET if (i * 3 + i_) % 7 == 0 else BLEU * r.uniform(.8, 1.3), 8, int(r.random() < .35), int(r.integers(9999)))
                o.append(tag(q, "pad_" + cote))
        for x in cabochon(tuple(S + unit(A3(.22 * s, -.55, 1)) * (13.2 if s > 0 else 11.2)), 2.1, 2.1, "lueur", "argent_", unit(A3(.22 * s, -.55, 1)), .8, 14, .7):
            o.append(tag(net(x, 24), "pad_" + cote))
    # Manches a creves : soie rouge gonflee sous des lanieres de drap
    d_, f_, l_ = repere(k.b, k.a)
    k.membre(fourreau(k.b, k.a, (.22, 1.10), ([.22, .34, .55, .80, .98, 1.10], [5.0, 5.8, 6.4, 6.3, 5.0, 2.0]), "soie_r", None, 9, .55, 26, 50, dos=True, seed=5, nv=16), "auto")
    for i in range(7):
        a0 = i * TAU / 7

        def lan(u, w, a0=a0):
            t = .24 + .82 * w
            R = np.interp(t, [.22, .34, .55, .80, .98, 1.08], [5.6, 6.4, 7.0, 6.9, 5.7, 3.6])
            th = a0 + (u - .5) * (.60 - .10 * np.sin(w * PI))
            P = k.b + (k.a - k.b) * t[..., None] + (f_ * np.cos(th)[..., None] + l_ * np.sin(th)[..., None]) * R[..., None]
            return P[..., 0], P[..., 1], P[..., 2]
        k.membre(_coque(grille(lan, 12, 7), "manche", "argent_", tuple((k.a + k.b) / 2), .45, .42, .14, .10, -.3, 5, 9, False, (0, 0, 1, 1), angle=30, simple=True), "auto")
    k.membre(fourreau(k.b, k.a, (.17, .31), ([.17, .24, .31], [5.6, 6.2, 6.0]), "drap", "argent_", 0, 0, 7, 36, .6, .5, (1, 1), dos=True, nv=5), "auto")
    k.membre(fourreau(k.c, k.b, (.30, 1.14), ([.30, .55, .85, 1.0, 1.14], [4.8, 5.4, 6.2, 6.1, 5.4]), "manche", None, 4, .4, 20, 36, fronce=((.95, .10, 40, .5),), seed=8, nv=16), "auto")
    # Gants rouges a grande manchette, dentelle au poignet
    k.membre(fourreau(k.c, k.b, (.02, .46), ([.02, .10, .28, .46], [3.9, 4.6, 6.6, 8.4]), "cuir_r", "argent_", 0, 0, 14, 40, .6, .6, (0, 1), dos=True, nv=9, fil=None) if False else fourreau(k.c, k.b, (.02, .46), ([.02, .10, .28, .46], [3.9, 4.6, 6.6, 8.4]), "cuir_r", "argent_", 0, 0, 14, 40, .6, .6, (0, 1), dos=True, nv=9), "lowerarm_l")
    dd, ff, ll = repere(k.c, k.b)
    g_ = lambda u, w: np.moveaxis(k.c + (k.b - k.c) * (.40 + .16 * w)[..., None] + (ff * np.cos(TAU * u)[..., None] + ll * np.sin(TAU * u)[..., None]) * (7.0 + 1.6 * w + .9 * w * np.sin(TAU * u * 13))[..., None], -1, 0)
    k.membre(_coque(grille(g_, 5, 79)[:, :-1], "lin", None, tuple(k.b), .26, .3, .1, .1, 0, 78, 4, True, (0, 0, 0, 0), True, angle=30), "lowerarm_l")
    for z_, nom in ((lambda p: p[:, 0] > 0, "hand_l"), (lambda p: p[:, 0] < 0, "hand_r")):
        q = k.peau(MAIN, z_, "cuir_r", nom="gant")
        setV(q, getV(q) + getN(q) * .18)
        apply_mod(q, "DECIMATE", ratio=.42)
        o.append(tag(net(q, 26), nom))
    # Ceinture de soie, baudrier, fourreau de l'epee
    obi(k, 101.0, 3.3, "soie_r", None, 2.0, .8, plis=2)
    o += noeud((12.5, -9.5, 100.0), "soie_r", "argent_", .85, "pelvis", (30, 22), -1, 3.2)
    o.append(bague(tv, D, 96.2, 1.3, 3.4, 1.2, "cuirn", "argent_", 3.4, .6, t="pelvis", bord=.35, r=22))
    a, b = A3(17.0, -5.0, 97.5), A3(30.0, 31.0, 46.0)
    d = unit(b - a)
    o.append(tag(poutre([a, (a + b) / 2 + (1.0, 0, -1.5), b], [2.1, 1.8, 1.3], [1.25, 1.1, .8], "cuirn", (1, 0, 0), 3.0, 10, 14, 22), "pelvis"))
    for t_, l in ((.02, 2.6), (.34, 1.5), (.95, 4.0)):
        p = a + (b - a) * t_ + (4 * t_ * (1 - t_)) * A3(1.0, 0, -1.5)
        o.append(tag(poutre([p - d * l * .5, p + d * l * .5], [2.4 - .8 * t_], [1.55 - .5 * t_], "argent_", (1, 0, 0), 3.2, 10, 3, 22), "pelvis"))
    o.append(tag(net(pointe([b, b + d * 3.5, b + d * 6.5], 1.2, .05, "argent_", 7, 6, None, [1, .7, .03]), 22), "pelvis"))
    # Culotte bouffante, bottes a revers, eperons
    k.membre(fourreau(k.g + (0, 0, -3), k.h + (.4, 0, 0), (0, 1), ([0, .08, .22, .50, .80, 1], [6.0, 6.9, 8.2, 8.9, 9.2, 9.0]), "culotte", None, 7, .7, 26, 56, fronce=((.10, .09, 60, .7),), seed=3, nv=22))
    F = chausse(k, "cuirn", "sombre", 45, 2.6, 1.10)
    vj = k.vj
    k.membre(tailler(plaque(vj, F, .1, 1.3, np.maximum(vj.Z - 2.4, .02 - vj.Z), "sombre", 1300, .3), 3.0, .6), "foot_l")
    dj, fj, lj = repere(k.p, k.g)

    def rev(u, w):                                                               # revers en entonnoir, plus haut devant, qui retombe
        a, t = TAU * u, .98 + .07 * np.cos(TAU * u) - .27 * w
        R = 7.4 + 3.6 * np.sin(np.clip(w, 0, 1) * PI * .62) + .35 * np.sin(a * 5 + 1) * w
        P = k.p + (k.g - k.p) * t[..., None] + (fj * np.cos(a)[..., None] + lj * np.sin(a)[..., None]) * R[..., None]
        return P[..., 0], P[..., 1], P[..., 2]
    k.membre(_coque(grille(rev, 9, 45)[:, :-1], "revers", "argent_", tuple(k.p + (k.g - k.p) * .8), .7, .7, .2, .15, -.4, 42, 8, True, (0, 1, 0, 0), True, angle=32), "calf_l")
    k.membre(fourreau(k.p, k.g, (.10, .97), ([.10, .30, .55, .80, .97], [4.9, 5.9, 7.3, 7.4, 7.7]), "cuirn", None, 4, .35, 22, 42, fronce=((.16, .10, 34, .8),), dos=True, seed=9, nv=18), "calf_l")
    sangles_nettes(k, F, (9.5,), "cuir_r", "argent_", 1.0)
    p = k.p + A3(0, 6.2, -.6)
    k.membre(net(tube([p + (0, 0, 0), p + (0, 3.2, .6), p + (0, 5.4, .4)], [.7, .55, .45], 6, M["argent_"]), 24), "calf_l")
    for i in range(6):
        a_ = i * TAU / 6
        k.membre(net(pointe([p + (0, 6.0, .4), p + (0, 6.0 + math.cos(a_) * 2.3, .4 + math.sin(a_) * 2.3)], .5, .04, "argent_", 4, 4), 20), "calf_l")
    o += [to_hand(q, -1) for q in rapiere()]
    log("corps")
    return o, T


def voir_arme(f, nom, vues=None):
    """L'arme seule, couleurs a plat."""
    reset()
    armes.tissus()
    mats3(**MATIERES())
    L = f()
    P = np.concatenate([getV(q) for q in L])
    lo, hi = P.min(0), P.max(0)
    log("arme", nom, "triangles", sum(len(q.data.loops) - 2 * len(q.data.polygons) for q in L), "de", lo.round(), "a", hi.round())
    c, h = tuple((lo + hi) / 2), max(hi[2] - lo[2], (hi[1] - lo[1]) * 1.6)
    croquis("A" + str(nom), vues or [("a", 0, 0, h * 2.75, (420, 1000), c), ("b", -55, 12, h * 2.75, (420, 1000), c), ("c", -25, 6, h * .75, (420, 1000), (0, 0, 8))])


if __name__ == "__main__":
    if sys.argv[-1].startswith("arme"):
        voir_arme(rapiere, 15)
        log("FINI")
    else:
        principal(globals())
