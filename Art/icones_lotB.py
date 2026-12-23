"""Icones peintes des objets 83 a 126 : avances (83 a 108), puis majeurs d'attaque et de critique (109 a 126).

Meme chaine que icones_objets.py : sujet sculpte et rendu en 3D (Cycles, fond transparent), puis peint par-dessus en 2D.
Lancer : pool.ps1 -Max 1 'icones_lotB:lot0' ... ou blender -b --factory-startup -P Art/icones_lotB.py -- I83 | lot0 | planche
Reperes : camera en -Y, X vers la droite, Z vers le haut ; a la distance de l'origine, le cadre va de -L a +L.
Les objets majeurs ont un fond plus vif (fond_rare), de l'or ou une gemme, et une magie qui deborde de l'objet.
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import icones as IC
import icones_objets as IO
from icones_objets import *
from champions import spirale

COL = lambda c: np.asarray(c, np.float32)


# ================================================================== Bibliotheque : matieres
def metaux():
    mk("or_", (.500, .270, .072), .30, 1.0, lo=.24, hi=2.0, edge=1.6, cool=.1, ao=8, scale=.10, cavity=.92)
    mk("laiton", (.390, .225, .078), .38, 1.0, lo=.22, hi=2.0, edge=1.7, cool=.1, ao=8, scale=.09, cavity=.95, bump=.3)
    mk("cuivre", (.470, .165, .070), .32, 1.0, lo=.22, hi=2.0, edge=1.6, cool=.1, ao=7, scale=.09, cavity=.95, bump=.25)
    mk("argent", (.400, .420, .480), .27, 1.0, lo=.26, hi=1.9, edge=1.7, cool=.1, ao=8, scale=.10, cavity=.92)
    acier("acier_", (.215, .230, .270), .28, .24, 2.3, bump=.35, ao=8)
    acier("noir_", (.062, .064, .084), .34, .28, 2.8, edge=2.5, ao=9)
    acier("vif_", (.330, .350, .400), .24, .34, 1.8, edge=2.3)


def bois_(nom="bois", c=(.150, .080, .038), **kw):
    mk(nom, c, kw.pop("rough", .58), **{**dict(lo=.28, hi=2.1, edge=1.7, streak=(1, 1, .15), bump=.6, scale=.09, cavity=.95), **kw})


def gemme_fendue(nom, sombre, vif, clair, fente=(1, .5, 1), k=1.4, ech=.055, larg=.05, kf=5.0, seed=0.0, rough=.10):
    """Cristal parcouru de felures : bords noirs, lumiere au fond."""
    n = Nodes(nom)
    lw = n.n("LayerWeight")
    lw.inputs[0].default_value = .5
    f = n.math("SUBTRACT", 1.0, lw.outputs["Facing"])
    no = n.noise(ech, 5)
    v = n.ramp(n.math("ADD", n.math("MULTIPLY", f, .62), n.math("MULTIPLY", n.math("SUBTRACT", no, .5), .9)), .12, .95)
    c = n.mix(n.ramp(v, 0, .55), sombre, vif)
    c = n.mix(n.ramp(v, .55, 1.0), c, clair)
    mp = n.n("Mapping")
    n.l(n.n("TexCoord").outputs["Object"], mp.inputs[0])
    mp.inputs["Scale"].default_value = (ech,) * 3
    mp.inputs["Location"].default_value = (seed, seed * .7, seed * 1.3)
    nz = n.n("TexNoise")
    n.l(mp.outputs[0], nz.inputs["Vector"])
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 3.0, 4
    ad = n.n("VectorMath", operation="MULTIPLY_ADD")
    n.l(nz.outputs["Color"], ad.inputs[0])
    ad.inputs[1].default_value = (.55,) * 3
    n.l(mp.outputs[0], ad.inputs[2])
    vo = n.n("TexVoronoi", feature="DISTANCE_TO_EDGE")
    n.l(ad.outputs[0], vo.inputs["Vector"])
    vo.inputs["Scale"].default_value = 1.0
    q = n.ramp(vo.outputs["Distance"], larg, larg * .35)
    h = n.ramp(vo.outputs["Distance"], larg * 3.0, larg * .8)
    c = n.mix(n.math("MULTIPLY", h, .85), c, tuple(COL(sombre) * .25))
    b = n.n("BsdfPrincipled")
    n.val(b.inputs["Base Color"], n.mix(.5, c, sombre))
    b.inputs["Roughness"].default_value = rough
    b.inputs["Coat Weight"].default_value, b.inputs["Coat Roughness"].default_value = 1.0, .03
    n.val(b.inputs["Emission Color"], n.mix(q, c, fente))
    n.val(b.inputs["Emission Strength"], n.math("ADD", n.math("MULTIPLY", n.math("ADD", n.math("POWER", v, 1.5), .05), k * .62), n.math("MULTIPLY", q, kf * .3)))
    bp = n.n("Bump")
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = .8, 1.2
    n.l(n.ramp(vo.outputs["Distance"], 0, larg * 2), bp.inputs["Height"])
    n.l(bp.outputs[0], b.inputs["Normal"])
    n.l(b.outputs[0], n.n("OutputMaterial").inputs[0])
    M[nom] = n.m
    return n.m


def gemme_v(nom="gemv", k=1.5, rough=.08, ech=.06, veines=.5):
    """Cristal dont la teinte vient des sommets (attribut "peint")."""
    n = Nodes(nom)
    at = n.n("Attribute", attribute_name="peint")
    lw = n.n("LayerWeight")
    lw.inputs[0].default_value = .5
    v = n.ramp(n.math("ADD", n.math("MULTIPLY", n.math("SUBTRACT", 1.0, lw.outputs["Facing"]), .62), n.math("MULTIPLY", n.math("SUBTRACT", n.noise(ech, 5), .5), 1.5 * veines)), .12, .95)
    c = n.mix(n.ramp(v, 0, .55), n.mix(1.0, at.outputs["Color"], (.10, .10, .10), "MULTIPLY"), at.outputs["Color"])
    c = n.mix(n.ramp(v, .55, 1.0), c, n.mix(.55, at.outputs["Color"], (1, 1, 1)))
    b = n.n("BsdfPrincipled")
    n.val(b.inputs["Base Color"], n.mix(1.0, c, (.55, .55, .55), "MULTIPLY"))
    b.inputs["Roughness"].default_value = rough
    b.inputs["Coat Weight"].default_value, b.inputs["Coat Roughness"].default_value = 1.0, .03
    n.val(b.inputs["Emission Color"], c)
    n.val(b.inputs["Emission Strength"], n.math("MULTIPLY", n.math("ADD", n.math("POWER", v, 1.5), .05), k * .62))
    bp = n.n("Bump")
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = .22, 1.0
    n.l(n.noise(ech * 3.5, 4, (1, 1, .35), seed=4), bp.inputs["Height"])
    n.l(bp.outputs[0], b.inputs["Normal"])
    n.l(b.outputs[0], n.n("OutputMaterial").inputs[0])
    M[nom] = n.m
    return n.m


def nuit_etoilee(nom, sombre, clair, k=1.0, ech=.16, etoile=(.85, .93, 1), taille_=.16):
    """Etoffe de ciel : nebuleuse et points d'etoiles qui luisent."""
    n = Nodes(nom)
    c = n.mix(n.ramp(n.noise(.045, 5), .42, .66), sombre, clair)
    s = 0
    for e, t, sd in ((ech, taille_, 0.0), (ech * 2.1, taille_ * .9, 5.0)):
        mp = n.n("Mapping")
        n.l(n.n("TexCoord").outputs["Object"], mp.inputs[0])
        mp.inputs["Scale"].default_value = (e,) * 3
        mp.inputs["Location"].default_value = (sd, sd * .6, sd * 1.7)
        vo = n.n("TexVoronoi", feature="F1")
        n.l(mp.outputs[0], vo.inputs["Vector"])
        vo.inputs["Scale"].default_value = 1.0
        sp = n.n("SeparateColor")
        n.l(vo.outputs["Color"], sp.inputs[0])
        q = n.math("MULTIPLY", n.ramp(vo.outputs["Distance"], t, t * .35), n.ramp(sp.outputs[0], .45, .60))
        s = q if isinstance(s, int) else n.math("MAXIMUM", s, q)
    ao = n.n("AmbientOcclusion", samples=12)
    ao.inputs["Distance"].default_value = 14
    c = n.mix(n.ramp(ao.outputs["AO"], .2, .95, .85, 0, False), c, tuple(COL(sombre) * .3))
    b = n.n("BsdfPrincipled")
    n.val(b.inputs["Base Color"], c)
    b.inputs["Roughness"].default_value = .55
    b.inputs["Sheen Weight"].default_value = .4
    n.val(b.inputs["Emission Color"], n.mix(s, c, etoile))
    n.val(b.inputs["Emission Strength"], n.math("ADD", .10 * k, n.math("MULTIPLY", s, 3.0 * k)))
    n.l(b.outputs[0], n.n("OutputMaterial").inputs[0])
    M[nom] = n.m
    return n.m


# ================================================================== Bibliotheque : formes
def lx(ch, A, B_, E, mat, n=50, creux=True, dents=(), y=0.0, vagues=0.0):
    """lame() posee face a nous : chemin (x, z), A = largeur a droite du sens de marche, B_ = a gauche."""
    L, P, N, a, b = lame(ch, A, B_, E, mat, n, creux, dents, vagues)
    place(L, (0, y, 0), (0, 0, -90))
    return L, P, N, a, b


def en3(Q, y=0.0):
    Q = np.asarray(Q, float)
    return np.stack([Q[:, 0], np.zeros(len(Q)) + y, Q[:, 1]], 1)


def filx(P, N, a, r, mat, n0=.03, n1=.99, y=0.0, k=1.0, fin=.25):
    """Filet le long d'un tranchant."""
    i, j_ = int(n0 * len(P)), int(n1 * len(P))
    Q = P[i:j_] + N[i:j_] * a[i:j_, None] * k
    return tu(en3(Q, y), np.linspace(r, r * fin, len(Q)), 7, mat)


def tube_(P, r, mat, seg=12, n=None, bosse=0.0, e=3.0, seed=0):
    o = tu(P, r, seg, mat, n or 8 * len(P))
    return bosse_(o, bosse, e, seed) if bosse else o


def tour_(prof, mat, seg=48, lisse=True, axe="z", c=(0, 0, 0), bosse=0.0, cap=True, e=4.0):
    """Piece tournee ; axe : z, y (le haut du profil vient vers nous) ou x."""
    o = lathe(prof, seg, M[mat], smooth=lisse, cap=cap)
    if bosse:
        bosse_(o, bosse, e, len(prof))
    return place(o, c, {"z": (0, 0, 0), "y": (90, 0, 0), "x": (0, 90, 0)}[axe])


def perle(c, r, mat, sub=3):
    return H.blob(tuple(c), r, mat, sub=sub)


def taillee(r, h, mat, seg=8, c=(0, 0, 0), sertie="or_", y=1.0, table=.55, tourne=0.0):
    """Pierre taillee de face dans son chaton."""
    o = [place(lathe([(.01, -h * .4), (r, 0), (r * .92, h * .35), (r * table, h), (.01, h * 1.06)], seg, M[mat], smooth=False), c, (90, tourne, 0))]
    if sertie:
        o.append(place(lathe([(r * .98, -h * .3), (r * 1.28, 0), (r * 1.22, h * .42), (r * 1.02, h * .52), (r * .9, h * .2)], max(28, seg), M[sertie], cap=False), c, (90, 0, 0)))
    return o


def roue(R, nd, ep, mat, trou=.30, bras=0, creux=.20, pas=.42, faces=9000, ouvre=(.42, .68)):
    """Engrenage dans le plan XZ, epaisseur 2 ep."""
    v = Vol((-R - 2, -ep - 2, -R - 2), (R + 2, ep + 2, R + 2), pas)
    q, an = np.hypot(v.X, v.Z), np.arctan2(v.Z, v.X)
    w = np.abs(((an * nd / (2 * PI)) % 1) - .5) * 2
    d = (q - R * (1 - creux * (1 - sstep(.36, .62, w)))) * .8
    if trou:
        d = np.maximum(d, R * trou - q)
    if bras:
        rm, dr = R * sum(ouvre) / 2, R * (ouvre[1] - ouvre[0]) / 2
        d = np.maximum(d, -np.maximum(np.abs(q - rm) - dr, R * .085 - np.abs(np.sin(an * bras / 2)) * q * 2 / bras))
    e = np.minimum(ep, ep * .5 + np.maximum(-d, 0) * .8)
    D = np.maximum(d, np.abs(v.Y) - e) + bruit_v(v, 4, .22, 3)
    return v.mesh(D.astype(np.float32), M[mat], faces)


def anneau3(c, u, w, r, e, mat, n=72, seg=10, plat=1.0, a0=0.0, a1=360.0):
    """Anneau (ou arc) dans le plan (u, w)."""
    a = np.radians(np.linspace(a0, a1, n))
    P = np.asarray(c, float) + np.outer(np.cos(a) * r, u) + np.outer(np.sin(a) * r, w)
    return tu(P, np.full(n, e), seg, mat)


def ruban(P, U, w, mat, trim=None, n=60, m=9, ep=.6, onde=0.0, creuse=0.0):
    """Bande d'etoffe : axe P, direction de la largeur U (une ou plusieurs)."""
    Q = spline(np.asarray(P, float), n)
    U = np.asarray(U, float)
    U = np.repeat(U[None], n, 0) if U.ndim == 1 else spline(U, n) if len(U) > 2 else U[0] + (U[1] - U[0]) * np.linspace(0, 1, n)[:, None]
    U = U / np.linalg.norm(U, axis=1)[:, None]
    W = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(w)), w)
    T_ = np.gradient(Q, axis=0)
    N = np.cross(T_, U)
    N /= np.linalg.norm(N, axis=1)[:, None] + 1e-6
    s = np.linspace(-1, 1, m)
    G = Q[:, None] + U[:, None] * (s[None, :, None] * W[:, None, None]) + N[:, None] * (creuse * (s ** 2)[None, :] * W[:, None] + onde * np.sin(np.linspace(0, 9, n)[:, None] + s[None] * 1.5))[..., None]
    return cloth(G, mat, trim, (0, 1, 0) if trim else (0, 0, 0), thick=ep)


def plume_(a, d, l, w, c0=(.30, .30, .34), c1=(.9, .92, .95), y=0.0, lueur=.10, courbe=.08, mat="plume", raies=None, ep=.6, n=44, sens=1):
    """Plume couchee dans le plan XZ : pied a, direction d (degres). raies = (couleur, nombre) : bandes en travers. mat autre que nacre : pas de couleur."""
    e = math.radians(d)
    a, u, v = np.asarray(a, float), np.array((math.cos(e), math.sin(e))), np.array((-math.sin(e), math.cos(e))) * sens
    f, *_ = lame([tuple(a), tuple(a + u * l * .35 - v * l * courbe * .6), tuple(a + u * l * .72 - v * l * courbe * .5), tuple(a + u * l + v * l * courbe)], [w * .3, w * .9, w, w * .8, .1], [w * .3, w * .8, w * .9, w * .6, .1], [ep, ep * 1.1, ep * .7, .1], mat, n, False)
    if c0 is not None:
        V = getV(f)[:, 1:] - a
        t, s = np.clip(V @ u / l, 0, 1), V @ v / w
        s = s + courbe * l / w * (.9 * np.sin(np.clip(t, 0, 1) * PI) - .9 * t ** 3) * .6
        c = COL(c0) + (COL(c1) - COL(c0)) * sstep(.02, .80, t)[:, None]
        if raies:
            q = np.sin((t * raies[1] + .35 * np.abs(s) + .12 * np.sin(s * 5 + t * 9)) * 2 * PI)
            c = c + (COL(raies[0]) - c) * sstep(.05, .45, q)[:, None]
        c = c * (1 - .45 * np.exp(-(s / .13) ** 2) - .28 * (np.sin((t * l - np.abs(s) * w * 1.1) * 2.1) > .55) - .30 * sstep(.6, 1.0, np.abs(s)))[:, None]
        set_col(f, "peint", np.concatenate([np.clip(c, 0, 1), (.03 + lueur * t)[:, None]], 1).astype(np.float32))
    return place(f, (0, y, 0), (0, 0, -90))


def aile_(a, angles, L_, w, y=0.0, pas=(0, 0), dy=.35, **kw):
    """Rangee de plumes en eventail : angles (debut, fin), longueurs, nombre deduit de L_."""
    n = len(L_)
    o = []
    for k in range(n):
        t = k / max(1, n - 1)
        o.append(plume_(np.asarray(a, float) + np.asarray(pas, float) * k, angles[0] + (angles[1] - angles[0]) * t, L_[k], w, y=y + dy * k, **kw))
    return o


def feuille_(a, d, l, w, y=0.0, c0=(.02, .16, .03), c1=(.25, .85, .18), lueur=.35, creux=.25, mat="feuille", n=26, m=15, sort=0.0):
    """Feuille nervuree, bombee ; pied a (x, z), direction d (degres) ; sort : la pointe vient vers nous."""
    e = math.radians(d)
    u, v = np.array((math.cos(e), math.sin(e))), np.array((-math.sin(e), math.cos(e)))
    t, s = np.meshgrid(np.linspace(0, 1, n), np.linspace(-1, 1, m), indexing="ij")
    W = w * np.sin(PI * np.clip(t, .02, 1) ** .78) ** .85 * (1 + .05 * np.sin(t * 34)) + .05
    x = np.asarray(a, float)[None, None] + u * (t * l)[..., None] + v * (s * W)[..., None]
    prof = y - creux * w * (1 - np.abs(s) ** 1.4) * np.sin(PI * t) + .25 * w * np.abs(s) * 0 - sort * l * t ** 1.5 + .10 * w * np.sin(np.abs(s) * 6 - t * 26) * np.abs(s)
    G = np.stack([x[..., 0], prof, x[..., 1]], -1)
    q = cloth(G, mat, None, thick=.45)
    V = getV(q)
    P = np.stack([V[:, 0], V[:, 2]], 1) - np.asarray(a, float)
    t_, s_ = np.clip(P @ u / l, 0, 1), P @ v / np.maximum(w * np.sin(PI * np.clip(P @ u / l, .02, .999) ** .78) ** .85, .3)
    nerv = np.exp(-(s_ / .07) ** 2) + .75 * np.exp(-((np.abs(((t_ * 7 - np.abs(s_) * 1.6) % 1) - .5)) / .09) ** 2) * (np.abs(s_) < .92)
    c = COL(c0) + (COL(c1) - COL(c0)) * np.clip(.25 + .75 * t_ - .25 * np.abs(s_) ** 3, 0, 1)[:, None]
    c = c + (COL(c1) * .35 + .65 * np.array((.85, 1, .6)) - c) * np.clip(nerv, 0, 1)[:, None] * .65
    set_col(q, "peint", np.concatenate([np.clip(c, 0, 1), np.clip(lueur * (.4 + nerv + .5 * t_), 0, 2)[:, None]], 1).astype(np.float32))
    return q


def mailles(v, D, P, d=(0, -1, 0), R=2.15, r=.58, mat="anneau", garde=None, incl=.42):
    """Anneaux de haubert poses sur la surface D : P points de depart, d direction vers l'exterieur."""
    gr = np.gradient(D, v.h)
    d = np.asarray(d, float)
    c = v.onto(D, np.asarray(P, np.float32), tuple(d), 0, 45)
    k = np.abs(v.at(D, c)) < .6
    n = np.stack([v.at(q, c) for q in gr], 1)
    n /= np.linalg.norm(n, axis=1)[:, None] + 1e-6
    k &= (n @ d) > .18
    if garde is not None:
        k &= garde(c)
    sg = np.where(np.arange(len(c)) % 2, 1, -1)
    c, n, sg = c[k], n[k], np.where(np.round(np.asarray(P)[k][:, 2] / (R * 1.4)).astype(int) % 2, 1, -1)[:, None] * incl
    A, Bt = 14, 6
    al, be = np.meshgrid(np.arange(A) * 2 * PI / A, np.arange(Bt) * 2 * PI / Bt, indexing="ij")
    tor = np.stack([(R + r * np.cos(be)) * np.cos(al), (R + r * np.cos(be)) * np.sin(al), r * np.sin(be)], -1).reshape(-1, 3)
    e = np.cross((0, 0, 1.), n)
    e /= np.linalg.norm(e, axis=1)[:, None] + 1e-6
    n2 = n + np.cross(n, e) * sg
    n2 /= np.linalg.norm(n2, axis=1)[:, None]
    f2 = np.cross(n2, e)
    V = c[:, None] + n[:, None] * .5 + e[:, None] * tor[None, :, :1] + f2[:, None] * tor[None, :, 1:2] + n2[:, None] * tor[None, :, 2:]
    q = np.array([(i * Bt + j_, ((i + 1) % A) * Bt + j_, ((i + 1) % A) * Bt + (j_ + 1) % Bt, i * Bt + (j_ + 1) % Bt) for i in range(A) for j_ in range(Bt)])
    return mesh("anneaux", V.reshape(-1, 3), (q[None] + (np.arange(len(c)) * A * Bt)[:, None, None]).reshape(-1, 4), M[mat])


def goutte(c, r, l, mat, a=(0, 0, 0)):
    """Goutte, pointe vers +Z."""
    p = [(.01, -r), (r * .55, -r * .82), (r * .92, -r * .35), (r, 0), (r * .82, r * .55), (r * .45, l * .45), (r * .16, l * .78), (.01, l)]
    q = spline([(a_, b, 0) for a_, b in p], 26)[:, :2]
    return place(lathe([(max(.01, a_), b) for a_, b in q], 24, M[mat]), c, a)


# ================================================================== Bibliotheque : peinture
def fond_rare(T, c, seed=0, foyer=(0, 0), k=1.0, genre="rayons", c2=None, ray=.8, r=.85):
    """Fond des objets majeurs : foyer vif, rayons, seconde teinte dans les coins, poussiere de lumiere."""
    c = COL(c) / max(c)
    g = c.mean()
    m = g + (c - g) * .92
    b = m if c2 is None else COL(c2) / max(c2)
    fond(T, tuple(b * .014 + .003), tuple(b * .085 + .006), tuple(m * .50 * k), foyer, 1.05, r, seed, genre, 1.2, brosse=6)
    if ray:
        rayons(T, foyer, tuple(m * 1.25), ray, seed + 3, 5, 1.15)
    T.C *= (1 - .45 * sstep(.0, -1.1, Y))[..., None]


def poussiere(T, n, c, seed=0, zone=1.0, r=(.005, .013), k=1.0):
    g = np.random.default_rng(seed)
    for _ in range(n):
        halo(T, g.uniform(-zone, zone, 2), g.uniform(*r), tuple(COL(c) * 2.4 / max(c)), g.uniform(.35, 1.1) * k, 1.4)


def sol_ombre(T, y=-.70, w=.8, h=.13, k=.7, x=0.0):
    T.assombrit(np.exp(-((X - x) / w) ** 2 - ((Y - y) / h) ** 2) * k)


def echo(T, im, dx, dy, c, op=.4, k=1.0, fl=2, bord=1.0):
    """Reflet fantome du sujet : silhouette de couleur, lisere clair."""
    A = transforme(im, k, dx, dy)
    a = flou(A.a, fl)
    T.couvre(COL(c) * (.35 + .65 * np.clip(A.C.mean(2), 0, 1.2))[..., None], a * op)
    T.ajoute(np.clip(a - flou(decale(a, 4, 4), 3), 0, 1) * op * bord, tuple(COL(c) * 2.2))
    return A


def eclat(T, p, r=.05, c=(2.4, 2.4, 2.8), k=1.0, bras=.20, a=20):
    """Point de lumiere en etoile sur une pointe ou une arete."""
    halo(T, p, r, c, k, 1.15)
    for q, l in ((a, 1.0), (a + 90, .62)):
        q = math.radians(q)
        u = np.array((math.cos(q), math.sin(q))) * bras * l
        I, t, _ = trait([np.asarray(p) - u, np.asarray(p), np.asarray(p) + u], [.001, r * .22, .001], 10)
        T.ajoute(np.clip(I, 0, 1) ** 1.3 * k * .9, c)


def souffle(T, P, w, c, k=.8, seed=0, strie=6.0, puissance=1.3):
    """Ruban d'energie strie qui suit une courbe de la toile."""
    I, t, s = trait(P, w, 30)
    st = np.clip(.45 + bruit(s * strie * .6, t * 5, 4, seed) * 1.5, 0, 1)
    J = np.clip(I, 0, 1) ** .7 * st
    T.ajoute(rampe(np.clip(J, 0, 1), teinte(c)) * (np.clip(J, 0, 1) ** puissance)[..., None] * k)
    return I


def crane_or(mat, s=1.0):
    return crane_hd(mat, s, .4)


# ================================================================== 83 a 89
def i83():
    """Fronde d'eclaireur : fourche de bois gainee de cuir, la pierre bleue file."""
    base()
    metaux()
    bois_("bois", (.190, .100, .046))
    cuir("leather", (.150, .050, .026))
    cuir("poche", (.260, .120, .058), hi=2.0)
    gemme("pierre", (.004, .05, .26), (.04, .42, 1), (.72, .95, 1), 2.0, .08, .07, .6)
    v = Vol((-36, -12, -56), (36, 12, 44), .5)
    g = v.new()
    g.add(limb([(1, 0, -50), (-1.5, 0, -28), (0, 0, -6)], [6.8, 5.6, 7.2]))
    for s in (1, -1):
        g.add(limb([(0, 0, -8), (s * 12, 0, 1), (s * 21.5, 0, 14), (s * 21, 0, 34 + s * 1.5)], [6.8, 5.8, 5.0, 4.2]), 4)
    g.add(ell((-7, -3, -19), (3.4, 3.0, 4.0)), 2.5)          # noeuds du bois
    g.add(ell((17, -3, 6), (3.0, 2.6, 3.4)), 2.5)
    an = np.arctan2(v.Y, v.X - np.sign(v.X) * np.interp(v.Z, [-6, 14, 40], [0, 21, 21]))
    D = g.D + .55 * np.abs(np.sin(an * 3.5 + v.Z * .08)) + bruit_v(v, 6, .7, 3)
    o = [v.mesh(D.astype(np.float32), M["bois"], 16000)]
    o.append(place(manche(-46, -17, 6.6, "leather", 110, .72, .15), (-.6, 0, 0)))
    for z in (-47, -16):
        o.append(bague(z, 7.6, 1.7, "laiton"))
    for s in (1, -1):                                        # ligatures et lanieres
        for q in np.linspace(23, 31, 5):
            a = np.linspace(0, 2 * PI, 25)
            o.append(tu(np.stack([s * 21.2 + np.cos(a) * 5.3, np.sin(a) * 5.3, q + a * .28], 1), .85, 7, "poche"))
        o.append(ruban([(s * 21.2, -5, 27), (s * 20, -7, 40), (s * 11, -8, 54), (s * 6, -6, 61)], (.2, 0, 1), [2.0, 1.8, 2.0, 2.4], "poche", ep=1.1))
    th, ph = np.meshgrid(np.linspace(-1.35, 1.35, 22), np.linspace(-.9, .9, 14), indexing="ij")
    G = np.stack([np.sin(th) * 11.5, -6 - np.sin(ph) * 7.5 * np.cos(th * .5), 67 - np.cos(th) * np.cos(ph) * 10.5], -1)
    o.append(cloth(G, "poche", None, thick=1.5))
    p = rock(21, (23, 21, 22), 18, 4, .62, .92, .01, .0, M["pierre"])
    p.data.polygons.foreach_set("use_smooth", [False] * len(p.data.polygons))
    place(p, (2, -4, 87))
    TR = (((0, 0, -22), (0, 0, 0), .82), ((0, 0, 0), (-6, 0, -16), 1), ((-2, 0, -2), (0, 40, 0), 1))
    tr(o + [p], *TR)
    point(place_pts(np.array([(2., -10, 76)]), *TR)[0], (.12, .45, 1), 26, 5)
    vue(53, 30)
    lumiere((1, .94, .84), 3.4, (.22, .55, 1), 8, (.45, .75, 1), 7, (.12, .125, .13))
    im, ip = photo(o), photo([p])
    T = Toile()
    fond_objet(T, (.30, .62, .60), 83, 1.35, (.2, .2))
    c, q = pt((2, -4, 87), *TR), pt((0, -5, 66), *TR)
    BLEU = teinte((.16, .55, 1))
    halo(T, c, .50, (.06, .35, 1.1), .6, 1.5)
    u = (c - q) / np.linalg.norm(c - q)
    sujet(T, im, (.8, 1.4, 1.9), (.7, 1.5, 2.4), 1.5, .8, 1.15)
    feu(T, langues(c + u * .02, math.degrees(math.atan2(-u[1], -u[0])), 9, .52, .085, .16, 5, .10, .05), BLEU, 4, .045, .85, 2.6, .6, .4, .85)
    sujet(T, ip, (.6, 1.5, 2.8), (1.0, 1.9, 2.8), 1.35, .3, 1.0)
    halo(T, c + (-.03, .04), .06, (1.6, 2.2, 3.0), .8, 1.2)
    etincelles(T, 26, c, .8, (.3, .65, 1), 5, math.degrees(math.atan2(-u[1], -u[0])), .5, .005, .05, 1.9)
    fini(T, "I83")


def i84():
    """Sceau d'acier : medaillon frappe d'une lame, clous en couronne, ruban rouge."""
    base(etoffe=((.330, .012, .022), dict(cloth=1, lo=.26, hi=2.2)))
    metaux()
    acier("disque", (.130, .140, .175), .34, .28, 2.4, bump=.5, ao=8)
    o = [tour_([(.01, -4), (33, -4), (37, -2.4), (38, 0), (37, 3.4), (34.5, 5.4), (31.5, 5.2), (29.6, 2.8), (28.6, 1.2), (27, .8), (.01, 1.4)], "disque", 96, True, "y", bosse=.55, e=5)]
    o.append(anneau3((0, -5.6, 0), (1, 0, 0), (0, 0, 1), 30.8, .9, "vif_", 97))
    for i in range(40):                                      # corde gravee
        a = i * 2 * PI / 40
        c, s = math.cos(a), math.sin(a)
        o.append(tu([(c * 25.0, -1.4, s * 25.0), (c * 27.4 - s * 1.6, -2.0, s * 27.4 + c * 1.6)], [.75, .95], 6, "vif_"))
    for i in range(12):                                      # clous : tetes pyramidales, quatre pointes debordent
        a = i * PI / 6 + PI / 12
        c, s = math.cos(a), math.sin(a)
        o.append(place(lathe([(3.4, -1), (3.6, .6), (.01, 5.0)], 4, M["vif_"], smooth=False), (c * 34.2, -4.4, s * 34.2), (90, -math.degrees(a), 0)))
    for i in range(4):
        a = i * PI / 2
        o.append(place(lathe([(.01, -2), (4.8, 0), (3.6, 3), (.01, 13)], 4, M["acier_"], smooth=False), (math.cos(a) * 36.5, 0, math.sin(a) * 36.5), (0, 90 - math.degrees(a), 0)))
    L, P, N, a, b = lx([(0, 10), (0, -6), (0, -24)], [5.4, 5.0, 4.2, .1], [5.4, 5.0, 4.2, .1], [3.8, 3.4, 2.4, .1], "vif_", 40, True, ((.35, 1, .16, .03), (.62, -1, .2, .03)), -2.0)
    o.append(L)
    v = Vol((-16, -8, 4), (16, 3, 30), .35)
    g = v.new()
    g.add(limb([(-13, -2, 14.5), (-6, -2.6, 11.5), (0, -3, 11), (6, -2.6, 11.5), (13, -2, 14.5)], [2.6, 1.9, 2.8, 1.9, 2.6], 24))
    g.add(limb([(0, -2.6, 12), (0, -2.6, 21)], [1.9, 1.7]), .8)
    g.add(ell((0, -2.8, 23.4), (3.2, 2.8, 3.2)), .6)
    o.append(v.mesh(g.D, M["vif_"], 7000))
    r = [ruban([(-4, 5, 30), (-12, 6, 6), (-15, 7, -26), (-24, 5, -50)], [(1, 0, .1), (1, .2, .3)], [8, 8.5, 9, 9], "etoffe", None, 60, 11, .8, .9), ruban([(5, 6, 30), (13, 7, 4), (13, 8, -24), (17, 6, -54)], [(1, 0, -.1), (1, .2, -.3)], [8, 8.5, 9, 8], "etoffe", None, 60, 11, .8, .9)]
    tr(o, ((0, 0, 8), (0, 0, 0), .94))
    tr(r, ((0, 0, 4), (0, 0, 0), .94))
    tr(o + r, ((1, 0, 2), (4, 13, -24), 1))
    vue(51, 30, 2)
    lumiere((1, .96, .90), 3.8, (.55, .72, 1), 8, (1, .60, .45), 6, (.12, .13, .165))
    im = photo(r + o, 72)
    T = Toile()
    fond_objet(T, (.52, .60, .78), 84, 1.45)
    sujet(T, im, (1.0, 1.4, 2.2), (1.9, 1.0, .8), 1.5, .85, 1.15)
    eclat(T, pt((-24, -6, 26), ((0, 0, 8), (0, 0, 0), .94), ((1, 0, 2), (4, 13, -24), 1)), .04, k=.7, bras=.12)
    fini(T, "I84")


