"""Les cinq icones de sorts de Theodule (256 x 256), et les outils communs a mes cinq champions (71 a 75).

P Semelles de plomb   0 Harpon   1 Pression   2 Remous   3 Torpille
Lancer : pool.ps1 -Max 2 -Timeout 900 'sorts_theodule:P 0 1 2 3'   puis   'sorts_theodule:planche'
"""
import math
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np
import armes
import icones as I
from icones import *
from icones import H, M, PI, S, X, Y

I.vecu = sys.modules["vecu"]
TAU_ = 2 * PI
JAUNE = (1.0, .74, .20)
OR = [(0, (.030, .012, .001)), (.25, (.26, .11, .010)), (.55, (1.05, .52, .055)), (.82, (2.0, 1.35, .32)), (1, (2.9, 2.5, 1.4))]
MER = [(0, (.002, .010, .016)), (.25, (.010, .070, .095)), (.55, (.045, .32, .40)), (.82, (.42, 1.15, 1.20)), (1, (1.8, 2.5, 2.4))]


# ------------------------------------------------------------------ Outils communs
def morceaux(o, lo, hi):
    """Pieces du champion dont le centre tombe dans la boite lo-hi."""
    out = []
    for q in o:
        P = getV(q)
        c = (P.min(0) + P.max(0)) / 2
        if np.all(c >= lo) and np.all(c <= hi):
            out.append(q)
    return out


def recadre(o, c, r=(0, 0, 0), s=1.0, loc=(0, 0, 0)):
    """Ramene c a l'origine, tourne, grossit, puis pose en loc."""
    R_ = rot(*r).T
    for q in o:
        setV(q, (getV(q) - np.asarray(c, float)) @ R_ * s + np.asarray(loc, float))
    return o


def seg_(p0, p1, r0, r1=None):
    """Champ (0..1) d'un membre effile entre deux points de la toile."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    r1 = r0 if r1 is None else r1
    v = p1 - p0
    h = np.clip(((X - p0[0]) * v[0] + (Y - p0[1]) * v[1]) / (v @ v + 1e-9), 0, 1)
    d = np.hypot(X - p0[0] - h * v[0], Y - p0[1] - h * v[1]) - (r0 + (r1 - r0) * h)
    return sstep(.006, -.006, d)


def figure(c, h, inc=0.0, genre="chute"):
    """Silhouette d'un petit combattant, de hauteur h, tournee de inc degres."""
    a = math.radians(inc)
    R_ = np.array(((math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))))
    q = lambda x, y: np.array((x, y)) @ R_ * h + np.asarray(c, float)
    D = {"chute": (((0, .27), (-.20, .33), (-.27, .50)), ((0, .27), (.21, .20), (.33, .36)), ((-.04, .0), (-.17, -.17), (-.09, -.40)), ((.04, .0), (.20, -.13), (.34, -.31))),
         "debout": (((-.05, .28), (-.17, .12), (-.13, -.05)), ((.05, .28), (.18, .14), (.24, .02)), ((-.04, .0), (-.08, -.23), (-.09, -.48)), ((.04, .0), (.10, -.23), (.12, -.48))),
         "garde": (((-.05, .28), (-.16, .16), (-.02, .16)), ((.05, .28), (.17, .22), (.27, .36)), ((-.04, .0), (-.15, -.22), (-.20, -.48)), ((.04, .0), (.13, -.20), (.12, -.48)))}[genre]
    m = np.maximum(seg_(q(0, .42), q(0, .44), .085 * h), seg_(q(0, .28), q(0, .02), .105 * h, .080 * h))
    for (p0, p1, p2), w in zip(D, (.060, .060, .080, .080)):
        m = np.maximum(m, np.maximum(seg_(q(*p0), q(*p1), w * h, w * .85 * h), seg_(q(*p1), q(*p2), w * .85 * h, w * .60 * h)))
    return m


def ombre_chinoise(T, m, c=(.012, .010, .016), bord=(1, 1, 1), k=1.0, sens=(3, -4)):
    """Pose une silhouette sombre et son lisere de lumiere."""
    T.assombrit(flou(m, 10) * .5 * (1 - m))
    T.couvre(c, m)
    T.ajoute(np.clip(m - flou(decale(m, *sens), 1.5), 0, 1) * k, bord)


