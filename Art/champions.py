"""Les cinq autres champions, meme atelier que Kaldor : anatomie d'adulte, visages sculptes, cheveux en meches taillees,
cuirs et tissus ajustes au corps, plaques superposees.

Lancer : blender -b --factory-startup -P Art/champions.py -- apercu1 | champion1 ...
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import champion as K
from champion import *
from heroes import cloth, skirt, tdm
from skin_tags import TAGS

PI = math.pi
_tube = tube


def tube(path, radii, seg=12, mat=None, smooth=True):
    P = np.asarray(path, np.float32)
    o = _tube(P, np.broadcast_to(np.asarray(radii, np.float32), len(P)), seg, mat)
    if not smooth:
        o.data.polygons.foreach_set("use_smooth", [False] * len(o.data.polygons))
    return o


# ------------------------------------------------------------------ Cheveux
PROF = np.array([(-1, 0), (-.64, .42), (-.30, .66), (-.04, .34), (.28, .70), (.64, .40), (1, 0), (.36, -.28), (-.36, -.28)], np.float32)
VAL = np.array([.55, .95, 1.30, .48, 1.42, .90, .55, .40, .40], np.float32)


def crin(name="crin", glow=False):
    """Cheveux peints : couleur par sommet, racines sombres, cretes claires."""
    return peau(name, .50, .75, .80, glow)


def meche(pts, w, c, mat="crin", n=18, larg=(.30, .82, 1, .94, .74, .40, .03), ep=.62, bout=None, lueur=0.0, axe=(0, -1, 171)):
    """Meche taillee : ruban epais a deux cretes et un sillon, effile. bout : couleur de la pointe."""
    P = spline(np.asarray(pts, float), n)
    t = np.linspace(0, 1, n)
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    O = P - np.stack([np.full(n, axe[0]), np.full(n, axe[1]), np.minimum(P[:, 2], axe[2])], 1)
    O -= T * (O * T).sum(1)[:, None]
    O /= np.linalg.norm(O, axis=1)[:, None] + 1e-6
    S = np.cross(T, O)
    W = np.interp(t, np.linspace(0, 1, len(larg)), larg) * w
    m = len(PROF)
    V = (P[:, None] + S[:, None] * (W[:, None] * PROF[None, :, 0])[..., None] + O[:, None] * (W[:, None] * ep * PROF[None, :, 1])[..., None]).reshape(-1, 3)
    F = [(i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k) for i in range(n - 1) for k in range(m)]
    a, b, d = V[F[2 * m + 2][0]], V[F[2 * m + 2][1]], V[F[2 * m + 2][3]]
    if np.dot(np.cross(b - a, d - a), O[2]) < 0:
        F = [q[::-1] for q in F]
    o = mesh("meche", V, F, M[mat])
    c = np.asarray(c, float)
    col = np.tile(c, (n, 1))
    if bout is not None:
        col = col + (np.asarray(bout, float) - col) * sstep(.30, .95, t)[:, None]
    g = np.interp(t, [0, .22, .58, 1], [.50, .95, 1.22, 1.0])
    C = col[:, None] * g[:, None, None] * VAL[None, :, None]
    A = np.repeat((lueur * sstep(.35, .98, t))[:, None], m, 1)
    set_col(o, "peint", np.concatenate([np.clip(C, 0, 1), A[..., None]], 2).reshape(-1, 4).astype(np.float32))
    return o


def calotte(v, c, ep=.75, front=6.4, tempe=1.6, nuque=-7.5, mat="crin", lueur=0.0):
    """Masse des cheveux plaquee sur le crane, striee."""
    X, Y, Z = v.X - EYE[0], v.Y - EYE[1], v.Z - EYE[2]
    th = np.degrees(np.arctan2(np.abs(X), -(Y + .5)))
    zl = np.interp(th, [0, 18, 40, 58, 74, 90, 110, 140, 180], [front, front + .3, front - .6, (front + tempe) / 2, tempe, tempe - 2.0, -1.0, (nuque - 1) / 2 - 1, nuque])
    ph = np.arctan2(X, Z + 5)
    st = np.abs(np.sin(ph * 11 + .5 * np.sin(Y * .5))) ** .6 * .5
    D = smax(v.D - (ep + st * sstep(0, 3, Z - zl)), np.broadcast_to((zl - Z) * .7, v.n).astype(np.float32), .3).astype(np.float32)
    o = v.mesh(D, M[mat], 6000, 0, "calotte")
    P = getV(o) - EYE
    s = np.abs(np.sin(np.arctan2(P[:, 0], P[:, 2] + 5) * 11 + .5 * np.sin(P[:, 1] * .5)))
    C = np.asarray(c, float)[None] * (.42 + .85 * s ** 1.4)[:, None]
    set_col(o, "peint", np.concatenate([np.clip(C, 0, 1), np.full((len(P), 1), lueur)], 1).astype(np.float32))
    return o


# ------------------------------------------------------------------ Tete de femme
def tete_femme(skin=(.56, .33, .235), iris=(.10, .30, .12), levres=(.38, .10, .085), fard=(.14, .06, .05), sourcil=(.10, .04, .02), oreille=0.0, h=.21, encre=None):
    """Visage de femme adulte : pommettes hautes, yeux en amande, nez fin, levres dessinees."""
    E = EYE
    v = Vol(E + (-13, -13, -22), E + (13, 16, 15), h)

    def p(x, y, z):
        return (E[0] + x, E[1] + y, E[2] + z)
    v.add(ell(p(0, 1.9, 3.1), (6.9, 9.0, 7.9)))
    v.add(ell(p(0, -2.8, 4.5), (5.7, 5.0, 5.2)), 2.5)
    v.add(ell(p(0, -2.8, -2.7), (5.35, 4.9, 7.2)), 2.2)
    v.add(limb([p(0, 1.8, -5), p(0, 2.3, -13), p(0, 3.0, -23)], [4.2, 4.15, 5.3]), 1.8)
    v.add(mir(limb([p(5.45, 1.3, -3.8), p(5.0, -.2, -6.7), p(3.1, -4.3, -9.0), p(1.0, -6.5, -10.0)], [1.05, 1.05, .95, .9])), 2.4)
    v.add(ell(p(0, -7.15, -9.55), (1.55, 1.35, 1.25)), 1.3)
    v.add(mir(limb([p(6.2, .3, -.8), p(5.2, -4.0, -1.5), p(3.8, -5.8, -2.3)], [.5, .85, .85])), 3.0)
    v.add(mir(limb([p(5.9, -3.6, 2.0), p(4.2, -6.2, 2.9), p(2.0, -7.3, 2.6), p(.7, -7.5, 1.8)], [.45, .50, .48, .42])), 1.6)
    v.sub(mir(ell(p(3.05, -9.05, .0), (2.35, 1.9, 1.55))), 1.7)
    v.add(mir(ell(p(3.3, -4.4, -4.4), (2.0, 2.25, 2.9))), 2.4)
    v.add(mir(limb([p(5.4, 2.2, -5.2), p(3.7, .1, -12), p(1.2, -1.3, -19)], [.7, .95, .7])), 1.1)
    # Nez
    v.add(limb([p(0, -7.4, 1.6), p(0, -7.9, -.2), p(0, -9.0, -2.2), p(0, -9.75, -3.25)], [.40, .38, .42, .56]), .9)
    v.add(ell(p(0, -9.65, -3.55), (.80, .80, .66)), .5)
    v.add(mir(limb([p(.4, -7.0, .6), p(.55, -7.7, -1.4), p(.72, -8.1, -3.2)], [.42, .58, .68])), 1.1)
    v.add(mir(ell(p(.90, -8.35, -3.70), (.52, .92, .54))), .45)
    v.sub(mir(ell(p(.52, -9.15, -4.35), (.32, .52, .30))), .2)
    # Bouche
    v.add(ell(p(0, -6.7, -6.4), (2.6, 1.8, 2.0)), 1.3)
    v.sub(limb([p(0, -8.95, -4.6), p(0, -8.8, -5.4)], [.18, .24]), .5)
    v.add(limb([p(-2.1, -7.55, -6.30), p(-.85, -8.50, -5.92), p(0, -8.58, -6.08), p(.85, -8.50, -5.92), p(2.1, -7.55, -6.30)], [.12, .42, .36, .42, .12], 25), .30)
    v.add(limb([p(-1.9, -7.60, -6.62), p(-.75, -8.42, -7.00), p(.75, -8.42, -7.00), p(1.9, -7.60, -6.62)], [.14, .52, .52, .14], 25), .35)
    lips = limb([p(-2.15, -7.7, -6.45), p(0, -8.7, -6.45), p(2.15, -7.7, -6.45)], [.20, .92, .20], 21)
    v.sub(limb([p(-2.25, -7.9, -6.42), p(-1.0, -8.92, -6.36), p(0, -9.12, -6.46), p(1.0, -8.92, -6.36), p(2.25, -7.9, -6.42)], [.08, .13, .13, .13, .08], 25), .16)
    v.sub(limb([p(-1.2, -8.2, -8.15), p(0, -8.5, -8.05), p(1.2, -8.2, -8.15)], [.25, .32, .25]), .8)
    # Paupieres
    ex = 2.95
    v.add(mir(ell(p(ex, -4.92, .04), (2.00, 1.72, 1.86))), .6)
    x, z = np.abs(v.X - E[0]) - ex, v.Z - E[2]
    f_up = lambda q: .66 * (1 - ((q + .16) / 1.80) ** 2) + .12 * q
    f_lo = lambda q: -.52 * (1 - ((q - .10) / 1.84) ** 2) + .12 * q
    fente = np.maximum(np.maximum(z - f_up(x), f_lo(x) - z) * .85, v.Y - (E[1] - 4.9))
    v.D = smax(v.D, -np.broadcast_to(fente, v.n), .10).astype(np.float32)
    v.sub(mir(limb([p(1.5, -6.2, .98), p(2.9, -6.7, 1.24), p(4.8, -5.6, .92)], [.06, .12, .07])), .25)
    # Oreilles
    for s in (1, -1):
        q = rot(0, -8 * s, 24 * s)
        v.add(ell(p(s * 6.95, 1.5, -1.1), (.65, 1.6, 2.6), q), .5)
        v.sub(ell(p(s * 7.55, 1.1, -.8), (.55, .85, 1.55), q), .3)
        if oreille:
            v.add(limb([p(s * 7.0, 1.4, -.2), p(s * 8.2, 3.4 + oreille * .2, 1.8), p(s * (8.8 + oreille * .22), 5.0 + oreille * .5, 3.0 + oreille * .35)], [1.25, 1.0, .10], None, ((1, -.3, 0), .5)), .6)
    o = v.mesh(v.D, M["peau"], 15000, 1, "tete")
    P = getV(o) - E
    A = P.copy()
    A[:, 0] = np.abs(A[:, 0])
    sk = np.array(skin)
    c = np.tile(sk.astype(np.float32), (len(P), 1))
    n = fbm(P / 2.4, 3, 9)

    def mix(col, w):
        nonlocal c
        c = c + (np.array(col, np.float32) - c) * np.clip(w, 0, 1)[:, None]
    mix(sk * 1.16, g3(P, (0, -7, 5.0), (3.8, 4, 2.4)) * .8 + g3(P, (0, -9.6, -1.5), (.6, 2, 2.4)) * .9 + g3(A, (4.6, -5.4, -1.6), (1.6, 2, 1.0)) * .7 + g3(P, (0, -8, -9.6), (1.3, 1.5, 1.0)) * .5)
    mix(sk * (1.10, .66, .60), g3(A, (4.6, -5.8, -3.2), (2.0, 2.6, 1.5)) * .65 + g3(P, (0, -10, -3.6), (1.1, 1.0, .9)) * .4 + (A[:, 0] > 6.8) * .5)
    mix(sk * (.70, .54, .52), g3(A, (5.2, -4.4, -5.4), (1.2, 2.4, 2.4)) * .35)
    q = A[:, 0] - ex
    oe = (np.abs(q) < 2.3) & (P[:, 1] < -4)
    d_up, d_lo = P[:, 2] - f_up(np.clip(q, -1.85, 1.9)), f_lo(np.clip(q, -1.85, 1.9)) - P[:, 2]
    mix(fard, oe * (sstep(1.5, .1, d_up) * (d_up > -.3) * .85 + sstep(.9, .05, d_lo) * (d_lo > -.3) * .50) * sstep(2.4, 1.6, np.abs(q)))
    mix((.012, .006, .008), oe * (sstep(.26, .10, np.abs(d_up)) + sstep(.15, .04, np.abs(d_lo)) * .7) * sstep(2.1, 1.7, np.abs(q)))
    li = lips[0](*(P + E).T)
    mix(levres, sstep(.10, -.06, li) * .95)
    mix(np.array(levres) * 1.7 + .05, sstep(.05, -.10, li) * g3(P, (.5, -8.8, -7.0), (.7, .8, .22)) * .7)
    if encre is not None:                                   # peinture de visage
        mix(encre, sstep(.24, .10, np.abs(A[:, 0] - 3.0 - (P[:, 2] + 2) * -.05)) * sstep(-1.0, -1.4, P[:, 2]) * sstep(-5.6, -3.4, P[:, 2]) * (P[:, 1] < -3) * .9)
        mix(encre, g3(P, (0, -8, 4.6), (.35, 2, 1.0)) * 1.4)
    mix(sk * .60, sstep(-11, -16, P[:, 2]) * .7)
    c *= (1 + n * .07)[:, None]
    set_col(o, "peint", np.concatenate([np.clip(c, 0, 1), np.ones((len(c), 1))], 1))
    z = P[:, 2]                                             # menton remonte : visage plus court et plus jeune
    P[:, 2] = np.where(z > 0, z, np.where(z > -10.5, z * .90, z + 1.05 * sstep(-22, -10.5, z)))
    P[:, 0] *= 1 - .05 * sstep(-3, -8, z) * sstep(-12, -9, z)
    setV(o, P + E)
    T = [tag(o, "auto")]
    for s in (1, -1):
        T += [tag(e, "head") for e in oeil(s, iris, 0, 1.50, (ex, -4.94))]
        xs = np.linspace(-1.78, 2.35, 13)
        zz = np.array([f_up(min(a, 1.62)) + max(0, a - 1.62) * .62 for a in xs]) + .04
        yy = -4.92 - 1.72 * np.sqrt(np.clip(1 - (xs / 2.55) ** 2 - (zz / 2.1) ** 2, .05, 1)) - .06
        T.append(tag(tube([p(s * (ex + a), b, d) for a, b, d in zip(xs, yy, zz)], np.interp(xs, [-1.78, -.6, .8, 1.7, 2.35], [.05, .13, .17, .15, .02]), 6, M["lash"]), "head"))
        B = [(1.25, 2.25), (2.5, 2.80), (3.8, 3.30), (4.9, 3.05), (5.6, 2.40)]
        S_ = v.onto(v.D, spline([p(s * a, 0, b) for a, b in B], 16), (0, -1, 0), .02)
        S_ = np.stack([S_[:, 0], spline(S_[::5], 16)[:, 1], S_[:, 2]], 1)
        g = tube(S_, np.interp(np.linspace(0, 1, 16), [0, .15, .55, .85, 1], [.12, .25, .22, .12, .02]), 6, M["peau"])
        set_col(g, "peint", np.tile((*sourcil, 1), (len(g.data.vertices), 1)).astype(np.float32))
        T.append(tag(g, "head"))
    log("visage")
    return v, T


# ------------------------------------------------------------------ Corps et vetements ajustes
class Corps:
    def __init__(s, o, fem=True):
        s.o, s.fem = o, fem
        s.a, s.b, s.c, s.h, s.g, s.p, s.e = (np.array(j(n, 1), float) for n in ("upperarm", "lowerarm", "hand", "thigh", "calf", "foot", "ball"))
        v = s.vt = Vol((-29, -26, 76), (29, 23, 163), .42)
        T = v.new()
        if fem:
            T.add(ell((0, -.8, 127), (13.0, 9.2, 15)))
            T.add(ell((0, -1.8, 110), (10.0, 7.6, 13)), 4)
            T.add(ell((0, -.8, 94), (14.8, 10.2, 10)), 5)
            T.add(mir(ell((5.6, -6.2, 129), (5.6, 5.0, 5.8))), 3.5)
            T.add(mir(limb([(1.5, 1.2, 150), (9, 1.8, 146.6), s.a + (-1, 0, 0)], [3.8, 3.8, 4.7])), 3)
            RA, RB, RH, RG = [4.9, 4.7, 3.9], [3.9, 4.3, 2.9], [9.0, 9.2, 7.7, 5.3], [4.9, 6.0, 4.2, 3.2]
        else:
            T.add(ell((0, -.8, 127), (15.4, 10.4, 16.5)))
            T.add(ell((0, -2.0, 109), (12.0, 8.6, 13.5)), 4)
            T.add(ell((0, -1.2, 94), (13.8, 9.8, 9.5)), 4)
            T.add(mir(ell((6.6, -6.0, 131), (7.8, 5.6, 6.8))), 3)
            T.add(mir(limb([(2, 2.0, 152), (10, 2.4, 148.4), s.a + (-1, 0, .3)], [4.8, 4.9, 6.0])), 3)
            RA, RB, RH, RG = [6.2, 6.3, 4.9], [4.9, 5.4, 3.6], [9.0, 9.6, 8.4, 6.0], [5.5, 7.1, 5.0, 3.8]
        s.T = T.D
        v = s.vb = Vol((7, -35, 84), (63, 17, 154), .45)
        T = v.new()
        a, b, c = s.a, s.b, s.c
        T.add(limb([a, (a + b) / 2, b], RA))
        T.add(limb([b, b * .62 + c * .38, c], RB), 2)
        s.A = T.D
        v = s.vj = Vol((-1.6, -27, -.6), (30, 16, 104), .42)
        T = v.new()
        a, b, c = s.h, s.g, s.p
        T.add(limb([a * (0, 1, 1) + (a[0] * .62, -.4, 1.5), a * .92 + b * .08 + (-.9, -.4, 0), a * .74 + b * .26 + (.2, -.6, 0), a * .4 + b * .6 + (.4, -1.2, 0), b], [RH[0] * .50, RH[0] * .84] + RH[1:]))
        T.add(limb([b, b * .70 + c * .30 + (.6, 2.5, 0), b * .32 + c * .68 + (.2, .9, 0), c], RG), 2)
        s.L = T.D

    # -- rangement des pieces : au centre, ou en double sur les membres
    def tronc(s, q, t="auto"):
        s.o.append(tag(q, t))

    def membre(s, q, t="auto", cotes="lr"):
        r = mirror(q)
        if "l" in cotes:
            s.o.append(tag(q, t))
        else:
            bpy.data.objects.remove(q)
        if "r" in cotes:
            s.o.append(tag(r, t[:-1] + "r" if t[-2:] == "_l" else t))
        else:
            bpy.data.objects.remove(r)

    def base(s, torse, jambes, bras, plis=.55):
        v = s.vt
        s.tronc(v.mesh(s.T, M[torse], 5000))
        v = s.vb
        t, r, dx, dy = seg(v, s.a, s.b)
        t2 = seg(v, s.b, s.c)[0]
        an = np.arctan2(dy, dx)
        w = plis * (np.sin(t * 21 + 1.4 * np.sin(an + t * 3)) * np.exp(-((t - .85) / .30) ** 2) + np.sin(t2 * 25 + 1.5 * np.sin(an * 1.0 + 1)) * np.exp(-((t2 - .10) / .22) ** 2) + .6 * np.sin(t * 11 + 2.2 * np.sin(an)) * np.exp(-((t - .35) / .25) ** 2))
        s.membre(v.mesh((s.A - .35 - np.abs(w) * 1.1).astype(np.float32), M[bras], 5200))
        v = s.vj
        an = np.arctan2(v.Y + 2, v.X - s.g[0])
        w = plis * .8 * (np.sin(v.Z * .75 + 1.4 * np.sin(an)) * np.exp(-((v.Z - s.g[2] - 4) / 9) ** 2) + np.sin(v.Z * .55 + 1.6 * np.sin(an + 1)) * np.exp(-((v.Z - 82) / 9) ** 2))
        s.membre(v.mesh((s.L - np.abs(w)).astype(np.float32), M[jambes], 5200))


def B(v, a):
    return np.broadcast_to(a, v.n).astype(np.float32)


def plaque(v, C, lo, hi, R, mat, faces=4000, k=.45):
    return v.mesh(plate(C, lo, hi, B(v, R), k).astype(np.float32), M[mat], faces)


def filet(v, C, off, R, r=.45, mat="gold", faces=2200, ou=None):
    """Boudin sur la ligne R = 0 de la surface C = off ; ou : region a garder (< 0)."""
    D = bead(C - off, B(v, R), r)
    if ou is not None:
        D = smax(D, B(v, ou), .2)
    return v.mesh(D.astype(np.float32), M[mat], faces)


def volutes(v, C, L, off, mat="gold", r=.42):
    """Filigranes : courbes (x, z) plaquees sur le devant d'une surface, et leur reflet."""
    out = []
    for pts, w in L:
        q = spline([(x, 0, z) for x, z in pts], 7 * len(pts))
        for s in (1, -1):
            P = v.onto(C, q * (s, 1, 1), (0, -1, 0), off)
            t = np.linspace(0, 1, len(P))
            out.append(tube(P, r * w * np.interp(t, [0, .12, .7, 1], [.45, 1, .9, .3]), 6, M[mat]))
    return out


