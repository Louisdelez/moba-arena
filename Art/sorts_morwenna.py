"""Les cinq icones de sorts de Morwenna (256 x 256), dans la peinture de icones.py.

P Heritage   0 Griffes   1 Oeil de corneille   2 Serres   3 Reine noire
Lancer : pool.ps1 -Max 2 -Timeout 900 'sorts_morwenna:P 0 1 2 3'   puis   'sorts_morwenna:planche'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import h_morwenna as C_
from sorts_lot30 import *
from sorts_lot30 import TAU_, H, M, PI, S, X, Y

VERT = (.10, .95, .34)
R_ = [(0, (.001, .016, .006)), (.25, (.004, .16, .050)), (.55, (.05, .90, .26)), (.82, (.65, 1.9, .85)), (1, (1.9, 2.8, 2.0))]
NUIT, SAPIN = C_.NUIT, C_.SAPIN


def matieres_():
    socle(VERT)
    C_.matieres_()
    mk("bec", (.075, .078, .092), .20, .3, lo=.5, hi=2.4, edge=2.2, scale=.05, ao=6, bump=.03, cavity=.9)
    mk("ecaille_p", (.085, .090, .100), .34, .1, lo=.45, hi=2.2, edge=2.0, scale=.10, ao=6, bump=.10, cavity=.95)


def fond_(T, c=(0, 0), k=1.0, seed=3, genre="spirale"):
    fond(T, (.004, .010, .010), (.008, .024, .026), (.012, .085, .050), c, k, .85, seed, genre)


def lum(k=2.6):
    lumiere((1, .97, .90), k * .82, (.20, 1, .45), 7, (.55, .72, 1), 6, (.045, .070, .075))


def pl(c, d, L, w, seed=0, courbe=.06, haut=(0, -1, 0), clair=1.0, n=14, accroc=1, lueur=0.0):
    return C_._plume(c, d, haut, L, w, courbe, NUIT * .8 * clair, (SAPIN * 1.1 if seed % 4 else C_.REFLET * .8) * clair, n, accroc, seed, .18, lueur=lueur)


def en_vol(ouv=1.0, seed=2):
    """Corneille vue de face, qui fond la tete en bas, ailes relevees."""
    g = np.random.default_rng(seed)
    o = [tu([(0, 2, 26), (0, 0, 14), (0, -2, -6), (0, -3, -22)], [2.5, 7.5, 9.5, 6.0], 14, "plumage"), H.blob((0, -5, -27), (6.6, 6.8, 7.6), "plumage", sub=4),
         tu([(0, -8, -31), (0, -11, -39), (0, -10, -48)], [3.7, 2.9, .1], 8, "bec", None, False)]
    for s in (1, -1):
        o += [H.blob((s * 4.2, -9.6, -29.5), (1.9, 1.6, 2.1), "lueur", sub=3)]
        e0, e1, e2 = A3(s * 6, 0, -8), A3(s * 24, -4, -20 + 4 * ouv), A3(s * 42, -3, -14 + 10 * ouv)
        o.append(tu([e0, e1, e2], [5.0, 3.6, 1.6], 10, "plumage"))
        for i in range(17):
            t = i / 16
            p = e2 + (e1 - e2) * min(1, t * 1.7) if t < .59 else e1 + (e0 - e1) * (t - .59) / .41
            d = unit(A3(s * (1.0 - .95 * t), .12, .30 + .9 * t))
            o.append(pl(p + (0, 1.5, 0), d, (50 - 22 * t) * g.uniform(.94, 1.05), 4.6, i, -.05 * s, n=10))
        for i in range(12):
            t = i / 11
            p = e2 + (e1 - e2) * min(1, t * 1.7) if t < .59 else e1 + (e0 - e1) * (t - .59) / .41
            d = unit(A3(s * (.9 - .9 * t), -.05, .35 + .8 * t))
            o.append(pl(p + (0, -3, 0), d, 21 - 7 * t, 4.0, 30 + i, 0, clair=1.5, n=8))
    for i in range(7):
        a = (i - 3) * .13
        o.append(pl((a * 6, 2, 22), (a, .1, 1), 32 - 1.5 * abs(i - 3), 3.8, 60 + i, 0, n=9))
    for r, z in enumerate((-22, -14, -5, 4)):
        for i in range(7):
            a = (i - 3) * .42
            o.append(pl((math.sin(a) * (6.5 + r), -4 - math.cos(a) * 5, z), (math.sin(a) * .3, .10, 1), 12, 3.4, 70 + i + 8 * r, .0, clair=1.5, n=6, accroc=0))
    return o


def plumage_():
    mk("plumage", (.032, .046, .050), .42, .1, lo=.45, hi=2.0, edge=1.8, scale=.08, ao=6, bump=.08, cavity=.9)


def ame(T, c, r, a=90, k=1.0, seed=0, visage=True, hk=1.0):
    """Une ame : tete de flamme, deux trous pour les yeux, une bouche qui crie, une queue."""
    c = np.asarray(c, float)
    u, n = rot2(a), rot2(a + 90)
    halo(T, c, r * 2.2, (.12, 1.1, .36), .8 * k * hk, 1.8)
    L = [([c - u * r * .7 + n * r * q * .5, c + u * r * .4 + n * r * q, c + u * r * 1.5 + n * r * (q * .8 + .25 * math.sin(seed + q * 3)), c + u * r * 2.8 + n * r * .5 * math.sin(seed + q)], [r * .42, r * .55, r * .30, .003]) for q in (-.45, 0, .45)]
    feu(T, L, R_, 4 + seed, .05, .8, 2.0, .35, .5, 1.0 * k)
    if visage:
        x, y = (X - c[0]) * u[1] - (Y - c[1]) * u[0], (X - c[0]) * u[0] + (Y - c[1]) * u[1]
        m = np.maximum(np.maximum(sstep(1.15, .85, np.hypot((x - r * .34) / (r * .20), (y - r * .18) / (r * .27))), sstep(1.15, .85, np.hypot((x + r * .34) / (r * .20), (y - r * .18) / (r * .27)))), sstep(1.15, .85, np.hypot(x / (r * .18), (y + r * .42) / (r * .30))))
        T.couvre(np.broadcast_to(np.float32((.004, .045, .020)), (S, S, 3)), m * .95 * min(1, k))


def p():
    """Heritage : un medaillon d'argent ou crie une ame ; d'autres y descendent."""
    matieres_()
    gemme("coeur_v", (.001, .018, .008), (.004, .12, .035), (.06, .45, .14), .35)
    c = A3(0, 0, -9)
    ov = lambda r, y, n=61: np.stack([np.cos(np.linspace(0, TAU_, n)) * r * .82, np.full(n, y), np.sin(np.linspace(0, TAU_, n)) * r], 1) + c
    o = [H.blob(tuple(c + A3(0, 5, 0)), (26, 9, 32), "coeur_v", sub=5), tu(ov(33.5, 0), 3.6, 10, "argent_n"), tu(ov(38.5, 2), 1.6, 8, "argent_n")]
    for i in range(20):                                                                 # perles du cadre
        a = TAU_ * i / 20
        o.append(H.blob(tuple(c + A3(math.cos(a) * 36.4 * .82, -1.5, math.sin(a) * 36.4)), (1.9, 1.9, 1.9), "argent_n", sub=3))
    for i, a in enumerate((-2.62, -2.10, -1.57, -1.04, -.52)):                               # griffes d'os qui le tiennent
        d = A3(math.cos(a) * .86, 0, math.sin(a))
        o.append(tu([c + d * 43, c + d * 45 + (0, -6, 0), c + d * 36 + (0, -10, 0), c + d * 24 + (0, -8.5, 0)], [3.4, 3.8, 2.9, .1], 9, "os_a", 20))
    for i in range(11):                                                                 # plumes en couronne
        a = .18 + (PI - .36) * i / 10
        d = A3(math.cos(a), 0, math.sin(a))
        o.append(pl(c + d * (30, 1, 37) + (0, 6, 0), d + (0, .1, .1), 31 + 4 * math.sin(i * 2.1), 6.4, i, .05, n=10))
    o += [tu(ov(6, 0, 25) * .8 + A3(0, 0, 37), 1.8, 8, "argent_n")]
    pose(o, (0, 0, 0), (0, 0, 0), .86)
    vue(56, 32)
    lum(2.7)
    im = photo(o)
    T = Toile()
    fond_(T, (0, 0), 1.4, 4)
    halo(T, (0, .0), .75, (.012, .22, .07), .7, 1.9)
    sujet(T, im, (.7, 2.4, 1.1), (.8, 1.6, 1.9), 1.05, .95, 1.4)
    ame(T, (0, -.36), .225, 91, 1.10, 1, True, .35)
    halo(T, (0, -.22), .34, (.05, .75, .22), .30, 1.8)
    for q, r, a, sd in (((-.76, .66), .13, 128, 2), ((.74, .72), .15, 54, 5), ((-.86, -.40), .09, 170, 7)):
        ame(T, q, r, a, .80, sd, True, .30)
    etincelles(T, 40, (0, -.1), 1.1, R_, 5, 95, .9, .0065, .07, 2.4, .3)
    fini(T, "p31_P")


def a0():
    """Griffes : une nuee de corneilles fond en cone, trois entailles vertes derriere elle."""
    matieres_()
    plumage_()
    o = en_vol(1.0, 2)
    pose(o, (0, 0, 0), (16, 0, 0), 1.0)
    pose(o, (0, 0, 0), (0, -38, 0), .86)
    pose(o, (-6, 0, -6))
    vue(56, 32)
    lum(3.0)
    im = photo(o)
    T = Toile()
    u = rot2(-128)
    fond_(T, (-.2, -.2), 1.3, 6)
    halo(T, (0, .0), .85, (.03, .38, .13), .65, 1.9)
    n = np.array((-u[1], u[0]))
    for i, q in enumerate((-.46, .0, .46)):                                             # entailles : le cone
        k, _, _ = trait([-u * 1.25 + n * q * .25, -u * .1 + n * q * 1.0, u * 1.25 + n * q * 1.9], [.004, .050, .012], 24)
        T.ajoute(np.clip(k, 0, 1) ** .7 * .95, (.35, 1.9, .70))
        T.ajoute(np.clip(I.flou(np.clip(k, 0, 1), 12), 0, 1) * .6, (.05, .8, .24))
    sujet(T, im, (.7, 2.4, 1.1), (.8, 1.7, 2.0), 1.05, 1.0, 1.5)
    etincelles(T, 46, (-.3, -.35), 1.2, R_, 6, -128, .5, .006, .11, 2.4, .1)
    fini(T, "p31_0")


def a1():
    """Oeil de corneille : l'iris vert, la fente, et la couronne de plumes qui se ferme dessus."""
    matieres_()
    g = np.random.default_rng(4)
    gemme("iris_v", (.002, .060, .020), (.02, .70, .16), (.45, 1.4, .45), 1.1)
    o = [H.blob((0, 6, 0), (27, 15, 27), "iris_v", sub=5)]
    q = H.blob((0, -7.4, 0), (6.8, 6.0, 20.5), "sombre", sub=4)
    o.append(q)
    for i in range(30):                                                                 # stries
        a = TAU_ * i / 30 + g.uniform(-.05, .05)
        r = np.linspace(11, 25, 6)
        o.append(tu(np.stack([np.cos(a) * r * .95, 6.4 - 15.2 * np.sqrt(np.clip(1 - (r / 27) ** 2, 0, 1)), np.sin(a) * r], 1), [.25, .75, .8, .7, .5, .2], 5, "eclat" if i % 5 == 0 else "vert_b"))
    o.append(tu(cercle((0, 0, 0), 27.2, 49), 3.0, 10, "bec", 60))
    for r_, (nb, R, L, w) in enumerate(((21, 27, 48, 7.4), (18, 26, 32, 6.4), (16, 25.5, 19, 5.4))):
        for i in range(nb):
            a = TAU_ * (i + .5 * (r_ % 2)) / nb + g.uniform(-.04, .04)
            d = A3(math.cos(a), 0, math.sin(a))
            t = unit(d + A3(-d[2], 0, d[0]) * .42)
            o.append(pl(d * R + (0, 4 - 5 * r_, 0), t + A3(0, .10, 0), L * g.uniform(.92, 1.08), w, i + 25 * r_, .05, clair=1.0 + .45 * r_, n=11))
    pose(o, (0, 0, 0), (0, 0, 0), .88)
    vue(56, 32)
    lum(2.8)
    im = photo(o)
    T = Toile()
    fond_(T, (0, 0), 1.3, 8, "rayons")
    halo(T, (0, 0), .85, (.03, .40, .14), .6, 1.9)
    sujet(T, im, (.7, 2.3, 1.1), (.8, 1.7, 1.9), 1.0, 1.0, 1.5)
    halo(T, (0, 0), .45, (.08, 1.1, .32), .35, 1.8)
    halo(T, (-.15, .19), .06, (3, 3, 3), 1.3, 1.7)
    for q, l in ((0, .95), (180, .95), (90, .95), (270, .95)):                              # il vise : quatre traits
        d = rot2(q)
        k, _, _ = trait([d * .68, d * l], [.022, .012], 3)
        T.ajoute(np.clip(k, 0, 1) * 1.3, (.7, 2.4, 1.0))
    etincelles(T, 30, (0, 0), 1.1, R_, 5, None, .5, .0055, .05, 2.2, .5)
    fini(T, "p31_1")


