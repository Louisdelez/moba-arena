"""Les cinq icones de sorts de Sabran (256 x 256), dans la peinture de icones.py.

P Volonte   0 Lance   1 Saut du bouclier   2 Phalange   3 Chute du couchant
Lancer : pool.ps1 -Max 1 -Timeout 900 'sorts_sabran:P 0 1 2 3'   puis   'sorts_sabran:planche'
"""
import math
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import atelier as AT
import numpy as np
import h_sabran as C_
import armes
import icones as I
from icones import *
from icones import H, M, PI, S, X, Y
from sorts_hagen import eclat, ecrase, u_, vitesse
from sorts_hilda import A3, au_plan, autour, lancer, montre_seule, silhouette

I.vecu = sys.modules["vecu"]
unit = C_.unit
SOLEIL = [(0, (.030, .006, .002)), (.25, (.30, .055, .008)), (.55, (1.20, .42, .050)), (.82, (2.3, 1.45, .42)), (1, (3.0, 2.6, 1.6))]
PETROLE = [(0, (.001, .012, .018)), (.28, (.008, .11, .15)), (.55, (.05, .52, .68)), (.82, (.60, 1.65, 1.9)), (1, (1.9, 2.7, 2.9))]


def depart():
    base()
    AT.MOTIFS.clear()                                                              # les images de l'icone precedente ont ete effacees
    C_.matieres_()
    gemme("soleil_i", (.80, .16, .010), (1.0, .52, .08), (1, .93, .62), 2.2, .05, .10, .5)
    gemme("mer_i", (.004, .10, .15), (.05, .55, .72), (.70, 1, 1), 1.5, .05, .10, .6)
    mk("bronze_i", (.420, .205, .072), .32, 1.0, lo=.40, hi=2.0, edge=2.2, scale=.05, ao=8, bump=.14, cavity=.92)
    mk("bronze_s", (.190, .088, .040), .40, 1.0, lo=.40, hi=2.1, edge=2.2, scale=.05, ao=8, bump=.14, cavity=.92)


def lampe(k=1.0, g=(.20, .70, .85), d=(1, .60, .22), amb=(.11, .11, .12)):
    lumiere((1, .94, .82), 2.7 * k, g, 7 * k, d, 7 * k, amb)


