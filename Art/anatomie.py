"""Vrais corps humains : bases libres (CC0) de Blender Studio, remises dans la pose du squelette du jeu, puis transformees champion par champion.

base("homme")  -> sommets, faces, zones et poids du corps d'origine (range dans Saved/Art/base_*.npz)
Chair(o, ...)  -> meme outil que Corps : volumes du tronc, du bras et de la jambe pour ajuster les vetements, et la peau elle-meme
crane(...)     -> tete taillee en plans, deformee par reperes (yeux, nez, bouche, machoire)

Lancer : blender -b --factory-startup -P Art/anatomie.py -- essai_corps_homme essai_corps_femme essai_tete_homme essai_tete_femme
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import openvdb
from mathutils.bvhtree import BVHTree

import visages
from heros3 import *

PACK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "base_blender", "pack", "human-base-meshes-bundle-v1.4.1", "human_base_meshes_bundle.blend")
TRONC, BRAS, AVANT, MAIN, CUISSE, TIBIA, PIED = (1, 18, 19), (20, 21), (11, 12), (9, 10, *range(64, 104)), (23, 24), (15, 16), (13, 14, *range(25, 64))
TETE = (2, 3, 4, 5, 7, 8, 17, 22)


# ------------------------------------------------------------------ Lecture du corps d'origine
def _charge(noms, niveau):
    with bpy.data.libraries.load(PACK, link=False) as (a, b):
        b.objects = [n for n in a.objects if n in noms]
    out = []
    for o in b.objects:
        bpy.context.collection.objects.link(o)
        o.parent, o.location, o.rotation_euler = None, (0, 0, 0), (0, 0, 0)
        for m in o.modifiers:
            if m.type == "MULTIRES":
                m.levels = m.render_levels = min(niveau, m.total_levels)
        bpy.context.view_layer.update()
        e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
        V = np.empty(len(e.vertices) * 3)
        e.vertices.foreach_get("co", V)
        F = np.empty(len(e.loops), np.int32)
        e.loops.foreach_get("vertex_index", F)
        assert len(F) == 4 * len(e.polygons)
        z = np.zeros(len(e.polygons), np.int32)
        if ".sculpt_face_set" in e.attributes:
            e.attributes[".sculpt_face_set"].data.foreach_get("value", z)
        out.append((V.reshape(-1, 3) * 100, F.reshape(-1, 4), z))
        o.to_mesh_clear()
        bpy.data.objects.remove(o)
    return out


def _bords(V, F, z):
    """Centre de chaque frontiere entre deux zones : autant d'articulations toutes trouvees."""
    a = np.zeros((len(V), 110), bool)
    a[F.ravel(), np.repeat(z, 4)] = True
    n = a.sum(1)
    return lambda i, j: V[(n == 2) & a[:, i] & a[:, j]].mean(0), a


def _reperes(V, F, z):
    b, _ = _bords(V, F, z)
    zc = lambda k: V[np.unique(F[z == k])].mean(0)
    R = {}
    coude, poignet, bras = b(12, 21), b(9, 12), zc(21)
    ep = coude + (bras - coude) * 2.0
    R["clav"], R["upper"], R["fore"], R["hand"] = np.array((2.2, ep[1], ep[2] + 3.5)), ep, coude, poignet
    for nom, (s1, s2, s3, s4) in dict(pinky=(64, 65, 66, 67), ring=(68, 69, 70, 71), middle=(72, 73, 74, 75), index=(76, 77, 78, 79)).items():
        q0, q1, q2, q3 = b(9, s1), b(s1, s2), b(s2, s3), b(s3, s4)
        R[nom + "1"], R[nom + "2"], R[nom + "3"], R[nom + "4"] = q0 + unit(q0 - q1) * 1.7, q1, q2, q3 + unit(q3 - q2) * .5
    q0, q1, q2, q3 = b(9, 80), b(80, 81), b(81, 82), b(82, 83)
    R["thumb1"], R["thumb2"], R["thumb3"], R["thumb4"] = poignet * .55 + q0 * .45 + (0, -.4, 0), q1, q2, q3
    c, g, p, t = b(18, 24), b(15, 24), b(14, 15), b(14, 25)
    R["thigh"], R["shin"], R["foot"], R["toes"], R["toes_"] = c + (c - g) * .20, g, p + (0, -.6, 1.4), t, t + (.6, -5, -.4)
    n = b(1, 17)
    R["pelvis"], R["spine"], R["chest"], R["neck"], R["head"] = np.array((0, c[1] + .6, c[2] + 8)), np.array((0, .6, b(1, 19)[2] - 3)), np.array((0, .8, b(1, 19)[2] + 11)), np.array((0, 1.0, n[2] + 1.5)), np.array((0, 0, n[2] + 9.5))
    R["head_"] = R["head"] + (0, 0, 16)
    R["oeil"] = (zc(2) + 0) * (1, 1, 1)
    return R


