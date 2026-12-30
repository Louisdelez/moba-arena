"""Construit dans Unreal les cartes du Val, du Pont, du Cratere et de l'Ile, a partir de Saved/Art/_decor_<NOM>.json (fait par Art/decor_carte.py).

Etapes (variable MOBA_STEPS) : sol (matiere du terrain), level.   MOBA_ONLY = Val, Pont, Cratere ou Ile.
"""
import json
import os
import traceback

import unreal

import art_import as I
import build_world as W
import sols
from art_import import ART, load, mat_instance, tex_node
from build_world import EAL, MEL, MP, ROOT, Mat, log

CARTES = ("Val", "Pont", "Cratere", "Ile")
NOMS = [n for n in CARTES if not I.ONLY or n in I.ONLY]

# Ce qui change d'une carte a l'autre : teintes des pierres (voies, bases, ruines, zone sauvage), part d'herbe, grisaille de la zone sauvage, neige
STYLE = {
    "val": dict(voie="0.0590, 0.0560, 0.0575", base="0.0500, 0.0530, 0.0640", ruine="0.0500, 0.0490, 0.0510", sauvage="0.0360, 0.0390, 0.0380", herbe=1.0, chemin=2.05, gris=.26, neige=0, axe="float2(0.7071, -0.7071)"),
    "pont": dict(voie="0.0700, 0.0790, 0.0980", base="0.0660, 0.0740, 0.0920", ruine="0.0600, 0.0680, 0.0850", sauvage="0.0560, 0.0640, 0.0800", herbe=.0, chemin=1.10, gris=.5, neige=1, axe="float2(0.7071, -0.7071)"),
    "cratere": dict(voie="0.0680, 0.0560, 0.0500", base="0.0580, 0.0560, 0.0640", ruine="0.0560, 0.0490, 0.0470", sauvage="0.0440, 0.0400, 0.0430", herbe=.22, chemin=1.20, gris=.30, neige=0, axe="float2(1, 0)"),
    # L'Ile : herbe et neige suivent le masque des regions (Bi : r neige, g sable, b terre de l'Envers, a sel)
    "ile": dict(voie="0.0640, 0.0580, 0.0560", base="0.0560, 0.0560, 0.0640", ruine="0.0520, 0.0500, 0.0500", sauvage="0.0420, 0.0430, 0.0400", herbe="(1 - saturate(Bi.r + Bi.g + Bi.b * 0.9 + Bi.a * 0.8))", chemin=1.55, gris=.22, neige="Bi.r", axe="float2(1, 0)"),
}


def cadre(nom):
    d = json.load(open(os.path.join(ART, "_decor_%s.json" % nom)))
    with open(os.path.join(ART, "_hauteur_%s.bin" % nom), "rb") as h:
        import struct
        nx, ny, x0, y0, st = struct.unpack("<II3f", h.read(20))
    return d["style"], x0, y0, (nx - 1) * st, (ny - 1) * st


def step_sol():
    for nom in NOMS:
        if not os.path.exists(os.path.join(ART, "_decor_%s.json" % nom)):
            continue
        style, x0, y0, lx, ly = cadre(nom)
        q = STYLE[style]
        m = Mat("M_Sol" + nom)
        wp, vn = m.node("WorldPosition"), m.node("VertexNormalWS")
        P = {"P": (wp, "")}
        uv0 = m.custom("return (P.xy - float2(%.1f, %.1f)) / float2(%.1f, %.1f);" % (x0, y0, lx, ly), P, 2)
        A = lambda n: load(ROOT + "/Art/T_" + n)
        inp = {"P": (wp, ""), "VN": (vn, ""), "T": (m.node("Time"), ""), "S": (tex_node(m, A("Sol" + nom), None, uv0), "RGBA"), "Zo": (tex_node(m, A("Zone" + nom), None, uv0), "RGBA"), **sols.entrees(m, nom, uv0)}
        ile = style == "ile"
        if ile:
            inp["Bi"] = (tex_node(m, A("Biome" + nom), None, uv0), "RGBA")
        sols.sorties(m, m.custom(sols.assemble(nom, q, sols.TERRES if ile else "", eau=-62.0 if style in ("val", "ile") else None, SABLE="Bi.g" if ile else 0), inp, 3, ("Nrm", "Rgh", "Mist")))
        m.done()
        if style == "pont":                                  # hautes herbes prises par le givre
            for i in range(4):
                mi = mat_instance("MI_BuissonG%d" % i, "M_Buisson")
                MEL.set_material_instance_scalar_parameter_value(mi, "Numero", i)
                MEL.set_material_instance_vector_parameter_value(mi, "Tint", unreal.LinearColor(.62, .86, 1.10, 1))
                MEL.set_material_instance_scalar_parameter_value(mi, "TintA", .72)
                EAL.save_loaded_asset(mi)
        log("sol de la carte", nom)


