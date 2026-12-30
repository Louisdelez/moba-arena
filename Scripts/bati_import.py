"""Batiments d'architecte : une seule matiere pour tous (M_Bati), une seule image par canal ou chaque couche est une matiere (pierre, ardoise, bois...).

Ainsi un batiment entier se dessine en une fois, sa pierre reste nette de pres, et vingt batiments partagent les memes images.
Fichiers de Saved/Art/Bati : couches.json, <couche>_C/N/M.png, SM_K_<nom>.bati (fabriques par D:\\Programmes\\IA-3D\\mise_en_jeu\\cuit_bati.py).
  run_unreal.ps1 -Module bati_import -Steps 'images,matiere,modeles' [-Only 'Theatre,Forge']
"""
import array
import json
import os
import struct
import traceback

import unreal

import art_import as A
from art_import import EAL, MEL, MP, ROOT, TOOLS, load, log

DOS = os.path.join(A.ART, "Bati")
NOMS = {"C": "TA_Bati_C", "N": "TA_Bati_N", "M": "TA_Bati_M"}

CODE = """
float2 q = UVq * 0.37, w = frac(q); w = w * w * (3 - 2 * w); q = floor(q);                    // grandes taches de temps qui passe : la repetition de l'image ne se voit plus
#define H(a) frac(sin(dot(a, float2(12.9898, 78.233))) * 43758.5453)
float usure = lerp(lerp(H(q), H(q + float2(1, 0)), w.x), lerp(H(q + float2(0, 1)), H(q + 1), w.x), w.y);
#undef H
float3 base = C.rgb * VC * VC * 2.0 * Gain * lerp(0.84 + 0.30 * usure, 1, saturate(Lu.y));
float lum = dot(base, float3(0.30, 0.59, 0.11));
Emis = base * Lu.y * Glow * (0.55 + lum) / max(Gain, 0.01) + Flash * float3(0.55, 0.45, 0.40);
float mx = max(Emis.r, max(Emis.g, Emis.b)); if (mx > 1.2) { Emis *= 1.2 / mx; }
Orm = float3(lerp(0.55, 1, M.r), M.g, M.b);
return base * (1 - saturate(Lu.y) * 0.6);
"""


def step_images():
    C = unreal.TextureCompressionSettings
    couches = json.load(open(os.path.join(DOS, "couches.json"), encoding="utf-8"))["couches"]
    for k in "CNM":
        L = []
        for lot in range(0, len(couches), 12):
            T = []
            for n in couches[lot:lot + 12]:
                t = unreal.AssetImportTask()
                t.filename, t.destination_path = os.path.join(DOS, "%s_%s.png" % (n, k)), ROOT + "/Bati"
                t.destination_name = "T_B_%s_%s" % (n, k)
                t.automated = t.replace_existing = t.save = True
                T.append(t)
            TOOLS.import_asset_tasks(T)
            for t in T:
                a = load(ROOT + "/Bati/" + t.destination_name)
                a.set_editor_property("srgb", k == "C")
                a.set_editor_property("compression_settings", C.TC_NORMALMAP if k == "N" else C.TC_BC7)
                EAL.save_loaded_asset(a)
                L.append(a)
        p = ROOT + "/Bati/" + NOMS[k]
        ta = load(p) or TOOLS.create_asset(NOMS[k], ROOT + "/Bati", unreal.Texture2DArray, unreal.Texture2DArrayFactory())      # la matiere s'en sert : on la remplit, on ne l'efface pas
        ta.set_editor_property("source_textures", L)
        ta.set_editor_property("srgb", k == "C")
        ta.set_editor_property("compression_settings", C.TC_NORMALMAP if k == "N" else C.TC_BC7)
        ta.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_SHARPEN4 if k == "C" else unreal.TextureMipGenSettings.TMGS_SIMPLE_AVERAGE)
        for ax in ("address_x", "address_y"):
            ta.set_editor_property(ax, unreal.TextureAddress.TA_WRAP)
        EAL.save_loaded_asset(ta)
        log("couches %s : %d images, %s" % (k, len(L), [ta.blueprint_get_size_x(), ta.blueprint_get_size_y()] if hasattr(ta, "blueprint_get_size_x") else ""))


def step_matiere():
    matiere("M_Bati")
    matiere("M_BatiCoupe", True)