def i85():
    """Foreuse de Grom : foret spirale de mineur qui mord la roche."""
    base()
    metaux()
    roche("roc", (.150, .115, .085))
    acier("foret", (.235, .240, .265), .30, .26, 2.2, edge=2.4, streak=(.4, 1, 1), bump=.4)
    bois_("bois", (.150, .075, .034))
    cuir("leather", (.120, .048, .022))
    v = Vol((-24, -24, -64), (24, 24, 3), .45)
    r, an = np.hypot(v.X, v.Y), np.arctan2(v.Y, v.X)
    R = np.interp(v.Z, [-62, -54, -30, 0, 3], [.1, 4.5, 12.5, 20.5, 20.5])
    s = .5 + .5 * np.cos(an * 2 - v.Z * .50)
    D = np.maximum((r - R * (.52 + .48 * sstep(.10, .52, s))) * .62, v.Z - 1) + bruit_v(v, 5, .35, 3)
    o = [v.mesh(D.astype(np.float32), M["foret"], 34000)]
    o.append(tour_([(14, -2), (22, -1), (23.5, 1.5), (22.5, 4), (19, 5.5), (18, 9), (19.5, 10.5), (19.5, 13), (15, 15), (.01, 15.5)], "laiton", 56, bosse=.35))
    k = roue(25.5, 16, 2.6, "laiton", .3)
    o.append(place(k, (0, 0, 7.4), (90, 0, 0)))
    o.append(tour_([(12, 14), (13.5, 16), (13.5, 31), (11.5, 33), (.01, 34)], "noir_", 40, bosse=.35))
    for i in range(10):
        a = i * PI / 5
        for z in (18.5, 28.5):
            o.append(perle((math.cos(a) * 13.5, math.sin(a) * 13.5, z), 1.5, "laiton", 2))
    v2 = Vol((-36, -9, 24), (36, 9, 48), .5)
    g = v2.new()
    g.add(limb([(-33, 0, 39), (0, 0, 40), (33, 0, 39)], [5.2, 4.8, 5.2], 12))
    g.add(limb([(0, 0, 30), (0, 0, 41)], [7.5, 6.6]), 3)
    o.append(v2.mesh((g.D + bruit_v(v2, 5, .7, 5)).astype(np.float32), M["bois"], 9000))
    for x in (-1, 1):
        q = manche(12, 28, 5.6, "leather", 60, .8, .15)
        o.append(place(q, (0, 0, 39.4), (0, x * 90, 0)))
        o.append(tour_([(4, -2), (6.8, -1.4), (6.8, 1.6), (4, 3.4), (.01, 4)], "laiton", 28, True, "z"))
        place(o[-1], (0, 0, 0), (0, x * 90, 0))
        place(o[-1], (x * 31.5, 0, 39.2))
    TR = (((0, 0, 8), (0, 0, 0), .88), ((0, 0, 0), (-10, 0, 0), 1), ((3, 0, 4), (0, 38, 0), 1))
    tr(o, *TR)
    e = place_pts(np.array([(0., 0, -58)]), *TR)[0]
    c = [place(rock(50 + i, (sz, sz * .8, sz * .8), 16, 5, .5, .92, .02, .05, M["roc"]), (e[0] + x, y, e[2] + z), tuple(np.random.default_rng(i).uniform(0, 360, 3))) for i, (x, y, z, sz) in enumerate(((-14, 6, -8, 30), (8, 8, -14, 28), (-6, -12, -16, 24), (24, 4, -17, 20), (-20, 8, 12, 18)))]
    c += cailloux(16, tuple(e + (3, 0, 5)), 34, 3.6, 5, "roc", ouv=220, d0=60, r0=.35)
    point(tuple(e + (0, -10, 3)), (1, .45, .10), 34, 4)
    vue(54, 30)
    lumiere((1, .95, .86), 3.6, (1, .66, .30), 7, (.62, .78, 1), 8, (.125, .12, .125))
    im, ir = photo(o, 64), photo(c)
    T = Toile()
    fond_objet(T, (.74, .54, .30), 85, 1.45, (-.2, -.1))
    p = proj([e])[0]
    fumee(T, np.exp(-((X - p[0] - .12) / .62) ** 2 - ((Y - p[1] - .06) / .34) ** 2) * .95, (.05, .034, .022), (.46, .34, .22), 7, 2.4, (-.5, .8), .85)
    sujet(T, im, (1.8, 1.2, .6), (1.0, 1.4, 2.1), 1.5, .8, 1.15)
    halo(T, p + (.03, .05), .24, (1.7, .55, .08), .8, 1.4)
    sujet(T, ir, (1.6, .95, .4), (.9, .9, 1.0), 1.35, .6, 1.1)
    fumee(T, np.exp(-((X - p[0] - .05) / .40) ** 2 - ((Y - p[1] + .10) / .12) ** 2) * .55, (.06, .040, .026), (.50, .37, .24), 11, 2.8, (-.5, .8), .55)
    etincelles(T, 44, p + (.02, .04), .75, FEU, 5, 60, .8, .0055, .06, 2.4)
    fini(T, "I85")


def i86():
    """Aileron de messager : petite aile de metal rouge sur une sangle."""
    base()
    metaux()
    mk("rouge", (.430, .020, .022), .28, .75, lo=.24, hi=2.0, edge=2.2, scale=.08, ao=7, bump=.25, cavity=.95, streak=(1, 1, .3))
    mk("rouge2", (.250, .010, .016), .32, .75, lo=.24, hi=2.2, edge=2.2, scale=.08, ao=7, bump=.25, cavity=.95)
    cuir("leather", (.115, .050, .026))
    o = []
    A = np.array((-20., -18.))
    for k in range(8):                                       # remiges
        t = k / 7
        d = 74 - 82 * t
        l = 66 - 20 * t - (k == 0) * 7
        o.append(plume_(A + (t * 5, 6 - t * 9), d, l, 6.2, None, None, 1.5 + k * .8, mat="rouge" if k % 2 else "rouge2", ep=1.1, courbe=.10))
        e = math.radians(d)                                  # rachis de laiton
        u, v_ = np.array((math.cos(e), math.sin(e))), np.array((-math.sin(e), math.cos(e)))
        a = A + (t * 5, 6 - t * 9)
        o.append(tu(en3([a, a + u * l * .35 - v_ * l * .055, a + u * l * .72 - v_ * l * .04, a + u * l * .94 + v_ * l * .08], .3 + k * .8), [1.0, .9, .6, .2], 7, "laiton", 24))
    for k in range(6):                                       # couvertures
        t = k / 5
        o.append(plume_(A + (t * 4, 5 - t * 7), 82 - 92 * t, 32 - 7 * t, 5.6, None, None, -2.5 + k * .5, mat="rouge2" if k % 2 else "rouge", ep=1.2, courbe=.10))
    v = Vol((-36, -13, -36), (12, 13, 40), .45)              # bord d'attaque et moyeu
    g = v.new()
    g.add(limb([(-22, -2, -18), (-22, -3, 4), (-16, -2, 22), (-8, 0, 36)], [6.4, 5.0, 3.8, .4], 30))
    g.add(limb([(-22, -2, -18), (-8, -3, -20), (6, -2, -20)], [5.6, 3.6, .4], 20), 3)
    o.append(v.mesh((g.D + bruit_v(v, 5, .5, 2)).astype(np.float32), M["laiton"], 9000))
    o.append(tour_([(.01, 0), (9.5, 0), (10.8, 1.6), (10, 4), (7.4, 5), (6.6, 3.6), (.01, 4.2)], "laiton", 40, True, "y", (-21, -5, -18), .3))
    o.append(perle((-21, -9.4, -18), (4.6, 2.6, 4.6), "rouge"))
    for i in range(6):
        a = i * PI / 3
        o.append(perle((-21 + math.cos(a) * 8.7, -9.4, -18 + math.sin(a) * 8.7), 1.1, "vif_", 2))
    a = np.linspace(-.35, 2 * PI - .35, 80)                  # la sangle : une boucle de cuir autour de la cheville
    ax = np.stack([-19 + np.cos(a) * 25, 8 + np.sin(a) * 15, -29 + np.cos(a) * 3.0], 1)
    s_ = ruban(ax, (.0, -.1, 1), [6.4] * 4, "leather", None, 110, 11, 2.0)
    o.append(s_)
    for q in (4.6, -4.6):
        o.append(tu(np.stack([-19 + np.cos(a) * 25.8, 8 + np.sin(a) * 15.8, -29 + np.cos(a) * 3.0 + q], 1), .5, 6, "laiton"))
    b = C5.boucle((0, 0, 0), 5.0, 7.2, "laiton", 0, 0, 1.3)
    o.append(place(b, (-2, -5.2, -28.6), (0, 0, 24)))
    TR = (((2, 0, 0), (0, 0, 0), .90), ((0, 0, 0), (2, 0, 14), 1), ((-1, 0, 0), (0, 4, 0), 1))
    tr(o, *TR)
    vue(50, 30, 6)
    lumiere((1, .95, .88), 3.8, (1, .40, .26), 7, (.55, .76, 1), 8, (.115, .125, .155))
    im = photo(o, 72)
    T = Toile()
    fond_objet(T, (.36, .50, .74), 86, 1.45)
    for y, l, x in ((.52, .55, -.95), (.18, .32, -.98), (-.10, .28, -.98)):
        q, t, _ = trait([(x, y), (x + l, y + .05)], [.002, .013], 8)
        T.ajoute(np.clip(q, 0, 1) * .7, (.8, .95, 1.3))
    sujet(T, im, (2.2, .9, .6), (1.0, 1.5, 2.4), 1.5, .85, 1.15)
    eclat(T, pt((8, -2, 44), *TR), .035, (2.8, 2.2, 2.2), .7, .12)
    fini(T, "I86")


def i87():
    """Brute de Cindrefer : masse a engrenages, events rougeoyants, jets de vapeur."""
    base(ember=((1.0, .34, .04), dict(glow=1, hi=2.2)))
    metaux()
    acier("fer", (.110, .112, .130), .40, .28, 2.5, bump=.5, ao=9)
    cuir("leather", (.130, .050, .024))
    o = []
    v = Vol((-32, -24, 8), (32, 24, 62), .5)
    r = np.hypot(v.X, v.Y)
    g = v.new()
    g.D = np.maximum(r - np.interp(v.Z, [12, 18, 34, 50, 56], [13, 19.5, 21, 19.5, 13]), np.maximum(12 - v.Z, v.Z - 56)).astype(np.float32)
    for i in range(6):                                       # ailettes massives
        a = math.radians(i * 60 + 30)
        g.add(box((math.cos(a) * 22, math.sin(a) * 22, 34), (6.5, 3.4, 17), 1.6, rot(0, 0, math.degrees(a))), 1.2)
    o.append(v.mesh((g.D + bruit_v(v, 5, .5, 4)).astype(np.float32), M["fer"], 26000))
    for z in (14, 53.5):
        o.append(tour_([(14, -2.6), (20.5, -2), (21.5, 0), (20.5, 2), (14, 2.6)], "laiton", 48, c=(0, 0, z), bosse=.3, cap=False))
    o.append(tour_([(.01, 0), (12, 0), (13, 2.4), (9, 4.2), (6, 9), (.01, 10)], "laiton", 40, c=(0, 0, 55.5), bosse=.3))
    o.append(place(lathe([(.01, -2), (9.5, 0), (9.5, 1.5), (.01, 2)], 36, M["ember"]), (0, -21.4, 34), (90, 0, 0)))
    o.append(place(roue(17.0, 12, 2.4, "laiton", .28, 6), (0, -23.5, 34)))
    o.append(place(roue(8.5, 8, 2.0, "cuivre", .3), (16.4, -21.5, 49), (0, 8, 14)))
    o.append(tour_([(.01, 0), (5.4, 0), (5.6, 2), (3.6, 4.4), (.01, 5)], "vif_", 6, False, "y", (0, -24.5, 34)))
    for s in (-1, 1):                                        # tuyaux d'echappement
        o.append(tu([(s * 15, 6, 44), (s * 24, 8, 50), (s * 26, 8, 62), (s * 26, 8, 68)], [3.6, 3.6, 3.6, 4.2], 16, "cuivre", 30))
        for z in (55, 66.5):
            o.append(place(bague(0, 4.6, 1.5, "laiton"), (s * 26, 8, z)))
    o.append(H.limb([(0, 0, 14), (0, .6, -20), (0, 0, -58)], [5.0, 4.4, 4.6], "fer", 18, 50, .4))
    o.append(manche(-54, -20, 5.0, "leather", 130, .72, .16))
    for z in (-56, -18, 2):
        o.append(bague(z, 6.4, 2.2, "laiton"))
    o.append(tu([(5, -3, 10), (8.5, -4, 0), (6.0, -5, -10), (3, -4.6, -17)], 1.5, 10, "cuivre", 30))
    o.append(tour_([(.01, -10), (4, -9), (6.8, -5), (6.8, -1), (4, 1)], "laiton", 8, False, c=(0, 0, -58)))
    TR = (((0, 0, -4), (0, 0, 12), .78), ((0, 0, 0), (4, 0, 0), 1), ((4, 0, -6), (0, -34, 0), 1))
    tr(o, *TR)
    point(place_pts(np.array([(0., -34, 34)]), *TR)[0], (1, .36, .06), 16, 4)
    vue(54, 30)
    lumiere((1, .94, .86), 3.8, (1, .42, .14), 7, (.60, .76, 1), 8, (.12, .115, .125))
    im = photo(o, 72)
    T = Toile()
    fond_objet(T, (.30, .46, .58), 87, 1.5, (-.25, .2))
    VAP = [(0, (.03, .03, .035)), (.3, (.16, .155, .16)), (.6, (.46, .45, .46)), (.85, (.95, .92, .90)), (1, (1.4, 1.35, 1.3))]
    for s, sd in ((-1, 3), (1, 8)):
        p = pt((s * 26, 8, 69), *TR)
        q = pt((s * 26, 8, 80), *TR)
        d = math.degrees(math.atan2(*(q - p)[::-1]))
        m = np.zeros((S, S), np.float32)
        for l in langues(p, d + 6, 6, .70, .17, .24, sd, .25, .02):
            m = np.maximum(m, np.clip(trait(*l, 16)[0], 0, 1) ** .5)
        fumee(T, m * 1.0, (.10, .085, .080), (1.05, .96, .88), sd, 3.4, (-.6, .8), .92)
    sujet(T, im, (2.0, 1.0, .4), (1.0, 1.4, 2.0), 1.5, .8, 1.15)
    c = pt((0, -26, 34), *TR)
    halo(T, c, .26, (1.8, .55, .08), .55, 1.4)
    etincelles(T, 22, c, .8, FEU, 5, 100, .9, .005, .04, 2.0)
    fini(T, "I87")


def i88():
    """Masque hante : bois blanc fendu, orbites violettes qui fument."""
    base(spectre_=((.62, .10, 1.0), dict(glow=1, hi=1.9)), noir=((.012, .006, .020), dict(rough=.95, edge=.2)))
    mk("blanc", (.400, .360, .315), .58, lo=.22, hi=1.75, edge=1.7, streak=(1, 1, .10), scale=.10, bump=1.1, bump_scale=.55, cavity=.98, ao=10, cav_col=(.045, .020, .060), genre="bois")
    mk("pourpre", (.190, .030, .260), .6, lo=.4, hi=1.9, edge=1.0, bump=.5)
    cuir("leather", (.080, .034, .060))
    v = Vol((-34, -30, -52), (34, 16, 50), .6)
    Xv, Yv, Zv = v.X, v.Y, v.Z
    a = np.abs(Xv)
    g = v.new()
    g.add(ell((0, 6, 12), (26, 22, 33)))
    g.add(ell((0, 3, -20), (16.5, 18, 28)), 10)
    g.add(mir(limb([(3, -16.5, 17), (13, -15.5, 21), (24, -5, 15)], [2.6, 3.8, 2.0])), 4)      # arcades tombantes
    g.add(limb([(0, -15, 18), (0, -19.5, 4), (0, -21, -8)], [2.4, 2.6, 3.4]), 3.5)
    g.add(mir(limb([(20, -7, -4), (14, -13, -14), (10, -13, -28)], [2.6, 3.0, 1.6])), 4)
    D = (g.D + bruit_v(v, 9, .8, 5) + .22 * np.sin(Xv * 2.6 + 3.2 * np.sin(Zv * .07)) * np.exp(-((Zv - 30) / 30) ** 2)).astype(np.float32)
    oe = (np.sqrt(((a - 11.0) / 8.2) ** 2 + ((Zv - 4.5 + (a - 11) * .42) / 6.8) ** 2) - 1) * 6.0
    oe = np.maximum(oe, (Zv - 13.5 + (a - 11) * .5) * .8)    # paupiere droite et triste
    bo = (np.sqrt((Xv / 5.6) ** 2 + ((Zv + 27) / 9.0) ** 2) - 1) * 5.0
    fe = np.abs(Xv - 7 - 2.2 * np.sin(Zv * .16) - bruit_v(v, 5, 2.0, 8)) - np.interp(Zv, [15, 30, 48], [.0, 1.0, 2.8])      # fente du front
    casse = (-Xv * .55 - Zv * .84) - 38.5 + bruit_v(v, 6, 7.0, 21, 4)
    R = np.maximum(np.maximum(np.maximum(-oe, -bo), np.where(Zv > 15, -fe, -9)), np.maximum(casse, Yv - 4))
    o = [v.mesh(plate(D, -3.4, 0, B(v, R), .8).astype(np.float32), M["blanc"], 60000)]
    o.append(v.mesh(plate(D, -7.5, -5.4, B(v, Yv - 2), .5).astype(np.float32), M["noir"], 9000))
    for s in (1, -1):                                        # peintures de guerre et liens
        for i, x in enumerate((8.0, 12.0, 16.0)):
            Q = v.onto(D, [(s * (x + .02 * (z + 6) ** 2 * .2), 0, z) for z in np.linspace(-6.5, -21 + abs(x - 12) * 1.3, 16)], (0, -1, 0), -.2, 45)
            o.append(tu(Q, np.interp(np.linspace(0, 1, 16), [0, .15, .8, 1], [.3, 1.25, .9, .1]), 7, "pourpre"))
        o.append(tour_([(.01, 0), (3.2, 0), (3.6, 1), (2.2, 1.8), (.01, 2)], "leather", 20, True, "x"))
        P = v.onto(D, [(0, -1, 10)], (s, 0, 0), .4, 45)[0]
        place(o[-1], tuple(P), (0, 0 if s > 0 else 180, 0))
        o.append(ruban([P + (s * 1, 0, 0), P + (s * 7, 3, -8), P + (s * 5, 5, -24), P + (s * 11, 3, -40)], (0, 1, .2), [1.6, 2.2, 2.2, 1.2], "leather", ep=.7))
    for q in ((0, 27), (-4.5, 33.5), (4.0, 34)):
        P = v.onto(D, [(q[0], 0, q[1])], (0, -1, 0), .1)[0]
        o.append(perle(P, (2.0, 1.0, 2.0) if q[0] else (2.6, 1.2, 3.2), "pourpre", 3))
    TR = (((0, 4, 1), (0, 0, 0), .98), ((0, 0, 0), (3, 0, 22), 1), ((0, 0, 0), (0, 11, 0), 1))
    tr(o, *TR)
    for x in (-11, 11):
        point(place_pts(np.array([(x, -9, 4)]), *TR)[0], (.55, .10, 1), 5, 3)
    vue(52, 32, 2)
    lumiere((1, .96, .90), 3.4, (.62, .24, 1), 7, (.75, .62, 1), 6, (.095, .085, .125))
    im = photo(o, 72)
    T = Toile()
    fond_objet(T, (.55, .22, 1), 88, 1.35)
    VIO = teinte((.62, .20, 1))
    fumee(T, sstep(.55, 1.0, np.hypot(X * .9, Y + .05) + .2 * bruit(X * 2, Y * 2, 3, 4)) * .8, (.010, .005, .022), (.18, .06, .34), 3, 2.0, (0, 1), .8)
    sujet(T, im, (1.3, .7, 2.6), (1.7, 1.4, 2.6), 1.3, .85, 1.25)
    for x in (-11, 11):
        p = pt((x, -12, 4), *TR)
        halo(T, p, .15, (.85, .14, 1.7), .9, 1.5)
        feu(T, langues(p + (0, -.02), 98 + x * -.6, 6, .52, .055, .16, 15 + x, .3, .03), VIO, 16 + x, .05, .85, 3.0, .6, .35, .80)
        halo(T, p, .045, (2.2, 1.5, 3.0), .9, 1.3)
    halo(T, pt((0, -12, -27), *TR), .07, (.7, .12, 1.5), .25, 1.5)
    etincelles(T, 20, (0, .3), .8, VIOLET, 5, 90, .8, .005, .03, 1.8)
    fini(T, "I88")


def i89():
    """Alternateur de Cindrefer : bobine de cuivre, arc bleu entre deux poles."""
    base()
    metaux()
    acier("fer", (.110, .115, .138), .38, .28, 2.5, bump=.45, ao=9)
    mk("porcelaine", (.340, .300, .240), .25, lo=.35, hi=1.7, edge=1.2, cavity=.95, bump=.1)
    o = []
    t = np.linspace(0, 1, 760)                               # enroulement serre, deux couches
    for R0, n, r in ((14.5, 11, 2.15),):
        a = t * n * 2 * PI
        o.append(tu(np.stack([-22 + 44 * t, np.cos(a) * R0, -20 + np.sin(a) * R0], 1), r, 9, "cuivre"))
    o.append(tour_([(13.2, -24), (13.2, 24)], "noir_", 40, True, "x", (0, 0, -20)))
    for s in (1, -1):
        o.append(place(roue(21.5, 14, 2.6, "laiton", .0, 0, .16), (s * 25, 0, -20), (0, 0, 90)))
        o.append(tour_([(.01, 0), (12, 0), (13, 2), (9, 3.4), (6, 6.5), (.01, 7)], "fer", 40, True, "x", (0, 0, 0), .3))
        place(o[-1], (0, 0, 0), (0, 0 if s > 0 else 180, 0))
        place(o[-1], (s * 27, 0, -20))
        for i in range(6):
            a = i * PI / 3 + .2
            o.append(perle((s * 28.2, math.cos(a) * 14.8, -20 + math.sin(a) * 14.8), 1.7, "vif_", 2))
        x = s * 24                                           # poles : isolateurs, puis bras et boule de cuivre
        o.append(tour_([(6.8, -4), (7.4, 0), (5.4, 1.5), (7.2, 3.5), (5.2, 5.2), (6.8, 7.4), (4.8, 9), (6.2, 11), (3.6, 13), (.01, 13)], "porcelaine", 36, c=(x, 0, 2)))
        o.append(tu([(x, 0, 13), (x, 0, 22), (x * .98, 0, 29), (x * .84, 0, 34)], [3.0, 2.8, 2.8, 3.0], 14, "laiton", 26))
        o.append(displace_(perle((x * .78, 0, 37), 8.0, "cuivre", 5), .35, 3, 4))
        o.append(anneau3((x * .78, 0, 37), (.35, 0, 1), (0, 1, 0), 8.2, 1.0, "laiton", 50))
        o.append(bague(16, 5.0, 1.6, "laiton"))
        place(o[-1], (x, 0, 0))
    v = Vol((-36, -20, -46), (36, 20, -30), .5)              # socle
    g = v.new()
    g.add(box((0, 0, -40), (32, 15, 3.2), 1.4))
    g.add(mir(box((23, 0, -36), (5, 12, 5), 1.6)), 1.5)
    o.append(v.mesh((g.D + bruit_v(v, 5, .5, 6)).astype(np.float32), M["fer"], 9000))
    o.append(tu([(27, -10, -10), (34, -14, -4), (32, -12, 8), (25, -6, 13)], 1.3, 9, "cuivre", 26))
    TR = (((0, 0, -1), (0, 0, -26), .93), ((0, 0, 0), (12, 0, 0), 1), ((0, 0, 0), (0, -8, 0), 1))
    tr(o, *TR)
    for x in (-10, 0, 10):
        point(place_pts(np.array([(x, -4, 40)]), *TR)[0], (.20, .50, 1), 14, 3)
    vue(52, 30)
    lumiere((1, .94, .86), 3.4, (1, .55, .24), 6, (.35, .65, 1), 8, (.105, .115, .15))
    im = photo(o, 72)
    T = Toile()
    fond_objet(T, (.24, .44, 1), 89, 1.5, (0, .45))
    p0, p1, m_ = pt((-13, 0, 38), *TR), pt((13, 0, 38), *TR), pt((0, 0, 44), *TR)
    halo(T, m_, .55, (.10, .38, 1.2), .75, 1.5)
    sujet(T, im, (1.9, 1.1, .5), (.8, 1.5, 2.7), 1.45, .8, 1.15)
    B1 = (.28, .62, 1)
    foudre(T, p0, p1, B1, .013, 5, 3, .16, .85, (.9, .97, 1))
    foudre(T, p0 + (0, .02), p1 + (0, .02), B1, .008, 11, 3, .30, .8, (.9, .97, 1))
    foudre(T, p0 + (.02, .06), p1 + (-.02, .06), B1, .006, 17, 4, .42, .7, (.9, .97, 1))
    for p in (p0, p1):
        halo(T, p, .10, (.8, 1.6, 3.0), .8, 1.3)
    etincelles(T, 30, m_, .8, B1, 4, None, .5, .005, .04, 1.9)
    fini(T, "I89")


# ================================================================== 90 a 96
def brillant(L, seg, mat):
    """Pierre a facettes : L = (rayon, z, decalage en demi-pas) ; decalages alternes = triangles francs."""
    V, F, base_ = [], [], []
    for r, z, d in L:
        base_.append(len(V))
        if r < .1:
            V.append((0, 0, z))
        else:
            V += [(math.cos((k + d) * 2 * PI / seg) * r, math.sin((k + d) * 2 * PI / seg) * r, z) for k in range(seg)]
    for i in range(len(L) - 1):
        (r0, _, d0), (r1, _, d1), a, b = L[i], L[i + 1], base_[i], base_[i + 1]
        for k in range(seg):
            q = (k + 1) % seg
            if r0 < .1:
                F.append((a, b + q, b + k))
            elif r1 < .1:
                F.append((a + k, a + q, b))
            elif d0 == d1:
                F.append((a + k, a + q, b + q, b + k))
            elif d1 > d0:
                F += [(a + k, a + q, b + k), (b + k, a + q, b + q)]
            else:
                F += [(a + k, b + q, b + k), (a + k, a + q, b + q)]
    if L[0][0] >= .1:
        F.append(tuple(range(seg))[::-1])
    if L[-1][0] >= .1:
        F.append(tuple(base_[-1] + k for k in range(seg)))
    o = mesh("brillant", V, F, M[mat], False)
    apply_mod(o, "BEVEL", width=max(r for r, _, _ in L) * .018, segments=1, limit_method="ANGLE")
    return o


def i90():
    """Joyau corrompu : grande gemme violette craquelee, un coin eclate, fumee noire."""
    base()
    gemme_fendue("joyau", (.040, .002, .10), (.36, .03, .85), (.88, .55, 1), (1, .50, .95), 1.35, .042, .040, 5.5, 2.0, .08)
    g = brillant([(0, -37, 0), (17, -17, .5), (32, 3, 0), (32.6, 6, 0), (26, 14, .5), (17, 19.5, 0)], 9, "joyau")
    apply_mod(g, "SUBSURF", subdivision_type="SIMPLE", levels=4, render_levels=4)
    P = getV(g)
    n = np.array((.80, -.30, .52))
    n /= np.linalg.norm(n)
    e = fbm(P / 9, 4, 5) * 5.0
    P = cut(P + n * e[:, None] * sstep(18, 24, P @ n)[:, None], n, 24.5, .3)                  # l'eclat manquant
    setV(g, P)
    o = [g]
    r = np.random.default_rng(5)
    for i, (x, y, z, s) in enumerate(((34, -12, 20, 11), (42, -8, 9, 6.5), (30, -14, 32, 6), (43, -6, 27, 4.5), (-38, -10, -20, 5.5), (-33, -12, 26, 4.5), (24, -10, -33, 5))):
        q = rock(60 + i, (s, s * .7, s * 1.1), 11, 3, .5, .85, .004, .0, M["joyau"])
        q.data.polygons.foreach_set("use_smooth", [False] * len(q.data.polygons))
        o.append(place(q, (x, y, z), tuple(r.uniform(0, 360, 3))))
    TR = (((0, 0, 6), (0, 0, 12), 1.30), ((0, 0, 0), (31, 0, 0), 1), ((-3, 0, 1), (0, -13, 0), 1))
    tr(o[:1], *TR)
    vue(51, 30)
    lumiere((1, .95, 1), 3.4, (.80, .22, 1), 8, (1, .50, .85), 7, (.09, .06, .14))
    im = photo(o, 80)
    T = Toile()
    fond_objet(T, (.86, .20, .95), 90, 2.0, (0, .05), .85)
    c = proj([getV(g).mean(0)])[0]
    halo(T, c, .80, (.62, .08, .85), .55, 1.6)

    SUIE = [(0, (.10, .030, .15)), (.22, (.060, .016, .095)), (.5, (.018, .005, .032)), (1, (.004, .001, .008))]

    def volute(P_, w, sd, op):                               # fumee noire : langues epaisses et volutes qui s'en detachent
        g_ = np.random.default_rng(sd)
        Q = spline(np.c_[np.asarray(P_, float), np.zeros(len(P_))], 30)[:, :2]
        L_ = [(P_, list(np.array(w) * .95))]
        for _ in range(5):
            i = int(g_.uniform(3, 24))
            d = Q[min(29, i + 3)] - Q[i]
            d = d / (np.linalg.norm(d) + 1e-6)
            n_ = np.array((-d[1], d[0])) * g_.choice((-1, 1))
            z = g_.uniform(.12, .26)
            L_.append(([Q[i], Q[i] + n_ * z * .5 + d * z * .3, Q[i] + n_ * z * .8 + d * z * .9, Q[i] + n_ * z * .45 + d * z * 1.4], [w[1] * .6, w[1] * .5, w[1] * .3, .003]))
        feu(T, L_, SUIE, sd, .11, 1, 2.2, .30, 0, op)
    volute([(-.05, .30), (.18, .62), (-.02, .86), (.22, 1.15)], [.22, .24, .20, .12], 3, .97)
    volute([(.42, .10), (.72, .32), (.66, .66), (.92, .95)], [.16, .20, .15, .06], 8, .95)
    volute([(-.40, .05), (-.78, .20), (-.70, .58), (-.98, .78)], [.15, .18, .14, .05], 12, .95)
    volute([(-.2, -.50), (-.62, -.62), (-.95, -.42)], [.16, .18, .05], 16, .92)
    sujet(T, im, (1.7, .6, 2.6), (2.4, .9, 2.2), 1.25, .75, 1.0)
    volute([(.10, -.95), (.20, -.62), (.52, -.44), (.74, -.60), (1.0, -.40)], [.10, .13, .12, .09, .04], 21, .90)
    volute([(-.62, -.30), (-.42, -.16), (-.46, .06)], [.04, .08, .02], 25, .80)
    halo(T, c + (-.10, .06), .20, (1.0, .22, 1.4), .45, 1.5)
    eclat(T, c + (-.30, .30), .045, (2.8, 2.0, 3.0), .9, .14)
    etincelles(T, 18, c, .95, (1, .35, .95), 5, None, .5, .005, .03, 1.8, .4)
    fini(T, "I90")


def i91():
    """Feu follet en cage : cage doree, petite flamme blanche aux yeux noirs."""
    base()
    metaux()
    dev, der = [], []

    def barre(P, r, mat, y):
        (dev if y < 0 else der).append(tu(P, r, 9, mat, 44))
    n = 10
    for i in range(n):
        a = (i + .5) * 2 * PI / n
        c, s = math.cos(a), math.sin(a)
        barre([(c * 23, s * 23, -31), (c * 24.5, s * 24.5, -16), (c * 24.5, s * 24.5, 4), (c * 22, s * 22, 18), (c * 13, s * 13, 30), (c * 3.5, s * 3.5, 36)], 1.25, "or_", s)
        (dev if s < 0 else der).append(perle((c * 24.4, s * 24.4, -6), 2.1, "or_", 2))
    for z, r, e in ((-27, 24, 1.5), (-6, 25.0, 1.1), (15, 23.4, 1.7)):
        for a0, L in ((0, der), (180, dev)):
            L.append(anneau3((0, 0, z), (1, 0, 0), (0, 1, 0), r, e, "or_", 60, 10, a0=a0, a1=a0 + 180))
    for i in range(6):                                       # festons sous le dome
        a = (i + .5) * PI / 6 + PI
        b = a + PI / 6
        p, q = np.array((math.cos(a) * 24, math.sin(a) * 24, 14)), np.array((math.cos(b) * 24, math.sin(b) * 24, 14))
        m = (p + q) / 2 * (1.03, 1.03, 1) + (0, 0, -6)
        dev.append(tu([p, (p + m) / 2 + (0, 0, -1), m, (q + m) / 2 + (0, 0, -1), q], .75, 7, "or_", 20))
    dev.append(tour_([(.01, -44), (17, -44), (26, -42.5), (28, -40), (26, -37.6), (24, -36.6), (25.5, -34.6), (25.5, -31.6), (22, -30.4), (.01, -30)], "or_", 72, bosse=.35))
    for i in range(16):
        a = i * PI / 8
        dev.append(perle((math.cos(a) * 27.6, math.sin(a) * 27.6, -40), 1.5, "or_", 2))
    dev.append(tour_([(7.5, 32), (8.8, 34), (6.4, 37), (3, 39), (4.6, 41.4), (4.6, 43), (2, 45), (.01, 46)], "or_", 36, bosse=.2))
    dev.append(anneau3((0, 0, 51.5), (1, .3, 0), (0, 0, 1), 6.2, 1.6, "or_", 40))
    ch = chaine([(0, 0, 55), (3, 0, 70), (10, 0, 90)], 3.6, 1.3, "or_", 2)
    dev += ch
    TR = (((0, 0, -4), (0, 0, 0), .93), ((0, 0, 0), (7, 9, 0), 1))
    tr(dev + der, *TR)
    point(place_pts(np.array([(0., 0, -8)]), *TR)[0], (.70, .92, 1), 46, 6)
    vue(52, 30)
    lumiere((1, .94, .82), 3.0, (.42, .80, 1), 7, (1, .74, .36), 6, (.085, .105, .13))
    ia, ib = photo(der, 64), photo(dev, 72)
    T = Toile()
    fond_objet(T, (.16, .46, .62), 91, 1.5)
    c = pt((0, 0, -9), *TR)
    halo(T, c, .72, (.12, .52, .80), .75, 1.6)
    rayons(T, c, (.30, .80, 1.1), .55, 3, 5, .95)
    sujet(T, ia, (.6, 1.4, 1.9), (1.5, 1.3, .9), .95, .4, 1.0)
    BL = [(0, (.006, .04, .08)), (.28, (.05, .32, .55)), (.55, (.45, 1.15, 1.45)), (.80, (1.5, 2.1, 2.3)), (1, (2.6, 2.8, 2.9))]
    halo(T, c, .30, (.3, .9, 1.4), .45, 1.6)
    feu(T, [([c + (0, -.22), c + (-.02, .02), c + (.05, .26), c + (-.05, .48)], [.19, .245, .15, .004]), ([c + (-.10, -.12), c + (-.18, .06), c + (-.14, .25)], [.10, .085, .004]), ([c + (.10, -.12), c + (.19, .04), c + (.20, .22)], [.10, .08, .004])], BL, 4, .035, 1.0, 2.6, .30, .6)
    for s in (-1, 1):                                        # deux yeux et une petite bouche
        e = np.hypot((X - c[0] - s * .085) / .040, (Y - c[1] - .005) / .062)
        T.couvre((.010, .045, .075), sstep(1.15, .85, e) * .98)
        halo(T, c + (s * .085 - .012, .032), .012, (2, 2.4, 2.6), .9, 1.5)
    e = np.hypot((X - c[0]) / .030, (Y - c[1] + .095) / .022)
    T.couvre((.010, .045, .075), sstep(1.15, .8, e))
    sujet(T, ib, (.9, 1.6, 2.0), (2.2, 1.5, .7), 1.35, .55, 1.1)
    halo(T, c, .34, (.25, .8, 1.1), .12, 1.5)
    etincelles(T, 24, c, .75, (.6, .9, 1), 6, 90, .9, .005, .03, 1.8, .4)
    fini(T, "I91")


