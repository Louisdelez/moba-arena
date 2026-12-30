"""Fabrique les voix de sons_voix.py (Qwen3-TTS, licence Apache 2.0), sur cette machine. Reprend ou il s'etait arrete.

    D:\\Programmes\\audio-outils\\venv-voix\\Scripts\\python.exe -u Scripts\\sons_paroles.py             tout ce qui manque
    ... sons_paroles.py 6 58            seulement ces champions          ... sons_paroles.py 100     l'annonceur
    ... sons_paroles.py --refait 6      recommence, avec une autre graine
    ... sons_paroles.py --rattrape      redit vingt-quatre fois chaque phrase encore mal comprise, garde la meilleure
    ... sons_paroles.py --finit         refait seulement les effets et le niveau

1. Le premier modele invente la voix d'apres sa description, et joue chaque replique avec son emotion.
2. Le second reprend cette voix pour les repliques ou la premiere s'est eloignee ; Whisper relit chaque phrase, et une phrase
   mal dite est refaite. Les prises vont dans BRUT (hors du projet), les voix finies dans Saved\\Sons\\fr et en.
"""
import gc
import json
import os
import re
import sys
import time
import unicodedata

os.environ.setdefault("HF_HOME", r"D:\Programmes\hf-cache")
os.environ.setdefault("HF_HUB_OFFLINE", "1")
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import numpy as np
import soundfile as sf
from scipy.signal import butter, fftconvolve, lfilter, resample_poly, sosfiltfilt

from sons_voix import ANNONCEUR, MOMENTS, VOIX

BRUT = r"D:\Programmes\audio-outils\brut-voix"
FINI = os.path.join(os.path.dirname(ICI), "Saved", "Sons")
NOTES = os.path.join(BRUT, "notes.json")
LANGUES = [("fr", "French", 0), ("en", "English", 1)]
AN = 100          # le numero de l'annonceur
JEU = ". Expressive video game character voice acting, close microphone, no background noise"
TON = {"attaque": ", shouting with effort in the heat of battle", "ultime": ", shouting at full power, triumphant",
       "victime": ", satisfied and dry", "mort": ", dying, weak, out of breath, voice fading"}
HZ = 24000

# Ce qui n'est pas tout a fait humain passe par un petit traitement.
FX = {3: "geant", 26: "geant", 69: "geant", 75: "geant", 9: "abime", 12: "noye", 16: "metal", 24: "caveau", 49: "caveau",
      52: "masque", 58: "caveau", 71: "casque", 74: "armure", 79: "lent", 87: "caveau", AN: "salle"}


def lignes(h, l):
    """[(moment, texte)] du champion h dans la langue l (0 francais, 1 anglais)."""
    if h == AN:
        return [(k, v[l]) for k, v in ANNONCEUR[1].items()]
    return [(m, r[l]) for m, r in zip(MOMENTS, VOIX[h][1]) if r[l]]


def nom(h, m):
    return "N_" + m if h == AN else "V%d_%s" % (h, m)


def modele(quoi):
    import torch
    from huggingface_hub import snapshot_download
    from qwen_tts import Qwen3TTSModel
    return Qwen3TTSModel.from_pretrained(snapshot_download("Qwen/Qwen3-TTS-12Hz-1.7B-" + quoi), device_map="cuda:0", dtype=torch.bfloat16, attn_implementation="sdpa")


def range_(f, a):
    sf.write(os.path.join(BRUT, f), np.asarray(a, dtype=np.float32), HZ)


# --- traitements -----------------------------------------------------------------------------------------------------
def _piece(a, duree, part, clair=5000):
    g = np.random.default_rng(3)
    t = np.arange(int(duree * HZ)) / HZ
    r = g.standard_normal(len(t)) * np.exp(-t * 6.9 / duree)
    r = lfilter(*butter(1, min(clair, 11000) / (HZ / 2)), r)
    r /= np.sqrt((r ** 2).sum())
    a = np.concatenate([a, np.zeros(int(duree * 0.7 * HZ))])
    return a + part * fftconvolve(a, r)[:len(a)]


def _peigne(a, ms, g):
    n = int(ms * HZ / 1000)
    d = np.zeros(n + 1)
    d[0], d[n] = 1, -g
    return lfilter([1 - g * 0.5], d, a)


