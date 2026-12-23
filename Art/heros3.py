"""Les six champions, troisieme version : heroic fantasy elfique et mythologies d'Asie.

0 Kaldor, general aux cornes d'or ; 1 Sylve, chasseresse au masque de renard ; 2 Ignara, pretresse du phenix ;
3 Gorn, lion gardien de pierre ; 4 Vesper, lame au masque de demon ; 5 Elwen, veilleuse de lune.
Lancer : blender -b --factory-startup -P Art/heros3.py -- apercu0 | champion0 | tete0
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from visages import *

ogive = lambda u: 1 - np.abs(2 * np.asarray(u) - 1) ** 1.35                 # pointe douce au milieu du bord


def cusp(a, p=.8):
    """Feston en accolade : pointes regulieres le long d'un angle."""
    return 1 - np.abs(np.sin(np.asarray(a) / 2)) ** p


# ------------------------------------------------------------------ Pieces communes
def rangs(f, n, h, mat, trim, dehors, pt=1.6, ov=1.3, tilt=.95, s0=0.0, ep=.55, bord=.55, m=25, nu=16, t=None, cotes=(0, 1, 1, 1), wave=None, prem=None, bas_=None, dos=False, fil=None):
    """Lames superposees, chacune terminee en ogive. f(u, s, o) : place la lame (s = cm depuis le haut, o = ecart vers l'exterieur)."""
    L = []
    for i in range(n):
        s1 = s0 + i * h - ov * (i > 0)
        H_ = h + ov * (i > 0)

        def g(u, v):
            return f(u, s1 + (H_ + pt * ogive(u)) * v, .1 + tilt * v)
        q = coque(grille(g, 9, m), prem if prem and i == 0 else (bas_ if bas_ and i == n - 1 else mat), trim, dehors, ep, bord, .22, .14, -.35, nu, 5, False, cotes, dos, angle=34, fil=fil)
        if t:
            tag(q, t) if wave is None else tag(q, t, wave)
        L.append(q)
    return L


def anneaux(v, D, z, ax, mat, trim, pas=None, n=5, h=5.6, ov=1.3, tilt=.9, fest=0, pt=1.2, ep=.6, bord=.55, t="belly", th=None, m=72, off=.2, prem=None):
    """Lames du ventre : anneaux qui se recouvrent, bord bas en festons."""
    L = []
    for i in range(n):
        z1 = z - i * h + ov * (i > 0)
        z0 = z - (i + 1) * h
        TH = np.linspace(-PI, PI, m, endpoint=False)[None] if th is None else np.linspace(-th, th, m)[None]
        k = np.linspace(0, 1, 7)[:, None]
        bas = z0 - (pt * cusp(TH * fest) if fest else 0)
        Z = z1 + (bas - z1) * k
        G = enroule(v, D, (0, ax, z - 60), (0, ax, z + 10), TH, (Z - z + 60) / 70, off, 30, 1.2, th is None)
        C = np.stack([0 * Z, 0 * Z + ax, Z], 2)
        G = G + unit((G - C) * (1, 1, 0)) * (tilt * k)[..., None]
        L.append(tag(coque(G, prem if prem and i == 0 else mat, trim, (0, ax, z - n * h / 2), ep, bord, .22, .14, -.4, m, 5, th is None, (0, 1, 1, 1), angle=34), t))
    return L


def fourreau(a, b, T, R, mat, trim=None, plis=0, creux=.6, n=26, m=40, ep=.4, bord=.8, cotes=(0, 0), fronce=(), dehors=None, seed=0, long=0.0, dos=False, chute=None, nv=22):
    """Manche ou jambe de tissu autour de l'axe a-b : R(t) rayon, plis longs, fronces la ou l'etoffe se casse, chute(t) = tissu qui pend."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d, f, l = repere(a, b)
    L = np.linalg.norm(b - a)
    g = np.random.default_rng(seed)
    p = g.uniform(0, TAU, 3)

    def F(u, v):
        t = T[0] + (T[1] - T[0]) * v
        th = TAU * u
        r = np.interp(t, *R)
        if plis:
            r = r + creux * pli(th * plis + p[0] + .7 * np.sin(th * 2 + p[1]) + long * t) * np.interp(t, [T[0], T[0] + .15 * (T[1] - T[0]), T[1]], [.3, .8, 1])
        for c, w, k, q in fronce:                                           # plis en travers, casses au creux
            r = r + q * pli(t * k + 1.3 * np.sin(th + p[2])) * np.exp(-((t - c) / w) ** 2)
        P = a + (b - a) * t[..., None] + (f * np.cos(th)[..., None] + l * np.sin(th)[..., None]) * r[..., None]
        if chute:
            k = chute(t)
            bas_ = np.clip(-(f[2] * np.cos(th) + l[2] * np.sin(th)), 0, 1) ** 1.2
            P = P - np.array((0, 0, 1.0)) * (k * bas_)[..., None]
        return P[..., 0], P[..., 1], P[..., 2]
    G = grille(F, n, m + 1)[:, :-1]
    return coque(G, mat, trim, dehors if dehors is not None else (a + b) / 2, ep, bord, .16, .14, -.2 if not dos else 0, m, nv, True, (*cotes, 0, 0), dos, angle=42)


def chausse(k, mat, semelle="sombre", haut=40, talon=0.0, pointe_=1.0, fend=False):
    """Pied et tige lisses, semelle nette."""
    v, c, e = k.vj, k.p, k.e
    f = .86 if k.fem else 1.0
    w = v.new()
    w.D = k.L.copy()
    w.add(limb([(c[0], c[1] + 3.0, 4.4), (c[0] + .5, -5.5, 5.8 * f), (e[0] + .1, e[1] - .5, 4.0 * f), (e[0] + .2, -19.5 * (.5 + f * .5) * pointe_, 2.7)], [3.9 * f, 4.2 * f, 4.2 * f, 2.0 * f]), 1.5)
    w.add(limb([c + (0, 0, 8), c + (0, -.2, 0)], [4.7 * f, 4.5 * f]), 2.5)
    if fend:                                                                # bout fendu, comme les chaussons de guerre
        w.sub(limb([(e[0] - .9, e[1] - 4.0, 5), (e[0] - .7, -22, 2.0)], [.35, .55]), .6)
    F = w.D
    zt = haut + 2.0 * np.clip(-(v.Y + 2) / 7, -1, 1)
    k.membre(plaque(v, F, -.7, .45, np.maximum(v.Z - zt, .2 - v.Z), mat, 7000, .4))
    k.membre(plaque(v, F, .2, 1.0, np.maximum(v.Z - 1.5, .02 - v.Z), semelle, 1700, .2))
    return F


def jambiere(k, F, mat, trim, z0=9.0, z1=44.0, th=2.0, crete=1.0, off=.7, genou=6.5, bord=.75, plaque2=None, t="calf_l", fil=(.55, .32)):
    """Greve d'un seul tenant, arete devant, montee en pointe sur le genou."""
    v = k.vj
    b, c = k.g, k.p
    n, m = 18, 27
    u = np.linspace(-1, 1, m)[None]
    k_ = np.linspace(0, 1, n)[:, None]
    zt = z1 + genou * (1 - np.abs(u) ** 1.1) - 3.0 * np.abs(u)
    zb = z0 - 3.4 * (1 - np.abs(u) ** 1.2)
    Z = zt + (zb - zt) * k_
    T_ = (Z - c[2]) / (b[2] - c[2])
    G = enroule(v, F, c, b, u * th, T_, off, 16, 1.6)
    G[..., 1] -= crete * np.exp(-(u / .22) ** 2) * (.6 + .4 * np.sin(k_ * PI))
    G[..., 1] -= 1.3 * sstep(b[2] - 4, b[2] + 6, Z) * np.exp(-(u / .5) ** 2)
    q = coque(G, mat, trim, tuple((b + c) / 2 + (0, 6, 0)), .7, bord, .30, .18, -.6, 18, 14, False, (1, 1, 1, 1), fil=fil, angle=30)
    k.membre(q, t)
    return G


def sangles_nettes(k, F, L, mat, trim=None, w=1.0, t="calf_l"):
    v = k.vj
    for z in L:
        T_ = (z + np.linspace(w, -w, 5)[:, None] - k.p[2]) / (k.g[2] - k.p[2])
        G = enroule(v, F, k.p, k.g, np.linspace(-PI, PI, 32, endpoint=False)[None], T_, .35, 16, 1.0, True)
        k.membre(coque(G, mat, trim, tuple(k.p + (k.g - k.p) * (z / 45)), .5, .3, .1, .12, -.2, 32, 3, True), t)


def lames_bras(k, mat, trim, t0=.10, t1=.86, n=3, off=.55, th=1.75, dir_=(.62, .62, .48), pt=1.5, bord=.55, t="lowerarm_l", fil=None):
    """Garde d'avant-bras : lames superposees sur l'exterieur du bras."""
    v = k.vb
    a, b = k.c, k.b                                                          # de la main vers le coude
    d, f, l = repere(a, b)
    o = unit(np.asarray(dir_) - d * (np.asarray(dir_) @ d))
    c0 = math.atan2(o @ l, o @ f)
    L = np.linalg.norm(b - a)
    h = (t1 - t0) / n
    for i in range(n):
        m, r = 21, 8
        u, w = np.linspace(-1, 1, m)[None], np.linspace(0, 1, r)[:, None]
        hi = t0 + (i + 1) * h
        lo = t0 + i * h - (.05 if i else 0) - pt / L * (1 - np.abs(u) ** 1.3)
        hi = hi + (.03 if i < n - 1 else 0) + (1.2 / L * (1 - np.abs(u) ** 1.3) if i == n - 1 else 0)
        T_ = hi + (lo - hi) * w
        G = enroule(v, k.A, a, b, c0 + u * th * (1 - .10 * i * 0), T_, off + .9 * w, 16, 1.2)
        k.membre(coque(G, mat, trim, tuple((a + b) / 2 - o * 3), .5, bord, .22, .14, -.5, 14, 6, False, (1, 1, 1, 1), angle=32, fil=fil), t)


def cape3(mat, trim, haut=149.5, bas=32, w0=17, w1=38, y0=11.5, y1=40, plis=5.5, creux=3.4, seed=0, ourlet=None, doublure=None, bord=1.7, fil=(.7, .4), enrobe=13, m=96, n=30, nu=64, nv=22, t="cape", fente=0.0, dx=0.0):
    """Grande cape a drapes reguliers ; ourlet(u) decoupe le bas."""
    g = np.random.default_rng(seed)
    p = g.uniform(0, TAU, 3)

    def f(u, v):
        x = u * 2 - 1
        W = w0 + (w1 - w0) * v ** .85
        q = pli(x * PI * plis + p[0] + .8 * np.sin(x * 2.4 + p[1]) + .5 * v * np.sin(x * 5 + p[2]))
        z = haut - 5.5 * x * x * (1 - v) + (bas - haut + (ourlet(u) if ourlet else 0)) * v
        y = y0 + (y1 - y0) * v ** 1.25 - enrobe * np.abs(x) ** 2.2 * (1 - .55 * v) + q * creux * (.10 + .90 * v ** .8)
        return x * W + dx * v, y, z
    return pan(f, mat, trim, n, m, .5, bord, (0, -20, 90), t, lambda P: np.clip((haut - P[:, 2]) / (haut - bas), 0, 1) ** 1.4, (1, 1, 1, 1), doublure, fil, nu, nv)


def col_croise(k, v, D, mat, trim, z=(150, 120), w=3.2, off=.5, t="chest", x0=7.4, ep=.5, bas=(1.0, -1)):
    """Encolure croisee : deux bandes qui partent de la nuque et se croisent sur la poitrine."""
    L = []
    for s, o in ((-1, off), (1, off + .45)):
        n, m = 22, 7
        q = np.linspace(0, 1, n)[:, None]
        u = np.linspace(-1, 1, m)[None]
        X = s * (x0 * (1 - q) ** 1.0 - 3.6 * q) + s * u * w * .72
        Z = z[0] + (z[1] - z[0]) * q ** 1.05 + u * w * .62
        P = np.stack([X, np.full_like(X, -1.0), Z], 2)
        G = v.onto(D, P.reshape(-1, 3), (0, -1, 0), o).reshape(n, m, 3)
        G = np.stack([G[..., 0], flou(flou(G[..., 1], 1.2, 0), .8, 1), G[..., 2]], 2)
        L.append(tag(coque(G, mat, trim, (0, 20, 135), ep, .45, .16, .12, -.4, 6, 18, False, (0, 1, 1, 1)), t))
    return L


def col_montant(z0, z1, r0, r1, mat, trim, y=.8, ouv=.0, squash=1.02, ep=.6, bord=.6, t="neck", h=None, m=44, doublure=None, evase=1.0):
    """Col dresse autour du cou ; ouv = ouverture devant (radians) ; h(u) = hauteur en plus."""
    def f(u, v):
        a = ouv / 2 + (TAU - ouv) * u if ouv else TAU * u
        v = 1 - v
        r = r0 + (r1 - r0) * v ** evase
        return np.sin(a) * r, y - np.cos(a) * r * squash + 2.0 * v * (1 - np.cos(a)) * .3, z0 + (z1 - z0 + (h(u) if h else 0)) * v
    G = grille(f, 12, m if ouv else m + 1)
    if not ouv:
        G = G[:, :-1]
    return tag(coque(G, mat, trim, (0, y, (z0 + z1) / 2), ep, bord, .2, .14, 0, m - 8, 8, not ouv, (1, 0, 1, 1), True, doublure=doublure), t)


def obi(k, z, h, mat, trim, off=1.0, ep=.8, t="pelvis", m=64, pente=0.0, plis=0):
    """Large ceinture de tissu, serree a la taille."""
    k_ = np.linspace(1, -1, 9)[:, None]
    TH = np.linspace(-PI, PI, m, endpoint=False)[None]
    Z = z + h * k_ + pente * np.sin(TH)
    G = enroule(k.vt, k.T, (0, -1.4, z - 20), (0, -1.4, z + 20), TH, (Z - z + 20) / 40, off, 30, 1.5, True)
    if plis:
        G = G + unit((G - (0, -1.4, 0)) * (1, 1, 0)) * (.22 * pli(k_ * plis * PI + .5 * np.sin(TH * 2)))[..., None]
    k.tronc(coque(G, mat, trim, (0, -1.4, z), ep, .5, .2, .14, -.5, m, 12 if plis else 6, True, (1, 1, 0, 0)), t)


def noeud(c, mat, trim, s=1.0, t="pelvis", pans=(26, 32), y=1, w=3.4):
    """Noeud de soie : deux coques et deux pans qui tombent ; y = -1 devant, 1 derriere."""
    c = np.asarray(c, float)
    L = []
    for k in (1, -1):
        L.append(ruban([c, c + np.array((k * 5, y * 2.6, 3.0)) * s, c + np.array((k * 9.5, y * 2.0, 1.0)) * s, c + np.array((k * 7.0, y * 3.2, -2.6)) * s, c + (0, y * .8, 0)], 2.4 * s, mat, trim, (0, 0, 1), t, 0.0, .3, .35, 26, [.45, .9, 1.1, .95, .45]))
        l = pans[k < 0]
        L.append(ruban([c + (0, y * .6, 0), c + np.array((k * 2.6, y * 2.8, -l * .22)), c + np.array((k * 5.0, y * 5.2, -l * .6)), c + np.array((k * 5.6, y * 8.0, -l))], w * s, mat, trim, (1, 0, .1), "skirt", .4, .3, .5, 30, [.35, .8, 1, 1.05, 1.1], vrille=[0, .25 * k, -.15 * k, .2 * k]))
    L.append(tag(H.blob(tuple(c + (0, y * 1.4, 0)), (1.9 * s, 1.5 * s, 2.1 * s), mat, sub=3), t))
    return L


def main_nue(o, sk, e=.82, gauche="souple", droite="poing"):
    mains(o, None, e, sk, gauche=gauche, droite=droite)