def spirale(cx, cz, r, a0, tours, fin=.22, n=9):
    a = math.radians(a0) + np.linspace(0, 1, n) * tours * 2 * PI
    q = r * np.linspace(1, fin, n)
    return [(cx + math.cos(A) * R, cz + math.sin(A) * R) for A, R in zip(a, q)]


def boucle(c, w, h, mat="gold", rz=0.0, rx=0.0, ep=.42):
    """Boucle de sangle : cadre et ardillon, tournee vers l'avant."""
    P = [(-w, 0, -h), (-w, 0, h), (w, 0, h), (w, 0, -h), (-w, 0, -h)]
    q = []
    for a, b in zip(P, P[1:]):
        q += [np.array(a) + (np.array(b) - a) * t for t in (.06, .5, .94)]
    o = join([tube(q + [q[0]], [ep] * (len(q) + 1), 7, M[mat]), tube([(-w, -.2, 0), (0, -.5, 0), (w * 1.05, -.2, 0)], [ep * .7] * 3, 6, M[mat])], "boucle")
    return place(o, tuple(c), (rx, 0, rz))


def bottes(k, mat, trim, haut=42, semelle="dleather", revers=None, sangles=(12, 20), talon=1.0, genou=None, plat=None):
    v, c, e = k.vj, k.p, k.e
    f = .86 if k.fem else 1.0
    w = v.new()
    w.D = k.L.copy()
    w.add(limb([(c[0], c[1] + 3.0, 4.4), (c[0] + .5, -5.5, 6.0 * f), (e[0] + .1, e[1] - .5, 4.2 * f), (e[0] + .3, -20.0 * (.5 + f * .5), 2.6)], [4.0 * f, 4.3 * f, 4.4 * f, 2.2 * f]), 1.5)
    w.add(limb([c + (0, 0, 8), c + (0, -.2, 0)], [4.9 * f, 4.7 * f]), 2.5)
    Z, X, Y = v.Z, v.X, v.Y
    an = np.arctan2(Y + 1, X - c[0])
    pli = .42 * np.abs(np.sin(Z * .95 + 1.5 * np.sin(an))) * np.exp(-((Z - 14) / 7) ** 2)
    F = (w.D - pli).astype(np.float32)
    zt = haut + 2.4 * np.clip(-(Y + 2) / 7, -1, 1)
    k.membre(plaque(v, F, -.7, .9, np.maximum(Z - zt, .2 - Z), mat, 6800, .4))
    k.membre(plaque(v, F, .3, 1.35, np.maximum(Z - 1.7, .02 - Z), semelle, 1700, .2))
    if talon:
        k.membre(v.mesh(smax(v.full(ell((c[0], c[1] + 3.4, 1.4), (3.2, 3.2, 3.4))), B(v, np.maximum(Z - 3.2, .02 - Z)), .3).astype(np.float32), M[semelle], 600))
    if revers:
        zb = zt - 8.5 + 1.6 * np.cos(an * 3)
        G = (F - np.clip((Z - zt + 9) * .13, 0, 1.4)).astype(np.float32)
        k.membre(plaque(v, G, .6, 1.7, np.maximum(Z - zt - .5, zb - Z), revers, 3000), "calf_l")
        k.membre(filet(v, G, 1.5, zb + .4 - Z, .45, trim, 1800), "calf_l")
        k.membre(filet(v, G, 1.5, zt + .2 - Z, .50, trim, 1600), "calf_l")
    else:
        k.membre(filet(v, F, .8, zt - .3 - Z, .55, trim, 1600), "calf_l")
    for z in sangles:
        q = Z - z - .16 * (Y + 2) + .05 * (X - c[0])
        k.membre(plaque(v, F, .6, 1.5, np.abs(q) - 1.05, semelle, 1300, .3), "calf_l" if z > 9 else "auto")
        P = v.onto(F, [(k.g[0] * .3 + c[0] * .7 + 1.0, 0, z - .9)], (0, -1, 0), 1.5)[0]
        k.membre(boucle(P + (0, -.2, 0), 1.25, 1.25, trim), "calf_l")
    if plat:                                                # plaque de tibia
        sh = np.abs(X - k.g[0] - .4 - (k.g[2] - Z) * .03) - np.interp(Z, [15, 24, haut - 6, haut + 4], [.9, 2.9, 4.4, 3.4])
        R = np.maximum(np.maximum(sh, np.maximum(15 - Z, Z - haut - 3)), np.where(Y < c[1] + 1, -9, 9))
        k.membre(plaque(v, F, 1.0, 2.3, R, plat, 2600), "calf_l")
        k.membre(filet(v, F, 2.2, R + .2, .42, trim, 1800), "calf_l")
    if genou:
        b = k.g
        w = v.full(ell(tuple(b + (.2, -1.8, .4)), (6.2 * f + .6, 6.0 * f + .6, 7.0)))
        R = np.maximum(Y - b[1] - .2, np.abs(Z - b[2] - .4 + .4 * np.abs(X - b[0])) - 5.6)
        k.membre(plaque(v, w, -.6, .8, R, genou, 1800), "calf_l")
        k.membre(filet(v, w, .7, R + .15, .42, trim, 1500), "calf_l")
        k.membre(filet(v, w, .7, np.abs(X - b[0] - .2) * 1.0, .42, trim, 700, R + .5), "calf_l")


