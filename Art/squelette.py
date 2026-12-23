"""Squelettes des creatures : outils communs (lecture des modeles du jeu, os, poids, cinematique inverse, clips, apercus, export).

Les modeles et leurs peintures ne changent pas : on relit Saved/Art/SM_xxx.mesh, on lui calcule des os et des poids, puis des animations.
Repere de travail (Blender) : x vers l'avant, y vers la GAUCHE, z vers le haut, centimetres du jeu.

  blender -b --factory-startup -P Art/betes.py -- mesures C_Lynx Wolf     vues quadrillees (10 cm, trait fort tous les 50)
  blender -b --factory-startup -P Art/betes.py -- lynx                    os, poids, clips -> SK_C_Lynx.rig + planche d'apercu
"""
import math
import os
import struct
import sys

import bpy
import numpy as np

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
ART = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Saved", "Art")
PREVIEW = os.path.join(ART, "preview")
PI, TAU = math.pi, 2 * math.pi
IPS = 30


def log(*a):
    print("[BETES]", *a, flush=True)


# ------------------------------------------------------------------ Modeles du jeu
class Modele:
    def __init__(s, nom):
        with open(os.path.join(ART, "SM_%s.mesh" % nom), "rb") as f:
            b = f.read()
        s.nom = nom
        nv, nt = struct.unpack("<II", b[:8])
        o = 8

        def rd(n, k, t="<f4"):
            nonlocal o
            a = np.frombuffer(b, t, n * k, o).reshape(n, k).copy()
            o += n * k * 4
            return a
        s.P, s.N, s.U, s.C, s.T = rd(nv, 3), rd(nv, 3), rd(nv, 2), rd(nv, 4), rd(nt, 3, "<i4")
        s.P = s.P.astype(float)
        s.P[:, 1] *= -1                                         # retour au repere de Blender
        s.N[:, 1] *= -1
        s.tex = nom

    def patte(s):
        """-1, 0 ou 1 : les deux groupes de pattes de l'ancienne marche."""
        return np.where(s.C[:, 0] > .9, 1, np.where(s.C[:, 0] < .1, -1, 0))

    def piece(s):
        return np.round(s.C[:, 2] * 8).astype(int)

    def soude(s, tol=.02):
        """Sommets confondus (coutures de texture) -> indice commun, et composantes du maillage soude."""
        k = np.round(s.P / tol).astype(np.int64)
        _, inv = np.unique(k, axis=0, return_inverse=True)
        inv = inv.ravel()
        n = inv.max() + 1
        par = np.arange(n)

        def rac(a):
            while par[a] != a:
                par[a] = par[par[a]]
                a = par[a]
            return a
        T = inv[s.T]
        for a, b, c in T:
            a, b, c = rac(a), rac(b), rac(c)
            m = min(a, b, c)
            par[a] = par[b] = par[c] = m
        R = np.array([rac(i) for i in range(n)])
        _, comp = np.unique(R, return_inverse=True)
        return inv, comp.ravel()[inv]


def ajoute(M, autre):
    """Colle un autre modele (deja place) : (P, N, U, C, T)."""
    n = len(M.P)
    P, N, U, C, T = autre
    M.P, M.N, M.U, M.C, M.T = (np.concatenate(q) for q in ((M.P, P), (M.N, N), (M.U, U), (M.C, C), (M.T, T + n)))
    return np.arange(n, len(M.P))


# ------------------------------------------------------------------ Matrices et quaternions (w, x, y, z)
def unit(v):
    v = np.asarray(v, float)
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def rx(a):
    c, s = math.cos(a), math.sin(a)
    return np.array(((1, 0, 0), (0, c, -s), (0, s, c)))


def ry(a):
    c, s = math.cos(a), math.sin(a)
    return np.array(((c, 0, s), (0, 1, 0), (-s, 0, c)))


def rz(a):
    c, s = math.cos(a), math.sin(a)
    return np.array(((c, -s, 0), (s, c, 0), (0, 0, 1)))


def eul(p=0, y=0, r=0):
    """Degres. p : tangage (positif, le nez descend), y : lacet (positif, vers la gauche), r : roulis (positif, vers la droite)."""
    return rz(math.radians(y)) @ ry(math.radians(p)) @ rx(math.radians(r))


