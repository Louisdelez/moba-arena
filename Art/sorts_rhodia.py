"""Les cinq icones de sorts de Rhodia (256 x 256), dans la peinture de icones.py.

P Surregime   0 Changement de canon   1 Tir de suppression   2 Pinces a ours   3 Obus-cloche
Lancer : pool.ps1 -Max 2 -Timeout 900 'sorts_rhodia:P 0 1 2 3'   puis   'sorts_rhodia:planche'
"""
import math
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np
import h_rhodia as R_
import icones as I
from icones import *
from icones import H, M, PI, S, X, Y

I.vecu = sys.modules["vecu"]
TAU_ = 2 * PI
FORGE = (1.0, .44, .08)
BRAISE = [(0, (.034, .006, .002)), (.25, (.42, .060, .008)), (.55, (1.35, .34, .030)), (.82, (2.2, 1.10, .22)), (1, (2.9, 2.4, 1.3))]
G_, D_ = (3.0, 1.3, .3), (.60, .85, 1.5)
LUM = dict(cle=(1, .92, .80), kc=2.5, g=(1, .42, .09), kg=10, d=(.42, .58, 1), kd=5, amb=(.085, .075, .085))
A3 = lambda *q: np.array(q, float)


def mat_():
    base()
    sys.modules["atelier"].MOTIFS.clear()                                             # les images d'avant sont parties avec la scene
    R_.matieres_()
    mk("cadran", (.70, .60, .42), .55, lo=.7, hi=1.2, edge=.5, scale=.06, ao=5)
    mk("bronze_", (.42, .20, .060), .28, 1.0, lo=.45, hi=1.9, edge=2.2, scale=.05, ao=7, bump=.10, cavity=.95)
    lave("chauffe", (.10, .030, .016), (1.0, .34, .04), .10, .10, 9)


def nuit(T, c=(0, 0), k=1.0, seed=3, genre="spirale"):
    fond(T, (.012, .006, .007), (.050, .026, .026), (.62, .18, .025), c, k, .85, seed, genre)


def vapeur(T, jets, seed=2, clair=(.95, .74, .58), op=.9):
    m = np.zeros((S, S), np.float32)
    for (x, y), (u, v), L, r in jets:
        for t in np.linspace(0, 1, 9):
            m = np.maximum(m, (1 - .35 * t) * np.exp(-(np.hypot(X - x - u * L * t, Y - y - v * L * t) / (r * (.35 + .9 * t))) ** 2))
    fumee(T, m, (.10, .050, .042), clair, seed, 2.8, (-.5, .7), op)


