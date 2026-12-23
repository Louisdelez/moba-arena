"""Les cinq icones de sorts de Calixte (256 x 256), dans la peinture de icones.py.

P Fragile   0 Concentration   1 Volee   2 Veilleur de cristal   3 Fleche-cathedrale
Lancer : pool.ps1 -Max 2 -Timeout 900 'sorts_calixte:P 0 1 2 3'   puis   'sorts_calixte:planche'
"""
import math
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np
import h_calixte as C_
import icones as I
from icones import *
from icones import H, M, PI, S, X, Y

I.vecu = sys.modules["vecu"]
TAU_ = 2 * PI
GLACE = (.55, .86, 1.0)
FROID = [(0, (.004, .012, .034)), (.25, (.030, .12, .34)), (.55, (.18, .62, 1.35)), (.82, (.95, 1.7, 2.3)), (1, (2.2, 2.7, 3.0))]
G_, D_ = (.9, 1.9, 3.0), (1.6, 2.1, 2.8)
LUM = dict(cle=(.95, .98, 1), kc=2.4, g=(.22, .58, 1), kg=9, d=(.75, .90, 1), kd=7, amb=(.060, .085, .14))
A3 = lambda *q: np.array(q, float)


def halo(T, c, r, coul, k=1.0, p=1.6, ecr=1.0):
    """Le verre est deja clair : les grands halos restent en retrait, seuls les petits percent."""
    I.halo(T, c, r, coul, k * (.42 if r > .2 else .8), p, ecr)


def rayons(T, c, coul, k=1.0, *a):
    I.rayons(T, c, coul, k * .50, *a)


def sujet(T, im, g=None, d=None, expo=1.0, ombre=.75, detail=1.0):
    I.sujet(T, im, g, d, expo * .66, ombre, detail * 1.15, .60, .55, 1.0, 1.35)


def mat_():
    base()
    sys.modules["atelier"].MOTIFS.clear()                                             # les images d'avant sont parties avec la scene
    C_.matieres_()
    gemme("cristal", (.010, .060, .16), (.10, .46, .92), (.70, .94, 1.0), 1.5)
    gemme("cristal2", (.030, .12, .26), (.30, .70, 1.0), (.90, .99, 1.0), 1.7)
    gemme("profond", (.006, .024, .080), (.035, .19, .52), (.32, .72, 1.0), 1.2)


def nuit(T, c=(0, 0), k=1.0, seed=3, genre="spirale"):
    fond(T, (.004, .008, .020), (.012, .030, .076), (.032, .145, .36), c, k, .85, seed, genre)


