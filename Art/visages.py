"""Visages, troisieme version : crane sculpte par profils, grands yeux clairs, oreilles d'elfe, maquillage peint en haute definition.

Le visage est peint sur une image de face (x, z) projetee sur la sculpture : traits de paupiere, sourcils poil a poil, levres,
taches de rousseur et marques restent nets de tout pres. Lancer : blender -b --factory-startup -P Art/visages.py -- essai0 essai1
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from atelier import *

# z, demi-largeur, avant, y du plus large, arriere, exposant avant (cm, depuis le milieu des yeux)
FEMME = [(11.7, .6, 0, 1.6, 3.2, 2), (10.8, 3.6, -3.1, 1.6, 6.3, 2), (9.0, 5.4, -5.5, 1.6, 8.7, 2.1), (6.8, 6.5, -6.95, 1.8, 10.1, 2.3), (4.2, 7.05, -7.65, 2.0, 11.0, 2.4), (1.9, 7.1, -7.70, 2.0, 11.0, 2.4),
         (0, 6.95, -7.25, 1.6, 10.6, 2.4), (-2, 6.75, -7.40, 1.0, 9.4, 2.35), (-4, 6.25, -7.55, .3, 6.9, 2.3), (-6, 5.45, -7.65, -.7, 3.4, 2.25), (-7.6, 4.45, -7.55, -1.9, .6, 2.2), (-8.9, 3.25, -7.35, -3.3, -1.4, 2.1), (-9.9, 2.0, -7.0, -4.4, -2.9, 2.0), (-10.5, .6, -6.2, -5.0, -4.2, 2)]
HOMME = [(12.0, .6, 0, 1.6, 3.2, 2), (11.0, 3.9, -3.2, 1.6, 6.6, 2), (9.1, 5.7, -5.7, 1.6, 9.0, 2.1), (6.8, 6.8, -7.2, 1.8, 10.5, 2.3), (4.2, 7.35, -7.95, 2.0, 11.4, 2.5), (1.9, 7.4, -8.05, 2.0, 11.4, 2.6),
         (0, 7.2, -7.45, 1.6, 11.0, 2.5), (-2, 7.05, -7.6, 1.2, 9.8, 2.5), (-4, 6.75, -7.75, .8, 7.6, 2.5), (-6, 6.25, -7.95, .1, 4.6, 2.5), (-8, 5.55, -8.0, -.9, 1.9, 2.5), (-9.8, 4.35, -7.95, -2.5, -.4, 2.5), (-11.0, 3.1, -7.6, -3.9, -2.2, 2.4), (-11.8, .9, -6.6, -4.9, -4.0, 2.1)]


def base_tete(v, T, larg=1.0):
    T = np.array(T, float)[::-1]
    z = (v.Z[0, 0] - E0[2]).astype(float)
    w, yf, yc, yb, pf = (flou(np.interp(z, T[:, 0], T[:, k]), .75 / v.h, 0) for k in range(1, 6))
    X, Y = np.abs(v.X - E0[0]) / (w * larg)[None, None], v.Y - E0[1]
    av = Y < yc
    Q = np.where(av, (yc - Y) / (yc - yf), (Y - yc) / (yb - yc))
    p = np.where(av, pf, 2.1)
    f = ((X ** p + np.maximum(Q, 0) ** p + 1e-9) ** (1 / p) - 1).astype(np.float32)
    g = np.gradient(f, v.h)
    D = f / np.maximum(np.sqrt(sum(a * a for a in g)), .06)
    return smax(smax(D, B(v, T[0, 0] - .3 - v.Z + E0[2]), 1.0), B(v, v.Z - E0[2] - T[-1, 0]), 1.0).astype(np.float32)


def distance(v, D, pas=.8):
    """Vraie distance signee a la surface D = 0 : les cheveux gardent la meme epaisseur partout."""
    import openvdb
    from mathutils.bvhtree import BVHTree
    g = openvdb.FloatGrid(3.0)
    g.copyFromArray(np.clip(np.pad(D, 1, constant_values=99.) / v.h, -3, 3).astype(np.float32))
    P, Tr, Q = g.convertToPolygons(0.0, 0.0)
    P = (P - 1) * v.h + v.lo
    T = BVHTree.FromPolygons([tuple(p) for p in P], [tuple(int(i) for i in q) for q in Q] + [tuple(int(i) for i in q) for q in Tr])
    w = Vol(v.lo, v.lo + (v.n - 1) * v.h, pas)
    X = np.stack(np.meshgrid(*w.ax, indexing="ij"), 3).reshape(-1, 3)
    d = np.array([T.find_nearest(tuple(p))[3] or 99. for p in X], np.float32) * np.where(v.at(D, X) < 0, -1, 1)
    w.D = d.reshape(w.n)
    X = np.stack(np.meshgrid(*v.ax, indexing="ij"), 3).reshape(-1, 3)
    return np.concatenate([w.at(w.D, q) for q in np.array_split(X, 8)]).reshape(v.n).astype(np.float32)


def p3(x, y, z):
    return (E0[0] + x, E0[1] + y, E0[2] + z)


# ------------------------------------------------------------------ Peinture du visage
class Toile:
    """Image de face : x -9..9, z -13.5..12.5. Couches de couleur posees l'une sur l'autre."""
    def __init__(s, w=1440):
        s.px = 18 / w
        s.w, s.hh = w, int(round(26 / s.px))
        s.x = (np.arange(w) + .5) * s.px - 9
        s.z = (np.arange(s.hh) + .5) * s.px - 13.5
        s.X, s.Z = np.meshgrid(s.x, s.z)
        s.X, s.Z = s.X.astype(np.float32), s.Z.astype(np.float32)
        s.C = np.zeros((s.hh, w, 3), np.float32)
        s.A = np.zeros((s.hh, w), np.float32)

    def pose(s, col, a):
        """Couleur col avec la couverture a (image)."""
        a = np.clip(a, 0, 1)
        n = a + s.A * (1 - a)
        k = (a / np.maximum(n, 1e-6))[..., None]
        s.C = s.C * (1 - k) + np.asarray(col, np.float32) * k
        s.A = n

    def tache(s, x, z, rx, rz, rot_=0.0, dur=2.0, sym=True):
        """Tache douce ; dur eleve = bord plus net."""
        a = np.zeros_like(s.A)
        for k in ((1, -1) if sym else (1,)):
            u, w = s.X - k * x, s.Z - z
            c, q = math.cos(rot_), math.sin(rot_) * k
            a = np.maximum(a, np.exp(-(((u * c + w * q) / rx) ** 2 + ((w * c - u * q) / rz) ** 2) ** (dur / 2)))
        return a

    def trait(s, pts, W, sym=True, aa=None, flou_=0.0):
        """Trait effile le long d'une courbe ; W = rayons."""
        aa = (aa or s.px * 1.6) + flou_
        P = np.asarray(pts, float)
        P = spline(np.stack([P[:, 0], 0 * P[:, 0], P[:, 1]], 1), 8 * len(P))[:, (0, 2)] if len(P) > 2 else P
        R = np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(W)), W)
        A = np.zeros_like(s.A)
        for k in ((1, -1) if sym else (1,)):
            Q = P * (k, 1)
            m = R.max() + aa * 2
            i0, i1 = np.searchsorted(s.x, (Q[:, 0].min() - m, Q[:, 0].max() + m))
            j0, j1 = np.searchsorted(s.z, (Q[:, 1].min() - m, Q[:, 1].max() + m))
            if i1 <= i0 or j1 <= j0:
                continue
            X, Z = s.X[j0:j1, i0:i1], s.Z[j0:j1, i0:i1]
            D = np.full_like(X, -9)
            for a, b, r0, r1 in zip(Q, Q[1:], R, R[1:]):
                d = b - a
                t = np.clip(((X - a[0]) * d[0] + (Z - a[1]) * d[1]) / (d @ d + 1e-9), 0, 1)
                D = np.maximum(D, r0 + (r1 - r0) * t - np.hypot(X - a[0] - t * d[0], Z - a[1] - t * d[1]))
            A[j0:j1, i0:i1] = np.maximum(A[j0:j1, i0:i1], np.clip(D / aa + .5, 0, 1))
        return A

    def trace(s, pts, W, col, al=1.0, sym=True, aa=None):
        """Trait fin pose directement, limite a son cadre : rapide pour les poils, cils et taches."""
        aa = aa or s.px * 1.6
        P = np.asarray(pts, float)
        for k in ((1, -1) if sym else (1,)):
            Q = P * (k, 1)
            m = max(W) + aa * 2
            i0, i1 = np.searchsorted(s.x, (Q[:, 0].min() - m, Q[:, 0].max() + m))
            j0, j1 = np.searchsorted(s.z, (Q[:, 1].min() - m, Q[:, 1].max() + m))
            if i1 <= i0 or j1 <= j0:
                continue
            X, Z = s.X[j0:j1, i0:i1], s.Z[j0:j1, i0:i1]
            D = np.full_like(X, -9)
            for i in range(len(Q) - 1):
                a, d = Q[i], Q[i + 1] - Q[i]
                t = np.clip(((X - a[0]) * d[0] + (Z - a[1]) * d[1]) / (d @ d + 1e-9), 0, 1)
                D = np.maximum(D, W[i] + (W[i + 1] - W[i]) * t - np.hypot(X - a[0] - t * d[0], Z - a[1] - t * d[1]))
            a = np.clip(D / aa + .5, 0, 1) * al
            A = s.A[j0:j1, i0:i1]
            n = a + A * (1 - a)
            q = (a / np.maximum(n, 1e-6))[..., None]
            s.C[j0:j1, i0:i1] = s.C[j0:j1, i0:i1] * (1 - q) + np.asarray(col, np.float32) * q
            s.A[j0:j1, i0:i1] = n

    def entre(s, haut, bas, K, aa=None):
        """Surface entre deux courbes z(x) symetriques, donnees par points (x >= 0)."""
        aa = aa or s.px * 1.6
        x = np.abs(s.X)
        h = np.interp(x, *zip(*haut)) if not callable(haut) else haut(x)
        b = np.interp(x, *zip(*bas)) if not callable(bas) else bas(x)
        return np.clip((h - s.Z) / aa + .5, 0, 1) * np.clip((s.Z - b) / aa + .5, 0, 1) * (x < K)

    def image(s, nom):
        img = bpy.data.images.new(nom, s.w, s.hh, alpha=True, float_buffer=True)
        img.colorspace_settings.name = "Non-Color"
        img.alpha_mode = "CHANNEL_PACKED"
        img.pixels.foreach_set(np.concatenate([s.C, s.A[..., None]], 2).astype(np.float32).ravel())
        img.update()
        return img


