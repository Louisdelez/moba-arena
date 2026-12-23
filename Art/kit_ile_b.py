"""Kit de l'Ile Recousue, lot B : Sahr-Vey, Cindrefer, Hoshira, Tlaccan, Les Marches, Grom, Canopees d'Ilune, Sel-Morne, Lys-Profonde, L'Envers, Orsombre.

Lancer : pool.ps1 -Max 1 'kit_ile_b:pyramide'      (pyramide essai : apercu rapide sans cuisson)
Repere : pivot au sol au milieu de la base, pieces longues sur Y, face vers +X, pied enterre de 40.
Chaque piece est modelisee en detail, puis une peau legere est tiree autour (budget de triangles) et recoit la cuisson du modele detaille.
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import openvdb

import kit_cratere as KC
import kit_val as KV
from kit_cratere import (bride, briques, conduit, cote, ecailles, engrenage, fenetre, libres, pan, porte, rivets, YY, ZZ)
from kit_pont import aiguille, enveloppe, face_x
from kit_val import *

XX = np.array((1.0, 0, 0))
from sdf import limb


def pose(L, loc=(0, 0, 0), r=(0, 0, 0), s=1.0):
    """Comme KV.pose, en sautant les pieces vides (vitre toute cassee, rang manquant)."""
    L[:] = [q for q in L if q]
    return KV.pose(L, loc, r, s)


# ================================================================== Matieres
def mats():
    KC.mats()
    Q = U.M
    pi = dict(edge=1.3, cavity=.95, ao=18, bump=.5, bump_scale=.2)
    # Sahr-Vey
    Q["adobe"] = paint("pierre_adobe", (.100, .054, .031), (.270, .158, .088), (.450, .305, .188), .028, .93, tint=.8, **pi)
    Q["crue"] = paint("pierre_crue", (.110, .052, .030), (.255, .130, .070), (.400, .235, .132), .05, .9, tint=.75, **{**pi, "ao": 10})
    Q["suie"] = paint("pierre_suie", (.018, .013, .013), (.056, .038, .031), (.115, .078, .058), .05, .9, tint=.9, **{**pi, "ao": 10})
    Q["gres"] = paint("pierre_gres", (.082, .058, .042), (.230, .170, .122), (.415, .330, .240), .032, .88, tint=.9, **pi)
    Q["gress"] = paint("pierre_gres_sombre", (.050, .036, .028), (.142, .104, .076), (.275, .212, .156), .032, .9, tint=.9, **pi)
    Q["verre"] = paint("lampe_verre", (.085, .016, .007), (.330, .072, .012), (.740, .290, .060), .018, .22, tint=.95, emis=.42, doux=.9, edge=1.6, cavity=.6, ao=16, cool=0, genre=None)
    Q["fusion"] = paint("braise_fusion", (.34, .040, .005), (.80, .165, .016), (1.0, .48, .09), .022, .5, tint=.9, emis=.80, doux=.6, edge=.2, cavity=.1, ao=4, cool=0, genre=None)
    # Tlaccan
    Q["calc"] = paint("pierre_calcaire", (.062, .064, .054), (.180, .176, .142), (.350, .334, .268), .032, .86, tint=.8, moss=.30, **pi)
    Q["calcs"] = paint("pierre_calcaire_sombre", (.036, .040, .038), (.108, .110, .094), (.225, .220, .182), .032, .88, tint=.8, moss=.45, **pi)
    Q["rougeoc"] = paint("pierre_rouge", (.070, .022, .016), (.200, .062, .040), (.360, .160, .105), .032, .9, tint=.7, **pi)
    Q["jungle"] = paint("feuille_jungle", (.008, .022, .012), (.030, .078, .026), (.130, .215, .055), .045, .62, tint=1.6, edge=1.0, bump=.2, ao=16, cavity=.95, cool=.2, genre=None)
    Q["jade"] = paint("rune_jade", (.006, .095, .070), (.026, .330, .225), (.330, .800, .560), .04, .35, tint=.7, emis=.75, doux=.5, edge=.3, cavity=.2, ao=4, cool=0, genre=None)
    # Hoshira
    Q["tuile"] = paint("pierre_tuile", (.010, .021, .032), (.029, .064, .087), (.084, .148, .176), .05, .55, tint=.7, **{**pi, "ao": 10})
    Q["laque"] = paint("bois_laque", (.030, .013, .012), (.100, .040, .030), (.225, .110, .078), .05, .75, tint=.8, streak=(1, 1, .14), edge=1.3, ao=12, bump=.5, bump_scale=.4)
    Q["papier"] = paint("lampe_papier", (.38, .058, .014), (.78, .230, .045), (.98, .520, .165), .045, .5, tint=.7, emis=.72, doux=.4, edge=.3, cavity=.4, ao=6, cool=0, genre=None)
    # Les Marches
    Q["grange"] = paint("bois_grange", (.050, .018, .015), (.158, .056, .042), (.295, .140, .105), .05, .9, tint=1.1, streak=(1, 1, .12), edge=1.2, ao=12, bump=.6, bump_scale=.4)
    Q["long"] = paint("bois_long", (.034, .023, .018), (.105, .073, .054), (.235, .176, .128), .05, .9, tint=.9, streak=(1, .12, 1), edge=1.3, ao=12, bump=.6, bump_scale=.4)
    Q["spectre"] = paint("lampe_spectre", (.008, .090, .105), (.040, .330, .330), (.380, .820, .740), .04, .35, tint=.8, emis=.70, doux=.5, edge=.3, cavity=.3, ao=5, cool=0, genre=None)
    Q["noirci"] = paint("fer_noirci", (.014, .015, .020), (.045, .047, .058), (.140, .142, .160), .05, .5, .75, tint=.6, edge=1.5, cavity=.95, ao=12, bump=.4, bump_scale=.4)
    Q["peint"] = paint("metal_peint", (.055, .014, .014), (.170, .040, .032), (.330, .110, .075), .05, .55, .40, tint=.6, edge=1.4, cavity=.95, ao=12, bump=.4, bump_scale=.4)
    # Grom
    Q["granit"] = paint("pierre_granit", (.076, .076, .086), (.205, .203, .216), (.400, .388, .380), .03, .84, tint=.8, moss=.08, **pi)
    Q["granits"] = paint("pierre_granit_sombre", (.044, .044, .054), (.122, .120, .134), (.258, .250, .252), .03, .86, tint=.8, moss=.12, **pi)
    # Ilune
    Q["ecorce"] = paint("racine_geante", (.026, .021, .024), (.104, .084, .080), (.255, .218, .196), .03, .86, tint=.8, edge=1.3, cavity=.95, ao=22, bump=.6, moss=.42, bump_scale=.3)
    Q["ilune"] = paint("feuille_ilune", (.008, .020, .026), (.026, .070, .066), (.120, .215, .150), .04, .6, tint=1.6, edge=1.0, bump=.2, ao=18, cavity=.95, cool=.2, genre=None)
    Q["seve"] = paint("lampe_seve", (.36, .115, .014), (.80, .360, .050), (1.0, .700, .240), .05, .35, tint=.6, emis=.72, doux=.5, edge=.4, cavity=.3, ao=5, cool=0, genre=None)
    # Sel-Morne
    Q["gris"] = paint("bois_gris", (.040, .037, .038), (.128, .118, .110), (.285, .265, .238), .05, .92, tint=.9, streak=(1, 1, .12), edge=1.3, ao=12, bump=.6, moss=.10, bump_scale=.4)
    Q["chaume"] = paint("bois_chaume", (.040, .032, .022), (.128, .102, .064), (.270, .225, .148), .07, .95, tint=1.3, streak=(1, 1, .10), edge=.9, ao=12, bump=.7, bump_scale=.6, genre=None)
    Q["sel"] = paint("pierre_sel", (.180, .180, .222), (.355, .350, .378), (.620, .595, .565), .035, .55, tint=.9, edge=1.2, cavity=.9, ao=16, bump=.4, bump_scale=.3)
    Q["saum"] = paint("pierre_saumure", (.130, .110, .112), (.300, .262, .250), (.560, .500, .455), .03, .6, tint=.8, edge=1.0, cavity=.95, ao=18, bump=.4, bump_scale=.3)
    # Lys-Profonde
    Q["noye"] = paint("pierre_noyee", (.066, .092, .100), (.200, .240, .238), (.430, .452, .420), .032, .72, tint=.8, moss=.10, **pi)
    Q["noyes"] = paint("pierre_noyee_sombre", (.032, .054, .064), (.100, .136, .142), (.225, .262, .252), .032, .78, tint=.8, moss=.22, **pi)
    Q["algue"] = paint("feuille_algue", (.008, .026, .028), (.024, .086, .074), (.090, .235, .165), .05, .5, tint=1.4, edge=1.0, ao=14, cavity=.9, cool=.2, genre=None)
    Q["corail"] = paint("corail_rose", (.080, .017, .024), (.265, .058, .052), (.640, .300, .205), .05, .72, tint=1.5, edge=1.3, cavity=.95, ao=14, bump=.5, bump_scale=.6, genre=None)
    Q["corail2"] = paint("corail_violet", (.034, .021, .058), (.112, .062, .160), (.360, .245, .420), .05, .72, tint=1.4, edge=1.3, cavity=.95, ao=14, bump=.5, bump_scale=.6, genre=None)
    Q["onde"] = paint("rune_onde", (.006, .055, .085), (.022, .215, .280), (.300, .760, .760), .04, .3, tint=.8, emis=.60, edge=.3, cavity=.2, ao=4, cool=0, genre=None)
    # L'Envers
    Q["envers"] = paint("pierre_envers", (.017, .013, .030), (.058, .045, .092), (.165, .130, .235), .03, .74, tint=.9, **pi)
    Q["violet"] = paint("rune_violet", (.060, .010, .220), (.200, .045, .560), (.620, .330, .960), .03, .35, tint=.9, emis=.75, doux=.4, edge=.4, cavity=.3, ao=6, cool=0, genre=None)
    Q["ciel"] = paint("rune_ciel", (.012, .004, .055), (.080, .018, .270), (.440, .170, .820), .012, .35, tint=1.0, emis=.55, edge=.2, cavity=.2, ao=4, cool=0, genre=None)
    Q["soie"] = paint("soie", (.200, .195, .240), (.430, .420, .470), (.700, .690, .720), .06, .6, emis=.04, streak=(1, 1, .3), edge=.6, cavity=.8, ao=8, bump=.3, cool=.2, genre=None)
    # Orsombre
    Q["haie"] = paint("feuille_haie", (.009, .022, .010), (.036, .078, .024), (.150, .220, .062), .045, .66, tint=1.7, edge=1.0, bump=.2, ao=16, cavity=.95, cool=.2, genre=None)
    synchro()


def debut():
    reset()
    mats()


# ================================================================== Peau legere : enveloppe, budget, cuisson
def tris(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)


def inonde(libre, R):
    """Dehors : tout ce qui se rejoint depuis R par des cases libres (balayages le long des axes)."""
    R = R & libre
    B = []
    for ax in range(3):
        n = libre.shape[ax]
        i = np.arange(n, dtype=np.int16).reshape([-1 if k == ax else 1 for k in range(3)])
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


def visibles(P, h, elev=(-24, 4, 30, 58, 90), nb=12):
    """Points de la peau que l'on peut voir de dehors : tampons de profondeur dans une cinquantaine de directions."""
    vu = np.zeros(len(P), bool)
    for e in elev:
        for a in (np.arange(nb) * TAU / nb + e if e < 90 else (0.0,)):
            e_ = math.radians(e)
            d = np.array((math.cos(a) * math.cos(e_), math.sin(a) * math.cos(e_), math.sin(e_)))
            u = np.array((-math.sin(a), math.cos(a), 0))
            w = np.cross(d, u)
            i, j = np.floor(P @ u / (h * 1.5)).astype(np.int64), np.floor(P @ w / (h * 1.5)).astype(np.int64)
            i, j = i - i.min(), j - j.min()
            k = i * (int(j.max()) + 1) + j
            z = P @ d
            m = np.full(int(k.max()) + 1, -1e9)
            np.maximum.at(m, k, z)
            vu |= z > m[k] - h * 2.6
    return vu


def peau_legere(hi, cible, h, sol=-30.0, dessous=False, serre=1.0, lisse=3):
    """Peau fermee autour de la piece (joints bouches, interieurs supprimes), recollee sur la surface puis reduite a la cible."""
    me = hi.data
    me.calc_loop_triangles()
    T = np.empty(len(me.loop_triangles) * 3, np.int32)
    me.loop_triangles.foreach_get("vertices", T)
    V = getV(hi)
    g = openvdb.FloatGrid.createLevelSetFromPolygons(V.astype(np.float32), triangles=T.reshape(-1, 3).astype(np.uint32), transform=openvdb.createLinearTransform(voxelSize=h), halfWidth=3.0)
    lo = np.floor(V.min(0) / h).astype(int) - 5
    n = np.ceil(V.max(0) / h).astype(int) + 6 - lo
    A = np.zeros(tuple(n), np.float32)
    g.copyToArray(A, ijk=tuple(int(q) for q in lo))
    A = np.abs(A)
    t = .92 * h * serre
    libre = A > t
    if not dessous:
        libre[:, :, :max(0, int(math.ceil(sol / h)) - lo[2])] = False
    R = np.zeros_like(libre)
    R[0], R[-1], R[:, 0], R[:, -1], R[:, :, -1] = True, True, True, True, True
    if dessous:
        R[:, :, 0] = True
    R = inonde(libre, R)
    D = np.where(R, A - t, np.minimum(A - t, -.5 * h))
    f = openvdb.FloatGrid(3.0)
    f.copyFromArray(np.clip(D / h, -3, 3).astype(np.float32))
    P, Tr, Q = f.convertToPolygons(0.0, 0.0)
    P = (P + lo) * h
    o = mesh("peau", P, [tuple(q) for q in Q] + [tuple(q) for q in Tr])
    v = P[Q]
    if float((np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0]) * (v[:, 0] - P.mean(0))).sum()) < 0:
        o.data.flip_normals()
    if not dessous:
        b = bmesh.new()
        b.from_mesh(o.data)
        bmesh.ops.delete(b, geom=[q for q in b.faces if all(w.co.z < sol + h * 1.3 for w in q.verts)], context="FACES")
        b.to_mesh(o.data)
        b.free()
    n0 = tris(o)
    apply_mod(o, "SHRINKWRAP", target=hi, wrap_method="NEAREST_SURFACEPOINT", wrap_mode="ON_SURFACE")
    b = bmesh.new()                                          # interieurs invisibles
    b.from_mesh(o.data)
    b.verts.ensure_lookup_table()
    vu = visibles(getV(o), h)
    for _ in range(3):
        for e in [e for e in b.edges if vu[e.verts[0].index] != vu[e.verts[1].index]]:
            e.verts[0].tag = e.verts[1].tag = True
        for w in b.verts:
            if w.tag:
                vu[w.index] = True
                w.tag = False
    bmesh.ops.delete(b, geom=[q for q in b.faces if not any(vu[w.index] for w in q.verts)], context="FACES")
    b.to_mesh(o.data)
    b.free()
    n1 = tris(o)
    apply_mod(o, "SMOOTH", factor=.5, iterations=lisse)       # le grain des briques reste dans la texture, pas dans les triangles
    # Miettes : morceaux isoles trop petits pour se voir
    b = bmesh.new()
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
        if len(ile) < 90:
            mort += ile
    bmesh.ops.delete(b, geom=mort, context="FACES")
    b.to_mesh(o.data)
    b.free()
    for _ in range(3):
        k = tris(o)
        if k <= cible * 1.02:
            break
        apply_mod(o, "DECIMATE", ratio=cible / k, use_collapse_triangulate=True)
    b = bmesh.new()
    b.from_mesh(o.data)
    bmesh.ops.dissolve_degenerate(b, dist=h * .05, edges=b.edges[:])
    bmesh.ops.triangulate(b, faces=b.faces[:])
    b.to_mesh(o.data)
    b.free()
    log("peau", "maille %.1f" % h, n0, "-> visibles", n1, "->", tris(o), "triangles")
    return net(o, 62)


def cage(hi, lo, e, ef):
    """Cage de cuisson : la peau gonflee de e, et de ef sur les feuillages, pour que les rayons partent au-dessus des feuilles."""
    from mathutils.bvhtree import BVHTree
    me = hi.data
    me.calc_loop_triangles()
    n = len(me.loop_triangles)
    T, mi = np.empty(n * 3, np.int32), np.empty(n, np.int32)
    me.loop_triangles.foreach_get("vertices", T)
    me.loop_triangles.foreach_get("material_index", mi)
    ar = BVHTree.FromPolygons(getV(hi).tolist(), T.reshape(-1, 3).tolist())
    vert = np.array([m.name.startswith("feuille") for m in me.materials])
    P = getV(lo)
    k = np.array([ef if vert[mi[ar.find_nearest(p)[2]]] else e for p in P.tolist()])
    E = np.array([a.vertices[:] for a in lo.data.edges])
    for _ in range(2):                                       # passage doux du feuillage a la pierre
        s, c = k.copy(), np.ones(len(k))
        for a, b in ((0, 1), (1, 0)):
            np.add.at(s, E[:, a], k[E[:, b]])
            np.add.at(c, E[:, a], 1)
        k = np.maximum(k, s / c)
    q = lo.copy()
    q.data = lo.data.copy()
    q.name = "cage"
    bpy.context.scene.collection.objects.link(q)
    setV(q, P + getN(lo) * k[:, None])
    return q


def cuit(hi, lo, name, res, samples=14, touche=None, saillie=4.0, feuille=12.0):
    """Comme blib.bake, mais le modele detaille se projette sur la peau legere."""
    s = bpy.context.scene
    B = s.render.bake
    P = getV(lo)
    t = touche or float(np.clip(float(np.ptp(P, axis=0).max()) * .014, .9, 9))
    peintre.regle(PASS, hi.data.materials, t)
    k = Nodes("peau")
    im, bs, out, mp = k.n("TexImage"), k.n("BsdfPrincipled"), k.n("OutputMaterial"), k.n("NormalMap", space="OBJECT")
    k.l(bs.outputs[0], out.inputs[0])
    lo.data.materials.clear()
    lo.data.materials.append(k.m)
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
    B.margin, B.use_selected_to_active, B.use_cage, B.cage_extrusion, B.max_ray_distance = 0, True, True, saillie, max(saillie, feuille) * 3 + 3
    cg = cage(hi, lo, saillie, max(saillie, feuille))
    B.cage_object = cg
    R = {}
    for w in ("P", "O", "S", "C", "M", "A", "E", "U", "W"):
        s.cycles.samples = 1 if w == "P" else (samples * 2 if w in ("M", "E") else 12 if w == "U" else 6)
        R[w] = passe(w)
    B.cage_object = None
    bpy.data.objects.remove(cg)
    log("passes", name, res, "touche %.1f cm" % t)
    C, M_, N_, ma, nt, _, _ = peintre.peins(R, t)
    A = peintre.remplit(R["A"], ma)
    B.use_selected_to_active, B.use_cage, B.margin = False, False, 8
    src = image("peint")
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
    log("peint", name, len(P), "sommets,", int(ma.sum()), "texels", "%.0f %%" % (ma.mean() * 100))


def livre(obs, nom, cotes, budget, res=2048, plaque=(), sol=-44, maille=None, saillie=None, dessous=False, cale=True, dist=None, cible=None, az=-32, el=36, touche=None, serre=1.0, lisse=3, feuille=12.0):
    """Assemble, cale dans les cotes de la mission, tire la peau legere, cuit, exporte, apercus.
    plaque : feuilles, rivets... visibles dans la texture seulement. cale=False : pieces qui se raccordent bout a bout (murs, voie), gardees a l'echelle exacte."""
    nm = "SM_K_" + nom
    obs, plaque = [q for q in obs if q], [q for q in plaque if q]
    for L in (obs, plaque):
        for q in [q for q in L if len(q.data.vertices) and not np.isfinite(getV(q)).all()]:
            log("ATTENTION sommets invalides, piece ecartee :", q.name, len(q.data.vertices), "sommets,", q.data.materials[0].name if q.data.materials else "sans matiere")
            L.remove(q)
    for q in [q for q in bpy.data.objects if q.type == "MESH" and q not in obs and q not in plaque]:
        bpy.data.objects.remove(q)
    for q in obs:
        b = bmesh.new()
        b.from_mesh(q.data)
        if b.edges and all(e.is_manifold for e in b.edges) and b.calc_volume(signed=True) < 0:
            bmesh.ops.reverse_faces(b, faces=b.faces[:])
            b.to_mesh(q.data)
        b.free()
    dur = join(obs, nm + "_dur")
    X, Y, H_ = cotes
    P = getV(dur)
    v = P[P[:, 2] > -4]
    a, z = v.min(0), v.max(0)
    log(nm, "brut X %.0f..%.0f Y %.0f..%.0f H %.0f" % (a[0], z[0], a[1], z[1], z[2]), "cotes", cotes, tris(dur), "triangles detailles")
    if cale:
        c = (a + z) / 2 * (1, 1, 0)
        k = np.array((X / (z[0] - a[0]), Y / (z[1] - a[1]), H_ / z[2]))
        if k.min() < .93 or k.max() > 1.08:
            log("ATTENTION calage", k.round(3))
        for q in [dur, *plaque]:
            setV(q, (getV(q) - c) * k)
    dim = max(cotes)
    h = maille or float(np.clip(dim / 230, 1.3, 5.4))
    e = saillie or (max(3.0, h * 1.1) + (4.0 if plaque else 0))
    s = "_essai" if ESSAI[0] else ""
    dist = dist or dim * 2.05 + 60
    cible = cible or (0, 0, H_ * .42)
    vue = dict(samples=28, res=(700, 700))
    lo = peau_legere(dur, budget, h, sol + 8, dessous, serre, lisse)
    hi = join([dur, *plaque], nm + "_hi") if plaque else dur
    lo.name = lo.data.name = nm
    if ESSAI[0]:
        lo.hide_render = True
        preview(nm + s, cible, dist, az=az, el=el, **vue)
        preview(nm + s + "_jeu", cible, dist, az=0, el=56, **vue)
        lo.hide_render, hi.hide_render = False, True
        lo.data.materials.append(paint("argile", (.2, .2, .21), (.3, .3, .31), (.4, .4, .4), edge=.0, ao=6))
        lo.data.shade_flat()
        preview(nm + s + "_peau", cible, dist, az=az, el=el, samples=12, res=(700, 700))
        return
    unwrap(lo, 62, .003 if res >= 2048 else .005)
    cuit(hi, lo, nm[3:], res, touche=touche, saillie=e, feuille=feuille)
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
def polaire(r, a, z=0.0):
    return np.array((math.cos(a) * r, math.sin(a) * r, z))


def tourne(L, a, c=(0, 0, 0)):
    """Fait tourner des pieces autour de l'axe vertical, a en radians."""
    return pose(L, c, (0, 0, math.degrees(a)))


def bl(o, w, d, h, seed, mat, loc, r=(0, 0, 0), n=7, b=4.0, casse=1.2):
    """Bloc taille pose a loc (centre de la base)."""
    o.append(place(bloc(w, d, h, seed, mat, n, b, casse), loc, r))
    return o[-1]


def coin(o, P, mat, t=None):
    """Bloc a facettes : enveloppe convexe d'un nuage de points."""
    q = enveloppe(P, mat)
    set_col(q, "tint", np.full(len(q.data.vertices), .5 if t is None else t, np.float32))
    o.append(q)
    return q


def rond(o, r, z0, z1, seed, mat, bh=15.0, bl_=38.0, ep=12.0, sauf=None, autre=None, manque=.012, nb=None, jeu=.035, ch=.16, dev=.012, noyau="mortier", joint=1.5, decal=.5):
    """Appareil de briques sur une surface de revolution r(z) ; sauf(a, z) : trous ; autre = (predicat, matiere)."""
    g = rng(seed)
    z = np.linspace(z0, z1, 200)
    R = np.array([r(q) for q in z])
    s = np.r_[0, np.cumsum(np.hypot(np.diff(z), np.diff(R)))]
    m = max(1, int(round(s[-1] / bh)))
    K = {}
    for i in range(m):
        q = (i + .5) * s[-1] / m
        zz, rr = np.interp(q, s, z), np.interp(q, s, R)
        d = np.array((np.interp(q + 2, s, R) - np.interp(q - 2, s, R), np.interp(q + 2, s, z) - np.interp(q - 2, s, z)))
        d /= np.linalg.norm(d)
        n = nb or max(5, int(round(TAU * rr / bl_)))
        for j in range(n):
            a = (j + decal * (i % 2)) * TAU / n
            if (sauf and sauf(a % TAU, zz)) or g.random() < manque:
                continue
            c, k = math.cos(a), math.sin(a)
            e = ep / 2 + g.normal() * ep * .05
            p = np.array((c * (rr - d[1] * e), k * (rr - d[1] * e), zz + d[0] * e))
            w = autre[1] if autre and autre[0](a % TAU, zz) else mat
            K.setdefault(w, []).append((p, (-k, c, 0), (c * d[0], k * d[0], d[1]), TAU * rr / n - joint, s[-1] / m - joint))
    for i, (w, L) in enumerate(K.items()):
        o.append(ecailles([q[0] for q in L], [q[1] for q in L], [q[2] for q in L], [q[3] for q in L], [q[4] for q in L], ep, seed + 3 + i, w, jeu=jeu, ch=ch, dev=dev))
    if noyau:
        zs, A = np.linspace(z0, z1, max(3, int((z1 - z0) / 12))), 72
        V = [polaire(max(.5, r(q) - ep * .55), a, q) for q in zs for a in np.arange(A) * TAU / A]
        F = [(i * A + j, i * A + (j + 1) % A, (i + 1) * A + (j + 1) % A, (i + 1) * A + j) for i in range(len(zs) - 1) for j in range(A) if not (sauf and sauf((j + .5) * TAU / A, (zs[i] + zs[i + 1]) / 2))]
        o.append(teinte(mesh("noyau", V, F, M[noyau]), .4))