# ------------------------------------------------------------------ 0 : Kaldor, general aux cornes d'or
def champion0():
    reset()
    rig("Manny")
    mats3(laque=((.020, .025, .048), dict(laque=1)), rlaque=((.235, .018, .020), dict(laque=1)), crim=((.260, .020, .024), dict(soie=1)), bordeaux=((.070, .012, .018), dict(soie=1)), ember=((1.0, .30, .04), dict(glow=1)))
    brode("crim", "vagues", 7.0, (.62, .36, .10), (2.6, 17), .7, .85, 5.0)
    brode("laque", "ecailles", 6.4, (.20, .25, .42), None, .3, .55)
    teint = (.500, .300, .210)
    v, T = tete3(False, teint, (.62, .26, .05), (.300, .125, .110), (.09, .04, .04), (.022, .014, .012), 5.4, barbe_=.55, cicatrice=True, dur=.28,
                 marques=[([(6.3, -1.2), (4.6, -2.0), (3.0, -2.6)], [.03, .16, .02], (.46, .03, .03), .85, True)])
    H0 = np.array((.030, .024, .026))
    gris = np.array((.120, .105, .110))
    T.append(tag(crane_cheveux(v, H0 * 1.25, 6.8, 2.2, -7.4, .8, 0, 5.5), "head"))
    cap = v.nu - 1.3
    r = np.random.default_rng(4)
    for i in range(11):                                                     # tout est tire vers le haut chignon
        x = -.88 + 1.76 * i / 10
        T.append(tag(meche3(sur_crane(v, cap, [(x * .95, -.98 + .42 * x * x, .50 - .22 * abs(x)), (x * .92, -.55, .92), (x * .62, .15, 1.15), (x * .22, .62, 1.05)], -.2, 1.0), 1.75, H0 * r.uniform(.9, 1.5), gris * .8, 20, (.5, .95, 1, .95, .8, .6, .4)), "head"))
    for s in (1, -1):
        for i in range(5):                                                  # tempes et nuque
            z = .30 - i * .20
            T.append(tag(meche3(sur_crane(v, cap, [(s * (.92 + .05 * i), -.42 + i * .26, z), (s * .95, .30 + i * .10, z + .30), (s * .55, .80, .75), (s * .12, .85, .95)], -.1, .9), 1.55, H0 * r.uniform(.9, 1.4), None, 18, (.4, .95, 1, .9, .8, .6, .4)), "head"))
    q = E0 + (0, 8.2, 10.2)                                                 # chignon, bague d'or, longue queue
    T += [tag(x, "head") for x in (tube([q + (0, -.8, -1.4), q + (0, .3, .4), q + (0, 1.2, 2.2)], [2.3, 2.6, 2.2], 18, M["gold"]), tube([q + (0, -.2, -.5), q + (0, .3, .4), q + (0, .8, 1.3)], [2.75, 2.95, 2.75], 18, M["rlaque"]))]
    for i in range(10):
        a = i / 10 * TAU
        x, y = math.cos(a), math.sin(a)
        L = 40 + 13 * math.sin(i * 2.4)
        T.append(tag(meche3([q + (x * 1.0, .8 + y * .7, 1.6), q + (x * 2.6, 4.2 + y * 1.8, 5.4 - y), q + (x * 4.0, 9.5 + y * 2.0, 2.0), q + (x * 5.0 + math.sin(i) * 1.5, 13.5 + y * 2.2, -L * .45), q + (x * 3.4 + math.sin(i * 1.7) * 3.0, 15.5 + y * 2, -L)], 2.5, H0 * r.uniform(.9, 1.7), gris if i % 3 else np.array((.42, .40, .42)), 28, axe=(0, 0, 168)), "hair"))
    for s, x1, l in ((1, 7.6, 9), (-1, 7.9, 12)):                           # deux meches libres devant l'oreille
        T.append(tag(meche3([E0 + (s * 4.6, -7.0, 6.4), E0 + (s * 7.4, -6.0, 3.2), E0 + (s * (x1 + .6), -5.6, -2.0), E0 + (s * x1, -7.0, -l)], 1.0, H0 * 1.3, gris, 20), "hair"))
    # Bandeau de guerre et cornes d'or
    TH = np.linspace(-PI, PI, 56, endpoint=False)[None]
    k_ = np.linspace(1, -1, 7)[:, None]
    haut = 4.9 + .10 * np.cos(TH) + 1.0 * np.exp(-(TH / .42) ** 2) * (k_ > 0) * k_ - .9 * np.exp(-(TH / .30) ** 2) * (k_ < 0) * -k_
    G = enroule(v, cap + .45, E0 + (0, 1.6, -10), E0 + (0, 1.6, 10), TH, (haut + 1.15 * k_ + 10) / 20, .25, 16, 1.0, True)
    T.append(tag(coque(G, "rlaque", "gold", E0 + (0, 1.6, 5), .5, .45, .22, .14, -.6, 56, 4, True, (1, 1, 0, 0)), "head"))
    f = E0 + (0, -10.0, 6.0)
    T += [tag(x, "head") for x in cabochon(f + (0, .5, .1), 1.25, 1.55, "ember", "gold", (0, -1, .12), .7)]
    for s in (1, -1):
        K = [f + (s * 1.2, .5, .6), f + (s * 4.6, -.6, 3.0), f + (s * 9.0, .6, 9.0), f + (s * 9.6, 2.6, 17.0), f + (s * 6.2, 4.2, 24.0)]
        T.append(tag(pointe(K, 1.75, .05, "gold", 30, 8, ((.25 * s, 1, .1), .42), [.62, 1.0, 1.08, .92, .60, .04]), "head"))
        T.append(tag(pointe([f + (s * 7.2, .1, 6.2), f + (s * 11.6, .6, 7.6), f + (s * 14.6, 1.8, 12.4)], 1.05, .05, "gold", 16, 8, ((.25 * s, 1, .1), .45), [.8, 1, .75, .04]), "head"))
    log("tete")

    o = []
    k = Corps(o, False)
    k.base("bordeaux", "bordeaux", "bordeaux", .45)
    tv = k.vt
    C = tv.new()                                                            # galbe de la cuirasse
    C.add(ell((0, -1.2, 127), (17.6, 12.6, 21)))
    C.add(ell((0, -2.0, 106), (14.0, 10.4, 16)), 5)
    C.add(mir(ell((6.8, -5.6, 132), (8.6, 7.4, 7.6))), 5)
    C = C.D
    TH = np.linspace(-PI, PI, 84, endpoint=False)[None]
    A_ = np.abs(TH)
    zt = 147.5 - 14.5 * np.exp(-((A_ - 1.55) / .52) ** 2) - 5.5 * np.exp(-(TH / .50) ** 2)
    zb = 121.5 - 4.5 * np.exp(-(TH / .30) ** 2) - 2.4 * np.exp(-((A_ - PI) / .5) ** 2)
    w = np.linspace(0, 1, 16)[:, None]
    Z = zt + (zb - zt) * w
    G = enroule(tv, C, (0, -1, 80), (0, -1, 150), TH, (Z - 80) / 70, .3, 30, 1.6, True)
    G[..., 1] -= 1.3 * np.exp(-(TH / .16) ** 2) * np.sin(w * PI) ** .6
    G = G + unit((G - np.stack([0 * Z, 0 * Z - 1, Z], 2)) * (1, 1, 0)) * (.9 * w ** 2)[..., None]
    o.append(tag(coque(G, "laque", "gold", (0, -1, 134), .8, .95, .34, .20, -.6, 84, 12, True, (1, 1, 0, 0), fil=(.6, .36), angle=30), "chest"))
    o += anneaux(tv, C, 122.0, -1.0, "laque", "gold", n=4, h=5.4, fest=6, pt=1.5, tilt=1.0)
    # Medaillon : soleil couchant et nuages d'or
    P = tv.onto(C, [(0, 0, 134.5)], (0, -1, 0), 2.6)[0]
    o += [tag(q, "chest") for q in cabochon(P, 2.5, 2.5, "ember", "gold", (0, -1, .05), .8, seg=.7)]
    for s in (1, -1):
        for L_, r0 in (([(2.9, 134.6), (5.6, 136.8), (9.0, 136.2), (11.6, 139.4)], .75), ([(2.7, 133.2), (5.4, 132.8), (8.2, 131.0), (11.0, 132.2)], .65), ([(2.2, 132.2), (4.4, 129.6), (6.4, 126.8)], .55)):
            Q = tv.onto(C, spline([(s * x, 0, z) for x, z in L_], 12), (0, -1, 0), 1.35)
            o.append(tag(pointe(Q, r0, .05, "gold", 16, 8, None, [.7, 1, .8, .5, .05]), "chest"))
    # Epaulieres en lames d'ogive, plus lourdes a gauche
    S = k.a + (2.2, 0, 3.4)
    d_, n_ = unit((.62, 0, -.80)), unit((.80, 0, .62))
    for cote, nb, sc in (("l", 5, 1.28), ("r", 4, 1.10)):
        def f(u, s, e, sc=sc):
            a = (u * 2 - 1) * 1.12
            R = 12.6 * sc
            x = s * sc
            sort = 1.2 + e + .010 * np.maximum(x, 0) ** 2 * .55 - .055 * np.clip(6 - x, 0, 20) ** 1.75
            P = S + d_ * x[..., None] * np.ones(3) + n_ * (R * np.cos(a) - R + 7.6 + sort)[..., None]
            return P[..., 0], P[..., 1] + np.sin(a) * R * (1.0 + .006 * x), P[..., 2]
        for q in rangs(f, nb, 5.6, "laque", "gold", tuple(S - n_ * 12 + d_ * 8), 2.6, 1.4, 1.1, -9.5, .7, .75, prem="rlaque", bas_="rlaque"):
            k.membre(q, "pad_l", cote)
    for s, l in ((1, 1.0), (-1, .82)):                                      # aile d'or dressee sur chaque epaule
        for i, (y, L) in enumerate(((-5.5, 13), (-.5, 18), (4.8, 13))):
            b = S + (2.5, y, 6.4)
            q = pointe([b, b + np.array((4.5, y * .10, 3.6)) * l, b + np.array((8.0, y * .3, L * .62)) * l, b + np.array((6.4, y * .55 + 2, L * 1.05)) * l], 2.0 * l, .05, "gold", 20, 8, ((.7, 0, .7), .45), [.7, 1, .8, .45, .04])
            k.membre(q, "pad_l", "l" if s > 0 else "r")
    # Tassettes : sept volets de lames
    for i, a0 in enumerate((0, .82, -.82, 1.66, -1.66, 2.56, -2.56)):
        def f(u, s, e, a0=a0):
            a = a0 + (u * 2 - 1) * .37
            r = 15.2 + .30 * s + e
            return np.sin(a) * r, -1.5 - np.cos(a) * r * .82, 99.5 - s * .98
        o += rangs(f, 4 if i else 5, 6.2, "laque", "gold", (0, -1.5, 90), 1.6, 1.3, .85, 0, .5, .5, t="skirt", nu=12, m=19, prem="rlaque", wave=lambda P: .12 * np.clip((99 - P[:, 2]) / 30, 0, 1))
    obi(k, 100.6, 2.9, "crim", "gold", 1.9, .9)
    o += [tag(q, "pelvis") for q in cabochon((0, -15.6, 100.6), 2.3, 2.3, "rlaque", "gold", (0, -1, 0), .8, seg=.6)]
    for s in (1, -1):
        for q in corde([(s * 1.4, -15.8, 100.2), (s * 4.2, -17.4, 95), (s * 3.0, -18.6, 88), (s * 5.0, -19.6, 80)], .55, "corde", n=36):
            o.append(tag(q, "skirt", .15))
        o += [tag(q, "skirt", .2) for q in gland((s * 5.0, -19.7, 79.5), 9, "crim", "gold", 1.3)]
    # Pantalon large resserre sous le genou, greves
    a, b, c = k.h, k.g, k.p
    k.membre(fourreau(b + (0, 0, -4.5), a + (.4, 0, -2), (0, 1), ([0, .08, .26, .62, 1], [7.0, 10.6, 13.6, 13.4, 11.0]), "bordeaux", None, 8, 1.7, 24, 72, fronce=((.05, .07, 95, .5),), seed=2, nv=20))
    F = chausse(k, "cuir", "sombre", 40, fend=True)
    jambiere(k, F, "laque", "gold", 9.5, 45, 1.42, 1.3, 1.5, 8.5)
    sangles_nettes(k, F, (17, 31), "rlaque", "gold")
    # Bras : manches bouffantes, gardes laquees
    k.membre(fourreau(k.b, k.a, (-.06, .92), ([-.06, .06, .30, .6, .92], [5.4, 6.8, 7.7, 7.6, 7.0]), "bordeaux", None, 6, .8, 20, 44, fronce=((.02, .10, 60, .45),), seed=5, nv=16))
    lames_bras(k, "laque", "gold", .06, .94, 3, .6, 2.0, pt=1.8, fil=(.5, .3))
    mains(o, "cuir", .92, lames="laque")
    # Col, cape brodee
    o.append(col_montant(146.5, 155.0, 9.6, 8.4, "rlaque", "gold", 1.0, .9, h=lambda u: 2.0 * np.sin(PI * u)))
    o.append(cape3("crim", "gold", 150, 27, 18, 41, 12, 43, 6.5, 3.6, 1, lambda u: 7 * np.abs(np.sin(u * PI * 3)) ** .8, "bordeaux"))
    for s in (1, -1):
        o += [tag(q, "chest") for q in cabochon((s * 14.2, 5.4, 151.0), 2.4, 2.4, "rlaque", "gold", (s * .25, -.30, .92), .9, seg=.6)]
    o += [to_hand(q, -1) for q in grande_lame()]
    log("corps")
    return o, T


def grande_lame():
    """Longue lame courbe a un tranchant, ligne de trempe incandescente, garde ajouree."""
    z = np.linspace(17, 142, 26)
    u = (z - 17) / 125
    c = lambda q: 15.5 * ((q - 17) / 125) ** 2 - 2.0
    w = 5.4 + 1.5 * np.sin(u * PI * .85)
    av = -w * (1 - np.clip((u - .86) / .14, 0, 1) ** 1.7 * .98) - .0
    ar = 3.0 + .9 * u - np.clip((u - .93) / .07, 0, 1) ** 1.5 * 3.4
    L = [lame(np.stack([z, np.maximum(-av, .1), -ar], 1)[:, [0, 1, 2]], "acier", 1.15, .42, .25, c)]
    S = []
    e = np.linspace(.015, .93, 46)
    for x in (1, -1):                                                       # trempe ondulee, sur les deux faces
        zz = 17 + 125 * e
        ww = np.interp(zz, z, np.maximum(-av, .1))
        y = ww * .54 + .38 * np.sin(e * 58) + c(zz)
        S.append(net(tube(np.stack([np.full_like(e, x * .98), y, zz], 1), np.interp(e, [0, .05, .9, 1], [.05, .34, .30, .05]), 6, M["ember"]), 0))
        q = np.linspace(.04, .62, 24)                                       # gorge doree le long du dos
        zz = 17 + 125 * q
        S.append(net(tube(np.stack([np.full_like(q, x * 1.02), c(zz) - 1.2, zz], 1), np.interp(q, [.04, .08, .5, .62], [.05, .26, .22, .03]), 6, M["gold"]), 0))
    L += S
    # Garde : disque a quatre lobes, pointes elfiques
    V = []
    n = 48
    for h, k in ((-.9, .82), (-.55, 1.0), (.55, 1.0), (.9, .82)):
        for i in range(n):
            a = TAU * i / n
            r = 6.1 * (1 + .16 * abs(math.cos(a * 2)) ** 1.6) * k
            V.append((math.cos(a) * r * .72, math.sin(a) * r, 14.6 + h))
    F_ = [(j_ * n + i, j_ * n + (i + 1) % n, (j_ + 1) * n + (i + 1) % n, (j_ + 1) * n + i) for j_ in range(3) for i in range(n)] + [tuple(range(n))[::-1], tuple(range(3 * n, 4 * n))]
    g = mesh("garde", V, F_, M["gold"])
    bpy_normales(g)
    L.append(net(g, 30))
    for s in (1, -1):
        L.append(pointe([(0, s * 4.8, 14.8), (0, s * 9.4, 15.6), (0, s * 13.6, 19.6), (0, s * 13.0, 25.0)], 1.7, .05, "gold", 18, 8, ((1, 0, 0), .55), [.9, 1, .8, .45, .04]))
        L += cabochon((s * .95 * 1.0, 0, 14.6), 1.2, 1.2, "ember", None, (s, 0, 0), .3)
    L.append(place(H.band(2.5, 0, 4.2, .9, "gold", seg=20), (0, 0, 16.4)))
    # Poignee tressee, pommeau, cordon
    zz = np.linspace(-26, 13, 40)
    L.append(net(tube(np.stack([0 * zz, 0 * zz, zz], 1), 1.75, 12, M["nacre"]), 0))
    for d in range(2):
        for s in (1, -1):
            q = np.linspace(-26, 13, 100)
            a = s * q * .62 + d * PI
            L.append(net(tube(np.stack([np.cos(a) * 1.85, np.sin(a) * 1.85, q], 1), .52, 5, M["crim"]), 0))
    L.append(pointe([(0, 0, -25.5), (0, 0, -29), (0, 0, -33)], 2.5, .05, "gold", 12, 8, None, [.8, 1, .85, .5, .03]))
    L += corde([(0, 1.6, -28), (0, 4.8, -33), (0, 4.0, -40)], .42, "crim", n=24)
    L += gland((0, 4.0, -40.5), 8.5, "crim", "gold", 1.15)
    return L


# ------------------------------------------------------------------ Outils des elfes : cheveux longs, petales, manches de cour
def pe(x, y, z):
    return E0 + (x, y, z)


def corsage(k, D, haut, bas, mat, trim, off=.3, ep=.7, arete=0.0, evase=.5, fil=(.55, .34), bord=.7, t="chest", m=80, nv=12, ax=-1.0, lisse=1.6):
    """Plastron ou corset d'un seul tenant ; haut et bas : hauteurs selon l'angle (0 = devant)."""
    TH = np.linspace(-PI, PI, m, endpoint=False)[None]
    w = np.linspace(0, 1, 16)[:, None]
    a, b = haut(TH), bas(TH)
    Z = a + (b - a) * w
    G = enroule(k.vt, D, (0, ax, 80), (0, ax, 150), TH, (Z - 80) / 70, off, 30, lisse, True)
    if arete:
        G[..., 1] -= arete * np.exp(-(TH / .16) ** 2) * np.sin(w * PI) ** .6
    G = G + unit((G - np.stack([0 * Z, 0 * Z + ax, Z], 2)) * (1, 1, 0)) * (evase * w ** 2)[..., None]
    o = tag(coque(G, mat, trim, (0, ax, float((a.mean() + b.mean()) / 2)), ep, bord, .28, .16, -.6, m, nv, True, (1, 1, 0, 0), fil=fil, angle=32), t)
    k.o.append(o)
    return G


def longue(v, cap, c, bout, L, N=13, a0=104, w=2.4, ec=1.0, seed=1, raie=0.0, recul=0.0, onde=1.6, clair=None, base=.0, t="hair", mat="crin", lueur=0.0, larg=(.45, .95, 1, 1, 1, .95, .80, .50, .04), n=32):
    """Longue chevelure : meches du sommet a la nuque, puis chute dans le dos."""
    r = np.random.default_rng(seed)
    T = []
    for lay in range(2):
        M_ = N if not lay else N - 3
        for i in range(M_):
            a = math.radians(a0 + (360 - 2 * a0) * (i + .5 * 0 + (.5 if lay else 0) + .25) / M_)
            s, y = math.sin(a), -math.cos(a)
            q = sur_crane(v, cap, [(raie * .08 + s * .12, -.35 + .5 * max(0, y), 1.05), (s * .62, y * .45, 1.0), (s * .98, y * .95, .30), (s * .92, y * .95, -.45)], base + lay * .5 + r.uniform(-.1, .5), .7 + lay * .7)
            l = L * (1 - .22 * lay) * r.uniform(.90, 1.08) + 9 * abs(s)
            e = onde * math.sin(i * 1.9 + lay)
            P = np.vstack([q, [pe(s * 9.6 * ec, 3.5 + y * 6.0 + recul * .4, -17), pe(s * 11.5 * ec + e, 6.0 + y * 6.0 + recul, -17 - (l - 17) * .38), pe(s * 11.0 * ec - e * 1.4, 8.0 + y * 5.0 + recul * 1.2, -17 - (l - 17) * .72), pe(s * 8.0 * ec + e * 1.8, 8.5 + y * 4.5 + recul * 1.3, -l)]])
            T.append(tag(meche3(P, w * r.uniform(.68, 1.28), np.asarray(c) * r.uniform(.78, 1.28), bout, n, larg, mat=mat, lueur=lueur), t))
    return T