CHAINE = [("pelvis", "spine", None), ("spine", "chest", "pelvis"), ("chest", "neck", "spine"), ("neck", "head", "chest"), ("head", "head_", "neck"), ("clav", "upper", "chest"), ("upper", "fore", "clav"), ("fore", "mi", "upper"), ("mi", "hand", "fore"), ("hand", "middle1", "mi"),
          *[(d + str(i), d + str(i + 1), d + str(i - 1) if i > 1 else "hand") for d in ("thumb", "index", "middle", "ring", "pinky") for i in (1, 2, 3)],
          ("thigh", "shin", "pelvis"), ("shin", "foot", "thigh"), ("foot", "toes", "shin"), ("toes", "toes_", "foot")]
MILIEU = ("pelvis", "spine", "chest", "neck", "head")


def base(sexe, niveau=1):
    """Corps d'origine avec ses poids, calcule une fois puis relu."""
    f = os.path.join(OUT, "base_%s.npz" % sexe)
    if os.path.exists(f):
        d = np.load(f)
        R = {k[2:]: d[k] for k in d.files if k.startswith("R_")}
        return d["V"], d["F"], d["z"], d["W"], list(d["os"]), R
    (V, F, z), = _charge(["GEO-body_%s_realistic" % ("male" if sexe == "homme" else "female")], niveau)
    R = _reperes(V, F, z)
    R["mi"] = (R["fore"] + R["hand"]) / 2
    o = mesh("corps", V, F)
    ar = bpy.data.armatures.new("os")
    a = bpy.data.objects.new("os", ar)
    bpy.context.collection.objects.link(a)
    only(a)
    bpy.ops.object.mode_set(mode="EDIT")
    noms = []
    for s, t in ((1, ".l"), (-1, ".r")):
        for h, q, _ in CHAINE:
            c = h in MILIEU
            if c and s < 0:
                continue
            e = ar.edit_bones.new(h if c else h + t)
            e.head, e.tail = R[h] * (s, 1, 1), R[q] * (s, 1, 1)
            noms.append(e.name)
    bpy.ops.object.mode_set(mode="OBJECT")
    only(o)
    a.select_set(True)
    bpy.context.view_layer.objects.active = a
    bpy.ops.object.parent_set(type="ARMATURE_AUTO")
    W = np.zeros((len(V), len(noms)), np.float32)
    idx = {g.index: noms.index(g.name) for g in o.vertex_groups if g.name in noms}
    for v in o.data.vertices:
        for g in v.groups:
            if g.group in idx:
                W[v.index, idx[g.group]] = g.weight
    vide = W.sum(1) < 1e-4
    log("corps", sexe, len(V), "sommets sans poids", int(vide.sum()))
    W[vide, noms.index("head")] = 1
    W /= W.sum(1, keepdims=True)
    bpy.data.objects.remove(o)
    bpy.data.objects.remove(a)
    np.savez(f, V=V, F=F, z=z, W=W, os=np.array(noms), **{"R_" + k: v for k, v in R.items()})
    return V, F, z, W, noms, R


# ------------------------------------------------------------------ Mise en pose sur le squelette du jeu
def _tourne(a, b):
    """Plus petite rotation qui amene a sur b."""
    a, b = unit(a), unit(b)
    v, c = np.cross(a, b), float(a @ b)
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + K + K @ K / (1 + c + 1e-9)


def _angle(ax, u, v):
    u, v = u - ax * (u @ ax), v - ax * (v @ ax)
    return math.atan2(np.cross(u, v) @ ax, u @ v)


def _autour(ax, a):
    K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]])
    return np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K


def prise(P, s=-1):
    """Points du repere de l'arme (axe Z = manche) -> monde, main s."""
    b = "hand_l" if s > 0 else "hand_r"
    P = np.atleast_2d(np.asarray(P, float)) * (1, -1, 1) + np.array([9.0 * s, -3.0 * s, 0])
    u, w = H.Q[b][:3], H.Q[b][3]
    t = 2 * np.cross(u, P)
    return (P + w * t + np.cross(u, t) + H.J[b] * (1, -1, 1)) * (1, -1, 1)


def _poing(T):
    """Doigts de la main droite refermes sur le manche (reperes ramenes cote gauche)."""
    T = dict(T)
    for d, z, q in (("index", 2.85, 1.0), ("middle", .85, 1.05), ("ring", -1.25, 1.0), ("pinky", -3.2, .88)):
        for i, (x, y) in enumerate(((-.2, 3.35), (-3.9, 2.5), (-3.7, -1.5), (-.7, -3.0))):
            T[d + str(i + 1)] = prise((x * q, y * q + .2 * (1 - q), z))[0] * (-1, 1, 1)
    for i, p in enumerate(((6.0, 1.7, 2.4), (3.9, -1.3, 4.0), (.8, -3.2, 3.9), (-1.9, -3.7, 2.9))):
        T["thumb%d" % (i + 1)] = prise(p)[0] * (-1, 1, 1)
    return T