def page(w, h, seed, mat="page", dech=3.2, courbe=(6, 4), dessin=0, n=150, m=190):
    """Page arrachee : bord gauche dechire, lignes d'ecriture illisibles, une figure bleue."""
    g = np.random.default_rng(seed)
    v = np.linspace(-1, 1, m)
    xl = -w + dech * (1.2 * bruit(v * 3, 0 * v, 4, seed) + .9 * np.abs(bruit(v * 11, 0 * v, 3, seed + 1))) * 1.6 + dech * .4
    hb = -h + 1.0 * bruit(v * 0 + 1, v * 4, 3, seed + 2)
    u = np.linspace(0, 1, n)
    U, V_ = np.meshgrid(u, v, indexing="ij")
    Xp = xl[None] + (w - xl[None]) * U
    Zp = V_ * h
    Yp = courbe[0] * (Xp / w) ** 2 * np.sign(courbe[0]) * .5 + courbe[1] * np.clip((Xp / w + Zp / h - .7), 0, 2) ** 2 * -2.2 + .5 * np.sin(Xp * .22 + seed) + .35 * np.sin(Zp * .3 + seed)
    o = cloth(np.stack([Xp, Yp, Zp], -1), mat, None, thick=.35)
    P = getV(o)
    x, z = P[:, 0], P[:, 2]
    lig = (z / h * 11.5) % 1
    mot = bruit(x * .42 + np.floor(z / h * 11.5) * 7.7, 0 * x, 2, seed + 5) > -.16
    enc = (np.abs(lig - .5 + .16 * np.sin(x * 3.1 + np.floor(z / h * 11.5))) < .19) & mot & (np.abs(x) < w * .74) & (np.abs(z) < h * .84)
    q = np.hypot(x - w * .10, z - h * .22)
    fig = q < h * .40
    enc = enc & ~fig if dessin else enc
    c = np.tile(COL((.62, .50, .32)), (len(P), 1)) * (1 + .22 * fbm(P / 9 + seed, 3, seed))[:, None]
    bd = np.minimum(np.minimum(w - x, h - np.abs(z)), x - np.interp(z / h, v, xl))
    c = c * (.45 + .55 * sstep(0, 4.5, bd + 1.5 * fbm(P / 4, 2, 3)))[:, None]
    c = np.where(enc[:, None], COL((.085, .045, .030)), c)
    lue = np.zeros(len(P))
    if dessin:
        a = np.arctan2(z - h * .22, x - w * .10)
        t = np.minimum.reduce([np.abs(q - h * .36), np.abs(q - h * .30) * 1.3, np.abs(q - h * .13)]) < .55
        t |= (np.abs(np.sin(a * 4)) * q < .7) & (q > h * .13) & (q < h * .30)
        t |= np.abs(q - h * .22 * (1 + .30 * np.cos(a * 8))) < .5
        c = np.where((t & fig)[:, None], COL((.05, .32, 1.0)), c)
        lue = np.where(t & fig, .9, 0)
    set_col(o, "peint", np.concatenate([np.clip(c, 0, 1), (.03 + lue)[:, None]], 1).astype(np.float32))
    return o


def i92():
    """Chapitre arrache : pages dechirees tenues par un sceau de cire bleue."""
    base(ruban_=((.020, .090, .360), dict(cloth=1, lo=.30, hi=2.2)))
    nacre("page", 1.4, .85)
    mk("cire_", (.022, .110, .520), .22, lo=.40, hi=2.2, edge=1.6, bump=.15, cavity=.95, ao=6, cool=0, genre=None)
    o = [place(page(27, 37, 7, courbe=(5, 3)), (6, 9, 1), (0, 19, 0)), place(page(27, 37, 4, courbe=(-4, 5)), (-7, 5, 1), (0, -14, 0)), place(page(28, 38, 11, courbe=(5, 4), dessin=1), (0, 0, 0), (0, 3, 0))]
    c = np.array((3.0, -5.5, -22.0))
    v = Vol((-18, -6, -18), (18, 4, 18), .4)                 # le sceau
    r, an = np.hypot(v.X, v.Z), np.arctan2(v.Z, v.X)
    bord = 14.2 + 1.5 * np.sin(an * 3 + 1) + .9 * np.sin(an * 7 + 2) + .5 * np.sin(an * 13)
    e = 2.6 + 1.3 * np.exp(-((r - bord + 2.6) / 1.7) ** 2) - 1.3 * sstep(10.8, 9.6, r)
    k = np.full_like(r, 9.)
    for i in range(4):                                       # etoile de compas et croissant : l'empreinte
        a = i * PI / 2 + .2
        u = v.X * math.cos(a) + v.Z * math.sin(a)
        w = np.abs(-v.X * math.sin(a) + v.Z * math.cos(a))
        k = np.minimum(k, np.maximum(w - 2.6 * (1 - u / 8.6), -u) * .8)
    k = np.minimum(k, np.maximum(np.abs(r - 8.4) - .55, -9))
    e = e + 1.7 * sstep(.5, -.7, k)
    D = np.maximum(r - bord, np.maximum(-v.Y - e, v.Y - 1.5) * .9) + bruit_v(v, 5, .5, 3)
    s = v.mesh(D.astype(np.float32), M["cire_"], 24000)
    R = [ruban([c + (-3, 1.5, 4), c + (-9, 1.0, -8), c + (-8, 2.0, -18), c + (-14, 0, -30)], [(1, 0, -.35), (1, .2, -.1)], [4.6, 5.0, 5.2, 5.2], "ruban_", None, 40, 9, .7, .5), ruban([c + (3, 1.5, 4), c + (9, .5, -8), c + (10, 2.0, -17), c + (18, 0, -28)], [(1, 0, .4), (1, .2, .2)], [4.6, 5.0, 5.2, 5.2], "ruban_", None, 40, 9, .7, .5)]
    R.append(ruban([(-27, -.5, -14), (-12, -3.8, -18), (3, -4.6, -21), (18, -3.8, -24.5), (31, -.5, -27)], (.2, 0, 1), [3.0] * 5, "ruban_", None, 50, 7, .6))
    o += R + [place(s, tuple(c), (0, 0, 0))]
    TR = (((0, 0, 3), (0, 0, 0), .98), ((0, 0, 0), (-4, 0, -13), 1), ((0, 0, 0), (0, 10, 0), 1))
    tr(o, *TR)
    vue(50, 30)
    lumiere((1, .94, .84), 3.0, (.30, .58, 1), 7, (.70, .82, 1), 7, (.115, .125, .17))
    im = photo(o, 72)
    T = Toile()
    fond_objet(T, (.18, .36, .95), 92, 1.6)
    sujet(T, im, (.8, 1.3, 2.4), (1.4, 1.4, 1.9), 1.35, .85, 1.25)
    p = pt((2.8, -2, 8.4), *TR)
    halo(T, p, .26, (.10, .45, 1.4), .45, 1.5)
    eclat(T, pt(tuple(c + (-5, -5, 7)), *TR), .032, (1.8, 2.3, 3.0), .8, .09)
    g = np.random.default_rng(3)
    for _ in range(9):                                       # miettes de papier
        q = g.uniform(-.95, .95, 2)
        d = np.hypot((X - q[0]) * math.cos(q[0] * 9) + (Y - q[1]) * math.sin(q[0] * 9), 2.2 * (-(X - q[0]) * math.sin(q[0] * 9) + (Y - q[1]) * math.cos(q[0] * 9))) / g.uniform(.014, .03)
        T.couvre((.60, .50, .34), sstep(1.1, .8, d) * (1 - im.a))
    fini(T, "I92")


def visage_spectre(mat, s=1.0, cri=False):
    """Visage noye : front haut, orbites creuses, bouche ouverte, cheveux qui flottent."""
    v = Vol((-34, -26, -40), (34, 22, 44), .7)
    g = v.new()
    g.add(ell((0, 4, 8), (17, 18, 20)))
    g.add(ell((0, 1, -10), (12, 13, 17)), 7)
    g.add(mir(limb([(3, -13, 10), (9, -12.5, 12.5), (15, -5, 9)], [2.0, 2.8, 1.8])), 3)
    g.add(limb([(0, -13, 9), (0, -16.5, 1), (0, -17.5, -3.5)], [1.7, 1.9, 2.6]), 2.5)
    g.add(mir(limb([(14, -5, -1), (9.5, -10.5, -6), (7, -10, -13)], [2.2, 2.6, 1.6])), 3.5)
    g.sub(mir(ell((7.2, -15, 4.0), (5.0, 7, 4.2), rot(0, -14, 0))), 2)
    g.sub(ell((0, -14, -15.5), (4.4, 8, 6.4)), 1.8)
    if cri:                                                  # machoire demesuree, gueule beante, joues creuses
        g.add(ell((0, 0, -22), (10, 11, 15)), 6)
        g.sub(ell((0, -13, -21), (6.4, 11, 11.5)), 1.6)
        g.sub(mir(ell((12.5, -9, -13), (4.2, 6, 8))), 3)
        g.sub(mir(ell((7.6, -14.5, 4.4), (6.2, 7.5, 5.2), rot(0, -24, 0))), 1.6)
    r = np.random.default_rng(4)
    for i in range(0 if cri else 17):                        # chevelure
        a = math.radians(-20 + i * 220 / 16)
        p = np.array((math.cos(a) * 14, 4, 12 + math.sin(a) * 15))
        d = np.array((math.cos(a), .3, math.sin(a) * .9 + .15))
        l = r.uniform(12, 20)
        w = np.array((-d[2], 0, d[0])) * r.choice((-1, 1)) * l * .35
        g.add(limb([tuple(p), tuple(p + d * l * .4 + w * .5), tuple(p + d * l * .8 - w * .2), tuple(p + d * l * 1.1 + w * .6)], [4.4, 3.2, 1.9, .3], 14), 3)
    return v.mesh((g.D + bruit_v(v, 7, .8, 5)).astype(np.float32), M[mat], 50000)


def i93():
    """Orbe d'oubli : sphere noire ou nage un visage vert, serres de fer."""
    base()
    metaux()
    gemme("nuit_v", (.000, .004, .003), (.001, .022, .014), (.01, .10, .055), .7, .03, .03, .5)
    gemme("noye", (.002, .050, .022), (.05, .60, .20), (.75, 1, .55), 1.3, .05, .5, .5)
    orbe = place(ico(6, M["nuit_v"]), (0, 0, 5), (0, 0, 0), 35)
    f = visage_spectre("noye")
    tr([f], ((0, -4, 6), (0, 0, 0), .92), ((0, 0, 0), (4, 0, 13), 1))
    F, der = [], [orbe]
    acier("fer", (.080, .084, .100), .36, .28, 2.8, edge=2.4, ao=9)
    for i in range(5):                                       # serres
        a = math.radians(-90 + i * 72 + 36)
        c, s = math.cos(a), math.sin(a)
        q = horn([(c * 8, s * 8, -41), (c * 25, s * 25, -37), (c * 37.5, s * 37.5, -20), (c * 38.5, s * 38.5, 0), (c * 33.5, s * 33.5, 15)], 5.2, .3, "fer", 34, 12)
        (F if s < .3 else der).append(q)
        k = perle((c * 36.5, s * 36.5, -22), 3.0, "laiton", 3)
        (F if s < .3 else der).append(k)
    F.append(tour_([(.01, -53), (15, -53), (18, -51), (16, -48), (11, -46), (12, -42), (16, -38.6), (12, -37), (.01, -37)], "fer", 44, bosse=.35))
    F.append(place(bague(0, 14.5, 1.7, "laiton"), (0, 0, -45.6)))
    TR = (((0, 0, 3.5), (0, 0, 0), .92), ((0, 0, 0), (7, 0, 0), 1), ((0, 0, 0), (0, -7, 0), 1))
    tr([orbe] + F + der[1:] + [f], *TR)
    vue(50, 30)
    lumiere((.95, 1, .96), 3.2, (.30, 1, .40), 8, (.65, 1, .75), 7, (.07, .10, .08))
    io, iv, ig = photo(der, 72), photo([f], 48), photo(F, 64)
    T = Toile()
    fond_objet(T, (.20, .72, .30), 93, 1.45)
    c, R = pt((0, 0, 5), *TR), 35 * .92 / 50
    halo(T, c, .80, (.06, .55, .18), .5, 1.6)
    sujet(T, io, (.5, 1.8, .8), (.8, 1.9, 1.1), 1.25, .75, 1.0)
    d = np.hypot(X - c[0], Y - c[1]) / R
    m = sstep(1.0, .90, d)
    A = np.arctan2(Y - c[1], X - c[0]) + 2.4 * (1 - d)       # remous
    st = np.clip(.42 + bruit(np.cos(A) * 2.0 + d, np.sin(A) * 2.0 + d, 4, 6) * 1.5, 0, 1)
    T.ajoute(m * st ** 1.6 * (.25 + .75 * d) * .55, (.05, .75, .22))
    l = np.clip(iv.C.mean(2), 0, 3)
    a = flou(iv.a, 2) * m
    T.couvre(rampe(np.clip(l * 1.45, 0, 1), [(0, (.002, .02, .008)), (.3, (.02, .22, .07)), (.6, (.18, .95, .28)), (.85, (.95, 2.0, .75)), (1, (1.9, 2.7, 1.5))]), a * .90)
    for s in (-1, 1):
        p = pt((0, 0, 0), ((s * 6.7, -18, 9.6), (0, 0, 0), 1), ((0, 0, 0), (4, 0, 13), 1), *TR)
        halo(T, p, .045, (1.4, 2.6, .9), .9, 1.4)
    T.couvre((.002, .010, .006), sstep(.80, 1.0, d) * sstep(1.02, .97, d) * .72)              # l'epaisseur du verre
    w = np.exp(-((d - .84) / .055) ** 2) * np.exp(-((((np.arctan2(Y - c[1], X - c[0]) - 2.35) + PI) % (2 * PI) - PI) / .48) ** 2)
    T.ajoute(w * 1.5 * (d < 1), (.85, 1.1, .95))
    w = np.exp(-((d - .90) / .035) ** 2) * np.exp(-((((np.arctan2(Y - c[1], X - c[0]) + .75) + PI) % (2 * PI) - PI) / .55) ** 2)
    T.ajoute(w * .9 * (d < 1), (.25, 1.2, .5))
    halo(T, c + (-.30, .30), .045, (2.2, 2.6, 2.3), .8, 1.4, .8)
    sujet(T, ig, (.6, 1.9, .9), (.9, 1.8, 1.2), 1.45, .8, 1.15)
    fumee(T, sstep(-.62, -1.05, Y + .14 * bruit(X * 2, Y * 2, 3, 2)) * .8, (.002, .012, .006), (.05, .30, .12), 6, 2.4, (-.3, .9), .7)
    fini(T, "I93")


def i94():
    """Brassard du chercheur : cuir et laiton, cadran solaire au poignet."""
    base()
    metaux()
    cuir("leather", (.165, .070, .032), bump=.6)
    cuir("dleather", (.080, .034, .020), hi=2.5)
    mk("fil_", (.560, .420, .230), .8)
    gemme("turq", (.004, .10, .12), (.03, .65, .68), (.75, 1, 1), 1.8)
    mk("ardoise", (.018, .085, .110), .38, lo=.4, hi=2.0, edge=.6, bump=.3)
    mk("trait_", (1, .70, .26), .3, emis=.75, lo=.8, hi=1.3, edge=.4, cavity=.1, ao=3)
    v = Vol((-28, -26, -46), (28, 26, 46), .6)
    Xv, Yv, Zv = v.X, v.Y, v.Z
    g = v.new()
    g.add(limb([(0, 0, -44), (0, 0, -10), (0, 0, 44)], [11.0, 15.0, 23.5], 20, ((0, 1, 0), .92)))
    C = (g.D + bruit_v(v, 9, .7, 3)).astype(np.float32)
    an = np.arctan2(Xv, -Yv)
    zb, zh = -38 + 1.5 * np.cos(an * 2), 37 + 5.5 * np.exp(-(an / .8) ** 2)
    R = np.maximum(zb - Zv, Zv - zh)
    o = [plaque(v, C, -2.0, .9, R, "leather", 24000, .8), plaque(v, C, -3.2, -2.0, R + 1.5, "dleather", 6000)]
    for lim, s in ((zb, 1), (zh, -1)):
        q = (Zv - lim) * s
        o.append(plaque(v, C, .4, 2.6, np.maximum(-q - .4, q - 5.0), "laiton", 9000, .9))
        o.append(filet(v, C, 2.3, q - 5.4, .8, "laiton", 5000))
        o.append(filet(v, C, .9, q - 8.0, .42, "fil_", 6000, .3 - np.abs(np.sin(an * 22))))
        for a in np.radians((-75, -50, -25, 0, 25, 50, 75)):
            d = np.array((math.sin(a), -math.cos(a), 0))
            z = float(-38 + 1.5 * math.cos(a * 2) + 2.6 if s > 0 else 37 + 5.5 * math.exp(-(a / .8) ** 2) - 2.6)
            o.append(perle(v.onto(C, [(0, 0, z)], tuple(d), 2.9, 45)[0], 1.35, "vif_", 2))
    for z in (-24.5, 25.5):                                  # sangles
        q = np.abs(Zv - z - .8 * np.sin(an)) - 3.0
        o.append(plaque(v, C, .8, 2.5, q, "dleather", 7000, .6))
        d = np.array((.80, -.60, 0))
        o.append(place(C5.boucle((0, 0, 0), 3.4, 4.6, "laiton", 0, 0, .95), tuple(v.onto(C, [(0, 0, z + .5)], tuple(d), 3.4, 45)[0]), (0, 0, 53)))
    k = [tour_([(.01, -4), (17.5, -4), (19, -2.2), (19, 0), (17.6, 2.2), (15.4, 2.6), (14.6, 1.0), (14.0, .6)], "laiton", 80, True, "y", bosse=.3, cap=False), tour_([(.01, 1.0), (14.8, 1.0)], "ardoise", 60, True, "y", cap=False)]
    for i in range(12):                                      # heures : traits graves et pierres
        a = i * PI / 6
        c, s = math.cos(a), math.sin(a)
        k.append(tu([(c * 10.0, -1.4, s * 10.0), (c * 13.4, -1.4, s * 13.4)], [.65, 1.15 if i % 3 == 0 else .8], 6, "trait_"))
        if i % 3 == 0:
            k.append(perle((c * 17.0, -2.8, s * 17.0), (1.7, 1.2, 1.7), "turq", 3))
    k.append(anneau3((0, -1.4, 0), (1, 0, 0), (0, 0, 1), 8.0, .6, "trait_", 60))
    for i in range(8):                                       # soleil au centre
        a = i * PI / 4 + PI / 8
        k.append(tu([(math.cos(a) * 2.5, -1.4, math.sin(a) * 2.5), (math.cos(a) * 6.8, -1.2, math.sin(a) * 6.8)], [1.2, .1], 5, "or_", 6, False))
    gn = relief([(-1.0, -12.0), (12.0, 10.5), (-1.0, 10.5)], .9, "or_", .9, .4, faces=2500, base_=.5)     # style : aileron dresse
    P = getV(gn)
    setV(gn, np.stack([P[:, 1], -P[:, 0] - .5, P[:, 2]], 1))
    k.append(gn)
    tr(k, ((0, 0, 0), (0, 0, 0), 1.16), (tuple(v.onto(C, [(0, 0, 1)], (0, -1, 0), 4.2, 45)[0]), (4, 0, 0), 1))
    o += k
    TR = (((0, 0, 0), (0, 0, 24), 1.0), ((0, 0, 0), (12, 0, 0), 1), ((0, 0, 0), (0, 30, 0), 1.0))
    tr(o, *TR)
    vue(50, 30)
    lumiere((1, .93, .78), 3.9, (1, .72, .34), 6, (.40, .85, 1), 8, (.105, .125, .13))
    im = photo(o, 72)
    T = Toile()
    fond_objet(T, (.18, .52, .56), 94, 1.55)
    c = pt((0, -24, 1), *TR)
    sujet(T, im, (1.9, 1.3, .6), (.8, 1.6, 2.1), 1.5, .85, 1.15)
    I, t, _ = trait([(-1.1, 1.1), tuple(c)], [.26, .15], 8)  # un rai de soleil tombe sur le cadran
    T.ajoute(np.clip(I, 0, 1) ** .8 * (.5 + .4 * bruit(X * 3 + Y * 3, (X - Y) * .6, 3, 4)) * .30, (1.7, 1.05, .40))
    halo(T, c, .30, (1.4, .85, .30), .28, 1.5)
    eclat(T, pt((-10, -28, 13), *TR), .035, (3, 2.6, 1.8), .8, .11)
    fini(T, "I94")


def i95():
    """Barriere verdoyante : ecu de feuillage lumineux, armature et tige d'argent."""
    base()
    metaux()
    nacre("feuille", 1.0, .45)
    gemme("seve", (.01, .16, .04), (.18, .95, .22), (.88, 1, .70), 2.0)
    demi = np.array([(0, 45), (12, 42), (27, 44), (35, 36), (36, 18), (32, -4), (21, -26), (0, -50)], float)
    S_ = spline(np.c_[demi, 0 * demi[:, 0]], 60)[:, :2]
    larg = lambda z: float(np.interp(z, S_[::-1, 1], S_[::-1, 0]))
    o = []
    for couche in range(3):                                  # trois rideaux de feuilles, du fond vers nous
        for i in range(7):
            zt = -30 + i * 12.5 + couche * 4
            if zt > 44:
                continue
            for s in (1, -1):
                w = larg(zt) * (1.10, .84, .54)[couche]
                p, q = np.array((s * 1.5, zt - 17 + couche * 2)), np.array((s * w, zt - .5 * (zt > 36) * 6))
                d = q - p
                l = float(np.hypot(*d))
                k = (.42, .75, 1.1)[couche]
                o.append(feuille_(p, math.degrees(math.atan2(d[1], d[0])) + (i * 37 % 11 - 5) * 1.6, l * (1 + (i * 53 % 7 - 3) * .03), 5.2 + l * .10, 7 - couche * 6.0 + i * .45, (.004 * k, .085 * k, .028 * k), (.20 * k, .78 * k, .10 * k), .16 * k, .45, sort=.14))
    for d, l in ((90, 24), (62, 20), (118, 20)):
        o.append(feuille_((0, 22), d, l, 7.0, -7, (.012, .16, .04), (.30, .90, .20), .3, .35, sort=.12))
    A = []
    for s in (1, -1):                                        # armature
        P = np.c_[S_[:, 0] * s, np.zeros(60) + 1.0, S_[:, 1]]
        A.append(tu(P, 1.9 * (1 + .12 * np.sin(np.arange(60) * .9)), 10, "argent"))
        for u in (8, 20, 33, 45):                            # vrilles
            p = P[u]
            n = np.array((s * .8, 0, .45))
            A.append(tu([p, p + n * 5, p + n * 8 + (0, 0, 4), p + n * 5 + (0, 0, 7), p + n * 3.4 + (0, 0, 4.4)], [1.5, 1.2, 1.0, .8, .5], 8, "argent", 22))
    zz = np.linspace(-56, 40, 120)
    for f_ in (0, PI):                                       # tige : deux brins torsades
        A.append(tu(np.stack([np.cos(zz * .35 + f_) * 1.5, -10 + np.sin(zz * .35 + f_) * 1.5, zz], 1), np.interp(zz, [-56, -46, 20, 40], [.6, 1.9, 1.7, .8]), 9, "argent"))
    A += taillee(6.0, 4.2, "seve", 7, (0, -14, 12), "argent")
    for i in range(5):
        a = math.radians(-90 + (i - 2) * 38)
        A.append(tu([(math.cos(a) * 7.4, -13, 12 + math.sin(a) * 7.4), (math.cos(a) * 11, -13.4, 12 + math.sin(a) * 11), (math.cos(a) * 16, -11, 12 + math.sin(a) * 16)], [1.4, 1.2, .1], 6, "argent", 10))
    TR = (((0, 0, 3), (0, 0, 0), .92), ((0, 0, 0), (3, 0, 20), 1), ((0, 0, 0), (0, 10, 0), 1))
    tr(o + A, *TR)
    vue(50, 30)
    lumiere((1, 1, .86), 3.2, (.45, 1, .40), 8, (.80, 1, .90), 8, (.085, .12, .085))
    im = photo(o + A, 72)
    T = Toile()
    fond_objet(T, (.16, .46, .46), 95, 1.35)
    c = pt((0, -14, 12), *TR)
    halo(T, c, .85, (.12, .60, .22), .40, 1.6)
    q = proj(place_pts(np.r_[np.c_[S_[:, 0] * 1.10, np.zeros(60), S_[:, 1] * 1.08], np.c_[-S_[::-1, 0] * 1.10, np.zeros(60), S_[::-1, 1] * 1.08]], *TR))
    D = distance(q[::2], .3)
    T.ajoute(np.exp(-D / .05) * .35, (.35, 1.3, .40))
    sujet(T, im, (.8, 2.0, .9), (1.3, 2.1, 1.5), 1.25, .75, 1.3)
    halo(T, c, .16, (.7, 1.9, .5), .55, 1.4)
    etincelles(T, 26, (0, 0), 1.0, (.55, 1, .40), 5, 90, .9, .005, .025, 1.9)
    fini(T, "I95")


def i96():
    """Regard avide : oeil de metal rouge, paupieres d'ecailles."""
    base()
    metaux()
    nacre("globe", 1.0, .08)
    mk("rouge", (.400, .018, .020), .28, .8, lo=.22, hi=2.1, edge=2.2, scale=.10, ao=6, bump=.25, cavity=.98)
    mk("rouge2", (.210, .010, .014), .32, .8, lo=.22, hi=2.3, edge=2.2, scale=.10, ao=6, bump=.25, cavity=.98)
    e = ico(6, M["globe"])
    P = getV(e)
    th, ph = np.arccos(np.clip(-P[:, 1], -1, 1)), np.arctan2(P[:, 2], P[:, 0])
    f = np.clip(.5 + 1.3 * bruit(np.cos(ph) * 7, np.sin(ph) * 7, 3, 4, z=th * 1.2), 0, 1)
    c = COL((.16, .012, .012)) * (1 + .8 * bruit(P[:, 0] * 4, P[:, 2] * 4, 3, 5))[:, None]
    ir = sstep(.72, .68, th)[:, None]
    col = COL((.85, .06, .01)) + (COL((1.0, .72, .10)) - COL((.85, .06, .01))) * np.clip(1.25 - th / .55 + .5 * (f - .5), 0, 1)[:, None]
    col = col * (.45 + .75 * f)[:, None] * (1 - .8 * np.exp(-((th - .70) / .05) ** 2))[:, None]
    c = c + (col - c) * ir
    fente = np.hypot(P[:, 0] / .105, P[:, 2] / .58)
    c = np.where((fente < 1)[:, None], COL((.004, .001, .001)), c)
    lue = ir[:, 0] * (1.5 * f + .3) * (fente >= 1) + .05
    set_col(e, "peint", np.concatenate([np.clip(c, 0, 1), lue[:, None]], 1).astype(np.float32))
    place(e, (0, 4, 0), (0, 0, 0), 23)
    o = [e]
    contour = lambda a, A_, B_: np.array((A_ * math.cos(a), B_ * math.sin(a) * abs(math.sin(a)) ** .35 + 0 * a))
    r = np.random.default_rng(3)
    for j_, (A_, B_, y, l, w, n) in enumerate(((27, 14.5, -20, 9.5, 3.4, 30), (32, 20, -16.5, 12, 4.4, 30), (37, 26, -11, 13.5, 5.2, 28), (41, 31, -4.5, 15, 5.6, 26))):
        for i in range(n):
            a = (i + .5 * (j_ % 2)) * 2 * PI / n
            p = contour(a, A_, B_)
            d = np.array((math.cos(a) * .75, math.sin(a)))
            d = d / np.linalg.norm(d)
            coin = abs(math.cos(a)) ** 6
            L = l * r.uniform(.9, 1.1) * (1 + .55 * coin * (j_ > 1))
            q, *_ = lame([tuple(p - d * 3), tuple(p + d * L * .5), tuple(p + d * L)], [w * .9, w, w * .75, .1], [w * .9, w, w * .75, .1], [1.8, 1.5, .8, .1], "rouge" if (i + j_) % 2 else "rouge2", 14, False)
            place(q, (0, 0, 0), (0, 0, -90))
            V = getV(q)
            V[:, 1] += y + 7 * np.clip(np.hypot(V[:, 0] - p[0], V[:, 2] - p[1]) / L, 0, 1.2) ** 1.5       # l'ecaille epouse la paupiere
            setV(q, V)
            o.append(q)
    a = np.linspace(0, 2 * PI, 121)                          # bord des paupieres
    K = np.array([contour(t, 27, 14.5) for t in a])
    o.append(tu(en3(K, -21.0), 2.5, 12, "laiton"))
    o.append(tu(en3(K * (.93, .90), -20.2), 1.5, 10, "noir_"))
    for s in (1, -1):                                        # griffes aux coins
        o.append(horn([(s * 26, -21, 0), (s * 36, -22, -1), (s * 46, -14, 3), (s * 53, -6, 12)], 4.0, .2, "laiton", 26, 10))
    TR = (((0, 0, 0), (0, 0, 0), .90), ((0, 0, 0), (5, 0, -16), 1), ((0, 0, 0), (0, -17, 0), 1))
    tr(o, *TR)
    vue(50, 30)
    lumiere((1, .94, .88), 3.7, (1, .20, .12), 8, (.70, .72, 1), 8, (.115, .09, .11))
    im = photo(o, 72)
    T = Toile()
    fond_objet(T, (.72, .12, .20), 96, 1.35)
    sujet(T, im, (2.2, .55, .45), (1.4, 1.3, 2.2), 1.5, .85, 1.15)
    c = pt((0, -19, 0), *TR)
    halo(T, c, .30, (1.6, .30, .04), .50, 1.5)
    halo(T, c + (-.075, .085), .038, (3, 2.6, 2.4), 1.0, 1.3)
    eclat(T, pt((-34, -14, 20), *TR), .03, (3, 2.2, 2.0), .6, .09)
    fini(T, "I96")


# ================================================================== 97 a 103
def cercle(R, w, e, mat, r=(0, 0, 0), grave=None, n=96):
    """Anneau plat grave, axe Z puis tourne."""
    o = [lathe([(R - e, -w), (R, -w * 1.1), (R + e, -w * .8), (R + e * .7, 0), (R + e, w * .8), (R, w * 1.1), (R - e, w), (R - e * .7, 0), (R - e, -w)], n, M[mat], cap=False)]
    if grave:
        for i in range(24):
            a = i * PI / 12
            c, s = math.cos(a), math.sin(a)
            o.append(H.blob((c * (R + e * .7), s * (R + e * .7), 0), (1.2, 1.2, w * (.62 if i % 3 else .95)), grave, sub=2))
    return pose(o, (0, 0, 0), r)


def i97():
    """Catalyseur d'eons : prisme bleu et rouge dans trois anneaux de bronze."""
    base()
    metaux()
    mk("bronze", (.360, .185, .062), .34, 1.0, lo=.22, hi=2.1, edge=1.8, cool=.1, ao=8, scale=.10, bump=.3, cavity=.96)
    mk("lueur_", (1.0, .62, .26), .3, emis=.8, lo=.7, hi=1.4, edge=.5, cavity=.1, ao=3)
    gemme_v("prisme", 1.5, .06, .06, .45)
    p = brillant([(0, -35, 0), (13.5, -17, 0), (15, 12, 0), (0, 35, 0)], 6, "prisme")
    apply_mod(p, "SUBSURF", subdivision_type="SIMPLE", levels=4, render_levels=4)
    P = getV(p)
    q = sstep(-1.6, 1.6, P[:, 0] + P[:, 2] * .22 + 2.2 * fbm(P / 8, 3, 4))[:, None]
    c = COL((.03, .28, 1.0)) * (1 - q) + COL((1.0, .035, .05)) * q
    set_col(p, "peint", np.concatenate([c, np.ones((len(c), 1))], 1).astype(np.float32))
    o = [p] + cercle(40, 3.4, 1.7, "bronze", (74, 0, 24), "or_") + cercle(33, 3.0, 1.5, "bronze", (100, 34, -20), "lueur_") + cercle(26, 2.6, 1.4, "bronze", (62, -52, 40), "or_")
    for s in (1, -1):                                        # pivots
        o.append(tour_([(.01, 0), (4.6, 0), (5.2, 1.6), (3.0, 3.4), (3.4, 5), (.01, 8)], "or_", 20, c=(0, 0, 0)))
        place(o[-1], (0, 0, 35.5), (0, 0, 0))
        if s < 0:
            place(o[-1], (0, 0, 0), (180, 0, 0))
    r = np.random.default_rng(5)
    for i in range(8):
        a = i * PI / 4 + .3
        k = cristal((math.cos(a) * r.uniform(17, 23), -16 + r.normal() * 5, math.sin(a) * r.uniform(17, 26)), 1.5, r.uniform(5, 8), tuple(r.uniform(0, 360, 3)), 3, "prisme")
        x = getV(k)[:, 0].mean()
        set_col(k, "peint", np.tile(np.array((.03, .28, 1, 1) if x < 0 else (1, .035, .05, 1), np.float32), (len(k.data.vertices), 1)))
        o.append(k)
    TR = (((0, 0, 0), (0, 0, 0), 1.0), ((0, 0, 0), (4, 16, 0), 1.02))
    tr(o, *TR)
    point(place_pts(np.array([(-14., -22, 0)]), *TR)[0], (.1, .4, 1), 12, 4)
    point(place_pts(np.array([(14., -22, 0)]), *TR)[0], (1, .10, .10), 12, 4)
    vue(50, 30, 3)
    lumiere((1, .95, .88), 3.4, (.22, .50, 1), 8, (1, .28, .24), 8, (.10, .09, .13))
    im = photo(o, 80)
    T = Toile()
    fond_objet(T, (.42, .30, .72), 97, 1.2)
    halo(T, (-.45, .10), .60, (.05, .28, 1.1), .55, 1.6)
    halo(T, (.45, -.10), .60, (1.0, .07, .10), .55, 1.6)
    sujet(T, im, (.7, 1.3, 2.7), (2.5, .8, .6), 1.4, .8, 1.1)
    halo(T, (-.10, .05), .18, (.15, .6, 1.8), .5, 1.5)
    halo(T, (.10, -.05), .18, (1.8, .20, .18), .5, 1.5)
    etincelles(T, 16, (-.3, 0), .7, (.25, .55, 1), 4, None, .5, .005, .035, 1.9, .3)
    etincelles(T, 16, (.3, 0), .7, (1, .25, .2), 9, None, .5, .005, .035, 1.9, .3)
    fini(T, "I97")


