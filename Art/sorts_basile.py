"""Les cinq icones de sorts de Basile (256 x 256), dans la peinture de icones.py.

P Herisse   0 Piquants plantes   1 Boule   2 Champ de piquants   3 Oursin
Lancer : pool.ps1 -Max 2 -Timeout 900 'sorts_basile:P 0 1 2 3'   puis   'sorts_basile:planche'
"""
import math
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np
import h_basile as B_
import icones as I
from icones import *
from icones import H, M, PI, S, X, Y

I.vecu = sys.modules["vecu"]
TAU_ = 2 * PI
PAILLE = (1.0, .90, .42)
MIEL = [(0, (.014, .018, .004)), (.25, (.17, .17, .030)), (.55, (.95, .78, .20)), (.82, (1.9, 1.65, .80)), (1, (2.8, 2.7, 2.0))]
G_, D_ = (2.7, 2.2, .9), (.75, 1.5, .85)                                         # contre-jours : miel a gauche, sous-bois a droite
LUM = dict(cle=(1, .95, .84), kc=2.6, g=(1, .82, .38), kg=9, d=(.40, .85, .50), kd=6, amb=(.070, .090, .070))
A3 = lambda *q: np.array(q, float)


def halo(T, c, r, coul, k=1.0, p=1.6, ecr=1.0):
    I.halo(T, c, r, coul, k * (.55 if r > .3 else .9), p, ecr)


def rayons(T, c, coul, k=1.0, *a):
    I.rayons(T, c, coul, k * .60, *a)


def sujet(T, im, g=None, d=None, expo=1.0, ombre=.75, detail=1.0):
    I.sujet(T, im, g, d, expo * .84, ombre, detail, .75, .75)


def mat_(lueur=1.0):
    base()
    sys.modules["atelier"].MOTIFS.clear()                                             # les images d'avant sont parties avec la scene
    B_.matieres_()
    nacre("crin", lueur, .34)
    mk("mousse_", (.060, .105, .030), .8, lo=.5, hi=1.8, edge=1.0, scale=.09, ao=8, bump=.3)
    mk("terre", (.080, .055, .036), .85, lo=.5, hi=1.7, edge=1.2, scale=.08, ao=9, bump=.3)


def bois(T, c=(0, 0), k=1.0, seed=3, genre="spirale"):
    fond(T, (.004, .010, .006), (.016, .040, .022), (.085, .150, .040), c, k, .85, seed, genre)


def dards(P, D, L, R, seed=1, ecart=.0, lueur=.5, chute=0.0, seg=9):
    return B_.piquants(P, D, L, R, seed, None, ecart=ecart, chute=chute, lueur=lueur, seg=seg)


def p():
    """Herisse : Basile de face, le sourcil bas, toute la criniere dressee qui part en eclats."""
    mat_()
    _, T_ = B_.tete_porc_epic()
    from atelier import E0
    for q in T_:
        setV(q, getV(q) - E0 - (0, 0, -3.0))
    cr = []
    for rg, (n, r0, L, y, R) in enumerate(((23, 7, 34, 9, 1.9), (19, 7, 27, 5, 1.7), (15, 7, 20, 2, 1.5))):
        a = np.linspace(-.48, PI + .48, n) + (.05 if rg % 2 else 0)
        D = np.stack([np.cos(a), 0 * a - .16 + .04 * rg, np.sin(a)], 1)
        cr.append(dards(A3(0, y, 2) + D * r0, D, L, R, 5 + rg, .05, .55))
    o = T_ + cr
    pose(o, (0, 0, 0), (0, 0, -16))
    pose(o, (0, 0, -7), (6, 0, 0), 1.42)
    vue(56, 34)
    lumiere(**LUM)
    im = photo(o)
    T = Toile()
    c = np.array((0, -.02))
    bois(T, tuple(c), 1.5, 4, "rayons")
    halo(T, (0, .1), .90, (.95, .78, .20), .9, 1.9)
    rayons(T, (0, .05), (1.8, 1.5, .5), 1.4, 5, 9, 1.4)
    sujet(T, im, G_, D_, 1.45, 1.0, 1.35)
    g = np.random.default_rng(4)
    for i in range(13):                                                           # piquants renvoyes
        a = -.3 + (PI + .6) * (i + .5) / 13 + g.normal() * .05
        u = np.array((math.cos(a), math.sin(a)))
        r = g.uniform(.80, .98)
        k, _, _ = trait([c + u * (r - .12), c + u * r, c + u * (r + .26)], [.004, .022, .001], 4)
        T.ajoute(flou(np.clip(k, 0, 1), 5) * .6, (1.4, 1.1, .3))
        T.ajoute(np.clip(k, 0, 1) ** .7 * 1.3, (2.7, 2.5, 1.7))
    etincelles(T, 30, tuple(c), 1.25, MIEL, 6, None, .5, .0055, .07, 2.2, .55)
    fini(T, "p46_P")


