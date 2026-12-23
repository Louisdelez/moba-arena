"""Compagnons des champions : creatures posees dans le jeu (SM_C_...).  Avant = +X, gauche = +Y, pieds a z=0, centimetres du jeu.

Croquis en couleurs a plat (quelques secondes) : blender -b --factory-startup -P Art/compagnons.py -- k_ours   -> Saved/Art/preview/K_SM_C_Ours.png
Version peinte, exportee :                      blender -b --factory-startup -P Art/compagnons.py -- ours     -> SM_C_Ours.mesh, T_C_Ours_*.png, apercus
"""
import importlib.util
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import units as U
from heros4 import *
from units import anim, piece

_s = importlib.util.spec_from_file_location("peintre_sbires", peintre.__file__)      # le peintre des sbires, avant la patte des champions : memes matieres dans le jeu
PS = importlib.util.module_from_spec(_s)
_s.loader.exec_module(PS)
peintre.peins = PS.peins
ell3, limb3 = ell, limb                                        # volumes (sdf)
PEINT = os.environ.get("MOBA_ESSAI") is None                   # essai : petite texture
CUIT = [True]


# ------------------------------------------------------------------ Matieres
def commun():
    """Palette partagee : metaux, cuirs, os, tissu d'equipe, lueurs."""
    M.clear()
    PS.GR.clear()
    V = (1, 1, .22)
    mk("equipe", (.30, .30, .30), .88, lo=.42, hi=1.9, team=1, streak=V, edge=.8, bump=.3, bump_scale=1.0, cool=0)
    mk("equipe_m", (.30, .30, .30), .40, .4, lo=.42, hi=1.9, team=1, edge=1.6, cool=0)
    mk("equipe_l", (.85, .85, .85), .30, team=1, emis=1, edge=0, cavity=0, ao=2, cool=0, lo=.8, hi=1.1)
    mk("fer", (.098, .102, .128), .44, .8, lo=.32, hi=2.3, edge=1.8, ao=9)
    mk("sombre", (.030, .032, .046), .5, .7, lo=.4, hi=2.4, edge=1.9, ao=9)
    mk("acier", (.360, .395, .480), .40, .8, lo=.62, hi=1.4, edge=1.9, ao=5, bump=.05, genre=None)
    mk("argent", (.400, .450, .560), .40, .8, lo=.50, hi=1.6, edge=1.7, ao=5, bump=.06, genre=None)
    mk("laiton", (.430, .235, .066), .42, .85, lo=.36, hi=1.7, edge=1.4, ao=7, cool=.2)
    mk("or_p", (.560, .310, .080), .38, .85, lo=.5, hi=1.6, edge=1.4, ao=5, genre=None)
    mk("cuivre", (.420, .150, .062), .36, .9, lo=.36, hi=1.8, edge=1.5, ao=8)
    mk("cuir", (.105, .052, .028), .70, lo=.35, hi=2.0, edge=1.4, ao=8)
    mk("cuir_n", (.034, .024, .028), .66, lo=.4, hi=2.2, edge=1.5, ao=8)
    mk("bois", (.120, .070, .040), .84, lo=.4, hi=1.9, streak=(1, 1, .15), edge=1.1, bump=.6, ao=9)
    mk("os", (.420, .350, .245), .58, lo=.45, hi=1.55, streak=(1, 1, .4), edge=.9, ao=8)
    mk("noir", (.012, .010, .018), .85, edge=.2)
    mk("verni", (.022, .018, .030), .16, edge=1.2, lo=.6, hi=2.2, genre=None)
    mk("filrouge", (.520, .022, .018), .6, lo=.6, hi=1.5, edge=.6, ao=3, genre=None)
    mk("corde", (.255, .185, .110), .9, lo=.45, hi=1.6, edge=.8, ao=5, genre=None)


def lueur(nom, c, force=1.0, lo=.8, hi=1.4, **kw):
    mk(nom, c, .3, 0.0, **{**dict(emis=force, edge=.5, cavity=.12, ao=3, cool=0, lo=lo, hi=hi, genre=None), **kw})


def _noeuds(nom):
    k = object.__new__(Nodes)
    k.m, k.t = M[nom], PASS[M[nom].name]["tree"]
    return k, PASS[M[nom].name]


def peinte(nom, rough=.8, metal=0.0, lueur_=False, marque=None, genre=None, **kw):
    """Matiere dont la couleur vient des sommets (attribut "peint", alpha = lueur).
    marque = (couleur, lueur) : dessin a bord net la ou l'attribut "champ" (rouge) depasse zero ; vert : seconde marque."""
    mk(nom, (.90, .90, .90), rough, metal, **{**dict(lo=.70, hi=1.12, edge=1.0, ao=9, cavity=.9, genre=genre), **kw})
    k, p = _noeuds(nom)
    at = k.n("Attribute", attribute_name="peint")
    c = k.mix(1.0, p["C"], at.outputs["Color"], "MULTIPLY")
    em = at.outputs["Alpha"] if lueur_ else 0.0
    if marque:
        ch = k.n("Attribute", attribute_name="champ")
        sp = k.n("SeparateColor")
        k.l(ch.outputs["Color"], sp.inputs[0])
        for s, (col, e) in zip(sp.outputs, marque):
            m = k.ramp(k.math("ADD", s, k.math("MULTIPLY", k.math("SUBTRACT", k.noise(.35, 3, seed=9), .5), .9)), -.30, .30)
            c = k.mix(m, c, k.mix(1.0, p["C"], col, "MULTIPLY"))
            em = k.math("ADD", k.math("MULTIPLY", em, 1.0), k.math("MULTIPLY", m, e), clamp=True) if e or not isinstance(em, float) else em
    p["C"] = c
    if not isinstance(em, float):
        ca = k.n("CombineColor")
        for s, q in zip(ca.inputs, (kw.get("team", 0.0), em, 0.0)):
            k.val(s, q)
        p["A"] = ca.outputs[0]
    return M[nom]


# ------------------------------------------------------------------ Couleur par sommet
def teint(o, f, alpha=0.0):
    """f(P, N) -> (n, 3) couleurs lineaires."""
    P, N = getV(o), getN(o)
    C = np.broadcast_to(np.asarray(f(P, N) if callable(f) else f, float), (len(P), 3))
    a = np.broadcast_to(np.asarray(alpha(P, N) if callable(alpha) else alpha, float), (len(P),))
    set_col(o, "peint", np.concatenate([np.clip(C, 0, 1), a[:, None]], 1).astype(np.float32))
    return o


def champ(o, *f):
    """Distances signees (cm, positives dans la marque) lues par la matiere."""
    P = getV(o)
    C = np.full((len(P), 4), -9.0, np.float32)
    for i, g in enumerate(f):
        C[:, i] = np.clip(g(P), -9, 9)
    set_col(o, "champ", C)
    return o


def mel(a, b, k):
    a, b = np.asarray(a, float), np.asarray(b, float)
    return a + (b - a) * np.clip(np.asarray(k, float), 0, 1)[..., None]


def gs(P, c, s):
    return np.exp(-(((P - np.asarray(c, float)) / s) ** 2).sum(1))


# ------------------------------------------------------------------ Volumes
def miy(p):
    """Forme et son reflet en Y."""
    f, a, b = p
    m = max(abs(a[1]), abs(b[1]))
    return (lambda x, y, z: f(x, np.abs(y), z)), np.array([a[0], -m, a[2]]), np.array([b[0], m, b[2]])


def fonds(L, h=1.2, marge=4):
    """Fond une liste [(forme, fusion)] dans un volume ajuste ; ("-", forme, fusion) creuse."""
    lo, hi = np.full(3, 1e9), np.full(3, -1e9)
    for q in L:
        if q[0] != "-":
            lo, hi = np.minimum(lo, q[0][1]), np.maximum(hi, q[0][2])
    v = Vol(lo - marge, hi + marge, h)
    for q in L:
        if q[0] == "-":
            v.sub(q[1], q[2])
        else:
            v.add(q[0], q[1])
    return v


def reflet(o):
    """Copie de l'autre cote (Y), attributs compris."""
    c = copy(o)
    setV(c, getV(c) * (1, -1, 1))
    c.data.flip_normals()
    if "net" in o:
        c["net"] = 1
    return c


def tris(L):
    return sum(len(q.data.loops) - 2 * len(q.data.polygons) for q in L)


def surface(o, n, seed=1, ou=None):
    """n points au hasard sur la surface : positions et normales."""
    g = np.random.default_rng(seed)
    me = o.data
    me.calc_loop_triangles()
    T = np.empty(len(me.loop_triangles) * 3, np.int32)
    me.loop_triangles.foreach_get("vertices", T)
    T = T.reshape(-1, 3)
    P, N = getV(o).astype(float), getN(o).astype(float)
    a, b, c = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]
    ar = np.linalg.norm(np.cross(b - a, c - a), axis=1)
    if ou is not None:
        ar = ar * np.clip(ou((a + b + c) / 3), 0, None)
    k = g.choice(len(T), n, p=ar / ar.sum())
    u, v = g.random(n), g.random(n)
    f = u + v > 1
    u[f], v[f] = 1 - u[f], 1 - v[f]
    w = np.stack([1 - u - v, u, v], 1)
    p = (P[T[k]] * w[..., None]).sum(1)
    q = (N[T[k]] * w[..., None]).sum(1)
    return p, unit(q)


def espace(P, d):
    """Garde des points distants d'au moins d."""
    from mathutils.kdtree import KDTree
    K, pris = [], []
    cell = {}
    for i, p in enumerate(P):
        c = tuple(np.floor(p / d).astype(int))
        ok = True
        for x in (-1, 0, 1):
            for y in (-1, 0, 1):
                for z in (-1, 0, 1):
                    for q in cell.get((c[0] + x, c[1] + y, c[2] + z), ()):
                        if ((P[q] - p) ** 2).sum() < d * d:
                            ok = False
        if ok:
            pris.append(i)
            cell.setdefault(c, []).append(i)
    return np.array(pris, int)


def poignees(C, D, N, L, r, mat, haut=.9, seg=4):
    """Points de couture : petits arceaux de fil, tous dans un seul maillage. C centres, D direction, N normale, L demi-longueur."""
    C, D, N = (np.asarray(x, float) for x in (C, D, N))
    D = unit(D - N * (D * N).sum(1)[:, None])
    S = np.cross(D, N)
    L = np.broadcast_to(np.asarray(L, float), (len(C),))[:, None]
    A = [C - D * L - N * r * 1.2, C - D * L * .45 + N * haut * r * 1.6, C + D * L * .45 + N * haut * r * 1.6, C + D * L - N * r * 1.2]
    V, F = [], []
    a = np.arange(seg) * TAU / seg + PI / 4
    n = len(C)
    for q in A:
        V.append(q[:, None] + (S[:, None] * np.cos(a)[None, :, None] + N[:, None] * np.sin(a)[None, :, None]) * r)
    V = np.stack(V, 1).reshape(-1, 3)                          # n, 4, seg
    for i in range(n):
        o0 = i * 4 * seg
        for j_ in range(3):
            for k in range(seg):
                F.append((o0 + j_ * seg + k, o0 + j_ * seg + (k + 1) % seg, o0 + (j_ + 1) * seg + (k + 1) % seg, o0 + (j_ + 1) * seg + k))
    o = mesh("points", V, F, M[mat])
    bpy_normales(o)
    return o


def touffes(P, D, N, L, w, mat, c, bout, seed=1, n=5, arc=.35):
    """Touffes de poil taillees : lames a six pans, toutes dans un maillage. P racines, D sens du poil, N normale, L longueurs, w demi-largeur."""
    g = np.random.default_rng(seed)
    m = len(P)
    P, N = np.asarray(P, float), np.asarray(N, float)
    D = unit(np.asarray(D, float))
    L, w = np.broadcast_to(L, (m,)).astype(float), np.broadcast_to(w, (m,)).astype(float)
    t = np.linspace(0, 1, n)
    W = np.interp(t, [0, .3, .65, 1], [.75, 1, .72, .03])
    S0 = unit(np.cross(D, N))
    x, y = np.array([-1, 0, 1, 0]), np.array([0, .62, 0, -.25])
    X = P[:, None] - N[:, None] * (w * .4)[:, None, None] + D[:, None] * (L[:, None] * t[None])[..., None] + N[:, None] * (L[:, None] * arc * (t - t ** 2 * .75)[None])[..., None]
    V = X[:, :, None] + S0[:, None, None] * (w[:, None] * W[None])[..., None, None] * x[None, None, :, None] + N[:, None, None] * (w[:, None] * W[None])[..., None, None] * y[None, None, :, None]
    q = 4
    i, a, b = np.meshgrid(np.arange(m), np.arange(n - 1), np.arange(q), indexing="ij")
    o0 = (i * n * q + a * q).ravel()
    b = b.ravel()
    F = np.stack([o0 + b, o0 + (b + 1) % q, o0 + q + (b + 1) % q, o0 + q + b], 1)
    o = mesh("touffes", V.reshape(-1, 3), F, M[mat])
    bpy_normales(o)
    c, bout = np.broadcast_to(np.asarray(c, float), (m, 3)), np.broadcast_to(np.asarray(bout, float), (m, 3))
    k = sstep(.25, 1.0, t)[None, :, None]
    C = (c[:, None] * (1 - k) + bout[:, None] * k) * g.uniform(.82, 1.18, (m, 1, 1))
    C = np.repeat(C[:, :, None], q, 2) * np.array([.92, 1.12, .92, .6])[None, None, :, None]
    set_col(o, "peint", np.concatenate([np.clip(C, 0, 1).reshape(-1, 3), np.zeros((m * n * q, 1))], 1).astype(np.float32))
    set_col(o, "champ", np.full((m * n * q, 4), -9, np.float32))
    return net(o, 30)


# ------------------------------------------------------------------ Fin : allegement, cuisson, export, apercus
def cadre_(objs):
    P = np.concatenate([getV(q) for q in objs])
    lo, hi = P.min(0), P.max(0)
    return (lo + hi) / 2, float(np.linalg.norm(hi - lo) / 2), lo, hi


VUES_C = (("jeu", -38, 34), ("face", 0, 6), ("cote", -90, 6), ("dos", 148, 26))


def colle_vues(nm, n, prefixe, cols=2):
    T = []
    for i in range(n):
        im = bpy.data.images.load(os.path.join(PREVIEW, "_%s_%d.png" % (nm, i)))
        im.colorspace_settings.name = "Non-Color"
        T.append(pixels(im)[:, :, :3])
        bpy.data.images.remove(im)
        os.remove(os.path.join(PREVIEW, "_%s_%d.png" % (nm, i)))
    R = [np.concatenate(T[i:i + cols], 1) for i in range(0, n, cols)]
    save_png(prefixe + nm, np.concatenate(R[::-1], 0), False, PREVIEW)


def croquis_(o, nm, vues=VUES_C, px=440):
    """Couleurs a plat, quatre vues sur une planche."""
    from mathutils import Vector
    s = bpy.context.scene
    s.render.engine = "BLENDER_WORKBENCH"
    sh = s.display.shading
    sh.light, sh.color_type, sh.show_cavity, sh.cavity_type, sh.show_shadows, sh.shadow_intensity = "STUDIO", "VERTEX", True, "BOTH", True, .45
    for q in o:
        me = q.data
        vi = np.empty(len(me.loops), np.int32)
        me.loops.foreach_get("vertex_index", vi)
        mi = np.empty(len(me.polygons), np.int32)
        me.polygons.foreach_get("material_index", mi)
        n = np.empty(len(me.polygons), np.int32)
        me.polygons.foreach_get("loop_total", n)
        C = np.array([(*m.diffuse_color[:3], 1) for m in me.materials])[np.repeat(mi, n)]
        if "peint" in me.color_attributes:
            p = np.array([m.name.startswith(("crin", "peint")) for m in me.materials])[np.repeat(mi, n)]
            C[p] = get_col(q, "peint")[vi][p] * 1.15
            if "champ" in me.color_attributes:
                h = get_col(q, "champ")[vi]
                for z_, col in enumerate(((.30, .74, 1.0), (.045, .055, .095))):
                    C[p & (h[:, z_] > 0), :3] = col
            C[:, 3] = 1
        a = me.color_attributes.new(name="aplat", type="FLOAT_COLOR", domain="CORNER")
        a.data.foreach_set("color", C.astype(np.float32).ravel())
        me.color_attributes.active_color = a
    sh.show_object_outline, sh.object_outline_color = False, (.02, .01, .03)
    sh.background_type, sh.background_color = "VIEWPORT", (.05, .06, .09)
    c, R, _, _ = cadre_(o)
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
    bpy.context.collection.objects.link(cam)
    s.camera, cam.data.clip_end = cam, 9000
    cam.data.angle = math.radians(24)
    s.render.resolution_x = s.render.resolution_y = px
    s.render.image_settings.file_format = "PNG"
    for i, (_, az, el, *z) in enumerate(vues):
        a, e = math.radians(az), math.radians(el)
        d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
        cam.location, cam.rotation_euler = Vector([float(x) for x in (z[1] if z else c)]) + d * (z[0] if z else 1) * (R / math.sin(math.radians(12)) * .78), d.to_track_quat("Z", "Y").to_euler()
        s.render.filepath = os.path.join(PREVIEW, "_%s_%d.png" % (nm, i))
        bpy.ops.render.render(write_still=True)
    colle_vues(nm, len(vues), "K_")
    log("croquis", nm)


def dessus(o, c):
    """Point de la piece le plus proche de c, et sa normale."""
    P = getV(o)
    k = int(((P - np.asarray(c)) ** 2).sum(1).argmin())
    return P[k].astype(float), getN(o)[k].astype(float)


def fige(o):
    o["fige"] = 1
    return o


def epaisse(o, f):
    """Suit un membre : poids progressif. f(P) -> 0..1"""
    return np.clip(f(getV(o)), 0, 1)


def finir(o, nm, cible=24000, res=1024, pied=True, avant=(1, 0, 0), vues=VUES_C, sommet=None, touche=None, az=-35, el=28, garde=(), e=1.0, dz=0.0):
    """Allege au budget, puis croquis ou cuisson complete. e : mise a l'echelle finale (hanche comprise)."""
    for q in o:
        if "anim" not in q.data.color_attributes:
            anim(q)
        if e != 1 or dz:
            setV(q, getV(q) * e + (0, 0, dz))
            A = get_col(q, "anim")
            A[:, 1] = np.clip(A[:, 1] * e, 0, 1)
            set_col(q, "anim", A)
    n = tris(o)
    gros = [q for q in o if tris([q]) > 500 and q.name.split(".")[0] not in garde and "fige" not in q]
    libre = tris(gros)
    if n > cible and libre:
        r = max(.12, (cible - (n - libre)) / libre)
        for q in gros:
            apply_mod(q, "DECIMATE", ratio=r)
            if "net" not in q:
                q.data.polygons.foreach_set("use_smooth", [True] * len(q.data.polygons))
    c, R, lo, hi = cadre_(o)
    lourd = {}
    for q in o:
        k = (q.name.split(".")[0], q.data.materials[0].name)
        lourd[k] = lourd.get(k, 0) + tris([q])
    log("lourd", sorted(((b, *a) for a, b in lourd.items()), reverse=True)[:9])
    log(nm, "pieces", len(o), "triangles", n, "->", tris(o), "taille", [round(float(x), 1) for x in hi - lo], "bas", round(float(lo[2]), 1), "haut", round(float(hi[2]), 1))
    if not CUIT[0]:
        return croquis_(o, nm, vues)
    res = res if PEINT else res // 2
    for q in o:
        for k in [a.name for a in q.data.color_attributes if a.name not in ("anim", "peint", "champ", "champ2", "tint")]:
            q.data.color_attributes.remove(q.data.color_attributes[k])
    o = join(o, nm)
    unwrap(o, 66, .003)
    h = sommet or float(hi[2])
    bake(o, nm[3:], res, 20, touche or float(np.clip(R * .014, .55, 4)), avant, (float(lo[2]), float(lo[2]) + (h - float(lo[2])) * .7, .55) if pied is True else pied)
    export(o, nm, get_col(o, "anim"))
    d = R / math.sin(math.radians(17.5)) * .82
    for i, (_, a, e, *z) in enumerate(vues):
        preview("_%s_%d" % (nm, i), tuple(float(x) for x in (z[1] if z else c)), d * (z[0] if z else 1), a, e, (440, 440), 24)
    colle_vues(nm, len(vues), "V_")
    preview(nm, tuple(float(x) for x in c), d, az, el, (640, 640), 40)
    bpy.data.objects.remove(o)


