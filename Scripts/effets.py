"""Matieres des marques au sol et des tirs : cercles, bande de visee, projectiles, particules. Tout est mince et mat, pour rester derriere les personnages."""
import unreal

import art_import as A
import visee
from art_import import MP, log

UNLIT = unreal.MaterialShadingModel.MSM_UNLIT
# Aucune couleur ne depasse 1 : elle garde sa teinte au lieu de virer au blanc
COULEUR = "Col / max(1.0, max(Col.r, max(Col.g, Col.b)))"


def cercle():
    """M_FxRing : un trait de 2,4 cm quel que soit le rayon, jamais plus fin qu'un point d'ecran ; le dedans se devine a peine."""
    m = A.Mat("M_FxRing", blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT, shading_model=UNLIT, two_sided=True)
    hors = unreal.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS
    col = (m.vec("Color", (1, 1, 1)), "")
    m.scl("Thin", 0)                                       # ancien reglage, encore donne par le jeu : sans effet
    o = m.custom("""
float r = length(UV * 2 - 1), R = length(WP.xy - OP.xy) / max(r, 0.02), d = (1 - r) * R, px = max(fwidth(d), 0.01), w = max(2.4, px * 1.05);
float e = smoothstep(0, px, d) * (1 - smoothstep(w, w + px, d));
float b = step(0, d) * pow(saturate(1 - d / min(70, R * 0.35)), 2) * 0.07, f = Fill * 0.55 * step(0, d) * (0.35 + 0.65 * r * r);
return saturate((e * 0.9 + b + f) * Opacity);
""", {"UV": (m.node("TextureCoordinate"), ""), "WP": (m.node("WorldPosition", world_position_shader_offset=hors), ""), "OP": (m.node("ObjectPositionWS"), ""), "Fill": (m.scl("Fill", 0), ""), "Opacity": (m.scl("Opacity", 1), "")}, 1)
    m.out(m.custom("return " + COULEUR + " * 1.10 + 0.03;", {"Col": col}, 3), "", MP.MP_EMISSIVE_COLOR)
    m.out(o, "", MP.MP_OPACITY)
    # le sol ondule : les cercles se dessinent un peu au-dessus, vers la camera
    m.out(m.custom("return normalize(Cam - WP) * 18;", {"Cam": (m.node("CameraPositionWS"), ""), "WP": (m.node("WorldPosition"), "")}, 3), "", MP.MP_WORLD_POSITION_OFFSET)
    m.done()
    log("M_FxRing refaite")


def tir():
    """M_FxSolid : le corps des tirs lumineux."""
    m = A.Mat("M_FxSolid", blend_mode=unreal.BlendMode.BLEND_OPAQUE, shading_model=UNLIT, two_sided=True)
    m.out(m.custom("float k = 0.50 + 0.50 * saturate(dot(N, V)); return (" + COULEUR + " * 0.92 + 0.05) * k;", {"Col": (m.vec("Color", (1, 1, 1)), ""), "N": (m.node("PixelNormalWS"), ""), "V": (m.node("CameraVectorWS"), "")}, 3), "", MP.MP_EMISSIVE_COLOR)
    m.done()
    log("M_FxSolid refaite")


def run():
    cercle()
    tir()
    visee.ligne()
    A.step_fx()
    log("TERMINE")