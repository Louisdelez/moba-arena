"""Neuf runes de plus, dans la forge de runes_icones.py (importe, jamais modifie) : meme eclairage, memes matieres, memes formats.

R012 Frenesie (majeure)   R08 Legende : hate   R16 Sixieme sens   R17 Souvenirs macabres   R18 Balise profonde
R19 Chasseur de tresors   R212 Toucher de braise (majeure)   R23 Axiome   R47 Tonique du temps

Lancer : python Art/runes_icones2.py tout | R0.12 R1.6 ... | planche      (python de Blender : numpy suffit)
         ou pool.ps1 'runes_icones2:R0.12' ...
"""
import math
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np
import runes_icones as F
from runes_icones import *

MAJEURES = {(0, 12), (2, 12)}
LISTE = [(0, 12), (0, 8), (1, 6), (1, 7), (1, 8), (1, 9), (2, 12), (2, 3), (4, 7)]


# ================================================================== Pieces
def flambe(g, p, a, L, w, k=1.0, s=1, mont=.13):
    """Flamme qui court le long d'une lame partant de p sous l'angle a ; les pointes montent, comme tout feu."""
    P = [(0, .10 * L), (1.0 * w, .26 * L), (1.55 * w, .46 * L), (1.75 * w, .60 * L), (3.0 * w, .80 * L, 1), (1.70 * w, .76 * L), (1.25 * w, .88 * L), (1.35 * w, 1.0 * L), (2.1 * w, 1.20 * L, 1), (.95 * w, 1.08 * L),
         (.45 * w, 1.16 * L), (.30 * w, 1.42 * L, 1), (-.25 * w, 1.14 * L), (-.75 * w, 1.02 * L), (-1.7 * w, 1.22 * L, 1), (-1.35 * w, .98 * L), (-1.15 * w, .82 * L), (-1.5 * w, .70 * L), (-2.6 * w, .74 * L, 1), (-1.75 * w, .56 * L), (-1.35 * w, .38 * L), (-.85 * w, .22 * L)]
    q = math.radians(a)
    Q = []
    for x, y, *r in P:
        x, y = s * x * k, y * (.90 + .10 * k)
        u = p[0] + x * math.cos(q) - y * math.sin(q)
        u = min(u, .90 + .28 * (u - .90))                                   # jamais coupee par le bord droit du cadre
        Q.append((u, p[1] + x * math.sin(q) + y * math.cos(q) + (mont * k * (.5 + .5 * y / L) if r else 0), *r))
    return g.forme(Q[::s], 6)

def balise(E, g, mat="M", bois="A", oeil=True, k=1.0):
    """Balise : un piquet, une griffe de metal, un oeil de verre."""
    E.pose(g.poly([(-.095, .34), (.095, .34), (.075, -.62), (0, -.98), (-.075, -.62)]), bois, b=.05 * g.k, rond=True, creux=[(np.abs(g.y + .02) * g.k, .022 * g.k, .8), (np.abs(g.y + .12) * g.k, .022 * g.k, .8)])
    if oeil:
        E.e(g.rond(0, .60, .25), .20 * g.k, k, trait=.02)
        E.noir(g.forme([(0, .78, 1), (.075, .60), (0, .42, 1), (-.075, .60)]), .9)
    for h in g.cotes():
        E.pose(h.forme([(.02, .22, 1), (.20, .26), (.38, .46), (.36, .72), (.20, 1.02, 1), (.235, .72), (.22, .54), (.02, .38, 1)]), mat, b=.045 * g.k)
    E.pose(g.boite(0, .29, .16, .060, .03), mat, b=.035 * g.k)