# ------------------------------------------------------------------ Bastien, l'ours rapiece
VELOURS = np.array([(.300, .062, .040), (.420, .205, .030), (.020, .150, .165), (.105, .045, .085)])      # brique, moutarde, canard, prune


def velours(nom="peint_velours"):
    """Quatre velours : l'attribut champ2 porte la distance a chaque couleur, la plus proche gagne, un trait sombre marque la couture."""
    mk(nom, (.90, .90, .90), .92, lo=.62, hi=1.15, edge=.9, bump=.35, bump_scale=.9, streak=(1, 1, .5), ao=14, genre="tissu")
    k, p = _noeuds(nom)
    at = k.n("Attribute", attribute_name="champ2")
    sp = k.n("SeparateColor")
    k.l(at.outputs["Color"], sp.inputs[0])
    d = [*sp.outputs, at.outputs["Alpha"]]
    m = k.math("MINIMUM", k.math("MINIMUM", d[0], d[1]), k.math("MINIMUM", d[2], d[3]))
    c, tot = (0.0, 0.0, 0.0), None
    for q, col in zip(d, VELOURS):
        w = k.ramp(k.math("SUBTRACT", q, m), .08, .0, smooth=False)
        c = k.mix(w, c, tuple(col))
        s = k.ramp(k.math("SUBTRACT", q, m), 2.4, .5)
        tot = s if tot is None else k.math("ADD", tot, s)
    cout = k.math("SUBTRACT", tot, 1.0, clamp=True)
    c = k.mix(1.0, p["C"], c, "MULTIPLY")
    p["C"] = k.mix(k.math("MULTIPLY", cout, .80), c, k.mix(1.0, c, (.20, .14, .20), "MULTIPLY"))


class Patron:
    """Decoupe du patchwork : graines reparties sur tout le corps, quatre couleurs, voisins differents."""

    def __init__(s, P, n, seed=4):
        g = np.random.default_rng(seed)
        S = [P[g.integers(len(P))]]
        d = np.linalg.norm(P - S[0], axis=1)
        for _ in range(n - 1):
            k = int(np.argmax(d * g.uniform(.75, 1.0, len(d))))
            S.append(P[k])
            d = np.minimum(d, np.linalg.norm(P - P[k], axis=1))
        s.S = np.array(S)
        D = np.linalg.norm(s.S[:, None] - s.S[None], axis=2)
        s.c = np.full(n, -1)
        use = np.zeros(4)
        for i in range(n):
            pen = np.array([sum(1 / (D[i, j_] + 1) ** 2 for j_ in range(n) if s.c[j_] == q) for q in range(4)]) + use * 2e-5
            s.c[i] = int(np.argmin(pen))
            use[s.c[i]] += 1

    def dist(s, P):
        Q = P + 5.0 * np.stack([fbm(P / 26 + 3 * i, 2, 5 + i) for i in range(3)], 1)
        d = np.linalg.norm(Q[:, None] - s.S[None], axis=2)
        return np.stack([d[:, s.c == q].min(1) for q in range(4)], 1), d

    def pose(s, o, bosse=1.6):
        """Gonfle chaque piece, creuse la couture, colorie."""
        P, N = getV(o), getN(o)
        d, _ = s.dist(P)
        e = np.sort(d, 1)
        b = e[:, 1] - e[:, 0]
        setV(o, P + N * (bosse * (sstep(0, 9, b) - .75))[:, None])
        d, _ = s.dist(P)
        set_col(o, "champ2", d.astype(np.float32))
        set_col(o, "peint", np.concatenate([VELOURS[d.argmin(1)], 0 * P[:, :1]], 1).astype(np.float32))
        return o

    def coutures(s, o, pas=5.2, seed=1, ou=None, L=3.5, r=.95):
        P, N = surface(o, 60000, seed, ou)
        d, _ = s.dist(P)
        i = np.argsort(d, 1)
        e = np.take_along_axis(d, i, 1)
        k = np.nonzero((e[:, 1] - e[:, 0] < .8) & (e[:, 2] - e[:, 0] > 2.2))[0]
        k = k[espace(P[k], pas)]
        h = 1.0
        a, b = i[k, 0], i[k, 1]
        G = np.stack([(lambda dd: dd[np.arange(len(k)), a] - dd[np.arange(len(k)), b])(s.dist(P[k] + h * np.eye(3)[q])[0]) - (e[k, 0] - e[k, 1]) for q in range(3)], 1)
        g = np.random.default_rng(seed)
        T = np.cross(unit(G), N[k])
        return poignees(P[k], unit(G) + T * np.where(g.random(len(k)) < .3, g.uniform(-.8, .8, len(k)), .22)[:, None], N[k], g.uniform(.85, 1.2, len(k)) * L, r, "filrouge")


def bouton(c, n, R, mat, fil="filrouge", trous_=4, e=1.6, seg=20):
    """Gros bouton cousu : bourrelet, creux, trous, croix de fil."""
    c, n = np.asarray(c, float), unit(n)
    f = np.array((0, 0, 1.0)) if abs(n[2]) < .9 else np.array((1.0, 0, 0))
    h = unit(f - n * (f @ n))
    s = np.cross(h, n)
    B = np.stack([s, h, n], 1)
    L = [net(lathe([(.01, e * .9), (R * .62, e * .9), (R * .74, e * 1.45), (R * .90, e * 1.5), (R, e * .8), (R * .96, 0)], seg, M[mat], cap=False), 34)]
    r = R * .27
    q = [(x * r, y * r) for x in (-1, 1) for y in (-1, 1)]
    for x, y in q if trous_ == 4 else ():
        L.append(place(lathe([(R * .125, e * .5), (R * .125, e * .98), (.01, e * .98)], 6, M["noir"], cap=False), (x, y, 0)))
    for a, b in ((0, 3), (1, 2)):
        A, Z = np.array((*q[a], e * .9)), np.array((*q[b], e * .9))
        L.append(tube([A - (0, 0, .6), A + (Z - A) * .12 + (0, 0, .7), (A + Z) / 2 + (0, 0, 1.0 + .5 * (a == 1)), Z + (A - Z) * .12 + (0, 0, .7), Z - (0, 0, .6)], [R * .085] * 5, 4, M[fil]))
    for o in L:
        setV(o, getV(o) @ B.T + c)
    return L


def ciseau(L=30, w=4.0, ouv=16):
    """Paire de ciseaux ouverte : deux lames, vis de laiton, anneaux. Pointe vers +X, vis a l'origine."""
    out = []
    for s in (1, -1):
        C = [(-3, s * -.6, 0), (L * .40, s * .5, 0), (L * .75, s * .9, 0), (L, s * .2, 0)]
        q = tranche_([np.array(p, float) for p in C], [(0, w * .62), (.25, w * .60), (.7, w * .42), (1, 0)], [(0, w * .55), (.25, w * .42), (.7, w * .30), (1, 0)], [(0, 1.1), (.8, .8), (1, .1)], [(-1, .75, "sombre"), (-.25, .95, "acier"), (1, 0, None)] if s > 0 else [(-1, 0, "acier"), (.25, .95, "sombre"), (1, .75, None)], 12, (0, 0, 1))
        a = np.linspace(0, TAU, 17)
        an = net(tube(np.stack([-14 + np.cos(a) * 6.2, s * 1.6 + np.sin(a) * 4.6, 0 * a], 1), [1.25] * 17, 6, M["laiton"]), 40)
        ti = net(tube([(-9, s * 1.0, 0), (-5, s * .2, 0), (-2, 0, 0)], [1.5, 1.7, 2.0], 6, M["laiton"]), 40)
        for o in q + [an, ti]:
            out.append(place(o, (0, 0, s * .7), (0, 0, s * ouv / 2)))
    out.append(net(lathe([(.01, -2.2), (2.1, -2.0), (2.3, 0), (2.1, 2.0), (1.2, 2.7), (.01, 2.7)], 10, M["laiton"]), 30))
    return out


def tranche_(C, wa, wb, ep, coupe, n=16, nrm=(0, 0, 1), angle=24):
    import armes
    return armes.tranche(C, wa, wb, ep, coupe, n, nrm, angle)


def ours():
    reset()
    commun()
    velours()
    PS.GR["degats"] = .55
    mk("bourre", (.560, .480, .350), .95, lo=.55, hi=1.4, edge=.5, ao=6, genre=None)
    lueur("braise", (1.0, .16, .03))
    mk("museau", (.300, .190, .110), .85, lo=.6, hi=1.4, edge=.9, ao=8, genre="tissu")
    o = []
    # ---- volumes
    corps = [(ell3((4, 0, 118), (45, 47, 46)), 0), (ell3((-2, 0, 160), (39, 51, 38)), 18), (ell3((-20, 0, 180), (28, 40, 26)), 14), (ell3((0, 0, 92), (36, 42, 26)), 12),
             (ell3((20, 0, 222), (30, 35, 31)), 7), (ell3((8, 0, 200), (26, 29, 22)), 8), (ell3((36, 0, 236), (12, 20, 9)), 7),
             (miy(ell3((30, 19, 210), (18, 15, 14))), 8)]
    vc = fonds(corps, 1.7)
    tronc_ = vc.mesh(vc.D, M["peint_velours"], 5500, 2)
    vm = fonds([(ell3((49, 0, 209), (19, 16.5, 13.5)), 0), (ell3((44, 0, 200), (16, 14, 9)), 5), (ell3((58, 0, 214), (9, 9, 6)), 4), ("-", limb3([(70, -11, 200), (69, 0, 205), (70, 11, 200)], [1.0, 1.8, 1.0]), 2.0), ("-", limb3([(70, 0, 212), (71, 0, 205)], [.7, 1.0]), 1.0)], 1.0)
    bras = limb3([(-4, 46, 184), (2, 68, 160), (16, 76, 134), (36, 72, 112), (50, 66, 102)], [23, 23, 21.5, 21, 21])
    vb = fonds([(bras, 0), (ell3((52, 65, 98), (19, 18, 17)), 8), (ell3((50, 46, 106), (9, 8, 9)), 6)], 1.6)
    jambe = limb3([(-2, 24, 92), (4, 30, 62), (0, 32, 36), (0, 33, 14)], [27, 25, 22, 20])
    vj_ = fonds([(jambe, 0), (ell3((14, 33, 11), (27, 19, 12)), 8), ("-", box((0, 33, -20), (60, 60, 20)), .8)], 1.6)
    vo = fonds([(ell3((0, 0, 0), (6.5, 15, 15)), 0), ("-", ell3((7, 0, 1), (5.0, 10, 10)), 1.5)], 1.0)
    # ---- patron commun
    B_ = vb.mesh(vb.D, M["peint_velours"], 2900, 2)
    J_ = vj_.mesh(vj_.D, M["peint_velours"], 1900, 2)
    pat = Patron(np.concatenate([getV(q)[::3] for q in (tronc_, B_, J_)] + [getV(q)[::3] * (1, -1, 1) for q in (B_, J_)]), 46, 11)
    fige(tailler(tronc_, 21, .8, 15, 3))
    pat.pose(tronc_)
    o += [piece(tronc_, 0)]
    o.append(piece(pat.coutures(tronc_, 7.4, 3, lambda P: ((P[:, 0] < 52) & ~((np.abs(P[:, 1]) > 40) & (P[:, 2] > 165) & (P[:, 2] < 200))) * 1.0), 0))
    mu = tailler(vm.mesh(vm.D, M["museau"], 1800, 2), 9, .5, 24)
    o.append(mu)
    for s in (1, -1):
        e = vo.mesh(vo.D, M["peint_velours"], 460, 1)
        place(e, (12, s * 28, 245), (s * -24, -10, s * 18))
        if s < 0:                                            # oreille mordue
            P = getV(e)
            k = np.linalg.norm(P - (14, -40, 254), axis=1)
            P = np.where((k < 9)[:, None], np.array((14, -40, 254.)) + (P - (14, -40, 254)) / k[:, None] * 9, P)
            setV(e, P)
        pat.pose(e, .6)
        o.append(e)
    # ---- bras et jambes
    for s in (1, -1):
        A = copy(B_) if s > 0 else reflet(B_)
        fige(tailler(A, 17, .8, 15, 5 + s))
        pat.pose(A)
        ep = np.array((-4, s * 46, 184.0))
        poids = lambda P: sstep(14, 52, np.linalg.norm(P - ep, axis=1))
        num = 2 if s > 0 else 1
        o.append(piece(A, num, poids(getV(A))))
        c = pat.coutures(A, 7.4, 7 + s, lambda P: (np.linalg.norm(P - ep, axis=1) > 26) * 1.0)
        o.append(piece(c, num, poids(getV(c))))
        bp, bn = dessus(A, (-2, s * 74, 190))
        for q in bouton(bp + bn * .4, bn, 13.5, "laiton" if s > 0 else "verni"):
            o.append(piece(q, num, .12))
        for i, (dy, x, z, rz, l) in enumerate(((-11, 71, 97, -13, 47), (11, 69, 95, 15, 44))):          # deux paires de ciseaux par patte
            for q in ciseau(l, 7.4, 25):
                place(q, (0, 0, 0), (s * (38 if i else -30), 0, 0))
                place(q, (x, s * 66 + s * dy, z), (0, 33, s * rz))
                o.append(piece(q, num, 1.0))
        o.append(piece(net(tube([(60 + 3 * math.cos(a), s * 66 + 19 * math.sin(a), 97 + 16 * math.cos(a)) for a in np.linspace(0, TAU, 25)], [2.1] * 25, 6, M["cuir"]), 40), num, 1.0))
        G = copy(J_) if s > 0 else reflet(J_)
        fige(tailler(G, 17, .8, 15, 9 + s))
        pat.pose(G)
        P = getV(G)
        P[:, 2] = np.maximum(P[:, 2], 0)
        setV(G, P)
        o.append(anim(G, 1.0 if s > 0 else 0.0, 92))
        o.append(anim(pat.coutures(G, 7.4, 17 + s, lambda P: (P[:, 2] < 80) * 1.0), 1.0 if s > 0 else 0.0, 92))
        for k in range(3):                                    # coussinets : petits boutons
            for q in bouton((40.5 - 2.4 * abs(k - 1), s * 33 + (k - 1) * 10, 11), (.95, (k - 1) * .28, .10), 4.0, "verni", trous_=2, e=1.0, seg=10):
                o.append(anim(q, 1.0 if s > 0 else 0.0, 92))
    for q in list(o):                                         # pieces doublees
        pass
    bpy.data.objects.remove(B_)
    bpy.data.objects.remove(J_)
    # ---- visage : un bouton, un oeil de verre rouge, nez de cuir, bouche recousue
    o += bouton((46, 15.5, 229), (.86, .40, .26), 9.0, "verni")
    p = vc.onto(vc.D, [(60, -14.5, 227)], (1, 0, 0))[0] if False else np.array((45.5, -15, 228.0))
    n = unit((.88, -.38, .22))
    o += [net(H.blob(tuple(p + n * 1.0), (6.2, 6.2, 6.2), "noir", sub=3), 0)]
    o += [net(q, 24) for q in cabochon(p + n * 5.0, 3.7, 3.9, "braise", "laiton", tuple(n), 2.4, 16, 1.0)]
    o.append(net(tube([p + n * 4 + (0, 8.5, 5.5), p + n * 7 + (0, 0, 6.6), p + n * 2.5 + (-1, -8.5, 3.4)], [1.6, 2.6, 1.2], 6, M["cuir_n"]), 30))      # sourcil : le regard dur
    o.append(net(tailler(fonds([(ell3((67.5, 0, 216.5), (5.5, 7.5, 5.0)), 0), (ell3((66, 0, 212.5), (5, 4, 4)), 3)], .8).mesh(fonds([(ell3((67.5, 0, 216.5), (5.5, 7.5, 5.0)), 0), (ell3((66, 0, 212.5), (5, 4, 4)), 3)], .8).D, M["verni"], 500, 1), 5, .6, 20), 24))
    bo = spline([(54, -15.5, 203), (63, -10, 201.5), (68.6, 0, 205.5), (63, 10, 201.5), (54, 15.5, 203)], 11)
    o.append(poignees(bo, np.tile((0, .15, 1.0), (11, 1)), unit(bo - (44, 0, 204)), 3.6, .75, "filrouge", 1.0, 5))
    # ---- noeud d'equipe au cou, etiquette, aiguille plantee, bourre qui sort
    cou = [(20 + 27 * math.cos(a), 33 * math.sin(a), 194 - 5 * math.cos(a)) for a in np.linspace(0, TAU, 41)]
    o.append(ruban(cou, 5.0, "equipe", None, (0, 0, 1), n=40, ep=1.4, bord=.8, dehors=(18, 0, 194)))
    for s in (1, -1):
        G = grille(lambda u, v: (49 + 3 * np.sin(v * PI) - 2 * v + 1.6 * np.cos(u * TAU * 1.5) * v, s * (2 + 23 * v), 190 + (u - .5) * (6 + 17 * v ** .8) + 3 * v), 9, 9)
        o.append(piece(coque(G, "equipe", None, (30, 0, 190), 1.2, .8, nu=9, nv=8, dos=True), 0))
        G = grille(lambda u, v: (49 + 7 * v + 1.8 * np.sin(v * 7 + s), s * (2 + 15 * v) + (u - .5) * (6 + 5 * v), 188 - 36 * v - 5 * v * np.abs(u - .5) * 2), 12, 7)
        o.append(piece(coque(G, "equipe", None, (20, 0, 170), 1.0, .8, nu=6, nv=10, dos=True), 4, epaisse(o[-1], lambda P: 0 * P[:, 0]) if False else .35))
    o.append(tailler(H.blob((51, 0, 189.5), (5.5, 6.5, 6.5), "equipe", sub=3), 5, .7, 20))
    a, d = np.array((-30, 24, 196.0)), unit((-.55, .35, .76))      # grande aiguille plantee dans le dos, fil qui retombe
    o.append(net(tube([a - d * 8, a + d * 20, a + d * 46, a + d * 58], [1.2, 1.7, 1.9, 1.3], 7, M["argent"]), 40))
    ch = np.array([a + d * (54 + 5.0 * math.cos(q)) + np.array((.5, .85, 0)) * 2.4 * math.sin(q) for q in np.linspace(0, TAU, 13)])
    o.append(net(tube(ch, [.9] * 13, 5, M["argent"]), 40))
    o.append(tube(spline([a + d * 54, a + d * 50 + (-8, 6, -8), a + (-26, 16, 14), a + (-22, 6, -22), a + (-13, -12, -40), a + (-17, -26, -66)], 40), [.8] * 40, 5, M["filrouge"]))
    g = np.random.default_rng(5)
    for c, n_, k in (((-30, -34, 150), (-.7, -.7, .1), 7), ((36, 31, 128), (.78, .62, .1), 6)):          # la bourre s'echappe
        c, n_ = np.array(c, float), unit(n_)
        for i in range(k):
            q = c + g.normal(0, 4.5, 3) * (.5, .8, 1.5)
            o.append(tailler(H.blob(tuple(q + n_ * g.uniform(3, 7)), tuple(g.uniform(3.5, 7.5, 3)), "bourre", sub=2), 4, .6, 24, i))
    log("epaules", (-4, 46, 184), "hanche 92")
    finir(o, "SM_C_Ours", 30000, 2048, e=1.035, dz=1.0)


# ------------------------------------------------------------------ Lynx de lune
def croissant_(c, R, dec=(.45, .25), k=.86):
    """Croissant dans un plan (a, b) : distance signee, positive dedans. dec : decalage du disque qui le ronge."""
    def f(a, b):
        d = R - np.hypot(a - c[0], b - c[1])
        e = R * k - np.hypot(a - c[0] - R * dec[0], b - c[1] - R * dec[1])
        return np.minimum(d, -e)
    return f


