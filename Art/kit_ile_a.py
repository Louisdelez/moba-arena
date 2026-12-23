"""Kit de l'Ile Recousue, lot A : objets du jeu (coffres, largage, etal, source, ressort), coutures geantes, autel de la Tisseuse,
Noctaine (theatres, toits de zinc) et Hautegarde (forteresse claire et bleu petrole).

Lancer : pool.ps1 -Max 1 'kit_ile_a:coffrec'      (coffrec essai : apercu rapide sans cuisson)
Repere : pivot au sol au milieu de la base, pieces longues sur Y, face vers +X, pied enterre de 40.
Deux modeles par piece : le detaille (couleur, normales, usure) est projete sur un leger, seul exporte. Chaque morceau dit comment il s'allege :
  peau  : pris dans une peau commune, tendue puis reduite (murs, rochers, coffres)
  fin   : reduit a part (pieds, lattes, lanternes)      lo    : maillage leger fait a la main (cables, vitres)
  img   : visible seulement dans la texture (tuiles, rivets, feuilles)      masse : volume simple pour la peau seulement
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import openvdb

import histoires as H
import kit_cratere as KC
import kit_val as KV
from kit_cratere import YY, ZZ, bride, briques, cheminee, comble, cote, ecailles, engrenage, fenetre, pan, porte, rivets
from kit_pont import aiguille, boudin, enveloppe, face_x, noeud
from kit_val import *

XX = np.array((1.0, 0, 0))


# ================================================================== Matieres
def mats():
    KC.mats()
    Q = U.M
    pi = dict(edge=1.3, cavity=.95, ao=18, bump=.5, bump_scale=.2)
    # La Tisseuse : soie, os, argent
    Q["soie"] = paint("soie_fil", (.185, .150, .115), (.400, .345, .265), (.660, .595, .470), .06, .55, tint=.8, edge=1.0, cavity=.95, ao=9, bump=.35, bump_scale=.6, genre=None)
    Q["soiev"] = paint("soie_vive", (.20, .30, .62), (.46, .62, .95), (.88, .96, 1.0), .05, .4, tint=.8, emis=.62, edge=.8, cavity=.5, ao=8, cool=0, genre=None)
    Q["os"] = paint("os_clair", (.150, .118, .084), (.400, .340, .255), (.70, .635, .510), .035, .62, tint=.6, edge=1.2, cavity=.95, ao=16, bump=.4, bump_scale=.3)
    Q["argent"] = paint("argent", (.150, .160, .190), (.430, .455, .505), (.84, .87, .92), .05, .36, .60, tint=.5, edge=1.3, cavity=.95, ao=12, bump=.25, bump_scale=.4)
    Q["filor"] = paint("fil_or_vif", (.70, .30, .03), (1.0, .62, .13), (1.0, .90, .48), .05, .35, tint=.6, emis=.85, edge=.5, cavity=.3, ao=5, cool=0, genre=None)
    # Etoffes, cuirs, terre
    Q["cuir"] = paint("cuir_malle", (.052, .024, .014), (.158, .078, .042), (.310, .178, .100), .05, .68, tint=.6, edge=1.4, cavity=.95, ao=12, bump=.45, bump_scale=.45)
    Q["cuirs"] = paint("cuir_sombre", (.022, .013, .011), (.066, .038, .028), (.150, .094, .066), .05, .7, tint=.6, edge=1.4, cavity=.95, ao=10, bump=.45, bump_scale=.45)
    Q["velours"] = paint("tissu_velours", (.022, .004, .016), (.074, .012, .044), (.185, .044, .105), .04, .85, tint=.6, edge=.9, cavity=.95, ao=16, bump=.3, bump_scale=.5)
    Q["papier"] = paint("tissu_papier", (.26, .20, .13), (.50, .42, .30), (.74, .66, .52), .06, .85, tint=.7, edge=.8, cavity=.9, ao=8, bump=.3, bump_scale=.6, genre=None)
    Q["petro"] = paint("tissu_petrole", (.010, .040, .052), (.034, .118, .142), (.100, .245, .275), .035, .9, tint=.9, edge=.8, cavity=.95, ao=16, bump=.45, bump_scale=.45, genre=None)
    Q["vin"] = paint("tissu_vin", (.050, .012, .020), (.158, .040, .054), (.305, .105, .110), .035, .9, tint=.9, edge=.8, cavity=.95, ao=16, bump=.45, bump_scale=.45, genre=None)
    Q["chene"] = paint("bois_chene", (.044, .026, .016), (.146, .090, .054), (.300, .208, .134), .05, .85, tint=.8, streak=(1, 1, .14), edge=1.3, ao=12, bump=.6, bump_scale=.4)
    Q["boisc"] = paint("bois_cintre", (.040, .025, .018), (.125, .082, .055), (.260, .185, .130), .05, .82, tint=.8, edge=1.3, cavity=.95, ao=12, bump=.5, bump_scale=.4)
    Q["terre"] = paint("pierre_terre", (.030, .022, .018), (.088, .066, .052), (.180, .142, .112), .05, .95, tint=.7, edge=.8, cavity=.95, ao=16, bump=.6, bump_scale=.4)
    Q["eauv"] = paint("eau_source", (.02, .26, .30), (.06, .60, .62), (.62, 1.0, .94), .035, .2, tint=1.3, emis=.70, edge=.6, cavity=.3, ao=6, cool=0, genre=None)
    # Les deux rochers recousus
    Q["rocf"] = paint("pierre_roche_froide", (.040, .044, .060), (.118, .124, .150), (.262, .262, .278), .03, .86, tint=.8, moss=.10, **pi)
    Q["rocc"] = paint("pierre_roche_chaude", (.062, .046, .038), (.180, .138, .112), (.345, .284, .232), .03, .86, tint=.8, moss=.10, **pi)
    # Noctaine
    Q["zinc"] = paint("metal_zinc", (.070, .084, .104), (.190, .218, .252), (.390, .425, .460), .04, .48, .45, tint=.7, edge=1.2, cavity=.95, ao=14, bump=.3, bump_scale=.4)
    Q["noct"] = paint("pierre_noctaine", (.112, .092, .074), (.292, .250, .200), (.490, .440, .362), .028, .86, tint=.7, **pi)
    Q["nocts"] = paint("pierre_noctaine_sombre", (.056, .046, .042), (.158, .134, .114), (.300, .264, .222), .03, .88, tint=.7, **pi)
    Q["devant"] = paint("bois_devanture", (.012, .034, .034), (.040, .100, .096), (.110, .210, .195), .05, .6, tint=.6, edge=1.4, cavity=.95, ao=12, bump=.4, bump_scale=.4)
    Q["prune"] = paint("bois_prune", (.034, .014, .026), (.104, .044, .070), (.215, .110, .150), .05, .6, tint=.6, edge=1.4, cavity=.95, ao=12, bump=.4, bump_scale=.4)
    Q["zincs"] = paint("metal_zinc_noirci", (.040, .046, .060), (.115, .128, .155), (.255, .275, .310), .04, .52, .45, tint=.7, edge=1.2, cavity=.95, ao=14, bump=.3, bump_scale=.4)
    Q["vitren"] = paint("vitre_nuit", (.012, .018, .032), (.034, .052, .082), (.115, .155, .215), .03, .22, tint=1.2, edge=.4, cavity=.7, ao=10, bump=.1, cool=0, genre=None)
    Q["gaz"] = paint("lampe_gaz", (.62, .32, .06), (1.0, .68, .24), (1.0, .93, .64), .045, .35, emis=.95, edge=.2, cavity=.2, ao=4, cool=0, genre=None)
    # Hautegarde
    Q["haute"] = paint("pierre_haute", (.120, .124, .130), (.310, .312, .306), (.530, .522, .490), .028, .84, tint=.7, moss=.05, **pi)
    Q["hautes"] = paint("pierre_haute_sombre", (.056, .062, .074), (.158, .168, .184), (.315, .322, .328), .03, .86, tint=.7, moss=.14, **pi)
    Q["petrole"] = paint("pierre_petrole", (.010, .034, .046), (.030, .096, .120), (.096, .215, .245), .05, .6, tint=.9, edge=1.4, cavity=.95, ao=10, bump=.5, bump_scale=.4)
    synchro()


def debut():
    reset()
    mats()


# ================================================================== Modele leger et cuisson
def mode(L, m):
    for q in L if isinstance(L, (list, tuple)) else [L]:
        if q:
            q["m"] = m
    return L


def tris(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)


def triangles(o):
    o.data.calc_loop_triangles()
    T = np.empty(len(o.data.loop_triangles) * 3, np.int32)
    o.data.loop_triangles.foreach_get("vertices", T)
    return T.reshape(-1, 3)


def fusion(obs, nom="source"):
    """Un seul maillage nu, sans toucher aux originaux."""
    V, F, n = [], [], 0
    for q in obs:
        P = getV(q)
        V.append(P)
        F.append(triangles(q) + n)
        n += len(P)
    return mesh(nom, np.concatenate(V), np.concatenate(F))


def inonde(libre, R):
    """Dehors : tout ce qui se rejoint depuis R par des cases libres."""
    R, B = R & libre, []
    for ax in range(3):
        i = np.arange(libre.shape[ax], dtype=np.int16).reshape([-1 if k == ax else 1 for k in range(3)])
        for s in (1, -1):
            q = np.flip(libre, ax) if s < 0 else libre
            B.append((ax, s, i, np.maximum.accumulate(np.where(q, np.int16(-1), i), axis=ax)))
    c0 = -1
    for _ in range(60):
        for ax, s, i, b in B:
            q = np.flip(R, ax) if s < 0 else R
            r = np.maximum.accumulate(np.where(q, i, np.int16(-1)), axis=ax) > b
            R = R | ((np.flip(r, ax) if s < 0 else r) & libre)
        c = int(R.sum())
        if c == c0:
            break
        c0 = c
    return R


def tendre(src, cible, h, sol, serre=1.0, miettes=90):
    """Peau fermee autour des volumes (joints bouches, interieurs supprimes), recollee sur la surface puis reduite a la cible."""
    V = getV(src)
    g = openvdb.FloatGrid.createLevelSetFromPolygons(V.astype(np.float32), triangles=triangles(src).astype(np.uint32), transform=openvdb.createLinearTransform(voxelSize=h), halfWidth=3.0)
    lo = np.floor(V.min(0) / h).astype(int) - 5
    n = np.ceil(V.max(0) / h).astype(int) + 6 - lo
    A = np.zeros(tuple(n), np.float32)
    g.copyToArray(A, ijk=tuple(int(q) for q in lo))
    A, t = np.abs(A), .92 * h * serre
    libre = A > t
    libre[:, :, :max(0, int(math.ceil(sol / h)) - lo[2])] = False
    R = np.zeros_like(libre)
    R[0], R[-1], R[:, 0], R[:, -1], R[:, :, -1] = True, True, True, True, True
    R = inonde(libre, R)
    f = openvdb.FloatGrid(3.0)
    f.copyFromArray(np.clip(np.where(R, A - t, np.minimum(A - t, -.5 * h)) / h, -3, 3).astype(np.float32))
    P, Tr, Q = f.convertToPolygons(0.0, 0.0)
    P = (P + lo) * h
    o = mesh("peau", P, [tuple(q) for q in Q] + [tuple(q) for q in Tr])
    v = P[Q]
    if float((np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0]) * (v[:, 0] - P.mean(0))).sum()) < 0:
        o.data.flip_normals()
    b = bmesh.new()
    b.from_mesh(o.data)
    bmesh.ops.delete(b, geom=[q for q in b.faces if all(w.co.z < sol + h * 1.3 for w in q.verts)], context="FACES")
    b.to_mesh(o.data)
    b.free()
    n0 = tris(o)
    apply_mod(o, "SHRINKWRAP", target=src, wrap_method="NEAREST_SURFACEPOINT", wrap_mode="ON_SURFACE")
    b = bmesh.new()                                          # miettes : morceaux isoles trop petits pour se voir
    b.from_mesh(o.data)
    vu, mort = set(), []
    for q in b.faces:
        if q.index in vu:
            continue
        pile, ile = [q], []
        vu.add(q.index)
        while pile:
            a = pile.pop()
            ile.append(a)
            for e in a.edges:
                for w in e.link_faces:
                    if w.index not in vu:
                        vu.add(w.index)
                        pile.append(w)
        if len(ile) < miettes:
            mort += ile
    bmesh.ops.delete(b, geom=mort, context="FACES")
    b.to_mesh(o.data)
    b.free()
    reduire(o, cible)
    b = bmesh.new()
    b.from_mesh(o.data)
    bmesh.ops.dissolve_degenerate(b, dist=h * .05, edges=b.edges[:])
    bmesh.ops.triangulate(b, faces=b.faces[:])
    b.to_mesh(o.data)
    b.free()
    log("peau", "maille %.1f" % h, n0, "->", tris(o), "triangles")
    return net(o, 62)


def reduire(o, cible):
    for _ in range(3):
        k = tris(o)
        if k <= cible * 1.02:
            break
        apply_mod(o, "DECIMATE", ratio=cible / k, use_collapse_triangulate=True)
    return o


def allegee(q, n):
    c = copy(q)
    b = bmesh.new()
    b.from_mesh(c.data)
    bmesh.ops.remove_doubles(b, verts=b.verts[:], dist=.02)
    b.to_mesh(c.data)
    b.free()
    return net(reduire(c, n), 62)


def aire(o):
    a = np.empty(len(o.data.polygons), np.float32)
    o.data.polygons.foreach_get("area", a)
    return float(a.sum())


def voir(o, seuil=1, sol=-2.0, far=None):
    """Retire du modele leger les faces d'ou l'on ne voit jamais le ciel ni les alentours."""
    P, F = getV(o), [tuple(p.vertices) for p in o.data.polygons]
    t = BVHTree.FromPolygons([tuple(p) for p in P.tolist()], F)
    k = np.arange(48) + .5
    ph, th = np.arccos(1 - 1.12 * k / 48), math.pi * (1 + 5 ** .5) * k          # surtout vers le haut, un peu sous l'horizon
    D_ = [tuple(q) for q in np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1).tolist()]
    b = bmesh.new()
    b.from_mesh(o.data)
    mort = []
    for f in b.faces:
        n = f.normal
        m = f.calc_center_median()
        S = [m] + [v.co.lerp(m, .22) for v in f.verts] + ([v.co.lerp(m, .6) for v in f.verts] if f.calc_area() > 30 else [])
        if f.calc_area() > 1500:                             # grands pans : un bord peut etre visible quand le milieu est couvert
            W = [v.co for v in f.verts]
            for a_, b_ in zip(W, W[1:] + W[:1]):
                for u in (.02, .25, .5, .75):
                    S += [a_.lerp(b_, u).lerp(m, k_) for k_ in (.015, .06, .30, .60)]
        ok = False
        for c in S:
            c = c + n * .35
            for d in D_:
                if n.x * d[0] + n.y * d[1] + n.z * d[2] > .02:
                    h = t.ray_cast(c, d)
                    if h[0] is None:
                        ok = True
                        break
            if ok:
                break
        if not ok:
            mort.append(f)
    n0 = tris(o)
    bmesh.ops.delete(b, geom=mort, context="FACES")
    b.to_mesh(o.data)
    b.free()
    log("faces cachees", n0, "->", tris(o))
    return o


def cuit(hi, lo, name, res, samples=14, touche=None, saillie=4.0):
    """Les passes du peintre sont prises sur le modele detaille et projetees sur le leger."""
    s = bpy.context.scene
    B = s.render.bake
    t = touche or float(np.clip(float(np.ptp(getV(lo), axis=0).max()) * .014, .9, 9))
    peintre.regle(PASS, hi.data.materials, t)
    k = Nodes("leger")
    im, bs, out, mp = k.n("TexImage"), k.n("BsdfPrincipled"), k.n("OutputMaterial"), k.n("NormalMap", space="OBJECT")
    k.l(bs.outputs[0], out.inputs[0])
    lo.data.materials.clear()
    lo.data.materials.append(k.m)
    lo.data.polygons.foreach_set("material_index", np.zeros(len(lo.data.polygons), np.int32))
    k.t.nodes.active = im
    im.select = True

    def image(nom):
        i = bpy.data.images.new(nom, res, res, alpha=False, float_buffer=True)
        i.colorspace_settings.name = "Non-Color"
        return i

    def passe(which):
        i = image("bk_" + which)
        im.image = i
        set_pass(hi, which)
        bpy.ops.object.select_all(action="DESELECT")
        hi.select_set(True)
        lo.select_set(True)
        bpy.context.view_layer.objects.active = lo
        bpy.ops.object.bake(type="EMIT")
        a = pixels(i)[:, :, :3].copy()
        bpy.data.images.remove(i)
        return a
    B.margin, B.use_selected_to_active, B.use_cage, B.cage_extrusion, B.max_ray_distance = 0, True, True, saillie, saillie * 3 + 3
    R, W_ = {}, ("P", "O", "S", "C", "M", "A", "E", "U", "W")
    ech = lambda w: 1 if w == "P" else (samples * 2 if w in ("M", "E") else 12 if w == "U" else 6)
    for w in W_:
        s.cycles.samples = ech(w)
        R[w] = passe(w)
    # Rattrapage : la ou la reduction a rogne un angle, le rayon part de l'interieur et ne trouve rien ; on repart de plus loin, pour ces texels seulement
    B.cage_extrusion, B.max_ray_distance = saillie * 3.5, saillie * 11
    s.cycles.samples = 1
    p2, m1 = passe("P"), R["P"][:, :, 0] > 100
    m2 = (p2[:, :, 0] > 100) & ~m1
    log("rayons perdus puis repris : %.2f %% des texels" % (100 * m2.sum() / max(1, (m1 | m2).sum())))
    if m2.sum() > .0015 * m1.sum():
        for w in W_:
            s.cycles.samples = ech(w)
            R[w] = np.where(m2[:, :, None], p2 if w == "P" else passe(w), R[w])
    log("passes", name, res, "touche %.1f cm" % t)
    C, M_, N_, ma, nt, _, _ = peintre.peins(R, t)
    A = peintre.remplit(R["A"], ma)
    B.use_selected_to_active, B.use_cage, B.margin = False, False, 8
    src = image("peint")                                     # normale peinte, repere objet : elle devient tangente au modele leger
    src.pixels.foreach_set(np.concatenate([N_, np.ones_like(N_[:, :, :1])], 2).astype(np.float32).ravel())
    src.update()
    tx = k.n("TexImage", image=src, interpolation="Closest")
    k.l(tx.outputs[0], mp.inputs["Color"])
    k.l(mp.outputs[0], bs.inputs["Normal"])
    dst = image("bk_N")
    im.image = dst
    k.t.nodes.active = im
    s.cycles.samples = 1
    only(lo)
    bpy.ops.object.bake(type="NORMAL")
    N_ = pixels(dst)[:, :, :3].copy()
    bpy.data.images.remove(src)
    bpy.data.images.remove(dst)
    N_[:, :, 1] = 1 - N_[:, :, 1]
    save_png("T_%s_C" % name, np.concatenate([C, A[:, :, :1]], 2), True)
    save_png("T_%s_N" % name, N_)
    save_png("T_%s_M" % name, np.concatenate([M_, A[:, :, 1:2]], 2))
    fin = Nodes("fini")
    bs, out, I = fin.n("BsdfPrincipled"), fin.n("OutputMaterial"), {}
    for q, X in (("C", C), ("M", M_), ("N", np.concatenate([N_[:, :, :1], 1 - N_[:, :, 1:2], N_[:, :, 2:]], 2)), ("A", A)):
        i = image("fin_" + q)
        i.pixels.foreach_set(np.concatenate([X[:, :, :3], np.ones_like(X[:, :, :1])], 2).astype(np.float32).ravel())
        i.update()
        I[q] = fin.n("TexImage", image=i)
    sm, sa, nm = fin.n("SeparateColor"), fin.n("SeparateColor"), fin.n("NormalMap")
    for a, b in ((I["C"].outputs[0], bs.inputs["Base Color"]), (I["M"].outputs[0], sm.inputs[0]), (I["A"].outputs[0], sa.inputs[0]), (sm.outputs[1], bs.inputs["Roughness"]), (sm.outputs[2], bs.inputs["Metallic"]),
                 (I["N"].outputs[0], nm.inputs["Color"]), (nm.outputs[0], bs.inputs["Normal"]), (I["C"].outputs[0], bs.inputs["Emission Color"]), (bs.outputs[0], out.inputs[0])):
        fin.l(a, b)
    fin.l(fin.math("MULTIPLY", sa.outputs[1], 2.0), bs.inputs["Emission Strength"])
    lo.data.materials.clear()
    lo.data.materials.append(fin.m)
    log("peint", name, "%.0f %% de la texture utile" % (ma.mean() * 100))


def livre(o, nom, cotes, budget, res=1024, part=.6, sol=-38, maille=None, saillie=None, cale=True, dist=None, cible=None, az=-32, el=36, touche=None, serre=1.0, cache=True, ilot=None):
    """Assemble, cale dans les cotes de la mission, fabrique le modele leger, cuit, exporte, fait les apercus. part : budget donne a la peau."""
    nm = "SM_K_" + nom
    G = {k: [] for k in ("peau", "fin", "img", "masse", "lo")}
    for q in o:
        if q:
            G[q.get("m", "peau")].append(q)
    tout = [q for L in G.values() for q in L]
    garde = {q.name for q in tout}
    for q in [q for q in bpy.data.objects if q.type == "MESH" and q.name not in garde]:
        bpy.data.objects.remove(q)
    for q in tout:
        b = bmesh.new()                                      # volume ferme retourne : remis a l'endroit
        b.from_mesh(q.data)
        if b.edges and all(e.is_manifold for e in b.edges) and b.calc_volume(signed=True) < 0:
            bmesh.ops.reverse_faces(b, faces=b.faces[:])
            b.to_mesh(q.data)
        b.free()
    X, Y, H_ = cotes
    P = np.concatenate([getV(q) for k in ("peau", "fin", "lo") for q in G[k]])
    v = P[P[:, 2] > -4]
    a, z = v.min(0), v.max(0)
    log(nm, "brut X %.0f..%.0f Y %.0f..%.0f H %.0f" % (a[0], z[0], a[1], z[1], z[2]), "cotes", cotes, sum(tris(q) for k in ("peau", "fin", "img") for q in G[k]), "triangles detailles", {k: len(q) for k, q in G.items()})
    if cale:
        c = (a + z) / 2 * (1, 1, 0)
        k = np.array((X / (z[0] - a[0]), Y / (z[1] - a[1]), H_ / z[2]))
        if k.min() < .93 or k.max() > 1.08:
            log("ATTENTION calage", k.round(3))
        for q in tout:
            setV(q, (getV(q) - c) * k)
    dim = max(cotes)
    h = maille or float(np.clip(dim / 300, 1.0, 5.0))
    # ---- modele leger
    L = []
    n_lo = sum(tris(q) for q in G["lo"])
    reste = max(200, budget - n_lo)
    n_peau = reste * (part if G["fin"] else 1.0) if G["peau"] or G["masse"] else 0
    if G["fin"]:
        w = np.array([aire(q) ** .62 for q in G["fin"]])
        nf = np.maximum(w / w.sum() * (reste - n_peau), 10)
        L += [allegee(q, float(k)) for q, k in zip(G["fin"], nf)]
    if n_peau:
        src = fusion(G["peau"] + G["masse"])
        L.append(tendre(src, n_peau, h, sol + 6, serre))
        bpy.data.objects.remove(src)
    L += [copy(q) for q in G["lo"]]
    for q in L:
        q.data.materials.clear()
        for k in list(q.data.color_attributes):
            q.data.color_attributes.remove(k)
    log("leger : peau %d, fines %d, a la main %d" % (tris(L[len(G["fin"])]) if n_peau else 0, sum(tris(q) for q in L[:len(G["fin"])]), n_lo))
    lo = join(L, nm)
    if cache:
        voir(lo)
    for q in G["masse"] + G["lo"]:
        bpy.data.objects.remove(q)
    hi = join(G["peau"] + G["fin"] + G["img"], nm + "_hi")
    s = "_essai" if ESSAI[0] else ""
    dist = dist or dim * 2.05 + 60
    cible = cible or (0, 0, H_ * .42)
    vue = dict(samples=28, res=(700, 700))
    if ESSAI[0]:
        lo.hide_render = True
        preview(nm + s, cible, dist, az=az, el=el, **vue)
        preview(nm + s + "_jeu", cible, dist, az=0, el=56, **vue)
        lo.hide_render, hi.hide_render = False, True
        lo.data.materials.clear()
        lo.data.materials.append(paint("argile", (.2, .2, .21), (.3, .3, .31), (.4, .4, .4), edge=.0, ao=6))
        preview(nm + s + "_peau", cible, dist, az=az, el=el, samples=12, res=(700, 700))
        bpy.data.objects.remove(hi)
        bpy.data.objects.remove(lo)
        return
    unwrap(lo, 62, ilot or (.003 if res >= 2048 else .005))
    cuit(hi, lo, nm[3:], res, touche=touche, saillie=saillie or max(2.2, h * 1.1))
    bpy.data.objects.remove(hi)
    P = getV(lo)
    v = P[P[:, 2] > -4]
    m = np.ptp(v, axis=0)
    log("COTES %s : %.0f x %.0f x %.0f (X x Y x H) bas %.0f, %d triangles, x %.0f..%.0f y %.0f..%.0f" % (nom, m[0], m[1], P[:, 2].max(), P[:, 2].min(), tris(lo), v[:, 0].min(), v[:, 0].max(), v[:, 1].min(), v[:, 1].max()))
    export(lo, nm)
    preview(nm, cible, dist, az=az, el=el, **vue)
    preview(nm + "_jeu", cible, dist, az=0, el=56, **vue)
    bpy.data.objects.remove(lo)


# ================================================================== Outils de forme
def longueur(P):
    return np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]


def repart(P, n):
    """n points a pas regulier le long d'un chemin."""
    P = np.asarray(P, float)
    L = longueur(P)
    q = np.linspace(0, L[-1], n)
    return np.stack([np.interp(q, L, P[:, k]) for k in range(3)], 1)


def rdp(P, eps):
    """Indices des points a garder pour rester a moins de eps du chemin."""
    G, pile = {0, len(P) - 1}, [(0, len(P) - 1)]
    while pile:
        a, b = pile.pop()
        if b - a < 2:
            continue
        d = P[b] - P[a]
        l = np.linalg.norm(d) + 1e-9
        v = P[a + 1:b] - P[a]
        t = np.clip(v @ d / l ** 2, 0, 1)
        e = np.linalg.norm(v - t[:, None] * d, axis=1)
        i = int(e.argmax())
        if e[i] > eps:
            G.add(a + 1 + i)
            pile += [(a, a + 1 + i), (a + 1 + i, b)]
    return sorted(G)


def repere(P, ferme=False):
    """Tangente et deux normales qui ne vrillent pas."""
    T = np.roll(P, -1, 0) - np.roll(P, 1, 0) if ferme else np.gradient(P, axis=0)
    T = T / (np.linalg.norm(T, axis=1)[:, None] + 1e-9)
    A = np.cross(T[0], (0, 0, 1.0) if abs(T[0][2]) < .9 else (1.0, 0, 0))
    N_ = np.zeros_like(P)
    for i in range(len(P)):
        A = A - T[i] * (A @ T[i])
        A = A / (np.linalg.norm(A) + 1e-9)
        N_[i] = A
    return T, N_, np.cross(T, N_)


def boyau(P, R, k, mat="soie", ferme=False):
    """Tube leger soude, bouts fermes."""
    P = np.asarray(P, float)
    n = len(P)
    R = np.broadcast_to(np.asarray(R, float), (n,))
    T, A, B_ = repere(P, ferme)
    a = np.arange(k) / k * TAU
    V = (P[:, None] + (A[:, None] * np.cos(a)[None, :, None] + B_[:, None] * np.sin(a)[None, :, None]) * R[:, None, None]).reshape(-1, 3)
    F = [(i * k + j, i * k + (j + 1) % k, ((i + 1) % n) * k + (j + 1) % k, ((i + 1) % n) * k + j) for i in range(n if ferme else n - 1) for j in range(k)]
    if not ferme:
        F += [tuple(range(k))[::-1], tuple(range((n - 1) * k, n * k))]
    return mesh("boyau", V, F, M[mat])


def cable(o, P, R, seed, mat="soie", brins=3, tour=None, k=6, eps=.12, fibre=0.0, leger=True, t=None, seg=8):
    """Cable tors : brins enroules pour la texture, boyau pour le maillage."""
    g = rng(seed)
    P = np.asarray(P, float)
    R = np.asarray(R, float)
    Rm = float(np.max(R))
    n = max(10, int(longueur(P)[-1] / (Rm * .5)))
    P, R = repart(P, n), np.interp(np.linspace(0, 1, n), np.linspace(0, 1, R.size), R.ravel())
    T, A, B_ = repere(P)
    L = longueur(P)
    for b in range(brins):
        a = L / (tour or Rm * 5.5) * TAU + b * TAU / brins
        q = tube(P + (A * np.cos(a)[:, None] + B_ * np.sin(a)[:, None]) * (R * .50)[:, None], R * (.54 if brins == 3 else .60), seg, M[mat])
        if fibre:                                            # fils de soie couches le long du brin
            c = np.repeat(np.arange(n), seg + 1)
            j = np.tile(np.arange(seg + 1) % seg, n)
            if len(getV(q)) >= n * (seg + 1):
                w = np.zeros(len(getV(q)))
                w[:n * (seg + 1)] = np.sin(j * TAU / seg * 9 + L[c] / Rm * 1.4) * .5 + perlin(np.stack([j * TAU / seg * 2.2, L[c] / Rm * .5, 0 * c + b * 7.0], 1), seed)
                setV(q, getV(q) + getN(q) * (w * fibre)[:, None])
        o.append(mode(teinte(q, float(np.clip((t if t is not None else .55) + g.uniform(-.18, .18), 0, 1))), "img"))
    o.append(mode(teinte(tube(P, R * (.86 if brins == 2 else .70), 8, M[mat]), .22), "img"))         # ame : aucun jour entre les brins
    if leger:
        i = rdp(P, Rm * eps)
        o.append(mode(boyau(P[i], R[i] * (.84 if brins == 2 else .94), k, mat), "lo"))


def fil(o, P, r, mat="soie", k=4, eps=.35, t=.6, seg=6):
    """Fil fin : tube rond dans la texture, tube a k pans dans le maillage."""
    P = np.asarray(P, float)
    r = np.broadcast_to(np.asarray(r, float), (len(P),)) if np.ndim(r) else np.full(len(P), float(r))
    o.append(mode(teinte(tube(P, r, seg, M[mat]), t), "img"))
    i = rdp(P, float(r.max()) * eps)
    o.append(mode(boyau(P[i], r[i] * 1.05, k, mat), "lo"))


def dehors(q, c=None):
    """Oriente une surface ouverte vers l'exterieur du point c."""
    P, N_ = getV(q), getN(q)
    if ((P - (P.mean(0) if c is None else np.asarray(c, float))) * N_).sum() < 0:
        q.data.flip_normals()
    return q


def nappe(X, mat, seed=None, boucle=False, t=None):
    """Surface depuis une grille (nu, nv, 3)."""
    nu, nv = X.shape[:2]
    F = [(i * nv + j, (i + 1) * nv + j, (i + 1) * nv + (j + 1) % nv, i * nv + (j + 1) % nv) for i in range(nu - 1) for j in range(nv if boucle else nv - 1)]
    q = mesh("nappe", X.reshape(-1, 3), F, M[mat])
    if t is not None:
        set_col(q, "tint", np.clip(np.broadcast_to(np.asarray(t, float), (nu, nv)), 0, 1).reshape(-1).astype(np.float32))
    return q


def dome(a, b, zc, y0, y1, mat, bombe=None, nt=56, ny=60, t0=0.0, t1=math.pi):
    """Couvercle en demi-cylindre couche sur Y, ferme par ses deux joues ; bombe(theta, y) : relief en cm."""
    th, y = np.meshgrid(np.linspace(t0, t1, nt), np.linspace(y0, y1, ny), indexing="ij")
    e = bombe(th, y) if bombe else 0 * th
    X = np.stack([(a + e) * np.cos(th), y, zc + (b + e) * np.sin(th)], -1)
    V = X.reshape(-1, 3)
    F = [(i * ny + j, i * ny + j + 1, (i + 1) * ny + j + 1, (i + 1) * ny + j) for i in range(nt - 1) for j in range(ny - 1)]
    F += [tuple(i * ny for i in range(nt)), tuple(i * ny + ny - 1 for i in range(nt))[::-1]]
    q = mesh("dome", V, F, M[mat])
    return net(dehors(q, (0, (y0 + y1) / 2, zc)), 50)