def bouche(o, R, a, w, h, seed, cadre="adobe", feu="fusion", prof=70.0, saille=10.0, z=0.0, braise=True):
    """Bouche de four voutee sur un mur rond de rayon R, a l'angle a : piedroits, voussoirs, fond noir, feu."""
    g = rng(seed)
    L = []
    zc = h - w / 2                                           # naissance de l'arc
    for s in (-1, 1):
        L.append(place(bloc(30 + saille, 22, zc + 34, seed + s, cadre, 7, 3.4, 1.0), (saille - 12, s * (w / 2 + 11), -34)))
    n = 7
    for i in range(n):
        t = (i + .5) / n * math.pi
        q = taille(30 + saille + (6 if i == n // 2 else 0), 24 if i != n // 2 else 32, (w / 2 + 11) * math.pi / n + 1.5, seed + 10 + i, M[cadre], 6, 3.0, .6)
        P = getV(q)
        P[:, 2] -= (w / 2 + 11) * math.pi / n / 2
        P[:, 2] *= 1 + P[:, 1] / (w / 2 + 11) * .9
        setV(q, P)
        rr = w / 2 + 11
        L.append(place(q, (saille - 12, math.cos(t) * rr, zc + math.sin(t) * rr), (math.degrees(t), 0, 0)))
    V, F, k = [], [], 17                                     # tunnel sombre
    prf = [(-w / 2 - 2, -30)] + [(-math.cos(t) * (w / 2 + 2), zc + math.sin(t) * (w / 2 + 2)) for t in np.linspace(0, math.pi, k - 2)] + [(w / 2 + 2, -30)]
    for x in (4, -prof):
        V += [(x, y, zz) for y, zz in prf]
    F = [(i, i + 1, k + i + 1, k + i) for i in range(k - 1)]
    L.append(mesh("tunnel", V, F, M["suie"], False))
    L.append(mesh("fond", [(-prof, y, zz) for y, zz in prf], [tuple(range(k))], M[feu], False))
    L.append(place(taille(prof + 10, w, 14, seed + 30, M["suie"], 6, 2, 0), (-prof / 2, 0, -6 + 0)))
    if braise:
        for i in range(12):
            q = g.uniform(9, 19)
            L.append(place(caillou(q * 1.3, q, q, seed + 40 + i, feu if g.random() < .72 else "suie", 10, 2), (g.uniform(-prof * .8, -8), g.uniform(-w * .4, w * .4), 10 + g.uniform(0, 8)), tuple(g.uniform(-40, 40, 3))))
        for i in range(5):                                   # langues de feu
            y, H_ = (i - 2) * w * .17, h * g.uniform(.42, .74)
            x = g.uniform(-prof * .6, -prof * .3)
            L.append(tube(echine([(x, y, 8), (x + g.normal() * 4, y + g.normal() * 5, 8 + H_ * .4), (x, y + g.normal() * 6, 8 + H_)], 10), np.array([.9, 1.1, 1.0, .85, .7, .55, .4, .28, .16, .04]) * w * .12, 7, M[feu]))
    o += tourne(pose(L, (R, 0, z)), a)


def buisson(o, pl, c, R, seed, mat="jungle", S=15.0, dens=1.0, plat=.75, lobes=4):
    """Touffe de feuillage : quelques lobes dechiquetes et inegaux, feuilles posees dessus."""
    g = rng(seed)
    a0 = g.uniform(0, TAU)
    for i in range(lobes):
        k = 0 if i == 0 else R * g.uniform(.50, .78)
        r = R * (.78 if i == 0 else g.uniform(.38, .60))
        q = ico(4 if i == 0 or r > 40 else 3, M[mat], "buisson")
        P = getV(q)
        f = fbm(P * 2.4 + seed * 1.3 + i * 2.7, 4, seed + i, ridged=True)
        P = P * (.70 + .48 * f)[:, None] * (r, r * g.uniform(.85, 1.15), r * plat * g.uniform(.9, 1.25))
        setV(q, P + np.asarray(c, float) + polaire(k, a0 + i * 2.1 + g.normal() * .3, -r * .10 * i))
        set_col(q, "tint", np.clip(.05 + .5 * f, 0, 1).astype(np.float32))
        o.append(q)
        P, Nn = getV(q), getN(q)
        k = g.choice(len(P), int(min(len(P), 4 * math.pi * r * r / (S * S) * 1.6 * dens)), replace=False)
        k = k[Nn[k][:, 2] > -.35]
        pl.append(feuillage(P[k] + Nn[k] * 2.0, Nn[k] + g.normal(0, .30, (len(k), 3)) + (0, 0, .25), g.normal(0, 1, (len(k), 3)) + (0, 0, -.5), S * g.uniform(.7, 1.2, len(k)), seed + 3 + i, mat))

def rampant(o, pl, peau, p0, d0, L, seed, S=14.0, dens=.8, r=3.0, mat="jungle", tige="root", chute=.12, errance=.32):
    """Lierre : tige dans la matiere, feuilles dans la texture."""
    q = []
    lierre(q, peau, p0, d0, L, seed, S, dens, r, chute, errance, tige, mat)
    if len(q) == 2:
        o.append(q[0])
        pl.append(q[1])


def poutrelle(o, a, b, w, h, seed, mat="wood", x=(1, 0, 0), **k):
    o.append(madrier(a, b, w, h, seed, mat, x, **k))


# ================================================================== Tlaccan : temples dans la foret
def tete_serpent(o, s, seed, mat="calc", oeil="jade"):
    """Tete de serpent de pierre a gueule ouverte, vers +X, base en z = 0, longue de 100 s."""
    L = []
    B = lambda x0, x1, y0, y1, z0, z1, k=.8: [(x, y * q, z) for x, q in ((x0, 1), (x1, k)) for y in (y0, y1) for z in (z0, z1)]
    coin(L, B(-60, 20, -30, 30, 0, 24, .9) + [(38, -20, 4), (38, 20, 4), (38, -20, 20), (38, 20, 20)], mat, .4)
    coin(L, [(-60, -34, 20), (-60, 34, 20), (-60, -28, 64), (-60, 28, 64), (-10, -36, 26), (-10, 36, 26), (-8, -30, 72), (-8, 30, 72), (22, -28, 38), (22, 28, 38), (22, -22, 66), (22, 22, 66)], mat, .65)
    coin(L, [(16, -28, 36), (16, 28, 36), (16, -23, 64), (16, 23, 64), (56, -20, 40), (56, 20, 40), (58, -14, 58), (58, 14, 58), (62, -9, 50), (62, 9, 50)], mat, .75)
    for sg in (-1, 1):
        coin(L, [(-14, sg * 24, 62), (20, sg * 22, 60), (16, sg * 34, 58), (-12, sg * 36, 60), (-10, sg * 30, 80), (10, sg * 27, 76)], mat, .85)
        L.append(place(ico(2, M[oeil]), (12, sg * 30, 60), s=(7, 4.6, 5.5)))
        for i, x in enumerate((26, 38, 50)):
            L.append(aiguille((x, sg * (21 - i * 2), 42), 4.4, 17 - i * 2, seed + i, (0, 0, -1), mat, 5, t=.95))
        for i in range(4):                                   # collerette de plumes
            a = math.radians(18 + i * 30)
            coin(L, [(-40, sg * 26, 30), (-50, sg * 26, 30), (-44 - 6, sg * (30 + math.cos(a) * 34), 34 + math.sin(a) * 56), (-54, sg * (24 + math.cos(a) * 34), 40 + math.sin(a) * 60), (-46, sg * (30 + math.cos(a) * 22), 28 + math.sin(a) * 40)], "calcs", .3 + .15 * (i % 2))
    L.append(place(taille(60, 26, 5, seed + 9, M["peint"], 6, 1.6, 0), (22, 0, 22), (0, -8, 0)))
    return pose(L, s=s)


def frise(pl, L, h, seed, fond="rougeoc", mat="calc", pas=46.0):
    """Bande peinte a grecques, le long de Y de 0 a L, face vers +X en x = 0 (dans la texture seulement)."""
    g = rng(seed)
    n = max(1, int(L / pas))
    w = L / n
    C, W, Hh = [], [], []
    for i in range(n):
        if g.random() < .16:
            continue                                         # motif efface par le temps
        y = (i + .5) * w
        for u, v, a, b in ((-.32, .5, .14, .84), (0, .86, .74, .16), (.30, .56, .14, .60), (.12, .32, .46, .14), (-.02, .48, .14, .30)):
            C.append((1.5, y + u * w, v * h))
            W.append(a * w)
            Hh.append(b * h)
    pl.append(ecailles([(.2, (i + .5) * w, h / 2) for i in range(n)], YY, ZZ, w + 1, h, 3.0, seed + 1, fond, jeu=.01, ch=.2, dev=.004))
    pl.append(ecailles(C, YY, ZZ, W, Hh, 5.0, seed + 2, mat, jeu=.02, ch=.3, dev=.01))
    return pl


def pyramide():
    """Pyramide a six degres : 1480 x 1480 x 860. Grand escalier vers +X entre deux rampes, sanctuaire de jade ouvert en haut, angle ecroule, foret qui reprend."""
    debut()
    g = rng(1)
    o, pl = [], []
    demi = [668, 582, 496, 410, 324, 244]
    H0, z0, zs = 98.0, 30.0, []
    ecroule = lambda x, y, z: (x - 560) * .7 + (y - 560) * .9 + z * 1.25 > -60 + 150 * fbm(np.array([[x / 90, y / 90, z / 70]]), 2, 5)[0]
    # Socle et noyau
    for k in range(4):
        L = []
        rangee(L, 0, -737, 737, -40, 70, 90, 150, 20 + k, ("calcs", "calcs", "calc"), 1.2, 6, 1.5)
        o += pose(pose(L, (737, 0, 0)), (0, 0, 0), (0, 0, 90 * k))
    o.append(place(taille(1340, 1340, 60, 7, M["calcs"], 40, 6, 0), (0, 0, -34)))
    for i, d in enumerate(demi):
        z = z0 + H0 * i
        zs.append(z)
        o.append(place(taille(2 * d - 60, 2 * d - 60, H0 - 6, 30 + i, M["calcs"], 14, 5, 0), (0, 0, z)))
        for k in range(4):
            c, s = [(1, 0), (0, 1), (-1, 0), (0, -1)][k]
            for r_, (h, zz, rec, la, mts) in enumerate(((40, 0, 4, 118, ("calcs", "calc", "calcs")), (38, 40, 12, 104, ("calc", "calcs", "calc")), (20, 78, -6, 132, ("calc", "calc", "calcs")))):
                D_ = d - rec
                nb = max(2, int(round(2 * D_ / la)))
                J = np.linspace(-D_, D_, nb + 1)
                J[1:-1] += g.uniform(-10, 10, nb - 1)
                for j, (a, b) in enumerate(zip(J, J[1:])):
                    e = 96 if r_ == 2 else 52
                    m = (a + b) / 2
                    x, y = c * (D_ - e / 2) - s * m, s * (D_ - e / 2) + c * m
                    if k == 0 and abs(m) < 150 and r_ < 2:
                        continue                             # derriere l'escalier
                    if ecroule(x, y, z + zz):
                        continue
                    q = bloc(e, b - a - 1.0, h - .6, 100 + i * 97 + k * 31 + r_ * 11 + j, mts[int(g.integers(3))], 5 if r_ < 2 else 6, 4.5, 1.5)
                    t = g.normal(0, .8, 3) * (1, 1, .8)
                    o.append(place(q, (x, y, z + zz + g.normal() * .8), (t[0], t[1], math.degrees(math.atan2(s, c)) + t[2])))
            if i in (1, 3, 5):                               # frises peintes sous les corniches
                for a, b in (((-d + 30, -190), (190, d - 30)) if k == 0 and i < 5 else ((-d + 30, d - 30),)):
                    if b - a > 60 and not (k == 1 or k == 0 and a > 0):
                        o_ = frise([], b - a, 32, 640 + i * 9 + k)
                        pl += pose(pose(o_, (d - 10.5, a, z + 42)), (0, 0, 0), (0, 0, 90 * k))
            # Niches lumineuses au milieu des flancs, un degre sur deux
            if k and i in (1, 3):
                for u in ((-150, 150) if i == 1 else (0,)):
                    n = [place(bloc(46, 20, 74, 700 + i + k, "calc", 6, 4, 1), (4, u + v * 34, 2)) for v in (-1, 1)]
                    n += [place(bloc(56, 100, 20, 710 + i + k, "calc", 7, 4, 1), (4, u, 74)), place(taille(4, 48, 66, 715, M["jade"], 4, 1, 0), (-2, u, 4)), place(aiguille((0, 0, 0), 9, 40, 716 + i, (0, 0, 1), "calcs", 6), (12, u, 2))]
                    o += pose(pose(n, (d, 0, z)), (0, 0, 0), (0, 0, 90 * k))
    ztop = z0 + H0 * 6
    # Escalier vers +X
    nm_, xb, xh = 25, 738.0, 252.0
    W = 122
    for i in range(nm_):
        u0 = i / nm_
        x1 = xb + (xh - xb) * u0
        zt = 6 + (ztop - 6) * (i + 1) / nm_
        J = np.array([-W, g.uniform(-60, 60), W])
        for a, b in zip(J, J[1:]):
            if g.random() < .03:
                continue
            q = bloc(44, b - a - .8, 34, 800 + i * 3 + int(a > -W), ("calc", "calc", "calcs")[int(g.integers(3))], 6, 3.6, 1.7)
            o.append(place(q, (x1 - 22 + g.normal() * .8, (a + b) / 2, zt - 34), (g.normal() * .3, g.normal() * .5, g.normal() * .5)))
    pente = (ztop - 6) / (xb - xh)
    for s in (-1, 1):                                        # rampes et serpents
        n = 6
        for i in range(n):
            a, b = xb - 128 - (xb - 128 - xh) * i / n, xb - 128 - (xb - 128 - xh) * (i + 1) / n
            f = lambda x: 6 + (xb - x) * pente + 34
            y0, y1 = s * (W + 2), s * (W + 50)
            P = [(x, y, f(x) + e) for x in (a - .8, b + .8) for y in (y0, y1) for e in (0, -110)]
            P = [(x + g.normal() * 1.4, y + g.normal() * 1.4, z + g.normal() * 1.6) for x, y, z in P]
            q = coin(o, P, ("calc", "calcs")[i % 2], g.uniform(.3, .8))
            apply_mod(q, "BEVEL", width=5, segments=1, limit_method="ANGLE")
        o += pose(tete_serpent([], 1.16, 900 + s), (xb - 73, s * (W + 28), 46))
        bl(o, 132, 84, 78, 910 + s, "calcs", (xb - 68, s * (W + 28), -30), n=8)
    # Sanctuaire : quatre piliers, toit ouvert, flamme de jade
    o += [q for q in ring(0, 0, 0, 0, 0, M["calc"], 1)] if False else []
    for i in range(4):
        for j in range(4):
            q = bloc(116, 116, 14, 950 + i * 4 + j, ("calc", "calcs", "calc")[(i + j) % 3], 6, 3, 1.2)
            o.append(place(q, (-174 + i * 116, -174 + j * 116, ztop - 8 + g.uniform(-1, 1.5)), (0, 0, 0)))
    zz = ztop + 6
    X0, X1, Y0, Y1 = -190, 120, -165, 165
    for x in (X0 + 38, X1 - 38):
        for y in (Y0 + 40, Y1 - 40):
            for r_, h in enumerate((50, 48, 44)):
                bl(o, 74 - r_ * 3, 78 - r_ * 3, h, 1000 + int(x) + int(y) * 3 + r_, ("calcs", "calc", "calc")[r_], (x + g.normal(), y + g.normal(), zz + (0, 50, 98)[r_]), n=8, b=5, casse=1.6)
    for s in (-1, 1):                                        # murs des cotes et du fond, plus bas
        bl(o, 170, 38, 96, 1030 + s, "calcs", ((X0 + X1) / 2, s * 140, zz), n=9, b=5)
    bl(o, 38, 190, 120, 1035, "calcs", (X0 + 30, 0, zz), n=9, b=5)
    zl = zz + 142
    for i, (w, d, x, y) in enumerate(((330, 96, -35, -132), (330, 96, -35, 132), (90, 190, X0 + 44, 0), (84, 180, X1 - 32, 0))):
        bl(o, w, d, 30, 1040 + i, "calc", (x, y, zl), (g.normal() * .5, g.normal() * .5, 0), n=10, b=6, casse=2.0)
    for i, (w, d, x, y) in enumerate(((250, 60, -35, -126), (250, 60, -35, 126), (60, 200, X0 + 50, 0))):
        bl(o, w, d, 22, 1050 + i, "calcs", (x, y, zl + 29), n=9, b=5, casse=1.8)
    for a, L, x, y in ((0, 380, 128, -168), (180, 380, -240, 168), (90, 340, 135, 180), (-90, 340, -205, -180)):
        pl += pose(frise([], L - 8, 26, 1056 + int(a)), (x + (2 if a == 0 else 0), y, zl + 2), (0, 0, a)) if a in (0,) else []
    # Crete du toit : dalles dressees, soleil perce
    for i, y in enumerate((-104, -52, 0, 52, 104)):
        h = (30, 44, 56, 42, 22)[i]
        coin(o, [(X0 + 34, y - 23, zl + 48), (X0 + 66, y - 23, zl + 48), (X0 + 34, y + 23, zl + 48), (X0 + 66, y + 23, zl + 48), (X0 + 38, y - 18, zl + 48 + h * .7), (X0 + 60, y - 18, zl + 48 + h * .7), (X0 + 38, y + 18, zl + 48 + h * .7), (X0 + 60, y + 18, zl + 48 + h * .7), (X0 + 44, y, zl + 48 + h), (X0 + 56, y, zl + 48 + h)], ("calc", "calcs")[i % 2], .3 + .1 * i)
        if i % 2 == 0:
            o.append(place(ico(2, M["jade"]), (X0 + 63, y, zl + 48 + h * .42), s=(5, 9, 9)))
    # Autel et flamme
    o.append(place(lathe([(.01, 0), (62, 0), (62, 14), (48, 18), (44, 40), (58, 48), (60, 60), (50, 62), (44, 54), (.01, 52)], 10, M["calc"], smooth=False), (-30, 0, zz - 2)))
    o.append(place(lathe([(.01, 0), (46, 0), (30, 8), (.01, 12)], 20, M["jade"]), (-30, 0, zz + 50)))
    for i in range(7):
        a = i * 2.4
        o.append(aiguille((-30 + math.cos(a) * 5 * i ** .5, math.sin(a) * 5 * i ** .5, zz + 50), 15 - i, 104 - i * 9, 1070 + i, (math.cos(a) * .12 * i ** .5, math.sin(a) * .12 * i ** .5, 1), "jade", 6))
    # Angle ecroule : blocs repandus sur les degres
    for i in range(42):
        q = g.uniform(26, 74)
        a = g.uniform(.62, .95)
        r = g.uniform(330, 940)
        x, y = math.cos(a) * r, math.sin(a) * r
        d = max(x, y)
        if d > 715:
            continue
        z = ztop
        for k in range(6):
            if d > demi[k]:
                z = zs[k]
                break
        q_ = bloc(q * 1.3, q, q * .8, 1100 + i, ("calc", "calcs")[i % 2], 5, 4, 2)
        o.append(place(q_, (x, y, z - 6), tuple(g.uniform(-24, 24, 2)) + (g.uniform(0, 90),)))
    # Foret
    pe = Peau([q for q in o if len(q.data.polygons) < 9000])
    for i, (x, y, z, dx, dy, L) in enumerate(((560, 420, 200, .4, .2, 420), (430, -470, 420, .5, -.2, 520), (300, -330, 610, .5, -.4, 620), (330, 280, 560, .6, .1, 520), (640, -560, 160, .5, .1, 330), (-200, 420, 520, .1, .7, 500), (150, -420, 520, .1, -.7, 520), (520, 250, 330, .5, .3, 420), (460, 180, 520, .6, .1, 460), (-420, -300, 520, -.6, -.1, 460), (-300, 200, 610, -.6, .1, 560), (120, 560, 330, .1, .7, 380))):
        rampant(o, pl, pe, (x, y, z), (dx, dy, -.7), L, 1200 + i, 26, .85, 6.5, chute=.16)
    for i in range(46):
        a = g.uniform(0, TAU)
        k = int(g.integers(0, 6))
        d = demi[k] - g.uniform(14, 46)
        t = g.uniform(-1, 1) * d
        x, y = [(d, t), (t, d), (-d, t), (t, -d)][int(g.integers(4))]
        if (x > 0 and abs(y) < 200) or (k == 5 and x > -60):
            continue
        z = zs[k] + H0 if not ecroule(x, y, zs[k] + 60) else zs[k]
        buisson(o, pl, (x, y, z), g.uniform(26, 58), 1300 + i, S=22)
    for i, (x, y, z, r) in enumerate(((560, 590, 40, 74), (640, 430, 60, 58), (420, 520, 160, 66), (-500, 560, 150, 80), (600, -640, 40, 60), (690, 330, 30, 48))):
        buisson(o, pl, (x, y, z), r, 1360 + i, S=24)
    for i, (x, y, k) in enumerate(((-100, 158, 5), (-214, -120, 4))):      # deux arbres qui ont pousse dans les joints
        z = zs[k] + H0 - 8
        c = np.array((x * 1.35, y * 1.35, z))
        S = echine([c, c + (10, 14, 50), c + (-14, 30, 96)], 24)
        o.append(racine(S, np.linspace(17, 10, 24), 1380 + i, "root", .004, 1.6))
        for j in range(4):
            a = j * TAU / 4 + i
            o.append(racine(echine([c + (0, 0, 16), c + polaire(50, a, -4), c + polaire(96, a + .3, -70), c + polaire(110, a + .4, -130)], 26), np.linspace(11, 5, 26), 1390 + i * 5 + j, "root", .004, 1.6))
        for j, (dx, dy, dz, r) in enumerate(((-14, 30, 112, 74), (30, -6, 96, 54), (-50, 60, 92, 50))):
            buisson(o, pl, S[-1] * (1, 1, 0) + (dx, dy, z + dz), r, 1400 + i * 5 + j, S=24, plat=.68)
    livre(o, "Pyramide", (1480, 1480, 860), 21000, 2048, pl, dist=2900, cible=(0, 0, 300), touche=5.0)


# ================================================================== Sahr-Vey : la cite ou l'on souffle le verre
def profil(K):
    """Rayon en fonction de z, courbe lisse passant par K = [(z, r)]."""
    S = np.array(spline([(z, r, 0) for z, r in K], 160))
    return lambda q: float(np.interp(q, S[:, 0], S[:, 1]))


def vase(o, c, h, r, seed, mat="verre"):
    g = rng(seed)
    k = [(.01, 0), (.45, 0), (.80, .14), (1.0, .36), (.84, .60), (.36, .76), (.30, .88), (.44, 1.0), (.36, 1.0), (.22, .90), (.01, .86)] if g.random() < .6 else [(.01, 0), (.62, 0), (.72, .10), (.95, .40), (.90, .66), (.50, .82), (.62, 1.0), (.52, 1.0), (.40, .84), (.01, .7)]
    q = lathe([(a * r, b * h) for a, b in k], 12, M[mat])
    o.append(teinte(place(q, c, (g.normal() * 3, g.normal() * 3, 0)), g.uniform(.1, .95)))


def oculus(o, r, a, z, R, seed, pf, mat="verre"):
    """Hublot de verre bombe pose sur un dome de profil pf."""
    d = np.array((pf(z + 4) - pf(z - 4), 8.0))
    d /= np.linalg.norm(d)
    n = polaire(d[1], a, -d[0])
    p = polaire(pf(z), a, z)
    L = [lathe([(R * .80, -14), (R * 1.22, -14), (R * 1.26, 2), (R * 1.16, 7), (R * .98, 7), (R * .90, 2), (R * .80, 0)], 18, M["laiton"], cap=False),
         teinte(lathe([(.01, R * .46), (R * .32, R * .41), (R * .64, R * .26), (R * .92, 0), (R * .92, -10), (.01, -10)], 18, M[mat]), rng(seed).uniform(.2, .9))]
    rivets(L, [polaire(R * 1.14, q, 6.4) for q in np.arange(8) * TAU / 8], (0, 0, 1), 2.6, "fer")
    for q in L:
        aligne(q, p, p + n)
    o += L


def toron(o, r, a, z, L, seed, mat="wood"):
    """Pieu de bois fiche dans la terre crue, qui depasse vers l'exterieur."""
    g = rng(seed)
    a = a + g.normal() * .02
    o.append(madrier(polaire(r - 26, a, z - 3), polaire(r + L * g.uniform(.8, 1.1), a, z + g.uniform(0, 5)), 11, 11, seed, mat, (0, 0, 1), (0, .3), usure=1.3))


def fissure(o, pf, a0, z0, z1, seed, mat="fusion", r=4.2, ep=12.0):
    """Fente qui luit : renvoie le predicat des briques manquantes."""
    g = rng(seed)
    z = np.linspace(z0, z1, 26)
    a = a0 + np.cumsum(g.normal(0, .030, 26)) + .05 * np.sin(z / 23 + seed)
    P = np.array([polaire(pf(q) - ep * .42, b, q) for q, b in zip(z, a)])
    o.append(tube(P, r * np.sin(np.linspace(.12, math.pi - .1, 26)) ** .5 * 1.5, 6, M[mat]))
    return lambda b, q: z0 < q < z1 and abs((b - np.interp(q, z, a) + math.pi) % TAU - math.pi) * pf(q) < 11 * math.sin((q - z0) / (z1 - z0) * math.pi) ** .5 + 3


def fourverre(v):
    """Fours de souffleurs : diametre 780, haut 560. 0 : ruche a col, hublots de verre, bulbe au sommet. 1 : dome creve sur un bain de verre fondu, deux cheminees."""
    debut()
    g = rng(100 + v)
    o, pl = [], []
    anneau(o, 326, 62, 66, -40, 24, ("adobe", "adobe", "gress"), 101 + v, 1.6, 1.4, 6, jit=3)
    o.append(disc(334, 14, M["adobe"], 60))
    if v == 0:
        pf = profil([(8, 314), (70, 322), (140, 312), (210, 284), (280, 238), (340, 180), (386, 128), (424, 104), (462, 98), (486, 108)])
        G = [(0, 116, 158), (TAU * .25, 78, 108), (TAU * .5, 78, 108), (TAU * .75, 78, 108)]
        F1 = fissure(o, pf, .62, 120, 330, 3)
        F2 = fissure(o, pf, -.95, 200, 372, 5)
        zt = 486
    else:
        pf = profil([(8, 306), (60, 310), (130, 306), (186, 298), (214, 302), (250, 288), (300, 246), (346, 176), (376, 96), (388, 30)])
        G = [(0, 104, 134), (TAU * .27, 78, 104), (-TAU * .27, 78, 104)]
        cx = lambda a, z: z > 208 + 26 * math.sin(a * 5 + 1) + 90 * sstep(.62, 1.25, abs((a - .25 + math.pi) % TAU - math.pi)) + 200 * sstep(1.0, 1.6, abs((a - .25 + math.pi) % TAU - math.pi)) + 14 * math.sin(a * 17)
        F1 = fissure(o, pf, -.75, 60, 230, 13)
        F2 = lambda a, z: False
        zt = 388
    ecart = lambda a, b: abs((a - b + math.pi) % TAU - math.pi)

    def trou(a, z):
        if v and cx(a, z):
            return True
        for b, w, h in G:
            y = ecart(a, b) * pf(z)
            if y < w / 2 + 8 and z < h - w / 2 or math.hypot(y, z - h + w / 2) < w / 2 + 8:
                return True
        return False
    sale = lambda a, z: any(ecart(a, b) * pf(z) < w * (.60 + .10 * math.sin(z / 9)) * (1 - .5 * (z - h) / (h * 1.1)) and h - 20 < z < h * 1.9 for b, w, h in G) or z > zt - 74 + 16 * math.sin(a * 7) and v == 0
    n0 = len(o)
    rond(o, pf, 8, zt - (0 if v == 0 else 2), 110 + v, "crue", 17, 42, 14, trou, (sale, "suie"), jeu=.05, noyau="adobe")
    # briques retirees au droit des fentes : on les rend plus sombres et enfoncees en remplacant l'objet
    for q in o[n0:]:
        if q.name.startswith("ecailles"):
            P = getV(q)
            k = P.reshape(-1, 12, 3)
            c = k.mean(1)
            m = np.array([F1(math.atan2(p[1], p[0]) % TAU, p[2]) or F2(math.atan2(p[1], p[0]) % TAU, p[2]) for p in c])
            k[m] = k[m] * (.93, .93, 1)
            setV(q, k.reshape(-1, 3))
    for i, (a, w, h) in enumerate(G):
        bouche(o, pf(h * .4) - 8, a, w, h, 130 + i * 7 + v * 50, "adobe" if i else "gres", "fusion", 78, 16)
    # Contreforts de terre et pieux
    for i in range(4):
        a = TAU * (i + .5) / 4 + (0 if v == 0 else (.12 if i in (0, 2) else -.12))
        L = []
        for k, (w, d, h, z, x) in enumerate(((112, 92, 92, -40, 322), (88, 78, 62, 50, 312), (66, 64, 50, 110, 300))):
            L.append(place(bloc(w, d, h, 160 + i * 5 + k + v * 31, "adobe", 9, 8, 2.0), (x, g.normal() * 3, z), (0, -5, g.normal() * 3)))
        for k in range(2):
            L.append(madrier((300, (k - .5) * 34, 128), (374, (k - .5) * 34, 134), 11, 11, 180 + i * 3 + k, "wood", (0, 0, 1), (0, .3), usure=1.3))
        o += tourne(L, a)
    if v == 0:
        for i in range(8):                                   # hublots
            a = TAU * (i + .5) / 8
            oculus(o, 0, a, 236, 26, 200 + i, pf)
        for i in range(16):
            toron(o, pf(318), TAU * (i + .25) / 16, 318, 44, 220 + i)
        for i in range(12):
            a = TAU * (i + .5) / 12
            if all(ecart(a, b) > .30 for b, _, _ in G):
                toron(o, pf(178), a, 178, 38, 240 + i)
        anneau(o, 92, 30, 20, 482, 12, ("gres", "adobe"), 260, 1.2, 1.2, 6)
        q = teinte(lathe([(100, 496), (96, 512), (84, 530), (62, 546), (34, 556), (.01, 560)], 14, M["verre"], smooth=False), .7)
        o.append(q)
        for i in range(7):
            a = TAU * i / 7
            o.append(tube([polaire(r, a, z) for r, z in ((103, 494), (99, 513), (87, 532), (64, 549), (35, 559), (6, 563))], [4.4] * 6, 7, M["laiton"]))
        o.append(tube([polaire(103, t, 497) for t in np.linspace(0, TAU, 41)], [5.5] * 41, 7, M["laiton"]))
        o.append(place(ico(3, M["laiton"]), (0, 0, 560), s=9))
    else:
        for i in range(14):
            a = TAU * (i + .5) / 14
            if ecart(a, .25) > 1.15:
                toron(o, pf(250), a, 250, 42, 220 + i)
        # Bain de verre fondu, croute refroidie, gerbe figee
        o.append(place(lathe([(.01, 0), (150, 0), (262, 3), (290, 10)], 60, M["fusion"], cap=False), (0, 0, 150)))
        for i in range(64):
            a, r = g.uniform(0, TAU), 262 * math.sqrt(g.random())
            s = g.uniform(38, 104)
            o.append(place(caillou(s * 1.3, s, 10, 270 + i, "suie" if g.random() < .86 else "verre", 14, 3), (*polaire(r, a)[:2], 153), (g.normal() * 5, g.normal() * 5, g.uniform(0, 90))))
        for i in range(9):
            a = i * 2.4
            k = math.sqrt(i / 9)
            o.append(aiguille(polaire(20 + 62 * k, a, 146) + (30, 10, 0), 27 - 12 * k, 152 * (1 - .55 * k), 300 + i, (math.cos(a) * .42 * k, math.sin(a) * .42 * k, 1), "verre", 7))
        # Coulee par la breche jusqu'au sol
        q = [(210, 60, 156), (268, 76, 172), (306, 88, 186), (322, 93, 150), (326, 95, 90), (338, 98, 36), (366, 104, 20)]
        S = echine(q, 40)
        o.append(tube(S, 19 + 5 * np.sin(np.arange(40) * .7), 9, M["fusion"]))
        o.append(tube(S + (3, 17, -8), 11 + 4 * np.sin(np.arange(40) * .9), 8, M["verre"]))
        o.append(tube(S + (3, -17, -9), 10 + 3 * np.sin(np.arange(40) * .8 + 2), 8, M["suie"]))
        # Deux cheminees
        for i, (x, y, r, H_) in enumerate(((-196, -118, 60, 552), (-214, 92, 50, 446))):
            p2 = profil([(120, r * 1.36), (220, r * 1.16), (320, r), (H_ - 30, r * .86), (H_, r * .94)])
            L = []
            rond(L, p2, 150, H_ - 12, 320 + i * 9, "crue", 17, 38, 13, None, (lambda a, z, H_=H_: z > H_ - 92 + 20 * math.sin(a * 4), "suie"), jeu=.05, noyau="suie")
            anneau(L, r * .74, 26, 20, H_ - 16, 9, ("gres", "adobe"), 330 + i, 1.2, 1.2, 6)
            L.append(place(lathe([(.01, 0), (r * .74, 0), (r * .5, 5), (.01, 8)], 18, M["fusion"]), (0, 0, H_ - 26)))
            for k in range(6):
                toron(L, r * .98, TAU * k / 6 + .3, 340 if i == 0 else 316, 32, 340 + i * 7 + k)
            o += pose(L, (x, y, 0))
        eboulis(o, 26, (250, 352, 30, 190), 350, (14, 46), ("adobe", "crue", "adobe"), 14)
    # Verrerie posee au pied, tas de bois
    for i in range(11):
        a = (.50 if i < 6 else -.46) + g.normal() * .10
        vase(o, polaire(g.uniform(336, 368), a, 22), g.uniform(30, 62), g.uniform(11, 20), 400 + i + v * 20)
    L = []
    for j in range(3):
        for i in range(5 - j):
            L.append(madrier((-46, (i - 2 + j / 2) * 17, 28 + j * 15), (46, (i - 2 + j / 2) * 17 + g.normal() * 3, 28 + j * 15), 15, 15, 430 + i * 3 + j, "wood", (0, 0, 1), usure=1.4))
    o += pose(L, polaire(338, -TAU * .36), (0, 0, math.degrees(-TAU * .36) + 90))
    # Sable accumule au pied
    for i in range(10):
        a = TAU * i / 10 + g.normal() * .15
        s = g.uniform(70, 130)
        o.append(place(caillou(s * .8, s * 1.5, 34, 450 + i, "adobe", 6, 3, .02), polaire(348, a, 20), (0, 0, math.degrees(a))))
    livre(o, "FourVerre%d" % v, (780, 780, 560), 18000, 2048, pl, dist=1500, cible=(0, 0, 200), touche=3.6)


def grandfour():
    """Le Grand Four de Sahr-Vey : diametre 1200, haut 900. Arcade de huit gueules, tours de terre a globes, coupole de verre ambre cerclee de laiton."""
    debut()
    g = rng(150)
    o, pl = [], []
    anneau(o, 520, 78, 62, -40, 34, ("gress", "adobe", "gress"), 151, 1.8, 1.4, 6, jit=3)
    anneau(o, 462, 74, 40, 18, 28, ("gres", "adobe", "gres"), 152, 1.8, 1.3, 6, jit=2.5)
    o.append(disc(520, 18, M["adobe"], 72))
    ecart = lambda a, b: abs((a - b + math.pi) % TAU - math.pi)
    G = [(TAU * i / 8, 138 if i == 0 else 104, 226 if i == 0 else 176) for i in range(8)]
    pf = profil([(20, 446), (90, 444), (180, 438), (270, 428), (300, 432)])

    def trou(a, z):
        for b, w, h in G:
            y = ecart(a, b) * pf(z)
            if y < w / 2 + 8 and z < h - w / 2 or math.hypot(y, z - h + w / 2) < w / 2 + 8:
                return True
        return False
    sale = lambda a, z: any(ecart(a, b) * pf(z) < w * (.62 + .10 * math.sin(z / 9)) and z > h - 26 for b, w, h in G)
    rond(o, pf, 20, 300, 153, "crue", 18, 46, 15, trou, (sale, "suie"), jeu=.05, noyau="adobe")
    for i, (a, w, h) in enumerate(G):
        bouche(o, 436, a, w, h, 160 + i * 9, "gres" if i == 0 else "adobe", "fusion", 92, 24 if i == 0 else 14, 20)
    # Corniche-galerie
    anneau(o, 380, 84, 26, 296, 30, ("gres", "adobe", "gres"), 240, 1.6, 1.3, 7, jit=2)
    p2 = profil([(318, 392), (360, 388), (410, 380), (436, 378)])
    rond(o, p2, 318, 436, 245, "crue", 18, 44, 14, None, (lambda a, z: z > 410 + 10 * math.sin(a * 9), "suie"), jeu=.05, noyau="adobe")
    for i in range(16):
        oculus(o, 0, TAU * (i + .5) / 16, 372, 25, 250 + i, p2)
    anneau(o, 356, 46, 22, 430, 28, ("gres", "adobe"), 270, 1.4, 1.2, 6)
    # Coupole : carreaux de verre, nervures et cerces de laiton
    pc = profil([(446, 372), (510, 366), (580, 340), (650, 292), (712, 226), (762, 146), (790, 78)])
    bris = lambda a, z: (ecart(a, .42) < .20 and 560 < z < 690) or (ecart(a, -2.0) < .2 and 500 < z < 580)
    rond(o, pc, 446, 792, 280, "verre", 50, 60, 9, bris, None, 0, 32, .010, .08, .004, None, 6, 0)
    for q in o[-9:]:                                         # vitrail : ambres voisins, pas un damier
        if q.data.materials and q.data.materials[0] == M["verre"] and len(q.data.vertices) > 400:
            set_col(q, "tint", .5 + (get_col(q, "tint")[:, 0] - .5).astype(np.float32) * .55)
    o.append(disc(384, 452, M["fusion"], 48))
    o.append(teinte(lathe([(pc(z) - 26, z) for z in np.linspace(446, 792, 24)], 48, M["fusion"], cap=False), .3))
    zs = np.linspace(444, 794, 22)
    for i in range(16):
        a = TAU * i / 16
        S = np.array([polaire(pc(z) + 3, a, z) for z in zs])
        o.append(latte(S, 13, 11, 300 + i, "laiton", (-math.sin(a), math.cos(a), 0), usure=.5))
    for z, w in ((452, 9), (560, 6), (668, 6), (740, 6)):
        o.append(tube([polaire(pc(z) + 5, t, z) for t in np.linspace(0, TAU, 65)], [w] * 65, 7, M["laiton"]))
    # Lanterne du sommet
    o.append(lathe([(84, 782), (96, 786), (96, 800), (70, 806), (62, 822), (.01, 822)], 16, M["laiton"], smooth=False))
    o.append(teinte(lathe([(58, 818), (64, 838), (56, 862), (34, 882), (.01, 890)], 10, M["verre"], smooth=False), .85))
    for i in range(6):
        a = TAU * i / 6
        o.append(tube([polaire(r, a, z) for r, z in ((66, 816), (71, 838), (62, 865), (38, 887), (4, 897))], [4.6] * 5, 7, M["laiton"]))
    o.append(aiguille((0, 0, 884), 9, 24, 330, (0, 0, 1), "laiton", 6))
    # Huit tours de terre, globes de verre, conduits vers la coupole
    for i in range(8):
        a = TAU * (i + .5) / 8
        L = []
        H_ = (388, 340, 372, 330, 392, 344, 366, 336)[i]
        pt = profil([(14, 78), (90, 72), (200, 60), (H_ - 60, 47), (H_ - 18, 42), (H_, 46)])
        rond(L, pt, 14, H_, 340 + i * 5, "crue" if i % 3 else "adobe", 18, 36, 13, None, (lambda b, z, H_=H_: z > H_ - 40 + 12 * math.sin(b * 3), "suie"), jeu=.06, noyau="adobe")
        anneau(L, 26, 28, 16, H_ - 4, 7, ("gres", "adobe"), 350 + i, 1.2, 1.2, 5)
        L.append(place(bloc(150, 128, 78, 360 + i, "adobe", 9, 9, 1.8), (0, 0, -40), (0, 0, g.normal() * 4)))
        for z in (128, 236):
            for k in range(6):
                toron(L, pt(z), TAU * k / 6 + z, z, 30, 370 + i * 13 + k + int(z))
        L.append(place(teinte(ico(3, M["verre"]), g.uniform(.3, .9)), (0, 0, H_ + 34), s=(33, 33, 31)))
        for k in range(4):
            q = np.linspace(-1.2, 1.45, 9)
            L.append(tube([polaire(math.cos(t) * 35, TAU * k / 4, H_ + 34 + math.sin(t) * 33) for t in q], [3.4] * 9, 6, M["laiton"]))
        o += tourne(pose(L, (512, 0, 0)), a)
        if i % 2 == 0:
            p = polaire(478, a, H_ - 52)
            conduit(o, [p, polaire(430, a, H_ + 18), polaire(398, a, 428), polaire(372, a, 470)], 13, 400 + i, "cuivre", (.10, .86), 24)
    # Rampe d'entree et verrerie
    for k in range(3):
        bl(o, 58, 190 - k * 16, 60 + k * 14, 420 + k, "gres", (566 - k * 42, 0, -40), n=9, b=5)
    for i in range(18):
        a = (.20 if i % 2 else -.20) + g.normal() * .05
        vase(o, polaire(g.uniform(500, 566), a, 22 if i % 3 else 24), g.uniform(34, 74), g.uniform(12, 24), 430 + i)
    for i in range(16):
        a = TAU * i / 16 + g.normal() * .12
        s = g.uniform(90, 170)
        if ecart(a, 0) > .25:
            o.append(place(caillou(s * .7, s * 1.4, 40, 460 + i, "adobe", 6, 3, .02), polaire(548, a, 16), (0, 0, math.degrees(a))))
    livre(o, "GrandFour", (1200, 1200, 900), 22000, 2048, pl, dist=2350, cible=(0, 0, 330), touche=4.6, saillie=14.0)


def mursable(v):
    """Mur de terre battue effondre : 400 x 310 x 300, a repeter tous les 310. Les deux bouts ont le meme profil."""
    debut()
    g = rng(500 + v)
    o, pl = [], []
    vv = Vol((-206, -159, -44), (206, 159, 306), 2.6)
    x, y, z = vv.X, vv.Y, vv.Z
    k = 1 - sstep(96, 150, np.abs(y))                        # 1 au milieu, 0 aux bouts : raccord exact
    if v == 0:
        crete = 236 - k * (118 * np.exp(-((y - 34) / 52) ** 2) - 58 * np.exp(-((y + 62) / 30) ** 2))
    else:
        crete = 236 + k * (50 * np.exp(-((y + 30) / 60) ** 2) - 46 * np.exp(-((y - 72) / 24) ** 2))
    G2 = np.stack(np.meshgrid(vv.ax[1] / 17, vv.ax[2] / 60, indexing="ij"), -1).reshape(-1, 2)
    n2 = fbm(np.concatenate([G2, np.full((len(G2), 1), v * 7.1)], 1), 4, 9 + v).reshape(len(vv.ax[1]), len(vv.ax[2]))[None]
    Gx = np.stack(np.meshgrid(vv.ax[0] / 26, vv.ax[1] / 26, indexing="ij"), -1).reshape(-1, 2)
    n1 = fbm(np.concatenate([Gx, np.full((len(Gx), 1), v * 3.3)], 1), 4, 19 + v).reshape(len(vv.ax[0]), len(vv.ax[1]))[..., None]
    ep = 58 + np.clip(300 - z, 0, 340) * .15
    lit = np.abs(np.mod(z + 6 * np.sin(y / 61), 41) - 20.5)  # lits de terre battue
    ep = ep - 5.0 * sstep(17.5, 20.5, lit) + n2 * 11 * k
    F = np.maximum(np.abs(x + 22) - ep, z - crete - n1 * 26 * k)
    tal = lambda c, w, h, dy=0.0: h * np.clip(1 - np.abs(x - c) / w, 0, 1)
    talus = np.maximum(tal(-30, 176, 122) , tal(40, 160, 92)) + k * (n1 * 20 + 52 * np.exp(-(((x - 96) / 62) ** 2 + ((y - (30 if v == 0 else -40)) / 66) ** 2)))
    F = smin(F, (z - talus) * .72, 16)
    F = np.maximum(F, np.abs(x) - 198)
    if v:                                                    # fenetre en ogive
        yy = y + 28
        f = np.maximum(np.abs(yy) - 25, np.maximum(118 - z, np.sqrt(yy * yy + (z - 176) ** 2) * 1.0 - 34))
        f = np.maximum(np.sqrt(np.clip(np.abs(yy) + 9, 0, 999) ** 2 + np.clip(z - 178, 0, 999) ** 2) - 35, 120 - z)
        F = np.maximum(F, -f)
    F = np.maximum(F, np.abs(y) - 155)
    q = sculpte(vv, F, "adobe", 510 + v, 90000, 1.6, 14, .5)
    P, Nn = getV(q), getN(q)                                 # erosion : ravines, croute craquelee, graviers dechausses
    m = (1 - sstep(140, 153, np.abs(P[:, 1])))
    mur = np.clip(1 - np.abs(Nn[:, 2]) * 1.4, 0, 1)
    ra = fbm(np.stack([P[:, 0] / 90, P[:, 1] / 11, P[:, 2] / 80], 1), 4, 31 + v, ridged=True)
    cr = fbm(P / 23, 3, 37 + v, ridged=True)
    gr = fbm(P / 5.5, 2, 41 + v)
    d = -6.0 * mur * sstep(.56, .88, ra) - 3.4 * sstep(.72, .92, cr) + .7 * gr
    P = P + Nn * (d * m)[:, None]
    setV(q, P)
    facette(q, 43 + v, 34, (.10, 1.5), .30)
    P[:, 1] = np.where(m > .02, getV(q)[:, 1], P[:, 1])
    P[:, [0, 2]] = np.where(m[:, None] > .02, getV(q)[:, [0, 2]], P[:, [0, 2]])
    setV(q, P)
    e = np.abs(np.mod(P[:, 2] + 6 * np.sin(P[:, 1] / 61), 41) - 20.5)
    set_col(q, "tint", np.clip(.5 + .28 * np.sin(np.floor((P[:, 2] + 6 * np.sin(P[:, 1] / 61)) / 41) * 2.4) - .4 * sstep(17, 20.5, e), 0, 1).astype(np.float32))
    o.append(q)
    pe = Peau([q])
    # Briques crues mises a nu, pieux, linteau
    B = []
    for c, w, h in (((-60, 150), 62, 60), ((92, 116), 40, 44)) if v == 0 else (((84, 130), 56, 56), ((-104, 96), 40, 40)):
        for j in range(int(h / 9)):
            for i in range(int(w / 17)):
                yy, zz = c[0] - w / 2 + (i + .5 * (j % 2)) * 17, c[1] - h / 2 + j * 9
                if ((yy - c[0]) / w * 2) ** 2 + ((zz - c[1]) / h * 2) ** 2 < 1 + g.normal() * .2:
                    p, n = pe.pres((200, yy, zz))
                    b = pe.t.ray_cast((205, yy, zz), (-1, 0, 0))
                    if b[0] is not None:
                        B.append((b[0][0] - 1.0, yy, zz))
    if B:
        o.append(ecailles(B, YY, ZZ, 15.6, 7.8, 9, 520 + v, "crue", jeu=.05, ch=.2, dev=.03))
    for i, (yy, zz) in enumerate(((-126, 186), (-84, 196), (126, 190), (60 if v else -40, 200)) + (((-28, 96),) if v else ())):
        if v == 0 and yy == 126 or True:
            for s in (1, -1):
                h = pe.t.ray_cast((205 * s, yy, zz), (-s, 0, 0))
                if h[0] is not None and h[0][0] * s > 0:
                    o.append(madrier((h[0][0] - s * 20, yy, zz), (h[0][0] + s * g.uniform(18, 34), yy + g.normal() * 4, zz + 2), 11, 11, 530 + i + v * 9 + s, "wood", (0, 0, 1), (0, .35), usure=1.4))
    if v:
        o.append(madrier((62, -28, 214), (-96, -28, 214), 14, 12, 545, "wood", (0, 1, 0), usure=1.4)) if False else None
        for x_ in (26, -18, -62):
            o.append(madrier((x_, -76, 211), (x_, 20, 211), 24, 13, 546 + int(x_), "wood", (1, 0, 0), usure=1.4))
    for i in range(15):                                      # mottes de mur, briques tombees
        s = g.uniform(16, 46) if i < 9 else g.uniform(12, 17)
        yy = g.uniform(-112, 112)
        xx = g.uniform(66, 180) * (1 if i % 3 else -1)
        h = pe.t.ray_cast((xx, yy, 400), (0, 0, -1))
        r = tuple(g.uniform(-24, 24, 2)) + (g.uniform(0, 90),)
        o.append(place(bloc(s * 1.4, s, s * .8, 550 + i + v * 20, "adobe" if i < 9 else "crue", 7, 4 if i < 9 else 1.2, 2.6 if i < 9 else .6), (xx, yy, h[0][2] - s * .25), r))
    C, S = [], []                                            # cailloutis, dans la texture
    for i in range(230):
        xx, yy = g.uniform(-190, 190), g.uniform(-140, 140)
        h = pe.t.ray_cast((xx, yy, 400), (0, 0, -1))
        if h[0] is not None and h[1][2] > .35:
            C.append(h[0])
            S.append(g.uniform(1.6, 4.4) if i % 12 else g.uniform(5, 9))
    q = [place(ico(1, M["crue" if i % 3 else "adobe"]), p, tuple(g.uniform(0, 90, 3)), (s, s * .8, s * .6)) for i, (p, s) in enumerate(zip(C, S))]
    pl.append(net(join(q, "graviers"), 20))
    if v == 0:                                               # jarre de verre brisee dans les decombres
        h = pe.t.ray_cast((132, 66, 400), (0, 0, -1))
        vase(o, (132, 66, h[0][2] - 4), 40, 17, 566)
        vase(o, (150, 40, pe.t.ray_cast((150, 40, 400), (0, 0, -1))[0][2] - 4), 26, 13, 567)
    livre(o, "MurSable%d" % v, (400, 310, 300), 3600, 1024, pl, maille=2.4, dist=900, touche=3.0, cible=(0, 0, 110), cale=False)


class Sommets:
    """Accumulateur pour les plantes peintes par sommet."""

    def __init__(s):
        s.V, s.F, s.C, s.A, s.n = [], [], [], [], 0

    def plus(s, P, F, C, A):
        P = np.asarray(P, float)
        s.V.append(P)
        s.F += [tuple(int(k) + s.n for k in f) for f in F]
        s.C.append(np.broadcast_to(np.asarray(C, float), (len(P), 3)).copy())
        s.A.append(np.broadcast_to(np.asarray(A, float), (len(P),)).copy())
        s.n += len(P)

    def tige(s, P, R, seg, C, A, bosse=None):
        """Tronc ou branche : bosse(l, a) module le rayon, C(b, l) la couleur."""
        P, R = np.asarray(P, float), np.asarray(R, float)
        n = len(P)
        T = np.gradient(P, axis=0)
        T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9
        X = np.cross(T, (0.02, 1.0, 0.03))
        X /= np.linalg.norm(X, axis=1)[:, None] + 1e-9
        Y = np.cross(T, X)
        a = np.arange(seg) / seg * TAU
        l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        k = np.ones((n, seg)) if bosse is None else bosse(l[:, None], a[None])
        V = P[:, None] + (X[:, None] * np.cos(a)[None, :, None] + Y[:, None] * np.sin(a)[None, :, None]) * (R[:, None] * k)[..., None]
        F = [(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j) for i in range(n - 1) for j in range(seg)]
        F.append(tuple((n - 1) * seg + j for j in range(seg)))
        c = C(k, l[:, None], a[None]) if callable(C) else np.broadcast_to(np.asarray(C, float), (n, seg, 3))
        s.plus(V.reshape(-1, 3), F, c.reshape(-1, 3), np.repeat(np.broadcast_to(np.asarray(A, float), (n,)), seg))

    def parts(s):
        return [(np.concatenate(s.V), s.F, np.concatenate(s.C), np.concatenate(s.A))]


def palmier(v):
    """Palmier de Sahr-Vey, 620 de haut, peint par sommet, vent dans l'alpha. 0 : penche. 1 : a deux tetes."""
    reset()
    g = rng(600 + v)
    s = Sommets()
    ec0, ec1 = np.array((.050, .034, .024)), np.array((.215, .155, .100))

    def fut(K, R, n):
        P = echine(K, n)
        r = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(R)), R)
        z = np.arange(n) % 2                                 # ecailles : un anneau large, un anneau rentre
        s.tige(P, r * (1 + .13 * z), 9, lambda k, l, a: (ec0 + (ec1 - ec0) * np.clip(.25 + .60 * z[:, None] + .25 * np.sin(a * 3 + l / 19), 0, 1)[..., None]) * (.55 + .45 * sstep(-20, 90, l))[..., None], 0,
               lambda l, a: 1 + .07 * np.cos(a * 4 + l / 23))
        return P[-1], P[-1] - P[-3]

    def tete(c, d, nb, L, seed):
        g = rng(seed)
        d = d / np.linalg.norm(d)
        s.tige([c - d * 14, c + d * 6, c + d * 24], [15, 19, 5], 8, (.150, .100, .052), .1)
        for i in range(nb):
            rg = i % 3                                       # trois etages de palmes : dressees, etalees, tombantes
            a = i * 2.399 + g.normal() * .12
            l = L * g.uniform(.86, 1.08) * (.86, 1.0, .92)[rg]
            up, ch = (1.05, .60, .15)[rg], (1.10, 1.25, 1.05)[rg]
            t = np.linspace(0, 1, 9)
            th = up - (up + 1.25) * t ** 1.15 * ch * .78
            dr = np.r_[0, np.cumsum(np.cos(th[:-1])) / 8] * l
            dz = np.r_[0, np.cumsum(np.sin(th[:-1])) / 8] * l
            u = np.array((math.cos(a), math.sin(a), 0))
            w = np.array((-u[1], u[0], 0))
            S = c + d * 10 + u * dr[:, None] + np.array((0, 0, 1.0)) * dz[:, None] + w * (g.normal() * 16 * t ** 2)[:, None]
            tn = np.array(((.075, .130, .038), (.052, .108, .038), (.115, .115, .040))[rg]) * g.uniform(.85, 1.2)
            N_ = 9
            Tg = np.gradient(S, axis=0)
            Tg /= np.linalg.norm(Tg, axis=1)[:, None]
            # nervure
            e = (3.4 * (1 - t) + .8)[:, None]
            h = np.cross(Tg, w)
            s.plus(np.concatenate([S + w * e, S - w * e, S - h * e * .9]), [(j, j + 1, N_ + j + 1, N_ + j)[::-1] for j in range(N_ - 1)], np.array((.150, .150, .060)) * (.5 + .7 * np.tile(t, 3))[:, None], np.tile(t * .55, 3))
            nf = 13
            for sg in (-1, 1):
                for j in range(nf):
                    q = .10 + .90 * (j + .5) / nf
                    p = np.array([np.interp(q, t, S[:, k]) for k in range(3)])
                    tg = np.array([np.interp(q, t, Tg[:, k]) for k in range(3)])
                    m = l * .34 * math.sin(math.pi * min(1, .16 + q * .80)) ** .8 * g.uniform(.84, 1.12)
                    dd = w * sg * .86 + tg * (.42 + .45 * q) + np.array((0, 0, -.30 - .25 * g.random()))
                    dd /= np.linalg.norm(dd)
                    b = tg * (l / nf * .56)
                    P = [p - b * .5, p + b * .7, p + dd * m * .55 + b * .75 + (0, 0, m * .05), p + dd * m - (0, 0, m * .16)]
                    c0 = tn * (.62 + .40 * q)
                    s.plus(P, [(0, 1, 2, 3)] if sg > 0 else [(3, 2, 1, 0)], [c0 * .55, c0 * .72, c0 * 1.12, c0 * 1.7], [.15 + .4 * q, .15 + .4 * q, .4 + .5 * q, .5 + .5 * q])
        for i in range(4):                                   # regimes de dattes
            a = i * TAU / 4 + g.uniform(0, 1)
            p = c + polaire(20, a, -4)
            for k in range(3):
                s.tige([p + polaire(k * 7, a, 2 - k * 2), p + polaire(5 + k * 7, a, -12 - k * 6), p + polaire(6 + k * 6, a, -30 - k * 8)], [5, 8.5, 2.5], 5, np.array(((.32, .13, .030), (.42, .19, .045), (.25, .085, .025))[k]), .2)
    if v == 0:
        c, d = fut([(0, 0, -40), (4, 0, 40), (26, 8, 180), (70, 20, 330), (104, 26, 470)], [31, 24, 18, 15, 13.5], 34)
        tete(c, d, 18, 224, 610)
    else:
        c, d = fut([(0, -6, -40), (-3, -8, 30), (-26, -34, 150), (-46, -70, 300), (-40, -92, 452)], [32, 25, 17, 14, 12.5], 32)
        tete(c, d, 15, 206, 620)
        c, d = fut([(6, 6, 6), (22, 26, 76), (46, 66, 170), (58, 104, 292)], [21, 17, 14, 12], 20)
        tete(c, d, 12, 176, 630)
    for i in range(7):                                       # racines aeriennes
        a = i * TAU / 7 + g.normal() * .2
        s.tige([polaire(12, a, 26), polaire(30, a, 6), polaire(44, a + .2, -16)], [8, 6, 3], 5, (.085, .058, .038), 0)
    V, F, C, A = s.parts()[0]
    V[:, :2] -= (V[V[:, 2] > 200][:, :2].max(0) + V[V[:, 2] > 200][:, :2].min(0)) * .5 * (.35 if v == 0 else .5)
    z = V[:, 2].max()
    V[:, 2] = np.where(V[:, 2] > 0, V[:, 2] * 620 / z, V[:, 2])
    log("triangles", sum(len(f) - 2 for f in F))
    KV.plante("Palmier%d" % v, [(V, F, C, A)], 330, 1350, .45)