def eclat_(T, f, r=.30, c=(2.6, 1.9, .9), k=1.0, bras=(47, 137, 227, 317), l=.42):
    f = np.asarray(f, float)
    halo(T, f, r, c, .8 * k, 1.5)
    halo(T, f, r * .24, (3, 3, 3), 1.4 * k, 1.6)
    for q in bras:
        d = np.array((math.cos(math.radians(q)), math.sin(math.radians(q))))
        t, _, _ = trait([f, f + d * l], [.020, .001], 2)
        T.ajoute(np.clip(t, 0, 1) ** .8 * 1.3 * k, c)


def bulles(T, n, c, R, seed=0, coul=(.55, 1.2, 1.2), k=1.0, d=(0, 1), r=(.008, .045)):
    """Bulles cerclees, un reflet en haut a gauche."""
    g = np.random.default_rng(seed)
    for i in range(n):
        p = np.asarray(c, float) + g.normal(size=2) * R * .5 + np.asarray(d) * g.uniform(0, R)
        e = r[0] + (r[1] - r[0]) * g.random() ** 2.2
        q = np.hypot(X - p[0], Y - p[1])
        T.ajoute((np.exp(-((q - e) / (e * .16 + .003)) ** 2) * .8 + sstep(e, e * .2, q) * .10) * k, coul)
        T.ajoute(np.exp(-(np.hypot(X - p[0] + e * .42, Y - p[1] - e * .42) / (e * .22 + .002)) ** 2) * 1.6 * k, (1, 1, 1))


def lance(SORTS, noms, planche_):
    """Boucle d'entree commune."""
    for nom in sys.argv[sys.argv.index("--") + 1:]:
        if nom == "planche":
            reset()
            I.bande_(noms, planche_, 5)
            continue
        try:
            SORTS[nom]()
        except Exception:
            import traceback
            traceback.print_exc()
            log("Error", nom)
    log("FINI")


# ------------------------------------------------------------------ Theodule
def fond_mer(T, c=(0, 0), k=1.0, seed=3, genre="spirale"):
    fond(T, (.002, .010, .016), (.010, .062, .080), (.26, .21, .055), c, k, .75, seed, genre)


def lampes(kc=2.6):
    lumiere((1, .94, .80), kc, (.15, .75, .85), 9, (1, .72, .22), 8, (.05, .09, .11))


def p():
    """Semelles de plomb : le soulier retombe, le sable ondule, plus rien ne bouge."""
    import h_theodule as C_
    o, _ = C_.champion71()
    b = morceaux(o, (2, -40, -2), (30, 20, 21))
    recadre(b, (15, -7, 0), (0, 0, -52), 3.05, (0, 0, -30))
    vue(58, 32, 12, 0)
    lampes(2.9)
    im = photo(b)
    T = Toile()
    fond_mer(T, (0, -.35), 1.5, 4)
    c = (.02, -.56)
    fumee(T, np.clip(1.15 * np.exp(-((X / .95) ** 2 + ((Y + .66) / .24) ** 2)), 0, 1), (.045, .040, .022), (.62, .50, .24), 5, 1.3, op=.92)
    for R, k in ((.42, 1.2), (.68, .9), (.95, .6)):
        anneau(T, c, R, .055, JAUNE, .30, k, 3, .4)
    for a in range(9):                                                            # le sol se fend en etoile
        t = a * TAU_ / 9 + .3
        q = np.array((math.cos(t), math.sin(t) * .30))
        for L_, w in ((I.ligne_brisee(np.array(c) + q * .30, np.array(c) + q * (.85 + .2 * (a % 3)), a, .10, 5), .010),):
            D = I.distance(L_)
            T.ajoute(np.exp(-(D / w) ** 2) * 1.5 + np.exp(-D / (w * 4)) * .35, (1.9, 1.2, .32))
    L = []                                                                         # il est tombe droit
    for x in np.linspace(-.62, .55, 11):
        L.append(([(x * .7, .0), (x * .85, .55), (x, 1.25)], [.03, .075, .03]))
    feu(T, L, OR, 5, .03, .75, 2.4, .35, .5, .6)
    sujet(T, im, (.4, 1.6, 1.8), (2.4, 1.6, .5), 1.40, .9, 1.25)
    T.assombrit(sstep(.40, .80, Y) * .92 * im.a)                                    # la jambe se perd dans la chute
    feu(T, [([(x, 1.3), (x * .98, .85), (x * .95, .42)], [.05, .065, .004]) for x in np.linspace(.06, .82, 10)], OR, 8, .03, .75, 2.4, .4, .5, .80)
    m = sstep(-.55, -.85, Y + .05 * bruit(X * 5, Y * 5, 3, 2)) * np.exp(-(X / .8) ** 4)
    fumee(T, m * .9, (.05, .045, .025), (.80, .64, .30), 8, 1.3, op=.85)
    etincelles(T, 40, c, .95, OR, 5, None, .6, .0055, .09, 2.2, .35)
    bulles(T, 18, (0, -.1), .9, 6)
    fini(T, "p71_P")


