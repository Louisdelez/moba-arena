"""Les cinq icones de sorts de Kahiko (256 x 256).

P Croute   0 Galet roulant   1 Grondement   2 Coup sourd   3 Eruption
Lancer : pool.ps1 -Max 2 -Timeout 900 'sorts_kahiko:P 0 1 2 3'   puis   'sorts_kahiko:planche'
"""
import math
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np
from icones import *
from icones import H, M, PI, S, X, Y
import icones as I
from sorts_theodule import TAU_, eclat_, figure, lance, morceaux, ombre_chinoise, recadre

ROUGE = (1.0, .34, .05)
MAGMA = [(0, (.030, .003, .001)), (.25, (.30, .022, .004)), (.55, (1.15, .16, .012)), (.82, (2.2, .75, .080)), (1, (3.0, 2.0, .75))]


def fond_ile(T, c=(0, 0), k=1.0, seed=3, genre="spirale"):
    fond(T, (.010, .007, .010), (.045, .034, .042), (.60, .13, .018), c, k, .85, seed, genre)


def lampes(kc=2.6):
    lumiere((1, .92, .84), kc * .46, (1, .30, .06), 7, (.50, .62, 1), 4.5, (.050, .044, .058))


def pret():
    import h_kahiko as C_
    base()
    C_.matieres_kahiko()
    return C_


def sombre_(im, g=1.45):
    """Basalte : les gris descendent, la lave reste."""
    l = np.clip(im.C.max(2), 1e-4, 1)[..., None]
    im.C = np.minimum(im.C, 2.2) * l ** (g - 1)


def pierres(T, n, c, R, seed=0, r=(.022, .062), bord=(1.7, .34, .035)):
    """Pierres qui volent, une face allumee."""
    g = np.random.default_rng(seed)
    for i in range(n):
        a = g.uniform(0, TAU_)
        q = np.asarray(c, float) + np.array((math.cos(a), math.sin(a))) * R * g.uniform(.4, 1.0)
        e, t = g.uniform(*r), g.uniform(0, PI)
        x, y = (X - q[0]) * math.cos(t) + (Y - q[1]) * math.sin(t), -(X - q[0]) * math.sin(t) + (Y - q[1]) * math.cos(t)
        d = np.maximum(np.abs(x) * g.uniform(.7, 1.0) + np.abs(y) * g.uniform(.5, .8), np.maximum(np.abs(x) * .9, np.abs(y) * 1.2))
        m = sstep(e, e * .86, d)
        ombre_chinoise(T, m, (.036, .030, .038), bord, .9, (int(3 * np.sign(c[1] - q[1] + .01)), int(3 * np.sign(c[0] - q[0] + .01))))


def p():
    """Croute : les dalles se referment sur la lave."""
    C_ = pret()
    g = np.random.default_rng(4)
    o, vol = [], []
    s = 17.5
    for i in range(-3, 4):
        for q in range(-3, 4):
            x, z = (i + .5 * (q % 2)) * s, q * s * .866
            r = math.hypot(x, z)
            if r > 50:
                continue
            y = -26 * math.sqrt(max(0, 1 - (r / 62) ** 2))
            d = np.array((x / 70, -1, z / 70))
            loin = (i, q) in ((1, 1), (2, 1), (1, 2), (2, 0), (-2, -2))                      # pas encore en place
            pr = C_.prisme((x * (1.12 if loin else 1), y - (13 if loin else 0), z * (1.12 if loin else 1)), d, s * .5 * 1.10, 9 + g.uniform(-1.5, 2.5), 100 + i * 9 + q, 1.35, .9, 6.0)
            if loin:
                c = getV(pr).mean(0)
                setV(pr, (getV(pr) - c) @ rot(*(g.normal(size=3) * 13)).T + c)
            (vol if loin else o).append(pr)
    o.append(H.blob((0, 12, 0), (47, 30, 47), "lave", sub=4))
    vue(60, 34, 4, -14)
    lampes(3.0)
    point((10, -34, 10), (1, .35, .06), 22, 5)
    im, iv = photo(o), photo(vol)
    T = Toile()
    fond_ile(T, (0, 0), 1.7, 4)
    halo(T, (.1, .1), .9, (1.4, .32, .05), .9, 1.9)
    sombre_(im)
    sujet(T, im, (2.2, .60, .08), (.8, 1.0, 1.5), 1.25, .9, 1.4)
    c = proj([(.55 * s, -20, .9 * s)])[0]
    halo(T, c, .42, (2.0, .55, .07), .8, 1.7)
    sujet(T, iv, (2.6, .8, .12), (2.6, .8, .12), 1.35, .95, 1.4)
    arc(T, (0, 0), .92, 215, 20, .09, MAGMA, 1.0, 0, 3, .8, 1.0, .6)
    pierres(T, 14, (0, 0), 1.0, 5)
    etincelles(T, 44, tuple(c), 1.0, MAGMA, 6, None, .6, .0055, .08, 2.3, .2)
    fini(T, "p75_P")


