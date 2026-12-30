"""Importe dans Unreal les sons de Saved\\Sons (voir docs/SONS.md). Seuls les fichiers nouveaux ou changes sont repris.

    Scripts\\run_unreal.ps1 -Module sons_import -Steps x -Log sons.log            tout ce qui a change
    ... -Only 'M_,C9_'                                                             seulement les noms qui commencent ainsi
    ... -Module sons_import -Steps regle                                           repose seulement les reglages, sans reimporter

Une voix va dans /Game/Moba/Audio/Voix/fr ou /en, tout le reste dans /Game/Moba/Audio.
"""
import os
import time

import unreal

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = os.path.join(RACINE, "Saved", "Sons")
JEU = os.path.join(RACINE, "Content", "Moba", "Audio")
EAL = unreal.EditorAssetLibrary
Charge = unreal.SoundWaveLoadingBehavior


def dossiers():
    return [("", ""), ("fr", "Voix/fr"), ("en", "Voix/en")]


def regle(s, nom):
    """Ce que le moteur doit savoir de chaque famille."""
    long = nom.startswith(("M_", "A_"))
    s.set_editor_property("looping", nom.startswith("A_"))
    # Musique et ambiance se lisent au fil de l'eau. Un son court est entier dans son fichier : garde dans le tampon du moteur (RETAIN_ON_LOAD),
    # il y prend une place pour toujours ; a 2 600 sons le tampon est plein ("Cache blown") et la musique se tait apres quelques secondes.
    s.set_editor_property("loading_behavior", Charge.LOAD_ON_DEMAND if long else Charge.FORCE_INLINE)
    s.set_editor_property("priority", 90.0 if long else 80.0 if nom[0] in "VN" and "_" in nom and not nom.startswith("Nu_") else 60.0 if nom.startswith(("J_", "U_", "C")) else 40.0)
    s.set_editor_property("virtualization_mode", unreal.VirtualizationMode.PLAY_WHEN_SILENT if long else unreal.VirtualizationMode.DISABLED)


def run():
    if os.environ.get("MOBA_STEPS") == "regle":
        return regle_tout()
    seuls = [x for x in os.environ.get("MOBA_ONLY", "").split(",") if x]
    outils = unreal.AssetToolsHelpers.get_asset_tools()
    t0, taches = time.time(), []
    for source, but in dossiers():
        d = os.path.join(SOURCE, source)
        for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
            nom, ext = os.path.splitext(f)
            if ext != ".wav" or (seuls and not nom.startswith(tuple(seuls))):
                continue
            u = os.path.join(JEU, *but.split("/"), nom + ".uasset") if but else os.path.join(JEU, nom + ".uasset")
            if os.path.exists(u) and os.path.getmtime(u) >= os.path.getmtime(os.path.join(d, f)):
                continue
            t = unreal.AssetImportTask()
            t.set_editor_property("filename", os.path.join(d, f))
            t.set_editor_property("destination_path", "/Game/Moba/Audio" + ("/" + but if but else ""))
            t.set_editor_property("destination_name", nom)
            t.set_editor_property("automated", True)
            t.set_editor_property("replace_existing", True)
            t.set_editor_property("save", False)
            taches.append((t, nom))
    unreal.log("[MOBA] %d sons a importer" % len(taches))
    bon = 0
    for i in range(0, len(taches), 100):
        lot = taches[i:i + 100]
        outils.import_asset_tasks([t for t, _ in lot])
        for t, nom in lot:
            for chemin in t.get_editor_property("imported_object_paths"):
                s = EAL.load_asset(chemin)
                if isinstance(s, unreal.SoundWave):
                    regle(s, nom)
                    bon += EAL.save_loaded_asset(s, False)
        unreal.SystemLibrary.collect_garbage()
    unreal.log("[MOBA] %d sons importes en %.0f s" % (bon, time.time() - t0))
    if bon < len(taches):
        unreal.log_error("[MOBA] %d sons refuses" % (len(taches) - bon))


def regle_tout():
    """Repose les reglages de regle() sur tous les sons deja importes."""
    t0, n = time.time(), 0
    for i, chemin in enumerate(sorted(EAL.list_assets("/Game/Moba/Audio", True, False))):
        s = EAL.load_asset(chemin)
        if isinstance(s, unreal.SoundWave):
            regle(s, chemin.split(".")[-1])
            n += EAL.save_loaded_asset(s, False)
        if i % 200 == 199:
            unreal.SystemLibrary.collect_garbage()
    unreal.log("[MOBA] %d sons regles en %.0f s" % (n, time.time() - t0))
