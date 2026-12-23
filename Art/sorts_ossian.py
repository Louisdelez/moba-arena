"""Les cinq icones de sorts d'Ossian (256 x 256), dans la peinture de icones.py.

P Glas   0 Dernier coup   1 Enclos   2 Brume de deuil   3 La Dame du glas
Lancer : pool.ps1 -Max 2 'sorts_ossian:P 0 1 2 3'   puis   'sorts_ossian:planche'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import h_ossian as HO
from sorts_hilda import *

SPEC_ = [(0, (.004, .015, .06)), (.28, (.02, .10, .42)), (.56, (.13, .52, 1.55)), (.82, (.70, 1.45, 2.5)), (1, (1.9, 2.5, 3.0))]
FOND_O = ((.005, .006, .016), (.022, .030, .075), (.07, .22, .62))


def depart():
    base()
    HO.matieres_ossian()
    gemme("ame_i", (.012, .06, .22), (.12, .45, 1.0), (.80, .95, 1), 1.5, .05, .25, .6)
    gemme("ame_f", (.008, .035, .13), (.05, .22, .62), (.45, .75, 1), 1.0, .05, .35, .6)
    roche("roc_i", (.095, .100, .125))
    roche("terre_i", (.060, .050, .052))
    mk("nuit_i", (.012, .013, .024), .7, lo=.5, hi=2.2, edge=1.0, scale=.05, ao=10, bump=.1)


def lumiere_lune(k=1.0, chaud=False):
    lumiere((.86, .93, 1), 2.7 * k, (.20, .55, 1), 9, (.40, .72, 1) if not chaud else (1, .70, .35), 8, (.075, .090, .155))


def main_spectrale(c, d, s, seed=0, mat="ame_i", ouv=1.0, cote=1):
    """Main decharnee qui se tend : avant-bras, paume, cinq doigts crochus. d = direction (x, z)."""
    g = np.random.default_rng(seed)
    d = A3(d[0], 0, d[1]) / math.hypot(*d)
    n = A3(d[2], 0, -d[0]) * cote
    f = A3(0, -1, 0)
    c = A3(*c)
    v = Vol(c - 30 * s, c + 30 * s, .55 * max(.6, s))
    v.add(limb([c - d * 26 * s, c - d * 12 * s, c - d * 4 * s], [2.6 * s, 2.0 * s, 2.6 * s], 14))
    v.add(limb([c - d * 26 * s + n * 1.6 * s, c - d * 12 * s + n * 1.8 * s, c - d * 4 * s + n * 1.2 * s], [1.6 * s, 1.3 * s, 1.6 * s], 14), .8 * s)
    v.add(limb([c - d * 3 * s, c + d * 3 * s], [3.6 * s, 4.4 * s], 6, (tuple(f), 1.7)), 2.0 * s)
    for i, (x, l, a) in enumerate(((-3.6, 9.5, -.34), (-1.3, 11.5, -.10), (1.2, 11.2, .12), (3.5, 9.0, .36))):
        e = d * math.cos(a * ouv) + n * math.sin(a * ouv)
        p = c + d * 5 * s + n * x * s
        q = [p - d * 3 * s, p + e * l * .42 * s + f * 1.2 * s, p + e * l * .80 * s + f * 3.6 * s, p + e * l * .98 * s + f * 7.4 * s]
        v.add(limb(q, [1.55 * s, 1.15 * s, .95 * s, .12 * s], 18), .8 * s)
        v.add(ell(tuple(q[1]), (1.5 * s,) * 3), .6 * s)
        v.add(ell(tuple(q[2]), (1.25 * s,) * 3), .5 * s)
    e = -n * .85 + d * .45
    p = c - n * 3.0 * s
    v.add(limb([p, p + e * 5 * s + f * 1.6 * s, p + e * 8.0 * s + d * 2.6 * s + f * 4.0 * s], [1.7 * s, 1.2 * s, .15 * s], 14), 1.0 * s)
    return v.mesh(v.D.astype(np.float32), M[mat], 26000)


def tombe(c, w, h, seed=0, rz=0.0, ry=0.0, mat="roc_i"):
    """Pierre tombale simple pour l'icone : haut arrondi, croix gravee."""
    v = Vol((-w - 3, -6, -3), (w + 3, 6, h + 4), .7)
    q = np.where(v.Z > h - w, np.hypot(v.X, v.Z - (h - w)) - w, np.abs(v.X) - w)
    D = np.maximum(np.maximum(q, np.abs(v.Y) - 3.2), -v.Z)
    P = np.stack(np.broadcast_arrays(v.X, v.Y, v.Z), -1).reshape(-1, 3)
    v.D = (np.broadcast_to(D, v.n) + .9 * fbm(P * .12, 3, seed).reshape(v.n)).astype(np.float32).copy()
    croix = np.minimum(np.maximum(np.abs(v.X) - w * .13, np.abs(v.Z - h * .60) - h * .22), np.maximum(np.abs(v.X) - w * .46, np.abs(v.Z - h * .68) - w * .13))
    v.D = np.maximum(v.D, -np.maximum(croix, v.Y + 2.0)).astype(np.float32)
    lu = v.mesh(np.maximum(np.broadcast_to(croix, v.n) + .1, np.abs(v.Y + 1.2) - .6).astype(np.float32), M["ame_i"], 3000)
    L = [v.mesh(v.D, M[mat], 16000), lu]
    for q in L:
        place(q, c, (0, ry, rz))
    return L


