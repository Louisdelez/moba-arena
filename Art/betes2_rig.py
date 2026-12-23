"""Os, poids et animations des betes de betes2.py.  Meme atelier que betes_val.py (voir squelette.py pour le repere).

  & 'E:\\Moba Arena\\Art\\pool.ps1' -Max 1 -Timeout 400 'betes2_rig:monture'       -> SK_C_Monture.rig + planche A_C_Monture.png
  ... 'betes2_rig:monture os'   os dessines       ... 'betes2_rig:monture c=Marche+Mort gros'   quelques clips, en grand
  ... 'betes2_rig:planche'      les sept betes ensemble
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import squelette as SQ
import betes_val as BV
from betes_val import *
from blib import spline

ETIQ += [q for q in ("SELLE", "TAPIS", "ETG", "ETD", "PAN1", "PAN2", "PAN3", "PAN4") if q not in ETIQ]      # la liste est partagee avec monstres_val.eti

PC_LANT = [(-430, 172, 88), (-190, 172, 88), (190, 172, 88), (430, 172, 88), (-430, -172, 88), (-190, -172, 88), (190, -172, 88), (430, -172, 88), (-150, 0, 330), (120, 0, 335)]      # Porteciel : crochets des lanternes (partages avec le modele)

PAN_FILS = [("Tete", (-1, 8.8, 139), (3, 9, 184)), ("Tete", (-1, -8.8, 139), (3, -9, 184)), ("Torse", (-9.4, 0, 111), (-25, 0, 184)), ("Avbras_G", (11, 30, 103.5), (8, 34, 186)), ("Avbras_D", (11, -30, 103.5), (8, -34, 186)),
            ("Cuisse_G", (9.9, 8.8, 43.5), (28, 14, 186)), ("Cuisse_D", (9.9, -8.8, 43.5), (28, -14, 186))]      # Pantin : (os tenu, attache du bas, attache a la croix), partage avec le modele
LIANE = [(0, 0, 10), (-20, 2, 30), (-35, 6, 60), (-34, 7, 94), (-18, 4, 124), (8, 0, 141), (34, -4, 136), (50, -6, 114), (48, -5, 90), (33, -2, 80), (22, 1, 92)]      # PlanteLiane : trajet de la liane au repos

FIG = .94                                                      # Figurant : echelle finale du costume
TIGE = [(0, 0, 6), (-11, 1, 26), (-17, 0, 50), (-10, 0, 72)]      # PlanteTir : tige, puis axe du carquois
CARQ = [(-11, 0, 73), (31, 0, 97)]

BETES = {}
VUES = {}

def bete(f):
    BETES[f.__name__] = f
    return f


# ------------------------------------------------------------------ Outils
def vers_(p, nom, d, k):
    """Couche un os vers une direction du modele, par la rotation la plus courte ; k de 0 (pose courante) a 1."""
    if k <= 0:
        return p
    i = p.O.i(nom)
    R, T = p.monde()[i]
    v = unit(p.point(nom) - T)
    p._oriente(i, tourne(v, unit(v * (1 - k) + unit(np.asarray(d, float)) * k)) @ R)
    return p


def double(O, W, P, parent, dos, f):
    """Une part f(P) du poids d'un os passe a sa doublure : la peau du dessus peut retomber sur celle du dessous."""
    k = np.clip(f(P), 0, 1)
    W[:, O.i(dos)] += W[:, O.i(parent)] * k
    W[:, O.i(parent)] *= 1 - k


def charniere(M_, sel, t):
    """Pan cousu par un cote : (centre de la charniere, son axe, bout libre, dehors)."""
    P, a, b = M_.P[sel], t[sel] < .12, t[sel] > .75
    c = P[a].mean(0)
    axe = np.linalg.svd(P[a] - c)[2][0]
    bout = P[b].mean(0)
    n = unit(np.cross(axe, bout - c))
    n = n * np.sign(n @ M_.N[sel].mean(0) + 1e-9)
    axe = axe * np.sign(np.cross(axe, bout - c) @ n)          # tourner de + autour de l'axe leve le bout libre
    return c, axe, bout, n


# ================================================================== 1. Monture
@bete
def monture():
    M_ = Modele("C_Monture")
    e, t_ = etiquettes(M_), M_.C[:, 3]
    P = M_.P
    tete0 = lambda q: eul(27) @ (np.array(q, float) * 1.06) + (87, 0, 213)
    HA, GE, JR, CH = (-56, 12.5, 122), (-38, 17, 89), (-73, 15.5, 57), (-66, 15.5, 15)
    EP, CO, CA, BO = (40, 13.5, 122), (26, 15.5, 95), (35, 15.5, 51), (33, 15.5, 15)
    pans = ("PAN1", "PAN2", "PAN3", "PAN4")
    ch = {q: charniere(M_, e == q, t_) for q in pans}
    O = Os()
    O("Racine", None, (0, 0, 0), (0, 0, 10), 1, "-")
    O("Bassin", "Racine", (-52, 0, 124), (-76, 0, 126), 18)
    O("Ventre", "Bassin", (-44, 0, 122), (-26, 0, 120), 19)
    O("Torse", "Ventre", (-22, 0, 120), (36, 0, 120), 22)
    O("Cou1", "Torse", (42, 0, 128), (62, 0, 157), 17)
    O("Cou2", "Cou1", (62, 0, 157), (81, 0, 198), 12)
    O("Tete", "Cou2", (83, 0, 207), tete0((38, 0, -6)), 10, "-")
    O("Machoire", "Tete", tete0((-1, 0, -8)), tete0((34, 0, -13)), 4, "-")
    O.pair("Oreille", "Tete", tete0((-6, 7.5, 5.5)), tete0((-17, 26, 9)), 3, "-")
    O("Queue1", "Bassin", (-80, 0, 135), (-88, 0, 128), 5, "QUEUE|")
    O("Queue2", "Queue1", (-88, 0, 128), (-93, 0, 114), 4, "QUEUE")
    O("DosA", "Bassin", (-58, 0, 144), (-58, 0, 154), 5, "-")          # la peau du dessus, qui retombe a plat quand la bete se vide
    O("DosB", "Ventre", (-34, 0, 142), (-34, 0, 152), 5, "-")
    O("DosC", "Torse", (12, 0, 142), (12, 0, 152), 5, "-")
    O("Selle", "DosC", (0, 0, 158), (0, 0, 172), 5, "-")
    O.pair("Etrier", "Selle", (4, 25, 128), (4, 32.5, 80), 4, "-")
    O.pair("Bras", "Torse", EP, CO, 11, "@|")
    O.pair("Avbras", "Bras", CO, CA, 6, "@")
    O.pair("Carpe", "Avbras", CA, BO, 4, "@")
    O.pair("Patte", "Carpe", BO, (43, 15.5, 2), 5, "@")
    O.pair("Cuisse", "Bassin", HA, GE, 14, "%|")
    O.pair("Jambe", "Cuisse", GE, JR, 7, "%")
    O.pair("Metat", "Jambe", JR, CH, 4, "%")
    O.pair("Pied", "Metat", CH, (-56, 15.5, 2), 5, "%")
    for q, m in zip(pans, ("DosA", "DosA", "Torse", "Torse")):
        O("Pan" + q[3], m, ch[q][0], ch[q][2], 4, "-")
    grp(O, {"@": "BR", "%": "JA"})
    inv, comp = M_.soude()
    nb = np.bincount(comp)
    chair = comp == int(np.argmax(nb))
    g = np.where(np.isin(e, ("BRG", "BRD", "JAG", "JAD", "QUEUE")), e, "")
    W = poids(M_, O, g, net=2.6, lisse=6, petit=260)
    bride(M_, O, W, ("Cuisse_G", "Cuisse_D"), lambda P: np.where(e == "", np.clip((122 - P[:, 2]) / 20, 0, 1) * np.clip((np.abs(P[:, 1]) - 3) / 8, 0, 1), 1))
    bride(M_, O, W, ("Bras_G", "Bras_D"), lambda P: np.where(e == "", np.clip((126 - P[:, 2]) / 20, 0, 1) * np.clip((np.abs(P[:, 1]) - 4) / 8, 0, 1), 1))
    haut = lambda P: doux(P[:, 2], 106, 140)
    for a, b in (("Bassin", "DosA"), ("Ventre", "DosB"), ("Torse", "DosC")):
        double(O, W, P, a, b, haut)
    dur = {"TETE": "Tete", "MACH": "Machoire", "ORG": "Oreille_G", "ORD": "Oreille_D", "SELLE": "Selle", "ETG": "Etrier_G", "ETD": "Etrier_D"}
    spec = np.isin(e, tuple(dur) + ("TAPIS",) + pans)
    pattes = np.isin(e, ("BRG", "BRD", "JAG", "JAD")) & (nb[comp] > 260)
    recolle(M_, W, 260, spec, chair | pattes)
    k = e == "TAPIS"                                           # tapis, sangle, poitrail : ils epousent la peau
    W[k] = epouse(M_, W, P[k], chair, 5)
    bride(M_, O, W, ("Cuisse_G", "Cuisse_D", "Bras_G", "Bras_D"), lambda P: np.where(e == "TAPIS", 0, 1))
    for a, b in dur.items():
        colle_a(O, W, np.where(e == a)[0], b)
    for q in pans:
        k = e == q
        f = doux(t_[k], 0, .45)[:, None]
        W[k] = epouse(M_, W, P[k], chair, 5) * (1 - f)
        W[k, O.i("Pan" + q[3])] += f[:, 0]
    W = quatre(W)
    AR = Trois(O, (-56, 15.5, 0), CH, JR, .43, .42, arriere=(-68, 15.5, 0))
    AV = Trois(O, (43, 15.5, 0), BO, CA, .42, 1.55, ("Bras", "Avbras", "Carpe", "Patte"), .7, -1, (31, 15.5, 0))
    SE = (0, 0, 158)

    def dos(p, z=0.0, inc=0.0, x=0.0, y=0.0, flex=0.0, r=0.0, lac=0.0):
        """Le dos d'abord : l'assise est posee a (x, y, 158 + z), inclinee de inc ; la croupe flechit dessous."""
        p.r("Bassin", p=inc + flex, r=r, y=lac).r("Ventre", p=-flex * .55, y=-lac * .6)
        p.plat("Torse", p=inc, r=r * .35, y=-lac * .35)
        q = p.point("Selle", SE)
        p.d("Bassin", x=x - q[0], y=y - q[1], z=158 + z - q[2])

    def pans_(p, u, k, vib=0.0):
        """Pans ouverts : k de 0 (cousu) a 1 (battant)."""
        for i, q in enumerate(pans):
            a = k[i] if isinstance(k, (list, tuple)) else k
            autour(p, "Pan" + q[3], ch[q][1], 118 * a + vib * a * on(u, .23 * i, 5))

    def oreilles(p, a, y=0):
        for c, k in (("_G", 1), ("_D", -1)):
            p.r("Oreille" + c, y=k * a, r=k * a * .3)

    def etriers(p, u, amp, cyc=1, vent=0, k=.85):
        for c, d in (("_G", 0), ("_D", .5 if cyc == 1 else .08)):
            p.mele("Etrier" + c, k, vent + amp * on(u, d - .1, cyc), 0, .35 * amp * on(u, d + .2, cyc))

    def tas(p, k, t=0.0):
        """La bete vide : un tas de peaux et d'etoffes, la selle dessus, les pattes en vrac.  k : part affaissee."""
        if k <= 0:
            return
        for c in "ABC":
            p.d("Dos" + c, z={"A": -36, "B": -36, "C": -37}[c] * k)
        for n, d in (("Cuisse_G", (.75, .72, -.34)), ("Jambe_G", (-.62, .80, -.16)), ("Metat_G", (.86, .55, 0)), ("Pied_G", (.95, .2, -.04)),
                     ("Cuisse_D", (.25, -.95, -.34)), ("Jambe_D", (-.95, -.35, -.16)), ("Metat_D", (-.55, -.85, 0)), ("Pied_D", (-.3, -.95, -.04)),
                     ("Bras_G", (-.55, .75, -.42)), ("Avbras_G", (.80, .62, -.12)), ("Carpe_G", (.10, 1, 0)), ("Patte_G", (-.5, .85, -.04)),
                     ("Bras_D", (-.20, -.85, -.42)), ("Avbras_D", (.95, -.35, -.12)), ("Carpe_D", (.75, -.66, 0)), ("Patte_D", (.7, -.7, -.04)),
                     ("Cou1", (.93, .22, -.20)), ("Cou2", (.62, .78, -.10)), ("Queue1", (-.9, -.3, -.3)), ("Queue2", (-.8, -.6, -.1))):
            vers_(p, n, d, k)
        vers_(p, "Etrier_G", (.25, .95, -.2), k)
        vers_(p, "Etrier_D", (.15, -.95, -.2), k)
        p.mele("Tete", k, 6, 62, -34)
        au_sol(p, ("Cuisse_G", "Jambe_G", "Metat_G", "Pied_G", "Cuisse_D", "Jambe_D", "Metat_D", "Pied_D", "Bras_G", "Avbras_G", "Carpe_G", "Patte_G", "Bras_D", "Avbras_D", "Carpe_D", "Patte_D", "Queue1", "Queue2"), 4.5)
        au_sol(p, ("Etrier_G", "Etrier_D"), 4.5 + 9 * k)

    def repos(p, u, t):
        b = on(u, 0, 3)
        hip = cle(u, (0, 0), (.30, 0), (.44, 1), (.86, 1), (1, 0))      # il se repose sur une hanche
        y = cle(u, (.06, 0), (.16, 17), (.34, 15), (.50, -20), (.70, -18), (.84, 0), (1, 0))
        ac = bosse(u, .885, .905, .915, .955) * S(TAU * t * 9)         # une couture tire : un frisson
        dos(p, -1.2 + .35 * b, .4 * b, .8 * on(u, .2), 1.4 * on(u), 0, -1.6 * hip)
        p.d("DosA", z=.5 * b).d("DosB", z=.7 * b).d("DosC", z=.5 * b)
        p.d("Selle", z=-.5 * b)
        p.r("Cou1", p=3 + 1.3 * b, y=y * .35 + 2 * ac).r("Cou2", p=2 + .8 * on(u, -.05, 3), y=y * .40 - 3 * ac)
        p.r("Tete", p=7 + 1.2 * on(u, -.10, 3), y=y * .45 + 5 * ac, r=-.12 * y + 4 * ac)
        p.r("Machoire", p=1.5 + 1.5 * (.5 + .5 * on(u, -.05, 3)))
        oreilles(p, 3 * on(u, .3))
        for c, k, L_ in (("_G", 1, (.10, .16, .52)), ("_D", -1, (.38, .44, .74))):
            p.r("Oreille" + c, y=k * 30 * sum(bosse(u, a, a + .012, a + .02, a + .045) for a in L_), p=14 * bosse(u, L_[2] - .05, L_[2] - .02, L_[2] + .08, L_[2] + .12))
        fo = bosse(u, .60, .615, .625, .65) + bosse(u, .655, .67, .68, .71)
        p.r("Queue1", p=2 * b - 26 * fo, y=6 * on(u, .1, 2)).r("Queue2", p=-20 * fo, y=9 * on(u, 0, 2))
        etriers(p, u, 1.6, 2)
        AR.pose(p, G=dict(dx=3), D=dict(dx=-4 + 5 * hip, dz=1.0 * hip, pitch=16 * hip))
        AV.pose(p, G=dict(dx=-2), D=dict(dx=3))

    def marche(p, u, t):
        L_, du = 90, .62
        w, c_ = on(u, .02), C(TAU * u)
        dos(p, -4.6 + 1.3 * C(2 * TAU * (u - .32)), .9 * on(u, .20, 2), 1.0 * on(u, .1, 2), 1.7 * w, 1.0 * on(u, .1, 2), 2.6 * w, -3.0 * c_)
        p.r("Cou1", p=15 + 3.2 * on(u, .02, 2), y=2 * c_).r("Cou2", p=6 + 2.0 * on(u, -.05, 2))
        p.r("Tete", p=-4 + 2.6 * on(u, .30, 2), r=1.5 * w).r("Machoire", p=2 + 1.0 * on(u, .1, 2))
        oreilles(p, -4 + 5 * on(u, .1, 2))
        p.r("Queue1", p=4 * on(u, .1, 2), y=7 * w).r("Queue2", p=5 * on(u, 0, 2), y=10 * on(u, -.1))
        etriers(p, u, 5.0)
        for c, d in (("_G", 0), ("_D", .5)):
            x, z, r = foulee(u - d, du, L_, 13, talon=30, avant=-7)
            AR.pied(p, c, 1 + x, -3.0, z, r)
            x, z, r = foulee(u - d - .24, du, L_, 15, talon=26, avant=-6)
            p.d("Bras" + c, x=.09 * x, z=.10 * z)
            AV.pied(p, c, -3 + x, -3.0, z, r)

    def course(p, u, t):
        """Galop a quatre temps : arriere gauche, arriere droit, avant gauche, avant droit, puis suspension (de 0,79 a 1), membres ramasses. Le dos reste plat."""
        L_, du = 86, .27
        f = C(TAU * (u - .33))                                  # +1 : corps etendu, -1 : ramasse
        dos(p, -5.0 + 4.2 * C(TAU * (u - .90)), .6 + 3.0 * C(TAU * (u - .63)), 1.6 * f, .8 * on(u, .1), -2.5 + 8.5 * f, 1.2 * on(u, .05))
        p.r("Cou1", p=19 + 5 * f - 3 * C(TAU * (u - .63))).r("Cou2", p=9 + 4 * f)
        p.r("Tete", p=-7 - 5 * f + 3 * on(u, .1)).r("Machoire", p=3 + 2 * on(u, .3))
        oreilles(p, -34 + 5 * on(u, .2))
        p.r("Queue1", p=-26 + 9 * on(u, .15)).r("Queue2", p=-20 + 12 * on(u, .03))
        etriers(p, u, 6, 1, 20, .8)
        for c, a, b in (("_G", .0, .40), ("_D", .11, .52)):
            x, z, r = foulee(u - a, du, L_, 30, talon=44, avant=-8)
            AR.pied(p, c, 8 + x, -5, z, r, pm=.5 * z)
            x, z, r = foulee(u - b, du, L_, 33, talon=36, avant=-7)
            p.d("Bras" + c, x=.12 * x, z=.14 * z)
            AV.pied(p, c, -4 + x, -5, z, r)

    def appel(p, u, t):
        """Un tas d'etoffes se gonfle, la croupe monte, puis l'avant, la tete se jette en arriere ; les coutures claquent l'une apres l'autre."""
        k = 1 - doux(u, .08, .52)                               # part encore affaissee
        cr, av = cle(u, (.06, 0), (.46, 1.05), (.60, 1), (1, 1)), cle(u, (.18, 0), (.60, 1.06), (.74, 1), (1, 1))
        z = -89 * (1 - av) - 4 * bosse(u, .60, .70, .74, .92)
        inc = 24 * (cr - av)
        dos(p, z, inc, -4 * (1 - av), 0, 0, 7 * S(TAU * 1.5 * u) * (1 - doux(u, .2, .8)))
        fri = bosse(u, .66, .72, .80, .96) * S(TAU * t * 13)
        p.r("Cou1", p=3 - 16 * bosse(u, .40, .62, .68, .92), y=3 * fri).r("Cou2", p=2 - 14 * bosse(u, .44, .66, .72, .94), y=-4 * fri)
        p.r("Tete", p=7 - 16 * bosse(u, .46, .68, .74, .96), r=7 * fri).r("Machoire", p=2 + 9 * bosse(u, .46, .64, .74, .94))
        oreilles(p, -30 * bosse(u, .30, .5, .7, .95) + 8 * fri)
        p.r("Queue1", p=-20 * bosse(u, .3, .5, .6, .9)).r("Queue2", p=-20 * bosse(u, .34, .54, .64, .94))
        l = 1 - doux(u, .30, .62)
        AR.pose(p, G=dict(dx=3 - 10 * l, dy=5 * l), D=dict(dx=-4 - 6 * l, dy=5 * l))
        l = 1 - doux(u, .34, .68)
        AV.pose(p, G=dict(dx=-2 + 22 * l, dy=5 * l), D=dict(dx=3 + 30 * l, dy=5 * l))
        tas(p, k)
        etriers(p, u, 10 * (1 - doux(u, .5, 1)), 3, k=.85 * (1 - k))
        pans_(p, u, [cle(u, (0, 1), (a - .16, 1), (a, -.05), (a + .06, 0), (1, 0)) for a in (.56, .64, .72, .80)], 9)

    def mort(p, u, t):
        """Les fils lachent, les pans s'ouvrent, la bete se vide et retombe en tas."""
        k = cle(u, (.10, 0), (.40, .60), (.70, 1), (1, 1))
        s_ = bosse(u, .0, .10, .14, .30)
        zz = cle(u, (.08, 0), (.30, -30), (.56, -84), (.66, -90), (.76, -88.0), (.86, -89), (1, -89))
        dos(p, zz + 3 * s_, -5 * s_ + 7 * bosse(u, .16, .34, .42, .66), -3 * s_ - 4 * k, 0, 0, 6 * bosse(u, .2, .4, .5, .7))
        p.r("Cou1", p=3 - 16 * s_ + 6 * k).r("Cou2", p=2 - 15 * s_).r("Tete", p=7 - 20 * s_).r("Machoire", p=2 + 10 * bosse(u, .02, .10, .5, .8))
        oreilles(p, -26 * s_ + 14 * bosse(u, .56, .68, .72, .9))
        p.r("Queue1", p=-24 * bosse(u, .15, .4, .5, .75))
        AR.pose(p, G=dict(dx=3, dy=6 * k), D=dict(dx=-4, dy=6 * k))
        AV.pose(p, G=dict(dx=-2 + 9 * k, dy=6 * k), D=dict(dx=3 + 12 * k, dy=6 * k))
        tas(p, k)
        etriers(p, u, 12 * (1 - k), 2, k=.8 * (1 - k))
        pans_(p, u, [cle(u, (0, 0), (a, 0), (a + .20, 1.10), (.62, .92), (.80, 1.02), (1, 1)) for a in (.02, .10, .06, .14)], 10 * (1 - doux(u, .5, .9)))
    clips = [Clip("Repos", 4.8, repos), Clip("Marche", 29 / 30, marche, vitesse=90 / .62 / (29 / 30)), Clip("Course", 17 / 30, course, vitesse=86 / .27 / (17 / 30)), Clip("Appel", .8, appel, False), Clip("Mort", .7, mort, False)]
    raideur(M_, O, W, clips, {"Pied_G": (-56, 15.5, 0), "Pied_D": (-56, -15.5, 0), "Patte_G": (43, 15.5, 0), "Patte_D": (43, -15.5, 0)}, e)
    detache(M_, O, W, clips, 260, spec)
    for c in clips:
        L_ = []
        for u in np.arange(0, 1.001, .125):
            p = pose_a(O, c, u)
            q, R = p.point("Selle", SE), p.monde()[O.i("Selle")][0]
            L_.append("%.3f: x %.1f z %.1f inc %.1f" % (u, q[0], q[2], math.degrees(math.asin(np.clip(-R[2, 0], -1, 1)))))
        log("assise", c.nom, " | ".join(L_))
    return "C_Monture", M_, O, W, clips


