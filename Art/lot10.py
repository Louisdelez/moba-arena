"""Outils communs aux champions 10 a 13 (Lior, Isaure, Brannoc, Ysra). Ne contient aucun champion.

principal2(globals()) : comme heros4.principal, plus  arme<N>  (l'arme seule, couleurs a plat -> K_A<N>_a/b/c.png).
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import heros4
from heros4 import *
import armes
from armes import acier_, bagues, braise_, courbe, filet_, matieres, miroir, poignee, ruban_, tranche

brancher(sys.modules[__name__])

S_ = lambda c, **k: (c, dict(soie=1, **k))
CUIR_ = lambda c, **k: (c, dict(rough=.52, edge=1.8, scale=.07, ao=6, bump=.1, cavity=.9, **k))
LAITON_ = lambda c, **k: (c, dict(rough=.32, metal=1.0, edge=1.9, scale=.05, ao=5, bump=.05, cavity=.9, **k))
GLOW_ = lambda c: (c, dict(glow=1))


def jette(L):
    for q in L:
        bpy.data.objects.remove(q)


def deux(L, axe=1):
    """La piece et son reflet."""
    return L + miroir(L, axe)


def bouge(L, d):
    for q in L:
        setV(q, getV(q) + np.asarray(d, float))
    return L


def tags(L, t, w=0.0):
    return [tag(q, t, w) if w else tag(q, t) for q in L]


def tour(pr, mat, axe="z", c=(0, 0, 0), seg=16, sq=(1, 1), angle=22):
    """Piece tournee : pr = [(rayon, position le long de l'axe)]."""
    o = lathe(pr, seg, M[mat], "tour")
    V = getV(o)
    a, b, z = V[:, 0] * sq[0], V[:, 1] * sq[1], V[:, 2]
    V = {"z": (a, b, z), "x": (z, a, b), "y": (b, z, a)}[axe]
    setV(o, np.stack(V, 1) + np.asarray(c, float))
    return net(o, angle)


def anneau_(c, u, w, r, e, mat, n=25, seg=6, angle=24, aplat=None):
    """Anneau dans le plan (u, w)."""
    a = np.linspace(0, TAU, n)
    P = np.asarray(c, float) + np.outer(np.cos(a) * r, unit(u)) + np.outer(np.sin(a) * r, unit(w))
    return net(tube(P, [e] * n, seg, M[mat]), angle)


def chaine_(P, r, mat, ep=.62, seg=5, m=11, aplati=.80):
    """Vrais maillons alternes le long d'un trajet."""
    P = spline(np.asarray(P, float), 200)
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    n = max(2, int(L[-1] / (r * 1.9)))
    o = []
    for i in range(n):
        s = (i + .5) / n * L[-1]
        c = np.array([np.interp(s, L, P[:, k]) for k in range(3)])
        k = int(np.clip(np.searchsorted(L, s), 1, 198))
        d = unit(P[k + 1] - P[k - 1])
        u = unit(np.cross(d, (.2, 1, .3)))
        w = np.cross(d, u)
        a = np.linspace(0, TAU, m)
        Q = c + d * (np.cos(a) * r * 1.35)[:, None] + (u if i % 2 else w) * (np.sin(a) * r * aplati)[:, None]
        o.append(net(tube(Q, r * ep * .5, seg, M[mat]), 22))
    return o


def applique(v, D, cx, z, w, h, off, mat, trim=None, ep=.6, bord=.45, d=(0, -1, 0), n=6, m=7, forme=None, t="chest", bas=-.4, fil=None):
    """Poche, ecusson ou plaque posee sur la surface D : rectangle (2w x 2h) projete le long de d ; forme(u, k) -> (x, z) relatifs."""
    u, k = np.meshgrid(np.linspace(-1, 1, m), np.linspace(1, -1, n))
    X, Z = (cx + u * w, z + k * h) if forme is None else (cx + forme(u, k)[0], z + forme(u, k)[1])
    P = np.stack([X, np.zeros_like(X), Z], 2) if abs(d[1]) > .5 else np.stack([np.zeros_like(X), X, Z], 2)
    G = v.onto(D, P.reshape(-1, 3), d, off).reshape(n, m, 3)
    i = 1 if abs(d[1]) > .5 else 0
    G[..., i] = flou(flou(G[..., i], .8, 0), .8, 1)
    c = G.mean((0, 1)) - np.asarray(d, float) * 30
    return tag(coque(G, mat, trim, tuple(c), ep, bord, .22, .14, bas, m + 2, n + 1, False, (1, 1, 1, 1) if trim else (0, 0, 0, 0), angle=24, fil=fil), t)


def veste_(tv, D, mat, trim, doublure, z0, z1, ouv, off, evase, plis=8, amp=.5, ourlet=None, creux=0.0, n=26, m=88, bord=1.1, t="auto", cotes=(0, 1, 1, 1), ep=.7, tourne=0.0, fil=None, nu=80, nv=20, seed=1, lisse=.9):
    """Vetement ouvert devant : ouv(w) = demi-ouverture (radians), off(w), evase(w) = ecart en plus."""
    g = np.random.default_rng(seed).uniform(0, TAU, 3)

    def f(u, w):
        o_ = ouv(w)
        th = tourne + o_ + (TAU - 2 * o_) * u
        z = z0 + (z1 - z0) * w + (ourlet(u) if ourlet else 0) * w ** 3
        G = enroule(tv, D, (0, -1.2, 70), (0, -1.2, 160), th, (z - 70) / 90, off, 34, lisse)
        d = unit(G * (1, 1, 0) + (0, 1.2, 0))
        G = G + d * (evase(w) + amp * (.25 + w) * pli(th * plis + g[0] + .8 * np.sin(th * 2 + g[1])))[..., None]
        return G[..., 0], G[..., 1], G[..., 2]
    G = grille(f, n, m)
    return tag(coque(G, mat, trim, (0, -1, (z0 + z1) / 2), ep, bord, .26, .18, 0, nu, nv, False, cotes, True, doublure=doublure, fil=fil, angle=24), t), G


def echarpe(anneaux_, mat, plis=5):
    """Echarpe roulee autour du cou : [(z, rayon, epaisseur, bascule avant)]."""
    out = []
    for i, (z, rx, e, tl) in enumerate(anneaux_):
        a = np.linspace(0, TAU, 40, endpoint=False)[None]
        c = np.linspace(0, TAU, 11)[:, None]
        f_ = 1 + .16 * pli(a * plis + c * 1.0 + i) + .10 * np.sin(a * 3 + i)
        X = np.stack([np.sin(a) * (rx + np.cos(c) * e * f_), .6 - np.cos(a) * (rx * 1.02 + np.cos(c) * e * f_), z + tl * np.cos(a) + np.sin(c) * e * 1.05 * f_ - 1.5 * (np.cos(a) > 0) * np.cos(a)], 2)
        out.append(tag(coque(X[::-1], mat, None, (0, .6, z), .3, .3, .1, .1, 0, 40, 10, True, (0, 0, 0, 0)), "neck"))
    return out


def main_(k, c_, mat="chair", teint=None, gonfle=0.0, ratio=.6, garde=None, angle=24):
    """Main gauche (c_ = 1) ou droite (-1), nue ou gantee."""
    f = lambda p: (p[:, 0] * c_ > 0) & (garde(p) if garde else True)
    q = k.peau(MAIN, f, mat, **({"teint": teint} if teint is not None else {}), nom="main")
    if gonfle:
        setV(q, getV(q) + getN(q) * gonfle)
    apply_mod(q, "DECIMATE", ratio=ratio)
    return tag(net(q, angle), "hand_l" if c_ > 0 else "hand_r")


def chair_(k, zones, garde, teint, nom="peau", ratio=.6, t="auto"):
    q = k.peau(zones, garde, teint=teint, nom=nom)
    if ratio < 1:
        apply_mod(q, "DECIMATE", ratio=ratio)
    return tag(net(q, 24), t)


def mouton(P, base, L=1.5, n=170, faces=5200, c=(.40, .31, .20), bout=(.80, .72, .58), seed=1, t="chest", h=.42, larg=(.6, 1, 1, .6), plat=None, mat="crin", ecrase=1.0):
    """Peau de mouton : un boudin couvert de grosses boucles de laine fondues, creux sombres et bosses claires."""
    g = np.random.default_rng(seed)
    S = spline(np.asarray(P, float), 80)
    R_ = np.interp(np.linspace(0, 1, 80), np.linspace(0, 1, len(larg)), larg) * base
    m = base + L * 2 + 1.5
    v = Vol(S.min(0) - m, S.max(0) + m, h)
    w = v.new()
    w.add(limb([tuple(p) for p in S[::4]], list(R_[::4])))
    base_ = w.D.copy()
    T = unit(np.gradient(S, axis=0))
    for i in range(n):
        k = int(np.clip((i + g.uniform(0, 1)) / n, 0, .999) * 80)
        a = i * 2.39996 + g.uniform(-.3, .3)
        u = unit(np.cross(T[k], (.1, .2, 1)))
        d = u * math.cos(a) + np.cross(T[k], u) * math.sin(a)
        r = L * g.uniform(.75, 1.3)
        w.add(ell(tuple(S[k] + d * (R_[k] + r * .15)), tuple(np.array((r, r, r * .85)) * g.uniform(.85, 1.15, 3))), .45)
    o = v.mesh(w.D, M[mat], faces)
    Q = getV(o)
    k = sstep(-.1, L * .95, v.at(base_, Q))
    c, bout = np.asarray(c, float), np.asarray(bout, float)
    set_col(o, "peint", np.concatenate([np.clip(melange(np.tile(c * .55, (len(Q), 1)), bout, k) * g.uniform(.94, 1.06, (len(Q), 1)), 0, 1), np.zeros((len(Q), 1))], 1).astype(np.float32))
    return tag(net(o, 30), t)


def motif(nom, A):
    """Range une image 0..1 (lignes de bas en haut) parmi les motifs a broder."""
    img = bpy.data.images.new(nom, A.shape[1], A.shape[0], alpha=False, float_buffer=True)
    img.colorspace_settings.name = "Non-Color"
    img.pixels.foreach_set(np.repeat(np.clip(A, 0, 1).astype(np.float32)[..., None], 4, 2).ravel())
    img.update()
    AT.MOTIFS[nom] = img


def monde(P, s=-1):
    """Repere de l'arme -> monde."""
    return prise(P, s)


def voir_arme(L, i, vues=None):
    log("arme", i, "triangles", sum(len(q.data.loops) - 2 * len(q.data.polygons) for q in L))
    P = np.concatenate([getV(q) for q in L])
    lo, hi = P.min(0), P.max(0)
    c, h = tuple((lo + hi) / 2), float(max(hi - lo))
    croquis("_A%d" % i, vues(c, h) if vues else [("a", 0, 0, h * 2.75, (620, 1240), c), ("b", -48, 12, h * 2.75, (620, 1240), c), ("c", 0, 4, h * 1.2, (760, 1000), (c[0], c[1], hi[2] - h * .20))])


def principal2(g):
    for what in sys.argv[sys.argv.index("--") + 1:]:
        i = int("".join(c for c in what if c.isdigit()))
        if what.startswith("arme"):
            reset()
            rig(g.get("SQUELETTE", "Manny"))
            armes.tissus()
            g["matieres_"]()
            L = g["arme_seule"]()
            voir_arme(L, i, g.get("vues_arme"))
        else:
            heros4.lance(i, what.startswith("champion"), g)
    log("FINI")