def i98():
    """Miroir de poche : cadre turquoise et argent, le reflet est un ciel d'etoiles."""
    base(email=((.012, .300, .310), dict(rough=.20, lo=.28, hi=2.2, edge=1.2, bump=.12)))
    metaux()
    gemme("perle_", (.02, .20, .26), (.20, .85, .90), (.92, 1, 1), 2.0)
    o = [tour_([(23.5, -2), (26, -4), (31.5, -3.4), (33.5, 0), (32, 3.2), (28.5, 4.4), (25.2, 3.2), (23.5, 1.0)], "email", 96, True, "y", bosse=.3, cap=False)]
    for r, y, e in ((24.2, -2.6, 1.5), (29.0, -4.9, .8), (33.6, 0, 1.3)):
        o.append(anneau3((0, y, 0), (1, 0, 0), (0, 0, 1), r, e, "argent", 97))
    for i in range(16):                                      # rinceaux d'argent sur l'email
        a = i * PI / 8
        c, s = math.cos(a), math.sin(a)
        if abs(a - 1.5 * PI) < .3:
            continue
        p = np.array((c * 29, -4.6, s * 29))
        t = np.array((-s, 0, c)) * (1 if i % 2 else -1)
        o.append(tu([p - t * 4.4, p - t * 1.5 + np.array((c, 0, s)) * 2.0, p + t * 1.5 - np.array((c, 0, s)) * 1.6, p + t * 4.0 + np.array((c, 0, s)) * .6], [.3, .9, .9, .2], 7, "argent", 16))
    k = croissant((0, 0, 0), 9.5, 3.0, "argent", 1.4, 40)    # croissant au sommet
    tr([k], ((0, 0, 0), (0, 0, 0), 1), ((0, -1, 40), (0, 0, 0), 1))
    o.append(k)
    o.append(perle((0, -2.4, 40.5), 3.4, "perle_", 4))
    for s in (1, -1):
        o.append(tu([(s * 9, -1, 31), (s * 16, -2, 36), (s * 21, -2, 32), (s * 18.5, -2, 28.5), (s * 16, -2, 30.5)], [2.0, 1.9, 1.5, 1.1, .5], 9, "argent", 26))
        o.append(tu([(s * 5, -1, -34), (s * 13, -2, -37), (s * 18, -2, -32), (s * 15, -2, -29), (s * 13, -2, -31)], [2.2, 2.0, 1.6, 1.1, .5], 9, "argent", 26))
    m = tour_([(2.6, -88), (4.6, -85), (3.0, -81), (4.4, -78), (5.6, -66), (4.8, -52), (3.4, -44), (5.6, -41.5), (5.6, -39), (3.6, -36), (4.8, -32)], "email", 40, bosse=.25)
    o.append(m)
    for z, r in ((-81, 3.8), (-43.6, 4.4), (-60, 5.8)):
        o.append(bague(z, r, 1.2, "argent"))
    t = np.linspace(0, 1, 90)
    for f_ in (0, PI):
        o.append(tu(np.stack([np.cos(t * 9 + f_) * np.interp(t, [0, .5, 1], [4.4, 5.8, 4.4]), np.sin(t * 9 + f_) * np.interp(t, [0, .5, 1], [4.4, 5.8, 4.4]), -77 + t * 31], 1), .7, 7, "argent"))
    o.append(perle((0, 0, -91), 4.0, "perle_", 4))
    o += taillee(4.2, 3.0, "perle_", 8, (0, -4, -34), "argent")
    TR = (((0, 0, 19), (0, 0, -10), .80), ((0, 0, 0), (-3, 0, 0), 1), ((-1, 0, 3), (0, 36, 0), 1))
    glace = tour_([(.01, 0), (25, 0)], "noir_", 96, True, "y", cap=False)
    tr(o + [glace], *TR)
    vue(50, 30)
    lumiere((.98, 1, .98), 3.5, (.20, .90, .95), 7, (.70, .90, 1), 8, (.095, .13, .14))
    ig, im = photo([glace], 16), photo(o, 72)
    T = Toile()
    fond_objet(T, (.10, .62, .66), 98, 1.45)
    c = pt((0, 0, 0), *TR)
    halo(T, c, .75, (.06, .55, .62), .45, 1.6)
    T.assombrit(flou(ig.a, 14) * .5)
    n = np.clip(.5 + bruit(X * 2.4 + .8 * bruit(X * 2, Y * 2, 3, 5), Y * 2.4 + X, 5, 9) * 1.5, 0, 1)
    d = np.hypot(X - c[0], Y - c[1]) / .40
    bande = np.exp(-(((X - c[0]) * .55 - (Y - c[1]) * .83 + .05 * bruit(X * 4, Y * 4, 3, 2)) / .13) ** 2)
    C = np.stack([.010 + .05 * n + .32 * bande * n ** 2, .022 + .10 * n + .42 * bande * n ** 2, .085 + .30 * n + .75 * bande * n ** 1.5], -1)
    A = Toile()
    A.C = C * (1.15 - .55 * np.clip(d, 0, 1) ** 2)[..., None]
    g = np.random.default_rng(6)
    for i in range(60):
        q = c + g.normal(size=2) * .21
        halo(A, q, g.uniform(.004, .009) * (2.2 if i < 7 else 1), (1.7, 2.1, 2.9), g.uniform(.5, 1.3), 1.4)
    eclat(A, c + (.10, .12), .035, (2.2, 2.6, 3.0), 1.1, .19, 12)
    eclat(A, c + (-.17, -.10), .022, (2.4, 2.4, 3.0), .8, .10, 12)
    for e, w, k_ in ((-.17, .045, .16), (-.08, .016, .13)):  # reflets obliques du verre
        q = (X - c[0]) * .72 + (Y - c[1]) * .69 * -1 - e * 1.4
        A.ajoute(sstep(w * 1.3, w * .9, np.abs(q)) * k_, (.7, 1.0, 1.1))
    T.couvre(A.C, ig.a)
    sujet(T, im, (.8, 1.9, 2.0), (1.4, 1.9, 2.3), 1.5, .8, 1.15)
    eclat(T, pt((-19, -5, 23), *TR), .035, (2.4, 2.9, 3.0), .8, .11)
    fini(T, "I98")


def i99():
    """Idole interdite : statuette d'ivoire accroupie, yeux bleus."""
    base(oeil_=((.10, .52, 1.0), dict(glow=1, hi=1.9)))
    metaux()
    mk("ivoire", (.370, .255, .140), .34, lo=.16, hi=1.75, edge=2.1, scale=.09, bump=.9, bump_scale=.6, cavity=1.0, ao=13, cav_col=(.020, .009, .005), genre="bois", streak=(1, 1, .2))
    roche("socle", (.075, .085, .115))
    v = Vol((-36, -28, -50), (36, 24, 58), .55)
    g = v.new()
    g.add(ell((0, 3, -16), (17, 13, 18)))                    # ventre, cuisses, bras, tete enorme
    g.add(mir(limb([(8, 0, -28), (21, -8, -27), (20, -13, -36)], [8.5, 7.6, 5.4])), 2.5)
    g.add(mir(limb([(20, -11, -37), (19, -19, -38.5)], [5.2, 4.0])), 1.5)
    g.add(mir(limb([(14, 1, -2), (23, -3, -13), (15, -13, -17), (5, -15.5, -15)], [6.4, 5.4, 4.6, 4.2])), 2)
    g.add(ell((0, 0, 17), (20, 17, 17)), 3)
    g.add(ell((0, -4, 6), (16.5, 13, 9)), 5)
    g.add(mir(limb([(2.5, -16, 23.5), (10, -16.5, 26.5), (18.5, -8, 21)], [2.6, 3.6, 2.4])), 2)
    g.sub(mir(ell((9.2, -17.5, 17.5), (6.8, 6.4, 6.2))), 1.2)
    g.add(limb([(0, -15.5, 22), (0, -19.5, 13), (0, -20.5, 10)], [2.0, 2.8, 3.6]), 1.8)
    g.sub(limb([(-11, -14.6, 2.5), (0, -18.6, .5), (11, -14.6, 2.5)], [1.0, 2.7, 1.0], 13), .8)       # large bouche et crocs
    for x in (-7.2, -3.6, 0, 3.6, 7.2):
        g.add(limb([(x, -15.4 + abs(x) * .22, 4.4), (x, -16.6 + abs(x) * .22, -.6 - (abs(x) == 7.2) * 2.4)], [1.7, .8 if abs(x) < 7 else .2], 5), .3)
    g.add(mir(limb([(18, 0, 20), (26, 0, 20), (28, 0, 10), (25, -1, 0)], [4.2, 3.8, 3.0, 3.4])), 1.5)       # longues oreilles
    g.sub(mir(limb([(23, -4, 17), (25.5, -4, 9)], [1.4, 1.2])), .8)
    for i, a in enumerate((-62, -32, 0, 32, 62)):            # coiffe en rayons
        q = math.radians(a)
        p, d = np.array((math.sin(q) * 13, 4, 22 + math.cos(q) * 10)), np.array((math.sin(q), 0, math.cos(q)))
        g.add(limb([tuple(p), tuple(p + d * 11), tuple(p + d * (22 if i == 2 else 17))], [6.2, 5.2, 1.6], 11, ((0, 1, 0), .6)), 1.6)
        g.sub(limb([tuple(p + d * 5 + (0, -5, 0)), tuple(p + d * 15 + (0, -4, 0))], [1.2, .5], 6), .7)
    for z in (28.5, 33):
        g.sub(limb([(-14, -12 + (z - 28) * .7, z - 1), (0, -16.2 + (z - 28) * .7, z + 1), (14, -12 + (z - 28) * .7, z - 1)], [1.3, 1.8, 1.3], 15), .5)
    for s in (1, -1):                                        # doigts, spirales
        for i in range(3):
            g.sub(limb([(s * (3.2 + i * 2.6), -20.2, -12.5), (s * (3.2 + i * 2.6), -20.4, -18.5)], [1.0, 1.0], 4), .3)
            g.sub(limb([(s * (17.2 + i * 2.6), -24.0, -36), (s * (17.2 + i * 2.6), -24.2, -42)], [.9, .9], 4), .3)
        sp = spirale(s * 21, -26.5, 5.2, 90, 1.6 * s, .15, 22)
        g.sub(limb([(x, -14.6 - 0 * x, z) for x, z in sp], [1.4] * 22, 60), .4)
    D = (g.D + bruit_v(v, 8, .8, 3) + .8 * np.clip(bruit_v(v, 4, 1.0, 9, 4) - .15, 0, 1)).astype(np.float32)
    o = [v.mesh(D, M["ivoire"], 90000)]
    o.append(place(rock(12, (56, 40, 15), 22, 5, .72, .95, .02, .04, M["socle"]), (0, -2, -46)))
    ye = [perle((s * 9.2, -13.2, 17.4), (4.9, 3.8, 4.6), "oeil_", 4) for s in (1, -1)]
    o += ye
    o += taillee(3.8, 3.0, "oeil_", 6, (0, -20.0, -14.5), "or_")
    o.append(anneau3((0, -8, -3.5), (1, 0, 0), (0, -.55, -.35), 13.5, 1.4, "or_", 60))
    TR = (((0, 0, 0), (0, 0, 0), .84), ((0, 0, 0), (4, 0, 20), 1), ((-1, 0, -1), (0, 7, 0), 1))
    tr(o, *TR)
    for s in (1, -1):
        point(place_pts(np.array([(s * 9.2, -22, 17)]), *TR)[0], (.12, .50, 1), 10, 3)
    vue(50, 30, 3)
    lumiere((1, .90, .74), 4.0, (.20, .45, 1), 6, (.45, .68, 1), 5, (.055, .065, .10))
    im = photo(o, 72)
    T = Toile()
    fond_objet(T, (.18, .32, .85), 99, 1.4)
    c = pt((0, 4, 24), *TR)
    halo(T, c, .70, (.05, .26, .90), .5, 1.6)
    sujet(T, im, (.7, 1.2, 2.4), (.8, 1.5, 2.6), 1.35, .9, 1.5, .8, .8)
    for s in (1, -1):
        p = pt((s * 9.2, -17, 17.4), *TR)
        halo(T, p, .14, (.15, .75, 1.9), .75, 1.4)
        halo(T, p, .035, (1.6, 2.4, 3.0), .9, 1.3)
    fumee(T, sstep(-.62, -1.05, Y + .14 * bruit(X * 2, Y * 2, 3, 2)) * .9, (.004, .010, .026), (.09, .20, .42), 6, 2.4, (-.3, .9), .75)
    fini(T, "I99")


def i100():
    """Veste de mailles : haubert epais plie, manches croisees, sangle de cuir."""
    base(anneau=((.250, .260, .290), dict(rough=.28, metal=.95, lo=.36, hi=2.2, edge=1.2, scale=.06)), noir=((.022, .022, .028), dict(rough=.9)), gambison=((.300, .040, .028), dict(cloth=1, lo=.30, hi=2.0, bump=.5)))
    metaux()
    cuir("leather", (.170, .074, .034), bump=.6)
    v = Vol((-52, -30, -52), (52, 22, 48), .75)
    Xv, Yv, Zv = v.X, v.Y, v.Z
    g = v.new()
    g.add(ell((0, 0, 14), (23, 13, 23)))
    g.add(limb([(0, 0, 8), (0, 0, -14), (0, 1, -46)], [15, 14, 17], 20, ((0, 1, 0), .72)))
    g.add(box((0, 0, -26), (21, 9, 20), 8), 8)
    g.add(mir(limb([(8, 1, 33), (20, 0, 29), (33, -2, 14), (41, -4, -3)], [8.5, 11, 10.5, 11], 30)), 5)
    pli = .9 * np.sin(Xv * .42 + 1.2 * np.sin(Zv * .09)) * sstep(4, -30, Zv) + .7 * np.sin(Zv * .55 + np.abs(Xv) * .5) * sstep(18, 30, np.abs(Xv))
    cou = v.full(ell((0, -7, 43), (11.5, 13, 13)))
    taille_ = 2.6 * np.exp(-((Zv + 11) / 5.0) ** 2)          # la ceinture serre la maille
    ourlet = -44 + 3.5 * np.cos(Xv * .10) - Zv
    bout = (np.abs(Xv) * .42 - Zv * .91) - 19.5              # bout des manches
    bout = np.where(np.abs(Xv) > 26, bout, -9)
    D0 = g.D + pli + taille_
    D = smax(smax(D0, -cou, 1.0), np.maximum(ourlet, bout), 1.0).astype(np.float32)
    o = [v.mesh(D + .9, M["noir"], 12000)]
    X_, Z_ = np.meshgrid(np.arange(-52, 53, 2.75), np.arange(-50, 46, 2.9), indexing="ij")
    F = np.stack([X_ + 1.37 * (np.round(Z_ / 2.9) % 2), 0 * X_, Z_], -1).reshape(-1, 3)
    o.append(mailles(v, D, F, (0, -1, 0), 2.10, .62, "anneau", garde=lambda q: np.abs(q[:, 2] + 11) > 3.4))
    o.append(v.mesh(bead(D0 + .2, cou, 2.2).astype(np.float32), M["leather"], 6000))
    o.append(v.mesh(smax(np.abs(cou + 1.8) - 1.4, np.maximum(np.maximum(g.D - 1, Zv - 41), -Zv + 24), .6).astype(np.float32), M["gambison"], 7000))
    o.append(plaque(v, D0.astype(np.float32), -2.2, .9, np.maximum(ourlet - 1.0, -ourlet - 3.4), "leather", 7000, .8))
    o.append(plaque(v, D0.astype(np.float32), -2.2, .9, np.maximum(np.maximum(bout - 1.0, -bout - 3.6), 27 - np.abs(Xv)), "leather", 7000, .8))
    o.append(plaque(v, D0.astype(np.float32), -3.0, 1.9, np.maximum(np.abs(Zv + 11 + .05 * Xv) - 3.6, np.abs(Xv) - 26), "leather", 9000, .9))
    P = v.onto(D0.astype(np.float32), [(3, 0, -11)], (0, -1, 0), 3.0)[0]
    o.append(place(C5.boucle((0, 0, 0), 7.6, 6.6, "laiton", 0, 0, 1.6), tuple(P), (0, 0, 0)))
    o.append(ruban([P + (-3, .5, 0), P + (-8, -.6, -2), P + (-10, -1.4, -12), P + (-13, -1.0, -21)], (1, 0, .2), [3.0, 3.0, 2.9, 2.4], "leather", None, 30, 7, 1.5))
    for x in (-19, -13, 12, 18):
        o.append(perle(v.onto(D0.astype(np.float32), [(x, 0, -11 - .05 * x)], (0, -1, 0), 2.0)[0], 1.5, "laiton", 2))
    TR = (((0, 4, 3), (0, 0, 0), .93), ((0, 0, 0), (5, 0, 12), 1), ((0, 0, 0), (0, -9, 0), 1))
    tr(o, *TR)
    vue(50, 30, 4)
    lumiere((1, .95, .88), 3.9, (.50, .70, 1), 8, (1, .66, .40), 7, (.12, .125, .15))
    im = photo(o, 72)
    T = Toile()
    fond_objet(T, (.66, .50, .42), 100, 1.4)
    sol_ombre(T, -.80)
    sujet(T, im, (.9, 1.3, 2.1), (2.0, 1.2, .8), 1.55, .85, .8)
    fini(T, "I100")


def i101():
    """Cape inversee : la doublure etoilee dehors, l'indigo en revers, agrafe d'or."""
    base()
    metaux()
    nuit_etoilee("ciel", (.010, .014, .085), (.090, .060, .420), 1.0, .125, (.80, .90, 1), .135)
    mk("indigo", (.050, .022, .300), .42, lo=.24, hi=2.4, streak=(1, 1, .2), edge=1.0, bump=.15, bump_scale=.9, scale=.05, cavity=.98, ao=14)
    gemme("astre_", (.10, .08, .40), (.50, .45, 1), (1, .98, .95), 2.4)
    n, m = 90, 240

    def nappe(d):
        t = np.linspace(0, 1, n)[:, None]
        u = np.linspace(-1, 1, m)[None]
        ouv = np.radians(66 + 62 * t ** .8)
        a = u * ouv
        R = 10 + 10 * sstep(-.08, .18, t) + 21 * t ** 1.05 + 6 * t ** 3
        pli = (np.cos(a * 9 + 1.3 * np.sin(a * 2) + t * 1.3) + .45 * np.cos(a * 17 + 1.7 + t * 2)) * (.02 + .115 * sstep(.05, .75, t))
        R = (R + d) * (1 + pli)
        x = np.sin(a) * R
        y = np.cos(a) * R * .62 - 16 * t
        z = 44 - 92 * t ** 1.22 - 6 * t + 5 * np.cos(a * 4 + 1) * t ** 3
        ro = sstep(.74, 1.0, np.abs(u)) * sstep(.02, .30, t)  # les bords s'enroulent vers l'avant : l'envers se montre
        s = np.sign(u)
        x = x + s * ro * (9 + 7 * t)
        y = y - ro * (9 + 9 * t) + 22 * sstep(.90, 1.0, np.abs(u)) * sstep(.02, .30, t)
        x = x + 14 * t ** 2.2 + 3.5 * np.sin(t * 5) * t
        co = sstep(.60, 1.0, t) * sstep(.30, 1.0, u)          # un pan releve par le vent
        z = z + 24 * co
        x = x + 8 * co
        y = y - 14 * co
        return np.stack([x, y, z], -1)
    A, B_ = nappe(0), nappe(1.6)
    o = [cloth(A, "ciel", "or_", (2, 2, 0), thick=.7), cloth(B_, "indigo", None, thick=.8)]
    G = np.zeros((16, 90, 3))                                # col retourne, indigo
    for i in range(16):
        t = i / 15
        a = np.linspace(-1, 1, 90) * math.radians(104 - 10 * t)
        R = 9.5 + 9.5 * t ** 1.3 + .5 * np.cos(a * 7) * t
        G[i] = np.stack([np.sin(a) * R, np.cos(a) * R * .75 - 1, 42 + 21 * t - 7.5 * t ** 3 + 3.0 * t * np.abs(np.sin(a * .5)) ** 4], 1)
    o.append(cloth(G, "indigo", "or_", (1, 1, 0), thick=1.1))
    c = np.array((0, -11.5, 40.0))                            # agrafe : soleil et lune relies par une chainette
    for s in (1, -1):
        p = c + (s * 10.5, 2, 1)
        o += taillee(4.0, 2.8, "astre_", 8, tuple(p), "or_")
        for i in range(8):
            a = i * PI / 4
            o.append(tu([p + (math.cos(a) * 5.2, 0, math.sin(a) * 5.2), p + (math.cos(a) * 8.2, .4, math.sin(a) * 8.2)], [1.2, .1], 5, "or_", 5, False))
    o += chaine([c + (-7, 0, -1), c + (-3, -2, -6), c + (3, -2, -6), c + (7, 0, -1)], 1.7, .62, "or_", 3)
    TR = (((-5, 6, 1), (0, 0, 0), .80), ((0, 0, 0), (4, 0, 8), 1), ((0, 0, 0), (0, 9, 0), 1))
    tr(o, *TR)
    vue(50, 30, 3)
    lumiere((1, .94, .88), 3.6, (.45, .40, 1), 5, (.60, .75, 1), 4.5, (.075, .075, .16))
    im = photo(o, 80)
    T = Toile()
    fond_objet(T, (.34, .26, .95), 101, 1.45)
    halo(T, (.05, .0), .75, (.12, .12, .85), .5, 1.6)
    poussiere(T, 16, (.75, .85, 1), 4, .95)
    sujet(T, im, (1.0, 1.0, 2.7), (1.1, 1.5, 2.6), 1.40, .9, 1.45, .8, .7)
    eclat(T, pt((3, -14, 2), *TR), .03, (2.0, 2.3, 3.0), .8, .12)
    fini(T, "I101")


def i102():
    """Gemme de braise : goutte orange a facettes, une braise vit au centre."""
    base()
    metaux()
    gemme("feu_", (.20, .010, .000), (1.0, .20, .008), (1, .74, .22), 1.6, .045, .05, .55)
    o = [brillant([(0, -37, 0), (13, -31, 0), (24, -19, .5), (28.5, -5, 0), (25.5, 9, .5), (17, 22, 0), (8.5, 33, .5), (0, 43, 0)], 9, "feu_")]
    k = [tour_([(8.6, 30.5), (9.4, 32), (7.4, 37), (4.4, 42), (2.6, 45), (.01, 46)], "or_", 9, False)]
    for i in range(4):                                       # griffes d'or
        a = i * PI / 2 + PI / 9
        c, s = math.cos(a), math.sin(a)
        k.append(tu([(c * 8.4, s * 8.4, 33), (c * 14.6, s * 14.6, 26), (c * 21.6, s * 21.6, 16.5), (c * 23.4, s * 23.4, 13)], [2.2, 1.8, 1.4, .5], 8, "or_", 18))
    k.append(anneau3((0, 0, 50.5), (1, .25, 0), (0, 0, 1), 5.2, 1.5, "or_", 40))
    o += k
    r = np.random.default_rng(3)
    for i in range(6):
        a = r.uniform(0, 2 * PI)
        q = rock(90 + i, (4.5, 3.4, 5.5), 10, 3, .5, .85, .004, 0, M["feu_"])
        q.data.polygons.foreach_set("use_smooth", [False] * len(q.data.polygons))
        o.append(place(q, (math.cos(a) * r.uniform(33, 41), -4, math.sin(a) * r.uniform(28, 38) - 4), tuple(r.uniform(0, 360, 3))))
    TR = (((0, 0, -5), (0, 0, 8), .98), ((0, 0, 0), (-7, 0, 0), 1), ((0, 0, 0), (0, 21, 0), 1))
    tr(o, *TR)
    vue(50, 30)
    lumiere((1, .94, .84), 3.4, (1, .30, .06), 8, (1, .66, .30), 7, (.11, .07, .07))
    im = photo(o, 80)
    T = Toile()
    fond_objet(T, (.95, .30, .10), 102, 1.25)
    c = pt((0, 0, -6), *TR)
    halo(T, c, .80, (1.0, .20, .02), .5, 1.6)
    sujet(T, im, (2.3, .9, .25), (2.4, 1.4, .6), 1.2, .8, 1.0)
    d = np.hypot((X - c[0]) / .30, (Y - c[1]) / .34)
    v = np.clip(1 - np.abs(bruit(X * 5.5, Y * 5.5, 4, 7)) * 4.5, 0, 1)
    n_ = np.clip(.5 + bruit(X * 4, Y * 4, 4, 3) * 1.3, 0, 1)
    T.assombrit(np.exp(-(d / .85) ** 4) * .62 * (1 - v) * im.a)       # la braise : charbon fendu de lumiere, pris dans la pierre
    T.ajoute(np.exp(-(d / .95) ** 3) * (v ** 1.5 * 1.6 + n_ * .25) * im.a, (2.4, .80, .10))
    halo(T, c, .16, (2.2, .75, .10), .75, 1.5)
    halo(T, c, .06, (2.6, 1.7, .6), .8, 1.5)
    eclat(T, pt((-14, -20, 12), *TR), .045, (3, 2.4, 1.8), .9, .14)
    etincelles(T, 30, c, .95, FEU, 5, 95, .8, .0055, .04, 2.1)
    fini(T, "I102")


def i103():
    """Cotte de gardien : plastron de garde raye de coups."""
    base(drap=((.022, .075, .230), dict(cloth=1, lo=.30, hi=2.2)))
    metaux()
    acier("plaque_", (.190, .205, .245), .30, .24, 2.3, bump=.4, ao=10)
    cuir("leather", (.125, .054, .028))
    v = Vol((-42, -34, -64), (42, 22, 50), .62)
    Xv, Yv, Zv = v.X, v.Y, v.Z
    g = v.new()
    g.add(ell((0, 0, 14), (26, 17, 26)))
    g.add(ell((0, 0, -10), (19, 13.5, 20)), 8)
    g.add(limb([(0, 0, -22), (0, 0, -36)], [18.5, 23.5], 10, ((0, 1, 0), .72)), 5)      # les hanches s'evasent
    g.add(limb([(0, -14, 30), (0, -19.5, 6), (0, -15, -18)], [3, 4.0, 2.4]), 9)      # arete centrale
    g.add(mir(limb([(8, 0, 36), (18, 0, 35)], [8, 8.5])), 6)
    a = np.abs(Xv)
    cou = np.sqrt(Xv ** 2 + ((Zv - 47) * .95) ** 2) - 15.5
    emm = np.sqrt((a - 36.5) ** 2 + ((Zv - 15) * .74) ** 2) - 14.5
    bas = -27 - .16 * a + 5 * np.exp(-(Xv / 9) ** 2) * -1
    D = (g.D + bruit_v(v, 12, 1.2, 4) + bruit_v(v, 4, .25, 7)).astype(np.float32)
    w = v.new()
    w.D = D.copy()
    r = np.random.default_rng(3)
    for i, (x0, z0, x1, z1, p) in enumerate(((-21, 29, 12, -5, 2.0), (-14, 33, 19, 1, 2.3), (-6, 35, 23, 9, 1.7), (13, -8, 2, -24, 1.3), (-17, -6, -8, -20, 1.2))):      # balafres
        t = np.linspace(0, 1, 16)
        Q = v.onto(D, [(x0 + (x1 - x0) * u, 0, z0 + (z1 - z0) * u + 1.2 * math.sin(u * 3)) for u in t], (0, -1, 0), .5, 45)
        w.sub(limb([tuple(q) for q in Q], list(p * np.sin(np.clip(t, .03, .97) * PI) ** .6 + .05), 16), .35)
    for x, z in ((14, 20), (-10, 4), (9, -14), (-18, 16)):   # bosses enfoncees
        c = v.onto(D, [(x, 0, z)], (0, -1, 0), 4.5, 45)[0]
        w.sub(ell(tuple(c), 5.6), 2.5)
    F = w.D.astype(np.float32)
    R = np.maximum(np.maximum(-cou, -emm), np.maximum(bas - Zv, Yv - 11))
    o = [v.mesh(plate(F, -1.8, .7, B(v, R), .7).astype(np.float32), M["plaque_"], 60000)]
    o.append(plaque(v, D, -4.2, -2.4, np.maximum(np.maximum(-cou, -emm), bas - Zv), "leather", 8000))
    o.append(v.mesh(smax(bead(D - .5, B(v, np.maximum(-cou, -emm)), 1.7), B(v, np.maximum(bas - Zv, Yv - 10)), .4).astype(np.float32), M["laiton"], 14000))
    o.append(filet(v, D, .7, Zv - bas - .8, 1.6, "laiton", 7000, Yv - 10))
    J = v.full(limb([(0, 0, -20), (0, 0, -62)], [19.5, 28.5], 14, ((0, 1, 0), .72)))
    for i in range(3):                                       # tassettes : trois lames sous la taille
        z0 = -24 - i * 7.0
        Q = (J - .9 - (2 - i) * .55).astype(np.float32)
        q = Zv - z0 + .16 * a - 4.2 * np.exp(-(Xv / 9) ** 2) * -1
        o.append(plaque(v, Q, -.6, .9, np.maximum(np.maximum(q, -q - 8.6), Yv - 7), "plaque_", 7000, .6))
        o.append(filet(v, Q, 1.0, q + 7.8, .75, "laiton", 4000, Yv - 7))
    for s in (1, -1):                                        # sangles d'epaule et rivets
        o.append(ruban([(s * 17, -14.5, 25), (s * 19, -12.5, 36), (s * 18.5, -4, 43.5), (s * 17.5, 7, 43), (s * 16, 14, 34)], (1, 0, 0), [4.4] * 5, "leather", None, 40, 9, 2.0))
        o.append(place(C5.boucle((0, 0, 0), 5.4, 4.2, "laiton", 0, 0, 1.2), (s * 18, -15.6, 31), (-28, 0, 0)))
        for x, z in ((20.8, 1), (17.5, -10), (18.0, -21), (10, 29.5)):
            P = v.onto(D, [(s * x, 0, z)], (0, -1, 0), 1.0, 45)[0]
            o.append(perle(P, 1.7, "laiton", 2))
    for k in (0,):                                           # insigne de garde : un ecu a la tour, use
        T_ = [(-5.5, -4), (0, -9), (5.5, -4), (6, 5), (-6, 5)]
        P = v.onto(D, [(-12.5, 0, 14)], (0, -1, 0), 1.2, 45)[0]
        k_ = relief(T_, 1.4, "laiton", .8, .4, faces=2500)
        o.append(place(k_, tuple(P), (-6, 0, -26)))
    TR = (((0, 0, 4), (0, 0, 0), .94), ((0, 0, 0), (4, 0, -22), 1), ((0, 0, 0), (0, -6, 0), 1))
    tr(o, *TR)
    vue(49, 30, 3)
    lumiere((1, .95, .87), 3.9, (1, .68, .38), 7, (.45, .72, 1), 8, (.115, .125, .155))
    im = photo(o, 72)
    T = Toile()
    fond_objet(T, (.50, .60, .42), 103, 1.4)
    sujet(T, im, (2.0, 1.3, .8), (.9, 1.5, 2.4), 1.5, .85, 1.3)
    eclat(T, pt((4, -20, 10), *TR), .035, (2.8, 2.7, 2.6), .7, .12)
    fini(T, "I103")


# ================================================================== 104 a 108
def i104():
    """Targe de glace : petit bouclier rond taille dans la glace, cercle de fer."""
    base()
    metaux()
    acier("fer", (.105, .108, .128), .40, .26, 2.7, bump=.5, ao=9)
    gemme_fendue("glace", (.008, .070, .17), (.07, .36, .66), (.80, .96, 1), (.70, .92, 1), .95, .040, .026, 1.8, 3.0, .07)
    gemme("givre", (.03, .20, .34), (.26, .68, .92), (.95, 1, 1), 1.1, .07, .10, .6)
    d = brillant([(33, 0, 0), (28.5, 6.5, .5), (20, 11, 0), (11, 14, .5), (0, 15, 0)], 11, "glace")
    o = [place(d, (0, 0, 0), (90, 0, 0))]
    o.append(tour_([(30.5, -3), (37, -3.6), (40, -1.4), (40, 2.6), (37, 5.4), (32.5, 5.0), (30.5, 1.5)], "fer", 96, True, "y", bosse=.6, cap=False))
    for r, y in ((32.4, -5.3), (38.6, -4.2)):
        o.append(anneau3((0, y, 0), (1, 0, 0), (0, 0, 1), r, .75, "fer", 97))
    for i in range(12):
        a = i * PI / 6 + .13
        o.append(perle((math.cos(a) * 35.4, -5.4, math.sin(a) * 35.4), (2.2, 1.6, 2.2), "vif_", 3))
    for i in range(4):                                       # pattes de fer qui tiennent la glace
        a = i * PI / 2 + PI / 4
        u, t = np.array((math.cos(a), 0, math.sin(a))), np.array((-math.sin(a), 0, math.cos(a)))
        o.append(ruban([u * 34 + (0, -5, 0), u * 28 + (0, -8.2, 0), u * 20 + (0, -12.4, 0), u * 11 + (0, -15.6, 0)], t, [4.4, 3.4, 2.6, 3.4], "fer", None, 40, 7, 1.8))
        o.append(perle(u * 25 + (0, -11.6, 0), (1.7, 1.3, 1.7), "vif_", 2))
    o.append(tour_([(8.0, 12), (12.6, 13), (13.2, 15.4), (11.8, 18), (9.6, 18.6), (8, 17)], "fer", 40, True, "y", bosse=.4, cap=False))
    o.append(place(brillant([(9.8, 14, 0), (8.6, 20, .5), (4.2, 28, 0), (0, 34, .5)], 7, "givre"), (0, 0, 0), (90, 0, 0)))
    r = np.random.default_rng(6)
    for i in range(17):                                      # la glace gagne sur le fer
        a = math.radians((28, 34, 40, 46, 52, 58, 64, 47, 40, 205, 212, 219, 226, 232, 222, 214, 208)[i])
        u = np.array((math.cos(a), 0, math.sin(a)))
        o.append(cristal(tuple(u * r.uniform(32, 36) + (0, -4 - r.uniform(0, 3), 0)), r.uniform(1.8, 3.4), r.uniform(9, 19) * (1.25 if i < 9 else .9), (r.uniform(10, 55), math.degrees(PI / 2 - a) + r.uniform(-24, 24), 0), 3, "givre"))
    for i in range(9):                                       # stalactites
        x = -22 + i * 5.4
        z = -math.sqrt(max(0, 38 ** 2 - x * x))
        l = r.uniform(7, 17)
        o.append(tu([(x, -2, z + 2), (x + .4, -2, z - l * .5), (x, -2, z - l)], [r.uniform(1.8, 2.8), 1.2, .1], 8, "givre", 14))
    TR = (((0, 0, 1), (0, 0, 0), 1.0), ((0, 0, 0), (0, 0, -24), 1), ((-1, 0, 2), (8, 0, 0), 1))
    tr(o, *TR)
    vue(50, 30, 2)
    lumiere((1, .98, .95), 3.6, (.30, .68, 1), 8, (.75, .92, 1), 8, (.10, .13, .165))
    im = photo(o, 80)
    T = Toile()
    fond_objet(T, (.34, .46, .60), 104, 1.45)
    r = np.random.default_rng(9)
    for i in range(46):                                      # neige chassee par le vent
        p = r.uniform(-1, 1, 2)
        l = r.uniform(.01, .05)
        q, *_ = trait([p, p + np.array((l, -l * .4))], [.003, r.uniform(.004, .010)], 4)
        T.ajoute(np.clip(q, 0, 1) * r.uniform(.2, .8), (.75, 1.0, 1.25))
    sujet(T, im, (.8, 1.7, 2.6), (1.6, 2.1, 2.6), 1.4, .8, 1.15)
    fumee(T, sstep(-.60, -1.05, Y + .14 * bruit(X * 2, Y * 2, 3, 2)) * .8, (.010, .022, .034), (.42, .62, .78), 6, 2.4, (-.3, .9), .6)
    eclat(T, pt((2, -34, 3), *TR), .05, (2.2, 2.8, 3.0), .9, .16)
    fini(T, "I104")


