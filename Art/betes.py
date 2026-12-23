"""Os, poids et animations de chaque creature du jeu.  Voir squelette.py pour le repere et les commandes."""
import os
import sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from squelette import *

S = math.sin
C = math.cos


def on(u, dec=0.0, n=1):
    """Onde de periode 1 : sinus a n cycles, decalee."""
    return S(TAU * (n * u + dec))


def bosse(u, a, b, c, d):
    """0 -> 1 entre a et b, 1 -> 0 entre c et d (raccords doux)."""
    def m(x, p, q):
        x = min(1, max(0, (x - p) / max(q - p, 1e-6)))
        return x * x * (3 - 2 * x)
    return m(u, a, b) * (1 - m(u, c, d))


def cle(u, *K):
    """Courbe passant par des cles (instant, valeur) : cubique sans depassement."""
    if u <= K[0][0]:
        return K[0][1]
    if u >= K[-1][0]:
        return K[-1][1]
    T, V = [k[0] for k in K], [k[1] for k in K]
    n = len(K)
    d = [(V[i + 1] - V[i]) / (T[i + 1] - T[i]) for i in range(n - 1)]
    m = [0.0] * n
    for i in range(1, n - 1):
        m[i] = 0.0 if d[i - 1] * d[i] <= 0 else 2 * d[i - 1] * d[i] / (d[i - 1] + d[i])
    i = max(j for j in range(n - 1) if T[j] <= u)
    h = T[i + 1] - T[i]
    s = (u - T[i]) / h
    return (2 * s ** 3 - 3 * s * s + 1) * V[i] + (s ** 3 - 2 * s * s + s) * h * m[i] + (3 * s * s - 2 * s ** 3) * V[i + 1] + (s ** 3 - s * s) * h * m[i + 1]


def foulee(u, duty, L, h, talon=28, avant=-14):
    """Un pied sur un cycle : (avance, hauteur, tangage). Pose en u = 0, glisse avec le sol, se decolle a u = duty."""
    u %= 1.0
    if u < duty:
        s = u / duty
        return L * (.5 - s), 0.0, avant * (1 - min(1, s / .18)) + talon * max(0, (s - .72) / .28) ** 1.6
    s = (u - duty) / (1 - duty)
    m = -L * (1 - duty) / duty
    x = (2 * s ** 3 - 3 * s * s + 1) * (-L / 2) + (s ** 3 - 2 * s * s + s) * m + (3 * s * s - 2 * s ** 3) * (L / 2) + (s ** 3 - s * s) * m
    return x, h * S(PI * s ** .85) ** 1.15, cle(s, (0, talon), (.22, talon * 1.45), (.7, avant * .4), (1, avant))


# ================================================================== Quadrupedes
class Quadri:
    """Quatre pattes : quatre noms de chaines, positions au repos, cinematique inverse."""

    def __init__(s, O, av, ar, haut, flanc=20):
        """av / ar : dict(boule, cheville[, jarret]) du cote gauche."""
        s.O, s.av, s.ar, s.haut, s.flanc = O, av, ar, haut, flanc

    def patte(s, p, ou, dx=0, dy=0, dz=0, pitch=0, poi=1.0):
        """ou : AVG, AVD, ARG, ARD. Deplacement du pied par rapport au repos."""
        k = np.array((1, 1 if ou[2] == "G" else -1, 1))
        c = "_" + ou[2]
        q = s.av if ou[:2] == "AV" else s.ar
        b0, a0 = np.array(q["boule"], float) * k, np.array(q["cheville"], float) * k
        b = b0 + (dx, dy, dz)
        a = b + ry(math.radians(pitch)) @ (a0 - b0)
        if ou[:2] == "AV":
            p.r("Omoplate" + c, p=-dx * .16)
            p.ik2("Bras" + c, "Avbras" + c, a, (-1, 0, 0))
            p.plat("PatteAv" + c, p=pitch)
        else:
            pm = pitch * .75 - dx * .38 + dz * .5
            j0 = np.array(q["jarret"], float) * k
            j_ = a + ry(math.radians(pm)) @ (j0 - a0)
            p.ik2("Cuisse" + c, "Jambe" + c, j_, (1, 0, 0))
            p.plat("Metat" + c, p=pm)
            p.plat("PatteAr" + c, p=pitch)

    def pas(s, p, u, ordre, duty, L, h, ecart=0, **kw):
        for ou, dec in ordre.items():
            x, z, r = foulee(u - dec, duty[ou[:2]] if isinstance(duty, dict) else duty, L, h, **kw)
            s.patte(p, ou, x, -ecart if ou[2] == "G" else ecart, z, r)

    def pose(s, p, **kw):
        for ou in ("AVG", "AVD", "ARG", "ARD"):
            s.patte(p, ou, **kw.get(ou, {}))


def queue(p, u, n, amp, dec=.12, haut=0, cyc=1):
    for i in range(n):
        p.r("Queue%d" % (i + 1), p=haut * (1 - i * .3) + amp * .35 * on(u, -i * dec + .2, cyc), y=amp * on(u, -i * dec, cyc))


def felin(O, Q, e=1.0, queue_n=2, chien=False):
    """Animations d'un quadrupede coureur (lynx, loup). e : echelle des deplacements."""

    def repos(p, u, t):
        b = on(u, 0, 2)                                         # souffle : deux respirations par boucle
        p.d("Bassin", x=1.2 * e * on(u), z=(-1.0 + .7 * b) * e)
        p.r("Bassin", r=1.6 * on(u, .1))
        p.r("Ventre", p=.8 * b).r("Thorax", p=-1.4 * b, r=-1.4 * on(u, .1))
        reg = cle(u, (0, 0), (.16, 0), (.26, 17), (.46, 15), (.58, -13), (.76, -11), (.88, 0), (1, 0))      # le regard se promene
        p.r("Cou", p=1.2 * b, y=reg * .45).r("Tete", p=1.5 - 1.2 * b, y=reg * .55, r=reg * .16)
        for c, k in (("_G", 1), ("_D", -1)):
            f = bosse(u, .30 if k > 0 else .62, .32 if k > 0 else .64, .34 if k > 0 else .66, .39 if k > 0 else .71)
            p.r("Oreille" + c, p=16 * f + 1.5 * b, r=9 * f * k)
        queue(p, u, queue_n, 13, .14, -3)
        Q.pose(p)

    def marche(p, u, t):
        L, h = 74 * e, 15 * e
        w = on(u, .02)                                          # balancement gauche / droite, une fois par cycle
        p.d("Bassin", y=2.2 * e * w, z=(-3.2 + 1.6 * on(u, .06, 2)) * e)
        p.r("Bassin", y=-3.5 * on(u, .30), r=4.0 * w)
        p.r("Ventre", y=3.0 * on(u, .30), r=-1.5 * w).r("Thorax", y=4.0 * on(u, .33), r=-3.5 * on(u, .10), p=1.5 * on(u, .31, 2))
        p.r("Cou", p=5 + 2.2 * on(u, .05, 2), y=-2.4 * on(u, .33)).r("Tete", p=-4 - 2.4 * on(u, -.02, 2), y=-2 * on(u, .33))
        for c in ("_G", "_D"):
            p.r("Oreille" + c, p=5 + 2 * on(u, .1, 2))
        queue(p, u, queue_n, 10, .13, 2)
        Q.pas(p, u, {"ARG": 0, "AVG": .24, "ARD": .5, "AVD": .74}, .64, L, h, 2.5 * e)

    def course(p, u, t):
        L, h = 66 * e, 25 * e
        f = C(TAU * (u - .97))                                  # +1 : dos rond, pattes rassemblees ; -1 : corps etire
        g = C(TAU * (u - .20))                                  # avant leve pendant la poussee des posterieurs
        p.d("Bassin", x=5 * e * on(u, -.10), z=(1.5 + 4.5 * C(2 * TAU * (u - .44))) * e)
        p.r("Bassin", p=-9 * f - 5 * g)
        p.r("Ventre", p=11 * f).r("Thorax", p=11 * f - 1.5 * g)
        p.r("Cou", p=4 - 8 * f + 3 * g).r("Tete", p=-5 - 5 * f + 3 * g)
        for c in ("_G", "_D"):
            p.r("Oreille" + c, p=-26 - 6 * f)
        queue(p, u, queue_n, 5, .1, -9 - 8 * f)
        Q.pas(p, u, {"ARG": 0, "ARD": .10, "AVD": .47, "AVG": .59}, .31, L, h, 2 * e, talon=34, avant=-20)

    def attaque(k):
        """Coup de patte : appui arriere, detente, griffes en travers. k = -1 patte droite, 1 patte gauche. Contact a 40 %."""
        def f(p, u, t):
            a = cle(u, (0, 0), (.24, 1), (.40, 0), (1, 0))      # armement
            d = cle(u, (0, 0), (.24, -.25), (.40, 1), (.55, .85), (1, 0))      # detente
            p.d("Bassin", x=(-9 * a + 17 * d) * e, z=(-9 * a + 1 * d) * e, y=-3 * k * a * e)
            p.r("Bassin", p=-7 * a + 5 * d, y=5 * k * a - 6 * k * d)
            p.r("Ventre", p=-5 * a, y=5 * k * a - 6 * k * d).r("Thorax", p=-7 * a + 8 * d, y=5 * k * a - 7 * k * d, r=-9 * k * a + 8 * k * d)
            p.r("Cou", p=6 * a - 8 * d, y=-6 * k * a + 8 * k * d).r("Tete", p=4 * a - 6 * d, y=-6 * k * a + 7 * k * d)
            for c in ("_G", "_D"):
                p.r("Oreille" + c, p=-34 * bosse(u, 0, .15, .7, 1))
            queue(p, u, queue_n, 9, .1, -14 * a + 10 * d)
            F = "AVG" if k > 0 else "AVD"
            lev = bosse(u, .05, .22, .44, .62)
            px = cle(u, (0, 0), (.24, -4), (.33, 34), (.42, 46), (.55, 26), (.70, 6), (1, 0))
            pz = cle(u, (0, 0), (.24, 46), (.33, 58), (.42, 26), (.55, 6), (.68, 0), (1, 0))
            py = cle(u, (0, 0), (.24, 12), (.33, 9), (.42, -17), (.55, -12), (.70, 0), (1, 0)) * k
            G = {F: dict(dx=px * e, dy=py * e, dz=pz * e, pitch=-38 * lev + 62 * bosse(u, .30, .40, .44, .6))}
            Q.pose(p, **G)
        return f

    def morsure(p, u, t):
        """Coup de gueule : la tete part, mord et secoue."""
        a = cle(u, (0, 0), (.22, 1), (.38, 0), (1, 0))
        d = cle(u, (0, 0), (.22, -.2), (.40, 1), (.58, .8), (1, 0))
        s_ = bosse(u, .40, .46, .60, .78) * S(TAU * u * 5.0)
        p.d("Bassin", x=(-9 * a + 20 * d) * e, z=(-7 * a - 4 * d) * e)
        p.r("Bassin", p=-4 * a + 3 * d).r("Ventre", p=-3 * a).r("Thorax", p=-5 * a + 10 * d)
        p.r("Cou", p=-14 * a + 12 * d, y=5 * s_).r("Tete", p=-10 * a + 4 * d, y=9 * s_, r=13 * s_)
        for c in ("_G", "_D"):
            p.r("Oreille" + c, p=-30 * bosse(u, 0, .15, .7, 1))
        queue(p, u, queue_n, 9, .1, -10 * a + 8 * d)
        Q.pose(p, AVG=dict(dx=16 * d * e * bosse(u, .24, .4, .7, 1), dz=9 * e * bosse(u, .24, .31, .33, .40)))

    def bond(p, u, t):
        """Detente, vol etire, reception."""
        v = bosse(u, .0, .22, .70, .98)                         # en l'air
        f = cle(u, (0, .9), (.18, -.6), (.45, -1), (.72, -.1), (.90, .9), (1, .5))      # dos : rond puis etire
        p.d("Bassin", z=(cle(u, (0, -12), (.16, 8), (.42, 34), (.70, 18), (.90, -8), (1, -7))) * e, x=6 * e * v)
        p.r("Bassin", p=cle(u, (0, -4), (.16, -20), (.42, -6), (.72, 14), (.92, 4), (1, 0)) - 6 * f)
        p.r("Ventre", p=8 * f).r("Thorax", p=8 * f)
        p.r("Cou", p=-6 * f + 4 * v).r("Tete", p=-8 * v - 3 * f)
        for c in ("_G", "_D"):
            p.r("Oreille" + c, p=-34 * v)
        queue(p, u, queue_n, 0, 0, -16 * v)
        x_, z_ = cle(u, (0, -4), (.16, 26), (.42, 50), (.70, 46), (.86, 26), (1, 8)) * e, cle(u, (0, 6), (.16, 40), (.42, 62), (.70, 30), (.84, 0), (1, 0)) * e
        for q, dec in (("AVG", 5), ("AVD", -5)):
            Q.patte(p, q, x_ + dec * e, -dec * .3 * e, z_ + dec * .8 * v * e, cle(u, (0, 0), (.2, 40), (.5, 22), (.75, -16), (.9, 0), (1, 0)))
        x_, z_ = cle(u, (0, 4), (.16, -26), (.42, -46), (.62, -30), (.80, 8), (.94, 16), (1, 10)) * e, cle(u, (0, 0), (.12, 4), (.42, 42), (.66, 40), (.84, 12), (.93, 0), (1, 0)) * e
        for q, dec in (("ARG", 4), ("ARD", -4)):
            Q.patte(p, q, x_ + dec * e, 0, z_ + dec * .8 * v * e, cle(u, (0, 0), (.14, 50), (.42, 74), (.66, 40), (.86, 0), (1, 0)))

    def mort(p, u, t):
        """Les pattes cedent, le corps bascule sur le flanc et s'immobilise."""
        a = cle(u, (0, 0), (.18, .25), (.62, 1), (1, 1))
        reb = bosse(u, .60, .68, .70, .84)
        p.d("Bassin", x=-8 * e * a, y=-16 * e * a, z=-(Q.haut - Q.flanc) * cle(u, (0, 0), (.22, .22), (.60, 1), (1, 1)) + 2.5 * e * reb)
        p.r("Bassin", p=6 * bosse(u, .05, .3, .4, .7), r=88 * a - 3 * reb, y=-6 * a)
        p.r("Ventre", y=-5 * a).r("Thorax", y=-6 * a, p=10 * bosse(u, .1, .3, .45, .7))
        p.r("Cou", p=22 * bosse(u, .05, .30, .5, .8) + 6 * a, y=-10 * a, r=6 * a).r("Tete", p=12 * a, y=-12 * a)
        for c, k in (("_G", 1), ("_D", -1)):
            p.r("Oreille" + c, p=-22 * a)
            p.r("Bras" + c, p=(-16 - 12 * k) * a + 20 * bosse(u, .05, .25, .4, .65)).r("Avbras" + c, p=(34 + 10 * k) * a).r("PatteAv" + c, p=36 * a)
            p.r("Cuisse" + c, p=(-10 + 13 * k) * a - 18 * bosse(u, .05, .25, .4, .65)).r("Jambe" + c, p=(16 - 8 * k) * a).r("Metat" + c, p=-14 * a).r("PatteAr" + c, p=30 * a)
        queue(p, 0, queue_n, 0, 0, 12 * a)
    clips = [Clip("Repos", 4.0, repos), Clip("Marche", .92, marche, vitesse=74 * e / .64 / .92), Clip("Course", .50, course, vitesse=66 * e / .31 / .50),
             Clip("Attaque", .70, attaque(-1), False), Clip("Attaque2", .70, morsure if chien else attaque(1), False), Clip("Bond", .55, bond, False), Clip("Mort", 1.1, mort, False)]
    return clips


def lynx():
    M_ = Modele("C_Lynx")
    O = Os()
    O("Racine", None, (0, 0, 0), (0, 0, 10), 1, "-")
    O("Bassin", "Racine", (-40, 0, 82), (-20, 0, 80), 21)
    O("Ventre", "Bassin", (-20, 0, 80), (8, 0, 79), 18)
    O("Thorax", "Ventre", (8, 0, 79), (38, 0, 90), 23)
    O("Cou", "Thorax", (38, 0, 90), (66, 0, 107), 20)
    O("Tete", "Cou", (66, 0, 107), (100, 0, 110), 17)
    O.pair("Oreille", "Tete", (73, 9, 121), (69, 17, 158), 5)
    O("Queue1", "Bassin", (-56, 0, 87), (-72, 0, 94), 9)
    O("Queue2", "Queue1", (-72, 0, 94), (-92, 0, 84), 8)
    O.pair("Omoplate", "Thorax", (24, 11, 98), (33, 13, 78), 11, "AV")
    O.pair("Bras", "Omoplate", (33, 13, 78), (30, 14.5, 50), 11, "AV")
    O.pair("Avbras", "Bras", (30, 14.5, 50), (37, 14.5, 14), 8, "AV")
    O.pair("PatteAv", "Avbras", (37, 14.5, 14), (52, 14.5, 4), 8, "AV")
    O.pair("Cuisse", "Bassin", (-42, 14, 76), (-27, 15, 45), 13, "AR")
    O.pair("Jambe", "Cuisse", (-27, 15, 45), (-52, 15, 25), 8, "AR")
    O.pair("Metat", "Jambe", (-52, 15, 25), (-46, 15, 9), 7, "AR")
    O.pair("PatteAr", "Metat", (-46, 15, 9), (-28, 15, 4), 8, "AR")
    O("Etoffe1", "Thorax", (37, 20, 114), (14, 26, 113), 6, "ET")
    O("Etoffe2", "Etoffe1", (14, 26, 113), (-19, 31, 107), 6, "ET")
    x, y, z = M_.P.T
    g = np.full(len(M_.P), "", object)
    j_ = M_.patte() != 0
    for c, k in (("_G", y > 0), ("_D", y <= 0)):
        g[j_ & k & (x > -8)] = "AV" + c
        g[j_ & k & (x <= -8)] = "AR" + c
    g[M_.piece() == 4] = "ET"
    W = poids(M_, O, g)
    Q = Quadri(O, dict(boule=(46, 14.5, 0), cheville=(37, 14.5, 14)), dict(boule=(-33, 15, 0), cheville=(-46, 15, 9), jarret=(-52, 15, 25)), 82)
    return "C_Lynx", M_, O, W, [etoffe(c, O) for c in felin(O, Q)]


def etoffe(c, O, amp=1.0):
    """Ajoute le flottement des rubans a un clip."""
    f = c.f
    fort = {"Repos": .35, "Marche": .8, "Course": 1.5, "Bond": 1.8}.get(c.nom, 1.0) * amp

    def g(p, u, t):
        f(p, u, t)
        n = 2 if c.nom != "Mort" else 0
        lev = {"Course": 12, "Bond": 18, "Marche": 4}.get(c.nom, 0)
        for i, o in enumerate(("Etoffe1", "Etoffe2")):
            if o in O.nom:
                p.r(o, p=(-lev * .4 + 5 * on(u, .1 - i * .2, n)) * fort, y=5 * on(u, -i * .22, n) * fort)
    c.f = g
    return c