# ================================================================== ACIER
def r0_12(E, g):
    """Frenesie : six lames en eventail ; la premiere est froide, la derniere n'est plus que feu."""
    g = g(-.07, .05, 0, .93)
    p = (0, -.70)
    E.halo(.25, .10, .75, .40)
    A = [57 - i * 22.8 for i in range(6)]                                   # de gauche a droite
    a = np.radians(np.linspace(160, 12, 12))
    E.souffle(g, np.c_[p[0] + np.cos(a) * .98, p[1] + np.sin(a) * 1.30], [.004, .02, .05, .08, .10, .02], .75, seed=4, stries=6, queue=1.3)
    L, w = 1.20, .100
    ch = "FF9A2E"
    for i in range(1, 6):                                                   # le feu d'abord, derriere les lames
        t = i / 5
        E.e(flambe(g, p, A[i], L * (.84 + .16 * t), w * (.60 + .55 * t), .75 + .30 * t, 1 if i % 2 else -1), .17, .40 + .55 * t, c=ch, coeur=.42 + .30 * t, trait=.012)
    for i in range(2, 6):
        t = i / 5
        E.e(flambe(g, p, A[i], L * (.80 + .14 * t), w * (.34 + .42 * t), .55 + .30 * t, -1 if i % 2 else 1), .10, .55 + .45 * t, c="FFC24E", coeur=.55 + .35 * t)
    for i in range(6):
        t = i / 5
        h = g(p[0], p[1], A[i])
        l = L * .97
        d = h.poly([(-w * .62, .10), (-w, .42 * l), (-w * .90, l - w * 2.4), (0, l), (w * .90, l - w * 2.4), (w, .42 * l), (w * .62, .10)])
        E.pose(d, ("A", "P", "P", "M", "M", "M")[i], b=.024, rel=-np.abs(h.x) * .62, ton=(.12, -.02, .0, .04, .14, .28)[i], creux=[(np.abs(h.x), w * .20, .9 * seuil(l * .86, l * .4, h.y))])
        if i:                                                               # la gorge rougit, puis blanchit
            E.e(h.poly([(-w * .22 * (.5 + t), .30), (0, l * (.45 + .50 * t)), (w * .22 * (.5 + t), .30)]), .022, .35 + .85 * t, c="FFB040")
        if i > 3:
            E.e(d, .10, .55, c="FFB040", o=.38 + .34 * (i == 5), coeur=.95, doux=.015)
    E.a(g(p[0], p[1]).boite(0, -.15, .055, .15, .02), b=.04, rond=True, creux=[(np.abs(((g.y + 9) % .085) - .04), .012, .7)])     # la poignee, la garde en croissant
    E.m(g.rond(p[0], p[1] - .285, .080), b=.06, rond=True)
    q = g(p[0], p[1])
    E.m(q.forme([(-.52, .33, 1), (-.36, .15), (-.17, .20), (0, .24), (.17, .20), (.36, .15), (.52, .33, 1), (.45, .0), (.22, -.11), (0, -.14), (-.22, -.11), (-.45, .0)]), b=.05, ton=.04, creux=[(q.trait([(-.38, .07), (-.18, .03), (.18, .03), (.38, .07)], .001), .018, .7)])
    E.p(q(0, .06, 45).boite(0, 0, .115, .115), b=.035)
    E.e(q(0, .06, 45).boite(0, 0, .066, .066), .05, 1.1, c="FFA030")
    E.grains(22, .45, .25, .62, 6, .015, 66, 34, .15)

def r0_8(E, g):
    """Legende, hate : un sablier aile dont le sable remonte."""
    for h in g.cotes():
        aile(E, h(.30, -.10, -4), .94, 5, 66, 2, "P", .135, ton=-.02, dos=False)
    v = [(-.36, .72, 1), (.36, .72, 1), (.35, .42), (.085, .05), (.085, -.05), (.35, -.42), (.36, -.72, 1), (-.36, -.72, 1), (-.35, -.42), (-.085, -.05), (-.085, .05), (-.35, .42)]
    d = g.forme(v)
    E.pose(d, "A", b=.045, trait=.036, ton=.05)
    E.noir(d + .055, .94)
    E.e(et(d + .075, .34 - g.y + .22 * np.exp(-(g.x / .10) ** 2) * -1), .16, .85, coeur=.85)                     # le sable colle au plafond
    E.e(et(d + .075, g.y + .60 - .30 * np.exp(-(g.x / .11) ** 2)), .10, .75, coeur=.7)                            # un fond de sable qui s'etire vers le haut
    E.e(g.trait([(0, -.46), (0, .0), (0, .40)], [.050, .022, .060]), .03, .9)
    for s in (1, -1):
        E.m(g.forme([(-.52, s * .97, 1), (.52, s * .97, 1), (.56, s * .84), (.48, s * .70, 1), (-.48, s * .70, 1), (-.56, s * .84)]), b=.05, trait=.026)
    for h in g.cotes():
        E.m(h.trait([(.45, .74), (.50, .30), (.40, 0), (.50, -.30), (.45, -.74)], [.045, .052, .042, .052, .045]), b=.03, rond=True, trait=.024)