def eclat_(a, b, w, e=.45, mat="cristal", haut=(0, -1, 0), t=.30):
    """Lame de verre taillee : deux pointes, quatre facettes de chaque cote."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = b - a
    d = d / np.linalg.norm(d)
    s = np.cross(d, haut)
    s = s / np.linalg.norm(s)
    n = np.cross(s, d)
    m = a + (b - a) * t
    V = [a, m + s * w, m + n * w * e, m - s * w, m - n * w * e, b]
    F = [(0, 2, 1), (0, 3, 2), (0, 4, 3), (0, 1, 4), (5, 1, 2), (5, 2, 3), (5, 3, 4), (5, 4, 1)]
    o = mesh("eclat", V, F, M[mat])
    C_.bpy_normales(o)
    return o


def fissures(T, c, n, R, seed, k=1.0, larg=.010):
    """Fissures en etoile et leurs traverses, blanches au coeur."""
    g = np.random.default_rng(seed)
    P = []
    for i in range(n):
        a, p = i * TAU_ / n + g.normal() * .14, np.array(c, float)
        L = [p]
        r = R * g.uniform(.7, 1.15)
        for q in range(4):
            a += g.normal() * .22
            p = p + np.array((math.cos(a), math.sin(a))) * r / 4
            L.append(p)
        P.append(L)
        f, _, _ = trait(L, [larg, larg * .8, larg * .55, larg * .3, .001], 10)
        T.ajoute(flou(np.clip(f, 0, 1), 3) * .6 * k, (.4, 1.0, 1.9))
        T.ajoute(np.clip(f, 0, 1) ** .7 * 1.3 * k, (2.0, 2.5, 2.8))
    for i in range(n):
        for q in (1, 2, 3):
            if g.random() < .68:
                f, _, _ = trait([P[i][q], P[(i + 1) % n][q]], [larg * .5, larg * .25], 4)
                T.ajoute(np.clip(f, 0, 1) ** .7 * .9 * k, (1.5, 2.1, 2.6))


def p():
    """Fragile : une rosace de verre fendue par une fleche, les eclats se detachent."""
    mat_()
    g = np.random.default_rng(4)
    o = C_.rosace_((0, 0, 0), 43, 8, 3.4)
    pose(o, (0, 0, 0), (0, 0, 90))
    fl = []
    for i in range(26):
        a = g.uniform(0, TAU_)
        r = g.uniform(8, 50)
        c = A3(math.cos(a) * r, -14 - g.uniform(0, 14), math.sin(a) * r)
        d = A3(math.cos(a + g.normal() * .8), -.3, math.sin(a + g.normal() * .8))
        fl.append(eclat_(c - d * g.uniform(3, 7), c + d * g.uniform(5, 11), g.uniform(2.4, 5.0), .35, ("cristal", "cristal2")[i % 2]))
    pose(o, (0, 0, 0), (-10, 0, 14))
    vue(54, 34)
    lumiere(**LUM)
    im, ie = photo(o), photo(fl)
    T = Toile()
    nuit(T, (0, 0), 1.4, 4)
    halo(T, (0, 0), .80, (.18, .60, 1.35), .9, 2.0)
    sujet(T, im, G_, D_, 1.45, .95, 1.35)
    fissures(T, (.03, .02), 9, 1.02, 7, 1.0, .017)
    halo(T, (.03, .02), .30, (.8, 1.7, 2.7), .8, 1.6)
    halo(T, (.03, .02), .08, (3, 3, 3), 1.4, 1.6)
    sujet(T, ie, G_, D_, 1.55, .7, 1.3)
    etincelles(T, 30, (0, 0), 1.1, FROID, 6, None, .5, .0055, .06, 2.2, .35)
    fini(T, "p43_P")


def a0():
    """Concentration : l'arc tendu a fond, la fleche accumule la lumiere."""
    mat_()
    o = C_.arc_cathedrale()
    garde = []
    for q in o:                                                                    # la corde droite s'en va : on la retend
        P = getV(q)
        if np.ptp(P[:, 2]) > 150 and np.ptp(P[:, 1]) < 3 or abs(P[:, 1].mean() - 12.6) < .6 and np.ptp(P[:, 2]) < 16:
            q.hide_render = True
            continue
        P[:, 0] *= 1.7
        P[:, 1] += np.abs(P[:, 2] / 105) ** 2 * 15                                 # les branches plient
        setV(q, P)
        garde.append(q)
    f = []
    for s in (1, -1):
        f.append(tu([(0, 26, s * 97), (0, 58, 0)], 1.0, 6, "eclat"))
    f += C_.fleche((0, 60, 0), (0, -34, 0), 1.5, taille=3.0)
    pose(garde + f, (0, 0, 0), (0, 0, 90), .56)
    pose(garde + f, (0, 0, 0), (0, 0, -16))
    pose(garde + f, (10, 0, 0), (0, -8, 0))
    vue(52, 34)
    lumiere(**LUM)
    im, fi = photo(garde), photo(f)
    T = Toile()
    b = proj([A3(24 + 10, 0, 3.5)])[0]
    c = np.array((.18, .0))
    nuit(T, (.45, .05), 1.5, 6)
    halo(T, (.40, .05), .85, (.16, .56, 1.3), .9, 1.9)
    for R, k in ((.92, .55), (.70, .75), (.48, 1.0)):                              # la jauge : arcs qui se resserrent sur la pointe
        arc(T, (.52, .06), R, 250, 60, .05, FROID, 1.0, 0, int(R * 9), k, .9, .55)
    sujet(T, im, G_, D_, 1.50, .95, 1.35)
    L = []
    g = np.random.default_rng(3)
    for i in range(10):                                                           # la lumiere converge vers la pointe
        a = g.uniform(0, TAU_)
        u = np.array((math.cos(a), math.sin(a)))
        L.append(([np.array((.62, .10)) + u * .03, np.array((.62, .10)) + u * .20 + np.array((-u[1], u[0])) * .08, np.array((.62, .10)) + u * g.uniform(.32, .52) + np.array((-u[1], u[0])) * .20], [.035, .022, .002]))
    feu(T, L, FROID, 5, .03, 1.0, 2.6, .35, .5, .8)
    sujet(T, fi, (2.0, 2.6, 3.0), (2.0, 2.6, 3.0), 1.7, .8, 1.2)
    p_ = proj([(A3(0, -52, 0) * .56) @ rot(0, 0, 90).T @ rot(0, 0, -16).T @ rot(0, -8, 0).T + (10, 0, 0)])[0]
    halo(T, p_, .34, (.8, 1.7, 2.7), .9, 1.5)
    halo(T, p_, .09, (3, 3, 3), 1.5, 1.6)
    for q, l in ((0, .42), (90, .42), (180, .42), (270, .42)):
        d = np.array((math.cos(math.radians(q)), math.sin(math.radians(q))))
        k, _, _ = trait([p_, p_ + d * l], [.024, .001], 2)
        T.ajoute(np.clip(k, 0, 1) ** .8 * 1.3, (1.9, 2.5, 2.9))
    etincelles(T, 36, tuple(p_), .9, FROID, 6, None, .5, .0055, .06, 2.2, .3)
    fini(T, "p43_0")