def groupes(M_, jambes=True, bras=True, x0=None):
    """Groupes de sommets d'apres les etiquettes du modele : BRD, BRG, ET (etoffe), J_G, J_D."""
    g = np.full(len(M_.P), "", object)
    y = M_.P[:, 1]
    if jambes:
        j_ = M_.patte() != 0
        g[j_ & (y > 0)], g[j_ & (y <= 0)] = "J_G", "J_D"
    if bras:
        g[M_.piece() == 1], g[M_.piece() == 2] = "B_D", "B_G"
    g[M_.piece() == 4] = "ET"
    return g


def loup():
    M_ = Modele("Wolf")
    O = Os()
    O("Racine", None, (0, 0, 0), (0, 0, 10), 1, "-")
    O("Bassin", "Racine", (-32, 0, 57), (-16, 0, 58), 15)
    O("Ventre", "Bassin", (-16, 0, 58), (4, 0, 59), 14)
    O("Thorax", "Ventre", (4, 0, 59), (26, 0, 65), 17)
    O("Cou", "Thorax", (26, 0, 65), (42, 0, 73), 14)
    O("Tete", "Cou", (42, 0, 73), (74, 0, 69), 12)
    O.pair("Oreille", "Tete", (41, 10, 84), (37, 12, 95), 4)
    O("Queue1", "Bassin", (-46, 0, 60), (-68, 0, 53), 10)
    O("Queue2", "Queue1", (-68, 0, 53), (-90, 0, 46), 9)
    O("Queue3", "Queue2", (-90, 0, 46), (-118, 0, 38), 8)
    O.pair("Omoplate", "Thorax", (18, 9, 70), (25, 11, 50), 9, "AV")
    O.pair("Bras", "Omoplate", (25, 11, 50), (17, 12.5, 29), 9, "AV")
    O.pair("Avbras", "Bras", (17, 12.5, 29), (26, 12.5, 9), 6, "AV")
    O.pair("PatteAv", "Avbras", (26, 12.5, 9), (39, 12.5, 3), 6, "AV")
    O.pair("Cuisse", "Bassin", (-34, 11, 52), (-24, 12.5, 29), 10, "AR")
    O.pair("Jambe", "Cuisse", (-24, 12.5, 29), (-42, 12.5, 16), 6, "AR")
    O.pair("Metat", "Jambe", (-42, 12.5, 16), (-38, 12.5, 6), 5, "AR")
    O.pair("PatteAr", "Metat", (-38, 12.5, 6), (-23, 12.5, 3), 6, "AR")
    x, y, z = M_.P.T
    g = np.full(len(M_.P), "", object)
    j_ = M_.patte() != 0
    for c, k in (("_G", y > 0), ("_D", y <= 0)):
        g[j_ & k & (x > -2)] = "AV" + c
        g[j_ & k & (x <= -2)] = "AR" + c
    W = poids(M_, O, g)
    Q = Quadri(O, dict(boule=(33, 12.5, 0), cheville=(26, 12.5, 9)), dict(boule=(-29, 12.5, 0), cheville=(-38, 12.5, 6), jarret=(-42, 12.5, 16)), 57, 17)
    return "Wolf", M_, O, W, felin(O, Q, .66, 3, True)


# ================================================================== Bipedes
class Deux:
    """Deux jambes : pied pose au sol, genou vers l'avant."""

    def __init__(s, O, boule, cheville):
        s.O, s.b, s.a = O, np.array(boule, float), np.array(cheville, float)

    def pied(s, p, c, dx=0, dy=0, dz=0, pitch=0, ouvre=0):
        k = 1 if c == "_G" else -1
        m = np.array((1, k, 1))
        b = s.b * m + (dx, dy * k, dz)
        a = b + ry(math.radians(pitch)) @ (s.a * m - s.b * m)
        p.ik2("Cuisse" + c, "Jambe" + c, a, (1, .18 * k + ouvre * k, 0))
        p.plat("Pied" + c, p=pitch)

    def pose(s, p, **kw):
        for c in ("_G", "_D"):
            s.pied(p, c, **kw.get(c[1], {}))

    def pas(s, p, u, duty, L, h, **kw):
        """Gauche pose en u = 0, droite en u = .5."""
        for c, d in (("_G", 0), ("_D", .5)):
            x, z, r = foulee(u - d, duty, L, h, **kw)
            s.pied(p, c, x, 0, z, r)


def balance(p, u, A, coude, dec=.0, ouv=0):
    """Bras opposes aux jambes. A : amplitude, coude : pliure (negatif : avant-bras vers l'avant)."""
    for c, k in (("_G", 1), ("_D", -1)):
        w = C(TAU * (u - dec)) * k                              # +1 : jambe du meme cote en avant, donc bras en arriere
        p.r("Bras" + c, p=A * w, r=-ouv * k).r("Avbras" + c, p=-coude - .35 * A * max(0, -w))


def suit(p, L, dec, amp, u, cyc=1, lev=0):
    """Chaine d'etoffe : ondule avec retard, se souleve de lev."""
    for i, o in enumerate(L):
        if o in p.O.nom:
            p.r(o, p=lev * (1 - .25 * i) + amp * on(u, dec - i * .16, cyc), r=.5 * amp * on(u, dec + .3 - i * .16, cyc))


def ours():
    M_ = Modele("C_Ours")
    O = Os()
    O("Racine", None, (0, 0, 0), (0, 0, 10), 1, "-")
    O("Bassin", "Racine", (0, 0, 98), (0, 0, 112), 46)
    O("Ventre", "Bassin", (0, 0, 112), (-4, 0, 152), 46)
    O("Torse", "Ventre", (-4, 0, 152), (-4, 0, 192), 44)
    O("Cou", "Torse", (-2, 0, 200), (10, 0, 216), 28)
    O("Tete", "Cou", (10, 0, 216), (40, 0, 236), 34)
    O.pair("Oreille", "Tete", (10, 28, 246), (6, 40, 264), 9)
    O.pair("Bras", "Torse", (-3, 48, 192), (12, 82, 138), 20, "B|")
    O.pair("Avbras", "Bras", (12, 82, 138), (48, 72, 110), 18, "B")
    O.pair("Main", "Avbras", (48, 72, 110), (78, 64, 92), 16, "B")
    O.pair("Cuisse", "Bassin", (0, 30, 92), (6, 33, 52), 20, "J|")
    O.pair("Jambe", "Cuisse", (6, 33, 52), (-2, 34, 16), 19, "J")
    O.pair("Pied", "Jambe", (-2, 34, 16), (36, 34, 7), 13, "J")
    O("Noeud", "Torse", (45, 0, 196), (55, 0, 155), 10, "ET")
    for i, q in enumerate(O.grp):
        if q:
            O.grp[i] = q.replace("|_G", "_G|").replace("|_D", "_D|")
    W = poids(M_, O, groupes(M_), net=2.2, lisse=10)
    D = Deux(O, (14, 34, 0), (-2, 34, 16))

    def repos(p, u, t):
        b = on(u, 0, 2)
        p.d("Bassin", y=3 * on(u), z=-1.5 + .8 * b).r("Bassin", r=1.5 * on(u))
        p.r("Ventre", p=.8 * b, r=-1.0 * on(u)).r("Torse", p=-1.8 * b, r=-1.2 * on(u))
        reg = cle(u, (0, 0), (.14, 0), (.26, 20), (.44, 18), (.60, -18), (.80, -16), (.92, 0), (1, 0))
        p.r("Cou", y=reg * .4, p=1.5 * b).r("Tete", y=reg * .6, r=reg * .35, p=-1.5 * b)      # il penche la tete, en peluche
        for c, k in (("_G", 1), ("_D", -1)):
            p.r("Bras" + c, p=2.5 * b, r=-2.0 * k * (1 + b)).r("Avbras" + c, p=-3 * b).r("Main" + c, p=5 * on(u, .1, 2))
        suit(p, ["Noeud"], .2, 3, u, 2)
        D.pose(p)

    def marche(p, u, t):
        w = on(u, .02)
        p.d("Bassin", y=8 * w, z=-6 + 4 * C(2 * TAU * (u - .30))).r("Bassin", r=5.5 * w, y=-5 * C(TAU * u), p=3)
        p.r("Ventre", r=-3 * w, y=3 * C(TAU * u)).r("Torse", r=-5 * w, y=6 * C(TAU * u), p=2)
        p.r("Cou", r=2 * w, y=-3 * C(TAU * u)).r("Tete", r=5 * on(u, -.08), p=-3 + 2 * on(u, .1, 2))
        balance(p, u, 20, 6, .03, 3)
        suit(p, ["Noeud"], .1, 6, u, 2, 4)
        D.pas(p, u, .62, 62, 15, talon=22, avant=-12)

    def course(p, u, t):
        w = on(u, .02)
        p.d("Bassin", y=6 * w, z=-5 + 8 * C(2 * TAU * (u - .43))).r("Bassin", r=5 * w, y=-8 * C(TAU * u), p=9)
        p.r("Ventre", r=-3 * w, y=4 * C(TAU * u), p=5).r("Torse", r=-5 * w, y=10 * C(TAU * u), p=6)
        p.r("Cou", y=-5 * C(TAU * u), p=-8).r("Tete", r=4 * on(u, -.08), p=-10 + 3 * on(u, .1, 2))
        for c in ("_G", "_D"):
            p.r("Oreille" + c, p=-14 + 6 * on(u, .1, 2))
        balance(p, u, 40, 26, .03, 7)
        suit(p, ["Noeud"], .1, 9, u, 2, 14)
        D.pas(p, u, .42, 96, 26, talon=34, avant=-14)

    def massue(p, u, t):
        """Les deux pattes levees au-dessus de la tete, puis ecrasement."""
        a = cle(u, (0, 0), (.26, 1), (.31, .95), (.40, 0), (1, 0))
        d = cle(u, (0, 0), (.26, -.2), (.40, 1), (.58, .9), (1, 0))
        p.d("Bassin", x=-10 * a + 16 * d, z=5 * a - 16 * d).r("Bassin", p=-8 * a + 12 * d)
        p.r("Ventre", p=-9 * a + 14 * d).r("Torse", p=-14 * a + 18 * d).r("Cou", p=9 * a - 8 * d).r("Tete", p=14 * a - 10 * d)
        for c, k in (("_G", 1), ("_D", -1)):
            p.r("Bras" + c, p=-118 * a - 30 * d, r=(-14 * a + 16 * d) * k, y=-10 * k * d).r("Avbras" + c, p=-34 * a - 10 * d).r("Main" + c, p=-22 * a + 26 * d)
            p.r("Oreille" + c, p=-18 * a + 16 * d)
        suit(p, ["Noeud"], .0, 0, u, 1, 16 * d)
        D.pose(p, G=dict(dx=-6 * bosse(u, 0, .2, .8, 1)), D=dict(dx=20 * bosse(u, .24, .38, .7, 1), dz=9 * bosse(u, .24, .30, .32, .39)))

    def revers(p, u, t):
        """Grand revers de ciseaux de la patte droite."""
        a = cle(u, (0, 0), (.25, 1), (.40, 0), (1, 0))
        d = cle(u, (0, 0), (.25, -.2), (.40, 1), (.60, .85), (1, 0))
        p.d("Bassin", x=-6 * a + 14 * d, z=-4 * a - 7 * d).r("Bassin", y=-14 * a + 18 * d)
        p.r("Ventre", y=-14 * a + 16 * d, p=4 * d).r("Torse", y=-18 * a + 22 * d, p=-4 * a + 8 * d).r("Cou", y=16 * a - 20 * d).r("Tete", y=18 * a - 24 * d)
        p.r("Bras_D", p=-46 * a - 62 * d, r=52 * a - 6 * d, y=-30 * a + 44 * d).r("Avbras_D", p=-34 * a - 4 * d).r("Main_D", p=-16 * a + 6 * d, y=18 * d)
        p.r("Bras_G", p=14 * a + 22 * d, r=-14 * a - 10 * d).r("Avbras_G", p=-14)
        suit(p, ["Noeud"], .0, 0, u, 1, 10 * d)
        D.pose(p, D=dict(dx=14 * bosse(u, .22, .36, .7, 1), dz=8 * bosse(u, .22, .29, .30, .37)))

    def appel(p, u, t):
        """Il tombe du ciel sur ses pattes, se redresse et ecarte les bras en grognant."""
        z = cle(u, (0, 160), (.16, 0), (1, 0))
        k_ = bosse(u, .12, .22, .30, .48)                       # ecrasement
        g = bosse(u, .40, .55, .80, 1)
        p.d("Racine", z=z).d("Bassin", z=-30 * k_).r("Bassin", p=16 * k_ - 5 * g)
        p.r("Ventre", p=14 * k_ - 7 * g).r("Torse", p=16 * k_ - 12 * g).r("Cou", p=-8 * k_ - 3 * g).r("Tete", p=6 * k_ - 4 * g, r=6 * g * S(TAU * u * 9))
        for c, k in (("_G", 1), ("_D", -1)):
            p.r("Bras" + c, p=20 * k_ - 26 * g, r=(-24 * k_ - 46 * g) * k).r("Avbras" + c, p=-20 * k_ - 26 * g).r("Main" + c, p=-10 * g)
        D.pose(p, G=dict(dz=z), D=dict(dz=z))

    def mort(p, u, t):
        """Il vacille, s'assoit et s'affaisse sur le dos, comme une peluche vide."""
        a, b = cle(u, (0, 0), (.45, 1), (1, 1)), cle(u, (.30, 0), (.72, 1), (.80, .95), (.88, 1), (1, 1))
        p.d("Bassin", x=-14 * a - 8 * b, z=-60 * a - 4 * b).r("Bassin", p=-22 * a - 58 * b, r=6 * on(u, 0, 2) * (1 - a))
        p.r("Ventre", p=16 * a - 12 * b).r("Torse", p=20 * a - 16 * b).r("Cou", p=22 * a - 14 * b).r("Tete", p=26 * a - 20 * b, r=16 * b)
        for c, k in (("_G", 1), ("_D", -1)):
            p.r("Bras" + c, p=14 * a - 24 * b, r=(-10 * a - 44 * b) * k).r("Avbras" + c, p=26 * b).r("Main" + c, p=14 * a)
            p.r("Cuisse" + c, p=-58 * a + 40 * b, r=-9 * k * a).r("Jambe" + c, p=20 * a + 8 * b).r("Pied" + c, p=-18 * b)
    return "C_Ours", M_, O, W, [Clip("Repos", 4.4, repos), Clip("Marche", 1.05, marche, vitesse=62 / .62 / 1.05), Clip("Course", .62, course, vitesse=96 / .42 / .62), Clip("Attaque", .9, massue, False), Clip("Attaque2", .85, revers, False), Clip("Appel", 1.3, appel, False), Clip("Mort", 1.4, mort, False)]


