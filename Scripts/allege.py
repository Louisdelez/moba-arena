"""Range les textures des champions dans le groupe « Character », que le jeu borne selon le reglage et le nombre de champions.

Les corps ne sont jamais alleges. Mesure du 24/12/2026 : sans aucun corps a l'image, le Val gagne 1 image/s et l'Ile 6.
Des niveaux de detail n'en rendraient qu'une partie, au prix de modeles moins beaux.

art_import s'en sert a chaque import. Seul, sur ce qui est deja dans le jeu, trente champions a la fois au plus (la memoire ne suit pas au dela de soixante) :
  .\\run_unreal.ps1 -Module allege -Steps textures -Only H0,H1,H2
"""
import os
import traceback

import unreal

ROOT = "/Game/Moba"
EAL = unreal.EditorAssetLibrary
ONLY = tuple(x for x in os.environ.get("MOBA_ONLY", "").split(",") if x)


def log(*a):
    unreal.log("[MOBA] " + " ".join(str(x) for x in a))


def groupe(t):
    """Vrai si la texture a change."""
    if t.get_editor_property("lod_group") == unreal.TextureGroup.TEXTUREGROUP_CHARACTER:
        return False
    t.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_CHARACTER)
    return True


def step_textures():
    k = 0
    for i in range(90):
        for s in "CMN":
            p = ROOT + "/Art/T_H%d_%s" % (i, s)
            if (ONLY and "H%d" % i not in ONLY) or not EAL.does_asset_exist(p):
                continue
            t = EAL.load_asset(p)
            if groupe(t):
                EAL.save_loaded_asset(t)
                k += 1
        unreal.SystemLibrary.collect_garbage()
    log("textures rangees :", k)


def run():
    try:
        step_textures()
    except Exception:
        unreal.log_error("[MOBA] ERREUR\n" + traceback.format_exc())
    log("TERMINE")