def cadre(v, c, bout, L=(9, 15, 22), raie=1.2, w=1.35, x=7.3, seed=2, ouvert=1.0, mat="crin", lueur=0.0, haut=9.8):
    """Meches qui partent de la raie et encadrent le visage, devant l'oreille."""
    r = np.random.default_rng(seed)
    T = []
    for s in (1, -1):
        for i, l in enumerate(L):
            f = i / max(1, len(L) - 1)
            P = [pe(raie, -5.6 + 2.2 * f, haut + .4 * f), pe(raie + s * (2.4 + .4 * f), -8.4 + 1.6 * f, haut - 2.0 + .8 * f), pe(s * (5.4 + .5 * f) + raie * .3, -8.3 + 1.6 * f, 4.6 + 1.2 * f), pe(s * (x + .5 * f) * ouvert, -6.8 + 1.5 * f, -.6), pe(s * (x + .2 + .7 * f), -6.6 + 1.0 * f, -l * .55), pe(s * (x - .5 + 1.3 * f), -7.8 + .6 * f, -l)]
            T.append(tag(meche3(P, w * r.uniform(.9, 1.15), np.asarray(c) * r.uniform(.9, 1.2), bout, 26, (.45, .9, 1, 1, .85, .5, .04), mat=mat, lueur=lueur), "hair"))
    return T


def feuillage(S, axe, haut, L, R, mat, trim, ouv=PI, centre=(1, 0, 0), courbe=.18, creux=.22, t=None, ep=.26, bord=.32, mats_=None, reg=None):
    """Petales, feuilles ou plumes en ecailles autour d'un pole ; L = [(angle au pole, nombre, longueur, largeur, ecart)]."""
    n = unit(axe)
    e = unit(np.asarray(centre, float) - n * (np.asarray(centre, float) @ n))
    g = np.cross(n, e)
    out = []
    for i, (ph, N, l, w, dr) in enumerate(L):
        for q in range(N):
            a = ouv * ((q + .5) / N * 2 - 1)
            e_ = e * math.cos(a) + g * math.sin(a)
            nm = n * math.cos(ph) + e_ * math.sin(ph)
            c = np.asarray(S, float) + nm * (R + dr)
            d = e_ * math.cos(ph) - n * math.sin(ph)
            m = mats_[(i + q) % len(mats_)] if mats_ else mat
            out.append(petale(c, d + nm * haut, nm, l * (reg(a) if reg else 1), w, m, trim, courbe, ep, creux, 9, 7, bord, t))
    return out


def ecailles_cape(f, nr, nc, L, w, mats_, trim, t="cape", wave=None, courbe=.10, creux=.18, ep=.26, bord=.34, dehors=(0, -20, 100)):
    """Cape de feuilles ou de plumes : petales poses en quinconce sur la surface f(u, v)."""
    out = []
    for i in range(nr):
        N = nc + (i % 2)
        for q in range(N):
            u = (q + .5) / N
            v = i / nr
            P = lambda a, b: np.array([float(x) for x in f(np.array(a), np.array(b))])
            c = P(u, v)
            d = unit(P(u, min(1, v + .06)) - P(u, max(0, v - .02)))
            du = P(min(1, u + .02), v) - P(max(0, u - .02), v)
            nm = unit(np.cross(du, d))
            if nm @ (c - np.asarray(dehors, float)) < 0:
                nm = -nm
            l = L * (1 + .28 * i / nr)
            q_ = petale(c + nm * (.6 + .35 * (nr - i)), d, nm, l, w * (1 + .25 * i / nr), mats_[(i * 2 + q * 3) % len(mats_)], trim, courbe, ep, creux, 9, 7, bord)
            out.append(tag(q_, t, wave) if wave else tag(q_, t))
    return out


def poutre(P, W, H_, mat, haut=(0, 0, 1), expo=5.0, seg=16, n=None, angle=32):
    """Piece longue a section rectangulaire adoucie : W = demi-largeurs, H_ = demi-hauteurs le long du trajet."""
    P = np.asarray(P, float)
    n = n or (len(P) if len(P) > 6 else 24)
    P = spline(P, n) if len(P) > 2 else np.linspace(P[0], P[1], n)
    k = np.linspace(0, 1, n)
    W, H_ = (np.interp(k, np.linspace(0, 1, len(q)), q) for q in (np.atleast_1d(W), np.atleast_1d(H_)))
    T = unit(np.gradient(P, axis=0))
    U = np.tile(np.asarray(haut, float), (n, 1))
    U = unit(U - T * (U * T).sum(1)[:, None])
    S = np.cross(T, U)
    a = np.linspace(0, TAU, seg, endpoint=False) + PI / seg
    c, s = np.cos(a), np.sin(a)
    x, y = np.sign(c) * np.abs(c) ** (2 / expo), np.sign(s) * np.abs(s) ** (2 / expo)
    V = (P[:, None] + S[:, None] * (W[:, None] * x)[..., None] + U[:, None] * (H_[:, None] * y)[..., None]).reshape(-1, 3)
    F = [(i * seg + q, i * seg + (q + 1) % seg, (i + 1) * seg + (q + 1) % seg, (i + 1) * seg + q) for i in range(n - 1) for q in range(seg)] + [tuple(range(seg))[::-1], tuple(range((n - 1) * seg, n * seg))]
    o = mesh("poutre", V, F, M[mat])
    bpy_normales(o)
    return net(o, angle)


def manche_cour(k, mat, trim, doublure, r=(6.0, 7.5, 10.5, 15.0), chute=22, t=(-.42, 1.18), plis=5, creux=.8, bord=1.3, fil=(.5, .35), seed=3, cotes="lr"):
    """Grande manche de cour : etroite au coude, ouverte au poignet, elle pend sous l'avant-bras."""
    a, b = k.b, k.c
    q = fourreau(a, b, t, (np.linspace(t[0], t[1], len(r)), r), mat, trim, plis, creux, 22, 48, .35, bord, (0, 1), seed=seed, dos=True, chute=lambda x: chute * sstep(t[0] + .25, t[1], x) ** 1.3, nv=16, dehors=(a + b) / 2)
    k.membre(q, "lowerarm_l", cotes)


# ------------------------------------------------------------------ 1 : Sylve, chasseresse au masque de renard
def masque_renard():
    """Masque de renard porte sur le cote : porcelaine, traits rouges, yeux fendus."""
    v = Vol((-7, -8, -7), (7, 4, 11), .22)
    a = v.new()
    a.add(ell((0, .4, 0), (4.6, 3.4, 4.9)))
    a.add(limb([(0, -1.6, -.6), (0, -4.2, -2.4), (0, -5.6, -3.1)], [2.7, 1.5, .8]), 1.8)
    a.add(mir(limb([(2.6, .4, 3.4), (3.7, .6, 6.6), (4.1, .9, 9.4)], [1.7, 1.15, .1], None, ((.1, 1, 0), .5))), .9)
    a.sub(mir(limb([(2.8, -.5, 4.2), (3.7, -.2, 6.4), (4.0, .3, 8.2)], [.9, .6, .05], None, ((.1, 1, 0), .6))), .3)
    D = smax(a.D, -(a.D + .55), .1)
    D = smax(D, B(v, v.Y - .9), .15).astype(np.float32)
    for s in (1, -1):
        D = smax(D, -v.full(limb([(s * 1.0, -2.6, .2), (s * 2.1, -2.7, .65), (s * 3.4, -1.8, 1.7)], [.10, .42, .06], None, ((0, 1, 0), 6.0))), .08).astype(np.float32)
    L = [net(v.mesh(D, M["nacre"], 4200), 0)]

    def trait(P, r, mat, s_=(1, -1)):
        for s in s_:
            Q = v.onto(a.D, spline([(s * x, 0, z) for x, z in P], 12), (0, -1, 0), .03)
            L.append(pointe(Q, r, .02, mat, 12, 6, ((0, 1, 0), .35), [.1, 1, .8, .05]))
    trait([(.9, .75), (2.1, 1.35), (3.9, 2.7)], .24, "rlaque")
    trait([(1.6, -1.6), (2.9, -1.3), (4.0, -.2)], .30, "rlaque")
    trait([(1.9, -2.4), (2.9, -2.3), (3.7, -1.5)], .20, "rlaque")
    trait([(0, 1.4), (.02, 2.8), (0, 4.4)], .42, "rlaque", (1,))
    trait([(.8, 2.6), (1.1, 3.5), (1.0, 4.4)], .22, "gold")
    L.append(net(H.blob((0, -6.2, -2.9), (.55, .45, .45), "noir", sub=2), 0))
    return L


def champion1():
    reset()
    rig("Quinn")
    mats3(vert=((.022, .090, .052), dict(soie=1)), mousse=((.050, .125, .040), dict(soie=1)), nuit=((.014, .030, .026), dict(soie=1)), creme=((.420, .350, .250), dict(soie=1, lo=.65, hi=1.35)), rlaque=((.260, .022, .020), dict(laque=1)), feuille=((.300, .950, .260), dict(glow=1)), automne=((.330, .120, .025), dict(soie=1)))
    brode("vert", "feuilles", 6.5, (.46, .33, .10), (1.6, 9), .7, .8, 4.0)
    teint = (.620, .385, .285)
    v, T = tete3(True, teint, (.08, .46, .16), (.430, .125, .100), (.150, .070, .030), (.150, .046, .018), 8.2, taches=90, joues=1.25,
                 marques=[([(0, 5.6), (0, 4.4), (0, 3.4)], [.02, .22, .02], (.10, .30, .14), .9, False), ([(.7, 5.0), (.85, 4.3), (.7, 3.7)], [.02, .12, .02], (.10, .30, .14), .85, True)])
    roux, clair = np.array((.310, .070, .018)), np.array((.640, .235, .070))
    T.append(tag(crane_cheveux(v, roux * 1.05, 6.8, 1.6, -7.4, .9, .1, 5), "head"))
    cap = v.nu - 1.2
    T += longue(v, cap, roux, clair, 36, 12, 106, 2.3, .90, 3, .8, 2.6, 1.6, larg=(.45, .95, 1, 1, .95, .85, .65, .35, .04))
    T += cadre(v, roux * 1.1, clair, (7, 12, 19), 1.4, 1.45, 7.5, 5)
    for s, P in ((1, [(1.4, -6.6, 9.4), (3.2, -9.0, 7.6), (4.0, -9.3, 5.2), (3.2, -9.0, 2.6)]), (1, [(1.4, -6.2, 9.8), (4.8, -8.4, 7.8), (6.2, -7.9, 5.0), (6.3, -7.2, 1.8)]), (-1, [(1.0, -6.6, 9.4), (-1.4, -9.1, 7.8), (-2.8, -9.4, 5.4), (-2.2, -9.2, 3.0)]), (-1, [(1.0, -6.2, 9.8), (-3.2, -8.8, 8.0), (-5.4, -8.4, 5.4), (-5.2, -8.0, 2.4)])):
        T.append(tag(meche3([pe(*q) for q in P], 1.25, roux * 1.15, clair, 20, (.4, .95, 1, .8, .45, .04)), "head"))
    # Tresse epaisse ramenee sur l'epaule gauche
    A = spline([pe(6.4, 3.4, -6), pe(9.2, -2.0, -12), pe(10.0, -9.5, -20), pe(9.4, -13.6, -31), pe(8.6, -14.6, -44)], 40)
    q = np.linspace(0, 1, 40)
    for d in range(3):
        a = q * 4.4 * TAU + d * TAU / 3
        w = np.interp(q, [0, .2, .85, 1], [.8, 1, .85, .6])
        T.append(tag(meche3(A + np.stack([np.cos(a) * 1.35 * w, np.sin(a) * .85 * w, 0 * a], 1), 1.75, roux * (.9 + .16 * d), clair * .8, 56, (.8, 1, 1, 1, .95, .85, .6), .62, axe=(9.4, -7, 999)), "chest"))
    e = A[-1]
    T.append(tag(net(tube([e + (0, 0, 1.6), e + (0, 0, .8), e - (0, 0, .8), e - (0, 0, 1.6)], [1.5, 1.9, 1.9, 1.5], 16, M["gold"]), 30), "chest"))
    for i in range(4):
        T.append(tag(meche3([e, e + (.8 * math.cos(i * 1.6), .6 * math.sin(i * 1.6), -4), e + (.5 * math.cos(i), -.3, -9 - i % 2)], 1.2, roux, clair, 12, (.5, 1, .9, .5, .04), axe=(9.4, -7, 999)), "chest"))
    for z in (-13, -24, -36):
        p_ = A[int(np.argmin(np.abs(A[:, 2] - E0[2] - z)))]
        T.append(tag(net(tube([p_ + (0, .1, .9), p_, p_ - (0, .1, .9)], [2.0, 2.3, 2.0], 16, M["gold"]), 30), "chest"))
    for i, (dx, rz) in enumerate(((0, 0), (1.2, 26), (-1.0, -24))):          # feuilles d'or au-dessus de l'oreille gauche
        T.append(petale(pe(7.0, -2.0 + i * .8, 6.2 - i * .4), unit((.55 + dx * .1, .55 + dx * .35, .75 - abs(dx) * .3)), (.9, -.4, .2), 6.4 - i, 1.5, "gold", None, .15, .22, .2, 10, 7, t="head"))
    # Masque de renard, incline sur la tempe droite
    for q_ in masque_renard():
        setV(q_, getV(q_) * 1.05)
        T.append(tag(place(q_, tuple(pe(-7.6, -2.6, 6.8)), (-14, -26, -62)), "head"))
    for q_ in corde([pe(-7.0, 1.2, 5.6), pe(-2, 10.4, 5.4), pe(6.2, 5.4, 5.6), pe(7.6, -3.2, 6.4)], .34, "rlaque", n=40):
        T.append(tag(q_, "head"))
    T += [tag(x, "head") for x in gland(pe(-8.6, 1.8, 2.8), 7, "rlaque", "gold", .9)]
    log("tete")

    o = []
    k = Corps(o)
    k.base("creme", "nuit", "creme", .35)
    tv, D = k.vt, k.T
    corsage(k, D, lambda a: 141.5 - 12.0 * np.exp(-((np.abs(a) - 1.5) / .55) ** 2) - 9.0 * np.exp(-(a / .42) ** 2) + 3 * (np.abs(a) > 2.2), lambda a: 100.0 + 0 * a, "vert", "gold", .55, .45, 0, .2, None, .5, lisse=.7)
    o += col_croise(k, tv, D, "creme", "gold", (149.5, 121), 2.6, .9)
    corsage(k, D, lambda a: 121.5 - 3.6 * np.exp(-(a / .28) ** 2) + 3.2 * np.exp(-((np.abs(a) - .62) / .34) ** 2), lambda a: 101.0 - 5.0 * np.exp(-(a / .34) ** 2), "cuir", "gold", .9, .75, .5, .5, (.6, .34), .65, "belly")
    for z in (105.5, 110.0, 114.5):                                         # lacage de cuir devant
        for s in (1, -1):
            P = tv.onto(D, [(s * 1.9, 0, z + 1.4), (0, 0, z)], (0, -1, 0), 2.1)
            o.append(tag(net(tube([P[0], (P[0] + P[1]) / 2 + (0, -.2, 0), P[1]], [.34] * 3, 6, M["corde"]), 0), "belly"))
            o += [tag(q, "belly") for q in cabochon(tv.onto(D, [(s * 2.3, 0, z + 1.5)], (0, -1, 0), 1.9)[0], .55, .55, "gold", None, (0, -1, 0), .4)]
    # Tunique a pans de feuilles
    o.append(jupe([(13.0, 101), (15.2, 96), (18.6, 86), (22.0, 74), (24.2, 64)], 8, 1.2, "vert", "gold", 1.5, 0, seed=2, m=100, nv=12, nu=72, doublure="creme", ourlet=lambda a: -5.5 * cusp(a * 6, .7) + 3, fil=(.5, .32)))
    for i, a in enumerate((-.44, .44, 0)):
        c0 = np.array((math.sin(a) * 14.6, -1.5 - math.cos(a) * 12.6, 100.5))
        d_ = unit((math.sin(a) * .28, -math.cos(a) * .24, -1))
        for j_, (l, w, m_) in enumerate(((34 - 5 * (i < 2), 4.4, "mousse"), (24 - 4 * (i < 2), 3.5, "vert"))):
            q_ = petale(c0 + (0, -.5 * j_ - .4 * (i == 2), 0), d_, (math.sin(a), -math.cos(a), 0), l, w, m_, "gold", .06, .3, .16, 14, 9, .45)
            o.append(tag(q_, "skirt", lambda P: .3 * np.clip((100 - P[:, 2]) / 36, 0, 1)))
    obi(k, 100.2, 1.9, "cuir", "gold", 1.9, .8)
    o += [tag(q, "pelvis") for q in cabochon(tv.onto(D, [(0, 0, 100.2)], (0, -1, 0), 3.0)[0], 1.9, 1.9, "feuille", "gold", (0, -1, 0), .7, seg=.55)]
    for s in (1, -1):
        for j_ in range(2):
            o.append(petale(tv.onto(D, [(s * 2.2, 0, 100.4)], (0, -1, 0), 3.0)[0], (s, -.02, .30 - .6 * j_), (0, -1, 0), 6.5, 1.25, "gold", None, .12, .24, .15, 9, 7, t="pelvis"))
    # Jambes : cuissardes, greves en feuille
    F = chausse(k, "cuir", "sombre", 47, pointe_=1.05)
    jambiere(k, F, "vert", "gold", 14, 46, 1.25, .9, .9, 8.0, .6, fil=None)
    sangles_nettes(k, F, (13, 25, 37), "sombre", "gold", .8)
    # Bras
    k.membre(fourreau(k.b, k.a, (-.10, .95), ([-.10, .04, .30, .6, .95], [4.6, 5.7, 6.4, 6.1, 5.7]), "creme", None, 7, .85, 20, 56, fronce=((.02, .10, 55, .4),), seed=5, nv=14))
    lames_bras(k, "cuir", "gold", .05, .92, 2, .6, 2.1, pt=2.4, fil=(.5, .3))
    main_nue(o, teint, .82, "souple", "poing")
    # Epaule gauche : trois rangs de feuilles ; droite : plus legere
    S = k.a + (.6, 0, .8)
    for cote, L in (("l", ((.36, 5, 11, 3.6, .9), (.78, 7, 11, 3.6, .5), (1.18, 9, 11, 3.4, 0))), ("r", ((.45, 5, 10, 3.4, .6), (.92, 7, 10, 3.3, 0)))):
        for q_ in reversed(feuillage(S, (.70, .05, .72), .04, L, 7.0, "vert", "gold", PI * .94, (1, 0, -.4), .20, .24, "pad_l", mats_=("vert", "mousse", "vert"))):
            k.membre(q_, "pad_l", cote)
    # Cape courte de feuilles
    f = lambda u, v_: ((u * 2 - 1) * (17 + 14 * v_), 10.5 + 15 * v_ ** 1.1 - 10 * np.abs(u * 2 - 1) ** 2.2 * (1 - .5 * v_), 149 - 58 * v_ - 4 * (u * 2 - 1) ** 2)
    o.append(pan(lambda u, v_: tuple(np.asarray(q_) - (0, .8 * (i_ == 1), 0)[i_] for i_, q_ in enumerate(f(u, v_ * 1.05))), "nuit", None, 16, 21, .3, .4, (0, -20, 100), "cape", lambda P: np.clip((149 - P[:, 2]) / 70, 0, 1) ** 1.3))
    o += ecailles_cape(f, 6, 7, 16, 4.0, ("vert", "mousse", "vert", "automne", "mousse"), "gold", wave=lambda P: np.clip((149 - P[:, 2]) / 70, 0, 1) ** 1.3)
    o.append(col_montant(145.5, 151.5, 10.5, 8.6, "vert", "gold", 1.2, 1.5, h=lambda u: 2.5 * np.sin(PI * u), doublure="creme"))
    # Queue de renard
    C = spline([(0, 8.5, 98), (3, 20, 93), (9, 34, 82), (13, 48, 84), (12, 57, 98), (8, 58, 112)], 40)
    Tg = unit(np.gradient(C, axis=0))
    r = np.random.default_rng(6)
    creme = np.array((.62, .52, .40))
    for i in range(10):
        t0 = i / 10 * .86
        for j_ in range(8):
            a = TAU * (j_ + .5 * (i % 2)) / 8
            idx = int(t0 * 39)
            d = Tg[idx]
            u_ = unit(np.cross(d, (1, .2, .1)))
            w_ = np.cross(d, u_)
            e_ = u_ * math.cos(a) + w_ * math.sin(a)
            R0 = np.interp(t0, [0, .15, .55, .86], [1.0, 4.0, 6.6, 4.2])
            P = []
            for z_, h_ in ((0, .55), (.08, 1.0), (.17, 1.12), (.27, .62)):
                i2 = min(39, int((t0 + z_) * 39))
                P.append(C[i2] + e_ * R0 * h_ + (Tg[-1] * 22 * max(0, t0 + z_ - 1)))
            bl = float(sstep(.52, .74, t0 + .1))
            o.append(tag(meche3(P, 2.7 * np.interp(t0, [0, .3, 1], [.7, 1, .9]), (roux * 1.05 * r.uniform(.85, 1.2)) * (1 - bl) + creme * bl, clair * (1 - bl) + np.array((.80, .72, .60)) * bl, 9, (.5, 1, 1, .7, .04), .34, dehors=e_), "cape", .45 * t0))
    # Carquois a la hanche droite
    A0, B0 = np.array((-15.5, 6, 104.0)), np.array((-20.0, 13, 74))
    d = unit(A0 - B0)
    qv = [poutre([B0, (A0 + B0) / 2, A0], [2.6, 3.2, 3.8], [2.6, 3.2, 3.8], "cuir", (1, 0, 0), 2.4, 18)]
    for t_ in (.03, .5, .97):
        c_ = B0 + (A0 - B0) * t_
        qv.append(poutre([c_ - d * 1.0, c_ + d * 1.0], [3.1 + 1.0 * t_], [3.1 + 1.0 * t_], "gold", (1, 0, 0), 2.4, 18, 4))
    for i in range(7):
        a = i * TAU / 7
        c_ = A0 + np.array((math.cos(a) * 2.1, math.sin(a) * 2.0, 0))
        qv += [net(tube([c_ - d * 3, c_ + d * (7 + i % 3)], [.32, .32], 6, M["bois"]), 0)]
        for b_ in range(3):
            qv.append(petale(c_ + d * (2.0 + i % 3), d, (math.cos(a + b_ * 2.1), math.sin(a + b_ * 2.1), .1), 6.5, 1.0, "creme" if i % 3 else "vert", None, .05, .12, .0, 5, 5))
    o += [tag(q_, "pelvis", .05) for q_ in qv]
    o += [to_hand(q_, -1) for q_ in arbalete3()]
    log("corps")
    return o, T