def revenant():
    M_ = Modele("C_Revenant")
    O = Os()
    O("Racine", None, (0, 0, 0), (0, 0, 10), 1, "-")
    O("Bassin", "Racine", (0, 0, 76), (0, 0, 84), 11)
    O("Ventre", "Bassin", (0, 0, 84), (1, 0, 102), 12)
    O("Torse", "Ventre", (1, 0, 102), (-3, 0, 130), 16)
    O("Cou", "Torse", (-3, 0, 131), (14, 0, 139), 5)
    O("Tete", "Cou", (15, 0, 139), (34, 0, 134), 14)
    O("Bras_G", "Torse", (0, 18, 123), (10, 28, 107), 7, "B_G")
    O("Avbras_G", "Bras_G", (10, 28, 107), (37, 28, 106), 5, "B_G")
    O("Main_G", "Avbras_G", (37, 28, 106), (50, 27, 104), 5, "B_G")
    O("Bras_D", "Torse", (0, -18, 123), (-6, -28, 94), 7, "B_D")
    O("Avbras_D", "Bras_D", (-6, -28, 94), (13, -30, 76), 5, "B_D")
    O("Main_D", "Avbras_D", (13, -30, 76), (31, -30, 64), 5, "B_D")
    O.pair("Cuisse", "Bassin", (0, 10, 72), (9, 12, 38), 7, "J")
    O.pair("Jambe", "Cuisse", (9, 12, 38), (-4, 12, 8), 6, "J")
    O.pair("Pied", "Jambe", (-4, 12, 8), (13, 12, 2), 5, "J")
    O("Cape1", "Torse", (-12, 0, 130), (-21, 0, 96), 16, "ET")
    O("Cape2", "Cape1", (-21, 0, 96), (-30, 0, 62), 16, "ET")
    O.pair("JupeAv", "Bassin", (9, 7, 76), (14, 9, 22), 11, "ET")
    O.pair("JupeAr", "Bassin", (-9, 7, 76), (-15, 9, 30), 11, "ET")
    for i, n in enumerate(O.nom):
        if n.startswith("Jupe"):
            O.grp[i] = "ET"
    g = groupes(M_)
    W = poids(M_, O, g)
    D = Deux(O, (6, 12, 0), (-4, 12, 8))

    def etf(p, u, lev, amp, cyc=2):
        suit(p, ["Cape1", "Cape2"], .1, amp, u, cyc, lev)
        for c in ("_G", "_D"):
            a = math.degrees(math.asin(max(-1, min(1, p.monde()[O.i("Cuisse" + c)][0][0, 2]))))      # la jupe suit la cuisse
            p.r("JupeAv" + c, p=-min(0, -a) * -.0 + min(0, a) * .9 + .3 * amp * on(u, .2, cyc)).r("JupeAr" + c, p=max(0, a) * .9 + .4 * lev + .3 * amp * on(u, .5, cyc))

    def repos(p, u, t):
        b = on(u, 0, 2)
        p.d("Bassin", y=2 * on(u), z=-2.5 + .8 * b).r("Bassin", r=2 * on(u))
        p.r("Ventre", p=3 + b).r("Torse", p=4 - 1.5 * b, r=-2.5 * on(u)).r("Cou", p=3 * b)
        p.r("Tete", r=cle(u, (0, 0), (.3, 0), (.36, 16), (.40, 11), (.44, 17), (.62, 15), (.68, -5), (.8, 0), (1, 0)), p=4 + 2 * b)      # craquement de nuque
        for c, k in (("_G", 1), ("_D", -1)):
            p.r("Bras" + c, p=4 * on(u, .1 * k, 2), r=-3 * k).r("Avbras" + c, p=4 * on(u, .2, 2)).r("Main" + c, p=9 * on(u, .3 + .2 * k, 2))
        D.pose(p)
        etf(p, u, 0, 2.5)

    def marche(p, u, t):
        """Pas trainant : une jambe raide, l'autre tiree."""
        w = on(u, .02)
        p.d("Bassin", y=4 * w, z=-5 + 2.5 * C(2 * TAU * (u - .3))).r("Bassin", r=5 * w, y=-6 * C(TAU * u), p=5)
        p.r("Ventre", p=8, r=-3 * w).r("Torse", p=9, r=-6 * w, y=8 * C(TAU * u)).r("Cou", p=-6, y=-5 * C(TAU * u)).r("Tete", p=-8 + 5 * on(u, .1, 2), r=9 * on(u, -.1))
        p.r("Bras_G", p=-10 + 8 * C(TAU * u)).r("Avbras_G", p=-4 + 6 * on(u, .1)).r("Main_G", p=10 + 8 * on(u, .2, 2))
        p.r("Bras_D", p=-24 * C(TAU * u)).r("Avbras_D", p=-8).r("Main_D", p=10 * on(u, .3))
        D.pas(p, u, .62, 44, 9, talon=26, avant=-8)
        etf(p, u, 5, 5)

    def course(p, u, t):
        """Course affamee, griffes tendues."""
        w = on(u, .02)
        p.d("Bassin", y=3 * w, z=-6 + 6 * C(2 * TAU * (u - .43)), x=4).r("Bassin", r=5 * w, y=-10 * C(TAU * u), p=14)
        p.r("Ventre", p=12, r=-3 * w).r("Torse", p=10, r=-5 * w, y=12 * C(TAU * u)).r("Cou", p=-14, y=-6 * C(TAU * u)).r("Tete", p=-16 + 6 * on(u, .1, 2), r=6 * on(u, -.1))
        p.r("Bras_G", p=-34 + 16 * C(TAU * u), r=-6).r("Avbras_G", p=-2 + 10 * on(u, .1)).r("Main_G", p=8 * on(u, .2, 2))
        p.r("Bras_D", p=-62 - 16 * C(TAU * u), r=6).r("Avbras_D", p=-12 + 10 * on(u, .6)).r("Main_D", p=-20 + 8 * on(u, .7, 2))
        D.pas(p, u, .38, 74, 20, talon=36, avant=-12)
        etf(p, u, 24, 8)

    def griffe(k):
        def f(p, u, t):
            a = cle(u, (0, 0), (.26, 1), (.40, 0), (1, 0))
            d = cle(u, (0, 0), (.26, -.2), (.40, 1), (.58, .85), (1, 0))
            c, o = ("_G", "_D") if k > 0 else ("_D", "_G")
            p.d("Bassin", x=-7 * a + 14 * d, z=-3 * a - 7 * d).r("Bassin", y=(14 * a - 14 * d) * k, p=6 * d)
            p.r("Ventre", y=(10 * a - 12 * d) * k, p=-6 * a + 10 * d).r("Torse", y=(18 * a - 22 * d) * k, p=-10 * a + 14 * d).r("Cou", y=(-14 * a + 16 * d) * k, p=-6 * d).r("Tete", y=(-14 * a + 18 * d) * k, p=-14 * a + 2 * d, r=10 * d * k)
            if k > 0:
                p.r("Bras_G", p=-62 * a - 28 * d, r=-26 * a + 14 * d, y=-26 * d).r("Avbras_G", p=-44 * a + 24 * d).r("Main_G", p=-30 * a + 34 * d)
            else:
                p.r("Bras_D", p=-128 * a - 52 * d, r=26 * a - 14 * d, y=26 * d).r("Avbras_D", p=-34 * a - 6 * d).r("Main_D", p=-30 * a + 24 * d)
            p.r("Bras" + o, p=22 * a + 26 * d, r=(12 * a) * k).r("Avbras" + o, p=-10 * d)
            D.pose(p, **{c[1]: dict(dx=16 * bosse(u, .22, .36, .7, 1), dz=7 * bosse(u, .22, .29, .30, .37))})
            etf(p, u, 4 + 12 * d, 2)
        return f

    def appel(p, u, t):
        """Il s'arrache a la terre : la main, l'epaule, puis tout le corps."""
        z = cle(u, (0, -138), (.30, -80), (.45, -74), (.75, -6), (.85, 0), (1, 0))
        k_ = 1 - bosse(u, .55, .9, 2, 3)
        p.d("Racine", z=z).d("Bassin", x=-6 * k_).r("Bassin", p=10 * k_, y=10 * on(u, 0, 1.5) * k_)
        p.r("Ventre", p=12 * k_).r("Torse", p=12 * k_, r=10 * on(u, .1, 1.5) * k_).r("Cou", p=-14 * k_).r("Tete", p=-22 * k_, r=14 * on(u, .2, 2) * k_)
        p.r("Bras_G", p=-96 * k_ + 26 * bosse(u, .3, .5, .6, .8), r=-14 * k_).r("Avbras_G", p=-24 * k_).r("Main_G", p=30 * k_)
        p.r("Bras_D", p=-140 * k_ + 40 * bosse(u, .3, .5, .6, .8), r=14 * k_).r("Avbras_D", p=10 * k_).r("Main_D", p=20 * k_)
        etf(p, u, 0, 3)

    def mort(p, u, t):
        """Les os lachent : il s'effondre sur place en tas."""
        a, b = cle(u, (0, 0), (.50, 1), (1, 1)), cle(u, (.15, 0), (.70, 1), (1, 1))
        p.d("Bassin", x=-6 * a, z=-60 * a).r("Bassin", p=18 * a + 24 * b, r=22 * b)
        p.r("Ventre", p=22 * a).r("Torse", p=30 * b, r=-14 * b).r("Cou", p=26 * b).r("Tete", p=34 * b, r=30 * b, y=24 * b).d("Tete", z=-6 * b, x=8 * b)
        p.r("Bras_G", p=30 * a, r=-46 * b).r("Avbras_G", p=30 * b).r("Bras_D", p=20 * a, r=40 * b).r("Avbras_D", p=44 * b)
        for c, k in (("_G", 1), ("_D", -1)):
            p.r("Cuisse" + c, p=-86 * a, r=-18 * k * a).r("Jambe" + c, p=112 * a).r("Pied" + c, p=-24 * a)
            p.r("JupeAv" + c, p=-60 * a).r("JupeAr" + c, p=30 * a)
        p.r("Cape1", p=20 * a - 62 * b).r("Cape2", p=10 * a - 34 * b)
    return "C_Revenant", M_, O, W, [Clip("Repos", 3.6, repos), Clip("Marche", 1.0, marche, vitesse=44 / .62), Clip("Course", .50, course, vitesse=74 / .38 / .5), Clip("Attaque", .75, griffe(-1), False), Clip("Attaque2", .75, griffe(1), False), Clip("Appel", 1.2, appel, False), Clip("Mort", 1.1, mort, False)]


def gland():
    M_ = Modele("C_Gland")
    O = Os()
    O("Racine", None, (0, 0, 0), (0, 0, 10), 1, "-")
    O("Bassin", "Racine", (0, 0, 23), (0, 0, 30), 14)
    O("Torse", "Bassin", (0, 0, 30), (0, 0, 50), 18)
    O("Chapeau", "Torse", (0, 0, 46), (0, 0, 64), 20)
    O("Pousse", "Chapeau", (-1, 0, 65), (-3, 0, 76), 3)
    O("Bras_G", "Torse", (1, 15, 35), (4, 25, 34.5), 4, "B_G")
    O("Avbras_G", "Bras_G", (4, 25, 34.5), (18, 32, 49), 4, "B_G")
    O("Bras_D", "Torse", (1, -15, 35), (3.5, -24, 27), 4, "B_D")
    O("Avbras_D", "Bras_D", (3.5, -24, 27), (19, -28, 37), 4, "B_D")
    O.pair("Cuisse", "Bassin", (1, 7, 22), (3.5, 8.5, 12.5), 5, "J")
    O.pair("Jambe", "Cuisse", (3.5, 8.5, 12.5), (0, 10, 5), 4, "J")
    O.pair("Pied", "Jambe", (0, 10, 5), (8, 10.5, 1), 4, "J")
    O("Ruban", "Chapeau", (-19, 0, 40), (-26, 0, 25), 5, "ET")
    x, y, z = M_.P.T
    g = groupes(M_)
    # la feuille du bout de tige : un petit os a elle
    W = poids(M_, O, g, lisse=4)
    h = (z > 64) & (np.hypot(x, y) < 24) & (g != "ET")
    W[h & (z > 66)] = np.eye(len(O.nom))[O.i("Pousse")]
    D = Deux(O, (4, 10, 0), (0, 10, 5))

    def com(p, u, amp, cyc=2):
        p.r("Pousse", p=amp * on(u, .1, cyc), r=.7 * amp * on(u, .35, cyc)).r("Ruban", p=.6 * amp * on(u, .2, cyc), r=.5 * amp * on(u, 0, cyc))

    def repos(p, u, t):
        b = on(u, 0, 2)
        p.d("Bassin", z=-1 + .7 * b, y=1.2 * on(u)).r("Bassin", r=4 * on(u))
        p.r("Torse", y=cle(u, (0, 0), (.2, 0), (.3, 26), (.5, 24), (.62, -22), (.85, -20), (1, 0)), p=-2 * b).r("Chapeau", p=2 * b, r=-3 * on(u))
        for c, k in (("_G", 1), ("_D", -1)):
            p.r("Bras" + c, r=-8 * k * b).r("Avbras" + c, p=10 * on(u, .1 * k, 2), r=-8 * k * on(u, .2, 2))
        com(p, u, 9)
        D.pose(p)

    def marche(p, u, t):
        w = on(u, .02)
        p.d("Bassin", z=-1.5 + 1.5 * C(2 * TAU * (u - .3)), y=2.2 * w).r("Bassin", r=10 * w, y=-8 * C(TAU * u), p=4)
        p.r("Torse", r=-6 * w, y=8 * C(TAU * u)).r("Chapeau", p=3 * on(u, .15, 2))
        for c, k in (("_G", 1), ("_D", -1)):
            p.r("Bras" + c, p=28 * C(TAU * u) * k).r("Avbras" + c, p=8 * on(u, .1, 2))
        com(p, u, 13)
        D.pas(p, u, .58, 17, 5.5, talon=24, avant=-12)

    def course(p, u, t):
        """Petites jambes a toute allure, bras en l'air."""
        w = on(u, .02)
        p.d("Bassin", z=1.5 + 3.2 * C(2 * TAU * (u - .44)), y=1.6 * w).r("Bassin", r=9 * w, y=-12 * C(TAU * u), p=14)
        p.r("Torse", r=-5 * w, y=12 * C(TAU * u), p=2).r("Chapeau", p=5 * on(u, .15, 2) - 5)
        for c, k in (("_G", 1), ("_D", -1)):
            p.r("Bras" + c, p=34 * C(TAU * u) * k - 14, r=-30 * k).r("Avbras" + c, p=-10 + 14 * on(u, .1, 2), r=-14 * k)
        com(p, u, 18)
        p.r("Pousse", p=-26).r("Ruban", p=40)
        D.pas(p, u, .34, 24, 8, talon=38, avant=-16)

    def attaque(p, u, t):
        """Il se tasse, saute et frappe du chapeau."""
        a = cle(u, (0, 0), (.22, 1), (.40, 0), (1, 0))
        d = cle(u, (0, 0), (.22, -.2), (.40, 1), (.6, .7), (1, 0))
        s_ = 14 * bosse(u, .24, .34, .36, .50)
        p.d("Bassin", z=-7 * a + s_, x=-3 * a + 9 * d).r("Bassin", p=-16 * a + 40 * d).r("Torse", p=-10 * a + 16 * d).r("Chapeau", p=10 * d)
        for c, k in (("_G", 1), ("_D", -1)):
            p.r("Bras" + c, p=-60 * a + 40 * d, r=-30 * k * a)
        com(p, u, 10)
        D.pose(p, G=dict(dz=max(0, s_ * .7), dx=5 * d), D=dict(dz=max(0, s_ * .6), dx=3 * d))

    def appel(p, u, t):
        """Il jaillit du sol en tournant."""
        z = cle(u, (0, -72), (.40, 18), (.62, 0), (1, 0))
        k_ = bosse(u, .55, .66, .70, .9)
        p.d("Racine", z=z).r("Racine", y=cle(u, (0, -360), (.55, 0), (1, 0))).d("Bassin", z=-7 * k_)
        p.r("Torse", p=-8 * k_).r("Chapeau", p=10 * k_)
        for c, k in (("_G", 1), ("_D", -1)):
            p.r("Bras" + c, r=-44 * k * bosse(u, .1, .4, .6, .95), p=-20 * k_)
        com(p, u, 16)
        if u >= .62:
            D.pose(p)

    def mort(p, u, t):
        a = cle(u, (0, 0), (.6, 1), (.72, .92), (.84, 1), (1, 1))
        p.d("Bassin", z=-4 * a, x=-6 * a).r("Bassin", p=-94 * a, r=12 * a).r("Torse", p=-6 * a)
        for c, k in (("_G", 1), ("_D", -1)):
            p.r("Bras" + c, r=-34 * k * a, p=-20 * a).r("Cuisse" + c, p=(-20 - 14 * k) * a + 30 * on(u, 0, 3) * (1 - a)).r("Jambe" + c, p=34 * a)
        p.r("Pousse", p=-34 * a)
    return "C_Gland", M_, O, W, [Clip("Repos", 3.0, repos), Clip("Marche", .56, marche, vitesse=17 / .58 / .56), Clip("Course", .30, course, vitesse=24 / .34 / .30), Clip("Attaque", .6, attaque, False), Clip("Appel", .8, appel, False), Clip("Mort", .8, mort, False)]


def golem():
    M_ = Modele("Golem")
    O = Os()
    O("Racine", None, (0, 0, 0), (0, 0, 10), 1, "-")
    O("Bassin", "Racine", (-2, 0, 55), (-2, 0, 72), 26)
    O("Torse", "Bassin", (-4, 0, 80), (-6, 0, 128), 40)
    O("Tete", "Torse", (22, 0, 124), (46, 0, 124), 19)
    O.pair("Bras", "Torse", (-2, 56, 119), (6, 62, 82), 19)
    O.pair("Avbras", "Bras", (8, 62, 74), (15, 63, 47), 19)
    O.pair("Main", "Avbras", (18, 63, 39), (30, 63, 18), 17)
    O.pair("Cuisse", "Bassin", (-1, 21, 54), (-2, 22, 28), 15)
    O.pair("Pied", "Cuisse", (-2, 23, 20), (14, 25, 8), 14)
    W = poids(M_, O, np.full(len(M_.P), "", object), blocs=True, net=1.0)

    def jambe(p, c, dx, dz, pitch=0):
        k = 1 if c == "_G" else -1
        i = O.i("Cuisse" + c)
        H = p.monde()[i][1]                                     # hanche ; la pierre flotte sur sa lueur, elle peut s'ecarter un peu
        pied0 = O.tete[O.i("Pied" + c)]
        but = pied0 + (dx, 0, dz)
        v = but - H
        l0 = pied0 - O.tete[i]
        p._oriente(i, tourne(l0, v))
        e_ = np.linalg.norm(v) - np.linalg.norm(l0)
        p.D[i] += p.monde()[O.i("Bassin")][0].T @ (unit(v) * e_)
        p._m = None
        p.plat("Pied" + c, p=pitch)

    def pose(p, **kw):
        for c in ("_G", "_D"):
            jambe(p, c, *kw.get(c[1], (0, 0, 0)))

    def pas(p, u, duty, L, h):
        for c, d in (("_G", 0), ("_D", .5)):
            x, z, r = foulee(u - d, duty, L, h, talon=12, avant=-8)
            jambe(p, c, x, z, r)

    def flotte(p, u, A, cyc=2):
        """Les pierres respirent autour de leurs lueurs."""
        for i, n in enumerate(("Bras_G", "Bras_D", "Avbras_G", "Avbras_D", "Main_G", "Main_D", "Tete")):
            p.d(n, z=A * on(u, i * .13, cyc), x=.5 * A * on(u, i * .21, cyc))

    def repos(p, u, t):
        b = on(u, 0, 2)
        p.d("Bassin", z=-1.5 + 1.2 * b, y=2 * on(u)).r("Torse", p=1.5 * b, r=-1.5 * on(u)).r("Tete", y=cle(u, (0, 0), (.2, 0), (.35, 18), (.5, 16), (.66, -16), (.85, -14), (1, 0)), p=-2 * b)
        for c, k in (("_G", 1), ("_D", -1)):
            p.r("Bras" + c, p=3 * b, r=-2 * k * (1 + b)).r("Avbras" + c, p=-3 * b)
        flotte(p, u, 1.3)
        pose(p)

    def marche(p, u, t):
        w = on(u, .02)
        p.d("Bassin", y=6 * w, z=-3 + 3.5 * C(2 * TAU * (u - .3))).r("Bassin", r=6 * w, y=-8 * C(TAU * u), p=4)
        p.r("Torse", r=-7 * w, y=12 * C(TAU * u), p=5).r("Tete", y=-8 * C(TAU * u), p=-6 + 3 * on(u, .1, 2))
        for c, k in (("_G", 1), ("_D", -1)):
            p.r("Bras" + c, p=26 * C(TAU * (u - .03)) * k, r=-4 * k).r("Avbras" + c, p=-10 - 8 * C(TAU * (u - .1)) * -k).r("Main" + c, p=-8)
        flotte(p, u, 1.6)
        pas(p, u, .60, 42, 13)

    def course(p, u, t):
        w = on(u, .02)
        p.d("Bassin", y=5 * w, z=1 + 7 * C(2 * TAU * (u - .43))).r("Bassin", r=6 * w, y=-10 * C(TAU * u), p=10)
        p.r("Torse", r=-8 * w, y=18 * C(TAU * u), p=12).r("Tete", y=-10 * C(TAU * u), p=-18 + 4 * on(u, .1, 2))
        for c, k in (("_G", 1), ("_D", -1)):
            p.r("Bras" + c, p=44 * C(TAU * (u - .03)) * k - 8, r=-8 * k).r("Avbras" + c, p=-26).r("Main" + c, p=-12)
        flotte(p, u, 2.6)
        pas(p, u, .42, 52, 20)

    def poing(k):
        def f(p, u, t):
            a = cle(u, (0, 0), (.28, 1), (.32, .97), (.40, 0), (1, 0))
            d = cle(u, (0, 0), (.28, -.15), (.40, 1), (.60, .92), (1, 0))
            c, o = ("_G", "_D") if k > 0 else ("_D", "_G")
            p.d("Bassin", x=-7 * a + 10 * d, z=3 * a - 9 * d).r("Bassin", p=-6 * a + 9 * d, y=(8 * a - 8 * d) * k)
            p.r("Torse", p=-14 * a + 22 * d, y=(18 * a - 22 * d) * k, r=(-8 * a + 8 * d) * k).r("Tete", p=-4 * a - 12 * d, y=(-14 * a + 16 * d) * k)
            p.r("Bras" + c, p=-140 * a - 62 * d, r=(-10 * a + 10 * d) * k).r("Avbras" + c, p=-24 * a + 2 * d).r("Main" + c, p=-24 * a + 20 * d)
            p.r("Bras" + o, p=22 * a + 16 * d, r=10 * k * a).r("Avbras" + o, p=-14)
            flotte(p, u, 1)
            pose(p, **{c[1]: (12 * bosse(u, .24, .38, .7, 1), 8 * bosse(u, .24, .31, .32, .39), 0)})
        return f

    def ecrase(p, u, t):
        """Les deux poings a la fois."""
        a = cle(u, (0, 0), (.30, 1), (.33, .97), (.41, 0), (1, 0))
        d = cle(u, (0, 0), (.30, -.15), (.41, 1), (.62, .92), (1, 0))
        p.d("Bassin", x=-8 * a + 12 * d, z=5 * a - 13 * d).r("Bassin", p=-8 * a + 12 * d).r("Torse", p=-18 * a + 30 * d).r("Tete", p=-8 * a - 16 * d)
        for c, k in (("_G", 1), ("_D", -1)):
            p.r("Bras" + c, p=-148 * a - 58 * d, r=(6 * a + 8 * d) * k).r("Avbras" + c, p=-20 * a).r("Main" + c, p=-24 * a + 20 * d)
        flotte(p, u, 1)
        pose(p)

    def mort(p, u, t):
        """La lueur s'eteint : les pierres tombent les unes apres les autres."""
        O_ = {n: i for i, n in enumerate(O.nom)}
        a = cle(u, (0, 0), (.45, 1), (.55, .96), (.63, 1), (1, 1))
        b = cle(u, (.08, 0), (.60, 1), (.70, .97), (.78, 1), (1, 1))
        p.d("Bassin", z=-30 * a).r("Bassin", p=14 * b, r=10 * b)
        p.d("Torse", z=-12 * b, x=8 * b).r("Torse", p=26 * b, r=-16 * b)
        p.d("Tete", z=-26 * b, x=16 * b).r("Tete", p=38 * b, r=26 * b)
        for c, k in (("_G", 1), ("_D", -1)):
            q = cle(u, (.05 if k > 0 else .12, 0), (.52 if k > 0 else .62, 1), (1, 1))
            p.d("Bras" + c, z=-34 * q, y=10 * k * q).r("Bras" + c, p=-34 * q, r=-46 * k * q)
            p.d("Avbras" + c, z=12 * q).r("Avbras" + c, p=30 * q, r=-20 * k * q).d("Main" + c, z=10 * q, x=8 * q).r("Main" + c, r=-24 * k * q)
            p.d("Cuisse" + c, z=10 * a, y=7 * k * a).r("Cuisse" + c, r=-42 * k * a, p=-20 * a).r("Pied" + c, r=30 * k * a).d("Pied" + c, z=6 * a)
    return "Golem", M_, O, W, [Clip("Repos", 4.6, repos), Clip("Marche", 1.05, marche, vitesse=42 / .6 / 1.05), Clip("Course", .66, course, vitesse=52 / .42 / .66), Clip("Attaque", 1.0, poing(-1), False), Clip("Attaque2", 1.05, ecrase, False), Clip("Mort", 1.4, mort, False)]