def lynx():
    reset()
    commun()
    PS.GR["degats"] = .35
    lune = (.30, .74, 1.0)
    peinte("peint_poil", .82, marque=(((.10, .50, 1.0), .62), ((.035, .045, .085), 0.0)), streak=(.35, 1, 1), edge=.9, bump=.5, bump_scale=.8, ao=11)
    lueur("oeil_lune", (.12, .58, 1.0), .75)
    mk("truffe", (.090, .050, .062), .45, edge=1.0, genre=None)
    gris, blanc, ombre_ = np.array((.300, .340, .440)), np.array((.860, .890, .960)), np.array((.075, .088, .150))

    def robe_(P, N):
        x, y, z = P.T
        c = mel(gris, blanc, sstep(74, 58, z) * sstep(48, 30, np.abs(x + 4)) + sstep(-.25, -.85, N[:, 2]) * .8)
        c = mel(c, blanc, gs(P, (100, 0, 104), (14, 13, 9)) * 1.3 + gs(P, (52, 0, 78), (16, 13, 20)))      # menton, poitrail
        c = mel(c, ombre_, sstep(8.5, 1.5, np.abs(y)) * sstep(92, 104, z + .16 * np.maximum(-x - 20, 0)) * .85)      # raie du dos
        c = mel(c, blanc, sstep(26, 6, z) * .75)                                             # chaussettes
        c = mel(c, ombre_, sstep(-72, -77, x) * 1.0)                                          # bout de queue
        c = mel(c, ombre_, (gs(P * (1, 1, 1) * (1, 0, 1) + (0, 0, 0), (90, 0, 122), (12, 9, 2.0))) * sstep(4, 7, np.abs(y)) * .8)
        return c * (1 + .10 * fbm(P / 9, 2, 3))[:, None]
    L = [croissant_((27, 87), 13.5, (.42, .22)), croissant_((-44, 84), 15.5, (-.42, .25))]
    ronds = [(9, 92, 4.4, 0), (-3.5, 90.5, 4.0, .55), (-15.5, 91, 3.6, .95), (-26, 93.5, 2.4, 0)]

    def lunes(P):
        x, y, z = P.T
        d = np.maximum(L[0](x, z), L[1](x, z))
        for a, b, r, k in ronds:                               # phases de la lune le long du flanc
            q = r - np.hypot(x - a, z - b)
            d = np.maximum(d, np.minimum(q, np.hypot(x - a - r * (1.6 - k), z - b) - r) if k else q)
        d = np.where(np.abs(y) > 7, d, -9)
        f = croissant_((0, 125.2), 5.4, (0, .55), .95)
        return np.maximum(d, np.where((x > 80), f(y, z), -9))

    def taches(P):
        x, y, z = P.T
        g = np.random.default_rng(8)
        d = np.full(len(P), -9.0)
        S = np.stack([g.uniform(-66, 58, 90), g.choice([-1, 1], 90) * 16.0, g.uniform(34, 100, 90)], 1)
        for q in S:
            if max(L[0](q[0], q[2]), L[1](q[0], q[2])) > -6 or any(math.hypot(q[0] - a, q[2] - b) < r + 5 for a, b, r, _ in ronds):
                continue
            r = g.uniform(1.4, 2.6)
            k = np.where(y * q[1] > 0, np.hypot((x - q[0]) * .75, z - q[2]), 99)
            d = np.maximum(d, r - k)
        return np.minimum(d, -lunes(P) - 1.5)
    o = []
    V = [(ell3((30, 0, 77), (30, 19, 26)), 0), (miy(ell3((30, 11, 90), (18, 9.5, 17))), 7), (ell3((-6, 0, 77), (36, 16, 18)), 12), (ell3((-42, 0, 81), (24, 17.5, 21)), 12), (miy(ell3((-42, 10, 78), (19, 9.5, 21))), 7),
         (limb3([(38, 0, 90), (56, 0, 102), (74, 0, 111)], [20, 17, 14]), 9), (ell3((80, 0, 113.5), (16, 15, 14)), 5), (miy(ell3((78, 11.5, 106), (10, 7, 10))), 5), (ell3((95, 0, 107.5), (10.5, 8.6, 7.0)), 5), (ell3((94, 0, 101.2), (8.5, 6.4, 4.2)), 3),
         (limb3([(84, 0, 125), (95, 0, 116.5), (103, 0, 111.5)], [4.5, 4.4, 3.2]), 4), (miy(limb3([(86, 3, 124.5), (91, 9, 121.0), (86, 14, 118)], [2.6, 3.0, 2.0])), 3), ("-", miy(ell3((94.5, 8.0, 116.4), (4.0, 3.6, 2.8))), 2.0),
         ("-", limb3([(101, -8, 102.5), (105, -3, 104.0), (106, 0, 105.2), (105, 3, 104.0), (101, 8, 102.5)], [.5, .8, .8, .8, .5]), 1.4),
         (limb3([(-58, 0, 88), (-68, 0, 94), (-76, 0, 93), (-82, 0, 87)], [8, 7, 7, 3.5]), 7)]
    v = fonds(V, 1.05)
    corps = v.mesh(v.D, M["peint_poil"], 9000, 1)
    fige(tailler(corps, 8.5, .8, 17, 2, lambda P: gs(P, (96, 0, 110), (12, 14, 14)) * .75))

    def fin(q):
        teint(q, robe_)
        return champ(q, lunes, taches)
    o.append(fin(corps))
    # ---- oreilles, pinceaux
    for s in (1, -1):
        w = fonds([(limb3([(74, s * 9, 121), (71.5, s * 13, 132), (70, s * 16.5, 144)], [7.2, 5.0, .8], None, ((1, -.35 * s, 0), .55)), 0), ("-", limb3([(79, s * 10.0, 122), (75.5, s * 13, 131), (72.5, s * 16, 141)], [4.8, 3.2, .4]), 1.0)], .8)
        e = fige(tailler(w.mesh(w.D, M["peint_poil"], 520, 1), 5, .6, 20))
        teint(e, lambda P, N: mel(mel(gris, ombre_, sstep(132, 143, P[:, 2])), (.42, .36, .42), sstep(.35, .8, N[:, 0]) * .7))
        o.append(champ(e))
        n = 7
        g = np.random.default_rng(4 + s)
        o.append(touffes(np.tile((70, s * 16.2, 142.0), (n, 1)) + g.normal(0, .5, (n, 3)), np.array([(-.25 + g.normal() * .14, s * .35 + g.normal() * .14, 1) for _ in range(n)]), np.tile((.8, s * .3, .1), (n, 1)), g.uniform(13, 22, n), 1.7, "peint_poil", (.030, .035, .065), (.12, .20, .34), 3, 4, .12))
        # yeux
        c, n_ = np.array((94.2, s * 7.6, 116.4)), unit((.86, s * .50, .12))
        o.append(net(H.blob(tuple(c - n_ * .6), (3.0, 4.5, 3.4), "noir", (s * 14, 0, s * 26), 2), 0))
        cb = cabochon(c + n_ * 1.7, 3.3, 2.35, "oeil_lune", None, tuple(n_), 1.0, 14)
        o += cb + [net(H.blob(tuple(c + n_ * 2.6), (.8, .65, 2.0), "noir", sub=2), 0)]
        o.append(net(tube([(100.0, s * 3.6, 113.0), (98.2, s * 7.4, 120.0), (90.5, s * 13.6, 121.6)], [.5, 1.9, .4], 5, M["peint_poil"]), 30))
        o.append(net(tube([(102.5, s * 3.9, 104.4), (103.0, s * 4.0, 101.6), (102.2, s * 3.8, 98.8)], [1.0, .75, .08], 6, M["os"]), 30))
        for k in range(3):                                     # moustaches
            o.append(tube(spline([(101, s * 6.5, 106 - k * 1.3), (101, s * 15, 107 - k * 3.2), (97, s * 22, 105 - k * 5)], 6), [.30, .26, .22, .18, .12, .05], 4, M["os"]))
    o.append(net(H.blob((105.0, 0, 110.4), (2.6, 3.4, 2.3), "truffe", sub=2), 26))
    # ---- pattes
    for s in (1, -1):
        for av in (1, 0):
            if av:
                w = [(limb3([(33, s * 13, 78), (30, s * 14.5, 50), (37, s * 14.5, 26), (36, s * 14.5, 8)], [12.5, 8.8, 6.8, 6.6]), 0), (ell3((41.5, s * 14.5, 6.4), (12.5, 9.2, 6.8)), 4)]
                gr, X, Y = 0.0 if s > 0 else 1.0, 41.5, 14.5
            else:
                w = [(ell3((-41, s * 14, 68), (17, 8.5, 21), rot(0, 14, 0)), 0), (limb3([(-38, s * 14.5, 62), (-27, s * 15, 45), (-52, s * 15, 25), (-46, s * 15, 7)], [12, 8.6, 5.6, 6.0]), 5), (ell3((-39.5, s * 15, 6.2), (12.5, 8.8, 6.6)), 4)]
                gr, X, Y = 1.0 if s > 0 else 0.0, -39.5, 15.0
            for k in (-1, 0, 1):
                w.append(("-", limb3([(X + 6, s * Y + k * 4.4, 11), (X + 14, s * Y + k * 4.7, 5), (X + 14, s * Y + k * 4.7, 0)], [.4, .8, .8]), 1.0))
            w.append(("-", box((X, s * Y, -20), (60, 60, 20.2)), .4))
            q = fonds(w, 1.0)
            j_ = fige(tailler(q.mesh(q.D, M["peint_poil"], 1700, 1), 7, .75, 18, 3 + av))
            o.append(anim(fin(j_), gr, 72))
            for k in (-1.5, -.5, .5, 1.5):
                c = np.array((X + 11.0 - abs(k) * .9, s * Y + k * 4.3, 4.6))
                o.append(anim(net(tube([c, c + (3.4, 0, -.6), c + (5.6, 0, -4.0)], [1.35, 1.05, .08], 6, M["os"]), 26), gr, 72))
            P, N = surface(j_, 900, 9 + av + s, lambda P: sstep(18, 40, P[:, 2]) * (P[:, 2] < 66) * ((P[:, 0] < (30 if av else -44))))
            k = espace(P, 5.0)[:20]
            o.append(anim(touffes(P[k], (-.55, 0, -.9) + N[k] * .25, N[k], 9, 2.1, "peint_poil", robe_(P[k], N[k]) * .8, robe_(P[k], N[k]) * 1.5, 5, 4), gr, 72))
    # ---- fourrure : collerette, poitrail, echine, ventre, croupe
    def pose(n, pas, sens, l, w_, ou, seed, c0=.75, c1=1.6, arc=.35, lift=.35):
        P, N = surface(corps, 9000, seed, ou)
        k = espace(P, pas)[:n]
        P, N = P[k], N[k]
        d = np.array([sens(p) for p in P], float) + N * lift
        c = robe_(P, N)
        q = touffes(P, d, N, np.random.default_rng(seed).uniform(.75, 1.25, len(P)) * l, w_, "peint_poil", c * c0, c * c1, seed, 4, arc)
        return q
    joue = lambda P: (np.abs(P[:, 1]) > 9) * (np.abs(P[:, 0] - 74) < 9) * (P[:, 2] < 119) * 1.0
    o.append(pose(46, 3.6, lambda p: (-.55, np.sign(p[1]) * .55, -.95), 17, 2.9, joue, 1, .8, 1.7, .25, .3))
    o.append(pose(64, 5.6, lambda p: (-1.0, np.sign(p[1]) * .1, -.55), 17, 3.6, lambda P: (np.abs(P[:, 0] - 56) < 12) * (P[:, 2] > 84) * 1.0, 2, .72, 1.45))
    o.append(pose(40, 5.6, lambda p: (-.35, 0, -1.0), 16, 3.4, lambda P: (P[:, 0] > 42) * (P[:, 2] < 88) * (P[:, 2] > 56) * 1.0, 3, .85, 1.35))
    o.append(pose(46, 6.0, lambda p: (-1.0, 0, .22), 13, 3.0, lambda P: (np.abs(P[:, 1]) < 9) * (P[:, 0] < 46) * (P[:, 0] > -58) * (P[:, 2] > 86) * 1.0, 4, .75, 2.0))
    o.append(pose(40, 6.0, lambda p: (-.8, 0, -.75), 12, 3.0, lambda P: (P[:, 2] < 66) * (P[:, 0] < 24) * 1.0, 5, .8, 1.25))
    o.append(pose(26, 5.0, lambda p: (-1.0, 0, -.35), 13, 3.0, lambda P: (P[:, 0] < -52) * (P[:, 2] > 72) * (P[:, 0] > -72) * 1.0, 6, .75, 1.6))
    o.append(pose(16, 3.0, lambda p: (-1.0, 0, -.65), 8, 3.0, lambda P: (P[:, 0] < -73) * 1.0, 7, .8, 1.9))
    # ---- torque et lien aux couleurs de l'equipe
    a = np.linspace(0, TAU, 31)
    A = np.stack([52 + 13 * np.cos(a), 23.0 * np.sin(a), 93.5 - 21.5 * np.cos(a)], 1)
    o.append(ruban(A, 3.6, "equipe", None, (.8, 0, .6), n=36, ep=1.3, bord=.7, dehors=(52, 0, 93)))
    for z, r, h in ((57, 11.5, 0), (51.5, 10.6, 1), (46, 9.9, 2)):          # patte bandee, comme les pieds d'Ysra
        A = np.stack([31 + (57 - z) * .1 + r * np.cos(a), 14 + r * .95 * np.sin(a), z + 2.0 * np.sin(a + h * 2)], 1)
        o.append(anim(ruban(A, 3.1, "equipe", None, (0, 0, 1), n=24, ep=.7, bord=.5, dehors=(31, 14, z)), 0.0, 72))
    for s, l in ((1, 30), (-1, 22)):
        q = ruban([(37, 20, 114), (27, 24, 117 + 2 * s), (14 + s, 26 + s * 3, 112 + 4 * s), (38 - l * 1.9, 27 + s * 5, 106 + 7 * s)], 3.8, "equipe", None, (0, .5, 1), n=16, ep=.6, bord=.4, larg=[.6, 1, 1, .7], vrille=.5 * s)
        o.append(piece(q, 4, np.clip((40 - getV(q)[:, 0]) / 45, 0, 1)))
    c = np.array((66.5, 0, 66.5))
    a = np.radians(np.linspace(-150, 150, 17))
    w_ = 2.6 * np.cos(a / 2 * 1.05) ** .8 + .12
    o.append(net(tube(np.stack([c[0] + 1.5 + 0 * a, c[1] + 6.4 * np.sin(a), c[2] - 6.4 * np.cos(a)], 1), w_, 6, M["argent"]), 28))
    o.append(net(H.blob(tuple(c + (1.5, 0, .5)), (1.8, 2.3, 2.3), "oeil_lune", sub=2), 20))
    for q in o:
        if q.name.startswith("tube") and q.data.materials[0].name == "peint_poil":
            champ(teint(q, (.05, .06, .10)))
    finir(o, "SM_C_Lynx", 30000, 1024, pied=(0, 60, .80), az=-40, el=25, vues=(("jeu", -38, 34), ("tete", -28, 8, .42, (84, 0, 112)), ("cote", -90, 6), ("dos", 148, 26)))


# ------------------------------------------------------------------ Rampant de l'Envers
def segments_(P, R, mat, seg=6, angle=20, plat=None):
    """Membre a pans : rayons par point, aretes franches."""
    q = tube(np.asarray(P, float), R, seg, M[mat])
    if plat:
        V, ax = getV(q).astype(float), unit(plat[0])
        c = np.repeat(np.asarray(P, float), seg, 0) if len(V) >= len(P) * seg else None
    q.data.polygons.foreach_set("use_smooth", [False] * len(q.data.polygons))
    return net(q, angle)


def rampant():
    reset()
    commun()
    PS.GR["degats"] = .30
    vert = (.42, 1.0, .035)
    peinte("peint_chit", .34, marque=((vert, .75),), edge=2.0, ao=8, bump=.25, lo=.62, hi=1.25, genre=None)
    lueur("acide", (.40, 1.0, .035), .9)
    lueur("coeur_", (.20, .85, .10), .8)
    mk("griffe", (.022, .012, .040), .30, lo=.5, hi=3.0, edge=2.0, genre=None)
    mk("chair_", (.150, .040, .160), .5, lo=.45, hi=1.7, edge=.8, ao=5, genre=None)
    violet, nuit, bord_ = np.array((.115, .040, .210)), np.array((.026, .013, .052)), np.array((.330, .150, .520))
    o = []
    # Abdomen a lames qui se chevauchent, fendu sur le dos
    v = fonds([(ell3((-15, 0, 25), (27, 17.5, 13)), 0), (ell3((-33, 0, 23), (13, 10.5, 8.5)), 6), (ell3((8, 0, 25), (13, 14, 11)), 6)], .62, 6)
    X, Y, Z = v.X, v.Y, v.Z
    t = (X + 3.2 * np.abs(Y) / 10 + 46) / 10.5                  # chevrons : chaque lame couvre la suivante vers l'arriere
    dent = 1 - np.mod(t, 1)
    D = v.D - (2.6 * dent - .6) * sstep(17, 23, Z)
    fente = np.abs(Y) - (1.6 + 2.6 * np.exp(-((X + 16) / 13) ** 2)) + .7 * np.sin(X * 1.3)
    D = smax(D, -np.maximum(np.maximum(fente, 29 - Z), np.maximum(X - 9, -38 - X)), .8)
    corps = v.mesh(D.astype(np.float32), M["peint_chit"], 6300, 0)
    fige(tailler(corps, 4.2, .75, 18, 3))

    def peau_(P, N):
        k = np.mod((P[:, 0] + 3.2 * np.abs(P[:, 1]) / 10 + 46) / 10.5, 1)
        c = mel(nuit, violet, sstep(.15, -.9, N[:, 2]) * .35 + sstep(18, 38, P[:, 2]) * .75)
        return mel(c, bord_, sstep(.70, 1.0, 1 - k) * sstep(20, 26, P[:, 2]) * .8)

    def veines(P):                                             # nervures acides sur les flancs
        x, y, z = P.T
        s = np.abs(np.mod(x + 46 + 3.2 * np.abs(y) / 10, 10.5) - 6.5) - 0
        return np.where((np.abs(y) > 9) & (z < 31) & (z > 20.5) & (x < 5), .55 - s, -9)
    o.append(champ(teint(corps, peau_), veines))
    o.append(net(H.blob((-15, 0, 28), (22, 5.2, 6.5), "coeur_", sub=3), 0))
    g = np.random.default_rng(4)
    for i in range(7):                                         # etoiles mortes dans la fente
        o.append(net(H.blob((-34 + i * 6 + g.normal(), g.normal() * 1.3, 34.5 - .012 * (i * 6 - 18) ** 2), (1.0, 1.0, .8), "acide", sub=1), 0))
    # Collet : membrane aux couleurs de l'equipe
    a = np.linspace(0, TAU, 27)
    o.append(net(tube(np.stack([14.5 + 0 * a + 1.5 * np.cos(a * 6), 11.6 * np.sin(a), 24.5 + 9.4 * np.cos(a)], 1), [2.3] * 27, 6, M["equipe_m"]), 30))
    # Tete en bouclier, corne fendue
    L = [(ell3((25, 0, 24), (12, 11.5, 8.5)), 0), (ell3((33, 0, 21), (9, 8, 6)), 4), (limb3([(18, 0, 32), (30, 0, 31), (39, 0, 25)], [3.0, 2.6, 1.2]), 3), (miy(limb3([(14, 8, 31), (24, 10, 30.5), (34, 6, 26.5)], [3.0, 2.8, 1.2])), 2.5),
         ("-", miy(ell3((34, 7.8, 24.6), (4.0, 3.4, 3.0))), 1.0), ("-", ell3((42, 0, 17.5), (6, 4.5, 2.6)), 1.0)]
    vt = fonds(L, .55)
    q = fige(tailler(vt.mesh(vt.D, M["peint_chit"], 2200, 0), 3.4, .75, 18, 5))
    o.append(champ(teint(q, lambda P, N: mel(mel(nuit, violet, sstep(20, 33, P[:, 2])), bord_, sstep(.4, .9, N[:, 2]) * .45)), lambda P: .5 - np.abs(np.abs(P[:, 1]) - 3.4 - .10 * (P[:, 0] - 20)) - 9 * (P[:, 2] < 27) - 9 * (P[:, 0] < 17)))
    for s in (1, -1):
        for c, r in (((33.0, 7.6, 24.6), 3.0), ((38.4, 4.9, 22.6), 1.75), ((26.5, 10.2, 24.4), 1.6)):
            c = np.array(c) * (1, s, 1)
            o.append(net(H.blob(tuple(c), (r, r, r * .88), "acide", sub=2), 0))
        n = unit((.75, s * .62, .20))
        o.append(net(H.blob((33.0 + n[0] * 2.5, s * 7.6 + n[1] * 2.5, 24.6 + n[2] * 2.5), (.9, .7, 1.9), "noir", sub=1), 0))
        o.append(net(pointe([(21, s * 8, 32), (15, s * 13, 39), (5, s * 15, 43)], 2.7, .1, "griffe", 9, 5), 22))      # cornes
        P = [(36, s * 6.5, 18.5), (43, s * 10.0, 16.0), (49, s * 8.0, 13.5), (51.5, s * 2.8, 11.0)]            # mandibules
        o.append(net(pointe(P, 2.7, .1, "griffe", 10, 5, None, [.8, 1, .85, .55, .03]), 20))
        o.append(net(pointe([(48.4, s * 8.2, 14.3), (50.4, s * 5.6, 13.0), (51.9, s * 2.4, 11.0)], 1.0, .05, "acide", 6, 4), 20))
        for i in range(4):                                     # epines du dos, de part et d'autre de la fente
            x = 3 - i * 11
            o.append(net(pointe([(x, s * (8.5 - i * .6), 34.5 - i * 1.0), (x - 4, s * (10.5 - i * .6), 40 - i * .6), (x - 11, s * (11 - i * .8), 44.5 - i * 1.6)], 2.4 - .15 * i, .08, "griffe", 7, 5), 20))
        # Pattes : trepied alterne
        for i, (x0, x1, x2, k) in enumerate(((9, 19, 30, 0), (-5, -3, 0, 1), (-18, -28, -37, 0))):
            gr = 1.0 if (k == 0) == (s > 0) else 0.0
            K = [np.array((x0, s * 10, 21.0)), np.array(((x0 + x1) / 2, s * 21, 25.0)), np.array((x1, s * (31 + 2 * k), 35.0)), np.array(((x1 * .55 + x2 * .45), s * (38 + 2 * k), 21.0)), np.array((x2 * .85 + x1 * .15, s * (42 + 2 * k), 9.0)), np.array((x2, s * (45 + 2 * k), 0.0))]
            j1 = segments_([K[0], K[1], K[2] * .85 + K[1] * .15, K[2]], [3.4, 4.0, 3.5, 2.7], "griffe", 6)
            j2 = segments_([K[2] + (0, 0, 1.2), K[2] * .7 + K[3] * .3, K[3], K[4], K[5]], [2.6, 3.4, 2.6, 1.9, .1], "griffe", 6)
            for q in (j1, j2, net(pointe([K[2], K[2] + (0, s * 1.5, 5), K[2] + (-2, s * 1.0, 10)], 2.2, .08, "griffe", 6, 5), 20), net(H.blob(tuple(K[2] + (0, 0, .2)), (3.4, 3.4, 3.2), "chair_", sub=1), 20),
                      net(tube([K[2] * .72 + K[3] * .28 + (0, s * 2.9, 1.2), K[3] + (0, s * 2.4, .8), K[4] + (0, s * 1.6, .4)], [.25, .75, .15], 4, M["acide"]), 0)):
                o.append(anim(q, gr, 24))
        o.append(net(pointe([(-42, s * 4, 22), (-51, s * 7, 24), (-58, s * 4.5, 30)], 2.2, .08, "griffe", 8, 5), 20))      # queue fourchue
    e = 85 / 108.0
    finir(o, "SM_C_Rampant", 16000, 1024, e=e, vues=(("jeu", -38, 34), ("face", -12, 14, .75, (6, 0, 18)), ("cote", -90, 8), ("dos", 148, 40)))


