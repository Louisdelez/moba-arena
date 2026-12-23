"""Les cinq icones de sorts d'Aldrun (256 x 256), dans la peinture de icones.py. Le faucon y est seulement evoque.

P Serment du gant   0 Va   1 Battement d'ailes   2 Reviens   3 Oeil du cyclone
Lancer : pool.ps1 -Max 2 -Timeout 900 'sorts_aldrun:P 0 1 2 3'   puis   'sorts_aldrun:planche'
"""
import math
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np
import h_aldrun as C_
import icones as I
from icones import *
from icones import H, M, PI, S, X, Y

I.vecu = sys.modules["vecu"]
TAU_ = 2 * PI
AURORE = (.30, 1.0, .75)
BOREAL = [(0, (.002, .016, .014)), (.25, (.010, .13, .095)), (.55, (.07, .75, .46)), (.82, (.60, 1.8, 1.25)), (1, (1.9, 2.8, 2.3))]
CREME, BRUN, ARDOISE = np.array((.62, .57, .48)), np.array((.17, .115, .075)), np.array((.115, .135, .165))


def matieres_():
    base(aurore=((.20, 1.0, .66), dict(glow=1, hi=1.8)), eclat=((1, 1, 1), dict(glow=1)), iris=((1.0, .62, .10), dict(glow=1, hi=1.5)))
    nacre("crin", 1.0, .45)
    mk("corne_", (.085, .085, .10), .22, .25, lo=.5, hi=2.3, edge=1.9, scale=.05, ao=5, bump=.04, cavity=.9)
    mk("cire_", (.62, .40, .09), .35, lo=.6, hi=1.4, scale=.05, ao=5)
    mk("noir", (.012, .012, .020), .25)
    mk("bronze", (.46, .27, .10), .28, 1.0, lo=.5, hi=1.8, edge=1.9, scale=.05, ao=6, bump=.06, cavity=.9)


def plume(c, d, haut, L, w, i=0, clair=1.0, dos=False, n=14):
    """Plume de faucon gerfaut : creme barree de brun, bout sombre."""
    g = np.random.default_rng(1000 + i)
    a, b = (ARDOISE * 1.5, ARDOISE * .5) if dos else (CREME, BRUN)
    o = C_.plume_(c, d, haut, L, w, tuple(a * clair * g.uniform(.85, 1.1)), tuple(b * clair * g.uniform(.8, 1.2)), n, i)
    return o


def rang(A, nb, L, w, dirs, haut=(0, -1, 0), y=0.0, i0=0, clair=1.0, dos=False):
    """Rang de plumes le long d'un bras d'aile ; L, w et dirs : fonctions de 0..1."""
    A = spline(np.asarray(A, float), 60)
    o = []
    for i in range(nb):
        t = (i + .5) / nb
        o.append(plume(A[int(t * 59)] + (0, y, 0), dirs(t), haut, L(t), w(t) if callable(w) else w, i0 + i, clair, dos))
    return o


