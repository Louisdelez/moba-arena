"""Les cinq icones de sorts de Gwenael (256 x 256), dans la peinture de icones.py.

P Galop   0 Fauchage   1 Aura de seve   2 Charge   3 Harde fantome
Lancer : pool.ps1 -Max 1 -Timeout 900 'sorts_gwenael:P 0 1 2 3'   puis   'sorts_gwenael:planche'
"""
import math
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import atelier as AT
import numpy as np
import h_gwenael as C_
import icones as I
from icones import *
from icones import H, M, PI, S, X, Y
from sorts_hagen import eclat, ecrase, u_, vitesse
from sorts_hilda import A3, au_plan, autour, lancer, montre_seule, silhouette

I.vecu = sys.modules["vecu"]
unit = C_.unit
SEVE = [(0, (.004, .030, .006)), (.25, (.020, .20, .030)), (.55, (.16, .95, .14)), (.82, (.90, 2.1, .42)), (1, (2.2, 2.9, 1.5))]
OR = [(0, (.025, .010, .002)), (.25, (.22, .085, .008)), (.55, (.95, .46, .050)), (.82, (2.0, 1.35, .32)), (1, (2.9, 2.5, 1.3))]
SANG = [(0, (.030, .003, .006)), (.25, (.20, .010, .022)), (.55, (.95, .070, .085)), (.82, (2.1, .55, .38)), (1, (2.9, 1.9, 1.4))]
SPECTRE = [(0, (.002, .018, .026)), (.28, (.012, .13, .16)), (.55, (.10, .62, .62)), (.82, (.80, 1.75, 1.55)), (1, (2.0, 2.8, 2.5))]


def depart():
    base()
    AT.MOTIFS.clear()                                                              # les images de l'icone precedente ont ete effacees
    C_.matieres_()
    gemme("seve_i", (.02, .20, .015), (.32, 1.0, .10), (.92, 1, .55), 1.9, .06, .08, .6)
    gemme("seve_r", (.20, .006, .014), (1.0, .055, .070), (1, .60, .46), 1.9, .06, .08, .6)
    gemme("esprit", (.006, .10, .12), (.14, .72, .66), (.86, 1, .92), 1.5, .05, .20, .6)
    mk("poil_i", (.150, .056, .020), .70, lo=.40, hi=1.9, streak=(1, 1, .16), edge=1.4, scale=.10, ao=9, bump=.35, cavity=.95)
    mk("poil_s", (.048, .022, .012), .70, lo=.40, hi=1.9, streak=(1, 1, .16), edge=1.4, scale=.10, ao=9, bump=.35, cavity=.95)
    mk("ongle", (.030, .024, .026), .30, lo=.4, hi=2.8, edge=2.4, scale=.06, ao=7, bump=.12, cavity=.9)
    mk("racine_i", (.110, .052, .024), .55, lo=.35, hi=2.2, streak=(1, 1, .12), edge=1.9, scale=.08, ao=9, bump=.40, cavity=.95)


def lampe(k=1.0, froid=False):
    if froid:
        lumiere((.86, 1, .98), 2.3 * k, (.20, .85, .90), 8 * k, (.60, 1, .85), 8 * k, (.05, .10, .12))
    else:
        lumiere((1, .94, .82), 2.6 * k, (.45, 1, .25), 6 * k, (1, .78, .35), 7 * k, (.11, .12, .10))


