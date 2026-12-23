"""A lancer dans Unreal : importe les ressources de Saved/Gen et construit la carte.

Etapes choisies par la variable MOBA_STEPS (defaut : tout) : textures,audio,materials,meshes,level
"""
import array
import math
import os
import random
import struct
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import layout as L

GEN = os.path.join(os.path.dirname(HERE), "Saved", "Gen")
ROOT = "/Game/Moba"
EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary
TOOLS = unreal.AssetToolsHelpers.get_asset_tools()
STEPS = os.environ.get("MOBA_STEPS", "textures,audio,materials,meshes,level").split(",")


def log(*m):
    unreal.log("[MOBA] " + " ".join(str(x) for x in m))


# ----------------------------------------------------------------- Import
def import_files(ext, dest):
    tasks = []
    for f in sorted(os.listdir(GEN)):
        if f.endswith(ext):
            t = unreal.AssetImportTask()
            t.filename = os.path.join(GEN, f)
            t.destination_path = dest
            t.automated = t.replace_existing = t.save = True
            tasks.append(t)
    TOOLS.import_asset_tasks(tasks)
    return [os.path.splitext(os.path.basename(t.filename))[0] for t in tasks]


def step_textures():
    for n in import_files(".png", ROOT + "/Textures"):
        t = EAL.load_asset(ROOT + "/Textures/" + n)
        if n == "T_Detail":
            t.set_editor_property("srgb", False)
            t.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_VECTOR_DISPLACEMENTMAP)
        else:
            t.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_EDITOR_ICON)
            t.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_UI)
            t.set_editor_property("never_stream", True)
        EAL.save_loaded_asset(t)


def step_audio():
    import_files(".wav", ROOT + "/Audio")


# ----------------------------------------------------------------- Materiaux
MP = unreal.MaterialProperty