def tete_faucon(o0=(0, 0, 0), k=1.0):
    """Tete de faucon, bec vers +X, l'oeil droit et gauche sur les flancs."""
    v = Vol((-14, -10, -13), (16, 10, 11), .28)
    v.add(ell((0, 0, 0), (7.4, 6.2, 6.6)))
    v.add(limb([(-2, 0, -2), (-9, 0, -6)], [6.0, 7.0]), 3.0)
    v.add(limb([(4, 0, -.6), (7.4, 0, -1.2)], [4.4, 2.6]), 1.5)
    for s in (1, -1):
        v.add(limb([(5.6, s * 2.4, 2.4), (2.0, s * 5.0, 3.0), (-2.5, s * 5.4, 2.4)], [.5, 1.1, .4]), 1.0)
    q = v.mesh(v.D, M["crin"], 9000)
    P = getV(q)
    c = np.tile(CREME, (len(P), 1))
    x, z = P[:, 0], P[:, 2]
    sombre = np.clip(sstep(1.0, 3.2, z + .25 * x) + sstep(1.5, .4, np.abs(x - 2.6 - .10 * z)) * (z < .5) * (z > -7) * (np.abs(P[:, 1]) > 2.4), 0, 1)   # calotte et moustache
    c = c * (1 - sombre[:, None]) + ARDOISE * .8 * sombre[:, None]
    set_col(q, "peint", np.concatenate([c, 0 * c[:, :1]], 1).astype(np.float32))
    o = [q]
    b = Vol((3, -4, -9), (15, 4, 5), .16)
    b.add(limb([(5.4, 0, -.4), (8.6, 0, -.3), (11.2, 0, -1.9), (11.9, 0, -4.8)], [2.8, 2.3, 1.45, .12]))
    b.add(limb([(5.4, 0, -2.6), (8.6, 0, -3.2), (10.0, 0, -3.9)], [1.7, 1.1, .3]), .25)
    o.append(b.mesh(b.D, M["corne_"], 5000))
    o.append(tu([(5.8, 0, -.4), (7.2, 0, -.2)], [2.95, 2.55], 20, "cire_"))
    for s in (1, -1):
        c = np.array((3.0, s * 5.0, .9))
        n = np.array((.40, s * .90, .10))
        n /= np.linalg.norm(n)
        o += [H.blob(tuple(c), (1.9,) * 3, "iris", sub=4), H.blob(tuple(c + n * .95), (1.18,) * 3, "noir", sub=4), H.blob(tuple(c + n * 1.8 + (.35, 0, .55)), (.34,) * 3, "eclat", sub=2)]
    g = np.random.default_rng(3)
    for i in range(46):                                                          # petites plumes de nuque et de joue
        a, x = g.uniform(-PI, PI), g.uniform(-9, -1)
        r = 6.0 + .10 * abs(x)
        p_ = np.array((x, math.sin(a) * r * .95, math.cos(a) * r - 2.0 - .30 * abs(x)))
        o.append(plume(p_, (-1, math.sin(a) * .25, -.35 + math.cos(a) * .2), (0, math.sin(a), math.cos(a)), g.uniform(4, 6.5), 1.3, i, 1.0, math.cos(a) > .1, 7))
    return pose(o, o0, (0, 0, 0), k)


def fond_nord(T, c=(0, 0), k=1.0, seed=3, genre="spirale"):
    fond(T, (.004, .010, .016), (.014, .050, .062), (.035, .32, .23), c, k, .85, seed, genre)


def voile_boreal(T, k=1.0, seed=2, y0=-.2):
    """Rideaux d'aurore au loin."""
    w = .22 * bruit(X * 1.4, X * 0 + seed, 3, seed) + .10 * np.sin(X * 3 + seed)
    for i, (h, l) in enumerate(((.35, .55), (.62, .45), (.10, .40))):
        d = Y - y0 - h * .8 - w * (1 + .4 * i)
        r = np.clip(.45 + 1.2 * bruit(X * 9 + i * 7, Y * .5, 3, seed + i), 0, 1)
        T.ajoute(sstep(0, .05, d) * np.exp(-np.clip(d, 0, 9) / l) * r * .30 * k, ((.10, 1.0, .55), (.08, .75, .75), (.25, .35, .95))[i])


def p():
    """Serment du gant : la main gantee se leve, la magie monte en anneaux autour d'elle."""
    from heros4 import mats3 as _m
    o, T0 = C_.champion17()
    from anatomie import j as jt
    c, b = np.asarray(jt("hand", 1), float), np.asarray(jt("lowerarm", 1), float)
    garde = []
    for q in o:
        P = getV(q)
        if P[:, 0].min() > 20 and np.linalg.norm(P.mean(0) - c) < 30:
            m = q.data.materials[0].name if q.data.materials else ""
            t = np.clip((P - c) @ (b - c) / ((b - c) @ (b - c)), 0, 1.3)
            loin = np.linalg.norm(P - c - t[:, None] * (b - c), axis=1)
            if P[:, 2].min() > 78 and (np.median(loin) < 11.5 and not (m.startswith("cuir.") or m == "cuir")):      # sans les lanieres qui pendent
                garde.append(q)
    for q in [q for q in bpy.context.scene.objects if q.type == "MESH" and q not in garde]:
        bpy.data.objects.remove(q)
    u = (c - b) / np.linalg.norm(c - b)
    f = np.cross(u, (1, 0, 0))
    f /= np.linalg.norm(f)
    e = np.cross(f, u)
    R = np.stack([e, f, u])                                                       # l'avant-bras devient vertical, paume vers la gauche
    for q in garde:
        setV(q, (getV(q) - c) @ R.T)
    pose(garde, (0, 0, 0), (0, 0, 60), 1.0)
    pose(garde, (2, 0, 6), (0, 8, 0), 1.80)
    vue(55, 32)
    lumiere((1, .96, .88), 2.9, (.12, .95, .60), 9, (.60, .95, 1), 9, (.10, .13, .14))
    point((-4, -30, 22), (.20, 1, .65), 26, 6)
    im = photo(garde)
    T = Toile()
    k = np.array((.02, .35))
    fond_nord(T, tuple(k), 1.4, 4)
    voile_boreal(T, 1.0, 3, -.3)
    halo(T, k, .62, (.10, 1.1, .66), .8, 1.8)
    for i, (y, R_, w) in enumerate(((-.62, .62, .07), (-.30, .54, .065), (.02, .47, .06))):   # moitie arriere des anneaux
        arc(T, (.02, y), R_, 178, 2, w, BOREAL, .30, 6, 3 + i, .7 + .15 * i, 1.1, .8)
    sujet(T, im, (.45, 2.2, 1.5), (1.2, 2.2, 2.2), 1.25, .85, 1.3)
    for i, (y, R_, w) in enumerate(((-.62, .62, .07), (-.30, .54, .065), (.02, .47, .06))):   # moitie avant
        arc(T, (.02, y), R_, -178, -2, w, BOREAL, .30, 6, 6 + i, .8 + .15 * i, 1.3, .9)
    etincelles(T, 50, (.02, -.2), 1.2, BOREAL, 6, 90, .5, .0055, .08, 2.2)
    fini(T, "p17_P")