def p():
    """Galop : le sabot fourchu frappe la terre, la poussiere d'or vole."""
    depart()
    L = [([(34, 0, 66), (27, 0, 40), (18, 0, 18), (8, 0, 2), (2, 0, -6)], [13.0, 10.0, 7.6, 7.2, 8.6]), ([(4, 4, -4), (12, 8, -8), (15, 8, -14)], [4.2, 3.0, 1.6])]
    o = [silhouette(L, "poil_i", 3.0, .8, 22000, ((-60, -26, -60), (60, 26, 80)))]
    for y, dx in ((-7.4, 0), (7.4, 0)):                                             # deux onglons
        v = Vol((-46, -20, -46), (34, 20, 18), .7)
        w = v.new()
        w.add(limb([(4 + dx, y * .9, -2), (-6 + dx, y, -13), (-22 + dx, y * .92, -27)], [7.6, 8.2, 4.4]), 1.0)
        n = unit(A3(.62, 0, 1))
        D = np.maximum(w.D, -(v.X * n[0] + v.Z * n[2]) - 27.5)
        o.append(v.mesh(D.astype(np.float32), M["ongle"], 12000))
    g = np.random.default_rng(4)
    for i in range(70):                                                            # fanons : le poil deborde sur la corne
        a = i / 46 * 2 * PI
        c = A3(3.5 + math.cos(a) * 8.6 * .8, math.sin(a) * 9.6, -5 + math.cos(a) * 5.5)
        d = A3(math.cos(a) * .5 + .15, math.sin(a) * .5, -.30) + g.normal(size=3) * .12
        l = g.uniform(10, 19) * (1.25 if math.cos(a) > .2 else .85)
        o.append(tu([c, c + d * l * .5 + (0, 0, 1), c + d * l + (l * .22, 0, -l * .30)], [2.1, 1.7, .1], 5, "poil_s" if i % 3 else "poil_i", 7))
    a = np.linspace(0, 2 * PI, 41)
    e = unit(A3(10, 0, 16))
    f = A3(-e[2], 0, e[0])
    for q, r in ((8.0, 10.0), (12.5, 9.8)):                                         # bracelet d'or
        c = A3(6.0, 0, -1.0) + e * q
        o.append(tu(np.array([c + f * math.cos(x) * r + A3(0, 1, 0) * math.sin(x) * r for x in a]), 1.7, 8, "or_"))
    o += [q for q in C_.cabochon(tuple(A3(6.0, 0, -1.0) + e * 10.2 + (0, -11.0, 0) - f * -1.0), 3.6, 3.6, "seve_i", "or_", (0, -1, 0), 2.0, 18, 1.0)]
    pose(o, (0, 0, 0), (0, 0, 34), 1.0)
    pose(o, (6, 0, 1), (6, 0, 0), 1.08)
    vue(56, 34)
    lampe(1.15)
    im = photo(o)
    T = Toile()
    fond(T, (.018, .008, .004), (.100, .046, .018), (.90, .46, .10), (-.35, -.55), 1.35, .85, 6, (24,))
    c = np.array((-.42, -.52))
    m = sstep(.05, -.75, Y + .10 * bruit(X * 3, Y * 3, 3, 2)) * sstep(-1.3, .1, X + .3)
    fumee(T, m, (.10, .040, .012), (.95, .58, .22), 4, 2.4, (-.4, 1), .85, 1.1)
    vitesse(T, [([(1.05, y + .50), (.45, y + .20), (x, y)], w) for x, y, w in ((-.10, .62, .012), (.05, .40, .016), (.30, .16, .014), (.42, -.06, .012), (-.30, .82, .008), (.55, -.28, .010))], (2.0, 1.20, .42), .85)
    sujet(T, im, (2.4, 1.5, .6), (2.8, 1.7, .7), 1.35, .9, 1.35)
    feu(T, langues(c, 168, 7, .62, .055, .30, 3, .20) + langues(c + (.16, -.06), 14, 7, .58, .050, .28, 5, .20), OR, 4, .05, .95, 2.6, .5, .4, .9)
    eclat(T, c, SEVE, .26, .9, ((168, .55), (12, .55), (95, .20)), .022)
    etincelles(T, 48, tuple(c), 1.2, OR, 6, 120, .9, .0065, .10, 2.3)
    fini(T, "p65_P")


