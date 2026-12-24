"""Matiere de la bande de visee des sorts en ligne : trait fin, fond a peine teinte, chevrons legers tournes vers la cible."""
import unreal

import art_import as A
from art_import import MP, log


def ligne():
    m = A.Mat("M_FxLine", blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT, shading_model=unreal.MaterialShadingModel.MSM_UNLIT, two_sided=True)
    col = (m.vec("Color", (1, 1, 1)), "")
    o = m.custom("""
float v = abs(UV.y * 2 - 1), x = UV.x * Len, bord = (1 - v) * Demi, bout = (1 - UV.x) * Len;
float mi = min(bord, bout), px = max(fwidth(mi), 0.01), w = max(2.2, px * 1.05), e = 1 - smoothstep(w, w + px, mi);
float ch = smoothstep(0.045, 0.030, abs(frac((x + v * min(Demi, 90) * 0.7) / 190) - 0.5)) * smoothstep(0.92, 0.70, v);
return saturate((e * 0.80 + 0.026 + ch * 0.055) * smoothstep(0.0, 0.35, UV.x + 0.06) * Opacity);
""", {"UV": (m.node("TextureCoordinate"), ""), "Len": (m.scl("Len", 1000), ""), "Demi": (m.scl("Demi", 60), ""), "Opacity": (m.scl("Opacity", .8), "")}, 1)
    m.out(m.custom("return Col / max(1.0, max(Col.r, max(Col.g, Col.b))) * 1.05 + 0.03;", {"Col": col}, 3), "", MP.MP_EMISSIVE_COLOR)
    m.out(o, "", MP.MP_OPACITY)
    m.out(m.custom("return normalize(Cam - WP) * 18;", {"Cam": (m.node("CameraPositionWS"), ""), "WP": (m.node("WorldPosition"), "")}, 3), "", MP.MP_WORLD_POSITION_OFFSET)
    m.done()
    log("M_FxLine refaite")


def run():
    ligne()