VUES["monture"] = dict(vues=((-90, 6), (-38, 34)), n=8, px=(330, 330), cadre=((5, 0, 135), 330))

# ================================================================== 2. Porteciel
@bete
def porteciel():
    """La passerelle ne bouge jamais (on se tient dessus) : le corps monte et descend au-dessus d'elle, les cordages absorbent."""
    M_ = Modele("C_Porteciel")
    e, t_ = etiquettes(M_), M_.C[:, 3]
    P = M_.P
    a_ = np.abs(P[:, 1])
    O = Os()
    O("Racine", None, (0, 0, 0), (0, 0, 10), 1, "-")
    O("Passerelle", "Racine", (0, 0, 0), (60, 0, 0), 20, "-")
    O("Corps", "Racine", (50, 0, 478), (190, 0, 470), 130)
    O("Abdo1", "Corps", (-80, 0, 466), (-260, 0, 456), 100)
    O("Abdo2", "Abdo1", (-270, 0, 455), (-440, 0, 432), 85)
    O("Abdo3", "Abdo2", (-450, 0, 430), (-650, 0, 388), 55)
    O("Tete", "Corps", (228, 0, 455), (320, 0, 450), 60, "-")
    O.pair("Antenne1", "Tete", (300, 34, 498), (470, 142, 562), 8, "-")
    O.pair("Antenne2", "Antenne1", (470, 142, 562), (742, 392, 486), 8, "-")
    O.pair("AileA", "Corps", (70, 105, 540), (120, 480, 585), 30, "-")
    O.pair("AileB", "AileA", (120, 480, 585), (120, 880, 600), 30, "-")
    O.pair("AileC", "AileB", (120, 880, 600), (110, 1300, 580), 30, "-")
    O.pair("AileD", "Corps", (-70, 100, 503), (-230, 480, 530), 30, "-")
    O.pair("AileE", "AileD", (-230, 480, 530), (-400, 900, 515), 30, "-")
    for i, c in enumerate(PC_LANT):
        h = np.array(c, float) + ((0, 0, 42) if i > 7 else (0, 0, -7))
        O("Lant%d" % i, "Corps" if i > 7 else "Passerelle", h, h - (0, 0, 60), 10, "-")
    for i in range(3):
        O("Queue%d" % (i + 1), "Queue%d" % i if i else "Passerelle", (-592 - 52 * i, 0, -20 - 9 * i), (-644 - 52 * i, 0, -29 - 9 * i), 10, "-")
    inv, comp = M_.soude()
    nb = np.bincount(comp)
    chair = (comp == int(np.argmax(np.where(np.bincount(comp, (e == "").astype(float)) > .5 * nb, nb, 0))))
    W = poids(M_, O, np.full(len(P), "", object), net=2.4, lisse=8, petit=400)
    # la tete tourne d'un bloc doux
    k = doux(P[:, 0], 205, 262)[:, None] * chair[:, None]
    W *= 1 - k
    W[:, O.i("Tete")] += k[:, 0]
    spec = e != ""
    recolle(M_, W, 400, spec, chair)
    colle_a(O, W, np.where(e == "TETE")[0], "Tete")
    colle_a(O, W, np.where(e == "FIX")[0], "Passerelle")
    cote = np.where(P[:, 1] > 0, "_G", "_D")

    def chaine(k, x, os_, joints, larg):
        """os_ : du corps vers le bout ; joints : ou l'on passe de l'un a l'autre."""
        W[k] = 0
        for c in ("_G", "_D"):
            q = np.where(k & (cote == c))[0]
            r = np.ones(len(q))
            for n, j, l in zip(os_[:-1], joints, larg):
                m = doux(x[q], j - l, j + l)
                W[q, O.i(n if n == "Corps" or n == "Tete" else n + c)] += r * (1 - m)
                r = r * m
            W[q, O.i(os_[-1] + c)] += r
    chaine(np.isin(e, ("AVG", "AVD")), a_, ("Corps", "AileA", "AileB", "AileC"), (118, 480, 880), (34, 170, 190))
    chaine(np.isin(e, ("ARG", "ARD")), a_, ("Corps", "AileD", "AileE"), (112, 480), (32, 190))
    L_ = np.hypot(P[:, 0] - 300, a_ - 34)
    chaine(np.isin(e, ("AIG", "AID")), L_, ("Tete", "Antenne1", "Antenne2"), (-5, 200), (4, 130))
    # cordages : du corps a la passerelle ; les pattes qui les tiennent suivent le meme partage
    k = e == "P1"
    top = {}
    for c in np.unique(comp[k]):
        q = np.where(comp == c)[0]
        top[c] = epouse(M_, W, [P[q[np.argmax(P[q, 2])]]], chair, 8)[0]
    for q in np.where(k)[0]:
        W[q] = top[comp[q]] * (1 - t_[q])
        W[q, O.i("Passerelle")] += t_[q]
    k = np.where(e == "P2")[0]
    f = np.clip((390 - P[k, 2]) / (390 - 108), 0, 1)
    W[k] = 0
    W[k, O.i("Corps")] = 1 - f
    W[k, O.i("Passerelle")] = f
    H = np.array([c[:2] for c in PC_LANT], float)
    for q in np.where(np.isin(e, ("LANT", "P3")))[0]:
        W[q] = 0
        W[q, O.i("Lant%d" % int(((H - P[q, :2]) ** 2).sum(1).argmin()))] = 1
    tiges(W, O, e == "BARBE", t_, "Passerelle", ("Queue1", "Queue2", "Queue3"))
    W = quatre(W)

    def vol(p, u, amp, moy, av, cyc=1.0):
        """Battement lourd : la descente est vive, la remontee plus lente ; le bout de l'aile traine derriere l'epaule."""
        f = TAU * u + .42 * S(TAU * u)
        haut, vit = C(f), S(f)                                  # vit > 0 : l'aile descend
        lag, lag2 = S(f - .35), S(f - .75)
        p.d("Corps", z=-15 * S(TAU * (u + .02)), x=-7 * av * C(TAU * (u - .1))).r("Corps", p=av * 4 + 2.6 * S(TAU * (u - .12)))
        p.r("Abdo1", p=-1.5 * av - 3.2 * S(TAU * (u - .20))).r("Abdo2", p=-1.0 * av - 3.6 * S(TAU * (u - .28))).r("Abdo3", p=1.5 - 4.2 * S(TAU * (u - .36)))
        p.r("Tete", p=-3 * av - 2.4 * S(TAU * (u - .12)))
        for c, k in (("_G", 1), ("_D", -1)):
            a = moy + amp * haut
            p.r("AileA" + c, p=1.5 + (5.5 + 3 * av) * vit, y=-k * (6 * vit + 4 * av * haut), r=k * a)
            p.r("AileB" + c, p=2.0 * lag, r=k * (.22 * amp * haut + .36 * amp * lag - 3))
            p.r("AileC" + c, p=3.0 * lag2, r=k * (.16 * amp * haut + .52 * amp * lag2 - 5))
            p.r("AileD" + c, p=1.0 + (6.0 + 3 * av) * vit, y=-k * (3 * vit + 2 * av * haut), r=k * (a - 2.2))
            p.r("AileE" + c, p=1.5 * lag, r=k * (.24 * amp * haut + .42 * amp * lag2 - 4))

    def vent(p, u, av, n=1):
        for c, k in (("_G", 1), ("_D", -1)):
            p.r("Antenne1" + c, p=-5 * av + 4 * on(u, .12, n), y=k * (13 * av + 3 * on(u, .05, n)), r=k * 3 * on(u, .3, n))
            p.r("Antenne2" + c, p=-3 * av + 6 * on(u, -.02, n), y=k * (12 * av + 5 * on(u, -.08, n)), r=k * 4 * on(u, .15, n))
        for i, c in enumerate(PC_LANT):
            p.mele("Lant%d" % i, 1, 13 * av + (3.5 + 1.5 * av) * on(u, .13 * i, n if i % 3 else 2 * n), 0, 2.6 * on(u, .29 * i + .2, n))
        for i in range(3):
            p.r("Queue%d" % (i + 1), p=(-10 + 10 * av if i == 0 else -7 * (1 - av)) + (7 + 3 * i) * on(u, .1 - .22 * i, 2), y=(4 + 3 * i) * on(u, .3 - .2 * i, 1))

    def repos(p, u, t):
        vol(p, u, 27, 9, 0)
        vent(p, u, 0)

    def marche(p, u, t):
        vol(p, u, 31, 8, 1)
        vent(p, u, 1)
    clips = [Clip("Repos", 2.4, repos), Clip("Marche", 1.9, marche, vitesse=1250)]
    raideur(M_, O, W, clips, {}, e)
    for c in clips:
        z = [pose_a(O, c, u).point("AileC_G")[2] for u in np.linspace(0, 1, 25)]
        b = [deforme(M_, O, W, pose_a(O, c, u))[0][(e == "") & (np.abs(P[:, 0]) < 200)][:, 2].min() for u in np.linspace(0, 1, 9)]
        log("bout d'aile", c.nom, "z", round(min(z)), "a", round(max(z)), " ventre au plus bas", round(min(b)))
    return "C_Porteciel", M_, O, W, clips