def a0():
    """Fauchage : la lance de chene fait un tour complet, un croissant de seve la suit."""
    depart()
    o = au_plan(montre_seule(C_.lance_()))
    autour(o, (62, 0, 0), (0, -38, 0), .66, (4, 0, 2))
    vue(56, 34)
    lampe(1.2)
    im = photo(o)
    T = Toile()
    c = np.array((-.02, -.02))
    fond(T, (.003, .014, .006), (.012, .070, .026), (.10, .60, .14), tuple(c), 1.25, .9, 4, "spirale", 1.5)
    arc(T, tuple(c), .97, -150, 42, .46, SEVE, .96, 0, 3, 1.0, 1.7, .95, .9)
    arc(T, tuple(c), .97, 30, 222, .40, SEVE, .96, 0, 5, .85, 1.5, .9, .9)
    sujet(T, im, (1.2, 2.6, .7), (2.8, 2.0, .8), 1.40, .95, 1.35)
    arc(T, tuple(c), .98, -40, 44, .13, SEVE, .96, 0, 8, 1.0, 2.6, .9, .5)
    tete = u_(38) * .93
    eclat(T, tete, SEVE, .24, .9, ((130, .42), (-50, .42), (38, .25)), .020)
    etincelles(T, 46, tuple(c), 1.15, SEVE, 7, 120, 1.6, .006, .09, 2.2, .6)
    fini(T, "p65_0")


def a1():
    """Aura de seve : un coeur de seve rouge serre dans des racines, les feuilles repartent."""
    depart()
    v = Vol((-32, -26, -38), (32, 26, 38), .7)
    P = I.coeur_2d(1.72, 80)
    d = poly(v, P + (0, 2.0))
    r = np.hypot(v.X / 28, (v.Z - 3) / 27)
    D = np.maximum(d, np.abs(v.Y) - 17 * np.sqrt(np.clip(1.06 - r ** 2, .0, 1)))
    ob = v.mesh(flou3(D), M["seve_r"], 40000)
    o, R = [ob], []
    g = np.random.default_rng(9)
    for i in range(7):                                                             # racines qui montent autour du coeur
        a0_ = i * 2 * PI / 7 + .3
        t = np.linspace(0, 1, 9)
        z = -50 + 92 * t
        rr = np.interp(t, [0, .18, .45, .72, 1], [7, 17, 33, 34, 20])
        a = a0_ + (1.5 + .2 * (i % 2)) * t
        R.append(tu(np.stack([np.cos(a) * rr, np.sin(a) * rr * .72, z + 0 * a], 1) + g.normal(size=(9, 3)) * .7, [6.0, 5.2, 4.4, 3.6, 2.8, 2.0, .3], 9, "racine_i", 40))
    for i, (x, z, a) in enumerate(((-22, 44, 130), (4, 48, 92), (24, 42, 52), (-34, 30, 160), (36, 26, 22))):
        q = u_(a)
        R += [C_.net(w, 30) for w in C_.feuille65((x * .8, -9, z * .82), unit(A3(q[0], -.1, q[1])), (0, -1, .1), 19, "feuille", "or_")]
    vue(56, 34)
    lampe(1.0)
    point((0, 0, 0), (1, .16, .12), 26, 10)
    io, ir = photo(o), photo(R)
    T = Toile()
    fond(T, (.012, .003, .005), (.060, .010, .014), (.50, .045, .050), (0, .02), 1.2, .8, 8, "rayons")
    rayons(T, (0, .02), (1.8, .30, .22), 1.4, 5, 6, 1.2)
    anneau(T, (0, .0), .93, .050, (1.1, .26, .20), 1.0, 1.0, 4, .4)
    a_ = flou(np.minimum(ir.a, 1), 1)
    sujet(T, io, (2.8, .7, .5), (2.8, .9, .6), 1.15, .7, 1.1)
    sujet(T, ir, (2.4, .9, .5), (2.4, 1.4, .8), 1.30, .8, 1.35)
    T.ajoute(flou(io.a, 16) * .34, (1.25, .14, .10))
    halo(T, (-.13, .16), .10, (2.4, 3, 1.4), .8, 1.7)
    etincelles(T, 44, (0, -.1), 1.1, SANG, 8, 90, .9, .0065, .05, 2.2, .45)
    fini(T, "p65_1")


