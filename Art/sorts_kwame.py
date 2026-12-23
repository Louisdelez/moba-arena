"""Les cinq icones de sorts de Kwame (256 x 256), dans la peinture de icones.py.

P Pas du danseur   0 Percee d'orage   1 Serment   2 Arrachement   3 Appel du serment
Lancer : pool.ps1 -Max 1 -Timeout 900 'sorts_kwame:P 0 1 2 3'   puis   'sorts_kwame:planche'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import h_kwame as K_
from sorts_lot40 import *
from sorts_lot40 import H, M, PI, S, X, Y

ORAGE = (.45, .55, 1.0)
FOU = [(0, (.004, .005, .030)), (.25, (.060, .080, .38)), (.55, (.42, .54, 1.30)), (.82, (1.25, 1.45, 2.3)), (1, (2.6, 2.7, 3.0))]
BRA = [(0, (.030, .008, .002)), (.25, (.42, .120, .018)), (.55, (1.40, .54, .10)), (.82, (2.2, 1.35, .50)), (1, (3.0, 2.6, 1.7))]
G_, D_ = (1.8, .75, .22), (.60, .78, 1.9)
LUM = dict(cle=(1, .95, .90), kc=2.6, g=(1, .50, .16), kg=9, d=(.42, .55, 1), kd=9, amb=(.080, .085, .125))


def mat_():
    scene(K_, ORAGE)
    roche("terre_n", (.150, .095, .070))


def javelot_(simple=False):
    """Le javelot, pointe vers +Z, centre sur sa pointe."""
    o = K_.javelot(simple)
    pose(o, (0, 0, -(92 if simple else 112)))
    return o


def p():
    """Pas du danseur : il bondit apres chaque lancer, sur un soleil d'orage."""
    mat_()
    o = K_.javelot()
    pose(o, (0, 0, -8))
    pose(o, (0, 0, 0), (0, 63, 0), .40)
    pose(o, (-3, -6, 25.5))
    vue(56, 32)
    lumiere(**LUM)
    im = photo(o)
    T = Toile()
    fond(T, (.006, .007, .022), (.026, .028, .070), (.95, .38, .09), (.10, .10), 1.4, .80, 5)
    r = np.hypot(X - .12, Y - .08)
    di = sstep(.67, .64, r)
    v = np.clip(.5 + bruit(X * 2.2, Y * 6.5, 4, 3) * 1.2, 0, 1)
    T.couvre(np.array((1.25, .46, .10)) * (.45 + .75 * v)[..., None] * (1.25 - .9 * np.clip(.12 - Y, 0, 1))[..., None], di * .93)
    anneau(T, (.12, .08), .655, .030, (1.0, .52, .16), 1.0, .9, 3, .4)
    # la trace du bond : trois echos, puis le corps
    J = dict(hanche=(0, 0), cou=(.115, .285), tete=(.175, .400), genou_a=(.250, .085), pied_a=(.330, -.155), orteil_a=(.405, -.175), genou_b=(-.185, -.130), pied_b=(-.435, -.080), orteil_b=(-.500, -.120),
             coude_a=(-.060, .345), main_a=(-.010, .490), coude_b=(.270, .215), main_b=(.405, .300))
    L = []
    for i, (dx, dy) in enumerate(((-.06, -.02), (-.10, .10), (-.36, -.14), (-.16, .26), (-.03, .38))):
        q = np.array((-.02 + dx, -.12 + dy))
        L.append(([q, q + (-.30, -.10), q + (-.66, -.34), q + (-1.05, -.80)], [.05, .070, .050, .004]))
    feu(T, L, FOU, 4, .05, 1.0, 2.2, .45, .5, .85)
    for k, dx, dy in ((.35, -.40, -.17), (.60, -.20, -.07)):
        m, _ = figure(J, (-.02 + dx, -.16 + dy), 1.34, 1.05)
        T.couvre(np.broadcast_to(np.array((.24, .32, .95), np.float32), (S, S, 3)), m * k * .8)
        T.ajoute(np.clip(m - decale(m, -3, 4), 0, 1) * k, (.8, 1.0, 2.0))
    m, P = figure(J, (.02, -.14), 1.34, 1.05)
    e = trait([P["cou"] + (.02, -.04), P["cou"] + (-.20, .02), P["cou"] + (-.42, -.10), P["cou"] + (-.66, -.06)], [.05, .070, .055, .004], 18)[0]
    peint(T, np.maximum(m, 0), (.030, .020, .032), (2.2, 1.2, .5), (.9, 1.2, 2.4), 1.2)
    T.couvre(rampe(np.clip(e, 0, 1) ** .6 * .75, BRA), sstep(0, .18, e) * .95)         # l'echarpe orange
    sujet(T, im, G_, D_, 1.7, .5, 1.3)
    x, y = proj([(-3, -6, 25.5)])[0]
    for s_ in ((P["pied_b"], P["pied_b"] + (-.22, -.30)), (P["pied_a"], P["pied_a"] + (-.05, -.42))):
        foudre(T, s_[0], s_[1], ORAGE, .008, int(s_[0][0] * 90 + 60), 3, .18, .9)
    etincelles(T, 40, (-.4, -.5), 1.1, FOU, 6, 215, .5, .0060, .08, 2.3)
    fini(T, "p48_P")