def peau3(nom, img=None, rough=.50, ombre=(.52, .27, .25), doux=.83):
    """Peau lisse : couleur par sommet, visage peint par-dessus, creux chauds."""
    k = Nodes(nom)
    at = k.n("Attribute", attribute_name="peint")
    c = at.outputs["Color"]
    c = k.mix(1.0, c, k.mix(k.ramp(k.noise(.35, 3), .32, .68), (.94, .92, .92), (1.05, 1.05, 1.04)), "MULTIPLY")
    geo = k.n("NewGeometry")
    if img is not None:
        co, mp = k.n("TexCoord"), k.n("SeparateXYZ")
        k.l(co.outputs["Object"], mp.inputs[0])
        cb = k.n("CombineXYZ")
        k.l(k.math("DIVIDE", k.math("ADD", mp.outputs[0], 9 - E0[0]), 18), cb.inputs[0])
        k.l(k.math("DIVIDE", k.math("ADD", mp.outputs[2], 13.5 - E0[2]), 26), cb.inputs[1])
        im = k.n("TexImage", image=img, extension="CLIP")
        k.l(cb.outputs[0], im.inputs[0])
        nz = k.n("SeparateXYZ")
        k.l(geo.outputs["Normal"], nz.inputs[0])
        devant = k.math("MULTIPLY", k.ramp(nz.outputs[1], .10, -.12), k.ramp(mp.outputs[1], E0[1] - 1.0, E0[1] - 2.2))
        c = k.mix(k.math("MULTIPLY", im.outputs[1], devant), c, im.outputs[0])
    a = k.n("AmbientOcclusion", samples=16)
    a.inputs["Distance"].default_value = 2.6
    occ = k.ramp(a.outputs["AO"], .10, .90, 0, 1, False)
    c = k.mix(k.ramp(occ, .0, .80, .62, 0), c, k.mix(1.0, c, ombre, "MULTIPLY"))
    bs, em, out = k.n("BsdfPrincipled"), k.n("Emission"), k.n("OutputMaterial")
    bp = k.n("Bump")
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = .03, 1.0
    k.l(k.noise(2.4, 3, seed=3), bp.inputs["Height"])
    k.l(c, bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = rough
    k.l(bp.outputs[0], bs.inputs["Normal"])
    k.l(bs.outputs[0], out.inputs[0])
    cm, ca, ce = k.n("CombineColor"), k.n("CombineColor"), k.n("CombineColor")
    a2 = k.n("AmbientOcclusion", samples=12)
    a2.inputs["Distance"].default_value = .45
    for s, q in zip(cm.inputs, (occ, rough, 0.0)):
        k.val(s, q)
    for s, q in zip(ca.inputs, (0.0, 0.0, doux)):
        k.val(s, q)
    for s, q in zip(ce.inputs, (0.0, k.ramp(a2.outputs["AO"], 0, .7), 0.0)):
        k.val(s, q)
    PASS[k.m.name] = {"tree": k.t, "out": out, "bsdf": bs.outputs[0], "em": em, "C": c, "M": cm.outputs[0], "A": ca.outputs[0], "E": ce.outputs[0], "_bs": bs, **peintre.outils(k, bp.outputs[0], (1, 1, .7))}
    return k.m


def oeil3(s, iris, c, r=1.65, regard=0.0, lueur=0.0, bord=33, clair=(.66, .63, .62)):
    """Grand oeil : blanc nuance, iris a couronne claire en bas, anneau sombre, pupille, deux reflets."""
    a = np.concatenate([np.linspace(0, bord + 4, 34), np.linspace(bord + 8, 180, 16)])
    n = 56
    ir = np.array(iris, float)
    V, C = [], []
    for t in a:
        st, ct = math.sin(math.radians(t)), math.cos(math.radians(t))
        for k in range(n):
            q = TAU * k / n
            V.append((st * math.cos(q) * r, -ct * r, st * math.sin(q) * r))
            f = t / bord
            if f < .40:
                col = np.array((.004, .004, .008)) + ir * .10 * max(0, (f - .28) / .12)
            elif f < 1.0:
                fib = 1 + .20 * math.sin(q * 11 + 2 * math.sin(q * 5)) * min(1, (f - .4) * 5) * (1 - f)
                bas = .55 + 1.45 * max(0, -math.sin(q)) ** 1.0 * (1 - abs(f - .66) * 1.8)
                col = ir * (bas * fib + .35) * (1 - .82 * sstep(.80, .97, f)) + .10 * max(0, -math.sin(q)) * (1 - f) * ir.max()
            else:
                w = 1 - .30 * sstep(.05, .8, math.radians(t - bord) * 1.2)
                col = np.array(clair) * w * (.45 + .55 * sstep(1.0, 1.10, f)) * 1.25
            z = st * math.sin(q)
            col = col * (1 - .42 * sstep(.14, .42, z))                          # ombre de la paupiere haute
            C.append((*col, 1))
    m = len(a)
    F = [((i + 1) * n + k, (i + 1) * n + (k + 1) % n, i * n + (k + 1) % n, i * n + k) for i in range(m - 1) for k in range(n)]
    o = mesh("oeil", V, F, M["oeil"])
    set_col(o, "peint", np.clip(np.array(C, np.float32), 0, 1))
    c = np.asarray(p3(s * c[0], c[1], c[2]))
    place(o, tuple(c), (0, 0, s * 4 + regard))
    L = [net(o, 0)]
    for dx, dz, q in ((.40, .34, .21), (-.36, -.40, .11)):
        d = unit((dx / r + math.sin(math.radians(s * 4 + regard)), -1.0, dz / r))
        g = H.blob(tuple(c + d * r * .985), (q, q * .45, q), None, sub=2)
        g.data.materials.append(M["oeil"])
        set_col(g, "peint", np.tile((1, 1, 1, 1), (len(g.data.vertices), 1)))
        L.append(net(g, 0))
    return L


def oreille(v, L=6.5, x=6.75, y=1.3, z=-1.2, larg=1.0, monte=.62):
    """Oreille d'elfe : grande feuille, ourlet, creux."""
    d = np.array((.42, .62, monte))
    d = d / np.linalg.norm(d)
    q = [np.array(p3(x, y, z)) + np.array(a) for a in ((-.1, -.4, -1.9), (.45, .1, -.5), (.9, .9, 1.2))]
    q += [q[2] + d * L * .5 + (0, 0, .1), q[2] + d * L]
    n = np.array((.86, -.46, -.10))
    n = n / np.linalg.norm(n)
    R = [1.0, 1.85, 1.95, 1.05, .10]
    v.add(mir(limb(q, [a * larg for a in R], 25, (n, .40))), .55)
    p = [a + n * .85 for a in q[:4]] + [q[3] + d * L * .30 + n * .55]
    v.sub(mir(limb(p, [.35 * larg, 1.15 * larg, 1.25 * larg, .55 * larg, .05], 25, (n, .52))), .30)
    v.add(mir(ell(p3(x + .35, y - .85, z - .6), (.45, .55, .75))), .35)


def tete3(fem=True, peau_=(.62, .385, .285), iris=(.10, .42, .20), levres=(.46, .115, .110), ombre=(.24, .07, .06), sourcil=(.10, .035, .018), oreilles=6.5, marques=(), taches=0, joues=1.0,
          barbe_=0.0, cicatrice=False, regard=0.0, trait_=1.0, dur=0.0, menton=0.0, h=.20, visage=None):
    """Tete complete. marques = [(points, rayons, couleur, opacite, symetrique)]. Renvoie le volume et les pieces."""
    v = Vol(E0 + (-15, -13.5, -23), E0 + (15, 17, 15), h)
    v.D = base_tete(v, visage or (FEMME if fem else HOMME))
    p = p3
    cou = [4.0, 4.0, 5.1] if fem else [5.3, 6.0, 7.4]
    v.add(limb([p(0, 1.9, -4.5), p(0, 2.5, -13), p(0, 3.2, -24)], cou), 1.8)
    if fem:
        ex, ey, er = 3.12, -4.88, 2.00
        fu = lambda q: .84 * (1 - np.abs((q + .22) / 1.86) ** 2.1) + .15 * q
        fl = lambda q: -.60 * (1 - np.abs((q - .18) / 1.86) ** 2.2) + .15 * q
        v.sub(mir(ell(p(ex + .1, -9.2, .25), (2.7, 2.35, 1.55))), 1.7)
        v.add(mir(ell(p(3.7, -5.1, -3.2), (2.3, 2.1, 2.0))), 2.2)
        v.add(mir(limb([p(6.0, -3.2, 2.5), p(4.4, -6.1, 3.2), p(2.2, -7.25, 2.9), p(.8, -7.45, 2.1)], [.35, .48, .45, .35])), 1.6)
        v.add(limb([p(0, -7.15, 1.7), p(0, -7.75, -.4), p(0, -8.85, -2.3), p(0, -9.45, -3.15)], [.42, .40, .42, .52]), 1.0)
        v.add(ell(p(0, -9.32, -3.42), (.78, .78, .64)), .55)
        v.add(mir(limb([p(.42, -6.9, .7), p(.55, -7.45, -1.5), p(.70, -7.95, -3.2)], [.40, .52, .62])), 1.1)
        v.add(mir(ell(p(.88, -8.15, -3.62), (.52, .88, .50))), .42)
        v.sub(mir(ell(p(.50, -8.95, -4.18), (.32, .50, .24))), .2)
        v.add(ell(p(0, -6.3, -6.25), (2.5, 1.95, 1.9)), 1.4)
        v.sub(limb([p(0, -8.65, -4.55), p(0, -8.55, -5.25)], [.16, .24]), .5)
        v.add(limb([p(-2.0, -7.35, -6.28), p(-.75, -8.18, -5.86), p(0, -8.20, -6.02), p(.75, -8.18, -5.86), p(2.0, -7.35, -6.28)], [.12, .40, .34, .40, .12], 25), .30)
        v.add(limb([p(-1.75, -7.40, -6.52), p(-.7, -8.08, -6.84), p(.7, -8.08, -6.84), p(1.75, -7.40, -6.52)], [.14, .52, .52, .14], 25), .35)
        v.sub(limb([p(-2.1, -7.65, -6.34), p(-1.0, -8.55, -6.22), p(0, -8.72, -6.32), p(1.0, -8.55, -6.22), p(2.1, -7.65, -6.34)], [.07, .12, .12, .12, .07], 25), .16)
        v.sub(limb([p(-1.0, -8.0, -7.95), p(0, -8.2, -7.9), p(1.0, -8.0, -7.95)], [.2, .28, .2]), .8)
        v.add(ell(p(0, -6.55, -9.15), (1.5, 1.15, 1.10)), 1.3)
        v.add(mir(limb([p(5.2, 2.2, -5.2), p(3.4, .3, -12), p(1.0, -1.0, -19)], [.6, .85, .6])), 1.1)
    else:
        ex, ey, er = 3.22, -5.00, 1.85
        fu = lambda q: (.68 - .5 * dur) * (1 - np.abs((q + .18) / 1.70) ** 2.2) + (.08 + .12 * dur) * q
        fl = lambda q: -.50 * (1 - np.abs((q - .15) / 1.70) ** 2.2) + .08 * q
        v.sub(mir(ell(p(ex + .1, -9.7, .1), (2.6, 2.5, 1.45))), 1.4)
        v.add(mir(limb([p(6.6, -3.0, 1.7), p(4.6, -6.7, 2.45), p(2.3, -7.95, 2.25), p(.8, -8.2, 1.6)], [.65, .85, .85, .62])), 1.1)
        v.add(mir(limb([p(6.9, .2, -1.2), p(5.7, -4.3, -2.0), p(4.2, -6.2, -2.9)], [.55, .95, .85])), 2.4)
        v.sub(mir(ell(p(5.7, -7.4, -6.2), (1.3, 1.6, 2.2))), 2.6)
        v.add(limb([p(0, -7.9, 1.6), p(0, -8.55, -.4), p(0, -9.7, -2.5), p(0, -10.4, -3.8)], [.60, .60, .66, .80]), 1.0)
        v.add(ell(p(0, -10.25, -4.05), (1.02, .98, .82)), .5)
        v.add(mir(limb([p(.60, -7.6, .7), p(.88, -8.2, -1.6), p(1.05, -8.7, -3.6)], [.55, .85, 1.0])), 1.1)
        v.add(mir(ell(p(1.32, -8.85, -4.28), (.74, 1.15, .70))), .42)
        v.sub(mir(ell(p(.70, -9.8, -4.98), (.40, .62, .32))), .22)
        v.add(ell(p(0, -6.7, -7.1), (2.9, 1.9, 2.2)), 1.4)
        v.sub(limb([p(0, -9.2, -5.3), p(0, -9.1, -6.2)], [.2, .3]), .5)
        v.add(limb([p(-2.4, -7.7, -7.10), p(-1.0, -8.55, -6.78), p(0, -8.62, -6.92), p(1.0, -8.55, -6.78), p(2.4, -7.7, -7.10)], [.12, .30, .28, .30, .12], 25), .32)
        v.add(limb([p(-2.1, -7.75, -7.36), p(-.85, -8.50, -7.66), p(.85, -8.50, -7.66), p(2.1, -7.75, -7.36)], [.14, .42, .42, .14], 25), .38)
        v.sub(limb([p(-2.55, -7.95, -7.18), p(-1.1, -9.0, -7.12), p(0, -9.2, -7.20), p(1.1, -9.0, -7.12), p(2.55, -7.95, -7.18)], [.08, .13, .13, .13, .08], 25), .17)
        v.add(ell(p(0, -6.9, -10.2), (2.3, 1.4, 1.5)), 1.3)
        v.add(mir(limb([p(6.1, 2.4, -5.8), p(4.4, .2, -12.5), p(1.7, -1.6, -19.5)], [1.0, 1.45, 1.0])), 1.1)
        v.add(ell(p(0, -2.6, -14.4), (1.0, 1.0, 1.4)), 1.2)
    # Paupieres : coque autour du globe, fente en amande, pli
    v.add(mir(ell(p(ex, ey, .06), (er + .16, er + .20, er + .08))), .55)
    x, z = np.abs(v.X - E0[0]) - ex, v.Z - E0[2]
    fente = np.maximum(np.maximum(z - fu(x), fl(x) - z) * .85, v.Y - (E0[1] + ey - .3))
    v.D = smax(v.D, -B(v, fente), .08).astype(np.float32)
    v.sub(mir(limb([p(ex - 1.5, ey - 1.55, 1.06), p(ex - .1, ey - 2.05, 1.46), p(ex + 1.8, ey - 1.20, 1.10)], [.05, .10, .05])), .22)
    v.nu = distance(v, v.D)                                                       # crane sans oreilles : c'est lui que les cheveux suivent
    if oreilles:
        oreille(v, oreilles)
    if cicatrice:
        S = v.onto(v.D, [p(4.7, 0, 5.2), p(4.2, 0, 3.0), p(4.6, 0, -2.2), p(5.0, 0, -4.8)], (0, -1, 0))
        v.sub(limb(S[:2], [.05, .09]), .3)

    # --- Peinture
    t = Toile()
    sk = np.array(peau_, float)
    X, Z = np.abs(t.X), t.Z
    t.pose(sk * 1.15, t.tache(0, 5.2, 4.2, 2.6, sym=False) * .55)
    t.pose(sk * 1.22, t.tache(0, -1.2, .55, 2.6, sym=False) * .75)
    t.pose(sk * 1.16, t.tache(3.7, -2.0, 1.6, .8) * .55 + t.tache(0, -9.2 + menton, 1.2, .8, sym=False) * .5)
    rouge = sk * (1.10, .66, .62)
    t.pose(rouge, (t.tache(4.7, -3.0, 1.8, 1.15, -.25) * .52 + t.tache(0, -3.6, .9, .6, sym=False) * .35) * joues)
    t.pose(sk * (.62, .46, .46), t.tache(6.2, -5.4, .9, 2.6, -.45) * (.16 if fem else .42))
    t.pose(sk * (.56, .38, .38), t.tache(.55, -4.25, .30, .16) * .9 + t.tache(0, -5.1, .30, .5, sym=False) * .25)
    q = X - ex
    dh, db = Z - fu(np.clip(q, -1.9, 1.9)), fl(np.clip(q, -1.9, 1.9)) - Z
    w = sstep(2.7, 1.5, np.abs(q))
    t.pose(sk * (.50, .36, .38), t.tache(2.0, 1.6, .75, .8) * .55)                                   # creux du nez a l'oeil
    if ombre is not None:
        f = sstep(1.75, .05, dh) * (dh > -.2) * w * (.45 + .55 * sstep(-1.4, 1.2, q))
        t.pose(ombre, f * (.85 if fem else .55))
        t.pose(ombre, sstep(.75, .0, db) * (db > -.2) * w * sstep(-.4, 1.5, q) * (.70 if fem else .45))
    # Pli, traits de paupiere, queue
    xs = np.linspace(-1.75, 1.72, 13)
    t.pose(sk * (.30, .17, .17), t.trait([(ex + a, max(fu(a), fl(a)) + .55 + .10 * a) for a in np.linspace(-1.35, 1.7, 9)], [.02, .055, .05, .02]) * .7)
    noir = np.array((.010, .006, .010))
    if fem:
        K = [(ex + a, fu(a) + .07) for a in xs] + [(ex + 2.25, fu(1.72) + .30), (ex + 2.85, fu(1.72) + .66)]
        t.pose(noir, t.trait(K, np.array([.05, .12, .17, .21, .23, .19, .02]) * trait_))
        t.pose(noir, t.trait([(ex + a, fl(a) - .05) for a in xs[4:]] + [(ex + 2.0, fu(1.72) + .12)], [.01, .05, .08, .07, .03]) * .85)
        for i in range(7):                                                                          # cils du bas et du coin
            a = .1 + i * .26
            t.trace([(ex + a, fl(a) - .05), (ex + a + .10 + .03 * i, fl(a) - .26 - .02 * i)], [.03, .006], noir, .7)
        br = [(1.25, 2.30), (2.6, 2.92), (4.1, 3.38), (5.3, 3.22), (6.15, 2.62)]
        be = [.16, .23, .20, .12, .02]
    else:
        t.pose(noir, t.trait([(ex + a, fu(a) + .05) for a in xs] + [(ex + 2.05, fu(1.72) - .02)], np.array([.03, .09, .13, .14, .10, .02]) * trait_) * .95)
        t.pose(noir, t.trait([(ex + a, fl(a) - .04) for a in xs[3:]], [.01, .035, .045, .02]) * .7)
        br = [(1.15, 1.72), (2.4, 2.18), (3.9, 2.78), (5.2, 2.72), (6.1, 1.95)]
        be = [.24, .33, .30, .18, .03]
    sc = np.array(sourcil, float)
    if dur:                                                                                         # sourcils fronces
        br = [(a, b - dur * max(0, 1 - (a - 1.1) / 2.4)) for a, b in br]
    t.pose(sc, t.trait(br, np.array(be) * .80, flou_=.12) * .72)
    B_ = spline([(a, 0, b) for a, b in br], 60)
    g = np.random.default_rng(3)
    for i in range(1, 58):
        a, r = B_[i], float(np.interp(i / 59, np.linspace(0, 1, 5), be))
        T_ = unit(B_[min(i + 2, 59)] - B_[max(i - 2, 0)])
        for e in (-.7, 0, .7):
            m = np.array((a[0] - T_[2] * e * r, a[2] + T_[0] * e * r))
            up = .75 * (1 - i / 59) ** 1.5 - e * .28
            d = np.array((T_[0] - T_[2] * up, T_[2] + T_[0] * up)) * g.uniform(.35, .60)
            t.trace([tuple(m - d * .4), tuple(m + d * .6)], [.026, .006], sc * g.uniform(.5, 1.5), .85)
    # Levres
    if fem:
        ht = [(0, -5.74), (.55, -5.50), (1.2, -5.78), (2.12, -6.34)]
        mi = [(0, -6.30), (.7, -6.21), (1.4, -6.28), (2.12, -6.36)]
        bs_ = [(0, -7.42), (.7, -7.34), (1.4, -6.98), (2.12, -6.38)]
        lx = 2.12
    else:
        ht = [(0, -6.72), (.55, -6.56), (1.4, -6.80), (2.5, -7.14)]
        mi = [(0, -7.18), (.8, -7.10), (2.5, -7.18)]
        bs_ = [(0, -8.02), (.9, -7.94), (1.7, -7.62), (2.5, -7.20)]
        lx = 2.5
    lv = np.array(levres, float)
    fo = .95 if fem else .60
    t.pose(lv * .80, t.entre(ht, mi, lx, .06) * fo)
    t.pose(lv * 1.12, t.entre(mi, bs_, lx, .06) * fo)
    if fem:
        t.pose(np.minimum(lv * 1.9 + .10, 1), t.tache(.45, -6.80, .42, .13, dur=2.5) * .75)
        t.pose(np.minimum(sk * 1.35, 1), t.trait([(0, -5.62), (.5, -5.42), (1.1, -5.66)], [.03, .045, .01], flou_=.05) * .5)
    t.pose(lv * (.22, .20, .24), t.trait([(-lx, mi[-1][1]), (-.7, mi[1][1]), (0, mi[0][1]), (.7, mi[1][1]), (lx, mi[-1][1])], [.02, .055, .065, .055, .02], False) * .95)
    t.pose(sk * (.60, .42, .42), t.tache(0, (bs_[0][1] - .42), .9, .20, sym=False) * .6)
    if taches:                                                                                      # taches de rousseur
        g = np.random.default_rng(7)
        for _ in range(taches):
            a, b = g.normal(0, 3.0), -2.4 + g.normal(0, .95)
            if abs(a) < 5.6:
                t.trace([(a, b), (a + .02, b)], [g.uniform(.03, .075)] * 2, sk * (.60, .36, .28), g.uniform(.35, .75), False, .05)
    if barbe_:
        J_ = sstep(-4.2, -6.6, Z + .25 * np.clip(X - 3, 0, 4)) * (1 - t.entre(ht, bs_, lx, .3))
        t.pose(sk * (.36, .30, .32), J_ * barbe_ * .55 + t.tache(0, -6.0, 2.0, .45, sym=False, dur=3) * barbe_ * .4)
        g = np.random.default_rng(5)
        L = [(g.uniform(-6.4, 6.4), g.uniform(-11.5, -4.6)) for _ in range(int(5200 * barbe_))]
        for a, b in L:
            k = J_[int(np.clip((b + 13.5) / t.px, 0, t.hh - 1)), int(np.clip((a + 9) / t.px, 0, t.w - 1))]
            if k > .45:
                t.trace([(a, b), (a * 1.01 + g.normal(0, .03), b - g.uniform(.08, .17))], [.017, .006], np.array(sourcil) * g.uniform(.6, 1.6), .55 * k, False)
    if cicatrice:
        for K in ([(4.7, 5.2), (4.45, 4.0), (4.2, 3.0)], [(4.55, -2.0), (4.8, -3.4), (5.0, -4.8)]):
            t.pose(sk * (1.25, .92, .90), t.trait(K, [.03, .10, .03], False) * .85)
            t.pose(sk * (.55, .30, .30), t.trait([(a + .10, b) for a, b in K], [.01, .035, .01], False) * .6)
    for K, W, col, al, sy in marques:
        t.pose(col, t.trait(K, W, sy) * al)
    log("peinture du visage")
    M["peau"] = peau3("peau", t.image("visage"))
    M["chair"] = peau3("chair")
    o = v.mesh(v.D, M["peau"], 26000, 1, "tete")
    P = getV(o) - E0
    c = np.tile(sk.astype(np.float32), (len(P), 1))

    def mix(col, a):
        nonlocal c
        c = c + (np.array(col, np.float32) - c) * np.clip(a, 0, 1)[:, None]
    mix(sk * (1.10, .62, .56), sstep(6.9, 8.6, np.abs(P[:, 0])) * .55)
    mix(sk * (1.12, .52, .46), sstep(9.5, 13.0, np.abs(P[:, 0])) * .45)
    mix(sk * (.62, .50, .52), sstep(-11, -16, P[:, 2]) * .6)
    set_col(o, "peint", np.concatenate([np.clip(c, 0, 1), np.ones((len(c), 1))], 1))
    T = [tag(net(o, 0), "auto")]
    for s in (1, -1):
        T += [tag(e, "head") for e in oeil3(s, iris, (ex, ey, 0), er, regard, bord=27 if fem else 24)]
        if fem:                                                                                     # rangee de cils : un trait epais qui rebique
            xs = np.linspace(-1.70, 2.55, 15)
            zz = np.array([fu(min(a, 1.60)) + max(0, a - 1.60) * .62 for a in xs]) + .05
            yy = ey - (er + .16) * np.sqrt(np.clip(1 - (xs / 2.95) ** 2 - (zz / 2.6) ** 2, .04, 1)) - .05
            T.append(tag(net(tube([p(s * (ex + a), b, d) for a, b, d in zip(xs, yy, zz)], np.interp(xs, [-1.70, -.6, .8, 1.7, 2.55], [.04, .12, .16, .15, .02]) * trait_, 6, M["lash"]), 0), "head"))
    log("visage")
    return v, T


def vue_tete(n, dist=78, res=(620, 700)):
    for q, a, e in (("f", -90, 2), ("q", -52, 6), ("p", 0, 4)):
        lumieres("V%s_%s" % (n, q), tuple(E0 + (0, 1.5, -2.0)), dist, a, e, res, 32)


def essai0():
    reset(), rig("Quinn"), mats3()
    v, T = tete3(True, taches=70)
    vue_tete("0")


def essai1():
    reset(), rig("Manny"), mats3()
    v, T = tete3(False, (.52, .31, .215), (.42, .20, .06), (.30, .12, .105), (.10, .05, .05), (.035, .018, .012), 5.0, barbe_=.6, cicatrice=True, dur=.25)
    vue_tete("1")


if __name__ == "__main__":
    for what in sys.argv[sys.argv.index("--") + 1:]:
        globals()[what]()
    log("FINI")