def matiere(nom, coupe=False):
    """La meme matiere en deux versions ; la seconde s'efface d'un bloc, point par point (toits qui disparaissent, MobaBati.cpp)."""
    m = A.Mat(nom, used_with_instanced_static_meshes=True, used_with_nanite=True, **(dict(blend_mode=unreal.BlendMode.BLEND_MASKED, two_sided=True) if coupe else {}))
    if coupe:
        h = m.scl("Reste", 1.0)
        h.set_editor_property("use_custom_primitive_data", True)
        h.set_editor_property("primitive_data_index", 0)
        # Le meme point de l'ecran perce tous les etages a la fois : on voit tout de suite le rez-de-chaussee, sans melange de couleurs a payer
        m.out(m.custom("float2 P = Parameters.SvPosition.xy + 5.588238 * View.StateFrameIndexMod8; return H > frac(52.9829189 * frac(dot(P, float2(.06711056, .00583715)))) ? 1.0 : 0.0;", {"H": (h, "")}, 1), "", MP.MP_OPACITY_MASK)
    uv, lu = m.node("TextureCoordinate", coordinate_index=0), m.node("TextureCoordinate", coordinate_index=1)
    co = m.custom("return float3(UV, floor(Lu.x));", {"UV": (uv, ""), "Lu": (lu, "")}, 3)
    N = {}
    for k in "CNM":
        ta = load(ROOT + "/Bati/" + NOMS[k])
        e = m.node("TextureSampleParameter2DArray", parameter_name="Couches" + k, texture=ta)
        e.set_editor_property("sampler_type", {"C": unreal.MaterialSamplerType.SAMPLERTYPE_COLOR, "N": unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL, "M": unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR}[k])
        for q in ("UVs", "Coordinates", ""):
            if MEL.connect_material_expressions(co, "", e, q):
                break
        else:
            log("ECHEC coordonnees", k)
        N[k] = e
    vc = m.node("VertexColor")
    x = m.custom(CODE, {"C": (N["C"], "RGB"), "M": (N["M"], "RGB"), "VC": (vc, ""), "Lu": (lu, ""), "UVq": (uv, ""), "Gain": (m.scl("Gain", .72), ""), "Glow": (m.scl("Glow", 1.0), ""), "Flash": (m.scl("Flash", 0), "")}, 3, ("Emis", "Orm"))
    m.out(x, "", MP.MP_BASE_COLOR)
    m.out(x, "Emis", MP.MP_EMISSIVE_COLOR)
    for i, p in enumerate((MP.MP_AMBIENT_OCCLUSION, MP.MP_ROUGHNESS, MP.MP_METALLIC)):
        q = m.node("ComponentMask", r=i == 0, g=i == 1, b=i == 2, a=False)
        MEL.connect_material_expressions(x, "Orm", q, "")
        m.out(q, "", p)
    m.out(N["N"], "RGB", MP.MP_NORMAL)
    m.done()
    log("matiere %s faite" % nom)


def lit(f):
    with open(f, "rb") as h:
        nv, nt = struct.unpack("<II", h.read(8))

        def rd(c, n):
            a = array.array(c)
            a.frombytes(h.read(n * 4))
            return a
        v, n, u, l, c, t = rd("f", nv * 3), rd("f", nv * 3), rd("f", nv * 2), rd("f", nv * 2), rd("f", nv * 4), rd("i", nt * 3)
    b = unreal.GeometryScriptSimpleMeshBuffers()
    V, V2, LC, IV = unreal.Vector, unreal.Vector2D, unreal.LinearColor, unreal.IntVector
    b.vertices = [V(*q) for q in zip(v[0::3], v[1::3], v[2::3])]
    b.normals = [V(*q) for q in zip(n[0::3], n[1::3], n[2::3])]
    b.uv0 = [V2(*q) for q in zip(u[0::2], u[1::2])]
    b.uv1 = [V2(*q) for q in zip(l[0::2], l[1::2])]
    b.vertex_colors = [LC(*q) for q in zip(c[0::4], c[1::4], c[2::4], c[3::4])]
    b.triangles = [IV(*q) for q in zip(t[0::3], t[1::3], t[2::3])]
    dm = unreal.DynamicMesh()
    unreal.GeometryScript_MeshEdits.append_buffers_to_mesh(dm, b, 0)
    return dm, nt


def step_modeles():
    mt, n = load(ROOT + "/Materials/M_Bati"), 0
    for f in sorted(os.listdir(DOS)):
        if not f.endswith(".bati") or not A.wanted(f):
            continue
        nom = f[:-5]
        dm, nt = lit(os.path.join(DOS, f))
        o = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
        o.enable_recompute_normals, o.enable_recompute_tangents, o.enable_collision = False, True, False
        s = unreal.MeshNaniteSettings()
        s.set_editor_property("enabled", True)
        o.set_editor_property("enable_nanite", True)
        o.set_editor_property("nanite_settings", s)
        p = ROOT + "/Meshes/" + nom
        if EAL.does_asset_exist(p):
            EAL.delete_asset(p)
        r = unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm, p, o)
        sm = r[0] if isinstance(r, tuple) else r
        if not sm:
            log("ECHEC " + nom)
            continue
        sm.set_material(0, mt)
        q = A.repli(sm)
        EAL.save_loaded_asset(sm)
        n += 1
        log("%s : %d faces, secours %s" % (nom, nt, q or sm.get_num_triangles(0)))
    log("batiments : %d" % n)


def run():
    for st in os.environ.get("MOBA_STEPS", "images,matiere,modeles").split(","):
        try:
            log("== " + st)
            globals()["step_" + st]()
        except Exception:
            unreal.log_error("[MOBA] ERREUR dans %s\n%s" % (st, traceback.format_exc()))
    log("TERMINE")