# ================================================================== TRAQUE
def fantome(E, q, c="C8443C", o=.40, k=.35):
    """Balise devinee : une silhouette de brume rouge, un oeil qui veille."""
    d = ou(q.poly([(-.12, .34), (.12, .34), (.10, -.55), (0, -.95), (-.10, -.55)]), *[h.forme([(.0, .18, 1), (.24, .22), (.50, .46), (.48, .78), (.26, 1.14, 1), (.31, .78), (.28, .54), (.0, .40, 1)]) for h in q.cotes()])
    E.e(d, .05, k, c=c, o=o, coeur=.30, doux=.022)


def r1_6(E, g):
    """Sixieme sens : l'oeil est ferme, les ondes trouvent la balise cachee dans l'ombre."""
    q = g(0, -.77, 0, .54)
    fantome(E, q, o=.62, k=.6)
    E.e(q.rond(0, .62, .22), .10, 1.0, coeur=.85)
    y = .16
    for i, (r, w) in enumerate(((.62, .050), (.82, .042), (1.00, .032))):   # ondes au-dessus de la paupiere
        E.e(g.arc(0, y + .0, r, 144 - 5 * i, 36 + 5 * i, [.004, w, w, w, .004], e=.92), .030, .95 - .20 * i, coeur=.95 - .18 * i, trait=.016)
    for x, z, a, l in ((-.76, -.08, -46, .27), (-.45, -.25, -24, .31), (.45, -.25, 24, .31), (.76, -.08, 46, .27)):
        h = g(x, y + z, a)
        E.p(h.poly([(-.080, .12), (.080, .12), (0, -l)]), b=.03, trait=.026)
    E.m(g.forme([(-1.0, y + .14, 1), (-.54, y + .40), (0, y + .48), (.54, y + .40), (1.0, y + .14, 1), (.54, y - .22), (0, y - .34), (-.54, y - .22)]), b=.14, rond=True, trait=.034, creux=[(g.trait([(-.66, y + .22), (-.34, y + .33), (0, y + .37), (.34, y + .33), (.66, y + .22)], .001), .026, .8)])
    E.p(g.trait([(-1.04, y + .16), (-.54, y - .19), (0, y - .31), (.54, y - .19), (1.04, y + .16)], [.014, .066, .084, .066, .014]), b=.04, trait=.024)


def r1_7(E, g):
    """Souvenirs macabres : balises brisees et os enfiles sur un lien."""
    L = lisse([(-.84, 1.10), (-.82, .62), (-.48, .22), (0, .08), (.48, .22), (.82, .62), (.84, 1.10)], 12)
    E.pose(g.trait(L, .030, vif=True), "A", b=.03, rond=True, trait=.026)
    u = np.r_[0, np.cumsum(np.hypot(*np.diff(L, axis=0).T))]
    for i, s in enumerate(np.linspace(.02, .98, 19)):                       # perles d'os
        x, y = np.interp(s * u[-1], u, L[:, 0]), np.interp(s * u[-1], u, L[:, 1])
        E.pose(g.rond(x, y, .078 if i % 2 else .062), "M" if i % 2 else "P", b=.06, rond=True, trait=.022, ombre=.4)
    for h in g.cotes():                                                     # crocs dehors, os dedans
        q = h(.83, .40, 8)
        E.p(q.forme([(-.14, .10), (.14, .10), (.16, -.16), (.0, -.74, 1), (-.12, -.26)]), b=.08, rond=True, trait=.030, ton=.03)
        E.m(q.boite(0, .10, .17, .070, .03), b=.04, trait=.024)
        q = h(.50, -.24, 10, .44)
        E.p(ou(q.trait([(0, -.62), (0, .62)], [.21, .17, .21]), q.rond(-.19, .74, .26), q.rond(.19, .74, .26), q.rond(-.19, -.74, .26), q.rond(.19, -.74, .26)), b=.06, trait=.030)
    q = g(0, -.62, -6, .74)                                                 # la balise : verre creve, une griffe arrachee
    E.pose(q.poly([(-.14, .34), (.14, .34), (.12, -.40), (.03, -.24), (-.03, -.62), (-.11, -.38)]), "M", b=.035, ton=-.10, trait=.03)
    t = q.poly([(.02, 1.2), (.05, .74), (-.06, .62), (.10, .50), (.20, .60), (.60, .95)])
    E.e(sauf(q.rond(0, .60, .34), t), .20, 1.0, coeur=.85, trait=.024)
    E.noir(ou(q.trait([(-.06, .62), (-.20, .54), (-.32, .58)], [.034, .026, .008], vif=True), q.trait([(.10, .50), (.08, .38), (.18, .26)], [.034, .024, .008], vif=True)), .92)
    E.p(q(m=-1).forme([(.02, .20, 1), (.26, .24), (.52, .46), (.51, .76), (.28, 1.14, 1), (.32, .76), (.28, .54), (.02, .36, 1)]), b=.04, trait=.026)
    E.p(q.forme([(.02, .20, 1), (.26, .24), (.52, .44), (.54, .58, 1), (.42, .53), (.34, .64, 1), (.28, .50), (.02, .36, 1)]), b=.04, trait=.026)
    E.m(q.boite(0, .27, .22, .085, .03), b=.035, trait=.022)

