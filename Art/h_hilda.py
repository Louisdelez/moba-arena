"""Hilda, Brise-Givre : geante des fjords de Skarn, hache dont le tranchant est de la glace (voir CHAMPIONS.md, numero 22).

Lancer : pool.ps1 -Max 2 'h_hilda:croquis22' | 'h_hilda:champion22' | 'h_hilda:arme22'
Les outils du debut (toison, tresse, mailles, etc.) servent aussi a h_itzel, h_ossian et h_ormond.
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from heros4 import *
import armes
from armes import tranche, courbe, miroir, filet_, bagues, poignee, ruban_, acier_, braise_

brancher(sys.modules[__name__])
armes.coque = bd.coque


# ------------------------------------------------------------------ Outils communs a mes quatre champions
def image_motif(nom, A):
    """Range un dessin (0..1) comme motif de broderie."""
    img = bpy.data.images.new("motif_" + nom, A.shape[1], A.shape[0], alpha=False, float_buffer=True)
    img.colorspace_settings.name = "Non-Color"
    img.pixels.foreach_set(np.repeat(np.clip(A, 0, 1)[..., None], 4, 2).astype(np.float32).ravel())
    img.update()
    AT.MOTIFS[nom] = img
    return img


def xy(res=512):
    """Coordonnees 0..1 d'un motif repetable : (y, x, largeur d'un pixel adouci)."""
    y, x = np.meshgrid((np.arange(res) + .5) / res, (np.arange(res) + .5) / res, indexing="ij")
    return y, x, 1.6 / res


def mailles():
    """Cotte de mailles : anneaux en quinconce, le bas de chacun passe sous le rang suivant."""
    y, x, aa = xy(256)
    A = np.zeros_like(x)
    for cx, cy in ((0, 0), (1, 0), (0, 1), (1, 1), (.5, .5), (.5, -.5), (.5, 1.5), (-.5, .5), (1.5, .5)):
        r = np.hypot((x - cx), (y - cy) * 1.10)
        d = np.abs(r - .37) - .085
        A = np.maximum(A, np.clip(.5 - d / (aa * 3), 0, 1) * (.55 + .45 * np.clip((y - cy) * 2.2 + .5, 0, 1)))
    return image_motif("mailles", A)


def repere_etoffe(o, centre=(0, -1), r=14.0):
    """Donne a une piece quelconque le repere en cm dont se servent les broderies : tour du corps, hauteur."""
    P = getV(o)
    a = np.arctan2(P[:, 0] - centre[0], -(P[:, 1] - centre[1]))
    U = np.stack([(a + PI) * r + 3, P[:, 2] + 0, P[:, 2] + 0], 1)
    at = o.data.attributes.get("uvm") or o.data.attributes.new("uvm", "FLOAT_VECTOR", "POINT")
    at.data.foreach_set("vector", U.astype(np.float32).ravel())
    return o


def repere_membre(o, a, b, r=7.0):
    """Meme repere, le long d'un membre a-b."""
    P = getV(o)
    a, b = np.asarray(a, float), np.asarray(b, float)
    d, f, l = repere(a, b)
    q = P - a
    t = q @ d
    q = q - t[:, None] * d
    U = np.stack([(np.arctan2(q @ l, q @ f) + PI) * r + 3, t + 80, t + 80], 1)
    at = o.data.attributes.get("uvm") or o.data.attributes.new("uvm", "FLOAT_VECTOR", "POINT")
    at.data.foreach_set("vector", U.astype(np.float32).ravel())
    return o


def chair_(k, zones, garde, teint, t="auto", ratio=.6, mat="chair", nom="peau", gonfle=0.0, angle=24):
    """Peau visible (ou vetement colle au corps), allegee et etiquetee."""
    q = k.peau(zones, garde, mat, teint=teint, nom=nom)
    if gonfle:
        setV(q, getV(q) + getN(q) * gonfle)
    if ratio < 1:
        apply_mod(q, "DECIMATE", ratio=ratio)
    return tag(net(q, angle), t)


def toison(f, nr, nc, L, w, c, bout, t="cape", wave=0.0, seed=1, dehors=(0, -20, 100), v0=0.0, v1=1.0, ep=.36, garde=None, leve=.5, n=6):
    """Poils en touffes couchees sur la surface f(u, v), posees en quinconce du bas vers le haut. L(u, v) ou nombre."""
    g = np.random.default_rng(seed)
    c, bout = np.asarray(c, float), np.asarray(bout, float)
    P = lambda a, b: np.array([float(x) for x in f(np.array(float(np.clip(a, 0, 1))), np.array(float(b)))])
    out = []
    for i in range(nr):
        v = v1 - (v1 - v0) * (i + .5) / nr
        N = nc(v) if callable(nc) else nc
        for q in range(N):
            u = np.clip((q + .5 + .5 * (i % 2) - .25 + g.uniform(-.28, .28)) / N, .01, .99)
            vv = v + g.uniform(-.25, .25) * (v1 - v0) / nr
            if garde and not garde(u, vv):
                continue
            p = P(u, vv)
            d = unit(P(u, min(1.0, vv + .04)) - P(u, max(0.0, min(1.0, vv + .04) - .06)))
            du = P(u + .02, vv) - P(u - .02, vv)
            nm = unit(np.cross(du, d))
            if nm @ (p - np.asarray(dehors, float)) < 0:
                nm = -nm
            l = (L(u, vv) if callable(L) else L) * g.uniform(.78, 1.25)
            s = np.cross(d, nm) * g.uniform(-.22, .22) * l
            X = [p - d * l * .15 - nm * .2, p + d * l * .22 + nm * leve * 1.1, p + d * l * .62 + nm * leve * 1.6 + s * .4, p + d * l + nm * leve * (1.0 + g.uniform(0, 1.2)) + s]
            cc = c * g.uniform(.72, 1.28)
            q_ = meche4(X, w * g.uniform(.8, 1.25), cc, cc + (bout - cc) * g.uniform(.5, 1.0), n, (.75, 1.05, .92, .55, .02), dehors=nm, ep=ep, vrille=g.uniform(-.5, .5))
            out.append(tag(q_, t, wave))
    return out