def arbalete3():
    """Arbalete elfique : fut sculpte, branches en ramure, corde et trait de lumiere."""
    L = [poutre([(0, -41, 1.4), (0, -20, 1.2), (0, 2, .2), (0, 12, -2.6), (0, 22, -4.4), (0, 30, -4.6)], [1.5, 1.9, 2.1, 1.6, 1.9, 1.7], [2.0, 2.5, 3.0, 2.1, 3.4, 5.2], "bois", n=30),
         poutre([(0, 28.5, -4.6), (0, 31.0, -4.6)], [2.0], [5.6], "gold", n=4),
         poutre([(0, -40, 3.9), (0, 3, 3.2)], [1.1], [.45], "gold", n=6)]
    L += [poutre([(0, 1.0, 0), (0, 2.4, -6), (0, 1.8, -12.5)], [1.5, 1.4, 1.7], [1.9, 1.6, 2.0], "cuir", (0, 1, 0), 3), poutre([(0, 1.8, -12), (0, 1.8, -14)], [2.0], [2.3], "gold", (0, 1, 0), 3, n=4)]
    L.append(net(tube(spline([(0, -5.5, -2), (0, -8.0, -5.5), (0, -5.0, -8.6), (0, 1.0, -8.0)], 14), .48, 8, M["gold"]), 0))
    for y, w in ((-36, 2.5), (-14, 2.7), (3, 2.9)):
        L.append(poutre([(0, y - 1.4, 1.2 - (y > 0) * .8), (0, y + 1.4, 1.2 - (y > 0) * .8)], [w], [w + .8], "gold", n=4))
    for s in (1, -1):
        K = [(s * 1.5, -37, 1.6), (s * 10, -41.0, 2.4), (s * 21, -38.5, 3.2), (s * 31, -30, 3.8), (s * 37, -19, 4.4), (s * 41, -17.5, 5.4)]
        L.append(pointe(K, 2.3, .05, "bois", 36, 10, ((0, .3, 1), .62), [1.1, 1.15, 1.0, .85, .62, .42, .04]))
        L.append(pointe([(s * 2, -39.2, 1.6), (s * 10, -43.0, 2.4), (s * 20, -41.4, 3.2), (s * 29, -34.5, 3.6)], .95, .05, "gold", 26, 8, None, [.8, 1, .8, .5, .04]))
        for x, y, dx, dy, l in ((9, -42, .55, -1, 9), (18, -41.5, .8, -.8, 10), (27, -35.5, 1, -.45, 9), (34, -25.5, 1, -.1, 7)):          # feuilles de la ramure
            L.append(petale((s * x, y, 2.8), (s * dx, dy, .12), (0, 0, 1), l, l * .19, "gold", None, .10, .3, .12, 9, 7))
        L.append(net(tube(spline([(s * 36.6, -19.5, 4.3), (s * 18, -9, 4.4), (0, -2.6, 4.6)], 12), .26, 6, M["feuille"]), 0))
        L += cabochon((s * 2.3, -14, 1.2), 1.1, 1.1, "feuille", None, (s, 0, 0), .5)
        L.append(petale((s * 1.7, 14, -3.0), (0, 1, -.12), (s, 0, 0), 11, 2.0, "gold", None, .04, .25, .05, 9, 7))
    L += [net(tube([(0, -3, 5.0), (0, -45, 5.0)], [.42, .42], 8, M["feuille"]), 0), pointe([(0, -44, 5.0), (0, -48, 5.0), (0, -54, 5.0)], 1.5, .03, "feuille", 10, 6, ((0, 0, 1), .5), [.3, 1, .6, .03])]
    return L

# ------------------------------------------------------------------ 2 : Ignara, pretresse du phenix
def plume_or(c, d, haut, L, w, mats_, trim="gold", oeil="feu", courbe=.2, t=None, wave=None):
    """Grande plume de phenix : palme, seconde palme plus claire, oeil de braise."""
    c, d, h = np.asarray(c, float), unit(d), unit(haut)
    h = unit(h - d * (h @ d))
    L_ = [petale(c, d, h, L, w, mats_[0], trim, courbe, .28, .20, 14, 9, .38), petale(c + h * .45, d, h, L * .66, w * .60, mats_[1], trim, courbe * .66, .24, .20, 10, 7, .26)]
    if oeil:
        q = c + d * L * .74 + h * (L * courbe * .74 ** 2 + .3)
        n = unit(h - d * courbe * 1.4)
        L_ += cabochon(q, w * .34, w * .52, oeil, trim, n, .5, 18, .22)
    return [tag(q, t, wave) if wave else tag(q, t) for q in L_] if t else L_


def champion2():
    reset()
    rig("Quinn")
    mats3(rouge=((.330, .022, .016), dict(soie=1)), prune=((.075, .012, .026), dict(soie=1)), orange=((.520, .115, .018), dict(soie=1)), creme=((.560, .400, .240), dict(soie=1, lo=.65, hi=1.3)), rlaque=((.200, .012, .014), dict(laque=1)), feu=((1.0, .34, .030), dict(glow=1, lo=.6, hi=1.8)))
    brode("rouge", "nuages", 11.0, (.72, .42, .10), (2.4, 24), .75, .9, 9.0)
    brode("prune", "ecailles", 4.6, (.55, .27, .07), None, .7, .60)
    teint = (.560, .320, .215)
    v, T = tete3(True, teint, (.95, .36, .03), (.420, .040, .038), (.300, .040, .020), (.050, .014, .012), 7.4, joues=.9, trait_=1.15,
                 marques=[([(0, 6.0), (.05, 5.0), (0, 3.7)], [.02, .26, .03], (.62, .05, .02), .95, False), ([(.55, 5.5), (.95, 4.7), (.55, 3.9)], [.02, .15, .02], (.90, .42, .08), .95, True), ([(3.2, -1.75), (3.2, -1.80)], [.13, .13], (.90, .45, .10), .95, True), ([(4.0, -1.60), (4.0, -1.65)], [.10, .10], (.90, .45, .10), .95, True), ([(2.45, -1.65), (2.45, -1.70)], [.08, .08], (.90, .45, .10), .95, True)])
    brun, feu = np.array((.110, .016, .012)), np.array((1.0, .34, .04))
    T.append(tag(crane_cheveux(v, brun * 1.2, 7.0, 1.8, -7.4, .9, 0, 5), "head"))
    cap = v.nu - 1.2
    T += longue(v, cap, brun, feu, 66, 13, 104, 2.6, 1.05, 5, 0, 4.0, 3.2, mat="crin_l", lueur=.75, n=34)
    T += cadre(v, brun * 1.3, feu, (10, 20), .0, 1.35, 7.5, 5, mat="crin_l", lueur=.6)
    r = np.random.default_rng(3)
    for i in range(9):                                                      # cheveux releves vers le chignon
        x = -.80 + 1.6 * i / 8
        T.append(tag(meche3(sur_crane(v, cap, [(x * .95, -.95 + .4 * x * x, .55 - .2 * abs(x)), (x * .90, -.50, .95), (x * .55, .05, 1.15), (x * .15, .35, 1.12)], -.1, 1.0), 1.9, brun * r.uniform(1, 1.7), None, 20, (.5, .95, 1, .95, .8, .6, .4)), "head"))
    q0 = pe(0, 4.5, 11.6)
    for i in range(7):                                                      # chignon en coques
        a = i / 7 * TAU
        T.append(tag(meche3([q0 + (0, 0, -1.5), q0 + (4.4 * math.cos(a), 3.4 * math.sin(a), .8), q0 + (3.4 * math.cos(a + .5), 2.8 * math.sin(a + .5), 4.2), q0 + (0, 0, 4.4)], 2.3, brun * r.uniform(1, 1.6), None, 16, (.5, 1, 1, .8, .3), dehors=(math.cos(a), math.sin(a), .5)), "head"))
    # Couronne du phenix : eventail de plumes, oiseau, pendants
    for i in range(9):
        a = (i - 4) / 4 * 1.22
        L = 19.5 - 6.0 * abs(i - 4) / 4 + 1.5 * (i % 2)
        T += plume_or(q0 + (math.sin(a) * 3.8, 1.6, .5 + math.cos(a) * 1.4), (math.sin(a), .30, math.cos(a)), (0, -1, .3), L, 1.75, ("rlaque", "gold"), "gold", "feu", -.10, "head")
    G = pe(0, -9.6, 7.2)
    for s in (1, -1):                                                       # ailes d'or posees sur le front
        for i, (l, w, z) in enumerate(((12.5, 1.5, .26), (10.5, 1.35, -.02), (8.0, 1.15, -.28))):
            T.append(petale(G + (s * .8, -.7 + .1 * i, .5 - i * .4), (s, .46, z), (s * .2, -1, .3), l, w, "gold", None, -.34, .26, .2, 12, 7, t="head"))
        L_ = pe(s * 8.0, -3.2, 5.6)
        for i, (dx, l) in enumerate(((0, 11), (1.3, 8), (-1.3, 8))):
            T.append(tag(net(tube([L_ + (dx * .4, dx * .7, 0), L_ + (dx * .5, dx * .8, -l * .5), L_ + (dx * .5, dx * .8, -l)], [.13] * 3, 5, M["gold"]), 0), "head"))
            T += [tag(x, "head") for x in cabochon(L_ + (dx * .5, dx * .8, -l - .5), .5, .8, "feu", None, (s, -.4, 0), .5)]
    T.append(tag(pointe([G + (0, .8, -1.6), G + (0, -1.4, .4), G + (0, -2.2, 3.2), G + (0, -4.0, 4.6)], 1.25, .04, "gold", 18, 9, None, [.6, 1.1, .8, .7, .04]), "head"))
    T += [tag(x, "head") for x in cabochon(G + (0, -1.25, -.6), 1.0, 1.35, "feu", "gold", (0, -1, .1), .6, seg=.35)]
    for i in range(3):
        T.append(petale(G + (0, -1.6, 3.2), (.35 * (i - 1), .9, .8), (0, -.6, .8), 4.6, .6, "gold", None, .3, .2, .1, 8, 5, t="head"))
    log("tete")

    o = []
    k = Corps(o)
    k.base("prune", "prune", "prune", .3)
    tv, D = k.vt, k.T
    corsage(k, D, lambda a: 142.5 - 12.5 * np.exp(-((np.abs(a) - 1.5) / .55) ** 2) - 7.0 * np.exp(-(a / .40) ** 2), lambda a: 100.0 + 0 * a, "rouge", "gold", .55, .5, 0, .2, None, .6, lisse=.7)
    o += col_croise(k, tv, D, "creme", "gold", (150, 119), 2.9, 1.1)
    # Plastron du soleil : gorge d'or en flammes
    corsage(k, D, lambda a: 123.5 - 3.4 * np.exp(-(a / .22) ** 2) + 5.0 * np.exp(-((np.abs(a) - .60) / .30) ** 2), lambda a: 112.0 - 7.0 * np.exp(-(a / .30) ** 2), "rlaque", "gold", 1.1, .7, .6, .4, (.55, .34), .7, "belly", lisse=.9)
    P = tv.onto(D, [(0, 0, 117.0)], (0, -1, 0), 2.6)[0]
    o += [tag(q, "belly") for q in cabochon(P, 1.7, 2.4, "feu", "gold", (0, -1, .05), .8, seg=.55)]
    for s in (1, -1):
        for L_, r0 in (([(1.8, 118.4), (4.4, 121.4), (7.8, 122.6), (10.6, 127.0)], .62), ([(1.9, 116.4), (4.8, 116.0), (7.8, 114.6), (10.4, 116.6)], .52)):
            o.append(tag(pointe(tv.onto(D, spline([(s * x, 0, z) for x, z in L_], 12), (0, -1, 0), 1.9), r0, .04, "gold", 16, 8, None, [.6, 1, .8, .5, .04]), "belly"))
    # Robe a trois etages, fendue devant
    o.append(jupe([(13.0, 101), (15.0, 95), (19.5, 78), (25.5, 48), (32.5, 9)], 9, 2.3, "prune", "gold", 1.6, .55, seed=6, m=120, nv=14, nu=84, y=-1.2))
    o.append(jupe([(13.5, 101.5), (15.8, 95), (20.8, 78), (27.4, 50), (35.0, 16)], 8, 2.4, "rouge", "gold", 2.0, 1.35, seed=2, m=120, nv=15, nu=84, y=-1.2, fil=(.7, .42), doublure="orange", ourlet=lambda a: -5 * np.cos(a)))
    o.append(jupe([(14.0, 102), (16.6, 96), (21.4, 84), (25.0, 70)], 7, 1.7, "orange", "gold", 1.4, 1.9, seed=8, m=100, nv=11, nu=70, y=-1.2, fil=(.5, .32), ourlet=lambda a: -8 * cusp(a * 5, .7) + 3))
    obi(k, 101.5, 4.0, "prune", "gold", 1.5, .9)
    obi(k, 101.5, 1.1, "orange", None, 2.6, .5)
    P = tv.onto(D, [(0, 0, 101.5)], (0, -1, 0), 3.4)[0]
    o += [tag(q, "pelvis") for q in cabochon(P, 2.6, 2.6, "feu", "gold", (0, -1, 0), .9, seg=.75)]
    f = lambda u, w: ((u * 2 - 1) * (4.4 + 2.6 * w), -15.6 - 2.2 * np.clip(w * 7, 0, 1) - 15.0 * w ** .95 - .9 * (1 - (u * 2 - 1) ** 2) + .5 * np.sin(w * 7), 98 - 74 * w - 7 * ogive(u) * w ** 4)
    o.append(pan(f, "rouge", "gold", None and 0 or 26, 13, .4, .8, (0, 40, 80), "skirt", .35, (0, 1, 1, 1), "orange", (.5, .32)))
    for i, z in enumerate((.16, .33, .50, .67)):
        y = -17.8 - 15.0 * z ** .95 - 1.3
        o += [tag(q, "skirt", .1 + .06 * i) for q in cabochon((0, y, 98 - 74 * z), 1.5 - .1 * i, 2.2 - .15 * i, "feu" if i % 2 == 0 else "rlaque", "gold", (0, -1, .18), .5, seg=.35)]
    chausse(k, "rlaque", "sombre", 30)
    # Grandes manches et bracelets
    k.membre(fourreau(k.b, k.a, (-.05, .95), ([-.05, .3, .6, .95], [6.2, 6.9, 6.6, 6.2]), "rouge", None, 5, .5, 16, 40, seed=5, nv=12))
    manche_cour(k, "rouge", "gold", "orange", (6.2, 7.6, 11.0, 15.5), 25)
    manche_cour(k, "prune", None, "prune", (5.4, 6.2, 8.4, 11.0), 14, (-.3, 1.10), seed=7, bord=.6, fil=None)
    main_nue(o, teint, .81, "souple", "poing")
    # Epaules : ailes du phenix, dressees
    S = k.a + (.2, 0, 1.0)
    for q_ in reversed(feuillage(S, (.66, .05, .75), .05, ((.40, 5, 11, 3.0, .9), (.80, 7, 11.5, 3.0, .5), (1.20, 9, 11.5, 2.9, 0)), 7.4, "rouge", "gold", PI * .94, (1, 0, -.4), .16, .22, "pad_l", mats_=("rlaque", "gold", "rlaque"))):
        k.membre(q_, "pad_l")
    for i, (y, l, z) in enumerate(((-6.5, 17, .50), (-2.8, 22, .78), (1.4, 25, .98), (5.4, 21, .92), (8.8, 16, .70))):
        for q_ in plume_or(S + (1.5, y, 7.0 - abs(y - 1) * .25), (.86, y * .055, z), (-.4, -.15, .9), l, 2.2, ("rlaque", "gold"), "gold", "feu", .24):
            k.membre(q_, "pad_l")
    # Col en eventail
    o.append(col_montant(146, 163, 9.4, 18.5, "rouge", "gold", 1.6, 2.1, .95, .6, .8, "chest", lambda u: 5.0 * np.sin(PI * u) ** .7 + 1.6 * np.abs(np.sin(u * PI * 7)), 60, "orange", 1.5))
    # Traine : plumes de queue
    for i, a in enumerate((0, .42, -.42, .82, -.82)):
        L = 1 - .14 * abs(a)
        x, s = math.sin(a), abs(a)
        P = [(x * 6, 11.5 - s * 2, 101), (x * 15, 19 - s * 3, 84), (x * 27, 28 - s * 4, 52), (x * 38, 39 - s * 5, 24), (x * 44, 52 - s * 6, 13 + s * 4)]
        o.append(ruban(P, 3.6 * L, "rouge" if i % 2 == 0 else "orange", "gold", (math.cos(a), math.sin(a), 0), "cape", .8, .35, .5, 34, [.6, .8, .95, 1, .8], dehors=(0, -30, 60)))
        d = np.array(P[-1]) - np.array(P[-2])
        o += plume_or(np.array(P[-1]) - unit(d) * 2, d, (0, .3, 1), 19 * L, 5.0 * L, ("rlaque", "gold"), "gold", "feu", .10, "cape", .9)
    o += noeud((0, 11.8, 102), "orange", "gold", 1.25, "pelvis", (30, 30), 1)
    o += [to_hand(q_, -1) for q_ in baton_phenix()]
    log("corps")
    return o, T