def p():
    """Surregime : le manometre depasse la zone rouge, les vis sautent."""
    mat_()
    c, o = A3(0, 0, 0), []
    o += [tu([(0, 8, 0), (0, 2, 0), (0, -3, 0), (0, -3.2, 0)], [40, 44, 44, .3], 48, "cuivre_"), tu([(0, -2, 0), (0, -4.6, 0), (0, -4.7, 0)], [38, 38, .3], 48, "cadran")]
    q = np.linspace(0, TAU_, 65)
    o += [tu(np.stack([np.cos(q) * 39.5, 0 * q - 7, np.sin(q) * 39.5], 1), 3.6, 12, "laiton"), tu(np.stack([np.cos(q) * 45, 0 * q + 1, np.sin(q) * 45], 1), 3.0, 12, "fonte")]
    a_ = lambda t: math.radians(225 - 270 * t)
    for i in range(19):                                                           # graduations
        t = i / 18
        d = A3(math.cos(a_(t)), 0, math.sin(a_(t)))
        g = i % 3 == 0
        o.append(R_.poutre([d * (25 if g else 29) + (0, -5.4, 0), d * 33 + (0, -5.4, 0)], [1.5 if g else .8], [.6], "corps" if t < .66 else "tole", (0, 1, 0), 5, 8, 2, 20))
    for i in range(8):                                                            # zone rouge
        t0, t1 = .68 + i * .04, .72 + i * .04
        P = np.array([[A3(math.cos(a_(t)), 0, math.sin(a_(t))) * r + (0, -5.2, 0) for t in (t0, (t0 + t1) / 2, t1)] for r in (35.5, 24.5)])
        o.append(R_.coque(P, "braise" if i > 2 else "tole", None, (0, 30, 0), .5, .2, .05, .05, 0, 3, 2, False, (0, 0, 0, 0), angle=20))
    n = a_(1.06)
    d, s = A3(math.cos(n), 0, math.sin(n)), A3(-math.sin(n), 0, math.cos(n))
    o.append(R_.poutre([-d * 11 + (0, -9, 0), (0, -9, 0), d * 20 + (0, -9, 0), d * 35 + (0, -9, 0)], [3.6, 3.4, 2.4, .4], [1.2], "corps", (0, 1, 0), 3, 10, 14, 20))
    o += [tu([(0, -8, 0), (0, -12, 0), (0, -13, 0)], [6.6, 6.2, 4.0], 20, "laiton")]
    for i in range(8):
        q = (i + .5) * TAU_ / 8
        if i == 6:
            continue
        o.append(H.blob((math.cos(q) * 45, -3.5, math.sin(q) * 45), (3.4, 2.6, 3.4), "laiton", sub=2))
    o += R_.engrenage((-31, 6, -33), (0, -1, 0), 17, 11, 3.0, "fonte", "laiton") + R_.engrenage((37, 7, 32), (0, -1, 0), 15, 10, 3.0, "cuivre2", "fer")
    pose(o, (0, 0, 0), (-10, 0, 13), .96)
    vue(54, 34)
    lumiere(**LUM)
    im = photo(o)
    T = Toile()
    nuit(T, (0, 0), 1.5, 4, "rayons")
    halo(T, (.35, -.25), .75, (1.7, .55, .06), .9, 1.8)
    vapeur(T, [((-.62, .62), (-.6, .8), .8, .30), ((.62, .70), (.55, .85), .7, .26), ((.80, -.30), (1, .1), .6, .24)], 4)
    sujet(T, im, G_, D_, 1.20, .95, 1.35)
    f = proj([(d * 30 + (0, -9, 0)) * .96 @ rot(-10, 0, 13).T])[0]
    halo(T, f, .42, (2.0, .70, .08), 1.0, 1.6)
    halo(T, f, .12, (3, 2.0, .9), 1.1, 1.6)
    g = np.random.default_rng(2)
    L = []
    for i in range(6):
        a = -.9 + g.uniform(-.7, .7)
        u = np.array((math.cos(a), math.sin(a)))
        L.append(([f, f + u * .22, f + u * g.uniform(.4, .75)], [.05, .04, .002]))
    feu(T, L, BRAISE, 4, .07, 1.0, 2.6, .4, .5, .9)
    etincelles(T, 44, tuple(f), 1.2, BRAISE, 6, None, .5, .006, .09, 2.4, .1)
    fini(T, "p44_P")