def i105():
    """Cendre de four : motte de cendre rouge dans une louche de fer."""
    base()
    metaux()
    acier("fer", (.100, .102, .118), .44, .26, 2.7, bump=.6, ao=10)
    lave("braise", (.060, .034, .030), (1, .17, .025), .070, .085, 8.0, .9, 0, 2.0, 1.0, .55)
    mk("cendre_", (.300, .270, .260), .95, lo=.3, hi=1.7, bump=1.0, bump_scale=.4, ao=5)
    bois_("bois", (.170, .085, .036))
    v = Vol((-34, -30, -24), (34, 30, 12), .6)
    g = v.new()
    g.add(ell((0, 0, 2), (27, 27, 23)))
    g.add(ell((-24, -9, 0), (10, 8, 7)), 5)                  # bec verseur
    g.sub(ell((0, 0, 4), (23.5, 23.5, 21)), .8)
    g.sub(ell((-24, -9, 4), (9, 6, 6)), 3)
    D = smax(g.D, v.Z - 3.0 + .8 * np.sin(np.arctan2(v.Y, v.X) * 3), 1.0) + bruit_v(v, 7, .8, 3)
    o = [v.mesh(D.astype(np.float32), M["fer"], 22000)]
    a = np.linspace(0, 2 * PI, 90)
    o.append(tu(np.stack([np.cos(a) * 25.4, np.sin(a) * 25.4, 3 - .8 * np.sin(a * 3)], 1)[10:78], 1.5, 9, "fer"))
    o.append(tu([(24, 0, 0), (34, 0, 3), (46, 0, 8), (64, 0, 11), (72, 0, 12)], [4.0, 3.2, 2.8, 3.0, 3.2], 6, "fer", 40, False))      # manche forge, puis poignee de bois
    o.append(H.limb([(70, 0, 11.8), (84, 0, 13), (100, 0, 13.6)], [4.0, 4.9, 4.4], "bois", 16, 30, .4))
    for x in (71, 99):
        o.append(tour_([(.01, -2), (5.2, -1.6), (5.6, 0), (5.2, 1.6), (.01, 2)], "laiton", 24, True, "x", (x, 0, 11.9 if x < 80 else 13.5)))
    o.append(anneau3((105, 0, 14), (1, 0, .2), (0, 1, 0), 4.6, 1.2, "fer", 30))
    for x in (28, 33):
        o.append(perle((x, -3.4, 2.5 + (x - 28) * .3), 1.6, "vif_", 2))
    B_ = []
    for i, (x, y, z, s, sd) in enumerate(((-1, 1, 6, 33, 4), (-13, -9, 3, 20, 5), (13, -8, 3, 21, 6), (12, 11, 4, 20, 7), (-14, 10, 3, 18, 8), (0, -16, 0, 16, 9), (-25, -10, 0, 9, 10))):
        q = place(rock(40 + sd, (s, s * .95, s * .82), 22, 5, .55, .95, .05, .06, M["braise"]), (x, y, z), (sd * 40, sd * 70, sd * 31))
        B_.append(displace_(q, 1.0, 5, sd))
    r = np.random.default_rng(3)
    for i in range(40):                                      # cendre et grains
        a, q = r.uniform(0, 2 * PI), r.uniform(4, 22)
        B_.append(place(rock(100 + i, (3.4, 3.0, 2.6), 8, 2, .5, .9, .04, .06, M["cendre_" if i % 3 else "braise"]), (math.cos(a) * q, math.sin(a) * q, 3 + (22 - q) * .22 + r.uniform(0, 2)), tuple(r.uniform(0, 360, 3))))
    TR = (((-17, 0, -2), (0, 0, 0), .84), ((0, 0, 0), (0, 0, -8), 1), ((0, 0, 0), (38, 0, 0), 1), ((0, 0, -2), (0, 30, 0), 1))
    tr(o + B_, *TR)
    c3 = place_pts(np.array([(0., 0, 22)]), *TR)[0]
    point(c3, (1, .26, .04), 60, 6)
    vue(52, 30)
    lumiere((1, .95, .90), 3.4, (1, .36, .10), 6, (.55, .74, 1), 8, (.105, .115, .145))
    im = photo(o + B_, 72)
    T = Toile()
    fond_objet(T, (.32, .42, .58), 105, 1.45)
    c = pt((-1, 1, 12), *TR)
    halo(T, c + (0, .12), .62, (.95, .16, .03), .65, 1.5)
    ROUGE_ = [(0, (.02, .002, .001)), (.3, (.45, .035, .01)), (.6, (1.5, .22, .03)), (.85, (2.6, .85, .14)), (1, (3.0, 1.9, .7))]
    fumee(T, np.exp(-((X - c[0] - .10 * np.sin(Y * 4)) / (.18 + .20 * np.clip(Y - c[1], 0, 1))) ** 2) * sstep(c[1] - .05, c[1] + .25, Y) * .85, (.035, .018, .018), (.42, .24, .20), 5, 2.6, (-.3, -.9), .75)
    sujet(T, im, (2.0, .8, .35), (1.0, 1.5, 2.3), 1.45, .8, 1.15)
    feu(T, langues(c + (0, .02), 92, 9, .36, .060, .55, 4, .25, .26), ROUGE_, 6, .05, .75, 3.0, .6, .5, .75)
    halo(T, c, .28, (1.7, .30, .05), .45, 1.5)
    etincelles(T, 44, c, 1.15, (1, .32, .08), 5, 95, .55, .006, .035, 2.4)
    fini(T, "I105")


def i106():
    """Plaque ailee : petite plaque d'armure, deux ailes d'argent."""
    base()
    metaux()
    acier("plaque_", (.150, .165, .215), .28, .26, 2.5, edge=2.5, bump=.35, ao=9)
    gemme("ciel_", (.004, .10, .30), (.05, .52, 1), (.80, .97, 1), 2.0)
    o = []
    for s in (1, -1):
        L_ = []
        for k in range(8):                                   # remiges
            t = k / 7
            L_.append(plume_((s * (11 + t * 3), 12 - t * 20), 66 - 88 * t, 52 - 22 * abs(t - .28) - 8 * t, 5.8, None, None, 3.0 + k * .7, mat="argent", ep=1.0, courbe=.12, sens=1))
            e = math.radians(66 - 88 * t)
            l = 52 - 22 * abs(t - .28) - 8 * t
            u, w = np.array((math.cos(e), math.sin(e))), np.array((-math.sin(e), math.cos(e)))
            a = np.array((11 + t * 3, 12 - t * 20))
            L_.append(tu(en3([a, a + u * l * .35 - w * l * .065, a + u * l * .72 - w * l * .05, a + u * l * .93 + w * l * .08], 1.8 + k * .7), [.8, .7, .5, .15], 6, "vif_", 20))
        for k in range(6):                                   # deux rangs de couvertures
            t = k / 5
            L_.append(plume_((9 + t * 4, 12 - t * 17), 76 - 100 * t, 30 - 6 * t, 5.4, None, None, .5 + k * .4, mat="argent", ep=1.1, courbe=.12))
            L_.append(plume_((8 + t * 4, 11 - t * 14), 84 - 108 * t, 18 - 4 * t, 4.6, None, None, -1.8 + k * .3, mat="vif_", ep=1.1, courbe=.12))
        if s < 0:
            for q in L_:                                     # miroir : on retourne les faces
                P = getV(q)
                P[:, 0] *= -1
                setV(q, P)
                q.data.flip_normals()
            for q in L_[:16:2]:
                P = getV(q)
                P[:, 0] += 0
                setV(q, P)
        else:
            pass
        # les plumes de la premiere boucle partent de s*x : ramene du cote droit avant le miroir
        o += L_
    pts = np.array([(0, 23), (7, 20), (15, 23.5), (18.5, 15), (17, 2), (11, -14), (0, -30), (-11, -14), (-17, 2), (-18.5, 15), (-15, 23.5), (-7, 20)], float)
    v = Vol((-24, -14, -36), (24, 12, 30), .42)
    g = v.new()
    g.add(ell((0, 4, -2), (30, 14, 44)))
    g.add(limb([(0, -8, 22), (0, -11.4, 0), (0, -7, -28)], [2.0, 2.4, 1.0]), 5)
    D = (g.D + bruit_v(v, 6, .5, 4)).astype(np.float32)
    R = np.broadcast_to(poly(v, pts), v.n)
    o.append(v.mesh(plate(D, -3, .8, R, .7).astype(np.float32), M["plaque_"], 22000))
    o.append(plaque(v, D, .2, 2.6, np.maximum(R, -R - 3.6), "or_", 16000, .9))
    q = np.abs(v.X) * .9 + np.abs(v.Z - 3) * .55 - 8.5        # filets d'or autour de la gemme
    o.append(filet(v, D, .9, q, .6, "or_", 4000))
    for x, z in ((0, 19), (12.5, 18.5), (-12.5, 18.5), (0, -24), (9.4, -10), (-9.4, -10)):
        o.append(perle(v.onto(D, [(x, 0, z)], (0, -1, 0), 1.9)[0], 1.35, "vif_", 2))
    o += taillee(5.6, 4.2, "ciel_", 8, (0, -12.8, 3), "or_", tourne=22.5)
    TR = (((0, 0, 1), (0, 0, 0), .96), ((0, 0, 0), (6, 0, -14), 1), ((0, 0, -4), (0, -10, 0), 1))
    tr(o, *TR)
    vue(50, 30)
    lumiere((1, .96, .90), 3.8, (1, .80, .50), 7, (.60, .74, 1), 8, (.115, .125, .16))
    im = photo(o, 72)
    T = Toile()
    fond_objet(T, (.60, .46, .74), 106, 1.35, (0, .25))
    halo(T, (0, .20), .70, (.60, .40, .75), .5, 1.6)
    rayons(T, (0, .15), (.75, .60, .95), .35, 4, 5, 1.0)
    sujet(T, im, (2.0, 1.6, 1.1), (1.3, 1.5, 2.4), 1.45, .85, 1.15)
    p = pt((0, -14, 3), *TR)
    halo(T, p, .13, (.2, 1.0, 2.2), .6, 1.4)
    eclat(T, pt((26, -2, 50), *TR), .035, (2.6, 2.6, 3.0), .8, .12)
    fini(T, "I106")


def i107():
    """Bracelet de cristal : quartz rose sur argent, le coeur de pierre bat."""
    base()
    metaux()
    gemme("quartz", (.20, .012, .060), (.95, .16, .36), (1, .84, .90), 1.25, .055, .09, .65)
    gemme("coeur_g", (.30, .004, .050), (1, .06, .24), (1, .76, .84), 1.9, .06, .06, .5)
    R, o = 31, []
    for z in (-6.2, 6.2):
        o.append(anneau3((0, 0, z), (1, 0, 0), (0, 1, 0), R, 1.7, "argent", 120, 10))
        o.append(anneau3((0, 0, z * 1.32), (1, 0, 0), (0, 1, 0), R + .6, .8, "argent", 120, 8))
    o.append(lathe([(R - 1.6, -6), (R - .6, -6), (R - .6, 6), (R - 1.6, 6), (R - 1.6, -6)], 90, M["argent"], cap=False))
    n = 17
    r = np.random.default_rng(4)
    for i in range(1, n):
        a = -PI / 2 + i * 2 * PI / n
        c, s = math.cos(a), math.sin(a)
        k = 1 + .30 * (abs(((a + PI / 2 + PI) % (2 * PI)) - PI) / PI < .5) + .15 * (i % 2)
        q = brillant([(5.2, 0, 0), (5.8, 2.4, .5), (3.6, 5.6, 0), (0, 7.4, .5)], 6, "quartz")
        setV(q, getV(q) * (1.0, 1.18, k))
        place(q, (0, 0, 0), (0, 90, 0))
        o.append(place(q, (c * (R + .2), s * (R + .2), 0), (0, 0, math.degrees(a))))
        for z in (-1, 1):                                    # griffes
            o.append(tu([(c * R, s * R, z * 7), (c * (R + 4.6), s * (R + 4.6), z * 6.4), (c * (R + 6.0), s * (R + 6.0), z * 3.6)], [1.3, 1.1, .5], 7, "argent", 10))
        b = a + PI / n
        o.append(perle((math.cos(b) * (R + 1.8), math.sin(b) * (R + 1.8), 0), 1.6, "argent", 2))
    h = relief(coeur_2d(.98), 8.5, "coeur_g", .95, .42, faces=9000, base_=1.0)       # le coeur a facettes, en facade
    place(h, (0, -R - 5.5, 1.5))
    hb = coeur_2d(1.10, 80)
    o.append(h)
    o.append(tu(en3(np.r_[hb, hb[:1]] + (0, 1.2), -R - 5.0), 1.7, 9, "argent", 160))
    for i in range(0, 80, 8):
        o.append(perle((hb[i][0] * 1.10, -R - 5.4, hb[i][1] * 1.10 + 1.3), 1.25, "argent", 2))
    TR = (((0, 0, 0), (0, 0, 16), 1.08), ((0, 0, 0), (34, 0, 0), 1), ((-1, 0, 4), (0, -14, 0), 1))
    tr(o, *TR)
    vue(50, 30)
    lumiere((1, .96, .96), 3.5, (1, .28, .48), 7, (1, .76, .90), 7, (.13, .10, .125))
    im = photo(o, 80)
    T = Toile()
    fond_objet(T, (.80, .24, .44), 107, 1.25)
    c = pt((0, -R - 12, 1), *TR)
    halo(T, c, .80, (.85, .10, .30), .5, 1.6)
    for k, op in ((2.0, .80), (2.9, .50), (3.9, .28)):       # l'onde du battement
        q = coeur_2d(1.0, 90) / 17 * .30 * k
        a = math.radians(14)
        q = q @ np.array(((math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a)))) + c + (0, .02)
        D = distance(q, .2)
        T.ajoute((np.exp(-(D / .010) ** 2) * .9 + np.exp(-D / .05) * .35) * op, (1.6, .26, .55))
    sujet(T, im, (2.3, .8, 1.2), (2.4, 1.6, 2.1), 1.35, .8, 1.1)
    halo(T, c, .26, (1.7, .20, .55), .50, 1.5)
    eclat(T, c + (-.10, .10), .045, (3, 2.3, 2.6), .9, .15)
    etincelles(T, 18, c, .95, (1, .45, .65), 5, None, .5, .005, .03, 1.8, .4)
    fini(T, "I107")


def i108():
    """Cendres du destin : urne ouverte, les cendres incandescentes montent."""
    base(braise_=((1.0, .42, .07), dict(glow=1, hi=2.0)))
    metaux()
    mk("urne", (.026, .020, .070), .30, lo=.30, hi=2.4, edge=1.8, bump=.35, scale=.09, cavity=.95, ao=9)
    lave("cendre_f", (.10, .070, .075), (1, .30, .05), .16, .10, 7.0, .95, 0, 1.0, 1.0, .5)
    prof = [(.01, -40), (12, -40), (13.5, -38), (11, -35), (9.5, -32), (14, -27), (23, -17), (27.5, -5), (26, 6), (19.5, 15), (13.5, 20), (12.8, 23), (15.5, 26), (18, 27.5), (18, 29.5), (15.8, 30), (13.0, 27.5), (11.0, 23), (12, 18), (.01, 17)]
    q = spline([(a, b, 0) for a, b in prof[1:12]], 60)[:, :2]
    P_ = [prof[0]] + [tuple(p) for p in q] + prof[12:]
    o = [bosse_(lathe(P_, 72, M["urne"]), .35, 5, 3)]
    for z, r, h in ((-37.6, 13.2, 1.5), (21.4, 13.6, 1.5), (28.4, 18.4, 1.6), (9, 24.6, 1.0), (-14, 25.0, 1.0)):
        o.append(bague(z, r, h, "or_", 60))
    for i in range(14):                                      # frise d'or en flammes sur la panse
        a = i * 2 * PI / 14
        f = lambda da, z, k=1.0: (math.cos(a + da) * (float(np.interp(z, [-14, -5, 6, 9], [25.0, 27.8, 26.4, 24.6])) + .4), math.sin(a + da) * (float(np.interp(z, [-14, -5, 6, 9], [25.0, 27.8, 26.4, 24.6])) + .4), z)
        o.append(tu([f(-.16, -12.5), f(-.13, -7), f(.02, -3), f(-.03, 2), f(.05, 6.5)], [1.5, 1.7, 1.3, .9, .2], 7, "or_", 18))
        o.append(tu([f(.16, -12.5), f(.13, -8), f(.10, -5), f(.14, -1)], [1.2, 1.1, .8, .1], 7, "or_", 12))
    for s in (1, -1):                                        # anses
        o.append(tu([(s * 14, 0, 19), (s * 24, 0, 25), (s * 33, 0, 19), (s * 34, 0, 8), (s * 27.5, 0, 2)], [2.2, 2.2, 2.4, 2.2, 2.6], 12, "or_", 40))
        o.append(perle((s * 31, 0, 23.5), 2.6, "or_", 3))
    o.append(bosse_(place(ico(4, M["cendre_f"]), (0, 0, 20), (0, 0, 0), (13, 13, 8)), 1.6, 3, 5))
    TR = (((0, 0, -13), (0, 0, 14), .86), ((0, 0, 0), (17, 0, 0), 1), ((-5, 0, -5), (0, 13, 0), 1))
    tr(o, *TR)
    c = tour_([(.01, -2), (14, -2), (16.5, -.5), (16, 1.5), (10, 5), (5, 7.5), (4, 9), (.01, 9)], "urne", 48, bosse=.3)       # couvercle pose contre l'urne
    k = [c, bague(-.4, 16.4, 1.5, "or_", 48), tour_([(3.6, 8), (4.8, 9.5), (3.2, 12), (4.8, 15), (3.0, 18), (.01, 19)], "or_", 24)]
    tr(k, ((0, 0, 0), (62, 0, 0), .84), ((0, 0, 0), (0, 0, 24), 1), ((34, -8, -36), (0, 14, 0), 1))
    point(place_pts(np.array([(0., -6, 36)]), *TR)[0], (1, .40, .08), 34, 5)
    vue(52, 30)
    lumiere((1, .95, .92), 3.4, (1, .50, .16), 7, (.60, .58, 1), 8, (.095, .09, .16))
    im = photo(o + k, 72)
    T = Toile()
    fond_objet(T, (.40, .28, .66), 108, 1.45)
    c = pt((0, 0, 28), *TR)
    halo(T, c + (0, .2), .65, (1.1, .34, .05), .55, 1.5)
    V_ = [[c, c + (.10, .22), c + (-.10, .48), c + (.12, .74), c + (.00, 1.0)], [c, c + (-.16, .20), c + (-.30, .46), c + (-.16, .72), c + (-.42, .98)], [c, c + (.20, .18), c + (.36, .40), c + (.30, .66), c + (.58, .86)]]
    for i, p in enumerate(V_):                               # volutes de cendre, tisons dedans
        dx, dy = bruit(X * 2.2, Y * 2.2, 3, i) * .12, bruit(X * 2.2, Y * 2.2, 3, i + 5) * .12
        g_ = np.random.default_rng(30 + i)
        Q = spline(np.c_[np.asarray(p, float), np.zeros(len(p))], 30)[:, :2]
        L_ = [(p, [.08, .13, .15, .12, .01])]
        for _ in range(6):                                   # volutes qui se detachent de la colonne
            k_ = int(g_.uniform(4, 25))
            d_ = Q[min(29, k_ + 3)] - Q[k_]
            d_ = d_ / (np.linalg.norm(d_) + 1e-6)
            n_ = np.array((-d_[1], d_[0])) * g_.choice((-1, 1))
            z = g_.uniform(.14, .28)
            L_.append(([Q[k_], Q[k_] + n_ * z * .5 + d_ * z * .3, Q[k_] + n_ * z * .8 + d_ * z * .9, Q[k_] + n_ * z * .45 + d_ * z * 1.4], [.08, .065, .04, .003]))
        feu(T, L_, [(0, (.200, .095, .080)), (.25, (.125, .060, .056)), (.55, (.060, .032, .036)), (1, (.026, .015, .020))], 40 + i, .11, 1, 2.2, .30, 0, .90)
        I, t, s_ = trait(p, [.07, .11, .11, .09, .03], 26, dx, dy)
        J = np.clip(I, 0, 1) * np.clip(.15 + 2.2 * bruit(X * 13, Y * 13, 4, 7 + i), 0, 1) * (1 - .70 * t)
        T.ajoute(rampe(np.clip(flou(J, 1) * 1.15, 0, 1), FEU) * (J ** 1.2)[..., None] * .95)
    r = np.random.default_rng(8)
    for _ in range(46):                                      # flocons de cendre
        t = r.uniform(.1, 1)
        p = c + np.array((r.normal() * (.10 + .30 * t), t * 1.05))
        a, z = r.uniform(0, PI), r.uniform(.007, .020)
        d = np.hypot((X - p[0]) * math.cos(a) + (Y - p[1]) * math.sin(a), 1.9 * (-(X - p[0]) * math.sin(a) + (Y - p[1]) * math.cos(a))) / z
        T.couvre((.055, .036, .040), sstep(1.15, .8, d) * .9)
        T.ajoute(np.exp(-((d - .95) / .22) ** 2) * (1 - t) * .9, (1.6, .45, .06))
    sujet(T, im, (2.0, 1.0, .5), (1.3, 1.3, 2.4), 1.45, .8, 1.15)
    feu(T, langues(c + (0, -.03), 92, 8, .34, .060, .45, 4, .25, .13), FEU, 6, .05, .75, 3.0, .6, .5, .8)
    halo(T, c, .20, (2.0, .8, .14), .6, 1.5)
    etincelles(T, 60, c, 1.15, FEU, 5, 92, .55, .0065, .025, 2.6)
    fini(T, "I108")


# ================================================================== Majeurs : 109 a 111
def sabre(l=100, c=14, w=4.6, mat="vif_", met="or_", gem="gemg", cuir_="leather", ep=2.2, dents=(), lg=27, garde=11, filet_=True):
    """Sabre fin et courbe, fil a gauche, face a nous ; la garde est a z = 0. Rend (objets, axe, normale, a, b)."""
    ch = [(0, 5), (-c * .16, l * .34), (c * .06, l * .70), (c, l)]
    L, P, N, a, b = lx(ch, [w * .55, w * .50, w * .42, .1], [w * .72, w * .95, w * 1.15, .1], [ep, ep * .85, ep * .6, .1], mat, 70, True, dents)
    o = [L]
    if filet_:
        o.append(filx(P, N, -a * .05, .55, met, .02, .72, -ep * .72))
    for s in (1, -1):                                        # quillons en croissant
        o.append(tu([(0, 0, 0), (s * garde * .5, -.8, 1.6), (s * garde, -.4, s * -2.4), (s * garde * 1.35, 0, s * -7 + 1)], [2.6, 2.1, 1.6, .15], 9, met, 26))
        o.append(tu([(s * 1.6, -1, 2), (s * 4.6, -1, 7), (s * 2.6, -1, 13)], [1.6, 1.2, .1], 8, met, 18))
    o.append(tour_([(.01, -4), (3.6, -4), (4.8, -1.5), (4.4, 1.5), (3.2, 4), (.01, 5)], met, 28))
    o += taillee(3.0, 2.4, gem, 8, (0, -3.6, 0), met)
    o.append(manche(-lg, -3, 2.9, cuir_, 90, .85, .17, .9))
    o.append(bague(-lg, 3.4, 1.3, met))
    o.append(goutte((0, 0, -lg - 5), 3.8, 7, gem, (180, 0, 0)))
    for i in range(3):
        a_ = i * 2 * PI / 3 + .5
        u = np.array((math.cos(a_), math.sin(a_)))
        o.append(tu([(u[0] * 2.6, u[1] * 2.6, -lg - 1), (u[0] * 4.6, u[1] * 4.6, -lg - 6), (u[0] * 1.8, u[1] * 1.8, -lg - 11)], [1.1, 1.0, .2], 7, met, 12))
    return o, P, N, a, b


def danseuse(p, s, miroir=1, sd=0):
    """Silhouette de danseuse aux deux lames, peinte ; rend le masque du corps et celui des lames."""
    q = lambda *L: [np.asarray(p, float) + np.array((x * miroir, y)) * s for x, y in L]
    m = np.zeros((S, S), np.float32)
    n = bruit(X * 3, Y * 3, 3, sd) * .03
    for P_, w in (((( .02, .50), (-.01, .34), (.03, .20)), (.055, .042, .070)), (((.03, .22), (.16, .00), (.10, -.24), (.17, -.46)), (.070, .050, .030, .010)), (((.03, .22), (-.22, .16), (-.38, -.04), (-.50, -.10)), (.066, .046, .026, .008)),
                  (((.02, .48), (.20, .55), (.36, .72)), (.032, .024, .015)), (((.01, .48), (-.18, .46), (-.32, .30)), (.032, .024, .015)), (((.01, .50), (.015, .57)), (.024, .028)),
                  (((.02, .68), (-.10, .72), (-.24, .64), (-.38, .70)), (.040, .038, .024, .004)), (((.05, .20), (-.10, .02), (-.24, -.20), (-.46, -.32)), (.060, .11, .09, .01)), (((.04, .20), (.04, -.02), (-.06, -.22)), (.070, .08, .01))):
        m = np.maximum(m, sstep(-.02, .22, trait(q(*P_), np.array(w) * s, 16, n * s, n * s)[0]))
    m = np.maximum(m, sstep(1.05, .85, np.hypot(X - q((.03, .64))[0][0], (Y - q((.03, .64))[0][1]) / 1.15) / (.056 * s)))
    l = np.zeros((S, S), np.float32)
    for P_ in (((.36, .72), (.52, .92), (.60, 1.20)), ((-.32, .30), (-.56, .26), (-.82, .38))):
        l = np.maximum(l, np.clip(trait(q(*P_), np.array((.012, .016, .002)) * s, 14)[0], 0, 1))
    return m, l


def i109():
    """Danseuse d'ombre : deux sabres fins croises, silhouettes fantomes qui dansent derriere."""
    base()
    metaux()
    mk("lame_", (.260, .235, .360), .20, 1.0, lo=.30, hi=2.1, edge=2.4, cool=.2, scale=.09, bump=.12, streak=(1, 1, .2))
    gemme("gemg", (.10, .01, .25), (.62, .16, 1), (.95, .82, 1), 2.4)
    cuir("leather", (.060, .022, .090), hi=2.6)
    A = sabre(104, 15, 5.4, "lame_")[0]
    s2, P, N, a, b = sabre(104, 15, 5.4, "lame_")
    B_ = s2
    for q in B_:                                             # le second est l'image du premier
        V = getV(q)
        V[:, 0] *= -1
        setV(q, V)
        q.data.flip_normals()
    TA = (((0, -5, -40), (0, 0, 0), 1.0), ((-1, 0, 2), (0, 37, 0), .98))
    TB = (((0, 5, -40), (0, 0, 0), 1.0), ((1, 0, 2), (0, -37, 0), .98))
    tr(A, *TA)
    tr(B_, *TB)
    vue(52, 30)
    lumiere((1, .95, 1), 3.6, (.68, .34, 1), 9, (1, .72, .95), 8, (.10, .09, .15))
    im = photo(A + B_, 80)
    T = Toile()
    VIO = (.62, .28, 1)
    fond_rare(T, VIO, 109, (0, .05), .80, "spirale", (.30, .22, .85), .55)
    fumee(T, sstep(-.40, -1.0, Y + .16 * bruit(X * 2, Y * 2, 3, 2)) * .95, (.010, .005, .025), (.24, .12, .46), 6, 2.2, (-.3, .9), .85)
    for p, s, mi, op, c in (((-.60, -.12), .92, -1, .62, (.36, .24, 1)), ((.60, -.12), .92, 1, .62, (.78, .22, .95)), ((.0, -.16), 1.12, 1, .95, (.62, .30, 1))):
        m, l = danseuse(p, s, mi, 3)
        T.ajoute(np.clip(flou(m, 12) - m * .5, 0, 1) * op * .9, tuple(COL(c) * 1.3))
        T.couvre(COL(c) * (.05 + .30 * np.clip(.5 + bruit(X * 3, Y * 3 - 1, 4, 5) * 1.4, 0, 1))[..., None], m * op * .92)
        T.ajoute(np.clip(m - flou(decale(m, -4, 4), 3), 0, 1) * op, tuple(COL(c) * 2.0 + .25))
        T.ajoute(l * op, (1.5, 1.0, 2.2))
    for dx, op in ((-.10, .20), (.10, .20)):
        echo(T, im, dx, -.02, (.55, .24, 1), op, 1.0, 3, .5)
    sujet(T, im, (1.5, .9, 2.7), (2.3, 1.4, 2.4), 1.4, .8, 1.15)
    c = proj(place_pts(np.array([(0., -6, 41)]), *TA))[0]
    eclat(T, (0, c[1]), .07, (2.6, 1.8, 3.0), .9, .26, 45)
    for t_, m_ in ((TA, 1), (TB, -1)):
        halo(T, pt((0, -7, 0), *t_), .09, (1.0, .35, 2.0), .7, 1.4)
        q = proj(place_pts(np.c_[P[:, 0] * m_, np.zeros(len(P)), P[:, 1]], *t_))
        eclat(T, q[-1], .035, (2.4, 2.0, 3.0), .8, .11)
    etincelles(T, 30, (0, 0), 1.1, (.75, .45, 1), 5, None, .5, .005, .035, 2.0, .3)
    fini(T, "I109")


def i110():
    """Canon du guetteur : long canon a lunette, la bobine jaune charge le coup."""
    base(bob=((1.0, .70, .07), dict(glow=1, hi=2.4)), coeur=((1.0, .88, .35), dict(glow=1, hi=2.6)))
    metaux()
    acier("canon", (.075, .100, .150), .30, .28, 2.8, edge=2.5, bump=.35, ao=9)
    bois_("bois", (.120, .052, .030))
    gemme("lentille", (.10, .05, .0), (1, .62, .05), (1, .97, .72), 2.2)
    o = []
    o.append(tour_([(.01, 2), (6.2, 2), (6.2, 16), (5.0, 17), (5.0, 56), (6.0, 57), (5.4, 60), (4.6, 62), (4.4, 84), (6.6, 86), (7.2, 89), (7.2, 99), (6.2, 101.5), (4.0, 101.5), (3.6, 98), (.01, 97)], "canon", 40, bosse=.2))
    for i in range(6):                                       # frein de bouche
        a = i * PI / 3
        for z in (91, 95.5):
            o.append(perle((math.cos(a) * 7.0, math.sin(a) * 7.0, z), (1.6, 1.6, 1.5), "bob" if z > 93 else "noir_", 2))
    for z, r in ((86, 7.4), (100, 7.3), (62, 6.2), (57.5, 7.4), (17, 8.0)):
        o.append(bague(z, r, 1.3, "or_", 40))
    for i in range(9):                                       # bobine : anneaux incandescents entre deux flasques
        z = 21 + i * 4.1
        o.append(anneau3((0, 0, z), (1, 0, 0), (0, 1, 0), 7.4, 1.45, "bob" if i % 2 == 0 else "cuivre", 40))
    for a in (0, 90, 180, 270):
        c, s = math.cos(math.radians(a + 45)), math.sin(math.radians(a + 45))
        o.append(tu([(c * 9.6, s * 9.6, 15), (c * 9.6, s * 9.6, 59)], 1.15, 8, "or_"))
    v = Vol((-14, -10, -34), (18, 10, 18), .45)              # culasse
    g = v.new()
    g.add(box((0, 0, -8), (7.5, 6.4, 21), 2.2))
    g.add(box((5, 0, -14), (6, 5.4, 11), 2.0), 2)
    g.add(limb([(4, 0, -18), (15, 0, -30)], [5.4, 4.6], 6), 2)
    for z in (-20, -14, -8, -2):
        g.sub(box((-6.5, 0, z), (3, 7, .8), .3), .3)
    o.append(v.mesh((g.D + bruit_v(v, 5, .35, 3)).astype(np.float32), M["canon"], 14000))
    o.append(place(relief([(-5, -24), (5, -24), (9, -12), (5, 8), (-4, 10), (-6, 0)], 1.4, "or_", .7, .4, faces=4000), (0, -6.4, 0)))
    o += taillee(4.2, 2.8, "lentille", 10, (1, -8.4, -8), "or_")
    k = v.new() if False else Vol((-10, -8, -82), (30, 8, -22), .55)      # crosse et poignee
    k.add(limb([(1, 0, -26), (4, 0, -44), (8, 0, -62), (9, 0, -76)], [6.0, 5.0, 7.2, 8.6], 40, ((0, 1, 0), .62)))
    k.add(limb([(12, 0, -28), (20, 0, -44), (23, 0, -50)], [4.6, 4.2, 4.6], 24, ((0, 1, 0), .75)), 3)
    k.sub(ell((15, 0, -58), (6.5, 9, 9), rot(0, 20, 0)), 2)
    o.append(k.mesh((k.D + bruit_v(k, 6, .5, 5)).astype(np.float32), M["bois"], 10000))
    o.append(tu([(2, 0, -78.5), (9, 0, -80), (17, 0, -78)], [3.4, 5.0, 3.4], 10, "or_", 20))
    o.append(tu([(12, 0, -19), (20, 0, -20), (21, 0, -28), (16, 0, -33)], 1.2, 8, "or_", 26))
    o.append(tu([(14, 0, -20), (15.5, 0, -25), (14, 0, -28)], [1.5, 1.3, .9], 7, "vif_", 12))
    x = -17.5                                                # lunette
    L_ = [tour_([(.01, -30), (4.4, -30), (5.6, -28), (5.6, -20), (3.7, -17), (3.7, 14), (4.2, 18), (6.6, 24), (6.9, 36), (6.0, 37), (5.6, 33), (.01, 32)], "canon", 36, bosse=.15)]
    L_ += [bague(z, r, 1.2, "or_", 36) for z, r in ((-29, 5.2), (-20, 5.9), (15, 4.4), (24.6, 7.0), (36, 7.0))]
    L_.append(place(perle((0, 0, 0), (5.6, 5.6, 2.4), "lentille", 4), (0, 0, 33.6)))
    L_.append(tour_([(.01, 0), (3.0, 0), (3.2, 3.4), (.01, 4)], "or_", 16, True, "y", (0, -3.6, -1)))
    tr(L_, ((x, 0, -2), (0, 0, 0), 1))
    o += L_
    for z in (-14, 11):
        o.append(H.limb([(x, 0, z - 2), (x + 8, 0, z - 2), (-6, 0, z - 2)], [3.2, 2.6, 3.4], "or_", 8, 14))
    TR = (((2, 0, -11), (0, 0, -16), .70), ((0, 0, 0), (12, 0, 0), 1), ((1, 0, -1), (0, 44, 0), 1))
    tr(o, *TR)
    for z in (24, 38, 52):
        point(place_pts(np.array([(-3., -16, z)]), *TR)[0], (1, .66, .08), 14, 4)
    vue(50, 30)
    lumiere((1, .96, .88), 3.6, (1, .74, .22), 7, (.40, .64, 1), 9, (.10, .12, .16))
    im = photo(o, 80)
    T = Toile()
    b, m0 = pt((0, 0, 38), *TR), pt((0, 0, 103), *TR)
    u = (m0 - b) / np.linalg.norm(m0 - b)
    fond_rare(T, (.16, .36, .78), 110, (.05, .05), .85, (45,), (.10, .22, .50), 0)
    halo(T, b, .60, (.95, .58, .05), .38, 1.5)
    JAU = (1, .74, .14)
    sujet(T, im, (2.2, 1.6, .6), (.9, 1.5, 2.7), 1.45, .8, 1.15)
    halo(T, b, .20, (1.6, 1.0, .10), .22, 1.5)
    n = np.array((-u[1], u[0]))
    for p0, p1, w, sd, br in ((b - u * .10 + n * .13, b + u * .36 + n * .10, .006, 3, 2), (b - u * .14 - n * .13, b + u * .30 - n * .09, .006, 8, 2), (m0, m0 + u * .5 + n * .30, .008, 14, 3), (m0, m0 + u * .30 - n * .42, .007, 19, 3)):
        foudre(T, p0, p1, JAU, w, sd, br, .20, .75, (1, .98, .85))
    halo(T, m0, .22, (2.2, 1.5, .25), .9, 1.4)
    eclat(T, m0, .07, (3, 2.6, 1.4), 1.0, .24, 45)
    halo(T, pt((x, 0, 36), *TR), .09, (2.2, 1.5, .3), .7, 1.4)
    etincelles(T, 34, m0, .8, JAU, 5, None, .5, .0055, .05, 2.2)
    fini(T, "I110")


def plume_blanche(a, d, l, w, y=0.0, r=(0, 0, 0), **kw):
    """Plume blanche posee dans l'espace."""
    f = plume_((0, 0), 90, l, w, (.42, .50, .56), (.95, .98, 1), 0, .16, **{**dict(courbe=.10), **kw})
    return place(place(f, (0, 0, -l / 2), (0, 0, 0)), (a[0], y, a[1]), (r[0], 90 - d, r[2]))