VUES["porteciel"] = dict(vues=((-38, 34), (0, 6), (-90, 5)), n=8, px=(420, 300), cadre=((0, 0, 460), 2950))

# ================================================================== 3. Dragon
@bete
def dragon():
    M_ = Modele("C_Dragon")
    e, t_ = etiquettes(M_), M_.C[:, 3]
    P = M_.P
    TE = lambda q: eul(14) @ (np.array(q, float) * .78) + (152, 0, 205)
    EP, CO, CA, BO = (60, 25, 138), (42, 36, 88), (66, 37, 32), (72, 38, 9)
    HA, GE, JR, CH = (-60, 23, 126), (-30, 34, 82), (-84, 33, 44), (-66, 34, 9)
    O = Os()
    O("Racine", None, (0, 0, 0), (0, 0, 10), 1, "-")
    O("Bassin", "Racine", (-56, 0, 128), (-84, 0, 124), 26)
    O("Ventre", "Bassin", (-38, 0, 126), (-8, 0, 126), 28)
    O("Torse", "Ventre", (0, 0, 126), (52, 0, 136), 33)
    O("Cou1", "Torse", (76, 0, 148), (116, 0, 176), 20)
    O("Cou2", "Cou1", (116, 0, 176), (146, 0, 201), 14)
    O("Tete", "Cou2", (150, 0, 205), TE((60, 0, -6)), 12, "-")
    O("Machoire", "Tete", TE((-2, 0, -9)), TE((58, 0, -20)), 5, "-")
    Q = [(-88, 0, 123), (-118, 0, 112), (-150, 0, 92), (-182, 0, 70), (-216, 0, 58)]
    for i in range(4):
        O("Queue%d" % (i + 1), "Queue%d" % i if i else "Bassin", Q[i], Q[i + 1], (18, 13, 9, 6)[i], "QUEUE|" if i == 0 else "QUEUE")
    O.pair("Aile", "Torse", (34, 25, 158), (-30, 70, 190), 6, "-")
    O.pair("Echarpe", "Torse", (34, 40, 156), (0, 45, 100), 8, "-")
    for n, m, x in (("FeuA", "Bassin", -52), ("FeuB", "Ventre", 0), ("FeuC", "Torse", 46)):
        O(n, m, (x, 0, 104), (x, 0, 140), 4, "-")
    O("FeuG", "Tete", (108, 0, 170), (150, 0, 203), 4, "-")
    O.pair("Bras", "Torse", EP, CO, 17, "@|")
    O.pair("Avbras", "Bras", CO, CA, 10, "@")
    O.pair("Carpe", "Avbras", CA, BO, 8, "@")
    O.pair("Patte", "Carpe", BO, (96, 38, 3), 8, "-")
    O.pair("Cuisse", "Bassin", HA, GE, 20, "%|")
    O.pair("Jambe", "Cuisse", GE, JR, 11, "%")
    O.pair("Metat", "Jambe", JR, CH, 8, "%")
    O.pair("Pied", "Metat", CH, (-40, 34, 3), 8, "-")
    grp(O, {"@": "BR", "%": "JA"})
    inv, comp = M_.soude()
    nb = np.bincount(comp)
    chair = comp == int(np.argmax(nb))
    g = np.where(np.isin(e, ("BRG", "BRD", "JAG", "JAD", "QUEUE")), e, "")
    g = np.where((g != "QUEUE") & (np.abs(P[:, 1]) < 21) & (P[:, 2] > 76), "", g)      # aisselles et aines : la peau du corps passe en douceur a la patte
    W = poids(M_, O, g, net=2.5, lisse=8, petit=300)
    bride(M_, O, W, ("Cuisse_G", "Cuisse_D"), lambda P: np.where(e == "", np.clip((128 - P[:, 2]) / 26, 0, 1) * np.clip((np.abs(P[:, 1]) - 2) / 21, 0, 1), 1))
    bride(M_, O, W, ("Bras_G", "Bras_D"), lambda P: np.where(e == "", np.clip((138 - P[:, 2]) / 28, 0, 1) * np.clip((np.abs(P[:, 1]) - 7) / 14, 0, 1), 1))
    dur = {"TETE": "Tete", "MACH": "Machoire", "AVG": "Patte_G", "AVD": "Patte_D", "ARG": "Pied_G", "ARD": "Pied_D", "AIG": "Aile_G", "AID": "Aile_D", "BA": "FeuA", "BB": "FeuB", "BC": "FeuC", "BD": "FeuG"}
    spec = np.isin(e, tuple(dur) + ("BARBE", "GORGE", "P1"))
    recolle(M_, W, 300, spec, chair)
    k = np.isin(e, ("GORGE", "P1"))                            # gorge et gorgerin : la peau du cou
    cou = chair & (P[:, 0] > 60) & (P[:, 2] > 118) & (np.abs(P[:, 1]) < 34)
    W[k] = epouse(M_, W, P[k], cou, 8)
    p1 = np.where(e == "P1")[0]                                 # l'or ne plie pas : chaque piece d'un bloc
    if len(p1):
        W[p1] = W[p1].mean(0)
    for a, b in dur.items():
        colle_a(O, W, np.where(e == a)[0], b)
    for a, b in (("AVG", "Carpe_G"), ("AVD", "Carpe_D"), ("ARG", "Metat_G"), ("ARD", "Metat_D")):      # la cheville reste souple
        k = np.where(e == a)[0]
        f = doux(P[k, 2], 5, 13) * .5
        W[k] *= (1 - f)[:, None]
        W[k, O.i(b)] += f
    k = e == "BARBE"
    f = doux(t_[k], .45, 1.0)[:, None] * .95
    W[k] = epouse(M_, W, P[k] * (1, .86, 1), chair, 8) * (1 - f)
    for c, s in (("_G", 1), ("_D", -1)):
        q = np.where(k & (P[:, 1] * s > 0))[0]
        W[q, O.i("Echarpe" + c)] += doux(t_[q], .45, 1.0) * .95
    W = quatre(W)
    AR = Trois(O, (-27, 34, 2), CH, JR, .42, .40, arriere=(-68, 34, 0))
    AV = Trois(O, (109, 38, 2), BO, CA, .40, 1.5, ("Bras", "Avbras", "Carpe", "Patte"), .7, -1, (70, 38, 0))

    def queue_(p, u, amp, dec=0.0, haut=0.0, cyc=1, bat=0.0):
        for i in range(4):
            p.r("Queue%d" % (i + 1), p=haut * (1.2 if i == 0 else .6) + bat * on(u, dec - .11 * i, 2 * cyc), y=(amp + 2.0 * i) * on(u, dec - .13 * i, cyc) if amp else 0)

    def ailes(p, a, b=0.0):
        """a : 0 repliees, 1 ouvertes ; b : fremissement."""
        for c, k in (("_G", 1), ("_D", -1)):
            p.r("Aile" + c, p=-6 * a, y=k * (-16 + 44 * -a), r=k * (-20 + 46 * a + b))

    def echarpes(p, u, amp, vent=0, cyc=2):
        for c, d in (("_G", 0), ("_D", .37)):
            p.mele("Echarpe" + c, .8, vent + amp * on(u, d, cyc), 0, .6 * amp * on(u, d + .27, cyc))

    def feu(p, u, k, g=0.0):
        """Les flammes dorment dans le corps ; k les fait sortir par le dos, g par la gueule."""
        for i, n in enumerate(("FeuA", "FeuB", "FeuC")):
            if k > 0:
                p.d(n, z=(45 + 8 * on(u, .31 * i, 9) + 5 * on(u, .17 * i, 14)) * k, x=-9 * k).mele(n, .75 * k, -12 + 9 * on(u, .2 + .3 * i, 7), 16 * on(u, .23 * i, 5), 11 * on(u, .4 * i, 8))
        if g > 0:
            p.d("FeuG", x=(65 + 8 * on(u, 0, 11)) * g, z=(15 - 3 * on(u, .3, 9)) * g).r("FeuG", p=69 * g + 4 * g * on(u, .2, 10))      # entre les deux machoires ouvertes

    def repos(p, u, t):
        b = on(u, 0, 2)
        y = cle(u, (.05, 0), (.15, 20), (.33, 17), (.46, -23), (.66, -20), (.80, 0), (1, 0))
        so = bosse(u, .83, .87, .90, .97)                       # il souffle des braises
        p.d("Bassin", z=-3 + .7 * b, y=1.8 * on(u)).r("Bassin", r=1.6 * on(u, .05))
        p.r("Ventre", p=.8 * b).r("Torse", p=-1.6 * b - 1.5 * so, r=-1.4 * on(u, .05))
        p.r("Cou1", p=5 + 1.8 * b - 6 * so, y=y * .35).r("Cou2", p=3 + 1.2 * on(u, -.05, 2) - 5 * so, y=y * .35)
        p.r("Tete", p=2 + 1.4 * on(u, -.10, 2) + 12 * so, y=y * .45, r=-.14 * y)
        p.r("Machoire", p=2 + 2 * (.5 + .5 * on(u, -.05, 2)) + 13 * so)
        ailes(p, .10 * (1 + b), 2 * b + 10 * bosse(u, .48, .50, .51, .54) + 10 * bosse(u, .54, .56, .57, .60))
        queue_(p, u, 5, 0, 1)
        echarpes(p, u, 2.5)
        AR.pose(p, G=dict(dx=5), D=dict(dx=-7))
        AV.pose(p, G=dict(dx=-4), D=dict(dx=5))

    def marche(p, u, t):
        L_, du = 96, .62
        w, c_ = on(u, .02), C(TAU * u)
        p.d("Bassin", y=2.6 * w, z=-6.5 + 1.6 * C(2 * TAU * (u - .32))).r("Bassin", r=3.4 * w, y=-6.5 * c_, p=1.0 * on(u, .2, 2))
        p.r("Ventre", y=5.5 * C(TAU * (u - .06)), r=-1.8 * w).r("Torse", r=-3.4 * on(u, -.18), y=5.5 * C(TAU * (u - .2)), p=1.6 * on(u, .02, 2))
        p.r("Cou1", p=15 + 2.6 * on(u, .02, 2), y=-4 * C(TAU * (u - .2))).r("Cou2", p=5 + 1.8 * on(u, -.05, 2), y=-3 * C(TAU * (u - .25)))
        p.r("Tete", p=-9 + 1.5 * on(u, -.1, 2), y=2 * c_, r=1.5 * w).r("Machoire", p=3 + 1.5 * on(u, .1, 2))
        ailes(p, .10, 3 * on(u, .1, 2))
        queue_(p, u, 8, .25, 2, 1, 2)
        echarpes(p, u, 6, 5)
        for c, d in (("_G", 0), ("_D", .5)):
            x, z, r = foulee(u - d, du, L_, 14, talon=40, avant=-12)
            AR.pied(p, c, 2 + x, -3, z, r)
            x, z, r = foulee(u - d - .23, du, L_, 15, talon=34, avant=-10)
            p.d("Bras" + c, x=.09 * x, z=.12 * z)
            AV.pied(p, c, -4 + x, -3, z, r)

    def course(p, u, t):
        """Galop bas et long, le dos ondule, la queue fait balancier."""
        L_, du = 98, .333
        f = C(TAU * (u - .30))
        p.d("Bassin", z=-12 + 5.5 * C(TAU * (u - .55)), x=3 * f).r("Bassin", p=-7 + 8 * f + 5 * C(TAU * (u - .93)))
        p.r("Ventre", p=6 - 9 * f).r("Torse", p=4 - 7 * f)
        p.r("Cou1", p=22 + 6 * f).r("Cou2", p=7 + 4 * f).r("Tete", p=-19 + 1.0 * f + 3 * on(u, .1)).r("Machoire", p=9 + 4 * on(u, .3))
        ailes(p, .28 + .10 * on(u, .2), 5 * on(u, .05))
        for i in range(4):
            p.r("Queue%d" % (i + 1), p=(9 if i == 0 else -2) - 7 * on(u, .25 - .10 * i), y=2.5 * on(u, .1 * i))
        echarpes(p, u, 10, 38, 1)
        for c, a, b in (("_G", .0, .43), ("_D", .10, .54)):
            x, z, r = foulee(u - a, du, L_, 26, talon=46, avant=-12)
            AR.pied(p, c, 14 + x, -4, z, r)
            x, z, r = foulee(u - b, du, L_, 28, talon=40, avant=-10)
            p.d("Bras" + c, x=.10 * x, z=.13 * z)
            AV.pied(p, c, -8 + x, -4, z, r)

    def appuis(p, d, a=0.0):
        AR.pose(p, G=dict(dx=5, pitch=14 * d), D=dict(dx=-7 - 4 * a, pitch=24 * d))

    def morsure(p, u, t):
        """Le cou se ramasse en S, la tete part, la gueule claque a 40 %, puis il arrache."""
        a = cle(u, (0, 0), (.22, 1), (.29, .94), (.38, 0), (1, 0))
        d = cle(u, (0, 0), (.25, -.03), (.40, 1), (.52, .92), (.80, .08), (1, 0))
        sc = S(TAU * t * 6) * bosse(u, .43, .48, .56, .68)
        p.d("Bassin", x=-15 * a + 30 * d, z=-3 - 9 * a - 7 * d).r("Bassin", p=-2 * a + 4 * d)
        p.r("Ventre", p=4 * a - 2 * d).r("Torse", p=3 * a - 3 * d, y=4 * sc)
        p.r("Cou1", p=5 - 30 * a + 24 * d, y=8 * sc).r("Cou2", p=3 - 6 * a + 6 * d, y=7 * sc)
        p.r("Tete", p=2 + 27 * a - 16 * d, y=12 * sc, r=17 * sc)
        p.r("Machoire", p=2 + 34 * bosse(u, .14, .31, .365, .405) + 7 * bosse(u, .60, .68, .74, .9))
        ailes(p, .1 + .75 * max(a, d), 0)
        for i in range(4):
            p.r("Queue%d" % (i + 1), p=(9 - 2 * i) * d - 7 * a, y=8 * on(u, -.1 * i, 2) * bosse(u, 0, .2, .8, 1))
        echarpes(p, u, 5, -14 * a + 24 * bosse(u, .30, .40, .46, .70), 3)
        appuis(p, d, a)
        k1, k2 = cle(u, (.25, 0), (.38, 1), (.72, 1), (.88, 0), (1, 0)), cle(u, (.28, 0), (.40, 1), (.68, 1), (.84, 0), (1, 0))
        AV.pose(p, G=dict(dx=-4 + 28 * k1, dz=11 * bosse(u, .25, .31, .33, .385) + 7 * bosse(u, .72, .79, .82, .88)), D=dict(dx=5 + 18 * k2, dz=9 * bosse(u, .28, .33, .35, .405) + 7 * bosse(u, .68, .75, .78, .845)))

    def griffes(p, u, t):
        """Un coup de patte de chaque cote : la droite touche a 40 %, la gauche a 66 %."""
        a = bosse(u, .0, .20, .26, .38)
        d1, d2 = bosse(u, .26, .40, .46, .60), bosse(u, .50, .66, .72, .92)
        tor = cle(u, (0, 0), (.20, -1), (.40, 1), (.52, .6), (.66, -1), (.80, -.5), (1, 0))      # le poitrail tourne avec le coup
        dr = cle(u, (0, 0), (.22, 1), (.72, .9), (.94, 0), (1, 0))
        p.d("Bassin", x=-10 * a + 14 * d1 + 18 * d2, z=-4 - 9 * dr).r("Bassin", p=-17 * dr, y=5 * tor)
        p.r("Ventre", p=-3 * dr, y=5 * tor).r("Torse", p=-3 * dr, y=8 * tor, r=9 * tor)
        p.r("Cou1", p=5 + 14 * dr, y=-6 * tor).r("Cou2", p=3 + 6 * dr, y=-5 * tor).r("Tete", p=2 + 3 * dr, y=-4 * tor, r=-7 * tor)
        p.r("Machoire", p=2 + 17 * bosse(u, .12, .24, .70, .88))
        ailes(p, .1 + .9 * dr, 6 * on(u, 0, 3) * dr)
        for i in range(4):
            p.r("Queue%d" % (i + 1), p=5 * dr, y=-(9 + 2 * i) * cle(u - .04 * i, (0, 0), (.20, -1), (.40, 1), (.66, -1), (1, 0)))
        echarpes(p, u, 8, 10 * dr, 3)
        AR.pose(p, G=dict(dx=9), D=dict(dx=-10, pitch=10 * dr))
        for c, k, t0, t1 in (("_D", -1, .20, .40), ("_G", 1, .47, .66)):
            lev = cle(u, (0, 0), (t0 - .06, 1), (t1 - .07, 1), (t1 + .05, .55), (min(.93, t1 + .24), 0), (1, 0))
            fr = cle(u, (0, 0), (t0, -.25), (t1, 1), (t1 + .08, .85), (min(.95, t1 + .26), .0), (1, 0))
            la = cle(u, (0, 0), (t0, 1), (t1 - .05, .7), (t1 + .05, -.9), (min(.95, t1 + .26), 0), (1, 0))
            AV.pied(p, c, (-4 if k > 0 else 5) + 62 * fr, 22 * la, 74 * lev, -36 * lev * (1 - max(0, fr)) + 34 * max(0, fr) * lev, pm=-58 * lev)

    def bond(p, u, t):
        """Il s'ecrase, jaillit, vole etire, retombe des pattes avant."""
        v = bosse(u, .10, .30, .68, .90)
        f = cle(u, (0, 0), (.12, .9), (.28, -.6), (.48, -1), (.72, -.1), (.88, .8), (1, 0))
        p.d("Bassin", z=cle(u, (0, -3), (.12, -22), (.28, 16), (.48, 44), (.70, 26), (.88, -16), (1, -3)), x=-8 * bosse(u, 0, .1, .14, .26) + 8 * v)
        p.r("Bassin", p=cle(u, (0, 0), (.12, 4), (.28, -24), (.48, -8), (.72, 15), (.88, 4), (1, 0)) - 5 * f)
        p.r("Ventre", p=6 * f).r("Torse", p=6 * f)
        p.r("Cou1", p=5 + 14 * v - 6 * f).r("Cou2", p=3 + 5 * v).r("Tete", p=2 - 12 * v + 4 * f).r("Machoire", p=2 + 18 * bosse(u, .2, .4, .8, .95))
        ailes(p, .1 + 1.0 * v, 9 * on(u, 0, 5) * v)
        for i in range(4):
            p.r("Queue%d" % (i + 1), p=(14 - 4 * i) * v - 6 * f)
        echarpes(p, u, 8, 46 * v, 3)
        x_, z_ = cle(u, (0, 0), (.12, 0), (.28, 30), (.48, 54), (.72, 48), (.86, 26), (1, 0)), cle(u, (0, 0), (.12, 0), (.28, 56), (.48, 74), (.70, 34), (.84, 0), (1, 0))
        for c, q in (("_G", 4), ("_D", -4)):
            AV.pied(p, c, x_ + q - (4 if c == "_G" else -5) * (1 - v), 0, max(0, z_ + q * v), cle(u, (0, 0), (.12, 0), (.24, 44), (.48, 20), (.74, -16), (.88, 0), (1, 0)))
        x_, z_ = cle(u, (0, 0), (.12, 0), (.28, -30), (.48, -58), (.66, -34), (.82, 10), (1, 0)), cle(u, (0, 0), (.14, 0), (.28, 10), (.48, 46), (.68, 46), (.86, 10), (.94, 0), (1, 0))
        for c, q in (("_G", 4), ("_D", -4)):
            AR.pied(p, c, x_ + q + (5 if c == "_G" else -7) * (1 - v), 0, max(0, z_ + q * v), cle(u, (0, 0), (.10, 0), (.24, 46), (.48, 72), (.70, 36), (.88, 0), (1, 0)))

    def appel(p, u, t):
        """Il se dresse sur l'arriere, ouvre ses moignons d'ailes, s'embrase et crache le feu bleu."""
        s_ = bosse(u, .0, .10, .14, .26)
        a = cle(u, (.08, 0), (.34, 1.05), (.44, 1), (.74, 1), (.92, 0), (1, 0))
        fl = bosse(u, .20, .36, .74, .90)
        vb = a * S(TAU * t * 10) * bosse(u, .34, .40, .68, .76)
        ch = bosse(u, .90, .93, .95, 1.0)
        p.d("Bassin", x=-14 * a, z=-3 - 9 * s_ - 13 * a - 4 * ch).r("Bassin", p=4 * s_ - 43 * a)
        p.r("Ventre", p=-5 * a).r("Torse", p=-7 * a + .5 * vb)
        p.r("Cou1", p=5 + 10 * a + .5 * vb, y=6 * on(u, 0, 2) * a).r("Cou2", p=3 + 13 * a).r("Tete", p=2 + 12 * a - 10 * s_ + .8 * vb, y=5 * on(u, .1, 2) * a)
        p.r("Machoire", p=2 + 32 * bosse(u, .22, .36, .70, .84) + 1.2 * vb)
        ailes(p, .1 + 1.15 * a, 7 * on(u, 0, 7) * a)
        for i in range(4):
            p.r("Queue%d" % (i + 1), p=(19, 13, 8, -4)[i] * a, y=6 * on(u, -.1 * i, 2) * a)
        feu(p, u, fl, bosse(u, .30, .42, .66, .78))
        echarpes(p, u, 9, 12 * a, 4)
        AR.pose(p, G=dict(dx=9 * a + 5 * (1 - a)), D=dict(dx=-7))
        for c, k in (("_G", 1), ("_D", -1)):
            AV.pied(p, c, (-4 if k > 0 else 5) * (1 - a) + (8 + 5 * k + 5 * on(u, .25 * k, 3)) * a, 5 * a, (84 + 7 * k + 5 * on(u, .3 * k, 4)) * a, 34 * a, pm=-36 * a)

    def mort(p, u, t):
        """La braise s'eteint : il se cabre, les pattes avant cedent, il roule sur le flanc, la queue retombe en dernier."""
        s_ = bosse(u, .0, .09, .13, .26)
        g_ = bosse(u, .12, .27, .33, .48)
        a = cle(u, (.25, 0), (.42, .35), (.62, 1), (1, 1))
        n = cle(u, (.34, 0), (.68, 1), (.73, .92), (.80, 1), (1, 1))
        reb = bosse(u, .60, .66, .68, .76)
        fr = bosse(u, .82, .85, .87, .94) * S(TAU * t * 8)
        so = bosse(u, .76, .82, .86, .96)
        p.d("Bassin", x=-6 * s_ + 4 * a, y=-15 * a, z=-3 - 14 * g_ - 92 * a + 3 * reb).r("Bassin", p=-9 * s_ + 7 * g_, r=82 * a - 4 * reb)
        p.r("Ventre", p=5 * g_ - 3 * a).r("Torse", p=-5 * s_ + 9 * g_ - 5 * a - 1.0 * so, y=-3 * a)
        p.r("Cou1", p=5 - 16 * s_ + 14 * g_ + 6 * a, y=-9 * n).r("Cou2", p=3 - 10 * s_ + 8 * g_, y=-11 * n + 3 * reb)
        p.r("Tete", p=2 + 8 * a - 10 * g_, y=3 * n, r=-9 * s_ + 6 * a).r("Machoire", p=3 + 26 * bosse(u, .02, .09, .22, .36) + 12 * n)
        ailes(p, .1 + .7 * s_ - .1 * a, 0)
        for i in range(4):
            p.r("Queue%d" % (i + 1), p=(10 - 3 * i) * bosse(u, .1, .3, .5, .75), y=(-6 + 4 * i) * a + 1.5 * fr)
        for c, k in (("_G", 1), ("_D", -1)):
            p.mele("Echarpe" + c, .7, 5 * s_, 0, (52 if k > 0 else 84) * a)
        k = 1 - a
        if k > 0:
            AR.pose(p, G=dict(dx=5), D=dict(dx=-7))
            AV.pose(p, G=dict(dx=-4, pitch=26 * g_), D=dict(dx=5, pitch=36 * g_))
        fin = {"Cuisse_G": (-10, -14), "Jambe_G": (20, 0), "Metat_G": (-14, 0), "Pied_G": (30, 0), "Cuisse_D": (12, 7), "Jambe_D": (6, 0), "Metat_D": (-4, 0), "Pied_D": (26, 0),
               "Bras_G": (-22, -14), "Avbras_G": (12, 0), "Carpe_G": (28, 0), "Patte_G": (26, 0), "Bras_D": (8, 6), "Avbras_D": (22, 0), "Carpe_D": (20, 0), "Patte_D": (24, 0)}
        m = doux(a, .12, .95)
        for q, (x, r) in fin.items():
            i = O.i(q)
            p.L[i] = interp(quat(p.L[i]), quat(eul(x + (4 * fr if q in ("Cuisse_G", "Bras_G") else 0), 0, r)), float(m))
            p._m = None
        if a > 0:                                               # rien ne passe sous le sable : les pattes du dessous se plient, l'aile se rabat contre le flanc
            R = p.monde()[O.i("Torse")][0]
            vers_(p, "Aile_D", R @ np.array((-.80, .10, .60)), doux(a, .05, .6))
            vers_(p, "Aile_G", R @ np.array((-.85, .35, .40)), .6 * a)
            for c in ("_D", "_G"):
                main_sol(p, c, lambda c: [("Pied", None), ("Metat", None), ("Jambe", None)], 7, "Cuisse", "Jambe", "Metat")
                main_sol(p, c, lambda c: [("Patte", None), ("Carpe", None), ("Avbras", None)], 7, "Bras", "Avbras", "Carpe")
            au_sol(p, ("Metat_D", "Pied_D", "Carpe_D", "Patte_D", "Metat_G", "Pied_G", "Carpe_G", "Patte_G"), 7)
            souleve(p, "Bassin", [("Cuisse_D", None), ("Bras_D", None), ("Jambe_D", None)], 8)
        au_sol(p, ("Queue1", "Queue2", "Queue3", "Queue4", "Echarpe_G", "Echarpe_D"), 6)
    v1, v2 = 96 / .62 / 1.2, 98 / .333 / .7
    clips = [Clip("Repos", 5.0, repos), Clip("Marche", 1.2, marche, vitesse=v1), Clip("Course", .7, course, vitesse=v2), Clip("Attaque", .9, morsure, False), Clip("Attaque2", 1.1, griffes, False), Clip("Bond", .8, bond, False),
             Clip("Appel", 1.6, appel, False), Clip("Mort", 1.8, mort, False)]
    raideur(M_, O, W, clips, {"Pied_G": (-50, 34, 0), "Patte_G": (88, 38, 0)}, e)
    detache(M_, O, W, clips, 300, spec)
    for c, os_, q in (("Attaque", "Machoire", TE((58, 0, -20))), ("Attaque2", "Patte_D", (100, -38, 4)), ("Attaque2", "Patte_G", (100, 38, 4))):
        k = next(x for x in clips if x.nom == c)
        X = np.array([pose_a(O, k, i / k.n).point(os_, q) for i in range(k.n + 1)])
        log("portee", c, os_, "x max %.0f a u=%.2f, z %.0f" % (X[:, 0].max(), X[:, 0].argmax() / k.n, X[X[:, 0].argmax(), 2]))
    return "C_Dragon", M_, O, W, clips