def p():
    """Volonte : un demi-soleil a cinq rayons, tous allumes."""
    depart()
    o, G = [], []
    a = np.linspace(0, PI, 40)
    G.append(H.blob((0, 1, 0), (15.0, 8.5, 15.0), "soleil_i", sub=5))
    o.append(tu(np.stack([np.cos(a) * 18.4, 0 * a - 2, np.sin(a) * 18.4], 1), 2.4, 10, "bronze_i"))
    o.append(tu([(-46, -2, -2), (-20, -4, -2.6), (20, -4, -2.6), (46, -2, -2)], [1.4, 3.4, 3.4, 1.4], 10, "bronze_i", 30))
    for i in range(5):                                                             # cinq rayons, cinq points de Volonte
        b = math.radians(18 + 36 * i)
        d, e = A3(math.cos(b), 0, math.sin(b)), A3(-math.sin(b), 0, math.cos(b))
        G += armes.tranche([d * 24, d * 37, d * 53], [(0, 3.0), (.30, 6.0), (1, .1)], [(0, 3.0), (.30, 6.0), (1, .1)], [(0, 3.6), (.3, 4.6), (1, .3)], [(-1, .10, "soleil_i"), (0, 1, "soleil_i"), (1, .10, None)], 22, (0, 1, 0), 40)
        for s in (1, -1):
            o.append(tu([d * 21.5 + e * s * 2.4, d * 31 + e * s * 8.0 + (0, -1, 0), d * 42 + e * s * 5.8, d * 57], [1.5, 1.9, 1.5, .5], 8, "bronze_i" if i % 2 == 0 else "bronze_s", 18))
    for i, (z, x) in enumerate(((-13, 42), (-23, 33), (-32, 22))):                    # trois lignes de dunes
        t = np.linspace(-x, x, 30)
        o.append(tu(np.stack([t, 0 * t - 2, z + 2.0 * np.sin(t * .19 + i * 1.6)], 1), 2.7 * np.sin(np.linspace(.10, PI - .10, 30)) ** .6, 8, "mer_i"))
    pose(o + G, (0, 0, -13), (0, 0, 0), .98)
    montre_seule(o + G)
    for q in G[:1]:                                                                # le soleil est a moitie sous l'horizon
        P = getV(q)
        P[:, 2] = np.maximum(P[:, 2], -13.0 - 1.0)
        setV(q, P)
    vue(56, 32)
    lampe(1.1, (.15, .65, .80), (.20, .75, .90))
    im, ig = photo(o + G), photo(G)
    T = Toile()
    c = proj([(0, 0, -10)])[0]
    fond(T, (.003, .012, .018), (.012, .058, .080), (.42, .30, .11), tuple(c), 1.3, .9, 5, "rayons")
    rayons(T, c, (1.9, .95, .22), 1.2, 4, 5, 1.2)
    sujet(T, im, (.8, 1.9, 2.2), (.8, 1.9, 2.2), 1.30, .9, 1.3)
    T.ajoute(flou(ig.a, 10) * .42, (1.6, .66, .12))
    halo(T, c, .34, (2.0, 1.0, .24), .7, 1.7)
    for i in range(5):
        q = proj([tuple(A3(math.cos(math.radians(18 + 36 * i)), 0, math.sin(math.radians(18 + 36 * i))) * 33 * .98 + (0, -4, -13))])[0]
        halo(T, q, .085, (2.6, 1.9, .9), .85, 1.7)
    etincelles(T, 40, tuple(c), 1.15, SOLEIL, 6, 90, .8, .006, .06, 2.2, .3)
    fini(T, "p67_P")


def fer(L, garde=True):
    """Ne garde que le haut de la lance (repere d'origine)."""
    return [q for q in L if getV(q)[:, 2].max() > 60 and not q.data.materials[0].name.startswith(("petrole", "cimier"))]


def a0():
    """Lance : le fer d'ambre part droit devant."""
    depart()
    o = au_plan(montre_seule(fer(C_.lance_())))
    montre_seule(o)
    autour(o, (92, 0, 0), (34, 0, 0), 1.18)
    autour(o, (0, 0, 0), (0, -33, 0), 1.0, (0, 0, 0))
    vue(56, 32)
    lampe(1.25, (1, .45, .10), (1, .70, .30))
    im = photo(o)
    T = Toile()
    d, n = u_(33), u_(123)
    fond(T, (.022, .007, .003), (.115, .036, .012), (1.00, .42, .070), (.35, .25), 1.3, .85, 6, (33,))
    t_ = d * .92
    for s in (1, -1):                                                              # l'air s'ouvre en deux
        L = [([t_ + n * s * .02, t_ - d * .45 + n * s * (.22 + .10 * i), t_ - d * (1.0 + .1 * i) + n * s * (.42 + .16 * i), t_ - d * 1.7 + n * s * (.55 + .22 * i)], [.010, .075 - .015 * i, .055, .010]) for i in range(3)]
        feu(T, L, SOLEIL, 4 + s, .03, .85, 2.2, .6, .5, .85)
    vitesse(T, [([-d * 1.5 + n * q, -d * .5 + n * q, d * r + n * q], w) for q, r, w in ((.30, .1, .012), (-.34, .2, .012), (.52, -.1, .008), (-.58, -.1, .008), (.76, .3, .008), (-.80, .2, .008))], (2.2, 1.1, .35), .8)
    sujet(T, im, (3.0, 1.5, .45), (3.0, 1.9, .8), 1.45, .95, 1.35)
    eclat(T, t_, SOLEIL, .24, 1.0, ((33, .30), (123, .34), (-57, .34)), .020)
    etincelles(T, 40, tuple(t_ - d * .3), 1.0, SOLEIL, 6, 213, .45, .006, .12, 2.3)
    fini(T, "p67_0")


