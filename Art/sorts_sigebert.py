"""Les cinq icones de sorts de Sigebert (256 x 256).

P Cuir   0 Charge   1 Grand moulinet   2 Gel des glands   3 Boulet du roi
Lancer : pool.ps1 'sorts_sigebert:P 0 1 2 3'   puis   'sorts_sigebert:planche'
"""
import math
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np
import icones as I
from icones import *
from icones import PI, S, X, Y
from sorts_theodule import morceaux, recadre, figure, ombre_chinoise, eclat_, seg_, lance

I.vecu = sys.modules["vecu"]
TAU_ = 2 * PI
OR = [(0, (.030, .012, .001)), (.25, (.30, .14, .010)), (.55, (1.15, .66, .070)), (.82, (2.2, 1.60, .42)), (1, (3.0, 2.7, 1.6))]
VIN = [(0, (.030, .002, .004)), (.25, (.26, .012, .026)), (.55, (1.05, .085, .10)), (.82, (2.2, .75, .45)), (1, (3.0, 2.0, 1.3))]
GIVRE = [(0, (.004, .014, .030)), (.25, (.040, .140, .260)), (.55, (.30, .72, 1.10)), (.82, (1.25, 1.85, 2.2)), (1, (2.7, 2.9, 3.0))]
FEU_ = [(0, (.035, .006, .001)), (.25, (.36, .060, .005)), (.55, (1.35, .42, .040)), (.82, (2.4, 1.30, .28)), (1, (3.0, 2.5, 1.3))]


def matiere_(q):
    return q.data.materials[0].name if q.data.materials else ""


def p():
    """Cuir : le plastron cabosse se met a luire, intact au milieu des coups."""
    import h_sigebert as C_
    o, _ = C_.champion77()
    b = [q for q in morceaux(o, (-30, -40, 94), (30, 2, 150)) if matiere_(q) in ("plast", "or_", "or_v", "grenat", "cuirn")]
    recadre(b, (0, -14, 119), (0, 0, -24), 1.42, (0, 0, 0))
    vue(50, 30, 2, 0)
    lumiere((1, .94, .82), 3.0, (.55, .30, 1), 8, (.75, .50, 1), 8, (.055, .045, .070))
    im = photo(b)
    T = Toile()
    fond(T, (.007, .003, .018), (.044, .018, .105), (.40, .14, .88), (0, 0), 1.5, .95, 4)
    for R, k, w in ((1.10, .8, .05), (.95, 1.1, .07)):
        anneau(T, (0, 0), R, w, (.66, .36, 1.0), 1.0, k, 3, .4)
    halo(T, (0, 0), .85, (.75, .35, 1.6), .6, 1.9)
    sujet(T, im, (1.6, 1.0, 2.6), (2.0, 1.4, 2.6), .92, .95, 1.5)
    for c, a in (((-.92, .52), 28), ((.94, .30), 158), ((-.80, -.62), -35)):                # les coups glissent dessus
        c = np.array(c)
        d = np.array((math.cos(math.radians(a)), -math.sin(math.radians(a))))
        t, _, _ = trait([c - d * .30, c, c + d * .30], [.002, .040, .002], 14)
        T.ajoute(np.clip(t, 0, 1) ** .7 * 1.5, (2.2, 1.9, 1.3))
        halo(T, c, .16, (2.4, 1.6, .6), .8, 1.5)

    etincelles(T, 30, (0, 0), 1.2, OR, 6, None, .5, .0055, .06, 2.2, .6)
    fini(T, "p77_P")


def a0():
    """Charge : la hure du roi, tete baissee, lancee a fond."""
    import h_sigebert as C_
    o, H_ = C_.champion77()
    b = H_ + [q for q in morceaux(o, (-26, -26, 146), (26, 26, 182)) if matiere_(q) == "crin"]
    recadre(b, (0, -8, 168), (0, 0, 52), 1.58, (-7, 0, -5))
    pose(b, (0, 0, 0), (0, 14, 0))
    vue(50, 30, 4, 0)
    lumiere((1, .90, .80), 3.1, (1, .20, .12), 9, (1, .62, .18), 9, (.090, .055, .060))
    im = photo(b)
    T = Toile()
    fond(T, (.018, .003, .005), (.105, .014, .020), (.80, .14, .08), (.4, 0), 1.4, .9, 6, (6,))
    g = np.random.default_rng(4)
    L = []
    for i in range(15):
        y = -.95 + 1.9 * i / 14 + g.uniform(-.05, .05)
        L.append(([(.35, y * .75), (-.25, y * .9 + g.normal() * .03), (-.8, y + g.normal() * .05), (-1.6, y * 1.1)], [.02, .085, .07, .01]))
    feu(T, L, VIN, 4, .06, .95, 2.0, .4, .45, .85)
    fumee(T, np.clip(1.2 * np.exp(-(((X + .55) / .85) ** 2 + ((Y + .88) / .28) ** 2)), 0, 1), (.070, .034, .024), (.85, .55, .36), 5, 1.4, op=.92)
    sujet(T, im, (2.4, .7, .4), (2.8, 1.8, .6), .80, .95, 1.4)
    L = []
    for R, w in ((.50, .045), (.66, .030)):                                          # l'air se tasse devant le boutoir
        t = np.radians(-14 + np.linspace(-52, 52, 11))
        L.append((np.stack([.34 + np.cos(t) * R, -.16 + np.sin(t) * R * 1.25], 1), np.array([.05, .6, 1, 1, 1, .6, .05]) * w))
    feu(T, L, OR, 6, .03, .95, 3, .0, .5, .9)
    etincelles(T, 34, (-.2, -.6), 1.1, VIN, 6, 170, .5, .006, .09, 2.3, .2)
    fini(T, "p77_0")


