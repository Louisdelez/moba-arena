# Met l'accueil peint (Scripts\affiche_libre.ps1) au format du jeu : Saved\Art\T_UI_Accueil.png (decor) et T_UI_Equipe.png (groupe detoure), 1920 x 1080.
#   & "D:\Programmes\Blender\5.3\python\bin\python.exe" Scripts\affiche_accueil.py decor.png equipe.png apercu.png [ecrire] [echelle dx dy]
# apercu : le montage tel que le jeu l'affiche (voiles sombres compris). Sans « ecrire », rien n'est ecrit pour le jeu.
# echelle dx dy : taille du groupe autour du milieu du bord bas, puis decalage en pixels (1 0 0 = tel quel).
import os
import sys
import numpy as np
import OpenImageIO as oiio

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
L, H = 1920, 1080


def lit(f):
    b = oiio.ImageBuf(f)
    s = b.spec()
    if not s.width:
        raise SystemExit('image absente : ' + f)
    a = b.get_pixels(oiio.FLOAT).reshape(s.height, s.width, s.nchannels)
    return a if a.shape[2] == 4 else np.concatenate([a[..., :3], np.ones(a.shape[:2] + (1,), np.float32)], 2)


def tampon(a):
    b = oiio.ImageBuf(oiio.ImageSpec(a.shape[1], a.shape[0], a.shape[2], oiio.FLOAT))
    b.set_pixels(b.roi, np.ascontiguousarray(a.astype(np.float32)))
    return b


def taille(a, l, h):
    return oiio.ImageBufAlgo.resize(tampon(a), 'lanczos3', 0, oiio.ROI(0, l, 0, h, 0, 1, 0, a.shape[2])).get_pixels(oiio.FLOAT).reshape(h, l, a.shape[2])


def flou(a, r):
    a = a if a.ndim == 3 else a[..., None]
    k = np.exp(-np.arange(-int(3 * r), int(3 * r) + 1) ** 2 / (2 * r * r))
    k /= k.sum()
    n = len(k) // 2
    for ax in (0, 1):
        p = np.pad(a, [(n, n) if i == ax else (0, 0) for i in range(3)], 'edge')
        c = np.zeros_like(a)
        for i, w in enumerate(k):
            c += w * (p[i:i + a.shape[0]] if ax == 0 else p[:, i:i + a.shape[1]])
        a = c
    return a


def cadre(a):
    """Coupe au format 16:9 par le milieu, puis 1920 x 1080. Alpha multiplie pendant la mise a l'echelle : pas de lisere."""
    h, l = a.shape[:2]
    k = min(l / 16, h / 9)
    x, y = int((l - 16 * k) / 2), int((h - 9 * k) / 2)
    a = a[y:y + int(9 * k), x:x + int(16 * k)].copy()
    a[..., :3] *= a[..., 3:]
    return np.clip(taille(a, L, H), 0, 1)


def ecrit(f, a, prof='uint8'):
    b = tampon(np.clip(a, 0, 1))
    b.set_write_format(prof)
    b.write(f)


def main():
    decor, equipe, vers = sys.argv[1:4]
    reste = [x for x in sys.argv[4:] if x != 'ecrire']
    D, E = cadre(lit(decor))[..., :3], cadre(lit(equipe))
    al = E[..., 3]
    print('transparence du groupe : %.0f %% vide, %.0f %% plein, coins %s' % (100 * (al < .02).mean(), 100 * (al > .98).mean(), [round(float(al[y, x]), 2) for y, x in ((5, 5), (5, L - 6), (H - 6, 5), (H - 6, L - 6))]))
    E[..., :] *= np.clip((al - .03) / .94, 0, 1)[..., None] / np.maximum(al, 1e-4)[..., None]          # retire le voile presque invisible
    if reste:
        z, dx, dy = (float(v) for v in reste)
        P = taille(E, int(L * z), int(H * z))
        x0, y0 = int((L - P.shape[1]) / 2 + dx), int(H - P.shape[0] + dy)
        N = np.zeros_like(E)
        a, b, c, d = max(0, y0), min(H, y0 + P.shape[0]), max(0, x0), min(L, x0 + P.shape[1])
        N[a:b, c:d] = P[a - y0:b - y0, c - x0:d - x0]
        E = np.clip(N, 0, 1)
    al = E[..., 3:]
    # couleur etalee sous les pixels vides : pas de bord sombre dans les petites tailles
    C, W = E[..., :3].copy(), al.copy()
    for r in (2, 6, 18):
        f, g = flou(E[..., :3], r), flou(al, r)
        m = (1 - W) * np.clip(g * 4, 0, 1)
        C, W = C + f / np.maximum(g, 1e-4) * m, W + m
    C = np.where(al > .995, E[..., :3], C / np.maximum(W, 1e-4))
    droit = np.concatenate([np.clip(C, 0, 1), al], 2)
    if 'ecrire' in sys.argv:
        ecrit(os.path.join(RACINE, 'Saved', 'Art', 'T_UI_Accueil.png'), D)
        ecrit(os.path.join(RACINE, 'Saved', 'Art', 'T_UI_Equipe.png'), droit)
        print('ecrit : T_UI_Accueil.png, T_UI_Equipe.png')
    # apercu : voile de gauche et du bas comme dans MobaClient.cpp
    V = D * (1 - al) + droit[..., :3] * al
    x, y = np.arange(L) / L, np.arange(H) / H
    enc = np.array([.02, .03, .07])
    g = (np.clip(1 - x / .60, 0, 1) * .94)[None, :, None]
    V = V * (1 - g) + enc * g
    g = (np.clip((y - .66) / .34, 0, 1) * .95)[:, None, None]
    V = V * (1 - g) + enc * g
    V[:86] = enc
    ecrit(vers, V)


main()