def tourne(a, b):
    """Plus petite rotation qui mene la direction a sur b."""
    a, b = unit(a), unit(b)
    v, c = np.cross(a, b), float(a @ b)
    if c < -.99999:
        o = unit(np.cross(a, (0, 1, 0) if abs(a[1]) < .9 else (1, 0, 0)))
        return 2 * np.outer(o, o) - np.eye(3)
    K = np.array(((0, -v[2], v[1]), (v[2], 0, -v[0]), (-v[1], v[0], 0)))
    return np.eye(3) + K + K @ K / (1 + c)


def quat(R):
    t = np.trace(R)
    if t > 0:
        s = math.sqrt(t + 1) * 2
        q = (s / 4, (R[2, 1] - R[1, 2]) / s, (R[0, 2] - R[2, 0]) / s, (R[1, 0] - R[0, 1]) / s)
    else:
        i = int(np.argmax(np.diag(R)))
        j, k = (i + 1) % 3, (i + 2) % 3
        s = math.sqrt(max(1e-12, 1 + R[i, i] - R[j, j] - R[k, k])) * 2
        q = [0, 0, 0, 0]
        q[0], q[1 + i], q[1 + j], q[1 + k] = (R[k, j] - R[j, k]) / s, s / 4, (R[j, i] + R[i, j]) / s, (R[k, i] + R[i, k]) / s
    return unit(np.array(q))


# ------------------------------------------------------------------ Squelette
class Os:
    """Tous les reperes au repos sont paralleles au monde : une rotation locale se lit directement (tangage, lacet, roulis)."""

    def __init__(s):
        s.nom, s.par, s.tete, s.bout, s.ray, s.cote, s.grp = [], [], [], [], [], [], []

    def __call__(s, nom, parent, tete, bout, ray=8.0, grp=None):
        """ray : rayon de chair. grp : groupe de sommets qui peut suivre cet os (None : le corps)."""
        s.nom.append(nom)
        s.par.append(s.nom.index(parent) if parent else -1)
        s.tete.append(np.array(tete, float))
        s.bout.append(np.array(bout, float))
        s.ray.append(ray)
        s.grp.append(grp)
        return nom

    def i(s, nom):
        return s.nom.index(nom)

    def pair(s, nom, parent, tete, bout, ray=8.0, grp=None):
        """Os gauche (_G, y positif) et son reflet droit (_D)."""
        for c, k in (("_G", 1), ("_D", -1)):
            m = np.array((1, k, 1))
            s(nom + c, parent + c if parent + c in s.nom else parent, np.array(tete, float) * m, np.array(bout, float) * m, ray, grp + c if grp else None)