def a0():
    """Changement de canon : les deux gueules face a nous, la rotative et le mortier, une fleche les fait tourner."""
    mat_()
    o = R_.six_soeurs()
    pose(o, (0, 0, -8.0))
    av = [q for q in o if getV(q)[:, 1].min() < -26]
    ar = [q for q in o if q not in av and getV(q)[:, 2].max() < 24 and abs(getV(q)[:, 0].mean()) < 9]
    for q in ar:
        q.hide_render = True
    for q in av:                                                                  # le canon est raccourci : on voit les deux gueules ensemble
        P = getV(q)
        P[:, 1] = np.where(P[:, 1] < -30, -30 + (P[:, 1] + 30) * .42, P[:, 1])
        P[:, 2] = np.where(P[:, 2].mean() < -2, P[:, 2] - 5.0, P[:, 2])
        setV(q, P)
    pose(av, (0, 30, 3.0))
    pose(av, (0, 0, 0), (0, 0, 24), 2.12)
    V_ = np.vstack([getV(q) for q in av])
    m_ = (V_.min(0) + V_.max(0)) / 2
    pose(av, (-m_[0], 0, -m_[2]))
    vue(52, 40, 6)
    lumiere(**LUM)
    im = photo(av)
    T = Toile()
    nuit(T, (0, 0), 1.5, 6)
    halo(T, (0, -.1), .85, (1.5, .46, .05), .9, 1.9)
    for a0_, a1_ in ((236, 118), (56, -62)):                                      # deux fleches qui tournent, derriere
        arc(T, (0, 0), .93, a0_, a1_, .19, BRAISE, 1.0, 0, 3, 1.0, 1.2, .9)
    for a in (118, -62):                                                          # pointes des fleches
        r = math.radians(a - 4)
        c = np.array((math.cos(r), math.sin(r))) * .86
        t_ = np.array((math.sin(r), -math.cos(r)))
        k, _, _ = trait([c - t_ * .10, c - t_ * .02, c + t_ * .24], [.02, .17, .002], 10)
        T.ajoute(flou(np.clip(k, 0, 1), 5) * .6, (1.6, .55, .07))
        T.couvre(rampe(np.clip(k, 0, 1) ** .6, BRAISE), sstep(0, .12, k))
    sujet(T, im, G_, D_, 1.30, 1.0, 1.35)
    etincelles(T, 30, (0, 0), 1.2, BRAISE, 6, None, .5, .006, .08, 2.3, .5)
    fini(T, "p44_0")


def a1():
    """Tir de suppression : la rotative crache, une nuee de balles traverse l'image."""
    mat_()
    o = R_.six_soeurs()
    pose(o, (0, 34, -12))
    pose(o, (0, 0, 0), (0, 0, 68), 1.12)
    pose(o, (0, 0, 0), (0, -13, 0))
    pose(o, (-26, 0, -9))
    vue(52, 38, 3)
    lumiere(**dict(LUM, d=(1, .55, .16), kd=11, g=(.42, .58, 1), kg=5))
    W = lambda q: (np.asarray(q, float) * 1.12) @ rot(0, 0, 68).T @ rot(0, -13, 0).T + (-26, 0, -9)
    point(tuple(W((0, -58, 6))), (1, .46, .10), 30, 5)
    im = photo(o)
    T = Toile()
    f = proj([W((0, -52, 0))])[0]
    u = proj([W((0, -90, 0))])[0] - f
    u = u / np.linalg.norm(u)
    n_ = np.array((-u[1], u[0]))
    fond(T, (.012, .006, .007), (.050, .026, .026), (.70, .22, .03), tuple(f), 1.5, .9, 6, (math.degrees(math.atan2(u[1], u[0])),))
    halo(T, f, .85, (1.8, .60, .07), 1.0, 1.7)
    sujet(T, im, D_, G_, 1.25, .9, 1.35)
    g = np.random.default_rng(4)
    L = []
    for i in range(15):                                                           # langue de feu
        a = g.normal() * .34
        d = u * math.cos(a) + n_ * math.sin(a)
        L.append(([f - u * .04, f + d * .22, f + d * g.uniform(.45, .95)], [.09, .11, .004]))
    feu(T, L, BRAISE, 5, .09, 1.0, 2.2, .45, .7, .95)
    for i in range(13):                                                           # traits des balles
        a, r0 = g.normal() * .17, g.uniform(.12, .75)
        d = u * math.cos(a) + n_ * math.sin(a)
        q0 = f + n_ * g.normal() * .05 + d * r0
        k, _, _ = trait([q0, q0 + d * .26, q0 + d * .34], [.003, .022, .010], 4)
        T.ajoute(flou(np.clip(k, 0, 1), 5) * .6, (2.0, .8, .12))
        T.ajoute(np.clip(k, 0, 1) ** .7 * 1.5, (2.8, 2.2, 1.2))
    halo(T, f, .20, (3, 2.2, 1.0), 1.3, 1.5)
    for i in range(7):                                                            # douilles ejectees
        c = np.array((-.55 + .15 * i + g.normal() * .04, .42 + .30 * math.sin(i * .9)))
        a = g.uniform(0, PI)
        d = np.array((math.cos(a), math.sin(a))) * .055
        k, _, _ = trait([c - d, c + d], [.028, .024], 3)
        T.couvre((.95, .52, .13), sstep(.0, .2, k))
        T.ajoute(sstep(.35, .8, k) * .8, (1.6, 1.0, .35))
    etincelles(T, 46, tuple(f), 1.3, BRAISE, 7, math.degrees(math.atan2(u[1], u[0])), .5, .006, .10, 2.4)
    fini(T, "p44_1")