def a0():
    """Piquants plantes : trois piquants dans un bouclier de chene ; l'un eclate deja."""
    mat_()
    o = []
    for i in range(7):                                                            # planches
        x = -45 + 15 * i
        h = math.sqrt(max(0, 53 ** 2 - x * x))
        if h > 8:
            o.append(B_.tailler(B_.poutre([(x, 4, -h), (x, 4, h)], [7.2], [4.0], "if_" if i % 2 else "if2", (0, 1, 0), 6, 12, 12, 20), 6, .5))
    a = np.linspace(0, TAU_, 65)
    o += [tu(np.stack([np.cos(a) * 52, 0 * a + 1, np.sin(a) * 52], 1), 4.4, 12, "fer"), H.blob((0, -2, 0), (13, 7, 13), "laiton", sub=4)]
    for i in range(12):
        q = (i + .5) * TAU_ / 12
        o.append(H.blob((math.cos(q) * 52, -3.4, math.sin(q) * 52), (2.6, 2.0, 2.6), "laiton", sub=2))
    P = [(-20, -1, 20), (22, -1, 4), (-7, -1, -27)]
    D = [(-.42, -1, .52), (.52, -1, .36), (-.10, -1, -.42)]
    d = [dards([A3(*q) + unit_(e) * -8], [unit_(e)], [72], [5.2], 3 + i, 0, .9, 0, 12) for i, (q, e) in enumerate(zip(P, D))]
    pose(o + d, (0, 0, 0), (0, 0, 13))
    pose(o + d, (0, 0, -2), (-8, 0, 0), .97)
    vue(56, 32)
    lumiere(**LUM)
    im, ip = photo(o), photo(d)
    T = Toile()
    bois(T, (0, 0), 1.3, 6)
    halo(T, (0, 0), .85, (.75, .62, .16), .8, 2.0)
    sujet(T, im, G_, D_, 1.10, .95, 1.35)
    g = np.random.default_rng(6)
    W = lambda q: (np.asarray(q, float) @ rot(0, 0, 13).T) @ rot(-8, 0, 0).T * .97 + (0, 0, -2)
    for q, r in zip(P, (.50, .36, .36)):                                           # fissures de lumiere au pied
        c = proj([W(q)])[0]
        halo(T, c, r * .85, (1.7, 1.3, .32), 1.0, 1.6)
        for i in range(8):
            a = i * TAU_ / 8 + g.normal() * .15
            u, w = np.array((math.cos(a), math.sin(a))), np.array((-math.sin(a), math.cos(a)))
            k, _, _ = trait([c, c + u * r * .4 + w * g.normal() * .05, c + u * r * .7 + w * g.normal() * .08, c + u * r * g.uniform(.9, 1.2)], [.030, .022, .012, .001], 10)
            T.ajoute(np.clip(k, 0, 1) ** .7 * 1.4, (2.5, 2.1, 1.0))
        halo(T, c, .10, (3, 2.8, 2), 1.2, 1.6)
    sujet(T, ip, G_, D_, 1.55, .95, 1.3)
    etincelles(T, 40, tuple(proj([W(P[0])])[0]), 1.2, MIEL, 6, None, .5, .006, .09, 2.3, .1)
    fini(T, "p46_0")


def unit_(q):
    q = np.asarray(q, float)
    return q / np.linalg.norm(q)


def boule_(R, n, L, r, seed=2, aplat=.55, lueur=.35):
    """Sphere de piquants couches dans le sens du roulement."""
    i = np.arange(n)
    y = 1 - 2 * (i + .5) / n
    a = i * 2.39996
    N = np.stack([np.cos(a) * np.sqrt(1 - y * y), y, np.sin(a) * np.sqrt(1 - y * y)], 1)
    N = N[N[:, 1] < .45]
    t = np.stack([-N[:, 2], 0 * N[:, 0], N[:, 0]], 1)                              # tangente dans le plan XZ
    return [B_.piquants(N * R * .92, N + t * aplat, L, r, seed, None, ecart=.08, chute=0, lueur=lueur, seg=7), H.blob((0, 0, 0), (R, R, R), "crin", sub=4)]