def traite(a, fx):
    if fx in ("geant", "lent"):
        h, b = (113, 100) if fx == "geant" else (106, 100)
        a = resample_poly(a, h, b)
        return _piece(a, 0.5, 0.16, 2500) if fx == "geant" else a
    if fx == "abime":
        import librosa
        b = librosa.effects.pitch_shift(a.astype(np.float32), sr=HZ, n_steps=-6)
        c = librosa.effects.pitch_shift(a.astype(np.float32), sr=HZ, n_steps=3)
        return _piece(a * 0.6 + b * 0.75 + np.concatenate([np.zeros(500), c])[:len(a)] * 0.22, 1.1, 0.30, 3000)
    if fx == "noye":
        t = np.arange(len(a))
        v = np.interp(t - (6 + 3 * np.sin(t / HZ * 2 * np.pi * 1.1)) * HZ / 1000, t, a)
        return _piece(lfilter(*butter(2, 3400 / (HZ / 2)), a * 0.7 + v * 0.6), 0.9, 0.22, 2200)
    if fx == "metal":
        return _peigne(a, 3.1, 0.45) * 0.6 + _peigne(a, 7.3, 0.35) * 0.5
    if fx == "masque":
        return lfilter(*butter(2, 4200 / (HZ / 2)), _peigne(a, 2.2, 0.38)) + a * 0.15
    if fx == "casque":
        b = sosfiltfilt(butter(2, [260, 3200], "band", fs=HZ, output="sos"), a)
        return _piece(_peigne(b, 5.4, 0.42), 0.35, 0.22, 2600)
    if fx == "armure":
        return _piece(_peigne(a, 8.6, 0.5) * 0.8 + a * 0.3, 0.7, 0.25, 4200)
    if fx == "caveau":
        return _piece(a, 1.3, 0.24, 3500)
    if fx == "salle":
        return _piece(a, 1.0, 0.13, 6000)
    return a