# ================================================================== Outils de charpente et de tole
def _repere(f, s, t):
    e = .01
    du, dv = (np.asarray(f(min(1, s + e), t), float) - np.asarray(f(max(0, s - e), t), float)) / (min(1, s + e) - max(0, s - e)), (np.asarray(f(s, min(1, t + e)), float) - np.asarray(f(s, max(0, t - e)), float)) / (min(1, t + e) - max(0, t - e))
    lu, lv = np.linalg.norm(du) + 1e-6, np.linalg.norm(dv) + 1e-6
    n = np.cross(du / lu, dv / lv)
    return np.asarray(f(s, t), float), du / lu, dv / lv, n / (np.linalg.norm(n) + 1e-9), lu, lv


def nappe(o, f, nu, nv, seed, mat, ep=4.0, trou=None, rec=1.5, forme="ardoise", jeu=.04, decal=True, haut=2.0, pente=.08, dev=.014, manque=.008):
    """Couvre une surface f(s, t) (t = 0 en bas) de plaques qui se recouvrent : tuiles, bardeaux, toles."""
    g = rng(seed)
    C, U_, V_, W, Hh = [], [], [], [], []
    for j in range(nv):
        d = .5 if decal and j % 2 else 0
        for i in range(nu + (1 if d else 0)):
            s, t = np.clip((i + .5 - d) / nu, .25 / nu, 1 - .25 / nu), (j + .5) / nv
            if (trou and trou(s, t)) or g.random() < manque:
                continue
            p, u, v, n, lu, lv = _repere(f, s, t)
            w = lu / nu * (.5 if d and i in (0, nu) else 1)
            C.append(p + n * (haut + g.uniform(0, .8)))
            U_.append(u)
            V_.append(v - n * pente)
            W.append(w * g.uniform(.90, .985))
            Hh.append(lv / nv * rec)
    q = ecailles(C, U_, V_, W, Hh, ep, seed + 1, mat, forme, jeu, .35, dev)
    o.append(q)
    return q


def sousface(o, f, nu, nv, seed, mat="poutre", ep=4.0, trou=None, prof=4.0):
    C, U_, V_, W, Hh = [], [], [], [], []
    for j in range(nv):
        for i in range(nu):
            s, t = (i + .5) / nu, (j + .5) / nv
            if trou and trou(s, t):
                continue
            p, u, v, n, lu, lv = _repere(f, s, t)
            C.append(p - n * prof), U_.append(u), V_.append(v), W.append(lu / nu + .5), Hh.append(lv / nv - .8)
    q = ecailles(C, U_, V_, W, Hh, ep, seed, mat, "rect", .01, .2, .004)
    o.append(q)


def chevrons(o, f, S_, seed, mat="poutre", w=9.0, h=12.0, prof=13.0, t0=0.0, t1=1.0, n=10):
    for i, s in enumerate(S_):
        P = []
        for t in np.linspace(t0, t1, n):
            p, u, v, nn, _, _ = _repere(f, s, t)
            P.append(p - nn * prof)
        o.append(latte(np.array(P), w, h, seed + i, mat, tuple(u), usure=.9))


def bardage(o, L, H0, seed, mat="wood", w=22.0, trous=(), crete=None, z0=-6.0, ep=6.0, x=0.0, manque=.03, usure=1.1):
    """Mur de planches verticales, le long de Y de 0 a L, face vers +X."""
    g = rng(seed)
    n = max(1, int(round(L / w)))
    w = L / n
    for i in range(n):
        y = (i + .5) * w
        zt = H0 if crete is None else min(H0, crete(y))
        I = [(z0, zt + g.normal() * 1.2)]
        for t in trous:
            if t[0] < y < t[1]:
                I = [q for a, b in I for q in ((a, min(b, t[2])), (max(a, t[3]), b)) if q[1] - q[0] > 8]
        for k, (a, b) in enumerate(I):
            if g.random() < manque and b - a > 60:
                a += (b - a) * g.uniform(.15, .5)
            o.append(madrier((x - ep / 2 + g.normal() * .7, y + g.normal() * .4, a), (x - ep / 2 + g.normal() * .9, y + g.normal() * .4, b), ep, w - .9, seed * 7 + i * 3 + k, mat, (1, 0, 0), usure=usure))


def verriere(o, y, z, w, h, seed, nx=4, nz=3, mat="lampe", cadre="fer", x=0.0, casse=.10):
    """Grande baie vitree a petits carreaux ; quelques carreaux casses ou bouches."""
    g = rng(seed)
    C, K = [], []
    for i in range(nx):
        for j in range(nz):
            p = (x - 6, y - w / 2 + (i + .5) * w / nx, z + (j + .5) * h / nz)
            (K if g.random() < casse else C).append(p)
    o.append(ecailles(C, YY, ZZ, w / nx - 1, h / nz - 1, 3, seed, mat, jeu=.005, ch=.15, dev=.012))
    o.append(ecailles(K, YY, ZZ, w / nx - 1, h / nz - 1, 3, seed + 1, "fer" if g.random() < .5 else "void", jeu=.005, ch=.15, dev=.02))
    for i in range(nx + 1):
        e = 7 if i in (0, nx) else 3.4
        o.append(madrier((x - 2, y - w / 2 + i * w / nx, z - 2), (x - 2, y - w / 2 + i * w / nx, z + h + 2), 7, e, seed + 3 + i, cadre, usure=.3))
    for j in range(nz + 1):
        e = 7 if j in (0, nz) else 3.4
        o.append(madrier((x - 1.6, y - w / 2 - 2, z + j * h / nz), (x - 1.6, y + w / 2 + 2, z + j * h / nz), 7, e, seed + 20 + j, cadre, usure=.3))