def a1():
    """Boule : Basile roule, il n'y a plus que des piquants."""
    mat_()
    o = boule_(25, 230, 27, 2.3)
    set_col(o[1], "peint", np.tile((*B_.SOMBRE, 0), (len(o[1].data.vertices), 1)).astype(np.float32))
    pose(o, (6, 0, 2))
    c_ = cailloux(16, (2, 0, -46), 44, 3.4, 5, "terre", ouv=130, d0=130, r0=.3)
    vue(56, 34)
    lumiere(**LUM)
    im, ic = photo(o), photo(c_)
    T = Toile()
    c = proj([(6, 0, 2)])[0]
    fond(T, (.004, .010, .006), (.016, .040, .022), (.090, .160, .042), (.1, -.1), 1.4, .9, 6, (8,))
    g = np.random.default_rng(3)
    L = []
    for i in range(9):                                                            # vitesse
        y = g.uniform(-.75, .65)
        L.append(([(.2, y * .9), (-.4, y), (-.9, y * 1.05), (-1.6, y * 1.1)], [.02, .07, .06, .004]))
    feu(T, L, MIEL, 4, .05, .8, 2.2, .3, .6, .75)
    halo(T, c, .95, (.85, .70, .18), .8, 1.9)
    for i in range(3):
        arc(T, tuple(c), .97 - .03 * i, 120 * i + 175, 120 * i + 60, .13, MIEL, 1.0, 0, 3 + i, .95, 1.0, .75)
    sujet(T, ic, G_, D_, 1.3, .8, 1.3)
    sujet(T, im, G_, D_, 1.50, 1.0, 1.4)
    for i in range(3):
        arc(T, tuple(c), .56, 120 * i + 210, 120 * i + 120, .07, MIEL, 1.0, 0, 7 + i, .7, .9, .5)
    f = np.array((c[0] - .05, -.86))
    halo(T, f, .5, (1.6, 1.25, .35), .8, 1.6, .5)
    etincelles(T, 40, tuple(f), 1.2, MIEL, 6, 150, .35, .006, .10, 2.4)
    fini(T, "p46_1")


def a2():
    """Champ de piquants : la terre s'ouvre, une rangee apres l'autre."""
    mat_()
    g = np.random.default_rng(7)
    P, D, L, R = [], [], [], []
    for rg, (y, n, l, r) in enumerate(((-34, 5, 40, 3.6), (-12, 6, 52, 3.8), (14, 7, 60, 3.8), (44, 8, 64, 3.6), (78, 9, 66, 3.4))):
        for i in range(n):
            x = (i - (n - 1) / 2) * 21 + g.uniform(-4, 4)
            P.append((x, y + g.uniform(-5, 5), -4))
            D.append(unit_((x * .009 + g.normal() * .10, -.16 + g.normal() * .06, 1)))
            L.append(l * g.uniform(.78, 1.12))
            R.append(r)
    d = [dards(P, D, L, R, 5, 0, .55, 0, 8)]
    s = []
    for i, q in enumerate(P):                                                      # mottes soulevees
        for k in range(3):
            a = g.uniform(0, TAU_)
            s.append(H.blob((q[0] + math.cos(a) * 6, q[1] + math.sin(a) * 5, -4), (g.uniform(3, 6), g.uniform(3, 5), g.uniform(2, 4)), "terre" if k else "mousse_", sub=2))
    n = 34
    U, V = np.meshgrid(np.linspace(-150, 150, n), np.linspace(-70, 150, n))
    Z = -6 + 1.8 * np.sin(U * .13 + V * .07) * np.cos(V * .11) + g.normal(0, .6, U.shape)
    F = [(i * n + j_, i * n + j_ + 1, (i + 1) * n + j_ + 1, (i + 1) * n + j_) for i in range(n - 1) for j_ in range(n - 1)]
    s.append(mesh("sol", np.stack([U, V, Z], 2).reshape(-1, 3), F, M["mousse_"]))
    vue(54, 42, 22, 0, (0, 0, 16))
    lumiere(**LUM)
    for x, y in ((-26, -10), (24, 0), (0, 34)):
        point((x, y, 3), (1, .82, .30), 26, 5)
    im, is_ = photo(d), photo(s)
    T = Toile()
    bois(T, (0, .3), 1.4, 8)
    halo(T, (0, .45), .85, (.70, .62, .17), .9, 1.9)
    sujet(T, is_, G_, D_, 1.25, .4, 1.3)
    halo(T, (0, -.35), .95, (1.0, .78, .18), .8, 1.8, .5)
    sujet(T, im, G_, D_, 1.55, 1.0, 1.35)
    for q in P[:11]:
        c = proj([(q[0], q[1] - 3, -3)])[0]
        halo(T, c, .13, (1.8, 1.4, .38), .8, 1.6, .55)
    anneau(T, (0, -.30), .96, .030, PAILLE, .46, .9, 3, .4)
    etincelles(T, 36, (0, -.3), 1.1, MIEL, 6, 90, .5, .0055, .07, 2.2)
    fini(T, "p46_2")