# ================================================================== Flottants et pieces
def dame():
    M_ = Modele("C_Dame")
    O = Os()
    O("Racine", None, (0, 0, 0), (0, 0, 10), 1, "-")
    O("Bassin", "Racine", (-2, 0, 172), (-2, 0, 188), 15)
    O("Torse", "Bassin", (-2, 0, 190), (-2, 0, 224), 18)
    O("Cou", "Torse", (-2, 0, 226), (0, 0, 242), 7)
    O("Tete", "Cou", (0, 0, 243), (2, 0, 275), 16)
    O("Bras_D", "Torse", (-1, -21, 219), (10, -36, 204), 9, "B_D")
    O("Avbras_D", "Bras_D", (10, -36, 204), (38, -41, 222), 9, "B_D")
    O("Main_D", "Avbras_D", (38, -41, 222), (50, -42, 228), 5, "B_D")
    O("Cloche", "Main_D", (50, -42, 224), (52, -42, 196), 13, "B_D")
    O("Bras_G", "Torse", (-1, 21, 219), (10, 38, 201), 9, "B_G")
    O("Avbras_G", "Bras_G", (10, 38, 201), (28, 37, 199), 9, "B_G")
    O("Main_G", "Avbras_G", (28, 37, 199), (39, 36, 198), 5, "B_G")
    n = 8
    for i in range(n):                                          # la robe : huit pans, trois os chacun
        a = TAU * i / n
        c, s_ = C(a), S(a)
        P_ = [(-2 + 9 * c, 9 * s_, 178), (2 + 22 * c - 6 * (c < 0), 24 * s_, 120), (0 + 34 * c - 14 * (c < 0), 38 * s_, 62), (0 + 40 * c - 22 * (c < 0), 50 * s_, 4)]
        for j in range(3):
            O("Robe%d_%d" % (i, j + 1), "Bassin" if j == 0 else "Robe%d_%d" % (i, j), P_[j], P_[j + 1], 13, "RO")
    O("Voile1", "Tete", (-14, 0, 262), (-26, 0, 205), 20, "VO")
    O("Voile2", "Voile1", (-26, 0, 205), (-46, 0, 140), 22, "VO")
    O("Voile3", "Voile2", (-46, 0, 140), (-66, 0, 72), 22, "VO")
    for c, k in (("_D", -1), ("_G", 1)):
        O("Manche" + c, "Avbras" + c, (22, 40 * k, 206), (26, 44 * k, 160), 11, "B" + c)
    x, y, z = M_.P.T
    g = groupes(M_, False)
    g[(g == "") & (z < 184)] = "RO"
    et = M_.piece() == 4
    g[et] = "RO"
    inv, comp = M_.soude()
    for q in np.unique(comp[et]):                               # voile : ce qui part de la tete et du dos
        k = comp == q
        if z[k].max() > 200 and x[k].mean() < -8:
            g[k] = "VO"
        elif z[k].max() > 190 and abs(y[k].mean()) > 24:
            g[k] = "B_G" if y[k].mean() > 0 else "B_D"
    W = poids(M_, O, g, net=2.0, lisse=10, petit=120)

    def vent(p, u, lev, amp, cyc=1):
        """Vague qui descend la robe, retard d'un pan a l'autre ; lev : trainee vers l'arriere."""
        for i in range(n):
            a = TAU * i / n
            for j in range(3):
                w = on(u, -j * .17 + i * .125, cyc) + .4 * on(u, -j * .23 - i * .25, cyc * 2)
                f = amp * (.5 + .45 * j)
                p.r("Robe%d_%d" % (i, j + 1), p=lev * (.55 + .2 * j) + f * w * C(a), r=f * w * S(a) * -1)
        for j in range(3):
            p.r("Voile%d" % (j + 1), p=lev * .55 + amp * (.4 + .4 * j) * on(u, .3 - j * .17, cyc), r=.5 * amp * on(u, .1 - j * .2, cyc))
        for c in ("_G", "_D"):
            p.r("Manche" + c, p=lev * .5 + amp * .9 * on(u, .5, cyc))

    def repos(p, u, t):
        b = on(u)
        p.d("Bassin", z=4 * b).r("Bassin", r=1.5 * on(u, .25)).r("Torse", p=1.5 * on(u, .1), r=-2 * on(u, .25)).r("Tete", p=3 + 2 * on(u, .3), y=10 * on(u, .12), r=3 * on(u, .4))
        p.r("Bras_D", p=-4 + 3 * on(u, .1)).r("Avbras_D", p=3 * on(u, .2)).r("Cloche", p=9 * on(u, .1, 2), r=5 * on(u, .3, 2))
        p.r("Bras_G", p=4 * on(u, .4), r=-3 - 2 * b).r("Avbras_G", p=5 * on(u, .5)).r("Main_G", p=8 * on(u, .6))
        vent(p, u, 0, 5)

    def glisse(v):
        def f(p, u, t):
            p.d("Bassin", z=5 * on(u) + 3 * v).r("Bassin", p=7 + 9 * v, r=3 * on(u, .25)).r("Torse", p=3 + 3 * v, r=-3 * on(u, .25)).r("Cou", p=-4 - 4 * v).r("Tete", p=-4 - 6 * v, r=3 * on(u, .3))
            p.r("Bras_D", p=-12 - 14 * v + 5 * on(u, .1)).r("Avbras_D", p=-6 + 4 * on(u, .2)).r("Cloche", p=14 * v + 14 * on(u, .1, 2), r=6 * on(u, .3))
            p.r("Bras_G", p=16 + 18 * v + 5 * on(u, .4), r=-12).r("Avbras_G", p=10 + 5 * on(u, .5)).r("Main_G", p=16 + 8 * on(u, .6))
            vent(p, u, 13 + 13 * v, 7 + 3 * v)
        return f

    def glas(p, u, t):
        """Elle leve la cloche et la fait sonner : le coup part avec elle."""
        a = cle(u, (0, 0), (.27, 1), (.32, 1), (.40, 0), (1, 0))
        d = cle(u, (0, 0), (.27, -.2), (.40, 1), (.58, .85), (1, 0))
        so = S(TAU * max(0, u - .36) * 4.2) * math.exp(-max(0, u - .36) * 4) * (u > .36)
        p.d("Bassin", x=-8 * a + 14 * d, z=8 * a - 4 * d).r("Bassin", p=-6 * a + 8 * d, y=10 * a - 12 * d)
        p.r("Torse", p=-10 * a + 14 * d, y=14 * a - 18 * d).r("Cou", p=-4 * a).r("Tete", p=-10 * a + 6 * d, y=-12 * a + 14 * d)
        p.r("Bras_D", p=-74 * a - 34 * d, r=14 * a, y=8 * d).r("Avbras_D", p=-26 * a + 22 * d).r("Main_D", p=-10 * a + 16 * d).r("Cloche", p=60 * a - 30 * d + 50 * so)
        p.r("Bras_G", p=20 * a + 24 * d, r=-24 * a - 18 * d).r("Avbras_G", p=-10 * a).r("Main_G", p=-20 * a)
        vent(p, u, -6 * a + 14 * d, 4)

    def main_(p, u, t):
        """La main vide se referme sur la proie."""
        a = cle(u, (0, 0), (.26, 1), (.40, 0), (1, 0))
        d = cle(u, (0, 0), (.26, -.2), (.40, 1), (.60, .9), (1, 0))
        p.d("Bassin", x=-6 * a + 14 * d).r("Bassin", p=-4 * a + 8 * d, y=-12 * a + 14 * d).r("Torse", p=-6 * a + 10 * d, y=-16 * a + 20 * d).r("Tete", p=4 * d, y=14 * a - 16 * d, r=8 * d)
        p.r("Bras_G", p=30 * a - 52 * d, r=-34 * a - 4 * d).r("Avbras_G", p=-30 * a - 8 * d).r("Main_G", p=-40 * a + 30 * bosse(u, .38, .5, .7, 1))
        p.r("Bras_D", p=12 * d).r("Cloche", p=-20 * d + 12 * on(u, 0, 2))
        vent(p, u, -5 * a + 12 * d, 4)

    def appel(p, u, t):
        """Elle monte de l'ombre, voile ferme, puis ouvre les bras."""
        k_ = 1 - bosse(u, .1, .75, 2, 3)
        g_ = bosse(u, .50, .72, .82, 1)
        p.d("Racine", z=-300 * k_).r("Bassin", p=10 * k_ - 4 * g_).r("Torse", p=14 * k_ - 8 * g_).r("Cou", p=12 * k_).r("Tete", p=22 * k_ - 10 * g_)
        p.r("Bras_D", p=-10 * k_ - 26 * g_, r=30 * g_).r("Cloche", p=26 * g_ * on(u, 0, 5)).r("Bras_G", p=-10 * k_ - 26 * g_, r=-34 * g_).r("Main_G", p=-20 * g_)
        vent(p, u, -4 * g_, 7)

    def mort(p, u, t):
        """Elle se vide : la robe retombe en corolle, la couronne s'incline."""
        a = cle(u, (0, 0), (.25, .10), (.85, 1), (1, 1))
        p.d("Bassin", z=-150 * a, x=-6 * a).r("Bassin", p=-8 * bosse(u, 0, .2, .3, .6) + 16 * a).r("Torse", p=-16 * bosse(u, 0, .2, .3, .6) + 26 * a).r("Cou", p=16 * a).r("Tete", p=-20 * bosse(u, 0, .2, .3, .6) + 30 * a, r=12 * a)
        p.r("Bras_D", p=-40 * bosse(u, 0, .2, .3, .7) + 24 * a, r=22 * a).r("Avbras_D", p=34 * a).r("Cloche", p=-30 * a).r("Bras_G", p=-40 * bosse(u, 0, .2, .3, .7) + 20 * a, r=-26 * a).r("Avbras_G", p=30 * a)
        for i in range(n):
            q = TAU * i / n
            for j, m in enumerate((62, 14, 8)):
                p.r("Robe%d_%d" % (i, j + 1), p=-m * a * C(q), r=m * a * S(q))
        for j in range(3):
            p.r("Voile%d" % (j + 1), p=(-44, -10, 6)[j] * a)
    return "C_Dame", M_, O, W, [Clip("Repos", 3.6, repos), Clip("Marche", 2.0, glisse(.3), vitesse=170), Clip("Course", 1.4, glisse(1), vitesse=340), Clip("Attaque", 1.0, glas, False), Clip("Attaque2", .95, main_, False), Clip("Appel", 1.4, appel, False), Clip("Mort", 1.5, mort, False)]


def pion():
    M_ = Modele("C_Pion")
    O = Os()
    O("Racine", None, (0, 0, 0), (0, 0, 10), 1, "-")
    O("Socle", "Racine", (0, 0, 0), (0, 0, 16), 30)
    O("Corps", "Socle", (0, 0, 16), (0, 0, 72), 18)
    O("Torse", "Corps", (0, 0, 74), (0, 0, 120), 19)
    O("Tete", "Torse", (0, 0, 126), (0, 0, 160), 18)
    O("Bras_D", "Torse", (1, -24, 109), (-4, -29, 91), 6, "B_D")
    O("Avbras_D", "Bras_D", (-4, -29, 91), (16, -30, 88), 6, "B_D")
    O("Main_D", "Avbras_D", (16, -30, 88), (28, -30, 90), 6, "B_D")
    O("Bras_G", "Torse", (1, 24, 109), (-4, 29, 91), 6, "B_G")
    O("Avbras_G", "Bras_G", (-4, 29, 91), (24, 31, 88), 6, "B_G")
    n = 6
    for i in range(n):
        a = TAU * (i + .5) / n
        c, s_ = C(a), S(a)
        O("Jupe%d_1" % i, "Corps", (13 * c, 14 * s_, 96), (18 * c, 22 * s_, 56), 8, "ET")
        O("Jupe%d_2" % i, "Jupe%d_1" % i, (18 * c, 22 * s_, 56), (26 * c, 33 * s_, 17), 8, "ET")
    x, y, z = M_.P.T
    g = groupes(M_, False)
    W = poids(M_, O, g, net=2.4, lisse=4, petit=100)
    raide = (g == "") | (g == "B_D") | (g == "B_G")
    B = poids(M_, O, g, net=2.4, blocs=True)                    # bois, os et metal : pieces rigides, articulees comme un pantin
    W[raide] = B[raide]
    lance = np.zeros(len(W), bool)
    inv, comp = M_.soude()
    for q in np.unique(comp[g == "B_D"]):
        k = comp == q
        if x[k].max() > 32 or x[k].min() < -14 or np.ptp(x[k]) > 24:
            lance |= k
    W[lance] = np.eye(len(O.nom))[O.i("Main_D")]

    def jupe(p, u, lev, amp, cyc=1):
        for i in range(n):
            a = TAU * (i + .5) / n
            for j in range(2):
                w = on(u, -j * .2 + i * .16, cyc)
                p.r("Jupe%d_%d" % (i, j + 1), p=lev * (.5 + .4 * j) * (1 if C(a) < .5 else .45) + amp * (.5 + .5 * j) * w * C(a), r=-amp * (.5 + .5 * j) * w * S(a))

    def repos(p, u, t):
        b = on(u)
        p.d("Socle", z=1.2 + 1.2 * b).r("Socle", r=1.2 * on(u, .25)).r("Torse", y=5 * on(u, .1)).r("Tete", y=cle(u, (0, 0), (.2, 0), (.28, 34), (.46, 34), (.54, -34), (.78, -34), (.86, 0), (1, 0)))      # la tete pivote par crans
        p.r("Bras_D", p=3 * b).r("Avbras_D", p=-2 * b).r("Bras_G", p=-2 * b)
        jupe(p, u, 0, 3)

    def glisse(v):
        def f(p, u, t):
            p.d("Socle", z=3 + 2 * on(u, 0, 2)).r("Socle", p=6 + 7 * v, r=2.5 * on(u, .1)).r("Corps", p=1).r("Torse", p=4 + 4 * v, y=6 * on(u, .2)).r("Tete", p=-6 - 6 * v, y=-5 * on(u, .2))
            p.r("Bras_D", p=-6 * v + 5 * on(u, .3)).r("Avbras_D", p=3 * on(u, .4)).r("Bras_G", p=-22 * v).r("Avbras_G", p=-10 * v)
            jupe(p, u, 12 + 14 * v, 6, 2)
        return f

    def estoc(p, u, t):
        """Le pion bascule sur son socle et pique droit devant."""
        a = cle(u, (0, 0), (.24, 1), (.29, 1), (.38, 0), (1, 0))
        d = cle(u, (0, 0), (.24, -.1), (.38, 1), (.55, .92), (1, 0))
        p.d("Socle", x=-8 * a + 24 * d, z=2 * a).r("Socle", p=-9 * a + 13 * d).r("Torse", y=-28 * a + 34 * d, p=-4 * a + 8 * d).r("Tete", y=24 * a - 30 * d, p=-6 * d)
        p.r("Bras_D", p=42 * a - 52 * d).r("Avbras_D", p=-34 * a + 44 * d).r("Main_D", p=-2 * a + 6 * d)
        p.r("Bras_G", p=-30 * a + 18 * d, r=-10 * d).r("Avbras_G", p=-16 * a)
        jupe(p, u, -8 * a + 20 * d, 3)

    def balaye(p, u, t):
        """Coup de fauchage : la lance passe de droite a gauche."""
        a = cle(u, (0, 0), (.25, 1), (.38, 0), (1, 0))
        d = cle(u, (0, 0), (.25, -.1), (.42, 1), (.58, .95), (1, 0))
        p.d("Socle", x=8 * d, z=2 * a).r("Socle", y=-16 * a + 26 * d, p=4 * d).r("Torse", y=-44 * a + 50 * d).r("Tete", y=48 * a - 60 * d)
        p.r("Bras_D", p=-18 * a - 26 * d, r=16 * a).r("Avbras_D", p=6 * a + 8 * d).r("Main_D", y=-22 * a + 16 * d)
        jupe(p, u, 0, 5 + 5 * d)

    def appel(p, u, t):
        """Pose sur l'echiquier : il tombe droit, rebondit, tourne d'un cran."""
        z = cle(u, (0, 190), (.30, 0), (.42, 12), (.54, 0), (1, 0))
        p.d("Racine", z=z).r("Racine", y=cle(u, (0, 90), (.42, 90), (.60, 0), (1, 0))).r("Socle", r=7 * bosse(u, .30, .40, .44, .6))
        p.r("Tete", y=cle(u, (0, 0), (.6, 0), (.7, 40), (.8, -30), (.9, 0), (1, 0))).r("Bras_D", p=-26 * bosse(u, .1, .28, .35, .6))
        jupe(p, u, 0, 6 + 14 * (u < .3), 2)

    def mort(p, u, t):
        """La piece est prise : elle verse d'un bloc et roule."""
        a = cle(u, (0, 0), (.18, .04), (.62, 1), (.72, .95), (.82, 1), (1, 1))
        r_ = cle(u, (.55, 0), (1, 1))
        p.d("Socle", z=26 * a, x=-22 * a, y=16 * r_).r("Socle", p=-88 * a).r("Corps", y=26 * r_)
        p.r("Tete", y=30 * a).r("Bras_D", p=-30 * a, r=30 * a).r("Avbras_D", p=20 * a).r("Main_D", y=-30 * a, p=20 * a).r("Bras_G", p=20 * a, r=-30 * a)
        jupe(p, u, 6 * a, 3 * (1 - a))
    return "C_Pion", M_, O, W, [Clip("Repos", 3.4, repos), Clip("Marche", 1.4, glisse(.2), vitesse=180), Clip("Course", 1.0, glisse(1), vitesse=600), Clip("Attaque", .70, estoc, False), Clip("Attaque2", .75, balaye, False), Clip("Appel", .8, appel, False), Clip("Mort", 1.0, mort, False)]