def flamme(c, L, w, mat, n=7, seed=0):
    """Brasier de langues torsadees, coeur plein."""
    g = np.random.default_rng(seed)
    c = np.asarray(c, float)
    out = [net(H.blob(tuple(c + (0, 0, w * .5)), (w * .62, w * .62, w * .72), mat, sub=3), 0)]
    for i in range(n):
        a = TAU * i / n + g.uniform(-.2, .2)
        l = L * g.uniform(.60, 1.0) if i else L * 1.15
        e = np.array((math.cos(a), math.sin(a), 0)) * w * (.42 if i else 0)
        t = np.array((-math.sin(a), math.cos(a), 0)) * w
        out.append(pointe([c + e * .6, c + e * 1.7 + (0, 0, l * .22), c + e * 1.3 + t * .34 + (0, 0, l * .55), c + e * .4 + t * .10 + (0, 0, l * .80), c + e * .8 - t * .25 + (0, 0, l)], w * .40, .03, mat, 18, 7, None, [.6, 1.05, .8, .42, .03], 0))
    return out


def baton_phenix():
    L = [poutre([(0, 0, -88), (0, 0, 0), (0, 0, 62)], [1.25, 1.45, 1.6], [1.25, 1.45, 1.6], "rlaque", (1, 0, 0), 2.6, 12, 14), pointe([(0, 0, -86), (0, 0, -92), (0, 0, -102)], 2.0, .04, "gold", 10, 6, None, [.8, 1, .5, .03])]
    for z, w in ((-84, 2.1), (-46, 2.0), (-15, 2.1), (15, 2.1), (38, 2.2), (58, 2.7)):
        L.append(poutre([(0, 0, z - 1.4), (0, 0, z + 1.4)], [w], [w], "gold", (1, 0, 0), 2.6, 14, 4))
    for d in range(2):
        q = np.linspace(-13, 13, 70)
        L.append(net(tube(np.stack([np.cos(q * .7 + d * PI) * 1.5, np.sin(q * .7 + d * PI) * 1.5, q], 1), .46, 5, M["orange"]), 0))
    c = np.array((0, 0, 82.0))
    for s in (1, -1):                                                       # deux ailes qui entourent le brasier
        for i, (a, l, w) in enumerate(((.10, 30, 2.6), (.42, 27, 2.4), (.78, 23, 2.2), (1.16, 18, 1.9))):
            b = np.array((0, s * (2.0 + 2.2 * i), 60 + 1.6 * i))
            d = np.array((0, s * (.55 + .32 * i), 1 - .16 * i))
            L += plume_or(b, d, (0, -s * .8, -.2), l, w, ("rlaque", "gold"), "gold", "feu", .30)
        L += [q for q in corde([(0, s * 9.5, 72), (0, s * 11.5, 62), (0, s * 11, 52)], .32, "orange", n=18)] + gland((0, s * 11, 51.5), 9, "orange", "gold", 1.1)
    L += [net(lathe([(.01, -7), (2.4, -6.4), (5.6, -2.6), (6.4, .4), (5.8, .4), (.01, -1.2)], 8, M["gold"], smooth=False), 30)]
    place(L[-1], (0, 0, 72.5))
    L += flamme(c + (0, 0, -8.5), 27, 6.4, "feu", 8, 3)
    return L


# ------------------------------------------------------------------ 3 : Gorn, lion gardien de pierre
def facettes(v, D, n=14, seed=1, f=(.84, .96), k=.6, plat=1.0):
    """Taille la pierre : plans francs qui rognent la masse."""
    r = np.random.default_rng(seed)
    X = np.stack(np.meshgrid(*v.ax, indexing="ij"), 3).astype(np.float32)
    P = X[D < 0][::23]
    c = P.mean(0)
    for _ in range(n):
        d = r.normal(size=3)
        d[2] *= plat
        d = (d / np.linalg.norm(d)).astype(np.float32)
        h = ((P - c) @ d).max() * r.uniform(*f)
        D = smax(D, (X @ d - float(c @ d) - h).astype(np.float32), k)
    return D.astype(np.float32)


def masse(L, mat="pierre", h=.6, seed=1, n=12, faces=5000, f=(.86, .97), k=.6, marge=3):
    """Bloc de pierre : union de volumes puis taille. L = [(forme, fusion)]."""
    lo, hi = np.full(3, 1e9), np.full(3, -1e9)
    for p, _, a, b in L:
        lo, hi = np.minimum(lo, a), np.maximum(hi, b)
    v = Vol(lo - marge, hi + marge, h)
    w = v.new()
    for p, q, _, _ in L:
        w.add(p, q)
    D = facettes(v, w.D, n, seed, f, k) if n else w.D
    return v, D, v.mesh(D, M[mat], faces)


def _e(c, r, R=None, k=2.0):
    c, r = np.asarray(c, float), np.asarray(r, float)
    m = r.max() if R is not None else r
    return (ell(tuple(c), tuple(r), R), k, c - m, c + m)


def _l(P, r, k=2.0):
    P = np.asarray(P, float)
    return (limb([tuple(p) for p in P], r), k, P.min(0) - max(r), P.max(0) + max(r))


def boucle_lion(c, n, R, mat="jade", s=1, a0=0.0, tours=1.9):
    """Boucle de criniere : spirale en relief sur un bouton de pierre."""
    c, n = np.asarray(c, float), unit(n)
    e = unit(np.cross(n, (0, .3, 1)))
    g = np.cross(n, e)
    q = np.linspace(0, 1, 30)
    a = a0 + s * q * tours * TAU
    ra = R * (1 - q) ** .85
    P = c + (e * np.cos(a)[:, None] + g * np.sin(a)[:, None]) * ra[:, None] + n * (R * (.10 + .62 * q ** 1.2))[:, None]
    o = pointe(P, R * .34, R * .10, mat, 30, 7, None, [.35, 1, 1, .95, .85, .7], 60)
    return [o, net(H.blob(tuple(c), (R * .84, R * .84, R * .62), mat, sub=2), 0)]


def shide(c, s, mat="papier", t="belly", w=.12, cote=(1, 0, 0), dehors=(0, -1, 0)):
    """Papier plie en eclair, pendu a la corde sacree."""
    c, X, N = np.asarray(c, float), unit(cote), unit(dehors)
    out = []
    x0 = 0.0
    for i in range(4):
        z0, z1 = -i * 3.4 * s, -(i + 1) * 3.4 * s - .9 * s
        G = np.array([[c + X * (x0 + a * 2.0 * s + b * .5 * s * (1 if i % 2 else -1)) + N * (.35 * (i % 2) + .25 * b) + (0, 0, z0 + (z1 - z0) * b) for a in (-1, 0, 1)] for b in (0, .5, 1)])
        out.append(tag(coque(G, mat, None, c - N * 40, .28, .3, .1, .1, 0, 2, 2, False, (0, 0, 0, 0), True), t, w * (1 + i * .5)))
        x0 += 1.7 * s * (1 if i % 2 == 0 else -.4)
    return out


def toit3(c, w, h, mat, trim, t=None, ret=.32, n=9, ep=1.0, base=.16):
    """Petit toit de temple a quatre pans, angles releves, aretes d'or, epi."""
    c = np.asarray(c, float)
    out = []
    for i in range(4):
        a = i * PI / 2
        ca, sa = math.cos(a), math.sin(a)

        def f(u, v, ca=ca, sa=sa):
            r = base + (1 - base) * v
            x = (u * 2 - 1) * r * w
            y = -r * w * (1 + 0 * u)
            z = h * (1 - v) ** 1.7 + ret * h * np.abs(u * 2 - 1) ** 3 * v ** 3
            k = 1 + .10 * np.abs(u * 2 - 1) ** 4 * v ** 2
            return c[0] + (x * ca - y * sa) * k, c[1] + (x * sa + y * ca) * k, c[2] + z
        G = grille(f, 14, 17)
        out.append(coque(G, mat, trim, tuple(c - (0, 0, h * 2)), ep, w * .05, .3, .2, 0, 12, 9, False, (0, 1, 0, 0), True, angle=30))
        P = [G[int(q)][-1] for q in np.linspace(0, 13, 8)]
        P.append(P[-1] + unit(P[-1] - P[-2]) * w * .14 + (0, 0, w * .10))
        out.append(pointe(np.array(P) + (0, 0, .5), w * .050, .05, trim, 18, 6, None, [.8, .9, 1, 1, .9, .05]))
    L = [lathe([(.01, 0), (w * .20, .2), (w * .22, h * .12), (w * .11, h * .20), (w * .15, h * .34), (w * .08, h * .52), (.01, h * .85)], 10, M[trim], smooth=False)]
    out.append(net(place(L[0], tuple(c + (0, 0, h * .96))), 30))
    return [tag(q, t) for q in out] if t else out


def lanterne(c, s, t):
    """Lanterne de pierre : pied, foyer de lumiere, toit."""
    c = np.asarray(c, float)
    L = [poutre([c, c + (0, 0, 2.2 * s)], [5.0 * s], [5.0 * s], "pierre", (1, 0, 0), 6, 12, 4), poutre([c + (0, 0, 2 * s), c + (0, 0, 6 * s)], [2.6 * s, 2.2 * s], [2.6 * s, 2.2 * s], "pierre", (1, 0, 0), 4, 12, 4), poutre([c + (0, 0, 6 * s), c + (0, 0, 7.8 * s)], [5.0 * s, 5.6 * s], [5.0 * s, 5.6 * s], "pierre", (1, 0, 0), 6, 12, 4),
         net(H.blob(tuple(c + (0, 0, 11.4 * s)), (3.1 * s, 3.1 * s, 3.4 * s), "lueur", sub=3), 0)]
    for x in (-1, 1):
        for y in (-1, 1):
            L.append(poutre([c + (x * 3.9 * s, y * 3.9 * s, 7.6 * s), c + (x * 3.9 * s, y * 3.9 * s, 15.2 * s)], [.75 * s], [.75 * s], "pierre", (1, 0, 0), 6, 8, 3))
    for a in range(4):
        d = np.array((math.sin(a * PI / 2), -math.cos(a * PI / 2), 0))
        e = np.array((d[1], -d[0], 0))
        L.append(net(tube([c + d * 4.0 * s + (0, 0, 7.8 * s), c + d * 4.0 * s + (0, 0, 15 * s)], [.28 * s] * 2, 6, M["gold"]), 0))
        L.append(net(tube([c + d * 4.0 * s - e * 3.9 * s + (0, 0, 11.4 * s), c + d * 4.0 * s + e * 3.9 * s + (0, 0, 11.4 * s)], [.28 * s] * 2, 6, M["gold"]), 0))
    return [tag(q, t) for q in L] + toit3(c + (0, 0, 15.0 * s), 9.6 * s, 6.0 * s, "tuile", "gold", t, .40)


def arbre_noueux(c, t, s=1.0, seed=2):
    """Cerisier nain accroche a l'epaule : tronc vrille, racines, nuages de petales."""
    r = np.random.default_rng(seed)
    c = np.asarray(c, float)
    L = [pointe([c, c + np.array((-3, 1, 9)) * s, c + np.array((3, 3, 17)) * s, c + np.array((-2, 4, 26)) * s, c + np.array((-9, 2, 33)) * s], 3.2 * s, .5, "ecorce", 30, 9, None, [1.35, 1, .85, .72, .55, .3], 44)]
    for i in range(6):
        a = i * TAU / 6 + .3
        d = np.array((math.cos(a), math.sin(a), 0))
        L.append(pointe([c + (0, 0, 2.5 * s), c + d * 5 * s + (0, 0, 1.4 * s), c + d * 9.5 * s + (0, 0, -2.5 * s), c + d * 11 * s + (0, 0, -8 * s)], 1.5 * s, .1, "ecorce", 14, 6, None, [1, .9, .6, .05], 44))
    nu = []
    for (p0, p1, p2, R) in (((2, 3, 15), (10, 0, 21), (15, -3, 25), 7.0), ((0, 3, 21), (-10, 6, 24), (-17, 5, 25), 6.4), ((-2, 4, 26), (3, 9, 32), (6, 10, 36), 6.6), ((-6, 3, 30), (-10, -2, 34), (-11, -4, 38), 7.4), ((2, 2, 12), (7, 8, 14), (12, 13, 17), 5.0)):
        P = [c + np.array(q) * s for q in (p0, p1, p2)]
        L.append(pointe(P, 1.35 * s, .3, "ecorce", 14, 6, None, [1, .8, .5], 44))
        nu.append((P[2], R * s))
    for C, R in nu:
        L.append(net(H.blob(tuple(C + (0, 0, R * .15)), (R * .92, R * .92, R * .56), "fleur2", sub=2), 0))
        for i in range(34):
            z = 1 - 1.35 * (i + .5) / 34
            a = i * 2.39996
            q = math.sqrt(max(0, 1 - z * z))
            n = np.array((math.cos(a) * q, math.sin(a) * q, z))
            p = C + n * np.array((R, R, R * .62)) + (0, 0, R * .15)
            d = unit(np.cross(n, r.normal(size=3)) + n * .55)
            L.append(petale(p - d * R * .25, d, n, R * r.uniform(.50, .72), R * .24, ("fleur", "fleur", "fleur2")[i % 3], None, .3, .22, .25, 6, 5))
    return [tag(q, t) for q in L]