def tresse(P, r, c, bout, n=16, t="hair", faces=(1, -1), plat=.72, seed=1, lueur=0.0, mat="crin", axe=(0, -1, 0)):
    """Vraie natte : brins qui passent l'un sur l'autre en chevrons, des deux cotes. r : rayon (nombre ou profil)."""
    g = np.random.default_rng(seed)
    A = spline(np.asarray(P, float), 90)
    T = unit(np.gradient(A, axis=0))
    R = np.interp(np.linspace(0, 1, 90), np.linspace(0, 1, len(np.atleast_1d(r))), np.atleast_1d(r))
    O = unit(np.asarray(axe, float) - T * (T @ np.asarray(axe, float))[:, None])
    S = np.cross(T, O)
    c, bout = np.asarray(c, float), np.asarray(bout, float)
    core = tube(A[::4], R[::4] * .72, 8, M[mat])
    set_col(core, "peint", np.tile((*c * .30, 0), (len(core.data.vertices), 1)).astype(np.float32))
    out = [tag(net(core, 30), t)]

    def p(q, x, y):
        i = float(np.clip(q, 0, 1)) * 89
        k = int(min(i, 88))
        h = i - k
        L = lambda Q: Q[k] * (1 - h) + Q[k + 1] * h
        return L(A) + L(S) * x * L(R) + L(O) * y * L(R)
    dt = 1.0 / (n + 1.4)
    for face in faces:
        for i in range(n):
            s = 1 if i % 2 else -1
            q = i * dt
            X = [p(q - .3 * dt, s * .20, face * .40 * plat), p(q + .35 * dt, s * .92, face * .62 * plat), p(q + 1.15 * dt, s * .74, face * 1.02 * plat), p(q + 1.9 * dt, s * .02, face * 1.0 * plat), p(q + 2.4 * dt, -s * .34, face * .55 * plat)]
            k = i / max(1, n - 1)
            cc = (c + (bout - c) * k ** 1.6) * g.uniform(.82, 1.22)
            w = float(np.interp(k, np.linspace(0, 1, len(np.atleast_1d(r))), np.atleast_1d(r))) * .62
            nm = p(q + dt, 0, face) - p(q + dt, 0, 0)
            out.append(tag(meche4(X, w, cc, cc * 1.25, 8, (.35, .95, 1.05, .9, .25), dehors=nm, ep=.60, mat=mat, lueur=lueur), t))
    return out


def dessus(q, face=1):
    """Decale une piece vers l'avant de l'image, pour les petits ajouts a plat."""
    setV(q, getV(q) + getN(q) * .1 * face)
    return q