def a0():
    """Harpon : le fer file, la corde se deroule derriere lui."""
    import h_theodule as C_
    base()
    C_.matieres_theodule()
    o = [q for q in C_.harpon() if getV(q)[:, 2].mean() > 24]
    recadre(o, (0, 15.2, 52), (0, 0, 90), 1.18)
    pose(o, (13, 0, 12), (0, 47, 0))
    vue(50, 34)
    lampes(3.0)
    im = photo(o)
    T = Toile()
    u, n = np.array((.731, .682)), np.array((-.682, .731))
    fond(T, (.002, .008, .013), (.008, .045, .058), (.45, .28, .04), (.4, .35), 1.4, .8, 6, (43,))
    g = np.random.default_rng(4)
    L = []
    for i in range(9):
        q = n * g.uniform(-.30, .30) + u * g.uniform(-.1, .4)
        L.append(([q, q - u * .5 + n * g.normal() * .05, q - u * 1.0 + n * g.normal() * .10, q - u * 1.7], [.02, .06, .05, .01]))
    feu(T, L, MER, 4, .06, .75, 2.0, .5, .4, .75)
    t = np.linspace(0, 1, 60)                                                     # la corde, en grandes boucles
    P = np.array((.02, -.02)) - u * (t * 1.75)[:, None] + n * (.20 * np.sin(t * 15) * np.clip(t * 2.2, 0, 1))[:, None]
    D, k = np.full((S, S), 9., np.float32), np.zeros((S, S), np.float32)
    for i in range(59):
        v = P[i + 1] - P[i]
        h = np.clip(((X - P[i, 0]) * v[0] + (Y - P[i, 1]) * v[1]) / (v @ v), 0, 1)
        d = np.hypot(X - P[i, 0] - h * v[0], Y - P[i, 1] - h * v[1])
        k = np.where(d < D, (i + h) / 59, k)
        D = np.minimum(D, d)
    w = .036
    T.assombrit(sstep(w * 2.2, w * .8, D) * .7)
    to = .5 + .5 * np.sin(k * 210 + D / w * 2.6)
    T.couvre(np.stack([.10 + .62 * to, .06 + .43 * to, .025 + .20 * to], -1) * (1 - .55 * (D / w) ** 2)[..., None], sstep(w, w * .86, D))
    sujet(T, im, (.4, 1.6, 1.8), (2.6, 1.8, .6), 1.25, .9, 1.3)
    eclat_(T, np.array((.74, .70)), .30, (2.6, 1.8, .55))
    bulles(T, 26, (-.3, -.3), 1.0, 5)
    etincelles(T, 30, (.6, .55), .9, OR, 6, 223, .5, .0055, .10, 2.2)
    fini(T, "p71_0")


