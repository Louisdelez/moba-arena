"""Importe dans Unreal les graphismes fabriques dans Blender (Saved/Art) : textures, matieres, maillages, champions.

Etapes (variable MOBA_STEPS) : tex, mat, mesh, hero.   MOBA_ONLY = debuts de noms separes par des virgules.
"""
import array
import json
import os
import struct
import traceback

import unreal

import build_world as W
from build_world import EAL, MEL, MP, ROOT, TOOLS, Mat, log

ART = os.path.join(os.path.dirname(W.HERE), "Saved", "Art")
ONLY = tuple(x for x in os.environ.get("MOBA_ONLY", "").split(",") if x)
UNITS = ("SM_Minion", "SM_Wolf", "SM_Golem", "SM_Wisp", "SM_Boss", "SM_H0", "SM_C_")
VC = ("SM_TreeA", "SM_TreeB", "SM_TreeC", "SM_TreeG", "SM_Grass", "SM_Haute", "SM_Tuft", "SM_Fern", "SM_Broad", "SM_Flower", "SM_Stump", "SM_Web", "SM_K_Roseau", "SM_K_Nenuphar", "SM_K_Sapin", "SM_K_Palmier", "SM_K_Pommier", "SM_S_Ble", "SM_S_Carotte", "SM_S_Courge", "SM_S_Lin", "SM_S_Herbes", "SM_S_Buisson", "SM_S_Pousse", "SM_S_Toile", "SM_S_FilsPendus")
ETENDUES = ("T_Sol", "T_Particules", "T_SolVal", "T_ZoneVal", "T_SolPont", "T_ZonePont", "T_SolCratere", "T_ZoneCratere", "T_SolIle", "T_ZoneIle", "T_BiomeIle")      # images d'une seule piece : valeurs brutes, bords non repetes
NB_JOUEURS, NB_BUISSONS = 10, 36
SWAY = ("SM_Grass", "SM_Haute", "SM_Tuft", "SM_Fern", "SM_Broad", "SM_Flower", "SM_K_Roseau", "SM_S_Ble", "SM_S_Lin", "SM_S_Herbes", "SM_S_FilsPendus")


def wanted(n):
    return not ONLY or any(k in n for k in ONLY)


def load(p):
    return EAL.load_asset(p) if EAL.does_asset_exist(p) else None


# ----------------------------------------------------------------- Textures
def step_tex():
    C = unreal.TextureCompressionSettings
    tasks = []
    for f in sorted(os.listdir(ART)):
        if f.startswith("T_") and f.endswith(".png") and not f.endswith("_plat.png") and wanted(f):
            t = unreal.AssetImportTask()
            t.filename, t.destination_path = os.path.join(ART, f), ROOT + ("/Textures" if f.startswith(("T_Minimap", "T_UI_")) else "/Art")
            t.automated = t.replace_existing = t.save = True
            tasks.append(t)
    # par lots : si l'import est coupe, les images deja faites ont leurs bons reglages
    for k in range(0, len(tasks), 12):
        lot = tasks[k:k + 12]
        TOOLS.import_asset_tasks(lot)
        for t in lot:
            n = os.path.basename(t.filename)[:-4]
            a = load(t.destination_path + "/" + n)
            if not a:
                log("texture absente", n)
                continue
            if n.startswith(("T_Minimap", "T_UI_")):
                grand = n.startswith(("T_UI_RB", "T_Minimap", "T_UI_Carte")) or n in ("T_UI_MiniFond", "T_UI_CBanniere", "T_UI_CBanniereS", "T_UI_Accueil", "T_UI_Equipe", "T_UI_Fond") or (n.rstrip("0123456789") in ("T_UI_F", "T_UI_K", "T_UI_P"))      # peintures : compression haute qualite
                a.set_editor_property("compression_settings", C.TC_BC7 if grand else C.TC_EDITOR_ICON)
                a.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_UI)
                a.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_SIMPLE_AVERAGE)
                a.set_editor_property("filter", unreal.TextureFilter.TF_TRILINEAR)
                a.set_editor_property("srgb", True)
                for ax in ("address_x", "address_y"):
                    a.set_editor_property(ax, unreal.TextureAddress.TA_CLAMP)
                a.set_editor_property("never_stream", True)
            elif n.endswith("_N"):
                a.set_editor_property("srgb", False)
                a.set_editor_property("compression_settings", C.TC_NORMALMAP)
            elif n.endswith("_M") or n in ETENDUES:
                a.set_editor_property("srgb", False)
                a.set_editor_property("compression_settings", C.TC_BC7)
            else:
                a.set_editor_property("srgb", True)
                a.set_editor_property("compression_settings", C.TC_BC7)
            if n in ETENDUES:
                for ax in ("address_x", "address_y"):
                    a.set_editor_property(ax, unreal.TextureAddress.TA_CLAMP)
            EAL.save_loaded_asset(a)
        log("textures : %d / %d" % (min(k + 12, len(tasks)), len(tasks)))


# ----------------------------------------------------------------- Matieres
SALE = """
struct NZ {
  float h(float2 p) { return frac(sin(dot(p, float2(127.1, 311.7))) * 43758.5453); }
  float v(float2 p) { float2 i = floor(p), f = frac(p); f = f * f * (3 - 2 * f); return lerp(lerp(h(i), h(i + float2(1, 0)), f.x), lerp(h(i + float2(0, 1)), h(i + float2(1, 1)), f.x), f.y); }
  float b(float2 p) { return v(p) * 0.5 + v(p * 2.1 + 7) * 0.27 + v(p * 4.3 + 3) * 0.15 + v(p * 8.9 + 1) * 0.08; }
} nz;
"""
# Tenues : Q.x -1 = une autre couleur (teinte QA), -2 = tout le costume dans un seul ton. La peau garde la sienne.
CHROMA = """
struct TN {
  float3 pur(float h) { return saturate(abs(frac(h + float3(0, 0.6667, 0.3333)) * 6 - 3) - 1); }
  float hue(float3 c) { float mx = max(c.r, max(c.g, c.b)), d = max(mx - min(c.r, min(c.g, c.b)), 1e-5);
    return frac((mx == c.r ? (c.g - c.b) / d : (mx == c.g ? 2 + (c.b - c.r) / d : 4 + (c.r - c.g) / d)) / 6 + 1); }
  float3 fait(float3 c, float3 Q, float QA) {
    if (Q.x > -0.5) return c;
    float l = dot(c, float3(0.30, 0.55, 0.15)), mx = max(c.r, max(c.g, c.b)), s = (mx - min(c.r, min(c.g, c.b))) / max(mx, 1e-5);
    float3 g = sqrt(max(c, 0)); float h = hue(g);
    float peau = smoothstep(0.012, 0.030, h) * smoothstep(0.105, 0.080, h) * smoothstep(0.28, 0.40, s) * smoothstep(0.88, 0.76, s) * smoothstep(0.10, 0.22, l);
    float3 p = pur(QA); p = lerp(dot(p, float3(0.30, 0.55, 0.15)).xxx, p, 0.92); p /= max(dot(p, float3(0.30, 0.55, 0.15)), 0.12);
    float3 o = Q.x > -1.5 ? lerp(l.xxx, p * l, saturate(s * 1.05 * Q.y)) * Q.z : lerp(l.xxx, p * l, Q.y) * Q.z;
    return lerp(lerp(o, c, 0.12), c, peau);
  }
} tn;
"""
PROP = """
float lum = dot(C.rgb, float3(0.30, 0.59, 0.11));
float3 tm = lerp(dot(Team, float3(0.30, 0.59, 0.11)).xxx, Team, 0.74);
float3 tc = tm * lum * lerp(0.90, 1.60, saturate(lum * 2.0)) + lum * lum * 0.24;
float3 base = lerp(C.rgb, tc, C.a);
float3 e = lerp(lerp(C.rgb, C.rgb * C.rgb, 0.6) * (0.45 + lum), Team * (0.05 + pow(lum, 1.7) * 1.35) + pow(lum, 5) * 0.22, C.a) * M.a * Glow;
e *= 0.30 + 0.95 * pow(saturate(dot(N, float3(0.30, 0.57, 0.77))), 1.6) + 0.9 * pow(1 - saturate(dot(N, V)), 2.5);
float mx = max(e.r, max(e.g, e.b)), cap = lerp(1.5, 0.50, C.a * saturate((Team.r - Team.b) * 1.2));      // une lueur trop forte blanchit : le rouge doit rester rouge
if (mx > cap * 0.6) e *= cap * (1 - 0.4 * exp(-(mx - 0.6 * cap) / (0.4 * cap))) / mx;
base *= Gain;
Emis = e + Flash * float3(0.55, 0.45, 0.40);
Orm = float3(lerp(0.55, 1, M.r), M.g, M.b);
return base * (1 - M.a * 0.85);
"""


def tex_node(m, asset, param=None, uv=None, wrap=False):
    e = m.tex(asset, uv, param)
    e.set_editor_property("sampler_type", {unreal.TextureCompressionSettings.TC_NORMALMAP: unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL}.get(
        asset.get_editor_property("compression_settings"), unreal.MaterialSamplerType.SAMPLERTYPE_COLOR if asset.get_editor_property("srgb") else unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR))
    if wrap:
        e.set_editor_property("sampler_source", unreal.SamplerSourceMode.SSM_WRAP_WORLD_GROUP_SETTINGS)
    return e


