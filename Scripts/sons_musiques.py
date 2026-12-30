"""Compose les musiques de sons_liste.py (ACE-Step 1.5, licence MIT), sur cette machine. Trois temps, trois environnements :

    D:\\Programmes\\ACE-Step\\.venv\\Scripts\\python.exe -u Scripts\\sons_musiques.py compose [noms]      deux prises par morceau ; deux de plus pour les noms donnes
    D:\\Programmes\\video-outils\\.venv\\Scripts\\python.exe Scripts\\sons_musiques.py voix                 cherche une voix cachee (demucs)
    D:\\Programmes\\audio-outils\\venv-bruitages\\Scripts\\python.exe Scripts\\sons_musiques.py choisit     garde la meilleure, met au niveau

Aucun morceau ne tourne en boucle seche : il se termine, le jeu laisse un silence, puis le reprend (MobaSon.cpp).
"""
import json
import os
import sys
import time

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
from sons_liste import MUSIQUES

BRUT = r"D:\Programmes\audio-outils\brut-musique"
FINI = os.path.join(os.path.dirname(ICI), "Saved", "Sons")
VOIX = os.path.join(BRUT, "voix.json")
TONS = {"M_accueil": "D minor", "M_choix": "E minor", "M_bois": "A minor", "M_val": "G major", "M_pont": "B minor", "M_cratere": "F minor", "M_ile": "C minor",
        "M_ile_fin": "C minor", "M_terres_jour": "F major", "M_terres_nuit": "D minor", "M_grotte": "E minor", "M_lice": "A minor", "M_marche": "D major",
        "M_nuee": "D minor", "M_maitre": "C minor", "M_victoire": "D major", "M_defaite": "D minor"}


def plan(nom, duree):
    if duree < 60:
        return "[Opening - full theme]\n\n[Ending - final chord, fade out]"
    return "[Intro - sparse, quiet]\n\n[Theme - main melody]\n\n[Development - layers added]\n\n[Bridge - calmer]\n\n[Theme - full]\n\n[Outro - fade out]"


def compose(noms):
    A = r"D:\Programmes\ACE-Step"
    os.chdir(A)
    sys.path.insert(0, A)
    os.environ.setdefault("HF_HUB_OFFLINE", "1")
    import shutil
    from acestep.handler import AceStepHandler
    from acestep.inference import GenerationConfig, GenerationParams, generate_music
    from acestep.llm_inference import LLMHandler
    os.makedirs(BRUT, exist_ok=True)
    d = AceStepHandler()
    print(d.initialize_service(project_root=A, config_path="acestep-v15-xl-turbo", device="cuda", offload_to_cpu=True, offload_dit_to_cpu=True), flush=True)
    m = LLMHandler()
    m.initialize(checkpoint_dir=os.path.join(A, "checkpoints"), lm_model_path="acestep-5Hz-lm-1.7B", backend="pt", device="cuda", offload_to_cpu=True)
    deja = {n: max([int(x.split("~")[1][0]) for x in os.listdir(BRUT) if x.startswith(n + "~") and x.endswith(".wav")] or [0]) for n in MUSIQUES}
    for prise in range(1, 10):
        for nom, (duree, _, bpm, style) in MUSIQUES.items():
            f = os.path.join(BRUT, "%s~%d.wav" % (nom, prise))
            if (noms and nom not in noms) or os.path.exists(f) or prise > (deja[nom] + 2 if noms else 2):
                continue
            t = time.time()
            p = GenerationParams(task_type="text2music", caption=style + ". No vocals, no choir, no singing.", lyrics="[Instrumental]" if prise % 2 else plan(nom, duree), instrumental=prise % 2 == 1,
                                 vocal_language="unknown", timesignature="4", bpm=bpm, keyscale=TONS[nom], duration=float(duree), inference_steps=8, guidance_scale=7.0, shift=3.0, seed=100 * prise + len(nom),
                                 thinking=True, use_cot_metas=False, use_cot_caption=False, use_cot_language=False)
            r = generate_music(d, m, p, GenerationConfig(batch_size=1, use_random_seed=False, seeds=[100 * prise + len(nom)], audio_format="wav"), save_dir=BRUT)
            if not r.success:
                print("ECHEC", nom, r.error, flush=True)
                continue
            shutil.move(r.audios[0]["path"], f)
            print("PRISE %s %.0f s" % (os.path.basename(f), time.time() - t), flush=True)
    print("FINI compose", flush=True)