def brassard(k, mat, trim, lame=None, t0=.12, t1=.93, sangles=(.35, .70), cotes="lr", evase=.8):
    v = k.vb
    t, r, dx, dy = seg(v, k.b, k.c)
    an = np.arctan2(dy, dx)
    F = (k.A - evase * sstep(.40, .08, t)).astype(np.float32)
    lo, hi = t0 + .035 * np.cos(an * 2), t1
    R = np.maximum(lo - t, t - hi) * 28
    n = "lowerarm_l"
    k.membre(plaque(v, F, .1, 1.3, R, mat, 3600), n, cotes)
    k.membre(filet(v, F, 1.2, (t - lo) * 28 - .3, .55, trim, 1500), n, cotes)
    k.membre(filet(v, F, 1.2, (t - hi) * 28 + .3, .50, trim, 1200), n, cotes)
    d = (dx * .60 + dy * .72 + 0) / (r + .1)
    if lame:                                                # attelle de metal sur l'exterieur
        R2 = np.maximum(np.maximum((.62 - d) * 6 * (1 + 1.2 * np.abs(t - .45)), (t0 + .05 - t) * 28), (t - t1 + .06) * 28)
        k.membre(plaque(v, F, 1.1, 2.2, R2, lame, 1900), n, cotes)
        k.membre(filet(v, F, 2.1, R2 + .2, .40, trim, 1500), n, cotes)
    for q in sangles:
        k.membre(plaque(v, F, 1.0, 1.9, np.abs(t - q) * 28 - .95, "dleather", 1100, .3), n, cotes)


def epauliere(k, lames, trim="gold", cotes="lr", d=(1.5, 0, 1.4), dents=4, feston=.9, double=True):
    """Lames superposees : (descente, rayons, haut, bas, matiere)."""
    S = k.a + d
    v = Vol((3, -19, 112), (47, 23, 170), .42)
    X, Y, Z = v.X - S[0], v.Y - S[1], v.Z - S[2]
    u = np.array([.60, -.02, -.80])
    t = X * u[0] + Y * u[1] + Z * u[2]
    xin = (-7.2 + Z * .10) - X
    for i, (q, r, t0, t1, mat) in enumerate(lames):
        P = v.full(ell(tuple(S + u * q), r))
        lo = t1 + feston * np.cos(np.arctan2(Y, Z * .6 + X * .8) * dents)
        R = np.maximum(np.maximum(t - lo, t0 - t), xin)
        k.membre(plaque(v, P, -.4, .9, R, mat, 3600), "pad_l", cotes)
        k.membre(filet(v, P, .8, R + .25, .52, trim, 2600), "pad_l", cotes)
        if double:
            k.membre(filet(v, P, .9, R + 2.4, .36, trim, 1800), "pad_l", cotes)
    return v, S


def mains(o, mat, e=.86, nue=None, gauche="poing", droite="poing", lames=None):
    """Mains : serrees sur la prise, ou gauche souple. nue = couleur de peau."""
    v = Vol((-13, -11, -9), (15, 11, 10), .24)
    for s, pose in ((-1, droite), (1, gauche)):
        G, L = v.new(), v.new()
        G.add(limb([(13, 3.2, 0), (6.5, 3.2, 0)], [3.3, 3.7]))
        G.add(ell((3.6, 2.7, -.3), (4.9, 2.6, 4.9)), 1.5)
        for i, (z, q) in enumerate(((3.3, 1.0), (.95, 1.06), (-1.5, 1.0), (-3.8, .86))):
            f = ((-.2, 3.9, 0), (-5.0, 2.8, 0), (-5.0, -2.1, 0), (-1.2, -3.7, 0)) if pose == "poing" else ((-.2, 3.9, 0), (-5.2, 4.4 - i * .3, 0), (-8.6 + i * .4, 2.0 - i * .5, 0), (-9.8 + i * .9, -1.2 - i * .5, 0))
            N = [np.array(p) * (q, q, 1) + (0, 0, z * (1 if pose == "poing" else 1.12)) for p in f]
            for a, b, r0, r1 in zip(N, N[1:], (1.38, 1.26, 1.12), (1.26, 1.12, .86)):
                G.add(limb([a, b], [r0 * q, r1 * q], 2), .22)
            if lames:
                L.add(ell(tuple((N[0] + N[1]) / 2 + (-.2, .8, 0)), (2.1 * q, .95, 1.15), rot(0, 0, 14)), .1)
                L.add(ell(tuple(N[0] + (.1, .9, 0)), (1.3, .95, 1.15)), .15)
        if pose == "poing":
            G.add(limb([(7.2, 1.6, 2.8), (4.4, -1.6, 4.8), (.6, -4.0, 4.4), (-2.4, -4.3, 3.2)], [1.8, 1.5, 1.25, .95]), .5)
        else:
            G.add(limb([(7.2, 1.6, 2.8), (4.0, -.6, 5.6), (.6, -2.0, 7.4), (-2.2, -2.8, 8.0)], [1.8, 1.5, 1.2, .9]), .5)
        P = [G.mesh(G.D, M["peau" if nue is not None else mat], 4600)]
        if lames:
            P.append(L.mesh(L.D, M[lames], 2600))
        for q in P:
            setV(q, getV(q) * (e if s < 0 else -e))
            if s > 0:
                q.data.flip_normals()
            if nue is not None:
                C = np.tile((*nue, 1), (len(q.data.vertices), 1)).astype(np.float32)
                set_col(q, "peint", C)
            o.append(to_hand(q, s))
    log("mains")


def capuchon(o, mat, trim, doublure, pointe=1.0, ouv=(8.0, 9.6, 12.6), z=167.0, ep=0.0, mante=1.0):
    """Capuche de tissu lourd : fond tombant, plis au cou, mante sur les epaules."""
    v = Vol((-27, -22, 132), (27, 34, 190), .48)
    X, Y, Z = v.X, v.Y, v.Z
    F = v.new()
    F.add(ell((0, .6, 172.5), (11.0 + ep, 12.6 + ep, 13.2)))
    F.add(limb([(0, 5, 180), (0, 13 + 3 * pointe, 179 - pointe), (0, 18 + 5 * pointe, 172 - 4 * pointe)], [7.5, 4.6, 1.0]), 6)
    F.add(limb([(0, 3.0, 163), (0, 2.6, 153)], [10.6 + ep, 12.6]), 4)
    F.add(ell((0, 1.8, 146), (21.5 * mante, 14.0, 8.5)), 5)
    th = np.arctan2(X, -(Y - 2))
    pl = 1.25 * (1 - 2 * np.abs(np.sin(th * 4.5 + Z * .08 + .4 * np.sin(th * 3)))) * np.exp(-((Z - 151) / 9) ** 2) + .30 * np.sin(th * 9 + Z * .16 + .8 * np.sin(th * 3)) * np.exp(-((Z - 152) / 8) ** 2) + .45 * np.sin(Z * .55 + 2.4 * np.cos(th) + 1.0) * sstep(.4, 2.2, np.abs(th)) * sstep(155, 162, Z) + .45 * np.sin(th * 13 + 1) * sstep(150, 142, Z)
    pl = pl + 1.0 * (.6 - 1.6 * np.abs(np.sin((Y * .8 + Z * .55) * .24 + .9 * np.sin(np.abs(X) * .26)))) * sstep(-6, 4, Y) * sstep(158, 166, Z) + 1.1 * np.abs(np.sin(th * 4.5 + Z * .10)) ** 3 * sstep(146, 152, Z) * sstep(164, 154, Z)
    pl = pl + .9 * np.exp(-(X / .55) ** 2) * sstep(-8, -4, Y) * sstep(160, 168, Z)          # couture du milieu
    D = (F.D - pl).astype(np.float32)
    O = v.full(ell((0, -13.6, z), ouv))
    bas = 141.0 + 1.6 * np.cos(th * 5) + 2.0 * np.cos(th * 2)
    R = smax(-O, B(v, bas - Z), .8)
    o.append(tag(plaque(v, D, -.55, .55, R, mat, 12000, .4), "head"))
    o[-1] = tag_mante(o[-1])
    q = filet(v, D, 0, R + .25, .95, mat, 3400, bas + 1 - Z)            # ourlet epais autour du visage
    o.append(tag_mante(q))
    o.append(tag_mante(filet(v, D, .62, R + 2.1, .42, trim, 3000, bas + 2 - Z)))
    o.append(tag_mante(filet(v, D, .5, bas + .5 - Z, .55, trim, 3000, R - .4)))
    o.append(tag_mante(plaque(v, D, -1.15, -.5, R + .6, doublure, 5000, .3)))
    return v, D


def tag_mante(o):
    """Le haut suit la tete, le bas suit le buste : les cheveux ont deja ce melange."""
    return tag(o, "hair")


def ceinture(k, z, h, mat, trim, off=.9, pente=0.0, boucle_=None, cote=0.0, ep=1.0, t="pelvis"):
    v = k.vt
    q = v.Z - z - pente * v.X + .10 * v.Y
    k.tronc(plaque(v, k.T, off - .7, off + ep, np.abs(q) - h, mat, 2600, .35), t)
    if trim:
        for s in (1, -1):
            k.tronc(filet(v, k.T, off + ep - .1, q - s * (h - .5), .36, trim, 1500), t)
    if boucle_:
        P = v.onto(k.T, [(cote, 0, z + pente * cote - 1.0)], (0, -1, 0), off + ep + .3)[0]
        k.tronc(boucle(P, boucle_, boucle_ * .9, "gold" if trim is None else trim), t)


def sangle(k, n, d, w, mat, off=1.3, ep=.8, t="auto", trim=None, ou=None, faces=2600):
    """Baudrier : tranche du buste par un plan (n . p = d)."""
    v = k.vt
    n = np.asarray(n, float) / np.linalg.norm(n)
    q = v.X * n[0] + v.Y * n[1] + v.Z * n[2] - d
    R = np.abs(q) - w
    if ou is not None:
        R = np.maximum(R, ou)
    k.tronc(plaque(v, k.T, off, off + ep, R, mat, faces, .3), t)
    if trim:
        k.tronc(filet(v, k.T, off + ep, np.abs(q) - w + .35, .34, trim, 2400, ou), t)


def sacoche(c, r, mat, trim, seed=0, t="pelvis"):
    """Petite poche a rabat et bouton."""
    v = Vol((-6, -4.5, -6.5), (6, 4.5, 6), .3)
    w = v.new()
    w.add(box((0, 0, -.6), (3.9, 2.3, 4.0), 1.2))
    a = v.mesh((w.D - .25 * np.abs(np.sin(v.X * 1.3 + v.Z * .4))).astype(np.float32), M[mat], 900)
    f = v.mesh(plate(w.D, .1, .9, B(v, np.maximum(-1.2 + .10 * v.X ** 2 - v.Z, v.Y - 1.6)), .3).astype(np.float32), M["dleather"], 900)
    b = H.blob((0, -3.4, -.6), (.75, .5, .75), trim, sub=2)
    return tag(place(join([a, f, b], "sacoche"), c, r, (.72, .72, .72)), t)


def lacet(k, x, zs, mat="cream", off=1.5, r=.36):
    v = k.vt
    for a, b in zip(zs, zs[1:]):
        for s in (1, -1):
            P = v.onto(k.T, [(-s * x, 0, a), (0, 0, (a + b) / 2), (s * x, 0, b)], (0, -1, 0), off)
            P[1] += (0, -.35 * (s > 0), 0)
            k.tronc(tube(P, [r] * 3, 6, M[mat]))
    for z in zs:
        for s in (1, -1):
            P = v.onto(k.T, [(s * x, 0, z)], (0, -1, 0), off - .1)[0]
            k.tronc(H.blob(tuple(P), (.62, .36, .62), "gold", sub=2))


def lisse_cape(*a, **kw):
    return cape(*a, n=44, m=73, **kw)