class Mat:
    def __init__(self, name, **props):
        path = ROOT + "/Materials/" + name
        if EAL.does_asset_exist(path):
            self.m = EAL.load_asset(path)
            MEL.delete_all_material_expressions(self.m)
        else:
            self.m = TOOLS.create_asset(name, ROOT + "/Materials", unreal.Material, unreal.MaterialFactoryNew())
        for k, v in props.items():
            self.m.set_editor_property(k, v)
        self.y = 0

    def node(self, cls, **props):
        self.y += 170
        e = MEL.create_material_expression(self.m, getattr(unreal, "MaterialExpression" + cls), -900, self.y)
        for k, v in props.items():
            e.set_editor_property(k, v)
        return e

    def vec(self, n, c):
        return self.node("VectorParameter", parameter_name=n, default_value=unreal.LinearColor(*c, 1))

    def scl(self, n, v):
        return self.node("ScalarParameter", parameter_name=n, default_value=v)

    def tex(self, asset, uv=None, param=None, normal=False):
        e = self.node("TextureSampleParameter2D" if param else "TextureSample")
        if param:
            e.set_editor_property("parameter_name", param)
        e.set_editor_property("texture", asset)
        e.set_editor_property("sampler_type", MEL_sampler(asset))
        if uv:
            MEL.connect_material_expressions(uv, "", e, "UVs")
        return e

    def custom(self, code, inputs, out=3, extra=()):
        """inputs : {nom: (noeud, sortie)} ; extra : noms de sorties supplementaires float3."""
        e = MEL.create_material_expression(self.m, unreal.MaterialExpressionCustom, -400, self.y // 2)
        T = unreal.CustomMaterialOutputType
        e.set_editor_property("code", code)
        e.set_editor_property("output_type", {1: T.CMOT_FLOAT1, 2: T.CMOT_FLOAT2, 3: T.CMOT_FLOAT3}[out])
        arr = []
        for k in inputs:
            ci = unreal.CustomInput()
            ci.set_editor_property("input_name", k)
            arr.append(ci)
        e.set_editor_property("inputs", arr)
        outs = []
        for k in extra:
            co = unreal.CustomOutput()
            co.set_editor_property("output_name", k)
            co.set_editor_property("output_type", T.CMOT_FLOAT3)
            outs.append(co)
        if outs:
            e.set_editor_property("additional_outputs", outs)
        for k, (n, o) in inputs.items():
            if not MEL.connect_material_expressions(n, o, e, k):
                log("connexion refusee : %s.%s" % (self.m.get_name(), k))
        return e

    def out(self, node, pin, prop):
        if not MEL.connect_material_property(node, pin, prop):
            log("sortie refusee : %s %s" % (self.m.get_name(), prop))

    def done(self):
        MEL.recompile_material(self.m)
        EAL.save_loaded_asset(self.m)
        return self.m


def MEL_sampler(t):
    S = unreal.MaterialSamplerType
    C = unreal.TextureCompressionSettings
    c = t.get_editor_property("compression_settings")
    if c == C.TC_NORMALMAP:
        return S.SAMPLERTYPE_NORMAL
    if c == C.TC_MASKS:
        return S.SAMPLERTYPE_MASKS
    return S.SAMPLERTYPE_COLOR if t.get_editor_property("srgb") else S.SAMPLERTYPE_LINEAR_COLOR


VERTEX_CODE = """
float3 c = pow(max(VC, 0.0001), 1.35);
float team = step(0.4, VA) * step(VA, 0.6);
float glow = step(0.15, VA) * step(VA, 0.35);
float tglow = step(VA, 0.1);
float3 base = lerp(c, Team * (0.05 + c.g * 0.85) + 0.012, team);
base = lerp(base, 0.02, max(glow, tglow));
Emis = glow * c * 3.4 + tglow * (Team + 0.03) * (0.5 + c.g * 2.2) + Flash * float3(0.55, 0.45, 0.40);
return base;
"""


def step_materials():
    det = EAL.load_asset(ROOT + "/Textures/T_Detail")
    det.set_editor_property("never_stream", True)
    EAL.save_loaded_asset(det)
    BM = unreal.BlendMode
    SM = unreal.MaterialShadingModel

    def vertex_mat(name, wind=None):
        m = Mat(name, used_with_instanced_static_meshes=True)
        vc = m.node("VertexColor")
        # Les brins ne recoivent pas la lumiere indirecte : on leur en rend un peu.
        fill = "Emis += base * 0.16;\n" if name == "M_Grass" else ""
        c = m.custom(VERTEX_CODE.replace("return base;", fill + "return base;"), {"VC": (vc, ""), "VA": (vc, "A"), "Team": (m.vec("TeamColor", (.8, .6, .2)), ""), "Flash": (m.scl("Flash", 0), "")}, 3, ("Emis",))
        m.out(c, "", MP.MP_BASE_COLOR)
        m.out(c, "Emis", MP.MP_EMISSIVE_COLOR)
        m.out(m.node("Constant", r=.82), "", MP.MP_ROUGHNESS)
        m.out(m.node("Constant", r=.25), "", MP.MP_SPECULAR)
        if wind:
            w = m.custom(wind, {"P": (m.node("WorldPosition"), ""), "T": (m.node("Time"), "")}, 3)
            m.out(w, "", MP.MP_WORLD_POSITION_OFFSET)
        return m.done()

    vertex_mat("M_Moba")
    vertex_mat("M_Tree", "float h = max(0, P.z - 330) * 0.012; float a = T * 0.9 + P.x * 0.0021 + P.y * 0.0017; return float3(sin(a) * h * 1.6, cos(a * 0.83) * h, 0);")
    vertex_mat("M_Grass", "float h = max(0, P.z) * 0.075; float a = T * 1.7 + P.x * 0.011 + P.y * 0.008; return float3(sin(a) * h, cos(a * 0.77) * h * 0.8, 0);")

    m = Mat("M_Terrain")
    wp = m.node("WorldPosition")
    uv1 = m.custom("return P.xy / 620.0;", {"P": (wp, "")}, 2)
    uv2 = m.custom("return float2((P.x + P.y) * 0.75, P.z * 1.3) / 420.0;", {"P": (wp, "")}, 2)
    uv3 = m.custom("return P.yx / 3300.0 + 0.37;", {"P": (wp, "")}, 2)
    uv4 = m.custom("return float2(P.x * 0.8 + P.y * 0.6, P.y * 0.8 - P.x * 0.6 + P.z) / 210.0;", {"P": (wp, "")}, 2)
    vc = m.node("VertexColor")
    c = m.custom("""
float3 w = max(VC, 0.0);
float d = A.g, n = A.r, rk = B.b, big = C2.r, f = F.r * 0.55 + F.g * 0.45;
float dirt = smoothstep(0.30, 0.62, w.r + (d - 0.45) * 0.55 + (big - 0.5) * 0.25 + (f - 0.5) * 0.45);
float3 grass = lerp(float3(0.022, 0.044, 0.024), float3(0.088, 0.140, 0.060), saturate(n * 0.8 + (big - 0.4) * 0.7));
float3 soil = lerp(float3(0.070, 0.052, 0.042), float3(0.225, 0.172, 0.128), saturate(d * 0.95 + (big - 0.5) * 0.4));
float3 rock = lerp(float3(0.045, 0.045, 0.058), float3(0.190, 0.186, 0.200), saturate(rk * 0.8 + 0.1));
float3 c = lerp(grass, soil, dirt);
float r = smoothstep(0.22, 0.60, w.g + (rk - 0.5) * 0.35);
c = lerp(c, rock, r);
c *= lerp(0.62, 1.38, f);
c *= lerp(1.0, 0.42, w.b * (1.0 - r * 0.5));
c *= lerp(1.0, 0.62, saturate((P.z - 120.0) / 120.0));
return c;
""", {"VC": (vc, ""), "A": (m.tex(det, uv1), "RGB"), "B": (m.tex(det, uv2), "RGB"), "C2": (m.tex(det, uv3), "RGB"), "F": (m.tex(det, uv4), "RGB"), "P": (wp, "")}, 3)
    m.out(c, "", MP.MP_BASE_COLOR)
    m.out(m.node("Constant", r=.92), "", MP.MP_ROUGHNESS)
    m.out(m.node("Constant", r=.15), "", MP.MP_SPECULAR)
    m.done()

    # --- Effets
    def fx(name, blend, code, defaults, extra_inputs=None, two=True, emis="Col * O"):
        m = Mat(name, blend_mode=blend, shading_model=SM.MSM_UNLIT, two_sided=two)
        inp = {"Col": (m.vec("Color", (1, 1, 1)), "")}
        for k, v in defaults.items():
            inp[k] = (m.scl(k, v), "")
        for k, f in (extra_inputs or {}).items():
            inp[k] = f(m)
        if blend == BM.BLEND_OPAQUE:
            m.out(m.custom(code, inp, 3), "", MP.MP_EMISSIVE_COLOR)
        else:
            o = m.custom(code, inp, 1)
            e = m.custom("return " + emis + ";", {"Col": inp["Col"], "O": (o, "")}, 3)
            m.out(e, "", MP.MP_EMISSIVE_COLOR)
            m.out(o, "", MP.MP_OPACITY)
        if name == "M_FxRing":      # le sol ondule : les cercles se dessinent un peu au-dessus, vers la camera
            m.out(m.custom("return normalize(Cam - WP) * 18;", {"Cam": (m.node("CameraPositionWS"), ""), "WP": (m.node("WorldPosition"), "")}, 3), "", MP.MP_WORLD_POSITION_OFFSET)
        return m.done()

    uv = {"UV": lambda m: (m.node("TextureCoordinate"), "")}
    fx("M_FxRing", BM.BLEND_TRANSLUCENT, """
float r = length(UV * 2 - 1);
float w = lerp(0.075, 0.016, Thin);
float e = smoothstep(1 - w * 2, 1 - w, r) * (1 - smoothstep(1 - w * 0.5, 1, r));
float f = Fill * step(r, 1 - w) * (0.35 + 0.65 * r * r);
return saturate((e + f) * Opacity);
""", {"Opacity": 1, "Fill": 0, "Thin": 0}, uv, emis="Col * 2.2 + 0.05")
    import visee
    visee.ligne()                             # bande de visee : voir visee.py
    nv = {"N": lambda m: (m.node("PixelNormalWS"), ""), "V": lambda m: (m.node("CameraVectorWS"), "")}
    fx("M_FxGlow", BM.BLEND_ADDITIVE, "return Opacity * pow(saturate(abs(dot(N, V))), 1.6);", {"Opacity": 1}, nv, False, "(Col * 3.0 + 0.12) * O")
    fx("M_FxBeam", BM.BLEND_ADDITIVE, "float h = saturate(1 - frac(UV.y * 0.999)); return Opacity * pow(saturate(abs(dot(N, V))), 1.3) * (0.25 + 0.75 * h);", {"Opacity": 1}, {**uv, **nv}, False, "(Col * 2.2 + 0.08) * O")
    fx("M_FxSolid", BM.BLEND_OPAQUE, "float k = 0.55 + 0.45 * saturate(dot(N, V)); return (Col * 4.5 + 0.35) * k;", {}, nv)

    # --- Champions
    P = "/Game/Characters/Mannequins/Textures/"
    m = Mat("M_Hero", used_with_skeletal_mesh=True)
    nrm = m.tex(EAL.load_asset(P + "Quinn/T_Quinn_01_N"), None, "NormalTex")
    mra = m.tex(EAL.load_asset(P + "Quinn/T_Quinn_01_MRA"), None, "MRA")
    dif = m.tex(EAL.load_asset(P + "Quinn/T_Quinn_01_D"), None, "Diffuse")
    c = m.custom("""
float lum = dot(D, float3(0.3, 0.5, 0.2));
float3 base = lerp(CA, CB, saturate(M.r * 1.2)) * (0.45 + 1.1 * saturate(lum * 1.6)) * lerp(0.35, 1.0, M.b);
float f = pow(1 - saturate(dot(N, V)), 3.0);
Emis = Acc * f * 0.35 + Flash * float3(0.5, 0.38, 0.32) + Ghost * (Acc * (0.25 + f * 2.5));
return lerp(base, 0.01, Ghost * 0.9);
""", {"CA": (m.vec("ColorA", (.2, .2, .2)), ""), "CB": (m.vec("ColorB", (.1, .1, .1)), ""), "Acc": (m.vec("Accent", (1, .5, .1)), ""), "Flash": (m.scl("Flash", 0), ""), "Ghost": (m.scl("Ghost", 0), ""),
      "D": (dif, "RGB"), "M": (mra, "RGB"), "N": (m.node("PixelNormalWS"), ""), "V": (m.node("CameraVectorWS"), "")}, 3, ("Emis",))
    m.out(c, "", MP.MP_BASE_COLOR)
    m.out(c, "Emis", MP.MP_EMISSIVE_COLOR)
    m.out(m.custom("return lerp(0.45, 0.9, M.g);", {"M": (mra, "RGB")}, 1), "", MP.MP_ROUGHNESS)
    m.out(nrm, "RGB", MP.MP_NORMAL)
    hero = m.done()
    for sex, who in (("F", "Quinn"), ("M", "Manny")):
        sk = EAL.load_asset("/Game/Characters/Mannequins/Meshes/SKM_%s_Simple" % who)
        slots = [str(s.get_editor_property("material_interface").get_name()) for s in sk.get_editor_property("materials")]
        log("%s : %s" % (who, slots))
        for i in range(2):
            k = "02" if "02" in slots[min(i, len(slots) - 1)] else "01"
            name = "MI_Hero%s_%d" % (sex, i)
            path = ROOT + "/Materials/" + name
            mi = EAL.load_asset(path) if EAL.does_asset_exist(path) else TOOLS.create_asset(name, ROOT + "/Materials", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
            MEL.set_material_instance_parent(mi, hero)
            for par, suf in (("NormalTex", ("N", "BN")), ("MRA", ("MRA",)), ("Diffuse", ("D",))):
                for s in suf:
                    tp = P + "%s/T_%s_%s_%s" % (who, who, k, s)
                    if EAL.does_asset_exist(tp):
                        MEL.set_material_instance_texture_parameter_value(mi, par, EAL.load_asset(tp))
                        break
            EAL.save_loaded_asset(mi)


# ----------------------------------------------------------------- Maillages
def mat_for(name):
    if name.startswith("SM_Terrain"):
        return "M_Terrain"
    return "M_Tree" if "Tree" in name else ("M_Grass" if name in ("SM_Grass", "SM_Fern") else "M_Moba")


def step_assign():
    """Reapplique les materiaux sans reconstruire les maillages."""
    for f in sorted(os.listdir(GEN)):
        if f.endswith(".mesh"):
            sm = EAL.load_asset(ROOT + "/Meshes/" + f[:-5])
            sm.set_material(0, EAL.load_asset(ROOT + "/Materials/" + mat_for(f[:-5])))
            EAL.save_loaded_asset(sm)


def step_meshes():
    mats = {k: EAL.load_asset(ROOT + "/Materials/" + k) for k in ("M_Moba", "M_Tree", "M_Grass", "M_Terrain")}
    for f in sorted(os.listdir(GEN)):
        if not f.endswith(".mesh"):
            continue
        name = f[:-5]
        with open(os.path.join(GEN, f), "rb") as h:
            nv, nt = struct.unpack("<II", h.read(8))

            def rd(code, n):
                a = array.array(code)
                a.frombytes(h.read(n * 4))
                return a
            v, n, c, t = rd("f", nv * 3), rd("f", nv * 3), rd("f", nv * 4), rd("i", nt * 3)
        b = unreal.GeometryScriptSimpleMeshBuffers()
        b.vertices = [unreal.Vector(v[i], v[i + 1], v[i + 2]) for i in range(0, nv * 3, 3)]
        b.normals = [unreal.Vector(n[i], n[i + 1], n[i + 2]) for i in range(0, nv * 3, 3)]
        b.uv0 = [unreal.Vector2D(v[i] * .01, v[i + 1] * .01) for i in range(0, nv * 3, 3)]
        b.vertex_colors = [unreal.LinearColor(c[i], c[i + 1], c[i + 2], c[i + 3]) for i in range(0, nv * 4, 4)]
        b.triangles = [unreal.IntVector(t[i], t[i + 1], t[i + 2]) for i in range(0, nt * 3, 3)]
        dm = unreal.DynamicMesh()
        unreal.GeometryScript_MeshEdits.append_buffers_to_mesh(dm, b, 0)
        path = ROOT + "/Meshes/" + name
        terrain = name.startswith("SM_Terrain")
        if EAL.does_asset_exist(path):
            EAL.delete_asset(path)
        o = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
        o.enable_recompute_normals = False
        o.enable_recompute_tangents = False
        o.enable_collision = terrain
        o.collision_mode = unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE if terrain else unreal.CollisionTraceFlag.CTF_USE_DEFAULT
        r = unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm, path, o)
        sm = r[0] if isinstance(r, tuple) else r
        if not sm:
            log("ECHEC " + name)
            continue
        sm.set_material(0, mats[mat_for(name)])
        EAL.save_loaded_asset(sm)
        log("%s : %d triangles" % (name, nt))


# ----------------------------------------------------------------- Niveau
def field():
    """Hauteur et distance au bord, lues dans la grille calculee par Art/ground.py."""
    with open(os.path.join(os.path.dirname(HERE), "Saved", "Art", "_hauteur.bin"), "rb") as h:
        nx, ny, x0, y0, st = struct.unpack("<II3f", h.read(20))
        A = []
        for _ in range(2):
            a = array.array("f")
            a.frombytes(h.read(nx * ny * 4))
            A.append(a)

    def make(a):
        def f(x, y):
            u, v = min(max((x - x0) / st, 0), nx - 1.001), min(max((y - y0) / st, 0), ny - 1.001)
            i, k = int(u), int(v)
            u, v = u - i, v - k
            n = k * nx + i
            return (a[n] * (1 - u) + a[n + 1] * u) * (1 - v) + (a[n + nx] * (1 - u) + a[n + nx + 1] * u) * v
        return f
    return make(A[0]), make(A[1])


def step_level():
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    act = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    path = ROOT + "/Maps/BoisTordu"
    if EAL.does_asset_exist(path):
        les.load_level(path)
        for a in act.get_all_level_actors():
            if not isinstance(a, unreal.WorldSettings):
                act.destroy_actor(a)
    else:
        les.new_level(path)
    V, R, LC = unreal.Vector, unreal.Rotator, unreal.LinearColor
    height, sdf = field()
    r = random.Random(12)

    def spawn(cls, x=0, y=0, z=0, yaw=0, name=None, folder=None, pitch=0):
        a = act.spawn_actor_from_class(cls, V(x, y, z), R(roll=0, pitch=pitch, yaw=yaw))
        if name:
            a.set_actor_label(name)
        if folder:
            a.set_folder_path(folder)
        return a

    def M(n):
        return EAL.load_asset(ROOT + "/Meshes/" + n)

    def prop(mesh, x, y, z, yaw=0, s=1.0, mat=None, name=None):
        a = spawn(unreal.StaticMeshActor, x, y, z, yaw, name or mesh[3:], "Decor")
        c = a.static_mesh_component
        c.set_static_mesh(M(mesh))
        c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        c.set_editor_property("can_ever_affect_navigation", False)
        a.set_actor_scale3d(V(s, s, s))
        if mat:
            c.set_material(0, EAL.load_asset(ROOT + "/Materials/" + mat))
        return a

    GARDIENS = ((-7300, 640), (-7050, 1420))                 # statues sur le mur du fond
    lights = []

    def light(x, y, z, col, cd=20.0, rad=700, name="Lueur"):
        p = spawn(unreal.PointLight, x, y, z, 0, name, "Lumiere").get_component_by_class(unreal.PointLightComponent)
        p.set_mobility(unreal.ComponentMobility.MOVABLE)
        for k, v in (("intensity_units", unreal.LightUnits.CANDELAS), ("intensity", cd), ("attenuation_radius", rad), ("light_color", unreal.Color(r=col[0], g=col[1], b=col[2], a=255)), ("cast_shadows", False), ("specular_scale", .6)):
            p.set_editor_property(k, v)
        lights.append(p)

    # --- Relief et vide
    for k in range(4):
        # I : ilots et falaises, interdits aux unites ; E : pente invisible des escaliers ; V : sol visible sous les marches
        for part, walk in (("SM_Terrain%d", True), ("SM_TerrainI%d", False), ("SM_TerrainE%d", True), ("SM_TerrainV%d", False)):
            a = spawn(unreal.StaticMeshActor, name=(part % k)[3:], folder="Relief")
            a.static_mesh_component.set_static_mesh(M(part % k))
            a.static_mesh_component.set_editor_property("can_ever_affect_navigation", walk)
            if "E%" in part:
                a.static_mesh_component.set_editor_property("visible", False)
            if "V%" in part:
                a.static_mesh_component.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    a = spawn(unreal.StaticMeshActor, 0, 0, -540, name="Vide", folder="Relief")
    c = a.static_mesh_component
    c.set_static_mesh(EAL.load_asset("/Engine/BasicShapes/Plane"))
    c.set_material(0, EAL.load_asset(ROOT + "/Materials/M_Void"))
    c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    c.set_editor_property("can_ever_affect_navigation", False)
    c.set_editor_property("cast_shadow", False)
    a.set_actor_scale3d(V(420, 340, 1))

    # --- Nuit : lune froide, ciel bleu sombre, feux chauds
    sun = spawn(unreal.DirectionalLight, 0, 0, 2000, -118, "Lune", "Lumiere", -50)
    c = sun.get_component_by_class(unreal.DirectionalLightComponent)
    c.set_mobility(unreal.ComponentMobility.MOVABLE)
    for key, val in (("intensity", 2.9), ("light_color", unreal.Color(r=236, g=236, b=250, a=255)), ("atmosphere_sun_light", True), ("dynamic_shadow_distance_movable_light", 9000), ("light_source_angle", 2.2)):
        c.set_editor_property(key, val)
    spawn(unreal.SkyAtmosphere, name="Atmosphere", folder="Lumiere")
    sky = spawn(unreal.SkyLight, 0, 0, 1500, name="Ciel", folder="Lumiere").get_component_by_class(unreal.SkyLightComponent)
    sky.set_mobility(unreal.ComponentMobility.MOVABLE)
    for key, val in (("real_time_capture", True), ("intensity", 2.7), ("light_color", unreal.Color(r=255, g=218, b=184, a=255))):
        sky.set_editor_property(key, val)
    fog = spawn(unreal.ExponentialHeightFog, 0, 0, -260, name="Brume", folder="Lumiere").get_component_by_class(unreal.ExponentialHeightFogComponent)
    for key, val in (("fog_density", .020), ("fog_height_falloff", .55), ("start_distance", 1500.0), ("fog_inscattering_luminance", LC(.010, .022, .034, 1))):
        try:
            fog.set_editor_property(key, val)
        except Exception as e:
            log("brume", key, e)
    pp = spawn(unreal.PostProcessVolume, name="Rendu", folder="Lumiere")
    pp.set_editor_property("unbound", True)
    s = pp.get_editor_property("settings")
    for key, val in {"auto_exposure_method": unreal.AutoExposureMethod.AEM_MANUAL, "auto_exposure_apply_physical_camera_exposure": False, "auto_exposure_bias": 0.9,
                     "bloom_intensity": 0.50, "motion_blur_amount": 0.0, "vignette_intensity": 0.32, "color_saturation": unreal.Vector4(1.07, 1.07, 1.07, 1), "color_contrast": unreal.Vector4(1.05, 1.05, 1.05, 1),
                     "color_gain_shadows": unreal.Vector4(.98, 1.0, 1.10, 1), "color_gain_highlights": unreal.Vector4(1.04, 1.01, .95, 1)}.items():
        s.set_editor_property("override_" + key, True)
        s.set_editor_property(key, val)
    pp.set_editor_property("settings", s)

    # --- Regles du jeu
    T, K = unreal.MobaTeam, unreal.MobaKind
    for i, pts in enumerate(L.ROUTES):
        a = spawn(unreal.MobaLane, name=("Voie_Haut", "Voie_Bas")[i], folder="Jeu")
        a.set_editor_property("lane_id", i)
        a.set_editor_property("points", [V(x, y, 0) for x, y in pts])
    fx, fy = L.FOUNTAIN_BLUE
    builds = []
    for sg, team, tn in ((1, T.BLUE, "Bleu"), (-1, T.RED, "Rouge")):
        yaw = 0 if sg > 0 else 180
        a = spawn(unreal.MobaFountain, fx * sg, fy, height(fx * sg, fy) - 5, yaw, "Fontaine_" + tn, "Batiments")
        a.set_editor_property("team", team)
        teinte = (96, 160, 255) if sg > 0 else (255, 92, 64)
        # la boutique est au nord des deux cotes : la muraille rouge est le miroir de la bleue
        prop("SM_Enceinte", fx * sg, fy, L.SPAWN_Z, yaw, 1.0, "MI_Enceinte_" + tn).set_actor_scale3d(V(1, sg, 1))
        prop("SM_Portail", (fx - 556) * sg, fy, L.SPAWN_Z, yaw, 1.0, "MI_Portail_" + tn)
        for q in (1, -1):                                    # les deux ailes de marches, en miroir
            prop("SM_Gradins", fx * sg, fy, L.SPAWN_Z, yaw).set_actor_scale3d(V(1, q, 1))
            for x, y in GARDIENS:
                z = height((x + 60) * sg, y * q)
                prop("SM_Statue", x * sg, y * q, z, yaw + (28 if y > 1000 else 14) * -q * sg, 1.0, "MI_Statue_" + tn)
                light((x + 120) * sg, y * q, z + 230, teinte, 5, 560)
        for q in (-57, 57):
            light(fx * sg + math.cos(math.radians(q)) * 830 * sg, fy + math.sin(math.radians(q)) * 830, L.SPAWN_Z - 40, teinte, 5, 520)
        light((fx - 470) * sg, fy, L.SPAWN_Z + 300, teinte, 6, 700)
        for y in (-1500, -500, 500, 1500):                   # lueur au fond du gouffre derriere le Nexus
            light(-4060 * sg * (1.06 if abs(y) > 1000 else 1), y, -210, (70, 130, 255) if sg > 0 else (255, 60, 40), 34, 900, "Gouffre")
        builds.append((fx * sg, fy, 800))
        sx, sy, sr, cap = L.SHOP                             # boutique et son marchand
        a = spawn(unreal.MobaShop, sx * sg, sy, L.SPAWN_Z, cap if sg > 0 else 180 - cap, "Boutique_" + tn, "Batiments")
        a.set_editor_property("team", team)
        a.set_actor_scale3d(V(L.ECHOPPE[2], L.ECHOPPE[2], L.ECHOPPE[2]))
        builds.append((sx * sg, sy, sr))
        for kind, lane, tier, x, y in L.STRUCTURES_BLUE:
            z = height(x * sg, y)
            cap = yaw if kind != "turret" else (L.cap_tour(lane, tier) if sg > 0 else 180 - L.cap_tour(lane, tier))      # dos au batiment protege
            if kind == "turret":
                log("tour %s voie %d rang %d : cap %.0f" % (tn, lane, tier, cap))
            a = spawn(unreal.MobaStructure, x * sg, y, z + 200, cap, "%s_%s_%d_%d" % (kind, tn, lane, tier), "Batiments")
            a.set_editor_property("structure_kind", {"turret": K.TURRET, "inhib": K.INHIBITOR, "nexus": K.NEXUS}[kind])
            a.set_editor_property("lane", lane)
            a.set_editor_property("tier", tier)
            a.set_editor_property("structure_team", team)
            prop("SM_PadN" if kind == "nexus" else "SM_Pad", x * sg, y, z + 1, yaw + (0 if kind == "nexus" else 22), .98 if kind == "nexus" else 1.16, "MI_%s_%s" % ("PadN" if kind == "nexus" else "Pad", tn))
            prop("SM_EstradeN" if kind == "nexus" else "SM_EstradeT", x * sg, y, z - L.DAIS[kind][2], yaw, 1.0, "MI_%s_%s" % ("EstradeN" if kind == "nexus" else "EstradeT", tn))
            builds.append((x * sg, y, L.DAIS[kind][1] + 20))
            light(x * sg, y, z + (330 if kind == "turret" else 210), (90, 160, 255) if sg > 0 else (255, 86, 70), 9 if kind == "nexus" else 6, 900 if kind == "nexus" else 600)
        light(fx * sg, fy, height(fx * sg, fy) + 270, (110, 170, 255) if sg > 0 else (255, 110, 90), 7, 900)
    MT = {"wolf": unreal.MobaMonsterType.WOLF, "golem": unreal.MobaMonsterType.GOLEM, "wisp": unreal.MobaMonsterType.WISP, "boss": unreal.MobaMonsterType.BOSS}
    BF = {"none": unreal.MobaBuff.NONE, "ember": unreal.MobaBuff.EMBER, "tide": unreal.MobaBuff.TIDE}
    for typ, x, y, n, first, again, crest in [t for t in L.CAMPS_SYM] + [(t[0], -t[1]) + tuple(t[2:]) for t in L.CAMPS_SYM] + L.CAMPS_MID:
        a = spawn(unreal.MobaCamp, x, y, height(x, y), L.camp_cap(x, y) if typ != "boss" else 90, name="Camp_" + typ, folder="Jungle")
        for key, val in (("type", MT[typ]), ("helpers", n), ("first_spawn", first), ("respawn_time", again), ("crest", BF[crest])):
            a.set_editor_property(key, val)
        if typ != "boss":
            light(x, y - 60, height(x, y) + 230, {"golem": (176, 200, 226), "wolf": (190, 188, 214), "wisp": (180, 214, 206)}[typ], 17, 760)
            prop("SM_Niche" + typ.capitalize(), x, y, L.JUNGLE_Z).set_actor_scale3d(V(1 if x < 0 else -1, 1, 1))      # niche de roche creusee pour ce camp
    z = height(*L.RELIC)
    spawn(unreal.MobaRelic, L.RELIC[0], L.RELIC[1], z, name="Relique", folder="Jungle")
    prop("SM_Source", L.RELIC[0], L.RELIC[1], z)
    for x, y in L.ALTARS:
        z = height(x, y)
        a = spawn(unreal.MobaAltar, x, y, z, 0 if x < 0 else 180, "Autel_" + ("Ouest" if x < 0 else "Est"), "Jungle")
        a.set_editor_property("side", "de l'ouest" if x < 0 else "de l'est")
    brush = [b for b in L.BRUSHES_SYM] + [(-b[0], b[1], b[2], b[3], -b[4]) for b in L.BRUSHES_SYM] + L.BRUSHES_MID
    for i, (x, y, ex, ey, an) in enumerate(brush):
        a = spawn(unreal.MobaBrush, x, y, height(x, y), an, "Herbes", "Jungle")
        a.set_editor_property("numero", i)
        a.set_editor_property("extent", unreal.Vector2D(ex, ey))
    spawn(unreal.PlayerStart, fx, 0, height(fx, 0) + 130, name="Depart", folder="Jeu")
    nav = spawn(unreal.NavMeshBoundsVolume, 0, 0, 130, name="Navigation", folder="Jeu")
    nav.set_actor_scale3d(V((L.MAX_X - L.MIN_X) / 200, (L.MAX_Y - L.MIN_Y) / 200, 3.8))
    for q in (nav, pp):                                      # invisibles aux rayons qui cherchent le sol
        q.get_editor_property("brush_component").set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    o, e = nav.get_actor_bounds(False)
    log("navigation : centre %s demi-taille %s" % (o, e))

    # --- Decor
    bat = {}

    def add(mesh, x, y, z, yaw, sx=1.0, sy=None, sz=None, pitch=0.0, roll=0.0, mat=None):
        bat.setdefault((mesh, mat), []).append(unreal.Transform(V(x, y, z), R(roll=roll, pitch=pitch, yaw=yaw), V(sx, sx if sy is None else sy, sx if sz is None else sz)))

    def put(mesh, x, y, z, s, yaw=None, tilt=0.0, mat=None):
        add(mesh, x, y, z, r.uniform(0, 360) if yaw is None else yaw, s, s, s * r.uniform(.92, 1.1), r.uniform(-tilt, tilt), r.uniform(-tilt, tilt), mat)

    def grad(x, y, d=30):
        gx, gy = sdf(x + d, y) - sdf(x - d, y), sdf(x, y + d) - sdf(x, y - d)
        g = math.hypot(gx, gy) or 1
        return gx / g, gy / g

    def slide(x, y, want):
        """Glisse un point jusqu'a la distance voulue du bord."""
        for _ in range(12):
            d = want - sdf(x, y)
            if abs(d) < 3:
                break
            gx, gy = grad(x, y)
            d = max(-60, min(60, d))
            x, y = x + gx * d, y + gy * d
        return x, y

    def even(poly, step):
        """Points regulierement espaces le long d'un contour ferme."""
        P = poly + [poly[0]]
        D = [0]
        for a, b in zip(P, P[1:]):
            D.append(D[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
        n, out, i = max(3, int(round(D[-1] / step))), [], 0
        for k in range(n):
            t = D[-1] * k / n
            while D[i + 1] < t:
                i += 1
            u = (t - D[i]) / ((D[i + 1] - D[i]) or 1)
            out.append((P[i][0] + (P[i + 1][0] - P[i][0]) * u, P[i][1] + (P[i + 1][1] - P[i][1]) * u))
        return out

    # Escaliers : rangees de pierres posees le long de courbes paralleles au palier
    cx, cy, cr = L.LAIR
    fires, posts = [], []
    for idx, s in enumerate(L.STAIRS):
        (px, py), (qx, qy), (nx, ny) = s["p"], s["q"], s["n"]
        if s["grand"]:                                       # grandes marches en eventail : une seule piece, retournee selon le cote
            b, mir = idx % len(L._STAIRS_SYM), idx >= len(L._STAIRS_SYM)
            prop("SM_GrandEsc%d" % b, px, py, s["hi"]).set_actor_scale3d(V(-1 if mir else 1, 1, 1))
        lg = math.hypot(qx - px, qy - py)
        tx, ty = (qx - px) / lg, (qy - py) / lg
        for k in (() if s["grand"] else range(-1, s["steps"])):
            d = (k + .5) * L.TREAD if k >= 0 else -24.0
            path = [(px, py, nx, ny), (qx, qy, nx, ny)] if k < 0 else [(px, py, nx * math.sin(q) - tx * math.cos(q), ny * math.sin(q) - ty * math.cos(q)) for q in [i * math.pi / 16 for i in range(-8, 9)]] + [(qx, qy, nx * math.cos(q) + tx * math.sin(q), ny * math.cos(q) + ty * math.sin(q)) for q in [i * math.pi / 16 for i in range(17)]]
            path = [(x + a * d, y + b * d) for x, y, a, b in path]
            D = [0]
            for a, b in zip(path, path[1:]):
                D.append(D[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
            n = max(1, int(round(D[-1] / 152)))              # longues pierres : chaque marche se lit d'un bout a l'autre
            w = D[-1] / n
            for i in range(n):
                u = (i + .5) * w + ((k * 37) % 5 - 2) * w * .09
                j = min(max(0, sum(q <= u for q in D) - 1), len(D) - 2)
                f = (u - D[j]) / ((D[j + 1] - D[j]) or 1)
                x, y = path[j][0] + (path[j + 1][0] - path[j][0]) * f, path[j][1] + (path[j + 1][1] - path[j][1]) * f
                if sdf(x, y) > 52 or (sdf(x, y) < 0 and k >= 0 and abs(height(x, y) - s["hi"] + (k + .5) * L.RISER) > 14):
                    continue
                if r.random() < (.42 if k < 0 else .07):     # pierre disparue : la terre a pris sa place
                    continue
                yaw = math.degrees(math.atan2(-(path[j + 1][0] - path[j][0]), path[j + 1][1] - path[j][1]))
                z = (s["hi"] + 1 if k < 0 else s["hi"] - (k + .5) * L.RISER) - r.uniform(-3, 3)      # de travers, plus ou moins enfoncee
                add("SM_MarcheS%d" % r.randrange(4), x + r.uniform(-5, 5), y + r.uniform(-5, 5), z, yaw + r.uniform(-4.5, 4.5), r.uniform(.94, 1.06), w / 100 * r.uniform(.92, 1.02) * (1 if r.random() < .5 else -1), 1.0, r.uniform(-3.2, 3.2), r.uniform(-3.2, 3.2))
        if not s["grand"]:                                    # coulees de terre, cailloux et herbes par-dessus les marches
            cote = math.degrees(math.atan2(ny, nx))
            for i in range(int(lg / 62)):
                bordure = i % 5 < 4                          # quatre sur cinq contre les murs, ou la terre s'accumule
                u = (r.choice((r.uniform(-.02, .13), r.uniform(.87, 1.02))) if bordure else r.uniform(.12, .88)) * lg
                v = r.uniform(-30, s["run"] + 50) if bordure else r.choice((-20, s["run"] + 30)) + r.uniform(-25, 25)
                x, y = px + tx * u + nx * v, py + ty * u + ny * v
                if sdf(x, y) > 30:
                    continue
                pente = math.degrees(math.atan2(height(x - nx * 40, y - ny * 40) - height(x + nx * 40, y + ny * 40), 80))
                add("SM_Terreau%d" % r.randrange(3), x, y, height(x, y) + r.uniform(-3, 5), cote + r.uniform(-35, 35), r.uniform(.70, 1.12), None, r.uniform(.8, 1.1), -pente, 0)
                if r.random() < .5:
                    a, b = x + r.uniform(-50, 50), y + r.uniform(-50, 50)
                    put("SM_Tuft%d" % r.randrange(3) if r.random() < .6 else "SM_RockC", a, b, height(a, b) - 2, r.uniform(.30, .55), None, 8, None)
        for x, y, bas in ((px, py, s["R0"]), (qx, qy, s["R1"])):      # deux feux en haut, deux en bas
            for off in (-46, bas + 40):
                a, b = slide(x + nx * off, y + ny * off, 16)
                if math.hypot(a - x - nx * off, b - y - ny * off) < 190 and all(math.hypot(a - u, b - v) > 170 for u, v in posts):
                    posts.append((a, b))
    # Pieces uniques : une histoire a chaque detour, jamais deux fois la meme au meme endroit
    uniques = []

    def unique(mesh, x, y, yaw, s=1.0, dz=0.0):
        a = prop(mesh, x, y, height(x, y) + dz, yaw, s, None, "Histoire_" + mesh[3:])
        uniques.append((x, y, UR[mesh] * s))
        q = {"SM_Geant": (0, 190, 60, (255, 150, 62), 13, 460), "SM_Offrandes": (0, 70, 80, (255, 160, 80), 11, 380), "SM_Gibet": (110, 40, 130, (110, 255, 180), 9, 380), "SM_Lame": (0, 90, 170, (150, 170, 255), 9, 480)}.get(mesh)
        if q:
            light(x + q[0] * s, y + q[1] * s, height(x, y) + dz + q[2] * s, q[3], q[4], q[5], "Histoire")
        log("unique %s en %d %d (bord %d)" % (mesh, x, y, sdf(x, y)))
        return a
    UR = {"SM_Geant": 205, "SM_Lame": 120, "SM_Bataille": 105, "SM_Carcasse": 300, "SM_Chariot": 165, "SM_Offrandes": 85, "SM_Gibet": 95, "SM_Arche": 215}
    # Dans les ilots : au plus pres du bord sans deborder, et sans rien cacher derriere
    cand = []
    for _ in range(16000):
        x, y = r.uniform(L.MIN_X, L.MAX_X), r.uniform(L.MIN_Y, L.MAX_Y)
        d = sdf(x, y)
        if d > 60 and L.poly_sdf(L.OUTER, x, y) < -60 and not L.in_niche(x, y, 560) and not L.in_chasm(x, y) and math.hypot(abs(x) - abs(fx), y) > 1000:
            cand.append((x, y, d, min(sdf(x, y - q) for q in (120, 240, 360))))
    log("places possibles dans les ilots", len(cand), "au plus profond", int(max(c[2] for c in cand)))
    for mesh, s, cx0, h in (("SM_Carcasse", .82, -2300, 180), ("SM_Geant", 1.0, 2300, 260), ("SM_Arche", .92, 900, 340), ("SM_Lame", 1.0, -900, 420), ("SM_Gibet", 1.0, 3300, 340), ("SM_Offrandes", 1.15, -3300, 170), ("SM_Bataille", 1.1, 1700, 280), ("SM_Chariot", 1.0, -1700, 140), ("SM_Offrandes", 1.05, 3000, 170), ("SM_Bataille", 1.0, -2900, 280), ("SM_Gibet", .95, -500, 340)):
        ray = UR[mesh] * s
        ok = [c for c in cand if c[2] > ray * .62 + 26 and c[3] > (25 if h > 200 else -40) and all(math.hypot(c[0] - a, c[1] - b) > 620 + ray for a, b, _ in uniques)]
        if not ok:
            ok = [c for c in cand if c[2] > ray * .42 + 22 and all(math.hypot(c[0] - a, c[1] - b) > 480 + ray for a, b, _ in uniques)]
        if ok:
            c = min(ok, key=lambda c: abs(c[0] - cx0) * .5 + c[2] * 2.2)
            unique(mesh, c[0], c[1], r.uniform(-24, 24), s, -10)
        else:
            log("pas de place pour", mesh)
    # Le long du bord haut de la carte, dans les breches du muret
    au_bord = [("SM_Chariot", 1.0), ("SM_Bataille", 1.1), ("SM_Geant", .82), ("SM_Offrandes", 1.2), ("SM_Lame", .85), ("SM_Gibet", 1.05), ("SM_Arche", .8), ("SM_Bataille", .95)]
    # Murets de pierre, piliers a flamme et grilles le long des bords
    def pillar(x, y, first=False):
        gx, gy = grad(x, y)
        z = height(x - gx * 40, y - gy * 40) - 2
        base = abs(x) > 4650
        add("SM_PilierT" if base else "SM_PilierF", x, y, z, math.degrees(math.atan2(-gy, -gx)), 1.18 if first else 1.0, mat="MI_PilierT_" + ("Bleu" if x < 0 else "Rouge") if base else None)
        k = 1.18 if first else 1.0
        add("SM_Flamme", x, y, z + 122 * k, 0, k, mat="MI_Flamme_" + ("Bleu" if x < 0 else "Rouge") if base else None)
        fires.append((x - gx * 30, y - gy * 30, z + 205, base, first))
    for x, y in posts:
        pillar(x, y, True)
    # Gouffre ferme des deux cotes, d'un gros pilier a l'autre et sans coupure : barriere cote jungle, mur cote base
    def long_y(m):
        b = unreal.EditorAssetLibrary.load_asset("/Game/Moba/Meshes/" + m).get_bounding_box()
        return b.max.y - b.min.y
    lgB, lgM = min(long_y("SM_Barriere%d" % i) for i in (0, 1)), min(long_y("SM_MurB%d" % i) for i in (0, 1))
    for name, poly in L.ISLANDS:
        if name not in L.CHASMS:
            continue
        cotes = [s for s in L.STAIRS if s["grand"] and s["p"][0] * poly[0][0] > 0]
        bouts = [min(posts, key=lambda q: math.hypot(q[0] - s["p"][0], q[1] - s["p"][1])) for s in sorted(cotes, key=lambda s: s["p"][1])]
        ia, ib = (min(range(len(poly)), key=lambda i: math.hypot(poly[i][0] - q[0], poly[i][1] - q[1])) for q in bouts)
        arc = lambda i, j: [poly[k % len(poly)] for k in range(i, j + (len(poly) if j < i else 0) + 1)]
        A, B = arc(ia, ib), arc(ib, ia)[::-1]
        jungle, socle = sorted((A, B), key=lambda P: sum(abs(q[0]) for q in P) / len(P))      # le cote jungle est le plus proche du centre
        def noeuds(cur, pas, ecart):
            cur = [bouts[0]] + [slide(x, y, ecart) for x, y in cur if min(math.hypot(x - a, y - b) for a, b in bouts) > 60] + [bouts[1]]
            DD = [0]
            for a, b in zip(cur, cur[1:]):
                DD.append(DD[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
            n, out = int(round(DD[-1] / pas)), []
            for k in range(n + 1):
                t = DD[-1] * k / n
                i = min(max(0, sum(q <= t for q in DD) - 1), len(DD) - 2)
                u = (t - DD[i]) / ((DD[i + 1] - DD[i]) or 1)
                out.append((cur[i][0] + (cur[i + 1][0] - cur[i][0]) * u, cur[i][1] + (cur[i + 1][1] - cur[i][1]) * u))
            return out
        nd, trou = noeuds(jungle, 178, 24), -999
        n = len(nd) - 1
        for k in range(n):
            (ax, ay), (bx, by) = nd[k], nd[k + 1]
            mx, my, lg = (ax + bx) / 2, (ay + by) / 2, math.hypot(bx - ax, by - ay)
            gx, gy = grad(mx, my)
            fx_, fy_ = -(by - ay) / lg, (bx - ax) / lg       # normale de la corde, tournee vers la jungle
            if fx_ * -gx + fy_ * -gy < 0:
                fx_, fy_ = -fx_, -fy_
            yaw = math.degrees(math.atan2(fy_, fx_))
            za, zb = height(ax - gx * 44, ay - gy * 44), height(bx - gx * 44, by - gy * 44)
            if (bx - ax) * -fy_ + (by - ay) * fx_ < 0:       # +Y du maillage : de a vers b
                za, zb = zb, za
            pente = max(-16, min(16, math.degrees(math.atan2(zb - za, lg))))
            add("SM_Barriere%d" % (r.random() < .28), mx, my, (za + zb) / 2 + (6 if abs(zb - za) > 60 else 0), yaw, 1.0, lg / 200 * 1.04, 1.16 if k in (0, n - 1) else r.uniform(.97, 1.04), 0, -pente)
            trou = max(trou, lg - lgB * lg / 200 * 1.04)
            if k and k % 4 == 0 and all(math.hypot(ax - u, ay - v) > 330 for u, v in posts):
                x, y = slide(ax, ay, 20)
                pillar(x, y)
        mur, trouM = noeuds(socle, 190, 26), -999
        for k in range(len(mur) - 1):
            (ax, ay), (bx, by) = mur[k], mur[k + 1]
            mx, my, lg = (ax + bx) / 2, (ay + by) / 2, math.hypot(bx - ax, by - ay)
            gx, gy = grad(mx, my)
            fx_, fy_ = -(by - ay) / lg, (bx - ax) / lg
            if fx_ * -gx + fy_ * -gy < 0:
                fx_, fy_ = -fx_, -fy_
            add("SM_MurB%d" % (k % 2), mx, my, height(mx - gx * 40, my - gy * 40) - 3, math.degrees(math.atan2(fy_, fx_)), 1.0, lg / 200 * 1.03, 1.0)
            trouM = max(trouM, lg - lgM * lg / 200 * 1.03)
            if k and k % 6 == 0 and all(math.hypot(ax - u, ay - v) > 330 for u, v in posts):
                pillar(*slide(ax, ay, 14))
        log("gouffre %s : barriere %d travees (jeu %.0f), mur %d travees (jeu %.0f), piliers %s, marge mini hors du passage %.0f" % ("ouest" if poly[0][0] < 0 else "est", n, trou, len(mur) - 1, trouM, [tuple(map(int, q)) for q in bouts], min(sdf(*q) for q in nd + mur)))
    # Mur du fond des spawns : mesure une seule fois, puis recopie en miroir, pour que les deux cotes soient identiques
    Q, reste = [(L.FOUNTAIN_BLUE[0] - 490.0, 0.0)], 0.0
    S = sorted(((x, y) for x, y in L.OUTER if x < -6060 and y >= 0), key=lambda p: p[1])
    for (ax, ay), (bx, by) in zip(S, S[1:]):
        d, t = math.hypot(bx - ax, by - ay), 196 - reste
        while t <= d:
            Q.append((ax + (bx - ax) * t / d, ay + (by - ay) * t / d))
            t += 196
        reste = (reste + d) % 196
    Q[0] = S[0]
    Q = [slide(x, y, 26) for x, y in Q]
    XF = abs(Q[-1][0])
    for sx in (1, -1):
        for sy in (1, -1):
            lie = min((slide(x, y, 26) for x, y in even(L.OUTER, 196) if x * sx < 0 and y * sy > 0 and abs(slide(x, y, 26)[0]) <= XF), key=lambda p: -abs(p[0]))
            for i, (p, q) in enumerate(zip(Q, Q[1:] + [(-abs(lie[0]), abs(lie[1]))])):
                mx, my, lg = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2, math.hypot(q[0] - p[0], q[1] - p[1])
                if my < 345 or any(math.hypot(mx - u, my - v) < 105 for u, v in GARDIENS) or lg < 20:      # porte et statues
                    continue
                nx, ny = (q[1] - p[1]) / lg, -(q[0] - p[0]) / lg      # vers l'interieur
                add("SM_MurB%d" % (i % 2), mx * sx, my * sy, height(mx + nx * 40, my + ny * 40) - 3, math.degrees(math.atan2(ny * sy, nx * sx)), 1.0, lg / 200 * 1.012, 1.0)
                if i in (5, 11):
                    pillar(p[0] * sx, p[1] * sy)
    for name, poly in [("bord", L.OUTER)] + L.ISLANDS:
        pts = [slide(x, y, 26) for x, y in even(poly, 196)]
        n = len(pts)
        period = 6 if name == "bord" else 5
        for k in range(n):
            (ax, ay), (bx, by) = pts[k], pts[(k + 1) % n]
            mx, my = (ax + bx) / 2, (ay + by) / 2
            gx, gy = grad(mx, my)
            yaw, ch = math.degrees(math.atan2(-gy, -gx)), math.hypot(bx - ax, by - ay) / 200
            lair = name == "bord" and math.hypot(mx - cx, my - cy) < cr + 260 and my < -2850
            base, q = abs(mx) > 4650, k % period
            if name == "bord" and max(abs(ax), abs(bx)) > XF:      # mur du spawn : deja pose, en miroir
                continue
            if name in L.CHASMS:                             # deja ferme par la barriere et le mur
                continue
            if name in L.NICHES.values() and L.in_niche(mx, my, 318):      # la roche de la niche remplace le muret
                continue
            fl = height(mx - gx * 40, my - gy * 40)
            if abs(mx) > 6900 and (abs(my) < 345 or any(math.hypot(abs(mx) + u, abs(my) - v) < 150 for u, v in GARDIENS)):      # porte et statues
                continue
            if name not in ("bord", "croissant") + L.CHASMS and gy < -.05 and fl < 60:    # la jungle domine la voie : haut mur de soutenement face a la camera
                v = r.random() < .42
                add("SM_Rempart%d" % v, mx, my, fl - 4, yaw, 1.0, ch * 1.03, r.uniform(.97, 1.05))
                if q == 0 and all(math.hypot(ax - u, ay - v2) > 300 for u, v2 in posts):
                    x, y = slide(ax, ay, 20)
                    add("SM_PilierF", x, y, fl + 126, yaw, .72)
                    add("SM_Flamme", x, y, fl + 126 + 88, 0, .74)
                    fires.append((x - gx * 40, y - gy * 40, fl + 275, False, False))
                elif r.random() < .5:
                    x, y = mx + gx * 70, my + gy * 70
                    put("SM_TreeR%d" % r.randrange(2) if v else "SM_Champ" + "ABC"[r.randrange(3)], x, y, height(x, y) - 8, r.uniform(.6, 1.0), None, 6)
                continue
            wild = not base and ((name != "bord" and (k // period) % 3 == 2) or (name == "bord" and (k // period) % 5 == 3))
            if name == "bord" and my < -2540 and abs(mx) < 1020:      # parois de la grotte, posees d'un bloc plus bas
                continue
            if wild and name == "bord" and gy < -.45 and au_bord and all(math.hypot(mx - a, my - b) > 900 for a, b, _ in uniques):
                q_, s_ = au_bord.pop(0)
                x, y = mx + gx * UR[q_] * s_ * .55, my + gy * UR[q_] * s_ * .55
                if height(x, y) > fl - 70:
                    unique(q_, x, y, r.uniform(-20, 20), s_, -8)
                    continue
                au_bord.insert(0, (q_, s_))
            if wild:                                     # la foret deborde du muret
                x, y = mx + gx * 26, my + gy * 26
                put(("SM_TreeR0", "SM_RockA", "SM_TreeR1", "SM_RockB")[r.randrange(4)], x, y, height(x, y) - 8, r.uniform(.8, 1.2), None, 6)
                if r.random() < .55:
                    x, y = mx - gx * 8, my - gy * 8
                    put("SM_Champ" + "ABC"[r.randrange(3)], x, y, height(x, y) - 2, r.uniform(.45, .8))
                continue
            if q == period - 1 and name != "bord" and not base:
                add("SM_Grille", mx, my, height(mx - gx * 40, my - gy * 40) - 2, yaw, 1, ch * 1.02, 1)
            else:
                haut = base and fl > 100
                add("SM_MurB%d" % (k % 2) if haut else "SM_Mur%d" % (r.random() < .35), mx, my, fl - 3, yaw, 1.0, ch * (1.012 if haut else 1.03), 1.0 if haut else r.uniform(.94, 1.06))
            if q == 0:
                x, y = slide(ax, ay, 14)
                if all(math.hypot(x - u, y - v) > 300 for u, v in posts):
                    pillar(x, y)
    # Au plus une lumiere tous les 850 cm parmi les flammes
    kept = []
    r.shuffle(fires)
    fires.sort(key=lambda q: not q[4])                       # les feux des escaliers d'abord
    for x, y, z, base, _ in fires:
        if len(kept) < 62 and all((x - a) ** 2 + (y - b) ** 2 > 800 ** 2 for a, b in kept):
            kept.append((x, y))
            light(x, y, z, ((96, 160, 255) if x < 0 else (255, 92, 64)) if base else (255, 150, 62), 11, 620)

    # Foret des ilots : arbres tordus, jamais devant un passage
    trees, small = [], 0

    def essence(x):
        """Arbre selon le lieu : sarcelle a l'ouest, prune a l'est ; un sur cinq est un vieux tordu nu."""
        if r.random() < .20:
            return "SM_TreeT%d" % r.randrange(4)
        return "SM_TreeN%d" % (r.randrange(2) + (2 if r.random() < .5 + x / 5200 else 0))
    for _ in range(9000):
        x, y = r.uniform(L.MIN_X, L.MAX_X), r.uniform(L.MIN_Y, L.MAX_Y)
        d = sdf(x, y)
        if d < 60 or L.poly_sdf(L.OUTER, x, y) > 0 or L.in_niche(x, y, 455) or L.in_chasm(x, y) or math.hypot(abs(x) - abs(fx), y) < 1000 or any(math.hypot(x - a, y - b) < c + 40 for a, b, c in uniques):
            continue
        view = min(sdf(x, y - q) for q in (120, 240, 360))
        if d > 95 and view > 25 and all((x - a) ** 2 + (y - b) ** 2 > 215 ** 2 for a, b in trees):
            trees.append((x, y))
            put(essence(x), x, y, height(x, y) - 14, r.uniform(.70, .98), None, 4)
        elif d > 70 and small < 620:
            small += 1
            q = r.random()
            m = "SM_TreeR%d" % r.randrange(2) if q < .18 else ("SM_Champ" + "ABC"[r.randrange(3)] if q < .36 else ("SM_RockA" if q < .48 else ("SM_RockC" if q < .52 else ("SM_Fern" if q < .80 else "SM_Broad"))))
            put(m, x, y, height(x, y) - 6, r.uniform(.6, 1.05), None, 5, "MI_Herbe_Teal" if m in ("SM_Fern", "SM_Broad") else None)
    # Gouffre derriere chaque Nexus : grands arbres tordus qui montent du fond
    fond = []
    for _ in range(4000):
        x, y = r.uniform(-4800, -3250), r.uniform(-2200, 2200)
        if L.in_chasm(x, y) and sdf(x, y) > 190 and abs(y) > 330 and all(math.hypot(x - a, y - b) > 560 for a, b in fond):
            fond.append((x, y))
            for sg in (1, -1):
                put(essence(x * sg), x * sg, y, height(x * sg, y) - 20, r.uniform(1.25, 1.6), None, 5)
    log("arbres du gouffre", len(fond))
    # Arbres geants qui montent du vide ; au sud ils restent bas pour ne rien cacher
    big = []
    for _ in range(6000):
        x, y = r.uniform(-9000, 9000), r.uniform(-5600, 5600)
        d = L.poly_sdf(L.OUTER, x, y)
        green = r.random() < .5 and math.hypot(x - cx, y - cy) > 2300      # pas d'ombre sur la grotte de l'araignee
        if not (600 if green else 250) < d < 1600 or any((x - a) ** 2 + (y - b) ** 2 < 560 ** 2 for a, b in big):
            continue
        z = max(-560, height(x, y))
        south = min(L.poly_sdf(L.OUTER, x - math.copysign(u, x), y - q) for q in (0, 300, 600, 900) for u in (0, 350, 700)[:3 if y > 600 else 1] if u or q) < 60      # aussi en biais, le long des bases
        big.append((x, y))
        s_ = r.uniform(.55, .72) if south else r.uniform(1.0, 1.45)
        if green:                                            # memes essences que les ilots, en geant
            put("SM_TreeN%d" % (r.randrange(2) + (2 if r.random() < .5 + x / 9000 else 0)), x, y, z - 20, s_ * 2.35, None, 7)
        else:
            put("SM_TreeDead", x, y, z - 20, s_, None, 7)
    # Hautes herbes violettes
    for i, (x, y, ex, ey, an) in enumerate(brush):
        a = math.radians(an)
        for _ in range(int(ex * ey / 340)):                  # rectangle arrondi, comme la zone qui cache vraiment
            u, v = r.uniform(-1, 1), r.uniform(-1, 1)
            d = (u ** 4 + v ** 4) ** .25
            if d > .98:
                continue
            u, v = u * ex, v * ey
            px, py = x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a)
            if sdf(px, py) < 20:
                put("SM_Haute%d" % r.randrange(3), px, py, height(px, py) - 2, r.uniform(.82, 1.12) * (1.04 - .22 * d * d), None, 3, "MI_Buisson%d" % i)
    # Touffes et fleurs au pied des murets
    n = 0
    while n < 520:
        x, y = r.uniform(L.MIN_X, L.MAX_X), r.uniform(L.MIN_Y, L.MAX_Y)
        if -120 < sdf(x, y) < -8 and not L.in_niche(x, y, 270) and all(math.hypot(x - a, y - b) > c for a, b, c in builds) and not L.on_stairs(x, y) and math.hypot(x - cx, y - cy) > cr + 220:      # rien ne pousse dans la grotte
            n += 1
            q = r.random()
            put("SM_Tuft%d" % r.randrange(3) if q < .72 else ("SM_Fern" if q < .90 else "SM_Flower" + "AB"[r.randrange(2)]), x, y, height(x, y) - 1, r.uniform(.8, 1.3), None, 0, "MI_Herbe_Teal" if q < .90 else None)
    # Antre de l'araignee : toiles dressees, oeufs, cocons
    fl = height(cx, cy)
    for q in range(3):
        prop("SM_Grotte%d" % q, cx, cy, fl)
    prop("SM_Stalactites", cx, cy, fl)
    for q, d, s in ((222, .78, 1.0), (318, .80, 1.1), (172, .84, .85)):      # restes des proies, contre les parois
        a = math.radians(q)
        prop("SM_Ossuaire", cx + math.cos(a) * cr * d, cy + math.sin(a) * cr * d, fl - 1, q * 2.3, s)
    for q, d, s in ((198, .86, .9), (246, .90, 1.2), (268, .92, .85), (292, .90, 1.3), (344, .86, .95)):
        a = math.radians(q)
        x, y = cx + math.cos(a) * cr * d, cy + math.sin(a) * cr * d
        if sdf(x, y) < -20:
            put("SM_Eggs", x, y, height(x, y) - 2, s)
    for q in (232, 306):
        a = math.radians(q)
        x, y = slide(cx + math.cos(a) * cr, cy + math.sin(a) * cr, -34)
        put("SM_Cocoon", x, y, fl - 8, 1.15, q + 180)
    light(cx, cy + 40, fl + 470, (198, 206, 224), 34, 1150, "Antre")       # jour gris et froid qui tombe de l'ouverture
    light(cx, cy - 480, fl + 200, (164, 178, 172), 18, 760, "Antre")
    light(cx + 520, cy + 60, fl + 330, (186, 194, 214), 12, 760, "Antre")  # la paroi est, que la lune n'atteint pas        # fond de la grotte, a peine lisible

    # Voies et bases vecues : terre au pied des murs, gravats, dalles qui se soulevent. Bas et sans collision ; tirage a part pour ne rien deplacer d'autre
    rs = random.Random(2212)

    def zone(x, y):
        """1 : voie, 2 : base, 0 : ailleurs (jungle, escaliers, socles, aire d'apparition)."""
        if any(L.on_stairs(x + a, y + b) for a, b in ((0, 0), (95, 0), (-95, 0), (0, 95), (0, -95))) or any(math.hypot(x - a, y - b) < c + 70 for a, b, c in builds):
            return 0
        if math.hypot(x - cx, y - cy) < cr + 250 or math.hypot(abs(x) - abs(fx), y - fy) < 1080:
            return 0
        z = height(x, y)
        return 1 if z < 24 and abs(x) < 4520 else (2 if abs(x) > 4640 and 160 < z < 200 else 0)
    for nom, nb, ecart, dmin, dmax, serre in (("SM_Talus", (120, 46), 170, 4, 52, 0), ("SM_Gravats", (150, 40), 210, 34, 700, 150), ("SM_DalleC", (80, 24), 270, 70, 700, 330)):
        pris, reste, essais = [], [0, *nb], 0
        while (reste[1] > 0 or reste[2] > 0) and essais < 60000:
            essais += 1
            x, y = rs.uniform(L.MIN_X, L.MAX_X), rs.uniform(L.MIN_Y, L.MAX_Y)
            d = -sdf(x, y)
            if not dmin < d < dmax or (serre and rs.random() > .10 + math.exp(-d / serre)) or any(math.hypot(x - a, y - b) < ecart for a, b in pris):
                continue
            q = zone(x, y)
            if not reste[q]:
                continue
            reste[q] -= 1
            pris.append((x, y))
            t = rs.uniform(.62, 1.06) * (1 if q == 1 else .85)
            if nom == "SM_Talus":                            # allonge contre le mur, plus epais du cote du mur
                gx, gy = grad(x, y)
                add("SM_Talus%d" % rs.randrange(3), x, y, height(x, y) + rs.uniform(-1, 3), math.degrees(math.atan2(gy, gx)) + 90 + rs.uniform(-16, 16) + rs.choice((0, 180)), t * 1.1, t * rs.uniform(.8, 1.25), rs.uniform(.9, 1.5))
            else:
                add(nom + str(rs.randrange(3)), x, y, height(x, y) - rs.uniform(0, 2.5), rs.uniform(0, 360), t, t, rs.uniform(.75, 1.0), rs.uniform(-1.5, 1.5), rs.uniform(-1.5, 1.5))
        log("salissure", nom, len(pris), "places, reste", reste[1:], "essais", essais)
    for sg in (1, -1):                                       # quelques eclats au bord du disque d'apparition
        for a, d, t in ((64, 330, .55), (151, 345, .42), (228, 318, .60), (304, 350, .40)):
            x, y = fx * sg + math.cos(math.radians(a)) * d, fy + math.sin(math.radians(a)) * d * sg
            add("SM_Gravats%d" % rs.randrange(3), x, y, L.SPAWN_Z + 1, rs.uniform(0, 360), t, t, .7)

    sc = spawn(unreal.MobaScenery, name="Decor", folder="Decor")
    for (mesh, mat), tr in bat.items():
        sm = M(mesh)
        if not sm:
            log("maillage absent", mesh)
            continue
        sc.add_batch(sm, tr, not mesh.startswith(("SM_Grass", "SM_Haute", "SM_Tuft", "SM_Fern", "SM_Flower", "SM_Broad", "SM_Web", "SM_Flamme", "SM_Talus")), 0)
        if mat:
            sc.get_editor_property("batches")[-1].set_material(0, EAL.load_asset(ROOT + "/Materials/" + mat))
        log("decor %s x%d %s" % (mesh, len(tr), mat or ""))
    les.save_current_level()
    log("niveau enregistre : %d acteurs, %d lumieres, %d arbres, %d geants" % (len(act.get_all_level_actors()), len(lights), len(trees), len(big)))

def step_camps():
    """Deplace les camps et leur lueur dans le niveau existant, sans rien reconstruire d'autre."""
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    act = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    les.load_level(ROOT + "/Maps/BoisTordu")
    height, _ = field()
    tous = act.get_all_level_actors()
    lueurs = [a for a in tous if isinstance(a, unreal.PointLight)]
    T = {"wolf": unreal.MobaMonsterType.WOLF, "golem": unreal.MobaMonsterType.GOLEM, "wisp": unreal.MobaMonsterType.WISP}
    for a in [a for a in tous if isinstance(a, unreal.MobaCamp)]:
        p, t = a.get_actor_location(), a.get_editor_property("type")
        if t == unreal.MobaMonsterType.BOSS:
            a.set_actor_rotation(unreal.Rotator(roll=0, pitch=0, yaw=90), False)
            continue
        c = next(c for c in L.CAMPS_SYM if T[c[0]] == t)
        x, y = c[1] if p.x < 0 else -c[1], c[2]
        g = min(lueurs, key=lambda q: math.hypot(q.get_actor_location().x - p.x, q.get_actor_location().y - p.y + 60))
        d = math.hypot(g.get_actor_location().x - p.x, g.get_actor_location().y - p.y + 60)
        a.set_actor_location(unreal.Vector(x, y, height(x, y)), False, False)
        a.set_actor_rotation(unreal.Rotator(roll=0, pitch=0, yaw=L.camp_cap(x, y)), False)
        if d < 30:
            g.set_actor_location(unreal.Vector(x, y - 60, height(x, y) + 230), False, False)
        log("camp %s (%.0f, %.0f) -> (%.0f, %.0f) cap %.0f, lueur a %.0f" % (c[0], p.x, p.y, x, y, L.camp_cap(x, y), d))
    les.save_current_level()


def run():
    for st in STEPS:
        try:
            log("== " + st)
            globals()["step_" + st]()
        except Exception:
            unreal.log_error("[MOBA] ERREUR dans %s\n%s" % (st, traceback.format_exc()))
    log("TERMINE")