def a1():
    """Volee : sept fleches de verre partent en eventail."""
    mat_()
    o = []
    B = A3(0, 0, -64)
    for i in range(7):
        a = (i - 3) * .275
        d = A3(math.sin(a), -.10 * math.cos(i * 2.1), math.cos(a))
        L = 92 - 5 * abs(i - 3)
        y = -10 + 4.0 * abs(i - 3)
        q = C_.fleche(tuple(B + d * 26 + (0, y, 0)), tuple(B + d * L + (0, y, 0)), 1.25, taille=2.5 if i == 3 else 2.2, mat="verre3" if i % 2 else "verre2")
        o += q
        o.append(eclat_(B + d * (L + 1) + (0, y, 0), B + d * (L + 26) + (0, y, 0), 7.4 if i == 3 else 6.4, .42, "cristal2" if i % 2 else "cristal", t=.28))
    vue(56, 34, 0, 0, (0, 0, 3))
    lumiere(**LUM)
    im = photo(o)
    T = Toile()
    c = np.array((0, -1.12))
    nuit(T, (0, -.6), 1.5, 5, "rayons")
    rayons(T, c, (.5, 1.2, 2.2), 1.6, 4, 7, 1.7)
    halo(T, c, .95, (.22, .70, 1.5), 1.0, 1.8)
    L = []
    for i in range(7):                                                            # sillages
        a = (i - 3) * .275
        u = np.array((math.sin(a), math.cos(a)))
        L.append(([c + u * .10, c + u * .55, c + u * 1.0, c + u * 1.45], [.03, .07, .05, .004]))
    feu(T, L, FROID, 5, .05, .8, 2.2, .3, .6, .8)
    sujet(T, im, G_, D_, 1.55, .95, 1.3)
    for i in range(7):
        a = (i - 3) * .275
        f = proj([B + A3(math.sin(a), -.1, math.cos(a)) * (118 - 5 * abs(i - 3))])[0]
        halo(T, f, .12, (.9, 1.8, 2.8), .8 if i != 3 else 1.2, 1.6)
        halo(T, f, .035, (3, 3, 3), 1.1, 1.6)
    arc(T, (0, -1.12), 1.62, 128, 52, .07, FROID, 1.0, 0, 3, .55, .8, .4)
    etincelles(T, 40, (0, -.8), 1.8, FROID, 6, 90, .6, .0055, .08, 2.2, .2)
    fini(T, "p43_1")