# ------------------------------------------------------------------ 1 : Sylve, arbaletriere
def champion1():
    reset()
    rig("Quinn")
    mats(green=((.026, .078, .040), dict(cloth=1, lo=.32, hi=1.9, scale=.09)), dgreen=((.016, .036, .026), dict(cloth=1, hi=2.0)), cream=((.270, .215, .145), dict(cloth=1, lo=.36, hi=1.6)), leaf=((.300, .950, .220), dict(glow=1)))
    mk("leather", (.112, .054, .028), .62, lo=.34, hi=2.1, edge=1.6, scale=.07, ao=10, bump=.3, cavity=.9)
    mk("dleather", (.040, .026, .022), .60, lo=.36, hi=2.3, edge=1.5, scale=.07, ao=10, cavity=.9)
    M["crin"] = crin()
    v, T = tete_femme(iris=(.13, .34, .08), sourcil=(.13, .040, .014))
    roux, clair = np.array((.300, .070, .018)), (.52, .17, .05)
    o = []
    k = Corps(o)
    k.base("dgreen", "dleather", "cream", .75)
    tv, C = k.vt, k.T
    X, Y, Z = tv.X, tv.Y, tv.Z
    # Corset d'arme : cuir en panneaux, piques, lace devant
    em = -tv.full(mir(ell((20.5, 2.2, 141), (7.6, 11, 12.5))))
    haut = 138.0 - 5.5 * np.exp(-(X / 6.0) ** 2) * (Y < 0) + 1.5 * (Y > 0)
    bas = 100.5 + .045 * X ** 2 * (Y < 0) - 3.5 * np.exp(-(X / 5) ** 2) * (Y < 0)
    R = smax(em, B(tv, np.maximum(Z - haut, bas - Z)), 1.0)
    k.tronc(plaque(tv, C, -.4, 1.1, R, "leather", 9500))
    k.tronc(filet(tv, C, 1.0, R + .25, .60, "dleather", 4200))
    k.tronc(filet(tv, C, 1.15, R + 2.0, .36, "gold", 3600))
    for x0, inc in ((5.0, .075), (10.2, .05)):
        k.tronc(filet(tv, C, 1.1, np.abs(X) - x0 - (Z - 112) * inc, .42, "dleather", 1800, np.maximum(R + 2.4, Y)))
    # Seconde epaisseur : plaques de cuir sombre sous la poitrine
    f2 = np.maximum(np.abs(Z - 113 + .35 * np.abs(X)) - 6.5, np.abs(np.abs(X) - 7.0) - 3.2)
    k.tronc(plaque(tv, C, 1.0, 1.9, np.maximum(f2, Y), "dleather", 2600))
    k.tronc(filet(tv, C, 1.85, f2 + .2, .36, "gold", 1800, Y))
    lacet(k, 2.1, (103.5, 107.5, 111.5, 115.5, 119.5, 123.5, 127.5))
    sangle(k, (.70, 0, .72), 88.0, 1.55, "dleather", 1.6, .9, trim="gold")
    P = tv.onto(C, [(1.5, 0, 120.5)], (0, -1, 0), 3.0)[0]
    k.tronc(boucle(P, 1.9, 1.7, "gold"))
    # Tunique, ceintures, sacoches
    o.append(skirt([(12.9, 101), (14.2, 98.5), (15.8, 95), (18.0, 88), (21.0, 77), (24.6, 62)], 9, .105, "green", "gold", .80, seed=1, tear=9, rows=1, gap=1.0, m=108, n=30))
    o.append(skirt([(12.4, 101), (13.7, 98.5), (15.2, 95), (17.2, 88), (19.4, 78), (21.6, 68)], 8, .08, "dgreen", None, .80, seed=4, tear=6, gap=.35, m=96, n=26))
    ceinture(k, 99.0, 2.3, "leather", "gold", 1.5, .0, 2.5)
    ceinture(k, 95.0, 1.4, "dleather", None, 3.0, .16, 1.7, 5.0)
    o += [sacoche((-15.5, -6.5, 92), (0, 0, -52), "leather", "gold"), sacoche((13.0, -9.5, 90), (0, 0, 44), "leather", "gold"), sacoche((17.5, 1.5, 92), (0, 0, 88), "leather", "gold")]
    bottes(k, "leather", "gold", 43, revers="dleather", sangles=(11, 25), genou="dleather")
    brassard(k, "leather", "gold", "dsteel")
    mains(o, "dleather", .84)
    # Lames de cuir en feuilles : lourdes a gauche, legeres a droite
    epauliere(k, ((7.5, (8.0, 8.8, 8.4), 6.5, 13.5, "leather"), (3.4, (9.0, 9.8, 9.2), 1.5, 9.2, "dleather"), (-.4, (10.0, 10.8, 9.9), -40, 4.6, "leather")), cotes="l", dents=3, feston=1.6)
    epauliere(k, ((3.4, (8.2, 8.8, 8.4), 1.5, 8.4, "dleather"), (-.4, (9.0, 9.6, 8.9), -40, 4.0, "leather")), cotes="r", dents=3, feston=1.4)
    # Capuche, cape, broche
    capuchon(o, "green", "gold", "dgreen", 1.0)
    o.append(lisse_cape("green", "gold", 148, 42, 18, 34, 12.5, 40, 13, 3.4, 11, 3, (1, 1, 0)))
    o += [tag(H.blob((0, -13.4, 148.5), (2.5, 1.2, 2.5), "gold", sub=3), "chest"), tag(tdm((0, -14.8, 148.5), 1.5, 1.8, "leaf", 1.2), "chest")]
    for s in (1, -1):                                       # feuilles d'or de la broche
        o.append(tag(horn([(s * 1.5, -13.6, 148.5), (s * 4.6, -13.2, 149.6), (s * 7.6, -11.6, 148.2)], 1.3, .15, "gold", 12, 8), "chest"))
    # Cheveux : raie sur le cote, longues meches hors de la capuche, tresse a gauche
    r = np.random.default_rng(4)
    T.append(tag(calotte(v, roux, .9), "head"))
    for s, N in ((1, 8), (-1, 7)):
        for i in range(N):
            f = i / (N - 1)
            x0 = 1.6 if s > 0 else .6
            L = r.uniform(136, 150) if s < 0 else r.uniform(143, 154)
            q = [(x0 + s * f * 1.6, -11.8 + f * 2.2, 178.4 + f * 1.2), (s * (4.2 + f * 1.8), -11.6 + f * 2.6, 176.8 + f), (s * (6.9 + f * 1.3), -9.0 + f * 3.2, 170.5), (s * (7.3 + f * 1.6 + r.normal() * .3), -9.0 + f * 3.0, 162), (s * (6.6 + f * 2.4 + r.normal() * .6), -12.6 + f * 2.6, 153), (s * (5.8 + f * 3.4 + r.normal() * .9), -14.6 + f * 1.8, L)]
            T.append(tag(meche(q, r.uniform(1.0, 1.7), roux * r.uniform(.8, 1.25), bout=clair, n=24), "hair"))
    q = np.linspace(0, 1, 30)                               # tresse
    A = spline([(8.4, -7.5, 160), (9.6, -11.5, 152), (9.8, -15.6, 142), (9.2, -17.0, 128)], 30)
    for d in range(3):
        a = q * 5.2 * 2 * PI + d * 2 * PI / 3
        T.append(tag(meche(A + np.stack([np.cos(a) * 1.15, np.sin(a) * .7, 0 * a], 1), 1.45, roux * (.85 + .2 * d), n=52, larg=(.8, 1, 1, 1, .95, .85, .7), axe=(9.6, -9, 999)), "chest"))
    T.append(tag(tube([A[-1] + (0, 0, 1.4), A[-1], A[-1] - (0, 0, 1.6)], [1.5, 1.75, 1.5], 12, M["gold"]), "chest"))
    T.append(tag(meche([A[-1], A[-1] - (0, .2, 3), A[-1] - (.4, -.3, 7)], 1.7, roux, bout=clair, n=10, axe=(9.6, -9, 999)), "chest"))
    log("cheveux")
    # Carquois
    qv = [H.limb([(9, 17, 104), (3, 18.5, 126), (-4, 20, 150)], [4.9, 5.3, 5.8], "leather", 20, 22)]
    for t_, rr in ((.04, 5.5), (.42, 5.9), (.95, 6.5)):
        c = np.array((9, 17, 104)) * (1 - t_) + np.array((-4, 20, 150)) * t_
        qv.append(place(H.band(rr, -1.5, 3.4, .9, "gold" if t_ != .42 else "dleather", seg=26), tuple(c), (-4, -16, 0)))
    for q in range(8):
        a = q * .82
        x, y, z = -5 + math.cos(a) * 3.2, 20 + math.sin(a) * 3.2, q % 3 * 2.2
        qv.append(tube([(x + 2, y - .5, 146), (x - 2.4, y + .5, 164 + z)], [.42, .42], 6, M["wood"]))
        for b in range(3):
            c, d = math.cos(b * 2.1), math.sin(b * 2.1)
            qv.append(mesh("plume", [(x - .6, y, 156 + z), (x - 2.4, y + .5, 165 + z), (x - 2.6 + c * 2.2, y + d * 2.2, 167 + z), (x - .8 + c * 2.0, y + d * 2.0, 158.5 + z)], [(0, 1, 2, 3), (3, 2, 1, 0)], M["cream" if q % 3 else "green"], False))
    o += [tag(q, "chest") for q in qv]
    o += [to_hand(q, -1) for q in arbalete()]
    return o, T


def arbalete():
    v = Vol((-7, -42, -14), (7, 32, 12), .36)
    f = v.new()
    f.add(limb([(0, -40, 1.0), (0, -20, 1.2), (0, 6, .6)], [2.5, 2.9, 3.1], None, ((1, 0, 0), .85)))
    f.add(limb([(0, 4, .2), (0, 14, -3.2), (0, 25, -5.2)], [2.9, 2.4, 3.3], None, ((1, 0, 0), .62)), 1.5)
    f.add(limb([(0, 25, -9.0), (0, 27.5, -4), (0, 26, .4)], [2.0, 1.7, 1.7], None, ((1, 0, 0), .7)), 1.2)
    f.sub(limb([(0, -42, 4.4), (0, 2, 4.4)], [1.0, 1.0]), .3)
    f.sub(limb([(-9, 14, -9), (9, 14, -9)], [3.2, 3.2]), .8)
    A = [v.mesh((f.D - .14 * np.sin(v.Z * 3 + np.sin(v.Y * .22) * 2.2)).astype(np.float32), M["wood"], 5200)]
    for y0, y1, w in ((-40.5, -34, .9), (-15, -11.5, .7), (1, 6, .8)):       # ferrures
        A.append(v.mesh(plate(f.D, -.2, w, B(v, np.maximum(y0 - v.Y, v.Y - y1)), .3).astype(np.float32), M["dsteel"], 1500))
        for y in (y0, y1):
            A.append(filet(v, f.D, w, v.Y - y, .38, "gold", 700))
    A += [H.limb([(0, 0, -12), (0, 1.0, 0)], [2.0, 2.3], "leather", 14, 14), H.blob((0, -.2, -12.6), (2.4, 2.4, 1.6), "gold", sub=3)]
    A.append(tube([(0, -5.5, -2), (0, -7.5, -6), (0, -4, -8.2), (0, -1.5, -7)], [.5, .55, .5, .35], 8, M["gold"]))     # pontet
    for s in (-1, 1):
        A += [H.limb([(0, -37.5, 1.5), (s * 9, -39.5, 2.2), (s * 21, -35, 2.8), (s * 31, -25, 3), (s * 34, -18, 3.2)], [2.5, 2.4, 2.0, 1.3, .5], "steel", 12, 34),
              H.limb([(s * 3, -35.4, 1.5), (s * 11, -36.4, 2.2), (s * 21, -32.4, 2.8), (s * 28, -25.5, 3)], [1.5, 1.6, 1.3, .5], "wood", 10, 22),
              horn([(s * 13, -39.6, 2.4), (s * 17, -43.5, 2.8), (s * 24, -44.5, 3)], 1.6, .2, "gold", 12, 8),
              tube([(s * 33.4, -18.6, 3.2), (0, -4.6, 4.6)], [.30, .30], 6, M["cream"]), H.blob((s * 33.6, -18.6, 3.2), 1.2, "gold", sub=2)]
        for q in (.22, .52, .80):
            c = np.array((s * 34 * q, -39.5 + 16 * q ** 2.6, 2 + q))
            A.append(place(H.band(1.9 - q * .8, -.9, 1.8, .5, "gold", seg=14), tuple(c), (0, 90, s * (-12 + 50 * q))))
        A.append(place(lathe([(.01, 0), (2.4, 0), (2.4, .7), (1.2, 1.1), (.01, 1.1)], 16, M["gold"]), (s * 2.4, 3, 1), (0, 90 * s, 0)))
    A += [tube([(0, -3, 4.6), (0, -44, 4.6)], [.62, .62], 8, M["wood"]), tube([(0, -43, 4.6), (0, -45, 4.6), (0, -52, 4.6)], [.7, 1.9, .1], 4, M["leaf"]), tube([(0, -1, 4), (0, -.4, 7.2)], [.5, .35], 6, M["steel"])]
    log("arbalete")
    return A