def i111():
    """Ouragan de plumes : arbalete a trois arcs, prise dans un tourbillon de plumes blanches."""
    base(corde=((.55, 1.0, .92), dict(glow=1, hi=1.6)))
    metaux()
    nacre("plume", 1.0, .6)
    mk("bois_b", (.420, .370, .300), .46, lo=.26, hi=1.8, edge=1.6, streak=(1, 1, .14), scale=.09, bump=.5, cavity=.98, genre="bois")
    gemme("jade", (.002, .14, .12), (.05, .85, .66), (.85, 1, .96), 2.2)
    cuir("leather", (.030, .110, .105), hi=2.4)
    o = []
    v = Vol((-12, -10, -58), (12, 10, 58), .5)               # fut
    g = v.new()
    g.add(limb([(0, 0, -54), (0, 0, -34), (0, 0, -8), (0, 0, 30), (0, 0, 52)], [7.4, 4.6, 5.8, 4.8, 4.4], 60, ((0, 1, 0), .85)))
    g.sub(limb([(0, -5.6, -4), (0, -5.0, 60)], [1.6, 1.6]), .5)
    o.append(v.mesh((g.D + bruit_v(v, 6, .5, 4)).astype(np.float32), M["bois_b"], 16000))
    o.append(manche(-34, -14, 5.2, "leather", 80, .85, .14, .9))
    for i, (z, w, d, h) in enumerate(((44, 47, 25, 1.0), (25, 39, 21, .92), (7, 31, 17, .84))):       # trois arcs, comme des ailes
        for s in (1, -1):
            ch = [(s * 1.5, z), (s * w * .36, z + 7), (s * w * .76, z - 1), (s * w, z - d)]
            K, P, N, a, b = lx(ch, [4.6 * h, 3.6 * h, 2.7 * h, .5], [4.6 * h, 3.6 * h, 2.7 * h, .5], [3.0, 2.2, 1.6, .5], "bois_b", 50, True, y=-2 + i * 1.2)
            o.append(K)
            o.append(tu(en3(P[3:-3], -4.2 + i * 1.2), np.linspace(1.0, .4, len(P) - 6), 7, "or_"))
            for t in (.30, .55, .78):                        # ligatures d'or
                q = P[int(t * len(P))]
                o.append(perle((q[0], -4.4 + i * 1.2, q[1]), (1.9 * h, 1.2, 1.9 * h), "or_", 2))
            for k in range(5):                               # plumes couchees sur l'arc
                t = .28 + k * .15
                q = P[int(t * (len(P) - 1))]
                o.append(plume_(q, -90 + s * (16 + k * 6), 15 - k * 1.2, 2.9, (.36, .46, .52), (.92, .97, 1), 1.5 + i * 1.2 + k * .2, .12))
            e = P[-1]
            o.append(perle((e[0], -2 + i * 1.2, e[1]), 1.9, "or_", 3))
            o.append(tu([(e[0], -3 + i * 1.2, e[1]), (0, -6.5, z - d - 13 + i * 3)], .55, 6, "corde"))
        o.append(bague(z, 6.6, 2.4, "or_", 36))
        o += taillee(3.0 - i * .3, 2.2, "jade", 8, (0, -6.8, z), "or_")
    for i in (0,):                                           # le trait
        o.append(tu([(0, -6.6, -10), (0, -6.6, 56)], .95, 8, "argent"))
        K, *_ = lx([(0, 52), (0, 60), (0, 74)], [1.6, 5.4, .1], [1.6, 5.4, .1], [1.4, 1.6, .1], "vif_", 24, True, y=-6.6)
        o.append(K)
    o.append(tour_([(.01, -4), (6, -3), (8.2, 0), (7, 3), (.01, 4)], "or_", 30, c=(0, 0, -54)))
    TR = (((0, 0, -4), (0, 0, 0), .86), ((0, 0, 0), (-10, 0, -10), 1), ((1, 0, -1), (0, 40, 0), 1))
    tr(o, *TR)
    r = np.random.default_rng(8)
    F, D = [], []
    for i in range(19):                                      # plumes du tourbillon
        t = i / 19
        a, q = t * 4.4 * PI + .4, 24 + 30 * t
        p = np.array((math.cos(a) * q * 1.02, math.sin(a) * q * .92))
        (D if i % 3 else F).append(plume_blanche(p, math.degrees(a) + 90 + r.uniform(-20, 20), r.uniform(19, 29), r.uniform(2.6, 3.5), -22 if not i % 3 else 22, (r.uniform(-45, 45), 0, r.uniform(-50, 50))))
    vue(50, 30)
    lumiere((1, .98, .90), 3.6, (.30, 1, .85), 7, (.70, .92, 1), 8, (.10, .135, .14))
    im, ip, id_ = photo(o, 80), photo(F, 48), photo(D, 48)
    T = Toile()
    TUR = (.16, .85, .74)
    fond_rare(T, TUR, 111, (0, 0), .72, "spirale", (.08, .50, .62), .35)
    for i, (R, a0, a1, w, inc) in enumerate(((.86, 20, 200, .10, .1), (.70, 190, 350, .09, .1), (.95, 230, 380, .08, .1), (.52, 60, 250, .07, .1), (1.05, 80, 190, .07, .1))):
        arc(T, (0, 0), R, a0, a1, w, (.55, 1, .92), .94, inc, 3 + i, .55, .6, .35)
    sujet(T, id_, (1.0, 1.9, 1.8), (1.4, 2.0, 2.2), 1.15, .6, 1.0)
    sujet(T, im, (1.2, 2.2, 1.9), (1.4, 2.0, 2.5), 1.35, .85, 1.15)
    for i, (R, a0, a1, w) in enumerate(((.78, 285, 372, .06), (.60, 130, 205, .05))):
        arc(T, (0, 0), R, a0, a1, w, (.6, 1, .95), .94, .1, 13 + i, .5, .6, .2)
    sujet(T, ip, (1.0, 1.9, 1.8), (1.6, 2.2, 2.4), 1.3, .6, 1.0)
    eclat(T, pt((0, -6.6, 73), *TR), .05, (2.0, 3.0, 2.8), .9, .18)
    halo(T, pt((0, -9, 25), *TR), .30, (.15, .9, .75), .35, 1.5)
    etincelles(T, 26, (0, 0), 1.1, (.6, 1, .92), 5, None, .5, .005, .035, 1.9, .3)
    fini(T, "I111")


# ================================================================== Majeurs : 112 a 118
def piece_or(r, ep, seed, mat="or_"):
    """Piece ancienne : bord cordonne, profil de lune frappe, usure."""
    v = Vol((-r - 1, -ep - 1.2, -r - 1), (r + 1, ep + 1.2, r + 1), max(.16, r * .045))
    q, an = np.hypot(v.X, v.Z), np.arctan2(v.Z, v.X)
    b = r * (1 + .025 * np.sin(an * 3 + seed) + .015 * np.sin(an * 7 + seed * 2))
    e = ep * (.72 + .42 * np.exp(-((q - b * .86) / (r * .09)) ** 2))
    k = np.maximum(q - r * .56, r * .50 - np.hypot(v.X - r * .24, v.Z - r * .05))             # croissant
    for i in range(5):
        a = i * 2 * PI / 5 + .3
        k = np.minimum(k, np.hypot(v.X - r * .22 - math.cos(a) * r * .16, v.Z - r * .04 - math.sin(a) * r * .16) - r * .07)
    e = e + ep * .40 * sstep(.03 * r, -.05 * r, k)
    D = np.maximum(q - b, np.abs(v.Y) - e) * .8
    return v.mesh((D + bruit_v(v, r * .5, .10 * ep, seed)).astype(np.float32), M[mat], 3500)


def i112():
    """Collectionneur : pistolet ancien orne de pieces, crane d'or en crosse."""
    base(noir=((.010, .008, .008), dict(rough=.9, edge=.2)))
    metaux()
    bois_("noyer", (.130, .040, .022), rough=.30, hi=2.3)
    acier("canon", (.120, .125, .150), .26, .28, 2.6, bump=.4)
    gemme("rubis", (.16, .0, .010), (.95, .02, .05), (1, .62, .55), 2.0)
    o = []
    v = Vol((-46, -9, -34), (52, 9, 20), .5)                 # monture : fut, puis poignee courbe
    g = v.new()
    g.add(limb([(48, 0, 5.5), (20, 0, 4.5), (-8, 0, 3), (-22, 0, -2), (-32, 0, -13), (-37, 0, -26)], [3.4, 4.6, 6.6, 6.8, 6.2, 7.0], 70, ((0, 1, 0), .72)))
    g.sub(limb([(-6, 0, 12), (56, 0, 12)], [4.2, 4.2]), .5)
    o.append(v.mesh((g.D + bruit_v(v, 6, .35, 3)).astype(np.float32), M["noyer"], 16000))
    c = tour_([(.01, 0), (5.6, 0), (5.9, 2), (5.2, 5), (5.0, 24), (4.1, 26), (3.9, 58), (5.0, 60), (6.6, 66), (7.0, 68.5), (5.0, 68.5), (4.0, 64), (.01, 63)], "canon", 40, bosse=.2)     # canon evase
    k = [c] + [bague(z, r, h, "or_", 40) for z, r, h in ((2, 6.0, 1.4), (25, 5.2, 1.5), (42, 4.3, 1.0), (59, 5.0, 1.3), (67.6, 7.0, 1.3))]
    t = np.linspace(0, 1, 90)                                # rinceaux d'or sur le canon
    for f_ in (0, PI):
        k.append(tu(np.stack([np.cos(t * 14 + f_) * 5.1, np.sin(t * 14 + f_) * 5.1, 6 + t * 18], 1), .55, 6, "or_"))
        k.append(tu(np.stack([np.cos(t * 16 + f_) * 4.05, np.sin(t * 16 + f_) * 4.05, 27 + t * 30], 1), .45, 6, "or_"))
    tr(k, ((0, 0, 0), (0, 90, 0), 1), ((-8, 0, 12), (0, 0, 0), 1))
    o += k
    p = relief([(-22, 1), (-18, 8), (-4, 9.5), (8, 8), (16, 4.5), (9, 1), (-2, -1), (-14, -3)], 1.6, "or_", .7, .4, faces=4000)      # platine
    o.append(place(p, (0, -4.9, 0)))
    o.append(tu([(-14, -6.4, 5), (-17, -6.4, 12), (-13, -6.4, 18), (-7, -6.2, 19)], [2.6, 2.2, 2.0, 1.7], 10, "canon", 26))   # chien et silex
    o.append(tu([(-14, -6.4, 11), (-20, -6.4, 15), (-24, -6.4, 14)], [1.8, 1.5, 1.0], 9, "or_", 16))
    o.append(place(rock(5, (6, 4, 5), 12, 3, .5, .85, .01, .02, M["noir_"]), (-4, -6, 19)))
    o.append(tu([(4, -5.6, 8.5), (5.4, -5.8, 15), (3.6, -6, 21)], [2.6, 2.0, 1.4], 8, "canon", 14))
    o += taillee(2.4, 2.0, "rubis", 8, (-14, -8.6, 5), "or_")
    o.append(tu([(-2, 0, -3), (0, 0, -11), (-8, 0, -14.5), (-17, 0, -12), (-20, 0, -7)], 1.15, 9, "or_", 40))          # pontet, detente
    o.append(tu([(-8, 0, -3), (-9.5, 0, -7), (-7.5, 0, -11)], [1.5, 1.2, .8], 8, "canon", 14))
    for i, (x, z, r, a) in enumerate(((24, 5.2, 5.0, 0), (35, 5.6, 4.2, 40), (-20, -3.4, 4.6, 80), (-28.5, -12, 5.0, 20))):            # pieces incrustees
        o.append(place(piece_or(r, 1.2, i), (x, -4.2 if x > 0 else -5.0, z), (0, a, 0)))
    s = crane_hd("or_", 1.5, .4)                            # crane au pommeau
    tr([s], ((0, 0, 0), (0, 0, 24), 1), ((-41, 0, -45), (0, 22, 0), 1))
    ye = [perle((x * 3.05, -5.6, -.5), 1.55, "rubis", 3) for x in (1, -1)]
    tr(ye, ((0, 0, 0), (0, 0, 0), 1.5), ((0, 0, 0), (0, 0, 24), 1), ((-41, 0, -45), (0, 22, 0), 1))
    o += [s] + ye + [place(tour_([(6.4, -1.6), (8.4, -1), (8.6, 1), (6.4, 2)], "or_", 36, cap=False), (-37, 0, -27.5), (0, 24, 0))]
    TR = (((-1, 0, 16), (0, 0, 0), .84), ((0, 0, 0), (0, 0, 18), 1), ((0, 0, 0), (10, 0, 0), 1), ((1, 0, 1), (0, -30, 0), 1))
    tr(o, *TR)
    r = np.random.default_rng(12)
    F, D = [], []
    for i, (x, z, q) in enumerate(((-34, 26, 6.0), (-16, 34, 4.4), (-44, 5, 4.2), (34, -20, 6.4), (18, -34, 5.0), (44, -4, 4.0), (0, 45, 3.8), (33, -42, 3.8), (6, -24, 3.6))):
        k = place(piece_or(q, 1.0, 20 + i), (x, -14 if i % 2 else 14, z), tuple(r.uniform(-65, 65, 3)))
        (F if i % 2 else D).append(k)
    vue(52, 30)
    lumiere((1, .93, .80), 3.7, (1, .40, .20), 7, (1, .82, .62), 7, (.12, .095, .095))
    im, ip = photo(o, 80), photo(F + D, 56)
    T = Toile()
    fond_rare(T, (.85, .10, .10), 112, (-.05, .05), .70, "rayons", (.50, .06, .14), .45)
    halo(T, (.0, .05), .55, (1.0, .42, .08), .30, 1.6)
    sujet(T, ip, (2.0, 1.0, .5), (2.2, 1.6, .9), 1.35, .6, 1.0)
    sujet(T, im, (2.3, 1.0, .5), (2.2, 1.6, 1.1), 1.45, .85, 1.15)
    for x in (1, -1):
        p = pt((x * 3.05, -7, -.5), ((0, 0, 0), (0, 0, 0), 1.5), ((0, 0, 0), (0, 0, 24), 1), ((-41, 0, -45), (0, 22, 0), 1), *TR)
        halo(T, p, .055, (2.6, .25, .12), .9, 1.4)
    m0 = pt((61, 0, 12), *TR)
    halo(T, m0, .16, (2.0, .9, .2), .55, 1.4)
    fumee(T, np.clip(trait([m0, m0 + (.06, .16), m0 + (-.08, .30), m0 + (.05, .5)], [.05, .08, .08, .02], 20)[0], 0, 1) ** .6 * .8, (.03, .015, .015), (.55, .36, .30), 4, 3.0, (-.5, .8), .7)
    eclat(T, pt((25, -8, 9), *TR), .045, (3, 2.4, 1.3), .9, .15)
    etincelles(T, 26, (0, 0), 1.0, (1, .70, .22), 5, None, .5, .005, .03, 2.0, .3)
    fini(T, "I112")


def i113():
    """Regard du dominateur : grande arbalete d'acier, le viseur est un oeil jaune."""
    base(corde=((1.0, .70, .16), dict(glow=1, hi=1.7)))
    metaux()
    acier("fer", (.090, .088, .110), .32, .28, 2.8, edge=2.5, bump=.4, ao=9)
    cuir("leather", (.120, .030, .036))
    nacre("globe", 1.15, .08)
    gemme("ambre", (.18, .06, .0), (1, .55, .03), (1, .95, .62), 2.0)
    e = ico(6, M["globe"])                                   # l'oeil
    P = getV(e)
    th, ph = np.arccos(np.clip(-P[:, 1], -1, 1)), np.arctan2(P[:, 2], P[:, 0])
    f = np.clip(.5 + 1.3 * bruit(np.cos(ph) * 7, np.sin(ph) * 7, 3, 9, z=th * 1.2), 0, 1)
    ir = sstep(.92, .86, th)[:, None]
    col = COL((.80, .26, .0)) + (COL((1.0, .92, .20)) - COL((.80, .26, .0))) * np.clip(1.3 - th / .65 + .6 * (f - .5), 0, 1)[:, None]
    col = col * (.5 + .7 * f)[:, None] * (1 - .8 * np.exp(-((th - .88) / .06) ** 2))[:, None]
    c = COL((.10, .035, .012)) + (col - COL((.10, .035, .012))) * ir
    fe = np.hypot(P[:, 0] / .13, P[:, 2] / .74)
    c = np.where((fe < 1)[:, None], COL((.004, .002, .001)), c)
    set_col(e, "peint", np.concatenate([np.clip(c, 0, 1), (ir[:, 0] * (1.6 * f + .4) * (fe >= 1) + .04)[:, None]], 1).astype(np.float32))
    place(e, (0, -10, 0), (0, 0, 0), 12.5)
    o = [e]
    o.append(tour_([(12, 4), (17.5, 4), (19, 6), (18.6, 9), (16.4, 12.5), (13.4, 14), (12.0, 13), (12.2, 8)], "fer", 60, True, "y", (0, 0, 0), .4, False))
    for r_, y in ((18.6, -7), (14.0, -13.8)):
        o.append(anneau3((0, y, 0), (1, 0, 0), (0, 0, 1), r_, 1.0, "or_", 80))
    for s in (1, -1):                                        # paupieres d'acier
        for i, (h, w) in enumerate(((5.5, 0), (10.5, 1))):
            a = np.linspace(math.radians(12 + i * 6), math.radians(168 - i * 6), 30)
            Pp = np.stack([np.cos(a) * 15.2, -14 - np.sin(a) * 4 + i * 1.5, s * (np.sin(a) * 13.0 - 3.6 + i * 3.2)], 1)
            o.append(tu(Pp, 2.6 * np.sin(np.linspace(.12, PI - .12, 30)) ** .6 + .2, 10, "fer" if i else "or_"))
    for i in range(8):                                       # rayons griffus autour de l'oeil
        a = i * PI / 4 + PI / 8
        u = np.array((math.cos(a), 0, math.sin(a)))
        o.append(tu([u * 17 + (0, -7, 0), u * 22 + (0, -9, 0), u * (29 if i in (1, 2, 5, 6) else 25) + (0, -4, 0)], [2.8, 2.0, .1], 8, "or_", 16))
    for s in (1, -1):                                        # arc d'acier a lames
        for (ch, w, y, mt) in (([(s * 14, 3), (s * 32, 15), (s * 52, 13), (s * 69, -6)], (8.0, 8.8, 6.2, .8), 0, "fer"), ([(s * 14, -3), (s * 30, 5), (s * 45, 2), (s * 57, -11)], (5.2, 5.6, 4.0, .1), -2.5, "acier_")):
            K, Q, N, a, b = lx(ch, w, w, [3.6, 2.8, 2.0, .5], mt, 60, True, ((.42, -s, .35, .05), (.66, -s, .30, .05)), y)
            o.append(K)
            if y == 0:
                o.append(tu(en3(Q[4:-3], -3.2), np.linspace(1.1, .4, len(Q) - 7), 8, "or_"))
                for t in (.25, .5, .75):
                    q = Q[int(t * 60)]
                    o.append(perle((q[0], -3.8, q[1]), (2.0, 1.4, 2.0), "or_", 3))
                for t, l in ((.30, 13), (.52, 12), (.74, 9)):               # pointes du dos
                    q, n = Q[int(t * 60)], N[int(t * 60)] * -s
                    o.append(tu(en3([q + n * 3, q + n * (l * .6) , q + n * l + (s * 4, 0)]), [2.6, 1.7, .1], 7, "fer", 12))
                e_ = Q[-1]
        o.append(perle((e_[0], 0, e_[1]), 3.0, "or_", 3))
        o.append(tu([(e_[0], -1, e_[1]), (s * 34, 1, -22), (0, 2, -36)], .7, 7, "corde", 20))
    v = Vol((-12, -9, -84), (12, 12, -10), .5)               # fut
    g = v.new()
    g.add(limb([(0, 2, -12), (0, 2, -40), (0, 2, -80)], [7.5, 5.4, 6.8], 30, ((0, 1, 0), .9)))
    g.add(box((0, 1, -42), (6.6, 6.4, 5), 1.5), 1.5)
    o.append(v.mesh((g.D + bruit_v(v, 5, .4, 4)).astype(np.float32), M["fer"], 9000))
    o.append(place(manche(-74, -50, 6.0, "leather", 80, .85, .14, .95), (0, 2, 0)))
    for z in (-24, -47, -77):
        o.append(place(bague(z, 7.4, 2.0, "or_", 36), (0, 2, 0)))
    K, *_ = lx([(0, 16), (0, 34), (0, 40), (0, 62)], [1.6, 1.6, 7.0, .1], [1.6, 1.6, 7.0, .1], [1.6, 1.8, 2.2, .1], "vif_", 40, True, y=3)     # le carreau pointe derriere l'oeil
    o.append(K)
    TR = (((0, 0, 3), (0, 0, 0), .74), ((0, 0, 0), (-8, 0, 10), 1), ((-1, 0, -1), (0, 32, 0), 1))
    tr(o, *TR)
    point(place_pts(np.array([(0., -34, 0)]), *TR)[0], (1, .60, .08), 14, 5)
    vue(50, 30)
    lumiere((1, .95, .92), 3.8, (1, .62, .22), 6, (.74, .60, 1), 9, (.115, .10, .14))
    im = photo(o, 80)
    T = Toile()
    c0 = pt((0, -22, 0), *TR)
    fond_rare(T, (.46, .26, .62), 113, tuple(c0), .80, "rayons", (.36, .12, .34), .30)
    halo(T, c0, .70, (.95, .50, .05), .40, 1.6)
    rayons(T, c0, (1.3, .75, .10), .55, 6, 5, 1.0)
    sujet(T, im, (2.1, 1.2, .6), (1.6, 1.2, 2.4), 1.5, .85, 1.15)
    halo(T, c0, .20, (2.0, 1.1, .10), .55, 1.5)
    halo(T, c0 + (-.055, .06), .030, (3, 2.9, 2.4), 1.0, 1.3)
    u = pt((0, 3, 62), *TR)
    eclat(T, u, .045, (3, 2.6, 1.8), .9, .16)
    etincelles(T, 26, c0, .95, (1, .72, .20), 5, None, .5, .005, .03, 2.0, .35)
    fini(T, "I113")


def i114():
    """Rappel mortel : fleche rouge a barbelures, ruban noir."""
    base(ruban_=((.012, .010, .018), dict(cloth=1, lo=.35, hi=2.4)))
    metaux()
    gemme_fendue("sang", (.10, .001, .006), (.85, .015, .030), (1, .52, .42), (1, .50, .30), 1.15, .050, .028, 2.8, 3.0, .10)
    mk("rouge", (.330, .014, .020), .30, .6, lo=.26, hi=2.2, edge=2.0, bump=.3, cavity=.95)
    nacre("plume", 1.0, .55)
    acier("fer", (.080, .076, .094), .32, .28, 2.8, edge=2.5, ao=8)
    o = []
    L, P, N, a, b = lx([(0, 28), (0, 46), (0, 82)], [3.0, 10.5, 7.5, .1], [3.0, 10.5, 7.5, .1], [3.6, 3.4, .1], "sang", 70, True, ((.50, 1, .22, .03), (.62, -1, .22, .03), (.74, 1, .22, .03)))
    o.append(L)
    for s in (1, -1):                                        # barbelures en crocs, trois etages
        for i, (z, l, w) in enumerate(((44, 27, 5.4), (30, 22, 4.4), (17, 17, 3.6))):
            K, *_ = lx([(s * 1.5, z), (s * l * .55, z - 1), (s * l * .88, z - 11), (s * l * .82, z - 22)], [w, w, w * .7, .1], [w, w, w * .7, .1], [3.0, 2.4, 1.5, .1], "sang", 34, True, y=i * .5)
            o.append(K)
            o.append(tu([(s * 1.5, -3.2, z + 1.5), (s * l * .5, -3.0, z + 1.0), (s * l * .80, -2.0, z - 7)], [1.8, 1.5, .2], 8, "or_", 20))
        o.append(tu([(s * 2, -2.8, 40), (s * 5, -3.4, 50), (s * 3.6, -3, 62), (0, -2.6, 72)], [1.8, 1.4, 1.0, .1], 8, "or_", 26))
    o.append(tour_([(3.2, 8), (5.6, 10), (6.4, 14), (4.6, 18), (5.6, 24), (4.8, 30), (6.2, 34), (5.6, 40), (3.0, 44)], "fer", 36, bosse=.35))
    o += taillee(4.0, 3.0, "sang", 8, (0, -5.6, 38), "or_")
    for z in (10, 21, 28):
        o.append(bague(z, 5.6, 1.2, "or_", 32))
    o.append(H.limb([(0, 0, 10), (.4, 0, -30), (0, 0, -78)], [2.6, 2.3, 2.4], "fer", 14, 50, .3))
    t = np.linspace(0, 1, 90)
    o.append(tu(np.stack([np.cos(t * 26) * 2.9, np.sin(t * 26) * 2.9, 8 - t * 46], 1), .7, 7, "rouge"))
    for s in (1, -1):                                        # empennage rouge, dechire
        for i in range(8):
            o.append(plume_((s * 1.6, -78 + i * 4.6), 90 - s * (40 - i * 1.5), 19 - abs(i - 3) * 1.3, 2.9, (.16, .004, .008), (.80, .030, .035), .5 + i * .15, .10, raies=((.03, .01, .02), 1.6)))
    o.append(tour_([(.01, -4), (2.8, -4), (3.6, -2), (3.0, 2), (.01, 3)], "or_", 20, c=(0, 0, -78)))
    R = [ruban([(3, -4, -6), (14, -9, -2), (22, -6, -16), (12, 4, -30), (20, 8, -46), (36, 4, -44), (44, -2, -58)], [(.2, .3, 1), (.7, .4, .7), (.8, .2, .4), (.3, .5, 1)], [3.6, 4.6, 4.8, 4.6, 4.4, 4.0, 2.2], "ruban_", None, 110, 9, .7, .8),
         ruban([(-3, -4, -8), (-13, -8, -14), (-20, -2, -4), (-32, 4, -10), (-34, 2, -26), (-46, -3, -30)], [(-.2, .3, 1), (.3, .4, 1), (.5, .3, .9), (.2, .5, 1)], [3.6, 4.4, 4.6, 4.4, 4.0, 1.8], "ruban_", None, 100, 9, .7, .8)]
    for z in (-3, -7.5, -11.5):                              # le noeud
        R.append(ruban([(-4.4, 1.5, z - .8), (-3, -4.4, z), (3, -4.4, z + .8), (4.4, 1.5, z + 1.2)], (0, 0, 1), [2.4] * 4, "ruban_", None, 20, 5, .8))
    TR = (((0, 0, -2), (0, 0, 0), .80), ((0, 0, 0), (0, 0, -14), 1), ((-1, 0, 0), (0, 47, 0), 1))
    tr(o + R, *TR)
    vue(50, 30)
    lumiere((1, .92, .88), 3.6, (1, .16, .12), 9, (.90, .72, .95), 8, (.11, .085, .11))
    im = photo(o + R, 80)
    T = Toile()
    u = pt((0, 0, 82), *TR) - pt((0, 0, -78), *TR)
    u = u / np.linalg.norm(u)
    fond_rare(T, (.95, .07, .09), 114, (.25, .22), .72, (math.degrees(math.atan2(u[1], u[0])),), (.42, .05, .16), 0)
    n = np.array((-u[1], u[0]))
    for i, (d, w, k) in enumerate(((0, .20, .55), (.16, .05, .5), (-.17, .06, .5), (.30, .025, .5), (-.34, .025, .4))):       # sillage
        q0 = pt((0, 0, 70), *TR) + n * d * .7
        souffle(T, [q0 - u * (.25 + abs(d)), q0 - u * .9 + n * d * .3, q0 - u * 1.9 + n * d * .5], [.01, w, w * .3], (1, .10, .07), k, 5 + i, 7)
    sujet(T, im, (2.4, .7, .6), (1.9, 1.2, 1.7), 1.4, .8, 1.15)
    p = pt((0, -3, 80), *TR)
    halo(T, pt((0, -6, 50), *TR), .26, (1.8, .20, .10), .45, 1.5)
    eclat(T, p, .06, (3, 1.9, 1.6), 1.0, .22, 45)
    etincelles(T, 34, (.1, .1), 1.1, (1, .22, .14), 5, math.degrees(math.atan2(-u[1], -u[0])), .5, .006, .05, 2.2, .2)
    fini(T, "I114")


def i115():
    """Arc de l'immortel : arc rouge et or, bouclier de lumiere."""
    base(corde=((1.0, .80, .36), dict(glow=1, hi=2.2)))
    metaux()
    mk("laque", (.400, .012, .020), .22, .35, lo=.26, hi=2.0, edge=1.7, scale=.08, ao=8, bump=.2, cavity=.95, streak=(1, 1, .3))
    cuir("leather", (.085, .020, .022))
    gemme("coeur_g", (.20, .0, .015), (1, .05, .06), (1, .78, .58), 2.4)
    o = []
    A_ = []
    for s in (1, -1):                                        # branches recourbees
        ch = [(-1, s * 6), (-9, s * 24), (-5, s * 46), (13, s * 60), (15, s * 72)]
        K, P, N, a, b = lx(ch, [4.2, 5.2, 4.6, 3.2, .3], [4.2, 5.2, 4.6, 3.2, .3], [3.6, 3.0, 2.4, 1.6, .4], "laque", 80, True)
        o.append(K)
        A_.append(P)
        o.append(tu(en3(P[2:-2], -3.4), np.linspace(1.3, .5, len(P) - 4), 8, "or_"))
        for c, k in ((a, 1), (b, -1)):
            o.append(filx(P, N, c, .95, "or_", .02, .97, 0, k * .98, .5))
        for i, t in enumerate((.16, .34, .52, .70)):         # ailettes d'or
            q, n = P[int(t * 80)], N[int(t * 80)] * -s
            d = P[min(79, int(t * 80) + 4)] - P[int(t * 80)]
            d = d / np.linalg.norm(d)
            o.append(lx([tuple(q + n * 2), tuple(q + n * 8 + d * 4), tuple(q + n * (15 - i * 1.6) + d * 13)], [3.4, 2.8, .1], [3.4, 2.8, .1], [1.8, 1.4, .1], "or_", 20, True, y=-.5)[0])
            o.append(place(bague(0, 5.4 - i * .5, 1.5, "or_", 24), (q[0], 0, q[1]), (0, math.degrees(math.atan2(d[0], d[1])), 0)))
        e = P[-3]
        o.append(perle((e[0], -.5, e[1]), 2.6, "or_", 3))
        o.append(tu([(P[-8][0], 0, P[-8][1]), (13.5, 0, 0)] if False else [(P[-8][0] + 1, 0, P[-8][1]), (16.5, 0, s * 20), (17, 0, 0)], .75, 7, "corde", 20))
    o.append(manche(-9, 9, 4.6, "leather", 60, .8, .16, .9))
    for z in (-9.5, 9.5):
        o.append(bague(z, 5.4, 1.8, "or_", 30))
    o += taillee(4.6, 3.6, "coeur_g", 9, (-1, -5.2, 0), "or_")
    for i in range(6):
        a = i * PI / 3 + PI / 6
        o.append(tu([(-1 + math.cos(a) * 5.4, -5, math.sin(a) * 5.4), (-1 + math.cos(a) * 11, -4, math.sin(a) * 11)], [1.7, .1], 6, "or_", 6, False))
    TR = (((-1, 0, 0), (0, 0, 0), .87), ((0, 0, 0), (0, 0, -10), 1), ((-3, 0, 3), (0, 38, 0), 1))
    tr(o, *TR)
    vue(52, 30)
    lumiere((1, .95, .86), 3.7, (1, .30, .18), 7, (1, .80, .48), 8, (.125, .10, .095))
    im = photo(o, 80)
    T = Toile()
    fond_rare(T, (.95, .24, .10), 115, (.0, .0), .72, "rayons", (.52, .07, .10), .5)
    c = np.array((-.02, .02))
    R = .78

    def bouclier_(k, avant):                                 # disque de lumiere : tuiles hexagonales, bord vif
        d = np.hypot(X - c[0], Y - c[1]) / R
        s_ = 7.5
        x, y = X * s_, Y * s_
        h = np.full_like(X, 9.)
        for ox, oy in ((0, 0), (.5, math.sqrt(3) / 2)):
            a_, b_ = (x - ox) - np.round(x - ox), ((y - oy) / math.sqrt(3) - np.round((y - oy) / math.sqrt(3))) * math.sqrt(3)
            h = np.minimum(h, np.maximum(np.abs(a_), np.abs(a_) * .5 + np.abs(b_) * math.sqrt(3) / 2))
        li = np.exp(-((h - .5) / .035) ** 2)
        n_ = np.clip(.5 + bruit(X * 3, Y * 3, 4, 6) * 1.4, 0, 1)
        m = sstep(1.0, .97, d)
        T.ajoute(m * (.10 + .30 * d ** 4) * (.5 + n_) * k, (1.3, .72, .20))
        T.ajoute(m * li * (.25 + .85 * d ** 2) * n_ * k * .8, (1.6, 1.0, .35))
        T.ajoute(np.exp(-((d - .97) / .020) ** 2) * k * 1.3 + np.exp(-((d - .97) / .07) ** 2) * k * .40, (1.8, 1.05, .34))
        if not avant:
            for i in range(12):
                a_ = i * PI / 6
                halo(T, c + np.array((math.cos(a_), math.sin(a_))) * R * .97, .040, (2.4, 1.6, .6), .8, 1.4)
    bouclier_(1.0, False)
    sujet(T, im, (2.3, .9, .5), (2.2, 1.6, .9), 1.4, .8, 1.15)
    bouclier_(.28, True)
    p = pt((-1, -9, 0), *TR)
    halo(T, p, .14, (2.2, .40, .18), .65, 1.4)
    eclat(T, c + np.array((-.55, .55)) * 1.0, .06, (3, 2.5, 1.6), 1.0, .20)
    etincelles(T, 30, (0, 0), 1.05, (1, .70, .28), 5, None, .5, .005, .035, 2.0, .4)
    fini(T, "I115")