def a2():
    """Veilleur de cristal : un oiseau de verre, ailes levees, la lumiere tombe de son coeur."""
    mat_()
    g = np.random.default_rng(6)
    o = []
    for s in (1, -1):                                                             # ailes : trois rangs de lames
        A = spline(np.array([(5, 2, 8), (17, 2, 22), (31, 1, 27), (44, 0, 25)], float), 40)
        for rg, (n, l0, l1, w, y, m_) in enumerate(((10, 24, 50, 5.6, 4, "profond"), (9, 16, 31, 5.0, 0, "cristal"), (7, 9, 17, 4.2, -4, "cristal2"))):
            for i in range(n):
                t = (i + .5) / n
                c = A[int(t * 39)] * (s, 1, 1) + (0, y, 0)
                a = math.radians(-86 + 142 * t ** 1.25)
                L = l0 + (l1 - l0) * math.sin(min(1, t * 1.05) * PI * .60)
                d = A3(math.cos(a) * s, 0, math.sin(a))
                o.append(eclat_(c - d * 4, c + d * L * g.uniform(.95, 1.05), w, .42, m_))
    # Corps en facettes, gorge, tete de faucon de profil
    o += [eclat_((0, -2, 26), (0, -2, -36), 13.5, .75, "cristal", t=.34), eclat_((0, -9, 20), (0, -8, -24), 9.0, .7, "cristal2", t=.32)]
    for x, l in ((-13, 34), (-7, 42), (0, 47), (7, 42), (13, 34)):                 # queue
        o.append(eclat_((x * .25, 1, -22), (x, 2, -22 - l), 4.6, .4, "cristal" if x % 2 else "profond", t=.5))
    o += [H.blob((0, -4, 30), (8.6, 9.0, 8.4), "cristal2", sub=2), eclat_((5, -8, 30.5), (18.5, -7, 26.5), 3.6, .9, "argent2", t=.3), eclat_((-3, -4, 35), (-13, -1, 45), 3.0, .5, "cristal2"), eclat_((-1, -5, 37), (-7, -2, 50), 2.8, .5, "cristal")]
    o.append(H.blob((4.2, -11.4, 32.0), (1.9, 1.4, 1.9), "eclat", sub=2))
    a = np.linspace(0, TAU_, 33)
    o += [tu(np.stack([np.cos(a) * 6.4, 0 * a - 16.5, 2 + np.sin(a) * 6.4], 1), 1.3, 8, "argent2"), H.blob((0, -16, 2), (5.6, 3.0, 5.6), "eclat", sub=3)]
    pose(o, (0, 0, 2), (0, 0, 0), .93)
    vue(55, 34, -4)
    lumiere(**dict(LUM, kc=2.0))
    point((0, -30, 4), (.55, .85, 1), 12, 5)
    im = photo(o)
    T = Toile()
    nuit(T, (0, .1), 1.4, 8)
    f, _, _ = trait([(0, .05), (0, -.6), (0, -1.5)], [.10, .52, 1.0], 12)           # cone de lumiere vers le sol
    T.ajoute(flou(np.clip(f, 0, 1), 6) * .55, (.45, 1.1, 1.9))
    halo(T, (0, .10), .85, (.20, .66, 1.45), 1.0, 1.9)
    rayons(T, (0, .04), (.7, 1.5, 2.4), 1.5, 4, 7, 1.2)
    anneau(T, (0, -.86), .78, .030, GLACE, .24, 1.0, 3, .4)
    sujet(T, im, G_, D_, 1.55, .95, 1.35)
    c = proj([A3(0, -16, 2) * .93 + (0, 0, 2)])[0]
    halo(T, c, .32, (.9, 1.8, 2.8), .9, 1.5)
    halo(T, c, .09, (3, 3, 3), 1.4, 1.6)
    halo(T, proj([A3(4.2, -11.4, 32) * .93 + (0, 0, 2)])[0], .05, (2.4, 2.8, 3), 1.2, 1.6)
    etincelles(T, 34, (0, -.1), 1.1, FROID, 6, 90, 1.2, .0055, .05, 2.2, .2)
    fini(T, "p43_2")