# ------------------------------------------------------------------ 2 : Ignara, mage de feu
def champion2():
    reset()
    rig("Quinn")
    mats(red=((.200, .016, .012), dict(cloth=1, lo=.28, hi=2.0, scale=.09)), plum=((.044, .013, .024), dict(cloth=1, lo=.35, hi=2.1)), glow=((1.0, .34, .035), dict(glow=1)), fire=((1.0, .24, .015), dict(glow=1, hi=2.8, lo=.5, scale=.10, streak=(1, 1, .3), cavity=.5, ao=7, cav_col=(.45, .02, 0))))
    M["crin"] = crin("crin", True)
    peauc = (.470, .245, .155)
    v, T = tete_femme(peauc, (.80, .30, .04), (.30, .035, .030), (.20, .035, .015), (.10, .016, .008), encre=(.72, .20, .03))
    o = []
    k = Corps(o)
    k.base("plum", "plum", "plum")
    tv, C = k.vt, k.T
    X, Y, Z = tv.X, tv.Y, tv.Z
    em = -tv.full(mir(ell((20.0, 2.2, 142), (7.2, 11, 11.5))))
    # Corsage rouge brode d'or, plastron de laiton en flammes
    haut = 141.5 - 7.0 * np.exp(-(X / 5.0) ** 2) * (Y < 0)
    bas = 99.0 - 5.0 * np.exp(-(X / 5) ** 2) * (Y < 0)
    R = smax(em, B(tv, np.maximum(Z - haut, bas - Z)), 1.0)
    k.tronc(plaque(tv, C, -.4, 1.0, R, "red", 9500))
    k.tronc(filet(tv, C, 1.0, R + .25, .58, "gold", 4200))
    fl = 118.0 + 2.6 * np.abs(((X / 5.2 + .5) % 1) - .5) * 4 - .045 * X ** 2        # bord bas en pointes
    R2 = np.maximum(np.maximum(R + 1.8, fl - Z), Z - haut + 1.6)
    k.tronc(plaque(tv, C, .9, 2.0, np.maximum(R2, Y - 2), "gold", 6500))
    k.tronc(filet(tv, C, 1.9, R2 + .25, .42, "dleather", 3000, Y - 2))
    for q in volutes(tv, C, [(spirale(5.6, 130.5, 3.4, 200, -1.35), 1.2), ([(1.0, 121), (3.4, 123.5), (3.0, 128), (6.0, 134.6), (9.6, 135)], 1.1), ([(5.5, 122.6), (8.2, 124), (10.6, 128)], .9)], 2.1, "red", .46):
        k.tronc(q, "chest")
    for i in range(4):                                      # baleines et agrafes
        k.tronc(filet(tv, C, 1.0, np.abs(X) - 2.4 - i * 2.7 - (Z - 100) * .04 * i, .36, "gold", 1000, np.maximum(np.maximum(Z - fl + 1, bas + 1.5 - Z), Y)))
    o.append(tag(tdm(tuple(tv.onto(C, [(0, 0, 128)], (0, -1, 0), 1.8)[0]), 2.4, 3.8, "glow", 1.8), "chest"))
    # Grand col dresse, borde de pointes
    n, m = 12, 61
    G = np.zeros((n, m, 3))
    for i in range(n):
        for q in range(m):
            a, t = math.radians(-128 + 256 * q / (m - 1)), i / (n - 1)
            r_ = 9.2 + t ** 1.3 * 7.5 + .7 * t * math.cos(a * 9)
            G[n - 1 - i, q] = (math.sin(a) * r_, 1.2 + math.cos(a) * r_ * .92 + t * 2.4, 147 + t * (15.5 - 9.5 * (abs(a) / 2.23) ** 2.4 + 1.6 * abs(math.cos(a * 4.5))))
    o.append(tag(cloth(G, "red", "gold", (0, 1, 2), thick=1.0), "chest"))
    # Robe fendue a trois etages
    o.append(skirt([(12.8, 101), (14.1, 98.5), (15.7, 95), (18.0, 86), (22.0, 66), (26.5, 38), (31, 11)], 12, .115, "red", "gold", .86, seed=2, tear=5, rows=1, gap=1.35, m=132, n=40))
    o.append(skirt([(13.4, 101), (14.8, 98.5), (16.5, 95), (19.4, 87), (23.0, 75), (26.0, 62)], 10, .10, "red", "gold", .84, seed=8, tear=9, rows=1, gap=2.2, m=110, n=28))
    o.append(skirt([(12.3, 101), (13.6, 98.5), (15.1, 95), (16.8, 84), (19.0, 62), (21.5, 38), (24.5, 8)], 11, .09, "plum", None, .84, seed=6, gap=.3, m=120, n=36))
    o.append(panel("plum", "gold", -13.2, 100, 28, 5.0, 8.0, 6.5, 4, 5))
    for i, z in enumerate((84, 68, 53, 40)):                # braises brodees sur le pan
        o.append(tag(tdm((0, -14.9 - 6.5 * ((100 - z) / 72) ** 1.1, z), 1.5, 2.5 - i * .2, "glow" if i % 2 == 0 else "gold", 1.0), "skirt", .1 * i))
    ceinture(k, 99.5, 3.0, "leather", "gold", 1.4)
    o += [tag(H.blob((0, -13.0, 98.8), (4.4, 1.6, 4.2), "gold", sub=4), "pelvis"), tag(tdm((0, -14.6, 98.8), 2.5, 3.0, "glow", 1.8), "pelvis")]
    for s in (1, -1):                                       # ailes de flamme de la ceinture
        for i in range(3):
            o.append(tag(horn([(s * 3.4, -12.6, 98.8), (s * (7.4 + i), -11.0, 100.8 - i * 2.8), (s * (11.2 + i * .6), -7.6, 103.6 - i * 4.6)], 1.5, .15, "gold", 14, 8), "pelvis"))
    bottes(k, "dleather", "gold", 41, sangles=(12,), plat="gold")
    # Manches evasees, doublees, sous un canon de laiton
    bv = k.vb
    t, r, dx, dy = seg(bv, k.b, k.c)
    an = np.arctan2(dy, dx)
    F = B(bv, r - np.interp(t, [-.55, -.1, .35, .75, 1.10], [5.4, 5.6, 6.4, 8.6, 11.6]) * (1 + .055 * np.sin(an * 7 + t * 3) * sstep(.2, 1.0, t)))
    R = np.maximum(-.55 - t, t - 1.05 - .05 * np.cos(an * 3)) * 28
    k.membre(plaque(bv, F, -.5, .45, R, "red", 6500), "lowerarm_l")
    k.membre(filet(bv, F, 0, R + .3, .75, "gold", 3000, .5 - t), "lowerarm_l")
    k.membre(filet(bv, F, .5, R + 2.6, .38, "gold", 2600, .5 - t), "lowerarm_l")
    F2 = B(bv, r - np.interp(t, [0, .5, 1.0], [6.4, 7.3, 9.6]))
    R2 = np.maximum(np.maximum((.03 - t) * 28, (t - .62 + .16 * np.abs(an * 1.0) / 1.6) * 28), (.18 - (dx * .60 + dy * .72) / (r + .1)) * 7)
    k.membre(plaque(bv, F2, .2, 1.3, R2, "gold", 2800), "lowerarm_l")
    k.membre(filet(bv, F2, 1.2, R2 + .3, .42, "dleather", 1800), "lowerarm_l")
    mains(o, None, .82, peauc, gauche="souple")
    # Epaulieres : trois langues de feu
    pv, S = epauliere(k, ((6.6, (7.6, 8.4, 8.0), 5.0, 12.2, "red"), (2.6, (8.8, 9.6, 9.0), .5, 8.0, "gold"), (-1.0, (9.6, 10.6, 9.6), -40, 3.6, "red")), dents=5, feston=1.7)
    for i, (y, l) in enumerate(((-4.5, 10), (0, 15), (5, 11))):
        k.membre(horn([S + (1 + i * .4, y, 7.6), S + (7, y * 1.2, 12 + l * .25), S + (12, y * 1.3 + 1.5, 13 + l * .6), S + (11.5, y * 1.2 + 3.5, 15 + l)], 2.3 - abs(y) * .1, .15, "gold", 20, 9), "pad_l")
    o.append(lisse_cape("red", "gold", 147, 14, 15, 36, 11, 50, 9, 3.6, 10, 5, (2, 1, 0)))
    # Chevelure de braise : masse rejetee en arriere, pointes en feu
    r = np.random.default_rng(5)
    brun, feu = np.array((.150, .020, .010)), (1.0, .36, .05)
    T.append(tag(calotte(v, brun, .9, 6.8, 1.4), "head"))
    for lay, N in ((0, 24), (1, 22), (2, 16)):
        for i in range(N):
            u = (i + .5) / N * 2 - 1
            a = u * math.radians(148 - lay * 22)                      # 0 = sommet arriere, extremites = tempes
            s_, c_ = math.sin(a), math.cos(a)
            f = abs(u)
            z0 = 178.6 - 7.5 * f ** 2 + lay * .5
            L = r.uniform(30, 44) * (1 - .22 * f) * (1 - lay * .16)
            vx = r.normal() * 2.2
            q = [(s_ * 5.4, -10.0 + 1.6 * f + lay * .8, z0 - 2.2 * f), (s_ * 7.6, -4.0 + lay, 180.6 - 8.5 * f ** 2 + lay * 1.2), (s_ * (9.4 + lay), 4.5, 179 - 11 * f ** 2 + lay * 1.8), (s_ * 11.5 + vx, 13, 172 - 9 * f + 3 * lay), (s_ * 13 + vx * 1.6, 13 + L * .28, 164 - L * .30 * (1 + f * .5) + 4 * lay), (s_ * 12.5 + vx * 2.6, 14 + L * .52, 160 - L * (.42 + .35 * f) + 9 * lay + r.normal() * 2)]
            T.append(tag(meche(q, r.uniform(1.4, 2.4), brun * r.uniform(.8, 1.5), bout=feu, lueur=.85, n=26), "hair"))
    for s in (1, -1):                                       # meches qui encadrent le visage
        for i in range(4):
            q = [(s * (1.6 + i), -11.2 + i * .9, 177.8), (s * (5.8 + i * .5), -10.4 + i * 1.2, 175.6), (s * (7.4 + i * .4), -7.8 + i * 1.5, 167), (s * (7.2 + i * .8), -8.6 + i * 1.6, 156), (s * (8.8 + i * 1.2), -11.6 + i * 1.6, 146 - i * 3)]
            T.append(tag(meche(q, 1.25, brun * (1.1 + .15 * i), bout=feu, lueur=.8, n=22), "hair"))
    # Couronne de flammes
    D = v.new().D
    for i in range(7):
        u = (i - 3) / 3
        x, l = u * 6.8, 7.5 - 4.2 * abs(u)
        P = np.array((EYE[0] + x, EYE[1] - 8.6 + 4.9 * u * u, EYE[2] + 6.4 + .3 * abs(u)))
        T.append(tag(horn([P, P + (u * .8, -1.2, l * .45), P + (u * 1.8 + .4, .2, l)], 1.05 - .3 * abs(u), .08, "gold", 14, 8), "head"))
    T.append(tag(H.limb([(-7.6, -3.6, 174.8), (-5.6, -9.2, 175.6), (0, -12.2, 175.6), (5.6, -9.2, 175.6), (7.6, -3.6, 174.8)], [.45, .62, .75, .62, .45], "gold", 9, 34), "head"))
    T.append(tag(tdm((0, -12.7, 176.4), 1.2, 1.9, "glow", 1.0), "head"))
    log("cheveux")
    o += [to_hand(q, -1) for q in baton_feu()]
    return o, T


def baton_feu():
    r = np.random.default_rng(2)
    S = [H.limb([(0, 0, -80), (.8, 0, -30), (-.6, 0, 10), (.5, 0, 58)], [1.4, 1.6, 1.7, 2.3], "wood", 14, 60, .6), tube([(0, 0, -90), (0, 0, -82), (0, 0, -74)], [.1, 2.2, 1.9], 6, M["gold"])]
    for d in range(2):                                      # ruban de laiton enroule
        z = np.linspace(-62, 54, 120)
        a = z * .115 + d * PI
        S.append(tube(np.stack([np.cos(a) * 2.0, np.sin(a) * 2.0, z], 1), .38, 6, M["gold"]))
    zz = np.linspace(-13, 13, 70)
    S.append(tube(np.stack([0 * zz, 0 * zz, zz], 1), 2.15 + .22 * np.abs(np.sin(zz * 1.2)), 14, M["leather"]))
    for z, q in ((-15, 2.4), (14, 2.4), (40, 2.6), (57, 3.2)):
        S.append(H.band(q, z, 2.8, .9, "gold", seg=22))
    for q in range(6):                                      # griffes du brasier
        a = q * PI / 3
        c, s = math.cos(a), math.sin(a)
        S.append(horn([(c * 2.2, s * 2.2, 57), (c * 8.6, s * 8.6, 62), (c * 11.4, s * 11.4, 73), (c * 7.4, s * 7.4, 86), (c * 8.8, s * 8.8, 94)], 2.1, .12, "gold", 30, 9))
        S.append(horn([(c * 10.8, s * 10.8, 69), (c * 15, s * 15, 70), (c * 17, s * 17, 76)], 1.4, .1, "gold", 12, 7))
    S.append(place(H.band(9.8, 66, 2.0, .7, "gold", seg=36), (0, 0, 0)))
    for i in range(9):                                      # braises
        S.append(rock(i + 3, tuple(r.uniform(4.6, 7.6, 3)), 9, 2, .55, .95, .05, .1, M["fire" if i % 3 else "dleather"]))
        a = i * 2.4
        place(S[-1], (math.cos(a) * 3.6, math.sin(a) * 3.6, 66 + i % 4 * 2.0))
    for q in range(13):                                     # langues
        a = q * 2.4
        d, L = r.uniform(1, 5.2), r.uniform(12, 25)
        c, s = math.cos(a) * d, math.sin(a) * d
        S.append(tube(spline([(c, s, 69), (c * 1.5, s * 1.5, 69 + L * .35), (c * .7 + r.normal(), s * .7 + r.normal(), 69 + L * .7), (c * .9 + r.normal() * 2, s * .9, 69 + L)], 16), np.interp(np.linspace(0, 1, 16), [0, .3, 1], [1.8, 2.5, .05]), 7, M["fire"]))
    log("baton")
    return S