def r1_8(E, g):
    """Balise profonde : la balise tient peu de place dehors ; ses racines de lumiere descendent loin."""
    for P, w in (([(0, .20), (.03, -.20), (-.04, -.56), (.01, -1.10)], [.105, .080, .052, .006]),
                 ([(.02, .12), (.26, -.14), (.32, -.50), (.52, -.92)], [.080, .064, .042, .005]), ([(-.02, .12), (-.28, -.10), (-.36, -.46), (-.50, -.94)], [.080, .064, .042, .005]),
                 ([(.04, .16), (.46, .02), (.70, -.24), (1.0, -.44)], [.075, .056, .036, .005]), ([(-.04, .16), (-.46, .04), (-.74, -.18), (-1.0, -.48)], [.075, .056, .036, .005])):
        E.e(g.trait(P, w), .055, .95, coeur=.95, trait=.026)
    for P in ([(.29, -.32), (.16, -.56), (.24, -.84)], [(.62, -.12), (.66, -.42), (.80, -.66)], [(-.32, -.28), (-.16, -.50), (-.22, -.82)], [(-.62, -.05), (-.66, -.40), (-.78, -.70)]):
        E.e(g.trait(P, [.036, .026, .004]), .03, .8, trait=.014)
    s = g.forme([(-1.12, .30, 1), (-.70, .37), (-.30, .32), (0, .40), (.34, .32), (.72, .38), (1.12, .30, 1), (1.12, .16, 1), (.66, .17), (.42, .10), (.16, .19), (-.14, .19), (-.40, .10), (-.72, .18), (-1.12, .15, 1)])
    E.pose(s, "A", b=.035, ton=.02, trait=.030)
    q = g(0, .45, 0, .60)
    E.pose(q.poly([(-.13, .30), (.13, .30), (.15, -.22), (-.15, -.22)]), "A", b=.04, rond=True, ton=.10, trait=.026)
    E.e(q.rond(0, .60, .31), .16, .95, trait=.028)
    E.noir(q.forme([(0, .84, 1), (.085, .60), (0, .36, 1), (-.085, .60)]), .92)
    for h in q.cotes():
        E.m(h.forme([(.02, .18, 1), (.26, .22), (.50, .46), (.48, .78), (.26, 1.16, 1), (.33, .78), (.30, .54), (.02, .36, 1)]), b=.04, trait=.024)
    E.m(q.boite(0, .25, .22, .075, .03), b=.035, trait=.02)
    for x, y, a, z in ((-.24, .40, 20, .10), (.26, .40, -14, .11), (-.44, .39, 40, .06), (.48, .39, 10, .065)):
        E.pose(g(x, y, a).poly([(-z, -z * .7), (-z * .4, z * .7), (z * .7, z * .6), (z, -z * .7)]), "A", b=.03, ton=.08, trait=.02)


ORS = "E9A93E"