def champion3():
    reset()
    rig("Manny")
    mats3(jade=((.040, .210, .175), dict(rough=.30, lo=.45, hi=2.0, edge=1.8, scale=.05, ao=8, bump=.08, cavity=.9)), tuile=((.028, .070, .085), dict(laque=1)), etoffe=((.018, .110, .120), dict(soie=1)), bordeaux=((.150, .016, .022), dict(soie=1)), papier=((.640, .600, .500), dict(rough=.8, lo=.8, hi=1.2, edge=.8, ao=3)),
          fleur=((.640, .175, .270), dict(soie=1, lo=.7, hi=1.5, ao=6)), fleur2=((.400, .070, .160), dict(soie=1, lo=.6, hi=1.6, ao=6)), ecorce=((.060, .036, .030), dict(rough=.8, lo=.5, hi=2.2, edge=1.6, scale=.12, ao=6, bump=.25, streak=(1, 1, .2))), lueur=((.10, 1.0, .78), dict(glow=1, lo=.6, hi=1.6)))
    brode("etoffe", "nuages", 10.0, (.55, .36, .10), (2.2, 24), .75, .9, 9.0)
    M["pierre"] = paint("pierre", (.052, .060, .072), (.150, .164, .178), (.330, .345, .345), .035, .80, moss=.34, edge=1.8, bump=.40, bump_scale=.25, tint=.35, cavity=.95, ao=14)
    o, T = [], []

    def st(L, t, seed=1, n=12, faces=5000, h=.62, f=(.86, .97), cotes="c", k=.6, mat="pierre"):
        v, D, q = masse(L, mat, h, seed, n, faces, f, k)
        g = np.random.default_rng(seed)
        set_col(q, "tint", np.full(len(q.data.vertices), .5 + g.uniform(-.3, .3), np.float32))
        if cotes == "c":
            o.append(tag(q, t))
        else:
            r = mirror(q)
            o.append(tag(q, t))
            o.append(tag(r, t[:-1] + "r"))
        return v, D
    # Tronc de gardien : poitrail bombe, ventre en ecailles de pierre
    P_ = lambda c, r, k=2.0: [_e(c, r, None, k), _e((-c[0], c[1], c[2]), r, None, k)]
    vt, Dt = st([_e((0, 1, 137), (31, 20, 24)), *P_((12.5, -9.5, 140), (15.5, 11.5, 12.5), 1.2), *P_((23, 2, 150), (15, 15, 12), 3)], "chest", 5, 10, 12000)
    st([_e((0, -2, 112), (24, 18.5, 18))], "belly", 7, 10, 5000)
    st([_e((0, -.5, 95), (23.5, 17.5, 12))], "pelvis", 8, 10, 4000)
    for i, z in enumerate((123.5, 116.5, 109.5)):
        for s in (1, -1):
            st([_e((s * (7.6 - .5 * i), -17.6 + .5 * i, z), (7.4, 4.2, 3.7))], "belly", 20 + i * 2 + s, 6, 900, .5)
    # Volutes de lumiere gravees sur le poitrail
    for s in (1, -1):
        a = np.linspace(0, 1, 44)
        an = 2.4 - a * 2.1 * TAU
        ra = 8.2 * (1 - .86 * a)
        Q = vt.onto(Dt, np.stack([s * (13.2 + np.cos(an) * ra), 0 * a, 139.6 + np.sin(an) * ra * .92], 1), (0, -1, 0), .10)
        o.append(tag(pointe(Q, .72, .25, "lueur", 44, 6, None, [.1, .9, 1, 1, .9, .6]), "chest"))
        Q = vt.onto(Dt, spline([(s * 5.0, 0, 139), (s * 3.4, 0, 131), (s * 9.5, 0, 126.6), (s * 17.5, 0, 127.6), (s * 24, 0, 131.6)], 26), (0, -1, 0), .10)
        o.append(tag(pointe(Q, .66, .05, "lueur", 26, 6, None, [.1, .9, 1, .8, .04]), "chest"))
    # Tete de lion gardien
    c = np.array((0, -8.0, 169.0))
    p = lambda x, y, z: tuple(c + (x, y, z))
    v = Vol(c - (19, 23, 21), c + (19, 17, 21), .42)
    w = v.new()
    w.add(ell(p(0, 2, 2), (12.5, 13, 12)))
    w.add(limb([p(0, -6, -2), p(0, -12.5, -3.4)], [8.6, 6.8]), 2.5)
    w.add(mir(ell(p(4.4, -14.6, -5.0), (4.9, 4.2, 3.9))), 1.0)
    w.add(limb([p(-3.4, -17.4, -.6), p(0, -18.6, -.2), p(3.4, -17.4, -.6)], [2.1, 2.8, 2.1]), 1.0)
    w.add(limb([p(0, -8, 5.5), p(0, -14, 1.6)], [3.6, 2.6]), 1.6)
    w.sub(mir(ell(p(6.0, -11.4, 2.6), (4.0, 3.6, 2.5))), 1.0)
    w.add(mir(limb([p(1.8, -13.4, 4.6), p(6.4, -13.0, 7.4), p(11.6, -8.2, 7.0), p(13.6, -4.0, 9.8)], [2.2, 3.0, 2.4, .8])), .9)
    w.add(mir(ell(p(9.6, -6.2, -3.0), (4.4, 5.2, 4.4))), 1.5)
    w.sub(limb([p(-9, -9.5, -9.0), p(0, -14, -9.4), p(9, -9.5, -9.0)], [1.4, 2.2, 1.4]), .5)
    w.add(limb([p(-6.6, -4, -10.5), p(-4.4, -11.0, -13.2), p(0, -13.6, -13.6), p(4.4, -11.0, -13.2), p(6.6, -4, -10.5)], [3.6, 3.3, 3.5, 3.3, 3.6]), 1.2)
    w.sub(mir(ell(p(1.7, -20.6, -.9), (1.0, 1.5, .8))), .4)
    D = facettes(v, w.D, 0)
    T.append(tag(v.mesh(D, M["pierre"], 12000), "head"))
    for s in (1, -1):
        T.append(tag(net(H.blob(p(s * 6.0, -10.5, 2.5), (3.1, 2.5, 1.9), "lueur", (0, s * -10, s * 16), 3), 0), "head"))
        T.append(tag(net(H.blob(p(s * 5.7, -12.9, 2.5), (.62, .5, 1.35), "noir", (0, 0, 0), 2), 0), "head"))
        for x, z0_, l, r_ in ((5.4, -7.6, 5.4, 1.35), (2.6, -7.8, 2.4, .8)):    # crocs du haut
            T.append(tag(pointe([p(s * x, -14.6 + x * .25, z0_), p(s * x * 1.05, -15.4 + x * .25, z0_ - l * .5), p(s * x * .98, -14.8 + x * .25, z0_ - l)], r_, .05, "nacre", 12, 8), "head"))
        T.append(tag(pointe([p(s * 3.9, -13.6, -11.2), p(s * 4.5, -15.0, -8.2), p(s * 5.0, -14.4, -4.6)], 1.2, .05, "nacre", 12, 8), "head"))
        T.append(tag(pointe([p(s * 11, 1, 9), p(s * 15.5, 1, 13.5), p(s * 18.5, 3.5, 13), p(s * 21, 7, 9)], 4.2, .1, "pierre", 16, 9, ((.2, -1, .4), .5), [.7, 1, .7, .05]), "head"))
        T.append(tag(pointe([p(s * 3.4, -9, 11), p(s * 5.0, -8, 18), p(s * 8.6, -2, 24), p(s * 9.4, 6, 26), p(s * 6.8, 11, 31)], 2.1, .05, "gold", 24, 9, None, [1, .95, .8, .5, .03]), "head"))
        T.append(tag(pointe([p(s * 8.0, -3.5, 23), p(s * 11.8, -3.5, 26), p(s * 13.4, -1.0, 31)], 1.1, .05, "gold", 12, 8, None, [.9, .8, .03]), "head"))
    # Criniere en boucles
    g = np.random.default_rng(4)
    for i, (a, dy, R, rr) in enumerate([(a_, 1.0, 5.2, 16.0) for a_ in np.linspace(-2.45, 2.45, 13)] + [(a_, 7.5, 5.8, 18.0) for a_ in np.linspace(-2.6, 2.6, 12)] + [(a_, 14.0, 5.6, 14.5) for a_ in np.linspace(-2.6, 2.6, 9)] + [(a_, 18.5, 5.0, 7.5) for a_ in np.linspace(-PI, PI, 6)[:-1]]):
        x, z = math.sin(a) * rr * (.94 + .06 * math.cos(a)), math.cos(a) * rr * .98
        n_ = unit((math.sin(a), -.62 + dy * .075, math.cos(a)))
        T += [tag(q, "head") for q in boucle_lion(p(x, dy, z - .5), n_, R * g.uniform(.86, 1.1), "jade", 1 if x > 0 else -1, g.uniform(0, 6))]
    for s in (1, 0, -1):                                                    # barbiche
        T += [tag(q, "head") for q in boucle_lion(p(s * 4.4, -11.5 + abs(s) * 2, -18.5 + abs(s) * 1.8), (s * .4, -1, -.2), 3.8 - .4 * abs(s), "jade", s or 1, 1.0)]
    log("tete")
    # Membres
    a, b, h_ = (np.array(j(n, 1), float) for n in ("upperarm", "lowerarm", "hand"))
    st([_l([a + (2, 0, 1), a * .5 + b * .5 + (1, 0, 0), b], [11.5, 11.8, 9.6])], "upperarm_l", 31, 9, 3500, cotes="lr")
    st([_l([b + (0, 0, 0), b * .55 + h_ * .45, b * .08 + h_ * .92], [10.2, 14.6, 11.6])], "lowerarm_l", 33, 10, 4500, cotes="lr")
    q_, g_, f_ = (np.array(j(n, 1), float) for n in ("thigh", "calf", "foot"))
    st([_l([q_ + (1, 0, 1), q_ * .5 + g_ * .5 + (1.6, -.5, 0), g_], [12.8, 13.4, 10.0])], "thigh_l", 35, 9, 4000, cotes="lr")
    st([_l([g_ + (0, 0, 1), g_ * .5 + f_ * .5 + (1.2, .5, 0), f_ + (0, 0, 4)], [10.0, 13.6, 12.0])], "calf_l", 37, 10, 4500, cotes="lr")
    st([_l([g_ + (.6, -7.5, 3), g_ + (.6, -9.0, -4)], [6.6, 5.6])], "calf_l", 39, 7, 1500, cotes="lr")
    st([_e((f_[0] + 1, f_[1] - 6, 7), (13.5, 18, 8.2), None, 2)], "foot_l", 41, 8, 3000, cotes="lr")
    for i in range(4):                                                      # pattes de lion, griffes de jade
        x = f_[0] + 1 + (i - 1.5) * 6.6
        y = f_[1] - 22.5 + abs(i - 1.5) * 1.7
        st([_e((x, y, 5.8), (3.9, 6.4, 5.6))], "foot_l", 43 + i, 5, 900, .5, cotes="lr")
        for s, k in SIDES:
            o.append(tag(pointe([(s * x, y - 3.5, 7.0), (s * x, y - 7.2, 5.6), (s * x, y - 9.2, 1.2)], 1.8, .06, "jade", 12, 7), "foot_" + k))
    for s, k in SIDES:                                                      # boucles de pierre aux mollets et aux coudes
        F = lambda P: tuple(np.asarray(P, float) * (s, 1, 1))
        for P, n_, R, t in ((g_ * .55 + f_ * .45 + (13.6, 5, 6), (1, .5, .2), 5.2, "calf_"), (g_ * .42 + f_ * .58 + (10, 12, -2), (.6, 1, .1), 4.6, "calf_"), (b + (8.0, 7.5, 3.0), (.6, .8, .4), 5.4, "lowerarm_"), (b + (11.5, 2.0, -3.0), (1, .3, .3), 4.4, "lowerarm_")):
            o += [tag(q, t + k) for q in boucle_lion(F(P), F(n_), R, "jade", s, 1.0)]
    # Bracelets et jambieres de laque, lisere d'or
    for t0, t1, r0, r1, t, A_, B_ in ((.50, .92, 16.2, 14.0, "lowerarm_l", b, h_), (.30, .84, 15.4, 14.6, "calf_l", g_, f_ + (0, 0, 2))):
        q = fourreau(A_, B_, (t0, t1), (np.array([t0, t0 + .06, (t0 + t1) / 2, t1 - .06, t1]), np.array([r0 + 1.0, r0, (r0 + r1) / 2 - .3, r1, r1 + 1.0])), "tuile", "gold", 0, 0, 10, 40, 1.0, 1.0, (1, 1), nv=8)
        r = mirror(q)
        o += [tag(q, t), tag(r, t[:-1] + "r")]
        d = unit(B_ - A_)
        m_ = A_ + (B_ - A_) * (t0 + t1) / 2
        e_ = unit(np.array((.62, -.72, .1)) - d * (np.array((.62, -.72, .1)) @ d))
        for s, k in SIDES:
            P = (m_ + e_ * ((r0 + r1) / 2 + .8)) * (s, 1, 1)
            o += [tag(x_, t[:-1] + k) for x_ in cabochon(P, 3.2, 3.8, "lueur", "gold", e_ * (s, 1, 1), 1.0, seg=.8)]
    mains(o, "pierre", 1.62)
    # Epaules : blocs tailles ; toit et lanterne a gauche, cerisier a droite
    st([_e((33, 1, 153), (18.5, 18, 15.5), None, 2)], "pad_l", 51, 16, 5500, f=(.80, .95), cotes="lr")
    st([_e((41, -1, 146), (11, 15, 9.5), None, 2)], "pad_l", 53, 12, 2500, f=(.80, .95), cotes="lr")
    o += toit3((36, 1, 163.5), 19.5, 9.5, "tuile", "gold", "pad_l", .55, base=.10)
    o += lanterne((36, 1, 172.0), 1.12, "pad_l")
    o += arbre_noueux((-34, 2, 166), "pad_r", 1.12)
    for i in range(7):                                                      # mousse en coussins
        a_ = i * TAU / 7
        st([_e((-34 + math.cos(a_) * 12, 2 + math.sin(a_) * 11, 163 - 1.5 * (i % 2)), (5.2, 5.2, 2.8))], "pad_r", 60 + i, 0, 500, .6, mat="jade")
    # Corde sacree et papiers plies
    TH = np.linspace(0, TAU, 90)
    vr = Vol((-36, -32, 100), (36, 30, 134), .8)
    wr = vr.new()
    for q in (ell((0, 1, 137), (31, 20, 24)), ell((0, -2, 112), (24, 18.5, 18))):
        wr.add(q, 3)
    R_ = enroule(vr, wr.D, (0, -1, 104), (0, -1, 130), (TH - PI)[None], np.full((1, 90), .70), 3.4, 40, 0)[0]
    o += [tag(q, "belly") for q in corde(R_, 3.4, "corde", n=90, brins=3)]
    for a_ in (-.95, -.42, .42, .95, 2.4, -2.4):
        i = int((a_ + PI) / TAU * 89)
        n_ = unit(R_[i] * (1, 1, 0))
        o += shide(R_[i] + n_ * 3.4 - (0, 0, 2.0), 1.25, cote=(n_[1], -n_[0], 0), dehors=n_)
    for a_ in (-.70, 0, .70):
        i = int((a_ + PI) / TAU * 89)
        o += [tag(q, "belly", .15) for q in gland(R_[i] + unit(R_[i] * (1, 1, 0)) * 3.0 - (0, 0, 3.0), 11, "corde", "gold", 1.8)]
    # Coeur de jade
    o += [tag(q, "chest") for q in cabochon(vt.onto(Dt, [(0, 0, 145)], (0, -1, 0), 1.0)[0], 4.0, 4.6, "lueur", "gold", (0, -1, .1), 1.6, seg=1.1)]
    # Ceinture et pagnes
    TH = np.linspace(-PI, PI, 60, endpoint=False)
    G = np.array([[(math.sin(x) * 25.0, -.5 - math.cos(x) * 19.6, z) for x in TH] for z in np.linspace(101.5, 93.5, 6)])
    o.append(tag(coque(G, "bordeaux", "gold", (0, 0, 97), 1.1, .9, .3, .2, -.3, 60, 6, True, (1, 1, 0, 0)), "pelvis"))
    o += [tag(q, "pelvis") for q in cabochon((0, -20.6, 97.5), 4.6, 4.6, "jade", "gold", (0, -1, 0), 1.2, seg=1.2)]
    for (w0, w1, y0, y1, zb, a_) in ((10, 13, -21.4, -27, 40, 0), (11, 15, 20.0, 27, 34, PI), (8, 10, -20, -27, 58, .98), (8, 10, -20, -27, 58, -.98)):
        def f(u, w, w0=w0, w1=w1, y0=y0, y1=y1, zb=zb, a_=a_):
            x = (u * 2 - 1) * (w0 + (w1 - w0) * w)
            y = -abs(y0) - (abs(y1) - abs(y0)) * w ** 1.1 + .9 * pli(u * 9 + a_) * w + .10 * np.abs(x) ** 1.5 * (a_ != 0) * .4
            z = 96 - (96 - zb) * w - 7 * ogive(u) * w ** 4
            ca, sa = math.cos(a_), math.sin(a_)
            return x * ca - y * sa, x * sa + y * ca, z
        o.append(pan(f, "etoffe", "gold", 26, 15, .5, 1.1, (0, 0, 70), "skirt", .35, (0, 1, 1, 1), "bordeaux", (.6, .4)))
    # Cristaux dans le dos
    for i, (x, z, l) in enumerate(((0, 152, 26), (-12, 146, 20), (12, 147, 21), (-6, 134, 16), (8, 133, 15))):
        o.append(tag(net(cristal((x, 19, z), 4.8 - i * .4, l, (-52 - i * 4, x * 1.6, i * 25), mat="lueur" if i < 1 else "jade"), 20), "chest"))
    o += [to_hand(q, -1) for q in maillet()]
    log("corps")
    return o, T


def maillet():
    """Maillet du gardien : tambour de pierre cercle d'or, spirale de jade, corde sacree."""
    L = [poutre([(0, 0, -52), (0, 0, 8), (0, 0, 56)], [2.7, 3.0, 3.2], [2.7, 3.0, 3.2], "bois", (1, 0, 0), 2.6, 12, 14), pointe([(0, 0, -50), (0, 0, -55), (0, 0, -64)], 4.4, .06, "gold", 10, 8, None, [.75, 1, .03])]
    for z in (-48, -22, 20, 44):
        L.append(poutre([(0, 0, z - 1.8), (0, 0, z + 1.8)], [4.1], [4.1], "gold", (1, 0, 0), 2.6, 14, 4))
    q = np.linspace(-20, 17, 110)
    for d in range(2):
        L.append(net(tube(np.stack([np.cos(q * .5 + d * PI) * 3.1, np.sin(q * .5 + d * PI) * 3.1, q], 1), .85, 5, M["bordeaux"]), 0))
    c = np.array((0, 0, 68.0))
    v, D, o = masse([_l([c + (0, -24, 0), c + (0, 24, 0)], [18, 18])], "pierre", .6, 81, 16, 7000, (.86, .97))
    L.append(o)
    for y, r_, w_ in ((-23, 19.0, 2.4), (23, 19.0, 2.4), (-13.5, 19.2, 1.2), (13.5, 19.2, 1.2)):
        L.append(poutre([c + (0, y - w_, 0), c + (0, y + w_, 0)], [r_], [r_], "gold" if w_ > 2 else "tuile", (0, 0, 1), 3.2, 24, 4))
    for s in (1, -1):
        L.append(poutre([c + (0, s * 25, 0), c + (0, s * 32, 0), c + (0, s * 35, 0)], [16.5, 16.0, 13.0], [16.5, 16.0, 13.0], "pierre", (0, 0, 1), 3.2, 20, 6))
        a = np.linspace(0, 1, 46)
        an = a * 2.3 * TAU
        r_ = 10.5 * (1 - .88 * a)
        L.append(pointe(np.stack([np.cos(an) * r_, 0 * a + s * 35.3, c[2] + np.sin(an) * r_], 1), .95, .3, "lueur", 46, 6, None, [.1, 1, 1, 1, .8]))
        an = a * 2.2 * TAU
        r_ = 8.5 * (1 - .86 * a)
        L.append(pointe(np.stack([0 * a + s * 18.4, np.cos(an) * r_, c[2] + np.sin(an) * r_], 1), .8, .25, "lueur", 46, 6, None, [.1, 1, 1, 1, .8]))
    L += toit3(c + (0, 0, 17.5), 14, 7, "tuile", "gold", None, .5)
    L += [q for q in corde([(0, 14, 50), (4, 15, 44), (5, 14, 34)], .9, "corde", n=20)] + gland((5, 14, 33), 12, "corde", "gold", 1.8)
    return L