def ferme(o, pl, a, b, w, h, seed, mat="fer", x=(1, 0, 0), pas=16.0):
    """Poutre de fer rivetee."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    o.append(madrier(a, b, w, h, seed, mat, x, usure=.25))
    d = b - a
    L = np.linalg.norm(d)
    d /= L
    x = np.asarray(x, float)
    x = x - d * (x @ d)
    x /= np.linalg.norm(x) + 1e-9
    y = np.cross(d, x)
    P, N_ = [], []
    for k in np.arange(pas / 2, L, pas):
        for s in (-1, 1):
            P += [a + d * k + x * w / 2 * s + y * h * .28, a + d * k + x * w / 2 * s - y * h * .28]
            N_ += [x * s, x * s]
    rivets(pl, P, N_, 1.7, mat)


def cuve(o, pl, r, z0, z1, seed, mat="fer", nb=9, nv=6, frette="laiton", trou=None):
    """Cylindre de toles rivetees de profil r(z), cercle de bandes."""
    r = r if callable(r) else (lambda q, r=r: r)
    f = lambda s, t: polaire(r(z0 + (z1 - z0) * t), s * TAU, z0 + (z1 - z0) * t)
    nappe(o, f, nb, nv, seed, mat, 3.2, trou, 1.05, "rect", .006, True, .6, .012, .004, 0)
    o.append(teinte(lathe([(r(z) - 3, z) for z in np.linspace(z0, z1, nv * 2 + 1)], 40, M["noirci"], cap=False), .4))
    for j in range(nv + 1):
        z = z0 + (z1 - z0) * j / nv
        if frette and j % 2 == 0:
            o.append(tube([polaire(r(z) + 1.4, t, z) for t in np.linspace(0, TAU, 49)], [4.2] * 49, 6, M[frette]))
        n = int(TAU * r(z) / 17)
        a = np.arange(n) * TAU / n
        rivets(pl, [polaire(r(z) + 2.4, q, z + 7) for q in a], [polaire(1, q) for q in a], 2.0, mat)


# ================================================================== Cindrefer : la guilde des mecaniciens
def hautfourneau():
    """Haut fourneau de Cindrefer : 960 x 960 x 980. Coulee vers +X, cowpers de tole, monte-charge oblique, cheminee, poste de chauffe."""
    debut()
    g = rng(700)
    o, pl = [], []
    B = 470
    for k in range(4):                                       # socle
        L = []
        rangee(L, 0, -B, B, -40, 66, 84, 128, 701 + k, ("sd", "mid", "sd"), 1.2, 6, 1.5)
        o += pose(pose(L, (B, 0, 0)), (0, 0, 0), (0, 0, 90 * k))
    J = np.linspace(-400, 400, 8)
    for i, a in enumerate(J[:-1]):
        for j, b in enumerate(J[:-1]):
            w = J[1] - J[0]
            o.append(place(taille(w - 1.4, w - 1.4, 22, 710 + i * 9 + j, M[("sd", "mid", "sd")[int(g.integers(3))]], 5, 3, .6), (a + w / 2, b + w / 2, 3 + g.uniform(-1.4, 1))))
    cx, cy = -70.0, 40.0
    # Le fourneau : creuset, ventre, cuve qui se resserre, gueulard
    F_ = []
    pf = profil([(24, 236), (110, 228), (190, 224), (260, 240), (330, 236), (450, 206), (580, 172), (690, 152), (740, 158)])
    ecart = lambda a, b: abs((a - b + math.pi) % TAU - math.pi)
    G = [(0, 128, 168), (TAU * .28, 74, 104), (-TAU * .28, 74, 104)]

    def trou(a, z):
        for b, w, h in G:
            y = ecart(a, b) * pf(z)
            if y < w / 2 + 8 and z < h - w / 2 or math.hypot(y, z - h + w / 2) < w / 2 + 8:
                return True
        return False
    sale = lambda a, z: (ecart(a, 0) * pf(z) < 76 and 150 < z < 330 + 20 * math.sin(a * 23)) or z > 660 + 18 * math.sin(a * 7)
    rond(F_, pf, 24, 742, 720, "brique", 17, 42, 14, trou, (sale, "suie"), jeu=.04)
    for i, (a, w, h) in enumerate(G):
        bouche(F_, 222, a, w, h, 730 + i * 9, "mid" if i == 0 else "sd", "fusion", 80, 22 if i == 0 else 14, 22)
    for z, w in ((206, 9), (300, 8), (392, 7), (470, 7), (548, 7), (626, 7), (700, 8)):      # frettes de fer
        o_ = [q * TAU / 60 for q in range(61)]
        F_.append(latte(np.array([polaire(pf(z) + 5, t, z) for t in o_]), 7, w * 2.0, 740 + int(z), "fer", (0, 0, 1), usure=.2)) if False else F_.append(lathe([(pf(z) - 2, z - w), (pf(z) + 6, z - w), (pf(z) + 6, z + w), (pf(z) - 2, z + w)], 56, M["fer"], cap=False, smooth=False))
        rivets(pl, [polaire(pf(z) + 6.4, t, z) + (cx, cy, 0) for t in np.arange(40) * TAU / 40], [polaire(1, t) for t in np.arange(40) * TAU / 40], 2.8, "laiton")
    for i in range(10):                                      # montants de fer
        a = TAU * (i + .5) / 10
        z = np.linspace(208, 700, 16)
        F_.append(latte(np.array([polaire(pf(q) + 6, a, q) for q in z]), 13, 8, 750 + i, "fer", (-math.sin(a), math.cos(a), 0), usure=.3))
    # Couronne de vent et tuyeres
    R = 300
    F_.append(teinte(tube([polaire(R, t, 270) for t in np.linspace(0, TAU, 61)], [21] * 61, 12, M["cuivre"]), .5))
    for i in range(8):
        a = TAU * (i + .5) / 8
        bride(F_, polaire(R, a, 270), (-math.sin(a), math.cos(a), 0), 21, "laiton", 8, 8)
        conduit(F_, [polaire(R, a, 262), polaire(R - 6, a, 210), polaire(R - 40, a, 172), polaire(222, a, 160)], 12, 760 + i, "cuivre", (.12, .85), 16)
        F_.append(madrier(polaire(R + 4, a + .2, 20), polaire(R + 4, a + .2, 256), 13, 13, 770 + i, "fer", usure=.3))
    # Gueulard : plate-forme, garde-corps, cloche, lueur
    F_.append(lathe([(150, 728), (222, 740), (222, 754), (120, 754)], 40, M["noirci"], cap=False, smooth=False))
    nappe(F_, lambda s, t: polaire(222 - 92 * t, s * TAU, 755), 26, 3, 775, "fer", 3, None, 1.02, "rect", .01, True, 1, 0, .006)
    for i in range(16):
        a = TAU * i / 16
        F_.append(madrier(polaire(215, a, 752), polaire(215, a, 800), 5, 5, 780 + i, "fer", usure=.2))
    for z in (778, 800):
        F_.append(tube([polaire(215, t, z) for t in np.linspace(0, TAU, 49)], [2.8] * 49, 5, M["fer"]))
    p2 = profil([(752, 128), (800, 120), (838, 116), (850, 126)])
    cuve(F_, [], p2, 752, 850, 785, "rust", 10, 3, "fer")
    F_.append(place(lathe([(.01, 0), (112, 0), (70, 9), (.01, 14)], 30, M["fusion"]), (0, 0, 826)))
    F_.append(lathe([(74, 838), (62, 862), (34, 884), (12, 890), (12, 930), (.01, 930)], 20, M["noirci"], smooth=True))
    for i in range(4):
        a = TAU * i / 4 + .4
        F_.append(tube(echine([polaire(122, a, 842), polaire(112, a, 892), polaire(60, a, 922), polaire(8, a, 924)], 14), [6] * 14, 7, M["fer"]))
    o += pose(F_, (cx, cy, 0))
    # Cowpers de tole (rechauffeurs) relies au gueulard et a la couronne
    for i, (x, y, r, h) in enumerate(((-318, -300, 92, 600), (-108, -352, 84, 528))):
        L = []
        p3 = lambda z, r=r: r
        cuve(L, pl_ := [], p3, 24, h, 800 + i * 9, "noirci" if i else "fer", 9, 7, "laiton")
        L.append(teinte(lathe([(r + 7, h - 4), (r + 7, h + 8), (r * .96, h + 14), (r * .80, h + 40), (r * .50, h + 62), (r * .2, h + 72), (.01, h + 74)], 30, M["vert"]), .4))
        L.append(place(lathe([(.01, 0), (15, 0), (15, 22), (21, 26), (21, 32), (.01, 36)], 12, M["laiton"]), (0, 0, h + 68)))
        L.append(lathe([(r + 16, 20), (r + 16, 44), (r + 4, 52), (r - 4, 52)], 28, M["mid"], cap=False, smooth=False))
        for k in range(12):                                  # echelle
            L.append(madrier((r + 8, -13, 70 + k * 38), (r + 8, 13, 70 + k * 38), 3.4, 3.4, 820 + k, "fer", usure=.2))
        for s in (-1, 1):
            L.append(madrier((r + 8, s * 14, 40), (r + 8, s * 14, 520 if i == 0 else 500), 4.4, 4.4, 835 + s, "fer", usure=.2))
        L += pl_
        o += pose(L, (x, y, 0), (0, 0, 24 if i == 0 else 60))
    conduit(o, [(-318, -300, 600), (-316, -290, 716), (-270, -196, 764), (cx - 100, cy - 96, 736)], 26, 840, "cuivre", (.16, .5, .9), 34)
    conduit(o, [(-240, -330, 330), (-196, -344, 342), (-176, -350, 330)], 22, 841, "cuivre", (.3, .8), 12)
    conduit(o, [(-108, -268, 170), (-90, -240, 214), (cx + 6, cy - 312, 262)], 21, 842, "cuivre", (.1, .9), 16)
    # Cheminee de brique
    L = []
    pc = profil([(20, 82), (120, 72), (500, 54), (880, 44), (930, 46)])
    rond(L, pc, 20, 940, 850, "brique", 17, 38, 12, None, (lambda a, z: z > 800 + 26 * math.sin(a * 3), "suie"), jeu=.04)
    L.append(lathe([(40, 926), (62, 936), (62, 954), (54, 962), (54, 978), (38, 980), (38, 930)], 14, M["mid"], cap=False, smooth=False))
    L.append(place(lathe([(.01, 0), (40, 0), (.01, 3)], 16, M["fusion"]), (0, 0, 944)))
    for z in (240, 470, 700):
        L.append(lathe([(pc(z) - 2, z - 7), (pc(z) + 5, z - 7), (pc(z) + 5, z + 7), (pc(z) - 2, z + 7)], 20, M["fer"], cap=False, smooth=False))
    L.append(place(bloc(196, 196, 96, 855, "sd", 9, 8, 1.6), (0, 0, -30)))
    o += pose(L, (-352, 330, 0))
    # Monte-charge oblique : deux longerons, traverses, wagonnet
    a0, a1 = np.array((330.0, 408, 24)), np.array((cx + 96, cy + 150, 800.0))
    d = (a1 - a0) / np.linalg.norm(a1 - a0)
    lat = np.cross(d, (0, 0, 1.0))
    lat /= np.linalg.norm(lat)
    up = np.cross(lat, d)
    for s in (-1, 1):
        ferme(o, pl, a0 + lat * s * 38, a1 + lat * s * 38, 12, 24, 860 + s, "fer", tuple(lat), 26)
        o.append(madrier(a0 + lat * s * 26 + up * 16, a1 + lat * s * 26 + up * 16, 6, 7, 862 + s, "laiton", tuple(lat), usure=.2))
    n = 19
    for i in range(n):
        p = a0 + (a1 - a0) * (i + .5) / n
        o.append(madrier(p - lat * 40 + up * 8, p + lat * 40 + up * 8, 13, 9, 865 + i, "wood", tuple(d), usure=1.0))
    for q in (.36, .70):                                     # chevalets
        p = a0 + (a1 - a0) * q
        for s in (-1, 1):
            ferme(o, pl, (p[0] + lat[0] * s * 74, p[1] + lat[1] * s * 74, 18), p + lat * s * 38 - (0, 0, 10), 14, 14, 885 + s, "fer")
        for z in (.35, .72):
            zz = 18 + (p[2] - 28) * z
            e = 74 - 36 * z
            o.append(madrier((p[0] - lat[0] * e, p[1] - lat[1] * e, zz), (p[0] + lat[0] * e, p[1] + lat[1] * e, zz), 9, 9, 890, "fer", usure=.3))
    L = [place(taille(66, 62, 44, 895, M["rust"], 8, 3, .4), (0, 0, 8)), place(taille(56, 52, 12, 896, M["noirci"], 6, 2, 0), (0, 0, 46))]
    for i in range(12):
        s = g.uniform(14, 26)
        L.append(place(caillou(s, s, s, 897 + i, "noirci", 10, 2), (g.uniform(-20, 20), g.uniform(-18, 18), 56 + g.uniform(0, 8))))
    for sx in (-1, 1):
        for sy in (-1, 1):
            L.append(aligne(lathe([(.01, -4), (13, -4), (14, 0), (13, 4), (.01, 4)], 14, M["fer"]), (sx * 20, sy * 32, 8), (sx * 20, sy * 33, 8)))
    p = a0 + (a1 - a0) * .45 + up * 26
    R_ = np.stack([d, lat, up], 1)
    for q in L:
        setV(q, getV(q) @ R_.T + p)
    o += L
    # Coulee de fonte : rigole de pierre, flot qui luit, poche
    for s in (-1, 1):
        for i in range(3):
            bl(o, 76, 28, 40, 910 + i + s * 5, ("mid", "sd")[i % 2], (206 + i * 78, cy + s * 34, 12), (0, 0, g.normal() * 2), n=7)
    o.append(place(taille(270, 46, 16, 920, M["fusion"], 9, 3, 0), (270, cy, 22)))
    L = [lathe([(.01, 0), (44, 0), (56, 14), (62, 66), (70, 72), (70, 80), (56, 80), (54, 60), (.01, 58)], 20, M["noirci"], smooth=False), place(lathe([(.01, 0), (54, 0), (.01, 4)], 20, M["fusion"]), (0, 0, 66))]
    L += [lathe([(60, 34), (66, 34), (66, 46), (60, 46)], 20, M["laiton"], cap=False, smooth=False)]
    o += pose(L, (394, cy - 92, 22))
    for i in range(6):                                       # lingots
        o.append(place(taille(58, 24, 16, 930 + i, M["fusion" if i in (1, 4) else "noirci"], 6, 4, .4), (366 + (i % 2) * 10, cy + 92 + (i % 3) * 28, 24 + (i // 3) * 16), (0, 0, g.normal() * 5)))
    # Poste de chauffe : maisonnette de brique, toit de tole, grande roue dentee
    X, Y, H_ = 214, 250, 196
    L = []
    for k, W in enumerate((Y, X, Y, X)):
        f = []
        T = [(W * .5 - 60, W * .5 + 60, 66, 156)] if k in (0, 3) else []
        briques(f, W, H_, 940 + k, T, None, 0, 40, 15, 13)
        for y0, y1, z0, z1 in T:
            verriere(f, (y0 + y1) / 2, z0, y1 - y0, z1 - z0, 945 + k, 5, 3)
            f.append(place(taille(22, y1 - y0 + 34, 14, 948 + k, M["mid"], 7, 3, .6), (0, (y0 + y1) / 2, z0 - 14)))
            f.append(place(taille(22, y1 - y0 + 34, 16, 949 + k, M["mid"], 7, 3, .6), (0, (y0 + y1) / 2, z1)))
        for y in (6, W - 6):
            f.append(place(taille(22, 24, H_, 950 + k, M["mid"], 8, 3, 1), (2, y, 0)))
        L += cote([q for q in f if q], k, (-X / 2, X / 2, -Y / 2, Y / 2, 0))
    L.append(place(taille(X - 34, Y - 34, H_ - 4, 955, M["void"], 4, 2, 0), (0, 0, 0)))
    fr = lambda s, t: ((X / 2 + 20) * (1 - 2 * t), (s - .5) * (Y + 40), H_ + 4 + 46 * math.sin(math.pi * t) ** .8)
    nappe(L, fr, 8, 9, 956, "rust", 3.4, None, 1.12, "rect", .01, False, 2, .03, .008)
    sousface(L, fr, 6, 8, 957, "noirci", 5, None, 3)
    for s in (0, .5, 1):
        chevrons(L, fr, [s], 958, "fer", 9, 9, -4, n=12)
    o += pose(L, (300, -316, 22))
    q = engrenage(92, 20, 26, 960, "laiton", 6, .10, .24, .20)
    for p in q:
        aligne(p, (148, -188, 134), (148, -187, 134))
    o += q
    q = engrenage(46, 16, 13, 961, "fer", 4, .16, .3, .24)
    for p in q:
        aligne(p, (278, -186, 176 - 4), (278, -185, 172))
    o += q
    o.append(madrier((148, -210, 24), (148, -210, 150), 26, 22, 965, "poutre"))
    # Tas de charbon et de minerai
    for i in range(46):
        a, r = g.uniform(0, TAU), 84 * math.sqrt(g.random())
        s = g.uniform(18, 40)
        o.append(place(caillou(s * 1.2, s, s, 970 + i, "noirci" if i % 4 else "rust", 12, 2), (118 + math.cos(a) * r * .9, 384 + math.sin(a) * r * .75, 18 + (84 - r) * .62), tuple(g.uniform(-60, 60, 3))))
    livre(o, "HautFourneau", (960, 960, 980), 22000, 2048, pl, dist=2650, cible=(0, 0, 420), touche=4.2)


def halle(v):
    """Halles de Cindrefer : 700 x 900 x 430. 0 : quatre redents vitres tournes vers +X, portail a engrenages. 1 : grand comble de cuivre a lanterneau, cheminees jumelles."""
    debut()
    g = rng(1000 + v)
    o, pl = [], []
    X0, X1, Y0, Y1 = -330, 326, -434, 434
    LY, LX = Y1 - Y0, X1 - X0
    H_ = 238 if v == 0 else 222
    por = (LY / 2 - 92, LY / 2 + 92, -40, 176)
    for k, W in enumerate((LY, LX, LY, LX)):
        f = []
        nb = 5 if k % 2 == 0 else 4
        T, pas = [], W / nb
        for i in range(nb):
            c = (i + .5) * pas
            if k == 0 and i == 2:
                T.append(por)
            else:
                T.append((c - 48, c + 48, 74, 184))
        briques(f, W, H_, 1010 + k * 9 + v * 60, T, None, 22, 42, 16, 14)
        rangee(f, 5, 0, W, -40, 66, 46, 92, 1015 + k + v * 60, ("sd", "mid", "sd"), 1.1, 5, 1.2, (4, 5) if k == 0 else ())
        for i, (a, b, c, d) in enumerate(T):
            if d == 176:
                continue
            verriere(f, (a + b) / 2, c, b - a, d - c, 1020 + k * 9 + i + v * 60, 4, 4, casse=.16)
            f.append(place(taille(24, b - a + 30, 13, 1030 + i, M["mid"], 6, 3, .8), (0, (a + b) / 2, c - 13)))
            f.append(place(taille(20, b - a + 30, 17, 1040 + i, M["st"], 6, 3, .8), (0, (a + b) / 2, d)))
        for i in range(nb + 1):
            y = min(W - 14, max(14, i * pas))
            if k == 0 and i in (2, 3):
                y = por[0] - 20 if i == 2 else por[1] + 20
            f.append(place(bloc(34, 32, H_ + 16, 1050 + i + k * 9 + v * 60, "brique" if False else "mid", 8, 4, 1.4), (8, y, -4)))
        f.append(place(taille(36, W + 10, 16, 1060 + k, M["st"], 12, 4, 1), (4, W / 2, H_ - 4)))
        o += cote([q for q in f if q], k, (X0, X1, Y0, Y1, 0))
    o.append(place(taille(LX - 40, LY - 40, H_, 1070, M["noirci"], 6, 2, 0), (-2, 0, 0)))
    # Portail : vantaux de fer, linteau, grande roue dentee
    for s in (-1, 1):
        for i in range(4):
            o.append(madrier((X1 - 6, s * (12 + i * 23), -6), (X1 - 6, s * (12 + i * 23), 172), 8, 22, 1080 + i + s * 5, "rust" if (i + s) % 3 else "fer", usure=.5))
        for z in (28, 90, 150):
            ferme(o, pl, (X1, s * 6, z), (X1, s * 88, z), 7, 12, 1090 + int(z), "fer", (1, 0, 0), 14)
        ferme(o, pl, (X1 + 1, s * 8, 32), (X1 + 1, s * 84, 146), 6, 11, 1095, "fer", (1, 0, 0), 14)
    bl(o, 44, 250, 36, 1096, "st", (X1 + 2, 0, 174), n=11, b=6)
    q = face_x(engrenage(70, 14, 22, 1097, "laiton", 6, .12, .26, .22), X1 + 30, 0, H_ + 10)
    o += q
    o.append(face_x([place(lathe([(.01, 0), (15, 0), (.01, 6)], 14, M["lampe"]), (0, 0, 14))], X1 + 30, 0, H_ + 10)[0])
    bl(o, 36, 160, 60, 1098, "mid", (X1 + 2, 0, H_ - 6), n=9, b=6)
    if v == 0:
        n = 4
        pas = (LX + 10) / n
        for i in range(n):                                   # redents : verriere droite vers +X, tole en pente vers -X
            x1 = X1 + 4 - i * pas
            x0 = x1 - pas
            zb, zt = H_ + 10, H_ + 146
            f = []
            nb = 7
            for j in range(nb):
                w = (LY - 20) / nb
                verriere(f, 10 + (j + .5) * w, 14, w - 14, zt - zb - 34, 1100 + i * 9 + j, 4, 3, casse=.14)
                f.append(madrier((0, 10 + j * w, 0), (0, 10 + j * w, zt - zb - 4), 16, 13, 1130 + j, "fer", usure=.3))
            f.append(madrier((0, LY - 10, 0), (0, LY - 10, zt - zb - 4), 16, 13, 1138, "fer", usure=.3))
            f.append(place(taille(4, LY - 16, zt - zb - 8, 1139, M["void"], 4, 1, 0), (-16, LY / 2, 0)))
            o += pose(f, (x1 - 14, Y0, zb))
            ferme(o, pl, (x1 - 12, Y0 - 6, zb + 4), (x1 - 12, Y1 + 6, zb + 4), 20, 16, 1140 + i, "fer", (1, 0, 0), 30)
            ferme(o, pl, (x1 - 12, Y0 - 12, zt - 8), (x1 - 12, Y1 + 12, zt - 8), 26, 18, 1145 + i, "fer", (1, 0, 0), 30)
            fr = lambda s, t, x0=x0, x1=x1: (x0 - 6 + (x1 - x0) * t, (s - .5) * (LY + 26), zb + 6 + (zt - zb - 4) * t) if True else None
            tr = (lambda s, t: (s - .24) ** 2 * 30 + (t - .5) ** 2 * 3 < .16) if i == 1 else None
            fr2 = lambda s, t, fr=fr: fr(1 - s, t)
            nappe(o, fr2, 20, 4, 1150 + i * 3, "vert" if i % 2 == 0 else "rust", 3.4, tr, 1.12, "rect", .01, False, 3, .02, .008)
            sousface(o, fr2, 16, 5, 1152 + i * 3, "noirci", 5, tr, 3)
            chevrons(o, fr2, np.linspace(.02, .98, 9), 1160 + i * 12, "fer", 7, 9, -4, n=6)
            for s in (-1, 1):                                # joues
                q = mesh("joue", [(x0 - 4, s * (LY / 2 - 2), zb - 10), (x1 - 14, s * (LY / 2 - 2), zb - 10), (x1 - 14, s * (LY / 2 - 2), zt - 10), (x0 - 4, s * (LY / 2 - 14), zb - 10), (x1 - 14, s * (LY / 2 - 14), zb - 10), (x1 - 14, s * (LY / 2 - 14), zt - 10)], [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], M["rust"], False)
                o.append(teinte(q, .4))
        for i, (x, y, h) in enumerate(((-92, 250, 424), (-250, -300, 418), (74, -196, 400))):
            conduit(o, [(x, y, H_ + 20), (x, y, h - 40), (x, y, h - 14)], 17, 1200 + i, "cuivre", (.5, .92), 14)
            o.append(place(lathe([(16, 0), (30, 6), (4, 24), (.01, 24)], 14, M["vert"]), (x, y, h - 14)))
    else:
        zt = 372
        a = LX / 2 + 24
        prof_ = lambda u: H_ + 8 + (zt - H_) * (1 - abs(u) ** 1.9)      # comble cintre
        for s in (1, -1):
            f = lambda S, t, s=s: (s * a * (1 - t) - 2, s * (S - .5) * (LY + 34), prof_(1 - t))
            tr = (lambda S, t: (S - .76) ** 2 * 26 + (t - .42) ** 2 * 5 < .13) if s > 0 else None
            nappe(o, f, 22, 8, 1210 + s, "vert", 3.4, tr, 1.10, "rect", .01, False, 3, .02, .008)
            nappe(o, f, 22, 8, 1213 + s, "cuivre", 3.4, lambda S, t, s=s: math.sin(S * 91 + s) * math.sin(t * 37 + s * 2) < .72 or (tr and tr(S, t)), 1.10, "rect", .01, False, 3.6, .02, .008)
            sousface(o, f, 18, 9, 1215 + s, "noirci", 5, tr, 3)
            chevrons(o, f, np.linspace(.015, .985, 10), 1220 + s * 20, "fer", 10, 11, -5, n=14)
            o.append(madrier((s * a, Y0 - 16, H_ + 6), (s * a, Y1 + 16, H_ + 6), 15, 13, 1240 + s, "cuivre", usure=.3))
            for s2 in (-1, 1):                               # pignons
                pass
        for s in (-1, 1):
            u = np.linspace(-1, 1, 17)
            y = s * (LY / 2 - 6)
            V = [(q * (a - 20), y, prof_(q) - 8) for q in u] + [(q * (a - 20), y, H_ - 6) for q in u] + [(q * (a - 20), y - s * 14, prof_(q) - 8) for q in u] + [(q * (a - 20), y - s * 14, H_ - 6) for q in u]
            F = [(i, i + 1, 17 + i + 1, 17 + i) for i in range(16)] + [(34 + i, 34 + i + 1, 51 + i + 1, 51 + i) for i in range(16)] + [(i, i + 1, 34 + i + 1, 34 + i) for i in range(16)]
            o.append(teinte(mesh("pignon", V, F, M["brique"], False), .5))
            L = []
            verriere(L, 0, 0, 230, 92, 1250 + s, 8, 3, casse=.12)
            o += pose(L, (0, y + s * 6, H_ + 14), (0, 0, 90 * s))
        # Lanterneau vitre
        for s in (1, -1):
            f = []
            for j in range(6):
                w = 620 / 6
                verriere(f, (j + .5) * w, 0, w - 12, 36, 1260 + j + s * 7, 4, 1, casse=.1)
            for j in range(7):
                f.append(madrier((0, j * 620 / 6, -8), (0, j * 620 / 6, 42), 12, 11, 1270 + j, "fer", usure=.3))
            o += pose(f, (s * 60, -s * 310, zt - 8), (0, 0, 0 if s > 0 else 180))
            f2 = lambda S, t, s=s: (s * 84 * (1 - t), s * (S - .5) * 662, zt + 32 + 24 * t)
            nappe(o, f2, 18, 2, 1280 + s, "vert", 3.4, None, 1.1, "rect", .01, False, 2, .02, .008)
            sousface(o, f2, 12, 3, 1282 + s, "noirci", 5, None, 3)
            chevrons(o, f2, np.linspace(.02, .98, 7), 1284 + s * 9, "fer", 8, 8, -4, n=5)
        o.append(place(taille(108, 612, 62, 1290, M["noirci"], 5, 2, 0), (0, 0, zt - 22)))
        o.append(madrier((0, -334, zt + 57), (0, 334, zt + 57), 15, 10, 1291, "laiton", usure=.3))
        for i, (x, y) in enumerate(((-226, 352), (-226, 270))):
            L = []
            pc = profil([(200, 33), (300, 30), (400, 27), (416, 29)])
            rond(L, pc, 200, 418, 1300 + i * 5, "brique", 16, 32, 11, None, (lambda b, z: z > 366 + 10 * math.sin(b * 3), "suie"), jeu=.04)
            L.append(lathe([(22, 408), (39, 414), (39, 424), (32, 430), (20, 430), (20, 410)], 12, M["mid"], cap=False, smooth=False))
            L.append(place(lathe([(.01, 0), (21, 0), (.01, 3)], 12, M["fusion"]), (0, 0, 416)))
            o += pose(L, (x, y, 0))
    # Dehors : conduite le long du mur, caisses, charbon
    conduit(o, [(X1 + 14, -408, 20), (X1 + 14, -404, 54), (X1 + 14, -340, 62), (X1 + 14, -160, 62), (X1 + 14, -128, 30), (X1 + 14, -126, -20)], 11, 1320, "cuivre", (.24, .5, .76), 40)
    for i, (y, s) in enumerate(((190, 46), (236, 38), (206, 30), (384, 42))):
        o.append(place(taille(s * .9, s, s * .86, 1330 + i, M["wood"], 7, 2, .4), (X1 + 2 + s * .1, y, -4 + (40 if i == 2 else 0)), (0, 0, g.normal() * 9)))
    livre(o, "Halle%d" % v, (700, 900, 430), 15000, 2048, pl, dist=1780, cible=(0, 0, 130), touche=3.8)


# ================================================================== Canopees d'Ilune : les arbres geants
def goutte(o, p, r, seed, mat="seve", L=None, fil="root"):
    """Lanterne de seve : goutte d'ambre dans une resille de bois, pendue en p (point d'accroche)."""
    g = rng(seed)
    p = np.asarray(p, float)
    L = L or r * 2.2
    c = p - (0, 0, L + r * 1.5)
    o.append(tube([p, p - (g.normal() * 2, g.normal() * 2, L * .5), c + (0, 0, r * 1.6)], [r * .13] * 3, 5, M[fil]))
    o.append(teinte(place(lathe([(.01, r * 1.6), (r * .22, r * 1.35), (r * .60, r * .75), (r * .96, r * .05), (r * .86, -r * .55), (r * .45, -r * .95), (.01, -r * 1.08)], 12, M[mat]), c), g.uniform(.3, .9)))
    for k in range(4):
        a = TAU * k / 4 + g.uniform(0, 1)
        o.append(tube([c + polaire(q * r * 1.06, a + i * .22, z * r) for i, (q, z) in enumerate(((.16, 1.66), (.62, .84), (1.0, .06), (.88, -.62), (.40, -1.08), (.06, -1.24)))], np.array([.16, .13, .12, .12, .13, .09]) * r, 5, M[fil]))
    o.append(place(lathe([(.01, 0), (r * .42, 0), (r * .30, r * .34), (.01, r * .42)], 8, M[fil], smooth=False), c + (0, 0, r * 1.42)))


def houppe(o, pl, c, R, seed, mat="ilune", S=30.0, plat=.62, dens=1.0, lobes=5):
    """Grosse masse de feuillage faite de lobes, dessous creux et sombre."""
    g = rng(seed)
    c = np.asarray(c, float)
    for i in range(lobes):
        a = i * 2.399 + g.uniform(0, .6)
        k = 0 if i == 0 else R * g.uniform(.42, .62)
        r = R * (.74 if i == 0 else g.uniform(.40, .60))
        q = ico(4, M[mat], "houppe")
        P = getV(q)
        f = fbm(P * 2.2 + seed * 1.3 + i * 3.1, 4, seed + i, ridged=True)
        P = P * (.76 + .40 * f)[:, None] * (r, r, r * plat * g.uniform(.9, 1.2))
        P[:, 2] = np.where(P[:, 2] < 0, P[:, 2] * .55, P[:, 2])
        setV(q, P + c + polaire(k, a, g.uniform(-.14, .22) * R))
        set_col(q, "tint", np.clip(.02 + .46 * f + .20 * (P[:, 2] / r), 0, 1).astype(np.float32))
        o.append(q)
        P, Nn = getV(q), getN(q)
        n = int(min(len(P), 4 * math.pi * r * r / (S * S) * 1.7 * dens))
        k = g.choice(len(P), n, replace=False)
        k = k[Nn[k][:, 2] > -.30]
        pl.append(feuillage(P[k] + Nn[k] * 2.5, Nn[k] + g.normal(0, .34, (len(k), 3)) + (0, 0, .25), g.normal(0, 1, (len(k), 3)) + Nn[k] * .5 + (0, 0, -.7), S * g.uniform(.65, 1.25, len(k)), seed + 30 + i, mat))


def plancher(o, r0, r1, z, a0, a1, seed, mat="wood", w=20.0, ep=7.0, manque=.02):
    """Plancher annulaire de planches rayonnantes, avec solives."""
    g = rng(seed)
    n = max(3, int((a1 - a0) * r1 / w))
    for i in range(n):
        a = a0 + (a1 - a0) * (i + .5) / n
        if g.random() < manque:
            continue
        rr = r1 + g.uniform(-9, 7)
        ww = (a1 - a0) / n
        t = np.array((-math.sin(a), math.cos(a), 0))
        P = [polaire(r0, a, z) - t * ww * r0 * .48, polaire(r0, a, z) + t * ww * r0 * .48, polaire(rr, a, z) + t * ww * rr * .48, polaire(rr, a, z) - t * ww * rr * .48]
        dz = g.normal() * 1.0
        q = coin(o, [p + (0, 0, e + dz) for p in P for e in (0, -ep)], mat, g.uniform(.1, .95))
        apply_mod(q, "BEVEL", width=1.1, segments=1, limit_method="ANGLE")
    for k in range(int((a1 - a0) * r1 / 95) + 1):
        a = a0 + (a1 - a0) * (k + .5) / (int((a1 - a0) * r1 / 95) + 1)
        o.append(madrier(polaire(r0 - 20, a, z - 14), polaire(r1 + 14, a, z - 13), 15, 14, seed + 100 + k, "poutre", (0, 0, 1), usure=1.0))


def rambarde(o, r, z, a0, a1, seed, h=52.0, pas=.24):
    n = max(2, int(round((a1 - a0) / pas)))
    A = np.linspace(a0, a1, n + 1)
    for i, a in enumerate(A):
        o.append(madrier(polaire(r, a, z - 12), polaire(r + rng(seed + i).normal() * 3, a, z + h + 6), 10, 10, seed + i, "poutre", (0, 0, 1), usure=1.2))
    for zz, rr in ((h - 4, 4.6), (h * .5, 3.2)):
        P = [polaire(r + 1, a, z + zz - (4 if j % 2 else 0)) for j, a in enumerate(np.linspace(a0, a1, n * 2 + 1))]
        o.append(tube(np.array(P), [rr] * len(P), 6, M["root"]))


def arbregeant(v):
    """Arbre geant d'Ilune : pied de 480, 1150 de haut, couronne de 900. 0 : fut droit, plate-forme et escalier en vis. 1 : fut double et creux, porte eclairee, deux nids, pont coupe."""
    debut()
    g = rng(1400 + v)
    o, pl = [], []
    # Fut
    if v == 0:
        S = echine([(0, 0, -50), (0, 0, 60), (12, -10, 300), (-8, 10, 560), (10, 4, 820), (0, 0, 930)], 90)
        u = np.linspace(0, 1, 90)
        T = [tronc(S, 142 * (1 - .46 * u) * (1 + .30 * np.exp(-u * 13)), .5, 1401, M["ecorce"])]
        rf = lambda z: 142 * (1 - .46 * np.clip((z + 50) / 980, 0, 1))
        axe = lambda z: np.array([np.interp(z, S[:, 2], S[:, k]) for k in range(2)] + [z])
    else:
        S = echine([(-30, -46, -50), (-34, -50, 60), (-64, -36, 280), (-30, 34, 520), (26, 30, 760), (40, 10, 930)], 90)
        S2 = echine([(40, 58, -50), (46, 62, 60), (62, 24, 280), (28, -52, 520), (-34, -34, 740), (-80, -20, 900)], 90)
        u = np.linspace(0, 1, 90)
        T = [tronc(S, 104 * (1 - .42 * u) * (1 + .30 * np.exp(-u * 13)), .5, 1411, M["ecorce"]), tronc(S2, 96 * (1 - .46 * u) * (1 + .30 * np.exp(-u * 13)), .5, 1412, M["ecorce"])]
        rf = lambda z: 150 * (1 - .40 * np.clip((z + 50) / 980, 0, 1))
        axe = lambda z: np.array([(np.interp(z, S[:, 2], S[:, k]) + np.interp(z, S2[:, 2], S2[:, k])) / 2 for k in range(2)] + [z])
    o += T
    # Racines en contreforts, dans un cercle de 480
    for i in range(10):
        a = TAU * i / 10 + g.normal() * .12
        if v and abs((a + math.pi) % TAU - math.pi) < .34:
            continue
        L = g.uniform(206, 232)
        b = g.normal() * .28
        h = g.uniform(120, 200)
        P = [polaire(96, a, h), polaire(138, a + b * .2, h * .46), polaire(182, a + b * .6, 30), polaire(L, a + b, -6), polaire(L + 4, a + b * 1.3, -60)]
        o.append(racine(echine(P, 40), np.linspace(46, 13, 40) * g.uniform(.85, 1.15), 1420 + i, "ecorce", .004, 1.5))
    for i in range(7):                                       # lianes qui enserrent le fut
        a0 = g.uniform(0, TAU)
        z = np.linspace(g.uniform(20, 160), g.uniform(420, 880), 30)
        P = np.array([axe(q) + polaire(rf(q) * 1.02 + 3, a0 + (q - z[0]) * .0052 * (1 if i % 2 else -1), 0) for q in z])
        o.append(racine(P, np.linspace(13, 6, 30), 1440 + i, "root", .004, 1.8))
    # Branches maitresses
    bouts = []
    nb = 7
    for i in range(nb):
        a = TAU * i / nb + g.normal() * .15 + v * .4
        zb = g.uniform(700, 880)
        c = axe(zb)
        L = g.uniform(250, 330)
        P = [c + polaire(20, a, -30), c + polaire(L * .36, a, 40), c + polaire(L * .72, a + .14, g.uniform(60, 100)), c + polaire(L, a + .10, g.uniform(110, 160))]
        q = echine(P, 34)
        o.append(racine(q, np.linspace(48, 15, 34) * (1.1 if i % 2 else .9), 1450 + i, "ecorce", .004, 1.6))
        bouts.append((q[-1], q[20], a))
    # Couronne : masses separees, trouee vers +X pour voir la plate-forme
    for i, (e, m, a) in enumerate(bouts):
        r = min(146, 452 - math.hypot(e[0], e[1]) * 1.06 + 42)
        dev = abs((a + math.pi) % TAU - math.pi)
        z = float(np.clip(e[2] + 34, 890, 1034))
        houppe(o, pl, (e[0] * 1.06, e[1] * 1.06, z), r * (.80 if dev < .8 else 1.0), 1460 + i * 7, S=40)
    houppe(o, pl, axe(930) + (-20, 0, 116), 176, 1530, S=42, plat=.52, lobes=6)
    # Plate-formes
    if v == 0:
        zp = 420
        plancher(o, rf(zp) - 16, 300, zp, -2.35, 2.20, 1540, "wood", 24)
        rambarde(o, 292, zp, -2.30, -.30, 1560)
        rambarde(o, 292, zp, .36, 2.14, 1580)
        for i in range(9):                                   # jambes de force
            a = -2.2 + i * 4.3 / 8
            o.append(madrier(axe(zp - 130) + polaire(rf(zp) - 12, a, 0), polaire(268, a, zp - 16), 19, 19, 1600 + i, "poutre", (0, 0, 1), usure=1.0))
        # Cabane contre le tronc : murs tresses, toit d'ecorce
        c = polaire(212, 1.35, zp)
        L = []
        for k in range(12):
            a = TAU * k / 12
            if k in (9,):
                continue
            L.append(madrier(polaire(62, a, -4), polaire(56, a, 92), 27, 7, 1620 + k, "wood", (-math.sin(a), math.cos(a), 0), usure=1.2))
        L.append(place(lathe([(.01, 0), (52, 0), (48, 86), (.01, 88)], 14, M["seve"]), (0, 0, 2)))
        f = lambda s, t: polaire(92 * (1 - t) ** .8 + 3, s * TAU, 78 + 92 * t ** 1.2)
        nappe(L, f, 13, 6, 1640, "ecorce", 6, None, 1.6, "ardoise", .08, True, 3, .10, .04)
        L.append(teinte(lathe([(86, 78), (56, 104), (26, 138), (.01, 168)], 20, M["poutre"], cap=False), .3))
        o += pose(L, c)
        # Escalier en vis depuis le sol
        n = 34
        for i in range(n):
            a = -.35 - i * .158
            z = 14 + (zp - 16) * i / n
            r = rf(z) - 14
            c = axe(z)
            t = np.array((-math.sin(a), math.cos(a), 0))
            q = coin(o, [c + polaire(rr, a, e) + t * w * sg for rr, w in ((r, 13), (r + 84, 17)) for sg in (-1, 1) for e in (0, -10)], "wood", g.uniform(.1, .9))
            apply_mod(q, "BEVEL", width=1.6, segments=1, limit_method="ANGLE")
            if i % 3 == 0:
                o.append(madrier(c + polaire(r + 80, a, -8), c + polaire(r + 82, a, 50), 8, 8, 1660 + i, "poutre", (0, 0, 1), usure=1.0))
        P = [axe(14 + (zp - 16) * i / n) + polaire(rf(14 + (zp - 16) * i / n) + 68, -.35 - i * .158, 46) for i in range(n)]
        o.append(tube(np.array(P), [3.6] * n, 6, M["root"]))
        L_ = [(278, -.30, zp + 58), (278, .36, zp + 58)]
        for r, a, z in L_:                                   # portique a lanternes sur le devant
            o.append(madrier(polaire(r, a, zp - 10), polaire(r, a, zp + 150), 15, 15, 1700 + int(a * 10), "poutre", (0, 0, 1), usure=1.0))
        o.append(madrier(polaire(278, -.40, zp + 146), polaire(278, .46, zp + 150), 15, 16, 1703, "poutre", (0, 0, 1), arc=16, usure=1.0))
        for k, a in enumerate((-.16, .05, .24)):
            goutte(o, polaire(278, a, zp + 156), 17 + 5 * (k == 1), 1705 + k, L=24)
        for i, a in enumerate((-2.1, -1.5, -.95, .85, 1.5, 2.05)):
            goutte(o, polaire(300, a, zp - 14), 17 + 3 * (i % 3), 1710 + i, L=24 + 9 * (i % 2))
    else:
        for k, (zp, a0, a1, R) in enumerate(((318, -.95, 1.05, 312), (560, 1.55, 4.1, 280))):
            plancher(o, rf(zp) * .72, R, zp, a0, a1, 1540 + k * 40, "wood", 24)
            rambarde(o, R - 8, zp, a0 + .05, a1 - .05, 1560 + k * 30)
            for i in range(5):
                a = a0 + (a1 - a0) * (i + .5) / 5
                o.append(madrier(axe(zp - 130) + polaire(rf(zp) * .74, a, 0), polaire(R - 32, a, zp - 16), 19, 19, 1600 + i + k * 8, "poutre", (0, 0, 1), usure=1.0))
            for i in range(4):
                goutte(o, polaire(R + 4, a0 + (a1 - a0) * (i + .5) / 4, zp - 14), 17 + 3 * (i % 3), 1710 + i + k * 5, L=22 + 10 * (i % 2))
        # Pont de corde coupe, qui pend
        for i in range(9):
            z = 312 - i * 26
            x = 312 + 10 * math.sin(i * .5) + i * 1.4
            o.append(madrier((x, 20, z), (x, 96, z + g.normal() * 5), 20, 6, 1730 + i, "wood", (0, 0, 1), usure=1.4))
        for y in (22, 94):
            o.append(tube([(306, y, 316), (318, y, 250), (318, y, 170), (322, y, 92)], [3.4] * 4, 6, M["toile"]))
        # Porte dans le creux
        L = []
        V = [(y, z) for y, z in ((-44, -8), (-50, 60), (-36, 124), (0, 158), (34, 126), (48, 62), (44, -8))]
        P = echine([(0, y, z) for y, z in V], 30)
        L.append(racine(P + (12, 0, 0), np.full(30, 17.0), 1740, "ecorce", .004, 1.5))
        L.append(mesh("creux", [(-26, y * .9, z) for _, y, z in P], [tuple(range(30))], M["seve"], False))
        L.append(place(taille(60, 86, 14, 1741, M["wood"], 6, 2, .4), (24, 0, -6)))
        for k in range(3):
            L.append(place(taille(34, 100 + k * 16, 16, 1742 + k, M["mid"], 6, 3, .8), (62 + k * 26, 0, -10 - k * 9)))
        o += pose(L, (138, 6, 12), (0, -6, 0))
        o.append(place(caillou(150, 170, 220, 1746, "ecorce", 8, 4, .03), (62, 8, 96)))
        goutte(o, (196, -58, 196), 19, 1748, L=16)
        o.append(tube([(128, -46, 200), (170, -54, 212), (198, -58, 196)], [8, 6, 4], 7, M["root"]))
    # Fentes d'ou suinte la seve, champignons-etageres
    pe = Peau(T)
    for i in range(7):
        a, z0 = g.uniform(-1.4, 1.4), g.uniform(90, 640)
        P = []
        for q in np.linspace(0, 1, 9):
            p, n = pe.pres(axe(z0 + q * 88) + polaire(rf(z0) + 30, a + .05 * math.sin(q * 6 + i), 0))
            if not P or np.linalg.norm(p + n - P[-1]) > 2:
                P.append(p + n * 1.0)
        if len(P) > 3:
            o.append(tube(np.array(P), 6.5 * np.sin(np.linspace(.15, math.pi - .1, len(P))), 6, M["seve"]))
    for i in range(18):
        a, z = g.uniform(-2.2, 2.2), g.uniform(50, 700)
        p, n = pe.pres(axe(z) + polaire(rf(z) + 40, a, 0))
        r = g.uniform(16, 34)
        q = lathe([(.01, -r * .30), (r * .7, -r * .12), (r, 0), (r * .8, r * .14), (.01, r * .22)], 14, M["clair" if i % 3 else "ilune"])
        o.append(place(q, p + n * r * .25))
    for i in range(16):                                      # mousses et fougeres au pied
        a = g.uniform(0, TAU)
        r = g.uniform(168, 214)
        if v == 0 or abs((a + math.pi) % TAU - math.pi) > .5:
            buisson(o, pl, polaire(r, a, 4), g.uniform(18, 30), 1760 + i, "ilune", S=20)
    for i in range(6):
        a = g.uniform(-2.6, 2.6)
        rampant(o, pl, pe, axe(620) + polaire(rf(600), a, 0), (0, .2, -1), 420, 1790 + i, 24, .8, 5, "ilune", "root", .2, .2)
    livre(o, "ArbreGeant%d" % v, (900, 900, 1150), 21000, 2048, pl, dist=2650, cible=(0, 0, 560), touche=4.4, maille=4.2, feuille=30.0)


# ================================================================== Les Marches : train fantome, grange
def voie(o, L=740.0, seed=1):
    """Voie : ballast, traverses, rails, longue de L le long de Y ; dessus des rails a z = 22."""
    g = rng(seed)
    q = place(grid_box(30), (0, 0, 0), s=(1, 1, 1))
    P = getV(q)
    z = np.where(P[:, 2] > 0, 7 - 24 * np.clip((np.abs(P[:, 0]) - .36) / .14, 0, 1) ** 1.3, -42)
    P = np.stack([P[:, 0] * 246, P[:, 1] * L, z], 1)
    P[:, 2] += (fbm(P / 19, 4, seed) * 6) * (z > -40)
    setV(q, P)
    q.data.materials.append(M["sd"])
    o.append(teinte(q, .5))
    n = int(round(L / 61.7))
    for i in range(n):
        y = -L / 2 + (i + .5) * L / n
        o.append(madrier((-104, y + g.normal() * 1.5, 7), (104, y + g.normal() * 2, 7 + g.normal()), 27, 15, seed * 40 + i, "wood", (0, 1, 0), (0, .2 * (g.random() < .3)), usure=1.5))
    for s in (-1, 1):
        for (a, b, c, d) in ((s * 64, 11, 6, 16), (s * 64, 5, 14, 19.2), (s * 64, 19, 3, 14)):
            pass
        o.append(madrier((s * 64, -L / 2, 15), (s * 64, L / 2, 15), 15, 4, seed + 60 + s, "rust", usure=.2))
        o.append(madrier((s * 64, -L / 2, 18), (s * 64, L / 2, 18), 5, 9, seed + 62 + s, "rust", usure=.2))
        o.append(madrier((s * 64, -L / 2, 21), (s * 64, L / 2, 21), 9.5, 5, seed + 64 + s, "fer", usure=.2))


def roue_train(o, x, y, R, s, seed, rayons=9, mat="noirci"):
    """Roue de fer a rayons, axe X, posee sur le rail (dessus a z = 23)."""
    z = 23 + R
    L = [lathe([(R - 9, -6), (R + 3, -6), (R + 3, -3), (R, -2), (R, 7), (R - 9, 7)], 30, M[mat], cap=False, smooth=False), lathe([(.01, -7), (R * .24, -7), (R * .24, 9), (R * .15, 12), (.01, 12)], 14, M["laiton"], smooth=False)]
    L.append(lathe([(R - 9.4, 7), (R - 9.4, -6)], 30, M[mat], cap=False))
    for i in range(rayons):
        a = TAU * i / rayons
        L.append(madrier(polaire(R * .2, a), polaire(R - 7, a), 7, 5, seed + i, mat, (0, 0, 1), usure=.2))
    a = seed % 7
    L.append(enveloppe([polaire(R - 9, a + q, z_) for q in (-.6, -.2, .2, .6) for z_ in (-4, 5)] + [polaire(R * .55, a + q, z_) for q in (-.5, .5) for z_ in (-4, 5)], mat))
    L[-1].name = "contrepoids"
    for q in L:
        if "tint" not in q.data.color_attributes:
            teinte(q, .5)
        P = getV(q)
        setV(q, np.stack([x + s * P[:, 2], y + P[:, 0], z + P[:, 1]], 1))
    o += L


