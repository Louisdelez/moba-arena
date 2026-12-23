"""Icones peintes de la Lice des Huit Fils : 100 images (T_UI_E_<cle>.png) et l'affiche du mode (T_UI_Carte6.png).

Meme chaine que icones_terres.py : sujet sculpte et rendu en 3D (Cycles, fond transparent), puis peint par-dessus en 2D (256 x 256, plein cadre, sans bord).
Lancer : pool.ps1 -Max 1 -Timeout 900 'icones_lice:lin0' ... ou 'icones_lice:epingles,bouton' ; 'icones_lice:affiche'
Planche (sans Blender) : python Art/icones_lice.py planche | lin0 | epingles,bouton
Ici : les broderies de lin et de soie. icones_lice2.py : la bibliotheque, l'astre, les reliques, les eclats, les decrets et l'affiche.
"""
import math
import os
import re
import sys

import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [ICI]
SORTIE = os.path.join(os.path.dirname(ICI), "Saved", "Art")
RANGS = ("lin", "soie", "astre", "relique", "forge", "decret")
_t = re.split(r"^## .*$", open(os.path.join(ICI, "EPREUVES_ICONES.md"), encoding="utf-8").read(), flags=re.M)[1:7]
CLES = {r: re.findall(r"^- `(\w+)`", b, re.M) for r, b in zip(RANGS, _t)}
MES_LOTS = {"%s%d" % (r, i): L[i * 8:i * 8 + 8] for r, L in CLES.items() for i in range(-(-len(L) // 8))}
MES_LOTS["essai"] = ["aiguille_vive", "chandelle", "coeur_de_geant", "lame_sainte"]


# ================================================================== Planche (numpy seul)
def planche(noms, sortie, cols=8, g=256):
    """Chaque icone en grand, puis a 66 et 40 pixels dessous, avec sa cle."""
    import zlib
    import struct
    src = open(os.path.join(ICI, "icones_terres.py"), encoding="utf-8").read()                      # lecteur et ecriture PNG, police : les memes que les Terres
    e = {"math": math, "np": np, "struct": struct, "zlib": zlib, "os": os}
    exec(src[src.index("GLYPHES = "):src.index("def planche(")], e)
    H_ = g + 92
    F = np.full((-(-len(noms) // cols) * H_ + 6, cols * (g + 6) + 6, 3), .045, np.float32)
    for k, n in enumerate(noms):
        f = os.path.join(SORTIE, "T_UI_E_%s.png" % n)
        A = e["lis_png"](f) if os.path.exists(f) else np.full((256, 256, 3), .12, np.float32)
        y, x = 6 + k // cols * H_, 6 + k % cols * (g + 6)
        F[y:y + g, x:x + g] = A if g == A.shape[0] else e["petit"](A, g)
        F[y + g + 4:y + g + 70, x + 10:x + 76] = e["petit"](A, 66)
        F[y + g + 16:y + g + 56, x + 92:x + 132] = e["petit"](A, 40)
        e["mot"](F, y + g + 74, x + 4, n)
    p = os.path.join(SORTIE, "preview", sortie + ".png")
    e["ecris_png"](p, F)
    print("planche", p, F.shape)


if __name__ == "__main__" and "--" not in sys.argv:
    for q in sys.argv[1:]:
        if q == "planche":
            planche([n for L in CLES.values() for n in L], "planche_icones_lice", 10, 200)
        elif q in MES_LOTS:
            planche(MES_LOTS[q], "lice_" + q, 4)
        else:
            planche(q.split(","), "lice_vue", 4)
    sys.exit()

from icones_lice2 import *                                                              # noqa: E402,F403
import icones_lice2 as L2                                                               # noqa: E402
from icones_lice2 import cle, cuir_, V3, rg                                             # noqa: E402


# ================================================================== Broderies de lin
@cle("aiguille_vive")
def aiguille_vive():
    """Une fine aiguille d'acier lancee, un fil cuivre derriere elle."""
    base()
    acier("acier", (.46, .50, .58), .16, lo=.5, hi=1.7)
    matiere("cuivre", (.62, .235, .080), .34, .85, lo=.45, hi=1.6, clair=(1, .66, .36), sombre=(.05, .012, .004), ao=3)
    e = aiguille(112, 3.9, "acier", 30, .5, 1.9)
    pose(e, (0, 0, -40))
    P = [(0, -4, -31), (0, 3, -34), (5, 6, -42), (9, 3, -54), (2, 0, -66), (-12, -3, -66), (-16, -6, -54), (-6, -8, -47), (6, -4, -56), (4, 0, -74), (-12, 3, -84), (-30, 0, -80), (-44, -4, -92), (-70, -4, -96)]
    o = e + corde(P, 1.75, "cuivre", 3, 5)
    TR = (((9, 0, 8), (0, 46, 0), .84),)
    tr(o, *TR)
    vue(52, 30)
    a, b = pt((0, 0, 72), *TR), pt((0, 0, -40), *TR)
    u = (a - b) / np.linalg.norm(a - b)
    n = np.array((-u[1], u[0]))

    def av(T):
        for s, k, w, r in ((.15, .45, .014, 1.0), (-.14, .40, .011, .7), (.26, .28, .010, .5), (-.25, .25, .008, .8), (-.36, .18, .010, .4), (.38, .18, .008, .6)):       # l'air fendu
            p = b + u * (.15 + r * .4) + n * s
            filet_(T, [p - u * 1.1, p, p + u * r * .8], [.002, w, .001], (.75, 1.0, 1.35), k, 1.2)

    def ap(T):
        etoile(T, a, .22, (1.8, 2.2, 2.7), .7, 0, .07)
        for s in (1, -1):
            filet_(T, [a + u * .02, a - u * .16 + n * s * .05, a - u * .42 + n * s * .075], [.003, .007, .001], (1.2, 1.6, 2.1), .35, 1.2)
    signe_("aiguille_vive", o, "lin", 1, (.12, .12), av=av, ap=ap, expo=1.25)


@cle("chandelle")
def chandelle():
    """Une chandelle a flamme bleue dans une main gantee."""
    base()
    cuir("gant", (.175, .095, .058), lo=.30, hi=2.2, bump=.7, bump_scale=.7)
    cuir("gant2", (.085, .050, .038), hi=2.3)
    mk("fil", (.62, .54, .40), .6)
    matiere("cire", (.72, .70, .62), .42, lo=.72, hi=1.25, clair=(.98, .97, .92), sombre=(.20, .20, .26), relief=.25, ao=4, emis=.05, vernis=.3)
    mk("meche", (.012, .010, .012), .9)
    m, H_ = main_(PRISE, [(9, -4, -7), (16.5, -10, -1), (15, -18.5, 5.5), (8, -23, 9.5)], .35, "gant", "cuir", larg=1.05)
    m += manchette("gant2", -18, -58, 11.0, 17.5, 5, 1.6, "fil", 2)
    pose(m, (0, 10, -8))                                    # la prise au centre
    pose(m, (0, 0, 0), (0, 90, 0))                          # l'avant-bras part vers la gauche, puis on le bascule
    pose(m, (0, 0, 0), (0, 0, 180))
    # cire : un fut qui a coule
    z, a = np.linspace(-36, 27, 120), np.linspace(0, 2 * PI, 96, endpoint=False)
    Z_, A_ = np.meshgrid(z, a, indexing="ij")
    R = 6.6 + .35 * np.sin(A_ * 3 + Z_ * .05)
    for k, (q, l, w, h) in enumerate(((-1.9, 24, .26, 1.9), (-1.2, 13, .22, 1.7), (-2.6, 34, .24, 2.1), (-.5, 20, .24, 1.8), (.6, 12, .3, 1.6), (2.2, 22, .3, 1.8))):
        d = (A_ - q + PI) % (2 * PI) - PI
        b = 27 - l
        R = R + h * np.exp(-(d / w) ** 2) * sstep(b - 1.5, b + 1.5, Z_) * (1 + .8 * np.exp(-((Z_ - b - 2) / 2.6) ** 2)) * .8
    top = 27 + 1.6 * np.sin(a * 2 + 1) + 1.0 * np.sin(a * 5)
    Zt = np.where(Z_ > 20, 20 + (Z_ - 20) * (top[None] - 20) / 7, Z_)
    V = np.stack([np.cos(A_) * R, np.sin(A_) * R, Zt], -1).reshape(-1, 3)
    nz, na = len(z), len(a)
    c = mesh("cire", V, [(i * na + j, i * na + (j + 1) % na, i * na + na + (j + 1) % na, i * na + na + j) for i in range(nz - 1) for j in range(na)], M["cire"])
    apply_mod(c, "SOLIDIFY", thickness=1.4, offset=-1)
    o = m + [c, place(lathe([(.01, 0), (5.8, 0)], 40, M["cire"]), (0, 0, 23)), tu([(0, 0, 21), (.4, 0, 28), (1.6, -.4, 33)], [.9, .8, .6], 8, "meche", 14)]
    TR = (((0, 0, -13), (0, 0, 0), 1.0), ((0, 0, 0), (0, 16, 0), 1.12), ((3, 0, 1), (0, 0, 0), 1))
    tr(o, *TR)
    vue(52, 30, 5)
    f = pt((1.5, 0, 31), *TR)
    pl = place_pts(np.array([(1., -8, 44)]), *TR)[0]
    point(tuple(pl), (.30, .60, 1), 34, 5)
    BLEU = [(0, (.002, .02, .10)), (.25, (.01, .10, .55)), (.5, (.05, .42, 1.6)), (.75, (.45, 1.15, 2.3)), (1, (1.7, 2.3, 2.9))]

    def av(T):
        halo(T, f + (.02, .22), .62, (.12, .42, 1.3), .9, 1.6)
        rayons(T, f + (.02, .22), (.4, .9, 1.9), .45, 4, 6, .9)

    def flamme(T):
        d = np.array((.10, 1.0))
        feu(T, [([f + (-.005, -.02), f + (-.02, .10), f + (.045, .27), f + (.02, .56)], [.050, .125, .080, .004]), ([f + (.03, .02), f + (.09, .16), f + (.12, .36)], [.05, .055, .003]), ([f + (-.03, .02), f + (-.10, .15), f + (-.085, .32)], [.05, .05, .003])], BLEU, 4, .035, 1.0, 2.4, .30, .6)
        halo(T, f + (.0, .10), .06, (2.2, 2.6, 3.0), .9, 1.8, 1.8)
        etincelles(T, 14, f + (0, .30), .6, (.4, .75, 1), 5, 90, .5, .005, .03, 1.8)
        poussiere(T, 10, (.8, 1.3, 2.2), 6, (-.6, .8, .0, 1))
    signe_("chandelle", o, "lin", 4, tuple(f + (0, .15)), k=.75, av=av, ap=flamme, lum=dict(kc=3.3), expo=1.42)


@cle("fil_de_vie")
def fil_de_vie():
    """Un fil rouge enroule autour d'un coeur de laine sombre."""
    base()
    nacre("nacre", 1.0, .95)
    mk("dessous", (.030, .036, .052), .95, ao=8)
    matiere("rouge", (.62, .022, .030), .42, lo=.45, hi=1.7, clair=(1, .34, .28), sombre=(.09, .002, .006), ao=3, emis=.22)
    v, _ = coeur_v(41, 22)
    D = v.D + bruit_v(v, 13, 1.6, 3)
    o = [v.mesh(D, M["dessous"], 50000)]
    g = rg(2)
    V, N = getV(o[0]).astype(float), getN(o[0])
    i = np.where(N[:, 1] < .45)[0]
    i = i[g.integers(0, len(i), 5200)]
    L_ = []
    for k in i:                                             # la laine : boucles courtes
        u = np.cross(N[k], g.normal(size=3))
        u /= np.linalg.norm(u)
        l = g.uniform(3.0, 6.0)
        c = np.array((.115, .140, .200)) * g.uniform(.45, 1.35)
        L_.append(([V[k], V[k] + N[k] * 1.7 + u * l * .4, V[k] + N[k] * 1.2 + u * l, V[k] - N[k] * .2 + u * l * 1.3], .42, c * .6, c * 1.5))
    o.append(brins(L_, "nacre", 3, 7, .3, .2, 3))
    v.D = (D - 1.9).astype(np.float32)
    F = [(-13, 26), (8, 16), (-34, 9), (28, 2), (52, -4), (-62, -6), (0, -12), (17, 6), (-22, -18), (40, 14)]
    for q, (a, d) in enumerate(F):                          # tours de fil, serres
        a = math.radians(a)
        t = np.linspace(-58, 58, 90)
        x, z = t * math.cos(a) - d * math.sin(a), t * math.sin(a) + d * math.cos(a) + 1.5 * np.sin(t / 15 + q)
        P = np.c_[x, 0 * x, z]
        R = v.onto(v.D, P, (0, -1, 0), 0, 30)
        ok = np.abs(R[:, 1]) > 1e-4
        R = R[ok]
        if len(R) > 8:
            R = np.concatenate([[R[0] + (0, 14, 0)], R, [R[-1] + (0, 14, 0)]])
            o += corde(R[::3], 1.35, "rouge", 2, 6)
    o += corde([(6, -24, -10), (16, -30, -18), (29, -24, -28), (43, -16, -30), (47, -14, -42), (36, -14, -50), (25, -14, -44), (32, -14, -34), (52, -12, -44), (66, -10, -62)], 1.35, "rouge", 2, 6)
    TR = (((-2, 0, 4), (0, 9, 10), 1.0),)
    tr(o, *TR)
    vue(53, 32, 6)

    def av(T):
        halo(T, (0, 0), .62, (.75, .10, .10), .45, 1.8)

    def ap(T):
        c = pt((0, -22, 2), *TR)
        halo(T, c, .40, (1.0, .10, .07), .28, 1.6)
        etoile(T, pt((-13, -24, 14), *TR), .10, (2.6, 1.3, 1.1), .7, 10)
        poussiere(T, 14, (2.0, .5, .4), 4)
    signe_("fil_de_vie", o, "lin", 2, (0, .05), av=av, ap=ap, expo=1.45)


@cle("semelles")
def semelles():
    """Une botte usee a semelle claire qui rebondit."""
    base()
    cuir("vieux", (.165, .088, .050), lo=.28, hi=2.3, bump=.9)
    cuir("piece", (.095, .080, .080), hi=2.2)
    matiere("liege", (.80, .56, .30), .8, lo=.55, hi=1.35, ech=.22, grain=.7, relief=.8, ech_r=.8, clair=(1, .84, .58), sombre=(.20, .09, .03), ao=5)
    mk("fil", (.78, .70, .54), .6)
    mk("trou", (.010, .008, .008), .95)
    v, g = chausse(42, [12.2, 10.6, 8.6, 8.0], [(0, -8, 8.2), (0, -20, 7.0), (0, -29, 6.0)], [7.8, 8.4, 8.2, 5.4], -42, pas=.5, lx=18)
    an = np.arctan2(v.Y - 3, v.X)
    pli = 1.2 * np.abs(np.sin(v.Z * .40 + 1.6 * np.sin(an + .6))) * np.exp(-((v.Z - 18) / 9) ** 2) + .7 * np.abs(np.sin((v.Y + v.Z) * .5)) * np.exp(-((v.Y + 13) / 7) ** 2)
    F = (g.D + pli + bruit_v(v, 9, 1.0, 5)).astype(np.float32)
    zt = 41 + 3.4 * np.sin(an) + 1.0 * np.sin(an * 5)
    o = [v.mesh(smax(F, B(v, np.maximum(1.5 - v.Z, v.Z - zt)), .6).astype(np.float32), M["vieux"], 40000)]
    o.append(v.mesh(np.maximum(F + 2.2, B(v, np.maximum(v.Z - zt - .2, 30 - v.Z))).astype(np.float32), M["trou"], 4000))
    w = Vol((-20, -46, -12), (20, 22, 5), .5)               # semelle de liege, epaisse et large
    E = w.new()
    E.D = np.broadcast_to(np.sqrt((np.maximum(np.abs(w.X) - 2.0, 0)) ** 2 + (np.maximum(np.abs(w.Y + 11) - 16, 0) * .92) ** 2) - np.interp(w.Y, [-36, -22, -8, 4, 14], [11.4, 11.8, 9.2, 9.8, 9.4]), w.n).astype(np.float32)
    zb = np.interp(w.Y, [-42, -30, -12, 2, 4, 16], [-3.4, -6.4, -6.6, -6.4, -10, -10])
    o.append(w.mesh(smax(E.D, B(w, np.maximum(w.Z - 2.6, zb - w.Z)), 1.4).astype(np.float32) + bruit_v(w, 3, .35, 2), M["liege"], 40000))
    for q in np.linspace(0, 2 * PI, 46, endpoint=False):    # couture de la semelle
        d = np.array((math.cos(q), math.sin(q) * 2.6 , 0))
        p = w.onto(E.D, [(0, -11, 0)], tuple(d / np.linalg.norm(d)), .2, 46)[0]
        o.append(tu([p + (0, 0, 1.0), p + (0, 0, 3.0) + d / np.linalg.norm(d) * .6, p + (0, 0, 5.2)], .55, 6, "fil", 6))
    o.append(plaque(v, F, .1, 1.3, np.maximum(np.maximum(np.abs(v.Z - 27) - 5.5, np.abs(v.Y - 1) - 6), -v.X if False else v.X * 0 - 90 + 0 * v.Y) if False else np.maximum(np.maximum(np.abs(v.Z - 27 + v.Y * .2) - 5.0, np.abs(v.Y - 1.5) - 6.0), v.X), "piece", 6000, .5))
    P = [(-20, -4.6, 22), (-20, 7.6, 20), (-20, 7.6, 31), (-20, -4.6, 33), (-20, -4.6, 22)]
    for a, b in zip(P, P[1:]):
        for t in np.linspace(.08, .92, 5):
            c = np.array(a) + (np.array(b) - a) * t
            n = np.cross(np.array(b, float) - a, (1, 0, 0))
            n /= np.linalg.norm(n)
            Q = v.onto(F, [c - n * 1.5, c, c + n * 1.5], (-1, 0, 0), 1.0, 40)
            o.append(tu(Q, .5, 6, "fil", 6))
    for z, y in ((14, -9), (18.5, -6.2), (23.5, -5.4), (28.5, -5.8)):             # lacets
        a, b = v.onto(F, [(-5, y, z)], (-.35, -1, .25), .6, 40)[0], v.onto(F, [(5, y, z + 1.5)], (.35, -1, .25), .6, 40)[0]
        o.append(tu([a, (a + b) / 2 + (0, -1.4, .8), b], .8, 7, "fil", 12))
    TR = (((0, 11, -16), (0, 0, 0), 1.0), ((0, 0, 0), (0, 0, -70), 1.0), ((2, 0, 6), (0, 26, 0), 1.14))
    tr(o, *TR)
    vue(52, 32, 5)
    s0, s1 = pt((-4, -30, -7), *TR), pt((-4, 12, -11), *TR)
    m = (s0 + s1) / 2

    def av(T):
        for i, (r, k) in enumerate(((.30, 1.0), (.50, .7), (.72, .42))):        # le rebond : trois ondes au sol
            anneau(T, (m[0] - .02, -.80), r, .030, (.80, .92, 1.1), .20, k, 3 + i, .4)
        for x, l in ((-.34, .30), (-.10, .42), (.14, .40), (.36, .26)):
            filet_(T, [(m[0] + x, -.82), (m[0] + x * .8, -.82 + l)], [.016, .002], (.85, 1.0, 1.25), .75, 1.2)
        poudre_(T, np.exp(-((X - m[0]) / .80) ** 2 - ((Y + .84) / .16) ** 2), (.34, .38, .44), 6, 2.4, .6)
    signe_("semelles", o, "lin", 3, (0, .1), av=av, expo=1.5, fin=dict(expo=1.05))


@cle("poche_cousue")
def poche_cousue():
    """Une doublure de manteau decousue d'ou tombent des pieces."""
    base()
    nacre("toile", 1.0, .62)
    dore("or_", (.86, .50, .13), .22)
    mk("fil", (.80, .70, .50), .6)
    mk("trou", (.004, .005, .010), .95)

    def coul(x, z):
        u = x * .92 + z * .22
        c = np.zeros((len(x), 3)) + (.115, .150, .230)
        c[np.abs((u / 8.5) % 1 - .5) < .10] = (.40, .43, .47)
        c[np.abs((u / 8.5 + .30) % 1 - .5) < .035] = (.42, .20, .10)
        h = z > 34 + .10 * x
        c[h] = np.array((.060, .056, .064)) * (1 + .5 * np.sin(x[h] * 1.4 + z[h] * 1.4) ** 2)[:, None]
        return c
    t, A_, bords = toile_fendue([(-41, 13), (-20, 3), (2, -1), (24, 4), (43, 17)], 11.5, coul, 130, 130, bout=7, leve=9, onde=3.0, seed=4)
    o = [t, place(lathe([(.01, 0), (52, 0)], 40, M["trou"]), (0, 9, 6), (90, 0, 0))]
    o += points_casses(bords, np.linspace(.08, .92, 11), "fil", 1.15, 4.5, 3, (0, 1, 9, 10))
    for x in np.linspace(-62, 62, 22):                      # la couture entre drap et doublure
        z = 34 + .10 * x
        o.append(tu([(x - 2, 0, z - .2), (x, -4.5, z), (x + 2, 0, z + .2)], .9, 7, "fil", 10))
    g = rg(6)
    P = [((-13, -10, 3), (50, 10, 30), 1.0), ((8, -14, -4), (-24, 28, -10), 1.12), ((-20, -20, -20), (20, -34, 10), 1.10), ((13, -24, -26), (62, 14, 20), 1.18), ((-5, -30, -41), (-18, 20, -40), 1.25), ((30, -20, -12), (30, 60, 15), .95), ((24, -26, -47), (10, -30, 60), 1.15), ((-31, -22, -46), (55, 20, -30), 1.0)]
    for i, (p, r, s) in enumerate(P):
        o += pose(piece_(9.6, 1.25, "or_", 0), p, r, s)
    vue(50, 32, 0)

    def ap(T):
        for p, r, s in P[2:7:2]:
            etoile(T, pt(tuple(V3(*p) + (-4, -6, 5))), .11, (2.6, 2.1, 1.0), .8, 0)
        for p, r, s in P[1:7]:
            q = pt(p)
            filet_(T, [q + (0, .34), q + (0, .10)], [.001, .030], (1.3, .85, .28), .22, 1.0)
        poussiere(T, 14, (2.2, 1.6, .7), 4, (-.6, .6, -.9, .1))
    signe_("poche_cousue", o, "lin", 5, (0, -.1), ap=ap, expo=1.5, omb=(-60, .35), dc=(-.45, -.62, .62))


@cle("ourlet_de_fer")
def ourlet_de_fer():
    """Un bord de cape serti d'ecailles de fer."""
    base()
    nacre("nacre", 1.0, .85)
    ferre("fer_", (.215, .235, .285), .30, clair=(.86, .92, 1.0), ao=4)
    dore("or_", (.52, .30, .10), .34)
    n, m = 150, 260
    t, s = np.meshgrid(np.linspace(0, 1, n), np.linspace(-1, 1, m), indexing="ij")

    def pos(t, s):
        f = np.sin(s * 6.4 + .9 * t + .4) + .3 * np.sin(s * 11 + 2 * t)
        y = 8.0 * f * (.25 + .75 * t) - 10 * t ** 2 + 6 * s
        x = s * 66
        z = 46 - 74 * t + 13 * s * t + 3.0 * np.sin(s * 5 + 1) * t + 10 * s ** 2 * t
        return np.stack([x, y, z], -1)
    G = pos(t, s)
    k = bruit(s * 60, t * 5, 3, 3) * .30 + bruit(s * 8, t * 60, 3, 5) * .22
    f = np.sin(s * 6.4 + .9 * t + .4)
    c = np.array((.050, .095, .210)) * (1 + k + .25 * f)[..., None]
    o = [tisse(G, "nacre", False, 1.2, c)]
    e_ = relief([(0, 7.2), (3.6, 6.2), (6.0, 2.6), (6.2, -2.0), (3.8, -7.0), (0, -11.0), (-3.8, -7.0), (-6.2, -2.0), (-6.0, 2.6), (-3.6, 6.2)], 1.7, "fer_", .55, .35, False, 1600, .35)
    V = getV(e_)                                            # arete centrale, bombe
    V[:, 1] -= .9 * np.clip(1 - np.abs(V[:, 0]) / 3.0, 0, 1) + 1.2 * (1 - (V[:, 0] / 6.2) ** 2)
    setV(e_, V)
    cl = boulon((0, -3.6, 4.6), 1.25, "or_")
    nb = 17
    for r, tt in enumerate((.70, .82, .94)):
        for i in range(nb + (r % 2)):
            ss = -1 + 2 * (i + (0 if r % 2 else .5)) / nb
            p = pos(np.array(tt), np.array(ss))
            a, b = pos(np.array(tt), np.array(ss + .01)) - p, pos(np.array(tt + .02), np.array(ss)) - p
            a, b = a / np.linalg.norm(a), b / np.linalg.norm(b)
            nn = np.cross(a, b)
            nn = nn / np.linalg.norm(nn)
            if nn[1] > 0:
                nn = -nn
            zz = -(b - nn * (b @ nn) * 1.0)
            zz = zz / np.linalg.norm(zz)
            xx = np.cross(-nn, zz)
            zz = zz - nn * .20
            for q in (e_, cl):
                w = copy(q)
                Q = getV(w)
                setV(w, Q[:, :1] * xx + Q[:, 1:2] * -nn + Q[:, 2:3] * zz + p + nn * (1.5 + .5 * r))
                o.append(w)
    for q in (e_, cl):
        bpy.data.objects.remove(q)
    TR = (((0, 0, 2), (0, 0, 0), 1.0), ((0, 0, 0), (0, -20, 0), 1.05))
    tr(o, *TR)
    vue(50, 32, 4)

    def ap(T):
        for p in ((-22, -18, -16), (12, -16, -16), (40, -16, -6)):
            etoile(T, pt(p, *TR), .10, (2.0, 2.4, 2.9), .75, 0)
    signe_("ourlet_de_fer", o, "lin", 6, (-.1, -.2), ap=ap, expo=1.5, omb=None, c=(.36, .42, .50))


@cle("epingles")
def epingles():
    """Une pelote sombre herissee d'epingles chauffees a blanc."""
    base()
    etoffe_("velours", (.050, .058, .115), .7, arete=.7, clair=(.22, .26, .46))
    mk("fil", (.52, .44, .30), .6)
    lumi("blanc", (1.0, .58, .22), 1.7)
    matiere("tige", (.46, .24, .16), .25, 1.0, lo=.5, hi=1.5, clair=(1, .84, .66), sombre=(.10, .020, .006), ao=3, emis=.35)
    ferre("fer_", (.20, .21, .25), .3)
    v = Vol((-36, -36, -26), (36, 36, 26), .7)
    an = np.arctan2(v.Y, v.X)
    r = np.sqrt(v.X ** 2 + v.Y ** 2)
    cote = 1 - .13 * np.exp(-(np.abs((an * 8 / (2 * PI)) % 1 - .5) * 2 / .22) ** 1.3)
    q = np.sqrt((r / (33 * cote)) ** 2 + (v.Z / 20) ** 2)
    D = ((q - 1) * 19 + 6 * np.exp(-(r / 6) ** 2) * (v.Z > 0) + bruit_v(v, 8, .8, 3)).astype(np.float32)
    o = [v.mesh(D, M["velours"], 60000)]
    for i in range(8):                                      # le fil qui la partage en quartiers
        a = (i + .5) * 2 * PI / 8 - PI
        d = np.array((math.cos(a), math.sin(a), 0))
        P = [d * R_ + (0, 0, Z_) for R_, Z_ in zip(np.cos(np.linspace(1.45, -.6, 26)) * 29.5, np.sin(np.linspace(1.45, -.6, 26)) * 18.6)]
        o.append(tu(P, .8, 7, "fil"))
    o.append(boulon((0, 0, 14.5), 4.5, "fer_", (0, 0, 1)))
    g = rg(8)
    T0 = []
    E_ = [(-78, 34), (-52, 52), (-28, 30), (-8, 58), (16, 34), (38, 56), (60, 30), (84, 44), (-66, 12), (-36, 10), (0, 22), (28, 12), (52, 6), (-90, 60), (0, 80), (74, 66), (100, 20), (-104, 26), (-14, 38), (44, 36)]
    for i, (az, el) in enumerate(E_):
        az, el = math.radians(az + g.normal() * 3), math.radians(el + g.normal() * 3)
        d = np.array((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
        p = d * (31, 31, 18.5)
        dd = d * (1, 1, 1.35) + g.normal(size=3) * .10
        dd /= np.linalg.norm(dd)
        l = g.uniform(20, 29)
        o.append(tu([p - dd * 3, p + dd * l * .5, p + dd * l], [.85, .95, 1.0], 8, "tige"))
        o.append(H.blob(tuple(p + dd * (l + 1.4)), 3.0, "blanc", sub=3))
        T0.append(p + dd * (l + 1.4))
    TR = (((0, 0, -13), (0, 0, 0), 1.0), ((0, 0, 0), (0, -9, 0), .92))
    tr(o, *TR)
    vue(50, 32, 20)
    for p in ((-24, -30, 26), (20, -34, 20), (0, -10, 52)):
        point(tuple(place_pts(np.array([p], float), *TR)[0]), (1, .46, .16), 5, 5)
    Q = [pt(tuple(p), *TR) for p in T0]

    def av(T):
        au_sol(-.62, .75, .14, .8)(T)
        halo(T, (0, .12), .72, (1.1, .42, .12), .42, 1.7)

    def ap(T):
        for i, q in enumerate(Q):
            halo(T, q, .085, (1.8, .55, .12), .28, 1.4)
            halo(T, q + (-.008, .010), .016, (2.6, 2.1, 1.4), .9, 1.7)
        for i in (0, 3, 5, 14):
            etoile(T, Q[i], .13, (2.4, 1.7, 1.0), .7, 0, .07)
        etincelles(T, 18, (0, .2), .9, FEU, 4, 90, .7, .005, .03, 1.9)
    signe_("epingles", o, "lin", 7, (0, .05), av=av, ap=ap, expo=1.35)


@cle("coup_de_de")
def coup_de_de():
    """Deux des d'os tailles qui roulent dans la poussiere."""
    base()
    matiere("osd", (.72, .64, .50), .46, lo=.60, hi=1.22, ech=.10, relief=.35, clair=(1.0, .95, .84), sombre=(.13, .065, .030), creux=.95, ao=6, vernis=.3)
    mk("point", (.030, .012, .012), .5)
    lumi("point_r", (1.0, .16, .08), 1.6)
    a = de_(20, "osd", "point", 3, (5, 3, 6))
    b = de_(16.5, "osd", "point_r", 8, (1, 2, 4))
    TA, TB = (((-17, -4, -5), (24, -18, 34), 1.0),), (((25, 8, 17), (-30, 24, -28), 1.0),)
    tr(a, *TA)
    tr(b, *TB)
    o = a + b
    g = rg(3)
    o.append(grains(np.c_[g.normal(size=70) * 26, g.normal(size=70) * 10 - 10, -30 + np.abs(g.normal(size=70)) * 10], g.uniform(.4, 1.5, 70), "osd", 2))
    vue(50, 32, 12)
    ca, cb = pt((-17, -4, -5)), pt((25, 8, 17))

    def av(T):
        for c, r, a0 in ((cb, .44, 200), (cb, .54, 215), (ca, .52, 190), (ca, .62, 205)):       # ils roulent
            arc(T, c, r, a0 - 130, a0, .10, (.62, .80, 1.1), 1.0, 0, 4, .55, .5, .4)
        poudre_(T, 1.1 * np.exp(-((X + .02) / 1.0) ** 2 - ((Y + .60) / .30) ** 2), (.30, .29, .28), 6, 1.9, .85)

    def ap(T):
        poudre_(T, 1.0 * np.exp(-((X + .05) / .95) ** 2 - ((Y + .92) / .22) ** 2) + .55 * np.exp(-((X - .75) / .26) ** 2 - ((Y + .45) / .22) ** 2) + .5 * np.exp(-((X + .88) / .2) ** 2 - ((Y + .4) / .25) ** 2), (.56, .53, .49), 9, 2.2, .85)
        etincelles(T, 24, (0, -.5), 1.0, (1, .93, .78), 4, 90, .9, .005, .03, 1.5)
        halo(T, cb + (-.10, .02), .10, (1.6, .30, .16), .5, 1.5)
    signe_("coup_de_de", o, "lin", 8, (0, .1), av=av, ap=ap, expo=1.35, omb=(-60, .35))


@cle("point_de_fuite")
def point_de_fuite():
    """Une silhouette floue qui s'echappe par une couture ouverte."""
    base()
    nacre("toile", 1.0, .85)
    mk("fil", (.78, .70, .54), .6)
    etoffe_("ombre_", (.040, .062, .125), .8, clair=(.42, .56, .85), sombre=(.003, .005, .012))
    etoffe_("bas_", (.022, .028, .045), .85)
    cuir("cuir_", (.045, .036, .040), hi=2.4)
    ferre("or_", (.20, .22, .28), .30)
    mk("trou", (.003, .004, .008), .95)

    def coul(x, z):
        return np.zeros((len(x), 3)) + (.060, .092, .165)
    t, A_, bords = toile_fendue([(13, -66), (17, -30), (14, 0), (18, 30), (13, 66)], 19, coul, 150, 150, bout=9, leve=13, onde=2.6, seed=2)
    toile = [t] + points_casses(bords, np.linspace(.10, .90, 13), "fil", 1.25, 5.5, 5, ())
    v, Q = homme(dict(bassin=(0, 0, 90), ventre=(4, 0, 106), torse=(12, 0, 124), cou=(21, 0, 142), tete=(28, -1, 156), hd=(-3, -7, 87), gd=(26, -9, 66), pd=(20, -9, 26), hg=(-3, 7, 87), gg=(-18, 7, 52), pg=(-52, 9, 34),
                      ed=(13, -17, 137), cd=(-9, -22, 118), md=(4, -24, 98), eg=(18, 17, 137), cg=(38, 20, 118), mg=(58, 16, 132), od=(1, 0, -.2), og=(.3, 0, -1)), pas=1.0)
    h = L2.vetu(v, Q, "ombre_", "bas_", "cuir_", "or_", face=(.92, -.34, -.12), jupe=30, seed=4, dents=4)
    G = []
    for i in range(40):                                     # la cape, couchee par la course
        u = i / 39
        w = 12 + 16 * u
        l = np.linspace(-1, 1, 40)
        G.append(np.c_[13 - 74 * u + 5 * np.sin(l * 3), l * w, 143 - 46 * u + 12 * np.sin(u * 5 + l * 4) * u - 14 * np.abs(l) * (1 - u)])
    h.append(tisse(np.array(G), "ombre_", False, 1.2))
    TH = (((0, 0, -46), (0, 0, 0), .505), ((15, -16, -2), (0, 4, 14), 1.0))
    tr(h, *TH)
    vue(50, 32, 2)
    L = FAM["lin"]["l"]
    lumiere(**{**L, "kc": 3.2})
    im = ombrage(photo(toile, 48), -60, .30)
    lumiere((.9, .95, 1), 1.2, (.75, .9, 1), 4, (.85, .95, 1), 26, (.10, .14, .22))
    ih = photo(h, 48)
    T = Toile()
    f_lin(T, 9, (.26, 0), (.45, .62, .85), 1.6)
    halo(T, (.28, .05), .62, (.85, 1.15, 1.5), 1.1, 1.8, 1.6)
    rayons(T, (.30, .05), (1.2, 1.5, 1.9), .7, 4, 6, 1.0)
    sujet(T, im, (1.0, 1.3, 1.7), (1.3, 1.7, 2.1), 1.05, .7, 1.1)
    halo(T, (.28, .05), .42, (.8, 1.05, 1.4), .25, 1.8, 2.0)
    for i in range(7, 0, -1):                               # la course laisse des echos
        e = transforme(ih, 1.0, -.075 * i, -.004 * i)
        a = flou(e.a, 2 + i * 1.4) * (.52 - .055 * i)
        T.couvre(np.array((.050, .110, .230)) * (1.5 - .10 * i) + e.C * .15, a)
    sujet(T, ih, (.6, .9, 1.4), (1.8, 2.2, 2.6), .85, .5, 1.1, .7, 1.2)
    for y, l, k in ((.42, .8, .7), (.18, 1.0, .9), (-.06, .9, .7), (-.30, .8, .8), (-.52, .6, .5)):
        filet_(T, [(-1.0, y), (-1.0 + l, y + .02)], [.002, .012], (.65, .95, 1.4), k * .7, 1.2)
    fini(T, "E_point_de_fuite")


@cle("longue_portee")
def longue_portee():
    """Un gant articule dont la main s'etire au bout d'un fil."""
    base()
    cuir("gant", (.090, .070, .070), hi=2.4)
    cuir("gant2", (.135, .075, .050), hi=2.3)
    ferre("fer_", (.250, .270, .320), .28, clair=(.90, .95, 1.0), ao=4)
    laiton("laiton", (.560, .300, .090), .28)
    mk("fil", (.72, .64, .48), .5)
    matiere("cuivre", (.70, .27, .09), .30, .85, clair=(1, .70, .40), sombre=(.06, .015, .004), ao=3, emis=.10)
    m, H_ = main_(((8, 18, 16), (2, 14, 12), (6, 20, 16), (12, 26, 20)), [(8, -1, -8), (18.5, -3, -5), (27, -5, 2), (33, -7, 9)], 1.5, "gant", "fer", "fer_", poignet=-20)
    m.append(place(lathe([(10.0, -2.2), (12.0, -1.6), (12.4, 0), (12.0, 1.6), (10.0, 2.2)], 50, M["laiton"], cap=False), (0, 0, -21), (0, 0, 0), (1, .82, 1)))
    pose(m, (0, 0, 0), (0, 0, 180))
    pose(m, (0, 0, 40))
    o = m
    for k, (dx, dy) in enumerate(((-6, -3), (6, -3), (0, 5))):                  # trois fils tendus
        o += corde([(dx, dy, 19), (dx * .75, dy, 2), (dx * .75, dy, -14), (dx, dy, -30)], 1.25, "cuivre", 2, 6)
    for z, r in ((11, 9.4), (3.5, 8.4), (-4, 8.0), (-11.5, 8.4), (-19, 9.6)):    # anneaux de l'avant-bras qui s'ecartent
        o.append(place(lathe([(r - 1.6, -1.5), (r + .4, -1.1), (r + .8, 0), (r + .4, 1.1), (r - 1.6, 1.5)], 46, M["laiton"], cap=False), (0, 0, z), (0, 0, 0), (1, .82, 1)))
    c = [lathe([(9.8, -28), (13.0, -28.5), (13.6, -31), (12.4, -33), (13.8, -48), (16.4, -66), (17.4, -84)], 60, M["fer_"], cap=False)]
    for z, r in ((-30.5, 13.9), (-52, 15.0), (-66, 17.0)):
        c.append(place(lathe([(r - 1, -1.8), (r + .5, -1.3), (r + .9, 0), (r + .5, 1.3), (r - 1, 1.8)], 50, M["laiton"], cap=False), (0, 0, z)))
    for i in range(7):
        a = -PI + (i + .5) * PI / 7
        c.append(boulon((math.cos(a) * 13.6, math.sin(a) * 13.6, -42), 1.5, "laiton", (math.cos(a), math.sin(a), .1)))
    o += c
    TR = (((0, 0, -8), (0, 0, 0), .92), ((0, 0, 0), (0, 44, 0), 1.0), ((2, 0, 2), (0, 0, 0), 1))
    tr(o, *TR)
    vue(52, 32, 4)
    a, b = pt((0, 0, 70), *TR), pt((0, 0, -30), *TR)
    u = (a - b) / np.linalg.norm(a - b)
    n = np.array((-u[1], u[0]))

    def av(T):
        for s, k in ((.30, .55), (-.30, .55), (.42, .35), (-.42, .35)):
            filet_(T, [b + n * s - u * .2, b + n * s * .95 + u * .5, b + n * s * .8 + u * 1.0], [.002, .014, .001], (.7, 1.0, 1.35), k, 1.2)
    signe_("longue_portee", o, "lin", 10, (.05, .05), av=av, expo=1.5)


@cle("fil_rouge")
def fil_rouge():
    """Un fil rouge qui coule d'une blessure vers une main."""
    base()
    nacre("toile", 1.0, .60)
    cuir("gant", (.120, .125, .150), lo=.32, hi=2.1, bump=.7, bump_scale=.7)
    cuir("gant2", (.060, .064, .085), hi=2.3)
    mk("fil", (.60, .56, .46), .6)
    matiere("rouge", (.66, .020, .026), .28, lo=.5, hi=1.6, clair=(1, .36, .28), sombre=(.09, .002, .006), ao=3, emis=.35, vernis=.6)
    lumi("plaie", (1.0, .07, .05), 2.2)

    def coul(x, z):                                         # cuir bouilli d'un plastron
        k = bruit(x / 14, z / 14, 4, 3)
        return np.array((.105, .115, .150)) * (1 + .8 * k)[:, None]
    t, A_, bords = toile_fendue([(-50, 6), (-34, 22), (-16, 32), (8, 47)], 6.5, coul, 170, 170, bout=6, leve=6, onde=3, seed=6)
    pose([t], (0, 16, 0))
    f = tu(A_[:, [0]] * (1, 0, 0) + np.c_[0 * A_[:, 0], 0 * A_[:, 0] + 17, A_[:, 1]], [1, 6, 7, 6, 1], 10, "plaie")
    m, H_ = main_(((16, 26, 18), (12, 28, 20), (16, 30, 20), (22, 30, 20)), [(8, -2, -8), (18, -7, -4), (24, -12, 4), (26, -17, 11)], 1.35, "gant", "cuir")
    m += manchette("gant2", -18, -60, 11, 17, 5, 1.6, "fil", 3)
    TM = (((0, 0, 0), (-28, 0, 0), .92), ((0, 0, 0), (0, -58, 0), 1.0), ((13, -14, -24), (0, 0, 0), 1))
    tr(m, *TM)
    paume = place_pts(np.array([(0., -8, 6)]), *TM)[0]
    P = [(-20, 14, 28), (-21, 6, 22), (-22, 2, 8), (-15, 2, -2), (-14, -2, -14), (-8, -12, -20), tuple(paume + (0, -4, 2)), tuple(paume + (6, -7, -3)), tuple(paume + (0, -9, -7)), tuple(paume + (-6, -8, -2)), tuple(paume + (1, -10, 3)), tuple(paume + (10, -9, -9)), tuple(paume + (9, -10, -26))]
    o = [t, f] + m + corde(P, 1.7, "rouge", 2, 6)
    for a, b in (((-30, 14, 22), (-26, 2, 4)), ((-10, 14, 36), (-15, 4, 14))):
        o.append(tu([a, (a[0], a[1] - 7, a[2] - 4), b], [1.0, .9, .3], 8, "rouge", 26))
    o.append(goutte_(2.6, 8, "rouge"))
    pose(o[-1:], tuple(paume + (9, -10, -31)))
    vue(50, 32, 0)

    def ap(T):
        halo(T, pt((-18, 14, 30)), .32, (1.4, .10, .08), .55, 1.5)
        halo(T, pt(tuple(paume)), .24, (1.2, .10, .08), .35, 1.5)
        etoile(T, pt(tuple(paume + (1, -12, 3))), .10, (2.6, 1.3, 1.1), .7, 0)
        poussiere(T, 12, (2.0, .4, .35), 5, (-.7, .4, -.6, .7))
    signe_("fil_rouge", o, "lin", 12, (-.2, .2), ap=ap, expo=1.45, omb=(-60, .4))


@cle("gros_sel")
def gros_sel():
    """Une poignee de sel gris jetee sur une plaie."""
    base()
    cuir("gant", (.215, .125, .075), lo=.32, hi=2.0, bump=.7, bump_scale=.7)
    cuir("gant2", (.075, .055, .050), hi=2.3)
    mk("fil", (.70, .62, .46), .6)
    matiere("sel", (.62, .66, .72), .20, lo=.7, hi=1.35, clair=(1, 1, 1), sombre=(.14, .17, .24), ao=3, vernis=.7, emis=.06)
    nacre("toile", 1.0, .55)
    lave("vive", (.260, .030, .022), (1.0, .10, .04), .10, .14, 5.0)

    def coul(x, z):
        k = bruit(x / 13, z / 13, 4, 5)
        c = np.array((.300, .205, .165)) * (1 + .5 * k)[:, None]
        d = np.exp(-((z + .10 * x) / 15) ** 2 - (x / 46) ** 2)
        return c * (1 - .5 * d)[:, None] + np.array((.30, .02, .015)) * d[:, None]
    t, A_, bords = toile_fendue([(-40, 5), (-18, -1), (4, 1), (22, -2), (42, -8)], 8.0, coul, 200, 110, bout=6, leve=7, onde=3, seed=3)
    p = [t, tu(np.c_[A_[:, 0], 0 * A_[:, 0] + 3, A_[:, 1]], [1, 7, 8, 7, 1], 12, "vive")]
    TP = (((0, 0, 0), (-62, 0, 0), 1.0), ((2, 6, -34), (0, 0, 0), 1))
    tr(p, *TP)
    m, H_ = main_(((30, 40, 26), (24, 40, 28), (28, 42, 28), (34, 44, 28)), [(9, -3, -7), (17, -10, -1), (17, -18, 7), (12, -23, 14)], .9, "gant", "cuir")
    m += manchette("gant2", -18, -60, 11, 17, 5, 1.6, "fil", 3)
    TM = (((0, 0, 0), (0, 0, -30), 1.0), ((0, 0, 0), (0, 142, 0), .98), ((-14, 0, 32), (0, 0, 0), 1))
    tr(m, *TM)
    g = rg(5)
    c = place_pts(np.array([(4., -14, 24)]), *TM)[0]
    n = 230
    u = g.random(n) ** .75
    Q = np.c_[c[0] + u * 12 + g.normal(size=n) * (2 + 9 * u), c[1] - 4 + g.normal(size=n) * 5, c[2] - 2 - u * (c[2] + 30) + g.normal(size=n) * 3]
    r = g.uniform(.7, 2.6, n) * (1 + .3 * u)
    sel = [grains(Q, r, "sel", 4)]
    k = 60
    V = np.c_[g.normal(size=k) * 16 + 6, g.uniform(-11, -3, k), g.normal(size=k) * 5]
    sel.append(tr([grains(V, g.uniform(.8, 2.4, k), "sel", 8)], *TP)[0])
    o = p + m + sel
    vue(50, 32, 6)
    point(tuple(V3(4, -10, -20)), (1, .16, .08), 9, 5)

    def ap(T):
        h = pt((6, -8, -28))
        halo(T, h, .36, (1.6, .22, .10), .55, 1.5, .6)
        poudre_(T, .8 * np.exp(-((X - h[0] - .02) / .42) ** 2 - ((Y - h[1] - .12) / .18) ** 2), (.80, .62, .56), 5, 2.6, .45)
        etincelles(T, 22, h, .55, (1, .50, .30), 6, 90, .8, .005, .03, 2.0)
        for i in range(0, 40, 9):
            etoile(T, pt(tuple(Q[i])), .06, (1.9, 2.2, 2.6), .7, 0, .1)
    signe_("gros_sel", o, "lin", 13, (.1, .0), ap=ap, expo=1.45, omb=(-60, .3))


@cle("bon_voisin")
def bon_voisin():
    """Deux mains de laine qui se passent une lanterne."""
    base()
    matiere("laine_a", (.085, .190, .360), .92, lo=.65, hi=1.4, tint=1.1, arete=.6, clair=(.36, .55, .85), sombre=(.008, .022, .060), ao=3, relief=.5, ech_r=2.0)
    matiere("laine_b", (.560, .480, .360), .92, lo=.65, hi=1.35, tint=1.1, arete=.6, clair=(.98, .90, .74), sombre=(.10, .066, .040), ao=3, relief=.5, ech_r=2.0)
    laiton("laiton", (.540, .290, .085), .28)
    verre("vitre", (1, .90, .70), .8)
    lumi("flamme", (1.0, .56, .16), 9.0)
    o = []
    PL = ((38, 58, 40), (40, 60, 40), (42, 60, 40), (46, 60, 40))
    TA = (((0, 0, 0), (0, 0, 10), 1.0), ((0, 0, 0), (0, 66, 0), .94), ((-28, 4, -13), (0, 0, 0), 1))
    a, _ = main_(PL, .55, .8, "laine_a", "laine", poignet=-44, pas=.5)
    tr(a, *TA)
    b, _ = main_(PL, .55, .8, "laine_b", "laine", poignet=-44, pas=.5)
    b = [q for q in b]
    for q in b:
        setV(q, getV(q) * (-1, 1, 1))
        q.data.flip_normals()
    TB = (((0, 0, 0), (0, 0, -10), 1.0), ((0, 0, 0), (0, -118, 0), .94), ((29, 4, 22), (0, 0, 0), 1))
    tr(b, *TB)
    l, f = lanterne_(44, 14.5, "laiton", "vitre", "flamme", 6, 1.0)
    TL = (((0, -8, 1), (0, -6, 0), 1.0),)
    tr(l + f, *TL)
    o = a + b + l + f
    vue(52, 32, 4)
    c = pt((0, 0, 0), *TL)
    point((0, -30, 2), (1, .60, .24), 30, 6)
    point((0, 12, 2), (1, .60, .24), 14, 6)

    def av(T):
        halo(T, c, .75, (1.3, .62, .18), .75, 1.6)
        rayons(T, c, (1.7, 1.0, .40), .45, 5, 6, 1.0)

    def ap(T):
        halo(T, c, .36, (1.8, .90, .28), .62, 1.5)
        halo(T, c, .10, (2.6, 2.0, 1.1), .8, 1.6, 1.6)
        poussiere(T, 16, (2.2, 1.5, .7), 5, (-.7, .7, -.7, .8))
    signe_("bon_voisin", o, "lin", 14, tuple(c), av=av, ap=ap, expo=1.45, vrai=True)


@cle("ricochet")
def ricochet():
    """Un trait qui rebondit entre trois clous."""
    base()
    ferre("fer_", (.200, .205, .235), .34, clair=(.90, .94, 1.0), ao=4, patine=(.20, .070, .025), seuil=.32)
    bois("wood", (.085, .080, .092), hi=2.4)
    N_ = [(-30, 27), (31, 8), (-22, -27)]
    o = []
    v = Vol((-75, -2, -75), (75, 10, 75), 1.1)              # planche grise, veinee
    y = 2 + 1.0 * np.abs(((v.X * .35 + v.Z) / 30) % 1 - .5) * 0
    k = np.abs((((v.Z + v.X * .28) / 32) % 1) - .5) * 32
    h = 1.6 * np.exp(-(k / 1.4) ** 2) + .9 * bruit_v(v, 5, 1, 3) * .6
    s = v.mesh(np.broadcast_to(np.maximum(y + h - v.Y, v.Y - 9), v.n).astype(np.float32), M["wood"], 60000)
    o.append(s)
    T_ = []
    for i, (x, z) in enumerate(N_):
        d = V3((-.30, .28, -.22)[i], -1, (.42, .30, .36)[i])
        d /= np.linalg.norm(d)
        c = [lathe([(.01, -6), (3.0, -2), (3.5, 8), (3.7, 22), (4.0, 27), (8.2, 28.2), (9.6, 30.2), (9.0, 32.4), (5.0, 34.6), (.01, 35.2)], 9, M["fer_"], smooth=False)]
        c[0] = displace_(c[0], .5, 3, i)
        vers(c[0], (x, 3, z), d)
        o += c
        T_.append(V3(x, 3, z) + d * 17)
        o.append(grains(np.c_[x + rg(i).normal(size=14) * 5, rg(i + 5).uniform(-3, 1, 14), z + rg(i + 9).normal(size=14) * 5], rg(i).uniform(.5, 1.6, 14), "wood", i))
    vue(50, 32, 4)
    Q = [pt(tuple(p + (0, -3, 0))) for p in T_]
    for p in T_:
        point(tuple(p + (0, -9, -2)), (.45, .85, 1), 9, 4)
    ch = [np.array((1.12, .92)), Q[0] + (.05, .02), Q[1] + (-.055, .0), Q[2] + (.055, .01), np.array((.62, -1.12))]

    def av(T):
        pass

    def ap(T):
        for a, b, w in zip(ch, ch[1:], (.030, .036, .042, .050)):
            filet_(T, [a, b], [w * 2.6, w * 2.6], (.10, .42, .85), .75, 1.6)
            filet_(T, [a, b], [w, w * .95], (.9, 1.8, 2.5), 1.3, .8)
            filet_(T, [a, b], [w * .4, w * .4], (2.4, 2.8, 3.0), 1.0, .6)
        for i, q in enumerate(ch[1:4]):
            halo(T, q, .22, (.5, 1.2, 2.0), .85, 1.5)
            etoile(T, q, .24, (1.8, 2.5, 3.0), .95, 20 + i * 24, .09)
            etincelles(T, 16, q, .42, (.55, .90, 1), 4 + i, None, .5, .006, .05, 2.4, .2)
        u = (ch[4] - ch[3]) / np.linalg.norm(ch[4] - ch[3])
        halo(T, ch[3] + u * .55, .08, (2.2, 2.6, 3.0), .9, 1.5)
    signe_("ricochet", o, "lin", 15, (0, 0), ap=ap, expo=1.30, omb=(-60, .35), dc=(-.55, -.50, .72))


@cle("epines")
def epines():
    """Un col de laiton couvert d'epines, une goutte au bout."""
    base()
    laiton("laiton", (.560, .310, .095), .26, lo=.30)
    matiere("epi", (.66, .40, .15), .20, 1.0, lo=.5, hi=1.5, clair=(1, .88, .55), sombre=(.06, .02, .006), ao=4)
    cuir("cuirn", (.040, .040, .055), hi=2.6)
    gemme("sang", (.30, .004, .010), (.95, .030, .030), (1, .50, .40), 1.2, .10, .05, .3)
    n, m = 90, 200
    t, a = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 2 * PI, m, endpoint=False), indexing="ij")
    f = np.cos(a + PI / 2)                                  # 1 devant
    R = 23 + 9 * t ** 2.2 - 2.5 * np.sin(t * PI) + 1.3 * np.exp(-((t - .03) / .03) ** 2) + 1.3 * np.exp(-((t - .97) / .03) ** 2) + .8 * np.exp(-((t - .5) / .02) ** 2)
    z = 15 - 31 * t - 9 * t * np.clip(f, 0, 1) ** 2 + 2.5 * np.sin(a * 6) * t ** 3
    G = np.stack([np.cos(a) * R, np.sin(a) * R * .84, z], -1)
    q = tisse(G, "laiton", True, 1.8)
    o = [q]
    G2 = np.stack([np.cos(a) * (R - 2.4), np.sin(a) * (R - 2.4) * .84, z + .6], -1)
    o.append(tisse(G2, "cuirn", True, 1.0))
    g = rg(3)
    bout = None
    for r, (tt, k, l) in enumerate(((.16, 12, 13), (.38, 13, 17), (.62, 13, 20), (.86, 14, 17))):
        for i in range(k):
            aa = (i + .5 * (r % 2)) / k * 2 * PI + g.normal() * .02 - PI / 2
            j, ii = int(aa / (2 * PI) % 1 * m) % m, int(tt * (n - 1))
            p = G[ii, j]
            nn = np.cross(G[ii, (j + 1) % m] - G[ii, j - 1], G[min(ii + 1, n - 1), j] - G[ii - 1, j])
            nn /= np.linalg.norm(nn)
            if nn @ (p * (1, 1, 0)) < 0:
                nn = -nn
            L = l * g.uniform(.85, 1.1)
            d = nn + V3(0, 0, .32 - .30 * r)
            if r == 2 and i == 0:                           # celle qui a pique
                L, d = 25, nn + V3(-.10, 0, -.62)
            d /= np.linalg.norm(d)
            o.append(pique(tuple(p - d * 1.5), tuple(d), L, 2.5, "epi", (0, 0, .12)))
            o.append(vers(lathe([(4.2, -.6), (4.0, .8), (2.9, 1.8), (2.2, 2.0)], 20, M["laiton"], cap=False), p + nn * .3, nn))
            if r == 2 and i == 0:
                P_ = getV(o[-2])
                bout = P_[np.argmax((P_ - p) @ d)]
    TR = (((0, 0, 7), (0, 0, 0), 1.0), ((0, 0, 0), (0, 9, 0), 1.0), ((-3, 0, 1), (0, 0, 0), 1.02))
    d_ = goutte_(4.6, 13, "sang")
    pose([d_], tuple(bout + (.4, -.5, -7.5)))
    o.append(d_)
    tr(o, *TR)
    vue(52, 32, 16)
    c = pt(tuple(bout + (0, 0, -8)), *TR)

    def av(T):
        halo(T, (0, .05), .6, (.75, .55, .25), .25, 1.8)

    def ap(T):
        halo(T, c, .16, (1.5, .10, .08), .50, 1.5)
        etoile(T, c + (-.03, .05), .07, (2.8, 1.8, 1.6), .9, 0, .12)
        for p in ((-18, -30, 6), (22, -20, 10)):
            etoile(T, pt(p, *TR), .09, (2.6, 2.1, 1.3), .7, 0)
    signe_("epines", o, "lin", 16, (0, .02), av=av, ap=ap, expo=1.45)


@cle("sursaut")
def sursaut():
    """Une cloche de laiton secouee, des ondes d'air."""
    base()
    laiton("laiton", (.600, .345, .100), .22, lo=.32)
    ferre("fer_", (.120, .125, .150), .36)
    bois("wood", (.130, .062, .034))
    o = cloche_(27, 40, "laiton", 2.4, battant="fer_", bat=(15, -6))
    o.append(lathe([(6, 38), (7.6, 40), (7.2, 42), (4.2, 44), (4.0, 46)], 40, M["laiton"]))
    o.append(lathe([(3.4, 44), (4.6, 48), (5.6, 56), (5.0, 65), (3.9, 72), (4.7, 76), (5.4, 80), (3.6, 84), (.01, 85)], 40, M["wood"]))
    o.append(place(rond(5.0, .9, "laiton", (0, 0, 0), (0, 0, 0)), (0, 0, 47)))
    TR = (((0, 0, -38), (0, 0, 0), 1.0), ((0, 0, 0), (0, 32, 0), 1.0), ((5, 0, 3), (0, 0, 0), .90))
    tr(o, *TR)
    vue(52, 32, -8)
    c, h = pt((0, 0, 12), *TR), pt((0, 0, 40), *TR)
    q = math.degrees(math.atan2(*(h - c)[::-1]))

    def av(T):
        for i, (r, k) in enumerate(((.62, 1.0), (.80, .75), (.98, .50))):
            for s in (1, -1):                               # l'air tremble de part et d'autre
                a = np.degrees(np.arctan2(Y - c[1], X - c[0])) - (q + s * 90 - s * 6)
                a = (a + 180) % 360 - 180
                d = np.hypot(X - c[0], Y - c[1])
                I = np.exp(-((d - r * .92 - .012 * np.sin(np.radians(a) * 26)) / .022) ** 2) * sstep(36, 22, np.abs(a))
                T.ajoute(flou(I, 6) * .35 * k + I * k * .85, (.85, 1.15, 1.5))

    def ap(T):
        b = pt((15, -6, 0), *TR)
        etoile(T, b + (.02, .02), .17, (2.4, 2.2, 1.7), .8, 20)
        etoile(T, pt((-14, -20, 24), *TR), .11, (2.6, 2.2, 1.4), .8, 0)
        etincelles(T, 20, b, .55, (1, .80, .42), 5, q + 180, .7, .006, .045, 2.0, .15)
    signe_("sursaut", o, "lin", 17, tuple(c), av=av, ap=ap, expo=1.40)


@cle("gourmand")
def gourmand():
    """Une machoire de fer qui croque une bobine."""
    base()
    ferre("fer_", (.165, .175, .210), .34, clair=(.82, .88, 1.0), ao=5, patine=(.18, .065, .025), seuil=.30)
    acier("dent", (.46, .48, .54), .22)
    bois("wood", (.360, .210, .110), lo=.45, hi=1.7)
    matiere("fil", (.66, .055, .040), .5, lo=.5, hi=1.5, clair=(1, .40, .30), sombre=(.09, .004, .004), ao=3)
    o = []
    for s in (1, -1):                                       # deux arcs a dents
        a = np.radians(np.linspace(-68, 248, 90))
        P = np.stack([np.cos(a) * 37, np.sin(a) * 30 - 5, 0 * a], 1)
        P[:, 2] = s * (6 + 13 * np.clip((-P[:, 1] + 14) / 40, 0, 1))
        q = tu(P, 3.6, 10, "fer_")
        V = getV(q)
        o.append(displace_(q, .35, 4, 3))
        for i in range(3, 88, 6):
            p = P[i]
            r = np.array((p[0], p[1] + 5, 0)) / np.linalg.norm((p[0], p[1] + 5))
            d = V3(0, 0, -s) - r * .16
            o.append(pique(tuple(p + (0, 0, -s * 1.0)), tuple(d), 17 if i % 12 == 3 else 13.5, 3.9, "dent", tuple(-r * .06), 6))
    for x in (1, -1):                                       # ressorts et charnieres
        c = V3(x * 37, 13, 0)
        o.append(place(lathe([(.01, -9), (6.6, -9), (7.6, -7), (7.6, 7), (6.6, 9), (.01, 9)], 24, M["fer_"]), tuple(c), (0, 0, 0)))
        t = np.linspace(0, 1, 160)
        o.append(tu(np.stack([c[0] + x * 3 + np.cos(t * 2 * PI * 6) * 6.5, c[1] - 4 + np.sin(t * 2 * PI * 6) * 6.5, -13 + 26 * t], 1), 1.2, 8, "dent"))
        o.append(boulon(tuple(c + (x * 7.5, -2, 0)), 3.0, "dent", (x, -.5, 0)))
    b = bobine(20, 15, "wood", "fil", 1.35, 3, 3, 8, 4.5)
    pose(b, (0, 0, 0), (0, 82, 0))
    pose(b, (0, -17, 0), (0, 0, 14))
    o += b
    for i, P in enumerate(([(-4, -30, 6), (-10, -38, -8), (2, -40, -24), (-8, -38, -40), (4, -36, -54)], [(6, -30, 4), (14, -40, 0), (24, -40, -14), (18, -38, -30), (30, -36, -40), (44, -34, -34)])):
        o.append(tu(P, [1.35] * 5 + [.9], 8, "fil", 60))
    TR = (((0, 0, 3), (0, 0, 0), 1.0), ((0, 0, 0), (0, -12, 16), 1.0))
    tr(o, *TR)
    vue(50, 32, 12)

    def ap(T):
        for p, k in (((-14, -36, 9), 1), ((14, -36, -9), .8)):
            q = pt(p, *TR)
            etoile(T, q, .13, (2.4, 2.4, 2.4), .8 * k, 15)
        etincelles(T, 26, pt((0, -34, 0), *TR), .8, (1, .72, .45), 5, None, .5, .006, .045, 2.0, .25)
    signe_("gourmand", o, "lin", 18, (0, .0), ap=ap, expo=1.55, omb=(-60, .3))


@cle("mauvaise_foi")
def mauvaise_foi():
    """Un gant qui cache une carte dans sa manche."""
    base()
    cuir("gant", (.050, .048, .060), lo=.35, hi=2.6, bump=.7, bump_scale=.7)
    mk("fil", (.70, .20, .16), .5)
    nacre("nacre", 1.0, .45)
    etoffe_("manche", (.055, .095, .190), .75, clair=(.26, .38, .62))
    dore("or_", (.70, .42, .14), .28)
    m, H_ = main_(((10, 20, 16), (64, 60, 30), (68, 62, 30), (72, 62, 30)), [(9, -3, -7), (15, -10, 0), (13, -17, 8), (9, -20.5, 16)], 1.0, "gant", "cuir")
    s = manchette("manche", -13, -78, 14.5, 27, 7, 2.0, "or_", 4, .86, 1.2, onde=1.0)
    s.append(place(rond(15.6, 1.3, "or_", (0, 0, 0), (0, 0, 0), ecr=.84), (0, 0, -13.5)))

    def carte_(w, h):                                       # une carte a jouer : bord dore, oeil rouge
        n, k = 120, 90
        z, x = np.meshgrid(np.linspace(-h, h, n), np.linspace(-w, w, k), indexing="ij")
        c = np.zeros(z.shape + (3,)) + (.86, .80, .66)
        d = np.minimum(w - np.abs(x), h - np.abs(z))
        c[(d > 1.2) & (d < 2.1)] = (.60, .06, .05)
        q = np.abs(x) / 5.6 + np.abs(z) / 8.4
        c[q < 1] = (.62, .03, .035)
        c[q < .52] = (.95, .88, .72)
        c[q < .26] = (.05, .02, .02)
        for sx, sz in ((-1, 1), (1, -1)):
            c[np.abs(x - sx * (w - 4.2)) / 1.7 + np.abs(z - sz * (h - 5.2)) / 2.5 < 1] = (.62, .03, .035)
        c = c * (1 + .12 * bruit(x / 3, z / 3, 3, 4))[..., None]
        G = np.stack([x, -1.2 * (x / w) ** 2 - .8 * (z / h) ** 2, z], -1)
        return tisse(G, "nacre", False, .7, c, .10)
    ca = [carte_(11.5, 17), carte_(11.5, 17)]
    pose(ca[:1], (3, -11.5, -8), (-7, 14, 0))
    pose(ca[1:], (-3, -9.8, -12), (-7, -10, 0))
    o = m + s + ca
    TR = (((0, 0, 12), (0, 0, 0), .92), ((0, 0, 0), (0, 30, -12), 1.0), ((2, 0, 1), (0, 0, 0), 1.0))
    tr(o, *TR)
    vue(52, 32, 2)
    c = pt((3, -14, -2), *TR)

    def av(T):
        halo(T, c, .5, (.9, .30, .22), .45, 1.6)

    def ap(T):
        halo(T, c, .28, (1.4, .55, .35), .22, 1.5)
        etoile(T, pt((-7.5, -15, 7), *TR), .15, (2.6, 2.0, 1.5), .85, 12)
    signe_("mauvaise_foi", o, "lin", 19, (0, 0), av=av, ap=ap, expo=1.55)


@cle("herboriste")
def herboriste():
    """Une fleur bleue lumineuse dans un mortier."""
    base()
    pierre_("roc", (.235, .235, .250), hi=1.5, relief=.6)
    bois("wood", (.230, .130, .070), hi=1.9)
    nacre("nacre", 2.2, .5)
    mk("dedans", (.030, .055, .040), .9)
    lumi("coeur_f", (1.0, .92, .55), 4.0)
    p = [(.01, -34), (19, -34), (20.5, -32.5), (19.5, -30), (14, -27), (13, -24), (17, -20), (26, -11), (30.5, 0), (32.5, 7), (33.0, 9.5), (31.5, 11), (29.0, 10), (26, 1), (19, -9), (.01, -13)]
    b = lathe(p, 120, M["roc"])
    b = displace_(b, .7, 6, 2)
    V = getV(b)
    a = np.arctan2(V[:, 0], -V[:, 1])
    r = np.hypot(V[:, 0], V[:, 1])
    V[:, :2] *= (1 - .030 * (np.abs(np.sin(a * 9)) < .22) * (np.abs(V[:, 2] + 9) < 9) * (r > 16))[:, None]
    V[:, 1] -= 9 * np.exp(-(a / .20) ** 2) * sstep(2, 9, V[:, 2]) * (r > 24)                         # le bec
    setV(b, V)
    o = [b, place(lathe([(.01, 0), (26, 0)], 60, M["dedans"]), (0, 0, 2))]
    o += pose([displace_(H.limb([(0, 0, 0), (0, 0, 16), (0, 0, 40), (0, 0, 60)], [6.4, 5.0, 3.8, 5.0], "wood", 18, 50, .4), .3, 5, 2)], (11, 9, 0), (10, 32, 0))
    B0, B1, B2 = np.array((.010, .060, .34)), np.array((.030, .28, .95)), np.array((.45, .88, 1.0))
    f, g = [], rg(5)
    for rang_, (n, l, w, el) in enumerate(((7, 29, 9.5, 24), (6, 22, 8.0, 48), (5, 14, 5.5, 68))):
        for i in range(n):
            aa = (i + .5 * rang_) / n * 2 * PI + g.normal() * .05
            e = math.radians(el + g.normal() * 3)
            d = V3(math.cos(aa), math.sin(aa), 0)
            P = [d * 2, d * l * .35 * math.cos(e) + V3(0, 0, l * .30 * math.sin(e) + 3), d * l * .75 * math.cos(e) + V3(0, 0, l * .72 * math.sin(e) + 3), d * l * 1.0 * math.cos(e * .8) + V3(0, 0, l * .80 * math.sin(e) + 1)]
            f.append(ruban(P, [2.0, w * .7, w, w * .85, .2], "nacre", (B0, B1, B2), .30, .06, 30, 11, .5, i, (.05, .30), .28, ax=(-d[1], d[0], 0)))
    for i in range(16):
        aa = g.uniform(0, 2 * PI)
        d = V3(math.cos(aa) * .4, math.sin(aa) * .4, 1)
        f.append(tu([(0, 0, 3), d * 9, d * 15 + g.normal(size=3)], [.35, .35, .3], 6, "wood", 8))
        f.append(H.blob(tuple(d * 15 + (0, 0, 0)), 1.2, "coeur_f", sub=2))
    f.append(H.blob((0, 0, 4), 3.6, "coeur_f", sub=3))
    TF = (((0, 0, 0), (52, 0, 0), 1.0), ((-7, -8, 21), (0, -10, 0), 1.06))
    tr(f, *TF)
    v_ = []
    for x, l, c in ((-24, 22, -40), (16, 20, 34), (-2, 18, -8)):                  # feuilles
        q = feuille_v(l + 6, 6, (.035, .150, .075), 3)
        v_.append(place(q, (x * .7, -16, 8), (30, c, 0)))
    o += f + v_
    TR = (((0, 0, -3), (0, 0, 0), 1.0), ((0, 0, 0), (0, 5, 0), 1.0))
    tr(o, *TR)
    vue(52, 32, 16)
    c = pt((-7, -12, 26), *TR)
    point(tuple(place_pts(np.array([(-8., -20, 34)]), *TR)[0]), (.25, .60, 1), 22, 6)

    def av(T):
        au_sol(-.72, .7, .12, .7)(T)
        halo(T, c, .70, (.10, .42, 1.2), .75, 1.6)
        rayons(T, c, (.4, .95, 1.9), .45, 5, 6, .95)

    def ap(T):
        halo(T, c, .34, (.25, .75, 1.7), .45, 1.5)
        poussiere(T, 26, (.9, 1.7, 2.6), 6, (-.8, .7, -.1, 1), (.006, .018))
        etoile(T, c + (-.02, .02), .13, (2.0, 2.2, 2.4), .55, 0)
    signe_("herboriste", o, "lin", 20, tuple(c), av=av, ap=ap, expo=1.40)


@cle("poussiere")
def poussiere_():
    """Une main de poussiere qui sort du sol."""
    base()
    matiere("poudre", (.430, .345, .245), .95, lo=.55, hi=1.45, ech=.22, grain=.7, relief=1.0, ech_r=.9, clair=(.95, .84, .64), sombre=(.055, .040, .038), ao=6)
    matiere("terre", (.105, .100, .110), .95, lo=.5, hi=1.7, ech=.16, grain=.7, relief=1.0, ech_r=.6, sombre=(.012, .012, .018), ao=8)
    m, H_ = main_(((16, 34, 34), (8, 36, 36), (12, 38, 34), (22, 36, 32)), [(8, -2, -8), (19, -7, -4), (27, -13, 4), (29, -20, 11)], 1.7, "poudre", "brut", poignet=-46, bruit_=1.5, faces=90000)
    g = rg(4)
    V, N = getV(m[0]).astype(float), getN(m[0])
    i = g.integers(0, len(V), 2600)
    k = g.random(len(i)) ** 2
    vent = V3(.55, .1, .55)
    Q = V[i] + N[i] * .3 + vent * (k * 26)[:, None] + g.normal(size=(len(i), 3)) * (k * 5)[:, None]
    m.append(grains(Q, g.uniform(.25, 1.1, len(i)) * (1 - .4 * k), "poudre", 3))
    TM = (((0, 0, 0), (0, 0, 8), 1.0), ((0, 0, 0), (0, -9, 0), 1.0), ((0, 0, 2), (0, 0, 0), 1.0))
    tr(m, *TM)
    s = place(tas(62, 15, 5, "terre", .3, 3.2), (0, 4, -49))
    c = cailloux(34, (0, -4, -38), 40, 4.2, 6, "terre")
    o = m + [s] + (c if isinstance(c, list) else [c])
    vue(52, 32, 9)

    def av(T):
        poudre_(T, 1.1 * np.exp(-((X - .10) / .85) ** 2 - ((Y + .52) / .36) ** 2), (.34, .29, .23), 5, 1.8, .85)
        poudre_(T, .9 * np.exp(-((X - .62) / .40) ** 2 - ((Y - .45) / .38) ** 2), (.32, .28, .24), 9, 2.2, .7)

    def ap(T):
        poudre_(T, 1.0 * np.exp(-((X + .02) / 1.0) ** 2 - ((Y + .92) / .26) ** 2) + .6 * np.exp(-((X - .05) / .34) ** 2 - ((Y + .54) / .18) ** 2), (.58, .49, .37), 11, 2.2, .85)
        etincelles(T, 40, (.15, .1), .9, (1, .84, .58), 4, 42, .5, .0045, .03, 1.3, .1)
    signe_("poussiere", o, "lin", 21, (0, .1), av=av, ap=ap, expo=1.45, omb=(-50, .35))


@cle("encre")
def encre():
    """Une goutte d'encre qui ronge une plaque d'armure."""
    base()
    ferre("fer_", (.330, .350, .410), .28, clair=(.98, 1.0, 1.0), ao=5, rayures=.5)
    laiton("laiton", (.520, .280, .085), .3)
    matiere("noir_e", (.006, .006, .014), .06, lo=.6, hi=2.0, clair=(.05, .06, .12), sombre=(.001, .001, .003), vernis=1.0, relief=.0, ao=5, arete=.2)
    lumi("bord", (.40, .24, 1.0), 1.6)
    pts = [(-37, 39), (-12, 45), (12, 45), (37, 39), (41, 18), (36, -10), (22, -34), (0, -50), (-22, -34), (-36, -10), (-41, 18)]
    P = lisse2(pts, 120, True)
    v = Vol((-46, -26, -56), (46, 14, 52), .6)
    d = poly(v, P)
    bomb = -17 * (1 - (v.X / 52) ** 2) * (1 - ((v.Z - 2) / 80) ** 2) - 3.0 * np.exp(-(v.X / 2.6) ** 2)
    S_ = B(v, v.Y - bomb)
    C = [((3, 6), 14), ((-9, 13), 8), ((13, -4), 9), ((-3, -9), 7), ((16, 14), 5.5), ((-14, -1), 4.5), ((20, -15), 3.2), ((-19, 20), 3.0)]
    q = np.min([np.sqrt((v.X - c[0]) ** 2 + (v.Z - c[1]) ** 2) - r for c, r in C], axis=0)
    q = q + 1.8 * bruit_v(v, 6, 1, 5, 4)
    D = np.maximum(np.maximum(np.abs(S_) - 1.5, d), -q)
    o = [v.mesh((D + bruit_v(v, 12, .5, 2)).astype(np.float32), M["fer_"], 90000)]
    o.append(v.mesh(np.maximum(np.maximum(np.abs(S_ + .6) - 1.8, np.abs(d + 2.6) - 2.0), -q).astype(np.float32), M["laiton"], 20000))
    o.append(v.mesh(np.maximum(np.maximum(np.abs(S_ + .5) - 1.3, np.abs(q - .5) - .8), d).astype(np.float32), M["bord"], 14000))      # le metal fond au bord
    for x, z in ((-29, 33), (0, 38), (29, 33), (-32, 4), (32, 4), (-16, -30), (16, -30)):
        y = float(-17 * (1 - (x / 52) ** 2) * (1 - ((z - 2) / 80) ** 2))
        o.append(boulon((x, y - 1.5, z), 2.6, "laiton", (x * .012, -1, z * .006)))
    w = Vol((-34, -44, -62), (36, 6, 44), .6)               # l'encre
    for (x, z), r in C:
        w.add(ell((x, -15 + abs(x) * .16, z), (r * .86, 6.0, r * .86)), 5)
    for a, r in (([(3, -19, 6), (4, -23, -8), (4, -22, -24), (5, -20, -36)], (7, 5, 3.4, 2.6)), ([(13, -17, -4), (15, -19, -16), (15, -17, -25)], (5, 3.4, 2.2)), ([(-9, -17, 10), (-12, -19, -4), (-12, -18, -14)], (4.6, 3.0, 1.8))):
        w.add(limb(a, r, 22), 4)
    w.add(ell((5, -20, -38), (5.4, 5.0, 6.6)), 4)
    w.add(ell((15, -17, -27), 3.4), 3)
    w.add(ell((3, -21, 9), (13, 10, 12)), 6)
    o.append(w.mesh(w.D + bruit_v(w, 9, .7, 4), M["noir_e"], 50000))
    o.append(place(goutte_(4.4, 14, "noir_e"), (5, -22, -56)))
    TR = (((0, 0, 3), (0, 0, 0), 1.0), ((0, 0, 0), (0, 12, 14), .98))
    tr(o, *TR)
    vue(52, 32, 3)
    c = pt((3, -20, 5), *TR)

    def av(T):
        halo(T, c, .55, (.35, .22, .90), .4, 1.7)

    def ap(T):
        poudre_(T, .8 * np.exp(-((X - c[0] - .02) / .32) ** 2 - ((Y - c[1] - .30) / .28) ** 2), (.09, .07, .20), 5, 2.4, .55)
        halo(T, c, .34, (.45, .28, 1.3), .22, 1.5)
        etincelles(T, 18, c, .55, (.62, .45, 1), 5, 90, .9, .005, .03, 1.8, .2)
        etoile(T, pt((-1, -31, 15), *TR), .08, (2.0, 2.1, 2.6), .7, 0, .12)
    signe_("encre", o, "lin", 22, (0, .05), av=av, ap=ap, expo=1.40)


@cle("sablier")
def sablier_():
    """Un sablier fendu dont le sable remonte."""
    base()
    bois("wood", (.150, .090, .062), hi=2.1)
    laiton("laiton", (.540, .300, .090), .28)
    verre("vitre", (.88, .95, 1), 1.0)
    matiere("sable", (.86, .60, .24), .8, lo=.6, hi=1.3, ech=.4, grain=.7, relief=.8, ech_r=1.4, emis=.30, clair=(1, .88, .5), sombre=(.30, .15, .04))
    mk("bord", (.75, .92, 1.0), .1, emis=.9)
    H0 = 34
    z = np.linspace(-1, 1, 160)
    prof = lambda t: 2.6 + 18.5 * np.clip(np.sin(np.clip(np.abs(t), 0, 1) ** .72 * PI * .90), 0, 1) ** .85
    o, vt = [], lathe([(prof(t), t * H0) for t in z], 100, M["vitre"], cap=False)
    for s in (1, -1):
        o.append(place(lathe([(.01, 0), (24, 0), (26.5, 1.4), (26.5, 4.2), (24.5, 5.2), (25.5, 7.2), (22, 9), (.01, 9)], 72, M["wood"]), (0, 0, s * (H0 - 1)), (0 if s > 0 else 180, 0, 0)))
        o.append(place(rond(25.4, 1.0, "laiton", (0, 0, 0), (0, 0, 0)), (0, 0, s * (H0 + 3.6))))
        o.append(boulon((0, 0, s * (H0 + 8)), 4.5, "laiton", (0, 0, s)))
    for i in range(4):
        a = i * PI / 2 + .62
        c = V3(math.cos(a), math.sin(a), 0) * 23
        o.append(tu([c + (0, 0, -H0), c * .96 + (0, 0, -H0 * .6), c + (0, 0, 0), c * .96 + (0, 0, H0 * .6), c + (0, 0, H0)], [1.6, 2.2, 1.5, 2.2, 1.6], 12, "wood", 40))
        for k in (-.6, 0, .6):
            o.append(place(rond(2.4, .6, "laiton", (0, 0, 0), (0, 0, 0)), tuple(c * (.96 if k else 1) + (0, 0, H0 * k))))
    # le sable : il s'amasse contre le plafond, et remonte en filet
    R = lambda q: float(prof(q)) - 1.0
    haut_ = [(.01, 9)] + [(R(q) * k, q * H0) for q, k in ((.40, .55), (.46, .86), (.52, 1), (.65, 1), (.8, 1), (.94, 1))] + [(.01, H0 - 1.5)]
    o.append(displace_(lathe(haut_, 70, M["sable"]), .5, 4, 2))
    o.append(displace_(lathe([(.01, -H0 + 1.5), (R(.94), -H0 + 1.5), (R(.86), -H0 * .86), (R(.80) * .8, -H0 * .80), (.01, -H0 * .62)], 70, M["sable"]), .5, 4, 5))
    g = rg(5)
    u = np.linspace(0, 1, 200)
    o.append(tu(np.c_[.5 * np.sin(u * 20), .5 * np.cos(u * 17), -H0 * .66 + u * (H0 * .66 + 10)], 1.0 + .35 * np.sin(u * 50), 8, "sable"))
    k = 260
    q = g.random(k)
    o.append(grains(np.c_[g.normal(size=k) * (1.0 + 4 * q ** 2), g.normal(size=k) * (1.0 + 4 * q ** 2), -20 + 40 * q], g.uniform(.3, .8, k), "sable", 3))
    # la felure, et le sable qui s'echappe vers le haut
    F = [(-13.5, -17), (-9, -13), (-11, -8), (-5.5, -5), (-7, 0)], [(-9, -13), (-3, -15), (-1, -20)], [(-11, -8), (-15, -6)]
    for L in F:
        P = []
        for a, b in zip(L, L[1:]):
            P += [np.array(a) + (np.array(b) - a) * t for t in np.linspace(0, 1, 6)[:-1]]
        P = np.array(P + [L[-1]], float)
        r = np.array([prof(p[1] / H0) for p in P]) + .3
        y = -np.sqrt(np.maximum(r ** 2 - P[:, 0] ** 2, .1))
        o.append(tu(np.c_[P[:, 0], y, P[:, 1]], [.3, .75, .6, .2], 6, "bord"))
    q = g.random(150)
    fuite = np.c_[-9 - 20 * q + 3 * np.sin(q * 9) + g.normal(size=150) * (1 + 4 * q), -15 - 6 * q + g.normal(size=150) * 2, -11 + 44 * q ** 1.4 + g.normal(size=150) * 2.5]
    o.append(grains(fuite, g.uniform(.35, 1.2, 150), "sable", 7))
    TR = (((0, 0, 0), (0, 0, 20), 1.0), ((2, 0, 0), (0, 15, 0), .98))
    fuite = place_pts(place_pts(fuite, ((0, 0, 0), (0, 0, 0), 1.0)), *TR)
    tr(o + [vt], *TR)
    vue(52, 32, 8)
    o.append(vt)
    c = pt((0, 0, 0), *TR)
    point(tuple(V3(0, -34, 14)), (1, .72, .35), 9, 6)

    def av(T):
        halo(T, c, .62, (1.0, .66, .25), .35, 1.7)

    def ap(T):
        P = [proj(fuite[np.abs(q - k).argmin()][None])[0] for k in (0, .3, .6, 1)]
        filet_(T, P, [.012, .030, .045, .02], (1.3, .85, .35), .45, 1.2)
        halo(T, c + (.02, .10), .30, (1.4, .85, .30), .28, 1.6)
        etoile(T, P[0] + (.01, .0), .13, (2.2, 2.4, 2.6), .8, 25)
        etincelles(T, 26, P[2], .55, (1, .80, .38), 5, 95, .5, .005, .03, 2.0, .05)
    signe_("sablier", o, "lin", 23, tuple(c), av=av, ap=ap, expo=1.45, vrai=True)


@cle("aiguisage")
def aiguisage():
    """Une lame posee sur une meule mouillee, une etincelle."""
    base()
    pierre_("gres", (.300, .285, .270), hi=1.4, relief=.9, ech_r=.8)
    matiere("mouille", (.105, .115, .135), .10, lo=.6, hi=1.6, vernis=1.0, relief=.35, ech_r=.8, clair=(.50, .58, .68), ao=6)
    acier("acier", (.50, .53, .60), .14, lo=.55, hi=1.7)
    acier("fil_l", (.86, .90, .98), .08, lo=.8, hi=1.3)
    ferre("fer_", (.12, .125, .15), .36)
    cuir("gaine", (.075, .046, .038), hi=2.4)
    laiton("laiton", (.52, .28, .085), .28)
    v = Vol((-36, -12, -36), (36, 12, 36), .55)
    r = np.sqrt(v.X ** 2 + v.Z ** 2)
    a = np.arctan2(v.Z, v.X)
    D = smax(r - 33 + .5 * np.sin(a * 5), np.abs(v.Y) - 9.5, 1.4) + bruit_v(v, 6, .9, 4, 4)
    w = np.maximum(smax(r - 33.5, -(r - 26), .5), 0) * 0
    o = [v.mesh(np.maximum(D, -(np.maximum(r - 5.5, np.abs(v.Y) - 12))).astype(np.float32), M["gres"], 60000)]
    o.append(v.mesh(np.maximum(D - .35, 26.5 + 1.4 * np.sin(a * 11) - r).astype(np.float32), M["mouille"], 40000))      # la bande mouillee
    o.append(place(lathe([(.01, -14), (4.6, -14), (4.8, 14), (.01, 14)], 24, M["fer_"]), (0, 0, 0), (90, 0, 0)))
    o.append(place(lathe([(4, 0), (11, 0), (11.5, 1.5), (9, 3.2), (4, 3.6)], 6, M["fer_"], smooth=False), (0, -9.6, 0), (90, 0, 0)))
    pose(o, (0, 0, 0), (0, 0, 24))
    pose(o, (-9, 6, -17), (0, 0, 0))
    l, P, N, aa, bb = lamx([(-52, 0), (-20, 1.5), (14, 1.5), (40, -2.5), (57, -8.5)], [6.4, 7.0, 7.4, 6.4, .3], [5.0, 5.0, 5.0, 4.0, .3], [2.0, 2.0, 1.8, 1.2, .1], "acier")
    b = [l]
    b.append(tu(np.c_[P[2:-1, 0], 0 * P[2:-1, 0], P[2:-1, 1]] + np.c_[N[2:-1, 0] * aa[2:-1], 0 * aa[2:-1], N[2:-1, 1] * aa[2:-1]], .55, 6, "fil_l"))
    b.append(place(manche(-20, 0, 3.4, "gaine"), (-54, 0, 0), (0, 90, 0)))
    b.append(tu([(-54, 0, -11), (-53, 0, 0), (-54, 0, 11)], [2.0, 2.8, 2.0], 12, "laiton", 20))
    b.append(H.blob((-76, 0, 0), 4.6, "laiton", sub=3))
    TB = (((6, 0, 0), (58, 0, 0), 1.0), ((0, 0, 0), (0, -25, 0), 1.0), ((9, -8, 21), (0, 0, 0), 1.0))
    tr(b, *TB)
    o += b
    g = rg(4)
    vue(50, 32, 10)
    c = pt((0, -16, 15))
    point((1, -20, 18), (1, .62, .25), 9, 3)

    def av(T):
        arc(T, pt((-9, 6, -17)), .74, 40, 150, .05, (.60, .85, 1.2), 1.0, 0, 3, .45, .5, .3)

    def ap(T):
        etincelles(T, 46, c, 1.05, FEU, 5, 38, .33, .0075, .085, 2.6, .05)
        halo(T, c, .26, (1.8, .85, .22), .75, 1.5)
        etoile(T, c, .36, (2.8, 2.0, 1.1), 1.0, 18, .08)
        for i in range(26):                                 # l'eau giclee
            q = c + np.array((-.10, -.05)) + np.array((g.normal() * .28 - .12, g.normal() * .16 - .10))
            rr = g.uniform(.006, .017)
            halo(T, q, rr, (1.2, 1.7, 2.2), g.uniform(.5, 1.2), 2.4)
    signe_("aiguisage", o, "lin", 24, (.05, .0), av=av, ap=ap, expo=1.50, omb=(-60, .3))


@cle("bouton")
def bouton():
    """Un bouton de nacre geant retenu par un seul fil."""
    base()
    nacre("nacre", 1.0, .16)
    nacre("toile", 1.0, .9)
    matiere("rouge", (.80, .68, .46), .6, lo=.55, hi=1.35, clair=(1, .92, .74), sombre=(.22, .14, .07), ao=3)
    mk("trou", (.010, .012, .020), .9)

    def coul(x, z):
        k = np.sin((x + z) * 1.1) * .5 + .5
        return np.array((.055, .085, .155)) * (.75 + .6 * k)[:, None]
    t, A_, bords = toile_fendue([(-20, 58), (-12, 52), (-4, 58)], .1, coul, 150, 150, bout=4, leve=0, onde=3.0, seed=8, vide=False)
    pose([t], (0, 22, 0))
    b, C = bouton_(33, 5.2, "nacre")
    V, N = getV(b).astype(float), getN(b)
    x, z = V[:, 0], V[:, 2]
    r = np.hypot(x, z)
    f = bruit(x / 15 + 2, z / 15, 4, 3) * 2.4 + r / 26 + N[:, 0] * .9 + N[:, 2] * .5
    H1 = np.stack([.60 + .13 * np.sin(f * 4.2), .61 + .09 * np.sin(f * 4.2 + 2.1), .68 + .10 * np.sin(f * 4.2 + 4.0)], 1)
    c = H1 * (.86 + .20 * np.sin(r * 1.3 + 2 * bruit(x / 9, z / 9, 2, 5)))[:, None]
    peint_(b, c, .05)
    TB = (((0, 0, 0), (14, 0, -26), 1.0), ((0, 0, 0), (0, 14, 0), 1.0), ((4, -10, -9), (0, 0, 0), 1.0))
    tr([b], *TB)
    q = lambda i, y: tuple(place_pts(np.array([(C[i][0], y, C[i][1])], float), *TB)[0])
    o = [t, b]
    o += corde([(-7, 24, 43), (-7, 10, 40), (-6, -2, 32), (-3, -14, 16), q(1, -9), q(1, 0), q(1, 7), q(0, 7), q(0, -2), q(0, -9), tuple(V3(*q(0, -12)) + (6, -3, -6)), tuple(V3(*q(0, -12)) + (11, -4, -20)), tuple(V3(*q(0, -12)) + (7, -3, -34))], 1.55, "rouge", 3, 5)
    for (x, z), a in (((-26, 48), 20), ((-19, 44), -30), ((8, 50), 40), ((14, 45), -15)):        # les autres fils, casses
        o.append(tu([(x, 24, z), (x, 15, z + 1), (x + 6 * math.sin(math.radians(a)), 11, z - 5), (x + 11 * math.sin(math.radians(a)), 12, z - 12)], [1.2, 1.2, 1.1, .4], 8, "rouge", 20))
    vue(50, 32, 0)

    def ap(T):
        c_ = pt((0, -6, 0), *TB)
        for p, r_, k in (((-13, -8, 17), .20, .95), ((17, -8, -13), .12, .6)):
            etoile(T, pt(p, *TB), r_, (2.4, 2.5, 2.7), k, 10)
        halo(T, c_, .52, (.65, .78, 1.0), .18, 1.8)
    signe_("bouton", o, "lin", 25, (0, -.05), ap=ap, expo=1.30, omb=(-60, .38), lum=dict(g=(.9, .6, 1), d=(.5, .9, 1)))


# ================================================================== Broderies de soie
@cle("coeur_de_geant")
def coeur_de_geant():
    """Un gros coeur de pierre moussue qui bat."""
    base()
    pierre_("roc", (.215, .185, .160), patine=(.120, .190, .030), seuil=.60, relief=.9)
    lumi("sang", (1.0, .46, .10), 4.0)
    dore("cui", (.55, .22, .080), .30, patine=(.05, .22, .15), seuil=.35)
    pts = AXE(coeur_2d(1.0, 90), float)
    pts = (pts - (pts.min(0) + pts.max(0)) / 2) / np.abs(pts - pts.mean(0)).max() * 40
    pts = pts * (1.0, 1.02)
    P = pts
    v = Vol((P[:, 0].min() - 5, -26, P[:, 1].min() - 5), (P[:, 0].max() + 5, 26, P[:, 1].max() + 14), .7)
    d = poly(v, P)
    q = np.maximum(-d, 0)
    e = 21 * np.sqrt(np.clip(1 - (1 - np.clip(q / 24, 0, 1)) ** 2.2, 0, 1)) + 1.5
    D = (np.maximum(d, np.abs(v.Y) - e)).astype(np.float32) * .8
    v.D = np.broadcast_to(D, v.n).astype(np.float32).copy()
    for a, r in (([(-9, 3, 20), (-10, 4, 34), (-19, 2, 44)], (9, 7.5, 7)), ([(8, 4, 20), (9, 2, 37), (19, 0, 45)], (8, 6.5, 6)), ([(0, 8, 18), (1, 8, 40)], (7, 6))):      # gros vaisseaux casses
        v.add(limb(a, r, 20), 5)
    g = rg(4)
    D = v.D + bruit_v(v, 15, 3.4, 3, 2) + bruit_v(v, 6, 1.5, 9, 3) + bruit_v(v, 2.6, .5, 7, 2)
    F = [[(-3, 23), (2, 14), (-5, 6), (3, -3), (-2, -12), (4, -22), (1, -34)], [(3, -3), (12, 2), (17, 10), (27, 12)], [(-5, 6), (-15, 4), (-22, 10), (-32, 9)], [(-2, -12), (-12, -13), (-18, -20)], [(17, 10), (19, 20)]]
    S_ = [lisse2(f, 46) for f in F]
    cr = np.min([dist2(v, s) for s in S_], axis=0)
    w = np.maximum(1.9 - np.abs(v.Z + 2) * .012, .8)
    D = np.maximum(D, -np.maximum(cr - w * (.55 + .45 * np.clip((-v.Y - 4) / 12, 0, 1)), v.Y + 2)).astype(np.float32)
    o = [v.mesh(D, M["roc"], 110000)]
    o.append(v.mesh(np.maximum(v.D + 4.5, v.Y + 1).astype(np.float32), M["sang"], 9000))
    V = getV(o[0]).astype(float)
    N = getN(o[0])
    i = np.where((N[:, 2] > .35) & (N[:, 1] < .5) & (V[:, 2] > -12))[0]
    i = i[g.integers(0, len(i), 2600)]
    m = bruit(V[i, 0] / 9, V[i, 2] / 9, 3, 5)
    i = i[m > .02]
    nacre("mousse", 1.0, .9)
    L_ = []
    for k in i:                                             # mousse : brins courts
        c = np.array((.16, .26, .040)) * g.uniform(.5, 1.5)
        L_.append(([V[k] - N[k] * .5, V[k] + N[k] * g.uniform(1.2, 2.8) + g.normal(size=3) * .7], .55, c * .5, c * 1.7))
    o.append(brins(L_, "mousse", 3, 5, .3, .2, 3))
    TR = (((0, 0, -3), (0, -8, 12), 1.0), ((0, 0, -1), (0, 0, 0), .94))
    tr(o, *TR)
    vue(52, 32, 6)
    for p, k in (((0, -15, 4), 9), ((14, -14, 6), 5), ((-16, -14, 6), 5), ((0, -13, -20), 5)):
        point(tuple(place_pts(np.array([p], float), *TR)[0] + (0, -5, 0)), (1, .45, .12), k, 2)

    def av(T):
        for r, k in ((1.12, .10), (.94, .20)):              # le battement
            anneau(T, (0, .02), r, .030, (1, .46, .12), .96, k, 5, .5)
        halo(T, (0, 0), .80, (1.3, .48, .10), .55, 2.0)

    def ap(T):
        c = pt((-1, -16, 3), *TR)
        halo(T, c, .42, (1.5, .55, .12), .55, 1.5)
        etincelles(T, 26, c, 1.0, FEU, 5, 80, 1.0, .0055, .035, 2.0, .25)
    signe_("coeur_de_geant", o, "soie", 5, (0, .02), av=av, ap=ap, expo=1.55, detail=1.3, omb=(-60, .3))


@cle("double_couture")
def double_couture():
    """Deux aiguilles croisees qui cousent le meme point."""
    base()
    nacre("toile", 1.0, .55)
    dore("or_", (.86, .52, .16), .16)
    acier("acier", (.52, .54, .60), .14, lo=.5, hi=1.7)
    matiere("rouge", (.66, .040, .030), .40, lo=.5, hi=1.6, clair=(1, .42, .30), sombre=(.09, .004, .004), ao=3, emis=.12)
    lumi("filor", (1.0, .62, .16), 2.2)
    lumi("eclat_p", (1.0, .80, .40), 6.0)

    def coul(x, z):
        u, w = np.abs((x / 15) % 1 - .5) * 2, np.abs((z / 15) % 1 - .5) * 2
        c = np.zeros((len(x), 3)) + (.215, .060, .030)
        c[np.abs(u + w - 1) < .12] = (.42, .15, .045)
        return c
    t, A_, b_ = toile_fendue([(-70, -24), (-30, -13), (0, -8), (30, -13), (70, -24)], 1.3, coul, 160, 160, bout=5, leve=2.0, onde=5.0, seed=5)
    pose([t], (0, 14, 0))
    o = [t]
    for i, x in enumerate(np.linspace(-62, 62, 14)):        # la couture deja faite, en croix, deux fils
        if abs(x) < 9:
            continue
        z = float(np.interp(x, A_[:, 0], A_[:, 1]))
        o.append(tu([(x - 3.4, 13, z - 5), (x, 7.0, z), (x + 3.4, 13, z + 5)], 1.15, 8, "filor", 14))
        o.append(tu([(x + 3.4, 13, z - 5), (x, 8.2, z), (x - 3.4, 13, z + 5)], 1.15, 8, "rouge", 14))
    a, b = aiguille(96, 3.3, "or_", 25, .5, 1.9), aiguille(96, 3.3, "acier", 25, .5, 1.9)
    for q in (a, b):
        pose(q, (0, 0, -78), (0, 0, 0))
        pose(q, (0, 0, 0), (180, 0, 0))                     # chas en haut, pointe en bas (z = -18)
    TA, TB = (((0, 0, -8), (0, 0, 0), 1.0), ((0, 0, 0), (-9, -36, 0), 1.0), ((0, -3, -6), (0, 0, 0), 1)), (((0, 0, -8), (0, 0, 0), 1.0), ((0, 0, 0), (-14, 36, 0), 1.0), ((0, -8, -6), (0, 0, 0), 1))
    tr(a, *TA)
    tr(b, *TB)
    ca, cb = place_pts(np.array([(0., 0, 66)]), *TA)[0], place_pts(np.array([(0., 0, 66)]), *TB)[0]
    o += a + b
    o += corde([tuple(ca + (0, 5, 0)), tuple(ca + (0, -5, 0)), tuple(ca + (-9, -4, -8)), (-44, -4, 22), (-52, -3, 2), (-36, -4, -6), (-22, 2, -4), (-8, 10, -7)], 1.35, "rouge", 2, 6)
    o += corde([tuple(cb + (0, 5, 0)), tuple(cb + (0, -5, 0)), tuple(cb + (9, -4, -8)), (46, -8, 20), (52, -6, -2), (36, -6, -8), (22, 0, -4), (8, 10, -7)], 1.35, "filor", 2, 6)
    vue(50, 32, 4)
    c = pt((0, 4, -9))
    point((0, -10, -10), (1, .66, .26), 10, 3)

    def ap(T):
        halo(T, c, .30, (1.6, .85, .25), .55, 1.5)
        etoile(T, c, .30, (2.6, 1.9, 1.0), .95, 0, .08)
        for p in (ca, cb):
            etoile(T, pt(tuple(p + (0, -4, 6))), .08, (2.6, 2.2, 1.6), .7, 0, .1)
        etincelles(T, 22, c, .7, (1, .75, .32), 5, None, .5, .0055, .035, 1.9, .2)
    signe_("double_couture", o, "soie", 31, (0, -.1), ap=ap, expo=1.6, omb=(-60, .35))


@cle("deux_ombres")
def deux_ombres():
    """Un personnage encapuchonne et son double d'ombre, dos a dos."""
    base()
    etoffe_("robe", (.460, .135, .045), .7, clair=(.95, .50, .22), sombre=(.050, .008, .004))
    matiere("noire", (.020, .012, .030), .5, lo=.5, hi=2.4, clair=(.34, .16, .34), sombre=(.002, .001, .004), ao=8, arete=.9)
    dore("or_", (.86, .50, .15), .24)
    mk("trou", (.006, .004, .004), .95)
    lumi("oeil", (1.0, .40, .10), 7.0)
    lumi("oeil2", (1.0, .86, .55), 6.0)
    o = []
    for s, m, e, li in ((-1, "robe", "oeil2", "or_"), (1, "noire", "oeil", None)):
        p, _ = encapuche(m, "trou", seed=3 + s, bas=38, plis_=10, vent=(0, 16), lisere=li)
        for x in (-3.4, 3.4):
            p.append(H.blob((x, -9.6, 154.5), (1.7, 1.0, 1.1), e, sub=2))
        if li:                                              # ceinture et agrafe
            p.append(place(rond(20.6, 1.5, "or_", (0, 0, 0), (0, 0, 0), ecr=.72), (0, 2.5, 92)))
            p.append(place(etoile8(6.0, 1.4, "or_", 900), (0, -17, 134)))
        for q in (1, -1):                                   # les manches, jointes devant
            p.append(displace_(H.limb([(q * 16, 0, 136), (q * 23, -8, 116), (q * 5, -19, 106)], [6.5, 8.5, 6.5], m, 18, 40, .3), .5, 5, 3))
        p.append(H.limb([(-9, -18.5, 106), (9, -18.5, 106)], [7.0, 7.0], m, 16, 16, .2))
        pose(p, (0, 0, -55), (0, 0, 0), .60)
        pose(p, (0, 0, 0), (0, 0, s * 44))
        o += pose(p, (s * 19, -2 * s, 0))
    TR = (((0, 0, 0), (0, 0, 0), .92),)
    tr(o, *TR)
    vue(52, 32, 4)

    def av(T):
        halo(T, (0, .25), .62, (1.3, .62, .18), .75, 1.8)
        rayons(T, (0, .25), (1.8, 1.0, .35), .55, 5, 6, 1.0)
        au_sol(-.90, .85, .10, .8)(T)

    def ap(T):
        g = rg(4)                                           # le double part en fumee noire
        d = np.exp(-((X - .52) / .30) ** 2 - ((Y + .62) / .40) ** 2) + .8 * np.exp(-((X - .80) / .22) ** 2 - ((Y + .10) / .40) ** 2)
        poudre_(T, d * .95, (.030, .014, .034), 5, 2.4, .85)
        etincelles(T, 20, (.55, -.3), .7, (1, .45, .14), 6, 70, .6, .005, .03, 1.7)
        for q, c in (((-23, -8, 38), (2.4, 1.9, 1.1)), ((23, -9, 38), (2.4, .9, .25))):
            halo(T, pt(q, *TR), .07, c, .5, 1.5)
    signe_("deux_ombres", o, "soie", 32, (0, .2), av=av, ap=ap, expo=1.6, omb=None)


@cle("tisserande")
def tisserande():
    """Une toile luisante tendue au ras du sol."""
    base()
    pierre_("roc", (.150, .110, .085), patine=(.060, .040, .020), seuil=.4)
    matiere("filor", (.86, .40, .060), .34, .6, lo=.6, hi=1.5, clair=(1, .84, .44), sombre=(.22, .050, .004), ao=3, emis=.42)
    lumi("perle", (1.0, .88, .55), 5.0)
    bois("wood", (.085, .046, .030))
    dore("or_", (.70, .40, .12), .3)
    o = sol(6, "roc", (15, 36, 60, 88), (5, 10, 15, 20), 13, 5, 3)
    g = rg(5)
    n = 13
    A_ = np.array([(i + g.uniform(-.18, .18)) / n * 2 * PI for i in range(n)])
    R = 50 * g.uniform(.88, 1.06, n)
    P = lambda i, r: V3(math.cos(A_[i % n]) * R[i % n] * r, math.sin(A_[i % n]) * R[i % n] * r, 14 - 7.5 * (1 - r) ** 1.0 + 2 * r)
    for i in range(n):
        e = P(i, 1.0)
        o.append(tu([P(i, 0), P(i, .5) - (0, 0, .8), e], [.95, .75, .85], 7, "filor", 24))
        d = e * (1, 1, 0) / np.linalg.norm(e[:2])
        o.append(displace_(H.limb([tuple(e + d * 1.5 + (0, 0, -16)), tuple(e + d * 2.5), tuple(e + d * 4.0 + (0, 0, 9))], [2.8, 2.4, 1.2], "wood", 12, 16, .3), .3, 3, i))     # piquets
        o.append(place(tours(2.4, 3, .7, "or_"), tuple(e + d * 2.3 - (0, 0, 2))))
    for k, r in enumerate(np.linspace(.10, .93, 10)):       # les tours, qui ploient entre deux rayons
        for i in range(n):
            a, b = P(i, r * (1 + .012 * (i % 3))), P(i + 1, r * (1 + .012 * ((i + 1) % 3)))
            m = (a + b) / 2 * (.965, .965, 1) - (0, 0, .9 + 1.4 * r)
            o.append(tu([a, m, b], .55 + .15 * (k % 2), 6, "filor", 9))
            if g.random() < .22:
                o.append(H.blob(tuple(m - (0, 0, 1.2)), g.uniform(1.0, 1.8), "perle", sub=2))
    TR = (((0, 0, -2), (0, 0, 8), 1.0),)
    tr(o, *TR)
    vue(50, 34, 33, 0, (0, 0, 4))
    c = pt((0, 0, 8), *TR)
    point((0, 0, 22), (1, .54, .16), 7, 14)

    def av(T):
        halo(T, (0, .5), .9, (1.0, .42, .10), .5, 1.7, .6)

    def ap(T):
        halo(T, c, .60, (1.3, .55, .10), .20, 1.7, .55)
        etoile(T, c, .26, (2.6, 1.9, .9), .8, 0, .07)
        for i in (1, 4, 7, 10):
            etoile(T, pt(tuple(P(i, .7)), *TR), .09, (2.6, 2.0, 1.1), .8, 0, .1)
        poussiere(T, 24, (2.2, 1.4, .5), 6, (-.9, .9, -.5, .7))
    signe_("tisserande", o, "soie", 33, (0, .3), av=av, ap=ap, expo=1.45, omb=(-70, .3), spp=48)


@cle("eventreur")
def eventreur():
    """Un decoud-vite courbe qui ouvre une cuirasse."""
    base()
    matiere("cuir_a", (.330, .345, .390), .26, .95, lo=.45, hi=1.6, clair=(1, .98, .94), sombre=(.014, .012, .016), ao=6, rayures=.5, relief=.25)
    dore("or_", (.80, .46, .13), .22)
    acier("acier", (.60, .62, .68), .12, lo=.6, hi=1.6)
    lave("vive", (.300, .050, .010), (1.0, .40, .08), .10, .22, 7.0)
    cuir("rouge", (.260, .022, .020), hi=2.2)
    lumi("filv", (1.0, .66, .26), 3.0)
    t, A_, bords = toile_fendue([(-44, 34), (-22, 22), (-3, 5), (8, -14), (12, -38)], 9.5, lambda x, z: np.ones((len(x), 3)), 108, 128, bout=5.5, leve=11, onde=1.6, seed=3, mat="cuir_a", ep=2.2)
    bomb = lambda x, z: 20 * (x / 54) ** 2 + 9 * (z / 60) ** 2 - 6 * np.exp(-(x / 4.5) ** 2)
    V = getV(t)
    V[:, 1] += bomb(V[:, 0], V[:, 2])
    d = np.maximum(np.abs(V[:, 0]) - (44 - .10 * (V[:, 2] - 10)), 0)
    setV(t, V)
    o = [t, tu(np.c_[A_[:, 0], 9 + bomb(A_[:, 0], A_[:, 1]), A_[:, 1]], [1, 8, 11, 8, 1], 14, "vive")]
    for x0 in (-1, 1):                                      # filets d'or et rivets
        z = np.linspace(-62, 62, 40)
        x = x0 * (39 - .0012 * (z + 20) ** 2)
        ok = np.ones(40, bool) if x0 > 0 else z < 20
        o.append(tu(np.c_[x[ok], bomb(x[ok], z[ok]) - 2.0, z[ok]], 1.5, 8, "or_"))
        for zz in np.linspace(-52, 52, 8):
            xx = x0 * (45 - .0012 * (zz + 20) ** 2)
            o.append(boulon((xx, float(bomb(xx, zz)) - 1.4, zz), 2.3, "or_", (x0 * .4, -1, 0)))
    # le decoud-vite : manche, fourche, dard courbe et perle rouge
    m = [lathe([(.01, -66), (3.6, -65), (5.4, -58), (4.6, -44), (5.8, -28), (5.0, -12), (3.6, -4), (.01, -3)], 40, M["rouge"])]
    for z in (-60, -30, -9, -4):
        m.append(bague(z, 5.4 if z != -4 else 4.8, 1.5, "or_"))
    m.append(H.limb([(0, 0, -5), (0, 0, 6), (1, 0, 12)], [2.7, 3.0, 3.0], "acier", 18, 20, 0))
    l, P, N, aa, bb = lamx([(1.5, 9), (5, 24), (4, 42), (-5, 58), (-17, 67)], [3.4, 4.0, 4.2, 3.4, .2], [2.8, 3.2, 3.4, 2.6, .2], [1.8, 1.9, 1.7, 1.2, .1], "acier")
    m.append(l)
    i = slice(2, 58)
    m.append(tu(np.c_[P[i, 0] - N[i, 0] * bb[i], 0 * P[i, 0], P[i, 1] - N[i, 1] * bb[i]], .55, 6, "filv"))
    m.append(H.limb([(1, 0, 10), (-6, 0, 17), (-10, 0, 27), (-9.5, 0, 34)], [2.7, 2.2, 1.8, 1.6], "acier", 14, 30, 0))
    m.append(H.blob((-9.4, 0, 36.5), 4.0, "or_", sub=4))
    TM = (((0, 0, 0), (0, 0, 0), .94), ((0, 0, 0), (24, 0, 0), 1.0), ((0, 0, 0), (0, -38, 0), 1.0), ((26, -20, -22), (0, 0, 0), 1.0))
    tr(m, *TM)
    o += m
    TR = (((0, 0, 0), (0, 0, 0), .98),)
    tr(o, *TR)
    vue(50, 32, 3)
    c = pt((-6, -10, 8), *TR)
    point((-6, -14, 8), (1, .46, .14), 12, 4)

    def ap(T):
        halo(T, c, .34, (1.6, .62, .14), .50, 1.5)
        etincelles(T, 34, c, .95, FEU, 5, 140, .8, .006, .05, 2.3, .1)
        etoile(T, c + (-.04, .06), .20, (2.6, 1.8, .9), .85, 24, .08)
    signe_("eventreur", o, "soie", 34, (0, 0), ap=ap, expo=1.6, omb=(-60, .3))


@cle("dernier_mot")
def dernier_mot():
    """Un crane de tissu d'ou sort une lumiere qui deborde."""
    base()
    etoffe_("lin_c", (.400, .250, .130), .85, clair=(.92, .68, .40), sombre=(.075, .028, .010), relief=.5, ech_r=2.2)
    etoffe_("piece", (.300, .050, .035), .8, clair=(.75, .26, .16))
    mk("fil", (.090, .030, .018), .6)
    lumi("feu_i", (1.0, .60, .16), 9.0)
    c_ = crane_hd("lin_c", 3.5, 1.35)
    o = [c_, H.blob((0, 3, 6), (18, 22, 18), "feu_i", sub=4), H.blob((0, -14, -30), (9, 9, 12), "feu_i", sub=4), H.blob((-10.6, -22, -2), (6, 4, 5), "feu_i", sub=3), H.blob((10.6, -22, -2), (6, 4, 5), "feu_i", sub=3)]
    S1 = colle(c_, [(x, 0, z) for x, z in lisse2([(-2, 45), (1, 34), (-1, 22), (1, 12), (0, 6)], 40)], (0, -1, .15), .3)
    S2 = colle(c_, [(x, 0, z) for x, z in lisse2([(-24, 24), (-14, 27), (-1, 24)], 30)], (0, -1, .1), .3)
    for S_, p in ((S1, 3), (S2, 3)):
        o.append(tu(S_, .5, 6, "fil"))
        o += couture(S_, 3.0, "fil", .75, p, 1.0)
    # une piece cousue sur le front, a droite
    n = 26
    a, b = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, n), indexing="ij")
    Q = np.stack([7 + 13 * a + 2 * b, 0 * a, 17 + 13 * b - 3 * a], -1).reshape(-1, 3)
    G = colle(c_, Q, (.25, -1, .25), .7).reshape(n, n, 3)
    o.append(tisse(G, "piece", False, 1.0))
    bord = np.concatenate([G[0], G[:, -1], G[-1][::-1], G[:, 0][::-1]])
    o += couture(bord, 1.9, "fil", .55, 6, .9)
    for s in (1, -1):                                       # la bouche etait cousue : les fils ont lache
        for i in range(4):
            x = s * (2.5 + i * 3.6)
            z = -23 - .02 * x * x
            y = -29 + .09 * x * x
            o.append(tu([(x, y + 2, z + 3), (x, y - 1.5, z + 1), (x + s * .8, y - 2.4, z - 3), (x + s * 1.6, y - 1.0, z - 5.5 - (i % 2) * 2)], [.8, .8, .7, .3], 7, "fil", 16))
    TR = (((0, 0, 4), (0, 0, 0), .97), ((0, 0, 0), (-4, 0, 24), 1.0), ((0, 0, 0), (0, -9, 0), 1.0))
    tr(o, *TR)
    vue(52, 32, 0)
    Y_ = [pt(p, *TR) for p in ((-10.6, -27, -2), (10.6, -27, -2), (0, -28, -28), (0, 0, 40))]
    for p in ((0, -34, -28), (-11, -34, -2), (11, -34, -2)):
        point(tuple(place_pts(np.array([p], float), *TR)[0]), (1, .62, .22), 7, 3)

    def av(T):
        halo(T, (0, .1), .8, (1.5, .75, .20), .7, 1.7)
        rayons(T, (0, .05), (2.0, 1.2, .45), .9, 5, 6, 1.15)

    def ap(T):
        for p, r, k in ((Y_[0], .20, 1.0), (Y_[1], .20, 1.0), (Y_[2], .28, .9)):
            halo(T, p, r, (2.0, 1.1, .32), .80 * k, 1.5)
            halo(T, p, r * .35, (2.8, 2.3, 1.4), .8 * k, 1.5)
        for p, d, l in ((Y_[2], (-.25, -1.0), .62), (Y_[2], (.10, -1.0), .75), (Y_[0], (-1.0, -.10), .60), (Y_[1], (1.0, .05), .5), (Y_[2], (-.7, -.8), .5), (Y_[2], (.55, -.9), .55)):      # la lumiere coule au dehors
            d = np.array(d) / np.linalg.norm(d)
            filet_(T, [p, p + d * l], [.09, .012], (1.8, 1.0, .30), .55, 1.3)
        etincelles(T, 34, Y_[2], .9, (1, .72, .26), 5, None, .5, .0055, .04, 2.1, .2)
    signe_("dernier_mot", o, "soie", 35, (0, .05), av=av, ap=ap, expo=1.45, omb=(-55, .2))


@cle("main_verte")
def main_verte():
    """Un pied qui se pose sans bruit sur une etoffe violette."""
    base()
    nacre("toile", 1.0, .45)
    matiere("velours", (.330, .100, .040), .80, lo=.45, hi=1.8, clair=(1, .62, .30), sombre=(.040, .008, .004), ao=9, arete=.7, relief=.5, ech_r=1.6)
    dore("or_", (.86, .52, .15), .22)
    mk("sem", (.075, .045, .036), .9)
    etoffe_("bas", (.090, .062, .058), .8)
    v, g = chausse(34, [9.6, 8.4, 7.2, 7.6], [(0, -8, 6.6), (0, -20, 5.6), (0, -31, 5.0), (0, -38, 8.0)], [7.4, 8.2, 7.8, 4.6, 1.6], -48, pas=.5, lx=17)
    v2 = Vol((-15, -14, 20), (15, 18, 90), .7)
    v2.add(limb([(0, 3.2, 24), (0, 3.6, 44), (0, 6, 88)], [7.4, 9.6, 11.0], 16))
    an = np.arctan2(v.Y - 3, v.X)
    F = (g.D + .6 * np.abs(np.sin((v.Y + v.Z) * .42)) * np.exp(-((v.Y + 10) / 7) ** 2) + bruit_v(v, 7, .4, 3)).astype(np.float32)
    zt = 31 + 5 * np.cos(an * 2) + 3.0 * np.sin(an)
    b = [v.mesh(smax(F, B(v, np.maximum(1.2 - v.Z, v.Z - zt)), .6).astype(np.float32), M["velours"], 40000)]
    b += semelle(v, g.D, "sem", 2.0, 0, .8)
    b.append(filet(v, F, .6, zt - v.Z, 1.2, "or_", 4000))
    b.append(filet(v, F, .5, v.Z - 3.4 - .02 * (v.Y + 12) ** 2 * (v.Y < -12) - .7 * np.sin(v.Y * .5), .6, "or_", 4000))
    b.append(v2.mesh(v2.D + 1.0 * np.abs(np.sin(v2.Z * .30 + v2.X * .1)).astype(np.float32) * .8, M["bas"], 12000))
    b.append(H.blob((0, -38.5, 11.5), 3.0, "or_", sub=3))
    for s in (1, -1):                                       # volute brodee
        P = v.onto(F, [(s * 14, -4, 9), (s * 14, -12, 13), (s * 14, -18, 9), (s * 14, -14, 6.5), (s * 14, -11, 8.5)], (s, 0, .2), .4, 30)
        b.append(tu(P, [.4, .8, .8, .7, .4], 6, "or_", 30))
    TB = (((0, 11, 0), (0, 0, 0), 1.0), ((0, 0, 0), (13, 0, 0), 1.0), ((0, 0, 0), (0, 0, -64), 1.0), ((3, 0, -20), (0, 0, 0), 1.0))
    tr(b, *TB)
    n, m = 260, 260
    x, y = np.meshgrid(np.linspace(-110, 110, m), np.linspace(-62, 130, n))
    q = np.hypot((x + 6) / 1.35, y - 2)
    bout = np.exp(-(q / 22) ** 2)
    z = -26 - 4 * bout + 3.0 * np.cos(q * .30) * np.exp(-q / 34) * (q > 10) + 5.5 * bruit(x / 46, y / 46, 3, 4) + 2.6 * np.sin(x * .10 + y * .07 + 2 * bruit(x / 50, y / 50, 2, 7)) * sstep(20, 60, q)
    c = np.array((.225, .045, .400)) * (1 + .5 * bruit(x / 30, y / 30, 3, 8) + .08 * np.sin(x * 1.5) * np.sin(y * 1.5))[..., None]
    k = np.abs((np.hypot(x + 6, (y - 2) * 1.0) / 21) % 1 - .5)
    c = np.where((k < .035)[..., None], (.62, .32, .10), c)
    e = tisse(np.stack([x, y, z], -1), "toile", False, 0, c)
    o = b + [e]
    vue(52, 32, 20)

    def ap(T):
        p = pt((-8, -14, -26))
        for r, k_ in ((.42, .7), (.62, .45), (.84, .25)):
            anneau(T, p, r, .016, (1, .70, .95), .34, k_ * .55, 4, .5)
        poussiere(T, 12, (2.0, 1.2, 1.8), 5, (-.8, .8, -.7, .0))
        etoile(T, pt((-34, -10, -8)), .08, (2.6, 2.0, 1.2), .6, 0, .1)
    signe_("main_verte", o, "soie", 36, (.1, .25), ap=ap, expo=1.7, omb=(-60, .3))


@cle("forteresse")
def forteresse():
    """Un drap plie qui se change en pierre taillee."""
    base()
    nacre("nacre", 1.0, .8)
    g = rg(4)
    o = []
    n, m = 150, 360                                         # chaque pli : une boucle fermee dans (y, z), etiree sur X
    H_ = 15.5
    for k in range(4):
        z0 = -34 + k * H_
        Lx, Ly = 43 - (k % 2) * 1.0, 23
        u = np.linspace(-1, 1, m)
        a = np.linspace(0, 2 * PI, n, endpoint=False)
        U, A_ = np.meshgrid(u, a)
        t = sstep(-.18, .22, U + .16 * np.sin(k * 2.1) + .10 * bruit(U * 3, np.sin(A_) * 1.5, 3, k))         # 0 etoffe, 1 pierre
        c_, s_ = np.cos(A_), np.sin(A_)
        su = lambda p: (np.sign(c_) * np.abs(c_) ** (2 / p), np.sign(s_) * np.abs(s_) ** (2 / p))
        (y1, z1), (y2, z2) = su(2.6), su(9.0)
        yy = (y1 * (1 - t) + y2 * t) * Ly
        zz = (z1 * (1 - t) + z2 * t) * H_ * (.50 - .015 * (1 - t))
        fr = 1.5 * np.sin(U * 26 + k * 2 + 2.0 * np.sin(A_)) * (1 - t) + 1.4 * bruit(U * 4, np.sin(A_) * 2 + k * 5, 3, 3 + k) * (1 - t)
        jx = 22.0
        x = U * Lx
        d = np.abs(((x + (k % 2) * jx / 2) / jx) % 1 - .5) * jx                  # joints entre les blocs
        d = jx / 2 - d
        joint = np.exp(-(d / .9) ** 2) * t
        ci = (bruit(x / 3.2, yy / 3.2 + zz / 3.2, 4, 11 + k) * 1.1 + bruit(x / 11, zz / 9, 3, 15 + k) * 1.3) * t
        r = 1 + (fr + ci - 1.9 * joint) / 22
        zz = zz * (1 + (fr * .8) / 16)
        G = np.stack([x, yy * r, z0 + zz * (1 - .12 * joint) + .9 * np.sin(U * 5 + k) * (1 - t)], -1)
        et = np.array((.660, .150, .055)) * (1 + .22 * np.sin(U * 200) * np.sin(A_ * 60) + .30 * bruit(U * 8, A_ * 2, 3, k))[..., None]
        ga = np.abs(np.abs(zz) - H_ * .30) < .9
        et = np.where((ga & (yy < 0))[..., None], (.95, .62, .20), et)
        pi = np.array((.300, .262, .225)) * (1 + .75 * bruit(x / 7, zz / 5 + yy / 9, 4, 21 + k) - .65 * joint)[..., None]
        C = et * (1 - t)[..., None] + pi * t[..., None]
        C = C * (1 - .35 * np.exp(-((t - .5) / .22) ** 2))[..., None]
        q = tisse(G.transpose(1, 0, 2), "nacre", True, 0, C.transpose(1, 0, 2))
        o.append(q)
        for s in (0, m - 1):                                # bouts fermes
            F = G[:, s]
            c0 = F.mean(0)
            V = np.concatenate([F, F * (1, .5, 1) + c0 * (0, .5, 0), [c0]])
            i = np.arange(n)
            q = mesh("bout", V, [(a_, (a_ + 1) % n, n + (a_ + 1) % n, n + a_) for a_ in i] + [(n + a_, n + (a_ + 1) % n, 2 * n) for a_ in i], M["nacre"])
            o.append(peint_(q, C[:, s].mean(0) * .8))
    pierre_("roc", (.300, .262, .225), relief=.8)
    zt = -34 + 3 * H_ + H_ / 2
    for i, x in enumerate((-2, 15.5, 33)):                  # les creneaux poussent
        for y in (-15, 15):
            b = block(10.5, 11, 13 - 1.5 * (i == 0) * 3, 7 + i + (y > 0) * 5, M["roc"])
            o.append(place(b, (x, y, zt - 1.5)))
    pend = drap([(-22, zt + 1), (-24.5, zt - 3), (-25.5, zt - 16), (-25, zt - 34), (-28, zt - 50)], 30, lambda t, s: (2.0 * np.sin(t * 5), 1.8 * np.sin(s * 9 + t * 2) * t), lambda t, s: np.where((np.abs(np.abs(s) - .80) < .07)[..., None], (.95, .62, .20), np.array((.660, .150, .055)) * np.ones(t.shape + (1,))), seed=3)
    o.append(place(pend, (-23, 0, 0)))
    TR = (((0, 0, 3), (0, 0, 0), 1.0), ((0, 0, 0), (0, 0, 24), .98))
    tr(o, *TR)
    vue(52, 32, 20)

    def av(T):
        au_sol(-.70, .85, .13, .8)(T)

    def ap(T):
        c = pt((2, -26, -4), *TR)
        etincelles(T, 30, c, .8, (1, .72, .34), 5, 70, .9, .005, .03, 1.8, .05)
        poudre_(T, .5 * np.exp(-((X - c[0]) / .20) ** 2 - ((Y - c[1]) / .60) ** 2), (.75, .52, .34), 5, 2.6, .35)
        for k in range(4):
            etoile(T, pt((2 + 4 * math.sin(k * 2.1), -25, -34 + k * H_), *TR), .07, (2.6, 1.9, 1.0), .6, 0, .12)
    signe_("forteresse", o, "soie", 37, (0, .1), av=av, ap=ap, expo=1.65)


@cle("canon_de_soie")
def canon_de_soie():
    """Une longue arbalete tendue d'un fil de soie dore."""
    base()
    bois("wood", (.180, .072, .036), hi=2.0)
    ferre("fer_", (.120, .115, .130), .32, clair=(.72, .70, .72), ao=4)
    dore("or_", (.84, .50, .14), .22)
    lumi("filor", (1.0, .62, .16), 4.0)
    acier("acier", (.58, .60, .66), .14)
    v = Vol((-7, -72, -13), (7, 58, 7), .5)                 # le fut, le long de Y (vers l'avant = -Y)
    v.add(box((0, -18, 0), (3.6, 50, 3.4), 1.4))
    v.add(limb([(0, 24, -1), (0, 40, -3.5), (0, 54, -6)], [4.2, 4.6, 6.0], 16, ((1, 0, 0), .62)), 4)
    v.add(limb([(0, 20, -3), (0, 24, -10)], [2.6, 2.0], 8), 2)
    v.D = smax(v.D, -(np.sqrt(v.X ** 2 + (v.Z - 3.9) ** 2) - 1.5), .3)
    o = [v.mesh(v.D + bruit_v(v, 6, .3, 3), M["wood"], 40000)]
    for y in (-64, -48, -20, 6, 26):
        o.append(place(lathe([(4.3, -1.2), (5.2, -.8), (5.4, 0), (5.2, .8), (4.3, 1.2)], 4, M["or_"], cap=False, smooth=False), (0, y, 0), (90, 45, 0)))
    ya = -56                                                # les bras : acier, longs, courbes
    for s in (1, -1):
        o.append(tu([(0, ya, 1), (s * 14, ya - 4, 1), (s * 30, ya + 2, 1), (s * 43, ya + 17, 1), (s * 47, ya + 24, 1)], [3.6, 3.2, 2.7, 1.9, 1.4], 12, "fer_", 60))
        o.append(tu([(s * 8, ya - 3.4, 1), (s * 20, ya - 3.6, 1.0)], 3.9, 12, "or_", 8))
        o.append(tu([(s * 47, ya + 24, 1), (s * 50.5, ya + 24, 1), (s * 51, ya + 20, 1)], [1.8, 1.5, .4], 10, "or_", 16))
        o.append(tu([(s * 46.5, ya + 22, 1.0), (s * 24, ya + 48, 2.6), (0, 6, 4.4)], [.85, .85, .85], 8, "filor", 40))
    for s in (1, -1):                                       # croix de fil autour de la tete
        o.append(tu([(s * 4.6, ya - 6, 4.6), (0, ya, 5.4), (-s * 4.6, ya + 7, 4.6)], 1.1, 8, "filor", 14))
    b = [H.limb([(0, 8, 4.8), (0, -76, 4.8)], [1.2, 1.2], "wood", 10, 10, 0)]
    t = lathe([(.01, 0), (1.6, 0), (4.0, 5), (2.2, 10), (.01, 24)], 4, M["acier"], smooth=False)
    b.append(place(t, (0, -74, 4.8), (90, 0, 0)))
    for k in range(3):
        a = k * 2 * PI / 3 + PI / 2
        b.append(tu([(math.cos(a) * 1.0, 6, 4.8 + math.sin(a) * 1.0), (math.cos(a) * 4.2, 3, 4.8 + math.sin(a) * 4.2), (math.cos(a) * 3.6, -7, 4.8 + math.sin(a) * 3.6), (math.cos(a) * 1.0, -12, 4.8 + math.sin(a) * 1.0)], [.4, 1.2, 1.0, .2], 6, "or_", 14))
    b.append(place(tours(1.3, 9, .5, "filor"), (0, -66, 4.8), (-90, 0, 0)))
    o += b
    o += corde([(0, -62, 5), (4, -70, 0), (3, -60, -10), (-4, -40, -14), (6, -14, -16), (-2, 12, -18), (8, 34, -22), (4, 56, -30)], .8, "filor", 2, 6)
    TR = (((0, 8, 2), (0, 0, 0), .98), ((0, 0, 0), (0, 14, 0), 1.0), ((0, 0, 0), (0, 0, -52), 1.0), ((0, 0, 0), (0, 24, 0), 1.0))
    tr(o, *TR)
    vue(52, 32, 30, 0, (-3, 0, 1))
    c, e = pt((0, 6, 5), *TR), pt((0, -98, 5), *TR)

    def av(T):
        u = (e - c) / np.linalg.norm(e - c)
        filet_(T, [c, e + u * .9], [.05, .20], (1.1, .52, .13), .45, 1.4)

    def ap(T):
        halo(T, c, .22, (1.6, .85, .22), .5, 1.5)
        etoile(T, c, .20, (2.6, 1.9, .9), .85, 15, .08)
        etoile(T, e, .16, (2.4, 2.2, 1.9), .8, 0, .08)
        etincelles(T, 20, c, .7, (1, .75, .3), 5, None, .5, .005, .03, 1.8, .2)
    signe_("canon_de_soie", o, "soie", 38, (0, 0), av=av, ap=ap, expo=1.6, omb=(-60, .25))


@cle("marteau")
def marteau():
    """Un gantelet enorme qui s'abat, le sol se fend."""
    base()
    cuir("gant", (.060, .040, .034), hi=2.4)
    matiere("cuivre", (.440, .150, .050), .44, .9, lo=.40, hi=1.5, clair=(1, .74, .44), sombre=(.040, .010, .004), ao=5, rayures=.35, patine=(.06, .16, .11), seuil=.26)
    dore("or_", (.90, .58, .18), .20)
    pierre_("roc", (.170, .125, .095))
    lave("vive", (.090, .045, .028), (1.0, .42, .08), .035, .13, 5.0)
    m, H_ = main_(POING, .95, .4, "gant", "fer", "cuivre", poignet=-22, larg=1.08)
    for P in H_["DO"]:                                      # clous des phalanges
        d = V3(0, .4, 1)
        m.append(vers(lathe([(4.2, -1), (3.8, 1.4), (2.0, 4.6), (.01, 6.0)], 6, M["or_"], smooth=False), tuple(P[0] + (0, 2.0, 4.0)), d))
    m += [lathe([(11.5, -17), (14.0, -18), (14.6, -21), (13.0, -23.5), (15.5, -40), (20.0, -60), (22.5, -84)], 70, M["cuivre"], cap=False)]
    for z, r in ((-20, 14.8), (-41, 16.2), (-63, 21.0)):
        m.append(place(lathe([(r - 1, -2.2), (r + .8, -1.6), (r + 1.3, 0), (r + .8, 1.6), (r - 1, 2.2)], 60, M["or_"], cap=False), (0, 0, z)))
    for k in range(9):
        a = k * 2 * PI / 9
        m.append(boulon((math.cos(a) * 14.9, math.sin(a) * 14.9, -31), 1.9, "or_", (math.cos(a), math.sin(a), 0)))
    TM = (((0, 0, 0), (0, 0, 150), 1.22), ((0, 0, 0), (180, 0, 0), 1.0), ((0, 0, 0), (0, 20, 0), 1.0), ((4, -2, 1), (0, 0, 0), 1.0))
    tr(m, *TM)
    s = sol(8, "roc", (12, 27, 46, 70, 100), (5, 9, 13, 18, 24), 15, 26, 7)
    pose(s, (0, 4, -38))
    o = m + s + cailloux(22, (0, -8, -22), 48, 3.4, 5, "roc", ouv=170, d0=90)
    o.append(place(lathe([(.01, 0), (90, 0)], 60, M["vive"]), (0, 4, -43)))
    vue(52, 32, 16)
    point((0, 6, -36), (1, .46, .12), 14, 8)

    def av(T):
        c = pt((0, 0, -30))
        halo(T, c, .85, (1.5, .55, .12), .75, 1.6, .6)
        for x, w in ((-.22, .05), (.05, .08), (.34, .05)):  # il vient d'en haut
            filet_(T, [(x + .50, 1.05), (x * .8 + .10, -.1)], [w, .01], (1.2, .60, .20), .5, 1.4)
        poudre_(T, 1.0 * np.exp(-((X) / 1.0) ** 2 - ((Y + .42) / .26) ** 2), (.58, .33, .18), 6, 2.0, .8)

    def ap(T):
        c = pt((0, -14, -34))
        halo(T, c, .42, (1.7, .60, .12), .30, 1.5, .4)
        etincelles(T, 44, c, 1.1, FEU, 5, 90, .9, .0065, .06, 2.4, .2)
        poudre_(T, .8 * np.exp(-((X + .8) / .3) ** 2 - ((Y + .5) / .3) ** 2) + .8 * np.exp(-((X - .85) / .3) ** 2 - ((Y + .5) / .3) ** 2), (.62, .38, .22), 9, 2.4, .7)
    signe_("marteau", o, "soie", 41, (.05, -.2), av=av, ap=ap, expo=1.6, omb=(-60, .25))


@cle("sang_chaud")
def sang_chaud():
    """Une goutte de sang doree qui tombe dans une coupe."""
    base()
    matiere("cuivre", (.560, .215, .080), .24, 1.0, lo=.5, hi=1.6, clair=(1, .74, .44), sombre=(.045, .010, .004), ao=5, relief=.4)
    gemme("sang", (.20, .004, .003), (.86, .050, .012), (1, .52, .12), .85, .09, .04, .35)
    o = [lathe([(.01, -44), (15, -44), (17, -42.5), (15.5, -40.5), (7, -37), (4.4, -31), (5.8, -26), (4.6, -22), (9, -18), (22, -13), (33, -4), (38, 7), (39.4, 9.5), (38, 10.6), (36.4, 9), (31, -1), (20, -9), (.01, -12)], 140, M["cuivre"])]
    displace_(o[0], .5, 5, 2)
    a = np.linspace(0, 2 * PI, 27)[:-1]                     # frise repoussee
    for q in a:
        c = V3(math.cos(q) * 34.4, math.sin(q) * 34.4, .8)
        o.append(vers(lathe([(2.3, -.8), (2.0, .6), (1.1, 1.4), (.01, 1.7)], 16, M["cuivre"]), tuple(c), (math.cos(q), math.sin(q), -.65)))
    o.append(rond(38.2, 1.3, "cuivre", (0, 0, 10), (0, 0, 0)))
    n, m = 110, 200                                         # la surface : ondes et couronne
    t, A_ = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 2 * PI, m, endpoint=False), indexing="ij")
    r = t * 36.6
    h = 5.4 + 1.5 * np.cos(r * .62) * np.exp(-r / 22) * (r > 9) + 10.5 * np.exp(-((r - 10.5) / 1.9) ** 2) * (.72 + .36 * np.abs(np.sin(A_ * 4.5)) ** .6) - 4.5 * np.exp(-(r / 7.5) ** 2)
    R = r + 3.4 * np.exp(-((r - 10.5) / 2.2) ** 2)
    o.append(tisse(np.stack([np.cos(A_) * R, np.sin(A_) * R, h], -1), "sang", True, 0))
    for k in range(9):
        q = (k + .5) * 2 * PI / 9
        o.append(H.blob((math.cos(q) * 16.0, math.sin(q) * 16.0, 17.5 + (k % 3) * 1.8), (1.5, 1.5, 1.9), "sang", sub=3))
    g_ = goutte_(11.5, 32, "sang")
    o.append(place(g_, (0, 0, 33)))
    for p, r_ in (((-15, -6, 30), 2.1), ((13, -8, 26), 1.5), ((19, 0, 36), 1.2)):
        o.append(H.blob(p, r_, "sang", sub=3))
    TR = (((0, 0, -4), (0, 0, 0), .97),)
    tr(o, *TR)
    vue(52, 32, 24)
    c, b = pt((0, 0, 33), *TR), pt((0, 0, 8), *TR)
    point((0, -20, 34), (1, .52, .16), 3, 5)

    def av(T):
        halo(T, c, .6, (1.6, .66, .14), .7, 1.6)
        rayons(T, c, (1.8, .9, .3), .5, 5, 6, 1.0)
        au_sol(-.84, .5, .08, .7)(T)

    def ap(T):
        halo(T, c, .30, (1.6, .60, .10), .22, 1.5)
        etoile(T, c + (-.07, .02), .13, (2.7, 2.1, 1.2), .9, 0, .08)
        etincelles(T, 20, b, .8, (1, .66, .22), 4, 90, .6, .005, .03, 1.8, .2)
    signe_("sang_chaud", o, "soie", 42, tuple(c), av=av, ap=ap, expo=1.55, k=.8)


@cle("volee")
def volee():
    """Cinq plumes d'acier en eventail."""
    base()
    matiere("acier_p", (.400, .425, .500), .19, 1.0, lo=.45, hi=1.6, clair=(1, 1, 1), sombre=(.016, .016, .026), ao=3, rayures=.3, relief=.2)
    matiere("cuivre", (.640, .240, .075), .24, 1.0, lo=.5, hi=1.5, clair=(1, .76, .46), sombre=(.05, .012, .004), ao=4)

    def plume_acier(L, w, seed):
        """Vane d'acier d'un seul tenant : barbes gravees, deux fentes nettes, tuyau de cuivre."""
        g = rg(seed)
        n, m = 260, 61
        t, s = np.meshgrid(np.linspace(0, 1, n), np.linspace(-1, 1, m), indexing="ij")
        W = w * np.interp(t, [0, .06, .22, .55, .82, .94, 1], [.10, .62, .95, 1.0, .72, .36, .02]) * np.where(s < 0, .74, 1.0)
        z = L * (.20 + .80 * t)
        for c, co in ((g.uniform(.30, .45), 1), (g.uniform(.55, .75), -1)):                    # les fentes du plumage
            d = z - L * (.20 + .80 * c) - np.abs(s) * w * .75
            k = np.exp(-(d / 1.0) ** 2) * (s * co > .30)
            W = W * (1 - .0 * k)
            z = z - 1.6 * k * np.sign(d + .01)
        x = s * W + .055 * L * (t ** 2)
        z = z + np.abs(s) * W * .62 * (1 - t) ** .3
        ba = np.sin((z - np.abs(x) * .9) * 1.55)
        y = -1.9 * (1 - np.abs(s) ** 1.6) + .26 * ba * sstep(.05, .2, np.abs(s)) + .9 * np.exp(-(s / .10) ** 2)
        o = [tisse(np.stack([x, y, z], -1), "acier_p", False, .7)]
        q = np.linspace(0, 1, 50)
        o.append(tu(np.c_[.055 * L * np.clip((q - .2) / .8, 0, 1) ** 2, 0 * q - 1.6, q * L * .97], np.interp(q, [0, .02, .2, 1], [.3, 1.9, 1.6, .25]), 10, "cuivre"))
        for h in (.13, .165, .20):
            o.append(place(rond(1.9, .55, "cuivre", (0, 0, 0), (0, 0, 0)), (0, -1.6, h * L)))
        return o
    o, TT = [], []
    for k, i in enumerate((0, 4, 1, 3, 2)):
        a = (i - 2) * 19.5
        L = (74, 82, 88, 82, 74)[i]
        p = plume_acier(L, 9.6, i)
        T_ = (((0, 0, 17), (0, 0, 0), 1.0), ((0, -k * 3.0 + 6, 0), (0, a, 0), 1.0))
        tr(p, *T_)
        TT.append((T_, L))
        o += p
    TR = (((0, 0, -55), (0, 0, 0), .98), ((0, 0, 0), (0, 32, 0), 1.0), ((0, 0, 0), (0, 0, 14), 1.0), ((-3, 0, -4), (0, 0, 0), 1.0))
    tr(o, *TR)
    vue(52, 32, 2)
    B_ = [pt((.05 * L, -2, L), *T_, *TR) for T_, L in TT]
    A_ = [pt((0, -2, 0), *T_, *TR) for T_, L in TT]

    def av(T):
        halo(T, (0, .05), .75, (1.1, .50, .14), .5, 1.7)
        for a, b in zip(A_, B_):                            # le sillage : elles volent
            u = (b - a) / np.linalg.norm(b - a)
            for d in (-.05, .04):
                w = np.array((-u[1], u[0])) * d
                filet_(T, [a - u * .75 + w * 1.6, a + u * .15 + w], [.002, .020], (1.7, .85, .25), .75, 1.2)

    def ap(T):
        for b, k in zip(B_, (.7, .7, .85, .85, 1.0)):
            etoile(T, b, .13 * k + .02, (2.6, 2.1, 1.4), .8 * k, 0, .08)
        etincelles(T, 22, A_[-1], 1.0, (1, .74, .34), 5, 58, .7, .005, .04, 2.0, .05)
    signe_("volee", o, "soie", 43, (0, .05), av=av, ap=ap, expo=1.75, omb=(-60, .25))


@cle("sceau")
def sceau():
    """Trois noeuds lumineux serres autour d'un poignet."""
    base()
    mk("peau_", (.300, .165, .110), .55, lo=.55, hi=1.5, edge=.7, ao=6, bump=.25, cavity=.9)
    mk("ongle", (.46, .30, .22), .35)
    etoffe_("manche", (.225, .040, .032), .8, clair=(.65, .22, .14))
    dore("or_", (.86, .52, .15), .22)
    matiere("filor", (.92, .42, .050), .36, lo=.6, hi=1.5, clair=(1, .84, .42), sombre=(.26, .060, .004), ao=3, emis=.35)
    m, H_ = main_(((70, 88, 50), (74, 90, 50), (78, 90, 50), (80, 88, 48)), [(9, -4, -7), (16.5, -10, -1), (14.5, -18.5, 6), (7, -22.5, 9)], .4, "peau_", "peau", poignet=-62, ongle="ongle", bruit_=.35, pas=.5)
    D, v = H_["D"], H_["v"]
    s = manchette("manche", -52, -92, 14, 23, 6, 1.8, "or_", 4, .84, 1.1)
    o = m + s
    TK = []
    for k, z in enumerate((-20, -31.5, -43)):               # trois liens, trois noeuds
        for j in range(3):
            a = np.linspace(0, 2 * PI, 60)
            zz = z + (j - 1) * 2.5 + 1.0 * np.sin(a * 2 + k)
            q = np.c_[np.cos(a) * 30, np.sin(a) * 30, zz]
            P = np.array([v.onto(D, [(0, 0, h)], (math.cos(b), math.sin(b), 0), .7, 32)[0] for b, h in zip(a, zz)])
            o += corde(P[:-1:2], 1.25, "filor", 2, 6)
        c = v.onto(D, [(1.5 * (-1) ** k, 0, z)], (0, -1, 0), 1.2, 40)[0]
        TK.append(c)
        t = np.linspace(0, 2 * PI, 70)                      # le noeud : un trefle serre
        o.append(tu(np.c_[c[0] + (np.sin(t) + 2 * np.sin(2 * t)) * 1.75, c[1] - 1.8 - np.sin(3 * t) * 1.5, c[2] + (np.cos(t) - 2 * np.cos(2 * t)) * 1.75], 1.5, 9, "filor"))
        for s_ in (1, -1):
            o.append(tu([c + (s_ * 3, -2, -1), c + (s_ * 7, -4, -3), c + (s_ * 9, -3, -8 - k), c + (s_ * 7.5, -4, -13)], [1.2, 1.2, 1.0, .5], 8, "filor", 24))
    TR = (((0, 0, 21), (0, 0, 0), 1.0), ((0, 0, 0), (0, 26, 0), 1.06), ((-3, 0, -1), (0, 0, 0), 1.0))
    tr(o, *TR)
    vue(52, 32, 2)
    K_ = [pt(tuple(c + (0, -4, 0)), *TR) for c in TK]
    for c in TK:
        point(tuple(place_pts(np.array([c + (0, -16, 0)]), *TR)[0]), (1, .58, .18), 1.6, 3)

    def av(T):
        halo(T, K_[1], .7, (1.4, .62, .14), .7, 1.6)

    def ap(T):
        for q in K_:
            halo(T, q, .15, (1.8, .80, .16), .22, 1.5)
            etoile(T, q, .11, (2.6, 1.9, .9), .7, 26, .08)
        etincelles(T, 22, K_[1], .8, (1, .72, .28), 5, None, .5, .005, .03, 1.9, .25)
    signe_("sceau", o, "soie", 44, tuple(K_[1]), av=av, ap=ap, expo=1.6, k=.9)


@cle("ame_soeur")
def ame_soeur():
    """Deux ames de fumee, l'une ambre, l'autre rose, nouees par un ruban rouge."""
    base()
    nacre("nacre", 1.0, .45)
    R0, R1, R2 = (.16, .006, .008), (.44, .018, .018), (.70, .085, .050)
    o = []
    for dz, x in ((0, 1.0), (-7.5, .96)):                   # deux tours de ruban, la moitie de devant
        a = np.linspace(-PI * 1.02, .02 * PI, 40)
        o.append(ruban(np.c_[19.5 * x * np.cos(a), 13 * np.sin(a), -9 + dz + 2.2 * np.sin(a * 2 + dz)], [3.4] * 5, "nacre", (R1, R2, R1, R2, R1), .10, .05, 90, 11, .7, 3, (.03, .06), .18, ax=(0, 0, 1), freq=12, rib=0))
    for s in (1, -1):                                       # la boucle et les bouts
        a = np.linspace(0, 2 * PI, 40)
        o.append(ruban(np.c_[s * (12 - 12 * np.cos(a)), -17 - 3 * np.sin(a), -11 + 8.5 * np.sin(a) + 4.5 * (1 - np.cos(a))], [3.4, 5.4, 6.4, 5.4, 3.4], "nacre", (R1, R2, R1, R2, R1), .1, .05, 70, 9, .6, 4, (.05, .08), .18, ax=(0, 1, 0), freq=9, rib=0))
        o.append(ruban([(0, -17, -13), (s * 9, -20, -23), (s * 7, -19, -34), (s * 19, -18, -46)], [3.4, 5.0, 5.0, 4.4], "nacre", (R1, R2, R1, R0), .10, .06, 60, 9, .6, 2 + s, (.04, .06), .18, ax=(1, 0, .2), freq=10, rib=0, vrille=60 * s))
    o.append(H.blob((0, -20, -11.5), (4.6, 3.8, 5.2), "nacre", sub=3))
    peint_(o[-1], R1, .05)
    vue(52, 32, 6)
    c = pt((0, -20, -11))
    PA = {-1: [(0, (.030, .008, .002)), (.22, (.24, .070, .010)), (.48, (.66, .27, .045)), (.78, (1.15, .66, .20)), (1, (1.7, 1.3, .70))],
          1: [(0, (.028, .002, .012)), (.22, (.20, .018, .070)), (.48, (.56, .085, .24)), (.78, (1.05, .36, .56)), (1, (1.6, 1.05, 1.2))]}

    def av(T):
        halo(T, (-.45, .30), .60, (1.4, .62, .14), .26, 1.6)
        halo(T, (.45, .30), .60, (1.2, .22, .42), .26, 1.6)
        for s in (-1, 1):
            g = rg(12 + s)
            m = lambda P: [np.array((s * x, y)) for x, y in P]
            L = []
            for i in range(9):                              # la chevelure de fumee
                h = g.uniform(-.16, .16)
                L.append((m([(.36 + h, .30), (.46 + h * 1.6, .56), (.60 + h * 2.2 + g.uniform(-.1, .1), .78), (.50 + h * 3 + g.uniform(-.2, .2), 1.02)]), [.10, .085, .040, .003]))
            for i in range(5):                              # la queue qui se defait
                h = g.uniform(-.10, .10)
                L.append((m([(.13, -.20), (.24 + h, -.50), (.16 + h * 2, -.76), (.40 + h * 4, -1.0)]), [.05, .065, .035, .003]))
            feu(T, L, PA[s], 5 + s, .10, .85, 2.4, .62, .15)
            B_ = [(m([(.24, -.92), (.25, -.55), (.13, -.18), (.30, .10), (.38, .34), (.40, .52)]), [.01, .12, .115, .20, .27, .16])]
            feu(T, B_, PA[s], 9 + s, .06, .95, 2.4, .10, .20)
            q = np.array((s * .33, .31))                    # le visage : deux creux et un souffle, tourne vers l'autre
            for dx, dy, w, h, inc in ((-.105, .03, .036, .062, .35), (.045, .035, .044, .070, -.20), (-.040, -.115, .024, .036, 0)):
                x, y = X - q[0] - s * dx, Y - q[1] - dy
                x, y = x * math.cos(inc) + s * y * math.sin(inc), -s * x * math.sin(inc) + y * math.cos(inc)
                d = np.hypot(x / w, y / h)
                T.couvre(np.array((.085, .020, .004) if s < 0 else (.070, .004, .028)), sstep(1.12, .80, d) * .96)
                if dy > 0:
                    halo(T, (q[0] + s * dx, q[1] + dy - .012), .020, (2.4, 1.7, .7) if s < 0 else (2.4, 1.1, 1.5), 1.1, 1.7)

    def ap(T):
        etoile(T, c, .14, (2.6, 1.6, 1.0), .6, 0, .08)
        poussiere(T, 24, (2.0, 1.2, .6), 6)
    signe_("ame_soeur", o, "soie", 45, (0, .2), k=.6, av=av, ap=ap, expo=1.35, omb=(-60, .2))

@cle("releveur")
def releveur():
    """Une main tendue au bout d'un long fil d'or."""
    base()
    cuir("gant", (.310, .145, .060), lo=.35, hi=1.9, bump=.6, bump_scale=.7)
    cuir("gant2", (.130, .045, .030), hi=2.2)
    mk("fil", (.92, .66, .30), .5)
    matiere("filor", (.92, .42, .050), .36, lo=.6, hi=1.5, clair=(1, .84, .42), sombre=(.26, .060, .004), ao=3, emis=.35)
    dore("or_", (.86, .52, .15), .22)
    m, H_ = main_(((6, 14, 12), (2, 12, 12), (6, 16, 14), (12, 20, 16)), [(8, -1.5, -8), (18, -6, -4), (26, -10, 4), (31, -13, 12)], 1.35, "gant", "cuir", poignet=-34)
    m += manchette("gant2", -30, -66, 12, 18, 6, 1.6, "or_", 3, .82, 1.0)
    D, v = H_["D"], H_["v"]
    a = np.linspace(0, 2 * PI * 4.25, 130)
    P = np.array([v.onto(D, [(0, 0, -17 - 9.5 * i / 129)], (math.sin(b), -math.cos(b), 0), 1.0, 34)[0] for i, b in enumerate(a)])
    TM = (((0, 0, 0), (-34, 0, 0), 1.10), ((0, 0, 0), (0, 0, 10), 1.0), ((0, 0, 0), (0, -152, 0), 1.0), ((7, -8, 4), (0, 0, 0), 1.0))
    P = np.concatenate([[P[0] + (-6, -6, 14), P[0] + (-1, -4, 5)], P])
    f = tu(P, 1.35, 8, "filor")
    q = place_pts(np.array([P[-1]]), *TM)[0]
    g_ = [q, q + (-5, -7, 3), q + (-14, -8, 5), q + (-23, -6, 15), q + (-20, -8, 28), q + (-30, -4, 34), q + (-36, 0, 27), q + (-44, 2, 38), q + (-60, 6, 60)]
    tr(m + [f], *TM)
    o = m + [f] + corde(g_, 1.8, "filor", 2, 6)
    vue(52, 32, 4)
    c = proj(q)[0]
    L_ = [proj(k)[0] for k in g_]
    point(tuple(q + (-4, -14, 4)), (1, .60, .2), 2.5, 4)

    def av(T):
        filet_(T, L_, [.10] * 4, (1.3, .60, .14), .5, 1.5)
        halo(T, (-.9, 1.0), .7, (1.3, .7, .25), .4, 1.6)

    def ap(T):
        filet_(T, L_, [.05] * 4, (1.6, .75, .18), .20, 1.4)
        halo(T, c, .26, (1.6, .8, .2), .20, 1.5)
        for k in (4, 6):
            etoile(T, L_[k], .12, (2.6, 2.0, 1.0), .8, 0, .08)
        poussiere(T, 22, (2.2, 1.5, .6), 6)
    signe_("releveur", o, "soie", 46, (-.05, -.05), av=av, ap=ap, expo=1.6, omb=(-55, .25))


@cle("bourreau")
def bourreau():
    """De grands ciseaux noirs qui se referment sur un fil."""
    base()
    matiere("noir_a", (.030, .028, .034), .26, .9, lo=.5, hi=2.6, clair=(.72, .60, .52), sombre=(.002, .002, .003), ao=5, rayures=.5, relief=.25)
    acier("fil_l", (.80, .80, .84), .10, lo=.7, hi=1.3)
    matiere("cuivre", (.560, .215, .080), .26, 1.0, clair=(1, .74, .44), sombre=(.045, .010, .004), ao=4)
    lumi("filr", (1.0, .22, .06), 4.0)
    o, tr_a = ciseaux_(26, 66, "noir_a", "fil_l", "cuivre", 9.5, 11.5)
    TR = (((0, 0, -10), (0, 0, 0), 1.0), ((0, 0, 0), (0, -38, 0), 1.0), ((9, 0, -7), (0, 0, 0), .95))
    tr(o, *TR)
    p = [(-66, -1, -20), (-44, -2, -6), (-24, -2, 11), (-15, -2, 19), (2, -2, 34), (24, -1, 48), (48, 0, 66)]
    o += corde(p, 1.9, "filr", 3, 5)
    vue(52, 32, 3)
    c = pt((-13, -4, 21))
    point((-13, -14, 21), (1, .30, .08), 8, 3)

    def ap(T):
        filet_(T, [pt(q) for q in p], [.07] * 3, (1.5, .30, .06), .40, 1.5)
        halo(T, c, .30, (1.8, .55, .12), .55, 1.5)
        etoile(T, c, .30, (2.7, 1.7, .9), .95, 8, .08)
        etincelles(T, 26, c, .7, FEU, 5, None, .5, .006, .045, 2.3, .15)
    signe_("bourreau", o, "soie", 47, tuple(c), ap=ap, expo=1.75, omb=(-60, .2), kgl=1.2, kdl=1.1)


@cle("marchand")
def marchand():
    """Une balance d'epicier qui penche, une piece en plus."""
    base()
    laiton("laiton", (.600, .340, .100), .24, lo=.32)
    dore("or_", (.95, .60, .15), .18)
    ferre("fer_", (.110, .100, .110), .36)
    bois("wood", (.160, .070, .036), hi=2.0)
    o = [displace_(place(lathe([(.01, 0), (23, 0), (24.5, 1.6), (24, 5), (21, 6.5), (.01, 7)], 80, M["wood"]), (0, 0, -47)), .2, 6)]
    o.append(place(lathe([(.01, 0), (9, 0), (7.4, 3), (3.4, 7), (2.7, 22), (4.0, 25), (2.7, 28), (2.3, 60), (3.6, 63), (2.4, 67), (4.4, 71), (4.4, 74), (2, 78), (.01, 80)], 50, M["laiton"]), (0, 0, -41)))
    th = 17
    c = V3(0, 0, 31)
    R = rot(0, th, 0)
    bras_ = [tu([(-42, 0, -2), (-30, 0, 2.6), (-14, 0, 1.4), (0, 0, 3.4), (14, 0, 1.4), (30, 0, 2.6), (42, 0, -2)], [1.5, 2.3, 2.6, 3.6, 2.6, 2.3, 1.5], 14, "laiton", 90)]
    bras_ += [place(lathe([(.01, -3), (5.4, -3), (6.0, 0), (5.4, 3), (.01, 3)], 40, M["laiton"]), (0, 0, 2), (90, 0, 0)), tu([(0, -3, 3), (0, -3.4, 24)], [1.5, .1], 8, "fer_")]
    for s in (1, -1):
        bras_.append(rond(2.6, .8, "laiton", (s * 42, 0, -3), (90, 0, 0)))
    pose(bras_, tuple(c), (0, th, 0))
    o += bras_
    g = rg(5)
    for s in (-1, 1):
        a = c + V3(s * 42, 0, -5) @ R.T
        b = a + (0, 0, -36)
        o.append(place(lathe([(.01, -5.5), (10, -5.0), (18, -1.6), (20.6, 1.6), (21.2, 2.2), (20.2, 2.9), (17, .4), (9.5, -2.8), (.01, -3.4)], 80, M["laiton"]), tuple(b)))
        for k in range(3):
            q = k * 2 * PI / 3 + .5
            o += chaine([a, a * .5 + b * .5 + (math.cos(q) * 10, math.sin(q) * 10, 0), b + (math.cos(q) * 20, math.sin(q) * 20, 2.4)], .85, .34, "laiton", k)
        if s > 0:                                           # du cote qui penche : les pieces
            for i, (x, y, z, rx, rz) in enumerate(((-6, 2, -1.5, 6, 0), (6, 4, -1.5, -5, 20), (0, -7, -1.5, 4, 50), (-2, 1, 1.6, -7, 80), (5, -3, 1.8, 8, 10), (1, 0, 4.6, 3, 30), (1.5, -1, 7.4, -4, 60))):
                p = piece_(8.4, 1.2, "or_", 0)
                pose(p, (0, 0, 0), (90, 0, rz))
                o += pose(p, tuple(b + (x, y, z)), (rx, rx * .7, 0))
        else:
            for x, r, h in ((-6, 5.8, 13), (6, 4.4, 9), (1, 3.2, 6.5)):
                w = lathe([(.01, 0), (r, 0), (r * 1.05, .8), (r, h * .72), (r * .45, h * .80), (r * .35, h * .92), (r * .62, h), (r * .5, h * 1.12), (.01, h * 1.16)], 40, M["fer_"])
                o.append(place(w, tuple(b + (x, -4 if r < 4 else 2, -3.0))))
    bb = c + V3(42, 0, -5) @ R.T + (0, 0, -36)
    TR = (((-2, 0, 3), (0, 0, -8), .93),)
    tr(o, *TR)
    p = piece_(9.6, 1.4, "or_", 0)                          # la piece en plus, qui tombe
    pose(p, (0, 0, 0), (12, 0, 34))
    PP = place_pts(np.array([bb + (2, -8, 32)]), *TR)[0]
    pose(p, tuple(PP))
    o += p
    vue(52, 32, 13)
    c_ = pt(tuple(PP))

    def av(T):
        au_sol(-.90, .6, .08, .8)(T)
        halo(T, c_, .45, (1.4, .72, .18), .6, 1.6)

    def ap(T):
        halo(T, c_, .24, (1.7, .9, .22), .45, 1.5)
        etoile(T, c_ + (-.05, .06), .19, (2.7, 2.1, 1.0), .95, 0, .08)
        filet_(T, [c_ + (0, .45), c_ + (0, .12)], [.002, .05], (1.5, .85, .25), .4, 1.2)
        poussiere(T, 14, (2.2, 1.6, .7), 6)
    signe_("marchand", o, "soie", 48, (.1, .1), av=av, ap=ap, expo=1.55)


@cle("marteleur")
def marteleur():
    """Une cloche felee qui vibre, une onde de poussiere."""
    base()
    matiere("bronze", (.310, .170, .070), .32, 1.0, lo=.42, hi=1.7, clair=(.98, .72, .40), sombre=(.022, .010, .006), ao=6, patine=(.075, .230, .165), seuil=.44, relief=.5)
    ferre("fer_", (.10, .095, .105), .4)
    bois("wood", (.120, .060, .036), hi=2.0)
    lumi("vive", (1.0, .50, .12), 2.6)
    o = cloche_(39, 62, "bronze", 4.0, 220, (-84, 46, 7.5), battant="fer_", bat=(6, -4))
    o.append(place(lathe([(.01, 2), (26, 2), (20, 30), (.01, 40)], 40, M["vive"]), (0, 2, 4)))
    for s in (1, -1):                                       # anse a deux lobes
        o.append(tu([(s * 3, 0, 60), (s * 12, 0, 66), (s * 11, 0, 76), (0, 0, 78)], [3.4, 3.2, 3.2, 3.4], 12, "bronze", 40))
    o.append(displace_(H.limb([(-62, 0, 84), (62, 0, 84)], [6.5, 6.5], "wood", 20, 60, .6), .7, 7, 3))
    for x in (-14, 14):
        o.append(place(lathe([(7.0, -2.4), (8.0, -2.0), (8.2, 0), (8.0, 2.0), (7.0, 2.4)], 40, M["fer_"], cap=False), (x, 0, 84), (0, 90, 0)))
        o.append(tu([(x, -2, 78), (x * .7, -1, 74)], 2.2, 10, "fer_"))
    TR = (((0, 0, -46), (0, 0, 0), 1.0), ((0, 0, 44), (0, 0, 0), 1.0), ((0, 0, 0), (0, -7, 0), 1.0), ((0, 0, -41), (0, 0, 0), .98))
    tr(o, *TR)
    vue(52, 32, -4)
    c = pt((0, -20, 22), *TR)
    b = pt((0, 0, 2), *TR)

    def av(T):
        for r, k in ((.62, .8), (.82, .55), (1.02, .35)):
            anneau(T, b + (0, .05), r, .035, (1, .62, .28), .30, k * .8, 4, .5)
        poudre_(T, 1.2 * np.exp(-((np.hypot(X - b[0], (Y - b[1] - .02) / .32) - .86) / .20) ** 2), (.62, .42, .26), 6, 2.4, .85)
        for s in (1, -1):                                   # elle tremble
            for i in range(3):
                x = s * (.66 + i * .10)
                filet_(T, [(x - s * .02, .42 - i * .05), (x + s * .03, .20), (x + s * .08, -.10 - i * .05)], [.004, .013, .004], (1.6, .95, .42), .75 - i * .2, 1.2)

    def ap(T):
        m = np.exp(-((np.hypot(X - b[0], (Y - b[1] - .02) / .32) - .86) / .16) ** 2) * sstep(b[1] + .08, b[1] - .08, Y)
        poudre_(T, 1.15 * m, (.80, .56, .36), 9, 2.6, .85)
        halo(T, c + (0, -.12), .28, (1.6, .72, .18), .35, 1.5)
        etincelles(T, 22, b, 1.0, (1, .70, .32), 5, None, .5, .005, .035, 1.6, .5)
    signe_("marteleur", o, "soie", 49, (0, .1), av=av, ap=ap, expo=1.65, omb=(-60, .3))


@cle("chance")
def chance():
    """Un trefle brode sur un plastron."""
    base()
    matiere("cuir_p", (.230, .080, .036), .46, lo=.45, hi=1.8, clair=(.85, .46, .22), sombre=(.022, .006, .003), ao=8, relief=.6, vernis=.25)
    dore("or_", (.86, .52, .15), .22)
    nacre("nacre", 1.0, .38)
    mk("fil", (.92, .66, .32), .5)
    v = Vol((-46, -30, -46), (46, 24, 50), .7)
    g = buste(v)
    R, cou, emm = bords_buste(v, -40)
    D = (g.D + bruit_v(v, 9, .5, 3)).astype(np.float32)
    o = [plaque(v, D, -1.5, 1.4, np.maximum(R, v.Y - 9), "cuir_p", 60000, 1.0)]
    o.append(filet(v, D, 1.4, np.maximum(R, v.Y - 9) + 1.0, 1.5, "or_", 14000))
    o.append(plaque(v, D, .2, 2.6, np.maximum(np.maximum(np.abs(v.Z + 26 - .006 * v.X ** 2) - 3.6, R), v.Y - 8), "or_", 9000, .6))
    c0 = o[0]
    gg = rg(6)
    L_ = []
    F1, F2, F3 = np.array((.018, .125, .030)), np.array((.10, .42, .060)), np.array((.50, .86, .20))
    for k in range(4):                                      # quatre folioles en coeur, au point de satin
        a = math.radians(45 + 90 * k + 4)
        u, w = np.array((math.cos(a), math.sin(a))), np.array((-math.sin(a), math.cos(a)))
        for s in (1, -1):
            for i in range(46):
                t = (i + .5) / 46
                l = 2.5 + 17.5 * t
                b = 9.6 * math.sin(PI * min(1, t * .93 + .03)) ** .75
                if t > .82:
                    l = l + 0
                p0 = u * l + w * s * .5
                p1 = u * (l + 3.2 - (1 - t) * 1.0) + w * s * max(b, .8)
                P = np.array([p0 + (p1 - p0) * q for q in np.linspace(0, 1, 5)])
                Q = colle(c0, np.c_[P[:, 0], 0 * P[:, 0], P[:, 1] + 6.0], (0, -1, 0), .9)
                Q[1:4, 1] -= (.7, 1.1, .7)
                q = gg.uniform(.8, 1.2)
                L_.append((Q, .52, (F1 if s > 0 else F1 * 1.4) * q, (F2 * (1.0 if s > 0 else .62) + F3 * .35 * (i % 3 == 0)) * q))
    o.append(brins(L_, "nacre", 3, 8, .5, .1, 3, .03))
    ti = colle(c0, [(x, 0, z) for x, z in lisse2([(0, 6), (2, -4), (-1, -12), (4, -20)], 40)], (0, -1, 0), 1.0)
    o.append(tu(ti, [1.3, 1.5, 1.4, .8], 8, "nacre"))
    peint_(o[-1], F2, .03)
    for k in range(4):                                      # nervures d'or
        a = math.radians(45 + 90 * k + 4)
        P = colle(c0, [(math.cos(a) * l, 0, math.sin(a) * l + 6.0) for l in np.linspace(1, 19, 16)], (0, -1, 0), 1.9)
        o.append(tu(P, [.8, .7, .3], 7, "fil"))
    o.append(H.blob(tuple(colle(c0, [(0, 0, 6)], (0, -1, 0), 1.6)[0]), 2.2, "or_", sub=3))
    a = np.linspace(0, 2 * PI, 90)                          # un cercle de points autour
    P = colle(c0, np.c_[np.cos(a) * 25.5, 0 * a, np.sin(a) * 25.5 + 6.0], (0, -1, 0), .8)
    for i in range(0, 88, 4):
        if P[i][1] < 2:
            o.append(tu([P[i] + (0, 1.6, 0), P[i + 1] - (0, .9, 0), P[i + 2] - (0, .9, 0), P[i + 3 if i + 3 < 90 else 0] + (0, 1.6, 0)], .85, 7, "fil", 10))
    TR = (((0, 0, -4), (0, 0, 0), 1.18), ((0, 0, 0), (-5, 0, 20), 1.0), ((0, 0, 0), (0, -6, 0), 1.0))
    tr(o, *TR)
    vue(50, 32, 0)
    c = pt((0, -20, 6), *TR)

    def ap(T):
        halo(T, c, .42, (.45, 1.1, .25), .32, 1.6)
        etoile(T, pt((-10, -21, 17), *TR), .17, (2.2, 2.6, 1.4), .85, 0, .08)
        etoile(T, pt((13, -18, -2), *TR), .09, (2.2, 2.6, 1.4), .7, 0, .1)
        poussiere(T, 20, (1.5, 2.2, .7), 6)
    signe_("chance", o, "soie", 50, (0, .05), ap=ap, expo=1.65, omb=(-60, .3))


@cle("grand_froid")
def grand_froid():
    """Un souffle de givre qui fige une main."""
    base()
    cuir("gant", (.360, .150, .060), lo=.38, hi=1.8, bump=.6, bump_scale=.7)
    cuir("gant2", (.150, .050, .030), hi=2.2)
    mk("fil", (.92, .66, .30), .5)
    dore("or_", (.86, .52, .15), .22)
    matiere("gel", (.46, .68, .86), .16, lo=.7, hi=1.3, clair=(1, 1, 1), sombre=(.06, .16, .30), ao=4, vernis=.9, emis=.10, relief=.6, ech_r=.8)
    gemme("cristal_", (.06, .26, .55), (.45, .82, 1.0), (1, 1, 1), 1.0, .08, .04, .5)
    m, H_ = main_(((16, 26, 22), (10, 24, 22), (14, 28, 24), (20, 30, 26)), [(8, -2, -8), (18.5, -7, -4), (26, -12, 4), (30, -17, 12)], 1.55, "gant", "cuir", poignet=-34)
    v, D = H_["v"], H_["D"]
    k = v.Z + 6 + 5 * np.sin(v.X * .4) + 4 * bruit_v(v, 7, 1, 3)              # le gel a gagne jusqu'au poignet
    G = np.maximum(D - .9 - .8 * np.abs(bruit_v(v, 3.2, 1, 5, 3)), -k * .5)
    m.append(v.mesh(G.astype(np.float32), M["gel"], 70000))
    m += manchette("gant2", -30, -66, 12, 18, 6, 1.6, "or_", 3, .82, 1.0)
    g = rg(5)
    P0 = [p for P in H_["DO"] + [H_["PO"]] for p in P[1:]]
    for i in range(34):                                     # aiguilles de glace, couchees par le souffle
        p = P0[g.integers(len(P0))] + g.normal(size=3) * 1.8
        d = V3(1.0, -.25, .10) + g.normal(size=3) * .42
        m.append(vers(taille(g.uniform(7, 20), g.uniform(1.0, 2.6), i, "cristal_", 4), tuple(p), tuple(d)))
    TM = (((0, 0, 0), (0, 0, -24), 1.02), ((0, 0, 0), (0, 16, 0), 1.0), ((8, 0, -7), (0, 0, 0), 1.0))
    # le souffle vient de la gauche : dans le repere de la main, +X est a peu pres sous le vent
    tr(m, *TM)
    vue(52, 32, 3)
    point((-30, -26, 26), (.45, .78, 1), 20, 8)
    c = pt((0, 0, 24), *TM)

    def souffle(T, op, seed, w=1.0):
        for y0, y1, y2, r in ((.62, .42, .36, .13), (.44, .22, .10, .16), (.22, .06, -.12, .11), (.78, .62, .62, .08)):
            I, t, s = trait([(-1.15, y0), (-.62, y1 + .05), (-.10, y1), (.42, y2 + .06), (1.0, y2 + .16)], [r * .5 * w, r * w, r * 1.3 * w, r * 1.5 * w, r * .6 * w], 34, bruit(X * 3, Y * 3, 3, seed) * .07, bruit(X * 3, Y * 3, 3, seed + 1) * .07)
            st = np.clip(.5 + 1.5 * bruit(s * 3.0 + seed, t * 2.2, 4, seed + 4), 0, 1.2)
            q = np.clip(I, 0, 1) ** .8
            T.ajoute(flou(q, 16) * .25 * op, (.25, .75, 1.4))
            T.couvre(rampe(np.clip(.25 + .75 * st * q, 0, 1), [(0, (.02, .10, .24)), (.4, (.12, .45, .95)), (.75, (.65, 1.35, 2.0)), (1, (1.9, 2.4, 2.7))]), q * st * op)

    def av(T):
        halo(T, (-.55, .4), .7, (.35, .85, 1.5), .6, 1.7)
        souffle(T, .85, 5)

    def ap(T):
        souffle(T, .30, 11, .7)
        halo(T, c, .5, (.35, .85, 1.5), .30, 1.7)
        LD.flocons(T, 60, 6, .9)
        for p in ((-2, -6, 46), (18, -6, 38), (-18, -6, 30)):
            etoile(T, pt(p, *TM), .10, (1.9, 2.4, 2.8), .8, 0, .09)
    signe_("grand_froid", m, "soie", 51, (.2, 0), av=av, ap=ap, expo=1.45, omb=(-50, .2), lum=dict(g=(.45, .80, 1), kg=11), lg=(.9, 1.7, 2.6))


@cle("collection")
def collection():
    """Un coffret a bobines ouvert, deux brillent."""
    base()
    bois("bois_r", (.200, .064, .030), hi=2.0)
    bois("wood", (.480, .280, .140), lo=.5, hi=1.6)
    laiton("laiton", (.600, .340, .100), .24, lo=.32)
    etoffe_("velours", (.095, .012, .030), .8, clair=(.45, .10, .16))
    COUL = dict(a=(.085, .160, .300), b=(.420, .360, .260), c=(.330, .050, .050), d=(.060, .200, .130), e=(.260, .110, .330), f=(.45, .22, .07), g=(.12, .12, .14))
    for k, c in COUL.items():
        matiere("f_" + k, c, .5, lo=.5, hi=1.5, ao=3, sombre=tuple(np.array(c) * .1))
    lumi("vif1", (1.0, .60, .14), 5.0)
    lumi("vif2", (1.0, .26, .10), 5.0)
    W, D_, H_ = 42, 30, 15
    o = []
    for x, y, w, d in ((0, -D_, W * 2 + 5, 3.2), (0, D_, W * 2 + 5, 3.2), (-W, 0, 3.2, D_ * 2), (W, 0, 3.2, D_ * 2)):
        o.append(place(block(w, d, H_ + 6, int(abs(x) + y + 40), M["bois_r"], 9, .35), (x, y, -H_)))
    o.append(place(block(W * 2, D_ * 2, 3, 5, M["velours"], 9, .1), (0, 0, -H_ + 1)))
    for x in (-14, 14):
        o.append(place(block(1.6, D_ * 2, H_ + 2, 6, M["bois_r"], 9, .2), (x, 0, -H_ + 1)))
    o.append(place(block(W * 2, 1.6, H_ + 2, 7, M["bois_r"], 9, .2), (0, 0, -H_ + 1)))
    for x in (-W, W):                                       # coins de laiton, fermoir
        for y in (-D_, D_):
            o.append(place(block(7.6, 7.6, 6.4, 3, M["laiton"], 9, .3), (x, y, 1.4)))
            o.append(place(block(7.6, 7.6, 5, 3, M["laiton"], 9, .3), (x, y, -H_ - .6)))
    o.append(place(block(9, 2.6, 9, 4, M["laiton"], 9, .3), (0, -D_ - 1.8, -4)))
    o.append(boulon((0, -D_ - 3.6, .6), 2.0, "bois_r"))
    couv = [block(W * 2 + 6, 3.6, D_ * 2 + 4, 9, M["bois_r"], 9, .35), place(block(W * 2 - 3, 1.2, D_ * 2 - 6, 10, M["velours"], 9, .1), (0, -2.3, 5))]
    couv += [place(etoile8(17, 1.6, "laiton", 2000), (0, -3.6, D_ + 2))]
    o += pose(couv, (0, D_ + 1.0, 6), (-17, 0, 0))
    K_, C = [("a", "vif1", "b"), ("c", "d", "vif2")], []
    vif = []
    for j, L in enumerate(K_):
        for i, k in enumerate(L):
            x, y = (i - 1) * 28, (.5 - j) * 29.5 * 1.0
            b = bobine(13.5, 11, "wood", k if k.startswith("vif") else "f_" + k, 1.0, 2, i + j * 3, 5.2, 3.6)
            z = 5 if k.startswith("vif") else -1
            o += pose(b, (x, y, z), (6 * (-1) ** i, 5 * (-1) ** j, 0))
            if k.startswith("vif"):
                vif.append((V3(x, y, z), (1, .6, .16) if k == "vif1" else (1, .28, .10)))
    TR = (((0, 0, -4), (0, 0, 28), .93), ((1, 0, -4), (0, 0, 0), 1.0))
    tr(o, *TR)
    vue(52, 32, 32)
    for p, c in vif:
        point(tuple(place_pts(np.array([p + (0, -4, 24)]), *TR)[0]), c, 20, 6)

    def ap(T):
        for p, c in vif:
            q = pt(tuple(p + (0, 0, 3)), *TR)
            c = np.array(c)
            halo(T, q, .30, tuple(c * 1.7), .62, 1.5)
            filet_(T, [q, q + (0, .62)], [.16, .02], tuple(c * 1.2), .35, 1.3)
            etoile(T, q + (0, .06), .17, tuple(c * 1.6 + 1.0), .85, 0, .08)
        poussiere(T, 22, (2.2, 1.4, .6), 5, (-.6, .6, -.2, .9))
    signe_("collection", o, "soie", 52, (0, .1), av=au_sol(-.72, .8, .12, .8), ap=ap, expo=1.6)


@cle("tour_de_garde")
def tour_de_garde():
    """Une petite tourelle de bois et de laiton sur trois pattes."""
    base()
    bois("wood", (.270, .125, .058), lo=.4, hi=1.9)
    laiton("laiton", (.600, .340, .100), .24, lo=.32)
    ferre("fer_", (.120, .110, .115), .36)
    matiere("toit", (.330, .060, .036), .5, lo=.5, hi=1.7, clair=(.95, .42, .24), ao=5, relief=.5)
    lumi("oeil", (1.0, .62, .18), 9.0)
    mk("trou", (.008, .005, .004), .9)
    o = []
    n = 14
    for i in range(n):                                      # corps de douelles
        a = i * 2 * PI / n
        q = block(7.0, 3.0, 40, 20 + i, M["wood"], 9, .5)
        V = getV(q)
        b = 1 + .12 * np.sin(V[:, 2] / 40 * PI)
        V[:, 1] -= 15.5 * b
        V[:, 0] *= b
        setV(q, V)
        o.append(place(q, (0, 0, -10), (0, 0, math.degrees(a))))
    for z, r in ((-7, 17.6), (10, 19.4), (27, 17.7)):
        o.append(place(lathe([(r - 1, -1.8), (r + .6, -1.4), (r + 1, 0), (r + .6, 1.4), (r - 1, 1.8)], 70, M["laiton"], cap=False), (0, 0, z)))
        for k in range(10):
            a = k * 2 * PI / 10 + .2
            o.append(boulon((math.cos(a) * (r + .8), math.sin(a) * (r + .8), z), .95, "fer_", (math.cos(a), math.sin(a), 0)))
    o.append(place(lathe([(22, 0), (23, 1.4), (19, 8), (12, 17), (5, 26), (2.4, 30), (3.2, 32.5), (1.6, 35), (.01, 40)], 12, M["toit"], smooth=False), (0, 0, 30)))
    o.append(place(rond(22.4, 1.3, "laiton", (0, 0, 0), (0, 0, 0)), (0, 0, 30.6)))
    o.append(H.blob((0, 0, 64), 2.6, "laiton", sub=3))
    k = [lathe([(6.8, -6), (6.8, 6), (7.6, 8), (5.4, 10), (5.4, 27), (6.8, 28), (7.4, 31), (6.6, 33), (4.4, 33), (4.4, 10), (.01, 10)], 40, M["laiton"])]           # le canon
    k.append(place(lathe([(.01, 0), (4.4, 0)], 30, M["trou"]), (0, 0, 26)))
    for z in (13, 20):
        k.append(place(rond(5.7, .8, "fer_", (0, 0, 0), (0, 0, 0)), (0, 0, z)))
    for q in k:
        vers(q, (0, -12, 7), (0, -1, .14))
    o += k
    o += [place(lathe([(5.8, -1), (7.0, -.5), (7.2, .8), (5.8, 1.8), (4.8, 1.2)], 40, M["laiton"], cap=False), (0, -17.2, 21), (90, 0, 0)), place(H.blob((0, 0, 0), (4.8, 1.8, 4.8), "oeil", sub=4), (0, -16.8, 21))]
    for i in range(3):                                      # trois pattes articulees
        a = -PI / 2 + PI / 3 + i * 2 * PI / 3
        d = V3(math.cos(a), math.sin(a), 0)
        g_, f = d * 30 + (0, 0, -8), d * 37 + (0, 0, -42)
        o += [displace_(H.limb([tuple(d * 13 + (0, 0, -9)), tuple(g_)], [3.4, 3.0], "wood", 12, 20, .3), .3, 4, i), displace_(H.limb([tuple(g_), tuple(f)], [3.0, 2.4], "wood", 12, 20, .3), .3, 4, i + 4)]
        o.append(H.blob(tuple(g_), 4.4, "laiton", sub=3))
        o.append(boulon(tuple(g_ + (0, -3.8, 0)), 1.7, "fer_"))
        o.append(pique(tuple(f + (0, 0, 2)), tuple(V3(0, 0, -1) + d * .2), 11, 3.0, "fer_"))
        o.append(place(rond(3.2, .9, "laiton", (0, 0, 0), (0, 0, 0)), tuple(f + (0, 0, 2))))
    o.append(place(lathe([(.01, -5), (12, -4), (15, 0), (15, 2), (.01, 2)], 50, M["laiton"]), (0, 0, -11)))
    TR = (((0, 0, -6), (0, 0, 34), .88), ((0, 0, -1), (0, 0, 0), 1.0))
    tr(o, *TR)
    vue(52, 32, 8)
    c, b = pt((0, -20, 21), *TR), pt((0, -45, 12), *TR)
    pl = place_pts(np.array([(0., -30, 21)]), *TR)[0]
    point(tuple(pl), (1, .62, .2), 7, 3)

    def av(T):
        au_sol(-.88, .7, .10, .8)(T)
        u = (b - c) + (.0, -.02)
        filet_(T, [c, c + u / np.linalg.norm(u) * 1.6], [.05, .42], (1.2, .62, .16), .42, 1.4)

    def ap(T):
        halo(T, c, .20, (1.9, 1.0, .28), .75, 1.5)
        etoile(T, c, .17, (2.6, 2.0, 1.1), .8, 0, .08)
        poussiere(T, 14, (2.2, 1.5, .6), 5, (-.9, .4, -.6, .6))
    signe_("tour_de_garde", o, "soie", 53, (0, .1), av=av, ap=ap, expo=1.6)


@cle("meche")
def meche_():
    """Une meche allumee tres courte, une grosse etincelle."""
    base()
    matiere("cuivre", (.520, .200, .075), .28, 1.0, lo=.45, hi=1.6, clair=(1, .74, .44), sombre=(.040, .009, .003), ao=6, rayures=.4, relief=.4, patine=(.05, .15, .10), seuil=.24)
    ferre("fer_", (.085, .080, .090), .36)
    laiton("laiton", (.600, .340, .100), .24)
    matiere("chanvre", (.420, .270, .140), .85, lo=.5, hi=1.5, ao=3, sombre=(.04, .016, .006))
    lumi("braise", (1.0, .50, .10), 14.0)
    mk("suie", (.016, .010, .008), .95)
    b = displace_(ico(6, M["cuivre"]), 0, 4, 1)
    setV(b, getV(b) * 33)
    o = [displace_(b, .5, 7, 3)]
    for r in ((0, 0, 0), (0, 90, 0), (90, 0, 0)):
        a = np.linspace(0, 2 * PI, 200)
        w = lathe([(32.4, -3.2), (34.2, -2.6), (34.4, 2.6), (32.4, 3.2)], 160, M["fer_"], cap=False)
        o.append(place(w, (0, 0, 0), r))
    for i in range(24):
        a = i * 2 * PI / 24
        for d in (V3(math.cos(a), math.sin(a), 0), V3(0, math.cos(a), math.sin(a)), V3(math.cos(a), 0, math.sin(a))):
            if d[1] < .3 and max(abs(d)) < .985:
                o.append(boulon(tuple(d * 34.2), 1.5, "laiton", tuple(d)))
    o.append(place(lathe([(.01, -2), (13, -2), (14.2, 0), (13.2, 2.6), (9.4, 4), (8.8, 9), (10.2, 10.5), (9.6, 12.5), (6.0, 13), (5.4, 9), (.01, 8)], 60, M["laiton"]), (0, 0, 32)))
    f = [(0, 0, 38), (0, 0, 45), (2, -1, 50), (6, -2, 53)]
    o += corde(f, 3.0, "chanvre", 3, 4)
    o.append(H.blob((7.4, -2.2, 54), (3.6, 3.4, 3.4), "braise", sub=3))
    o.append(H.blob((4.6, -1.8, 52.6), (3.4, 3.2, 3.0), "suie", sub=3))
    TR = (((0, 0, -17), (0, 0, 0), 1.0), ((0, 0, 0), (12, 0, 20), 1.02), ((-4, 0, 0), (0, 12, 0), 1.0))
    tr(o, *TR)
    vue(52, 32, 10)
    c = pt((8, -2, 55), *TR)
    point(tuple(place_pts(np.array([(8., -14, 60)]), *TR)[0]), (1, .60, .20), 46, 4)

    def av(T):
        halo(T, c, .75, (1.8, .75, .16), .9, 1.6)
        rayons(T, c, (2.0, 1.1, .35), .8, 5, 6, 1.1)

    def ap(T):
        g = rg(7)                                           # la grosse etincelle : une gerbe d'aiguilles de lumiere
        for i in range(46):
            a = g.uniform(0, 2 * PI)
            l = g.uniform(.14, .52) * (1 + .3 * (i % 5 == 0))
            u = np.array((math.cos(a), math.sin(a)))
            filet_(T, [c + u * .03, c + u * l], [.012, .0015], (2.2, 1.35, .40), g.uniform(.5, 1.1), 1.0, 6)
        halo(T, c, .30, (2.2, 1.2, .32), .85, 1.4)
        halo(T, c, .10, (3.0, 2.6, 1.9), 1.0, 1.6)
        etoile(T, c, .46, (2.8, 2.1, 1.1), .9, 14, .06)
        etincelles(T, 46, c, .95, FEU, 5, None, .5, .0065, .05, 2.5, .25)
    signe_("meche", o, "soie", 54, tuple(c), k=.8, av=av, ap=ap, expo=1.6, omb=(-60, .2))


# ================================================================== Lancement
if __name__ == "__main__":
    import traceback
    for quoi in sys.argv[sys.argv.index("--") + 1:]:
        for n in MES_LOTS.get(quoi) or quoi.split(","):
            if n not in L2.DESSINS:
                log("pas encore dessine", n)
                continue
            try:
                L2.DESSINS[n]()
            except Exception:
                traceback.print_exc()
                log("Error", n)
    log("FINI")