# ------------------------------------------------------------------ 3 : Gorn, golem de granit
def champion3():
    reset()
    rig("Manny")
    mats(teal=((.050, .600, .560), dict(glow=1, lo=.45, hi=2.2)), clothb=((.020, .085, .098), dict(cloth=1, lo=.3, hi=2.0)))
    M["stone"] = paint("granit", (.050, .054, .066), (.135, .140, .155), (.300, .300, .295), .035, .82, moss=.62, edge=1.7, bump=.5, bump_scale=.22, tint=.55, cavity=.95, ao=15)
    o = []

    def st(c, s, seed, t, cuts=22, sub=5, r=None):
        q = rock(seed, s, cuts, sub, .50, .92, .012, .030, M["stone"])
        set_col(q, "tint", np.full(len(q.data.vertices), .5 + .4 * math.sin(seed * 2.3), np.float32))
        R = np.random.default_rng(abs(seed))
        o.append(tag(place(q, c, r or tuple(R.uniform(-10, 10, 3))), t))
    st((0, -1, 95), (47, 36, 28), 1, "pelvis")
    st((0, -2, 112), (48, 38, 30), 2, "belly")
    st((0, 0, 136), (64, 44, 40), 3, "chest", 26)
    st((0, 9, 151), (50, 32, 24), 4, "chest")
    for s, k in SIDES:                                      # plaques pectorales et ventre
        st((s * 14.5, -17.5, 138), (26, 13, 23), 60 + s, "chest", 16, 4, (6, 0, s * 14))
        st((s * 9, -15.5, 116), (16, 10, 12), 63 + s, "belly", 14, 4, (0, 0, s * 12))
        st((s * 8, -14.5, 105), (15, 10, 10), 66 + s, "belly", 14, 4, (0, 0, s * 12))
    # Tete : crane, arcade en visiere, pommettes, nez, machoire ; barbe de basalte
    st((0, -5, 169), (25, 25, 26), 5, "head", 22, 5, (0, 0, 0))
    st((0, -9, 180), (20, 22, 8), 70, "head", 12, 4, (-8, 0, 0))
    for s in (1, -1):
        st((s * 7.0, -17.0, 174.6), (16, 9, 7), 71 + s, "head", 12, 4, (10, s * 14, s * 16))
        st((s * 8.6, -14.6, 164), (9, 10, 9), 74 + s, "head", 12, 4, (0, 0, s * 20))
        o.append(tag(H.blob((s * 5.7, -16.9, 169.6), (3.2, 1.6, 1.35), "teal", (0, s * -14, s * 14), 3), "head"))
    st((0, -19.5, 168.0), (6, 7, 12), 77, "head", 12, 4, (12, 0, 0))
    st((0, -15.0, 158.6), (20, 15, 11), 78, "head", 14, 4, (-6, 0, 0))
    r = np.random.default_rng(3)
    for i in range(13):                                     # orgues de basalte
        x = -9.6 + i * 1.6
        l = 19 - abs(x) * 1.15 + r.uniform(-2, 2)
        P = [(x, -19.4 + abs(x) * .42, 160), (x * 1.04, -21.4 + abs(x) * .42, 154), (x * .92, -19.6 + abs(x) * .4, 158 - l)]
        o.append(tag(tube(P, [2.0, 1.75, .35], 5, M["stone"], smooth=False), "head"))
        set_col(o[-1], "tint", np.full(len(o[-1].data.vertices), r.uniform(.2, .9), np.float32))
    e_, h_ = {}, {}
    for s, k in SIDES:
        st((s * 32, 1, 153), (37, 36, 32), 10 + s, "pad_" + k, 26)
        st((s * 37, 1, 167), (21, 25, 14), 13 + s, "pad_" + k, 14)
        st((s * 43, -4, 147), (15, 24, 17), 80 + s, "pad_" + k, 14)
        e, h = np.array(j("lowerarm", s)), np.array(j("hand", s))
        st((s * 29, 2, 130), (20, 20, 27), 16 + s, "upperarm_" + k)
        ax = (h - e) / np.linalg.norm(h - e)
        st(tuple(e * .45 + h * .55), (27, 27, 32), 19 + s, "lowerarm_" + k, 24, 5, (-35, s * -30, 0))
        a, b, f = (np.array(j(n, s)) for n in ("thigh", "calf", "foot"))
        st(tuple(a * .5 + b * .5 + (s * 1.5, 0, 0)), (25, 26, 39), 22 + s, "thigh_" + k)
        st(tuple(b + (s * .5, -6.5, -1)), (18, 12, 17), 25 + s, "calf_" + k, 14)
        st(tuple(b * .42 + f * .58 + (s * 1, 0, 0)), (26, 27, 37), 28 + s, "calf_" + k)
        st((f[0] + s * 1, f[1] - 7, 8), (25, 38, 15), 31 + s, "foot_" + k, 18, 4, (0, 0, s * 6))
        for t in (-1, 0, 1):
            st((f[0] + s * 1 + t * 8, f[1] - 26, 5.2), (8.4, 11, 10), 34 + t + 3 * s, "foot_" + k, 12, 3)
        # Bracelets de fer noir et rivets
        c = e * .30 + h * .70
        q = np.linspace(-2.6, 2.6, 7)
        o.append(tag(tube([c + ax * x for x in q], [13.6, 14.9, 14.4, 14.4, 14.4, 14.9, 13.6], 10, M["dsteel"], smooth=False), "lowerarm_" + k))
        u = np.cross(ax, (0, 0, 1))
        u /= np.linalg.norm(u)
        w = np.cross(ax, u)
        for i in range(10):
            a_ = i * PI / 5
            o.append(tag(H.blob(tuple(c + (u * math.cos(a_) + w * math.sin(a_)) * 14.3), 1.25, "gold", sub=2), "lowerarm_" + k))
        # Fissures runiques
        for c, t in ((e * .75 + h * .25 + (s * 13.0, -2, 1), "lowerarm_" + k), ((s * 14, -24.4, 139), "chest"), (b * .42 + f * .58 + (s * 2, -13.8, 2), "calf_" + k), ((s * 45, -14, 156), "pad_" + k)):
            c = np.array(c)
            d = (0, 1, 0) if "arm" in t else (1, 0, 0)
            for D in ([(-1, 7), (2.0, 3), (-1.6, -2), (1, -7)], [(2.0, 3), (5, 5.4)], [(-1.6, -2), (-5, -4)]):
                o.append(tag(tube([c + np.array(d) * x + (0, 0, y) for x, y in D], [.3] + [.8] * (len(D) - 2) + [.25], 6, M["teal"]), t))
        for q, (x, y, z, l, a, g) in enumerate(((40, 3, 171, 25, 24, -10), (32, 6, 171, 17, 4, -18), (47, 0, 165, 15, 46, 0), (36, 10, 168, 13, 12, -40), (43, -7, 169, 11, 30, 22))):
            o.append(tag(cristal((s * x, y, z), 4.4 - q * .5, l, (g, s * a, q * 20)), "pad_" + k))
    mains(o, "stone", 1.62)
    for q, (x, z, l) in enumerate(((0, 157, 36), (-13, 151, 27), (13, 152, 29), (-6, 139, 22), (8, 138, 21), (-19, 145, 15), (19, 146, 16))):
        o.append(tag(cristal((x, 19, z), 6.0 - q * .5, l, (-52 - q * 4, x * 1.6, q * 25)), "chest"))
    # Coeur dans sa chasse de fer
    o += [tag(cristal((0, -21.5, 133), 4.8, 7, (90, 0, 30), 5), "chest"), tag(place(lathe([(5.4, 0), (8.6, 1.0), (8.6, 2.6), (6.2, 3.8)], 6, M["dsteel"], smooth=False, cap=False), (0, -19.6, 133), (90, 0, 0)), "chest"), tag(place(lathe([(8.2, 0), (9.4, .5), (9.4, 1.6), (8.2, 2.2)], 6, M["gold"], smooth=False, cap=False), (0, -20.4, 133), (90, 0, 0)), "chest")]
    for s in (1, -1):                                       # chaines
        K_ = spline([(s * 7, -22.5, 135), (s * 17, -26.5, 131), (s * 27, -20, 139), (s * 31, -12, 152)], 15)
        for i, p in enumerate(K_):
            q = lathe([(1.25, -.42), (1.95, 0), (1.25, .42)], 12, M["dsteel"], cap=False)
            setV(q, getV(q) * (1.5, 1, 1))
            o.append(tag(place(q, tuple(p), (90 * (i % 2), 0, s * -20)), "chest"))
    o += [tag(place(H.band(20.4, 97, 7.6, 2.2, "leather", .80), (0, -1.5, 0)), "pelvis"), tag(place(H.band(21.4, 99.5, 2.6, 1.8, "dsteel", .80), (0, -1.5, 0)), "pelvis"), tag(place(lathe([(.01, 0), (8.4, 0), (9.4, 1.4), (6.8, 3.4), (.01, 4)], 6, M["gold"], smooth=False), (0, -17.5, 100.6), (90, 0, 0)), "pelvis"), tag(cristal((0, -20.5, 100.6), 3.2, 4, (90, 0, 0), 3), "pelvis")]
    o += [panel("clothb", "gold", -18.4, 97, 40, 11, 13, 4, 2, 9), panel("clothb", "gold", 15.5, 97, 42, 12, 15, 4, 3, 9)]
    # Masse colossale
    A = [H.limb([(0, 0, -42), (0, 0, 64)], [3.0, 3.4], "wood", 14, 40, .6), tube([(0, 0, -52), (0, 0, -46), (0, 0, -40)], [.4, 4.6, 4.0], 6, M["dsteel"], smooth=False)]
    zz = np.linspace(-20, 16, 80)
    A.append(tube(np.stack([0 * zz, 0 * zz, zz], 1), 3.7 + .35 * np.abs(np.sin(zz * .8)), 14, M["leather"]))
    for z in (-23, 18, 40):
        A.append(H.band(4.0, z, 4.4, 1.4, "gold", seg=8))
    A.append(place(rock(41, (31, 58, 36), 30, 5, .62, .95, .010, .02, M["stone"]), (0, 0, 68)))
    set_col(A[-1], "tint", np.full(len(A[-1].data.vertices), .35, np.float32))
    A += [place(block(35, 7, 40, 42, M["dsteel"], 9, .8), (0, y, 48)) for y in (-14, 14)]
    A.append(place(block(33.5, 20, 6, 44, M["gold"], 9, .6), (0, 0, 85)))
    for s in (-1, 1):
        A += [place(lathe([(.01, 0), (10, 0), (12.4, 2), (8, 5), (.01, 5.6)], 6, M["dsteel"], smooth=False), (0, s * 27, 68), (-90 * s, 0, 0)), cristal((0, s * 31, 68), 5.4, 8, (-90 * s, 0, 0), 4)]
        for t in ([(-8, 77), (0, 70), (-6, 63), (2, 57)], [(0, 70), (7, 74)], [(-6, 63), (-10, 59)]):
            A.append(tube([(s * 16.0, y, z) for y, z in t], [.35] + [1.0] * (len(t) - 2) + [.3], 6, M["teal"]))
        for y in (-14, 14):
            for z in (54, 82):
                A.append(H.blob((s * 17.8, y, z), 1.5, "gold", sub=2))
        A.append(horn([(0, s * 14, 86), (0, s * 18, 95), (0, s * 15, 106)], 3.6, .3, "dsteel", 14, 6))
    o += [to_hand(q, -1) for q in A]
    return o, []


def cristal(c, r, l, a, bas=6, mat="teal"):
    """Cristal a facettes franches, pointe biseautee."""
    g = np.random.default_rng(int(abs(c[0] * 7 + c[2] * 3 + r * 10)))
    n = 6
    V, F = [(0, 0, -bas)], []
    for z, q in ((0, 1.0), (l * .55, .92), (l * .72, .80)):
        for i in range(n):
            V.append((math.cos(i * PI / 3) * r * q * (1 + .12 * ((i * 7) % 3 - 1)), math.sin(i * PI / 3) * r * q, z + g.uniform(-.06, .06) * l))
    V.append((r * .25, 0, l))
    for i in range(n):
        k = (i + 1) % n
        F.append((0, 1 + k, 1 + i))
        F += [(1 + q * n + i, 1 + q * n + k, 1 + (q + 1) * n + k, 1 + (q + 1) * n + i) for q in range(2)]
        F.append((1 + 2 * n + i, 1 + 2 * n + k, 1 + 3 * n))
    o = mesh("cristal", V, F, M[mat], False)
    apply_mod(o, "BEVEL", width=r * .09, segments=1, limit_method="ANGLE")
    return place(o, c, a)