def flou3(D):
    """Adoucit un champ : arrondit les aretes du coeur."""
    D = np.broadcast_to(D, D.shape).astype(np.float32).copy()
    for _ in range(3):
        for ax in range(3):
            D = (np.roll(D, 1, ax) + D * 2 + np.roll(D, -1, ax)) / 4
    return D


def a2():
    """Charge : le roi cerf, de face, tete baissee, ses bois en avant."""
    depart()
    v, T0 = C_.tete_cerf()
    o = list(T0)
    for s in (1, -1):
        o += [q for q in C_.ramure(s) if q.data.materials[0].name.split(".")[0] not in ("ruban", "rubanc", "fil", "laiton")]
    g = np.random.default_rng(6)
    for i in range(34):                                                            # collier de poil
        a = i / 34 * 2 * PI
        p_ = C_.E0 + A3(math.sin(a) * 7.0, 5 + 2 * g.random(), -7 + math.cos(a) * 6.5)
        d = A3(math.sin(a), .25, math.cos(a) - .35)
        o.append(tu([p_, p_ + d * 5, p_ + d * g.uniform(9, 13) - (0, 0, 2)], [2.2, 1.8, .1], 5, "poil_i" if i % 3 else "poil_s", 7))
    montre_seule(o)
    e0 = np.asarray(C_.E0, float)
    autour(o, tuple(e0 + (0, 0, 14)), (-20, 0, 0), 1.18, (0, 0, -4))
    vue(56, 24)
    lumiere((1, .92, .74), 2.7, (1, .55, .12), 9, (1, .70, .22), 9, (.13, .10, .07))
    im = photo(o)
    T = Toile()
    c = (.0, -.18)
    fond(T, (.030, .010, .002), (.17, .062, .010), (1.25, .60, .070), c, 1.5, .85, 3, "rayons")
    rayons(T, c, (2.6, 1.35, .22), 1.6, 4, 6, 1.4)
    for k_, r in ((1.0, .95), (.7, .72)):
        anneau(T, c, r, .045, (1, .66, .20), .92, .9 * k_, 4, .5)
    sujet(T, im, (3.0, 1.7, .5), (3.0, 1.9, .6), 1.55, .95, 1.3)
    vitesse(T, [([u_(a) * 1.35, u_(a) * r1 * 1.15, u_(a) * r1], w) for a, r1, w in ((205, .74, .016), (222, .80, .012), (-24, .74, .016), (-42, .80, .012), (248, .86, .010), (-68, .86, .010), (172, .86, .010), (8, .86, .010))], (2.6, 1.6, .5), .9)
    etincelles(T, 50, c, 1.25, OR, 5, None, .5, .0065, .10, 2.3, .5)
    fini(T, "p65_2")