def pose(sexe, muscle=None, tete=1.04, poing=False):
    """Corps deforme jusqu'aux os du jeu. muscle = {os: epaisseur}. poing : main droite fermee sur l'arme."""
    V, F, z, W, noms, R = base(sexe)
    g = {"pelvis": 1.04, "spine": 1.04, "chest": 1.06, "neck": 1.06, "clav": 1.06, "upper": 1.08, "fore": 1.08, "mi": 1.08, "hand": 1.10, "thigh": 1.05, "shin": 1.06, "foot": 1.05, "toes": 1.05, "head": tete}
    g.update(muscle or {})
    T = {k: np.array(j(n, 1), float) for k, n in dict(upper="upperarm", fore="lowerarm", hand="hand", thigh="thigh", shin="calf", foot="foot", toes="ball").items()}
    for d in ("thumb", "index", "middle", "ring", "pinky"):
        for i in (1, 2, 3):
            T[d + str(i)] = np.array(j("%s_0%d" % (d, i), 1), float)
        T[d + "4"] = T[d + "3"] + unit(T[d + "3"] - T[d + "2"]) * 2.4
    T["mi"] = (T["fore"] + T["hand"]) / 2
    T["toes_"] = T["toes"] + (.4, -5.5, 0)
    J_ = lambda n: np.array(j(n), float)
    e0 = np.array(E0) + (0, -5.0, 0)
    T["pelvis"], T["neck"] = J_("pelvis") * (0, 1, 1), J_("neck_01") * (0, 1, 1)
    f = lambda k: (R[k][2] - R["pelvis"][2]) / (R["neck"][2] - R["pelvis"][2])
    for k in ("spine", "chest"):
        T[k] = T["pelvis"] + (T["neck"] - T["pelvis"]) * f(k) + (0, R[k][1] - R["pelvis"][1] - (R["neck"][1] - R["pelvis"][1]) * f(k), 0)
    oe = R["oeil"] * (0, 1, 1)
    T["head"] = e0 + (R["head"] - oe) * tete                                     # les yeux tombent juste sur le repere du jeu
    T["head_"] = e0 + (R["head_"] - oe) * tete
    T["clav"] = T["upper"] + (R["clav"] - R["upper"]) * 1.04
    def os_(T):
        rot_, M_ = {}, {}
        for h, q, p in CHAINE:
            ds, dt = R[q] - R[h], T[q] - T[h]
            P = rot_[p] if p else np.eye(3)
            if h == "hand":                                                          # la paume suit les jointures
                u, w = R["pinky1"] - R["index1"], T["pinky1"] - T["index1"]
                A = _tourne(P @ ds, dt) @ P
                t = _angle(unit(dt), A @ u, w)
                rot_[h] = _autour(unit(dt), t) @ A
                ax = unit(T["hand"] - T["mi"])
                tw = _angle(ax, P @ u, rot_[h] @ u)
                for k, q_ in (("fore", .22), ("mi", .68)):
                    rot_[k] = _autour(ax, tw * q_) @ rot_[k]
            else:
                rot_[h] = _tourne(P @ ds, dt) @ P
            if h in ("head",):
                rot_[h] = np.eye(3)
        for h, q, p in CHAINE:
            ds, dt = R[q] - R[h], T[q] - T[h]
            k = g.get(h, g["hand"] if h[-1].isdigit() else 1.05)
            d = unit(ds)
            S = np.eye(3) * k + (np.linalg.norm(dt) / np.linalg.norm(ds) - k) * np.outer(d, d)
            if h == "head":
                S = np.eye(3) * tete
            M_[h] = (rot_[h] @ S, T[h], R[h])
        return M_
    ML = os_(T)
    MR = os_(_poing(T)) if poing else ML
    P = np.zeros_like(V)
    mir_ = np.array((-1, 1, 1.0))
    for i, n in enumerate(noms):
        w = W[:, i]
        k = w > 1e-5
        A, t, r = (MR if n.endswith(".r") else ML)[n.split(".")[0]]
        X = V[k]
        Y = ((X * mir_ - r) @ A.T + t) * mir_ if n.endswith(".r") else (X - r) @ A.T + t
        P[k] += Y * w[k, None]
    return P, F, z


def niveau(P, F, lo, n, h, bande=9.0):
    """Champ de distance signe d'un maillage ferme sur une grille."""
    Q = np.asarray(F)
    g = openvdb.FloatGrid.createLevelSetFromPolygons((np.asarray(P, float) - lo).astype(np.float64), **({"quads": Q.astype(np.uint32)} if Q.shape[1] == 4 else {"triangles": Q.astype(np.uint32)}), transform=openvdb.createLinearTransform(h), halfWidth=bande / h)
    A = np.full(tuple(int(i) for i in n), 99., np.float32)
    g.copyToArray(A, ijk=(0, 0, 0))
    return A


