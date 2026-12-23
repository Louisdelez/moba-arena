"""Matiere de la bande de visee des sorts en ligne : trait fin, fond a peine teinte, chevrons legers tournes vers la cible."""
import unreal

import art_import as A
from art_import import MP, log


def ligne():
    m = A.Mat("M_FxLine", blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT, shading_model=unreal.MaterialShadingModel.MSM_UNLIT, two_sided=True)
    col = (m.vec("Color", (1, 1, 1)), "")
    o = m.custom("""
float v = abs(UV.y * 2 - 1), x = UV.x * Len, bord = (1 - v) * Demi, bout = (1 - UV.x) * Len;
float e = smoothstep(5.5, 3.0, min(bord, bout));
float ch = smoothstep(0.045, 0.030, abs(frac((x + v * min(Demi, 90) * 0.7) / 190) - 0.5)) * smoothstep(0.92, 0.70, v);
return saturate((e * 0.75 + 0.075 + ch * 0.17) * smoothstep(0.0, 0.35, UV.x + 0.06) * Opacity);
""", {"UV": (m.node("TextureCoordinate"), ""), "Len": (m.scl("Len", 1000), ""), "Demi": (m.scl("Demi", 60), ""), "Opacity": (m.scl("Opacity", .8), "")}, 1)
    m.out(m.custom("return Col * 1.7 + 0.04;", {"Col": col}, 3), "", MP.MP_EMISSIVE_COLOR)
    m.out(o, "", MP.MP_OPACITY)
    m.out(m.custom("return normalize(Cam - WP) * 18;", {"Cam": (m.node("CameraPositionWS"), ""), "WP": (m.node("WorldPosition"), "")}, 3), "", MP.MP_WORLD_POSITION_OFFSET)
    m.done()
    log("M_FxLine refaite")


def run():
    ligne()
