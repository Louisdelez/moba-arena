# loupe.py coupe image x y cote sortie | loupe.py colle image x y cote retouche sortie
import sys, numpy as np, OpenImageIO as oiio
def lit(f):
    b = oiio.ImageBuf(f); return b.get_pixels(oiio.FLOAT)
def taille(p, w, h):
    b = oiio.ImageBuf(np.ascontiguousarray(p)); return oiio.ImageBufAlgo.resize(b, filtername='lanczos3', roi=oiio.ROI(0, w, 0, h)).get_pixels(oiio.FLOAT)
def ecrit(p, f):
    p = np.clip(p, 0, 1); s = oiio.ImageSpec(p.shape[1], p.shape[0], p.shape[2], oiio.UINT8); b = oiio.ImageBuf(s); b.set_pixels(b.roi, np.ascontiguousarray(p.astype(np.float32)))
    if not b.write(f): raise SystemExit(b.geterror())
q, f, x, y, c = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:6]); im = lit(f); x = max(0, min(x, im.shape[1] - c)); y = max(0, min(y, im.shape[0] - c))
z = im[y:y + c, x:x + c].copy()
if q == 'coupe': ecrit(taille(z[..., :3], 1024, 1024), sys.argv[6]); print(im.shape, x, y, c)
else:
    r = taille(lit(sys.argv[6])[..., :3], c, c); g = z[..., :3]
    # recale au pixel pres sur le bord, qui n'a pas du changer
    b = max(6, c // 12); bord = np.ones((c, c), bool); bord[b:-b, b:-b] = False; m = 10; best = None
    lum = lambda a: a @ np.array([.3, .59, .11], np.float32); lg, lr = lum(g), lum(r)
    for dy in range(-m, m + 1):
        for dx in range(-m, m + 1):
            e = np.abs(np.roll(lr, (dy, dx), (0, 1)) - lg)[bord].mean()
            if best is None or e < best[0]: best = (e, dy, dx)
    r = np.roll(r, best[1:], (0, 1)); d = (g - r)[bord].reshape(-1, 3).mean(0); r = r + d
    t = np.minimum(np.arange(c), np.arange(c)[::-1]) / b; t = np.clip(np.minimum.outer(t, t) - .25, 0, 1); a = (t * t * (3 - 2 * t))[..., None]
    im[y:y + c, x:x + c, :3] = g * (1 - a) + r * a; ecrit(im, sys.argv[7]); print('ecart du bord %.3f, decalage %d %d, couleur %s' % (best[0], best[1], best[2], np.round(d, 3)))
