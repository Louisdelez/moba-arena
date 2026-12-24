"""Tout ce dont les cartes de mod ont besoin dans Unreal : un niveau vide et eclaire (Atelier) et une matiere de sol dont les images arrivent pendant le jeu (M_SolMod).

Les Terres Decousues (mode survie) ont le meme besoin : un monde sans fin, quatre images de 256 m de cote qui se repetent et que le jeu repeint par morceaux (M_Terres), et leur niveau vide.

Lancer : Scripts/run_unreal.ps1 -Module atelier -Steps 'sol,niveau,terres,monde' -Only 'Atelier' -Log atelier.log
"""
import json
import os
import traceback

import unreal

import cartes as C
import sols
from art_import import ART, load, tex_node
from build_world import EAL, MEL, MP, ROOT, Mat, log


def step_sol():
    """La matiere des autres cartes, avec ses images, son cadre, sa neige et son herbe en reglages."""
    m = Mat("M_SolMod")
    wp, vn = m.node("WorldPosition"), m.node("VertexNormalWS")
    P = {"P": (wp, "")}
    uv0 = m.custom("return (P.xy - Coin.xy) / max(Cote.xy, 1);", {"P": (wp, ""), "Coin": (m.vec("Coin", (-4500, -4500, 0)), ""), "Cote": (m.vec("Cote", (9000, 9000, 0)), "")}, 2)
    A = lambda n: load(ROOT + "/Art/T_" + n)
    inp = {"P": (wp, ""), "VN": (vn, ""), "T": (m.node("Time"), ""), "S": (tex_node(m, A("SolVal"), "Sol", uv0), "RGBA"), "Zo": (tex_node(m, A("ZoneVal"), "Zone", uv0), "RGBA"),
           "Ne": (m.scl("Neige", 0), ""), "He": (m.scl("Herbe", 1), ""), "Tei": (m.vec("Teinte", (1, 1, 1)), ""), **sols.entrees(m, None)}
    code = sols.assemble(None, C.STYLE["val"], eau=-34.0, HERBE="He", NEIGE="Ne", CHEMIN=1.75).replace("return c * 0.68;", "return c * 0.68 * Tei;")
    sols.sorties(m, m.custom(code, inp, 3, ("Nrm", "Rgh", "Mist")))
    m.done()
    log("matiere M_SolMod prete")


def step_terres():
    m = Mat("M_Terres")
    wp, vn = m.node("WorldPosition"), m.node("VertexNormalWS")
    P = {"P": (wp, "")}
    uv0 = m.custom("return P.xy / 25600.0;", P, 2)
    A = lambda n: load(ROOT + "/Art/T_" + n)
    inp = {"P": (wp, ""), "VN": (vn, ""), "T": (m.node("Time"), ""), **sols.entrees(m, None)}
    for k, n, t in (("S", "Sol", "SolVal"), ("Zo", "Zone", "ZoneVal"), ("Bi", "Bio", "ZoneVal"), ("Bj", "Bio2", "ZoneVal")):
        inp[k] = (tex_node(m, A(t), n, uv0, True), "RGBA")
    code = sols.assemble("Terres", C.STYLE["ile"], sols.TERRES + sols.TERRES2, sols.BRUIT2, -34.0, SABLE="Bi.g", VERRE="0.755, 0.775", CHEMIN=1.60, GRIS=.22, AXE="float2(0, 0)",
                         HERBE="((1 - saturate(Bi.r + Bi.g + Bi.b * 0.9 + Bi.a * 0.45 + Bj.r + Bj.b)) * (1 - Bj.g * 0.30))")
    sols.sorties(m, m.custom(code, inp, 3, ("Nrm", "Rgh", "Mist")))
    m.done()
    log("matiere M_Terres prete")


# Ce qui passe entre la camera et le champion du joueur s'efface en trame : on ne le perd jamais derriere un arbre ou un mur
VOILE = """
#if SHADOW_DEPTH_SHADER
return 1;
#else
if (Moi.w < 0.01) { return 1; }
float3 h = Moi.xyz + float3(0, 0, 90), v = Cam - h; v /= max(length(v), 1.0);
float3 d = P - h; float t = dot(d, v), e = length(d - v * t);
float o = max(0.08, lerp(1.0, smoothstep(120.0, 250.0, e), smoothstep(40.0, 110.0, t) * Moi.w));
return o > 0.985 ? 1 : step(InterleavedGradientNoise(Parameters.SvPosition.xy, View.StateFrameIndexMod8), o);
#endif
"""