# ------------------------------------------------------------------ Faucon d'aurore
def plume_(c, d, haut, L, w, C, seed=0, creux=.12, courbe=.10, mat="peint_plume", n=8, pointu=.35, lame=.62):
    """Plume taillee : arete centrale, bord d'attaque etroit. C = [(t, couleur, lueur)] le long de la plume."""
    g = np.random.default_rng(seed)
    c, d = np.asarray(c, float), unit(d)
    h = unit(np.asarray(haut, float) - d * (np.asarray(haut, float) @ d))
    s = np.cross(d, h)
    t = np.linspace(0, 1, n) ** .9
    W = np.interp(t, [0, .12, .45, .80, .94, 1], [.30, .62, .95, 1.0, pointu + .3, .05]) * w
    P = c + d * (L * t)[:, None] - h * (L * courbe * t ** 2)[:, None]
    biais = L * .10
    V = []
    for i in range(n):
        a, b = W[i] * lame, W[i]
        V += [P[i] - s * a - h * a * creux + d * biais * .3 * t[i], P[i] + h * w * .10, P[i] + s * b - h * b * creux - d * biais * .5 * t[i] * (1 - t[i]), P[i] - h * w * .05]
    F = [(i * 4 + k, i * 4 + (k + 1) % 4, i * 4 + 4 + (k + 1) % 4, i * 4 + 4 + k) for i in range(n - 1) for k in range(4)] + [(3, 2, 1, 0), tuple(n * 4 - 4 + k for k in range(4))]
    o = mesh("plume", V, F, M[mat])
    bpy_normales(o)
    tc = [q[0] for q in C]
    col = np.stack([np.interp(t, tc, [q[1][k] for q in C]) for k in range(3)], 1) * g.uniform(.90, 1.08)
    em = np.interp(t, tc, [q[2] for q in C])
    A = np.concatenate([np.clip(col, 0, 1), em[:, None]], 1)
    A = np.repeat(A[:, None], 4, 1) * np.array([(.86,) * 3 + (1,), (1.08,) * 3 + (1,), (.96,) * 3 + (1,), (.72,) * 3 + (1,)])[None]
    set_col(o, "peint", np.clip(A, 0, 1).reshape(-1, 4).astype(np.float32))
    return net(o, 22)


def faucon():
    reset()
    commun()
    PS.GR["degats"] = .15
    peinte("peint_plume", .72, lueur_=True, edge=1.1, ao=6, bump=.12, streak=(1, .3, 1), genre=None)
    lueur("aurore", (.03, .85, .22), .8)
    mk("bec", (.060, .070, .100), .35, edge=1.4, lo=.5, hi=2.2, genre=None)
    mk("cire_", (.560, .380, .070), .5, edge=.6, genre=None)
    blanc, gris, ardoise = np.array((.50, .54, .60)), np.array((.20, .24, .33)), np.array((.040, .052, .090))
    au, au2 = np.array((.012, .62, .15)), np.array((.010, .26, .22))
    o = []
    v = fonds([(ell3((0, 0, 0), (25, 10.5, 10.5)), 0), (ell3((9, 0, -1.5), (15, 11, 10.5)), 5), (limb3([(14, 0, 2), (24, 0, 5.5)], [9, 7.6]), 5), (ell3((28, 0, 7), (9.2, 7.6, 7.6)), 3), (limb3([(-18, 0, 1), (-32, 0, 1.5)], [8, 4.5]), 6), (miy(limb3([(28, 4.5, 11.4), (33.5, 5.6, 10.6), (37, 3.6, 9.2)], [1.2, 1.6, .8])), 1.4), ("-", miy(ell3((34.6, 6.6, 8.2), (2.6, 1.6, 2.0))), .8)], .55)
    corps = fige(tailler(v.mesh(v.D, M["peint_plume"], 3000, 1), 4.0, .7, 18, 2, lambda P: (P[:, 0] > 22) * .5))

    def robe_(P, N):
        x, y, z = P.T
        c = mel(blanc, gris, sstep(.2, .9, N[:, 2]) * sstep(20, 6, x) * .55)
        ch = np.abs(np.mod(x + 1.4 * np.abs(y) * .8, 7.0) - 3.5) < 1.0                    # chevrons du poitrail
        c = mel(c, ardoise, ch * (N[:, 2] < .1) * (x < 16) * (x > -20) * .75)
        c = mel(c, ardoise, gs(P * (1, 0, 1) + (0, 0, 0), (32, 0, 5.2), (5.5, 9, 1.5)) * (np.abs(y) > 4) * 1.2)      # moustache
        c = mel(c, gris, gs(P, (25, 0, 14), (9, 5, 3)) * .9)
        return c
    o.append(teint(corps, robe_))
    # tete : bec crochu, oeil dur
    vb = fonds([(limb3([(34, 0, 7.4), (38.4, 0, 7.4), (41.6, 0, 4.9), (41.9, 0, 1.4)], [3.3, 2.7, 1.6, .2], None, ((0, 1, 0), .82)), 0), (limb3([(35, 0, 4.6), (38, 0, 4.0), (39.6, 0, 3.6)], [2.2, 1.5, .5]), .6)], .32)
    q = vb.mesh(vb.D, M["bec"], 700, 1)
    q.data.materials.append(M["cire_"])
    C_ = np.array([p.center[0] < 36.6 for p in q.data.polygons]).astype(np.int32)
    q.data.polygons.foreach_set("material_index", C_)
    o.append(fige(net(q, 30)))
    for s in (1, -1):
        n = unit((.42, s * .90, .10))
        c = np.array((34.0, s * 5.6, 8.4))
        o.append(net(H.blob(tuple(c), (2.5, 1.9, 2.3), "noir", sub=2), 0))
        o += cabochon(c + n * 1.1, 1.75, 1.65, "aurore", None, tuple(n), .8, 12)
        o.append(net(H.blob(tuple(c + n * 1.85), (.85, .5, .85), "noir", sub=1), 0))
        # serres repliees, lanieres d'equipe et grelot
        o.append(teint(tailler(H.blob((-6, s * 5.6, -8), (8, 4.4, 5), "peint_plume", (0, 24, 0), 2), 3, .6, 20), blanc))
        o.append(net(tube([(-12, s * 5.6, -11), (-18, s * 5.8, -12.2), (-22, s * 5.8, -11.4)], [1.7, 1.4, 1.5], 6, M["cire_"]), 30))
        for k in (-1, 0, 1):
            o.append(net(pointe([(-21.5, s * 5.8 + k * 1.2, -11.6), (-26, s * 5.8 + k * 2.4, -12.6), (-29, s * 5.8 + k * 2.6, -15.8)], 1.15, .06, "bec", 6, 5), 24))
        o.append(net(tube([(-16 + .5 * math.cos(a), s * 5.8 + 2.2 * math.cos(a), -11.9 + 2.2 * math.sin(a)) for a in np.linspace(0, TAU, 11)], [.8] * 11, 5, M["laiton"]), 30))
        o.append(net(H.blob((-17, s * 8.4, -14), (1.7, 1.7, 1.7), "laiton", sub=1), 20))
        r = ruban([(-16, s * 6, -13), (-28, s * 8, -15), (-41, s * 7, -12), (-55, s * 11, -14)], 1.9, "equipe", None, (0, 1, .2), n=12, ep=.4, bord=.3, larg=[.7, 1, 1, .6], vrille=.6 * s)
        o.append(piece(r, 4, np.clip((-16 - getV(r)[:, 0]) / 40, 0, 1)))
    # collier d'equipe et deux rubans entre les ailes
    a = np.linspace(0, TAU, 23)
    o.append(ruban(np.stack([19.5 + 2.4 * np.cos(a), 8.9 * np.sin(a), 3.4 + 9.0 * np.cos(a)], 1), 2.2, "equipe", None, (1, 0, -.2), n=26, ep=.9, bord=.5, dehors=(19, 0, 3)))
    for s, l in ((1, 44), (-1, 34)):
        r = ruban([(17, s * 2.0, 12.6), (6, s * 3.4, 15.5), (-10, s * 2.6, 13.6), (17 - l, s * 4.6, 15.6)], 2.5, "equipe", None, (0, 1, 0), n=14, ep=.4, bord=.3, larg=[.7, 1, 1, .7], vrille=.35 * s)
        o.append(piece(r, 4, np.clip((17 - getV(r)[:, 0]) / 45, 0, 1)))
    o += [net(H.blob((21.5, 0, -6.2), (1.7, 2.2, 2.2), "aurore", sub=2), 20)]
    # queue
    CQ = [(0, blanc, 0), (.40, blanc, 0), (.47, ardoise, 0), (.56, ardoise, 0), (.62, blanc, 0), (.74, au2, .15), (.86, au, .50), (1, au, .65)]
    for i in range(9):
        a = (i - 4) * .125
        o.append(plume_((-24, (i - 4) * .9, 2.0 - abs(i - 4) * .35), (-1, a * 1.25, -.02), (0, 0, 1), 42 - 1.0 * abs(i - 4) ** 1.5, 4.0, CQ, i, courbe=.04, lame=.95))
    # ---- ailes
    for s in (1, -1):
        num = 2 if s > 0 else 1
        S, W_, T_ = np.array((9, s * 8.0, 4.0)), np.array((20, s * 43, 12.0)), np.array((13, s * 57, 10.5))
        co = np.array((3, s * 25, 10.5))
        w = fonds([(limb3([tuple(S), tuple(co), tuple(W_), tuple(T_)], [4.6, 3.4, 2.8, 1.0], None, ((0, 0, 1), .72)), 0)], .6)
        aile = [teint(fige(tailler(w.mesh(w.D, M["peint_plume"], 700, 1), 3.5, .6, 20)), lambda P, N: mel(blanc, gris, .35 * sstep(0, 1, N[:, 2])))]
        Cp = [(0, blanc, 0), (.30, blanc, 0), (.38, ardoise, 0), (.46, ardoise, 0), (.52, blanc, 0), (.66, blanc * .92, 0), (.76, au2, .15), (.88, au, .50), (1, au, .65)]
        for i in range(10):                                    # remiges primaires, en eventail
            k = i / 9
            b = T_ * (1 - k) + W_ * k + (-1.5, 0, -.6 - .10 * i)
            a = math.radians(6 + 66 * k ** .9)                  # 0 = vers le bout, 90 = vers l'arriere
            aile.append(plume_(b, (-math.sin(a), s * math.cos(a), -.05 + .05 * k), (0, 0, 1), 43 - 7 * abs(k - .25), 4.5, Cp, 20 + i, courbe=.07))
        for i in range(10):                                    # secondaires
            k = i / 9
            b = (W_ * (1 - k / .55) + co * (k / .55) if k < .55 else co * (1 - (k - .55) / .45) + S * ((k - .55) / .45)) + (-2, 0, -1.6)
            aile.append(plume_(b, (-1, s * (.30 - .34 * k), -.05), (0, 0, 1), 34 - 5 * k, 4.9, Cp, 40 + i, courbe=.08, pointu=.62))
        Cc = [(0, blanc, 0), (.45, blanc, 0), (.62, gris, 0), (.74, ardoise, 0), (.80, blanc, 0), (1, blanc, 0)]
        for r_, (m_, l, wd, dz) in enumerate(((13, 19, 4.4, .8), (14, 12, 3.8, 1.9))):      # couvertures du dessus
            for i in range(m_):
                k = i / (m_ - 1)
                q = k * 3
                N_ = [T_, W_, co, S]
                b = N_[min(int(q), 2)] * (1 - (q - min(int(q), 2))) + N_[min(int(q), 2) + 1] * (q - min(int(q), 2))
                a = math.radians(np.interp(k, [0, .33, 1], [22, 62, 92]))
                aile.append(plume_(b + (1.0 - r_ * -.6, 0, dz), (-math.sin(a), s * math.cos(a), -.03), (0, 0, 1), l * (1.15 - .25 * abs(k - .3)), wd, Cc if r_ == 0 else [(0, blanc, 0), (.7, blanc, 0), (1, gris, 0)], 60 + r_ * 20 + i, courbe=.12, pointu=.6, n=6))
        for i in range(10):                                    # dessous
            k = i / 9
            b = T_ * (1 - k / .3) + W_ * (k / .3) if k < .3 else W_ * (1 - (k - .3) / .7) + S * ((k - .3) / .7)
            a = math.radians(np.interp(k, [0, .33, 1], [22, 62, 92]))
            aile.append(plume_(b + (0, 0, -3.0), (-math.sin(a), s * math.cos(a), -.02), (0, 0, -1), 18, 4.6, [(0, blanc, 0), (.8, blanc, 0), (1, gris, 0)], 90 + i, courbe=.02, pointu=.6, n=5))
        0 and aile.append(net(tube([tuple(S + (4.6, 0, 0)), tuple(co + (4.4, 0, 0)), tuple(W_ + (3.4, 0, 0)), tuple(T_ + (.6, s * 1.5, 0))], [.5, .85, 1.0, .15], 5, M["aurore"]), 0))      # bord d'attaque luisant
        P, N = surface(aile[0], 4000, 12 + s, lambda P: (P[:, 2] > 3) * 1.0)          # petites plumes sur le bras
        k = espace(P, 3.4)
        k = k[N[k][:, 2] > -.2][:80]
        c = mel(blanc * .92, gris, sstep(5, 13, P[k][:, 2]) * .3)
        aile.append(touffes(P[k], np.tile((-1.0, s * .55, 0), (len(k), 1)) + N[k] * .22, N[k], 8.0, 2.5, "peint_plume", c * .8, c * 1.1, 6, 4, .18))
        for q in aile:
            y = np.abs(getV(q)[:, 1])
            o.append(piece(q, num, np.clip((y - 9) / 84, 0, 1)))
    P, N = surface(corps, 6000, 5, lambda P: (np.abs(P[:, 0] - 2) < 20) * 1.0)
    k = espace(P, 4.6)[:90]
    c = robe_(P[k], N[k])
    o.append(touffes(P[k], np.tile((-1.0, 0, 0), (len(k), 1)) + N[k] * .25, N[k], 8.5, 2.7, "peint_plume", c * .85, c * 1.05, 5, 4, .22))
    log("epaules", (9, 8, 4))
    finir(o, "SM_C_Faucon", 26000, 1024, pied=None, az=-50, el=35, vues=(("jeu", -42, 42), ("face", -20, 10, .5, (18, 0, 3)), ("dessus", -90, 80), ("dos", 150, 30)))


# ------------------------------------------------------------------ Etoffes dans le repere du jeu
def cloche_(prof, plis, amp, mat, trim=None, c=(0, 0), squash=1.0, ourlet=None, ouvert=0.0, seed=0, nu=72, nv=16, ep=.6, bord=1.4, doublure=None, avance=None, puis=1.15, haut=0):
    """Robe ou pan de manteau : prof = [(rayon, z)] de haut en bas ; ouvert = fente devant en radians ; avance(v) decale vers x."""
    g = np.random.default_rng(seed)
    ph = g.uniform(0, TAU, 4)
    R = spline([(q[0], 0, q[1]) for q in prof], 48)
    n, m = 30, 140

    def f(u, v):
        a0 = ouvert / 2 * (.35 + .65 * v) if ouvert else 0
        a = a0 + (TAU - 2 * a0) * u if ouvert else TAU * u
        t = np.linspace(0, 1, 48)
        r, z = np.interp(v, t, R[:, 0]), np.interp(v, t, R[:, 2])
        q = pli(a * plis + .55 * np.sin(a * 2 + ph[0]) + .40 * np.sin(a * 3 + ph[1])) * (.75 + .25 * np.sin(a * 2 + ph[2]))
        r = r + q * amp * v ** puis
        z = z + (ourlet(u) if ourlet else 0) * v ** 3
        dx = avance(v) if avance else 0
        return c[0] + np.cos(a) * r * squash + dx, c[1] + np.sin(a) * r, z
    G = grille(f, n, m)
    if not ouvert:
        G = G[:, :-1]
    zt, zb = prof[0][1], prof[-1][1]
    q = coque(G, mat, trim, (c[0] + (avance(.5) if avance else 0), c[1], (zt + zb) / 2), ep, bord, .20, .16, 0, nu, nv, not ouvert, (haut, 1, int(bool(ouvert)), int(bool(ouvert))), True, doublure=doublure, angle=30)
    return piece(q, 4, np.clip((zt - getV(q)[:, 2]) / (zt - zb), 0, 1) ** 1.3)


def lambeaux(n=40, a=(0, 14), seed=1, dents=5, long=16):
    """Bas de tissu en lambeaux : profondeur ajoutee vers le bas, en fonction de u."""
    g = np.random.default_rng(seed)
    x = np.linspace(0, 1, n + 1)
    y = np.where(np.arange(n + 1) % 2, g.uniform(*a, n + 1), -g.uniform(0, a[1] * .4, n + 1))
    for i in g.choice(np.arange(1, n), dents, False):
        y[i] += g.uniform(.5, 1) * long
    y[-1] = y[0]
    return lambda u: np.interp(u, x, y)


def tour(P, seg, mat, r=(0, 0, 0), c=(0, 0, 0), angle=30, s=1.0, cap=True):
    """Piece tournee puis posee."""
    return net(place(lathe(P, seg, M[mat], cap=cap), c, r, s), angle)


def tuyau(P, r, mat, seg=7, n=None, angle=35):
    P = spline(np.asarray(P, float), n) if n else np.asarray(P, float)
    return net(tube(P, np.broadcast_to(np.asarray(r, float), (len(P),)) if np.ndim(r) == 0 or len(np.atleast_1d(r)) == len(P) else np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(r)), r), seg, M[mat]), angle)