def faucon_pique():
    """Faucon en pique, tete vers +X, ailes rabattues."""
    v = Vol((-26, -12, -12), (26, 12, 12), .5)
    v.add(limb([(-20, 0, 0), (-8, 0, -1), (6, 0, -1.5), (16, 0, 0)], [2.6, 6.8, 8.0, 5.6], 26))
    q = v.mesh(v.D, M["crin"], 9000)
    P = getV(q)
    k = sstep(-1.5, 2.5, P[:, 2])[:, None]
    t = (np.sin(P[:, 0] * 2.2 + P[:, 1]) > .55)[:, None] * .75
    ventre = CREME * (1 - t) + BRUN * t
    set_col(q, "peint", np.concatenate([ventre * (1 - k) + ARDOISE * .8 * k, 0 * k], 1).astype(np.float32))
    o = [q] + tete_faucon((21, 0, 1.6), .92)
    g = np.random.default_rng(5)
    for i in range(70):                                                          # duvet du corps
        a, x = g.uniform(-PI, PI), g.uniform(-16, 13)
        r = float(np.interp(x, [-20, -8, 6, 16], [2.6, 6.8, 8.0, 5.6]))
        o.append(plume((x, math.sin(a) * r, math.cos(a) * r - 1.0), (-1, math.sin(a) * .12, math.cos(a) * .10), (0, math.sin(a), math.cos(a)), g.uniform(6, 9), 1.8, i, 1.0, math.cos(a) > .15, 7))
    for i in range(9):                                                           # queue
        a = (i - 4) * .085
        o.append(plume((-16, math.sin(a) * 8, .4), (-1, math.sin(a) * 1.3, 0), (0, 0, 1), 30 - abs(i - 4), 2.6, 80 + i, 1.0, True))
    for s in (1, -1):                                                            # ailes : le bras avance, les remiges filent en arriere
        A = [(9, s * 5, 3.5), (14, s * 12, 7), (9, s * 21, 9), (-2, s * 27, 9)]
        d = lambda t: (-1, s * (.10 + .55 * t), .05 + .10 * t)
        o += rang(A, 15, lambda t: 24 + 26 * t ** 1.2, 3.2, d, (0, 0, 1), 0, 100, 1.0, True)
        o += [place(q, (0, 0, 1.4)) for q in rang(A, 13, lambda t: 15 + 11 * t, 2.9, d, (0, 0, 1), 0, 130, 1.0, True)]
        o += [place(q, (0, 0, 2.6)) for q in rang(A, 12, lambda t: 9 + 4 * t, 2.6, d, (0, 0, 1), 0, 160, 1.0, True)]
        o += [place(q, (0, 0, -1.0)) for q in rang(A, 13, lambda t: 17 + 12 * t, 2.9, d, (0, 0, -1), 0, 190, 1.05)]
    return o