def a1():
    """Grand moulinet : le roi au centre, la boule fait tout le tour."""
    import h_sigebert as C_
    o, H_ = C_.champion77()
    b = [q for q in o + H_ if not (getV(q)[:, 0].mean() < -44)]                        # sans le fleau
    recadre(b, (0, 0, 138), (0, 0, 14), 1.02, (0, 8, 4))
    vue(62, 30, 20, 0)
    lumiere((1, .94, .82), 3.2, (.55, .95, .55), 8, (1, .75, .25), 8, (.075, .085, .065))
    im = photo(b)
    base()
    C_.matieres_()
    M.setdefault("sombre", M["cuirb"])
    B_ = C_.boule((0, 0, 0), (.9, .1, .45), 11.6)
    pose(B_, (-30, -34, -24), (0, 0, 0), 1.35)
    vue(62, 30, 20, 0)
    lumiere((1, .94, .82), 3.2, (.55, .95, .55), 8, (1, .75, .25), 8, (.075, .085, .065))
    ib = photo(B_)
    T = Toile()
    c = (0, -.30)
    fond(T, (.006, .012, .005), (.034, .062, .022), (.42, .46, .08), c, 1.5, .95, 9)
    arc(T, c, .98, 5, 178, .20, OR, .46, 0, 4, .85, 1.0, .8)
    sujet(T, im, (.9, 1.6, .7), (2.2, 1.6, .6), .84, .95, 1.4)
    arc(T, c, .98, 340, 214, .27, OR, .46, 0, 3, 1.0, 1.5, .95)
    arc(T, c, .72, 338, 206, .10, OR, .46, 0, 8, .8, 1.2, .85)
    sujet(T, ib, (2.4, 1.6, .5), (2.4, 1.8, .7), 1.10, 1.0, 1.35)
    eclat_(T, np.array((-.93, -.42)), .13, (2.6, 1.9, .7), .7, (200, 250, 160), .20)
    etincelles(T, 36, c, 1.2, OR, 6, None, .5, .0055, .08, 2.3, .4)
    fini(T, "p77_1")