def rivets_(P, N, r, mat, seg=6):
    """Rivets en calottes basses, tous dans un maillage."""
    V, F = [], []
    for p, n in zip(np.asarray(P, float), np.asarray(N, float)):
        n = unit(n)
        u = unit(np.cross(n, (0.21, .37, .9)))
        w = np.cross(n, u)
        o0 = len(V)
        for z, k in ((0, 1.0), (.55, .72)):
            V += [p + n * r * z + (u * math.cos(a) + w * math.sin(a)) * r * k for a in np.arange(seg) * TAU / seg]
        V.append(p + n * r * .8)
        F += [(o0 + i, o0 + (i + 1) % seg, o0 + seg + (i + 1) % seg, o0 + seg + i) for i in range(seg)] + [(o0 + seg + i, o0 + seg + (i + 1) % seg, o0 + 2 * seg) for i in range(seg)]
    o = mesh("rivets", V, F, M[mat])
    bpy_normales(o)
    return net(o, 40)


def tole(G, mat, dehors, ep=.7, rv="laiton", r=.75, pas=6.0, bord=1.6, nu=6, nv=6, trim=None):
    """Plaque rapportee et rivetee sur son pourtour."""
    G = np.asarray(G, float)
    q = coque(G, mat, trim, dehors, ep, .5, .1, .15, -.3, nu, nv, False, (1, 1, 1, 1), False, angle=24)
    L = []
    for A, B in ((G[0], G[1]), (G[-1], G[-2]), (G[:, 0], G[:, 1]), (G[:, -1], G[:, -2])):
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=1))]
        n = max(2, int(d[-1] / pas))
        for s in (np.arange(n) + .5) / n * d[-1]:
            p = np.array([np.interp(s, d, A[:, k]) for k in range(3)])
            e = np.array([np.interp(s, d, B[:, k]) for k in range(3)]) - p
            L.append(p + unit(e) * bord)
    L = np.array(L)
    c = G.reshape(-1, 3)
    n_ = []
    for p in L:
        k = np.argsort(((c - p) ** 2).sum(1))[:6]
        u, s_, vt = np.linalg.svd(c[k] - c[k].mean(0))
        n_.append(vt[2] * np.sign(vt[2] @ (p - np.asarray(dehors, float)) or 1))
    n_ = np.array(n_)
    return [q, rivets_(L + n_ * ep, n_, r, rv)]


# ------------------------------------------------------------------ Tourelle de fortune
def tourelle():
    reset()
    commun()
    PS.GR["degats"] = .8
    peinte("peint_cuivre", .42, .8, edge=1.7, ao=9, bump=.2, genre="metal")
    lueur("verdi", (.10, 1.0, .62), .85)
    cu, cu2, vdg = np.array((.470, .165, .066)), np.array((.200, .070, .036)), np.array((.075, .330, .265))

    def patine(seed=0, base=cu, k0=.10):
        def f(P, N):
            n = fbm(P / 13 + seed, 4, 3 + seed)
            c = mel(base, cu2, sstep(.05, -.35, n) * .7)
            return mel(c, vdg, sstep(k0, k0 + .10, fbm(P / 9 + 7 + seed, 4, 11 + seed) + .10 * (N[:, 2] < -.1)) * .95)
        return f
    o = []

    def cuiv(q, *a):
        teint(q, patine(*a))
        o.append(q)
        return q
    # ---- trepied
    H_ = np.array((0, 0, 56.0))
    for i, a in enumerate((58, -58, 180)):
        a = math.radians(a)
        d = np.array((math.cos(a), math.sin(a), 0))
        n = np.array((-d[1], d[0], 0))
        P0, K, Fp = H_ + d * 11, H_ + d * 31 + (0, 0, 3.5), d * 47 + (0, 0, 4.0)
        o.append(poutre([P0, (P0 + K) / 2 + (0, 0, 2.2), K], [4.2, 3.6, 3.2], [4.6, 4.0, 3.6], "sombre", (0, 0, 1), 3.4, 8, 6, 24))
        q = poutre([K, K * .5 + Fp * .5 + d * 2.4, Fp + (0, 0, 2)], [3.4, 3.0, 2.2], [4.2, 3.4, 2.4], "peint_cuivre", tuple(d), 3.4, 8, 6, 24)
        cuiv(q, i)
        o.append(tour([(.01, -5.4), (3.6, -5.2), (4.5, -3.6), (4.5, 3.6), (3.6, 5.2), (.01, 5.4)], 12, "laiton", (90, 0, math.degrees(a)), tuple(K)))
        o.append(tuyau([H_ + d * 8 + (0, 0, -13), (H_ + d * 8 + (0, 0, -13)) * .5 + (K * .45 + Fp * .55) * .5], 2.6, "sombre", 8))          # verin
        o.append(tuyau([(H_ + d * 8 + (0, 0, -13)) * .55 + (K * .45 + Fp * .55) * .45, K * .45 + Fp * .55], 1.5, "acier", 7))
        o.append(tour([(8.6, 0), (9.2, 1.0), (8.4, 2.6), (4.0, 3.6), (3.0, 6.4), (.01, 6.4)], 8, "sombre", (0, 0, math.degrees(a)), tuple(Fp * (1, 1, 0)), 20))
        o.append(tour([(.01, 0), (1.6, 0), (1.6, 1.4), (.01, 1.8)], 6, "laiton", (0, 0, 20), tuple(Fp * (1, 1, 0) + d * 5.6 + (0, 0, 2.9)), 20))
    o.append(tour([(4, 34), (9, 36), (10.5, 41), (8.6, 46), (8.6, 52), (13, 54), (14.5, 58), (14.5, 61.5), (12, 63), (.01, 63)], 16, "sombre", angle=24))
    for i in range(16):                                        # couronne dentee
        a = i * TAU / 16
        o.append(net(place(grid_box(1), (0, 0, 0), (0, 0, 0), (4.0, 3.0, 3.6)), 10))
        o[-1].data.materials.append(M["laiton"])
        place(o[-1], (0, 0, 0), (0, 0, math.degrees(a)))
        place(o[-1], (math.cos(a) * 16.2, math.sin(a) * 16.2, 59.6))
    # ---- corps : caisse taillee, tole rapiecee
    X0 = 70.0
    v = fonds([(box((-2, 0, 80), (19, 16.5, 14.5), 3.0), 0), (ell((-3, 0, 92), (17, 14, 8)), 5), ("-", box((22, 0, 98), (10, 40, 12), 1.0, rot(0, 40, 0)), 1.0)], .8)
    caisse = v.mesh(v.D, M["peint_cuivre"], 2400, 1)
    cuiv(fige(tailler(caisse, 9, .9, 18)), 5)
    # bouclier de tole, plie, un coin arrache
    for s, sd in ((1, 3), (-1, 9)):
        G = grille(lambda u, v: (31 - 9.0 * u ** 1.4 - 2.6 * np.abs(v - .5), s * (3.0 + (24 + 3 * (s > 0)) * u), 101 + 6 * u * (s > 0) - (38 + 5 * np.sin(u * 2.2)) * v - (9 * sstep(.55, 1.0, u) * (1 - v) if s < 0 else 0)), 7, 7)
        L = tole(G, "peint_cuivre", (0, 0, 80), 1.3, "laiton", 1.15, 7.0, 2.6, 6, 6)
        teint(L[0], patine(sd, cu if s > 0 else cu * .75, .05 if s < 0 else .16))
        o += L
    G = grille(lambda u, v: (31.6 - 9.0 * (.35 + .5 * u) ** 1.4 - 1.2 * np.abs(v - .5), 3.0 + 27 * (.35 + .5 * u) + 0 * v, 96 - 13 * v - 2 * u), 4, 4)
    o += tole(G, "sombre", (0, 0, 80), 2.3, "laiton", .9, 5.2, 1.6, 4, 4)
    # ---- reservoir vertical derriere, cheminee, manometre, tuyaux
    T = np.array((-25, 0, 0.0))
    q = tour([(.01, 60), (8, 60.4), (13.5, 63), (15.2, 68), (15.2, 98), (13.6, 104), (8.5, 108.5), (.01, 110)], 18, "peint_cuivre", c=tuple(T), angle=26)
    cuiv(q, 8)
    for z in (70.5, 84, 96.5):
        o.append(tour([(14.9, z - 1.8), (16.4, z - 1.5), (16.4, z + 1.5), (14.9, z + 1.8)], 18, "laiton", c=tuple(T), cap=False))
        a = np.arange(10) * TAU / 10 + .2
        o.append(rivets_(T + np.stack([np.cos(a) * 16.3, np.sin(a) * 16.3, 0 * a + z], 1), np.stack([np.cos(a), np.sin(a), 0 * a], 1), 1.0, "sombre"))
    G = grille(lambda u, v: (-25 + 15.4 * np.cos(2.2 + 1.0 * u + .1 * v), 15.4 * np.sin(2.2 + 1.0 * u + .1 * v), 94.5 - 8.6 * v - 1.5 * u), 4, 6)
    L = tole(G, "peint_cuivre", (-25, 0, 90), 1.1, "laiton", .8, 4.5, 1.4, 6, 4)
    teint(L[0], patine(2, vdg, 9))
    o += L
    o.append(tuyau([(-31, -5, 104), (-31, -5, 113), (-33, -5.4, 120)], 3.2, "sombre", 9, 5))
    o.append(tour([(3.0, 0), (4.6, .6), (5.0, 3.0), (3.6, 4.0), (2.6, 3.0), (2.6, .5)], 10, "laiton", (0, -16, 0), (-32.6, -5.4, 118.2), cap=False))
    o.append(tour([(.01, 0), (2.7, 0), (.01, .4)], 9, "verdi", (0, -16, 0), (-32.9, -5.4, 120)))
    for q in cabochon((-25 + 11.8, -12.6, 91), 5.0, 5.0, "verdi", "laiton", (.42, -.86, .18), 1.0, 16, 1.4):
        o.append(net(q, 26))
    nn = unit((.42, -.86, .18))
    c = np.array((-25 + 11.8, -12.6, 91)) + nn * 1.25
    o.append(net(tube([c, c + (2.2, 1.2, 2.6)], [.6, .15], 4, M["noir"]), 0))
    o.append(tuyau([(-20, 12, 100), (-12, 20, 103), (2, 20, 98), (6, 12, 90)], 2.3, "cuir_n", 7, 14))
    o.append(tuyau([(-18, -13, 72), (-10, -21, 66), (4, -20, 68), (6, -13, 74)], 1.9, "peint_cuivre", 7, 14))
    teint(o[-1], patine(4))
    # ---- double canon (piece 7), incline comme celui des sbires
    t = 15.0
    can = []
    for s in (1, -1):
        L = [tour([(.01, -14), (5.6, -13), (7.0, -9), (7.0, 4), (5.6, 6), (5.4, 24), (4.6, 25), (4.4, 44), (5.8, 46), (7.6, 53), (7.8, 56), (6.4, 56.5), (5.0, 53), (4.4, 44), (.01, 42)], 14, "peint_cuivre", angle=24)]
        teint(L[0], patine(12 + s, cu if s > 0 else cu * .8, .15))
        for z, r_, h in ((6, 7.4, 2.0), (25, 6.5, 2.4), (46, 7.0, 1.6)):
            L.append(tour([(r_ - 1.6, z - h), (r_, z - h * .7), (r_, z + h * .7), (r_ - 1.6, z + h)], 14, "laiton", cap=False))
        L.append(tour([(.01, 43.5), (4.3, 43.5), (.01, 44.5)], 10, "verdi"))
        for k in range(5):                                      # ouies de refroidissement
            L.append(net(place(H.blob((0, 0, 0), (.9, 2.0, 1.1), "noir", sub=1), (6.0, 0, 9.5 + k * 3.1)), 0))
        for q in L:
            place(q, (0, 0, 0), (0, 0, 180 if False else 0))
            place(q, (0, 0, 0), (0, 90 - t, 0))
            can.append(place(q, (14, s * 8.6, 83)))
    q = net(place(grid_box(3), (0, 0, 0), (0, 0, 0), (13, 26, 5)), 24)
    q.data.materials.append(M["sombre"])
    can.append(place(q, (30, 0, 87.5), (0, -t, 0)))             # joug qui relie les deux tubes
    n = np.array((math.cos(math.radians(t)), 0, math.sin(math.radians(t))))
    for q in cabochon((38, 0, 94), 5.2, 5.2, "verdi", "laiton", tuple(n), 2.6, 16, 1.8):      # l'oeil
        can.append(net(q, 26))
    can.append(net(tube([np.array((38, 0, 94)) + n * 2.6 + (0, 4.8 * math.cos(a), 4.8 * math.sin(a)) for a in np.linspace(0, TAU, 5)[:3:2]], [.7, .7], 4, M["sombre"]), 0))
    can.append(tuyau([(20, 0, 86), (38, 0, 93)], 4.6, "sombre", 10))
    for q in can:
        o.append(piece(q, 7))
    # ---- bande de boulons, fanion d'equipe, cle oubliee
    for i in range(9):
        q = i / 8
        p = np.array((6 + 8 * q, 17 + 5.0 * math.sin(q * PI), 87 - 34 * q * (1 - .15 * q)))
        o.append(tour([(.01, -4.6), (1.0, -4.6), (1.1, 1.4), (2.0, 1.6), (2.0, 3.8), (.01, 3.8)], 6, "laiton" if i % 3 else "acier", (0, 90 + 14 * math.sin(i), 6 * i), tuple(p), 20))
    m0, m1 = np.array((-33, 12, 98.0)), np.array((-37, 14, 124.5))
    o.append(tuyau([m0, m1], [1.2, .8], "bois", 6))
    G = grille(lambda u, v: (m1[0] - 1 - 27 * u + 1.0 * v, m1[1] + 3.4 * np.sin(u * 5.5) * (.25 + u), m1[2] - 1.5 - 14 * v * (1 - .55 * u) - 4 * u - 2.5 * u * v), 10, 12)
    q = coque(G, "equipe", None, (-45, 60, 115), .7, .5, nu=10, nv=6, dos=True)
    o.append(piece(q, 4, np.clip((m1[0] - getV(q)[:, 0]) / 27, 0, 1) * .8))
    k = [poutre([(0, 0, -9), (0, 0, 8)], [1.3, 1.5], [.8, .9], "acier", (1, 0, 0), 3, 8, 3, 24), net(tube([(3.4 * math.sin(a), 0, 11.5 - 3.4 * math.cos(a)) for a in np.linspace(.7, TAU - .7, 9) + PI], [1.3] * 9, 5, M["acier"]), 24)]
    for q in k:
        o.append(place(q, (-8, -9, 101), (62, 25, 20), 1.2))
    log("bouche de tir", (14 + 56 * n[0], "+-8.6", 83 + 56 * n[2]))
    finir(o, "SM_C_Tourelle", 20000, 1024)