def bobine(R, L, seed, bois="boisc", mat="soie", plein=.78, pas=2.6, bord=None, fil_lache=False, seg=40):
    """Bobine debout, posee sur z = 0 : deux joues, fil enroule."""
    g = rng(seed)
    e = L * .11
    o = [lathe([(.01, 0), (R * .9, 0), (R, e * .3), (R, e * .8), (R * .86, e), (.01, e)], seg, M[bois]), lathe([(.01, L - e), (R * .86, L - e), (R, L - e * .8), (R, L - e * .3), (R * .9, L), (R * .34, L), (R * .28, L - e * .4), (.01, L - e * .4)], seg, M[bois])]
    n = max(10, int((L - 2 * e) / pas) * 4)
    z, a = np.meshgrid(np.linspace(e * .9, L - e * .9, n), np.arange(seg) / seg * TAU, indexing="ij")
    u = (z - L / 2) / (L / 2 - e)
    r = R * (plein + .10 * (1 - u ** 4)) + pas * .28 * np.sin((z / pas + a / TAU) * TAU) + pas * .12 * np.sin((z / pas * .37 - a / TAU * 2) * TAU)
    q = nappe(np.stack([np.cos(a) * r, np.sin(a) * r, z], -1), mat, boucle=True, t=.5 + .25 * np.sin(z * .9 + a * 2))
    o.append(dehors(q, (0, 0, L / 2)))
    return o


def bestiole(s, corps="laiton", patte="laiton", ventre="filor", plat=.45, seed=0):
    """Petite araignee d'orfevre a plat, dessus vers +Z, tete vers +X, envergure d'environ 2 s."""
    o = [place(ico(3, M[corps]), (s * .20, 0, s * .10), s=(s * .24, s * .19, s * .19 * plat * 2)), place(ico(3, M[ventre]), (-s * .24, 0, s * .12), s=(s * .33, s * .25, s * .26 * plat * 2))]
    for sg in (-1, 1):
        for i, a in enumerate((32, 72, 112, 150)):
            c, d = math.cos(math.radians(a)), math.sin(math.radians(a)) * sg
            K = [(s * .16 + c * s * .12, d * s * .12, s * .10), (s * .14 + c * s * .46, d * s * .46, s * (.30 * plat * 2)), (s * .12 + c * s * .78, d * s * .80, s * .16), (s * .10 + c * s * .96, d * s * 1.0, 0)]
            o.append(tube(echine(K, 14), np.linspace(s * .060, s * .026, 14), 6, M[patte]))
        o.append(tube(echine([(s * .38, sg * s * .07, s * .1), (s * .52, sg * s * .10, s * .08), (s * .58, sg * s * .02, s * .02)], 8), np.linspace(s * .045, s * .015, 8), 6, M[patte]))
    return o


# ================================================================== Coffres
def oeillet(o, p, n, r, mat="cuirs"):
    """Trou de couture : bourrelet et fond noir."""
    L = [lathe([(r * .62, -.6), (r * .72, .9), (r, 1.5), (r * 1.26, .8), (r * 1.4, -.8)], 18, M[mat], cap=False), lathe([(.01, .25), (r * .66, .25)], 14, M["void"], cap=False)]
    for q in L:
        if getN(q)[:, 2].mean() < 0:
            q.data.flip_normals()
    p, n = np.asarray(p, float), np.asarray(n, float)
    for q in L:
        o.append(mode(aligne(q, p, p + n), "img"))


def coffrec():
    """Malle de voyage : bois, cuir, trois gros points de soie qui la tiennent fermee. 80 x 110 x 85."""
    debut()
    g = rng(3000)
    o = []
    q = taille(62, 98, 48, 3001, M["cuir"], 26, 5, 0, .4)    # caisse gainee de cuir
    P = getV(q)
    setV(q, P + getN(q) * (fbm(P / 13, 3, 4) * 1.5 + 1.2 * np.cos(P[:, 1] / 33 * math.pi) * (np.abs(P[:, 0]) > 28))[:, None])
    o.append(place(q, (0, 0, 3)))
    for s in (-1, 1):
        o += [madrier((s * 33, -52, 7.5), (s * 33, 52, 7.5), 6.5, 11, 3010 + s, "chene"), madrier((s * 33, -52, 46), (s * 33, 52, 46), 6.5, 8, 3012 + s, "chene")]
        o += [madrier((-34, s * 51, 7.5), (34, s * 51, 7.5), 6, 11, 3014 + s, "chene", (0, 1, 0)), madrier((-34, s * 51, 46), (34, s * 51, 46), 6, 8, 3016 + s, "chene", (0, 1, 0))]
        for y in (-50, -16.5, 16.5, 50):
            o.append(madrier((s * 33.6, y, 3), (s * 33.6, y, 50), 6.5, 8 if abs(y) < 40 else 10, 3020 + int(y) + s * 100, "chene"))
        o.append(madrier((0, s * 51.6, 4), (0, s * 51.6, 50), 9, 5.5, 3030 + s, "chene"))
        o.append(madrier((-30, s * 38, -1), (30, s * 38, -1), 12, 6, 3034 + s, "chene", (0, 1, 0)))
        for sx in (-1, 1):                                   # coins de cuir cloutes
            o.append(place(taille(12, 12, 14, 3036 + s + 3 * sx, M["cuirs"], 8, 3, 0, .2), (sx * 33.4, s * 50.4, 1.4)))
            rv = []
            rivets(rv, [(sx * 39.6, s * 47.6, 5), (sx * 39.6, s * 47.6, 12)], (sx, 0, 0), 1.3, "laiton")
            rivets(rv, [(sx * 30.6, s * 56.6, 5), (sx * 30.6, s * 56.6, 12)], (0, s, 0), 1.3, "laiton")
            o += mode(rv, "img")
    # Couvercle bombe : trois panneaux de cuir tendu entre quatre arceaux de bois
    zc = 51.0
    bosse = lambda th, y: 1.6 * np.abs(np.cos(y / 33 * math.pi / 1.0 * .5 + 0)) ** .7 + 1.1 * fbm(np.stack([th * 3, y / 9, 0 * y], -1).reshape(-1, 3), 3, 5).reshape(th.shape)
    o.append(teinte(dome(32, 28, zc, -51, 51, "cuir", bosse), .62))
    t = np.linspace(-.02, math.pi + .02, 30)
    for i, y in enumerate((-49.5, -16.5, 16.5, 49.5)):
        o.append(latte(np.stack([np.cos(t) * 34.4, 0 * t + y + g.normal() * .3, zc + np.sin(t) * 30.4], 1), 9, 5, 3040 + i, "chene", (0, 1, 0), usure=.8))
        rv = []
        rivets(rv, [(math.cos(a) * 37.2, y, zc + math.sin(a) * 33.2) for a in (.12, .62, 1.12, 1.62, 2.1)], (.6, 0, 1), 1.4, "laiton")
        o += mode(rv, "img")
    for s in (-1, 1):
        o.append(madrier((s * 33.6, -53, 54.5), (s * 33.6, 53, 54.5), 6.5, 6, 3046 + s, "chene"))
        for z in (9, 47, 56):
            o.append(madrier((-30, s * 51.4, z + 3), (30, s * 51.4, z + 3), 4, 4, 3048 + s, "chene", (0, 1, 0))) if z == 56 else None
    # Les trois points de couture
    for i, y in enumerate((-33.2, 0, 33.2)):
        d = (2.5, -2.0, 3.0)[i]
        K = [(29, y - d, 23), (35, y - d, 23.5), (41, y - d * .8, 31), (42.6, y - d * .3, 45), (41.6, y + d * .2, 58), (35.5, y + d * .6, 72.5), (26, y + d, 81.5), (16.5, y + d, 85), (9.5, y + d, 81), (8, y + d, 74)]
        cable(o, echine(K, 60), 5.3, 3060 + i, "soie", 3, 22, 7, .10, t=.7)
        oeillet(o, (32.8, y - d, 23.5), (1, 0, 0), 6.0)
        oeillet(o, (9.4, y + d, zc + 28.6), (.28, 0, 1), 6.0)
    # Poignees de corde, etiquette
    for s in (-1, 1):
        a = np.linspace(0, math.pi, 20)
        cable(o, np.stack([np.cos(a) * 12, s * (54 + 2.4 * np.sin(a)), 36 - 13 * np.sin(a)], 1), 2.3, 3070 + s, "ocre", 3, 9, 5, .2)
        for x in (-12, 12):
            o.append(place(taille(7, 5, 9, 3074 + s + x, M["fer"], 6, 1.4, 0, .1), (x, s * 54.4, 33)))
    o.append(mode(place(taille(1.6, 13, 18, 3080, M["papier"], 7, .4, 0, .3), (38.4, 43, 20), (9, 0, 0)), "fin"))
    fil(o, [(37.6, 44, 46), (39.2, 43, 42), (38.6, 41.5, 37)], .7, "soie", 3)
    livre(o, "CoffreC", (80, 110, 85), 2600, 1024, .72, sol=-9, cible=(0, 0, 38), dist=300)


def capiton(W, Hh, pas, amp, mat, seed, nu=None):
    """Panneau de velours capitonne, W le long de Y et Hh le long de Z, centre en 0, face vers +X. Renvoie la nappe et les boutons."""
    nu, nv = int(W / 1.1), int(Hh / 1.1)
    y, z = np.meshgrid(np.linspace(-W / 2, W / 2, nu), np.linspace(-Hh / 2, Hh / 2, nv), indexing="ij")
    u, v = (y / pas + z / pas) / 2 * math.pi, (y / pas - z / pas) / 2 * math.pi
    h = amp * (np.abs(np.sin(u)) * np.abs(np.sin(v))) ** .42
    q = nappe(np.stack([h, y, z], -1), mat, t=.35 + .4 * h / amp)
    if getN(q)[:, 0].mean() < 0:
        q.data.flip_normals()
    B = [(.6, (i + j) * pas, (i - j) * pas) for i in range(-9, 10) for j in range(-9, 10) if abs((i + j) * pas) < W / 2 - 2 and abs((i - j) * pas) < Hh / 2 - 2]
    return q, B


def coffrer():
    """Malle riche : velours sombre capitonne, armature de laiton, fil d'or lumineux lace par-dessus, araignee-serrure. 95 x 125 x 105."""
    debut()
    g = rng(3100)
    o = [teinte(place(taille(72, 100, 44, 3101, M["velours"], 14, 4, 0, .2), (0, 0, 13)), .4)]
    for a, W, D_ in ((0, 100, 36), (180, 100, 36), (90, 72, 50), (270, 72, 50)):
        q, B = capiton(W - 4, 40, 8.5, 3.2, "velours", 5)
        rv = []
        rivets(rv, B, (1, 0, 0), 1.5, "laiton")
        L = [q, *mode([k for k in rv], "img")]
        o += pose(L, (D_ * math.cos(math.radians(a)), D_ * math.sin(math.radians(a)), 35), (0, 0, a))
    # Armature : semelle, ceinture, montants, pieds griffus
    for z, h, e in ((13, 9, 3.2), (54, 7, 3.4)):
        for s in (-1, 1):
            o += [madrier((s * 38.5, -56, z), (s * 38.5, 56, z), 7, h, 3110 + s + z, "laiton", usure=.35), madrier((-42, s * 53, z), (42, s * 53, z), 7, h, 3114 + s + z, "laiton", (0, 1, 0), usure=.35)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            o.append(place(taille(13, 13, 48, 3120 + sx + 3 * sy, M["laiton"], 9, 3.4, 0, .1), (sx * 37, sy * 51.4, 10)))
            o.append(mode(place(lathe([(.01, -2), (7, -1), (9.4, 4), (8, 10), (5.6, 14), (.01, 14)], 12, M["laiton"]), (sx * 37, sy * 51, 0)), "fin"))
            for k in (-28, 0, 28):
                a = math.atan2(sy, sx) + math.radians(k)
                c, s = math.cos(a), math.sin(a)
                o += mode(horn([(sx * 37 + c * 6, sy * 51 + s * 6, 6), (sx * 37 + c * 11, sy * 51 + s * 11, 4), (sx * 37 + c * 12.5, sy * 51 + s * 12.5, -1.5)], 2.6, .5, M["laiton"], 9, 0, 6), "img")
            o += mode(pose(bestiole(5.4, "fer", "fer", "fer", .5), (sx * 43.6, sy * 51.4, 42), (0, 90, 0)), "img") if sx > 0 else []
    # Couvercle
    zc = 60.0
    A, B_ = 36.0, 32.0
    cap = lambda th, y: 3.4 * (np.abs(np.sin((y / 8.5 + th * 4.2) / 2 * math.pi)) * np.abs(np.sin((y / 8.5 - th * 4.2) / 2 * math.pi))) ** .42
    q = dome(A, B_, zc, -53, 53, "velours", cap, 90, 110)
    o.append(teinte(q, .5))
    t = np.linspace(-.03, math.pi + .03, 34)
    for i, y in enumerate((-53, -18, 18, 53)):
        w = 10 if abs(y) > 40 else 7.5
        o.append(latte(np.stack([np.cos(t) * (A + 3.4), 0 * t + y, zc + np.sin(t) * (B_ + 3.4)], 1), w, 5.6, 3140 + i, "laiton", (0, 1, 0), usure=.3))
        rv = []
        rivets(rv, [(math.cos(a) * (A + 6), y, zc + math.sin(a) * (B_ + 6)) for a in np.arange(.2, 3.0, .33)], (.4, 0, 1), 1.3, "fer")
        o += mode(rv, "img")
    for s in (-1, 1):
        o.append(madrier((s * 38.5, -57, 61.5), (s * 38.5, 57, 61.5), 7.4, 7, 3146 + s, "laiton", usure=.35))
        q = lathe([(.01, 0), (30, 0), (30, 2.4), (24, 3.4), (.01, 3.4)], 30, M["laiton"])   # joue du couvercle, bobine au centre
        P = getV(aligne(q, (0, s * 53, zc), (0, s * 54, zc)))
        P[:, 2] = np.maximum(P[:, 2], zc)
        setV(q, P)
        o.append(q)
        b = bobine(9.5, 9, 3150 + s, "laiton", "filor", .74, 1.9, seg=22)
        for q in b:
            aligne(q, (0, s * 55, zc + 11), (0, s * 56, zc + 11))
        o += mode(b, "fin")
    # Crete de laiton
    o.append(madrier((0, -46, zc + B_ + 5), (0, 46, zc + B_ + 5), 8, 5, 3155, "laiton", usure=.3))
    for i in range(7):
        y = -39 + i * 13
        k = 1.25 if i == 3 else 1
        o.append(mode(place(lathe([(.01, 0), (3.6, 0), (2.2, 3), (3.8, 6), (2.0, 9), (.2, 12.5)], 8, M["laiton"], smooth=False), (0, y, zc + B_ + 6), s=k), "fin" if i % 2 else "img" if False else "fin"))
    # Fil d'or lace : deux zigzags croises, du devant de la caisse jusqu'au haut du couvercle
    surf = lambda th, e: np.array((math.cos(th) * (A + e), 0, zc + math.sin(th) * (B_ + e)))
    for k in (0, 1):
        K = []
        for i in range(7):
            y = -45 + i * 15
            if (i + k) % 2:
                K += [np.array((43, y, 30.0)), np.array((44.6, y + 3.2, 38.0))]
            else:
                K += [surf(1.02, 6.5) + (0, y - 3.2, 0), surf(1.16, 5.6) + (0, y, 0)]
        S = []
        for a, b in zip(K, K[1:]):                           # le fil suit le ventre du couvercle
            for u in np.linspace(0, 1, 10, endpoint=False):
                p = a + (b - a) * u
                if p[2] > zc - 2:
                    th = math.asin(min(1, max(0, (p[2] - zc) / (B_ + 6))))
                    p = np.array((math.cos(th) * (A + 8.8), p[1], p[2] + 1.4 * math.sin(th)))
                else:
                    p = np.array((max(p[0], 45.8 if p[2] > 48 else 43.4), p[1], p[2]))
                S.append(p)
        S.append(K[-1])
        S = np.array(S)
        for _ in range(3):
            S[1:-1] = (S[:-2] + 2 * S[1:-1] + S[2:]) / 4
        cable(o, S, 1.65, 3160 + k, "filor", 2, 8, 4, .35, seg=6)
        for i in range(7):
            y = -45 + i * 15
            if (i + k) % 2:
                oeillet(o, (39.6, y, 30), (1, 0, 0), 3.6, "laiton")
            else:
                oeillet(o, surf(1.16, 3.4) + (0, y, 0), (math.cos(1.16), 0, math.sin(1.16)), 3.6, "laiton")
    # La serrure
    L = [place(lathe([(.01, 0), (12, 0), (13, 1.4), (11, 3), (.01, 3.4)], 24, M["laiton"]), s=(1.15, 1, 1))] + pose(bestiole(17.5, "laiton", "laiton", "gaz", .5), (1, 0, 3))
    o += mode(face_x(pose(L, (0, 0, 0), (0, 0, 180)), 43, 0, 52), "fin")
    livre(o, "CoffreR", (95, 125, 105), 3800, 1024, .66, sol=-9, cible=(0, 0, 46), dist=350)


# ================================================================== Largage
def soieries(n, seed, amp=1.0, larg=.02, dev=.5):
    """Fils enroules autour d'une boule : f(directions) -> relief ; de grands cercles un peu decentres."""
    g = rng(seed)
    N_ = g.normal(size=(n, 3)) * (1, 1, dev)
    N_ /= np.linalg.norm(N_, axis=1)[:, None]
    d, w, a = g.uniform(-.55, .55, n), larg * g.uniform(.6, 1.7, n), g.uniform(.5, 1.0, n)

    def f(S):
        out = np.zeros(len(S))
        for i in range(n):
            e = np.abs(S @ N_[i] - d[i]) / w[i]
            out = np.maximum(out, a[i] * np.sqrt(np.clip(1 - e * e, 0, 1)) + .25 * out * (e < 1))
        return out * amp
    return f


def largage():
    """Colis tombe du ciel : cocon de soie encore pendu a ses fils, dechire par devant sur une malle dans une lumiere d'or. 150 x 150 x 210."""
    debut()
    g = rng(3200)
    o = []
    C, S = np.array((0, 0, 82.0)), np.array((56, 56, 78.0))
    f = soieries(64, 3201, 4.6, .058, .8)
    trou = lambda D_: ((D_[:, 1] + .06) / .56) ** 2 + ((D_[:, 2] - .20) / .74) ** 2 + .26 * fbm(D_ * 3.4, 2, 7) + np.where(D_[:, 0] > 0, 0, 9)
    for c, sg in ((0, 1), (1, -1)):
        q = ico(6, M["soie" if c == 0 else "filor"], "cocon")
        D_ = getV(q)
        D_ /= np.linalg.norm(D_, axis=1)[:, None]
        for _ in range(4):                                   # le bord de la dechirure est rabattu sur une courbe nette
            T_ = trou(D_)
            G_ = np.stack([(trou(D_ + np.eye(3)[j] * .004) - T_) / .004 for j in range(3)], 1)
            p = np.abs(T_ - 1) < .11
            D_ = D_ - np.where(p[:, None], G_ * ((T_ - 1) / ((G_ ** 2).sum(1) + 1e-6))[:, None], 0)
            D_ /= np.linalg.norm(D_, axis=1)[:, None]
        k = np.interp(D_[:, 2], [-1, -.6, 0, .5, .85, 1], [.86, 1.02, 1.0, .88, .66, .50])       # poire, serree en haut
        lv = np.exp(-(np.clip(trou(D_) - 1.0, 0, 9) / .10) ** 2)
        r = f(D_) if c == 0 else -7.0 * (1 - lv) + (f(D_) + 2.4) * lv        # la doublure rejoint la levre
        e = np.exp(-((trou(D_) - 1.12) / .22) ** 2) * 4.0 if c == 0 else 0          # levres epaisses de la dechirure
        P = C + D_ * S * np.stack([k, k, 0 * k + 1], 1) + D_ * (r + e)[:, None]
        P[:, 2] = np.maximum(P[:, 2], 5.0)
        setV(q, P)
        set_col(q, "tint", np.clip(.30 + .13 * f(D_) + .12 * fbm(D_ * 3, 3, 3), 0, 1).astype(np.float32) if c == 0 else np.clip(.35 + .5 * D_[:, 0] * 0 + .5 * fbm(D_ * 2, 2, 4), 0, 1).astype(np.float32))
        b = bmesh.new()
        b.from_mesh(q.data)
        b.verts.ensure_lookup_table()
        T_ = trou(D_)
        bmesh.ops.delete(b, geom=[v for v in b.verts if T_[v.index] < .97], context="VERTS")
        if c == 1:
            bmesh.ops.reverse_faces(b, faces=b.faces[:])     # doublure d'or, vue du dedans
        b.to_mesh(q.data)
        b.free()
        o.append(mode(q, "fin"))
    # Quelques gros tours de fil par-dessus, qui evitent la dechirure
    for i in range(18):
        N_ = np.array((g.normal() * .55, g.normal() * .55, 1.0 if i % 3 else g.normal()))
        N_ /= np.linalg.norm(N_)
        d = -.60 + i * .07
        X_ = np.cross(N_, (1.0, 0, 0))
        X_ /= np.linalg.norm(X_)
        Y_ = np.cross(N_, X_)
        a = np.linspace(0, TAU, 80)
        D_ = N_ * d + (X_ * np.cos(a)[:, None] + Y_ * np.sin(a)[:, None]) * math.sqrt(1 - d * d)
        k = np.interp(D_[:, 2], [-1, -.6, 0, .5, .85, 1], [.86, 1.02, 1.0, .88, .66, .50])
        P = C + D_ * S * np.stack([k, k, 0 * k + 1], 1) + D_ * 4.4
        ok = (trou(D_) > 1.04) & (P[:, 2] > 8)
        j = 0
        while j < 80:
            e = j
            while e < 80 and ok[e]:
                e += 1
            if e - j > 6:
                o.append(mode(teinte(tube(P[j:e], [2.1] * (e - j), 7, M["soie"]), .8), "img"))
            j = e + 1
    # Petite malle dans le cocon
    L = [teinte(place(taille(44, 62, 30, 3210, M["cuir"], 12, 3, 0, .2), (0, 0, 0)), .75), teinte(dome(23, 17, 30, -32, 32, "cuir", None, 20, 14), .8)]
    t = np.linspace(-.02, math.pi + .02, 18)
    for y in (-29, 0, 29):
        L += [latte(np.stack([np.cos(t) * 24.4, 0 * t + y, 30 + np.sin(t) * 18.6], 1), 8, 4, 3212 + y, "laiton", (0, 1, 0), usure=.3), madrier((23.6, y, 0), (23.6, y, 31), 4, 8, 3216 + y, "laiton", usure=.3)]
    L += [madrier((24, -33, 30), (24, 33, 30), 4, 6, 3220, "laiton", usure=.3), place(taille(5, 11, 13, 3221, M["laiton"], 6, 1.6, 0, 0), (26, 0, 22)), madrier((23.6, -33, 3), (23.6, 33, 3), 4, 6, 3222, "laiton", usure=.3)]
    o += mode(pose(L, (11, -4, 47), (5, -8, 0)), "fin")
    # Fils tendus en travers de la dechirure
    for i in range(7):
        a, b = g.uniform(-.9, .9), g.uniform(-.7, .7)
        p, q = np.array((44 + g.uniform(-3, 3), -36 + g.normal() * 3, 62 + i * 12.0)), np.array((44 + g.uniform(-3, 3), 34 + g.normal() * 3, 58 + i * 12.0 + g.uniform(-16, 16)))
        if i in (2, 4):                                      # rompus
            q = p + (q - p) * .4 + (8, 0, -14)
        m = (p + q) / 2 + (9, 0, 0)
        fil(o, echine([p, m, q], 14), 1.2, "soie", 3, .5, t=.85)
    # Suspentes : elles montent encore, coupees net
    H1 = C[2] + S[2]
    for i in range(6):
        a = i * TAU / 6 + .3
        c, s = math.cos(a), math.sin(a)
        zt = 210 if i in (0, 3) else g.uniform(186, 206)
        K = [(c * 19, s * 19, H1 - 8), (c * 13, s * 13, H1 + 2), (c * 6, s * 6, H1 + 14), (c * (8 + i), s * (8 + i), H1 + 28), (c * (14 + 2 * i) + 2 * i, s * (12 + 2 * i), zt)]
        cable(o, echine(K, 26), np.array([3.4, 3.2, 2.6, 2.2, 1.3]), 3230 + i, "soie", 2, 13, 5, .25)
    q = np.linspace(0, 5 * TAU, 90)                          # ligature du col
    cable(o, np.stack([np.cos(q) * 11, np.sin(q) * 11, H1 + 2 + q * .42], 1), 2.4, 3240, "soie", 2, 9, 4, .5)
    # Haubans et piquets d'os
    for i, a in enumerate((1.02, 1.72, 2.55, 3.45, 4.30, 5.22)):         # rien devant la dechirure
        c, s = math.cos(a), math.sin(a)
        z = g.uniform(88, 120)
        K = [(c * 50, s * 50, z), (c * 58, s * 58, z * .62), (c * 68, s * 68, z * .22), (c * 71, s * 71, -8)]
        cable(o, echine(K, 24), np.array([2.6, 2.0, 1.8, 1.8]), 3250 + i, "soie", 2, 11, 4, .3)
        o += mode(horn([(c * 72, s * 72, 15), (c * 71, s * 71, 4), (c * 67, s * 67, -16)], 2.8, 1.4, M["os"], 8, 0, 6), "fin")
    # Pied : nappe de soie etalee, terre soulevee
    n, m = 14, 72
    r, a = np.meshgrid(np.linspace(0, 1, n), np.arange(m) / m * TAU, indexing="ij")
    R = 30 + 24 * r * (1 + .22 * np.cos(a * 7 + 1) * r + .16 * np.sin(a * 12) * r)
    z = 12 * (1 - r) ** 2 + 1.6 + 2.2 * np.sin(a * 21 + r * 3) * r * (1 - r * .5) - 6 * r ** 6
    q = nappe(np.stack([np.cos(a) * R, np.sin(a) * R, z], -1), "soie", boucle=True, t=.3 + .3 * np.sin(a * 21) * r)
    if getN(q)[:, 2].mean() < 0:
        q.data.flip_normals()
    o.append(mode(q, "fin"))
    for i in range(16):                                      # racines de soie agrippees au sol
        a = i * TAU / 16 + g.normal() * .07
        b = a + g.normal() * .14
        R = g.uniform(60, 73)
        K = [(math.cos(a) * 36, math.sin(a) * 36, 15), (math.cos(a) * 47, math.sin(a) * 47, 6.5), (math.cos(b) * R, math.sin(b) * R, 1.6), (math.cos(b) * (R + 2), math.sin(b) * (R + 2), -8)]
        fil(o, echine(K, 14), np.linspace(2.5, 1.3, 14), "soie", 3, .4)
    livre(o, "Largage", (150, 150, 210), 4000, 1024, .5, sol=-9, cible=(0, 0, 96), dist=480, az=-24, el=30, cache=True)


# ================================================================== Etal du marchand ambulant
def rouleau(L, r, seed, mat="papier"):
    """Parchemin roule, couche le long de Y."""
    q = np.linspace(0, 3.2 * TAU, 60)
    k = r * (.45 + .55 * q / q[-1])
    o = [aligne(lathe([(.01, -L / 2), (r * .55, -L / 2 + .3), (r * .96, -L / 2), (r, -L / 2 + .8), (r * .97, 0), (r, L / 2 - .8), (r * .96, L / 2), (r * .55, L / 2 - .3), (.01, L / 2)], 14, M[mat]), (0, 0, 0), YY)]
    o.append(aligne(lathe([(r * 1.02, -1.4), (r * 1.10, -1), (r * 1.10, 1), (r * 1.02, 1.4)], 14, M["vin"], cap=False), (0, 0, 0), YY))
    return [teinte(o[0], float(rng(seed).uniform(.3, .9))), o[1]]


def fiole(h, seed, mat="eauv", genre=0):
    p = [[(.01, 0), (.30, 0), (.40, .10), (.38, .34), (.16, .56), (.14, .80), (.22, .84), (.22, .90), (.13, .92), (.13, 1.0), (.01, 1.0)], [(.01, 0), (.26, 0), (.30, .06), (.28, .60), (.12, .74), (.12, .88), (.18, .92), (.01, .96)], [(.01, 0), (.22, 0), (.42, .22), (.42, .40), (.20, .62), (.13, .70), (.13, .90), (.20, .94), (.01, 1.0)]][genre]
    k = {0: .92, 1: .88, 2: .90}[genre]
    q = lathe([(r * h, z * h) for r, z in p], 12, M[mat])
    b = lathe([(.01, h * k), (.10 * h, h * k), (.11 * h, h * (k + .12)), (.01, h * (k + .13))], 8, M["boisc"])
    return [teinte(q, float(rng(seed).uniform(.2, .8))), b]


def etal():
    """Charrette de marchand ambulant : auvent rapiece, fioles, rouleaux, lanterne, ouverte vers +X. 220 x 300 x 270."""
    debut()
    g = rng(3300)
    o = []
    zp = 62.0
    for i in range(9):                                       # plateau
        x = -92 + i * 17.4
        o.append(madrier((x, -122 + g.normal() * 2, zp), (x, 122 + g.normal() * 2, zp), 17, 6, 3301 + i, "wood"))
    for x in (-84, 40):
        o.append(madrier((x, -126, zp - 9), (x, 126, zp - 9), 11, 13, 3312 + x, "poutre"))
    for y in (-100, 0, 100):
        o.append(madrier((-98, y, zp - 10), (54, y, zp - 10), 11, 9, 3316 + y, "poutre", (0, 1, 0)))
    GR = o[-5:]
    # Roues sur les deux flancs longs, essieu, brancards qui touchent terre, cales
    for sx, xw in ((1, 62), (-1, -106)):
        for yw in (-66, 66):
            R = 42.0
            L = H.roue(R, (), 1 + int(yw))
            o += mode(pose(L, (xw, yw, R * 1.1 - 1), (0, yw * .3, 90)), "img")
            q = np.arange(16) / 16 * TAU                     # roue legere : jante, moyeu, rayons
            o.append(mode(boyau(np.stack([0 * q + xw, yw + np.cos(q) * R * 1.02, R * 1.1 - 1 + np.sin(q) * R * 1.02], 1), R * .105, 4, "wood", True), "lo"))
            o.append(mode(boyau([(xw - R * .2, yw, R * 1.1 - 1), (xw + R * .2, yw, R * 1.1 - 1)], R * .18, 6, "wood"), "lo"))
            for i in range(10):
                a = i * TAU / 10 + .1 + math.radians(yw * .3) * 0
                c = np.array((xw, yw, R * 1.1 - 1))
                b = getV(L[3 + i]).mean(0) - c
                b = b / np.linalg.norm(b)
                o.append(mode(boyau([c + b * R * .1, c + b * R], R * .058, 3, "wood"), "lo"))
    for yw in (-66, 66):
        o.append(mode(madrier((-104, yw, 45), (60, yw, 45), 9, 9, 3325 + yw, "poutre", (0, 1, 0)), "fin"))
    for x in (-60, 16):
        o.append(mode(latte(echine([(x, 104, zp - 10), (x, 126, zp - 14), (x, 142, zp - 34), (x, 149, 4)], 14), 8, 8, 3330 + x, "wood"), "fin"))
    o.append(mode(madrier((-64, 143, 26), (20, 143, 26), 6, 6, 3333, "wood", (0, 1, 0)), "fin"))
    # Etageres du fond : casier plein, fioles et rouleaux
    XF = -90
    o.append(place(taille(7, 236, 128, 3340, M["poutre"], 12, 2, 0, .3), (XF - 6, 0, zp + 3)))
    for i in range(12):
        o.append(mode(madrier((XF - 1, -108 + i * 19.6, zp + 4), (XF - 1, -108 + i * 19.6, zp + 128), 3.4, 18.8, 3341 + i, "wood"), "img"))
    for z in (zp + 50, zp + 90, zp + 130):
        o.append(madrier((XF + 12, -118, z), (XF + 12, 118, z), 30, 5, 3355 + int(z), "wood"))
    for y in (-118, -40, 40, 118):
        o.append(madrier((XF + 11, y, zp), (XF + 11, y, zp + 130), 28, 6, 3360 + y, "wood"))
    GR += o[-7:]
    COL = ("eauv", "gaz", "vin", "vert", "soiev", "petro", "filor")
    for r_, z in enumerate((zp + 53, zp + 93)):
        for c in range(3):
            y0 = -118 + c * 79
            if (r_ + c) % 2 == 0:
                for i in range(5):
                    h = g.uniform(20, 29)
                    o += mode(pose(fiole(h, i, COL[int(g.integers(7))], int(g.integers(3))), (XF + 14 + g.normal() * 3, y0 + 14 + i * 13, z)), "fin")
            else:
                for i, (yy, zz) in enumerate(((14, 5), (27, 5), (40, 5), (53, 5), (66, 5), (20, 14), (34, 14), (47, 14), (60, 14), (28, 23), (41, 23), (54, 23))):
                    q = rouleau(24, 5.6, i + r_ * 20 + c)
                    o += mode([place(k, (XF + 13 + g.normal() * 1.5, y0 + yy, z + zz + .6), (0, 0, 90)) for k in q], "img")
                o.append(mode(place(enveloppe([(-11, -32, 0), (11, -32, 0), (-11, 32, 0), (11, 32, 0), (-11, -14, 27), (11, -14, 27), (-11, 14, 27), (11, 14, 27)], "papier"), (XF + 13, y0 + 40, z)), "lo"))
    # Comptoir en avant, tapis, marchandises
    zc = 92.0
    for i in range(4):
        o.append(madrier((52 + i * 14.6, -118, zc), (52 + i * 14.6, 118, zc), 14.2, 5.4, 3370 + i, "wood"))
    for y in (-112, 112):
        for x in (54, 92):
            o.append(mode(madrier((x, y, zp - 40 if x < 60 else -30), (x, y, zc - 2), 8, 8, 3376 + x + y, "poutre"), "fin"))
    for i in range(12):                                      # tablier de planches bleu petrole
        o.append(madrier((99, -108 + i * 19.7, zc - 34), (99, -108 + i * 19.7, zc - 3), 4, 19, 3380 + i, "wood", (1, 0, 0)))
    n, m = 40, 60                                            # tapis jete sur le comptoir
    u, w = np.meshgrid(np.linspace(0, 1, n), np.linspace(-1, 1, m), indexing="ij")
    s_ = u * 92
    x = np.where(s_ < 58, 46 + s_, 104 + 1.6 * np.sin(w * 13) * (s_ - 58) / 34)
    z = np.where(s_ < 58, zc + 4.2, zc + 4.2 - (s_ - 58)) + .5 * np.sin(w * 9 + u * 6)
    q = nappe(np.stack([x, w * 34 - 18, z], -1), "vin", t=.5 + .4 * np.sign(np.sin(u * 18) * np.sin(w * 11)))
    if getN(q)[:, 2].mean() < 0:
        q.data.flip_normals()
    apply_mod(q, "SOLIDIFY", thickness=1.4, offset=-1)
    o.append(q)
    for i in range(9):
        x, y = 56 + (i % 3) * 15 + g.normal() * 2, -44 + (i // 3) * 24 + g.normal() * 3
        o += mode(pose(fiole(g.uniform(21, 31), 40 + i, COL[i % 7], i % 3), (x, y, zc + 4)), "fin")
    L = []
    for i in range(9):                                       # panier de rouleaux
        a = i * 2.4
        L += [place(k, (math.cos(a) * 1.9 * math.sqrt(i) * 2.2, math.sin(a) * 1.9 * math.sqrt(i) * 2.2, 22), (90 + g.normal() * 9, g.normal() * 9, 0)) for k in rouleau(g.uniform(36, 48), 4.4, 60 + i)]
    o += mode(pose(L, (72, 44, zc + 2)), "fin")
    p = lathe([(.01, 0), (13, 0), (17, 10), (18, 20), (19.6, 22), (17, 23), (15, 12), (.01, 6)], 18, M["ocre"])
    P = getV(p)
    a = np.arctan2(P[:, 1], P[:, 0])
    P[:, :2] *= (1 + .05 * np.sign(np.sin(a * 9) * np.sin(P[:, 2] * 1.1)))[:, None]
    setV(p, P)
    o.append(mode(place(p, (72, 44, zc + 2)), "fin"))
    o += mode(pose(bobine(11, 25, 3390, "boisc", "filor", .74, 2.2, seg=20), (62, 74, zc + 3)), "fin") + mode(pose(bobine(9, 20, 3391, "boisc", "soie", .74, 2.2, seg=20), (84, 82, zc + 3)), "fin")
    o += mode(pose(bobine(9, 20, 3392, "boisc", "petro", .74, 2.2, seg=20), (66, 100, zc + 3)), "fin")
    o += mode(KC.caisse_(34, 3393, (74, -84, zc + 3), 12, True, 20), "peau")
    for i in range(9):                                       # fruits d'ambre dans la caisse
        a = i * 2.4
        o.append(mode(teinte(place(ico(2, M["gaz" if i % 3 == 0 else "vin"]), (74 + math.cos(a) * 3.6 * math.sqrt(i), -84 + math.sin(a) * 3.6 * math.sqrt(i), zc + 19), s=5.2), g.uniform(.2, .8)), "img"))
    o.append(mode(place(taille(28, 28, 5, 3394, M["vin"], 8, 1, 0, 0), (74, -84, zc + 16), (0, 0, 12)), "masse"))
    # Auvent rapiece sur quatre perches, un peu de guingois
    PO = {(1, -1): (42, -128, 214), (1, 1): (42, 128, 222), (-1, -1): (-100, -128, 240), (-1, 1): (-100, 128, 252)}
    for i, (k, p) in enumerate(PO.items()):
        o.append(mode(madrier((p[0], p[1] * .96, zp - 14), p, 8.5, 8.5, 3400 + i, "poutre"), "fin"))
    n, m = 56, 90
    u, w = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, m), indexing="ij")
    b = [np.array(PO[k]) + (6 if k[0] > 0 else -6, 8 * k[1], 3) for k in ((1, -1), (1, 1), (-1, -1), (-1, 1))]
    G = ((1 - u) * (1 - w))[..., None] * b[0] + ((1 - u) * w)[..., None] * b[1] + (u * (1 - w))[..., None] * b[2] + (u * w)[..., None] * b[3]
    G[..., 2] -= 24 * np.sin(math.pi * w) ** .9 * (.35 + .65 * np.sin(math.pi * np.clip(u, 0, 1)) ** .8) - 11 * np.exp(-((w - .5) / .08) ** 2) * (1 - .3 * u)
    G[..., 2] += 1.2 * np.sin(w * 40 + u * 5) * (1 - u) ** 2 + 1.4 * fbm(np.stack([u * 4, w * 7, 0 * u], -1).reshape(-1, 3), 3, 3).reshape(u.shape)
    q = nappe(G, "petro", t=.5 + .3 * fbm(np.stack([u * 3, w * 5, 0 * u + 4], -1).reshape(-1, 3), 3, 5).reshape(u.shape))
    if getN(q)[:, 2].mean() < 0:
        q.data.flip_normals()
    for k in ("vin", "ocre", "bache"):
        q.data.materials.append(M[k])
    PI = [(.16, .13, .15, .10, 1), (.62, .30, .20, .13, 2), (.24, .56, .17, .09, 2), (.70, .74, .18, .11, 1), (.18, .88, .14, .09, 3), (.84, .08, .13, .07, 3), (.45, .43, .10, .06, 1)]
    F_ = np.zeros((n - 1, m - 1), int)
    uc, wc = (u[:-1, :-1] + u[1:, 1:]) / 2, (w[:-1, :-1] + w[1:, 1:]) / 2
    for pu, pw, hu, hw, k in PI:
        F_[(np.abs(uc - pu) < hu) & (np.abs(wc - pw) < hw)] = k
    q.data.polygons.foreach_set("material_index", F_.reshape(-1).astype(np.int32))
    Pg = getV(q)
    N_ = getN(q)
    apply_mod(q, "SOLIDIFY", thickness=2.0, offset=-1)
    o.append(mode(q, "fin"))
    q["poids"] = 3.0
    S = lambda a, c: G[int(np.clip(a, 0, 1) * (n - 1)), int(np.clip(c, 0, 1) * (m - 1))]
    for pu, pw, hu, hw, k in PI:                             # points de couture autour des pieces
        for e in range(4):
            for j in range(7):
                f = -1 + 2 * (j + .5) / 7
                a, c, du, dw = ((pu + hu * (1 if e else -1), pw + f * hw, .035, 0) if e < 2 else (pu + f * hu, pw + hw * (1 if e == 2 else -1), 0, .018))
                p0, p1 = S(a - du, c - dw), S(a + du, c + dw)
                if np.linalg.norm(p1 - p0) > 2:
                    o.append(mode(tube([p0 + (0, 0, .4), (p0 + p1) / 2 + (0, 0, 1.8), p1 + (0, 0, .4)], [.8, 1.0, .8], 5, M["soie"]), "img"))
    for i in range(11):                                      # lambrequin
        a, c = i / 11, (i + 1) / 11
        t = np.linspace(0, 1, 9)
        top = np.array([S(0, a + (c - a) * k) for k in t])
        l = 9 + 17 * np.sin(math.pi * t) ** .6
        X = np.stack([top + (.5, 0, 0), top - np.stack([0 * l - 2 - 2 * np.sin(t * 5 + i), 0 * l, l], 1)], 0)
        q = nappe(X, ("ocre", "petro", "vin")[i % 3], t=g.uniform(.3, .8))
        apply_mod(q, "SOLIDIFY", thickness=1.6, offset=0)
        o.append(mode(q, "fin"))
    # Lanternes, bobine au sommet, sac suspendu
    for y, z in ((-112, 188), (112, 196)):
        o.append(mode(madrier((40, y, z + 8), (72, y, z + 12), 4.4, 5, 3420 + y, "fer", (0, 1, 0), usure=.3), "fin"))
        L = KC.lanterne((68, y, z + 4), 3422, 1.12, "gaz")
        o += mode(L[:3], "fin") + mode(L[3:], "img")
    o += mode(pose(bobine(12, 26, 3425, "boisc", "soiev", .74, 2.4, seg=20), (-100, -128, 242)), "fin")
    for i in range(3):
        o += mode(KV.sac((-66 + i * 30, -104 + i * 4, zp + 27), .82, 3430 + i, "toile"), "fin")
    # Planches : boites franches a la main, le bois est dans la texture
    for q in [q for q in o if q.get("m", "peau") == "peau"]:
        if q in GR:
            o += bte(q)[1:]
        mode(q, "img")
    o += [boite(-101, 56, -124, 124, zp - 3, zp + 3, "wood"), boite(XF - 9.5, XF + 1, -118, 118, zp + 3, zp + 131, "wood"), boite(44.6, 103, -118, 118, zc - 3, zc + 2.7, "wood"), boite(97, 101.2, -118, 118, zc - 34, zc - 3, "wood")]
    o.append(mode(place(boite(-18, 18, -18, 18, 0, 21, "wood"), (74, -84, zc + 3), (0, 0, 12)), "lo"))
    V = [(x, y, z) for y in (-52.5, 16.5) for x, z in ((45.5, zc + 5), (104.4, zc + 5), (105.6, zc + 4), (106, zc - 30))]
    o.append(mode(mesh("tapis", V, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6)], M["vin"], False), "lo"))
    livre(o, "Etal", (220, 300, 270), 4600, 2048, 0, cible=(0, 0, 118), dist=800, az=-26, el=30, saillie=3.4)