def a0():
    """Galet roulant : une pierre ronde qui vous suit partout."""
    C_ = pret()
    v = Vol((-40, -40, -40), (40, 40, 40), .9)
    D = v.full(ell((0, 0, 0), (32, 31, 30)))
    ro = C_.Roche(17.0, lambda P: .55 + .45 * np.sin(P[:, 0] * .09 + 1) * np.sin(P[:, 2] * .08), None, 3, perdu=.35)
    o = C_.croute(v, D, ro, lambda P: 0 * P[:, 0] - 5, 15000, 8.0, 3.0, 2.2, 5.0, 7.0, .7, 2, 3.4, 4000, 1.5)
    pose(o, (12, 0, -6), (0, 0, 20), 1.10)
    vue(56, 34, 12, 0)
    lampes(3.2)
    im = photo(o)
    T = Toile()
    fond(T, (.010, .007, .010), (.045, .034, .042), (.60, .13, .018), (.2, -.1), 1.6, .85, 6, (14,))
    g = np.random.default_rng(4)
    L = []
    for i in range(15):                                                               # il vole la vitesse : trainee
        y = g.uniform(-.62, .60)
        L.append(([(.30, y * .8 - .10), (-.30, y - .06), (-.75, y + .06 * g.normal()), (-1.0 - .5 * g.random(), y + .12 * g.normal())], [.06, .11, .07, .004]))
    feu(T, L, MAGMA, 5, .17, 1.0, 1.7, .55, .7, .9)
    fumee(T, np.clip(1.25 * np.exp(-(((X + .15) / 1.05) ** 2 + ((Y + .88) / .26) ** 2)), 0, 1), (.045, .034, .036), (.46, .36, .34), 5, 1.3, op=.9)
    arc(T, (.22, -.10), .84, 205, 70, .07, MAGMA, .95, 0, 4, .8, 1.0, .55)
    sombre_(im)
    sujet(T, im, (2.4, .7, .09), (.8, 1.0, 1.5), 1.25, .95, 1.5)
    pierres(T, 16, (-.45, -.45), .85, 7)
    etincelles(T, 52, (.1, -.5), 1.1, MAGMA, 6, 165, .5, .0055, .10, 2.4)
    fini(T, "p75_0")