def a0():
    """Va : le faucon fond sur sa proie dans une trainee d'aurore."""
    matieres_()
    o = faucon_pique()
    pose(o, (6, 0, 0), (28, 0, 0), 1.0)                                           # une aile vers nous
    pose(o, (0, 0, 0), (0, 0, -16))
    pose(o, (0, 0, 2), (0, 40, 0), 1.28)
    vue(55, 36)
    lumiere((1, .97, .90), 2.7, (.12, .95, .60), 9, (.60, .95, 1), 9, (.10, .13, .15))
    im = photo(o)
    T = Toile()
    u = np.array((math.cos(math.radians(-40)), math.sin(math.radians(-40))))
    n = np.array((-u[1], u[0]))
    fond(T, (.004, .010, .016), (.014, .050, .062), (.035, .34, .24), tuple(u * .3), 1.35, .9, 6, (-40,))
    g = np.random.default_rng(4)
    L = []
    for i in range(12):
        q = n * g.uniform(-.46, .46) - u * g.uniform(.0, .3)
        L.append(([q, q - u * .45 + n * g.normal() * .05, q - u * .95 + n * g.normal() * .10, q - u * 1.6], [.03, .085, .07, .01]))
    feu(T, L, BOREAL, 4, .06, .85, 2.0, .45, .5, .8)
    sujet(T, im, (.45, 2.2, 1.5), (1.1, 2.0, 2.0), .86, .85, 1.45)
    c = u * .62 + n * .02
    arc(T, tuple(c - u * .40), .66, -40 + 62, -40, .11, BOREAL, .85, 0, 4, .9, 1.2, .55)
    arc(T, tuple(c - u * .40), .66, -40 - 62, -40, .11, BOREAL, .85, 0, 7, .9, 1.2, .55)
    for e, a, b in ((.52, -1.3, .2), (-.54, -1.3, .3), (.78, -1.0, 0), (-.80, -1.0, .1)):
        q, t, _ = trait([n * e + u * a, n * e * .9 + u * b], [.002, .009, .002], 10)
        T.ajoute(np.clip(q, 0, 1) * .8, (.7, 2.0, 1.5))
    etincelles(T, 40, tuple(c), 1.2, BOREAL, 5, 140, .4, .0055, .10, 2.0)
    fini(T, "p17_0")


def aile_face(s, ouv=(-82, 58), k=1.0, w=4.6, long=1.0, A=((5, 3, -4), (18, 3, 9), (31, 2, 18), (42, 2, 16)), i0=0):
    """Aile vue de face, ouverte ; ouv : angles de la premiere et de la derniere plume."""
    o = []
    P = [(x * s, y, z) for x, y, z in A]
    for r_, (nb, l0, l1, dy, cl) in enumerate(((14, 26, 58, 5, 1.0), (12, 17, 37, 1, .92), (11, 11, 21, -3, 1.05), (9, 7, 12, -6, .95))):
        def d(t):
            a = math.radians(ouv[0] + (ouv[1] - ouv[0]) * t ** 1.15)
            return (math.cos(a) * s, 0, math.sin(a))
        o += rang(P, nb, lambda t: (l0 + (l1 - l0) * math.sin(min(1, t * 1.05) * PI * .62)) * k * long, w * k * (1 - .10 * r_), d, (0, -1, 0), dy, i0 + 30 * r_, cl, r_ == 3)
    return o


def a1():
    """Battement d'ailes : deux ailes grandes ouvertes, le vent tourne autour."""
    matieres_()
    o = aile_face(1) + aile_face(-1, i0=200)
    v = Vol((-14, -12, -34), (14, 12, 22), .5)
    v.add(limb([(0, 0, 6), (0, -1, -8), (0, 0, -24)], [7.0, 8.2, 3.0], 20))
    q = v.mesh(v.D, M["crin"], 7000)
    P = getV(q)
    t = (np.sin(P[:, 2] * 2.0 + np.abs(P[:, 0]) * .8) > .5)[:, None] * .75
    set_col(q, "peint", np.concatenate([CREME * (1 - t) + BRUN * t, 0 * t], 1).astype(np.float32))
    o.append(q)
    g = np.random.default_rng(4)
    for i in range(44):
        a, z = g.uniform(-1.4, 1.4), g.uniform(-20, 8)
        r = float(np.interp(z, [-24, -8, 6], [3, 8.2, 7]))
        o.append(plume((math.sin(a) * r, -math.cos(a) * r, z), (math.sin(a) * .2, 0, -1), (math.sin(a), -math.cos(a), 0), g.uniform(5, 7.5), 1.7, 300 + i, 1.0, False, 7))
    for i in range(9):
        a = (i - 4) * .11
        o.append(plume((math.sin(a) * 6, 3, -20), (math.sin(a) * 1.3, 0, -1), (0, -1, 0), 25 - abs(i - 4), 2.6, 380 + i))
    h = tete_faucon((0, 0, 0), 1.0)
    pose(h, (0, 0, 0), (0, 0, -58), 1.05)
    pose(h, (0, -4, 14))
    o += h
    pose(o, (0, 0, -4), (0, 0, 0), 1.02)
    vue(56, 34)
    lumiere((1, .97, .90), 2.7, (.12, .95, .60), 9, (.60, .95, 1), 9, (.10, .13, .15))
    im = photo(o)
    T = Toile()
    fond_nord(T, (0, .05), 1.4, 5)
    halo(T, (0, .1), .85, (.07, .75, .48), .75, 1.9)
    for i, (y, R, w, inc) in enumerate(((.10, .98, .15, -10), (-.30, .80, .13, 8), (.55, .70, .10, 6))):
        arc(T, (0, y), R, 175, 5, w, BOREAL, .32, inc, 3 + i, .8, 1.1, .8)
    sujet(T, im, (.45, 2.2, 1.5), (1.3, 2.3, 2.3), 1.15, .85, 1.25)
    for i, (y, R, w, inc) in enumerate(((.10, .98, .15, -10), (-.30, .80, .13, 8))):
        arc(T, (0, y), R, -8, -172, w, BOREAL, .32, inc, 8 + i, .95, 1.2, .75)
    etincelles(T, 44, (0, 0), 1.25, BOREAL, 6, None, .5, .0055, .09, 2.1, .3)
    fini(T, "p17_1")