VUES["dragon"] = dict(vues=((-90, 6), (-38, 34)), n=8, px=(330, 300), cadre=((5, 0, 125), 520))

# ================================================================== Outils des quatre petits roles
def fond(p, H, k, sauf=()):
    """Glisse d'une pose vers une autre (H : Pose deja reglee) : rotations et decalages locaux, k de 0 a 1."""
    if k <= 0:
        return p
    for i, n in enumerate(p.O.nom):
        if not n.startswith(tuple(sauf)) if sauf else True:
            p.L[i] = interp(quat(p.L[i]), quat(H.L[i]), min(1.0, k))
            p.D[i] = p.D[i] * (1 - k) + H.D[i] * k
    p._m = None
    return p


def au_monde(p, nom, T, R, k=1.0):
    """Porte un os a une place et une orientation du modele (k : melange avec la pose courante)."""
    if k <= 0:
        return p
    i = p.O.i(nom)
    R0, T0 = p.monde()[i]
    T, R = T0 * (1 - k) + np.asarray(T, float) * k, interp(quat(R0), quat(R), k) if k < 1 else R
    a = p.O.par[i]
    Rp, Tp = p.monde()[a]
    p.L[i], p.D[i] = Rp.T @ R, Rp.T @ (T - Tp) - (p.O.tete[i] - p.O.tete[a])
    p._m = None
    return p


def souleve(p, racine, pts, sol=2.0):
    """Remonte tout le corps si un des points (os, point au repos) passe sous le sol."""
    z = min(p.point(n, q)[2] for n, q in pts)
    if z < sol:
        i = p.O.i(racine)
        p.D[i] += p.monde()[p.O.par[i]][0].T @ np.array((0, 0, sol - z))
        p._m = None
    return p


def montre(p, nom, a0, d, k=1.0):
    """Tourne un os pour que sa direction de repos a0 regarde vers d, sans torsion."""
    i = p.O.i(nom)
    R = p.monde()[i][0]
    v = unit(R @ np.asarray(a0, float))
    p._oriente(i, tourne(v, unit(v * (1 - k) + unit(np.asarray(d, float)) * k)) @ R)
    return p