def loco():
    """Locomotive fantome des Marches : 250 x 740 x 380 avec sa voie, avant vers -Y (Blender), donc +Y dans le jeu. Feu follet dans le foyer, la lampe et la cheminee."""
    debut()
    g = rng(1900)
    o, pl = [], []
    voie(o, 740, 3)
    # Chassis
    for s in (-1, 1):
        o.append(madrier((s * 47, -322, 74), (s * 47, 352, 74), 14, 26, 1901 + s, "noirci", usure=.2))
        o.append(madrier((s * 92, -196, 118), (s * 92, 116, 118), 26, 7, 1903 + s, "rust", usure=.3))      # passerelles
        ferme(o, pl, (s * 104, -196, 113), (s * 104, 116, 113), 5, 13, 1905 + s, "laiton", (1, 0, 0), 22)
    for y in (-316, -180, -60, 60, 180, 340):
        o.append(madrier((-52, y, 72), (52, y, 72), 16, 20, 1910 + int(y), "noirci", (0, 1, 0), usure=.2))
    # Roues
    for s in (-1, 1):
        for i, y in enumerate((-56, 56, 168)):
            roue_train(o, s * 66, y, 49, s, 1920 + i * 3 + s, 10)
        for i, y in enumerate((-262, -194)):
            roue_train(o, s * 66, y, 25, s, 1940 + i * 3 + s, 7)
        for i, y in enumerate((262, 324)):
            roue_train(o, s * 66, y, 27, s, 1950 + i * 3 + s, 7)
        o.append(madrier((s * 86, -56, 50), (s * 86, 168, 50), 6, 13, 1960 + s, "fer", usure=.2))         # bielles
        o.append(madrier((s * 92, -206, 80), (s * 90, 56, 50), 6, 11, 1962 + s, "fer", usure=.2))
        for y in (-56, 56, 168):
            o.append(aligne(lathe([(.01, 0), (9, 0), (9, 6), (.01, 8)], 10, M["laiton"]), (s * 88, y, 50), (s * 89, y, 50)))
        c = aligne(lathe([(.01, -34), (24, -34), (26, -31), (26, 31), (24, 34), (.01, 34)], 20, M["peint"]), (s * 88, -232, 82), (s * 88, -231, 82))
        o.append(teinte(c, .5))
        for y in (-262, -204):
            o.append(aligne(lathe([(20, 0), (29, 0), (29, 7), (20, 7)], 20, M["laiton"], cap=False, smooth=False), (s * 88, y, 82), (s * 88, y + 1, 82)))
        conduit(o, [(s * 84, -232, 106), (s * 78, -238, 140), (s * 56, -244, 176)], 9, 1965 + s, "cuivre", (.1, .9), 12)
    # Chaudiere le long de Y
    L, pl2 = [], []
    r = lambda z: 59 if z < 330 else 59 + 9 * min(1, (z - 330) / 30)
    trou = lambda s, t: ((s * 6) % 6 > 4.55 and (s * 6) % 6 < 5.35 and .44 < t < .74)
    cuve(L, pl2, r, 0, 372, 1970, "noirci", 9, 7, "laiton", trou)
    o_ = pose(L, (0, 0, 0), (90, 0, 0))                      # z local vers -Y
    pose(o_, (0, 86, 172))
    o += o_
    pl += pose(pose(pl2, (0, 0, 0), (90, 0, 0)), (0, 86, 172))
    # dechirure du flanc : cotes de fer et lueur
    for q in np.linspace(.47, .72, 5):
        y = 86 - 372 * q
        o.append(tube([(math.cos(t) * 60, y, 172 + math.sin(t) * 60) for t in np.linspace(-1.05, .35, 10)], [3.6] * 10, 6, M["rust"]))
    o.append(place(lathe([(.01, 0), (55.4, 0), (55.4, 150), (.01, 150)], 26, M["spectre"], smooth=False), (0, -40, 172), (90, 0, 0)))
    # Boite a fumee, porte, lampe
    o.append(place(lathe([(.01, 0), (69, 0), (71, 4), (71, 30), (66, 34), (52, 44), (30, 52), (.01, 55)], 34, M["noirci"]), (0, -286, 172), (90, 0, 0)))
    q = [polaire(60, a, 37) for a in np.arange(12) * TAU / 12]
    R_ = []
    rivets(R_, q, (0, 0, 1), 4.4, "laiton")
    o += pose(R_, (0, -286, 172), (90, 0, 0))
    o.append(place(lathe([(.01, 0), (11, 0), (11, 9), (.01, 13)], 12, M["laiton"]), (0, -338, 172), (90, 0, 0)))
    for i in range(6):
        a = TAU * i / 6
        o.append(madrier((math.cos(a) * 8, -344, 172 + math.sin(a) * 8), (math.cos(a) * 27, -338, 172 + math.sin(a) * 27), 4, 4, 1980 + i, "laiton", (0, 1, 0), usure=.2))
    L = [lathe([(.01, -10), (24, -10), (27, 0), (27, 20), (31, 26), (31, 32), (25, 32), (22, 24), (.01, 22)], 18, M["laiton"], smooth=False), place(lathe([(.01, 0), (24, 0), (18, 7), (.01, 11)], 18, M["spectre"]), (0, 0, 23)), place(taille(22, 34, 12, 1985, M["noirci"], 5, 2, 0), (0, -26, -6), (0, 0, 0))]
    o += pose(L, (0, -302, 262), (90, 0, 0))
    o.append(madrier((0, -300, 232), (0, -300, 240), 40, 22, 1986, "noirci", usure=.2))
    # Cheminee evasee, flamme pale
    o.append(place(lathe([(30, 0), (24, 10), (20, 26), (21, 58), (34, 84), (43, 100), (43, 110), (36, 110), (30, 96), (.01, 90)], 22, M["noirci"]), (0, -246, 224)))
    o.append(place(lathe([(42, 98), (47, 100), (47, 112), (42, 113)], 22, M["laiton"], cap=False, smooth=False), (0, -246, 224)))
    o.append(place(lathe([(.01, 0), (33, 0), (.01, 5)], 18, M["spectre"]), (0, -246, 320)))
    for i in range(5):
        a = i * 2.4
        k = 4 * i ** .6
        o.append(tube(echine([(math.cos(a) * k, -246 + math.sin(a) * k, 318), (math.cos(a) * k * 1.5, -246 + math.sin(a) * k * 1.5 + 6, 340 - i), (math.cos(a) * k, -240 + math.sin(a) * k + 8, 378 - i * 6)], 9), np.array([.8, 1, 1, .85, .7, .52, .35, .18, .04]) * (13 - i * 1.4), 7, M["spectre"]))
    # Domes, cloche, sifflet
    for y, r_, h, m in ((-128, 27, 46, "laiton"), (-22, 31, 40, "peint")):
        o.append(place(lathe([(r_ * 1.3, 0), (r_ * 1.06, 9), (r_, 18), (r_, h * .72), (r_ * .74, h), (r_ * .3, h * 1.18), (.01, h * 1.22)], 20, M[m]), (0, y, 222)))
    o.append(place(lathe([(15, 0), (13, 4), (9, 16), (5, 21), (.01, 22)], 14, M["laiton"]), (0, -186, 240)))
    for s in (-1, 1):
        o.append(madrier((s * 19, -186, 226), (s * 17, -186, 266), 5, 6, 1988 + s, "noirci", usure=.2))
    o.append(madrier((-20, -186, 264), (20, -186, 264), 5, 5, 1989, "noirci", (0, 1, 0), usure=.2))
    # Cabine
    X, Y0, Y1, zb, zt = 104, 88, 240, 104, 296
    o.append(place(taille(2 * X, Y1 - Y0 + 10, 14, 1990, M["noirci"], 8, 3, 0), (0, (Y0 + Y1) / 2, zb - 14)))
    for s in (-1, 1):
        for i in range(7):
            y = Y0 + 11 + i * 21.6
            o.append(madrier((s * (X - 3), y, zb), (s * (X - 3), y, zb + 78), 7, 21, 1992 + i + s * 9, "peint", usure=.7))
        for y in (Y0 + 5, (Y0 + Y1) / 2, Y1 - 5):
            o.append(madrier((s * (X - 3), y, zb), (s * (X - 3), y, zt), 11, 11, 2005 + int(y) + s, "noirci", usure=.4))
        o.append(madrier((s * (X - 1), Y0, zb + 82), (s * (X - 1), Y1, zb + 82), 13, 9, 2010 + s, "laiton", usure=.3))
        o.append(madrier((s * (X - 2), Y0, zt - 5), (s * (X - 2), Y1, zt - 5), 13, 15, 2012 + s, "noirci", usure=.3))
        for i in range(2):
            y = Y0 + 41 + i * 72
            verriere(q_ := [], 0, 0, 60, 84, 2015 + i + s, 2, 2, "spectre", "noirci", casse=.12)
            o += pose(q_, (s * (X - 2), y, zb + 90), (0, 0, 0 if s > 0 else 180))
    for y, s in ((Y0, -1), (Y1, 1)):                         # cloisons avant et arriere
        for i in range(9):
            x = -88 + i * 22
            h = 60 if s > 0 else (190 if abs(x) > 66 else 190)
            o.append(madrier((x, y, zb), (x, y, zb + h), 22, 7, 2020 + i + (s > 0) * 10, "peint", usure=.7))
    for i in (-1, 1):
        o.append(place(taille(50, 5, 44, 2045 + i, M["spectre"], 4, 1, 0), (i * 72, Y0 - 4, zb + 118)))
        o += [madrier((i * 72 - 28, Y0 - 6, zb + z), (i * 72 + 28, Y0 - 6, zb + z), 6, 6, 2047, "laiton", (0, 1, 0), usure=.2) for z in (116, 164)]
    o.append(place(taille(2 * X - 20, 50, 60, 2049, M["noirci"], 6, 3, .3), (0, Y0 + 30, zb)))       # foyer
    o.append(place(taille(56, 6, 40, 2050, M["spectre"], 5, 1, 0), (0, Y0 + 57, zb + 14)))
    f = lambda s, t: ((X + 15) * (1 - 2 * t), Y0 - 26 + s * (Y1 - Y0 + 50), zt + 2 + 38 * (1 - abs(1 - 2 * t) ** 2.2))
    nappe(o, f, 5, 11, 2052, "noirci", 3.4, lambda s, t: (s - .7) ** 2 * 5 + (t - .34) ** 2 * 14 < .16, 1.1, "rect", .01, False, 2, .02, .008)
    sousface(o, f, 6, 11, 2053, "rust", 4, lambda s, t: (s - .7) ** 2 * 5 + (t - .34) ** 2 * 14 < .12, 3)
    chevrons(o, f, (.02, .5, .98), 2054, "laiton", 7, 8, -3, n=16)
    # Tender : charbon et braises pales
    for s in (-1, 1):
        for i in range(5):
            o.append(madrier((s * 96, 256 + i * 21, 82), (s * 96, 256 + i * 21, 178), 8, 20.4, 2060 + i + s * 6, "peint", usure=.8))
        o.append(madrier((s * 97, 246, 180), (s * 97, 352, 180), 13, 9, 2072 + s, "laiton", usure=.3))
        ferme(o, pl, (s * 100, 248, 90), (s * 100, 350, 90), 7, 13, 2074 + s, "noirci", (1, 0, 0), 16)
    for i in range(9):
        o.append(madrier((-84 + i * 21, 350, 82), (-84 + i * 21, 350, 170), 20.4, 8, 2080 + i, "peint", usure=.8))
    o.append(place(taille(186, 100, 60, 2090, M["noirci"], 6, 3, 0), (0, 298, 84)))
    for i in range(52):
        s = g.uniform(16, 36)
        x, y = g.uniform(-80, 80), g.uniform(258, 338)
        o.append(place(caillou(s * 1.2, s, s, 2091 + i, "noirci" if i % 9 else "spectre", 12, 2), (x, y, 150 + 30 * (1 - (x / 90) ** 2) * (1 - ((y - 298) / 56) ** 2)), tuple(g.uniform(-60, 60, 3))))
    # Chasse-pierres
    for s in (-1, 1):
        for i in range(6):
            x = s * (6 + i * 17)
            o.append(madrier((x * .82, -318 - (0), 92), (x, -362 + i * 9, 20), 11, 7, 2150 + i + s * 7, "rust", (0, 1, 0), usure=.6))
        o.append(madrier((0, -364, 20), (s * 100, -312, 20), 12, 12, 2165 + s, "noirci", (0, 0, 1), usure=.4))
    o.append(madrier((-96, -318, 92), (96, -318, 92), 22, 20, 2168, "peint", (0, 1, 0), usure=.4))
    # Conduites et mains courantes
    for s in (-1, 1):
        o.append(tube([(s * 66, y, 206) for y in np.linspace(-270, 84, 12)], [3] * 12, 6, M["laiton"]))
    conduit(o, [(46, -22, 246), (72, -14, 214), (80, 30, 190), (84, 84, 184)], 6, 2170, "cuivre", (.05, .95), 18)
    livre(o, "Loco", (250, 740, 380), 13000, 2048, pl, dist=1230, cible=(0, 0, 130), touche=2.6, az=-38, el=30, maille=2.4, cale=False, saillie=10.0)


def voiture():
    """Voiture fantome, 250 x 740 x 330 avec sa voie : a accrocher derriere la locomotive, au meme axe, tous les 740."""
    debut()
    g = rng(2200)
    o, pl = [], []
    voie(o, 740, 5)
    for s in (-1, 1):
        o.append(madrier((s * 80, -352, 78), (s * 80, 352, 78), 17, 24, 2201 + s, "noirci", usure=.3))
        for i, y in enumerate((-262, -196, 196, 262)):
            roue_train(o, s * 66, y, 29, s, 2210 + i * 3 + s, 7)
        for y in (-229, 229):
            o.append(madrier((s * 88, y - 66, 52), (s * 88, y + 66, 52), 9, 17, 2225 + s + int(y), "rust", usure=.4))
        o.append(tube([(s * 72, -130, 70), (s * 72, -70, 50), (s * 72, 70, 50), (s * 72, 130, 70)], [4] * 4, 6, M["fer"]))
    o.append(place(taille(196, 700, 14, 2230, M["wood"], 14, 3, 0), (0, 0, 84)))
    X, Y0, Y1, zb, zt = 97, -290, 290, 96, 243
    manq = [2, 9]
    for s in (-1, 1):
        n = 27
        for i in range(n):
            y = Y0 + (i + .5) * (Y1 - Y0) / n
            if s > 0 and i in (17, 18):
                o.append(madrier((s * X, y, zb + 34), (s * (X + 2), y + 3, zb + 70), 6, 20, 2240 + i, "peint", (1, 0, 0), (1.0, 0), usure=1.2))
                continue
            o.append(madrier((s * X, y, zb - 4), (s * X, y, zb + 68), 6, 20.6, 2240 + i + (s > 0) * 40, "peint", usure=.9))
        ferme(o, pl, (s * (X + 3), Y0, zb + 72), (s * (X + 3), Y1, zb + 72), 9, 9, 2330 + s, "laiton", (1, 0, 0), 24)
        ferme(o, pl, (s * (X + 3), Y0, zb), (s * (X + 3), Y1, zb), 9, 13, 2333 + s, "noirci", (1, 0, 0), 24)
        o.append(madrier((s * X, Y0, zt - 8), (s * X, Y1, zt - 8), 14, 22, 2336 + s, "noirci", usure=.4))
        nf = 8
        for i in range(nf + 1):
            y = Y0 + 8 + i * (Y1 - Y0 - 16) / nf
            o.append(madrier((s * X, y, zb), (s * X, y, zt), 11, 15, 2340 + i + (s > 0) * 10, "noirci", usure=.5))
        for i in range(nf):
            y = Y0 + 8 + (i + .5) * (Y1 - Y0 - 16) / nf
            q = []
            verriere(q, 0, 0, 56, 58, 2360 + i + (s > 0) * 10, 2, 2, "spectre", "laiton", casse=.18)
            o += pose(q, (s * (X - 1), y, zb + 80), (0, 0, 0 if s > 0 else 180))
    for s in (-1, 1):                                        # bouts, plates-formes, rambardes
        y = s * 290
        for i in range(9):
            x = -86 + i * 21.5
            if abs(x) > 24:
                o.append(madrier((x, y, zb), (x, y, zt + 20), 21, 7, 2380 + i + (s > 0) * 10, "peint", usure=.8))
        o.append(place(taille(46, 5, 130, 2400 + s, M["spectre"], 5, 1, 0), (0, y - s * 6, zb)))
        o += [madrier((q * 25, y + s * 1, zb), (q * 25, y + s * 1, zt), 8, 11, 2402 + q, "noirci", usure=.4) for q in (-1, 1)]
        for x in (-92, -34, 34, 92):
            o.append(madrier((x, s * 350, 90), (x, s * 350, 152), 5, 5, 2405 + int(x), "fer", usure=.3))
        for z in (124, 152):
            for a, b in ((-92, -34), (34, 92)):
                o.append(madrier((a, s * 350, z), (b, s * 350, z), 4.6, 4.6, 2408, "fer", (0, 1, 0), usure=.3))
        for x in (-92, 92):
            o.append(madrier((x, s * 350, 90), (x, s * 350, zt), 7, 7, 2410 + int(x), "fer", usure=.3))
        o.append(madrier((0, s * 352, 72), (0, s * 369, 70), 16, 13, 2412, "rust", usure=.5))
        o.append(madrier((-88, s * 354, 78), (88, s * 354, 78), 15, 20, 2414, "noirci", (0, 1, 0), usure=.4))
        q = []
        goutte(q, (0, 0, 0), 9, 2416 + s, "spectre", 8, "laiton")
        o += pose(q, (64, s * 338, 256))
    # Toit : pans bas cintres, lanterneau
    dech = lambda s, t: ((s - .66) ** 2 * 60 + (t - .5) ** 2 * 2.2 < .30 + .06 * math.sin(t * 19))
    for s in (1, -1):
        f = lambda S, t, s=s: (s * (112 - 72 * t), s * (S - .5) * 726, zt + 6 + 40 * math.sin(t * math.pi / 2) ** .8)
        tr = dech if s > 0 else (lambda S, t: False)
        nappe(o, f, 14, 3, 2420 + s, "rust", 3.2, tr, 1.12, "rect", .01, False, 2, .02, .01)
        sousface(o, f, 14, 4, 2422 + s, "poutre", 4, tr, 3)
        chevrons(o, f, np.linspace(.01, .99, 15), 2425 + s * 20, "poutre", 7, 8, 6, n=8)
        q = []
        for j in range(8):
            verriere(q, 10 + (j + .5) * 66, 0, 56, 24, 2450 + j + s * 9, 2, 1, "spectre", "noirci", casse=.15)
        o += pose(q, (s * 45, -s * 274, zt + 42), (0, 0, 0 if s > 0 else 180))
        o.append(place(taille(96, 92, 7, 2465 + s, M["rust"], 8, 2, .4), (0, s * 318, zt + 42)))      # bout de toit
        f2 = lambda S, t, s=s: (s * 51 * (1 - t), s * (S - .5) * 566, zt + 68 + 10 * math.sin(t * math.pi / 2))
        nappe(o, f2, 11, 2, 2470 + s, "noirci", 3.2, (lambda S, t: abs(S - .30) < .06) if s > 0 else None, 1.12, "rect", .01, False, 2, .02, .01)
        sousface(o, f2, 11, 2, 2472 + s, "poutre", 4, None, 3)
    o.append(place(taille(80, 556, 26, 2480, M["noirci"], 5, 2, 0), (0, 0, zt + 42)))
    o.append(place(taille(150, 560, 5, 2481, M["spectre"], 6, 1, 0), (0, 0, zt - 18)))       # lueur vue par la dechirure
    for i in range(3):
        o.append(place(lathe([(9, 0), (9, 7), (15, 10), (2, 17), (.01, 17)], 10, M["laiton"], smooth=False), (0, -180 + i * 180, zt + 74)))
    livre(o, "Voiture", (250, 740, 330), 11000, 2048, pl, dist=1200, cible=(0, 0, 120), touche=2.6, az=-38, el=30, maille=2.4, cale=False)


def grange():
    """Grange des Marches : 600 x 760 x 480. Pignon et grand portail vers +X, toit brise en bardeaux creve, foin, lanterne."""
    debut()
    g = rng(2500)
    o, pl = [], []
    X0, X1, Y, H_ = -270, 262, 336, 176
    z1, y1, z2 = 344, 206, 462                               # brisis, terrasson, faite
    haut = lambda y: float(np.interp(abs(y), (0, y1, Y), (z2 - 14, z1 - 12, H_ + 2)))
    for k in range(4):                                       # soubassement de pierre
        L = []
        W = 2 * Y if k % 2 == 0 else X1 - X0
        rangee(L, 9, 0, W, -40, 66, 44, 84, 2501 + k, ("mid", "sd", "st"), 1.3, 6, 2.0, (3, 4) if k == 0 else ())
        o += cote(L, k, (X0, X1, -Y, Y, 0))
    por = (Y - 98, Y + 98, -40, 208)
    gre = (Y - 46, Y + 46, 262, 346)
    f = []
    bardage(f, 2 * Y, 470, 2510, "grange", 24, [por, gre, (90, 150, 84, 146), (2 * Y - 150, 2 * Y - 90, 84, 146)], lambda y: haut(y - Y), 20, 7)
    for y in (120, 2 * Y - 120):
        verriere(f, y, 86, 58, 58, 2590 + int(y), 2, 2, "lampe", "poutre")
        f.append(madrier((4, y - 40, 80), (4, y + 40, 80), 12, 10, 2592, "poutre", usure=1.0))
    for z, a in ((H_ + 4, Y - 6), (z1 - 6, y1 - 4)):         # lisses horizontales
        for s in (-1, 1):
            e = 104 if z < 210 else 6
            f.append(madrier((5, Y + s * e, z), (5, Y + s * a, z), 13, 16, 2594 + int(z) + s, "poutre", usure=1.0))
    for s in (-1, 1):
        f.append(madrier((5, Y + s * (Y - 8), 18), (5, Y + s * (Y - 8), H_ + 6), 17, 17, 2600 + s, "poutre", usure=1.0))
        f.append(madrier((6, Y + s * 106, 14), (6, Y + s * 106, 214), 17, 17, 2602 + s, "poutre", usure=1.0))
        f.append(madrier((5, Y + s * 120, 26), (5, Y + s * 316, 160), 9, 12, 2604 + s, "poutre", usure=1.0)) if False else None
        # vantaux du portail : l'un entrouvert
        d = []
        for i in range(4):
            d.append(madrier((0, 12 + i * 24, 0), (0, 12 + i * 24, 196), 7, 23, 2610 + i + s * 5, "wood", usure=1.2))
        for z in (16, 100, 182):
            d.append(madrier((6, 2, z), (6, 94, z), 7, 15, 2620 + int(z), "poutre", usure=1.0))
        d += [madrier((6, 6, 22), (6, 90, 94), 6, 12, 2625, "poutre", usure=1.0), madrier((6, 6, 176), (6, 90, 106), 6, 12, 2626, "poutre", usure=1.0)]
        for z in (40, 160):
            ferme(d, pl if s < 0 else [], (9, 60, z), (9, 95, z), 3, 9, 2628, "rust")
        if s < 0:
            f += pose(d, (8, Y - 98, 6))                     # ferme
        else:
            f += pose(d, (10, Y + 98, 6), (0, 0, -90 - 66), (1, 1, 1))
    f.append(madrier((8, Y - 118, 220), (8, Y + 118, 220), 22, 24, 2630, "poutre", usure=1.0))
    f.append(place(taille(8, 330, 330, 2631, M["void"], 5, 1, 0), (-64, Y, 2)))
    f.append(place(taille(72, 330, 8, 2633, M["wood"], 8, 1, 0), (-34, Y, 4)))
    f.append(place(taille(4, 74, 150, 2632, M["lampe"], 5, 1, 0), (-34, Y + 40, 8)))
    # Porte du fenil, potence et palan
    f += [madrier((3, Y + s * 50, 256), (3, Y + s * 50, 352), 12, 12, 2635 + s, "poutre", usure=1.0) for s in (-1, 1)] + [madrier((3, Y - 56, z), (3, Y + 56, z), 13, 12, 2637 + int(z), "poutre", usure=1.0) for z in (256, 352)]
    f.append(place(taille(4, 90, 88, 2640, M["lampe"], 5, 1, 0), (-22, Y, 260)))
    for i in range(16):
        f.append(place(caillou(g.uniform(26, 46), g.uniform(30, 50), g.uniform(18, 30), 2641 + i, "chaume", 8, 3, .10), (g.uniform(-14, 4), Y + g.uniform(-36, 36), 262 + g.uniform(0, 22))))
    f.append(madrier((-40, Y, 424), (34, Y, 426), 16, 20, 2660, "poutre", (0, 1, 0), usure=1.0))
    q = []
    corde(q, echine([(26, Y, 418), (26, Y + 1, 360), (27, Y - 2, 300)], 26), 3, 2661)
    f += q
    f.append(place(lathe([(.01, -4), (11, -4), (8, 0), (11, 4), (.01, 4)], 14, M["fer"]), (26, Y, 408), (90, 0, 0)))
    f.append(place(taille(30, 34, 26, 2662, M["wood"], 6, 2, .6), (27, Y - 2, 274), (0, 0, 18)))
    o += cote([q for q in f if q], 0, (X0, X1, -Y, Y, 0))
    for k in (1, 2, 3):                                      # autres murs
        W = 2 * Y if k == 2 else X1 - X0
        f = []
        T = [(W * .30 - 30, W * .30 + 30, 84, 142), (W * .72 - 30, W * .72 + 30, 84, 142)] if k != 2 else []
        bardage(f, W, H_ + 6 if k != 2 else 470, 2700 + k * 60, "grange", 26, T, (lambda y: haut(y - Y)) if k == 2 else None, 20, 7)
        for t in T:
            verriere(f, (t[0] + t[1]) / 2, 86, 56, 56, 2890 + k + int(t[0]), 2, 2, "lampe", "poutre", casse=.2)
            f.append(madrier((4, t[0] - 8, 80), (4, t[1] + 8, 80), 12, 10, 2892, "poutre", usure=1.0))
        for i in range(4):
            f.append(madrier((5, 10 + i * (W - 20) / 3, 18), (5, 10 + i * (W - 20) / 3, H_), 14, 16, 2895 + i + k * 4, "poutre", usure=1.0))
        o += cote([q for q in f if q], k, (X0, X1, -Y, Y, 0))
    # Toit brise : quatre pans de bardeaux, creve cote -Y vers l'avant
    DX = X1 - X0 + 56
    xm = (X0 + X1) / 2
    for s in (-1, 1):
        yb, ye = Y + 40, y1 + 8
        bas = lambda S, t, s=s: (xm - s * (S - .5) * DX, s * (yb + (ye - yb) * t), H_ - 24 + (z1 + 4 - H_ + 24) * t + 13 * (1 - t) ** 3)
        hau = lambda S, t, s=s: (xm - s * (S - .5) * DX, s * (ye + 6) * (1 - t), z1 + 2 + (z2 - z1 - 2) * t)
        tb = (lambda S, t: (S - .62) ** 2 * 30 + (t - .80) ** 2 * 4 < .34 + .08 * math.sin(S * 40 + t * 7)) if s < 0 else None
        th = (lambda S, t: (S - .66) ** 2 * 34 + (t - .12) ** 2 * 3 < .42 + .08 * math.sin(S * 37 + t * 9)) if s < 0 else (lambda S, t: (S - .30) ** 2 * 90 + (t - .5) ** 2 * 8 < .28)
        for f, n, tr, sd, pr in ((bas, 7, tb, 2900, 0), (hau, 8, th, 2920, 0)):
            nappe(o, f, 19, n, sd + s, "ardoise", 5, tr, 1.55, "rect", .07, True, 4, .085, .03, .02)
            sousface(o, f, 1 if not tr else 26, n * 2, sd + 4 + s, "wood", 4, tr, 3)
            chevrons(o, f, np.linspace(.03, .97, 9), sd + 6 + s * 30, "poutre", 12, 14, 11, n=6)
        for S in (0, 1):                                     # rives
            for f, sd in ((bas, 2960), (hau, 2965)):
                chevrons(o, f, [S], sd + s + S * 3, "poutre", 9, 20, 5, n=7)
    for i in range(12):                                      # faitage
        a, b = xm - DX / 2 + i * DX / 12, xm - DX / 2 + (i + 1) * DX / 12
        o.append(madrier((a, 0, z2 + 7), (b - 1, 0, z2 + 7 + g.normal() * 1.4), 28, 9, 2980 + i, "ardoise", (0, 1, 0), usure=1.2))
    # Interieur vu par le trou : plancher de fenil, foin, lueur
    o.append(place(taille(X1 - X0 - 20, 2 * Y - 20, 12, 3000, M["wood"], 10, 2, 0), (xm, 0, 226)))
    for i in range(34):
        s = g.uniform(50, 100)
        o.append(place(caillou(s * 1.3, s, s * .7, 3001 + i, "chaume", 8, 3, .10), (xm + g.uniform(-190, 120), g.uniform(-210, 120), 244 + g.uniform(0, 26)), (0, 0, g.uniform(0, 90))))
    # Lanternes, meules, tonneau, roue
    for s in (-1, 1):
        q = []
        goutte(q, (0, 0, 0), 11, 3040 + s, "lampe", 10, "fer")
        o += pose(q, (X1 + 27, s * 128, 206))
        o.append(madrier((X1 + 4, s * 128, 208), (X1 + 32, s * 128, 209), 6, 6, 3042 + s, "fer", (0, 1, 0), usure=.3))
    for i, (y, r) in enumerate(((-232, 30), (-286, 27), (-258, 24))):
        q = lathe([(.01, -24), (r - 3, -24), (r, -20), (r, 20), (r - 3, 24), (.01, 24)], 20, M["chaume"])
        P = getV(q)
        setV(q, P + getN(q) * (fbm(P / 7, 3, i) * 2.4)[:, None])
        o.append(teinte(place(q, (X1 + 6, y, 26 + (46 if i == 2 else 0)), (90, 0, 6 * i)), .4))
    q = [H.roue(38, (3,), 3050)] if False else []
    L = [lathe([(30, -4), (37, -4), (37, 4), (30, 4), (30, -4)], 24, M["poutre"], cap=False, smooth=False), lathe([(.01, -7), (8, -7), (8, 7), (.01, 7)], 10, M["fer"], smooth=False)] + [madrier(polaire(6, TAU * k / 8), polaire(31, TAU * k / 8), 4, 5, 3051 + k, "poutre", (0, 0, 1), usure=.7) for k in range(8)]
    o += pose(L, (X1 + 18, 238, 36), (0, 78, 0))
    o += tonneau((X1 + 6, 300, -4), 23, 62, 3060)
    livre(o, "Grange", (600, 760, 480), 15000, 2048, pl, dist=1660, cible=(0, 0, 170), touche=3.6)


def tonneau(c, r, h, seed, mat="wood"):
    """Tonneau a douves et cercles de fer."""
    L = []
    g = rng(seed)
    pr = lambda q: r * (.86 + .14 * math.sin(math.pi * q / h))
    for i in range(12):
        a = TAU * i / 12
        L.append(latte(np.array([polaire(pr(q) - 2, a, q) for q in np.linspace(0, h, 6)]), TAU * r / 12 * .97, 4, seed + i, mat, (-math.sin(a), math.cos(a), 0), usure=.6))
    L.append(place(lathe([(.01, 0), (r * .84, 0), (r * .84, 3), (.01, 3)], 14, M[mat]), (0, 0, h - 6)))
    for q in (.14, .84):
        L.append(lathe([(pr(h * q) - 1, h * q - 3.4), (pr(h * q) + 2, h * q - 3.4), (pr(h * q) + 2, h * q + 3.4), (pr(h * q) - 1, h * q + 3.4)], 20, M["rust"], cap=False, smooth=False))
    return pose(L, c, (g.normal() * 1.5, g.normal() * 1.5, g.uniform(0, 90)))


# ================================================================== Hoshira : le port aux mille lanternes
def lampion(o, p, r, h, seed, fil=8.0, mat="papier"):
    """Lanterne de papier plisse pendue en p : calottes de laque, plis, gland."""
    g = rng(seed)
    p = np.asarray(p, float) + (g.normal() * 1.0, g.normal() * 1.0, 0)
    z0 = p[2] - fil - h
    K = [(.01, 0)] + [(r * (.42 + .58 * math.sin(math.pi * (.12 + .76 * q)) ** .7) * (1.05 if i % 2 else .95), q * h) for i, q in enumerate(np.linspace(0, 1, 11))] + [(.01, h)]
    o.append(teinte(place(lathe(K, 12, M[mat]), (p[0], p[1], z0)), g.uniform(.15, .9)))
    for i in (2, 4, 6, 8):                                   # cerceaux de bambou
        e = r * (.42 + .58 * math.sin(math.pi * (.12 + .076 * i)) ** .7) * 1.03
        o.append(place(lathe([(e, -1.0), (e + 1.6, 0), (e, 1.0)], 12, M["noirci"], cap=False), (p[0], p[1], z0 + h * i / 10)))
    for z, e in ((z0 - 2.5, 5), (z0 + h - 1.5, 5)):
        o.append(place(lathe([(.01, 0), (r * .52, 0), (r * .56, e * .5), (r * .48, e), (.01, e)], 10, M["noirci"], smooth=False), (p[0], p[1], z)))
    o.append(tube([(p[0], p[1], z0 + h), (p[0], p[1], p[2])], [1.5, 1.5], 5, M["root"]))
    o.append(tube([(p[0], p[1], z0 - 2), (p[0] + g.normal(), p[1] + g.normal(), z0 - r * .75)], [2.0, 2.8], 6, M["peint"]))


