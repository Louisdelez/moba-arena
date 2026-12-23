"""Tout ce dont les cartes de mod ont besoin dans Unreal : un niveau vide et eclaire (Atelier) et une matiere de sol dont les images arrivent pendant le jeu (M_SolMod).

Les Terres Decousues (mode survie) ont le meme besoin : un monde sans fin, quatre images de 256 m de cote qui se repetent et que le jeu repeint par morceaux (M_Terres), et leur niveau vide.

Lancer : Scripts/run_unreal.ps1 -Module atelier -Steps 'sol,niveau,terres,monde' -Only 'Atelier' -Log atelier.log
"""
import json
import os
import traceback

import unreal

import cartes as C
from art_import import ART, load, tex_node, vide
from build_world import EAL, MEL, MP, ROOT, Mat, log


def step_sol():
    """La matiere des autres cartes, avec ses images, son cadre, sa neige et son herbe en reglages."""
    q = C.STYLE["val"]
    m = Mat("M_SolMod")
    wp, vn = m.node("WorldPosition"), m.node("VertexNormalWS")
    P = {"P": (wp, "")}
    uv0 = m.custom("return (P.xy - Coin.xy) / max(Cote.xy, 1);", {"P": (wp, ""), "Coin": (m.vec("Coin", (-4500, -4500, 0)), ""), "Cote": (m.vec("Cote", (9000, 9000, 0)), "")}, 2)
    ond = "float2 q = -P.xy + float2(sin(P.y / 173 + 1.7 * sin(P.x / 311)), sin(P.x / 197 + 1.3 * sin(P.y / 281))) * 15 + float2(sin(P.y / 61 + 2 * sin(P.x / 97)), sin(P.x / 67 + 2 * sin(P.y / 89))) * 4; "
    uv = m.custom("return -P.xy / 1500.0;", P, 2)
    uvk = m.custom(ond + "return float2(q.x * 0.94 + q.y * 0.34, q.y * 0.94 - q.x * 0.34) / 1500.0;", P, 2)
    uvq = m.custom(ond + "return float2(q.x * 0.766 - q.y * 0.643, q.y * 0.766 + q.x * 0.643) / 1500.0 + 0.37;", P, 2)
    uvt = m.custom("return -P.xy / 2100.0;", P, 2)
    uvr = m.custom("return float2(P.x + P.y * 0.7, -P.z * 1.15) / 900.0;", P, 2)
    A = lambda n: load(ROOT + "/Art/T_" + n)
    inp = {"P": (wp, ""), "VN": (vn, ""), "T": (m.node("Time"), ""), "S": (tex_node(m, A("SolVal"), "Sol", uv0), "RGBA"), "Zo": (tex_node(m, A("ZoneVal"), "Zone", uv0), "RGBA"), "MistCol": (vide(m, wp), ""),
           "Ne": (m.scl("Neige", 0), ""), "He": (m.scl("Herbe", 1), ""), "Tei": (m.vec("Teinte", (1, 1, 1)), "")}
    for k, n, u in (("G", "Herbe", uv), ("D", "Terre", uvt), ("K", "Dalles", uvk), ("Voi", "Voie", uvk), ("Q", "VoieB", uvq), ("F", "Sousbois", uv), ("R", "Roche", uvr)):
        inp[k] = (tex_node(m, A(n + "_C"), None, u, True), "RGBA")
        inp[k + "n"] = (tex_node(m, A(n + "_N"), None, u, True), "RGB")
    code = C.CODE.replace("@TERRES@", "")
    for a, b in (("@VOIE@", q["voie"]), ("@BASE@", q["base"]), ("@RUINE@", q["ruine"]), ("@SAUVAGE@", q["sauvage"]), ("HERBE", "He"), ("CHEMIN", "1.75"), ("GRIS", "%.2f" % q["gris"]), ("NEIGE", "Ne"), ("AXE", q["axe"]), ("EAUZ", "(-34.0)")):
        code = code.replace(a, b)
    code = code.replace("return c * 0.68;", "return c * 0.68 * Tei;")
    x = m.custom(code, inp, 3, ("Nrm", "Rgh", "Mist"))
    m.out(x, "Mist", MP.MP_EMISSIVE_COLOR)
    m.out(x, "", MP.MP_BASE_COLOR)
    m.out(x, "Nrm", MP.MP_NORMAL)
    k = m.node("ComponentMask", r=True, g=False, b=False, a=False)
    MEL.connect_material_expressions(x, "Rgh", k, "")
    m.out(k, "", MP.MP_ROUGHNESS)
    m.out(m.node("Constant", r=.34), "", MP.MP_SPECULAR)
    m.m.set_editor_property("tangent_space_normal", False)
    m.done()
    log("matiere M_SolMod prete")