# ================================================================== 4. Figurant
@bete
def figurant():
    M_ = Modele("C_Figurant")
    e, t_ = etiquettes(M_), M_.C[:, 3]
    P = M_.P
    V = lambda *q: np.array(q, float) * FIG
    EP, CO, PO, HA, GE, CH = V(-1, 18.5, 130), V(-4, 26, 106), V(8, 31, 84), V(0, 8.5, 84), V(3, 10, 46), V(-2, 10.5, 12)
    BO, TA = V(9, 11.5, .6), V(-7, 9.5, .6)
    DA = unit(np.array((.93, 0, .36)))
    O = Os()
    O("Racine", None, (0, 0, 0), (0, 0, 10), 1, "-")
    O("Bassin", "Racine", V(0, 0, 84), V(0, 0, 93), 13)
    O("Ventre", "Bassin", V(0, 0, 95), V(0, 0, 106), 12)
    O("Torse", "Ventre", V(0, 0, 108), V(-1, 0, 130), 15)
    O("Devant", "Torse", V(4, 0, 116), V(8, 0, 116), 3, "-")
    O("Masque", "Torse", V(-1, 0, 138), V(4, 0, 164), 8, "-")
    O("Rubans", "Masque", V(-2, 0, 152), V(-17, 0, 135), 3, "-")
    O.pair("Bras", "Torse", EP, CO, 8, "@|")
    O.pair("Avbras", "Bras", CO, PO, 7, "@")
    O.pair("Main", "Avbras", PO, V(12, 32, 72), 4, "-")
    O.pair("Cuisse", "Bassin", HA, GE, 10, "%|")
    O.pair("Jambe", "Cuisse", GE, CH, 7, "%")
    O.pair("Pied", "Jambe", CH, BO, 4, "-")
    O.pair("Basque", "Bassin", V(-10, 5, 93), V(-15, 8, 65), 4, "-")
    O.pair("Pan", "Basque", V(-15, 8, 65), V(-20, 10, 38), 4, "-")
    grp(O, {"@": "BR", "%": "JA"})
    inv, comp = M_.soude()
    nb = np.bincount(comp)
    mat_h = np.isin(e, ("", "BRG", "BRD")) & (nb[comp] > 500)      # le volume du haut, puis celui du bas
    mat_b = np.isin(e, ("", "JAG", "JAD")) & (nb[comp] > 400) & (P[:, 2] < V(0, 0, 99)[2])
    chair = mat_h | mat_b
    g = np.where(np.isin(e, ("BRG", "BRD", "JAG", "JAD")), e, "")
    g = np.where(np.isin(g, ("BRG", "BRD")) & (np.abs(P[:, 1]) < V(20, 0, 0)[0]) & (P[:, 2] > V(0, 0, 112)[2]), "", g)
    g = np.where(np.isin(g, ("JAG", "JAD")) & (P[:, 2] > V(0, 0, 72)[2]), "", g)
    W = poids(M_, O, g, net=2.4, lisse=7, petit=300)
    bride(M_, O, W, ("Bras_G", "Bras_D"), lambda P: np.where(e == "", np.clip((np.abs(P[:, 1]) / FIG - 9) / 8, 0, 1) * np.clip((P[:, 2] / FIG - 108) / 8, 0, 1), 1))
    bride(M_, O, W, ("Cuisse_G", "Cuisse_D"), lambda P: np.where(e == "", np.clip((92 - P[:, 2] / FIG) / 14, 0, 1) * np.clip((np.abs(P[:, 1]) / FIG - .5) / 5, 0, 1), 1))
    spec = np.isin(e, ("TETE", "BARBE", "AVG", "AVD", "PIG", "PID", "P1", "P2"))
    recolle(M_, W, 400, spec, chair)
    for a, b in {"TETE": "Masque", "AVG": "Main_G", "AVD": "Main_D", "PIG": "Pied_G", "PID": "Pied_D"}.items():
        colle_a(O, W, np.where(e == a)[0], b)
    cz = np.bincount(comp, P[:, 2]) / nb
    cy = np.bincount(comp, np.abs(P[:, 1])) / nb
    colle_a(O, W, np.where((e == "") & ~chair & (cz[comp] > V(0, 0, 131)[2]) & (cy[comp] < 14))[0], "Torse")      # col, fumee
    tiges(W, O, np.where(e == "BARBE")[0], t_, "Masque", ["Rubans"], (0, .8))
    for a, c in (("P1", "_G"), ("P2", "_D")):
        tiges(W, O, np.where(e == a)[0], t_, "Bassin", ["Basque" + c, "Pan" + c], (0, .42, .92))
    k = doux(P[:, 0] / FIG, -2, 5) * doux(P[:, 2] / FIG, 98, 106) * np.isin(e, ("",)) * (P[:, 2] / FIG < 131)      # le devant de l'habit : il se plaque quand le costume se vide
    W[:, O.i("Devant")] += W[:, O.i("Torse")] * k
    W[:, O.i("Torse")] *= 1 - k
    W = quatre(W)

    def pied(p, c, dx=0, dy=0, dz=0, pitch=0):
        k = 1 if c == "_G" else -1
        m = np.array((1, k, 1))
        b0 = (BO if pitch >= 0 else TA) * m
        q = b0 + (dx, dy * k, dz) + ry(math.radians(pitch)) @ (CH * m - b0)
        p.ik2("Cuisse" + c, "Jambe" + c, q, pole(p, "Cuisse" + c, q, 1, .16 * k))
        p.plat("Pied" + c, p=pitch)

    def main_(p, c, q, vers=(-.75, .75, -.35), corps=True):
        """Poignet mene a un point ; corps : le but suit le buste."""
        k = 1 if c == "_G" else -1
        m = np.array((1, k, 1))
        q = np.asarray(q, float) * m
        vers = np.asarray(vers, float) * m
        if corps:
            R, T = p.monde()[O.i("Torse")]
            q, vers = T + R @ (q - O.tete[O.i("Torse")]), R @ vers
        p.ik2("Bras" + c, "Avbras" + c, portee(p, "Bras" + c, q, np.linalg.norm(CO - EP) + np.linalg.norm(PO - CO), .97), vers)

    def lame(p, d, k=1.0):
        montre(p, "Main_D", DA, d, k)

    def pans(p, u, amp, vent=0, cyc=2):
        for c, k, d in (("_G", 1, 0), ("_D", -1, .3)):
            p.r("Basque" + c, p=vent * .6 + amp * on(u, d, cyc), y=k * .3 * amp * on(u, d + .2, cyc)).r("Pan" + c, p=vent * .5 + 1.4 * amp * on(u, d - .14, cyc))
        p.r("Rubans", p=.8 * vent + 2 * amp * on(u, .1, cyc), y=2 * amp * on(u, .3, cyc))

    def masque(p, u, a=1.0, cyc=1):
        """Le masque flotte dans le col : il ne suit jamais tout a fait le corps."""
        p.d("Masque", x=.8 * a * on(u, .1, cyc), y=1.1 * a * on(u, .35, cyc), z=1.0 + 1.0 * a * on(u, .0, 2 * cyc))

    GD, GG = V(19, 27, 98), V(5, 34, 85)                       # gardes : la dague devant, l'autre main ouverte

    def garde(p, u, b=0.0):
        main_(p, "_D", GD + (.6 * b, 0, 1.0 * b))
        lame(p, (.90, .22, .42))
        main_(p, "_G", GG + (0, 1.0 * b, -.8 * b))
        p.r("Main_G", p=-14 + 5 * b, r=-8)

    def repos(p, u, t):
        b = on(u, 0, 2)
        g1, g2 = bosse(u, .18, .27, .40, .50), bosse(u, .62, .70, .80, .90)
        p.d("Bassin", z=-2.4 + .7 * b, y=1.3 * on(u)).r("Bassin", y=5 * on(u, .1), r=-1.6 * on(u), p=1)
        p.r("Ventre", p=.8 * b, r=1.0 * on(u)).r("Torse", p=1.5 - 1.8 * b, y=-4 * on(u, .06), r=1.4 * on(u, .05)).d("Devant", x=1.1 * b)
        masque(p, u)
        p.r("Masque", y=26 * g1 - 20 * g2, r=-15 * g1 + 19 * g2, p=3 + 1.5 * on(u, .2, 2) + 6 * g2)      # il penche la tete, comme on ecoute la salle
        garde(p, u, b)
        q = GG + (V(16, -4, 26) * g2)                           # un geste de scene de la main vide
        main_(p, "_G", q + (0, 1.0 * b, 0), (-.5, .8, -.6))
        p.r("Main_G", p=-14 - 40 * g2 + 9 * on(u, 0, 6) * g2, r=-8, y=16 * g2)
        pans(p, u, 1.6)
        pied(p, "_G", 7, 1)
        pied(p, "_D", -7, 2)

    def pas(L_, du, h, cour):
        def f(p, u, t):
            c_, w = C(TAU * u), on(u, .02)
            c2 = C(2 * TAU * (u - (.30 if not cour else .56)))
            if cour:
                p.d("Bassin", z=-7.5 + 3.0 * c2, y=.8 * w).r("Bassin", p=13, y=-11 * c_, r=2 * w)
                p.r("Ventre", p=6, y=8 * c_).r("Torse", p=6 + 1.5 * on(u, .1, 2), y=15 * c_, r=-3 * w)
                p.r("Masque", p=-17 + 2 * on(u, .2, 2), y=-11 * c_)
                main_(p, "_D", V(16, 25, 103) + V(9, -2, 8) * -c_)
                lame(p, (.85, .20 + .1 * c_, -.35 + .25 * c_))
                main_(p, "_G", V(3, 27, 101) + V(20, -8, 9) * c_)
                p.r("Main_G", p=-25)
                pans(p, u, 6, 46)
            else:                                               # demarche de scene : pointe tendue, buste haut
                p.d("Bassin", z=-4.2 + 1.3 * c2, y=1.7 * w).r("Bassin", y=-8 * c_, r=3.2 * w, p=1)
                p.r("Ventre", y=6 * c_, r=-1.5 * w).r("Torse", y=10 * C(TAU * (u - .05)), r=-3 * w, p=-1 + 1.2 * on(u, .1, 2))
                p.r("Masque", y=-8 * C(TAU * (u - .1)), r=5 * on(u, .1), p=2 + 1.5 * on(u, .25, 2))
                main_(p, "_D", GD + V(-5, 0, 3) * c_ - V(3, 0, 6))
                lame(p, (.92, .15, .05 + .15 * on(u, .1)))
                main_(p, "_G", GG + V(15, 0, 5) * c_ - V(1, 0, 3))
                p.r("Main_G", p=-14 - 14 * c_, r=-8)
                pans(p, u, 5, 9)
            masque(p, u, .6)
            for c, d in (("_G", 0), ("_D", .5)):
                x, z, r = foulee(u - d, du, L_, h, talon=52 if cour else 40, avant=-14 if cour else -20)
                pied(p, c, x + (2 if cour else 0), -2.5, z, r)
        return f

    def fente(p, u, t):
        """Estocade de theatre : il s'ouvre, se fend loin devant, la dague arrive a 40 %."""
        a = cle(u, (0, 0), (.22, 1), (.28, .95), (.39, 0), (1, 0))
        d = cle(u, (0, 0), (.26, 0), (.40, 1), (.54, .96), (.82, .05), (1, 0))
        p.d("Bassin", x=-9 * a + 31 * d, z=-2.4 - 5 * a - 17 * d).r("Bassin", y=-28 * a + 24 * d, p=-3 * a + 5 * d)
        p.r("Ventre", y=-10 * a + 8 * d, p=-3 * a + 5 * d).r("Torse", y=-14 * a + 18 * d, p=-4 * a + 7 * d, r=4 * d)
        p.r("Masque", y=40 * a - 38 * d, p=2 - 9 * d, r=-10 * a + 8 * d).d("Masque", x=-2 * a + 4 * d, z=1)
        garde(p, u)
        k = max(a, d)
        R, T = p.monde()[O.i("Torse")]
        q0 = T + R @ (GD * (1, -1, 1) - O.tete[O.i("Torse")])
        q = q0 * (1 - k) + (V(-13, -30, 118) * a + V(76, -8, 108) * d) / max(1e-6, a + d) * k
        main_(p, "_D", q * (1, -1, 1), (-.6, .7, -.5), False)
        lame(p, np.array((.90, .22, .42)) * (1 - k) + np.array((1.0, .04, .02)) * k)
        q = GG * (1 - k) + (V(24, 22, 116) * a + V(-26, 34, 116) * d) / max(1e-6, a + d) * k
        main_(p, "_G", q, (-.4, .8, -.3))
        p.r("Main_G", p=-14 - 30 * a, r=-8 - 40 * d)
        pans(p, u, 4 * k, -14 * a + 26 * bosse(u, .28, .40, .50, .72))
        e_ = cle(u, (.24, 0), (.385, 1), (.60, 1), (.80, 0), (1, 0))      # le pied droit part, le gauche pousse
        pied(p, "_D", -7 + 55 * e_, 2 - 2 * e_, 11 * bosse(u, .24, .31, .33, .39) + 7 * bosse(u, .60, .69, .72, .81), -16 * bosse(u, .27, .33, .36, .40))
        pied(p, "_G", 7 - 13 * cle(u, (0, 0), (.12, 0), (.22, 1), (.80, 1), (.94, 0), (1, 0)), 3, 4 * bosse(u, .10, .15, .17, .22) + 4 * bosse(u, .82, .87, .89, .94), 44 * d)

    def moulinet(p, u, t):
        """Taille en echarpe : de haut a gauche vers le bas a droite, tout le costume tourne avec elle."""
        a = cle(u, (0, 0), (.24, 1), (.30, .95), (.40, 0), (1, 0))
        d = cle(u, (0, 0), (.29, 0), (.40, .62), (.52, 1), (.62, .96), (.90, .0), (1, 0))
        p.d("Bassin", x=-4 * a + 15 * d, z=-3 - 4 * a - 9 * d).r("Bassin", y=30 * a - 26 * d, p=4 * d)
        p.r("Ventre", y=12 * a - 12 * d, p=6 * d).r("Torse", y=20 * a - 24 * d, p=-5 * a + 13 * d, r=-6 * a + 8 * d)
        p.r("Masque", y=-46 * a + 44 * d, p=3 - 12 * d, r=12 * a - 14 * d).d("Masque", z=1.5)
        garde(p, u)
        w = cle(u, (0, 0), (.24, 1), (.30, 1.03), (.40, 1.72), (.52, 2.35), (.62, 2.4), (.92, 3), (1, 3))
        cles = [GD * (1, -1, 1), V(12, 24, 146), V(44, -14, 104), V(10, -48, 82), GD * (1, -1, 1)]
        dirs = [np.array(q, float) for q in ((.90, .22, .42), (-.35, .55, .85), (.95, .10, -.10), (-.05, -.90, -.45), (.90, .22, .42))]
        x = [0, 1, 1.72, 2.4, 3]
        lis = lambda L: np.array([np.interp(w, x, [q[i] for q in L]) for i in range(3)])
        q = lis(cles) + (O.tete[O.i("Torse")] * 0 + np.array((p.point("Torse")[0] - O.bout[O.i("Torse")][0], 0, p.point("Torse")[2] - O.bout[O.i("Torse")][2])))
        main_(p, "_D", q * (1, -1, 1), (-.3, .8, -.55), False)
        lame(p, lis(dirs))
        main_(p, "_G", GG * (1 - max(a, d)) + V(16, 24, 100) * a + V(-20, 40, 118) * d, (-.5, .8, -.3))
        p.r("Main_G", p=-14 - 20 * a, r=-8 - 34 * d)
        pans(p, u, 4, 6 * a + 34 * bosse(u, .32, .46, .56, .84))
        e_ = cle(u, (.26, 0), (.40, 1), (.66, 1), (.86, 0), (1, 0))
        pied(p, "_D", -7 + 30 * e_, 3, 8 * bosse(u, .26, .32, .34, .40) + 6 * bosse(u, .66, .75, .78, .87))
        pied(p, "_G", 7 - 8 * e_, 3, 0, 24 * d + 8 * a)

    TAS = Pose(O)                                               # le costume vide, a plat sur le dos ; le masque pose sur la poitrine
    au_monde(TAS, "Bassin", (10, 0, 8.5), eul(-80, 0, 4))
    TAS.r("Ventre", p=-6, r=4).r("Torse", p=8, y=6).d("Devant", x=-10.5)
    for c, k in (("_G", 1), ("_D", -1)):
        TAS.mele("Cuisse" + c, 1, -87, k * (15 if k > 0 else 30), 0)
        TAS.mele("Jambe" + c, 1, -90, k * (24 if k > 0 else -16), 0)
        TAS.mele("Pied" + c, 1, -78, k * 30, k * 34)
        vers_(TAS, "Basque" + c, (.95, .34 * k, -.12), 1)
        vers_(TAS, "Pan" + c, (.95, .10 * k, -.02), 1)
    TAS.ik2("Bras_G", "Avbras_G", V(-18, 58, 5), (.55, .8, .1))
    TAS.ik2("Bras_D", "Avbras_D", V(-62, -50, 5), (.7, -.7, .1))
    TAS.mele("Main_G", 1, -80, 70, 0)
    montre(TAS, "Main_D", DA, (-.30, -.95, .02))
    au_monde(TAS, "Masque", (-15, 5, 15.5), eul(-56, 26, 10))
    souleve(TAS, "Bassin", [("Bassin", V(-10, 0, 80)), ("Torse", V(-13.5, 0, 146)), ("Torse", V(-10, 0, 115))], 1.5)
    BAS = [("Pied" + c, q * (1, 1 if c == "_G" else -1, 1)) for c in ("_G", "_D") for q in (BO, TA)] + [("Cuisse" + c, None) for c in ("_G", "_D")] + [("Main_D", None), ("Main_G", None)]

    def vide(p, k, km):
        """k : combien le costume est vide ; km : le masque, qui part avant ou retombe apres."""
        R, T = (q.copy() for q in p.monde()[O.i("Masque")])
        fond(p, TAS, k)
        souleve(p, "Bassin", BAS, 1.2)
        Rt, Tt = TAS.monde()[O.i("Masque")]
        au_monde(p, "Masque", T * (1 - km) + Tt * km, interp(quat(R), quat(Rt), min(1, max(0, km))))
        au_sol(p, ("Basque_G", "Basque_D", "Pan_G", "Pan_D", "Rubans"), 1.2)

    def appel(p, u, t):
        """Le masque se leve le premier, le costume se gonfle sous lui, un salut de la dague."""
        k = cle(u, (0, 1), (.10, 1), (.52, 0), (1, 0))
        km = cle(u, (0, 1), (.04, 1), (.36, -.06), (.52, 0), (1, 0))
        g_ = bosse(u, .50, .66, .76, .96)
        p.d("Bassin", z=-2.4 + 3.5 * bosse(u, .40, .52, .54, .70)).r("Torse", p=-9 * bosse(u, .40, .55, .62, .86), y=-10 * g_).d("Devant", x=4 * bosse(u, .42, .54, .58, .74))
        p.r("Masque", p=9 * g_, y=14 * g_, r=-9 * g_)
        garde(p, u)
        main_(p, "_D", GD * (1 - g_) + V(17, 12, 138) * g_, (-.3, .9, -.4))
        lame(p, np.array((.90, .22, .42)) * (1 - g_) + np.array((.12, .10, 1.0)) * g_)
        main_(p, "_G", GG * (1 - g_) + V(-8, 44, 104) * g_)
        p.r("Main_G", p=-14, r=-8 - 40 * g_)
        pans(p, u, 5 * (1 - k), 18 * bosse(u, .30, .48, .52, .80))
        pied(p, "_G", 7, 1)
        pied(p, "_D", -7, 2)
        if k > 0 or km:
            vide(p, k, km)

    def mort(p, u, t):
        """L'esprit lache le costume : il se cabre, se vide et s'affaisse ; le masque flotte un instant, puis tombe dessus."""
        s_ = bosse(u, .0, .10, .14, .30)
        k = cle(u, (.13, 0), (.50, 1), (.56, .96), (.62, 1), (1, 1))
        km = cle(u, (.36, 0), (.70, 1), (1, 1))
        reb = bosse(u, .70, .76, .78, .85)
        p.d("Bassin", x=-5 * s_, z=-2.4 + 2 * s_).r("Bassin", p=-6 * s_).r("Ventre", p=-8 * s_).r("Torse", p=-14 * s_, y=8 * s_)
        p.r("Masque", p=-14 * s_ + 6 * bosse(u, .2, .32, .4, .6), y=-10 * bosse(u, .2, .34, .42, .6)).d("Masque", z=1 + 5 * bosse(u, .12, .26, .38, .6))
        garde(p, u)
        main_(p, "_D", GD + V(10, 12, 20) * s_, (-.4, .8, -.4))
        main_(p, "_G", GG + V(10, 14, 24) * s_, (-.4, .8, -.4))
        pans(p, u, 3 * (1 - k), 12 * s_ - 20 * bosse(u, .2, .35, .4, .55))
        pied(p, "_G", 7, 1)
        pied(p, "_D", -7, 2)
        vide(p, k, km)
        if reb:
            R, T = (q.copy() for q in p.monde()[O.i("Masque")])
            au_monde(p, "Masque", T + (0, 0, 5 * reb), R @ eul(-6 * reb, 0, 8 * reb))
    clips = [Clip("Repos", 4.8, repos), Clip("Marche", 29 / 30, pas(74, .60, 9, False), vitesse=74 / .60 / (29 / 30)), Clip("Course", 17 / 30, pas(72, .32, 17, True), vitesse=72 / .32 / (17 / 30)),
             Clip("Attaque", .8, fente, False), Clip("Attaque2", .9, moulinet, False), Clip("Appel", .9, appel, False), Clip("Mort", 1.4, mort, False)]
    raideur(M_, O, W, clips, {"Pied_G": tuple(BO)}, e)
    detache(M_, O, W, clips, 400, spec)
    for c in clips[3:5]:
        X = np.array([p.point("Main_D", (V(13.5, -32, 75) + DA * 41 * FIG)) for p in (pose_a(O, c, i / c.n) for i in range(c.n + 1))])
        log("portee", c.nom, "dague x max %.0f a u=%.2f, z %.0f" % (X[:, 0].max(), X[:, 0].argmax() / c.n, X[X[:, 0].argmax(), 2]))
    return "C_Figurant", M_, O, W, clips