class Chair(Corps):
    """Corps vrai. Les volumes T, A, L servent a ajuster les vetements ; peau(...) donne la chair visible."""
    def __init__(s, o, sexe="homme", muscle=None, poing=True):
        s.o, s.fem, s.sexe = o, sexe == "femme", sexe
        s.a, s.b, s.c, s.h, s.g, s.p, s.e = (np.array(j(n, 1), float) for n in ("upperarm", "lowerarm", "hand", "thigh", "calf", "foot", "ball"))
        s.P, s.F, s.z = pose(sexe, muscle, poing=poing)
        s.vt, s.vb, s.vj = Vol((-29, -26, 76), (29, 23, 163), .42), Vol((7, -35, 84), (63, 17, 154), .45), Vol((-1.6, -27, -.6), (30, 16, 104), .42)
        s.T, s.A, s.L = (niveau(s.P, s.F, v.lo, v.n, v.h) for v in (s.vt, s.vb, s.vj))
        # Tronc sans les bras, bras sans le tronc : on separe par une gaine autour du bras
        d = unit(s.b - s.a)
        s.T = smax(s.T, -s.vt.full(mir(limb([s.a + d * 5.0, s.b, s.c], [8.0, 8.0, 8.0], 3))), 1.0).astype(np.float32)
        s.A = smax(s.A, s.vb.full(limb([s.a - d * 1.0, s.b, s.c, s.c + unit(s.c - s.b) * 22], [9.8, 9.6, 9.0, 11.0], 4)), .6).astype(np.float32)
        log("chair", sexe)

    def peau(s, zones, garde=None, mat="chair", teint=(.6, .37, .25), nom="peau"):
        """Extrait la chair des zones voulues ; garde(P) = vrai pour les sommets a conserver."""
        k = np.isin(s.z, zones)
        if garde is not None:
            k &= garde(s.P[s.F].mean(1))
        F = s.F[k]
        u, inv = np.unique(F, return_inverse=True)
        o = mesh(nom, s.P[u], inv.reshape(-1, 4), M[mat])
        set_col(o, "peint", np.tile((*teint, 1), (len(u), 1)).astype(np.float32))
        return net(o, 0)