def r1_9(E, g):
    """Chasseur de tresors : la griffe se referme sur les pieces."""
    o = rampes(ORS)["M"]
    g = g(.02, -.02)
    for x, y, r, a in ((-.62, -.60, .32, 10), (.62, -.64, .30, -14)):       # pieces qui debordent
        h = g(x, y, a, r)
        E.pose(h.rond(0, 0, 1), o, b=.05, trait=.028, ton=-.06, creux=[(np.abs(h.rond(0, 0, .74)), .016, .9)])
    h = g(.0, -.38, 12, .66)                                                # la belle piece, tenue
    d = h.rond(0, 0, 1)
    E.pose(d, o, b=.05, trait=.030, ton=.06, creux=[(np.abs(h.rond(0, 0, .78)), .018, 1.)])
    E.pose(h.etoile(0, -.12, 4, .52, .19), o, b=.035, trait=.012, ton=.14)
    D = [([(-.42, .56), (-.80, .30), (-.86, -.06), (-.66, -.36)], .150, .30), ([(-.16, .56), (-.36, .24), (-.40, -.12), (-.30, -.42)], .145, .34),
         ([(.16, .56), (.32, .24), (.36, -.12), (.27, -.42)], .145, .34), ([(.42, .56), (.78, .32), (.84, -.04), (.64, -.34)], .150, .30)]
    E.m(g.forme([(-.46, .52), (-.40, .80), (-.30, 1.16, 1), (.34, 1.16, 1), (.42, .80), (.50, .52), (.30, .30), (0, .26), (-.28, .30)]), b=.08, trait=.028, ton=-.02,
        creux=[(g.trait([(x * .6, 1.0), (x, .50)], .001), .020, .6) for x in (-.24, .0, .24)])
    for P, w, l in D:
        P = np.array(P)
        u = P[3] - P[2]
        E.m(g.trait(P[:3], [w, w * 1.02, w * .80]), b=.08, rond=True, trait=.026, ton=.02, creux=[(np.hypot(g.x - P[1][0], g.y - P[1][1]) - .13, .018, .6)])
        e = g(P[2][0], P[2][1], math.degrees(math.atan2(-u[0], u[1])))
        E.p(e.forme([(-w * .82, -.10, 1), (w * .82, -.10, 1), (w * .62, .16), (0, .46, 1), (-w * .62, .16)]), b=.045, rond=True, trait=.026, ton=.06)