# ================================================================== Source
def source():
    """Vasque ou coule une eau lumineuse : bassin a huit pans, fuseau de pierre, coupe haute qui deborde. Diametre 200, haut 130."""
    debut()
    g = rng(3500)
    o = [place(block(150, 150, 46, 3501, M["sd"], 8, .3), (0, 0, -40))]
    ap = 84.0                                                # apotheme du bassin
    for k in range(8):
        a = k * TAU / 8
        L = [place(taille(20, 62, 72, 3510 + k, M[("mid", "sd", "mid", "st")[k % 4]], 12, 4, 1.0), (ap - 12, 0, -40)), place(taille(30, 74, 11, 3520 + k, M["st"], 13, 4, 1.3), (ap - 11, 0, 31))]
        L.append(place(taille(17, 78, 48, 3530 + k, M["sd"], 9, 5, 1.3), (ap + 1, 0, -40)))
        for i, (rr, y) in enumerate(((8, 0), (5, 17), (5, -17))):     # gouttes sculptees sur chaque pan
            q = lathe([(rr * .5, 0), (rr * .8, 2.2), (rr, 2.6), (rr * 1.25, 1.6), (rr * 1.35, 0)], 20, M["st"], cap=False)
            if getN(q)[:, 2].mean() < 0:
                q.data.flip_normals()
            L.append(mode(place(q, (ap - 2.2, y, 19), (0, 90, 0)), "img"))
        o += pose(L, r=(0, 0, math.degrees(a)))
        b = a + TAU / 16
        c, s = math.cos(b), math.sin(b)
        rc = ap / math.cos(TAU / 16)
        o.append(place(taille(22, 22, 84, 3540 + k, M[("st", "mid")[k % 2]], 11, 4, 1.4), (c * (rc - 6), s * (rc - 6), -40), (0, 0, math.degrees(b))))
        o.append(place(taille(26, 26, 7, 3550 + k, M["mid"], 9, 3, .8), (c * (rc - 6), s * (rc - 6), 43), (0, 0, math.degrees(b))))
    # Eau du bassin : rides autour des chutes
    n, m = 44, 112
    J = [(math.cos(k * TAU / 6 + .26) * 47, math.sin(k * TAU / 6 + .26) * 47) for k in range(6)]
    r, a = np.meshgrid(np.linspace(6, 1, n) * 0 + np.linspace(8, 74, n), np.arange(m) / m * TAU, indexing="ij")
    k8 = np.cos(TAU / 16) / np.cos(np.mod(a + TAU / 16, TAU / 8) - TAU / 16)
    R = r * np.where(r > 40, 1 + (k8 - .96) * (r - 40) / 34, 1)
    x, y = np.cos(a) * R, np.sin(a) * R
    z, v = 0 * x, 0 * x
    for jx, jy in J:
        d = np.hypot(x - jx, y - jy)
        z += 1.5 * np.cos(d * .75) * np.exp(-d / 13)
        v += .85 * np.exp(-(d / 8) ** 2) + .30 * np.clip(np.cos(d * .75), 0, 1) * np.exp(-d / 15)
    q = nappe(np.stack([x, y, 33 + z], -1), "eauv", boucle=True, t=.18 + v)
    if getN(q)[:, 2].mean() < 0:
        q.data.flip_normals()
    o.append(q)
    # Fuseau et coupe
    f = lathe([(.01, 0), (24, 0), (25, 20), (24, 34), (17, 40), (11, 47), (12, 52), (19, 60), (21, 66), (18, 74), (12, 80), (15, 84), (.01, 84)], 8, M["mid"], smooth=False)
    o.append(teinte(f, .6))
    o += mode([lathe([(12.5, 47), (15.5, 48), (15.5, 51), (12.5, 52)], 24, M["laiton"], cap=False)], "peau")
    n, m = 22, 96
    pr = np.array([(12, 82), (20, 82), (32, 86), (42, 93), (47, 100), (46, 103), (42, 101), (36, 96), (26, 92), (6, 91)], float)
    pr = echine(np.c_[pr, 0 * pr[:, 0]], 26)
    a = np.arange(m) / m * TAU
    r = pr[:, 0][:, None] * (1 + .075 * np.cos((a - .26) * 6) * sstep(28, 44, pr[:, 0])[:, None])
    z = pr[:, 1][:, None] - 3.6 * np.clip(np.cos((a - .26) * 6), 0, 1) ** 2 * sstep(36, 46, pr[:, 0])[:, None]          # six becs
    r = r + .8 * np.abs(np.cos(a * 18)) * sstep(18, 30, pr[:, 0])[:, None] * (np.arange(26) < 13)[:, None]
    q = nappe(np.stack([np.cos(a) * r, np.sin(a) * r, 0 * r + z], -1), "st", boucle=True, t=.62)
    o.append(net(dehors(q, (0, 0, 88)), 45))
    q = lathe([(.01, 100.4), (14, 100.2), (34, 98.8), (43, 97.8), (43, 95), (.01, 92)], 48, M["eauv"])
    P = getV(q)
    P[:, 2] += .7 * np.cos(np.hypot(P[:, 0], P[:, 1]) * .7) * (P[:, 2] > 97)
    setV(q, P)
    set_col(q, "tint", np.clip(.75 - np.hypot(P[:, 0], P[:, 1]) / 70, 0, 1).astype(np.float32))
    o.append(q)
    for k in range(6):                                       # six chutes d'eau
        a = k * TAU / 6 + .26
        c, s = math.cos(a), math.sin(a)
        K = echine([(41, 0, 98.6), (47, 0, 98.4), (51.5, 0, 92), (52.5, 0, 74), (50.5, 0, 52), (48, 0, 31)], 24)
        n = len(K)
        w = np.interp(np.linspace(0, 1, n), [0, .15, .5, 1], [8.5, 8.0, 5.6, 7.5])
        T = np.gradient(K, axis=0)
        T /= np.linalg.norm(T, axis=1)[:, None]
        N_ = np.stack([-T[:, 2], 0 * w, T[:, 0]], 1) * -1
        v = np.linspace(-1, 1, 13)
        X = K[:, None] + YY * (v[None, :] * w[:, None])[..., None] + N_[:, None] * (2.6 * (1 - v ** 2)[None, :] + .7 * np.sin(v[None, :] * 9 + np.arange(n)[:, None] * .3))[..., None]
        X2 = K[:, None] + YY * (v[None, ::-1] * w[:, None])[..., None] - N_[:, None] * (1.4 * (1 - v ** 2)[None, :])[..., None]
        q = nappe(np.concatenate([X, X2], 1), "eauv", boucle=True, t=np.concatenate([np.broadcast_to(.45 + .4 * np.sin(v * 9), (n, 13)), np.full((n, 13), .4)], 1))
        vers = lambda q, nv: (q.data.flip_normals() if float(np.dot(q.data.polygons[2 * nv + 1].normal, N_[len(K) // 3])) < 0 else None, q)[1]
        o.append(mode(place(vers(q, 26), r=(0, 0, math.degrees(a))), "img"))
        I = (0, 4, 9, 15, 23)
        q = vers(nappe(np.concatenate([X[I, :][:, (0, 4, 8, 12)], X2[I, :][:, (4, 8)]], 1), "eauv", boucle=True), 6)
        o.append(mode(place(q, r=(0, 0, math.degrees(a))), "lo"))
        o.append(place(teinte(place(ico(3, M["eauv"]), s=(9, 9, 4.6)), .95), (c * 48, s * 48, 33)))        # bouillon
    # Fleche : l'eau sourd autour d'un bouton de pierre
    o += [teinte(lathe([(.01, 98), (9, 98), (10, 103), (6, 108), (4, 112), (6.6, 117), (4.4, 122), (.2, 131)], 8, M["st"], smooth=False), .7)]
    o.append(teinte(lathe([(.01, 99), (18, 100), (14, 104), (10.4, 108), (7.6, 108.6)], 24, M["eauv"], cap=False), .95))
    o += mode([lathe([(4.4, 111), (6.6, 111.4), (6.6, 113.4), (4.4, 113.8)], 16, M["laiton"], cap=False)], "img")
    pe = Peau([q for q in o if q.get("m", "peau") == "peau"])
    for i, (a, l) in enumerate(((.5, 90), (2.3, 110), (3.9, 80), (5.3, 70))):
        L = []
        lierre(L, pe, (math.cos(a) * 92, math.sin(a) * 92, 38), (math.sin(a), -math.cos(a), -.5), l, 3570 + i, 9.5, .8, 1.3)
        o += mode(L, "img")
    livre(o, "Source", (200, 200, 130), 4000, 1024, .80, cible=(0, 0, 44), dist=520, az=-26, el=36, maille=1.2, saillie=3.6)


# ================================================================== Ressort
def ressort():
    """Tremplin : toile de soie tendue sur un cercle de bois cintre, portee par des ressorts de laiton. Diametre 240, haut 34."""
    debut()
    g = rng(3600)
    o = []
    for i in range(8):                                       # huit douves cintrees, mi-bois lies de corde
        q = courbe(97, 118.5, i * 45, i * 45 + 45.4, 16, 31, "boisc", 3601 + i, 14, 4, .2, .8)
        o.append(q)
        a = math.radians(i * 45)
        c, s = math.cos(a), math.sin(a)
        o.append(place(taille(25.5, 17, 18.5, 3611 + i, M["cuirs"], 9, 3, 0, .3), (c * 107.6, s * 107.6, 14.4), (0, 0, i * 45)))
        t = np.linspace(0, TAU, 29)
        for k in range(5):                                   # tours de corde
            y = -7 + k * 3.5
            o.append(mode(place(tube(np.stack([12.6 * np.sign(np.cos(t)) * np.abs(np.cos(t)) ** .4, 0 * t + y, 9.2 * np.sign(np.sin(t)) * np.abs(np.sin(t)) ** .4], 1), [1.7] * 29, 5, M["soie"]), (c * 107.6, s * 107.6, 23.6), (0, 0, i * 45)), "img"))
        # ressort de laiton et sabot de pierre entre deux ligatures
        b = a + TAU / 16
        c, s = math.cos(b), math.sin(b)
        t = np.linspace(0, 3.4 * TAU, 60)
        o.append(mode(tube(np.stack([c * 107 + np.cos(t) * 7.6, s * 107 + np.sin(t) * 7.6, 2 + t / t[-1] * 15], 1), [1.9] * 60, 6, M["laiton"]), "img"))
        o.append(mode(boyau([(c * 107, s * 107, 0), (c * 107, s * 107, 17)], 8.6, 6, "laiton"), "lo"))
        o.append(place(taille(27, 27, 34, 3630 + i, M[("mid", "sd")[i % 2]], 9, 4, 1.2), (c * 107, s * 107, -30), (0, 0, math.degrees(b))))
    # Toile
    n = 16
    zt = lambda r: 13.5 + 12.5 * (r / 104) ** 1.7
    A = [i * TAU / n + g.normal() * .02 for i in range(n)]
    for i, a in enumerate(A):
        c, s = math.cos(a), math.sin(a)
        r = np.linspace(8, 106, 12)
        fil(o, np.stack([c * r, s * r, zt(r)], 1), np.linspace(1.7, 2.6, 12), "soiev", 4, .25, t=.62)
        o.append(mode(place(ico(2, M["soie"]), (c * 99, s * 99, 28.4), s=(5.4, 4.6, 4.2)), "img"))
    for j, r in enumerate((25, 36, 48, 60, 72.5, 85)):
        P = []
        for i in range(n):
            a0, a1 = A[i], A[(i + 1) % n] + (TAU if i == n - 1 else 0)
            for u in np.linspace(0, 1, 6, endpoint=False):
                rr = r * (1 - .10 * math.sin(math.pi * u)) + (1.2 * math.sin(i * 2.1 + j))
                a = a0 + (a1 - a0) * u
                P.append((math.cos(a) * rr, math.sin(a) * rr, zt(rr) + .4 - .8 * math.sin(math.pi * u)))
        P = np.array(P)
        o.append(mode(teinte(tube(np.r_[P, P[:1]], [1.75] * (len(P) + 1), 6, M["soiev"]), .5 + .1 * (j % 2)), "img"))
        o.append(mode(boyau(P[::3], 1.9, 3, "soiev", True), "lo"))
    # Nombril tisse, trois vagues concentriques qui disent "saute"
    m = 96
    r, a = np.meshgrid(np.linspace(.5, 24, 34), np.arange(m) / m * TAU, indexing="ij")
    z = 15.6 + 2.6 * np.cos(r / 24 * math.pi / 2) + .8 * np.cos(r * .95) + .35 * np.sin(a * 24 + np.floor(r / 3) * 1.6)
    q = nappe(np.stack([np.cos(a) * r, np.sin(a) * r, z], -1), "soiev", boucle=True, t=.55 + .4 * np.cos(r * .95))
    if getN(q)[:, 2].mean() < 0:
        q.data.flip_normals()
    apply_mod(q, "SOLIDIFY", thickness=3.0, offset=-1)
    o.append(mode(q, "fin"))
    livre(o, "Ressort", (240, 240, 34), 3900, 1024, .86, cible=(0, 0, 8), dist=560, el=40, maille=1.3)


# ================================================================== Coutures de l'ile
def anneau_os(o, p, n, R, r, seed, mat="os", lo=True):
    """Oeillet geant autour d'un trou de couture : bague d'os ou d'argent, trou noir."""
    p, n = np.asarray(p, float), np.asarray(n, float)
    n = n / np.linalg.norm(n)
    a = np.arange(48) / 48 * TAU
    q = boyau(np.stack([np.cos(a) * R, np.sin(a) * R, 0 * a], 1), r, 12, mat, True)
    P = getV(q)
    setV(q, P * (1, 1, .8) + getN(q) * (fbm(P / 9 + seed, 3, seed) * r * .30 + .10 * r * np.sin(np.arctan2(P[:, 1], P[:, 0]) * 14))[:, None])
    o.append(mode(teinte(aligne(q, p, p + n), .6), "img" if lo else "fin"))
    if lo:
        a = np.arange(9) / 9 * TAU
        o.append(mode(aligne(boyau(np.stack([np.cos(a) * R, np.sin(a) * R, 0 * a], 1), r * 1.05, 3, mat, True), p, p + n), "lo"))
    q = lathe([(.01, 0), (R, 0)], 20, M["void"], cap=False)
    if getN(q)[:, 2].mean() < 0:
        q.data.flip_normals()
    o.append(mode(aligne(q, p - n * r * .1, p + n), "img"))


def crete(g, v, o):
    """Deux levres de roche litee face a face : la chaude devant (+X), la froide derriere, plus haute. Bouts francs a +-206."""
    for lev, (mat, niv, xe, xi) in enumerate((("rocc", (-42, 48, 112, 168), (120, 108, 96), 17), ("rocf", (-42, 58, 138, 214), (-120, -110, -98), -17))):
        for k, (z0, z1) in enumerate(zip(niv, niv[1:])):
            J = {0: (-206, -92, 30, 206), 1: (-206, -40, 84, 206), 2: (-206, -118, -8, 118, 206)}[(k + v + lev) % 3]
            for i, (a, b) in enumerate(zip(J, J[1:])):
                e = xe[k] + g.uniform(-7, 3) * np.sign(xe[k])
                w = abs(e - xi) + 4
                q = banc(w * 1.03, (b - a) * 1.12, (z1 - z0) * 1.16, 4000 + v * 100 + lev * 40 + k * 9 + i, mat, 17, 9)
                bout = abs(a) == 206 or abs(b) == 206
                place(q, ((e + xi) / 2, (a + b) / 2, (z0 + z1) / 2), (g.normal() * 1.2, g.normal() * 1.4, 0 if bout else g.normal() * 5))
                P = getV(q)
                P[:, 1] = np.clip(P[:, 1], -208, 208)
                m = sstep(150, 200, np.abs(P[:, 1]))         # aux bouts, tous les modules ont la meme epaisseur et la meme hauteur
                P[:, 2] = np.where(P[:, 2] > z1 - 14, P[:, 2] * (1 - m) + (z1 + 1.0) * m, P[:, 2]) if k == 2 else P[:, 2]
                P[:, 0] = np.clip(P[:, 0], *(sorted((xi * .6, xe[k] * 1.03))))
                setV(q, P)
                o.append(q)


def couture(v):
    """Crete de roche fendue en deux et recousue, 260 (X) x 420 (Y) x 250, a poser tous les 400. 0 : points obliques. 1 : points croises. 2 : un point a casse, une agrafe d'os le remplace."""
    debut()
    g = rng(4000 + v)
    o = []
    crete(g, v, o)
    # Lumiere de soie au fond de la faille
    y = np.linspace(-208, 208, 60)
    X = np.stack([np.stack([-19 + 0 * y, y, 0 * y + 104 + 6 * np.sin(y / 31)], 1), np.stack([0 * y, y, 118 + 5 * np.sin(y / 17)], 1), np.stack([19 + 0 * y, y, 100 + 6 * np.sin(y / 23 + 1)], 1)], 0)
    q = nappe(X, "soiev", t=.5)
    if getN(q)[:, 2].mean() < 0:
        q.data.flip_normals()
    o.append(mode(q, "peau"))
    o.append(mode(boite(-30, 30, -206, 206, -30, 100), "masse"))
    for i in range(9):                                       # eclats tombes au pied et dans la faille
        s = g.uniform(16, 44)
        sg = 1 if i % 3 else -1
        o.append(place(banc(s * 1.2, s, s * .8, 4050 + i + v * 20, "rocc" if sg > 0 else "rocf", 8, 7), (sg * g.uniform(90, 102), g.uniform(-150, 150), s * .16), tuple(g.normal(0, 14, 3) + (0, 0, g.uniform(0, 360)))))
    pe = Peau([q for q in o if q.get("m", "peau") == "peau" and "banc" not in q.name])
    ici = lambda x, y, z: pe.pres((x, y, z))[0]

    def point(y0, y1, seed, R=9.5, mat="soie", casse=0):
        a, b = ici(66, y0, 260), ici(-64, y1, 300)
        L = [a - (0, 0, 16), a + (3, 0, 6), a + (-10, 0, 21), (a + b) / 2 + (6, 0, 30 if not casse else 12), b + (12, 0, 24), b + (-3, 0, 7), b - (0, 0, 16)]
        for p in (a, b):
            anneau_os(o, p + (0, 0, 2.5), (0, 0, 1), 17, 5.2, seed)
        if not casse:
            cable(o, echine(L, 50), R, seed, mat, 3, 44, 6, .9, .5, seg=14, t=.6)
        else:                                                # rompu : chaque bout retombe, effiloche
            for p, sg in ((a, 1), (b, -1)):
                K = [p - (0, 0, 16), p + (sg * 2, 0, 8), p + (-sg * 14, 6, 20), p + (-sg * 34, 14, 6), p + (-sg * 43, 18, -34)]
                S = echine(K, 34)
                cable(o, S, np.interp(np.linspace(0, 1, 34), [0, .8, 1], [R, R, R * .62]), seed + (sg > 0), mat, 3, 44, 7, .10, .5, seg=14, t=.5)
                for j in range(5):
                    e = S[-1]
                    d = g.normal(0, 7, 3)
                    fil(o, echine([e, e + d * .6 - (0, 0, 9), e + d * 1.4 - (0, 0, 24 + g.uniform(0, 12))], 8), np.linspace(2.0, .8, 8), mat, 3, .5)
    if v == 0:
        for i, yy in enumerate((-150, -50, 50, 150)):
            point(yy - 17, yy + 17, 4100 + i * 7)
    elif v == 1:
        for i, yy in enumerate((-150, 0, 150)):
            point(yy - 27, yy + 27, 4130 + i * 7)
            point(yy + 27, yy - 27, 4133 + i * 7)
    else:
        point(-167, -133, 4160)
        point(-52, -30, 4167, casse=1)
        point(133, 167, 4174)
        # Agrafe d'os serree d'argent, plantee en travers
        a, b = ici(72, 52, 260), ici(-66, 46, 300)
        K = [a - (0, 0, 26), a + (4, 0, 12), a + (-12, 0, 32), (a + b) / 2 + (8, 0, 40), b + (14, 0, 30), b + (-2, 0, 10), b - (0, 0, 26)]
        S = echine(K, 40)
        q = latte(S, 25, 15, 4180, "os", (0, 1, 0), usure=1.3)
        o.append(mode(q, "fin"))
        for i in (9, 20, 30):
            T = S[i + 1] - S[i - 1]
            o.append(mode(aligne(taille(18, 28, 8, 4181 + i, M["argent"], 8, 2.4, 0, .1), S[i] - T * .8, S[i] + T), "fin"))
        for i in range(2):                                   # aiguille cassee laissee dans la faille
            pass
    # Fils fins qui pendent des levres, toile dans la faille
    for i in range(8):
        yy = -180 + i * 51 + g.normal() * 9
        a, b = np.array((19.0, yy, 150 + g.uniform(-12, 18))), np.array((-19.0, yy + g.normal() * 26, 168 + g.uniform(-16, 30)))
        fil(o, echine([a, (a + b) / 2 - (0, 0, 7), b], 9), 1.7, "soiev", 3, .4)
    livre(o, "Couture%d" % v, (260, 420, 250), 5000, 2048, .62, cale=False, cible=(0, 0, 92), dist=960, az=-34, el=34, maille=3.0, saillie=8)


def fil_geant():
    """Un seul point de couture : cable de soie torsadee en arche, plante des deux cotes. 90 (X) x 640 (Y) x 330."""
    debut()
    g = rng(4300)
    o = []
    K = [(0, -286, -40), (0, -285, 30), (0, -268, 128), (0, -214, 224), (0, -118, 288), (0, 0, 304), (0, 118, 288), (0, 214, 224), (0, 268, 128), (0, 285, 30), (0, 286, -40)]
    S = echine(K, 120)
    S[:, 0] += 3 * np.sin(np.linspace(0, TAU, 120))
    cable(o, S, 24.5, 4301, "soie", 3, 150, 9, .05, .9, seg=26, t=.5)
    # Une ame lumineuse court dans le creux des torons, des fils ont lache
    P = repart(S, 160)
    T, A, B_ = repere(P)
    L = longueur(P)
    for k in range(3):
        a = L / 150 * TAU + k * TAU / 3 + TAU / 6
        q = P + (A * np.cos(a)[:, None] + B_ * np.sin(a)[:, None]) * 18.5
        o.append(mode(teinte(tube(q, [3.4] * 160, 7, M["soiev"]), .6), "img"))
    for i, c in enumerate((34, 61, 96, 118)):                # tours de reparation
        t = np.linspace(0, 4.4 * TAU, 80)
        j = c + t / t[-1] * 7
        p = np.stack([np.interp(j, np.arange(160), P[:, k]) for k in range(3)], 1)
        x, y = (np.stack([np.interp(j, np.arange(160), Q[:, k]) for k in range(3)], 1) for Q in (A, B_))
        p = p + (x * np.cos(t)[:, None] + y * np.sin(t)[:, None]) * 26.4
        o.append(mode(teinte(tube(p, [2.8] * 80, 6, M["cuirs" if i % 2 else "soie"]), .75), "img"))
        o.append(mode(boyau(P[c:c + 8:7], 27.5, 9, "soie"), "lo"))
        e = p[-1]
        fil(o, echine([e, e + (12, 6, -16), e + (16, 10, -44 - 8 * i)], 9), np.linspace(2.4, 1.1, 9), "soie", 3, .5)
    for s in (-1, 1):                                        # pieds : terre soulevee, bague d'os, pierres cousues au sol
        c = np.array((0, s * 285.0, 0))
        n, m = 16, 64
        r, a = np.meshgrid(np.linspace(0, 1, n), np.arange(m) / m * TAU, indexing="ij")
        R = 22 + 21 * r * (1 + .10 * np.cos(a * 5 + s))
        z = np.interp(r, [0, .18, .5, 1], [4, 15, 11, -8]) + 3 * fbm(np.stack([np.cos(a) * R / 14, np.sin(a) * R / 14, 0 * r + s], -1).reshape(-1, 3), 4, 3).reshape(r.shape)
        q = nappe(np.stack([np.cos(a) * R + c[0], np.sin(a) * R * .8 + c[1], z], -1), "terre", boucle=True, t=.5)
        if getN(q)[:, 2].mean() < 0:
            q.data.flip_normals()
        o.append(mode(q, "fin"))
        anneau_os(o, c + (0, 0, 14), (0, -s * .10, 1), 29, 6.4, 4320 + s)
        for i in range(9):
            a = i * TAU / 9 + g.normal() * .12
            w = g.uniform(17, 27)
            q = banc(w * 1.2, w * .9, w * 1.1, 4330 + i + 20 * (s > 0), ("rocf", "rocc")[i % 2], 9, 8)
            o.append(mode(place(q, (c[0] + math.cos(a) * 33, c[1] + math.sin(a) * 23, w * .16), (g.normal() * 8, 22 + g.normal() * 8, math.degrees(a))), "fin"))
        for i in range(3):                                   # petits points qui retiennent la terre
            a = (.5, 2.6, 4.1)[i] + s
            p = c + np.array((math.cos(a) * 36, math.sin(a) * 24, 4))
            d = np.array((-math.sin(a), math.cos(a) * .7, 0)) * 11
            fil(o, echine([p - d - (0, 0, 8), p - d * .8 + (0, 0, 6), p + (0, 0, 10), p + d * .8 + (0, 0, 6), p + d - (0, 0, 8)], 12), 2.4, "soie", 4, .3)
    livre(o, "Fil", (90, 640, 330), 2600, 1024, .5, cible=(0, 0, 140), dist=1350, az=-34, el=28, saillie=7)


def aiguille_geante():
    """Aiguille de la Tisseuse plantee dans la roche : pointe d'argent, fut d'os grave, chas en haut ou pend un fil. 160 x 160 x 900."""
    debut()
    g = rng(4400)
    o = []
    # Tete a chas, sculptee par volumes : pincee, ouverte, rainuree
    v = Vol((-36, -70, 630), (36, 70, 906), 2.0)
    w = np.interp(v.Z, [630, 680, 745, 800, 850, 884, 899], [25, 32, 52, 58, 50, 31, 8])
    e = np.interp(v.Z, [630, 700, 780, 850, 899], [25, 23, 21, 18, 9])
    F = (np.sqrt((v.Y / w) ** 2 + (v.X / e) ** 2) - 1) * np.minimum(w, e)
    ch = (np.sqrt((v.Y / 29) ** 2 + (np.clip(np.abs(v.Z - 797) - 27, 0, 999) / 29) ** 2) - 1) * 29
    F = smax(F, -ch, 4)
    F = smax(F, -(np.sqrt((v.Y / 7) ** 2 + ((np.abs(v.X) - 26) / 10) ** 2) - 1) * 7 - np.clip(np.abs(v.Z - 694) - 34, 0, 99), 2)       # rainure sous le chas
    o.append(sculpte(v, F, "argent", 4401, 16000, .5, 14, .55))
    # Fut : argent, collier, os torsade d'un filet d'argent
    prof = [(-60, 4), (20, 24), (90, 32.5), (210, 34), (236, 32)]
    z = np.linspace(-60, 236, 60)
    q = lathe([(np.interp(k, [p[0] for p in prof], [p[1] for p in prof]), k) for k in z], 32, M["argent"])
    P = getV(q)
    setV(q, P + getN(q) * (fbm(P / 26, 3, 3) * 1.4 - 1.6 * np.clip(np.sin(P[:, 2] / 9 + np.arctan2(P[:, 1], P[:, 0]) * 2) - .8, 0, 1) * 4)[:, None])
    o.append(mode(q, "fin"))
    q["p"] = 1
    z = np.linspace(236, 664, 150)
    r = np.interp(z, [236, 300, 560, 664], [32, 33.5, 30, 27.5])
    q = lathe(list(zip(r, z)), 44, M["os"])
    P = getV(q)
    a = np.arctan2(P[:, 1], P[:, 0])
    sp = np.abs(np.mod(P[:, 2] / 118 - a / TAU, 1) - .5) * 2
    setV(q, P + getN(q) * (-3.4 * sstep(.10, .03, sp) + 1.6 * sstep(.20, .12, sp) * sstep(.08, .12, sp) + fbm(P / (15, 15, 60), 4, 5) * 2.0 - 2.0 * np.clip(fbm(P / (9, 9, 90) + 3, 3, 8, ridged=True) - .7, 0, 1) * 5)[:, None])
    o.append(mode(q, "fin"))
    t = np.linspace(236, 664, 170)                           # filet d'argent dans la gorge
    a = (t / 118 - .5) * TAU
    rr = np.interp(t, [236, 300, 560, 664], [32, 33.5, 30, 27.5]) - 1.2
    o.append(mode(tube(np.stack([np.cos(a) * rr, np.sin(a) * rr, t], 1), [2.3] * 170, 7, M["soiev"]), "img"))
    for zz, R, h in ((228, 37, 24), (650, 32, 25), (440, 35.5, 15)):
        o.append(mode(lathe([(R * .8, zz - h / 2), (R, zz - h / 2 + 2), (R * 1.10, zz - h * .22), (R * 1.02, zz), (R * 1.10, zz + h * .22), (R, zz + h / 2 - 2), (R * .8, zz + h / 2)], 30, M["laiton" if zz == 440 else "argent"], cap=False), "fin"))
    # Le fil : passe dans le chas, un bout pend, l'autre descend jusqu'au sol et s'y love
    K = [(-32, 30, 452), (-36, 24, 560), (-32, 14, 690), (-25, 3, 768), (0, 0, 777), (25, -4, 768), (35, -12, 690), (40, -22, 520), (43, -30, 320), (46, -36, 130), (50, -40, 40), (58, -30, 13)]
    q = np.linspace(-.5, 1.15 * TAU, 40)
    lov = [(math.cos(k) * (66 - 3 * i / 10) * 1.0, math.sin(k) * (66 - 3 * i / 10), 12 + 3.0 * math.sin(k * 3)) for i, k in enumerate(q)][3:]
    S = np.concatenate([echine(K, 110), echine(lov, 50)[2:]])
    cable(o, S, 6.6, 4420, "soie", 3, 34, 5, .5, .4, seg=10, t=.6)
    for i in range(6):                                       # bout effiloche
        d = g.normal(0, 5, 3)
        fil(o, echine([(-32, 30, 456), (-32 + d[0] * .6, 30 + d[1] * .6, 432), (-32 + d[0] * 1.5, 30 + d[1] * 1.5, 404 + d[2] * 2)], 7), np.linspace(2.4, .9, 7), "soie", 3, .5)
    q = np.linspace(0, 3.2 * TAU, 70)                        # tours serres autour du fut
    cable(o, np.stack([np.cos(q) * 35, np.sin(q) * 35, 560 + q * 1.9], 1), 4.6, 4430, "soiev", 2, 24, 5, .35, t=.6)
    pose(o, (0, 0, 0), (2.2, 2.8, 0))
    # Roche fendue par le choc
    for i in range(9):
        a = i * TAU / 9 + g.normal() * .10
        s = g.uniform(40, 58)
        q = banc(s * 1.05, s * 1.0, s * 1.35, 4440 + i, ("rocf", "rocc", "sd")[i % 3], 13, 9)
        o.append(place(q, (math.cos(a) * 49, math.sin(a) * 49, s * .10), (g.normal() * 5, 20 + g.normal() * 7, math.degrees(a))))
    o.append(place(taille(70, 70, 44, 4455, M["sd"], 7, 5, 0), (0, 0, -40)))
    o.append(mode(teinte(place(ico(3, M["soiev"]), (0, 0, 14), s=(33, 33, 9)), .5), "peau"))
    for i in range(5):
        s = g.uniform(8, 16)
        a = g.uniform(0, TAU)
        o.append(place(caillou(s * 1.2, s, s * .8, 4460 + i, "rocc", 12, 2), (math.cos(a) * 70, math.sin(a) * 70, 2), tuple(g.uniform(-30, 30, 3))))
    livre(o, "Aiguille", (160, 160, 900), 5200, 2048, .30, cible=(0, 0, 430), dist=1850, az=-30, el=16, maille=2.2, saillie=3.6)


# ================================================================== Centre de l'ile : l'autel de la Tisseuse
def prisme(o, a, b, ra, rb, seed, mat="mid", n=6, ventre=.18, plat=.8, x=(0, 0, 1)):
    """Segment de patte taille dans la pierre : fuseau a pans, arete dessus."""
    g = rng(seed)
    a, b = np.asarray(a, float), np.asarray(b, float)
    L = np.linalg.norm(b - a)
    P = []
    for t, k in ((0, .72), (.10, 1.0), (.45, 1 + ventre), (.86, 1.0), (1, .70)):
        r = (ra + (rb - ra) * t) * k
        q = np.arange(n) / n * TAU
        rr = r * g.uniform(.94, 1.05, n)
        P += list(zip(np.cos(q) * rr, np.sin(q) * rr * plat, np.full(n, t * L)))
    q = enveloppe(P, mat)
    bb = bmesh.new()
    bb.from_mesh(q.data)
    bmesh.ops.bevel(bb, geom=bb.edges[:], offset=min(ra, rb) * .10, segments=1, affect="EDGES")
    bmesh.ops.triangulate(bb, faces=[f for f in bb.faces if len(f.verts) > 4])
    bmesh.ops.subdivide_edges(bb, edges=[e for e in bb.edges if e.calc_length() > L * .10], cuts=3, use_grid_fill=True)
    bb.to_mesh(q.data)
    bb.free()
    V = getV(q)
    setV(q, V + getN(q) * (fbm(V / 15 + seed, 4, seed) * 1.6 - 3 * np.clip(fbm(V / 26 + 7, 3, seed + 5, ridged=True) - .62, 0, 1) * 3)[:, None])
    net(q, 26)
    o.append(teinte(aligne(q, a, b, x), g.uniform(.35, .75)))
    return q


def noeud_():
    """Autel de la Tisseuse : araignee de pierre au ventre de bobine, dressee sur un plateau grave d'une toile lumineuse. Diametre 900, haut 620."""
    debut()
    g = rng(4500)
    o = []
    # Plateau : deux marches rondes, sol grave
    for q in KC.A_.assise(330, 449, -40, 24, 26, ("mid", "sd", "mid", "st"), 4501, 0, 360, b=7, n=11, eclats=1.6):
        o.append(vecu(q, len(o), 1.4, .006, .1, 1.8, (10, 26)))
    for q in KC.A_.assise(268, 372, 6, 50, 22, ("st", "mid", "st"), 4540, 0, 360, .5, b=7, n=12, eclats=1.6):
        o.append(vecu(q, len(o), 1.0, .005, .06, 1.8, (10, 24)))
    o.append(place(lathe([(.01, 0), (270, 0), (270, 6), (.01, 6)], 90, M["sd"]), (0, 0, 42)))
    ANG = [math.radians(a) for a in (26, 66, 112, 154, -154, -112, -66, -26)]
    for i in range(16):                                      # dallage rayonnant entre les fils
        for r0, r1 in ((70, 138), (140, 204), (206, 268)):
            q = courbe(r0, r1, i * 22.5 + 1.2, i * 22.5 + 21.3, 30, 51 + g.uniform(-.8, .8), ("mid", "sd", "st")[int(g.integers(3))], 4570 + i * 3 + int(r0), 8, 3, .6, .6)
            if q:
                o.append(q)
    # Toile de soie incrustee dans le sol
    A = [i * TAU / 16 for i in range(16)]
    for i, a in enumerate(A):
        c, s = math.cos(a), math.sin(a)
        r = np.linspace(64, 332, 14)
        z = np.where(r < 270, 51.4, 52.4)
        fil(o, np.stack([c * r, s * r, z], 1), 3.2 if i % 2 else 4.2, "soiev", 3, .3, t=.6)
    for j, rr in enumerate((104, 139, 172, 205, 238, 270)):
        P = []
        for i in range(16):
            for u in np.linspace(0, 1, 6, endpoint=False):
                r = rr * (1 - .085 * math.sin(math.pi * u))
                P.append((math.cos(A[i] + u * TAU / 16) * r, math.sin(A[i] + u * TAU / 16) * r, 51.2))
        P = np.array(P)
        o.append(mode(teinte(tube(np.r_[P, P[:1]], [2.5] * (len(P) + 1), 6, M["soiev"]), .55), "img"))
        o.append(mode(boyau(P[::3], 2.7, 3, "soiev", True), "lo"))
    # Autel : tambour de pierre, cocon lumineux entre les pattes
    o += [q for q in KC.A_.assise(20, 74, 46, 92, 7, ("st", "mid"), 4640, 0, 360, b=5, n=11, eclats=1.2) if q]
    o += [q for q in KC.A_.assise(20, 84, 90, 106, 8, ("st",), 4650, 0, 360, .5, b=5, n=11, eclats=1.2) if q]
    mode([q for q in o if q and q.get("m", "peau") == "peau"], "img")          # marches et tambour : disques francs faits a la main
    o.append(mode(lathe([(446, -40), (446, 22), (443, 24.5), (372, 24.5), (372, 48), (369, 51), (.01, 51)], 44, M["mid"], cap=False), "lo"))
    o.append(mode(lathe([(75, 46), (75, 91), (85, 92), (85, 106), (.01, 107)], 16, M["mid"], cap=False), "lo"))
    q = ico(5, M["soiev"], "cocon")
    D_ = getV(q)
    f = soieries(46, 4660, 5.0, .07, .8)
    setV(q, D_ * (44, 44, 62) * (1 - .16 * np.clip(D_[:, 2:3], 0, 1)) + D_ * f(D_)[:, None] + (0, 0, 160))
    set_col(q, "tint", np.clip(.15 + .17 * f(D_), 0, 1).astype(np.float32))
    o.append(q)
    for i in range(7):
        a = i * TAU / 7 + .2
        c, s = math.cos(a), math.sin(a)
        cable(o, echine([(c * 34, s * 34, 196), (c * 52, s * 52, 150), (c * 70, s * 70, 110), (c * 78, s * 78, 104)], 18), 3.4, 4665 + i, "soie", 2, 16, 4, .3)
    # Corps : plastron de pierre, carene, yeux, crochets
    B = np.array((40, 0, 352.0))
    v = Vol((-60, -86, 280), (150, 86, 430), 2.4)
    F = ell((45, 0, 352), (84, 66, 46))[0](v.X, v.Y, v.Z)
    F = smin(F, ell((108, 0, 346), (40, 44, 34))[0](v.X, v.Y, v.Z), 10)
    F = F * 1.0
    for n_, d_ in (((.45, 0, .89), 385), ((.72, .5, .48), 290), ((.72, -.5, .48), 290), ((0, .72, .69), 288), ((0, -.72, .69), 288), ((-.5, .5, .7), 257), ((-.5, -.5, .7), 257), ((0, .8, -.6), -160), ((0, -.8, -.6), -160), ((1, 0, -.12), 100)):
        F = np.maximum(F, plan(v, n_, d_ if d_ > 0 else d_))
    F = smax(F, -(np.abs(v.Y) - 3 + 0 * v.X + np.clip(v.X - 60, 0, 99) * .2) - 0 * v.Z - 99, 1)
    o.append(sculpte(v, F, "st", 4670, 16000, 1.2, 15, .7))
    pe = Peau([o[-1]])
    for sg in (-1, 1):                                       # huit yeux
        for i, (x, y, z, r) in enumerate(((150, 13, 366, 9.5), (142, 31, 366, 7.0), (134, 20, 388, 6.4), (118, 38, 380, 5.4))):
            p, n = pe.pres((x, sg * y, z))
            o.append(mode(teinte(place(ico(3, M["soiev"]), tuple(p + n * r * .15), s=r), .9), "fin"))
            q = np.linspace(0, TAU, 25)
            o.append(mode(aligne(tube(np.stack([np.cos(q) * r * 1.12, np.sin(q) * r * 1.12, 0 * q], 1), [r * .24] * 25, 6, M["laiton"]), p, p + n), "img"))
        K = [(138, sg * 18, 338), (160, sg * 22, 326), (168, sg * 20, 296), (158, sg * 12, 262)]
        q = prisme(o, K[0], K[2], 17, 13, 4680 + sg, "mid", 6, .2, .9)
        o += mode(horn(K[1:], 11, 1.0, M["argent"], 22, 0, 10), "fin")
        # palpes
        o.append(mode(latte(echine([(120, sg * 40, 338), (168, sg * 58, 356), (196, sg * 50, 318), (200, sg * 40, 272)], 20), 12, 14, 4684 + sg, "mid", (0, 1, 0)), "fin"))
    # Plaques gravees sur le dos : filets de laiton
    for k in range(3):
        L = []
        for u in np.linspace(-1, 1, 21):
            p, n = pe.pres((86 - k * 34 - 18 * abs(u) ** 1.6, u * (46 + 6 * k), 430))
            L.append(p + n * .8)
        o.append(mode(tube(np.array(L), [2.6] * 21, 6, M["laiton"]), "img"))
    # Ventre : bobine geante inclinee, soie vive ; joues d'os et de laiton
    Lb, Rb = 236.0, 128.0
    ax0, ax1 = np.array((-18.0, 0, 372)), None
    d = np.array((-math.cos(math.radians(43)), 0, math.sin(math.radians(43))))
    ax1 = ax0 + d * Lb
    n, m = 90, 96
    s_, a = np.meshgrid(np.linspace(0, 1, n), np.arange(m) / m * TAU, indexing="ij")
    prf = np.interp(s_, [0, .06, .14, .30, .5, .7, .86, .94, 1], [.42, .60, .80, .95, 1.0, .95, .80, .62, .46]) * Rb
    r = prf + 3.6 * np.sin((s_ * 25 + a / TAU) * TAU) + 1.6 * np.sin((s_ * 9 - a / TAU * 3) * TAU) + 2.4 * fbm(np.stack([np.cos(a) * 2, np.sin(a) * 2, s_ * 5], -1).reshape(-1, 3), 3, 6).reshape(a.shape)
    ventre = nappe(np.stack([np.cos(a) * r, np.sin(a) * r, s_ * Lb], -1), "soie", boucle=True, t=.35 + .3 * np.sin((s_ * 25 + a / TAU) * TAU))
    bandes = ((s_ > .30) & (s_ < .40)) | ((s_ > .60) & (s_ < .70)) | ((s_ > .47) & (s_ < .53))
    ventre.data.materials.append(M["soiev"])
    ventre.data.polygons.foreach_set("material_index", bandes[:-1].astype(np.int32).reshape(-1))
    L = [dehors(ventre, (0, 0, Lb / 2))]
    for z0, sg in ((8, 1), (Lb - 8, -1)):                    # joues
        q = lathe([(.01, -13), (74, -13), (86, -8), (90, 0), (86, 8), (74, 13), (.01, 13)], 48, M["st"])
        P = getV(q)
        aa = np.arctan2(P[:, 1], P[:, 0])
        P[:, :2] *= (1 + .045 * np.cos(aa * 8))[:, None]
        setV(q, P)
        L.append(place(net(q, 35), (0, 0, z0)))
        L += mode([place(k, (0, 0, z0)) for k in gold_ring(80, -4, 8, 4, 0, "laiton", 48)], "img")
    for k in range(8):                                       # cotes d'os qui serrent la bobine
        b = k * TAU / 8 + TAU / 16
        t = np.linspace(0, 1, 26)
        R_ = np.interp(t, [0, .06, .14, .30, .5, .7, .86, .94, 1], [.70, .74, .86, 1.0, 1.05, 1.0, .86, .74, .70]) * (Rb + 3)
        L.append(mode(latte(np.stack([np.cos(b) * R_, np.sin(b) * R_, t * Lb], 1), 13, 11, 4700 + k, "os", (-math.sin(b), math.cos(b), 0), usure=.8), "fin"))
    L.append(mode(lathe([(.01, Lb), (34, Lb), (38, Lb + 5), (30, Lb + 12), (16, Lb + 16), (13, Lb + 30), (6, Lb + 44), (.2, Lb + 58)], 12, M["laiton"], smooth=False), "fin"))
    for q in L:
        aligne(q, ax0, ax1, (0, 1, 0))
    o += L
    # Pattes : hanche, femur, bobine au genou, tibia, dard d'argent plante dans la marche
    for i, a in enumerate(ANG):
        c, s = math.cos(a), math.sin(a)
        lat = (-s, c, 0)
        h = np.array((30 + c * 58, s * 56, 348))
        av = abs(math.degrees(a)) < 40
        kn = np.array((c * (222 if not av else 214), s * 226, (482, 508, 500, 470)[min(i, 7 - i)] - (18 if av else 0)))
        ch = np.array((c * 330, s * 330, 214.0))
        pt = np.array((c * 392, s * 392, 20.0))
        prisme(o, h, kn, 27, 21, 4720 + i * 5, ("mid", "st")[i % 2], 6, .14, .85, lat)
        prisme(o, kn + (ch - kn) * .06, ch, 21, 15, 4721 + i * 5, ("st", "mid")[i % 2], 6, .14, .85, lat)
        o += mode(horn([ch - (kn - ch) * .05, (ch + pt) / 2 + np.array((c, s, 0)) * 12, pt], 15, 2.0, M["argent"], 26, 0, 10), "fin")
        for q in bobine(31, 56, 4760 + i, "laiton", ("soiev", "soie")[i % 2], .74, 4.6, seg=26):       # genou
            o.append(mode(aligne(q, kn - np.array(lat) * 28, kn + np.array(lat) * 28), "fin"))
        for p, R_ in ((h + (kn - h) * .05, 31), (ch, 19)):
            o.append(mode(aligne(lathe([(R_ * .7, -8), (R_ * .95, -7), (R_ * 1.08, -2), (R_ * 1.08, 2), (R_ * .95, 7), (R_ * .7, 8)], 18, M["laiton"], cap=False), p, p + (kn - h if R_ > 25 else ch - kn)), "fin"))
        b0 = pt + (-c * 6, -s * 6, 14)                       # sabot : pierre cousue
        o.append(place(taille(50, 46, 20, 4780 + i, M["st"], 10, 5, 1.4), (c * 392, s * 392, 20), (0, 0, math.degrees(a))))
        q = np.linspace(0, 2.2 * TAU, 40)
        cable(o, np.stack([pt[0] - c * 5 + np.cos(q) * 11, pt[1] - s * 5 + np.sin(q) * 11, 40 + q * 1.1], 1), 3.4, 4790 + i, "soiev", 2, 15, 4, .5)
    # Fils tendus : du ventre au bord du plateau
    for i, a in enumerate((math.radians(133), math.radians(180), math.radians(-133), math.radians(90), math.radians(-90))):
        c, s = math.cos(a), math.sin(a)
        p = ax0 + d * Lb * (.95 if abs(c) > .1 else .55) + (0, s * (70 if abs(c) > .1 else 120), 0)
        e = np.array((c * 418, s * 418, 22))
        cable(o, echine([p, (p + e) / 2 - (0, 0, 26), e], 30), 4.6, 4800 + i, "soie", 3, 26, 5, .2)
        anneau_os(o, e + (0, 0, 3), (0, 0, 1), 12, 4, 4810 + i)
    # Bobines des royaumes, une par fil de couleur
    for i, m_ in enumerate(("petro", "vin", "ocre", "filor", "bache", "eauv", "soie", "vert")):
        a = math.radians(i * 45 + 2)
        h_ = (74, 58, 66, 80)[i % 4]
        o += mode(pose(bobine(27 + 3 * (i % 3), h_, 4820 + i, ("boisc", "os")[i % 2], m_, .76, 5, seg=28), (math.cos(a) * 407, math.sin(a) * 407, 22), (g.normal() * 3, g.normal() * 3, 0)), "fin")
    for i in range(18):                                      # bougies d'offrande
        a = g.uniform(-1.1, 1.1) if i < 12 else g.uniform(0, TAU)
        r = 348 + g.normal() * 9
        o += mode(H.bougie((math.cos(a) * r, math.sin(a) * r, 51), g.uniform(4.4, 6.4), g.uniform(12, 30), 4840 + i, True), "fin")
    mode([q for q in o if q and q.get("m", "peau") == "peau"], "fin")
    livre(o, "Noeud", (900, 900, 620), 19000, 2048, 0, cible=(0, 0, 230), dist=1950, az=-30, el=30, saillie=5)


def pierrelevee():
    """Cercle de quatre pierres levees liees par la soie, signe de la toile qui luit. Diametre 400, haut 380."""
    debut()
    U.M["rune"] = U.M["soiev"]
    synchro()
    g = rng(4900)
    o = []
    for r0, r1, z, nb, sd in ((118, 198, 10, 15, 1), (52, 120, 16, 9, 2)):
        for q in KC.A_.assise(r0, r1, -40, z, nb, ("mid", "sd", "mid", "mou"), 4900 + sd * 30, 0, 360, .3 * sd, b=6, n=9, eclats=1.6):
            if q:
                o.append(vecu(q, len(o), 3.0, .020, .3, 2.0, (9, 24)))
    o.append(place(lathe([(.01, 0), (192, 0), (192, 4), (.01, 6)], 40, M["terre"]), (0, 0, 2)))
    i0 = len(o)
    DEF = ((-16, 4, 150, 82, 380, 1, 0, 0), (64, 118, 104, 58, 238, 2, 24, 9), (72, -112, 112, 62, 286, 3, -22, -7), (-104, -98, 92, 56, 190, 5, -130, 12), (-98, 112, 84, 52, 150, 6, 140, -8))
    T = []
    for i, (x, y, L, ep, h, sd, az, gi) in enumerate(DEF):
        S = KV.stele(L, ep, h, 4920 + sd, (1, 0, 2, 1, 0)[i], 16000 if i == 0 else 9000)
        KV.courbure(S, h, 16 if i else 10)
        sf = Peau([S[0]])                                    # les traits de lumiere epousent la pierre
        for q in S[1:]:
            P, n_ = getV(q).astype(float), getN(q)
            for k in range(len(P)):
                t_ = sf.t.ray_cast((ep * 1.6 + 30, P[k, 1], P[k, 2]), (-1, 0, 0))
                if t_[0]:
                    P[k, 0] = t_[0][0] + .7 + 1.5 * n_[k, 0]
            setV(q, P)
        pose(S, (x, y, 0), (gi, 0, az))
        mode(S[1:], "img")
        o += S
        T.append((np.array((x, y, 0.0)), h))
    pe = Peau([q for q in o if len(q.data.vertices) > 3000])
    # Toile gravee puis tendue entre les pierres
    def sur(i, z, vers, e=6):
        p, h = T[i]
        a, n = pe.pres(p + (np.asarray(vers, float) - p) * (1, 1, 0) * .4 + (0, 0, z))
        return a + n * e * .3
    for i, j, z0, z1 in ((0, 1, 205, 178), (0, 2, 250, 216), (0, 3, 150, 140), (0, 4, 128, 116), (0, 1, 120, 90), (0, 2, 130, 100), (1, 2, 60, 74)):
        a, b = sur(i, z0, T[j][0]), sur(j, z1, T[i][0])
        cable(o, echine([a, (a + b) / 2 - (0, 0, 13), b], 24), 4.0, 4950 + i * 7 + j + z0, "soie", 3, 24, 5, .2)
    # Ligature epaisse autour de la grande pierre : le cable suit l'enveloppe convexe de la section
    V = getV(o[i0]).astype(float)
    for k, (z, m_) in enumerate(((92, "soie"), (106, "soiev"), (120, "soie"), (268, "soie"), (281, "soiev"))):
        S = sorted({(round(p[0], 1), round(p[1], 1)) for p in V[np.abs(V[:, 2] - z) < 6]})
        E_ = []
        for Q in (S, S[::-1]):                               # chaine monotone
            c = []
            for p in Q:
                while len(c) > 1 and (c[-1][0] - c[-2][0]) * (p[1] - c[-2][1]) - (c[-1][1] - c[-2][1]) * (p[0] - c[-2][0]) <= 0:
                    c.pop()
                c.append(p)
            E_ += c[:-1]
        E_ = np.array(E_ + E_[:1])
        P = repart(np.c_[E_, 0 * E_[:, 0]], 70)[:-1]
        m = P.mean(0)
        r = np.linalg.norm(P - m, axis=1)[:, None]
        P = P + (P - m) / r * 2.6
        P[:, 2] = z + 5 * np.sin(np.arctan2(P[:, 1] - m[1], P[:, 0] - m[0]) + k)
        P = (np.roll(P, 1, 0) + 2 * P + np.roll(P, -1, 0)) / 4
        cable(o, np.r_[P, P[:1]], 5.4, 4970 + k, m_, 3, 30, 5, .25)
    # Offrandes au pied
    for i, (x, y, h) in enumerate(((66, 8, 18), (74, -10, 28), (60, -22, 13), (70, 26, 11), (128, 40, 16), (134, 26, 9))):
        o += mode(H.bougie((x, y, 15), 4.4, h, 4980 + i, True), "fin")
    o += mode(pose(bobine(17, 34, 4990, "boisc", "filor", .74, 3, seg=24), (112, -26, 13)), "fin") + mode(pose(bobine(14, 28, 4991, "os", "soiev", .74, 3, seg=24), (98, 14, 27), (90, 0, 30)), "fin")
    for i, (a, l) in enumerate(((.9, 120), (2.4, 150), (4.4, 130))):
        L = []
        lierre(L, pe, (math.cos(a) * 60, math.sin(a) * 60, 150 + 40 * i), (0, .3, 1), l, 4995 + i, 15, .8, 2.0)
        o += mode(L, "img")
    livre(o, "PierreLevee", (400, 400, 380), 5000, 2048, .70, cible=(0, 0, 140), dist=1050, az=-28, el=30, maille=2.2, saillie=4.5)


# ================================================================== Outils de batiment
def boite(X0, X1, Y0, Y1, z0, z1, mat="mid"):
    """Boite legere, faces vers le dehors."""
    V = [(x, y, z) for z in (z0, z1) for x, y in ((X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1))]
    return mode(mesh("boite", V, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], M[mat], False), "lo")


def bte(L, k=.985):
    """Pieces a peu pres rectangulaires : detail dans la texture, boite orientee de 12 triangles dans le maillage."""
    out = []
    for q in L if isinstance(L, (list, tuple)) else [L]:
        if not q:
            continue
        P = getV(q).astype(float)
        me = q.data
        n = len(me.polygons)
        N_, A = np.empty(n * 3, np.float32), np.empty(n, np.float32)
        me.polygons.foreach_get("normal", N_)
        me.polygons.foreach_get("area", A)
        N_ = N_.reshape(-1, 3).astype(float)
        I = np.argsort(-A)[:60]
        c = N_[I]
        s = ((np.abs(c @ N_.T) > .985) * A[None]).sum(1)
        n1 = c[int(s.argmax())]
        w = np.flatnonzero(np.abs(N_ @ n1) < .25)
        c = N_[w[np.argsort(-A[w])[:60]]]
        n2 = c[int(((np.abs(c @ N_.T) > .985) * A[None]).sum(1).argmax())] if len(w) else np.cross(n1, (.3, .5, .8))
        n2 = n2 - n1 * (n1 @ n2)
        n2 /= np.linalg.norm(n2)
        R = np.stack([n1, n2, np.cross(n1, n2)])
        X = P @ R.T
        a, b = X.min(0), X.max(0)
        c, h = (a + b) / 2, (b - a) / 2 * k
        V = [(c + h * (x, y, z)) @ R for z in (-1, 1) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        out += [mode(q, "img"), mode(mesh("boite", V, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], me.materials[0], False), "lo")]
    return out


def bt(w, d, h, seed, mat, loc, r=(0, 0, 0), n=7, b=2.6, eclats=.8):
    """Pierre taillee posee a loc, allegee en boite."""
    return bte(place(taille(w, d, h, seed, M[mat], n, b, eclats), loc, r))


def long_cote(B, k):
    return (B[3] - B[2]) if k % 2 == 0 else (B[1] - B[0])


def murs(o, B, z1, seed, T=None, mat="noct", z0=0.0, bas=None, bl=64.0, bh=27.0, ep=9.0, manque=.004, cotes_=(0, 1, 2, 3), vol=True):
    """Parements d'appareil regulier sur les quatre faces de la boite B = (X0, X1, Y0, Y1), et son volume leger."""
    for k in cotes_:
        f = []
        briques(f, long_cote(B, k), z1, seed + k * 7, (T or {}).get(k, ()), None, z0, bl, bh, ep, mat, manque)
        o += cote(mode([q for q in f if q], "img"), k, (*B, 0))
    if vol:
        o.append(boite(*B, z0 if bas is None else bas, z1, mat))


def corniche(o, B, z, h, saillie, seed, mat="noct", dents=0, cotes_=(0, 1, 2, 3), denth=9.0):
    for k in cotes_:
        L = long_cote(B, k)
        f = bt(saillie + 14, L + 2 * saillie - .5, h, seed + k, mat, (saillie / 2 - 7, L / 2, z), n=12, b=h * .24, eclats=1.2)
        f += bt(saillie * .5 + 14, L + saillie, h * .45, seed + 5 + k, mat, (saillie * .25 - 7, L / 2, z - h * .45), n=10, b=h * .12, eclats=.6)
        if dents:
            n = int(L / dents)
            f += mode([place(taille(saillie * .8, dents * .42, denth, seed + 10 + i, M[mat], 4, 1.4, 0, .1), (saillie * .3, (i + .5) * L / n, z - h * .45 - denth * .6)) for i in range(n)], "img")
        o += cote(f, k, (*B, 0))


def baie(y, z, w, h, seed, pierre="noct", bois="prune", verre=None, arc=False, balcon=False, fronton=0, meneaux=(1, 2), volets=None, clef=True):
    """Fenetre de ville, face +X en x = 0 : vitre en retrait, chambranle, appui, linteau, balcon de fer ou fronton."""
    g = rng(seed)
    verre = verre or ("gaz" if g.random() < .60 else "vitren")
    L = [mode(ecailles([(-8, y, z + h / 2)], YY, ZZ, w, h, 2.4, seed, verre, jeu=0, ch=.1, dev=0), "img")]
    nv, nh = meneaux
    f = [madrier((-5.4, y + (i + 1) * w / (nv + 1) - w / 2, z), (-5.4, y + (i + 1) * w / (nv + 1) - w / 2, z + h), 4, 4.2 if i == nv // 2 else 3, seed + 1 + i, bois, usure=.4) for i in range(nv)]
    f += [madrier((-5.6, y - w / 2, z + h * (.34 + .36 * i if nh == 2 else (i + 1) / (nh + 1))), (-5.6, y + w / 2, z + h * (.34 + .36 * i if nh == 2 else (i + 1) / (nh + 1))), 4, 3, seed + 5 + i, bois, usure=.4) for i in range(nh)]
    f += [madrier((-4.4, y + s * (w / 2 - 2), z), (-4.4, y + s * (w / 2 - 2), z + h), 6, 5, seed + 9 + s, bois, usure=.4) for s in (-1, 1)]
    f += [madrier((-4.4, y - w / 2, zz), (-4.4, y + w / 2, zz), 6, 5, seed + 12, bois, usure=.4) for zz in (z + 2, z + h - 2)]
    L += mode(f, "img")
    for s in (-1, 1):
        L += bt(14, 10, h + 4, seed + 20 + s, pierre, (0, y + s * (w / 2 + 4), z - 2), n=6, b=2.0, eclats=.6)
    L += bt(20, w + 28, 8, seed + 23, pierre, (3, y, z - 10), n=8, b=2.2, eclats=.8)
    L += bt(17, w + 24, 13, seed + 24, pierre, (1.5, y, z + h), n=8, b=2.2, eclats=.8)
    if clef:
        L.append(mode(place(taille(23, 13, 18, seed + 25, M[pierre], 6, 2.2, .2, .2), (3, y, z + h - 2)), "img"))
    if arc:                                                  # imposte cintree : tympan de pierre
        q = np.linspace(0, math.pi, 13)
        P = [(x, y + math.cos(a) * (w / 2 + 11), z + h + 12 + math.sin(a) * w * .30) for a in q for x in (-4, 9)]
        L.append(mode(enveloppe(P, pierre), "fin"))
    if fronton:
        P = [(x, y + s * (w / 2 + 17), z + h + 12) for s in (-1, 1) for x in (-4, 13)] + [(x, y + s * (w / 2 + 17), z + h + 17) for s in (-1, 1) for x in (-4, 13)] + [(x, y, z + h + 12 + fronton) for x in (-4, 13)]
        q = enveloppe(P, pierre)
        L.append(mode(teinte(q, .7), "img"))
        c = copy(q)
        L.append(mode(c, "lo"))
        L.append(mode(place(lathe([(.01, 0), (fronton * .30, 0), (fronton * .24, 2.4), (.01, 3.4)], 14, M[pierre]), (12, y, z + h + 12 + fronton * .42), (0, 90, 0)), "img"))
    if balcon:
        L += bt(32, w + 40, 9, seed + 30, pierre, (15, y, z - 18), n=9, b=2.6, eclats=.8)
        n = max(5, int((w + 32) / 13))
        for i in range(n):
            yy = y - (w + 30) / 2 + i * (w + 30) / (n - 1)
            t = np.linspace(0, 1, 9)
            L.append(mode(tube(np.stack([27 + 0 * t + 2.0 * np.sin(t * math.pi), yy + 2.4 * np.sin(t * TAU), z - 9 + t * 34], 1), [1.25] * 9, 5, M["fer"]), "img"))
            if i % 2 == 0:
                L.append(mode(boyau([(28, yy, z - 10), (28, yy, z + 26)], 1.7, 3, "fer"), "lo"))
        for zz, r in ((z + 26, 2.2), (z + 8, 1.2)):
            fil(L, [(8, y - (w + 32) / 2, zz), (28, y - (w + 32) / 2, zz), (28, y + (w + 32) / 2, zz), (8, y + (w + 32) / 2, zz)], r, "fer", 4 if r > 2 else 3, .1, .4)
    if volets:
        for s in (-1, 1):
            v = [place(taille(3.4, w * .48, h + 2, seed + 34 + s, M[volets], 7, 1.0, 0, .2), (0, 0, 0))]
            v += mode([place(taille(2.2, w * .36, 3.4, seed + 36, M[volets], 4, .8, 0, 0), (1.8, 0, 8 + i * 6.6), (0, 24, 0)) for i in range(int((h - 12) / 6.6))], "img")
            L += pose(bte(v[0]) + v[1:], (9, y + s * (w * .5 + 11 + w * .22), z - 1), (0, 0, s * -9))
    return L


def rangs(o, B, k, z, n, w, h, seed, marge=0.0, sauf=(), **kw):
    """Une rangee de n baies sur la face k. Renvoie les trous pour le parement."""
    L = long_cote(B, k)
    T, f = [], []
    for i in range(n):
        if i in sauf:
            continue
        y = marge + (L - 2 * marge) * (i + .5) / n
        f += baie(y, z, w, h, seed + i * 41, **kw)
        T.append((y - w / 2, y + w / 2, z, z + h))
    o += cote(f, k, (*B, 0))
    return T


def versant(o, A, B_, C, D_, genre, seed, trous=(), leger=True):
    """Pan de toit plan : egout A -> B_, faite D_ -> C (A sous D_). Tuiles dans la texture, un seul pan dans le maillage."""
    A, B_, C, D_ = (np.asarray(q, float) for q in (A, B_, C, D_))
    u = B_ - A
    L = np.linalg.norm(u)
    u /= L
    n = np.cross(u, D_ - A)
    n /= np.linalg.norm(n)
    up = np.cross(n, u)
    h = float((D_ - A) @ up)
    f, sv = [], versant_mat(genre)
    pan(f, A, u, up, L, float((D_ - A) @ u), float((C - A) @ u), h, "rect" if genre == "zinc" else "ardoise", seed, trous)
    M.update(sv)
    o += mode([q for q in f if q], "img")
    if leger:
        o.append(mode(mesh("pan", [A + n * 3.4, B_ + n * 3.4, C + n * 3.4, D_ + n * 3.4], [(0, 1, 2, 3)], M["ardoise"], False), "lo"))


def coins(B, r, z):
    X0, X1, Y0, Y1 = B
    return [np.array(p, float) for p in ((X1 - r, Y0 + r, z), (X1 - r, Y1 - r, z), (X0 + r, Y1 - r, z), (X0 + r, Y0 + r, z))]


def mansarde(o, B, z, h1, r1, h2, r2, genre, seed, deb=8.0, arete="zinc", crete_=True):
    """Toit brise : brisis raide, terrasson presque plat, membrons aux ruptures, crete de fer."""
    C0, C1, C2 = coins(B, -deb, z), coins(B, r1, z + h1), coins(B, r2, z + h1 + h2)
    for k in range(4):
        j = (k + 1) % 4
        versant(o, C0[k], C0[j], C1[j], C1[k], genre, seed + k * 5)
        versant(o, C1[k], C1[j], C2[j], C2[k], genre, seed + 20 + k * 5)
        o += bte(madrier(C1[k] + (0, 0, 2), C1[j] + (0, 0, 2), 13, 9, seed + 40 + k, arete, (0, 0, 1), usure=.4))
        o += bte(madrier(C0[k] + (0, 0, -1), C0[j] + (0, 0, -1), 13, 11, seed + 44 + k, arete, (0, 0, 1), usure=.4))
        o += bte(madrier(C0[k] + (0, 0, 3), C1[k] + (0, 0, 3), 9, 9, seed + 48 + k, arete, (0, 0, 1), usure=.4), 1.0)      # les pans, decales de leur normale, laissent un jour sur l'arete
        o += bte(madrier(C1[k] + (0, 0, 3), C2[k] + (0, 0, 3), 9, 7, seed + 52 + k, arete, (0, 0, 1), usure=.4), 1.0)
    q = mesh("faite", C2, [(0, 1, 2, 3)], M[arete], False)
    o += [mode(q, "img"), mode(copy(q), "lo")]
    if crete_:
        for k in range(4):
            j = (k + 1) % 4
            L = np.linalg.norm(C2[j] - C2[k])
            fil(o, [C2[k] + (0, 0, 13), C2[j] + (0, 0, 13)], 1.5, "fer", 3)
            for i in range(int(L / 17) + 1):
                p = C2[k] + (C2[j] - C2[k]) * i / max(1, int(L / 17))
                o.append(mode(tube([p, p + (0, 0, 13), p + (0, 0, 20)], [1.3, 1.3, .3], 5, M["fer"]), "img"))
                if i % 2 == 0:
                    o.append(mode(boyau([p, p + (0, 0, 19)], 1.6, 3, "fer"), "lo"))


def corps_lucarne(w, h, d, fw, z0, z1, seed, mat):
    """Corps de lucarne : bloc en retrait derriere la vitre, facade en quatre pierres autour de la baie, une boite dans le maillage."""
    L = [place(taille(d - 9, w, h, seed, M[mat], 6, 1.4, 0, .2), (-(d - 9) / 2 - 10, 0, 0))]
    e = (w - fw) / 2
    for s in (-1, 1):
        L.append(place(taille(11, e, h, seed + 1 + s, M[mat], 6, 1.4, .3, .2), (-6.5, s * (fw / 2 + e / 2), 0)))
    L += [place(taille(11, fw, z0, seed + 3, M[mat], 6, 1.2, 0, .2), (-6.5, 0, 0)), place(taille(11, fw, max(2, h - z1), seed + 4, M[mat], 6, .6, 0, .1), (-6.5, 0, z1))]
    return mode(L, "img") + [boite(-d, -1.2, -w / 2, w / 2, 0, h, mat)]


def lucarne_z(w, h, d, seed, pierre="noct", toit="zinc", verre=None, rond=False):
    """Lucarne de zinc a toit cintre : face +X en x = 0, corps vers -X. Base en z = 0."""
    L = []
    vv = verre or ("gaz" if rng(seed).random() < .7 else "vitren")
    if rond:                                                 # oeil-de-boeuf
        R = w * .42
        zc = R + 9
        q = np.linspace(0, TAU, 33)
        a = [tube(np.stack([0 * q + 2, np.cos(q) * R, zc + np.sin(q) * R], 1), [6] * 33, 8, M[toit]), aligne(lathe([(.01, 0), (R, 0), (R, 2), (.01, 2)], 24, M[vv]), (-2, 0, zc), (-1, 0, zc)), madrier((1, 0, zc - R), (1, 0, zc + R), 3, 3, seed, "prune", usure=.3), madrier((1, -R, zc), (1, R, zc), 3, 3, seed + 1, "prune", usure=.3)]
        L += mode(a, "img")
        k = np.arange(12) / 12 * TAU
        V = [(x, math.cos(a) * (R + 6), zc + math.sin(a) * (R + 6)) for x in (5, -d) for a in k]
        L.append(mode(mesh("oeil", V, [tuple(range(12)), *[(i, i + 12, (i + 1) % 12 + 12, (i + 1) % 12) for i in range(12)]], M[toit], False), "lo"))
        L.append(mode(teinte(aligne(lathe([(R + 5.6, 0), (R + 5.6, d)], 24, M[toit], cap=False), (0, 0, zc), (-1, 0, zc)), .5), "img"))
        L += bt(18, w + 16, 9, seed + 3, pierre, (3, 0, 0), n=7)
        return L
    fw = w * .62
    L += baie(0, 9, fw, h - 12, seed, pierre, "prune", vv, clef=False)
    L += corps_lucarne(w, h, d, fw, 9, h - 3, seed + 7, pierre)
    t = np.linspace(0, math.pi, 15)
    X = np.stack([np.stack([0 * t + x, np.cos(t) * (w / 2 + 7), h + np.sin(t) * w * .32], 1) for x in (11, -d)], 0)
    q = nappe(np.concatenate([X, X[::-1] * (1, .9, 1) - (0, 0, 7)], 0), toit, t=.6)
    L.append(mode(dehors(q, (-d / 2, 0, h - 20)), "img"))
    t = np.linspace(0, math.pi, 7)
    V = [(x, math.cos(a) * (w / 2 + 8), h + math.sin(a) * w * .33) for x in (12, -d) for a in t]
    L.append(mode(mesh("cintre", V, [tuple(range(7)), *[(i, i + 7, i + 8, i + 1) for i in range(6)]], M[toit], False), "lo"))
    L.append(mode(mesh("tympan", [(4, math.cos(a) * w / 2, h + math.sin(a) * w * .28) for a in np.linspace(0, math.pi, 13)], [tuple(range(13))], M[pierre], False), "img"))
    return L


def souche_(o, x, y, z0, z1, wx, wy, seed, pots=2, mat="brique"):
    L = []
    cheminee(L, 0, 0, z0, z1, wx, wy, seed, pots, mat)
    n = len(L)
    out = []
    for q in L[:-2 - 2 * pots]:
        out.append(mode(q, "img"))
    out += bte(L[-2 - 2 * pots:-2 * pots])
    out += mode(L[-2 * pots:], "fin")
    out.append(boite(-wx / 2, wx / 2, -wy / 2, wy / 2, z0, z1, mat))
    o += pose(out, (x, y, 0))


def reverbere_mural(o, x, y, z, seed, a=0.0, bras=34.0):
    """Lampe a gaz sur console de fer, vers +X (a : azimut en degres)."""
    L = []
    fil(L, echine([(0, 0, -20), (bras * .5, 0, -10), (bras * .9, 0, 6), (bras, 0, 12)], 12), 2.4, "fer", 4, .4)
    fil(L, [(0, 0, 8), (bras, 0, 12)], 2.0, "fer", 3, .4)
    q = KC.lanterne((bras, 0, 8), seed, 1.0, "gaz")
    L += mode(q[:3], "fin") + mode(q[3:], "img")
    o += pose(L, (x, y, z), (0, 0, a))


def fut(o, x, y, z0, z1, r, seed, mat="noct", can=14, n=8):
    """Colonne cannelee : base, fut, chapiteau. Lisse et ronde dans la texture, a pans dans le maillage."""
    h = z1 - z0
    a = np.arange(can * 6) / (can * 6) * TAU
    zz = np.linspace(z0 + h * .07, z1 - h * .10, 24)
    rr = np.interp(zz, [zz[0], zz[-1]], [r, r * .84]) + r * .03 * np.sin(np.linspace(0, math.pi, 24))
    c = 1 - .09 * np.abs(np.sin(a * can / 2)) ** .7
    X = np.stack([np.cos(a)[None] * rr[:, None] * c[None], np.sin(a)[None] * rr[:, None] * c[None], np.broadcast_to(zz[:, None], (24, len(a)))], -1)
    L = [dehors(nappe(X, mat, boucle=True, t=float(rng(seed).uniform(.3, .8))), (0, 0, (z0 + z1) / 2))]
    L.append(lathe([(r * 1.32, z0), (r * 1.32, z0 + h * .025), (r * 1.10, z0 + h * .035), (r * 1.22, z0 + h * .05), (r * 1.0, z0 + h * .072)], 32, M[mat], cap=False))
    L.append(lathe([(r * .84, z1 - h * .105), (r * .98, z1 - h * .095), (r * .92, z1 - h * .08), (r * 1.25, z1 - h * .035), (r * 1.25, z1 - h * .03)], 32, M[mat], cap=False))
    for k in range(8):                                       # feuilles du chapiteau
        b = k * TAU / 8
        L.append(aligne(enveloppe([(-r * .28, 0, 0), (r * .28, 0, 0), (0, r * .16, r * .30), (-r * .20, r * .12, h * .055), (r * .20, r * .12, h * .055), (0, -r * .1, h * .05)], mat), (math.cos(b) * r * .92, math.sin(b) * r * .92, z1 - h * .095), (math.cos(b) * r * 1.05, math.sin(b) * r * 1.05, z1 - h * .02), (-math.sin(b), math.cos(b), 0)))
    L = mode([q for q in L], "img")
    L += bt(r * 2.7, r * 2.7, h * .03, seed + 1, mat, (0, 0, z1 - h * .03), n=5)
    q = lathe([(r * 1.30, z0), (r * 1.30, z0 + h * .03), (r * 1.02, z0 + h * .07), (r * .86, z1 - h * .10), (r * 1.24, z1 - h * .03)], n, M[mat], cap=False)
    L.append(mode(q, "lo"))
    o += pose(L, (x, y, 0))


def tourelle(o, c, r, z0, z1, seed, mat="haute", bl=46.0, bh=27.0, n=14, fruit=0.0, bandes=(), trous=(), autre="hautes"):
    """Tour ronde : appareil courbe dans la texture, prisme a n pans dans le maillage. fruit : elargissement au pied."""
    g = rng(seed)
    m = max(1, int(round((z1 - z0) / bh)))
    K = {}
    R_ = lambda z: r + fruit * max(0.0, 1 - (z - z0) / (z1 - z0) / .55) ** 1.6
    for i in range(m):
        z = z0 + (i + .5) * (z1 - z0) / m
        k = max(8, int(round(TAU * r / bl)))
        for j in range(k):
            a = (j + .5 * (i % 2)) * TAU / k
            if any(z0_ < z < z1_ and abs(math.remainder(a - math.radians(at), TAU)) * r < dl for at, dl, z0_, z1_ in trous):
                continue
            w = autre if g.random() < .10 or any(b0 < z < b1 for b0, b1 in bandes) else mat
            R = R_(z)
            K.setdefault(w, []).append(((c[0] + math.cos(a) * (R - 4.5 + g.normal() * .5), c[1] + math.sin(a) * (R - 4.5 + g.normal() * .5), z), (-math.sin(a), math.cos(a), 0), (0, 0, 1), TAU * R / k - 1.6, (z1 - z0) / m - 1.6))
    for i, (w, L) in enumerate(K.items()):
        o.append(mode(ecailles([q[0] for q in L], [q[1] for q in L], [q[2] for q in L], [q[3] for q in L], [q[4] for q in L], 9, seed + 3 + i, w, jeu=.02, ch=.2, dev=.008), "img"))
    zz = [z0, z0 + (z1 - z0) * .28, z0 + (z1 - z0) * .55, z1] if fruit else [z0, z1]
    o.append(mode(place(lathe([(R_(z) - (15 if trous else 5), z) for z in zz], 40, M["mortier"], cap=False), (c[0], c[1], 0)), "img"))
    q = lathe([(R_(z) / math.cos(math.pi / n) ** .5, z) for z in zz], n, M[mat])
    o.append(mode(place(q, (c[0], c[1], 0)), "lo"))


def cone(o, c, r, z0, z1, seed, mat="petrole", n=14, bh=30.0, bl=26.0, epi=True, creux=.10):
    """Toit conique d'ardoises, leger galbe, epi de laiton."""
    g = rng(seed)
    f = lambda t: r * (1 - t) * (1 - creux * math.sin(math.pi * t)) + 1.5
    H_ = z1 - z0
    S = math.hypot(H_, r)
    m = int(S / bh)
    C, U_, V_, W = [], [], [], []
    for i in range(m):
        t = (i + .35) / m
        R = f(t)
        k = max(5, int(TAU * R / bl))
        dv = np.array((-(f(t) - f(min(1, t + .03))) / .03, H_))
        dv /= np.linalg.norm(dv)
        for j in range(k):
            a = (j + .5 * (i % 2)) * TAU / k + g.normal() * .01
            C.append((c[0] + math.cos(a) * (R + 2.2), c[1] + math.sin(a) * (R + 2.2), z0 + t * H_))
            U_.append((-math.sin(a), math.cos(a), 0))
            e = dv - np.array((dv[1], -dv[0])) * .09
            V_.append((math.cos(a) * e[0], math.sin(a) * e[0], e[1]))
            W.append(TAU * R / k * g.uniform(.86, .99))
    o.append(mode(ecailles(C, U_, V_, W, bh * 1.55, 3.6, seed + 1, mat, "ardoise", .035, .35, .014), "img"))
    p = [(f(t), z0 + t * H_) for t in np.linspace(0, 1, 6)]
    o.append(mode(place(lathe([(r * .9, z0 - 3)] + p, 40, M["poutre"], cap=False), (c[0], c[1], 0)), "img"))
    p = [(f(t) + 4, z0 + t * H_ + 1) for t in (0, .35, .7, 1)]
    o.append(mode(place(lathe([(r * .8, z0 - 5), (r + 4, z0 - 5)] + p, n, M[mat], cap=False), (c[0], c[1], 0)), "lo"))
    if epi:
        o.append(mode(place(lathe([(.01, 0), (7, 0), (4.4, 6), (8.4, 13), (4, 20), (2, 34), (.2, 56)], 9, M["laiton"], smooth=False), (c[0], c[1], z1 - 8)), "fin"))


def creneaux(o, a, b, n, seed, ep=34.0, h=52.0, plein=.58, mat="haute", chap="haute", z=None):
    """Merlons a chaperon le long d'un segment."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = b - a
    L = np.linalg.norm(d)
    az = math.degrees(math.atan2(d[1], d[0])) - 90
    for i in range(n):
        p = a + d * (i + .5) / n
        o += bt(ep, L / n * plein, h, seed + i * 3, mat, tuple(p), (0, 0, az), n=8, b=4, eclats=1.4)
        o += bt(ep + 9, L / n * plein + 9, h * .22, seed + i * 3 + 1, chap, tuple(p + (0, 0, h - 2)), (0, 0, az), n=8, b=4, eclats=1.0)


def couronne(o, c, r, z, n, seed, ep=30.0, h=48.0, mat="haute", encorb=12.0, a0=0.0):
    """Chemin de ronde d'une tour : encorbellement, corbeaux, merlons courbes."""
    o.append(mode(place(lathe([(r - 6, z - 40), (r - 2, z - 36), (r + encorb, z - 14), (r + encorb, z), (r - 20, z), (r - 20, z - 6), (.01, z - 6)], 48, M[mat], cap=False), (c[0], c[1], 0)), "img"))
    o.append(mode(place(lathe([(r, z - 38), (r + encorb + 1, z - 14), (r + encorb + 1, z), (r - 20, z), (r - 21, z - 6), (.01, z - 6)], 14, M[mat], cap=False), (c[0], c[1], 0)), "lo"))
    for i in range(n * 2):
        a = i * 180 / n
        o.append(mode(place(taille(20, 11, 24, seed + i, M["hautes"], 6, 3, .4, .2), (c[0] + math.cos(math.radians(a)) * (r + encorb * .3), c[1] + math.sin(math.radians(a)) * (r + encorb * .3), z - 38), (0, 0, a)), "img"))
    for i in range(n):
        a = a0 + (i + .5) * 360 / n
        w = TAU * (r + encorb) / n * .60
        p = (c[0] + math.cos(math.radians(a)) * (r + encorb - ep / 2), c[1] + math.sin(math.radians(a)) * (r + encorb - ep / 2), z - 1)
        o += bt(ep, w, h, seed + 40 + i * 3, mat, p, (0, 0, a), n=8, b=4, eclats=1.4)
        o += bt(ep + 8, w + 8, h * .22, seed + 41 + i * 3, mat, (p[0], p[1], z + h - 3), (0, 0, a), n=8, b=3.6, eclats=1.0)


def banniere_(o, x, y, z, w, h, seed, mat="petro", a=0.0, embleme=True):
    """Etendard pendu a une hampe horizontale, face +X. Emblem : l'arche double de Hautegarde."""
    g = rng(seed)
    n, m = 26, 14
    v, u = np.meshgrid(np.linspace(0, 1, n), np.linspace(-1, 1, m), indexing="ij")
    X = np.stack([4 + 5 * np.sin(v * 5 + u * 1.5 + seed) * v + 3 * np.sin(u * 6 + v * 2), u * w / 2 * (1 - .04 * v), -v * h * (1 - .13 * np.abs(u) ** 1.3 * (v > .8)) - 3], -1)
    q = nappe(X, mat, t=.5 + .25 * np.sin(u * 6 + v * 2))
    if getN(q)[:, 0].mean() < 0:
        q.data.flip_normals()
    c = nappe(X[::5, ::4] if (m - 1) % 4 == 0 else X[::5][:, [0, 4, 9, 13]], mat)
    if getN(c)[:, 0].mean() < 0:
        c.data.flip_normals()
    d_ = copy(c)
    d_.data.flip_normals()
    L = [mode(q, "img"), mode(c, "lo"), mode(place(d_, (-1, 0, 0)), "lo")]
    for s in (-1, 1):                                        # galons
        P = X[:, 0 if s < 0 else -1] + (.8, -s * 3, 0)
        L.append(mode(latte(P, 1.4, 5, seed + 3 + s, "ocre", (1, 0, 0), usure=0), "img"))
    if embleme:
        def e(yy, zz):                                       # epouse les plis du drap
            a_, b_ = np.clip(-zz / h, 0, .999) * (n - 1), np.clip((yy / (w / 2) + 1) / 2, 0, .999) * (m - 1)
            i, j = int(a_), int(b_)
            return np.array((X[i:i + 2, j:j + 2, 0].max() + 1.7, yy, zz))
        for k in (0, 1):
            R = w * (.27 - .11 * k)
            t = np.linspace(0, math.pi, 15)
            P = [e(-R, -h * k_) for k_ in (.62, .58, .54, .50)] + [e(math.cos(math.pi - b) * R, -h * .46 + math.sin(b) * R) for b in t] + [e(R, -h * k_) for k_ in (.50, .54, .58, .62)]
            L.append(mode(latte(np.array(P), 1.6, w * .055, seed + 6 + k, "ocre", (1, 0, 0), usure=0), "img"))
        L.append(mode(latte(np.array([e(w * k_, -h * .66) for k_ in np.linspace(-.34, .34, 11)]), 1.6, w * .055, seed + 8, "ocre", (1, 0, 0), usure=0), "img"))
    L.append(mode(tube([(2, -w * .60, 0), (2, w * .60, 0)], [2.8, 2.8], 8, M["laiton"]), "fin"))
    o += pose(L, (x, y, z), (0, 0, a))


# ================================================================== Hautegarde
def enceinte(v):
    """Mur d'enceinte epais a creneaux, 290 (X) x 300 (Y) x 400, a repeter tous les 300. Chemin de ronde a z = 330. 1 : contrefort, etendard, archere fendue."""
    debut()
    g = rng(5000 + v)
    o = []
    # Fruit du pied, puis cinq assises de gros blocs devant, appareil simple derriere
    rangee(o, 144, -150, 150, -40, 74, 90, 100, 5001 + v, ("hautes", "hautes", "haute"), 1.2, 12)
    rangee(o, 134, -150, 150, 33, 48, 80, 75, 5011 + v, ("hautes", "haute", "haute"), 1.2, 12)
    z = 80
    for k, h in enumerate((46, 44, 44, 42, 40)):
        J = np.array([-150, -75, 0, 75, 150], float) if k % 2 else np.array([-150, -112, -37, 37, 112, 150], float)
        J[1:-1] += g.uniform(-9, 9, len(J) - 2)
        for i, (a, b) in enumerate(zip(J, J[1:])):
            e = 70 + g.uniform(-2, 4)
            q = bloc(e, b - a + .3, h + .4, 5020 + v * 40 + k * 7 + i, ("haute", "haute", "hautes", "haute")[int(g.integers(4))], 12, 5, 1.4)
            o.append(place(q, (126 - e / 2 + g.normal() * 1.4, (a + b) / 2, z)))
        z += h
    o.append(mode(boite(-128, 100, -150, 150, -40, 318), "masse"))
    f = []
    briques(f, 300, 318, 5070 + v, (), None, -40, 66, 33, 14, "hautes", .01)
    o += mode(cote([q for q in f if q], 2, (-134, 0, -150, 150, 0)), "peau")
    # Bandeau bleu petrole, corbeaux, encorbellement
    o.append(place(taille(30, 299.6, 38, 5105, M["hautes"], 14, 3, 1), (110, 0, 280)))      # fond plein entre les corbeaux
    for i in range(6):
        y = -125 + i * 50
        o.append(place(taille(34, 20, 30, 5080 + i + v * 9, M["hautes"], 8, 5, .8), (126, y, 288)))
    for s, x in ((1, 126), (-1, -126)):
        for i, (a, b) in enumerate(((-150, -50), (-50, 50), (50, 150))):
            o.append(place(taille(38, b - a + .2, 18, 5090 + i + v * 5 + s, M["haute"], 11, 4, 1.0), (x, (a + b) / 2, 314)))
    for i in range(10):                                      # carreaux vernis
        o += bte(place(taille(4, 26, 13, 5100 + i, M["petrole"], 5, 1.4, .3, .2), (128, -135 + i * 30, 272)))
    # Chemin de ronde
    for i in range(3):
        for j in range(4):
            o.append(vecu(place(taille(72, 74, 9, 5110 + i * 4 + j + v * 20, M[("haute", "hautes", "haute")[int(g.integers(3))]], 9, 2.6, .8), (-74 + i * 73, -112.5 + j * 75, 322)), i * 5 + j + v, 1.2, .008, .2, 1, (6, 16)))
    # Merlons devant (pas de 100), garde-corps bas derriere
    for i, y in enumerate((-100, 0, 100)):
        if v == 1 and i == 2:                                # merlon ebreche
            q = place(bloc(36, 62, 52, 5139, "haute", 26, 4, 1), (124, y, 330))
            F_ = brisure(362, 18, 11, 40, 6)
            o.append(net(rabot(q, lambda a, b: F_((a - 124) * 1.4, b - y)), 30))
            continue
        o.append(place(bloc(36, 62, 50, 5130 + i + v * 5, "haute", 12, 4, 1.2), (124, y, 330)))
        o.append(place(taille(44, 71, 16, 5135 + i + v * 5, M["haute"], 11, 5, 1.2), (123, y, 379)))
        o.append(mode(place(taille(3, 12, 26, 5137 + i, M["void"], 4, .5, 0, 0), (142, y, 342)), "img"))
    for i, (a, b) in enumerate(((-150, -50), (-50, 50), (50, 150))):
        o.append(place(taille(26, b - a + .3, 34 + (0 if i else 1.5), 5140 + i + v * 5, M[("hautes", "haute", "hautes")[i]], 10, 4, 1.2), (-128, (a + b) / 2, 328)))
    # Archere
    for y in ((0,) if v == 0 else (-88,)):
        L = [place(taille(9, 44, 92, 5150, M["haute"], 11, 3, .6), (124, y, 146)), place(taille(6, 9, 74, 5151, M["void"], 4, .4, 0, 0), (127, y, 155)), place(taille(6, 28, 9, 5152, M["void"], 4, .4, 0, 0), (127, y, 196))]
        o += [L[0]] + mode(L[1:], "img")
    if v == 0:
        for y in (-106, 106):                                # anneaux de fer et chaine
            o += mode(H.chaine((134, y - 26, 236), (134, y + 26, 236), 4.2, "fer", .5), "img")
    else:
        o.append(place(bloc(46, 74, 200, 5160, "hautes", 14, 6, 1.6), (122, 62, -40)))
        q = place(bloc(38, 66, 96, 5161, "haute", 14, 6, 1.6), (120, 62, 158))
        o.append(mode(rabot(q, lambda a, b: 250 - np.clip(a - 108, 0, 99) * 1.5), "fin"))
        banniere_(o, 134, -14, 285, 62, 160, 5165)
    pe = Peau([q for q in o if q.get("m", "peau") == "peau"])
    for i, (y, zz, l) in enumerate((((-132, 318, 170), (128, 250, 190)), ((112, 328, 230), (-138, 200, 160)))[v]):
        L = []
        lierre(L, pe, (140, y, zz), (.2, g.normal() * .3, -1), l, 5170 + i + v * 5, 16, .85, 2.0)
        o += mode(L, "img")
    eboulis(o, 5, (138, 143, -130, 130), 5180 + v, (8, 20), ("hautes", "haute"))
    o = [q for q in o if q and q.get("m") != "masse"]
    for q in [q for q in o if q.get("m", "peau") == "peau"]:
        if q.name.split(".")[0] == "ecailles":
            mode(q, "img")
        else:
            o += bte(q, 1.0)[1:]
    o += [boite(-134, -120, -150, 150, -40, 316, "hautes"), boite(-124, 118, -150, 150, -40, 326, "haute")]
    livre(o, "Enceinte%d" % v, (290, 300, 400), 1500, 2048, 0, cale=False, cible=(0, 0, 160), dist=1120, az=-32, el=34, saillie=5)


def enceintebout():
    """Tour carree de bout d'enceinte, 330 x 330 x 480 : pans coupes, chemin de ronde sur corbeaux, brasero."""
    debut()
    g = rng(5200)
    o = []
    B = (-138, 138, -138, 138)
    for k in range(4):
        f = []
        rangee(f, 20, 2, 274, -40, 76, 60, 90, 5201 + k, ("hautes", "hautes", "haute"), 1.2, 10)
        rangee(f, 10, 2, 274, 35, 48, 50, 72, 5211 + k, ("hautes", "haute"), 1.2, 10)
        z = 82
        for i, h in enumerate((44, 43, 42, 41, 40)):
            rangee(f, 0, 0, 276, z, h + .4, 44, (92, 70)[i % 2], 5220 + k * 10 + i, ("haute", "haute", "hautes"), 1.1, 9)
            z += h
        o += cote(f, k, (*B, 0))
        o += cote([place(taille(24, 268, 36, 5296 + k, M["hautes"], 14, 3, 1), (-13, 138, 274))], k, (*B, 0))
        o += cote([place(taille(32, 18, 32, 5260 + k * 6 + i, M["hautes"], 7, 5, .8), (6, 24 + i * 45.6, 276)) for i in range(6)], k, (*B, 0))
        o += cote([place(taille(40, 328 / 2 + .3, 18, 5290 + k * 2 + i, M["haute"], 11, 4, 1.0), (6, 138 + (i - .5) * 164, 306)) for i in range(2)], k, (*B, 0))
        c = [place(taille(8, 42, 92, 5300 + k, M["haute"], 10, 3, .6), (-1, 138, 148))] + mode([place(taille(6, 9, 74, 5301, M["void"], 4, .4, 0, 0), (1, 138, 157)), place(taille(6, 28, 9, 5302, M["void"], 4, .4, 0, 0), (1, 138, 198))], "img")
        o += cote(c, k, (*B, 0))
        o += cote(bte([place(taille(4, 25, 13, 5306 + i, M["petrole"], 5, 1.4, .3, .2), (2, 15 + i * 30.6, 262)) for i in range(9)]), k, (*B, 0))
    o.append(mode(boite(-120, 120, -120, 120, -40, 316), "masse"))
    for i in range(16):
        a, b = divmod(i, 4)
        o.append(vecu(place(taille(68, 68, 9, 5320 + i, M[("haute", "hautes")[int(g.integers(2))]], 8, 2.6, .8), (-103 + a * 68.6, -103 + b * 68.6, 316)), i, 1.2, .008, .2, 1, (6, 16)))
    for sx in (-1, 0, 1):                                    # merlons d'angle et de milieu
        for sy in (-1, 0, 1):
            if sx or sy:
                if (sx, sy) == (1, 0):
                    continue
                w = (46, 46) if sx and sy else ((30, 60) if sx else (60, 30))
                h = 62 if sx and sy else 46
                x, y = sx * (161 - w[0] / 2), sy * (161 - w[1] / 2)
                o.append(place(bloc(*w, h, 5340 + sx + 3 * sy, "haute", 11, 4, 1.2), (x, y, 323)))
                o.append(place(taille(w[0] + 7, w[1] + 7, 15, 5350 + sx + 3 * sy, M["haute"], 11, 5, 1.0), (x - sx * 2.5, y - sy * 2.5, 322 + h)))
    # Brasero de fer sur trois pieds
    o.append(place(taille(74, 74, 16, 5360, M["hautes"], 10, 4, 1), (0, 0, 322)))
    b = lathe([(.01, 0), (18, 0), (34, 10), (44, 26), (48, 42), (44, 44), (36, 30), (.01, 24)], 24, M["fer"])
    o.append(mode(place(b, (0, 0, 384)), "fin"))
    for i in range(3):
        a = i * TAU / 3 + .4
        c, s = math.cos(a), math.sin(a)
        o.append(mode(latte(echine([(c * 32, s * 32, 336), (c * 26, s * 26, 366), (c * 44, s * 44, 404), (c * 56, s * 56, 442)], 16), 6, 6, 5365 + i, "fer", (-s, c, 0), usure=.4), "fin"))
    for i in range(26):
        a, r = i * 2.4, 6.6 * math.sqrt(i)
        o.append(mode(place(caillou(13, 11, 10, 5370 + i, "gaz" if i % 3 else "sd", 9, 2), (math.cos(a) * r, math.sin(a) * r, 418 + 7 * (1 - r / 36)), (i * 40, i * 25, i * 70)), "img"))
    o.append(mode(place(lathe([(37, 0), (22, 7), (.01, 9)], 10, M["gaz"], cap=False), (0, 0, 416)), "lo"))
    for i in range(7):                                       # flammes trapues
        a = i * TAU / 7
        r = 0 if i == 0 else 17
        h = 56 if i == 0 else g.uniform(28, 42)
        o.append(mode(place(lathe([(.01, 0), (8, 3), (10, 10), (7, h * .45), (3.4, h * .75), (.2, h)], 7, M["gaz"]), (math.cos(a) * r, math.sin(a) * r, 418), (g.normal() * 8, g.normal() * 8, 0)), "fin"))
    banniere_(o, 146, 0, 272, 78, 168, 5380)
    pe = Peau([q for q in o if q.get("m", "peau") == "peau"])
    for i, (x, y, zz, l) in enumerate(((150, -120, 318, 230), (152, 118, 180, 160), (-60, 150, 316, 220), (40, -152, 250, 190))):
        L = []
        lierre(L, pe, (x, y, zz), (0, g.normal() * .3, -1), l, 5390 + i, 16, .85, 2.0)
        o += mode(L, "img")
    o = [q for q in o if q and q.get("m") != "masse"]
    for q in [q for q in o if q.get("m", "peau") == "peau"]:
        o += bte(q, 1.0)[1:]
    o.append(boite(-128, 128, -128, 128, -40, 320, "haute"))
    livre(o, "EnceinteBout", (330, 330, 480), 5000, 2048, 0, cible=(0, 0, 200), dist=1250, az=-32, el=34, saillie=5)


def versant_mat(genre):
    """Les toits du Cratere avec nos matieres : zinc de Noctaine ou ardoise petrole de Hautegarde."""
    sv = {k: M[k] for k in ("vert", "cuivre", "ardoise")}
    if genre == "zinc":
        M["vert"], M["cuivre"] = M["zinc"], M["zincs"]
    else:
        M["ardoise"] = M["petrole"]
    return sv


def pan_nu(o, P, n, mat):
    """Petit pan plein (triangle ou polygone), tourne vers n."""
    q = mesh("pan", P, [tuple(range(len(P)))], M[mat], False)
    if float(getN(q)[0] @ np.asarray(n, float)) < 0:
        q.data.flip_normals()
    o += [mode(q, "lo"), mode(copy(q), "img")]


def trottoir(o, B, z, seed, mats_=("nocts", "noct", "nocts", "sd"), pas=54.0, bord="nocts", creux=(-258, 200, -228, 268)):
    """Dalle de sol sous un batiment : bordure et paves dans la texture, une boite dans le maillage."""
    g = rng(seed)
    X0, X1, Y0, Y1 = B
    K = {}
    y, i = Y0 + 10, 0
    while y < Y1 - 12:
        l = min(pas * .62, Y1 - 10 - y)
        x = X0 + 10 - (pas / 2 if i % 2 else 0)
        while x < X1 - 11:
            a, b = max(x, X0 + 10), min(x + pas, X1 - 10)
            if b - a > 5:
                K.setdefault(mats_[int(g.integers(len(mats_)))], []).append((((a + b) / 2, y + l / 2, z - 4 + g.normal() * .5), b - a - 1.6, l - 1.6))
            x += pas
        y += l
        i += 1
    for j, (m, L) in enumerate(K.items()):
        o.append(mode(ecailles([q[0] for q in L], XX, YY, [q[1] for q in L], [q[2] for q in L], 7, seed + j, m, jeu=.02, ch=.22, dev=.008), "img"))
    o.append(mode(boite(X0 + 4, X1 - 4, Y0 + 4, Y1 - 4, -30, z - 5, "mortier"), "img"))
    for k in range(4):
        L = long_cote(B, k)
        n = int(L / 70)
        o += cote(mode([place(taille(12, L / n - 1.2, z + 40, seed + 9 + k * 30 + i, M[bord], 8, 2.4, .5, .3), (-6, (i + .5) * L / n, -40)) for i in range(n)], "img"), k, (*B, 0))
    V = [(x, y, h) for h in (-40, z) for x, y in ((X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1))] + [(x, y, z) for x, y in ((creux[0], creux[2]), (creux[1], creux[2]), (creux[1], creux[3]), (creux[0], creux[3]))]
    o.append(mode(mesh("dalle", V, [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)] + [(4 + i, 4 + (i + 1) % 4, 8 + (i + 1) % 4, 8 + i) for i in range(4)], M[bord], False), "lo"))      # anneau : rien sous le batiment


def vitrine(w, h, seed, mat="devant", toile="vin", n=None, store=True):
    """Devanture de bois peint : vitres eclairees, porte au milieu, enseigne a filets de laiton, store raye. Face +X en x = 0, centree en y = 0."""
    g = rng(seed)
    L = []
    hb, ht = 24.0, h - 36
    n = n or max(3, int(round(w / 64)))
    n += 1 - n % 2
    p = w / n
    L.append(mode(ecailles([(-9, 0, h / 2)], YY, ZZ, w, h, 2.6, seed, "gaz", jeu=0, ch=.1, dev=0), "img"))
    for i in range(n + 1):
        L += bt(16, 11, h - 8, seed + 1 + i, mat, (0, -w / 2 + i * p, 0), n=8, b=1.6, eclats=.3)
        L.append(mode(place(taille(3, 5, h * .52, seed + 20 + i, M[mat], 6, 1, 0, 0), (9, -w / 2 + i * p, h * .24)), "img"))
    for i in range(n):
        y = -w / 2 + (i + .5) * p
        q = p - 11
        if i == n // 2:                                      # porte vitree et marche
            f = [madrier((-4, y + s * (q / 2 - 4), 0), (-4, y + s * (q / 2 - 4), ht), 5, 7, seed + 30 + s, "boisc", usure=.5) for s in (-1, 1)]
            f += [madrier((-4, y - q / 2, z), (-4, y + q / 2, z), 5, b, seed + 33 + int(z), "boisc", usure=.5) for z, b in ((8, 14), (ht * .42, 6), (ht - 3, 7))]
            f += [place(taille(4, q - 12, ht * .30, seed + 36, M["boisc"], 6, 1.4, 0, .1), (-5, y, 12)), place(lathe([(.01, 0), (3, 0), (3.4, 3), (.01, 4.4)], 10, M["laiton"]), (-1.5, y + q * .32, ht * .45), (0, 90, 0))]
            L += mode(f, "img")
            L += bt(30, q + 16, 9, seed + 38, "nocts", (14, y, -1), n=7)
        else:
            L += bt(12, q + 1, hb, seed + 40 + i, mat, (0, y, 0), n=8, b=1.8, eclats=.3)
            f = [place(taille(3, q - 12, hb - 12, seed + 50 + i, M[mat], 5, 1.4, 0, .1), (6, y, 6)), madrier((-5, y - q / 2, ht * .76), (-5, y + q / 2, ht * .76), 4, 3.4, seed + 54 + i, mat, usure=.4)]
            f += [madrier((-5, y + s * q * .17, ht * .76), (-5, y + s * q * .17, ht), 4, 2.6, seed + 57 + s, mat, usure=.4) for s in (-1, 1)]
            for j in range(3):                               # marchandises a contre-jour
                yy, r = y + (j - 1) * q * .30, q * g.uniform(.09, .13)
                hh = g.uniform(14, 30)
                pr = [[(.01, 0), (r * .5, 0), (r * .16, 3), (r * .16, hh * .5), (r, hh * .62), (r * .92, hh * .85), (r * .3, hh), (.01, hh)], [(.01, 0), (r, 0), (r * 1.1, hh * .3), (r * .45, hh * .6), (r * .5, hh), (.01, hh)], [(.01, 0), (r * 1.3, 1), (r * 1.3, 3), (r * .8, 4), (r * .74, hh * .7), (.01, hh * .72)]][int(g.integers(3))]
                f.append(place(lathe(pr, 12, M[("vin", "petro", "prune", "laiton", "cuirs")[int(g.integers(5))]]), (-5.2, yy, hb + 1), s=(.35, 1, 1)))
            L += mode(f, "img")
    L += bt(22, w + 16, 27, seed + 70, mat, (0, 0, h - 35), n=12, b=2.0, eclats=.3) + bt(34, w + 24, 9, seed + 71, mat, (4, 0, h - 9), n=12, b=2.6, eclats=.4)
    zc = h - 21.5
    for s in (-1, 1):                                        # filets et motifs d'enseigne : bobines et aiguille cousues
        L.append(mode(tube([(11.6, -w * .46, zc + s * 9), (11.6, w * .46, zc + s * 9)], [1.2] * 2, 5, M["laiton"]), "img"))
        L.append(mode(tube([(11.8, s * w * .10, zc), (11.8, s * w * .34, zc)], [2.6, .5], 6, M["laiton"]), "img"))
        for j in range(3):
            y = s * w * (.38 + .034 * j)
            L.append(mode(tube([(11.6, y - 4, zc - 4), (11.6, y + 4, zc + 4)], [1.2] * 2, 5, M["laiton"]), "img"))
    L.append(mode(place(lathe([(.01, 0), (8, 0), (7, 2.6), (3, 3.4), (.01, 3.4)], 16, M["laiton"]), (11, 0, zc), (0, 90, 0)), "img"))
    if store:
        ws, x0, x1, z0, z1 = w - 6, 11.0, 47.0, h - 32, h - 62
        k = 2 * int(ws / 44) + 1
        m = k * 6 + 1
        u, y = np.meshgrid(np.linspace(0, 1, 9), np.linspace(-ws / 2, ws / 2, m), indexing="ij")
        t = np.abs(np.mod((y / ws + .5) * k, 1) - .5) * 2
        X = np.stack([x0 + (x1 - x0) * u, y, z0 + (z1 - z0) * u - 3.5 * np.sin(u * math.pi) + .5 * np.sin(y / 5)], -1)
        b = X[-1] - np.stack([-1.2 + 0 * y[0], 0 * y[0], 5 + 8.5 * np.sqrt(np.clip(1 - t[0] ** 2, 0, 1))], 1)
        q = nappe(np.concatenate([X, b[None]], 0), toile, t=.55)
        if getN(q)[:, 2].mean() < 0:
            q.data.flip_normals()
        q.data.materials.append(M["toile"])
        a = (np.floor(np.arange(m - 1) / 6).astype(int) % 2).astype(np.int32)
        q.data.polygons.foreach_set("material_index", np.broadcast_to(a, (9, m - 1)).reshape(-1))
        apply_mod(q, "SOLIDIFY", thickness=1.6, offset=-1)
        L.append(mode(q, "img"))
        V = [(x, s * ws / 2, z) for x, z in ((x0, z0), ((x0 + x1) / 2, (z0 + z1) / 2 - 3.5), (x1, z1), (x1 + 1.2, z1 - 12)) for s in (-1, 1)]
        F = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(3)]
        q = mesh("store", V, F, M[toile], False)
        if getN(q)[:, 2].mean() < 0:
            q.data.flip_normals()
        c = copy(q)
        c.data.flip_normals()
        L += [mode(q, "lo"), mode(place(c, (-.6, 0, -1.6)), "lo")]
        for s in (-1, 1):
            fil(L, [(8, s * (ws / 2 - 3), z1 - 8), (x1 - 2, s * (ws / 2 - 3), z1 - 1)], 1.5, "fer", 3)
    return L


def arche(w, h, seed, pierre="noct", fond="gaz", vantaux=True, ep=24.0, larg=20.0, bois="boisc", hs=None):
    """Grande baie cintree, face +X en x = 0, pied en z = 0 : claveaux, clef, battants vitres ou de bois plein."""
    R = w / 2
    hs = hs or h - R
    f = h - hs
    L = [mode(ecailles([(-8.6, 0, h / 2)], YY, ZZ, w + 8, h + 6, 2, seed, pierre, jeu=0, ch=.1, dev=0), "img")]
    a = np.linspace(0, math.pi, 25)
    P = [(-6.4, -R, 0), (-6.4, R, 0)] + [(-6.4, math.cos(q) * R, hs + math.sin(q) * f) for q in a]
    q = mesh("fond", P, [tuple(range(len(P)))], M[fond], False)
    if getN(q)[:, 0].mean() < 0:
        q.data.flip_normals()
    L.append(mode(teinte(q, .5), "img"))
    haut = lambda y: hs + f * math.sqrt(max(0, 1 - (y / R) ** 2))
    if vantaux == "plein":
        n = max(4, int(w / 15))
        L += mode([madrier((-4, -R + (i + .5) * w / n, 0), (-4, -R + (i + .5) * w / n, haut(-R + (i + .5) * w / n) - 1), 5, w / n - .8, seed + 1 + i, bois, usure=.8) for i in range(n)], "img")
        for z in (hs * .16, hs * .55, hs * .94):
            L.append(mode(madrier((-.8, -R + 2, z), (-.8, R - 2, z), 2.4, 7, seed + 40, "fer", usure=.4), "img"))
            r = []
            rivets(r, [(.6, -R + 8 + i * (w - 16) / 7, z) for i in range(8)], (1, 0, 0), 2.0, "laiton")
            L += mode(r, "img")
    elif vantaux:
        F = [madrier((-4, y, 0), (-4, y, haut(y)), 5, b, seed + 1 + i, bois, usure=.5) for i, (y, b) in enumerate(((0, 6), (-R * .5, 3.4), (R * .5, 3.4), (-R + 3, 6), (R - 3, 6)))]
        F += [madrier((-4, -R, z), (-4, R, z), 5, b, seed + 8 + i, bois, usure=.5) for i, (z, b) in enumerate(((5, 12), (hs * .36, 4), (hs * .68, 3.4), (hs, 7)))]
        L += mode(F, "img")
    for s in (-1, 1):
        L += bt(ep, larg, hs + 1, seed + 50 + s, pierre, (ep / 2 - 10, s * (R + larg / 2 - 1), 0), n=9, b=2.8, eclats=.9)
        L += bt(ep + 5, larg + 6, 8, seed + 53 + s, pierre, (ep / 2 - 9, s * (R + larg / 2 - 1), hs - 5), n=6, b=2.2, eclats=.6)
    k = 9
    for i in range(k):
        b = (i + .5) * math.pi / k
        q = taille(ep + (6 if i == k // 2 else 0), math.pi * (R + larg / 2) / k - 1.2, larg + (9 if i == k // 2 else 0), seed + 60 + i, M[pierre], 7, 2.4, .7, .4)
        c, s = math.cos(b), math.sin(b)
        L.append(mode(place(q, (ep / 2 - 10, c * (R - 1), hs + s * (f - 1)), (math.degrees(math.atan2(-c, s * f / R)), 0, 0)), "img"))
    b = np.linspace(0, math.pi, 8)
    X = np.stack([np.stack([0 * b + x, np.cos(b) * (R + e), hs + np.sin(b) * (f + e)], 1) for x, e in ((ep - 10, -1), (ep - 10, larg - 1), (-10, larg - 1), (-10, -1))], 1)
    q = nappe(X, pierre, boucle=True)
    if getN(q)[:, 0].mean() < 0 and False:
        q.data.flip_normals()
    L.append(mode(dehors_tore(q, (ep / 2 - 10, 0, hs), R + larg / 2, f + larg / 2), "lo"))
    return L


def dehors_tore(q, c, ry, rz):
    """Oriente vers le dehors un arc dont l'ame suit une demi-ellipse."""
    P, N_ = getV(q) - np.asarray(c, float), getN(q)
    a = np.arctan2(P[:, 2] / rz, P[:, 1] / ry)
    K = np.stack([0 * a, np.cos(a) * ry, np.sin(a) * rz], 1)
    if ((P - K) * N_).sum() < 0:
        q.data.flip_normals()
    return q


def dome_z(o, c, r, z0, h, seed, mat="zinc", cotes_=16, n=16, galbe=.80, nervure="zincs", lanternon=0.0):
    """Dome a cotes : feuilles de zinc a joints debout, ceintures, epi ou lanternon eclaire."""
    t = np.linspace(0, .97, 40)
    pr = lambda t: (r * np.cos(t * math.pi / 2) ** galbe, z0 + h * np.sin(t * math.pi / 2))
    a = np.arange(cotes_ * 10) / (cotes_ * 10) * TAU
    R, z = pr(t)
    k = 1 + .030 * np.abs(np.sin(a * cotes_ / 2)) ** .8
    s_ = np.cumsum(np.r_[0, np.hypot(np.diff(R), np.diff(z))])
    j = np.floor(s_ / 34)
    X = np.stack([np.cos(a)[None] * R[:, None] * k[None], np.sin(a)[None] * R[:, None] * k[None], np.broadcast_to(z[:, None], (40, len(a)))], -1) * (1, 1, 1)
    g = rng(seed)
    T_ = g.uniform(.2, .85, (int(j[-1]) + 2, cotes_))
    o.append(mode(place(dehors(nappe(X, mat, boucle=True, t=T_[j.astype(int)][:, np.arange(len(a)) // 10]), (0, 0, z0 - h * .2)), (c[0], c[1], 0)), "img"))
    for i in range(cotes_):
        b = i * TAU / cotes_
        o.append(mode(place(tube(np.stack([np.cos(b) * (R + 1.5), np.sin(b) * (R + 1.5), z + 1], 1)[::3], [r * .016 + 1.6] * len(R[::3]), 6, M[nervure]), (c[0], c[1], 0)), "img"))
    q = np.array([0, .22, .44, .66, .84, .97])
    R, z = pr(q)
    o.append(mode(place(lathe([(r * .9, z0 - 2)] + list(zip(R * 1.03 + 1, z + 1)) + [(.01, z[-1] + 2)], n, M[mat], cap=False), (c[0], c[1], 0)), "lo"))
    zt, rl = z0 + h, max(9.0, lanternon * .5)
    if lanternon:
        H_ = lanternon
        L = [lathe([(rl * 1.25, zt - 8), (rl * 1.25, zt - 2), (rl * .92, zt + 2), (rl * .92, zt + 6)], 8, M[mat], cap=False, smooth=False), lathe([(rl * .80, zt + 4), (rl * .80, zt + H_ * .42)], 8, M["gaz"], cap=False, smooth=False),
             lathe([(rl * .9, zt + H_ * .40), (rl * 1.25, zt + H_ * .43), (rl * 1.1, zt + H_ * .48), (rl * .6, zt + H_ * .60), (rl * .2, zt + H_ * .70), (rl * .32, zt + H_ * .76), (rl * .12, zt + H_ * .82), (.2, zt + H_)], 8, M[mat], smooth=False)]
        o += mode([place(q, (c[0], c[1], 0)) for q in L], "fin")
        for i in range(8):
            b = i * TAU / 8
            o.append(mode(madrier((c[0] + math.cos(b) * rl * .84, c[1] + math.sin(b) * rl * .84, zt + 4), (c[0] + math.cos(b) * rl * .84, c[1] + math.sin(b) * rl * .84, zt + H_ * .42), rl * .16, rl * .16, seed + 5 + i, nervure, usure=.3), "img"))
    else:
        o.append(mode(place(lathe([(r * .16 + 3, -4), (r * .14 + 2, 2), (5, 7), (9, 14), (4, 22), (2, 36), (.2, 56)], 9, M["laiton"], smooth=False), (c[0], c[1], zt)), "fin"))


def verriere(A, B_, C, D_, nu, nv, seed, mat="gaz", fer="fer", larg=5.0, lum=.84):
    """Pan de verre plan A B C D (egout AB) : vitres inegalement eclairees, petits fers."""
    g = rng(seed)
    A, B_, C, D_ = (np.asarray(q, float) for q in (A, B_, C, D_))
    n = np.cross(B_ - A, D_ - A)
    n /= np.linalg.norm(n)
    K = {}
    f = lambda u, v: (A + (B_ - A) * u) * (1 - v) + (D_ + (C - D_) * u) * v
    for i in range(nu):
        for j in range(nv):
            q = f((i + .5) / nu, (j + .5) / nv)
            K.setdefault(mat if g.random() < lum else "vitren", []).append((q - n * 1.5, f((i + 1) / nu, (j + .5) / nv) - f(i / nu, (j + .5) / nv), f((i + .5) / nu, (j + 1) / nv) - f((i + .5) / nu, j / nv)))
    L = []
    for k, (m, Q) in enumerate(K.items()):
        L.append(ecailles([q[0] for q in Q], [q[1] / np.linalg.norm(q[1]) for q in Q], [q[2] / np.linalg.norm(q[2]) for q in Q], [np.linalg.norm(q[1]) for q in Q], [np.linalg.norm(q[2]) for q in Q], 2, seed + k, m, jeu=0, ch=.1, dev=.004))
    for i in range(nu + 1):
        L.append(madrier(f(i / nu, 0) + n, f(i / nu, 1) + n, larg if i % 2 == 0 else larg * .6, larg * .8, seed + 3 + i, fer, tuple((B_ - A) / np.linalg.norm(B_ - A)), usure=.3))
    for j in range(nv + 1):
        L.append(madrier(f(0, j / nv) + n * 1.2, f(1, j / nv) + n * 1.2, larg * .8, larg * .7, seed + 30 + j, fer, tuple((D_ - A) / np.linalg.norm(D_ - A)), usure=.3))
    return mode(L, "img") + [mode(mesh("verre", [A + n * 2, B_ + n * 2, C + n * 2, D_ + n * 2], [(0, 1, 2, 3)], M[mat], False), "lo")]


def pignon_h(o, B, k, z, h, seed, mat, bl=60.0, bh=26.0, rive=None, trous=()):
    """Triangle de mur sur la face k, a partir de z, et ses rampants de pierre."""
    L = long_cote(B, k)
    f = []
    briques(f, L, h, seed, trous, lambda y: h * (1 - abs(2 * y / L - 1)) - 4, 0, bl, bh, 9, mat, .004)
    f = mode([q for q in f if q], "img")
    f.append(mode(mesh("pignon", [(-1, 0, 0), (-1, L, 0), (-1, L / 2, h)], [(0, 1, 2)], M[mat], False), "lo"))
    f.append(mode(mesh("fond", [(-9.5, 0, 0), (-9.5, L, 0), (-9.5, L / 2, h)], [(0, 1, 2)], M["mortier"], False), "img"))
    if rive:
        for s in (-1, 1):
            f += bte(madrier((-8, L / 2 - s * L / 2 * 1.02, 4), (-8, L / 2, h + 10), 26, 13, seed + 9 + s, rive, (1, 0, 0), usure=.8))
    o += cote(pose(f, (0, 0, z)), k, (*B, 0))


def guirlande(o, a, b, n, creux, seed, mat="gaz"):
    """Cable et petites lampes entre deux points."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    S = echine([a, (a + b) / 2 - (0, 0, creux), b], 2 * n + 1)
    fil(o, S, 1.4, "soie", 3, 1.0)
    for i in range(1, 2 * n, 2):
        q = lathe([(.01, -9), (3.4, -7.6), (4.6, -4), (3.2, -.6), (1.6, .8), (.01, 1)], 8, M[mat])
        o.append(mode(place(q, tuple(S[i])), "img"))
        o.append(mode(place(lathe([(.2, -9.4), (5.0, -4), (.2, 1)], 4, M[mat], cap=False), tuple(S[i])), "lo"))


# ================================================================== Noctaine
def immeuble(v):
    """Immeuble de Noctaine, 640 x 640 x 600. 0 : rapport, boutique a store, toit brise. 1 : cafe d'angle, rotonde a dome. 2 : atelier de costumes, pignon a rosace et verriere."""
    debut()
    g = rng(6000 + v)
    o = []
    trottoir(o, (-320, 320, -320, 320), 9, 6001 + v)
    s0 = 6000 + v * 1000
    if v == 0:
        B, T = (-272, 268, -286, 286), {k: [] for k in range(4)}
        o += pose(vitrine(452, 140, s0 + 10, "devant", "vin"), (268, 0, 8))
        T[0].append((286 - 226, 286 + 226, -9, 146))
        T[0] += rangs(o, B, 0, 166, 5, 46, 78, s0 + 100, 22, balcon=True) + rangs(o, B, 0, 284, 5, 40, 56, s0 + 400, 22)
        for k, n in ((1, 4), (3, 4), (2, 4)):
            T[k] += rangs(o, B, k, 166, n, 44, 76, s0 + 700 + k * 200, 30, fronton=0) + rangs(o, B, k, 284, n, 40, 56, s0 + 1500 + k * 200, 30)
            if k != 2:
                T[k] += rangs(o, B, k, 40, 3, 46, 72, s0 + 2300 + k * 100, 60, volets="devant")
        murs(o, B, 350, s0 + 3000, T, "noct", 34)
        murs(o, tuple(np.array(B) + (-5, 5, -5, 5)), 34, s0 + 3040, {0: T[0][:1]}, "nocts", 0, bl=80, bh=34)
        corniche(o, B, 149, 11, 11, s0 + 3100)
        corniche(o, B, 262, 8, 8, s0 + 3120)
        corniche(o, B, 350, 15, 21, s0 + 3140, dents=20)
        for k in range(4):                                   # pilastres d'angle
            o += cote([q for y in (17, long_cote(B, k) - 17) for q in bt(9, 30, 190, s0 + 3200 + k + int(y), "nocts", (1, y, 160), n=10, b=2, eclats=1)], k, (*B, 0))
        mansarde(o, B, 363, 112, 58, 34, 168, "zinc", s0 + 3300, 15)
        for i, y in enumerate((86, 286, 486)):
            o += cote(pose(lucarne_z(66, 62, 58, s0 + 3400 + i * 40), (4, y, 368)), 0, (*B, 0))
        for y in (186, 386):
            o += cote(pose(lucarne_z(48, 50, 50, s0 + 3560 + y, rond=True), (-8, y, 376)), 0, (*B, 0))
        for k in (1, 3):
            for i, y in enumerate((150, 390)):
                o += cote(pose(lucarne_z(64, 60, 58, s0 + 3700 + i * 40 + k * 100), (4, y, 368)), k, (*B, 0))
        o += verriere((40, -92, 498), (40, 92, 498), (-52, 92, 520), (-52, -92, 520), 6, 3, s0 + 4100)
        o += bte(madrier((44, -98, 496), (44, 98, 496), 12, 14, s0 + 4130, "zincs", (0, 0, 1), usure=.3)) + bte(madrier((-56, -98, 516), (-56, 98, 516), 10, 14, s0 + 4131, "zincs", (0, 0, 1), usure=.3))
        for i, (x, y, w) in enumerate(((-150, -214, 118), (-150, 214, 118), (112, 236, 70))):
            souche_(o, x, y, 380, 556 if i < 2 else 526, 40, w, s0 + 4200 + i * 40, 4 if i < 2 else 2)
        cable(o, echine([(-140, -160, 560), (-120, 0, 536), (-140, 160, 560)], 30), 3.4, s0 + 4400, "soie", 2, 22, 4, .5)
        for s in (-1, 1):
            reverbere_mural(o, 270, s * 254, 104, s0 + 4500 + s)
    elif v == 1:
        B, T = (-276, 236, -240, 288), {k: [] for k in range(4)}
        cr, R = np.array((178.0, -176.0)), 112.0
        o += pose(vitrine(330, 138, s0 + 10, "prune", "petro"), (236, 100, 8))
        T[0].append((340 - 165, 340 + 165, -9, 144))
        T[0] += rangs(o, B, 0, 166, 5, 46, 78, s0 + 100, 14, sauf=(0,), fronton=17) + rangs(o, B, 0, 284, 5, 40, 56, s0 + 400, 14, sauf=(0,))
        for k, n in ((1, 4), (3, 4), (2, 4)):
            sf = (3,) if k == 3 else ()
            sf = (2, 3) if k == 3 else ()
            T[k] += rangs(o, B, k, 166, n, 44, 76, s0 + 700 + k * 200, 26, sauf=sf) + rangs(o, B, k, 284, n, 40, 56, s0 + 1500 + k * 200, 26, sauf=sf)
        murs(o, B, 350, s0 + 3000, T, "noct", 34)
        murs(o, tuple(np.array(B) + (-5, 5, -5, 5)), 34, s0 + 3040, {0: T[0][:1]}, "nocts", 0, bl=80, bh=34)
        corniche(o, B, 149, 11, 11, s0 + 3100)
        corniche(o, B, 350, 15, 20, s0 + 3140, dents=20)
        mansarde(o, B, 363, 88, 52, 30, 160, "zinc", s0 + 3300, 14)
        # Rotonde du cafe
        AR = (-112, -68, -24, 20)
        tourelle(o, cr, R, 0, 398, s0 + 3500, "noct", 44, 27, 16, 0, ((0, 34), (145, 160), (258, 270)), [(a, 30, *z) for a in AR for z in ((0, 134), (160, 250), (280, 366))], "nocts")
        for z, h, e in ((149, 11, 11), (262, 8, 8), (392, 15, 18)):
            o.append(mode(place(lathe([(R - 4, z - 6), (R + e * .5, z - 4), (R + e, z + 1), (R + e, z + h - 2), (R + e - 3, z + h), (R - 10, z + h)], 48, M["noct"], cap=False), (*cr, 0)), "img"))
            o.append(mode(place(lathe([(R, z - 6), (R + e + 1, z + 1), (R + e + 1, z + h), (R - 10, z + h + 1)], 16, M["noct"], cap=False), (*cr, 0)), "lo"))
        for i, a in enumerate(AR):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            for z, w, h, kw in ((166, 40, 80, dict(balcon=True)), (286, 38, 74, dict(arc=True))):
                o += pose(baie(0, 0, w, h, s0 + 3600 + i * 60 + z, verre="gaz" if (i + z // 100) % 3 else "vitren", **kw), (cr[0] + c * (R - 1), cr[1] + s * (R - 1), z), (0, 0, a))
            o += pose(arche(58, 122, s0 + 3900 + i * 80, "nocts", "gaz", True, 20, 13, "prune"), (cr[0] + c * (R - 1), cr[1] + s * (R - 1), 9), (0, 0, a))
        dome_z(o, cr, R + 4, 408, 122, s0 + 4200, "zinc", 14, 14, .78, "laiton", 66)
        for i, a in enumerate((-90, -30, 30)):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            o += pose(lucarne_z(44, 44, 46, s0 + 4300 + i * 30, rond=True), (cr[0] + c * (R + 1), cr[1] + s * (R + 1), 418), (0, 0, a))
        for i, y in enumerate((250, 350, 450)):
            o += cote(pose(lucarne_z(62, 56, 50, s0 + 4400 + i * 40), (4, y, 367)), 0, (*B, 0))
        o += [q for y in (140, 330) for q in cote(pose(lucarne_z(62, 56, 50, s0 + 4600 + y), (4, y, 367)), 1, (*B, 0))]
        souche_(o, -170, 60, 380, 536, 40, 124, s0 + 4900, 4)
        souche_(o, 40, 236, 380, 506, 40, 74, s0 + 4940, 2)
        guirlande(o, (cr[0] - 60, cr[1] + 40, 470), (40, 210, 512), 7, 22, s0 + 5000)
        for i, (x, y) in enumerate(((276, 34), (278, 168), (290, -60))):       # gueridons de la terrasse
            o += mode([place(lathe([(.01, 0), (15, 0), (15, 2), (3, 4), (2.4, 34), (4, 36), (22, 37), (23, 39), (22, 41), (.01, 41)], 14, M["fer"]), (x, y, 9)), place(lathe([(.01, 0), (19, 0), (19, 1.4), (.01, 1.4)], 14, M["noct"]), (x, y, 50))], "fin")
        reverbere_mural(o, 238, 276, 104, s0 + 5100)
    else:
        Ba, Bb = (-280, 262, -290, 28), (-280, 236, 28, 290)
        T = {k: [] for k in range(4)}
        # Corps a pignon : rosace en toile d'araignee, grande porte d'atelier
        La = 318
        o += pose(arche(112, 150, s0 + 10, "nocts", "gaz", True, 26, 20, "devant"), (262, -131, 9))
        T[0].append((La / 2 - 60, La / 2 + 60, -9, 160))
        for s in (-1, 1):
            f = baie(La / 2 + s * 112, 48, 46, 84, s0 + 60 + s * 30, bois="devant", verre="gaz")
            o += cote(f, 0, (*Ba, 0))
            T[0].append((La / 2 + s * 112 - 23, La / 2 + s * 112 + 23, 48, 132))
        T[3] += rangs(o, Ba, 3, 44, 5, 46, 78, s0 + 200, 24, volets="devant") + rangs(o, Ba, 3, 200, 5, 44, 74, s0 + 450, 24, fronton=15)
        T[2] += rangs(o, Ba, 2, 200, 3, 44, 74, s0 + 700, 20)
        T[0] += rangs(o, Ba, 0, 196, 3, 42, 62, s0 + 850, 30, sauf=(1,))
        murs(o, Ba, 318, s0 + 1000, T, "noct", 34, cotes_=(0, 2, 3))
        murs(o, (Ba[0], Ba[1], Ba[3] - 60, Ba[3]), 318, s0 + 1060, {}, "noct", 230, cotes_=(1,), vol=False)
        murs(o, tuple(np.array(Ba) + (-5, 5, -5, 5)), 34, s0 + 1040, {0: [(La / 2 - 60 + 5, La / 2 + 70, -9, 160)]}, "nocts", 0, bl=80, bh=34, cotes_=(0, 2, 3))
        corniche(o, Ba, 166, 10, 10, s0 + 1100, cotes_=(0, 2, 3))
        corniche(o, Ba, 306, 12, 14, s0 + 1120, dents=22, cotes_=(1, 3))
        hp = 196
        for k in (0, 2):
            pignon_h(o, Ba, k, 318, hp, s0 + 1200 + k * 20, "noct", rive="nocts")
        X0, X1, Y0, Y1 = Ba[0] + 14, Ba[1] - 14, Ba[2], Ba[3]
        ym, e = (Y0 + Y1) / 2, 18
        kz = hp / (La / 2)
        versant(o, (X1, Y1 + e, 318 - e * kz), (X0, Y1 + e, 318 - e * kz), (X0, ym, 318 + hp), (X1, ym, 318 + hp), "zinc", s0 + 1300)
        versant(o, (X0, Y0 - e, 318 - e * kz), (X1, Y0 - e, 318 - e * kz), (X1, ym, 318 + hp), (X0, ym, 318 + hp), "zinc", s0 + 1310)
        o += bte(madrier((X0, ym, 318 + hp + 5), (X1, ym, 318 + hp + 5), 18, 12, s0 + 1320, "zincs", (0, 1, 0), usure=.4))
        R, zr = 62.0, 318 + 62
        L = [mode(teinte(place(lathe([(.01, 0), (R, 0), (R, 1.6), (.01, 1.6)], 40, M["gaz"]), (-1, 0, zr), (0, 90, 0)), .6), "img")]
        for r, e_ in ((R + 7, 8.0), (R + 1, 4.0)):
            q = np.linspace(0, TAU, 49)
            L.append(mode(tube(np.stack([0 * q + 3, np.cos(q) * r, zr + np.sin(q) * r], 1), [e_] * 49, 8, M["nocts" if e_ > 5 else "fer"]), "img"))
        q = np.arange(16) / 16 * TAU
        L.append(mode(boyau(np.stack([0 * q + 3, np.cos(q) * (R + 7), zr + np.sin(q) * (R + 7)], 1), 9.0, 4, "nocts", True), "lo"))
        for i in range(12):
            a = i * TAU / 12
            L.append(mode(tube([(2.4, 0, zr), (2.4, math.cos(a) * R, zr + math.sin(a) * R)], [1.7] * 2, 5, M["fer"]), "img"))
        for r in (18, 33, 48):
            P = [(2.4, math.cos(i * TAU / 12 + u * TAU / 12) * r * (1 - .10 * math.sin(math.pi * u)), zr + math.sin(i * TAU / 12 + u * TAU / 12) * r * (1 - .10 * math.sin(math.pi * u))) for i in range(12) for u in (0, .25, .5, .75)]
            L.append(mode(tube(P + P[:1], [1.4] * 49, 5, M["fer"]), "img"))
        o += pose(L, (264, -131, 0))
        # Corps bas : verriere d'atelier tournee vers le sud, coulisses a linge
        T = {k: [] for k in range(4)}
        Lb = 262
        o += pose(vitrine(214, 132, s0 + 1500, "devant", "ocre", 3), (236, 159, 8))
        T[0].append((131 - 107, 131 + 107, -9, 138))
        T[1] += rangs(o, Bb, 1, 44, 4, 46, 74, s0 + 1700, 30, volets="devant") + rangs(o, Bb, 1, 160, 4, 40, 50, s0 + 1900, 30)
        murs(o, Bb, 232, s0 + 2000, T, "noct", 34, cotes_=(0, 1))
        murs(o, tuple(np.array(Bb) + (-5, 5, -5, 5)), 34, s0 + 2040, {0: [(131 - 107, 131 + 117, -9, 138)]}, "nocts", 0, bl=80, bh=34, cotes_=(0, 1))
        murs(o, (Bb[0], Bb[0] + 60, Bb[2], Bb[3]), 368, s0 + 2060, {}, "noct", 34, cotes_=(2,), vol=False)
        corniche(o, Bb, 222, 12, 13, s0 + 2100, dents=22, cotes_=(0, 1))
        o += verriere((226, 34, 244), (226, 280, 244), (-120, 280, 396), (-120, 34, 396), 7, 6, s0 + 2200, larg=6.5, lum=.52)
        versant(o, (-292, 292, 372), (-292, 26, 372), (-120, 26, 402), (-120, 292, 402), "zinc", s0 + 2300)
        o += bte(madrier((-120, 24, 402), (-120, 294, 402), 16, 12, s0 + 2310, "zincs", (1, 0, 0), usure=.4)) + bte(madrier((230, 24, 240), (230, 294, 240), 16, 12, s0 + 2311, "zincs", (1, 0, 0), usure=.4))
        f = []                                               # joue pleine sous la pente
        briques(f, 516, 164, s0 + 2320, (), lambda y: float(np.interp(y, [0, 10, 356, 400, 516], [4, 6, 158, 158, 140])), 0, 60, 26, 9, "noct", .004)
        f = mode([q for q in f if q], "img")
        f.append(mode(mesh("joue", [(-1, 0, 0), (-1, 516, 0), (-1, 516, 142), (-1, 356, 160), (-1, 6, 6)], [(0, 1, 2, 3, 4)], M["noct"], False), "lo"))
        o += cote(pose(f, (0, 0, 232)), 1, (*Bb, 0))
        o.append(boite(Bb[0], Bb[0] + 4, Bb[2], Bb[3], -40, 368, "noct"))
        q = mesh("noue", [(228, 31, 236), (-292, 31, 280), (-292, 31, 370), (-120, 31, 398), (228, 31, 246)], [(0, 1, 2, 3, 4)], M["zincs"], False)      # joue entre le pignon et la verriere
        if getN(q)[:, 1].mean() > 0:
            q.data.flip_normals()
        o += [mode(q, "img"), mode(copy(q), "lo")]
        souche_(o, -196, 170, 380, 546, 44, 100, s0 + 2400, 3)
        souche_(o, -120, -226, 380, 552, 44, 70, s0 + 2440, 2)
        guirlande(o, (-150, 130, 520), (240, -8, 330), 8, 40, s0 + 2500)
        for s in (-1, 1):                                    # mannequins de couturiere devant l'atelier
            q = lathe([(.01, 0), (13, 0), (12, 3), (2.6, 5), (2.4, 40), (11, 46), (15, 58), (10.5, 72), (15.5, 88), (13, 99), (5, 104), (4, 110), (.01, 112)], 14, M["vin" if s < 0 else "petro"])
            o.append(mode(place(q, (290, 159 + s * 96, 9), s=(.8, 1, 1)), "fin"))
        reverbere_mural(o, 264, -26, 118, s0 + 2600)
        reverbere_mural(o, 264, -236, 118, s0 + 2603)
    # Lierre et fils de soie : la ville a ete arrachee puis recousue
    pe = Peau([q for q in o if q.get("m") == "lo" and len(q.data.vertices) == 8])
    for i, (x, y, z, l) in enumerate((((276, -276, 330, 260), (-200, 292, 260, 240)), ((244, 280, 330, 250), (-280, -120, 300, 240)), ((268, -282, 300, 260), (60, 296, 200, 200)))[v]):
        L = []
        lierre(L, pe, (x, y, z), (0, g.normal() * .4, -1), l, s0 + 5200 + i, 15, .85, 1.8)
        o += mode(L, "img")
    livre(o, "Immeuble%d" % v, (640, 640, 600), 14000, 2048, 0, cible=(0, 0, 230), dist=1900, az=-32, el=34, saillie=5)


def masque(s, gai, seed, mat="laiton"):
    """Masque de theatre, face +X en x = 0, centre en (0, 0) : yeux et bouche creuses."""
    q = ico(5, M[mat], "masque")
    D_ = getV(q)
    X, Y, Z = D_.T
    r = 1 + .10 * np.exp(-((Y / .16) ** 2 + ((Z - .02) / .30) ** 2)) * (X > 0) + .05 * np.exp(-(((np.abs(Y) - .34) / .20) ** 2 + ((Z - .42 - (.06 if gai else -.05) * 0) / .07) ** 2))
    y_, z_ = (np.abs(Y) - .33) / .19, (Z - .22 + (.10 if gai else -.10) * (np.abs(Y) - .33)) / .085
    b = (Z + .38 - (1 if gai else -1) * 1.3 * (Y ** 2 - .05)) / (.10 if gai else .09)
    cr = np.maximum(np.exp(-(y_ ** 2 + z_ ** 2) ** 2), np.exp(-(b ** 2 + (Y / .36) ** 4) ** 2)) * (X > .1)
    setV(q, np.stack([X * .42, Y * .74 * (1 - .20 * np.clip(-Z, 0, 1)), Z], 1) * (r - .34 * cr)[:, None] * s)
    q.data.materials.append(M["void"])
    f = np.array([max(cr[i] for i in p.vertices) > .55 for p in q.data.polygons])
    q.data.polygons.foreach_set("material_index", f.astype(np.int32))
    return q


def draperie(w, h, seed, mat="vin", ouvert=.42, cote_=1):
    """Rideau de scene releve sur un cote, face +X."""
    v, u = np.meshgrid(np.linspace(0, 1, 26), np.linspace(0, 1, 34), indexing="ij")
    k = 1 - (1 - ouvert) * np.sin(np.clip(v / .70, 0, 1) * math.pi / 2) ** 2 + .10 * np.clip((v - .70) / .3, 0, 1)
    y = cote_ * (w / 2 - u * w * k * .98)
    x = 2.6 * np.sin(u * 40 + v * 2) * (1 - .4 * (np.abs(v - .7) < .05)) + 3
    q = nappe(np.stack([x, y, h * (1 - v)], -1), mat, t=.5 + .3 * np.sin(u * 40 + v * 2))
    if getN(q)[:, 0].mean() < 0:
        q.data.flip_normals()
    return [q, tube([(5, cote_ * (w / 2 + 1), h * .30), (7, cote_ * (w / 2 - w * ouvert * .5), h * .27), (5, cote_ * (w / 2 - w * ouvert), h * .31)], [2.4] * 3, 6, M["ocre"])]


def theatre():
    """Grand theatre de Noctaine, 900 x 1450 x 820 : marquise de verre et ampoules, loggia a colonnes et rideaux, dome de zinc, cage de scene. Entree vers +X."""
    debut()
    g = rng(7000)
    o = []
    trottoir(o, (-450, 392, -725, 725), 10, 7001, pas=66, creux=(-240, 290, -395, 395))
    for i, (x, z) in enumerate(((450, 10), (430, 20), (410, 30))):       # perron
        n = 9
        for j in range(n):
            o += bt(62, 760 / n - 1, 50 + z - 10, 7010 + i * 10 + j, ("noct", "nocts")[(i + j) % 3 == 0], (x - 31, -380 + (j + .5) * 760 / n, -40), n=9, b=3, eclats=1.2)
    o.append(boite(300, 392, -380, 380, 0, 30, "nocts"))
    # ---- Volumes
    BF, BH, BS, BC = (60, 356, -400, 400), (60, 306, -400, 400), (-250, 60, -520, 520), (-440, -200, -430, 430)
    T = {k: [] for k in range(4)}
    # Rez du foyer : cinq portes cintrees
    for i in range(5):
        y = 400 + (i - 2) * 118
        o += cote(pose(arche(76, 142, 7100 + i * 90, "nocts", "gaz", True, 22, 16, "prune"), (0, y, 30)), 0, (*BF, 0))
        T[0].append((y - 40, y + 40, 10, 176))
    for s in (-1, 1):                                        # affiches encadrees
        y = 400 + s * 344
        L = [place(taille(6, 62, 96, 7600 + s, M["laiton"], 8, 2, 0, .2), (0, 0, 0)), place(taille(6, 52, 86, 7602 + s, M["papier"], 6, .6, 0, .1), (1.6, 0, 5))]
        L += [place(q, (5, 0, 58), s=(.25, 1, 1)) for q in [masque(21, s > 0, 1, "vin" if s > 0 else "petro")]]
        L += [place(taille(2, w, 4, 7605, M["cuirs"], 4, .5, 0, 0), (5, 0, z)) for w, z in ((38, 28), (30, 20), (34, 12))]
        o += cote(pose(bte(L[0]) + bte(L[1]) + mode(L[2:], "img"), (4, y, 60)), 0, (*BF, 0))
        reverbere_mural(o, 358, s * 344, 178, 7610 + s, bras=26)
    murs(o, BF, 212, 7620, T, "noct", 10, cotes_=(0,), bl=74, bh=29)
    corniche(o, BF, 204, 13, 14, 7640, cotes_=(0,), dents=0)
    o += mode(cote([place(taille(50, 800 / 12 - 1, 8, 7650 + i, M["nocts"], 6, 1.6, .4, .3), (-25, (i + .5) * 800 / 12, 213)) for i in range(12)], 0, (*BF, 0)), "img")
    # Marquise : verre, fer, ampoules
    xa, xb, za, zb, wm = 358.0, 446.0, 200.0, 178.0, 250.0
    o += verriere((xb, -wm, zb), (xb, wm, zb), (xa, wm, za), (xa, -wm, za), 12, 3, 7700, larg=4.5)
    c = mesh("dessous", [(xb, -wm, zb - 3), (xb, wm, zb - 3), (xa, wm, za - 3), (xa, -wm, za - 3)], [(3, 2, 1, 0)], M["gaz"], False)
    o += [mode(c, "img"), mode(copy(c), "lo")]
    for a, b in (((xb, -wm, zb - 4), (xb, wm, zb - 4)), ((xa, -wm, za - 6), (xb, -wm, zb - 4)), ((xa, wm, za - 6), (xb, wm, zb - 4))):
        o += bte(madrier(a, b, 7, 24, 7720 + int(a[1]) % 7, "prune", (1, 0, 0) if a[1] != b[1] else (0, 1, 0), usure=.4))
    for i in range(21):
        o.append(mode(place(ico(2, M["gaz"]), (xb + 4.4, -wm + 6 + i * (2 * wm - 12) / 20, zb - 4), s=4.2), "img"))
    for s in (-1, 1):
        o.append(mode(place(masque(17, s > 0, 7730), (xb + 3, s * 60, zb + 16)), "fin"))
        for y in (s * 90, s * 236):                          # tirants
            fil(o, [(xa, y, 292), (xb - 6, y, zb + 5)], 1.8, "fer", 3)
    o.append(mode(place(bobine(12, 30, 7735, "laiton", "filor", .74, 2.4, seg=20)[0], (xb - 2, 0, zb + 2)), "fin"))
    # ---- Loggia : colonnes, fond en retrait, baies hautes et rideaux
    T = {k: [] for k in range(4)}
    f = []
    for i in range(5):
        y = 400 + (i - 2) * 142
        f += pose(arche(72, 146, 7800 + i * 90, "nocts", "gaz", True, 16, 11, "prune"), (0, y, 214))
        T[0].append((y - 38, y + 38, 200, 364))
        for s in (-1, 1):
            f += mode(pose(draperie(58, 128, 7850 + i, "vin", .36, s), (13, y + s * 7, 216)), "img")
    o += cote(f, 0, (*BH, 0))
    murs(o, BH, 402, 8250, T, "noct", 212, cotes_=(0,), bl=70, bh=27)
    for y in (-355, -213, -71, 71, 213, 355):
        fut(o, 334, y, 214, 396, 19, 8300 + int(y), "noct", 16, 9)
    for i in range(5):                                       # garde-corps entre colonnes
        y = (i - 2) * 142
        o += bt(12, 106, 7, 8320 + i, "noct", (346, y, 244), n=8, b=2, eclats=.6)
        o += mode([place(lathe([(3.4, 0), (3.4, 3), (2, 5), (5, 14), (2, 23), (3.4, 26), (3.4, 28)], 8, M["noct"], cap=False), (346, y - 46 + j * 11.5, 215)) for j in range(9)], "img")
        o.append(boite(343, 349, y - 50, y + 50, 214, 245, "noct"))
    BE = (60, 356, -404, 404)
    for z, h, d in ((396, 34, 0), (430, 14, 18)):            # entablement
        n = 8
        for i in range(n):
            o += bt(60 + d, 808 / n - .6 + (2 * d / n), h, 8340 + int(z) + i, "noct", (356 - 30 + d / 2, (-404 - d) + (i + .5) * (808 + 2 * d) / n, z), n=10, b=3, eclats=1.0)
    o += mode([place(taille(12, 11, 9, 8360 + i, M["noct"], 4, 1.4, 0, .1), (362, -396 + i * 24.8, 420)) for i in range(33)], "img")
    o += mode([aligne(lathe([(.01, 0), (9, 0), (8, 2), (4, 3), (.01, 3)], 14, M["laiton"]), (356.4, -372 + i * 62, 413), (370, -372 + i * 62, 413)) for i in range(13)], "img")
    # Attique cintre au milieu, grand masque double entre deux drapes de pierre
    P = [(x, y, z) for x in (300, 352) for y, z in [(-170, 444), (170, 444), (170, 486)] + [(math.cos(a) * 128, 486 + math.sin(a) * 52) for a in np.linspace(0, math.pi, 11)] + [(-170, 486)]]
    q = enveloppe(P, "noct")
    o += [mode(teinte(q, .6), "fin")]
    a = np.linspace(0, math.pi, 17)
    o.append(mode(latte(np.stack([0 * a + 348, np.cos(a) * 131, 489 + np.sin(a) * 53], 1), 20, 11, 8400, "nocts", (1, 0, 0), usure=.8), "fin"))
    for s in (-1, 1):
        o.append(mode(place(masque(33, s < 0, 8410 + s), (353, s * 37, 488), (s * -9, 0, 0)), "fin"))
        o += bt(60, 56, 16, 8415 + s, "nocts", (326, s * 170, 484), n=8, b=3)
        o += mode(pose(bobine(19, 46, 8420 + s, "laiton", "soiev", .74, 3.4, seg=22), (330, s * 170, 500)), "fin")
    versant(o, (330, -404, 444), (330, 404, 444), (60, 404, 520), (60, -404, 520), "zinc", 8450)
    for s in (-1, 1):
        pan_nu(o, [(330, s * 402, 444), (60, s * 402, 520), (60, s * 402, 430)], (0, s, 0), "nocts")
    # ---- Pavillons d'angle a petits domes carres
    for s in (-1, 1):
        B = (96, 380, *sorted((s * 400, s * 684)))
        T = {k: [] for k in range(4)}
        T[0] += rangs(o, B, 0, 44, 2, 60, 98, 8500 + s * 100, 34, bois="devant", fronton=20, verre="gaz") + rangs(o, B, 0, 232, 2, 56, 112, 8700 + s * 100, 34, balcon=True, fronton=18)
        k = 1 if s > 0 else 3
        T[k] += rangs(o, B, k, 44, 2, 56, 98, 9000 + s * 100, 34, bois="devant") + rangs(o, B, k, 236, 2, 54, 104, 9200 + s * 100, 34, fronton=18)
        murs(o, B, 424, 9400 + s * 40, T, "noct", 10, cotes_=(0, k), bl=70, bh=28)
        murs(o, B, 424, 9430 + s * 40, {}, "noct", 10, cotes_=(4 - k, 2) if False else (2,), vol=False)
        for z, h, e in ((204, 13, 13), (424, 16, 22)):
            corniche(o, B, z, h, e, 9500 + z + s * 20, dents=22 if z > 300 else 0)
        for kk in (0, k):
            o += cote([q for y in (18, 266) for z, h in ((12, 186), (218, 200)) for q in bt(10, 32, h, 9560 + kk + int(y) + z, "nocts", (1, y, z), n=10, b=2.4, eclats=1.2)], kk, (*B, 0))
        mansarde(o, B, 440, 118, 62, 34, 116, "zinc", 9600 + s * 60, 14)
        for kk in (0, k):
            o += cote(pose(lucarne_z(64, 60, 50, 9700 + kk * 40 + s, rond=True), (6, 142, 446)), kk, (*B, 0))
        cx, cy = 238, s * 542
        o.append(mode(place(lathe([(26, 588), (26, 594), (17, 598), (17, 602)], 8, M["zincs"], cap=False, smooth=False), (cx, cy, 0)), "fin"))
        o += mode([place(lathe([(14, 598), (14, 626)], 8, M["gaz"], cap=False, smooth=False), (cx, cy, 0)), place(lathe([(18, 624), (22, 628), (13, 640), (4, 652), (6, 658), (2, 664), (.2, 690)], 8, M["zinc"], smooth=False), (cx, cy, 0))], "fin")
    # ---- Salle : murs, grand dome
    T = {k: [] for k in range(4)}
    for k in (1, 3):
        T[k] += rangs(o, BS, k, 44, 2, 56, 92, 9800 + k * 100, 40) + rangs(o, BS, k, 232, 2, 54, 96, 10000 + k * 100, 40, arc=True)
    murs(o, BS, 420, 10300, T, "noct", 10, cotes_=(1, 3), bl=70, bh=28)
    corniche(o, BS, 418, 15, 18, 10340, dents=22, cotes_=(1, 3))
    for s in (-1, 1):
        versant(o, *(((60, 536, 432), (-250, 536, 432), (-250, 330, 540), (60, 330, 540)) if s > 0 else ((-250, -536, 432), (60, -536, 432), (60, -330, 540), (-250, -330, 540))), "zinc", 10360 + s)
        o += bte(madrier((62, s * 330, 544), (-252, s * 330, 544), 18, 12, 10364 + s, "zincs", (0, 1, 0), usure=.4))
        pan_nu(o, [(58, s * 536, 432), (58, s * 330, 544), (58, s * 330, 420)], (1, 0, 0), "nocts")
        pan_nu(o, [(-248, s * 536, 432), (-248, s * 330, 544), (-248, s * 330, 420)], (-1, 0, 0), "nocts")
    versant(o, (60, -330, 538), (60, 330, 538), (-252, 330, 541), (-252, -330, 541), "zinc", 10370)
    o.append(boite(-250, 57, -330, 330, 440, 536, "nocts"))
    c, R = (-50, 0), 250.0
    tourelle(o, c, R + 6, 430, 584, 10400, "noct", 62, 26, 20, 0, ((430, 446), (560, 584)), autre="nocts")
    for i in range(20):                                      # oculus eclaires du tambour
        a = (i + .5) * 18
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        if ca < -.75:
            continue
        L = [mode(place(lathe([(.01, 0), (22, 0), (22, 1.4), (.01, 1.4)], 24, M["gaz"]), (-1, 0, 0), (0, 90, 0)), "img"), mode(tube([(2, 0, -22), (2, 0, 22)], [1.6] * 2, 5, M["fer"]), "img"), mode(tube([(2, -22, 0), (2, 22, 0)], [1.6] * 2, 5, M["fer"]), "img")]
        q = np.linspace(0, TAU, 33)
        L.append(mode(tube(np.stack([0 * q + 2, np.cos(q) * 25, np.sin(q) * 25], 1), [5] * 33, 8, M["nocts"]), "img"))
        o += pose(L, (c[0] + ca * (R + 6), c[1] + sa * (R + 6), 520), (0, 0, a))
        o += bt(15, 24, 118, 10450 + i, "nocts", (c[0] + math.cos(math.radians(a + 9)) * (R + 8), math.sin(math.radians(a + 9)) * (R + 8), 446), (0, 0, a + 9), n=8, b=2.6)
    o.append(mode(place(lathe([(R, 578), (R + 12, 580), (R + 24, 588), (R + 24, 597), (R + 18, 601), (R - 20, 603)], 60, M["noct"], cap=False), (*c, 0)), "img"))
    o.append(mode(place(lathe([(R + 4, 576), (R + 25, 588), (R + 25, 600), (R - 20, 603)], 20, M["noct"], cap=False), (*c, 0)), "lo"))
    dome_z(o, c, R + 2, 602, 146, 10500, "zinc", 20, 20, .84, "laiton", 76)
    for i, a in enumerate((-60, -20, 20, 60, 100, -100)):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        o += pose(lucarne_z(54, 54, 62, 10600 + i * 30, rond=True), (c[0] + ca * (R - 4), c[1] + sa * (R - 4), 612), (0, 0, a))
    # ---- Cage de scene
    T = {k: [] for k in range(4)}
    T[2] += rangs(o, BC, 2, 60, 6, 48, 80, 10800, 50, volets="devant") + rangs(o, BC, 2, 300, 6, 44, 70, 11100, 50)
    for k in (1, 3):
        T[k] += rangs(o, BC, k, 60, 2, 48, 80, 11400 + k * 100, 40, volets="devant")
    murs(o, BC, 540, 11700, T, "nocts", 10, bl=74, bh=29)
    corniche(o, BC, 530, 14, 14, 11740)
    for s in (-1, 1):
        a = ((-186, -446, 542), (-186, 446, 542), (-320, 400, 640), (-320, -400, 640)) if s > 0 else ((-454, 446, 542), (-454, -446, 542), (-320, -400, 640), (-320, 400, 640))
        versant(o, *a, "zinc", 11760 + s)
        e = ((-186, 446, 542), (-454, 446, 542), (-320, 400, 640), (-320, 400, 640)) if s > 0 else ((-454, -446, 542), (-186, -446, 542), (-320, -400, 640), (-320, -400, 640))
        o += [mode(mesh("croupe", e[:3], [(0, 1, 2)], M["zinc"], False), "lo"), mode(mesh("croupe", e[:3], [(0, 1, 2)], M["zinc"], False), "img")]
        souche_(o, -330, s * 250, 560, 690, 44, 110, 11800 + s * 40, 3)
    o += bte(madrier((-320, -402, 644), (-320, 402, 644), 20, 13, 11790, "zincs", (1, 0, 0), usure=.4))
    # Etendards de part et d'autre, fils de soie qui recousent le dome
    for s in (-1, 1):
        banniere_(o, 372, s * 384, 402, 48, 168, 11900 + s, "vin", embleme=False)
    for i, a in enumerate((35, 150, -80)):
        t = np.linspace(-.9, .9, 24)
        b = math.radians(a)
        e = .62 + t * .34
        h_ = 15 * np.cos(t / .9 * math.pi / 2) ** .5 + 1
        r = (R + 2) * np.cos(e) ** .84 + h_ * np.cos(e)
        P = np.stack([c[0] + np.cos(b + t * .22) * r, c[1] + np.sin(b + t * .22) * r, 602 + 146 * np.sin(e) + h_ * np.sin(e)], 1)
        cable(o, P, 8.0, 11950 + i, "soie", 3, 40, 5, .4)
        for p in (P[0], P[-1]):
            anneau_os(o, p, (p[0] - c[0], p[1] - c[1], (p[2] - 600) * 2.2), 15, 5, 11960 + i)
    for i, (x, y) in enumerate(((-90, 640), (-90, -640), (-360, 620), (-360, -620), (404, 420), (404, -420))):       # becs de gaz
        fil(o, [(x, y, 0), (x, y, 120), (x, y, 150)], np.array((4.2, 3.4, 3.0)), "fer", 5)
        o.append(mode(place(lathe([(.01, 0), (13, 0), (13, 5), (8, 9), (6, 24), (4, 28)], 8, M["fer"], cap=False), (x, y, 9)), "fin"))
        L = KC.lanterne((x, y, 172), 11980 + i, 1.5, "gaz")
        o += mode(L[:3], "fin") + mode(L[3:], "img")
    pe = Peau([q for q in o if q.get("m") == "lo" and len(q.data.vertices) == 8])
    for i, (x, y, z, l) in enumerate(((384, -676, 400, 300), (378, 690, 300, 260), (-60, 526, 400, 260))):
        L = []
        lierre(L, pe, (x, y, z), (0, g.normal() * .4, -1), l, 11970 + i, 19, .85, 2.2)
        o += mode(L, "img")
    livre(o, "Theatre", (900, 1450, 820), 22000, 2048, 0, cible=(0, 0, 280), dist=2950, az=-28, el=32, saillie=6)


# ================================================================== Hautegarde : grands batiments
def caserne(v):
    """Caserne de Hautegarde, 620 x 640 x 470. 0 : galerie de bois, ratelier d'armes. 1 : tour de guet d'angle, trois portes d'ecurie."""
    debut()
    g = rng(12000 + v)
    s0 = 12000 + v * 2000
    o = []
    trottoir(o, (-310, 310, -320, 320), 9, s0 + 1, ("hautes", "haute", "hautes"), 60, "hautes", (-250, 230, -278, 278))
    B = (-262, 246, -290, 290)
    hw, hf = 236, 196
    T = {k: [] for k in range(4)}
    if v == 0:
        o += cote(pose(arche(96, 146, s0 + 10, "hautes", "void", "plein", 28, 22, "chene"), (0, 290, 9)), 0, (*B, 0))
        T[0].append((290 - 52, 290 + 52, -9, 156))
        for y in (110, 470):
            o += cote(pose(arche(56, 92, s0 + 100 + y, "hautes", "gaz", True, 22, 15, "petrole"), (0, y, 48)), 0, (*B, 0))
            T[0].append((y - 30, y + 30, 44, 142))
    else:
        for i, y in enumerate((160, 300, 440)):
            o += cote(pose(arche(88, 134, s0 + 10 + i * 90, "hautes", "void", "plein", 26, 20, "chene"), (0, y, 9)), 0, (*B, 0))
            T[0].append((y - 48, y + 48, -9, 146))
    for k, n in ((1, 3), (3, 3), (2, 4)):
        T[k] += rangs(o, B, k, 62, n, 42, 66, s0 + 400 + k * 200, 40, pierre="hautes", bois="chene", volets="devant", clef=False)
    murs(o, B, hw, s0 + 1000, T, "haute", 40, bl=62, bh=31)
    murs(o, tuple(np.array(B) + (-7, 7, -7, 7)), 42, s0 + 1040, {0: [(a + 7, b + 7, c, d) for a, b, c, d in T[0] if c < 0]}, "hautes", 0, bl=84, bh=42)
    # Contreforts a glacis
    for k in range(4):
        L = long_cote(B, k)
        for y in ((14, L - 14) if k == 0 else (14, L * .5, L - 14) if k == 2 else (14, L - 14)):
            f = bt(40, 34, 150, s0 + 1100 + k * 7 + int(y), "hautes", (10, y, 0), n=11, b=4, eclats=1.6)
            q = place(taille(34, 30, 46, s0 + 1140 + k * 7 + int(y), M["haute"], 10, 3, 1), (8, y, 149))
            P = getV(q)
            P[:, 0] = np.where(P[:, 2] > 170, np.minimum(P[:, 0], 6), P[:, 0])
            setV(q, P)
            f.append(mode(q, "fin"))
            o += cote(f, k, (*B, 0))
    corniche(o, B, hw - 6, 13, 13, s0 + 1200, "hautes", cotes_=(0, 2), dents=30, denth=13)
    for k in (1, 3):                                         # pignons
        o += cote(pose(arche(46, 74, s0 + 1220 + k * 50, "hautes", "gaz", True, 20, 13, "chene"), (0, 254, hw + 34)), k, (*B, 0))
        pignon_h(o, B, k, hw, hf, s0 + 1300 + k * 20, "haute", rive="hautes", trous=((254 - 26, 254 + 26, 30, 112),))
    X0, X1, Y0, Y1 = B
    xm, kz, e = (X0 + X1) / 2, hf / ((X1 - X0) / 2), 26
    yy0, yy1 = Y0 + 14, Y1 - 14
    versant(o, (X1 + e, yy0, hw + 6 - e * kz), (X1 + e, yy1, hw + 6 - e * kz), (xm, yy1, hw + 6 + hf), (xm, yy0, hw + 6 + hf), "petrole", s0 + 1400)
    versant(o, (X0 - e, yy1, hw + 6 - e * kz), (X0 - e, yy0, hw + 6 - e * kz), (xm, yy0, hw + 6 + hf), (xm, yy1, hw + 6 + hf), "petrole", s0 + 1410)
    n = 13
    for i in range(n):                                       # faitieres
        o += bte(place(taille(34, (yy1 - yy0) / n - 1, 13, s0 + 1420 + i, M["petrole"], 8, 4, .5), (xm, yy0 + (i + .5) * (yy1 - yy0) / n, hw + hf + 4)))
    for s in (-1, 1):
        o.append(mode(place(lathe([(.01, 0), (9, 0), (6, 8), (10, 15), (4, 23), (2, 38), (.2, 56)], 9, M["laiton"], smooth=False), (xm, s * 286, hw + hf + 8), s=.6), "fin"))
    # Lucarnes de guet
    for i, y in enumerate((-170, 0, 170) if v == 0 else (-60, 120)):
        w, h, d = 66.0, 58.0, 120.0
        z = hw + 50
        x = X1 + e - (z - (hw + 6 - e * kz)) / kz
        L = baie(0, 12, 34, 40, s0 + 1500 + i * 40, "hautes", "chene", "gaz", clef=False)
        L += corps_lucarne(w, h, d, 34, 12, 52, s0 + 1540 + i * 9, "haute")
        kk = 40 / (w / 2)
        for s in (-1, 1):
            a = [(14, s * (w / 2 + 10), h - 10 * kk), (-d, s * (w / 2 + 10), h - 10 * kk), (-d, 0, h + 40), (14, 0, h + 40)]
            if s < 0:
                a = [a[1], a[0], a[3], a[2]]
            versant(L, *a, "petrole", s0 + 1560 + i * 4 + s)
        q = mesh("pignon", [(0, -w / 2, h), (0, w / 2, h), (0, 0, h + 40)], [(0, 1, 2)], M["haute"], False)
        L += [mode(q, "img"), mode(copy(q), "lo")]
        L += bte(madrier((-d, 0, h + 43), (16, 0, h + 43), 11, 8, s0 + 1590 + i, "petrole", (0, 1, 0), usure=.4))
        o += pose(L, (x, y, z))
    for i, (x, y) in enumerate(((-120, -190), (-120, 150)) if v == 0 else ((-110, 200),)):
        souche_(o, x, y, 330, 420, 46, 62, s0 + 1650 + i * 40, 2, "hautes")
    if v == 0:
        # Galerie de bois devant : poteaux, appentis d'ardoise
        for i, y in enumerate((-262, -112, 112, 262)):
            o += bte(madrier((296, y, 6), (296, y, 160), 15, 15, s0 + 1700 + i, "poutre"))
            o += bt(26, 26, 16, s0 + 1705 + i, "hautes", (296, y, 0), n=7, b=3)
            for s in (-1, 1):
                if abs(y + s * 40) < 262:
                    o.append(mode(madrier((296, y + s * 4, 118), (296, y + s * 40, 156), 9, 9, s0 + 1710 + i * 2 + s, "poutre"), "fin"))
        o += bte(madrier((294, -286, 163), (294, 286, 163), 15, 17, s0 + 1720, "poutre"))
        versant(o, (314, -292, 172), (314, 292, 172), (244, 292, 218), (244, -292, 218), "petrole", s0 + 1730)
        banniere_(o, 262, -112, 206, 54, 128, s0 + 1740)
        banniere_(o, 262, 112, 206, 54, 128, s0 + 1744)
        # Ratelier d'armes et boucliers
        o += bte(madrier((280, 160, 62), (280, 252, 62), 8, 7, s0 + 1750, "wood"))
        for i in range(5):
            y = 168 + i * 19
            o.append(mode(madrier((276, y, 10), (283, y + 1, 128), 4, 4, s0 + 1760 + i, "wood", usure=.4), "fin"))
            o.append(mode(aligne(lathe([(.01, 0), (3, 0), (6, 8), (3.4, 20), (.2, 32)], 6, M["argent"], smooth=False), (283, y + 1, 126), (284.6, y + 1.2, 158)), "fin"))
        for i, y in enumerate((-226, -170)):
            q = lathe([(.01, 9), (8, 8), (9, 5), (24, 2.6), (27, 3.4), (28, 0), (.01, -2)], 22, M[("petro", "laiton")[i]])
            o.append(mode(aligne(q, (278, y, 36), (284, y, 40.4)), "fin"))
    else:
        # Tour de guet
        c, R = np.array((200.0, -224.0)), 76.0
        tourelle(o, c, R, 0, 326, s0 + 1700, "haute", 48, 30, 14, 10, ((0, 40), (170, 200)))
        for a, z in ((0, 90), (-60, 170), (0, 236), (-90, 250), (70, 250)):
            ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            L = [place(taille(9, 34, 62, s0 + 1720, M["hautes"], 9, 2.6, .6), (0, 0, 0)), place(taille(7, 9, 46, s0 + 1721, M["gaz"], 4, .4, 0, 0), (2, 0, 8))]
            o += pose(mode(L, "img"), (c[0] + ca * (R - 2), c[1] + sa * (R - 2), z), (0, 0, a))
        couronne(o, c, R, 346, 8, s0 + 1730, 22, 36, encorb=12)
        cone(o, c, R - 6, 352, 428, s0 + 1800, n=14, bh=24, bl=22)
        banniere_(o, c[0] + R + 4, c[1], 214, 46, 112, s0 + 1850)
        # Abreuvoir, foin, tonneaux
        o += bt(44, 92, 34, s0 + 1860, "hautes", (282, 232, 8), n=11, b=4, eclats=1.4)
        o.append(mode(place(taille(32, 80, 3, s0 + 1861, M["eau" if "eau" in M else "vitren"], 5, .4, 0, 0), (282, 232, 40)), "img"))
        for i, (x, y) in enumerate(((280, 80), (286, 52))):
            q = lathe([(.01, 0), (14, 0), (18.6, 20), (18.6, 26), (14, 46), (12, 46), (12, 43), (.01, 43)], 14, M["chene"])
            o.append(mode(place(q, (x, y, 9)), "fin"))
            o += mode([place(lathe([(r, z - 2), (r + 1, z - 2), (r + 1, z + 2), (r, z + 2)], 20, M["fer"], cap=False), (x, y, 9)) for r, z in ((17, 10), (17, 36))], "img")
    pe = Peau([q for q in o if q.get("m") == "lo" and len(q.data.vertices) == 8])
    for i, (x, y, z, l) in enumerate(((258, 292, 220, 220), (-200, 300, 230, 200), (-120, -300, 230, 220))):
        L = []
        lierre(L, pe, (x, y, z), (0, g.normal() * .4, -1), l, s0 + 1900 + i, 16, .85, 2.0)
        o += mode(L, "img")
    livre(o, "Caserne%d" % v, (620, 640, 470), 12000, 2048, 0, cible=(0, 0, 180), dist=1750, az=-32, el=34, saillie=5)


def arc_boutant(o, a, b, larg, seed, mat="haute", fleche=60.0):
    """Pont volant : tablier droit de a a b, arc dessous, parapets."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = b - a
    L = float(np.linalg.norm(d))
    az = math.degrees(math.atan2(d[1], d[0])) - 90
    n = 25
    t = np.linspace(0, L, n)
    zb = -14 - fleche * (np.abs(2 * t / L - 1)) ** 2.4
    V, F = [], []
    for x in (-larg / 2, larg / 2):
        V += [(x, y, 0) for y in t] + [(x, y, z) for y, z in zip(t, zb)]
    for i in range(n - 1):
        F += [(i, n + i, n + i + 1, i + 1), (2 * n + i, 2 * n + i + 1, 3 * n + i + 1, 3 * n + i), (i, i + 1, 2 * n + i + 1, 2 * n + i), (n + i, 3 * n + i, 3 * n + i + 1, n + i + 1)]
    P = [mode(mesh("arc", V, [q[::-1] for q in F], M["hautes"], False), "lo")]
    m = int(L / 26)
    for i in range(m):                                       # claveaux et tablier
        y = (i + .5) * L / m
        z = float(np.interp(y, t, zb))
        for s in (-1, 1):
            P.append(mode(place(taille(8, L / m - 1.2, 22, seed + i * 3, M["hautes"], 7, 2, .5, .4), (s * (larg / 2 - 3), y, z)), "img"))
            if z < -40:
                P.append(mode(place(taille(6, L / m - 1.2, -z - 24, seed + i * 3 + 1, M[mat], 7, 2, .5, .4), (s * (larg / 2 - 2.6), y, z + 23)), "img"))
        P.append(mode(place(taille(larg - 14, L / m - 1.2, 6, seed + i * 3 + 2, M[mat], 7, 2, .5, .4), (0, y, -3)), "img"))
    for s in (-1, 1):
        P += bt(11, L, 26, seed + 90 + s, mat, (s * (larg / 2 - 4), L / 2, -4), n=14, b=3, eclats=1.4)
    o += pose(P, tuple(a), (0, 0, az))


def donjon():
    """Donjon de Hautegarde, 1200 x 1200 x 1050 : roc, enceinte basse a quatre tours, corps de logis, tour haute, ponts volants, chatelet vers +X."""
    debut()
    g = rng(15000)
    o = []
    # ---- Roc
    zc = 118.0
    for i in range(44):
        a = i * TAU / 44 + g.normal() * .02
        if abs(math.degrees(math.atan2(math.sin(a), math.cos(a)))) < 17:
            continue
        k = 1 / max(abs(math.cos(a)), abs(math.sin(a))) ** .62
        for z0, z1, r in ((-42, 66, 508), (40, 124, 478)):
            w = g.uniform(92, 128)
            q = banc(g.uniform(110, 150), w, (z1 - z0) * 1.12, 15010 + i * 3 + int(z0 > 0), ("rocf", "hautes", "rocf")[int(g.integers(3))], 13, 9)
            c = np.array((math.cos(a) * r * k, math.sin(a) * r * k))
            c = np.clip(c, -520, 520)
            o.append(place(q, (*c, (z0 + z1) / 2), (g.normal() * 3, g.normal() * 3, math.degrees(a) + g.normal() * 6)))
            P = getV(q)
            P[:, :2] = np.clip(P[:, :2], -598, 598)
            setV(q, P)
    o.append(mode(boite(-500, 440, -500, 500, -30, 112), "masse"))
    # ---- Enceinte basse
    E, he = (-452, 452, -452, 452), 316
    cour = 120
    murs(o, E, he, 15200, {0: [(452 - 120, 452 + 120, 0, 400)]}, "haute", cour - 30, bas=cour - 30, bl=72, bh=32, vol=False)
    o += [boite(E[0], E[0] + 62, E[2], E[3], cour - 30, he, "haute"), boite(E[1] - 62, E[1], E[2], E[3], cour - 30, he, "haute"), boite(E[0] + 62, E[1] - 62, E[2], E[2] + 62, cour - 30, he, "haute"), boite(E[0] + 62, E[1] - 62, E[3] - 62, E[3], cour - 30, he, "haute")]
    EI = (E[0] + 62, E[1] - 62, E[2] + 62, E[3] - 62)
    for k in range(4):                                       # face interieure et chemin de ronde
        L = long_cote(EI, k)
        f = []
        briques(f, L, he, 15240 + k * 9, (), None, cour, 72, 32, 9, "hautes", .004)
        f = mode([q for q in f if q], "img")
        for q in f:
            setV(q, getV(q) * (-1, -1, 1) + (0, L, 0))
        o += cote(f, k, (*EI, 0))
        L = long_cote(E, k)
        m = int(L / 60)
        o += mode(cote([place(taille(58, L / m - 1.4, 7, 15280 + k * 20 + i, M[("haute", "hautes")[int(g.integers(2))]], 7, 2, .5, .3), (-31, (i + .5) * L / m, he - 5)) for i in range(m)], k, (*E, 0)), "img")
        c0, c1 = 90, L - 90
        seg = [(c0, L / 2 - 150), (L / 2 + 150, c1)] if k == 0 else [(c0, c1)]
        for j, (u, w) in enumerate(seg):
            L2 = []
            creneaux(L2, (-14, u, he), (-14, w, he), int((w - u) / 74), 15400 + k * 60 + j * 30, 30, 42, .56)
            o += cote(L2, k, (*E, 0))
        o += mode(cote([place(taille(24, 14, 26, 15640 + k * 20 + i, M["hautes"], 6, 3, .4, .2), (4, 60 + i * (L - 120) / 13, he - 30)) for i in range(14)], k, (*E, 0)), "img")
    # Cour pavee
    trottoir_haut(o, (-392, 392, -392, 392), cour, 15700)
    # ---- Quatre tours
    for i, (sx, sy) in enumerate(((1, -1), (1, 1), (-1, 1), (-1, -1))):
        c, R = np.array((sx * 462.0, sy * 462.0)), 104.0
        h = (430, 470, 510, 450)[i]
        tourelle(o, c, R, 20, h - 30, 15800 + i * 40, "haute", 58, 32, 16, 20, ((20, 90), (h - 120, h - 90)))
        for a, z in ((math.degrees(math.atan2(sy, sx)), 200), (0 if sx > 0 else 180, 300), (90 * sy, 300)):
            ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            L = [place(taille(9, 40, 82, 15900, M["hautes"], 9, 2.6, .6), (0, 0, 0)), place(taille(7, 11, 62, 15901, M["gaz"], 4, .4, 0, 0), (2, 0, 10))]
            o += pose(mode(L, "img"), (c[0] + ca * (R - 1), c[1] + sa * (R - 1), z), (0, 0, a))
        couronne(o, c, R, h, 10, 15950 + i * 100, 26, 40, encorb=16)
        cone(o, c, R - 10, h + 8, h + 190, 16400 + i * 30, n=16, bh=30, bl=27)
    # ---- Corps de logis
    B, z1 = (-262, 236, -250, 250), 640
    T = {k: [] for k in range(4)}
    for k in range(4):
        n = 4
        T[k] += rangs(o, B, k, 372, n, 50, 88, 16600 + k * 300, 44, pierre="hautes", bois="chene", arc=True, verre="gaz" if k == 0 else None) + rangs(o, B, k, 520, n, 44, 64, 17800 + k * 300, 44, pierre="hautes", bois="chene", clef=False)
    o += cote(pose(arche(110, 172, 19000, "hautes", "gaz", True, 30, 24, "chene"), (0, 250, cour)), 0, (*B, 0))
    T[0].append((250 - 60, 250 + 60, 100, 306))
    murs(o, B, z1, 19100, T, "haute", cour, bl=68, bh=32)
    for k in range(4):
        L = long_cote(B, k)
        f = []
        for y in (16, L - 16):
            f += bt(34, 44, 330, 19200 + k * 9 + int(y) % 7, "hautes", (4, y, cour), n=14, b=4, eclats=1.8)
        o += cote(f, k, (*B, 0))
        o += mode(cote([place(taille(5, 34, 17, 19240 + k * 20 + i, M["petrole"], 6, 1.6, .3, .2), (1, 20 + (i + .5) * (L - 40) / 12, 600)) for i in range(12)], k, (*B, 0)), "img")
        o += mode(cote([place(taille(28, 16, 30, 19340 + k * 20 + i, M["hautes"], 6, 3, .4, .2), (6, 40 + i * (L - 80) / 9, z1 - 34)) for i in range(10)], k, (*B, 0)), "img")
    corniche(o, B, z1 - 4, 18, 20, 19400, "haute")
    for k in range(4):
        L2 = []
        creneaux(L2, (4, 70, z1 + 13), (4, long_cote(B, k) - 70, z1 + 13), 4, 19500 + k * 30, 28, 40, .56)
        o += cote(L2, k, (*B, 0))
    for i, (sx, sy) in enumerate(((1, -1), (1, 1), (-1, 1), (-1, -1))):       # echauguettes
        c, R = np.array(((236 if sx > 0 else -262) + sx * 4.0, sy * 254.0)), 52.0
        tourelle(o, c, R, 520, 700, 19700 + i * 30, "haute", 38, 30, 12, 0, ((660, 700),))
        o.append(mode(place(lathe([(.01, 440), (12, 452), (26, 480), (R + 3, 512), (R + 3, 524)], 12, M["hautes"], cap=False), (*c, 0)), "fin"))
        a = math.degrees(math.atan2(sy, sx))
        for da in (-45, 45):
            ca, sa = math.cos(math.radians(a + da)), math.sin(math.radians(a + da))
            o += pose(mode([place(taille(7, 26, 52, 19800, M["hautes"], 8, 2, .5), (0, 0, 0)), place(taille(6, 8, 38, 19801, M["gaz"], 4, .4, 0, 0), (2, 0, 7))], "img"), (c[0] + ca * (R - 1), c[1] + sa * (R - 1), 606), (0, 0, a + da))
        cone(o, c, R + 12, 702, 836, 19850 + i * 20, n=12, bh=26, bl=22)
    # Toit du logis et tour haute
    C0, C1 = coins(B, 34, z1 + 14), coins(B, 176, z1 + 130)
    for k in range(4):
        j = (k + 1) % 4
        versant(o, C0[k], C0[j], C1[j], C1[k], "petrole", 20000 + k * 9)
        o += bte(madrier(C0[k] + (0, 0, 5), C1[k] + (0, 0, 5), 13, 10, 20050 + k, "petrole", (0, 0, 1), usure=.4))
    c, R = np.array((-13.0, 0.0)), 92.0
    tourelle(o, c, R, 700, 872, 20100, "haute", 52, 30, 14, 0, ((830, 872),))
    for i in range(8):
        a = i * 45
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        o += pose(arche(34, 62, 20200 + i * 80, "hautes", "gaz", True, 14, 9, "chene"), (c[0] + ca * (R - 1), c[1] + sa * (R - 1), 768), (0, 0, a))
    couronne(o, c, R, 884, 10, 20900, 24, 34, encorb=14)
    cone(o, c, R - 6, 890, 1012, 21000, n=14, bh=28, bl=25, epi=False)
    o.append(mode(place(lathe([(.01, 0), (10, 0), (6, 8), (11, 16), (5, 24), (2.4, 38), (.2, 54)], 9, M["laiton"], smooth=False), (*c, 1000)), "fin"))
    # ---- Ponts volants du logis aux tours
    for i, (sx, sy) in enumerate(((1, -1), (1, 1), (-1, 1), (-1, -1))):
        arc_boutant(o, ((228 if sx > 0 else -254), sy * 242, 372), (sx * 400, sy * 400, 372), 58, 21100 + i * 200, fleche=70)
    # ---- Chatelet : deux tours, porte ferree, chaussee
    for s in (-1, 1):
        c, R = np.array((490.0, s * 132.0)), 76.0
        tourelle(o, c, R, -40, 372, 22000 + s * 40, "haute", 52, 32, 14, 16, ((-40, 40), (250, 280)))
        for a, z in ((0, 120), (0, 236), (s * 60, 236)):
            ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            o += pose(mode([place(taille(9, 36, 72, 22100, M["hautes"], 9, 2.6, .6), (0, 0, 0)), place(taille(7, 10, 54, 22101, M["gaz"], 4, .4, 0, 0), (2, 0, 9))], "img"), (c[0] + ca * (R + 4 - z * .02), c[1] + sa * (R + 4 - z * .02), z), (0, 0, a))
        couronne(o, c, R, 394, 8, 22200 + s * 60, 24, 38, encorb=14)
        cone(o, c, R - 6, 402, 540, 22400 + s * 20, n=14, bh=28, bl=25)
    BP = (380, 500, -72, 72)
    murs(o, BP, 330, 22500, {0: [(72 - 50, 72 + 50, -40, 220)]}, "haute", -40, cotes_=(0, 2), bl=60, bh=30)
    o += cote(pose(arche(92, 176, 22600, "hautes", "void", "plein", 34, 24, "chene"), (0, 72, 6)), 0, (*BP, 0))
    creneaux(o, (486, -60, 330), (486, 60, 330), 2, 22700, 28, 40, .6)
    o += mode([place(taille(5, 24, 14, 22710 + i, M["petrole"], 6, 1.6, .3, .2), (501, -44 + i * 29.5, 300)) for i in range(4)], "img")
    banniere_(o, 508, 0, 318, 66, 104, 22720)
    for i in range(5):                                       # chaussee
        for j in range(3):
            o.append(mode(place(taille(32, 46, 10, 22730 + i * 3 + j, M[("haute", "hautes")[int(g.integers(2))]], 8, 2.6, .8, .4), (450 + i * 33, (j - 1) * 48, 0)), "img"))
    o.append(boite(430, 600, -76, 76, -40, 9, "hautes"))
    for s in (-1, 1):
        o += bt(34, 26, 86, 22760 + s, "haute", (580, s * 82, -40), n=9, b=4, eclats=1.4) + bt(42, 34, 12, 22763 + s, "hautes", (580, s * 82, 45), n=9, b=3)
        L = KC.lanterne((580, s * 82, 92), 22770 + s, 1.6, "gaz")
        o += mode(L[:3], "fin") + mode(L[3:], "img")
    for s in (-1, 1):
        banniere_(o, 242, s * 176, 590, 74, 206, 22780 + s)
    # Cour : puits, caisses
    q = lathe([(24, 0), (34, 0), (34, 26), (37, 28), (37, 34), (25, 34), (25, 10), (.01, 10)], 14, M["hautes"], smooth=False)
    o.append(mode(place(q, (318, 220, cour)), "fin"))
    for i, (x, y, s) in enumerate(((330, -230, 40), (300, -262, 34), (322, -268, 28))):
        o += mode(KC.caisse_(s, 22800 + i, (x, y, cour + 1), i * 23), "img")
        o.append(mode(place(boite(-s / 2, s / 2, -s / 2, s / 2, 0, s, "wood"), (x, y, cour + 1), (0, 0, i * 23)), "lo"))
    # La Tisseuse a recousu le donjon : trois grands points sur le logis
    pe = Peau([q for q in o if q.get("m") == "lo" and len(q.data.vertices) == 8])
    for i, (x, y, z, l) in enumerate(((460, 300, 300, 300), (460, -260, 300, 260), (240, 120, 340, 260), (-200, 470, 300, 260), (60, -462, 300, 280))):
        L = []
        lierre(L, pe, (x, y, z), (0, g.normal() * .4, -1), l, 22900 + i, 22, .85, 2.4)
        o += mode(L, "img")
    livre(o, "Donjon", (1200, 1200, 1050), 21000, 2048, .68, cible=(0, 0, 400), dist=2950, az=-30, el=32, maille=6, saillie=7)


def trottoir_haut(o, B, z, seed):
    """Cour pavee en hauteur."""
    g = rng(seed)
    X0, X1, Y0, Y1 = B
    K = {}
    for i in range(int((Y1 - Y0) / 46)):
        for j in range(int((X1 - X0) / 62) + 1):
            x = X0 + (j + .5 * (i % 2)) * 62
            a, b = max(x, X0), min(x + 62, X1)
            if b - a > 6:
                K.setdefault(("hautes", "haute", "hautes")[int(g.integers(3))], []).append((((a + b) / 2, Y0 + (i + .5) * 46, z - 4 + g.normal() * .5), b - a - 2))
    for k, (m, L) in enumerate(K.items()):
        o.append(mode(ecailles([q[0] for q in L], XX, YY, [q[1] for q in L], 44, 7, seed + k, m, jeu=.02, ch=.22, dev=.008), "img"))
    q = mesh("cour", [(X0, Y0, z), (X1, Y0, z), (X1, Y1, z), (X0, Y1, z)], [(0, 1, 2, 3)], M["hautes"], False)
    o.append(mode(q, "lo"))


def raccord():
    """Controle : les modules bout a bout, au pas du jeu (coutures tous les 400, enceinte tous les 300), modele detaille, sans cuisson ni export."""
    esp = globals()
    vrai, deb = livre, debut
    for nom, pas, L, cible, dist in (("coutures", 400, ((couture, 0), (couture, 1), (couture, 2)), (0, 0, 90), 1900), ("enceinte", 300, ((enceinte, 0), (enceinte, 1), (enceinte, 0), (None, 0)), (0, 0, 150), 2300)):
        deb()
        esp["debut"] = lambda: None
        garde = []
        for i, (f, v) in enumerate(L):
            y = (i - 1) * pas

            def recolte(o, nom_, *a, **k):
                for q in [q for q in o if q]:
                    if q.get("m") in ("lo", "masse"):
                        bpy.data.objects.remove(q)
                    else:
                        garde.append(place(q, (0, y, 0)))
            esp["livre"] = recolte
            if f:
                f(v)
            else:                                            # tour de bout, collee au dernier module
                y = (i - 1) * pas - 150 + 165
                enceintebout()
        noms = {q.name for q in garde}
        for q in [q for q in bpy.data.objects if q.type == "MESH" and q.name not in noms]:
            bpy.data.objects.remove(q)
        join(garde, "raccord")
        ESSAI[0] = True
        preview("SM_K_raccord_" + nom, cible, dist, az=-20, el=40, samples=28, res=(1100, 800))
        preview("SM_K_raccord_" + nom + "_jeu", cible, dist, az=0, el=56, samples=28, res=(1100, 800))
        esp["livre"], esp["debut"] = vrai, deb


if __name__ == "__main__":
    KV.lance(globals())