def ondes(T, c, n, R0, pas, k=1.0, a=(0, 360), ecr=1.0):
    """Ondes sonores : anneaux fins de plus en plus pales."""
    for i in range(n):
        anneau(T, c, R0 + pas * i, .040, (.30, .70, 1.0), ecr, k * (1 - .75 * i / n), 3 + i, .5)


def p():
    """Glas : la cloche sonne, des mains spectrales sortent de terre."""
    depart()
    o = []
    for q in HO.cloche(27, 47, "bronze", "bronzec", 48, True, True, 2):
        o.append(q)
    for q in o:
        HO.oriente(q, (-6, 0, 52), (.30, -.12, -1), .4)
    o += [tu([(-7, 0, 60), (-6, 0, 52)], 1.8, 8, "ferr")]
    m = [main_spectrale((-37, -10, -20), (-.10, 1), 1.18, 1), main_spectrale((-13, -16, -33), (.05, 1), 1.0, 2, cote=-1), main_spectrale((15, -14, -29), (.0, 1), 1.12, 3), main_spectrale((39, -8, -16), (.22, 1), 1.12, 4, cote=-1)]
    g = np.random.default_rng(2)
    t = [place(rock(20 + i, (s, s * .8, s * .55), 13, 3, .5, .9, .03, .04, M["terre_i"]), (x, y, z), tuple(g.uniform(0, 360, 3))) for i, (x, y, z, s) in enumerate(((-46, -4, -57, 30), (-22, -8, -60, 26), (2, -8, -61, 28), (26, -8, -60, 28), (50, -4, -56, 30), (0, 12, -62, 70)))]
    vue(56, 34)
    lumiere_lune(chaud=True)
    point((-2, -20, -2), (.3, .7, 1), 10, 6)
    im, im2 = photo(montre_seule(o + m + t) and o), photo(m + t)
    T = Toile()
    c = proj([(3, 0, 8)])[0]
    fond(T, *FOND_O, c, 1.3, .9, 6, "rayons")
    ondes(T, c, 4, .52, .20, .95)
    halo(T, c, .52, (.25, .85, 1.9), .8, 1.7)
    sujet(T, im, (.7, 1.6, 3.0), (2.4, 1.6, .8), 1.18, .85, 1.25)
    halo(T, c, .15, (1.6, 2.4, 3.0), .8, 1.5, .55)
    fumee(T, sstep(-.45, -.95, Y + .10 * np.sin(X * 5)) * .9, (.012, .022, .060), (.12, .34, .80), 4, 2.2, (0, 1), .75)
    sujet(T, im2, (.8, 1.9, 3.0), (.8, 1.9, 3.0), 1.10, .7, 1.2)
    etincelles(T, 44, (0, -.3), 1.2, SPEC_, 5, 90, .5, .0055, .06, 2.2)
    fini(T, "p24_P")


