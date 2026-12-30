"""Ecoute a notre place : CLAP dit si un son ressemble a sa description, et on mesure niveau, silence, saturation.

Bibliotheque pour sons_bruits.py. Seul : python sons_oreille.py planche.png a.wav b.wav ... (spectres cote a cote).
"""
import os
import sys

os.environ.setdefault("HF_HOME", r"D:\Programmes\hf-cache")
os.environ.setdefault("HF_HUB_OFFLINE", "1")
import numpy as np
import torch

HZ = 48000


class Oreille:
    def __init__(self, ou="cuda"):
        from transformers import ClapModel, ClapProcessor
        n = "laion/larger_clap_general"
        self.ou = ou
        self.m = ClapModel.from_pretrained(n, torch_dtype=torch.float32).to(ou).eval()
        self.t = ClapProcessor.from_pretrained(n)
        self.mots = {}

    @staticmethod
    def _v(x):
        x = x if torch.is_tensor(x) else x.pooler_output
        return torch.nn.functional.normalize(x.float(), dim=-1)

    @torch.no_grad()
    def dit(self, textes):
        r = [x for x in dict.fromkeys(textes) if x not in self.mots]
        for i in range(0, len(r), 64):
            e = self.t(text=r[i:i + 64], return_tensors="pt", padding=True, truncation=True, max_length=77).to(self.ou)
            for a, b in zip(r[i:i + 64], self._v(self.m.get_text_features(**e))):
                self.mots[a] = b
        return torch.stack([self.mots[x] for x in textes])

    @torch.no_grad()
    def entend(self, sons):
        o = []
        for i in range(0, len(sons), 16):
            e = self.t(audios=[np.asarray(s, dtype=np.float32) for s in sons[i:i + 16]], sampling_rate=HZ, return_tensors="pt").to(self.ou)
            o.append(self._v(self.m.get_audio_features(**e)))
        return torch.cat(o)

    def note(self, sons, textes):
        """Ressemblance de chaque son avec son propre texte (0,2 : passable ; 0,35 et plus : net)."""
        return (self.entend(sons) * self.dit(textes)).sum(-1).cpu().numpy()


def planche(ou, fichiers, colonnes=4):
    import soundfile as sf
    from PIL import Image, ImageDraw
    from scipy.signal import stft
    L, H = 380, 150
    P = Image.new("RGB", (L * colonnes, (H + 18) * ((len(fichiers) - 1) // colonnes + 1)), (18, 18, 22))
    d = ImageDraw.Draw(P)
    for i, f in enumerate(fichiers):
        a, hz = sf.read(f, dtype="float32")
        a = a.mean(1) if a.ndim > 1 else a
        z = 20 * np.log10(np.abs(stft(a, hz, nperseg=1024, noverlap=768)[2]) + 1e-6)
        r = np.geomspace(2, z.shape[0] - 1, H).astype(int)[::-1]
        x = np.clip((z[r] + 95) / 75, 0, 1)
        im = np.stack([x, x ** 2, 0.4 * x + 0.3 * x * (1 - x)], 2)
        X, Y = (i % colonnes) * L, (i // colonnes) * (H + 18)
        P.paste(Image.fromarray((im * 255).astype(np.uint8)).resize((L - 6, H)), (X, Y + 16))
        d.text((X + 3, Y + 2), "%s  %.1fs  %.0f dB" % (os.path.basename(f)[:-4], len(a) / hz, 20 * np.log10(np.abs(a).max() + 1e-9)), fill=(255, 255, 255))
    P.save(ou)


if __name__ == "__main__":
    planche(sys.argv[1], sys.argv[2:])