def a1():
    """Pression : le casque dans sa bulle, l'eau qui gicle."""
    import h_theodule as C_
    o, H_ = C_.champion71()
    b = H_ + morceaux(o, (-34, -34, 128), (34, 40, 175))
    recadre(b, (0, -1, 163), (0, 0, 16), 1.72, (0, 0, -8))
    vue(56, 30, -3, 0)
    lampes(2.6)
    im = photo(b)
    T = Toile()
    fond_mer(T, (0, .05), 1.6, 7)
    halo(T, (0, .05), .85, (1.1, .70, .16), .7, 2.0)
    sujet(T, im, (.5, 1.8, 2.0), (2.4, 1.7, .6), 1.25, .85, 1.25)
    q = np.hypot(X, Y - .02)
    b_ = sstep(.93, .87, q) * sstep(.50, .92, q)
    T.ajoute(b_ * (.30 + .5 * np.clip(.5 + bruit(X * 4, Y * 4, 3, 5), 0, 1)), (.10, .75, .85))
    anneau(T, (0, .02), .91, .05, (1.0, .80, .32), 1.0, 1.25, 3, .5)
    arc(T, (0, .02), .90, 165, 60, .10, MER, 1.0, 0, 3, .95, 1.0, .6)
    arc(T, (0, .02), .90, -20, -120, .08, OR, 1.0, 0, 5, .9, 1.0, .6)
    L = []
    for a0_, s, w in ((200, 1, .085), (20, 1, .075), (300, -1, .06), (110, -1, .055)):     # deux courants lechent la bulle
        t = np.radians(a0_ + s * np.linspace(0, 100, 7))
        r = np.linspace(.98, 1.10, 7)
        L.append((np.stack([np.cos(t) * r, .02 + np.sin(t) * r], 1), [.01, w, w * .8, w * .4, .004]))
    feu(T, L, MER, 5, .06, 1.05, 2.6, .2, .6, .9)
    bulles(T, 22, (0, -.6), 1.2, 9)
    fini(T, "p71_1")


def a2():
    """Remous : lui au milieu, trois vagues rondes qui s'eloignent."""
    import h_theodule as C_
    o, H_ = C_.champion71()
    b = o + H_
    recadre(b, (0, 0, 95), (0, 0, 0), .50, (0, 0, 6))
    vue(62, 30, 34, 0)
    lampes(2.9)
    im = photo(b)
    T = Toile()
    c = (0, -.22)
    fond_mer(T, c, 1.5, 9)
    halo(T, c, .7, (.10, .85, .95), .7, 1.7, .55)
    def vague(R, w, a0, a1, s, k):                                                 # une crete d'eau : deux lames qui se chevauchent
        L = []
        for d, e in ((0, 1.0), (.045, .55)):
            t = np.radians(np.linspace(a0, a1, 14))
            r = R + d + .012 * np.sin(t * 9 + s)
            L.append((np.stack([c[0] + np.cos(t) * r, c[1] + np.sin(t) * r * .50 + d * 1.6], 1), np.array([.35, .8, 1, 1, 1, .8, .35]) * w * e))
        feu(T, L, MER, s, .055, k, 3.2, .0, .5, .95)
    for R, w, s in ((.92, .085, 2), (.62, .070, 5), (.35, .050, 8)):                    # moities arriere
        vague(R, w, 5, 175, s, .85)
    sujet(T, im, (.5, 1.8, 2.0), (2.4, 1.7, .6), 1.35, .95, 1.3)
    for R, w, s in ((.35, .062, 3), (.62, .090, 6), (.92, .115, 9)):                    # puis devant lui
        vague(R, w, 178, 362, s, 1.10)
    anneau(T, c, .78, .018, JAUNE, .50, .7, 3, .6)
    bulles(T, 16, (0, .1), 1.2, 4)
    fini(T, "p71_2")