class Pose:
    """Pose d'un squelette : rotations et decalages dans le repere du parent, puis cinematique inverse dans le repere du modele."""

    def __init__(s, O):
        s.O = O
        n = len(O.nom)
        s.L = [np.eye(3) for _ in range(n)]
        s.D = np.zeros((n, 3))
        s.E = np.ones(n)
        s._m = None

    def r(s, nom, p=0, y=0, r=0):
        i = s.O.i(nom)
        s.L[i] = s.L[i] @ eul(p, y, r)
        s._m = None
        return s

    def d(s, nom, x=0, y=0, z=0):
        s.D[s.O.i(nom)] += (x, y, z)
        s._m = None
        return s

    def monde(s):
        if s._m is None:
            O, W = s.O, []
            for i, p in enumerate(O.par):
                if p < 0:
                    W.append((s.L[i], O.tete[i] + s.D[i]))
                else:
                    R, T = W[p]
                    W.append((R @ s.L[i], T + R @ (O.tete[i] - O.tete[p] + s.D[i])))
            s._m = W
        return s._m

    def point(s, nom, q=None):
        """Ou se trouve maintenant un point lie a l'os (par defaut son bout)."""
        i = s.O.i(nom)
        R, T = s.monde()[i]
        return T + R @ ((s.O.bout[i] if q is None else np.asarray(q, float)) - s.O.tete[i])

    def _oriente(s, i, R):
        p = s.O.par[i]
        s.L[i] = (s.monde()[p][0].T @ R) if p >= 0 else R
        s._m = None

    def ik2(s, a, b, but, vers, bout=None, souple=.995):
        """Deux os : le bout de b (ou `bout`, point au repos) rejoint `but`, le coude tourne vers la direction `vers`."""
        O = s.O
        ia, ib = O.i(a), O.i(b)
        A0, B0, C0 = O.tete[ia], O.tete[ib], (O.bout[ib] if bout is None else np.asarray(bout, float))
        l1, l2 = np.linalg.norm(B0 - A0), np.linalg.norm(C0 - B0)
        A = s.monde()[ia][1]
        v = np.asarray(but, float) - A
        d = float(np.clip(np.linalg.norm(v), abs(l1 - l2) + .5, (l1 + l2) * souple))
        u = unit(v)
        w = np.asarray(vers, float)
        w = unit(w - u * (w @ u))
        c = np.clip((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1)
        K = A + u * l1 * c + w * l1 * math.sqrt(1 - c * c)
        F = A + u * d
        # repere complet (axe + plan du coude) : pas de torsion parasite
        w0 = B0 - A0 - unit(C0 - A0) * ((B0 - A0) @ unit(C0 - A0))
        n0 = unit(np.cross(unit(C0 - A0), w0)) if np.linalg.norm(w0) > .3 else unit(np.cross(unit(C0 - A0), vers))
        n1 = unit(np.cross(u, w))

        def rep(d0, d1):
            X0, X1 = unit(d0), unit(d1)
            Y0, Y1 = unit(n0 - X0 * (n0 @ X0)), unit(n1 - X1 * (n1 @ X1))
            return np.stack([X1, Y1, np.cross(X1, Y1)], 1) @ np.stack([X0, Y0, np.cross(X0, Y0)], 1).T
        s._oriente(ia, rep(B0 - A0, K - A))
        s._oriente(ib, rep(C0 - B0, F - K))
        return F

    def plat(s, nom, p=0, y=0, r=0):
        """Oriente un os dans le repere du modele (pied a plat, tete droite...)."""
        s._oriente(s.O.i(nom), eul(p, y, r))
        return s

    def mele(s, nom, k, p=0, y=0, r=0):
        """Rapproche l'orientation de l'os de celle demandee dans le repere du modele (k de 0 a 1)."""
        i = s.O.i(nom)
        R0, R1 = s.monde()[i][0], eul(p, y, r)
        s._oriente(i, interp(quat(R0), quat(R1), k))
        return s


def interp(a, b, k):
    if a @ b < 0:
        b = -b
    w, x, y, z = unit(a * (1 - k) + b * k)
    return np.array(((1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)), (2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)), (2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y))))


# ------------------------------------------------------------------ Poids
def dist_seg(P, a, b):
    ab = b - a
    t = np.clip(((P - a) @ ab) / max(float(ab @ ab), 1e-6), 0, 1)
    return np.linalg.norm(P - a - t[:, None] * ab, axis=1)


