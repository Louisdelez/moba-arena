"""Joue une partie de chaque mode, sans image ni haut-parleur, et dit ce qu'on y entend : sons, manques, niveaux.

    D:\\Programmes\\audio-outils\\venv-bruitages\\Scripts\\python.exe Scripts\\sons_essai.py                 les huit cartes, deux a la fois
    ... sons_essai.py Val Lice --fin 120 --hero 9
    ... sons_essai.py Val Nuee --en-ligne                                                                     un serveur, deux joueurs
    ... sons_essai.py --relit                                                                                seulement relire les derniers essais
"""
import collections
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import soundfile as sf

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
RACINE = os.path.dirname(ICI)
CARTES = ["BoisTordu", "Val", "Pont", "Cratere", "Ile", "Terres", "Lice", "Nuee"]
FAMILLES = [("musique", r"M_"), ("ambiance", r"A_"), ("voix", r"V\d"), ("annonceur", r"N_"), ("sorts", r"C\d"), ("coups", r"[FT]_|K_\w+_a"), ("matieres", r"[LIB]_"), ("betes", r"K_\w+_[cm]"), ("interface", r"U_"), ("partie", r"J_"), ("mode", r"Te_|Il_|Li_|Nu_")]


def joue(carte, hero, fin):
    n = CARTES.index(carte)
    niveau = carte if n < 6 else "Terres"
    a = ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", os.path.join(ICI, "test_game.ps1"), "-Name", "son_" + carte, "-Hero", str(hero), "-Play", "-NoRender", "-Son", "-Shots", "900",
         "-End", str(fin), "-Timeout", str(fin + 80), "-Extra", "-MobaLangue=fr" + {5: " -MobaEssaiTerres", 6: " -MobaChoix=jeu/lice -MobaVite", 7: " -MobaChoix=jeu/nuee"}.get(n, "")]
    if niveau != "BoisTordu":
        a += ["-Carte", niveau]
    if n == 5:
        a.remove("-Play")      # la survie se joue pas a pas, voir docs/TESTS.md
    subprocess.run(a, capture_output=True)
    return lit(carte)


def joue_en_ligne(carte, fin, port):
    """Un serveur et deux joueurs automatiques ; on ecoute le premier."""
    subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", os.path.join(ICI, "test_reseau.ps1"), "-Name", "sonr_" + carte, "-Carte", carte, "-Joueurs", "2", "-Duree", str(fin), "-Port", str(port),
                    "-Timeout", str(fin + 90), "-Son"], capture_output=True)
    return lit(carte, True)


def lit(carte, en_ligne=False):
    d = os.path.join(RACINE, "Saved", "Tests", ("sonr_" if en_ligne else "son_") + carte)
    r = ["== %s%s" % (carte, " en ligne" if en_ligne else "")]
    try:
        t = open(os.path.join(d, "joueur1.log" if en_ligne else "game.log"), encoding="utf-8", errors="replace").read()
    except OSError:
        return "== %s : pas de journal" % carte
    joues = [(float(a), b, float(c)) for a, b, c in re.findall(r"SON (\d+\.\d+) (\S+) (\d+\.\d+)", t)]
    manque = sorted(set(re.findall(r"SON (?:\d+\.\d+ )(\S+) \d+\.\d+ \(absent\)", t)))
    for nom, m in FAMILLES:
        x = collections.Counter(re.sub(r"_v\d$", "", b) for _, b, _ in joues if re.match(m, b))
        if x:
            r.append("  %-10s %4d  %s" % (nom, sum(x.values()), " ".join("%s:%d" % y for y in x.most_common(14))))
    if manque:
        r.append("  ABSENTS %d : %s" % (len(manque), " ".join(manque[:40])))
    for x in re.findall(r"(Fatal error.*|Ensure condition.*|Assertion failed.*)", t)[:3]:
        r.append("  ERREUR " + x[:200])
    for x in re.findall(r"SON (cout : .*)", t)[-1:]:
        r.append("  " + x)
    if "Cache blown" in t:
        r.append("  TAMPON PLEIN %d fois : la musique va se taire (voir regle() dans sons_import.py)" % t.count("Cache blown"))
    f = os.path.join(d, "son.wav")
    if os.path.exists(f) and os.path.getsize(f) > 1000:
        a, h = sf.read(f, dtype="float32")
        from sons_bruits import pese
        k = sum(pese(a[:, i]) ** 2 for i in range(a.shape[1]))
        z = np.flatnonzero(k.reshape(-1)[: len(k) // h * h].reshape(-1, h).max(1) > 1e-9)      # secondes ou il se passe quelque chose
        if len(z) and len(z) < z[-1] - z[0] + 1:
            r.append("  silence    %d s sur %d (normal quand la musique se repose et que rien ne se bat)" % (z[-1] - z[0] + 1 - len(z), z[-1] - z[0] + 1))
        n = int(0.4 * h)
        b = 10 * np.log10(k[: len(k) // n * n].reshape(-1, n).mean(1) + 1e-12)
        sec = len(a) / h
        r.append("  niveau     %.0f s, moyen %.1f dB, le plus fort %.1f dB (0,4 s), pointe %.2f, sature %d fois, gauche-droite %.2f" % (
            sec, 10 * np.log10(k.mean() + 1e-12), b.max(), np.abs(a).max(), int((np.abs(a) > 0.999).sum()), np.abs(a[:, 0] - a[:, 1]).max()))
        r.append("  densite    %.1f sons par seconde, au plus %d dans une seconde" % (len(joues) / max(1, sec), max(collections.Counter(int(x) for x, _, _ in joues).values(), default=0)))
    return "\n".join(r)


def main():
    arg = sys.argv[1:]
    val = lambda n, d: int(arg[arg.index(n) + 1]) if n in arg else d
    quoi = [c for c in CARTES if c in arg] or CARTES
    if "--relit" in arg:
        print("\n".join(lit(c) for c in quoi))
        return
    if "--en-ligne" in arg:
        for i, c in enumerate(quoi):
            print(joue_en_ligne(c, val("--fin", 60), 7790 + i), flush=True)
        return
    with ThreadPoolExecutor(2) as p:      # jamais plus de deux jeux ouverts
        for r in p.map(lambda c: joue(c, val("--hero", 6), val("--fin", 90)), quoi):
            print(r, flush=True)


if __name__ == "__main__":
    main()