def voix():
    os.environ.setdefault("TORCH_HOME", r"D:\Programmes\hf-cache\torch")
    import librosa
    import numpy as np
    import soundfile as sf
    import torch
    from demucs.apply import apply_model
    from demucs.pretrained import get_model
    m = get_model("htdemucs").eval().to("cuda")
    n = json.load(open(VOIX)) if os.path.exists(VOIX) else {}
    for f in sorted(x for x in os.listdir(BRUT) if x.endswith(".wav") and "~" in x and x not in n):
        a, hz = sf.read(os.path.join(BRUT, f), dtype="float32")
        x = torch.from_numpy(librosa.resample(a.T, orig_sr=hz, target_sr=44100))[None].to("cuda")
        with torch.no_grad():
            s = apply_model(m, x, device="cuda", split=True, overlap=0.1)[0].cpu().numpy()
        v = s[m.sources.index("vocals")].mean(0)
        t = x[0].cpu().numpy().mean(0)
        db = lambda y: 20 * np.log10(np.array([np.sqrt((q ** 2).mean() + 1e-12) for q in np.array_split(y, 900)]))
        dv, dt = db(v), db(t)
        n[f] = round(float(((dv > -32) & (dv > dt - 9)).mean() * len(t) / 44100), 1)      # secondes ou une voix se devine
        print(f, "voix possible %.1f s" % n[f], flush=True)
        json.dump(n, open(VOIX, "w"), indent=0)


def choisit():
    import numpy as np
    import soundfile as sf
    from scipy.signal import resample_poly
    from sons_bruits import HZ, pese
    from sons_oreille import Oreille
    o = Oreille("cpu")
    n = json.load(open(VOIX))
    os.makedirs(FINI, exist_ok=True)
    for nom, (duree, _, _, style) in MUSIQUES.items():
        C = []
        for f in sorted(x for x in n if x.startswith(nom + "~")):
            a, hz = sf.read(os.path.join(BRUT, f), dtype="float32")
            m = resample_poly(a.mean(1), HZ, hz) if hz != HZ else a.mean(1)
            k = [m[int(len(m) * q):int(len(m) * q) + 10 * HZ] for q in ((0.05, 0.3, 0.6) if duree > 60 else (0.0,))]
            s = float(np.mean(o.note(k, [style.split("recording, ")[1]] * len(k))))
            C.append((s - 0.03 * max(0.0, n[f] - 1.0), s, f, a, hz))
        if not C:
            continue
        note, s, f, a, hz = max(C, key=lambda c: c[0])
        e = np.sqrt((a.mean(1)[:len(a) // 480 * 480].reshape(-1, 480) ** 2).mean(1))
        on = np.nonzero(e > 10 ** (-50 / 20))[0]
        a = a[on[0] * 480:(on[-1] + 1) * 480].astype(np.float64)
        q = int((6 if duree > 60 else 1.5) * hz)
        a[-q:] *= np.cos(np.linspace(0, np.pi / 2, q))[:, None]
        a[:480] *= np.linspace(0, 1, 480)[:, None]
        g = 10 ** ((-20 - 10 * np.log10(np.mean(pese(a[:, 0]) ** 2) + np.mean(pese(a[:, 1]) ** 2) + 1e-12)) / 20)
        a = np.tanh(a * g / 0.95) * 0.95
        sf.write(os.path.join(FINI, nom + ".wav"), a, hz, subtype="PCM_16")
        print("%-14s %s ressemblance %.2f, voix possible %.1f s, %.0f s de musique" % (nom, f, s, n[f], len(a) / hz), flush=True)


if __name__ == "__main__":
    {"compose": lambda: compose(sys.argv[2:]), "voix": voix, "choisit": choisit}[sys.argv[1]]()