# ------------------------------------------------------------------ Pion vivant
def pion():
    reset()
    commun()
    PS.GR["degats"] = .55
    mk("ivoire", (.640, .555, .420), .42, lo=.50, hi=1.35, edge=1.1, ao=8, bump=.10, genre=None)
    mk("ebene", (.040, .030, .038), .36, lo=.5, hi=2.4, edge=1.7, ao=8, genre=None)
    mk("drap", (.030, .032, .058), .92, lo=.45, hi=2.0, streak=(1, 1, .22), edge=.9, bump=.3, ao=9)
    mk("satin", (.560, .470, .330), .7, lo=.5, hi=1.4, streak=(1, 1, .22), edge=.8, ao=9)
    lueur("astre", (1.0, .55, .10), .9)
    o = []
    # ---- socle et fut de pion, tournes
    o.append(tour([(24, 1), (28.5, 1.5), (30.5, 4), (30.5, 8), (28, 10.5), (24.5, 11.5), (23, 14), (17, 17), (13.5, 24), (11, 36), (9.4, 54), (9.0, 70), (10.5, 80), (13, 86)], 32, "ivoire", angle=26))
    o.append(tour([(30.0, 4.6), (31.6, 5.0), (31.6, 7.6), (30.0, 8.0)], 32, "or_p", cap=False))
    for z, r in ((20, 16.0), (40, 11.4), (62, 9.9)):
        o.append(tour([(r - 1.4, z - 1.4), (r + .6, z - 1), (r + .6, z + 1), (r - 1.4, z + 1.4)], 24, "or_p", cap=False))
    for i in range(3):                                         # roulettes de laiton
        a = i * TAU / 3 + PI / 3
        o.append(tour([(.01, -2.2), (3.4, -2), (3.8, 0), (3.4, 2), (.01, 2.2)], 10, "laiton", (90, 0, math.degrees(a)), (math.cos(a) * 21, math.sin(a) * 21, 3.4)))
    # rouages a l'interieur du manteau, coeur dore
    for c, R, k in (((11.5, 3.5, 52), 7.2, 10), ((12.0, -4.5, 62), 5.2, 8), ((12.4, 2.6, 71), 4.0, 7)):
        P = []
        for i in range(k * 4):
            a = i * TAU / (k * 4)
            r = R * (1.0 if i % 4 < 2 else .80)
            P.append((r * math.cos(a), r * math.sin(a)))
        V = [(0, *p) for p in P] + [(1.8, *p) for p in P]
        m_ = len(P)
        q = mesh("roue", V, [tuple(range(m_)), tuple(range(m_, 2 * m_))[::-1]] + [(i, (i + 1) % m_, m_ + (i + 1) % m_, m_ + i) for i in range(m_)], M["laiton"])
        bpy_normales(q)
        o.append(place(net(q, 15), c))
        o.append(tour([(.01, 0), (R * .32, 0), (R * .26, 1.6), (.01, 1.9)], 8, "astre" if R > 7 else "sombre", (0, 90, 0), (c[0] + 1.6, c[1], c[2])))
    # ---- buste : plastron d'ivoire tourne, col en disque
    v = fonds([(ell3((0, 0, 101), (13.5, 17.5, 14.5)), 0), (ell3((0, 0, 88), (11, 13, 8)), 5), (miy(ell3((0, 17, 110), (8.5, 7.5, 7.5))), 5)], .7)
    X, Y, Z = v.X, v.Y, v.Z
    D = v.D - .9 * np.exp(-(Y / 1.6) ** 2) * (X > 0)
    o.append(fige(tailler(v.mesh(D.astype(np.float32), M["ivoire"], 1700, 1), 6.5, .6, 20)))
    C_ = lambda pts, off: v.onto(v.D, pts, (1, 0, 0), off)
    for s in (1, -1):
        P = C_([(0, s * y, z) for y, z in ((1.0, 90), (6.5, 95), (11.5, 103), (12.5, 111))], .1)
        o.append(tuyau(P, [.4, 1.0, 1.0, .4], "or_p", 5, 10))
        for k, (y, z) in enumerate(((4.2, 97.5), (4.8, 103), (4.2, 108.5))):      # brandebourgs
            p = C_([(0, s * y, z)], .5)[0]
            o.append(net(H.blob(tuple(p), (1.0, 1.4, 1.4), "or_p", sub=1), 20))
    for q in cabochon((13.8, 0, 104), 3.4, 3.4, "astre", "or_p", (1, 0, .1), 1.4, 14, 1.0):
        o.append(net(q, 26))
    o.append(tour([(8, 114), (11, 115), (18.5, 119), (19.5, 121), (18.5, 122.8), (10, 124.5), (8.5, 127), (8, 130)], 28, "ivoire", angle=24, cap=False))
    o.append(tour([(18.4, 119.7), (20.4, 120.2), (20.4, 121.8), (18.4, 122.4)], 28, "or_p", cap=False))
    # ---- tete : boule d'ivoire, visiere d'ebene, yeux dores, une felure
    t = fonds([(ell3((0, 0, 143), (16.5, 16.5, 16.5)), 0), ("-", limb3([(13.0, -11.5, 147.6), (16.6, -5, 145.4), (17.6, 0, 142.6), (16.6, 5, 145.4), (13.0, 11.5, 147.6)], [1.1, 3.0, 2.1, 3.0, 1.1]), .5), ("-", limb3([(6, 10, 160), (11, 12, 154), (9, 15.5, 148), (12, 14, 141)], [.3, .9, .7, .1]), .3)], .5)
    o.append(fige(net(t.mesh(t.D, M["ivoire"], 2300, 0), 28)))
    o.append(net(H.blob((0, 0, 143), (13.2, 13.2, 13.2), "noir", sub=3), 0))
    for s in (1, -1):
        o.append(net(H.blob((13.4, s * 5.6, 145.4), (2.2, 3.3, 1.7), "astre", (s * 14, 0, s * 20), 2), 0))
    o.append(tour([(10.6, 129.6), (12.3, 131.2), (14.6, 134.4), (15.8, 137.2)], 28, "ebene", cap=False))          # mentonniere d'ebene
    b = np.linspace(0, TAU, 33)
    o.append(net(tube(np.stack([16.6 * np.cos(b), 16.6 * np.sin(b), 152 * 0 * b + 137.2], 1) * (.94, .94, 1), [.8] * 33, 5, M["or_p"]), 30))
    o.append(net(tube([(16.7 * math.cos(a), 0, 143 + 16.7 * math.sin(a)) for a in np.linspace(.35, PI - .1, 17)], [.4] + [1.0] * 15 + [.4], 5, M["or_p"]), 30))
    o.append(tour([(4.6, 158), (5.0, 159.4), (2.6, 161), (1.6, 162.4), (2.3, 163.6), (.01, 165.2)], 12, "or_p"))
    # ---- manteau : ebene double de satin, ouvert devant, capeline aux couleurs de l'equipe
    dam = lambda u: 1.6 * np.abs(np.sin(u * PI * 12))
    o.append(cloche_([(14.6, 97), (15.6, 88), (18.5, 70), (24, 44), (31, 15)], 9, 3.0, "drap", "or_p", (0, 0), .96, dam, 1.15, 3, 64, 14, .8, 1.5, "satin"))
    o.append(tour([(14.6, 86.4), (16.9, 86.8), (17.2, 90.2), (14.6, 90.8)], 26, "cuir_n", cap=False))
    o.append(net(H.blob((16.6, 0, 88.6), (1.8, 3.2, 3.0), "or_p", sub=2), 22))
    G = grille(lambda u, v: (-(13.5 + 11 * v ** 1.1) * np.sin(.05 + (PI - .1) * u) * (1 + .07 * np.cos(u * 34) * v) + 5 * (1 - v) * (np.abs(u - .5) * 2) ** 3, -(17.5 + 9.5 * v) * np.cos((PI) * u) * (1 + .05 * np.cos(u * 34) * v), 118 - 46 * v - 6 * v * np.abs(np.sin(u * PI * 5)) + 1.0 * np.sin(u * PI)), 16, 44)
    q = coque(G, "equipe", "or_p", (20, 0, 95), .8, 1.3, .2, .16, 0, 34, 10, False, (1, 1, 1, 1), True, angle=30)
    o.append(piece(q, 4, np.clip((112 - getV(q)[:, 2]) / 44, 0, 1) ** 1.2 * .8))
    # ---- bras : rotules de laiton, ivoire tourne, gantelets
    def bras_(s, E, W):
        S = np.array((1, s * 21.5, 109.0))
        E, W = np.array(E, float), np.array(W, float)
        n = 1 if s < 0 else 2
        L = [net(H.blob(tuple(S), (6.8, 6.8, 6.8), "laiton", sub=2), 24)]
        for A, B, r in ((S, E, (3.0, 5.2, 4.6, 3.0)), (E, W, (3.2, 5.4, 4.8, 3.4))):
            d = B - A
            P = [A + d * k for k in (.10, .30, .72, .94)]
            L.append(net(tube(P, r, 10, M["ivoire"]), 28))
            L.append(net(tube([A + d * .60, A + d * .66], [r[2] + .9] * 2, 10, M["or_p"]), 28))
        L.append(net(H.blob(tuple(E), (4.6, 4.6, 4.6), "laiton", sub=2), 24))
        pav = [(ell3(tuple(W), (4.8, 4.2, 4.4)), 0)]
        for k in range(4):
            pav.append((limb3([tuple(W + (3.0, s * 1.5, 2.6 - k * 1.9)), tuple(W + (5.2, -s * 1.5, 2.6 - k * 1.9)), tuple(W + (2.0, -s * 4.0, 2.4 - k * 1.9))], [1.25, 1.2, 1.0]), .4))
        p = fonds(pav, .45)
        L.append(fige(net(p.mesh(p.D, M["ebene"], 600, 0), 30)))
        for q in L:
            P = getV(q)
            o.append(piece(q, n, sstep(4, 24, np.linalg.norm(P - S, axis=1))))
        return W
    W = bras_(-1, (-4, -33, 90), (20, -31, 86))
    # lance : hampe d'ebene, bagues, fer en forme de fou (piece 1)
    d = unit((1, .02, .34))
    A0, Z1 = W + (2, 2, 0) - d * 64, W + (2, 2, 0) + d * 62
    L = [tuyau([A0, W + (2, 2, 0), Z1], [1.7, 2.1, 2.0], "ebene", 8)]
    B3 = np.stack([np.cross(np.cross(d, (0, 0, 1.0)), d), unit(np.cross(d, (0, 0, 1.0))), d], 1)
    B3[:, 0] = unit(B3[:, 0])
    if np.linalg.det(B3) < 0:
        B3[:, 1] *= -1
    pc = [tour([(2.0, -3), (4.2, -2.4), (4.6, 0), (3.0, 1.2), (2.6, 3), (3.6, 4.4), (3.0, 6), (1.8, 7), (.01, 7)], 12, "or_p"),
          tour([(.01, 0), (2.6, 0), (3.0, 1.6), (.01, 3)], 10, "or_p", c=(0, 0, -128))]
    pc += tranche_([(0, 0, 5), (0, 0, 18), (0, 0, 38)], [(0, 3.0), (.32, 7.6), (.6, 4.8), (1, 0)], [(0, 3.0), (.32, 7.6), (.6, 4.8), (1, 0)], [(0, 1.8), (.5, 1.5), (1, .1)], [(-1, 0, "acier"), (-.52, .9, "or_p"), (-.36, 1.05, "ebene"), (.36, 1.05, "or_p"), (.52, .9, "acier"), (1, 0, None)], 14, (1, 0, 0))
    for q in pc:
        L.append(setV(q, getV(q) @ B3.T + Z1) or q)
    for k in (.36, .66, .80):
        L.append(tuyau([A0 + (Z1 - A0) * k - d * 1.0, A0 + (Z1 - A0) * k + d * 1.0], 2.8, "or_p", 10))
    r = ruban([Z1 - d * 3, Z1 - d * 7 + (-3, 2, -8), Z1 - d * 12 + (-5, 4, -17), Z1 - d * 19 + (-5, 3, -25)], 3.0, "equipe", None, (0, 1, 0), n=12, ep=.5, bord=.3, larg=[.5, 1, 1, .3], vrille=.7)
    L.append(r)
    for q in L:
        o.append(piece(q, 1, 1.0))
    # bouclier damier (piece 2)
    W = bras_(1, (-2, 34, 91), (20, 31, 90))
    n = unit((.86, .50, .08))
    B4 = np.stack([unit(np.cross((0, 0, 1), n)), np.cross(n, unit(np.cross((0, 0, 1), n))), n], 1)
    c = W + n * 7
    L = [tour([(13.6, -1.6), (16.4, -1.2), (17.0, .6), (15.6, 2.4), (13.6, 1.8)], 28, "or_p", cap=False)]
    for i in range(4):
        for r0, r1, z0, z1 in ((4.5, 9.2, 3.9, 3.0), (9.2, 14.0, 3.0, 1.2)):
            a = np.linspace(i * PI / 2, (i + 1) * PI / 2, 8)
            G = np.array([[(r_ * math.cos(b_), r_ * math.sin(b_), z_) for b_ in a] for r_, z_ in ((r0, z0), (r1, z1))])
            V = G.reshape(-1, 3)
            q = mesh("case", V, [(k, k + 1, k + 9, k + 8)[::-1] for k in range(7)], M["ivoire" if (i + (r0 > 5)) % 2 else "ebene"])
            apply_mod(q, "SOLIDIFY", thickness=1.4, offset=-1)
            bpy_normales(q)
            L.append(net(q, 20))
    L += [tour([(.01, 7.6), (1.6, 7.0), (2.6, 5.4), (4.8, 4.6), (5.0, 2.6), (.01, 2.6)][::-1], 14, "or_p"), tour([(.01, -1), (14, -1), (14, 0), (.01, 0)], 20, "sombre")]
    for q in L:
        setV(q, getV(q) @ B4.T + c)
        bpy_normales(q) if False else None
        o.append(piece(q, 2, 1.0))
    log("epaules", (1, 21.5, 109))
    finir(o, "SM_C_Pion", 26000, 1024)


# ------------------------------------------------------------------ Outils des morts
def griffes_(W, d, paume, s, L, r, mat, ferme=.35, ecart=.10, seg=6, onde=0):
    """Main decharnee : paume plate, quatre doigts et un pouce termines en pointe. d : sens de la main, paume : vers ou elle regarde, s : cote du pouce."""
    W, d = np.asarray(W, float), unit(d)
    p = unit(np.asarray(paume, float) - d * (np.asarray(paume, float) @ d))
    l = np.cross(d, p) * s
    P = np.array([W - d * L * .04, W + d * L * .12, W + d * L * .34])
    o = [net(poutre(P, [r * 1.3, r * 2.0, r * 2.7], [r * 1.1, r * 1.2, r * 1.0], mat, tuple(p), 2.6, 8, 4, 30), 30)]
    for k in range(4):
        q = k - 1.5
        b = W + d * L * (.32 - .02 * abs(q)) + l * q * L * .115
        l_ = L * (.72 - .07 * abs(q - .3))
        f = ferme * (1 + .18 * math.sin(k * 2.3 + onde))
        A = [b, b + d * l_ * .36 + l * q * l_ * ecart * .5 + p * l_ * .02, b + d * l_ * (.74 - .25 * f) + l * q * l_ * ecart + p * l_ * .45 * f, b + d * l_ * (1.0 - .55 * f) + l * q * l_ * ecart * 1.2 + p * l_ * 1.0 * f]
        o.append(net(tube(spline(A, 8), r * np.array([1.05, .80, .72, .98, .66, .80, .50, .04]), seg, M[mat]), 30))
    b = W + d * L * .10 - l * L * .15
    A = [b, b + d * L * .18 - l * L * .16 + p * L * .05, b + d * L * .40 - l * L * .16 + p * L * .16, b + d * L * .56 - l * L * .06 + p * L * .24]
    o.append(net(tube(spline(A, 7), r * np.array([1.2, .95, .8, 1.0, .7, .55, .04]), seg, M[mat]), 30))
    return o


def os_(A, B, r, mat="peint_os", seg=7, c=0.0, n=8):
    """Os long : tetes renflees, fut mince a pans."""
    A, B = np.asarray(A, float), np.asarray(B, float)
    t = np.linspace(0, 1, n)
    R = np.interp(t, [0, .06, .16, .35, .65, .85, .94, 1], [1.0, 1.75, 1.35, .82, .76, 1.15, 1.60, .9]) * r
    P = A + (B - A) * t[:, None] + np.array((c, 0, 0)) * np.sin(PI * t)[:, None]
    return net(tube(P, R, seg, M[mat]), 26)


def crane3(e=1.0, h=.5, gueule=0.0):
    """Crane taille, face vers +X, centre au milieu de la boite."""
    L = [(ell((0, 0, 1), (11.4, 8.7, 9.4)), 0), (ell((6.5, 0, -4), (6.4, 6.4, 6.4)), 3), (miy(limb([(11.2, 5.2, -4.6), (7.5, 8.0, -4.4), (1, 8.4, -3.2)], [1.3, 1.4, .9])), 1.6), (miy(limb([(11.8, 1.8, 1.8), (10.6, 5.4, 2.5), (7, 8.2, .6)], [1.2, 1.6, 1.0])), 1.2),
         (limb([(9.0, 0, -6.5), (10.2, 0, -10.2)], [4.4, 3.7]), 1.8), ("-", miy(ell((11.6, 4.1, -1.6), (3.6, 2.9, 2.6), rot(-14, 0, 0))), .8), ("-", limb([(14.2, 0, -3.6), (14.6, 0, -6.4)], [.7, 1.5]), .5), ("-", miy(ell((2.5, 9.6, -.2), (4.6, 1.7, 3.6))), 1.6), ("-", miy(ell((6.5, 6.8, -9.0), (3.0, 2.2, 2.6))), 1.0)]
    v = fonds(L, h)
    q = [v.mesh(v.D, M["peint_os"], 1700, 1)]
    fige(tailler(q[0], 3.6, .75, 22, 6, lambda P: (P[:, 0] > 9) * .5))
    G = 4.2 * gueule
    vj = fonds([(miy(limb([(1.5, 7.0, -5.5), (1.8, 6.6, -11 - G * .6), (7.5, 4.6, -14.6 - G), (12.2, 0, -15.4 - G * 1.2)], [1.3, 1.7, 1.8, 2.1])), 0)], h)
    q.append(fige(net(vj.mesh(vj.D, M["peint_os"], 520, 0), 26)))
    V, F = [], []
    g = np.random.default_rng(5)
    for up in (1, 0):
        for k in range(-4, 5):
            if (up, k) in ((1, 3), (0, -2)):                     # dents perdues
                continue
            a = k * .30
            x, y = (13.4 if up else 12.4) - 5.4 * (1 - math.cos(a)) * 1.2 - (0 if up else .3), 4.3 * math.sin(a)
            z0, z1 = (-9.6, -13.0 - g.uniform(0, .6)) if up else (-14.6 - G * 1.15, -11.9 - G * 1.15 + g.uniform(0, .6))
            t = np.array((math.sin(a) * -.9, math.cos(a), 0)) * .62
            n = np.array((math.cos(a), math.sin(a), 0)) * .55
            i = len(V)
            c = np.array((x, y, 0))
            for z, w in ((z0, 1.0), (z1, .62)):
                V += [c - t * w - n * w + (0, 0, z), c + t * w - n * w + (0, 0, z), c + t * w + n * w + (0, 0, z), c - t * w + n * w + (0, 0, z)]
            F += [(i + a_, i + (a_ + 1) % 4, i + 4 + (a_ + 1) % 4, i + 4 + a_) for a_ in range(4)] + [(i, i + 3, i + 2, i + 1), (i + 4, i + 5, i + 6, i + 7)]
    d = mesh("dents", V, F, M["peint_os"])
    bpy_normales(d)
    q.append(net(d, 20))
    q.append(net(H.blob((5.5, 0, -3), (6.5, 5.6, 4.5), "noir", sub=2), 0))
    for s in (1, -1):
        q.append(net(H.blob((10.0, s * 4.0, -1.7), (1.7, 1.35, 1.2), "ame", sub=2), 0))
    for x in q:
        setV(x, getV(x) * e)
    return q