VUES["figurant"] = dict(vues=((-90, 4), (-38, 30)), n=8, px=(280, 270), cadre=((12, 0, 86), 215))


# ================================================================== 5. Pantin
@bete
def pantin():
    M_ = Modele("C_Pantin")
    e, t_ = etiquettes(M_), M_.C[:, 3]
    P = M_.P
    EP, CO, PO = (-1, 14.5, 111), (-6, 26, 92), (11, 30, 101)
    HA, GE, CH = (0, 7.2, 71), (5.5, 8.6, 41), (-1, 8.8, 9.5)
    O = Os()
    O("Racine", None, (0, 0, 0), (0, 0, 10), 1, "-")
    O("Croix", "Racine", (8, 0, 185), (8, 0, 192), 3, "-")
    O("Torse", "Racine", (0, 0, 112), (0, 0, 90), 9, "-")
    O("Bassin", "Torse", (0, 0, 85), (0, 0, 72), 9, "-")
    O("Tete", "Torse", (0, 0, 120.5), (1, 0, 150), 8, "-")
    O("Machoire", "Tete", (0, 0, 126), (8, 0, 122), 3, "-")
    O("Tresse", "Tete", (-9, 0, 129), (-14, 0, 106), 3, "-")
    O.pair("Bras", "Torse", EP, CO, 4, "-")
    O.pair("Avbras", "Bras", CO, PO, 4, "-")
    O.pair("Main", "Avbras", PO, (18, 30, 86), 4, "-")
    O.pair("Cuisse", "Bassin", HA, GE, 6, "-")
    O.pair("Jambe", "Cuisse", GE, CH, 4, "-")
    O.pair("Pied", "Jambe", CH, (11, 9.5, 3), 4, "-")
    O.pair("Basque", "Bassin", (-9, 5, 82), (-14, 9, 48), 4, "-")
    for i, (n, b, h) in enumerate(PAN_FILS):
        b, h = np.array(b, float), np.array(h, float)
        O("FilH%d" % i, "Croix", h, h + (b - h) * .6, 1, "-")
        O("FilB%d" % i, n, b, b + (h - b) * .6, 1, "-")
    inv, comp = M_.soude()
    W = np.zeros((len(P), len(O.nom)))
    W[:, O.i("Torse")] = 1
    for a, b in {"CAGE": "Bassin", "TETE": "Tete", "MACH": "Machoire", "FIX": "Croix", "BRG": "Bras_G", "BRD": "Bras_D", "AVG": "Avbras_G", "AVD": "Avbras_D", "ALG": "Main_G", "ALD": "Main_D", "JAG": "Cuisse_G", "JAD": "Cuisse_D",
                 "PIG": "Jambe_G", "PID": "Jambe_D", "ARG": "Pied_G", "ARD": "Pied_D"}.items():
        colle_a(O, W, np.where(e == a)[0], b)
    tiges(W, O, np.where(e == "BARBE")[0], t_, "Tete", ["Tresse"], (0, .35))
    for a, c in (("P1", "_G"), ("P2", "_D")):
        tiges(W, O, np.where(e == a)[0], t_, "Bassin", ["Basque" + c], (0, .5))
    nb = np.bincount(comp)
    Q = np.stack([np.bincount(comp, P[:, k]) for k in range(3)], 1) / nb[:, None]
    for lab, k0, k1, n in (("P5", 1.0, .4, "FilH%d"), ("P6", 0.0, .6, "FilB%d")):
        for c in np.unique(comp[e == lab]):
            m = [np.array(b, float) + (np.array(h, float) - b) * (.70 if lab == "P5" else .30) for _, b, h in PAN_FILS]
            i = int(np.argmin([np.linalg.norm(Q[c] - q) for q in m]))
            colle_a(O, W, np.where((comp == c) & (e == lab))[0], n % i)
    W = quatre(W)
    LF = [(np.array(b, float), np.array(h, float)) for _, b, h in PAN_FILS]

    def fils_(p, coupe=None):
        """Chaque fil est fait de deux moities qui se regardent. coupe(i) : 0 tendu, 1 coupe : les moities pendent."""
        for i, (n, b, h) in enumerate(PAN_FILS):
            A, B = p.point("Croix", h), p.point(n, b)
            c = coupe(i) if coupe else 0.0
            d = unit(B - A)
            lat = np.array((S(i * 2.4), C(i * 2.4), 0)) * 1.6 * c * (1 - c)
            dh = unit(d * (1 - c) + np.array((.10 * S(i * 1.7), .10 * C(i * 2.1), -1)) * c)
            db = unit(-d * (1 - c) + np.array((S(i * 2.4), C(i * 2.4), -1.6)) * c + lat)
            p._oriente(O.i("FilH%d" % i), tourne(unit(LF[i][0] - LF[i][1]), dh))
            p._oriente(O.i("FilB%d" % i), tourne(unit(LF[i][1] - LF[i][0]), db))

    def pendu(p, u, tx=(0, 0, 0), tr=(0, 0, 0), mg=(0, 0, 0), md=(0, 0, 0), gg=(0, 0, 0), gd=(0, 0, 0), tete=(0, 0, 0), jamb=(0, 0), swing=(0, 0)):
        """La croix commande : les poignets et les genoux suivent leurs fils, le reste pend. tx, tr : buste ; mg, md, gg, gd : ce que les fils tirent en plus."""
        dc = p.point("Croix", (8, 0, 112)) - (8, 0, 112)       # ce que la croix entraine au niveau du buste
        p.d("Torse", *(np.array(tx, float) + dc * (.55, .55, 1))).r("Torse", *tr)
        p.mele("Bassin", .75, swing[0], 0, swing[1])
        p.r("Tete", *tete)
        p.mele("Tresse", .8, .6 * swing[0], 0, .6 * swing[1])
        for c, k, m_, g_, i, j_, dj in (("_G", 1, mg, gg, 3, 5, jamb[0]), ("_D", -1, md, gd, 4, 6, jamb[1])):
            q = p.point("Croix", LF[i][1]) + (LF[i][0] - LF[i][1]) + np.array(m_, float) * (1, k, 1)
            p.ik2("Bras" + c, "Avbras" + c, q, (-.70, .75 * k, -.55), bout=LF[i][0])
            p.mele("Main" + c, .82, .5 * swing[0], 0, .5 * swing[1])      # mains molles : elles gardent l'aplomb
            q = p.point("Croix", LF[j_][1]) + (LF[j_][0] - LF[j_][1]) + np.array(g_, float) * (1, k, 1)
            T = p.monde()[O.i("Cuisse" + c)][1]
            montre(p, "Cuisse" + c, LF[j_][0] - O.tete[O.i("Cuisse" + c)], q - T)
            p.mele("Jambe" + c, .9, swing[0] + dj, 0, swing[1])
            p.mele("Pied" + c, .55, 8 + .5 * dj, 0, 0)
            p.mele("Basque" + c, .8, swing[0], 0, swing[1])

    def repos(p, u, t):
        w, w2 = on(u), on(u, .1, 2)
        s_ = bosse(u, .52, .55, .57, .66)                      # une main invisible tressaille sur la croix
        s2 = bosse(u, .60, .64, .66, .78)
        p.d("Croix", x=1.2 * w2, y=2.0 * w, z=1.2 + .9 * on(u, .3, 2) + 1.4 * s_).r("Croix", r=3.0 * on(u, -.08) - 5 * s_, p=1.6 * w2, y=3 * on(u, .2))
        pendu(p, u, (0, .5 * on(u, -.1), 0), (1.6 * on(u, -.12, 2) + 3, 5 * on(u, -.15), 1.8 * on(u, -.12)), mg=(0, 0, 1.0 * on(u, -.2, 2)), md=(1.5 * s_, 0, 7 * s_ - 3 * s2), gg=(0, 0, 1), gd=(1, 0, 2 + 4 * s_),
              tete=(15 + 2.5 * on(u, -.2, 2) - 10 * s_ + 6 * s2, 9 * on(u, -.25) + 6, 11 + 6 * on(u, -.2) - 14 * s_), swing=(2.6 * on(u, -.22, 2), 3.2 * on(u, -.2)), jamb=(3, 5 + 6 * on(u, -.1, 2)))
        p.r("Machoire", p=9 + 4 * on(u, -.3, 2) - 8 * s_ + 6 * s2)
        fils_(p)

    def attaque(p, u, t):
        """La croix bascule en arriere, puis d'un coup sec : les deux bras fauchent devant, a 40 %."""
        a = cle(u, (0, 0), (.20, 1), (.25, .96), (.40, 0), (1, 0))
        d = cle(u, (0, 0), (.23, 0), (.41, 1), (.48, .9), (.70, -.16), (.86, .05), (1, 0))
        p.d("Croix", x=-9 * a + 21 * d, z=1.2 + 7 * a - 4 * d).r("Croix", p=-20 * a + 23 * d, r=9 * a - 7 * d)
        pendu(p, u, (-2 * a + 5 * d, 0, 0), (3 - 13 * a + 19 * d, 14 * a - 14 * d, 0), mg=(-14 * a + 21 * d, 6 * a - 13 * d, 18 * a - 1 * d), md=(-18 * a + 25 * d, 9 * a - 15 * d, 31 * a - 3 * d), gg=(2 * a + 4 * d, 0, 3 * a + 9 * d), gd=(-4 * d, 0, 9 * a + 3 * d),
              tete=(15 - 26 * a + 14 * d, 6, 11 - 9 * a - 6 * d), swing=(12 * a - 26 * d, 0), jamb=(14 * d - 6 * a, 20 * a - 12 * d))
        p.r("Machoire", p=9 + 14 * a - 8 * bosse(u, .37, .40, .44, .55) + 6 * bosse(u, .5, .6, .7, .9))
        for c, k in (("_G", 1), ("_D", -1)):
            p.mele("Main" + c, .85 * max(a, d if d > 0 else 0), -50 * a - 62 * max(0, d), -10 * k * max(0, d), 0)
        fils_(p)

    # ---- en tas : assis, plie en deux, jambes ouvertes ; la croix tombe devant
    TAS = Pose(O)
    R = eul(64, 12, -16)
    au_monde(TAS, "Torse", np.array((-14, 0, 23.5)) + R @ np.array((0, 0, 27.0)), R)
    TAS.mele("Bassin", 1, 4, 0, 0)
    au_monde(TAS, "Croix", (52, 14, 5.0), eul(3, 38, -4))
    TAS.mele("Tete", 1, 78, 24, 20).r("Machoire", p=20).mele("Tresse", 1, 60, 0, 0)
    for c, k in (("_G", 1), ("_D", -1)):
        TAS.mele("Cuisse" + c, 1, -79 if k > 0 else -72, k * (24 if k > 0 else 40), 0).mele("Jambe" + c, 1, -96 if k > 0 else -92, k * (30 if k > 0 else -18), 0).mele("Pied" + c, 1, -66, k * 40, k * 34)
        TAS.mele("Basque" + c, 1, 52, k * 20, 0)
    TAS.ik2("Bras_G", "Avbras_G", (27, 33, 5.5), (-.5, .8, .5))
    TAS.ik2("Bras_D", "Avbras_D", (13, -41, 5.5), (-.6, -.7, .5))
    for c, k in (("_G", 1), ("_D", -1)):
        TAS.mele("Main" + c, 1, -70, k * 18, 0)
    BAS = [("Pied" + c, q * np.array((1, k, 1))) for c, k in (("_G", 1), ("_D", -1)) for q in (np.array((10.6, 9.5, 1.5)), np.array((-6, 8.8, 1.5)))] + [("Jambe" + c, None) for c in ("_G", "_D")] + [("Main" + c, None) for c in ("_G", "_D")]

    def appel(p, u, t):
        """En tas, les fils se tendent d'un coup : il est arrache du sol, trop haut, puis il se balance."""
        k = cle(u, (0, 1), (.10, 1), (.44, 0), (1, 0))
        kc = cle(u, (0, 1), (.30, 0), (1, 0))
        h = bosse(u, .30, .48, .52, .74)
        bal = S(TAU * (u - .45) * 2.4) * bosse(u, .42, .55, .60, 1.0)
        p.d("Croix", z=1.2 + 13 * h).r("Croix", p=7 * bal, r=5 * bal)
        pendu(p, u, (0, 0, -1.5 * bal), (3 + 6 * bal, 9 * bal, 0), mg=(3 * h, 5 * h, 7 * h), md=(3 * h, 5 * h, 10 * h), gg=(0, 0, 2 + 9 * h), gd=(1, 0, 2 + 5 * h), tete=(15 - 26 * h + 9 * bal, 6, 11), swing=(-16 * bal, 5 * bal), jamb=(3 + 12 * h, 5 + 20 * h))
        p.r("Machoire", p=9 + 14 * h)
        fond(p, TAS, k, ("Croix", "Fil"))
        fond_croix(p, kc)
        souleve(p, "Torse", BAS, 1.0)
        fils_(p, lambda i: float(np.clip(kc * 1.6 - .05 * i, 0, 1)))
        au_sol(p, ["FilB%d" % i for i in range(7)] + ["FilH%d" % i for i in range(7)], 1.0)

    def fond_croix(p, k):
        i = O.i("Croix")
        p.L[i], p.D[i] = interp(quat(p.L[i]), quat(TAS.L[i]), min(1, max(0, k))), p.D[i] * (1 - k) + TAS.D[i] * k
        p._m = None

    def mort(p, u, t):
        """Les fils cassent l'un apres l'autre ; un bras, puis la tete, puis tout s'ecroule. La croix tombe la derniere."""
        s_ = bosse(u, .0, .06, .09, .20)
        k = cle(u, (.16, 0), (.46, 1), (.52, .94), (.58, 1), (1, 1))
        kc = cle(u, (.38, 0), (.70, 1), (.75, .95), (.80, 1), (1, 1))
        b1 = cle(u, (.06, 0), (.20, 1), (1, 1))
        p.d("Croix", z=1.2 + 6 * s_).r("Croix", r=9 * bosse(u, .06, .14, .20, .40), p=-6 * s_)
        pendu(p, u, (0, 0, 2 * s_), (3 - 6 * s_, -10 * b1, 9 * b1), mg=(0, 0, 4 * s_), md=(-14 * b1, -6 * b1, -23 * b1), gg=(0, 0, 1 + 5 * s_), gd=(-3 * b1, 0, -4 * b1), tete=(15 - 20 * s_ + 14 * b1, 6, 11), swing=(8 * s_, 6 * b1), jamb=(3, 5))
        p.r("Machoire", p=9 + 16 * s_)
        fond(p, TAS, k, ("Croix", "Fil"))
        fond_croix(p, kc)
        souleve(p, "Torse", BAS, 1.0)
        t0 = (.16, .13, .20, .22, .06, .18, .10)
        fils_(p, lambda i: float(doux(u, t0[i], t0[i] + .16)))
        au_sol(p, ["FilB%d" % i for i in range(7)] + ["FilH%d" % i for i in range(7)], 1.0)
    clips = [Clip("Repos", 4.8, repos), Clip("Attaque", .9, attaque, False), Clip("Appel", .9, appel, False), Clip("Mort", 1.3, mort, False)]
    raideur(M_, O, W, clips, {}, e)
    X = np.array([pose_a(O, clips[1], i / clips[1].n).point("Main_D") for i in range(clips[1].n + 1)])
    log("portee Attaque main x max %.0f a u=%.2f z %.0f" % (X[:, 0].max(), X[:, 0].argmax() / clips[1].n, X[X[:, 0].argmax(), 2]))
    for c in clips:                                             # les deux moities d'un fil doivent se recouvrir tant qu'il est tendu
        r = [np.linalg.norm(p.point("Croix", h) - p.point(n, b)) / np.linalg.norm(np.subtract(h, b)) for p in (pose_a(O, c, i / c.n) for i in range(c.n + 1)) for n, b, h in PAN_FILS]
        log("fils", c.nom, "longueur %.2f a %.2f (visible jusqu'a 1.20)" % (min(r), max(r)))
    return "C_Pantin", M_, O, W, clips


