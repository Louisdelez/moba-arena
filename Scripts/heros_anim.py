"""Rattache ABP_Unarmed a UMobaHeroAnim : le torse joue les gestes de combat pendant que les jambes courent."""
import unreal

from art_import import EAL, log

ABP = "/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed"


def run():
    bp = EAL.load_asset(ABP)
    cls = unreal.load_class(None, "/Script/MobaArena.MobaHeroAnim")
    L = unreal.BlueprintEditorLibrary
    L.reparent_blueprint(bp, cls)
    ok = L.compile_blueprint(bp)
    log("compile : %s, parent : %s" % (ok, L.generated_class(bp).get_name()))
    log("enregistre : %s" % EAL.save_loaded_asset(bp, False))
    log("TERMINE")