def i116():
    """Voleuse d'essence : faux courte bleue, elle boit une essence azur."""
    base()
    metaux()
    gemme_fendue("azur", (.002, .040, .17), (.03, .36, .95), (.74, .97, 1), (.75, .97, 1), 1.1, .045, .026, 2.4, 2.0, .10)
    gemme("essence", (.004, .12, .30), (.05, .62, 1), (.90, 1, 1), 2.6)
    acier("nuit_", (.050, .075, .150), .30, .28, 3.0, edge=2.4, ao=8)
    cuir("leather", (.030, .040, .080), hi=2.8)
    o = []
    v = Vol((-22, -8, -70), (30, 8, 42), .5)                 # hampe courte, en S
    g = v.new()
    g.add(limb([(6, 0, -66), (-2, 0, -44), (3, 0, -14), (0, 0, 14), (-6, 0, 34)], [3.0, 3.6, 3.6, 4.4, 5.6], 70))
    o.append(v.mesh((g.D + bruit_v(v, 5, .5, 4)).astype(np.float32), M["nuit_"], 12000))
    S_ = spline([(6, 0, -66), (-2, 0, -44), (3, 0, -14), (0, 0, 14), (-6, 0, 34)], 120)
    for i0, i1 in ((18, 52),):                               # poignee
        t = np.arange(i0, i1)
        o.append(tu(np.stack([S_[t, 0], S_[t, 1], S_[t, 2]], 1), 4.2 + .7 * np.abs(np.sin(t * .85)), 12, "leather"))
    for i in (16, 53, 78, 100):
        q, d = S_[i], S_[i + 1] - S_[i]
        o.append(place(bague(0, 5.4, 1.7, "or_", 30), tuple(q), (0, math.degrees(math.atan2(d[0], d[2])), 0)))
    L, P, N, a, b = lx([(-12, 30), (8, 43), (32, 37), (50, 12), (54, -14)], [6.0, 7.0, 5.0, 2.4, .1], [6.0, 8.5, 10.5, 8.0, .1], [3.8, 3.2, 2.4, 1.6, .1], "azur", 90, True, ((.30, -1, .20, .03), (.52, -1, .22, .035), (.70, -1, .22, .03)))
    o.append(L)
    o.append(filx(P, N, a, 1.6, "or_", .0, .80, 0, 1.0, .3))                                  # dos dore de la lame
    for t, l in ((.16, 9), (.30, 11), (.44, 9), (.58, 6)):   # crocs du dos
        q, n = P[int(t * 90)], N[int(t * 90)]
        k = int(t * 90)
        if np.dot(n, (0, 1)) < 0:
            n = -n
        w = a[k] if np.dot(N[k], n) > 0 else b[k]
        d = P[k + 3] - P[k]
        d = d / np.linalg.norm(d)
        o.append(tu(en3([q + n * w * .8, q + n * (w + l * .6) - d * 2, q + n * (w + l) - d * 7]), [2.4, 1.6, .1], 8, "or_", 14))
    o.append(tu([(-6, 0, 34), (-16, 0, 36), (-24, 0, 30), (-26, 0, 20)], [4.6, 3.6, 2.4, .1], 10, "or_", 26))          # contre-lame
    o.append(tour_([(.01, 0), (8.6, 0), (10, 1.6), (9.4, 4), (7.4, 5), (.01, 4.4)], "or_", 40, True, "y", (-5, -3, 33), .3))
    o += taillee(6.0, 4.6, "essence", 9, (-5, -7.4, 33), "or_")
    o.append(goutte((6.8, 0, -69), 4.0, 8, "essence", (0, 158, 0)))
    TR = (((-15, 0, 5), (0, 0, 0), .88), ((0, 0, 0), (0, 0, 8), 1), ((0, 0, 0), (0, 22, 0), 1))
    tr(o, *TR)
    point(place_pts(np.array([(-5., -18, 33)]), *TR)[0], (.12, .62, 1), 18, 4)
    vue(50, 30)
    lumiere((1, .97, .92), 3.4, (.16, .58, 1), 9, (.62, .88, 1), 8, (.085, .11, .16))
    im = photo(o, 80)
    T = Toile()
    AZ = (.10, .58, 1)
    c = pt((-5, -9, 33), *TR)
    fond_rare(T, AZ, 116, tuple(c * .6), .72, "spirale", (.10, .22, .80), .35)
    BLEU = teinte((.16, .66, 1))
    s = (.30, -.42)
    halo(T, s, .30, (.10, .55, 1.4), .55, 1.6)
    for i, (P_, w) in enumerate((([s, (.62, -.10), (.55, .35), (.20, .52), tuple(c)], .10), ([(.55, -.72), (.88, -.20), (.80, .40), (.30, .74), tuple(c)], .07), ([(.02, -.62), (.40, -.30), (.42, .10), (.18, .32), tuple(c)], .07), ([(-.35, -.80), (.20, -.55), (.62, -.30), (.68, .15), (.30, .42), tuple(c)], .05), ([(-.80, .10), (-.72, .52), (-.40, .66), tuple(c)], .05))):
        souffle(T, P_, [.02, w, w * 1.1, w * .7, .012][:len(P_)] if len(P_) < 6 else [.01, w, w, w, w * .7, .01], (.16, .66, 1), .85, 3 + i, 8)
    sujet(T, im, (.7, 1.5, 2.8), (1.3, 1.9, 2.6), 1.4, .8, 1.15)
    for i, (P_, w) in enumerate((([(.72, -.66), (.50, -.30), (.10, -.05), (-.10, .18), tuple(c)], .045), ([(.95, .05), (.60, .22), (.25, .20), tuple(c)], .035))):
        souffle(T, P_, ([.005, w, w, w * .8, .01] if len(P_) == 5 else [.005, w, w, .01]), (.30, .80, 1), .9, 13 + i, 8)
    halo(T, c, .20, (.45, 1.4, 2.6), .85, 1.4)
    eclat(T, c, .055, (1.8, 2.7, 3.0), .9, .20)
    etincelles(T, 40, c, 1.2, (.35, .80, 1), 5, None, .5, .006, .03, 2.3, .15)
    fini(T, "I116")


def coup_pinceau(T, P, w, c, seed=0, op=.95, n=46, sec=.55):
    """Trait d'encre au pinceau sec : pleine a l'attaque, il s'effiloche."""
    I, t, s = trait(P, w, n, bruit(X * 5, Y * 5, 3, seed) * .015, bruit(X * 5, Y * 5, 3, seed + 1) * .015)
    poils = bruit(s * 7 + seed, t * 2.2, 4, seed + 2)
    m = sstep(-.02, .10, I) * sstep(-.55 + 1.25 * sec * t, -.35 + 1.25 * sec * t, poils + .28 * (1 - np.abs(s)))
    m = np.clip(m, 0, 1) * op
    T.couvre(COL(c) * (.55 + .9 * np.clip(.5 + poils, 0, 1))[..., None], m)
    return m


def i117():
    """Lames vives : deux lames-pinceaux dos a dos, trace d'encre bleue."""
    base(poil=((.030, .050, .110), dict(cloth=1, lo=.4, hi=2.4)), encre=((.02, .20, 1.0), dict(glow=1, hi=1.8)))
    metaux()
    acier("lame_", (.330, .345, .385), .20, .32, 1.9, edge=2.4, streak=(1, 1, .2))
    gemme("bleu_", (.004, .04, .24), (.03, .30, 1), (.78, .94, 1), 2.4)
    bois_("laque", (.020, .024, .050), rough=.22, hi=3.0)
    o = []
    for s in (1, -1):                                        # deux lames opposees, chacune finit en pinceau
        ch = [(0, s * 14), (s * 5, s * 34), (s * 4, s * 56), (s * -7, s * 82)]
        K, P, N, a, b = lx(ch, [3.6, 6.2, 5.2, .1], [3.6, 4.6, 6.6, .1], [2.8, 2.4, 1.6, .1], "lame_", 70, True)
        o.append(K)
        o.append(tu(en3(P[6:-12], -2.4), np.linspace(1.4, .3, len(P) - 18), 8, "encre"))
        o.append(filx(P, N, a, .8, "or_", .0, .62, 0, .98, .3))
        r = np.random.default_rng(3 + (s > 0))
        for i in range(34):                                  # la touffe de poils au talon de la lame
            u = r.uniform(-1, 1)
            q = np.array((s * (1 + u * 5.2), -1.5 - r.uniform(0, 3.4) * (1 - abs(u)), s * 13))
            l = r.uniform(22, 36) * (1 - .35 * abs(u))
            o.append(tu([q, q + (s * u * 5.5, -1.4, s * l * .45), q + (s * (u * 2.4 + 3.5), -.4, s * l * .80), q + (s * (-1.5 + u * .8), 0, s * l)], [1.0, 1.35, .85, .06], 5, "encre" if i % 6 == 0 else "poil", 12))
        o.append(tour_([(4.0, 0), (6.6, 1), (7.4, 4), (5.4, 6.5), (6.4, 9), (5.6, 11), (4, 11.6)], "or_", 36, bosse=.25))
        if s < 0:
            place(o[-1], (0, 0, 0), (180, 0, 0))
        place(o[-1], (0, 0, s * 6))
        for k in (1, -1):                                    # volutes d'or
            o.append(tu([(k * 5, -1, s * 12), (k * 11, -1.5, s * 17), (k * 15, -1, s * 12), (k * 12, -1, s * 8.5), (k * 10, -1, s * 11)], [1.9, 1.7, 1.3, .9, .3], 8, "or_", 26))
    o.append(H.limb([(0, 0, -8), (0, 0, 0), (0, 0, 8)], [4.2, 4.8, 4.2], "laque", 18, 20))
    t = np.linspace(0, 1, 60)
    for f_ in (0, PI):
        o.append(tu(np.stack([np.cos(t * 7 + f_) * 4.9, np.sin(t * 7 + f_) * 4.9, -7 + t * 14], 1), .7, 7, "or_"))
    o += taillee(4.0, 3.0, "bleu_", 8, (0, -4.6, 0), "or_")
    TR = (((0, 0, 0), (0, 0, 0), .84), ((0, 0, 0), (0, 0, 12), 1), ((0, 0, 0), (0, 40, 0), 1))
    tr(o, *TR)
    vue(50, 30)
    lumiere((1, .98, .94), 3.9, (.24, .46, 1), 8, (.75, .88, 1), 8, (.125, .135, .165))
    im = photo(o, 80)
    T = Toile()
    fond_rare(T, (.62, .60, .56), 117, (0, 0), .85, "vague", (.40, .42, .50), 0)
    n = bruit(X * 9, Y * 9, 4, 3)
    T.C *= (1 + .25 * n)[..., None]
    a = np.linspace(0, 1, 9)
    A1 = [(math.cos(math.radians(205 - 215 * q)) * (.80 - .06 * q), math.sin(math.radians(205 - 215 * q)) * (.74 - .10 * q)) for q in a]
    A2 = [(-x, -y) for x, y in A1]
    for P_, sd in ((A1, 4), (A2, 9)):                        # deux grands coups de pinceau qui tournent
        T.ajoute(np.clip(trait(P_, [.05, .30, .34, .30, .26, .22, .16, .10, .02], 46)[0], 0, 1) * .30, (.05, .30, 1.2))
        coup_pinceau(T, P_, [.05, .17, .20, .19, .17, .14, .11, .07, .01], (.012, .11, .70), sd, .96)
        coup_pinceau(T, P_, [.02, .07, .09, .08, .07, .05, .03, .02, .004], (.10, .42, 1.5), sd + 3, .75, sec=.8)
    r = np.random.default_rng(6)
    for i in range(38):                                      # eclaboussures
        q, d = r.uniform(0, 2 * PI), r.uniform(.45, 1.15)
        c, z = (math.cos(q) * d, math.sin(q) * d), r.uniform(.006, .030) * (1.4 - d * .6)
        e = np.hypot(X - c[0], (Y - c[1]) * r.uniform(.7, 1.3)) / z
        T.couvre(COL((.02, .16, .85)), sstep(1.1, .8, e) * .95)
    sujet(T, im, (.8, 1.3, 2.6), (1.7, 2.0, 2.5), 1.5, .85, 1.15)
    for s in (1, -1):
        p = pt((s * -7, 0, s * 81), *TR)
        eclat(T, p, .05, (1.8, 2.3, 3.0), .9, .18, 40)
    halo(T, pt((0, -9, 0), *TR), .12, (.25, .8, 2.4), .7, 1.4)
    fini(T, "I117")


def i118():
    """Fleches de Yunnan-la-Sauvage : faisceau de fleches a plumes tigrees."""
    base()
    metaux()
    nacre("plume", 1.0, .55)
    bois_("bois", (.210, .105, .040), hi=2.2)
    cuir("leather", (.150, .058, .026))
    gemme("jade", (.004, .13, .06), (.06, .82, .36), (.85, 1, .85), 2.2)
    mk("croc", (.560, .480, .340), .34, lo=.3, hi=1.6, edge=1.4, bump=.3, cavity=.95)
    o = []
    ANG = ((-27, 6, -2), (-14, 2, 5), (0, -6, 9), (14, 1, 5), (27, 5, -2))
    r = np.random.default_rng(4)
    for i, (a, y, dz) in enumerate(ANG):
        k = [H.limb([(0, 0, -58), (0, 0, 0), (0, 0, 44)], [1.5, 1.7, 1.5], "bois", 10, 24, .15)]
        L, *_ = lx([(0, 40), (0, 48), (0, 66)], [1.8, 6.0, .1], [1.8, 6.0, .1], [1.8, 2.0, .1], "jade" if i == 2 else "vif_", 30, True)
        k.append(L)
        for s in (1, -1):
            k.append(tu([(0, -1, 47), (s * 6, -1, 43), (s * 8, 0, 35)], [1.7, 1.3, .1], 7, "or_", 14))
        k += [bague(39, 2.6, 1.6, "or_", 20), bague(33, 2.1, 1.0, "or_", 20)]
        k.append(plume_((0, -58), 90, 37, 7.6, (.62, .20, .015), (1.0, .60, .14), -1.4, .10, 0.0, raies=((.018, .008, .006), 4.6), n=110))       # plumes tigrees
        q = plume_((0, -57), 90, 33, 6.6, (.55, .17, .015), (1.0, .72, .34), 0, .10, 0.0, raies=((.018, .008, .006), 4.2), n=100)
        k.append(place(q, (0, 0, 0), (0, 0, 74)))
        k.append(tour_([(.01, -2.4), (2.2, -2.4), (2.6, 0), (1.8, 3), (.01, 3)], "or_", 14, c=(0, 0, -59)))
        tr(k, ((0, y, dz - 0), (0, a, 0), 1))
        o += k
    for z, w in ((3, 7.5), (-4, 7.0), (10, 8.4)):            # lien de cuir et anneau d'or
        t = np.linspace(0, 2 * PI, 60)
        o.append(ruban(np.stack([np.cos(t) * (w + 2.4), np.sin(t) * 9.5, z + np.sin(t * 2) * .5], 1), (0, 0, 1), [3.0] * 4, "leather", None, 70, 7, 1.4))
    t = np.linspace(0, 2 * PI, 60)
    for z in (-7.4, 13.6):
        o.append(tu(np.stack([np.cos(t) * (10.6 + (z > 0) * 1.2), np.sin(t) * 10.6, z + 0 * t], 1), 1.2, 9, "or_"))
    o += taillee(5.4, 4.2, "jade", 9, (0, -12, 3), "or_")
    for s in (1, -1):                                        # crocs pendus au lien
        o.append(tu([(s * 8, -8, -6), (s * 10, -10, -12), (s * 8.4, -10.5, -19), (s * 5, -10, -23)], [2.4, 2.2, 1.5, .1], 9, "croc", 18))
        o.append(perle((s * 8, -8.4, -5.4), 2.2, "or_", 2))
    TR = (((0, 0, -3), (0, 0, 0), .84), ((0, 0, 0), (0, 0, -8), 1), ((0, 0, 0), (0, 33, 0), 1))
    tr(o, *TR)
    vue(50, 30)
    lumiere((1, .94, .80), 3.7, (1, .66, .26), 7, (.72, 1, .70), 8, (.115, .13, .10))
    im = photo(o, 80)
    T = Toile()
    fond_rare(T, (.30, .66, .20), 118, (.05, .1), .72, "rayons", (.06, .42, .28), .45)
    u = pt((0, 0, 60), *TR) - pt((0, 0, 0), *TR)
    g = np.random.default_rng(5)
    for i in range(9):                                       # feuilles de jungle dans l'ombre
        a = g.uniform(0, 2 * PI)
        p = np.array((math.cos(a), math.sin(a))) * 1.15
        q = p * g.uniform(.45, .68) + g.normal(size=2) * .08
        I, t, s = trait([p, (p + q) / 2 + g.normal(size=2) * .06, q], [.05, .15, .003], 24)
        k = sstep(0, .06, I)
        T.couvre(COL((.010, .060, .022)) * (1 + 1.6 * np.exp(-(s / .08) ** 2) + .8 * (np.sin(t * 60 + np.abs(s) * 12) > .8))[..., None], k * .85)
    halo(T, (0, .05), .60, (.75, .50, .10), .30, 1.6)
    sujet(T, im, (2.1, 1.3, .5), (1.7, 1.9, 1.2), 1.45, .85, 1.15)
    halo(T, pt((0, -16, 3), *TR), .13, (.30, 2.0, .75), .65, 1.4)
    for i, (a, y, dz) in enumerate(ANG):
        p = pt((0, 0, 66), ((0, y, dz), (0, a, 0), 1), *TR)
        eclat(T, p, .045 if i == 2 else .028, (2.6, 2.9, 2.0), .9 if i == 2 else .6, .17 if i == 2 else .09)
    etincelles(T, 30, (0, 0), 1.05, (1, .78, .25), 5, None, .5, .0055, .03, 2.0, .3)
    fini(T, "I118")


# ================================================================== 119 (essai d'un objet majeur)
def couronne(R=15, h=(5, 12), n=7, mat="or_", casse=(), ep=1.3, evase=.12, pas=.4, seed=3, faces=16000):
    """Couronne a pointes, axe Z ; casse : numeros des pointes brisees."""
    v = Vol((-R - 6, -R - 6, -3), (R + 6, R + 6, h[0] + h[1] + 3), pas)
    r, an = np.hypot(v.X, v.Y), np.arctan2(v.Y, v.X)
    s = (an / (2 * PI) * n) % 1
    k = np.floor((an / (2 * PI) * n) % n)
    p = np.clip(1 - np.abs(s - .5) * 2.15, 0, 1) ** 1.25
    H_ = np.broadcast_to(h[0] + h[1] * p, (v.n[0], v.n[1], 1)).copy()
    n2 = bruit(v.X[:, :, 0] * .35 + 0 * v.Y[:, :, 0], v.Y[:, :, 0] * .35, 3, seed)[..., None]
    for c in casse:
        H_ = np.where(k == c, np.minimum(H_, h[0] + 1.5 + 5 * n2), H_)
    q = np.abs(r - R - v.Z * evase) - ep
    D = np.maximum(np.maximum(q, (v.Z - H_) * .55), -v.Z)
    D = np.minimum(D, np.maximum(np.abs(r - R - v.Z * evase) - ep * 1.75, np.abs(np.abs(v.Z - 2.6) - 1.9) - .75))
    return v.mesh((D + bruit_v(v, 3.5, .35, 5)).astype(np.float32), M[mat], faces)