# Un hachage qui tient loin de l'origine : le sinus des autres sols se brouille au-dela de quelques centaines de metres
BRUIT2 = """
struct NZ {
  float h(float2 p) { p -= floor(p / 2048.0) * 2048.0; float3 q = frac(float3(p.xyx) * 0.1031); q += dot(q, q.yzx + 33.33); return frac((q.x + q.y) * q.z); }
  float v(float2 p) { float2 i = floor(p), f = frac(p); f = f * f * (3 - 2 * f); return lerp(lerp(h(i), h(i + float2(1, 0)), f.x), lerp(h(i + float2(0, 1)), h(i + float2(1, 1)), f.x), f.y); }
  float b(float2 p) { return v(p) * 0.5 + v(p * 2.1 + 7) * 0.27 + v(p * 4.3 + 3) * 0.15 + v(p * 8.9 + 1) * 0.08; }
} nz;
"""

# Terres propres au mode survie. Bj : r cendres, g lande, b grotte, a sous-bois (en surface) ou profondeur dans la roche (sous terre)
TERRES2 = """
// Ce monde a ses couleurs : herbe olive et vive dans les prairies, terre et pierre brunes, pour que chaque region se reconnaisse
{
  float lu = dot(c, float3(0.34, 0.50, 0.16)), he = saturate(w.x * 1.15) * HERBE * (1 - r);
  c = lerp(c, lu * lerp(float3(0.80, 1.24, 0.50), float3(1.28, 1.22, 0.44), big) * 1.22, he * 0.70);
  c *= lerp(1, float3(1.16, 1.00, 0.80), saturate(w.y + w.z + w.w * 0.5) * (1 - Bi.r) * (1 - Bj.b) * (1 - Bi.g * 0.9));
  c = lerp(c, c * float3(1.10, 1.12, 1.02), Bi.g * (1 - r));
}
if (Bj.r > 0.02)                                                                             // cendres : scories, suie, craquelures ou couve la braise
{
  float2 v = P.xy + (float2(nz.b(P.xy / 230.0), nz.b(P.yx / 210.0 + 4.0)) - 0.5) * 240.0;
  float fi = abs(nz.b(v / 280.0 + 41.0) - 0.5), zo = smoothstep(0.50, 0.60, nz.b(P.xy / 1100.0 + 27.0)), q = Bj.r * (1 - r * 0.35);
  float3 ce = lerp(float3(0.036, 0.031, 0.032), float3(0.098, 0.086, 0.080), smoothstep(0.32, 0.66, nz.b(P.xy / 340.0 + 5.0))) * (0.66 + 0.66 * nz.b(P.xy / 24.0)) * lerp(0.62, 1.0, S.a);
  c = lerp(c, lerp(dot(c, float3(0.34, 0.50, 0.16)) * float3(0.92, 0.82, 0.78), ce, 0.62), q * 0.90);
  c = lerp(c, float3(0.009, 0.007, 0.007), smoothstep(0.046, 0.016, fi) * zo * smoothstep(0.35, 0.80, Bj.r) * (1 - r) * 0.85);
  Mist += float3(0.95, 0.19, 0.025) * smoothstep(0.017, 0.003, fi) * zo * smoothstep(0.35, 0.80, Bj.r) * (1 - r) * (0.60 + 0.40 * sin(T * 0.8 + P.x / 240.0 + P.y / 310.0)) * 0.55;
  Rgh.x = lerp(Rgh.x, 0.94, q * 0.8);
}
if (Bj.g > 0.02)                                                                             // lande : herbe rousse, bruyere par plaques
{
  float br = smoothstep(0.54, 0.66, nz.b(P.xy / 420.0 + 61.0)) * (1 - wk) * (1 - r), l0 = dot(c, float3(0.34, 0.50, 0.16));
  c = lerp(c, l0 * float3(1.62, 0.98, 0.52), Bj.g * 0.58 * (1 - r * 0.7));
  c = lerp(c, float3(0.088, 0.044, 0.082) * (0.55 + 0.9 * nz.b(P.xy / 19.0)) * lerp(0.7, 1.0, S.a), br * Bj.g * 0.62);
}
if (Bj.b > 0.5)                                                                              // grottes : pierre froide et mouillee ; la roche pleine se perd dans le noir
{
  float hu = smoothstep(0.52, 0.66, nz.b(P.xy / 380.0 + 19.0)) * (1 - r);
  c = lerp(c, dot(c, float3(0.34, 0.50, 0.16)) * float3(0.90, 0.98, 1.10), 0.62) * lerp(1.0, 0.72, hu);
  Rgh.x = lerp(Rgh.x, 0.30, hu * 0.8);
  c *= 1 - 0.985 * smoothstep(0.10, 0.85, Bj.a);
}
else { c *= 1 - 0.16 * Bj.a * (1 - r); }
"""