def a0():
    """Percee d'orage : le javelot creve un bouclier et continue, la foudre enroulee autour."""
    mat_()
    o = javelot_()
    u3 = unit(A3(.74, -.34, .60))
    pose(o, (0, 0, 0), (0, 0, 20))
    pose(o, (0, 0, 0), (27, 51, 0), 1.75)
    pose(o, (35, -16, 31))
    b = []
    g = np.random.default_rng(5)
    for i in range(16):                                                           # le bouclier de fer rouge, creve
        a = i * TAU_ / 16
        for r0, r1 in ((9, 24), (24.5, 40)):
            if g.random() < .12:
                continue
            P = [(math.cos(a + d) * r, math.sin(a + d) * r) for d, r in ((-.18, r0 * g.uniform(.8, 1.3)), (.18, r0 * g.uniform(.8, 1.3)), (.185, r1), (-.185, r1))]
            q = relief(P, 1.6, "terre_n" if r0 < 20 else "fer_n", .9, .8, faces=500, base_=.8)
            k = 1.0 if r0 < 20 else .35
            pose([q], (0, 0, 0), (0, 0, 0))
            c = getV(q).mean(0)
            setV(q, (getV(q) - c) @ rot(g.normal() * 14 * k, 0, g.normal() * 14 * k).T + c + A3(0, -g.uniform(2, 13) * k, 0) + c * .10 * k)
            b.append(q)
    a = np.linspace(0, TAU_, 60)
    b.append(tu(np.stack([np.cos(a) * 41, 0 * a, np.sin(a) * 41], 1), np.full(60, 2.2), 10, "fer_b"))
    pose(b, (0, 0, 0), (6, 0, 48))
    pose(b, (-13, 12, -11))
    vue(56, 34)
    lumiere(**LUM)
    point((4, -14, 4), ORAGE, 80, 6)
    im, ib = photo(o), photo(b)
    T = Toile()
    f = proj([A3(35, -16, 31)])[0]
    c = proj([A3(-13, 8, -11)])[0]
    u = (f - c) / np.linalg.norm(f - c)
    fond(T, (.004, .006, .020), (.020, .026, .066), (.26, .32, .80), tuple(c), 1.4, .85, 5, (math.degrees(math.atan2(u[1], u[0])),))
    rayons(T, c, (.9, 1.1, 2.2), .8, 4, 7, 1.3)
    halo(T, c, .46, (.7, .9, 1.9), .8, 1.7)
    sujet(T, ib, G_, D_, 1.45, 1.0, 1.4)
    n_ = np.array((-u[1], u[0]))
    L = []
    for i in (-3, -2, 2, 3):
        q = f - u * .42 + n_ * i * .075
        l = g.uniform(1.0, 1.7)
        L.append(([q, q - u * l * .4 + n_ * i * .025, q - u * l * .8 + n_ * i * .05, q - u * l], [.006, .034, .024, .003]))
    feu(T, L, FOU, 5, .035, .9, 2.4, .35, .30, .70)
    sujet(T, im, G_, D_, 1.45, 1.3, 1.45)
    for i, (d1, a_) in enumerate(((-.80, .30), (-1.0, -.30))):
        foudre(T, f - u * .05 + n_ * a_ * .2, f + u * d1 + n_ * a_ * 1.5, ORAGE, .0085, 20 + i, 3, .16, .85)
    halo(T, f, .10, (2.0, 2.3, 3), 1.1, 1.5)
    etincelles(T, 30, tuple(c), 1.0, BRA, 7, 30, .9, .0065, .08, 2.4)
    etincelles(T, 26, tuple(f), .8, FOU, 8, None, .5, .0060, .08, 2.4)
    fini(T, "p48_0")