def guirlande(o, a, b, mou, n, r, h, seed):
    """Corde tendue entre deux points, avec ses lanternes."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    t = np.linspace(0, 1, 18)
    P = a + (b - a) * t[:, None] - np.array((0, 0, 1.0)) * (mou * 4 * t * (1 - t))[:, None]
    o.append(tube(P, [2.2] * 18, 5, M["root"]))
    for i in range(n):
        q = (i + .5) / n
        p = a + (b - a) * q - (0, 0, mou * 4 * q * (1 - q))
        k = 1.0 + .22 * ((i * 7 + seed) % 3 - 1)
        lampion(o, p, r * k, h * k, seed + i, 5)


def pieu(o, x, y, z, r, seed, mat="wood", corde_=True, z0=-46):
    g = rng(seed)
    q = racine(echine([(x, y, z0), (x + g.normal() * 1.5, y + g.normal() * 1.5, z * .4), (x + g.normal() * 2, y + g.normal() * 2, z)], 14), np.linspace(r * 1.08, r * .96, 14), seed, mat, .0, 1.8)
    P = getV(q)
    P[:, 2] = np.minimum(P[:, 2], z)
    setV(q, P)
    o.append(net(q, 40))
    if corde_:
        t = np.linspace(0, 3.0 * TAU, 46)
        o.append(tube(np.stack([x + np.cos(t) * (r + 1.6), y + np.sin(t) * (r + 1.6), z - 9 - t / TAU * 4.4], 1), [2.3] * 46, 5, M["toile"]))


def ponton_(o, X0, X1, Y0, Y1, z, seed, travers=True, manque=(), mat="wood", w=21.0):
    """Tablier de planches (en travers : le long de X)."""
    g = rng(seed)
    A, B = (Y0, Y1) if travers else (X0, X1)
    n = int(round((B - A) / w))
    for i in range(n):
        if i in manque:
            continue
        c = A + (i + .5) * (B - A) / n
        a, b = ((X0 + g.uniform(-4, 5), c, z - 3 + g.normal() * .7), (X1 + g.uniform(-5, 4), c + g.normal() * .8, z - 3 + g.normal() * .7)) if travers else ((c, Y0 + g.uniform(-4, 5), z - 3 + g.normal() * .7), (c, Y1 + g.uniform(-5, 4), z - 3 + g.normal() * .7))
        o.append(madrier(a, b, (B - A) / n - 1.4, 7, seed * 9 + i, mat, (0, 1, 0) if travers else (1, 0, 0), (0, .25 * (g.random() < .2)), usure=1.2))


def corne_toit(o, p, a, L, seed, mat="tuile", h=1.0):
    """Epi de faitage : crete de vague recourbee."""
    c, s = math.cos(a), math.sin(a)
    P = [(p[0], p[1], p[2]), (p[0] + c * L * .45, p[1] + s * L * .45, p[2] + L * .30 * h), (p[0] + c * L * .62, p[1] + s * L * .62, p[2] + L * .85 * h), (p[0] + c * L * .22, p[1] + s * L * .22, p[2] + L * 1.15 * h), (p[0] + c * L * .05, p[1] + s * L * .05, p[2] + L * .92 * h)]
    S = echine(P, 20)
    o.append(latte(S, 15, 17, seed, mat, (-s, c, 0), usure=.5))
    for i in (6, 10, 14):
        o.append(aiguille(S[i], 5, 15, seed + i, tuple(S[i] - np.array(P[3]) * .5 - np.array(P[0]) * .5 + (0, 0, 4)), "laiton", 5))


def cotes_tuile(o, f, S_, seed, mat="tuile", r=5.4, n=12, t1=1.0):
    """Rangs de tuiles canal : boudins qui descendent la pente, about de laiton."""
    for i, s in enumerate(S_):
        P = []
        for t in np.linspace(0, t1, n):
            p, u, v, nn, _, _ = _repere(f, s, t)
            P.append(p + nn * 5.0)
        o.append(teinte(tube(np.array(P), r * (1 + .10 * (np.arange(n) % 2)), 7, M[mat]), rng(seed + i).uniform(.1, .9)))
        o.append(place(ico(1, M["laiton"]), P[0], s=(5.6, 5.6, 5.6)))


def barque(L, W, H_, seed, mat="laque"):
    """Coque a clins le long de X, proue vers +X, quille en z = 0."""
    o = []
    g = rng(seed)
    n, m = 17, 6
    u = np.linspace(-1, 1, n)
    larg = lambda q: W / 2 * (1 - abs(q) ** (2.6 if q > 0 else 4.0)) ** .8 + 1.0
    bord = lambda q: H_ * (.66 + .34 * abs(q) ** 2.2 + (.30 * q ** 3 if q > 0 else 0))
    quille = lambda q: H_ * .22 * abs(q) ** 3.2
    pt = lambda q, t, s, e=0: np.array((q * L / 2 + (t * L * .06 if q > .9 else 0), s * (larg(q) * math.sin(t * math.pi / 2) ** .62 - e), quille(q) + (bord(q) - quille(q)) * (1 - math.cos(t * math.pi / 2)) ** .9))
    for s in (-1, 1):
        for k in range(m):                                   # clins
            V, F = [], []
            for q in u:
                for t, e in ((k / m, -1.6), ((k + 1.12) / m, 0), ((k + 1.12) / m, 4), (k / m, 3)):
                    V.append(pt(q, min(1, t), s, e))
            F = [(i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j) for i in range(n - 1) for j in range(4)]
            o.append(teinte(mesh("clin", V, F, M[mat], False), g.uniform(.1, .9)))
        o.append(latte(np.array([pt(q, 1, s) + (0, 0, 2) for q in u]), 6, 7, seed + s, "peint", (0, 0, 1), usure=.6))
    for q in (-.62, -.2, .24, .6):
        a, b = pt(q, .86, -1), pt(q, .86, 1)
        o.append(madrier(a, b, 17, 5, seed + 10 + int(q * 10), "wood", usure=1.0))
    o.append(latte(np.array([pt(1, 0, 1) - (12, 0, 4), pt(1, .5, 1) * (1, 0, 1) + (5, 0, 0), pt(1, 1, 1) * (1, 0, 1) + (6, 0, 14), pt(1, 1, 1) * (1, 0, 1) + (-3, 0, 34)]), 8, 11, seed + 20, "peint", (0, 1, 0), usure=.5))
    for s in (-1, 1):                                        # oeil peint a la proue
        p = pt(.72, .74, s)
        o.append(place(ico(2, M["clair"]), p, s=(7, 3, 6)))
        o.append(place(ico(2, M["void"]), p + (1, s * 1.8, 0), s=(3.4, 2, 3.4)))
    return o


def hangar(v):
    """Hangars de Hoshira : 500 x 880 x 420, sur pilotis. 0 : entrepot a grand toit de tuiles releve, ecrans de papier eclaires, lanternes. 1 : deux nefs, l'une ouverte sur une barque en cale, palan et vigie."""
    debut()
    g = rng(3100 + v)
    o, pl = [], []
    zd = 34
    ponton_(o, -238, 238, -430, 430, zd, 3101 + v, True, (3, 37) if v else (39,))
    for x in (-226, -80, 80, 226):
        o.append(madrier((x, -432, 16), (x, 432, 16), 18, 20, 3110 + int(x), "poutre", usure=1.0))
    for y in (-420, -210, 0, 210, 420):
        for x in (-228, 228):
            pieu(o, x, y + g.normal() * 4, 62 if x > 0 and y != 0 or abs(y) == 420 else 30, 13, 3120 + int(y) + int(x))
    if v == 0:
        X0, X1, Y_ = -188, 122, 352
        zm = 190
        for x in (X0, X1):                                   # poteaux et sablieres
            for y in np.linspace(-Y_, Y_, 7):
                o.append(madrier((x, y, zd - 4), (x, y, zm + 6), 17, 17, 3140 + int(x + y), "laque", usure=.8))
            o.append(madrier((x, -Y_ - 24, zm), (x, Y_ + 24, zm), 18, 20, 3150 + int(x), "laque", usure=.8))
        for y in np.linspace(-Y_ + 20, Y_ - 20, 6):
            for z in (zm + 12,):
                o.append(madrier((X0 - 44, y, z), (X1 + 104, y, z - 4), 13, 14, 3160 + int(y), "laque", (0, 1, 0), usure=.8))
        for y in np.linspace(-Y_ - 60, Y_ + 60, 7):          # galerie
            o.append(madrier((214, y, zd - 4), (214, y, 186), 14, 14, 3170 + int(y), "laque", usure=.8))
        o.append(madrier((214, -426, 184), (214, 426, 184), 15, 17, 3171, "laque", usure=.8))
        f = []
        w = 2 * Y_ / 6
        for i in range(6):
            y = (i + .5) * w
            if i in (0, 5):
                bardage(f, 0, 0, 1) if False else None
                q = []
                bardage(q, w - 18, zm - zd - 8, 3180 + i * 20, "laque", 19, (), None, 0, 6)
                f += pose(q, (0, y - w / 2 + 9, zd))
            elif i == 3:                                     # ecran ouvert : interieur chaud
                f.append(place(taille(4, w - 20, 140, 3190, M["papier"], 5, 1, 0), (-60, y, zd)))
                f.append(place(taille(60, w - 20, 5, 3191, M["wood"], 5, 1, 0), (-32, y, zd)))
                for k in range(5):
                    s = g.uniform(22, 36)
                    f.append(place(taille(s, s, s, 3192 + k, M["wood"], 5, 1.5, .4), (-26 + g.uniform(-14, 14), y + g.uniform(-36, 36), zd + 4 + (30 if k > 3 else 0)), (0, 0, g.uniform(-20, 20))))
            else:
                verriere(f, y, zd + 6, w - 20, zm - zd - 22, 3200 + i * 11, 4, 5, "papier", "laque", casse=.09)
        o += pose(f, (X1, -Y_, 0))
        for k in (1, 2, 3):
            W = 2 * Y_ if k == 2 else X1 - X0
            q = []
            bardage(q, W, zm, 3300 + k * 50, "laque", 22, [(W * .5 - 34, W * .5 + 34, 96, 150)], None, zd - 4, 6)
            verriere(q, W * .5, 98, 66, 50, 3310 + k, 3, 2, "papier", "laque")
            q.append(madrier((4, 4, 92), (4, W - 4, 92), 8, 12, 3315 + k, "laque", usure=.8))
            o += cote([p for p in q if p], k, (X0, X1, -Y_, Y_, 0))
        ze, zf = 192, 372
        B, C = 238, 434
        zp = lambda t: ze + (zf - ze) * (.56 * t + .44 * t * t)
        rel = lambda s, t: 30 * abs(2 * s - 1) ** 4 * (1 - t) ** 2
        cut_ = .46
        LY = lambda t: C - 104 * min(t / cut_, 1)
        for s in (1, -1):
            f = lambda S, t, s=s: (s * B * (1 - t) + (0 if t < 1 else 0), s * (S - .5) * 2 * LY(t), zp(t) + rel(S, t))
            tr = (lambda S, t: (S - .20) ** 2 * 60 + (t - .56) ** 2 * 5 < .11) if s > 0 else None
            nappe(o, f, 32, 11, 3400 + s * 3, "tuile", 4.6, tr, 1.45, "ardoise", .04, True, 2.6, .07, .012, .012)
            sousface(o, f, 24, 12, 3410 + s, "poutre", 5, tr, 4)
            cotes_tuile(o, f, [(i + .5) / 24 for i in range(24) if not (tr and tr((i + .5) / 24, .56))], 3420 + s * 30, n=12, t1=.97)
            chevrons(o, f, np.linspace(.04, .96, 13), 3460 + s * 20, "laque", 8, 9, 11, 0, .5, 6)
            # croupe basse de chaque bout
            f2 = lambda S, t, s=s: (-s * (S - .5) * 2 * B * (1 - t * cut_), s * (C - 104 * t), zp(t * cut_) + 30 * abs(2 * S - 1) ** 4 * (1 - t * cut_) ** 2)
            nappe(o, f2, 18, 5, 3480 + s * 3, "tuile", 4.6, None, 1.45, "ardoise", .04, True, 2.6, .07, .012)
            sousface(o, f2, 14, 6, 3490 + s, "poutre", 5, None, 4)
            cotes_tuile(o, f2, [(i + .5) / 13 for i in range(13)], 3500 + s * 30, n=6, t1=.96)
            for q in (0, 1):                                 # aretiers
                P = np.array([_repere(f2, q, t)[0] + (0, 0, 7) for t in np.linspace(0, 1, 8)])
                o.append(latte(P, 17, 15, 3520 + q + s * 3, "tuile", (0, 0, 1), usure=.6))
                corne_toit(o, P[0], math.atan2(P[0][1], P[0][0]), 21, 3530 + q + s * 3, h=.8)
            # pignon haut, treillis
            y = s * (C - 112)
            a = B * (1 - cut_) - 10
            z0 = zp(cut_) - 6
            q = mesh("pignon", [(-a, y, z0), (a, y, z0), (0, y, zf - 12), (-a, y - s * 12, z0), (a, y - s * 12, z0), (0, y - s * 12, zf - 12)], [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], M["laque"], False)
            o.append(teinte(q, .3))
            for k in (-1, 1):
                P = np.array([(k * B * (1 - t), y + s * 9, zp(t) - 4) for t in np.linspace(cut_, 1, 7)])
                o.append(latte(P, 8, 20, 3540 + k + s * 3, "peint", (0, 1, 0), usure=.7))
            o.append(aligne(lathe([(.01, 0), (20, 0), (23, 3), (20, 7), (.01, 7)], 16, M["laiton"]), (0, y + s * 1, zp(cut_) + 34), (0, y + s * 2, zp(cut_) + 34)))
        n = 14                                               # faitage
        for i in range(n):
            a, b = -(C - 104) + i * 2 * (C - 104) / n, -(C - 104) + (i + 1) * 2 * (C - 104) / n
            o.append(place(taille(28, b - a - 1, 24, 3560 + i, M["tuile"], 6, 5, .4), (0, (a + b) / 2, zf - 2 + g.normal() * .7)))
        for s in (-1, 1):
            corne_toit(o, (0, s * (C - 116), zf + 14), s * math.pi / 2, 30, 3580 + s)
        # Enseigne : lune de laiton et de papier
        L = [lathe([(.01, 0), (44, 0), (48, 4), (48, 11), (42, 13), (40, 9), (.01, 9)], 30, M["laiton"]), place(lathe([(.01, 0), (39, 0), (.01, 5)], 26, M["papier"]), (0, 0, 9)), place(lathe([(.01, 0), (31, 0), (29, 4), (.01, 5)], 24, M["tuile"]), (13, 9, 12))]
        o += face_x(L, 206, 0, 252)
        o += [madrier((168, y, 300 - 0), (206, y, 280), 7, 7, 3590 + int(y), "noirci", usure=.3) for y in (-24, 24)] if False else [madrier((120, y, 262), (208, y, 256), 9, 9, 3590 + int(y), "laque", (0, 1, 0), usure=.5) for y in (-26, 26)]
        for i in range(8):
            y = -368 + i * 736 / 7
            lampion(o, (222, y, 184), 15 + 2.5 * (i % 3), 38 + 5 * (i % 3), 3600 + i, 5)
        for s in (-1, 1):
            lampion(o, (176, s * 392, 198), 21, 52, 3620 + s, 6)
        dep = [(196, -300), (208, 262), (172, 330), (-214, 200)]
    else:
        ze, zf = 176, 352
        for s, (Ya, Yb) in ((-1, (-428, -8)), (1, (8, 428))):
            ym, D_ = (Ya + Yb) / 2, (Yb - Ya) / 2
            zp = lambda t: ze + (zf - ze + (0 if s < 0 else -30)) * (.52 * t + .48 * t * t)
            rel = lambda S, t: 26 * abs(2 * S - 1) ** 4 * (1 - t) ** 2
            a, b = -238, 236                                 # nef le long de X
            for y in (Ya + 36, Yb - 36):
                for x in (-196, -60, 76, 196):
                    o.append(madrier((x, y, zd - 4), (x, y, ze + 22), 17, 17, 3640 + int(x + y), "laque", usure=.9))
                o.append(madrier((-226, y, ze - 6), (222, y, ze - 6), 18, 18, 3650 + int(y), "laque", (0, 1, 0), usure=.9))
            for x in (-196, 196):
                o.append(madrier((x, Ya + 14, ze - 16), (x, Yb - 14, ze - 16), 16, 20, 3655 + int(x + s), "laque", usure=.9))
            for k in (1, -1):
                f = lambda S, t, k=k, ym=ym, D_=D_: (-k * (S - .5) * (b - a) + (a + b) / 2, ym + k * D_ * (1 - t), zp(t) + rel(S, t))
                tr = (lambda S, t: (S - .30) ** 2 * 30 + (t - .5) ** 2 * 6 < .20) if (s > 0 and k > 0) else None
                nappe(o, f, 18, 10, 3660 + k * 3 + s * 9, "tuile", 4.6, tr, 1.45, "ardoise", .04, True, 2.6, .07, .012, .012)
                sousface(o, f, 14, 11, 3670 + k + s * 3, "poutre", 5, tr, 4)
                cotes_tuile(o, f, [(i + .5) / 13 for i in range(13) if not (tr and tr((i + .5) / 13, .5))], 3680 + k * 15 + s * 40, n=10, t1=.97)
                chevrons(o, f, np.linspace(.03, .97, 7), 3720 + k * 9 + s * 20, "laque", 9, 10, 11, 0, 1, 8)
                for x, S in ((b, 0 if k > 0 else 1), (a, 1 if k > 0 else 0)):
                    P = np.array([_repere(f, S, t)[0] + (4 if x > 0 else -4, 0, 1) for t in np.linspace(0, 1, 9)])
                    o.append(latte(P, 9, 22, 3740 + int(x) + k + s * 3, "peint" if x > 0 else "laque", (1, 0, 0), usure=.7))
                    corne_toit(o, P[0] + (0, 0, 4), 0 if x > 0 else math.pi, 17, 3750 + int(x) + k + s * 3, h=.9)
            zr = zp(1)
            for i in range(9):
                p, q = a + 6 + i * (b - a - 12) / 9, a + 6 + (i + 1) * (b - a - 12) / 9
                o.append(place(taille(q - p - 1, 26, 22, 3760 + i + s * 10, M["tuile"], 6, 5, .4), ((p + q) / 2, ym, zr - 2)))
            corne_toit(o, (b - 26, ym, zr + 14), 0, 24, 3780 + s)
            for y, k in ((Ya + 34, -1), (Yb - 34, 1)):       # murs lateraux
                if (s < 0) == (k > 0) and False:
                    continue
                q = []
                bardage(q, 388, ze + 14, 3790 + k * 30 + s * 70, "laque", 23, (), None, zd - 4, 6, manque=.05)
                o += pose(q, (-194 if k < 0 else 194, y, 0), (0, 0, -90 if k < 0 else 90))
            q = []                                           # fond
            bardage(q, 2 * D_ - 70, 330, 3900 + s * 40, "laque", 23, (), lambda y, D_=D_, zp=zp: zp(1 - abs(y - D_ + 35) / D_) - 16, zd - 4, 6)
            o += pose(q, (-190, Yb - 35, 0), (0, 0, 180))
            if s < 0:                                        # nef fermee : grands vantaux, papier, palan
                q = []
                W = 2 * D_ - 70
                bardage(q, W, 330, 3990, "laque", 23, [(W / 2 - 96, W / 2 + 96, zd - 10, 158), (W / 2 - 52, W / 2 + 52, 216, 276)], lambda y, D_=D_, zp=zp: zp(1 - abs(y - D_ + 35) / D_) - 16, zd - 4, 6)
                verriere(q, W / 2, 218, 102, 56, 4040, 4, 2, "papier", "laque")
                for k in (-1, 1):
                    verriere(q, W / 2 + k * 48, zd + 30, 84, 90, 4050 + k, 3, 3, "papier", "laque", casse=.1)
                    q.append(place(taille(9, 90, 26, 4055 + k, M["laque"], 6, 2, .3), (-3, W / 2 + k * 48, zd + 2)))
                    q.append(madrier((0, W / 2 + k * 100, zd), (0, W / 2 + k * 100, 168), 14, 13, 4058 + k, "laque", usure=.8))
                q.append(madrier((2, W / 2 - 112, 168), (2, W / 2 + 112, 168), 17, 18, 4060, "laque", usure=.8))
                q.append(madrier((-30, W / 2, 300), (56, W / 2, 302), 15, 18, 4061, "laque", (0, 1, 0), usure=.8))
                q.append(tube([(48, W / 2, 292), (48, W / 2, 236)], [2.4] * 2, 5, M["toile"]))
                q.append(place(taille(34, 38, 32, 4062, M["wood"], 6, 2, .5), (48, W / 2, 204), (0, 0, 14)))
                o += pose([p for p in q if p], (190, Ya + 35, 0))
            else:                                            # cale ouverte : barque, sol eclaire
                o += pose(barque(330, 112, 84, 4070), (64, ym, zd + 14), (0, 0, 4))
                for x in (-40, 60, 150):
                    o.append(place(taille(22, 128, 20, 4080 + x, M["poutre"], 7, 3, .6), (x, ym, zd - 2)))
                o.append(place(taille(5, 270, 96, 4085, M["papier"], 5, 1, 0), (-178, ym, zd + 20)))
                for i in range(3):
                    lampion(o, (30 + i * 72, ym - 118 + 236 * (i % 2), 178), 17, 42, 4090 + i, 6)
        S = np.linspace(0, math.pi, 9)                       # cheneau de cuivre entre les deux nefs
        V = [(x, -math.cos(a) * rr, ze - 2 + 4 * (x > 0) - math.sin(a) * rr * .7) for x in (-242, 246) for rr in (21, 17) for a in S]
        F = [(i, i + 1, 19 + i, 18 + i) for i in range(8)] + [(9 + i, 27 + i, 28 + i, 10 + i) for i in range(8)] + [(0, 18, 27, 9), (8, 17, 35, 26)] + [(i, 9 + i, 10 + i, i + 1) for i in range(8)] + [(18 + i, 19 + i, 28 + i, 27 + i) for i in range(8)]
        o.append(teinte(mesh("cheneau", V, F, M["vert"], False), .4))
        o.append(place(taille(24, 34, 26, 3799, M["laque"], 6, 2, .4), (212, 0, ze - 40)))
        guirlande(o, (214, -424, 188), (214, 424, 188), 16, 9, 15, 38, 4100)
        dep = [(212, -330), (-150, -60), (204, 34)]
        for i in range(3):                                   # rames et perches contre le mur
            o.append(madrier((214, -52 + i * 13, zd), (199, -62 + i * 15, 176 + i * 9), 5, 5, 4110 + i, "wood", usure=.8))
            o.append(place(taille(4, 13, 40, 4115 + i, M["wood"], 5, 1.4, .3), (201, -62 + i * 15, 150 + i * 9), (0, -5, 0)))
    for i, (x, y) in enumerate(dep):                         # tonneaux, caisses, rouleaux de corde
        o += tonneau((x, y, zd), 18, 46, 4120 + i * 14)
        o.append(place(taille(40, 44, 34, 4180 + i, M["wood"], 7, 2, .5), (x - 6, y + 46, zd), (0, 0, g.uniform(-20, 20))))
        for k in range(3):
            o.append(place(tube([polaire(17 - k * 2, t, 0) for t in np.linspace(0, TAU, 19)], [4] * 19, 6, M["toile"]), (x + 4, y - 38, zd + 4 + k * 6.6)))
    livre(o, "Hangar%d" % v, (500, 880, 420), 15000, 2048, pl, dist=1520, cible=(0, 0, 140), touche=3.4)


def ponton():
    """Ponton de Hoshira : 200 x 400 x 50, tablier praticable vers z = 40, a poser bout a bout tous les 400."""
    debut()
    g = rng(4300)
    o = []
    for x in (-72, 0, 72):
        o.append(madrier((x, -200, 22), (x, 200, 22), 17, 17, 4301 + x, "poutre", usure=.8))
    ponton_(o, -97, 97, -200, 200, 40, 4310, True, (12,), "wood", 20)
    q = madrier((-90, 45, 24), (40, 58, 30), 18, 6, 4330, "wood", (0, 1, 0), (0, .9), usure=1.4)
    o.append(q)
    for y in (-150, 0, 150):
        for s in (-1, 1):
            pieu(o, s * 86, y + g.normal() * 3, 49 + g.uniform(-1, 1), 10.5, 4340 + y + s, "wood", s * y >= 0)
        o.append(madrier((-94, y, 8), (94, y, 8), 15, 15, 4350 + y, "poutre", (0, 1, 0), usure=.9))
    for k in range(3):
        o.append(place(tube([polaire(19 - k * 2.4, t, 0) for t in np.linspace(0, TAU, 21)], [3.6] * 21, 6, M["toile"]), (-52, -96, 42 + k * 3)))
    for i in range(5):                                       # planches rapportees, taquet
        o.append(madrier((g.uniform(-60, 0), -120 + i * 60, 40.8), (g.uniform(10, 76), -122 + i * 60 + g.normal() * 5, 41), 13, 3, 4360 + i, "clair" if i % 2 else "wood", (0, 1, 0), usure=1.0)) if i in (1, 3) else None
    livre(o, "Ponton", (200, 400, 50), 2600, 1024, (), dist=820, cible=(0, 0, 10), touche=2.2, maille=1.9, cale=False)


def lanternes():
    """Mat a quatre lanternes : 80 x 200 x 330."""
    debut()
    o = []
    o.append(place(taille(64, 64, 58, 4401, M["mid"], 10, 6, 1.2), (0, 0, -40)))
    o.append(place(taille(46, 46, 14, 4402, M["st"], 9, 4, 1.0), (0, 0, 17)))
    o.append(latte(np.array([(0, 0, 10), (1, 0, 100), (-1, 1, 200), (0, 0, 300)]), 19, 19, 4403, "laque", usure=1.0))
    for z in (36, 214):
        o.append(place(taille(25, 25, 12, 4404 + z, M["laiton"], 6, 2, .2), (0, 0, z)))
    for z, L in ((292, 92), (226, 64)):                      # deux jougs releves aux bouts
        P = echine([(0, -L, z + 16), (0, -L * .55, z + 3), (0, 0, z), (0, L * .55, z + 3), (0, L, z + 16)], 18)
        o.append(latte(P, 13, 15, 4410 + z, "laque", usure=.7))
        for s in (-1, 1):
            o.append(place(ico(2, M["laiton"]), (0, s * L, z + 17), s=(8, 7, 9)))
            o.append(madrier((0, s * 8, z - 36), (0, s * L * .5, z - 2), 8, 9, 4415 + z + s, "laque", usure=.6))
            lampion(o, (0, s * (L - 11), z + 8), 25 if z > 250 else 22, 62 if z > 250 else 54, 4420 + z + s, 8)
    # petit toit de tuiles
    for s in (1, -1):
        f = lambda S, t, s=s: (s * 38 * (1 - t), s * (S - .5) * 100, 298 + 26 * t ** 1.3 + 7 * abs(2 * S - 1) ** 3 * (1 - t))
        nappe(o, f, 7, 3, 4430 + s, "tuile", 4, None, 1.5, "ardoise", .04, True, 1.6, .06, .012, 0)
        sousface(o, f, 4, 3, 4433 + s, "poutre", 4, None, 3)
    o.append(madrier((0, -52, 325), (0, 52, 325), 11, 8, 4436, "tuile", usure=.5))
    t = np.linspace(0, 5 * TAU, 70)
    o.append(tube(np.stack([np.cos(t) * 13.4, np.sin(t) * 13.4, 120 + t / TAU * 5], 1), [2.6] * 70, 5, M["toile"]))
    livre(o, "Lanternes", (80, 200, 330), 3600, 1024, (), dist=860, cible=(0, 0, 165), touche=1.8, el=22, maille=1.4)


# ================================================================== Grom : les carrieres
def ciseau(q, seed, pas=9.0, prof=1.6, dir_=(0, .72, .70)):
    """Traces d'outils : sillons paralleles, par plages, sur les faces taillees."""
    P, Nn = getV(q), getN(q)
    d = np.asarray(dir_, float) / np.linalg.norm(dir_)
    u = P @ d + 5 * fbm(P / 60, 2, seed)
    z = sstep(-.12, .22, fbm(P / 54 + seed, 2, seed + 1))
    k = np.abs(np.mod(u / pas, 1) - .5) * 2
    setV(q, P - Nn * (prof * sstep(.62, 1.0, k) * z)[:, None])
    return q


def gradin(v):
    """Gradins de carriere : 400 x 400 x 300, trois marches de 100, face vers +X, a repeter tous les 400. 0 : bloc detache et coins de fer. 1 : saignee, echelle, bloc equarri."""
    debut()
    g = rng(4500 + v)
    o = []
    cr = {0: ((-200, -40, 70, 200), (-200, 10, 200), (-200, -70, 90, 200)), 1: ((-200, 40, 200), (-200, -90, 60, 200), (-200, 0, 200))}[v]
    for k in range(3):                                       # k = 0 : marche haute, au fond
        z1 = 300 - k * 100
        x1 = -200 + (k + 1) * 133.4
        J = cr[k]
        for i, (a, b) in enumerate(zip(J, J[1:])):
            if v == 0 and k == 1 and i == 1:                 # logement d'ou un bloc a ete tire
                q = bloc(134 - 46, b - a + .4, 62, 4520, "granits", 24, 4, 1)
                o.append(place(ciseau(q, 4521), (x1 - 67 - 23, (a + b) / 2, z1 - 100)))
                q = bloc(60, b - a + .4, 46, 4522, "granits", 20, 4, 1)
                o.append(place(ciseau(q, 4523), (x1 - 134 + 30, (a + b) / 2, z1 - 46)))
                continue
            h = 100 if k < 2 else 140
            q = bloc(134 + g.uniform(-3, 3), b - a + .4, h + g.uniform(-1.5, 1.5), 4530 + v * 20 + k * 5 + i, ("granit", "granits", "granit")[(i + k + v) % 3], 34, 5, 2.2, 1.2)
            o.append(place(ciseau(q, 4540 + k * 5 + i + v * 20, 10.5, 2.2, (0, .72 if (i + k) % 2 else -.72, .7)), (x1 - 67, (a + b) / 2, z1 - h)))
    o.append(place(taille(260, 398, 236, 4560, M["granits"], 8, 3, 0), (-68, 0, -40)))
    # Trous de coins alignes sur les nez de marche
    for k, (a, b) in ((0, (-150, -60)), (1, (-150, -20)), (2, (110, 170))) if v == 0 else ((0, (70, 170)), (1, (-60, 40)), (2, (-170, -60))):
        z1 = 300 - k * 100
        x1 = -200 + (k + 1) * 133.4
        n = int((b - a) / 19)
        for i in range(n):
            y = a + (i + .5) * (b - a) / n
            o.append(place(taille(13, 8, 5, 4570 + i + k * 9, M["void"], 4, 1, 0), (x1 - 34, y, z1 - 3.4)))
            if i % 2 == 0:
                o.append(place(taille(7, 5, 13, 4580 + i + k * 9, M["rust"], 4, 1, 0), (x1 - 34, y, z1 - 2), (g.normal() * 5, 0, 0)))
    if v == 0:                                               # bloc tire, leviers, corde
        q = bloc(78, 104, 62, 4600, "granit", 26, 5, 1.8, 1.2)
        o.append(place(ciseau(q, 4601, 10, 2.0), (128, 64, 96), (0, 5, 14)))
        for y in (36, 92):
            o.append(madrier((84, y, 100), (182, y + 8, 100), 12, 12, 4602 + y, "wood", (0, 0, 1), usure=1.0))
        o.append(madrier((36, 96, 118), (12, 118, 226), 6, 6, 4605, "rust", usure=.4))
        t = np.linspace(0, TAU, 25)
        o.append(tube(np.stack([128 + np.sign(np.cos(t)) * np.abs(np.cos(t)) ** .3 * 43, 64 + np.sin(t) * 2 + 0 * t, 128 + np.sign(np.sin(t)) * np.abs(np.sin(t)) ** .3 * 36], 1), [3.6] * 25, 6, M["toile"]))
    else:                                                    # echelle, bloc equarri marque, maillet
        for s in (-1, 1):
            o.append(madrier((86, 118 + s * 19, 96), (52, 118 + s * 19, 222), 8, 8, 4610 + s, "wood", usure=1.0))
        for i in range(6):
            o.append(madrier((83 - i * 5.6, 98, 108 + i * 20), (83 - i * 5.6, 138, 108 + i * 20), 6, 5, 4612 + i, "wood", usure=.9))
        q = bloc(76, 84, 66, 4620, "granit", 24, 4, .8)
        o.append(place(ciseau(q, 4621, 8, 1.6), (142, -104, 97), (0, 0, 9)))
        o.append(place(taille(34, 36, 3, 4622, M["granits"], 5, 1, 0), (142, -104, 162), (0, 0, 54)))
        o.append(place(taille(24, 13, 14, 4623, M["wood"], 5, 1.5, .4), (128, 20, 98), (0, 0, 30)))
        o.append(madrier((128, 20, 105), (152, 46, 104), 5, 5, 4624, "clair", usure=.8))
    for i in range(22):                                      # eclats de taille
        k = int(g.integers(3))
        s = g.uniform(9, 30) if k else g.uniform(8, 17)
        x = -200 + k * 133.4 + g.uniform(14, 34) if k else g.uniform(-190, -90)
        q = coin(o, g.uniform(-1, 1, (9, 3)) * (s * .75, s * .6, s * .34), ("granit", "granits")[i % 2], g.uniform(.2, .8))
        place(q, (x, g.uniform(-165, 165), 300 - k * 100 + s * .16), (g.normal() * 12, g.normal() * 12, g.uniform(0, 90)))
    pe = Peau(o[:12])
    livre(o, "Gradin%d" % v, (400, 400, 300), 3900, 1024, (), dist=1080, cible=(0, 0, 110), touche=3.0, maille=2.6, lisse=2, cale=False)


# ================================================================== Tlaccan, suite : terrasse et stele
def terrasse():
    """Terrasse de Tlaccan : 540 x 740 x 300. Trois degres, escalier vers +X, autel d'obsidienne et braseros de jade, foret aux angles."""
    debut()
    g = rng(4700)
    o, pl = [], []
    D_ = ((262, 362), (212, 312), (160, 260))
    zz = [-40, 66, 142]
    for k, (a, b) in enumerate(D_):
        z0, z1 = zz[k], (66, 142, 216)[k]
        h = z1 - z0
        o.append(place(taille(2 * a - 50, 2 * b - 50, h - 4, 4701 + k, M["calcs"], 10, 4, 0), (0, 0, z0)))
        for c in range(4):
            L = []
            W, X = (2 * b, a) if c % 2 == 0 else (2 * a, b)
            tr = ()
            rangee(L, 0, 0, W, z0, h - 19, 46, 92, 4710 + k * 9 + c, ("calcs", "calc", "calcs"), 1.2, 6, 2.0)
            rangee(L, 7, 0, W, z1 - 20, 20, 74, 112, 4740 + k * 9 + c, ("calc", "calc", "calcs"), 1.2, 7, 2.0)
            o += cote(L, c, (-a, a, -b, b, 0))
            if k == 1 and c in (0, 1, 3):
                for p, q in (((14, W / 2 - 96), (W / 2 + 96, W - 14)) if c == 0 else ((14, W - 14),)):
                    pl += cote(pose(frise([], q - p, 30, 4770 + c + int(p)), (2.6, p, z0 + 14)), c, (-a, a, -b, b, 0))
        o.append(place(taille(2 * a - 100, 2 * b - 100, 12, 4760 + k, M["calcs"], 14, 3, 0), (0, 0, z1 - 14)))
    ztop = 216
    for i in range(3):                                       # dallage du haut
        for j in range(4):
            o.append(place(bloc(82, 98, 14, 4780 + i * 4 + j, ("calc", "calcs", "calc")[(i + j) % 3], 6, 3, 1.4), (-84 + i * 84, -150 + j * 100, ztop - 9 + g.uniform(-1.5, 1.5)), (g.normal() * .6, g.normal() * .6, g.normal())))
    n = 9                                                    # escalier
    for i in range(n):
        x1 = 268 - i * 14.5
        z = ztop * (i + 1) / n + 1
        c = g.uniform(-26, 26)
        for a, b in ((-74, c), (c, 74)):
            o.append(place(bloc(40, b - a - .8, 34, 4800 + i * 2 + int(a > -74), ("calc", "calcs")[int(g.random() < .4)], 6, 3.4, 1.6), (x1 - 20, (a + b) / 2, z - 34), (g.normal() * .4, g.normal() * .5, g.normal() * .5)))
    for s in (-1, 1):
        P = [(x, y, z + g.normal() * 1.2) for x, z in ((226, 104), (138, 238), (226, -40), (138, 20)) for y in (s * 76, s * 112)]
        q = coin(o, P, "calc", .6)
        apply_mod(q, "BEVEL", width=5, segments=1, limit_method="ANGLE")
        o += pose(tete_serpent([], .74, 4820 + s), (225, s * 95, 74 if False else 60))
        bl(o, 84, 56, 104, 4825 + s, "calcs", (226, s * 95, -40), n=8)
    # Autel d'obsidienne, braseros
    bl(o, 88, 150, 30, 4830, "calc", (-46, 0, ztop), n=11, b=5)
    bl(o, 74, 128, 13, 4831, "envers", (-46, 0, ztop + 29), n=11, b=4)
    for s in (-1, 1):
        L = [lathe([(.01, 0), (24, 0), (24, 10), (16, 16), (15, 30), (27, 40), (32, 50), (28, 54), (20, 46), (.01, 44)], 9, M["calcs"], smooth=False), place(lathe([(.01, 0), (24, 0), (12, 6), (.01, 8)], 14, M["jade"]), (0, 0, 44))]
        L += [aiguille((g.normal() * 4, g.normal() * 4, 46), 8 - i * 1.6, 30 - i * 6, 4840 + i, (g.normal() * .3, g.normal() * .3, 1), "jade", 5) for i in range(4)]
        o += pose(L, (60, s * 186, ztop - 2))
    q = pose(tete_serpent([], .72, 4850), (-110, 0, ztop + 2))
    bl(o, 60, 190, 34, 4852, "calcs", (-122, 0, ztop - 2), n=9, b=6)
    pe = Peau([q_ for q_ in o if len(q_.data.polygons) < 9000])
    for i, (x, y, z, dx, dy, L) in enumerate(((150, 240, 214, .7, .4, 330), (120, -250, 214, .6, -.4, 330), (200, 300, 142, .5, .5, 240), (-120, 250, 214, 0, .8, 300), (205, -170, 142, .8, .1, 220), (-60, -255, 214, .1, -.8, 280))):
        rampant(o, pl, pe, (x, y, z), (dx, dy, -.6), L, 4860 + i, 19, .85, 4.5, chute=.16)
    for i, (x, y, z, r) in enumerate(((226, 320, 66, 40), (232, -326, 66, 34), (180, 290, 142, 30), (-120, 210, ztop, 44), (-226, -300, 66, 44), (-200, 330, 66, 48), (180, -250, 142, 24), (120, 232, ztop, 22), (-130, -226, ztop, 36), (236, 180, 66, 22))):
        buisson(o, pl, (x, y, z), r, 4880 + i, S=17)
    for i in range(9):
        s = g.uniform(18, 42)
        o.append(place(bloc(s * 1.3, s, s * .8, 4900 + i, "calc", 5, 3, 2), (g.uniform(170, 236), -g.uniform(190, 320), 64 + g.uniform(0, 5)), tuple(g.uniform(-24, 24, 2)) + (g.uniform(0, 90),)))
    livre(o, "Terrasse", (540, 740, 300), 13000, 2048, pl, dist=1450, cible=(0, 0, 90), touche=3.2)


def stele_():
    """Stele de Tlaccan : 90 x 160 x 320, soleil et serpent graves, signes de jade."""
    debut()
    g = rng(5000)
    o, pl = [], []
    bl(o, 90, 158, 62, 5001, "calcs", (0, 0, -40), n=11, b=6)
    bl(o, 74, 134, 20, 5002, "calc", (0, 0, 20), n=10, b=4)
    v = Vol((-34, -64, 34), (36, 64, 322), 1.25)
    w = 53 - 5 * np.clip((v.Z - 40) / 280, 0, 1)
    F = np.maximum(np.maximum(np.abs(v.X) - 21, np.abs(v.Y) - w), np.abs(v.Z - 177) - 141)
    F = np.maximum(F, (np.abs(v.Y) * .62 + (v.Z - 318) * .78) - 14)
    F = np.maximum(F, (np.abs(v.X) + np.abs(v.Y) - (21 + w - 5)) * .707)
    cad = np.maximum(np.maximum(np.abs(v.Y) - 41, np.abs(v.Z - 166) - 112), 21 - 5.5 - v.X)       # panneau creuse
    F = np.maximum(F, -cad)
    y, z = v.Y, v.Z - 222
    r = np.sqrt(y * y + z * z) + 1e-6                        # soleil a face
    a = np.arctan2(z, y)
    ray = 21 + 11 * np.clip(np.abs(np.mod(a / (TAU / 12), 1) - .5) * 4 - .7, 0, 1)
    F = np.minimum(F, np.maximum(np.maximum(r - ray, v.X - 21.5), 10 - v.X))
    F = np.minimum(F, np.maximum(np.maximum(r - 17, v.X - 25), 10 - v.X))
    av = 19.5 - v.X
    for s in (-1, 1):                                        # yeux fendus, bouche a crocs, nez
        F = np.maximum(F, -np.maximum(np.maximum(np.abs(v.Y - s * 8) - 5.2, np.abs(z - 4 + (v.Y * s - 8) * -.42) - 2.3), av))
    F = np.maximum(F, -np.maximum(np.maximum(np.abs(v.Y) - 10, np.abs(z + 8.5) - 3.6), av))
    F = np.minimum(F, np.maximum(np.maximum(np.abs(np.abs(v.Y) - 5) - 1.6, np.abs(z + 7) - 3.2), np.maximum(v.X - 24, 10 - v.X)))
    F = np.minimum(F, np.maximum(np.maximum(np.abs(v.Y) - 2.4 - np.clip(4 - z, 0, 6) * .3, np.abs(z - 1) - 4), np.maximum(v.X - 27.5, 10 - v.X)))
    S = [(-27, 184), (27, 184), (27, 164), (-12, 164), (-12, 146), (27, 146), (27, 126), (-27, 126), (-27, 106), (12, 106), (12, 88), (-8, 88)]
    for (ya, za), (yb, zb) in zip(S, S[1:]):                 # serpent en grecque, a angles droits
        F = np.minimum(F, np.maximum(np.maximum(np.maximum(min(ya, yb) - 5.5 - v.Y, v.Y - max(ya, yb) - 5.5), np.maximum(min(za, zb) - 5.5 - v.Z, v.Z - max(za, zb) - 5.5)), np.maximum(v.X - 21.5, 10 - v.X)))
    q_ = np.maximum(np.abs(v.Y + 17) - 11, np.abs(v.Z - 88 - (v.Y + 17) * .12) - 9)                # sa tete, gueule ouverte
    F = np.minimum(F, np.maximum(q_, np.maximum(v.X - 25, 10 - v.X)))
    F = np.maximum(F, -np.maximum(np.maximum(np.abs(v.Z - 84 + (v.Y + 28) * .25) - 1.8, v.Y + 15), 18 - v.X))
    q = sculpte(v, F, "calc", 5003, 60000, 1.0, 11, .62)
    for c, R in (((20, 62, 300), 30), ((24, -58, 128), 17), ((-20, -60, 250), 22)):
        eclat(q, c, R, 5004 + R)
    o.append(net(q, 34))
    C = [(21.6, s * 46.5, z_) for s in (-1, 1) for z_ in (72, 96, 120, 144, 168, 192, 216, 240)]
    o.append(ecailles(C, YY, ZZ, 5.5, 12, 3, 5010, "jade", jeu=.05, ch=.3))
    o.append(place(ico(2, M["jade"]), (25.5, 0, 240), s=(3, 4.6, 4.6)))
    o.append(place(ico(2, M["jade"]), (25, -13, 92), s=(2.6, 2.6, 2.2)))
    pe = Peau(o)
    for i, (x, y, z, dy, L) in enumerate(((6, 52, 306, .10, 210), (0, -54, 190, -.06, 150), (-20, 20, 310, .2, 200))):
        rampant(o, pl, pe, (x, y, z), (.2, dy, -1), L, 5020 + i, 11, .75, 2.4, chute=.26, errance=.06)
    for i, (x, y, r) in enumerate(((34, 62, 13), (30, -66, 15), (-30, 56, 15), (36, 20, 8))):
        buisson(o, pl, (x, y, 24), r, 5030 + i, S=9)
    livre(o, "Stele", (90, 160, 320), 3700, 1024, pl, dist=760, cible=(0, 0, 140), touche=2.0, el=24, maille=1.5, lisse=2)