def a0():
    """Dernier coup : le marteau-cloche s'abat, une tombe s'ouvre sous le choc."""
    depart()
    o = HO.marteau_glas()
    for q in o:                                                                    # (epaisseur x, frappe y, manche z) -> image, bouche vers le bas
        P = getV(q)
        setV(q, np.stack([P[:, 2], P[:, 0], -P[:, 1]], 1))
    autour(o, (75, 0, -8), (0, 0, 0), 1.30)
    autour(o, (0, 0, 0), (0, 24, 0), 1.0, (6, -2, 17))
    v = Vol((-62, -30, -62), (62, 34, -20), .8)
    P = np.stack(np.broadcast_arrays(v.X, v.Y, v.Z), -1).reshape(-1, 3)
    v.D = (v.Z + 39 + 3.0 * fbm(P * .05, 4, 4).reshape(v.n) + 1.2 * fbm(P * .16, 3, 5).reshape(v.n)).astype(np.float32)
    cer = np.array([(-20, -14), (18, -14), (25, -2), (16, 16), (-16, 16), (-25, -2)], float)   # forme de cercueil vue de dessus
    d = np.full(v.n, -1e3, np.float32)
    for a, b in zip(cer, np.roll(cer, -1, 0)):
        u = (b - a) / np.linalg.norm(b - a)
        d = np.maximum(d, (v.X - a[0]) * u[1] - (v.Y - a[1]) * u[0])
    v.D = np.maximum(v.D, -np.maximum(d, -54 - v.Z)).astype(np.float32)
    s_ = [v.mesh(v.D, M["terre_i"], 60000)]
    s_.append(H.blob((0, 2, -55), (24, 16, 4), "ame_i", sub=4))
    g = np.random.default_rng(3)
    s_ += [place(rock(50 + i, (s, s * .8, s * .7), 13, 3, .5, .9, .03, .04, M["terre_i"]), (x, y, z), tuple(g.uniform(0, 360, 3))) for i, (x, y, z, s) in enumerate(((-34, -10, -37, 15), (33, -12, -37, 17), (-42, 2, -20, 9), (45, 0, -12, 10), (-30, -8, -8, 6), (36, -8, 6, 6), (-50, 6, -36, 18), (52, 8, -36, 18)))]
    vue(56, 34, 14, 0, (0, 0, -3))
    lumiere_lune(chaud=True)
    point((0, -4, -44), (.3, .7, 1), 22, 6)
    im, im2 = photo(montre_seule(o + s_) and s_), photo(o)
    T = Toile()
    c = proj([(2, -4, -36)])[0]
    fond(T, *FOND_O, c, 1.3, 1.0, 9, "rayons")
    sujet(T, im, (.7, 1.6, 3.0), (.8, 1.6, 2.8), 1.15, .8, 1.25)
    for x, h, w in ((-.24, .95, .10), (-.08, 1.25, .13), (.10, 1.2, .13), (.27, .9, .10)):      # la lumiere de la fosse monte
        q, t, _ = trait([c + (x, -.10), c + (x * 1.5, h)], [w, w * 1.6], 8)
        T.ajoute(flou(np.clip(q, 0, 1), 9) * (1 - t) ** 1.4 * .75, (.22, .75, 1.8))
    ondes(T, c, 3, .50, .22, .9, ecr=.36)
    sujet(T, im2, (.7, 1.6, 3.0), (2.2, 1.6, .9), 1.18, .9, 1.25)
    halo(T, c, .30, (.8, 1.8, 2.8), .8, 1.5, .5)
    for i in range(12):
        q = math.radians(g.uniform(10, 170))
        u = A3(math.cos(q), math.sin(q) * .7)
        k, _, _ = trait([c + u * .16, c + u * g.uniform(.45, .85)], [.020, .001], 3)
        T.ajoute(np.clip(k, 0, 1) ** .7 * .7, (.7, 1.6, 2.8))
    etincelles(T, 50, c, 1.2, SPEC_, 5, 90, .7, .006, .07, 2.3, .2)
    fini(T, "p24_0")