def corde(P, r, mats_, tors=9.0, n=150):
    """Corde a trois brins le long d'une courbe."""
    Q = spline(np.asarray(P, float), n)
    t = unit(np.gradient(Q, axis=0))
    a = unit(np.cross(t, (.15, 1, .2)))
    b = np.cross(t, a)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))])
    o = []
    for i, m_ in enumerate(mats_):
        q = s / r / tors * TAU_ + i * TAU_ / len(mats_)
        o.append(tu(Q + (a * np.cos(q)[:, None] + b * np.sin(q)[:, None]) * r * .52, np.full(n, r * .60), 9, m_))
    return o


def a1():
    """Serment : deux cordes, l'une indigo, l'autre orange, nouees d'un noeud qui luit."""
    mat_()
    mk("cor_i", (.055, .080, .420), .78, lo=.45, hi=1.9, edge=1.5, scale=.07, ao=8, bump=.4, bump_scale=.6, cavity=.95)
    mk("cor_o", (.720, .250, .040), .78, lo=.45, hi=1.9, edge=1.5, scale=.07, ao=8, bump=.4, bump_scale=.6, cavity=.95)
    mk("cor_b", (.620, .600, .620), .78, lo=.5, hi=1.7, edge=1.3, scale=.07, ao=8, bump=.4, bump_scale=.6, cavity=.95)
    # noeud plat : deux boucles prises l'une dans l'autre
    A = [(-92, 0, 30), (-58, 2, 20), (-30, 3, 13), (-8, -9, 15), (16, -9, 17), (27, 0, 4), (16, 9, -11), (-8, 9, -13), (-30, 2, -13), (-58, -2, -24), (-90, 0, -44)]
    B = [(92, 0, 40), (58, -2, 24), (30, -3, 13), (8, 9, 15), (-16, 9, 17), (-27, 0, 4), (-16, -9, -11), (8, -9, -13), (30, -2, -13), (58, 2, -20), (92, 0, -32)]
    o = corde(A, 9.2, ("cor_i", "cor_i", "cor_b")) + corde(B, 9.2, ("cor_o", "cor_o", "cor_b"))
    pose(o, (0, 0, 0), (0, -14, 0), 1.06)
    vue(52, 32)
    lumiere(**{**LUM, "kc": 3.0})
    point((0, -24, 2), (1, .85, .80), 22, 5)
    im = photo(o)
    T = Toile()
    fond(T, (.007, .006, .016), (.030, .024, .048), (.30, .22, .34), (0, 0), 1.3, .85, 8)
    halo(T, (-.65, .05), .65, (.35, .50, 1.6), .9, 1.8)
    halo(T, (.65, .05), .65, (1.6, .55, .12), .9, 1.8)
    rayons(T, (0, 0), (1.8, 1.5, 1.8), 1.3, 5, 6, 1.0)
    sujet(T, im, (.70, .95, 2.0), (1.9, .85, .30), 1.55, 1.1, 1.45)
    for s, pal, sd in ((-1, FOU, 3), (1, BRA, 9)):                                  # la lumiere court le long des brins
        for y0 in (.28, -.30):
            foudre(T, np.array((s * .98, y0 - s * .22)), np.array((s * .20, y0 * .35)), pal[2][1], .0070, sd + int(y0 * 10) + 10, 2, .13, .75)
    halo(T, (0, .02), .24, (2.0, 1.6, 1.9), .45, 1.6)
    halo(T, (0, .02), .085, (3, 2.8, 2.9), 1.2, 1.5)
    etincelles(T, 26, (-.2, 0), 1.0, FOU, 6, 180, .7, .0060, .07, 2.3)
    etincelles(T, 26, (.2, 0), 1.0, BRA, 7, 0, .7, .0060, .07, 2.3)
    fini(T, "p48_1")