def a2():
    """Gel des glands : trois glands d'or pris d'un coup dans la glace."""
    import h_sigebert as C_
    from h_anouk import glacon
    base()
    C_.matieres_()
    M.setdefault("sombre", M["cuirb"])
    gemme("glace_g", (.004, .035, .080), (.050, .34, .62), (.66, .94, 1.0), 1.25)
    gemme("glace_c", (.030, .15, .22), (.28, .74, .90), (.93, 1.0, 1.0), 1.4)
    g = np.random.default_rng(5)
    A3 = lambda *q: np.array(q, float)
    fond_, o = [], []
    for i in range(15):                                                             # couronne de glacons, plantes de travers
        a = math.radians(-12 + 204 * i / 14) + g.uniform(-.07, .07)
        d = A3(math.cos(a), .25, math.sin(a))
        r = g.uniform(3.8, 6.2)
        fond_.append(glacon(A3(0, 12, -14) + d * 10, A3(0, 6, -14) + d * g.uniform(46, 66), r, .85, "glace_g" if i % 3 else "glace_c", (0, -1, 0), .60))
    for (x, z), d, r in (((-21, 3), (-.42, -.25, 1), 12.0), ((21, 5), (.46, -.25, 1), 11.5), ((0, -15), (.05, -.45, 1), 14.5)):
        o += C_.gland_((x, -10 if x == 0 else 0, z - r * .2), d, r)
    for i in range(9):                                                              # eclats devant, qui mordent les cupules
        x = -40 + 10 * i + g.uniform(-3, 3)
        b = A3(x, -20, -46)
        o.append(glacon(b, b + A3(x * .10 + g.uniform(-4, 4), -3, g.uniform(16, 30)), g.uniform(3.2, 5.4), .85, "glace_c" if i % 2 else "glace_g", (0, -1, 0), .55))
    vue(50, 32, 6, 0)
    lumiere((1, .95, .85), 3.0, (.35, .75, 1), 9, (.60, .90, 1), 9, (.07, .10, .15))
    ia, im = photo(fond_), photo(o)
    T = Toile()
    fond(T, (.003, .009, .020), (.016, .060, .115), (.22, .50, .80), (0, -.1), 1.5, .9, 7, "rayons")
    halo(T, (0, -.1), .9, (.35, .95, 1.6), .9, 1.8)
    sujet(T, ia, (.8, 1.7, 2.4), (.9, 1.8, 2.4), 1.05, .8, 1.3)
    halo(T, (0, 0), .55, (.7, 1.3, 1.8), .55, 1.7)
    sujet(T, im, (1.0, 1.9, 2.6), (1.6, 2.0, 2.2), 1.12, .95, 1.35)
    for p0, p1, w in (((-.72, .62), (-.30, .02), .030), ((.30, .66), (.72, .10), .030), ((-.22, .12), (.26, -.62), .038)):      # reflets du bloc de glace
        t, _, _ = trait([p0, ((p0[0] + p1[0]) / 2 + .02, (p0[1] + p1[1]) / 2), p1], [.004, w, .004], 12)
        T.ajoute(np.clip(t, 0, 1) ** .6 * .85 * (im.a > .2), (.8, 1.5, 1.9))
    fumee(T, np.clip(1.1 * np.exp(-((X / 1.1) ** 2 + ((Y + 1.0) / .20) ** 2)), 0, 1), (.10, .22, .34), (.85, 1.1, 1.25), 7, 1.5, op=.85)
    etincelles(T, 34, (0, 0), 1.2, GIVRE, 6, None, .5, .0055, .05, 2.3, .4)
    fini(T, "p77_2")


def a3():
    """Boulet du roi : la boule de fer arrive droit sur vous, la chaine cassee derriere."""
    import h_sigebert as C_
    base()
    C_.matieres_()
    M.setdefault("sombre", M["cuirb"])
    o = C_.boule((0, 0, 0), (-.60, .35, .72), 11.6)
    pose(o, (6, 0, -5), (0, 0, 0), 2.35)
    h = np.array((-.60, .35, .72))
    h /= np.linalg.norm(h)
    P = [np.array((6, 0, -5)) + h * d + np.array((0, 0, w)) for d, w in ((37, 0), (52, 3), (68, 0), (92, 5))]
    o += C_.chaine_([tuple(q) for q in P], 5.6, "fer_s", .78, 7, 11, .82)
    vue(50, 34, 0, 0)
    lumiere((1, .92, .80), 3.1, (1, .45, .08), 9, (1, .55, .12), 9, (.085, .065, .070))
    im = photo(o)
    T = Toile()
    c = np.array((.12, -.10))
    u = np.array((.64, -.77))
    fond(T, (.014, .007, .003), (.085, .040, .010), (.95, .46, .06), tuple(c), 1.5, .95, 5, "rayons")
    g = np.random.default_rng(4)
    L = []
    for i in range(15):                                                            # trainee de feu vers l'arriere
        a = g.uniform(-.75, .75)
        n = np.array((-u[1], u[0]))
        q = c + n * a * .62
        L.append(([q + u * .10, q - u * .50 + n * a * .10, q - u * 1.0 - n * a * .15 + n * g.normal() * .05, q - u * 1.7], [.10, .16, .10, .01]))
    feu(T, L, FEU_, 5, .08, 1.05, 2.4, .42, .7, .92)
    sujet(T, im, (2.6, 1.5, .4), (2.8, 1.6, .5), 1.12, .95, 1.4)
    L = []
    for R, w in ((.76, .10), (.93, .07)):                                            # onde de choc devant elle
        t = np.radians(-50 + np.linspace(-82, 82, 13))
        L.append((np.stack([c[0] + np.cos(t) * R, c[1] + np.sin(t) * R], 1), np.array([.05, .6, 1, 1, 1, .6, .05]) * w))
    feu(T, L, FEU_, 6, .03, 1.0, 3, .0, .5, .90)
    etincelles(T, 48, tuple(c), 1.3, FEU_, 6, None, .5, .0065, .10, 2.4, .5)
    fini(T, "p77_3")

SORTS = dict(zip("P0123", (p, a0, a1, a2, a3)))

if __name__ == "__main__":
    lance(SORTS, ["p77_P", "p77_0", "p77_1", "p77_2", "p77_3"], "sorts_p77")