def a2():
    """Pinces a ours : trois machoires ouvertes jetees au sol, la mieux placee nous attend."""
    mat_()
    g = np.random.default_rng(3)
    o, C = [], []
    for (x, y, z, s, rz, ouv) in ((0, -24, -20, 3.0, 12, .80), (-29, 22, 14, 2.05, -24, .85), (30, 26, 17, 1.95, 28, .85)):
        q = R_.pince_(9.0, ouv)
        pose(q, (0, 0, 0), (30, 0, rz), s)
        pose(q, (x, y, z))
        o += q
        C.append((x, y - 6, z + 4))
    vue(54, 36, 16, 0, (0, 0, 2))
    lumiere(**LUM)
    for c in C:
        point((c[0], c[1] - 6, c[2]), (1, .42, .08), 14, 4)
    im = photo(o)
    T = Toile()
    nuit(T, (0, -.3), 1.4, 9)
    P = [proj([c])[0] for c in C]
    for c, r in zip(P, (.62, .42, .42)):
        halo(T, (c[0], c[1] - .10), r, (1.8, .58, .06), 1.0, 1.7, .6)
        anneau(T, (c[0], c[1] - .14), r * 1.10, .026, FORGE, .42, .9, 3, .4)
    sujet(T, im, G_, D_, 1.50, .95, 1.35)
    for c, r in zip(P, (.24, .15, .15)):
        halo(T, c, r, (2.6, 1.2, .22), .9, 1.6)
    etincelles(T, 40, (0, -.35), 1.2, BRAISE, 6, 90, .8, .006, .08, 2.3)
    fini(T, "p44_2")


