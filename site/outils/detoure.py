# Detoure les champions des paysages peints pour le site : Art/affiches/apres/NN_nom_paysage.png -> Saved/Art/site/NN_paysage.png
#   & "D:\Programmes\video-outils\.venv\Scripts\python.exe" site\outils\detoure.py [numero ...]
# Modele libre BiRefNet (licence MIT), sur la carte graphique. Les couleurs du bord sont retrouvees pour ne pas garder un lisere du fond.
import glob
import os
import sys
import cv2
import numpy as np
import torch
from transformers import AutoModelForImageSegmentation

RACINE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SORTIE = os.path.join(RACINE, 'Saved', 'Art', 'site')
CHAMPIONS = [int(a) for a in sys.argv[1:]] or [0, 1, 4, 11, 12, 13, 18, 25]
GENRE = os.environ.get('GENRE', 'paysage')

net = AutoModelForImageSegmentation.from_pretrained('ZhengPeng7/BiRefNet_HR', trust_remote_code=True, dtype=torch.float32).cuda().eval().half()
MOY, ECT = torch.tensor([.485, .456, .406]).view(3, 1, 1), torch.tensor([.229, .224, .225]).view(3, 1, 1)


def bord(p, a):
    # Couleur propre du sujet la ou il se melange au fond : moyenne des couleurs sures voisines (Forte et Pitie, 2020)
    f, b = p.copy(), p.copy()
    for r in (90, 9):
        k = (r, r)
        fa, ba = cv2.blur(f * a, k), cv2.blur(b * (1 - a), k)
        f = fa / (cv2.blur(a, k)[..., None] + 1e-5)
        b = ba / (cv2.blur(1 - a, k)[..., None] + 1e-5)
        f = np.clip(f + a * (p - a * f - (1 - a) * b), 0, 1)
    return f


def net_bord(a):
    # Les restes de fumee, a demi transparents, s'effacent des qu'ils s'eloignent du corps ; les morceaux isoles et petits aussi
    sur = (a > .85).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(sur, connectivity=8)
    garde = np.isin(lab, [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] > 1500]).astype(np.uint8)
    d = cv2.distanceTransform(1 - garde, cv2.DIST_L2, 5)
    return a * np.clip(1 - (d - 7) / 9, 0, 1)


# Petits trous a boucher, en pixels : la dechirure claire du chapeau de Marla
TROUS = {18: 2500}
os.makedirs(SORTIE, exist_ok=True)
for n in CHAMPIONS:
    s = glob.glob(os.path.join(RACINE, 'Art', 'affiches', 'apres', '%02d_*_%s.png' % (n, GENRE)))[0]
    p = cv2.imdecode(np.fromfile(s, np.uint8), cv2.IMREAD_COLOR)[..., ::-1].astype(np.float32) / 255
    H, L = p.shape[:2]
    c = (2048, 2048)
    t = torch.from_numpy(cv2.resize(p, c, interpolation=cv2.INTER_CUBIC).copy()).permute(2, 0, 1)
    with torch.no_grad():
        m = net(((t - MOY) / ECT)[None].cuda().half())[-1].sigmoid()[0, 0].float().cpu().numpy()
    a = net_bord(np.clip(cv2.resize(m, (L, H), interpolation=cv2.INTER_AREA), 0, 1))[..., None]
    if n in TROUS:
        k, lab, st, _ = cv2.connectedComponentsWithStats((a[..., 0] < .6).astype(np.uint8))
        a[np.isin(lab, [i for i in range(1, k) if st[i, cv2.CC_STAT_AREA] < TROUS[n] and st[i, 1] < H * .35])] = 1
    q = np.concatenate([bord(p, a), a], 2)
    ok, o = cv2.imencode('.png', (np.clip(q[..., [2, 1, 0, 3]], 0, 1) * 255 + .5).astype(np.uint8))
    o.tofile(os.path.join(SORTIE, '%02d_%s.png' % (n, GENRE)))
    print(n, os.path.basename(s), 'couverture %.2f' % a.mean(), flush=True)