def herbe_collection():
    """Position des champions pour l'herbe (H0 a H9) et transparence des buissons, trois par nombre (B0 a B11) : le jeu les tient a jour."""
    p, noms = ROOT + "/Materials/MPC_Herbe", ["H%d" % k for k in range(NB_JOUEURS)] + ["B%d" % k for k in range(NB_BUISSONS // 3)] + ["Moi"]
    c = load(p) or TOOLS.create_asset("MPC_Herbe", ROOT + "/Materials", unreal.MaterialParameterCollection, unreal.MaterialParameterCollectionFactoryNew())
    L = list(c.get_editor_property("vector_parameters"))
    la = [str(v.get_editor_property("parameter_name")) for v in L]
    if all(n in la for n in noms):
        return c
    for n in noms:
        if n not in la:
            v = unreal.CollectionVectorParameter()
            v.set_editor_property("parameter_name", n)
            v.set_editor_property("default_value", unreal.LinearColor(0, 0, 0, 0))
            L.append(v)
    c.set_editor_property("vector_parameters", L)
    unreal.EditorAssetLibrary.save_loaded_asset(c)
    return c


def inp_a(m):
    """Meme parametre que Chroma, pour en lire la quatrieme valeur."""
    return m.vec("Chroma", (0, 1, 1))


def step_ui():
    """Image de l'interface repeinte aux couleurs de la tenue choisie."""
    m = Mat("M_UI_Chroma", material_domain=unreal.MaterialDomain.MD_UI, blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT)
    t = tex_node(m, load(ROOT + "/Textures/T_UI_P0"), "Image")
    vc = m.node("VertexColor")
    m.out(m.custom(CHROMA + "float3 q = tn.fait(C.rgb, float3(Q.x, Q.y, lerp(Q.z, 1.0, 0.55) * 1.18), QA); return pow(max(q, 0), 0.86) * VC;", {"C": (t, "RGBA"), "Q": (m.vec("Chroma", (0, 1, 1)), ""), "QA": (inp_a(m), "A"), "VC": (vc, "")}, 3), "", MP.MP_EMISSIVE_COLOR)
    m.out(m.custom("return C.a * VA;", {"C": (t, "RGBA"), "VA": (vc, "A")}, 1), "", MP.MP_OPACITY)
    m.done()
    log("matiere des tenues faite")


def step_mat():
    SM = unreal.MaterialShadingModel
    D = {k: load(ROOT + "/Art/T_Turret_" + k) for k in "CNM"}
    for name, walk, skel in (("M_Prop", False, False), ("M_Unit", True, False), ("M_Champion", False, True)):
        kw = dict(used_with_instanced_static_meshes=not skel, used_with_nanite=not skel)
        if skel:
            kw = dict(used_with_skeletal_mesh=True, blend_mode=unreal.BlendMode.BLEND_MASKED)
        m = Mat(name, **kw)
        c, n, k = (tex_node(m, D[x], "Tex" + x) for x in "CNM")
        inp = {"C": (c, "RGBA"), "M": (k, "RGBA"), "Team": (m.vec("TeamColor", (.8, .6, .2)), ""), "Flash": (m.scl("Flash", 0), ""), "Glow": (m.scl("Glow", 2.0), ""), "Gain": (m.scl("Gain", {"M_Prop": .72, "M_Unit": 1.15}.get(name, .90)), ""), "N": (m.node("PixelNormalWS"), ""), "V": (m.node("CameraVectorWS"), "")}
        code = PROP
        if name == "M_Prop":                        # sol sculpte (marches, socles, disque) : poussiere et croutes de terre, continues d'une piece a l'autre
            inp.update({"P": (m.node("WorldPosition"), ""), "Salete": (m.scl("Salete", 0), "")})
            code = SALE + PROP.replace("Emis = e +", "float cr0 = 0, vo0 = 0;\nif (Salete > 0.01) {\n  float haut = smoothstep(0.35, 0.85, N.z), gr = nz.b(P.xy / 24.0);\n  float k = nz.b(P.xy / 170.0 + P.z * 0.004) + (1 - M.r) * 0.30;\n  vo0 = smoothstep(0.36, 0.62, k) * haut * Salete;\n  cr0 = smoothstep(0.545, 0.590, k + (gr - 0.5) * 0.30) * haut * Salete;\n  base = lerp(base, base * float3(0.68, 0.62, 0.57), vo0 * 0.85);\n  base = lerp(base, float3(0.105, 0.083, 0.068) * (0.45 + 1.10 * gr), cr0 * 0.92);\n  e *= 1 - cr0 * 0.80;\n}\nEmis = e +").replace("Orm = float3(lerp(0.55, 1, M.r), M.g, M.b);", "Orm = float3(lerp(0.55, 1, M.r), lerp(M.g, 0.95, max(vo0 * 0.5, cr0)), M.b * (1 - cr0));")
        if skel:                                    # ombres clones et lisere de lumiere
            inp.update({"Ghost": (m.scl("Ghost", 0), ""), "Acc": (m.vec("Accent", (1, .5, .1)), ""), "Peint": (m.scl("Peint", .15), ""), "Lisere": (m.scl("Lisere", .30), "")})
            inp.update({"Q": (m.vec("Chroma", (0, 1, 1)), ""), "QA": (inp_a(m), "A")})
            code = CHROMA + PROP.replace("base *= Gain;", "base = tn.fait(base, Q, QA); e = tn.fait(e, float3(max(Q.x, -1), 1, 1), QA);\nbase *= Gain;").replace("return base * (1 - M.a * 0.85);", """
float nv = saturate(dot(N, V)), f = pow(1 - nv, 3.0);
float cote = dot(N, ResolvedView.ViewRight) * -0.80 + dot(N, ResolvedView.ViewUp) * 0.45;      // lisere blanc decoupe, toujours en haut a gauche de l'ecran
float rim = smoothstep(0.30, 0.25, nv) * smoothstep(0.52, 0.60, cote);
Emis += base * Peint + float3(1.0, 0.94, 0.98) * rim * Lisere;
base *= 1 - Peint * 0.5;
Orm = float3(lerp(0.75, 1, M.r), max(M.g, 0.58), M.b * 0.5);
Emis = lerp(Emis, Acc * (0.25 + f * 2.5), Ghost);
return lerp(base * (1 - M.a * 0.85), 0.01, Ghost * 0.9);""")
        x = m.custom(code, inp, 3, ("Emis", "Orm"))
        m.out(x, "", MP.MP_BASE_COLOR)
        m.out(x, "Emis", MP.MP_EMISSIVE_COLOR)
        for i, p in enumerate((MP.MP_AMBIENT_OCCLUSION, MP.MP_ROUGHNESS, MP.MP_METALLIC)):
            q = m.node("ComponentMask", r=i == 0, g=i == 1, b=i == 2, a=False)
            MEL.connect_material_expressions(x, "Orm", q, "")
            m.out(q, "", p)
        m.out(n, "RGB", MP.MP_NORMAL)
        if skel:                                    # transparence tramee : dans les hautes herbes, ou invisible aux yeux de l'ennemi
            m.out(m.custom("""
#if SHADOW_DEPTH_SHADER
return 1;
#else
return Opaque > 0.985 ? 1 : step(InterleavedGradientNoise(Parameters.SvPosition.xy, View.StateFrameIndexMod8), Opaque);
#endif
""", {"Opaque": (m.scl("Opaque", 1), "")}, 1), "", MP.MP_OPACITY_MASK)
        if walk:
            vc = m.node("VertexColor")
            w = m.custom("""
// Rouge et vert : jambes. Bleu : piece articulee (1 bras de l'arme, 2 autre bras, 4 etoffe, 5 et 6 roues, 7 canon), alpha : entrainement.
float s = VC.r > 0.9 ? 1 : (VC.r < 0.1 ? -1 : 0);
float l = VC.g * 100;
if (Os < 0.5) { return float3(sin(Phase) * s * l * 0.62, 0, max(0, cos(Phase) * s) * min(l, 40) * 0.34) * Walk; }
struct Tn {
  float3 y(float3 v, float a) { float c = cos(a), k = sin(a); return float3(v.x * c + v.z * k, v.y, v.z * c - v.x * k); }
  float3 z(float3 v, float a) { float c = cos(a), k = sin(a); return float3(v.x * c - v.y * k, v.x * k + v.y * c, v.z); }
  float3 x(float3 v, float a) { float c = cos(a), k = sin(a); return float3(v.x, v.y * c - v.z * k, v.y * k + v.z * c); }
} t;
float3 q = P; float id = round(VC.b * 8), w = VA;
if (abs(s) > 0.5) {
  float hip = P.z + l, g = hip * 0.52, a = -sin(Phase) * s * 0.60 * Walk, lift = max(0, cos(Phase) * s) * Walk;
  float3 v = float3(P.x, P.y, -l), kn = float3(0, 0, -g), u = v - kn;
  u = t.y(u, lift * 1.15 * smoothstep(3, -5, u.z));
  v = t.y(kn + u, a - lift * 0.42);
  return float3(v.x, v.y, v.z + hip) - P;
}
if (id == 1 || id == 2) {
  float3 S = id == 1 ? EpD : EpG, a = (id == 1 ? BrasD : BrasG) * w, v = P - S;
  q = S + t.x(t.z(t.y(v, a.x), a.y), a.z);
}
else if (id == 4) { q += float3(-Walk * 9 * w * w + sin(Phase * 0.5 + P.z * 0.07 + P.y * 0.05) * (1.2 + 2.6 * Walk) * w, sin(Phase * 0.35 + P.z * 0.05) * 1.6 * w, Walk * 2.5 * w * w); }
else if (id == 5 || id == 6) { float3 c = float3(id == 5 ? 30 : -30, P.y, 24); q = c + t.y(P - c, Roue.x); }
else if (id == 7) { q += float3(-0.951, 0, -0.309) * Roue.y; }
if (id < 4.5) {
  float k = smoothstep(Buste.z - 4, Buste.z + 22, P.z); float3 c = float3(0, 0, Buste.z);
  q = c + t.z(t.y(q - c, Buste.x * k), Buste.y * k);
}
return q - P;
""", {"VC": (vc, ""), "VA": (vc, "A"), "P": (m.node("LocalPosition", included_offsets=unreal.PositionIncludedOffsets.EXCLUDE_OFFSETS), ""), "Phase": (m.scl("Phase", 0), ""), "Walk": (m.scl("Walk", 0), ""), "Os": (m.scl("Os", 0), ""), **{k: (m.vec(k, (0, 0, 0)), "") for k in ("BrasD", "BrasG", "EpD", "EpG", "Buste", "Roue")}}, 3)
            t = m.node("Transform", transform_source_type=unreal.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_LOCAL, transform_type=unreal.MaterialVectorCoordTransform.TRANSFORM_WORLD)
            MEL.connect_material_expressions(w, "", t, "")
            m.out(t, "", MP.MP_WORLD_POSITION_OFFSET)
        if skel:
            vc, wp = m.node("VertexColor"), m.node("WorldPosition", world_position_shader_offset=unreal.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS)
            w = m.custom("""
float k = VC.r;
float g = 0.9 + length(Wind) * 0.11;
float a = sin(T * 2.1 + P.z * 0.050) * 0.6 + sin(T * 3.7 + P.z * 0.031 + P.y * 0.012) * 0.4;
return (Wind + float3(a, cos(T * 1.7 + P.z * 0.043) * 0.7, 0) * g) * k;
""", {"VC": (vc, ""), "P": (wp, ""), "T": (m.node("Time"), ""), "Wind": (m.vec("Wind", (0, 0, 0)), "")}, 3)
            m.out(w, "", MP.MP_WORLD_POSITION_OFFSET)
        m.done()

    # Vegetation peinte par sommet (couleur codee en racine carree pour garder les tons sombres)
    for name, sway in (("M_Leaf", False), ("M_Plant", True), ("M_Buisson", True)):
        m = Mat(name, used_with_instanced_static_meshes=True, used_with_nanite=True, two_sided=True, shading_model=SM.MSM_TWO_SIDED_FOLIAGE, **(dict(blend_mode=unreal.BlendMode.BLEND_MASKED) if name == "M_Buisson" else {}))
        vc, wp = m.node("VertexColor"), m.node("WorldPosition")
        x = m.custom("""
float3 c = VC * VC;
float n = sin(P.x * 0.0031 + 1.3) * sin(P.y * 0.0037) * 0.5 + sin(P.x * 0.011 + P.y * 0.007) * 0.25;
c *= 1 + n * 0.30;
c = lerp(c, c * float3(1.30, 1.05, 0.70), saturate(n) * 0.8);
float gl = dot(c, float3(0.3, 0.6, 0.1));
c = lerp(c, gl * Tint * 1.6, TintA);
Sub = c * VA * 0.85;
return c * Gain;
""", {"VC": (vc, ""), "VA": (vc, "A"), "P": (wp, ""), "Gain": (m.scl("Gain", 1.15), ""), "Tint": (m.vec("Tint", (1, 1, 1)), ""), "TintA": (m.scl("TintA", 0), "")}, 3, ("Sub",))
        m.out(x, "", MP.MP_BASE_COLOR)
        m.out(x, "Sub", MP.MP_SUBSURFACE_COLOR)
        m.out(m.node("Constant", r=.72), "", MP.MP_ROUGHNESS)
        m.out(m.node("Constant", r=.22), "", MP.MP_SPECULAR)
        # Les normales suivent le volume du feuillage, pas la face visible
        m.out(m.custom("return float3(0, 0, S);", {"S": (m.node("TwoSidedSign"), "")}, 3), "", MP.MP_NORMAL)
        if name == "M_Buisson":                     # le buisson entier devient transparent des que l'equipe du joueur y entre
            m.out(m.custom("""
int k = (int)(Num + 0.5);
float4 B[12] = { B0, B1, B2, B3, B4, B5, B6, B7, B8, B9, B10, B11 };
float3 q = B[clamp(k / 3, 0, 11)].xyz;
float v = k % 3 == 0 ? q.x : (k % 3 == 1 ? q.y : q.z);
float o = 1 - 0.74 * v;
return o > 0.985 ? 1 : step(InterleavedGradientNoise(Parameters.SvPosition.xy, View.StateFrameIndexMod8), o);
""", {"Num": (m.scl("Numero", 0), ""), **{"B%d" % i: (m.node("CollectionParameter", collection=herbe_collection(), parameter_name="B%d" % i), "") for i in range(NB_BUISSONS // 3)}}, 1), "", MP.MP_OPACITY_MASK)
        if sway:
            gens = {"H%d" % i: (m.node("CollectionParameter", collection=herbe_collection(), parameter_name="H%d" % i), "") for i in range(NB_JOUEURS)}
            m.out(m.custom("""
float a = T * 1.6 + P.x * 0.010 + P.y * 0.008, g = 0.6 + 0.4 * sin(T * 0.5 + P.x * 0.0012);
float3 w = float3(sin(a), cos(a * 0.8) * 0.8, 0) * VA * 7 * g;
float4 H[10] = { H0, H1, H2, H3, H4, H5, H6, H7, H8, H9 };
for (int i = 0; i < 10; ++i)                                  // l'herbe s'ecarte devant les champions que le joueur voit
{
  float2 d = P.xy - H[i].xy; float L = length(d), k = saturate(1 - L / 120) * H[i].w;
  w += float3(d / max(L, 1) * k * 44, -k * k * 30) * VA + float3(sin(T * 13 + P.y * 0.06), cos(T * 11 + P.x * 0.06), 0) * k * VA * 5;
}
return w;
""", {"P": (wp, ""), "T": (m.node("Time"), ""), "VA": (vc, "A"), **gens}, 3), "", MP.MP_WORLD_POSITION_OFFSET)
        m.done()

    # (les noms d'entrees ne doivent pas differer que par la casse : VN et Vn seraient confondus par Unreal)
    # Sol : quatre matieres melangees selon leur relief, roche sur les pentes
    m = Mat("M_Ground")
    wp, vn = m.node("WorldPosition"), m.node("VertexNormalWS")
    x0, x1, y0, y1 = W.L.MIN_X - 1200, W.L.MAX_X + 1200, W.L.MIN_Y - 800, W.L.MAX_Y + 800
    uv0 = m.custom("return float2((P.x - (%.1f)) / %.1f, (P.y - (%.1f)) / %.1f);" % (x0, x1 - x0, y0, y1 - y0), {"P": (wp, "")}, 2)
    uv = m.custom("return -P.xy / 1500.0;", {"P": (wp, "")}, 2)
    ond = "float2 q = -P.xy + float2(sin(P.y / 173 + 1.7 * sin(P.x / 311)), sin(P.x / 197 + 1.3 * sin(P.y / 281))) * 15 + float2(sin(P.y / 61 + 2 * sin(P.x / 97)), sin(P.x / 67 + 2 * sin(P.y / 89))) * 4; "      # les joints ondulent : jamais deux fois la meme dalle
    uvk = m.custom(ond + "return float2(q.x * 0.94 + q.y * 0.34, q.y * 0.94 - q.x * 0.34) / 1500.0;", {"P": (wp, "")}, 2)
    uvq = m.custom(ond + "return float2(q.x * 0.766 - q.y * 0.643, q.y * 0.766 + q.x * 0.643) / 1500.0 + 0.37;", {"P": (wp, "")}, 2)
    uvt = m.custom("return -P.xy / 2100.0;", {"P": (wp, "")}, 2)
    uvr = m.custom("return float2(P.x + P.y * 0.7, -P.z * 1.15) / 900.0;", {"P": (wp, "")}, 2)
    A = lambda n: load(ROOT + "/Art/T_" + n)
    inp = {"P": (wp, ""), "VN": (vn, ""), "S": (tex_node(m, A("Sol"), None, uv0), "RGBA")}
    for k, n, u in (("G", "Herbe", uv), ("D", "Terre", uvt), ("K", "Dalles", uvk), ("Voi", "Voie", uvk), ("Q", "VoieB", uvq), ("F", "Sousbois", uv), ("R", "Roche", uvr)):
        inp[k] = (tex_node(m, A(n + "_C"), None, u, True), "RGBA")
        inp[k + "n"] = (tex_node(m, A(n + "_N"), None, u, True), "RGB")
    inp["MistCol"] = (vide(m, wp), "")
    x = m.custom("""
struct NZ {
  float h(float2 p) { return frac(sin(dot(p, float2(127.1, 311.7))) * 43758.5453); }
  float v(float2 p) { float2 i = floor(p), f = frac(p); f = f * f * (3 - 2 * f); return lerp(lerp(h(i), h(i + float2(1, 0)), f.x), lerp(h(i + float2(0, 1)), h(i + float2(1, 1)), f.x), f.y); }
  float b(float2 p) { return v(p) * 0.5 + v(p * 2.1 + 7) * 0.27 + v(p * 4.3 + 3) * 0.15 + v(p * 8.9 + 1) * 0.08; }
} nz;
float big = smoothstep(0.30, 0.70, nz.b(P.xy / 980.0 + 60.0));
float wd = S.r, wk = S.g, wf = S.b;
// Le dallage tombe en ruine par nappes, davantage loin des bases et au bord des voies
float loin = smoothstep(5600, 3800, abs(P.x));
float base = smoothstep(4540.0, 4600.0, abs(P.x)) * smoothstep(120.0, 160.0, P.z);          // les bases gardent les grandes dalles calmes
float socle = smoothstep(1100.0, 1040.0, length(float2(abs(P.x) - 4560.0, P.y))) * smoothstep(130.0, 160.0, P.z);      // avancee de la base devant le Nexus
base = max(base, socle);
float ant = smoothstep(1010.0, 640.0, length(P.xy - float2(0, -3400.0)) + (nz.b(P.xy / 210.0) - 0.5) * 260.0);      // grotte de l araignee
float jg = max(smoothstep(26.0, 96.0, P.z + (nz.b(P.xy / 150.0) - 0.5) * 34.0) * smoothstep(4640.0, 4560.0, abs(P.x)) * (1 - socle), ant);      // jungle et grotte : sol de donjon, gris et sombre
float ru = smoothstep(0.52, 0.54, nz.b(P.xy / 1250.0) + (1 - wk) * 0.14 + loin * 0.05 - 0.11 + (K.a - 0.5) * 0.02) * (1 - base);
ru = max(ru, jg);
// Bases : quelques pans de dallage ont cede eux aussi, surtout la ou la terre s'amasse
ru = max(ru, smoothstep(0.575, 0.592, nz.b(P.xy / 920.0 + 33.0) + (1 - wk) * 0.15 + (K.a - 0.5) * 0.03) * base);
K = lerp(lerp(Voi, K, base), Q, ru);
// Clarte : le sol reste derriere les personnages. Les dalles gardent leur dessin, mais tout se tient autour d'une seule teinte
float3 moy = lerp(lerp(float3(0.0500, 0.0545, 0.0715), float3(0.0460, 0.0500, 0.0650), base), lerp(float3(0.0440, 0.0475, 0.0620), float3(0.0315, 0.0340, 0.0440), jg), ru);      // les voies, plus claires et bleutees, se detachent de la jungle
K.rgb = max(lerp(moy, K.rgb, lerp(0.40, 0.50, jg)), 0);
D.rgb = lerp(moy * 1.00, D.rgb, 0.30);
// Terre seche dans les joints et les trous : jamais un trait noir et net
float grain = nz.b(P.xy / 17.0);
K.rgb += float3(0.014, 0.012, 0.010) * smoothstep(0.065, 0.015, dot(K.rgb, float3(0.30, 0.55, 0.15))) * (0.35 + 1.30 * grain) * (1 - jg * 0.9);
float2 vn2 = lerp(Voin.xy, Kn.xy, base);
float2 qn = float2(Qn.x * 0.766 + Qn.y * 0.643, Qn.y * 0.766 - Qn.x * 0.643);
// La boue remonte des joints puis recouvre des pans entiers
float boue = smoothstep(0.62, 0.74, nz.b(P.xy / 760.0 + 19.0)) * loin;
wd = max(wd - wk * 0.35 * (1 - base * 0.6), 0) + wk * boue * 1.05;
float pre = smoothstep(0.47, 0.58, nz.b(P.xy / 860.0 + 77.0)) * (1 - wk);      // clairieres d herbe dans la jungle
pre *= 1 - jg * 0.75;
wd *= 1 - pre * 0.80;
wf *= 1 - pre * 0.35;
float wg = saturate(1.05 - max(max(wd, wk), wf) * 1.15 + (big - 0.42) * 0.35) * (1 - jg * 0.62) * (1 - smoothstep(1500.0, 1050.0, length(P.xy - float2(0, -3400.0))) * 0.85);
float4 w = float4(wg, wd, wk * 1.15, wf);
float4 h = float4(G.a * 0.55 + 0.12, D.a * 0.7, K.a * 1.0, F.a * 0.7) * 0.62;
w = w + h * smoothstep(0.0, 0.12, w);
float top = max(max(w.x, w.y), max(w.z, w.w)) - 0.07;                                      // melange franc, borde comme au pinceau
w = max(w - top, 0);
w /= dot(w, 1);
float side = smoothstep(-5200, 5200, P.x);
float3 camp = lerp(float3(0.96, 1.00, 0.99), float3(1.07, 0.95, 0.98), side);
D.rgb = lerp(D.rgb, dot(D.rgb, float3(0.34, 0.50, 0.16)) * float3(1.12, 0.98, 0.88), 0.62 * (1 - jg));      // chemins : terre seche, sans mousse
D.rgb *= lerp(1, 0.78 + 0.44 * grain, 1 - jg);
float2 pk = floor(P.xy / 13.0);                                                              // petits cailloux pris dans la terre
float ph = nz.h(pk);
float2 pf = frac(P.xy / 13.0) - 0.5 - (float2(nz.h(pk + 17.0), nz.h(pk + 41.0)) - 0.5) * 0.55;
D.rgb = lerp(D.rgb, float3(0.120, 0.108, 0.116) * (0.65 + ph * 0.5 + pf.y * 1.6), 0.6 * step(0.92, ph) * smoothstep(0.24, 0.17, length(pf * float2(1.0, 1.35))) * (1 - jg));
G.rgb = lerp(dot(G.rgb, float3(0.32, 0.52, 0.16)) * float3(0.92, 1.03, 1.02), G.rgb, 0.45);      // herbe rase, presque grise : le vert vif reste aux soins
float3 g = G.rgb * lerp(float3(0.78, 0.92, 1.04), float3(1.10, 1.05, 0.90), big);
float3 c = g * w.x + D.rgb * lerp(0.92, 1.14, big) * w.y + K.rgb * lerp(1.02, 1.20, big) * lerp(float3(0.96, 0.99, 1.04), float3(1.04, 1.00, 0.96), smoothstep(0.35, 0.65, nz.b(P.xy / 1700.0 + 5.0))) * w.z + F.rgb * w.w;
float2 n = -(Gn.xy * 0.5 * w.x + Dn.xy * 0.55 * w.y + Fn.xy * 0.7 * w.w);
float2 kn = -vn2;
n += lerp(float2(kn.x * 0.94 - kn.y * 0.34, kn.y * 0.94 + kn.x * 0.34), -qn, ru) * lerp(0.62, 0.74, jg) * w.z;
// Salissures larges : trainees de terre, suie, pierre delavee ; elles ignorent le motif des dalles
float ta = nz.b(P.xy / 460.0 + 11.0), tb = nz.b(P.xy / 130.0 + 71.0);
float tache = smoothstep(0.47, 0.64, ta * 0.72 + tb * 0.28) * (1 - jg);
c *= lerp(1, float3(0.70, 0.66, 0.63), tache * 0.46 * w.z);
c *= lerp(1, float3(1.20, 1.17, 1.13), smoothstep(0.44, 0.32, ta * 0.6 + tb * 0.4) * w.z * (1 - jg) * 0.40);
// Flaques dans les creux
float eau = smoothstep(0.655, 0.673, nz.b(P.xy / 760.0 + 41.0) + (0.42 - lerp(D.a, K.a, saturate(w.z * 1.5))) * 0.10) * smoothstep(0.62, 0.46, lerp(D.a * 0.75, K.a, saturate(w.z * 1.5))) * saturate((wk + wd) * 1.4 - 0.4) * 0.40;
n *= 1 - eau;
c = lerp(c, c * float3(0.34, 0.40, 0.48), eau * 0.85);
// Bases : panneaux sombres cercles de bronze, qui relient les tours, les inhibiteurs et le Nexus
float2 q = float2(6780.0 - abs(P.x), P.y);
float rc = length(q);
float2 s1 = float2(1330.0, 0), s2 = float2(1220.0, 1130.0), s3 = float2(1300.0, 2020.0), s4 = float2(2220.0, 0);
float2 qa = float2(q.x, abs(q.y));
float di = min(min(length(qa - s1), min(length(qa - s2), length(qa - s3))) - 410.0, length(qa - s4) - 636.0);
float da = min(abs(rc - 1330.0), min(abs(rc - 1663.0), abs(rc - 2402.0)));
float db = di < 34.0 ? abs(di) : da;
db = abs(db + (nz.b(P.xy / 75.0 + 3.0) - 0.5) * 13.0);                                        // incrustation usee : le trace tremble
float reste = smoothstep(0.44, 0.50, nz.b(P.xy / 290.0 + 27.0) + (tb - 0.5) * 0.25);          // et manque par endroits
float bz = smoothstep(4560.0, 4600.0, abs(P.x)) * smoothstep(158.0, 166.0, P.z) * smoothstep(202.0, 194.0, P.z) * step(1160.0, rc) * smoothstep(0.93, 0.98, VN.z) * saturate(w.z * 2 - 0.6);
float pan = smoothstep(27.0, 25.0, db) * bz * lerp(0.30, 0.90, reste) * (1 - tache * 0.45);
float met = smoothstep(24.0, 25.5, db) * smoothstep(34.0, 32.5, db) * bz * reste * (1 - tache * 0.75);
float omb = smoothstep(42.0, 34.0, db) * bz * (1 - met) * (1 - pan);
met = 0;                                                                                     // plus de cercles de bronze au sol : juste une bande de pierre plus sombre, a moitie effacee
c = lerp(c, c * float3(0.62, 0.62, 0.68), pan * 0.55);
c *= 1 - omb * 0.12;
c = lerp(c, float3(0.40, 0.235, 0.105) * lerp(0.72, 1.25, nz.b(P.xy / 60.0)), met);
n *= 1 - met * 0.85;
float r = smoothstep(0.86, 0.62, VN.z + (R.a - 0.5) * 0.22);
c = lerp(c, R.rgb, r);
Nrm = normalize(lerp(VN + float3(n, 0), VN + float3(Rn.x * 0.7, -Rn.x * 0.4, -Rn.y) * 0.8, r));
c *= lerp(0.50, 1.0, S.a);
float gris = dot(c, float3(0.32, 0.52, 0.16));
c = lerp(c, gris * float3(0.93, 0.97, 1.06), jg * lerp(0.74, 0.86, ant));                   // presque plus de couleur
c = lerp(c, c * 0.62 + float3(0.0130, 0.0132, 0.0142) * (0.7 + 0.6 * nz.b(P.xy / 95.0)), jg) * lerp(1.0, 0.78, ant);      // la terre reste lisible, jamais noire
c *= lerp(camp, 1.0, jg * 0.7);
float deep = saturate((-P.z - 185.0) / 380.0);
c *= 1 - deep;
Mist = MistCol * deep * deep;
Rgh = lerp(float3(0.90, 0, 0), float3(0.62, 0, 0), w.z * (1 - r) * (1 - tache * 0.8)) * (1 - eau * (1 - r) * 0.88);
Rgh = lerp(Rgh, float3(0.36, 0.85, 0), met);
return c * 0.68;
""", inp, 3, ("Nrm", "Rgh", "Mist"))
    m.out(x, "Mist", MP.MP_EMISSIVE_COLOR)
    m.out(x, "", MP.MP_BASE_COLOR)
    m.out(x, "Nrm", MP.MP_NORMAL)
    q = m.node("ComponentMask", r=True, g=False, b=False, a=False)
    MEL.connect_material_expressions(x, "Rgh", q, "")
    m.out(q, "", MP.MP_ROUGHNESS)
    q = m.node("ComponentMask", r=False, g=True, b=False, a=False)
    MEL.connect_material_expressions(x, "Rgh", q, "")
    m.out(q, "", MP.MP_METALLIC)
    m.out(m.node("Constant", r=.30), "", MP.MP_SPECULAR)
    m.m.set_editor_property("tangent_space_normal", False)
    m.done()
    # Flamme : coque transparente rongee par un bruit qui monte
    m = Mat("M_Flamme", blend_mode=unreal.BlendMode.BLEND_ADDITIVE, shading_model=SM.MSM_UNLIT, two_sided=False, used_with_instanced_static_meshes=True)
    fl = {"UV": (m.node("TextureCoordinate"), ""), "T": (m.node("Time"), ""), "N": (m.node("VertexNormalWS"), ""), "V": (m.node("CameraVectorWS"), ""), "R": (m.node("PerInstanceRandom"), "")}
    m.out(m.custom("""
struct NZ {
  float h(float3 p) { return frac(sin(dot(p, float3(127.1, 311.7, 74.7))) * 43758.5453); }
  float v(float3 p) { float3 i = floor(p), f = frac(p); f = f * f * (3 - 2 * f);
    float a = lerp(lerp(h(i), h(i + float3(1, 0, 0)), f.x), lerp(h(i + float3(0, 1, 0)), h(i + float3(1, 1, 0)), f.x), f.y);
    float b = lerp(lerp(h(i + float3(0, 0, 1)), h(i + float3(1, 0, 1)), f.x), lerp(h(i + float3(0, 1, 1)), h(i + float3(1, 1, 1)), f.x), f.y);
    return lerp(a, b, f.z); }
} z;
float t = T * (1.8 + R * 0.5) + R * 37;
float3 p = float3(N.xy * 1.5 + 5, UV.y * 2.6 - t);
float n = z.v(p) * 0.65 + z.v(p * 2.3 + 9) * 0.35;
float s = pow(saturate(abs(dot(normalize(N), V))), 1.1);
float k = saturate((s * (1.30 - UV.y * 0.95) + (n - 0.5) * 1.15 * (0.35 + UV.y)) * 2.4 - 0.75);
float c = smoothstep(0.55, 1.0, k * (1.12 - UV.y * 0.75));
return (Col * k * 1.25 + lerp(Col, float3(1, 0.66, 0.20), 0.50) * c * 1.05) * smoothstep(0.0, 0.10, UV.y) * (0.9 + 0.1 * sin(T * 11 + R * 40));
""", {**fl, "Col": (m.vec("Color", (1.0, .30, .045)), "")}, 3), "", MP.MP_EMISSIVE_COLOR)
    m.out(m.custom("float a = T * 5.2 + R * 40 - UV.y * 4; return float3(sin(a), cos(a * 0.83 + 1), 0) * UV.y * UV.y * 6;", {k: fl[k] for k in ("UV", "T", "R")}, 3), "", MP.MP_WORLD_POSITION_OFFSET)
    m.done()
    for s, c in (("_Bleu", (.05, .32, 1.0)), ("_Rouge", (1.0, .07, .04))):
        mi = mat_instance("MI_Flamme" + s, "M_Flamme")
        MEL.set_material_instance_vector_parameter_value(mi, "Color", unreal.LinearColor(*c, 1))
        EAL.save_loaded_asset(mi)
    # Cristal : facettes franches, coeur lumineux et veines vues en profondeur a travers la pierre
    m = Mat("M_Crystal", used_with_instanced_static_meshes=True)
    MV, PV = unreal.MaterialVectorCoordTransformSource, unreal.MaterialPositionTransformSource
    n, v, wp = m.node("PixelNormalWS"), m.node("CameraVectorWS"), m.node("WorldPosition")
    loc = {}
    for q, src in (("Nl", n), ("Vl", v)):
        t = m.node("Transform", transform_source_type=MV.TRANSFORMSOURCE_WORLD, transform_type=unreal.MaterialVectorCoordTransform.TRANSFORM_LOCAL)
        MEL.connect_material_expressions(src, "", t, "")
        loc[q] = (t, "")
    t = m.node("TransformPosition", transform_source_type=PV.TRANSFORMPOSSOURCE_WORLD, transform_type=PV.TRANSFORMPOSSOURCE_LOCAL)
    MEL.connect_material_expressions(wp, "", t, "")
    c = tex_node(m, load(ROOT + "/Art/T_Crystal_C"), "TexC")
    x = m.custom("""
struct NZ {
  float h(float3 p) { return frac(sin(dot(p, float3(127.1, 311.7, 74.7))) * 43758.5453); }
  float v(float3 p) { float3 i = floor(p), f = frac(p); f = f * f * (3 - 2 * f);
    float a = lerp(lerp(h(i), h(i + float3(1, 0, 0)), f.x), lerp(h(i + float3(0, 1, 0)), h(i + float3(1, 1, 0)), f.x), f.y);
    float b = lerp(lerp(h(i + float3(0, 0, 1)), h(i + float3(1, 0, 1)), f.x), lerp(h(i + float3(0, 1, 1)), h(i + float3(1, 1, 1)), f.x), f.y);
    return lerp(a, b, f.z); }
} z;
float rouge = saturate((Team.r - Team.b) * 1.2);
float lum = dot(C.rgb, float3(0.30, 0.59, 0.11));
float key = saturate(dot(N, normalize(float3(-0.45, 0.35, 0.82))));
float fr = pow(1 - saturate(dot(N, V)), 2.6);
float3 nl = normalize(Nl), r = refract(-normalize(Vl), nl, 0.66);
float veine = 0, nuage = 0;
for (int i = 1; i <= 3; i++) {                                    // trois profondeurs dans la pierre
  float3 q = P + r * (i * 15.0);
  float a = z.v(float3(q.xy * 0.045, q.z * 0.016) + i * 7.3 + float3(0, 0, -T * 0.05));
  veine += smoothstep(0.075, 0.0, abs(a - 0.5)) * (1.1 - i * 0.25);
  nuage += a * 0.333;
}
float3 rd = float3(r.xy, 0); float d2 = max(dot(rd, rd), 1e-3);
float3 c0 = P + r * clamp(-dot(P.xy, r.xy) / d2, 0, 160);
float coeur = exp(-dot(c0.xy, c0.xy) / 420.0) * exp(-pow((c0.z - 82) / 62.0, 2)) * (0.86 + 0.14 * sin(T * 1.6));
float3 sombre = Team * Team * 0.16 + Team * 0.035;
float3 vif = lerp(Team, lerp(float3(0.30, 0.80, 1.0), float3(1.0, 0.14, 0.03), rouge), 0.40);
float3 clair = lerp(float3(0.72, 0.95, 1.0), float3(1.0, 0.38, 0.14), rouge);
float3 e = lerp(sombre, Team * 0.42, pow(key, 1.5)) * (0.55 + 0.75 * nuage) * (0.55 + 0.75 * lum);
e += vif * (veine * 0.24 + coeur * 0.34) + clair * coeur * coeur * 0.13;
e += vif * fr * 0.34 + clair * smoothstep(0.62, 0.95, lum) * 0.16;
e *= lerp(1.0, 0.72, rouge) * Force;
Emis = e + Flash * float3(0.55, 0.45, 0.40);
return lerp(sombre, Team, 0.35) * (0.35 + 0.65 * lum) * 0.55;
""", {**loc, "N": (n, ""), "V": (v, ""), "P": (t, ""), "C": (c, "RGBA"), "T": (m.node("Time"), ""), "Team": (m.vec("TeamColor", (.05, .30, 1.0)), ""), "Flash": (m.scl("Flash", 0), ""), "Force": (m.scl("Force", 1.0), "")}, 3, ("Emis",))
    m.out(x, "", MP.MP_BASE_COLOR)
    m.out(x, "Emis", MP.MP_EMISSIVE_COLOR)
    m.out(m.node("Constant", r=.14), "", MP.MP_ROUGHNESS)
    m.out(m.node("Constant", r=.62), "", MP.MP_SPECULAR)
    m.out(tex_node(m, load(ROOT + "/Art/T_Crystal_N"), "TexN"), "RGB", MP.MP_NORMAL)
    m.done()
    # Brume qui flotte dans le vide autour de la carte
    m = Mat("M_Void", shading_model=SM.MSM_UNLIT)
    m.out(vide(m, m.node("WorldPosition")), "", MP.MP_EMISSIVE_COLOR)
    m.done()
    for name, parent, col, a in (("MI_Herbe_Nuit", "M_Plant", (.13, .44, .46), .70), ("MI_Herbe_Teal", "M_Plant", (.30, .80, .85), .55)):
        mi = mat_instance(name, parent)
        MEL.set_material_instance_vector_parameter_value(mi, "Tint", unreal.LinearColor(*col, 1))
        MEL.set_material_instance_scalar_parameter_value(mi, "TintA", a)
        EAL.save_loaded_asset(mi)
    for i in range(NB_BUISSONS):
        mi = mat_instance("MI_Buisson%d" % i, "M_Buisson")
        MEL.set_material_instance_scalar_parameter_value(mi, "Numero", i)
        EAL.save_loaded_asset(mi)
    log("matieres faites")


def step_post():
    """Lecture de l'ecran, dans l'ordre de Riot : decor, personnages, effets. Le decor perd sa couleur, le hors-vue sa lumiere."""
    import build_world as W
    BL, MD = unreal.BlendableLocation, unreal.MaterialDomain
    ST = unreal.SceneTextureId
    m = Mat("M_Calme", material_domain=MD.MD_POST_PROCESS, blendable_location=BL.BL_SCENE_COLOR_BEFORE_DOF)
    inp = {k: (m.node("SceneTexture", scene_texture_id=v), "Color") for k, v in (("C", ST.PPI_POST_PROCESS_INPUT0), ("St", ST.PPI_CUSTOM_STENCIL), ("Cd", ST.PPI_CUSTOM_DEPTH), ("Sd", ST.PPI_SCENE_DEPTH))}
    inp.update({"Garde": (m.scl("Garde", .54), ""), "Pierre": (m.scl("Pierre", .55), ""), "Survol": (m.scl("Survol", 0), ""), "Soleil": (m.scl("Soleil", 0), "")})
    m.out(m.custom("""
float3 c = C.rgb;
float u = St.r > 0.5 && Cd.r < Sd.r + 14.0 ? (St.r > 1.5 && St.r < 2.5 ? Pierre : 1.0) : 0.0;
float l = dot(c, float3(0.30, 0.55, 0.15));
float mx = max(c.r, max(c.g, c.b)), mn = min(c.r, min(c.g, c.b));
float s = (mx - mn) / max(mx, 0.0001);
float feu = saturate((c.r - c.b) / max(mx, 0.0001) * 1.8 - 0.55) * smoothstep(0.60, 1.7, l);      // flammes et lampes : l'orange reste
float k = lerp(Garde * lerp(1.0, 0.72, smoothstep(0.30, 0.75, s)), 0.92, feu);                      // plus une couleur est vive, plus elle est calmee
float chaud = saturate((c.r - c.b) / max(mx, 0.0001) * 2.4 - 0.20) * smoothstep(0.10, 0.45, l);        // la lueur des feux sur la pierre reste chaude
k = lerp(k, 1.0, chaud * 0.85);
float3 lune = lerp(float3(0.70, 0.90, 1.36), float3(0.90, 0.98, 1.12), smoothstep(0.03, 0.40, l));     // ombres bleu nuit, lumieres presque neutres
k = lerp(k, max(k, 0.90), Soleil); lune = lerp(lune, float3(1.06, 1.00, 0.86), Soleil);                // plein jour du mode survie : les couleurs du monde ressortent
float3 e = lerp(l * lune, c, k) + float3(0.0010, 0.0017, 0.0044);
float lf = 1.0 * (1 - exp(-l / 1.0));                                                                  // une flamme reste orange au lieu de virer au blanc
e = lerp(e, lf * lerp(float3(2.10, 0.55, 0.07), float3(2.10, 0.76, 0.14), smoothstep(0.55, 0.95, lf)), feu * 0.85);
float3 fin = lerp(e, c, u);
if (Survol > 0.5 && St.r < 2.5)                                                                        // lisere de l'unite sous le curseur
{
  float2 q = GetDefaultSceneTextureUV(Parameters, 25), px = GetSceneTextureViewSize(25).zw; float o = 0, t = 0;
  [unroll] for (int i = 0; i < 12; ++i)
  {
    float a = i * 0.5236; float2 dd = float2(cos(a), sin(a)) * (i % 2 ? 1.1 : 2.1);
    float s1 = SceneTextureLookup(q + dd * px, 25, false).r; if (s1 > 2.5) { o += 1; t = s1; }
  }
  fin = lerp(fin, t > 3.5 ? float3(0.10, 0.62, 0.95) : float3(1.0, 0.10, 0.05), saturate(o / 4.0) * 0.9);
}
return fin;
""", inp, 3), "", MP.MP_EMISSIVE_COLOR)
    m.done()

    m = Mat("M_Nuit", material_domain=MD.MD_POST_PROCESS, blendable_location=BL.BL_SCENE_COLOR_BEFORE_BLOOM)
    wp = m.node("WorldPosition")
    ca = m.node("VectorParameter", parameter_name="Cadre", default_value=unreal.LinearColor(W.L.MIN_X, W.L.MIN_Y, W.L.MAX_X - W.L.MIN_X, W.L.MAX_Y - W.L.MIN_Y))
    uv = m.custom("return (P.xy - O.xy) / float2(O.z, L);", {"P": (wp, ""), "O": (ca, ""), "L": (ca, "A")}, 2)
    vue = tex_node(m, load("/Engine/EngineResources/WhiteSquareTexture"), "Vue", uv)
    m.out(m.custom("""
float3 c = C.rgb;
float v = smoothstep(0.06, 0.94, Vu.r);
v = lerp(1.0, v, Force);
float l = dot(c, float3(0.30, 0.55, 0.15)), mx = max(c.r, max(c.g, c.b));
float feu = saturate((c.r - c.b) / max(mx, 0.0001) * 1.8 - 0.55) * smoothstep(0.45, 1.5, l);
float chaud = saturate((c.r - c.b) / max(mx, 0.0001) * 2.4 - 0.20) * smoothstep(0.10, 0.45, l);
float3 n = lerp(l * float3(0.72, 0.91, 1.32), c, lerp(0.45, 1.0, chaud)) * Sombre;
n = lerp(n, c * 0.42, feu);
float3 f = lerp(n, c, v);
if (Zone.z > 1.0)                                                                                      // battle royale : au-dela du cercle, la toile a pris le terrain
{
  float2 d = P.xy - Zone.xy; float R = length(d), e = R - Zone.z, an = atan2(d.y, d.x);
  float dehors = smoothstep(0.0, 260.0, e) * ZoneF, l2 = dot(f, float3(0.30, 0.55, 0.15));
  float n0 = floor(an * Zone.z / 170.0), h0 = frac(sin(n0 * 91.7) * 4375.8), h1 = frac(sin(n0 * 37.3 + 4.1) * 7219.3);
  float fr = abs(frac(an * Zone.z / 170.0) - 0.5 + 0.22 * sin(e * 0.013 + h0 * 6.28)) * 170.0;          // fils tendus vers l'exterieur
  float brin = exp(-fr * fr / 34.0) * step(0.30, h1) * smoothstep(-6.0, 30.0, e) * exp(-max(e, 0.0) / (260.0 + 900.0 * h0));
  float tr = 0.0; [unroll] for (int i = 1; i < 4; ++i) { float ec = i * i * 74.0 + 26.0 * sin(an * Zone.z / 90.0 + i * 2.1); tr += exp(-pow((e - ec) / 5.5, 2.0)) * (1.0 - i * 0.26); }
  float bord = exp(-e * e / 90.0) + 0.30 * exp(-e * e / 5200.0) * (0.75 + 0.25 * sin(T * 1.7 + an * 40.0));
  f = lerp(f, lerp(l2 * float3(0.95, 0.80, 1.30), f, 0.30) * 0.50 + float3(0.010, 0.004, 0.020), dehors * 0.86);
  f += ZoneF * (bord * float3(0.95, 0.78, 1.25) * 0.75 + (brin * 0.55 + tr * 0.30) * float3(0.80, 0.70, 1.10) * 0.55);
}
return f;
""", {"C": (m.node("SceneTexture", scene_texture_id=ST.PPI_POST_PROCESS_INPUT0), "Color"), "Vu": (vue, "RGBA"), "Force": (m.scl("Force", 0), ""), "Sombre": (m.scl("Sombre", .52), ""), "P": (wp, ""), "T": (m.node("Time"), ""), "Zone": (m.vec("Zone", (0, 0, 0)), ""), "ZoneF": (m.scl("ZoneF", 0), "")}, 3), "", MP.MP_EMISSIVE_COLOR)
    m.done()


def step_runes():
    """Runes des autels : eteintes tant que Avance ne les a pas atteintes, puis allumees l'une apres l'autre."""
    m = Mat("M_RunesAutel", blend_mode=unreal.BlendMode.BLEND_ADDITIVE, shading_model=unreal.MaterialShadingModel.MSM_UNLIT, two_sided=True)
    x = m.custom("""
float n = 24, i = floor(UV.x * n), k = saturate(Avance * n - i);
float neuf = k * saturate(1 - (Avance * n - i - 1) * 0.55) * Vif;                        // la derniere allumee brille plus fort
float bat = 0.86 + 0.14 * sin(T * 2.2 + i * 1.7);
float bord = 1 - pow(abs(VC.g * 2 - 1), 2.0);
float lame = VC.r * pow(1 - UV.y, 2.2) * bord * (0.20 * Vif + 0.75 * neuf);
float trait = (1 - VC.r) * bord * (0.55 + 1.6 * neuf);
return Team * k * (lame + trait) * bat * Eclat;
""", {"UV": (m.node("TextureCoordinate"), ""), "VC": (m.node("VertexColor"), ""), "T": (m.node("Time"), ""), "Team": (m.vec("TeamColor", (.5, .4, 1)), ""), "Avance": (m.scl("Avance", 0), ""), "Vif": (m.scl("Vif", 0), ""), "Eclat": (m.scl("Eclat", 1), "")}, 3)
    m.out(x, "", MP.MP_EMISSIVE_COLOR)
    m.done()


def step_fx():
    """Matiere des particules : la carte graphique calcule le vol de chaque grain a partir de ses 24 nombres (voir MobaParticules.cpp)."""
    m = Mat("M_Particule", blend_mode=unreal.BlendMode.BLEND_ALPHA_COMPOSITE, shading_model=unreal.MaterialShadingModel.MSM_UNLIT, two_sided=True, used_with_instanced_static_meshes=True)
    inp = {"D%d" % i: (m.node("PerInstanceCustomData3Vector", data_index=i * 3), "") for i in range(8)}
    inp.update({"UV": (m.node("TextureCoordinate"), ""), "T": (m.node("Time"), ""), "Cam": (m.node("CameraPositionWS"), ""), "WP": (m.node("WorldPosition", world_position_shader_offset=unreal.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS), "")})
    x = m.custom("""
struct HZ { float3 r(float2 p) { return frac(sin(float3(dot(p, float2(127.1, 311.7)), dot(p, float2(269.5, 183.3)), dot(p, float2(419.2, 371.9)))) * 43758.5453); } } hz;
float vie = max(abs(D2.y), 0.001), boucle = D2.y < 0 ? 1 : 0;
float tt = T - D2.x, tour = boucle > 0 ? floor(tt / vie) : 0;
float a = tt / vie - tour, vis = boucle > 0 ? 1 : step(-0.004, tt) * step(a, 1);
a = saturate(a);
float t = a * vie, k = D3.z;
float3 j = hz.r(float2(frac(dot(D0, float3(0.0137, 0.0371, 0.0719)) + D2.x * 1.37) * 97, fmod(tour, 311)));
float3 q = D0 + float3((j.xy * 2 - 1) * D7.y, (j.z * 2 - 1) * D7.z);
q += D1 * (k > 0.01 ? (1 - exp(-k * t)) / k : t);
q.z -= 0.5 * D2.z * t * t;
q += D7.x * min(1, t * 1.5) * float3(sin(t * 1.9 + j.x * 6.28), sin(t * 1.6 + j.y * 6.28), 0.5 * sin(t * 2.3 + j.z * 6.28));
float taille = lerp(D3.x, D3.y, boucle > 0 ? a : 1 - (1 - a) * (1 - a));
float op = D6.z * vis * (boucle > 0 ? smoothstep(0, 0.16, a) * (1 - smoothstep(0.72, 1, a)) : 1 - a * a);
float2 c = float2(UV.x * 2 - 1, 1 - UV.y * 2) * float2(1, D5.z);
float pose = D5.y, an = D6.x + D6.y * t, sa = sin(an), ca = cos(an);
float2 r = float2(c.x * ca - c.y * sa, c.x * sa + c.y * ca);
float3 vers = normalize(Cam - q), off;
if (pose < 0.5) off = ResolvedView.ViewRight * r.x + ResolvedView.ViewUp * r.y;
else if (pose < 1.5) { float3 d = D1 * exp(-k * t) - float3(0, 0, D2.z * t); d /= max(length(d), 0.0001); float3 co = cross(d, vers); off = co / max(length(co), 0.001) * c.x + d * c.y; }
else if (pose < 2.5) { off = float3(r, 0); q += vers * 18; }
else { float3 co = cross(float3(0, 0, 1), vers); off = co / max(length(co), 0.001) * c.x + float3(0, 0, c.y + D5.z); }
float im = floor(D5.x + 0.001);
Va = D4;
Vb = float3((fmod(im, 4) + lerp(0.012, 0.988, UV.x)) / 4, (floor(im / 4) + lerp(0.012, 0.988, UV.y)) / 4, op);
Vc = float3(saturate((D5.x - im) / 0.9), a, pose > 1.5 && pose < 2.5 ? 0 : saturate(taille / 25));
return op > 0.002 ? q + off * taille - WP : float3(0, 0, -6000) - WP;
""", inp, 3, ("Va", "Vb", "Vc"))
    m.out(x, "", MP.MP_WORLD_POSITION_OFFSET)
    I = []
    for k in ("Va", "Vb", "Vc"):
        v = m.node("VertexInterpolator")
        if not MEL.connect_material_expressions(x, k, v, "VS") and not MEL.connect_material_expressions(x, k, v, ""):
            log("interpolateur refuse", k)
        I.append((v, ""))
    uv = m.custom("return B.xy;", {"B": I[1]}, 2)
    tx = tex_node(m, load(ROOT + "/Art/T_Particules"), uv=uv)
    df = m.node("DepthFade", opacity_default=1.0, fade_distance_default=45.0)
    o = m.custom("""
float d = saturate((C.y - 0.45) / 0.55);
float op = B.z * TX.r * smoothstep(d * 1.2 - 0.2, d * 1.2, TX.b) * lerp(1, DF, C.z);      // la forme se ronge en fin de vie
float3 lumiere = A * (0.60 + TX.g) + pow(TX.g, 3) * 0.45 * max(A.r, max(A.g, A.b)), matiere = A * lerp(0.55, 1.55, TX.g);
Emi = lerp(matiere, lumiere, C.x) * op;
return op * (1 - C.x);
""", {"A": I[0], "B": I[1], "C": I[2], "TX": (tx, "RGB"), "DF": (df, "")}, 1, ("Emi",))
    m.out(o, "Emi", MP.MP_EMISSIVE_COLOR)
    m.out(o, "", MP.MP_OPACITY)
    m.done()
    log("matiere des particules faite")


def vide(m, wp):
    """Couleur de la brume du vide : nappes lentes, bleu-vert a gauche, violet a droite."""
    return m.custom("""
struct N {
  float h(float2 p) { return frac(sin(dot(p, float2(127.1, 311.7))) * 43758.5453); }
  float v(float2 p) { float2 i = floor(p), f = frac(p); f = f * f * (3 - 2 * f); return lerp(lerp(h(i), h(i + float2(1, 0)), f.x), lerp(h(i + float2(0, 1)), h(i + float2(1, 1)), f.x), f.y); }
  float b(float2 p) { return v(p) * 0.5 + v(p * 2.1 + 7) * 0.27 + v(p * 4.3 + 3) * 0.15 + v(p * 8.9 + 1) * 0.08; }
} q;
float2 u = P.xy / 2100.0;
float n = q.b(u + T * float2(0.020, 0.008) + q.b(u * 1.7 - T * 0.014) * 1.3);
float s = smoothstep(-6000, 6000, P.x);
float3 lo = lerp(float3(0.0035, 0.0085, 0.0130), float3(0.0080, 0.0050, 0.0135), s);
float3 hi = lerp(float3(0.018, 0.070, 0.082), float3(0.056, 0.028, 0.088), s);
return lerp(lo, hi, smoothstep(0.34, 0.80, n)) * Force;
""", {"P": (wp, ""), "T": (m.node("Time"), ""), "Force": (m.scl("Force", 1.0), "")}, 3)


def mat_instance(name, parent):
    p = ROOT + "/Materials/" + name
    mi = load(p) or TOOLS.create_asset(name, ROOT + "/Materials", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    MEL.set_material_instance_parent(mi, load(ROOT + "/Materials/" + parent))
    return mi


def instance(name, parent="M_Prop", suffix="", team=None):
    """Instance de matiere avec les trois textures cuites de l'objet."""
    mi = mat_instance("MI_" + name + suffix, parent)
    for k in "CNM":
        MEL.set_material_instance_texture_parameter_value(mi, "Tex" + k, load(ROOT + "/Art/T_%s_%s" % (name, k)))
    if team:
        MEL.set_material_instance_vector_parameter_value(mi, "TeamColor", unreal.LinearColor(*team, 1))
    EAL.save_loaded_asset(mi)
    return mi

# ----------------------------------------------------------------- Maillages
# Pierres sculptees au sol : part de terre et de poussiere
SALIS = {"Fountain": .80, "NexusBase": .50, "InhibBase": .50, "GrandEsc0": .85, "GrandEsc1": .85, "GrandEsc2": .85, "GrandEsc3": .85, "Gradins": .90, "EstradeT": .85, "EstradeN": .80, "Pad": .75, "PadN": .75, "Enceinte": .55, "Terrasse": .55, "MurB0": .55, "MurB1": .55, "Mur0": .50, "Mur1": .50, "Barriere0": .50, "Barriere1": .50, "K_Marche0": .70, "K_Marche1": .70, "K_Marche2": .70, "K_Marche3": .70, "K_Muraille0": .45, "K_Muraille1": .45}


def read_mesh(path, enc=False, tint=None):
    with open(path, "rb") as h:
        nv, nt = struct.unpack("<II", h.read(8))

        def rd(code, n):
            a = array.array(code)
            a.frombytes(h.read(n * 4))
            return a
        v, n, u, c, t = rd("f", nv * 3), rd("f", nv * 3), rd("f", nv * 2), rd("f", nv * 4), rd("i", nt * 3)
    b = unreal.GeometryScriptSimpleMeshBuffers()
    V, V2, LC, IV = unreal.Vector, unreal.Vector2D, unreal.LinearColor, unreal.IntVector
    b.vertices = [V(*q) for q in zip(v[0::3], v[1::3], v[2::3])]
    b.normals = [V(*q) for q in zip(n[0::3], n[1::3], n[2::3])]
    b.uv0 = [V2(*q) for q in zip(u[0::2], u[1::2])]
    if enc:
        c = array.array("f", [x if i % 4 == 3 else max(x, 0) ** .5 for i, x in enumerate(c)])
    b.vertex_colors = [LC(*(tint(*q) if tint else q)) for q in zip(c[0::4], c[1::4], c[2::4], c[3::4])]
    b.triangles = [IV(*q) for q in zip(t[0::3], t[1::3], t[2::3])]
    dm = unreal.DynamicMesh()
    unreal.GeometryScript_MeshEdits.append_buffers_to_mesh(dm, b, 0)
    return dm, nt


def step_mesh():
    n = 0
    for f in sorted(os.listdir(ART)):
        if not f.endswith(".mesh") or not f.startswith("SM_") or not wanted(f):
            continue
        name = f[:-5]
        short, ter, vc = name[3:], name.startswith("SM_Terrain"), name.startswith(VC)
        unit = name.startswith(UNITS)
        dm, nt = read_mesh(os.path.join(ART, f), vc)
        o = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
        o.enable_recompute_normals, o.enable_recompute_tangents = False, not vc
        o.enable_collision = ter
        o.collision_mode = unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE if ter else unreal.CollisionTraceFlag.CTF_USE_DEFAULT
        nan = not unit and not ter and short not in ("Bolt", "Shard", "Web", "Crystal", "Relic", "Flamme", "Quad", "RunesAutel")
        s = unreal.MeshNaniteSettings()
        s.set_editor_property("enabled", nan)
        if vc and nan:
            s.set_editor_property("shape_preservation", unreal.NaniteShapePreservation.PRESERVE_AREA)
        o.set_editor_property("enable_nanite", nan)
        o.set_editor_property("nanite_settings", s)
        path = ROOT + "/Meshes/" + name
        if EAL.does_asset_exist(path):
            EAL.delete_asset(path)
        r = unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm, path, o)
        sm = r[0] if isinstance(r, tuple) else r
        if not sm:
            log("ECHEC " + name)
            continue
        if ter:
            mt = next((load(ROOT + "/Materials/M_Sol" + k) for k in ("Val", "Pont", "Cratere") if short.startswith("Terrain" + k)), None) or load(ROOT + "/Materials/M_Ground")
        elif short == "Flamme":
            mt = load(ROOT + "/Materials/M_Flamme")
        elif short == "RunesAutel":
            mt = load(ROOT + "/Materials/M_RunesAutel")
        elif short == "Quad":
            mt = load(ROOT + "/Materials/M_Particule")
        elif short == "Crystal":
            mt = load(ROOT + "/Materials/M_Crystal")
        elif vc:
            mt = load(ROOT + "/Materials/" + ("M_Plant" if name.startswith(SWAY) else "M_Leaf"))
        elif load(ROOT + "/Art/T_%s_C" % short):
            mt = instance(short, "M_Unit" if unit else "M_Prop")
        else:
            mt = load(ROOT + "/Materials/M_FxSolid")
        sm.set_material(0, mt)
        EAL.save_loaded_asset(sm)
        n += 1
        log("%s : %d triangles, %s" % (name, nt, mt.get_name() if mt else "SANS MATIERE"))
    # Lueurs contenues : les facettes et les couleurs restent lisibles
    for q, g, b in (("ChampA", .9, .50), ("ChampB", .9, .50), ("ChampC", .9, .50), ("Eggs", .55, .42), ("Cocoon", 1.0, .40), ("Terreau0", 0, .62), ("Terreau1", 0, .62), ("Terreau2", 0, .62), ("NexusBase", .55, 1.0), ("InhibBase", .55, 1.0), ("Talus0", 0, .85), ("Talus1", 0, .85), ("Talus2", 0, .85), ("K_Marche0", 0, .47), ("K_Marche1", 0, .47), ("K_Marche2", 0, .47), ("K_Marche3", 0, .47), ("NicheGolem", 0, 1.9), ("NicheWolf", 0, 1.9), ("NicheWisp", 0, 1.9)):
        if load(ROOT + "/Art/T_%s_C" % q):
            mi = instance(q)
            MEL.set_material_instance_scalar_parameter_value(mi, "Glow", g)
            MEL.set_material_instance_scalar_parameter_value(mi, "Gain", b)
            EAL.save_loaded_asset(mi)
    for s, c in (("_Bleu", (.06, .32, 1.0)), ("_Rouge", (1.0, .07, .05))):
        for q in ("PilierT", "Terrasse", "Enceinte", "Portail", "Statue", "Pad", "PadN", "EstradeT", "EstradeN", "K_Banniere0", "K_Banniere1", "K_Cristal2"):
            if load(ROOT + "/Art/T_%s_C" % q):
                mi = instance(q, "M_Prop", s, c)
                if q in SALIS:
                    MEL.set_material_instance_scalar_parameter_value(mi, "Salete", SALIS[q])
                    EAL.save_loaded_asset(mi)
    for q, v in SALIS.items():
        if load(ROOT + "/Art/T_%s_C" % q):
            mi = instance(q)
            MEL.set_material_instance_scalar_parameter_value(mi, "Salete", v)
            EAL.save_loaded_asset(mi)
    log("maillages : %d" % n)


# ----------------------------------------------------------------- Champions
def squelettes():
    """Mannequin sur lequel chaque nouveau champion a ete sculpte : numero lu dans CHAMPIONS_60.md, squelette dans Art/h_<nom>.py."""
    import re
    art, D = os.path.join(os.path.dirname(W.HERE), "Art"), {}
    for n, nom in re.findall(r"^### (\d+) - (\w+)", open(os.path.join(art, "CHAMPIONS_60.md"), encoding="utf-8").read(), re.M):
        f = os.path.join(art, "h_%s.py" % nom.lower())
        r = re.findall(r'^\s*rig\("(Manny|Quinn)"\)', open(f, encoding="utf-8").read(), re.M) if os.path.exists(f) else []
        if r:
            D[int(n)] = r[-1]
    return D


def step_hero():
    """Pose chaque champion sculpte sur le squelette du mannequin : poids copies du corps le plus proche, ou fixes par l'etiquette du sommet."""
    import time

    import skin_tags as S
    GA, GB, GN = unreal.GeometryScript_AssetUtils, unreal.GeometryScript_BoneWeights, unreal.GeometryScript_NewAssetUtils
    src = {}
    corps = squelettes()
    for i, name in [(k, "SK_H%d" % k) for k in range(90)] + [(66, "SK_H66B")]:      # Magda a deux corps : marteau et canon, une seule matiere
        f = os.path.join(ART, name + ".mesh")
        if not wanted(name) or not os.path.exists(f):
            continue
        t0 = time.time()
        body = "SKM_Manny_Simple" if i in (0, 3, 4, 8, 9, 10, 12, 15, 16, 19, 21, 24, 25, 26, 27, 29) or corps.get(i) == "Manny" else "SKM_Quinn_Simple"
        sk = load("/Game/Characters/Mannequins/Meshes/" + body)
        if body not in src:
            d = unreal.DynamicMesh()
            GA.copy_mesh_from_skeletal_mesh(sk, d, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD())
            src[body] = d
        with open(f, "rb") as h:
            nv, nt = struct.unpack("<II", h.read(8))
            P = array.array("f")
            P.frombytes(h.read(nv * 12))
            h.seek(8 + nv * 32)
            C = array.array("f")
            C.frombytes(h.read(nv * 16))
        dm, nt = read_mesh(f, tint=lambda r, g, b, a: (g, 0, 0, 1))
        GB.copy_bones_from_mesh(src[body], dm)
        GB.transfer_bone_weights_from_mesh(src[body], dm)      # par defaut : point le plus proche
        bone, memo, bad = {}, {}, set()

        def index(b):
            if b not in bone:
                r = GB.get_bone_index(dm, b)
                r = r if isinstance(r, tuple) else (r,)
                bone[b] = [q for q in r if isinstance(q, int) and not isinstance(q, bool)][0]
                if bone[b] < 0:
                    bad.add(b)
            return bone[b]
        n = 0
        for v in range(nv):
            tag = int(round(C[v * 4]))
            x, y, z = P[v * 3], P[v * 3 + 1], P[v * 3 + 2]
            key = tag if S.TAGS[tag] not in ("skirt", "cape", "hair", "poncho") else (tag, int(x), int(z))
            if key not in memo:
                w = S.weights(tag, x, y, z)
                L = None
                if w:
                    L = []
                    for b, q in w.items():
                        if q > .003:
                            e = unreal.GeometryScriptBoneWeight()
                            e.bone_index, e.weight = index(b), q
                            L.append(e)
                memo[key] = L
            if memo[key]:
                GB.set_vertex_bone_weights(dm, v, memo[key])
                n += 1
        path = ROOT + "/Meshes/" + name
        if EAL.does_asset_exist(path):
            EAL.delete_asset(path)
        o = unreal.GeometryScriptCreateNewSkeletalMeshAssetOptions()
        o.enable_recompute_normals, o.enable_recompute_tangents, o.use_mesh_bone_proportions = False, True, True
        mi = instance("H%d" % i, "M_Champion")
        r = GN.create_new_skeletal_mesh_asset_from_mesh(dm, sk.get_editor_property("skeleton"), path, o)
        new = [q for q in (r if isinstance(r, tuple) else (r,)) if isinstance(q, unreal.SkeletalMesh)]
        if not new:
            log("ECHEC " + name, r)
            continue
        new = new[0]
        ms = unreal.SkeletalMaterial()
        ms.set_editor_property("material_interface", mi)
        ms.set_editor_property("material_slot_name", "Corps")
        new.set_editor_property("materials", [ms])
        new.set_editor_property("physics_asset", sk.get_editor_property("physics_asset"))
        EAL.save_loaded_asset(new)
        log("%s : %d sommets, %d poids imposes, os absents %s, %.0f s" % (name, nv, n, sorted(bad), time.time() - t0))


def step_level():
    W.step_level()


def run():
    for st in os.environ.get("MOBA_STEPS", "tex,mat,mesh").split(","):
        try:
            log("== " + st)
            globals()["step_" + st]()
        except Exception:
            unreal.log_error("[MOBA] ERREUR dans %s\n%s" % (st, traceback.format_exc()))
    log("TERMINE")