# ------------------------------------------------------------------ Tete taillee en plans
def _rbf(A, B_, X):
    """Deformation lisse qui amene les reperes A sur B_."""
    n = len(A)
    K = np.linalg.norm(A[:, None] - A[None], axis=2)
    Q = np.concatenate([np.ones((n, 1)), A], 1)
    S = np.zeros((n + 4, n + 4))
    S[:n, :n], S[:n, n:], S[n:, :n] = K, Q, Q.T
    S[np.arange(n), np.arange(n)] += 1e-3
    w = np.linalg.solve(S, np.concatenate([B_ - A, np.zeros((4, 3))]))
    out = [x + np.linalg.norm(x[:, None] - A[None], axis=2) @ w[:n] + np.concatenate([np.ones((len(x), 1)), x], 1) @ w[n:] for x in np.array_split(X, len(X) // 8000 + 1)]
    return np.concatenate(out)


ECH = 1.08
CEN = np.array((0, -4.6, 2.02))                 # milieu des yeux de la tete d'origine (cornee)
REP = dict(coin_int=(1.53, -4.7, 1.67), coin_ext=(4.36, -3.5, 2.16), nez=(0, -7.9, -1.34), base_nez=(0, -5.85, -2.25), aile=(1.38, -5.6, -2.0), racine=(0, -5.98, 2.43), arcade=(3.4, -5.6, 4.0), tempe=(6.6, -1.0, 4.5), pommette=(5.7, -3.2, -.2), front=(0, -5.3, 7.5),
           bouche=(2.62, -5.2, -4.44), levre=(0, -6.3, -4.3), menton=(0, -5.6, -7.9), menton2=(1.9, -5.0, -7.6), angle=(5.9, 1.4, -5.2), joue=(4.9, -2.6, -3.6), oreille=(7.2, 3.0, .6), haut=(0, 3.5, 13.6), nuque=(0, 12.8, 4.0), cote=(7.0, 4.5, 7.5))


def origine():
    f = os.path.join(OUT, "base_tete.npz")
    if not os.path.exists(f):
        (V, F, _), = _charge(["Head - Planar"], 4)
        np.savez(f, V=V, F=F)
    d = np.load(f)
    return d["V"], d["F"]


# Dessin des yeux et de la bouche releve sur la sculpture (cm, repere du milieu des yeux)
PAUP = [(1.99, .02), (2.26, .37), (2.68, .64), (3.16, .77), (3.74, .73), (4.27, .50), (4.68, .0)]
PAUB = [(1.99, -.10), (2.26, -.45), (2.79, -.69), (3.43, -.73), (4.06, -.66), (4.54, -.34), (4.68, -.05)]
PLI = [(1.72, .15), (2.05, .84), (2.58, 1.18), (3.20, 1.36), (3.96, 1.28), (4.62, .86)]
LEVH = [(0, -6.56), (.60, -6.14), (2.10, -6.68), (2.84, -6.96)]
LEVM = [(0, -7.18), (.66, -6.86), (1.05, -6.94), (2.84, -7.02)]
LEVB = [(0, -7.80), (1.40, -7.86), (2.24, -7.42), (2.84, -7.06)]


def peau4(nom, img=None, masque=None, rough=.55, ombre=(.52, .27, .25), doux=.83):
    """Peau peinte : le dessin du visage suit la sculpture, meme quand la tete est deformee (attribut "vis")."""
    k = Nodes(nom)
    c = k.n("Attribute", attribute_name="peint").outputs["Color"]
    c = k.mix(1.0, c, k.mix(k.ramp(k.noise(.35, 3), .32, .68), (.94, .92, .92), (1.05, 1.05, 1.04)), "MULTIPLY")
    lueur, dx = 0.0, doux
    if img is not None:
        v = k.n("SeparateXYZ")
        k.l(k.n("Attribute", attribute_name="vis").outputs["Vector"], v.inputs[0])
        cb = k.n("CombineXYZ")
        k.l(k.math("DIVIDE", k.math("ADD", v.outputs[0], 9), 18), cb.inputs[0])
        k.l(k.math("DIVIDE", k.math("ADD", v.outputs[1], 13.5), 26), cb.inputs[1])
        im, im2 = k.n("TexImage", image=img, extension="CLIP"), k.n("TexImage", image=masque, extension="CLIP")
        k.l(cb.outputs[0], im.inputs[0])
        k.l(cb.outputs[0], im2.inputs[0])
        s2 = k.n("SeparateColor")
        k.l(im2.outputs[0], s2.inputs[0])
        c = k.mix(k.math("MULTIPLY", im.outputs[1], v.outputs[2]), c, im.outputs[0])
        oe = k.math("GREATER_THAN", k.math("MULTIPLY", s2.outputs[0], v.outputs[2]), .5)
        lueur = k.math("MULTIPLY", s2.outputs[1], v.outputs[2])
        dx = k.math("ADD", doux, k.math("MULTIPLY", oe, 1.0))
    a = k.n("AmbientOcclusion", samples=16)
    a.inputs["Distance"].default_value = 2.6
    occ = k.ramp(a.outputs["AO"], .10, .90, 0, 1, False)
    bs, em, out = k.n("BsdfPrincipled"), k.n("Emission"), k.n("OutputMaterial")
    bp = k.n("Bump")
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = .02, 1.0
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
    for s, q in zip(ca.inputs, (0.0, lueur, dx)):
        k.val(s, q)
    for s, q in zip(ce.inputs, (0.0, k.ramp(a2.outputs["AO"], 0, .7), 0.0)):
        k.val(s, q)
    PASS[k.m.name] = {"tree": k.t, "out": out, "bsdf": bs.outputs[0], "em": em, "C": c, "M": cm.outputs[0], "A": ca.outputs[0], "E": ce.outputs[0], "_bs": bs, **peintre.outils(k, bp.outputs[0], (1, 1, .7))}
    k.m.diffuse_color = (.6, .37, .25, 1)
    return k.m


def dessine_visage(teint, iris=(.30, .16, .05), sourcil=(.05, .03, .025), levres=(.36, .15, .12), fard=None, barbe=0.0, poil=None, brillant=0, iris_g=None, fronce=.25, trait_=1.0, cils=False, marques=(), sourcils=None, epais=1.0, taches=0, regard=(0.0, 0.0)):
    """Peint le visage a plat : yeux, cils, sourcils, levres, barbe, marques. brillant = +1 / -1 / 2 : oeil qui luit (gauche, droit, les deux)."""
    t = visages.Toile()
    sk = np.asarray(teint, float)
    X, Z = np.abs(t.X), t.Z
    noir = np.array((.012, .007, .012))
    # Couleurs de peau : front clair, pommettes et nez chauds, bas du visage froid
    t.pose(sk * (1.14, 1.10, 1.06), t.tache(0, 5.6, 4.6, 3.2, sym=False) * .5)
    t.pose(sk * (1.12, .64, .58), (t.tache(4.4, -2.6, 1.9, 1.2, -.3) * .50 + t.tache(0, -3.4, 1.3, .9, sym=False) * .55))
    t.pose(sk * (.74, .66, .74), t.tache(3.6, -7.6, 2.6, 2.6) * .40)
    t.pose(sk * (.60, .42, .44), t.tache(2.0, .9, 1.2, 1.3) * .55 + t.tache(3.3, -1.25, 1.5, .42) * .40)
    t.pose(sk * (.40, .22, .22), t.tache(.62, -4.26, .42, .20, -.2, 3) * .95)
    if fard is not None:
        t.pose(fard, np.clip(t.entre([(a, b + .30) for a, b in PLI], PAUP, 5.2) * (X > 1.7), 0, 1) * .75 + t.tache(5.1, .35, 1.0, .5, .5) * .6)
        t.pose(fard, t.trait([(a, b - .22) for a, b in PAUB[2:]] + [(5.1, .25)], [.05, .16, .20, .16, .04], flou_=.18) * .55)
    # Yeux
    E = t.entre(PAUP, PAUB, 4.68) * (X > 1.98)
    t.pose((.68, .63, .61), E)
    t.pose((.36, .28, .32), E * sstep(-.05, .62, Z - .12) * .9)
    t.pose((.50, .24, .22), E * np.clip(t.tache(2.05, -.08, .34, .4) + t.tache(4.66, -.02, .28, .3), 0, 1) * .75)
    G = np.zeros_like(t.A)
    for s in (1, -1):
        ir = np.asarray(iris_g if (iris_g is not None and s > 0) else iris, float)
        lu = brillant == 2 or brillant == s
        dx, dz = t.X - s * 3.26 - regard[0], Z - .06 - regard[1]
        r, a = np.hypot(dx, dz), np.arctan2(dz, dx)
        q = np.clip((.67 - r) / t.px / 1.6 + .5, 0, 1) * E
        fib = 1 + .22 * np.sin(a * 13 + 2 * np.sin(a * 4)) * sstep(.25, .5, r)
        val = (.55 + 1.25 * sstep(.35, -.55, dz))[..., None] * fib[..., None]
        col = ir * val * (1 - .80 * sstep(.52, .66, r))[..., None]
        if lu:
            col = np.asarray(ir) * (1.0 + .9 * sstep(.6, .1, r))[..., None]
        k = np.where(q > 0, q, 0)
        t.C = t.C * (1 - k[..., None]) + col * k[..., None]
        p = np.clip((.27 - r) / t.px / 1.6 + .5, 0, 1) * E
        t.pose(noir if not lu else np.minimum(ir * 2.2 + .25, 1), p)
        if lu:
            G = np.maximum(G, q)
    t.pose(noir * 2, E * sstep(.42, .66, Z + .10 * np.abs(X - 3.2)) * .55)                       # ombre portee de la paupiere
    for s in (1, -1):
        c = 1 - np.clip((np.hypot(t.X - s * 3.26 + .24, (Z - .30) * 1.1) - .15) / t.px / 1.6 + .5, 0, 1)
        t.pose((1, 1, 1), c * E)
        c = 1 - np.clip((np.hypot(t.X - s * 3.26 - .26, Z + .26) - .08) / t.px / 1.6 + .5, 0, 1)
        t.pose((.9, .92, 1), c * E * .8)
    K = [(a, b + .05) for a, b in PAUP]
    w = np.array([.03, .10, .14, .155, .16, .15, .10]) * trait_
    t.pose(noir, t.trait(K + ([(5.05, .18), (5.55, .62)] if cils else [(4.98, -.14)]), np.append(w, [.12, .01] if cils else [.02])))
    t.pose(noir, t.trait([(a, b - .02) for a, b in PAUB[1:]], [.012, .03, .045, .055, .07, .06]) * .85)
    t.pose(sk * (.26, .13, .15), t.trait(PLI, [.02, .06, .075, .07, .06, .02]) * .85)
    if cils:
        for i in range(6):
            a = 3.4 + i * .24
            b = float(np.interp(a, *zip(*PAUB)))
            t.trace([(a, b), (a + .10 + .03 * i, b - .22)], [.03, .006], noir, .75)
    # Sourcils : une masse franche puis des poils
    br = sourcils or [(1.05, 1.95 - fronce * 1.6), (2.4, 2.42 - fronce * .5), (4.1, 2.95), (5.35, 2.72), (6.15, 2.0)]
    be = np.array([.20, .34, .32, .20, .03]) * epais
    sc = np.asarray(sourcil, float)
    t.pose(sc, t.trait(br, be * .92) * .93)
    B_ = spline([(a, 0, b) for a, b in br], 60)
    g = np.random.default_rng(3)
    for i in range(1, 57, 2):
        a, r = B_[i], float(np.interp(i / 59, np.linspace(0, 1, 5), be))
        T_ = unit(B_[min(i + 2, 59)] - B_[max(i - 2, 0)])
        for e in (-.8, -.1, .6):
            m = np.array((a[0] - T_[2] * e * r, a[2] + T_[0] * e * r))
            up = .8 * (1 - i / 59) ** 1.4 - e * .3
            d = np.array((T_[0] - T_[2] * up, T_[2] + T_[0] * up)) * g.uniform(.45, .75)
            t.trace([tuple(m - d * .4), tuple(m + d * .6)], [.045, .008], sc * g.uniform(.5, 2.6), .9)
    # Bouche
    lv = np.asarray(levres, float)
    t.pose(lv * .72, t.entre(LEVH, LEVM, 2.84) * .85)
    t.pose(lv * 1.15, t.entre(LEVM, LEVB, 2.84) * .85)
    t.pose(np.minimum(lv * 1.8 + .06, 1), t.tache(.62, -7.36, .5, .13, dur=3) * .6)
    t.pose(lv * (.16, .12, .16), t.trait([(-2.95, -7.06), (-1.05, -6.94), (-.60, -6.88), (0, -7.18), (.60, -6.88), (1.05, -6.94), (2.95, -7.06)], [.02, .06, .075, .09, .075, .06, .02], False))
    t.pose(sk * (.45, .30, .32), t.trait([(-1.0, -8.10), (0, -8.18), (1.0, -8.10)], [.02, .11, .02], False, flou_=.08) * .6)
    # Barbe : masse, puis meches fines
    if barbe:
        pc = np.asarray(poil if poil is not None else sourcil, float)
        bord = np.interp(X, [0, 1.9, 2.7, 3.3, 4.6, 5.7, 6.3, 7.4], [-8.25, -8.1, -7.2, -5.9, -5.0, -3.0, .5, 1.6])
        J_ = np.maximum(sstep(.10, -.30, Z - bord - .14 * np.sin(t.X * 9)), sstep(.10, -.10, np.abs(Z + 5.35 + .10 * X ** 2 + .22 * X) - .42 + .05 * X) * (X < 3.3) * sstep(.02, .22, X))
        J_ *= 1 - t.entre(LEVH, LEVB, 2.84, .10)
        J_ = np.maximum(J_, t.tache(0, -8.5, .75, .55, sym=False, dur=4))
        t.pose(pc * 1.0, J_ * barbe * .80)
        g = np.random.default_rng(5)
        for a, b in zip(g.uniform(-7, 7, 2600), g.uniform(-12, 1.4, 2600)):
            q = J_[int(np.clip((b + 13.5) / t.px, 0, t.hh - 1)), int(np.clip((a + 9) / t.px, 0, t.w - 1))]
            if q > .4:
                l = g.uniform(.25, .60)
                t.trace([(a, b), (a * 1.03 + g.normal(0, .05), b - l)], [.040, .008], pc * g.choice((.35, .8, 2.2, 3.6)), .85 * q * min(1, barbe * 1.2), False)
    if taches:
        g = np.random.default_rng(7)
        for _ in range(taches):
            a, b = g.normal(0, 3.0), -2.2 + g.normal(0, 1.0)
            if abs(a) < 5.6:
                t.trace([(a, b), (a + .02, b)], [g.uniform(.04, .10)] * 2, sk * (.58, .34, .26), g.uniform(.45, .85), False, .04)
    for K, W, col, al, sy, *lu in marques:
        q = t.trait(K, W, sy) * al
        t.pose(col, q)
        if lu:
            G = np.maximum(G, q * lu[0])
    vis = t.image("visage")
    t.C, t.A = np.stack([E, G, 0 * E], 2).astype(np.float32), np.ones_like(t.A)
    return vis, t.image("visage_m")


def origine_vis():
    V, F = origine()
    X = (V - CEN) * ECH
    N = np.zeros_like(X)
    n = np.cross(X[F[:, 2]] - X[F[:, 0]], X[F[:, 3]] - X[F[:, 1]])
    for i in range(4):
        for a in range(3):
            N[:, a] += np.bincount(F[:, i], n[:, a], len(X))
    N = unit(N)
    if (N * (X - X.mean(0))).sum() < 0:
        N = -N
    return X, F, np.stack([X[:, 0], X[:, 2], sstep(.12, -.10, N[:, 1]) * sstep(2.6, 1.2, X[:, 1])], 1)


def deforme(formes):
    X, F, W = origine_vis()
    a, b = [], []
    for k, p in REP.items():
        p = (np.array(p) - CEN) * ECH
        d = np.array((formes or {}).get(k, (0, 0, 0)), float)
        for s in ((1, -1) if p[0] else (1,)):
            a.append(p * (s, 1, 1)), b.append((p + d) * (s, 1, 1))
    return _rbf(np.array(a), np.array(b), X) if formes else X, F, W


def tete4(k, teint, formes=None, triangles=15000, echelle=1.0, pointu=0.0, retouche=None, oreilles=(.55, .62, .56), **dessin):
    """Tete complete posee sur le cou du corps k. pointu = longueur des oreilles d'elfe. Renvoie (volume, pieces)."""
    Y, F, W = deforme(formes)
    if pointu:                                                                    # oreille etiree vers l'arriere et le haut
        q = sstep(7.0, 7.9, np.abs(Y[:, 0])) * (Y[:, 1] > 1.5) * sstep(-1.0, 1.6, Y[:, 2])
        Y = Y + (np.stack([np.sign(Y[:, 0]) * oreilles[0], 0 * q + oreilles[1], 0 * q + oreilles[2]], 1) * (pointu * q ** 1.7)[:, None])
    if retouche:
        Y = retouche(Y)
    P = Y * echelle + np.array(E0) + (0, -6.1, 0)
    v = Vol(E0 + (-15, -15, -23), E0 + (15, 17, 16), .22)
    v.D = niveau(P, F, v.lo, v.n, v.h, 6.0)
    Q = P.copy()                                                                  # crane sans oreilles, pour la coiffure
    r = Q - E0
    o_ = (np.abs(r[:, 0]) > 6.7) & (r[:, 2] < 4.6) & (r[:, 1] > -5)
    Q[o_, 0] = np.sign(r[o_, 0]) * 6.7
    if pointu:                                                                    # oreilles longues : hors de la coiffure
        Q[:, 0] = np.clip(Q[:, 0], -8.0, 8.0)
    v.nu = niveau(Q, F, v.lo, v.n, v.h, 6.0)
    M["peau"] = peau4("peau", *dessine_visage(teint, **dessin))
    if "chair" not in M or M["chair"].name.startswith("chair_") is False:
        M["chair"] = peau4("chair")
    o = mesh("tete", P, F, M["peau"])
    c = np.tile(np.asarray(teint, np.float32), (len(P), 1))
    r = P - E0
    a = (sstep(7.0, 8.4, np.abs(r[:, 0])) * .6)[:, None]
    c = c * (1 - a) + np.asarray(teint, np.float32) * (1.10, .58, .52) * a
    set_col(o, "peint", np.concatenate([np.clip(c, 0, 1), np.ones((len(c), 1))], 1).astype(np.float32))
    at = o.data.attributes.new("vis", "FLOAT_VECTOR", "POINT")
    at.data.foreach_set("vector", W.astype(np.float32).ravel())
    apply_mod(o, "DECIMATE", ratio=min(1, triangles / (2 * len(F))))
    T = [tag(net(o, 24), "head")]
    # Cou du corps, glisse sous la machoire
    coupe = lambda p: E0[2] - 11.6 + (p[:, 1] - E0[1] + 4) * .50
    X = k.P.copy()
    d = v.at(v.D, X)
    h_ = X[:, 2] - coupe(X)
    pousse = (h_ > -1.0) & (d > -.5) & (d < 5)
    gr = np.stack([v.at(v.D, X + e) - v.at(v.D, X - e) for e in np.eye(3) * .4], 1)
    X[pousse] -= (unit(gr) * ((d + .5) * sstep(-1.0, 1.2, h_))[:, None])[pousse]
    P0, k.P = k.P, X
    T.append(tag(k.peau(TRONC + TETE, lambda p: (p[:, 2] < coupe(p) + 2.6) & (p[:, 2] > 146) & (np.abs(p[:, 0]) < 13), teint=teint, nom="cou"), "auto"))
    k.P = P0
    log("tete4")
    return v, T


# ------------------------------------------------------------------ Essais
def _argile(nom, P, F, vues, cible, haut):
    s = bpy.context.scene
    s.render.engine = "BLENDER_WORKBENCH"
    sh = s.display.shading
    sh.light, sh.color_type, sh.show_cavity, sh.cavity_type = "STUDIO", "OBJECT", True, "BOTH"
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
    bpy.context.collection.objects.link(cam)
    s.camera, cam.data.type, cam.data.ortho_scale, cam.data.clip_end = cam, "ORTHO", haut, 5000
    s.render.resolution_x, s.render.resolution_y = 700, 960
    from mathutils import Vector
    for n, az, el in vues:
        a, e = math.radians(az), math.radians(el)
        d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
        cam.location, cam.rotation_euler = Vector(cible) + d * 800, d.to_track_quat("Z", "Y").to_euler()
        s.render.filepath = os.path.join(OUT, "preview", "A_%s_%s.png" % (nom, n))
        bpy.ops.render.render(write_still=True)


def essai_corps(sexe):
    reset()
    rig("Manny" if sexe == "homme" else "Quinn")
    P, F, z = pose(sexe)
    o = mesh("corps", P, F)
    o.color = (.75, .68, .62, 1)
    for n in ("clavicle", "upperarm", "lowerarm", "hand", "thigh", "calf", "foot", "ball", "index_01", "index_02", "index_03", "pinky_01", "pinky_02", "thumb_01", "thumb_02", "thumb_03"):
        for s in (1, -1):
            b = H.blob(j(n, s), (1.0, 1.0, 1.0) if "_0" not in n else (.45,) * 3, None, sub=2)
            b.color = (1, .1, .05, 1)
            b.show_in_front = True
    _argile(sexe, P, F, (("f", -90, 0), ("q", -40, 5), ("d", 90, 0), ("m", -160, 10)), (0, -4, 92), 196)
    s = bpy.context.scene
    s.camera.data.ortho_scale = 40
    from mathutils import Vector
    for n, az in (("main1", -60), ("main2", 10)):
        a = math.radians(az)
        d = Vector((math.cos(a), math.sin(a), .1)).normalized()
        s.camera.location, s.camera.rotation_euler = Vector((48, -18, 104)) + d * 800, d.to_track_quat("Z", "Y").to_euler()
        s.render.filepath = os.path.join(OUT, "preview", "A_%s_%s.png" % (sexe, n))
        bpy.ops.render.render(write_still=True)


def essai_tete(sexe):
    reset()
    rig("Manny" if sexe == "homme" else "Quinn")
    mats3()
    o = []
    k = Chair(o, sexe)
    v, T = tete4(k, (.60, .37, .25), barbe=.8, fronce=.35)
    k.tronc(k.peau(MAIN + AVANT))
    s = bpy.context.scene
    for n, a, e in (("f", -90, 2), ("q", -50, 5), ("p", 0, 4)):
        lumieres("A_tete_%s_%s" % (sexe, n), tuple(E0 + (0, 0, -3.0)), 88, a, e, (620, 700), 32)
    lumieres("A_poing_" + sexe, tuple(prise((0, 0, 0))[0]), 80, -120, 10, (620, 700), 32)


if __name__ == "__main__":
    for what in sys.argv[sys.argv.index("--") + 1:]:
        k, s = what.rsplit("_", 1)
        globals()[k](s)
    log("FINI")
