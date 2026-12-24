"""Rochers du desert et des cendres : les falaises K_Falaise0..2, sans leur mousse verte. Entree : images brutes BGRA (dossier en argument), sortie Saved/Art/T_E_Roc[SC]<k>_C.png."""
import os
import shutil
import sys

sys.dont_write_bytecode = True
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np                                                                     # noqa: E402
from terrain import SORTIE, png, sstep                                                 # noqa: E402

for k in range(3):
    d = np.fromfile(os.path.join(sys.argv[1], "fal%d.raw" % k), np.uint8)
    n = int(round((d.size / 4) ** .5))
    d = d.reshape(n, n, 4).astype(np.float32) / 255
    C, A = d[..., 2::-1] ** 2.2, d[..., 3:]
    lum = (C * (.30, .59, .11)).sum(-1)
    vert = sstep(.06, .30, (d[..., 1] - np.maximum(d[..., 0], d[..., 2] * 1.02)) / np.maximum(d[..., 1], .02) + .10 * (d[..., 1] > d[..., 2]))
    moy = max(float(lum[vert < .3].mean()), 1e-3)
    det = np.clip(lum / moy, .15, 2.6)
    for nom, pierre, dessus in (("S", (.235, .150, .082), (.330, .222, .120)), ("C", (.062, .052, .052), (.110, .094, .090))):
        R = det[..., None] * np.array(pierre, np.float32)
        M = (det * .55 + .45)[..., None] * np.array(dessus, np.float32)
        R = R + (M - R) * vert[..., None]
        png("T_E_Roc%s%d_C" % (nom, k), np.concatenate([np.clip(R, 0, 1) ** (1 / 2.2), A], -1))
        for f in ("N", "M"):
            shutil.copyfile(os.path.join(SORTIE, "T_K_Falaise%d_%s.png" % (k, f)), os.path.join(SORTIE, "T_E_Roc%s%d_%s.png" % (nom, k, f)))
        shutil.copyfile(os.path.join(SORTIE, "SM_K_Falaise%d.mesh" % k), os.path.join(SORTIE, "SM_E_Roc%s%d.mesh" % (nom, k)))
    print(k, n, "mousse", float(vert.mean()))
