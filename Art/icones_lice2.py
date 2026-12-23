"""Icones de la Lice, seconde partie : la bibliotheque commune (lumieres de chaque rang, mains, silhouettes, petits objets) puis astre, reliques, eclats, decrets et l'affiche.

Ne se lance pas : c'est icones_lice.py qui l'appelle. Reperes : camera en -Y, X vers la droite, Z vers le haut ; a la distance de l'origine, le cadre va de -L a +L.
"""
import math
import os
import sys

import numpy as np

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import icones_lotA as LA                                                                # noqa: E402
import icones_lotD as LD                                                                # noqa: E402
import icones_terres as TE                                                              # noqa: E402
from icones_lotA import *                                                               # noqa: E402,F403
from icones_lotD import argente, bords_buste, boulon, bague_plate, brume, buste, dore, engrenage, etoffe_, feuille_v, ferre, gouttes, grav, lumi, matiere, mesh_bande, miroir, ombrage, pierre_, pique, poussiere, ruban, vers       # noqa: E402
from icones_terres import au_sol, bobinage, bol, bouchon, brins, bulles, corde, disque, drap, ecorce, enchaine, etoile8, fiole, grandit, melange, multitude, peint_, penne, repere, rondin, tas, teins, tours, voile_       # noqa: E402
from sdf import bead, box, ell, limb, mir, plate, smax, smin                            # noqa: E402
from units import hairs, horn                                                           # noqa: E402

rg = np.random.default_rng
V3 = lambda *p: np.array(p, float)
cuir_ = getattr(LD, "cuir\u00e9")
DESSINS = {}


def cle(nom):
    """Range une fonction de dessin sous sa cle."""
    def f(g):
        DESSINS[nom] = g
        return g
    return f


# ================================================================== Lumiere et fond de chaque rang
def fil2d(T, pts, w, c, seed=0, n=70, op=1.0, tors=2.3, ombre=.5):
    """Fil peint : torsade, volume, petite ombre portee."""
    P = np.asarray(pts, float)
    I, t, s = trait(P, w if hasattr(w, "__len__") else [w, w], n)
    q = spline(np.c_[P, np.zeros(len(P))], 60)
    l = np.linalg.norm(np.diff(q, axis=0), axis=1).sum()
    tw = .5 + .5 * np.sin((t * l / (np.max(w) * tors) + s * .55) * 2 * PI)
    z = np.sqrt(np.clip(1 - s * s, 0, 1))
    a = sstep(0, .22, I)
    if ombre:
        T.assombrit(flou(a, 5) * ombre * (1 - a))
    T.couvre(np.asarray(c, float) * ((.16 + .84 * z) * (.45 + .75 * tw))[..., None], a * op)


def eclat_(T, p, r, a=0.0, coul=(1.5, 1.2, 2.2), k=1.0, fin=.34):
    """Eclat d'etoile : losange a quatre facettes, une claire, une sombre."""
    q = math.radians(a)
    x, y = X - p[0], Y - p[1]
    u, v = (x * math.cos(q) + y * math.sin(q)) / r, (-x * math.sin(q) + y * math.cos(q)) / (r * fin)
    d = 1 - np.abs(u) - np.abs(v)
    f = np.where(v > 0, np.where(u > 0, 1.0, .62), np.where(u > 0, .42, .24)) + .9 * np.exp(-(v / .10) ** 2)
    T.ajoute(flou(np.clip(d, 0, 1), 7) * .35 * k, coul)
    T.couvre(np.asarray(coul) * (f * k)[..., None], sstep(0, .06, d))


def poudre_(T, m, coul, seed=0, ech=2.2, op=.8, ombre=.35):
    """Poussiere, brume : m = densite voulue (S, S) ; bords fondus, volumes doux eclaires d'en haut a gauche."""
    wx, wy = bruit(X * ech, Y * ech, 3, seed + 1) * .22, bruit(X * ech, Y * ech, 3, seed + 2) * .22
    f = .5 + .75 * bruit((X + wx) * ech * 1.5, (Y + wy) * ech * 1.5, 5, seed)
    g = flou(f, 6)
    l = np.clip(.62 + (np.gradient(g, axis=1) * .6 - np.gradient(g, axis=0) * .8) * S * .16 * ech * .5, ombre, 1.25)
    a = np.clip(m * (.35 + 1.1 * f), 0, 1)
    T.couvre(np.asarray(coul, float) * (l * (.7 + .5 * f))[..., None], a * op)


def f_lin(T, seed, foyer, c, k):
    c = np.asarray(c if c is not None else (.30, .40, .56), float)
    fond(T, tuple(c * .030 + .004), tuple(c * .21), tuple(c * 1.05 * k), foyer, 1.0, .82, seed, (rg(seed).uniform(20, 60),), brosse=7)
    u, v = X + .02 * bruit(X * 2, Y * 2, 2, seed), Y + .02 * bruit(X * 2, Y * 2, 2, seed + 1)
    T.C = T.C * (1 + .13 * np.sin(u * 105) * np.sin(v * 105) + .16 * bruit(u * 46, v * 3, 2, seed + 5) + .16 * bruit(u * 3, v * 46, 2, seed + 6))[..., None]           # la toile
    T.C *= (1 - .55 * sstep(.1, -1.1, Y))[..., None]


def f_soie(T, seed, foyer, c, k):
    c = np.asarray(c if c is not None else (.82, .34, .075), float)
    fond(T, tuple(c * .022 + .003), tuple(c * .15), tuple(c * .95 * k), foyer, 1.0, .82, seed, "vague", brosse=7)
    a = math.radians(rg(seed).uniform(20, 70))
    u = X * math.cos(a) + Y * math.sin(a) + .34 * bruit(X * 1.1, Y * 1.1, 2, seed + 3)
    f = .5 + .5 * np.sin(u * 7.5 + 2.2 * bruit(X * .8, Y * .8, 2, seed + 4))
    T.C = T.C * (.55 + .95 * f ** 2.2)[..., None] + (f ** 14 * .10 * np.exp(-(np.hypot(X - foyer[0], Y - foyer[1]) / 1.0) ** 2))[..., None] * c * 2.2          # les plis de la soie
    T.C *= (1 - .55 * sstep(.1, -1.1, Y))[..., None]


def f_astre(T, seed, foyer, c, k):
    c = np.asarray(c if c is not None else (.62, .40, 1.0), float)
    fond(T, tuple(c * .040 + .004), tuple(c * .30), tuple(c * 1.10 * k), foyer, 1.0, .92, seed, "rayons", brosse=6)
    rayons(T, foyer, tuple(c * 1.3 + 1.0), .60 * k, seed + 2, 5.5, 1.15)
    halo(T, foyer, .70, tuple(c * .8 + .40), .45 * k, 1.7)
    g = rg(seed)
    for i in range(9):                                      # eclats d'etoile, en couronne
        a = 2 * PI * (i + g.uniform(-.3, .3)) / 9
        p = np.asarray(foyer) + np.array((math.cos(a), math.sin(a))) * g.uniform(.72, 1.12)
        eclat_(T, p, g.uniform(.045, .13), math.degrees(a) + g.normal() * 14, tuple(c * .9 + .75), g.uniform(.55, 1.0))
    T.C *= (1 - .32 * sstep(.0, -1.1, Y))[..., None]


def f_relique(T, seed, foyer, c, k):
    c = np.asarray(c if c is not None else (.14, .30, .95), float)
    fond(T, tuple(c * .010 + .0015), tuple(c * .062 + .001), tuple(c * .50 * k), foyer, 1.0, .74, seed, "vague", brosse=7)
    anneau(T, foyer, .84, .012, tuple(c * .8 + .35), 1.0, .34 * k, seed, .8)
    g = rg(seed)
    for i in range(46):                                     # nuit etoilee
        p = g.uniform(-1, 1, 2)
        halo(T, p, g.uniform(.004, .011), (1.6, 1.8, 2.4), g.uniform(.3, 1.2), 1.8)
    T.C *= (1 - .50 * sstep(.0, -1.1, Y))[..., None]


def f_forge(T, seed, foyer, c, k):
    c = np.asarray(c if c is not None else (.34, .36, .42), float)
    fond(T, tuple(c * .030 + .003), tuple(c * .17), tuple(c * .62 * k), foyer, 1.0, .78, seed, "vague", brosse=8)
    g = rg(seed)
    T.C *= (1 - .55 * sstep(.2, -.9, Y))[..., None]
    halo(T, (g.uniform(-.2, .2), -1.12), .95, (1.5, .42, .06), .95, 1.7, .52)                       # la braise, sous l'objet
    etincelles(T, 16, (0, -.95), 1.2, FEU, seed + 4, 90, .55, .0045, .03, 1.7, .1)


def f_scene(T, seed, foyer, c, k):
    c = np.asarray(c if c is not None else (.3, .3, .5), float)
    fond(T, tuple(c * .02 + .002), tuple(c * .16), tuple(c * .9 * k), foyer, 1.0, .9, seed, "vague", brosse=7)


EXPO = .76                                                  # reglage commun : garder la couleur des matieres
FAM = {
    "lin": dict(f=f_lin, l=dict(cle=(.92, .96, 1), kc=3.7, g=(.72, .84, 1), kg=7, d=(.55, .72, 1), kd=8, amb=(.135, .155, .195)), lg=(1.35, 1.65, 2.05), ld=(1.0, 1.4, 2.0), expo=1.42),
    "soie": dict(f=f_soie, l=dict(cle=(1, .87, .66), kc=4.0, g=(1, .56, .20), kg=9, d=(1, .76, .42), kd=7, amb=(.145, .105, .080)), lg=(2.4, 1.35, .55), ld=(2.2, 1.6, .85), expo=1.42),
    "astre": dict(f=f_astre, l=dict(cle=(1, .97, 1), kc=4.0, g=(.74, .52, 1), kg=10, d=(.86, .74, 1), kd=10, amb=(.115, .090, .165)), lg=(1.9, 1.45, 2.8), ld=(2.2, 1.9, 2.8), expo=1.42),
    "relique": dict(f=f_relique, l=dict(cle=(1, .97, .92), kc=3.8, g=(.42, .60, 1), kg=11, d=(.34, .54, 1), kd=11, amb=(.070, .085, .140)), lg=(.9, 1.5, 2.8), ld=(.8, 1.4, 2.8), expo=1.45),
    "forge": dict(f=f_forge, l=dict(cle=(1, .96, .90), kc=3.8, g=(1, .56, .24), kg=8, d=(.62, .80, 1), kd=8, amb=(.110, .110, .125)), lg=(2.2, 1.25, .60), ld=(1.3, 1.65, 2.1), expo=1.45),
    "scene": dict(f=f_scene, l=dict(cle=(1, .95, .88), kc=3.8, g=(.6, .7, 1), kg=8, d=(1, .7, .4), kd=8, amb=(.110, .110, .135)), lg=(1.3, 1.5, 2.1), ld=(2.2, 1.5, .9), expo=1.45)}


def signe_(nom, o, fam, seed=0, foyer=(0, .05), c=None, k=1.0, av=None, ap=None, ombre=.85, expo=None, detail=1.15, spp=64, vrai=False, sat=1.12, omb=(-55, .28), dc=(-.45, -.62, .70), lum=None, fin=None, kgl=1.0, kdl=1.0, lg=None, ld=None, bas=None):
    """Eclaire, photographie, peint le fond du rang, pose le sujet, signe."""
    F = FAM[fam]
    L = {**F["l"], **(lum or {})}
    lumiere(dc=dc, bas=bas, **L)
    im = (photo_v if vrai else photo)(o, spp)
    if omb:
        ombrage(im, *omb)
    T = Toile()
    F["f"](T, seed, foyer, c, k)
    if av:
        av(T)
    sujet(T, im, lg or F["lg"], ld or F["ld"], (expo or F["expo"]) * EXPO, ombre, detail, kgl * .80, kdl * .80, 1.0, sat)
    if ap:
        ap(T)
    fini(T, "E_" + nom, **(fin or {}))
    return im


# ================================================================== Petits objets
def aiguille(L=110, r=2.4, mat="acier", chas=22, plat=.55, e=1.7):
    """Aiguille le long de Z, pointe en haut (z = L), chas en bas (z = 0)."""
    v = Vol((-r * 3, -r * 2, -r * 2), (r * 3, r * 2, chas + 3), max(.22, r * .13))
    v.add(limb([(0, 0, r), (0, 0, chas * .45), (0, 0, chas + 2)], [r * 1.05, r * e, r * 1.08], 20, ((0, 1, 0), plat)))
    k = np.clip((v.Z - chas * .22) / (chas * .50), 0, 1)     # le chas, perce de part en part
    v.D = smax(v.D, B(v, -(np.sqrt(v.X ** 2 + (v.Z - chas * (.22 + .50 * k)) ** 2) - r * (.62 + .22 * k))), .3)
    z = np.linspace(chas, L, 60)
    t = (z - chas) / (L - chas)
    return [v.mesh(v.D, M[mat], 16000), tu(np.c_[0 * z, 0 * z, z], np.maximum(r * 1.08 * np.minimum(1, (1 - t) * 3.2) ** .7, .05), 20, mat)]


def bobine(h=26, R=17, bois_="wood", fil_="fil", r=1.1, couches=2, seed=0, noyau=8.0, ventre=6.0):
    """Bobine de bois le long de Z, centree : deux joues tournees et le fil."""
    o = []
    for s in (1, -1):
        p = [(.01, 0), (R * .90, 0), (R, h * .035), (R, h * .13), (R * .86, h * .19), (noyau, h * .22), (.01, h * .22)]
        o.append(place(lathe(p, 60, M[bois_]), (0, 0, s * h * .78), (0 if s > 0 else 180, 0, 0)))
        o.append(place(lathe([(R * .26, -.6), (R * .40, 0), (R * .40, .8), (R * .20, .9), (R * .18, -1.5)], 30, M[bois_], cap=False), (0, 0, s * h * 1.0), (0 if s > 0 else 180, 0, 0)))
    o += bobinage(lambda z: noyau + ventre * math.cos(z / h * 1.35), -h * .74, h * .74, r, fil_, couches, seed)
    return o


def piece_(R=10, e=1.3, mat="or_", motif=0):
    """Piece de monnaie, face vers -Y : listel, un signe en relief."""
    o = [place(lathe([(.01, -e), (R * .97, -e), (R, -e * .5), (R, e * .5), (R * .97, e), (R * .84, e), (R * .80, e * .55), (.01, e * .55)], 60, M[mat]), (0, 0, 0), (90, 0, 0))]
    if motif == 0:                                          # une aiguille et son fil
        s = place(etoile8(R * .58, e * .7, mat, 1200), (0, -e * .7, 0))
        o.append(s)
    else:
        o.append(place(rond(R * .42, R * .09, mat, (0, 0, 0), (90, 0, 0), 0, 300, 40, 8), (0, -e * .8, 0)))
        o.append(tu([(0, -e * .9, -R * .55), (0, -e * .9, R * .55)], R * .09, 8, mat))
    return o


def bouton_(R=36, e=4.5, mat="nacre", trous_=4, creux=.62):
    """Bouton rond a quatre trous, face vers -Y. Rend l'objet et les centres des trous."""
    v = Vol((-R - 2, -e * 2.2, -R - 2), (R + 2, e * 2, R + 2), R / 70)
    q = np.sqrt(v.X ** 2 + v.Z ** 2)
    h = np.interp(q, [0, R * creux * .8, R * creux, R * .80, R * .93, R], [e * .35, e * .55, e * .95, e * 1.35, e * 1.1, e * .3])
    D = np.maximum(np.maximum(-v.Y - h, v.Y - e * .6), q - R)
    C = [(R * .20 * a, R * .20 * b) for a, b in (((1, 1), (-1, 1), (-1, -1), (1, -1)) if trous_ == 4 else ((1.2, 0), (-1.2, 0)))]
    for x, z in C:
        D = smax(D, -(np.sqrt((v.X - x) ** 2 + (v.Z - z) ** 2) - R * .098), 1.2)
    return v.mesh(np.broadcast_to(D, v.n).astype(np.float32), M[mat], 60000), C


def goutte_(r, h, mat, seg=60):
    return LD.larme(r, h, mat, seg)


# ================================================================== Mains
DOIGTS = [(V3(8.8, 0, 10.5), 7, (12.5, 8.6, 7.0), (5.0, 4.7, 4.3, 3.5)), (V3(2.6, -.4, 12.2), 1, (14.0, 9.6, 7.6), (5.1, 4.8, 4.4, 3.6)),
          (V3(-3.7, -.2, 11.2), -6, (13.0, 9.0, 7.2), (4.9, 4.6, 4.2, 3.4)), (V3(-9.4, .2, 7.6), -15, (10.0, 7.0, 6.0), (4.4, 4.1, 3.7, 3.0))]
POUCE_O = np.array([(8, -1, -8), (17.5, -4, -3), (24.5, -6, 5), (29.0, -6.5, 13)], float)
POUCE_F = np.array([(9, -4, -7), (16, -11, -1), (12, -19.0, 5), (2.5, -21.5, 7.5)], float)


def articule(plis, ecart=1.0):
    """Articulations des quatre doigts : plis = (a1, a2, a3[, ecart en degres]) par doigt. La paume regarde -Y, les doigts montent, le pouce est a droite."""
    L = []
    for (b, s, l, r), p in zip(DOIGTS, plis):
        s = math.radians(s * ecart + (p[3] if len(p) > 3 else 0))
        u, a, P = V3(math.sin(s), 0, math.cos(s)), 0.0, [b.copy()]
        for k in range(3):
            a += math.radians(p[k])
            P.append(P[-1] + l[k] * (u * math.cos(a) + V3(0, -math.sin(a), 0)))
        L.append(np.array(P))
    return L


def dense(P, m=5):
    """Ligne brisee aux coins a peine arrondis."""
    out = [P[0]]
    for a, b in zip(P, P[1:]):
        out += [a + (b - a) * t for t in np.linspace(0, 1, m + 1)[1:]]
    return np.array(out)


OUVERTE = ((6, 6, 5), (3, 6, 5), (5, 7, 6), (8, 8, 6))
MOLLE = ((14, 22, 16), (20, 26, 20), (26, 30, 22), (32, 32, 24))
GRIFFE = ((18, 48, 38), (14, 50, 40), (20, 50, 40), (26, 48, 38))
PRISE = ((56, 72, 46), (58, 74, 46), (60, 74, 46), (62, 74, 46))
POING = ((78, 98, 62), (80, 98, 62), (82, 98, 62), (84, 96, 60))


def main_(plis=OUVERTE, pouce=0.0, ecart=1.0, mat="gant", genre="cuir", mat2=None, fil_="fil", poignet=-24, pas=.45, bruit_=.45, faces=60000, seed=3, larg=1.0, ongle=None):
    """Main sculptee. genre : cuir (coutures), peau (ongles), laine (mailles), fer (gantelet), brut. Rend les objets, les articulations, le volume et son champ."""
    DO = articule(plis, ecart)
    PO = np.asarray(pouce, float) if hasattr(pouce, "__len__") else POUCE_O + (POUCE_F - POUCE_O) * pouce
    A = np.concatenate(DO + [PO])
    v = Vol(np.minimum(A.min(0) - 7, (-18, -10, poignet - 1)), np.maximum(A.max(0) + 7, (17, 10, 18)), pas)
    v.add(box((0, 0, 0), (12.0, 4.6, 11.5), 4.5))
    v.add(ell((1, 1.0, 4), (13.5, 6.2, 11)), 3)
    v.add(ell((8.0, -2.6, -4), (6.6, 6.0, 9.0)), 3)         # le gras du pouce, le bord de la main
    v.add(ell((-8.0, -2.2, -2), (5.2, 5.4, 10.0)), 3)
    k_ = 1.6 if genre != "fer" else .8
    for P, (_, _, _, r) in zip(DO, DOIGTS):
        v.add(limb(dense(P, 3), np.interp(np.linspace(0, 1, 10), (0, .42, .72, 1), r) * larg, 28), k_)
    v.add(limb(PO, np.array([6.6, 5.6, 4.9, 3.9]) * larg, 26), 3)
    v.add(limb([(0, 0, -8), (0, 0, poignet)], [10.4, 8.8], 10, ((0, 1, 0), .76)), 4)
    D = v.D + (bruit_v(v, 6, bruit_, seed) if bruit_ else 0)
    if genre in ("cuir", "peau", "brut"):
        for P in DO + [PO]:                                 # plis aux jointures
            for i in (1, 2):
                t = P[i + 1] - P[i - 1]
                t = t / np.linalg.norm(t)
                q2 = (v.X - P[i][0]) ** 2 + (v.Y - P[i][1]) ** 2 + (v.Z - P[i][2]) ** 2
                u = (v.X - P[i][0]) * t[0] + (v.Y - P[i][1]) * t[1] + (v.Z - P[i][2]) * t[2]
                D = D + (.40 if genre != "peau" else .24) * np.exp(-(q2 / 49) ** 2) * np.cos(np.clip(u / 1.25, -7.8, 7.8)) * np.exp(-(u / 3.4) ** 2)
        for a, b, c_ in (((-10, -7, 6), (0, -6.5, 7.5), (11, -7, 5)), ((11, -8, 2), (3, -7, 0), (-6, -6, -6))):         # lignes de la paume
            S_ = spline([a, b, c_], 14)
            q = np.min([np.hypot(v.X - s[0], v.Z - s[2]) for s in S_], axis=0)
            D = D + .55 * np.exp(-(q / .9) ** 2) * (v.Y < 0)
    D = np.maximum(D, poignet + .5 - v.Z).astype(np.float32)
    o = [v.mesh(D, M[mat], faces)]
    H_ = dict(DO=DO, PO=PO, v=v, D=D)
    if genre == "cuir":
        for P in DO + [PO]:                                 # une couture sur le cote de chaque doigt
            S_ = spline(P, 60)
            T_ = np.gradient(S_, axis=0)
            T_ /= np.linalg.norm(T_, axis=1)[:, None]
            for i in range(14, 54, 4):
                n = np.cross(T_[i], (0, 1, 0))
                n = n / (np.linalg.norm(n) + 1e-6)
                b = np.cross(n, T_[i])
                e = np.interp(i / 60, (0, 1), (5.0, 3.7)) * larg
                c = [S_[j_] + (n * .62 + b * .78 * (1 if b[1] < 0 else -1)) * e for j_ in (i, i + 1, i + 2)]
                o.append(tu([c[0], c[1] + (0, -.1, 0), c[2]], [.25, .45, .25], 5, fil_, 5))
    if genre == "peau":
        for P, (_, _, _, r) in list(zip(DO, DOIGTS)) + [(PO, (0, 0, 0, (6, 5, 5, 4)))]:                # ongles, du cote du dos
            d = P[-1] - P[-2]
            d /= np.linalg.norm(d)
            n = np.cross(np.cross(d, P[-2] - P[-3]), d)
            n = -n / (np.linalg.norm(n) + 1e-6) if np.linalg.norm(n) > 1e-6 else V3(0, 1, 0)
            n = -n if n @ (P[-3] - P[-1]) > .2 and False else n
            w = H.blob((0, 0, 0), (r[3] * .72, 1.0, r[3] * .95), ongle or mat, sub=3)
            x = np.cross(d, n)
            V = getV(w)
            setV(w, V[:, :1] * x + V[:, 1:2] * n + V[:, 2:3] * d + P[-1] + n * r[3] * .72)
            o.append(w)
    if genre == "laine":                                    # mailles en chevrons, le long de chaque doigt
        q = o[0]
        V, N = getV(q).astype(float), getN(q)
        ax = [dense(P, 6) for P in DO + [PO]] + [np.linspace((0, 0, poignet - 4), (0, 0, 10), 24)]
        best, s_, ang = np.full(len(V), 1e9), np.zeros(len(V)), np.zeros(len(V))
        for i, P in enumerate(ax):
            _, n1, b1 = repere(P)
            l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
            d = np.linalg.norm(V[:, None] - P[None], axis=2)
            if i == len(ax) - 1:
                d = d - 6
            j_ = d.argmin(1)
            w = V - P[j_]
            m = d.min(1) < best
            best = np.where(m, d.min(1), best)
            R_ = 5.0 if i < len(ax) - 1 else 11.0
            s_ = np.where(m, l[j_] + (w * np.gradient(P, axis=0)[j_] / np.linalg.norm(np.gradient(P, axis=0), axis=1)[j_][:, None]).sum(1), s_)
            ang = np.where(m, np.arctan2((w * b1[j_]).sum(1), (w * n1[j_]).sum(1)) * R_, ang)
        c = ang / 2.6
        f = np.abs((c % 1) - .5) * 2                        # 0 au creux des colonnes
        h = np.abs(np.sin((s_ / 2.3 + (1 - f) * .55) * PI)) ** .6 * np.sin(np.clip(f, 0, 1) * PI * .5 + .15)
        setV(q, V + N * ((h - .5) * 1.15)[:, None])
        set_col(q, "tint", np.clip(h, 0, 1).astype(np.float32))
    if genre == "fer":
        m2 = mat2 or "or_"
        for f, (P, (_, _, _, r)) in enumerate(list(zip(DO, DOIGTS)) + [(PO, (0, 0, 0, (6.4, 5.8, 5.2, 4.4)))]):
            for i in range(3):                              # phalanges qui se recouvrent
                a, b = P[i], P[i + 1]
                d = b - a
                l = np.linalg.norm(d)
                e = r[i] * larg * 1.02
                o.append(tu([a - d / l * .6, a + d * .05, a + d * .30, a + d * .82, a + d * 1.02], [e * 1.02, e * 1.24, e * 1.10, e * 1.04, e * .84], 16, m2))
                if i:
                    o.append(H.blob(tuple(a), e * 1.14, m2, sub=3))
            o.append(H.blob(tuple(P[-1]), r[3] * larg * 1.06, m2, sub=3))
        for i in range(3):                                  # lames du dos de la main
            z0 = 9.5 - i * 7.6
            E = (D - .9 - .9 * np.clip((v.Z - z0 + 8) / 8, 0, 1)).astype(np.float32)
            o.append(plaque(v, E, -.9, 1.2, np.maximum(np.maximum(v.Z - z0 - .8, z0 - 8.4 - v.Z), .5 - v.Y), m2, 9000, .8))
        E = (D - .8).astype(np.float32)
        o.append(plaque(v, E, -.6, 1.1, np.maximum(np.maximum(v.Z + 12.5, -21.5 - v.Z), -90), m2, 9000, .8))
    return o, H_


def manchette(mat="gant2", z0=-20, z1=-50, r0=11.0, r1=17.0, plis_=6, ep=1.2, bord=None, seed=0, plat=.80, lisere=.8, n=60, m=120, onde=.6):
    """Manchette ou manche evasee : un tronc de cone a plis, ourle."""
    t, a = np.linspace(0, 1, n), np.linspace(0, 2 * PI, m, endpoint=False)
    T_, A_ = np.meshgrid(t, a, indexing="ij")
    R = r0 + (r1 - r0) * T_ ** 1.2 + onde * np.sin(A_ * plis_ + seed) * T_ + onde * .8 * np.sin(T_ * 26 + 2 * np.sin(A_ * 2 + seed)) * sstep(.9, .3, T_)
    R = R + 1.1 * np.exp(-((T_ - .02) / .05) ** 2)
    V = np.stack([np.cos(A_) * R, np.sin(A_) * R * plat, z0 + (z1 - z0) * T_], -1).reshape(-1, 3)
    F = [(i * m + j, i * m + (j + 1) % m, i * m + m + (j + 1) % m, i * m + m + j) for i in range(n - 1) for j in range(m)]
    q = mesh("manche", V, F, M[mat])
    apply_mod(q, "SOLIDIFY", thickness=ep, offset=0)
    o = [q]
    if bord:
        for i in (int(n * .93), n - 1):
            W = V.reshape(n, m, 3)[i]
            o.append(tu(np.concatenate([W, W[:2]]), lisere, 7, bord))
    return o


# ================================================================== Personnages
def homme(J=None, ep=1.0, pas=.8, tete=True, muscle=0.0):
    """Corps d'homme en volume, 180 de haut, pieds en z = 0, face vers -Y. J : articulations a deplacer. Rend le volume et les articulations."""
    Q = dict(bassin=(0, 0, 96), ventre=(0, 0, 112), torse=(0, .5, 132), cou=(0, 1, 152), tete=(0, -1, 167), hd=(-9, 0, 92), gd=(-11, -2, 52), pd=(-12, 2, 9), hg=(9, 0, 92), gg=(11, -2, 52), pg=(12, 2, 9),
             ed=(-19, 1, 145), cd=(-26, 2, 117), md=(-29, -4, 92), eg=(19, 1, 145), cg=(26, 2, 117), mg=(29, -4, 92), od=(0, -1, 0), og=(0, -1, 0))
    Q.update(J or {})
    Q = {k: np.asarray(p, float) for k, p in Q.items()}
    A = np.array([Q[k] for k in Q if k not in ("od", "og")])
    v = Vol(A.min(0) - 20, A.max(0) + 20, pas)
    b = 1 + muscle * .22
    v.add(limb([Q["bassin"], Q["ventre"], Q["torse"], (Q["torse"] + Q["cou"]) / 2], np.array([15, 14, 18.5, 13]) * b, 16, ((0, 1, 0), .70)))
    v.add(limb([Q["ed"], (Q["ed"] + Q["eg"]) / 2 + (0, 0, 2), Q["eg"]], np.array([8, 10.5, 8]) * b, 14), 7)
    v.add(limb([(Q["torse"] + Q["cou"]) / 2, Q["cou"], Q["tete"]], np.array([9, 6.2, 6.2]) * (1 + muscle * .3), 10), 5)
    for s in "dg":
        v.add(limb([Q["h" + s], (Q["h" + s] * .55 + Q["g" + s] * .45), Q["g" + s], Q["g" + s] * .62 + Q["p" + s] * .38 + (0, 1.5, 0), Q["p" + s]], np.array([10.5, 10, 6.6, 6.9, 4.4]) * b, 26), 5)
        d = Q["o" + s] / np.linalg.norm(Q["o" + s])
        v.add(limb([Q["p" + s] + (0, 0, -3) - d * 4, Q["p" + s] + (0, 0, -5) + d * 8, Q["p" + s] + (0, 0, -6) + d * 17], np.array([5.2, 5.0, 3.6]) * b, 12), 4)
        v.add(limb([Q["e" + s], Q["e" + s] * .5 + Q["c" + s] * .5, Q["c" + s], Q["c" + s] * .6 + Q["m" + s] * .4, Q["m" + s]], np.array([8.2, 6.4, 5.0, 5.4, 3.6]) * b, 24), 4)
        e = Q["m" + s] - Q["c" + s]
        e /= np.linalg.norm(e)
        v.add(ell(Q["m" + s] + e * 5.5, 5.6 * b), 3)
    if tete:
        v.add(ell(Q["tete"], (8.0, 9.6, 11.2)), 3)
        v.add(ell(Q["tete"] + (0, -4, -6), (5.6, 5.6, 5.8)), 3)
    if ep != 1.0:
        v.D = v.D - (ep - 1) * 6
    return v, Q


def toge(prof, plis_=9, amp=(.02, .16), seed=0, ouv=0.0, n=110, m=260, vent=(0, 0), ecr=.72, torsion=.35, dents=.0):
    """Robe, cape ou manteau : (rayon, z) de haut en bas, plis qui s'ouvrent vers le bas. ouv : fente devant, en degres. Rend sommets et faces (grille n x m)."""
    t = np.linspace(0, 1, n)
    zs = np.interp(t, np.linspace(0, 1, len(prof)), [p[1] for p in prof])
    rs = spline([(p[0], 0, 0) for p in prof], n)[:, 0] if len(prof) > 2 else np.interp(t, (0, 1), [p[0] for p in prof])
    a = np.linspace(math.radians(ouv), 2 * PI - math.radians(ouv), m, endpoint=ouv > 0) - PI / 2
    T_, A_ = np.meshgrid(t, a, indexing="ij")
    g = amp[0] + (amp[1] - amp[0]) * T_ ** 1.2
    f = np.sin(A_ * plis_ + torsion * np.sin(T_ * 3 + seed) + .7 * np.sin(A_ * 3 + seed)) + .45 * np.sin(A_ * plis_ * 2.3 + seed * 1.7 + T_ * 2)
    R = rs[:, None] * (1 + g * f * .7)
    x, y = np.cos(A_) * R + vent[0] * T_ ** 2, np.sin(A_) * R * ecr + vent[1] * T_ ** 2
    z = zs[:, None] + dents * T_ ** 8 * np.sin(A_ * 23 + seed) * (1 + np.sin(A_ * 7))
    return np.stack([x, y, np.broadcast_to(z, x.shape)], -1), T_, f


def tisse(G, mat, ferme=True, ep=1.0, C=None, lu=0.0):
    """Maille une grille (n, m, 3) en etoffe."""
    n, m = G.shape[:2]
    F = [(i * m + j, i * m + (j + 1) % m, i * m + m + (j + 1) % m, i * m + m + j) for i in range(n - 1) for j in range(m if ferme else m - 1)]
    q = mesh("etoffe", G.reshape(-1, 3), F, M[mat])
    if C is not None:
        peint_(q, np.asarray(C).reshape(-1, 3), lu)
    if ep:
        apply_mod(q, "SOLIDIFY", thickness=ep, offset=0)
    return q


def encapuche(mat="robe", trou="trou", haut=150, seed=0, h=1.0, bas=34, plis_=9, vent=(0, 0), mains=None, mat_main="peau", penche=(0, 0), lisere=None):
    """Personnage encapuchonne debout, robe jusqu'au sol, face vers -Y."""
    G, T_, f = toge([(15, 138), (21, 124), (18, 104), (20, 78), (26, 46), (bas, 0)], plis_, (.02, .20), seed, 0, vent=vent)
    o = [tisse(G, mat, True, 1.2)]
    x, y = penche
    v = Vol((x - 26, y - 26, 124), (x + 26, y + 26, 186), .7)
    c = V3(x, y, 156)
    v.add(ell(c + (0, 2, 0), (13.5, 15.5, 16.5)))
    v.add(limb([c + (0, 6, 8), c + (0, 14, 14), c + (0, 19, 8)], [9, 5, 1.2], 14), 6)                # la pointe
    v.add(limb([(x * .5 - 17, 1, 136), (x * .6, 0, 141), (x * .5 + 17, 1, 136)], [10, 13, 10], 16, ((0, 1, 0), .8)), 8)
    v.D = v.D + bruit_v(v, 9, 1.3, seed + 2)
    v.sub(ell(c + (0, -11, -1.5), (8.8, 13, 12.0)), 1.5)
    o.append(v.mesh(v.D, M[mat], 30000))
    o.append(H.blob(tuple(c + (0, -1.5, -2)), (9.6, 8.5, 12.4), trou, sub=4))
    if lisere:
        a = np.linspace(0, 2 * PI, 50)
        P = v.onto(v.D, np.c_[c[0] + np.cos(a) * 9.6, 0 * a - 20, c[2] - 1.5 + np.sin(a) * 12.8], (0, -1, 0), .2, 40)
        o.append(tu(P, .8, 7, lisere))
    return o, dict(tete=c)


def colle(o, P, d=(0, -1, 0), off=.3, loin=120):
    """Plaque des points sur un maillage, en venant de l'exterieur (d) ; ce qui le manque reste en place."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    n = len(o.data.polygons)
    A = np.empty(n, np.int32)
    o.data.polygons.foreach_get("loop_total", A)
    I = np.empty(len(o.data.loops), np.int32)
    o.data.loops.foreach_get("vertex_index", I)
    k = np.concatenate([[0], np.cumsum(A)])
    t = BVHTree.FromPolygons([tuple(p) for p in getV(o)], [I[a:b].tolist() for a, b in zip(k, k[1:])])
    d = np.asarray(d, float) / np.linalg.norm(d)
    R = np.asarray(P, float).copy()
    for i, p in enumerate(R):
        h = t.ray_cast(Vector(p + d * loin), Vector(-d))
        if h[0] is not None:
            R[i] = np.array(h[0]) + d * off
    return R


def ciseaux_(ouv, L, mat, fil_, anneau_, w=8.0, R=11.0, e=2.6, courbe=1.0, anses=True):
    """Ciseaux dans le plan (x, z), pivot a l'origine, pointes en haut, ouverts de ouv degres. Rend les objets et les poses des deux branches."""
    o, PO = [], []
    for s in (1, -1):                                       # s = 1 : lame a gauche, anse a droite, devant
        l, P, N, a, b = lamx([(-s * 1.0, -9), (s * 0.5, L * .12), (s * 1.2, L * .5), (s * .2, L * .82), (-s * 1.6, L)], [w * .55, w * .82 if s < 0 else w * .66, w * .74 if s < 0 else w * .50, w * .46 if s < 0 else w * .30, .15],
                             [w * .55, w * .82 if s > 0 else w * .66, w * .74 if s > 0 else w * .50, w * .46 if s > 0 else w * .30, .15], [e, e, e * .85, e * .6, .15], mat, 70)
        q = [l]
        k = slice(12, 69)
        g = -b if s < 0 else a                              # le tranchant est du cote de l'autre lame
        q.append(tu(np.c_[P[k, 0] + N[k, 0] * g[k], 0 * P[k, 0], P[k, 1] + N[k, 1] * g[k]], [.9, .9, .6, .2], 7, fil_))
        if anses:
            q.append(H.limb([(0, 0, -4), (s * 5, 0, -16), (s * 8, 0, -27)], [w * .50, w * .34, w * .34], mat, 18, 40, .15))
            c = (s * (8 + R * .62), 0, -27 - R * 1.20)
            q.append(place(rond(R, R * .26, mat, (0, 0, 0), (90, 0, 0), ecr=1.36), c, (0, s * -10, 0)))
            q.append(place(rond(R * 1.02, R * .10, anneau_, (0, -R * .24, 0), (90, 0, 0), ecr=1.36), c, (0, s * -10, 0)))
            q.append(place(lathe([(w * .36, -1.6), (w * .50, -1.1), (w * .54, 0), (w * .50, 1.1), (w * .36, 1.6)], 30, M[anneau_], cap=False), (s * 7, 0, -23), (0, s * -16, 0)))
        T_ = (((0, -s * e * .62, 0), (0, -s * ouv / 2, 0), 1.0),)
        tr(q, *T_)
        PO.append(T_)
        o += q
    o.append(place(lathe([(.01, -2), (w * .62, -2), (w * .66, 0), (w * .52, 2.0), (w * .30, 2.8), (.01, 3.0)], 36, M[anneau_]), (0, -e * 1.9, 0), (90, 0, 0)))
    o.append(place(lathe([(.01, -1), (w * .22, -1), (w * .22, .6), (.01, .8)], 20, M[mat]), (0, -e * 1.9 - 3.0, 0), (90, 0, 0)))
    return o, PO


def vetu(v, Q, tunique="robe", bas_="bas_", bottes_="cuir_", lien="or_", face=(0, -1, 0), capuche=True, jupe=24.0, seed=0, pli=1.0, k=1.0, faces=40000, trou="trou", dents=2.5):
    """Habille un corps en volume : etoffe froissee, tunique a jupe, ceinture, bottes, brassards, capuche."""
    M_ = lambda s: M[s]
    fr = (pli * (bruit_v(v, 5.5, 1.0, seed, 3) + .9 * np.abs(bruit_v(v, 11, 1.0, seed + 3, 2)))).astype(np.float32)
    D = v.D
    o = [v.mesh((D + fr * .45).astype(np.float32), M_(bas_), faces)]
    u = (Q["bassin"] - Q["torse"]) / np.linalg.norm(Q["bassin"] - Q["torse"])
    ju = (Q["gd"] + Q["gg"]) / 2 - Q["bassin"]
    ju = ju / (np.linalg.norm(ju) + 1e-6)
    ju = (u + ju * 1.2) / np.linalg.norm(u + ju * 1.2)
    g = v.new()                                             # la jupe s'ouvre sous la ceinture
    g.D = D.copy()
    la = Q["eg"] - Q["ed"]
    la = la / (np.linalg.norm(la) + 1e-6)
    pr = np.cross(u, la)
    g.add(limb([Q["bassin"], Q["bassin"] + ju * jupe * .5, Q["bassin"] + ju * jupe], np.array([15, 18, 21]) * k, 12, (pr, .74)), 4)
    an = (v.X * pr[0] + v.Y * pr[1] + v.Z * pr[2]) * .42 + (v.X * la[0] + v.Y * la[1] + v.Z * la[2]) * .55
    h = (v.X - Q["bassin"][0]) * ju[0] + (v.Y - Q["bassin"][1]) * ju[1] + (v.Z - Q["bassin"][2]) * ju[2]
    fl = 1.5 * np.sin(an * 1.3) * np.clip(h / jupe, 0, 1)
    R = v.full(limb([(Q["torse"] + Q["cou"]) / 2 + (Q["cou"] - Q["torse"]) * .1, Q["torse"], Q["ventre"], Q["bassin"], Q["bassin"] + ju * jupe * 1.2], np.array([17, 24, 22, 23, 30]) * k, 16))
    for s in "dg":
        R = np.minimum(R, v.full(limb([Q["e" + s], Q["e" + s] * .55 + Q["c" + s] * .45], np.array([13, 11]) * k, 5)))
    R = np.maximum(R, h - jupe + dents * np.sin(an * 3.1 + 1) + 1.4 * bruit_v(v, 3, 1, seed + 6))
    T_ = (g.D + fl + fr - 1.8 * k).astype(np.float32)
    o.append(v.mesh(smax(T_, R, .6).astype(np.float32), M_(tunique), faces))
    c = (Q["ventre"] + Q["bassin"]) / 2
    q = (v.X - c[0]) * u[0] + (v.Y - c[1]) * u[1] + (v.Z - c[2]) * u[2]
    r_ = np.sqrt((v.X - c[0]) ** 2 + (v.Y - c[1]) ** 2 + (v.Z - c[2]) ** 2)
    o.append(v.mesh(smax(smax((g.D - 3.3 * k).astype(np.float32), np.abs(q) - 2.4 * k, .5), r_ - 26 * k, .5).astype(np.float32), M_(lien), 6000))
    for s in "dg":
        G, P, d = Q["g" + s], Q["p" + s], Q["o" + s] / np.linalg.norm(Q["o" + s])
        w = v.full(limb([G * .62 + P * .38, P, P + d * 18 - (0, 0, 5)], np.array([11, 10, 10]) * k, 10))
        t_ = (G - P) / np.linalg.norm(G - P)
        p0 = G * .64 + P * .36
        w = np.maximum(w, (v.X - p0[0]) * t_[0] + (v.Y - p0[1]) * t_[1] + (v.Z - p0[2]) * t_[2] + .8 * np.sin(v.X * .5))
        o.append(v.mesh(smax((D + fr * .35 - 1.5 * k).astype(np.float32), w, .5).astype(np.float32), M_(bottes_), 12000))
        C, m = Q["c" + s], Q["m" + s]
        w = v.full(limb([C * .62 + m * .38, C * .10 + m * .90], np.array([7.6, 7.0]) * k, 5))
        o.append(v.mesh(smax((D - 1.3 * k).astype(np.float32), w, .5).astype(np.float32), M_(bottes_), 6000))
    if capuche:
        f = np.asarray(face, float) / np.linalg.norm(face)
        c = Q["tete"]
        g = v.new()
        g.add(ell(tuple(c - f * 2 + (Q["tete"] - Q["cou"]) * .05), np.array((12.2, 13.0, 14.6)) * k))
        g.add(limb([Q["cou"] * .7 + Q["tete"] * .3, Q["cou"], (Q["cou"] + Q["torse"]) / 2 + (Q["cou"] - Q["torse"]) * .12], np.array([11, 13, 15]) * k, 9), 5)
        haut = (Q["tete"] - Q["cou"]) / np.linalg.norm(Q["tete"] - Q["cou"])
        g.add(limb([c - f * 6 + haut * 7, c - f * 13 + haut * 12, c - f * 19 + haut * 8], np.array([9, 5, 1.2]) * k, 10), 5)
        E = (g.D + fr * .9).astype(np.float32)
        E = smax(E, -v.full(ell(tuple(c + f * 10.5 * k - haut * 1.0), np.array((9.0, 9.0, 11.0)) * k + np.abs(f) * 2)), 1.2)
        o.append(v.mesh(E.astype(np.float32), M_(tunique), 20000))
        o.append(H.blob(tuple(c + f * 1.5), np.array((8.4, 8.4, 10.6)) * k, trou, sub=4))
    return o


def rapiece(q, n, pal, mat_fil=None, seed=0, creux=1.6, bombe=1.2, larg=1.3, pas=3.2, r=.5, L=3.0, devant=True, grain_=.35):
    """Change une surface en patchwork : n pieces cousues, bourrelets, et des points de fil en travers des coutures."""
    g = rg(seed)
    V, N = getV(q).astype(float), getN(q).astype(float)
    S = [V[g.integers(len(V))]]                             # graines bien reparties
    d = np.linalg.norm(V - S[0], axis=1)
    for _ in range(n - 1):
        c = g.choice(len(V), 24, p=d ** 2 / (d ** 2).sum())
        S.append(V[c[np.argmax(d[c])]] + g.normal(size=3) * .6)
        d = np.minimum(d, np.linalg.norm(V - S[-1], axis=1))
    S = np.array(S)
    w = g.uniform(-1.6, 1.6, n)
    d1, d2 = np.full(len(V), 1e9), np.full(len(V), 1e9)
    i1, i2 = np.zeros(len(V), int), np.zeros(len(V), int)
    for i, s in enumerate(S):
        e = np.linalg.norm(V - s, axis=1) + w[i]
        a = e < d1
        b = ~a & (e < d2)
        d2 = np.where(a, d1, np.where(b, e, d2))
        i2 = np.where(a, i1, np.where(b, i, i2))
        d1, i1 = np.where(a, e, d1), np.where(a, i, i1)
    b = d2 - d1
    pal = np.asarray(pal, float)
    C = pal[g.integers(len(pal), size=n)] * g.uniform(.65, 1.35, n)[:, None]
    f = fbm(V / 2.2, 4, seed + 5)
    c = C[i1] * (1 + grain_ * f + .25 * fbm(V / 9, 3, seed + 9))[:, None] * (.30 + .70 * np.clip(b / larg, 0, 1) ** .7)[:, None]
    setV(q, V + N * (bombe * (1 - np.exp(-b / 3.2)) - creux * np.exp(-(b / larg) ** 2) + .18 * f)[:, None])
    peint_(q, c)
    o = []
    if mat_fil:
        I = np.flatnonzero((b < .5) & ((N[:, 1] < .35) if devant else True))
        g.shuffle(I)
        T_ = []
        for i in I:
            if all(np.sum((V[i] - V[j]) ** 2) > pas * pas for j in T_):
                T_.append(i)
            if len(T_) > 900:
                break
        for i in T_:
            t = S[i1[i]] - S[i2[i]]
            t = t - N[i] * (t @ N[i])
            t /= np.linalg.norm(t) + 1e-6
            p = V[i]
            o.append(tu([p - t * L * .5 + N[i] * (bombe * .4), p - t * L * .2 + N[i] * (bombe + .5), p + t * L * .2 + N[i] * (bombe + .5), p + t * L * .5 + N[i] * (bombe * .4)], [r * .7, r, r, r * .7], 6, mat_fil, 8))
    return o


def pantin(k=1.0, a=(20, -20, 10, -10), mat="wood", art="or_", tete_="wood", etoffe=None):
    """Petit pantin de bois, debout, centre au bassin. a : angles des bras et des jambes (plan de l'image). Rend les objets et les points d'attache."""
    o = [lathe([(.01, 0), (3.6, .4), (4.2, 4), (5.2, 10), (5.8, 14), (3.0, 17.5), (1.6, 19)], 24, M[mat]), H.blob((0, 0, 24.5), (4.6, 4.8, 5.6), tete_, sub=3), H.blob((0, 0, 18.6), 1.7, art, sub=2)]
    A_ = [V3(0, 0, 30)]
    for i, (x, z, q) in enumerate(((-6.4, 14.6, a[0]), (6.4, 14.6, a[1]), (-2.8, -.4, a[2]), (2.8, -.4, a[3]))):
        p = V3(x, 0, z)
        o.append(H.blob(tuple(p), 1.7, art, sub=2))
        for l, dq in ((8.0, 0), (8.0, -28 if i % 2 == 0 else 28)):
            r = math.radians(q + dq)
            e = p + V3(math.sin(r), -.12, -math.cos(r)) * l
            o.append(H.limb([tuple(p + (e - p) * .12), tuple(p + (e - p) * .5), tuple(p + (e - p) * .9)], [1.3, 1.9, 1.3], mat, 10, 10, 0))
            o.append(H.blob(tuple(e), 1.5, art, sub=2))
            p = e
        A_.append(p)
        if i > 1:
            o.append(H.blob(tuple(p + (0, -1.2, -1)), (1.8, 3.0, 1.4), mat, sub=2))
    if etoffe:
        o.append(place(lathe([(4.6, 5), (5.2, 2), (7.6, -5), (8.4, -7)], 14, M[etoffe], cap=False), (0, 0, 0)))
    for q in o:
        setV(q, getV(q) * k)
    return o, [p * k for p in A_]


def spectre_(T, e, op=.9, bord=(1.7, 1.35, 2.6), coeur=(.42, .28, .85), bas=None):
    """Esprit de lumiere : une prise de vue changee en voile lumineux, bords clairs, coeur translucide."""
    a = flou(e.a, 1.2)
    f = np.clip(1 - np.abs(e.N[..., 2]), 0, 1) ** 1.5
    l = e.C.mean(2)
    l = np.clip(l / (np.percentile(l[e.a > .5], 92) + 1e-4), 0, 1.4)
    v = .75 + .5 * bruit(X * 3, Y * 3, 4, 5)
    k = np.ones_like(X) if bas is None else sstep(bas[0], bas[1], Y)
    T.ajoute(flou(e.a, 14) * .55 * op * k, tuple(np.asarray(bord) * .55))
    T.couvre(np.asarray(coeur) * (.35 + .9 * l)[..., None] + np.asarray(bord) * (f * 1.1 + .25 * l ** 3)[..., None], np.clip(a * (.50 + .5 * f + .2 * l) * v * op * k, 0, 1))


# ================================================================== Etoffes fendues, coeur, de, cloche, lanterne
def toile_fendue(axe, larg, coul, W=150, H_=150, n=230, m=230, bout=9.0, leve=7.0, onde=2.2, seed=0, mat="toile", ep=1.0, y=0.0, vide=True):
    """Etoffe tendue dans le plan de l'image, fendue le long de axe ((x, z)) : les levres s'ecartent et se retroussent. Rend l'objet, l'axe lisse, la demi-largeur et la fonction qui donne les deux bords."""
    x, z = np.meshgrid(np.linspace(-W / 2, W / 2, m), np.linspace(-H_ / 2, H_ / 2, n))
    A = spline([(p[0], 0, p[1]) for p in axe], 90)[:, [0, 2]]
    P = np.stack([x, z], -1).reshape(-1, 2)
    d2 = ((P[:, None] - A[None]) ** 2).sum(2)
    k = d2.argmin(1)
    T_ = np.gradient(A, axis=0)
    T_ /= np.linalg.norm(T_, axis=1)[:, None]
    N = np.stack([-T_[:, 1], T_[:, 0]], 1)
    w = P - A[k]
    d = (w * N[k]).sum(1)
    le = (w * T_[k]).sum(1)
    t = k / 89
    lw = larg * np.sin(np.clip(t, 0, 1) * PI) ** .62
    s = np.where(d >= 0, 1.0, -1.0)
    b = np.abs(d) + np.abs(le) * 1.2
    f = np.exp(-b / (bout * 1.6))
    Q = P + N[k] * (s * lw * f)[:, None]
    h = -leve * np.exp(-((b - 1.5) / bout) ** 2) * np.sin(np.clip(t, .02, .98) * PI) ** .5
    fr = onde * (np.sin(t * 34 + s * 1.3 + seed) + .6 * np.sin(t * 61 + s * 2)) * np.exp(-b / 16) * .5      # les levres froncent
    r = onde * 1.6 * bruit(P[:, 0] / 38, P[:, 1] / 38, 3, seed + 2) + .25 * np.sin(P[:, 0] * 2.6) * np.sin(P[:, 1] * 2.6)
    V = np.stack([Q[:, 0], y + h + fr + r, Q[:, 1]], 1)
    I = lambda i, j: i * m + j
    F = []
    S_ = s.reshape(n, m)
    ou = (np.abs(le) < .9).reshape(n, m) & (np.abs(d) < 9).reshape(n, m)
    for i in range(n - 1):
        for j in range(m - 1):
            q = S_[i:i + 2, j:j + 2]
            if vide and q.min() != q.max() and ou[i:i + 2, j:j + 2].any():
                continue
            F.append((I(i, j), I(i, j + 1), I(i + 1, j + 1), I(i + 1, j)))
    c = np.asarray(coul(P[:, 0], P[:, 1]), float) * (.86 + .16 * np.sin(P[:, 0] * 2.6) * np.sin(P[:, 1] * 2.6) + .26 * bruit(P[:, 0] / 2, P[:, 1] / 22, 3, seed) + .22 * bruit(P[:, 0] / 22, P[:, 1] / 2, 3, seed + 3))[:, None]
    c = c * (1 - .45 * np.exp(-(b / 2.0) ** 2))[:, None]
    o = peint_(mesh("toile", V, F, M[mat]), c)
    if ep:
        apply_mod(o, "SOLIDIFY", thickness=ep, offset=0)

    def bords(u):
        i = np.clip(np.asarray(u) * 89, 0, 89).astype(int)
        e = (larg * np.sin(np.clip(i / 89, 0, 1) * PI) ** .62)[:, None]
        g_ = -leve * np.sin(np.clip(i / 89, .02, .98) * PI) ** .5
        a_, b_ = A[i] + N[i] * e, A[i] - N[i] * e
        return np.c_[a_[:, 0], y + g_, a_[:, 1]], np.c_[b_[:, 0], y + g_, b_[:, 1]], np.c_[N[i][:, 0], 0 * g_, N[i][:, 1]]
    return o, A, bords


def points_casses(bords, u, mat, r=1.0, recul=5.0, seed=0, tenus=()):
    """Points de couture le long d'une fente : ceux de tenus la traversent encore, les autres pendent, rompus."""
    g = rg(seed)
    a, b, n = bords(u)
    o = []
    for i in range(len(u)):
        if i in tenus:
            o.append(tu([a[i] + n[i] * recul + (0, 3, 0), a[i] + n[i] * recul * .7 + (0, -2.6, 0), (a[i] + b[i]) / 2 + (0, -3.2, 0), b[i] - n[i] * recul * .7 + (0, -2.6, 0), b[i] - n[i] * recul + (0, 3, 0)], r, 8, mat, 26))
        else:
            for p, s in ((a[i], 1), (b[i], -1)):
                q = p + n[i] * s * recul
                f = g.uniform(-3, 3)
                o.append(tu([q + (0, 3, 0), q + (0, -2.6, 0), p - n[i] * s * 1.0 + (f * .3, -4.5, -1), p - n[i] * s * g.uniform(1, 4) + (f, -5.5, -g.uniform(3, 9))], [r, r, r, r * .5], 7, mat, 20))
    return o


def coeur_v(L=40, ep=21, pas=.7, haut=0):
    """Coeur ventru, centre, regarde vers -Y. Rend le volume."""
    p = AXE(coeur_2d(1.0, 90), float)
    p = (p - (p.min(0) + p.max(0)) / 2) / np.abs(p - p.mean(0)).max() * L
    v = Vol((p[:, 0].min() - 5, -ep - 5, p[:, 1].min() - 5), (p[:, 0].max() + 5, ep + 5, p[:, 1].max() + 5 + haut), pas)
    d = poly(v, p)
    q = np.maximum(-d, 0)
    e = ep * np.sqrt(np.clip(1 - (1 - np.clip(q / (L * .6), 0, 1)) ** 2.2, 0, 1)) + 1.0
    v.D = np.broadcast_to((np.maximum(d, np.abs(v.Y) - e)) * .8, v.n).astype(np.float32).copy()
    return v, p


def de_(R, mat, creux, seed=0, faces_=(1, 2, 3)):
    """De taille a la main : aretes rondes, points creuses. faces_ : nombres sur -Y, +X, +Z."""
    v = Vol((-R - 2,) * 3, (R + 2,) * 3, R / 34)
    v.add(box((0, 0, 0), (R, R, R), R * .22))
    D = smax(v.D, np.sqrt(v.X ** 2 + v.Y ** 2 + v.Z ** 2) - R * 1.52, R * .1)
    D = D + bruit_v(v, R * .5, R * .045, seed, 3)
    k = R * .50
    PT = {1: [(0, 0)], 2: [(-k, -k), (k, k)], 3: [(-k, -k), (0, 0), (k, k)], 4: [(-k, -k), (k, k), (-k, k), (k, -k)], 5: [(-k, -k), (k, k), (-k, k), (k, -k), (0, 0)], 6: [(-k, -k), (-k, 0), (-k, k), (k, -k), (k, 0), (k, k)]}
    tr_ = np.full(v.n, 9., np.float32)
    for n, ax in zip(faces_, (0, 1, 2)):
        for a, b in PT[n]:
            c = [(a, -R * 1.02, b), (R * 1.02, a, b), (a, b, R * 1.02)][ax]
            r = R * (.25 if n == 1 else .19)
            tr_ = np.minimum(tr_, np.sqrt((v.X - c[0]) ** 2 + (v.Y - c[1]) ** 2 + (v.Z - c[2]) ** 2) - r)
    g = np.minimum.reduce([np.abs(np.maximum(np.abs(a), np.abs(b)) - R * .80) + 99 * (np.abs(c_) < R * .9) for a, b, c_ in ((v.X, v.Z, v.Y), (v.Y, v.Z, v.X), (v.X, v.Y, v.Z))])      # filet grave au bord de chaque face
    D = smax(D, -(g - R * .022), R * .02).astype(np.float32)
    o = [v.mesh(smax(D, -tr_, R * .03).astype(np.float32), M[mat], 60000)]
    o.append(v.mesh(np.maximum(D + R * .055, tr_ - R * .05).astype(np.float32), M[creux], 8000))
    return o


def cloche_(R=30, H_=52, mat="laiton", ep=2.6, seg=140, fente=None, manche_=None, anneaux=((.10, 1.0), (.18, .6), (.62, .7), (.86, .9)), battant="fer_", bat=(0, 0)):
    """Cloche le long de Z, bouche en bas a z = 0, epaule en haut. fente : (angle en degres, hauteur, largeur) pour une cloche felee."""
    z = np.array([0, .03, .10, .22, .40, .60, .78, .90, .97, 1.0])
    r = np.array([1.0, .985, .90, .78, .67, .60, .55, .47, .32, .02])
    n = 130
    t = np.linspace(0, 1, n)
    q = np.interp(t, np.linspace(0, 1, 10), z)
    R_ = np.maximum(spline(np.c_[r, 0 * r, 0 * r], n)[:, 0], .01) * R
    Zz = spline(np.c_[z, 0 * z, 0 * z], n)[:, 0] * H_
    for a, k in anneaux:
        R_ = R_ + 1.5 * k * np.exp(-((Zz / H_ - a) / .016) ** 2)
    a = np.linspace(0, 2 * PI, seg, endpoint=False)
    V = np.stack([np.cos(a)[None] * R_[:, None], np.sin(a)[None] * R_[:, None], Zz[:, None] * np.ones((1, seg))], -1)
    F = []
    for i in range(n - 1):
        for j in range(seg):
            if fente:
                w = (np.degrees(a[j]) - fente[0] + 180) % 360 - 180
                b = 4.0 * math.sin(Zz[i] * .55) + 2.2 * math.sin(Zz[i] * 1.7 + 1)
                if Zz[i] < fente[1] and abs(w - b) < fente[2] * (1 - Zz[i] / fente[1]) ** .7 + 1.2:
                    continue
            F.append((i * seg + j, i * seg + (j + 1) % seg, i * seg + seg + (j + 1) % seg, i * seg + seg + j))
    c = mesh("cloche", V.reshape(-1, 3), F, M[mat])
    apply_mod(c, "SOLIDIFY", thickness=ep, offset=-1)
    o = [c]
    if battant:
        b = V3(bat[0], bat[1], 0)
        o += [tu([(0, 0, H_ * .8), tuple(b * .5 + (0, 0, H_ * .35)), tuple(b + (0, 0, 2))], [1.4, 1.6, 2.2], 10, battant, 20), H.blob(tuple(b + (0, 0, -1)), (R * .19, R * .19, R * .22), battant, sub=4)]
    return o


def lanterne_(h=30, r=13, metal="laiton", vitre="vitre", feu_="flamme", pans=6, toit=1.0, seed=0):
    """Lanterne le long de Z, centree : socle, montants, vitres, toit, anneau. Rend les objets et ceux qui luisent."""
    o = [lathe([(.01, -h * .58), (r * 1.10, -h * .58), (r * 1.22, -h * .54), (r * 1.22, -h * .48), (r * 1.02, -h * .44), (.01, -h * .44)], pans * 8, M[metal])]
    o.append(lathe([(r * 1.02, h * .40), (r * 1.34, h * .40), (r * 1.36, h * .45), (r * .98, h * .56), (r * .56, h * .68 * toit), (r * .50, h * .76 * toit), (r * .62, h * .79 * toit), (r * .30, h * .88 * toit), (.01, h * .90 * toit)], pans * 8, M[metal]))
    for i in range(pans):
        a = i * 2 * PI / pans + .26
        x, y = math.cos(a) * r, math.sin(a) * r
        o.append(tu([(x, y, -h * .46), (x * 1.02, y * 1.02, 0), (x, y, h * .42)], r * .085, 8, metal))
    o.append(rond(r * 1.02, r * .05, metal, (0, 0, -h * .10), (0, 0, 0)))
    o.append(rond(r * .36, r * .085, metal, (0, 0, h * .90 * toit + r * .30), (90, 0, 20)))
    o.append(lathe([(r * .93, -h * .45), (r * .93, h * .41)], 60, M[vitre], cap=False))
    f = [lathe([(.01, -h * .30), (r * .30, -h * .20), (r * .40, -h * .06), (r * .26, h * .10), (.02, h * .30)], 30, M[feu_])]
    return o, f


def eclaire_(T, p, r, coul, k=1.0, branches=.0):
    halo(T, p, r, coul, .8 * k, 1.5)
    halo(T, p, r * .35, tuple(np.asarray(coul) * .5 + 1.0), .8 * k, 1.4)
    if branches:
        etoile(T, p, r * branches, tuple(np.asarray(coul) * .5 + 1.0), .7 * k, 0, .07)

# ================================================================== Astre
@cle("lame_sainte")
def lame_sainte():
    """Aiguille du monde : une aiguille geante plantee dans un astre."""
    base()
    dore("or_", (.86, .60, .26), .20)
    argente("blanc_", (.74, .72, .84), .18, clair=(1, 1, 1))
    lave("astre", (.150, .095, .260), (.95, .72, 1.0), .055, .11, 9.0, bosse=1.0)
    gemme("fil", (.38, .22, .80), (.90, .74, 1.0), (1, 1, 1), 2.4, .10, .10, .3)
    TR = (((0, 0, -6), (0, 0, 0), 1.0), ((-4, 0, -1), (0, 20, 0), .96))
    G = displace_(ico(6, M["astre"]), .0, 4, 2)
    V = getV(G)
    n = V / np.linalg.norm(V, axis=1)[:, None]
    h = 1 + .055 * fbm(n * 2.4, 4, 3) - .10 * np.clip(fbm(n * 1.9 + 4, 3, 7, ridged=True) - .55, 0, 1)
    for c, r in ((V3(-.55, -.72, .42), .30), (V3(.42, -.85, -.1), .24), (V3(-.15, -.80, -.58), .34), (V3(.70, -.55, .45), .17)):      # crateres
        c = c / np.linalg.norm(c)
        q = np.linalg.norm(n - c, axis=1) / r
        h += .05 * np.exp(-((q - 1) / .16) ** 2) - .055 * sstep(1, .6, q)
    setV(G, n * (h * 33)[:, None] + (0, 0, -30))
    e = aiguille(92, 4.6, "blanc_", 30, .5, 1.9)
    pose(e, (0, 0, 0), (180, 0, 0))                         # chas en haut, pointe dans l'astre
    pose(e, (0, -2, 92 - 20 - 7))
    o = [G] + e
    for i in range(3):                                      # bagues d'or
        o.append(place(lathe([(4.4, -1.3), (6.1, -.8), (6.5, 0), (6.1, .8), (4.4, 1.3)], 30, M["or_"], cap=False), (0, -2, 31 - i * 4.4)))
    P = [(0, -5, 50), (0, 4, 48), (14, 5, 44), (24, -4, 32), (12, -13, 20), (-10, -12, 20), (-22, 0, 30), (-34, 4, 26), (-46, -4, 14), (-64, -8, 22)]
    o += corde(P, 1.5, "fil", 2, 6)
    tr(o, *TR)
    vue(54, 32, 6)
    c = pt((0, 0, 3), *TR)
    point(tuple(place_pts(np.array([(0., -16, 12)]), *TR)[0]), (.85, .70, 1), 16, 4)

    def av(T):
        halo(T, pt((0, 0, -30), *TR), .66, (.45, .30, 1.1), .35, 2.2)

    def ap(T):
        for a, l in ((10, .42), (62, .30), (118, .34), (170, .46), (-30, .22), (214, .24)):              # la lumiere jaillit de la plaie
            q = math.radians(a)
            filet_(T, [c, c + np.array((math.cos(q), math.sin(q))) * l], [.022, .002], (1.5, 1.2, 2.2), .7, 1.2)
        etoile(T, c, .30, (2.0, 1.7, 2.6), .7, 12, .08)
        etoile(T, pt((-1.4, -5, 58), *TR), .12, (2.4, 2.2, 2.8), .9, 0)
        etincelles(T, 30, c, .85, (.85, .70, 1), 5, 80, .8, .006, .04, 2.2, .1)
    signe_("lame_sainte", o, "astre", 11, tuple(c), k=.95, av=av, ap=ap, expo=1.30, omb=(-60, .22))


@cle("second_souffle")
def second_souffle():
    """Une silhouette tombee, un fil d'etoile la releve par le dos."""
    base()
    etoffe_("robe", (.190, .110, .360), .7, clair=(.72, .56, 1.0), sombre=(.020, .008, .050))
    etoffe_("bas_", (.105, .090, .150), .8)
    cuir("cuir_", (.090, .055, .080), hi=2.4)
    argente("or_", (.72, .68, .84), .22)
    mk("peau_", (.42, .30, .32), .55, lo=.55, hi=1.5, ao=5)
    nacre("cheveu", 1.0, .55)
    gemme("fil", (.45, .30, .85), (.92, .80, 1.0), (1, 1, 1), 3.4, .10, .10, .3)
    v, Q = homme(dict(bassin=(-20, 0, 24), ventre=(-7, 0, 34), torse=(11, 0, 38), cou=(30, -4, 28), tete=(40, -9, 16), ed=(17, -15, 30), cd=(13, -19, 4), md=(7, -21, -20), eg=(19, 15, 32), cg=(30, 19, 6), mg=(38, 20, -18),
                      hd=(-25, -8, 21), gd=(-33, -12, -19), pd=(-66, -12, -29), hg=(-24, 8, 22), gg=(-45, 10, -13), pg=(-78, 12, -30), od=(-1, 0, -.45), og=(-1, 0, -.35)), pas=.9)
    o = vetu(v, Q, face=(.45, -.25, -.9), capuche=False, jupe=22, seed=3)
    te = Q["tete"]
    o.append(H.blob(tuple(te + (0, 0, 1)), (8.6, 9.2, 10.6), "peau_", sub=4))
    g = rg(5)
    L_ = []
    for i in range(190):                                    # les cheveux pendent
        a, b = g.uniform(0, 2 * PI), g.uniform(-.25, 1.0)
        p = te + V3(math.cos(a) * math.sqrt(1 - b * b * .9) * 8.8 + 1.5 * b, math.sin(a) * math.sqrt(1 - b * b * .9) * 9.4, 2 + b * 9.6)
        if p[1] < te[1] - 3 and b < .35 and abs(p[0] - te[0]) < 5:
            continue
        l = g.uniform(17, 30)
        d = (p - te) * (1, 1, 0) / 9
        L_.append(([p, p + d * 3.0 + (0, 0, -5), p + d * 2.6 + (0, 0, -l * .6), p + d * 1.2 + (g.normal() * 1.5, 0, -l)], g.uniform(.9, 1.5), (.42, .36, .56), (.80, .74, .95)))
    o.append(brins(L_, "cheveu", 3, 16, .4, .14, 3))
    dos = V3(9, 0, 52)
    P = [dos + (0, 0, -4), dos + (0, 0, 6), dos + (3, 2, 26), dos + (-3, 2, 46), dos + (2, 0, 90)]
    o += corde(P, 1.6, "fil", 2, 6)
    for k in range(5):                                      # le fil est cousu dans le dos
        a = (k - 2) * 7.0
        o.append(tu([dos + (a - 3, -3, -3.4 - .06 * a * a), dos + (a, -3.0, 1.4 - .05 * a * a), dos + (a + 3, -3, -3.6 - .06 * a * a)], 1.0, 7, "fil", 12))
    for s, x in ((-1, -4), (1, 6)):                         # pans de cape qui pendent
        o.append(ruban([(x - 8, s * 9, 40), (x - 14, s * 15, 30), (x - 18, s * 17, 10), (x - 15, s * 17, -8), (x - 22, s * 16, -20)], [6, 9, 10, 11, 9], "robe", None, .3, .5, 30, 13, .8, 4 + s, ax=(1, 0, 0)))
    TR = (((9, 0, -9), (0, 0, 0), .76), ((0, 0, 0), (0, -6, 0), 1.0), ((0, 0, 0), (0, 0, 10), 1.0))
    tr(o, *TR)
    vue(54, 32, 6)
    c = pt(tuple(dos), *TR)

    def av(T):
        au_sol(-.80, .85, .10, .7)(T)
        halo(T, c, .6, (1.0, .80, 1.7), .6, 1.7)

    def ap(T):
        filet_(T, [c, c + (.0, 1.2)], [.10, .06], (1.1, .85, 1.8), .55, 1.4)
        halo(T, c, .20, (1.4, 1.15, 2.1), .45, 1.5)
        etoile(T, c, .30, (2.4, 2.1, 2.8), .9, 0, .07)
        etincelles(T, 22, c, .8, (.85, .72, 1), 4, 90, .8, .005, .035, 1.9, .1)
    signe_("second_souffle", o, "astre", 101, tuple(c), av=av, ap=ap, expo=1.55, k=.75)


@cle("colosse")
def colosse():
    """Un colosse vetu de mille pieces de cuir."""
    base()
    nacre("peau_c", 1.0, .52)
    gemme("fil", (.45, .30, .85), (.92, .80, 1.0), (1, 1, 1), 2.6, .10, .10, .3)
    lumi("oeil", (.86, .74, 1.0), 8.0)
    cuir("masque", (.050, .026, .034), hi=2.4)
    dore("or_", (.88, .58, .22), .20)
    v, Q = homme(dict(bassin=(0, 0, 90), ventre=(0, -2, 110), torse=(0, 0, 138), cou=(0, -4, 166), tete=(0, -12, 178), ed=(-37, 0, 158), cd=(-54, -16, 122), md=(-20, -42, 118), eg=(37, 0, 158), cg=(54, -16, 122), mg=(20, -42, 118),
                      hd=(-16, 0, 80), gd=(-20, 0, 40), pd=(-20, 0, 8), hg=(16, 0, 80), gg=(20, 0, 40), pg=(20, 0, 8)), pas=1.1, muscle=3.2)
    v.add(ell((0, 6, 152), (44, 24, 20)), 12)               # les trapezes, enormes
    v.add(ell((0, -8, 140), (30, 20, 17)), 10)
    for s in (1, -1):                                       # poings contre poings : phalanges
        for i in range(4):
            v.add(ell((s * (9.5 - i * 1.2), -52, 128 - i * 5.6), (5.0, 5.0, 3.4)), 1.6)
        v.add(ell((s * 40, 0, 160), (17, 17, 16)), 6)
    v.D = np.maximum(v.D, 84 - v.Z).astype(np.float32)
    q = v.mesh(v.D, M["peau_c"], 130000)
    o = [q] + rapiece(q, 210, [(.190, .070, .022), (.080, .034, .020), (.280, .125, .040), (.120, .050, .075), (.150, .042, .022), (.050, .028, .036)], "fil", 5, 1.5, .75, 1.1, 3.6, .42, 3.4)
    h = Vol((-20, -34, 156), (20, 16, 204), .6)             # la tete : un masque de cuir cloute
    h.add(ell((0, -11, 180), (13.5, 15, 16)))
    h.add(limb([(0, -8, 170), (0, -6, 160)], [12, 14], 6), 4)
    h.add(limb([(0, -25, 189), (0, -14, 197), (0, 2, 195)], [1.8, 2.6, 1.8], 14), 1.5)
    h.add(limb([(-9, -23, 184), (0, -26.5, 183), (9, -23, 184)], [2.0, 2.6, 2.0], 10), 1.5)
    for s in (1, -1):
        h.sub(ell((s * 5.0, -25.5, 179.5), (3.6, 4, 1.9), rot(0, s * 14, 0)), .5)
    h.sub(box((0, -26, 168), (.9, 5, 5), .4), .4)
    o.append(h.mesh((h.D + bruit_v(h, 4, .4, 3)).astype(np.float32), M["masque"], 26000))
    for s in (1, -1):
        o.append(H.blob((s * 5.0, -22.6, 179.5), (3.4, 1.8, 1.7), "oeil", sub=3))
        for k in range(4):
            o.append(boulon((s * (2.6 + k * 2.6), -27.0 + k * 1.1, 185.8 + .3 * k), 1.0, "or_"))
        for k in range(3):                                  # epaulieres de plaques cousues
            w = place(H.blob((0, 0, 0), (21 - k * 2.4, 22 - k * 2, 8.5), "peau_c", sub=5), (s * (38 + k * 5.6), 0, 172 - k * 10), (0, s * (26 + k * 13), 0))
            o += [w] + rapiece(w, 16, [(.110, .044, .022), (.200, .080, .030), (.070, .030, .028)], "fil", 9 + k, 1.4, .6, 1.0, 3.6, .42, 3.4)
    TR = (((0, 0, -116), (0, 0, 0), .80), ((0, 0, 0), (0, 0, 14), 1.0))
    tr(o, *TR)
    vue(50, 32, -8)
    c = pt((0, -30, 180), *TR)

    def av(T):
        rayons(T, (0, .45), (1.4, 1.1, 2.0), .5, 5, 6, 1.1)

    def ap(T):
        for s in (1, -1):
            halo(T, pt((s * 5.0, -25, 179.5), *TR), .075, (1.3, 1.0, 2.1), .8, 1.5)
        q = pt((0, -52, 118), *TR)
        halo(T, q, .24, (1.0, .8, 1.7), .15, 1.5)
        poussiere(T, 24, (1.6, 1.3, 2.3), 5)
    signe_("colosse", o, "astre", 102, (0, .42), av=av, ap=ap, expo=1.65, omb=(-60, .3), k=.75)


@cle("pluie_d_astres")
def pluie_d_astres():
    """Une etoile qui tombe, trainee doree."""
    base()
    gemme("or_g", (.80, .42, .06), (1.0, .72, .22), (1, .97, .80), 1.2, .05, .10, .5)
    dore("or_", (1.0, .68, .24), .14)
    gemme("blanc_g", (.60, .48, .85), (.95, .90, 1.0), (1, 1, 1), 1.4, .06, .08, .4)
    lave("roc_", (.105, .065, .150), (1.0, .70, .28), .10, .16, 7.0)
    P = []
    for i in range(10):                                     # une vraie etoile a cinq branches, facettee
        a = PI / 2 + i * PI / 5
        r = 31 if i % 2 == 0 else 13.2
        P.append((math.cos(a) * r, math.sin(a) * r))
    n = 10
    V = [(x, 0, z) for x, z in P] + [(0, -11, 0), (0, 11, 0)]
    F = [(i, (i + 1) % n, n) for i in range(n)] + [((i + 1) % n, i, n + 1) for i in range(n)]
    e = mesh("etoile", V, F, M["or_"], False)
    apply_mod(e, "BEVEL", width=.7, segments=2)
    o = [e]
    V2 = [(x * .60, -6.4, z * .60) for x, z in P] + [(0, -13.5, 0)]
    o.append(mesh("coeur_e", V2, [(i, (i + 1) % n, n) for i in range(n)], M["blanc_g"], False))
    TE_ = (((0, 0, 0), (0, 14, 0), 1.0), ((0, 0, 0), (12, 0, 24), 1.0), ((-17, 0, -17), (0, 0, 0), 1.0))
    tr(o, *TE_)
    g = rg(6)
    for i in range(16):                                     # eclats qui se detachent derriere elle
        t = g.uniform(.25, 1.0)
        p = V3(-17, 6, -17) + V3(.72, .10, .72) * 78 * t + V3(-.7, 0, .7) * g.normal() * 10 * t
        o.append(place(taille(g.uniform(5, 11) * (1.1 - .5 * t), g.uniform(1.2, 2.4), i, "blanc_g" if i % 3 else "or_g", 4), tuple(p), tuple(g.uniform(0, 360, 3))))
    vue(50, 32, 0)
    c = pt((-17, 0, -17))
    u = np.array((.70, .71))

    def av(T):
        w = np.array((-u[1], u[0]))
        for d, l, k, co in ((0, 1.9, 1.0, (1.9, 1.15, .32)), (.10, 1.6, .7, (1.7, .80, .20)), (-.10, 1.6, .7, (1.7, .80, .20)), (.20, 1.25, .5, (1.3, .55, .35)), (-.20, 1.25, .5, (1.3, .55, .35))):
            filet_(T, [c + w * d, c + w * d * 1.1 + u * l * .5, c + w * d * .6 + u * l], [.17, .12, .02], co, k * .85, 1.3)
        s = (X - c[0]) * u[0] + (Y - c[1]) * u[1]
        r = (X - c[0]) * w[0] + (Y - c[1]) * w[1]
        m = np.exp(-(r / (.30 - .06 * s)) ** 2) * sstep(-.1, .1, s) * sstep(1.9, .2, s)
        f = np.clip(.5 + 1.2 * bruit(s * 2.0, r * 16, 4, 5), 0, 1.3)
        T.couvre(rampe(np.clip(f * m, 0, 1), [(0, (.10, .02, .05)), (.35, (1.0, .30, .06)), (.7, (2.0, 1.2, .35)), (1, (2.9, 2.4, 1.4))]), np.clip(m * f * 1.1, 0, 1) * .9)
        halo(T, c, .7, (1.6, .95, .40), .6, 1.6)

    def ap(T):
        halo(T, c, .22, (2.0, 1.5, .8), .45, 1.5)
        etoile(T, c + (-.10, .10), .34, (2.8, 2.5, 1.9), .9, 14, .06)
        etincelles(T, 40, c, 1.1, (1, .78, .36), 5, 45, .45, .006, .06, 2.4, .2)
        for p, r in (((.62, -.30), .10), ((-.62, .52), .12), ((.10, -.72), .07)):
            etoile(T, p, r, (2.4, 2.1, 2.8), .8, 0, .08)
    signe_("pluie_d_astres", o, "astre", 103, tuple(c), k=.55, av=av, ap=ap, expo=1.45, omb=(-60, .3))


@cle("machine_a_coudre")
def machine_a_coudre():
    """Une machine a coudre de guerre qui crache des aiguilles."""
    base()
    ferre("noir_", (.052, .045, .080), .26, clair=(.62, .56, .80), ao=5)
    dore("or_", (.86, .58, .22), .20)
    argente("blanc_", (.74, .72, .84), .16, clair=(1, 1, 1))
    gemme("fil", (.45, .30, .85), (.92, .80, 1.0), (1, 1, 1), 2.8, .10, .10, .3)
    bois("wood", (.120, .060, .050), hi=2.0)
    v = Vol((-58, -20, -46), (52, 20, 48), .8)
    v.add(box((-4, 0, -33), (46, 15, 6), 3))
    v.add(limb([(29, 0, -28), (27, 0, -10), (26, 0, 8), (24, 0, 24)], [15, 11, 11, 14], 20, ((0, 1, 0), .80)), 6)
    v.add(limb([(28, 0, 26), (6, 0, 27), (-16, 0, 25), (-34, 0, 24)], [14, 11, 10.5, 12], 24, ((0, 1, 0), .80)), 6)
    v.add(box((-35, 0, 16), (11, 9.5, 18), 5), 4)
    v.D = (v.D + bruit_v(v, 9, .3, 3)).astype(np.float32)
    o = [v.mesh(v.D, M["noir_"], 60000)]
    for zz in (-28.2, -37):                                 # filets d'or, rinceaux
        o.append(filet(v, v.D, .5, v.Z - zz, .8, "or_", 5000))
    for P in ([(20, 30), (6, 33), (-8, 28), (-18, 31), (-26, 27)], [(20, 24), (8, 21), (-6, 24), (-16, 20)], [(30, 12), (24, 2), (30, -8), (24, -18)]):
        o.append(tu(sur(v, v.D, P, 40, .5), [.4, 1.0, 1.0, .4], 7, "or_"))
    o.append(place(etoile8(8.0, 1.6, "or_", 1200), tuple(sur(v, v.D, [(4, 27), (4, 27.1)], 2, .8)[0])))
    o.append(place(etoile8(6.0, 1.4, "or_", 900), tuple(sur(v, v.D, [(27, -4), (27, -4.1)], 2, .8)[0])))
    w = [bague_plate(17, 4.6, 5, "or_", 90), lathe([(.01, -3), (4.5, -3), (5.0, 0), (4.5, 3), (.01, 3)], 30, M["or_"])]           # le volant
    for i in range(5):
        a = i * 2 * PI / 5
        w.append(tu([(math.cos(a) * 3, math.sin(a) * 3, 0), (math.cos(a) * 15.5, math.sin(a) * 15.5, 0)], [1.8, 1.4], 8, "or_"))
    o += pose(w, (46, 0, 25), (0, 90, 0))
    o += [tu([(38, 0, 25), (47, 0, 25)], 3.2, 12, "blanc_")]
    for i, x in enumerate((22, 10, -2, -14)):               # crete de guerre
        o.append(pique((x, 0, 38 - .4 * abs(i - 1)), (-.45, 0, 1), 15 - i, 3.0, "or_"))
    b = bobine(6.5, 5.6, "wood", "fil", .8, 2, 3, 3.0, 2.2)
    o += pose(b, (-29, 0, 43), (0, -10, 0))
    c = []                                                  # la tete : cinq canons autour d'un axe, tournes vers nous
    for i in range(6):
        a = i * PI / 3 + .3
        x, y = math.cos(a) * 6.0, math.sin(a) * 6.0
        c.append(place(lathe([(2.6, 0), (2.6, 22), (3.0, 23), (3.0, 26), (1.8, 26), (1.8, 10), (.01, 10)], 18, M["blanc_"]), (x, y, 0)))
        if i % 2 == 0:
            e = aiguille(26, 1.0, "blanc_", 7, .5, 1.6)
            c += pose(e, (x, y, 18 + i * 2))
    for z in (3, 14, 22):
        c.append(place(lathe([(8.2, -1.6), (9.6, -1.2), (9.9, 0), (9.6, 1.2), (8.2, 1.6)], 40, M["or_"], cap=False), (0, 0, z)))
    d = V3(-.80, -.50, -.36)
    for q in c:
        vers(q, (-40, -4, 10), tuple(d))
    o += c
    o.append(tu([(-35, 0, 0), (-35, 0, -27)], [1.6, .3], 10, "blanc_"))
    TR = (((4, 0, 0), (0, 0, 24), .80), ((11, 0, 2), (0, 5, 0), 1.0))
    tr(o, *TR)
    vue(52, 32, 9)
    s = place_pts(np.array([V3(-40, -4, 10) + d / np.linalg.norm(d) * 30, V3(-40, -4, 10) + d / np.linalg.norm(d) * 60]), *TR)
    m = proj(s[0])[0]
    u = proj(s[1])[0] - m
    u = u / np.linalg.norm(u)
    vol_ = []
    for i, (l, dv) in enumerate(((24, 4), (34, -7), (44, 9), (50, -1))):               # les aiguilles parties
        e = aiguille(24, 1.35, "blanc_", 7, .5, 1.6)
        q = (s[1] - s[0]) / 30
        for k in e:
            vers(k, tuple(s[0] + q * l * .8 + V3(-.3, 0, .9) * dv), tuple(q + V3(-.3, 0, .9) * dv * .010))
        vol_ += e
    o += vol_
    point(tuple(s[0] + (-4, -8, 2)), (.86, .72, 1), 4, 3)

    def ap(T):
        halo(T, m, .24, (1.3, 1.0, 2.1), .40, 1.5)
        for a in (-.5, -.28, 0, .28, .5):
            r = np.array((u[0] * math.cos(a) - u[1] * math.sin(a), u[0] * math.sin(a) + u[1] * math.cos(a)))
            filet_(T, [m, m + r * (.55 - .5 * abs(a))], [.035, .003], (2.0, 1.7, 2.6), .9, 1.2)
        etoile(T, m, .26, (2.6, 2.3, 2.9), .9, 10, .08)
        etincelles(T, 26, m, .8, (.9, .78, 1), 5, math.degrees(math.atan2(u[1], u[0])), .7, .006, .05, 2.3, .05)
    signe_("machine_a_coudre", o, "astre", 104, (0, .1), av=au_sol(-.74, .85, .12, .7), ap=ap, expo=1.7, k=.75)


@cle("maitre_du_temps")
def maitre_du_temps():
    """Un cadran d'horloge brise dont les aiguilles flottent."""
    base()
    matiere("email", (.520, .490, .600), .30, lo=.5, hi=1.4, clair=(1, 1, 1), sombre=(.080, .055, .150), ao=5, vernis=.4, relief=.3)
    dore("or_", (.90, .60, .20), .18)
    ferre("noir_", (.040, .030, .075), .28, clair=(.60, .50, .85), ao=4)
    gemme("lum", (.45, .30, .85), (.92, .80, 1.0), (1, 1, 1), 2.4, .10, .10, .3)
    g = rg(12)
    R = 44
    A_ = np.array([8, 50, 86, 131, 170, 214, 247, 296, 331]) * PI / 180
    o = []
    r1 = g.uniform(13, 22, len(A_))
    for i in range(len(A_)):                                # les eclats du cadran s'ecartent
        a, b = A_[i], A_[(i + 1) % len(A_)] + (2 * PI if i == len(A_) - 1 else 0)
        m = (a + b) / 2
        ec = V3(math.cos(m), 0, math.sin(m)) * (2.2 + g.uniform(0, 3.5) + (9 if i in (0, 6) else 0))
        P = [(math.cos(q) * R, math.sin(q) * R) for q in np.linspace(a, b, 16)]
        r2 = r1[(i + 1) % len(A_)]
        P += [(math.cos(b) * r2, math.sin(b) * r2), (math.cos(m + .1) * 11, math.sin(m + .1) * 11), (math.cos(a) * r1[i], math.sin(a) * r1[i])]
        q = [relief(P, 2.6, "email", 1.2, .7)]
        for k in range(12):                                 # reperes d'or
            h = k * PI / 6
            if a + .06 < h < b - .06 or a + .06 < h + 2 * PI < b - .06:
                u, w = np.array((math.cos(h), math.sin(h))), np.array((-math.sin(h), math.cos(h)))
                e = 2.4 if k % 3 == 0 else 1.4
                q.append(relief([tuple(u * 38 + w * e), tuple(u * 38 - w * e), tuple(u * (24 if k % 3 == 0 else 28)), ], 1.5, "or_", 1.0, .4))
                setV(q[-1], getV(q[-1]) + (0, -3.2, 0))
        S_ = np.array([(math.cos(h) * (R - .4), -2.0, math.sin(h) * (R - .4)) for h in np.linspace(a + .02, b - .02, 26)])
        q.append(tu(S_, 2.6, 10, "or_"))
        S_ = np.array([(math.cos(h) * 40.2, -3.4, math.sin(h) * 40.2) for h in np.linspace(a + .04, b - .04, 26)])
        q.append(tu(S_, .5, 6, "noir_"))
        pose(q, tuple(ec + (0, g.uniform(-4, 5), 0)), tuple(g.uniform(-9, 9, 3) * (1, .4, 1)))
        o += q
    for i in range(26):
        h, r = g.uniform(0, 2 * PI), g.uniform(10, 54)
        o.append(place(rock(500 + i, (g.uniform(2, 6),) * 3, 11, 2, .5, .9, .02, .04, M["email"]), (math.cos(h) * r, g.uniform(-18, -4), math.sin(h) * r), tuple(g.uniform(0, 360, 3))))

    def aig(L, w):
        P = [(0, L), (w * .35, L * .80), (w, L * .66), (w * .30, L * .54), (w * .34, L * .2), (w * .8, L * .06), (0, -L * .20), (-w * .8, L * .06), (-w * .34, L * .2), (-w * .30, L * .54), (-w, L * .66), (-w * .35, L * .80)]
        q = [relief(P, 1.8, "noir_", 1.0, .4), relief([(x * .45, z * .9 + L * .04) for x, z in P], 1.0, "lum", 1.0, .35)]
        setV(q[1], getV(q[1]) + (0, -2.0, 0))
        q.append(place(rond(w * .95, w * .22, "or_", (0, 0, 0), (90, 0, 0)), (0, 0, 0)))
        return q
    a1, a2 = aig(42, 6.4), aig(29, 7.4)                      # les aiguilles, loin devant
    T1, T2 = (((0, -22, 0), (14, 34, 0), 1.0),), (((-3, -15, -2), (-8, -74, 0), 1.0),)
    tr(a1, *T1)
    tr(a2, *T2)
    o += a1 + a2
    TR = (((0, 0, 0), (0, 0, 20), .93), ((0, 0, 0), (0, -6, 0), 1.0))
    tr(o, *TR)
    vue(52, 32, 8)
    c = pt((0, -14, 0), *TR)
    pl = place_pts(np.array([(0., -10, 0)]), *TR)[0]
    point(tuple(pl), (.80, .62, 1), 12, 5)
    b1, b2 = pt((0, 0, 42), *T1, *TR), pt((0, 0, 29), *T2, *TR)

    def av(T):
        halo(T, (0, 0), .55, (1.3, 1.0, 2.2), .9, 1.6)

    def ap(T):
        halo(T, c, .26, (1.2, .95, 2.0), .5, 1.5)
        etoile(T, b1, .20, (2.4, 2.1, 2.8), .9, 0, .07)
        etoile(T, b2, .15, (2.4, 2.1, 2.8), .8, 0, .07)
        for r, a0, a1_, k in ((.62, 20, 70, .8), (.50, 120, 178, .7)):          # le sillage des aiguilles
            t = np.radians(np.linspace(a0, a1_, 12))
            filet_(T, np.c_[c[0] + np.cos(t) * r, c[1] + np.sin(t) * r], [.004, .020], (1.5, 1.2, 2.3), k * .7, 1.2)
        poussiere(T, 26, (1.8, 1.5, 2.6), 6)
    signe_("maitre_du_temps", o, "astre", 105, (0, 0), k=.7, av=av, ap=ap, expo=1.55, omb=(-60, .3))


@cle("geant_de_verre")
def geant_de_verre():
    """Un guerrier de verre souffle, incandescent, une felure."""
    base()
    gemme("verre_g", (.022, .010, .100), (.26, .12, .80), (.86, .80, 1.0), .42, .035, .04, .9)
    gemme("verre_c", (.22, .07, .02), (.95, .50, .16), (1, 1, 1), .55, .05, .04, .6)
    lumi("fele", (1.0, .52, .16), 9.0)
    lumi("oeil", (1.0, .86, .74), 10.0)
    v, Q = homme(dict(bassin=(0, 0, 84), ventre=(0, 0, 106), torse=(0, 0, 134), cou=(0, -1, 158), tete=(0, -4, 172), ed=(-29, 0, 151), cd=(-46, -6, 122), md=(-46, -30, 104), eg=(29, 0, 151), cg=(45, 4, 124), mg=(38, -18, 100),
                      hd=(-12, 0, 80), gd=(-14, 0, 40), pd=(-14, 0, 8), hg=(12, 0, 80), gg=(14, 0, 40), pg=(14, 0, 8)), pas=.9, muscle=1.9)
    v.add(ell((0, -9, 142), (21, 12, 13)), 7)
    D = v.D
    for z in (112, 120, 104):                               # abdomen, pectoraux graves
        D = D + 1.0 * np.exp(-((v.Z - z + .02 * v.X ** 2) / 1.6) ** 2) * (v.Y < 0) * (np.abs(v.X) < 16)
    D = D + 1.3 * np.exp(-(v.X / 1.5) ** 2) * (v.Y < 0) * (v.Z < 152)
    F_ = [(-18, 160), (-9, 148), (-12, 139), (-1, 130), (-5, 121), (5, 110), (2, 98)]       # la felure
    B1, B2 = [(-1, 130), (9, 134), (15, 130), (22, 136)], [(-12, 139), (-21, 134), (-25, 124)]
    d = np.minimum(np.minimum(dist2(v, F_), dist2(v, B1) + .8), dist2(v, B2) + .8)
    D = D + 3.4 * np.exp(-(d / 1.5) ** 2) * (v.Y < 4)
    D = np.maximum(D, 78 - v.Z).astype(np.float32)
    o = [v.mesh(D, M["verre_g"], 110000)]
    for P, r in ((F_, 1.25), (B1, .75), (B2, .75)):
        S_ = v.onto(v.D, np.array([(x, -10, z) for x, z in P]), (0, -1, 0), -1.2, 60)
        S2 = np.concatenate([np.linspace(a, b, 8)[:-1] for a, b in zip(S_, S_[1:])] + [S_[-1:]])
        o.append(tu(S2, r, 7, "fele"))
    h = v.new()                                             # heaume : cimier, fente du regard
    h.add(ell((0, -4, 174), (13, 15, 16)))
    h.add(limb([(0, -4, 164), (0, -6, 156)], [12.0, 9.5], 6), 3)
    h.sub(box((0, -20, 174), (9.5, 7, 1.9), .6), .5)
    h.sub(box((0, -20, 164), (1.5, 7, 9), .6), .5)
    o.append(h.mesh(h.D, M["verre_c"], 26000))
    o.append(place(H.blob((0, 0, 0), (9.6, 9.0, 3.4), "oeil", sub=3), (0, -8.6, 174)))
    cr = Vol((-4, -26, 170), (4, 28, 212), .7)
    q = np.sqrt((cr.Y - 2) ** 2 + (cr.Z - 178) ** 2)
    an = np.arctan2(cr.Z - 178, cr.Y - 2)
    cr.D = np.broadcast_to(np.maximum(np.maximum(np.abs(cr.X) - 1.8 + .5 * np.cos(an * 34), q - 26 - 1.6 * np.abs(np.sin(an * 11)) + 4 * np.abs(an - 1.7)), 12 - q), cr.n).astype(np.float32)
    o.append(cr.mesh(cr.D, M["verre_c"], 14000))
    for s in (1, -1):                                       # epaulieres soufflees
        for k in range(3):
            o.append(place(H.blob((0, 0, 0), (17 - k * 1.6, 17 - k * 1.4, 7.5), "verre_c", sub=4), (s * (34 + k * 4.4), 0, 158 - k * 7.4), (0, s * (32 + k * 8), 0)))
    TR = (((0, 0, -115), (0, 0, 0), .77), ((0, 0, 0), (0, 0, 22), 1.0), ((2, 0, -1), (0, 0, 0), 1.0))
    tr(o, *TR)
    vue(51, 32, -4)
    C_ = [pt((x, -21, z), *TR) for x, z in F_]
    for p in ((-10, -30, 142), (0, -32, 116)):
        point(tuple(place_pts(np.array([p], float), *TR)[0]), (1, .70, .55), 8, 3)

    lumiere(**FAM["astre"]["l"])
    ve = photo(o, 32)

    def av(T):
        halo(T, (0, .1), .75, (1.3, .85, 1.7), .25, 1.6)

    def ap(T):                                              # le verre : bords clairs, transparence
        f = np.clip(1 - np.abs(ve.N[..., 2]), 0, 1) ** 2.2
        T.ajoute(f * flou(ve.a, 1) * .85, (1.3, 1.1, 1.9))
        w = np.exp(-((ve.N[..., 0] + .45) / .10) ** 2 - ((ve.N[..., 1] - .42) / .22) ** 2)           # reflet de fenetre
        T.ajoute(flou(w * ve.a, 1.5) * 1.1, (1.5, 1.4, 1.8))
        filet_(T, C_, [.09] * 4, (1.7, .85, .75), .50, 1.5)
        for q in (C_[0], C_[3], C_[5]):
            etoile(T, q, .13, (2.8, 2.2, 2.0), .8, 20, .08)
        for s in (1, -1):
            halo(T, pt((s * 4, -22, 174), *TR), .07, (2.0, 1.2, 1.2), .6, 1.5)
        etincelles(T, 22, C_[2], .7, (1, .78, .74), 5, None, .5, .005, .035, 2.0, .15)
    signe_("geant_de_verre", o, "astre", 106, (0, .2), k=.65, av=av, ap=ap, expo=1.10, omb=(-60, .25))


@cle("tornade")
def tornade():
    """Un tourbillon de lames autour d'un oeil calme."""
    base()
    matiere("acier", (.110, .105, .185), .20, 1.0, lo=.4, hi=2.0, clair=(.80, .74, 1.0), sombre=(.004, .003, .012), ao=5, rayures=.5, relief=.2)
    argente("blanc_", (.74, .72, .84), .16, clair=(1, 1, 1))
    lumi("filv", (.80, .62, 1.0), 3.0)
    dore("or_", (.86, .58, .22), .20)
    gemme("oeil", (.10, .16, .50), (.50, .76, 1.0), (1, 1, 1), 1.3, .05, .06, .4)
    o, B_ = [], []
    g = rg(4)
    for n, R, z, L, w, ph, inc in ((5, 16, -13, 26, 6.4, 0, 34), (7, 31, -1, 36, 8.6, .3, 30), (8, 50, 13, 46, 11.0, .1, 26)):
        for i in range(n):
            a = ph + i * 2 * PI / n
            l, P, N, aa, bb = lamx([(-L * .05, -L * .52), (L * .05, -L * .2), (L * .07, L * .1), (-L * .02, L * .40), (-L * .24, L * .70)], [.1, w * .55, w * .70, w * .45, .1], [.1, w * .50, w * .62, w * .42, .1], [1.5, 1.6, 1.4, 1.0, .1], "acier", 40)
            q = [l, tu(np.c_[P[4:39, 0] - N[4:39, 0] * bb[4:39], 0 * P[4:39, 0], P[4:39, 1] - N[4:39, 1] * bb[4:39]], .42, 5, "filv")]
            pose(q, (0, 0, 0), (-90 + inc, 0, 0))            # la lame se couche a plat, un peu relevee
            pose(q, (R, 0, z + g.normal() * 1.5), (0, 0, 0))
            pose(q, (0, 0, 0), (0, 0, math.degrees(a)))
            o += q
            B_.append((R, a, z))
    o.append(H.blob((0, 0, -16), (8.5, 8.5, 8.5), "oeil", sub=5))
    TR = (((0, 0, -2), (0, 0, 0), .80), ((0, 0, 0), (0, -9, 0), 1.0))
    tr(o, *TR)
    vue(52, 34, 46)
    c = pt((0, 0, -14), *TR)

    def av(T):
        for r, k in ((.95, .5), (.72, .7), (.48, .8), (.28, .8)):
            for s in range(3):
                t = np.radians(np.linspace(0, 200, 26) + s * 120 + r * 200)
                e = .74
                filet_(T, np.c_[c[0] + np.cos(t) * r * (1 + t * .02), c[1] + .04 + np.sin(t) * r * e], [.005, .035, .004], (1.1, .85, 1.9), k * .35, 1.2)
        halo(T, c, .30, (.6, .9, 1.9), .6, 1.5, .8)

    def ap(T):
        g = rg(8)
        for i in range(9):                                  # filets de vent, devant
            r, a0 = g.uniform(.35, 1.0), g.uniform(0, 360)
            t = np.radians(np.linspace(a0, a0 + g.uniform(40, 90), 14))
            filet_(T, np.c_[c[0] + np.cos(t) * r, c[1] + .05 + np.sin(t) * r * .74], [.002, .010, .002], (1.7, 1.45, 2.5), g.uniform(.3, .75), 1.2)
        halo(T, c, .20, (.7, 1.1, 2.1), .45, 1.5)
        etoile(T, c + (-.03, .04), .13, (2.2, 2.5, 2.9), .9, 0, .08)
        etincelles(T, 18, c, 1.0, (.9, .8, 1), 5, None, .5, .005, .035, 1.9, .5)
    signe_("tornade", o, "astre", 107, tuple(c), k=.45, av=av, ap=ap, expo=1.6, omb=(-60, .3))


@cle("marionnettiste")
def marionnettiste():
    """Une main immense tient trois pantins par des fils."""
    base()
    cuir("gant", (.110, .070, .190), lo=.35, hi=2.4, bump=.6, bump_scale=.7)
    etoffe_("manche", (.340, .300, .460), .7, clair=(.95, .90, 1.0))
    mk("fil", (.80, .72, .95), .5)
    dore("or_", (.90, .60, .20), .20)
    bois("wood", (.440, .270, .180), lo=.5, hi=1.6)
    gemme("lum", (.45, .30, .85), (.92, .80, 1.0), (1, 1, 1), 2.6, .10, .10, .3)
    etoffe_("e1", (.420, .060, .100), .7, clair=(1, .5, .5))
    etoffe_("e2", (.070, .180, .420), .7, clair=(.5, .7, 1))
    etoffe_("e3", (.400, .280, .070), .7, clair=(1, .85, .5))
    m, H_ = main_(((34, 30, 18, 12), (22, 26, 18, 3), (28, 28, 18, -5), (36, 30, 20, -13)), [(8, -2, -8), (20, -8, -5), (29, -14, 2), (36, -19, 9)], 1.25, "gant", "cuir", poignet=-28)
    m += manchette("manche", -24, -52, 12, 19, 7, 1.5, "or_", 3, .84, .9)
    TM = (((0, 0, 0), (0, 0, 0), 1.08), ((0, 0, 0), (0, 180, 0), 1.0), ((0, 0, 0), (0, 0, 10), 1.0), ((2, 6, 27), (0, 6, 0), 1.0))
    tr(m, *TM)
    B_ = place_pts(np.array([H_["PO"][-1]] + [P[-1] for P in H_["DO"]]), *TM)
    o = m
    PA = []
    for (x, z, y, k, e, an, dou) in ((-30, -36, -12, .84, "e2", (62, -34, 30, -8), (0, 1)), (1, -42, -20, .92, "e1", (40, -72, 8, -34), (1, 2, 3)), (32, -34, -10, .84, "e3", (30, -58, 34, -20), (3, 4))):
        p, A_ = pantin(k, an, "wood", "or_", "wood", e)
        r = (0, 0, 0)
        tr(p, ((x, y, z), (0, 0, 0), 1.0))
        o += p
        A_ = [a + V3(x, y, z) for a in A_]
        PA.append(A_)
        for a, d in zip((A_[0], A_[1], A_[2]), (dou * 3)[:3] if len(dou) < 3 else (dou[1], dou[0], dou[2])):
            q = B_[d]
            o.append(tu([q, (q + a) / 2 + (0, 0, -1.0), a], .42, 6, "lum", 16))
    for q in B_:
        o.append(H.blob(tuple(q), 1.6, "lum", sub=3))
    vue(53, 32, 2)
    C_ = [proj(q)[0] for q in B_]

    def av(T):
        halo(T, (0, .25), .8, (1.0, .78, 1.7), .5, 1.7)

    def ap(T):
        for q in C_:
            halo(T, q, .09, (1.3, 1.05, 2.1), .7, 1.5)
            etoile(T, q, .09, (2.4, 2.1, 2.8), .7, 0, .1)
        poussiere(T, 20, (1.8, 1.5, 2.5), 6)
    signe_("marionnettiste", o, "astre", 108, (0, .2), k=.75, av=av, ap=ap, expo=1.6, omb=(-60, .25))


@cle("duo_parfait")
def duo_parfait():
    """Deux guerriers dos a dos dans une meme cape."""
    base()
    argente("blanc_", (.66, .64, .78), .20, clair=(1, 1, 1))
    ferre("nuit_", (.060, .045, .125), .26, clair=(.66, .56, .95), ao=5)
    dore("or_", (.92, .62, .22), .18)
    nacre("cape", 1.0, .7)
    etoffe_("bas_", (.095, .080, .140), .8)
    acier("acier", (.70, .70, .80), .10, lo=.6, hi=1.4)
    lumi("filv", (.86, .74, 1.0), 4.5)
    lumi("oeil", (.92, .84, 1.0), 9.0)
    o, EP = [], []
    for s, mat, ot in ((-1, "blanc_", "nuit_"), (1, "nuit_", "blanc_")):
        v, Q = homme(dict(bassin=(0, 0, 94), torse=(0, 1.5, 132), hd=(-9, 0, 92), gd=(-15, -10, 52), pd=(-17, 2, 9), gg=(14, -4, 52), pg=(19, 8, 9), od=(-.35, -1, 0), og=(.4, -1, 0),
                          cd=(-29, -6, 118), md=(-14, -26, 116), cg=(28, -8, 120), mg=(12, -27, 124)), pas=1.0, muscle=.8)
        p = vetu(v, Q, mat, "bas_", mat, "or_", capuche=False, jupe=20, pli=.10, k=1.08)
        h = v.new()                                         # heaume pointu
        h.add(ell((0, -1, 168), (11.4, 13, 14)))
        h.add(limb([(0, 0, 176), (0, 3, 186), (0, 7, 194)], [7, 4, .8], 10), 4)
        h.sub(box((0, -15, 168), (8, 6, 1.5), .5), .4)
        h.sub(box((0, -15, 160), (1.2, 6, 7), .5), .4)
        p.append(h.mesh(h.D, M[mat], 20000))
        p.append(H.blob((0, -6, 168), (8.4, 6, 2.2), "oeil", sub=3))
        for q in (1, -1):
            for k in range(3):
                p.append(place(H.blob((0, 0, 0), (11 - k, 11.5 - k, 5), mat, sub=3), (q * (20 + k * 2.8), 1, 148 - k * 5.6), (0, q * (30 + k * 10), 0)))
        l, P, N, a, b = lamx([(0, 0), (0, 32), (0, 64), (0, 74)], [4.6, 4.2, 3.6, .1], [4.6, 4.2, 3.6, .1], [1.5, 1.4, 1.2, .1], "acier", 40)
        e = [l, tu([(0, -1.6, 3), (0, -1.5, 64)], [.9, .3], 6, "filv"), H.limb([(-13, 0, -1), (0, 0, 0), (13, 0, -1)], [1.4, 2.2, 1.4], "or_", 12, 20, 0), H.limb([(0, 0, 0), (0, 0, -20)], [2.0, 2.0], "nuit_", 12, 10, 0), H.blob((0, 0, -22), 3.0, "or_", sub=3)]
        TE_ = (((0, 0, 0), (20, 0, 0), 1.0), ((0, 0, 0), (0, -s * 6, 0), 1.0), ((-1, -28, 122), (0, 0, 0), 1.0))
        tr(e, *TE_)
        p += e
        T_ = (((0, -25, 0), (0, 0, 0), 1.0), ((0, 0, 0), (0, 0, s * 60), 1.0))
        tr(p, *T_)
        o += p
        EP.append((TE_, T_))
    G, t, f = toge([(24, 151), (37, 143), (43, 118), (48, 80), (58, 40), (74, 4)], 13, (.03, .17), 5, 0, vent=(0, 0), ecr=.48)
    # la cape : les deux epaules et le derriere ; ouverte devant pour chacun
    a = np.arctan2(G[..., 1], G[..., 0])
    n_, m_ = G.shape[:2]
    dos_ = (np.sin(a) > -.15)
    c = np.where((np.arange(n_)[:, None] > n_ * .93), 1.0, 0.0)[..., None]
    cr = f * .5 + .5
    C = np.array((.170, .080, .400)) * (.45 + .9 * np.clip(cr, 0, 1))[..., None]
    C = C * (1 - c) + np.array((.92, .66, .28)) * c
    F = [(i * m_ + j, i * m_ + (j + 1) % m_, i * m_ + m_ + (j + 1) % m_, i * m_ + m_ + j) for i in range(n_ - 1) for j in range(m_) if dos_[i, j]]
    q = peint_(mesh("cape", G.reshape(-1, 3) + (0, 8, 0), F, M["cape"]), C.reshape(-1, 3))
    apply_mod(q, "SOLIDIFY", thickness=1.4, offset=0)
    o.append(q)
    for s in (1, -1):                                       # le col commun, d'or
        o.append(tu([(s * 2, 12, 151), (s * 20, 9, 151), (s * 36, -4, 146)], 2.0, 8, "or_"))
    TR = (((0, 0, -49), (0, 0, 0), .50),)
    tr(o, *TR)
    vue(52, 32, 5)
    P_ = [pt((0, 0, 72), *te, *t_, *TR) for te, t_ in EP]

    def av(T):
        au_sol(-.92, .8, .08, .7)(T)
        halo(T, (0, .2), .7, (1.2, .95, 1.9), .7, 1.6)

    def ap(T):
        for q in P_:
            etoile(T, q, .18, (2.5, 2.2, 2.9), .9, 0, .07)
        poussiere(T, 22, (1.8, 1.5, 2.6), 5)
    signe_("duo_parfait", o, "astre", 109, (0, .2), k=.8, av=av, ap=ap, expo=1.6, omb=None)


@cle("chasse")
def chasse():
    """Un oeil de rapace dont la pupille est une etoile."""
    base()
    nacre("nacre", 1.0, .20)
    nacre("plume_", 1.0, .75)
    gemme("blanc_g", (.70, .60, .95), (1.0, .96, 1.0), (1, 1, 1), 2.4, .06, .08, .2)
    mk("noir", (.010, .006, .020), .35)
    cuir("paup", (.060, .034, .085), hi=2.6)
    R = 27
    n, m = 150, 300                                         # le globe : iris fibreux, violet au bord et or au coeur
    t, a = np.meshgrid(np.linspace(0, PI * .62, n), np.linspace(0, 2 * PI, m, endpoint=False), indexing="ij")
    r = np.sin(t)
    fi = .5 + .5 * np.sin(a * 46 + 3 * bruit(np.cos(a) * 3, np.sin(a) * 3 + r * 2, 3, 4)) * np.clip(r * 2, 0, 1)
    b = bruit(np.cos(a) * 9 * (1 + r), np.sin(a) * 9 * (1 + r), 3, 7)
    q = np.clip(r / .80, 0, 1)
    C0, C1, C2 = np.array((1.0, .72, .24)), np.array((.62, .24, .90)), np.array((.090, .030, .30))
    c = np.where((q < .55)[..., None], C0 + (C1 - C0) * (q / .55)[..., None] ** 1.4, C1 + (C2 - C1) * ((q - .55) / .45)[..., None])
    c = c * (.45 + .75 * fi + .5 * b)[..., None]
    k = sstep(.80, .86, r)[..., None]
    c = c * (1 - k) + np.array((.03, .015, .05)) * k
    d = 1 + (.018 * (fi - .5) * np.clip(1 - np.abs(q - .6) * 2, 0, 1)) - .10 * sstep(.70, .0, r) * .5
    G = np.stack([np.cos(a) * r * R * d, -np.cos(t) * R * d, np.sin(a) * r * R * d], -1)
    o = [tisse(G, "nacre", True, 0, c, .07)]
    s_ = etoile8(12.5, 2.4, "blanc_g", 2400)
    o.append(place(etoile8(15.0, 1.6, "noir", 2000), (0, -R * .93, 0)))
    o.append(place(s_, (0, -R * .93 - 1.8, 0)))
    # paupieres : deux bourrelets de cuir ; l'arcade tombe et donne le regard dur
    hp = [(-37, -6, 1), (-26, -17, 13), (-6, -25, 21), (14, -24, 18), (30, -13, 5), (39, -2, -7)]
    bp = [(-37, -6, 1), (-26, -15, -15), (-6, -21, -24), (12, -20, -24), (28, -12, -16), (39, -2, -7)]
    for P in (hp, bp):
        for j, (e, w_) in enumerate(((0, 3.4), (4.4, 3.2), (8.4, 3.4))):
            S_ = np.array([V3(*p) * (1 + e / 34, 1, 1 + e / 26) + (0, e * .55, 0) for p in P])
            o.append(displace_(tu(S_, [1.2, w_, w_ * 1.1, w_, 1.4], 14, "paup", 70), .35, 2.2, j))
    o.append(tu([V3(*p) * (.985, 1, .97) + (0, -1.4, 0) for p in hp], [.4, 1.1, 1.2, 1.0, .4], 8, "noir", 60))
    # plumes autour, couchees vers la droite
    g = rg(9)
    L_ = []
    c0, c1, c2 = np.array((.030, .016, .060)), np.array((.200, .110, .400)), np.array((.66, .52, .95))
    for k in range(560):
        an = g.uniform(0, 2 * PI)
        q = g.uniform(1.04, 2.1)
        p = V3(math.cos(an) * 41 * q, 4 + 10 * (q - 1) - (6 if math.sin(an) > .2 else 0), math.sin(an) * 31 * q - .16 * math.cos(an) * 41 * q * .6)
        d = V3(math.cos(an) * .55 + .75, -.20, math.sin(an) * .75 - .10 + (.25 if math.sin(an) > 0 else -.1))
        d /= np.linalg.norm(d)
        l = g.uniform(10, 17) * (1 + .3 * (q - 1))
        tt = np.clip(g.normal(.45, .28), 0, 1)
        L_.append(([p, p + d * l * .5 + (0, -2.4, 0), p + d * l + (0, .4, -1.0)], g.uniform(1.7, 2.9), c0, (c1 * (1 - tt) + c2 * tt) * g.uniform(.7, 1.15)))
    o.append(brins(L_, "plume_", 5, 12, .5, .14, 5))
    ar = Vol((-52, -34, 6), (52, 12, 42), .9)               # l'arcade
    ar.add(limb([(-44, -14, 13), (-22, -25, 25), (4, -30, 28), (28, -22, 17), (46, -8, 3)], [2.2, 5.0, 6.0, 5.2, 2.0], 24))
    ar.D = (ar.D + .7 * np.abs(bruit_v(ar, 4, 1, 3, 3))).astype(np.float32)
    o.append(ar.mesh(ar.D, M["paup"], 20000))
    TR = (((0, 0, 1), (0, 0, 0), 1.0), ((0, 0, 0), (0, 0, -8), 1.0))
    tr(o, *TR)
    vue(43, 32, 0)
    c_ = pt((0, -R - 2, 0), *TR)

    def ap(T):
        halo(T, c_, .30, (1.2, .95, 2.0), .14, 1.5)
        etoile(T, c_, .44, (2.5, 2.2, 2.9), .55, 0, .035)
        halo(T, c_ + (-.21, .26), .06, (2.6, 2.6, 2.8), .9, 2.0)
        poussiere(T, 16, (1.8, 1.5, 2.6), 5)
    signe_("chasse", o, "astre", 110, (0, 0), ap=ap, expo=1.6, omb=(-60, .3), k=.7)


@cle("echo")
def echo_():
    """Une voix devenue onde de lumiere dans une gorge de pierre."""
    base()
    pierre_("roc", (.110, .085, .165), patine=(.040, .028, .075), seuil=.4)
    lumi("onde", (.80, .62, 1.0), 2.0)
    g = rg(7)
    o = []
    for k, (y, R, n, s) in enumerate(((-20, 50, 11, 27), (8, 42, 11, 23), (36, 35, 12, 20), (66, 30, 12, 18), (100, 27, 12, 17))):     # la gorge : des anneaux de roc qui s'enfoncent
        for i in range(n):
            a = (i + .5 * (k % 2) + g.uniform(-.2, .2)) * 2 * PI / n
            q = rock(900 + k * 40 + i, (s * g.uniform(.85, 1.25), s * 1.5, s * g.uniform(1.0, 1.6)), 15, 4, .5, .92, .03, .05, M["roc"])
            r = R * g.uniform(.96, 1.10) * (1 + .10 * math.cos(2 * a))
            place(q, (0, 0, 0), (g.uniform(-14, 14), math.degrees(-a) + 90, g.uniform(-14, 14)))
            o.append(place(q, (math.cos(a) * r, y + g.uniform(-5, 5), math.sin(a) * r)))
    W_ = []
    for k, (y, R) in enumerate(((-14, 33), (14, 27.5), (42, 23), (72, 20), (104, 18))):                # les ondes
        a = np.linspace(0, 2 * PI, 160)
        r = R * (1 + .030 * np.sin(a * 9 + k * 2) + .018 * np.sin(a * 23 + k))
        P = np.c_[np.cos(a) * r, y + 1.6 * np.sin(a * 5 + k), np.sin(a) * r * .94]
        o.append(tu(P, 1.35 - .12 * k, 8, "onde"))
        W_.append(P)
        point((0, y + 8, 0), (.80, .62, 1), 7 - k * .6, 6)
    TR = (((0, 0, 0), (0, 0, -7), 1.0),)
    tr(o, *TR)
    vue(50, 40, 3)
    c = pt((0, 130, 0), *TR)

    def ap(T):
        halo(T, c, .30, (1.4, 1.05, 2.3), .55, 1.5)
        halo(T, c, .10, (2.6, 2.4, 3.0), .8, 1.4)
        rayons(T, c, (1.5, 1.2, 2.4), .25, 5, 7, .9)
        for k, P in enumerate(W_):
            q = np.array([pt(p, *TR) for p in P[::6]])
            filet_(T, q, [.05 - .006 * k] * 3, (1.1, .80, 2.0), .28, 1.5)
        etoile(T, c, .20, (2.6, 2.4, 3.0), .9, 0, .07)
        poussiere(T, 26, (1.8, 1.5, 2.6), 6)
    signe_("echo", o, "astre", 111, tuple(c), ap=ap, expo=1.75, omb=(-60, .2))


@cle("ombre_portee")
def ombre_portee():
    """Un personnage traverse un mur en y laissant une trouee de tissu."""
    base()
    pierre_("mur", (.100, .090, .155), patine=(.040, .032, .070), seuil=.4)
    etoffe_("robe", (.360, .230, .700), .7, clair=(.90, .78, 1.0), sombre=(.040, .016, .110))
    etoffe_("bas_", (.110, .090, .170), .8)
    cuir("cuir_", (.090, .055, .080), hi=2.4)
    argente("or_", (.72, .68, .84), .22)
    mk("trou", (.006, .004, .012), .95)
    etoffe_("ourlet", (.420, .250, .800), .6, clair=(.95, .80, 1.0))
    gemme("fil", (.45, .30, .85), (.92, .80, 1.0), (1, 1, 1), 3.0, .10, .10, .3)
    lumi("oeil", (.92, .84, 1.0), 8.0)
    lumi("jour", (.80, .60, 1.0), 1.5)
    J = dict(bassin=(0, 0, 92), torse=(-6, 0, 128), cou=(-9, 0, 148), tete=(-13, -2, 163), hd=(-8, -5, 90), gd=(-31, -9, 66), pd=(-34, 0, 26), hg=(8, 5, 90), gg=(20, 9, 52), pg=(44, 16, 22),
             ed=(-24, -8, 142), cd=(-40, -18, 122), md=(-55, -26, 138), eg=(12, 8, 142), cg=(30, 14, 124), mg=(38, 12, 98), od=(-1, -.2, 0), og=(-.7, 0, -.7))
    # le mur : pierres equarries, percees a la forme de celui qui passe
    s_, Q0 = homme({k: (p[0] * 1.0, 0, p[2]) if k not in ("od", "og") else p for k, p in J.items()}, pas=1.2)
    sil = s_.D[:, int((0 - s_.lo[1]) / s_.h)] - 8.5         # coupe a y = 0 : la silhouette, un peu large
    v = Vol((-84, -9, -2), (84, 9, 196), 1.0)
    X2, Z2 = np.meshgrid(v.ax[0], v.ax[2], indexing="ij")
    from_ = np.stack([np.clip((X2 - s_.lo[0]) / s_.h, 0, s_.n[0] - 1.01), np.clip((Z2 - s_.lo[2]) / s_.h, 0, s_.n[2] - 1.01)], -1)
    i, f_ = np.floor(from_).astype(int), from_ - np.floor(from_)
    S2 = sum(sil[i[..., 0] + a, i[..., 1] + b] * (f_[..., 0] if a else 1 - f_[..., 0]) * (f_[..., 1] if b else 1 - f_[..., 1]) for a in (0, 1) for b in (0, 1))
    S2 = np.maximum(S2, np.maximum(np.maximum(s_.lo[0] - X2, X2 - s_.lo[0] - s_.h * s_.n[0]), np.maximum(s_.lo[2] - Z2, Z2 - s_.lo[2] - s_.h * s_.n[2])))
    S2 = S2 + 1.6 * bruit(X2 / 7, Z2 / 7, 3, 4)
    rz = v.Z / 21.0
    ra = np.floor(rz)
    dx = np.abs(((v.X / 38.0 + .5 * (ra % 2) + .13 * np.sin(ra * 7)) % 1) - .5) * 38
    dz = np.abs((rz % 1) - .5) * 21
    j_ = np.maximum(dx - 17.6, dz - 9.2)
    blo = np.sin(np.floor(v.X / 38.0 + .5 * (ra % 2) + .13 * np.sin(ra * 7)) * 12.9 + ra * 78.2) * 1.8
    D = smax(np.broadcast_to(np.abs(v.Y) - 6.2 - blo, v.n), np.broadcast_to(j_, v.n), 2.2)
    D = np.minimum(D, np.broadcast_to(np.abs(v.Y + 0) - 3.0, v.n))
    D = D + bruit_v(v, 8, 1.3, 3, 4)
    D = smax(D, -np.broadcast_to(S2[:, None, :], v.n), .8).astype(np.float32)
    o = [v.mesh(D, M["mur"], 90000)]
    # l'ourlet : le bord du trou est une etoffe retroussee, piquee de fil
    E = np.broadcast_to(S2[:, None, :], v.n)
    b = np.sqrt((E - .6) ** 2 + ((v.Y + 7.5) * .8) ** 2) - 2.6 - .9 * np.sin(v.X * .6 + v.Z * .5)
    o.append(v.mesh(b.astype(np.float32), M["ourlet"], 30000))
    V = getV(o[-1])
    g = rg(4)
    I = g.permutation(np.flatnonzero(V[:, 1] < -9.4))
    T_ = []
    for k in I:
        if all(np.sum((V[k] - V[q]) ** 2) > 81 for q in T_):
            T_.append(k)
    gx, gz = np.gradient(S2, v.h)
    for k in T_:
        p = V[k]
        a, b_ = int(np.clip((p[0] - v.lo[0]) / v.h, 0, v.n[0] - 1)), int(np.clip((p[2] - v.lo[2]) / v.h, 0, v.n[2] - 1))
        n = V3(gx[a, b_], 0, gz[a, b_])
        n /= np.linalg.norm(n) + 1e-6
        o.append(tu([p + n * 7 + (0, 3.5, 0), p + n * 4.5 + (0, -1.0, 0), p - (0, 1.2, 0), p - n * 3.4 + (0, 1.5, 0)], .95, 7, "fil", 12))
        if g.random() < .30:                                # fils qui pendent
            o.append(tu([p, p - n * 5 + (0, -3, -4), p - n * 7 + (g.uniform(-3, 3), -4, -g.uniform(12, 24))], [.8, .7, .3], 6, "fil", 12))
    # celui qui passe, deja dehors
    v2, Q = homme(J, pas=1.0)
    p = vetu(v2, Q, face=(-.80, -.62, -.05), jupe=26, seed=4)
    for s, dz_ in ((-1, 0), (1, 6)):
        p.append(ruban([(0, 6 * s, 146 - dz_), (14, 8 * s, 134 - dz_), (30, 9 * s, 126), (48, 6 * s, 122 - dz_), (64, 2 * s, 128 - dz_ * 2)], [7, 13, 15, 14, 8], "robe", None, .3, .6, 34, 15, .9, 4 + s, ax=(0, .5, 1)))
    TP = (((-52, -44, -3), (0, 0, 0), .92),)
    for x in (-3.0, 3.0):
        p.append(H.blob(tuple(Q["tete"] + V3(-.80, -.62, 0) * 9.0 + V3(.62, -.80, 0) * x + (0, 0, .5)), (1.7, 1.7, 1.0), "oeil", sub=2))
    tr(p, *TP)
    o += p
    TR = (((17, 0, -50), (0, 0, 0), .52), ((0, 0, 0), (0, 0, -16), 1.0))
    tr(o, *TR)
    vue(50, 32, 4)
    c = pt((0, 4, 110), *TR)
    point(tuple(place_pts(np.array([(4., -8, 110)]), *TR)[0]), (.80, .62, 1), 8, 8)

    def av(T):                                              # la lumiere de l'autre cote, par la trouee
        halo(T, c, .95, (1.25, .85, 2.3), .95, 2.2)
        halo(T, c, .50, (2.2, 1.9, 2.8), .55, 1.8)
        rayons(T, c, (1.4, 1.0, 2.4), .5, 9, 11, 1.0)

    def ap(T):
        rayons(T, c, (1.4, 1.1, 2.3), .12, 5, 7, .9)
        etincelles(T, 26, c, .9, (.86, .74, 1), 5, 200, .8, .005, .035, 1.9, .2)
    signe_("ombre_portee", o, "astre", 112, tuple(c), av=av, ap=ap, expo=1.75, omb=None)


@cle("sangsue")
def sangsue():
    """Une gueule de velours rouge qui boit une etoile."""
    base()
    matiere("velours", (.330, .012, .030), .75, lo=.40, hi=2.0, clair=(1.0, .22, .32), sombre=(.030, .001, .006), ao=9, arete=.8, relief=.5, ech_r=1.4)
    matiere("dedans", (.180, .006, .030), .35, lo=.5, hi=1.6, clair=(1, .3, .4), sombre=(.010, .0, .004), ao=8, vernis=.6)
    matiere("croc", (.78, .72, .74), .30, lo=.6, hi=1.3, clair=(1, 1, 1), sombre=(.20, .10, .14), ao=5)
    dore("or_", (.90, .60, .20), .20)
    gemme("blanc_g", (.70, .60, .95), (1.0, .96, 1.0), (1, 1, 1), 2.2, .06, .08, .2)
    n, m = 210, 260                                         # le corps : un tuyau de velours qui se retourne a la gueule
    prof = [(3, 118, 0), (10, 104, 0), (17, 86, 0), (22, 64, 0), (25, 42, 0), (28, 22, 0), (33, 6, 0), (38, -4, 0), (38.5, -10, 0), (34, -13, 0), (28, -10, 0), (23, -2, 0), (17, 12, 0), (11, 30, 0), (6, 50, 0)]
    S_ = spline(np.array(prof, float), n)
    t = np.linspace(0, 1, n)
    a = np.linspace(0, 2 * PI, m, endpoint=False)
    T_, A_ = np.meshgrid(t, a, indexing="ij")
    R, Y_ = S_[:, 0][:, None], S_[:, 1][:, None]
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(S_[:, :2], axis=0), axis=1))])[:, None]
    an = np.where(T_ < .52, 1.0, .35)
    rid = np.abs(np.sin(s / 9.0 * PI)) ** .7 * 2.4 * an * sstep(0, .08, T_)
    fr = 1.5 * np.sin(A_ * 26 + 1.5 * np.sin(T_ * 9)) * np.exp(-((T_ - .60) / .10) ** 2) + 1.1 * bruit(np.cos(A_) * 2, np.sin(A_) * 2 + s / 18, 3, 5)
    R = np.maximum(R + rid + fr, .5)
    y = np.maximum(Y_, 0)
    G = np.stack([np.cos(A_) * R + 14 * np.sin(y / 44) - .0016 * y ** 2 * 2.6, Y_ + 0 * R, np.sin(A_) * R + .0052 * y ** 2 * 1.0], -1)
    k = int(n * .66)
    o = [tisse(G[:k], "velours", True, 0), tisse(G[k - 1:], "dedans", True, 0)]
    g = rg(5)
    for ring, (r, yy, N_, l) in enumerate(((29.5, -9.5, 17, 15), (23.0, -1.0, 14, 12), (17.0, 11, 11, 9))):
        for i in range(N_):
            q = (i + .5 * (ring % 2)) * 2 * PI / N_ + g.normal() * .04
            d = V3(-math.cos(q) * .80, -.62 + .12 * ring, -math.sin(q) * .80)
            o.append(pique((math.cos(q) * r, yy, math.sin(q) * r), tuple(d), l * g.uniform(.85, 1.15), l * .19, "croc", (0, .10, 0)))
    a2 = np.linspace(0, 2 * PI, 200)                        # un galon d'or cousu sur la levre
    i = int(n * .50)
    P = G[i][np.linspace(0, m - 1, 200).astype(int)] * 1.0
    o.append(tu(np.concatenate([P, P[:2]]) + (0, -1.0, 0), 1.1, 7, "or_"))
    e = place(etoile8(17, 4.2, "blanc_g", 3000), (0, 0, 0), (0, 14, 0))
    e2 = place(etoile8(17, 4.2, "blanc_g", 3000), (0, 0, 0), (0, 14, 90))
    o += pose([e, e2], (0, -22, 0), (12, 0, 14))
    TR = (((0, 0, -2), (0, 0, 0), .98), ((0, 0, 0), (0, 0, -30), 1.0), ((-7, 0, 0), (10, 0, 0), 1.0))
    tr(o, *TR)
    vue(52, 32, 5)
    c = pt((0, -22, 0), *TR)
    point(tuple(place_pts(np.array([(0., -22, 0)]), *TR)[0]), (.95, .85, 1), 12, 6)

    def ap(T):
        g = rg(3)
        for i in range(16):                                 # la lumiere est aspiree
            q = g.uniform(0, 2 * PI)
            p0 = c + np.array((math.cos(q), math.sin(q))) * g.uniform(.55, .95)
            p1 = c + np.array((math.cos(q + .9), math.sin(q + .9))) * .22
            filet_(T, [p0, (p0 + p1) / 2 + np.array((math.cos(q + 1.6), math.sin(q + 1.6))) * .10, p1], [.002, .012, .003], (1.7, 1.4, 2.5), g.uniform(.4, .9), 1.2)
        halo(T, c, .26, (1.6, 1.3, 2.3), .35, 1.5)
        etoile(T, c, .42, (2.6, 2.3, 3.0), .9, 14, .055)
    signe_("sangsue", o, "astre", 113, tuple(c), ap=ap, expo=1.65, omb=(-60, .3), k=.65)


@cle("tresor")
def tresor():
    """Un coffre eventre, un flot d'or cousu ensemble."""
    base()
    bois("wood", (.150, .070, .055), hi=2.0)
    ferre("fer_", (.110, .100, .165), .30, clair=(.80, .74, 1.0))
    dore("or_", (1.0, .66, .20), .16)
    nacre("piece", 1.0, .30)
    mk("noir", (.010, .006, .016), .9)
    gemme("fil", (.45, .30, .85), (.92, .80, 1.0), (1, 1, 1), 3.4, .10, .10, .3)
    o = []
    W, D_, H_ = 40, 25, 30
    for i, x in enumerate(np.linspace(-W + 5, W - 5, 8)):   # la facade : planches brisees au milieu
        br = 6 + abs(i - 3.5) * 5.6 if abs(i - 3.5) < 3 else H_
        o.append(place(block(9.6, 3.6, min(br + (i % 2) * 3, H_), 20 + i, M["wood"], 9, .45), (x, -D_, 0)))
        o.append(place(block(9.6, 3.6, H_, 40 + i, M["wood"], 9, .45), (x, D_, 0)))
    for s in (1, -1):
        for j, y in enumerate(np.linspace(-D_ + 6, D_ - 6, 4)):
            o.append(place(block(3.6, 12, H_, 60 + j + s, M["wood"], 9, .45), (s * W, y, 0)))
        o.append(place(block(6.5, 6.5, H_ + 2, 70 + s, M["fer_"], 9, .3), (s * W, -D_, -1)))
        o.append(place(block(6.5, 6.5, H_ + 2, 72 + s, M["fer_"], 9, .3), (s * W, D_, -1)))
    o.append(place(block(W * 2, D_ * 2, 3, 80, M["wood"], 9, .2), (0, 0, -1)))
    for s in (1, -1):                                       # la ferrure du devant, arrachee
        o.append(tu([(s * W, -D_ - 3, 24), (s * 26, -D_ - 3, 24), (s * 18, -D_ - 7, 26), (s * 13, -D_ - 16, 33)], [2.6, 2.6, 2.4, 1.2], 8, "fer_", 30))
    c = []                                                  # le couvercle, rejete en arriere
    n, m = 14, 30
    for i in range(7):
        a = math.radians(6 + i * 28)
        q = block(W * 2 + 4, 4, 13.4, 90 + i, M["wood"], 9, .4)
        place(q, (0, 0, -6.7))
        place(q, (0, 0, 0), (math.degrees(a), 0, 0))
        c.append(place(q, (0, -math.cos(a) * 23, math.sin(a) * 17)))
    for x in (-W, 0, W):
        a = np.radians(np.linspace(0, 180, 30))
        c.append(tu(np.c_[0 * a + x, -np.cos(a) * 25.5, np.sin(a) * 20], 2.8, 8, "fer_"))
    pose(c, (0, 23, 0), (0, 0, 0))
    pose(c, (0, 0, 0), (-68, 0, 0))
    o += pose(c, (0, D_ - 2, H_ + 1))
    p0 = lathe([(.01, -.7), (5.2, -.7), (5.4, -.3), (5.4, .3), (5.2, .7), (4.5, .7), (4.3, .35), (.01, .35)], 30, M["piece"])
    P = getV(p0)
    r = np.hypot(P[:, 0], P[:, 1])
    peint_(p0, np.array((.78, .33, .045)) * (.70 + .55 * (r > 4.4))[:, None] * (1 - .35 * np.exp(-((r - 4.3) / .5) ** 2))[:, None])
    g = rg(8)
    pos = []
    for i in range(330):                                    # le tas, puis la coulee par la breche
        if i < 140:
            x, y = g.uniform(-34, 34), g.uniform(-20, 20)
            z = 24 + 12 * math.exp(-(x / 22) ** 2 - ((y + 2) / 16) ** 2) - 6 * max(0, -y / 20) * math.exp(-(x / 16) ** 2) + g.uniform(-2, 1)
            rx = (g.normal() * 22, g.normal() * 22, g.uniform(0, 360))
        else:
            t = g.uniform(0, 1) ** .8
            x = g.normal() * (9 + 17 * t)
            y = -20 - 34 * t + g.normal() * 1.5
            z = np.interp(t, (0, .25, .55, 1), (27, 17, 6, 1.5)) * math.exp(-(x / (24 + 14 * t)) ** 2) + g.uniform(-1, 1.6)
            rx = (np.interp(t, (0, .4, .7, 1), (-20, -46, -25, 0)) + g.normal() * 16, g.normal() * 18, g.uniform(0, 360))
        pos.append(((x, y, z), rx, g.uniform(1.25, 1.50)))
    o.append(multitude(p0, pos, g.uniform(.75, 1.25, len(pos))))
    F_ = []                                                 # le fil qui coud le flot
    for k in range(3):
        L = []
        for j in range(17):
            t = j / 16
            x = (k - 1) * (6 + 15 * t) + 5.0 * math.sin(j * 1.3 + k * 2)
            y = -21 - 35 * t
            z = np.interp(t, (0, .25, .55, 1), (29, 19.5, 8.5, 3)) * math.exp(-(x / (24 + 14 * t)) ** 2) + (5.4 if j % 2 == 0 else -1.0)
            L.append((x, y - (1.5 if j % 2 == 0 else 0), z))
        o.append(tu(L, 1.6, 8, "fil", 150))
        F_.append(L)
    TR = (((0, 5, -26), (0, 0, 0), .92), ((0, 0, 0), (0, 0, 24), 1.0), ((3, 0, 0), (0, 0, 0), 1.0))
    tr(o, *TR)
    vue(52, 32, 22)
    c_ = pt((0, -30, 20), *TR)
    point(tuple(place_pts(np.array([(0., -10, 46)]), *TR)[0]), (1, .74, .36), 9, 8)

    def av(T):
        au_sol(-.72, .95, .14, .7)(T)
        halo(T, (0, .35), .7, (1.6, 1.0, .9), .6, 1.6)

    def ap(T):
        halo(T, c_, .45, (1.6, .85, .22), .16, 1.6)
        for L, i in ((F_[0], 6), (F_[1], 4), (F_[2], 8), (F_[1], 12)):
            etoile(T, pt(L[i], *TR), .13, (2.4, 2.1, 2.9), .85, 0, .08)
        etincelles(T, 26, c_, .9, (1, .80, .40), 5, 90, .9, .005, .03, 2.0, .15)
    signe_("tresor", o, "astre", 114, (0, .3), av=av, ap=ap, expo=1.6, omb=(-60, .3), k=.8)


@cle("archiviste")
def archiviste():
    """Un livre dont les pages sont des tissus brodes."""
    base()
    cuir("cuir_", (.110, .035, .120), hi=2.4)
    dore("or_", (.92, .62, .22), .18)
    nacre("page", 1.0, .75)
    matiere("fil", (.200, .040, .620), .40, lo=.6, hi=1.5, clair=(.70, .48, 1.0), sombre=(.05, .008, .20), ao=3, emis=.25)
    dore("filo", (.94, .52, .10), .30)
    o = []
    for s in (1, -1):                                       # la couverture
        q = [place(block(44, 60, 2.6, 5 + s, M["cuir_"], 9, .2), (s * 23, 0, -4.5))]
        for y in (-28, 28):
            q.append(place(block(9, 9, 3.6, 8, M["or_"], 9, .3), (s * 41, y, -5)))
        pose(q, (0, 0, 0), (0, -s * 7, 0))
        o += q
    o.append(place(lathe([(4.0, -30), (4.6, -29), (4.6, 29), (4.0, 30)], 30, M["cuir_"]), (0, 0, -6), (90, 0, 0)))

    def page(s, haut, lev, seed, brode=True, fin=1.0):
        n, m = 150, 170                                     # t : de la reliure au bord ; w : de bas en haut
        t, w = np.meshgrid(np.linspace(0, 1, n), np.linspace(-1, 1, m), indexing="ij")
        x = t * 40 * fin
        z = haut * np.sin(np.clip(t * 1.15, 0, 1) * PI * .5) ** .55 * np.exp(-t * .55) * 1.35 + lev * t ** 2.2 + .7 * np.sin(w * 6 + seed + t * 3) * t + 1.1 * bruit(t * 3 + seed, w * 3, 3, seed)
        x = x - lev * .30 * t ** 3
        y = w * 27.5 + .8 * np.sin(t * 7 + seed) * w
        fr = np.clip((t - .96) / .04, 0, 1)
        c = np.array((.40, .35, .47)) * (.80 + .16 * np.sin(t * 420) * np.sin(w * 380) + .16 * bruit(t * 30, w * 4, 3, seed) + .10 * bruit(t * 4, w * 40, 3, seed + 1))[..., None]
        bo = np.minimum(np.minimum(np.abs(t - .92), np.abs(t - .10)), np.abs(np.abs(w) - .90) * .7)
        ga = (bo < .016) & (t > .09) & (t < .935) & (np.abs(w) < .925)
        c = np.where(ga[..., None], (.34, .030, .16), c)
        c = c * (.35 + .65 * sstep(0, .16, t))[..., None]
        G = np.stack([s * x, y, z + 0 * fr], -1)
        q = [tisse(G, "page", False, .5, c)]
        f = lambda a, b: V3(*[np.interp(a * (n - 1), np.arange(n), G[:, int(np.clip((b + 1) / 2 * (m - 1), 0, m - 1)), i]) for i in range(3)]) + (0, 0, .55)
        return q, f
    g = rg(3)
    for s in (1, -1):
        for i, (h, l) in enumerate(((1.5, 0), (3.5, 1.0), (5.5, 2.0), (8.0, 3.0))):
            q, f = page(s, h, l, 3 + i + (s > 0) * 7, fin=1 - .012 * i)
            o += q
    ff = {}
    for s in (1, -1):
        ff[s] = page(s, 8.0, 3.0, 6 + (s > 0) * 7, fin=1 - .036)[1]
    for ob in [k for k in bpy.data.objects if k.name.startswith("etoffe") and k not in o]:
        bpy.data.objects.remove(ob)
    for s in (1, -1):
        for (a0, b0, r, k, mt) in ((.52, .40, .34, 8, "fil" if s > 0 else "filo"), (.52, -.44, .26, 6, "filo" if s > 0 else "fil")):
            for j in range(k):                              # rosace
                an = j * 2 * PI / k + .2
                for w_ in (-.30, 0, .30):
                    P = [ff[s](a0 + math.cos(an + w_ * u * (1 - u) * 4) * r * u * .74, b0 + math.sin(an + w_ * u * (1 - u) * 4) * r * u) for u in np.linspace(.14, 1, 7)]
                    o.append(tu(P, [.45, .95, .80, .40], 6, mt, 16))
            P = [ff[s](a0 + math.cos(q) * r * .74 * 1.16, b0 + math.sin(q) * r * 1.16) for q in np.linspace(0, 2 * PI, 40)]
            for j in range(0, 39, 2):
                o.append(tu([P[j], P[j + 1]], .80, 6, mt, 4))
    # une page de tissu se souleve, son fil court dans l'air
    q, f3 = page(1, 9, 30, 21)
    pose(q, (0, 0, 0), (0, 0, 0))
    o += q
    e = f3(1.0, .2)
    L = [tuple(e), tuple(e + (-3, -4, 9)), tuple(e + (-16, -4, 17)), tuple(e + (-32, 0, 18)), tuple(e + (-48, 2, 25)), tuple(e + (-66, 0, 24))]
    o += corde(L, .85, "fil", 2, 5)
    o.append(ruban([(2, 20, 8), (1, -4, 9), (0, -26, 5), (3, -36, -6), (-2, -40, -22)], [2.6, 2.6, 2.8, 2.8, 2.8], "page", ((.45, .03, .10), (.62, .06, .14), (.45, .03, .10)), .1, .1, 60, 7, .5, 4, ax=(1, 0, 0)))
    TR = (((0, 0, -2), (0, 0, 0), .92), ((0, 0, 0), (0, 0, 20), 1.0), ((-1, 0, -6), (0, 0, 0), 1.0))
    tr(o, *TR)
    vue(51, 32, 36)
    c = pt((0, 0, 8), *TR)
    pl = place_pts(np.array([(0., -4, 40)]), *TR)[0]
    point(tuple(pl), (.86, .72, 1), 5, 6)

    def av(T):
        au_sol(-.62, .95, .14, .7)(T)
        rayons(T, c, (1.6, 1.3, 2.3), .7, 5, 6, 1.1)

    def ap(T):
        halo(T, c, .40, (1.2, .95, 1.9), .12, 1.6)
        for s in (1, -1):
            etoile(T, pt(tuple(ff[s](.52, .40)), *TR), .12, (2.4, 2.1, 2.9), .8, 0, .08)
        for k in (2, 4):
            etoile(T, pt(L[k], *TR), .10, (2.4, 2.1, 2.9), .8, 0, .09)
        poussiere(T, 28, (1.8, 1.5, 2.6), 6, (-.8, .8, -.2, 1))
    signe_("archiviste", o, "astre", 115, (0, .15), av=av, ap=ap, expo=1.6, omb=(-60, .3), k=.75)


@cle("bouclier_vivant")
def bouclier_vivant():
    """Une cloche de verre epaisse posee sur une fleur."""
    base()
    verre("verre", (.90, .88, 1.0), 1.0)
    dore("or_", (.92, .62, .22), .18)
    bois("wood", (.110, .055, .060), hi=2.2)
    nacre("nacre", 1.0, .35)
    matiere("tige", (.060, .200, .080), .5, clair=(.5, .9, .5), ao=4)
    lumi("coeur_", (1.0, .82, .40), 5.0)
    etoffe_("mousse", (.050, .110, .060), .9)
    o = [lathe([(.01, -46), (35, -46), (37, -44), (37, -41), (33, -39), (32, -36), (35, -34), (35.5, -31), (33, -30), (.01, -30)], 90, M["wood"])]
    displace_(o[0], .3, 7)
    for z, r in ((-42.5, 37.2), (-32.5, 35.4)):
        o.append(place(rond(r, 1.0, "or_", (0, 0, 0), (0, 0, 0)), (0, 0, z)))
    o.append(displace_(place(H.blob((0, 0, 0), (17, 17, 5), "mousse", sub=5), (0, 0, -29)), 1.4, 3, 5))
    ti = [(2, 0, -28), (-2, -1, -14), (3, 0, 0), (0, -2, 13)]
    o.append(tu(ti, [1.8, 1.5, 1.3, 1.5], 10, "tige"))
    fl = TE.fleur((0, -3, 15), 21, (0, -1, .30), ((.42, .10, .72), (.80, .50, 1.0), (1.0, .92, 1.0)), "coeur_", 3, 6, "nacre")
    fl2 = TE.fleur((0, -5.5, 15.8), 13, (0, -1, .30), ((.60, .24, .90), (.95, .74, 1.0), (1.0, .98, 1.0)), "coeur_", 6, 6, "nacre")
    o += fl + fl2
    for s, z in ((1, -16), (-1, -8)):
        f = feuille_v(17, 5.5, np.array((.07, .30, .11)), 3 + s)
        o.append(place(f, (0, -1, z), (-14, s * 58, 0)))
    pr = [(31.5, -30), (32.5, -28), (31, -10), (30.5, 8), (28, 24), (21, 37), (10, 45), (.01, 47.5)]
    g = lathe([(p[0], p[1]) for p in lisse2(pr, 80)], 130, M["verre"], cap=False)
    apply_mod(g, "SOLIDIFY", thickness=3.0, offset=-1)
    o += [g, H.blob((0, 0, 51), 4.6, "verre", sub=4), place(lathe([(3.4, -1), (4.4, -.4), (4.4, .6), (3.0, 1.4)], 30, M["or_"], cap=False), (0, 0, 47)), place(rond(32.8, 1.3, "or_", (0, 0, 0), (0, 0, 0)), (0, 0, -29.2))]
    TR = (((0, 0, -2), (0, 0, 0), .93), ((0, 0, 0), (0, 5, 0), 1.0))
    tr(o, *TR)
    vue(52, 32, 9)
    c = pt((0, -8, 15), *TR)
    point(tuple(place_pts(np.array([(0., -20, 20)]), *TR)[0]), (1, .84, .70), 9, 5)
    G_ = [pt((x, 0, z), *TR) for x, z in ((-31, -26), (-31, -8), (-29, 12), (-24, 30), (-12, 43), (0, 47))]
    D_ = [pt((x, 0, z), *TR) for x, z in ((31.5, -26), (31, -8), (29.5, 12), (24, 30), (12, 43), (0, 47))]

    def av(T):
        halo(T, c, .7, (1.4, 1.05, 2.0), .7, 1.6)
        au_sol(-.88, .7, .08, .7)(T)

    def ap(T):                                              # le verre, epais : liseres, reflets
        filet_(T, G_, [.016, .022, .022, .012], (1.5, 1.4, 2.1), .9, 1.0)
        filet_(T, D_, [.012, .016, .016, .010], (1.2, 1.1, 1.9), .7, 1.0)
        A_ = np.array(G_) * .86 + np.array(c) * .14 + (.0, -.02)
        filet_(T, A_[1:5], [.004, .040, .030, .004], (1.7, 1.7, 2.3), .75, .9)
        B_ = np.array(D_) * .88 + np.array(c) * .12
        filet_(T, B_[1:4], [.004, .016, .004], (1.4, 1.4, 2.2), .6, .9)
        halo(T, c, .22, (1.6, 1.2, 1.6), .35, 1.5)
        etoile(T, A_[3], .18, (2.6, 2.5, 3.0), .9, 0, .07)
        poussiere(T, 18, (2.0, 1.6, 2.4), 6, (-.5, .5, -.4, .6))
    signe_("bouclier_vivant", o, "astre", 116, tuple(c), av=av, ap=ap, expo=1.5, vrai=True, k=.65, omb=(-60, .2))


@cle("pyromane")
def pyromane():
    """Un feu follet blanc et or qui saute d'une tete a l'autre."""
    base()
    pierre_("buste_", (.120, .095, .185), patine=(.050, .035, .090), seuil=.4, relief=.6)
    etoffe_("robe", (.085, .055, .160), .8, clair=(.60, .46, 1.0))
    mk("trou", (.006, .004, .012), .95)
    lumi("oeil", (1.0, .88, .62), 7.0)
    o, C_ = [], []
    for k, (x, y, z, rz, s) in enumerate(((-33, 16, -9, 34, .78), (1, -16, -17, -4, .90), (35, 14, -7, -38, .78))):       # trois tetes, vues d'un peu haut
        v = Vol((-30, -20, -40), (30, 22, 24), .65)
        v.add(ell((0, 1, 3), (9.8, 11.6, 12.6)))
        v.add(ell((0, -3, -6), (7.2, 7.4, 7.4)), 4)
        v.add(limb([(0, 2, -8), (0, 3, -20)], [6.6, 7.4], 6), 3)
        v.add(limb([(-23, 3, -30), (0, 3, -23), (23, 3, -30)], [8, 10, 8], 14), 6)
        v.add(ell((0, 3, -36), (24, 11, 12)), 6)
        v.add(limb([(0, -10.2, 2), (0, -13.2, -3.2)], [1.4, 2.2], 5), 1.4)
        v.add(limb([(-6.4, -8.2, 4.4), (0, -10.6, 4.6), (6.4, -8.2, 4.4)], [1.5, 1.7, 1.5], 10), 1.6)
        for q in (1, -1):
            v.sub(ell((q * 4.0, -11.2, 1.0), (2.6, 2.4, 1.7)), .9)
            v.add(ell((q * 9.9, 1.5, 0), (1.5, 2.8, 3.6)), .8)
        v.sub(limb([(-3.2, -10.6, -8), (0, -11.8, -8.2), (3.2, -10.6, -8)], [.5, .8, .5], 7), .4)
        v.D = (v.D + bruit_v(v, 5, .35, k)).astype(np.float32)
        p = [v.mesh(v.D, M["buste_"], 40000)]
        p.append(v.mesh(np.maximum(v.D - 1.6 + .8 * np.sin(v.X * .5 + v.Z * .2), v.Z + 19 + .010 * v.X ** 2 + .9 * np.sin(v.X * .4)).astype(np.float32), M["robe"], 16000))
        for q in (1, -1):
            p.append(H.blob((q * 4.0, -9.6, 1.0), (1.7, .9, .9), "oeil", sub=2))
        T_ = (((0, 0, 0), (0, 0, rz), s), ((x, y, z), (0, 0, 0), 1.0))
        tr(p, *T_)
        o += p
        C_.append((T_, V3(x, y - 2, z + 16 * s)))
    vue(52, 32, 8)
    H3 = [proj(q)[0] for _, q in C_]
    for q, k in ((C_[1][1], 26), (C_[2][1], 9), (C_[0][1], 7)):
        point(tuple(q + (0, -8, 14)), (1, .84, .55), k * .55, 5)
    PAL = [(0, (.10, .03, .16)), (.25, (.55, .12, .20)), (.5, (1.35, .46, .08)), (.75, (1.9, 1.15, .30)), (1, (2.6, 2.3, 1.5))]

    def av(T):
        halo(T, (0, .25), .8, (1.2, .60, .60), .22, 1.6)

    def ap(T):
        a, b, c = H3
        for p, q, h in ((a, b, .40), (b, c, .46)):          # le bond, en arche
            m = (p + q) / 2 + (0, h)
            P = [p + (0, .04), p * .72 + m * .28 + (-.02, h * .30), m, q * .72 + m * .28 + (.02, h * .30), q + (0, .04)]
            filet_(T, P, [.03, .09, .10, .09, .03], (1.5, .70, .20), .22, 1.4)
            filet_(T, P, [.008, .022, .026, .020, .006], (2.2, 1.5, .55), .75, 1.1)
        for p, k in ((b, 1.0), (a, .50), (c, .62)):
            L = langues(p + (0, -.03), 90, 9 if k == 1 else 6, .62 * k, .110 * k, .55, int(k * 10), .3, .16 * k)
            feu(T, L, PAL, int(k * 10), .10, 1.05, 2.4, .62, .5)
        q = b + (0, .22)                                    # le follet : un coeur blanc, deux yeux
        halo(T, q, .12, (2.4, 1.9, 1.1), .55, 1.4)
        for s in (1, -1):
            y = np.hypot((X - q[0] - s * .045) / .018, (Y - q[1] - .01) / .032)
            T.couvre(np.array((.20, .06, .10)), sstep(1.1, .8, y) * .92)
        etincelles(T, 40, b + (0, .3), .9, (1, .84, .50), 5, 90, 1.1, .006, .045, 2.3, .15)
    signe_("pyromane", o, "astre", 117, (0, .25), av=av, ap=ap, expo=1.35, omb=(-60, .25), k=.40)


@cle("transcendance")
def transcendance():
    """Un corps en lotus dont l'esprit de lumiere se detache."""
    base()
    etoffe_("robe", (.105, .060, .230), .7, clair=(.66, .50, 1.0), sombre=(.010, .004, .030))
    mk("peau_", (.170, .110, .150), .55, lo=.5, hi=1.6, ao=5)
    dore("or_", (.92, .62, .22), .20)
    pierre_("roc", (.105, .085, .160), patine=(.045, .032, .080), seuil=.4)
    v = Vol((-52, -44, -6), (52, 26, 112), .8)
    v.add(limb([(0, 2, 12), (0, 3, 34), (0, 2, 58), (0, 2, 70)], [15.5, 13, 17, 12], 20, ((0, 1, 0), .72)))
    v.add(limb([(-19, 2, 68), (0, 2, 71), (19, 2, 68)], [8, 10, 8], 10), 6)
    v.add(limb([(0, 2, 72), (0, 0, 84)], [6.2, 5.6], 6), 4)
    v.add(ell((0, -1.5, 93), (8.6, 10, 11.6)), 2.5)
    for s in (1, -1):
        v.add(limb([(s * 9, 0, 9), (s * 26, -10, 8), (s * 41, -20, 8)], [10.5, 9.5, 7.2], 16), 4)          # cuisses
        v.add(limb([(s * 41, -20, 8), (s * 22, -28, 6.5), (s * 2, -30, 7.5), (-s * 10, -27, 11)], [7.0, 6.6, 4.6, 3.8], 18), 3)
        v.add(limb([(s * 20, 2, 67), (s * 27, -1, 47), (s * 30, -12, 27)], [7.6, 5.8, 4.6], 14), 4)
        v.add(limb([(s * 30, -12, 27), (s * 33, -20, 18), (s * 35, -25, 17)], [4.4, 3.6, 3.0], 8), 3)
    D = (v.D + .3 * bruit_v(v, 6, 1, 3)).astype(np.float32)
    o = [v.mesh(D, M["peau_"], 60000)]
    fr = 1.2 * np.abs(bruit_v(v, 10, 1, 4, 3)) + .8 * np.sin(v.X * .30 + v.Z * .22)
    R = np.maximum(np.maximum(v.Z - 72 + .010 * v.X ** 2 + 10 * np.exp(-((v.X - 3) / 8) ** 2) * (v.Y < 0), -(v.Y + 24.5) - 40 * (np.abs(v.X) > 14)), -99)
    R = np.maximum(R, 22 - np.sqrt((np.abs(v.X) - 34) ** 2 + (v.Y + 22) ** 2 + (v.Z - 17) ** 2) - 12.5)
    o.append(v.mesh(np.maximum(D - 1.7 - fr * .6, R).astype(np.float32), M["robe"], 50000))
    o.append(filet(v, D - 2.0 - fr * .6, .3, R + .8, .8, "or_", 8000))
    o.append(place(rond(8.7, 1.0, "or_", (0, 0, 0), (0, 0, 0), ecr=1.12), (0, -1.2, 98)))
    TR = (((0, 0, -43), (0, 0, 0), .60),)
    r_ = [place(rock(77, (74, 54, 20), 21, 5, .5, .92, .03, .05, M["roc"]), (0, -4, -10))]
    tr(o, *TR)
    tr(r_, *TR)
    vue(50, 32, 5)
    lumiere(**FAM["astre"]["l"])
    es = photo(o, 48)                                       # l'esprit : la meme forme, en lumiere, qui s'eleve
    c0 = pt((0, 0, 60), *TR)
    e = transforme(es, 1.26, 0.0, .46)

    def av(T):
        halo(T, (0, .35), .85, (1.2, .95, 1.9), .7, 1.6)
        for r, k in ((.62, .8), (.50, .6)):
            anneau(T, (0, .42), r, .014, (.95, .80, 1.0), 1.0, k * .8, 5, .4)
        spectre_(T, e, .92)

    def ap(T):
        for i in range(7):                                  # fils de lumiere entre le corps et l'esprit
            x = (i - 3) * .045
            filet_(T, [c0 + (x * .6, .20), c0 + (x * 1.6 + .03 * math.sin(i * 2), .36), c0 + (x * 2.2, .56)], [.004, .014, .004], (1.8, 1.5, 2.6), .8, 1.2)
        etoile(T, pt((0, -8, 96), *TR) * 1.26 + (0, .48), .20, (2.6, 2.4, 3.0), .9, 0, .07)
        poussiere(T, 34, (1.9, 1.6, 2.6), 6, (-.7, .7, -.3, 1))
    signe_("transcendance", o + r_, "astre", 118, (0, .35), av=av, ap=ap, expo=1.65, omb=(-60, .2), k=.65)


@cle("champion")
def champion():
    """Un poing leve couronne de rayons."""
    base()
    mk("peau_", (.340, .190, .150), .52, lo=.55, hi=1.5, edge=.7, ao=6, bump=.25, cavity=.9)
    mk("ongle", (.50, .34, .28), .35)
    nacre("nacre", 1.0, .75)
    dore("or_", (.94, .64, .22), .16)
    gemme("blanc_g", (.60, .48, .85), (.95, .90, 1.0), (1, 1, 1), 2.6, .06, .08, .4)
    m, H_ = main_(POING, [(9, -4, -7), (17, -12, 0), (13.5, -21.5, 4.5), (3.5, -24.5, 5.5)], .4, "peau_", "peau", poignet=-70, ongle="ongle", bruit_=.35, larg=1.06)
    v, D = H_["v"], H_["D"]
    o = m
    a = np.linspace(0, 2 * PI * 5.5, 260)                   # bandes d'etoffe blanche autour du poignet
    n_ = 9
    zz = np.linspace(-58, -17, len(a))
    P = np.array([v.onto(D, [(0, 0, z)], (math.cos(b), math.sin(b), 0), 1.0, 34)[0] for b, z in zip(a, zz)])
    ce = P * (0, 0, 1)
    N_ = P - ce
    N_ /= np.linalg.norm(N_, axis=1)[:, None]
    w = np.linspace(-4.6, 4.6, n_)
    G = P[:, None] + w[None, :, None] * V3(0, 0, 1) + N_[:, None] * (.8 * np.cos(w / 4.6 * 1.2) + .4 * np.sin(np.arange(len(a)) * .7)[:, None] * .5)[..., None]
    c = np.array((.36, .33, .46)) * (.66 + .28 * np.cos(w / 4.6 * 1.5))[None, :, None] * (1 + .12 * bruit(np.arange(len(a))[:, None] / 6, w[None] * 2, 3, 3))[..., None]
    o.append(tisse(G, "nacre", False, .8, c))
    o.append(ruban([P[-1] + (1, 0, 0), P[-1] + (9, -4, -6), P[-1] + (18, -5, -4), P[-1] + (28, -2, -13), P[-1] + (40, 0, -10)], [4.0, 4.6, 5.0, 5.0, 4.0], "nacre", ((.30, .27, .40), (.44, .40, .54), (.30, .27, .40)), .2, .3, 40, 11, .6, 5, ax=(0, .3, 1)))
    TR = (((0, 0, 19), (0, 0, 0), 1.16), ((0, 0, 0), (0, 9, 0), 1.0), ((0, 0, 0), (0, 0, 16), 1.0), ((0, 0, -9), (0, 0, 0), 1.0))
    tr(o, *TR)
    c_ = V3(0, 14, 24)
    K = []
    for i in range(13):                                     # la couronne : treize rais de cristal
        q = math.radians(-24 + i * 19)
        l = 24 if i % 2 == 0 else 14
        d = V3(math.cos(q), 0, math.sin(q))
        K.append(vers(lathe([(.01, 0), (3.2 if i % 2 == 0 else 2.2, l * .30), (.01, l)], 4, M["or_"], smooth=False), tuple(c_ + d * 31), tuple(d)))
        K.append(H.blob(tuple(c_ + d * 28.4), 1.9, "or_", sub=3))
    K.append(tu([tuple(c_ + V3(math.cos(q), 0, math.sin(q)) * 28.4) for q in np.radians(np.linspace(-30, 210, 70))], 1.2, 8, "or_"))
    o += K
    vue(52, 32, -5)
    f = pt((0, 0, 24))

    def av(T):
        halo(T, f, .62, (1.4, 1.1, 2.2), .55, 1.6)
        rayons(T, f, (2.0, 1.7, 2.6), 1.0, 5, 6, 1.3)

    def ap(T):
        for i in (0, 4, 6, 8, 12):
            q = math.radians(-24 + i * 19)
            etoile(T, pt(tuple(c_ + V3(math.cos(q), 0, math.sin(q)) * 52)), .10, (2.5, 2.3, 2.9), .85, 0, .08)
        etincelles(T, 30, f, 1.0, (.95, .84, 1), 5, 90, 1.0, .005, .04, 2.2, .3)
    signe_("champion", o, "astre", 119, tuple(f), av=av, ap=ap, expo=1.6, omb=(-60, .3), k=.65)


# ================================================================== Reliques


@cle("r_epee")
def r_epee():
    """Grands ciseaux de guerre, noirs et or."""
    base()
    matiere("noir_a", (.030, .032, .046), .22, .95, lo=.5, hi=2.6, clair=(.62, .70, .95), sombre=(.002, .002, .004), ao=5, rayures=.5, relief=.25)
    dore("or_", (.94, .60, .18), .16)
    acier("fil_l", (.82, .86, .95), .10, lo=.7, hi=1.3)
    cuir("rouge", (.200, .020, .030), hi=2.2)
    gemme("bleu", (.01, .06, .40), (.10, .45, 1.0), (.85, .97, 1), 2.4, .06, .05, .5)
    o, PO = [], []
    for s in (1, -1):                                       # deux epees courbes, nouees par un rivet
        A = [5.4, 7.0, 8.8, 7.0, 4.2, .15]
        a_, b_ = (A, [3.6, 4.0, 4.6, 3.8, 2.4, .15]) if s < 0 else ([3.6, 4.0, 4.6, 3.8, 2.4, .15], A)
        l, P, N, a, b = lamx([(0, -14), (s * -.6, 6), (s * -3.0, 28), (s * -3.4, 48), (0, 64), (s * 5.0, 76)], a_, b_, [2.8, 2.8, 2.5, 2.0, 1.4, .15], "noir_a", 80)
        g = -b if s > 0 else a                              # le tranchant, dehors
        k = slice(16, 79)
        q = [l, tu(np.c_[P[k, 0] + N[k, 0] * g[k], 0 * P[k, 0], P[k, 1] + N[k, 1] * g[k]], [.5, 1.0, .9, .3], 7, "fil_l")]
        for j in range(16, 74, 9):                          # dents d'or au dos
            h = (a if s > 0 else -b)[j]
            p = (P[j, 0] + N[j, 0] * h, 0, P[j, 1] + N[j, 1] * h)
            sgn = 1 if h > 0 else -1
            q.append(pique(p, (N[j, 0] * sgn, 0, N[j, 1] * sgn + .9), 5.6, 1.7, "or_"))
        S_ = np.c_[P[14:70, 0] - .15 * s, 0 * P[14:70, 0] - 2.7, P[14:70, 1]]
        q.append(tu(S_ + np.c_[1.3 * np.sin(np.arange(56) * .45), 0 * S_[:, 0], 0 * S_[:, 0]], [.3, .85, .7, .3], 6, "or_"))
        q.append(H.limb([(0, 0, -8), (s * 7, 0, -22), (s * 11, 0, -36), (s * 13, 0, -50)], [4.8, 3.6, 3.6, 3.6], "rouge", 18, 40, .2))
        for t in np.linspace(.35, .95, 7):
            c = spline([(0, 0, -8), (s * 7, 0, -22), (s * 11, 0, -36), (s * 13, 0, -50)], 60)
            i = int(t * 58)
            q.append(vers(bague(0, 3.7, 1.0, "or_"), tuple(c[i]), tuple(c[i + 1] - c[i])))
        q.append(place(rond(10.5, 2.9, "noir_a", (0, 0, 0), (90, 0, 0), ecr=1.25), (s * 17, 0, -62), (0, s * -12, 0)))
        q.append(place(rond(10.7, 1.1, "or_", (0, -2.8, 0), (90, 0, 0), ecr=1.25), (s * 17, 0, -62), (0, s * -12, 0)))
        q.append(H.limb([(s * 3, 0, -13), (s * 14, 0, -11), (s * 22, 0, -4)], [2.8, 2.4, .3], "or_", 14, 24, 0))
        T_ = (((0, -s * 2.0, 0), (0, -s * 21, 0), 1.0),)
        tr(q, *T_)
        o += q
    o += [place(lathe([(.01, -3), (7.4, -3), (8.0, 0), (6.4, 2.4), (5.0, 2.8), (4.6, 1.8), (.01, 1.8)], 40, M["or_"]), (0, -5.0, 0), (90, 0, 0)), H.blob((0, -7.4, 0), (4.4, 2.6, 4.4), "bleu", sub=4)]
    TR = (((0, 0, -3), (0, 0, 0), .67), ((0, 0, 0), (0, 16, 0), 1.0), ((0, 0, 0), (0, 0, -12), 1.0))
    tr(o, *TR)
    vue(52, 32, 3)
    c = pt((0, -10, 0), *TR)

    def ap(T):
        halo(T, c, .16, (.3, .9, 2.0), .7, 1.5)
        etoile(T, c, .16, (1.6, 2.2, 3.0), .8, 0, .08)
        etoile(T, pt((31, 0, 69), *TR), .17, (2.4, 2.5, 2.8), .9, 0, .07)
        etoile(T, pt((-31, 0, 69), *TR), .12, (2.4, 2.5, 2.8), .8, 0, .07)
    signe_("r_epee", o, "relique", 201, ap=ap, expo=1.85, omb=(-60, .2), kgl=1.2, kdl=1.2)


@cle("r_arc")
def r_arc():
    """Un arc composite charge de trois traits."""
    base()
    matiere("corne", (.052, .060, .085), .26, .4, lo=.45, hi=2.2, clair=(.55, .68, 1.0), sombre=(.004, .005, .012), ao=6, relief=.5, vernis=.7)
    dore("or_", (.94, .60, .18), .16)
    argente("argent", (.62, .66, .76), .18, clair=(1, 1, 1))
    cuir("rouge", (.200, .024, .030), hi=2.2)
    lumi("filv", (.40, .74, 1.0), 4.0)
    gemme("bleu", (.01, .06, .40), (.10, .45, 1.0), (.85, .97, 1), 2.6, .06, .05, .5)
    nacre("nacre", 1.0, .5)
    o = []
    for s in (1, -1):                                       # la branche, le retour, la corne
        P = [(0, 0, s * 8), (7, 0, s * 20), (6, 0, s * 36), (-7, 0, s * 52), (-16, 0, s * 60), (-15, 0, s * 69)]
        o.append(H.limb(P, [3.4, 4.6, 4.4, 3.4, 2.5, 1.0], "corne", 22, 80, .2))
        o.append(tu([(9.6, -2.6, s * 20), (8.8, -2.6, s * 36), (-4, -2.2, s * 52), (-13, -1.6, s * 61)], [.5, 1.2, 1.1, .4], 8, "or_", 60))
        S_ = spline(P, 60)
        for t, r in ((9, 4.6), (22, 5.4), (38, 4.8), (50, 3.6)):
            d = S_[t + 1] - S_[t]
            o.append(vers(lathe([(r * .9, -2.2), (r * 1.12, -1.6), (r * 1.18, 0), (r * 1.12, 1.6), (r * .9, 2.2)], 30, M["argent"], cap=False), tuple(S_[t]), tuple(d)))
        o.append(pique((9, 0, s * 27), (1, 0, s * .8), 13, 2.6, "or_"))
        o.append(H.blob((6.6, -4.2, s * 27), (2.6, 1.8, 3.4), "bleu", sub=3))
        o.append(tu([(-16.4, 0, s * 62), (-30, 0, s * 30), (-41, 0, 0)], .75, 7, "filv", 30))
    o.append(H.limb([(0, 0, -11), (-1.6, 0, 0), (0, 0, 11)], [3.8, 4.3, 3.8], "rouge", 20, 40, .3))
    o.append(place(tours(4.4, 9, .7, "or_"), (-1, 0, -6)))
    F_ = []
    for k, (dz, an) in enumerate(((7, 13), (0, 0), (-7, -13))):                # trois traits en eventail
        L = 74
        f = [H.limb([(0, 0, 0), (0, 0, L)], [1.15, 1.15], "corne", 12, 20, 0)]
        t = lathe([(.01, -2), (1.7, -2), (2.0, 0), (4.6, 5), (2.4, 9), (.01, 21)], 4, M["argent"], smooth=False)
        f.append(place(t, (0, 0, L)))
        f.append(place(rond(2.0, .8, "or_", (0, 0, 0), (0, 0, 0)), (0, 0, L - 1)))
        for j in range(3):
            a = j * 120 + 30
            q = ruban([(0, 0, 4), (4.0, 0, 5), (4.4, 0, 14), (0.6, 0, 20)], [.2, 2.4, 2.2, .2], "nacre", ((.10, .30, .80), (.65, .85, 1.0), (.10, .30, .80)), .05, .02, 20, 7, .4, j, (.10, .2), .3, ax=(.6, 0, 1), rib=0)
            f.append(place(q, (0, 0, 0), (0, 0, a)))
        T_ = (((0, 0, 0), (0, 90 - an, 0), 1.0), ((-40, -1.2 + .2 * k, dz * .28), (0, 0, 0), 1.0))
        tr(f, *T_)
        o += f
        F_.append(T_)
    TR = (((4, 0, 0), (0, 0, 0), .80), ((0, 0, 0), (0, -32, 0), 1.0), ((0, 0, 0), (0, 0, 16), 1.0))
    tr(o, *TR)
    vue(52, 32, 4)
    E = [pt((0, 0, 86), *t_, *TR) for t_ in F_]
    c = pt((-41, 0, 0), *TR)

    def ap(T):
        for e in E:
            filet_(T, [e - (e - c) * .55, e], [.008, .040], (.30, .75, 1.7), .55, 1.4)
            halo(T, e, .10, (.5, 1.0, 2.0), .7, 1.5)
            etoile(T, e, .14, (2.0, 2.4, 3.0), .85, 0, .08)
        halo(T, c, .13, (.5, 1.0, 2.0), .7, 1.5)
    signe_("r_arc", o, "relique", 202, ap=ap, expo=1.8, omb=(-60, .2))


@cle("r_baton")
def r_baton():
    """Un sceptre ou tournent neuf petits soleils."""
    base()
    dore("or_", (.94, .60, .18), .16)
    matiere("laque", (.020, .030, .110), .24, .2, lo=.5, hi=2.2, vernis=.8, creux=.9, clair=(.30, .45, 1.0))
    lave("soleil", (.95, .36, .04), (1.0, .82, .36), .16, .42, 3.2, bosse=.3)
    gemme("coeur_", (.60, .20, .02), (1.0, .62, .16), (1, .97, .80), 2.6, .05, .05, .4)
    argente("argent", (.62, .66, .76), .18, clair=(1, 1, 1))
    o = LD.hampe_noble(-104, 2, 3.7, "laque", ((-4, 1.4), (-34, 1.0), (-42, .6), (-80, 1.0)), torsade=2)
    o.append(lathe([(3.4, 0), (6.0, 3), (11.0, 9), (12.0, 12), (9.6, 13), (5, 9)], 36, M["or_"], cap=False))
    for i in range(6):                                      # une corolle qui porte le grand soleil
        a = i * PI / 3 + .3
        d = V3(math.cos(a), math.sin(a), 0)
        o.append(tu([d * 8 + (0, 0, 9), d * 16 + (0, 0, 16), d * 15.5 + (0, 0, 27), d * 11 + (0, 0, 33)], [2.6, 2.2, 1.4, .2], 9, "or_", 30))
    o.append(displace_(place(H.blob((0, 0, 0), 11.5, "coeur_", sub=5), (0, 0, 24)), .2, 5))
    ORB = (((0, 0, 0), (20, -16, 0), 1.0), ((0, 0, 24), (0, 0, 0), 1.0))
    q = [rond(31, .75, "argent", (0, 0, 0), (0, 0, 0), n=140), rond(33.4, .4, "or_", (0, 0, 0), (0, 0, 0), n=140)]
    S_ = []
    for i in range(9):
        a = i * 2 * PI / 9 + .22
        p = V3(math.cos(a) * 32, math.sin(a) * 32, 0)
        r = 4.7
        q.append(H.blob(tuple(p), r, "soleil", sub=4))
        for k in range(8):                                  # petites pointes
            b = k * PI / 4
            d = V3(math.cos(b), 0, math.sin(b))
            w = pique((0, 0, 0), tuple(d), r * (1.75 if k % 2 == 0 else 1.45), 1.1, "or_")
            q.append(place(w, tuple(p + d * r * .4 + (0, 0, 0))))
        S_.append(p)
    tr(q, *ORB)
    o += q
    TR = (((-6, 0, -10), (0, 0, 0), .88), ((0, 0, 0), (0, 24, 0), 1.0))
    tr(o, *TR)
    vue(50, 32, 10)
    c = pt((0, 0, 24), *TR)
    L_ = [pt(p, *ORB, *TR) for p in S_]
    point(tuple(place_pts(np.array([(0., -18, 24)]), *TR)[0]), (1, .70, .28), 10, 5)

    def av(T):
        halo(T, c, .55, (1.5, .75, .18), .55, 1.6)
        rayons(T, c, (1.6, .9, .3), .45, 5, 6, .9)

    def ap(T):
        halo(T, c, .26, (1.7, .9, .24), .55, 1.5)
        etoile(T, c, .22, (2.7, 2.2, 1.2), .8, 0, .07)
        for q in L_:
            halo(T, q, .115, (1.8, .85, .2), .55, 1.5)
        for q in L_[::3]:
            etoile(T, q, .11, (2.6, 2.0, 1.0), .7, 0, .09)
    signe_("r_baton", o, "relique", 203, tuple(c), av=av, ap=ap, expo=1.6, k=.75)


@cle("r_plastron")
def r_plastron():
    """Un plastron taille dans la peau d'un geant de pierre."""
    base()
    pierre_("roc", (.150, .150, .170), patine=(.055, .100, .095), seuil=.42, relief=1.0)
    lave("veine", (.120, .125, .150), (.16, .85, .90), .050, .070, 6.0, bosse=1.0)
    dore("or_", (.90, .56, .17), .20)
    cuir("cuir_", (.070, .040, .032), hi=2.2)
    gemme("vert", (.01, .16, .20), (.10, .85, .90), (.85, 1, 1), 2.6, .06, .05, .5)
    v = Vol((-48, -32, -44), (48, 26, 52), .7)
    g = buste(v)
    R, cou, emm = bords_buste(v, -40)
    n = rg(6)
    D = (g.D * .95 - 1.2).astype(np.float32)
    P = np.stack(np.broadcast_arrays(v.X, v.Y, v.Z), -1).reshape(-1, 3)
    # dalles : cellules irregulieres, fentes profondes, faces planes
    C_ = np.array([(x + n.normal() * 3, -14 + abs(x) * .25, z + n.normal() * 3) for z in range(-38, 46, 15) for x in range(-36 + (z % 2) * 7, 40, 15)])
    d = np.sqrt(((P[:, None] - C_[None]) ** 2).sum(2)) if len(P) < 2e6 else None
    if d is None:
        d1, d2, i1 = np.full(len(P), 1e9, np.float32), np.full(len(P), 1e9, np.float32), np.zeros(len(P), np.int32)
        for i, c in enumerate(C_):
            e = np.linalg.norm(P - c, axis=1).astype(np.float32)
            m = e < d1
            d2 = np.where(m, d1, np.minimum(d2, e))
            i1 = np.where(m, i, i1)
            d1 = np.where(m, e, d1)
    else:
        s_ = np.sort(d, 1)
        d1, d2, i1 = s_[:, 0], s_[:, 1], d.argmin(1)
    b = (d2 - d1).reshape(v.n)
    h = (n.uniform(-1.4, 1.8, len(C_))[i1]).reshape(v.n)
    F = D + 3.6 * np.exp(-(b / 2.0) ** 2) - h + bruit_v(v, 5, 1.5, 3, 4)
    F = F.astype(np.float32)
    o = [plaque(v, F, -3.0, 1.2, np.maximum(R, v.Y - 9), "roc", 90000, 1.2), plaque(v, D, -2.5, -1.4, np.maximum(R + 1.5, v.Y - 8), "veine", 40000, .8)]
    o.append(filet(v, D - 2.0, 1.4, np.maximum(R, v.Y - 9) + 1.0, 1.9, "or_", 16000))
    o.append(plaque(v, D, .5, 3.6, np.maximum(np.maximum(np.abs(v.Z + 27 - .006 * v.X ** 2) - 4.2, R), v.Y - 8), "cuir_", 9000, .6))
    o.append(place(lathe([(.01, -2), (8.0, -2), (9.0, 0), (7.6, 2.4), (6.2, 2.8), (5.8, 1.6), (.01, 1.6)], 8, M["or_"], smooth=False), (0, -19.5, -27), (90, 22, 0)))
    o.append(place(taille(14, 6.4, 3, "vert"), (0, -23.5, 14), (90, 20, 0)))
    o.append(place(lathe([(6.4, -2.4), (8.8, -1.8), (9.4, 0), (8.8, 1.8), (6.4, 2.4)], 8, M["or_"], cap=False, smooth=False), (0, -21.5, 14), (90, 22, 0)))
    for s in (1, -1):                                       # epaules : blocs bruts et pointes
        o.append(place(rock(60 + s, (27, 31, 19), 21, 6, .5, .92, .04, .06, M["roc"]), (s * 32, 0, 33), (0, s * 30, 0)))
        for k, (x, z, l) in enumerate(((27, 43, 17), (35, 40, 14), (41, 33, 11))):
            o.append(vers(rock(80 + k + (s > 0) * 5, (8.5, 8.5, l * 1.7), 11, 4, .4, .8, .03, .05, M["roc"]), (s * x, -2, z), (s * (.35 + .3 * k), -.1, 1)))
        o.append(tu(np.array([(s * 24, -13, 25), (s * 32, -16.5, 25), (s * 41, -11, 23)]), 1.7, 8, "or_", 20))
    TR = (((0, 0, -3), (0, 0, 0), .93), ((0, 0, 0), (0, 0, 20), 1.0))
    tr(o, *TR)
    vue(52, 32, -2)
    c = pt((0, -24, 14), *TR)

    def ap(T):
        halo(T, c, .26, (.18, 1.0, 1.2), .60, 1.5)
        etoile(T, c + (-.02, .03), .17, (1.5, 2.6, 2.8), .85, 0, .08)
        poussiere(T, 16, (.6, 1.8, 2.0), 5)
    signe_("r_plastron", o, "relique", 204, (0, .05), ap=ap, expo=1.8, omb=(-60, .25))


@cle("r_masque")
def r_masque():
    """Un masque lisse, sans yeux, qui avale la lumiere."""
    base()
    matiere("noir_m", (.012, .013, .022), .10, .9, lo=.5, hi=2.4, clair=(.45, .55, .95), sombre=(.001, .001, .003), ao=6, vernis=1.0)
    dore("or_", (.94, .60, .18), .16)
    lumi("filv", (.55, .60, 1.0), 2.0)
    v = Vol((-36, -36, -46), (36, 14, 46), .55)
    z = v.Z
    w = np.interp(v.ax[2], [-44, -36, -24, -8, 10, 26, 38, 44], [2, 11, 19.5, 26, 29, 27, 18, 4])[None, None, :]
    pr = np.interp(v.ax[2], [-44, -34, -20, -6, 6, 20, 36, 44], [6, 14, 19, 22, 21, 21, 14, 5])[None, None, :]
    q = np.sqrt((v.X / w) ** 2 + (np.minimum(v.Y, 0) / pr) ** 2)
    D = (q - 1) * np.minimum(w, pr) * .8
    D = D - 2.9 * np.exp(-(v.X / 3.2) ** 2 - ((z + 3) / 11) ** 2 - ((v.Y + 22) / 8) ** 2)                # l'arete du nez, a peine
    D = D + 2.2 * np.exp(-((np.abs(v.X) - 11) / 6.5) ** 2 - ((z - 5) / 5.5) ** 2) * (v.Y < 0)             # creux des yeux, sans yeux
    D = D + 1.1 * np.exp(-(v.X / 6) ** 2 - ((z + 22) / 3.0) ** 2) * (v.Y < 0)
    D = np.broadcast_to(D, v.n).astype(np.float32)
    o = [plaque(v, D, -2.0, 0.0, v.Y - 1.0, "noir_m", 90000, .8)]
    o.append(filet(v, D, .3, v.Y + 1.2, 1.8, "or_", 12000))
    o.append(filet(v, D, 1.4, v.Y + 5.0, .7, "or_", 8000))
    P = v.onto(D, [(0, 0, a) for a in np.linspace(43, 13, 20)], (0, -1, 0), .1, 60)
    o.append(tu(P, [1.2, .9, .2], 8, "or_"))
    for s in (1, -1):
        P = v.onto(D, [(s * x, 0, a) for x, a in lisse2([(0, 27), (9, 24), (17, 27), (23, 20)], 40)], (0, -1, 0), .1, 60)
        o.append(tu(P, [1.0, .9, .2], 8, "or_"))
        for k in range(4):                                  # rayons d'or autour du front
            a = math.radians(90 - s * (14 + k * 19))
            p = V3(math.cos(a) * 28, 0, 8 + math.sin(a) * 33)
            o.append(pique(tuple(p), (math.cos(a), .1, math.sin(a)), 15 - k * 2.4, 2.3, "or_"))
    TR = (((0, 6, -2), (0, 0, 0), .98), ((0, 0, 0), (0, 0, -20), 1.0), ((0, 0, 0), (0, 7, 0), 1.0))
    tr(o, *TR)
    vue(52, 32, 0)
    c = pt((0, -18, 4), *TR)

    def tourbillon(T, k, seed, r0, n):
        g = rg(seed)
        for i in range(n):                                  # la lumiere s'enroule et disparait dans le masque
            a, l = g.uniform(0, 2 * PI), g.uniform(1.2, 2.2)
            t = np.linspace(0, 1, 14)
            r = r0 * (1 - t) ** .8 + .10
            q = a + l * t
            filet_(T, np.c_[c[0] + np.cos(q) * r, c[1] + np.sin(q) * r * 1.05], [.002, .015, .010, .001], (1.0, 1.2, 2.4) if i % 3 else (1.9, 1.5, 2.4), g.uniform(.35, .9) * k, 1.2)

    def av(T):
        tourbillon(T, 1.0, 4, 1.35, 44)

    def ap(T):
        tourbillon(T, .45, 9, .95, 5)
        T.C *= (1 - .75 * np.exp(-(np.hypot(X - c[0], (Y - c[1]) * .9) / .20) ** 2))[..., None]
        etoile(T, pt((0, -6, 43), *TR), .13, (2.6, 2.1, 1.2), .8, 0, .08)
    signe_("r_masque", o, "relique", 205, tuple(c), av=av, ap=ap, expo=1.9, omb=None, k=1.2, kgl=1.4, kdl=1.4)


@cle("r_dague")
def r_dague():
    """Une dague noire au tranchant de lune."""
    base()
    matiere("noir_a", (.022, .024, .040), .20, .95, lo=.5, hi=2.6, clair=(.55, .66, 1.0), sombre=(.002, .002, .004), ao=5, rayures=.4, relief=.25)
    argente("argent", (.66, .70, .82), .16, clair=(1, 1, 1))
    lumi("lune", (.62, .80, 1.0), 7.0)
    gemme("perle_", (.30, .42, .75), (.80, .92, 1.0), (1, 1, 1), 2.2, .05, .05, .3)
    cuir("cuir_", (.040, .045, .090), hi=2.6)
    l, P, N, a, b = lamx([(0, 4), (3.0, 24), (4.0, 46), (0, 66), (-11, 84)], [5.6, 6.4, 7.2, 5.4, .1], [5.6, 6.8, 9.0, 7.6, .1], [2.6, 2.6, 2.2, 1.5, .1], "noir_a", 90)
    o = [l]
    k = slice(3, 89)
    S_ = np.c_[P[k, 0] - N[k, 0] * b[k] * .97, 0 * P[k, 0], P[k, 1] - N[k, 1] * b[k] * .97]
    o.append(tu(S_, [.7, 1.5, 1.9, 1.5, .3], 9, "lune"))
    for j in range(12, 76, 8):                              # phases de la lune, gravees
        r = 1.7 * (1 - abs(j - 44) / 60)
        o.append(place(rond(r, .38, "argent", (0, 0, 0), (90, 0, 0), a0=60, a1=300, n=30), (P[j, 0] + 1.2, -2.4, P[j, 1])))
    q = Vol((-30, -6, -16), (30, 6, 24), .5)                # la garde : un croissant couche, pointes en haut
    d1 = np.sqrt(q.X ** 2 + (q.Z - 12) ** 2) - 23
    d2 = np.sqrt(q.X ** 2 + (q.Z - 19) ** 2) - 21.5
    e = np.maximum(d1, -d2)
    q.D = np.broadcast_to(np.maximum(e, np.abs(q.Y) - .8 - np.minimum(3.0, np.maximum(-e, 0) * .9)), q.n).astype(np.float32)
    o.append(q.mesh(q.D, M["argent"], 26000))
    o.append(H.limb([(0, 0, -6), (0, 0, -20), (0, 0, -36)], [3.6, 4.3, 3.4], "cuir_", 20, 40, .2))
    o.append(place(tours(4.0, 13, .55, "argent", pas=2.1), (0, 0, -34)))
    o += [H.blob((0, -3.4, -5.5), (4.4, 3.0, 4.4), "perle_", sub=4), H.blob((0, 0, -42), 5.0, "perle_", sub=4)]
    for i in range(3):
        a_ = i * 2 * PI / 3 + .4
        d = V3(math.cos(a_), math.sin(a_), 0)
        o.append(tu([d * 3 + (0, 0, -35), d * 5.4 + (0, 0, -40), d * 3.4 + (0, 0, -47)], [1.4, 1.1, .3], 8, "argent", 20))
    TR = (((0, 0, -16), (0, 0, 0), .86), ((0, 0, 0), (0, 40, 0), 1.0), ((0, 0, 0), (0, 0, -14), 1.0))
    tr(o, *TR)
    vue(52, 32, 3)
    L_ = [pt(p, *TR) for p in S_[::12]]

    def av(T):                                              # une grande lune derriere, effacee
        p = np.array((-.22, .24))
        q = np.hypot(X - p[0], Y - p[1])
        m = sstep(.62, .60, q)
        T.couvre(np.array((.16, .26, .60)) * (.55 + .55 * bruit(X * 3, Y * 3, 4, 5) + .5 * sstep(.3, .62, q))[..., None], m * .75)
        halo(T, p, .85, (.35, .55, 1.3), .35, 1.8)

    def ap(T):
        filet_(T, L_, [.05, .07, .05], (.55, .85, 1.9), .60, 1.5)
        etoile(T, L_[-1], .18, (2.0, 2.4, 3.0), .9, 0, .07)
        etoile(T, L_[3], .11, (2.0, 2.4, 3.0), .8, 0, .08)
        etincelles(T, 14, L_[4], .6, (.6, .8, 1), 5, None, .5, .004, .025, 1.7, .2)
    signe_("r_dague", o, "relique", 206, (-.2, .2), av=av, ap=ap, expo=1.25, omb=(-60, .2))


@cle("r_calice")
def r_calice():
    """Un calice d'argent d'ou monte une vapeur d'etoile."""
    base()
    argente("argent", (.60, .64, .74), .17, clair=(1, 1, 1))
    dore("or_", (.94, .60, .18), .16)
    gemme("bleu", (.01, .06, .40), (.10, .45, 1.0), (.85, .97, 1), 2.2, .06, .05, .5)
    gemme("etoile_", (.20, .16, .70), (.62, .62, 1.0), (1, 1, 1), 3.2, .05, .06, .4)
    n, m = 190, 200
    prof = np.array([(20, -58), (21, -55), (17, -52), (8, -47), (4.2, -40), (3.6, -32), (6.6, -28), (3.6, -24), (4.4, -20), (12, -15), (21, -6), (25, 6), (25.5, 18), (27.5, 24)], float)
    S_ = spline(np.c_[prof, 0 * prof[:, 0]], n)
    a = np.linspace(0, 2 * PI, m, endpoint=False)
    R, Zz = S_[:, 0][:, None], S_[:, 1][:, None]
    A_ = a[None]
    go = .95 * np.abs(np.sin(A_ * 5)) ** .6 * (np.exp(-((Zz + 6) / 9) ** 2) + .9 * np.exp(-((Zz + 50) / 4) ** 2))                 # godrons
    G = np.stack([np.cos(A_) * (R + go * 1.7), np.sin(A_) * (R + go * 1.7), Zz + 0 * A_], -1)
    o = [tisse(G, "argent", True, 1.6)]
    o += [place(rond(27.3, 1.4, "or_", (0, 0, 0), (0, 0, 0)), (0, 0, 24)), place(rond(26.2, .8, "or_", (0, 0, 0), (0, 0, 0)), (0, 0, 8)), place(rond(20.8, 1.2, "or_", (0, 0, 0), (0, 0, 0)), (0, 0, -56))]
    for i in range(7):
        q = -PI / 2 + (i - 3) * .62
        d = V3(math.cos(q), math.sin(q), 0)
        o.append(H.blob(tuple(d * 25.9 + (0, 0, 15)), (3.2, 3.2, 3.9), "bleu", sub=3))
        o.append(vers(place(rond(3.8, .8, "or_", (0, 0, 0), (0, 0, 0)), (0, 0, 0)), tuple(d * 26.4 + (0, 0, 15)), tuple(d)))
    o.append(H.blob((0, 0, -28), (7.0, 7.0, 4.4), "bleu", sub=4))
    for s in (1, -1):                                       # anses : deux cols de cygne
        o.append(tu([(s * 25, 0, 18), (s * 36, 0, 23), (s * 40, 0, 12), (s * 33, 0, -1), (s * 23, 0, -5), (s * 27, 0, -12)], [1.6, 2.4, 2.4, 2.0, 1.6, .4], 10, "argent", 70))
        o.append(H.blob((s * 37.5, 0, 22.5), 2.2, "or_", sub=3))
    o.append(disque(25, 17, lambda x, y: (1.2 * np.sin(np.hypot(x, y) * .7) * np.exp(-np.hypot(x, y) / 14), np.zeros(x.shape + (3,)) + .5), "etoile_"))
    TR = (((0, 0, -4), (0, 0, 0), .80), ((0, 0, 0), (0, 7, 0), 1.0))
    tr(o, *TR)
    vue(51, 32, 13)
    c = pt((0, 0, 20), *TR)
    point(tuple(place_pts(np.array([(0., -4, 34)]), *TR)[0]), (.60, .70, 1), 12, 6)

    def vap(T, k, seed):
        for i, (x0, x1, x2, x3, w) in enumerate(((-.16, -.30, .02, -.22, .10), (.05, .20, -.06, .16, .13), (.20, .34, .22, .44, .08))):
            P = [c + (x0 * .8, 0), c + (x1, .22), c + (x2, .46), c + (x3, .72), c + (x3 * 1.4, 1.0)]
            I, t, s = trait(P, [w * .7, w, w * 1.3, w * 1.2, w * .6], 40, bruit(X * 3, Y * 3, 3, seed + i) * .08, bruit(X * 3, Y * 3, 3, seed + i + 9) * .08)
            q = np.clip(I, 0, 1) ** .9
            st = np.clip(.5 + 1.5 * bruit(s * 2.4 + seed, t * 3, 4, seed + 4 + i), 0, 1.2)
            T.ajoute(flou(q, 18) * .25 * k, (.35, .40, 1.3))
            T.couvre(rampe(np.clip(.2 + .8 * st * q, 0, 1), [(0, (.06, .05, .24)), (.4, (.28, .28, 1.0)), (.75, (.95, .95, 1.9)), (1, (2.2, 2.2, 2.8))]), q * st * (1 - .75 * t) * k)

    def av(T):
        halo(T, c + (0, .35), .62, (.45, .50, 1.6), .7, 1.6)
        vap(T, .95, 5)
        au_sol(-.95, .5, .06, .6)(T)

    def ap(T):
        vap(T, .35, 21)
        halo(T, c, .30, (.7, .8, 1.9), .45, 1.5, .5)
        g = rg(4)
        for i in range(13):                                 # etoiles dans la vapeur
            p = c + np.array((g.normal() * .22, g.uniform(.08, .92)))
            etoile(T, p, g.uniform(.04, .13), (2.1, 2.2, 3.0), .9, g.uniform(-15, 15), .10)
    signe_("r_calice", o, "relique", 207, tuple(c + (0, .3)), av=av, ap=ap, expo=1.6, omb=(-60, .25))


@cle("r_hache")
def r_hache():
    """Une hache a deux fers relies par un fil d'eau."""
    base()
    ferre("acier_n", (.115, .135, .185), .24, clair=(.80, .90, 1.0), ao=6)
    acier("tranch", (.70, .78, .90), .12, lo=.6, hi=1.5)
    dore("or_", (.94, .60, .18), .16)
    matiere("laque", (.020, .040, .110), .28, .1, lo=.5, hi=2.2, vernis=.7, clair=(.30, .50, 1.0))
    cuir("cuir_", (.060, .036, .036), hi=2.4)
    gemme("eau", (.01, .10, .40), (.12, .62, 1.0), (.90, 1, 1), 1.8, .05, .04, .5)
    o = [H.limb([(0, 0, -78), (0, 0, -20), (0, 0, 42)], [3.0, 3.3, 3.0], "laque", 20, 60, .1), H.limb([(0, 0, -70), (0, 0, -42)], [3.9, 3.9], "cuir_", 20, 30, .2)]
    o += [place(tours(4.0, 10, .6, "or_", pas=2.8), (0, 0, -70)), H.blob((0, 0, -80), 4.6, "or_", sub=3), pique((0, 0, 42), (0, 0, 1), 20, 3.4, "acier_n")]
    for z in (-38, -10, 12, 40):
        o.append(bague(z, 3.4, 1.8, "or_"))
    for s in (1, -1):                                       # les fers ne touchent plus le manche
        arc_ = [(s * (44 - .0125 * (z - 20) ** 2), z) for z in np.linspace(-12, 52, 26)]
        pts = [(s * 13, 11), (s * 24, 6)] + arc_ + [(s * 24, 34), (s * 13, 29)]
        f = tranche(pts, arc_, 3.4, "acier_n", "tranch", 6.5, .26, .5, 4)
        f.append(place(lathe([(.01, -4.2), (4.6, -4.2), (5.2, 0), (4.6, 4.2), (.01, 4.2)], 30, M["or_"]), (s * 19, 0, 20), (90, 0, 0)))
        f.append(H.blob((s * 19, -4.6, 20), (3.2, 1.8, 3.2), "eau", sub=3))
        f.append(tu([(s * 27, -3.4, 32), (s * 33, -3.0, 38), (s * 34, -2.2, 43)], [.4, 1.0, .2], 7, "or_", 20))
        f.append(tu([(s * 27, -3.4, 8), (s * 33, -3.0, 2), (s * 34, -2.2, -3)], [.4, 1.0, .2], 7, "or_", 20))
        o += f
    W_ = []
    for k in range(3):                                      # le fil d'eau : trois brins qui passent de l'un a l'autre
        t = np.linspace(-1, 1, 60)
        P = np.c_[t * 20, -6.5 * np.cos(t * PI * .5) * (1 if k < 2 else -1) - .8, 20 + (4.6 - k * 4.2) * np.cos(t * PI * .5) * (1 + .3 * np.sin(t * 7 + k)) + 2.0 * np.sin(t * 5 + k * 2)]
        o.append(tu(P, (1.9 - .3 * k) * (1 + .25 * np.sin(np.linspace(0, 14, 60) + k * 2)), 12, "eau"))
        W_.append(P)
    TR = (((0, 0, 2), (0, 0, 0), .90), ((0, 0, 0), (0, 26, 0), 1.0), ((-3, 0, -4), (0, 0, 0), 1.0))
    tr(o, *TR)
    vue(52, 32, 3)
    L_ = [pt(p, *TR) for p in W_[0][::8]]
    c = pt((0, -7, 22), *TR)

    def ap(T):
        d = c + (.02, -.05)
        LD.courant(T, [d, d + (.05, -.18), d + (.01, -.36), d + (.08, -.58)], [.034, .028, .020, .006], 4)
        halo(T, c, .30, (.18, .75, 1.8), .45, 1.5)
        filet_(T, L_, [.05, .08, .05], (.25, .85, 1.8), .45, 1.4)
        gouttes(T, [(tuple(c), .10), (tuple(d + (.08, -.55)), .09), (tuple(L_[0]), .07), (tuple(L_[-1]), .07)], 6, 26, (.006, .018))
        etoile(T, pt((43.8, 0, 26), *TR), .16, (2.2, 2.5, 2.9), .9, 0, .07)
        etoile(T, pt((-43.8, 0, 26), *TR), .13, (2.2, 2.5, 2.9), .85, 0, .07)
    signe_("r_hache", o, "relique", 208, tuple(c), ap=ap, expo=1.7, omb=(-60, .25))


@cle("r_miroir")
def r_miroir():
    """Un petit miroir ovale qui renvoie un eclair."""
    base()
    argente("argent", (.60, .64, .74), .18, clair=(1, 1, 1))
    dore("or_", (.94, .60, .18), .16)
    gemme("glace_", (.02, .07, .30), (.14, .40, .95), (.80, .95, 1), .9, .035, .03, .3)
    gemme("bleu", (.01, .06, .40), (.10, .45, 1.0), (.85, .97, 1), 2.2, .06, .05, .5)
    e_ = 1.28
    o = [place(H.blob((0, 0, 0), (25, 2.4, 25 * e_), "glace_", sub=6), (0, -.6, 0))]
    a = np.linspace(0, 2 * PI, 240)
    for R, r, y, mt in ((28.5, 4.2, 0, "argent"), (25.2, 1.0, -2.6, "or_"), (32.4, 1.1, -.6, "or_")):
        P = np.c_[np.cos(a) * R, 0 * a + y, np.sin(a) * R * e_]
        q = tu(P, r, 14, mt)
        o.append(displace_(q, .35, 2.4, 3) if mt == "argent" else q)
    for i in range(18):                                     # perles et feuilles
        t = i * 2 * PI / 18 + .17
        d = V3(math.cos(t), 0, math.sin(t))
        p = V3(math.cos(t) * 28.8, -3.4, math.sin(t) * 28.8 * e_)
        o.append(H.blob(tuple(p), 1.9 if i % 2 else 2.6, "or_" if i % 2 else "bleu", sub=3))
        o.append(pique((math.cos(t) * 32, 0, math.sin(t) * 32 * e_), tuple(d + (0, 0, .15)), 7 if i % 2 else 10, 2.2, "argent"))
    o += [H.limb([(0, 0, -40), (0, 0, -52), (0, 0, -66), (0, 0, -76)], [5.0, 3.0, 4.2, 3.0], "argent", 22, 50, 0), H.blob((0, 0, -80), 5.0, "bleu", sub=4), bague(-46, 4.0, 1.8, "or_"), bague(-73, 3.4, 1.5, "or_")]
    for s in (1, -1):
        o.append(tu([(0, -1, -44), (s * 9, -1, -46), (s * 13, -1, -39), (s * 8, -1, -35)], [2.4, 2.0, 1.6, .5], 9, "argent", 30))
        o.append(tu([(0, 0, 38), (s * 8, 0, 44), (s * 5, 0, 52), (0, 0, 56)], [2.4, 2.0, 1.4, .4], 9, "or_", 30))
    TR = (((0, 0, 9), (0, 0, 0), .84), ((0, 0, 0), (0, 0, 24), 1.0), ((0, 0, 0), (0, 22, 0), 1.0), ((-6, 0, -1), (0, 0, 0), 1.0))
    tr(o, *TR)
    vue(52, 32, 2)
    c = pt((2, -4, 4), *TR)
    e1, e2 = np.array((-1.05, .98)), np.array((1.08, .62))

    def av(T):
        halo(T, c, .7, (.30, .60, 1.6), .5, 1.6)

    def ap(T):                                              # il arrive, il repart
        coul = (.35, .70, 1.0)
        foudre(T, tuple(e1), tuple(c), coul, .020, 7, 3, .10, 1.0)
        foudre(T, tuple(c), tuple(e2), coul, .026, 12, 5, .12, 1.0)
        halo(T, c, .26, (.5, 1.0, 2.2), .40, 1.4)
        halo(T, c, .08, (2.4, 2.7, 3.0), .8, 1.5)
        etoile(T, c, .30, (2.2, 2.6, 3.0), .95, 12, .07)
        etincelles(T, 30, c, .8, (.6, .85, 1), 5, 28, .9, .006, .045, 2.3, .1)
    signe_("r_miroir", o, "relique", 209, tuple(c), av=av, ap=ap, expo=1.6, omb=(-60, .25))


@cle("r_bottes")
def r_bottes():
    """Des bottes de geant dont les lacets sont des routes."""
    base()
    cuir("cuir_b", (.105, .052, .034), hi=2.4)
    dore("or_", (.94, .60, .18), .18)
    ferre("fer_", (.120, .130, .165), .32, clair=(.82, .90, 1.0))
    mk("sem", (.040, .028, .026), .9)
    nacre("nacre", 1.0, .85)
    lumi("lampe", (1.0, .78, .36), 9.0)

    def botte_(s):
        v, g = chausse(56, [15.5, 13.6, 11.6, 11.0], [(0, -10, 10.0), (0, -25, 8.6), (0, -37, 7.0)], [10.4, 11.0, 10.0, 6.6], -50, pas=.65, lx=24)
        an = np.arctan2(v.Y - 3, v.X)
        F = (g.D + 1.2 * np.abs(np.sin(v.Z * .32 + 1.4 * np.sin(an + s))) * np.exp(-((v.Z - 25) / 9) ** 2) + bruit_v(v, 9, .8, 2 + s)).astype(np.float32)
        zt = 53 + 2.0 * np.sin(an * 2 + s)
        q = [v.mesh(smax(F, B(v, np.maximum(2 - v.Z, v.Z - zt)), .7).astype(np.float32), M["cuir_b"], 50000)]
        q += semelle(v, g.D, "sem", 4.0, 7.5, 1.6)
        q.append(filet(v, F, .7, zt - v.Z, 1.9, "or_", 5000))
        q.append(plaque(v, F, -.2, 1.8, np.maximum(v.Y + 30 + .10 * (v.Z - 6) ** 2 * .3, 3 - v.Z), "fer_", 9000, .6))
        q.append(plaque(v, F, -.2, 1.6, np.maximum(np.abs(v.Z - 45) - 3.2, -99), "fer_", 9000, .6))
        G = []
        for i in range(6):                                  # le lacage : des chaussees qui montent en lacets
            z = 14 + i * 5.6
            a = v.onto(F, [(k * 5.6, 0, z + k * 1.0) for k in np.linspace(-1, 1, 7)], (0, -1, .35), 1.4, 60)
            G.append(a if i % 2 == 0 else a[::-1])
        P = np.concatenate(G)
        for i in range(6):
            for k in (0, -1):
                q.append(H.blob(tuple(G[i][k]), 1.5, "or_", sub=2))
        return q, v, F, P
    ro, li = np.array((.42, .33, .22)), np.array((.95, .82, .52))

    def route(P, w, n=240, ax=None, sol=0):
        S_ = spline(np.asarray(P, float), n)
        T_ = np.gradient(S_, axis=0)
        T_ /= np.linalg.norm(T_, axis=1)[:, None] + 1e-9
        W = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(w)), w)
        ax = np.asarray(ax, float)
        N_ = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(ax)), ax[:, 0]), np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(ax)), ax[:, 1]), np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(ax)), ax[:, 2])
        N_ = np.stack(N_, 1)
        B_ = np.cross(T_, N_)
        B_ /= np.linalg.norm(B_, axis=1)[:, None] + 1e-9
        s = np.linspace(-1, 1, 15)
        U = np.cross(B_, T_)
        V = S_[:, None] + B_[:, None] * (W[:, None] * s)[..., None] + U[:, None] * (W[:, None] * (.10 * (np.abs(s) > .8) + .05 * np.cos(s * 3)))[..., None]
        l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(S_, axis=0), axis=1) / np.maximum(W[1:], .3))])
        c = ro * (.75 + .5 * bruit(l[:, None] * 1.4, s[None] * 3, 3, 4))[..., None]
        c = np.where((np.abs(s) > .80)[None, :, None], ro * .45, c)
        c = np.where(((np.abs(s) < .13)[None] & ((l % 2.6) < 1.5)[:, None])[..., None], li, c)
        return tisse(V, "nacre", False, .5, c)
    o = []
    TT = {}
    for s, loc, rz in ((-1, (-19, 13, 0), 20), (1, (17, -4, 0), 38)):
        q, v, F, P = botte_(s)
        T_ = (((0, 6, 0), (0, 0, 0), 1.0), ((0, 0, 0), (0, 0, rz), 1.0), (loc, (0, 0, 0), 1.0))
        n = [(0, -1, .5)] * 2
        q.append(route(P, [2.2, 2.2], 260, n))
        tr(q, *T_)
        o += q
        TT[s] = (T_, P)
    e = place_pts(TT[1][1][:1], *TT[1][0])[0]               # le lacet de devant tombe et devient une vraie route
    R_ = [e, e + (-6, -10, -5), e + (-13, -14, -11), (-14, -46, .4), (-34, -38, .5), (-52, -18, .6), (-44, 6, .8), (-58, 30, 1.0), (-46, 60, 1.4), (-60, 92, 2.0)]
    o.append(route(R_, [2.2, 2.6, 3.4, 4.6, 5.2, 5.2, 4.6, 4.0, 3.4, 2.8], 420, [(0, -1, .5), (0, -.7, 1), (0, 0, 1), (0, 0, 1), (0, 0, 1), (0, 0, 1)]))
    e2 = place_pts(TT[1][1][-1:], *TT[1][0])[0]
    R2 = [e2, e2 + (8, -8, -4), e2 + (17, -6, -20), (50, -16, .4), (60, 6, .5), (50, 30, .8), (62, 60, 1.2)]
    o.append(route(R2, [2.2, 2.6, 3.4, 4.6, 4.6, 4.0, 3.2], 300, [(0, -1, .5), (.5, -.5, .6), (1, 0, .3), (0, 0, 1), (0, 0, 1), (0, 0, 1)]))
    LP = [(-30, -47, 0), (-41, -20, 0), (-52, 22, 0), (-37, 52, 0), (53, 12, 0)]
    for p in LP:                                            # des reverberes minuscules : l'echelle
        o.append(tu([p, V3(*p) + (0, 0, 7)], .45, 6, "fer_"))
        o.append(H.blob(tuple(V3(*p) + (0, 0, 8)), 1.1, "lampe", sub=2))
    TR = (((0, 0, -29), (0, 0, 0), .86),)
    tr(o, *TR)
    vue(52, 32, 20)
    L_ = [pt(V3(*p) + (0, 0, 8), *TR) for p in LP]

    def av(T):
        au_sol(-.55, .95, .25, .75)(T)
        halo(T, (0, .2), .7, (.25, .45, 1.2), .4, 1.6)

    def ap(T):
        for q in L_:
            halo(T, q, .10, (1.6, .95, .32), .8, 1.5)
            etoile(T, q, .07, (2.6, 2.1, 1.2), .7, 0, .1)
    signe_("r_bottes", o, "relique", 210, (0, .2), av=av, ap=ap, expo=1.75, omb=(-60, .25))


@cle("r_lanterne")
def r_lanterne():
    """Une lanterne verte au bout d'une gaffe."""
    base()
    verre("vitre", (.80, 1.0, .88), 1.0)
    ferre("fer_", (.060, .075, .085), .30, clair=(.70, .95, .90), ao=5)
    dore("or_", (.90, .56, .17), .18)
    bois("wood", (.130, .066, .040), hi=2.0)
    lumi("flamme", (.30, 1.0, .50), 7.0)
    corde_m = matiere("chanvre", (.420, .300, .160), .85, lo=.5, hi=1.5, ao=3, sombre=(.04, .02, .01))
    l, f = lanterne_(44, 18.5, "fer_", "vitre", "flamme", 6)
    LA_ = l + f
    for z in (-22, 18):
        LA_.append(rond(19.4, .9, "or_", (0, 0, z), (0, 0, 0)))
    for k in range(6):                                      # croisillons
        a = k * PI / 3 + .26
        b = a + PI / 3
        LA_.append(tu([(math.cos(a) * 18.8, math.sin(a) * 18.8, -18), (math.cos((a + b) / 2) * 18.4, math.sin((a + b) / 2) * 18.4, -1), (math.cos(b) * 18.8, math.sin(b) * 18.8, 16)], .7, 6, "fer_", 14))
    TL = (((0, 0, -20), (0, 0, 0), 1.0), ((0, 0, 0), (0, -9, 0), 1.0), ((13, 0, -1), (0, 0, 0), .92))
    tr(LA_, *TL)
    d = V3(.62, 0, .78)
    d /= np.linalg.norm(d)
    b = V3(-6, 6, 38)
    g_ = [displace_(H.limb([tuple(b - d * 118), tuple(b - d * 10)], [3.1, 2.8], "wood", 16, 60, .3), .3, 5, 3)]        # la gaffe
    g_.append(tu([b - d * 14, b, b + d * 9, b + d * 20], [3.8, 3.2, 2.6, .2], 14, "fer_", 40))
    g_.append(tu([b - d * 2, b + (9, -3, 2), b + (17, -5, -3), b + (18.5, -6, -12), b + (12, -6, -17), b + (6, -6, -13)], [2.8, 2.6, 2.4, 2.2, 1.6, .3], 12, "fer_", 60))
    for k in range(3):
        g_.append(vers(bague(0, 3.8, 1.4, "or_"), tuple(b - d * (14 + k * 4)), tuple(d)))
    o = LA_ + g_
    tl = place_pts(np.array([(0., 0, 48)]), *TL)[0]
    TR = (((0, 0, 0), (0, 0, 0), .98),)
    tr(o, *TR)
    vue(52, 32, 3)
    c = pt((0, 0, -3), *TL, *TR)
    pl = place_pts(np.array([(0., -24, -3)]), *TL, *TR)[0]
    point(tuple(pl), (.35, 1, .55), 16, 6)

    def av(T):
        halo(T, c, .8, (.16, 1.1, .45), .75, 1.6)
        rayons(T, c, (.4, 1.6, .75), .6, 5, 6, 1.1)

    def ap(T):
        halo(T, c, .32, (.35, 1.6, .70), .75, 1.5)
        halo(T, c, .12, (1.8, 2.9, 2.0), .9, 1.5)
        etoile(T, c, .30, (1.6, 2.8, 1.9), .8, 0, .06)
        poussiere(T, 26, (.7, 2.2, 1.0), 6)
    signe_("r_lanterne", o, "relique", 211, tuple(c), c=(.10, .34, .50), av=av, ap=ap, expo=1.65, omb=(-60, .2), vrai=True, lg=(.7, 2.2, 1.4))


@cle("r_couronne")
def r_couronne():
    """Une couronne de fils d'or tresses, une etoile au front."""
    base()
    dore("or_", (.96, .62, .20), .18)
    dore("or2", (.74, .38, .10), .24)
    argente("argent", (.70, .72, .82), .16, clair=(1, 1, 1))
    gemme("etoile_", (.16, .26, .85), (.66, .84, 1.0), (1, 1, 1), 1.5, .05, .06, .4)
    gemme("bleu", (.01, .06, .40), (.10, .45, 1.0), (.85, .97, 1), 2.0, .06, .05, .5)
    o = []
    t = np.linspace(0, 2 * PI, 560)
    R = 37
    for z0, r, f in ((-15, 1.65, 17), (-5.5, 1.35, 17)):    # deux tresses a trois brins
        for k in range(3):
            q = t * f + k * 2 * PI / 3
            P = np.c_[np.cos(t) * (R + 1.8 * np.sin(2 * q)), np.sin(t) * (R + 1.8 * np.sin(2 * q)), z0 + 3.4 * np.sin(q)]
            o.append(tu(P, r, 9, "or_" if k else "or2"))
    for z in (-20.6, -10.3, -1.0):
        P = np.c_[np.cos(t) * R, np.sin(t) * R, 0 * t + z]
        o.append(tu(P, .9, 8, "or2"))
    n = 9
    TI = []
    for i in range(n):                                      # fleurons : boucles de fil qui montent
        a = -PI / 2 + i * 2 * PI / n
        h = 34 if i == 0 else 21 if i % 2 == 0 else 15
        b = PI / n
        e = lambda q, z, dr=0.0: V3(math.cos(a + q) * (R + dr), math.sin(a + q) * (R + dr), z)
        for w, r in ((1.0, 1.4), (.62, 1.0), (.30, .8)):
            o.append(tu([e(-b * w, -2), e(-b * w * 1.05, h * .30, 1.5), e(-b * w * .45, h * .72, 3), e(0, h * (.72 + .28 * w), 4), e(b * w * .45, h * .72, 3), e(b * w * 1.05, h * .30, 1.5), e(b * w, -2)], [r, r, r * .9, r * .8, r * .9, r, r], 8, "or_", 60))
        p = e(0, h + 1.5, 4.2)
        TI.append(p)
        if i:
            o.append(H.blob(tuple(p), 2.4, "argent", sub=3))
            o.append(H.blob(tuple(e(0, h * .34, 2.5)), (2.2, 2.2, 3.0), "bleu", sub=3))
    s1, s2 = etoile8(16, 3.6, "etoile_", 2600), etoile8(19.5, 1.7, "or_", 2600)
    o += [place(s2, (0, -R - 3.6, 15)), place(s1, (0, -R - 6.0, 15))]
    TR = (((0, 0, -6), (0, 0, 0), .98), ((0, 0, 0), (0, 0, 22), 1.0), ((0, 0, 0), (0, -6, 0), 1.0))
    tr(o, *TR)
    vue(52, 32, 17)
    c = pt((0, -R - 8, 15), *TR)
    point(tuple(place_pts(np.array([(0., -R - 22, 18)]), *TR)[0]), (.60, .80, 1), 2, 4)

    def av(T):
        halo(T, (0, 0), .7, (.9, .55, .30), .35, 1.7)
        au_sol(-.70, .75, .10, .7)(T)

    def ap(T):
        halo(T, c, .26, (.4, .8, 2.1), .30, 1.5)
        etoile(T, c, .30, (2.2, 2.5, 3.0), .70, 0, .05)
        for i in (2, 4, 7):
            etoile(T, pt(tuple(TI[i]), *TR), .10, (2.5, 2.4, 2.6), .8, 0, .09)
        poussiere(T, 14, (1.8, 1.6, 1.2), 5)
    signe_("r_couronne", o, "relique", 212, tuple(c), av=av, ap=ap, expo=1.4, omb=(-60, .25))


# ================================================================== Eclats de forge


def copies(o0, poses, mat):
    """Beaucoup de copies d'un petit objet de metal, en un seul maillage. poses : (position, rotation, echelle)."""
    V0 = getV(o0)
    F0 = [tuple(p.vertices) for p in o0.data.polygons]
    n = len(V0)
    V = [(V0 * s) @ rot(*r).T + np.asarray(l, float) for l, r, s in poses]
    F = [tuple(j + i * n for j in f) for i in range(len(poses)) for f in F0]
    bpy.data.objects.remove(o0)
    return mesh("copies", np.concatenate(V), F, M[mat])


@cle("f_attaque")
def f_attaque():
    """De la limaille d'acier dessine une lame."""
    base()
    acier("acier", (.46, .47, .52), .18, lo=.40, hi=1.8)
    ferre("fer_", (.100, .100, .115), .30, clair=(.80, .82, .90))
    lumi("chaud", (1.0, .46, .12), 4.0)
    g = rg(4)

    def larg(z):                                            # demi-largeur de l'epee dessinee
        return np.interp(z, [-54, -51, -46, -45.5, -27, -26.5, -21, -20.5, 40, 58], [0, 7.0, 7.0, 3.8, 3.8, 23, 23, 10.6, 9.0, 0])
    P, r = [], []
    while len(P) < 7600:
        z, x = g.uniform(-54, 58), g.uniform(-23, 23)
        w = larg(z)
        if abs(x) < w * g.uniform(.94, 1.06):
            e = np.sqrt(max(0, 1 - (x / max(w, .1)) ** 2))
            P.append((x, -g.uniform(.3, 1.0) * e * 4.4 + g.normal() * .4, z))
            r.append(g.uniform(.55, 1.25))
    o = [grains(P, np.array(r), "acier", 3)]
    Pf, rf = [], []
    for i in range(900):                                    # ce qui n'est pas encore en place, ce qui tombe
        z = g.uniform(-52, 58)
        s = g.choice((-1, 1))
        d = abs(g.normal()) * 9 + .5
        Pf.append((s * (larg(z) + d), g.normal() * 5 - 2, z - d * .5))
        rf.append(g.uniform(.35, .95) * math.exp(-d / 26))
    o.append(grains(Pf, np.array(rf), "acier", 5))
    ec = []                                                 # copeaux en vrille
    for i in range(34):
        z = g.uniform(-48, 54)
        s = g.choice((-1, 1))
        c = V3(s * (larg(z) + g.uniform(-2, 9)), -4 - g.uniform(0, 5), z)
        d = g.normal(size=3)
        d /= np.linalg.norm(d)
        u = np.cross(d, (0, 1, .2))
        u /= np.linalg.norm(u)
        w = np.cross(d, u)
        t = np.linspace(0, g.uniform(1, 2.6) * 2 * PI, 26)
        R = g.uniform(1.2, 2.6)
        ec.append(tu(c + np.outer(np.cos(t) * R, u) + np.outer(np.sin(t) * R, w) + np.outer(t * .55, d), [.18, .42, .42, .12], 5, "acier"))
    o += ec
    TR = (((0, 0, 0), (0, 0, 0), .94), ((0, 0, 0), (0, 40, 0), 1.0), ((-2, 0, 2), (0, 0, 0), 1.0))
    tr(o, *TR)
    vue(50, 32, 4)
    e = pt((0, 0, 58), *TR)
    L_ = [pt((0, -4, z), *TR) for z in (-18, 10, 34, 58)]

    def av(T):                                              # une lueur derriere la lame : elle se lit de loin
        halo(T, (0, .05), .62, (1.5, .52, .10), .55, 1.6)

    def ap(T):
        halo(T, e, .16, (1.5, 1.2, .8), .55, 1.5)
        etoile(T, e, .24, (2.7, 2.5, 2.1), .95, 0, .06)
        filet_(T, L_, [.004, .012, .004], (2.0, 1.8, 1.5), .8, 1.2)
        etincelles(T, 34, L_[1], 1.0, FEU, 5, 250, .9, .005, .035, 2.0, .15)
    signe_("f_attaque", o, "forge", 301, (0, 0), av=av, ap=ap, expo=1.8, omb=(-60, .25))


@cle("f_puissance")
def f_puissance():
    """Une poignee de poudre bleue lumineuse."""
    base()
    cuir("gant", (.150, .085, .050), lo=.35, hi=2.2, bump=.6, bump_scale=.7)
    cuir("gant2", (.075, .050, .045), hi=2.2)
    ferre("fer_", (.120, .125, .150), .30, clair=(.80, .88, 1.0))
    mk("fil", (.62, .50, .34), .5)
    gemme("poudre", (.004, .050, .42), (.03, .34, 1.0), (.72, .95, 1.0), 1.5, .30, .35, .8)
    m, H_ = main_(((34, 34, 20), (30, 34, 20), (30, 34, 20), (34, 34, 20)), [(9, -3, -7), (19, -9, -3), (24, -18, 3), (22, -26, 9)], .75, "gant", "cuir", poignet=-34)
    m += manchette("gant2", -26, -60, 12, 18, 6, 1.6, "fer_", 3, .82, 1.0)
    TM = (((0, 0, 0), (0, 0, 0), 1.12), ((0, 0, 0), (-74, 0, 0), 1.0), ((0, 0, 0), (0, 0, 122), 1.0), ((6, 0, -16), (0, -8, 0), 1.0))
    tr(m, *TM)
    c = place_pts(np.array([(1.5, -10, 7)]), *TM)[0]
    h = tas(19, 21, 5, "poudre", .35, 1.0, ecr=.86)
    place(h, tuple(c + (0, 0, -4)), (0, 0, 30))
    g = rg(5)
    P = [tuple(c + (g.normal() * 9, g.normal() * 8, 4 + abs(g.normal()) * 13)) for _ in range(900)]
    P += [tuple(c + (g.normal() * 15, g.normal() * 9 - 8, -g.uniform(0, 38) * abs(g.normal()) * .8)) for _ in range(300)]
    o = m + [h, grains(P, g.uniform(.25, .85, len(P)), "poudre", 6)]
    for i in range(9):                                      # quelques cristaux entiers
        a = g.uniform(0, 2 * PI)
        o.append(place(taille(g.uniform(6, 11), g.uniform(1.4, 2.4), i, "poudre", 4), tuple(c + (math.cos(a) * 9, math.sin(a) * 7, 3 + g.uniform(0, 5))), tuple(g.uniform(-40, 40, 3))))
    vue(50, 32, 16)
    f = proj(c + (0, 0, 9))[0]
    point(tuple(c + (0, -16, 24)), (.25, .60, 1), 12, 5)

    def av(T):
        halo(T, f, .75, (.12, .50, 1.6), .7, 1.6)

    def ap(T):
        halo(T, f, .36, (.12, .60, 1.9), .42, 1.5)
        poudre_(T, .8 * np.exp(-((X - f[0] - .04) / .22) ** 2 - ((Y - f[1] - .40) / .30) ** 2), (.10, .34, .90), 5, 2.8, .5)
        etoile(T, f + (-.03, .08), .20, (1.5, 2.3, 3.0), .85, 0, .07)
        g = rg(7)
        for i in range(60):
            p = f + np.array((g.normal() * .22, abs(g.normal()) * .42))
            halo(T, p, g.uniform(.006, .016), (.6, 1.6, 2.8), g.uniform(.6, 1.5), 1.7)
    signe_("f_puissance", o, "forge", 302, tuple(f), av=av, ap=ap, expo=1.65, omb=(-60, .25))


@cle("f_pv")
def f_pv():
    """Du cuir bouilli, cousu double."""
    base()
    matiere("cuir_e", (.260, .100, .042), .40, lo=.42, hi=1.8, clair=(.95, .56, .30), sombre=(.024, .007, .003), ao=8, relief=.7, vernis=.35, ech_r=1.0)
    matiere("bord", (.420, .230, .110), .6, lo=.5, hi=1.6, clair=(.95, .70, .44), ao=5)
    matiere("chanvre", (.78, .66, .44), .7, lo=.6, hi=1.3, ao=3, sombre=(.16, .10, .05))
    ferre("fer_", (.180, .180, .200), .28, clair=(.9, .9, 1.0))
    n, m = 190, 190
    s_, t_ = np.meshgrid(np.linspace(-1, 1, m), np.linspace(-1, 1, n))
    k = 5                                                   # carre aux coins ronds
    r = np.maximum(np.abs(s_), np.abs(t_))
    q = (np.abs(s_) ** k + np.abs(t_) ** k) ** (1 / k)
    f = np.where(r > 0, r / np.maximum(q, 1e-6), 1)
    x, z = s_ * f * 40, t_ * f * 40
    d = 40 - 40 * (np.abs(s_ * f) ** k + np.abs(t_ * f) ** k) ** (1 / k)
    cou = lambda c, w: np.exp(-((d - c) / w) ** 2)
    y = -4.5 * np.cos(x / 40 * 1.3) * np.cos(z / 40 * 1.3) * 2.0 + 1.6 * bruit(x / 22, z / 22, 3, 4) + .45 * bruit(x / 3.4, z / 3.4, 4, 6) - 1.4 * np.exp(-((d - 9.5) / 3.2) ** 2) + 1.3 * (cou(6.2, .9) + cou(12.8, .9))
    cn = (s_ + t_) * .5
    y = y - 16 * np.clip(cn - .56, 0, 1) ** 1.3 * 2.2                       # un coin se releve
    G = np.stack([x, y, z], -1)
    p = tisse(G[:, ::-1], "cuir_e", False, 5.4)
    apply_mod(p, "BEVEL", width=.5, segments=2, limit_method="ANGLE")
    o = [p]
    I = lambda a, c: (lambda i, j: V3(*G[i, j]))(int(np.clip((c + 1) / 2 * (n - 1), 0, n - 1)), int(np.clip((a + 1) / 2 * (m - 1), 0, m - 1)))

    def bord_(e, N):
        L = []
        for u in np.linspace(0, 4, N, endpoint=False):
            i, w = int(u), (u % 1) * 2 - 1
            a, c = ((w, -1), (1, w), (-w, 1), (-1, -w))[i]
            L.append((a * e, c * e))
        return L
    for e in (.845, .68):                                   # la double couture : fil cire, points plonges
        L = bord_(e, 4 * 18)
        for i in range(0, len(L)):
            a, b = np.array(L[i]), np.array(L[(i + 1) % len(L)])
            p0, p1 = I(*(a + (b - a) * .12)), I(*(a + (b - a) * .80))
            w = (p0 + p1) / 2
            o.append(tu([p0 + (0, -1.0, 0), p0 * .72 + p1 * .28 + (0, -4.0, 0), w + (0, -4.5, 0), p0 * .28 + p1 * .72 + (0, -4.0, 0), p1 + (0, -1.0, 0)], [.9, 1.25, 1.3, 1.25, .9], 8, "chanvre", 14))
    for a, c in ((-.93, -.93), (.93, -.93), (-.93, .93)):
        q = I(a * .90, c * .90)
        o.append(boulon(tuple(q + (0, -3.2, 0)), 2.6, "fer_"))
    e = I(.76, -.845)
    o += corde([tuple(e + (0, -3, 0)), tuple(e + (5, -8, -4)), tuple(e + (2, -9, -12)), tuple(e + (10, -6, -16)), tuple(e + (17, -4, -10))], .95, "chanvre", 3, 4)
    o.append(place(etoile8(17, 2.4, "bord", 2000), (0, float(G[95, 95, 1]) - 2.6, 0), (0, 0, 0)))
    TR = (((0, 0, 1), (0, 0, 0), 1.0), ((0, 0, 0), (-16, 0, 26), 1.0), ((0, 0, 0), (0, 12, 0), 1.0))
    tr(o, *TR)
    vue(50, 32, 3)

    def ap(T):
        etoile(T, pt((-33, -12, 34), *TR), .12, (2.6, 2.1, 1.5), .7, 0, .08)
    signe_("f_pv", o, "forge", 303, ap=ap, expo=1.75, omb=(-60, .3))


@cle("f_armure")
def f_armure():
    """Un carre de cotte de mailles."""
    base()
    matiere("maille", (.330, .350, .400), .22, 1.0, lo=.40, hi=1.8, clair=(1, 1, 1), sombre=(.014, .014, .020), ao=5, rayures=.2)
    dore("or_", (.90, .54, .16), .20)
    ferre("fer_", (.090, .095, .115), .34)
    R, e = 4.9, 1.02
    PA, PO_ = [], []
    N_ = 11
    p = 6.3

    def surf(x, z):                                         # le carre est suspendu par deux coins et fait un pli
        u, w = x / 36, z / 36
        return -5.5 * math.cos(u * 2.6 + .4) * (1.0 - .35 * w) + 2.4 * math.sin(w * 3 + u * 1.5), -3.6 * (1 - u * u) * (.5 + .5 * w)
    for j in range(-N_ // 2 - 1, N_ // 2 + 2):              # quatre dans un : rangs alternes, inclines
        for i in range(-N_ // 2 - 1, N_ // 2 + 2):
            x, z = (i + .5 * (j % 2)) * p * 1.14, j * p * .80
            if abs(x) > 37 or abs(z) > 34:
                continue
            y, dz = surf(x, z)
            y2, _ = surf(x + 1, z)
            q = ((x, y, z + dz), (90 + (31 if j % 2 else -31), 0, math.degrees(math.atan(y2 - y))), 1.0)
            (PA if (abs(x) < 33.5 and abs(z) < 27.5) else PO_).append(q)
    an = lambda: tu(np.array([(math.cos(a) * R, math.sin(a) * R, 0) for a in np.linspace(0, 2 * PI, 25)]), e, 9, "maille")
    o = [copies(an(), PA, "maille"), copies(an(), PO_, "or_")]
    for s in (1, -1):                                       # deux crochets
        y, dz = surf(s * 34, 33)
        o.append(tu([(s * 34, y, 27 + dz), (s * 34, y - 5, 30 + dz), (s * 35, y - 3, 37 + dz), (s * 36, y + 3, 40 + dz), (s * 38, y + 8, 48 + dz)], [.8, 2.0, 2.2, 2.2, 2.2], 10, "fer_", 40))
    TR = (((0, 0, 1), (0, 0, 0), 1.06), ((0, 0, 0), (-8, 0, 24), 1.0), ((0, 0, 0), (0, -9, 0), 1.0))
    tr(o, *TR)
    vue(50, 32, 2)

    def ap(T):
        for q in ((-22, -9, 18), (12, -9, -12)):
            etoile(T, pt(q, *TR), .13, (2.5, 2.4, 2.4), .8, 0, .08)
    signe_("f_armure", o, "forge", 304, ap=ap, expo=1.9, omb=(-60, .25))


@cle("f_resistance")
def f_resistance():
    """Une etoffe noire qui boit un eclair."""
    base()
    nacre("nacre", 1.0, .42)
    ferre("fer_", (.150, .155, .180), .30, clair=(.85, .90, 1.0))
    lumi("filv", (.70, .50, 1.0), 2.6)
    n, m = 210, 230                                         # une piece d'etoffe tenue par deux pinces, creusee par le choc
    s, t = np.meshgrid(np.linspace(-1, 1, m), np.linspace(-1, 1, n))
    q = np.hypot(s * 1.0, t + .05)
    x = s * 41 * (1 - .10 * np.exp(-(q / .5) ** 2) - .05 * (1 - t))
    z = t * 38 - 6.5 * (1 - s ** 2) * (t + 1) / 2
    a = np.arctan2(t + .05, s)
    y = 24 * np.exp(-(q / .40) ** 2) + 3.6 * np.sin(a * 9 + 1.5 * np.sin(a * 2)) * np.clip(q * 1.6, 0, 1) * np.exp(-q * .8) + 2.8 * np.sin(s * 7 + 1.2 * np.sin(t * 2)) * (1 - t) * .5 + 1.5 * bruit(s * 3, t * 3, 3, 4)
    bo = np.maximum(np.abs(s), np.abs(t))
    r = np.abs(((q * 5.0) % 1) - .5)
    c = np.array((.018, .016, .028)) * (1 + .5 * bruit(s * 12, t * 12, 3, 5) + .16 * np.sin(s * 260) * np.sin(t * 240))[..., None]
    c = np.where(((bo > .90) & (bo < .94))[..., None], (.36, .30, .50), c)
    g = np.where(r < .035, 1.0, 0) * np.exp(-(q / .55) ** 2)
    c = c + np.array((.50, .28, 1.0)) * (g * .8 + .35 * np.exp(-(q / .16) ** 2))[..., None]
    G = np.stack([x, y, z], -1)
    F = [(i * m + j, i * m + j + 1, i * m + m + j + 1, i * m + m + j) for i in range(n - 1) for j in range(m - 1)]
    e = peint_(mesh("etoffe", G.reshape(-1, 3), F, M["nacre"]), c.reshape(-1, 3), .04)
    apply_mod(e, "SOLIDIFY", thickness=1.3, offset=0)
    o = [e]
    for k in (-1, 1):
        p = G[-1, 6 if k < 0 else -7]
        o += [place(block(8, 5, 10, 4 + k, M["fer_"], 9, .4), tuple(p + (0, 0, -8))), tu([p + (0, 0, 1), p + (0, -3, 7), p + (k * 3, 0, 14), p + (k * 8, 5, 24)], [1.8, 2.0, 1.8, 1.8], 10, "fer_", 30), boulon(tuple(p + (0, -3, -3)), 1.8, "fer_")]
    TR = (((0, 0, 0), (0, 0, 0), 1.02), ((0, 0, 0), (-10, 0, -14), 1.0))
    tr(o, *TR)
    vue(50, 32, 4)
    c_ = pt((0, 14, -2), *TR)
    point(tuple(place_pts(np.array([(0., 0, -2)]), *TR)[0]), (.55, .35, 1), 5, 3)

    def ap(T):
        coul = (.62, .42, 1.0)
        foudre(T, (.72, 1.05), tuple(c_), coul, .030, 5, 5, .14, 1.15)
        g = rg(3)
        for i in range(7):                                  # il s'eteint dans les plis
            a = i * 2 * PI / 7 + g.uniform(-.3, .3)
            foudre(T, tuple(c_), tuple(c_ + np.array((math.cos(a), math.sin(a))) * g.uniform(.26, .48)), coul, .007, 20 + i, 1, .22, .55)
        halo(T, c_, .20, (1.1, .8, 2.2), .6, 1.4)
        etoile(T, c_, .17, (2.2, 1.9, 3.0), .8, 10, .08)
    signe_("f_resistance", o, "forge", 305, (0, 0), ap=ap, expo=1.35, omb=(-60, .2), lum=dict(g=(.7, .6, 1), kg=5, kd=5, amb=(.05, .05, .07)), lg=(1.6, 1.3, 2.6))


@cle("f_cadence")
def f_cadence():
    """Un ressort d'acier bleui, tendu."""
    base()
    matiere("bleui", (.045, .105, .330), .20, 1.0, lo=.42, hi=2.2, clair=(.62, .82, 1.0), sombre=(.003, .006, .030), ao=5, rayures=.3)
    ferre("fer_", (.130, .130, .150), .30, clair=(.85, .85, .95))
    dore("or_", (.90, .54, .16), .20)
    n, N_ = 7.5, 700
    t = np.linspace(0, 1, N_)
    a = t * n * 2 * PI
    pas = t + .030 * np.sin(t * 2 * PI) * 1.0
    R = 19 + 1.8 * np.sin(t * PI)
    z = -27 + 54 * pas
    z = np.where(t < .07, -27 + 54 * .07 * .35 * t / .07 + 1.5, z)
    o = [tu(np.c_[np.cos(a) * R, np.sin(a) * R, z], 3.5, 16, "bleui")]
    for s in (1, -1):                                       # deux platines, une tige : il est comprime, pret a partir
        o.append(place(lathe([(.01, -3.4), (24, -3.4), (26, -2.4), (26.6, 0), (26, 2.4), (24, 3.4), (18, 3.4), (17, 2.2), (.01, 2.2)], 70, M["fer_"]), (0, 0, s * 33), (0 if s > 0 else 180, 0, 0)))
        o.append(place(rond(26.4, .9, "or_", (0, 0, 0), (0, 0, 0)), (0, 0, s * 33)))
        for k in range(6):
            q = k * PI / 3 + .3
            o.append(boulon((math.cos(q) * 21.5, math.sin(q) * 21.5, s * 36.6), 1.9, "or_", (0, 0, s)))
    o += [H.limb([(0, 0, -36), (0, 0, 52)], [4.0, 4.0], "fer_", 24, 30, 0), place(lathe([(.01, 0), (8.5, 0), (9.5, 1.2), (9.5, 7), (8.0, 8.5), (.01, 8.5)], 6, M["or_"], smooth=False), (0, 0, 37)), H.blob((0, 0, 53), 5.2, "fer_", sub=4)]
    for k in range(9):
        o.append(place(rond(4.1, .55, "fer_", (0, 0, 0), (0, 0, 0)), (0, 0, 46.5 - k * .001 + (k - 4) * .8)))
    TR = (((0, 0, -4), (0, 0, 0), .93), ((0, 0, 0), (0, 32, 0), 1.0), ((0, 0, 0), (0, 0, 0), 1.0))
    tr(o, *TR)
    vue(52, 32, 14)

    def ap(T):
        for s in (1, -1):                                   # la detente : traits de part et d'autre
            for i in range(3):
                p = pt((s * (34 + i * 5), 0, 20 - i * 3), *TR)
                q = pt((s * (34 + i * 5), 0, -20 + i * 3), *TR)
                m = (p + q) / 2 + (p - q)[::-1] * (-1, 1) * .06 * s
                filet_(T, [p, m, q], [.003, .013, .003], (.75, 1.35, 2.4), .9 - i * .25, 1.1)
        etoile(T, pt((-14, -16, 14), *TR), .20, (1.9, 2.4, 3.0), .9, 0, .07)
        etoile(T, pt((-24, -10, 34), *TR), .10, (2.6, 2.3, 1.8), .7, 0, .08)
    signe_("f_cadence", o, "forge", 306, ap=ap, expo=1.85, omb=(-60, .25))


@cle("f_hate")
def f_hate():
    """Un engrenage de laiton qui tourne."""
    base()
    laiton("laiton", (.660, .370, .110), .22, lo=.32)
    ferre("fer_", (.110, .110, .130), .30, clair=(.85, .85, .95))
    acier("acier", (.42, .43, .48), .18)
    gemme("rubis", (.30, .004, .02), (1.0, .10, .12), (1, .8, .75), 1.8, .05, .05, .4)
    g = [LD.engrenage(35, 16, 9, "laiton", .62, .20), lathe([(.01, -5), (11, -5), (12.5, -3.5), (12.5, 3.5), (11, 5), (.01, 5)], 60, M["laiton"])]
    for i in range(5):                                      # rais courbes
        a = i * 2 * PI / 5
        g.append(tu([(math.cos(a) * 9, math.sin(a) * 9, 0), (math.cos(a + .28) * 16, math.sin(a + .28) * 16, 0), (math.cos(a + .36) * 25, math.sin(a + .36) * 25, 0)], [3.6, 2.6, 3.2], 12, "laiton", 24))
    for r in (24.6, 29.4):
        g.append(rond(r, .55, "fer_", (0, 0, 4.7), (0, 0, 0)))
    for i in range(16):
        a = i * 2 * PI / 16
        g.append(boulon((math.cos(a) * 27, math.sin(a) * 27, 4.6), 1.1, "fer_", (0, 0, 1)))
    g += [place(lathe([(.01, 0), (6.4, 0), (7.0, 2), (5.6, 4.6), (3.8, 5.0), (.01, 4.2)], 40, M["fer_"]), (0, 0, 5)), H.blob((0, 0, 9.4), (3.8, 3.8, 2.4), "rubis", sub=4)]
    p = [LD.engrenage(15, 10, 8, "acier", .55, .26), lathe([(.01, -5), (5.5, -5), (6.0, 0), (5.5, 6), (.01, 6)], 30, M["acier"]), H.blob((0, 0, 6.5), (2.4, 2.4, 1.5), "rubis", sub=3)]
    for i in range(3):
        a = i * 2 * PI / 3
        p.append(tu([(math.cos(a) * 4, math.sin(a) * 4, 0), (math.cos(a) * 10, math.sin(a) * 10, 0)], [2.2, 2.0], 10, "acier"))
    pose(p, (0, 0, 0), (0, 0, 13))
    pose(p, (35, -29.5, 1))
    o = g + p
    TR = (((-8, 7, 0), (0, 0, 0), 1.02), ((0, 0, 0), (64, 0, 0), 1.0), ((0, 0, 0), (0, 0, 20), 1.0))
    tr(o, *TR)
    vue(52, 32, 3)
    c = pt((0, 0, 6), *TR)
    A_ = lambda r, d0, d1, n=16: [pt((math.cos(q) * r, math.sin(q) * r, 5), *TR) for q in np.radians(np.linspace(d0, d1, n))]

    def ap(T):
        for r, a0, a1, w, k in ((44, 60, 165, .026, 1.0), (49, 80, 150, .014, .7), (44, 200, 262, .024, .9), (31, 100, 170, .012, .5)):      # il tourne : filés de lumiere
            filet_(T, A_(r, a0, a1), [.002, w * .6, w], (2.1, 1.35, .50), k, 1.2)
        etoile(T, A_(44, 60, 165)[-1], .15, (2.7, 2.2, 1.3), .85, 0, .08)
        etoile(T, pt((-14, 26, 8), *TR), .13, (2.7, 2.3, 1.6), .8, 0, .08)
        etincelles(T, 20, pt((22, -18, 4), *TR), .5, FEU, 4, 300, .7, .005, .04, 2.2, .05)
    signe_("f_hate", o, "forge", 307, ap=ap, expo=1.6, omb=(-60, .3))


@cle("f_vitesse")
def f_vitesse():
    """Une longue plume prise dans le vent."""
    base()
    nacre("nacre", 1.0, .32)
    ferre("fer_", (.130, .135, .160), .28, clair=(.9, .95, 1.0))
    dore("or_", (.90, .54, .16), .20)
    p = TE.penne(98, 27, (.90, .84, .72), (.50, .56, .66), (.95, .97, 1.0), 5, .20, .0, .13)
    o = list(p)
    o.append(place(lathe([(.01, -15), (.5, -14), (1.6, -7), (2.4, 0), (2.8, 6), (2.2, 9)], 20, M["fer_"], cap=False), (0, 0, -1)))
    for z in (0, 6):
        o.append(place(rond(2.8, .7, "or_", (0, 0, 0), (0, 0, 0)), (0, 0, z)))
    TR = (((-6, 0, -44), (0, 0, 0), 1.0), ((0, 0, 0), (0, 0, 14), 1.0), ((0, 0, 0), (0, 44, 0), 1.0), ((-1, 0, -1), (0, 0, 0), 1.0))
    tr(o, *TR)
    vue(50, 32, 2)

    def vent(T, k, seed, n):
        g = rg(seed)
        for i in range(n):
            y, x0, l = g.uniform(-.8, .85), g.uniform(-1.25, -.1), g.uniform(.7, 1.5)
            b = g.uniform(-.10, .16)
            filet_(T, [(x0, y), (x0 + l * .35, y + b), (x0 + l * .7, y + b * .3), (x0 + l, y + b * 1.4)], [.002, g.uniform(.008, .022), .010, .001], (1.0, 1.25, 1.55), g.uniform(.35, .85) * k, 1.2)

    def av(T):
        halo(T, (.1, .15), .7, (.30, .45, .75), .30, 1.7)
        vent(T, .55, 5, 12)

    def ap(T):
        vent(T, .6, 11, 4)
        P = [(-.95, -.30), (-.45, -.58), (.05, -.42), (.12, -.14), (-.10, -.08), (-.16, -.28), (.10, -.52), (.62, -.60)]                # une boucle de vent
        filet_(T, P, [.002, .018, .022, .016, .012, .012, .012, .001], (1.2, 1.45, 1.8), .85, 1.2)
        etoile(T, pt((18, 0, 92), *TR), .15, (2.4, 2.5, 2.7), .85, 0, .08)
    signe_("f_vitesse", o, "forge", 308, (0, .1), av=av, ap=ap, expo=1.6, omb=(-60, .3))


@cle("f_critique")
def f_critique():
    """Un oeil de verre a la pupille fine."""
    base()
    nacre("globe", 1.0, .06)
    ferre("fer_", (.120, .115, .135), .28, clair=(.90, .86, .95), ao=5)
    dore("or_", (.90, .54, .16), .20)
    R = 27
    n, m = 190, 320
    t, a = np.meshgrid(np.linspace(0, PI, n), np.linspace(0, 2 * PI, m, endpoint=False), indexing="ij")
    r = np.sin(t) * (t < PI / 2) + (t >= PI / 2) * 1.0
    x, z = np.cos(a) * np.sin(t), np.sin(a) * np.sin(t)
    fi = .5 + .5 * np.sin(a * 38 + 2.5 * bruit(np.cos(a) * 4, np.sin(a) * 4 + r * 3, 3, 4))
    b = bruit(np.cos(a) * 8 * (1 + r), np.sin(a) * 8 * (1 + r), 3, 7)
    ir = np.clip(r / .66, 0, 1)
    c = np.where((ir < .5)[..., None], np.array((1.0, .82, .10)) + (np.array((.96, .30, .02)) - np.array((1.0, .82, .10))) * (ir / .5)[..., None], np.array((.96, .30, .02)) + (np.array((.30, .030, .004)) - np.array((.96, .30, .02))) * ((ir - .5) / .5)[..., None])
    c = c * (.50 + .75 * fi + .5 * b)[..., None]
    v_ = np.exp(-(np.abs(bruit(x * 3.2, z * 3.2 + (t > PI / 2) * 5, 5, 12)) / .030) ** 2) * sstep(.70, .95, r)            # veines
    bl = np.array((.78, .74, .70)) * (1 - .30 * sstep(.66, .74, r) * sstep(.95, .74, r))[..., None] * (1 - v_)[..., None] + np.array((.62, .05, .03)) * v_[..., None]
    k = sstep(.64, .68, r)[..., None]
    c = c * (1 - k) + bl * k
    c = c * (1 - .80 * np.exp(-((r - .665) / .035) ** 2))[..., None]
    pu = np.abs(x) / (.095 * np.sqrt(np.clip(1 - (z / .55) ** 2, 1e-4, 1)))
    pu = np.where(np.abs(z) < .55, pu, 9)
    k = (sstep(1.15, .85, pu) * (t < PI / 2))[..., None]
    c = c * (1 - k) + np.array((.006, .003, .004)) * k
    d = 1 + .055 * np.exp(-(r / .45) ** 2) * (t < PI / 2)
    G = np.stack([x * R * d, -np.cos(t) * R * d, z * R * d], -1)
    o = [tisse(G, "globe", True, 0, c)]
    # la griffe de fer qui le tient
    for i in range(5):
        q = -PI / 2 + (i - 2) * .66 if i != 2 else -PI / 2
        d_ = V3(math.cos(q), 0, math.sin(q))
        y = 8 if i != 2 else -6
        P = [(0, 6, -47), tuple(d_ * 19 + (0, y + 3, -22)), tuple(d_ * 29.5 + (0, y, -8 * (i != 2))), tuple(d_ * 28.5 + (0, y - 8, 3 * (i != 2))), tuple(d_ * 24.5 + (0, y - 14, 8 * (i != 2)))]
        o.append(tu(P, [4.2, 3.4, 3.0, 2.4, .4], 12, "fer_", 50))
    o += [place(lathe([(.01, -6), (12, -6), (13.5, -4.6), (12, -2.8), (6, 0), (5, 4), (6.4, 6), (.01, 7)], 50, M["fer_"]), (0, 6, -52)), place(rond(12.6, 1.1, "or_", (0, 0, 0), (0, 0, 0)), (0, 6, -56.6)), place(rond(5.6, 1.0, "or_", (0, 0, 0), (0, 0, 0)), (0, 6, -47))]
    TR = (((0, 0, 11), (0, 0, 0), 1.10), ((0, 0, 0), (0, 0, -10), 1.0), ((0, 0, -1), (0, 7, 0), 1.0))
    tr(o, *TR)
    vue(52, 32, 4)
    c_ = pt((0, -R, 0), *TR)

    def ap(T):
        for (dx, dy, w, h, k) in ((-.21, .25, .11, .16, 1.0), (.20, -.23, .06, .05, .55)):                # reflets du verre
            q = np.hypot((X - c_[0] - dx - .25 * (Y - c_[1] - dy)) / w, (Y - c_[1] - dy) / h)
            T.couvre(np.array((2.0, 2.0, 2.1)), sstep(1.0, .55, q) * .75 * k)
        q = np.hypot(X - c_[0], Y - c_[1])
        T.ajoute(np.exp(-((q - .575) / .030) ** 2) * sstep(-.3, .6, (Y - c_[1]) - (X - c_[0])) * .5, (1.3, 1.4, 1.7))
        halo(T, c_, .34, (1.5, .55, .08), .20, 1.6)
        etoile(T, c_ + (-.21, .27), .19, (2.6, 2.6, 2.6), .85, 0, .07)
    signe_("f_critique", o, "forge", 309, ap=ap, expo=1.7, omb=(-60, .3))


@cle("f_soin")
def f_soin():
    """Une goutte de seve rouge et or."""
    base()
    ferre("fer_", (.150, .150, .170), .30, clair=(.88, .88, .96), ao=5)
    dore("or_", (.90, .54, .16), .20)
    ecorce("ecorce", (.110, .062, .036), lo=.25, hi=2.2)
    gemme("seve", (.26, .008, .006), (.92, .11, .02), (1, .78, .25), .95, .055, .04, .85)
    lave("filet_or", (.9, .34, .04), (1.0, .74, .22), .12, .35, 2.2, bosse=0)
    b = rondin(120, 21, 5, relief_=1.2, bouts=(0, 0), m=150)
    b = b if isinstance(b, list) else [b]
    pose(b, (0, 0, 0), (0, 0, 0))
    pose(b, (-47, 16, 10), (0, 6, 0))
    o = b
    d = V3(1, -.30, -.10)                                   # le bec de fer plante dans le tronc
    d /= np.linalg.norm(d)
    p0 = V3(-36, 6, 31)
    o.append(vers(lathe([(9.5, -8), (10.5, 0), (8.6, 4), (6.8, 8), (6.4, 26), (7.6, 28), (7.6, 31), (5.8, 32), (5.0, 26), (.01, 24)], 50, M["fer_"]), tuple(p0), tuple(d)))
    for t in (6, 22):
        o.append(vers(place(rond(7.4, 1.2, "or_", (0, 0, 0), (0, 0, 0)), (0, 0, 0)), tuple(p0 + d * t), tuple(d)))
    e = p0 + d * 32
    r = [(0.4, 40), (2.6, 32), (2.4, 26), (3.4, 20), (8.5, 10), (13.8, -2), (15.5, -12), (13.6, -22), (7.8, -28.5), (.01, -31)]
    S_ = spline(np.array([(a, z, 0) for a, z in r], float), 110)
    g = lathe([(max(a, .01), z) for a, z, _ in S_[::-1]], 90, M["seve"])
    V = getV(g)
    c = V3(e[0] + 6.5, e[1] - 2, e[2] - 37)
    k = sstep(18, 40, V[:, 2])
    V[:, 0] -= k * 5.5
    V[:, 1] += k * 1.0
    setV(g, V)
    o.append(place(g, tuple(c)))
    o.append(H.limb([tuple(e - d * 6), tuple(e + (1.4, 0, -1)), tuple(e + (1.8, -.5, -5))], [5.4, 5.0, 3.0], "seve", 20, 30, .2))
    for i in range(2):                                      # des filets d'or tournent dans la seve
        a = np.linspace(0, 2 * PI * 1.5, 90) + i * PI
        z = np.linspace(8, -25, 90)
        R = np.interp(z, [-31, -28.5, -22, -12, -2, 10], [0, 7.8, 13.6, 15.5, 13.8, 8.5]) * 1.015
        o.append(tu(np.c_[c[0] + np.cos(a) * R, c[1] + np.sin(a) * R, c[2] + z], [.2, 1.5, 1.9, 1.3, .2], 9, "filet_or"))
    o.append(H.blob(tuple(c + (3, -2, -42)), (3.4, 3.4, 4.2), "seve", sub=4))
    TR = (((4, 0, -2), (0, 0, 0), 1.0),)
    tr(o, *TR)
    vue(50, 32, 3)
    f = pt(tuple(c + (0, -14, -10)), *TR)
    point(tuple(place_pts(np.array([c + (2, -26, -8)]), *TR)[0]), (1, .60, .22), 3.5, 5)

    def av(T):
        halo(T, f, .6, (1.5, .42, .10), .65, 1.6)

    def ap(T):
        halo(T, f, .38, (1.6, .45, .08), .25, 1.6)
        q = np.hypot((X - f[0] + .10 - .2 * (Y - f[1] - .12)) / .050, (Y - f[1] - .12) / .115)
        T.couvre(np.array((2.4, 2.1, 1.7)), sstep(1.0, .5, q) * .8)
        etoile(T, f + (-.10, .16), .17, (2.8, 2.3, 1.5), .85, 0, .08)
        poussiere(T, 16, (2.2, 1.2, .35), 5, (-.3, .9, -.8, .6))
    signe_("f_soin", o, "forge", 310, tuple(f), av=av, ap=ap, expo=1.65, omb=(-60, .3))


@cle("f_perce")
def f_perce():
    """Un poincon qui traverse une plaque."""
    base()
    ferre("plaque_", (.120, .125, .150), .32, clair=(.80, .84, .95), ao=6)
    acier("acier", (.58, .59, .64), .13, lo=.45, hi=1.7)
    dore("or_", (.90, .54, .16), .20)
    bois("wood", (.190, .080, .040), hi=2.0)
    lave("vif", (.30, .10, .05), (1.0, .46, .10), .10, .22, 6.0)
    n, m = 90, 220                                          # la plaque : percee, levres dechirees vers nous
    t, a = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 2 * PI, m, endpoint=False), indexing="ij")
    w = 1 / np.maximum(np.abs(np.cos(a)), np.abs(np.sin(a)))
    w = np.minimum(w, 1.28)
    den = np.abs(((a * 7 / (2 * PI)) % 1) - .5) * 2         # sept petales de metal
    r0 = 9 + 5.0 * den ** 1.6
    r = r0 + (37 * w - r0) * t ** 1.25
    d = r - r0
    y = -(14 * (1 - den) ** .8 + 3) * np.exp(-d / 6.0) - 3.0 * np.exp(-((r - 18) / 9) ** 2) + .8 * bruit(np.cos(a) * r / 14, np.sin(a) * r / 14, 3, 4)
    r = r - 5.0 * np.exp(-d / 4.0) * (1 - den)
    G = np.stack([np.cos(a) * r, y, np.sin(a) * r], -1)
    p = tisse(G, "plaque_", True, 3.0)
    apply_mod(p, "BEVEL", width=.4, segments=2, limit_method="ANGLE")
    o = [p]
    for s1 in (1, -1):
        for s2 in (1, -1):
            o.append(boulon((s1 * 30, -2.4, s2 * 30), 3.2, "or_"))
    o.append(place(rond(9.5, 1.0, "vif", (0, 0, 0), (90, 0, 0)), (0, -3.5, 0)))
    q = [lathe([(.01, -52), (.5, -50), (6.4, -22), (7.4, -6), (7.4, 14), (8.6, 16), (8.6, 20), (7.0, 22)], 8, M["acier"], cap=False, smooth=False),
         lathe([(7.0, 20), (9.4, 22), (10.2, 26), (8.4, 30), (8.8, 44), (10.4, 56), (10.0, 62), (.01, 64)], 40, M["wood"]), place(lathe([(9.8, 0), (11.4, .8), (11.4, 5), (10, 6)], 40, M["or_"], cap=False), (0, 0, 57)), place(lathe([(8.4, 0), (10.2, .8), (10.2, 4), (8.4, 5)], 40, M["or_"], cap=False), (0, 0, 19))]
    for k in q:                                             # la pointe sort vers nous
        V = getV(k)
        setV(k, np.stack([V[:, 0], V[:, 2], -V[:, 1]], 1))
    o += q
    TR = (((0, 8, 0), (0, 0, 0), .98), ((0, 0, 0), (0, 0, -46), 1.0), ((0, 0, 0), (0, 0, 0), 1.0), ((3, 0, 0), (0, -14, 0), 1.0))
    tr(o, *TR)
    vue(50, 32, 14)
    e, c = pt((0, -52, 0), *TR), pt((0, -8, 0), *TR)
    point(tuple(place_pts(np.array([(0., -16, 12)]), *TR)[0]), (1, .52, .18), 5, 3)

    def ap(T):
        halo(T, c, .28, (1.6, .60, .12), .38, 1.5)
        etincelles(T, 60, c, 1.0, FEU, 5, math.degrees(math.atan2(*(e - c)[::-1])), .75, .006, .055, 2.6, .12)
        etoile(T, e, .24, (2.7, 2.5, 2.3), .95, 0, .065)
    signe_("f_perce", o, "forge", 311, tuple(c), ap=ap, expo=1.8, omb=(-60, .25))


@cle("f_tenacite")
def f_tenacite():
    """Une racine tordue autour d'un poing."""
    base()
    ferre("gant_f", (.060, .062, .075), .40, clair=(.62, .66, .78), ao=5)
    ferre("plaque_", (.210, .215, .245), .28, clair=(.95, .95, 1.0), ao=5)
    mk("racine_", (.160, .080, .036), .75, lo=.38, hi=2.0, edge=1.4, ao=10, scale=.06, cavity=.9, bump=.6, bump_scale=.6)
    nacre("nacre", 1.0, .45)
    m, H_ = main_(POING, [(9, -4, -7), (17, -12, 0), (13.5, -21.5, 4.5), (3.5, -24.5, 5.5)], .4, "gant_f", "fer", "plaque_", poignet=-66, larg=1.06)
    v, D = H_["v"], H_["D"]
    o = list(m)
    g = rg(6)
    F_ = []

    def enroule(z0, z1, tours_, ph, r0, r1, seed, bout, off=2.4, haut=None):
        a = np.linspace(0, 2 * PI * tours_, int(26 * tours_)) + ph
        z = np.linspace(z0, z1, len(a)) + 2.0 * np.sin(a * 1.7 + seed)
        P = [v.onto(D, [(0, -4 * sstep(-14, 6, q), q)], (math.cos(b), math.sin(b), 0), off, 42)[0] for b, q in zip(a, z)]
        P = [V3(*q) for q in P]
        P = [P[0] * (1.0, 1.0, 1) + (g.uniform(-3, 3), 6, -14)] + P + [P[-1] + np.array(k, float) for k in bout]
        F_.append(np.array(P))
        return racine(P, r0, r1, seed, "racine_", 260, 6)
    o.append(enroule(-62, 9, 3.4, 1.2, 5.4, 2.2, 3, [(4, -4, 7), (12, -5, 12), (14, -4, 20)]))
    o.append(enroule(-58, -4, 2.6, 3.8, 4.0, 1.6, 8, [(-6, -5, 6), (-13, -6, 8), (-19, -4, 16), (-15, -3, 22)]))
    o.append(enroule(-40, 15, 1.7, 5.4, 2.8, 1.0, 13, [(2, 0, 7), (-2, -1, 14), (4, 0, 20)], 3.6))
    for i, F in enumerate(F_):                              # radicelles et quelques feuilles
        for k in range(5):
            p = F[int(g.uniform(.2, .95) * (len(F) - 1))]
            d = g.normal(size=3) * (1, .5, 1) + (0, -.6, 0)
            d /= np.linalg.norm(d)
            o.append(racine([p, p + d * 6 + (0, 0, 1), p + d * 11 + (0, 0, 4), p + d * 15 + (0, 0, 9)], 1.2, .2, 20 + i * 5 + k, "racine_", 30))
        for k in range(2):
            p = F[-1 - k]
            f = feuille_v(13, 5, np.array((.14, .38, .07)), i + k, .05)
            o.append(place(f, tuple(p), (-20, g.uniform(-60, 60), 0)))
    TR = (((0, 0, 23), (0, 0, 0), .96), ((0, 0, 0), (0, -17, 0), 1.0), ((0, 0, 0), (0, 0, -18), 1.0), ((-3, 0, -1), (0, 0, 0), 1.0))
    tr(o, *TR)
    vue(52, 32, 2)

    def ap(T):
        etoile(T, pt((-8, -22, 14), *TR), .13, (2.5, 2.4, 2.4), .8, 0, .08)
        poussiere(T, 16, (1.0, 1.8, .5), 5)
    signe_("f_tenacite", o, "forge", 312, ap=ap, expo=1.85, omb=(-60, .3))


# ================================================================== Decrets


def arene_sol(R=60, seed=0, c=(.20, .175, .165), mat="dalle_", pas=8.5, n=230, m=520, creux=.9, motif=None):
    """Sol rond de l'arene : dalles en couronnes, joints creux, usure. motif(r, a) -> (masque, couleur) pour un dessin peint sur la pierre."""
    r, a = np.meshgrid(np.linspace(.01, 1, n) * R, np.linspace(0, 2 * PI, m, endpoint=False), indexing="ij")
    k = np.floor(r / pas)
    nb = np.maximum(1, np.round(2 * PI * (k + .5) * 1.0))
    u = a / (2 * PI) * nb + .37 * k
    du = np.minimum(u % 1, 1 - u % 1) * 2 * PI * r / nb
    dr = np.minimum(r % pas, pas - r % pas)
    j = np.minimum(np.where(k > 0, du, 9), dr)
    h = np.sin((np.floor(u) % nb) * 12.9898 + k * 78.233) * 43758.5453
    h = h - np.floor(h)
    x, y = np.cos(a) * r, np.sin(a) * r
    b = bruit(x / 6, y / 6, 4, seed)
    z = -creux * np.exp(-(j / .55) ** 2) + .45 * (h - .5) + .30 * b
    C = np.asarray(c, float) * ((.62 + .62 * h + .55 * b) * (1 - .72 * np.exp(-(j / .50) ** 2)))[..., None]
    if motif:
        q, col = motif(r, a)
        C = C * (1 - .8 * q[..., None]) + np.asarray(col) * (q * (.8 + .5 * b))[..., None]
    return tisse(np.stack([x, y, z], -1), mat, True, 0, C)


def petit_homme(p, rz, mat, h=11.0, seed=0, arme="fer_"):
    """Combattant minuscule : cape, tete, epee."""
    k = h / 11
    o = [lathe([(.01, 9.2), (1.3, 9.0), (2.3, 7.6), (2.6, 5), (3.4, 1), (3.6, 0)], 14, M[mat]), H.blob((0, 0, 10.4), 1.55, mat, sub=2), tu([(-3, -2, 6.5), (-4.5, -6.5, 8.5), (-5.2, -9.5, 11)], [.55, .5, .1], 6, arme)]
    pose(o, (0, 0, 0), (0, 0, rz), k)
    return pose(o, p)


@cle("d_feu")
def d_feu():
    """Un cercle de feu se resserre sur une arene vue du ciel."""
    base()
    nacre("dalle_", 1.0, .8)
    pierre_("mur", (.120, .100, .095), patine=(.045, .035, .030), seuil=.4)
    etoffe_("bleu_", (.060, .16, .42), .7, clair=(.5, .75, 1))
    etoffe_("roug_", (.42, .050, .035), .7, clair=(1, .5, .35))
    ferre("fer_", (.40, .40, .44), .3)

    def motif(r, a):
        q = (np.abs(r - 24) < .7) | (np.abs(r - 21.5) < .35) | ((r < 21) & (np.abs(np.sin(a * 4)) * r < 1.6 * (1 - r / 21) + .25))
        return q.astype(float), (.56, .32, .14)
    o = [arene_sol(60, 3, (.155, .125, .110), motif=motif)]
    g = rg(4)
    for k in range(4):                                      # l'enceinte et ses gradins, dans l'ombre
        R = 62 + k * 7
        n = 34 + k * 4
        for i in range(n):
            a = (i + .5 * (k % 2)) * 2 * PI / n
            b = block(2 * PI * R / n * .96, 7, 8 + k * 6, 100 + k * 50 + i, M["mur"], 5, .5)
            o.append(place(place(b, (0, 0, 0), (0, 0, math.degrees(a) + 90)), (math.cos(a) * R, math.sin(a) * R, 0)))
    for p, rz, mt in (((-7, 5, 0), 200, "bleu_"), ((-13, -3, 0), 230, "bleu_"), ((8, -4, 0), 20, "roug_"), ((13, 4, 0), 45, "roug_")):
        o += petit_homme(p, rz, mt, 12.5)
    TR = (((0, 2, -4), (0, 0, 0), .86),)
    tr(o, *TR)
    vue(52, 34, 56)
    RF = 40
    for i in range(12):
        a = i * PI / 6
        point(tuple(place_pts(np.array([(math.cos(a) * RF, math.sin(a) * RF, 7)]), *TR)[0]), (1, .42, .10), 9, 4)

    def cercle(T, cote):
        L = []
        for i in range(46):
            a = 2 * PI * (i + g.uniform(-.3, .3)) / 46
            if (math.sin(a) > -.05) != cote:
                continue
            p = pt((math.cos(a) * RF, math.sin(a) * RF, 0), *TR)
            c = pt((0, 0, 0), *TR)
            d = (c - p) / np.linalg.norm(c - p)
            u = np.array((d[0] * .35, .85))
            l = g.uniform(.13, .26) * (1.0 if cote else 1.2)
            w = g.uniform(.030, .052)
            v = np.array((-u[1], u[0])) * g.uniform(-.25, .25)
            L.append(([p - (0, .015), p + u * l * .35 + v * l, p + u * l * .7 - v * l * .6, p + u * l + v * l * .5], [w * .8, w, w * .55, .004]))
        feu(T, L, FEU, 5 + cote, .06, 1.0, 3.2, .60, .35)

    def ap(T):
        P = [pt((math.cos(a) * RF, math.sin(a) * RF, 1), *TR) for a in np.linspace(0, 2 * PI, 50)]
        filet_(T, P, [.05] * 4, (1.7, .55, .08), .55, 1.5)
        cercle(T, True)
        cercle(T, False)
        etincelles(T, 60, (0, 0), 1.0, FEU, 6, 90, 1.2, .005, .035, 2.3, .4)
        poudre_(T, .8 * sstep(.62, 1.05, np.hypot(X, Y * 1.1)), (.050, .026, .026), 5, 2.2, .75)
    signe_("d_feu", o, "scene", 401, (0, 0), c=(.55, .22, .08), ap=ap, expo=1.6, omb=None)


@cle("d_fleurs")
def d_fleurs():
    """Une arene envahie de fleurs lumineuses."""
    base()
    nacre("dalle_", 1.0, .8)
    nacre("nacre", 1.0, .45)
    pierre_("mur", (.115, .120, .150), patine=(.045, .080, .060), seuil=.45)
    matiere("tige", (.030, .150, .070), .5, clair=(.4, .9, .5), ao=4)
    lumi("coeur_", (1.0, .80, .34), 3.0)
    g = rg(6)
    o = [arene_sol(74, 5, (.090, .115, .115))]
    for i in range(13):                                     # arcades du fond
        a = math.radians(24 + i * 11)
        c, s = math.cos(a) * 74, math.sin(a) * 74
        q = [place(block(6.5, 7, 34, 10 + i, M["mur"], 9, .5), (0, 0, 0)), place(block(9, 9, 4, 40 + i, M["mur"], 9, .4), (0, 0, 32)), place(block(17.5, 8, 9, 70 + i, M["mur"], 9, .5), (0, 0, 46))]
        q.append(tu([(math.cos(b) * 7.2 + 7.2, 0, 36 + math.sin(b) * 9) for b in np.linspace(0, PI, 14)], 3.0, 8, "mur"))
        pose(q, (0, 0, 0), (0, 0, math.degrees(a) + 90))
        o += pose(q, (c, s, 0))
    ROSE, BLEU, OR = ((.28, .006, .10), (.78, .050, .30), (.95, .34, .62)), ((.020, .024, .26), (.085, .15, .78), (.34, .60, 1.0)), ((.34, .070, .006), (.86, .32, .030), (1.0, .72, .24))
    FL = []
    for x, y, z, r, k, inc in ((-19, -34, 22, 17, ROSE, .25), (21, -30, 14, 14, BLEU, .45), (3, -44, 5, 11, OR, .7), (-37, -18, 12, 11, BLEU, .5), (38, -12, 25, 11, ROSE, .35), (6, -8, 30, 10, ROSE, .3), (-8, 6, 17, 8, OR, .4), (-41, -44, 3, 9, OR, .8), (40, -44, 3, 10, ROSE, .8), (22, 14, 14, 7, OR, .4), (-26, 18, 20, 7, ROSE, .4), (-46, 14, 14, 7, OR, .4), (48, 18, 16, 7, BLEU, .4)):
        d = V3(g.normal() * .22, -1, inc)
        f = TE.fleur((x, y, z), r, tuple(d), k, "coeur_", int(g.integers(50)), 6, "nacre")
        o += f
        o.append(tu([(x + g.normal() * 5, y + 6, 0), (x + g.normal() * 3, y + 4, z * .5), (x, y + 1.0, z)], [1.3, 1.0, .9], 8, "tige"))
        for _ in range(2):
            o.append(place(feuille_v(r * .95, r * .33, np.array((.05, .28, .12)), int(g.integers(90))), (x + g.normal() * 2, y + 3, z * g.uniform(.1, .5)), (g.uniform(-40, 0), g.uniform(-75, 75), 0)))
        FL.append((V3(x, y, z), r, k[1]))
    for i in range(90):                                     # un tapis de petites, au sol
        x, y = g.uniform(-66, 66), g.uniform(-56, 52)
        if x * x + y * y > 68 ** 2:
            continue
        k = (ROSE, BLEU, OR)[int(g.integers(3))]
        o += TE.fleur((x, y, 2.4), g.uniform(2.8, 4.6), (g.normal() * .3, -.6, 1), k, "coeur_", i, 5, "nacre")
    TR = (((0, 6, -20), (0, 0, 0), .86),)
    tr(o, *TR)
    vue(50, 36, 14)
    for p, r, c in FL[:6]:
        point(tuple(place_pts(np.array([p + (0, -10, 2)]), *TR)[0]), c, 2.4, 4)

    def av(T):
        halo(T, (0, .45), .8, (.45, .75, 1.0), .5, 1.7)

    def ap(T):
        for p, r, c in FL:
            q = pt(tuple(p + (0, -2, 0)), *TR)
            halo(T, q, r * .024, tuple(np.array(c) * 1.4), .16, 1.6)
            halo(T, q, r * .006, (2.4, 1.7, .7), .5, 1.5)
        g = rg(8)
        for i in range(46):
            p = np.array((g.uniform(-1, 1), g.uniform(-.7, .95)))
            c = ((1.9, 1.5, .6), (1.7, .6, 1.2), (.7, 1.2, 2.2))[i % 3]
            halo(T, p, g.uniform(.008, .022), c, g.uniform(.7, 1.6), 1.6)
        etoile(T, pt((-19, -40, 23), *TR), .20, (2.6, 2.2, 1.8), .8, 0, .07)
    signe_("d_fleurs", o, "scene", 402, (0, .4), c=(.16, .34, .46), av=av, ap=ap, expo=1.15, omb=(-60, .2), lg=(.8, .7, 1.8), ld=(.6, 1.0, 1.8))


@cle("d_or")
def d_or():
    """Des pieces d'or tombent du ciel."""
    base()
    dore("or_", (1.0, .64, .19), .16)
    nacre("dalle_", 1.0, .8)
    pierre_("mur", (.110, .095, .100), patine=(.045, .035, .035), seuil=.4)
    g = rg(11)
    o = [arene_sol(70, 5, (.110, .090, .085))]
    for i in range(21):                                     # le mur du fond
        a = math.radians(5 + i * 8.5)
        q = [block(10.5, 7, 17, 10 + i, M["mur"], 9, .5), place(block(6, 7, 7, 40 + i, M["mur"], 9, .5), (0, 0, 15))]
        pose(q, (0, 0, 0), (0, 0, math.degrees(a) + 90))
        o += pose(q, (math.cos(a) * 70, math.sin(a) * 70, 0))
    for i in range(70):                                     # celles qui ont deja touche le sol
        a, r = g.uniform(0, 2 * PI), abs(g.normal()) * 20
        p = piece_(5.2, .8, "or_", 1)
        o += pose(p, (math.cos(a) * r, math.sin(a) * r * .8 - 14, 1.2 + max(0, 7 - r * .42) * g.uniform(0, 1)), (90 + g.normal() * 14, g.normal() * 14, g.uniform(0, 360)))
    pose(o, (0, 0, -46))
    PC = [(-17, -40, 14, 13.5, (18, 30, 12)), (17, -30, 30, 12, (-28, -36, 40)), (22, -44, -3, 12.5, (34, 24, -20)), (-30, -14, 38, 10, (10, -52, 20)), (-3, -6, 44, 8.5, (50, 10, 0)), (-36, -34, -12, 10, (-34, 44, 10)), (1, -26, -6, 8.5, (60, -10, 30)),
          (40, -6, 36, 8.5, (20, 60, 0)), (6, 12, 24, 6.5, (-20, 40, 0)), (-14, 16, 18, 6, (40, -20, 0)), (32, 14, 14, 6, (0, 50, 0)), (-40, 14, 14, 6, (30, 20, 0)), (14, 26, 46, 5.5, (30, -30, 0)), (-24, 26, 48, 5.5, (10, 40, 0))]
    CH = []
    for x, y, z, R, r in PC:
        p = piece_(R, R * .13, "or_", 0)
        q = [rond(R * .90, R * .035, "or_", (0, -R * .13, 0), (90, 0, 0))]
        o += pose(p + q, (x, y, z), r)
        CH.append((V3(x, y, z), R))
    vue(50, 38, 7)

    def av(T):
        for x, w, k in ((-.35, .16, .7), (.05, .24, 1.0), (.42, .14, .7)):
            filet_(T, [(x * .7, 1.2), (x * 1.3, -.8)], [w * .7, w * 1.4], (1.4, .85, .28), k * .5, 1.5)
        halo(T, (0, 1.0), .9, (1.9, 1.25, .5), .8, 1.6)

    def ap(T):
        for p, R in CH:
            q, h = proj(p + (0, 0, R))[0], proj(p + (0, 0, R + 26))[0]
            filet_(T, [h, q], [.002, R * .0045], (1.8, 1.1, .35), .55, 1.3)
        for i in (0, 1, 2, 3):
            p, R = CH[i]
            etoile(T, proj(p + (-R * .5, -3, R * .6))[0], .17 - .02 * i, (2.8, 2.3, 1.3), .9, 0, .07)
        poussiere(T, 34, (2.2, 1.5, .5), 6)
        halo(T, proj((0, -14, -42))[0], .40, (1.6, .95, .25), .35, 1.6, .4)
    signe_("d_or", o, "scene", 403, (0, .7), c=(.55, .34, .12), av=av, ap=ap, expo=1.55, omb=(-60, .2))


@cle("d_geants")
def d_geants():
    """Deux geants dansent parmi des tours."""
    base()
    etoffe_("g1", (.130, .200, .330), .7, clair=(.62, .80, 1.0), sombre=(.008, .014, .032))
    etoffe_("g2", (.330, .130, .075), .7, clair=(1.0, .64, .42), sombre=(.030, .008, .006))
    mk("peau_", (.300, .200, .165), .6, lo=.5, hi=1.6, ao=6)
    mk("poil", (.340, .330, .360), .7, lo=.4, hi=1.6, ao=4)
    lumi("oeil", (1.0, .84, .42), 5.0)
    cuir("cuir_", (.070, .042, .036), hi=2.2)
    dore("or_", (.88, .56, .18), .24)
    pierre_("mur", (.150, .150, .185), patine=(.055, .070, .075), seuil=.42)
    matiere("toit", (.110, .050, .085), .6, clair=(.6, .4, .6), ao=5)
    lumi("fen", (1.0, .72, .28), 7.0)
    J1 = dict(bassin=(0, 0, 94), torse=(-3, 0, 131), cou=(-3, 0, 151), tete=(-1, -2, 166), hd=(-9, 0, 92), gd=(-31, -18, 74), pd=(-44, -4, 42), hg=(9, 0, 92), gg=(8, -3, 50), pg=(4, 2, 8), od=(-1, -.1, -.5), og=(.5, -1, 0),
              ed=(-21, 0, 146), cd=(-45, -4, 156), md=(-52, -8, 182), eg=(16, 0, 146), cg=(35, -10, 134), mg=(50, -14, 150))
    v1, Q1 = homme(J1, pas=1.2, muscle=1.4)
    J2 = {k: (-p[0], p[1] + (3 if k[0] == "p" else 0), p[2]) for k, p in J1.items() if k not in ("od", "og")}
    J2 = {{"hd": "hg", "hg": "hd", "gd": "gg", "gg": "gd", "pd": "pg", "pg": "pd", "ed": "eg", "eg": "ed", "cd": "cg", "cg": "cd", "md": "mg", "mg": "md"}.get(k, k): p for k, p in J2.items()}
    J2.update(od=(-.5, -1, 0), og=(1, -.1, -.5), gg=(29, -20, 78), pg=(46, -8, 52), mg=(46, -8, 188))
    v2, Q2 = homme(J2, pas=1.2, muscle=1.0)
    o = []
    for v, Q, mt, x, dz in ((v1, Q1, "g1", -50, 0), (v2, Q2, "g2", 50, -3)):
        p = vetu(v, Q, mt, "peau_", "cuir_", "or_", capuche=False, jupe=30, seed=5, dents=4, k=1.12)
        c = Q["tete"]
        for i in range(16):                                 # barbe et cheveux en meches
            a = i * PI / 15
            p.append(pique(tuple(c + (math.cos(a) * 7.5, -4 * math.sin(a), -5 - 3 * math.sin(a))), (math.cos(a) * .3, -.35 * math.sin(a), -1), 13 + 5 * math.sin(a), 3.0, "poil"))
        h = v.new()
        h.add(ell(tuple(c + (0, 1.5, 4)), (9.6, 11.2, 10)))
        p.append(h.mesh(np.maximum(h.D + bruit_v(h, 3, .8, 3), -(h.Z - c[2] - 1 + (h.Y + 6) * -.4)).astype(np.float32), M["cuir_"], 9000))
        for q in (1, -1):
            p.append(H.blob(tuple(c + (q * 3.4, -9.4, 1.0)), (1.7, 1.0, 1.1), "oeil", sub=2))
        p.append(H.blob(tuple(c + (0, -10.4, -2.0)), (1.9, 2.2, 2.8), "peau_", sub=3))
        p.append(place(rond(10.4, 1.2, "or_", (0, 0, 0), (0, 0, 0), ecr=1.12), tuple(c + (0, 0, 4))))
        pose(p, (0, 0, 0), (0, 10 if x < 0 else -11, 0))
        o += pose(p, (x * 1.42, 0, dz))
    g = rg(4)
    FE = []
    for x, y, r, h in ((-104, -30, 8, 34), (-30, -44, 7, 26), (24, -52, 8, 34), (106, -34, 8, 40), (2, 34, 9, 62), (-86, 26, 10, 84), (92, 26, 10, 78), (54, -60, 7, 12), (-54, -58, 7, 14)):      # les tours leur arrivent au genou
        q = [displace_(lathe([(.01, 0), (r * 1.15, 0), (r, 6), (r * .94, h * .82), (r * 1.22, h * .88), (r * 1.22, h), (.01, h)], 28, M["mur"], smooth=False), .5, 5, int(x))]
        q.append(lathe([(r * 1.4, h), (r * .75, h + r * 1.3), (.01, h + r * 3.0)], 16, M["toit"], smooth=False))
        for i in range(3):
            a = -PI / 2 + g.uniform(-.7, .7)
            z = h * g.uniform(.3, .76)
            q.append(place(H.blob((0, 0, 0), (1.3, .6, 2.1), "fen", sub=2), (math.cos(a) * r, math.sin(a) * r, z)))
            FE.append(V3(x + math.cos(a) * r, y + math.sin(a) * r - 1, z))
        o += pose(q, (x, y, -6))
    TR = (((0, 0, -44), (0, 0, 0), .45),)
    tr(o, *TR)
    vue(50, 32, 6)

    def av(T):                                              # la pleine lune entre eux
        p = np.array((0, .42))
        q = np.hypot(X - p[0], Y - p[1])
        halo(T, p, .95, (.55, .85, 1.5), .6, 1.7)
        T.couvre(np.array((.72, .92, 1.25)) * (.72 + .5 * bruit(X * 4, Y * 4, 4, 5))[..., None], sstep(.40, .385, q))
        poudre_(T, 1.0 * np.exp(-((Y + .75) / .30) ** 2), (.12, .17, .28), 5, 1.8, .8)

    def ap(T):
        poudre_(T, 1.0 * np.exp(-((Y + 1.0) / .20) ** 2), (.16, .22, .34), 9, 2.0, .8)
        for p in FE:
            halo(T, pt(tuple(p + (0, 0, -6)), *TR), .035, (1.7, .95, .28), .7, 1.5)
        etoile(T, pt((0, -14, 146), *TR), .16, (2.4, 2.3, 2.0), .8, 0, .08)
    signe_("d_geants", o, "scene", 404, (0, .4), c=(.16, .28, .52), av=av, ap=ap, expo=1.10, omb=(-60, .2), lg=(.6, 1.0, 2.0), ld=(.7, 1.1, 2.0))


@cle("d_vite")
def d_vite():
    """Une horloge dont les aiguilles brulent."""
    base()
    ferre("cadran_", (.060, .046, .050), .34, clair=(.60, .48, .44), ao=6)
    dore("or_", (.90, .52, .15), .20)
    dore("cuivre", (.52, .20, .070), .28)
    lave("aig", (.10, .040, .025), (1.0, .48, .10), .12, .30, 8.0, bosse=.5)
    o = [place(lathe([(.01, -4), (47, -4), (49, -2), (49, 2), (46.5, 4.6), (44, 4.0), (42.6, 1.6), (.01, 1.6)], 140, M["cadran_"]), (0, 0, 0), (90, 0, 0))]
    a = np.linspace(0, 2 * PI, 200)
    for R, r, y, mt in ((46.6, 3.2, -4.0, "or_"), (42.4, .9, -3.2, "cuivre"), (28.0, .6, -1.9, "cuivre"), (13.0, .7, -1.9, "or_")):
        o.append(tu(np.c_[np.cos(a) * R, 0 * a + y, np.sin(a) * R], r, 12, mt))
    for k in range(60):
        h = k * PI / 30
        u, w = np.array((math.cos(h), math.sin(h))), np.array((-math.sin(h), math.cos(h)))
        if k % 5 == 0:
            gd = k % 15 == 0
            e, i_ = (3.0, 28.8) if gd else (1.9, 31)
            q = relief([tuple(u * 40.5 + w * e), tuple(u * 40.5 - w * e), tuple(u * i_ - w * e * .25), tuple(u * i_ + w * e * .25)], 1.7, "or_", 1.0, .4)
            setV(q, getV(q) + (0, -2.6, 0))
            o.append(q)
        else:
            o.append(H.blob((u[0] * 39, -2.0, u[1] * 39), .9, "cuivre", sub=2))
    for k in range(12):                                     # soleil grave au centre
        h = k * PI / 6
        o.append(tu([(math.cos(h) * 13.5, -2, math.sin(h) * 13.5), (math.cos(h) * (25 if k % 2 == 0 else 20), -2, math.sin(h) * (25 if k % 2 == 0 else 20))], [1.6, .2], 6, "cuivre"))
    A1, A2 = 62, 148                                        # angles des aiguilles (depuis +X)
    for an, L, w, y in ((A1, 38, 4.0, -9), (A2, 27, 5.0, -6)):
        P = [(-9, 0), (-6, w * .7), (0, w * .8), (L * .60, w * .45), (L * .70, w * 1.05), (L, 0), (L * .70, -w * 1.05), (L * .60, -w * .45), (0, -w * .8), (-6, -w * .7)]
        q = relief(P, 1.7, "aig", 1.0, .4)
        o.append(place(place(q, (0, 0, 0), (0, -an, 0)), (0, y, 0)))
    o += [place(lathe([(.01, 0), (6.0, 0), (6.6, 2), (4.8, 4.4), (.01, 5)], 40, M["or_"]), (0, -9, 0), (90, 0, 0))]
    TR = (((0, 2, 0), (0, 0, 0), .98), ((0, 0, 0), (0, 0, -24), 1.0), ((0, 0, 0), (0, 6, 0), 1.0))
    tr(o, *TR)
    vue(52, 32, 5)
    D = lambda an, r, y=-10: (math.cos(math.radians(an)) * r, y, math.sin(math.radians(an)) * r)
    for an, r in ((A1, 34), (A1, 18), (A2, 22)):
        point(tuple(place_pts(np.array([D(an, r, -18)]), *TR)[0]), (1, .42, .10), 8, 3)

    def ap(T):
        g = rg(5)
        L = []
        for an, R, s in ((A1, 39, 1.0), (A2, 28, 1.0)):
            for i in range(17):
                r = R * (i + .5) / 17 + g.normal() * .6
                p = pt(D(an, r), *TR)
                q = pt(D(an - 26, r * .995), *TR)            # la flamme traine derriere l'aiguille qui file
                u = (q - p) * g.uniform(.55, 1.25) + np.array((0, .05 + .05 * g.random()))
                u = u if np.linalg.norm(u) > .10 else u / (np.linalg.norm(u) + 1e-6) * .10
                v = np.array((-u[1], u[0])) * g.uniform(-.3, .3)
                w = .030 + .022 * r / R
                L.append(([p, p + u * .35 + v, p + u * .7 - v * .6, p + u + v * .5], [w * .7, w, w * .55, .004]))
        feu(T, L, FEU, 5, .07, 1.0, 3.0, .60, .45, .93)
        for an, R in ((A1, 38), (A2, 27)):
            e = pt(D(an, R), *TR)
            filet_(T, [pt(D(an, 4), *TR), e], [.012, .018], (2.8, 2.0, .9), .8, 1.2)
            etoile(T, e, .17, (2.8, 2.1, 1.0), .85, 0, .08)
        etincelles(T, 54, pt(D(A1, 28), *TR), .9, FEU, 7, A1 - 100, 1.0, .006, .05, 2.4, .05)
        for r, a0, a1 in ((45, A1 - 8, A1 - 70), (33, A2 - 8, A2 - 60)):
            filet_(T, [pt(D(q, r), *TR) for q in np.linspace(a0, a1, 14)], [.014, .003], (2.0, .85, .20), .8, 1.2)
    signe_("d_vite", o, "scene", 405, (0, 0), c=(.52, .15, .07), ap=ap, expo=1.65, omb=(-60, .25))


@cle("d_lin")
def d_lin():
    """Un etal de bobines et de rubans."""
    base()
    bois("wood", (.180, .085, .045), hi=2.0)
    bois("clair_", (.420, .250, .130), lo=.5, hi=1.6)
    nacre("nacre", 1.0, .75)
    laiton("laiton", (.600, .340, .100), .24, lo=.32)
    lumi("lampe", (1.0, .72, .30), 9.0)
    COUL = [(.55, .050, .045), (.045, .20, .52), (.70, .42, .060), (.050, .34, .18), (.40, .10, .48), (.62, .56, .44), (.72, .20, .055), (.06, .36, .42)]
    for i, c in enumerate(COUL):
        matiere("f%d" % i, c, .5, lo=.5, hi=1.5, ao=3, sombre=tuple(np.array(c) * .1))
    o = []
    for x in np.linspace(-44, 44, 9):                       # le comptoir, de face et de dessus
        o.append(place(block(11.4, 3.5, 30, 130 + int(x), M["wood"], 9, .45), (x, -20, -52)))
    for y in (-16, -5, 6, 17):
        o.append(place(block(102, 11.2, 3.6, 60 + int(y), M["clair_"], 9, .3), (0, y, -22)))
    for s in (1, -1):                                       # poteaux
        o.append(place(block(5, 5, 96, 80 + s, M["wood"], 9, .4), (s * 46, 16, -52)))
        o.append(place(block(5, 5, 82, 84 + s, M["wood"], 9, .4), (s * 46, -14, -20)))
    o.append(H.limb([(-50, -12, 32), (50, -12, 32)], [1.7, 1.7], "clair_", 14, 30, .2))
    o.append(H.limb([(-46, 16, 4), (46, 16, 4)], [2.4, 2.4], "wood", 14, 30, .2))
    # l'auvent raye, borde de festons
    raie = lambda t, s: np.where((np.floor((s + 1) * 4.5) % 2 == 0)[..., None], np.array((.60, .055, .040)), np.array((.62, .54, .42)))
    a = drap([(26, 52), (6, 48), (-16, 40), (-27, 35), (-29, 27)], 110, lambda t, s: (0 * s, 1.5 * np.sin(s * PI * 4.5 + PI / 2) * t + 2.4 * np.abs(np.sin((s + 1) * 4.5 * PI)) * sstep(.86, 1, t)), raie, seed=4)
    o.append(a)
    g = rg(3)
    k = 0
    for j, (y, z, n) in enumerate(((-13, -11, 6), (3, -9, 7), (16, 14.5, 7))):                         # trois rangs de bobines
        for i in range(n):
            x = (i - (n - 1) / 2) * (84 / n) + g.normal() * .8
            h = 7.4 if j < 2 else 6.0
            b = bobine(h, 6.0 if j < 2 else 4.8, "clair_", "f%d" % (k % 8), .62, 2, k, 2.8, 2.3)
            o += pose(b, (x, y, z + (0 if j < 2 else -1)), (g.normal() * 3, g.normal() * 3, 0))
            k += 3
    for i, (x, l) in enumerate(((-37, 27), (-27, 36), (-16, 24), (16, 30), (27, 24), (37, 37))):         # les rubans pendent
        c = np.array(COUL[(i * 3 + 1) % 8])
        P = [(x, -13.5, 33.5), (x + 1, -16, 24), (x - 2, -15, 33 - l * .6), (x + 2.5, -17, 33 - l), (x - 1, -18, 33 - l - 6)]
        o.append(ruban(P, [2.9, 3.1, 3.1, 3.1, 2.6], "nacre", (c * .8, c * 1.25, c, c * 1.3, c * .8), .10, .08, 60, 9, .6, i, (.02, .02), .14, ax=(1, 0, .1), freq=9, rib=0, vrille=70 * (-1) ** i))
        o.append(tu([(x, -10, 33.6), (x, -12, 34.2), (x, -14, 33.4)], 1.0, 8, "laiton"))
    l, f = lanterne_(9, 4.0, "laiton", "clair_", "lampe", 6)
    l = l[:-1]                                              # une petite lanterne, sans vitre
    o += pose(l + f, (0, -17, 22))
    o.append(tu([(0, -12, 33), (0, -15, 33.5), (0, -17, 31)], .7, 8, "laiton"))
    TR = (((0, 0, -1), (0, 0, 0), 1.0), ((0, 0, 0), (0, 0, 16), .95))
    tr(o, *TR)
    vue(50, 32, 11)
    c = pt((0, -17, 22), *TR)
    point(tuple(place_pts(np.array([(0., -24, 20)]), *TR)[0]), (1, .66, .30), 16, 3)

    def ap(T):
        halo(T, c, .30, (1.7, .95, .32), .55, 1.5)
        etoile(T, c, .16, (2.7, 2.2, 1.3), .8, 0, .08)
        poussiere(T, 18, (2.0, 1.4, .7), 5)
    signe_("d_lin", o, "scene", 406, (0, .1), c=(.42, .28, .17), av=au_sol(-.96, .9, .06, .8), ap=ap, expo=1.35, omb=None)


@cle("d_noir")
def d_noir():
    """Deux paires d'yeux dans une nuit totale."""
    base()
    etoffe_("noir_", (.020, .024, .045), .75, clair=(.26, .34, .62), sombre=(.001, .001, .004))
    mk("trou", (.002, .002, .006), .95)
    A = []
    for x, y, z, s, rz, sd in ((-19, 14, 14, 1.35, 16, 3), (22, -8, -22, 1.20, -18, 8)):
        p, d = encapuche("noir_", "trou", seed=sd, bas=40, plis_=9)
        T_ = (((0, 0, -154 * s), (0, 0, 0), s), ((0, 0, 0), (0, 0, rz), 1.0), ((x, y, z), (0, 0, 0), 1.0))
        tr(p, *T_)
        A += p
        A.append(T_)
    TT = [q for q in A if isinstance(q, tuple)]
    o = [q for q in A if not isinstance(q, tuple)]
    vue(48, 32, 3)
    E_ = []
    for T_, coul, w in ((TT[0], (1.0, .56, .08), .150), (TT[1], (.10, .80, 1.0), .138)):
        for s in (-1, 1):
            E_.append((pt((s * 5.9, -9.5, 154.5), *T_), coul, w, s))

    def oeil(T, p, coul, w, s):
        """Amande penchee, iris, fente, reflet."""
        a = -s * .30
        x, y = X - p[0], Y - p[1]
        x, y = x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a)
        u = np.clip(np.abs(x) / w, 0, 1.4)
        haut, bas = .36 * w * np.clip(1 - u ** 1.7, 0, 1), .40 * w * np.clip(1 - u ** 1.9, 0, 1)
        d = np.where(y > 0, haut - y, bas + y)
        m = sstep(-.002, .010, d) * (u < 1)
        c = np.asarray(coul)
        r = np.hypot(x, y * .9) / (w * .52)
        fi = .7 + .45 * np.sin(np.arctan2(y, x) * 23 + 3 * bruit(X * 20, Y * 20, 2, 5))
        col = (c * 2.1) * (np.clip(1.35 - r, .16, 1.2) * fi)[..., None] + np.array((1.0, .95, .80)) * (.9 * np.exp(-(r / .42) ** 2))[..., None] * c * 1.6
        T.ajoute(flou(m, 26) * 1.0, tuple(c * 1.3))
        T.ajoute(flou(m, 9) * .55, tuple(c * 1.5))
        T.couvre(col, m)
        f = np.abs(x) / (w * .085 * np.sqrt(np.clip(1 - (y / (w * .40)) ** 2, .02, 1)))
        T.couvre(np.array((.010, .006, .010)), sstep(1.2, .8, f) * m)
        halo(T, p + np.array((-w * .22, w * .13)), w * .10, (3.0, 3.0, 3.0), 1.2, 1.8)

    def ap(T):
        for i, (r, y0) in enumerate(((.5, -.55), (.45, .05))):
            poudre_(T, .8 * np.exp(-((Y - y0) / .16) ** 2) * (.6 + .4 * np.sin(X * 3 + i * 2)), (.030, .045, .10), 5 + i, 2.0, .7)
        for p, coul, w, s in E_:
            oeil(T, p, coul, w, s)
        g = rg(4)
        for i in range(26):
            halo(T, g.uniform(-1, 1, 2), g.uniform(.004, .010), (1.0, 1.3, 2.2), g.uniform(.3, .9), 1.8)
    signe_("d_noir", o, "scene", 407, (0, .1), c=(.07, .11, .27), ap=ap, expo=1.05, omb=None, k=.8, lum=dict(cle=(.5, .65, 1), kc=1.0, g=(.4, .6, 1), kg=12, d=(.4, .6, 1), kd=12, amb=(.03, .04, .08)), lg=(.35, .60, 1.4), ld=(.35, .60, 1.4))


@cle("d_lien")
def d_lien():
    """Deux poignets lies par une corde lumineuse."""
    base()
    cuir("gant", (.250, .110, .050), lo=.38, hi=1.9, bump=.6, bump_scale=.7)
    mk("fil", (.80, .62, .36), .5)
    ferre("noir_g", (.050, .055, .075), .36, clair=(.62, .70, .90), ao=5)
    ferre("plaque_", (.250, .270, .330), .24, clair=(1, 1, 1), ao=5)
    dore("or_", (.90, .56, .17), .20)
    matiere("cordel", (.10, .55, .95), .35, lo=.7, hi=1.4, clair=(.80, 1, 1), sombre=(.01, .10, .34), ao=3, emis=.28)
    etoffe_("m1", (.420, .070, .045), .8, clair=(1, .5, .35))
    o = []
    PT_ = (((30, 66, 44), (34, 70, 46), (38, 72, 46), (42, 72, 46)), [(9, -3, -7), (17.5, -9, -1), (19, -17, 6), (13, -23, 11)])
    a, Ha = main_(PT_[0], PT_[1], .5, "gant", "cuir", poignet=-60)
    a += manchette("m1", -44, -84, 12.5, 18, 6, 1.6, "or_", 3, .82, 1.0)
    b, Hb = main_(PT_[0], PT_[1], .5, "noir_g", "fer", "plaque_", poignet=-60)
    b.append(lathe([(11.5, -40), (13.4, -41), (13.6, -45), (15.5, -62), (19, -84)], 60, M["plaque_"], cap=False))
    b += [place(rond(13.8, 1.3, "or_", (0, 0, 0), (0, 0, 0)), (0, 0, -42.5)), place(rond(17.4, 1.0, "or_", (0, 0, 0), (0, 0, 0)), (0, 0, -74))]
    for q in b:                                             # la main gauche : l'image de l'autre
        V = getV(q)
        setV(q, V * (-1, 1, 1))
        q.data.flip_normals()
    TA = (((0, 0, 30), (0, 0, 0), 1.0), ((0, 0, 0), (0, 0, -14), 1.0), ((0, 0, 0), (0, -22, 0), 1.0), ((-10, 0, -10), (0, 0, 0), 1.0))
    TB = (((0, 0, 30), (0, 0, 0), 1.0), ((0, 0, 0), (0, 0, 14), 1.0), ((0, 0, 0), (0, 22, 0), 1.0), ((10, 2, -10), (0, 0, 0), 1.0))
    tr(a, *TA)
    tr(b, *TB)
    o = a + b
    v = Vol((-46, -26, -40), (46, 28, 26), .8)              # volume des deux avant-bras, pour y plaquer la corde
    for T_, s in ((TA, 1), (TB, -1)):
        P = place_pts(np.array([(0., 0, 0), (0, 0, -30), (0, 0, -60)]), *T_)
        v.add(limb([tuple(p) for p in P], [11.5, 11.5, 14], 14), 6)
    CO = []
    for k, (z, inc) in enumerate(((-15, 5), (-10.5, -4), (-3, 5), (-1.5, -5), (3, 3))):
        q = np.linspace(0, 2 * PI, 90)
        P = np.array([v.onto(v.D, [(0, 1, z + inc * math.cos(t) * 1.0)], (math.cos(t), math.sin(t), 0), 1.4, 70)[0] for t in q])
        o += corde(P[:-1:2], 2.0, "cordel", 3, 7)
        CO.append(P)
    c0 = v.onto(v.D, [(0, 0, -6)], (0, -1, 0), 3, 60)[0]
    t = np.linspace(0, 2 * PI, 70)                          # le noeud, au milieu
    o += corde(np.c_[c0[0] + (np.sin(t) + 2 * np.sin(2 * t)) * 3.0, c0[1] - 2.5 - np.sin(3 * t) * 2.0, c0[2] + (np.cos(t) - 2 * np.cos(2 * t)) * 3.0][:-1:3], 1.8, "cordel", 3, 7)
    for s in (1, -1):
        o += corde([c0 + (s * 4, -4, -3), c0 + (s * 10, -8, -10), c0 + (s * 7, -7, -20), c0 + (s * 14, -6, -28)], 1.8, "cordel", 3, 6)
    TR = (((0, 0, -2), (0, 0, 0), .92),)
    tr(o, *TR)
    vue(50, 32, 3)
    c = pt(tuple(c0 + (0, -4, 0)), *TR)
    point(tuple(place_pts(np.array([c0 + (0, -22, 0)]), *TR)[0]), (.30, .80, 1), 3, 5)

    def av(T):
        halo(T, c, .75, (.16, .70, 1.5), .75, 1.6)
        rayons(T, c, (.5, 1.2, 1.9), .5, 5, 6, 1.0)

    def ap(T):
        for P in CO:
            filet_(T, [pt(tuple(p), *TR) for p in P[48:88:4]], [.05, .05], (.20, .85, 1.8), .10, 1.5)
        halo(T, c, .26, (.4, 1.3, 2.2), .35, 1.5)
        etoile(T, c, .20, (1.8, 2.5, 3.0), .85, 0, .07)
        etincelles(T, 20, c, .8, (.4, .85, 1), 5, None, .5, .005, .03, 1.9, .2)
    signe_("d_lien", o, "scene", 408, tuple(c), c=(.10, .26, .46), av=av, ap=ap, expo=1.65, omb=(-60, .25))


@cle("d_sang")
def d_sang():
    """Un eclair frappe un sol de pierre."""
    base()
    pierre_("roc", (.075, .052, .062), patine=(.050, .030, .040), seuil=.4)
    lave("vive", (.060, .012, .016), (1.0, .10, .10), .040, .10, 8.0)
    o = sol(12, "roc", (13, 30, 50, 74, 104), (5, 9, 13, 18, 24), 16, 24, 9)
    pose(o, (0, 4, -36))
    o += cailloux(26, (0, 0, -20), 50, 3.6, 7, "roc", ouv=165, d0=90)
    o.append(place(lathe([(.01, 0), (90, 0)], 60, M["vive"]), (0, 4, -42)))
    vue(52, 34, 19)
    c = proj((0, 0, -32))[0]
    point((0, -8, -14), (1, .10, .12), 20, 7)
    point((0, 6, 26), (1, .12, .15), 11, 16)

    def av(T):
        poudre_(T, 1.2 * sstep(.35, .95, Y), (.17, .060, .085), 5, 1.5, .95)
        halo(T, (.10, .95), .62, (1.5, .16, .20), .60, 1.5, .6)
        halo(T, c, .9, (1.4, .10, .12), .45, 1.6, .7)

    def ap(T):
        coul = (1.0, .16, .20)
        foudre(T, (.12, 1.08), tuple(c), coul, .032, 7, 7, .15, 1.05, (1.0, .84, .80))
        foudre(T, (-.42, 1.06), tuple(c + (-.03, .03)), coul, .013, 15, 3, .20, .85)
        foudre(T, (.66, 1.06), tuple(c + (.04, .03)), coul, .011, 23, 3, .20, .8)
        g = rg(5)
        for i in range(8):                                  # il court dans les fentes
            a = i * PI / 4 + g.uniform(-.25, .25)
            foudre(T, tuple(c), tuple(c + np.array((math.cos(a), math.sin(a) * .42)) * g.uniform(.45, .85)), coul, .008, 40 + i, 1, .20, .75)
        halo(T, c, .36, (1.8, .16, .18), .45, 1.4, .6)
        halo(T, c, .10, (2.9, 2.0, 1.8), .85, 1.5)
        etoile(T, c, .42, (2.8, 1.6, 1.5), .9, 0, .055)
        etincelles(T, 54, c, 1.1, (1.0, .22, .20), 5, 90, 1.0, .0065, .06, 2.4, .1)
    signe_("d_sang", o, "scene", 409, (.05, .6), c=(.36, .070, .095), av=av, ap=ap, expo=1.35, omb=None, lg=(1.6, .22, .26), ld=(1.6, .22, .26))


# ================================================================== Affiche
AW, AH = 800, 1024
RF_ = 36.5                                                  # rayon du cercle de feu
CAM_P, CAM_C, CAM_F = (0., -112., 47.), (0., 0., 7.5), 44.0


def _cam():
    """Camera de l'affiche : position et axes."""
    p, c = np.array(CAM_P), np.array(CAM_C)
    f = (c - p) / np.linalg.norm(c - p)
    r = np.cross(f, (0, 0, 1))
    r /= np.linalg.norm(r)
    return p, r, np.cross(r, f), f


def ecran_(P):
    """Points du monde -> (x, y depuis le haut, pixels par unite)."""
    p, r, u, f = _cam()
    d = np.atleast_2d(np.asarray(P, float)) - p
    z = d @ f
    k = AH / 2 / math.tan(math.radians(CAM_F / 2)) / z
    return np.stack([AW / 2 + d @ r * k, AH / 2 - d @ u * k, k], 1)


@cle("affiche")
def affiche(spp=96):
    """La lice ronde, ses gradins noirs, ses dalles ; puis on peint le feu, les deux duos et les huit fils."""
    base()
    nacre("dalle_", 1.0, .72)
    pierre_("mur", (.105, .095, .125), patine=(.040, .036, .055), seuil=.4)
    pierre_("mur2", (.075, .070, .098), patine=(.030, .028, .044), seuil=.4)
    etoffe_("foule1", (.050, .042, .085), .8, clair=(.42, .36, .70))
    etoffe_("foule2", (.095, .040, .050), .8, clair=(.70, .36, .36))
    etoffe_("foule3", (.036, .060, .090), .8, clair=(.32, .50, .72))
    etoffe_("ban1", (.300, .040, .050), .8, clair=(.9, .4, .35))
    etoffe_("ban2", (.045, .080, .260), .8, clair=(.4, .55, 1))
    dore("or_", (.80, .46, .14), .28)
    lumi("lampe", (1.0, .60, .20), 7.0)
    g = rg(21)

    def motif(r, a):                                        # l'etoile a huit branches des huit fils, incrustee dans les dalles
        q = (np.abs(r - RF_) < 1.0) | (np.abs(r - RF_ + 3.0) < .35) | (np.abs(r - 9) < .45)
        for k in range(4):
            q |= (np.abs(np.sin(a - k * PI / 4) * r) < .38) & (r < RF_ - 3) & (r > 9)
        q |= (r < 9) & (np.abs(np.sin(a * 4)) * r < 1.5 * (1 - r / 9))
        return q.astype(float), (.44, .23, .085)
    o = [arene_sol(62, 3, (.150, .122, .118), creux=.30, pas=7.2, n=320, m=1100, motif=motif)]
    TIER = []
    for k in range(7):
        R, zt = 62 + k * 7.6, 13 + k * 5.6
        n = 40 + 4 * k
        for i in range(n):
            a = (i + .5 * (k % 2)) * 2 * PI / n
            x, y = math.cos(a) * (R + 3.8), math.sin(a) * (R + 3.8)
            if y < -30:
                continue
            b = block(2 * PI * R / n * .975, 7.7, zt if k == 0 else 11, 200 + k * 60 + i, M["mur" if k % 2 == 0 else "mur2"], 6, .5)
            o.append(place(b, (x, y, 0 if k == 0 else zt - 11), (0, 0, math.degrees(a) + 90)))
        TIER.append((R + 3.2, zt))
    PO = []
    for t in range(3):                                      # la foule, assise dans le noir
        q = lathe([(.01, 6.0), (.8, 5.8), (1.15, 5.0), (.95, 4.2), (1.9, 3.3), (2.2, 1.5), (2.5, 0)], 9, M["foule%d" % (t + 1)])
        L = []
        for k, (R, z) in enumerate(TIER[1:], 1):
            for i in range(int(2 * PI * R / 5.2)):
                if g.random() < .34:
                    continue
                a = (i + g.uniform(-.25, .25)) * 5.2 / R
                x, y = math.cos(a) * R, math.sin(a) * R
                if y < -15 or i % 3 != t:
                    continue
                L.append(((x, y, z), (g.normal() * 6, g.normal() * 6, 0), g.uniform(.85, 1.15)))
        o.append(copies(q, L, "foule%d" % (t + 1)))
    for i in range(16):                                     # piliers du faite, lanternes, bannieres
        a = (i + .5) * PI / 8
        x, y = math.cos(a) * 113, math.sin(a) * 113
        if y < -25:
            continue
        z = 13 + 6 * 5.6 - 2
        o.append(place(block(7, 7, 24, 900 + i, M["mur2"], 7, .5), (x, y, z), (0, 0, math.degrees(a))))
        o.append(place(block(9.5, 9.5, 3.4, 930 + i, M["mur"], 7, .4), (x, y, z + 23), (0, 0, math.degrees(a))))
        PO.append((x, y, z + 28))
        o.append(place(H.blob((0, 0, 0), 1.7, "lampe", sub=2), (x * .955, y * .955, z + 17)))
    for i, a in enumerate(np.radians(np.arange(11.25, 180, 22.5))):       # bannieres sur le mur de la lice
        c, s = math.cos(a), math.sin(a)
        e = np.array((-s, c, 0.))
        P = [np.array((c * 61.4, s * 61.4, z)) for z in (12.6, 9, 5.4, 2.0)]
        o.append(ruban([tuple(p + e * .3 * math.sin(j * 2 + i)) for j, p in enumerate(P)], [2.6, 2.6, 2.5, 1.4], "ban%d" % (1 + i % 2), None, .1, .3, 30, 13, .3, i, ax=tuple(e)))
        o.append(tu([tuple(P[0] - e * 3.4), tuple(P[0] + e * 3.4)], .35, 8, "or_"))
    vue(60, 48)
    from mathutils import Matrix
    p, r, u, f = _cam()
    ca = bpy.context.scene.camera
    ca.matrix_world = Matrix([(r[i], u[i], -f[i], p[i]) for i in range(3)] + [(0, 0, 0, 1)])
    ca.data.sensor_fit = "VERTICAL"
    ca.data.angle, ca.data.clip_end = math.radians(CAM_F), 1e4
    bpy.context.view_layer.update()
    lumiere((.50, .60, 1.0), .95, (.45, .35, .95), 2.2, (.35, .50, 1.0), 2.2, (.030, .032, .062), dc=(-.55, .35, .80))
    for i in range(18):                                     # le cercle eclaire l'arene et les premiers rangs
        a = i * PI / 9
        point((math.cos(a) * RF_, math.sin(a) * RF_, 6), (1, .42, .11), 7.5, 4)
    A, a_, Z = TE._photo_affiche(AW, AH, spp)
    np.savez_compressed(os.path.join(os.environ.get("TEMP", "."), "affiche_lice.npz"), A=A, a=a_, Z=Z, PO=np.array(PO))
    peins_affiche()


@cle("affiche_peinte")
def peins_affiche():
    """La peinture seule, a partir de la derniere photo de la lice."""
    q = np.load(os.path.join(os.environ.get("TEMP", "."), "affiche_lice.npz"))
    A, a_, Z = q["A"][::-1], q["a"][::-1], q["Z"][::-1]     # ligne 0 en haut
    y, x = np.mgrid[0:AH, 0:AW].astype(np.float32)
    g = rg(9)
    N1, N2 = bruit(x / 420, y / 170, 5, 3), bruit(x / 120, y / 60, 4, 9)
    # --- ciel : un trait de nuit violette au-dessus des gradins
    t = np.clip(1 - y / 330, 0, 1)
    S_ = melange((.17, .080, .27), (.018, .016, .070), sstep(.15, 1, t))
    nu = sstep(-.10, .45, N1 + .4 * N2)
    S_ = S_ * (1 - .45 * nu)[..., None] + np.array((.26, .14, .42)) * (nu * .30 * np.exp(-((x - 180) / 260) ** 2))[..., None]
    for i in range(110):
        px, py, r = g.uniform(0, AW), g.uniform(0, 260), g.uniform(.5, 1.4)
        s_ = np.s_[max(0, int(py) - 6):int(py) + 7, max(0, int(px) - 6):int(px) + 7]
        S_[s_] += (np.exp(-((x[s_] - px) ** 2 + (y[s_] - py) ** 2) / r ** 2) * g.uniform(.2, .9))[..., None] * np.array((1.0, .95, 1.3))
    # --- la lice, sa brume, les gradins noirs
    C = A * 1.0
    br = sstep(120, 260, Z) * .45 * (1 + .7 * N1)
    C = melange(C, np.array((.050, .040, .110)), np.clip(br, 0, .8))
    C = S_ * (1 - a_)[..., None] + C * a_[..., None]
    lu = C.max(-1)                                          # grains blancs du rendu, au creux des joints du sol
    C = np.where((y > 420)[..., None], C * np.minimum(1, (flou(np.minimum(lu, .16), 14) * 1.35 + .008) / np.maximum(lu, 1e-4))[..., None], C)
    for i in range(26):                                     # quelques lanternes dans les gradins
        k = int(g.integers(1, 7))
        an = g.uniform(.12, PI - .12)
        px, py, e = ecran_([(math.cos(an) * (62 + k * 7.6 + 1), math.sin(an) * (62 + k * 7.6 + 1), 13 + k * 5.6 + 3.0)])[0]
        d = np.hypot(x - px, y - py)
        C = C + np.array((1.5, .62, .16)) * (np.exp(-(d / 2.4) ** 2) * 1.3 + np.exp(-(d / 17) ** 1.4) * .13)[..., None] * g.uniform(.5, 1)
    PT_ = lambda an, z=0.0, R=RF_: ecran_([(math.cos(an) * R, math.sin(an) * R, z)])[0]
    # lueur au pied des flammes
    m = np.zeros((AH, AW), np.float32)
    for an in np.linspace(0, 2 * PI, 260):
        px, py, k = PT_(an)
        w = k * 1.3
        i0, i1, j0, j1 = int(max(0, py - 3 * w)), int(min(AH, py + 3 * w + 1)), int(max(0, px - 4 * w)), int(min(AW, px + 4 * w + 1))
        if i1 > i0 and j1 > j0:
            s_ = np.s_[i0:i1, j0:j1]
            m[s_] = np.maximum(m[s_], np.exp(-((x[s_] - px) / (w * 1.4)) ** 2 - ((y[s_] - py) / (w * .7)) ** 2))
    C = C + flou(m, 16)[..., None] * np.array((1.1, .34, .05)) * .55 + flou(m, 4)[..., None] * np.array((1.8, .65, .10)) * .8

    def flammes(C, a0, a1, n, haut, seed):
        """Un arc du cercle : langues de feu peintes a l'echelle 1, tuile par tuile."""
        r = rg(seed)
        L = []
        for couche, (m_, hh, w0, w1) in enumerate(((n, .55, 1.5, 2.6), (int(n * 1.5), 1.0, .55, 1.25))):          # un lit bas et large, puis des langues fines
            for i in range(m_):
                an = a0 + (a1 - a0) * (i + r.uniform(-.7, .7)) / (m_ - 1)
                px, py, k = PT_(an, 0, RF_ + r.normal() * .6)
                on = .62 + .38 * math.sin(an * 9 + seed) * math.sin(an * 4.3 + 1)                    # le feu respire : des creux et des cretes
                L.append((px, py, k, haut * hh * on * r.uniform(.45, 1.15) * (1.5 if r.random() < .10 else 1), r.uniform(-.45, .45), r.uniform(w0, w1)))
        yc = float(np.mean([l[1] for l in L])) - 40
        for cx in (200, 600):
            T = Toile()
            U = []
            for px, py, k, h, v, w in L:
                if (px < 400) != (cx == 200) or not -80 < px < AW + 80:
                    continue
                p = np.array(((px - cx) / 256, (yc - py) / 256))
                l, w = h * k / 256, w * k / 256
                U.append(([p + (0, -.012), p + (v * l * .6, l * .35), p + (-v * l * .45, l * .70), p + (v * l * .8, l)], [w * .85, w, w * .50, .002]))
            I = feu(T, U, FEU, seed + cx, .060, 1.0, 4.2, .62, 0)
            F, cv = flou(T.C[::-1], .8), flou(sstep(.05, .55, I)[::-1], 1)
            i0, j0 = int(round(yc)) - 256, cx - 256
            a, b, c, d = max(0, -i0), min(512, AH - i0), max(0, -j0), min(512, AW - j0)
            s_ = np.s_[i0 + a:i0 + b, j0 + c:j0 + d]
            C[s_] = C[s_] * (1 - .72 * cv[a:b, c:d, None]) + F[a:b, c:d] * .92
        return C
    C = flammes(C, -.03, PI + .03, 70, 11.0, 4)
    # --- les combattants : photos de mes champions, detourees
    ST = os.path.join(OUT, "studio")

    def champion(nom, miroir):
        im = bpy.data.images.load(os.path.join(ST, nom + ".png"), check_existing=False)
        im.colorspace_settings.name = "Non-Color"
        B = np.array(im.pixels[:], np.float32).reshape(im.size[1], im.size[0], 4)[::-1].copy()
        bpy.data.images.remove(im)
        B[..., :3] = np.clip(B[..., :3], 0, 1) ** 2.2 * B[..., 3:]
        return B[:, ::-1] if miroir else B

    def pose_(C, B, pieds, tete, sol_, haut, chaud, gain, inc=0.0):
        """pieds, tete : reperes sur la photo (part de sa largeur) ; sol_ : ou il pose les pieds ; haut : sa taille en pixels."""
        n = B.shape[0]
        e = haut / ((pieds[1] - tete) * n)
        F = max(1, int(round(1 / e / 2)))
        k = n // F
        D = B[:k * F, :k * F].reshape(k, F, k, F, 4).mean((1, 3))
        u = (x - sol_[0]) / (e * F) + pieds[0] * n / F
        v = (y - sol_[1]) / (e * F) + pieds[1] * n / F
        u = u + (v - pieds[1] * n / F) * inc
        u0, v0 = np.clip(u, 0, k - 1.001), np.clip(v, 0, k - 1.001)
        i, j = v0.astype(int), u0.astype(int)
        fi, fj = (v0 - i)[..., None], (u0 - j)[..., None]
        E = (D[i, j] * (1 - fj) + D[i, j + 1] * fj) * (1 - fi) + (D[i + 1, j] * (1 - fj) + D[i + 1, j + 1] * fj) * fi
        E = E * ((u >= 0) & (u < k - 1) & (v >= 0) & (v < k - 1))[..., None]
        a = np.clip(E[..., 3], 0, 1)
        P_ = E[..., :3] / np.maximum(a, 1e-3)[..., None]
        P_ = P_ * gain + .012 * gain                        # les noirs s'ouvrent un peu
        h = np.clip((sol_[1] - y) / haut, 0, 1)
        P_ = P_ * (np.array((1.18, .95, .80)) * (1 - h)[..., None] + np.array((.98, .97, 1.08)) * h[..., None])
        fl = flou(a, 5)
        bo = np.clip(a - fl, 0, 1) * 2                      # lisere : feu en bas et sur les cotes, nuit bleue en haut
        gx = np.clip(np.abs(np.gradient(fl, axis=1)) * 14, 0, 1)
        P_ = P_ + np.array((1.7, .58, .12)) * (bo * (gx * .8 + .35) * (1.1 - .7 * h) * chaud)[..., None] + np.array((.34, .46, 1.0)) * (bo * h ** 2 * .22)[..., None]
        s = np.exp(-((x - sol_[0]) / (haut * .30)) ** 2 - ((y - sol_[1] + haut * .012) / (haut * .050)) ** 2)
        C = C * (1 - .82 * np.clip(s * 1.3, 0, 1) * (1 - a))[..., None]
        so = np.clip(flou(a, 9) * 1.2, 0, 1) * (1 - a)      # il se detache de ce qui est derriere
        C = C * (1 - .55 * so)[..., None]
        return C * (1 - a)[..., None] + P_ * a[..., None]

    def duo(C, p, noms, T_, ec, chaud, gain):
        q = ecran_([p])[0]
        H_ = T_ * q[2]
        for (nom, mi, pieds, tete, k), s, dy in zip(noms, (-1, 1), (-.012, .012)):
            C = pose_(C, champion(nom, mi), pieds, tete, (q[0] + s * ec * H_, q[1] + dy * H_), H_ * k, chaud, gain)
        return C
    C = duo(C, (14.5, 15.0, 0), (("carte55", False, (.515, .835), .295, .84), ("carte27", True, (1 - .575, .945), .228, 1.0)), 28.5, .20, .42, 1.15)
    C = duo(C, (-9.5, -13.5, 0), (("carte15", False, (.505, .925), .278, 1.0), ("carte13", True, (1 - .52, .902), .258, .98)), 30.5, .20, .40, 1.30)
    C = flammes(C, PI - .03, 2 * PI + .03, 64, 9.0, 14)
    # --- les huit fils, tendus du noeud jusqu'aux piliers, et la toile qui les relie
    K = np.array((400., 172., 7.0))                         # le noeud, puis les huit attaches : (x, y, grosseur)
    BR = [np.array(p, float) for p in ((-30, 318, 16), (-30, 176, 11), (96, -20, 7.5), (318, -20, 6), (482, -20, 6), (704, -20, 7.5), (830, 176, 11), (830, 318, 16))]
    OR_, VI_, GL_, RO_ = (1.7, .95, .28), (.85, .50, 1.8), (.38, 1.0, 1.75), (1.7, .42, .55)
    TE_ = (OR_, GL_, VI_, RO_, OR_, GL_, VI_, OR_)
    fil, coeur = np.zeros((AH, AW, 3), np.float32), np.zeros((AH, AW), np.float32)

    def trace(Q, c, w, k):
        """Un fil de lumiere : coeur clair, gaine coloree. Q : (x, y, grosseur)."""
        d = np.full((AH, AW), 1e9, np.float32)
        for a, b in zip(Q, Q[1:]):
            i0, i1 = int(max(0, min(a[1], b[1]) - 40)), int(min(AH, max(a[1], b[1]) + 41))
            j0, j1 = int(max(0, min(a[0], b[0]) - 40)), int(min(AW, max(a[0], b[0]) + 41))
            if i1 <= i0 or j1 <= j0:
                continue
            s_ = np.s_[i0:i1, j0:j1]
            v = b[:2] - a[:2]
            h = np.clip(((x[s_] - a[0]) * v[0] + (y[s_] - a[1]) * v[1]) / (v @ v + 1e-6), 0, 1)
            e = (np.hypot(x[s_] - a[0] - h * v[0], y[s_] - a[1] - h * v[1])) / (w * (a[2] + (b[2] - a[2]) * h) + .45)
            d[s_] = np.minimum(d[s_], e)
        nonlocal fil, coeur
        fil = fil + np.asarray(c, np.float32) * (np.exp(-(d / 1.9) ** 1.3) * .75 * k)[..., None]
        coeur = np.maximum(coeur, np.exp(-(d / .85) ** 2) * k)

    def fil_(a, b, creux, n=26):
        q = np.linspace(0, 1, n)[:, None]
        P = a + (b - a) * q
        P[:, 1] += creux * np.sin(q[:, 0] * PI)
        return P
    RA = [fil_(K, e, 5 + .055 * np.linalg.norm((e - K)[:2])) for e in BR]
    for P, c in zip(RA, TE_):
        trace(P, c, .115, 1.0)
        for j in range(3):                                  # perles de lumiere le long du fil
            q = P[int(g.uniform(.25, .9) * (len(P) - 1))]
            fil += np.asarray(c, np.float32) * (np.exp(-(np.hypot(x - q[0], y - q[1]) / (1.6 + .28 * q[2])) ** 1.6) * .9)[..., None]
    for f, k in ((.20, .55), (.36, .42), (.56, .30)):       # la toile qui les relie, d'un fil a l'autre
        for A_, B_ in zip(RA, RA[1:]):
            m = lambda P: np.array([np.interp(f * 25, np.arange(26), P[:, c]) for c in range(3)])
            a, e = m(A_), m(B_)
            Q = a + (e - a) * np.linspace(0, 1, 12)[:, None]
            Q[:, :2] += (K[:2] - Q[:, :2]) * (.13 * np.sin(np.linspace(0, PI, 12)))[:, None]
            trace(Q, (.95, .78, 1.15), .050, k)
    C = C + fil + flou(fil, 7) * .8 + coeur[..., None] * np.array((1.9, 1.75, 1.6)) * .8
    k_ = K                                                  # le noeud
    d = np.hypot(x - k_[0], y - k_[1])
    C = C + np.array((1.6, 1.25, .9))[None, None] * (np.exp(-(d / 34) ** 1.3) * .34 + np.exp(-(d / 7.5) ** 1.6) * 1.9)[..., None]
    for an, l, w in ((0, 70, 1.4), (90, 95, 1.4), (45, 32, 1.1), (135, 32, 1.1)):
        q = math.radians(an)
        u, v = (x - k_[0]) * math.cos(q) + (y - k_[1]) * math.sin(q), -(x - k_[0]) * math.sin(q) + (y - k_[1]) * math.cos(q)
        C = C + np.array((1.7, 1.45, 1.15)) * (np.exp(-np.abs(u) / l * 3.2) * np.exp(-(v / w) ** 2))[..., None]
    # --- debordement, valeurs, coups de pinceau
    ec = np.clip(C.max(-1) - 1.0, 0, 5)[..., None] * C / np.maximum(C.max(-1, keepdims=True), 1e-3)
    C = C + flou(ec, 5) * .30 + flou(ec, 26) * .16
    C = C / (1 + .40 * np.maximum(C, 0))
    C = np.clip(C * 1.32, 0, 1) ** (1 / 2.05)
    C = TE.pinceau_(C.astype(np.float32), 2, .62)
    E = np.zeros((AH, AW), np.float32)                      # braises
    for i in range(230):
        an, h = g.uniform(0, 2 * PI), g.random() ** 1.6
        px, py, k = PT_(an, 4 + 46 * h)
        px, r = px + g.normal() * 16 * h * 3, (.6 + 1.7 * g.random() ** 3) * (k / 8) ** .5
        i0, j0, w = int(py), int(px), int(r * 5 + 3)
        if not (0 <= i0 < AH and 0 <= j0 < AW):
            continue
        s_ = np.s_[max(0, i0 - w):i0 + w + 1, max(0, j0 - w):j0 + w + 1]
        E[s_] += np.exp(-(((x[s_] - px) + .4 * (y[s_] - py)) ** 2 + ((y[s_] - py) / 1.7) ** 2) / r ** 2) * g.uniform(.35, 1) * (1 - .6 * h)
    C = 1 - (1 - C) * (1 - np.clip((E + flou(E, 4) * 1.6)[..., None] * np.array((1.0, .55, .17)), 0, 1))
    m = C.mean(-1, keepdims=True)
    C = np.clip(m + (C - m) * 1.16, 0, 1)
    C = C + (C - flou(C, 1.3)) * .45
    C = C + (C - .42) * .16 * (1 - np.abs(2 * C - 1))
    vi = np.clip(np.abs(x / AW - .5) * 2, 0, 1) ** 2.8 * .40
    bas = sstep(.74, .98, y / AH) * .90                     # le bas s'eteint sous le texte
    ht = sstep(.10, 0, y / AH) * .15
    C = C * ((1 - vi) * (1 - ht))[..., None]
    C = C * (1 - bas)[..., None] + np.array((.030, .020, .050)) * bas[..., None]
    C = C + (.008 * bruit(x / 2, y / 2, 2, 9))[..., None]
    save_png("T_UI_Carte6", np.concatenate([np.clip(C, 0, 1), np.ones((AH, AW, 1))], 2)[::-1].astype(np.float32), folder=OUT)
    log("affiche", C.shape, "clarte %.2f" % C.mean())