def niveau(nom):
    d = json.load(open(os.path.join(ART, "_decor_%s.json" % nom)))
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    act = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    path = ROOT + "/Maps/" + nom
    if EAL.does_asset_exist(path):
        les.load_level(path)
        for a in act.get_all_level_actors():
            if not isinstance(a, unreal.WorldSettings):
                act.destroy_actor(a)
    else:
        les.new_level(path)
    V, R, LC = unreal.Vector, unreal.Rotator, unreal.LinearColor
    M = lambda n: load(ROOT + "/Meshes/" + n)
    ciel = d["ciel"]

    def spawn(cls, x=0, y=0, z=0, yaw=0, name=None, folder=None, pitch=0):
        a = act.spawn_actor_from_class(cls, V(x, y, z), R(roll=0, pitch=pitch, yaw=yaw))
        if name:
            a.set_actor_label(name)
        if folder:
            a.set_folder_path(folder)
        return a

    # --- Relief et vide
    sol = load(ROOT + "/Materials/M_Sol" + nom)
    for n in d["terrain"]:
        part = n[len("SM_Terrain" + nom)]                    # T passages, I ilots, E pente invisible des escaliers, V sol visible sous les marches
        a = spawn(unreal.StaticMeshActor, name=n[3:], folder="Relief")
        c = a.static_mesh_component
        c.set_static_mesh(M(n))
        c.set_material(0, sol)
        c.set_editor_property("can_ever_affect_navigation", part in "TE")
        if part == "E":
            c.set_editor_property("visible", False)
        if part == "V":
            c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    a = spawn(unreal.StaticMeshActor, 0, 0, ciel.get("vide", -540), name="Vide", folder="Relief")
    c = a.static_mesh_component
    c.set_static_mesh(EAL.load_asset("/Engine/BasicShapes/Plane"))
    c.set_material(0, load(ROOT + "/Materials/M_Void"))
    c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    c.set_editor_property("can_ever_affect_navigation", False)
    c.set_editor_property("cast_shadow", False)
    a.set_actor_scale3d(V(620, 620, 1))

    # --- Lumiere
    sun = spawn(unreal.DirectionalLight, 0, 0, 2000, ciel.get("cap", -118), "Lune", "Lumiere", ciel.get("site", -50))
    c = sun.get_component_by_class(unreal.DirectionalLightComponent)
    c.set_mobility(unreal.ComponentMobility.MOVABLE)
    col = lambda q: unreal.Color(r=q[0], g=q[1], b=q[2], a=255)
    for key, val in (("intensity", ciel.get("lune", 2.9)), ("light_color", col(ciel.get("teinte", (236, 236, 250)))), ("atmosphere_sun_light", True), ("dynamic_shadow_distance_movable_light", 9000), ("light_source_angle", 2.2)):
        c.set_editor_property(key, val)
    spawn(unreal.SkyAtmosphere, name="Atmosphere", folder="Lumiere")
    sky = spawn(unreal.SkyLight, 0, 0, 1500, name="Ciel", folder="Lumiere").get_component_by_class(unreal.SkyLightComponent)
    sky.set_mobility(unreal.ComponentMobility.MOVABLE)
    for key, val in (("real_time_capture", True), ("intensity", ciel.get("ciel", 2.7)), ("light_color", col(ciel.get("ambiance", (255, 218, 184))))):
        sky.set_editor_property(key, val)
    fog = spawn(unreal.ExponentialHeightFog, 0, 0, -260, name="Brume", folder="Lumiere").get_component_by_class(unreal.ExponentialHeightFogComponent)
    for key, val in (("fog_density", .020), ("fog_height_falloff", .55), ("start_distance", 1500.0), ("fog_inscattering_luminance", LC(*ciel.get("brume", (.010, .022, .034)), 1))):
        try:
            fog.set_editor_property(key, val)
        except Exception as e:
            log("brume", key, e)
    pp = spawn(unreal.PostProcessVolume, name="Rendu", folder="Lumiere")
    pp.set_editor_property("unbound", True)
    s = pp.get_editor_property("settings")
    V4 = unreal.Vector4
    for key, val in {"auto_exposure_method": unreal.AutoExposureMethod.AEM_MANUAL, "auto_exposure_apply_physical_camera_exposure": False, "auto_exposure_bias": ciel.get("expo", 0.9),
                     "bloom_intensity": 0.50, "motion_blur_amount": 0.0, "vignette_intensity": 0.32, "color_saturation": V4(1.07, 1.07, 1.07, 1), "color_contrast": V4(1.05, 1.05, 1.05, 1),
                     "color_gain_shadows": V4(.98, 1.0, 1.10, 1), "color_gain_highlights": V4(1.04, 1.01, .95, 1)}.items():
        s.set_editor_property("override_" + key, True)
        s.set_editor_property(key, val)
    pp.set_editor_property("settings", s)
    for x, y, z, r, g, b, cd, ray, n in d["lampes"]:
        p = spawn(unreal.PointLight, x, y, z, 0, n, "Lumiere").get_component_by_class(unreal.PointLightComponent)
        p.set_mobility(unreal.ComponentMobility.MOVABLE)
        for k, v in (("intensity_units", unreal.LightUnits.CANDELAS), ("intensity", cd), ("attenuation_radius", ray), ("light_color", unreal.Color(r=int(r), g=int(g), b=int(b), a=255)), ("cast_shadows", False), ("specular_scale", .6)):
            p.set_editor_property(k, v)

    # --- Regles du jeu
    T, K, MT, BF = unreal.MobaTeam, unreal.MobaKind, unreal.MobaMonsterType, unreal.MobaBuff
    eq = {"bleu": T.BLUE, "rouge": T.RED, "": T.NEUTRAL}

    def acteur(cls, q, n, props, folder="Jeu"):
        a = spawn(cls, q.get("x", 0), q.get("y", 0), q.get("z", 0), q.get("yaw", 0), n, folder)
        for k, v in props.items():
            a.set_editor_property(k, v)
        if q.get("k"):
            a.set_actor_scale3d(V(q["k"], q["k"], q["k"]))
        return a
    for q in d["acteurs"]:
        t = q["t"]
        if t == "voie":
            acteur(unreal.MobaLane, {}, "Voie_%d" % q["id"], dict(lane_id=q["id"], points=[V(x, y, 0) for x, y in q["pts"]]))
        elif t == "herbe":
            acteur(unreal.MobaBrush, q, "Herbes", dict(numero=q["id"], extent=unreal.Vector2D(q["ex"], q["ey"])), "Jungle")
        elif t == "camp":
            acteur(unreal.MobaCamp, q, "Camp_" + q["type"], dict(type=getattr(MT, q["type"].upper()), helpers=q["n"], first_spawn=q["premier"], respawn_time=q["encore"], fin=q.get("fin", 0), crest={"ember": BF.EMBER, "tide": BF.TIDE}.get(q["bonus"], BF.NONE)), "Jungle")
        elif t == "fontaine":
            acteur(unreal.MobaFountain, q, "Fontaine_" + q["eq"], dict(team=eq[q["eq"]]), "Batiments")
        elif t == "boutique":
            acteur(unreal.MobaShop, q, "Boutique_" + q["eq"], dict(team=eq[q["eq"]]), "Batiments")
        elif t == "batiment":
            acteur(unreal.MobaStructure, q, "%s_%s_%d_%d" % (q["type"], q["eq"], q["voie"], q["rang"]), dict(structure_kind={"turret": K.TURRET, "inhib": K.INHIBITOR, "nexus": K.NEXUS}[q["type"]], lane=q["voie"], tier=q["rang"], structure_team=eq[q["eq"]]), "Batiments")
        elif t == "bati":                                    # on y entre : murs solides, toit qui s'efface (MobaBati.cpp)
            a = acteur(unreal.MobaBati, q, "Bati_" + q["nom"], dict(nom=q["nom"]), "Batiments")
            for k in ("Bas", "Haut", "Dedans"):
                a.get_editor_property(k.lower()).set_static_mesh(M("SM_B_%s_%s" % (q["nom"], k)))
        elif t == "soin":
            acteur(unreal.MobaRelic, q, "Soin", dict(soin=q["soin"], premier=q["premier"], retour=q["retour"], forme=q["forme"]))
        elif t == "point":
            acteur(unreal.MobaPoint, q, "Tour_%d" % q["rang"], dict(rang=q["rang"], nom=q["nom"], depart=eq[q["eq"]]))
        elif t == "vitesse":
            acteur(unreal.MobaVitesse, q, "Vitesse", {})
        elif t == "depart":
            spawn(unreal.PlayerStart, q["x"], q["y"], q["z"], name="Depart", folder="Jeu")
    x0, y0, x1, y1 = d["bornes"]
    nav = spawn(unreal.NavMeshBoundsVolume, 0, 0, 130, name="Navigation", folder="Jeu")
    nav.set_actor_scale3d(V((x1 - x0) / 200, (y1 - y0) / 200, 3.8))
    for q in (nav, pp):                                      # invisibles aux rayons qui cherchent le sol
        q.get_editor_property("brush_component").set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)

    # --- Decor
    for q in d["props"]:
        a = spawn(unreal.StaticMeshActor, q["x"], q["y"], q["z"], q["yaw"], q["m"][3:], "Decor")
        c = a.static_mesh_component
        c.set_static_mesh(M(q["m"]))
        c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        c.set_editor_property("can_ever_affect_navigation", False)
        a.set_actor_scale3d(V(*q["s"]))
        if q["mat"]:
            c.set_material(0, load(ROOT + "/Materials/" + q["mat"]))
    sc = spawn(unreal.MobaScenery, name="Decor", folder="Decor")
    n = 0
    for cle, L in d["lots"].items():
        mesh, mat = cle.split("|")
        sm = M(mesh)
        if not sm:
            log("maillage absent", mesh)
            continue
        tr = [unreal.Transform(V(q[0], q[1], q[2]), R(roll=q[5], pitch=q[4], yaw=q[3]), V(q[6], q[7], q[8])) for q in L]
        sc.add_batch(sm, tr, not mesh.startswith(("SM_Grass", "SM_Haute", "SM_Tuft", "SM_Fern", "SM_Flower", "SM_Broad", "SM_Flamme", "SM_Talus", "SM_K_Nenuphar", "SM_K_Roseau")), 0)
        if mat:
            sc.get_editor_property("batches")[-1].set_material(0, load(ROOT + "/Materials/" + mat))
        n += len(tr)
    les.save_current_level()
    log("niveau %s enregistre : %d acteurs, %d pieces de decor, %d lumieres" % (nom, len(act.get_all_level_actors()), n, len(d["lampes"])))


def step_level():
    for nom in NOMS:
        if os.path.exists(os.path.join(ART, "_decor_%s.json" % nom)):
            niveau(nom)


def run():
    for e in os.environ.get("MOBA_STEPS", "sol,level").split(","):
        try:
            {"sol": step_sol, "level": step_level}[e]()
            log("etape", e, "faite")
        except Exception:
            unreal.log_error("[MOBA] ERREUR dans %s\n%s" % (e, traceback.format_exc()))
    log("TERMINE")