def a1():
    """Enclos : un cercle de tombes enferme une proie, chaines de lumiere entre elles."""
    depart()
    o, P = [], []
    n = 8
    for i in range(n):
        b = -PI / 2 + PI / n + i * TAU_ / n
        x, y = math.cos(b) * 42, math.sin(b) * 36
        k = 1.16 if y > 0 else 1.04
        P.append((x, y, 21 if y > 0 else 13))
        o += tombe((x, y, -8), 9.0 * k, 32 * k if y > -10 else 25 * k, i, math.degrees(b) + 90, (-1) ** i * 4)
    e = silhouette([([(0, 0, -8), (0, 0, 2), (0, 0, 9)], [4.6, 5.4, 5.6]), ((0, 0, 17), (4.2, 4.2, 4.8)), ([(-3, 0, 10), (-9, -2, 3), (-6, -5, -2)], [2.8, 2.2, 1.4]), ([(3, 0, 10), (9, -3, 12), (11, -5, 19)], [2.8, 2.2, 1.4]), ([(-2, 0, -8), (-4, 0, -17)], [3.4, 2.0]), ([(2, 0, -8), (5, -1, -17)], [3.4, 2.0])], "nuit_i", 2.0, .5, 20000, ((-16, -12, -22), (16, 12, 26)))
    pose([e], (0, -2, 11), (0, 0, 20), 1.18)
    v = Vol((-74, -66, -22), (74, 70, -4), .95)
    Q = np.stack(np.broadcast_arrays(v.X, v.Y, v.Z), -1).reshape(-1, 3)
    v.D = (np.maximum(v.Z + 9, np.hypot(v.X, v.Y) - 70) + 1.8 * fbm(Q * .06, 4, 2).reshape(v.n) + .8 * fbm(Q * .2, 3, 5).reshape(v.n)).astype(np.float32)
    so = [v.mesh(v.D, M["terre_i"], 60000)]
    vue(53, 34, 36, 0, (0, 0, 1))
    lumiere_lune()
    point((0, 0, 4), (.3, .7, 1), 26, 10)
    im, im2 = photo(montre_seule(o + [e] + so) and o + so), photo([e])
    T = Toile()
    fond(T, *FOND_O, (0, 0), 1.0, .9, 3)
    sujet(T, im, (.7, 1.6, 3.0), (.7, 1.6, 3.0), 1.15, .7, 1.25)
    c = proj([(0, 0, -6)])[0]
    halo(T, c, .46, (.20, .80, 1.9), .55, 2.0, .62)
    R_ = proj(P)
    for i in range(n):                                                             # liens de lumiere
        a, b = R_[i], R_[(i + 1) % n]
        m = (a + b) / 2 - (0, .045)
        q, _, _ = trait([a, m, b], [.012, .016, .012], 16)
        T.ajoute(flou(np.clip(q, 0, 1), 6) * .9, (.20, .75, 1.9))
        T.ajoute(np.clip(q, 0, 1) ** .8 * .9, (.9, 1.8, 2.8))
    halo(T, proj([(0, -2, 14)])[0], .34, (.35, 1.2, 2.4), .75, 1.6)
    sujet(T, im2, (.8, 1.9, 3.0), (.8, 1.9, 3.0), .75, .9, 1.1)
    fumee(T, sstep(.55, 1.15, np.hypot(X, Y * 1.1)) * .8, (.010, .016, .045), (.09, .24, .58), 7, 2.2, (0, 1), .8)
    etincelles(T, 40, c, 1.1, SPEC_, 5, 90, .7, .0055, .06, 2.2)
    fini(T, "p24_1")