def a2():
    """Reviens : les ailes se referment sur une flamme d'allie, comme un bouclier."""
    matieres_()
    A = ((3, 3, 41), (18, 3, 43), (31, 1, 31), (35, -1, 12))
    o = aile_face(1, (-84, -112), 1.0, 5.0, 1.12, A) + aile_face(-1, (-84, -112), 1.0, 5.0, 1.12, A, 200)
    h = tete_faucon((0, 0, 0), 1.0)
    pose(h, (0, 0, 0), (0, 0, -38), 1.25)                                         # il regarde par-dessus son aile
    pose(h, (0, -6, 47))
    o += h
    pose(o, (0, 6, -7), (0, 0, 0), .98)
    e = Vol((-14, -12, -26), (14, 12, 22), .4)                                     # l'allie : un buste de lumiere
    e.add(ell((0, 0, 11), (5.2, 5.0, 6.4)))
    e.add(limb([(0, 0, 4), (0, 0, -2)], [2.6, 3.4]), 1.6)
    e.add(limb([(-9, 0, -6), (0, 0, -3.5), (9, 0, -6)], [3.2, 4.4, 3.2]), 3.0)
    e.add(limb([(0, 0, -6), (0, 0, -24)], [8.0, 6.4]), 3.0)
    f = [e.mesh(e.D, M["aurore"], 9000)]
    pose(f, (0, -12, -16), (0, 0, 0), .92)
    vue(56, 34)
    lumiere((1, .97, .90), 2.5, (.12, .95, .60), 9, (.60, .95, 1), 9, (.10, .13, .15))
    point((0, -18, -12), (.20, 1, .65), 46, 5)
    im, if_ = photo(o), photo(f)
    T = Toile()
    fond_nord(T, (0, -.1), 1.4, 7, "rayons")
    halo(T, (0, -.05), .85, (.07, .80, .50), .8, 1.9)
    anneau(T, (0, -.02), .93, .045, AURORE, 1.0, .8, 3, .4)
    sujet(T, im, (.45, 2.2, 1.5), (1.3, 2.3, 2.3), 1.15, .85, 1.3)
    c = proj([(0, -12, -16)])[0]
    halo(T, c, .36, (.10, 1.2, .75), .8, 1.7, 1.3)
    sujet(T, if_, (1.2, 2.8, 2.2), (1.2, 2.8, 2.2), .55, .35, 1.2)
    halo(T, c + (0, .10), .20, (.4, 1.6, 1.1), .45, 1.6)
    arc(T, (0, -.02), .93, 235, 305, .10, BOREAL, 1.0, 0, 5, .9, 1.1, .7)
    etincelles(T, 40, tuple(c), 1.0, BOREAL, 6, 90, .8, .0055, .06, 2.0)
    fini(T, "p17_2")


