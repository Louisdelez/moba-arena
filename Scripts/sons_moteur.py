"""Moteur de bruitages : MOSS-SoundEffect v2.0 (licence Apache 2.0), charge en deux temps pour tenir dans 12 Go.

Les textes passent d'abord tous dans l'encodeur, qui est ensuite retire de la carte ; les sons se font apres, par lots.
Se lance avec D:\\Programmes\\audio-outils\\venv-bruitages. Jamais en meme temps qu'Unreal ou ACE-Step.
"""
import gc
import hashlib
import os
import time

os.environ.setdefault("HF_HOME", r"D:\Programmes\hf-cache")
os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("TORCHDYNAMO_DISABLE", "1")

import numpy as np
import torch
from moss_soundeffect_v2 import MossSoundEffectPipeline

HZ = 48000
MODELE = "OpenMOSS-Team/MOSS-SoundEffect-v2.0"


def _vide():
    gc.collect()
    torch.cuda.empty_cache()


class Moteur:
    def __init__(self, textes, garde=None):
        """textes : toutes les phrases a venir, duree comprise (voir phrase()). garde : dossier ou garder leurs vecteurs."""
        t = time.time()
        self.p = MossSoundEffectPipeline.from_pretrained(MODELE, torch_dtype=torch.bfloat16, device="cpu").engine
        self.sens = {}
        self._lit(list(dict.fromkeys(list(textes) + [""])), garde)
        self.p.text_encoder = None
        self.p.prompter = None
        _vide()
        # Le modele place ses reperes de temps en nombres complexes : ils ne doivent pas etre ramenes a 16 bits.
        for q in self.p.dit.parameters():
            q.data = q.data.to(torch.bfloat16)
        self.p.dit.to("cuda").eval()
        self.p.vae.to("cuda").eval()
        self.p.device = "cuda"
        print("moteur pret en %.0f s, %.1f Go sur la carte" % (time.time() - t, torch.cuda.memory_allocated() / 1e9), flush=True)

    @staticmethod
    def phrase(texte, duree):
        return "%s duration: %.1fs" % (texte.strip(), duree)

    @torch.no_grad()
    def _lit(self, textes, garde):
        reste = []
        for x in textes:
            f = garde and os.path.join(garde, hashlib.md5(x.encode()).hexdigest() + ".pt")
            if f and os.path.exists(f):
                self.sens[x] = torch.load(f)
            else:
                reste.append((x, f))
        if not reste:
            return
        if garde:
            os.makedirs(garde, exist_ok=True)
        self.p.text_encoder.to("cuda")
        for x, f in reste:
            with torch.autocast("cuda", dtype=torch.bfloat16):
                v = self.p.prompter.encode_prompt(x, positive=True, device="cuda")
            self.sens[x] = v.to("cpu", torch.bfloat16)
            if f:
                torch.save(self.sens[x], f)
        self.p.text_encoder.to("cpu")
        _vide()

    @torch.no_grad()
    def fait(self, lot, secondes=None, pas=20, cfg=4.0, decale=5.0, guide=0.75, ordre=2):
        """lot : [(phrase, graine)]. Rend un tableau (n, echantillons).

        Le modele n'a appris que des toiles de 30 secondes : plus court, il ne rend que du bruit. On calcule donc toujours
        la toile entiere, et on coupe a la sortie. Le pas du second ordre (ordre=2) vaut deux fois plus d'etapes simples ;
        guide : part du trajet ou le texte tire le son ; la fin n'en a plus besoin.
        """
        p, n = self.p, len(lot)
        long = 30 * HZ // p.num_samples_division_factor
        p.scheduler.set_timesteps(pas, denoising_strength=1.0, shift=decale)
        s = [float(v) for v in p.scheduler.sigmas] + [0.0]
        x = torch.cat([torch.randn((1, p.audio_latent_dim, long), generator=torch.Generator("cpu").manual_seed(g)) for _, g in lot]).to("cuda")
        sens = torch.cat([self.sens[t] for t, _ in lot] + [self.sens[""]] * n).to("cuda")
        avant, da = None, 0.0
        with torch.autocast("cuda", dtype=torch.bfloat16):
            for i, t in enumerate(p.scheduler.timesteps):
                t, z = t.unsqueeze(0).to("cuda"), x.to(torch.bfloat16)
                if i < round(pas * guide):
                    v = p.model_fn(dit=p.dit, latents=torch.cat([z, z]), context=sens, timestep=t).float()
                    v = v[n:] + cfg * (v[:n] - v[n:])
                else:
                    v = p.model_fn(dit=p.dit, latents=z, context=sens[:n], timestep=t).float()
                d = s[i + 1] - s[i]
                x = x + d * (v if avant is None or ordre < 2 or i == round(pas * guide) else v + d / (2 * da) * (v - avant))
                avant, da = v, d
        r = []
        for k in range(n):
            # Un peu plus que demande : le decodeur a besoin de la suite pour finir proprement.
            y = x[k:k + 1] if secondes is None else x[k:k + 1, :, :int((secondes + 0.5) * HZ) // p.num_samples_division_factor]
            with torch.autocast("cuda", dtype=torch.float32):
                r.append(p.vae.decode(y.float())[0, 0].float().cpu().numpy())
        return [q if secondes is None else q[:int(secondes * HZ)] for q in r]