def step_terres():
    m = Mat("M_Terres")
    wp, vn = m.node("WorldPosition"), m.node("VertexNormalWS")
    P = {"P": (wp, "")}
    uv0 = m.custom("return P.xy / 25600.0;", P, 2)
    ond = "float2 q = -P.xy + float2(sin(P.y / 173 + 1.7 * sin(P.x / 311)), sin(P.x / 197 + 1.3 * sin(P.y / 281))) * 15 + float2(sin(P.y / 61 + 2 * sin(P.x / 97)), sin(P.x / 67 + 2 * sin(P.y / 89))) * 4; "
    uv = m.custom("return -P.xy / 1500.0;", P, 2)
    uvk = m.custom(ond + "return float2(q.x * 0.94 + q.y * 0.34, q.y * 0.94 - q.x * 0.34) / 1500.0;", P, 2)
    uvq = m.custom(ond + "return float2(q.x * 0.766 - q.y * 0.643, q.y * 0.766 + q.x * 0.643) / 1500.0 + 0.37;", P, 2)
    uvt = m.custom("return -P.xy / 2100.0;", P, 2)
    uvr = m.custom("return float2(P.x + P.y * 0.7, -P.z * 1.15) / 900.0;", P, 2)
    A = lambda n: load(ROOT + "/Art/T_" + n)
    inp = {"P": (wp, ""), "VN": (vn, ""), "T": (m.node("Time"), ""), "MistCol": (vide(m, wp), "")}
    for k, n, t in (("S", "Sol", "SolVal"), ("Zo", "Zone", "ZoneVal"), ("Bi", "Bio", "ZoneVal"), ("Bj", "Bio2", "ZoneVal")):
        inp[k] = (tex_node(m, A(t), n, uv0, True), "RGBA")
    for k, n, u in (("G", "Herbe", uv), ("D", "Terre", uvt), ("K", "Dalles", uvk), ("Voi", "Voie", uvk), ("Q", "VoieB", uvq), ("F", "Sousbois", uv), ("R", "Roche", uvr)):
        inp[k] = (tex_node(m, A(n + "_C"), None, u, True), "RGBA")
        inp[k + "n"] = (tex_node(m, A(n + "_N"), None, u, True), "RGB")
    q = C.STYLE["ile"]
    code = C.CODE.replace(C.BRUIT, BRUIT2).replace("@TERRES@", C.TERRES + TERRES2)
    for a, b in (("@VOIE@", q["voie"]), ("@BASE@", q["base"]), ("@RUINE@", q["ruine"]), ("@SAUVAGE@", q["sauvage"]), ("HERBE", "((1 - saturate(Bi.r + Bi.g + Bi.b * 0.9 + Bi.a * 0.45 + Bj.r + Bj.b)) * (1 - Bj.g * 0.30))"), ("CHEMIN", "1.60"), ("GRIS", "0.22"), ("NEIGE", "Bi.r"), ("AXE", "float2(0, 0)"), ("EAUZ", "(-34.0)")):
        code = code.replace(a, b)
    x = m.custom(code, inp, 3, ("Nrm", "Rgh", "Mist"))
    m.out(x, "Mist", MP.MP_EMISSIVE_COLOR)
    m.out(x, "", MP.MP_BASE_COLOR)
    m.out(x, "Nrm", MP.MP_NORMAL)
    k = m.node("ComponentMask", r=True, g=False, b=False, a=False)
    MEL.connect_material_expressions(x, "Rgh", k, "")
    m.out(k, "", MP.MP_ROUGHNESS)
    m.out(m.node("Constant", r=.34), "", MP.MP_SPECULAR)
    m.m.set_editor_property("tangent_space_normal", False)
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
VOILES = ("SM_Tree", "SM_K_ArbreGeant", "SM_K_Sapin", "SM_K_Palmier", "SM_K_Pommier", "SM_K_Colonne", "SM_K_Falaise", "SM_S_Mur", "SM_S_Porte", "SM_S_Tour", "SM_S_Ruine", "SM_S_RocNoir", "SM_S_EntreeGrotte", "SM_S_SortieGrotte", "SM_S_Statue", "SM_S_AutelFils", "SM_S_CampTente", "SM_S_Puits", "SM_S_Etai", "SM_S_Stalagmite", "SM_S_GrandCoffre", "SM_S_Lampadaire", "SM_S_Banniere")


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
            {"sol": step_sol, "niveau": step_niveau, "terres": step_terres, "voile": step_voile, "monde": step_monde}[e]()
            log("etape", e, "faite")
        except Exception:
            unreal.log_error("[MOBA] ERREUR dans %s\n%s" % (e, traceback.format_exc()))
    log("TERMINE")