def ecu():
    """Bouclier de face : X droite, Z haut, bombe vers -Y."""
    L = C_.bouclier_()
    for q in L:
        P = getV(q)
        setV(q, np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1))
        q.data.flip_normals()
    return L


def a1():
    """Saut du bouclier : l'ecu arrive en plein visage."""
    depart()
    o = montre_seule(ecu())
    autour(o, (0, 0, 0), (-10, 0, -24), 1.42)
    autour(o, (0, 0, 0), (0, 16, 0), 1.0, (-3, 0, 1))
    vue(56, 30)
    lampe(1.3, (.15, .70, .90), (.35, .80, 1))
    im = photo(o)
    T = Toile()
    fond(T, (.002, .012, .020), (.010, .066, .094), (.08, .52, .66), (-.05, 0), 1.35, .9, 7, "rayons")
    rayons(T, (0, 0), (.6, 1.8, 2.1), 1.4, 5, 6, 1.4)
    anneau(T, (-.03, .02), .97, .050, (.35, .85, 1), 1.0, .9, 4, .6)
    for k_, dx, dy, op in ((.80, .30, -.34, .30), (.90, .15, -.17, .45)):                # le saut : echos en arriere
        sujet(T, transforme(im, k_, dx, dy), (.3, 1.4, 1.7), (.3, 1.4, 1.7), .55, .3, 1.0, o=op)
    sujet(T, im, (.9, 2.3, 2.7), (1.1, 2.4, 2.8), 1.40, .9, 1.35)
    c = np.array((-.52, .50))
    eclat(T, c, PETROLE, .32, 1.1, ((135, .52), (45, .46), (225, .46), (-45, .40), (90, .30), (180, .30)), .030)
    etincelles(T, 54, tuple(c), 1.0, PETROLE, 6, None, .5, .0065, .10, 2.4, .15)
    fini(T, "p67_1")


def a2():
    """Phalange : cinq fers cote a cote derriere un mur de lumiere."""
    depart()
    B = montre_seule(fer(C_.lance_()))
    au_plan(B)
    tous = []
    for i in range(5):
        L = B if i == 4 else [copy(q) for q in B]
        autour(L, (104, 0, 0), (0, 0, 0), .74 if i == 2 else .68, (30 - 6.5 * abs(i - 2), 6 * abs(i - 2), 38 - 19 * i))
        autour(L, (0, 0, 0), (0, -(2 - i) * 6, 0), 1.0)
        tous += L
    montre_seule(tous)
    vue(56, 32)
    lampe(1.25, (1, .72, .30), (.25, .85, 1))
    im = photo(tous)
    T = Toile()
    fond(T, (.020, .014, .007), (.095, .066, .030), (.62, .46, .20), (-.4, 0), 1.2, .95, 6, (0,))
    sujet(T, im, (2.6, 1.7, .7), (1.0, 2.4, 2.8), 1.45, .95, 1.35)
    c, R = (-1.36, 0), 1.44                                                        # mur bombe, bleu petrole
    r = np.hypot(X - c[0], (Y - c[1]) / 1.05)
    m = sstep(R, R - .02, r)
    v = np.clip(.45 + .9 * bruit(X * 7, Y * 2.2, 4, 5), 0, 1)
    T.C = T.C * (1 - .30 * m)[..., None]
    T.ajoute(m * (.10 + .55 * np.exp(-(R - r) / .20)) * (.5 + v), (.05, .52, .68))
    b = np.exp(-(np.abs(r - R) / .026) ** 1.6)
    T.ajoute(flou(b.astype(np.float32), 9) * .7, (.10, .80, 1.05))
    T.ajoute(b * 1.35, (1.1, 2.2, 2.5))
    for i, z in enumerate((38, 19, 0, -19, -38)):                                    # la ou les fers percent
        y = z / 56 * .98
        x = c[0] + math.sqrt(max(0, R ** 2 - (y / 1.05) ** 2))
        halo(T, (x, y), .11, (1.4, 2.6, 2.9), .9, 1.7)
    vitesse(T, [([(.30, y), (.7, y), (1.1, y)], .010) for y in (.17, -.17, .50, -.50)], (1.6, 1.9, 1.8), .8)
    etincelles(T, 44, (.10, 0), .9, PETROLE, 7, 0, .8, .006, .08, 2.3, .1)
    fini(T, "p67_2")