# ------------------------------------------------------------------ 4 : Vesper, assassin
def champion4():
    reset()
    rig("Manny")
    mats(violet=((.066, .022, .115), dict(cloth=1, lo=.30, hi=2.1, scale=.09)), night=((.026, .022, .042), dict(cloth=1, lo=.36, hi=2.2)), purple=((.120, .030, .190), dict(cloth=1, lo=.30, hi=2.0)), glow=((.620, .160, 1.0), dict(glow=1)))
    mk("dleather", (.036, .028, .040), .56, lo=.34, hi=2.6, edge=1.7, scale=.07, ao=10, cavity=.9)
    mk("leather", (.070, .044, .046), .60, lo=.34, hi=2.2, edge=1.5, scale=.07, ao=10, cavity=.9)
    mk("silver", (.260, .270, .330), .36, 1.0, lo=.24, hi=2.2, edge=1.6, cool=.1, ao=8, scale=.10, cavity=.9)
    M["crin"] = crin()
    pale = (.400, .270, .245)
    v, T = tete_homme(pale, (.42, .10, .80), .15, True)
    T = [tag(q, "auto" if i == 0 else "head") for i, q in enumerate(T)]
    T.append(tag(meches(v, np.full(v.n, 9., np.float32), sourcils(v), "hairb", 900, .10), "head"))
    r = np.random.default_rng(9)
    noir = np.array((.030, .022, .040))
    T.append(tag(calotte(v, noir, .8), "head"))
    for i in range(9):                                      # meches sombres sur le front
        x = -5.6 + i * 1.35
        T.append(tag(meche([(x * .5 + 1, -8.5, 180.6), (x * .9 + .6, -12.0, 178.4), (x * 1.15, -12.9 + abs(x) * .28, 174.6), (x * 1.3 - 1.0, -12.0 + abs(x) * .42, 170.6 - r.uniform(0, 2.4) + (abs(x) < 3) * 2.0)], r.uniform(.8, 1.2), noir * r.uniform(1, 2), n=14), "head"))
    # Masque de cuir lame, du nez au cou
    X, Y, Z = v.X - EYE[0], v.Y - EYE[1], v.Z - EYE[2]
    zt = -2.3 - .10 * X ** 2 * (np.abs(X) < 4) + np.where(np.abs(X) >= 4, -1.6 + (np.abs(X) - 4) * .55, 0)
    F = (v.D - .35 * saw((-Z) / 2.6)).astype(np.float32)
    R = np.maximum(np.maximum(Z - zt, -13.5 - Z), Y - 1.0)
    T.append(tag(plaque(v, F, .15, .75, R, "dleather", 3600, .3), "head"))
    T.append(tag(filet(v, F, .7, R + .15, .34, "silver", 1500), "head"))
    T.append(tag(filet(v, F, .72, X, .30, "silver", 600, R + .4), "head"))
    log("tete")
    o = []
    k = Corps(o, False)
    k.base("night", "night", "night", .6)
    tv, C = k.vt, k.T
    X, Y, Z = tv.X, tv.Y, tv.Z
    # Cuirasse souple : lames de cuir festonnees, plastron d'acier noir
    th = np.arctan2(X, -(Y + 1))
    em = -tv.full(mir(ell((24.0, 2.0, 140), (8.6, 12, 14))))
    off = .4 + 1.0 * saw((128 - Z) / 4.6 + .32 * np.abs(np.cos(th * 5)))
    R = np.maximum(np.maximum(Z - 127, 98.5 - Z), -40)
    k.tronc(plaque(tv, (C - off).astype(np.float32), -1.2, 0, R, "dleather", 9500), "belly")
    haut = 143.0 - 5.5 * np.exp(-(X / 6) ** 2)
    bas = 121.0 - 6.0 * np.exp(-(X / 4.5) ** 2) + .02 * X ** 2
    R = smax(em, B(tv, np.maximum(Z - haut, bas - Z)), 1.0)
    k.tronc(plaque(tv, C, .3, 2.0, R, "dsteel", 7500), "chest")
    k.tronc(filet(tv, C, 1.9, R + .25, .50, "silver", 3600), "chest")
    ar = np.abs(X) - .4 - np.clip(Z - 122, 0, 30) * .52
    k.tronc(filet(tv, C, 2.0, ar, .42, "silver", 2000, np.maximum(R + 1.2, Y)), "chest")
    o += [tag(tdm(tuple(tv.onto(C, [(0, 0, 126)], (0, -1, 0), 2.0)[0]), 2.3, 3.6, "glow", 1.6), "chest"), tag(place(lathe([(3.0, 0), (4.2, .5), (4.2, 1.4), (3.0, 2.0)], 4, M["silver"], smooth=False, cap=False), tuple(tv.onto(C, [(0, 0, 126)], (0, -1, 0), 1.2)[0]), (90, 0, 0), (.85, 1, 1.35)), "chest")]
    # Baudriers et couteaux de lancer
    sangle(k, (.66, 0, .75), 92.0, 1.5, "leather", 2.1, .8, trim="silver")
    sangle(k, (-.66, 0, .75), 86.0, 1.2, "leather", 1.9, .8)
    for q in range(4):
        x = 10.5 - q * 4.6
        P = tv.onto(C, [(x, 0, 113.5 + (10.5 - x) * .88)], (0, -1, 0), 3.4)[0]
        o += [tag(place(q_, tuple(P), (-6, 28, x * 2.2)), "auto") for q_ in (tube([(0, 0, 3.4), (0, -.2, 0), (0, 0, -5.6)], [1.1, 1.2, .1], 4, M["steel"], smooth=False), tube([(0, 0, 3), (0, 0, 7)], [.55, .6], 8, M["leather"]), H.blob((0, 0, 7.4), .85, "silver", sub=2))]
    # Ceintures, basques dechirees
    ceinture(k, 98.0, 2.4, "leather", "silver", 1.4, .0, 2.5)
    ceinture(k, 93.5, 1.4, "dleather", None, 2.6, -.18, 1.6, -5.0)
    o += [sacoche((-15.5, -5.0, 91), (0, 0, -60), "leather", "silver"), sacoche((15.6, -5.0, 92.5), (0, 0, 60), "leather", "silver")]
    o.append(skirt([(12.4, 101), (13.6, 98), (15.0, 94), (17.6, 84), (21.5, 64), (25, 40)], 9, .12, "violet", "purple", .84, seed=3, tear=22, rows=1, gap=2.1, wave=.5, m=110, n=34))
    o.append(skirt([(12.0, 101), (13.1, 98), (14.4, 94), (16.4, 84), (19.4, 70), (21.5, 58)], 8, .10, "night", None, .84, seed=7, tear=14, gap=1.5, wave=.45, m=96, n=26))
    o.append(panel("violet", "silver", -13.8, 97, 54, 6.0, 4.6, 3, 1, 8))
    bottes(k, "dleather", "silver", 42, revers=None, sangles=(12, 22, 32), genou="dsteel", plat="dsteel", talon=0)
    brassard(k, "dleather", "silver", "dsteel", sangles=(.30, .55, .80))
    bv = k.vb
    e, c = k.b, k.c
    for q in (.30, .50, .70):                               # ailettes tranchantes
        p = e + (c - e) * q
        d = np.array((.62, .70, .20))
        k.membre(tube([p + d * 5.0, p + d * 9.4 + (0, 0, 1.2), p + d * 13.5 + (0, 0, 5)], [1.5, 1.0, .08], 4, M["dsteel"], smooth=False), "lowerarm_l")
    mains(o, "dleather", .92, lames="dsteel")
    _, S = epauliere(k, ((9.0, (8.8, 9.6, 9.2), 7.5, 15.0, "dsteel"), (4.6, (10.0, 10.8, 10.2), 2.6, 10.6, "dleather"), (.2, (11.2, 12.0, 10.9), -40, 5.2, "dsteel")), "silver", dents=3, feston=1.8)
    for i, (y, l) in enumerate(((-4.5, 9), (.5, 14), (5.5, 10))):
        k.membre(tube(spline([S + (3, y, 8.6), S + (9, y * 1.1, 11.5 + l * .2), S + (13.5, y * 1.2, 11 + l * .8), S + (13, y * 1.2, 12 + l * 1.2)], 14), np.linspace(1, 0, 14) ** .8 * 2.3 + .06, 5, M["dsteel"], smooth=False), "pad_l")
    # Capuche profonde, echarpe a deux pans
    capuchon(o, "violet", "silver", "night", 1.35, (8.2, 9.4, 12.2), 167.4, .8, .92)
    for x, bot, w, sd in ((-6.5, 52, 7.0, 2), (7.5, 66, 6.0, 6)):
        n, m = 30, 11
        G = [[(x * (1 + .9 * i / (n - 1)) + (q / (m - 1) * 2 - 1) * w * (1 - .30 * i / (n - 1)), 15.5 + 27 * (i / (n - 1)) ** 1.1 + 2.0 * math.sin(i * .42 + sd + q * .3) + .8 * math.cos(q * 1.9), 152 + (bot - 152) * i / (n - 1) + (8 * math.sin(q * 2.2 + sd) if i == n - 1 else 0)) for q in range(m)] for i in range(n)]
        o.append(tag(cloth(G, "purple", "silver", (1, 0, 0)), "cape", lambda P, b=bot: np.clip((152 - P[:, 2]) / (152 - b), 0, 1) ** 1.2))
    for s in (1, -1):
        o += [to_hand(q, s) for q in dague()]
    return o, T


def dague():
    """Longue dague courbe : dos epais, gouttiere, fil lumineux, garde en croissant."""
    V, F, n = [], [], 26
    for i in range(n):
        u = i / (n - 1)
        z, y = 9 + 50 * u, -13 * u ** 2.2 + 3.6 * math.sin(u * PI)
        w, h = 4.3 * (1 - u ** 2.6) * (1 + .16 * math.sin(u * 9)) + .06, 1.05 * (1 - u ** 3) + .04
        V += [(h, y - w * .35, z), (h * .55, y + w * .15, z), (h * .8, y + w * .45, z), (0, y + w, z), (-h * .8, y + w * .45, z), (-h * .55, y + w * .15, z), (-h, y - w * .35, z), (0, y - w * .72, z)]
    for i in range(n - 1):
        F += [(i * 8 + q, i * 8 + (q + 1) % 8, i * 8 + 8 + (q + 1) % 8, i * 8 + 8 + q) for q in range(8)]
    F += [tuple(range(8))[::-1], tuple(range(8 * n - 8, 8 * n))]
    D = [mesh("lame", V, F, M["steel"], False)]
    zz = np.linspace(-8, 7, 50)
    D.append(tube(np.stack([0 * zz, 0 * zz, zz], 1), 1.45 + .22 * np.abs(np.sin(zz * 1.4)), 12, M["leather"]))
    D += [tube([(0, 0, -14), (0, 0, -10.5), (0, 0, -8)], [.1, 2.0, 1.5], 6, M["silver"], smooth=False), H.limb([(0, -10, 14), (0, -6, 8.8), (0, 0, 8), (0, 6, 8.8), (0, 9, 13)], [.2, 1.3, 1.9, 1.3, .2], "silver", 10, 24), H.blob((0, 0, 8.4), (2.0, 2.3, 2.0), "silver", sub=3)]
    E = [(0, 4.3 * (1 - u ** 2.6) * (1 + .16 * math.sin(u * 9)) - 13 * u ** 2.2 + 3.6 * math.sin(u * PI) + .05, 9 + 50 * u) for u in np.linspace(.03, .97, 30)]
    D.append(tube(E, np.linspace(.42, .12, 30), 6, M["glow"]))
    for x in (-1, 1):
        D.append(H.blob((x * 1.8, 0, 8.4), (.6, 1.1, 1.1), "glow", sub=2))
    return D


# ------------------------------------------------------------------ 5 : Elwen, veilleuse de lune
def croissant(c, R, w, mat, d=1.6, n=34, plat=True):
    A = np.linspace(-2.45, 2.45, n)
    P = [(c[0] + math.sin(a) * R, c[1], c[2] - math.cos(a) * R) for a in A]
    t = tube(P, [max(.06, w * math.cos(a / 2.45 * PI / 2) ** .8) for a in A], 8, M[mat])
    Z = getV(t)
    Z[:, 1] = c[1] + (Z[:, 1] - c[1]) * d / 2
    setV(t, Z)
    return t