def step_voile():
    import art_import as A
    coll, SM = A.herbe_collection(), unreal.MaterialShadingModel

    def masque(m):
        m.out(m.custom(VOILE, {"P": (m.node("WorldPosition"), ""), "Cam": (m.node("CameraPositionWS"), ""), "Moi": (m.node("CollectionParameter", collection=coll, parameter_name="Moi"), "")}, 1), "", MP.MP_OPACITY_MASK)
    m = Mat("M_PropT", used_with_instanced_static_meshes=True, used_with_nanite=True, blend_mode=unreal.BlendMode.BLEND_MASKED)
    c, n, k = (tex_node(m, load(ROOT + "/Art/T_Turret_" + x), "Tex" + x) for x in "CNM")
    x = m.custom(A.PROP, {"C": (c, "RGBA"), "M": (k, "RGBA"), "Team": (m.vec("TeamColor", (.8, .6, .2)), ""), "Flash": (m.scl("Flash", 0), ""), "Glow": (m.scl("Glow", 2.0), ""), "Gain": (m.scl("Gain", .72), ""), "N": (m.node("PixelNormalWS"), ""), "V": (m.node("CameraVectorWS"), "")}, 3, ("Emis", "Orm"))
    m.out(x, "", MP.MP_BASE_COLOR)
    m.out(x, "Emis", MP.MP_EMISSIVE_COLOR)
    for i, p in enumerate((MP.MP_AMBIENT_OCCLUSION, MP.MP_ROUGHNESS, MP.MP_METALLIC)):
        q = m.node("ComponentMask", r=i == 0, g=i == 1, b=i == 2, a=False)
        MEL.connect_material_expressions(x, "Orm", q, "")
        m.out(q, "", p)
    m.out(n, "RGB", MP.MP_NORMAL)
    masque(m)
    m.done()
    m = Mat("M_LeafT", used_with_instanced_static_meshes=True, used_with_nanite=True, two_sided=True, shading_model=SM.MSM_TWO_SIDED_FOLIAGE, blend_mode=unreal.BlendMode.BLEND_MASKED)
    vc = m.node("VertexColor")
    x = m.custom("""
float3 c = VC * VC;
float n = sin(P.x * 0.0031 + 1.3) * sin(P.y * 0.0037) * 0.5 + sin(P.x * 0.011 + P.y * 0.007) * 0.25;
c *= 1 + n * 0.30;
c = lerp(c, c * float3(1.30, 1.05, 0.70), saturate(n) * 0.8);
Sub = c * VA * 0.85;
return c * Gain;
""", {"VC": (vc, ""), "VA": (vc, "A"), "P": (m.node("WorldPosition"), ""), "Gain": (m.scl("Gain", 1.15), "")}, 3, ("Sub",))
    m.out(x, "", MP.MP_BASE_COLOR)
    m.out(x, "Sub", MP.MP_SUBSURFACE_COLOR)
    m.out(m.node("Constant", r=.72), "", MP.MP_ROUGHNESS)
    m.out(m.node("Constant", r=.22), "", MP.MP_SPECULAR)
    m.out(m.custom("return float3(0, 0, S);", {"S": (m.node("TwoSidedSign"), "")}, 3), "", MP.MP_NORMAL)
    masque(m)
    m.done()
    nb = 0
    for p in unreal.EditorAssetLibrary.list_assets(ROOT + "/Meshes", False):
        q = p.split(".")[-1]
        if q.startswith(VOILES) and not q.startswith(A.VC) and load(ROOT + "/Art/T_%s_C" % q[3:]):
            mi = A.instance(q[3:], "M_PropT", "_T")
            vieux = load(ROOT + "/Materials/MI_" + q[3:])
            for v in ("Gain", "Glow"):
                if vieux:
                    MEL.set_material_instance_scalar_parameter_value(mi, v, MEL.get_material_instance_scalar_parameter_value(vieux, v))
            unreal.EditorAssetLibrary.save_loaded_asset(mi)
            nb += 1
    log("voile : %d instances" % nb)