# ================================================================== Beaucoup de pattes
class Pattes:
    """Pattes d'insecte : hanche, genou, bout ; trois os si tarse. L : [(nom, hanche, genou, cheville, bout)]"""

    def __init__(s, O, L, tarse=False):
        s.O, s.L, s.tarse = O, L, tarse

    def pose(s, p, i, dx=0, dy=0, dz=0, tar=0.0):
        n, h, g, c, b = s.L[i]
        d = np.array((dx, dy, dz), float)
        ha = np.array((h[1], -h[0], 0.0))
        dehors = unit(np.array((b[0] - h[0], b[1] - h[1], 0.0)))
        if s.tarse:
            # le tarse garde son angle, puis femur et tibia rejoignent sa tete
            R = rota(unit(np.cross((0, 0, 1), dehors)), tar)
            but = b + d + R @ (c - b)
            p.ik2("Femur" + n, "Tibia" + n, but, dehors * .35 + np.array((0, 0, 1.0)), bout=c)
            p._oriente(s.O.i("Tarse" + n), R)
        else:
            p.ik2("Femur" + n, "Tibia" + n, b + d, dehors * .35 + np.array((0, 0, 1.0)))


def rota(axe, deg):
    a = math.radians(deg)
    x, y, z = axe
    K = np.array(((0, -z, y), (z, 0, -x), (-y, x, 0)))
    return np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K