def a1():
    """Grondement : un cone de sol qui se souleve."""
    C_ = pret()
    g = np.random.default_rng(6)
    o = []
    for r_ in range(8):                                                                # rangs d'orgues, de plus en plus larges et hauts
        d = 10 + r_ * 12.5
        nb = 2 + r_
        for i in range(nb):
            a = ((i + .5) / nb - .5) * 1.02
            x, y = math.sin(a) * d * 1.02, -52 + math.cos(a) * d
            h = (5 + 4.2 * r_) * g.uniform(.65, 1.25) * (1 - .35 * abs(a))
            o.append(C_.prisme((x, y, -4), (math.sin(a) * .55 + g.normal() * .06, .40 + g.normal() * .05, 1), 4.3 + .42 * r_, h, r_ * 20 + i, 1.3, 1.0, 5.0))
    vue(62, 40, 30, 0, (0, -6, 9))
    lampes(3.0)
    im = photo(o)
    T = Toile()
    c = np.array(proj([(0, -52, 0)])[0])
    fond_ile(T, (0, .2), 1.6, 7, "rayons")
    u = np.arctan2(X - c[0], Y - c[1])
    q = np.hypot(X - c[0], Y - c[1])
    co = sstep(.66, .52, np.abs(u) + .06 * bruit(q * 6, u * 5, 3, 4)) * sstep(0, .08, q)
    g2 = np.clip(.5 + bruit(u * 7, q * 2.2, 4, 5) * 1.3, 0, 1)
    T.couvre(rampe(np.clip(co * (.30 + .75 * g2) * (1 - .30 * q), 0, 1), MAGMA), co * .92)
    halo(T, c + (0, .7), .8, (1.6, .38, .05), .7, 1.8)
    sombre_(im)
    sujet(T, im, (2.4, .7, .09), (1.7, .6, .25), 1.25, .9, 1.45)
    a = np.degrees(u)
    for R, k in ((.55, .8), (.95, 1.0), (1.35, 1.0)):                                       # ondes, dans le cone seulement
        w = np.exp(-((q - R - .02 * np.sin(u * 40)) / .020) ** 2) * sstep(36, 28, np.abs(a))
        T.ajoute(flou(w, 8) * .6 * k, (1.4, .30, .04))
        T.ajoute(w * k, (2.4, 1.0, .20))
    for x, y, h, t in ((-.52, .60, .40, 35), (.44, .72, .36, -40)):
        ombre_chinoise(T, figure((x, y), h, t), (.016, .010, .012), (2.8, 1.0, .16), 1.1, (4, 0))
    eclat_(T, c + (0, .03), .24, (2.8, 1.2, .2), .9, (0, 180, 60, 120, 90), .34)
    pierres(T, 14, (0, .1), .9, 5)
    etincelles(T, 50, tuple(c), 1.5, MAGMA, 6, 90, .45, .0055, .10, 2.4, .1)
    fini(T, "p75_1")


def a2():
    """Coup sourd : le poing descend, les bras des autres s'alourdissent."""
    C_ = pret()
    o = C_.poings75()                                                                  # doigts vers +Z : on le retourne
    P = np.concatenate([getV(q) for q in o])
    recadre(o, (P.min(0) + P.max(0)) / 2, (0, 0, 24), 1.75)
    pose(o, (0, 0, 0), (0, 180, 0))
    pose(o, (3, 0, 9), (0, 14, 0))
    vue(56, 34, 6, 0)
    lampes(3.1)
    im = photo(o)
    T = Toile()
    f = np.array((-.02, -.50))
    fond_ile(T, tuple(f), 1.7, 5)
    for i in range(3):
        anneau(T, f, .46 + .24 * i, .06, ROUGE, .30, 1.2 - .3 * i, 3 + i, .6)
    g = np.random.default_rng(5)
    for i in range(13):
        t = i * TAU_ / 13 + g.uniform(-.12, .12)
        L_ = I.ligne_brisee(f + np.array((math.cos(t) * .16, math.sin(t) * .06)), f + np.array((math.cos(t) * 1.05, math.sin(t) * .36)), i, .14, 5)
        D = I.distance(L_)
        T.ajoute(np.exp(-(D / .013) ** 2) * 1.8 + np.exp(-D / .05) * .5, (2.2, .70, .08))
    fumee(T, np.clip(1.15 * np.exp(-((X / 1.0) ** 2 + ((Y + .74) / .22) ** 2)), 0, 1), (.045, .034, .036), (.50, .38, .34), 5, 1.3, op=.85)
    L = []
    for x in np.linspace(-.72, .72, 13):                                                # il tombe droit
        L.append(([(x * .8, .10), (x * .85, .60), (x * .9, 1.25)], [.008, .035, .012]))
    feu(T, L, MAGMA, 5, .03, .55, 2.6, .4, .4, .4)
    sombre_(im)
    sujet(T, im, (2.4, .7, .09), (.8, 1.0, 1.5), 1.30, .95, 1.5)
    halo(T, f, .46, (2.2, .65, .08), .9, 1.7, .5)
    for s in (1, -1):                                                                    # deux lames arretees net, dans la pierre
        a = math.radians(90 - s * 24)
        q0 = f + np.array((s * .66, -.04))
        d = np.array((math.cos(a), math.sin(a)))
        n = np.array((-d[1], d[0]))
        m = np.maximum(np.maximum(seg2(q0, q0 + d * .40, .034, .030), seg2(q0 + d * .40 - n * .10, q0 + d * .40 + n * .10, .017, .017)), seg2(q0 + d * .40, q0 + d * .56, .014, .017))
        ombre_chinoise(T, m, (.075, .070, .090), (2.6, 1.0, .22), 1.1, (0, 4 * s))
    pierres(T, 18, f + (0, .15), .9, 9)
    etincelles(T, 52, tuple(f), 1.0, MAGMA, 6, 90, 1.0, .006, .10, 2.4, .15)
    fini(T, "p75_2")