def a3():
    """Oursin : l'arquebuse calee au sol crache une gerbe de piquants."""
    mat_()
    o = B_.arquebuse()
    o = [q for q in o if getV(q)[:, 1].min() < -44]                                # la bouche et le bout du canon
    pose(o, (0, 78, -14))
    pose(o, (0, 0, 0), (-30, 0, 0))
    pose(o, (0, 0, 0), (0, 0, 28), 1.75)
    pose(o, (-14, 0, -30))
    ax = unit_((A3(0, -1, 0) @ rot(-30, 0, 0).T) @ rot(0, 0, 28).T)
    if ax[2] < 0:
        ax = ax * (1, 1, -1)
    b = A3(-14, 0, -30) + ((A3(0, -8, 0) @ rot(-30, 0, 0).T) @ rot(0, 0, 28).T) * 1.75
    g = np.random.default_rng(8)
    e1 = unit_(np.cross(ax, (0, 0, 1)))
    e2 = np.cross(e1, ax)
    P, D, L = [], [], []
    for i in range(17):
        a, r = i * 2.39996, math.sqrt((i + .5) / 17)
        d = unit_(ax * .62 + (e1 * math.cos(a) * 1.05 + e2 * math.sin(a)) * r * .80 + A3(.10, 0, .22))
        P.append(b + d * g.uniform(12, 26))
        D.append(d)
        L.append(g.uniform(38, 56))
    d = [dards(P, D, L, 3.2, 6, 0, .9, 0, 8)]
    vue(56, 34)
    lumiere(**LUM)
    point(tuple(b + ax * 8), (1, .82, .30), 50, 6)
    im, ip = photo(o), photo(d)
    T = Toile()
    c = proj([b])[0]
    bois(T, tuple(c), 1.7, 5, "rayons")
    rayons(T, c, (2.0, 1.7, .6), 1.9, 6, 8, 1.7)
    halo(T, c, .95, (.95, .78, .20), 1.0, 1.7)
    sujet(T, im, G_, D_, 1.35, .95, 1.35)
    lg = []
    for i in range(15):
        q = proj([b + D[i] * 60])[0] - c
        q = q / (np.linalg.norm(q) + 1e-6)
        lg.append(([c, c + q * .24, c + q * g.uniform(.4, .7)], [.10, .08, .003]))
    feu(T, lg, MIEL, 5, .07, 1.0, 2.2, .5, .7, .9)
    sujet(T, ip, G_, D_, 1.60, .9, 1.3)
    halo(T, c, .30, (2.6, 2.1, .9), 1.0, 1.5)
    halo(T, c, .10, (3, 2.9, 2.3), 1.3, 1.6)
    etincelles(T, 46, tuple(c), 1.6, MIEL, 6, 60, .8, .006, .10, 2.3)
    fini(T, "p46_3")


SORTS = dict(zip("P0123", (p, a0, a1, a2, a3)))

if __name__ == "__main__":
    for nom in sys.argv[sys.argv.index("--") + 1:]:
        if nom == "planche":
            reset()
            I.bande_(["p46_P", "p46_0", "p46_1", "p46_2", "p46_3"], "sorts_p46", 5)
            continue
        try:
            SORTS[nom]()
        except Exception:
            import traceback
            traceback.print_exc()
            log("Error", nom)
    log("FINI")