# ------------------------------------------------------------------ 4 : Vesper, lame au masque de demon
def champion4():
    reset()
    rig("Manny")
    mats3(violet=((.090, .024, .170), dict(soie=1)), nuit=((.022, .017, .036), dict(soie=1)), pourpre=((.200, .040, .230), dict(soie=1)), laque=((.026, .022, .040), dict(laque=1)), vlaque=((.090, .020, .130), dict(laque=1)), lueur=((.62, .16, 1.0), dict(glow=1)))
    brode("violet", "vagues", 7.5, (.42, .40, .60), (1.6, 12), .6, .8, 5.0)
    teint = (.560, .395, .345)
    v, T = tete3(False, teint, (.66, .20, 1.0), (.30, .14, .14), (.16, .03, .16), (.030, .020, .036), 0, dur=.42, trait_=1.5,
                 marques=[([(4.6, .9), (5.8, 1.6), (6.8, 2.8)], [.10, .16, .02], (.12, .02, .14), .9, True)])
    noir = np.array((.040, .028, .055))
    T.append(tag(crane_cheveux(v, noir, 6.4, 1.6, -7.4, .5, 0, 5), "head"))
    for i, (x0, x1, z1) in enumerate(((-3.4, -5.6, 1.6), (-1.6, -3.0, 2.6), (.2, -.8, 2.0), (1.6, 1.8, 3.0), (3.2, 4.4, 1.8), (4.6, 6.4, .2))):
        T.append(tag(meche3([pe(x0 * .7, -7.6, 8.2), pe(x0, -9.2, 6.6), pe((x0 + x1) / 2, -9.7, 4.6), pe(x1, -9.2, z1)], 1.15, noir * 1.4, np.array((.20, .10, .30)), 16, (.5, 1, .95, .6, .04)), "head"))
    # Demi-masque de demon : mufle, rictus, crocs
    TH = np.linspace(-1.42, 1.42, 41)[None]
    w = np.linspace(0, 1, 20)[:, None]
    zt = -5.3 + 3.2 * sstep(.10, .46, np.abs(TH)) - .5 * np.exp(-((np.abs(TH) - .72) / .18) ** 2) + 1.5 * np.clip(np.abs(TH) - .9, 0, 1)
    zb = -11.4 + 5.6 * np.clip((np.abs(TH) - .55) / .87, 0, 1) ** 1.3
    Z = zt + (zb - zt) * w
    G = enroule(v, v.nu, pe(0, -1.0, -14), pe(0, -1.0, 6), TH, (Z + 14) / 20, .55, 14, 1.3)
    G[..., 1] -= .7 * np.exp(-((np.abs(TH) - .44) / .14) ** 2) * np.exp(-((Z + 4.4) / 1.6) ** 2) + .8 * np.exp(-(TH / .30) ** 2) * np.exp(-((Z + 10.6) / 1.3) ** 2)
    T.append(tag(coque(G, "vlaque", "silver", pe(0, 3, -6), .35, .42, .20, .12, -.5, 34, 14, False, (1, 1, 1, 1), angle=40), "head"))

    def surf(x, z, off):
        a = np.arctan2(np.asarray(x, float), 8.0)
        return enroule(v, v.nu, pe(0, -1.0, -14), pe(0, -1.0, 6), a[None], ((np.asarray(z, float) + 14) / 20)[None], off, 14, 0)[0]
    x = np.linspace(-4.6, 4.6, 25)
    z = -7.4 + .085 * x ** 2
    for zz, r_, m_ in ((z + .75, .26, "silver"), (z - .75, .26, "silver")):
        T.append(tag(pointe(surf(x, zz, 1.15), r_, r_ * .3, m_, 25, 6, None, [.3, 1, 1, 1, .3]), "head"))
    Q = surf(x, z, .95)
    T.append(tag(pointe(Q, .75, .1, "noir", 25, 8, ((0, 1, 0), .4), [.2, 1, 1, 1, .2]), "head"))
    for i in range(3, 22, 2):                                               # dents
        T.append(tag(pointe([Q[i] + (0, -.10, .62), Q[i] + (0, -.32, .0), Q[i] + (0, -.10, -.52)], .40, .08, "nacre", 6, 6, None, [.8, 1, .3]), "head"))
    for s in (1, -1):
        c_ = Q[12 + s * 8]
        T.append(tag(pointe([c_ + (0, -.1, -.7), c_ + (s * .5, -.8, .9), c_ + (s * .9, -.7, 3.0)], .62, .03, "nacre", 12, 8), "head"))
        T.append(tag(pointe([c_ + (-s * 1.2, -.1, .6), c_ + (-s * 1.0, -.7, -.7), c_ + (-s * .8, -.4, -2.0)], .45, .03, "nacre", 10, 8), "head"))
    # Bandeau de fer et cornes
    TH = np.linspace(-1.5, 1.5, 33)[None]
    w = np.linspace(1, -1, 7)[:, None]
    Z = 5.7 + 1.25 * w + .7 * np.exp(-(TH / .3) ** 2) * w
    G = enroule(v, v.nu, pe(0, 1.6, -10), pe(0, 1.6, 10), TH, (Z + 10) / 20, 1.2, 16, 1.0)
    T.append(tag(coque(G, "laque", "silver", pe(0, 3, 5), .4, .4, .2, .12, -.6, 26, 4, False, (1, 1, 1, 1)), "head"))
    for s in (1, -1):
        T.append(tag(pointe([pe(s * 3.9, -8.6, 6.0), pe(s * 5.0, -11.4, 8.8), pe(s * 6.0, -11.8, 13.0), pe(s * 5.2, -10.0, 17.4)], 1.35, .04, "silver", 20, 9, None, [1, .95, .7, .36, .03]), "head"))
    T += [tag(x_, "head") for x_ in cabochon(pe(0, -10.1, 6.0), .85, 1.15, "lueur", "silver", (0, -1, .15), .5, seg=.3)]
    log("tete")

    # Capuche
    Kc = np.array([(0, 0, 16.0, -13.6, 9.5, 12.0), (.15, 4.2, 13.2, -11.8, 12.0, 11.2), (.34, 8.7, 8.4, -9.4, 15.0, 8.0), (.54, 10.6, 1.5, -7.6, 16.4, 1.2), (.72, 10.9, -6.0, -7.0, 14.8, -6.2), (.88, 11.6, -12.5, -8.6, 13.0, -12.6), (1.0, 15.0, -17.8, -11.8, 14.0, -17.4)])
    Kf = np.stack([np.linspace(0, 1, 60)] + [spline(np.stack([Kc[:, 0], Kc[:, j_], Kc[:, j_]], 1), 60)[:, 1] for j_ in range(1, 6)], 1)
    Ks = spline(np.stack([Kc[:, 0]] * 3, 1), 60)[:, 0]

    def cap_(u, w):
        """Capuche en deux moities cousues : pic en avant, couture derriere, bas qui tombe sur les epaules."""
        s_ = np.abs(u * 2 - 1)
        kx, z0_, yf, yb, zb = (np.interp(s_, Ks, Kf[:, j_]) for j_ in range(1, 6))
        q = np.sin(w * PI / 2)
        c_ = np.cos(w * PI / 2) ** .72
        pl = .60 * pli(s_ * 10.5 + q * 4.2) * sstep(.06, .4, w) * (1 - sstep(.86, 1, w)) * sstep(.10, .3, s_)
        X = np.sign(u - .5) * (kx * c_ + pl)
        return E0[0] + X, E0[1] + yf + (yb - yf) * q, E0[2] + z0_ + (zb - z0_) * q * q - .9 * np.sin(q * PI) * (s_ < .3) + pl * .35
    G = grille(cap_, 30, 61)
    o = [tag(coque(G, "violet", "silver", tuple(E0 + (0, 1, 0)), .5, 1.1, .24, .16, 0, 44, 20, False, (1, 0, 1, 1), True, doublure="nuit", fil=(.6, .34), angle=42), "head")]

    k = Corps(o, False)
    k.base("nuit", "nuit", "nuit", .5)
    tv, D = k.vt, k.T
    # Etole a grands plis sur les epaules
    def etole(u, w):
        a = TAU * u
        r = np.interp(w, [0, .25, .55, 1], [9.0, 12.5, 18.5, 22.0]) * (1 + .055 * pli(a * 7 + 1.2 * np.sin(a * 2)) * sstep(.1, .8, w))
        zz = np.interp(w, [0, .25, .55, 1], [157.5, 153.5, 150.5, 140.5]) - 6.0 * np.exp(-((a - PI) / 9) ** 2) * 0 - 4.5 * np.abs(np.cos(a)) ** 3 * w - 3.0 * w * (np.cos(a) > .8)
        return np.sin(a) * r, .6 - np.cos(a) * r * .70, zz + .8 * np.sin(w * 9 + np.sin(a * 3) * 1.5) * (1 - w)
    G = grille(etole, 22, 97)[:, :-1]
    o.append(tag(coque(G, "violet", "silver", (0, 0, 130), .55, 1.2, .24, .16, 0, 80, 14, True, (0, 1, 0, 0), True, fil=(.6, .34), angle=42), "chest"))
    P = np.array((0, -17.4, 144.5))
    o += [tag(q_, "chest") for q_ in cabochon(P, 2.0, 2.0, "lueur", "silver", (0, -1, .35), .7, seg=.6)]
    for s in (1, -1):
        for i in range(3):
            o.append(petale(P + (s * 1.6, .1, .2 - .3 * i), (s, .10, .55 - .55 * i), (0, -1, .3), 7.5 - i * 1.2, 1.1, "silver", None, .16, .26, .15, 9, 7, t="chest"))
    # Cuirasse souple et baudriers
    corsage(k, D, lambda a: 143.0 - 15.0 * np.exp(-((np.abs(a) - 1.5) / .55) ** 2), lambda a: 122.0 - 5.0 * np.exp(-(a / .30) ** 2), "laque", "silver", 1.0, .7, 1.0, .5, (.55, .32), .7)
    o += anneaux(tv, D, 122.5, -1.0, "laque", "silver", n=4, h=5.6, fest=8, pt=1.8, tilt=.85, off=.5, bord=.42)
    obi(k, 99.5, 2.7, "pourpre", "silver", 1.7, .8)
    o += [tag(q_, "pelvis") for q_ in cabochon(tv.onto(D, [(0, 0, 99.5)], (0, -1, 0), 3.0)[0], 2.0, 2.0, "vlaque", "silver", (0, -1, 0), .7, seg=.55)]
    o += noeud((-8.5, -11.5, 99.5), "pourpre", "silver", .9, "pelvis", (34, 26), -1, 3.0)
    # Pans dechiquetes en pointes
    for i, (a, L, w_) in enumerate(((0, 52, .34), (.86, 40, .40), (-.86, 40, .40), (1.75, 46, .42), (-1.75, 46, .42), (2.65, 58, .42), (-2.65, 58, .42))):
        def f(u, w, a=a, L=L, w_=w_):
            b = a + (u * 2 - 1) * w_ * (1 - .12 * w)
            r = 15.6 + 1.8 * np.clip(w * 6, 0, 1) + 9.5 * w ** 1.1 + 1.0 * pli(u * TAU * 1.5 + a) * w
            return np.sin(b) * r, -1.5 - np.cos(b) * r * .84, 99 - L * w * (.70 + .42 * ogive(u) * w)
        o.append(pan(f, "violet" if i % 2 == 0 or not i else "violet", "silver", None and 0 or 22, 15, .4, .7, (0, -1.5, 80), "skirt", .4, (0, 1, 1, 1), "nuit", (.45, .3)))
    # Jambes : pantalon ample, bandes, tabi, plaque de tibia
    a, b, c = k.h, k.g, k.p
    k.membre(fourreau(b + (0, 0, -2), a + (.4, 0, -2), (0, 1), ([0, .10, .35, .65, 1], [6.6, 8.6, 10.0, 10.2, 9.6]), "nuit", None, 8, .9, 22, 60, fronce=((.05, .08, 90, .5),), seed=2, nv=18))
    F = chausse(k, "sombre", "noir", 44, fend=True)
    sangles_nettes(k, F, (11, 15.2, 19.4, 23.6, 27.8, 32, 36.2), "nuit", None, 1.9)
    jambiere(k, F, "laque", "silver", 14, 46, 1.0, 1.3, 1.6, 8.5, .55, fil=None)
    # Bras
    k.membre(fourreau(k.b, k.a, (-.02, .95), ([-.02, .3, .6, .95], [5.6, 6.8, 6.9, 6.4]), "nuit", None, 6, .6, 16, 40, fronce=((.05, .10, 60, .4),), seed=5, nv=12))
    lames_bras(k, "laque", "silver", .05, .94, 4, .6, 1.8, pt=2.4, bord=.45)
    e, h_ = k.b, k.c
    for q_ in (.28, .50, .72):
        p_ = e + (h_ - e) * q_
        d = unit((.66, .62, .30))
        k.membre(pointe([p_ + d * 5.0, p_ + d * 9.5 + (0, 0, 1.2), p_ + d * 13.0 + (0, 0, 5.5)], 1.5, .04, "silver", 12, 6, ((0, .6, -.8), .45), [1, .9, .5, .03]), "lowerarm_l")
    mains(o, "sombre", .90, lames="laque")
    # Epaulieres effilees
    S = k.a + (2.0, 0, 3.0)
    d_, n_ = unit((.62, 0, -.80)), unit((.80, 0, .62))
    for cote, nb, sc in (("l", 4, 1.08), ("r", 4, 1.08)):
        def f(u, s, e_, sc=sc):
            an = (u * 2 - 1) * 1.05
            R = 11.4 * sc
            x_ = s * sc
            P_ = S + d_ * x_[..., None] * np.ones(3) + n_ * (R * np.cos(an) - R + 7.6 + e_ + .010 * np.maximum(x_, 0) ** 2 - .055 * np.clip(6 - x_, 0, 20) ** 1.75)[..., None]
            return P_[..., 0], P_[..., 1] + np.sin(an) * R, P_[..., 2]
        for q_ in rangs(f, nb, 5.0, "laque", "silver", tuple(S - n_ * 12 + d_ * 8), 5.2, 1.4, 1.5, -8.5, .6, .55, prem="vlaque", bas_="vlaque"):
            k.membre(q_, "pad_l", cote)
    for i, (y, l) in enumerate(((-4.5, 12), (.6, 19), (5.6, 13))):
        b_ = S + (4.5, y, 6.0)
        k.membre(pointe([b_, b_ + (6.0, y * .12, 4.0), b_ + (10.5, y * .25, l * .60), b_ + (10.0, y * .4 + 1.5, l)], 1.9, .04, "silver", 20, 7, ((0, 1, 0), .55), [.7, 1, .7, .34, .03]), "pad_l", "r" if i != 1 else "lr")
    # Echarpe : deux longs rubans que le vent emporte
    for s, P_, w_ in ((1, [(5, 11, 153), (11, 21, 150), (20, 34, 138), (24, 48, 122), (34, 62, 112), (38, 76, 96)], 5.4), (-1, [(-3, 12, 152), (-4, 22, 146), (-9, 34, 128), (-8, 46, 108), (-16, 58, 92), (-15, 70, 72)], 4.8)):
        o.append(ruban(P_, w_, "pourpre", "silver", (.35, .1, 1), "cape", .8, .4, .6, 44, [.55, .85, 1, 1, .9, .75], vrille=[0, .5 * s, -.3 * s, .6 * s, .2 * s], dehors=(0, 40, 40)))
    # Couteaux de lancer sur la cuisse droite
    for i in range(3):
        p_ = np.array((-10.8 - i * 3.4, -10.0 + i * 3.0, 80))
        L_ = [pointe([(0, 0, 3), (0, 0, -2), (0, 0, -9)], 1.0, .03, "silver", 8, 4, None, [.5, 1, .03], 20), poutre([(0, 0, 3), (0, 0, 8)], [.55], [.4], "sombre", n=4), net(tube([(math.cos(a_) * 1.0, 0, 9 + math.sin(a_) * 1.0) for a_ in np.linspace(0, TAU, 13)], [.24] * 13, 5, M["silver"]), 0)]
        o += [tag(place(q_, tuple(p_), (4, 6, -30 - 24 * i)), "skirt", .02) for q_ in L_]
    for s in (1, -1):
        o += [to_hand(q_, s) for q_ in dague3()]
    log("corps")
    return o, T


def dague3():
    """Lame courbe de demon : dos crante, fil lumineux, garde en ailes, anneau et ruban."""
    z = np.linspace(8, 70, 24)
    u = (z - 8) / 62
    c = lambda q: -20 * np.maximum((q - 8) / 62, 0) ** 2.1 + 5.0 * np.sin(np.clip((q - 8) / 62, 0, 1) * PI)
    w = 4.4 * (1 - u ** 2.8) + .05
    L = [lame(np.stack([z, w * .92, -w * (.62 + .22 * (np.abs(np.sin(u * 15)) ** 3) * (u < .7))], 1), "acier", 1.0, .40, .3, c)]
    e = np.linspace(.03, .985, 34)
    zz = 8 + 62 * e
    L.append(net(tube(np.stack([0 * e, np.interp(zz, z, w * .92) + .08 + c(zz), zz], 1), np.interp(e, [0, .08, .8, 1], [.05, .40, .30, .06]), 6, M["lueur"]), 0))
    for s in (1, -1):
        L.append(pointe([(0, 0, 7.6), (0, s * 4.8, 8.2), (0, s * 8.4, 11.4), (0, s * 8.8, 16.0)], 1.4, .04, "silver", 16, 8, ((1, 0, 0), .6), [1, .95, .6, .3, .03]))
        L += cabochon((s * .95, 0, 8.2), 1.0, 1.3, "lueur", None, (s, 0, 0), .35)
    L.append(poutre([(0, 0, 6.6), (0, 0, 9.0)], [1.5], [2.1], "silver", (0, 1, 0), 3, n=4))
    q = np.linspace(-9, 7, 50)
    L.append(net(tube([(0, 0, -9), (0, 0, 7)], [1.35, 1.35], 10, M["sombre"]), 0))
    for d in range(2):
        L.append(net(tube(np.stack([np.cos(q * .8 + d * PI) * 1.35, np.sin(q * .8 + d * PI) * 1.35, q], 1), .40, 5, M["pourpre"]), 0))
    L.append(net(tube([(0, math.cos(a) * 2.6, -12.2 + math.sin(a) * 2.6) for a in np.linspace(0, TAU, 21)], [.55] * 21, 7, M["silver"]), 0))
    L.append(coque(np.array([[(x * .9 + .5 * math.sin(i * .7), 1.0 + i * .55 + 1.0 * math.sin(i * .6), -14.5 - i * 1.5) for x in (-1, -.5, 0, .5, 1)] for i in range(12)]), "pourpre", None, (0, 20, -20), .25, .3, .1, .1, 0, 4, 11, False, (0, 0, 0, 0), True))
    return L


