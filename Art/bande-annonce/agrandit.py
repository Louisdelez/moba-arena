# Agrandit les peintures pour le format 2560 x 1440 (Real-ESRGAN, licence BSD, en local). Sorties : D:\Film\grand, memes noms que les originaux.
import glob
import os

import numpy as np
import torch
from PIL import Image
from spandrel import ModelLoader

P = r'E:\Moba Arena'
S = r'D:\Film\grand'
os.makedirs(S, exist_ok=True)
m = ModelLoader(device='cuda').load_from_file(r'D:\Programmes\video-outils\modeles\RealESRGAN_x4plus.pth').eval().half()


@torch.no_grad()
def x4(im, t=384, b=24):
    x = torch.from_numpy(np.asarray(im.convert('RGB')).copy()).cuda().half().permute(2, 0, 1)[None] / 255
    h, l = x.shape[2:]
    x = torch.nn.functional.pad(x, (b, b, b, b), mode='reflect')
    r = torch.zeros(1, 3, h * 4, l * 4)
    for y in range(0, h, t):
        for z in range(0, l, t):
            th, tl = min(t, h - y), min(t, l - z)
            q = m(x[:, :, y:y + th + 2 * b, z:z + tl + 2 * b])
            r[:, :, y * 4:(y + th) * 4, z * 4:(z + tl) * 4] = q[:, :, b * 4:(b + th) * 4, b * 4:(b + tl) * 4].float().cpu()
    return Image.fromarray((r[0].permute(1, 2, 0).clamp(0, 1).numpy() * 255 + 0.5).astype(np.uint8))


def fait(f, sujet=None):
    """Original entier ; sujet : son detourage, qui garde la meme place."""
    i = Image.open(f)
    g = x4(i).resize((2880, round(2880 * i.height / i.width)), Image.LANCZOS)
    # un peu de l'original : l'agrandissement seul lisse trop la touche du pinceau
    o = i.convert('RGB').resize(g.size, Image.LANCZOS)
    g = Image.blend(g, o, 0.25)
    if i.mode != 'RGBA':
        g.save(os.path.join(S, os.path.basename(f)))
    else:
        g.putalpha(i.getchannel('A').resize(g.size, Image.LANCZOS))
        g.save(os.path.join(S, os.path.basename(f)))
    if sujet:
        d = g.convert('RGB')
        d.putalpha(Image.open(sujet).getchannel('A').resize(g.size, Image.LANCZOS))
        d.save(os.path.join(S, os.path.basename(sujet)))
    print(os.path.basename(f), g.size, flush=True)


for n in range(6):
    fait(glob.glob(P + r'\Art\affiches\apres\%02d_*_paysage.png' % n)[0], P + r'\Saved\Art\site\%02d_paysage.png' % n)
fait(P + r'\Saved\Art\T_UI_Accueil.png')
fait(P + r'\Saved\Art\T_UI_Equipe.png')
