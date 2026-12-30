# Curseurs de combat : une epee large, dessinee ici, declinee selon ce qui se trouve sous la souris.
#   python Art\curseurs_combat.py            -> Content\Moba\Curseurs\{Attaque,EpeeMode,EpeeOr,EpeeGrise,Agir}.png
#   python Art\curseurs_combat.py planche X  -> planche de controle X.png, sans rien ecrire dans le jeu
# La fleche et la mire des sorts viennent de ui.py et ne sont pas touchees ; Agir est la fleche, teintee.
import os
import sys

import numpy as np
from PIL import Image

ICI = os.path.dirname(os.path.abspath(__file__))
DST = os.path.join(ICI, "..", "Content", "Moba", "Curseurs")
T, N = 48, 12                                   # taille finale, finesse du dessin
POINTE = (2.4, 2.4)                             # la pointe est le point qui clique (0.05 x 48)


def srgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float) / 255


def doux(a, b, x):
    k = np.clip((x - a) / (b - a), 0, 1)
    return k * k * (3 - 2 * k)


U, V = np.meshgrid((np.arange(T * N) + .5) / N, (np.arange(T * N) + .5) / N)
K = 1.12                                        # un peu plus grande que la fleche : on la voit sans la chercher
X, Y = (U - POINTE[0]) / K, (V - POINTE[1]) / K
L = (X + Y) / np.sqrt(2)                        # le long de l'epee, depuis la pointe
S = (X - Y) / np.sqrt(2)                        # en travers ; la lumiere vient du cote S > 0
A = np.abs(S)
# Grain large, comme une touche de pinceau : jamais une lame de plastique
G = .5 + .5 * np.sin(L * 1.9 + np.sin(S * 2.3) * 1.4) * np.sin(L * .77 + 1.1)


def forme(d):
    return np.clip(.5 - d * N, 0, 1)


def segment(a, b, r0, r1):
    """Capsule de a vers b (repere de l'epee), rayon r0 puis r1."""
    (l0, s0), (l1, s1) = a, b
    dl, ds = l1 - l0, s1 - s0
    k = np.clip(((L - l0) * dl + (S - s0) * ds) / (dl * dl + ds * ds), 0, 1)
    return np.hypot(L - l0 - k * dl, S - s0 - k * ds) - (r0 + (r1 - r0) * k)


def epee(clair, sombre, fil, garde, gardeo, manche, gemme, bord="080A10", halo=None, force=0.):
    # --- Formes
    demi = np.interp(L, [0, 1.2, 7.5, 13, 24, 27.5], [0, .95, 4.1, 4.35, 3.55, 4.5])           # lame large, un peu renflee
    lame = np.maximum(A - demi, np.maximum(-L, L - 27.4))
    quillon = np.minimum(segment((27.6, 0), (26.2, 8.2), 1.9, 1.35), segment((27.6, 0), (26.2, -8.2), 1.9, 1.35))
    quillon = np.minimum(quillon, np.minimum(np.hypot(L - 25.4, S - 8.9), np.hypot(L - 25.4, S + 8.9)) - 1.75)
    poignee = segment((29.5, 0), (36.5, 0), 1.85, 1.6)
    pommeau = np.hypot(L - 39.2, S) - 2.75
    ecu = np.hypot((L - 27.6) * 1.0, S) - 2.5
    tout = np.minimum.reduce([lame, quillon, poignee, pommeau, ecu])
    # --- Couleurs
    C = np.zeros(U.shape + (3,))
    cl, so, fi = srgb(clair), srgb(sombre), srgb(fil)
    pan = np.where(S > 0, 1., 0.)[..., None]                                                   # deux pans : clair, sombre
    base = cl * pan + so * (1 - pan)
    base = base * (1 - .20 * doux(6, 27, L))[..., None] * (.90 + .16 * G)[..., None]
    tranchant = doux(1.25, .35, demi - A)[..., None]                                            # fil aiguise sur les bords
    base = base * (1 - tranchant * .85) + fi * tranchant * .85
    arete = (doux(.55, .12, A) * doux(3.5, 7, L) * doux(26, 20, L))[..., None]                  # arete centrale
    base = base * (1 - arete * .75) + fi * arete * .75
    reflet = (doux(1.5, .4, np.abs(L - 12.5 + S * .8)) * (S > .4))[..., None]                    # un seul eclat net sur le pan clair
    base = base * (1 - reflet * .55) + reflet * .55
    C = base
    g1, g0 = srgb(garde), srgb(gardeo)
    lum = np.clip(.52 + .22 * S / 5 - .26 * (L - 27) / 2.2 + .12 * (G - .5), 0, 1)[..., None]

    def pose(C, d, c, ecart=.55):
        cerne = forme(d - ecart)[..., None]
        C = C * (1 - cerne * .92) + srgb(bord) * cerne * .92
        k = forme(d)[..., None]
        return C * (1 - k) + c * k
    spire = .5 + .5 * np.sin((L + S * .55) * 3.0)
    cuir = srgb(manche) * (.55 + .75 * spire * np.clip(1 - (S - .4) ** 2 / 5, 0, 1))[..., None]
    C = pose(C, poignee, cuir)
    C = pose(C, quillon, g0 * (1 - lum) + g1 * lum)
    lp = np.clip(.62 - .20 * (L - 39.2) / 2 + .20 * S / 2, 0, 1)[..., None]
    C = pose(C, pommeau, g0 * (1 - lp) + g1 * lp)
    C = pose(C, ecu, g0 * .55 + g1 * .45, .4)
    ge = srgb(gemme) * (1.15 - .22 * np.hypot(L - 26.8, S - .6))[..., None]
    C = pose(C, ecu + 1.05, np.clip(ge, 0, 1), .25)
    # --- Cerne sombre et halo : lisible sur l'herbe claire comme dans l'ombre
    dedans = forme(tout)[..., None]
    C = C * dedans + srgb(bord) * (1 - dedans)
    a = forme(tout - 1.35)
    if halo:
        h = np.clip(1 - np.maximum(0, tout - 1.2) / 4.2, 0, 1) ** 2 * force
        C = C * a[..., None] + srgb(halo) * (1 - a)[..., None]
        a = np.maximum(a, h * (1 - a) + a)
    return np.clip(C, 0, 1), np.clip(a, 0, 1)


