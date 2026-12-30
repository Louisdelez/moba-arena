"""Importe les creatures a squelette : images peintes -> matieres, fichiers .rig -> squelettes, modeles, mouvements (dossier /Game/Moba/Betes)."""
import os
import time

import unreal

import art_import as A
from art_import import EAL, MEL, MP, ROOT, load, log, tex_node

DOS = ROOT + "/Betes"


def matiere():
    """Meme peinture que les autres creatures, sans les articulations calculees par la matiere, avec les formes d'ombre et la transparence des champions."""
    D = {k: load(ROOT + "/Art/T_Turret_" + k) for k in "CNM"}
    m = A.Mat("M_Bete", used_with_skeletal_mesh=True, blend_mode=unreal.BlendMode.BLEND_MASKED)
    c, n, k = (tex_node(m, D[x], "Tex" + x) for x in "CNM")
    inp = {"C": (c, "RGBA"), "M": (k, "RGBA"), "Team": (m.vec("TeamColor", (.8, .6, .2)), ""), "Flash": (m.scl("Flash", 0), ""), "Glow": (m.scl("Glow", 2.0), ""), "Gain": (m.scl("Gain", 1.15), ""), "N": (m.node("PixelNormalWS"), ""), "V": (m.node("CameraVectorWS"), ""),
           "Ghost": (m.scl("Ghost", 0), ""), "Acc": (m.vec("Accent", (1, .5, .1)), ""), "Lisere": (m.scl("Lisere", .16), "")}
    s = "return base * (1 - M.a * 0.85);"
    assert A.PROP.count(s) == 1
    x = m.custom(A.PROP.replace(s, """
float nv = saturate(dot(N, V)), f = pow(1 - nv, 3.0);
float cote = dot(N, ResolvedView.ViewRight) * -0.80 + dot(N, ResolvedView.ViewUp) * 0.45;
Emis += float3(1.0, 0.94, 0.98) * smoothstep(0.30, 0.25, nv) * smoothstep(0.52, 0.60, cote) * saturate(fwidth(nv) * 25 - 0.15) * Lisere;      // seulement la ou la forme tourne : jamais toute une face plate
Emis = lerp(Emis, Acc * (0.25 + f * 2.5), Ghost);
return lerp(base * (1 - M.a * 0.85), 0.01, Ghost * 0.9);"""), inp, 3, ("Emis", "Orm"))
    m.out(x, "", MP.MP_BASE_COLOR)
    m.out(x, "Emis", MP.MP_EMISSIVE_COLOR)
    for i, p in enumerate((MP.MP_AMBIENT_OCCLUSION, MP.MP_ROUGHNESS, MP.MP_METALLIC)):
        q = m.node("ComponentMask", r=i == 0, g=i == 1, b=i == 2, a=False)
        MEL.connect_material_expressions(x, "Orm", q, "")
        m.out(q, "", p)
    m.out(n, "RGB", MP.MP_NORMAL)
    m.out(m.custom("""
#if SHADOW_DEPTH_SHADER
return 1;
#else
return Opaque > 0.985 ? 1 : step(InterleavedGradientNoise(Parameters.SvPosition.xy, View.StateFrameIndexMod8), Opaque);
#endif
""", {"Opaque": (m.scl("Opaque", 1), "")}, 1), "", MP.MP_OPACITY_MASK)
    m.done()


def run():
    seul = [q for q in os.environ.get("MOBA_ONLY", "").replace("+", ",").split(",") if q]
    if not load(ROOT + "/Materials/M_Bete") or "mat" in os.environ.get("MOBA_STEPS", ""):
        matiere()
        log("matiere M_Bete faite")
    n = 0
    for f in sorted(os.listdir(A.ART)):
        if not f.startswith("SK_") or not f.endswith(".rig"):
            continue
        nom, t0 = f[3:-4], time.time()
        if seul and nom not in seul and nom[2:] not in seul:
            continue
        ch = os.path.join(A.ART, f)
        mats = []
        for q in unreal.MobaBetesOutil.images(ch):
            mi = A.mat_instance("MI_Bete_" + q, "M_Bete")
            for k in "CNM":
                MEL.set_material_instance_texture_parameter_value(mi, "Tex" + k, load(ROOT + "/Art/T_%s_%s" % (q, k)))
            EAL.save_loaded_asset(mi)
            mats.append(mi)
        for a in list(EAL.list_assets(DOS, False)):
            b = a.split("/")[-1].split(".")[0]
            if b in ("SK_" + nom, "SQ_" + nom) or (b.startswith("AN_" + nom + "_") and b[len(nom) + 4:] in ("Repos", "Marche", "Course", "Attaque", "Attaque2", "Bond", "Appel", "Mort", "Mort2")):
                EAL.delete_asset(a)
        r = [str(q) for q in unreal.MobaBetesOutil.importe(ch, DOS, nom, mats)]
        if not r or r[0].startswith("ECHEC"):
            log("ECHEC %s : %s" % (nom, r))
            continue
        for a in r:
            EAL.save_asset(a, False)
        sk = load(DOS + "/SK_" + nom)
        b = sk.get_bounds()
        n += 1
        log("%s : %d mouvements, %d matieres, volume %s, %.0f s" % (nom, len(r) - 2, len(mats), [round(v) for v in (b.box_extent.x, b.box_extent.y, b.box_extent.z)], time.time() - t0))
    log("creatures importees : %d" % n)
