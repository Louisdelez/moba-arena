"""Icones peintes des objets majeurs 171 a 213 : mages, tanks, soutien (256 x 256, pleines, sans bord).

Meme chaine que icones_objets.py : sujet sculpte et rendu en 3D (Cycles, fond transparent), puis peint par-dessus en 2D.
Lancer : pool.ps1 -Max 1 'icones_lotD:lot0' ... ou blender -b --factory-startup -P Art/icones_lotD.py -- I171 | lot0 | planche | p0
Reperes : camera en -Y, X vers la droite, Z vers le haut ; a la distance de l'origine, le cadre va de -L a +L.
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import icones as IC
from icones_objets import *
from sdf import bead, ell, limb, mir, plate, smax, smin
from units import hairs, horn
from champions import tete_femme


# ================================================================== Matieres : usure des aretes et crasse des creux visibles
def matiere(nom, c, rough=.5, metal=0.0, lo=.45, hi=1.6, ech=.07, grain=.4, trame=None, arete=1.0, clair=None, creux=.75, sombre=None, ao=7.0,
            relief=.25, ech_r=.7, patine=None, seuil=.5, rayures=0.0, emis=0.0, vernis=0.0, ar=.8, tint=0.0):
    """Tons brosses, aretes polies, creux encrasses. patine : couleur qui mange les creux et le dessus (vert-de-gris, rouille, givre, mousse)."""
    k = Nodes(nom)
    c = np.asarray(c, float)
    n1, n2 = k.noise(ech, 5, trame), k.noise(ech * 4.7, 4, trame, seed=2)
    v = k.math("ADD", k.math("MULTIPLY", n1, 1 - grain), k.math("MULTIPLY", n2, grain))
    if tint:
        at = k.n("Attribute", attribute_name="tint")
        v = k.math("ADD", v, k.math("MULTIPLY", k.math("SUBTRACT", at.outputs["Fac"], .5), tint))
    co = k.mix(k.ramp(v, .34, .50), tuple(c * lo), tuple(c))
    co = k.mix(k.ramp(v, .50, .68), co, tuple(np.minimum(c * hi, 1)))
    geo = k.n("NewGeometry")
    bv = k.n("Bevel", samples=8)
    bv.inputs["Radius"].default_value = ar
    dt = k.n("VectorMath", operation="DOT_PRODUCT")
    k.l(bv.outputs[0], dt.inputs[0])
    k.l(geo.outputs["Normal"], dt.inputs[1])
    a = k.n("AmbientOcclusion", samples=12)
    a.inputs["Distance"].default_value = ao
    occ = k.ramp(a.outputs["AO"], .25, .95)
    e = k.math("MAXIMUM", k.ramp(k.math("SUBTRACT", 1.0, dt.outputs["Value"]), .012, .10), k.ramp(geo.outputs["Pointiness"], .53, .62))
    e = k.math("MULTIPLY", k.math("MULTIPLY", e, k.ramp(n2, .30, .55, .35, 1.0)), k.math("MULTIPLY", occ, arete), clamp=True)
    sombre = sombre if sombre is not None else tuple(c * .10 + (.004, .003, .008))
    co = k.mix(k.math("MULTIPLY", k.math("SUBTRACT", 1.0, occ), creux), co, tuple(sombre))
    clair = clair if clair is not None else tuple(np.minimum(c * 1.9 + .10, 1))
    co = k.mix(e, co, tuple(clair))
    r_ = k.math("ADD", k.math("SUBTRACT", rough, k.math("MULTIPLY", e, .10)), k.math("MULTIPLY", k.math("SUBTRACT", n2, .5), .35), clamp=True)
    m_ = metal
    if patine is not None:
        sp = k.n("SeparateXYZ")
        k.l(geo.outputs["Normal"], sp.inputs[0])
        q = k.math("ADD", k.math("MULTIPLY", k.math("SUBTRACT", 1.0, occ), .55), k.math("ADD", k.math("MULTIPLY", k.noise(ech * 1.7, 6, seed=6, rough=.66), 1.0), k.math("MULTIPLY", sp.outputs[2], .10)))
        q = k.math("MULTIPLY", k.ramp(q, 1.02 - seuil * .62, 1.14 - seuil * .62), k.math("SUBTRACT", 1.0, k.math("MULTIPLY", e, .75)))
        p = np.asarray(patine, float)
        co = k.mix(q, co, k.mix(k.ramp(n2, .35, .65), tuple(p * .55), tuple(np.minimum(p * 1.5, 1))))
        r_ = k.math("ADD", r_, k.math("MULTIPLY", q, .45), clamp=True)
        m_ = k.math("MULTIPLY", metal, k.math("SUBTRACT", 1.0, k.math("MULTIPLY", q, .9)))
    b, o = k.n("BsdfPrincipled"), k.n("OutputMaterial")
    k.val(b.inputs["Base Color"], co)
    k.val(b.inputs["Roughness"], r_)
    k.val(b.inputs["Metallic"], m_)
    b.inputs["Coat Weight"].default_value = vernis
    b.inputs["Coat Roughness"].default_value = .12
    if emis:
        k.val(b.inputs["Emission Color"], co)
        b.inputs["Emission Strength"].default_value = emis
    bp = k.n("Bump")
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = relief, 1.0
    h = k.noise(ech_r, 5, trame, seed=3)
    if rayures:                                             # rayures fines dans deux directions
        for s_, d in (((.10, 2.6, 2.6), 11), ((2.2, .12, .5), 12)):
            h = k.math("SUBTRACT", h, k.math("MULTIPLY", k.ramp(k.noise(1.0, 2, s_, seed=d), .60, .70), rayures))
    k.l(h, bp.inputs["Height"])
    k.l(bp.outputs[0], b.inputs["Normal"])
    k.l(b.outputs[0], o.inputs[0])
    M[nom] = k.m
    return k.m


def dore(nom="or_", c=(.58, .30, .070), rough=.27, **kw):
    return matiere(nom, c, rough, 1.0, **{**dict(lo=.55, hi=1.45, clair=(1.0, .78, .36), sombre=(.050, .016, .004), creux=.92, ao=5, rayures=.25, relief=.18, ech=.10), **kw})


def argente(nom="argent", c=(.46, .49, .57), rough=.24, **kw):
    return matiere(nom, c, rough, 1.0, **{**dict(lo=.50, hi=1.5, clair=(.92, .95, 1.0), sombre=(.022, .026, .050), creux=.92, ao=5, rayures=.25, relief=.18, ech=.10), **kw})


def ferre(nom="fer_", c=(.100, .110, .140), rough=.36, **kw):
    return matiere(nom, c, rough, .92, **{**dict(lo=.45, hi=1.9, clair=(.55, .60, .70), sombre=(.008, .008, .014), creux=.9, ao=7, rayures=.45, relief=.32, ech=.07), **kw})


def cuiré(nom="cuir_", c=(.110, .050, .024), rough=.55, **kw):
    return matiere(nom, c, rough, 0, **{**dict(lo=.40, hi=1.9, clair=tuple(np.asarray(c) * 3.2 + .03), creux=.9, ao=6, relief=.45, ech_r=1.0, ech=.06, vernis=.15), **kw})


def etoffe_(nom, c, rough=.8, **kw):
    return matiere(nom, c, rough, 0, **{**dict(lo=.45, hi=1.8, trame=(1, 1, .2), creux=.9, ao=12, relief=.25, ech_r=1.4, arete=.45, ar=1.4), **kw})


def pierre_(nom, c, **kw):
    return matiere(nom, c, .86, 0, **{**dict(lo=.40, hi=1.7, ech=.05, grain=.5, creux=.92, ao=11, relief=.75, ech_r=.32, arete=.9, ar=1.6, clair=tuple(np.minimum(np.asarray(c) * 2.4 + .05, 1))), **kw})


def lumi(nom, c, k=2.0, hi=1.7):
    mk(nom, c, .3, emis=k / 2, edge=.6, cavity=.1, ao=4, cool=0, lo=.75, hi=hi)
    return M[nom]


# ================================================================== Formes
def mesh_bande(V, F, mat, C=None, ep=.7, lisse=1):
    o = mesh("bande", V, F, M[mat])
    if C is not None:
        set_col(o, "peint", np.asarray(C, np.float32))
    if ep:
        apply_mod(o, "SOLIDIFY", thickness=ep, offset=0)
    if lisse:
        apply_mod(o, "SUBSURF", levels=lisse, render_levels=lisse)
    return o


def ruban(chemin, larg, mat="nacre", coul=None, creux=.25, onde=.05, n=26, m=11, ep=.7, seed=0, lueur=(.05, .05), nerv=.25, ax=(1, 0, 0), freq=17.0, rib=.10, vrille=0.0):
    """Petale, feuille, etoffe, plume : ruban creuse le long d'un chemin 3D. coul : 2 ou 3 teintes de la base a la pointe (attribut peint)."""
    P = spline(np.asarray(chemin, float), n)
    T_ = np.gradient(P, axis=0)
    T_ /= np.linalg.norm(T_, axis=1)[:, None] + 1e-9
    X_ = np.tile(np.asarray(ax, float), (n, 1))
    X_ = X_ - T_ * (X_ * T_).sum(1)[:, None]
    X_ /= np.linalg.norm(X_, axis=1)[:, None] + 1e-9
    N_ = np.cross(X_, T_)
    if vrille:
        a = np.radians(vrille) * np.linspace(0, 1, n)[:, None]
        X_, N_ = X_ * np.cos(a) + N_ * np.sin(a), N_ * np.cos(a) - X_ * np.sin(a)
    u, s = np.linspace(0, 1, n), np.linspace(-1, 1, m)
    W = np.interp(u, np.linspace(0, 1, len(larg)), larg)
    if len(larg) > 3:
        W = np.maximum(spline(np.c_[larg, np.zeros(len(larg)), np.zeros(len(larg))], n)[:, 0], .02)
    h = W[:, None] * (creux * s[None] ** 2 + onde * np.sin(u[:, None] * freq + seed + s[None] * 2) * np.abs(s[None]) ** 2.5 - rib * np.exp(-(s[None] / .16) ** 2))
    V = P[:, None] + X_[:, None] * (W[:, None] * s[None])[..., None] + N_[:, None] * h[..., None]
    F = [(i * m + k, i * m + k + 1, i * m + m + k + 1, i * m + m + k) for i in range(n - 1) for k in range(m - 1)]
    C = None
    if coul is not None:
        t = np.linspace(0, 1, len(coul))
        c = np.stack([np.interp(u, t, [q[i] for q in coul]) for i in range(3)], 1)[:, None] * np.ones((1, m, 1))
        st = 1 - nerv * (.5 + .5 * np.cos(s[None] * PI * 5 + .6 * np.sin(u[:, None] * 7))) - nerv * .9 * np.exp(-(s[None] / .10) ** 2)
        c = c * st[..., None] * (1 - .25 * np.abs(s[None]) ** 5)[..., None]
        g = np.interp(u, np.linspace(0, 1, len(lueur)), lueur)[:, None] * np.ones((1, m))
        C = np.concatenate([np.clip(c, 0, 1), g[..., None]], 2).reshape(-1, 4)
    return mesh_bande(V.reshape(-1, 3), F, mat, C, ep)


def plume(L, w, c0, c1, lueur=(.03, .18), courbe=.0, seed=0, n=26, m=11, cambre=.10):
    """Grande plume dans le plan XZ, base a l'origine, vers +Z ; tuyau clair, barbes marquees."""
    g = np.random.default_rng(seed)
    u, s = np.linspace(0, 1, n), np.linspace(-1, 1, m)
    W = w * np.clip(np.sin(PI * np.minimum(1, u * .80 + .10)), 0, 1) ** .55 * (1 - u ** 7) * sstep(-.05, .14, u) + .04
    fen = [(g.uniform(.35, .85), g.choice((-1, 1)), g.uniform(.12, .30)) for _ in range(2)]
    q = W[:, None] * s[None]
    for c, k, p in fen:                                     # barbes ecartees
        q = q * (1 - p * np.exp(-((u[:, None] - c) / .025) ** 2) * (np.sign(s[None]) == k) * np.abs(s[None]))
    x = q + courbe * L * u[:, None] ** 2
    y = -(1 - s[None] ** 2) * w * .22 - np.exp(-(s[None] / .10) ** 2) * w * .10 - cambre * L * np.sin(u[:, None] * PI * .9) + .035 * w * np.cos((u[:, None] * L - np.abs(q) * 1.1) * 2.2)
    z = L * u[:, None] - np.abs(q) * .55 * u[:, None]
    V = np.stack(np.broadcast_arrays(x, y, z), 2).reshape(-1, 3)
    F = [(i * m + k, i * m + k + 1, i * m + m + k + 1, i * m + m + k) for i in range(n - 1) for k in range(m - 1)]
    c0, c1 = np.asarray(c0, float), np.asarray(c1, float)
    t = sstep(.0, .85, u)[:, None, None]
    c = c0 + (c1 - c0) * t
    st = 1 - .26 * (np.cos((u[:, None] * L - np.abs(q) * 1.3) * 1.9) > .45) - .34 * np.exp(-((np.abs(s[None]) - .16) / .09) ** 2) - .22 * np.abs(s[None]) ** 4
    c = c * st[..., None] + np.exp(-(s[None] / .09) ** 2)[..., None] * (c1 * .35)
    a = (lueur[0] + (lueur[1] - lueur[0]) * u)[:, None] * np.ones((1, m))
    return mesh_bande(V, F, "nacre", np.concatenate([np.clip(c, 0, 1), a[..., None]], 2).reshape(-1, 4), .5, 1)


def aile(os_, dirs, longs, w, c0, c1, n=(11, 12, 12), seed=0, k=(1.0, .60, .36), lueur=(.03, .18), dy=1.7, courbe=-.05, os_c=None, r=2.6, vr=14):
    """Aile a droite de la racine : trois rangs de plumes qui tombent d'un bras d'os. os_ : points (x, z) ; dirs : degres depuis +X ; longs : longueurs."""
    g = np.random.default_rng(seed)
    P = spline([(x, 0, z) for x, z in os_], 80)
    o = []
    for j_, (nb, q) in enumerate(zip(n, k)):
        for i in range(nb):
            t = (i + .5 * (j_ % 2)) / (nb - 1 + .5 * (j_ % 2))
            t = min(t, 1.0)
            p = P[int(t * 79)]
            d = np.interp(t, np.linspace(0, 1, len(dirs)), dirs) + g.normal() * 1.6
            l = np.interp(t, np.linspace(0, 1, len(longs)), longs) * q * g.uniform(.94, 1.05)
            f = plume(l, w * (1.0 if j_ == 0 else .92 if j_ == 1 else .85) * (.75 + .25 * min(1, l / 30)), np.asarray(c0) * (1 + .10 * j_) * g.uniform(.9, 1.1), np.asarray(c1) * g.uniform(.92, 1.05), lueur, courbe, int(g.integers(1e6)))
            place(f, (0, 0, 0), (0, 0, vr))
            place(f, (0, 0, 0), (0, 90 - d, 0))
            o.append(place(f, (p[0], -j_ * dy + .12 * i, p[2])))
    b = tu(P + (0, -len(n) * dy * .55, 0), [r * 1.15, r, r * .9, r * .6, r * .2], 12, "nacre")
    c = np.asarray(os_c if os_c is not None else c1, float)
    V = getV(b)
    s_ = .72 + .28 * np.sin(np.arange(len(V)) / 13 * 1.7)
    set_col(b, "peint", np.c_[np.clip(c[None] * s_[:, None], 0, 1), np.full(len(V), lueur[0])])
    o.append(b)
    return o


def miroir(L):
    """Copies symetriques en X."""
    out = []
    for q in L:
        c = copy(q)
        setV(c, getV(c) * (-1, 1, 1))
        c.data.flip_normals()
        out.append(c)
    return out


def bague_plate(R, e, h, mat, seg=120, biseau=.22):
    """Anneau a section carree chanfreinee, axe Z."""
    b = min(e, h) * biseau * 2
    return lathe([(R - e, -h + b), (R - e + b, -h), (R + e - b, -h), (R + e, -h + b), (R + e, h - b), (R + e - b, h), (R - e + b, h), (R - e, h - b), (R - e, -h + b)], seg, M[mat], cap=False, smooth=False)


def engrenage(R, dents, h, mat, dedans=.55, creux=.16):
    """Roue dentee, axe Z."""
    n = dents * 12
    a = np.arange(n) / n * 2 * PI
    f = np.clip(np.cos(a * dents) * 2.2, -1, 1)
    r = R * (1 - creux * .5 + creux * .5 * f)
    V, F = [], []
    pr = [(dedans, -1), (dedans, 1), (.80, 1), (.84, .72), (.90, .72), (.93, 1), (None, 1), (None, -1)]
    for q, z in pr:
        for i in range(n):
            t = r[i] * (.985 if abs(z) == 1 else 1) if q is None else R * q
            V.append((math.cos(a[i]) * t, math.sin(a[i]) * t, z * h))
    m = len(pr)
    F = [(j_ * n + i, j_ * n + (i + 1) % n, ((j_ + 1) % m) * n + (i + 1) % n, ((j_ + 1) % m) * n + i) for j_ in range(m) for i in range(n)]
    o = mesh("engrenage", V, F, M[mat], False)
    o.data.flip_normals()
    apply_mod(o, "BEVEL", width=R * .02, segments=2, limit_method="ANGLE")
    return o


def boulon(c, r, mat, d=(0, -1, 0)):
    o = lathe([(r * 1.15, -.3 * r), (r * 1.15, .25 * r), (r, .45 * r), (r * .55, .75 * r), (.01, .82 * r)], 6 if r > 1.6 else 12, M[mat], smooth=False)
    d = np.asarray(d, float) / np.linalg.norm(d)
    return vers(o, c, d)


def vers(o, c, d):
    """Oriente l'axe Z de l'objet vers d et le pose en c."""
    d = np.asarray(d, float) / np.linalg.norm(d)
    r = np.cross((0, 0, 1.), d)
    if np.linalg.norm(r) < 1e-5:
        r = np.array((1., 0, 0))
    r /= np.linalg.norm(r)
    u = np.cross(d, r)
    P = getV(o)
    setV(o, P[:, :1] * r + P[:, 1:2] * u + P[:, 2:3] * d + np.asarray(c, float))
    return o


def grav(v, D, pts, r, mat, off=.2, d=(0, -1, 0), n=40, prof=(.3, 1, 1, .3)):
    """Trait lumineux ou filet plaque sur une surface : pts (x, z) vus de face."""
    q = spline([(x, 0, z) for x, z in pts], n) if len(pts) > 2 else np.linspace((pts[0][0], 0, pts[0][1]), (pts[1][0], 0, pts[1][1]), n)
    return tu(v.onto(D, q, d, off, 60), np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(prof)), prof) * r, 7, mat)


# ================================================================== Peinture
def decor(T, c, c2=None, seed=0, k=1.0, foyer=(0, .05), r=.80, genre="vague", ray=0.0, bas=.45, brosse=7):
    """Fond des objets majeurs : deux teintes, un foyer franc derriere le sujet, eventuellement des rais."""
    c = np.asarray(c, float) / max(c)
    c2 = c if c2 is None else np.asarray(c2, float) / max(c2)
    fond(T, tuple(c2 * .012 + .003), tuple(c2 * .085 + .005), tuple(c * .40 * k), foyer, 1.0, r, seed, genre, brosse=brosse)
    T.C *= (1 - bas * sstep(.1, -1.1, Y))[..., None]
    if ray:
        rayons(T, foyer, tuple(c * 1.4), ray, seed + 2, 5, 1.05)


def ombrage(im, ang=-50, k=.45, a=-.2, b=1.1):
    """La lumiere tombe d'en haut a gauche : le sujet s'assombrit a l'oppose."""
    q = math.radians(ang)
    s = X * math.cos(q) + Y * math.sin(q)
    im.C = im.C * (1 - k * sstep(a, b, s))[..., None]
    return im


def brume(T, y0, y1, sombre, clair, seed=0, op=.9, ech=2.2, amp=.14):
    fumee(T, sstep(y0, y1, Y + amp * bruit(X * 2, Y * 2, 3, seed + 3)) * .95, sombre, clair, seed, ech, (-.4, .9), op)


def poussiere(T, n, c, seed=0, zone=(-1, 1, -1, 1), r=(.005, .014), k=(.5, 1.3)):
    g = np.random.default_rng(seed)
    for i in range(n):
        halo(T, (g.uniform(zone[0], zone[1]), g.uniform(zone[2], zone[3])), g.uniform(*r), c, g.uniform(*k), 1.7)


def ame(T, pts, w, coul, seed=0, k=1.0, visage=1.0, op=.92, reg=0.0):
    """Ame : tete ronde au bout du chemin (dernier point), corps qui s'effile en filets, orbites et bouche sombres."""
    P = np.asarray(pts, float)
    wx, wy = bruit(X * 3, Y * 3, 3, seed + 1) * .05, bruit(X * 3, Y * 3, 3, seed + 2) * .05
    I, t, s = trait(P, [.004, w * .35, w * .70, w * .95], 26, wx, wy)
    st = np.clip(.62 + 1.1 * bruit(s * 3.2, t * 3.0, 3, seed + 6), 0, 1.15)
    I = np.clip(I, 0, 1) ** .7 * (.30 + .70 * t) * (st + (1 - st) * sstep(.75, 1, t))
    h, d = P[-1], P[-1] - P[-2]
    d = d / np.linalg.norm(d)
    q = math.radians(reg)
    d = np.array((d[0] * math.cos(q) - d[1] * math.sin(q), d[0] * math.sin(q) + d[1] * math.cos(q)))
    n = np.array((-d[1], d[0]))
    a, b_ = ((X - h[0]) * d[0] + (Y - h[1]) * d[1]) / w, ((X - h[0]) * n[0] + (Y - h[1]) * n[1]) / w
    te = np.sqrt(((a - .12) / 1.22) ** 2 + (b_ / (.98 - .16 * np.clip(-a, -1, 1))) ** 2)
    I = np.maximum(I, np.clip(1 - te, 0, 1) ** .45 * (.80 + .25 * np.clip(b_ * .5 + a * .5, -1, 1)))
    trou = np.zeros_like(I)
    for sg in (1, -1):
        trou = np.maximum(trou, sstep(1.15, .7, np.sqrt(((a - .18) / .30) ** 2 + ((b_ - sg * .40) / .21) ** 2)))
    trou = np.maximum(trou, sstep(1.15, .7, np.sqrt(((a + .52) / .30) ** 2 + (b_ / .19) ** 2)))
    I = I * (1 - .88 * trou * visage)
    Q = teinte(coul)
    T.ajoute(flou(np.clip(I, 0, 1), 18) * .55 * k, Q[2][1])
    T.couvre(rampe(np.clip(I, 0, 1), Q) * k, sstep(.03, .40, I) * op + trou * visage * .55 * sstep(1.0, .9, te))
    return I


def flocons(T, n, seed=0, k=1.0, c=(1.5, 1.9, 2.4), r=(.006, .020)):
    g = np.random.default_rng(seed)
    for i in range(n):
        q = g.uniform(*r)
        halo(T, g.uniform(-1, 1, 2), q, c, k * g.uniform(.5, 1.2) * (.45 if q > r[1] * .75 else 1), 3.0)


EAU = [(0, (.004, .03, .10)), (.3, (.02, .16, .50)), (.6, (.08, .55, 1.35)), (.85, (.50, 1.35, 2.1)), (1, (1.5, 2.3, 2.7))]
GLACE = [(0, (.01, .04, .10)), (.3, (.05, .22, .50)), (.6, (.22, .70, 1.3)), (.85, (.75, 1.6, 2.2)), (1, (1.9, 2.5, 2.8))]


# ================================================================== 171 a 176
def i171():
    """Fleur de crypte : un grand lys blanc pousse sur une tombe fendue."""
    base()
    pierre_("tombe", (.105, .110, .135), patine=(.050, .085, .050), seuil=.42)
    nacre("nacre", .55, .5)
    lumi("coeur_l", (1.0, .30, .85), 1.6)
    PT_ = [(-29, -44), (29, -44), (28, 20)] + [(28 * math.cos(a), 20 + 25 * math.sin(a)) for a in np.linspace(.2, PI - .2, 13)] + [(-28, 20)]
    v = Vol((-34, -11, -48), (34, 11, 50), .7)
    d = poly(v, PT_)
    fente = np.abs(v.X - 6 - 5 * np.sin(v.Z * .16) - 2.2 * np.sin(v.Z * .5)) - np.interp(v.Z, [-12, 50], [0, 1.7])
    D = np.maximum(d, np.abs(v.Y) - np.minimum(7.5, 5.5 + np.maximum(-d, 0) * .8)) + bruit_v(v, 7, 1.6, 4, 4)
    D = np.maximum(D, -np.maximum(fente, -4 - v.Z))
    D = np.maximum(D, -np.maximum(np.maximum(d + 4.2, -(d + 7.0)), -(-v.Y - 5.6)))       # filet creuse
    o = [v.mesh(D.astype(np.float32), M["tombe"], 40000)]
    tr(o, ((-15, 14, -4), (0, -13, 0), 1.0))
    g = np.random.default_rng(3)
    for i in range(9):                                      # eboulis au pied
        s = g.uniform(9, 19)
        o.append(place(rock(40 + i, (s * 1.3, s, s * .8), 14, 4, .5, .9, .02, .04, M["tombe"]), (-48 + i * 12, g.uniform(-6, 12), -49 + g.uniform(-4, 3)), tuple(g.uniform(0, 360, 3))))
    f = []
    B0, B1, B2 = (.30, .46, .16), (.86, .84, .90), (.98, .95, 1.0)
    for i in range(6):                                      # trois larges devant, trois etroites derriere
        av = i % 2 == 0
        L = 39 if av else 37
        w = [2.2, 6.5, 11.5, 11.0, 6.5, .2] if av else [2.0, 4.6, 7.6, 7.4, 4.6, .2]
        q = ruban([(0, 9, 1), (0, -4 - av * 2, 9), (0, -9 - av * 2, 20), (0, -5, 31), (0, 6, L)], w, "nacre", (B0, (.80, .62, .82), B1, B2, B2), .22, .10, 30, 13, .8, i * 2.1, (.05, .10, .10, .12, .22), .16, freq=13, rib=.12)
        f.append(place(q, (0, 0, 0), (0, i * 60 + 12 + g.normal() * 4, 0)))
    for i in range(6):                                      # etamines
        a = math.radians(i * 60 + 38)
        c, s = math.sin(a), math.cos(a)
        P = [(c * 1.5, 4, s * 1.5), (c * 4, -10, s * 4 + 1), (c * 10, -21, s * 10 + 3)]
        f.append(tu(P, [.75, .6, .5], 7, "coeur_l", 16))
        f.append(H.blob(P[-1], (1.5, 1.4, 3.0), "coeur_l", (0, math.degrees(a) + 60, 0), 3))
    f.append(tu([(0, 6, 0), (0, -10, 1), (-1, -24, 3)], [1.6, 1.0, 1.7], 9, "coeur_l", 16))
    TF = (((0, 0, 0), (-16, 0, 0), 1), ((0, 0, 0), (0, 0, -20), 1), ((9, -22, 13), (0, 0, 0), 1.0))
    tr(f, *TF)
    V1, V2 = (.030, .110, .045), (.130, .330, .110)
    t = [ruban([(9, -10, 10), (17, 0, -4), (15, -6, -24), (6, -8, -52)], [2.3, 2.3, 2.6, 3.0], "nacre", (V2, V1, V1), -1.0, 0, 30, 9, 1.5, 0, (.02, .02), .1)]
    for (p, w, s) in (([(12, -8, -44), (30, -14, -32), (43, -14, -14), (50, -6, 4)], 6.5, 1), ([(7, -10, -46), (-14, -18, -40), (-31, -20, -31), (-44, -16, -35)], 6.0, 4), ([(14, -8, -30), (28, -16, -30), (40, -22, -40)], 5.0, 7)):
        t.append(ruban(p, [.8, w * .8, w, w * .7, .1], "nacre", (V1, V2, (.24, .50, .16)), .30, .06, 28, 11, .8, s, (.02, .04), .30))
    vue(54, 32, 3)
    lumiere((1, .97, .94), 3.0, (.55, .35, 1), 8, (.45, .85, .9), 6, (.055, .050, .115), dc=(-.72, -.30, .74))
    point(place_pts(np.array([(0., -12, 0)]), *TF)[0], (1, .35, .9), 6, 4)
    ft, im = ombrage(photo(o + t, 64), k=.35), photo(f, 72)
    T = Toile()
    decor(T, (.62, .35, 1), (.30, .35, .8), 171, 1.15, (.12, .2), .85)
    c = pt((0, -6, 0), *TF)
    sujet(T, ft, (.9, .6, 2.0), (.5, 1.2, 1.2), 1.30, .75, 1.5)
    brume(T, -.42, -.95, (.010, .010, .030), (.20, .20, .42), 4, .85)
    halo(T, c, .70, (.75, .40, 1.3), .55, 1.5)
    sujet(T, im, (1.6, 1.2, 2.6), (1.2, 1.6, 2.4), 1.16, .95, 1.7, .8, .8)
    halo(T, c, .22, (1.7, .35, 1.3), .55, 1.5)
    poussiere(T, 22, (1.6, 1.1, 2.4), 5)
    fini(T, "I171")


def i172():
    """Malediction du saigneur : une poupee de toile percee d'aiguilles rouges."""
    base()
    matiere("jute", (.340, .215, .105), .9, 0, lo=.45, hi=1.6, ech=.09, creux=.95, ao=9, relief=1.0, ech_r=1.9, sombre=(.040, .014, .012), clair=(.62, .46, .26), arete=.6, ar=1.4)
    matiere("feutre", (.420, .012, .020), .85, 0, lo=.5, hi=1.7, relief=.8, ech_r=2.0, creux=.9, ao=4)
    matiere("fil_n", (.050, .012, .014), .7, 0, creux=.5)
    argente("aiguille", (.62, .60, .66), .16)
    gemme("tete_a", (.20, .000, .006), (1.0, .020, .035), (1, .45, .36), 2.6, .12, .04, .35)
    lumi("oeil_r", (1.0, .060, .050), 2.6)
    matiere("paille", (.520, .360, .130), .8, 0, lo=.5, hi=1.5, creux=.8, ao=4)
    v = Vol((-46, -20, -56), (46, 20, 56), .6)
    g = v.new()
    g.add(ell((0, 0, 24), (18.5, 14, 17)))
    g.add(ell((0, -1, -7), (14.5, 11, 18)), 1.5)
    g.add(limb([(8, 0, 4), (21, -2, 11), (34, -4, 21)], [6.5, 6.2, 7.0]), 2)
    g.add(limb([(-8, 0, 4), (-21, -1, 0), (-35, -4, -3)], [6.5, 6.2, 7.0]), 2)
    g.add(limb([(6, 0, -18), (12, -2, -33), (14, -4, -48)], [7.5, 6.6, 7.4]), 2)
    g.add(limb([(-6, 0, -18), (-10, -1, -33), (-17, -4, -47)], [7.5, 6.6, 7.4]), 2)
    g.add(limb([(2, 0, 37), (4, 0, 43), (9, 0, 52)], [6, 2.8, 5.0], 14), 2)
    an = np.arctan2(v.X, -v.Y)
    pl = 1.0 * np.abs(np.sin(an * 7)) * (np.exp(-((v.Z - 9) / 4.0) ** 2) + np.exp(-((v.Z - 42) / 4) ** 2)) * (np.abs(v.X) < 14)
    D = (g.D + pl + bruit_v(v, 8, 1.6, 3, 4) + bruit_v(v, 1.7, .45, 9, 2)).astype(np.float32)
    o = [v.mesh(D, M["jute"], 90000)]
    a = np.linspace(0, 4 * PI, 90)
    o.append(tu(np.stack([np.cos(a) * 12.0, np.sin(a) * 9.6 - .5, 9.5 + a * .22], 1), .95, 7, "fil_n"))
    o.append(tu(np.stack([4 + np.cos(a) * 3.6, np.sin(a) * 3.6, 42.5 + a * .2], 1), .8, 7, "fil_n"))
    g_ = np.random.default_rng(5)

    def point_(p, q, r=.85, m="fil_n"):                     # point de couture en surface
        p, q = np.asarray(p, float), np.asarray(q, float)
        L = v.onto(D, [(p[0] + (q[0] - p[0]) * t, 0, p[1] + (q[1] - p[1]) * t) for t in np.linspace(0, 1, 7)], (0, -1, 0), .5)
        L[0, 1] += 1.4
        L[-1, 1] += 1.4
        o.append(tu(L, r, 6, m, 14))
    o.append(grav(v, D, [(-4, 5), (-5, -6), (-3, -22)], .7, "fil_n", .1))
    for i in range(7):
        z = 3 - i * 4.0
        point_((-8 + g_.normal() * .5, z + 1.2), (-1 + g_.normal() * .5, z - 1.0))
    o.append(grav(v, D, [(-10, 14.5), (-3, 12.5), (4, 13.5), (11, 17)], .8, "fil_n", .3))      # bouche cousue
    for x, z in ((-8, 14.2), (-4, 12.9), (0, 12.6), (4, 13.5), (8, 15.4)):
        point_((x - .4, z + 2.8), (x + .5, z - 2.8), .75)
    C_ = v.onto(D, [(8.5, 0, 26)], (0, -1, 0), 0)[0]        # un bouton rouge, une croix
    b_ = [place(lathe([(.01, 0), (3.2, .2), (4.2, 1.0), (5.4, 1.4), (5.8, .8), (5.6, -.6)], 30, M["feutre"]), (0, 0, 0)), place(lathe([(1.2, .2), (3.0, .5), (3.6, 1.1), (2.2, 1.5), (1.0, 1.0)], 24, M["oeil_r"], cap=False), (0, 0, .2))]
    for q in b_:
        o.append(vers(q, tuple(C_), (.42, -.88, .12)))
    point_((-12.5, 30.5), (-5.0, 23), 1.35)
    point_((-5.0, 30.5), (-12.5, 23), 1.35)
    h = poly(v, coeur_2d(.50) + (4.5, -5.5))
    o.append(plaque(v, D, .0, 1.7, h, "feutre", 6000, .5))
    for i in range(12):
        q = (coeur_2d(.50, 12) + (4.5, -5.5))[i]
        w = q - (4.5, -5.5)
        w = w / np.linalg.norm(w)
        point_(tuple(q - w * 1.5), tuple(q + w * 1.7), .55)
    for p, d in (((36, -5, 23), (.75, -.1, .6)), ((-37, -5, -3), (-1, -.1, 0)), ((15, -5, -51), (.2, -.1, -1)), ((-18, -5, -50), (-.3, -.1, -1)), ((9.5, 0, 54), (.6, 0, .8))):
        for i in range(8):                                  # paille qui s'echappe
            u = np.asarray(d, float) + g_.normal(size=3) * .38
            u /= np.linalg.norm(u)
            o.append(tu([np.asarray(p, float) - u * 5, np.asarray(p, float) + u * g_.uniform(3, 7), np.asarray(p, float) + u * g_.uniform(7, 11) + g_.normal(size=3) * 1.5], [.6, .5, .15], 5, "paille", 8))
    pl_, bout = [], []
    for (x, z), d, L, r in (((4.5, -4), (.62, -.55, .56), 44, 5.2), ((-9, 33), (-.62, -.50, .60), 31, 4.2), ((21, 12), (.18, -.55, -.82), 30, 4.0), ((-21, 0), (-.50, -.55, -.66), 32, 4.2), ((10, -31), (.80, -.60, -.10), 27, 3.8)):       # les aiguilles
        d = np.asarray(d, float) / np.linalg.norm(d)
        c = v.onto(D, [(x, 0, z)], (0, -1, 0), 0)[0]
        pl_.append(c)
        o.append(tu([c - d * 6, c + d * L * .5, c + d * L], [1.0, 1.15, 1.25], 9, "aiguille", 10))
        o.append(H.blob(tuple(c + d * (L + r * .7)), r, "tete_a", sub=4))
        o.append(vers(lathe([(1.2, -1), (2.2, -.6), (2.2, .6), (1.2, 1)], 16, M["aiguille"], cap=False), tuple(c + d * (L - .4)), d))
        bout.append(c + d * (L + r * .7))
    TR = (((0, 0, 0), (0, 0, 0), .87), ((0, 0, 0), (0, 0, 10), 1), ((-3, 0, 0), (0, -14, 0), 1))
    tr(o, *TR)
    vue(54, 32)
    lumiere((1, .94, .86), 3.2, (1, .10, .10), 8, (.80, .45, .90), 7, (.095, .070, .105), dc=(-.55, -.55, .72))
    im = ombrage(photo(o, 72), -60, .35)
    T = Toile()
    decor(T, (1, .09, .13), (.45, .22, .50), 172, .95, (0, .05), .80)
    halo(T, (0, 0), .75, (.9, .05, .06), .35, 1.6)
    sujet(T, im, (2.4, .40, .36), (1.5, .8, 1.6), 1.35, .9, 1.2)
    for c in pl_:
        halo(T, pt(c, *TR), .085, (1.7, .06, .05), .75, 1.4)
    for c in bout:
        p = pt(c, *TR)
        halo(T, p, .11, (1.5, .08, .08), .45, 1.4)
        halo(T, p + (-.018, .024), .018, (3, 2.0, 2.0), .9, 1.3)
    etincelles(T, 16, (0, 0), .95, (1, .12, .10), 3, 90, .9, .005, .03, 1.6, .4)
    fini(T, "I172")


def larme(r, h, mat, seg=48, facettes=False):
    """Goutte le long de Z, pointe en haut, centre du ventre a l'origine."""
    t = np.linspace(0, 1, 26)
    a = t * PI
    x = np.sin(a) * (np.sin(a / 2) ** 1.35)
    pr = [(max(.01, r * 1.18 * q), (math.cos(b) * h * .5 + h * .16)) for q, b in zip(x, a)]
    return lathe(pr[::-1], 8 if facettes else seg, M[mat], smooth=not facettes)


def hampe_noble(z0, z1, r, mat, anneaux, metal="or_", torsade=0, coul=None):
    """Fut de sceptre : bois ou laque, viroles, et une torsade de metal."""
    z = np.linspace(z0, z1, 90)
    o = [tube(np.stack([0 * z, 0 * z, z], 1), r * (1 + .03 * np.sin(z * .5)), 20, M[mat])]
    for q, k in anneaux:
        o.append(place(lathe([(r * .9, -2.4 * k), (r * 1.35, -2.0 * k), (r * 1.55, -.7 * k), (r * 1.25, 0), (r * 1.55, .7 * k), (r * 1.35, 2.0 * k), (r * .9, 2.4 * k)], 28, M[metal], cap=False), (0, 0, q)))
    for d in range(torsade):
        a = (z - z0) * .16 + d * 2 * PI / torsade
        o.append(tu(np.stack([np.cos(a) * r * 1.02, np.sin(a) * r * 1.02, z], 1), .22 * r, 7, coul or metal))
    return o


def i174():
    """Baton de l'archange : une larme bleue entre deux ailes d'azur."""
    base()
    nacre("nacre", .9, .35)
    dore()
    matiere("laque", (.016, .040, .170), .28, .2, lo=.5, hi=2.2, vernis=.8, creux=.9, clair=(.18, .34, .85))
    gemme("larme_b", (.01, .05, .42), (.08, .42, 1.0), (.80, .96, 1), 2.6, .06, .04, .5)
    o = hampe_noble(-112, -4, 3.6, "laque", ((-8, 1.3), (-40, 1.0), (-47, .6)), torsade=2)
    o.append(lathe([(3.4, -8), (5.0, -4), (8.6, 2), (9.6, 5), (7.4, 6.2), (5.0, 3)], 36, M["or_"], cap=False))
    for s in (1, -1):                                       # berceau d'or autour de la larme
        P = spline([(s * 5, 0, 2), (s * 15, 0, 9), (s * 18, 0, 24), (s * 11, 0, 38), (s * 3.0, 0, 45)], 40)
        o.append(tu(P, np.interp(np.linspace(0, 1, 40), [0, .3, .8, 1], [3.0, 3.4, 2.4, .3]), 12, "or_"))
        P = spline([(s * 14, -1, 8), (s * 22, -2, 3), (s * 24, -2, -7), (s * 17, -2, -9), (s * 16.5, -2, -3.5)], 30)
        o.append(tu(P, np.interp(np.linspace(0, 1, 30), [0, .5, 1], [2.4, 1.8, .7]), 10, "or_"))
    o.append(place(larme(11.0, 34, "larme_b"), (0, 0, 19)))
    o.append(horn([(0, 0, 44), (0, 0, 52), (0, 0, 62)], 2.8, .1, "or_", 14, 6))
    for x in (1, -1):
        o.append(horn([(x * 1, 0, 45), (x * 6, 0, 49), (x * 9, 0, 56)], 1.8, .1, "or_", 14, 8))
    w = aile([(8, 14), (20, 27), (34, 33), (47, 32)], (-86, -62, -34, -4, 16), (24, 32, 36, 36, 30), 5.6, (.008, .045, .26), (.10, .42, 1.0), (10, 10, 11), 4, (1.0, .62, .38), (.02, .30), os_c=(.10, .30, .85), r=2.2)
    pose(w, (0, 5, 0))
    f = []
    for t in (.12, .42, .72):                               # l'os de l'aile est ferre d'or
        q = spline([(8, 0, 14), (20, 0, 27), (34, 0, 33), (47, 0, 32)], 50)
        i = int(t * 49)
        u = q[i + 1] - q[i]
        f.append(vers(lathe([(2.6, -2.6), (3.6, -1.8), (3.8, 0), (3.6, 1.8), (2.6, 2.6)], 24, M["or_"], cap=False), tuple(q[i] + (0, 1.8, 0)), u))
    w += f
    o += w + miroir(w)
    TR = (((0, 0, -10), (0, 0, 14), 1), ((0, 0, 0), (-8, 0, 0), 1), ((8, 0, 8), (0, 33, 0), .93))
    tr(o, *TR)
    vue(57, 32)
    lumiere((1, .96, .88), 3.0, (.25, .50, 1), 9, (1, .75, .40), 7, (.070, .095, .180), dc=(-.55, -.55, .72))
    point(place_pts(np.array([(0., -22, 20)]), *TR)[0], (.2, .55, 1), 9, 5)
    im = ombrage(photo(o, 72), -60, .30)
    c = pt((0, 0, 18), *TR)
    T = Toile()
    decor(T, (.16, .42, 1), (.16, .22, .85), 174, 1.15, tuple(c), .80, ray=.45)
    halo(T, c, .70, (.10, .38, 1.3), .60, 1.6)
    sujet(T, im, (.7, 1.4, 2.8), (2.0, 1.5, .9), 1.30, .9, 1.1)
    halo(T, c, .22, (.35, 1.0, 2.2), .60, 1.5)
    halo(T, c + (-.03, .05), .035, (2.4, 2.7, 3.0), .9, 1.2)
    poussiere(T, 20, (.9, 1.6, 2.6), 6)
    fini(T, "I174")


def i175():
    """Etreinte du seraphin : six ailes blanches se referment sur un astre."""
    base()
    nacre("nacre", .8, .45)
    dore()
    argente()
    gemme("astre_", (.05, .25, .80), (.30, .72, 1.0), (1, 1, .92), 4.0, .06, .05, .5)
    B_, C_ = (.10, .24, .62), (.90, .95, 1.0)
    o = hampe_noble(-95, -8, 3.4, "argent", ((-12, 1.4), (-30, 1.0), (-50, 1.0)), torsade=2, coul="or_")
    o.append(lathe([(3.4, -10), (6.0, -6), (12.5, -1), (13.5, 2.4), (10.5, 3.4), (7, 1)], 40, M["or_"], cap=False))
    o.append(H.blob((0, 0, 14), 12.2, "astre_", sub=5))
    q = bague_plate(17.5, 1.3, 1.7, "or_", 90)
    o.append(place(q, (0, 0, 14), (68, 0, 24)))
    for i in range(8):
        a = i * PI / 4 + PI / 8
        c, s = math.cos(a), math.sin(a)
        o.append(tu([(c * 19, 6, 14 + s * 19), (c * 24, 6, 14 + s * 24), (c * (33 if i % 2 else 28), 6, 14 + s * (33 if i % 2 else 28))], [1.6, 1.9, .1], 4, "or_", 10, False))
    ha = aile([(5, 4), (20, 12), (34, 26), (39, 45)], (-70, -40, 0, 52, 88), (30, 37, 38, 34, 28), 6.6, B_, C_, (13, 12, 12), 5, (1.0, .62, .38), (.03, .22), os_c=(.9, .93, 1), r=2.8)      # hautes, grandes ouvertes
    pose(ha, (0, 9, 0))
    ba = aile([(6, 0), (17, -5), (25, -14), (25, -26)], (-62, -84, -112, -140, -160), (24, 32, 36, 32, 24), 5.8, (.08, .20, .58), (.84, .92, 1.0), (10, 10, 10), 9, (1.0, .62, .38), (.03, .20), os_c=(.85, .9, 1), r=2.3)      # basses, refermees devant le fut
    pose(ba, (0, -3, 0))
    w = ha + ba
    o += w + miroir(w)
    TR = (((0, 0, -4), (0, 0, 9), 1), ((0, 0, 0), (-5, 0, 0), 1), ((0, 0, 0), (0, -9, 0), .92))
    tr(o, *TR)
    vue(56, 32)
    lumiere((1, .97, .90), 2.7, (.30, .60, 1), 8, (1, .82, .50), 8, (.090, .125, .220), dc=(-.50, -.55, .75))
    point(place_pts(np.array([(0., -26, 16)]), *TR)[0], (.6, .85, 1), 10, 5)
    im = ombrage(photo(o, 72), -75, .35)
    c = pt((0, 0, 14), *TR)
    T = Toile()
    decor(T, (.16, .48, 1), (.08, .22, .95), 175, 1.25, tuple(c), .85)
    rayons(T, c, (.45, 1.0, 1.9), .9, 5, 5, 1.1)
    halo(T, c, .62, (.35, .80, 1.7), .75, 1.5)
    anneau(T, c + (0, .02), .60, .030, (1, .84, .45), 1.0, .75, 3, .2)
    sujet(T, im, (.9, 1.6, 2.8), (2.4, 1.9, 1.1), 1.08, .9, 1.3)
    halo(T, c, .20, (1.7, 2.0, 2.2), .75, 1.6)
    poussiere(T, 26, (2.0, 1.9, 1.5), 7)
    fini(T, "I175")


def katana(acier_, tresse, peau_, metal, L=112, cour=9.0):
    """Sabre a un tranchant : lame dans le plan YZ, fil vers +Y, garde en z = 0. Renvoie les pieces et la geometrie de la lame."""
    z = np.linspace(2, L, 6)
    ch = [(-cour * (q / L) ** 2 * 1.0 + cour * .25 * (q / L), q) for q in z]
    l, P, N, a, b = lame(ch, [6.6, 6.4, 6.3, 6.2, 6.1, 5.6, .1], [4.0, 4.0, 3.9, 3.8, 3.7, 2.4, .1], [2.0, 1.9, 1.8, 1.4, .1], acier_, 90, True)
    o = [l]
    k = np.linspace(0, 1, 200)                              # poignee : peau de raie et tresse croisee
    zz = -4 - k * 38
    y = -2.2 * k ** 1.6
    p = tu(np.stack([0 * zz, y, zz], 1), 3.4, 20, peau_)
    V = getV(p)
    V[:, 0] *= .78
    setV(p, V)
    o.append(p)
    for d in (1, -1):
        for f in (0, PI):
            an = k * 38 * .42 * d + f
            t = tu(np.stack([np.cos(an) * 3.5 * .80, np.sin(an) * 3.5 + y, zz], 1), 1.10, 6, tresse)
            o.append(t)
    for q, r in ((-3.2, 4.3), (-42, 4.5)):
        o.append(place(place(lathe([(r * .8, -1.7), (r, -1.3), (r * 1.06, 0), (r, 1.3), (r * .8, 1.7)], 28, M[metal], cap=False), (0, 0, 0), (0, 0, 0), (.85, 1, 1)), (0, -2.2 if q < -9 else 0, q)))
    o.append(place(H.blob((0, 0, 0), (3.4, 4.2, 2.6), metal, sub=3), (0, -2.3, -44.5)))
    return o, P, N, a, b


def i176():
    """Manamoune : sabre bleu clair, la garde est une larme."""
    base()
    argente("lam_b", (.17, .33, .66), .20, clair=(.78, .92, 1.0), ao=4, rayures=.12, relief=.10, lo=.40, hi=1.8, ech=.05)
    argente()
    etoffe_("tresse", (.020, .060, .240), clair=(.20, .40, .95), trame=None, ao=3)
    matiere("raie", (.72, .78, .84), .6, 0, relief=.6, ech_r=2.4, creux=.8, ao=2)
    lumi("trempe", (.35, .75, 1.0), 1.9)
    gemme("larme_b", (.01, .10, .45), (.10, .55, 1.0), (.85, .98, 1), 2.6, .08, .04, .45)
    o, P, N, a, b_ = katana("lam_b", "tresse", "raie", "argent", 112, 19)
    t = np.linspace(0, 1, 90)
    w = a * .42 + .55 * np.sin(t * 30) * sstep(0, .1, t) + .25 * np.sin(t * 71 + 1)
    for x in (1, -1):                                       # ligne de trempe en vagues
        Q = P + N * w[:, None]
        e = np.interp(t, [0, .5, .85, 1], [2.0, 1.8, 1.3, .1]) * .62
        o.append(tu(np.c_[x * e, Q][4:86], np.interp(np.linspace(0, 1, 82), [0, .8, 1], [.42, .34, .1]), 6, "trempe"))
    for s in (1, -1):                                       # garde : deux vagues d'argent et une larme sertie
        P2 = spline([(0, s * 2, -1), (0, s * 9, -1.5), (0, s * 16, 3), (0, s * 18.5, 10), (0, s * 14, 13.5), (0, s * 11.5, 9.5)], 40)
        g = tu(P2, np.interp(np.linspace(0, 1, 40), [0, .4, 1], [3.6, 2.7, .6]), 12, "argent")
        V = getV(g)
        V[:, 0] *= 1.1
        setV(g, V)
        o.append(g)
        o.append(horn([(0, s * 8, -3), (0, s * 12, -9), (0, s * 10, -15)], 1.9, .1, "argent", 16, 9))
    o.append(H.blob((0, 0, -1), (5.2, 8, 4.5), "argent", sub=4))
    for x in (1, -1):
        c = lathe([(6.6, -1.4), (8.4, -.6), (8.2, 1.2), (6.4, 1.6)], 40, M["argent"], cap=False)
        o.append(place(c, (x * 4.2, 0, 1), (0, x * 90, 0), 1))
        o.append(place(larme(6.6, 23, "larme_b"), (x * 5.0, 0, 2.5), (0, 0, 0), (.62, 1, 1)))
    TR = (((0, 0, -34), (0, 0, -90), 1), ((0, 0, 0), (-8, 0, 16), 1), ((-2, 0, 0), (0, 44, 0), .98))
    tr(o, *TR)
    vue(56, 30)
    lumiere((1, .98, .94), 3.2, (.30, .60, 1), 8, (.60, .85, 1), 7, (.090, .120, .190), dc=(-.60, -.50, .70))
    im = ombrage(photo(o, 72), -110, .25)
    T = Toile()
    decor(T, (.30, .62, 1), (.12, .30, .70), 176, 1.1, (.05, 0), .85, (40,))
    c = pt((-5, 0, 2.5), *TR)
    halo(T, c, .42, (.12, .50, 1.4), .65, 1.5)
    A_, B2 = pt((0, -4, 20), *TR), pt((0, -9, 108), *TR)
    D_ = distance(np.array([A_, B2]), .5)
    T.ajoute(np.exp(-(D_ / .20) ** 1.5) * .30, (.10, .42, 1.2))
    sujet(T, im, (.9, 1.5, 2.6), (1.0, 1.6, 2.6), .92, .9, 1.4, .7, .7)
    halo(T, c, .14, (.6, 1.4, 2.4), .60, 1.4)
    halo(T, c + (-.02, .035), .022, (2.6, 2.8, 3.0), 1.0, 1.2)
    halo(T, pt((0, -4, 74), *TR), .05, (1.9, 2.3, 2.8), 1.0, 1.1)
    g = np.random.default_rng(4)
    for i, (x, y, r) in enumerate(((.10, -.34, .036), (.30, -.62, .028), (-.06, -.72, .022), (.52, -.30, .020))):       # gouttes
        q = np.hypot((X - x) / r, (Y - y) / (r * (1 + .5 * (Y > y))))
        T.couvre(rampe(np.clip(1 - q * .55 + .35 * ((X - x) / r - (Y - y) / r) * -.4, 0, 1), EAU) * 1.1, sstep(1.05, .85, q))
        halo(T, (x - r * .3, y + r * .4), r * .28, (2.4, 2.7, 3.0), 1.2, 1.6)
        halo(T, (x, y), r * 3, (.10, .45, 1.2), .5, 1.5)
    fini(T, "I176")


def vague(T, c, R, a0, a1, w, seed=0, k=1.0, ecr=1.0, inc=0.0, ecume=1.0, op=.95):
    """Grande vague peinte : nappe striee qui s'enroule de a0 a a1 (degres), crete d'ecume aux doigts recourbes."""
    s_ = 1 if a1 > a0 else -1
    q = math.radians(inc)
    x, y = X - c[0] + bruit(X * 2, Y * 2, 3, seed + 1) * .05, Y - c[1] + bruit(X * 2, Y * 2, 3, seed + 2) * .05
    x, y = x * math.cos(q) + y * math.sin(q), (-x * math.sin(q) + y * math.cos(q)) / ecr
    r = np.hypot(x, y)
    t = ((np.degrees(np.arctan2(y, x)) - a0) * s_ % 360) / abs(a1 - a0)
    ok = t <= 1
    W = w * np.interp(t, [0, .15, .55, .85, 1], [1.35, 1.25, 1.0, .55, .05])
    u = (R - r) / np.maximum(W, 1e-3)
    st = np.clip(.5 + bruit(u * 5.5, t * 2.2, 3, seed) * 1.5, 0, 1)
    I = np.where((u > 0) & (u < 1) & ok, (.24 + .46 * st) * (1 - .55 * u) + .55 * np.exp(-(u / .07) ** 1.2), 0)
    A = sstep(0, .03, u) * sstep(1.0, .72 + .25 * st, u) * ok * sstep(0, .06, t)
    T.ajoute(flou(I.astype(np.float32), 16) * .5 * k, (.05, .40, 1.1))
    T.couvre(rampe(np.clip(I, 0, 1), EAU) * k, A * op)
    if ecume:
        g = np.random.default_rng(seed)
        L = []
        for i in range(int(26 * ecume)):
            v = g.uniform(.18, 1.0)
            a = math.radians(a0 + (a1 - a0) * v)
            n, tg = np.array((math.cos(a), math.sin(a))), np.array((-math.sin(a), math.cos(a))) * s_
            p = n * (R - .01)
            l = w * g.uniform(.22, .55) * (.5 + .7 * v)
            Q = [p - tg * l * .4, p + n * l * .35 + tg * l * .2, p + n * l * .40 + tg * l * .9, p + n * l * .05 + tg * l * 1.25]
            M2 = np.array(((math.cos(q), -math.sin(q)), (math.sin(q), math.cos(q))))
            Q = [np.asarray(c) + M2 @ (z * (1, ecr)) for z in Q]
            L.append((Q, [l * .30, l * .32, l * .20, .003]))
        feu(T, L, GLACE, seed + 5, .03, 1.0, 3.0, .25, .25)
        for i in range(int(40 * ecume)):
            v = g.uniform(.2, 1.05)
            a = math.radians(a0 + (a1 - a0) * v)
            z = np.array((math.cos(a), math.sin(a) * ecr)) * (R + abs(g.normal()) * w * .6)
            z = np.asarray(c) + np.array(((math.cos(q), -math.sin(q)), (math.sin(q), math.cos(q)))) @ z
            halo(T, z, g.uniform(.006, .016), (1.2, 2.0, 2.6), 1.0, 2.2)


def i177():
    """Mouramana : la lame devenue lumiere, une deferlante derriere."""
    base()
    gemme("lam_f", (.02, .30, 1.0), (.10, .62, 1.0), (.85, 1, 1), 3.6, .05, .06, .55)
    lumi("fil_f", (.75, .97, 1.0), 3.0)
    dore()
    etoffe_("tresse", (.012, .040, .160), clair=(.15, .35, .95), trame=None, ao=3)
    matiere("raie", (.40, .62, .85), .5, 0, relief=.6, ech_r=2.4, creux=.8, ao=2)
    gemme("larme_b", (.01, .20, .60), (.15, .75, 1.0), (.95, 1, 1), 3.4, .08, .04, .45)
    o, P, N, a, b_ = katana("lam_f", "tresse", "raie", "or_", 114, 22)
    o.append(fil(P, N, a, 1.0, "fil_f", .02, .995))
    t = np.linspace(0, 1, 90)
    w = a * .20 + 1.1 * np.sin(t * 40) * sstep(0, .1, t)
    e = np.interp(t, [0, .5, .85, 1], [2.0, 1.8, 1.3, .1]) * .85
    for x in (1, -1):
        o.append(tu(np.c_[x * e, P + N * w[:, None]][4:84], .42, 6, "fil_f"))
    for s in (1, -1):
        P2 = spline([(0, s * 2, -1), (0, s * 10, -3), (0, s * 18, 1), (0, s * 23, 10), (0, s * 20, 20)], 40)
        o.append(tu(P2, np.interp(np.linspace(0, 1, 40), [0, .4, 1], [3.8, 2.8, .1]), 12, "or_"))
        P2 = spline([(0, s * 7, -3), (0, s * 13, -9), (0, s * 11, -17)], 24)
        o.append(tu(P2, np.interp(np.linspace(0, 1, 24), [0, 1], [2.2, .1]), 10, "or_"))
    o.append(H.blob((0, 0, -1), (5.4, 8, 4.6), "or_", sub=4))
    for x in (1, -1):
        o.append(place(lathe([(6.6, -1.4), (8.4, -.6), (8.2, 1.2), (6.4, 1.6)], 40, M["or_"], cap=False), (x * 4.2, 0, 1), (0, x * 90, 0), 1))
        o.append(place(larme(6.6, 23, "larme_b"), (x * 5.0, 0, 2.5), (0, 0, 0), (.62, 1, 1)))
    TR = (((0, 0, -34), (0, 0, 90), 1), ((0, 0, 0), (-8, 0, -14), 1), ((3, 0, -1), (0, -43, 0), .97))
    tr(o, *TR)
    vue(56, 30)
    lumiere((.92, .97, 1), 2.4, (.20, .60, 1), 9, (.40, .85, 1), 8, (.055, .100, .190), dc=(-.45, -.60, .70))
    im = photo(o, 72)
    T = Toile()
    decor(T, (.12, .55, 1), (.04, .16, .70), 177, 1.0, (.1, .1), .9)
    vague(T, (-.02, -.12), .98, 205, 12, .52, 3, .62, .92, 14, 1.2)
    vague(T, (.10, -.30), .74, 200, 40, .40, 8, .72, .90, 8, .8)
    brume(T, -.55, -1.0, (.004, .03, .10), (.10, .50, 1.0), 9, .8)
    A_, B2 = pt((0, 0, 12), *TR), pt((0, -9, 112), *TR)
    D_ = distance(np.array([A_, pt((0, -2, 62), *TR), B2]), .9)
    T.assombrit(np.exp(-(D_ / .20) ** 2) * .45)
    T.ajoute(np.exp(-(D_ / .15) ** 1.4) * .80, (.08, .55, 1.6))
    sujet(T, im, (.6, 1.8, 3.0), (.8, 2.2, 3.0), 1.15, .7, 1.0)
    T.ajoute(np.exp(-(D_ / .05) ** 1.5) * .35, (.25, 1.0, 1.8))
    c = pt((5, 0, 2.5), *TR)
    halo(T, c, .15, (.6, 1.6, 2.6), .60, 1.4)
    halo(T, B2, .10, (1.2, 2.2, 2.8), .8, 1.2)
    etincelles(T, 34, (0, 0), 1.1, (.35, .85, 1), 4, 130, .8, .005, .05, 2.0, .2)
    fini(T, "I177")


def i178():
    """Voleur d'ames de Meja : le grimoire s'entrouvre, les ames s'en echappent."""
    base()
    matiere("cuir_vi", (.110, .022, .200), .50, 0, lo=.40, hi=2.0, clair=(.45, .16, .75), relief=.55, ech_r=1.1, creux=.9, vernis=.25, ao=5)
    dore()
    matiere("papier_", (.52, .40, .34), .9, 0, trame=(.05, .05, 3.2), lo=.45, hi=1.4, ech=.5, creux=.8, relief=.5)
    lumi("page_l", (.95, .42, 1.0), 2.4)
    gemme("oeil_m", (.20, .01, .30), (.85, .18, 1.0), (1, .82, 1), 3.0, .09, .05, .4)
    W, Hh, E_ = 50, 66, 13
    bas = [place(block(W + 6, Hh + 6, 3.2, 3, M["cuir_vi"], 16, .4), (2, 0, -E_ / 2 - 3.2))]
    pg = [place(block(W, Hh, E_, 5, M["papier_"], 18, .25), (0, 0, -E_ / 2))]
    pg.append(place(block(W - 1, Hh - 1, .8, 6, M["page_l"], 8, .2), (0, 0, E_ / 2)))
    haut = [place(block(W + 6, Hh + 6, 3.2, 4, M["cuir_vi"], 16, .4), (W / 2 + 3, 0, 0))]
    T_ = [(0, 0), (15, 0), (9, 4.2), (4.2, 9), (0, 15)]
    for s in (1, -1):                                       # coins et clous d'or, sur les deux plats
        for x, m in ((W + 6, -1), (0, 1)):
            q = np.array([(x + m * a, (Hh / 2 + 3 - b_)) for a, b_ in T_])
            q = q if m > 0 else q[::-1]
            k = relief(q, 1.7, "or_", .9, .45, faces=1500, base_=1.4)
            V = getV(k)
            setV(k, np.stack([V[:, 0], s * V[:, 2], -V[:, 1] + 2.4], 1))
            if s > 0:
                k.data.flip_normals()
            haut.append(k)
    for i in range(9):                                      # clous le long des bords
        y = -24 + i * 6
        for x in (W + 1.5, 4.5):
            haut.append(place(lathe([(1.7, -.4), (1.6, .6), (.9, 1.3), (.01, 1.5)], 12, M["or_"]), (x, y, 3.2)))
    c0 = np.array((W / 2 + 3, 0, 3.4))                      # un oeil au centre du plat, dans un soleil d'or
    haut.append(place(lathe([(9.8, -.4), (12.4, .4), (12.0, 2.0), (9.4, 2.4), (8.4, 1.2)], 48, M["or_"], cap=False), tuple(c0), (0, 0, 0), (1, 1.25, 1)))
    haut.append(place(H.blob((0, 0, 0), (8.6, 10.8, 4.2), "oeil_m", sub=4), tuple(c0 + (0, 0, .2))))
    haut.append(place(H.blob((0, 0, 0), (1.5, 8.6, 1.4), "cuir_vi", sub=3), tuple(c0 + (0, 0, 4.0))))
    for i in range(12):
        a = i * PI / 6
        c, s = math.cos(a), math.sin(a)
        haut.append(tu([c0 + (c * 12.5, s * 15.4, 0), c0 + (c * 15, s * 18.4, .8), c0 + (c * (18 if i % 2 else 22), s * (21 if i % 2 else 26), 0)], [1.5, 1.7, .1], 5, "or_", 10, False))
    pose(haut, (0, 0, 0), (0, -17, 0))
    pose(haut, (-W / 2 - 2, 0, E_ / 2 + 2))
    dos = [tu([(0, -Hh / 2 - 3, 0), (0, 0, 0), (0, Hh / 2 + 3, 0)], [8.6] * 3, 24, "cuir_vi", 24)]
    V = getV(dos[0])
    V[:, 0] *= .62
    setV(dos[0], V)
    for y in (-24, -9, 9, 24):
        dos.append(tu([(0, y - 1.7, 0), (0, y - 1.2, 0), (0, y + 1.2, 0), (0, y + 1.7, 0)], [8.8, 9.8, 9.8, 8.8], 24, "or_"))
        V = getV(dos[-1])
        V[:, 0] *= .64
        setV(dos[-1], V)
    pose(dos, (-W / 2 - 2, 0, 0))
    o = bas + pg + haut + dos
    TR = (((0, 0, 0), (0, 0, 0), 1.0), ((0, 0, 0), (82, 0, 0), 1), ((0, 0, 0), (0, 0, -33), 1), ((-6, 0, -9), (0, -13, 0), 1.0))
    tr(o, *TR)
    for y in (-18, 0, 18):
        point(place_pts(np.array([(24., y, 14)]), *TR)[0], (.80, .30, 1), 9, 4)
    vue(54, 32, 8)
    lumiere((1, .94, .90), 3.0, (.65, .25, 1), 8, (1, .45, .85), 7, (.085, .065, .145), dc=(-.55, -.50, .78))
    im = ombrage(photo(o, 72), -80, .35)
    T = Toile()
    decor(T, (.72, .28, 1), (.35, .16, .85), 178, 1.1, (.05, .1), .85)
    c = pt((26, 6, 12), *TR)
    rayons(T, c, (1.2, .45, 1.8), .85, 4, 5, 1.0)
    halo(T, c, .55, (.85, .28, 1.4), .60, 1.5)
    ame(T, [c + (-.02, .10), c + (.10, .42), c + (-.02, .66), c + (-.30, .82)], .155, (.80, .50, 1.0), 3, .85, reg=-10)
    sujet(T, im, (1.3, .6, 2.6), (2.2, .9, 2.0), 1.25, .85, 1.1)
    halo(T, c + (0, .02), .26, (1.6, .60, 2.2), .60, 1.6)
    ame(T, [c + (-.03, -.05), c + (.20, -.02), c + (.34, .22), c + (.22, .52)], .195, (.86, .58, 1.0), 7, 1.0, reg=-8)
    ame(T, [c + (-.03, -.28), c + (.16, -.42), c + (.36, -.40), c + (.46, -.20)], .125, (.80, .50, 1.0), 11, .95, reg=10)
    etincelles(T, 34, c, 1.1, (.85, .5, 1), 5, 80, .7, .005, .035, 2.0, .2)
    fini(T, "I178")


def i173():
    """Baton des ages : tete de pierre, trois anneaux qui tournent autour d'un prisme."""
    base()
    pierre_("roche_b", (.150, .165, .205))
    dore()
    dore("bronze_", (.40, .175, .060), .33, clair=(.95, .55, .28))
    argente("acier_b", (.20, .27, .42), .28, clair=(.70, .82, 1))
    lumi("rune_b", (.20, .62, 1.0), 2.2)
    gemme("prisme", (.02, .04, .40), (.12, .42, 1.0), (.80, .95, 1), 2.4, .06, .05, .5)
    g = np.random.default_rng(3)
    z = np.linspace(-120, 12, 60)
    R = np.interp(z, [-120, -6, 4, 12], [5.0, 6.2, 8.6, 9.0]) * (1 + .05 * np.sin(z * .23))
    f = tube(np.stack([0 * z, 0 * z, z], 1), R, 7, M["roche_b"])
    apply_mod(f, "SUBSURF", subdivision_type="SIMPLE", levels=2, render_levels=2)
    f.data.polygons.foreach_set("use_smooth", [False] * len(f.data.polygons))
    displace_(f, 1.1, 5, 3)
    o = [f]
    for q in (-2, -26, -62):
        o.append(bague(q, 8.2 if q > -10 else 7.2, 3.0, "or_"))
        o.append(bague(q - 5.5, 7.2, 1.0, "bronze_"))
    for i in range(6):                                      # runes le long du fut
        for q in rune_(i % 3, 3.0, .62, "rune_b"):
            o.append(place(q, (0, -6.6, -14 - i * 11.5 - (i > 0) * 3), (90, 0, 0)))
    for i in range(3):                                      # trois griffes de pierre
        a = i * 2 * PI / 3 + PI / 2 + .45
        c, s = math.cos(a), math.sin(a)
        P = spline([(c * 6, s * 6, 6), (c * 15, s * 15, 14), (c * 18, s * 18, 27), (c * 10, s * 10, 41)], 40)
        k = tube(P, np.interp(np.linspace(0, 1, 40), [0, .3, .7, 1], [6.2, 5.6, 3.6, .3]), 6, M["roche_b"])
        apply_mod(k, "SUBSURF", subdivision_type="SIMPLE", levels=1, render_levels=1)
        k.data.polygons.foreach_set("use_smooth", [False] * len(k.data.polygons))
        o.append(displace_(k, .8, 4, i))
        o.append(tu(P[4:34] + np.array((c, s, 0)) * np.interp(np.linspace(0, 1, 30), [0, .5, 1], [5.2, 4.4, 2.6])[:, None], [.3, .9, .9, .2], 6, "rune_b"))
    k = lathe([(.01, -16), (9.0, -2), (9.0, 3), (.01, 19)], 6, M["prisme"], smooth=False)
    o.append(place(k, (0, 0, 33), (0, 0, 20)))
    H0 = np.array((0, 0, 33.))
    for R, e, h, m, r, nd in ((39, 2.6, 3.4, "or_", (62, 0, 28), 16), (31.5, 2.2, 2.8, "acier_b", (118, 14, -20), 12), (24.5, 1.8, 2.4, "bronze_", (84, 38, 50), 10)):
        q = [bague_plate(R, e, h, m)]
        for i in range(nd):                                 # crans et chiffres graves
            a = i * 2 * PI / nd
            c, s = math.cos(a), math.sin(a)
            if i % 4 == 0:
                q.append(tu([(c * (R + e - .5), s * (R + e - .5), 0), (c * (R + e + 2), s * (R + e + 2), 0), (c * (R + e + 6), s * (R + e + 6), 0)], [2.4, 2.2, .1], 4, m, lisse=False))
            else:
                q.append(place(H.blob((0, 0, 0), (.9, .9, h * .62), "rune_b", sub=2), (c * (R + e * .98), s * (R + e * .98), 0)))
        tr(q, ((0, 0, 0), r, 1), (tuple(H0), (0, 0, 0), 1))
        o += q
    TR = (((0, 0, -20), (0, 0, 0), 1), ((0, 0, 0), (-14, 0, 0), 1), ((2, 0, 2), (0, 42, 0), 1.0))
    tr(o, *TR)
    c3 = place_pts(np.array([(0., 0, 33)]), *TR)[0]
    point(c3, (.25, .6, 1), 26, 5)
    vue(56, 32)
    lumiere((1, .95, .86), 3.1, (.30, .55, 1), 8, (1, .62, .30), 7, (.085, .095, .155), dc=(-.55, -.55, .72))
    im = ombrage(photo(o, 72), -60, .35)
    c = pt((0, 0, 33), *TR)
    T = Toile()
    decor(T, (.22, .50, 1), (.35, .30, 1), 173, 1.2, tuple(c), .75, ray=.5)
    halo(T, c, .55, (.20, .50, 1.5), .75, 1.5)
    sujet(T, im, (.8, 1.4, 2.7), (2.4, 1.4, .6), 1.25, .85, 1.1)
    halo(T, c, .20, (.5, 1.1, 2.4), .75, 1.5)
    halo(T, c + (-.02, .05), .045, (2.2, 2.6, 3.0), .9, 1.2)
    etincelles(T, 30, c, .85, (.40, .72, 1), 4, None, .5, .005, .035, 2.0, .45)
    fini(T, "I173")


def buste(v):
    """Volume d'un torse d'armure."""
    g = v.new()
    g.add(ell((0, 0, 16), (25, 15.5, 25)))
    g.add(ell((0, -.5, -14), (19.5, 12.5, 24)), 8)
    g.add(ell((0, 0, -36), (24, 15.5, 11)), 8)
    g.add(mir(ell((9.5, -8, 20), (11.5, 8.5, 11.5))), 5)
    g.add(mir(limb([(6, 1, 37), (16, 1, 35), (24, 1, 31)], [7.5, 8.0, 7.5])), 6)
    return g


def bords_buste(v, bas=-36, rc=15, zc=47):
    """Regions du torse : (dedans, encolure, emmanchures)."""
    a = np.abs(v.X)
    cou = np.sqrt(v.X ** 2 + ((v.Z - zc) / 1.15) ** 2) - rc
    emm = np.sqrt((a - 36) ** 2 + ((v.Z - 14) * .75) ** 2) - 14.5
    return np.maximum(np.maximum(-cou, -emm), bas - v.Z), cou, emm


def normales(v, D, P):
    """Normale du champ D aux points P."""
    P, h = np.asarray(P, np.float32), v.h * 1.5
    n = np.stack([v.at(D, P + np.eye(3, dtype=np.float32)[i] * h) - v.at(D, P - np.eye(3, dtype=np.float32)[i] * h) for i in range(3)], 1)
    return n / (np.linalg.norm(n, axis=1)[:, None] + 1e-6)


def pique(p, d, l, r, mat, courbe=(0, 0, 0), seg=9):
    """Longue epine effilee, legerement cannelee."""
    p, d = np.asarray(p, float), np.asarray(d, float)
    d = d / np.linalg.norm(d)
    c = np.asarray(courbe, float) * l
    return tu([p - d * r, p + d * l * .30 + c * .05, p + d * l * .65 + c * .35, p + d * l + c], [r * 1.05, r * .86, r * .46, .05], seg, mat, 22)


def i179():
    """Ceinture-fusee : cercle d'acier articule, trois tuyeres qui crachent."""
    base()
    ferre("acier_n", (.150, .165, .205), .30, clair=(.78, .84, .95), ao=6)
    ferre("acier_s", (.045, .050, .068), .40, ao=6)
    dore("cuivre_", (.62, .190, .055), .34, clair=(1, .56, .28), arete=.7)
    dore("laiton_", (.52, .29, .080), .30)
    lumi("feu_l", (1.0, .34, .05), 3.0)
    gemme("reac", (.45, .05, .0), (1.0, .36, .03), (1, .85, .45), 3.2, .08, .05, .4)
    v = Vol((-54, -42, -20), (54, 40, 22), .62)
    an = np.arctan2(v.X, -v.Y / .72)
    C = B(v, (np.sqrt(v.X ** 2 + (v.Y / .72) ** 2) - 43) * .85)
    o = [plaque(v, C, -2.6, -.4, np.abs(v.Z) - 9.5, "acier_s", 9000)]
    for i in range(16):                                     # maillons d'acier articules
        a = i * PI / 8 + PI / 16
        w = np.abs((an - a + PI) % (2 * PI) - PI) * 43
        o.append(plaque(v, C - .6 * np.clip(1 - w / 8, 0, 1), -.4, 2.6, np.maximum(np.abs(v.Z) - 10.5, w - 7.4), "acier_n", 2600, 1.0))
    for z in (-8.2, 8.2):
        o.append(filet(v, C, 2.8, v.Z - z, 1.0, "laiton_", 9000))
    for i in range(16):
        a = i * PI / 8 + PI / 16
        d = (math.sin(a) / .72, -math.cos(a), 0)
        d = np.array(d) / np.linalg.norm(d)
        Q = v.onto(C, [(0, 0, 0)], tuple(d), 2.8, 60)[0]
        o.append(boulon(tuple(Q), 1.7, "laiton_", d))
    jets = []
    for a in (-50, 0, 50):                                  # tuyeres
        a = math.radians(a)
        d = np.array((math.sin(a), -math.cos(a), 0))
        Q = v.onto(C, [(0, 0, 0)], tuple(d), 2.4, 60)[0]
        u = d * .80 + np.array((0, 0, -.62))
        u /= np.linalg.norm(u)
        q = [lathe([(7.0, -2), (8.6, 0), (8.6, 4), (6.6, 6), (6.0, 8), (7.4, 10), (7.4, 11.5), (6.4, 12.5)], 40, M["acier_n"], cap=False),
             lathe([(5.4, 11), (6.6, 14), (9.4, 20), (12.6, 26), (13.8, 28.5), (13.2, 29.6), (12.0, 28.5), (8.4, 20.5), (5.2, 13)], 48, M["cuivre_"], cap=False),
             lathe([(.01, 15), (5.2, 14.5), (6.6, 16.5)], 32, M["feu_l"], cap=False)]
        for z, r in ((17, 8.4), (21.5, 10.7)):
            t = np.linspace(0, 2 * PI, 49)
            q.append(tu(np.stack([np.cos(t) * r, np.sin(t) * r, 0 * t + z], 1), .75, 7, "laiton_"))
        for i in range(8):
            t = i * PI / 4
            q.append(tu([(math.cos(t) * 6.6, math.sin(t) * 6.6, 12), (math.cos(t) * 9.8, math.sin(t) * 9.8, 19), (math.cos(t) * 13.4, math.sin(t) * 13.4, 27)], [.7, .8, .5], 5, "acier_s", 10))
        for k in q:
            o.append(vers(k, tuple(Q - d * 1.5), u))
        o.append(vers(bague_plate(11.4, 1.9, 1.6, "acier_n", 12), tuple(Q + d * .4), d))
        jets.append((Q + u * 27, u))
    for a in (-25, 25):                                     # reservoirs rouges entre les tuyeres
        a = math.radians(a)
        d = np.array((math.sin(a), -math.cos(a), 0))
        Q = v.onto(C, [(0, 0, 0)], tuple(d), 5.4, 60)[0]
        k = [H.blob((0, 0, 0), (4.6, 4.6, 9.6), "reac", sub=4)] + [place(bague(s * 6.6, 4.4, 1.6, "laiton_"), (0, 0, 0)) for s in (1, -1)]
        o += pose(k, tuple(Q))
    TR = (((0, 0, 14), (0, 0, 9), 1.0), ((0, 0, 0), (0, 7, 0), .84))
    tr(o, *TR)
    for p, u in jets:
        q = place_pts(np.array([p, p + u * 6]), *TR)
        point(q[1], (1, .38, .08), 16, 5)
    vue(53, 34, 22, 0, (0, -8, 0))
    lumiere((1, .95, .88), 2.7, (1, .50, .18), 7, (.45, .68, 1), 4.5, (.080, .080, .105), dc=(-.55, -.55, .72))
    im = ombrage(photo(o, 72), -90, .20)
    T = Toile()
    decor(T, (1, .42, .10), (.16, .32, .75), 179, 1.05, (0, -.25), .85)
    L = []
    for p, u in jets:
        a, b = pt(p, *TR), pt(p + u * 20, *TR)
        L.append((a, b - a))
    for i, (a, u) in enumerate(L):
        halo(T, a + u * .5, .42, (1.2, .32, .05), .55, 1.5)
    sujet(T, im, (2.4, 1.1, .45), (.9, 1.4, 2.4), 1.35, .85, 1.1)
    for i, (a, u) in enumerate(L):                          # jets : gaine de feu, coeur blanc-bleu
        n = np.linalg.norm(u)
        d = math.degrees(math.atan2(u[1], u[0]))
        u = u / n
        l = (.80, .62, .80)[i]
        w = np.array((-u[1], u[0]))
        F_ = [([a - u * .06, a + u * l * .35, a + u * l * .7 + w * .02, a + u * l], [.150, .165, .10, .004])]
        feu(T, F_ + langues(a - u * .02, d, 7, l * .95, .085, .16, 4 + i, .12, .05), FEU, 3 + i, .07, 1.05, 3.0, .45, .6)
        I, t, _ = trait([a - u * .06, a + u * l * .30, a + u * l * .62], [.085, .075, .004], 14)
        T.ajoute(np.clip(I, 0, 1) ** 1.1 * (1 - .5 * t) * 1.2, (1.6, 1.5, 1.3))
        halo(T, a, .14, (2.4, 1.3, .4), .7, 1.4)
    etincelles(T, 60, (0, -.35), 1.1, FEU, 5, -90, .7, .006, .07, 2.2)
    fini(T, "I179")


def i180():
    """Actualiseur : cube d'energie bleue tenu par des aretes d'or."""
    base()
    dore(c=(.70, .33, .050), arete=.45, ar=.5, clair=(1.0, .74, .28), grain=.2, rayures=.08, creux=.7, ao=3, lo=.7, hi=1.3)
    ferre("acier_s", (.040, .055, .100), .30, ao=6, clair=(.35, .55, .95))
    gemme("energie", (.002, .018, .20), (.012, .16, .80), (.10, .62, 1), 1.5, .055, .05, .9)
    lumi("glyphe", (.45, .90, 1.0), 2.2)
    R = 25.0
    o = [bosse_(place(block(R * 2 - 7, R * 2 - 7, R * 2 - 7, 3, M["energie"], 14, .5), (0, 0, -R + 3.5)), .8, 7)]
    for ax in range(3):                                     # douze aretes
        for s in (1, -1):
            for t in (1, -1):
                k = place(block(6.4, 6.4, 2 * R - 14, 4 + ax, M["or_"], 8, .35), (0, 0, -R + 7))
                n = place(block(3.0, 7.4, 13, 5 + ax, M["acier_s"], 6, .4), (0, 0, -6.5))
                for q in (k, n):
                    V = getV(q) + np.array((s * R, t * R, 0))
                    setV(q, np.roll(V, ax, 1))
                    o.append(q)
                m = place(block(7.4, 3.0, 13, 6 + ax, M["acier_s"], 6, .4), (0, 0, -6.5))
                setV(m, np.roll(getV(m) + np.array((s * R, t * R, 0)), ax, 1))
                o.append(m)
    for x in (1, -1):                                       # coins massifs, legerement dejointes
        for y in (1, -1):
            for z in (1, -1):
                c = np.array((x, y, z)) * (R + 1.6)
                k = place(block(14, 14, 14, 9 + x + 3 * y + z, M["or_"], 12, .7), (0, 0, -7))
                P = cut(getV(k), (x, y, z), 9.4, .2)
                setV(k, P + c)
                o.append(k)
                o.append(vers(lathe([(.01, 2.4), (2.4, .8), (3.6, -1)], 6, M["glyphe"], smooth=False), tuple(c + np.array((x, y, z)) * 5.3), (x, y, z)))
    for n_ in ((0, -1, 0), (1, 0, 0), (0, 0, 1), (-1, 0, 0)):       # deux fleches qui se poursuivent sur chaque face
        f = []
        for h in (0, 180):
            a = np.radians(np.linspace(18, 138, 26) + h)
            f.append(tu(np.stack([np.cos(a) * 12.5, np.sin(a) * 12.5, 0 * a], 1), np.interp(np.linspace(0, 1, 26), [0, .3, 1], [.4, 1.6, 1.9]), 8, "glyphe"))
            e = math.radians(150 + h)
            c, tg = np.array((math.cos(e) * 12.5, math.sin(e) * 12.5)), np.array((-math.sin(e), math.cos(e)))
            w = np.array((math.cos(e), math.sin(e)))
            t = [c - tg * 2 - w * 6.0, c + tg * 8.0 - w * 1.5, c - tg * 2 + w * 6.0]
            V = [(*q, z) for z in (-1.4, 1.4) for q in t]
            f.append(mesh("pointe", V, [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], M["glyphe"], False))
        f.append(lathe([(.01, 2.2), (3.0, .4), (3.6, -1)], 4, M["glyphe"], smooth=False))
        for q in f:
            o.append(vers(q, tuple(np.array(n_) * (R - 2.6)), n_))
    TR = (((0, 0, 0), (0, 0, 38), .98), ((0, 0, 0), (0, 10, 0), 1))
    tr(o, *TR)
    vue(56, 32, 27)
    lumiere((1, .92, .78), 3.2, (1, .70, .30), 5, (1, .76, .38), 6, (.095, .085, .100), dc=(-.45, -.50, .85))
    im = ombrage(photo(o, 72), -70, .25)
    T = Toile()
    decor(T, (.10, .55, 1), (.08, .22, .80), 180, 1.1, (0, 0), .80, "rayons")
    rayons(T, (0, 0), (.25, .85, 1.7), .55, 3, 6, 1.1)
    B1 = (.18, .70, 1.0)
    arc(T, (0, 0), .97, 200, 352, .17, B1, .86, 12, 3, .9, .9, .75)
    arc(T, (0, 0), .97, 20, 172, .17, B1, .86, 12, 5, .9, .9, .75)
    for a in (355, 175):                                    # pointes des deux fleches qui tournent autour
        q, e, i_ = math.radians(a), .86, math.radians(12)
        x, y = math.cos(q) * .90, math.sin(q) * .90 * e
        p = np.array((x * math.cos(i_) - y * math.sin(i_), x * math.sin(i_) + y * math.cos(i_)))
        d = np.array((-math.sin(q + i_), math.cos(q + i_)))
        I, t, _ = trait([p - d * .10, p + d * .16], [.13, .004], 8)
        T.ajoute(rampe(np.clip(I, 0, 1), teinte(B1)) * .8)
    halo(T, (0, 0), .70, (.08, .45, 1.4), .50, 1.6)
    sujet(T, im, (2.0, 1.5, .8), (2.2, 1.7, .9), 1.12, .85, 1.1, .7, .7)
    halo(T, (0, .02), .40, (.08, .50, 1.8), .18, 1.6)
    g = np.random.default_rng(4)
    for i in range(5):
        a = g.uniform(0, 2 * PI)
        foudre(T, (math.cos(a) * .30, math.sin(a) * .30), (math.cos(a + .3) * .86, math.sin(a + .3) * .82), B1, .006, 20 + i, 1, .16, .55, (.85, 1, 1))
    etincelles(T, 40, (0, 0), 1.15, (.3, .85, 1), 5, None, .5, .0055, .045, 2.0, .55)
    fini(T, "I180")


def i182():
    """Cotte d'epines : cuirasse noire herissee, dressee devant une lueur de ronce."""
    base()
    ferre("noir_f", (.040, .044, .054), .30, clair=(.36, .46, .42), ao=8, relief=.15, arete=.8)
    ferre("epine_n", (.012, .013, .017), .20, clair=(.10, .14, .12), lo=.5, hi=2.0, ao=4, ar=.4, rayures=.1, relief=.1)
    dore("bronze_", (.40, .22, .075), .33, patine=(.05, .14, .07), seuil=.35)
    lumi("ronce_l", (.45, 1.0, .20), 2.2)
    v = Vol((-46, -25, -50), (46, 25, 50), .7)
    D = (buste(v).D + bruit_v(v, 8, .7, 3)).astype(np.float32)
    R, cou, emm = bords_buste(v)
    a = np.abs(v.X)
    o = [plaque(v, D, -2.4, -.6, R + .6, "noir_f", 9000)]
    zp = 9.0 - .20 * a                                      # deux pectoraux, un sternum, quatre lames de ventre
    st = a - np.interp(v.Z, [4, 20, 40], [1.5, 4.0, 6.5])
    o.append(plaque(v, D - 1.2 * np.clip((a - 3) / 9, 0, 1), -.5, 2.0, np.maximum(np.maximum(R + 1.6, zp - v.Z), -st + .5), "noir_f", 16000, 1.2))
    o.append(plaque(v, D - np.clip(4 - a, 0, 4) * .5, -.3, 2.6, np.maximum(np.maximum(st, R + 1.6), 2 - v.Z), "bronze_", 5000, .8))
    for i in range(4):
        z1 = 10.0 - i * 10.8 - .18 * a - 1.5 * np.cos(np.minimum(a, 9) * .35)
        Q = (D - .8 - np.clip((z1 - v.Z) / 11, 0, 1) * 2.4).astype(np.float32)
        o.append(plaque(v, Q, -.4, 1.4, np.maximum(np.maximum(R + 1.4, v.Z - z1), z1 - 12.2 - v.Z), "noir_f", 8000, .9))
        o.append(filet(v, Q, 1.5, z1 - 12.0 - v.Z, .75, "bronze_", 4000, R + 1.8))
        o.append(filet(v, D, .4, v.Z - z1 - .5, .8, "ronce_l", 3000, R + 2.5))
    for F_ in (cou, emm):
        o.append(v.mesh(smax(bead(D - .8, B(v, F_ - .9), 1.7), B(v, -38 - v.Z), .3).astype(np.float32), M["bronze_"], 9000))
    for z, l in ((33, 0), (24, 24), (15, 30), (5, 26), (-6, 24), (-17, 21), (-28, 18)):      # crete centrale
        if l:
            P = v.onto(D, [(0, 0, z)], (0, -1, 0), 2.0)
            o.append(pique(P[0], (0, -1, .55), l, 2.6, "epine_n", (0, 0, .25)))
    for s in (1, -1):
        for x, z, l, r in ((11, 27, 20, 2.3), (20, 22, 22, 2.3), (11, 16, 18, 2.1), (20, 12, 21, 2.1), (11, 0, 17, 2.0), (18, -4, 24, 2.2), (11, -12, 16, 1.9), (18, -16, 24, 2.2), (12, -24, 16, 1.9), (20, -29, 24, 2.3)):
            P = v.onto(D, [(s * x, 0, z)], (0, -1, 0), 1.6)
            n = normales(v, D, P)[0]
            o.append(pique(P[0], n + (s * (.25 + .02 * x), 0, .42), l, r, "epine_n", (s * .06, 0, .20)))
        w = Vol((s * 40 - 24, -20, 10), (s * 40 + 24, 20, 54), .6)      # epauliere a trois lames
        E = w.full(ell((s * 32, 1, 27), (17, 15.5, 16)))
        for i in range(3):
            z1 = 46 - i * 8.5 - (w.X * s - 32) * .30
            Q = (E - 1.0 - (2 - i) * 1.1 - np.clip((z1 - w.Z) / 10, 0, 1) * 1.6).astype(np.float32)
            reg = np.maximum(np.maximum(w.Z - z1, z1 - 11.0 - w.Z), 17 - w.X * s)
            o.append(plaque(w, Q, -.8, 1.1, reg, "noir_f", 5000, .9))
            o.append(filet(w, Q, 1.2, z1 - 10.8 - w.Z, .7, "bronze_", 2500, 17.5 - w.X * s))
        for (x, y, z), d, l, r in (((30, -3, 43), (.18, -.10, 1), 41, 4.0), ((40, -4, 38), (.75, -.15, .80), 38, 3.7), ((46, -5, 28), (1, -.2, .25), 33, 3.2), ((34, -13, 34), (.45, -.8, .75), 28, 3.0), ((41, -12, 25), (.85, -.7, .25), 24, 2.7), ((22, -8, 42), (-.05, -.35, 1), 26, 2.9)):
            o.append(pique((s * x, y, z), (s * d[0], d[1], d[2]), l, r, "epine_n", (-s * .10, 0, .16)))
    TR = (((0, 0, -2), (0, 0, 0), .80), ((0, 0, 0), (3, 0, 20), 1), ((-1, 0, -1), (0, 4, 0), 1))
    tr(o, *TR)
    vue(54, 32, 2)
    lumiere((1, .98, .92), 3.0, (.45, 1, .30), 5, (.60, .95, .75), 5, (.060, .075, .065), dc=(-.60, -.55, .70))
    im = photo(o, 72)
    T = Toile()
    decor(T, (.42, .95, .22), (.12, .42, .22), 182, 1.0, (0, .05), .85, "rayons")
    halo(T, (0, .05), .88, (.42, 1.15, .14), 1.0, 1.9)
    rayons(T, (0, .05), (.55, 1.4, .22), .7, 6, 6, 1.05)
    fumee(T, sstep(.55, 1.05, np.hypot(X, Y) + .2 * bruit(X * 2, Y * 2, 3, 4)) * .8, (.006, .014, .008), (.05, .14, .05), 5, 2.2, (-.4, .8), .75)
    sujet(T, im, (.8, 2.0, .7), (1.0, 2.0, 1.2), 1.35, .40, 1.2, .7, .7)
    etincelles(T, 20, (0, 0), 1.05, (.55, 1, .3), 4, 90, .9, .005, .03, 1.8, .4)
    fini(T, "I182")


def i183():
    """Cape solaire : or liquide sur les epaules, flammes a l'ourlet, un soleil pour fermoir."""
    base()
    nacre("nacre", 1.1, .38)
    dore()
    gemme("soleil_", (.60, .10, .0), (1.0, .50, .05), (1, .95, .60), 3.4, .09, .05, .4)
    n, m = 60, 181
    pr = spline([(10, 43, 0), (15, 40, 0), (23, 33, 0), (27, 22, 0), (30, 4, 0), (36, -18, 0), (46, -44, 0)], n)[:, :2]

    def nappe(d, ouv0, ouv1, dz=0.0, p0=.05, p1=.25):
        G = np.zeros((n, m, 3))
        for i in range(n):
            t = i / (n - 1)
            a = np.linspace(-1, 1, m) * np.radians(180 - (ouv0 + (ouv1 - ouv0) * t ** 1.2))
            f = np.cos(a * 7 + .9 * np.sin(a * 2) + t * 1.4) + .45 * np.cos(a * 13 + 1.7 + t * 2)
            Q = (pr[i, 0] + d) * (1 + (p0 + p1 * sstep(.05, .75, t)) * f)
            G[i] = np.stack([np.sin(a) * Q + 20 * t ** 1.7 + 5 * np.sin(t * 5) * t, np.cos(a) * Q * .74 + 2, pr[i, 1] - 5 * np.cos(a * 5 + 1) * t ** 3 + 9 * np.sin(a) * t ** 2 + dz], 1)
        return G

    def teins(q, sombre=1.0):
        V = getV(q)
        t = np.clip((44 - V[:, 2]) / 88, 0, 1)
        c = np.stack([np.interp(t, [0, .35, .70, 1], [(.30, .66, .95, 1.0)[k_] if i == 0 else (.040, .170, .300, .66)[k_] if i == 1 else (.010, .016, .020, .12)[k_] for k_ in range(4)]) for i in range(3)], 1)
        fl = fbm(np.c_[V[:, 0] / 9, V[:, 1] / 9, V[:, 2] / 26], 4, 5)      # langues claires tissees dans l'etoffe
        c = c * (1 + .9 * np.clip(fl, -.5, .6))[:, None] * sombre
        set_col(q, "peint", np.c_[np.clip(c, 0, 1), (.01 + .42 * t ** 3.5 + .10 * sstep(.15, .4, fl)) * sombre ** 2])
        return q
    G0 = nappe(0, 10, 34)
    o = [teins(cloth(G0, "nacre", None, thick=1.0)), teins(cloth(nappe(-1.9, 11, 35, .4), "nacre", None, thick=.6), .42)]
    for k in (0, -1):                                       # galons d'or sur les bords ouverts
        o.append(tu(G0[:, k] + (0, -.6, 0), np.interp(np.linspace(0, 1, n), [0, .8, 1], [1.6, 1.4, .3]), 9, "or_"))
    G = np.zeros((14, 90, 3))                               # grand col dresse
    for i in range(14):
        t = i / 13
        a = np.linspace(-1, 1, 90) * math.radians(166 - 34 * t)
        Q = 10.4 + 9.5 * t ** 1.5 + .7 * np.cos(a * 7) * t
        G[i] = np.stack([np.sin(a) * Q, np.cos(a) * Q * .82 + 2, 40 + 17 * t - 4 * t ** 3 + 4.5 * t * np.abs(np.sin(a * .5)) ** 5], 1)
    o.append(teins(cloth(G, "nacre", None, thick=1.1)))
    o.append(tu(G[-1], 1.5, 9, "or_"))
    for s in (1, -1):                                       # epaulieres en rayons
        for i in range(5):
            a = math.radians(-6 + i * 24)
            d = np.array((s * math.cos(a), -.25, math.sin(a)))
            p = np.array((s * 20, -10, 33.))
            o.append(tu([p, p + d * 8, p + d * (20 - abs(i - 2) * 1.5)], [3.4, 3.0, .1], 4, "or_", 12, False))
        o.append(H.blob((s * 20, -11, 33), (5.6, 4.4, 5.6), "or_", sub=4))
        o.append(H.blob((s * 20, -14.4, 33), (3.0, 2.2, 3.0), "soleil_", sub=3))
        o.append(tu([(s * 18, -13, 32), (s * 10, -16.5, 26), (0, -17.5, 25)], 1.1, 8, "or_", 20))
    c = np.array((0, -17.0, 27.0))                          # le soleil du fermoir
    o.append(place(lathe([(7.0, 0), (9.6, 1.0), (9.2, 3.0), (6.6, 3.4), (5.8, 1.6)], 48, M["or_"], cap=False), tuple(c), (90, 0, 0)))
    o.append(H.blob(tuple(c + (0, -2.0, 0)), (6.6, 4.0, 6.6), "soleil_", sub=4))
    js = o[-1]
    for i in range(12):
        a = i * PI / 6
        d = np.array((math.cos(a), 0, math.sin(a)))
        o.append(tu([c + d * 8.6, c + d * 11.5 + (0, -.8, 0), c + d * (20 if i % 2 == 0 else 15.5)], [1.9, 2.1, .1], 4, "or_", 10, False))
    TR = (((-9, 0, -2), (0, 0, 0), .90), ((0, 0, 0), (6, 0, -20), 1), ((-1, 0, 0), (0, -5, 0), 1))
    tr(o, *TR)
    prof = place_pts(G0[-1][::4], *TR)[:, 1]
    vue(55, 32, 2)
    bas = proj(place_pts(G0[-1][::4], *TR))
    lumiere((1, .93, .80), 3.0, (1, .42, .10), 9, (1, .72, .30), 8, (.110, .075, .070), dc=(-.55, -.55, .72))
    im = ombrage(photo(o, 72), 100, .30, .0, 1.0)
    T = Toile()
    decor(T, (1, .34, .06), (.60, .14, .20), 183, .95, (.05, -.1), .90)
    e = pt(tuple(c), *TR)
    rayons(T, e, (1.4, .60, .12), .55, 5, 5, 1.1)
    g = np.random.default_rng(3)
    L = []
    for i, p in enumerate(bas):                             # flammes derriere, puis devant l'ourlet
        u = np.array((.55 + g.normal() * .25, .95)) * g.uniform(.35, .70)
        if prof[i] > 0:
            L.append(([p - (0, .12), p + u * .35 - (.04, 0), p + u * .7 + (.03, 0), p + u], [.12, .13, .07, .004]))
    feu(T, L, FEU, 4, .11, .8, 2.4, .5, .6)
    sujet(T, im, (2.6, 1.0, .25), (2.8, 1.7, .5), 1.12, .85, 1.3)
    L = []
    for i, p in enumerate(bas):
        if prof[i] <= 6:
            halo(T, p, .13, (1.5, .42, .05), .20, 1.5)
            for _ in range(2):
                u = np.array((.45 + g.normal() * .35, .9)) * g.uniform(.12, .46)
                b = p + (g.normal() * .04, -.06)
                L.append(([b - (0, .12), b + u * .35 - (.05, 0), b + u * .7 + (.03, 0), b + u], [.075, .085, .045, .003]))
    feu(T, L, FEU, 9, .10, 1.0, 2.6, .85, .6)
    halo(T, e, .22, (2.0, 1.0, .25), .55, 1.5)
    halo(T, e, .06, (2.6, 2.0, 1.1), .8, 1.3)
    etincelles(T, 55, (.1, -.6), 1.4, FEU, 6, 78, .55, .0055, .05, 2.2)
    fini(T, "I183")


def i184():
    """Eclat creux : une lanterne eventree, la lumiere vive s'en echappe."""
    base()
    ferre("fer_l", (.085, .095, .100), .42, patine=(.09, .13, .10), seuil=.40, ao=6, clair=(.48, .58, .56))
    dore("laiton_", (.40, .25, .085), .34, patine=(.06, .20, .14), seuil=.40)
    gemme("eclat", (.10, .60, .30), (.45, 1.0, .62), (1, 1, 1), 4.2, .08, .05, .35)
    gemme("vitre", (.02, .16, .10), (.10, .55, .32), (.70, 1, .82), 1.5, .10, .05, .6)
    lumi("fente_l", (.70, 1.0, .78), 3.0)
    o = [lathe([(.01, -43), (12, -43), (14, -41), (22, -39), (24, -36), (24, -33), (20, -31), (19, -28), (16, -27), (.01, -27)], 6, M["fer_l"], smooth=False),
         lathe([(17, 20), (25, 20), (27.5, 22), (26, 25), (17, 31), (11, 37), (9.5, 41), (11, 43), (9, 46), (4, 48), (.01, 49)], 6, M["fer_l"], smooth=False)]
    for q in o:
        apply_mod(q, "BEVEL", width=.7, segments=2, limit_method="ANGLE")
        apply_mod(q, "SUBSURF", subdivision_type="SIMPLE", levels=3, render_levels=3)
        displace_(q, .7, 5, 3)
    for i in range(6):
        a = i * PI / 3
        c, s = math.cos(a), math.sin(a)
        if i != 4:                                          # un montant a cede
            o.append(tu([(c * 20.5, s * 20.5, -31), (c * 20.8, s * 20.8, -5), (c * 21.5, s * 21.5, 21)], [2.4, 2.0, 2.4], 6, "fer_l", 14))
        else:
            o.append(tu([(c * 20.5, s * 20.5, -31), (c * 21.5, s * 21.5, -18), (c * 27, s * 27, -8), (c * 30, s * 34, -4)], [2.4, 2.2, 1.7, .4], 6, "fer_l", 14))
            o.append(tu([(c * 21.5, s * 21.5, 21), (c * 23, s * 23, 12), (c * 28, s * 27, 6)], [2.4, 1.9, .3], 6, "fer_l", 14))
        o.append(horn([(c * 25, s * 25, 22), (c * 31, s * 31, 25), (c * 32, s * 32, 33)], 2.4, .15, "laiton_", 14, 8))
        o.append(H.blob((c * 22.5, s * 22.5, -35), (2.6, 2.6, 2.6), "laiton_", sub=3))
    for z, r in ((-30, 20.5), (20.5, 23.5), (41.5, 11.5)):
        t = np.linspace(0, 2 * PI, 7)
        o.append(tu(np.stack([np.cos(t) * r, np.sin(t) * r, 0 * t + z], 1), 1.4, 7, "laiton_", 6 * 4 + 1 if 0 else None))
    t = np.linspace(0, 2 * PI, 40)                          # anneau
    o.append(tu(np.stack([np.cos(t) * 7.5, 0 * t, 55 + np.sin(t) * 7.5], 1), 1.8, 10, "laiton_"))
    g = np.random.default_rng(6)

    def bris(face, poly_, dec=(0, 0, 0), r=(0, 0, 0)):      # morceau de vitre sur une face (repere : largeur, hauteur)
        q = relief(poly_, .6, "vitre", 1.0, .45, faces=900, base_=.35)
        q.data.polygons.foreach_set("use_smooth", [False] * len(q.data.polygons))
        c = np.mean(poly_, 0)
        place(q, (-c[0], 0, -c[1]))
        place(q, (c[0], 0, c[1]), r)
        place(q, (0, -17.6, 0))
        place(q, tuple(dec), (0, 0, face * 60 + 30))
        return q
    H_ = 19.5
    for f in (1, 2, 3, 4):                                  # vitres du fond et des cotes, entieres
        o.append(bris(f, [(-9.4, -29), (9.4, -29), (9.6, H_), (-9.6, H_)]))
    for P in ([(-9.4, -29), (3, -29), (-2, -19), (-9.4, -10)], [(-9.6, H_), (-9.4, 2), (-3, 9), (1, H_)], [(9.4, -29), (9.5, -8), (5, -17), (5.5, -29)], [(9.6, H_), (4, H_), (6, 8), (9.6, 4)]):
        o.append(bris(-1, P))
    for P in ([(-9.4, -29), (9.4, -29), (9.4, -20), (0, -14), (-9.4, -21)], [(-9.6, H_), (-9.4, 6), (-4, 12), (3, 4), (9.6, 13), (9.6, H_)]):
        o.append(bris(0, P))
    ec = []
    for i in range(15):                                     # les eclats volent
        a = g.uniform(-PI * .95, .25)
        s = g.uniform(4, 11)
        P = [(-s * .5, -s * g.uniform(.5, 1)), (s * g.uniform(.3, .6), -s * .3), (s * .1, s * g.uniform(.6, 1.1))]
        q = relief(P, .7, "vitre", 1.0, .4, faces=500, base_=.35)
        q.data.polygons.foreach_set("use_smooth", [False] * len(q.data.polygons))
        d = g.uniform(27, 50)
        ec.append(place(q, (math.cos(a) * d * .95, -26 + g.uniform(-12, 8), -6 + math.sin(a * 1.0 + .8) * d * .8), tuple(g.uniform(-60, 60, 3))))
    k = [place(taille(40, 8.5, 5, "eclat"), (0, 0, -5), (0, 8, 0)), place(taille(22, 5.0, 8, "eclat", 4), (-7, -3, -17), (0, -24, 0)), place(taille(18, 4.6, 9, "eclat", 4), (8, -2, -19), (8, 26, 0))]
    TR = (((0, 0, -3), (0, 0, 8), .98), ((0, 0, 0), (4, 0, 0), 1), ((0, 0, 0), (0, 13, 0), .97))
    tr(o + ec + k, *TR)
    c3 = place_pts(np.array([(0., 0, -6)]), *TR)[0]
    point(c3 + (0, -12, 0), (.60, 1, .72), 26, 6)
    point(c3 + (0, 4, 8), (.60, 1, .72), 20, 6)
    vue(56, 32, 4)
    lumiere((.95, 1, .95), 3.1, (.30, 1, .60), 8, (.45, .75, 1), 7, (.070, .095, .095), dc=(-.60, -.50, .72))
    im = photo(o + k + ec, 72)
    c = pt((0, 0, -6), *TR)
    T = Toile()
    decor(T, (.32, 1, .55), (.08, .42, .42), 184, 1.05, tuple(c), .85)
    rayons(T, c, (.90, 1.8, 1.15), 1.1, 4, 6, 1.2)
    halo(T, c, .60, (.35, 1.4, .70), .65, 1.6)
    sujet(T, im, (.8, 2.3, 1.3), (.9, 1.7, 1.9), 1.30, .8, 1.1)
    halo(T, c, .34, (.90, 2.0, 1.25), .60, 1.7)
    halo(T, c + (0, .02), .13, (2.6, 3.0, 2.7), .85, 1.6)
    r = np.random.default_rng(5)
    for a in (-128, -96, -62, -30, 20, 158, 205):           # lames de lumiere par les breches
        q = math.radians(a + r.normal() * 5)
        l = r.uniform(.75, 1.15)
        d = np.array((math.cos(q), math.sin(q)))
        w = np.array((-d[1], d[0])) * r.uniform(.05, .11)
        I, t, _ = trait([c + d * .08, c + d * l], [.012, r.uniform(.05, .10)], 10)
        T.ajoute(np.clip(I, 0, 1) ** 1.3 * (1 - t) ** 1.3 * .55, (.75, 1.8, 1.1))
    etincelles(T, 44, c, 1.2, (.55, 1, .70), 5, None, .5, .0055, .045, 2.1, .3)
    fini(T, "I184")


def i185():
    """Coeur gele : un coeur de glace bat dans le creux d'une cuirasse prise par le givre."""
    base()
    ferre("acier_g", (.060, .085, .150), .32, patine=(.50, .70, .92), seuil=.42, clair=(.60, .78, 1.0), ao=9)
    argente("argent", (.36, .43, .56), .26, patine=(.60, .78, .95), seuil=.35)
    gemme("glace_c", (.01, .12, .60), (.10, .52, 1.0), (.90, 1, 1), 2.6, .05, .06, .8)
    gemme("glace_p", (.04, .22, .60), (.25, .62, 1.0), (.95, 1, 1), 1.3, .06, .08, .8)
    matiere("noir_c", (.006, .010, .024), .9, 0)
    v = Vol((-48, -26, -50), (48, 25, 50), .66)
    D = (buste(v).D + bruit_v(v, 8, .8, 3)).astype(np.float32)
    R, cou, emm = bords_buste(v, -38)
    a = np.abs(v.X)
    zc = 5
    h = poly(v, coeur_2d(1.62) + (0, zc))
    h = np.where(v.Y < 0, h, 9)
    o = [plaque(v, D, -7.0, -5.0, np.maximum(R + 3, -9), "noir_c", 6000)]
    G = D - .9 * np.clip((a - 2) / 10, 0, 1) * (v.Z > 0)
    o.append(plaque(v, G, -1.6, 1.2, np.maximum(R, -h), "acier_g", 40000, 1.0))
    for i in range(3):                                      # lames du ventre
        z1 = -14.0 - i * 9.5 - .12 * a
        Q = (D - 1.6 - np.clip((z1 - v.Z) / 10, 0, 1) * 1.8).astype(np.float32)
        o.append(plaque(v, Q, -.6, 1.2, np.maximum(np.maximum(R + 1, -(h - 4)), np.maximum(v.Z - z1, z1 - 11 - v.Z)), "acier_g", 9000, .9))
    o.append(v.mesh(bead(D - 1.0, B(v, h - 1.4), 2.5).astype(np.float32), M["argent"], 16000))
    for F_ in (cou, emm):
        o.append(v.mesh(smax(bead(D - .8, B(v, F_ - .9), 1.8), B(v, -38 - v.Z), .3).astype(np.float32), M["argent"], 9000))
    for s in (1, -1):                                       # cotes d'acier qui agrippent le coeur
        for z, x1, dz in ((25, 7, -3), (11, 9, -1), (-3, 6.5, 2)):
            P = v.onto(D, [(s * 25, 0, z + 5), (s * 20, 0, z + 3)], (0, -1, 0), 2.4)
            o.append(tu([P[0], P[1] + (0, -1.5, 0), (s * (x1 + 6), -21.5, z + dz + 2), (s * x1, -21.5, z + dz)], [3.0, 3.2, 2.4, .2], 7, "argent", 22))
        w = Vol((s * 40 - 24, -20, 10), (s * 40 + 24, 20, 54), .6)
        E = w.full(ell((s * 32, 1, 27), (17, 15.5, 16)))
        for i in range(3):
            z1 = 46 - i * 8.5 - (w.X * s - 32) * .30
            Q = (E - 1.0 - (2 - i) * 1.1 - np.clip((z1 - w.Z) / 10, 0, 1) * 1.6).astype(np.float32)
            reg = np.maximum(np.maximum(w.Z - z1, z1 - 11.0 - w.Z), 17 - w.X * s)
            o.append(plaque(w, Q, -.8, 1.1, reg, "acier_g", 6000, .9))
            o.append(filet(w, Q, 1.2, z1 - 10.8 - w.Z, .8, "argent", 2500, 17.5 - w.X * s))
    c = relief(coeur_2d(1.42) + (0, zc), 11.5, "glace_c", .95, .7, rond=True, faces=360, base_=1.0, bosse=3.0)
    c.data.polygons.foreach_set("use_smooth", [False] * len(c.data.polygons))
    place(c, (0, -13.5, 0))
    o.append(c)
    g = np.random.default_rng(7)
    for i in range(20):                                     # aiguilles de glace autour du creux et sur les epaules
        t = i / 20
        q = (coeur_2d(1.68, 20) + (0, zc))[i]
        d = q - (0, zc)
        d = d / np.linalg.norm(d)
        o.append(place(cristal((0, 0, 0), g.uniform(1.6, 3.0), g.uniform(8, 17), (0, 0, 0), 4, "glace_p"), (q[0], -14.5, q[1]), (g.uniform(25, 50), math.degrees(math.atan2(d[0], d[1])), 0)))
    for x, z, l, w, r in ((-34, 42, 24, 4.4, -24), (-42, 34, 20, 3.8, -52), (-26, 43, 15, 3.2, -6), (34, 42, 24, 4.4, 24), (43, 33, 21, 3.8, 55), (27, 43, 16, 3.2, 8)):
        o.append(place(cristal((0, 0, 0), w, l, (0, 0, 0), 5, "glace_p"), (x, -4, z), (12, r, 0)))
    for x, l in ((-20, 9), (-13, 14), (-6, 10), (1, 17), (8, 11), (15, 15), (21, 8)):       # stalactites au bas
        P = v.onto(D, [(x, 0, -36)], (0, -1, 0), 1.0)[0]
        o.append(tu([P + (0, 0, 2), P + (0, 0, -l * .4), P + (0, 0, -l)], [2.2, 1.4, .08], 7, "glace_p", 14))
    TR = (((0, 0, 1), (0, 0, 0), .93), ((0, 0, 0), (4, 0, -17), 1), ((0, 0, -1), (0, -4, 0), 1))
    tr(o, *TR)
    point(place_pts(np.array([(0., -30, zc)]), *TR)[0], (.25, .60, 1), 14, 5)
    point(place_pts(np.array([(0., -12, zc)]), *TR)[0], (.25, .60, 1), 14, 5)
    vue(54, 32, 2)
    lumiere((.96, .98, 1), 3.1, (.25, .55, 1), 9, (.55, .85, 1), 8, (.060, .085, .155), dc=(-.55, -.55, .72))
    im = ombrage(photo(o, 72), -70, .30)
    e = pt((0, -18, zc), *TR)
    T = Toile()
    decor(T, (.22, .58, 1), (.10, .26, .75), 185, 1.05, tuple(e), .85)
    halo(T, e, .75, (.10, .42, 1.3), .50, 1.6)
    sujet(T, im, (.8, 1.6, 2.8), (1.0, 1.9, 2.8), 1.30, .85, 1.1)
    halo(T, e, .30, (.30, 1.0, 2.0), .60, 1.6)
    halo(T, e + (-.05, .07), .06, (2.0, 2.6, 3.0), .8, 1.3)
    brume(T, -.60, -1.05, (.02, .05, .12), (.35, .60, .95), 5, .8, 2.4)
    flocons(T, 46, 3)
    fini(T, "I185")


def nageoire(p, angles, L, mat, epine, y=0.0, n=22, m=9, seed=0, courbe=.12):
    """Nageoire : voile festonne tendu entre des rayons d'os, depuis p (x, z), angles en degres."""
    A = np.linspace(0, 1, (len(angles) - 1) * m + 1)
    an = np.radians(np.interp(A, np.linspace(0, 1, len(angles)), angles))
    l = np.interp(A, np.linspace(0, 1, len(L)), L)
    fe = np.abs(np.sin(A * (len(angles) - 1) * PI))
    V = []
    for r in np.linspace(.04, 1, n):
        q = r * l * (1 - .22 * fe * r ** 3)
        x, z = p[0] + np.cos(an) * q, p[1] + np.sin(an) * q
        V.append(np.stack([x, y + courbe * q ** 1.4 * .3 + fe * r * 1.6, z], 1))
    V = np.array(V)
    M_ = len(A)
    F = [(i * M_ + k, i * M_ + k + 1, i * M_ + M_ + k + 1, i * M_ + M_ + k) for i in range(n - 1) for k in range(M_ - 1)]
    o = [mesh_bande(V.reshape(-1, 3), F, mat, None, .7, 1)]
    for i in range(len(angles)):
        Q = V[:, i * m] + (0, -.6, 0)
        d = Q[-1] - Q[-2]
        Q = np.vstack([Q, Q[-1] + d * 1.6, Q[-1] + d * 3.0])
        o.append(tu(Q, np.linspace(1.6, .15, len(Q)), 8, epine))
    return o


def i181():
    """Masque abyssal : gueule de baudroie en bronze vert, son leurre devant."""
    base()
    dore("bronze_v", (.33, .215, .080), .34, patine=(.050, .300, .230), seuil=.60, clair=(.95, .72, .36), sombre=(.006, .022, .022), ao=9, relief=.4, ech=.055)
    matiere("ivoire_", (.62, .60, .46), .28, 0, lo=.45, hi=1.4, creux=.8, vernis=.6, ao=5, relief=.12, sombre=(.10, .07, .02))
    matiere("voile_n", (.030, .240, .215), .40, .1, lo=.40, hi=2.0, vernis=.5, relief=.3, ao=6, emis=.10)
    matiere("gorge_", (.010, .030, .036), .8, 0, creux=.9)
    lumi("oeil_v", (.35, 1.0, .70), 2.6)
    gemme("leurre", (.05, .50, .32), (.35, 1.0, .62), (.95, 1, .85), 3.4, .10, .05, .3)
    v = Vol((-46, -36, -48), (46, 28, 40), .62)
    g = v.new()
    g.add(ell((0, 4, 8), (31, 23, 24)))
    g.add(ell((0, -8, 7), (22, 17, 14)), 7)
    g.add(mir(ell((24, 3, -9), (10, 14, 16))), 6)
    g.add(mir(limb([(4, -24, 16), (13, -23, 23), (26, -9, 25), (33, 3, 22)], [3.0, 4.6, 4.2, .8], 24)), 3)      # arcades
    g.add(limb([(0, -20, 26), (0, -9, 33), (0, 8, 32)], [2.6, 3.6, 2.4], 18), 4)
    g.sub(ell((0, -24, -17), (24.5, 24, 15)), 2.0)          # la gueule
    g.sub(mir(ell((14.5, -23, 12.5), (7.6, 9, 5.6), rot(0, -16, 0))), 1.4)
    g.add(limb([(-30, 0, -4), (-22, -15, -4), (-11, -23, -1), (0, -26, 0), (11, -23, -1), (22, -15, -4), (30, 0, -4)], [3.4, 3.6, 3.8, 4.2, 3.8, 3.6, 3.4], 42), 1.6)
    g.add(limb([(-33, 5, -8), (-30, -8, -24), (-19, -21, -35), (0, -28, -39), (19, -21, -35), (30, -8, -24), (33, 5, -8)], [4.4, 5.0, 5.0, 5.2, 5.0, 5.0, 4.4], 42), 1.2)
    g.add(mir(ell((3.6, -27, 3.6), (1.8, 1.6, 1.2))), 1.0)
    for x, y, z, r in ((8, -22, -41, 2), (-14, -18, -39, 1.6), (22, -12, 32, 1.8), (27, -6, 13, 1.4), (-27, -8, 14, 1.6), (17, -14, 2, 1.2), (-19, -14, 3, 1.3)):
        g.add(ell((x, y, z), r), 1.4)                       # verrues
    D = (g.D + bruit_v(v, 6, 1.0, 5, 4)).astype(np.float32)
    ec = np.sin(v.X * .55 + np.where(np.floor(v.Z / 4.2) % 2, 1.57, 0)) * np.sin(v.Z * .75)
    D = (D + .35 * ec * sstep(12, 22, v.Z)).astype(np.float32)
    o = [v.mesh(D, M["bronze_v"], 70000)]
    o.append(H.blob((0, -4, -17), (24, 10, 16), "gorge_", sub=4))
    q = np.random.default_rng(4)
    HA = spline([(-28, 1, -6), (-21, -15, -6.5), (-11, -24, -4), (0, -27, -3), (11, -24, -4), (21, -15, -6.5), (28, 1, -6)], 100)
    BA = spline([(-30, -8, -22), (-19, -21, -32), (0, -28, -35), (19, -21, -32), (30, -8, -22)], 100)
    for i, l in enumerate((8, 13, 10, 21, 12, 9, 10, 13, 24, 11, 14, 8)):
        p = HA[int(8 + i * 7.6)]
        o.append(tu([p + (0, 0, 2), p + (q.normal() * .6, -1.5, -l * .55), p + (-p[0] * .05, .5, -l)], [2.2, 1.6, .08], 9, "ivoire_", 12))
    for i, l in enumerate((9, 17, 11, 25, 12, 10, 22, 13, 18, 9)):
        p = BA[int(8 + i * 9.4)]
        o.append(tu([p + (0, 0, -2), p + (q.normal() * .6, -2, l * .5), p + (-p[0] * .04, 0, l)], [2.3, 1.7, .08], 9, "ivoire_", 12))
    for s in (1, -1):
        o.append(H.blob((s * 14.5, -15.5, 12.6), (4.2, 3.2, 3.6), "oeil_v", sub=3))
        o.append(H.blob((s * 14.5, -18.6, 12.6), (.9, .9, 3.0), "gorge_", sub=2))
    n_ = nageoire((30, 4), (62, 38, 12, -14, -40), (24, 30, 31, 27, 20), "voile_n", "bronze_v", 4, seed=2)
    o += n_ + miroir(n_)
    cr = nageoire((0, 27), (128, 108, 88, 68, 50), (17, 22, 24, 20, 14), "voile_n", "bronze_v", 4, seed=3)
    o += cr
    Lp = [(3, -10, 34), (8, -16, 49), (-3, -28, 54), (-17, -34, 47), (-19, -35, 36)]
    o.append(tu(Lp, [2.4, 1.7, 1.2, 1.0, .9], 9, "bronze_v", 40))
    o.append(H.blob((-19, -35, 30), (5.4, 5.4, 6.4), "leurre", sub=4))
    for a in (0, 2.1, 4.2):
        o.append(tu([(-19 + math.cos(a) * 1.2, -35 + math.sin(a), 37), (-19 + math.cos(a) * 5.6, -35 + math.sin(a) * 5.6, 33), (-19 + math.cos(a) * 4.0, -35 + math.sin(a) * 4, 25)], [1.2, .9, .1], 6, "bronze_v", 14))
    TR = (((0, 0, -3), (0, 0, 0), .93), ((0, 0, 0), (6, 0, 24), 1), ((-1, 0, 0), (0, 5, 0), 1))
    tr(o, *TR)
    point(place_pts(np.array([(-19., -44, 28)]), *TR)[0], (.4, 1, .7), 14, 4)
    point(place_pts(np.array([(0., -14, -14)]), *TR)[0], (.15, .9, .6), 5, 4)
    vue(54, 32)
    lumiere((.95, 1, .92), 3.0, (.10, .80, .75), 9, (.25, .60, 1), 8, (.045, .095, .110), dc=(-.55, -.55, .72))
    im = ombrage(photo(o, 72), -70, .40)
    T = Toile()
    decor(T, (.10, .75, .70), (.06, .40, .60), 181, 1.1, (-.1, .1), .85)
    I, t, _ = trait([(.9, 1.2), (.2, .3), (-.5, -1.1)], [.10, .30, .55], 10, bruit(X * 3, Y * 1.0, 3, 4) * .08)
    T.ajoute(np.clip(I, 0, 1) * (1 - t) * .35, (.10, .60, .62))
    sujet(T, im, (.25, 1.9, 1.5), (.35, 1.2, 2.3), 1.30, .85, 1.2)
    c = pt((-19, -35, 30), *TR)
    halo(T, c, .32, (.35, 1.5, .8), .75, 1.4)
    halo(T, c, .09, (1.6, 2.8, 1.8), .8, 1.3)
    for s in (1, -1):
        halo(T, pt((s * 14.5, -18, 12.6), *TR), .10, (.35, 1.6, .9), .65, 1.4)
    g = np.random.default_rng(6)
    for i in range(16):                                     # bulles
        p, r = g.uniform(-.95, .95, 2), g.uniform(.010, .030)
        d = np.hypot(X - p[0], Y - p[1]) / r
        T.ajoute(np.exp(-((d - 1) / .22) ** 2) * .5 + np.exp(-(((X - p[0] + r * .35) ** 2 + (Y - p[1] - r * .35) ** 2) / (r * .3) ** 2)) * .8, (.35, 1.1, 1.0))
    fini(T, "I181")


def i190():
    """Coeur d'acier : deux coques boulonnees, un engrenage, un reacteur rouge."""
    base()
    ferre("acier_n", (.135, .150, .190), .30, clair=(.72, .78, .90), ao=6)
    ferre("acier_s", (.050, .055, .075), .38, ao=6)
    dore("laiton_", (.50, .27, .075), .30)
    gemme("reac", (.16, .001, .003), (.95, .022, .016), (1, .26, .10), 2.6, .07, .06, .55)
    lumi("rouge_l", (1.0, .070, .040), 2.4)
    v = Vol((-44, -25, -48), (44, 25, 40), .62)
    Xv, Yv, Zv = v.X, v.Y, v.Z
    d = poly(v, coeur_2d(2.28) + (0, 1))
    q = np.maximum(-d, 0)
    e = 19 * np.sqrt(np.clip(1 - (1 - np.clip(q / 21, 0, 1)) ** 2, 0, 1))
    D = (np.maximum(d * .8, np.abs(Yv) - e) + bruit_v(v, 9, .5, 3)).astype(np.float32)
    o = [v.mesh((D + 2.4).astype(np.float32), M["acier_s"], 14000)]
    rc = np.sqrt((Xv - 1) ** 2 + (Zv - 2) ** 2)
    joints = [np.abs(Xv + .30 * (Zv - 2) + 2) - 1.0, np.abs(Zv - 7 - .22 * Xv) - .9, np.abs(Zv + 19 + .35 * Xv) - .9]
    zones = [(-1, 1, 0), (1, 1, 0), (-1, -1, 1), (1, -1, 1), (0, 0, -1)]
    a1, a2, a3 = Xv + .30 * (Zv - 2) + 2, Zv - 7 - .22 * Xv, Zv + 19 + .35 * Xv
    L = [np.maximum(a1 + .9, -a2 + .8), np.maximum(-a1 + .9, -a2 + .8), np.maximum(np.maximum(a1 + .9, a2 + .8), -a3 + .8), np.maximum(np.maximum(-a1 + .9, a2 + .8), -a3 + .8), a3 + .8]
    for i, R in enumerate(L):                               # coques d'acier jointives
        R = np.maximum(R, 17.0 - rc) if i < 4 else R
        o.append(plaque(v, D, -.6, 2.4 + (.5 if i in (1, 2) else 0), R, "acier_n", 12000, 1.0))
    for i, (R, bord) in enumerate(((np.maximum(np.abs(a2) - 2.6, 17 - rc), 0), (np.abs(a3) - 2.4, 1))):    # sangles
        o.append(plaque(v, D, 1.6, 4.2, R, "acier_s", 7000, .8))
    for x in np.arange(-34, 36, 7.5):
        for f_, s in ((lambda x: 7 + .22 * x, 1), (lambda x: -19 - .35 * x, 1)):
            z = f_(x)
            if math.hypot(x - 1, z - 2) < 20:
                continue
            Q = v.onto(D, [(x, 0, z)], (0, -1, 0), 4.0, 30)[0]
            if abs(v.at(D, [Q])[0] - 4.0) < .8:
                o.append(boulon(tuple(Q), 1.7, "laiton_"))
    c = np.array((1, -18.5, 2.))                            # le reacteur : couronne dentee, collier, verre rouge, grille
    k = [place(engrenage(20.5, 14, 2.6, "laiton_", .60, .20), (0, 0, 0), (90, 0, 8)), place(bague_plate(14.0, 2.6, 3.4, "acier_n", 60), (0, -2.2, 0), (90, 0, 0)),
         place(lathe([(.01, 5.4), (6, 4.6), (10, 2.4), (12, -1), (12, -3)], 48, M["reac"], cap=False), (0, -1.0, 0), (90, 0, 0))]
    for i in range(4):
        a = math.radians(i * 90 + 32)
        u = np.array((math.cos(a), 0, math.sin(a)))
        k.append(tu([u * 14.5 + (0, -5.4, 0), u * 9 + (0, -6.6, 0), u * 3.4 + (0, -8.0, 0)], [2.0, 1.5, 1.3], 6, "acier_s", 12, False))
    k.append(place(bague_plate(3.6, 1.1, 1.3, "laiton_", 32), (0, -8.0, 0), (90, 0, 0)))
    for i in range(8):
        a = math.radians(i * 45 + 10)
        k.append(boulon((math.cos(a) * 14.0, -5.6, math.sin(a) * 14.0), 1.3, "laiton_"))
    o += pose(k, tuple(c), (0, 0, 0), 1.0)
    g2 = place(engrenage(11, 10, 2.2, "acier_s", .35, .24), (0, 0, 0), (90, 0, 0))
    P = v.onto(D, [(-23, 0, 21)], (0, -1, 0), 3.4)[0]
    o.append(vers(place(engrenage(10, 10, 2.0, "laiton_", .34, .24), (0, 0, 0)), tuple(P), (-.45, -.75, .45)))
    bpy.data.objects.remove(g2)
    for p, r in (([(-10, 2, 26), (-13, 2, 36), (-22, 0, 42), (-27, -3, 50)], 5.6), ([(6, 2, 22), (8, 2, 36), (13, 1, 47)], 7.0), ([(20, 2, 24), (27, 2, 34), (37, 0, 37)], 5.0)):       # arteres d'acier
        P = spline(p, 40)
        o.append(tu(P, r * (1 + .10 * (np.sin(np.arange(40) * 1.9) > .2)), 22, "acier_s"))
        u = (P[-1] - P[-4]) / np.linalg.norm(P[-1] - P[-4])
        for t, m, w in ((0, "acier_n", 1.30), (22, "laiton_", 1.22)):
            b_ = P[39 - t]
            o.append(tu([b_ - u * 2.6, b_ - u * 2.2, b_ + u * 1.0, b_ + u * 1.4], [r * w * .9, r * w, r * w, r * w * .9], 24, m, lisse=True))
        o.append(tu([P[-1] + u * .8, P[-1] + u * 1.7], [r * .86, r * .86], 20, "rouge_l"))
    P = np.stack([np.zeros(30)] * 3, 1)
    for s in (1, -1):                                       # lueur dans les joints
        o.append(grav(v, D, [(-2 - .3 * (z - 2), z) for z in ((36, 30, 22) if s > 0 else (-14, -8, -16.5))], 1.0, "rouge_l", .2))
    o.append(grav(v, D, [(-1 - .30 * (z - 2), z) for z in (-23, -29, -36)], .9, "rouge_l", .8))
    TR = (((0, 0, -1), (0, 0, 0), 1.0), ((0, 0, 0), (5, -6, -20), 1))
    tr(o, *TR)
    point(place_pts(np.array([(1., -34, 2)]), *TR)[0], (1, .10, .05), 12, 4)
    vue(53, 32)
    lumiere((1, .95, .90), 3.1, (.45, .60, 1), 8, (1, .22, .12), 9, (.085, .090, .125), dc=(-.55, -.55, .72))
    im = ombrage(photo(o, 72), -55, .35)
    T = Toile()
    decor(T, (1, .10, .07), (.40, .16, .30), 190, .75, (.0, .0), .75)
    c = pt((1, -24, 2), *TR)
    halo(T, c, .80, (.95, .05, .02), .32, 1.6)
    sujet(T, im, (1.0, 1.3, 2.2), (2.6, .60, .30), 1.35, .85, 1.1)
    halo(T, c, .30, (1.9, .16, .06), .60, 1.5)
    halo(T, c, .08, (2.6, 1.3, .7), .60, 1.3)
    for p in ((-27, -3, 51), (13, 1, 49), (39, 0, 38)):     # vapeur rouge
        a = pt(p, *TR)
        fumee(T, np.exp(-(((X - a[0]) / .13) ** 2 + ((Y - a[1] - .09) / .15) ** 2)) * .75, (.05, .01, .01), (.70, .16, .10), int(p[0]) + 40, 4.0, (-.4, .8), .7)
    etincelles(T, 26, c, .95, FEU, 3, None, .5, .005, .035, 2.0, .5)
    fini(T, "I190")


# ================================================================== 186 a 194
def repere(o, c, x, y, z, s=1.0):
    """Pose un objet dans le repere (x, y, z) au point c."""
    A = np.array([np.asarray(q, float) / (np.linalg.norm(q) + 1e-9) for q in (x, y, z)])
    setV(o, getV(o) * s @ A + np.asarray(c, float))
    return o


def nappe_(pr, plis=(.03, .20), ouv=(10, 34), vent=20.0, d=0.0, n=60, m=181, bas=5.0, monte=9.0):
    """Grille d'une cape vide : pr = profil (rayon, hauteur) ; ouv = demi-ouverture devant (degres) ; vent = deport de l'ourlet."""
    pr = spline([(a, b, 0) for a, b in pr], n)[:, :2]
    G = np.zeros((n, m, 3))
    for i in range(n):
        t = i / (n - 1)
        a = np.linspace(-1, 1, m) * np.radians(180 - (ouv[0] + (ouv[1] - ouv[0]) * t ** 1.2))
        f = np.cos(a * 7 + .9 * np.sin(a * 2) + t * 1.4) + .45 * np.cos(a * 13 + 1.7 + t * 2)
        Q = (pr[i, 0] + d) * (1 + (plis[0] + plis[1] * sstep(.05, .75, t)) * f)
        G[i] = np.stack([np.sin(a) * Q + vent * t ** 1.7 + vent * .25 * np.sin(t * 5) * t, np.cos(a) * Q * .74 + 2, pr[i, 1] - bas * np.cos(a * 5 + 1) * t ** 3 + monte * np.sin(a) * t ** 2], 1)
    return G


def feuille_v(L, w, c, seed=0, lueur=.03):
    """Feuille ovale a nervures, base a l'origine, vers +Z, dessus vers -Y."""
    g = np.random.default_rng(seed)
    c = np.asarray(c, float)
    return ruban([(0, 0, 0), (g.normal() * .4, -L * .06, L * .33), (g.normal() * .6, -L * .05, L * .68), (g.normal() * .8, L * .05, L)], [.15, w * .72, w, w * .66, .05], "nacre", (c * .45, c, np.minimum(c * 1.5 + .02, 1)), .22, .05, 13, 9, .35, seed, (lueur, lueur * 2), .34, rib=.16)


def i186():
    """Force de la nature : une cape de feuilles et d'ecorce debout dans la tempete."""
    base()
    nacre("nacre", 1.0, .5)
    pierre_("ecorce", (.120, .070, .036), trame=(1, 1, .14), ech=.22, ech_r=.8, relief=1.0, patine=(.070, .150, .030), seuil=.45, clair=(.42, .28, .15))
    gemme("seve", (.02, .22, .03), (.22, 1.0, .10), (.92, 1, .55), 3.2, .08, .05, .45)
    G = nappe_([(11, 42), (17, 39), (25, 32), (29, 20), (32, 2), (38, -20), (47, -44)], ouv=(12, 40), vent=-24, monte=-9) * (-1, -1, 1)      # vue de dos
    dess = cloth(nappe_([(11, 42), (17, 39), (25, 32), (29, 20), (32, 2), (38, -20), (47, -44)], ouv=(13, 41), vent=-24, monte=-9, d=-1.6) * (-1, -1, 1), "nacre", None, thick=.8)
    V = getV(dess)
    set_col(dess, "peint", np.c_[np.tile((.008, .022, .006), (len(V), 1)) * (1 + .6 * fbm(V / 5, 3, 3))[:, None].clip(.3, 2), np.full(len(V), .02)])
    o = [dess]
    g = np.random.default_rng(8)
    C_ = [(.030, .150, .030), (.055, .240, .035), (.110, .340, .040), (.200, .420, .050), (.420, .380, .040), (.500, .200, .030)]
    P_ = [[feuille_v(15, 4.6, c, 10 * i + j_) for j_ in range(2)] for i, c in enumerate(C_)]
    n, m = G.shape[:2]
    dt, da = np.gradient(G, axis=0), np.gradient(G, axis=1)
    for r in range(17):                                     # feuilles en tuiles, de l'ourlet aux epaules
        t = .98 - r * .056
        nb = int(np.interp(t, [.1, 1], [34, 58]))
        for k in range(nb):
            i, j_ = int(np.clip((t + g.normal() * .012) * (n - 1), 0, n - 1)), int(np.clip((k + .5 * (r % 2) + g.uniform(-.2, .2)) / (nb - .5) * (m - 1), 0, m - 1))
            z = dt[i, j_] / (np.linalg.norm(dt[i, j_]) + 1e-9)
            nn = np.cross(da[i, j_], dt[i, j_])
            nn /= np.linalg.norm(nn) + 1e-9
            if nn @ (G[i, j_] - (G[i].mean(0))) < 0:
                nn = -nn
            z = z + nn * g.uniform(.12, .42) + np.array((.30 * t, 0, .10 * t)) + g.normal(size=3) * .12
            z /= np.linalg.norm(z)
            x = np.cross(-nn, z)
            q = int(np.clip(g.normal() * .8 + 1.6 + 1.2 * (1 - t), 0, 3)) if g.random() > .07 else int(g.integers(4, 6))
            f = copy(P_[q][g.integers(2)])
            o.append(repere(f, G[i, j_] + nn * .9, x, np.cross(z, x), z, g.uniform(.85, 1.20) * np.interp(t, [0, 1], [.80, 1.20])))
    for s in (1, -1):                                       # epaulieres d'ecorce, trois lames
        w = Vol((s * 25 - 26, -24, 12), (s * 25 + 26, 24, 56), .6)
        E = w.full(ell((s * 21, 0, 27), (19, 17, 17)))
        for i in range(3):
            z1 = 47 - i * 8.0 - (w.X * s - 21) * .34 + 1.3 * np.sin(w.Y * .9 + i) + .9 * np.sin(w.X * 1.7)
            Q = (E - 1.2 - (2 - i) * 1.2 - np.clip((z1 - w.Z) / 10, 0, 1) * 2.0 + bruit_v(w, 3.0, 1.4, 5 + i, 3)).astype(np.float32)
            o.append(plaque(w, Q, -1.0, 1.5, np.maximum(np.maximum(w.Z - z1, z1 - 11.5 - w.Z), 7 - w.X * s), "ecorce", 9000, .7))
        for k, (P, r0) in enumerate((([(s * 24, 2, 40), (s * 33, 3, 50), (s * 34, 2, 60), (s * 42, 0, 68)], 3.4), ([(s * 33, 3, 50), (s * 42, 0, 53), (s * 47, -3, 60)], 2.2), ([(s * 14, 5, 42), (s * 16, 7, 53), (s * 11, 8, 62)], 2.6))):
            o.append(racine(P, r0, .4, 3 + k, "ecorce", 40))
            for j_ in range(3):
                f = copy(P_[int(g.integers(1, 4))][0])
                o.append(place(f, tuple(np.asarray(P[-1], float) - (0, 0, j_ * 3)), (g.uniform(-30, 30), s * g.uniform(10, 100), 0), .72))
    for k, P in enumerate(([(-22, -13, 34), (-10, -20, 27), (0, -21, 23), (10, -20, 27), (22, -13, 34)], [(-20, -14, 29), (-8, -21, 24), (5, -21, 21), (20, -14, 28)])):
        o.append(racine(P, 2.6 - k * .6, 2.0 - k * .5, 5 + k, "ecorce", 60, 5))
    c = np.array((0, -22.5, 23.))
    for i in range(7):                                      # fermoir : une graine de seve dans des racines
        a = i * 2 * PI / 7
        o.append(racine([c + (math.cos(a) * 9.5, 2, math.sin(a) * 9.5), c + (math.cos(a + .5) * 9, -2, math.sin(a + .5) * 9), c + (math.cos(a + 1.1) * 4.6, -4.6, math.sin(a + 1.1) * 4.6)], 2.0, .4, i, "ecorce", 26))
    o.append(H.blob(tuple(c + (0, -1.5, 0)), (6.8, 4.6, 7.4), "seve", sub=4))
    for q in sum(P_, []):
        q.hide_render = True
    TR = (((-7, 0, -5), (0, 0, 0), .87), ((0, 0, 0), (4, 0, -16), 1), ((-1, 0, 0), (0, -5, 0), 1))
    tr(o, *TR)
    vue(55, 32, 2)
    lumiere((1, .98, .86), 3.4, (.55, 1, .30), 8, (.35, .85, .95), 8, (.085, .110, .080), dc=(-.55, -.55, .72))
    im = ombrage(photo(o, 72), -60, .30)
    T = Toile()
    decor(T, (.42, .95, .22), (.08, .42, .36), 186, 1.0, (0, .05), .85, "spirale")
    V_ = (.50, 1, .35)
    arc(T, (.02, -.10), 1.02, 200, 20, .26, V_, .62, -14, 3, .55, .9, .8)
    arc(T, (0, .12), .86, 15, 175, .18, V_, .55, -10, 6, .45, .8, .75)

    def feuillage(nb, seed, r=(.030, .060), k=1.0):         # feuilles emportees
        g = np.random.default_rng(seed)
        for i in range(nb):
            a = g.uniform(0, 2 * PI)
            p = np.array((math.cos(a) * g.uniform(.62, 1.0), math.sin(a) * g.uniform(.55, .98)))
            d = np.array((-math.sin(a), math.cos(a))) + g.normal(size=2) * .35
            d /= np.linalg.norm(d)
            l = g.uniform(*r)
            x, y = (X - p[0]) * d[0] + (Y - p[1]) * d[1], -(X - p[0]) * d[1] + (Y - p[1]) * d[0]
            u = x / l
            q = np.abs(y) / (l * .42 * np.clip(1 - u ** 2, 1e-3, 1) ** .8 * g.uniform(.6, 1))
            m_ = sstep(1.05, .85, q) * (np.abs(u) < 1)
            c = np.asarray(C_[int(g.integers(1, 6))]) * 3.0
            T.couvre(c * (.55 + .7 * sstep(-.6, .6, y / l * 2 + .3))[..., None] * (1 - .45 * np.exp(-(y / (l * .05)) ** 2))[..., None] * k, m_)
    feuillage(12, 4, (.025, .045), .6)
    sujet(T, im, (1.2, 2.4, .8), (.8, 1.9, 1.9), 1.55, .85, 1.1)
    arc(T, (.0, -.38), .92, 205, 385, .17, V_, .34, -8, 9, .62, 1.2, .72)
    e = pt(tuple(c), *TR)
    halo(T, e, .20, (.55, 1.8, .30), .55, 1.5)
    feuillage(13, 9, (.038, .075))
    fini(T, "I186")


def i187():
    """Rook de Kaen : une tour d'echecs de jade, cuirassee d'acier."""
    base()
    matiere("jade", (.030, .235, .110), .22, 0, lo=.35, hi=2.2, ech=.045, vernis=.9, ao=9, creux=.9, clair=(.38, .80, .52), sombre=(.002, .020, .012), relief=.12)
    ferre("acier_n", (.150, .165, .195), .30, clair=(.80, .86, .95), ao=6)
    dore("laiton_", (.50, .30, .085), .30)
    lumi("feu_v", (.40, 1.0, .50), 3.0)
    v = Vol((-37, -37, -50), (37, 37, 52), .72)
    r, an = np.sqrt(v.X ** 2 + v.Y ** 2), np.arctan2(v.X, -v.Y)
    zz = [-49, -47, -39, -36, -31, -27, -18, 0, 14, 19, 22, 26, 45, 48]
    rr = [31, 34, 34, 30.5, 30.5, 25, 20.5, 18.2, 19.5, 23.5, 26, 27.5, 28.5, 27.5]
    R_ = np.interp(v.Z, zz, rr)
    D = np.maximum((r - R_) * .85, np.maximum(-49 - v.Z, v.Z - 48))
    D = np.maximum(D, -np.maximum(r - 18.5, 27 - v.Z))      # creux du sommet
    cr = np.abs((an + PI / 6 + 1e-3) % (PI / 3) - PI / 6) * 26
    D = np.maximum(D, -np.maximum(cr - 6.4, 34 - v.Z))      # creneaux
    D = (D + bruit_v(v, 6, .9, 4, 4)).astype(np.float32)
    C = B(v, (r - R_) * .9)
    o = [v.mesh(D, M["jade"], 60000)]

    def ceinture(z0, z1, ep, mat, k=.8, faces=12000):
        return plaque(v, C, -.6, ep, np.maximum(z0 - v.Z, v.Z - z1), mat, faces, k)
    o += [ceinture(-46, -39.5, 3.0, "acier_n"), ceinture(20.5, 27.5, 3.0, "acier_n"), ceinture(28.6, 30.6, 1.6, "laiton_", .6, 7000), ceinture(-37.6, -35.8, 1.8, "laiton_", .6, 7000)]
    o.append(plaque(v, C, -.6, 1.6, np.maximum(np.maximum(-8 - v.Z, v.Z + 2), 0 * an - 1), "laiton_", 7000, .6))
    for i in range(6):                                      # contreforts d'acier et plaques entre eux
        a = i * PI / 3 + PI / 6
        w = np.abs((an - a + PI) % (2 * PI) - PI) * R_
        bo = 3.4 + 1.6 * sstep(-12, -36, v.Z) + 1.6 * sstep(10, 22, v.Z)
        o.append(plaque(v, C - 1.2 * np.clip(1 - w / 4, 0, 1), -.4, 3.4, np.maximum(w - bo, np.maximum(-37 - v.Z, v.Z - 23)), "acier_n", 5000, .9))
        d = np.array((math.sin(a), -math.cos(a), 0))
        for z in (-43, -30, -15, 8, 24):
            Q = v.onto(C, [(0, 0, z)], tuple(d), 4.2 if z not in (-43, 24) else 3.0, 60)[0]
            o.append(boulon(tuple(Q), 1.7, "laiton_", d))
        b_ = i * PI / 3                                     # dents d'acier au sommet des creneaux
        w = np.abs((an - b_ + PI) % (2 * PI) - PI) * 26
        E_ = np.maximum(np.maximum(17.6 - r, r - 29.2), np.maximum(w - 8.2, np.maximum(41.0 - v.Z, v.Z - 50.0 + .18 * w)))
        E2 = np.maximum(np.maximum(18.8 - r, r - 27.4), np.maximum(w - 6.8, 37.0 - v.Z))
        o.append(v.mesh(smax(B(v, E_), -B(v, np.maximum(E2, v.Z - 47)), .4).astype(np.float32), M["acier_n"], 4000))
        d = np.array((math.sin(b_), -math.cos(b_), 0))
        o.append(pique(d * 23.5 + (0, 0, 48), (0, 0, 1), 8.5, 2.6, "laiton_"))
    for a, l in ((0, 1), (-PI / 3, .8), (PI / 3, .8)):       # meurtrieres qui rougeoient de vert
        d = np.array((math.sin(a), -math.cos(a), 0))
        t = np.array((math.cos(a), math.sin(a), 0))
        for z0, z1 in ((1, 15), (-25, -12)):
            q = v.onto(C, [t * 0 + (0, 0, z) for z in np.linspace(z0, z1, 6)], tuple(d), .3, 60)
            o.append(tu(q, [1.0, 2.0, 2.1, 2.0, 1.4, .3], 9, "feu_v", 20))
            for s in (1, -1):
                o.append(tu(np.array([p + t * s * 3.0 * (1 - .75 * max(0, (k - 3) / 2)) + d * .6 for k, p in enumerate(q)]), [1.1, 1.1, 1.1, 1.1, 1.0, .7], 7, "laiton_", 20))
    TR = (((0, 0, 0), (0, 0, 17), .88), ((0, 0, 0), (0, 13, 0), 1))
    tr(o, *TR)
    c3 = place_pts(np.array([(0., 0, 40)]), *TR)[0]
    point(c3, (.35, 1, .45), 22, 5)
    vue(54, 34, 21)
    lumiere((1, .97, .90), 3.4, (.35, 1, .55), 8, (.55, .85, 1), 8, (.075, .110, .100), dc=(-.60, -.50, .74))
    im = ombrage(photo(o, 72), -60, .30)
    T = Toile()
    decor(T, (.25, .90, .42), (.10, .34, .40), 187, .95, (0, .1), .80, (75,))
    g = np.random.default_rng(3)                            # damier en perspective au sol
    y = np.clip(-.28 - Y, 1e-3, 2)
    da = (np.floor((X / (y + .32)) * 2.2 + .2) + np.floor(1.35 / (y + .32) * 2.2)) % 2
    T.C = T.C * (1 - .55 * sstep(-.32, -.44, Y) * (1 - da))[..., None] + (sstep(-.30, -.60, Y) * da * .07)[..., None] * np.array((.35, 1, .55))
    c = pt((0, 0, 42), *TR)
    halo(T, c, .55, (.18, .95, .35), .55, 1.6)
    sujet(T, im, (.8, 2.2, 1.1), (1.1, 1.9, 2.0), 1.45, .85, 1.1)
    fumee(T, np.exp(-(((X - c[0] - .02) / .22) ** 2 + ((Y - c[1] - .10) / .20) ** 2)) * .55, (.01, .06, .03), (.25, 1.0, .45), 6, 3.4, (-.4, .8), .55)
    for z in (8, -18):
        halo(T, pt((0, -21, z), *TR), .12, (.35, 1.6, .6), .55, 1.4)
    etincelles(T, 22, c, .8, (.45, 1, .55), 3, 85, .7, .005, .035, 2.0, .1)
    fini(T, "I187")


def i188():
    """Plaque du mort-marin : un plastron repeche, mange de rouille, l'ancre encore prise dessus."""
    base()
    ferre("rouille", (.150, .140, .145), .46, patine=(.400, .125, .030), seuil=.56, clair=(.70, .66, .62), ao=9, relief=.7)
    ferre("ancre_", (.075, .090, .105), .45, patine=(.360, .120, .035), seuil=.52, clair=(.62, .70, .76), ao=7, relief=.6)
    dore("bronze_v", (.34, .20, .070), .38, patine=(.050, .330, .270), seuil=.72, ao=6)
    nacre("nacre", .7, .3)
    matiere("coquille", (.26, .25, .20), .8, 0, lo=.5, hi=1.4, creux=.9, ao=4, relief=.5, ech_r=1.6)
    v = Vol((-46, -25, -50), (46, 25, 50), .68)
    D = (buste(v).D + bruit_v(v, 7, 1.5, 3, 4)).astype(np.float32)
    R, cou, emm = bords_buste(v, -34)
    a = np.abs(v.X)
    trou = np.minimum(np.sqrt((v.X - 13) ** 2 + (v.Z + 20) ** 2) - 6 - 2.2 * np.sin(v.X * 1.1) - 1.6 * np.cos(v.Z * 1.3), np.sqrt((v.X + 21) ** 2 + (v.Z - 3) ** 2) - 3.6 - 1.4 * np.sin(v.Z * 1.5))
    trou = np.where(v.Y < 0, trou, 9)
    G = D - 2.0 * np.clip(1 - a / 5, 0, 1) - .7 * np.exp(-((v.Z + 6) / 2) ** 2)
    o = [plaque(v, D, -7, -5, np.maximum(R + 3, -9), "ancre_", 5000), plaque(v, G, -1.5, 1.3, np.maximum(R + .5, -trou), "rouille", 45000, .9)]
    for F_ in (cou, emm):
        o.append(v.mesh(smax(bead(D - 1.0, B(v, F_ - .9), 2.1), B(v, -34 - v.Z), .3).astype(np.float32), M["bronze_v"], 9000))
    for i in range(2):
        z1 = -19.0 - i * 8.5 - .16 * a
        Q = (D - 1.2 - np.clip((z1 - v.Z) / 9, 0, 1) * 1.6).astype(np.float32)
        o.append(plaque(v, Q, -.4, 1.2, np.maximum(np.maximum(R + 1, -trou), np.maximum(v.Z - z1, z1 - 10 - v.Z)), "rouille", 9000, .9))
    for s in (1, -1):
        for x, z in ((8, 34), (15, 32), (21, 27), (9, -34), (17, -33), (23, 0), (22, 10)):
            Q = v.onto(D, [(s * x, 0, z)], (0, -1, 0), 1.3)[0]
            o.append(boulon(tuple(Q), 1.5, "bronze_v", normales(v, D, [Q])[0]))
    # l'ancre, en travers du torse
    an_ = [tu([(0, 0, -34), (0, 0, 0), (0, 0, 34)], [4.4, 3.4, 3.2], 8, "ancre_", 30, False), tu([(-19, 0, 27), (-9, 0, 28), (9, 0, 28), (19, 0, 27)], [2.3, 3.0, 3.0, 2.3], 8, "ancre_", 24, False)]
    for s in (1, -1):
        an_.append(H.blob((s * 20, 0, 27), 3.8, "ancre_", sub=3))
        an_.append(tu([(0, 0, -37), (s * 11, -1, -34), (s * 22, -2, -24), (s * 28, -2, -11)], [5.4, 4.8, 3.8, 2.4], 8, "ancre_", 40, False))
        q = relief([(s * x, z) for x, z in ((29, 0), (33, -14), (27, -18), (18, -13))][::s], 3.0, "ancre_", .7, .6, faces=1800)
        an_.append(place(q, (0, -2, 0)))
    t = np.linspace(0, 2 * PI, 40)
    an_.append(tu(np.stack([np.cos(t) * 7, 0 * t, 41 + np.sin(t) * 7], 1), 1.9, 9, "ancre_"))
    pose(an_, (0, 0, 0), (-7, 0, 0))
    pose(an_, (15, -27, -13), (0, 30, 0), .74)
    o += an_
    S_ = place_pts(np.array([(0., 0, 46)]), ((0, 0, 0), (-7, 0, 0), 1), ((15, -27, -13), (0, 30, 0), .74))[0]
    o += chaine([S_, S_ + (4, 2, 7), (38, -8, 34), (31, 6, 42), (20, 16, 40)], 3.0, 1.15, "ancre_", 3)
    o += chaine([(-27, 4, 34), (-24, -14, 25), (-13, -24, 12), (0, -25, -2), (11, -22, -14), (22, -8, -24), (24, 6, -28)], 3.0, 1.15, "ancre_", 5)
    g = np.random.default_rng(5)
    alg = []
    for x, z, l, w, s in ((-21, 33, 30, 3.0, 1), (-16, 36, 44, 3.2, 2), (-25, 28, 22, 2.6, 3), (23, 30, 26, 2.8, 5), (-9, -26, 24, 2.8, 6), (-28, -8, 30, 3.0, 8), (4, -28, 20, 2.6, 9), (-17, -27, 26, 2.8, 4)):
        P = [(x, 0, z)]
        for i in range(1, 6):
            P.append((x + 3.2 * math.sin(i * 1.5 + s) + i * .4, 0, z - l * i / 5))
        q = v.onto(D, P, (0, -1, 0), 2.6, 60)
        q[:, 1] = np.minimum(q[:, 1], -4) - np.linspace(0, 3, 6)
        c = np.array((.035, .165, .050)) * g.uniform(.7, 1.5) + (g.uniform(0, .06), 0, 0)
        alg.append(ruban(q, [w * .5, w, w * .9, w * 1.05, w * .7, .1], "nacre", (c * .6, c, c * 1.7), .20, .38, 40, 9, .5, s, (.02, .05), .35, freq=26))
    o += alg
    for (x, z), nb in (((-17, -25), 9), ((21, 24), 8), ((2, -31), 6), ((25, 4), 7)):       # berniques et balanes
        for i in range(nb):
            p = v.onto(D, [(x + g.normal() * 4, 0, z + g.normal() * 4)], (0, -1, 0), 1.0)[0]
            r = g.uniform(.8, 1.9)
            q = lathe([(r * 1.5, 0), (r * 1.05, r * .8), (r * .60, r * 1.5), (r * .34, r * 1.45), (r * .20, r * 1.1), (.01, r * 1.0)], 7, M["coquille"], smooth=False)
            o.append(vers(q, tuple(p), normales(v, D, [p])[0]))
    TR = (((0, 0, 3), (0, 0, 0), 1.02), ((0, 0, 0), (3, 0, 14), 1), ((-3, 0, 0), (0, -6, 0), 1))
    tr(o, *TR)
    vue(54, 32, 3)
    lumiere((.95, 1, .92), 3.3, (.20, .80, .85), 9, (1, .62, .30), 6, (.070, .105, .110), dc=(-.55, -.50, .75))
    im = ombrage(photo(o, 72), -75, .35)
    T = Toile()
    decor(T, (.16, .72, .72), (.10, .30, .45), 188, .95, (-.2, .4), .85)
    for i, x in enumerate((-.75, -.35, .1, .55)):           # rais de lumiere sous-marine
        I, t, _ = trait([(x, 1.2), (x + .45, -.9)], [.06, .20], 8, bruit(X * 3, Y, 2, i) * .05)
        T.ajoute(np.clip(I, 0, 1) * (1 - t) * .28, (.25, .90, .85))
    fumee(T, sstep(-.45, -1.05, Y + .1 * bruit(X * 3, Y * 3, 3, 3)) * .9, (.010, .030, .034), (.14, .34, .32), 6, 2.4, (-.4, .9), .85)
    sujet(T, im, (.5, 1.8, 1.8), (2.2, 1.3, .6), 1.50, .85, 1.1)
    fumee(T, sstep(-.72, -1.10, Y + .1 * bruit(X * 3, Y * 3, 3, 5)) * .9, (.010, .030, .034), (.18, .42, .38), 9, 2.4, (-.4, .9), .8)
    for i in range(24):
        p, r = np.array((g.uniform(-.95, .95), g.uniform(-.9, .95))), g.uniform(.010, .028)
        d = np.hypot(X - p[0], Y - p[1]) / r
        T.ajoute(np.exp(-((d - 1) / .22) ** 2) * .5 + np.exp(-(((X - p[0] + r * .35) ** 2 + (Y - p[1] - r * .35) ** 2) / (r * .3) ** 2)) * .8, (.45, 1.2, 1.1))
    fini(T, "I188")


def i189():
    """Protee de Jakcho : la cuirasse mue, moitie bronze lisse, moitie ecailles de jade, une faille vive entre les deux."""
    base()
    dore("bronze_", (.46, .215, .062), .30, clair=(1.0, .68, .34), ao=7)
    dore("bronze_n", (.20, .095, .036), .36, clair=(.80, .46, .22), ao=6)
    dore("vert_b", (.045, .290, .150), .24, clair=(.55, 1.0, .68), sombre=(.002, .022, .012), ao=5)
    gemme("flux", (.0, .20, .08), (.08, 1.0, .42), (.85, 1, .75), 3.0, .05, .06, .8)
    v = Vol((-46, -25, -50), (46, 25, 50), .68)
    D = (buste(v).D + bruit_v(v, 8, .5, 3)).astype(np.float32)
    R, cou, emm = bords_buste(v, -38)
    a = np.abs(v.X)
    fr = v.X - 1.0 - 6.0 * np.sin(v.Z / 11.0) - 1.6 * np.sin(v.Z * .55)     # la faille
    o = [plaque(v, D, -4.5, -2.0, R + 1.5, "flux", 14000)]
    g_ = fr + 2.0
    G = D - 1.2 * np.clip((a - 2) / 10, 0, 1) * (v.Z > 0)
    zp = 5.0 - .22 * a
    o.append(plaque(v, G, -1.6, 1.6, np.maximum(np.maximum(R + .8, g_), zp - v.Z), "bronze_", 20000, 1.1))
    for i in range(4):
        z1 = 6.0 - i * 10.6 - .18 * a
        Q = (D - 1.0 - np.clip((z1 - v.Z) / 11, 0, 1) * 2.4).astype(np.float32)
        o.append(plaque(v, Q, -.4, 1.4, np.maximum(np.maximum(R + 1.2, g_), np.maximum(v.Z - z1, z1 - 12.2 - v.Z)), "bronze_" if i % 2 else "bronze_n", 9000, .9))
    P = v.onto(D, [(x, 0, z) for x, z in ((-5, 27), (-13, 31), (-19, 23), (-14, 16), (-8, 19), (-10, 23))], (0, -1, 0), 3.0)
    o.append(tu(P, [.5, 1.2, 1.2, 1.1, .8, .3], 7, "bronze_n", 50))
    for F_ in (cou, emm):
        for sg, m in ((1, "bronze_n"), (-1, "vert_b")):
            o.append(v.mesh(smax(bead(D - .8, B(v, F_ - .9), 1.9), B(v, np.maximum(-38 - v.Z, sg * fr + 1.6)), .3).astype(np.float32), M[m], 7000))
    g = np.random.default_rng(12)
    ec = []
    proto = [relief([(-4.4, 1.0), (-3.6, -5.0), (0, -10.4), (3.6, -5.0), (4.4, 1.0), (0, 2.6)], 1.7, "vert_b", .75, .4, faces=700, base_=.5) for _ in range(2)]
    for r_, z in enumerate(np.arange(-33, 42, 5.6)):        # ecailles de jade en tuiles
        for k in range(8):
            x = -8 + (k + .5 * (r_ % 2)) * 6.4
            f = x - 1.0 - 6.0 * math.sin(z / 11.0) - 1.6 * math.sin(z * .55)
            if f < 2.6 or x > 33:
                continue
            p = v.onto(D, [(x, 0, z)], (0, -1, 0), 1.0, 60)[0]
            if abs(v.at(D, [p])[0] - 1.0) > .7 or v.at(B(v, R), [p])[0] > -.8:
                continue
            nn = normales(v, D, [p])[0]
            zz = np.array((0, 0, 1.)) - nn * nn[2]
            zz = zz / np.linalg.norm(zz) - nn * -.24
            zz /= np.linalg.norm(zz)
            q = copy(proto[0])
            e = 1.0
            if f < 8 and g.random() < .55:                  # pres de la faille, elles se detachent
                p = p + nn * g.uniform(2, 7) + (g.uniform(-3, 1), 0, g.uniform(0, 4))
                zz = zz + g.normal(size=3) * .35
                e = .85
            o.append(repere(q, p, np.cross(-nn, zz), -nn, zz, e * g.uniform(.95, 1.08)))
    for s in (1, -1):                                       # epaulieres : lames de bronze a gauche, crocs de jade a droite
        w = Vol((s * 40 - 24, -20, 10), (s * 40 + 24, 20, 54), .6)
        E = w.full(ell((s * 32, 1, 27), (17, 15.5, 16)))
        for i in range(3):
            z1 = 46 - i * 8.5 - (w.X * s - 32) * .30
            z1 = z1 + (1.8 * np.abs(np.sin(np.arctan2(w.Y, w.X * s - 26) * 4)) if s > 0 else 0)
            Q = (E - 1.0 - (2 - i) * 1.1 - np.clip((z1 - w.Z) / 10, 0, 1) * 1.8).astype(np.float32)
            reg = np.maximum(np.maximum(w.Z - z1, z1 - 11.0 - w.Z), 17 - w.X * s)
            o.append(plaque(w, Q, -.8, 1.1, reg, "vert_b" if s > 0 else ("bronze_" if i != 1 else "bronze_n"), 6000, .9))
        if s > 0:
            o.append(plaque(w, E, -3, -1.2, 18 - w.X, "flux", 4000))
            for (x, y, z), d, l, r in (((28, -2, 42), (.15, -.1, 1), 26, 4.2), ((37, -3, 39), (.6, -.1, .9), 27, 4.0), ((45, -4, 31), (1, -.1, .5), 22, 3.5), ((36, -14, 34), (.4, -.8, .6), 15, 3.0)):
                o.append(pique((x, y, z), d, l, r, "vert_b", (-.12, 0, .16)))
        else:
            for x, z in ((-30, 38), (-40, 34), (-34, 26)):
                Q_ = w.onto(E, [(x, 0, z)], (0, -1, 0), 3.4)[0]
                o.append(boulon(tuple(Q_), 1.7, "bronze_n"))
    for i in range(30):                                     # eclats arraches a la faille
        t = g.uniform(0, 1)
        z = -30 + 75 * t
        x = 1.0 + 6.0 * math.sin(z / 11.0) + g.normal() * 5
        s = g.uniform(1.4, 4.2)
        ec.append(place(rock(200 + i, (s * 1.6, s * .5, s), 9, 2, .5, .9, .01, .02, M["vert_b" if i % 2 else "bronze_"]), (x + 6 * t, -20 - g.uniform(0, 8), z + g.uniform(0, 10)), tuple(g.uniform(0, 360, 3))))
    TR = (((0, 0, -2), (0, 0, 0), .87), ((0, 0, 0), (3, 0, -12), 1), ((-2, 0, 0), (0, -4, 0), 1))
    tr(o + ec, *TR)
    for z in (28, 6, -16):
        point(place_pts(np.array([(1.0 + 6.0 * math.sin(z / 11.0), -27, z)]), *TR)[0], (.2, 1, .5), 5, 3)
    vue(55, 32, 3)
    lumiere((1, .95, .86), 3.2, (1, .60, .28), 5, (.35, 1, .60), 8, (.070, .090, .080), dc=(-.60, -.48, .72))
    im = ombrage(photo(o + ec, 72), -60, .22)
    T = Toile()
    decor(T, (.10, .85, .42), (.42, .24, .08), 189, .95, (.15, .1), .85)
    V_ = (.20, 1, .50)
    g2 = sstep(.3, -.6, X)                                  # lueur de bronze a gauche, de jade a droite
    T.C = T.C + (g2 * np.exp(-(np.hypot(X + .6, Y) / .7) ** 2) * .20)[..., None] * np.array((1.3, .55, .15))
    arc(T, (0, 0), .97, -100, 80, .13, V_, .80, 32, 3, .62, 1.0, .75)
    arc(T, (0, 0), .97, 80, 260, .13, (1, .55, .18), .80, 32, 5, .50, 1.0, .75)
    sujet(T, im, (2.0, 1.3, .6), (.9, 2.6, 1.3), 1.30, .85, 1.1)
    L = [pt((1.0 + 6.0 * math.sin(z / 11.0) + 1.6 * math.sin(z * .55), -18, z), *TR) for z in np.linspace(-34, 34, 14)]
    d = distance(np.array(L), .6)
    T.ajoute(np.exp(-(d / .085) ** 1.4) * .42, (.20, 1.4, .55))
    T.ajoute(np.exp(-(d / .016) ** 1.5) * .55, (.9, 2.2, 1.1))
    arc(T, (0, -.02), .90, 196, 338, .09, V_, .42, -10, 8, .50, 1.1, .7)
    etincelles(T, 46, (.05, .1), 1.0, V_, 3, 62, .7, .0055, .05, 2.1, .05)
    fini(T, "I189")


def visage_pleur(v):
    """Grand visage de pierre en lamentation, regarde vers -Y."""
    g = v.new()
    g.add(ell((0, 5, 8), (23, 21, 30)))
    g.add(ell((0, -1, -18), (16, 16, 18)), 9)
    g.add(mir(limb([(2.8, -21, 21), (11, -20.5, 17), (20, -11, 9)], [2.8, 3.6, 2.2], 26)), 3.2)
    g.sub(mir(ell((9.4, -20, 9.5), (7.2, 6.4, 4.8), rot(0, 16, 0))), 2.2)
    g.add(mir(ell((9.4, -13.2, 9.6), (6.2, 4.4, 4.6), rot(0, 16, 0))), .8)
    g.add(limb([(0, -20, 18), (0, -23, 8), (0, -26.5, -2)], [2.2, 2.6, 3.6], 20), 2.2)
    g.add(mir(ell((3.4, -22.6, -3.2), (2.5, 3.0, 2.3))), 1.2)
    g.add(mir(ell((13.5, -12, -2), (7, 7.5, 6))), 5)
    g.add(mir(limb([(6, -20, -5), (10.5, -17.5, -13), (11, -14.5, -22)], [1.2, 1.7, .8], 20)), 2.0)
    g.add(ell((0, -17, -30), (6.6, 5.2, 5.4)), 4)
    g.add(ell((0, -15.5, -17), (10, 7, 9)), 4)
    g.sub(limb([(-8.0, -17.5, -21), (-4, -22.5, -16.5), (0, -24.0, -15.4), (4, -22.5, -16.5), (8.0, -17.5, -21)], [.5, 2.3, 3.0, 2.3, .5], 30), .8)
    g.add(limb([(-9, -17.0, -20.5), (-4, -21.8, -13.6), (0, -23.4, -12.4), (4, -21.8, -13.6), (9, -17.0, -20.5)], [.6, 1.2, 1.3, 1.2, .6], 30), .9)
    g.add(limb([(-7, -17.6, -23.5), (0, -21.8, -20.8), (7, -17.6, -23.5)], [.5, 1.7, .5], 24), 1.0)
    g.add(mir(limb([(2.6, -22.6, 26), (5, -21, 32)], [.9, .4], 10)), 1.6)     # rides du front
    g.add(limb([(-9, -19.5, 28), (0, -21.5, 25.5), (9, -19.5, 28)], [.5, 1.1, .5], 20), 1.4)
    return g


def i191():
    """Desespoir sans fin : un visage de pierre pleure du violet, pris dans ses chaines."""
    base()
    pierre_("pierre_n", (.115, .110, .145), ech=.045, ao=9, clair=(.50, .48, .62), sombre=(.012, .006, .030))
    ferre("chaine_v", (.100, .060, .170), .30, clair=(.75, .50, 1.0), ao=4)
    lumi("pleur", (.62, .18, 1.0), 3.2)
    v = Vol((-32, -32, -46), (32, 28, 46), .58)
    g = visage_pleur(v)
    capu = np.maximum(ell((0, 9, 6), (30, 26, 38))[0](v.X, v.Y, v.Z), -(ell((0, -14, 2), (22.5, 30, 33.5))[0](v.X, v.Y, v.Z)))      # voile de pierre
    plis = .9 * np.sin(np.arctan2(v.X, v.Z + 20) * 24 + .8 * np.sin(v.Y * .2))
    D = smin(g.D, B(v, capu + plis * (np.abs(v.X) + v.Z > 0)), 1.5)
    f = np.abs(v.X - 8 - 6 * np.sin(v.Z * .13 + .8) - 2.5 * np.sin(v.Z * .47)) - np.interp(v.Z, [-6, 10, 46], [0, .5, 1.6])
    f2 = np.abs(v.Z + 20 + .5 * v.X + 2.0 * np.sin(v.X * .6)) - np.interp(v.X, [-32, -14, -6], [1.3, .7, 0])
    D = np.maximum(D, -np.maximum(np.minimum(f, np.where(v.X < -6, f2, 9)), v.Y + 6))
    casse = (v.X * .75 + v.Z * .66 - 41 + 3.5 * np.sin(v.X * .5) + 2.5 * np.sin(v.Z * .7))
    D = np.maximum(D, casse)
    D = (D + bruit_v(v, 5, 1.1, 4, 4) + bruit_v(v, 1.8, .35, 9, 2)).astype(np.float32)
    o = [v.mesh(D, M["pierre_n"], 90000)]
    for s in (1, -1):                                       # yeux et coulees de larmes
        o.append(H.blob((s * 9.4, -17.6, 8.6), (4.2, 1.6, 1.7), "pleur", (0, s * 14, 0), 3))
        for x0, x1, zf, r in ((9.0, 12.0, -34, 1.35), (12.6, 16.5, -12, .8), (6.2, 7.4, -9, .7)):
            z = np.linspace(7, zf, 9)
            P = v.onto(D, [(s * (x0 + (x1 - x0) * ((7 - q) / (7 - zf)) ** .7 + .5 * math.sin(q * .6)), 0, q) for q in z], (0, -1, 0), .15)
            o.append(tu(P, [r * .7, r, r, r * .9, r * .8, r * .8, r * .7, r * 1.0, r * 1.35], 8, "pleur", 60))
    o += chaine([(-46, 6, 36), (-26, -14, 27), (-6, -26, 24), (14, -23, 30), (30, -4, 40), (40, 12, 46)], 4.0, 1.5, "chaine_v", 2)
    o += chaine([(-44, 8, -6), (-24, -14, -22), (-4, -27, -29), (18, -20, -22), (32, -2, -6), (42, 10, 8)], 4.0, 1.5, "chaine_v", 5)
    o += chaine([(-44, -2, -30), (-28, -8, -38), (-8, -18, -42), (14, -14, -44), (40, 0, -34)], 3.6, 1.35, "chaine_v", 7)
    g = np.random.default_rng(4)
    for i in range(12):
        p = np.array((24, -4, 34)) + g.normal(size=3) * (7, 5, 6) + np.array((5, 0, 4)) * g.uniform(0, 1.5)
        o.append(place(rock(60 + i, (g.uniform(2, 7),) * 3, 9, 3, .5, .9, .02, .04, M["pierre_n"]), tuple(p), tuple(g.uniform(0, 360, 3))))
    TR = (((0, 0, 1), (0, 0, 0), 1.08), ((0, 0, 0), (4, 0, 15), 1), ((0, 0, 0), (0, -6, 0), 1))
    tr(o, *TR)
    for s in (1, -1):
        point(place_pts(np.array([(s * 10., -26, 4)]), *TR)[0], (.60, .18, 1), 3.5, 3)
    vue(53, 32)
    lumiere((.95, .93, 1), 3.3, (.60, .25, 1), 9, (.35, .50, 1), 8, (.060, .050, .105), dc=(-.65, -.40, .74))
    im = ombrage(photo(o, 72), -60, .35)
    T = Toile()
    decor(T, (.55, .20, 1), (.22, .18, .65), 191, 1.0, (0, .15), .85)
    halo(T, (0, .1), .80, (.45, .12, 1.0), .45, 1.7)
    sujet(T, im, (1.2, .5, 2.6), (.6, .9, 2.4), 1.40, .85, 1.3)
    for s in (1, -1):
        halo(T, pt((s * 9.4, -18, 8.6), *TR), .13, (1.1, .30, 2.2), .75, 1.4)
        halo(T, pt((s * 9.4, -18, 8.6), *TR), .035, (2.4, 1.6, 3.0), .8, 1.3)
        halo(T, pt((s * 12, -16, -32), *TR), .09, (1.0, .25, 2.0), .6, 1.4)
    brume(T, -.55, -1.05, (.012, .006, .035), (.28, .14, .55), 5, .8)
    etincelles(T, 20, (0, 0), 1.05, (.65, .25, 1), 4, -90, .8, .005, .03, 1.7, .4)
    fini(T, "I191")


def i192():
    """Approche de l'hiver : bouclier rond de bois et de fer, col de fourrure, premiere neige."""
    base()
    matiere("planche_", (.110, .090, .095), .70, 0, trame=(1, 1, .10), ech=.30, lo=.4, hi=1.9, relief=.9, ech_r=1.2, ao=5, clair=(.42, .40, .44), patine=(.62, .72, .86), seuil=.34)
    ferre("fer_g", (.085, .105, .150), .36, patine=(.60, .74, .92), seuil=.36, clair=(.66, .78, .95), ao=6)
    matiere("poil", (.46, .43, .44), .9, 0, trame=(1, 1, 1), ech=.10, lo=.42, hi=1.7, creux=.9, ao=6, arete=0, relief=0, sombre=(.050, .050, .085))
    matiere("neige", (.80, .87, .97), .75, 0, lo=.85, hi=1.1, ech=.12, creux=.55, ao=6, sombre=(.14, .24, .48), arete=0, relief=.35, ech_r=1.2)
    gemme("glace_c", (.01, .14, .62), (.12, .56, 1.0), (.92, 1, 1), 2.6, .07, .05, .6)
    gemme("glace_p", (.04, .22, .60), (.25, .62, 1.0), (.95, 1, 1), 1.2, .06, .08, .8)
    v = Vol((-42, -14, -42), (42, 22, 42), .7)
    r, an = np.sqrt(v.X ** 2 + v.Z ** 2), np.arctan2(v.Z, v.X)
    C = B(v, r ** 2 / 150 - v.Y)
    pl = np.abs((v.X + 5.5) % 11 - 5.5)                     # joints entre les planches
    o = [plaque(v, C + 1.2 * np.clip(1 - (5.5 - pl) / .8, 0, 1) + bruit_v(v, 9, .8, 3), -2.5, 1.2, r - 33, "planche_", 26000, .6)]
    o.append(plaque(v, C - .8 * np.clip((r - 28) / 3, 0, 1), -3.0, 3.0, np.maximum(r - 36.5, 29.5 - r), "fer_g", 16000, 1.2))
    for k in range(4):                                      # pentures de fer
        a = k * PI / 2 + PI / 4
        u, w = v.X * math.cos(a) + v.Z * math.sin(a), -v.X * math.sin(a) + v.Z * math.cos(a)
        o.append(plaque(v, C, -.2, 2.6, np.maximum(np.abs(w) - (2.6 + 1.4 * np.exp(-((u - 22) / 3.5) ** 2)), np.maximum(10 - u, u - 30)), "fer_g", 4000, .7))
        for q in (17, 26):
            P = v.onto(C, [(math.cos(a) * q, 0, math.sin(a) * q)], (0, -1, 0), 2.6)[0]
            o.append(boulon(tuple(P), 1.5, "fer_g"))
    o.append(place(lathe([(13.5, -1.5), (14.2, .6), (12.5, 2.6), (10.6, 3.0), (9.6, 1.8)], 56, M["fer_g"], cap=False), (0, -.8, 0), (90, 0, 0)))
    o.append(place(displace_(lathe([(.01, 9.5), (4.5, 8.2), (8.0, 5.0), (10.0, 0)], 9, M["glace_c"], smooth=False), .3, 3), (0, -1.0, 0), (90, 0, 0)))
    for i in range(6):
        a = i * PI / 3 + PI / 6
        o.append(pique((math.cos(a) * 12.5, -3.5, math.sin(a) * 12.5), (math.cos(a), -.25, math.sin(a)), 8.5, 2.2, "fer_g", seg=4))
    g = np.random.default_rng(3)
    t = np.linspace(-.42, PI + .42, 60)                     # le col de fourrure couronne le haut
    ep = 4.4 * (.55 + .45 * np.sin(np.clip((t + .42) / (PI + .84), 0, 1) * PI) ** .5) * (1 + .10 * np.sin(t * 9))
    F_ = tu(np.stack([np.cos(t) * 38.0, np.full(60, 6.5), np.sin(t) * 38.0], 1), ep, 24, "poil")
    o.append(F_)
    for s, (L, w, nb) in enumerate(((6.4, .36, 9000), (4.6, .30, 9000))):
        V, N = None, None
        for sg in (1, -1):
            h = hairs(F_, nb // 2, L, w, "poil", 5 + s * 3 + sg, back=(sg * .40, -.05, -.30), lift=.80, mask=lambda p, sg=sg: (p[:, 0] * sg > -2).astype(float))
            o.append(h)
    n = Vol((-42, -10, 8), (42, 20, 56), .7)                # neige posee
    q = n.new()
    for i in range(26):
        a = np.interp(i / 25, [0, 1], [.38, PI - .38])
        k = .55 + .45 * math.sin(a) ** 2
        q.add(ell((math.cos(a) * 38.5 + g.normal(), 5.0 + g.normal() * 1.4, math.sin(a) * 39.5 + 3.6 * k), (4.6 * k * g.uniform(.8, 1.3), 5.4 * k, 3.4 * k * g.uniform(.8, 1.3))), 3.0)
    for x, z, s in ((-6.5, 9.8, 5), (3, 11.5, 6), (9.5, 8.6, 3.6)):
        q.add(ell((x, -4.2, z), (s, 3.0, 2.1)), 2.0)
    o.append(n.mesh((q.D + bruit_v(n, 4, .8, 3, 3)).astype(np.float32), M["neige"], 26000))
    for i in range(11):                                     # glacons sous le cercle
        a = math.radians(-162 + i * 14.4 + g.normal() * 3)
        p = np.array((math.cos(a) * 34.5, 3.5, math.sin(a) * 34.5))
        l = g.uniform(7, 17) * (1 if abs(a + PI / 2) < 1.0 else .7)
        o.append(tu([p + (0, 0, 1.5), p + (0, 0, -l * .4), p + (0, 0, -l)], [2.3, 1.4, .08], 8, "glace_p", 16))
    TR = (((0, 0, 0), (0, 0, 0), 1.04), ((0, 0, 0), (6, 0, -20), 1), ((0, 0, 0), (0, -8, 0), 1))
    tr(o, *TR)
    vue(54, 32, 4)
    lumiere((1, .97, .92), 3.0, (.35, .65, 1), 8, (.70, .88, 1), 7, (.085, .110, .170), dc=(-.60, -.50, .72))
    im = ombrage(photo(o, 72), -70, .35)
    T = Toile()
    decor(T, (.40, .62, 1), (.26, .34, .72), 192, 1.5, (0, .1), 1.0)
    fumee(T, np.exp(-((Y - .1 - .25 * X) / .30) ** 2) * .55, (.02, .035, .075), (.30, .44, .72), 4, 1.8, (-.4, .8), .6)
    sujet(T, im, (1.0, 1.6, 2.6), (1.4, 1.8, 2.4), 1.40, .9, 1.1)
    c = pt((0, -8, 0), *TR)
    halo(T, c, .30, (.20, .75, 1.7), .55, 1.6)
    halo(T, c + (-.03, .04), .045, (2.0, 2.6, 3.0), .7, 1.2)
    flocons(T, 80, 5, 1.0, (2.0, 2.2, 2.5), (.007, .024))
    fini(T, "I192")


def tete_loup(v):
    """Tete de loup sculptee, gueule entrouverte, regard vers -Y."""
    g = v.new()
    g.add(ell((0, 3, 8), (15, 13, 13)))
    g.add(limb([(0, -4, 5), (0, -14, 1), (0, -25, -3.5)], [9.5, 7.2, 5.0], 24, ((0, 0, 1), .92)), 4)
    g.add(ell((0, -28.5, -1.6), (3.6, 2.4, 2.6)), 1.0)
    g.add(limb([(0, -2, -10), (0, -12, -15), (0, -21, -17)], [6.2, 5.0, 3.0], 20), 3)
    g.sub(limb([(0, -8, -8.5), (0, -20, -10.5), (0, -30, -11.5)], [2.6, 3.0, 3.2], 20), 1.2)
    g.add(mir(limb([(2.2, -14.5, 9), (8, -11.5, 13), (15, -3, 19)], [2.4, 3.4, 2.4], 24)), 2.2)
    g.sub(mir(ell((6.6, -13.8, 7.0), (3.6, 3.6, 2.0), rot(0, -26, 0))), 1.0)
    g.add(mir(limb([(8, 3, 16), (13, 4, 27), (16.5, 6, 38)], [6.8, 5.0, .7], 20, ((0, 1, 0), .62))), 3)
    g.sub(mir(limb([(10.5, -3, 20), (14, -2.0, 28), (16, 1, 35)], [2.6, 2.4, .3], 16)), 1.4)
    for x0, x1, x2, z0, z1, z2 in ((12, 20, 24, 8, 1, -9), (11, 18, 20, 0, -9, -21), (8, 12, 12, -6, -18, -31), (13, 22, 29, 13, 10, 3)):
        g.add(mir(limb([(x0, 0, z0), (x1, 1.5, z1), (x2, 3, z2)], [6.5, 4.6, .4], 20)), 2.4)
    g.sub(mir(ell((2.0, -30.4, -1.8), (.9, 1.4, .8))), .4)
    a = np.arctan2(v.X, v.Z + 4 - v.Y * .3)
    st = np.abs(np.sin(a * 15 + .9 * np.sin(v.Y * .30) + 1.2 * np.sin(v.Z * .16))) ** .7
    return (g.D - st * .85 * sstep(-20, -6, v.Y) + bruit_v(v, 4, .8, 5, 3)).astype(np.float32)


def i193():
    """Grand hiver : le loup des glaces sort d'un grand bouclier gele."""
    base()
    gemme("glace_b", (.008, .060, .30), (.050, .26, .72), (.55, .90, 1), 1.05, .045, .10, .9)
    gemme("glace_l", (.020, .14, .48), (.14, .48, .95), (.90, 1, 1), 1.1, .055, .12, .7)
    matiere("loup", (.050, .150, .360), .30, .15, lo=.36, hi=2.3, ech=.06, vernis=.8, creux=.95, ao=6, clair=(.72, .93, 1.0), sombre=(.002, .012, .060), relief=.35, arete=1.2)
    argente("argent", (.40, .47, .60), .24, patine=(.62, .80, .98), seuil=.30)
    matiere("croc_", (.85, .92, .98), .2, 0, lo=.7, hi=1.1, creux=.6, vernis=.6, relief=.1)
    matiere("gueule_", (.006, .020, .070), .6, 0)
    lumi("oeil_g", (.45, .85, 1.0), 2.2)
    v = Vol((-42, -14, -54), (42, 24, 46), .74)
    X_, Z_ = v.X, v.Z
    w = np.where(Z_ > 8, 35.5 - .010 * (Z_ - 8) ** 2, 35.5 * np.sqrt(np.clip(1 - (np.maximum(8 - Z_, 0) / 60) ** 1.9, 0, 1)))
    top = 37 + 6.0 * np.abs(X_ / 35) ** 2 - 5.5 * np.exp(-(X_ / 7) ** 2) * -1
    R = np.maximum((np.abs(X_) - w) * .85, Z_ - top)
    C = B(v, X_ ** 2 / 110 + Z_ ** 2 / 420 - v.Y)
    fac = 2.6 * np.abs(bruit_v(v, 12, 1.0, 6, 2))
    o = [plaque(v, C - 2.2 * np.clip(-R / 14, 0, 1) + fac, -3, 1.4, R + 2.5, "glace_b", 26000, .8)]
    o[0].data.polygons.foreach_set("use_smooth", [False] * len(o[0].data.polygons))
    o.append(plaque(v, C - .9 * np.clip(1 - np.abs(R + 3.0) / 3, 0, 1), -3.4, 3.4, np.maximum(R, -R - 6.0), "argent", 22000, 1.2))
    o.append(v.mesh(bead(C - 4.2, B(v, R + 3.0), .8).astype(np.float32), M["oeil_g"], 7000))
    for s in (1, -1):
        for P in ([(34, 26), (26, 21), (21, 27), (25, 33)], [(31, -8), (22, -14), (22, -23), (28, -22)], [(20, -34), (12, -36), (8, -44)]):
            q = v.onto(C, [(s * x, 0, z) for x, z in P], (0, -1, 0), 2.6)
            o.append(tu(q, [1.9, 2.4, 1.6, .3], 9, "argent", 34))
    g = np.random.default_rng(6)
    for i in range(22):                                     # criniere de lames de glace autour du loup
        a = i * 2 * PI / 22 + g.normal() * .06
        d = np.array((math.cos(a), math.sin(a)))
        if d[1] > .30:
            continue
        l = g.uniform(11, 17) * (1.2 if d[1] < -.5 else 1.0)
        o.append(place(cristal((0, 0, 0), g.uniform(2.6, 4.0), l, (0, 0, 0), 4, "glace_l"), (d[0] * 18, -3.0, d[1] * 17 + 2), (g.uniform(14, 30), math.degrees(math.atan2(d[0], d[1])), 0)))
    w_ = Vol((-33, -34, -36), (33, 18, 42), .62)
    L = [w_.mesh(tete_loup(w_), M["loup"], 60000), H.blob((0, -13, -9.5), (4.6, 10, 3.0), "gueule_", sub=3)]
    for s in (1, -1):
        L.append(H.blob((s * 6.4, -14.2, 7.0), (2.6, 1.5, 1.25), "oeil_g", (0, s * -26, 0), 3))
        for x, y, z, l in ((3.4, -25.5, -5.8, 8.5), (4.6, -21, -5.6, 3.8), (5.0, -17, -5.4, 3.4)):
            L.append(tu([(s * x, y, z + 1.5), (s * x * .98, y - .4, z - l * .5), (s * x * .9, y + .6, z - l)], [1.5, 1.0, .06], 9, "croc_", 14))
        for x, y, z, l in ((2.3, -21.5, -15.0, 6.0), (3.4, -17, -13.2, 3.2)):
            L.append(tu([(s * x, y, z - 1), (s * x, y - .5, z + l * .5), (s * x, y, z + l)], [1.2, .8, .06], 9, "croc_", 14))
    pose(L, (0, -5, 0), (4, 0, 0), 1.08)
    o += L
    for x, l in ((-26, 9), (-17, 13), (-8, 10), (2, 15), (11, 11), (20, 12)):               # glacons au bord haut
        z = 40
    TR = (((0, 0, 3), (0, 0, 0), 1.02), ((0, 0, 0), (0, 0, 11), 1), ((0, 0, 0), (0, 5, 0), 1))
    tr(o, *TR)
    vue(55, 32, 2)
    lumiere((.95, .98, 1), 3.2, (.22, .55, 1), 6, (.60, .85, 1), 6, (.040, .065, .135), dc=(-.68, -.36, .72))
    im = ombrage(photo(o, 72), -60, .35)
    T = Toile()
    decor(T, (.16, .46, 1), (.12, .20, .62), 193, 1.0, (0, .1), .85, "rayons")
    halo(T, (0, .05), .85, (.12, .45, 1.2), .45, 1.8)
    sujet(T, im, (.7, 1.6, 3.0), (1.2, 2.0, 2.9), 1.10, .9, 1.5, .6, .6)
    for s in (1, -1):
        e = pt((s * 6.5, -22, 9), *TR)
        halo(T, e, .065, (.4, 1.4, 2.6), .60, 1.4)
        halo(T, e, .018, (2.4, 2.8, 3.0), .8, 1.2)
    e = pt((0, -36, -26), *TR)                              # l'haleine gelee
    fumee(T, np.exp(-(((X - e[0] + .05) / .30) ** 2 + ((Y - e[1] + .06) / .12) ** 2)) * .7, (.04, .10, .24), (.40, .66, 1.1), 5, 3.4, (-.4, .8), .35)
    brume(T, -.66, -1.05, (.02, .05, .13), (.35, .60, 1.0), 7, .75, 2.4)
    flocons(T, 50, 8)
    fini(T, "I193")


def i194():
    """Pionnier : la premiere botte sur la crete, le drapeau plante a cote."""
    base()
    cuiré("cuir_b", (.150, .066, .028))
    cuiré("cuir_n", (.045, .030, .026))
    ferre("acier_n", (.150, .165, .205), .30, clair=(.80, .86, .95), ao=5)
    dore()
    pierre_("roc_", (.125, .115, .125), patine=(.75, .82, .92), seuil=.33, ao=12)
    matiere("bois_", (.150, .082, .038), .6, 0, trame=(1, 1, .12), ech=.3, relief=.6, ao=5)
    nacre("nacre", .9, .6)
    v, g = chausse(34, [12.5, 11.0, 9.4, 8.6], [(0, -8, 8.2), (0, -20, 6.6), (0, -30, 5.2)], [8.4, 8.4, 7.6, 4.6], -40, lx=18, pas=.55)
    an = np.arctan2(v.Y - 3, v.X)
    pli = 1.1 * np.abs(np.sin(v.Z * .5 + 1.2 * np.sin(an))) * np.exp(-((v.Z - 17) / 7) ** 2) + .6 * np.abs(np.sin((v.Y + v.Z) * .5)) * np.exp(-((v.Y + 13) / 6) ** 2)
    F = (g.D + pli + bruit_v(v, 5, .5, 3)).astype(np.float32)
    b = [v.mesh(smax(F, B(v, np.maximum(1.6 - v.Z, v.Z - 34)), .6).astype(np.float32), M["cuir_b"], 24000)] + semelle(v, g.D, "cuir_n", 3.6, 7.0, 1.9)
    b.append(plaque(v, F, .2, 3.2, np.maximum(v.Z - 36.5, 26 - v.Z + 1.6 * np.sin(an * 5)), "cuir_n", 9000, 1.0))        # revers
    b.append(plaque(v, F, .2, 2.6, np.maximum((v.Y + 21) - (v.Z - 8) * .4 + .02 * v.X ** 2, 3 - v.Z), "acier_n", 6000, .9))     # bout ferre
    b.append(plaque(v, F, .2, 1.7, np.maximum(-(v.Y - 8) - (v.Z - 8) * .15, np.maximum(3 - v.Z, v.Z - 19)), "acier_n", 5000, .7))
    for z, t in ((12.5, .34), (20.5, .10), (24.8, .05)):
        q = np.abs((v.Z - z) - t * (v.Y + 2)) - 1.7
        b.append(plaque(v, F, .3, 2.0, q, "cuir_n", 6000, .6))
        for s in (1, -1):
            P = v.onto(F, [(0, -1, z)], (s, 0, 0), 2.0, 40)[0]
            k = [tu([(x * 3.0, 0, y * 2.8) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))], .8, 6, "or_", lisse=False), tu([(-3.0, 0, 0), (1.6, -.6, 0)], .6, 6, "or_")]
            for f in k:
                place(f, (0, 0, 0), (0, 0, 90 * s))
                b.append(place(f, tuple(P + (s * .4, 0, 0))))
    TB = (((0, 0, 0), (0, 0, 66), 1.12), ((0, 0, 0), (0, -9, 0), 1), ((-15, -8, -27), (0, 0, 0), 1.0))
    tr(b, *TB)
    r_ = np.random.default_rng(5)
    o = []
    for i, (x, y, z, s) in enumerate(((-26, -6, -44, 30), (2, -4, -40, 32), (30, 4, -45, 30), (-48, 6, -56, 30), (52, 8, -58, 28), (12, -18, -56, 30), (-14, -20, -60, 32), (40, -12, -62, 26))):       # la crete
        o.append(place(rock(80 + i, (s * 1.5, s, s * 1.0), 16, 5, .5, .9, .02, .05, M["roc_"]), (x, y, z), (r_.uniform(-15, 15), r_.uniform(-14, 14), r_.uniform(0, 360))))
    ha = [tu([(0, 0, -30), (0, 0, 20), (0, 0, 84)], [2.2, 2.0, 1.8], 12, "bois_", 40), place(lathe([(1.8, -4), (3.4, -2), (3.6, 0), (2.0, 2)], 20, M["or_"], cap=False), (0, 0, 80))]
    ha.append(place(relief([(0, 0), (4.0, 7), (0, 20), (-4.0, 7)], 1.8, "or_", .8, .4, faces=1200), (0, 0, 82)))
    for z in (-6, 2, 74, 30):
        ha.append(bague(z, 2.6, 1.2, "or_"))
    n, m = 46, 70                                           # l'etoffe : claque vers la gauche, queue d'aronde dechiree
    U_, S_ = np.meshgrid(np.linspace(0, 1, m), np.linspace(0, 1, n))
    L_ = 74 * (1 - .24 * (1 - np.abs(S_ * 2 - 1)) + .03 * np.sin(S_ * 40))
    x = -U_ * L_
    y = 6.5 * U_ ** .7 * np.sin(U_ * 9.0 + S_ * 1.3) + 1.5 * np.sin(U_ * 19 + S_ * 5) * U_
    z = 73 - S_ * 40 * (1 - .10 * U_) - 9 * U_ ** 1.6 + 3.0 * np.sin(U_ * 7 + 1) * U_
    G = np.stack([x, y, z], 2)
    dr = cloth(G, "nacre", None, thick=.8)
    V = getV(dr)
    u, s_ = np.clip(-V[:, 0] / 74, 0, 1), np.clip((73 - V[:, 2] - 9 * np.clip(-V[:, 0] / 74, 0, 1) ** 1.6) / 40, 0, 1)
    c = np.tile(np.array((.62, .030, .022)), (len(V), 1)) * (1 + .5 * fbm(V / 6, 3, 2))[:, None]
    qx, qz = (u * 74 - 27), (s_ - .5) * 40                  # etoile de boussole brodee d'or
    rr, aa = np.hypot(qx, qz), np.arctan2(qz, qx)
    et = rr * (1 + 1.9 * np.abs(np.sin(aa * 2)) ** .7) - 14.5
    ou = np.maximum(sstep(.8, -.4, et), np.maximum(sstep(1.0, .3, np.abs(rr - 9.6) - .3), sstep(1.2, .5, np.abs(np.abs(s_ - .5) * 40 - 17.2))))
    c = c + (np.array((.95, .56, .13)) * (1 + .3 * fbm(V / 2, 2, 5))[:, None] - c) * ou[:, None]
    set_col(dr, "peint", np.c_[np.clip(c, 0, 1), .03 + .16 * ou])
    ha.append(dr)
    for z in (72, 34):
        ha.append(tu([(1, 0, z), (-2, -1.5, z), (-5, 0, z - 1)], .8, 7, "cuir_n", 12))
    TH = (((20, 8, -32), (0, 9, 0), .98),)
    tr(ha, *TH)
    vue(56, 32, 2)
    lumiere((1, .93, .80), 3.4, (1, .55, .22), 8, (1, .72, .40), 9, (.095, .100, .135), dc=(-.60, -.50, .70))
    im = ombrage(photo(o + b + ha, 72), -90, .30)
    T = Toile()
    decor(T, (1, .55, .20), (.30, .36, .70), 194, 1.0, (.45, -.25), .80)
    s0 = (.42, -.20)
    rayons(T, s0, (1.5, .75, .25), .8, 4, 5, 1.2)
    halo(T, s0, .50, (1.6, .75, .22), .75, 1.5)
    for k, (h, a, c) in enumerate(((-.12, .22, (.17, .10, .15)), (-.32, .20, (.085, .055, .095)))):             # chaines de montagnes
        l = h + a * (np.abs(bruit(X * (2.1 + k), 0 * X, 5, 40 + k, True)) * 1.6 - .4)
        m_ = sstep(-.01, .01, l - Y)
        nei = sstep(.10, .0, l - Y + .05 * bruit(X * 14, Y * 14, 3, 6))
        T.couvre(np.array(c)[None, None] * (1 + 1.6 * nei * (.5 + .5 * sstep(-.2, .3, bruit(X * 7, Y * 5, 3, 8))))[..., None], m_)
    sujet(T, im, (2.0, 1.4, .8), (2.8, 1.5, .6), 1.45, .85, 1.1)
    brume(T, -.74, -1.08, (.05, .045, .075), (.62, .46, .48), 6, .7)
    etincelles(T, 20, s0, 1.2, (1, .70, .30), 3, 160, .8, .005, .03, 1.6, .2)
    fini(T, "I194")


# ================================================================== 195 a 204
def i195():
    """Ange gardien : un ange de pierre veille, ailes repliees, aureole vivante."""
    base()
    pierre_("pierre_a", (.265, .275, .320), ech=.05, ao=11, clair=(.80, .82, .92), sombre=(.022, .026, .055), patine=(.090, .150, .105), seuil=.22)
    matiere("nacre_p", (.3, .3, .35), .9, 0)
    nacre("nacre", .25, .85)
    lumi("aure", (1.0, .74, .26), 3.2)
    dore()
    v = Vol((-32, -26, -60), (32, 24, 50), .66)
    g = v.new()
    Xv, Yv, Zv = v.X, v.Y, v.Z
    rob = np.interp(Zv, [-60, -30, 0, 14, 22], [25, 20, 15.5, 16.5, 10])      # robe
    an = np.arctan2(Xv, -Yv)
    pl = (1.7 * np.sin(an * 11 + .6 * np.sin(Zv * .08)) + .8 * np.sin(an * 19 + 1)) * sstep(8, -40, Zv)
    g.D = np.maximum((np.sqrt(Xv ** 2 + (Yv / .78) ** 2) - rob - pl) * .75, Zv - 22).astype(np.float32)
    g.add(mir(limb([(3, 0, 21), (11, 0, 18), (17, -1, 10)], [6.5, 6.5, 6.0], 20)), 5)
    capu = np.maximum(np.maximum(ell((0, -1.5, 31), (12.8, 15, 15), rot(16, 0, 0))[0](Xv, Yv, Zv), limb([(0, -9, 37), (0, 2, 45), (0, 10, 43)], [6.0, 5.0, 2.0], 18)[0](Xv, Yv, Zv) * 0 - 99), -ell((0, -15.5, 28.0), (7.8, 14.5, 11.2), rot(16, 0, 0))[0](Xv, Yv, Zv))
    g.D = smin(g.D, (capu + .5 * np.sin(np.arctan2(Xv, Zv - 26) * 13)).astype(np.float32), 1.6)
    g.add(mir(limb([(17, -1, 10), (19, -7, -3), (11, -15, 1), (3, -18.5, 7)], [6.4, 7.0, 5.6, 3.2], 30)), 3)     # manches
    g.add(mir(limb([(2.4, -18.5, 6), (1.7, -19.5, 12), (.7, -18.5, 18.5)], [2.4, 2.0, .9], 18)), .7)              # mains jointes
    for z in (-6, -9):
        g.add(limb([(-15.5, 0, z), (-10, -10, z - .8), (0, -13, z - 1.4), (10, -10, z - .8), (15.5, 0, z)], [1.3] * 5, 30), 1.0)
    D = (g.D + bruit_v(v, 5, .9, 4, 4)).astype(np.float32)
    D = np.maximum(D, -np.maximum(np.abs(Xv + 9 + 3 * np.sin(Zv * .2)) - np.interp(Zv, [-60, -22, -10], [1.4, .7, 0]), Yv + 5))
    o = [v.mesh(D.astype(np.float32), M["pierre_a"], 80000)]
    pierre_("pierre_f", (.300, .305, .345), ech=.05, grain=.3, ao=3, clair=(.80, .82, .92), sombre=(.022, .026, .055), relief=.10, arete=.4, ar=.5)
    M.setdefault("peau", M["pierre_f"])
    _, te = tete_femme(h=.26)
    vis = []
    for i, q in enumerate(te):
        if i and q.data.materials and q.data.materials[0] == M.get("lash"):
            bpy.data.objects.remove(q)
            continue
        q.data.materials.clear()
        q.data.materials.append(M["pierre_f"])
        vis.append(q)
    E = np.asarray(EYE, float)
    for s in (1, -1):                                       # paupieres closes
        vis.append(H.blob(tuple(E + (s * 2.95, -5.25, .02)), (1.75, 1.35, .95), "pierre_f", sub=3))
    tr(vis, (tuple(-E), (0, 0, 0), 1), ((0, 0, 0), (15, 0, 0), .92), ((0, -2.8, 30.5), (0, 0, 0), 1))
    o += vis
    w = aile([(8, 12), (17, 29), (27, 39), (36, 36), (39, 24)], (-88, -88, -86, -88, -94), (58, 74, 84, 82, 66), 7.0, (.105, .115, .160), (.52, .55, .64), (10, 11, 12), 5, (1.0, .56, .32), (.02, .05), os_c=(.46, .48, .56), r=3.8, courbe=-.10)
    pose(w, (0, 7, 0))
    for q in w:
        displace_(q, .35, 3, 2)
    o += w + miroir(w)
    t = np.linspace(0, 2 * PI, 80)
    au = [tu(np.stack([np.cos(t) * 16, 0 * t, np.sin(t) * 16], 1), 1.0, 10, "aure")]
    for i in range(16):
        a = i * PI / 8
        au.append(tu([(math.cos(a) * 17.5, 0, math.sin(a) * 17.5), (math.cos(a) * (24 if i % 2 == 0 else 21), 0, math.sin(a) * (24 if i % 2 == 0 else 21))], [.75, .1], 6, "aure"))
    pose(au, (0, 6, 34), (6, 0, 0))
    o += au
    TR = (((0, 0, 2), (0, 0, 10), .98),)
    tr(o, *TR)
    point(place_pts(np.array([(0., 2, 50)]), *TR)[0], (1, .72, .28), 22, 6)
    vue(55, 32, -3, 0, (0, 0, 3))
    lumiere((1, .94, .82), 3.0, (1, .70, .30), 8, (.45, .65, 1), 9, (.075, .085, .125), dc=(-.60, -.50, .74))
    im = ombrage(photo(o, 72), -90, .40, -.1, 1.0)
    c = pt((0, 6, 34), *TR)
    T = Toile()
    decor(T, (1, .66, .24), (.26, .36, .75), 195, 1.05, tuple(c), .85)
    rayons(T, c, (1.7, 1.05, .40), 1.0, 5, 6, 1.2)
    halo(T, c, .55, (1.5, .85, .28), .70, 1.6)
    sujet(T, im, (2.4, 1.6, .7), (.9, 1.4, 2.4), 1.32, .85, 1.2)
    anneau(T, c, .285, .030, (1, .78, .32), .98, .8, 3, .1)
    halo(T, c, .36, (1.6, .95, .35), .35, 1.6)
    brume(T, -.66, -1.05, (.03, .03, .055), (.42, .40, .50), 6, .75)
    poussiere(T, 24, (2.2, 1.5, .7), 5)
    fini(T, "I195")


def i196():
    """Redemption : la colonne de lumiere tombe sur le calice."""
    base()
    dore()
    pierre_("marbre_", (.42, .41, .42), ech=.05, ao=9, clair=(.95, .92, .86))
    gemme("rubis_v", (.0, .22, .12), (.10, 1.0, .55), (.9, 1, .9), 2.6, .08, .05, .4)
    lumi("nectar", (1.0, .86, .48), 3.4)
    o = [lathe([(.01, -30), (15, -30), (16.5, -28.6), (15.5, -26.6), (11, -25), (6, -22), (3.6, -17), (3.3, -12), (6.0, -9.5), (6.6, -7.5), (6.0, -5.5), (3.4, -3.5), (4.2, -.5), (9.5, 2.5), (15.0, 7.5), (17.8, 14), (18.6, 22), (19.6, 24.5), (18.4, 25.2), (16.8, 22.5), (15.6, 14), (10, 7), (.01, 5)], 72, M["or_"])]
    o.append(lathe([(.01, 20.6), (12, 20.7), (16.9, 21.4)], 48, M["nectar"], cap=False))
    for i in range(8):                                      # godrons et cabochons
        a = i * PI / 4 + PI / 8
        c, s = math.cos(a), math.sin(a)
        o.append(tu([(c * 5, s * 5, .6), (c * 12.8, s * 12.8, 4.2), (c * 17.6, s * 17.6, 10.5), (c * 18.8, s * 18.8, 16)], [.6, 1.8, 1.8, .2], 8, "or_", 26))
        if i % 2 == 0:
            o.append(H.blob((c * 6.4, s * 6.4, -7.5), (1.9, 1.9, 1.7), "rubis_v", sub=3))
        a += PI / 8
        c, s = math.cos(a), math.sin(a)
        o.append(H.blob((c * 18.0, s * 18.0, 14.5), (2.5, 2.5, 3.1), "rubis_v", sub=3))
        t = np.linspace(0, 2 * PI, 20)
        u, w = np.array((-s, c, 0)), np.array((0, 0, 1.))
        o.append(tu(np.array((c * 18.6, s * 18.6, 14.5)) + np.outer(np.cos(t) * 2.9, u) + np.outer(np.sin(t) * 3.5, w), .65, 6, "or_"))
    for z, r in ((19.8, 18.9), (-26.8, 15.6)):
        t = np.linspace(0, 2 * PI, 80)
        o.append(tu(np.stack([np.cos(t) * r, np.sin(t) * r, 0 * t + z], 1), .8, 7, "or_"))
    for s in (1, -1):                                       # deux anses en ailes
        o.append(tu([(s * 17.5, 0, 9), (s * 27, 0, 6), (s * 33, 0, 14), (s * 31, 0, 26), (s * 23, 0, 24), (s * 19, 0, 19)], [1.8, 2.3, 2.2, 1.9, 1.6, 1.0], 10, "or_", 50))
        for i in range(4):
            o.append(horn([(s * (31.5 - i * 1.2), 0, 11 + i * 4.6), (s * (39 - i * .5), 0, 15 + i * 6.0), (s * (43 - i * 1.5), 0, 23 + i * 6.6)], 1.7, .1, "or_", 14, 7))
    g = np.random.default_rng(3)
    au = [place(block(66, 46, 9, 3, M["marbre_"], 20, 1.3), (0, 0, -39.5)), place(block(86, 60, 14, 4, M["marbre_"], 20, 1.6), (4, 2, -54), (0, 0, 5))]
    for i in range(12):
        s = g.uniform(3, 9)
        au.append(place(rock(120 + i, (s * 1.3, s, s * .8), 11, 3, .5, .9, .02, .04, M["marbre_"]), (g.choice((-1, 1)) * g.uniform(24, 48), g.uniform(-20, 0), -38 + g.uniform(-4, 1)), tuple(g.uniform(0, 360, 3))))
    TR = (((0, 0, -4), (0, 0, 12), .92),)
    tr(o + au, *TR)
    vue(54, 32, 14)
    lumiere((1, .96, .86), 2.6, (.30, 1, .70), 7, (1, .80, .45), 7, (.070, .100, .105), dc=(-.30, -.40, 1.0))
    point((0, -4, 44), (1, .92, .66), 70, 9)
    point((0, 0, 20), (1, .88, .55), 14, 6)
    im = photo(o + au, 72)
    c = pt((0, 0, 21), *TR)
    T = Toile()
    decor(T, (.18, .85, .66), (.08, .34, .56), 196, 1.15, (0, 0), .95)
    x = X - c[0]                                            # la colonne : nappes verticales striees
    st = np.clip(.55 + bruit(X * 16, Y * .7, 4, 5) * 1.5, 0, 1.3)
    haut = sstep(-.55, .35, Y)
    for l, k, col in ((.62, .42, (.55, 1.1, .75)), (.36, .62, (1.5, 1.20, .52)), (.19, .85, (2.2, 1.9, 1.1))):
        T.ajoute(np.exp(-(np.abs(x) / (l * (.75 + .25 * haut))) ** 4) * (.35 + .65 * st) * k * (.45 + .55 * haut), col)
    for s in (1, -1):
        T.ajoute(np.exp(-((np.abs(x - s * .37) / .018)) ** 1.4) * (.3 + .7 * st) * .8, (1.8, 1.7, 1.1))
    halo(T, c, .52, (1.6, 1.4, .70), .70, 1.5)
    sujet(T, im, (1.0, 2.4, 1.6), (2.6, 2.2, 1.2), 1.22, .75, 1.2)
    T.ajoute(np.exp(-(np.abs(x) / .30) ** 4) * (.3 + .7 * st) * sstep(c[1] - .12, c[1] + .10, Y) * .55, (1.8, 1.6, 1.0))
    halo(T, c, .30, (2.2, 1.9, 1.0), .75, 1.5, .5)
    halo(T, c, .10, (2.8, 2.7, 2.2), .8, 1.4, .5)
    for i in range(3):                                      # ondes de lumiere autour de la coupe
        anneau(T, (c[0], c[1] - .05 - i * .20), .50 + i * .16, .018, (1, .90, .55), .26, .55 - i * .12, i, .3)
    etincelles(T, 44, (c[0], .2), .95, (1, .92, .60), 5, 90, .5, .0055, .05, 2.2, .05)
    poussiere(T, 20, (2.0, 2.2, 1.4), 7)
    fini(T, "I196")


def i197():
    """Benediction de Mikael : le calice d'argent penche, l'eau pure deborde."""
    base()
    argente("argent", (.52, .55, .62), .20)
    dore("or_", c=(.52, .33, .11))
    gemme("saphir", (.01, .06, .45), (.06, .40, 1.0), (.75, .95, 1), 2.4, .08, .04, .4)
    gemme("eau_", (.03, .30, .72), (.22, .75, 1.0), (.95, 1, 1), 2.0, .09, .03, .8)
    o = [lathe([(.01, -44), (20, -44), (21.5, -42.4), (20.5, -40.0), (13, -37), (7.0, -33), (4.6, -27), (4.0, -20), (6.6, -17.5), (8.0, -14.0), (6.6, -10.5), (4.4, -8), (6.0, -4.5), (15, -.5), (23, 6), (27.4, 15), (28.6, 26), (30.4, 31), (30.8, 33), (29.4, 33.8), (27.4, 31), (25.6, 20), (18, 8), (.01, 4)], 96, M["argent"])]
    e = lathe([(.01, 28.6), (16, 28.6), (27.2, 28.9)], 64, M["eau_"], cap=False)
    apply_mod(e, "SUBSURF", subdivision_type="SIMPLE", levels=2, render_levels=2)
    V = getV(e)
    q = np.hypot(V[:, 0], V[:, 1])
    V[:, 2] += .9 * np.cos(q * .85) * np.exp(-q / 22) * 1.6 + .5 * fbm(V / 5, 3, 3)
    setV(e, V)
    o.append(e)
    for i in range(10):                                     # petales repousses sur la coupe
        a = i * PI / 5
        c, s = math.cos(a), math.sin(a)
        P = [np.array((c * r, s * r, z)) for r, z in ((8.5, -3.4), (17, .2), (24.0, 6.4), (27.4, 13.5))]
        u = np.array((-s, c, 0))
        for sg in (1, -1):
            o.append(tu([P[0], P[1] + u * sg * 4.2, P[2] + u * sg * 5.4, P[3] + (0, 0, 3.0)], [.5, 1.1, 1.1, .4], 7, "argent", 26))
        o.append(tu([P[1], P[2] + (0, 0, .4), P[3]], [.3, 2.0, .3], 8, "argent", 20))
        a += PI / 10
        c, s = math.cos(a), math.sin(a)
        o.append(H.blob((c * 28.0, s * 28.0, 21.5), (2.0, 2.0, 2.0), "or_", sub=3))
        if i % 2 == 0:
            o.append(H.blob((c * 7.6, s * 7.6, -14), (2.1, 2.1, 2.5), "saphir", sub=3))
            o.append(H.blob((c * 17.8, s * 17.8, -38.4), (2.2, 2.2, 1.4), "saphir", sub=3))
    for z, r, m, w in ((25.6, 28.9, "or_", .95), (17.4, 28.0, "or_", .8), (-41.6, 21.3, "or_", .9), (-17.4, 6.9, "or_", .7), (-10.6, 6.9, "or_", .7)):
        t = np.linspace(0, 2 * PI, 90)
        o.append(tu(np.stack([np.cos(t) * r, np.sin(t) * r, 0 * t + z], 1), w, 8, m))
    TR = (((0, 0, 4), (0, 0, 9), .93), ((0, 0, 0), (0, -24, 0), 1), ((3, 0, 1), (0, 0, 0), 1))
    tr(o, *TR)
    vue(54, 34, 25)
    lumiere((1, .98, .94), 2.8, (.20, .60, 1), 9, (.45, .85, 1), 8, (.075, .110, .170), dc=(-.45, -.55, .80))
    point(place_pts(np.array([(0., 0, 44)]), *TR)[0], (.4, .8, 1), 26, 6)
    im = ombrage(photo(o, 72), -70, .30)
    c = pt((0, 0, 30), *TR)
    T = Toile()
    decor(T, (.18, .62, 1), (.10, .22, .72), 197, 1.05, tuple(c), .85)
    rayons(T, c, (.5, 1.2, 2.0), .6, 5, 5, 1.1)
    halo(T, c, .60, (.18, .70, 1.6), .60, 1.6)
    b0 = pt((-29, -8, 33), *TR)                             # l'eau deborde par le cote bas et tombe
    sujet(T, im, (.8, 1.6, 2.8), (1.2, 2.0, 2.8), 1.12, .85, 1.1)

    def nappe(P, w, seed, k=1.0):
        I, t, s = trait(P, w, 30, bruit(X * 4, Y * 2.5, 3, seed) * .035)
        st = np.clip(.52 + 1.5 * bruit(s * 6, t * 3.2 + s, 4, seed), 0, 1.2)
        q = np.clip(I, 0, 1)
        A_ = sstep(.02, .16, q) * (1 - .35 * sstep(.6, 1, t))
        T.ajoute(flou(q, 14) * .35 * k, (.10, .55, 1.3))
        T.couvre(rampe(np.clip(.14 + .80 * st * q ** .6 + .14 * np.exp(-((q - .14) / .10) ** 2), 0, 1), EAU) * k, A_ * (.55 + .45 * np.clip(st, 0, 1)))
    for i, (dx, w0, l, k) in enumerate(((-.075, .050, 1.05, 1.0), (-.020, .034, .62, .95), (-.125, .030, .80, .95), (.030, .022, .42, .9), (-.165, .016, .50, .9))):
        P = [b0 + (.16 + dx * .4, .05 - i * .008), b0 + (.02 + dx * .7, .03), b0 + (dx, -.10), b0 + (dx * 1.15 - .01, -.10 - l * .35), b0 + (dx * 1.05 + .015 * (-1) ** i, -.10 - l * .7), b0 + (dx * 1.2, -.10 - l)]
        nappe(P, [w0 * .7, w0 * 1.3, w0 * 1.2, w0 * .8, w0 * .9, w0 * .15], 3 + i, k)
    gouttes(T, [(b0 + (-.08, -.55), .07), (b0 + (-.10, -.85), .09), (b0 + (-.05, -.35), .06)], 8, 34, (.006, .018))
    g = np.random.default_rng(4)
    for i in range(46):                                     # eclaboussures
        a = g.normal() * .8 + (PI * .62 if i % 2 else -PI * .55)
        p = (c + np.array((g.uniform(-.30, .30), .03)) if i % 2 else b0 + (-.06, -.15)) + np.array((math.cos(a), math.sin(a))) * g.uniform(.05, .50)
        r = g.uniform(.008, .024)
        q = np.hypot(X - p[0], Y - p[1]) / r
        T.couvre(rampe(np.clip(.75 - .4 * ((X - p[0]) - (Y - p[1])) / r, 0, 1), EAU), sstep(1.05, .7, q) * .95)
        halo(T, p + (-r * .3, r * .35), r * .35, (2.4, 2.7, 3.0), 1.0, 1.6)
    halo(T, c, .30, (.40, 1.2, 2.0), .45, 1.6, .55)
    halo(T, c + (-.08, .03), .05, (2.4, 2.8, 3.0), .8, 1.3, .5)
    etincelles(T, 20, c, .8, (.6, .92, 1), 4, 90, .7, .005, .03, 1.8, .2)
    fini(T, "I197")


def i198():
    """Encensoir ardent : l'or ajoure balance, braises au ventre, fumee rose."""
    base()
    dore()
    ferre("fer_n", (.050, .040, .050), .42, ao=5)
    lave("braise", (.030, .008, .010), (1.0, .22, .05), .10, .16, 9.0)
    lumi("feu_l", (1.0, .30, .08), 3.0)
    gemme("rose_g", (.30, .01, .10), (1.0, .16, .45), (1, .80, .90), 2.6, .08, .05, .4)
    v = Vol((-28, -28, -26), (28, 28, 34), .55)
    r, an, Z_ = np.sqrt(v.X ** 2 + v.Y ** 2), np.arctan2(v.X, -v.Y), v.Z
    zz, rr = [-26, -22, -16, -8, 0, 6, 12, 18, 24, 29, 34], [6, 9, 16.5, 21.5, 23.5, 22.5, 19.8, 15.5, 10, 6, 5]
    C = B(v, (r - np.interp(Z_, zz, rr)) * .82)
    lob = .8 * np.abs(np.sin(an * 5)) * sstep(24, 16, np.abs(Z_ + 2))
    trous = np.full(v.n, 9., np.float32)
    for k in range(10):                                     # percees en gouttes, deux rangs
        a = k * PI / 5
        w = ((an - a + PI) % (2 * PI) - PI) * np.interp(Z_, zz, rr)
        q = np.hypot(w / (3.4 * np.interp(Z_, [5, 9, 19], [.5, 1, .08])), (Z_ - 11.0) / 6.6) - 1
        trous = np.minimum(trous, q * 3)
        w = ((an - a - PI / 10 + PI) % (2 * PI) - PI) * np.interp(Z_, zz, rr)
        trous = np.minimum(trous, (np.hypot(w / 2.7, (Z_ + 8.0) / 3.8) - 1) * 3)
    D = plate(C - lob, -2.0, .6, B(v, np.maximum(np.maximum(-24 - Z_, Z_ - 31), -trous)), .7)
    o = [v.mesh(D.astype(np.float32), M["or_"], 60000)]
    o.append(v.mesh(smax(bead(C - lob - .6, B(v, trous - .5), .55), B(v, np.maximum(-24 - Z_, Z_ - 31)), .2).astype(np.float32), M["or_"], 20000))
    o.append(displace_(H.blob((0, 0, -3), (18.5, 18.5, 14.5), "braise", sub=5), 1.8, 4, 2))
    for z, R, e in ((0.4, 24.6, 1.9), (-2.6, 24.2, .8), (3.4, 23.8, .8), (24.5, 10.2, 1.1), (-22, 9.6, 1.2)):
        o.append(place(lathe([(R - e, -e), (R, -e * .5), (R + e * .25, 0), (R, e * .5), (R - e, e)], 72, M["or_"], cap=False), (0, 0, z)))
    o.append(lathe([(.01, -38), (12, -38), (13.4, -36.6), (12.2, -34.8), (6.5, -33), (4.2, -30), (5.0, -26.5), (9, -23), (.01, -22)], 48, M["or_"]))
    o.append(lathe([(4.4, 29), (7.2, 31), (7.6, 33), (4.0, 36), (2.6, 40), (3.8, 43), (3.0, 46.5), (.01, 49)], 32, M["or_"]))
    A_ = []
    for i in range(3):                                      # trois oreilles et trois chaines
        a = i * 2 * PI / 3 + .55
        d = np.array((math.sin(a), -math.cos(a), 0))
        o.append(H.blob(tuple(d * 25.4 + (0, 0, .4)), (3.6, 3.6, 4.2), "rose_g", sub=3))
        o.append(tu([d * 24 + (0, 0, 3), d * 29 + (0, 0, 5), d * 28 + (0, 0, 10), d * 24.5 + (0, 0, 8)], 1.2, 8, "or_", 24))
        A_.append(d * 27 + (0, 0, 10))
        o += chaine([d * 27 + (0, 0, 9), d * 18 + (0, 0, 36), d * 8 + (0, 0, 62), d * 2 + (0, 0, 84), (0, 0, 110)], 1.9, .72, "or_", i)
    o.append(place(lathe([(1.5, -2), (9, -1), (9.6, .4), (8.6, 1.6), (1.5, 2.2)], 36, M["or_"], cap=False), (0, 0, 62)))
    TR = (((0, 0, -6), (0, 0, 0), 1.0), ((0, 0, -50), (0, 0, 0), 1), ((0, 0, 0), (0, 17, 0), 1), ((11, 0, 46), (0, 0, 0), 1))
    tr(o, *TR)
    c3 = place_pts(np.array([(0., 0, 4)]), *TR)[0]
    point(c3 + (0, 0, 14), (1, .30, .10), 10, 3)
    vue(54, 32, 12)
    lumiere((1, .94, .84), 3.0, (1, .30, .55), 9, (1, .55, .30), 8, (.110, .070, .100), dc=(-.55, -.55, .72))
    im = ombrage(photo(o, 72), -65, .30)
    c = pt((0, 0, 0), *TR)
    T = Toile()
    decor(T, (1, .30, .52), (.55, .18, .62), 198, .95, tuple(c + (0, .1)), .85)
    halo(T, c, .70, (1.2, .30, .35), .45, 1.6)
    # fumee qui suit le balancement : derriere, puis devant

    def volute(P, w, seed, op, k=1.0):
        I, t, s = trait(P, w, 40, bruit(X * 2.0, Y * 2.0, 3, seed) * .13, bruit(X * 2.0, Y * 2.0, 3, seed + 1) * .13)
        n = np.clip(.5 + 1.5 * bruit(s * 1.9 + .8 * np.sin(t * 7 + seed), t * 3.4, 4, seed + 2), 0, 1.15)
        l = np.clip(.30 + .60 * n - .22 * s, 0, 1)[..., None]
        C_ = np.array((.22, .022, .10)) * (1 - l) + np.array((1.75, .60, 1.05)) * k * l
        T.couvre(C_, np.clip(I, 0, 1) ** .75 * (.25 + .75 * n) * (1 - .45 * t) * op)
    h = pt((0, 0, 30), *TR)
    volute([h + (0, -.1), h + (-.18, .18), h + (-.50, .30), h + (-.62, .62), h + (-.40, .92)], [.12, .24, .32, .38, .44], 4, .98)
    volute([c + (-.30, .05), c + (-.62, .10), c + (-.88, -.05), c + (-1.1, .10)], [.10, .22, .30, .34], 9, .9, .85)
    sujet(T, im, (2.4, .8, 1.3), (2.6, 1.3, .7), 1.25, .85, 1.2)
    volute([h + (.02, -.16), h + (.16, .05), h + (.10, .28), h + (.30, .50)], [.05, .13, .19, .26], 14, .80, 1.1)
    volute([c + (.12, -.02), c + (.36, .02), c + (.55, .18), c + (.85, .16)], [.05, .13, .20, .26], 19, .75, 1.0)
    halo(T, c, .34, (1.8, .45, .20), .45, 1.6)
    etincelles(T, 46, c, 1.0, FEU, 6, 100, .9, .0055, .04, 2.3, .15)
    fini(T, "I198")


def courant(T, P, w, seed=0, k=1.0, op=.96, pal=EAU):
    """Riviere peinte le long d'un chemin : filets d'eau, liseres clairs, ecume au bout."""
    I, t, s = trait(P, w, 44, bruit(X * 3, Y * 3, 3, seed) * .04, bruit(X * 3, Y * 3, 3, seed + 1) * .04)
    q = np.clip(I, 0, 1)
    st = np.clip(.5 + 1.6 * bruit(s * 4.5 + .5 * np.sin(t * 9), t * 4.0, 4, seed + 4), 0, 1.25)
    T.assombrit(flou(sstep(.02, .3, q), 10) * .45)
    T.ajoute(flou(q, 16) * .40 * k, (.06, .45, 1.2))
    T.couvre(rampe(np.clip(.16 + .66 * st * q ** .4 + .42 * np.exp(-((q - .10) / .07) ** 2) + .16 * q * (s < 0), 0, 1), pal) * k, sstep(.015, .12, q) * op)
    return q, t


def gouttes(T, L, seed=0, n=40, r=(.006, .020), pal=EAU):
    g = np.random.default_rng(seed)
    for i in range(n):
        c, R = L[int(g.integers(len(L)))]
        p = np.asarray(c, float) + g.normal(size=2) * R
        q = g.uniform(*r)
        d = np.hypot(X - p[0], Y - p[1]) / q
        T.couvre(rampe(np.clip(.72 - .45 * ((X - p[0]) - (Y - p[1])) / q, 0, 1), pal), sstep(1.05, .7, d) * .95)
        halo(T, p + (-q * .3, q * .35), q * .35, (2.4, 2.7, 3.0), 1.0, 1.6)


def i199():
    """Baton des eaux vives : une crosse d'azur, une riviere en descend."""
    base()
    dore("corail", (.030, .170, .420), .30, clair=(.45, .85, 1.0), sombre=(.002, .012, .050))
    dore("argent")
    gemme("perle_", (.02, .22, .62), (.18, .72, 1.0), (1, 1, 1), 3.4, .08, .04, .6)
    lumi("filet_", (.35, .90, 1.0), 2.4)
    t = np.linspace(0, 1, 120)
    fu = np.array([(0, 0, -105 + 108 * q) for q in t[:60]])
    a = np.linspace(PI, -PI * 1.05, 90)                     # la crosse s'enroule comme une vague
    R = np.interp(np.linspace(0, 1, 90), [0, .5, 1], [23, 19, 9])
    cr = np.stack([23 + np.cos(a) * R, 0 * a, 13 + np.sin(a) * R * 1.05], 1)
    P = np.concatenate([fu, cr[2:]])
    r = np.interp(np.linspace(0, 1, len(P)), [0, .42, .6, .85, 1], [3.6, 4.2, 5.2, 3.6, .8])
    q = tube(P, r, 22, M["corail"])
    V, N = getV(q), getN(q)
    k = np.arange(len(V))
    s_, an = np.minimum(k // 23, len(P) - 1), (k % 23) / 22 * 2 * PI
    setV(q, V + N * (.55 * np.sin(an * 4 + s_ * .30) * np.interp(s_ / len(P), [0, .8, 1], [1, 1, .1]))[:, None])
    o = [q]
    for f in (0, PI):                                       # filets d'eau vive dans les cannelures
        j_ = np.arange(6, len(P) - 8)
        T_ = np.gradient(P, axis=0)
        T_ /= np.linalg.norm(T_, axis=1)[:, None]
        n1 = np.cross(T_, (0, 1, 0))
        w = j_ * .22 + f
        o.append(tu(P[j_] + (n1[j_] * np.cos(w)[:, None] + np.array((0, 1, 0)) * np.sin(w)[:, None]) * (r[j_] * 1.05)[:, None], .55, 6, "filet_"))
    for i in range(7):                                      # crete de vague sur le dos de la crosse
        j_ = 66 + i * 8
        d = P[j_] - (23, 0, 13)
        d /= np.linalg.norm(d)
        tg = np.array((d[2], 0, -d[0]))
        l = 15 - abs(i - 2.5) * 1.6
        o.append(tu([P[j_] + d * 2, P[j_] + d * l * .6 + tg * l * .15, P[j_] + d * l * .85 + tg * l * .7, P[j_] + d * l * .55 + tg * l * 1.05], [3.0, 2.6, 1.5, .08], 9, "corail", 22))
    for z, k_ in ((-2, 1.3), (-9, .8), (-36, 1.0), (-68, 1.0)):
        o.append(place(lathe([(3.6, -2.6 * k_), (5.6, -2.0 * k_), (6.6, 0), (5.6, 2.0 * k_), (3.6, 2.6 * k_)], 30, M["argent"], cap=False), (0, 0, z)))
    o.append(H.blob((23, 0, 13), 9.6, "perle_", sub=5))
    for i in range(3):
        b = i * 2 * PI / 3 + .4
        o.append(tu([(23 + math.cos(b) * 14.5, 0, 13 + math.sin(b) * 14.5), (23 + math.cos(b + .5) * 11.4, -4, 13 + math.sin(b + .5) * 11.4), (23 + math.cos(b + 1.1) * 6, -8.4, 13 + math.sin(b + 1.1) * 6)], [2.0, 1.6, .15], 8, "argent", 20))
    TR = (((-4, 0, -10), (0, 0, 0), .98), ((0, 0, 0), (-6, 0, 14), 1), ((-6, 0, 12), (0, -33, 0), 1))
    tr(o, *TR)
    vue(56, 32)
    lumiere((1, .97, .92), 3.1, (.20, .60, 1), 9, (.35, .90, 1), 8, (.060, .105, .165), dc=(-.60, -.50, .72))
    point(place_pts(np.array([(23., -20, 13)]), *TR)[0], (.35, .8, 1), 10, 5)
    im = ombrage(photo(o, 72), -40, .30)
    c = pt((23, 0, 13), *TR)
    T = Toile()
    decor(T, (.12, .68, .95), (.10, .26, .70), 199, 1.05, tuple(c), .85)
    halo(T, c, .60, (.10, .60, 1.4), .55, 1.6)
    b = pt((0, 0, -30), *TR)
    courant(T, [c + (.10, .10), c + (.42, .02), c + (.52, -.32), (.30, -.42), (-.10, -.55), (-.45, -.90), (-.9, -1.15)], [.05, .16, .20, .21, .23, .30, .38], 5, .72)
    sujet(T, im, (.8, 1.7, 2.8), (.8, 2.2, 2.7), 1.30, .85, 1.1)
    courant(T, [c + (.02, -.06), c + (.17, -.14), c + (.24, -.40), b + (.16, .10), b + (-.16, .06), b + (-.34, -.16), b + (-.20, -.46), b + (.20, -.66), b + (.7, -.70)], [.03, .09, .10, .10, .095, .12, .16, .20, .24], 9, 1.0)
    gouttes(T, [(c + (.2, -.1), .14), (b, .20), ((.35, -.75), .18), (c + (.4, 0), .12)], 4, 54)
    halo(T, c, .20, (.55, 1.5, 2.4), .60, 1.5)
    halo(T, c + (-.035, .05), .04, (2.6, 2.8, 3.0), .9, 1.2)
    etincelles(T, 24, c, .9, (.45, .92, 1), 4, None, .5, .005, .03, 1.9, .3)
    fini(T, "I199")


def i200():
    """Echos d'Helia : du marbre d'une prophetesse s'echappent deux ames bleues."""
    base()
    pierre_("marbre_", (.44, .44, .47), ech=.035, grain=.3, ao=3.2, clair=(.95, .96, 1), sombre=(.045, .055, .105), relief=.12, creux=.85, arete=.5, ar=.5)
    dore()
    lumi("oeil_b", (.40, .80, 1.0), 2.8)
    nacre("nacre", .3, .5)
    M.setdefault("peau", M["marbre_"])
    v, L = tete_femme(h=.24)
    E = np.asarray(EYE, float)
    o = []
    for i, q in enumerate(L):
        V = getV(q)
        if i and len(V) and M.get("lash") is not None and q.data.materials and q.data.materials[0] == M["lash"]:
            bpy.data.objects.remove(q)
            continue
        q.data.materials.clear()
        q.data.materials.append(M["marbre_"])
        o.append(q)
    for s in (1, -1):                                       # le regard s'allume
        o.append(H.blob(tuple(E + (s * 2.95, -5.35, -.02)), (1.45, 1.55, .62), "oeil_b", sub=3))
    w = Vol(E + (-24, -15, -38), E + (24, 19, 17), .42)     # voile et epaules
    x, y, z = w.X - E[0], w.Y - E[1], w.Z - E[2]
    an = np.arctan2(x, z + 4)
    ext = ell((0, 3.0, 2.5), (9.8, 11.5, 11.0))[0](x, y, z)
    trou = ell((0, -8.5, -3.5), (6.7, 11, 10.8))[0](x, y, z)
    pli = .42 * np.sin(an * 15 + .5 * np.sin(y * .5))
    voile = np.maximum(ext + pli * .8, -trou)
    tomb = limb([(6.5, 4, -4), (9.5, 4.5, -14), (15, 3.5, -24), (19, 2.5, -40)], [4.0, 4.6, 6.0, 8.0], 26)[0](np.abs(x), y, z) + .55 * np.sin(np.abs(x) * 2.1 + z * .35)
    ep = np.minimum(limb([(0, 3.5, -21), (9, 3.5, -23.5), (17, 3, -28)], [6.5, 6.8, 6.0], 20)[0](np.abs(x), y, z), ell((0, 1.0, -31), (15, 9, 12))[0](x, y, z))
    D = smin(smin(voile.astype(np.float32), tomb.astype(np.float32), 2.2), (ep + .35 * np.sin(np.arctan2(x, -z - 12) * 26)).astype(np.float32), 1.6)
    o.append(w.mesh((D + bruit_v(w, 3, .22, 3, 3)).astype(np.float32), M["marbre_"], 60000))
    P = [(-8.6, -1.2, 4.2), (-6.0, -6.0, 6.4), (0, -8.8, 7.4), (6.0, -6.0, 6.4), (8.6, -1.2, 4.2)]        # bandeau d'or
    o.append(tu([E + p for p in P], .55, 8, "or_", 50))
    o.append(tu([E + p + (0, -.1, 1.3) for p in P], .30, 7, "or_", 50))
    o.append(H.blob(tuple(E + (0, -9.2, 7.9)), (1.2, .9, 1.7), "oeil_b", sub=3))
    C0 = tuple(-(E + (0, 0, -7)))
    TR = ((C0, (0, 0, 0), 1.0), ((0, 0, 0), (0, 0, 0), 2.55), ((0, 0, 0), (-5, 0, 26), 1), ((-13, 0, -14), (0, -7, 0), 1))
    tr(o, *TR)
    vue(54, 30, 0)
    lumiere((.98, .97, 1), 2.8, (.30, .60, 1), 9, (.25, .75, 1), 9, (.060, .080, .140), dc=(-.70, -.40, .70))
    im = ombrage(photo(o, 72), -20, .30)
    T = Toile()
    decor(T, (.16, .55, 1), (.22, .24, .75), 200, 1.0, (.35, .25), .85)
    halo(T, (.35, .3), .60, (.10, .45, 1.3), .45, 1.6)
    ame(T, [(.02, -.55), (.42, -.45), (.62, -.05), (.60, .34), (.40, .66)], .185, (.35, .75, 1), 3, .95, reg=-12)
    sujet(T, im, (.9, 1.5, 2.6), (.7, 1.8, 2.8), 1.20, .85, 1.1)
    ame(T, [(-.18, -.95), (.22, -.86), (.66, -.72), (.76, -.42), (.68, -.18)], .150, (.30, .85, 1), 8, 1.0, reg=20)
    for s in (1, -1):
        e = pt(tuple(E + (s * 2.95, -6.5, 0)), *TR)
        halo(T, e, .085, (.4, 1.3, 2.4), .7, 1.4)
        halo(T, e, .020, (2.4, 2.8, 3.0), .8, 1.2)
    brume(T, -.72, -1.08, (.01, .025, .08), (.20, .42, .90), 6, .7)
    etincelles(T, 30, (.35, .1), .9, (.4, .82, 1), 4, 80, .8, .005, .035, 2.0, .1)
    fini(T, "I200")


def i201():
    """Chant de Chourelia : cor de bataille en ivoire, cercle d'or, rubans verts au vent."""
    base()
    matiere("ivoire", (.60, .50, .34), .30, 0, trame=(1, 1, 1), ech=.09, lo=.50, hi=1.4, creux=.9, ao=5, vernis=.5, sombre=(.10, .045, .015), clair=(.95, .90, .76), relief=.20, ech_r=.9)
    dore()
    matiere("noir_c", (.030, .016, .010), .8, 0)
    gemme("emer", (.0, .16, .07), (.06, .95, .36), (.85, 1, .80), 2.6, .08, .05, .4)
    nacre("nacre", .9, .5)
    a = np.linspace(math.radians(158), math.radians(-52), 150)       # du bec (en haut a gauche) au pavillon (en bas a droite)
    t = np.linspace(0, 1, 150)
    R = 36 - 3 * t
    P = np.stack([np.cos(a) * R * 1.02, 8 * np.sin(t * PI) - 15 * t ** 2.5, np.sin(a) * R * .92], 1)
    r = 2.6 + 9.6 * t ** 1.15 + 6.2 * sstep(.86, 1, t) ** 2
    q = tube(P, r, 40, M["ivoire"])
    V, N = getV(q), getN(q)
    k = np.arange(len(V))
    s_, an = np.minimum(k // 41, 149), (k % 41) / 40 * 2 * PI
    gr = np.zeros(len(V))
    for c in (.30, .50, .70):                               # frises gravees : chevrons entre deux filets
        u = (t[s_] - c) / .045
        gr -= .45 * (np.abs(u) < 1) * (np.abs((an * 10 / (2 * PI) * 2) % 2 - 1 - u * .8) < .32)
    T_ = np.gradient(P, axis=0)
    T_ /= np.linalg.norm(T_, axis=1)[:, None]
    V = V + N * gr[:, None]
    V[-1] = P[-1] - T_[-1] * r[-1] * 1.7
    setV(q, V)
    q.data.polygons.foreach_set("use_smooth", [f.index < 149 * 40 for f in q.data.polygons])
    o = [q]

    def cercle(i, w, k_, m="or_", dr=.6):
        pr = [(r[i] * .9, -w), (r[i] + dr, -w * .8), (r[i] + dr + k_, -w * .3), (r[i] + dr + k_, w * .3), (r[i] + dr, w * .8), (r[i] * .9, w)]
        return vers(lathe(pr, 40, M[m], cap=False), tuple(P[i]), T_[i])
    for i, w, k_ in ((8, 2.2, .8), (34, 1.4, .5), (54, 1.4, .5), (64, 3.2, 1.1), (84, 1.4, .5), (96, 1.4, .5), (110, 3.4, 1.2), (128, 1.4, .5)):
        o.append(cercle(i, w, k_))
    o.append(vers(lathe([(1.0, 0), (2.8, 0), (5.2, -4), (6.0, -7.5), (5.0, -8.4), (3.4, -6), (1.0, -3)][::-1], 30, M["or_"], cap=False), tuple(P[2]), T_[2]))      # embouchure
    e = P[-1]
    o.append(vers(lathe([(r[-1] - 2.4, -1.0), (r[-1] - .4, -2.6), (r[-1] + 1.6, -1.6), (r[-1] + 2.2, .6), (r[-1] + .6, 2.0), (r[-1] - 1.8, 1.2), (r[-1] - 2.4, -1.0)], 64, M["or_"], cap=False), tuple(e), T_[-1]))
    o.append(vers(lathe([(.01, 0), (r[-1] * .54, 0)], 40, M["noir_c"], cap=False), tuple(e - T_[-1] * r[-1] * .72), T_[-1]))
    for i in (64, 110):                                     # emeraudes serties, anneaux des rubans
        n1 = np.cross(T_[i], (0, 1, 0))
        for w in (-1.2, 0.2, 1.6, 3.0, 4.4):
            d = n1 * math.sin(w) + np.array((0, -1, 0)) * math.cos(w)
            o.append(H.blob(tuple(P[i] + d * (r[i] + 1.6)), 1.9, "emer", sub=3))
        d = n1 * -1 if (n1 @ -P[i]) < 0 else n1
        d = -P[i] * (1, 0, 1) / np.linalg.norm(P[i] * (1, 0, 1))
        t2 = np.linspace(0, 2 * PI, 26)
        c = P[i] + d * (r[i] + 4.0)
        o.append(tu(c + np.outer(np.cos(t2) * 3.0, d) + np.outer(np.sin(t2) * 3.0, T_[i]), .9, 8, "or_"))
    A_, B2 = P[64] - P[64] * (1, 0, 1) / np.linalg.norm(P[64]) * (r[64] + 6), P[110] - P[110] * (1, 0, 1) / np.linalg.norm(P[110]) * (r[110] + 6)
    G0, G1, G2 = (.006, .110, .040), (.020, .330, .110), (.140, .620, .240)
    ru = []
    for Q, w, s, vr in (([A_, A_ + (-6, -6, -14), A_ + (-22, -10, -20), A_ + (-30, -4, -36), A_ + (-50, -8, -44), A_ + (-62, -2, -62)], 5.4, 1, 70), ([A_, A_ + (4, -3, -16), A_ + (-6, -9, -30), A_ + (-10, -4, -48), A_ + (-28, -8, -62), A_ + (-34, -4, -84)], 4.8, 4, -65),
                       ([B2, B2 + (-8, -6, -4), B2 + (-18, -12, -16), B2 + (-14, -8, -30), B2 + (-26, -12, -42), B2 + (-24, -6, -60)], 5.2, 7, 60), ([B2, B2 + (-10, -4, 4), B2 + (-26, -10, -2), B2 + (-38, -6, -16), B2 + (-58, -10, -18), B2 + (-74, -4, -30)], 4.6, 9, -70)):
        ru.append(ruban(Q, [w * .5, w, w, w, w, w * .9, w * .5], "nacre", (G0, G1, G1, G2, G1), .10, .05, 80, 9, .5, s, (.02, .06), .16, ax=(.3, .2, 1), freq=14, rib=0, vrille=vr))
    o += ru
    TR = (((0, 0, 3), (0, 0, 0), 1.02), ((0, 0, 0), (0, -14, 0), 1), ((3, 0, 2), (0, 0, 0), 1))
    tr(o, *TR)
    vue(55, 32, 2)
    lumiere((1, .95, .84), 3.1, (.30, 1, .50), 8, (1, .80, .45), 7, (.085, .110, .085), dc=(-.55, -.55, .72))
    im = ombrage(photo(o, 72), -70, .28)
    c = pt(tuple(e), *TR)
    T = Toile()
    decor(T, (.18, .90, .40), (.10, .36, .38), 201, 1.5, (.1, .05), .95)
    for i in range(4):                                      # le chant : ondes qui sortent du pavillon
        arc(T, c + (-.05, -.04), .30 + i * .17, -125 - i * 2, 25 + i * 3, .030, (.50, 1, .55), 1.0, 0, 3 + i, .55 - i * .10, 1.2, .35)
    sujet(T, im, (.8, 2.0, 1.1), (2.4, 1.7, .8), 1.22, .9, 1.1)
    halo(T, c, .24, (.35, 1.4, .5), .16, 1.6)
    etincelles(T, 30, c, .9, (.60, 1, .55), 4, -60, .9, .0055, .04, 2.0, .1)
    poussiere(T, 18, (1.4, 2.0, 1.0), 6)
    fini(T, "I201")


def i202():
    """Mandat imperial : grand sceau rouge et or, l'aigle de l'empire (dessin maison)."""
    base()
    dore()
    matiere("email", (.250, .003, .008), .20, .1, lo=.45, hi=1.7, ech=.05, creux=.95, ao=9, vernis=1.0, clair=(.9, .14, .10), relief=.10, arete=.4)
    nacre("nacre", .9, .5)
    gemme("rubis", (.20, .0, .006), (1.0, .02, .03), (1, .60, .45), 2.6, .08, .05, .4)
    v = Vol((-46, -12, -46), (46, 12, 46), .72)
    r, an = np.sqrt(v.X ** 2 + v.Z ** 2), np.arctan2(v.X, v.Z)
    C = B(v, r ** 2 / 520 - v.Y)
    bo = 40.5 + 1.6 * np.abs(np.sin(an * 12))
    o = [plaque(v, C - 1.6 * np.clip((r - 30) / 4, 0, 1), -5, 1.2, r - bo, "or_", 24000, 1.0), plaque(v, C + .15 * np.cos(an * 32) * sstep(12, 24, r), -.5, 1.4, r - 29.6, "email", 26000, .6)]
    for R, w in ((30.4, 1.5), (40.0, 1.0)):
        t = np.linspace(0, 2 * PI, 160)
        o.append(tu(np.stack([np.cos(t) * R, np.full(160, R ** 2 / 520 - 2.6), np.sin(t) * R], 1), w, 9, "or_"))
    for s in (1, -1):                                       # lauriers sur la couronne
        for i in range(13):
            a = s * (12 + i * 12.6)
            for k in (1, -1):
                q = relief([(-1.2, 0), (1.2, 0), (1.9, 3.6), (0, 8.4), (-1.9, 3.6)], 1.3, "or_", .9, .4, faces=350)
                place(q, (0, 0, 0), (0, s * 118 + k * 24, 0))
                o.append(place(place(q, (0, -1.0, 35.2 + k * .9)), (0, 0, 0), (0, a, 0)))
    for a in (0, 180):
        q = math.radians(a)
        o.append(H.blob((math.sin(q) * 35.4, -1.2, math.cos(q) * 35.4), (3.6, 3.0, 3.6), "rubis", sub=4))
        t = np.linspace(0, 2 * PI, 30)
        o.append(tu(np.stack([math.sin(q) * 35.4 + np.cos(t) * 4.0, 0 * t - 1.0, math.cos(q) * 35.4 + np.sin(t) * 4.0], 1), .9, 7, "or_"))
    ai = []                                                 # l'aigle : grandes ailes levees, pennes qui tombent, tete a gauche
    for s in (1, -1):
        os2 = spline([(3.5, 0, 6.5), (7.5, 0, 14.5), (14.0, 0, 19.5), (22.0, 0, 19.0), (26.0, 0, 13.5)], 60)[:, (0, 2)]
        for i in range(7):                                  # pennes
            q = 1 - i / 6 * .86
            p0 = os2[int(q * 59)]
            d = math.radians((-62, -70, -78, -85, -92, -99, -106)[i])
            L_ = (13, 19, 23, 24, 22, 18.5, 14)[i]
            u, w = np.array((math.cos(d), math.sin(d))), np.array((-math.sin(d), math.cos(d)))
            p0 = p0 - u * 2.0
            P = [p0 - w * 2.2, p0 + u * L_ * .6 - w * 2.7, p0 + u * L_ * .9 - w * 2.0, p0 + u * L_, p0 + u * L_ * .85 + w * 2.2, p0 + u * L_ * .5 + w * 2.6, p0 + w * 2.2]
            ai.append(place(relief([(s * a, b) for a, b in P][::s], 2.0, "or_", .95, .4, faces=1100, base_=.6), (0, -3.0 - i * .22, 0)))
        ai.append(tu(np.array([(s * a, -5.6, b) for a, b in os2]), [2.6, 3.4, 3.2, 2.6, .8], 12, "or_"))       # bras de l'aile
        P = [(1.2, -12), (5.5, -14.5), (8.5, -19.5), (6.0, -23.5), (5.2, -19), (2.4, -17)]      # serres
        ai.append(place(relief([(s * a, b) for a, b in P][::s], 1.8, "or_", .8, .4, faces=700), (0, -3.8, 0)))
    for i, x in enumerate((-4.6, 4.6, 0)):                  # queue en trois lames
        P = [(x * .3 - 1.8, -9), (x * .3 + 1.8, -9), (x + 2.6, -21 + abs(x) * .4), (x, -26.5 + abs(x) * .6), (x - 2.6, -21 + abs(x) * .4)]
        ai.append(place(relief(P, 1.8, "or_", .8, .4, faces=700), (0, -3.0 - (i == 2) * .8, 0)))
    ai.append(place(relief([(-4.6, 11), (0, 13), (4.6, 11), (6.6, 3), (3.8, -8), (0, -13), (-3.8, -8), (-6.6, 3)], 4.4, "or_", .9, .4, rond=True, faces=3000), (0, -4.0, 0)))
    ai.append(place(relief([(-2.6, 9), (3.4, 9), (4.4, 16), (4.0, 22), (.8, 26.0), (-3.6, 25.4), (-6.6, 23.0), (-12.2, 19.4), (-10.6, 17.2), (-6.0, 18.6), (-3.4, 16.0)], 3.6, "or_", .9, .34, rond=True, faces=3000), (0, -5.0, 0)))
    ai.append(H.blob((-2.6, -9.0, 21.8), (1.2, 1.0, 1.2), "rubis", sub=3))
    ai.append(place(relief([(0, 7.5), (4.4, 1.5), (0, -7), (-4.4, 1.5)], 2.6, "rubis", .9, .4, faces=900), (0, -7.6, 0)))
    pose(ai, (0, 0, 0), (0, 0, 0), 1.10)
    o += ai
    ru = []
    R0, R1, R2 = (.090, .003, .006), (.42, .010, .016), (.78, .050, .040)
    for s, Q in ((1, [(8, 6, -34), (20, 4, -48), (18, 0, -62), (34, 3, -76), (36, 0, -96)]), (-1, [(-8, 6, -34), (-22, 5, -46), (-24, 0, -60), (-42, 3, -70), (-50, 0, -88)])):
        ru.append(ruban(Q, [6.5, 8.0, 8.0, 7.5, 7.0], "nacre", (R0, R1, R1, R2), .06, .05, 60, 11, .8, s, (.02, .05), .14, ax=(1, 0, .2), freq=11, rib=0, vrille=s * 24))
    o += ru
    TR = (((0, 0, 3), (0, 0, 0), 1.02), ((0, 0, 0), (3, 0, -13), 1), ((0, 0, 4), (0, 8, 0), 1))
    tr(o, *TR)
    vue(54, 32, 2)
    lumiere((1, .95, .84), 3.2, (1, .30, .18), 6, (1, .70, .35), 6, (.080, .055, .065), dc=(-.70, -.32, .72))
    im = ombrage(photo(o, 72), -60, .32)
    T = Toile()
    decor(T, (1, .16, .12), (.45, .10, .22), 202, .90, (0, .05), .85, "rayons")
    rayons(T, (0, .05), (1.6, .75, .22), .65, 5, 6, 1.1)
    halo(T, (0, .05), .85, (1.0, .30, .08), .45, 1.8)
    sujet(T, im, (2.4, .9, .45), (2.7, 1.6, .7), 1.22, .9, 1.2)
    halo(T, pt((0, -9, 2), *TR), .12, (1.8, .20, .12), .5, 1.5)
    halo(T, pt((-24, -4, 26), *TR), .05, (2.6, 2.2, 1.4), .8, 1.2)
    etincelles(T, 24, (0, 0), 1.1, (1, .60, .22), 4, None, .5, .005, .035, 1.9, .5)
    fini(T, "I202")


def i203():
    """Serment du chevalier : deux gantelets se serrent, un ruban bleu les lie."""
    base()
    ferre("acier_a", (.270, .285, .325), .24, clair=(.92, .95, 1.0), ao=5, relief=.12)
    ferre("acier_b", (.042, .066, .150), .28, clair=(.42, .60, 1.0), ao=5, relief=.12)
    dore()
    cuiré("cuir_n", (.050, .032, .026), ao=4)
    nacre("nacre", .95, .5)
    # repere : la poignee est a l'origine, l'avant-bras A vient de -X, le B de +X

    def bras(s, m):
        """Canon d'avant-bras evase, poignet a lames."""
        q = []
        v = Vol((-78, -19, -19), (-9, 19, 19), .62)
        r = np.sqrt((v.Y / .92) ** 2 + v.Z ** 2)
        R = np.interp(v.X, [-78, -52, -36, -24, -20, -9], [17.5, 15.8, 14.6, 11.6, 9.6, 9.0])
        C = B(v, (r - R) * .9)
        ar = 1.1 * np.clip(1 - np.abs(np.arctan2(v.Z, -v.Y)) / .25, 0, 1)
        q.append(plaque(v, C - ar, -2, 1.0, np.maximum(-78 - v.X, v.X + 27), m, 16000, .9))
        q.append(plaque(v, C - .4, -.5, 2.6, np.abs(v.X + 28.5) - 2.2, "or_", 7000, .9))
        q.append(plaque(v, C - .4, -.5, 2.2, np.abs(v.X + 52) - 1.5, "or_", 7000, .8))
        for i in range(3):
            x = -25.5 + i * 5.0
            q.append(plaque(v, C - .7 * np.clip((v.X - x) / 5, 0, 1) - .4, -1, .9, np.abs(v.X - x - 2.4) - 3.0, m, 6000, .8))
        for x in (-34, -46):
            for a in (-.9, 0, .9):
                d = (0, -math.cos(a), math.sin(a))
                q.append(boulon(tuple(v.onto(C, [(x, 0, 0)], d, 1.0, 40)[0]), 1.3, "or_", d))
        for sg in (1, -1):                                  # filigranes
            P = v.onto(C, [(-49, 0, sg * 2), (-42, 0, sg * 8), (-36, 0, sg * 4), (-39, 0, sg * 1.5)], (0, -1, 0), 1.2)
            q.append(tu(P, [.4, .9, .9, .3], 6, "or_", 26))
        if s < 0:
            for k in q:
                setV(k, getV(k) * (-1, 1, 1))
                k.data.flip_normals()
        return q

    def doigt(P, r, m, n=3):
        """Doigt articule : phalanges d'acier qui se recouvrent."""
        P = np.asarray(P, float)
        k = [tu(P, r * .80, 12, "cuir_n", 24)]
        for i in range(len(P) - 1):
            a, b = P[i], P[i + 1]
            d = b - a
            l = np.linalg.norm(d)
            e = 1 - .07 * i
            f = tu([a - d / l * .8, a - d / l * .4, a + d * .30, a + d * .80, a + d * .98], [r * e * 1.02, r * e * 1.22, r * e * 1.08, r * e * 1.00, r * e * .86], 14, m)
            k.append(f)
            if i:
                k.append(H.blob(tuple(a), r * e * 1.16, m, sub=3))
        k.append(H.blob(tuple(P[-1]), r * .92, m, sub=3))
        return k
    av = pose(bras(1, "acier_a"), (-9, 0, 0)) + pose(bras(-1, "acier_b"), (9, 0, 0))
    o = []
    v = Vol((-22, -16, -18), (22, 16, 18), .5)              # dos de la main A (devant), main B derriere
    g = v.new()
    g.add(limb([(-13, -1.5, 0), (-4, -3.5, 0), (7, -4.0, -.5)], [8.8, 10.4, 10.2], 24, ((0, 1, 0), .62)))
    o.append(v.mesh((g.D + bruit_v(v, 5, .3, 3)).astype(np.float32), M["cuir_n"], 9000))
    for i in range(3):
        x0 = -12 + i * 6.4
        D = (g.D - .8 - .8 * np.clip((v.X - x0) / 7, 0, 1) - .6 * np.clip(1 - np.abs(v.Z) / 3, 0, 1)).astype(np.float32)
        o.append(plaque(v, D, -.8, 1.1, np.maximum(np.maximum(x0 - v.X, v.X - x0 - 7.6), v.Y - 1.5), "acier_a", 7000, .8))
    o.append(filet(v, g.D, 2.4, v.X - 7.9, .75, "or_", 3000, v.Y - .5))
    g2 = v.new()
    g2.add(limb([(14, 3.0, 0), (5, 5.5, 0), (-6, 6.0, 0)], [8.8, 10.2, 9.8], 24, ((0, 1, 0), .62)))
    o.append(v.mesh((g2.D - .8).astype(np.float32), M["acier_b"], 12000))
    for i in range(4):                                      # doigts de A : du dos de la main, ils passent derriere B
        z = 7.6 - i * 5.0
        o += doigt([(8.5, -8.0, z), (15.5, -8.6, z * .98 - .8), (20.0, -3.0, z * .95 - 1.6), (19.0, 5.0, z * .9 - 2)], 2.75, "acier_a")
        o.append(vers(lathe([(3.4, -.6), (3.0, 1.2), (1.6, 2.4), (.01, 2.8)], 6, M["or_"], smooth=False), (8.4, -9.4, z), (-.25, -1, 0)))
    for i in range(4):                                      # doigts de B : remontent par-dessous sur le dos de A
        x = -11.0 + i * 5.3
        o += doigt([(x + 2.0, 5.5, -10.5), (x + 1.0, -2.5, -13.4), (x + .2, -9.4, -9.4), (x - .8, -10.6, -2.4 + .6 * (i % 2))], 2.55, "acier_b")
    o += doigt([(2, 6, 9.5), (-2.0, 0, 13.2), (-6.4, -7.0, 10.6), (-10.4, -10.0, 5.4)], 3.0, "acier_b")            # pouces croises par-dessus
    o += doigt([(-11, -1, 8.5), (-4.0, -2.0, 14.6), (4.5, 1.5, 15.6), (11.0, 5.0, 11.8)], 3.0, "acier_a")
    B0, B1, B2 = (.004, .030, .170), (.012, .120, .620), (.12, .42, 1.0)
    ru = []
    pose(o, (0, 0, 0), (0, 0, 0), 1.42)                     # les mains priment sur les bras
    o += av
    a = np.linspace(-.2, 2 * PI + .5, 26)                   # ruban : une boucle a chaque poignet, un drape entre les deux, deux pans
    for x, m_ in ((-34, 1), (34, -1)):
        for k in range(2):
            ru.append(ruban([(x + (k - .5) * 4.4 + .8 * math.sin(b * 2), -math.cos(b) * (13.2 + k * .5), math.sin(b) * (13.2 + k * .5)) for b in a], [3.4] * 6, "nacre", (B1, B2, B1, B2, B1), .05, .05, 60, 9, .6, k, (.05, .06), .16, freq=9, rib=0))
    for Q, s, vr in (([(-34, -13, -5), (-20, -18, -22), (-2, -20, -29), (18, -19, -23), (34, -13, -5)], 3, 14), ([(-34, -14, -4), (-40, -16, -16), (-31, -18, -28), (-40, -14, -42), (-30, -16, -58)], 2, 70), ([(34, -14, -4), (41, -16, -16), (32, -18, -28), (42, -14, -40), (34, -16, -58)], 5, -70)):
        ru.append(ruban(Q, [3.0, 3.8, 4.0, 4.0, 3.8, 3.6], "nacre", (B1, B2, B1, B2, B1), .08, .05, 70, 9, .5, s, (.05, .08), .16, ax=(0, -.4, 1) if s == 3 else (1, 0, .1), freq=12, rib=0, vrille=vr))
    o += ru
    TR = (((0, 0, 3), (0, 0, 0), 1.0), ((0, 0, 0), (8, 0, -6), 1), ((0, 0, 2), (0, -24, 0), 1))
    tr(o, *TR)
    vue(51, 32, 3)
    lumiere((1, .96, .88), 3.2, (.35, .55, 1), 9, (1, .74, .40), 7, (.075, .090, .140), dc=(-.55, -.55, .72))
    im = ombrage(photo(o, 72), -70, .28)
    T = Toile()
    decor(T, (.16, .40, 1), (.12, .20, .70), 203, 1.1, (0, .1), .85)
    rayons(T, (0, .1), (1.6, 1.15, .45), .75, 5, 6, 1.1)
    halo(T, (0, .08), .62, (1.3, .95, .40), .60, 1.7)
    sujet(T, im, (1.0, 1.6, 2.8), (2.4, 1.7, .9), 1.38, .9, 1.2)
    halo(T, (0, .06), .22, (.35, .80, 1.8), .35, 1.6)
    poussiere(T, 22, (2.0, 1.7, 1.0), 6)
    fini(T, "I203")


def i204():
    """Convergence de Zek : une tornade de glace et une tornade de feu s'enlacent."""
    base()
    gemme("glace_p", (.03, .22, .62), (.22, .66, 1.0), (.95, 1, 1), 1.8, .06, .08, .7)
    lave("roche_f", (.040, .014, .012), (1.0, .26, .03), .10, .10, 9.0)
    g = np.random.default_rng(8)
    ob = []
    for i in range(17):                                     # eclats de glace d'un cote, roches ardentes de l'autre
        z = g.uniform(-34, 46)
        r = np.interp(z, [-50, 50], [10, 40]) * g.uniform(.95, 1.35)
        s = 1 if i % 2 else -1
        a = g.uniform(-.9, .9) + (0 if s > 0 else PI)
        p = (math.cos(a) * r, -abs(math.sin(a)) * r * .5 - 6, z)
        if s < 0:
            q = place(taille(g.uniform(9, 17), g.uniform(2.0, 3.4), 30 + i, "glace_p", 4), (0, 0, 0))
        else:
            q = rock(300 + i, (g.uniform(5, 9), g.uniform(4, 7), g.uniform(4, 6)), 11, 3, .5, .9, .02, .04, M["roche_f"])
        ob.append(place(q, p, tuple(g.uniform(0, 360, 3))))
    vue(54, 32)
    lumiere((1, .96, .90), 2.6, (.30, .65, 1), 9, (1, .45, .12), 9, (.09, .09, .13))
    im = photo(ob, 48)
    T = Toile()
    decor(T, (.55, .50, 1), (.40, .22, .50), 204, .75, (0, .1), .90)
    x = sstep(-.7, .7, X)
    T.C = T.C * (1 - .5 * sstep(.2, 1.2, np.hypot(X, Y)))[..., None] + (np.exp(-(np.hypot(X + .55, Y - .1) / .7) ** 1.7) * .22)[..., None] * np.array((.10, .55, 1.4)) + (np.exp(-(np.hypot(X - .55, Y - .1) / .7) ** 1.7) * .24)[..., None] * np.array((1.4, .32, .05))
    n = 120
    t = np.linspace(0, 1, n)                                # 0 en bas (pointe), 1 en haut (evase)
    y = -1.02 + 2.12 * t
    amp = .05 + .40 * t ** .95
    ph = 2.5 * PI * t ** .82 + .35

    def spire(c0, pal, seed, signe):
        cx = signe * amp * np.cos(ph)
        w = .045 + .30 * t ** 1.05
        pr = signe * np.sin(ph)                             # profondeur : > 0 devant
        return cx, w, pr, pal, seed
    S_ = [spire(0, GLACE, 3, -1), spire(0, FEU, 9, 1)]
    morceaux = []
    for (cx, w, pr, pal, seed) in S_:
        m = 24
        for k in range(m):                                  # tranches, triees par profondeur
            i0, i1 = int(k * (n - 1) / m), min(n - 1, int((k + 1.9) * (n - 1) / m))
            morceaux.append((pr[(i0 + i1) // 2], i0, i1, cx, w, pal, seed))
    champs = {}
    for (cx, w, pr, pal, seed) in S_:
        ty = np.clip((Y + 1.02) / 2.12, 0, 1)
        c_, w_ = np.interp(ty, t, cx) + bruit(X * 2.2, Y * 2.2, 3, seed) * .05, np.interp(ty, t, w)
        s = (X - c_) / w_
        h = np.sqrt(np.clip(1 - s ** 2, 0, 1))
        incl = Y * 1.0 - .42 * w_ * h + .10 * s * signe_(pal)           # spires : ellipses vues de face
        b = np.clip(.5 + 1.5 * bruit(s * 1.6 + seed, incl * 13, 4, seed + 1), 0, 1.2)
        f = np.clip(.5 + 1.6 * bruit(s * 2.6, incl * 34, 3, seed + 2), 0, 1.2)
        I = (.20 + .52 * b + .30 * f * b) * (.42 + .58 * h ** .8) + .34 * np.exp(-((np.abs(s) - .93) / .07) ** 2) * b
        I = I * (1 + .28 * sstep(.2, -.8, s) - .30 * sstep(.2, .95, s))
        A_ = sstep(1.0, .86, np.abs(s) + .16 * bruit(incl * 9, s, 3, seed + 5)) * (.72 + .28 * sstep(.25, .7, b))
        champs[seed] = (np.clip(I, 0, 1), A_, s, c_, w_)
        T.ajoute(flou((A_ * I).astype(np.float32), 26) * .55, pal[3][1])
    for pr, i0, i1, cx, w, pal, seed in sorted(morceaux, key=lambda q: q[0]):
        I, A_, s, c_, w_ = champs[seed]
        y0, y1 = y[i0], y[i1]
        f = sstep(y0 - .03, y0 + .02, Y) * sstep(y1 + .02, y1 - .03, Y)
        k = .62 + .38 * sstep(-.7, .5, pr)
        if pr > -.2:
            T.assombrit(flou((A_ * f).astype(np.float32), 9) * .16 * (1 - A_))
        T.couvre(rampe(I * k, pal) * (.55 + .5 * k), A_ * f)
    sujet(T, im, (1.0, 1.8, 2.8), (2.8, 1.2, .4), 1.35, .7, 1.1)
    for (cx, w, pr, pal, seed) in S_:                       # lambeaux qui s'arrachent
        L = []
        for k in range(16):
            i = int(g.uniform(.30, .98) * (n - 1))
            s = -1 if seed == 3 else 1
            p = np.array((cx[i] + s * w[i] * .85, y[i]))
            d = np.array((s * g.uniform(.5, 1.1), g.uniform(.15, .7)))
            l = g.uniform(.10, .26)
            L.append(([p, p + d * l * .4 + (0, -.02), p + d * l * .8 + (0, .02), p + d * l], [.030, .036, .020, .002]))
        feu(T, L, pal, seed + 20, .06, .95, 3.0, .4, .3)
    halo(T, (0, -.92), .30, (1.4, .9, 1.4), .7, 1.4, .55)
    halo(T, (0, -.92), .10, (2.6, 2.4, 2.6), .7, 1.3, .5)
    fumee(T, sstep(-.70, -1.05, Y + .10 * bruit(X * 3, Y * 3, 3, 3)) * .9, (.02, .02, .045), (.42, .36, .55), 6, 2.6, (-.4, .9), .8)
    etincelles(T, 40, (.45, .1), .75, FEU, 5, 60, 1.0, .0055, .045, 2.2, .1)
    etincelles(T, 30, (-.45, .1), .75, (.55, .90, 1), 6, 120, 1.0, .0055, .04, 2.0, .1)
    fini(T, "I204")


def signe_(pal):
    return -1 if pal is GLACE else 1


# ================================================================== 205 a 213
def note(T, p, s, coul, genre=0, a=0.0, k=1.0):
    """Note de musique peinte, lumineuse : 0 noire, 1 croche, 2 deux croches liees."""
    q = math.radians(a)
    x, y = X - p[0], Y - p[1]
    x, y = (x * math.cos(q) + y * math.sin(q)) / s, (-x * math.sin(q) + y * math.cos(q)) / s

    def tete(cx, cy):
        u, w = x - cx, y - cy
        u, w = u * .90 + w * .42, -u * .42 + w * .90
        return np.hypot(u / .34, w / .235) - 1

    def barre(x0, y0, x1, y1, e):
        d = np.array((x1 - x0, y1 - y0))
        t = np.clip(((x - x0) * d[0] + (y - y0) * d[1]) / (d @ d), 0, 1)
        return (np.hypot(x - x0 - d[0] * t, y - y0 - d[1] * t) - e) / .25
    D = np.minimum(tete(0, 0), barre(.30, .06, .30, 1.35, .050))
    if genre == 1:
        t = np.clip((1.35 - y) / .80, 0, 1)
        D = np.minimum(D, np.where((y < 1.40) & (y > .50), (np.abs(x - .30 - .50 * np.sin(t * 2.3) ** .9) - .13 * (1 - t) - .02) / .25, 9))
    if genre == 2:
        D = np.minimum(np.minimum(D, tete(1.05, .12)), np.minimum(barre(1.35, .18, 1.35, 1.52, .050), np.minimum(barre(.30, 1.30, 1.35, 1.46, .11), 9)))
    m = sstep(.10, -.06, D)
    Q = teinte(coul)
    T.assombrit(flou(m, 6) * .35)
    T.ajoute(flou(m, 12) * .75 * k, Q[3][1])
    T.couvre(rampe(np.clip(.80 + .22 * (y * .6 - x * .4) - .25 * sstep(-.25, 0, D), 0, 1), Q) * k, m)


def i205():
    """Coeur d'aurore : le soleil se leve dans un coeur de verre."""
    base()
    dore()
    verre("verre_c", (1, 1, 1), 1.35)
    lumi("aube", (1.0, .62, .22), 2.6)
    H_ = coeur_2d(2.62) + (0, 1)
    v = Vol((-48, -20, -46), (48, 20, 46), .7)
    d = poly(v, H_)
    q = np.maximum(-d, 0)
    e = 15 * np.sqrt(np.clip(1 - (1 - np.clip(q / 24, 0, 1)) ** 2, 0, 1))
    D = np.maximum(d * .8, np.abs(v.Y) - e - .6).astype(np.float32)
    vr = [v.mesh(D, M["verre_c"], 26000)]
    mo = [tu(np.c_[H_[:, 0], 0 * H_[:, 0], H_[:, 1]], 1.0, 8, "or_")]
    mo.append(v.mesh(bead(B(v, d + .3), B(v, np.abs(v.Y) - 1.2), 2.6).astype(np.float32), M["or_"], 24000))
    bas = H_[np.argmin(H_[:, 1])]
    haut = (0, H_[np.argmin(np.abs(H_[:, 0]) + (H_[:, 1] < 0) * 99)][1])
    for i, (a, l) in enumerate(((90, 15), (60, 12), (120, 12), (35, 10), (145, 10))):         # rayons d'or sur le creux du coeur
        q = math.radians(a)
        mo.append(tu([(haut[0], -2, haut[1]), (haut[0] + math.cos(q) * l * .5, -2.4, haut[1] + math.sin(q) * l * .5), (haut[0] + math.cos(q) * l, -2, haut[1] + math.sin(q) * l)], [2.2, 2.0, .1], 4, "or_", 10, False))
    mo.append(H.blob((haut[0], -2.4, haut[1]), 3.4, "aube", sub=3))
    for s in (1, -1):                                       # griffes et feuillages
        for x0, z0, a, l in ((36, 0, -30, 14), (18, -24, -60, 13)):
            i = np.argmin(np.hypot(H_[:, 0] - x0, H_[:, 1] - z0))
            p = H_[i]
            q = math.radians(a + 180)
            u = np.array((math.cos(q), math.sin(q)))
            mo.append(tu([(s * p[0], -1.5, p[1]), (s * (p[0] + u[0] * l * .4), -10, p[1] + u[1] * l * .2 + 2), (s * (p[0] + u[0] * l * .75), -15.0, p[1] + u[1] * l * .5 + 4)], [2.4, 2.0, .2], 8, "or_", 18))
    mo.append(place(relief([(0, 7), (4.6, 0), (0, -9), (-4.6, 0)], 2.6, "aube", .9, .45, faces=900), (bas[0], -2.0, bas[1] - 1)))
    TR = (((0, 0, 0), (0, 0, 0), 1.0), ((0, 0, 0), (4, 0, -9), 1), ((0, 0, -1), (0, 6, 0), 1))
    tr(vr + mo, *TR)
    vue(54, 32)
    lumiere((1, .96, .90), 2.8, (1, .55, .45), 8, (.55, .70, 1), 8, (.100, .085, .120), dc=(-.55, -.55, .72))
    ve = photo_v(vr, 48)
    im = photo(mo, 64)
    B_ = proj(place_pts(np.c_[H_[:, 0], 0 * H_[:, 0], H_[:, 1]], *TR))     # masque du coeur dans l'image
    ins = np.zeros((S, S), bool)
    dd = np.full((S, S), 9., np.float32)
    for a, b in zip(B_, np.roll(B_, -1, 0)):
        c = (a[1] > Y) != (b[1] > Y)
        with np.errstate(divide="ignore", invalid="ignore"):
            ins ^= c & (X < (b[0] - a[0]) * (Y - a[1]) / (b[1] - a[1] + 1e-12) + a[0])
        w = b - a
        t = np.clip(((X - a[0]) * w[0] + (Y - a[1]) * w[1]) / (w @ w + 1e-9), 0, 1)
        dd = np.minimum(dd, np.hypot(X - a[0] - t * w[0], Y - a[1] - t * w[1]))
    m = np.where(ins, sstep(0, .02, dd), 0)
    T = Toile()
    decor(T, (.50, .42, 1), (.28, .26, .70), 205, .95, (0, .1), .85)
    s0 = np.array((.0, -.10))
    halo(T, s0 + (0, .1), .95, (.95, .30, .22), .40, 1.8)
    A_ = Toile()                                            # l'aurore, peinte a part
    r = np.hypot(X - s0[0], Y - s0[1])
    A_.C[:] = rampe(np.clip((Y + .35) / 1.15, 0, 1), [(0, (1.25, .42, .06)), (.25, (1.05, .20, .08)), (.5, (.55, .075, .17)), (.75, (.17, .050, .30)), (1, (.035, .040, .22))])
    rayons(A_, s0, (2.4, 1.0, .25), 1.5, 3, 6, .9)
    for i in range(5):                                      # nuages allumes par dessous
        y0 = .16 + i * .13
        c = bruit(X * 2.2 + i * 3, Y * 9 + i, 5, 30 + i)
        a_ = sstep(.02, .30, c + .22 - np.abs(Y - y0) / .10) * .85
        l = np.clip(.5 - np.gradient(flou(c, 3), axis=0) * S * .10, 0, 1)
        A_.couvre(rampe(l * (1 - .10 * i), [(0, (.075, .020, .11)), (.5, (.55, .085, .12)), (1, (1.9, .72, .18))]), a_)
    halo(A_, s0, .30, (2.2, .95, .22), .7, 1.4)
    A_.couvre(np.array((3.0, 2.0, .70)), sstep(.185, .168, r))
    mer = sstep(-.10, -.12, Y)                              # la mer et le chemin de lumiere
    re = np.clip(.5 + bruit(X * 5 / (.25 - np.minimum(Y + .1, 0)), (Y + .1) * 26, 4, 7) * 1.7, 0, 1)
    w = .16 + .35 * np.clip(-.1 - Y, 0, 1)
    ch = np.exp(-(np.abs(X - s0[0]) / w) ** 2.2)
    A_.couvre(np.array((.060, .030, .13)) * (.6 + .8 * re)[..., None] + (ch * (.25 + .95 * re))[..., None] * np.array((2.2, .80, .14)), mer)
    C = A_.C * (1 - .62 * np.exp(-dd / .055))[..., None]     # le verre s'epaissit au bord
    C = C + (np.exp(-((dd - .075) / .030) ** 2) * .40 * (.3 + .7 * np.clip(.5 + bruit(X * 4, Y * 4, 2, 3) * 1.5, 0, 1)))[..., None] * np.array((1.5, .75, .60))
    T.assombrit(flou(m.astype(np.float32), 14) * .6)
    T.couvre(C, m)
    T.ajoute(np.clip(ve.C.mean(2) - .18, 0, 2.5) * sstep(.05, .6, ve.a) * m * .16, (1.0, .97, .95))
    I, t, s = trait([(-.60, .22), (-.56, .46), (-.36, .60)], [.012, .055, .012], 16)      # reflet franc du verre
    T.ajoute(np.clip(I, 0, 1) ** .6 * m * .95, (1.5, 1.5, 1.6))
    halo(T, (.50, -.05), .05, (1.4, 1.4, 1.6), .5 , 1.6, 2.0)
    sujet(T, im, (2.4, 1.3, 1.0), (1.3, 1.5, 2.6), 1.22, .7, 1.1)
    halo(T, s0, .30, (1.6, .70, .15), .28, 1.6)
    etincelles(T, 26, s0, 1.15, (1, .70, .40), 4, None, .5, .005, .035, 1.9, .6)
    poussiere(T, 14, (2.4, 1.6, 1.3), 6)
    fini(T, "I205")


def i206():
    """Flutes de Bandel : flute de pan, os et cuivre, des notes s'envolent."""
    base()
    matiere("os_", (.62, .53, .38), .42, 0, trame=(1, 1, .16), ech=.22, lo=.48, hi=1.35, creux=.92, ao=5, vernis=.25, sombre=(.110, .050, .020), clair=(.95, .90, .76), relief=.35, ech_r=1.2)
    dore("cuivre_", (.58, .215, .075), .26, clair=(1, .66, .38), patine=(.09, .42, .34), seuil=.36)
    matiere("noir_c", (.018, .010, .008), .9, 0)
    cuiré("cuir_r", (.200, .040, .022), ao=4)
    gemme("turq", (.0, .16, .20), (.06, .80, .85), (.85, 1, 1), 2.2, .08, .05, .4)
    o = []
    g = np.random.default_rng(4)
    L = [74, 66.5, 59.5, 53, 46.5, 41, 36]
    x = np.array([-31.5, -20.8, -10.4, -.4, 9.2, 18.4, 27.2])
    RR = [5.7, 5.5, 5.3, 5.1, 4.9, 4.7, 4.5]
    for i, (l, r) in enumerate(zip(L, RR)):
        z0 = 32 - l
        zz = np.linspace(z0, 32, 60)
        q = tu(np.stack([x[i] + .5 * np.sin((zz - z0) * .08 + i), 0 * zz, zz], 1), r * (1 + .035 * np.sin((zz - z0) * .16 + i * 2) + .06 * np.exp(-((zz - z0 - 2) / 4) ** 2)), 26, "os_")
        o.append(displace_(q, .35, 5, i))
        o.append(place(lathe([(r * .74, -14), (r * .74, .3), (r * .80, .9), (r * 1.02, .9), (r * 1.10, .2), (r * 1.04, -1.0)], 30, M["os_"], cap=False), (x[i] + .5 * math.sin(l * .08 + i), 0, 32)))
        o.append(place(lathe([(.01, 0), (r * .76, 0)], 24, M["noir_c"], cap=False), (x[i] + .5 * math.sin(l * .08 + i), 0, 26)))
        o.append(place(lathe([(.01, -5.5), (r * .6, -4.6), (r * 1.10, -1.6), (r * 1.16, 1.8), (r * 1.0, 3.2)], 28, M["cuivre_"], cap=False), (x[i], 0, z0)))
        for k in range(3):                                  # traits graves
            zg = z0 + l * (.36 + .07 * k)
            t = np.linspace(0, 2 * PI, 24)
            o.append(tu(np.stack([x[i] + np.cos(t) * r * 1.0, np.sin(t) * r * 1.0, 0 * t + zg], 1), .35, 5, "noir_c"))
    v = Vol((-44, -10, -2), (40, 10, 30), .5)               # deux brides de cuivre qui epousent les tuyaux
    F = np.full(v.n, 99., np.float32)
    for xi, r in zip(x, RR):
        F = smin(F, B(v, np.sqrt((v.X - xi) ** 2 + v.Y ** 2) - r), 1.2)
    for z0, z1 in ((17.5, 24.5), (1.0, 7.0)):
        ha = (z0 + z1) / 2 + .10 * (v.X + 2) * (1 if z0 > 10 else 1.7)
        ep = (z1 - z0) / 2
        o.append(plaque(v, F, -.2, 1.5, np.abs(v.Z - ha) - ep, "cuivre_", 14000, .7))
        for s in (1, -1):
            o.append(filet(v, F, 1.5, v.Z - ha - s * ep * .82, .6, "cuivre_", 5000))
    for i in range(6):
        xm = (x[i] + x[i + 1]) / 2
        o.append(H.blob((xm, -4.4, 21 + .10 * (xm + 2)), (1.9, 1.5, 2.2), "turq", sub=3))
    for k in range(4):                                      # lacet de cuir et ses pans
        o.append(tu([(-36 + 0 * k, -5, 12 + k * 1.6), (-31.5, -7.0, 12.4 + k * 1.6), (-26, -5, 12.2 + k * 1.6)], .8, 7, "cuir_r", 14))
    pl = []
    for Q in ([(-36, -4, 14), (-42, -6, 6), (-39, -8, -8), (-46, -6, -20), (-43, -6, -34)], [(-36, -4, 13), (-39, -8, 2), (-45, -8, -10), (-41, -6, -24)]):
        o.append(tu(Q, [.9, .9, .8, .7], 7, "cuir_r", 40))
        pl.append(Q[-1])
    TR = (((3, 0, 5), (0, 0, 0), .98), ((0, 0, 0), (-20, 0, 18), 1), ((-3, 0, -3), (0, 22, 0), 1))
    tr(o, *TR)
    vue(54, 32)
    lumiere((1, .95, .84), 3.0, (.20, .85, .85), 8, (1, .70, .40), 8, (.080, .105, .110), dc=(-.60, -.50, .74))
    im = ombrage(photo(o, 72), -60, .32)
    T = Toile()
    decor(T, (.08, .78, .80), (.12, .34, .55), 206, 1.45, (.1, .25), .95)
    h = pt((0, 0, 34), *TR)
    N_ = (1, .74, .30)
    for i, (P, w) in enumerate((([h + (-.30, .05), h + (-.15, .30), h + (.25, .28), h + (.60, .45), h + (1.0, .30)], .045), ([h + (.2, -.05), h + (.45, .12), h + (.70, -.05), h + (1.1, .05)], .035), ([h + (-.45, .10), h + (-.50, .35), h + (-.2, .52), h + (.2, .60)], .03))):
        I, t, s = trait(P, [.01, w, w, .008], 30, bruit(X * 3, Y * 3, 3, i) * .03)
        T.ajoute(rampe(np.clip(I, 0, 1) * (.35 + .65 * np.clip(.5 + bruit(s * 4, t * 3, 3, i) * 1.5, 0, 1)), teinte(N_)) * .45)
    sujet(T, im, (.8, 1.9, 1.9), (2.5, 1.5, .8), 1.25, .85, 1.1)
    for p, s, k_, a in ((h + (.14, .12), .155, 2, -14), (h + (-.42, .22), .125, 1, 12), (h + (.58, -.20), .135, 1, -18), (h + (.60, .34), .10, 0, 10)):
        note(T, p, s, N_, k_, a, 1.05)
    halo(T, h, .35, (1.0, .70, .30), .35, 1.7)
    etincelles(T, 30, h, .9, N_, 4, 50, .9, .0055, .035, 2.0, .1)
    fini(T, "I206")


def i207():
    """Diademe des chants : argent cisele, une petite harpe au front."""
    base()
    argente("argent", (.52, .54, .62), .20)
    dore()
    gemme("amet", (.10, .01, .30), (.55, .16, 1.0), (1, .85, 1), 2.6, .08, .04, .4)
    lumi("corde", (1.0, .82, .50), 3.2)
    matiere("satin", (.090, .030, .170), .6, 0, lo=.4, hi=2.0, creux=.9, ao=9, relief=.1, clair=(.35, .16, .60))
    o = []
    n = 150
    a = np.linspace(-PI * .94, PI * .94, n)                 # cercle ouvert derriere
    h = 8.0 + 11.0 * np.exp(-(a / .50) ** 2) + 1.8 * np.abs(np.cos(a * 4.5)) * np.exp(-(a / 1.7) ** 2)
    G = np.zeros((14, n, 3))
    for i in range(14):
        t = i / 13
        R = 1 + .06 * t
        G[i] = np.stack([np.sin(a) * 38 * R, -np.cos(a) * 32 * R, -6 + t * h - 5.0 * np.cos(a) * 0], 1)
    ba = cloth(G, "argent", None, thick=1.6)
    o.append(displace_(ba, .15, 4, 3))
    for i, w in ((0, 1.6), (13, 1.3)):
        o.append(tu(G[i] * (1.012, 1.012, 1), w, 9, "argent"))
    o.append(tu(G[3] * (1.03, 1.03, 1), .7, 7, "or_"))
    P0 = lambda b, z, e=1.0: np.array((math.sin(b) * 38 * (1.03 + e * .01), -math.cos(b) * 32 * (1.03 + e * .01), z))
    for s in (1, -1):                                       # pointes, volutes et pierres
        for k in range(1, 6):
            b = s * (k * PI / 4.5 * .5 + .16)
            zt = -6 + float(np.interp(b, a, h))
            l = (23, 18, 14, 11, 8)[k - 1]
            p = P0(b, zt)
            d = np.array((math.sin(b) * .35, -math.cos(b) * .35, 1))
            o.append(tu([p - (0, 0, 4), p + d * l * .5, p + d * l], [3.0, 2.2, .1], 8, "argent", 16))
            o.append(H.blob(tuple(p + d * (l + .8)), (1.5, 1.5, 1.8), "corde" if k % 2 else "argent", sub=3))
            o.append(H.blob(tuple(P0(b, -1.5, 3)), (2.0, 2.0, 2.7) if k % 2 else (1.5, 1.5, 1.9), "amet", sub=3))
            t = np.linspace(0, 2 * PI, 20)
            u = np.array((math.cos(b), math.sin(b), 0))
            o.append(tu(P0(b, -1.5, 2.5) + np.outer(np.cos(t) * (2.5 if k % 2 else 1.9), u) + np.outer(np.sin(t) * (3.2 if k % 2 else 2.4), (0, 0, 1)), .6, 6, "argent"))
            for e_ in (-1, 1):                              # deux feuilles d'argent au pied de chaque pointe
                b1 = b + e_ * .13
                o.append(tu([P0(b + e_ * .03, zt - 1, 2), P0(b1, zt + l * .22, 3.5), P0(b1 + e_ * .05, zt + l * .52, 4)], [1.7, 1.5, .1], 7, "argent", 14))
    y0 = -35.5                                              # la harpe
    ha = [tu([(-8.5, 0, -7), (-10.5, 0, 6), (-12.5, 0, 22), (-13.5, 0, 36), (-10.5, 0, 42.5), (-6.5, 0, 41), (-7.2, 0, 37)], [2.6, 2.3, 2.2, 2.4, 2.3, 1.7, .8], 12, "or_", 60),        # colonne et sa volute
          tu([(-11.0, 0, 37), (-4, 0, 33.5), (3, 0, 33.8), (10, 0, 30.5), (13.5, 0, 24.5)], [2.6, 2.0, 2.1, 2.1, 1.7], 12, "or_", 50),      # console
          tu([(-8.5, 0, -7), (0, 0, 1.5), (8.0, 0, 13), (13.8, 0, 25)], [3.4, 3.5, 2.9, 1.8], 12, "or_", 40)]       # caisse
    C1, C2 = spline([(-11.0, 0, 37), (-4, 0, 33.5), (3, 0, 33.8), (10, 0, 30.5), (13.5, 0, 24.5)], 60), spline([(-8.5, 0, -7), (0, 0, 1.5), (8.0, 0, 13), (13.8, 0, 25)], 60)
    for i in range(7):
        t = .12 + i * .118
        ha.append(tu([C1[int(t * 59)], C2[int((.10 + i * .125) * 59)]], .46, 6, "corde"))
        ha.append(H.blob(tuple(C1[int(t * 59)] + (0, -1.6, 1.0)), .8, "argent", sub=2))
    ha.append(H.blob((-13.4, -1.4, 38), (2.4, 2.0, 2.4), "amet", sub=3))
    ha.append(place(relief([(0, 8), (5.6, 1), (0, -9), (-5.6, 1)], 3.4, "amet", .9, .45, faces=1200), (-1.0, -3.4, -5)))
    ha.append(place(relief([(0, 10.4), (7.4, 1), (0, -11.6), (-7.4, 1)], 2.0, "argent", .7, .45, faces=1500), (-1.0, -1.4, -5)))
    pose(ha, (0, y0, 0), (-6, 0, 0), 1.12)
    o += ha
    TR = (((0, 0, -11), (0, 0, 24), .98), ((0, 0, 0), (0, 7, 0), 1), ((2, 0, 1), (0, 0, 0), 1))
    tr(o, *TR)
    vue(54, 34, 17)
    lumiere((1, .97, .92), 2.8, (.60, .30, 1), 6, (.55, .70, 1), 5, (.060, .050, .110), dc=(-.60, -.45, .74))
    im = ombrage(photo(o, 72), -80, .28)
    c = pt((0, y0 - 2, 20), *TR)
    T = Toile()
    decor(T, (.56, .28, 1), (.30, .20, .70), 207, 1.05, tuple(c), .85)
    rayons(T, c, (1.1, .5, 1.7), .7, 5, 6, 1.1)
    halo(T, c, .55, (1.0, .62, .90), .50, 1.6)
    for i in range(5):                                      # portee de lumiere qui ondule derriere
        y = .34 + .055 * i + .10 * np.sin(X * 3.0 + .5) + .05 * X
        T.ajoute(np.exp(-(np.abs(Y - y) / .0065) ** 1.4) * sstep(1.05, .4, np.abs(X)) * .42, (1.3, .85, 1.2))
    sujet(T, im, (1.6, .9, 2.8), (1.3, 1.5, 2.6), 1.22, .85, 1.2)
    halo(T, c, .26, (1.8, 1.2, .55), .50, 1.6)
    for p, s, k_, a in (((-.68, .42), .13, 1, 10), ((.52, .52), .12, 2, -8), ((-.36, .70), .085, 0, -10), ((.80, .20), .085, 1, 8)):
        note(T, p, s, (1, .80, .48), k_, a, .95)
    etincelles(T, 30, c, .95, (1, .82, .55), 4, 90, 1.1, .0055, .035, 2.0, .15)
    fini(T, "I207")


def i208():
    """Pierre de veille : une pierre bleue levee, un oeil ouvert grave dedans."""
    base()
    pierre_("pierre_b", (.030, .088, .235), ech=.05, ao=10, clair=(.24, .42, .78), sombre=(.002, .007, .030), arete=.7)
    gemme("iris", (.0, .05, .34), (.02, .34, 1.0), (.45, .95, 1), 1.9, .10, .04, .7)
    lumi("grave", (.25, .80, 1.0), 2.8)
    matiere("noir_p", (.002, .006, .020), .15, 0, vernis=1.0)
    ferre("fer_n", (.120, .100, .085), .40, clair=(.75, .62, .44), ao=6)
    v = Vol((-40, -24, -52), (40, 22, 52), .64)
    X_, Y_, Z_ = v.X, v.Y, v.Z
    q = np.sqrt((X_ / (31 - 5.0 * sstep(5, 48, Z_) - 2.5 * sstep(-10, -45, Z_))) ** 2 + (Z_ / 46) ** 2)
    D = np.maximum((q - 1) * 30, np.abs(Y_) - 15 * np.clip(1 - q ** 3 * .35, .3, 1))
    g = np.random.default_rng(9)
    for i in range(26):                                     # faces eclatees au burin
        n = g.normal(size=3) * (1, .8, 1)
        n /= np.linalg.norm(n)
        if n[1] < -.72:
            continue
        d = np.linalg.norm(n * (31, 15, 46)) * g.uniform(.84, .97)
        D = smax(D, n[0] * X_ + n[1] * Y_ + n[2] * Z_ - d, .8)
    xe, ze = X_, Z_ - 3
    ha = 13.5 * np.clip(1 - (np.abs(xe) / 24.5) ** 1.75, -1, 1)           # amande de l'oeil
    ba = -11.0 * np.clip(1 - (np.abs(xe) / 24.5) ** 1.9, -1, 1)
    am = np.maximum(ze - ha, ba - ze)
    av = Y_ < 0
    D = np.where(av, D - 2.2 * np.exp(-((am - 2.6) / 1.9) ** 2), D)        # paupieres en bourrelet
    prof = np.maximum(am + .2, -(Y_ + 6.0 + .12 * (xe ** 2 + ze ** 2) ** .5 * -1))
    D = np.maximum(D, -np.maximum(am + .3, Y_ + 8.0))
    sillon = np.full(v.n, 9., np.float32)
    lig = [([(-27, 14), (-14, 21.5), (0, 24), (14, 21.5), (27, 14)], 1.2), ([(-20, 29), (0, 34), (20, 29)], .9), ([(0, -11), (0, -30)], 1.2), ([(-8, -12), (-11, -24), (-6, -32)], 1.0), ([(8, -12), (11, -24), (6, -32)], 1.0), ([(-25, 1), (-29, 1)], 1.0), ([(25, 1), (29, 1)], 1.0)]
    tr_ = []
    for P, r in lig:
        s = spline([(x, 0, z + 3) for x, z in P], 40) if len(P) > 2 else np.linspace((P[0][0], 0, P[0][1] + 3), (P[1][0], 0, P[1][1] + 3), 40)
        dd = np.full((v.n[0], 1, v.n[2]), 99., np.float32)
        x2, z2 = X_[:, :1, :] * np.ones_like(Z_[:, :1, :]), Z_[:, :1, :] * np.ones_like(X_[:, :1, :])
        for a, b in zip(s[:-1], s[1:]):
            w = (b - a)[[0, 2]]
            t = np.clip(((x2 - a[0]) * w[0] + (z2 - a[2]) * w[1]) / (w @ w + 1e-9), 0, 1)
            dd = np.minimum(dd, np.hypot(x2 - a[0] - t * w[0], z2 - a[2] - t * w[1]))
        sillon = np.minimum(sillon, dd - r)
        tr_.append((s, r))
    D0 = D.copy().astype(np.float32)
    D = np.maximum(D, -np.maximum(np.maximum(sillon, -(D0 + 2.2)), Y_))
    D = (D + bruit_v(v, 5, .8, 4, 4)).astype(np.float32)
    o = [v.mesh(D, M["pierre_b"], 90000)]
    for s, r in tr_:
        o.append(tu(v.onto(D0, s, (0, -1, 0), -1.9, 40), r * .85, 7, "grave"))
    o.append(H.blob((0, -4.0, 4), (22.5, 6.5, 11.0), "noir_p", sub=4))
    o.append(H.blob((0, -6.4, 4.2), (10.6, 6.0, 10.6), "iris", sub=5))
    o.append(H.blob((0, -10.2, 4.2), (2.3, 2.8, 6.8), "noir_p", sub=4))
    for i in range(18):
        a = i * PI / 9
        c, s = math.cos(a), math.sin(a)
        o.append(tu([(c * 4.2, -11.9, 4.2 + s * 6), (c * 8.8, -9.8, 4.2 + s * 9.0)], [.12, .42], 5, "grave"))
    for i in range(9):                                      # socle d'eclats
        s = g.uniform(8, 15)
        o.append(place(rock(140 + i, (s * 1.3, s, s), 12, 4, .5, .9, .02, .04, M["pierre_b"]), (-42 + i * 10.5, g.uniform(-8, 10), -52 + g.uniform(-3, 4)), tuple(g.uniform(0, 360, 3))))
    TR = (((0, 0, 2), (0, 0, 0), .99), ((0, 0, 0), (2, 0, 17), 1), ((0, 0, 0), (0, 7, 0), 1))
    tr(o, *TR)
    point(place_pts(np.array([(0., -26, 5)]), *TR)[0], (.25, .70, 1), 4, 5)
    vue(55, 32, 2)
    lumiere((1, .95, .86), 3.8, (1, .62, .30), 3.5, (1, .68, .36), 5, (.050, .060, .095), dc=(-.70, -.34, .72))
    im = ombrage(photo(o, 72), -60, .32)
    c = pt((0, -11, 4), *TR)
    T = Toile()
    decor(T, (.95, .50, .22), (.50, .28, .20), 208, .75, (.1, .1), .90, "spirale")
    sujet(T, im, (2.2, 1.4, .7), (2.4, 1.5, .7), 1.45, .9, 1.3, .45, .7)
    halo(T, c, .30, (.12, .70, 1.8), .30, 1.6)
    halo(T, c + (-.055, .075), .026, (2.6, 2.9, 3.0), 1.0, 1.2)
    brume(T, -.74, -1.08, (.010, .015, .040), (.22, .30, .55), 6, .7)
    etincelles(T, 26, c, .95, (.40, .82, 1), 4, 90, 1.0, .005, .035, 2.0, .3)
    fini(T, "I208")


def i209():
    """Chant du sang : fine lame rouge, garde en lyre, les notes tournent autour."""
    base()
    gemme("sang_", (.16, .0, .008), (.90, .010, .022), (1, .42, .32), 2.2, .05, .06, .6)
    lumi("fil_r", (1.0, .30, .22), 2.6)
    argente("argent", (.42, .40, .46), .20, clair=(1, .90, .88))
    dore()
    cuiré("cuir_n", (.060, .012, .016), ao=3)
    ch = [(0, 6), (.6, 40), (-.6, 80), (0, 118)]
    l, P, N, a, b_ = lame(ch, [4.0, 3.5, 3.2, 2.9, 2.2, .1], [4.0, 3.5, 3.2, 2.9, 2.2, .1], [1.6, 1.5, 1.2, .1], "sang_", 90, True)
    o = [l, fil(P, N, a, .55, "fil_r", .02, .99), fil(P, -N, b_, .55, "fil_r", .02, .99)]
    for x in (1, -1):                                       # une portee gravee dans la gouttiere
        o.append(tu([(x * .9, 0, 10), (x * .9, .5, 44), (x * .7, -.4, 76)], [.5, .5, .1], 6, "fil_r", 50))
    for s in (1, -1):                                       # garde : une lyre
        o.append(tu([(0, s * 1.5, 2), (0, s * 9, -2.5), (0, s * 17, 3), (0, s * 17.5, 14), (0, s * 12, 21), (0, s * 13.5, 28), (0, s * 18.5, 30), (0, s * 19, 26)], [2.4, 2.4, 2.3, 2.0, 1.6, 1.4, 1.2, .3], 10, "argent", 70))
        o.append(tu([(0, s * 4, -1), (0, s * 11, -8), (0, s * 9, -16), (0, s * 3.6, -19)], [1.8, 1.7, 1.4, .8], 9, "argent", 34))
        for y in (6.8, 9.8, 12.8):
            o.append(tu([(0, s * y, -1), (0, s * (y + .4), 9), (0, s * (y - .2), 20 - abs(y - 9.8))], .32, 5, "fil_r"))
        o.append(tu([(0, s * 4.2, 19.4), (0, s * 12.4, 19.6)], [1.0, 1.0], 8, "argent"))
    o.append(H.blob((0, 0, 2), (3.8, 5.2, 5.4), "argent", sub=4))
    for x in (1, -1):
        o.append(H.blob((x * 3.0, 0, 2), (2.2, 3.2, 3.6), "sang_", sub=3))
    o.append(manche(-34, -2, 2.6, "cuir_n", 110, 1.0, .15, .9))
    z = np.linspace(-33, -3, 90)
    o.append(tu(np.stack([np.cos(z * .75) * 2.85, np.sin(z * .75) * 2.85, z], 1), .38, 6, "or_"))
    for z_ in (-3.5, -34):
        o.append(bague(z_, 3.4, 1.2, "or_"))
    o.append(H.blob((0, 0, -39.5), (4.0, 4.0, 4.8), "sang_", sub=4))
    for i in range(4):
        q = i * PI / 2 + PI / 4
        o.append(tu([(math.cos(q) * 2.6, math.sin(q) * 2.6, -34.5), (math.cos(q) * 4.6, math.sin(q) * 4.6, -39.5), (math.cos(q) * 1.0, math.sin(q) * 1.0, -45)], [.9, .8, .3], 6, "argent", 20))
    TR = (((0, 0, -37), (0, 0, -90), .98), ((0, 0, 0), (-10, 0, 20), 1), ((0, 0, 0), (0, 41, 0), 1))
    tr(o, *TR)
    vue(56, 30)
    lumiere((1, .93, .90), 3.0, (1, .16, .14), 9, (1, .55, .40), 7, (.110, .065, .085), dc=(-.60, -.50, .70))
    im = ombrage(photo(o, 72), -110, .20)
    T = Toile()
    decor(T, (1, .07, .13), (.50, .10, .32), 209, .85, (0, 0), .85, (40,))
    A_, B2 = pt((0, 0, 12), *TR), pt((0, 0, 116), *TR)
    D_ = distance(np.array([A_, B2]), .6)
    T.ajoute(np.exp(-(D_ / .20) ** 1.4) * .55, (1.2, .06, .10))
    t = np.linspace(0, 1, 60)                               # portee de cinq lignes en ruban autour de la lame
    ax_ = (B2 - A_) / np.linalg.norm(B2 - A_)
    nn = np.array((-ax_[1], ax_[0]))
    c0 = A_ + (B2 - A_) * .45
    ph = t * 2 * PI * 1.02 + 2.6
    E_ = np.stack([c0 + ax_ * (.62 * math.cos(p)) + nn * (.42 * math.sin(p)) for p in ph])
    U_ = np.stack([ax_ * math.cos(p) * .55 + nn * math.sin(p) for p in ph])
    U_ /= np.linalg.norm(U_, axis=1)[:, None]
    dev = np.sin(ph - .5) < .55

    def portee(sel, k):
        for i in range(5):
            Q = E_ + U_ * (i - 2) * .036
            for s in range(0, 59):
                if dev[s] == sel:
                    d = distance(Q[s:s + 2], .05)
                    T.ajoute(np.exp(-(d / .0058) ** 1.5) * .50 * k, (1.7, .42, .30))
    portee(False, .55)
    sujet(T, im, (2.6, .55, .45), (2.6, 1.2, .9), 1.20, .85, 1.1)
    portee(True, 1.0)
    halo(T, pt((0, 0, 60), *TR), .30, (1.4, .10, .10), .40, 1.6)
    for f, s, k_, a in ((.06, .125, 1, 14), (.22, .105, 0, -12), (.40, .135, 2, -10), (.62, .110, 1, -16), (.80, .125, 2, 8)):
        i = int(f * 59)
        note(T, E_[i] - U_[i] * .02, s, (1, .36, .26), k_, a, 1.05)
    halo(T, B2, .08, (2.4, .7, .5), .8, 1.3)
    etincelles(T, 30, c0, 1.0, (1, .20, .16), 4, None, .5, .0055, .04, 2.0, .3)
    fini(T, "I209")


def i210():
    """Opposition celeste : sur l'ecu, le soleil et la lune se font face."""
    base()
    dore()
    argente("argent", (.44, .50, .62), .22, clair=(.90, .96, 1.0))
    matiere("jour", (.520, .150, .022), .24, .2, lo=.5, hi=1.6, vernis=1.0, creux=.9, ao=5, relief=.12, clair=(1, .62, .20))
    matiere("nuit", (.012, .035, .170), .24, .2, lo=.5, hi=2.0, vernis=1.0, creux=.9, ao=5, relief=.12, clair=(.25, .45, 1.0))
    gemme("sol_", (.55, .10, .0), (1.0, .50, .06), (1, .95, .60), 3.4, .09, .05, .4)
    gemme("lun_", (.05, .16, .50), (.40, .68, 1.0), (1, 1, 1), 2.6, .09, .05, .4)
    v = Vol((-43, -13, -43), (43, 16, 43), .7)
    r, an = np.sqrt(v.X ** 2 + v.Z ** 2), np.arctan2(v.Z, v.X)
    C = B(v, r ** 2 / 190 - v.Y)
    # frontiere en S entre le jour (a gauche) et la nuit (a droite)
    fr = v.X - 11.0 * np.sin(v.Z / 34 * PI)
    o = []
    for s, m in ((-1, "jour"), (1, "nuit")):
        o.append(plaque(v, C - .25 * np.cos(an * 24) * sstep(10, 26, r), -2.2, 1.0, np.maximum(r - 32, -s * fr + 1.0), m, 18000, .6))
        o.append(plaque(v, C - .9 * np.clip((r - 30) / 3, 0, 1) - .8 * np.clip(1 - np.abs(r - 36) / 3, 0, 1), -3, 2.6, np.maximum(np.maximum(r - 39.5, 31 - r), -s * v.X + .3), "or_" if s < 0 else "argent", 16000, 1.0))
    o.append(v.mesh(smax(bead(C - 1.2, B(v, fr * .8), 1.7), B(v, r - 32), .3).astype(np.float32), M["argent"], 9000))
    for i in range(24):                                     # crans de la couronne
        a = i * PI / 12 + PI / 24
        c, s = math.cos(a), math.sin(a)
        o.append(tu([(c * 38, 6, s * 38), (c * 41, 5.6, s * 41), (c * (45.5 if i % 2 else 43), 5.6, s * (45.5 if i % 2 else 43))], [2.3, 2.0, .15], 4, "or_" if c < 0 else "argent", 10, False))
        o.append(H.blob((c * 35.8, 35.8 ** 2 / 190 - 3.2, s * 35.8), 1.25, "sol_" if c < 0 else "lun_", sub=2))
    S0, L0 = np.array((-13.5, 9.5)), np.array((14.0, -9.5))
    ys = lambda x, z: (x * x + z * z) / 190
    so = [H.blob((S0[0], ys(*S0) - 2.6, S0[1]), (8.2, 5.4, 8.2), "sol_", sub=5)]
    t = np.linspace(0, 2 * PI, 50)
    so.append(tu(np.stack([S0[0] + np.cos(t) * 8.8, np.full(50, ys(*S0) - 2.4), S0[1] + np.sin(t) * 8.8], 1), 1.0, 8, "or_"))
    for i in range(12):
        a = i * PI / 6
        d, w = np.array((math.cos(a), math.sin(a))), np.array((-math.sin(a), math.cos(a)))
        l = 9.0 if i % 2 == 0 else 5.6
        Q = [S0 + d * 10 , S0 + d * (10 + l * .5) + w * (1.6 if i % 2 == 0 else 0), S0 + d * (10 + l)]
        so.append(tu([(x, ys(x, z) - 2.6, z) for x, z in Q], [2.0, 1.6, .1], 6, "or_", 14))
    v2 = Vol((L0[0] - 14, -9, L0[1] - 14), (L0[0] + 14, 7, L0[1] + 14), .42)
    d1 = np.sqrt((v2.X - L0[0]) ** 2 + (v2.Z - L0[1]) ** 2) - 11.4
    d2 = np.sqrt((v2.X - L0[0] + 6.4) ** 2 + (v2.Z - L0[1] - 3.2) ** 2) - 9.4
    cr = np.maximum(d1, -d2)
    e = 3.6 * np.sqrt(np.clip(1 - (1 - np.clip(-cr / 4.5, 0, 1)) ** 2, 0, 1))
    y0 = ys(*L0) - 1.0
    so.append(v2.mesh(np.maximum(cr, np.abs(v2.Y - y0) - e - .4).astype(np.float32), M["lun_"], 9000))
    so.append(v2.mesh(bead(B(v2, cr - .3), B(v2, np.abs(v2.Y - y0) - .6), .95).astype(np.float32), M["argent"], 9000))
    for x, z, s in ((5.5, 2.5, 2.2), (24, 5, 1.7), (9, -22.5, 1.9), (22.5, -19.5, 1.3), (17, 10, 1.3)):         # etoiles
        q = relief([(0, 2.6 * s), (.45 * s, .45 * s), (2.6 * s, 0), (.45 * s, -.45 * s), (0, -2.6 * s), (-.45 * s, -.45 * s), (-2.6 * s, 0), (-.45 * s, .45 * s)], .9, "argent", .9, .28, faces=500)
        so.append(place(q, (x, ys(x, z) - 1.4, z)))
    o += so
    TR = (((0, 0, 0), (0, 0, 0), 1.08), ((0, 0, 0), (5, 0, -18), 1), ((0, 0, 0), (0, 8, 0), 1))
    tr(o, *TR)
    cs, cl = np.array((S0[0], -6, S0[1])), np.array((L0[0] + 5, -6, L0[1] - 2))
    point(place_pts(cs[None] + (0, -8, 0), *TR)[0], (1, .60, .18), 6, 4)
    point(place_pts(cl[None] + (0, -8, 0), *TR)[0], (.35, .60, 1), 6, 4)
    vue(53, 32, 2)
    lumiere((1, .94, .82), 2.9, (1, .58, .20), 8, (.35, .60, 1), 10, (.085, .085, .130), dc=(-.62, -.45, .72))
    im = ombrage(photo(o, 72), -40, .22)
    T = Toile()
    decor(T, (.60, .55, .95), (.30, .30, .62), 210, .55, (0, 0), .90)
    g_ = sstep(-.35, .35, X * .94 - Y * .34)
    T.C = T.C + ((1 - g_) * np.exp(-(np.hypot(X + .35, Y - .15) / .95) ** 2) * .34)[..., None] * np.array((1.4, .52, .10)) + (g_ * np.exp(-(np.hypot(X - .35, Y + .15) / .95) ** 2) * .34)[..., None] * np.array((.14, .42, 1.5))
    rayons(T, (-.2, .1), (1.6, .75, .20), .7 , 5, 6, 1.1)
    arc(T, (0, 0), 1.0, 100, 262, .09, (1, .60, .18), 1.0, 0, 3, .85, 1.2, .55)
    arc(T, (0, 0), 1.0, -80, 82, .09, (.35, .62, 1), 1.0, 0, 5, .85, 1.2, .55)
    sujet(T, im, (2.6, 1.5, .55), (.9, 1.6, 2.9), 1.24, .85, 1.1)
    p, q = pt(tuple(cs), *TR), pt(tuple(cl), *TR)
    halo(T, p, .30, (1.7, .85, .20), .55, 1.6)
    halo(T, p + (-.03, .04), .045, (2.8, 2.5, 1.8), .8, 1.2)
    halo(T, q, .30, (.35, .85, 2.0), .55, 1.6)
    halo(T, q, .04, (2.2, 2.6, 3.0), .6, 1.2)
    etincelles(T, 20, (-.3, .1), .95, (1, .66, .24), 4, 160, .8, .0055, .035, 2.0, .3)
    etincelles(T, 20, (.3, -.1), .95, (.5, .75, 1), 5, -20, .8, .0055, .035, 2.0, .3)
    fini(T, "I210")


def i211():
    """Tisse-reves : attrape-reves bleu et rose, des bulles de songe."""
    base()
    nacre("nacre", 1.0, .5)
    argente("argent", (.50, .48, .60), .22)
    matiere("osier", (.150, .070, .110), .55, 0, trame=(1, 1, 1), ech=.12, lo=.45, hi=2.0, creux=.9, ao=4, relief=.6, clair=(.62, .40, .56))
    lumi("fil_l", (.62, .78, 1.0), 2.2)
    gemme("perle_b", (.02, .16, .60), (.18, .62, 1.0), (.95, 1, 1), 2.6, .09, .04, .4)
    gemme("perle_r", (.45, .02, .22), (1.0, .28, .62), (1, .92, 1), 2.6, .09, .04, .4)
    o = []
    R = 30.0
    t = np.linspace(0, 2 * PI, 200)
    for k in range(3):                                      # cerceau de trois brins tresses
        a = t * 9 + k * 2 * PI / 3
        o.append(tu(np.stack([np.cos(t) * (R + np.cos(a) * 1.7), np.sin(a) * 1.7, np.sin(t) * (R + np.cos(a) * 1.7)], 1), 1.45, 9, "osier"))
    for i in range(12):
        a = i * PI / 6 + .13
        d = np.array((math.cos(a), 0, math.sin(a)))
        o.append(vers(lathe([(2.6, -1.5), (3.6, -.9), (3.6, .9), (2.6, 1.5)], 20, M["argent"], cap=False), tuple(d * R), (-math.sin(a), 0, math.cos(a))))
    A0 = [np.array((math.cos(i * PI / 6 + .13), math.sin(i * PI / 6 + .13))) * (R - 1.4) for i in range(12)]
    niv = A0
    for k in range(5):                                      # la toile : chaque rang s'accroche au milieu du precedent
        q = []
        for i in range(12):
            m_ = (niv[i] + niv[(i + 1) % 12]) / 2 * .87
            q.append(m_)
            for p in (niv[i], niv[(i + 1) % 12]):
                mi = (p + m_) / 2 * .985
                o.append(tu([(p[0], -.4 * k, p[1]), (mi[0], -.4 * k - .3, mi[1]), (m_[0], -.4 * k - .4, m_[1])], .36 - .02 * k, 5, "fil_l", 8))
            if (i + k) % 3 == 0:
                o.append(H.blob((m_[0], -.4 * k - .6, m_[1]), 1.25, "perle_b" if (i // 3 + k) % 2 else "perle_r", sub=3))
        niv = q
    o.append(H.blob((0, -2.6, 0), (6.4, 3.8, 6.4), "perle_r", sub=5))
    o.append(tu(np.stack([np.cos(t) * 7.2, 0 * t - 2.2, np.sin(t) * 7.2], 1), .95, 8, "argent"))
    B0, B1, R0, R1 = (.015, .10, .50), (.28, .72, 1.0), (.50, .03, .28), (1.0, .55, .82)
    pl = []
    for x, z, l, c0, c1, a, s in ((-20, -24, 40, B0, B1, 188, 1), (-14, -28, 30, R0, R1, 176, 2), (0, -32, 46, R0, R1, 181, 3), (-6, -32, 32, B0, B1, 191, 4), (7, -32, 32, B0, B1, 170, 5), (21, -23, 40, B0, B1, 171, 6), (14, -27, 30, R0, R1, 184, 7)):
        e = 5 + (s % 3) * 2.5
        d = np.array((math.sin(math.radians(a)), math.cos(math.radians(a))))
        p0, p1 = np.array((x, z)), np.array((x, z)) + d * e
        o.append(tu([(p0[0], 0, p0[1]), (p1[0], -1, p1[1])], .5, 6, "fil_l"))
        for i in range(2):
            q = p0 + d * (e * (.35 + .5 * i))
            o.append(H.blob((q[0], -1, q[1]), 1.9 - .3 * i, "perle_r" if (s + i) % 2 else "perle_b", sub=3))
        q = plume(l, 5.6, c0, c1, (.10, .30), .05 * (-1) ** s, s)
        place(q, (0, 0, 0), (0, 0, 16 * (-1) ** s))
        place(q, (0, 0, 0), (0, a, 0))
        o.append(place(q, (p1[0], -1.6 - .5 * (s % 3), p1[1])))
        o.append(vers(lathe([(1.0, -1.6), (1.7, -.8), (1.7, 1.2), (1.1, 2)], 14, M["argent"], cap=False), (p1[0], -1.6, p1[1]), (d[0], 0, d[1])))
    o.append(tu([(0, 0, R + 1), (2, 0, R + 9), (-1, 0, R + 18), (3, 0, R + 34)], .7, 7, "osier", 24))
    TR = (((0, 0, 13), (0, 0, -20), 1.02), ((0, 0, 0), (0, -11, 0), 1), ((3, 0, 1), (0, 0, 0), 1))
    tr(o, *TR)
    vue(55, 32, 2)
    lumiere((1, .96, .95), 2.9, (.30, .60, 1), 9, (1, .40, .75), 9, (.105, .085, .155), dc=(-.55, -.55, .72))
    im = photo(o, 72)
    c = pt((0, -3, 0), *TR)
    T = Toile()
    decor(T, (.62, .38, 1), (.20, .36, .85), 211, 1.0, tuple(c), .85, "spirale")
    T.C = T.C + (np.exp(-(np.hypot(X - .7, Y + .5) / .75) ** 2) * .20)[..., None] * np.array((1.3, .28, .80)) + (np.exp(-(np.hypot(X + .7, Y - .5) / .75) ** 2) * .16)[..., None] * np.array((.15, .60, 1.4))
    halo(T, c, .52, (.55, .50, 1.5), .60, 1.7)

    def bulle(p, r, seed):                                  # bulle irisee
        d = np.hypot(X - p[0], Y - p[1]) / r
        a = np.arctan2(Y - p[1], X - p[0])
        i_ = .5 + .5 * np.sin(a * 2 + seed + d * 3)
        C_ = np.array((.35, .85, 1.7)) * i_[..., None] + np.array((1.7, .45, 1.1)) * (1 - i_)[..., None]
        T.ajoute(C_ * ((np.exp(-((d - .93) / .075) ** 2) * .85 + np.where(d < 1, d ** 4 * .30 + .05, 0)))[..., None])
        halo(T, (p[0] - r * .42, p[1] + r * .46), r * .20, (2.4, 2.5, 2.8), 1.1, 1.8)
        halo(T, (p[0] + r * .45, p[1] - r * .50), r * .13, (1.6, 1.4, 2.0), .7, 1.8)
    bulle((-.74, -.30), .165, 1)
    bulle((.80, .62), .13, 4)
    sujet(T, im, (.9, 1.5, 2.8), (2.4, .9, 1.8), 1.25, .75, 1.1)
    halo(T, c, .20, (1.6, .55, 1.3), .55, 1.5)
    for p, r, s in (((.74, -.44), .20, 2), ((-.80, .10), .085, 3), ((.58, -.80), .09, 5), ((-.60, -.72), .11, 6), ((.86, .18), .065, 7), ((-.70, .78), .095, 8)):
        bulle(p, r, s)
    poussiere(T, 26, (1.8, 1.5, 2.6), 7)
    fini(T, "I211")


def i212():
    """Traineau du solstice : bois sculpte, patins d'or, il file dans la neige."""
    base()
    matiere("bois_r", (.230, .085, .034), .42, 0, trame=(.12, 1, 1), ech=.26, lo=.42, hi=1.9, creux=.92, ao=6, vernis=.4, relief=.45, clair=(.70, .38, .18), sombre=(.030, .008, .004))
    matiere("bois_n", (.090, .034, .018), .5, 0, trame=(.12, 1, 1), ech=.26, creux=.9, ao=5, relief=.5, vernis=.3, clair=(.42, .20, .10))
    dore()
    matiere("velours", (.330, .010, .024), .85, 0, lo=.4, hi=1.9, creux=.9, ao=8, relief=.3, clair=(.80, .10, .10), ar=1.6)
    matiere("neige", (.46, .56, .78), .75, 0, lo=.80, hi=1.25, creux=.70, ao=9, sombre=(.06, .11, .30), arete=0, relief=.40, ech_r=.9)
    matiere("poil", (.62, .60, .60), .9, 0, trame=(1, 1, 1), ech=.10, lo=.5, hi=1.5, creux=.85, ao=5, arete=0, relief=0, sombre=(.08, .07, .12))
    lumi("lampe", (1.0, .60, .18), 3.4)
    ferre("fer_n", (.060, .055, .060), .4, ao=4)
    # le traineau avance vers -X ; largeur en Y
    o = []
    for y in (-15, 15):
        P = spline([(40, y, -20), (20, y, -21), (-14, y, -21), (-32, y, -18), (-45, y, -7), (-46, y, 7), (-37, y, 13), (-30, y, 7), (-33, y, 1), (-37.5, y, 3)], 120)       # patin en crosse
        o.append(tu(P, np.interp(np.linspace(0, 1, 120), [0, .05, .7, 1], [1.0, 2.0, 2.0, .7]), 10, "or_"))
        for x0, x1 in ((24, 22), (4, 4), (-15, -16)):       # montants tournes
            o.append(tu([(x0, y, -20), (x0 * .98 + .3, y * .96, -15), (x1, y * .92, -9), (x1, y * .9, -4)], [1.9, 1.3, 2.3, 1.6], 12, "bois_n", 24))
            o.append(H.blob((x0 * .985 + .2, y * .955, -14), 2.2, "or_", sub=3))
        prof = [(31, -5), (34, 6), (38, 25), (35.5, 30), (30, 28), (27, 17), (16, 8.5), (2, 7), (-11, 9.5), (-22, 17.5), (-29, 21), (-34.5, 18), (-34, 12.5), (-29.5, 12.5), (-26, 6), (-23, -5)]
        S2 = spline([(a, b, 0) for a, b in prof + prof[:1]], 90)[:-1, :2]
        q = relief(S2[::-1] if y > 0 else S2, 1.7, "bois_r", .9, .5, faces=9000, base_=1.0)
        o.append(place(q, (0, y * .92, 0)))
        o.append(tu(np.c_[S2[:, 0], np.full(len(S2), y * .92 + np.sign(y) * 2.0), S2[:, 1]][list(range(len(S2))) + [0]], .75, 7, "or_"))
        sg = np.sign(y)
        for Q, w in (([(24, 4), (14, 2), (4, 0), (-6, 2), (-14, 6), (-20, 11), (-25, 14), (-28, 12), (-25.5, 10)], 1.0), ([(28, 2), (31.5, 12), (34.5, 22), (32.5, 25.5), (30.5, 22)], .9), ([(10, 2), (12, 5.5), (8, 6), (7.5, 3.5)], .7), ([(-3, 1), (-3, 5), (-7, 5.6), (-7.5, 3.4)], .7), ([(-12, 4), (-14, 1), (-18, 1.5), (-17.5, 4)], .7), ([(18, 2.6), (20, -1.5), (24, -1), (23, 1.6)], .7)):       # rinceaux
            o.append(tu([(a, y * .92 + sg * 2.6, b) for a, b in Q], [w * .5, w, w, w * .9, w * .3], 7, "or_", 40))
        o.append(H.blob((31.8, y * .92 + sg * 2.4, 23.5), (2.0, 1.3, 2.0), "lampe", sub=3))
    for i in range(9):                                      # plancher
        x = -22 + i * 6.2
        o.append(place(block(5.6, 28, 2.4, 3 + i, M["bois_n"], 8, .5), (x, 0, -6.5)))
    o.append(place(block(4, 27, 27, 21, M["bois_r"], 14, .6), (33, 0, 0), (0, 12, 0)))
    v = Vol((-12, -14, -5), (36, 14, 32), .55)              # coussins de velours
    g = v.new()
    g.add(ell((11, 0, 1.5), (19, 12.6, 5.6)))
    g.add(ell((29, 0, 14), (5.2, 12.4, 12.5), rot(0, 12, 0)), 2)
    cap_ = 1.0 * (np.abs(np.sin((v.X - 2) * .38)) * np.abs(np.sin((v.Y + 6) * .38))) ** .5
    o.append(v.mesh((g.D + 1.2 - cap_ * 1.3).astype(np.float32), M["velours"], 16000))
    fo = tu([(-6, -14.5, 4.5), (-7, -6, 6), (-7, 4, 6), (-6, 14.5, 4.5)], 2.6, 14, "poil", 30)      # couverture bordee de fourrure
    o += [fo, hairs(fo, 3800, 4.2, .30, "poil", 4, back=(-.2, 0, -.3), lift=.8)]
    fo = tu([(35, -13, 29), (36.5, -5, 31), (36.5, 5, 31), (35, 13, 29)], 2.8, 14, "poil", 30)
    o += [fo, hairs(fo, 3800, 4.2, .30, "poil", 6, back=(.1, 0, -.2), lift=.9)]
    la = [tu([(-29, -14, 20), (-31, -15, 31), (-38, -15, 35), (-42, -15, 32)], [1.3, 1.1, .9, .7], 8, "or_", 30),     # lanterne de proue
          place(lathe([(.01, -9), (3.2, -9), (3.6, -8), (3.0, -7)], 6, M["fer_n"], smooth=False), (-42, -15, 28)), place(lathe([(3.6, 0), (4.2, 1), (1.6, 4), (.01, 4.4)], 6, M["fer_n"], smooth=False), (-42, -15, 28)),
          H.blob((-42, -15, 24), (2.4, 2.4, 3.4), "lampe", sub=3)]
    for i in range(6):
        a = i * PI / 3
        la.append(tu([(-42 + math.cos(a) * 3.3, -15 + math.sin(a) * 3.3, 19.5), (-42 + math.cos(a) * 3.6, -15 + math.sin(a) * 3.6, 28.5)], .42, 6, "fer_n"))
    o += la
    n = Vol((-112, -104, -42), (112, 70, -6), 1.5)          # champ de neige fendu par les patins
    D = n.Z + 21.5 - 3.4 * np.sin(n.X * .07 + 1) - 2.2 * np.sin(n.Y * .13 + n.X * .05)
    for y in (-15, 15):
        D = D + 3.2 * np.exp(-((n.Y - y) / 3.0) ** 2) - 2.4 * np.exp(-((np.abs(n.Y - y) - 5.6) / 2.6) ** 2)
    D = D - 7.0 * np.exp(-((n.X + 62) / 26) ** 2 - ((n.Y - 26) / 30) ** 2) - 6.0 * np.exp(-((n.X - 66) / 24) ** 2 - ((n.Y + 8) / 26) ** 2)
    o.append(n.mesh((B(n, D) + bruit_v(n, 11, 2.4, 3, 4)).astype(np.float32), M["neige"], 60000))
    TR = (((0, 0, 0), (0, 0, 26), .99), ((0, 0, 0), (0, 7, 0), 1), ((2, 0, 4), (0, 0, 0), 1))
    tr(o, *TR)
    L_ = place_pts(np.array([(-42., -19, 24)]), *TR)[0]
    point(L_, (1, .58, .20), 16, 4)
    vue(55, 34, 17)
    lumiere((1, .92, .82), 2.7, (.40, .65, 1), 8, (.55, .75, 1), 8, (.080, .105, .175), dc=(-.50, -.55, .74))
    im = ombrage(photo(o, 72), -80, .25)
    T = Toile()
    decor(T, (.30, .55, 1), (.14, .22, .60), 212, .85, (.0, .35), .85)
    for i, (y0, a_) in enumerate(((.62, .20), (.46, .13))):   # aurore boreale
        y = y0 + a_ * np.sin(X * 2.4 + i * 2) + .06 * np.sin(X * 6 + i)
        st = np.clip(.5 + bruit(X * 12, Y * .8, 3, 4 + i) * 1.6, 0, 1)
        T.ajoute(np.where(Y > y, np.exp(-(Y - y) / .26), np.exp(-((Y - y) / .03) ** 2)) * st * .30, ((.20, 1.2, .85), (.45, .60, 1.4))[i])
    g_ = np.random.default_rng(3)                           # sapins au loin
    for i in range(15):
        x0, h = -1.05 + i * .15 + g_.normal() * .03, g_.uniform(.28, .52)
        u = np.clip((Y + .26) / h, 0, 1)
        w = h * .34 * (1 - u) * (.62 + .38 * ((u * 6) % 1 < .55)) + .004
        T.couvre(np.array((.018, .040, .085)) * (1 + 2.2 * sstep(.2, -.6, (X - x0) / np.maximum(w, 1e-3)))[..., None], sstep(1.1, .8, np.abs(X - x0) / w) * (Y > -.26) * (Y < -.26 + h) * .85)
    sujet(T, im, (1.1, 1.6, 2.6), (1.2, 1.7, 2.6), 1.28, .8, 1.1)
    e = pt((-42, -15, 24), *TR)
    halo(T, e, .34, (1.7, .80, .22), .70, 1.5)
    halo(T, e, .06, (2.8, 2.2, 1.2), .8, 1.3)
    a, b = pt((40, -15, -20), *TR), pt((-30, -15, -20), *TR)
    fumee(T, np.exp(-(distance(np.array([a, b]), .5) / .16) ** 2) * .75 * sstep(-1.0, .6, X), (.10, .15, .28), (.85, .98, 1.25), 5, 3.2, (-.4, .8), .75)
    flocons(T, 80, 9, 1.0, (2.0, 2.2, 2.6), (.007, .024))
    fini(T, "I212")


def petit_chien(v):
    """Petit chien assis, de trois quarts, sculpte d'un bloc : grandes oreilles, museau court. Regarde vers -Y."""
    g = v.new()
    g.add(limb([(0, 6, -13), (0, 2, -4), (0, -2, 5)], [8.6, 7.8, 6.2], 24))        # croupe, dos, poitrail
    g.add(mir(ell((6.4, 2.5, -15), (4.6, 7.0, 6.0))), 2.0)     # cuisses
    g.add(mir(limb([(6.8, -2, -19.4), (6.8, -7.5, -20)], [2.6, 2.4], 10)), 1.2)
    g.add(mir(limb([(3.4, -4, 2), (3.8, -7, -9), (3.8, -8, -19), (3.8, -11, -20.4)], [3.2, 2.5, 2.2, 2.3], 24)), 1.6)
    g.add(ell((0, -6, 12.5), (9.2, 8.8, 8.2)), 2.2)          # grosse tete de chiot
    g.add(limb([(0, -12, 10.4), (0, -20.6, 8.4)], [4.5, 3.1], 12), 1.8)
    g.sub(limb([(-3.4, -17.6, 6.8), (0, -22.4, 6.4), (3.4, -17.6, 6.8)], [.3, .5, .3], 12), .4)
    g.add(mir(limb([(5.6, -3.6, 17.5), (8.6, -3.6, 25.0), (11.2, -4.2, 32.5)], [4.9, 3.2, .3], 20, ((0, 1, 0), .5))), 1.4)
    g.sub(mir(limb([(6.4, -7.0, 20), (8.8, -6.0, 25.5), (10.4, -5.4, 30)], [1.7, 1.4, .2], 14)), .8)
    g.add(limb([(0, 13, -16), (7, 17, -13), (13, 14, -4), (12, 11, 5)], [2.8, 2.8, 2.4, .5], 26), 1.6)
    a = np.arctan2(v.X, v.Z - 4)
    po = np.abs(np.sin(a * 11 + v.Y * .5 + np.sin(v.Z * .4))) * .6
    return (g.D - po * sstep(-10, 0, v.Y) + bruit_v(v, 3, .5, 3, 3)).astype(np.float32)


def i213():
    """Pique du royaume de Zak : pique torse violette, un petit chien d'ombre monte la garde."""
    base()
    matiere("bois_v", (.070, .026, .130), .40, 0, trame=(1, 1, .3), ech=.12, lo=.45, hi=2.2, creux=.9, ao=5, vernis=.45, relief=.5, clair=(.48, .28, .85))
    dore("or_n", (.42, .26, .11), .30)
    gemme("lame_z", (.10, .008, .32), (.52, .14, 1.0), (1, .85, 1), 2.6, .05, .05, .7)
    lumi("fil_v", (.72, .32, 1.0), 2.8)
    matiere("ombre_c", (.012, .006, .030), .50, 0, lo=.5, hi=2.0, creux=.9, ao=5, relief=.3, clair=(.09, .04, .20), arete=.6)
    matiere("nez_c", (.004, .003, .008), .15, 0, vernis=1.0)
    lumi("oeil_v", (.95, .75, 1.0), 3.4)
    z = np.linspace(-120, 34, 240)                          # deux brins qui se tordent l'un sur l'autre
    o = []
    for k in range(2):
        a = z * .115 + k * PI
        R = np.interp(z, [-120, -10, 20, 34], [2.4, 3.0, 4.4, 1.6])
        o.append(tu(np.stack([np.cos(a) * R, np.sin(a) * R, z], 1), np.interp(z, [-120, 0, 24, 34], [2.7, 3.2, 3.0, 1.6]), 12, "bois_v"))
    a = z[:215] * .115 + PI / 2
    o.append(tu(np.stack([np.cos(a) * 2.9, np.sin(a) * 2.9, z[:215]], 1), .95, 7, "fil_v"))
    for q, k_ in ((-6, 1.2), (-44, 1.0), (24, 1.1)):
        o.append(place(lathe([(4.5, -3.0 * k_), (6.6, -2.2 * k_), (7.4, 0), (6.6, 2.2 * k_), (4.5, 3.0 * k_)], 30, M["or_n"], cap=False), (0, 0, q)))
    n, m = 60, 5                                            # fer de pique : quatre aretes vrillees
    V, F = [], []
    zl = np.linspace(26, 82, n)
    for i, h in enumerate(zl):
        t = i / (n - 1)
        r1 = np.interp(t, [0, .10, .30, .7, 1], [2.5, 8.5, 11.0, 5.4, .05])
        r2 = r1 * .36
        for j_ in range(8):
            b = j_ * PI / 4 + t * 2.6
            r = r1 if j_ % 2 == 0 else r2
            V.append((math.cos(b) * r, math.sin(b) * r, h))
    F = [(i * 8 + j_, i * 8 + (j_ + 1) % 8, (i + 1) * 8 + (j_ + 1) % 8, (i + 1) * 8 + j_) for i in range(n - 1) for j_ in range(8)]
    L = mesh("fer", V, F, M["lame_z"], False)
    o.append(L)
    for j_ in range(0, 8, 2):
        o.append(tu(np.array(V).reshape(n, 8, 3)[2:-1, j_], np.linspace(.75, .15, n - 3), 6, "fil_v"))
    for s in (1, -1):                                       # crochets a la base du fer
        o.append(tu([(s * 4, 0, 25), (s * 13, 0, 25), (s * 19, 0, 33), (s * 16, 0, 44)], [3.2, 2.8, 2.0, .1], 8, "or_n", 34))
        o.append(tu([(s * 5, 0, 22), (s * 11, 0, 17), (s * 12, 0, 9)], [2.2, 1.5, .1], 8, "or_n", 22))
    TP = (((0, 0, -14), (0, 0, 20), 1.0), ((0, 0, 0), (-6, 0, 0), 1), ((9, 6, 7), (0, 38, 0), .95))
    tr(o, *TP)
    v = Vol((-20, -24, -28), (20, 24, 40), .48)
    ch = [v.mesh(petit_chien(v), M["ombre_c"], 60000), H.blob((0, -23.4, 9.4), (1.9, 1.4, 1.5), "nez_c", sub=3)]
    for s in (1, -1):
        ch.append(H.blob((s * 4.6, -14.0, 14.2), (2.2, 1.1, 1.9), "oeil_v", (0, s * -14, s * 20), 3))
    t = np.linspace(0, 2 * PI, 40)                          # collier d'or et sa medaille
    ch.append(tu(np.stack([np.cos(t) * 6.9, -2.6 + np.sin(t) * 7.4, 4.6 - np.sin(t) * -1.8], 1), 1.2, 8, "or_n"))
    ch.append(H.blob((0, -10.6, .8), (2.1, 1.0, 2.1), "fil_v", sub=3))
    TC = (((0, 0, 0), (0, 0, -36), 1.24), ((29, -16, -25), (0, 0, 0), 1))
    tr(ch, *TC)
    vue(55, 32, 3)
    lumiere((.98, .93, 1), 3.1, (.65, .30, 1), 10, (.70, .45, 1), 9, (.075, .055, .125), dc=(-.60, -.50, .72))
    ip = ombrage(photo(o, 64), -60, .25)
    lumiere((.92, .90, 1), 1.5, (.62, .26, 1), 5, (.70, .40, 1), 5, (.018, .012, .040), dc=(-.60, -.50, .72))
    ic = photo(ch, 64)
    T = Toile()
    decor(T, (.62, .24, 1), (.24, .20, .72), 213, 1.0, (.2, .25), .85, "spirale")
    A_, B2 = pt((0, 0, 28), *TP), pt((0, 0, 82), *TP)
    D_ = distance(np.array([A_, B2]), .7)
    T.ajoute(np.exp(-(D_ / .22) ** 1.4) * .60, (.62, .18, 1.5))
    sujet(T, ip, (1.3, .7, 2.8), (1.6, .9, 2.8), 1.35, .85, 1.1)
    halo(T, B2, .10, (1.8, 1.0, 2.8), .8, 1.3)
    halo(T, (A_ + B2) / 2, .22, (1.0, .35, 2.0), .45, 1.6)
    q = pt((0, 0, 0), *TC)                                  # l'ombre qui fume derriere le chien
    fumee(T, np.exp(-(((X - q[0]) / .52) ** 2 + ((Y - q[1] + .02) / .56) ** 2)) * .95, (.14, .05, .34), (.80, .34, 1.5), 5, 2.4, (-.5, .8), .85)
    halo(T, q, .60, (.55, .18, 1.2), .50, 1.7)
    sujet(T, ic, (1.5, .65, 3.0), (1.4, .60, 2.9), .95, .5, 1.2, .8, .8)
    for s in (1, -1):
        e = pt((s * 4.6, -15.0, 14.2), *TC)
        halo(T, e, .085, (1.2, .55, 2.4), .7, 1.4)
        halo(T, e, .022, (2.8, 2.4, 3.0), .8, 1.2)
    fumee(T, sstep(-.70, -1.05, Y + .12 * bruit(X * 3, Y * 3, 3, 3)) * .9, (.010, .005, .030), (.32, .14, .66), 9, 2.8, (-.4, .9), .8)
    etincelles(T, 30, (.1, .1), 1.0, (.72, .35, 1), 4, None, .5, .005, .035, 2.0, .3)
    fini(T, "I213")


# ================================================================== Planches et lancement
ICONES = {k.upper(): f for k, f in list(globals().items()) if len(k) == 4 and k[0] == "i" and k[1:].isdigit() and int(k[1:]) >= 171 and callable(f)}
LOTS = {"essai": (171, 173, 181, 190), "e2": (172, 174, 175, 176, 177, 178, 190), "lot0": range(171, 177), "lot1": range(177, 183), "lot2": range(183, 189), "lot3": range(189, 195), "lot4": range(195, 201), "lot5": range(201, 207), "lot6": range(207, 214)}
CHIFFRES = {"0": "757", "1": "262", "2": "0", "3": "0"}


def numero(F, y, x, n, k=3):
    """Ecrit un nombre dans la planche (police de points 3 x 5)."""
    P = {"0": "111101101101111", "1": "010110010010111", "2": "111001111100111", "3": "111001111001111", "4": "101101111001001", "5": "111100111001111", "6": "111100111101111", "7": "111001010010010", "8": "111101111101111", "9": "111101111001111"}
    for i, c in enumerate(str(n)):
        for q, b in enumerate(P[c]):
            if b == "1":
                y0, x0 = y + (4 - q // 3) * k, x + (i * 4 + q % 3) * k
                F[y0:y0 + k, x0:x0 + k] = (.95, .82, .45)


def planche_(noms, sortie, cols=6, g=256):
    """Chaque icone en grand, puis a 66 et 38 pixels dessous, avec son numero."""
    reset()
    h, n = g + 78, -(-len(noms) // cols)
    F = np.full((n * h, cols * (g + 6), 3), .045, np.float32)
    for k, i in enumerate(noms):
        A = IC.charge("I%d" % i)
        y, x = (n - 1 - k // cols) * h, (k % cols) * (g + 6)
        F[y + 76:y + 76 + g, x:x + g] = A if g == 256 else reduit(A, g)
        F[y + 6:y + 72, x + 20:x + 86] = reduit(A, 66)
        F[y + 20:y + 58, x + 106:x + 144] = reduit(A, 38)
        numero(F, y + 30, x + 170, i, 4)
    save_png(sortie, F, folder=PREVIEW)
    log("planche", sortie, len(noms))


if __name__ == "__main__":
    for quoi in sys.argv[sys.argv.index("--") + 1:]:
        if quoi == "planche":
            planche_(range(171, 214), "planche_icones_lotD", 8)
            continue
        if quoi.startswith("vue="):                         # vue=171,175 : petite planche de controle
            planche_([int(q) for q in quoi[4:].split(",")], "lotD_vue", 4)
            continue
        L = ["I%d" % i for i in LOTS[quoi]] if quoi in LOTS else quoi.split(",")
        for n in L:
            if n not in ICONES:
                continue
            try:
                ICONES[n]()
            except Exception:
                import traceback
                traceback.print_exc()
                log("Error", n)
        planche_([int(q[1:]) for q in L], "lotD_" + (quoi if quoi in LOTS else "vue"), 4)
    log("FINI")