def a3():
    """Oeil du cyclone : l'oeil du faucon au centre d'un tourbillon qui avale tout."""
    matieres_()
    mk("roc_", (.10, .115, .125), .8, lo=.45, hi=1.9, edge=1.8, scale=.05, ao=8, bump=.4, bump_scale=.3)
    c = np.zeros(3)
    o = [H.blob((0, 6, 0), (18.0, 10.0, 18.0), "iris", sub=5), H.blob((0, -2.2, 0), (8.4, 3.0, 8.4), "noir", sub=5), H.blob((-3.4, -5.6, 4.4), (2.3, 1.0, 2.3), "eclat", sub=3), H.blob((3.0, -5.2, -3.6), (1.0, .6, 1.0), "eclat", sub=3)]
    a = np.linspace(0, TAU_, 60)
    o.append(tu(np.stack([np.cos(a) * 17.4, 0 * a - 1.0, np.sin(a) * 15.2], 1), 2.2, 10, "noir"))
    g = np.random.default_rng(4)
    for r_, (nb, R, l, w, y) in enumerate(((20, 26, 25, 3.6, 5), (22, 21.5, 15, 3.0, 2), (22, 17.8, 9, 2.5, -1))):      # plumes en tourbillon autour de l'oeil
        for i in range(nb):
            q = TAU_ * (i + .5 * (r_ % 2)) / nb
            e = np.array((math.cos(q), 0, math.sin(q) * .92))
            t = np.array((-math.sin(q), 0, math.cos(q)))
            o.append(plume(e * R + (0, y, 0), e * .42 + t * .90, (0, -1, 0), l * g.uniform(.9, 1.1), w, i + 40 * r_, .55 if r_ == 0 else .8, r_ == 0 or (i + r_) % 2 == 0, 10))
    pi = []
    for i in range(18):                                                          # debris aspires
        q, R = g.uniform(0, TAU_), g.uniform(44, 62)
        s = g.uniform(2.0, 5.2)
        pi.append(place(rock(500 + i, (s * 1.3, s, s * .8), 10, 3, .45, .9, .02, .03, M["roc_"]), (math.cos(q) * R, -6, math.sin(q) * R), tuple(g.uniform(0, 360, 3))))
    pose(o, (0, 0, 0), (0, 0, 0), .80)
    vue(56, 34)
    lumiere((1, .97, .90), 2.5, (.12, .95, .60), 9, (.60, .95, 1), 9, (.10, .13, .15))
    im, ip = photo(o), photo(pi)
    T = Toile()
    fond_nord(T, (0, 0), 1.2, 9)
    q, t = np.hypot(X, Y / .94), np.arctan2(Y / .94, X)
    w = t - 2.6 * np.log(q + .10)                                                 # bras du cyclone
    n = np.clip(.5 + 1.25 * bruit(np.cos(w) * 2.2, np.sin(w) * 2.2, 4, 5, z=q * 1.4), 0, 1)
    b = (.5 + .5 * np.cos(w * 3 + 1.4 * n)) ** 1.3
    i = np.clip((.10 + .85 * n * b) * sstep(1.5, .45, q) + .25 * sstep(.75, .5, q), 0, 1)
    i = np.clip((i - .16) * 1.45, 0, 1)
    T.couvre(pinceau(rampe(i, BOREAL).astype(np.float32), 5, 6), sstep(.20, .40, q) * .97)
    halo(T, (0, 0), .75, (.07, .80, .50), .55, 1.9)
    sujet(T, ip, (.45, 2.0, 1.4), (.8, 1.9, 1.9), 1.0, .7, 1.2)
    sujet(T, im, (.45, 2.2, 1.5), (1.3, 2.3, 2.3), 1.05, .9, 1.3)
    for k in range(4):
        arc(T, (0, 0), .97 - .07 * k, 80 + 95 * k, 215 + 95 * k, .12, BOREAL, .94, 0, 4 + k, .85, 1.1, .75)
    halo(T, (0, 0), .30, (1.4, .80, .14), .30, 1.6)
    etincelles(T, 54, (0, 0), 1.3, BOREAL, 6, None, .5, .0055, .07, 2.1, .5)
    fini(T, "p17_3")


SORTS = dict(zip("P0123", (p, a0, a1, a2, a3)))

if __name__ == "__main__":
    for nom in sys.argv[sys.argv.index("--") + 1:]:
        if nom == "planche":
            reset()
            I.bande_(["p17_P", "p17_0", "p17_1", "p17_2", "p17_3"], "sorts_p17", 5)
            continue
        try:
            SORTS[nom]()
        except Exception:
            import traceback
            traceback.print_exc()
            log("Error", nom)
    log("FINI")