# ================================================================== ARCANE
def r2_12(E, g):
    """Toucher de braise : la main s'ouvre, chaque doigt laisse une trainee qui consume."""
    g = g(.20, -.12, -4, .84)
    E.halo(.02, .10, .80, .46)
    D = [[(-.22, -.12), (-.35, .12), (-.45, .32)], [(-.08, -.04), (-.12, .28), (-.14, .54)], [(.09, -.04), (.15, .29), (.18, .56)], [(.24, -.12), (.38, .15), (.45, .37)]]
    P = [(.22, -.54), (.54, -.32), (.74, -.02)]
    T = [((-.45, .32), (-.62, .74), (-1.10, .86), (-1.34, .62)), ((-.14, .54), (-.24, .98), (-.72, 1.20), (-1.12, 1.10)), ((.18, .56), (.18, 1.00), (-.14, 1.26), (-.50, 1.32)), ((.45, .37), (.56, .82), (.40, 1.16), (.12, 1.34)), ((.74, -.02), (.90, .38), (.78, .80), (.60, 1.02))]
    for i, Q in enumerate(T):                                               # trainees : un souffle strie, une flamme courbe, des langues qui s'en detachent
        Q = [np.array(q, float) for q in Q]
        E.souffle(g, Q[::-1], [.004, .09, .15, .13], 1.05, seed=i + 2, queue=.65, tete=.01, stries=3, coeur=.75, c="7468FF")
        E.e(g.trait(Q, [.088, .092, .055, .003]), .13, .95, c="9A6CFF", coeur=.92)
        for s, k in ((1, .15), (-1, .11)):                                  # deux brins qui s'ecartent de la flamme
            n = [np.array((-(q - p)[1], (q - p)[0])) / np.hypot(*(q - p)) * s for p, q in zip(Q, Q[1:])]
            E.e(g.trait([Q[0] * .6 + Q[1] * .4 + n[0] * .035, Q[1] * .55 + Q[2] * .45 + n[1] * .075, Q[2] * (1 - k * 1.5) + Q[1] * k * 1.5 + n[1] * .16 + n[2] * .05], [.022, .034, .003]), .05, .75, c="8468FF", coeur=.70)
    main = g.forme([(-.34, -.10), (-.22, -.02), (0, .02), (.22, -.02), (.33, -.12), (.33, -.40), (.25, -.66), (-.18, -.68), (-.30, -.44)])
    for F_, w in zip(D, (.100, .112, .112, .100)):
        main = fond_(main, g.trait(F_, [w * 1.08, w, w * .70]), .045)
    main = fond_(main, g.trait(P, [.155, .112, .068]), .08)
    E.pose(main, "A", b=.085, rond=True, ton=-.02, creux=[(g.trait(p, .001), .016, .8) for p in ([(-.27, -.22), (-.02, -.17), (.26, -.24)], [(.24, -.24), (.09, -.42), (.07, -.64)])], trait=.024)
    c0 = np.array((-.01, -.34))
    for i, F_ in enumerate(D + [P]):                                        # le feu court sous la peau : de la paume aux bouts des doigts
        a, b, c = (np.array(q, float) for q in F_)
        if i == 4:
            a = np.array((.24, -.44))
        E.e(g.trait([c0, (c0 + a) / 2 + (.02, .01), a, b, b * .4 + c * .6, c], [.020, .012, .013, .018, .032, .058]), .035, 1.0, c="8C78FF")
        E.e(g.rond(c[0], c[1], .062), .06, 1.1, c="B08CFF", doux=.02)
    for x, y in ((-.18, -.46), (.10, -.56), (-.22, -.24)):
        E.e(g.trait([c0, (c0 + (x, y)) / 2 + (.02, -.01), (x, y)], [.018, .011, .002], vif=True), .012, .8)
    E.e(g.rond(c0[0], c0[1], .085), .09, 1.2, c="B08CFF", doux=.03)
    q = g(.03, -.78)
    E.m(q.forme([(-.27, .13, 1), (0, .08), (.27, .13, 1), (.36, -.24, 1), (0, -.31), (-.36, -.24, 1)]), b=.05, trait=.026, creux=[(np.abs(q.y + .18 + .10 * q.x ** 2), .018, .7)])
    E.p(q.forme([(-.31, .16, 1), (0, .10), (.31, .16, 1), (.31, .02), (0, -.05), (-.31, .02)]), b=.03, trait=.020)
    E.e(q(0, -.11, 45).boite(0, 0, .050, .050), .03, .9, trait=.022)
    E.grains(30, -.25, .55, .72, 7, .016, 135, 45, .05)
    E.grains(8, .75, .35, .5, 3, .014, 90, 40, .1)

def r2_3(E, g):
    """Axiome : l'etoile parfaite dans son cercle grave ; la lumiere en fait le tour."""
    a, r = np.arctan2(g.y, g.x), np.hypot(g.x, g.y)
    E.halo(0, 0, .45, .35)
    E.m(g.anneau(0, 0, .97, .120), b=.035, trait=.03, creux=[(np.abs(np.abs(r - .97) - .062) * g.k, .010, .6)])
    for i in range(16):                                                     # losanges et traits graves
        h = g(math.cos(math.radians(i * 22.5)) * .97, math.sin(math.radians(i * 22.5)) * .97, i * 22.5)
        E.noir((np.abs(h.x) + np.abs(h.y) * .8 - .052) * .8 * g.k if i % 2 else h.boite(0, 0, .055, .013), .9)
    S = [(math.cos(math.radians(90 + 45 * i)) * .86, math.sin(math.radians(90 + 45 * i)) * .86) for i in range(8)]
    for i in range(8):                                                      # etoile {8/3} : huit barres egales
        E.pose(g.trait([S[i], S[(i + 3) % 8]], .066, vif=True), "P", b=.04, trait=.026, ton=.02, ombre=.5)
    for i in range(8):
        E.e(g.trait([S[i], S[(i + 3) % 8]], .022, vif=True), .018, .9)
    E.e(g.rond(0, 0, .30), .24, 1.1, doux=.06)
    E.e(g.etoile(0, 0, 8, .44, .15), .12, 1.2, coeur=1.)

