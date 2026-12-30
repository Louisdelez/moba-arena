# Peint le ciel de nuit de la bande-annonce : une composition dessinee ici (nuages, lune, arbres), repeinte par SDXL (modele libre, en local), puis les fils de la Tisseuse traces par-dessus.
#   $env:HF_HOME='D:\Programmes\hf-cache'; D:\Programmes\video-outils\.venv\Scripts\python.exe ciel_peint.py D:\Film\ciel_essais 1,2,3
import glob
import os
import sys

import cv2
import numpy as np
from PIL import Image

os.environ.setdefault('HF_HUB_OFFLINE', '1')
L, H = 1536, 1024
SORTIE = sys.argv[1]
GRAINES = [int(x) for x in sys.argv[2].split(',')]
FORCE = float(sys.argv[3]) if len(sys.argv) > 3 else 0.62
os.makedirs(SORTIE, exist_ok=True)
MIROIR = 200     # marge calme de chaque cote
HORIZON = 0.85   # hauteur de l'horizon dans l'image


def bruit(r, oct=6, ex=3):
    n = np.zeros((H, L), np.float32)
    a = 1.0
    for o in range(oct):
        g = r.random((4 + (4 << o), ex + (ex << o)), dtype=np.float32)
        n += a * cv2.resize(g, (L, H), interpolation=cv2.INTER_CUBIC)
        a *= 0.55
    return (n - n.min()) / (n.max() - n.min())


def base(r):
    y, x = np.mgrid[0:H, 0:L].astype(np.float32)
    v = y / H
    haut, milieu, bas = np.array([10, 12, 30.]), np.array([24, 40, 74.]), np.array([52, 96, 112.])
    t = np.clip(v / HORIZON, 0, 1)[..., None]
    im = np.where(t < 0.6, haut + (milieu - haut) * (t / 0.6), milieu + (bas - milieu) * ((t - 0.6) / 0.4) ** 1.5)
    n = bruit(r)
    n2 = bruit(r, 5, 2)
    nu = np.clip((n - 0.44) * 4.2, 0, 1)[..., None]
    violet = np.array([58, 40, 92.])
    im = im * (1 - 0.7 * nu) + (violet * (0.35 + 1.0 * n2[..., None])) * 0.7 * nu
    bord = np.clip(np.gradient(n, axis=0) * 420, 0, 1)[..., None] * nu * np.exp(-np.hypot(x - L * 0.42, y - H * 0.33) / 520)[..., None]
    im = im + bord * np.array([110, 126, 150.])
    mx, my = L * 0.42, H * 0.33
    d = np.hypot(x - mx, y - my)
    im += np.exp(-d / 170)[..., None] * np.array([92, 112, 128.]) * (1 - 0.55 * nu)
    im += (d < 34)[..., None] * np.array([110, 108, 96.]) * (1 - 0.5 * nu)
    im = np.clip(im, 0, 255).astype(np.uint8).copy()
    # lisiere : arbres geants tordus, en trois plans de plus en plus sombres
    for plan, (c, e, ht) in enumerate((((42, 78, 94), 26, 0.30), ((26, 50, 66), 18, 0.24), ((12, 24, 36), 13, 0.17))):
        for k in range(e):
            px = r.uniform(-60, L + 60)
            h = H * ht * r.uniform(0.45, 1.0) * (0.8 if abs(px - mx) < 220 else 1)
            p = np.array([px, H * HORIZON + 30])
            a = -np.pi / 2 + r.uniform(-0.2, 0.2)
            w = h * 0.075
            pile = [(p, a, w, h * 0.5, 0)]
            while pile:
                q, an, wi, lo, ni = pile.pop()
                pas = 9
                cour = r.uniform(-0.06, 0.06)
                for s in range(int(lo / pas)):
                    q2 = q + pas * np.array([np.cos(an), np.sin(an)])
                    cv2.line(im, tuple(int(z) for z in q), tuple(int(z) for z in q2), c, max(1, int(wi)), cv2.LINE_AA)
                    q, an, wi = q2, an + cour + r.uniform(-0.07, 0.07), wi * 0.975
                if ni < 4:
                    for _ in range(3 if ni else 4):
                        pile.append((q, an + r.uniform(-1.1, 1.1), wi * 0.72, lo * r.uniform(0.5, 0.75), ni + 1))
        # brume entre les plans
        g = np.exp(-((v - HORIZON) / (0.055 + 0.02 * plan)) ** 2)[..., None] * (0.55 - 0.1 * plan)
        im = (im * (1 - g) + np.array([58, 104, 118.]) * g).astype(np.uint8).copy()
    f = (np.clip((v - HORIZON) / 0.1, 0, 1) ** 0.8)[..., None]
    im = (im * (1 - f) + np.array([14, 26, 34.]) * f).astype(np.uint8)
    return cv2.GaussianBlur(im, (0, 0), 1.6)