def habille(a, fx, but=-17.0):
    from sons_bruits import force
    a = sosfiltfilt(butter(2, 70, "high", fs=HZ, output="sos"), np.asarray(a, dtype=np.float64))
    n = 240
    e = 20 * np.log10(np.sqrt((a[:len(a) // n * n].reshape(-1, n) ** 2).mean(1)) + 1e-7)
    on = np.nonzero(e > e.max() - 38)[0]
    a = a[max(0, (int(on[0]) - 2) * n):min(len(a), (int(on[-1]) + 10) * n)].copy()
    a[:120] *= np.linspace(0, 1, 120)
    q = min(1200, len(a) // 4)
    a[-q:] *= np.linspace(1, 0, q)
    a = traite(a, fx)
    a = a * 10 ** ((but - force(resample_poly(a, 2, 1), 0.4)) / 20)
    a = np.where(np.abs(a) < 0.6, a, np.sign(a) * (0.6 + 0.29 * np.tanh((np.abs(a) - 0.6) / 0.29)))
    return a.astype(np.float32)


# --- relecture -------------------------------------------------------------------------------------------------------
def plat(t):
    t = unicodedata.normalize("NFD", t.lower())
    return re.sub(r"[^a-z0-9]+", " ", "".join(c for c in t if unicodedata.category(c) != "Mn")).strip()


# Whisper ecrit les nombres en chiffres : ce n'est pas une faute.
NOMBRES = {"fr": {"101": "cent un", "33": "trente-trois", "32": "trente-deux", "60 000": "soixante mille", "99": "quatre-vingt-dix-neuf", "20": "vingt", "15": "quinze", "11": "onze", "8": "huit", "5": "cinq", "1er": "premier", "1": "un"},
           "en": {"101": "one hundred and one", "33": "thirty-three", "32": "thirty-two", "60,000": "sixty thousand", "99": "ninety-nine", "20": "twenty", "15": "fifteen", "11": "eleven", "8": "eight", "5": "five", "1": "one"}}


def lettres(t, code):
    for k, v in NOMBRES[code].items():
        t = re.sub(r"(?<!\d)%s(?!\d)" % re.escape(k), v, t)
    return t


def ecart(a, b):
    """Part de lettres fausses entre ce qui est ecrit et ce qui est entendu."""
    a, b = plat(a).replace(" ", ""), plat(b).replace(" ", "")
    p = list(range(len(b) + 1))
    for i, x in enumerate(a):
        q = [i + 1]
        for j, y in enumerate(b):
            q.append(min(p[j + 1] + 1, q[j] + 1, p[j] + (x != y)))
        p = q
    return p[-1] / max(1, len(a))


class Lecteur:
    def __init__(self):
        import torch
        from huggingface_hub import snapshot_download
        from transformers import WhisperForConditionalGeneration, WhisperProcessor
        d = snapshot_download("openai/whisper-large-v3-turbo", allow_patterns=["*.json", "*.txt", "model.safetensors"])
        self.p = WhisperProcessor.from_pretrained(d)
        self.m = WhisperForConditionalGeneration.from_pretrained(d, dtype=torch.float16).to("cuda").eval()

    def lit(self, sons, langue):
        import torch
        x = self.p([resample_poly(np.asarray(s, dtype=np.float32), 2, 3) for s in sons], sampling_rate=16000, return_tensors="pt").input_features.to("cuda", torch.float16)
        with torch.no_grad():
            y = self.m.generate(x, language=langue, task="transcribe", max_new_tokens=60)
        return self.p.batch_decode(y, skip_special_tokens=True)


def duree_ok(a, t):
    """Une phrase dite a une vitesse humaine : ni avalee, ni suivie d'un delire."""
    s = len(a) / HZ
    return 0.25 < s < 1.6 + len(t) * 0.16


# --- les deux passes -------------------------------------------------------------------------------------------------
def passe1(Q, graine):
    import torch
    m = modele("VoiceDesign")
    t0 = time.time()
    for i, (h, code, langue, l) in enumerate(Q):
        L = lignes(h, l)
        v = (ANNONCEUR if h == AN else VOIX[h])[0]
        D = dict(L)
        ref = " ".join(D[k] for k in (["bois", "tour", "manche_ok", "sbires"] if h == AN else ["choix", "debut", "marche2"]) if k in D) or " ".join(D.values())
        if h == AN:
            L = []
        for e in range(4):
            torch.manual_seed(h * 10 + l + 1000 * (graine + e))
            a, hz = m.generate_voice_design([ref] + [t for _, t in L], [v + JEU] + [v + JEU + TON.get(k, "") for k, _ in L], [langue] * (len(L) + 1), max_new_tokens=420)
            if duree_ok(a[0], ref) and len(a[0]) / hz > 1.2:
                break
        assert hz == HZ
        range_("%d_%s_ref.wav" % (h, code), a[0])
        json.dump(ref, open(os.path.join(BRUT, "%d_%s_ref.json" % (h, code)), "w", encoding="utf-8"), ensure_ascii=False)
        for (k, _), x in zip(L, a[1:]):
            range_("%d_%s_%s_a.wav" % (h, code, k), x)
        if i % 10 == 9:
            print("passe 1 : %d / %d, reste %.0f min" % (i + 1, len(Q), (time.time() - t0) / (i + 1) * (len(Q) - i - 1) / 60), flush=True)
    del m
    gc.collect()
    torch.cuda.empty_cache()


def passe2(Q, graine, notes):
    import torch
    m, w = modele("Base"), Lecteur()
    t0 = time.time()

    def empreinte(a):
        return torch.nn.functional.normalize(m.create_voice_clone_prompt((np.asarray(a, dtype=np.float32), HZ), x_vector_only_mode=True)[0].ref_spk_embedding.float().flatten(), dim=0)

    for i, (h, code, langue, l) in enumerate(Q):
        L = lignes(h, l)
        ref = sf.read(os.path.join(BRUT, "%d_%s_ref.wav" % (h, code)), dtype="float32")[0]
        dit = json.load(open(os.path.join(BRUT, "%d_%s_ref.json" % (h, code)), encoding="utf-8"))
        p, moi = m.create_voice_clone_prompt((ref, HZ), dit), empreinte(ref)
        garde = {}

        def juge(k, t, a, entendu, prime):
            f = ecart(t, lettres(entendu, code))
            s = float(empreinte(a) @ moi) if len(a) > 0.3 * HZ else 0.9
            n = min(f, 1.2) + max(0.0, 0.955 - s) * 9 - prime + (0 if duree_ok(a, t) else 2)
            if k not in garde or n < garde[k][0]:
                garde[k] = (n, a, f, s, entendu)

        A = [(k, t, os.path.join(BRUT, "%d_%s_%s_a.wav" % (h, code, k))) for k, t in L]
        A = [(k, t, sf.read(f, dtype="float32")[0]) for k, t, f in A if os.path.exists(f)]
        if A:
            for (k, t, a), e in zip(A, w.lit([a for _, _, a in A], langue.lower())):
                juge(k, t, a, e, 0.25 if k in TON else 0.10)      # jouee avec son emotion : a qualite egale, c'est elle
        for tour in range(4):
            R = [(k, t) for k, t in L if k not in garde or garde[k][0] > 0.22]
            if not R:
                break
            for j in range(0, len(R), 12):
                torch.manual_seed(h * 10 + l + 1000 * (graine + tour))
                a, _ = m.generate_voice_clone([t for _, t in R[j:j + 12]], [langue] * len(R[j:j + 12]), voice_clone_prompt=p * len(R[j:j + 12]), max_new_tokens=160)
                for (k, t), x, e in zip(R[j:j + 12], a, w.lit(a, langue.lower())):
                    juge(k, t, x, e, 0)
        for k, t in L:
            n, a, f, s, e = garde[k]
            range_("%d_%s_%s_ok.wav" % (h, code, k), a)
            sf.write(os.path.join(FINI, code, nom(h, k) + ".wav"), habille(a, FX.get(h)), HZ, subtype="PCM_16")
            notes["%s/%s" % (code, nom(h, k))] = [round(n, 2), round(f, 2), round(s, 3), e.strip()]
        json.dump(notes, open(NOTES, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
        if i % 10 == 9:
            print("passe 2 : %d / %d, reste %.0f min" % (i + 1, len(Q), (time.time() - t0) / (i + 1) * (len(Q) - i - 1) / 60), flush=True)


def rattrape(qui, notes, fautes=0.22, voix=0.915):
    """Les phrases que Whisper comprend encore de travers, ou dont la voix s'est eloignee : deux series de douze, la meilleure reste."""
    import torch
    R = [(h, code, langue, l, k, t) for h in qui for code, langue, l in LANGUES for k, t in lignes(h, l)]
    R = [r + (notes["%s/%s" % (r[1], nom(r[0], r[4]))],) for r in R]
    R = [r for r in R if ecart(r[5], lettres(r[6][3], r[1])) > fautes or r[6][2] < voix]
    print("%d phrases a rattraper" % len(R), flush=True)
    if not R:
        return
    m, w = modele("Base"), Lecteur()

    def empreinte(a):
        return torch.nn.functional.normalize(m.create_voice_clone_prompt((np.asarray(a, dtype=np.float32), HZ), x_vector_only_mode=True)[0].ref_spk_embedding.float().flatten(), dim=0)

    for h, code, langue, l, k, t, vieux in R:
        ref = sf.read(os.path.join(BRUT, "%d_%s_ref.wav" % (h, code)), dtype="float32")[0]
        dit = json.load(open(os.path.join(BRUT, "%d_%s_ref.json" % (h, code)), encoding="utf-8"))
        p, moi = m.create_voice_clone_prompt((ref, HZ), dit), empreinte(ref)
        note = lambda f, s: min(f, 1.2) + max(0.0, 0.955 - s) * 9
        mieux = (note(ecart(t, lettres(vieux[3], code)), vieux[2]), None)
        for tour in range(2):
            torch.manual_seed(7000 + h * 10 + l + 1000 * tour)
            A, _ = m.generate_voice_clone([t] * 12, [langue] * 12, voice_clone_prompt=p * 12, max_new_tokens=160)
            for a, e in zip(A, w.lit(A, langue.lower())):
                if duree_ok(a, t):
                    f, s = ecart(t, lettres(e, code)), float(empreinte(a) @ moi) if len(a) > 0.3 * HZ else 0.9
                    if note(f, s) < mieux[0] - 0.02:
                        mieux = (note(f, s), a, f, s, e)
        q = "%s/%s" % (code, nom(h, k))
        if mieux[1] is not None:
            range_("%d_%s_%s_ok.wav" % (h, code, k), mieux[1])
            sf.write(os.path.join(FINI, code, nom(h, k) + ".wav"), habille(mieux[1], FX.get(h)), HZ, subtype="PCM_16")
            notes[q] = [round(mieux[0], 2), round(mieux[2], 2), round(mieux[3], 3), mieux[4].strip()]
            json.dump(notes, open(NOTES, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
        print("%-18s %s -> %s : %s || %s" % (q, vieux[:3], notes[q][:3] if mieux[1] is not None else "rien de mieux", t, notes[q][3]), flush=True)


def main():
    qui = [int(x) for x in sys.argv[1:] if x.isdigit()] or sorted(VOIX) + [AN]
    refait = "--refait" in sys.argv
    for d in (BRUT, os.path.join(FINI, "fr"), os.path.join(FINI, "en")):
        os.makedirs(d, exist_ok=True)
    notes = json.load(open(NOTES, encoding="utf-8")) if os.path.exists(NOTES) else {}
    if "--rattrape" in sys.argv:
        return rattrape(qui, notes)
    if "--finit" in sys.argv:
        for h in qui:
            for code, _, l in LANGUES:
                for k, _ in lignes(h, l):
                    f = os.path.join(BRUT, "%d_%s_%s_ok.wav" % (h, code, k))
                    if os.path.exists(f):
                        sf.write(os.path.join(FINI, code, nom(h, k) + ".wav"), habille(sf.read(f)[0], FX.get(h)), HZ, subtype="PCM_16")
        return
    g = 1 + int(time.time()) % 50 if refait else 0
    Q = [(h,) + x for h in qui for x in LANGUES]
    Q1 = [q for q in Q if refait or not os.path.exists(os.path.join(BRUT, "%d_%s_ref.json" % q[:2]))]
    print("%d voix a inventer" % len(Q1), flush=True)
    if Q1:
        passe1(Q1, g)
    Q2 = [q for q in Q if refait or any("%s/%s" % (q[1], nom(q[0], k)) not in notes for k, _ in lignes(q[0], q[3]))]
    print("%d series a finir" % len(Q2), flush=True)
    if Q2:
        passe2(Q2, g, notes)
    print("FINI : %d voix" % len(notes), flush=True)


if __name__ == "__main__":
    main()