def a3():
    """Fleche-cathedrale : une fleche de clocher entiere, en verre, plantee du ciel."""
    mat_()
    g = np.random.default_rng(9)
    o = []
    # Dessinee debout, la pointe en bas (-Z)
    o += [eclat_((0, 0, 14), (0, 0, -62), 13.0, .75, "cristal2", t=.22), eclat_((0, -4, 8), (0, -3, -48), 7.0, .9, "cristal", t=.20)]
    for s in (1, -1):                                                              # clochetons
        o += [eclat_((s * 14, 0, 26), (s * 9, 0, -22), 5.4, .7, "cristal", t=.35), eclat_((s * 23, 1, 36), (s * 16, 1, -2), 4.4, .7, "profond", t=.35)]
        o += [tu([(s * 2, 0, 12), (s * 13, 0, 22), (s * 23, 1, 30)], [2.6, 2.2, 1.6], 10, "argent2", 14), H.blob((s * 14, 0, 27), (3.0, 3.0, 3.0), "argent2", sub=2), H.blob((s * 23, 1, 36), (2.4, 2.4, 2.4), "argent2", sub=2)]
    ro = C_.rosace_((0, 0, 0), 15, 8, 1.8)
    pose(ro, (0, -7, 20), (0, 0, 90))
    o += ro
    o += [tu([(0, 1, 30), (0, 1, 78)], [5.0, 4.0], 8, "argent2", None, False)]
    for z in (40, 52, 64):
        o.append(tu([(0, 1, z - 1.2), (0, 1, z + 1.2)], 6.0, 10, "corps"))
    for s in (1, -1):                                                              # empennage en ogives
        for i in range(3):
            o.append(eclat_((s * 3, 0, 36 + i * 13), (s * (22 - 2 * i), 1, 60 + i * 15), 6.0, .3, ("cristal", "cristal2", "cristal")[i], t=.42))
    def place(q):                                                                  # penchee : elle vient d'en haut a droite
        return (np.asarray(q, float) * .66) @ rot(0, 34, 0).T + (-3, 0, -2)
    for q in o:
        setV(q, place(getV(q)))
    tip = place((0, 0, -62))
    ec = []
    for i in range(20):                                                           # couronne de cristaux au point d'impact
        a = PI * (i + .5) / 20
        d = A3(math.cos(a) * 1.1, -.25 + .5 * (i % 2), math.sin(a) * .9 + .12)
        if .45 < a < 1.75:                                                         # l'axe de la fleche reste degage
            continue
        ec.append(eclat_(tip + d * 4, tip + d * g.uniform(15, 27), g.uniform(2.6, 4.6), .7, ("cristal", "profond", "cristal2")[i % 3], t=.3))
    vue(56, 34, 0, 0, (0, 0, 0))
    lumiere(**LUM)
    im, ie = photo(o), photo(ec)
    T = Toile()
    t = proj([tip])[0]
    u = proj([place((0, 0, 60))])[0] - t
    u = u / np.linalg.norm(u)
    fond(T, (.004, .008, .020), (.012, .030, .076), (.036, .16, .38), tuple(t), 1.6, 1.0, 6, "rayons")
    halo(T, t, .95, (.20, .66, 1.45), 1.0, 1.7)
    rayons(T, t, (.7, 1.5, 2.4), 1.8, 4, 7, 1.5)
    L = []
    for i in range(9):
        n_ = np.array((u[1], -u[0])) * g.uniform(-.34, .34)
        L.append(([t + u * .3 + n_ * .6, t + u * .9 + n_, t + u * 1.6 + n_ * 1.2, t + u * 2.4 + n_ * 1.3], [.04, .09, .06, .01]))
    feu(T, L, FROID, 5, .05, .75, 2.2, .3, .6, .7)
    anneau(T, tuple(t), .80, .040, GLACE, .30, 1.1, 3, .4)
    sujet(T, ie, G_, D_, 1.35, .9, 1.3)
    sujet(T, im, G_, D_, 1.55, 1.0, 1.35)
    halo(T, t, .36, (1.0, 1.9, 2.8), 1.1, 1.5)
    halo(T, t, .10, (3, 3, 3), 1.6, 1.6)
    c = proj([place((0, -10, 20))])[0]
    halo(T, c, .16, (.8, 1.7, 2.8), .7, 1.6)
    etincelles(T, 48, tuple(t), 1.2, FROID, 6, 90, .9, .006, .09, 2.3)
    fini(T, "p43_3")


SORTS = dict(zip("P0123", (p, a0, a1, a2, a3)))

if __name__ == "__main__":
    for nom in sys.argv[sys.argv.index("--") + 1:]:
        if nom == "planche":
            reset()
            I.bande_(["p43_P", "p43_0", "p43_1", "p43_2", "p43_3"], "sorts_p43", 5)
            continue
        try:
            SORTS[nom]()
        except Exception:
            import traceback
            traceback.print_exc()
            log("Error", nom)
    log("FINI")