# Les memes debuts de noms que AMobaPaysage::Voile
VOILES = ("SM_Tree", "SM_K_ArbreGeant", "SM_K_Sapin", "SM_K_Palmier", "SM_K_Pommier", "SM_K_Colonne", "SM_K_Falaise", "SM_S_Mur", "SM_S_Porte", "SM_S_Tour", "SM_S_Ruine", "SM_S_RocNoir", "SM_S_EntreeGrotte", "SM_S_SortieGrotte", "SM_S_Statue", "SM_S_AutelFils", "SM_S_CampTente", "SM_S_Puits", "SM_S_Etai", "SM_S_Stalagmite", "SM_S_GrandCoffre", "SM_S_Lampadaire", "SM_S_Banniere", "SM_E_Roc", "SM_E_Pilier", "SM_E_Porte", "SM_E_Tribune", "SM_E_Menhir", "SM_E_RideauT", "SM_E_Bannerole", "SM_E_Echoppe", "SM_E_Metier", "SM_E_ForgeDons", "SM_E_Gerbe", "SM_E_Passe", "SM_E_BlocGel", "SM_E_Vasque", "SM_E_Faucheuse", "SM_E_Canon", "SM_E_Fontaine", "SM_E_Givrier", "SM_K_Muraille", "SM_K_MurSable", "SM_K_Haie", "SM_K_Glacon", "SM_K_PileGel", "SM_K_Stele")


def step_soie():
    """M_Soie : les toiles d'araignee. Un fil pale et mat, que seules les lampes eclairent. (M_FxSolid, sans usage en serie, les rendait invisibles dans le jeu fabrique.)"""
    m = Mat("M_Soie", used_with_instanced_static_meshes=True, used_with_nanite=True, two_sided=True)
    uv = m.custom("return (P.xy + P.z * 0.7) / 190.0;", {"P": (m.node("WorldPosition"), "")}, 2)
    b = tex_node(m, load(ROOT + "/Art/T_Bruit"), "Bruit", uv, True)
    m.out(m.custom("return Col * lerp(0.45, 1.15, saturate(B));", {"Col": (m.vec("Color", (.34, .35, .39)), ""), "B": (b, "R")}, 3), "", MP.MP_BASE_COLOR)
    m.out(m.scl("Rough", .64), "", MP.MP_ROUGHNESS)
    m.out(m.scl("Spec", .30), "", MP.MP_SPECULAR)
    m.done()
    t = load(ROOT + "/Meshes/SM_S_Toile")
    t.set_material(0, load(ROOT + "/Materials/M_Soie"))
    unreal.EditorAssetLibrary.save_loaded_asset(t)
    log("matiere M_Soie prete")


def step_monde():
    """Le niveau du mode survie : la lumiere du Val, rien d'autre."""
    ciel = json.load(open(os.path.join(ART, "_decor_Val.json")))["ciel"]
    json.dump(dict(style="val", ciel=ciel, terrain=[], lampes=[], props=[], lots={}, bornes=[-500, -500, 500, 500], acteurs=[dict(t="depart", x=0, y=0, z=120)]), open(os.path.join(ART, "_decor_Terres.json"), "w"))
    C.niveau("Terres")


def step_niveau():
    """Meme lumiere que le Val, rien d'autre : la carte se batit pendant le jeu."""
    ciel = json.load(open(os.path.join(ART, "_decor_Val.json")))["ciel"]
    d = dict(style="val", ciel=ciel, terrain=[], lampes=[], props=[], lots={}, bornes=[-10500, -10500, 10500, 10500], acteurs=[dict(t="depart", x=0, y=0, z=120)])
    json.dump(d, open(os.path.join(ART, "_decor_Atelier.json"), "w"))
    C.niveau("Atelier")


def run():
    for e in os.environ.get("MOBA_STEPS", "sol,niveau").split(","):
        try:
            {"sol": step_sol, "niveau": step_niveau, "terres": step_terres, "voile": step_voile, "soie": step_soie, "monde": step_monde}[e]()
            log("etape", e, "faite")
        except Exception:
            unreal.log_error("[MOBA] ERREUR dans %s\n%s" % (e, traceback.format_exc()))
    log("TERMINE")