def poids(M, O, groupe, net=2.6, lisse=6, rigides=True, petit=220, colle=None, blocs=False, souple=None):
    """groupe : pour chaque sommet, nom du groupe d'os permis ("" : le corps). Renvoie (n, nb os).
    blocs : chaque morceau (pierre, plaque de metal) suit un seul os.
    rigides : cuirasses, crocs, touffes, sangles... chaque petite piece suit d'un bloc la chair ou elle est plantee."""
    n, m = len(M.P), len(O.nom)
    inv, comp = M.soude()
    nu = inv.max() + 1
    P = np.zeros((nu, 3))
    P[inv] = M.P
    g = np.empty(nu, object)
    g[inv] = groupe
    cu = np.zeros(nu, int)
    cu[inv] = comp
    W = np.zeros((nu, m))
    for i in range(m):
        k = np.isin(g.astype(str), (O.grp[i] or "").split("|"))
        if k.any():
            d = np.maximum(dist_seg(P[k], O.tete[i], O.bout[i]) / O.ray[i], .05)
            W[k, i] = d ** (-2 * net)
    W /= np.maximum(W.sum(1, keepdims=True), 1e-30)
    if blocs:
        ordre = np.argsort(cu, kind="stable")
        for ii in np.split(ordre, np.cumsum(np.bincount(cu))[:-1]):
            if len(ii):
                b = int(np.argmax(W[ii].mean(0)))
                W[ii] = 0
                W[ii, b] = 1
        return W[inv]
    # voisinage : quelques passes de lissage, sans melanger deux groupes
    T = inv[M.T]
    E = np.unique(np.sort(np.concatenate([T[:, (0, 1)], T[:, (1, 2)], T[:, (0, 2)]]), 1), axis=0)
    E = E[(E[:, 0] != E[:, 1])]
    deg = np.bincount(E.ravel(), minlength=nu).astype(float)
    for _ in range(lisse):
        S = np.zeros_like(W)
        np.add.at(S, E[:, 0], W[E[:, 1]])
        np.add.at(S, E[:, 1], W[E[:, 0]])
        W = np.where(deg[:, None] > 0, W * .5 + S / np.maximum(deg, 1)[:, None] * .5, W)
    if rigides:
        from mathutils.kdtree import KDTree
        nb = np.bincount(cu)
        gros = nb[cu] > petit
        if colle is not None:
            q = np.zeros(nu, bool)
            q[inv] = colle
            gros &= ~q
        if souple is not None:                                   # tissus et chairs : jamais d'un bloc
            q = np.zeros(nu, bool)
            q[inv] = souple
            gros |= q
        arbres = {}
        for x in set(g[gros]):
            ii = np.where(gros & (g == x))[0]
            K = KDTree(len(ii))
            for a in ii:
                K.insert(P[a], int(a))
            K.balance()
            arbres[x] = K
        ordre = np.argsort(cu, kind="stable")
        bornes = np.concatenate([[0], np.cumsum(nb)])
        for c in range(len(nb)):
            ii = ordre[bornes[c]:bornes[c + 1]]
            if not len(ii) or gros[ii[0]] or g[ii[0]] not in arbres:
                if len(ii) and not gros[ii[0]]:
                    W[ii] = W[ii].mean(0)
                continue
            K = arbres[g[ii[0]]]
            D = [K.find(P[a]) for a in ii]
            o = np.argsort([d[2] for d in D])[:max(3, len(ii) // 5)]
            W[ii] = np.mean([W[D[k][1]] for k in o], 0)
    # quatre os au plus par sommet
    o = np.argsort(-W, 1)[:, :4]
    V = np.zeros_like(W)
    np.put_along_axis(V, o, np.take_along_axis(W, o, 1), 1)
    V[V < .02] = 0
    V /= V.sum(1, keepdims=True)
    return V[inv]


# ------------------------------------------------------------------ Clips
class Clip:
    def __init__(s, nom, duree, f, boucle=True, vitesse=0.0):
        """f(pose, u, t) avec u de 0 a 1. vitesse : cm/s parcourus par la marche (le jeu cale le pas dessus)."""
        s.nom, s.f, s.boucle, s.vitesse = nom, f, boucle, vitesse
        s.n = max(2, int(round(duree * IPS)))                   # nombre d'intervalles
        s.duree = s.n / IPS


def cuis(O, c):
    """Cles locales : quaternions (image, os, 4) et positions (image, os, 3)."""
    Q, D = [], []
    for k in range(c.n + 1):
        u = k / c.n
        p = Pose(O)
        c.f(p, (u % 1.0) if c.boucle else u, u * c.duree)
        q = np.array([quat(R) for R in p.L])
        if Q:
            q[(q * Q[-1]).sum(1) < 0] *= -1
        Q.append(q)
        D.append(np.array([(O.tete[i] - (O.tete[a] if a >= 0 else 0)) + p.D[i] for i, a in enumerate(O.par)]))
    return np.array(Q), np.array(D)


def pose_a(O, c, u):
    p = Pose(O)
    c.f(p, (u % 1.0) if c.boucle else u, u * c.duree)
    return p


def deforme(M, O, W, p):
    X = np.zeros_like(M.P)
    Y = np.zeros((len(M.P), 3))
    for i, (R, T) in enumerate(p.monde()):
        k = W[:, i] > 0
        if k.any():
            X[k] += W[k, i, None] * ((M.P[k] - O.tete[i]) @ R.T + T)
            Y[k] += W[k, i, None] * (M.N[k] @ R.T)
    return X, unit(Y)


# ------------------------------------------------------------------ Export (relu par Scripts/rig_import.py)
def exporte(nom, M, O, W, clips):
    """Fichier maison, repere d'Unreal (y vers la droite) : modele, os, poids, cles."""
    S = np.array((1, -1, 1))

    def ch(t):
        b = t.encode()
        return struct.pack("<I", len(b)) + b
    with open(os.path.join(ART, "SK_%s.rig" % nom), "wb") as f:
        f.write(struct.pack("<IIII", len(M.P), len(M.T), len(O.nom), len(clips)) + ch(M.tex) + ch(getattr(M, "tex2", "")))
        for a, t in ((M.P * S, "<f4"), (M.N * S, "<f4"), (M.U, "<f4"), (M.C, "<f4"), (M.T, "<i4"), (getattr(M, "mat", np.zeros(len(M.T))), "<i4")):
            f.write(np.ascontiguousarray(a).astype(t).tobytes())
        for n, p, t in zip(O.nom, O.par, O.tete):
            f.write(ch(n) + struct.pack("<i3f", p, *(t * S)))
        o = np.argsort(-W, 1)[:, :4]
        f.write(o.astype("<i4").tobytes() + np.take_along_axis(W, o, 1).astype("<f4").tobytes())
        for c in clips:
            Q, D = cuis(O, c)
            Q = Q * (1, -1, 1, -1)                              # miroir en y : (w, x, y, z) -> (w, -x, y, -z)
            f.write(ch(c.nom) + struct.pack("<IIff", len(Q), int(c.boucle), IPS, c.vitesse))
            f.write(Q[..., (1, 2, 3, 0)].astype("<f4").tobytes() + (D * S).astype("<f4").tobytes())
    log("export", nom, len(M.P), "sommets", len(O.nom), "os", " ".join("%s %.2fs" % (c.nom, c.duree) for c in clips))


# ------------------------------------------------------------------ Apercus
def scene(px=(480, 400)):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "BLENDER_WORKBENCH"
    sh = s.display.shading
    sh.light, sh.color_type, sh.show_shadows, sh.shadow_intensity, sh.show_cavity = "STUDIO", "TEXTURE", False, .4, True
    sh.background_type, sh.background_color = "VIEWPORT", (.10, .11, .14)
    s.view_settings.view_transform = "Standard"
    s.view_settings.exposure = 1.0
    s.render.resolution_x, s.render.resolution_y = px
    s.render.image_settings.file_format = "PNG"
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
    s.collection.objects.link(cam)
    s.camera, cam.data.clip_end = cam, 9000
    return s, cam


def objet(M):
    me = bpy.data.meshes.new(M.nom)
    me.from_pydata(M.P.tolist(), [], M.T.tolist())
    uv = me.uv_layers.new(name="UV")
    U = M.U.copy()
    U[:, 1] = 1 - U[:, 1]
    uv.data.foreach_set("uv", U[M.T.ravel()].astype(np.float32).ravel())
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    m = bpy.data.materials.new("m")
    m.use_nodes = True
    i = m.node_tree.nodes.new("ShaderNodeTexImage")
    i.image = bpy.data.images.load(os.path.join(ART, "T_%s_C.png" % M.tex))
    i.image.alpha_mode = "NONE"                                 # alpha : part d'equipe, pas une transparence
    m.node_tree.nodes.active = i
    me.materials.append(m)
    o = bpy.data.objects.new(M.nom, me)
    bpy.context.collection.objects.link(o)
    return o


def pose_objet(o, P):
    o.data.vertices.foreach_set("co", P.astype(np.float32).ravel())
    o.data.update()


def vise(cam, c, az, el, larg, ortho=True):
    from mathutils import Vector
    a, e = math.radians(az), math.radians(el)
    d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = larg
    cam.location = Vector([float(x) for x in c]) + d * 2000
    cam.rotation_euler = d.to_track_quat("Z", "Y").to_euler()


def rend(chemin):
    bpy.context.scene.render.filepath = chemin
    bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(chemin)
    im.colorspace_settings.name = "Non-Color"
    w, h = im.size
    A = np.empty(w * h * 4, np.float32)
    im.pixels.foreach_get(A)
    bpy.data.images.remove(im)
    os.remove(chemin)
    return A.reshape(h, w, 4)[:, :, :3].copy()                  # rang 0 : en bas


def ecris(nom, A):
    h, w = A.shape[:2]
    im = bpy.data.images.new("x", w, h)
    im.colorspace_settings.name = "Non-Color"
    im.pixels.foreach_set(np.concatenate([A, np.ones((h, w, 1), np.float32)], 2).astype(np.float32).ravel())
    im.filepath_raw, im.file_format = os.path.join(PREVIEW, nom + ".png"), "PNG"
    im.save()
    bpy.data.images.remove(im)


def mesures(nom, M=None):
    """Cote, face et dessus, quadrilles."""
    M = M or Modele(nom)
    px = 760
    s, cam = scene((px, px))
    objet(M)
    lo, hi = M.P.min(0), M.P.max(0)
    c = (lo + hi) / 2
    L = float((hi - lo).max()) * 1.08
    R = []
    for az, el, ax in ((-90, 0, (0, 2, 1, 1)), (0, 0, (1, 2, 1, 1)), (-90, 90, (0, 1, 1, 1))):
        vise(cam, c, az, el, L)
        A = rend(os.path.join(PREVIEW, "_m%d.png" % os.getpid()))
        u, v = ax[0], ax[1]
        for k in range(int(-400 / 10), int(400 / 10)):
            q = k * 10
            f = .75 if k % 5 == 0 else .16
            col = np.array((1, .35, .25)) if k == 0 else np.array((.5, .9, 1))
            x, y = int((q - c[u]) / L * px + px / 2), int((q - c[v]) / L * px + px / 2)
            if 0 <= x < px:
                A[:, x] = A[:, x] * (1 - f) + col * f
            if 0 <= y < px:
                A[y] = A[y] * (1 - f) + col * f
        R.append(A)
    ecris("M_" + nom, np.concatenate(R, 1))
    log("mesures", nom, lo.round(1).tolist(), hi.round(1).tolist())


def os_dessine(A, O, p, cam_c, az, el, larg, col=(1, .9, .1)):
    """Trace les os par-dessus une image (vue orthographique)."""
    h, w = A.shape[:2]
    a, e = math.radians(az), math.radians(el)
    X = np.array((-math.sin(a), math.cos(a), 0))
    Y = np.array((-math.cos(a) * math.sin(e), -math.sin(a) * math.sin(e), math.cos(e)))
    for i, n in enumerate(O.nom):
        a_, b_ = p.monde()[i][1], p.point(n)
        for t in np.linspace(0, 1, 60):
            q = a_ * (1 - t) + b_ * t - cam_c
            x, y = int(q @ X / larg * max(w, h) + w / 2), int(q @ Y / larg * max(w, h) + h / 2)
            r = 2 if t < .06 else 1
            A[max(0, y - r):max(0, y + r), max(0, x - r):max(0, x + r)] = col if t > .06 else (1, .2, .2)


def planche(nom, M, O, W, clips, vues=((-62, 14),), n=8, px=(330, 300), os_=False, marge=1.25, cadre=None):
    """Une ligne par clip et par vue, n images regulieres."""
    s, cam = scene(px)
    o = objet(M)
    lo, hi = M.P.min(0), M.P.max(0)
    c = (lo + hi) / 2 if cadre is None else np.array(cadre[0], float)
    L = (float(np.linalg.norm((hi - lo)[[0, 2]])) * marge) if cadre is None else cadre[1]
    R = []
    # sol : damier discret pour juger l'appui des pattes
    g = bpy.data.meshes.new("sol")
    q = 300
    g.from_pydata([(-q, -q, 0), (q, -q, 0), (q, q, 0), (-q, q, 0)], [], [(0, 1, 2, 3)])
    g.materials.append(bpy.data.materials.new("sol"))
    bpy.context.collection.objects.link(bpy.data.objects.new("sol", g))
    for k in clips:
        for az, el in vues:
            L_ = []
            for i in range(n):
                p = pose_a(O, k, i / n if k.boucle else i / (n - 1))
                pose_objet(o, deforme(M, O, W, p)[0])
                vise(cam, c, az, el, L)
                A = rend(os.path.join(PREVIEW, "_p%d.png" % os.getpid()))
                if os_:
                    os_dessine(A, O, p, c, az, el, L)
                L_.append(A)
            R.append(np.concatenate(L_, 1))
    ecris("A_" + nom, np.concatenate(R[::-1], 0))
    log("planche", nom, [k.nom for k in clips])