def a2():
    """Brume de deuil : un revenant bondit hors de la brume, griffes en avant."""
    depart()
    k = I.crane_hd("ame_f", 1.72, 1.35)
    k = k if isinstance(k, (list, tuple)) else [k]
    pose(list(k), (0, 0, 0), (-14, 0, 14), 1.0)
    pose(list(k), (2, 4, 15), (0, 0, 0), 1.0)
    m = [main_spectrale((-31, -30, -8), (-.55, .75), 1.35, 1), main_spectrale((37, -34, -16), (.45, .85), 1.45, 3, cote=-1)]
    dos = [silhouette([([(4, 14, 2), (6, 20, -16), (12, 26, -34)], [11, 17, 14]), ([(-4, 14, -4), (-21, 6, -12), (-16, -10, -27), (-10, -27, -37)], [9, 7, 5, 3.4]), ([(10, 14, -4), (29, 6, -14), (26, -12, -34), (19.5, -31, -49)], [9, 7, 5, 3.6])], "ame_f", 5.0, .9, 30000, ((-46, -26, -60), (56, 46, 24)))]
    vue(56, 34)
    lumiere_lune()
    im = photo(montre_seule(list(k) + m + dos))
    T = Toile()
    fond(T, *FOND_O, (0, .15), 1.4, .95, 8, "spirale", 1.3)
    r = np.hypot(X, (Y - .1) * 1.05)
    fumee(T, sstep(1.25, .35, r) * .9, (.014, .028, .085), (.16, .42, .95), 5, 2.0, (-.4, 1), .85)
    halo(T, (0, .2), .60, (.18, .70, 1.8), .7)
    sujet(T, im, (.8, 1.9, 3.0), (.8, 1.9, 3.0), .92, .95, 1.4)
    c = proj([(2, 0, 20)])[0]
    for s in (1, -1):                                                             # orbites ardentes, trainees
        q = c + A3(s * .105 + .01, .02)
        halo(T, q, .085, (.5, 1.5, 2.8), .8, 1.6)
        halo(T, q, .034, (2.6, 2.9, 3), 1.2, 1.6)
        t, _, _ = trait([q, q + (s * .10, .10), q + (s * .16, .28)], [.026, .018, .002], 14)
        T.ajoute(np.clip(t, 0, 1) * .8, (.5, 1.5, 2.8))
    b = sstep(-.30, -1.0, Y + .12 * bruit(X * 2, Y * 2, 3, 5))
    fumee(T, b * 1.0, (.012, .024, .072), (.18, .48, 1.05), 12, 2.4, (-.3, 1), .92)      # il sort de la brume
    etincelles(T, 44, (0, -.2), 1.2, SPEC_, 5, 100, .8, .0055, .06, 2.1)
    fini(T, "p24_2")