def a3():
    """Chute du couchant : le soleil tombe sur les dunes, une lance en son milieu."""
    depart()
    o = au_plan(montre_seule(fer(C_.lance_())))
    montre_seule(o)
    autour(o, (100, 0, 0), (0, 0, 0), .92)
    autour(o, (0, 0, 0), (0, 128, 0), 1.0, (-6, 0, -4))                              # pointe vers le bas a gauche
    vue(56, 32)
    lampe(1.2, (1, .40, .10), (1, .75, .35))
    im = photo(o)
    T = Toile()
    fond(T, (.020, .006, .022), (.090, .026, .070), (.95, .22, .10), (.05, -.05), 1.4, .95, 5, (52,))
    d = u_(-128)                                                                   # sens de la chute
    c = np.array((.02, .04))
    g = np.random.default_rng(4)
    L = []
    for i in range(17):                                                            # chevelure de feu
        a = math.radians(-128 + 90 + 180 * i / 16)
        p_ = c + np.array((math.cos(a), math.sin(a))) * .46
        l = g.uniform(.7, 1.25) * (.55 + .45 * math.sin(math.radians(180 * i / 16)))
        L.append(([p_, p_ - d * l * .4 + g.normal(size=2) * .05, p_ - d * l * .75, p_ - d * l], [.10, .12, .065, .005]))
    feu(T, L, SOLEIL, 6, .07, .85, 2.2, .6, .6, .95)
    r = np.hypot(X - c[0], Y - c[1])
    n = bruit(X * 5, Y * 5, 4, 3)
    sol_ = np.clip(1.05 - (r / .56) ** 2.2 * .62 + .32 * n, 0, 1)
    T.ajoute(flou(sstep(.58, .54, r), 20) * .6, (1.5, .50, .10))
    T.couvre(pinceau(rampe(np.clip(sol_ * .92, 0, 1), SOLEIL).astype(np.float32), 4, 6), sstep(.575, .555, r))
    T.assombrit(flou(im.a, 7) * .75 * (1 - im.a))
    sujet(T, im, (1.6, .8, .5), (1.8, 1.0, .5), .80, .8, 1.5)
    h = -.74 + .07 * np.sin(X * 3.2 + .6) + .03 * np.sin(X * 8)                       # crete des dunes
    m = sstep(h + .012, h - .012, Y)
    T.couvre(np.array((.030, .010, .026)) + np.exp(-np.abs(Y - h) / .05)[..., None] * np.array((1.5, .50, .10)) + (np.clip(bruit(X * 3, Y * 14, 3, 4), 0, 1) * .10)[..., None] * np.array((1, .4, .3)), m)
    q = c + d * .95
    eclat(T, q, SOLEIL, .34, 1.1, ((0, .75), (180, .65), (30, .30), (150, .30)), .028)
    etincelles(T, 60, tuple(q), 1.2, SOLEIL, 7, 70, .8, .0065, .10, 2.4)
    fini(T, "p67_3")


if __name__ == "__main__":
    lancer(dict(zip("P0123", (p, a0, a1, a2, a3))), 67, "sorts_p67")