def haillon(pts, w, mat, seed=1, n=14, cote=(0, 1, 0), bout=.25, poids=None):
    """Bande dechiree, plus etroite et effilochee vers le bout."""
    g = np.random.default_rng(seed)
    q = ruban(pts, w, mat, None, cote, n=n, ep=.55, bord=.3, larg=[.9, 1, .8, .9, .55, bout], vrille=g.uniform(-.5, .5), m=5, wave=.8)
    P = getV(q).astype(float)
    a, b = np.asarray(pts[0], float), np.asarray(pts[-1], float)
    k = np.clip(((P - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)
    P += (fbm(P / 5 + seed * 3, 3, seed)[:, None] * k[:, None] * w * .35)
    setV(q, P)
    return piece(q, 4, k ** 1.2 * .9 if poids is None else k * poids)


# ------------------------------------------------------------------ Revenant : mort voute en haillons
def revenant():
    reset()
    commun()
    PS.GR["degats"] = .5
    spec = np.array((.035, .42, .62))
    peinte("peint_os", .55, lueur_=True, edge=1.1, ao=8, bump=.3, lo=.5, hi=1.2)
    peinte("peint_loque", .95, lueur_=True, edge=.6, ao=8, bump=.3, streak=(1, 1, .3), genre="tissu")
    lueur("ame", (.10, .75, 1.0), .9)
    lueur("ame2", (.03, .34, .60), .55)
    o = []
    osc, osf = np.array((.300, .320, .270)), np.array((.120, .140, .150))

    def osseux(q, c0=None, r0=1.0, r1=0.0):
        """Os patine ; r1 : force de la lueur au-dela de c0."""
        def f(P, N):
            c = mel(osc, osf, sstep(.10, -.30, fbm(P / 5, 3, 2)))
            return mel(c, spec, k_(P)) if c0 is not None else c

        def k_(P):
            return sstep(r0 * .35, r0, np.linalg.norm(P - np.asarray(c0, float), axis=1)) * r1
        return teint(q, f, (lambda P, N: k_(P) * .75) if c0 is not None else 0.0)
    # colonne, bassin
    Cv = spline([(-3, 0, 70), (-9, 0, 84), (-12, 0, 100), (-7, 0, 116), (5, 0, 126), (15, 0, 129)], 13)
    for i, p in enumerate(Cv):
        d = unit(Cv[min(i + 1, 12)] - Cv[max(i - 1, 0)])
        q = tour([(.01, -2.0), (2.6, -2.0), (3.3, -1), (2.5, 0), (3.3, 1.2), (2.6, 2.0), (.01, 2.0)], 7, "peint_os", (0, math.degrees(math.atan2(d[0], d[2])), 0), tuple(p), 20)
        o.append(osseux(q))
        n = np.array((-d[2], 0, d[0]))
        o.append(osseux(net(pointe([p + n * 1.5, p + n * 5.0, p + n * 7.0 - d * 2.5], 1.5, .15, "peint_os", 5, 5), 20)))
    v = fonds([(miy(limb([(-6, 2, 73), (-3, 8, 76), (4, 10, 72), (7, 6, 66)], [2.6, 3.0, 2.4, 1.8])), 0), (ell((-6, 0, 71), (3.6, 5.0, 6)), 2), (miy(ell((1, 9, 66), (4, 3.4, 4))), 2)], .7)
    o.append(osseux(fige(net(v.mesh(v.D, M["peint_os"], 900, 0), 24))))
    # cage thoracique : cotes en arc, ame prisonniere
    for i in range(6):
        k = i / 5
        c = np.array((-10.5 + 3.5 * k + 6 * k ** 3, 0, 93 + 26 * k))
        w, pr = 12.5 + 3.2 * math.sin(k * PI) - 2.0 * k, 21 - 3.0 * abs(k - .5)
        for s in (1, -1):
            if (i, s) in ((1, -1),):                            # cote brisee
                P = [c, c + (-1, s * 6, 1), c + (3, s * w, -2.5), c + (7, s * w * 1.02, -6)]
            else:
                P = [c, c + (-1, s * 6, 1), c + (3, s * w, -2.5), c + (pr * .62, s * w * .90, -8), c + (pr * .98, s * w * .30, -10.5 + 2 * k)]
            o.append(osseux(net(tube(spline(P, 9), [1.0, 1.3, 1.3, 1.25, 1.15, 1.1, 1.05, 1.1, .5], 5, M["peint_os"]), 24)))
    o.append(osseux(poutre([(9.5, 0, 87), (11, 0, 98), (12.5, 0, 110)], [1.4, 2.0, 2.8], [1.1, 1.2, 1.4], "peint_os", (1, 0, 0), 3, 7, 5, 24)))
    o.append(net(H.blob((-1, 0, 101), (5.4, 6.0, 8.5), "ame2", (0, 16, 0), 2), 0))
    for i, (a, b) in enumerate((((-1, 2, 106), (6, 5, 117)), ((0, -3, 98), (6, -6, 90)), ((1, 0, 108), (11, 1, 121)))):
        o.append(net(tube(spline([a, (np.array(a) + b) / 2 + (2, 2 - i * 2, 0), b], 7), [2.2, 2.0, 1.6, 1.2, .8, .4, .05], 5, M["ame2"]), 0))
    # crane penche en avant
    for q in crane3(1.02, .5, .9):
        place(q, (0, 0, 0), (0, 12, 0))
        place(q, (0, 0, 0), (7, 0, -8))
        place(q, (24.5, -.5, 133.5))
        o.append(osseux(q) if q.data.materials[0].name == "peint_os" else q)
    # ---- bras (1 droit, 2 gauche)
    S_ = {}
    for s, E, W, d, pa in ((-1, (-9, -28, 93), (13, -31, 70), (.75, .05, -.75), (.45, .5, .35)), (1, (6, 31, 100), (31, 26, 101), (1, -.12, .10), (.05, -.10, -1))):
        S, E, W = np.array((0, s * 17.5, 119.0)), np.array(E, float), np.array(W, float)
        S_[s] = S
        L = [os_(S, E, 2.7), os_(E + (0, s * 1.0, 0), W + (0, s * 1.1, .4), 1.7), os_(E - (0, s * 1.4, 0), W - (0, s * 1.1, .4), 1.5)]
        L += griffes_(W, d, pa, -s, 21, 1.45, "peint_os", .42 if s > 0 else .55, .16, 6, s)
        for q in L:
            osseux(q, E, 42, 1.0)
        L.append(osseux(net(H.blob(tuple(S + (0, s * .5, .5)), (4.0, 3.8, 3.8), "peint_os", sub=1), 20)))
        L.append(osseux(net(pointe([E, E - unit(W - E) * 4.5], 2.4, .3, "peint_os", 4, 5), 20)))
        if s < 0:                                              # fer de galerien, trois maillons
            dd = unit(W - E)
            c = W - dd * 3.5
            u = unit(np.cross(dd, (0, 0, 1)))
            w = np.cross(dd, u)
            L.append(net(tube([c + (u * math.cos(a) + w * math.sin(a)) * 4.4 for a in np.linspace(0, TAU, 13)], [1.7] * 13, 5, M["fer"]), 24))
            for i in range(4):
                e_, r_ = np.array((0, 0, -4.4 - i * 5.0)), 1.9
                x = np.array((1, 0, 0)) if i % 2 else np.array((0, 1, 0))
                L.append(net(tube([c + e_ + x * r_ * math.cos(a) + np.array((0, 0, 3.3)) * math.sin(a) for a in np.linspace(0, TAU, 9)], [.75] * 9, 4, M["fer"]), 20))
        # manche en loques, retournee sur le coude
        m = E * .45 + S * .55
        L.append(teint(haillon([S + (0, s * 2, 4), m + (-3, s * 3.5, 2), E + (-4, s * 3.5, -5), E + (-7, s * 3, -20)], 6.0, "peint_loque", 7 + s, 12, (1, 0, 0)), lambda P, N: mel((.030, .050, .070), (.075, .120, .140), sstep(100, 76, P[:, 2]))))
        for q in L:
            o.append(piece(q, 1 if s < 0 else 2, sstep(3, 22, np.linalg.norm(getV(q) - S, axis=1))))
        o.append(osseux(net(tube(spline([(9.5, s * 2, 112), (6, s * 10, 120), S], 6), [1.3, 1.5, 1.4, 1.4, 1.6, 1.9], 6, M["peint_os"]), 24)))      # clavicule
    # ---- jambes, genoux flechis
    for s in (1, -1):
        Hp, K, A = np.array((0, s * 9.5, 67.0)), np.array((9, s * 11.5, 37.0)), np.array((-3, s * 11, 8.0))
        L = [os_(Hp, K, 3.1), os_(K + (0, s * 1.2, 0), A + (0, s * 1.0, 0), 2.2), os_(K - (1.5, s * 1.6, 1), A - (.5, s * 1.6, 0), 1.5), net(H.blob(tuple(K + (2.6, 0, .5)), (2.4, 3.0, 3.4), "peint_os", sub=1), 20)]
        L.append(poutre([A + (-4.5, 0, -4.5), A + (2, 0, -1.5), A + (9, s * .8, -5.0)], [2.2, 3.2, 4.0], [2.4, 3.0, 1.6], "peint_os", (0, 0, 1), 3, 8, 6, 24))
        for k in range(4):
            L.append(net(pointe([A + (8, s * .8 + (k - 1.5) * 2.1, -4.8), A + (13, s * 1.0 + (k - 1.5) * 2.7, -4.2), A + (18 - abs(k - 1.5) * 1.6, s * 1.2 + (k - 1.5) * 3.2, -7.4)], 1.25, .1, "peint_os", 6, 5), 24))
        for q in L:
            osseux(q, Hp, 72, .80)
            o.append(anim(q, 1.0 if s > 0 else 0.0, 67))
        o.append(anim(teint(haillon([K + (2, s * 3, 12), K + (4.5, s * 2, 2), K + (2, s * 3, -9), K + (-1, s * 4, -20)], 4.0, "peint_loque", 20 + s, 10, (0, 1, 0)), (.050, .070, .095)), 1.0 if s > 0 else 0.0, 67))
    # ---- haillons : capuche tombee, cape courte, pagne en lambeaux
    def etoffe(z0, z1, a=(.028, .046, .070), b=(.080, .150, .180)):
        return (lambda P, N: mel(mel(a, b, sstep(z0, z1, P[:, 2]) * .9 + .3 * fbm(P / 8, 3, 4)), spec, sstep(z1 + 8, z1 - 8, P[:, 2]) * .8)), (lambda P, N: sstep(z1 + 7, z1 - 10, P[:, 2]) * .35)
    lb = lambeaux(26, (0, 13), 5, 4, 17)
    G = grille(lambda u, v: (-7 + 13 * (1 - v) * np.exp(-((u - .5) * 3) ** 2) - (17.5 + 6.5 * v) * np.sin(PI * u) * (1 + .08 * np.cos(u * 40) * v) + 8 * np.abs(u - .5) * 2 * (1 - v), -(20.5 + 5 * v) * np.cos(PI * (u * 1.0)) * (1 + .06 * np.cos(u * 36) * v), 129.5 - 5.5 * np.abs(np.cos(PI * u)) ** 2 - 3 * np.sin(PI * u) - 40 * v - (lb(u) + 6) * v ** 3), 18, 60)
    q = teint(coque(G, "peint_loque", None, (20, 0, 105), .8, .6, .2, .1, 0, 40, 12, False, (1, 1, 1, 1), True, angle=30), *etoffe(118, 78))
    o.append(piece(q, 4, np.clip((116 - getV(q)[:, 2]) / 50, 0, 1) ** 1.2))
    o.append(teint(net(tube(spline([(13, 15, 119), (8, 19, 123.5), (-4, 14, 128), (-9, 0, 129), (-4, -14, 128), (8, -19, 123.5), (13, -15, 119)], 19), 3.2 + 1.1 * np.sin(np.arange(19) * 1.7), 7, M["peint_loque"]), 26), (.040, .066, .095)))      # capuche en bourrelet
    lb2 = lambeaux(34, (0, 15), 8, 5, 18)
    q = cloche_([(9.6, 78), (12.5, 73), (15.5, 60), (18, 44)], 8, 2.6, "peint_loque", None, (0, 0), .92, lambda u: lb2(u) * -1.0, .9, 4, 58, 10, .7, .5)
    o.append(teint(q, *etoffe(72, 40, (.034, .040, .062), (.070, .110, .150))))
    a = np.linspace(0, TAU, 25)
    o.append(net(tube(np.stack([10.6 * np.cos(a), 11.8 * np.sin(a), 77 + .8 * np.sin(a * 3)], 1), [1.5] * 25, 6, M["corde"]), 40))
    # echarpe aux couleurs de l'equipe nouee a la taille
    o.append(ruban(np.stack([11.6 * np.cos(a) + .4, 12.8 * np.sin(a), 73.5 + 1.6 * np.sin(a + 1)], 1), 2.6, "equipe", None, (0, 0, 1), n=26, ep=.8, bord=.4, dehors=(0, 0, 73)))
    for i, (y, l) in enumerate(((5.5, 33), (2.2, 24))):
        o.append(haillon([(11.5, y, 73), (15.5, y + 1.5, 64), (16.5, y + 1, 73 - l * .7), (18, y + 3, 73 - l)], 3.6, "equipe", 30 + i, 12, (0, 1, 0), .5))
    # glas felee pendue au cou : la marque de la Dame
    o.append(tuyau([(14, 7, 119), (17, 3, 111), (17.5, 0, 107), (17, -3, 111), (14, -7, 119)], .7, "corde", 5, 11))
    for q in cloche_glas(6.0, "or_p"):
        o.append(place(q, (18, 0, 107), (0, -10, 12)))
    log("epaules", tuple(S_[-1]), tuple(S_[1]))
    finir(o, "SM_C_Revenant", 21000, 1024, e=1.042, dz=-.5, vues=(("jeu", -38, 34), ("face", -22, 6, .62, (10, 0, 112)), ("cote", -90, 6), ("dos", 148, 26)))


def cloche_glas(R, mat="or_p", lueur_="ame", felure=True):
    """Cloche : anneau en (0, 0, 0), ouverture vers -z ; R rayon de la gueule."""
    P = [(.01, -.42), (.30, -.44), (.52, -.60), (.60, -.85), (.66, -1.25), (.76, -1.62), (.95, -1.88), (1.02, -1.98), (1.0, -2.06), (.90, -2.04), (.72, -1.78), (.60, -1.40), (.52, -.95), (.01, -.75)]
    q = tour([(r * R, z * R) for r, z in P], 22 if R > 8 else 14, mat, angle=24)
    if felure:
        V = getV(q)
        a = np.degrees(np.arctan2(V[:, 1], V[:, 0]))
        V[:, 2] += R * .55 * np.exp(-((a - 38) / 9) ** 2) * (V[:, 2] < -1.8 * R)
        setV(q, V)
    L = [q]
    for z, r in ((-.86, .625), (-1.60, .775)):
        L.append(tour([((r - .03) * R, (z - .05) * R), ((r + .035) * R, (z - .03) * R), ((r + .035) * R, (z + .03) * R), ((r - .05) * R, (z + .05) * R)], 22 if R > 8 else 14, mat, cap=False))
    L.append(net(tube([(0, .30 * R * math.cos(a), -.18 * R + .26 * R * math.sin(a)) for a in np.linspace(0, TAU, 11)], [.09 * R] * 11, 5, M[mat]), 26))
    L.append(net(tube([(0, 0, -.8 * R), (.03 * R, 0, -1.8 * R)], [.05 * R] * 2, 5, M["sombre"]), 26))
    L.append(net(H.blob((.03 * R, 0, -1.98 * R), (.20 * R, .20 * R, .24 * R), lueur_, sub=2 if R > 8 else 1), 0))
    return L


# ------------------------------------------------------------------ La Dame du glas
def manche_(P, r0, r1, sag, mat, seed=1, nu=26, nv=8, dech=(0, 7), haut=(0, 0, 1)):
    """Manche large et tombante le long d'un bras ; l'ourlet pend et se dechire."""
    C = spline(np.asarray(P, float), 40)
    T = unit(np.gradient(C, axis=0))
    S = unit(np.cross(T, haut))
    N = np.cross(S, T)
    lb = lambeaux(18, dech, seed, 3, dech[1] * 1.4)

    def f(u, v):
        i = v * 39
        c, s, n, t = ([np.interp(i, np.arange(40), A[:, k]) for k in range(3)] for A in (C, S, N, T))
        a = TAU * u + PI / 2
        r = r0 + (r1 - r0) * v ** 1.6
        r = r * (1 + .10 * np.cos(a * 6 + seed) * v)
        b = np.clip(-np.sin(a), 0, 1) ** 1.5 * v ** 2.2
        q = [c[k] + (s[k] * np.cos(a) * .85 + n[k] * np.sin(a)) * r + t[k] * -lb(u) * .25 * v ** 4 for k in range(3)]
        q[2] = q[2] - b * sag - lb(u) * v ** 6 * .7
        return q
    G = grille(f, 20, 60)[:, :-1]
    return coque(G, mat, None, tuple(C[20]), .7, .5, .2, .1, 0, nu, nv, True, (0, 1, 0, 0), True, angle=30)


def dame():
    reset()
    commun()
    PS.GR["degats"] = .30
    spec, clair = np.array((.020, .34, .60)), np.array((.16, .62, .80))
    nuit, bleu = np.array((.014, .026, .070)), np.array((.028, .115, .240))
    peinte("peint_robe", .86, lueur_=True, edge=.9, ao=16, bump=.25, streak=(1, 1, .22), genre="tissu")
    peinte("peint_voile", .70, lueur_=True, edge=1.3, ao=12, bump=.15, streak=(1, 1, .22), genre="tissu")
    peinte("peint_os", .45, lueur_=True, edge=1.0, ao=8, bump=.1, lo=.6, hi=1.15)
    lueur("ame", (.10, .75, 1.0), .95)
    lueur("ame2", (.03, .34, .62), .6)
    mk("cire", (.300, .330, .400), .5, lo=.5, hi=1.4, edge=.6, ao=6, genre=None)
    mk("vieil_or", (.330, .200, .066), .45, .8, lo=.35, hi=1.9, edge=1.7, ao=8)
    o = []

    def tisse(q, z0, z1, a=nuit, b=bleu, l=.55, g=0.0):
        def f(P, N):
            k = sstep(z0, z1, P[:, 2] + 6 * fbm(P / 22, 2, 3))
            return mel(mel(a, b, k), spec, sstep(.62, 1.05, k) * .9 + g)
        return teint(q, f, lambda P, N: sstep(.60, 1.1, sstep(z0, z1 - .15 * (z0 - z1), P[:, 2])) * l)
    # ---- robe : trois etages de tissu qui flottent
    tr = lambda v: -20 * v ** 2.2
    lb = lambeaux(46, (0, 20), 3, 7, 26)
    o.append(tisse(cloche_([(12.5, 178), (14.5, 166), (21, 144), (31, 108), (41, 70), (50, 34)], 11, 8.0, "peint_robe", None, (0, 0), .92, lambda u: -lb(u), 1.35, 3, 92, 18, .9, .7, avance=tr), 165, 34))
    lb1 = lambeaux(38, (0, 16), 11, 6, 20)
    o.append(tisse(cloche_([(12, 172), (16, 150), (23, 110), (30, 66), (36, 22)], 9, 6.0, "peint_voile", None, (0, 0), .92, lambda u: -lb1(u), 0, 7, 72, 14, .8, .5, avance=lambda v: -26 * v ** 2.0), 130, 18, bleu * .7, np.array((.030, .20, .38)), .75))
    lb2 = lambeaux(30, (0, 12), 21, 5, 18)
    o.append(tisse(cloche_([(14.2, 181), (17.5, 168), (24, 150), (29, 134)], 10, 4.0, "peint_voile", None, (0, 0), .95, lambda u: -lb2(u), 1.9, 9, 64, 9, .8, .5, avance=lambda v: -5 * v), 185, 120, nuit * 1.4, np.array((.040, .150, .300)), .25))
    g = np.random.default_rng(6)
    for i in range(9):                                         # langues d'ame sous l'ourlet
        a = i * TAU / 9 + .3
        r = 24 + 7 * (i % 2)
        p = np.array((math.cos(a) * r * .8 - 20, math.sin(a) * r, 36.0))
        q = net(tube(spline([p, p + (-5, math.sin(a) * 3, -14), p + (-15 - 4 * (i % 3), math.sin(a) * 8, -25), p + (-30 - 5 * (i % 2), math.sin(a) * 9, -28 + 6 * (i % 3))], 9), np.array([4.2, 4.0, 3.5, 2.9, 2.3, 1.7, 1.1, .6, .05]), 6, M["ame2"]), 0)
        o.append(piece(q, 4, 1.0))
    # ---- buste
    v = fonds([(ell((0, 0, 184), (10.5, 12.5, 15)), 0), (ell((2, 0, 202), (11.5, 16.5, 14)), 7), (miy(ell((-1, 17, 212), (7.5, 8, 6.5))), 6), (limb([(0, 0, 214), (3, 0, 232)], [6, 4.4]), 4)], .85)
    D = v.D
    corps = fige(tailler(v.mesh(D, M["peint_robe"], 2200, 1), 8, .6, 20))
    o.append(teint(corps, lambda P, N: mel(nuit * 1.2, bleu * .8, sstep(180, 215, P[:, 2]) * .7)))
    for s in (1, -1):                                          # corset en cotes de vieil or
        for i in range(5):
            z = 176 + i * 8.0
            P = v.onto(D, [(0, s * y, z + dz) for y, dz in ((.4, -4.5), (4, -2.6), (8.0, 1.0), (10.8 + .5 * i, 5.5))], (1, 0, 0), .5)
            o.append(tuyau(P, [1.7, 1.5, 1.1, .15], "vieil_or", 6, 9))
        o.append(tour([(.01, 7), (3.0, 6.0), (6.5, 3.0), (9.0, -1.5), (10.4, -6), (9.4, -6.5), (.01, -2)], 9, "vieil_or", (-s * 32, -6, s * 20), (-1, s * 21.5, 214.5), 18))      # epaulieres a pans
        for k, a in enumerate((-28, 0, 28)):
            p = np.array((-1 + 9 * math.sin(math.radians(a)), s * 25.5, 217.5 - abs(a) * .06))
            o.append(net(pointe([p, p + (2.0 * math.sin(math.radians(a)), s * 5, 5), p + (4 * math.sin(math.radians(a)), s * 5.5, 13 - abs(a) * .15)], 1.7, .08, "vieil_or", 7, 5), 20))
    o.append(tuyau(v.onto(D, [(0, 0, z) for z in (172, 182, 194, 206)], (1, 0, 0), .5), [1.4, 1.9, 1.9, .4], "vieil_or", 6, 9))
    for q in cabochon(tuple(v.onto(D, [(0, 0, 206)], (1, 0, 0), .6)[0]), 3.6, 5.2, "ame", "vieil_or", (1, 0, .15), 1.8, 14, 1.0):
        o.append(net(q, 26))
    # ---- masque de porcelaine
    vm = fonds([(ell((4, 0, 246), (9.5, 8.4, 12.5)), 0), (ell((7, 0, 239), (6.0, 5.8, 8.5)), 4), (limb([(13.6, 0, 249), (15.4, 0, 243.5)], [.7, 1.2]), 1.6), (miy(limb([(13.6, 1.6, 250.0), (12.4, 5.5, 251.4), (8, 8.0, 250)], [.7, 1.0, .6])), 1.6),
                ("-", miy(ell((13.2, 4.1, 246.6), (2.7, 2.9, 1.35), rot(-16, 0, 0))), .9), ("-", limb([(14.4, -2.2, 237.4), (14.9, 0, 238.0), (14.4, 2.2, 237.4)], [.25, .55, .25]), .5), ("-", box((-14, 0, 246), (14, 20, 30)), .5)], .45)
    masque = fige(tailler(vm.mesh(vm.D, M["peint_os"], 2400, 1), 5.0, .55, 20, 3, lambda P: (P[:, 0] > 11) * .6))

    def porcelaine(P, N):
        c = mel((.44, .49, .57), (.16, .22, .33), sstep(238, 229, P[:, 2]) + sstep(6, 1, P[:, 0]))
        larme = sum(np.exp(-((P[:, 1] - s * (4.3 + .12 * (246 - P[:, 2]))) / .75) ** 2) for s in (1, -1)) * sstep(246.5, 245, P[:, 2]) * sstep(228, 240, P[:, 2]) * (P[:, 0] > 5)
        return mel(c, (.015, .10, .20), larme * .95)
    o.append(teint(masque, porcelaine))
    o.append(net(H.blob((4.5, 0, 245), (6.6, 6.4, 9.5), "noir", sub=2), 0))
    for s in (1, -1):
        o.append(net(H.blob((11.4, s * 4.1, 246.5), (1.6, 2.5, 1.15), "ame", (s * -16, 0, 0), 2), 0))
    # ---- voile : ouvert devant, tombe dans le dos jusqu'a mi-robe
    lb3 = lambeaux(32, (0, 16), 31, 6, 22)
    tv = [0, .07, .16, .27, .38, .50, .72, 1]
    Rx, Ry = [.5, 9.5, 14.5, 15.5, 15.0, 22, 26, 34], [.5, 9.5, 13.2, 13.6, 14.0, 27, 32, 42]
    Zv, Xv, Ov = [263, 261, 253, 240, 226, 211, 165, 96], [0, 0, 0, -1, -3, -3, -12, -34], [0, 34, 44, 50, 58, 98, 112, 118]

    def voile(u, w):
        a0 = np.radians(np.interp(w, tv, Ov))
        a = a0 + (TAU - 2 * a0) * u
        k = 1 + .075 * pli(a * 10 + .6 * np.sin(a * 3)) * sstep(.15, .6, w)
        x = np.interp(w, tv, Xv) + np.cos(a) * np.interp(w, tv, Rx) * k
        x = np.where((np.cos(a) > 0) & (w < .42), x + 4.5 * np.cos(a) * sstep(0, .12, w), x)
        return x, np.sin(a) * np.interp(w, tv, Ry) * k, np.interp(w, tv, Zv) - (lb3(u) + 14 * np.sin(PI * u)) * sstep(.55, 1, w) ** 2
    q = coque(grille(voile, 60, 110), "peint_voile", None, (0, 0, 225), .8, .9, .2, .12, 0, 64, 26, False, (0, 1, 1, 1), True, angle=30)
    tisse(q, 250, 80, np.array((.040, .135, .270)), np.array((.030, .200, .400)), .50)
    o.append(piece(q, 4, np.clip((208 - getV(q)[:, 2]) / 125, 0, 1) ** 1.3))
    # ---- couronne : cercle de vieil or, cierges morts a flamme bleue
    a = np.linspace(0, TAU, 25)
    cr = lambda t_, z=0: np.array((0.5 + 14.4 * math.cos(t_), 13.6 * math.sin(t_), 257.5 - 1.8 * math.cos(t_) + z))
    o.append(net(tube([cr(x) for x in a], [1.4] * 25, 6, M["vieil_or"]), 30))
    for i, (b, hh) in enumerate(((0, 17), (42, 11), (-40, 13.5), (84, 14), (-86, 8), (130, 9), (-132, 12), (180, 10))):
        c = cr(math.radians(b))
        o.append(tour([(.01, -2), (2.6, -1.5), (3.6, 1.4), (3.1, 2.0), (.01, 1.6)], 9, "vieil_or", c=tuple(c), angle=22))
        o.append(net(tube(np.array([c + (0, 0, 1), c + (0, 0, hh * .5), c + (0, 0, hh)]) + [(0, 0, 0), (.3, .2, 0), (0, -.3, 0)], [2.3, 1.9, 1.6], 7, M["cire"]), 24))
        o.append(net(tube([c + (1.7, .6, hh - 1), c + (2.0, .8, hh - 4.5), c + (2.1, .8, hh - 6)], [.5, .7, .3], 5, M["cire"]), 0))
        o.append(net(tube([c + (0, 0, hh), c + (-.2, 0, hh + 1.6), c + (-.6, 0, hh + 4.0), c + (-1.6, 0, hh + 7.5)], [.5, 1.55, 1.15, .05], 6, M["ame"]), 0))
        p = cr(math.radians(b + 21))
        o.append(net(pointe([p, p + (0, 0, 4), p + (0, 0, 7.5)], 1.2, .06, "vieil_or", 5, 4), 20))
    # ---- bras
    def bras(s, E, W, d, pa, L_, ferme, sag, seed):
        S, E, W = np.array((-1, s * 20, 211.0)), np.array(E, float), np.array(W, float)
        L = [tisse(manche_([S, S * .5 + E * .5, E, E * .45 + W * .55], 7.0, 15.0, sag, "peint_robe", seed), 215, 160 if s > 0 else 172, nuit * 1.3, np.array((.036, .170, .330)), .35)]
        L.append(teint(net(tube(spline([E * .8 + W * .2, W], 6), [3.2, 3.1, 2.8, 2.5, 2.2, 2.0], 8, M["peint_os"]), 30), lambda P, N: mel((.20, .30, .42), (.42, .48, .56), sstep(20, 0, np.linalg.norm(P - W, axis=1)))))
        L.append(net(tube([W - unit(W - E) * 4.4, W - unit(W - E) * 1.2], [3.5, 3.3], 9, M["vieil_or"]), 24))
        for q in griffes_(W, d, pa, -s, L_, 1.5, "peint_os", ferme, .12, 6, seed):
            L.append(teint(q, lambda P, N: mel((.42, .48, .56), spec, sstep(L_ * .35, L_ * .95, np.linalg.norm(P - W, axis=1))), lambda P, N: sstep(L_ * .4, L_, np.linalg.norm(P - W, axis=1)) * .6))
        return S, W, L
    S, W, L = bras(-1, (10, -41, 194), (34, -45, 214), (.72, -.05, .55), (.55, 0, -.75), 21, .85, 34, 2)
    c = W + (12.5, -.5, 8.5)
    for q in cloche_glas(14.5, "vieil_or"):                    # la cloche, un peu balancee
        L.append(place(q, tuple(c + (0, 0, -1)), (6, -11, 20), 1.0))
    L.append(net(tube([c + (0, 0, -1), c + (1.5, 0, -12), c + (3.5, 0, -25)], [1.6, 2.3, 3.5], 7, M["ame2"]), 0))
    r = haillon([c + (-3, 1, -2), c + (-10, 4, -10), c + (-12, 5, -24), c + (-17, 6, -38)], 3.0, "equipe", 41, 12, (0, 1, 0), .4)
    L.append(r)
    for q in L:
        o.append(piece(q, 1, sstep(5, 34, np.linalg.norm(getV(q) - S, axis=1))))
    S, W, L = bras(1, (12, 40, 190), (41, 38, 193), (1, -.18, .10), (.1, 0, -1), 23, .22, 38, 5)
    for q in L:
        o.append(piece(q, 2, sstep(5, 34, np.linalg.norm(getV(q) - S, axis=1))))
    # ---- ceinture d'equipe, longs pans, trousseau de clochettes
    a = np.linspace(0, TAU, 29)
    o.append(ruban(np.stack([13.2 * np.cos(a), 14.6 * np.sin(a), 176 - 2.6 * np.cos(a)], 1), 4.0, "equipe", None, (0, 0, 1), n=32, ep=1.0, bord=.6, dehors=(0, 0, 176)))
    for y, l, sd in ((3.6, 88, 1), (-3.8, 66, 2)):
        o.append(haillon([(14, y, 174), (22, y * 1.5, 174 - l * .3), (32, y * 1.9, 174 - l * .7), (38, y * 2.6, 174 - l)], 5.4, "equipe", 50 + sd, 18, (0, 1, 0), .55))
    for i, (y, z, R) in enumerate(((9.5, 170, 3.6), (12.5, 164, 2.9), (14.0, 171, 2.4))):
        for q in cloche_glas(R, "vieil_or", felure=False):
            o.append(place(q, (13.5 - i * 2.4, y, z), (0, -14, 20 * i)))
        o.append(tuyau([(11, y - .6, 176), (13.5 - i * 2.4, y, z)], .5, "vieil_or", 4))
    log("epaules", (-1, 20, 211))
    finir(o, "SM_C_Dame", 30000, 2048, e=1.034, dz=1, vues=(("jeu", -38, 30), ("face", -12, 6, .42, (6, 0, 222)), ("cote", -90, 4), ("dos", 148, 22)))


# ------------------------------------------------------------------ Gland eveille
def feuille_(c, d, haut, L, w, C0, C1, seed=0, mat="peint_feuille", lobes=3, creux=.25, courbe=.35):
    """Feuille de chene : bords lobes, nervure en creux, retombe vers la pointe."""
    g = np.random.default_rng(seed)
    c, d = np.asarray(c, float), unit(d)
    h = unit(np.asarray(haut, float) - d * (np.asarray(haut, float) @ d))
    s = np.cross(d, h)
    n = lobes * 4 + 3
    t = np.linspace(0, 1, n)
    env = np.interp(t, [0, .10, .45, .75, 1], [.08, .25, .95, .85, .04])
    lob = .72 + .28 * np.cos(t * lobes * TAU + PI)
    V, K = [], []
    for i in range(n):
        p = c + d * L * t[i] * (1 - .12 * t[i]) - h * L * courbe * t[i] ** 2
        for j_, x in enumerate((-1, -.5, 0, .5, 1)):
            W_ = w * env[i] * (lob[i] if abs(x) == 1 else 1) * (1 + g.uniform(-.05, .05))
            V.append(p + s * x * W_ + h * (abs(x) * w * creux * env[i] + (.10 * w * math.cos(i * PI / 1.0) if abs(x) == .5 else 0)) + d * abs(x) * L * .06)
            K.append((t[i], abs(x)))
    F = [(i * 5 + k, i * 5 + k + 1, i * 5 + k + 6, i * 5 + k + 5) for i in range(n - 1) for k in range(4)]
    o = mesh("feuille", V, F, M[mat])
    apply_mod(o, "SOLIDIFY", thickness=.45, offset=0)
    bpy_normales(o)
    K = np.array(K + K)[:len(getV(o))] if len(getV(o)) <= 2 * len(K) else np.zeros((len(getV(o)), 2))
    col = mel(np.asarray(C1), np.asarray(C0), sstep(0, .45, K[:, 1]))
    col = mel(col, np.asarray(C1) * (1.1, .9, .6), sstep(.80, 1.0, K[:, 0]) * .5)
    set_col(o, "peint", np.concatenate([np.clip(col, 0, 1), np.zeros((len(col), 1))], 1).astype(np.float32))
    return net(o, 24)


def gland():
    reset()
    commun()
    PS.GR["degats"] = .45
    V_ = (1, 1, .20)
    peinte("peint_noix", .40, edge=1.3, ao=8, bump=.25, streak=V_, genre=None)
    peinte("peint_ecorce", .88, edge=1.4, ao=7, bump=.6, streak=V_, genre=None)
    peinte("peint_feuille", .62, edge=1.0, ao=5, bump=.15, genre=None)
    lueur("ambre", (1.0, .205, .010), .70)
    mk("champi", (.420, .330, .230), .6, lo=.5, hi=1.4, genre=None)
    noix, noixf, ec, ecf = np.array((.330, .135, .034)), np.array((.120, .040, .014)), np.array((.170, .100, .050)), np.array((.055, .032, .020))
    mousse, vert, vert2 = np.array((.100, .170, .030)), np.array((.075, .210, .028)), np.array((.250, .400, .070))
    o = []
    # ---- la noix
    L = [(ell((0, 0, 37), (16.5, 16.0, 18.5)), 0), (limb([(0, 0, 24), (1, 0, 15.5)], [7.5, 2.4]), 5), (miy(limb([(15.5, 2.0, 43.5), (14.0, 8.0, 46.5), (9.0, 13.0, 46.0)], [1.2, 2.2, 1.0])), 2.0), (miy(ell((13.5, 7.5, 33.5), (3.6, 4.2, 3.2))), 3)]
    L += [("-", miy(ell((16.6, 6.0, 40.4), (4.4, 4.2, 3.6), rot(-12, 0, 0))), 1.2)]
    bouche = [(15.8, -8.0, 30.6), (17.4, -4.2, 29.2), (17.6, -1.0, 28.6), (17.6, 2.0, 29.3), (17.2, 5.2, 28.8), (15.8, 8.2, 31.2)]
    L += [("-", limb(bouche, [.35, 1.1, 1.0, 1.35, 1.0, .3]), .5), ("-", limb([(-14, 6, 48), (-17, 7, 40), (-16.4, 4.5, 33), (-15.6, 6.5, 27)], [.3, 1.0, .8, .1]), .4)]
    v = fonds(L, .55)
    corps = fige(tailler(v.mesh(v.D, M["peint_noix"], 4200, 1), 6.0, .85, 20, 3, lambda P: gs(P, (16, 0, 40), (6, 12, 7)) * .6))
    o.append(teint(corps, lambda P, N: mel(mel(noix, noixf, sstep(27, 15, P[:, 2]) + sstep(-.05, -.4, fbm(P * (1, 1, .2) / 3, 3, 4)) * .5), noix * 1.7, gs(P, (12, 0, 36), (9, 15, 6)) * .45)))
    o.append(net(tube(np.array(bouche) - (1.1, 0, 0), [.2, .8, .7, 1.0, .7, .2], 5, M["noir"]), 0))
    for s in (1, -1):
        n = unit((.88, s * .36, .02))
        c = np.array((14.0, s * 5.9, 40.4))
        o.append(net(H.blob(tuple(c - n * 1.2), (2.6, 4.0, 3.6), "noir", (0, 0, s * 22), 2), 0))
        o += [net(q, 26) for q in cabochon(c + n * .4, 3.5, 3.1, "ambre", None, tuple(n), 1.8, 16)]
        o.append(net(H.blob(tuple(c + n * 1.75 + (.5, -s * 1.0, 0)), (.8, 1.0, 1.9), "noir", (0, 0, s * 8), 2), 0))
    # ---- la cupule : chapeau d'ecailles de travers
    def pose(q):
        return place(place(q, (0, 0, 0), (5, -6, 0)), (-1.0, .8, 47.0))
    cup = tour([(15.6, -1.5), (18.8, -2.2), (20.6, 0), (20.4, 3.4), (18.0, 8.4), (13.5, 12.4), (7.5, 14.8), (3.0, 15.6), (.01, 15.6)], 26, "peint_ecorce", angle=26)
    o.append(pose(teint(cup, lambda P, N: ecf)))
    P, D, N, W_ = [], [], [], []
    prof = np.array([(20.9, -.6), (20.8, 3.0), (18.6, 7.8), (14.4, 11.8), (8.6, 14.6), (4.0, 15.8)])
    sp = spline([(r, 0, z) for r, z in prof], 60)
    g = np.random.default_rng(4)
    for j_ in range(7):
        k = min(59, int(4 + j_ * 8.2))
        r, z = sp[k, 0], sp[k, 2]
        t = unit(sp[max(k - 4, 0)] - sp[min(k + 4, 59)])
        nn = np.array((t[2], 0, -t[0])) * -1
        nn = nn if nn[0] * r + nn[2] * 5 > 0 else -nn
        m = max(6, int(TAU * r / 5.6))
        for i in range(m):
            a = (i + .5 * (j_ % 2)) * TAU / m + g.normal() * .03
            R_ = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
            P.append(R_ @ (r - .3, 0, z)); D.append(R_ @ (t + nn * .20)); N.append(R_ @ nn); W_.append(g.uniform(.9, 1.1))
    P, D, N, W_ = np.array(P), np.array(D), np.array(N), np.array(W_)
    c = mel(ec, mousse, sstep(.05, .3, fbm(P / 8, 3, 7) + .15 * (P[:, 1] > 0) + .10))
    o.append(pose(touffes(P - D * 2.0, D, N, 8.0 * W_, 3.0 * W_, "peint_ecorce", c * .55, c * 1.30, 3, 4, .30)))
    # ---- la pousse et ses deux feuilles
    tige = spline([(0, 0, 14.5), (-.6, .4, 18.0), (.8, .2, 21.5), (.2, -.4, 24.0)], 9)
    o.append(pose(teint(net(tube(tige, [2.8, 2.2, 1.7, 1.4, 1.3, 1.25, 1.2, 1.2, .9], 7, M["peint_feuille"]), 26), lambda P, N: mel(ec, vert2, sstep(15, 20, P[:, 2])))))
    fe = [feuille_((0, .6, 23), (.35, 1, .50), (-.2, -.3, 1), 18, 6.4, vert, vert2, 1, courbe=.30), feuille_((0, -.8, 22.5), (.10, -1, .75), (-.2, .4, 1), 14, 5.2, vert * 1.1, vert2, 2, courbe=.34), feuille_((.4, 0, 23.5), (.2, .1, 1), (1, 0, 0), 6.0, 1.5, vert2 * .9, vert2 * 1.2, 3, lobes=2, courbe=.15)]
    for q in fe:
        o.append(piece(pose(q), 4, .5))
    b = np.linspace(0, TAU, 13)                                 # noeud d'equipe au pied de la pousse, pans sur les ecailles
    o.append(pose(net(tube(np.stack([2.6 * np.cos(b), 2.6 * np.sin(b), 17.6 + 0 * b], 1), [1.25] * 13, 6, M["equipe"]), 30)))
    for (x, y), l, sd in (((.86, -.50), 21, 3), ((.55, .85), 17, 4), ((-.6, .8), 13, 5)):
        q = haillon([(x * 2, y * 2, 18), (x * l * .42, y * l * .42, 18.6), (x * l * .82, y * l * .82, 13.2), (x * l * 1.12, y * l * 1.12, 4.0)], 2.6, "equipe", 60 + sd, 12, (-y, x, 0), .6, .5)
        o.append(pose(q))
    # ---- jambes-racines
    for s in (1, -1):
        A = np.array((0, s * 9.5, 5.6))
        L = [(limb([(0, s * 6.0, 23), (2.5, s * 9.5, 14.5), tuple(A)], [4.0, 3.0, 3.6]), 0)]
        for k, (dx, dy, l) in enumerate(((1, .10, 11), (.75, .75 * s, 9.5), (.6, -.55 * s, 7.5), (-.85, .45 * s, 8.5), (-.5, -.35 * s, 6))):
            e = unit((dx, dy, 0))
            L.append((limb([tuple(A), tuple(A + e * l * .5 + (0, 0, -1.6)), tuple(A + e * l + (0, 0, -4.6 + .4 * (k % 2)))], [2.6, 1.9, .5]), 1.6))
        L.append(("-", box((0, s * 9.5, -10), (40, 40, 10.2)), .3))
        w = fonds(L, .55)
        q = fige(tailler(w.mesh(w.D, M["peint_ecorce"], 1100, 1), 3.4, .7, 20, 5 + s))
        o.append(anim(teint(q, lambda P, N: mel(ec * 1.15, ecf, sstep(.05, -.3, fbm(P * (1, 1, .3) / 3, 3, 5)) + sstep(5, 0, P[:, 2]) * .4)), 1.0 if s > 0 else 0.0, 22))
        p = np.array((3.5, s * 11.5, 15.0))
        o.append(anim(net(teint(tube(spline([p, p + (3, s * 3, 1.5), p + (4, s * 5, 5)], 5), [1.1, .8, .6, .4, .05], 5, M["peint_ecorce"]), ec), 24), 1.0 if s > 0 else 0.0, 22))
    # ---- bras de brindille
    for s, E, W, fl in ((-1, (4, -24, 27), (15, -26, 33), 0), (1, (2, 25, 35), (10, 31, 46), 1)):
        S, E, W = np.array((1, s * 15.5, 35.0)), np.array(E, float), np.array(W, float)
        d = unit(W - E)
        L = [net(tube(spline([S - (0, s * 3, 0), S, E, W], 9), [2.6, 2.4, 2.0, 1.9, 2.3, 1.7, 1.5, 1.6, 1.9], 6, M["peint_ecorce"]), 24)]
        l = unit(np.cross(d, (.3, .2, 1)))
        for k in (-1, 0, 1):
            L.append(net(tube([W - d, W + d * 3.5 + l * k * 2.2, W + d * (7.0 - abs(k)) + l * k * 3.2 + (0, 0, 1.0)], [1.2, .95, .1], 5, M["peint_ecorce"]), 24))
        L.append(net(tube([E, E - d * 3.0 + (0, s * 1.5, 1), E - d * 5.5 + (0, s * 1, 4)], [1.3, .8, .06], 5, M["peint_ecorce"]), 24))
        for q in L:
            teint(q, lambda P, N: mel(ec, ecf, sstep(.1, -.3, fbm(P / 3, 3, 5))))
        if fl:
            L.append(feuille_(E + (0, s * 1, 1.5), (-.5, s * .6, .7), (0, -s, .5), 8, 2.4, vert, vert2, 5, lobes=2))
        for q in L:
            o.append(piece(q, 1 if s < 0 else 2, sstep(2, 13, np.linalg.norm(getV(q) - S, axis=1))))
    # ---- echarpe d'equipe sous la cupule, noeud et pans
    a = np.linspace(0, TAU, 29)
    o.append(ruban(np.stack([17.6 * np.cos(a) - .6, 17.2 * np.sin(a) + .4, 47.2 + 1.7 * np.cos(a) + 1.4 * np.sin(a)], 1), 2.2, "equipe", None, (0, 0, 1), n=32, ep=1.1, bord=.5, dehors=(0, 0, 47)))
    for l, y, sd in ((22, 8, 1), (16, 12, 2)):
        o.append(haillon([(-15, y, 47), (-20, y + 1.5, 42), (-22, y + 1, 47 - l * .7), (-27, y + 3, 47 - l)], 2.5, "equipe", 60 + sd, 10, (0, 1, 0), .6))
    o.append(net(H.blob((-15.6, 9, 47), (2.2, 3.0, 2.4), "equipe", sub=1), 24))
    # champignons sur l'ecorce
    for c, r, l in (((-13, -11, 57), 3.4, 5.0), ((-9, -14.5, 56), 2.3, 3.6), ((-15.5, -7.5, 56.5), 1.8, 3.0)):
        d = unit((-.55, -.55, 1))
        c = np.array(c, float)
        o.append(net(tube([c - d, c + d * l], [r * .30, r * .24], 6, M["champi"]), 24))
        o.append(tour([(.01, .9 * r * .6), (r * .55, r * .42), (r, 0), (r * .9, -r * .22), (.01, r * .05)], 10, "ambre" if r > 3 else "champi", (22, -22, 0), tuple(c + d * l), 24))
    log("epaules", (1, 15.5, 35))
    finir(o, "SM_C_Gland", 15000, 1024, vues=(("jeu", -38, 30), ("face", -8, 6, .62, (0, 0, 42)), ("cote", -90, 6), ("dos", 148, 30)))


# ------------------------------------------------------------------ Lancement
if __name__ == "__main__":
    for what in sys.argv[sys.argv.index("--") + 1:]:
        CUIT[0] = not what.startswith("k_")
        globals()[what[2:] if what.startswith("k_") else what]()
    log("FINI")