def a2():
    """Serres : une patte aux ongles d'os se referme sur sa proie, lancee en plein vol."""
    matieres_()
    o = [tu([(0, 6, 58), (0, 2, 38), (0, 0, 21)], [6.5, 6.0, 8.0], 12, "ecaille_p"), H.blob((0, 0, 17), (10, 9.5, 9), "ecaille_p", sub=4)]
    for i in range(6):                                                                  # ecailles du tarse
        z = 53 - i * 5.6
        o.append(tu([(0, 5.2 - (58 - z) * .09, z + 2.6), (0, 5.2 - (58 - z) * .09, z - 2.6)], [7.0, 8.0], 12, "ecaille_p", None, False))
    for K, w in (([(4, -4, 14), (21, -12, 15), (32, -15, 0), (28, -14, -14)], 5.6), ([(0, -6, 13), (1, -24, 12), (0, -30, -5), (0, -26, -19)], 5.8), ([(-4, -4, 14), (-21, -12, 15), (-32, -15, 0), (-28, -14, -14)], 5.6), ([(0, 6, 13), (2, 20, 8), (3, 24, -8), (3, 18, -18)], 5.0)):
        q = np.array(spline(K, 30))
        t = np.linspace(0, 1, 30)
        o.append(tu(q, w * np.interp(t, [0, .4, 1], [1.15, .95, .72]) * (1 + .13 * np.cos(t * 26)), 12, "ecaille_p"))
        e, d = q[-1], unit(q[-1] - q[-3])
        m = unit(A3(0, 0, -30) - e)
        o.append(tu([e - d * 2, e + d * 5, e + d * 12 + m * 5, e + d * 15 + m * 16], [w * .72, w * .74, w * .46, .1], 10, "os_a", 20))
    for i in range(11):                                                                 # culotte de plumes
        a = TAU_ * i / 11
        d = A3(math.cos(a), math.sin(a), 0)
        o.append(pl(A3(0, 6, 62) + d * 6, d * .35 + A3(0, 0, -1), 25 + 5 * math.sin(i * 2), 5.5, i, .10, tuple(d), 1.5, 9))
    pose(o, (0, 0, -2), (0, 0, 0), .92)
    pose(o, (0, 0, 0), (0, 34, 0), 1.0)
    vue(56, 32, 8, 12)
    lum(2.9)
    im = photo(o)
    T = Toile()
    u = rot2(56)
    fond(T, (.004, .010, .010), (.012, .036, .036), (.014, .10, .055), tuple(-u * .4), 1.3, .85, 5, (56,))
    c = proj([np.array((0, -6, -26.)) @ rot(0, 34, 0).T])[0]
    halo(T, c, .70, (.04, .50, .16), .7, 1.9)
    g = np.random.default_rng(3)
    n = np.array((-u[1], u[0]))
    L = []
    for i in range(11):
        q = c + n * g.uniform(-.62, .62) + u * g.uniform(-.2, .3)
        L.append(([q, q + u * .5, q + u * 1.1, q + u * 1.8], [.010, .045, .040, .01]))
    feu(T, L, R_, 5, .05, .62, 2.0, .45, .3, .45)
    ame(T, c, .17, 56, 1.0, 3, False)
    sujet(T, im, (.7, 2.5, 1.1), (.8, 1.7, 1.9), 1.0, 1.0, 1.5)
    halo(T, c, .24, (.2, 1.5, .5), .4, 1.7)
    for i in range(3):
        arc(T, tuple(c), .46 + .13 * i, 236 - 50, 236 + 50, .06, R_, 1.0, 0, 3 + i, .9 - .22 * i, 1.0, .6)
    etincelles(T, 40, tuple(c), 1.1, R_, 6, 56, .6, .0065, .10, 2.4, .1)
    fini(T, "p31_2")