VUES["pantin"] = dict(vues=((-90, 4), (-38, 30)), n=8, px=(280, 270), cadre=((8, 0, 98), 225))


# ================================================================== 6. PlanteTir
def feuilles_(O, n, r0, z0, l):
    """Os des grandes feuilles basses : n angles."""
    for i, a in enumerate(n):
        u = np.array((math.cos(a), math.sin(a), 0))
        O("Feuille%d" % i, "Racine", u * r0 + (0, 0, z0), u * l + (0, 0, z0 + 8), 6, "-")


def pose_feuilles(p, n, f):
    """f(i) : degres, + vers le bas, - vers le haut."""
    for i, a in enumerate(n):
        autour(p, "Feuille%d" % i, (-math.sin(a), math.cos(a), 0), f(i))


def par_piece(M_, sel):
    """Sommets de chaque piece d'une selection, avec son centre."""
    inv, comp = M_.soude()
    for c in np.unique(comp[sel]):
        q = np.where((comp == c) & sel)[0]
        yield q, M_.P[q].mean(0)


@bete
def plantetir():
    M_ = Modele("C_PlanteTir")
    e, t_ = etiquettes(M_), M_.C[:, 3]
    P = M_.P
    A_, B_ = np.array(CARQ[0], float), np.array(CARQ[1], float)
    d = unit(B_ - A_)
    s_ = np.array((0, 1.0, 0))
    h_ = np.cross(d, s_)
    h_ = h_ if h_[2] > 0 else -h_
    AF = (.5, 1.75, 2.9, 4.15, 5.4)
    AP = [TAU * i / 7 + .2 for i in range(7)]
    EPt = [s_ * math.cos(a) + h_ * math.sin(a) for a in AP]
    O = Os()
    O("Racine", None, (0, 0, 0), (0, 0, 8), 1, "-")
    for i in range(3):
        O("Tige%d" % (i + 1), "Tige%d" % i if i else "Racine", TIGE[i], TIGE[i + 1], 6, "-")
    O("Calice", "Tige3", TIGE[3], B_, 13, "-")
    O("Epines", "Calice", B_ - d * 20, B_ + d * 12, 6, "-")
    for i in range(7):
        O("Petale%d" % i, "Calice", B_ + EPt[i] * 11.5, B_ + EPt[i] * 30 + d * 14, 5, "-")
    feuilles_(O, AF, 9, 13, 42)
    O("Bouton_G", "Tige2", (-13, 0, 44), (-20, 26, 42), 4, "-")
    O("Bouton_D", "Tige3", (-15, 0, 56), (-22, -21, 55), 4, "-")
    W = np.zeros((len(P), len(O.nom)))
    W[:, O.i("Racine")] = 1
    k = e == "ECH"
    W[k] = chaine_w(O, ["Tige1", "Tige2", "Tige3"], t_[k], .16)
    colle_a(O, W, np.where(e == "CAGE")[0], "Calice")
    colle_a(O, W, np.where(e == "P3")[0], "Epines")
    for q, c in par_piece(M_, e == "CRETE"):
        i = int(np.argmax([(c - B_ - d * ((c - B_) @ d)) @ x for x in EPt]))
        tiges(W, O, q, t_, "Calice", ["Petale%d" % i], (0, .30))
    for q, c in par_piece(M_, e == "AILES"):
        i = int(np.argmax([c[0] * math.cos(a) + c[1] * math.sin(a) for a in AF]))
        tiges(W, O, q, t_, "Racine", ["Feuille%d" % i], (0, .40))
    for a, b, c in (("BA", "Bouton_G", "Tige2"), ("BB", "Bouton_D", "Tige3")):
        tiges(W, O, np.where(e == a)[0], t_, c, [b], (0, .35))
    W = quatre(W)

    def petales(p, f):
        """f(i) : degres, + s'ouvre, - se referme sur les epines."""
        for i in range(7):
            autour(p, "Petale%d" % i, np.cross(d, EPt[i]), f(i))

    def ploie(p, a, y=0.0, r=0.0, cal=None):
        for i, k in enumerate((.35, .35, .30)):
            p.r("Tige%d" % (i + 1), p=a * k, y=y * k, r=r * k)
        p.r("Calice", p=-a * .6 if cal is None else cal)

    def boutons(p, u, a, cyc=1, bas=0.0):
        for c, k, q in (("_G", 1, 0), ("_D", -1, .3)):
            p.r("Bouton" + c, p=a * on(u, q, cyc), r=-k * (a * on(u, q + .2, cyc) - bas))

    def repos(p, u, t):
        b = on(u, 0, 2)
        g_ = bosse(u, .44, .56, .70, .84)                      # elle cherche une proie du bout du calice
        ploie(p, 3.0 * on(u, .1), 7 * on(u) + 9 * g_, 2.4 * on(u, .3), -2 * on(u, .05) - 7 * g_ + 1.2 * b)
        p.r("Calice", y=9 * on(u, -.1) + 12 * g_)
        p.d("Epines", *(d * (-1.6 - 1.4 * b)))
        petales(p, lambda i: 4 * on(u, -.05 - .04 * i, 2) - 9 * g_ + 2)
        pose_feuilles(p, AF, lambda i: 3.0 * on(u, .13 * i))
        boutons(p, u, 5)

    def tir(p, u, t):
        """Elle se ramasse, le calice se serre sur les epines, puis crache : la volee part a 40 %."""
        a = cle(u, (0, 0), (.25, 1), (.34, 1.05), (.40, 0), (1, 0))
        r_ = cle(u, (0, 0), (.36, 0), (.40, 1), (.50, -.35), (.64, .14), (.80, 0), (1, 0))
        vib = S(TAU * t * 16) * bosse(u, .16, .30, .34, .39)
        ploie(p, -24 * a + 17 * r_, 0, .8 * vib, 13 * a - 9 * r_ + .8 * vib)
        x = cle(u, (0, -1), (.28, -9), (.355, -9), (.40, 24), (.425, 24), (.46, -21), (.60, -21), (.94, -1), (1, -1))
        p.d("Epines", *(d * x))
        petales(p, lambda i: -36 * a + 34 * bosse(u, .355, .39, .42, .47) - 24 * bosse(u, .43, .48, .60, .86) + 9 * S(TAU * (t * 7 + .3 * i)) * bosse(u, .40, .44, .50, .74))
        pose_feuilles(p, AF, lambda i: -9 * a + 12 * bosse(u, .36, .41, .46, .70))
        boutons(p, u, 5, 2, 14 * bosse(u, .37, .42, .46, .75))

    def appel(p, u, t):
        """Elle perce le sol en tournant, se deplie, les petales claquent en s'ouvrant."""
        k = cle(u, (0, 1), (.46, 0), (1, 0))
        d_ = bosse(u, .40, .52, .56, .76)
        o_ = cle(u, (0, 0), (.44, 0), (.68, 1.12), (.82, 1), (1, 1))
        fe = cle(u, (0, 0), (.22, 0), (.58, 1.1), (.72, 1), (1, 1))
        p.d("Tige1", z=-150 * k)
        p.d("Racine", z=-24 * cle(u, (0, 1), (.24, 0), (1, 0)))
        p.r("Racine", y=-70 * k)
        ploie(p, -14 * d_ + 5 * bosse(u, .60, .74, .78, .95), 0, 0, 12 * d_)
        for n in ("Tige1", "Tige2", "Tige3", "Calice"):         # toute droite tant qu'elle monte
            vers_(p, n, (0, 0, 1), min(1.0, 1.5 * k))
        p.d("Epines", *(d * (-20 * (1 - o_) - 1)))
        petales(p, lambda i: -62 * (1 - o_))
        pose_feuilles(p, AF, lambda i: -66 * (1 - fe))
        for c, s in (("_G", 1), ("_D", -1)):
            p.r("Bouton" + c, r=s * 55 * (1 - fe))

    def mort(p, u, t):
        """La seve s'en va : la tige cede, le calice tombe et crache ses epines au sol, les feuilles s'aplatissent."""
        s0 = bosse(u, .0, .08, .12, .26)
        a = cle(u, (.10, 0), (.52, 1), (.58, .95), (.64, 1), (1, 1))
        f = cle(u, (.20, 0), (.75, 1), (1, 1))
        ploie(p, -11 * s0, 0, 0, 8 * s0)
        for n, q in (("Tige1", (.30, .34, .80)), ("Tige2", (.72, .52, .10)), ("Tige3", (.72, .46, -.55))):
            vers_(p, n, q, a)
        vers_(p, "Calice", (.86, .34, -.30), a)
        au_sol(p, ("Tige2", "Tige3"), 11)
        i = O.i("Calice")                                        # le calice se couche sur ses petales
        z = p.point("Calice")[2]
        au_sol(p, ("Calice",), 14)
        p.d("Epines", *(d * (-1 + 15 * cle(u, (.5, 0), (.66, 1), (1, 1)))))
        petales(p, lambda i: 22 * s0 + (34 if EPt[i][2] > -.2 else -26) * f + 5 * S(9 * i) * f)
        pose_feuilles(p, AF, lambda i: -10 * s0 + (13 + 3 * S(i * 5)) * f)
        au_sol(p, ["Petale%d" % i for i in range(7)], 2.5)
        boutons(p, u, 3 * (1 - f), 2, -34 * f)
        au_sol(p, ("Bouton_G", "Bouton_D"), 6)
    clips = [Clip("Repos", 4.6, repos), Clip("Attaque", .8, tir, False), Clip("Appel", .9, appel, False), Clip("Mort", 1.2, mort, False)]
    raideur(M_, O, W, clips, {}, e)
    return "C_PlanteTir", M_, O, W, clips


VUES["plantetir"] = dict(vues=((-90, 6), (-38, 38)), n=8, px=(300, 230), cadre=((28, 0, 62), 215))


