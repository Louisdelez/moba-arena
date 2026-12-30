# Prepare les images du site a partir de celles du jeu. A relancer seulement si une illustration change.
#   & "D:\Programmes\Blender\5.3\python\bin\python.exe" site\outils\images.py [nom ...]
import os
import sys
import numpy as np
import OpenImageIO as oiio

RACINE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SORTIE = os.path.join(RACINE, 'site', 'images')

# nom, source, cadrage (largeur, hauteur), qualite, hauteur de depart du cadrage quand la source est plus haute que voulu
#   Saved/Art/site/peint : les illustrations du jeu, dans leur grande taille
MODES = [('bois', .03), ('val', .06), ('pont', .02), ('cratere', .06), ('ile', .04), ('terres', .06), ('lice', .12), ('nuee', .08)]
PLEINES = [
    ('fond-ouverture', 'Saved/Art/T_UI_Accueil.png', (1920, 1080), 78, 0),
    ('carte-jouer', 'Saved/Art/T_UI_F1.png', (960, 540), 80, 0),
    ('carte-serveur', 'Saved/Art/T_UI_F76.png', (960, 540), 80, 0),
    ('carte-mods', 'Saved/Art/T_UI_F8.png', (960, 540), 80, 0),
] + [('fond-' + n, 'docs/images/%s-vue-du-dessus.jpg' % n, (1280, 720), 60, 0) for n in ('bois', 'val', 'pont', 'cratere', 'ile', 'terres', 'lice', 'nuee')
] + [('vignette-' + n, 'Saved/Art/T_UI_Carte%d.png' % i, (176, 176), 80, h) for i, (n, h) in enumerate(MODES)
] + [('mode-' + n, 'Saved/Art/site/peint/carte%d.png' % i, (720, 720), 82, h) for i, (n, h) in enumerate(MODES)]

# nom, source detouree, hauteur voulue, part gardee (gauche, haut, droite, bas), fondu des bords coupes (gauche, droite, bas)
#   Saved/Art/site : champions des nouvelles illustrations, detoures par outils/detoure.py
DECOUPES = [
    ('ouverture-kaldor', 'Saved/Art/site/00_paysage.png', 1180, (.30, 0, 1, 1), (0, .10, 0)),
    ('ouverture-isaure', 'Saved/Art/site/11_carte.png', 1240, (0, 0, 1, .92), (0, 0, 0)),
    ('troupe', 'Saved/Art/T_UI_Equipe.png', 860, (0, 0, 1, 1), (0, .05, 0)),
    ('logo', 'Saved/Art/T_UI_Logo.png', 380, (0, 0, 1, 1), (0, 0, 0)),
]
# Champions des roles : le buste depasse du cercle, le bas s'arrete sur lui.
#   nom, source, point de la source pose au centre du cercle (en parts), hauteur de la source en parts du cercle
CERCLE = 900
CERCLES = [
    ('assassin', 'Saved/Art/site/04_carte.png', (.50, .47), 1.62),
    ('combattant', 'Saved/Art/site/13_paysage.png', (.66, .50), 1.08),
    ('mage', 'Saved/Art/site/02_carte.png', (.46, .47), 1.42),
    ('tireur', 'Saved/Art/site/18_paysage.png', (.62, .52), 1.10),
    ('tank', 'Saved/Art/site/25_paysage.png', (.585, .50), 1.04),
    ('soutien', 'Saved/Art/site/12_paysage.png', (.68, .50), 1.08),
]
ROLES = ['Assassin', 'Combattant', 'Mage', 'Tireur', 'Tank', 'Soutien']


def tampon(p):
    b = oiio.ImageBuf(oiio.ImageSpec(p.shape[1], p.shape[0], p.shape[2], oiio.FLOAT))
    b.set_pixels(b.roi, np.ascontiguousarray(p))
    return b


def lit(source, canaux):
    b = oiio.ImageBuf(os.path.join(RACINE, source))
    s = b.spec()
    if not s.width:
        raise SystemExit('Image absente : ' + source)
    return b.get_pixels(oiio.FLOAT).reshape(s.height, s.width, s.nchannels)[..., :canaux]


def taille(p, l, h):
    return oiio.ImageBufAlgo.resize(tampon(p), roi=oiio.ROI(0, l, 0, h, 0, 1, 0, p.shape[2]))