def rampant():
    M_ = Modele("C_Rampant")
    O = Os()
    O("Racine", None, (0, 0, 0), (0, 0, 6), 1, "-")
    O("Corps", "Racine", (-3, 0, 18), (12, 0, 18), 11)
    O("Abdomen1", "Corps", (-6, 0, 18), (-20, 0, 18), 11)
    O("Abdomen2", "Abdomen1", (-20, 0, 18), (-36, 0, 17), 10)
    O("Tete", "Corps", (13, 0, 18), (31, 0, 17), 9)
    O.pair("Croc", "Tete", (28, 5, 14), (40, 4, 9), 2.5)
    L = []
    for i, (h, g, b) in enumerate((((9, 11, 18), (14, 24.5, 28), (23.5, 36, 0)), ((-2, 12, 18), (-2.5, 25, 28), (0, 37, 0)), ((-15, 11, 18), (-22, 24.5, 28), (-29, 35, 0)))):
        for c, k in (("G", 1), ("D", -1)):
            m = np.array((1, k, 1.0))
            n = "%d_%s" % (i, c)
            O("Femur" + n, "Corps", h * m, g * m, 3, "P" + n)
            O("Tibia" + n, "Femur" + n, g * m, b * m, 3, "P" + n)
            L.append((n, h * m, g * m, None, b * m))
    x, y, z = M_.P.T
    j_ = M_.patte() != 0
    g = np.full(len(x), "", object)
    F = np.array([l[4] for l in L])
    H = np.array([l[1] for l in L])
    G_ = np.array([l[2] for l in L])
    dd = np.stack([np.minimum(dist_seg(M_.P, a, b), dist_seg(M_.P, b, c)) for a, b, c in zip(H, G_, F)], 1)
    inv, comp = M_.soude()
    for q in np.unique(comp[j_]):
        k = comp == q
        g[k] = "P" + L[int(np.argmin(np.sort(dd[k], 0)[:max(4, k.sum() // 2)].mean(0)))][0]
    W = poids(M_, O, g, net=3, lisse=2, petit=60)
    Q = Pattes(O, L)

    def corps(p, u, z=0, amp=1, cyc=1):
        p.d("Corps", z=z)
        p.r("Abdomen1", y=5 * amp * on(u, .1, cyc)).r("Abdomen2", y=8 * amp * on(u, -.05, cyc))
        for c, k in (("_G", 1), ("_D", -1)):
            p.r("Croc" + c, y=(6 + 7 * on(u, .2, cyc * 2)) * k)

    def repos(p, u, t):
        corps(p, u, 1.2 * on(u, 0, 2), .8)
        p.r("Tete", y=cle(u, (0, 0), (.2, 0), (.26, 22), (.45, 22), (.52, -20), (.8, -18), (.86, 0), (1, 0)), p=2 * on(u, 0, 2)).r("Abdomen1", p=3 * on(u, .2, 2))
        for i in range(6):
            Q.pose(p, i, dz=5 * bosse(u, .15 * i, .15 * i + .03, .15 * i + .04, .15 * i + .07))

    def pas(duty, L_, h, z, amp):
        def f(p, u, t):
            corps(p, u, z + .8 * on(u, 0, 2), amp)
            p.r("Corps", r=3 * on(u), y=2.5 * on(u, .2)).r("Tete", y=-4 * on(u, .2), p=-3 + 2 * on(u, .1, 2))
            for i in range(6):
                x_, z_, _ = foulee(u + (.5 if (i // 2 + i) % 2 else 0) + .04 * (i // 2), duty, L_, h)
                Q.pose(p, i, x_, 0, z_)
        return f

    def morsure(p, u, t):
        a = cle(u, (0, 0), (.24, 1), (.38, 0), (1, 0))
        d = cle(u, (0, 0), (.24, -.2), (.40, 1), (.55, .6), (1, 0))
        corps(p, u, 5 * a - 2 * d, .5)
        p.d("Corps", x=-7 * a + 13 * d).r("Corps", p=-24 * a + 8 * d).r("Tete", p=-16 * a + 10 * d).r("Abdomen1", p=14 * a)
        for c, k in (("_G", 1), ("_D", -1)):
            p.r("Croc" + c, y=(34 * a - 16 * d) * k)
        for i in range(6):
            Q.pose(p, i, *((10 * a + 9 * d, 0, 17 * a) if i < 2 else (0, 0, 0)))

    def appel(p, u, t):
        """Il s'extrait d'un trou d'ombre, pattes d'abord."""
        k_ = 1 - bosse(u, .15, .8, 2, 3)
        p.d("Racine", z=-26 * k_).r("Corps", p=-34 * k_, y=30 * k_ * on(u, 0, 1.5))
        corps(p, u, 0, 1.5, 2)
        for i in range(6):
            Q.pose(p, i, dz=26 * k_, dy=0)

    def mort(p, u, t):
        """Retourne sur le dos, les pattes se replient."""
        a, b = cle(u, (0, 0), (.45, 1), (1, 1)), cle(u, (.25, 0), (.85, 1), (1, 1))
        p.d("Corps", z=14 * bosse(u, 0, .2, .22, .45) - 5 * a).r("Corps", r=178 * a)
        p.r("Tete", p=-16 * b).r("Abdomen1", p=-14 * b).r("Abdomen2", p=-14 * b)
        for i, (n, h, g_, _, b_) in enumerate(L):
            ax = unit(np.cross((0, 0, 1), (b_[0] - h[0], b_[1] - h[1], 0)))
            tr = 9 * on(u, i * .17, 5) * (1 - b)
            R = rota(ax, -18 * a - 26 * b + tr)
            p._oriente(O.i("Femur" + n), p.monde()[O.i("Corps")][0] @ R)
            p._oriente(O.i("Tibia" + n), p.monde()[O.i("Corps")][0] @ R @ rota(ax, 58 * b + tr))
    return "C_Rampant", M_, O, W, [Clip("Repos", 2.6, repos), Clip("Marche", .44, pas(.6, 20, 7, 0, 1), vitesse=20 / .6 / .44), Clip("Course", .24, pas(.45, 30, 10, 1, 1.6), vitesse=30 / .45 / .24), Clip("Attaque", .55, morsure, False), Clip("Appel", .7, appel, False), Clip("Mort", .9, mort, False)]


def araignee():
    """Filandre : le corps et ses huit pattes ne font plus qu'un seul modele articule."""
    M_ = Modele("Boss")
    P0 = Modele("BossLeg")
    O = Os()
    O("Racine", None, (0, 0, 0), (0, 0, 20), 1, "-")
    O("Corps", "Racine", (8, 0, 94), (48, 0, 95), 30)
    O("Tete", "Corps", (54, 0, 97), (106, 0, 95), 25)
    O("Abdomen1", "Corps", (-2, 0, 108), (-70, 0, 145), 60)
    O("Abdomen2", "Abdomen1", (-70, 0, 145), (-190, 0, 140), 70)
    O.pair("Croc", "Tete", (110, 14, 84), (128, 12, 28), 11)
    O.pair("Palpe", "Tete", (112, 25, 98), (150, 32, 56), 7)
    n0 = len(M_.P)
    tex_corps = M_.tex
    gp = [""] * n0
    # les textures du corps et de la patte sont deux images : la patte garde les siennes, dans une seconde matiere
    mat = np.zeros(len(M_.T), int)
    L = []
    for i in range(8):
        r, k = i // 2, 1 if i % 2 == 0 else -1
        e = 1.12 if r in (0, 3) else .98
        a = math.radians(k * (32 + r * 38))
        R = rz(a)
        T0 = np.array((48 - r * 21.0, k * 27.0, 92.0))
        f = lambda q: np.asarray(q, float) * e @ R.T + T0
        n = "%d_%s" % (r, "G" if k > 0 else "D")
        nt = len(M_.T)
        ajoute(M_, (f(P0.P), P0.N @ R.T, P0.U, P0.C, P0.T))
        mat = np.concatenate([mat, np.ones(len(M_.T) - nt, int)])
        gp += ["P" + n] * len(P0.P)
        h, g_, c, b = f((0, 0, 0)), f((78, 0, 70)), f((150, 0, -28)), f((171, 0, -95))
        O("Femur" + n, "Corps", h, g_, 13, "P" + n)
        O("Tibia" + n, "Femur" + n, g_, c, 12, "P" + n)
        O("Tarse" + n, "Tibia" + n, c, b, 10, "P" + n)
        L.append((n, h, g_, c, b))
    M_.mat, M_.tex2 = mat, "BossLeg"
    W = poids(M_, O, np.array(gp, object), net=2.6, lisse=4, petit=500)
    Q = Pattes(O, L, True)
    sol = [-l[4][2] for l in L]                                 # chaque griffe touche exactement le sol

    def tout(p, f=None):
        for i in range(8):
            q = dict(dx=0, dy=0, dz=0, tar=0)
            if f:
                q.update(f(i, i // 2, 1 if i % 2 == 0 else -1))
            q["dz"] += sol[i]
            Q.pose(p, i, **q)

    def bouche(p, u, amp, cyc=2, ouv=0):
        for c, k in (("_G", 1), ("_D", -1)):
            p.r("Croc" + c, p=amp * on(u, .1 * k, cyc) - ouv, r=-ouv * .5 * k).r("Palpe" + c, p=1.6 * amp * on(u, .25 * k, cyc) - ouv * .6, y=amp * on(u, .1, cyc) * k)

    def repos(p, u, t):
        b = on(u, 0, 2)
        p.d("Corps", z=-6 + 3 * b, y=2 * on(u)).r("Corps", p=1.2 * b).r("Abdomen1", p=2 * on(u, .1, 2)).r("Abdomen2", p=2.5 * on(u, 0, 2), y=2 * on(u))
        p.r("Tete", y=cle(u, (0, 0), (.2, 0), (.32, 12), (.5, 10), (.62, -12), (.85, -10), (1, 0)), p=2 * on(u, .2, 2))
        bouche(p, u, 5, 3)
        tout(p, lambda i, r, k: dict(dz=16 * bosse(u, .11 * i, .11 * i + .03, .11 * i + .04, .11 * i + .08)))

    def pas(duty, L_, h, z, amp):
        def f(p, u, t):
            p.d("Corps", z=z + 3 * amp * on(u, .1, 2), y=3 * amp * on(u)).r("Corps", r=2.5 * amp * on(u, .1), y=2 * amp * on(u, .3), p=1.5 * amp * on(u, .2, 2))
            p.r("Abdomen1", r=-3 * amp * on(u), p=2 * amp * on(u, 0, 2)).r("Abdomen2", y=4 * amp * on(u, -.1), p=3 * amp * on(u, -.1, 2)).r("Tete", y=-3 * amp * on(u, .3), p=-3)
            bouche(p, u, 6, 2)

            def g(i, r, k):
                x_, z_, _ = foulee(u + (.5 if (r + (k > 0)) % 2 else 0) - .05 * r, duty, L_, h)
                return dict(dx=x_, dz=z_, tar=-16 * z_ / h)
            tout(p, g)
        return f

    def lances(p, u, t):
        """Elle se cabre, les deux pattes de devant dressees, et les plante."""
        a = cle(u, (0, 0), (.27, 1), (.31, 1), (.40, 0), (1, 0))
        d = cle(u, (0, 0), (.27, -.1), (.40, 1), (.60, .85), (1, 0))
        p.d("Corps", x=-20 * a + 28 * d, z=26 * a - 16 * d).r("Corps", p=-27 * a + 10 * d).r("Tete", p=-8 * a + 6 * d).r("Abdomen1", p=20 * a - 4 * d).r("Abdomen2", p=12 * a)
        bouche(p, u, 3, 2, 24 * a)

        def g(i, r, k):
            if r == 0:
                return dict(dx=-22 * a + 46 * d, dy=-10 * k * d, dz=150 * a + 4 * bosse(u, .4, .45, .6, .8), tar=-58 * a + 14 * d)
            return dict(dx=0)
        tout(p, g)

    def morsure(p, u, t):
        """Bond court, crochets ouverts, morsure et secousse."""
        a = cle(u, (0, 0), (.25, 1), (.38, 0), (1, 0))
        d = cle(u, (0, 0), (.25, -.15), (.40, 1), (.60, .8), (1, 0))
        s_ = bosse(u, .40, .46, .60, .78) * S(TAU * u * 4.5)
        p.d("Corps", x=-24 * a + 44 * d, z=-12 * a - 16 * d).r("Corps", p=-4 * a + 12 * d, y=5 * s_).r("Tete", p=-10 * a + 8 * d, y=10 * s_).r("Abdomen1", p=8 * a - 10 * d, y=-6 * s_).r("Abdomen2", y=-6 * s_)
        bouche(p, u, 2, 2, 34 * a - 12 * d)
        tout(p, lambda i, r, k: dict(dx=26 * d * (r < 2) * bosse(u, .25, .40, .7, 1), dz=18 * (r < 2) * bosse(u, .25, .31, .33, .40)))

    def mort(p, u, t):
        """Elle s'affaisse, tremble, et ses pattes se recroquevillent."""
        a = cle(u, (0, 0), (.12, .15), (.40, 1), (.48, .92), (.56, 1), (1, 1))
        b = cle(u, (.30, 0), (.85, 1), (1, 1))
        tr = S(TAU * u * 11) * bosse(u, .05, .15, .35, .75)
        p.d("Corps", z=-62 * a, x=-8 * a).r("Corps", p=5 * a, r=13 * a + 2 * tr).r("Tete", p=18 * a, y=10 * b).r("Abdomen1", p=-12 * a, r=8 * a).r("Abdomen2", p=-8 * a)
        bouche(p, u, 0, 2, 20 * (1 - b))
        for c in ("_G", "_D"):
            p.r("Croc" + c, p=-22 * b)
        for i, (n, h, g_, c, bt) in enumerate(L):
            ax = unit(np.cross((0, 0, 1), (bt[0] - h[0], bt[1] - h[1], 0)))
            q = cle(u, (.02 * i, 0), (.45 + .03 * i, 1), (1, 1))
            m = 5 * tr * (1 if i % 2 else -1)
            R = rota(ax, -26 * q - 10 * b + m)
            p._oriente(O.i("Femur" + n), R)
            R = R @ rota(ax, 30 * q + 46 * b)
            p._oriente(O.i("Tibia" + n), R)
            p._oriente(O.i("Tarse" + n), R @ rota(ax, 20 * q + 40 * b))
    return "Boss", M_, O, W, [Clip("Repos", 4.4, repos), Clip("Marche", 1.0, pas(.62, 70, 26, -4, 1), vitesse=70 / .62), Clip("Course", .60, pas(.50, 84, 36, -2, 1.5), vitesse=84 / .5 / .6), Clip("Attaque", 1.1, lances, False), Clip("Attaque2", 1.0, morsure, False), Clip("Mort", 2.4, mort, False)]


# ================================================================== Faucon, tourelle, feu follet
def faucon():
    M_ = Modele("C_Faucon")
    O = Os()
    O("Racine", None, (0, 0, -20), (0, 0, -10), 1, "-")
    O("Corps", "Racine", (0, 0, 0), (20, 0, 2), 14)
    O("Tete", "Corps", (22, 0, 5), (42, 0, 5), 10)
    O("Queue", "Corps", (-24, 0, 0), (-66, 0, -1), 10)
    O("Pattes", "Corps", (-10, 0, -10), (-20, 0, -14), 6)
    for c, k in (("_G", 1), ("_D", -1)):
        O("Aile1" + c, "Corps", (8, 9 * k, 6), (10, 30 * k, 12), 8, "A" + c)
        O("Aile2" + c, "Aile1" + c, (10, 30 * k, 12), (16, 50 * k, 13), 8, "A" + c)
        O("Aile3" + c, "Aile2" + c, (16, 50 * k, 13), (0, 98 * k, 5), 8, "A" + c)
    x, y, z = M_.P.T
    pi_ = M_.piece()
    g = np.full(len(x), "", object)
    ai = (pi_ == 1) | (pi_ == 2)
    W = poids(M_, O, g, lisse=6)
    Y = np.abs(y)

    def rampe(a, b):
        t_ = np.clip((Y - a) / (b - a), 0, 1)
        return t_ * t_ * (3 - 2 * t_)
    inv, comp = M_.soude()
    for c, k in (("_G", y > 0), ("_D", y <= 0)):                # les plumes plient par troncons, le long de l'aile
        q = ai & k
        a, b, d = rampe(6, 13), rampe(24, 38), rampe(44, 58)
        V = np.zeros((len(x), len(O.nom)))
        V[:, O.i("Corps")] = 1 - a
        V[:, O.i("Aile1" + c)] = a * (1 - b)
        V[:, O.i("Aile2" + c)] = a * b * (1 - d)
        V[:, O.i("Aile3" + c)] = a * b * d
        W[q] = V[q] / V[q].sum(1, keepdims=True)
    q = (~ai) & (x < -22) & (z > -8)
    t_ = np.clip((-22 - x) / 8, 0, 1)
    W[q] *= (1 - t_[q])[:, None]
    W[q, O.i("Queue")] += t_[q]
    W /= W.sum(1, keepdims=True)

    def bat(p, h, pl, av=0):
        """h : elevation de l'aile (degres), pl : pliure du bout, av : bouts vers l'arriere."""
        for c, k in (("_G", 1), ("_D", -1)):
            p.r("Aile1" + c, r=h * k, y=av * .3 * k).r("Aile2" + c, r=(h * .35 - pl * .5) * k, y=av * .3 * k).r("Aile3" + c, r=(h * .25 - pl) * k, y=av * k)

    def vol(amp, pl, z, pit, av=0, cyc=1):
        def f(p, u, t):
            w = C(TAU * u * cyc)                                # +1 : ailes en haut
            v = -S(TAU * u * cyc)                               # vitesse : negative a la descente
            bat(p, amp * w + 6, pl * (.4 + .6 * max(0, v)) * 1.0 + 8 * -min(0, v) * -1, av)
            p.d("Corps", z=-z * C(TAU * (u * cyc - .12))).r("Corps", p=pit + 2 * S(TAU * u * cyc))
            p.r("Tete", p=-pit - 2 * S(TAU * u * cyc)).r("Queue", p=5 * S(TAU * (u * cyc - .1))).r("Pattes", p=4 * S(TAU * u * cyc))
        return f

    def repos(p, u, t):
        """Il plane et ne bat que de temps en temps."""
        k_ = bosse(u, .02, .10, .40, .50)
        w = C(TAU * u * 6)
        bat(p, 7 + 3 * on(u) + 30 * k_ * w, 5 + 16 * k_ * max(0, -S(TAU * u * 6)), 4 * (1 - k_))
        p.d("Corps", z=3 * on(u, .1) - 3 * k_ * w).r("Corps", r=6 * on(u) * (1 - k_), p=-3 * k_).r("Tete", y=cle(u, (0, 0), (.5, 0), (.6, 22), (.72, 20), (.82, -18), (.95, -8), (1, 0)), r=-5 * on(u) * (1 - k_)).r("Queue", r=7 * on(u, .1) * (1 - k_), p=3 * k_)

    def pique(p, u, t):
        """Ailes fermees, serres en avant."""
        a = bosse(u, 0, .2, .55, 1)
        bat(p, 26 * a, 24 * a, 40 * a)
        p.r("Corps", p=24 * a).r("Tete", p=-16 * a).r("Pattes", p=-70 * bosse(u, .25, .4, .6, .9)).r("Queue", p=10 * a)

    def mort(p, u, t):
        a = cle(u, (0, 0), (1, 1))
        bat(p, 46 * a, 50 * a, 20 * a)
        p.d("Corps", z=-90 * a * a).r("Corps", y=260 * a, r=30 * a, p=30 * a)
    return "C_Faucon", M_, O, W, [Clip("Repos", 3.2, repos), Clip("Marche", .60, vol(28, 18, 4, 2), vitesse=300), Clip("Course", .34, vol(44, 30, 6, 5, 8), vitesse=900), Clip("Attaque", .6, pique, False), Clip("Mort", .8, mort, False)]


def tourelle():
    M_ = Modele("C_Tourelle")
    O = Os()
    O("Racine", None, (0, 0, 0), (0, 0, 10), 1, "-")
    O("Moyeu", "Racine", (0, 0, 36), (0, 0, 60), 11)
    O("Tete", "Moyeu", (-6, 0, 64), (-6, 0, 108), 30)
    O("Bouclier", "Tete", (28, 0, 66), (30, 0, 108), 12)
    O("Canon", "Tete", (20, 0, 86), (68, 0, 99), 11)
    O.pair("Pied", "Moyeu", (17, 27, 59), (26, 42, 3), 7)
    O("PiedAr", "Moyeu", (-32, 0, 59), (-47, 0, 3), 7)
    x, y, z = M_.P.T
    g = np.full(len(x), "", object)
    W = poids(M_, O, g, blocs=True, net=1.0)
    k = M_.piece() == 7
    W[k] = np.eye(len(O.nom))[O.i("Canon")]
    # au-dessus du plateau tout tourne avec la tete ; en dessous, moyeu ou pied
    inv, comp = M_.soude()
    for q in np.unique(comp):
        c = comp == q
        lo, hi = z[c].min(), z[c].max()
        b = int(np.argmax(W[c][0]))
        if O.nom[b] in ("Moyeu", "Pied_G", "Pied_D", "PiedAr") and lo > 60:
            W[c] = np.eye(len(O.nom))[O.i("Tete")]
        elif O.nom[b] in ("Tete", "Bouclier", "Canon") and hi < 63:
            W[c] = np.eye(len(O.nom))[O.i("Moyeu")]
    et = M_.piece() == 4
    axe = np.array((.951, 0, .309))

    def recul(p, v):
        p.d("Canon", *(-axe * v))

    def repos(p, u, t):
        """Elle balaie du regard, par a-coups de rouage."""
        y_ = cle(u, (0, 0), (.10, 0), (.18, 24), (.22, 21), (.42, 21), (.52, -24), (.56, -21), (.80, -21), (.90, 0), (1, 0))
        p.r("Tete", y=y_, p=1.2 * on(u, 0, 3)).r("Canon", p=3 * on(u, .1, 2)).d("Tete", z=.5 * on(u, 0, 8))

    def tir(p, u, t):
        """Visee, detente, recul du canon et tremblement du chassis. Depart a 40 %."""
        a = bosse(u, 0, .25, .36, .40)
        r_ = cle(u, (0, 0), (.39, 0), (.42, 1), (.52, .55), (.80, 0), (1, 0))
        tr = S(TAU * u * 9) * r_
        p.r("Tete", p=2 * a - 7 * r_, y=1.2 * tr).r("Moyeu", p=-2.5 * r_).d("Moyeu", z=-3 * a - 2 * r_, x=-3 * r_).r("Canon", p=-2 * a - 4 * r_)
        recul(p, -3 * a + 17 * r_)
        p.r("Bouclier", p=-5 * r_)
        for c, k in (("Pied_G", 1), ("Pied_D", -1), ("PiedAr", 0)):
            p.mele(c, .8, 0, 0, 0)
            p.d(c, z=3 * a + 2 * r_, x=3 * r_)

    def appel(p, u, t):
        """Elle se deplie : les pieds s'ecartent, la tete monte et se cale."""
        k_ = 1 - bosse(u, .05, .45, 2, 3)
        m_ = 1 - bosse(u, .25, .60, 2, 3)
        reb = 4 * S(TAU * (u - .55) * 2.4) * math.exp(-(u - .55) * 7) if u > .55 else 0
        p.d("Moyeu", z=-30 * k_).d("Tete", z=-26 * m_ + reb).r("Tete", y=170 * m_, p=22 * m_).r("Canon", p=30 * m_)
        recul(p, 22 * m_)
        p.r("Pied_G", r=36 * k_, p=20 * k_).r("Pied_D", r=-36 * k_, p=20 * k_).r("PiedAr", p=-40 * k_)

    def mort(p, u, t):
        """Le chassis cede, la tete roule de cote et fume."""
        a = cle(u, (0, 0), (.42, 1), (.52, .93), (.62, 1), (1, 1))
        b = cle(u, (.08, 0), (.55, 1), (.64, .95), (.72, 1), (1, 1))
        p.d("Moyeu", z=-26 * a).r("Moyeu", r=9 * a, p=6 * a)
        p.d("Tete", z=-13 * b, x=12 * b, y=-16 * b).r("Tete", r=34 * b, p=20 * b, y=-24 * b).r("Canon", p=26 * b).r("Bouclier", p=24 * b, r=14 * b).d("Bouclier", x=6 * b)
        recul(p, 8 * b)
        p.r("Pied_G", r=-34 * a).r("Pied_D", r=30 * a, p=-12 * a).r("PiedAr", p=34 * a)
    return "C_Tourelle", M_, O, W, [Clip("Repos", 4.0, repos), Clip("Attaque", .8, tir, False), Clip("Appel", .9, appel, False), Clip("Mort", 1.2, mort, False)]


def follet():
    M_ = Modele("Wisp")
    O = Os()
    O("Racine", None, (0, 0, 0), (0, 0, 10), 1, "-")
    O("Coeur", "Racine", (0, 0, 34), (0, 0, 62), 26)
    x, y, z = M_.P.T
    inv, comp = M_.soude()
    pierre = np.zeros(len(x), int) - 1
    A_, cs = [], []
    for q in np.unique(comp):
        k = comp == q
        c = M_.P[k].mean(0)
        if math.hypot(c[0], c[1]) > 30:
            cs.append((q, c, k.sum()))
    gros = sorted(cs, key=lambda q: -q[2])[:5]                  # cinq pierres, et leurs eclats
    O("Ronde", "Racine", (0, 0, 50), (0, 0, 60), 1, "-")
    for i, (q, c, _) in enumerate(gros):
        O("Pierre%d" % i, "Ronde", c, c + (0, 0, 8), 8, "R%d" % i)
    n = 6
    for i in range(n):                                          # flammes : meches souples, deux os vers le haut, un vers le bas
        a = TAU * (i + .5) / n
        c, s_ = C(a), S(a)
        O("Meche%d_1" % i, "Coeur", (16 * c, 18 * s_, 56), (4 + 12 * c - 6, 14 * s_, 86), 12)
        O("Meche%d_2" % i, "Meche%d_1" % i, (4 + 12 * c - 6, 14 * s_, 86), (-16 + 4 * c, 5 * s_, 122), 9)
    for i in range(4):
        a = TAU * (i + .5) / 4
        O("Bas%d" % i, "Coeur", (10 * C(a), 10 * S(a), 34), (-14 + 3 * C(a), 3 * S(a), 3), 9)
    g = np.full(len(x), "", object)
    for q, c, _ in cs:
        g[comp == q] = "R%d" % int(np.argmin([np.linalg.norm(c - w[1]) for w in gros]))
    W = poids(M_, O, g, net=1.8, lisse=8, rigides=False)
    for i in range(5):
        W[g == "R%d" % i] = np.eye(len(O.nom))[O.i("Pierre%d" % i)]

    def feu(p, u, amp, lev=0, cyc=1):
        for i in range(n):
            a = TAU * (i + .5) / n
            for j in range(2):
                w, v = on(u, i * .17 - j * .22, cyc), on(u, i * .29 - j * .2 + .3, cyc)
                p.r("Meche%d_%d" % (i, j + 1), p=-lev * (.6 + .5 * j) + amp * (.6 + .7 * j) * w, r=amp * (.6 + .7 * j) * v)
        for i in range(4):
            p.r("Bas%d" % i, p=lev * .9 + amp * on(u, i * .25, cyc), r=amp * on(u, i * .25 + .3, cyc))

    def ronde(p, u, tours, R=1.0, haut=0):
        p.r("Ronde", y=360 * u * tours)
        for i in range(5):
            c = np.array(gros[i][1])
            p.d("Pierre%d" % i, x=c[0] * (R - 1), y=c[1] * (R - 1), z=4 * on(u, i * .2, max(1, tours)) + haut).r("Pierre%d" % i, y=-360 * u * tours + 20 * on(u, i * .2), p=12 * on(u, i * .3))

    def repos(p, u, t):
        p.d("Coeur", z=4 * on(u, 0, 2)).r("Coeur", y=8 * on(u))
        feu(p, u, 7, 0, 2)
        ronde(p, u, 1)

    def vole(v):
        def f(p, u, t):
            p.d("Coeur", z=5 * on(u, 0, 2)).r("Coeur", p=10 + 8 * v)
            feu(p, u, 9 + 3 * v, 12 + 12 * v, 2)
            ronde(p, u, 1, .9)
        return f

    def attaque(p, u, t):
        """Il se ramasse, les pierres serrees, puis eclate vers l'avant."""
        a = cle(u, (0, 0), (.30, 1), (.40, 0), (1, 0))
        d = cle(u, (0, 0), (.30, -.1), (.41, 1), (.6, .5), (1, 0))
        p.d("Coeur", x=-14 * a + 22 * d, z=6 * a).r("Coeur", p=-16 * a + 24 * d)
        feu(p, u, 5, -14 * a + 30 * d, 2)
        p.r("Ronde", y=360 * cle(u, (0, 0), (.4, .35), (.7, .9), (1, 1)))
        for i in range(5):
            c = np.array(gros[i][1])
            q = -.38 * a + .45 * d
            p.d("Pierre%d" % i, x=c[0] * q, y=c[1] * q, z=10 * a)

    def mort(p, u, t):
        """La flamme se couche et s'eteint, les pierres tombent."""
        a = cle(u, (0, 0), (.2, -.12), (.75, 1), (1, 1))
        p.d("Coeur", z=-30 * a).r("Coeur", p=30 * a)
        for i in range(n):
            q = TAU * (i + .5) / n
            for j in range(2):
                p.r("Meche%d_%d" % (i, j + 1), p=46 * a * C(q) + 10 * a, r=-46 * a * S(q))
        for i in range(5):
            c = np.array(gros[i][1])
            f = cle(u, (.05 * i, 0), (.40 + .05 * i, 1), (.47 + .05 * i, .90), (.55 + .05 * i, 1), (1, 1)) if u > .05 * i else 0
            p.d("Pierre%d" % i, z=-(c[2] - 9) * f).r("Pierre%d" % i, p=80 * f, r=40 * f)
    return "Wisp", M_, O, W, [Clip("Repos", 3.2, repos), Clip("Marche", 1.6, vole(.3), vitesse=150), Clip("Course", 1.1, vole(1), vitesse=330), Clip("Attaque", .8, attaque, False), Clip("Mort", 1.1, mort, False)]


# ================================================================== Sbires
def cles(u, *K):
    """Comme cle, pour un point ou une direction."""
    return np.array([cle(u, *[(t, v[i]) for t, v in K]) for i in range(3)])


def morceaux(M_):
    """Pieces separees du modele : (sommets, centre, minimum, maximum)."""
    _, comp = M_.soude()
    o = np.argsort(comp, kind="stable")
    return [(ii, M_.P[ii].mean(0), M_.P[ii].min(0), M_.P[ii].max(0)) for ii in np.split(o, np.cumsum(np.bincount(comp))[:-1]) if len(ii)]


def colle_a(O, W, ii, os_):
    W[ii] = 0
    W[ii, O.i(os_)] = 1


def voile(M_, O, W, ii, mat, L, p0, axe, large):
    """Drapeau : la toile quitte la hampe peu a peu et suit deux os."""
    s = np.clip((M_.P[ii] - p0) @ unit(axe) / large, 0, 1)
    W[ii] = 0
    W[ii, O.i(mat)] = 1 - np.clip(s / .45, 0, 1)
    W[ii, O.i(L[0])] = np.clip(s / .45, 0, 1) - np.clip((s - .45) / .55, 0, 1)
    W[ii, O.i(L[1])] = np.clip((s - .45) / .55, 0, 1)


def main_a(p, c, but, k, d0=None, d1=None, coude=None):
    """Amene une main vers un point (repere du modele), arme tendue de d0 (repos) vers d1. k : 0 = pose des articulations, 1 = pose demandee."""
    s = 1 if c == "_G" else -1
    if k <= .002:
        return
    ic = p.O.i("Main" + c)
    R0 = p.monde()[ic][0].copy()
    a = p.monde()[ic][1]
    p.ik2("Bras" + c, "Avbras" + c, a + (np.asarray(but, float) - a) * k, coude or (-.5, s, -.45))
    R1 = tourne(unit(np.array(d0, float)), unit(np.array(d1, float))) if d0 is not None else np.eye(3)
    p._oriente(ic, interp(quat(R0), quat(R1), k))


def fantassin(nom, E, arme_d=None, arme_g=None, jupe=60, extra=None, petit=900):
    """Squelette d'un petit soldat. E : reperes mesures sur le modele, cote gauche."""
    M_ = Modele(nom)
    O = Os()
    zb, zv, zt, zc = E["buste"]
    O("Racine", None, (0, 0, 0), (0, 0, 10), 1, "-")
    O("Bassin", "Racine", (0, 0, zb), (0, 0, zv), E.get("rb", 13), "|ET")
    O("Ventre", "Bassin", (0, 0, zv), (0, 0, zt), E.get("rb", 13))
    O("Torse", "Ventre", (0, 0, zt), (-1, 0, zc - 5), E.get("rt", 14))
    O("Cou", "Torse", (-1, 0, zc), (0, 0, zc + 4), 6)
    O("Tete", "Cou", (0, 0, zc + 4), (3, 0, E["crane"]), 13)
    O.pair("Bras", "Torse", E["ep"], E["coude"], E.get("ra", 6), "B|")
    O.pair("Avbras", "Bras", E["coude"], E["main"], E.get("ra", 6), "B")
    O.pair("Main", "Avbras", E["main"], np.array(E["main"]) + (6, 0, 0), 5, "B")
    O.pair("Cuisse", "Bassin", E["hanche"], E["genou"], 8, "J|")
    O.pair("Jambe", "Cuisse", E["genou"], E["chev"], 7, "J")
    O.pair("Pied", "Jambe", E["chev"], np.array(E["boule"]) + (5, 0, 3), 5, "J")
    for i, q in enumerate(O.grp):
        if q:
            O.grp[i] = q.replace("|_G", "_G|").replace("|_D", "_D|")
    if E.get("jupe"):
        (x1, y1, z1), (x2, y2, z2) = E["jupe"]
        O.pair("JupeAv", "Bassin", (x1, y1, z1), (x2, y2, z2), 10)
        O.pair("JupeAr", "Bassin", (-x1, y1, z1), (-x2, y2, z2), 10)
    if extra:
        extra(O)
    for i, n in enumerate(O.nom):
        if n.startswith(("Jupe", "Tablier")):
            O.grp[i] = "ET"
        elif n.startswith("Cape"):
            O.grp[i] = "CA"
        elif O.grp[i] is None and n in ("Fanion", "Voile1", "Voile2", "Pointe"):
            O.grp[i] = "-"
    g = groupes(M_)
    g[(g == "") & (M_.P[:, 2] < jupe)] = "ET"
    g[g == "ET"] = np.where((M_.piece() == 4)[g == "ET"], "CA" if "Cape1" in O.nom else "ET", "ET")
    W = poids(M_, O, g, lisse=9, petit=petit, souple=np.isin(g.astype(str), ["J_G", "J_D", "ET", "CA"]))
    ch = {c: [(np.array(E[a]) * (1, k, 1), np.array(E[b]) * (1, k, 1)) for a, b in (("ep", "coude"), ("coude", "main"))] for c, k in (("_G", 1), ("_D", -1))}
    L = morceaux(M_)
    for ii, m, lo, hi in L:
        q = g[ii[0]]
        for c in ("_G", "_D"):
            if np.mean(g[ii] == "B" + c) > .85:
                d = np.minimum(*[dist_seg(M_.P[ii], a, b) for a, b in ch[c]])
                e_ = np.ptp(M_.P[ii], axis=0)
                if E.get("manche") and m[0] > 2 and 64 < m[2] < 85 and (e_[2] > 12.5 and d.max() < 16 or m[0] < 15.5 and e_.max() < 7):
                    colle_a(O, W, ii, "Avbras" + c)                # manche large et son ourlet
                elif d.max() > E.get("loin", 13) or np.linalg.norm(m - ch[c][1][1]) < 6:
                    colle_a(O, W, ii, "Main" + c)
        for z in E.get("fixe", ()):                                # boite (minimum, maximum) -> os
            if all(z[0][i] < m[i] < z[1][i] for i in range(3)) and np.ptp(M_.P[ii], axis=0).max() < 30:
                colle_a(O, W, ii, z[2])
        if q == "" and lo[2] > E["casque"]:                       # casque, cornes, yeux : d'un bloc avec la tete
            colle_a(O, W, ii, "Tete")
    return M_, O, W, g, L, Deux(O, E["boule"], E["chev"])


def oriente_main(p, c, k, d0, d1):
    """Tourne seulement la main : l'arme passe de sa direction du moment a d1 (repere du modele)."""
    if k <= .002:
        return
    ic = p.O.i("Main" + c)
    R0 = p.monde()[ic][0].copy()
    p._oriente(ic, interp(quat(R0), quat(tourne(unit(np.array(d0, float)), unit(np.array(d1, float)))), min(1, k)))


def pose_monde(p, nom, k, R, T):
    """Detache un os : il glisse vers une position et une orientation donnees dans le repere du modele."""
    O, i = p.O, p.O.i(nom)
    Rp, Tp = p.monde()[O.par[i]]
    Ri, Ti = p.monde()[i]
    R_, T_ = interp(quat(Ri), quat(R), k), Ti + (np.array(T, float) - Ti) * k
    p.L[i] = Rp.T @ R_
    p.D[i] = Rp.T @ (T_ - Tp) - (O.tete[i] - O.tete[O.par[i]])
    p._m = None


def jupes(p, u, lev, amp, cyc=2, k=.95, haut=99):
    """Les pans suivent les cuisses, ondulent et se soulevent."""
    for c in ("_G", "_D"):
        a = math.degrees(math.asin(max(-1, min(1, p.monde()[p.O.i("Cuisse" + c)][0][0, 2]))))
        if "JupeAv_G" in p.O.nom:
            p.r("JupeAv" + c, p=k * min(0, a) + .3 * lev + .4 * amp * on(u, .2, cyc), r=.3 * amp * on(u, .4, cyc)).r("JupeAr" + c, p=min(haut, k * max(0, a) + .5 * lev) + .5 * amp * on(u, .5, cyc), r=.3 * amp * on(u, .1, cyc))


def flotte(p, u, lev, amp, cyc=2):
    """Etendard : la hampe ploie, la toile ondule."""
    if "Fanion" in p.O.nom:
        p.r("Fanion", p=-.25 * lev + .35 * amp * on(u, .05, cyc), r=.3 * amp * on(u, .3, cyc))
        p.r("Voile1", y=.9 * amp * on(u, .2, cyc) + .5 * lev, p=.4 * amp * on(u, .35, cyc)).r("Voile2", y=1.3 * amp * on(u, .02, cyc) + .6 * lev, p=.5 * amp * on(u, .15, cyc))


def allures(D, tissu, bras, V):
    """Repos, marche et course communs aux soldats a pied. V : reglages de chacun."""
    e = V.get("e", 1.0)

    def repos(p, u, t):
        b = on(u, 0, 2)
        p.d("Bassin", y=1.4 * e * on(u), z=(-3.0 + .7 * b) * e, x=-1).r("Bassin", y=-7, r=1.4 * on(u))
        p.r("Ventre", p=3 + .8 * b).r("Torse", p=3 - 1.8 * b, y=-3, r=-1.6 * on(u))
        reg = cle(u, (0, 0), (.18, 0), (.28, 16), (.46, 14), (.58, -15), (.78, -13), (.90, 0), (1, 0))
        p.r("Cou", p=1.5 * b, y=4 + reg * .4).r("Tete", y=6 + reg * .6, p=-3 - 1.2 * b, r=reg * .15)
        bras(p, u, "Repos")
        D.pose(p, G=dict(dx=6 * e, dy=2 * e), D=dict(dx=-6 * e, dy=3 * e, ouvre=.25))
        tissu(p, u, 0, 2.5, 2)

    def marche(p, u, t):
        w, c2 = on(u, .02), C(TAU * u)
        p.d("Bassin", y=2.2 * e * w, z=(-4.5 + 2.0 * C(2 * TAU * (u - .30))) * e).r("Bassin", r=4 * w, y=-7 * c2, p=4)
        p.r("Ventre", p=3, r=-2 * w, y=4 * c2).r("Torse", p=4, r=-3.5 * w, y=9 * c2).r("Cou", y=-4 * c2, p=-3).r("Tete", p=-5 + 2.5 * on(u, .1, 2), y=-3 * c2, r=2.5 * on(u, -.1))
        bras(p, u, "Marche")
        L, h, duty = V["marche"]
        D.pas(p, u, duty, L, h, talon=26, avant=-14)
        tissu(p, u, 5, 4.5, 2)

    def course(p, u, t):
        w, c2 = on(u, .02), C(TAU * u)
        p.d("Bassin", y=1.8 * e * w, z=(-6.0 + 3.6 * C(2 * TAU * (u - .43))) * e, x=1).r("Bassin", r=4.5 * w, y=-9 * c2, p=8)
        p.r("Ventre", p=5, r=-2 * w, y=5 * c2).r("Torse", p=6, r=-4 * w, y=13 * c2).r("Cou", y=-5 * c2, p=-7).r("Tete", p=-9 + 3.5 * on(u, .1, 2), y=-4 * c2, r=3 * on(u, -.1))
        bras(p, u, "Course")
        L, h, duty = V["course"]
        D.pas(p, u, duty, L, h, talon=36, avant=-15)
        tissu(p, u, 14, 7, 2)
    m, c = V["marche"], V["course"]
    return [Clip("Repos", V.get("tr", 2.8), repos), Clip("Marche", V["tm"], marche, vitesse=m[0] / m[2] / V["tm"]), Clip("Course", V["tc"], course, vitesse=c[0] / c[2] / V["tc"])]


def chutes(D, tissu, H, e=1.0, T=(.85, .95), rayon=11, d0=(1, 0, 0), sol=((-.35, -1, -.04), (1, -.5, -.04)), libre=(1, 0, 0)):
    """Deux morts : a la renverse, ou a genoux puis face contre terre. H : hauteur des hanches.
    d0 : direction de l'arme au repos ; sol : ses directions une fois a terre (a la renverse, face contre terre)."""
    def arriere(p, u, t):
        a = cle(u, (0, 0), (.16, .10), (.62, 1), (.72, .955), (.82, 1), (1, 1))
        s = bosse(u, 0, .12, .2, .55)
        p.d("Bassin", x=(-8 * s - 24 * a) * e, z=-(H - rayon) * a).r("Bassin", p=-86 * a, r=7 * a)
        p.r("Ventre", p=-10 * s + 5 * a).r("Torse", p=-16 * s + 3 * a, y=16 * s).r("Cou", p=20 * s - 4 * a).r("Tete", p=26 * bosse(u, .1, .4, .55, .68) - 6 * a, y=22 * a, r=10 * a)
        for c, k in (("_G", 1), ("_D", -1)):
            p.r("Bras" + c, p=-52 * s + 8 * a, r=(24 * s + (58 if k < 0 else 40) * a) * k).r("Avbras" + c, p=-18 * s + 62 * a)
            p.r("Cuisse" + c, p=-46 * s - (22 if k > 0 else 6) * a, r=9 * k * a).r("Jambe" + c, p=40 * s + (34 if k > 0 else 9) * a).r("Pied" + c, p=18 * a)
        q = cle(u, (.05, 0), (.60, 1), (1, 1))
        oriente_main(p, "_D", q, d0, sol[0])
        oriente_main(p, "_G", q, libre, (.25, .5, 1) if libre[0] else (.3, 1, 0))
        tissu(p, u, -10 * a, 0, 1)

    def avant(p, u, t):
        a = cle(u, (0, 0), (.34, 1), (1, 1))                       # les genoux plient
        b = cle(u, (.32, 0), (.68, 1), (.76, .96), (.84, 1), (1, 1))      # le buste tombe
        s = bosse(u, 0, .12, .22, .45)
        p.d("Bassin", x=(6 * a + 12 * b) * e, z=-(H * .54) * a - (H * .46 - rayon) * b).r("Bassin", p=-6 * s + 10 * a + 72 * b, y=-8 * a)
        p.r("Ventre", p=10 * a - 8 * b).r("Torse", p=-14 * s + 14 * a - 8 * b, y=12 * s).r("Cou", p=16 * a - 14 * b).r("Tete", p=20 * a - 24 * b, y=-30 * b)
        for c, k in (("_G", 1), ("_D", -1)):
            p.r("Bras" + c, p=16 * a - (112 if k < 0 else 76) * b, r=(8 * a + 24 * b) * k).r("Avbras" + c, p=26 * a + 10 * b)
            p.r("Cuisse" + c, p=-22 * a + 26 * b, r=6 * k * a).r("Jambe" + c, p=98 * a - 88 * b).r("Pied" + c, p=34 * a + 14 * b)
        q = cle(u, (.25, 0), (.66, 1), (1, 1))
        oriente_main(p, "_D", q, d0, sol[1])
        oriente_main(p, "_G", q, libre, (.2, .6, 1) if libre[0] else (1, .5, 0))
        tissu(p, u, 8 * a - 24 * b, 0, 1)
    return [Clip("Mort", T[0], arriere, False), Clip("Mort2", T[1], avant, False)]


def sbire_melee():
    """Combattant : masse a la main droite, ecu au bras gauche, fanion au dos."""
    E = dict(buste=(58, 66, 76, 97), crane=119, casque=96, ep=(-2, 14.3, 90), coude=(-3.5, 20.5, 77), main=(15, 16, 71), hanche=(0, 9.5, 57), genou=(4, 9.9, 31), chev=(-1, 9.9, 8), boule=(8, 9.9, 0), jupe=((8, 6, 60), (13, 9, 33)), fixe=[((22, 4, 50), (60, 40, 100), "Main_G"), ((0, -20, 48), (16, -7, 66), "Bassin")])

    def plus(O):
        O("Fanion", "Torse", (-12, -11, 98), (-14, -11, 146), 4)
        O("Voile1", "Fanion", (-14, -9, 122), (-14, 2, 122), 4)
        O("Voile2", "Voile1", (-14, 2, 122), (-14, 16, 120), 4)
    M_, O, W, g, L, D = fantassin("MinionMelee", E, jupe=57, extra=plus)
    for ii, m, lo, hi in L:
        if lo[2] > 84 and m[0] < -8 and hi[2] > 126:
            if hi[1] - lo[1] > 12:
                voile(M_, O, W, ii, "Fanion", ("Voile1", "Voile2"), np.array((-14, -9.5, 120)), (0, 1, 0), 26)
            else:
                colle_a(O, W, ii, "Fanion")
    d0 = (29.5, -38, 32)

    def tissu(p, u, lev, amp, cyc):
        jupes(p, u, lev, amp, cyc)
        flotte(p, u, lev, amp, cyc)

    def bras(p, u, q):
        c2 = C(TAU * u)
        if q == "Repos":
            b = on(u, .1, 2)
            p.r("Bras_D", p=-6 + 2 * b, r=3).r("Avbras_D", p=-8 + 2 * b).r("Main_D", p=5 * on(u, .2, 2), y=12)
            p.r("Bras_G", p=-10 + 1.5 * b, r=-3).r("Avbras_G", p=-6 + 1.5 * b, y=-6)
        else:
            k = 1 if q == "Course" else .6
            p.r("Bras_D", p=-26 * k * c2 + 4, r=6 * k).r("Avbras_D", p=-12 * k - 9 * k * max(0, c2)).r("Main_D", p=9 * k * on(u, .1, 2), y=14 * k)
            p.r("Bras_G", p=16 * k * c2 - 14, r=-5 * k).r("Avbras_G", p=-8 * k + 4 * k * on(u, .1, 2), y=-8)

    def masse(p, u, t):
        """La masse passe par-dessus l'epaule et s'abat devant."""
        a = cle(u, (0, 0), (.25, 1), (.31, .9), (.40, 0), (1, 0))
        d = cle(u, (0, 0), (.25, -.15), (.40, 1), (.58, .85), (1, 0))
        p.d("Bassin", x=-7 * a + 13 * d, z=-3 - 1 * a - 7 * d).r("Bassin", y=-16 * a + 18 * d, p=-3 * a + 8 * d)
        p.r("Ventre", y=-10 * a + 10 * d, p=-8 * a + 11 * d).r("Torse", y=-16 * a + 18 * d, p=-12 * a + 16 * d, r=-5 * a + 5 * d).r("Cou", y=16 * a - 18 * d, p=-6 * d).r("Tete", y=20 * a - 20 * d, p=6 * a - 10 * d)
        p.r("Bras_G", p=-24 * a + 22 * d, r=-14 * a - 12 * d).r("Avbras_G", p=-24 * a - 6 * d)
        k = bosse(u, .0, .16, .62, 1)
        main_a(p, "_D", cles(u, (0, (15, -16, 71)), (.13, (8, -27, 88)), (.26, (-11, -23, 112)), (.33, (6, -19, 113)), (.40, (31, -7, 82)), (.52, (26, 3, 55)), (.62, (23, 4, 53)), (1, (15, -16, 71))), k,
               d0, cles(u, (0, d0), (.13, (.25, -.75, .75)), (.26, (-.75, -.25, .70)), (.33, (-.1, -.2, 1)), (.40, (1, .08, -.12)), (.52, (.72, .30, -.72)), (.62, (.70, .30, -.70)), (1, d0)))
        D.pose(p, G=dict(dx=5 + 15 * bosse(u, .22, .37, .66, .98), dz=7 * bosse(u, .22, .29, .30, .38), dy=2), D=dict(dx=-7, dy=3, pitch=16 * d, ouvre=.25))
        tissu(p, u, 12 * d, 3, 1)

    def ecu(p, u, t):
        """Coup d'ecu, tout le poids derriere."""
        a = cle(u, (0, 0), (.25, 1), (.31, .9), (.40, 0), (1, 0))
        d = cle(u, (0, 0), (.25, -.15), (.40, 1), (.56, .9), (1, 0))
        p.d("Bassin", x=-8 * a + 16 * d, z=-3 - 4 * a - 6 * d).r("Bassin", y=16 * a - 18 * d, p=2 * a + 8 * d)
        p.r("Ventre", y=10 * a - 12 * d, p=6 * a + 6 * d).r("Torse", y=16 * a - 20 * d, p=6 * a + 8 * d).r("Cou", y=-14 * a + 18 * d, p=-8 * d).r("Tete", y=-18 * a + 22 * d, p=-6 * a - 8 * d)
        p.r("Bras_D", p=-20 * a + 34 * d, r=10 * a + 8 * d).r("Avbras_D", p=-18 * a).r("Main_D", y=16 * a, p=-10 * a)
        main_a(p, "_G", cles(u, (0, (15, 16, 71)), (.26, (5, 19, 80)), (.40, (37, 6, 82)), (.56, (36, 6, 80)), (1, (15, 16, 71))), bosse(u, 0, .18, .66, 1), (1, 0, 0), cles(u, (0, (1, 0, 0)), (.26, (.9, .35, .15)), (.40, (1, -.12, .05)), (1, (1, 0, 0))), (-.3, 1, -.7))
        D.pose(p, D=dict(dx=-5 + 17 * bosse(u, .22, .37, .66, .98), dz=7 * bosse(u, .22, .29, .30, .38), dy=3), G=dict(dx=2, dy=2, pitch=16 * d))
        tissu(p, u, 12 * d, 3, 1)
    V = dict(marche=(42, 9, .56), course=(52, 17, .36), tm=.66, tc=.47)
    return "MinionMelee", M_, O, W, allures(D, tissu, bras, V) + [Clip("Attaque", .80, masse, False), Clip("Attaque2", .75, ecu, False)] + chutes(D, tissu, 57, d0=d0)


def sbire_mage():
    """Mage encapuchonne : baton a droite, bougies sur les epaules."""
    E = dict(buste=(58, 66, 76, 92), crane=120, casque=99, ep=(-2, 13.8, 90), coude=(-5, 23, 76), main=(20, 10, 75), hanche=(0, 9.5, 57), genou=(4, 10, 31), chev=(-2, 10, 8), boule=(7, 10, 0), jupe=((7, 7, 62), (20, 13, 11)), loin=15, ra=7, manche=True)

    def plus(O):
        O("Pointe", "Tete", (-9, 0, 117), (-22, 0, 107), 5)
    M_, O, W, g, L, D = fantassin("MinionCaster", E, jupe=61, extra=plus)
    for ii, m, lo, hi in L:
        if g[ii[0]] == "" and abs(m[1]) > 9 and 92 < m[2] < 118 and hi[2] - lo[2] < 24:      # bougies et coulures : sur les epaules
            colle_a(O, W, ii, "Torse")
    iv, it = O.i("Tete"), O.i("Pointe")
    k = np.clip((-9 - M_.P[:, 0]) / 9, 0, 1) * (M_.P[:, 2] > 101) * (g == "")
    W[:, it] += W[:, iv] * k
    W[:, iv] *= 1 - k
    d0 = (0, 0, 1)

    def tissu(p, u, lev, amp, cyc):
        jupes(p, u, lev, amp * .8, cyc, 1.0, 20)
        p.r("Pointe", p=-.5 * lev + 2.0 * amp * on(u, .3, cyc), y=1.6 * amp * on(u, .1, 1))

    def bras(p, u, q):
        c2 = C(TAU * u)
        if q == "Repos":
            b = on(u, .1, 2)
            p.r("Bras_G", p=-4 + 2 * b).r("Avbras_G", p=-6 + 3 * b)
            main_a(p, "_D", (20, -13, 75 + .6 * b), 1, d0, (.05, -.05, 1))      # le baton reste plante au sol
        else:
            c = 1 if q == "Course" else .55
            p.r("Bras_G", p=17 * c * c2 - 6, r=-7 * c).r("Avbras_G", p=-10 * c)
            p.r("Bras_D", p=-9 * c * c2 - 4, r=6 * c)
            m = p.point("Avbras_D")
            main_a(p, "_D", m, 1, d0, (.30 * c + .10 * c * on(u, .1), -.10, 1))

    def sort(p, u, t):
        """Le baton se dresse, l'autre main rassemble la lueur, puis tout part vers l'avant."""
        a = cle(u, (0, 0), (.27, 1), (.33, .9), (.40, 0), (1, 0))
        d = cle(u, (0, 0), (.27, -.1), (.40, 1), (.60, .8), (1, 0))
        p.d("Bassin", x=-6 * a + 9 * d, z=-3 + 1.5 * a - 3 * d).r("Bassin", y=-10 * a + 12 * d, p=-3 * a + 5 * d)
        p.r("Ventre", y=-6 * a + 7 * d, p=-7 * a + 8 * d).r("Torse", y=-10 * a + 12 * d, p=-11 * a + 13 * d).r("Cou", y=11 * a - 12 * d, p=4 * a - 6 * d).r("Tete", y=12 * a - 14 * d, p=8 * a - 12 * d)
        k_ = bosse(u, 0, .16, .64, 1)
        main_a(p, "_D", cles(u, (0, (20, -13, 75)), (.27, (4, -22, 96)), (.34, (14, -18, 98)), (.40, (31, -8, 86)), (.60, (30, -8, 82)), (1, (20, -13, 75))), k_, d0, cles(u, (0, (.05, -.05, 1)), (.27, (-.42, -.18, 1)), (.34, (0, -.1, 1)), (.40, (.88, .10, .80)), (.60, (.80, .10, .85)), (1, (.05, -.05, 1))))
        main_a(p, "_G", cles(u, (0, (20, 10, 75)), (.27, (12, 14, 92)), (.40, (30, 14, 88)), (.60, (28, 16, 86)), (1, (20, 10, 75))), k_, d0, cles(u, (0, d0), (.27, (-.3, 0, 1)), (.40, (.5, 0, .9)), (1, d0)))
        D.pose(p, G=dict(dx=4 + 8 * bosse(u, .24, .38, .66, .98), dz=5 * bosse(u, .24, .30, .31, .39)), D=dict(dx=-6, dy=2, pitch=12 * max(0, d)))
        tissu(p, u, 10 * d, 4, 1)
    V = dict(marche=(32, 7, .56), course=(43, 9, .39), tm=.66, tc=.43)
    return "MinionCaster", M_, O, W, allures(D, tissu, bras, V) + [Clip("Attaque", .95, sort, False)] + chutes(D, tissu, 57, rayon=12, d0=d0, libre=d0, sol=((-.8, -1, 0), (1, -.7, 0)))


def sbire_super():
    """Colosse en armure : marteau de siege a deux mains, cape, etendard."""
    E = dict(buste=(70, 79, 90, 111), crane=138, casque=112, ep=(-2, 17, 106), coude=(-4, 28, 88), main=(21, 22.5, 84), hanche=(0, 12.5, 68), genou=(5, 13.7, 37), chev=(-1, 13.7, 10), boule=(9, 13.7, 0), rb=16, rt=19, ra=9, loin=17, fixe=[((4, 20, 55), (24, 36, 83), "Avbras_G"), ((4, -36, 55), (24, -20, 83), "Avbras_D")])

    def plus(O):
        O("Tablier1", "Bassin", (16, 0, 72), (17, 0, 48), 10)
        O("Tablier2", "Tablier1", (17, 0, 48), (18, 0, 26), 10)
        O("TablierAr", "Bassin", (-14, 0, 70), (-17, 0, 28), 11)
        O("Cape1", "Torse", (-12, 0, 110), (-22, 0, 76), 14)
        O("Cape2", "Cape1", (-22, 0, 76), (-33, 0, 40), 14)
        O("Fanion", "Torse", (-15, 14, 108), (-20, 15, 188), 4)
        O("Voile1", "Fanion", (-21, 17, 155), (-21, 33, 155), 5)
        O("Voile2", "Voile1", (-21, 33, 155), (-21, 54, 152), 5)
    M_, O, W, g, L, D = fantassin("MinionSuper", E, jupe=63, extra=plus, petit=1400)
    for ii, m, lo, hi in L:
        if hi[2] > 150 and m[0] < -10 and np.mean(g[ii] == "") > .8:
            if hi[1] - lo[1] > 14:
                voile(M_, O, W, ii, "Fanion", ("Voile1", "Voile2"), np.array((-21, 16.5, 155)), (0, 1, 0), 38)
            else:
                colle_a(O, W, ii, "Fanion")
    d0 = (11, -1, 40)

    def tissu(p, u, lev, amp, cyc):
        A = [math.degrees(math.asin(max(-1, min(1, p.monde()[p.O.i("Cuisse" + c)][0][0, 2])))) for c in ("_G", "_D")]
        p.r("Tablier1", p=.85 * min(0, *A) + .5 * amp * on(u, .2, cyc)).r("Tablier2", p=-.35 * min(0, *A) + .8 * amp * on(u, .05, cyc))
        p.r("TablierAr", p=.85 * max(0, *A) + .5 * lev + .5 * amp * on(u, .5, cyc))
        suit(p, ["Cape1", "Cape2"], .1, amp, u, cyc, lev)
        flotte(p, u, lev, amp, cyc)

    def bras(p, u, q):
        c2 = C(TAU * u)
        if q == "Repos":
            b = on(u, .1, 2)
            p.r("Bras_D", p=-4 + 2 * b, r=3).r("Avbras_D", p=-4 + 2 * b).r("Main_D", p=3 * on(u, .2, 2))
            p.r("Bras_G", p=5 + 2 * b, r=-6).r("Avbras_G", p=6 + 3 * b)
        else:
            k = 1 if q == "Course" else .7
            p.r("Bras_D", p=-15 * k * c2 - 2, r=5 * k).r("Avbras_D", p=-9 * k - 4 * k * c2).r("Main_D", p=-14 * k + 5 * k * on(u, .1, 2))      # le marteau repose vers l'epaule
            p.r("Bras_G", p=26 * k * c2 + 3, r=-9 * k).r("Avbras_G", p=-10 * k - 9 * k * max(0, -c2))

    def fendoir(p, u, t):
        """Le marteau monte derriere la tete, a deux mains, et fend le sol."""
        a = cle(u, (0, 0), (.27, 1), (.32, .95), (.40, 0), (1, 0))
        d = cle(u, (0, 0), (.27, -.15), (.40, 1), (.62, .95), (1, 0))
        p.d("Bassin", x=-10 * a + 16 * d, z=-3 + 1 * a - 15 * d).r("Bassin", p=-7 * a + 13 * d, y=-8 * a + 8 * d)
        p.r("Ventre", p=-10 * a + 16 * d, y=-5 * a + 5 * d).r("Torse", p=-14 * a + 20 * d, y=-8 * a + 8 * d).r("Cou", p=9 * a - 14 * d, y=8 * a - 6 * d).r("Tete", p=12 * a - 14 * d, y=8 * a - 8 * d)
        k = bosse(u, 0, .17, .68, 1)
        bt = cles(u, (0, (21, -22, 84)), (.14, (22, -20, 104)), (.27, (-6, -16, 136)), (.33, (14, -13, 136)), (.40, (45, -8, 78)), (.50, (44, -7, 63)), (.64, (43, -7, 63)), (1, (21, -22, 84)))
        dr = cles(u, (0, d0), (.14, (0, -.2, 1)), (.27, (-.85, -.12, .42)), (.33, (-.1, 0, 1)), (.40, (1, .08, -.42)), (.50, (.86, .08, -.70)), (.64, (.86, .08, -.70)), (1, d0))
        main_a(p, "_D", bt, k, d0, dr, (-.4, -1, .1))
        k2 = bosse(u, .06, .22, .60, .80)
        main_a(p, "_G", p.point("Avbras_D") - unit(dr) * 15 + (0, 3, 0), k2, (0, 0, 1), unit(dr), (-.4, 1, .1))
        D.pose(p, G=dict(dx=6 + 18 * bosse(u, .22, .37, .70, .98), dz=11 * bosse(u, .22, .29, .30, .385), dy=3), D=dict(dx=-9, dy=4, pitch=20 * max(0, d), ouvre=.25))
        tissu(p, u, 14 * a + 10 * d, 3, 1)

    def revers(p, u, t):
        """Large balayage du marteau, de la droite vers la gauche."""
        a = cle(u, (0, 0), (.27, 1), (.32, .95), (.40, 0), (1, 0))
        d = cle(u, (0, 0), (.27, -.15), (.40, 1), (.60, 1.1), (1, 0))
        p.d("Bassin", x=-8 * a + 14 * d, z=-3 - 3 * a - 8 * d).r("Bassin", y=-20 * a + 24 * d, p=6 * d)
        p.r("Ventre", y=-12 * a + 14 * d, p=3 * a + 8 * d).r("Torse", y=-20 * a + 24 * d, p=8 * d, r=4 * d).r("Cou", y=20 * a - 24 * d).r("Tete", y=24 * a - 30 * d, p=-8 * d)
        k = bosse(u, 0, .17, .68, 1)
        dr = cles(u, (0, d0), (.14, (.1, -.6, .8)), (.27, (-.35, -.95, .35)), (.34, (.5, -.9, .1)), (.40, (1, .05, -.02)), (.50, (.45, .95, .05)), (.62, (.25, 1, .15)), (1, d0))
        main_a(p, "_D", cles(u, (0, (21, -22, 84)), (.14, (12, -36, 92)), (.27, (-4, -40, 96)), (.34, (18, -34, 86)), (.40, (40, -10, 78)), (.50, (32, 14, 80)), (.62, (28, 17, 84)), (1, (21, -22, 84))), k, d0, dr, (-.4, -1, .1))
        p.r("Bras_G", p=20 * a + 34 * d, r=-22 * a - 24 * d).r("Avbras_G", p=-14 * a - 10 * d)
        D.pose(p, D=dict(dx=-8 + 20 * bosse(u, .22, .37, .70, .98), dz=10 * bosse(u, .22, .29, .30, .385), dy=4), G=dict(dx=6, dy=3, pitch=14 * max(0, d)))
        tissu(p, u, 14 * d, 4, 1)
    V = dict(marche=(50, 11, .60), course=(62, 16, .44), tm=.86, tc=.62, e=1.25, tr=3.2)
    return "MinionSuper", M_, O, W, allures(D, tissu, bras, V) + [Clip("Attaque", 1.05, fendoir, False), Clip("Attaque2", 1.05, revers, False)] + chutes(D, tissu, 68, 1.25, (1.1, 1.2), 16, d0=d0, sol=((-.2, -1, .10), (1, -.35, .10)))


def sbire_canon():
    """Affut a quatre roues, servant a l'arriere. Les roues tournent en jeu selon la distance parcourue."""
    M_ = Modele("MinionSiege")
    O = Os()
    O("Racine", None, (0, 0, 0), (0, 0, 10), 1, "-")
    O("Chassis", "Racine", (-30, 0, 24.4), (40, 0, 40), 20, "")
    O.pair("RoueAv", "Chassis", (30, 38, 24.4), (30, 44, 24.4), 24, "-")
    O.pair("RoueAr", "Racine", (-30, 38, 24.4), (-30, 44, 24.4), 24, "-")
    O("Canon", "Chassis", (2, 0, 58), (60, 0, 78), 20, "-")
    O("Servant", "Chassis", (-43, 0, 52), (-44, 0, 74), 10, "SV")
    O("TeteS", "Servant", (-43, 0, 75), (-42, 0, 90), 8, "SV")
    for c, k in (("_G", 1), ("_D", -1)):
        O("BrasS" + c, "Servant", (-44, 9.5 * k, 71), (-31, 7.5 * k, 60), 4, "SV")
    O("Sac", "Chassis", (-52, 20, 58), (-60, 20, 42), 10, "-")
    O("Fanion", "Chassis", (-46, -20, 44), (-54, -26, 128), 4, "-")
    O("Voile1", "Fanion", (-52, -25, 98), (-42, -26, 98), 5, "-")
    O("Voile2", "Voile1", (-42, -26, 98), (-26, -27, 96), 5, "-")
    pc = M_.piece()
    L = morceaux(M_)
    g = np.full(len(M_.P), "", object)
    fix = []
    for ii, m, lo, hi in L:
        q = pc[ii[0]]
        if q in (5, 6):
            fix.append((ii, ("RoueAv" if q == 5 else "RoueAr") + ("_G" if m[1] > -.5 else "_D")))
        elif q == 7:
            fix.append((ii, "Canon"))
        elif hi[2] > 98 or (m[0] < -44 and m[1] < -17 and m[2] > 60):
            fix.append((ii, "Voile" if hi[0] - lo[0] > 14 else "Fanion"))
        elif lo[0] < -56 and m[1] > 8:
            fix.append((ii, "Sac"))
        elif -57 < m[0] < -29 and abs(m[1]) < 15 and m[2] > 53 and hi[0] < -24:
            g[ii] = "SV"
            if lo[2] > 73:
                fix.append((ii, "TeteS"))
    W = poids(M_, O, g, lisse=5, petit=700)
    for ii, n in fix:
        if n == "Voile":
            voile(M_, O, W, ii, "Fanion", ("Voile1", "Voile2"), np.array((-52, -25, 98)), (1, 0, 0), 27)
        else:
            colle_a(O, W, ii, n)

    def drap(p, u, lev, amp, cyc=2):
        p.r("Fanion", p=-.3 * lev + .3 * amp * on(u, .05, cyc), r=.25 * amp * on(u, .3, cyc))
        p.r("Voile1", y=.9 * amp * on(u, .2, cyc) - .3 * lev).r("Voile2", y=1.4 * amp * on(u, .02, cyc) - .4 * lev)

    def servant(p, u, b, lev=0):
        p.r("Servant", p=3 * b).r("TeteS", p=-2 * b)
        for c, k in (("_G", 1), ("_D", -1)):
            p.r("BrasS" + c, p=4 * b - lev, r=-.25 * lev * k)

    def repos(p, u, t):
        b = on(u, 0, 2)
        servant(p, u, b)
        p.r("TeteS", y=cle(u, (0, 0), (.2, 0), (.3, 28), (.48, 26), (.6, -30), (.8, -28), (.92, 0), (1, 0)))
        p.r("Canon", p=.6 * on(u, .1)).r("Sac", p=1.5 * b)
        drap(p, u, 0, 4)

    def route(f, n):
        def g_(p, u, t):
            j = f * (.6 * on(u, 0, n) + .4 * on(u, .3, n + 1))
            p.d("Chassis", z=.9 * j).r("Chassis", p=-.8 * j, r=1.5 * f * on(u, .1, n - 1))
            p.r("Canon", p=1.4 * f * on(u, .2, n)).r("Sac", p=5 * f * on(u, .15, n), r=3 * f * on(u, .4, n - 1))
            servant(p, u, 1.6 * f * on(u, .05, n), 3 * f)
            p.r("Servant", p=5 * f, r=-2.4 * f * on(u, .1, n - 1)).r("TeteS", r=3 * f * on(u, 0, n - 1), p=-4 * f)
            drap(p, u, 8 * f, 7 * f)
        return g_

    def tir(p, u, t):
        """Le servant se penche sur la culasse, met le feu, puis tout l'affut recule."""
        a = cle(u, (0, 0), (.22, 1), (.34, 1), (.40, 0), (1, 0))
        k = 0.0 if u < .40 else math.exp(-(u - .40) * 9.5) * min(1, (u - .40) / .025)
        r = 0.0 if u < .40 else math.exp(-(u - .40) * 5.0) * min(1, (u - .40) / .05) * (1 - bosse(u, .85, 1, 2, 3))
        x = -13 * r
        p.d("Racine", x=x)
        w = math.degrees(x / 24.4)
        for q in ("RoueAv_G", "RoueAv_D", "RoueAr_G", "RoueAr_D"):
            p.r(q, p=w)
        p.r("Chassis", p=1.2 * a - 9 * k + 3.0 * bosse(u, .52, .60, .60, .74))
        for q in ("RoueAv_G", "RoueAv_D"):
            p.d(q, z=0)
        p.d("Canon", x=-17 * k - 3 * r, z=-5 * k).r("Canon", p=1.5 * a - 8 * k)
        p.r("Servant", p=20 * a - 16 * k + 14 * bosse(u, .50, .60, .72, .95)).r("TeteS", p=-14 * a - 14 * k + 10 * bosse(u, .50, .60, .72, .95))
        for c, s_ in (("_G", 1), ("_D", -1)):
            p.r("BrasS" + c, p=-26 * a - 86 * bosse(u, .36, .44, .62, .9), r=-22 * s_ * bosse(u, .36, .44, .62, .9))      # les mains sur les oreilles
        p.r("Sac", p=-16 * k)
        drap(p, u, 34 * k, 8 * k + 3, 1)

    def mort(p, u, t):
        """Une roue lache, l'affut s'affaisse, le canon pique du nez et le servant bascule."""
        a = cle(u, (0, 0), (.40, 1), (.50, .90), (.60, 1), (1, 1))
        b = cle(u, (.05, 0), (.55, 1), (.68, .93), (.80, 1), (1, 1))
        p.d("Chassis", z=-9 * a).r("Chassis", p=13 * a, r=15 * a, y=4 * a)
        pose_monde(p, "RoueAv_D", b, rx(math.radians(82)) @ ry(math.radians(40)), (48, -66, 5))
        p.d("RoueAv_G", z=6 * a).r("RoueAv_G", r=-26 * a)
        p.r("RoueAr_G", r=12 * a, p=20 * a).r("RoueAr_D", r=10 * a, p=26 * a)
        p.r("Canon", p=15 * b, y=-10 * b, r=8 * b).d("Canon", x=8 * b, z=-5 * b)
        s = bosse(u, 0, .12, .2, .4)
        p.r("Servant", p=-16 * s + 52 * b, r=14 * b).r("TeteS", p=-14 * s + 24 * b, y=22 * b)
        for c, k in (("_G", 1), ("_D", -1)):
            p.r("BrasS" + c, p=-70 * s + 30 * b, r=-30 * s * k)
        p.r("Sac", p=10 * a, r=-24 * b).d("Sac", z=-6 * b)
        p.r("Fanion", r=24 * b, p=-14 * b).r("Voile1", y=-12 * b, p=20 * b).r("Voile2", p=16 * b)
    return "MinionSiege", M_, O, W, [Clip("Repos", 2.8, repos), Clip("Marche", .8, route(.7, 2), vitesse=120), Clip("Course", .7, route(1.0, 3), vitesse=290), Clip("Attaque", 1.0, tir, False), Clip("Mort", 1.0, mort, False)]


BETES = {f.__name__: f for f in (lynx, loup, ours, revenant, gland, golem, dame, pion, rampant, faucon, tourelle, follet, araignee, sbire_melee, sbire_mage, sbire_canon, sbire_super)}
VUES = {}

if __name__ == "__main__":
    A = sys.argv[sys.argv.index("--") + 1:]
    if A[0] == "mesures":
        for n in A[1:]:
            mesures(n)
        sys.exit()
    os_, gros_ = "os" in A, "gros" in A
    quoi = [a[2:] for a in A if a.startswith("c=")]
    for a in A:
        if a not in BETES:
            continue
        nom, M_, O, W, clips = BETES[a]()
        voir = [c for c in clips if not quoi or c.nom in quoi[0].split("+")]
        exporte(nom, M_, O, W, clips)
        import json
        f = os.path.join(os.path.dirname(os.path.abspath(__file__)), "betes.json")
        T = json.load(open(f, encoding="utf-8")) if os.path.exists(f) else {}
        T[nom] = {c.nom: [round(c.duree, 3), round(c.vitesse, 1)] for c in clips}
        json.dump(T, open(f, "w", encoding="utf-8"), indent=1, sort_keys=True)
        L_ = ["// Ecrit par Art/betes.py : cm parcourus par seconde quand le pas est joue a vitesse normale (marche, course)."]
        L_ += ['{ TEXT("%s"), %.1ff, %.1ff },' % (k, v.get("Marche", [0, 0])[1], v.get("Course", [0, 0])[1]) for k, v in sorted(T.items())]
        open(os.path.join(os.path.dirname(ART), "..", "Source", "MobaArena", "MobaBetes.inl"), "w", encoding="utf-8").write("\n".join(L_) + "\n")
        if "nu" not in A:
            planche(nom, M_, O, W, voir, **{**dict(os_=os_), **VUES.get(a, {}), **(dict(n=4, px=(560, 480), marge=1.0) if gros_ else {})})