def a2():
    """Arrachement : les javelots plantes sont arraches tous ensemble, la pierre eclate."""
    mat_()
    s = sol(18, "terre_n", R=(15, 33, 54, 80, 112), N=(6, 10, 14, 18, 24), h=14, leve=26, creux=8)
    o, F_ = [], []
    for i, (a, d, h, k) in enumerate(((-38, 24, 20, 1.0), (-14, 12, 33, 1.08), (13, 14, 27, 1.05), (37, 25, 24, 1.0), (-62, 32, 12, .92), (61, 32, 14, .92))):
        q = javelot_(True)                                                         # la pointe en bas, tire vers le haut
        pose(q, (0, 0, 0), (0, 0, 40 * i))
        pose(q, (0, 0, 0), (12 + 5 * (i % 2), 180 + a * .72, 0), k * 1.25)
        c = A3(math.sin(math.radians(a)) * d, -6 + 5 * (i % 2), h - 16)
        pose(q, tuple(c))
        o += q
        F_.append(c)
    o += cailloux(26, (0, -6, 14), 58, 4.6, 7, "terre_n", ouv=180, d0=90, r0=.35)
    vue(58, 42, 15, 0, (0, 0, 24))
    lumiere(**{**LUM, "kc": 2.2})
    point((0, -4, 6), ORAGE, 420, 8)
    im = photo(s + o)
    T = Toile()
    c = proj([(0, -4, 0)])[0]
    fond(T, (.005, .006, .018), (.024, .026, .060), (.24, .28, .66), tuple(c), 1.4, .9, 6, "rayons")
    rayons(T, c, (.9, 1.1, 2.3), 1.8, 4, 7, 1.7)
    halo(T, c, .70, (.7, .9, 2.0), 1.0, 1.7)
    L = []
    for q in F_:                                                                  # chaque pointe tire un fil de foudre hors du sol
        f = proj([q])[0]
        L.append(([c + (f - c) * .15, c + (f - c) * .6, f], [.085, .055, .020]))
    feu(T, L, FOU, 5, .05, 1.0, 2.6, .2, .6, .9)
    sujet(T, im, G_, D_, 1.45, .7, 1.4)
    for i, q in enumerate(F_):
        f = proj([q])[0]
        foudre(T, c + (f - c) * .1, f, ORAGE, .0085, 30 + i, 2, .15, .9)
        halo(T, f, .060, (2.4, 2.6, 3), 1.0, 1.5)
    halo(T, c, .20, (2.6, 2.7, 3), 1.1, 1.5, .6)
    etincelles(T, 60, tuple(c), 1.4, FOU, 5, 90, .6, .0062, .09, 2.4)
    etincelles(T, 22, tuple(c), 1.0, BRA, 6, 90, .9, .0062, .06, 2.4)
    fini(T, "p48_2")