def fils(im, r):
    """Cinq cables d'argent, tendus dans les nuages, plus clairs pres de la lune."""
    S = 2
    c = np.zeros((H * S, L * S), np.float32)
    for x0, y0, x1, y1, f, e in ((-60, 640, 900, 60, 46, 3), (250, 700, 1600, 210, 70, 4), (500, 60, 1420, 690, 40, 3), (-60, 330, 760, 720, 60, 2), (980, 40, 1600, 470, 30, 2), (120, -20, 330, 690, 14, 2)):
        u = np.linspace(0, 1, 240)
        px = x0 + (x1 - x0) * u
        py = y0 + (y1 - y0) * u + 4 * f * u * (1 - u)
        cv2.polylines(c, [np.stack([px * S, py * S], 1).astype(np.int32)], False, 1.0, e, cv2.LINE_AA)
        for k in range(16):       # petits fils qui pendent
            i = r.integers(10, 230)
            lo = r.uniform(12, 60)
            cv2.line(c, (int(px[i] * S), int(py[i] * S)), (int((px[i] + r.uniform(-4, 4)) * S), int((py[i] + lo) * S)), 0.45, 1, cv2.LINE_AA)
    c = cv2.resize(c, (L, H), interpolation=cv2.INTER_AREA)
    y, x = np.mgrid[0:H, 0:L].astype(np.float32)
    d = np.hypot(x - L * 0.42, y - H * 0.33)
    k = 0.30 + 0.70 * np.exp(-d / 330)
    halo = cv2.GaussianBlur(c, (0, 0), 5) * 1.1
    a = ((c * 0.85 + halo * 0.35) * k)[..., None]
    return np.clip(im + a * np.array([150, 186, 214.]), 0, 255)


def main():
    import torch
    from diffusers import AutoencoderKL, StableDiffusionXLImg2ImgPipeline
    vae = AutoencoderKL.from_pretrained('madebyollin/sdxl-vae-fp16-fix', torch_dtype=torch.float16)
    p = StableDiffusionXLImg2ImgPipeline.from_pretrained(glob.glob(os.path.join(os.environ['HF_HOME'], 'hub/models--stabilityai--stable-diffusion-xl-base-1.0/snapshots/*'))[0], vae=vae, torch_dtype=torch.float16, variant='fp16', use_safetensors=True)
    p.enable_model_cpu_offload()
    p.vae.enable_tiling()
    oui = 'digital matte painting, hand-painted fantasy concept art, vast night sky above a cursed ancient forest, pale veiled moon with soft halo, towering dramatic storm clouds in indigo and teal lit from behind by the moon, silver lining on cloud edges, bold visible brush strokes, distant silhouettes of colossal twisted trees in teal mist at the horizon, tiny amber lights, dark, moody, atmospheric perspective, masterpiece'
    non = 'daylight, blue sky, photo, people, characters, animals, buildings, text, watermark, signature, frame, border, blurry, oversaturated, bright, white'
    for g in GRAINES:
        r = np.random.default_rng(g)
        b = base(r)
        Image.fromarray(b).save(os.path.join(SORTIE, 'base_%d.png' % g))
        i = p(prompt=oui, negative_prompt=non, image=Image.fromarray(b), strength=FORCE, num_inference_steps=40, guidance_scale=6.0, generator=torch.Generator('cpu').manual_seed(g)).images[0]
        i.save(os.path.join(SORTIE, 'peint_%d.png' % g))
        Image.fromarray(fils(np.asarray(i).astype(np.float32), r).astype(np.uint8)).save(os.path.join(SORTIE, 'ciel_%d.png' % g))
        print('fait', g, flush=True)


main()