# ------------------------------------------------------------------ 5 : Elwen, veilleuse de lune
def croissant3(c, R, w, mat, trim, ouv=2.55, ep=1.0, axe="xz", n=44, incl=0.0, decal=.42):
    """Croissant a biseaux : arete mediane vive, cornes effilees. ouv = demi-angle, incl = rotation du croissant."""
    c = np.asarray(c, float)
    A = np.linspace(-ouv, ouv, n)
    W = w * np.clip(1 - (np.abs(A) / ouv) ** 2.2, 0, 1) + .04
    V = []
    for a, q in zip(A, W):
        e = np.array((math.sin(a + incl), -math.cos(a + incl)))
        E_ = min(ep, q * .55)
        for r_, h in ((R + q * decal, 0), (R, E_), (R - q * (1 - decal), 0), (R, -E_)):
            x, z = e * r_
            V.append(c + ((x, h, z) if axe == "xz" else (h, x, z)))
    F = [(i * 4 + k_, i * 4 + (k_ + 1) % 4, (i + 1) * 4 + (k_ + 1) % 4, (i + 1) * 4 + k_) for i in range(n - 1) for k_ in range(4)] + [(3, 2, 1, 0), tuple(4 * n - 4 + k_ for k_ in range(4))]
    o = mesh("croissant", V, F, M[mat])
    bpy_normales(o)
    return net(o, 24)


def champion5():
    reset()
    rig("Quinn")
    mats3(soie=((.420, .470, .640), dict(soie=1, lo=.62, hi=1.45)), bleu=((.026, .060, .230), dict(soie=1)), nuit=((.010, .018, .062), dict(soie=1)), voile=((.170, .290, .560), dict(soie=1, lo=.6, hi=1.6)), jade=((.130, .420, .360), dict(rough=.22, lo=.7, hi=1.5, edge=1.2, ao=4)), lune=((.36, .68, 1.0), dict(glow=1)))
    brode("bleu", "nuages", 10.0, (.52, .60, .82), (2.2, 22), .75, .85, 8.0)
    brode("nuit", "asanoha", 4.2, (.24, .32, .56), None, .5, .60)
    teint = (.700, .510, .450)
    v, T = tete3(True, teint, (.18, .48, 1.0), (.480, .150, .190), (.120, .150, .400), (.260, .250, .320), 8.6, joues=.95,
                 marques=[([(-.62, 5.4), (-.75, 4.7), (-.25, 4.05), (.45, 4.15)], [.02, .15, .17, .02], (.42, .66, 1.0), .95, False), ([(3.6, -1.85), (3.6, -1.9)], [.10, .10], (.70, .84, 1.0), .95, True), ([(4.35, -1.70), (4.35, -1.75)], [.07, .07], (.70, .84, 1.0), .95, True), ([(5.0, -1.40), (5.0, -1.45)], [.05, .05], (.70, .84, 1.0), .95, True)])
    arg, bout = np.array((.560, .600, .740)), np.array((.300, .440, .880))
    T.append(tag(crane_cheveux(v, arg, 6.9, 1.7, -7.4, .9, 0, 5), "head"))
    cap = v.nu - 1.2
    T += longue(v, cap, arg, bout, 92, 13, 104, 2.6, 1.02, 7, 0, 4.2, 3.0, n=36)
    T += cadre(v, arg * 1.05, bout, (8, 18, 34), 0, 1.35, 7.5, 5)
    r = np.random.default_rng(8)
    for i in range(9):
        x = -.80 + 1.6 * i / 8
        T.append(tag(meche3(sur_crane(v, cap, [(x * .95, -.95 + .4 * x * x, .55 - .2 * abs(x)), (x * .90, -.50, .95), (x * .60, .05, 1.12), (x * .22, .40, 1.05)], -.1, .9), 1.9, arg * r.uniform(.85, 1.15), None, 20, (.5, .95, 1, .95, .8, .6, .4)), "head"))
    for s in (1, -1):                                                       # coques hautes nouees
        for j_, (R_, dz, w_) in enumerate(((5.0, 0, 1.75), (3.6, -1.0, 1.4))):
            c_ = pe(s * 3.4, 5.6 + j_ * 1.4, 14.4 + dz)
            P = [c_ + (s * (math.sin(a) * R_ * .85 + R_ * .30 * (1 - math.cos(a))), .5 * math.sin(a), -math.cos(a) * R_) for a in np.linspace(-.35, TAU - .35, 9)]
            T.append(tag(meche3(P, w_, arg * (1.0 - .1 * j_), None, 34, (.7, 1, 1, 1, 1, 1, .7), .6, dehors=(0, -1, 0)), "head"))
        T.append(tag(net(tube([pe(s * 2.6, 5.8, 8.6), pe(s * 2.9, 5.8, 9.8), pe(s * 3.2, 5.8, 11.0)], [1.9, 2.2, 1.9], 14, M["silver"]), 30), "head"))
    # Diademe : croissant, epingles, perles
    G = pe(0, -9.5, 7.4)
    T += [tag(croissant3(G + (0, -.3, 1.8), 2.5, 1.0, "silver", None, 2.35, .5), "head")] + [tag(q_, "head") for q_ in cabochon(G + (0, -.4, 1.9), .9, .9, "lune", None, (0, -1, .1), .8)]
    for s in (1, -1):
        for i, (l, w_, z) in enumerate(((11.5, 1.05, .24), (9.0, .9, -.10))):
            T.append(petale(G + (s * .9, -.7, .4 - .4 * i), (s, .46, z), (s * .2, -1, .3), l, w_, "silver", None, -.34, .24, .18, 12, 7, t="head"))
        a0 = pe(s * 5.8, 3.2, 9.8)
        for i, (dx, dz) in enumerate(((1.0, .62), (1.0, .16))):              # epingles
            d = unit((s * dx, .16, dz))
            T.append(tag(net(tube([a0 - d * 4, a0 + d * 8], [.24, .30], 6, M["silver"]), 0), "head"))
            T += [tag(q_, "head") for q_ in cabochon(a0 + d * 8.6, .95, .95, "lune" if i else "jade", "silver", (s * .3, -1, 0), .7, seg=.28)]
            if not i:
                T.append(tag(croissant3(a0 + d * 8.6, 2.0, .6, "silver", None, 2.2, .3), "head"))
        p_ = a0 + unit((s, .16, .16)) * 7.4
        for i, l in enumerate((7, 10, 8)):
            q_ = p_ - unit((s, .16, .16)) * (i * 1.1)
            T.append(tag(net(tube([q_, q_ - (0, 0, l)], [.12, .12], 5, M["silver"]), 0), "head"))
            T.append(tag(net(H.blob(tuple(q_ - (0, 0, l + .4)), (.42, .42, .62), "lune" if i == 1 else "nacre", sub=2), 0), "head"))
    log("tete")

    o = []
    k = Corps(o)
    k.base("soie", "nuit", "soie", .3)
    tv, D = k.vt, k.T
    corsage(k, D, lambda a: 142.5 - 12.0 * np.exp(-((np.abs(a) - 1.5) / .55) ** 2) - 7.0 * np.exp(-(a / .40) ** 2), lambda a: 100.0 + 0 * a, "bleu", "silver", .55, .5, 0, .2, None, .6, lisse=.7)
    o += col_croise(k, tv, D, "soie", "silver", (150, 119), 2.9, 1.1)
    corsage(k, D, lambda a: 120.5 - 2.6 * np.exp(-(a / .24) ** 2) + 3.4 * np.exp(-((np.abs(a) - .58) / .30) ** 2), lambda a: 108.0 + 0 * a, "nuit", "silver", 1.1, .7, .4, .3, (.55, .32), .6, "belly", lisse=.9)
    P = tv.onto(D, [(0, 0, 124.8)], (0, -1, 0), 2.4)[0]
    o += [tag(croissant3(P, 3.0, 1.15, "silver", None, 2.3, .6), "chest")] + [tag(q_, "chest") for q_ in cabochon(P + (0, -.2, .2), 1.15, 1.15, "lune", None, (0, -1, 0), .9)]
    # Robe de cour
    o.append(jupe([(13.0, 101), (15.2, 95), (20.0, 78), (27.0, 46), (35.5, 5)], 10, 2.2, "soie", "silver", 1.5, seed=6, m=130, nv=15, nu=90, y=-1.0))
    o.append(jupe([(13.6, 101.5), (16.0, 95), (21.6, 78), (29.0, 48), (37.0, 13)], 8, 2.4, "bleu", "silver", 2.0, 1.25, seed=2, m=120, nv=15, nu=84, y=-1.0, fil=(.7, .42), doublure="voile", ourlet=lambda a: -5 * np.cos(a)))
    o.append(jupe([(14.2, 102), (16.8, 96), (21.8, 84), (25.6, 70)], 7, 1.7, "voile", "silver", 1.2, 1.9, seed=8, m=100, nv=11, nu=70, y=-1.0, fil=(.5, .32), ourlet=lambda a: -9 * cusp(a * 5, .7) + 3))
    obi(k, 102.5, 4.4, "nuit", "silver", 1.6, .9)
    obi(k, 102.5, 1.0, "voile", None, 2.7, .5)
    P = tv.onto(D, [(0, 0, 102.5)], (0, -1, 0), 3.6)[0]
    o += [tag(q_, "pelvis") for q_ in cabochon(P, 2.5, 2.5, "jade", "silver", (0, -1, 0), .8, seg=.7)]
    f = lambda u, w: ((u * 2 - 1) * (4.0 + 1.8 * w), -15.8 - 2.4 * np.clip(w * 7, 0, 1) - 16.5 * w ** .95 - .8 * (1 - (u * 2 - 1) ** 2) + .5 * np.sin(w * 7), 98 - 78 * w - 6 * ogive(u) * w ** 4)
    o.append(pan(f, "nuit", "silver", 26, 13, .4, .8, (0, 40, 80), "skirt", .35, (0, 1, 1, 1), "voile", (.5, .3)))
    for i, z in enumerate((.18, .34, .50, .66, .82)):                       # phases de la lune
        q_ = np.array((0, -18.2 - 16.5 * z ** .95 - 1.2, 98 - 78 * z))
        if i == 2:
            o += [tag(x_, "skirt", .2) for x_ in cabochon(q_, 1.7, 1.7, "lune", "silver", (0, -1, .2), .4, seg=.3)]
        else:
            o.append(tag(croissant3(q_, 1.6, .85 if i in (1, 3) else .5, "silver", None, 2.2, .3, incl=(1 if i < 2 else -1) * PI / 2), "skirt", .1 + .05 * i))
    for s in (1, -1):                                                       # cordons et jades
        P_ = [P + (s * 1.8, .6, -1.5), P + (s * 4.6, -1.8, -9), P + (s * 5.6, -4.0, -20)]
        o += [tag(x_, "skirt", .12) for x_ in corde(P_, .36, "voile", n=26)]
        o += [tag(net(tube([np.array(P_[-1]) + (math.cos(a) * 1.7, 0, -1.6 + math.sin(a) * 1.7) for a in np.linspace(0, TAU, 19)], [.55] * 19, 7, M["jade"]), 0), "skirt", .15)]
        o += [tag(x_, "skirt", .2) for x_ in gland(np.array(P_[-1]) - (0, 0, 4.2), 10, "soie", "silver", 1.1)]
    chausse(k, "nuit", "sombre", 28)
    # Manches de cour, doubles
    k.membre(fourreau(k.b, k.a, (-.05, .95), ([-.05, .3, .6, .95], [6.2, 6.8, 6.5, 6.1]), "soie", None, 5, .5, 16, 40, seed=5, nv=12))
    manche_cour(k, "soie", "silver", "voile", (6.2, 7.8, 11.8, 17.0), 31, bord=1.2)
    manche_cour(k, "bleu", "silver", "nuit", (6.6, 8.0, 10.0, 12.0), 9, (-.5, .55), seed=9, bord=1.0)
    main_nue(o, teint, .80, "souple", "poing")
    # Epaules : petales de lotus
    S = k.a + (.2, 0, .8)
    for q_ in reversed(feuillage(S, (.62, .04, .78), .10, ((.42, 5, 11, 3.6, .9), (.90, 7, 12.5, 3.9, .3)), 7.2, "bleu", "silver", PI * .92, (1, 0, -.4), .26, .30, "pad_l", mats_=("bleu", "voile"))):
        k.membre(q_, "pad_l")
    o.append(col_montant(146.5, 154.5, 9.8, 9.2, "bleu", "silver", 1.4, 1.7, h=lambda u: 2.5 * np.sin(PI * u), doublure="soie"))
    # Disque de lune dans le dos
    c_ = np.array((0, 19.5, 174.0))
    o += [tag(croissant3(c_, 29, 7.2, "silver", None, 2.62, 1.0, n=64), "chest"), tag(croissant3(c_ + (0, -.9, 0), 26.8, 1.0, "lune", None, 2.35, .45, n=60), "chest")]
    for i in range(7):                                                      # les phases, en perles suspendues entre les cornes
        a = PI + (i - 3) * .20
        p_ = c_ + np.array((math.sin(a) * 28, 0, -math.cos(a) * 28))
        o += [tag(x_, "chest") for x_ in cabochon(p_, 1.9 - .28 * abs(i - 3), 1.9 - .28 * abs(i - 3), "lune", "silver", (0, -1, 0), .6, seg=.35)]
    for i in range(9):
        a = (i - 4) * .40
        d = np.array((math.sin(a), 0, -math.cos(a)))
        o.append(tag(pointe([c_ + d * 31.0, c_ + d * 34, c_ + d * (40 - 1.2 * abs(i - 4))], 1.0, .04, "silver", 8, 4, ((0, 1, 0), .5), [.6, 1, .03], 20), "chest"))
    # Rubans celestes
    for s in (1, -1):
        P_ = [(s * 9, 12, 150), (s * 26, 24, 163), (s * 46, 30, 152), (s * 53, 28, 124), (s * 44, 26, 96), (s * 50, 34, 66), (s * 62, 40, 46)]
        o.append(ruban(P_, 3.9, "voile", "silver", (0, 1, .35), "cape", .7, .3, .45, 52, [.5, .9, 1, 1, 1, .95, .7], vrille=[0, .3 * s, .9 * s, .3 * s, -.4 * s, .5 * s, .2 * s], dehors=(0, 24, 110)))
    o += noeud((0, 12.6, 102), "voile", "silver", 1.1, "pelvis", (44, 40), 1)
    o += [to_hand(q_, -1) for q_ in baton_lune3()]
    log("corps")
    return o, T


def baton_lune3():
    L = [poutre([(0, 0, -86), (0, 0, 0), (0, 0, 58)], [1.1, 1.3, 1.5], [1.1, 1.3, 1.5], "nacre", (1, 0, 0), 2.4, 12, 14), pointe([(0, 0, -84), (0, 0, -90), (0, 0, -100)], 1.9, .04, "silver", 10, 6, None, [.8, 1, .5, .03])]
    for z, w in ((-82, 1.9), (-44, 1.8), (-15, 1.9), (15, 1.9), (36, 2.0), (56, 2.5)):
        L.append(poutre([(0, 0, z - 1.3), (0, 0, z + 1.3)], [w], [w], "silver", (1, 0, 0), 2.4, 14, 4))
    for d in range(2):
        q = np.linspace(-13, 13, 70)
        L.append(net(tube(np.stack([np.cos(q * .7 + d * PI) * 1.4, np.sin(q * .7 + d * PI) * 1.4, q], 1), .42, 5, M["voile"]), 0))
    c = np.array((0, 0, 80.0))
    L += [croissant3(c, 17.5, 5.4, "silver", None, 2.5, 1.0, "yz", 50, .35), croissant3(c, 15.6, .9, "lune", None, 2.2, .7, "yz", 46, .35)]
    for i in range(6):
        a = TAU * i / 6
        L.append(petale((math.cos(a) * 1.4, math.sin(a) * 1.4, 57), (math.cos(a) * .85, math.sin(a) * .85, .62), (-math.cos(a), -math.sin(a), .8), 8.5, 2.2, "bleu", "silver", .30, .24, .25, 9, 7))
    L += [net(H.blob(tuple(c), (6.0, 6.0, 6.0), "lune", sub=4), 0), croissant3(c, 8.4, 1.6, "silver", None, 2.3, .7, "xz", 34, -.5)]
    p_ = c + np.array((0, math.sin(2.75) * 17, -math.cos(2.75) * 17))
    L += [q for q in corde([p_, p_ + (0, 1.0, -5), p_ + (0, .6, -10)], .28, "voile", n=14)] + gland(p_ + (0, .6, -10.5), 9, "soie", "silver", 1.1)
    return L

# ------------------------------------------------------------------ Lancement
def apercu(i, cuit=False):
    o, T = globals()["champion%d" % i]()
    log("pieces", len(o) + len(T), "triangles", sum(len(p.vertices) - 2 for q in o + T for p in q.data.polygons))
    if cuit:
        assemble3(o, i, RES, T)
    seuls = os.environ.get("MOBA_VUES")
    c = (0, 0, 98)
    for n, a, e, d, res, t in (("face", -78, 6, 560, (820, 1000), c), ("trois_quarts", -45, 14, 560, (820, 1000), c), ("dos", 118, 22, 560, (820, 1000), c), ("jeu", -90, 56, 900, (560, 560), (0, 0, 90)), ("portrait", -62, 5, 150, (820, 820), (3, 0, 158))):
        if not seuls or n in seuls.split(","):
            lumieres("C%d_%s" % (i, n), t, d, a, e, res, 24, 24)


if __name__ == "__main__":
    for what in sys.argv[sys.argv.index("--") + 1:]:
        apercu(int(what[-1]), what.startswith("champion"))
    log("FINI")