def a3():
    """Obus-cloche : la cloche de l'usine, chargee jusqu'a la gueule, tombe du ciel."""
    mat_()
    o = []
    prof = [(.1, 45), (9, 45), (14, 42.5), (17, 36), (19, 24), (21.5, 8), (26, -8), (32, -18), (35.5, -22), (36, -25), (33, -26), (29, -21), (.1, -18)]
    q = lathe(prof, 56, M["bronze_"], "cloche")
    o.append(q)
    for z, r in ((37, 17.8), (33.5, 18.4), (-4.5, 26.0), (-8.5, 27.8), (-19.5, 34.6)):
        a = np.linspace(0, TAU_, 57)
        o.append(tu(np.stack([np.cos(a) * r, np.sin(a) * r, 0 * a + z], 1), 1.15, 8, "laiton"))
    for z, r in ((20.5, 20.0), (4.0, 22.8)):                                      # frettes de fonte boulonnees : la cloche est devenue obus
        a = np.linspace(0, TAU_, 57)
        o.append(R_.net(lathe([(r - .8, z - 2.2), (r + 1.8, z - 1.8), (r + 1.4, z + 1.8), (r - 1.0, z + 2.2)], 56, M["fonte"], "frette", cap=False), 24))
        for i in range(14):
            b = i * TAU_ / 14
            o.append(H.blob((math.cos(b) * (r + 1.6), math.sin(b) * (r + 1.6), z), (1.5, 1.5, 1.5), "laiton", sub=2))
    a = np.linspace(-.15, PI + .15, 25)                                           # anse
    o.append(tu(np.stack([np.cos(a) * 9, 0 * a, 46 + np.sin(a) * 11], 1), 2.9, 12, "bronze_"))
    o += [tu([(0, 0, -14), (0, 0, -30)], [3.2, 3.6], 12, "fer"), H.blob((0, 0, -33), (8.6, 8.6, 9.0), "chauffe", sub=4), tu([(0, 0, -40), (0, 0, -47)], [3.6, 2.0], 10, "laiton")]
    for s in (1, -1):                                                             # deux ailettes de tole rouge
        P = np.array([[(s * 17, 0, 38), (s * 24, 0, 46), (s * 31, 0, 56)], [(s * 18.5, 0, 28), (s * 27, 0, 36), (s * 34, 0, 47)], [(s * 20, 0, 16), (s * 26, 0, 24), (s * 30, 0, 36)]], float)
        o.append(R_.coque(P, "tole", "fonte", (0, 40, 30), 1.6, 1.4, .4, .3, -.8, 8, 8, False, (1, 1, 1, 1), True, angle=20))
    pose(o, (0, 0, 0), (0, 0, 20))
    pose(o, (0, 0, 0), (16, 27, 0), .84)
    pose(o, (2, 0, 3))
    vue(55, 36)
    lumiere(**dict(LUM, kc=2.8))
    W = lambda q: (np.asarray(q, float)) @ rot(0, 0, 20).T * .84 @ rot(16, 27, 0).T + (2, 0, 3)
    point(tuple(W((0, -6, -34))), (1, .42, .08), 40, 6)
    im = photo(o)
    T = Toile()
    b, h = proj([W((0, 0, -36))])[0], proj([W((0, 0, 50))])[0]
    u = (h - b) / np.linalg.norm(h - b)
    n_ = np.array((-u[1], u[0]))
    nuit(T, tuple(b), 1.6, 8, "rayons")
    rayons(T, b, (2.2, .90, .14), 1.7, 6, 7, 1.4)
    g = np.random.default_rng(6)
    L = []
    for i in range(12):                                                           # trainee de feu au-dessus
        x = g.uniform(-.42, .42)
        q = h * .3 + n_ * x
        L.append(([q - u * .3, q + u * .35 + n_ * x * .1, q + u * .8 + n_ * x * .35, q + u * 1.6 + n_ * x * .7], [.06, .13, .10, .01]))
    feu(T, L, BRAISE, 5, .09, .9, 2.0, .5, .7, .9)
    sujet(T, im, G_, D_, 1.35, 1.0, 1.35)
    halo(T, b, .42, (2.2, .85, .10), 1.0, 1.6)
    halo(T, b, .13, (3, 2.2, 1.0), 1.1, 1.6)
    for R, k in ((.34, 1.0), (.56, .7), (.80, .45)):                               # le son de la cloche
        arc(T, tuple(b), R, math.degrees(math.atan2(-u[1], -u[0])) - 62, math.degrees(math.atan2(-u[1], -u[0])) + 62, .035, BRAISE, 1.0, 0, 3, k, .9, .5)
    etincelles(T, 50, tuple(b), 1.3, BRAISE, 6, math.degrees(math.atan2(u[1], u[0])), .8, .006, .10, 2.4)
    fini(T, "p44_3")


SORTS = dict(zip("P0123", (p, a0, a1, a2, a3)))

if __name__ == "__main__":
    for nom in sys.argv[sys.argv.index("--") + 1:]:
        if nom == "planche":
            reset()
            I.bande_(["p44_P", "p44_0", "p44_1", "p44_2", "p44_3"], "sorts_p44", 5)
            continue
        try:
            SORTS[nom]()
        except Exception:
            import traceback
            traceback.print_exc()
            log("Error", nom)
    log("FINI")