def a3():
    """Appel du serment : l'allie rappele devient un boulet d'orage, lance droit devant."""
    mat_()
    s = [terrain(lambda x, y: -44 + 2.0 * np.sin(x * .06 + y * .04) + 1.1 * np.sin(x * .21 + 2), -150, 150, -60, 260, 120, 140, "terre_n")]
    s += cailloux(20, (44, 0, -34), 40, 5.0, 6, "terre_n", ouv=170, d0=80, r0=.35)
    vue(58, 38, 8, 0, (0, 0, 0))
    lumiere(**LUM)
    point((44, -10, -30), ORAGE, 300, 8)
    im = photo(s)
    T = Toile()
    c = np.array((.24, -.06))
    u = unit(A3(.80, -.60, 0))[:2]
    n_ = np.array((-u[1], u[0]))
    fond(T, (.005, .006, .020), (.024, .028, .068), (.80, .34, .10), (-.70, .62), 1.3, .75, 5, (-37,))
    sujet(T, im, G_, D_, 1.3, .3, 1.35)
    g = np.random.default_rng(4)
    L = []
    for i in range(15):                                                           # la queue du boulet
        a = (i - 7) / 7
        q = c + n_ * a * .33 - u * .05
        l = g.uniform(1.0, 1.7) * (1.1 - .4 * abs(a))
        L.append(([q, q - u * l * .35 - n_ * a * .03, q - u * l * .7 - n_ * a * .12, q - u * l - n_ * a * .20], [.085, .090, .050, .004]))
    feu(T, L, FOU, 5, .08, 1.0, 2.2, .50, .7, .95)
    L = [([c + n_ * a - u * .1, c + n_ * a * .7 - u * .6, c + n_ * a * .5 - u * 1.3], [.020, .036, .004]) for a in (-.30, -.12, .10, .28)]
    feu(T, L, BRA, 7, .05, 1.0, 2.4, .3, .4, .9)
    halo(T, c, .50, (.9, 1.15, 2.3), 1.0, 1.8)
    r = np.hypot(((X - c[0]) * u[0] + (Y - c[1]) * u[1] + .22) / 1.75, (X - c[0]) * n_[0] + (Y - c[1]) * n_[1])
    v = np.clip(.5 + bruit(X * 4, Y * 4, 4, 7) * 1.3, 0, 1)
    T.couvre(rampe(np.clip(.45 + .55 * v - .2 * (r / .40), 0, 1), FOU) * .75, sstep(.43, .36, r) * .85)
    # l'allie, ramasse sur lui-meme, l'epaule en avant
    J = dict(hanche=(-.15, .0), cou=(.15, .03), tete=(.250, .055), genou_a=(-.30, -.16), pied_a=(-.50, -.04), orteil_a=(-.565, -.075), genou_b=(-.40, .055), pied_b=(-.65, .045), orteil_b=(-.725, .015),
             coude_a=(.285, -.055), main_a=(.450, -.010), coude_b=(-.01, -.150), main_b=(-.030, -.300))
    J = {q: tuple(u * v[0] + n_ * v[1]) for q, v in J.items()}
    m, P = figure(J, tuple(c - u * .10), 1.34, 1.12)
    e = trait([P["cou"], P["cou"] - u * .28 + n_ * .12, P["cou"] - u * .60 + n_ * .10, P["cou"] - u * .95 + n_ * .20], [.045, .070, .060, .004], 18)[0]    # son manteau claque
    m = np.maximum(m, sstep(0, .2, e))
    peint(T, m, (.020, .020, .050), (2.4, 1.4, .7), (1.2, 1.5, 2.8), 1.3)
    t = np.linspace(-2.3, 1.1, 14)                                                 # proue d'air comprime
    q, _, _ = trait([c + (u * math.cos(a) + n_ * math.sin(a)) * .47 for a in np.linspace(-1.35, 1.35, 9)], [.004, .022, .040, .022, .004], 26)
    T.ajoute(np.clip(q, 0, 1) ** .7 * 1.4, (1.3, 1.6, 2.6))
    for i, a in enumerate((-1.2, -.4, .5, 1.3)):
        d = u * math.cos(a) + n_ * math.sin(a)
        foudre(T, c + d * .42, c + d * g.uniform(.75, 1.05), ORAGE, .0085, 40 + i, 3, .18, .85)
    halo(T, c + u * .42, .16, (2.4, 2.6, 3), 1.0, 1.5)
    etincelles(T, 40, tuple(c), 1.4, FOU, 5, 143, .4, .0062, .10, 2.4)
    etincelles(T, 26, (.75, -.75), .8, BRA, 6, 70, .7, .0065, .06, 2.4)
    fini(T, "p48_3")


SORTS = dict(zip("P0123", (p, a0, a1, a2, a3)))

if __name__ == "__main__":
    lance(SORTS, 48)