def a3():
    """Reine noire : sa silhouette couronnee ouvre deux ailes de corneille devant une lune verte."""
    matieres_()
    g = np.random.default_rng(6)
    plumage_()
    o = [tu([(0, 0, 33), (0, 0, 24), (0, 0, 16)], [3.6, 3.4, 4.6], 14, "plumage"), H.blob((0, 5, 42), (8.5, 8.0, 9.0), "plumage", sub=4)] + C_.crane_oiseau(A3(0, 0, 41), (0, -1, -.95), (0, -.55, 1), 1.75, ouv=.05, faces=6000, fin=.26)
    o.append(tu([(0, 0, 17), (0, 0, 8), (0, 0, -10), (0, 2, -30), (0, 4, -62)], [8, 14, 9.5, 17, 30], 20, "plumage", 20))
    for i in range(9):                                                                  # couronne d'epines
        a = -1.2 + 2.4 * i / 8
        l = 25 - 9.0 * abs(a) + (3 if i % 2 == 0 else -4)
        o.append(tu([(math.sin(a) * 6.8, -math.cos(a) * 6.5, 45), (math.sin(a) * 9.4, -math.cos(a) * 7.5, 45 + l * .5), (math.sin(a) * 10.4, -math.cos(a) * 6, 45 + l)], [2.0, 1.6, .1], 7, "os_a"))
    for r_ in range(6):                                                                 # robe de plumes
        for i in range(9):
            a = (i - 4 + .5 * (r_ % 2)) * .36
            R, z = 11 + 3.6 * r_, 6 - 9.5 * r_
            o.append(pl((math.sin(a) * R, -math.cos(a) * R * .95, z), (math.sin(a) * .35, -.12, -1), 17 + r_, 4.6 + .5 * r_, i + 9 * r_, .06, clair=1.3, n=8))
    o += [H.blob((0, -13.6, 9), (2.6, 1.8, 3.4), "lueur", sub=3)]
    for i in range(13):                                                                 # collerette
        a = -1.9 + 3.8 * i / 12
        o.append(pl((math.sin(a) * 6, 4, 16), (math.sin(a), .1, .95 * math.cos(a) * .9 + .12), 21, 4.0, i, .05, clair=1.6, n=8))
    for s in (1, -1):
        e0, e1, e2 = A3(s * 9, 6, 10), A3(s * 30, 5, 30), A3(s * 46, 4, 26)
        o.append(tu([e0, e1, e2], [5.5, 4.0, 1.8], 10, "plumage"))
        for r_, (nb, L0, L1, w, y) in enumerate(((17, 62, 48, 5.6, 4), (14, 34, 28, 5.2, 0), (12, 17, 15, 4.6, -3))):
            for i in range(nb):
                t = i / (nb - 1)
                p_ = e2 + (e1 - e2) * min(1, t * 1.8) if t < .55 else e1 + (e0 - e1) * (t - .55) / .45
                a = math.radians(38 - 128 * t)
                o.append(pl(p_ + (0, y, 0), (s * math.cos(a), .05, math.sin(a)), (L0 + (L1 - L0) * t) * g.uniform(.94, 1.05), w, i + 20 * r_, .03, clair=.9 + .5 * r_, n=11))
    pose(o, (0, 0, -3), (0, 0, 0), .84)
    vue(56, 32, -4, 0)
    lumiere((1, .96, .88), 1.5, (.20, 1, .42), 8, (.30, 1, .55), 8, (.035, .055, .060))
    im = photo(o)
    T = Toile()
    fond_(T, (0, .1), 1.4, 9, "rayons")
    rayons(T, (0, .18), (.10, 1.0, .32), .6, 5, 6, 1.3)
    r = np.hypot(X, Y - .20)                                                             # lune
    T.ajoute(sstep(.66, .60, r) * (.55 + .30 * sstep(.2, .66, r)), (.35, 1.75, .70))
    halo(T, (0, .20), .8, (.04, .60, .20), .6, 1.8)
    sujet(T, im, (.7, 2.6, 1.1), (.7, 2.6, 1.1), .95, 1.0, 1.5)
    for s in (1, -1):
        c = proj([A3(s * 6.4, -6, 39.5) * .84])[0]
        halo(T, c, .045, (.8, 3.0, 1.2), .8, 1.6)
    for q, r, an, sd in (((-.80, -.52), .11, 130, 2), ((.82, -.44), .12, 50, 5), ((.60, -.86), .08, 60, 8), ((-.58, -.90), .09, 120, 4)):      # les ames voisines montent vers elle
        ame(T, q, r, an, .8, sd)
    etincelles(T, 50, (0, .1), 1.2, R_, 7, None, .5, .0065, .06, 2.4, .4)
    fini(T, "p31_3")


SORTS = dict(zip("P0123", (p, a0, a1, a2, a3)))

if __name__ == "__main__":
    lance(SORTS, 31)