def ajoute(C, A0, d, c, cerne=.9):
    """Pose un signe plein par-dessus, avec son propre cerne."""
    b, k = forme(d - cerne), forme(d)
    C = C * (1 - b)[..., None] + srgb("080A10") * b[..., None]
    C = C * (1 - k)[..., None] + srgb(c) * k[..., None]
    return C, np.maximum(A0, b)


def reduit(C, a):
    R = lambda Q: Q.reshape(T, N, T, N, -1).mean((1, 3))
    a1 = R(a[..., None])
    rgb = R(C * a[..., None]) / np.maximum(a1, 1e-4)
    return Image.fromarray((np.dstack([np.clip(rgb, 0, 1), a1[..., 0]]) * 255 + .5).astype(np.uint8), "RGBA")


def fabrique():
    out = {}
    # Survol d'un ennemi : acier clair, garde de bronze, gemme rouge
    out["Attaque"] = reduit(*epee("F3F6FA", "8C9AB0", "FFFFFF", "F0C675", "7A4A1C", "5A3324", "FF4A36"))
    # Mode attaque (touche A) : la lame rougeoie et quatre crans entourent la pointe
    C, a = epee("FFD2C0", "D8402E", "FFF1E8", "F0C675", "7A4A1C", "4A2420", "FFE2B0", halo="FF3A22", force=.55)
    cx, cy = 37, 13
    r = np.hypot(U - cx, V - cy)
    anneau = np.abs(r - 6.6) - .95
    fente = np.minimum(np.abs(U - cx), np.abs(V - cy)) - 1.5
    mire = np.minimum(np.maximum(anneau, -fente), r - 1.6)
    C, a = ajoute(C, a, mire, "FF5A40")
    out["EpeeMode"] = reduit(C, a)
    # Le prochain coup tue ce sbire : lame d'or, une etincelle
    C, a = epee("FFF0B4", "E09A22", "FFFDEB", "FFE08A", "9A5A14", "5A3324", "FFF6D0", halo="FFC23A", force=.70)
    ex, ey = np.abs(U - 36), np.abs(V - 12.5)
    etoile = np.minimum(np.maximum(ex * .62 + ey * 3.1, ex * .62 + ey * 3.1) - 4.4, ex * 3.1 + ey * .62 - 4.4) / 2.2
    C, a = ajoute(C, a, etoile, "FFF3C0", .8)
    out["EpeeOr"] = reduit(C, a)
    # Batiment encore protege : la meme epee, eteinte
    C, a = epee("9AA0A8", "5C636E", "B4BAC2", "8A8578", "45413A", "3A3634", "5A5F68")
    out["EpeeGrise"] = reduit(C, a * .92)
    # Boutique, recolte : la fleche du jeu, teintee de bleu-vert
    f = np.asarray(Image.open(os.path.join(DST, "Fleche.png")).convert("RGBA"), float) / 255
    y = (f[..., :3] * [.299, .587, .114]).sum(-1)
    k = doux(.12, .95, y)[..., None]
    teinte = srgb("0A0D14") * (1 - k) + (srgb("2FB7A8") * (1 - k) + srgb("E6FFF8") * k) * k
    out["Agir"] = Image.fromarray((np.dstack([np.clip(teinte, 0, 1), f[..., 3]]) * 255 + .5).astype(np.uint8), "RGBA")
    return out


def planche(chemin, images):
    fonds = [(30, 38, 30), (96, 110, 62), (168, 156, 128), (52, 40, 62)]
    noms = ["Fleche", "Visee"] + list(images)
    ims = {n: images.get(n) or Image.open(os.path.join(DST, n + ".png")).convert("RGBA") for n in noms}
    P = Image.new("RGB", (len(noms) * 200, len(fonds) * 60 + 200))
    for i, n in enumerate(noms):
        for j, c in enumerate(fonds):
            P.paste(c, (i * 200, 200 + j * 60, i * 200 + 200, 260 + j * 60))
            P.paste(ims[n], (i * 200 + 76, 206 + j * 60), ims[n])
        P.paste((58, 66, 52), (i * 200, 0, i * 200 + 200, 200))
        g = ims[n].resize((192, 192), Image.NEAREST)
        P.paste(g, (i * 200 + 4, 4), g)
    P.save(chemin)


if __name__ == "__main__":
    im = fabrique()
    if len(sys.argv) > 2 and sys.argv[1] == "planche":
        planche(sys.argv[2], im)
    else:
        for n, i in im.items():
            i.save(os.path.join(DST, n + ".png"), optimize=True)
        print("curseurs :", ", ".join(im))