# ================================================================== Orsombre : haies et pommiers
def haie():
    """Haie taillee qui repart : 240 x 300 x 190, a repeter tous les 300. Les bouts ont la meme section."""
    debut()
    g = rng(5100)
    o, pl = [], []
    q = place(grid_box(58), (0, 0, .5))
    P0 = getV(q).copy()
    hz = P0[:, 2]
    k = 1 - sstep(.36, .5, np.abs(P0[:, 1]))
    P = np.stack([P0[:, 0] * (212 - 26 * hz), P0[:, 1] * 300, -34 + hz * 190], 1)
    r = np.abs(P0[:, 0]) * 2                                 # aretes du dessus adoucies
    P[:, 2] -= 13 * np.clip(r - .62, 0, 1) * (hz > .5) * 1.6
    P[:, 2] -= k * (hz > .3) * hz * 34 * np.exp(-((P0[:, 1] - .16) / .10) ** 2)      # selle : la haie a ete brisee
    Nn = getN(q)
    N0 = Nn * (1, 0, 1)
    N0 = N0 / (np.linalg.norm(N0, axis=1)[:, None] + 1e-6)
    Pp = P * (1 / 26, 1 / 25.0, 1 / 26)
    f = fbm(Pp, 4, 7, period=None, ridged=True)
    P = P + N0 * ((f - .45) * (13 + 12 * k))[:, None]
    P[:, 1] = P0[:, 1] * 300
    setV(q, P)
    q.data.materials.append(M["haie"])
    set_col(q, "tint", np.clip(.02 + .55 * f + .12 * hz, 0, 1).astype(np.float32))
    o.append(q)
    P, Nn = getV(q), getN(q)
    ok = np.nonzero((np.abs(P[:, 1]) < 147) & (P[:, 2] > -10))[0]
    i = g.choice(ok, 2600, replace=False)
    pl.append(feuillage(P[i] + Nn[i] * 2.0, Nn[i] + g.normal(0, .34, (len(i), 3)), g.normal(0, 1, (len(i), 3)) + (0, 0, .2), 11 * g.uniform(.7, 1.25, len(i)), 5101, "haie"))
    # Pousses folles qui depassent de la taille
    B = []
    for i in range(30):
        y, x = g.uniform(-128, 128), g.uniform(-78, 78)
        p = np.array((x, y, 128.0))
        d = np.array((x / 160 + g.normal() * .2, g.normal() * .25, 1.0))
        L = g.uniform(20, 46)
        S = np.array([p + d * L * t + (0, 0, 10 * t) for t in np.linspace(0, 1, 5)])
        o.append(tube(S, [2.6, 2.3, 2, 1.7, 1.2], 5, M["root"]))
        A_, D_ = [], []
        for t in np.linspace(.35, 1, 8):
            for s in (-1, 1):
                A_.append(p + d * L * t + (0, 0, 10 * t))
                D_.append((math.cos(i + s * 1.5 + t * 3), math.sin(i + s * 1.5 + t * 3), .5))
        B.append((A_, D_))
    A_, D_ = np.concatenate([b[0] for b in B]), np.concatenate([b[1] for b in B])
    o.append(feuillage(A_, np.tile((.2, 0, 1.0), (len(A_), 1)) + g.normal(0, .3, (len(A_), 3)), D_, g.uniform(12, 18, len(A_)), 5120, "haie"))
    for i in range(14):                                      # lobes de repousse
        s = 1 if i % 3 else -1
        buisson(o, pl, (s * g.uniform(70, 92), g.uniform(-118, 118), g.uniform(16, 124)), g.uniform(16, 28), 5130 + i, "haie", S=11, lobes=3)
    for i in range(9):                                       # troncs et pied
        y = -134 + i * 33.5
        o.append(racine(echine([(94 + g.normal() * 4, y, -40), (90, y + g.normal() * 6, 8), (74, y + g.normal() * 10, 44)], 12), np.linspace(8, 5, 12), 5150 + i, "root", .01, 1.6))
    for i in range(7):                                       # baies pales
        y, z = g.uniform(-120, 120), g.uniform(50, 120)
        for k_ in range(4):
            o.append(place(ico(1, M["peint"]), (101 + g.normal() * 4, y + g.normal() * 7, z + g.normal() * 7), s=3.6))
    livre(o, "Haie", (240, 300, 190), 3900, 1024, pl, dist=830, cible=(0, 0, 65), touche=2.4, maille=2.6, lisse=1, saillie=9, cale=False, feuille=15.0)


def pommier():
    """Pommier tordu d'Orsombre, 420 de haut, peint par sommet, vent dans l'alpha."""
    reset()
    g = rng(5200)
    s = Sommets()
    e0, e1, ms = np.array((.026, .020, .018)), np.array((.170, .128, .098)), np.array((.060, .095, .026))

    def bois(P, R, n, seg, A=0, seed=0):
        P = echine(P, n)
        r = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(R)), R)
        T = np.gradient(P, axis=0)

        def C(k, l, a):
            f = np.clip(.45 + .5 * np.sin(a * 3 + l / 13 + seed) + .3 * np.sin(l / 7 + a), 0, 1)[..., None]
            c = (e0 + (e1 - e0) * f) * (.50 + .50 * sstep(-10, 60, P[:, 2:3]))[..., None]
            m = np.clip(np.sin(a + seed) * .6 + .1 + .4 * np.sin(l / 31 + seed), 0, 1)[..., None] * (P[:, 2:3] < 190)[..., None]
            return c * (1 - m * .7) + ms * m * .7
        s.tige(P, r, seg, C, A, lambda l, a: 1 + .13 * np.cos(a * 3 + l / 17 + seed) + .06 * np.cos(a * 5 - l / 11))
        return P
    F_ = bois([(0, 0, -40), (3, -2, 24), (22, 8, 84), (8, 26, 140), (-6, 14, 176)], [40, 27, 22, 21, 22], 18, 11, 0, 1)
    for i in range(6):
        a = i * TAU / 6 + g.normal() * .2
        bois([polaire(14, a, 24), polaire(38, a + .1, 4), polaire(66, a + .3, -14)], [13, 9, 3], 5, 5, 0, i)
    bouts = []
    for i in range(6):
        a = i * TAU / 6 + .3 + g.normal() * .15
        L = g.uniform(104, 146)
        p = F_[-2 if i % 2 else -4]
        S = bois([p, p + polaire(L * .38, a, 34 + 12 * (i % 2)), p + polaire(L * .74, a + .35, 52 + 30 * (i % 2)), p + polaire(L, a + .2, 92 + 46 * (i % 2))], [15, 11, 8, 3.5], 7, 6, .1, i + 7)
        bouts += [(S[-1], 74), (S[4], 56)]
        q = S[3]
        S = bois([q, q + polaire(38, a - .9, 26), q + polaire(66, a - 1.0, 66)], [7, 5, 2], 4, 4, .15, i + 17)
        bouts.append((S[-1], 56))
    bouts += [(F_[-1] + (0, 0, 150), 80), (F_[-1] + (28, -30, 128), 62), (F_[-1] + (-36, 24, 134), 62)]
    # Feuillage : rosettes de feuilles larges sur des volumes, coeurs sombres
    pal = [np.array(c) for c in ((.034, .072, .024), (.060, .108, .030), (.044, .088, .034), (.098, .118, .032))]
    zs = [b[0][2] for b in bouts]
    base = ico(1)
    bv, bf = getV(base).copy(), [tuple(p.vertices) for p in base.data.polygons]
    bpy.data.objects.remove(base)
    for i, (c, R) in enumerate(bouts):
        c = np.asarray(c, float)
        r3 = np.array((R, R, R * .74))
        cb = 1 + .34 * fbm(bv * 1.7 + i * 3.1, 2, 5201)[:, None]
        s.plus(c + bv * r3 * .72 * cb, bf, np.array((.011, .026, .010)) * (1 + 1.1 * np.clip(bv[:, 2:3], 0, 1)), .35)
        n = int(56 * (R / 60) ** 1.6)
        for j in range(n):
            u = g.normal(size=3)
            u /= np.linalg.norm(u)
            if u[2] < -.30:
                u[2] *= -1
            p = c + u * r3 * g.uniform(.72, .92)
            if any((((p - np.asarray(b[0])) / (np.array((b[1], b[1], b[1] * .74)) * .72)) ** 2).sum() < 1 for k, b in enumerate(bouts) if k != i):
                continue
            t = np.cross(u, g.normal(size=3))
            t /= np.linalg.norm(t)
            d = t * .95 + u * g.uniform(.02, .26) - (0, 0, .34)
            d /= np.linalg.norm(d)
            w = np.cross(d, u)
            w /= np.linalg.norm(w)
            nn = np.cross(w, d)
            l = g.uniform(29, 43)
            b = l * .34
            hi = np.clip(.35 + .5 * u[2] + .35 * (c[2] - min(zs)) / (max(zs) - min(zs)), 0, 1.2)
            col = pal[int(g.integers(4))] * (.45 + 1.15 * hi) * g.uniform(.85, 1.2)
            A = .4 + .5 * g.random()
            s.plus([p - d * l * .40 + nn * 2, p + d * l * .05 + w * b - nn * 3, p + d * l * .75 - nn * l * .10, p + d * l * .05 - w * b - nn * 3],
                   [(0, 2, 1), (0, 3, 2)], [col * .55, col * 1.10, col * 1.60, col * .86], [A * .6, A, A, A])
        for j in range(2 if R > 60 else 1):                  # pommes
            u = g.normal(size=3) * (1, 1, .35) + (.5, 0, 0)
            u /= np.linalg.norm(u)
            p = c + u * r3 * .86 - (0, 0, 5)
            red = np.array(((.42, .030, .018), (.50, .080, .022), (.34, .022, .020))[int(g.integers(3))])
            V = [(0, 0, 7)] + [(math.cos(q) * 8.6, math.sin(q) * 8.6, .5) for q in np.arange(5) * TAU / 5] + [(0, 0, -8)]
            F = [(0, 1 + k, 1 + (k + 1) % 5) for k in range(5)] + [(1 + k, 6, 1 + (k + 1) % 5) for k in range(5)]
            s.plus(np.array(V) + p, F, [red * 1.5] + [red] * 5 + [red * .35], .5)
    V, F, C, A = s.parts()[0]
    z = V[:, 2].max()
    V[:, 2] = np.where(V[:, 2] > 0, V[:, 2] * 420 / z, V[:, 2])
    h = V[V[:, 2] > 120]
    V[:, :2] -= (h[:, :2].max(0) + h[:, :2].min(0)) / 2 * sstep(0, 160, V[:, 2])[:, None]
    log("triangles", sum(len(f) - 2 for f in F))
    KV.plante("Pommier", [(V, F, C, A)], 210, 1050, .5)


# ================================================================== Sel-Morne : le marais sale
def cube_sel(o, c, s, seed, mat="sel", tilt=30.0):
    """Cristal de sel : cube aux coins sautes, faces en tremie."""
    g = rng(seed)
    w, d, h = s * g.uniform(.85, 1.2), s * g.uniform(.85, 1.2), s * g.uniform(.8, 1.3)
    P = []
    for x in (-1, 1):
        for y in (-1, 1):
            for z in (-1, 1):
                e = g.uniform(.04, .30)
                P += [(x * w / 2 * (1 - e), y * d / 2, z * h / 2), (x * w / 2, y * d / 2 * (1 - e), z * h / 2), (x * w / 2, y * d / 2, z * h / 2 * (1 - e))]
    q = coin(o, P, mat, g.uniform(.15, .95))
    apply_mod(q, "BEVEL", width=s * .03, segments=1, limit_method="ANGLE")
    place(q, c, (g.normal() * tilt * .5, g.normal() * tilt * .5, g.uniform(0, 90)))
    return q


def sel(v):
    """Croutes de sel : 260 x 220 x 150. 0 : plaques soulevees et grappe de cubes. 1 : colonnes de sel autour d'un pieu mort."""
    debut()
    g = rng(5400 + v)
    o = []
    q = place(ico(5, M["saum"]), (0, 0, -16), s=(124, 104, 40))
    P = getV(q)
    setV(q, P + getN(q) * (fbm(P / 30, 4, 5401 + v) * 9)[:, None])
    o.append(teinte(q, .4))
    n = 0
    for i in range(24 if v == 0 else 16):                    # plaques polygonales relevees sur leurs bords
        a, r = i * 2.399 + g.normal() * .2, 98 * math.sqrt((i + .5) / (24 if v == 0 else 16))
        s = g.uniform(22, 36)
        k = int(g.integers(5, 7))
        T = np.sort(np.arange(k) / k * TAU + g.normal(0, .14, k))
        P = [(math.cos(t) * s * e, math.sin(t) * s * e * .92, z) for t in T for e, z in ((1, 0), (1.0, 7), (.86, 9))]
        q = coin(o, P, "sel" if g.random() < .9 else "saum", g.uniform(.2, .9))
        apply_mod(q, "BEVEL", width=1.2, segments=1, limit_method="ANGLE")
        z = 20 * (1 - (r / 112) ** 2)
        place(q, (math.cos(a) * r * 1.13, math.sin(a) * r * .93, z), (g.normal() * 8 + math.sin(a) * -9, g.normal() * 8 + math.cos(a) * 9, g.uniform(0, 90)))
    if v == 0:
        for i, (x, y, z, s) in enumerate(((-22, 6, 40, 76), (24, -20, 30, 58), (10, 42, 28, 50), (-58, -26, 24, 48), (-14, -46, 22, 40), (-10, 18, 92, 46), (18, -4, 74, 34), (-46, 34, 30, 38), (54, 14, 18, 34), (-34, -4, 104, 30), (-6, 26, 124, 24), (66, -40, 14, 26), (-86, 14, 14, 30), (44, 60, 14, 24), (6, -72, 14, 26))):
            cube_sel(o, (x, y, z), s, 5410 + i, "sel" if i % 7 else "saum", 26)
    else:
        for i, (x, y, h, r, dx, dy) in enumerate(((-6, 0, 148, 11, -3, 2), (44, -46, 74, 8, 8, -4), (-66, 38, 58, 7, -9, 3))):      # vieux pieux
            o.append(racine(echine([(x, y, -30), (x + dx * .3, y + dy * .3, h * .5), (x + dx, y + dy, h)], 18), np.linspace(r * 1.1, r * .86, 18), 5440 + i, "gris", .0, 1.4))
            n = (30, 10, 9)[i]
            for k in range(n):                               # gangue de cubes, serree en bas
                q = (k + .5) / n
                z = 14 + (h * .80 - 14) * q ** 1.25
                R = (r + 25 * (1 - q) ** 1.6) * (1 if i == 0 else .72)
                a = k * 2.399 + i
                cube_sel(o, (x + math.cos(a) * R, y + math.sin(a) * R, z), (1 if i == 0 else .72) * (12 + 26 * (1 - q)) * g.uniform(.75, 1.2), 5450 + i * 40 + k, "sel" if k % 9 else "saum", 24)
        q = []
        corde(q, echine([(-7, 1, 118), (20, -20, 78), (40, -44, 62)], 24), 2.6, 5448)
        o += q
        for i in range(13):
            a = g.uniform(0, TAU)
            r = g.uniform(56, 104)
            cube_sel(o, (math.cos(a) * r * 1.1, math.sin(a) * r * .9, 13), g.uniform(12, 30), 5560 + i, "sel", 34)
    for i in range(18):                                      # petits cubes au bord
        a = g.uniform(0, TAU)
        cube_sel(o, (math.cos(a) * g.uniform(84, 116), math.sin(a) * g.uniform(74, 98), 5), g.uniform(8, 17), 5480 + i, "sel", 40)
    livre(o, "Sel%d" % v, (260, 220, 150), 3600, 1024, (), dist=700, cible=(0, 0, 44), touche=2.4, maille=2.0, lisse=1)


def pilotis():
    """Cabane sur pilotis de Sel-Morne : 420 x 420 x 430. Bois gris, chaume affaisse, echelle vers +X, sel qui ronge les pieds, lanterne et nasses."""
    debut()
    g = rng(5600)
    o, pl = [], []
    zd = 140
    for i, x in enumerate((-150, 0, 150)):
        for j, y in enumerate((-160, 0, 160)):
            P = echine([(x * 1.12 + g.normal() * 7, y * 1.10 + g.normal() * 7, -46), (x * 1.05 + g.normal() * 6, y * 1.03 + g.normal() * 6, 50), (x, y, zd - 4)], 16)
            o.append(racine(P, np.linspace(17, 13, 16), 5601 + i * 3 + j, "gris", .0, 1.5))
            q = caillou(g.uniform(46, 66), g.uniform(46, 66), g.uniform(24, 44), 5620 + i * 3 + j, "sel", 14, 3)
            o.append(place(q, (P[2][0], P[2][1], 4)))
            for k in range(3):
                cube_sel(o, (P[2][0] + g.normal() * 20, P[2][1] + g.normal() * 20, 10), g.uniform(9, 18), 5640 + i * 9 + j * 3 + k, "sel", 40)
    for s in (-1, 1):                                        # croix de contreventement
        o.append(madrier((168, s * 164, 16), (152, s * 12, 118), 9, 12, 5670 + s, "gris", usure=1.2))
        o.append(madrier((-160, s * 168, 20), (150, s * 164, 112), 9, 12, 5672 + s, "gris", (0, 1, 0), usure=1.2))
    for x in (-150, 0, 150):
        o.append(madrier((x, -186, zd - 8), (x, 186, zd - 8), 17, 18, 5680 + x, "gris", usure=1.0))
    ponton_(o, -190, 192, -192, 192, zd + 8, 5690, False, (3, 15), "gris", 23)
    # Murs : boite de 250 x 270, de travers
    L = []
    X0, X1, Y0, Y1 = -150, 86, -140, 122
    zb = zd + 6
    hm = 128
    for k, W in enumerate((Y1 - Y0, X1 - X0, Y1 - Y0, X1 - X0)):
        T = [(28, 92, -10, 106), (150, 206, 48, 100)] if k == 0 else [(W * .5 - 28, W * .5 + 28, 48, 98)] if k != 2 else []
        f = []
        bardage(f, W, hm + 6, 5700 + k * 40, "gris", 19, T, None, -4, 6, manque=.06, usure=1.5)
        for i, t in enumerate(T):
            if t[2] > 0:
                verriere(f, (t[0] + t[1]) / 2, 50, 52, 46, 5860 + k * 5 + i, 2, 2, "lampe", "gris", casse=.15)
                f.append(madrier((6, t[0] - 8, 44), (6, t[1] + 8, 44), 13, 9, 5865 + k, "gris", usure=1.2))
            else:
                f.append(place(taille(4, 62, 108, 5866, M["lampe"], 4, 1, 0), (-22, 60, -2)))
                d = [madrier((0, 8 + q * 15, 0), (0, 8 + q * 15, 102), 5, 14, 5867 + q, "wood", usure=1.4) for q in range(4)] + [madrier((4, 2, z), (4, 58, z), 5, 10, 5872 + z, "wood", usure=1.2) for z in (18, 84)]
                f += pose(d, (4, 90, 0), (0, 0, -118))
        for y in (2, W - 2):
            f.append(madrier((2, y, -6), (2, y, hm + 8), 14, 14, 5880 + k, "gris", usure=1.2))
        L += cote([q for q in f if q], k, (X0, X1, Y0, Y1, 0))
    L.append(place(taille(X1 - X0 - 30, Y1 - Y0 - 30, hm, 5890, M["void"], 4, 1, 0), ((X0 + X1) / 2, (Y0 + Y1) / 2, 0)))
    # Toit de chaume : epais, creux au milieu, meches au bord
    xm, ym = (X0 + X1) / 2, (Y0 + Y1) / 2
    A_, B_ = (X1 - X0) / 2 + 50, (Y1 - Y0) / 2 + 44
    for s in (1, -1):
        f = lambda S, t, s=s: (xm + s * A_ * (1 - t), ym + s * (S - .5) * 2 * (B_ - 26 * t), hm - 22 + 158 * (.80 * t + .20 * t * t) - 17 * math.sin(math.pi * S) * t + 6 * math.sin(S * 9 + s))
        tr = (lambda S, t: (S - .74) ** 2 * 70 + (t - .46) ** 2 * 9 < .22) if s > 0 else None
        for c in range(3):                                   # trois couches de bottes
            q = nappe(L, lambda S, t, f=f, c=c: np.asarray(f(S, min(1, t * .92 + c * .02))) + (0, 0, 3 + c * 5), 20, 8, 5900 + c + s * 5, "chaume", 9, tr, 2.0, "ardoise", .12, True, 2, .13, .05, .05)
        sousface(L, f, 18, 12, 5915 + s, "chaume", 9, tr, 2)
        chevrons(L, f, np.linspace(.03, .97, 6), 5920 + s * 8, "gris", 10, 11, 12, n=8)
        for i in range(4):                                   # perches qui tiennent le chaume
            P = np.array([np.asarray(f((i + .5) / 4, t)) + (0, 0, 19) for t in np.linspace(.1, 1.0, 8)])
            L.append(tube(P, [4.2] * 8, 6, M["gris"]))
    for s in (-1, 1):
        q = mesh("pignon", [(X0 + 4, ym + s * ((Y1 - Y0) / 2 - 2), hm - 4), (X1 - 4, ym + s * ((Y1 - Y0) / 2 - 2), hm - 4), (xm, ym + s * ((Y1 - Y0) / 2 - 2), hm + 118)], [(0, 1, 2)], M["gris"], False)
        apply_mod(q, "SOLIDIFY", thickness=8.0)
        L.append(teinte(q, .4))
        for sx in (-1, 1):
            L.append(madrier((xm + sx * 24, ym + s * (B_ - 34), hm + 150), (xm - sx * (A_ - 10), ym + s * (B_ - 14), hm - 26), 11, 11, 5935 + s + sx * 3, "gris", (0, 1, 0), (.4, 0), usure=1.2))
    for i in range(9):
        L.append(place(caillou(50, 34, 30, 5940 + i, "chaume", 8, 3, .10), (xm, ym - B_ + 40 + i * (2 * B_ - 80) / 8, hm + 128 - 15 * math.sin(math.pi * i / 8))))
    o += pose(L, (0, 0, zb), (1.6, -1.4, 2.0))
    # Echelle, rambarde, lanterne, nasses, jarres
    for s in (-1, 1):
        o.append(madrier((206, -96 + s * 20, -30), (184, -96 + s * 20, 196), 10, 10, 5950 + s, "gris", usure=1.2))
    for i in range(8):
        o.append(madrier((204 - i * 2, -120, 14 + i * 18), (204 - i * 2, -72, 14 + i * 18 + g.normal() * 2), 7, 7, 5953 + i, "gris", usure=1.2))
    for (x0, y0, x1, y1) in ((184, -60, 184, 186), (184, 186, -60, 188), (184, -130, 184, -188)):
        n = max(2, int(math.hypot(x1 - x0, y1 - y0) / 80) + 1)
        for i in range(n):
            t = i / (n - 1)
            o.append(madrier((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, zd), (x0 + (x1 - x0) * t + g.normal() * 3, y0 + (y1 - y0) * t, zd + 62), 9, 9, 5970 + i + abs(x1), "gris", usure=1.3))
        for z in (34, 58):
            o.append(tube([(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, zd + z - 5 * math.sin(math.pi * t * (n - 1)) ** 2) for t in np.linspace(0, 1, 4 * n)], [3.4] * (4 * n), 5, M["toile"]))
    o.append(madrier((170, 158, zd), (174, 160, 300), 11, 11, 5985, "gris", usure=1.2))
    o.append(madrier((174, 160, 290), (194, 118, 300), 8, 8, 5986, "gris", usure=1.0))
    q = []
    goutte(q, (0, 0, 0), 15, 5987, "lampe", 10, "rust")
    o += pose(q, (194, 120, 298))
    for i, (x, y) in enumerate(((140, 60), (150, 96), (-172, 160))):      # nasses d'osier
        r, h = 17, 44
        o.append(place(lathe([(r * .5, 0), (r, 6), (r, h * .7), (r * .55, h), (r * .7, h + 5), (r * .4, h + 3), (.01, h * .6)], 12, M["chaume"]), (x, y, zd + 6), (0, 0, 0)))
        for z in (8, 20, 32):
            o.append(place(tube([polaire(r + 1.5, t, z) for t in np.linspace(0, TAU, 17)], [2] * 17, 5, M["gris"]), (x, y, zd + 6)))
    for i, (x, y, r) in enumerate(((112, -178, 14), (138, -172, 11), (122, -156, 12))):
        vase(o, (x, y, zd + 6), r * 2.6, r, 5995 + i, "saum")
    for i in range(14):                                      # croutes de sel et roseaux au pied
        a = g.uniform(0, TAU)
        r = g.uniform(60, 180)
        s = g.uniform(30, 62)
        o.append(place(caillou(s * 1.4, s, 14, 6000 + i, "sel" if i % 3 else "saum", 12, 3), (math.cos(a) * r, math.sin(a) * r, 1), (g.normal() * 6, g.normal() * 6, 0)))
    livre(o, "Pilotis", (420, 420, 430), 13000, 2048, pl, dist=1240, cible=(0, 0, 170), touche=3.0, maille=2.6)


# ================================================================== Lys-Profonde : la cite noyee
def branches(S, p, d, L, r, g, prof, plat=1.0):
    p, d = np.asarray(p, float), np.asarray(d, float)
    d = d / np.linalg.norm(d)
    q = p + d * L + g.normal(0, L * .07, 3)
    S.append(([p - d * r * .5, (p + q) / 2 + g.normal(0, L * .10, 3), q], [r * 1.08, r * .84, r * (.84 if prof else .66)], None if prof else q))
    if prof:
        for k in range(2 + int(g.random() < .6)):
            branches(S, q, d + g.normal(0, .62, 3) * (plat, 1, 1) + (0, 0, .24), L * g.uniform(.60, .90), r * g.uniform(.70, .80), g, prof - 1, plat)


def branche_corail(o, p, d, L, r, seed, mat, prof=3, plat=1.0):
    """Corail branchu sculpte d'un bloc : fourches fondues, polypes en grain, bouts pales."""
    g = rng(seed)
    S = []
    branches(S, p, d, L, r, g, prof, plat)
    F = [limb(a, b, 7) for a, b, _ in S]
    h = float(np.clip(r / 8, .95, 1.6))
    v = Vol(np.min([f[1] for f in F], 0) - 5, np.max([f[2] for f in F], 0) + 5, h)
    for f in F:
        v.add(f, r * .30)
    q = v.mesh(v.D, M[mat], 26000)
    P, Nn = getV(q), getN(q)
    b = fbm(P / (r * .42), 2, seed, ridged=True)
    setV(q, P + Nn * ((b - .5) * r * .17 + fbm(P / (r * 1.6), 3, seed + 1) * r * .16)[:, None])
    T = np.array([c for *_, c in S if c is not None])
    dt = np.sqrt(((P[:, None] - T[None]) ** 2).sum(-1)).min(1)
    set_col(q, "tint", np.clip(.10 + .85 * np.exp(-(dt / (r * 1.5)) ** 2) + .34 * (b - .5), 0, 1).astype(np.float32))
    o.append(net(q, 50))


def eventail(o, p, R, a, seed, mat):
    """Gorgone : eventail de rameaux fins qui fourchent, voile troue entre eux, face a l'angle a."""
    g = rng(seed)
    L = []

    def rameau(q, t, l, r, n):
        b = q + np.array((g.normal() * 1.5, math.sin(t) * l, math.cos(t) * l))
        L.append(tube(echine([q, (q + b) / 2 + (g.normal(), math.cos(t) * g.normal() * l * .10, 0), b], 7), np.linspace(r, r * .72, 7), 6, M[mat]))
        if n:
            for e in (-.34, .30) if g.random() < .72 else (-.40, 0.02, .38):
                rameau(b, t + e + g.normal() * .10, l * g.uniform(.72, .98), r * .72, n - 1)
    for t in (-.62, -.05, .55):
        rameau(np.array((0, 0, -5.0)), t, R * .34, R * .050, 3)
    P = np.concatenate([getV(q) for q in L])
    b = np.hypot(P[:, 1], P[:, 2]).max()
    V, F, m, k = [(0, 0, 0)], [], 9, 40
    for j in range(1, m + 1):
        for i in range(k + 1):
            t = -1.10 + 2.2 * i / k
            r = b * .88 * j / m * (1 - .12 * abs(t)) * (1 + .07 * math.sin(i * 1.3 + seed) + .05 * math.sin(i * 2.9))
            V.append((g.normal() * .5 + 2 * math.sin(t * 3 + j * .4), math.sin(t) * r, math.cos(t) * r))
    F = [(1 + (j - 1) * (k + 1) + i, 1 + j * (k + 1) + i, 2 + j * (k + 1) + i, 2 + (j - 1) * (k + 1) + i) for j in range(1, m) for i in range(k) if g.random() > .10 + .22 * (j > m - 3)]
    q = mesh("voile", V, F, M[mat], False)
    apply_mod(q, "SOLIDIFY", thickness=1.8)
    L.append(teinte(q, .06))
    s = R / b
    o += pose(L, p, (0, 0, math.degrees(a)), (1, s, s))


def eponge(o, p, r, h, seed, mat="corail2", lueur="onde"):
    """Eponge en tuyau : cotes noueuses, bord rogne, fond qui luit."""
    g = rng(seed)
    K = echine([(r * .58, 0, -6), (r * .70, 0, h * .25), (r * .84, 0, h * .55), (r * 1.06, 0, h * .90), (r * 1.02, 0, h)], 34)
    K = [(a, c) for a, _, c in K] + [(r * .80, h * .985), (r * .66, h * .86), (r * .56, h * .66), (.01, h * .62)]
    q = lathe(K, 46, M[mat])
    P = getV(q)
    a = np.arctan2(P[:, 1], P[:, 0])
    k = 1 + .075 * np.abs(np.sin(a * 4 + P[:, 2] / h * 2.6 + seed)) - .05 + .16 * fbm(P / (r * 1.1), 3, seed) + .07 * (fbm(P / (r * .26), 2, seed + 1, ridged=True) - .5)
    P[:, :2] *= k[:, None]
    P[:, :2] += np.array((g.normal() * 7, g.normal() * 7)) * np.sin(np.clip(P[:, 2:3] / h, 0, 1) * 2.2)
    P[:, 2] += (P[:, 2] > h * .8) * r * .22 * np.sin(a * 2 + seed) * np.clip((P[:, 2] - h * .8) / (h * .2), 0, 1)
    c = P[P[:, 2] > h * .9][:, :2].mean(0)
    setV(q, P)
    set_col(q, "tint", np.clip(.02 + .55 * np.clip(P[:, 2] / h, 0, 1) ** 2 + .4 * (k - 1), 0, 1).astype(np.float32))
    t = (g.normal() * 8, g.normal() * 8, 0)
    o.append(place(q, p, t))
    o.append(place(place(lathe([(.01, 0), (r * .66, 0), (r * .2, r * .10), (.01, r * .12)], 16, M[lueur]), (c[0], c[1], h * .70)), p, t))


def corail(v):
    """Massifs de corail : 200 x 200 x 180. 0 : corail branchu rose et gorgones. 1 : eponges luisantes, cerveau de corail, gorgone violette."""
    debut()
    g = rng(6200 + v)
    o = []
    for i, (x, y, s, h) in enumerate(((0, 0, 130, 70), (46, -40, 80, 46), (-48, 40, 84, 50), (44, 48, 66, 36), (-56, -36, 70, 40))):
        o.append(place(caillou(s * 1.05, s, h, 6201 + i + v * 9, "noyes" if i % 2 else "noye", 14, 4), (x, y, h * .2 - 6), (0, 0, g.uniform(0, 90))))
    o.append(place(caillou(128, 118, 56, 6225 + v, "noyes", 14, 4), (0, 0, -18)))                                       # assise enterree
    if v == 0:
        for i, (x, y, dx, dy, L, r, n) in enumerate(((0, 4, .05, .1, 62, 14, 3), (32, -26, .5, -.4, 42, 10, 2), (-34, 34, -.5, .5, 46, 10.5, 2), (28, 38, .45, .5, 36, 9, 2), (-38, -30, -.5, -.5, 40, 9.5, 2))):
            branche_corail(o, (x, y, 24), (dx, dy, 1), L, r, 6230 + i, "corail" if i != 3 else "corail2", n)
        eventail(o, (30, -52, 18), 66, .35, 6260, "corail2")
        eventail(o, (-22, 60, 16), 54, -.4, 6261, "corail2")
    else:
        for i, (x, y, r, h) in enumerate(((-8, 14, 24, 142), (24, 32, 18, 104), (-42, 26, 17, 92), (0, 52, 15, 70), (-34, -10, 15, 66), (50, 14, 12, 52))):
            eponge(o, (x, y, 22), r, h, 6270 + i)
        q = place(ico(5, M["corail"]), (34, -38, 34), s=(46, 44, 36))      # cerveau : sillons
        P, Nn = getV(q), getN(q)
        f = fbm(P / 15, 2, 6280, ridged=True)
        setV(q, P + Nn * (np.clip(f - .55, -.3, .3) * 15)[:, None])
        set_col(q, "tint", np.clip(.9 * f - .1, 0, 1).astype(np.float32))
        o.append(q)
        eventail(o, (-50, -44, 16), 78, .5, 6281, "corail2")
        branche_corail(o, (58, 52, 16), (.3, .4, 1), 24, 8, 6282, "corail", 2)
    for i in range(12):                                      # algues et petites anemones
        a = g.uniform(0, TAU)
        r = g.uniform(58, 88)
        if i % 3 == 0:
            for k in range(9):
                t = k * TAU / 9
                o.append(teinte(tube([polaire(r, a, 6) + polaire(3, t, 0), polaire(r, a, 14) + polaire(9, t, 0), polaire(r, a, 23) + polaire(8 + g.normal() * 2, t + .3, 0)], [2.4, 1.9, 1.3], 5, M["onde" if v and k % 3 == 0 else "corail2" if v else "corail"]), .7))
        else:
            S = echine([polaire(r - 6, a, -34), polaire(r + 3, a + .06, 8), polaire(r + 4, a + .06, 30), polaire(r - 2, a - .05, 50 + g.uniform(0, 22))], 11)
            o.append(latte(S, 6.5, 2.2, 6300 + i, "algue", (-math.sin(a), math.cos(a), 0), usure=.6))
    livre(o, "Corail%d" % v, (200, 200, 180), 3900, 1024, (), dist=640, cible=(0, 0, 66), touche=1.9, maille=1.7, lisse=1)