def trace_peau(v, D, a, b, pts, w, mat, off=.12, n=26, t="auto", k=None, cotes="l", bouts=(.05, 1, 1, .05), ep=.10):
    """Trait peint sur un membre ou le tronc : pts = [(angle, position)], w largeur ; ruban plat colle a la peau."""
    Q = spline(np.array([(x, y, 0) for x, y in pts], float), n)
    W = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(bouts)), bouts) * w
    G = enroule(v, D, a, b, Q[:, 0][None], Q[:, 1][None], off, 18, 0)[0]
    T = unit(np.gradient(G, axis=0))
    C = np.asarray(a, float) + (np.asarray(b, float) - np.asarray(a, float)) * Q[:, 1][:, None]
    O = unit(G - C)
    S = unit(np.cross(T, O))
    u = np.array((-1, -.5, 0, .5, 1.0))
    V = (G[:, None] + S[:, None] * (W[:, None] * u)[..., None]).reshape(-1, 3)
    cen = np.repeat(C, 5, 0)                                                   # recolle les bords du trait sur la peau
    d = V - cen
    r = np.linalg.norm(d, axis=1)
    K = np.arange(-1.6, 1.61, .2)
    val = v.at(D, (cen[:, None] + d[:, None] / r[:, None, None] * (r[:, None] + K)[..., None]).reshape(-1, 3)).reshape(-1, len(K)) - off
    i = np.argmax(val > 0, 1)
    rr = r + K[np.where(val.max(1) > 0, i, len(K) // 2)]
    V = cen + d / r[:, None] * rr[:, None]
    F = [(i_ * 5 + q, i_ * 5 + q + 1, (i_ + 1) * 5 + q + 1, (i_ + 1) * 5 + q) for i_ in range(n - 1) for q in range(4)]
    o = mesh("trait", V, F, M[mat])
    N = getN(o)
    if (N * (getV(o) - cen)).sum() < 0:
        o.data.flip_normals()
    net(o, 0)
    if k is not None:
        k.membre(o, t, cotes)
        return None
    return tag(o, t)


def cristal_(P, r, froid=((.05, .20, .42), (.36, .78, 1.0), (.90, .98, 1.0)), seed=1, plat=None, seg=5, mat="crin_l", lum=(.30, .55)):
    """Aiguille de glace a facettes : sombre et profonde au pied, blanche a la pointe."""
    o = pointe(P, r, .04, mat, 7, seg, plat, [.62, 1.0, .80, .04], 10)
    V = getV(o)
    P = np.asarray(P, float)
    d = unit(P[-1] - P[0])
    t = np.clip((V - P[0]) @ d / np.linalg.norm(P[-1] - P[0]), 0, 1)
    g = np.random.default_rng(seed)
    f = np.sin(V @ g.uniform(-.5, .5, 3) * 1.4 + seed) * .5 + .5
    a, b, c = (np.asarray(x, float) for x in froid)
    C = melange(np.tile(a, (len(V), 1)), b, sstep(0, .55, t) * (.50 + .5 * f))
    C = melange(C, c, sstep(.50, 1, t) * .85)
    set_col(o, "peint", np.concatenate([C, (lum[0] + lum[1] * f)[:, None]], 1).astype(np.float32))
    return net(o, 9)


def vue_arme(L, nom, d=330, haut=None):
    """Croquis d'une arme seule, vue a plat, de trois quarts et de pres."""
    log("arme", nom, "triangles", sum(len(q.data.loops) - 2 * len(q.data.polygons) for q in L))
    P = np.concatenate([getV(q) for q in L])
    lo, hi = P.min(0), P.max(0)
    c = tuple((lo + hi) / 2)
    croquis("A%s" % nom, [("a", 0, 0, d * 2, (520, 1000), c), ("b", -48, 12, d * 2, (520, 1000), c), ("c", 0, 0, d, (520, 1000), (c[0], c[1], haut or hi[2] - 45)), ("d", -40, 14, d, (520, 1000), (c[0], c[1], haut or hi[2] - 45))])


def point_entree(g, i, arme, reste):
    """Comme principal(), avec en plus le travail 'arme<N>' qui montre l'arme seule."""
    for what in sys.argv[sys.argv.index("--") + 1:]:
        if what.startswith("arme"):
            reset()
            reste()
            vue_arme(arme(), str(i))
        else:
            lance(i, what.startswith("champion"), g)
    log("FINI")


# ------------------------------------------------------------------ Hilda
TEINT = (.640, .400, .310)
ROUX, ROUXC, GIVRE = A3(.250, .062, .020), A3(.560, .185, .060), A3(.52, .86, 1.0)
OURS, OURSC = A3(.300, .325, .380), A3(.760, .760, .740)
HIDE, HIDEC = A3(.080, .050, .036), A3(.330, .235, .150)


def matieres_hilda():
    mats3(laine=((.055, .068, .100), dict(soie=1)), peaub=((.120, .072, .048), dict(soie=1)), cuirh=((.135, .066, .036), dict(rough=.5, edge=1.7, scale=.07, ao=6, bump=.1, cavity=.9)), lin=((.400, .350, .280), dict(soie=1)), peauo=((.240, .255, .300), dict(soie=1)),
          guede=((.045, .240, .460), dict(soie=1, lo=.7, hi=1.3)), gel=((.40, .84, 1.0), dict(glow=1)), eclat=((1.0, 1.0, 1.0), dict(glow=1)))
    mk("fern", (.052, .058, .078), .36, .92, lo=.45, hi=2.3, edge=2.4, scale=.05, ao=5, bump=.07, cavity=.95, genre=None)
    mk("ferc", (.225, .245, .300), .32, .95, lo=.45, hi=1.9, edge=2.1, scale=.05, ao=5, bump=.05, cavity=.9, genre=None)
    mk("maille", (.040, .044, .060), .45, .60, lo=.6, hi=1.7, edge=.8, scale=.05, ao=7, bump=.05, cavity=.9, genre=None)
    mk("glace1", (.028, .175, .400), .14, .10, emis=.16, lo=.5, hi=1.8, edge=1.6, scale=.06, ao=4, cavity=.6, genre=None)
    mk("glace2", (.130, .470, .800), .12, .05, emis=.30, lo=.7, hi=1.45, edge=1.5, scale=.06, ao=4, cavity=.5, genre=None)
    braise_("glace3", (.40, .80, 1.0))
    mailles()
    brode("maille", "mailles", 1.55, (.190, .205, .260), None, .75, .95, rug=.36)
    M["fern"].diffuse_color, M["ferc"].diffuse_color, M["maille"].diffuse_color = (.13, .14, .18, 1), (.36, .39, .46, 1), (.17, .18, .23, 1)
    M["crin"].diffuse_color = (.10, .08, .07, 1)


def hache_givre():
    """Hache de Skarn : deux machoires de fer noir tiennent une lame de glace vive ; crochet de fer au dos."""
    armes.matieres()
    L = [poutre([(0, .6, -66), (0, -.5, -20), (0, .4, 30), (0, 0, 108)], [1.9, 1.75, 1.8, 2.0], [2.2, 2.0, 2.1, 2.4], "bois", (1, 0, 0), 2.6, 9, 20, 20)]
    poignee(L, -24, 20, 2.05, "cuirh" if "cuirh" in M else "cuir", "ferc", 1.9, 1.05)
    bagues(L, [(-26, 1.4, 3.0), (22, 1.4, 3.0), (-52, 1.2, 2.9)], "ferc", seg=8)
    # Douille de fer : bloc forge, joues, coiffe
    L.append(tailler(poutre([(0, 0, 58), (0, 0, 66), (0, 0, 84), (0, 0, 101), (0, 0, 107)], [3.2, 4.3, 4.9, 4.4, 3.0], [3.8, 5.6, 6.4, 5.8, 3.6], "fern", (1, 0, 0), 5, 14, 14, 20), 4.2, .7, 14))
    bagues(L, [(56, 1.7, 3.9), (108, 1.5, 3.7)], "ferc", seg=8)
    # La lame de glace : un grand croissant ebreche, barbe longue vers le manche
    C = [(0, 14.0, 34), (0, 13.5, 52), (0, 12.0, 78), (0, 13.5, 104), (0, 20.0, 127)]
    wa = [(0, 0), (.06, 7.0), (.15, 14.0), (.235, 18.2), (.262, 16.4), (.30, 20.2), (.44, 23.6), (.56, 24.8), (.60, 22.6), (.64, 25.0), (.76, 21.6), (.88, 12.8), (.95, 5.6), (1, 0)]
    wb = [(0, 0), (.08, 1.2), (.22, 3.2), (.34, 7.4), (.50, 8.6), (.66, 7.4), (.80, 3.4), (.92, 1.2), (1, 0)]
    ep = [(0, .15), (.18, 1.8), (.5, 3.4), (.80, 1.9), (1, .12)]
    L += tranche(C, wa, wb, ep, [(-1, .75, "glace1"), (-.20, 1.0, "glace1"), ([(0, .30), (.3, .40), (.5, .30), (.7, .44), (1, .32)], .80, "glace2"), ([(0, .68), (.25, .76), (.5, .67), (.8, .78), (1, .72)], .40, "glace3"), (.93, .12, "eclat" if "eclat" in M else "glace3"), (1, 0, None)], 64, angle=9)
    P = spline(np.array(C, float), 64)
    t_ = np.linspace(0, 1, 64)
    WA, EP = courbe(wa, t_), courbe(ep, t_)
    r = np.random.default_rng(4)

    def sur(q, u_, s):                                                            # point pose sur la face de la lame
        q = int(np.clip(q, 0, 63))
        return A3(s * (EP[q] * float(np.interp(u_, [-.2, .35, .72, .93, 1], [1, .80, .40, .12, 0])) + .03), P[q][1] + WA[q] * u_, P[q][2])
    for i in range(17):                                                           # fractures blanches dans l'epaisseur
        q, u0 = r.integers(9, 54), r.uniform(-.10, .40)
        l, dq = r.uniform(.25, .50), r.uniform(-6, 6)
        for s in (1, -1):
            K = [sur(q, u0, s), sur(q + dq * .35, u0 + l * .35, s), sur(q + dq * .30, u0 + l * .60, s), sur(q + dq, min(.95, u0 + l), s)]
            L.append(net(tube(K, [.04, .30, .22, .03], 4, M["glace3"]), 0))
    # Machoires de fer : trois griffes par face, rivets, gravure givree
    for s in (1, -1):
        for z, l, dz, w in ((69, 21, -11, 3.0), (84, 24, 1.5, 3.4), (98, 20, 11, 2.9)):
            K = [(s * 4.4, 2.0, z), (s * 4.9, 8.0, z + dz * .12), (s * 4.3, 8 + (l - 8) * .55, z + dz * .50), (s * 2.9, l, z + dz)]
            L += tranche(K, [(0, w), (.35, w * .92), (.7, w * .66), (1, 0)], [(0, w), (.35, w * .92), (.7, w * .66), (1, 0)], [(0, 1.7), (.6, 1.2), (1, .2)], [(-1, .1, "ferc"), (-.66, 1, "fern"), (.66, 1, "ferc"), (1, .1, None)], 18, angle=16)
            L.append(net(H.blob((s * 6.3, 5.0, z + dz * .06), (1.0, 1.25, 1.25), "ferc", sub=1), 18))
        L += tranche([(s * 4.5, -1.5, 62), (s * 5.2, -1.2, 84), (s * 4.5, -1.5, 104)], [(0, 1.4), (.5, 2.2), (1, 1.4)], [(0, 1.4), (.5, 2.2), (1, 1.4)], .7, [(-1, .1, "ferc"), (0, 1, "ferc"), (1, .1, None)], 12, angle=14)
        for i, z in enumerate((68, 74.5, 81, 87.5, 94)):                          # runes : batons et branches
            x = s * 6.05
            L.append(net(tube([(x, -1.4, z - 2.3), (x, -1.4, z + 2.3)], .40, 4, M["gel" if "gel" in M else "glace3"]), 0))
            q = (1.4, -1.2, .3, 1.6, -.4)[i]
            L.append(net(tube([(x, -1.4, z + q), (x - s * .15, .3, z + q - 1.3)], .34, 4, M["gel" if "gel" in M else "glace3"]), 0))
    # Crochet au dos, pour ramener l'ennemi
    K = [(0, -3.5, 86), (0, -11.0, 90.5), (0, -19.5, 88.5), (0, -25.0, 79.5), (0, -24.5, 67.5)]
    L += tranche(K, [(0, 5.0), (.3, 3.3), (.65, 2.9), (1, 0)], [(0, 5.0), (.3, 3.2), (.65, 2.7), (1, 0)], [(0, 3.0), (.5, 2.2), (1, .2)], [(-1, .05, "tranchant"), (-.50, .86, "ferc"), (-.34, 1.0, "fern"), (.52, 1.0, "ferc"), (1, .35, None)], 34, angle=18)
    # Eclats de givre pousses sur la douille
    for i, (y, z, l, dy, dx, w) in enumerate(((3.5, 104, 19, .10, .05, 2.5), (-1.5, 106, 15, -.22, -.12, 2.1), (6.8, 102, 13, .42, .16, 2.0), (-4.5, 102, 11, -.55, .10, 1.7), (1.0, 107, 11, .0, .30, 1.6), (9.0, 60, -13, .20, .05, 1.9), (5.5, 59, -9, -.10, -.14, 1.5))):
        d = unit(A3(dx, dy, 1.0 if l > 0 else -1.0)) * abs(l)
        L.append(cristal_([A3(0, y, z), A3(0, y, z) + d * .35, A3(0, y, z) + d], w, seed=i))
    # Talon : masse de fer et croc d'ours
    L.append(tailler(net(lathe([(1.6, -62), (3.0, -63), (3.9, -66), (3.9, -69.5), (2.6, -73), (1.2, -74.5)][::-1], 8, M["fern"], "talon"), 18), 2.4, .6, 14))
    L.append(net(pointe([(0, 0, -73), (0, .6, -78), (0, 2.4, -84), (0, 5.4, -88)], 1.5, .05, "nacre", 9, 6, None, [1.1, 1, .7, .03]), 16))
    ruban_(L, (0, .8, 55), 26, 1.7, "guede" if "guede" in M else "cuir", None, 1, (.2, -.75, -.7))
    ruban_(L, (0, 1.2, 55), 18, 1.4, "cuirh" if "cuirh" in M else "cuir", None, 3, (-.2, -.85, -.45))
    return L


def tete_ours():
    """Peau d'ours blanc : tete naturalisee, machoire du haut seulement, babines relevees. Repere local : museau vers -Y."""
    v = Vol((-15, -22, -11), (15, 15, 15), .36)
    w = v.new()
    w.add(ell((0, 2.5, 2.0), (9.6, 10.0, 8.0)))
    w.add(limb([(0, -4, .8), (0, -10, -.8), (0, -16.0, -1.6)], [6.4, 4.7, 3.7]), 3.0)
    w.add(mir(ell((5.6, -3.0, -2.0), (4.2, 5.6, 4.4))), 2.0)
    w.add(mir(limb([(1.6, -8.4, 3.6), (4.8, -6.6, 5.0), (7.4, -1.0, 5.2)], [1.2, 1.9, 1.2])), 1.2)
    w.sub(mir(ell((4.3, -8.4, 2.2), (2.1, 2.1, 1.35))), .7)
    w.add(ell((0, -18.6, .2), (2.5, 1.6, 1.8)), .6)                                # truffe
    w.sub(mir(ell((1.2, -20.0, -.1), (.55, .9, .55))), .2)
    for z in (0, 1):
        w.sub(limb([(-3.0 + z * .3, -14.0 + 2.6 * z, 1.4 + z * .7), (0, -14.8 + 2.6 * z, 2.4 + z * .7), (3.0 - z * .3, -14.0 + 2.6 * z, 1.4 + z * .7)], [.18, .42, .18]), .5)      # babines froncees
    w.D = smax(w.D, B(v, -(v.Z + 4.4 + .16 * v.Y)), 1.0)                          # coupee au ras de la machoire
    w.sub(limb([(0, -20, -4.6), (0, -10, -5.4), (0, 0, -7.0)], [2.6, 3.9, 5.0]), .8)
    o = v.mesh(w.D, M["crin"], 5600)
    tailler(o, 2.2, .85, 15, 5, lambda P: sstep(3.4, 2.0, np.hypot(np.abs(P[:, 0]) - 4.4, P[:, 2] - 2.2)) * (P[:, 1] < -5))
    P = getV(o)

    def f(p):
        x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
        q = np.sin(p @ A3(.5, .3, .8) + 1) * .5 + .5
        c = melange(np.tile(OURS * 1.35, (len(p), 1)), OURSC, sstep(-2, 5, z) * (.55 + .45 * q))
        c = melange(c, OURS * .8, sstep(-12, -16, y) * .7)
        c = melange(c, A3(.030, .030, .042), sstep(2.6, 1.7, np.hypot(x - 4.3, (z - 2.2) * 1.2)) * (y < -5))
        c = melange(c, A3(.140, .050, .060), sstep(-3.6, -4.6, z))                  # gueule
        return melange(c, A3(.030, .028, .036), sstep(-17.6, -18.4, y) * sstep(-1.4, -.6, z))
    set_col(o, "peint", np.concatenate([np.clip(f(P), 0, 1), np.zeros((len(P), 1))], 1).astype(np.float32))
    L = [net(o, 20)]
    for s in (1, -1):
        L += cabochon((s * 4.2, -9.2, 1.7), .95, .62, "gel", None, (s * .45, -.88, .10), .6, 12, .3)
        L.append(meche4([(s * 1.5, -12.0, 2.3), (s * 3.9, -11.0, 3.2), (s * 6.8, -7.4, 5.0), (s * 9.0, -3.6, 5.2)], 1.25, OURS * .7, OURSC, 7, (.6, 1.1, .9, .5, .03), dehors=(s * .3, -.6, .8), ep=.75))
        for i, (y, l, r_) in enumerate(((-17.4, 1.7, .55), (-16.0, 4.6, 1.05), (-13.0, 2.0, .72), (-10.6, 2.3, .80), (-8.2, 1.9, .75))):      # crocs
            x = s * (1.1, 2.6, 3.2, 3.9, 4.6)[i]
            L.append(net(pointe([(x, y, -3.4), (x * 1.03, y - .1, -3.6 - l * .5), (x * .98, y + .5, -3.8 - l)], r_, .03, "nacre", 6, 6, None, [1, .85, .03]), 14))
        a = np.linspace(0, 1, 9)                                                  # oreille ronde
        g_ = lambda u, w_, s=s: (s * (7.6 + (u * 2 - 1) * 4.0 * np.sin(np.clip(w_, .02, 1) * 2.2 + .45)), 3.6 + 1.8 * (1 - (u * 2 - 1) ** 2) * w_ + 1.0 * w_, 5.6 + 7.2 * w_ * (1 - .32 * (u * 2 - 1) ** 2))
        q = coque(grille(g_, 7, 9), "crin", None, (s * 7.2, -30, 8), .8, .4, .1, .1, 0, 8, 6, False, (0, 0, 0, 0), True, angle=26)
        set_col(q, "peint", np.tile((*OURSC * .82, 0), (len(q.data.vertices), 1)).astype(np.float32))
        L.append(q)
        for i in range(3):
            L.append(meche4([(s * (5.6 + 1.5 * i), 3.0, 7.0), (s * (6.0 + 1.3 * i), 3.0, 9.0), (s * (6.4 + 1.2 * i), 3.6, 11.6 - .5 * i)], .9, OURS, OURSC, 5, (.8, 1, .6, .02), dehors=(0, -1, .3)))
    g = np.random.default_rng(8)
    for i in range(54):                                                           # poil court couche vers la nuque
        y, a = -9.0 + 15.0 * (i // 9) / 5 + g.uniform(-1, 1), -1.5 + 3.0 * (i % 9 + .5 * ((i // 9) % 2)) / 8.5
        q = v.onto(w.D, [(math.sin(a) * 9.0 * (.62 + .38 * sstep(-10, -2, y)), y, 0)], (0, 0, 1), 0)[0]
        if q[2] < .8 or (abs(abs(q[0]) - 4.2) < 2.2 and y < -6):
            continue
        l = g.uniform(3.0, 5.0)
        L.append(meche4([q - (0, .8, .3), q + (q[0] * .03, l * .4, .85), q + (q[0] * .10, l, .15)], 1.05 * g.uniform(.8, 1.2), OURS * g.uniform(1.2, 1.9), OURSC * g.uniform(.85, 1.1), 5, (.6, 1, .7, .02), dehors=(q[0] * .08, -.2, 1), ep=.35))
    r = np.random.default_rng(6)
    for i in range(46):                                                           # touffes : joues, nuque, front
        a = -1.75 + 3.5 * (i % 23) / 22
        lay = i // 23
        n_ = A3(math.sin(a), .25 + .35 * lay, math.cos(a) * .95)
        p = A3(0, 2.0 + 4.0 * lay, 1.6) + n_ * A3(9.6, 8.6, 7.8)
        d = unit(A3(n_[0] * .55, 1.0, n_[2] * .35 - .25))
        l = r.uniform(5.0, 8.5)
        L.append(meche4([p - d * 1.5, p + d * l * .35 + n_ * .9, p + d * l * .75 + n_ * 1.2 + (0, 0, -.6), p + d * l + n_ * .4 + (0, 0, -1.8)], 1.5 * r.uniform(.8, 1.2), OURS * r.uniform(.8, 1.3), OURSC * r.uniform(.85, 1.1), 6, (.7, 1, .9, .5, .02), dehors=n_, ep=.42))
    for q in L:                                                                    # museau d'ours : court et large, pas un museau de loup
        P = getV(q)
        k_ = sstep(-5, -13, P[:, 1])
        P[:, 1] = np.where(P[:, 1] < -5, -5 + (P[:, 1] + 5) * .68, P[:, 1])
        P[:, 0] *= 1 + .16 * k_
        P[:, 2] += .9 * k_
        setV(q, P)
    return L


def champion22():
    reset()
    rig("Quinn")
    matieres_hilda()
    brode("laine", "asanoha", 5.0, (.030, .040, .062), None, .0, .6)
    brode("guede", "asanoha", 4.0, (.100, .420, .700), None, .0, .6)
    bd.PLANS.clear()
    bd.PLANS.update(laine=5.5, peaub=6.5, fern=5.5, cuirh=5.0, lin=4.0)
    o = []
    k = Chair(o, "femme", {"pelvis": 1.20, "spine": 1.22, "chest": 1.24, "clav": 1.30, "neck": 1.30, "upper": 1.66, "fore": 1.58, "mi": 1.46, "hand": 1.20, "thigh": 1.22, "shin": 1.20, "foot": 1.14, "toes": 1.12})
    P_ = [(-1.95, -.10), (-.65, .75), (.55, -.05), (1.95, -.45)]
    bleu, bleuc = (.055, .260, .500), (.110, .430, .720)
    v, T = tete4(k, TEINT, dict(menton=(0, -.35, -.05), menton2=(.30, -.25, -.05), angle=(.50, 0, -.10), arcade=(0, -.05, -.20), racine=(.22, .10, 0), nez=(.85, .20, .05), base_nez=(.38, .15, .10), aile=(.22, .05, .10), pommette=(.40, -.25, -.05), joue=(.05, -.05, .10), bouche=(-.05, 0, .30), levre=(0, -.05, .30), coin_ext=(.20, 0, .05)), 14000, 1.05,
                 retouche=lambda Y: Y + np.stack([-.50 * np.exp(-((Y[:, 2] - .3) / .9) ** 2 - (Y[:, 0] / 1.0) ** 2) * (Y[:, 1] < -3), -.38 * np.exp(-((Y[:, 2] - .5) / .7) ** 2 - (Y[:, 0] / .9) ** 2) * (Y[:, 1] < -3), 0 * Y[:, 0]], 1),
                 iris=(.36, .66, .80), sourcil=ROUX * .75, levres=(.400, .165, .140), fard=bleu, cils=False, fronce=.62, epais=1.25, taches=60,
                 marques=[([(2.6, -1.25), (2.9, -3.4), (2.7, -6.2)], [.55, .46, .04], bleu, .92, True), ([(4.3, -1.15), (4.7, -2.7), (4.6, -4.6)], [.42, .34, .03], bleu, .92, True), ([(1.55, 3.0), (1.75, 5.2), (1.5, 7.6)], [.42, .40, .16], bleu, .90, True), ([(0, 2.7), (0, 5.6)], [.16, .30], bleu, .90, False),
                          ([(2.72, -1.5), (2.98, -3.4)], [.20, .05], bleuc, .8, True), ([(0, -8.35), (0, -9.4), (0, -10.6)], [.26, .30, .20], bleu, .9, False), ([(.95, -8.5), (1.0, -9.8)], [.16, .10], bleu, .9, True),
                          ([(-.55, -.55), (.2, -.75), (.95, -.60)], [.03, .11, .02], (.44, .19, .16), .9, False), ([(1.5, -5.7), (1.25, -7.1), (1.7, -8.6)], [.04, .15, .03], (.82, .52, .43), .95, False), ([(-3.3, 4.6), (-3.75, 2.6), (-3.55, 1.6)], [.03, .17, .05], (.82, .52, .43), .95, False), ([(-3.5, -1.2), (-3.2, -2.6)], [.10, .02], (.82, .52, .43), .95, False),
                          ([(1.75, -2.9), (2.55, -4.6), (3.05, -6.3)], [.02, .075, .02], (.30, .15, .12), .7, True), ([(5.1, -.25), (5.9, -.75)], [.05, .02], (.30, .15, .12), .6, True), ([(5.1, .15), (6.0, .15)], [.05, .02], (.30, .15, .12), .6, True)])
    # Cheveux : tempes plaquees, cinq grosses meches tirees en arriere, natte epaisse sur l'epaule droite
    T.append(tag(tailler(crane_cheveux(v, ROUX * .95, 7.0, 2.2, -7.4, .8, 0, 5.0, gonfle=.9), 2.4, .85), "head"))
    cap = v.nu - 1.2
    r = np.random.default_rng(22)
    for i in range(9):
        x = -.80 + 1.60 * i / 8
        y0, z0 = -.92 + .40 * x * x, .62 - .22 * abs(x) ** 1.5
        D_ = [(x, y0, z0), (x * .95, y0 + .55, z0 + .30 - .20 * abs(x)), (x * .75, y0 + 1.25, z0 - .02), (x * .40 - .10, 1.0, -.10), (-.18, 1.0, -.45)]
        T.append(tag(meche4(sur_crane(v, cap, D_, .1, 2.4, n=9), 2.3 * r.uniform(.85, 1.15), ROUX * r.uniform(.85, 1.5), ROUXC * r.uniform(.7, 1.0), 12, (.30, 1, 1.05, .95, .55), ep=.55, vrille=r.uniform(-.2, .2)), "head"))
    for s in (1, -1):
        for i in range(4):
            z = .25 - i * .20
            T.append(tag(meche4(sur_crane(v, cap, [(s * .97, -.34 + i * .24, z), (s * .95, .25 + i * .20, z - .10), (s * .50, .95, z - .28), (-.15, 1.0, -.50)], 0, 1.8), 1.7, ROUX * r.uniform(.7, 1.1), ROUXC * .7, 9, (.35, 1, .95, .7, .3)), "head"))
    tv, D = k.vt, k.T
    q = tv.onto(D, [(-9.5, 0, 139), (-9.8, 0, 128), (-9.0, 0, 116)], (0, -1, 0), 5.2)
    natte = [E0 + (-1.5, 9.5, -2.0), E0 + (-6.0, 8.5, -8.5), E0 + (-11.5, 2.0, -15.5), E0 + (-12.0, -7.5, -21.5), q[0], q[1], q[2]]
    T += tresse(natte, [3.6, 4.1, 4.0, 3.7, 3.4, 3.0, 2.3], ROUX * 1.1, ROUXC * .95, 17, seed=5)
    e, d = A3(*q[2]), unit(q[2] - q[1])
    T.append(tag(net(tube([e - d * 1.8, e - d * .9, e + d * .9, e + d * 1.8], [2.7, 3.1, 3.1, 2.6], 9, M["ferc"]), 22), "hair"))
    T.append(tag(net(tube([e - d * .5, e + d * .5], [3.4, 3.4], 9, M["gel"]), 20), "hair"))
    for i in range(9):                                                            # pinceau du bout
        a = i * TAU / 9
        f = A3(math.cos(a), .5 * math.sin(a), 0)
        T.append(tag(meche4([e + d * 1.0 + f * .9, e + d * 4.5 + f * 2.0, e + d * 8.5 + f * 1.9, e + d * (12.5 + 2.5 * r.random()) + f * .7], 1.3, ROUX * 1.5, ROUXC * 1.1, 7, (.6, 1, .9, .5, .02), dehors=f), "hair"))
    for s, x in ((1, 1.0), (-1, 1.0)):                                            # deux nattes fines aux tempes, perles de fer
        P = [E0 + (s * 6.4, -4.6, 6.2), E0 + (s * 8.6, -4.0, .5), E0 + (s * 8.9, -4.6, -7.5), E0 + (s * 8.4, -6.4, -15.5)]
        T += tresse(P, [.95, 1.0, .95, .6], ROUX * 1.3, ROUXC, 9, "head", (1,), .8, 7 + s, axe=(s * .8, -.6, 0))
        T.append(tag(net(tube([P[-1] + (0, 0, 1.0), P[-1] - (0, 0, 1.0)], [1.15, 1.15], 7, M["ferc"]), 22), "head"))
    for i, (x, l, y) in enumerate(((.8, 4.0, -8.6), (-1.5, 4.8, -8.4), (-5.7, 11.0, -6.2), (6.0, 12.5, -5.6))):      # meches folles
        s = 1 if x > 0 else -1
        T.append(tag(meche4([E0 + (x * .7, -6.4, 7.4), E0 + (x * 1.10, y - .8, 7.6), E0 + (x * 1.35 + s * .5, y - .9, 7.0 - l * .55), E0 + (x * 1.30 + s * .2, y - .2, 7.4 - l)], .62, ROUX * 1.5, ROUXC * 1.1, 8, (.5, 1, .8, .5, .03)), "head"))
    log("tete")
    # Haubert de mailles, manche gauche de mailles ; bras droit nu
    q = chair_(k, TRONC, lambda p: (p[:, 2] < 152.5) & (p[:, 2] > 90) & (np.hypot(p[:, 0], p[:, 1] - 1) > 7.2 - .0 * p[:, 2]), TEINT, "auto", .42, "maille", "haubert", 1.0)
    o.append(repere_etoffe(q))
    q = chair_(k, BRAS, lambda p: p[:, 0] > 0, TEINT, "auto", .5, "maille", "manche", 1.0)
    o.append(repere_membre(q, k.a, k.b))
    o.append(chair_(k, TRONC, lambda p: (p[:, 2] > 146), TEINT, "auto", .6, nom="cou"))
    q = chair_(k, BRAS + AVANT, lambda p: p[:, 0] < 0, TEINT, "auto", .7, nom="bras")
    o.append(q)
    for c_, t in ((1, "hand_l"), (-1, "hand_r")):
        o.append(chair_(k, MAIN, lambda p, c_=c_: p[:, 0] * c_ > 0, TEINT, t, .6, nom="main"))
    # Peinture de guede sur le bras droit : deux anneaux, dents de loup, trois traits
    ax = (tuple(k.b), tuple(k.a))
    for t_, w in ((.30, .55), (.40, .30)):
        trace_peau(k.vb, k.A, *ax, [(-3.4, t_), (-1.5, t_ + .015), (0, t_), (1.5, t_ + .015), (3.4, t_)], w, "guede", t="upperarm_l", k=k, cotes="r", bouts=(1, 1), n=34)
    for i in range(7):
        a = -2.7 + i * .90
        trace_peau(k.vb, k.A, *ax, [(a, .43), (a + .10, .52), (a + .22, .64)], .95, "guede", t="upperarm_l", k=k, cotes="r", bouts=(1, .6, .05), n=9)
    # Col et plastron de fer noir
    o.append(tag(col_montant(145.5, 151.5, 13.2, 11.4, "maille", "ferc", 1.4, 0, h=lambda u: -1.8 * np.cos(PI * u) ** 8, evase=1.0), "neck"))
    n, m = 14, 40
    w, u = np.linspace(0, 1, n)[:, None], np.linspace(-1, 1, m)[None]
    for dos in (0, 1):
        zt = 143.5 - 4.5 * np.exp(-(u / .34) ** 2) - 3.5 * np.abs(u) ** 4 - 1.0 * dos
        zb = 119.0 - 3.0 * np.exp(-(u / .5) ** 2) + 1.5 * np.abs(u)
        G = enroule(tv, D, (0, -1, 70), (0, -1, 170), (PI if dos else 0) + u * 1.40, (zt + (zb - zt) * w - 70) / 100, 1.9, 34, 2.2)
        G[..., 1] -= (0 if dos else 1) * (1.6 * np.exp(-(u / .13) ** 2) * np.sin(w * PI * .9 + .2))
        o.append(tag(coque(G, "fern", "ferc", (0, -1, 132), 1.1, 1.3, .5, .24, -.7, 36, 14, False, (1, 1, 1, 1), fil=(.8, .4), angle=18), "chest"))
        if dos:
            continue
        Q = tv.onto(D, spline([(0, 0, 137.5), (0, 0, 130), (0, 0, 121.5)], 13), (0, -1, 0), 4.35)      # gravure : un sapin de givre sur l'arete
        o.append(tag(net(tube(Q, [.05, *[.55] * 11, .05], 5, M["gel"]), 0), "chest"))
        for s in (1, -1):
            for z, l, h_ in ((136.0, 5.0, -4.0), (132.0, 8.6, -5.6), (127.4, 11.6, -6.0)):
                Q = tv.onto(D, spline([(s * .4, 0, z), (s * l * .5, 0, z + h_ * .30), (s * l, 0, z + h_)], 9), (0, -1, 0), 3.2)
                Q[:, 1] -= 1.5 * np.exp(-(Q[:, 0] / 2.6) ** 2)
                o.append(tag(net(tube(Q, [.5, .52, .5, .48, .45, .4, .32, .2, .04], 5, M["gel"]), 0), "chest"))
                Q = tv.onto(D, [(s * l * .55, 0, z + h_ * .34), (s * (l * .55 + 1.5), 0, z + h_ * .34 + 2.4)], (0, -1, 0), 3.2)
                o.append(tag(net(tube(Q, [.42, .04], 5, M["gel"]), 0), "chest"))
        for x, z in ((-15.0, 138.5), (15.0, 138.5), (-16.4, 123.0), (16.4, 123.0), (-9.5, 119.6), (9.5, 119.6)):
            p = tv.onto(D, [(x, 0, z)], (0, -1, 0), 3.1)[0]
            o += [tag(q, "chest") for q in rivets([p], [(x * .05, -1, 0)], .95, "ferc")]
    for i in range(3):                                                            # lames du ventre
        z1 = 118.0 - 5.0 * i
        TH = np.linspace(-1, 1, 40)[None]
        Z = z1 + (-6.4 - 1.4 * np.exp(-(TH / .3) ** 2)) * w
        G = enroule(tv, D, (0, -1, 70), (0, -1, 170), TH * 1.7, (Z - 70) / 100, 1.5 + .9 * w - .1 * i, 34, 1.8)
        o.append(tag(coque(G, "fern" if i != 1 else "cuirh", "ferc", (0, -1, 112), .8, .6, .3, .16, -.5, 34, 5, False, (0, 1, 0, 0), angle=20), "belly"))
    o.append(bague(tv, D, 126.5, 1.9, 13.0, -2.45, "cuirh", "ferc", 3.3, .7, t="chest", bord=.35))      # baudrier de la peau d'ours
    # Ours : tete sur l'epaule gauche, toison qui passe derriere la nuque, demi-cape
    S = A3(22.5, .5, 153.0)
    for q in tete_ours():
        o.append(tag(place(q, tuple(S), (-8, 10, 36), 1.14), "pad_l"))
    haut = lambda p: A3(p[0], p[1] - .5, 0) + A3(0, 0, 2.0)
    o += fourrure([(27.5, 4.0, 145), (24.0, 10.0, 149.0), (17.0, 13.0, 152.0), (8.5, 13.5, 153.0), (0, 13.6, 152.4), (-8.0, 12.0, 151.2), (-13.5, 7.5, 150.4), (-15.5, 1.0, 149.5), (-14.0, -6.0, 146.0), (-9.5, -12.0, 140.0)], haut, 8.5, 4, 27, 1.85, tuple(OURS), tuple(OURSC * 1.05), seed=3, base=3.6)
    o += fourrure([(31.0, -6.0, 137.5), (33.0, 1.0, 138.5), (30.5, 8.5, 138.5)], lambda p: A3(1, .1 * p[1], 0), 10.5, 4, 11, 2.0, tuple(OURS), tuple(OURSC), seed=8, t="pad_l", base=4.2)
    dc = dechire(14, 9, (.5, 9.0), 2)

    def peau_cape(u_, v_):
        v_ = np.clip(v_, 0, 1.1)
        g_ = -9.0 + 13.0 * v_ ** 1.6 - 4.0 * np.sin(v_ * PI)                      # bord interieur en biais, bord exterieur large
        d_ = 30.0 + 7.0 * np.sin(v_ * PI * .8)
        x = g_ + (d_ - g_) * u_
        z = 151.0 - (78.0 + 20.0 * np.sin(u_ * PI * .9 + .2) - dc(u_)) * v_ - 4.0 * (u_ - .3) ** 2
        y = 13.0 + 13.0 * v_ ** 1.2 - 9.0 * np.clip(u_ - .55, 0, 1) ** 1.5 * 2 + 1.8 * pli(u_ * 13 + 1) * v_
        return x, y, z
    ond = lambda P: .30 * np.clip((151 - P[:, 2]) / 90, 0, 1) ** 1.4
    o.append(pan(peau_cape, "peauo", None, 20, 22, .7, .5, (0, -20, 100), "cape", ond, (0, 0, 0, 0), "peaub", None, 18, 16))
    o += toison(peau_cape, 13, lambda v_: 11, lambda u_, v_: 8.0 + 5.5 * v_ + 3.0 * (abs(u_ - .5) > .42), 1.75, OURS * .95, OURSC, "cape", ond, 5, v0=.0, v1=1.0, leve=1.1, n=5)
    for s_, zz in ((0.02, 1.02), (.98, 1.0)):                                     # pattes griffues qui pendent
        p = A3(*[float(x) for x in peau_cape(np.array(s_), np.array(zz))])
        for i in range(4):
            c = p + ((i - 1.5) * 1.7, .5, 1.0)
            o.append(tag(net(pointe([c, c + (0, .6, -2.6), c + (0, 2.4, -5.0)], .8, .03, "fern", 7, 6, None, [1, .8, .03]), 16), "cape", .30))
    # Bras droit : brassard de cuir et trois lames de fer ; bras gauche : canon de fer
    a, b, c = k.a, k.b, k.c
    TH_ = np.linspace(-PI, PI, 36, endpoint=False)[None]
    k.membre(coque(enroule(k.vb, k.A, c, b, TH_, np.linspace(.86, .06, 9)[:, None] + .02 * np.cos(TH_), .5, 18, 1.0, True), "cuirh", "ferc", tuple((b + c) / 2), .6, .7, .2, .14, -.2, 36, 9, True, (1, 1, 0, 0), True, angle=26), "lowerarm_l")
    lames_bras(k, "fern", "ferc", .14, .84, 3, 1.5, 1.35, (.62, .62, .48), 2.4, .65, fil=(.5, .3))
    k.membre(tailler(H.blob(tuple(b + (1.2, 1.2, .4)), (7.4, 7.2, 7.4), "fern", sub=3), 4.6, 1.0), "lowerarm_l", "l")      # cubitiere
    k.membre(net(pointe([b + (3, 6.0, 0), b + (5.0, 10.5, 1.0), b + (6.2, 15.0, 4.0)], 2.6, .05, "ferc", 9, 6, None, [1, .7, .03]), 18), "lowerarm_l", "l")
    for q in bandage(k.vb, k.A, c, c + (c - b) * .30, -.35, .75, 4, 1.9, "lin", .5, 6):
        k.membre(q, "hand_l")
    # Ceinture large, boucle ronde gravee, sacoches, corne a boire
    o.append(bague(tv, D, 101.0, 4.6, .4, .8, "cuirh", "ferc", 2.4, 1.0, t="pelvis", bord=.6))
    p = tv.onto(D, [(0, 0, 100.5)], (0, -1, 0), 3.8)[0]
    o += [tag(net(q, 22), "pelvis") for q in cabochon(tuple(p), 5.0, 5.0, "fern", "ferc", (0, -1, 0), 1.5, 12, .9)]
    for i in range(6):
        a_ = i * TAU / 6 + .26
        e_ = A3(math.cos(a_), 0, math.sin(a_))
        o.append(tag(net(tube([p + e_ * 1.0 + (0, -1.6, 0), p + e_ * 2.6 + (0, -1.35, 0), p + e_ * 4.0 + (0, -.95, 0)], [.42, .40, .30], 5, M["gel"]), 0), "pelvis"))
    for x, y, z, sx, sz in ((-17.0, -7.0, 95.0, 3.6, 4.6), (17.6, -5.0, 94.5, 3.2, 4.2)):
        rz = math.degrees(math.atan2(-x, -y))
        for q in (poutre([(0, 0, -sz), (0, 0, sz)], [sx], [2.5], "cuirh", (0, 1, 0), 3.4, 12, 4, 20), poutre([(0, -.4, sz * .1), (0, -.4, sz * 1.05)], [sx * 1.08], [2.9], "cuir", (0, 1, 0), 3.4, 12, 3, 20), net(H.blob((0, -3.3, sz * .15), (.95, .7, .95), "ferc", sub=2), 22)):
            o.append(tag(place(tailler(q, 2.6, .5), (x * 1.05, y * 1.05, z), (0, 0, -rz)), "pelvis"))
    # Jupe : cuir epais borde de fourrure brune, longue a droite, ouverte sur la cuisse gauche
    PR = [(17.0, 99.0), (20.0, 90.0), (23.5, 76.0), (26.5, 60.0)]

    def jup(u_, v_):
        a_ = .62 + (TAU - .80) * u_                                                # fente devant, un peu a gauche
        r_ = np.interp(v_, np.linspace(0, 1, 4), [x[0] for x in PR])
        z = 99.0 - (37.0 + 6.0 * np.sin(a_ * .5 + .9) ** 2) * v_
        r_ = r_ + 1.3 * pli(a_ * 7 + .6 * np.sin(a_ * 2)) * v_
        return np.sin(a_) * r_, -1.5 - np.cos(a_) * r_ * .84, z
    ondj = lambda P: .22 * np.clip((99 - P[:, 2]) / 42, 0, 1) ** 1.4
    o.append(pan(jup, "peaub", "cuirh", 16, 80, .8, 1.0, (0, -1.5, 80), "skirt", ondj, (0, 1, 1, 1), None, (.9, .35), 60, 12))
    o += toison(jup, 3, 38, 9.0, 2.05, HIDE, HIDEC, "skirt", ondj, 8, (0, -1.5, 80), .74, 1.03, leve=.8, n=5)
    o += toison(jup, 1, 34, 8.0, 1.9, HIDE * .9, HIDEC * .85, "skirt", ondj, 9, (0, -1.5, 80), .02, .16, leve=.9, n=5)
    f = lambda u_, w_: ((u_ * 2 - 1) * (6.6 + 2.0 * w_) + 1.5, -17.0 - 6.0 * w_ + 1.2 * np.abs(u_ * 2 - 1) ** 2 + .8 * pli(u_ * 9 + 1) * w_, 98 - (45 + 3.0 * np.cos(u_ * 17)) * w_)
    o.append(pan(f, "laine", "guede", 22, 20, .55, 1.4, (0, 30, 70), "skirt", .30, (0, 1, 1, 1), None, (.9, .5), 14, 18))
    ep_ = lambda u_, s_, e_: (15.2 + .32 * s_ + e_ * .8 - 6.0 * (u_ * 2 - 1) ** 2, -5.5 + (u_ * 2 - 1) * (10.5 + .05 * s_), 96.0 - s_)
    for q in rangs(ep_, 4, 7.4, "fern", "ferc", (0, -3, 80), 2.0, 1.6, 1.2, 0, .8, .75, fil=(.6, .35)):      # tassette de fer a gauche
        o.append(tag(q, "skirt"))
    # Jambes : laine, bandes croisees, bottes de fourrure ; greve de fer a gauche
    k.membre(fourreau(k.g + (0, 0, -8), k.h + (.4, 0, 0), (0, 1), ([0, .10, .30, .62, 1], [7.6, 8.6, 9.6, 11.0, 11.4]), "laine", None, 5, .7, 28, 52, fronce=((.12, .10, 40, 1.0), (.80, .12, 34, .8)), seed=3, nv=24))
    F = chausse(k, "cuirh", "sombre", 42, 0, 1.12)
    for q in bandage(k.vj, F, k.p, k.g, .20, .74, 6, 1.6, "lin", .5, 4):
        k.membre(q, "calf_l", "r")
    vj = k.vj
    k.membre(tailler(plaque(vj, F, .1, 1.3, np.maximum(vj.Z - 2.4, .02 - vj.Z), "sombre", 1500, .3), 3.0, .6), "foot_l")
    k.membre(tailler(plaque(vj, F, .2, 1.2, np.maximum(vj.Y + 12.5 + .3 * vj.Z, 1.6 - vj.Z), "fern", 1300, .3), 3.0, .8), "foot_l")
    jambiere(k, F, "fern", "ferc", 9, 42, 1.45, 1.8, 1.6, 6.5, .9, fil=(.6, .4))
    sangles_nettes(k, F, (13, 24), "cuir", "ferc", 1.1)
    for s in (1, -1):
        an = np.linspace(0, TAU, 13)
        c0 = k.p + (k.g - k.p) * .80
        o += fourrure(np.stack([s * (c0[0] + np.cos(an) * 6.6), c0[1] + np.sin(an) * 6.8, c0[2] + 1.0 + 0 * an], 1), lambda p, s=s: p - A3(s * c0[0], c0[1], p[2]), 7.0, 3, 17, 1.8, tuple(HIDE), tuple(HIDEC), seed=11 + s, t="calf_l" if s > 0 else "calf_r", base=2.7)
    o += [to_hand(q, -1) for q in hache_givre()]
    log("corps")
    return o, T


if __name__ == "__main__":
    point_entree(globals(), 22, hache_givre, matieres_hilda)