# ================================================================== 7. PlanteLiane
@bete
def planteliane():
    M_ = Modele("C_PlanteLiane")
    e, t_ = etiquettes(M_), M_.C[:, 3]
    P = M_.P
    N_ = 10
    X0 = spline(LIANE, 400)
    l0 = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X0, axis=0), axis=1))]
    J = np.stack([np.interp(np.linspace(0, l0[-1], N_ + 1), l0, X0[:, k]) for k in range(3)], 1)
    noms = ["Liane%d" % (i + 1) for i in range(N_)]
    T1 = unit(X0[-1] - X0[-8])
    AF = (.35, 1.6, 2.75, 3.95, 5.2)
    O = Os()
    O("Racine", None, (0, 0, 0), (0, 0, 8), 1, "-")
    for i, n in enumerate(noms):
        O(n, noms[i - 1] if i else "Racine", J[i], J[i + 1], 7, "-")
    O("Gueule", noms[-1], J[-1], J[-1] + T1 * 24, 7, "-")
    pet = [(q, c) for q, c in par_piece(M_, e == "CRETE") if len(q) > 60]
    axeP = []
    for i, (q, c) in enumerate(pet):
        x = unit(c - J[-1] - T1 * ((c - J[-1]) @ T1))
        axeP.append(x)
        O("Petale%d" % i, "Gueule", J[-1] + T1 * 5 + x * 5, J[-1] + T1 * 24 + x * 12, 5, "-")
    feuilles_(O, AF, 11, 14, 44)
    O.pair("Vrille", "Racine", (10, 8, 14), (22, 24, 48), 4, "-")
    W = np.zeros((len(P), len(O.nom)))
    W[:, O.i("Racine")] = 1
    k = e == "ECH"
    W[k] = chaine_w(O, noms, t_[k], .042)
    colle_a(O, W, np.where(e == "TETE")[0], "Gueule")
    for q, c in par_piece(M_, e == "CRETE"):
        x = unit(c - J[-1] - T1 * ((c - J[-1]) @ T1))
        i = int(np.argmax([x @ y for y in axeP]))
        tiges(W, O, q, t_, "Gueule", ["Petale%d" % i], (0, .32))
    for q, c in par_piece(M_, e == "AILES"):
        i = int(np.argmax([c[0] * math.cos(a) + c[1] * math.sin(a) for a in AF]))
        tiges(W, O, q, t_, "Racine", ["Feuille%d" % i], (0, .40))
    for a, b in (("BA", "Vrille_G"), ("BB", "Vrille_D")):
        tiges(W, O, np.where(e == a)[0], t_, "Racine", [b], (0, .5))
    W = quatre(W)
    LG = [np.linalg.norm(J[i + 1] - J[i]) for i in range(N_)]
    R0 = np.array(LIANE, float)
    # ---- trajets de la liane aux temps forts (onze points, meme longueur que le repos)
    ARME = np.array([(0, 0, 10), (-18, 4, 28), (-34, 9, 54), (-42, 14, 84), (-38, 18, 114), (-24, 20, 139), (-14, 22, 164), (-32, 24, 184), (-60, 25, 184), (-86, 24, 170), (-106, 22, 150)], float)
    ONDE = np.array([(0, 0, 10), (2, 2, 38), (13, 5, 64), (32, 8, 85), (56, 9, 99), (82, 9, 110), (96, 8, 133), (88, 7, 159), (65, 6, 173), (38, 5, 176), (12, 5, 168)], float)
    COUP = np.array([(0, 0, 10), (6, 0, 38), (20, 0, 62), (42, 0, 77), (69, -2, 79), (96, -4, 71), (122, -6, 59), (147, -7, 46), (170, -8, 35), (194, -9, 26), (220, -9, 22)], float)
    SUITE = np.array([(0, 0, 10), (4, -2, 38), (13, -10, 62), (29, -23, 73), (50, -40, 69), (70, -58, 54), (88, -77, 38), (103, -97, 27), (110, -122, 21), (112, -148, 20), (116, -174, 20)], float)
    FANE = np.array([(0, 0, 10), (-13, 5, 32), (-32, 15, 33), (-47, 34, 17), (-46, 61, 8), (-28, 80, 7), (-1, 86, 7), (26, 80, 7), (46, 62, 7), (54, 37, 7), (46, 13, 7)], float)
    TIGE_ = np.array([(3.5 * S(i * 1.3), 3.5 * C(i * 1.1), 10 + 26.8 * i) for i in range(11)], float)

    def clef(u, *L):
        """Interpole des trajets ; (temps, trajet, douceur) : douceur 1 = depart et arrivee amortis, 0 = franc."""
        if u <= L[0][0]:
            return L[0][1]
        for (a, X, *_), (b, Y, *q) in zip(L[:-1], L[1:]):
            if u <= b:
                k = (u - a) / (b - a)
                m = q[0] if q else 1.0
                k = k * (1 - m) + k * k * (3 - 2 * k) * m
                return X * (1 - k) + Y * k
        return L[-1][1]

    def angles(X):
        """Cap de chaque os le long d'un trajet : (tangage deroule de la souche au bout, ecart de cote)."""
        X = spline(np.asarray(X, float), 260)
        X = np.concatenate([X, X[-1] + (X[-1] - X[-3]) * np.arange(1, 60)[:, None]])
        A, j_, V_ = X[0], 0, []
        for l in LG:
            k = np.where(np.linalg.norm(X[j_:] - A, axis=1) >= l)[0]
            j_ = j_ + int(k[0]) if len(k) else len(X) - 1
            V_.append(unit(X[j_] - A))
            A = A + V_[-1] * l
        V_ = np.array(V_)
        return np.stack([np.unwrap(np.arctan2(V_[:, 2], V_[:, 0])), np.arcsin(np.clip(V_[:, 1], -1, 1))], 1)

    def deroule(A):
        """L'inverse : le trajet qui a ces caps. Meler des caps enroule la liane ; meler des points la plierait en deux."""
        c = np.cos(A[:, 1])
        V_ = np.stack([c * np.cos(A[:, 0]), np.sin(A[:, 1]), c * np.sin(A[:, 0])], 1) * np.array(LG)[:, None]
        return np.concatenate([[R0[0]], R0[0] + np.cumsum(V_, 0)])

    A0, AO, AC, AT = angles(R0), angles(ONDE), angles(COUP), angles(TIGE_)
    rang = np.linspace(0, 1, N_)

    def file_(p, X, gueule=None, sol=6.5):
        """Couche la chaine d'os sur un trajet : chaque os part du bout du precedent, sans torsion ajoutee."""
        X = spline(np.asarray(X, float), 260)
        X = np.concatenate([X, X[-1] + (X[-1] - X[-3]) * np.arange(1, 60)[:, None]])
        if sol is not None:
            X[:, 2] = np.maximum(X[:, 2], sol)
        p.d(noms[0], *(X[0] - J[0]))
        A, j_ = X[0], 0
        for i, n in enumerate(noms):
            r = np.linalg.norm(X[j_:] - A, axis=1)
            k = np.where(r >= LG[i])[0]
            j_ = j_ + int(k[0]) if len(k) else len(X) - 1
            v = unit(X[j_] - A)
            q = O.i(n)
            Rp = p.monde()[O.par[q]][0]
            p._oriente(q, tourne(unit(Rp @ (J[i + 1] - J[i])), v) @ Rp)
            A = A + v * LG[i]
        if gueule is not None:
            montre(p, "Gueule", T1, gueule)

    def mord(p, f):
        """f(i) : degres, + ouvre la gueule."""
        for i, x in enumerate(axeP):
            autour(p, "Petale%d" % i, np.cross(T1, x), f(i))

    kk = np.linspace(0, 1, 11)

    def repos(p, u, t):
        X = R0.copy()
        for i in range(11):
            a = kk[i] ** 1.3
            X[i] += (a * 9 * on(u, -.16 * kk[i]), a * 13 * on(u, .25 - .20 * kk[i]), a * 5 * on(u, .1 - .22 * kk[i], 2))
        file_(p, X)
        g_ = bosse(u, .58, .64, .68, .72) + .7 * bosse(u, .74, .77, .79, .84)
        p.r("Gueule", p=7 * on(u, -.3, 2) - 14 * g_, y=9 * on(u, -.2))
        mord(p, lambda i: 5 * on(u, -.3 + .05 * i, 2) + 24 * g_)
        pose_feuilles(p, AF, lambda i: 3.0 * on(u, .13 * i))
        for c, k in (("_G", 1), ("_D", -1)):
            p.r("Vrille" + c, p=5 * on(u, .1 * k, 2), r=k * 4 * on(u, .3, 1))

    def fouet(p, u, t):
        """Elle se love en arriere, l'onde monte jusqu'au bout, la gueule claque au sol a 40 %, puis balaie."""
        if .30 < u < .40:                                       # le coup se deroule par le haut, de la souche vers la gueule
            k = np.clip((u - .30 - .025 * rang) / .075, 0, 1)[:, None]
            X = deroule(AO * (1 - k) + AC * k)
        else:
            X = clef(u, (0, R0), (.18, ARME), (.235, ARME + kk[:, None] * (-7, 0, 3)), (.30, ONDE, .35), (.40, COUP, 0), (.46, COUP + kk[:, None] * (0, -9, 0)), (.60, SUITE), (.80, (SUITE + R0) / 2 + kk[:, None] * (10, 0, 48)), (1, R0))
        file_(p, X)
        d = p.point(noms[-1]) - p.monde()[O.i(noms[-1])][1]     # la gueule claque a plat, sans s'enterrer
        montre(p, "Gueule", T1, unit(np.array((d[0], d[1], max(d[2], .02 * abs(d[0]))))), bosse(u, .35, .39, .62, .76))
        o_ = bosse(u, .22, .33, .385, .41)
        mord(p, lambda i: 46 * o_ - 9 * bosse(u, .39, .42, .55, .7))
        pose_feuilles(p, AF, lambda i: -8 * bosse(u, .05, .2, .28, .38) + 13 * bosse(u, .36, .41, .46, .72))
        for c, k in (("_G", 1), ("_D", -1)):
            p.r("Vrille" + c, p=-16 * bosse(u, .05, .2, .28, .38) + 26 * bosse(u, .34, .42, .48, .8))

    def appel(p, u, t):
        """Elle jaillit du sol toute droite, puis se recourbe et montre les crocs."""
        k = cle(u, (0, 1), (.40, 0), (1, 0))
        fe = cle(u, (0, 0), (.20, 0), (.55, 1.12), (.70, 1), (1, 1))
        if u < .36:
            X = clef(u, (0, TIGE_ - (0, 0, 262)), (.36, TIGE_, .5))
        else:                                                   # puis elle s'enroule comme une crosse de fougere
            q = np.clip((u - .36 - .15 * rang) / .37, 0, 1)
            q = (q * q * (3 - 2 * q))[:, None]
            A = AT * (1 - q) + A0 * q
            A[:, 0] += .35 * rang * bosse(u, .36, .46, .50, .72) - .16 * rang * bosse(u, .74, .85, .87, .99)
            s = min(1.0, max(0.0, (u - .88) / .12))
            X = deroule(A) * (1 - s) + R0 * s
        file_(p, X, sol=None)
        p.d("Racine", z=-26 * cle(u, (0, 1), (.22, 0), (1, 0)))
        p.d(noms[0], z=26 * cle(u, (0, 1), (.22, 0), (1, 0)))
        mord(p, lambda i: -12 * k + 44 * bosse(u, .56, .68, .76, .94))
        pose_feuilles(p, AF, lambda i: -66 * (1 - fe))
        for c, s in (("_G", 1), ("_D", -1)):
            p.r("Vrille" + c, p=60 * (1 - fe), r=s * 30 * (1 - fe))

    def mort(p, u, t):
        """Un dernier sursaut, puis elle s'affaisse en anneau autour de sa souche."""
        X = clef(u, (0, R0), (.13, R0 * (.8, 1, 1.0) + kk[:, None] * (-16, 0, 26)), (.36, (R0 + FANE) / 2 + kk[:, None] * (0, 10, 6), .6), (.58, FANE, .3), (.65, FANE + (np.sin(kk * PI) * 6)[:, None] * (0, 0, 1)), (.72, FANE), (1, FANE))
        file_(p, X)
        f = cle(u, (.20, 0), (.75, 1), (1, 1))
        so = bosse(u, .78, .84, .88, .97)
        mord(p, lambda i: 46 * bosse(u, .04, .13, .20, .34) + 20 * f - 12 * so)
        au_sol(p, ("Gueule",), 8)
        pose_feuilles(p, AF, lambda i: -12 * bosse(u, .0, .1, .14, .3) + (13 + 3 * S(i * 5)) * f)
        for c, k in (("_G", 1), ("_D", -1)):
            p.r("Vrille" + c, p=62 * f, r=k * -20 * f)
        au_sol(p, ("Vrille_G", "Vrille_D"), 2)
    clips = [Clip("Repos", 5.0, repos), Clip("Attaque", 1.0, fouet, False), Clip("Appel", .9, appel, False), Clip("Mort", 1.3, mort, False)]
    raideur(M_, O, W, clips, {}, e)
    X = np.array([pose_a(O, clips[1], i / clips[1].n).point("Gueule") for i in range(clips[1].n + 1)])
    log("portee Attaque gueule x max %.0f a u=%.2f z %.0f" % (X[:, 0].max(), X[:, 0].argmax() / clips[1].n, X[X[:, 0].argmax(), 2]))
    return "C_PlanteLiane", M_, O, W, clips


VUES["planteliane"] = dict(vues=((-90, 6), (-38, 38)), n=8, px=(300, 260), cadre=((50, 0, 118), 390))


# ================================================================== planche commune
RANG = (("monture", 345), ("dragon", 450), ("figurant", 190), ("pantin", 170), ("plantetir", 190), ("planteliane", 210))


def planche_betes2(e=1.36, az=-52, el=9):
    """Le Porteciel seul en haut (echelle reduite, un champion de 200 cm sur le pont), les six autres en bas a la meme echelle."""
    from mathutils import Vector
    VITE[0] = True

    def nom_(cam, texte, c, haut, taille, ae):
        cam_ = np.array([float(q) for q in c])
        fo = bpy.data.curves.new("t", "FONT")
        fo.body, fo.size, fo.align_x = texte, taille, "CENTER"
        to = bpy.data.objects.new("t", fo)
        bpy.context.collection.objects.link(to)
        to.rotation_euler = cam.rotation_euler
        a, b = math.radians(ae[0]), math.radians(ae[1])
        v = Vector((math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b)))
        hau = Vector((-math.sin(b) * math.cos(a), -math.sin(b) * math.sin(a), math.cos(b)))
        to.location = Vector(cam_.tolist()) + v * 1700 - hau * haut

    def boite(X, ae):
        """Milieu et etendue du nuage dans l'image."""
        a, b = math.radians(ae[0]), math.radians(ae[1])
        D = np.array((-math.sin(a), math.cos(a), 0))
        H = np.array((-math.sin(b) * math.cos(a), -math.sin(b) * math.sin(a), math.cos(b)))
        x, y = X @ D, X @ H
        return D * (x.min() + x.max()) / 2 + H * (y.min() + y.max()) / 2, np.ptp(x), np.ptp(y)

    haut, bas, L_ = 345, 60, []
    for nom, larg in (("", 120),) + RANG:
        w, h = int(larg * e), int((haut + bas) * e)
        s, cam = scene((w, h))
        cx, cy = 0.0, 0.0
        if nom:
            n_, M_, O, W, clips = BETES[nom]()
            o = objet(M_)
            X = deforme(M_, O, W, pose_a(O, clips[0], .12))[0]
            pose_objet(o, X)
            d = np.array((-math.sin(math.radians(az)), math.cos(math.radians(az))))
            k = X[:, :2] @ d
            cx, cy = d * (k.min() + k.max()) / 2
        else:
            BV.bonhomme(0, 0)
        c = (cx, cy, (haut - bas) / 2 / math.cos(math.radians(el)))
        vise(cam, c, az, el, max(w, h) / e)
        nom_(cam, n_[2:] if nom else "2 m", c, (haut + bas) / 2 - 12, 24, (az, el))
        L_.append(rend(os.path.join(SQ.PREVIEW, "_f%d.png" % os.getpid())))
    R = np.concatenate(L_, 1)
    n_, M_, O, W, clips = BETES["porteciel"]()                  # de trois quarts et de dessus
    X, H_, L_ = deforme(M_, O, W, pose_a(O, clips[0], .12))[0], 640, []
    for ae, part in (((-40, 16), .62), ((-40, 58), .38)):
        w = int(R.shape[1] * part) if not L_ else R.shape[1] - L_[0].shape[1]
        s, cam = scene((w, H_))
        o = objet(M_)
        pose_objet(o, X)
        BV.bonhomme(250, 0)
        c, lx, ly = boite(X, ae)
        k = max(lx * 1.05 / w, ly * 1.16 / H_)                   # cm par pixel
        vise(cam, c, ae[0], ae[1], k * max(w, H_))
        cam.data.clip_end = 20000
        nom_(cam, "Porteciel (reduit ; champion de 2 m sur le pont)" if not L_ else "Porteciel, de plus haut", c, k * (H_ / 2 - 14), 24 * k * e, ae)
        L_.append(rend(os.path.join(SQ.PREVIEW, "_f%d.png" % os.getpid())))
    ecris("planche_betes2", np.concatenate([R, np.concatenate(L_, 1)], 0))
    log("planche_betes2")


def lance(A):
    os_, gros_ = "os" in A, "gros" in A
    quoi = [a[2:] for a in A if a.startswith("c=")]
    if A and A[0] == "planche":
        return planche_betes2()
    if os.environ.get("ATBETES2") and "final" not in A:
        SQ.PREVIEW = os.environ["ATBETES2"]
    for a in A:
        if a not in BETES:
            continue
        nom, M_, O, W, clips = BETES[a]()
        W, clips = quatre(W), doucir(O, clips)
        voir = [c for c in clips if not quoi or c.nom in quoi[0].split("+")]
        exporte(nom, M_, O, W, clips)
        dit_sauts(O, clips, 60)
        planche(nom, M_, O, W, voir, **{**dict(os_=os_), **VUES.get(a, {}), **(dict(n=6, px=(560, 480)) if gros_ else {})})


if __name__ == "__main__":
    lance(sys.argv[sys.argv.index("--") + 1:])