def a3():
    """La Dame du glas : grande revenante voilee, une cloche entre les mains."""
    depart()
    mk("voile_i", (.150, .190, .330), .55, lo=.35, hi=1.9, edge=1.2, scale=.05, ao=14, bump=.12, bump_scale=.3, cavity=.95)
    mk("robe_i", (.040, .048, .110), .6, lo=.4, hi=2.4, edge=1.3, scale=.05, ao=14, bump=.12, cavity=.95)
    v = Vol((-52, -34, -62), (52, 34, 52), .85)
    th = np.arctan2(v.X, -v.Y)
    w = v.new()                                                                   # voile : tete puis epaules, plis qui tombent
    w.add(ell((0, 0, 30), (11.5, 12.5, 14.5)))
    w.add(limb([(0, 1, 20), (0, 2, 4), (0, 4, -16), (0, 6, -40), (0, 8, -66)], [11.5, 19, 22, 27, 34], 30, ((0, 1, 0), .72)), 8)
    pl = (1 - 2 * np.abs(np.sin(th * 5.5 + .6 * np.sin(th * 2) + v.Z * .015))) * np.interp(v.Z, [-60, 0, 22, 36], [3.4, 1.9, .7, .2]) + .7 * np.sin(th * 13 + v.Z * .05) * sstep(24, 0, v.Z)
    D = w.D - pl
    ouv = v.full(ell((0, -13, 29.5), (6.9, 12, 10.0)))                             # l'ouverture du visage
    fente = np.maximum(np.abs(v.X) - np.interp(v.Z, [-60, -20, 12, 20], [15, 9.0, 1.0, .1]), v.Y)         # le voile s'ouvre devant
    voile = np.maximum(np.maximum(np.abs(D) - .8, -ouv), -np.maximum(fente, v.Z - 18))
    robe = np.maximum(D + 3.2, v.Z - 17)
    o = [v.mesh(voile.astype(np.float32), M["voile_i"], 90000), v.mesh(robe.astype(np.float32), M["robe_i"], 40000)]
    o.append(H.blob((0, 1.0, 29.5), (7.8, 6.4, 10.4), "nuit_i", sub=5))             # visage : un vide pale
    f = Vol((-9, -14, 16), (9, 4, 42), .3)
    f.add(ell((0, -2.6, 29.5), (6.4, 7.0, 9.4)))
    f.add(limb([(0, -9.6, 31), (0, -10.8, 27.0)], [.7, 1.1]), 1.2)
    f.sub(mir(ell((2.7, -9.4, 31.4), (2.0, 2.0, 1.4))), .8)
    f.sub(ell((0, -9.8, 23.6), (1.5, 1.3, .7)), .5)
    o.append(f.mesh(f.D.astype(np.float32), M["ame_f"], 26000))
    a = np.linspace(-1.9, 1.9, 25)                                                 # diademe de cierges
    o.append(tu(np.stack([np.sin(a) * 11.5, 0 * a - np.cos(a) * 12.0 + 0, 40 - 2.5 * np.cos(a)], 1), 1.0, 8, "bronzec"))
    fl = []
    for i in range(7):
        b = -1.35 + .45 * i
        p_ = A3(math.sin(b) * 11.5, -math.cos(b) * 12.0, 40.5 - 2.5 * math.cos(b))
        h = 7.5 - 1.0 * abs(i - 3)
        o.append(tu([p_, p_ + (0, 0, h)], 1.15, 8, "cire"))
        o.append(tu([p_ + (0, 0, h), p_ + (.2, 0, h + 2.0), p_ + (.1, 0, h + 5.2)], [.7, 1.3, .1], 8, "spectre", 12))
        fl.append(p_ + (0, 0, h + 2.2))
    B_ = []
    for q in HO.cloche(11.0, 17.5, "bronze", "bronzec", 32, True, True, 2):
        B_.append(HO.oriente(q, (0, -25, -4), (0, 0, -1), .4))
    mains = [main_spectrale((s * 5.0, -27, -3), (-s * .55, .6), .52, 5 + s, "ame_f", .7, s) for s in (1, -1)]
    manches = [tu([(s * 9, 0, 14), (s * 18, -5, 6), (s * 22, -13, -7), (s * 12.5, -24, -7)], [5.0, 7.6, 7.8, 6.4], 14, "voile_i", 26) for s in (1, -1)]
    vue(57, 34, -5, 0, (0, 0, 3))
    lumiere_lune()
    im = photo(montre_seule(o + B_ + mains + manches))
    T = Toile()
    fond(T, *FOND_O, (0, .25), 1.4, .9, 4, "rayons")
    c = proj([(0, 0, 32)])[0]
    halo(T, c, .62, (.20, .72, 1.8), .85, 1.8)
    anneau(T, c, .62, .05, (.30, .70, 1.0), 1.0, .9, 3)
    sujet(T, im, (.8, 1.8, 3.0), (.8, 1.8, 3.0), 1.22, .85, 1.25)
    for q in proj(fl):
        halo(T, q, .07, (.9, 1.9, 3.0), .9, 1.5)
    for s in (1, -1):
        q = proj([(s * 2.7, -9.5, 31.4)])[0]
        halo(T, q, .055, (.9, 2.0, 3.0), 1.2, 1.5)
        halo(T, q, .022, (3, 3, 3), 1.2, 1.6)
    q = proj([(0, -26, -20)])[0]
    halo(T, q, .13, (1.6, 1.5, 1.2), .45, 1.5)
    ondes(T, q, 2, .26, .17, .5)
    fumee(T, sstep(-.55, -1.0, Y + .10 * np.sin(X * 4)) * .95, (.012, .022, .065), (.14, .38, .88), 9, 2.2, (0, 1), .85)
    etincelles(T, 42, (0, 0), 1.2, SPEC_, 5, 90, .5, .0055, .05, 2.1)
    fini(T, "p24_3")


SORTS = dict(zip("P0123", (p, a0, a1, a2, a3)))

if __name__ == "__main__":
    lancer(SORTS, 24, "sorts_p24")