def cerf_saut():
    """Cerf en plein bond, de profil, vers la gauche."""
    L = [([(20, 0, -2), (6, 0, 2), (-10, 0, 5), (-18, 0, 9)], [9.6, 9.0, 10.4, 8.0]), ([(-17, 0, 10), (-25, 0, 20), (-30, 0, 29)], [7.6, 5.6, 4.4]),
         ([(-30, 0, 31), (-38, 0, 29), (-45, 0, 25.5)], [4.8, 3.4, 2.1]),
         ([(-14, -4, 0), (-27, -5, -5), (-34, -5, -15), (-25, -5, -23)], [5.6, 3.8, 2.4, 1.8]), ([(-12, 4, -1), (-29, 6, -1), (-41, 6, -7), (-35, 6, -17)], [5.2, 3.6, 2.3, 1.7]),
         ([(20, -4, -5), (30, -6, -14), (41, -6, -15), (53, -6, -27)], [7.4, 4.6, 2.6, 1.8]), ([(19, 4, -6), (24, 6, -18), (36, 6, -23), (45, 6, -36)], [7.0, 4.4, 2.5, 1.8]),
         ([(28, 0, 2), (33, 0, 6)], [2.6, 1.2]), ([(-27, -3, 32), (-20, -6, 35)], [1.9, .6])]
    o = [silhouette(L, "esprit", 2.0, .7, 26000, ((-64, -22, -46), (64, 22, 50)))]
    for s, dx in ((-1, 0), (1, 5)):
        y = s * 3.0
        o.append(tu([(-28 + dx * .4, y, 34), (-20 + dx, y * 2.4, 41), (-13 + dx, y * 3.0, 50), (-17 + dx, y * 3.0, 62)], [2.3, 2.0, 1.6, .2], 7, "esprit", 24))
        for a, b in (((-24, 38), (-34, 47)), ((-17, 45), (-26, 57)), ((-13.5, 50), (-4, 58))):
            o.append(tu([(a[0] + dx, y * 2.4, a[1]), ((a[0] + b[0]) / 2 + dx - 2, y * 3, (a[1] + b[1]) / 2 - 1), (b[0] + dx, y * 3, b[1])], [1.7, 1.4, .15], 6, "esprit", 10))
    return o


def a3():
    """Harde fantome : trois cerfs d'esprit bondissent ensemble."""
    depart()
    o = cerf_saut()
    pose(o, (3, 0, -10), (0, -4, 0), .98)
    vue(56, 34)
    lampe(1.0, True)
    im = photo(o)
    T = Toile()
    fond(T, (.002, .006, .014), (.008, .034, .050), (.05, .36, .38), (.1, .0), 1.3, .9, 5, (8,))
    halo(T, (.34, .52), .46, (.55, 1.25, 1.15), .7, 2.2)
    for k_, dx, dy, op in ((.56, .46, .40, .55), (.68, -.44, .24, .70)):                 # deux compagnons derriere
        j_ = transforme(im, k_, dx, dy)
        T.ajoute(flou(j_.a, 14) * .5 * op, (.10, .60, .60))
        sujet(T, j_, (.6, 1.8, 1.7), (.6, 1.8, 1.7), .60, .5, 1.0, o=op)
    L = []
    g = np.random.default_rng(5)
    for i, (x, z, l, w) in enumerate(((30, 2, .85, .10), (24, -8, .90, .12), (50, -26, .55, .06), (44, -36, .60, .055), (-6, 14, 1.1, .08), (-14, 36, .9, .05), (4, -2, 1.1, .10))):
        q = proj([(x, 0, z - 8)])[0]
        L.append(([q, q + (l * .35, .06 + g.normal() * .04), q + (l * .7, -.03), q + (l, .09)], [w * .6, w, w * .6, .004]))
    feu(T, L, SPECTRE, 6, .06, .62, 2.4, .5, .6, .75)
    sujet(T, im, (.9, 2.4, 2.2), (1.2, 2.6, 2.3), 1.20, .85, 1.15)
    m = sstep(-.45, -.95, Y + .12 * bruit(X * 2, Y * 2, 3, 6)) * .95
    fumee(T, m, (.004, .030, .040), (.22, .72, .68), 7, 2.2, (0, 1), .8, 1.0)
    halo(T, proj([(-38, -3, 21)])[0], .06, (2.4, 3, 2.8), 1.1, 1.7)
    etincelles(T, 46, (.1, 0), 1.2, SPECTRE, 6, 10, .5, .006, .10, 2.2, .2)
    fini(T, "p65_3")


if __name__ == "__main__":
    lancer(dict(zip("P0123", (p, a0, a1, a2, a3))), 65, "sorts_p65")