def fut_noye(R, h, seed, mat="noye", can=14):
    q = tambour(R, h, seed, "st", can, .10)
    q.data.materials[0] = M[mat]
    return q


def coquille(o, p, R, rz, seed, mat="noye", ry=0.0, n=11, ep=9.0):
    """Coquille saint-jacques sculptee, dressee face vers +X, charniere en bas."""
    V, F, k, m = [], [], n * 4, 9
    for j in range(m + 1):
        for i in range(k + 1):
            t = -1.22 + 2.44 * i / k
            r = R * (j / m) * (1 - .10 * abs(t) ** 2) * (1 + .035 * math.cos(i / 4 * TAU) * (j / m))
            V.append((R * .30 * (1 - (j / m) ** 2) + 3.6 * R / 40 * math.cos(i / 4 * TAU) * (j / m), math.sin(t) * r, math.cos(t) * r))
    F = [(j * (k + 1) + i, (j + 1) * (k + 1) + i, (j + 1) * (k + 1) + i + 1, j * (k + 1) + i + 1) for j in range(m) for i in range(k)]
    q = mesh("coquille", V, F, M[mat], True)
    apply_mod(q, "SOLIDIFY", thickness=ep)
    o.append(teinte(place(q, p, (0, ry, rz)), rng(seed).uniform(.4, .9)))


def colonnade():
    """Colonnade noyee de Lys-Profonde : 330 x 740 x 400. Quatre futs, entablement rompu, coquilles, coraux, lampes d'onde."""
    debut()
    g = rng(6500)
    o, pl = [], []
    for k, (a, z0, h, w) in enumerate(((158, -40, 60, 96), (128, 20, 22, 84), (102, 42, 20, 80))):
        b = 364 - k * 24
        for c in range(4):
            L = []
            W = 2 * b if c % 2 == 0 else 2 * a
            rangee(L, 0, 0, W, z0, h, 66, w, 6501 + k * 9 + c, ("noyes", "noye", "noyes") if k == 0 else ("noye", "noyes", "noye"), 1.3, 6, 2.0)
            o += cote(L, c, (-a, a, -b, b, 0))
        o.append(place(taille(2 * a - 40, 2 * b - 40, h - 2, 6530 + k, M["noyes"], 14, 3, 0), (0, 0, z0)))
    zt = 62
    Y_ = (-246, -82, 82, 246)
    hts = (182, 182, 84, 182)
    for i, (y, h) in enumerate(zip(Y_, hts)):
        bl(o, 92, 92, 14, 6540 + i, "noye", (0, y, zt - 2), n=9, b=4)
        o.append(place(lathe([(.01, 0), (40, 0), (43, 5), (40, 11), (35, 13), (36, 18), (33, 21), (.01, 21)], 28, M["noye"]), (0, y, zt + 11)))
        q = fut_noye(31, h, 6550 + i)
        if i == 2:
            rabot(q, brisure(h - 18, 24, 6551, 32, 6))
        o.append(place(q, (0, y, zt + 30), (0, 0, 17 * i)))
        o.append(place(lathe([(30, 0), (35, 2), (35, 8), (30, 10)], 28, M["laiton"], cap=False), (0, y, zt + 46)))
        if i != 2:                                           # chapiteau : corolle de quatre coquilles
            z = zt + 30 + h
            o.append(place(lathe([(.01, -6), (32, -6), (35, 0), (34, 8), (44, 30), (.01, 30)], 24, M["noye"]), (0, y, z)))
            L = []
            for k in range(4):
                coquille(L, (27, 0, 0), 30, 0, 6560 + i * 4 + k, "noye", 14, 7, 6)
                pose(L[-1:], (0, 0, 0), (0, 0, 90 * k))
            o += pose(L, (0, y, z - 2))
            bl(o, 98, 98, 14, 6580 + i, "noye", (0, y, z + 27), n=9, b=4, casse=1.8)
    za = zt + 30 + 182 + 40
    for i, (a, b, t, dz) in enumerate(((-346, -164, 0, 0), (-163, -30, 2.4, -3), (166, 344, 0, 0))):      # architraves
        q = bloc(84, b - a, 34, 6590 + i, "noye", 16, 5, 2.6, 1.0)
        o.append(place(q, (0, (a + b) / 2, za + dz), (t, 0, 0)))
        q = bloc(100, b - a + (10 if i != 1 else -20), 17, 6595 + i, "noyes", 16, 5, 2.4)
        o.append(place(q, (0, (a + b) / 2, za + 33 + dz), (t, 0, 0)))
        for k in range(int((b - a) / 40)):                   # triglyphes de nacre, dans la texture
            pl.append(ecailles([(43.6 * s, a + 24 + k * 40 + e, za + 16) for e in (-7, 0, 7) for s in (1,)], YY, ZZ, 4.4, 22, 4, 6600 + i * 9 + k, "st", jeu=.02))
    coquille(o, (-6, -250, za + 46), 46, 0, 6620, "noye", -6, 11, 11)
    q = bloc(78, 128, 34, 6630, "noye", 14, 5, 2.8, 1.0)       # morceau tombe
    o.append(place(q, (96, 66, 38), (-9, 34, 24)))
    q = fut_noye(30, 74, 6631)
    o.append(place(q, (106, 178, 32), (88, 0, 62)))
    for s, y in ((1, -164), (1, 0), (1, 164)):               # lampes d'onde entre les futs
        L = [lathe([(.01, 0), (22, 0), (18, 8), (12, 14), (12, 30), (24, 40), (27, 46), (20, 46), (.01, 40)], 12, M["laiton"], smooth=False), teinte(place(ico(3, M["onde"]), (0, 0, 60), s=(20, 20, 19)), .6)]
        for k in range(4):
            L.append(tube([polaire(26, TAU * k / 4, 42), polaire(25, TAU * k / 4, 62), polaire(13, TAU * k / 4, 80), polaire(2, TAU * k / 4, 85)], [3.2] * 4, 6, M["laiton"]))
        if y != 0 or True:
            o += pose(L, (-34 if y == 0 else 0, y, zt - 2))
    for i, (x, y, z, m) in enumerate(((118, -250, 40, "corail"), (-60, 300, 60, "corail"), (60, 90, 62, "corail2"), (134, 300, 18, "corail"), (-20, 84, 168, "corail"), (120, -60, 40, "corail2"))):
        for k in range(3):
            branche_corail(o, (x + g.normal() * 6, y + g.normal() * 6, z), (g.normal() * .5, g.normal() * .5, 1), g.uniform(17, 27), g.uniform(5.4, 7.5), 6650 + i * 5 + k, m, 2)
    eventail(o, (126, 252, 40), 58, .3, 6680, "corail2")
    eventail(o, (40, -330, 60), 48, -.5, 6681, "corail2")
    pe = Peau([q for q in o if len(q.data.polygons) < 26000])
    for i, (x, y, z, d, L) in enumerate(((30, -240, 300, (.3, .1, -1), 230), (36, -100, 340, (.4, .1, -.9), 200), (30, 230, 330, (.3, -.2, -1), 250), (-20, 250, 350, (.4, .5, .1), 190), (60, -200, 60, (1, .2, -.3), 160))):
        rampant(o, pl, pe, (x, y, z), d, L, 6690 + i, 14, .85, 3, "algue", "algue", .2, .25)
    for i in range(26):                                      # algues longues
        x, y = g.uniform(84, 156) * (1 if i % 4 else -1), g.uniform(-350, 350)
        z = 18 if abs(x) > 130 else 40
        S = echine([(x, y, z), (x + g.normal() * 6, y + g.normal() * 6, z + 24), (x + g.normal() * 8, y + g.normal() * 8, z + g.uniform(40, 74))], 8)
        if x > 0 and -8 < y < 226:                          # pas a travers la dalle et le fut tombes
            continue
        o.append(latte(S, 10, 2.6, 6700 + i, "algue", (g.normal(), g.normal(), 0), usure=.6))
    livre(o, "Colonnade", (330, 740, 400), 13000, 2048, pl, dist=1320, cible=(0, 0, 150), touche=3.0, maille=2.8, saillie=11.0)


def templenoye():
    """Temple noye de Lys-Profonde : 740 x 740 x 520. Rotonde enfoncee de travers, dome-coquille creve, eau lumineuse au dedans, coraux."""
    debut()
    g = rng(6900)
    o, pl = [], []
    ecart = lambda a, b: abs((a - b + math.pi) % TAU - math.pi)
    # Emmarchement carre aux angles rompus
    for k, (b, z0, h) in enumerate(((364, -40, 58), (330, 18, 22), (296, 40, 20))):
        for c in range(4):
            L = []
            rangee(L, 0, 0, 2 * b, z0, h, 74, 104, 6901 + k * 9 + c, ("noyes", "noye", "noyes"), 1.4, 6, 2.2, (0,) if (k == 0 and c == 1) else ())
            o += cote(L, c, (-b, b, -b, b, 0))
        o.append(place(taille(2 * b - 60, 2 * b - 60, h - 2, 6935 + k, M["noyes"], 14, 3, 0), (0, 0, z0)))
    L = []                                                   # la rotonde, posee de travers ensuite
    R = 236
    anneau(L, R - 40, 64, 24, 0, 22, ("noye", "noyes", "noye"), 6940, 1.6, 1.3, 7)
    n = 10
    for i in range(n):
        a = TAU * (i + .5) / n
        casse = i in (1,)
        h = 158
        p = polaire(R - 12, a, 22)
        L.append(place(lathe([(.01, 0), (31, 0), (33, 5), (30, 10), (26, 12), (.01, 12)], 22, M["noye"]), p))
        q = fut_noye(23, h if not casse else 88, 6960 + i, "noye", 11)
        if casse:
            rabot(q, brisure(70, 20, 6961, 24, 5))
        L.append(place(q, p + (0, 0, 10), (0, 0, math.degrees(a))))
        if not casse:
            L.append(place(lathe([(.01, -4), (24, -4), (26, 0), (25, 5), (36, 20), (37, 27), (.01, 27)], 20, M["laiton" if i % 5 == 3 else "noye"]), p + (0, 0, h + 6)))
    # Mur du fond et niche : statue de la Maree
    for i in range(7):
        a = math.pi + (i - 3) * .30
        for k in range(4):
            L.append(place(bloc(30, 58, 41, 6980 + i * 4 + k, ("noyes", "noye")[(i + k) % 2], 6, 4, 1.4), polaire(R - 64, a, 20 + k * 41), (0, 0, math.degrees(a))))
    ze = 22 + 158 + 34
    av = lambda a: ecart(a, .62) < .50                       # breche vers l'avant
    for i in range(24):                                      # entablement circulaire
        a0, a1 = i * 15, (i + 1) * 15
        if av(math.radians(a0 + 7.5)) and i in (1, 2, 3):
            continue
        L.append(KC.A_.courbe(R - 44, R + 24, a0, a1, ze - 2, ze + 32, ("noye", "noyes", "noye")[i % 3], 7010 + i, 9, 4.5, 1.2, 1.4))
        L.append(KC.A_.courbe(R - 40, R + 36, a0 + 7, a1 + 7, ze + 32, ze + 48, ("noyes", "noye")[i % 2], 7040 + i, 9, 4.5, 1.2, 1.0))
    # Dome-coquille a cotes
    zd, Hd, Rd = ze + 46, 168, R + 6
    m, k = 30, 144
    A = np.arange(k + 1) / k * TAU
    T = np.linspace(0, 1, m + 1)
    V = []
    for t in T:
        r = Rd * math.cos(t * math.pi / 2) ** .82
        z = zd + Hd * math.sin(t * math.pi / 2) ** .95
        c = 1 + (.055 * np.abs(np.cos(A * 9)) ** .7 - .03) * (1 - t ** 4)
        V.append(np.stack([np.cos(A) * r * c, np.sin(A) * r * c, np.full(k + 1, z)], 1))
    V = np.array(V)
    bord = lambda a, t: ecart(a, .55) * (1.15 + .5 * t) + .20 * abs(t - .28) + .10 * fbm(np.array([[a * 3.1, t * 5.0, 2.0]]), 3, 3)[0] < .56 + .05 * math.sin(a * 23)
    F, trou = [], np.zeros((m, k), bool)
    for j in range(m):
        for i in range(k):
            trou[j, i] = t_ = bord((A[i] + A[i + 1]) / 2, (T[j] + T[j + 1]) / 2)
            if not t_:
                F.append((j * (k + 1) + i, j * (k + 1) + i + 1, (j + 1) * (k + 1) + i + 1, (j + 1) * (k + 1) + i))
    q = mesh("dome", V.reshape(-1, 3), F, M["noye"], True)
    b = bmesh.new()
    b.from_mesh(q.data)
    bmesh.ops.remove_doubles(b, verts=b.verts[:], dist=.05)
    b.to_mesh(q.data)
    b.free()
    P = getV(q)
    a = np.arctan2(P[:, 1], P[:, 0])
    set_col(q, "tint", np.clip(.30 + .55 * np.abs(np.cos(a * 9)) + .25 * fbm(P / 40, 3, 5), 0, 1).astype(np.float32))
    apply_mod(q, "SOLIDIFY", thickness=17.0, offset=-1)
    L.append(net(q, 40))
    for j, z in enumerate((zd - 2,)):
        L.append(tube([polaire(Rd + 8, t, z + 5) for t in np.linspace(.62 + .52, .62 + TAU - .52, 70)], [8] * 70, 8, M["laiton"]))
    L.append(place(lathe([(50, -10), (52, 0), (40, 8), (26, 12), (22, 24), (30, 32), (26, 42), (10, 54), (.01, 56)], 16, M["laiton"], smooth=False), (0, 0, zd + Hd - 8)))
    # Coeur : bassin d'onde, perle geante
    L.append(place(lathe([(.01, 0), (74, 0), (74, 12), (62, 16), (52, 34), (66, 44), (92, 52), (96, 60), (86, 60), (.01, 46)], 26, M["noye"]), (0, 0, 8)))
    L.append(place(lathe([(.01, 0), (88, 0), (50, 5), (.01, 7)], 30, M["onde"]), (0, 0, 60)))
    L.append(teinte(place(ico(4, M["onde"]), (0, 0, 102), s=44), .85))
    for i in range(3):
        coquille(L, polaire(46, .55 + i * TAU / 3, 60), 62, math.degrees(.55 + i * TAU / 3), 7090 + i, "noye", 26, 9, 7)
    o += pose([q for q in L if q], (-14, -6, 56), (-3.2, 4.4, 0))
    o.append(place(lathe([(.01, 0), (R - 40, 0), (R - 40, 24), (.01, 24)], 48, M["onde"], smooth=False), (-14, -6, 41)))      # eau de niveau dans la rotonde penchee
    # Escalier vers +X, debris du dome
    for i in range(4):
        bl(o, 50, 170 - i * 8, 40, 7100 + i, ("noyes", "noye")[i % 2], (338 - i * 32, 0, -14 + i * 15), (0, 0, g.normal()), n=9, b=4, casse=1.8)
    for i, (a, r, s) in enumerate(((.62, 296, 92), (.40, 318, 66), (.82, 322, 70), (.70, 250, 60), (.98, 300, 48), (.28, 270, 44))):
        P = []
        for q in range(7):
            t = q * TAU / 7 + g.normal() * .15
            P += [(math.cos(t) * s * .62, math.sin(t) * s * .5, 9 - 6 * (q % 2)), (math.cos(t) * s * .58, math.sin(t) * s * .46, -9)]
        q = coin(o, P, "noye", g.uniform(.4, .9))
        apply_mod(q, "BEVEL", width=2.0, segments=1, limit_method="ANGLE")
        place(q, polaire(r, a, 58 if r < 300 else 44), (g.uniform(-26, 26), g.uniform(-34, 20), g.uniform(0, 180)))
    # Coraux, algues, coquillages
    for i, (a, r, z, m, s) in enumerate(((-.62, 310, 40, "corail", 1.3), (1.4, 318, 38, "corail", 1.2), (-1.35, 300, 58, "corail2", 1.1), (2.4, 330, 38, "corail", 1.3), (.18, 322, 40, "corail2", .9), (-2.4, 330, 38, "corail", 1.2), (1.02, 344, 16, "corail2", 1.0))):
        for k in range(3):
            branche_corail(o, polaire(r + g.normal() * 9, a + g.normal() * .03, z), (g.normal() * .5, g.normal() * .5, 1), g.uniform(20, 32) * s, g.uniform(6, 8.4) * s, 7120 + i * 5 + k, m, 2)
    for i, (a, r, R_) in enumerate(((-.42, 330, 62), (-.95, 336, 72), (1.7, 330, 64))):
        eventail(o, polaire(r, a, 26), R_, a * .5, 7160 + i, "corail2")
    pe = Peau([q for q in o if len(q.data.polygons) < 12000])
    for i in range(9):
        a = (-.9, -.3, 1.3, 1.7, 2.3, -1.5, -2.2, .05, 3.0)[i]
        rampant(o, pl, pe, polaire(200, a, 400), polaire(1, a, -.6), 330, 7170 + i, 20, .8, 4.4, "algue", "algue", .18, .22)
    for i in range(40):
        a, r = g.uniform(0, TAU), g.uniform(300, 356)
        z = 16 if r > 334 else 36
        if ecart(a, 0) < .28:
            continue
        S = echine([polaire(r, a, z), polaire(r + g.normal() * 6, a, z + 26), polaire(r + g.normal() * 9, a + g.normal() * .03, z + g.uniform(46, 90))], 8)
        o.append(latte(S, 13, 3.0, 7190 + i, "algue", (g.normal(), g.normal(), 0), usure=.6))
    livre(o, "TempleNoye", (740, 740, 520), 20000, 2048, pl, dist=1560, cible=(0, 0, 190), touche=3.6)


# ================================================================== L'Envers : le monde a l'envers
def eclats_flottants(o, n, zone, seed, k=(8, 24)):
    g = rng(seed)
    for i in range(n):
        s = g.uniform(*k)
        o.append(place(caillou(s * 1.2, s, s * 1.3, seed + i, "envers", 12, 2), (g.uniform(*zone[0]), g.uniform(*zone[1]), g.uniform(*zone[2])), tuple(g.uniform(-60, 60, 3))))


def rocflottant(v):
    """Rochers de l'Envers qui flottent a 60 du sol : diametre 420, haut 380, bas pointu. 0 : arbre mort pousse par-dessous. 1 : tour en ruine suspendue a l'envers."""
    debut()
    g = rng(7300 + v)
    o, pl = [], []
    vv = Vol((-200, -200, 54), (200, 200, 372), 3.0)
    x, y, z = vv.X, vv.Y, vv.Z
    A_ = np.arctan2(y, x)
    r = np.sqrt(x * x + y * y)
    zs = 262 if v == 0 else 312                              # niveau du dessus
    pr = np.interp(vv.ax[2], 60 + (zs - 54) * np.array((0, .14, .35, .60, .82, .97, 1.03)), (4, 34, 74, 122, 164, 186, 178) if v == 0 else (10, 40, 66, 108, 158, 188, 180))[None, None, :]
    bos = 1 + .10 * np.cos(A_ * 3 + 1 + v) + .07 * np.cos(A_ * 5 + z / 40) + .05 * np.cos(A_ * 8 - z / 26 + v)
    F = r - pr * bos
    G2 = np.stack(np.meshgrid(vv.ax[0] / 40, vv.ax[1] / 40, indexing="ij"), -1).reshape(-1, 2)
    n1 = fbm(np.concatenate([G2, np.full((len(G2), 1), v * 5.0)], 1), 3, 7301 + v).reshape(len(vv.ax[0]), len(vv.ax[1]))[..., None]
    F = F + 15 * np.abs(((np.arctan2(y, x) * 15 / TAU + z / 900 + .3 * np.sin(np.arctan2(y, x) * 3)) % 1) - .5) ** 1.6 * 2 - 2 + 5 * np.floor(z / 46 + np.sin(np.floor(np.arctan2(y, x) * 15 / TAU + z / 900 + .3 * np.sin(np.arctan2(y, x) * 3)) * 2.3)) % 2 - 2     # colonnes de basalte en marches
    F = np.maximum(F, z - zs - n1 * 8)
    if v:                                                    # le bloc est fendu en deux
        f = np.abs(y + 26 + 22 * np.sin(x / 48) + 10 * np.sin(z / 31)) - 7
        F = np.maximum(F, -f)
    q = sculpte(vv, F, "envers", 7302 + v, 90000, 1.5, 22, .4)
    facette(q, 7303 + v, 46, (.10, 2.2), .55)
    P, Nn = getV(q), getN(q)
    set_col(q, "tint", np.clip(.30 + .5 * fbm(P / 50, 3, 9) + .45 * np.clip(Nn[:, 2], 0, 1), 0, 1).astype(np.float32))
    o.append(net(q, 24))
    pe = Peau([q])
    if v:
        o.append(place(taille(300, 11, 192, 7310, M["violet"], 24, 1, 0), (0, -26, 96)))
        P = getV(o[-1])
        P[:, 1] += -22 * np.sin(P[:, 0] / 48) - 10 * np.sin(P[:, 2] / 31)
        w = np.interp(P[:, 2], (90, 150, 214, 270, 306), (.12, .36, .62, .84, .90))
        P[:, 0] *= w
        setV(o[-1], P)
    # Fissures qui luisent, cristaux qui poussent vers le bas
    for i in range(7):
        a, lg = i * TAU / 7 + g.normal() * .2, g.uniform(90, 150)
        P = []
        for t in np.linspace(0, 1, 12):
            zz = zs - 20 - t * lg
            p, n = pe.pres(polaire(230, a + .10 * math.sin(t * 7 + i), zz))
            if not P or np.linalg.norm(p - n - P[-1]) > 3:
                P.append(p - n * 1.0)
        if len(P) > 3:
            o.append(tube(np.array(P), 4.6 * np.sin(np.linspace(.2, math.pi - .1, len(P))) ** .7, 6, M["violet"]))
    for i in range(16):
        a, zz = g.uniform(0, TAU), g.uniform(105, zs - 50)
        p, n = pe.pres(polaire(230, a, zz))
        d = n * .8 + np.array((0, 0, -.75)) + g.normal(0, .2, 3)
        o.append(aiguille(p - n * 5, g.uniform(8, 15), g.uniform(34, 66), 7320 + i, tuple(d), "violet" if i % 3 else "envers", 6))
    if v == 0:                                               # arbre mort dessus, racines qui pendent
        T = echine([(-34, 6, 236), (-38, 8, 274), (-12, -4, 312), (4, 2, 340)], 24)
        o.append(racine(T, np.linspace(30, 13, 24), 7350, "ecorce", .01, 1.2))
        for i in range(6):                                   # racines qui agrippent le rocher
            a = i * TAU / 6 + .2
            o.append(racine(echine([(-36, 7, 268), np.array((-36, 7, 258)) + polaire(34, a, 0), np.array((-36, 7, 248)) + polaire(72, a + .2, 0)], 12), np.linspace(15, 5, 12), 7346 + i, "ecorce", .01, 1.4))
        for i in range(6):
            a = i * 1.1 + .3
            L = g.uniform(70, 112)
            p = T[-1 - (i * 2) % 9]
            S = echine([p, p + polaire(L * .45, a, 22), p + polaire(L * .8, a + .35, 26 + 10 * (i % 2)), p + polaire(L, a + .5, 8 + 24 * (i % 2))], 18)
            S[:, 2] = np.minimum(S[:, 2], 370)
            o.append(racine(S, np.linspace(10, 2.4, 18), 7352 + i, "ecorce", .01, 1.3))
            q = S[9]
            o.append(racine(echine([q, q + polaire(26, a - .8, 12), q + polaire(44, a - 1.1, 6)], 10), np.linspace(5, 1.8, 10), 7390 + i, "ecorce", .01, 1.5))
        for i in range(8):
            a = i * TAU / 8 + g.normal() * .2
            p, _ = pe.pres(polaire(220, a, 205))
            o.append(racine(echine([p * (.9, .9, 1), p + polaire(14, a, -40), p + polaire(4, a + .1, -84) * (1, 1, 1), p * (.8, .8, 1) + (0, 0, -g.uniform(96, 124))], 18), np.linspace(8, 2.4, 18), 7360 + i, "root", .01, 1.6))
        bl(o, 70, 62, 40, 7370, "envers", (84, 64, 252), (6, -4, 20), n=8, b=5, casse=2)
        bl(o, 54, 48, 30, 7371, "envers", (76, -84, 252), (-4, 6, 50), n=8, b=5, casse=2)
    else:                                                    # tour pendue : murs, creneaux vers le bas, fenetres
        L = []
        pf = lambda q: 66 - 6 * q / 120
        rond(L, pf, 0, 118, 7380, "envers", 19, 34, 13, lambda a, q: (abs((a - .3 + math.pi) % TAU - math.pi) < .20 or abs((a - 2.4 + math.pi) % TAU - math.pi) < .20) and 40 < q < 86, None, .04, None, .05, noyau="void", ch=.2)
        for a in (.3, 2.4):
            L.append(place(taille(6, 30, 52, 7381, M["violet"], 4, 1, 0), polaire(47, a, 38), (0, 0, math.degrees(a))))
        for i in range(8):
            if i not in (2, 5):
                L.append(place(bloc(22, 30, 28, 7385 + i, "envers", 7, 4, 1.4), polaire(58, i * TAU / 8, 114), (0, 0, i * 45)))
        for q in L:
            P = getV(q) * (1, 1, -1)
            setV(q, P)
            q.data.flip_normals()
        o += pose([q for q in L], (34, 40, 204), (6, -5, 0))
        for i in range(7):                                   # dalles d'un dallage brise dessus
            a = i * TAU / 7
            bl(o, g.uniform(50, 74), g.uniform(50, 70), 18, 7400 + i, "envers", (math.cos(a) * 96, math.sin(a) * 96 + 10, 312 + g.uniform(-3, 5)), (g.normal() * 6, g.normal() * 6, g.uniform(0, 90)), n=7, b=4, casse=2)
        bl(o, 46, 46, 60, 7410, "envers", (-86, 74, 312), (3, -5, 24), n=9, b=5, casse=2.2)
        o.append(aiguille((40, 60, 312), 17, 68, 7411, (.2, .1, 1), "violet", 6))
        o.append(aiguille((58, 74, 312), 11, 42, 7412, (.5, .3, 1), "violet", 6))
    eclats_flottants(o, 5, ((-186, -120), (60, 160), (96, 210)), 7420, (13, 26))
    eclats_flottants(o, 6, ((110, 186), (-150, 100), (70, 190)), 7430, (13, 28))
    for i in range(14):
        a, r_ = g.uniform(0, TAU), 160 * math.sqrt(g.random())
        s = g.uniform(12, 34)
        o.append(place(caillou(s * 1.3, s, s * .7, 7440 + i, "envers", 12, 2), (*polaire(r_, a)[:2], zs + 1), tuple(g.uniform(-25, 25, 3))))
    livre(o, "RocFlottant%d" % v, (420, 420, 380), 3900, 1024, pl, dist=1120, cible=(0, 0, 200), touche=3.0, maille=3.0, dessous=True, lisse=1)


def faille():
    """Faille de l'Envers : 200 x 520 x 560. Arche brisee face a +X, tendue d'un autre ciel, eclats en suspension, trois points de fil de la Tisseuse."""
    debut()
    g = rng(7600)
    o, pl = [], []
    a_, b_ = 208, 468                                        # demi-axes de la ligne moyenne
    n = 15
    zc = 40
    T = np.linspace(-.10, math.pi + .10, n + 1)
    pt = lambda t, k=1.0: np.array((0, math.cos(t) * a_ * k, zc + math.sin(t) * b_ * k))
    for i in range(n):
        t = (T[i] + T[i + 1]) / 2
        if i in (5, 6):                                      # la clef manque : l'arche est rompue
            continue
        p, q = pt(T[i]), pt(T[i + 1])
        d = q - p
        L = np.linalg.norm(d)
        w = 88 if i in (0, 1, n - 1, n - 2) else 74 + g.uniform(-5, 7)
        e = 104 if i in (0, n - 1) else 86 + g.uniform(-6, 8)
        b = bloc(e, w, L + 5, 7601 + i, "envers", 13, 7, 3.0, 1.6)
        P = getV(b)
        P[:, 2] -= (P[:, 1] / w) * (T[i + 1] - T[i]) * w * .62 * np.sign(P[:, 2] - L / 2) * np.abs(P[:, 2] - L / 2) / (L / 2) * -1
        setV(b, P)
        aligne(b, p - d / L * 2.5, q + d / L * 2.5, (1, 0, 0))
        k = 0 if i not in (4, 7) else 1
        setV(b, getV(b) + np.array((g.normal() * 4, 0, (10 if k else 0))))
        o.append(b)
        if i % 2 == 0:                                       # joints qui luisent
            m = pt(T[i + 1])
            o.append(aligne(taille(70, 66, 5, 7630 + i, M["violet"], 5, 1, 0), m - d / L * 2, m + d / L, (1, 0, 0)))
    for s in (-1, 1):                                        # assises
        bl(o, 160, 122, 74, 7650 + s, "envers", (0, s * 196, -40), (0, 0, g.normal() * 4), n=11, b=8, casse=2.4)
        bl(o, 120, 104, 34, 7652 + s, "envers", (6, s * 200, 32), (0, 0, g.normal() * 5), n=10, b=7, casse=2.4)
        for i in range(4):
            q = g.uniform(30, 56)
            bl(o, q * 1.2, q, q * .8, 7655 + i + s * 5, "envers", (g.uniform(40, 80) * (1 if i % 2 else -1), s * g.uniform(110, 220), -8), tuple(g.uniform(-18, 18, 2)) + (g.uniform(0, 90),), n=6, b=5, casse=2)
    # L'autre ciel : voile a bord dechire
    k, m = 96, 14
    V, F = [], []
    for sx in (3.5, -3.5):
        for j in range(m + 1):
            for i in range(k + 1):
                t = -.10 + (math.pi + .20) * i / k
                e = (.90 + .05 * math.sin(i * 1.9)) * j / m
                if 1.12 < t < 1.66:                          # il deborde par la breche
                    e *= 1 + .16 * math.sin((t - 1.12) / .54 * math.pi) * (.7 + .5 * math.sin(i * 2.7))
                c0 = np.array((0, 0, -24.0))
                p = c0 + (pt(t, 1) - c0) * e
                p[0] = sx + 7 * math.sin(p[1] / 47) * math.sin(p[2] / 63)
                V.append(p)
    h = (m + 1) * (k + 1)
    F = [(j * (k + 1) + i, (j + 1) * (k + 1) + i, (j + 1) * (k + 1) + i + 1, j * (k + 1) + i + 1) for j in range(m) for i in range(k)]
    F += [(h + a, h + d, h + c, h + b) for a, b, c, d in F] + [(m * (k + 1) + i, h + m * (k + 1) + i, h + m * (k + 1) + i + 1, m * (k + 1) + i + 1) for i in range(k)]
    q = mesh("ciel", V, F, M["ciel"], True)
    P = getV(q)
    f = fbm(np.stack([P[:, 1] / 120, P[:, 2] / 120, 0 * P[:, 0]], 1), 4, 77)
    set_col(q, "tint", np.clip(.5 + 1.1 * f + .3 * np.sin(np.hypot(P[:, 1], P[:, 2] - 250) / 34 + np.arctan2(P[:, 2] - 250, P[:, 1]) * 2), 0, 1).astype(np.float32))
    o.append(q)
    C, S = [], []
    for i in range(80):                                      # etoiles, plus une lune noire
        t, e = g.uniform(.05, math.pi - .05), math.sqrt(g.random()) * .84
        p = pt(t, e)
        if p[2] > 20:
            for sx in (1, -1):
                C.append((sx * 6.0 + 7 * math.sin(p[1] / 47) * math.sin(p[2] / 63), p[1], p[2]))
                S.append(g.uniform(1.6, 4.0) if i % 11 else 9)
    pl.append(ecailles(C, YY + .5 * ZZ, ZZ - .5 * YY, S, S, 2.5, 7680, "spectre", jeu=.0, ch=.4))
    x0 = 7 * math.sin(-46 / 47) * math.sin(330 / 63)
    pl.append(place(lathe([(.01, -1), (52, -1), (52, 1), (.01, 1)], 32, M["void"]), (x0 + 6, -46, 330), (0, 90, 0)))
    pl.append(place(lathe([(52, -1), (59, -1), (59, 1.6), (52, 1.6)], 32, M["violet"], cap=False), (x0 + 6, -46, 330), (0, 90, 0)))
    # Eclats dans la breche et devant
    for i in range(11):
        t = g.uniform(1.10, 1.75)
        s = g.uniform(15, 40)
        p = pt(t, g.uniform(.94, 1.10))
        o.append(place(caillou(s * 1.2, s, s * 1.2, 7700 + i, "envers", 12, 3), (g.uniform(-34, 40), p[1], min(p[2], 536)), tuple(g.uniform(-60, 60, 3))))
    eclats_flottants(o, 8, ((44, 88), (-150, 160), (60, 330)), 7720, (9, 20))
    for i in range(12):                                      # cristaux au pied
        s = 1 if i % 2 else -1
        o.append(aiguille((g.uniform(24, 66) * (1 if i % 3 else -1), s * g.uniform(96, 200), 2), g.uniform(8, 15), g.uniform(36, 84), 7740 + i, (g.normal() * .3 + .2, -s * .3, 1), "violet" if i % 4 else "envers", 6))
    # Points de couture : la Tisseuse a tente de refermer la faille
    for i, (z, y0, y1) in enumerate(((196, -226, 226), (292, -206, 210), (386, -168, 176))):
        for w, sg in ((0, 1), (1, -1)):
            y = np.linspace(-1, 1, 30)
            P = np.stack([sg * (50 - 34 * (1 - y ** 6)) + 6 * sg, y * (y1 - y0) / 2 + (y0 + y1) / 2, z + (22 if sg > 0 else -14) * y - 15 * (1 - y * y)], 1)
            if sg > 0 or i == 1:
                q = []
                corde(q, P, 4.6, 7760 + i, "soie")
                o += q
        for s in (-1, 1):
            t = np.linspace(0, TAU, 21)
            c = np.array((0, y1 if s > 0 else y0, z + (22 if s > 0 else -22)))
            o.append(tube(np.stack([c[0] + np.sign(np.cos(t)) * np.abs(np.cos(t)) ** .5 * 61, c[1] - s * 6 + 0 * t, c[2] + np.sin(t) * 9], 1), [3.6] * 21, 6, M["soie"]))
    livre(o, "Faille", (200, 520, 560), 9000, 2048, pl, dist=1420, cible=(0, 0, 240), touche=3.2, maille=2.8, el=22, az=-26)


def lance(espace):
    """Comme KV.lance, mais une piece qui echoue n'arrete pas les suivantes (la trace reste dans err_*.txt, pool.ps1 dit ECHEC)."""
    import traceback
    A = sys.argv[sys.argv.index("--") + 1:]
    ESSAI[0] = "essai" in A
    for w in A:
        if w == "essai":
            continue
        try:
            espace[w]() if w in espace else espace[w[:-1]](int(w[-1]))
        except Exception:
            log("ECHEC de", w)
            traceback.print_exc()
    log("FINI")


if __name__ == "__main__":
    lance(globals())