def champion5():
    reset()
    rig("Quinn")
    mats(silk=((.330, .365, .480), dict(cloth=1, lo=.34, hi=1.7, scale=.08)), blue=((.020, .046, .165), dict(cloth=1, lo=.32, hi=2.2, scale=.09)), night=((.012, .020, .060), dict(cloth=1, lo=.4, hi=2.2)), moon=((.300, .640, 1.0), dict(glow=1)))
    mk("silver", (.330, .355, .440), .36, 1.0, lo=.24, hi=2.0, edge=1.6, cool=.1, ao=8, scale=.10, cavity=.9)
    M["crin"] = crin()
    peauc = (.560, .385, .335)
    v, T = tete_femme(peauc, (.16, .38, .78), (.36, .12, .13), (.10, .085, .20), (.30, .30, .38), 6.0, encre=(.42, .66, .95))
    o = []
    k = Corps(o)
    k.base("silk", "night", "silk")
    tv, C = k.vt, k.T
    X, Y, Z = tv.X, tv.Y, tv.Z
    em = -tv.full(mir(ell((20.0, 2.2, 142), (7.2, 11, 11.5))))
    haut = 141.0 - 6.0 * np.exp(-(X / 5.5) ** 2) * (Y < 0)
    bas = 99.0 - 5.0 * np.exp(-(X / 5) ** 2) * (Y < 0)
    R = smax(em, B(tv, np.maximum(Z - haut, bas - Z)), 1.0)
    k.tronc(plaque(tv, C, -.4, 1.0, R, "blue", 9500))
    k.tronc(filet(tv, C, 1.0, R + .25, .55, "silver", 4200))
    # Plastron d'argent en croissant, broderies
    q = np.sqrt((X / 1.0) ** 2 + ((Z - 137) / .92) ** 2)
    q2 = np.sqrt((X / 1.0) ** 2 + ((Z - 143) / .92) ** 2)
    R2 = np.maximum(np.maximum(q - 14.6, 12.2 - q2), Y)
    k.tronc(plaque(tv, C, .8, 2.0, np.maximum(R2, em + 1), "silver", 4200), "chest")
    k.tronc(filet(tv, C, 1.9, np.maximum(R2, em + 1) + .25, .40, "gold", 2600, Y), "chest")
    for q in volutes(tv, C, [(spirale(5.4, 113.5, 3.0, 90, 1.25), 1.1), ([(.8, 103), (2.6, 107), (2.4, 111.5), (5.6, 116.8)], 1.0), ([(2.2, 106), (5.6, 107), (8.4, 111)], .9), (spirale(7.4, 104.8, 1.7, 60, -1.1), .8)], 1.15, "silver", .40):
        k.tronc(q)
    P = tv.onto(C, [(0, 0, 128)], (0, -1, 0), 1.9)[0]
    o += [tag(H.blob(tuple(P), (2.0, 1.1, 2.6), "moon", sub=3), "chest"), tag(place(H.band(2.7, -.5, 1.2, .5, "silver", seg=26), tuple(P + (0, .2, 0)), (90, 0, 0), (.85, 1, 1.1)), "chest")]
    # Mante courte a pointes
    n, m = 12, 81
    G = np.zeros((n, m, 3))
    for i in range(n):
        for q in range(m):
            a, t = math.radians(-158 + 316 * q / (m - 1)), i / (n - 1)
            r_ = 7.4 + 13.6 * t ** .72 * (1 - .20 * abs(math.cos(a))) + .8 * t * math.cos(a * 11)
            G[i, q] = (math.sin(a) * r_, 1.0 + math.cos(a) * r_ * .84, 153.5 - 15 * t ** 1.5 - 4.2 * t ** 4 * (.5 + .5 * math.cos(a * 8)))
    o.append(tag(cloth(G, "blue", "silver", (1, 1, 1), thick=.9), "chest"))
    # Robe : soie en dessous, bleu nuit ouvert dessus
    o.append(skirt([(12.4, 101), (13.7, 98.5), (15.2, 95), (18.0, 84), (23.0, 62), (28.5, 34), (34, 4)], 13, .10, "silk", "silver", .88, seed=1, rows=1, m=144, n=42))
    o.append(skirt([(12.9, 101), (14.2, 98.5), (15.8, 95), (19.4, 84), (25.0, 62), (30.4, 38), (34.8, 14)], 11, .10, "blue", "silver", .88, seed=4, rows=1, gap=1.5, tear=6, m=132, n=40))
    o.append(skirt([(13.5, 101), (14.9, 98.5), (16.6, 95), (20.4, 85), (24.0, 76), (26.4, 68)], 9, .10, "night", "silver", .86, seed=9, rows=1, gap=2.3, tear=8, m=110, n=26))
    o.append(panel("night", "silver", -14.2, 101, 22, 4.4, 8.0, 13, 3, 6))
    for q in range(5):                                      # phases de la lune brodees
        z = 88 - q * 13
        y = -15.8 - 13 * ((101 - z) / 79) ** 1.1
        o.append(tag(croissant((0, y, z), 1.9 - .12 * q, .62, "silver", 1.0, 20) if q % 2 else H.blob((0, y, z), (1.5, .7, 1.5), "moon", sub=2), "skirt", .1 * q))
    ceinture(k, 99.5, 2.4, "night", "silver", 1.4)
    o += [tag(croissant((0, -13.6, 99.6), 3.7, 1.3, "silver"), "pelvis"), tag(H.blob((0, -13.6, 100), 1.6, "moon", sub=2), "pelvis")]
    bottes(k, "night", "silver", 30, sangles=(), talon=1)
    bv = k.vb
    t, r, dx, dy = seg(bv, k.b, k.c)
    an = np.arctan2(dy, dx)
    F = B(bv, r - np.interp(t, [-.45, -.1, .35, .75, 1.10], [5.2, 5.6, 6.6, 9.4, 12.4]) * (1 + .06 * np.sin(an * 8 + t * 2) * sstep(.2, 1.0, t)))
    R = np.maximum(-.45 - t, t - 1.05 - .06 * np.cos(an * 2)) * 28
    k.membre(plaque(bv, F, -.5, .4, R, "silk", 6500), "lowerarm_l")
    k.membre(filet(bv, F, 0, R + .3, .65, "silver", 3000, .5 - t), "lowerarm_l")
    F2 = B(bv, r - np.interp(t, [-.45, 0, .5], [6.4, 6.8, 8.6]) * (1 + .03 * np.sin(an * 8)))
    R2 = np.maximum(-.40 - t, t - .46 + .16 * np.cos(an * 4)) * 28
    k.membre(plaque(bv, F2, -.2, .6, R2, "blue", 4200), "lowerarm_l")
    k.membre(filet(bv, F2, .5, R2 + .3, .45, "silver", 2600, .1 - t), "lowerarm_l")
    mains(o, None, .81, peauc, gauche="souple")
    _, S = epauliere(k, ((4.6, (7.8, 8.6, 8.0), 2.6, 9.6, "silver"), (.4, (8.8, 9.6, 8.8), -40, 5.0, "silver")), "gold", dents=3, feston=1.5)
    k.membre(place(croissant((0, 0, 0), 4.6, 1.3, "silver", 1.4), tuple(S + (7.5, -1.0, 13.0)), (0, 18, 90)), "pad_l")
    k.membre(H.blob(tuple(S + (7.2, -1.0, 12.6)), 1.9, "moon", sub=2), "pad_l")
    o.append(lisse_cape("blue", "silver", 148, 10, 15, 38, 12, 52, 8, 3.8, 6, 7, (2, 1, 0)))
    # Longue chevelure d'argent
    r = np.random.default_rng(8)
    arg, clair = np.array((.330, .345, .430)), (.72, .76, .88)
    T.append(tag(calotte(v, arg * .8, .9, 6.9, 1.4), "head"))
    for lay, N, L0 in ((0, 20, 84), (1, 18, 100), (2, 13, 122)):
        for i in range(N):
            u = (i + .5) / N * 2 - 1
            a = math.radians(180 - abs(u) * (112 - 8 * lay)) * (1 if u > 0 else -1)      # 180 = dos, 68 = tempe
            s_, c_, f = math.sin(a), -math.cos(a), abs(u)
            L = L0 + 16 * f + r.uniform(-7, 7)
            w = .9 * math.sin(i * 1.9 + lay)
            q = [(s_ * .9 + .3, -8.4 + 7.5 * (1 - f), 179.4 + lay * .5), (s_ * 5.4, -1.7 + c_ * 6.6, 179.6 + lay * .6), (s_ * (8.7 + lay * .5), -1.5 + c_ * (10.4 + lay * .5), 172.5), (s_ * (9.6 + lay * .5), -.6 + c_ * (11 + lay * .4), 161), (s_ * 11.0 + w, 3.5 + c_ * 11 + lay * .5, 148), (s_ * 12.5 + w * 2.6, 9 + c_ * 9 + lay, (148 + L) / 2), (s_ * 11.0 + w * 3.6, 12 + c_ * 9 + lay * .8, L)]
            T.append(tag(meche(q, r.uniform(1.5, 2.3), arg * r.uniform(.75, 1.25), bout=clair, n=32, larg=(.3, .8, 1, 1, .95, .75, .45, .03)), "hair"))
    for s in (1, -1):                                       # deux longues meches devant
        for i in range(4):
            q = [(s * .5, -10.6 + i, 179.0), (s * (4.8 + i * .5), -10.6 + i * 1.1, 177.2), (s * (7.4 + i * .3), -7.6 + i * 1.3, 169.5), (s * (7.6 + i * .7), -7.8 + i * 1.4, 159), (s * (7.4 + i * 1.3), -12.4 + i * 1.0, 148), (s * (8.4 + i * 1.3), -15.8 + i, 136), (s * (7.4 + i * 1.5), -15.6 + i * .8, 122 + i * 5)]
            T.append(tag(meche(q, 1.35, arg * (1.2 - .1 * i), bout=clair, n=30, larg=(.3, .85, 1, 1, .9, .7, .4, .03)), "hair"))
    # Diademe
    T += [tag(H.limb([(-7.7, -3.6, 174.4), (-5.6, -9.4, 175.2), (0, -12.2, 174.4), (5.6, -9.4, 175.2), (7.7, -3.6, 174.4)], [.35, .48, .60, .48, .35], "silver", 9, 34), "head"), tag(croissant((0, -12.6, 178.0), 2.5, .85, "silver", 1.2), "head"), tag(H.blob((0, -12.7, 178.2), .95, "moon", sub=2), "head"), tag(tdm((0, -12.7, 173.4), .8, 1.3, "moon", .7), "head")]
    log("cheveux")
    o += [to_hand(q, -1) for q in baton_lune()]
    return o, T


def baton_lune():
    S = [H.limb([(0, 0, -82), (0, 0, 52)], [1.35, 1.75], "silver", 12, 44), tube([(0, 0, -94), (0, 0, -84), (0, 0, -77)], [.08, 2.1, 1.7], 6, M["blue"], smooth=False)]
    for d in range(2):
        z = np.linspace(18, 52, 60)
        a = z * .22 + d * PI
        S.append(tube(np.stack([np.cos(a) * 2.1, np.sin(a) * 2.1, z], 1), .36, 6, M["gold"]))
    zz = np.linspace(-13, 13, 70)
    S.append(tube(np.stack([0 * zz, 0 * zz, zz], 1), 1.95 + .2 * np.abs(np.sin(zz * 1.2)), 14, M["night"]))
    for z in (-15, 14, 30, 50):
        S.append(H.band(2.1, z, 2.6, .9, "gold" if z in (14, 50) else "silver", seg=20))
    for R, w, d, mat, dz in ((17.5, 3.6, 1.7, "silver", 73), (13.6, .9, 1.0, "gold", 73)):
        t = croissant((0, 0, dz), R, w, mat, d, 60)
        P = getV(t)
        setV(t, np.stack([P[:, 1], P[:, 0], P[:, 2]], 1))
        t.data.flip_normals()
        S.append(t)
    for i in range(9):                                      # pointes du croissant exterieur
        a = -1.7 + i * .425
        p = np.array((0, math.sin(a) * 20, 73 - math.cos(a) * 20))
        d = np.array((0, math.sin(a), -math.cos(a)))
        S.append(tube([p, p + d * 2.2, p + d * (7.5 - 3.2 * abs(a) / 1.7)], [1.25, .95, .06], 5, M["silver"], smooth=False))
    S.append(H.blob((0, 0, 75), (5.4, 5.4, 5.4), "moon", sub=4))
    for q in range(3):                                      # orbite
        a = np.linspace(0, 2 * PI, 40)
        t = tube(np.stack([np.cos(a) * 7.6, np.sin(a) * 7.6, 0 * a], 1), .34, 6, M["gold"])
        S.append(place(t, (0, 0, 75), (62 * math.cos(q * 2.09), 62 * math.sin(q * 2.09), 0)))
    for s in (1, -1):
        S.append(horn([(0, s * 1.6, 52), (0, s * 7, 55), (0, s * 11, 60)], 1.5, .12, "silver", 14, 8))
    log("baton")
    return S


ALLEGE = {3: .85}

if __name__ == "__main__":
    for what in sys.argv[sys.argv.index("--") + 1:]:
        i = int(what[-1])
        import vecu
        if not what.startswith("tete"):
            vecu.prepare(i)
        o, T = globals()["champion%d" % i]()
        if not what.startswith("tete"):
            vecu.raconte(i, o, T)
        if what.startswith("tete"):                          # essai rapide : la tete seule, cuite et peinte
            for q in o:
                if min(getV(q)[:, 2].max(), 200) < 158 or "hair" == TAGS[int(get_col(q, "skin")[0, 0])] and 0:
                    q.hide_render = True
            for q in T:
                apply_mod(q, "TRIANGULATE")
            H_ = join(T, "essai")
            unwrap(H_, 66, .0015)
            bake(H_, "essai%d" % i, 2048, 8, .8, (0, -1, 0), (100, 150, .7))
            for n, a, e in (("f", -90, 2), ("q", -55, 6)):
                lumieres("T%d_%s" % (i, n), tuple(EYE + (0, 1, -3)), 72, a, e, (560, 640), 32)
            continue
        log("pieces", len(o) + len(T), "faces", sum(len(q.data.polygons) for q in o + T))
        if what.startswith("champion"):
            assemble(o, i, RES, T, ALLEGE.get(i, .5))
        vues(i)
    log("FINI")