def seg2(a, b, r0, r1):
    from sorts_theodule import seg_
    return seg_(a, b, r0, r1)


def a3():
    """Eruption : il s'est leve."""
    import h_kahiko as C_
    o, H_ = C_.champion75()
    b = morceaux(H_, (-30, -40, 100), (30, 20, 186)) + morceaux(o, (-46, -40, 108), (46, 40, 190))    # sans la fumee : on voit le cratere
    recadre(b, (0, 0, 166), (0, 0, 20), 1.62)
    pose(b, (0, 0, -20), (6, 0, 0))
    vue(60, 36, -6, 0)
    lampes(3.4)
    point((0, -6, 26), (1, .34, .06), 40, 8)
    im = photo(b)
    T = Toile()
    c = np.array(proj([(0, 0, 7)])[0])
    fond_ile(T, tuple(c), 1.9, 5, "rayons")
    rayons(T, c, (2.0, .55, .07), 1.5, 4, 6, 1.4)
    fumee(T, np.clip(1.15 * np.exp(-(((np.abs(X) - .62) / .42) ** 2 + ((Y - .62) / .55) ** 2)), 0, 1), (.045, .032, .036), (.42, .28, .24), 6, 1.3, op=.9)
    g = np.random.default_rng(4)
    L = []
    for i in range(22):                                                                 # gerbe de lave qui retombe
        s = g.uniform(-1, 1)
        q = c + (s * .15, -.02)
        h, l = g.uniform(.55, 1.0) * (1 - .35 * abs(s)), s * g.uniform(.6, 1.15)
        L.append(([q, q + (l * .25, h * .75), q + (l * .62, h * .95), q + (l * 1.05, h * .45)], [.095, .085, .055, .008]))
    feu(T, L, MAGMA, 6, .07, 1.05, 2.4, .35, .8, .95)
    sombre_(im, 1.55)
    sujet(T, im, (2.4, .7, .09), (2.2, .6, .08), 1.55, .9, 1.45)
    for s in (1, -1):                                                                  # il a les yeux ouverts
        e = ((np.array((s * 3.26, -12.0, 169.9)) - (0, 0, 166)) @ rot(0, 0, 20).T * 1.62) @ rot(6, 0, 0).T + (0, 0, -20)
        e = np.array(proj([e])[0])
        halo(T, e, .085, (2.6, .75, .08), 1.0, 1.6)
        T.ajoute(sstep(1.1, .7, np.hypot((X - e[0]) / .046, (Y - e[1] - s * .0) / .020)), (3.0, 1.7, .5))
    feu(T, [([c + (x * .8, -.05), c + (x, .16), c + (x * 1.5, .36)], [.05, .07, .006]) for x in np.linspace(-.17, .17, 7)], MAGMA, 11, .06, 1.0, 2.6, .45, .8, .9)
    L = []
    for i in range(12):                                                                  # le sol se souleve devant lui
        x = -1 + 2 * (i + .5) / 12
        L.append(([(x, -1.10), (x * 1.04 + g.normal() * .03, -.94), (x * 1.1, -.78 - .10 * g.random())], [.10, .07, .006]))
    feu(T, L, MAGMA, 9, .07, 1.0, 2.8, .4, .6, .92)
    pierres(T, 22, (0, .3), 1.1, 7, (.02, .07))
    etincelles(T, 60, tuple(c), 1.2, MAGMA, 6, 90, .9, .006, .11, 2.5, .2)
    fini(T, "p75_3")


SORTS = dict(zip("P0123", (p, a0, a1, a2, a3)))

if __name__ == "__main__":
    lance(SORTS, ["p75_P", "p75_0", "p75_1", "p75_2", "p75_3"], "sorts_p75")
