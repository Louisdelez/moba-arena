"""Releve dans Unreal : squelette et peau du mannequin (reference pour les champions), noms des options d'import."""
import json
import os
import struct
import array

import unreal

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Saved", "Art")


def log(*a):
    unreal.log("[MOBA] " + " ".join(str(x) for x in a))


def names(o, *keys):
    return [n for n in dir(o) if not n.startswith("_") and (not keys or any(k in n for k in keys))]


o = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
log("OPT static:", names(o, "enable", "nanite", "coll", "recomp"))
log("NANITE:", names(unreal.MeshNaniteSettings()))
log("SHAPE:", names(unreal.NaniteShapePreservation) if hasattr(unreal, "NaniteShapePreservation") else "absent")
for cls in ("GeometryScript_NewAssetUtils", "GeometryScript_BoneWeights", "GeometryScript_AssetUtils", "GeometryScript_MeshSkeletalMeshFunctions"):
    c = getattr(unreal, cls, None)
    0 and log("CLS", cls, names(c, "skel", "bone", "weight", "create", "copy_mesh") if c else "absent")
for f in ("create_new_skeletal_mesh_asset_from_mesh", "create_new_static_mesh_asset_from_mesh"):
    c = getattr(unreal.GeometryScript_NewAssetUtils, f, None)
    0 and log("DOC", f, (c.__doc__ or "").replace("\n", " ")[:700] if c else "absent")
for f in ("transfer_bone_weights_from_mesh", "set_vertex_bone_weights", "copy_bones_from_skeleton", "set_bone_weights_rigid"):
    c = getattr(unreal.GeometryScript_BoneWeights, f, None)
    0 and log("DOC", f, (c.__doc__ or "").replace("\n", " ")[:900] if c else "absent")
log("SKOPT", names(unreal.GeometryScriptCreateNewSkeletalMeshAssetOptions()) if hasattr(unreal, "GeometryScriptCreateNewSkeletalMeshAssetOptions") else "absent")
log("TWOPT", names(unreal.GeometryScriptTransferBoneWeightsOptions()) if hasattr(unreal, "GeometryScriptTransferBoneWeightsOptions") else "absent")

for who in ("Manny", "Quinn"):
    sk = unreal.EditorAssetLibrary.load_asset("/Game/Characters/Mannequins/Meshes/SKM_%s_Simple" % who)
    dm = unreal.DynamicMesh()
    r = unreal.GeometryScript_AssetUtils.copy_mesh_from_skeletal_mesh(sk, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD())
    pos = unreal.GeometryScript_MeshQueries.get_all_vertex_positions(dm, False)
    tri = unreal.GeometryScript_MeshQueries.get_all_triangle_indices(dm, False)
    pos = next(x for x in pos if isinstance(x, unreal.GeometryScriptVectorList))
    tri = next(x for x in tri if isinstance(x, unreal.GeometryScriptTriangleList))
    P = unreal.GeometryScript_List.convert_vector_list_to_array(pos)
    T = unreal.GeometryScript_List.convert_triangle_list_to_array(tri)
    with open(os.path.join(OUT, "_ref_%s.bin" % who), "wb") as f:
        f.write(struct.pack("<II", len(P), len(T)))
        f.write(array.array("f", [c for p in P for c in (p.x, p.y, p.z)]).tobytes())
        f.write(array.array("i", [c for t in T for c in (t.x, t.y, t.z)]).tobytes())
    log(who, "sommets", len(P), "triangles", len(T))
    # Os en pose de reference
    bones = {}
    try:
        res = unreal.GeometryScript_BoneWeights.get_all_bones_info(dm)
        infos = next(x for x in (res if isinstance(res, tuple) else (res,)) if not isinstance(x, (unreal.DynamicMesh, bool)))
        log('INFO', names(infos[0]))
        for b in infos:
            t = b.get_editor_property("world_transform")
            bones[str(b.get_editor_property("name"))] = dict(p=[t.translation.x, t.translation.y, t.translation.z], q=[t.rotation.x, t.rotation.y, t.rotation.z, t.rotation.w], parent=int(b.get_editor_property("parent_index")))
    except Exception as e:
        log("os:", e, names(unreal.GeometryScript_BoneWeights))
    with open(os.path.join(OUT, "_bones_%s.json" % who), "w") as f:
        json.dump(bones, f)
    log(who, "os", len(bones))
log("TERMINE")


def run():
    pass