# ================================================================== ASTUCE
def r4_7(E, g):
    """Tonique du temps : une fiole ventrue, un cadran dans le liquide."""
    g = g(.02, .0, -13, .97)
    k = g.k
    c = (0, -.28)
    d = fond_(g.rond(*c, .72), g.boite(0, .50, .19, .30), .16 * k)
    E.p(d, b=.055, trait=.034)
    E.noir(d + .068, .94)
    n = .10 + .035 * np.sin(g.x * 7 + 1)
    E.e(et(d + .085, (g.y - n) * k), .30, .75, coeur=.62)
    q = np.hypot(g.x - c[0], g.y - c[1])
    a = np.arctan2(g.y - c[1], g.x - c[0])
    E.noir(np.maximum(np.abs(q - .46) - .062, (np.abs((a / (2 * math.pi) * 12 + .5) % 1 - .5) - .085) * 2.4 * .46) * k, .92)      # douze heures
    E.noir(ou(g.trait([c, (c[0], c[1] + .34)], [.052, .026], vif=True), g.trait([c, (c[0] + .23, c[1] + .06)], [.056, .034], vif=True), g.rond(*c, .078)), .95)
    E.e(g.rond(*c, .030), .02, .8)
    E.p(g.arc(*c, .60, 168, 112, [.006, .036, .006]), b=.02, trait=0, ombre=0)                                                      # reflet du verre
    E.m(g.boite(0, .72, .27, .070, .03), b=.03, trait=.022)
    E.a(g.poly([(-.16, .78), (.16, .78), (.20, 1.06), (-.20, 1.06)], .02), b=.045, trait=.024, ton=.10)
    for x, y, r in ((.10, .26, .042), (-.05, .40, .032), (.05, .52, .024)):
        E.e(g.rond(x, y, r), .03, .7)


# ================================================================== Fabrication
def rune2(p, k):
    f = globals()["r%d_%d" % (p, k)]
    if (p, k) in MAJEURES:
        E = Emb(256, 4, VOIES[p], p * 12 + k)
        f(E, E.g(0, 0, 0, .90))
        A = E.cuire(.85)
    else:
        E = Emb(128, 4, VOIES[p], p * 12 + k, .75, ton=.05)
        f(E, medaillon(E))
        A = E.cuire(.8, .55)
    png("T_UI_R%d%d" % (p, k), A)
    print("rune", p, k, flush=True)


def planche():
    """Majeures puis mineures : en grand, a 64 et a 40 pixels ; dessous, des voisines deja faites pour comparer."""
    fond = rgb("0B1116")
    G = np.ones((6 + 512 + 10 + 262 + 60 + 134 + 6, 7 * 262 + 6, 3), np.float32) * fond
    for i, n in enumerate(("R012", "R212")):
        A = lire("T_UI_" + n)
        if A is not None:
            sur(G, np.repeat(np.repeat(A, 2, 0), 2, 1), 6, 6 + i * 620)
            sur(G, petit(A, 64), 60, 6 + i * 620 + 530)
            sur(G, petit(A, 40), 140, 6 + i * 620 + 542)
    for i, n in enumerate(("R00", "R20", "R10", "R40")):                    # temoins
        A = lire("T_UI_" + n)
        sur(G, A, 6 + (i // 2) * 258, 1260 + (i % 2) * 262)
        sur(G, petit(A, 40), 60 + i * 60, 1790)
    for i, n in enumerate(("R08", "R16", "R17", "R18", "R19", "R23", "R47")):
        A = lire("T_UI_" + n)
        if A is not None:
            sur(G, np.repeat(np.repeat(A, 2, 0), 2, 1), 526, 6 + i * 262)
            sur(G, petit(A, 40), 790, 6 + i * 262 + 60)
            sur(G, petit(A, 32), 794, 6 + i * 262 + 130)
    for i, n in enumerate(("R05", "R07", "R010", "R13", "R14", "R110", "R111", "R25", "R28", "R46", "R48", "R411")):
        sur(G, lire("T_UI_" + n), 850, 6 + i * 134)
    png("planche_runes2", G, APERCU)


if __name__ == "__main__":
    for j in F.ARGS:
        if j == "planche":
            planche()
        elif j == "tout":
            for p, k in LISTE:
                rune2(p, k)
        else:
            p, _, k = j[1:].partition(".")
            for q in k.split(","):
                rune2(int(p), int(q))
    print("FINI", *F.ARGS)