def ecrit(b, nom, compression):
    b.specmod().attribute('Compression', compression)
    f = os.path.join(SORTIE, nom)
    if not b.write(f, oiio.UINT8):
        raise SystemExit(b.geterror())
    print('%-26s %d x %d  %d Ko' % (nom, b.spec().width, b.spec().height, os.path.getsize(f) // 1024))


def pleine(nom, source, cadre, qualite, haut):
    p = lit(source, 3)
    H, L = p.shape[:2]
    l, h = cadre
    if L / H > l / h:
        w = round(H * l / h)
        x = round((L - w) * .5)
        p = p[:, x:x + w]
    else:
        k = round(L * h / l)
        y = min(round(H * haut), H - k)
        p = p[y:y + k]
    ecrit(taille(p, l, h), nom + '.webp', 'webp:%d' % qualite)


def fondu(n, debut, fin):
    # 0 au bord, 1 a l'interieur, en douceur
    v = np.ones(n, np.float32)
    x = np.linspace(0, 1, n)
    if debut:
        v *= np.clip(x / debut, 0, 1)
    if fin:
        v *= np.clip((1 - x) / fin, 0, 1)
    return v * v * (3 - 2 * v)


def cercle(nom, source, centre, hauteur):
    p = lit(source, 4)
    H, L = p.shape[:2]
    p = p * np.concatenate([np.ones((1, L, 3), np.float32), fondu(L, .06, .06)[None, :, None]], 2)
    k = CERCLE * hauteur / H
    p = taille(p, round(L * k), round(H * k)).get_pixels(oiio.FLOAT).reshape(round(H * k), round(L * k), 4)
    # Cadre : un cinquieme de cercle en plus a gauche, a droite et en haut
    l, h, m = round(CERCLE * 1.4), round(CERCLE * 1.2), round(CERCLE * .2)
    x, y = round(m + CERCLE / 2 - centre[0] * p.shape[1]), round(m + CERCLE / 2 - centre[1] * p.shape[0])
    q = np.zeros((h, l, 4), np.float32)
    x0, y0, x1, y1 = max(0, x), max(0, y), min(l, x + p.shape[1]), min(h, y + p.shape[0])
    q[y0:y1, x0:x1] = p[y0 - y:y1 - y, x0 - x:x1 - x]
    Y, X = np.mgrid[0:h, 0:l].astype(np.float32) + .5
    d = CERCLE * .495 - np.hypot(X - l / 2, Y - m - CERCLE / 2)
    haut = np.clip((m + CERCLE * .46 - Y) / (CERCLE * .16), 0, 1)
    q[..., 3] *= np.maximum(np.clip(d + .5, 0, 1), haut * haut * (3 - 2 * haut))
    # Une aile ou un tissu que l'illustration coupe s'efface au lieu de finir net
    q[..., 3] *= fondu(l, .05, .05)[None]
    q[..., 3] *= fondu(h, .02, 0)[:, None]
    ecrit(tampon(q), nom + '.webp', 'webp:86')


def decoupe(nom, source, hauteur, garde, bords):
    p = lit(source, 4)
    H, L = p.shape[:2]
    p = p[round(H * garde[1]):round(H * garde[3]), round(L * garde[0]):round(L * garde[2])].copy()
    a = p[..., 3] > .08
    ys, xs = np.where(a.any(1))[0], np.where(a.any(0))[0]
    p = p[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1]
    p[..., 3] *= fondu(p.shape[1], bords[0], bords[1])[None] * fondu(p.shape[0], 0, bords[2])[:, None]
    ecrit(taille(p, round(p.shape[1] * hauteur / p.shape[0]), hauteur), nom + '.webp', 'webp:86')


def role(nom):
    # Le dessin blanc devient un masque : la page lui donne sa couleur
    p = lit('Saved/Art/T_UI_G%s.png' % nom, 4)
    if nom == 'Tank':
        # La page n'utilise que la transparence : sans trou a la place de sa gravure, le bouclier serait une tache pleine
        g = np.pad(p[..., :3].max(2), 1, mode='edge')
        g = np.min([g[y:y + p.shape[0], x:x + p.shape[1]] for y in range(3) for x in range(3)], 0)
        dedans = np.pad(p[..., 3], 4)
        dedans = np.min([dedans[y:y + p.shape[0], x:x + p.shape[1]] for y in range(0, 9, 4) for x in range(0, 9, 4)], 0) > .9
        p[..., 3] *= np.where(dedans, np.clip((g - .22) / .33, 0, 1), 1)
    ecrit(tampon(p), 'role-%s.png' % nom.lower(), 'zip')


os.makedirs(SORTIE, exist_ok=True)
voulus = sys.argv[1:]
for x in PLEINES:
    if not voulus or x[0] in voulus:
        pleine(*x)
for x in DECOUPES:
    if not voulus or x[0] in voulus:
        decoupe(*x)
for x in CERCLES:
    if not voulus or x[0] in voulus:
        cercle(*x)
for x in ROLES:
    if not voulus or 'role-' + x.lower() in voulus:
        role(x)