def i119():
    """Lame du roi dechu : epee spectrale verte, sa garde est une couronne brisee."""
    base()
    metaux()
    mk("orv", (.420, .270, .080), .34, 1.0, lo=.20, hi=2.1, edge=1.7, cool=.1, ao=8, scale=.10, cavity=.96, bump=.3)
    gemme("spectr", (.002, .050, .032), (.030, .62, .33), (.70, 1, .82), 1.35, .045, .14, .95)
    gemme("emer", (.004, .10, .05), (.04, .85, .42), (.75, 1, .85), 2.0)
    mk("coeur_", (.45, 1.0, .72), .3, emis=1, lo=.7, hi=1.4, edge=.5, cavity=.1, ao=3)
    cuir("leather", (.040, .050, .046), hi=2.8)
    L, P, N, a, b = lx([(0, 6), (0, 40), (1, 76), (0, 112)], [9.5, 8.0, 8.6, 9.8, 7.6, .1], [9.5, 8.0, 8.6, 9.8, 7.6, .1], [3.2, 2.8, 2.0, .1], "spectr", 84, True, ((.30, 1, .34, .03), (.47, -1, .40, .035), (.60, 1, .26, .022), (.72, -1, .22, .02), (.84, 1, .24, .02)))
    o = [L]
    for y in (-2.0, 2.0):                                    # veine de lumiere dans la gouttiere
        o.append(tu(en3([(0, 14), (.4, 44), (.8, 74), (.2, 98)], y), [1.5, 1.2, .9, .1], 7, "coeur_", 60))
    for i, z in enumerate((26, 41, 56, 71)):
        for s in (1, -1):
            o.append(tu(en3([(0, z - 3), (s * 2.6, z), (s * 4.2, z + 4.5)], -2.3 + i * .15), [.9, .8, .1], 6, "coeur_", 14))
    c = couronne(15.5, (6.5, 15), 7, "orv", (0, 4), 1.5)
    k = [c]
    for i in range(7):
        q = (i + .5) * 2 * PI / 7
        if i not in (0, 4):
            k.append(perle((math.cos(q) * 18.6, math.sin(q) * 18.6, 22.6), 1.9, "orv", 3))
        k.append(perle((math.cos(q) * 17.6, math.sin(q) * 17.6, 6.4), (2.4, 2.4, 3.0), "emer", 3))
    tr(k, ((0, 0, -3), (13, 7, 18), 1.0))
    o += k
    o.append(tour_([(.01, -4), (7, -3), (9.5, 0), (7.6, 4), (10.5, 7), (.01, 9)], "orv", 36, bosse=.4))
    o.append(manche(-34, -3, 4.4, "leather", 110, .75, .17, .9))
    for z in (-34, -19):
        o.append(bague(z, 5.2, 1.7, "orv"))
    o.append(tour_([(.01, -11), (5.6, -5), (6.4, 0), (4.4, 3), (.01, 4)], "emer", 7, False, c=(0, 0, -41)))
    for i in range(4):
        q = i * PI / 2 + .6
        u = np.array((math.cos(q), math.sin(q)))
        o.append(tu([(u[0] * 4, u[1] * 4, -35), (u[0] * 7.6, u[1] * 7.6, -41), (u[0] * 4.2, u[1] * 4.2, -49)], [1.9, 1.6, .2], 8, "orv", 14))
    TR = (((0, 0, -33), (0, 0, 0), .84), ((0, 0, 0), (-9, 0, -14), 1), ((1, 0, 0), (0, -41, 0), 1))
    tr(o, *TR)
    point(place_pts(np.array([(0., -14, 12)]), *TR)[0], (.12, 1, .50), 20, 5)
    vue(54, 30)
    lumiere((1, .95, .82), 3.4, (.18, 1, .52), 7, (.60, 1, .85), 7, (.085, .115, .10))
    im = photo(o, 72)
    T = Toile()
    q = proj(place_pts(np.c_[P[:, 0], np.zeros(len(P)), P[:, 1]], *TR))
    c0 = pt((0, 0, 14), *TR)
    fond_rare(T, (.14, .95, .48), 119, tuple(c0 * .4), .58, "rayons", (.06, .42, .50), .55)
    VERT_ = teinte((.20, 1, .52))
    r = np.random.default_rng(3)
    L_ = []
    for i in range(6, 82, 4):                                # flammes spectrales qui montent de la lame
        s = (-1, 1)[(i // 4) % 2]
        w = a[i] * .84 / 54 * .8
        e = N[i] * s
        d = np.array((e[0] * math.cos(math.radians(41)) - e[1] * math.sin(math.radians(41)), e[0] * math.sin(math.radians(41)) + e[1] * math.cos(math.radians(41))))
        z = r.uniform(.16, .34)
        u = d * .45 + np.array((-.15, .85))
        L_.append(([q[i], q[i] + d * w + u * z * .3, q[i] + d * w * 1.2 + u * z * .68 - d * .03, q[i] + d * w + u * z], [.050, .060, .032, .003]))
    feu(T, L_, VERT_, 4, .06, .75, 2.6, .55, .6, .85)
    fumee(T, sstep(-.35, -1.0, Y + .12 * bruit(X * 2, Y * 2, 3, 2)) * .9, (.002, .016, .012), (.05, .34, .20), 6, 2.2, (-.3, .9), .8)
    sujet(T, im, (.5, 2.3, 1.2), (1.0, 2.5, 1.8), 1.3, .75, 1.2)
    feu(T, L_[::3], VERT_, 9, .05, .7, 2.8, .6, .2, .55)
    halo(T, c0, .22, (.25, 1.6, .7), .45, 1.5)
    eclat(T, q[-1], .05, (1.6, 2.8, 2.2), .9, .20)
    etincelles(T, 40, c0, 1.3, (.35, 1, .62), 5, 100, .9, .0055, .05, 2.2)
    fini(T, "I119")


# ================================================================== Majeurs : 120 a 126
ROSE_ = [(0, (.02, .001, .010)), (.25, (.34, .012, .15)), (.50, (1.25, .07, .48)), (.75, (2.4, .50, 1.15)), (.92, (2.9, 1.6, 2.1)), (1, (3.1, 2.7, 2.9))]


def i120():
    """Fureur de Guin : lame-totem de bois et d'os, flammes roses."""
    base(braise_=((1.0, .16, .48), dict(glow=1, hi=2.4)), noir=((.012, .004, .010), dict(rough=.95, edge=.2)))
    metaux()
    bois_("bois", (.052, .020, .013), hi=2.0, edge=1.4)
    mk("os_", (.560, .470, .350), .40, lo=.24, hi=1.6, edge=1.5, scale=.08, bump=.7, bump_scale=.6, cavity=1.0, ao=8, cav_col=(.06, .02, .02), genre="bois", streak=(1, 1, .15))
    cuir("leather", (.120, .034, .040))
    o = []
    L, P, N, a, b = lx([(0, 4), (3, 32), (1, 62), (-12, 96)], [9.0, 12.5, 13.5, .1], [8.0, 9.5, 11.0, .1], [4.4, 3.8, 2.8, .1], "os_", 90, True, ((.26, 1, .32, .035), (.40, 1, .32, .035), (.54, 1, .32, .035), (.68, 1, .30, .035), (.80, 1, .28, .03), (.33, -1, .18, .03), (.60, -1, .18, .03)))
    o.append(L)
    v = Vol((-12, -8, 0), (14, 8, 74), .45)                  # ame de bois sculptee, prise dans l'os
    g = v.new()
    g.add(limb([(0, 0, 0), (2.6, 0, 30), (1.4, 0, 54), (-3, 0, 70)], [6.6, 5.4, 4.4, 1.2], 50, ((0, 1, 0), 1.0)))
    for z in (14, 22, 30, 38, 46, 54):
        g.sub(limb([(-9, -5.6, z), (float(np.interp(z, [0, 30, 54], [0, 2.6, 1.4])), -6.8, z - 3), (12, -5.6, z)], [.9, 1.2, .9], 13), .4)
    o.append(v.mesh((g.D + bruit_v(v, 5, .5, 3)).astype(np.float32), M["bois"], 9000))
    for i, z in enumerate((17.5, 25.5, 33.5, 41.5, 49.5)):   # runes ardentes dans le bois
        x = float(np.interp(z, [0, 30, 54], [0, 2.6, 1.4]))
        o.append(tu([(x - 2.2, -5.7 + i * .16, z + 1.2), (x, -6.2 + i * .16, z - 1.4), (x + 2.2, -5.7 + i * .16, z + 1.2)], [.5, .95, .5], 6, "braise_", 12))
    v = Vol((-28, -17, -20), (28, 12, 20), .5)               # tete de totem en garde
    g = v.new()
    g.add(ell((0, 0, 0), (13.5, 10, 14.5)))
    g.add(mir(limb([(2, -9, 6.5), (7.5, -9.8, 8.5), (13, -4, 5)], [2.0, 2.8, 1.6])), 1.5)
    g.add(limb([(0, -9, 6), (0, -12.4, -1), (0, -12.0, -3.5)], [1.8, 2.2, 3.0]), 1.5)
    g.sub(mir(ell((5.6, -10.4, 3.0), (3.5, 4, 2.4), rot(0, -18, 0))), .8)
    g.sub(ell((0, -9.5, -8.4), (8.0, 5, 3.0)), 1.0)
    for x in (-6, -3, 0, 3, 6):                              # crocs
        g.add(limb([(x, -9.6 + abs(x) * .28, -5.4), (x, -10.4 + abs(x) * .28, -9.4)], [1.5, .3], 5), .3)
    o.append(v.mesh((g.D + bruit_v(v, 5, .6, 5) + .35 * np.sin(v.X * 2.2) * np.exp(-((v.Z - 10) / 5) ** 2)).astype(np.float32), M["bois"], 24000))
    o.append(perle((0, -5.5, -8.4), (7.4, 1.6, 2.6), "braise_", 3))
    for s in (1, -1):
        o.append(perle((s * 5.6, -8.0, 3.0), (2.6, 1.6, 1.8), "braise_", 3))
        o.append(tu([(s * 12, 0, 6), (s * 22, -3, 7), (s * 29, -5, 14), (s * 29, -5, 24)], [4.4, 3.8, 2.6, .1], 12, "os_", 34))     # cornes
        o.append(tu([(s * 12, 0, -4), (s * 19, -3, -8), (s * 21, -4, -16)], [2.8, 2.0, .1], 10, "os_", 22))
        o.append(place(bague(0, 5.2, 1.6, "or_", 26), (s * 14.5, -.6, 6.2), (0, 84, 0)))
    t = np.linspace(-46, -13, 60)
    o.append(H.limb([(0, 0, -12), (.6, 0, -30), (0, 0, -48)], [4.4, 4.0, 5.0], "bois", 16, 40, .4))
    o.append(manche(-42, -18, 4.7, "leather", 90, .8, .16, .95))
    for z in (-43.5, -16.5):
        o.append(bague(z, 5.8, 1.8, "or_", 30))
    o.append(tour_([(.01, -8), (4, -6), (6.4, -1), (5, 3), (.01, 4)], "os_", 24, c=(0, 0, -49), bosse=.5))
    P0 = [(5.5, -1, -46), (13, -4, -52), (17, -3, -64)]      # plumes et perles pendues
    o.append(tu(P0, .7, 6, "leather", 20))
    o.append(perle((9, -2.6, -48.6), 2.2, "or_", 2))
    nacre("plume", 1.0, .55)
    for d in (-62, -84, -106):
        o.append(plume_((16.4, -62), d, 22, 3.0, (.30, .02, .12), (1.0, .34, .58), -3, .16))
    TR = (((1, 0, -20), (0, 0, 0), .77), ((0, 0, 0), (0, 0, 12), 1), ((0, 0, 0), (0, 36, 0), 1))
    tr(o, *TR)
    point(place_pts(np.array([(0., -20, 0)]), *TR)[0], (1, .16, .46), 2.5, 4)
    vue(50, 30)
    lumiere((1, .94, .86), 4.0, (1, .30, .58), 5, (.70, .66, 1), 7, (.125, .11, .115))
    im = photo(o, 80)
    T = Toile()
    q = proj(place_pts(np.c_[P[:, 0], np.zeros(len(P)), P[:, 1]], *TR))
    c0 = pt((0, 0, 20), *TR)
    fond_rare(T, (1, .14, .46), 120, tuple(c0 * .5), .62, "vague", (.30, .10, .42), .30)
    r = np.random.default_rng(3)
    L_ = []
    A_ = math.radians(-36)
    for i in range(6, 86, 4):                                # flammes nees du tranchant d'os
        s = (1, 1, -1)[(i // 4) % 3]
        w = (a if s > 0 else b)[i] * .77 / 50 * .75
        e = N[i] * s
        d = np.array((e[0] * math.cos(A_) - e[1] * math.sin(A_), e[0] * math.sin(A_) + e[1] * math.cos(A_)))
        z = r.uniform(.26, .48)
        u = d * .55 + np.array((-.10, .90))
        L_.append(([q[i], q[i] + d * w + u * z * .3, q[i] + d * w * 1.2 + u * z * .68 - d * .04, q[i] + d * w + u * z], [.070, .080, .045, .003]))
    feu(T, L_, ROSE_, 4, .06, .95, 2.4, .55, .6, .95)
    sujet(T, im, (1.9, .8, 1.3), (1.4, 1.2, 2.3), 1.5, .8, 1.15)
    feu(T, L_[5::6], ROSE_, 9, .05, .6, 2.8, .6, .1, .55)
    for s in (1, -1):
        halo(T, pt((s * 5.6, -12, 3), *TR), .035, (2.6, .5, 1.3), .75, 1.4)
    halo(T, pt((0, -11, -8), *TR), .05, (2.0, .28, .85), .35, 1.5)
    etincelles(T, 44, c0, 1.1, ROSE_, 5, 100, .8, .006, .04, 2.3)
    fini(T, "I120")


def i121():
    """Bout du chemin : longue-vue de fusil-rail, bleu nuit et or, un trait de lumiere en part."""
    base(rail_=((.16, .52, 1.0), dict(glow=1, hi=2.4)))
    metaux()
    mk("nuit_", (.006, .032, .300), .36, 1.0, genre=None, lo=.22, hi=1.6, edge=.35, cool=.05, scale=.08, ao=9, bump=.2, cavity=.95, streak=(1, 1, .3))
    gemme("verre_", (.004, .06, .30), (.06, .48, 1), (.90, 1, 1), 2.1, .03, .03, .5)
    o = []
    corps = [(.01, -62), (6, -62), (9.5, -60), (9.8, -54), (8.2, -51), (6.6, -46), (6.6, -20), (7.4, -18), (7.4, 4), (6.8, 6), (6.8, 16), (9, 22), (13, 32), (14.4, 38), (14.4, 54), (13.2, 56), (12.0, 55), (11.6, 48), (.01, 47)]
    o.append(tour_(corps, "nuit_", 72, bosse=.2))
    for z, r, h in ((-59, 10.2, 1.7), (-52, 9.0, 1.2), (-44, 7.2, 1.3), (-19, 8.0, 1.6), (5, 8.0, 1.6), (18, 8.0, 1.2), (37, 14.7, 1.5), (54.6, 14.6, 2.0), (45, 14.8, .9)):
        o.append(bague(z, r, h, "or_", 60))
    for i in range(20):                                      # molette crantee
        a = i * PI / 10
        o.append(tu([(math.cos(a) * 8.6, math.sin(a) * 8.6, -40), (math.cos(a) * 8.6, math.sin(a) * 8.6, -30)], 1.0, 6, "or_", 4))
    o.append(tour_([(6, -41), (8.6, -40.5), (8.6, -29.5), (6, -29)], "or_", 48, cap=False))
    t = np.linspace(0, 1, 70)
    for i in range(6):                                       # volutes d'or sur le pavillon
        a = i * PI / 3 + .3
        f = lambda z, da, r: (math.cos(a + da) * r, math.sin(a + da) * r, z)
        o.append(tu([f(8, 0, 7.2), f(20, .1, 8.8), f(29, .35, 12.4), f(35, .1, 14.6), f(32, -.12, 13.6), f(28.5, .02, 11.9)], [1.0, 1.2, 1.2, 1.0, .8, .3], 7, "or_", 34))
    o.append(place(perle((0, 0, 0), (12.0, 12.0, 4.4), "verre_", 5), (0, 0, 48.5)))
    for s in (1, -1):                                        # double rail sous la lunette
        o.append(tu([(20 + 0, s * 5.0, -56), (20, s * 5.0, 66)], 2.3, 4, "nuit_", 8, False))
        o.append(tu([(17.4, s * 5.0, -54), (17.4, s * 5.0, 65)], .75, 6, "or_"))
        o.append(tu([(23.2, s * 6.2, -54), (23.2, s * 6.2, 65)], .75, 6, "or_"))
    o.append(tu([(20, 0, -50), (20, 0, 68)], [1.7, 1.7], 8, "rail_"))
    for z in (-50, -34, -18, -2, 14, 30, 46, 62):            # entretoises
        v = lathe([(2.6, -1.7), (8.8, -1.4), (8.8, 1.4), (2.6, 1.7), (2.6, -1.7)], 6, M["or_"], cap=False, smooth=False)
        o.append(place(v, (20, 0, z), (0, 0, 30)))
    for z in (-24, 10):                                      # colliers
        o.append(tour_([(7.2, -3), (9.6, -3), (9.6, 3), (7.2, 3)], "or_", 40, c=(0, 0, z), cap=False))
        o.append(H.limb([(8, 0, z), (14, 0, z), (19, 0, z)], [4.2, 3.2, 4.6], "nuit_", 8, 12))
    o += [place(x, (0, -7.4, -8), (0, 0, 0)) for x in (tour_([(.01, 0), (4.2, 0), (4.6, 1.4), (4.2, 5), (3.2, 5.8), (.01, 5.8)], "or_", 28, True, "y"),)]
    o += taillee(2.2, 1.6, "verre_", 8, (0, -13, -8), None)
    TR = (((-5, 0, -2), (0, 0, -22), .92), ((0, 0, 0), (40, 0, 0), 1), ((1, 0, 0), (0, -50, 0), 1))
    tr(o, *TR)
    e = place_pts(np.array([(0., 0, 60)]), *TR)[0]
    point(tuple(e + (0, -8, 0)), (.20, .55, 1), 10, 4)
    vue(51, 30)
    lumiere((1, .94, .84), 3.2, (.24, .50, 1), 6, (1, .78, .42), 6, (.09, .11, .19))
    im = photo(o, 80)
    T = Toile()
    c = pt((0, 0, 54), *TR)
    q0 = pt((0, 0, -60), *TR)
    u = (c - q0) / np.linalg.norm(c - q0)
    fond_rare(T, (.14, .26, .95), 121, tuple(c * .7), .80, (math.degrees(math.atan2(u[1], u[0])),), (.12, .14, .55), 0)
    poussiere(T, 26, (1, .85, .5), 4, 1.0)
    sujet(T, im, (.6, 1.2, 2.8), (2.3, 1.6, .8), 1.42, .8, 1.15, .8, .8, 1.0, 1.35)
    for w, k_, col in ((.17, .30, (.10, .42, 1.6)), (.075, .55, (.35, .95, 2.4)), (.024, 1.1, (1.9, 2.5, 3.0))):      # le trait de lumiere
        I, t, _ = trait([c - u * .02, c + u * 1.6], [w * .8, w * 1.6], 6)
        T.ajoute(np.clip(I, 0, 1) ** 1.2 * k_, col)
    halo(T, c, .30, (.35, 1.0, 2.6), .60, 1.5)
    halo(T, c, .10, (2.0, 2.6, 3.0), .85, 1.4)
    eclat(T, c, .07, (2.0, 2.6, 3.0), 1.0, .34, 40)
    r_ = pt((20, 0, 68), *TR)
    halo(T, r_, .08, (.3, 1.0, 2.6), .8, 1.4)
    etincelles(T, 26, c, .9, (.35, .72, 1), 5, math.degrees(math.atan2(u[1], u[0])), .7, .0055, .05, 2.2, .1)
    fini(T, "I121")


def i122():
    """Fin de l'esprit : sabre courbe bleu translucide, un esprit hurle en s'en arrachant."""
    base()
    metaux()
    gemme("lame_e", (.004, .030, .19), (.05, .32, 1), (.80, .96, 1), 1.25, .045, .10, .85)
    gemme("ame", (.02, .10, .34), (.14, .55, 1), (.94, 1, 1), 1.3, .05, .5, .5)
    mk("coeur_", (.65, .92, 1.0), .3, emis=1, lo=.7, hi=1.4, edge=.5, cavity=.1, ao=3)
    mk("vieil_", (.260, .250, .300), .34, 1.0, lo=.22, hi=2.4, edge=2.2, cool=.2, ao=8, scale=.09, bump=.4, cavity=.96)
    cuir("leather", (.036, .040, .085), hi=2.7)
    L, P, N, a, b = lx([(0, 4), (-9, 34), (-4, 68), (20, 98)], [5.6, 6.0, 5.0, .1], [6.4, 9.5, 14.0, .1], [3.2, 2.8, 2.0, .1], "lame_e", 90, True, ((.55, -1, .16, .03), (.70, -1, .18, .03), (.84, -1, .18, .03)))
    o = [L, filx(P, N, a, 1.0, "vieil_", .0, .82, 0, 1.0, .3)]
    for y in (-2.4, 2.4):
        o.append(tu(en3(P[4:-10] + N[4:-10] * .4, y), np.linspace(1.3, .1, len(P) - 14), 7, "coeur_"))
    for i, k in enumerate((14, 28, 42, 56, 68)):             # veines de l'esprit dans la lame
        q, n = P[k], -N[k]
        d = P[k + 3] - P[k]
        d = d / np.linalg.norm(d)
        o.append(tu(en3([q, q + n * 3.6 + d * 3, q + n * 7.0 + d * 11], -2.1 + i * .12), [.95, .75, .1], 6, "coeur_", 14))
    for s in (1, -1):                                        # garde en mains griffues
        for j_, (l, h, y) in enumerate(((20, 9, -1), (16, 14, -3), (22, 2, 1))):
            o.append(tu([(0, y, 0), (s * l * .45, y - 1.5, 1.0 - j_), (s * l * .85, y - 1, h * .35 - j_), (s * l, y, h)], [3.2, 2.4, 1.8, .1], 9, "vieil_", 26))
    o.append(tour_([(.01, -5), (5, -5), (6.6, -2), (6.2, 2), (4.4, 5.4), (.01, 6)], "vieil_", 36, bosse=.4))
    o += taillee(4.0, 3.2, "ame", 9, (0, -5.4, 0), "or_")
    o.append(manche(-30, -4, 3.6, "leather", 90, .85, .17, .95))
    for z in (-30.5, -17):
        o.append(bague(z, 4.4, 1.4, "or_", 28))
    o.append(tour_([(.01, -10), (2.4, -8), (5.0, -3), (4.4, 1), (.01, 2)], "vieil_", 9, False, c=(0, 0, -33)))
    TR = (((0, 0, -38), (0, 0, 0), .92), ((0, 0, 0), (0, 0, 14), 1), ((-5, 0, 4), (0, 34, 0), 1))
    tr(o, *TR)
    f = visage_spectre("ame", 1, True)
    TF = (((0, 0, 0), (0, 0, 0), .84), ((0, 0, 0), (-6, 0, 22), 1), ((23, -2, -16), (0, -24, 0), 1))
    tr([f], *TF)
    vue(50, 30)
    lumiere((.96, .98, 1), 3.3, (.26, .52, 1), 9, (.72, .88, 1), 8, (.085, .10, .18))
    im, ie = photo(o, 80), photo([f], 56)
    T = Toile()
    BL = [(0, (.004, .010, .05)), (.25, (.02, .10, .42)), (.5, (.10, .46, 1.3)), (.75, (.65, 1.35, 2.2)), (.92, (1.7, 2.3, 2.8)), (1, (2.6, 2.9, 3.0))]
    cf = pt((0, -8, 0), *TF)
    fond_rare(T, (.16, .30, 1), 122, tuple(cf * .5), .72, "vague", (.20, .16, .62), .25)
    q = proj(place_pts(np.c_[P[:, 0], np.zeros(len(P)), P[:, 1]], *TR))
    halo(T, cf, .55, (.10, .38, 1.4), .6, 1.6)
    Lg = []
    r = np.random.default_rng(5)
    for i in range(20):                                      # corps et cheveux de l'esprit : trainees de la lame au visage
        a_ = math.radians(28 + i * 9.6)
        p = cf + np.array((math.cos(a_) * .20, .05 + math.sin(a_) * .27))
        s0 = q[int(8 + (19 - i) * 3.4)] + r.normal(size=2) * .02
        m = (p + s0) / 2 + np.array((math.cos(a_), math.sin(a_))) * r.uniform(.05, .16)
        Lg.append(([p + (cf - p) * .3, p * .72 + m * .28 + r.normal(size=2) * .02, m, s0], [.085, .085, .055, .012]))
    for i in range(7):                                       # meches libres, soufflees en arriere
        a_ = math.radians(18 + i * 26)
        p = cf + np.array((math.cos(a_) * .22, .06 + math.sin(a_) * .28))
        e = np.array((math.cos(a_ + .35), math.sin(a_ + .35)))
        z = r.uniform(.7, 1.15)
        Lg.append(([p - e * .06, p + e * .12 * z, p + e * .24 * z + np.array((-.05, .05)), p + e * .34 * z + np.array((-.12, .12))], [.085, .065, .040, .003]))
    feu(T, Lg, BL, 6, .05, .62, 2.6, .5, .5, .80)
    l = np.clip(ie.C.mean(2), 0, 3)
    T.couvre(rampe(np.clip(l * 1.30 - .05, 0, 1), BL), flou(ie.a, 2) * .95)
    T.ajoute(np.clip(ie.a - flou(decale(ie.a, -4, 4), 3), 0, 1) * .8, (.7, 1.5, 2.6))
    for s in (-1, 1):                                        # orbites et gueule : des trous noirs
        p = pt((s * 7.4, -14, 4.4), *TF)
        x, y = (X - p[0]) * math.cos(-.42 + s * .22) - (Y - p[1]) * math.sin(-.42 + s * .22), (X - p[0]) * math.sin(-.42 + s * .22) + (Y - p[1]) * math.cos(-.42 + s * .22)
        T.couvre((.004, .010, .040), sstep(1.2, .6, np.hypot(x / .072, y / .054)) * .92)
        halo(T, p, .026, (1.2, 2.2, 3.0), 1.0, 1.4)
    p = pt((0, -14, -20.5), *TF)
    x, y = (X - p[0]) * math.cos(-.42) - (Y - p[1]) * math.sin(-.42), (X - p[0]) * math.sin(-.42) + (Y - p[1]) * math.cos(-.42)
    T.couvre((.004, .010, .040), sstep(1.2, .6, np.hypot(x / .070, y / .135)) * .95)
    sujet(T, im, (.7, 1.3, 2.9), (1.3, 1.9, 2.8), 1.35, .75, 1.15)
    halo(T, pt((0, -9, 0), *TR), .12, (.4, 1.1, 2.6), .7, 1.4)
    eclat(T, q[-1], .05, (2.0, 2.6, 3.0), .9, .18)
    etincelles(T, 34, (0, .1), 1.1, (.45, .75, 1), 5, None, .5, .0055, .035, 2.0, .3)
    fini(T, "I122")


def i123():
    """Cimeterre mercuriel : lame de mercure qui coule, gouttes en suspension."""
    base()
    metaux()
    mk("mercure", (.560, .575, .620), .085, 1.0, lo=.50, hi=1.5, edge=1.1, cool=.2, scale=.05, bump=.0, cavity=.6, ao=5)
    gemme("ambre", (.16, .05, .0), (1, .46, .04), (1, .93, .62), 2.2)
    cuir("leather", (.085, .034, .070))
    v = Vol((-34, -10, -4), (40, 10, 106), .5)
    Xv, Yv, Zv = v.X, v.Y, v.Z
    C_ = spline([(0, 0, 0), (-7, 24, 0), (-7, 48, 0), (4, 72, 0), (25, 94, 0)], 80)[:, :2]     # axe du cimeterre
    t = np.linspace(0, 1, 80)
    A_, B_ = np.interp(t, [0, .3, .7, .88, 1], [4.4, 4.6, 6.0, 5.0, .4]), np.interp(t, [0, .3, .62, .85, 1], [5.4, 8.0, 14.5, 10, .4])
    T_ = np.gradient(C_, axis=0)
    T_ /= np.linalg.norm(T_, axis=1)[:, None]
    N_ = np.stack([T_[:, 1], -T_[:, 0]], 1)
    bord = np.r_[C_ + N_ * A_[:, None], (C_ - N_ * (B_ * (1 + .06 * np.sin(t * 34)))[:, None])[::-1]]
    d = poly(v, bord)
    q = np.maximum(-d, 0)
    e = 5.2 * np.sqrt(np.clip(1 - (1 - np.clip(q / 9.5, 0, 1)) ** 2, 0, 1))              # epaisseur bombee : un liquide tendu
    e = e + .75 * np.sin(q * .85 - 1) * np.exp(-q / 14) + .5 * bruit(Xv[:, 0, :] * .11 + 0 * Zv[:, 0, :], Zv[:, 0, :] * .06, 3, 5)[:, None, :]
    g = v.new()
    g.D = np.maximum(d * .9, np.abs(Yv) - e - .2).astype(np.float32)
    r = np.random.default_rng(7)
    for i, (u, l, w) in enumerate(((.30, 13, 2.6), (.42, 19, 3.2), (.52, 11, 2.4), (.62, 22, 3.4), (.72, 14, 2.6), (.80, 9, 2.0))):       # coulures vers le bas de l'image
        k = int(u * 80)
        p = C_[k] + N_[k] * A_[k] * .80
        dn = np.array((.50, -.866))
        g.add(limb([(p[0], 0, p[1]), (p[0] + dn[0] * l * .5, 0, p[1] + dn[1] * l * .5), (p[0] + dn[0] * l, 0, p[1] + dn[1] * l)], [w * 1.25, w * .55, w * .75], 14), 2.6)
        g.add(ell((p[0] + dn[0] * l, 0, p[1] + dn[1] * l), (w, w, w * 1.15)), 1.2)
    o = [v.mesh(g.D.astype(np.float32), M["mercure"], 60000)]
    for i, (x, z, s) in enumerate([((.866 * fx - .5 * fz + 1) / .9, (.5 * fx + .866 * fz + 34) / .9, q) for fx, fz, q in ((2, -26, 3.4), (12, -14, 2.4), (13, -33, 2.0), (22, -22, 3.0), (30, -6, 2.2), (33, -34, 2.6), (22, -43, 1.8), (41, -20, 1.8), (-32, 24, 3.0), (-22, 36, 2.0), (-40, 8, 2.0), (-8, 42, 2.4))]):
        o.append(displace_(perle((x, -6 + (i % 3) * 5, z), (s, s, s * (1.2 if i % 2 else 1)), "mercure", 4), .5, s * 2, i))
    for s in (1, -1):                                        # garde d'or, le mercure y plonge
        o.append(tu([(0, 0, -2), (s * 9, -1, -1), (s * 17, -1, 3), (s * 20, 0, 10), (s * 16, 0, 13), (s * 13.5, 0, 9)], [4.2, 3.2, 2.6, 2.2, 1.7, .6], 11, "or_", 40))
        o.append(perle((s * 14.4, -.4, 9.6), 2.2, "ambre", 3))
    o.append(tour_([(.01, -7), (4.4, -7), (6.6, -4), (7.0, 0), (5.6, 3), (.01, 4)], "or_", 40, bosse=.35))
    o += taillee(4.2, 3.2, "ambre", 9, (0, -5.6, -1), "or_")
    H_ = [(0, 0, -5), (1.6, 0, -18), (-1, 0, -34)]
    o.append(H.limb(H_, [3.8, 3.7, 4.2], "leather", 16, 30))
    tt = np.linspace(0, 1, 80)
    S_ = spline(H_, 80)
    for f_ in (0, PI):
        o.append(tu(S_ + np.stack([np.cos(tt * 20 + f_) * 4.1, np.sin(tt * 20 + f_) * 4.1, 0 * tt], 1), .65, 7, "or_"))
    o.append(tu([(-1, 0, -33), (-2, 0, -40), (-8, 0, -43), (-11, 0, -39)], [4.8, 4.8, 3.2, .4], 12, "or_", 26))
    o.append(perle((-2.6, -4.2, -39), 2.0, "ambre", 3))
    TR = (((-1, 0, -34), (0, 0, 0), .90), ((0, 0, 0), (0, 0, 10), 1), ((0, 0, 0), (0, 30, 0), 1))
    tr(o, *TR)
    vue(50, 30)
    lumiere((1, .97, .92), 4.2, (.62, .66, 1), 9, (1, .70, .34), 8, (.17, .175, .22))
    im = photo(o, 96)
    T = Toile()
    fond_rare(T, (.86, .46, .14), 123, (.05, .1), .62, "spirale", (.42, .16, .20), .40)
    halo(T, (.0, .10), .62, (.80, .50, .22), .35, 1.6)
    sujet(T, im, (1.2, 1.3, 2.4), (2.2, 1.5, .8), 1.35, .85, 1.1, 1.0, 1.0)
    q = pt((25, 0, 94), *TR)
    eclat(T, q, .05, (2.8, 2.8, 3.0), 1.0, .20)
    eclat(T, pt((-17, -5, 50), *TR), .04, (2.8, 2.8, 3.0), .8, .13)
    halo(T, pt((0, -9, -1), *TR), .10, (2.4, 1.2, .2), .6, 1.4)
    etincelles(T, 20, (0, 0), 1.05, (1, .82, .55), 5, None, .5, .005, .03, 1.8, .3)
    fini(T, "I123")


def i124():
    """Optique de Cindrefer : lunette de tir a trois lentilles colorees sur tourelle dentee."""
    base(ember=((1.0, .40, .05), dict(glow=1, hi=2.2)))
    metaux()
    acier("fer", (.090, .092, .110), .36, .28, 2.7, edge=2.5, bump=.45, ao=9)
    for n_, s_, v_, c_ in (("l0", (.16, .0, .012), (1, .035, .035), (1, .74, .55)), ("l1", (.002, .13, .05), (.03, .90, .25), (.86, 1, .78)), ("l2", (.002, .05, .24), (.03, .38, 1), (.80, .97, 1))):
        gemme(n_, s_, v_, c_, 1.9, .035, .04, .55)
    o = [place(roue(39, 26, 3.2, "laiton", .0, 0, .13, faces=14000), (0, 2, 0))]
    o.append(tour_([(.01, 3), (33, 3), (34, 5), (32.5, 7), (30, 6), (.01, 6)], "fer", 90, True, "y", (0, 1, 0), .4))
    o.append(anneau3((0, -5.4, 0), (1, 0, 0), (0, 0, 1), 32.5, 1.2, "or_", 97))
    LE = []
    for i, n_ in enumerate(("l0", "l1", "l2")):              # trois tubes, trois verres
        a = math.radians(90 + i * 120)
        c = (math.cos(a) * 16.6, 0, math.sin(a) * 16.6)
        h = (15, 11, 13)[i]
        o.append(tour_([(13.4, 4), (15.6, 5), (15.2, h - 2), (16.2, h), (16.0, h + 3), (13.6, h + 4), (12.4, h + 2), (12.0, h - 3)], "laiton", 60, True, "y", c, .3, False))
        o.append(anneau3((c[0], -h - 3.4, c[2]), (1, 0, 0), (0, 0, 1), 14.7, .9, "or_", 60))
        for k in range(12):
            q = k * PI / 6
            o.append(perle((c[0] + math.cos(q) * 15.9, -h + 1.4, c[2] + math.sin(q) * 15.9), 1.25, "fer", 2))
        o.append(place(perle((0, 0, 0), (12.8, 4.6, 12.8), n_, 5), (c[0], -h + 1.0, c[2])))
        LE.append((c[0], -h - 4, c[2]))
    o.append(place(roue(8.6, 10, 2.4, "or_", .3), (0, -14, 0)))
    o.append(tour_([(.01, 0), (3.0, 0), (3.2, 3), (1.6, 5), (.01, 5.2)], "fer", 6, False, "y", (0, -15, 0)))
    for i in range(3):                                       # aiguilles graduees entre les verres
        a = math.radians(30 + i * 120)
        u = np.array((math.cos(a), 0, math.sin(a)))
        o.append(tu([u * 9 + (0, -9, 0), u * 21 + (0, -8, 0), u * 30 + (0, -7, 0)], [2.0, 1.4, .3], 8, "or_", 12))
        o.append(perle(u * 25.5 + (0, -7.6, 0), 2.1, "ember", 3))
    o.append(tour_([(.01, -62), (9, -62), (11.5, -60), (11.5, -54), (9.6, -52), (9.6, -10), (15, -4), (15, 1)], "fer", 48, True, "y", (0, 0, 0), .4))       # le corps de la lunette, derriere
    for y, r in ((14, 10.4), (30, 10.4), (46, 10.4), (56, 12.2)):
        o.append(place(bague(0, r, 2.0, "laiton", 44), (0, y, 0), (90, 0, 0)))
    o.append(place(roue(12, 12, 2.6, "cuivre", .3), (32, 0, 31), (0, 9, 0)))                 # petits engrenages en prise
    o.append(place(roue(8.4, 9, 2.2, "or_", .3), (45, -1, 17), (0, 20, 0)))
    for s in (32, 45):
        o.append(perle((s, -3.2, 31 if s == 32 else 17), 2.4, "fer", 3))
    o.append(tu([(-28, 4, -24), (-42, 2, -24), (-47, 0, -8), (-44, 0, 10), (-46, 0, 22)], [3.0, 3.0, 3.0, 3.0, 3.6], 14, "cuivre", 50))        # tuyau de vapeur
    for (x, z, a) in ((-38, -25, 90), (-46.3, -2, 6), (-45.6, 20, 6)):
        o.append(place(bague(0, 4.4, 1.6, "laiton", 26), (x, 1, z), (0, a, 0)))
    TR = (((1, -6, 2), (0, 0, 0), .84), ((0, 0, 0), (0, 0, -26), 1), ((0, 0, 0), (10, 0, 0), 1), ((1, 0, -2), (0, 6, 0), 1))
    tr(o, *TR)
    vue(50, 30)
    lumiere((1, .94, .84), 3.8, (1, .52, .20), 7, (.55, .76, 1), 8, (.12, .12, .14))
    im = photo(o, 80)
    T = Toile()
    fond_rare(T, (.95, .44, .12), 124, (.0, .05), .62, "rayons", (.16, .26, .44), .35)
    VAP = [(0, (.03, .03, .035)), (.3, (.16, .155, .16)), (.6, (.46, .45, .46)), (.85, (.95, .92, .90)), (1, (1.4, 1.35, 1.3))]
    p = pt((-46, 0, 25), *TR)
    m = np.zeros((S, S), np.float32)
    for l in langues(p, 82, 6, .62, .15, .24, 4, .25, .02):
        m = np.maximum(m, np.clip(trait(*l, 16)[0], 0, 1) ** .5)
    fumee(T, m, (.10, .085, .080), (1.05, .96, .88), 4, 3.4, (-.6, .8), .92)
    CO = ((1.9, .22, .12), (.30, 1.9, .60), (.22, .85, 2.4))
    for i in range(3):                                       # trois faisceaux colores filent vers nous
        c = pt(LE[i], *TR)
        a = math.radians(90 + i * 120)
        halo(T, c + np.array((math.cos(a), math.sin(a))) * .10, .46, tuple(COL(CO[i]) * .5), .7, 1.5)
    sujet(T, im, (2.1, 1.2, .5), (1.1, 1.5, 2.2), 1.45, .8, 1.15)
    for i in range(3):
        c = pt(LE[i], *TR)
        halo(T, c, .17, CO[i], .55, 1.5)
        halo(T, c + (-.065, .075), .032, (2.8, 2.8, 2.8), .95, 1.3)
        a = np.arctan2(Y - c[1], X - c[0])
        d = np.hypot(X - c[0], Y - c[1])
        T.ajoute(np.exp(-((d - .135) / .012) ** 2) * np.exp(-((((a + .8) + PI) % (2 * PI) - PI) / .7) ** 2) * .8, tuple(COL(CO[i]) * 1.2 + .3))
    c = pt(LE[1], *TR)
    r = np.random.default_rng(3)
    for i in range(3):                                       # les trois rayons se rejoignent au point vise
        pass
    etincelles(T, 30, (0, 0), 1.05, FEU, 5, 90, .9, .0055, .035, 2.1, .4)
    eclat(T, pt((31, -8, 30), *TR), .035, (3, 2.6, 1.8), .8, .12)
    fini(T, "I124")


def i125():
    """Carreaux du chasseur : trois carreaux noirs a pointe d'argent, benis."""
    base(rune_l=((.70, .88, 1.0), dict(glow=1, hi=2.4)))
    metaux()
    bois_("ebene", (.008, .008, .013), rough=.42, hi=2.0, edge=.45, genre=None)
    mk("benit", (.520, .545, .610), .16, 1.0, lo=.40, hi=1.6, edge=1.8, cool=.2, ao=6, scale=.10, cavity=.9, bump=.15)
    nacre("plume", 1.0, .55)
    gemme("saphir", (.01, .06, .22), (.20, .55, 1), (.96, 1, 1), 2.2)
    cuir("leather", (.050, .034, .040), hi=2.6)

    def trait_(s=1.0, sd=0):
        k = [H.limb([(0, 0, -46), (0, 0, 0), (0, 0, 28)], [4.0, 4.6, 4.0], "ebene", 8, 24, .2)]
        for y in (0, 1):                                     # fer a quatre pans, ailettes
            L, P, N, a, b = lx([(0, 27), (0, 36), (0, 45), (0, 70)], [3.0, 5.4, 8.6, .1], [3.0, 5.4, 8.6, .1], [2.4, 2.8, 2.6, .1], "benit", 50, True)
            if y:
                place(L, (0, 0, 0), (0, 0, 90))
            k.append(L)
        for s_ in (1, -1):
            k.append(tu([(s_ * 3, -1, 34), (s_ * 8.6, -1, 35), (s_ * 12.4, 0, 27), (s_ * 11, 0, 20)], [2.2, 1.9, 1.3, .1], 8, "benit", 22))
        k.append(tu([(0, -3.2, 38), (0, -3.4, 50), (0, -1.6, 62)], [.8, .7, .1], 6, "rune_l"))
        for z, r, h in ((26, 5.4, 2.2), (20, 4.9, 1.2), (-12, 5.2, 1.6), (-45, 5.0, 2.0)):
            k.append(bague(z, r, h, "argent", 28))
        k += taillee(2.6, 2.0, "saphir", 8, (0, -4.6, 26), "argent")
        for i, z in enumerate((13, 4, -5)):                  # signes benis graves dans l'ebene
            k += [tu([(-2.2, -4.0, z + 2.6), (0, -5.0, z), (2.2, -4.0, z + 2.6)], .5, 6, "rune_l", 10), tu([(0, -5.0, z + 3.4), (0, -5.0, z - 3.0)], .45, 6, "rune_l", 6)]
        for s_ in (1, -1):                                   # empennage noir aux barbes d'argent
            for i in range(7):
                k.append(plume_((s_ * 2.6, -46 + i * 4.4), 90 - s_ * (36 - i * 1.6), 20 - abs(i - 3) * 1.3, 3.3, (.012, .012, .020), (.150, .170, .250), .15 * i, .05))
                p = np.array((s_ * 2.6, -46 + i * 4.4))
                e_ = math.radians(90 - s_ * (36 - i * 1.6))
                l = 20 - abs(i - 3) * 1.3
                k.append(tu(en3([p, p + np.array((math.cos(e_), math.sin(e_))) * l * .9], -.9 + .15 * i), [.55, .12], 5, "benit", 6))
        return k
    o = []
    G = (((-21, 5, -6), (0, -2, 24), .84), ((21, 4, -9), (0, 2, -20), .84), ((0, -8, 8), (0, 0, 8), 1.0))
    TR = (((0, 0, -9), (0, 0, 0), .80), ((0, 0, 0), (-8, 0, 0), 1), ((0, 0, 0), (0, -35, 0), 1))
    for i, g in enumerate(G):
        k = trait_(1, i)
        tr(k, g, *TR)
        o += k
    vue(50, 30)
    lumiere((1, .98, .95), 3.6, (.48, .66, 1), 6, (1, .88, .62), 5, (.10, .11, .145))
    im = photo(o, 80)
    T = Toile()
    P_ = [pt((0, 0, 70), g, *TR) for g in G]
    c = P_[2] * .45
    fond_rare(T, (.50, .60, .92), 125, tuple(c), .72, "rayons", (.20, .26, .52), .55)
    u = P_[2] - pt((0, 0, -46), G[2], *TR)
    u = u / np.linalg.norm(u)
    for R, w, k_ in ((.66, .012, 1.0), (.72, .006, .7), (.50, .005, .5)):      # aureole de benediction
        d = np.hypot(X - c[0], Y - c[1])
        T.ajoute(np.exp(-((d - R) / w) ** 2) * k_ * 1.1 + np.exp(-((d - R) / .05) ** 2) * k_ * .28, (1.5, 1.35, .90))
    for i in range(24):
        a = i * PI / 12
        q = c + np.array((math.cos(a), math.sin(a))) * .60
        I, *_ = trait([q, q + np.array((math.cos(a), math.sin(a))) * (.075 if i % 2 else .03)], [.009, .002], 4)
        T.ajoute(np.clip(I, 0, 1) * 1.0, (1.7, 1.5, .95))
    for p in P_:                                             # sillages
        souffle(T, [p - u * .3, p - u * 1.0, p - u * 1.9], [.02, .10, .05], (.50, .68, 1), .45, 5, 7)
    halo(T, tuple(c), .55, (.55, .62, .85), .35, 1.6)
    sujet(T, im, (1.0, 1.4, 2.6), (2.2, 1.9, 1.4), 1.35, .9, 1.15, .32, .32)
    for i, p in enumerate(P_):
        halo(T, p, .11, (.9, 1.3, 2.2), .55, 1.5)
        eclat(T, p, .055 if i == 2 else .042, (2.7, 2.8, 3.0), 1.0 if i == 2 else .8, .22 if i == 2 else .13, 35)
    poussiere(T, 22, (1, .92, .68), 5, .95)
    etincelles(T, 22, c, 1.0, (.9, .92, 1), 5, None, .5, .005, .03, 1.9, .3)
    fini(T, "I125")


def i126():
    """Fil de foudre : cable de cuivre tresse noue en trefle, un eclair bleu y court."""
    base()
    metaux()
    mk("cuivre", (.560, .190, .075), .27, 1.0, lo=.24, hi=2.0, edge=1.7, cool=.1, ao=6, scale=.10, cavity=.97, bump=.15)
    gemme("saphir", (.004, .06, .30), (.05, .50, 1), (.88, 1, 1), 2.6)
    n = 900
    t = np.linspace(0, 2 * PI, n)
    K = np.stack([np.sin(t) + 2 * np.sin(2 * t), np.sin(3 * t) * .95, np.cos(t) - 2 * np.cos(2 * t)], 1) * np.array((13.6, 9.0, 13.6))
    T_ = np.gradient(K, axis=0)
    T_[0], T_[-1] = K[1] - K[-2], K[1] - K[-2]
    T_ /= np.linalg.norm(T_, axis=1)[:, None]
    U = np.cross(T_, (0, 1, 0))
    U /= np.linalg.norm(U, axis=1)[:, None]
    W = np.cross(T_, U)
    o = []
    for i in range(3):                                       # trois torons, chacun de trois fils
        a = t * 22 + i * 2 * PI / 3
        C = K + U * (np.cos(a) * 3.3)[:, None] + W * (np.sin(a) * 3.3)[:, None]
        for j_ in range(3):
            b = t * 66 + j_ * 2 * PI / 3
            Q = C + U * (np.cos(b) * 1.55)[:, None] + W * (np.sin(b) * 1.55)[:, None]
            o.append(tu(Q, 1.55, 7, "cuivre" if j_ else "or_"))
    for i in range(3):                                       # viroles d'or serties de saphirs au sommet des boucles
        k = int(n * ((i / 3 + 1 / 6) % 1))
        d, p = T_[k], K[k]
        e = math.degrees(math.atan2(d[0], d[2]))
        o.append(place(tour_([(5.6, -7), (7.4, -6.4), (8.0, -4), (7.0, -2), (7.0, 2), (8.0, 4), (7.4, 6.4), (5.6, 7)], "or_", 36, cap=False, bosse=.25), tuple(p), (0, e, 0)))
        o += taillee(4.4, 3.4, "saphir", 9, (p[0], p[1] - 7.4, p[2]), "or_")
    TR = (((0, 0, -2), (0, 0, 0), .98), ((0, 0, 0), (0, 0, 14), 1), ((0, 0, 0), (0, 14, 0), 1))
    tr(o, *TR)
    for i in range(3):
        k = int(n * ((i / 3 + 1 / 6) % 1))
        point(place_pts(np.array([tuple(K[k] + (0, -20, 0))]), *TR)[0], (.16, .50, 1), 2.5, 3)
    vue(50, 30, 2)
    lumiere((1, .90, .76), 3.6, (.18, .46, 1), 6, (.55, .76, 1), 4.5, (.095, .10, .135))
    im = photo(o, 80)
    T = Toile()
    B1 = (.22, .56, 1)
    fond_rare(T, (.16, .34, 1), 126, (0, 0), .72, "rayons", (.24, .16, .66), .30)
    halo(T, (0, 0), .55, (.08, .32, 1.3), .55, 1.6)
    q = proj(place_pts(K, *TR))
    for i in range(3):                                       # eclairs lointains
        a = math.radians(40 + i * 120)
        foudre(T, np.array((math.cos(a), math.sin(a))) * .30, np.array((math.cos(a + .3), math.sin(a + .3))) * 1.25, B1, .007, 20 + i, 4, .16, .55, (.8, .92, 1))
    sujet(T, im, (.7, 1.3, 2.7), (.9, 1.4, 2.4), 1.40, .90, 1.2, .8, .7)
    r = np.random.default_rng(4)
    pas = 60
    for i in range(0, n - pas, pas):                         # l'eclair suit le fil
        p0, p1 = q[i], q[min(n - 1, i + pas)]
        s = 1 if K[min(n - 1, i + pas // 2), 1] < 2 else .45  # plus faible quand le fil passe derriere
        foudre(T, p0, p1, B1, .0060 * s + .001, 40 + i, 1 if s == 1 else 0, .26, .55 * s, (.90, .97, 1))
    for i in range(3):
        k = int(n * ((i / 3 + 1 / 6) % 1))
        p = pt(tuple(K[k] + (0, -11, 0)), *TR)
        halo(T, p, .09, (.4, 1.2, 2.8), .60, 1.4)
        eclat(T, p, .035, (2.0, 2.6, 3.0), .85, .17, 20 + i * 40)
    etincelles(T, 44, (0, 0), 1.05, B1, 5, None, .5, .006, .045, 2.3, .25)
    fini(T, "I126")


# ================================================================== Planches et lancement
ICONES = {k.upper(): f for k, f in list(globals().items()) if k[0] == "i" and k[1:].isdigit() and 83 <= int(k[1:]) <= 126 and callable(f)}
NUM = sorted(int(k[1:]) for k in ICONES)
LOTS = {"lot%d" % i: range(83 + i * 7, min(127, 90 + i * 7)) for i in range(7)}


def planche_(noms, sortie, cols):
    """Grand, 66 et 38 pixels dessous, et le numero en chiffres peints de points."""
    CH = {"0": "757", "1": "262", "2": "0"}
    SEG = ("111101101101111", "010110010010111", "111001111100111", "111001111001111", "101101111001001", "111100111001111", "111100111101111", "111001010010010", "111101111101111", "111101111001111")
    reset()
    g, h = 256, 256 + 76
    n = -(-len(noms) // cols)
    F = np.full((n * h, cols * (g + 6), 3), .045, np.float32)
    for k, nom in enumerate(noms):
        A = charge(nom)
        y, x = (n - 1 - k // cols) * h, (k % cols) * (g + 6)
        F[y + 74:y + 74 + g, x:x + g] = A
        F[y + 5:y + 71, x + 20:x + 86] = reduit(A, 66)
        F[y + 18:y + 56, x + 106:x + 144] = reduit(A, 38)
        for i, c in enumerate(nom[1:]):
            for j_, b in enumerate(SEG[int(c)]):
                if b == "1":
                    yy, xx = y + 52 - (j_ // 3) * 6, x + 170 + i * 26 + (j_ % 3) * 6
                    F[yy:yy + 6, xx:xx + 6] = (.85, .80, .62)
    save_png(sortie, F, folder=IC.PREVIEW)
    log("planche", sortie)


if __name__ == "__main__":
    for quoi in sys.argv[sys.argv.index("--") + 1:]:
        if quoi == "planche":
            planche_(["I%d" % i for i in range(83, 127)], "planche_icones_lotB", 8)
            continue
        if quoi.startswith("voir="):
            planche_(["I%s" % i for i in quoi[5:].split(",")], "lotB_essai", 4)
            continue
        noms = ["I%d" % i for i in LOTS[quoi] if "I%d" % i in ICONES] if quoi in LOTS else quoi.split(",")
        for n in noms:
            try:
                ICONES[n]()
            except Exception:
                import traceback
                traceback.print_exc()
                log("Error", n)
        planche_(noms, "lotB_" + (quoi if quoi in LOTS else "essai"), 4)
    log("FINI")