def a3():
    """Torpille : elle poursuit, et tout ce qu'elle frole s'envole."""
    import h_theodule as C_
    base()
    C_.matieres_theodule()
    o = [C_.plein([(.02, -46), (3.0, -45), (6.0, -38), (9.2, -26), (11.0, -10), (11.4, 10), (10.6, 24), (8.2, 34), (4.8, 40), (.02, 42)], 26, "cuiv", 20)]
    for z, r, m_ in ((-24, 10.4, "laiton"), (-6, 11.9, "laiton"), (14, 11.9, "laiton"), (28, 10.3, "verdi")):
        o.append(C_.ferme_([(r - 1.4, z - 1.7), (r + .5, z - 1.4), (r + .5, z + 1.4), (r - 1.4, z + 1.7)], 26, m_, 24))
        if m_ == "laiton":
            o += C_.boulons(12, r + .6, z, .85, "verdi")
    for i in range(4):                                                              # ailerons
        a = i * PI / 2 + PI / 4
        e = np.array((math.cos(a), math.sin(a), 0))
        o.append(C_.poutre([e * 6 + (0, 0, -24), e * 15 + (0, 0, -36), e * 17 + (0, 0, -47)], [8.5, 7.0, 4.0], [.9, .8, .4], "verdi", tuple(np.cross(e, (0, 0, 1))), 5, 12, 8, 20))
    for i in range(5):                                                              # helice
        a = i * TAU_ / 5
        e, t = np.array((math.cos(a), math.sin(a), 0)), np.array((-math.sin(a), math.cos(a), 0))
        o.append(C_.poutre([(0, 0, -48), e * 6 + (0, 0, -48.5) + t, e * 12.5 + (0, 0, -48) + t * 3.5], [2.2, 4.4, 2.2], [.8, .7, .3], "laiton", tuple(t * .7 + np.array((0, 0, .7))), 3, 10, 7, 20))
    n = np.array((-.66, .72, 0.0))
    n /= np.linalg.norm(n)
    o += C_.dans(C_.hublot(5.6, "hublot", "laiton", "plomb", 8, 26, .8, .8), n * 11.6 + (0, 0, 4.0), n)
    o += C_.dans(C_.hublot(4.2, "hublot", "laiton", "plomb", 6, 22, .8, .8), np.array((0, 0, 41.2)), (0, 0, 1))
    dents = [C_.net(C_.pointe([(math.cos(b) * 7.6, math.sin(b) * 7.6, 35.2), (math.cos(b) * 7.4, math.sin(b) * 7.4, 38.0), (math.cos(b) * 6.4, math.sin(b) * 6.4, 40.6)], 1.3, .1, "os_", 5, 6, None, [1, .8, .1]), 16) for b in np.linspace(PI * .75 - 1.2, PI * .75 + 1.2, 7)]
    o += dents                                                                       # une gueule de requin peinte par un mousse
    pose(o, (0, 0, 0), (0, 0, 20), 1.0)
    pose(o, (4, 0, 4), (28, 0, 0))
    pose(o, (-9, 0, -7), (0, 62, 0), .92)
    vue(52, 36, 6, 0)
    lampes(3.0)
    im = photo(o)
    T = Toile()
    u, n2 = np.array((.88, .47)), np.array((-.47, .88))
    fond(T, (.002, .008, .013), (.008, .045, .058), (.45, .28, .04), (.45, .25), 1.5, .8, 8, (28,))
    g = np.random.default_rng(6)
    L = []
    for i in range(14):                                                            # sillage
        w = g.uniform(-.34, .34)
        q = -u * .25 + n2 * w * .5
        L.append(([q, q - u * .45 + n2 * w * .5, q - u * .9 + n2 * w * 1.1 + n2 * g.normal() * .06, q - u * 1.6 + n2 * w * 1.7], [.05, .10, .09, .02]))
    feu(T, L, MER, 5, .08, .95, 2.4, .35, .6, .9)
    f = np.array((.54, .24))
    halo(T, f + u * .15, .75, (1.0, .72, .20), .9, 1.8)
    L = []
    for R, w in ((.30, .075), (.50, .060), (.72, .045)):                                 # onde d'etrave
        t = np.radians(28 + np.linspace(-88, 88, 11))
        L.append((np.stack([f[0] - .16 + np.cos(t) * R, f[1] - .09 + np.sin(t) * R], 1), np.array([.05, .6, 1, 1, 1, .6, .05]) * w))
    feu(T, L, OR, 4, .04, 1.0, 2.8, .0, .6, .85)
    for inc, c, h in ((40, (-.08, .66), .56), (-65, (.56, -.52), .52)):                       # deux malheureux
        ombre_chinoise(T, figure(c, h, inc), (.012, .050, .062), (1.6, 2.6, 2.3), 1.2)
    sujet(T, im, (.5, 1.8, 2.0), (2.6, 1.8, .6), 1.30, .9, 1.3)
    halo(T, f, .28, (2.2, 1.5, .45), .8, 1.5)
    bulles(T, 26, (-.5, -.3), 1.0, 11)
    etincelles(T, 34, tuple(f), .8, OR, 6, None, .5, .0055, .08, 2.2, .3)
    fini(T, "p71_3")


SORTS = dict(zip("P0123", (p, a0, a1, a2, a3)))

if __name__ == "__main__":
    lance(SORTS, ["p71_P", "p71_0", "p71_1", "p71_2", "p71_3"], "sorts_p71")
