"""Os, poids et animations des betes de betes3.py (Terres Decousues).  Meme atelier que betes2_rig.py (voir squelette.py pour le repere).

  & 'E:\\Moba Arena\\Art\\pool.ps1' -Max 1 -Timeout 400 'betes3_rig:decousu'       -> SK_C_Decousu.rig + planche A_C_Decousu.png
  ... 'betes3_rig:decousu os'   os dessines       ... 'betes3_rig:decousu c=Marche+Mort gros'   quelques clips, en grand
  ... 'betes3_rig:planche'      les douze betes ensemble
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import squelette as SQ
import betes_val as BV
import betes2_rig as B2
from betes2_rig import *

BETES = {}
VUES = {}

DEC = dict(EPG=(1, 18.5, 131), COG=(-4, 27, 108), POG=(9, 30, 88), EPD=(-2, -20.5, 133), COD=(-9, -34, 100), POD=(9, -36, 64), HA=(0, 9.5, 84), GE=(4, 12, 46), CH=(-2, 13, 12), C0=(18, 0, 154))      # Decousu : epaules, coudes, poignets, hanche, genou, cheville, tete
FLE = dict(EP=(0, 15.5, 127), CO=(-4, 23, 104), PO=(9, 25, 84), HA=(0, 8.5, 82), GE=(4, 10.5, 45), CH=(-2, 11.5, 11), C0=(14, 0, 150), GR=(17, 25.5, 76), AH=(-6, 25.5, 142), AB=(-4, 25.5, 19), CQ0=(-12, 9, 92), CQ1=(-17, -11, 137))      # Flecheur : idem ; poignee de l'arc, ses deux bouts, carquois


def bete(f):
    BETES[f.__name__] = f
    return f


# ------------------------------------------------------------------ Outils
class Bipede:
    """Deux jambes a deux segments, deux bras qui peuvent differer.  CH, BO, TA : cheville, boule et talon du pied gauche au repos."""

    def __init__(s, O, CH, BO, TA, lat=.16, sens=1):
        s.O, s.CH, s.BO, s.TA, s.lat, s.sens = O, np.array(CH, float), np.array(BO, float), np.array(TA, float), lat, sens

    def pied(s, p, c, dx=0, dy=0, dz=0, pitch=0, y=0):
        k = 1 if c == "_G" else -1
        m = np.array((1, k, 1))
        b0 = (s.BO if pitch >= 0 else s.TA) * m
        q = b0 + (dx, dy * k, dz) + eul(pitch, y * k) @ (s.CH * m - b0)
        p.ik2("Cuisse" + c, "Jambe" + c, q, pole(p, "Cuisse" + c, q, s.sens, s.lat * k))
        p.plat("Pied" + c, p=pitch, y=y * k)

    def bras(s, p, c, q, vers, corps=None, k=.98, noms=("Bras", "Avbras")):
        """Poignet mene a un point du modele (vrai cote : y negatif a droite) ; corps : nom de l'os que le but accompagne."""
        O = s.O
        q, vers = np.asarray(q, float), np.asarray(vers, float)
        if corps:
            R, T = p.monde()[O.i(corps)]
            q, vers = T + R @ (q - O.tete[O.i(corps)]), R @ vers
        a, b = O.i(noms[0] + c), O.i(noms[1] + c)
        l = np.linalg.norm(O.tete[b] - O.tete[a]) + np.linalg.norm(O.bout[b] - O.tete[b])
        p.ik2(noms[0] + c, noms[1] + c, portee(p, noms[0] + c, q, l, k), vers)


class Courte(Trois):
    """Trois, pour les pattes courtes : l'articulation du milieu reste sous l'epaule ou la hanche, elle ne se retourne jamais."""
    bas = 6.0

    def pied(s, p, c, dx=0, dy=0, dz=0, pitch=0, ouvre=0, pm=0):
        k = 1 if c == "_G" else -1
        m = np.array((1, k, 1))
        b0, a0, j0 = (s.b if pitch >= 0 else s.t) * m, s.a * m, s.j * m
        a = b0 + (dx, dy * k, dz) + ry(math.radians(pitch)) @ (a0 - b0)
        pm = pm + pitch * s.kp - dx * s.kx + dz * s.kz
        j_ = dessous(p, s.n[0] + c, a + ry(math.radians(pm)) @ (j0 - a0), s.bas)
        p.ik2(s.n[0] + c, s.n[1] + c, j_, pole(p, s.n[0] + c, j_, s.sens, (.16 + ouvre) * k))
        p.plat(s.n[2] + c, p=pm)
        p.plat(s.n[3] + c, p=pitch)


def local_(p, nom, k, pi=0, y=0, r=0):
    """Rapproche la rotation d'un os de celle demandee, dans le repere de son parent."""
    i = p.O.i(nom)
    p.L[i] = interp(quat(p.L[i]), quat(eul(pi, y, r)), float(k))
    p._m = None
    return p


def sstep_(x, a, b):
    x = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return x * x * (3 - 2 * x)


def fondu(O, clip, noms, lim=36):
    """Etale sur quelques cles les a-coups des os cites, dans un seul clip."""
    s0 = BV.SOUPLES
    BV.SOUPLES = tuple(noms)
    try:
        BV.doucir(O, [clip], lim)
    finally:
        BV.SOUPLES = s0


def accompagne(p, os_, q):
    """Un point du modele au repos, emporte par un os."""
    return p.point(os_, q)


def tombe(p, nom, u, a, b, T, R, reb=4.0, dr=.10):
    """Une piece se detache a l'instant a et touche le sol a l'instant b : chute libre, petit rebond."""
    if u <= a:
        return
    k = min(1.0, (u - a) / (b - a))
    R0, T0 = (q.copy() for q in p.monde()[p.O.i(nom)])
    T = np.asarray(T, float)
    X = T0 + (T - T0) * k
    X[2] = T0[2] + (T[2] - T0[2]) * k * k + (reb * math.sin(PI * min(1, (u - b) / dr)) if u > b else 0)
    au_monde(p, nom, X, interp(quat(R0), quat(R), k))


def pagne(p, av, ar, u, amp, cyc=2, vent=0.0, jambes=("Cuisse_G", "Cuisse_D"), k=.9):
    """Lambeaux de ceinture : ils pendent, la cuisse qui avance ou recule les pousse, le vent les couche.  av, ar : chaines d'os."""
    A_ = [math.degrees(math.atan2(*(lambda v: (v[0], -v[2]))(p.point(j_) - p.monde()[p.O.i(j_)][1]))) for j_ in jambes]
    for L, s, d in ((av, 1, 0), (ar, -1, .4)):
        for i, n in enumerate(L):
            a = (k * max(0, max(s * q for q in A_)) + 4) * (1 - .45 * i) * s - vent * (1 + .3 * i) + amp * on(u, d - .14 * i, cyc)
            a = max(a, 1) if s > 0 and i == 0 else a
            montre(p, n, p.O.bout[p.O.i(n)] - p.O.tete[p.O.i(n)], (math.sin(math.radians(a)), .04 * amp * on(u, d + .2, cyc), -math.cos(math.radians(a))))


def dit_portee(O, clips, os_, pt):
    """Ou va le bout de l'arme pendant une attaque."""
    for c in clips:
        X = np.array([pose_a(O, c, i / c.n).point(os_, pt) for i in range(c.n + 1)])
        j_ = int(X[:, 0].argmax())
        log("portee", c.nom, "%s : x max %.0f (y %.0f z %.0f) a u=%.2f = %.2f s" % (os_, *X[j_], j_ / c.n, j_ / IPS))


# ================================================================== 1. Decousu
@bete
def decousu():
    M_ = Modele("C_Decousu")
    e, t_ = etiquettes(M_), M_.C[:, 3]
    P = M_.P
    V = {k: np.array(q, float) for k, q in DEC.items()}
    EPG, COG, POG, EPD, COD, POD, HA, GE, CH, C0 = (V[k] for k in ("EPG", "COG", "POG", "EPD", "COD", "POD", "HA", "GE", "CH", "C0"))
    MG, MD = POG + (3, .5, -7), POD + (3.5, 0, -10)
    O = Os()
    O("Racine", None, (0, 0, 0), (0, 0, 10), 1, "-")
    O("Bassin", "Racine", (0, 0, 84), (0, 0, 94), 13)
    O("Ventre", "Bassin", (0, 0, 97), (0, 0, 107), 12)
    O("Torse", "Ventre", (0, 0, 111), (-2, 0, 132), 16)
    O("Cou", "Torse", (5, 0, 137), (12, 0, 146), 7)
    O("Tete", "Cou", (13, 0, 147), (22, 0, 166), 10, "-")
    O("Bras_G", "Torse", EPG, COG, 7, "BRG")
    O("Avbras_G", "Bras_G", COG, POG, 6, "BRG")
    O("Main_G", "Avbras_G", POG, MG + (1, 0, -8), 5, "-")
    O("Bras_D", "Torse", EPD, COD, 8, "BRD")
    O("Avbras_D", "Bras_D", COD, POD, 7, "BRD")
    O("Main_D", "Avbras_D", POD, MD + (0, 0, -5), 6, "-")
    O("Doigts_D", "Main_D", MD + (1, 0, -5), MD + (4, 0, -20), 6, "-")
    O.pair("Cuisse", "Bassin", HA, GE, 9, "%")
    O.pair("Jambe", "Cuisse", GE, CH, 7, "%")
    O.pair("Pied", "Jambe", CH, CH + (12, 0, -9), 5, "-")
    O("EcharpeDos", "Torse", (-12, 6, 133), (-19, 8, 108), 4, "-")
    O("EcharpeAv1", "Bassin", (13, 2, 93), (13.5, 2, 76), 4, "-")
    O("EcharpeAv2", "EcharpeAv1", (13.5, 2, 76), (14, 2, 60), 4, "-")
    O("EcharpeAr1", "Bassin", (-13, 0, 93), (-14, 0, 76), 4, "-")
    O("EcharpeAr2", "EcharpeAr1", (-14, 0, 76), (-14.5, 0, 60), 4, "-")
    grp(O, {"%": "JA"})
    g = np.where(np.isin(e, ("BRG", "BRD", "JAG", "JAD")), e, "")
    W = poids(M_, O, g, net=2.8, lisse=5, petit=150)
    for a, b in {"TETE": "Tete", "AVG": "Main_G", "AVD": "Main_D", "PIG": "Pied_G", "PID": "Pied_D", "GORGE": "Torse"}.items():
        colle_a(O, W, np.where(e == a)[0], b)
    k = (e == "GORGE") * doux(np.hypot(P[:, 0] - 6, P[:, 1]), 14, 9) * .5
    W[:, O.i("Cou")] += k
    W[:, O.i("Torse")] -= k
    k = (e == "AVD") * doux(P[:, 2], MD[2] - 4, MD[2] - 9)
    W[:, O.i("Doigts_D")] += k
    W[:, O.i("Main_D")] -= k
    tiges(W, O, np.where(e == "P1")[0], t_, "Torse", ["EcharpeDos"], (.05, .8))
    for a, c in (("P2", "Av"), ("P3", "Ar")):
        tiges(W, O, np.where(e == a)[0], t_, "Bassin", ["Echarpe" + c + "1", "Echarpe" + c + "2"], (0, .30, .80))
    W = quatre(W)
    B = Bipede(O, CH, CH * (1, 1, 0) + (9.5, 1.5, .3), CH * (1, 1, 0) + (-6.5, -.8, .3))
    HG, HD = np.array((9, 27, 91.0)), POD + (0, -1, 2)

    def main_(p, u, dg=(0, 0, 0), dd=(0, 0, 0), poing=0, vg=(-.6, .8, -.2), vd=(-.7, -.6, -.1)):
        B.bras(p, "_G", HG + dg, vg, "Torse")
        B.bras(p, "_D", HD + dd, vd, "Torse")
        p.r("Doigts_D", p=poing)

    def loques_(p, u, amp, vent=0, cyc=2):
        pagne(p, ("EcharpeAv1", "EcharpeAv2"), ("EcharpeAr1", "EcharpeAr2"), u, amp, cyc, vent)
        p.r("EcharpeDos", p=.8 * vent + amp * on(u, .2, cyc), y=.6 * amp * on(u, .45, cyc))

    def repos(p, u, t):
        """Il pend de travers, la tete roule ; de temps en temps un fil tire et tout le corps sursaute."""
        b = on(u, 0, 2)
        x1, x2 = bosse(u, .30, .315, .325, .37), bosse(u, .72, .735, .76, .82)
        p.d("Bassin", z=-3.2 + .6 * b + 1.5 * x1, y=1.6 * on(u), x=.8 * on(u, .2)).r("Bassin", r=-3 + 1.6 * on(u, .02), y=4)
        p.r("Ventre", p=2 + .8 * b, r=2 - 1.5 * on(u, .02)).r("Torse", p=4 + 1.6 * b - 5 * x1, r=5 + 1.8 * on(u, .1) - 6 * x2, y=-5 + 3 * on(u, .3) + 6 * x1)
        p.r("Cou", p=5 - 3 * b, r=5 * on(u, .2)).r("Tete", p=4 + 2 * on(u, .3, 2) - 10 * x1, r=13 + 9 * on(u, .12) - 26 * x2, y=-6 * on(u, .4) + 14 * x1 - 10 * x2)
        main_(p, u, (1.0 * b + 6 * x1, 2 * x1, 5 * x1 + 1.2 * b), (3.5 * on(u, .1), 1.5 * on(u, .35), .8 * b + 3 * x1), 8 + 6 * on(u, .3) + 30 * x1)
        p.r("Main_G", p=-10 * x1 + 6 * on(u, .1, 2), r=-6 * on(u, 0, 3))
        B.pied(p, "_G", 7, .5)
        B.pied(p, "_D", -8, 2, y=14)
        loques_(p, u, 1.8, 0, 2)

    vm, Tm = 95.0, 32 / 30

    def marche(p, u, t):
        """Il boite : la jambe gauche porte, la droite traine la pointe ; le long bras balance comme un poids mort."""
        ap = C(TAU * (u - .30))                                 # +1 : tout le poids sur la gauche
        c_ = C(TAU * u)
        ch = bosse(u, .52, .62, .66, .84)                       # il s'effondre un peu sur la mauvaise jambe
        p.d("Bassin", y=3.0 * ap, z=-6.0 + 1.6 * ap - 3.4 * ch, x=1.5 * on(u, .1)).r("Bassin", r=-4.5 * ap + 6 * ch, y=-8 * c_, p=3 + 3 * ch)
        p.r("Ventre", r=2 * ap, y=5 * c_, p=3).r("Torse", p=7 + 4 * ch + 2 * on(u, .1, 2), r=5 + 7 * C(TAU * (u - .36)), y=13 * C(TAU * (u - .04)))
        p.r("Cou", p=4 + 5 * bosse(u, .60, .70, .74, .90), r=-4 * C(TAU * (u - .42))).r("Tete", p=2 + 9 * bosse(u, .64, .76, .80, .96), r=11 + 13 * C(TAU * (u - .86)), y=-7 * C(TAU * (u - .1)))
        main_(p, u, (3 + 5 * on(u, .1, 2), 1, 9 + 3 * on(u, .3, 2)), (23 * C(TAU * (u - .07)), -2 * on(u, .1), 4 * abs(C(TAU * (u - .07)))), 10 - 16 * C(TAU * (u - .20)))
        p.r("Main_D", p=-16 * C(TAU * (u - .20))).r("Main_G", p=12 * on(u, .2, 2), r=-10)
        x, z, r = foulee(u, .62, vm * .62 * Tm, 13, talon=34, avant=-15)
        B.pied(p, "_G", x + 1, -1.5, z, r)
        x, z, r = foulee(u - .48, .62, vm * .62 * Tm, 3.4, talon=56, avant=-3)
        B.pied(p, "_D", x + 4, 0, z, r, y=16)
        loques_(p, u, 4, 4, 2)

    vc, Tc = 330.0, 18 / 30

    def course(p, u, t):
        """Course dehanchee : le buste tombe en avant, le long bras fouette, l'autre griffe deja."""
        c_, w = C(TAU * u), C(TAU * (u - .20))
        c2 = C(2 * TAU * (u - .60))
        p.d("Bassin", z=-9 + 3.6 * c2, y=1.8 * w, x=0).r("Bassin", p=15 + 2 * c2, y=-12 * c_, r=-4 * w)
        p.r("Ventre", p=7, y=8 * c_).r("Torse", p=13 - 3 * c2, y=17 * C(TAU * (u - .03)), r=5 + 8 * w)
        p.r("Cou", p=-12, r=-5 * w).r("Tete", p=-14 + 7 * C(2 * TAU * (u - .75)), r=9 + 15 * C(TAU * (u - .62)), y=-9 * C(TAU * (u - .08)))
        B.bras(p, "_G", accompagne(p, "Torse", (40 + 9 * on(u, .1), 20, 122 + 8 * on(u, .3))), (-.2, .9, -.6))
        B.bras(p, "_D", accompagne(p, "Torse", (-14 + 34 * C(TAU * (u - .06)), -52 - 6 * on(u, .1), 82 + 12 * on(u, .22))), (-.8, -.5, .1))
        p.r("Main_D", p=20 - 26 * C(TAU * (u - .16))).r("Doigts_D", p=-8 - 14 * C(TAU * (u - .25))).r("Main_G", p=-44 + 12 * on(u, .2, 2))
        x, z, r = foulee(u, .34, vc * .34 * Tc, 22, talon=56, avant=-10)
        B.pied(p, "_G", x + 4, -3, z, r)
        x, z, r = foulee(u - .47, .32, vc * .32 * Tc, 13, talon=62, avant=-4)
        B.pied(p, "_D", x + 2, -2, z, r, y=10)
        loques_(p, u, 7, 30, 2)

    def attaque(p, u, t):
        """Tout le buste se vrille, le long bras part de derriere et fauche a plat ; il touche a 40 %."""
        a = cle(u, (0, 0), (.22, 1), (.29, .97), (.40, 0), (1, 0))
        d = cle(u, (0, 0), (.27, 0), (.40, .72), (.50, 1), (.62, .95), (.90, 0), (1, 0))
        k = cle(u, (0, 0), (.14, 1), (.70, 1), (.97, 0), (1, 0))
        p.d("Bassin", x=-7 * a + 20 * d, z=-3.2 - 3 * a - 9 * d).r("Bassin", y=4 - 26 * a + 24 * d, r=-3, p=3 * d)
        p.r("Ventre", y=-12 * a + 14 * d, p=2 + 4 * d).r("Torse", y=-5 - 24 * a + 30 * d, p=4 - 5 * a + 12 * d, r=5 + 8 * a - 10 * d)
        p.r("Cou", p=5, y=16 * a - 14 * d).r("Tete", p=4 - 8 * a + 6 * d, y=26 * a - 26 * d, r=13 - 22 * a + 10 * bosse(u, .40, .50, .56, .8))
        r0 = accompagne(p, "Torse", HD)
        q = cles(u, (0, r0), (.20, (-44, -58, 110)), (.28, (-48, -56, 116)), (.335, (22, -90, 104)), (.40, (92, -30, 90)), (.48, (66, 40, 84)), (.60, (30, 52, 78)), (1, r0))
        B.bras(p, "_D", r0 * (1 - k) + q * k, np.array((-.7, -.6, -.1)) * (1 - k) + np.array((-.4, -.7, .45)) * k)
        p.r("Main_D", p=-20 * a - 14 * d, y=20 * d, r=-34 * a - 30 * d).r("Doigts_D", p=8 - 34 * a + 10 * d)
        B.bras(p, "_G", accompagne(p, "Torse", HG + np.array((16, 4, 26)) * a + np.array((-22, 12, 16)) * d), (-.75, .55, .25))
        e_ = cle(u, (.24, 0), (.385, 1), (.66, 1), (.86, 0), (1, 0))
        B.pied(p, "_G", 7 + 27 * e_, .5 + 2 * e_, 9 * bosse(u, .24, .31, .33, .39) + 6 * bosse(u, .66, .74, .78, .87), -10 * bosse(u, .29, .34, .36, .40))
        B.pied(p, "_D", -8, 2, 0, 34 * d + 8 * a, y=14 - 10 * d)
        loques_(p, u, 4, -8 * a + 20 * bosse(u, .30, .42, .50, .75))

    def ecrase(p, u, t):
        """Les deux bras leves, il s'abat de tout son poids ; les clous touchent le sol a 42 %."""
        a = cle(u, (0, 0), (.24, 1), (.31, 1), (.42, 0), (1, 0))
        d = cle(u, (0, 0), (.30, 0), (.42, 1), (.60, .94), (.92, 0), (1, 0))
        k = cle(u, (0, 0), (.16, 1), (.74, 1), (.98, 0), (1, 0))
        fr = bosse(u, .42, .44, .48, .60) * S(TAU * t * 9)
        p.d("Bassin", x=-9 * a + 16 * d, z=-3.2 + 3 * a - 25 * d + fr).r("Bassin", p=-7 * a + 20 * d, y=4 - 8 * a, r=-3)
        p.r("Ventre", p=2 - 10 * a + 17 * d).r("Torse", p=4 - 17 * a + 26 * d, r=5 - 5 * a, y=-5 - 8 * a + 10 * d)
        p.r("Cou", p=5 + 6 * a - 20 * d).r("Tete", p=4 + 14 * a - 26 * d + 3 * fr, r=13 - 16 * a - 8 * d, y=6 * a)
        r0, l0 = accompagne(p, "Torse", HD), accompagne(p, "Torse", HG)
        q = cles(u, (0, r0), (.10, (36, -54, 118)), (.22, (-22, -36, 194)), (.29, (-32, -33, 194)), (.355, (54, -28, 160)), (.42, (92, -17, 26)), (.62, (90, -17, 25)), (1, r0))
        B.bras(p, "_D", r0 * (1 - k) + q * k, (-.5, -.8, -.1))
        q = cles(u, (0, l0), (.10, (32, 44, 122)), (.22, (-4, 34, 176)), (.29, (-10, 33, 176)), (.355, (50, 26, 142)), (.42, (74, 17, 34)), (.62, (73, 17, 34)), (1, l0))
        B.bras(p, "_G", l0 * (1 - k) + q * k, (-.5, .8, -.1))
        p.r("Main_D", p=-26 * a - 52 * d).r("Doigts_D", p=8 - 36 * a + 44 * d).r("Main_G", p=-30 * a - 40 * d)
        e_ = cle(u, (.26, 0), (.40, 1), (.68, 1), (.88, 0), (1, 0))
        B.pied(p, "_G", 7 + 15 * e_, 2 * e_, 7 * bosse(u, .26, .32, .34, .40) + 5 * bosse(u, .68, .76, .80, .89))
        B.pied(p, "_D", -8, 2, 0, 30 * d + 10 * a, y=14)
        loques_(p, u, 4, -10 * a + 22 * bosse(u, .32, .42, .48, .72))

    def appel(p, u, t):
        """La grande main creve la terre, s'agrippe, et hisse le reste."""
        k = cle(u, (0, 0), (.16, .10), (.36, .22), (.72, .97), (.84, 1), (1, 1))      # part sortie
        a = bosse(u, .0, .02, .60, .90)
        l = 1 - doux(u, .52, .86)
        se = S(TAU * t * 8) * bosse(u, .10, .30, .55, .72)
        p.d("Bassin", x=-16 * l, z=-3.2 - 172 * (1 - k), y=2 * se).r("Bassin", p=24 * l, y=4 + 5 * se, r=-3)
        p.r("Ventre", p=2 + 10 * l, r=3 * se).r("Torse", p=4 + 18 * l, r=5 - 7 * se, y=-5 - 14 * l)
        s2 = bosse(u, .78, .84, .88, .98) * S(TAU * t * 7)
        p.r("Cou", p=5 - 24 * l).r("Tete", p=4 - 22 * l, r=13 + 16 * s2 + 8 * se, y=12 * s2)
        r0 = accompagne(p, "Torse", HD)
        m_ = cle(u, (0, 1), (.62, 1), (.86, 0), (1, 0))
        q = cles(u, (0, (30, -30, -58)), (.14, (28, -30, 26)), (.24, (38, -30, 23)), (.60, (38, -30, 23)), (.80, (22, -34, 50)), (1, r0))
        B.bras(p, "_D", r0 * (1 - m_) + q * m_, np.array((-.7, -.6, -.1)) * (1 - m_) + np.array((-.4, -.6, .7)) * m_, k=.995)
        p.mele("Main_D", m_ * .9, -170 + 100 * doux(u, .10, .24), -10, 0)
        p.r("Doigts_D", p=8 + 34 * bosse(u, .18, .25, .56, .70) - 24 * bosse(u, .02, .10, .15, .22))
        l0 = accompagne(p, "Torse", HG)
        m2 = cle(u, (0, 1), (.66, 1), (.90, 0), (1, 0))
        q = cles(u, (0, (20, 22, -60)), (.30, (16, 26, -34)), (.46, (26, 27, 13)), (.64, (26, 27, 13)), (1, l0))
        B.bras(p, "_G", l0 * (1 - m2) + q * m2, (-.55, .8, .1), k=.96)
        p.r("Main_G", p=-50 * m2)
        f = lambda a_, b_: 1 - doux(u, a_, b_)
        z = lambda q: -168 * (1 - k) * q
        B.pied(p, "_G", 7 - 14 * f(.50, .72), .5, z(1) + 16 * bosse(u, .56, .66, .68, .76), 30 * f(.5, .74))
        B.pied(p, "_D", -8 - 16 * f(.60, .84), 2, z(1) + 9 * bosse(u, .66, .75, .77, .86), 46 * f(.58, .86), y=14)
        loques_(p, u, 3, -18 * bosse(u, .30, .45, .60, .80))

    RD = tourne(unit(POD - EPD), unit((.62, -.78, -.03)))
    RT = eul(28, 62, -52)                                       # la tete finit sur la joue, le trou vers le ciel

    def mort(p, u, t):
        """Les fils cassent l'un apres l'autre : le long bras se detache, la tete roule, le buste s'affaisse sur des jambes en vrac."""
        s_ = bosse(u, .0, .06, .10, .24)
        k = cle(u, (.16, 0), (.52, 1), (1, 1))
        p.d("Bassin", x=-6 * s_, z=-3.2 + 2 * s_).r("Bassin", p=-5 * s_, y=4, r=-3).r("Ventre", p=2 - 7 * s_).r("Torse", p=4 - 13 * s_, r=5 - 8 * s_, y=-5 + 14 * s_)
        p.r("Cou", p=5 - 8 * s_).r("Tete", p=4 - 20 * s_ + 18 * bosse(u, .16, .26, .34, .5), r=13 + 12 * s_)
        l0, r0 = HG + np.array((10, 10, 26)) * s_, HD + np.array((8, -8, 24)) * s_
        B.bras(p, "_G", l0, (-.6, .8, -.2), "Torse")
        B.bras(p, "_D", r0, (-.7, -.6, -.1), "Torse")
        loques_(p, u, 3 * (1 - k), 8 * s_)
        # le bassin tombe assis, puis le buste bascule en avant
        z = cle(u, (.18, 0), (.30, -14), (.46, -70), (.50, -66), (.55, -70), (1, -70))
        p.d("Bassin", z=z, x=-6 * k)
        q = doux(u, .22, .50)
        p.r("Bassin", p=16 * q).r("Ventre", p=26 * doux(u, .30, .56)).r("Torse", p=31 * doux(u, .32, .60), y=-10 * q, r=9 * q)
        B.pied(p, "_G", 7 + 14 * q, .5 + 6 * q, 0, 0)
        B.pied(p, "_D", -8 - 10 * q, 2 + 8 * q, 0, 40 * q, y=14)
        for n, d in (("Cuisse_G", (.82, .56, -.06)), ("Jambe_G", (.70, -.70, .06)), ("Cuisse_D", (.30, -.94, -.08)), ("Jambe_D", (-.90, -.42, -.10))):
            vers_(p, n, d, q)
        local_(p, "Pied_G", q, 34, 0, 50)
        local_(p, "Pied_D", q, 58, 0, 0)
        vers_(p, "Bras_G", (.72, .62, -.30), doux(u, .34, .62))
        vers_(p, "Avbras_G", (.90, -.42, -.10), doux(u, .36, .64))
        tombe(p, "Bras_D", u, .10, .36, (16, -40, 9.5), RD, 5)
        if u > .10:
            m = min(1, (u - .10) / .26)
            vers_(p, "Avbras_D", (.98, .10, -.10), m)
            p.mele("Main_D", m, -86, -16, 24)
            p.r("Doigts_D", p=26 * m - 18 * bosse(u, .60, .64, .66, .72))
        tombe(p, "Tete", u, .27, .56, np.array((66, 2, 12.0)) - RT @ (C0 - (13, 0, 147)), RT, 7, .13)
        for n in ("EcharpeAv1", "EcharpeAv2"):
            vers_(p, n, (.97, .1, -.22), q)
        for n in ("EcharpeAr1", "EcharpeAr2"):
            vers_(p, n, (-.95, .1, -.30), q)
        vers_(p, "EcharpeDos", (-.75, .3, -.3), q)
        au_sol(p, ("EcharpeAv1", "EcharpeAv2", "EcharpeAr1", "EcharpeAr2", "EcharpeDos"), 1.5)
    clips = [Clip("Repos", 4.0, repos), Clip("Marche", Tm, marche, vitesse=vm), Clip("Course", Tc, course, vitesse=vc), Clip("Attaque", .9, attaque, False), Clip("Attaque2", 1.2, ecrase, False),
             Clip("Appel", 1.6, appel, False), Clip("Mort", 1.5, mort, False)]
    raideur(M_, O, W, clips, {"Pied_G": tuple(B.BO), "Pied_D": tuple(B.BO * (1, -1, 1))}, e)
    detache(M_, O, W, clips, 150, np.isin(e, ("P1", "P2", "P3")))
    dit_portee(O, clips[3:5], "Doigts_D", MD + (4, 0, -20))
    return "C_Decousu", M_, O, W, clips


VUES["decousu"] = dict(vues=((-90, 4), (-38, 34)), n=8, px=(290, 270), cadre=((14, 0, 82), 235))


# ================================================================== 2. Flecheur
@bete
def flecheur():
    M_ = Modele("C_Flecheur")
    e, t_ = etiquettes(M_), M_.C[:, 3]
    P = M_.P
    V = {k: np.array(q, float) for k, q in FLE.items()}
    EP, CO, PO, HA, GE, CH, C0, GR, AH, AB, CQ0, CQ1 = (V[k] for k in ("EP", "CO", "PO", "HA", "GE", "CH", "C0", "GR", "AH", "AB", "CQ0", "CQ1"))
    NK = (AH + AB) / 2
    NK[2] = GR[2] + 1.4
    O = Os()
    O("Racine", None, (0, 0, 0), (0, 0, 10), 1, "-")
    O("Bassin", "Racine", (0, 0, 82), (0, 0, 91), 11)
    O("Ventre", "Bassin", (0, 0, 94), (0, 0, 104), 9)
    O("Torse", "Ventre", (0, 0, 107), (-2, 0, 126), 13)
    O("Cou", "Torse", (3, 0, 131), (9, 0, 141), 5)
    O("Tete", "Cou", (10, 0, 143), (18, 0, 162), 10, "-")
    O.pair("Bras", "Torse", EP, CO, 6, "@")
    O.pair("Avbras", "Bras", CO, PO, 5, "@")
    O.pair("Main", "Avbras", PO, PO + (6, 0, -14), 4, "-")
    O("ArcH", "Main_G", GR + (2, 0, 13), AH, 3, "-")
    O("ArcB", "Main_G", GR + (1, 0, -12), AB, 3, "-")
    O("Corde", "Main_G", NK, NK + (6, 0, 0), 2, "-")
    O("Fleche", "Torse", NK, NK + (52, 0, 0), 2, "-")
    O.pair("Cuisse", "Bassin", HA, GE, 8, "%")
    O.pair("Jambe", "Cuisse", GE, CH, 6, "%")
    O.pair("Pied", "Jambe", CH, CH + (12, 0, -8), 5, "-")
    O("EcharpeDos", "Torse", (-14, 0, 124), (-19, 2, 98), 4, "-")
    O("EcharpeAv1", "Bassin", (10, 0, 91), (10.5, 0, 72), 4, "-")
    O("EcharpeAv2", "EcharpeAv1", (10.5, 0, 72), (11, 0, 52), 4, "-")
    O("EcharpeAr1", "Bassin", (-10, 0, 91), (-11, 0, 72), 4, "-")
    O("EcharpeAr2", "EcharpeAr1", (-11, 0, 72), (-12, 0, 50), 4, "-")
    grp(O, {"%": "JA", "@": "BR"})
    g = np.where(np.isin(e, ("BRG", "BRD", "JAG", "JAD")), e, "")
    W = poids(M_, O, g, net=2.8, lisse=5, petit=150)
    for a, b in {"TETE": "Tete", "AVG": "Main_G", "AVD": "Main_D", "PIG": "Pied_G", "PID": "Pied_D", "GORGE": "Torse", "LANT": "Main_G", "MOUL": "Corde", "P4": "Fleche"}.items():
        colle_a(O, W, np.where(e == a)[0], b)
    h_, b_ = doux(P[:, 2], GR[2] + 10, GR[2] + 34), doux(P[:, 2], GR[2] - 9, GR[2] - 32)
    k = e == "LANT"
    W[k, O.i("ArcH")], W[k, O.i("ArcB")], W[k, O.i("Main_G")] = h_[k], b_[k], (1 - h_ - b_)[k]
    k = e == "MOUL"
    for q, n in ((k & (P[:, 2] > GR[2] + 25), "ArcH"), (k & (P[:, 2] < GR[2] - 25), "ArcB")):
        colle_a(O, W, np.where(q)[0], n)
    tiges(W, O, np.where(e == "P1")[0], t_, "Torse", ["EcharpeDos"], (.05, .8))
    for a, c in (("P2", "Av"), ("P3", "Ar")):
        tiges(W, O, np.where(e == a)[0], t_, "Bassin", ["Echarpe" + c + "1", "Echarpe" + c + "2"], (0, .30, .80))
    W = quatre(W)
    B = Bipede(O, CH, CH * (1, 1, 0) + (9, 1.2, .3), CH * (1, 1, 0) + (-6, -.7, .3))
    D0 = np.array((6.4, 0, -15.0))                              # du poignet au bout des doigts de la main droite
    dq = unit(CQ1 - CQ0)
    RQ, TQ = tourne((1, 0, 0), -dq), CQ1 + dq * 16                # fleche rangee

    def arc_(p, qg, ang, tire=0.0, vd=(.5, .78, -.36), h=1.0, qd=None, dd=None, fl="corde", corps="Torse", vg=(-.3, .6, -.75)):
        """Main gauche a l'arc, main droite a la corde.  tire : cm de tirage ; h : 1, la main droite tient la corde ; qd, dd : ou elle va sinon ; fl : corde, main, carquois ou (melange, etat, etat)."""
        B.bras(p, "_G", qg, vg, corps)
        p.plat("Main_G", *ang)
        p.d("Corde", x=-tire).r("ArcH", p=-.42 * max(tire, -4)).r("ArcB", p=.42 * max(tire, -4))
        nk, Rb = p.point("Corde", NK), p.monde()[O.i("Main_G")][0]
        d = unit(Rb @ np.asarray(vd, float)) if tire > 8 else unit(vd)
        q = nk - d * 15.5
        if h < 1:
            q, d = q * h + np.asarray(qd, float) * (1 - h), unit(d * h + unit(np.asarray(dd, float)) * (1 - h))
        B.bras(p, "_D", q, (-.75, -.55, -.35))
        montre(p, "Main_D", D0, d)
        Rt, Tt = p.monde()[O.i("Torse")]
        bout = p.point("Main_D", PO * (1, -1, 1) + D0)
        E = {"corde": (nk, Rb), "main": (bout, tourne((1, 0, 0), unit(np.cross(d, (0, 1.0, .2)) + (0, 0, -.4)))), "carquois": (Tt + Rt @ (TQ - O.tete[O.i("Torse")]), Rt @ RQ)}
        if isinstance(fl, str):
            T, R = E[fl]
        else:
            (T0, R0), (T1, R1) = E[fl[1]], E[fl[2]]
            T, R = T0 * (1 - fl[0]) + T1 * fl[0], interp(quat(R0), quat(R1), fl[0])
        au_monde(p, "Fleche", T, R)

    def loques_(p, u, amp, vent=0, cyc=2):
        pagne(p, ("EcharpeAv1", "EcharpeAv2"), ("EcharpeAr1", "EcharpeAr2"), u, amp, cyc, vent)
        p.r("EcharpeDos", p=.8 * vent + amp * on(u, .2, cyc), y=.6 * amp * on(u, .45, cyc))
    GQ, GA = np.array((29, 19, 91.0)), (24, -14, 24)             # arc bas, pret

    def tronc(p, b=0.0, w=0.0):
        p.r("Bassin", y=-10, r=1.2 * w).r("Ventre", y=-8, p=3 + .6 * b).r("Torse", y=-12, p=7 + 1.4 * b, r=-1.2 * w)
        p.r("Cou", y=12, p=-2 - b)

    def repos(p, u, t):
        """A l'affut : l'arc bas, la corde a peine tendue, la capuche qui tourne par a-coups."""
        b, w = on(u, 0, 2), on(u, .02)
        y = cle(u, (.04, 0), (.09, 26), (.30, 24), (.35, 6), (.52, 6), (.57, -30), (.80, -28), (.86, 0), (1, 0))
        x = bosse(u, .40, .43, .46, .50)
        p.d("Bassin", z=-4.2 + .5 * b, y=1.2 * w)
        tronc(p, b, w)
        p.r("Tete", y=14 + y, p=4 + 1.2 * on(u, .3, 2) + 5 * x, r=5 * on(u, .15) - .22 * y)
        arc_(p, GQ + (0, .5 * w, .7 * b), (GA[0] + 1.5 * b, GA[1], GA[2]), 1.5 + 4 * x)
        B.pied(p, "_G", 9, 1)
        B.pied(p, "_D", -9, 3, y=18)
        loques_(p, u, 1.6, 0, 2)
    vm, Tm, vc, Tc = 95.0, 1.0, 300.0, 17 / 30

    def marche(p, u, t):
        """Pas de rodeur : genoux plies, buste tenu, la tete avance par saccades."""
        c_, w = C(TAU * u), C(TAU * (u - .30))
        c2 = C(2 * TAU * (u - .32))
        p.d("Bassin", y=2.0 * w, z=-8.0 + 1.2 * c2).r("Bassin", y=-7 * c_ - 6, r=-2.6 * w, p=2)
        p.r("Ventre", y=5 * c_ - 5, p=5, r=1.2 * w).r("Torse", y=6 * c_ - 14, p=10 + 1.5 * on(u, .1, 2), r=2 * w)
        p.r("Cou", y=14, p=-6 + 3 * on(u, .05, 2)).r("Tete", y=12 - 4 * c_, p=-2 + 4 * on(u, -.1, 2), r=5 * C(TAU * (u - .45)))
        arc_(p, GQ + (1.5 * c_, 0, 1.6 * on(u, .1, 2)), (GA[0] + 2 * on(u, .2, 2), GA[1] + 2 * c_, GA[2]), 2)
        for c, d in (("_G", 0), ("_D", .5)):
            x, z, r = foulee(u - d, .62, vm * .62 * Tm, 11, talon=40, avant=-8)
            B.pied(p, c, x + 1, -1, z, r, y=6)
        loques_(p, u, 4, 5, 2)

    def course(p, u, t):
        c_, w = C(TAU * u), C(TAU * (u - .18))
        c2 = C(2 * TAU * (u - .59))
        p.d("Bassin", z=-9 + 3.2 * c2, y=1.2 * w).r("Bassin", p=13 + 1.5 * c2, y=-10 * c_ - 4, r=-3 * w)
        p.r("Ventre", p=8, y=7 * c_ - 4).r("Torse", p=13 - 2 * c2, y=12 * c_ - 10, r=3 * w)
        p.r("Cou", p=-12, y=8).r("Tete", p=-15 + 3 * C(2 * TAU * (u - .72)), y=8 - 6 * c_, r=5 * C(TAU * (u - .4)))
        arc_(p, np.array((31, 20, 93.0)) + (3 * c_, 1.5 * on(u, .2), 2.4 * c2), (34 + 4 * on(u, .1, 2), -20 + 5 * c_, 46), 1.5)
        for c, d in (("_G", 0), ("_D", .5)):
            x, z, r = foulee(u - d, .34, vc * .34 * Tc, 21, talon=58, avant=-10)
            B.pied(p, c, x + 4, -2.5, z, r)
        loques_(p, u, 6, 34, 2)

    def tir(p, u, t):
        """Il leve l'arc, tire jusqu'a la joue ; la corde part a 40 %, il puise la fleche suivante dans le carquois."""
        a = cle(u, (0, 0), (.17, 1), (.58, 1), (.90, 0), (1, 0))
        ti = cle(u, (0, 1.5), (.12, 2), (.31, 30), (.395, 33), (.424, -4), (.455, 2.5), (.49, -1), (.53, 0), (1, 1.5))
        rc = bosse(u, .395, .43, .45, .60)                      # recul
        h = cle(u, (0, 1), (.400, 1), (.43, 0), (.76, 0), (.90, 1), (1, 1))
        q_ = cle(u, (.44, 0), (.60, 1), (.66, 1), (.80, 0), (1, 0))      # main au carquois
        b = 0
        p.d("Bassin", z=-4.2 - 2.5 * a, x=2 * a - 3 * rc)
        p.r("Bassin", y=-10 - 16 * a, p=0).r("Ventre", y=-8 - 6 * a, p=3 - 4 * a - 3 * rc).r("Torse", y=-12 - 18 * a - 8 * q_, p=7 - 10 * a - 4 * rc, r=3 * a)
        p.r("Cou", y=12 + 14 * a, p=-2 + 3 * a).r("Tete", y=14 + 25 * a - 12 * q_, p=4 - 5 * a + 4 * q_, r=9 * a * (1 - q_))
        R, T = p.monde()[O.i("Torse")]
        g0 = T + R @ (GQ - O.tete[O.i("Torse")])
        gq = g0 * (1 - a) + np.array((52 + 3 * rc, 9, 124 - 2 * rc)) * a
        ang = (GA[0] * (1 - a) + 1 * a + 10 * rc, GA[1] * (1 - a), GA[2] * (1 - a) + 7 * a)
        v0, v1 = np.array((.5, .78, -.36)), np.array((1.0, .06, .02))
        vd = unit(v0 * (1 - a) + v1 * a)
        car = T + R @ (CQ1 + dq * 15 + (2, 0, 4) - O.tete[O.i("Torse")])
        joue = p.monde()[O.i("Bras_D")][1] + (13 - 5 * rc, -9 - 3 * rc, 5)
        qd = joue * (1 - q_) + (car + (4, -4, 13)) * q_
        dd = unit(np.array((1, .1, .1)) * (1 - q_) + np.array((-.35, .15, -.9)) * q_)
        if u < .400:
            fl = "corde"
        elif u < .435:
            fl = "corde"
        elif u < .60:
            fl = "carquois"
        elif u < .68:
            fl = (doux(u, .62, .68), "carquois", "main")
        else:
            fl = (doux(u, .74, .90), "main", "corde")
        arc_(p, gq, ang, ti, vd, h, qd, dd, fl, None, (-.2, .5, -.85))
        if .400 <= u < .435:                                    # le trait part
            nk = p.point("Corde", NK)
            au_monde(p, "Fleche", nk + (70, 0, 0), p.monde()[O.i("Main_G")][0])
        e_ = cle(u, (.04, 0), (.17, 1), (.70, 1), (.92, 0), (1, 0))
        B.pied(p, "_G", 9 + 7 * e_, 1 - 3 * e_, 5 * bosse(u, .04, .10, .12, .18) + 4 * bosse(u, .72, .80, .84, .92))
        B.pied(p, "_D", -9 - 5 * e_, 3, 0, 8 * e_, y=18 + 26 * e_)
        loques_(p, u, 2.5, 4 * a + 9 * rc)

    def appel(p, u, t):
        """La corne de l'arc perce la terre, puis la capuche ; il monte tout droit, comme tire par un fil."""
        k = cle(u, (0, 0), (.14, .16), (.24, .20), (.66, 1.02), (.76, 1), (1, 1))
        l = 1 - doux(u, .40, .80)
        se = S(TAU * t * 9) * bosse(u, .04, .20, .52, .70)
        s2 = S(TAU * t * 8) * bosse(u, .74, .80, .84, .95)
        p.d("Bassin", z=-4.2 - 176 * (1 - k), y=1.4 * se)
        tronc(p)
        p.r("Bassin", p=-6 * l, r=2 * se).r("Torse", p=-10 * l - 4 * s2, r=-3 * se)
        p.r("Tete", y=14 + 20 * s2, p=4 + 34 * l, r=6 * se)
        R, T = p.monde()[O.i("Torse")]
        g0 = T + R @ (GQ - O.tete[O.i("Torse")])
        gq = g0 * (1 - l) + (T + np.array((20, 20, 64))) * l
        arc_(p, gq, (GA[0] * (1 - l) + 4 * se, GA[1] * (1 - l), GA[2] * (1 - l) + 6 * l), 1.5, corps=None)
        z = -172 * (1 - k)
        B.pied(p, "_G", 9 - 9 * l, 1 - 4 * l, z + 8 * bosse(u, .52, .60, .62, .72), 48 * l)
        B.pied(p, "_D", -9 + 5 * l, 3 - 6 * l, z + 6 * bosse(u, .60, .68, .70, .80), 48 * l, y=18 * (1 - l))
        loques_(p, u, 3 * (1 - l) + 1, -16 * bosse(u, .24, .40, .52, .74))
    RA = eul(4, 34, 86)                                          # l'arc a plat par terre
    RT = eul(-20, -40, 62)

    def mort(p, u, t):
        """La main qui tient l'arc se decoud, le corps s'assoit, tombe a la renverse, la capuche roule."""
        s_ = bosse(u, .0, .06, .10, .24)
        q = doux(u, .20, .50)
        b2 = doux(u, .30, .62)
        p.d("Bassin", z=cle(u, (0, -4.2), (.08, -3), (.18, -8), (.42, -70), (.46, -66), (.52, -71), (1, -71)), x=-4 * s_ - 14 * q)
        tronc(p)
        p.r("Bassin", p=-7 * s_ - 26 * q - 44 * b2, r=-8 * q).r("Ventre", p=-6 * s_ - 9 * b2).r("Torse", p=-14 * s_ - 3 * b2 + 6 * bosse(u, .62, .68, .70, .78), y=10 * s_ + 14 * q)
        p.r("Tete", y=14, p=4 - 18 * s_ + 16 * bosse(u, .14, .24, .3, .4))
        arc_(p, GQ + (6 * s_, 4 * s_, 16 * s_), GA, 1.5 * (1 - doux(u, .1, .2)))
        B.pied(p, "_G", 9 + 22 * q, 1 + 4 * q, 2 * q, -20 * q)
        B.pied(p, "_D", -9 + 26 * q, 3 + 8 * q, 2 * q, -16 * q, y=18)
        for n, d in (("Cuisse_G", (.90, .30, .28)), ("Jambe_G", (.88, .30, -.42)), ("Cuisse_D", (.60, -.72, .30)), ("Jambe_D", (.62, .55, -.50))):
            vers_(p, n, d, b2)
        local_(p, "Pied_G", b2, 30, 0, 26)
        local_(p, "Pied_D", b2, 40, 0, 20)
        vers_(p, "Bras_D", (-.35, -.90, -.12), b2)
        vers_(p, "Avbras_D", (.50, -.85, -.06), b2)
        vers_(p, "Bras_G", (-.20, .95, -.12), b2)
        vers_(p, "Avbras_G", (.72, .68, -.05), b2)
        local_(p, "Main_D", b2, -50, 0, 0)
        tombe(p, "Main_G", u, .08, .34, (44, 30, 3.4), RA, 6, .12)
        tombe(p, "Fleche", u, .08, .30, (38, -16, 1.4), eul(0, -52, 0), 7, .10)
        tombe(p, "Tete", u, .26, .56, np.array((-76, -4, 18.5)) - RT @ (C0 - (10, 0, 143)), RT, 6, .13)
        loques_(p, u, 3 * (1 - q), 8 * s_)
        for n, d in (("EcharpeAv1", (.95, .1, .05)), ("EcharpeAv2", (.95, .1, -.25)), ("EcharpeAr1", (.9, -.3, -.1)), ("EcharpeAr2", (.9, -.3, -.05)), ("EcharpeDos", (-.6, .7, -.35))):
            vers_(p, n, d, q)
        au_sol(p, ("EcharpeAv1", "EcharpeAv2", "EcharpeAr1", "EcharpeAr2", "EcharpeDos"), 1.5)
    clips = [Clip("Repos", 4.4, repos), Clip("Marche", Tm, marche, vitesse=vm), Clip("Course", Tc, course, vitesse=vc), Clip("Attaque", 1.2, tir, False), Clip("Appel", 1.5, appel, False), Clip("Mort", 1.5, mort, False)]
    raideur(M_, O, W, clips, {"Pied_G": tuple(B.BO), "Pied_D": tuple(B.BO * (1, -1, 1))}, e)
    detache(M_, O, W, clips, 150, np.isin(e, ("P1", "P2", "P3", "P4", "LANT", "MOUL")))
    return "C_Flecheur", M_, O, W, clips


VUES["flecheur"] = dict(vues=((-90, 4), (-38, 34)), n=8, px=(290, 270), cadre=((14, 0, 82), 235))


# ================================================================== Betail : un seul jeu d'os et de clips, mis a la mesure de chaque bete
LAI = dict(B0=(-26, 0, 64), B1=(-38, 0, 66), V0=(-12, 0, 63), V1=(4, 0, 62), T0=(8, 0, 64), T1=(26, 0, 66), N0=(28, 0, 66), N1=(39, 0, 77), H0=(48, 0, 88), H1=(72, 0, 72), M0=(51, 0, 81), M1=(68, 0, 67),
           O0=(47, 8.5, 89), O1=(40, 23, 81), Q0=(-43, 0, 72), Q1=(-50, 0, 62), Q2=(-52, 0, 50), EP=(22, 8, 57), CO=(14, 10, 41), CA=(19, 10, 21.5), BO=(18, 10, 7), SB=(25, 10, 0), SA=(15, 10, 0),
           HA=(-30, 8, 57), GE=(-21, 10.5, 40), JR=(-38, 10.5, 24), CH=(-33, 10.5, 7), PB=(-26, 10.5, 0), PA=(-36, 10.5, 0), LC=(43, 0, 60))
COR = dict(B0=(-44, 0, 106), B1=(-64, 0, 110), V0=(-22, 0, 104), V1=(4, 0, 103), T0=(12, 0, 106), T1=(40, 0, 110), N0=(48, 0, 106), N1=(64, 0, 108), H0=(80, 0, 111), H1=(122, 0, 80), M0=(83, 0, 99), M1=(114, 0, 74),
           O0=(79, 14, 113), O1=(70, 36, 104), Q0=(-68, 0, 116), Q1=(-77, 0, 94), Q2=(-79, 0, 58), EP=(34, 15, 92), CO=(21, 18, 66), CA=(29, 18, 35), BO=(27, 18, 11.5), SB=(38, 18, 0), SA=(22, 18, 0),
           HA=(-52, 14, 94), GE=(-36, 18, 66), JR=(-64, 17.5, 40), CH=(-55, 17.5, 11.5), PB=(-44, 17.5, 0), PA=(-60, 17.5, 0))
FOU = dict(B0=(-24, 0, 47), B1=(-36, 0, 48), V0=(-10, 0, 47), V1=(4, 0, 47), T0=(8, 0, 48), T1=(24, 0, 50), N0=(27, 0, 48), N1=(36, 0, 48), H0=(43, 0, 48), H1=(76, 0, 33), M0=(46, 0, 41), M1=(70, 0, 28),
           O0=(43, 9, 56), O1=(37, 17, 68), Q0=(-40, 0, 53), Q1=(-47, 0, 45), Q2=(-49, 0, 35), EP=(19, 9, 40), CO=(12, 11, 28), CA=(17, 11, 15), BO=(16, 11, 5.5), SB=(21.5, 11, 0), SA=(13.5, 11, 0),
           HA=(-27, 9, 41), GE=(-18, 11, 28), JR=(-32, 11, 16.5), CH=(-28, 11, 5.5), PB=(-22, 11, 0), PA=(-31, 11, 0))


CAQ = dict(HA=(-1, 5, 20.5), GE=(4, 6, 14.8), JR=(-3.8, 6, 9.2), CH=(0, 6, 1.9), PB=(4, 6, 0), PA=(-2, 6, 0))


LEV = dict(EP=(9, 3.8, 16), CO=(6.4, 4.4, 10.7), CA=(8, 4.4, 4.6), BO=(8.4, 4.4, 1.8), SB=(11, 4.4, 0), SA=(7.2, 4.4, 0), HA=(-9, 4.6, 17), GE=(-3, 6.4, 11), JR=(-15, 6, 4.6), CH=(-6.5, 6, 1.7), PB=(-3, 6, 0), PA=(-14, 6, 0),
           OA=(12.6, 2.4, 32.3), OB=(6.5, 5.2, 39.5), OC=(-1.5, 7.6, 46.5))


TIS = [((14, 6.5, 24), (27, 19, 45), (44, 31, 0)), ((7, 8, 24), (12, 27, 48), (17, 45, 0)), ((-1, 8, 24.5), (-7, 27, 48), (-14, 45, 0)), ((-7, 6, 26), (-22, 22, 47), (-41, 35, 0))]      # Tisserelle : hanche, genou, pointe, cote gauche


NOC = dict(EP=(6, 8, 133), CO=(-5, 25, 137), PO=(17, 44, 139), J1=(16, 63, 139), T1=(5, 80, 133), J2=(1, 59, 137), T2=(-21, 71, 129), J3=(-9, 47, 135), T3=(-35, 49, 126), PA=(-28, 6, 121), OA=(16, 4.4, 140), OB=(8, 14.5, 157))      # Nocturin : epaule, coude, poignet, trois doigts (jointure, bout), patte, oreille
TPD = dict(EP=(1, 31, 90), CO=(-3, 45, 66), PO=(13, 46, 45), HA=(0, 13, 42), GE=(6, 16, 25), CH=(-3, 17, 9), HO=(-27, 0, 72))      # Taupard


RAV = dict(EP=(-2, 58, 328), CO=(-14, 100, 248), PO=(34, 104, 178), ep=(26, 34, 288), co=(54, 60, 246), po=(86, 30, 250), HA=(0, 26, 196), GE=(16, 32, 108), CH=(-8, 34, 20), GR=(48, -118, 166), AI0=(92.5, -124.1, 2.1), AI1=(-38.5, -106.1, 484.1))      # Ravaudeur ; ep, co, po : petits bras ; AI0, AI1 : pointe et tete de l'aiguille, GR : la prise


TETR = np.array((13.0, 0, -13))                                # Ravaudeur : la tete est modelee droite, puis avancee


def betail(nom, D, s, demi, tm, tc, um=(.62, 9), uc=(.28, 14), extra=None, dur={}, soft=None, repos_=5.6, dT=.0, tete0=(4, 0), lourd=1.0, broute=(8, 3.0), lache=(), gite=None):
    """s : taille (1 = 85 cm au garrot) ; demi : demi-largeur du corps couche ; tm, tc : durees du pas et du galop ; um, uc : (part d'appui, lever du sabot)."""
    M_ = Modele(nom)
    e, t_ = etiquettes(M_), M_.C[:, 3]
    P = M_.P
    V = {k: np.array(q, float) for k, q in D.items()}
    O = Os()
    O("Racine", None, (0, 0, 0), (0, 0, 10), 1, "-")
    O("Bassin", "Racine", V["B0"], V["B1"], 15 * s)
    O("Ventre", "Bassin", V["V0"], V["V1"], 16 * s)
    O("Torse", "Ventre", V["T0"], V["T1"], 16 * s)
    O("Cou1", "Torse", V["N0"], V["N1"], 12 * s)
    O("Cou2", "Cou1", V["N1"], V["H0"], 10 * s)
    O("Tete", "Cou2", V["H0"], V["H1"], 8 * s)
    O("Machoire", "Tete", V["M0"], V["M1"], 4, "-")
    O.pair("Oreille", "Tete", V["O0"], V["O1"], 3, "-")
    O("Queue1", "Bassin", V["Q0"], V["Q1"], 4, "QUEUE|")
    O("Queue2", "Queue1", V["Q1"], V["Q2"], 3, "QUEUE")
    O.pair("Bras", "Torse", V["EP"], V["CO"], 8 * s, "@|")
    O.pair("Avbras", "Bras", V["CO"], V["CA"], 5 * s, "@")
    O.pair("Carpe", "Avbras", V["CA"], V["BO"], 3.4 * s, "@")
    O.pair("Patte", "Carpe", V["BO"], V["SB"] + (0, 0, 2), 4 * s, "@")
    O.pair("Cuisse", "Bassin", V["HA"], V["GE"], 10 * s, "%|")
    O.pair("Jambe", "Cuisse", V["GE"], V["JR"], 5 * s, "%")
    O.pair("Metat", "Jambe", V["JR"], V["CH"], 3.4 * s, "%")
    O.pair("Pied", "Metat", V["CH"], V["PB"] + (0, 0, 2), 4 * s, "%")
    if extra:
        extra(O, V)
    grp(O, {"@": "BR", "%": "JA"})
    inv, comp = M_.soude()
    nb = np.bincount(comp)
    chair = comp == int(np.argmax(nb))
    g = np.where(np.isin(e, ("BRG", "BRD", "JAG", "JAD", "QUEUE")), e, "")
    W = poids(M_, O, g, net=2.6, lisse=5, petit=260)
    bride(M_, O, W, ("Cuisse_G", "Cuisse_D"), lambda P: np.where(e == "", np.clip((V["HA"][2] + 2 - P[:, 2]) / (16 * s), 0, 1) * np.clip((np.abs(P[:, 1]) - 2 * s) / (6 * s), 0, 1), 1))
    bride(M_, O, W, ("Bras_G", "Bras_D"), lambda P: np.where(e == "", np.clip((V["EP"][2] + 4 - P[:, 2]) / (16 * s), 0, 1) * np.clip((np.abs(P[:, 1]) - 2 * s) / (6 * s), 0, 1), 1))
    dur = {"TETE": "Tete", "MACH": "Machoire", "ORG": "Oreille_G", "ORD": "Oreille_D", **dur}
    spec = np.isin(e, tuple(dur) + tuple(lache) + ("QUEUE",))
    pattes = np.isin(e, ("BRG", "BRD", "JAG", "JAD")) & (nb[comp] > 260)
    recolle(M_, W, 260, spec, chair | pattes)
    for a, b in dur.items():
        colle_a(O, W, np.where(e == a)[0], b)
    if soft:
        soft(M_, O, W, e, t_, chair)
    W = quatre(W)
    AR = Trois(O, V["PB"], V["CH"], V["JR"], .45, .42 / s, arriere=tuple(V["PA"]))
    AV = Trois(O, V["SB"], V["BO"], V["CA"], .42, 1.7 / s, ("Bras", "Avbras", "Carpe", "Patte"), .75, -1, tuple(V["SA"]))
    t1, t2 = tete0
    vm, vc = 90.0, 330.0
    mou = [n for n in O.nom if n.startswith(("Crin", "Herbes", "Barbe", "Cloche"))]
    MU = V["H1"] + (0, 0, V["M1"][2] - V["H1"][2] - 2 * s)

    def pend_(p, u, a, cyc=1, vent=0.0):
        for i, n in enumerate(mou):
            k = .45 if n.startswith("Herbes") else 1
            p.mele(n, .82, k * vent + k * a * on(u, .11 + .23 * i, cyc), 0, .8 * k * a * on(u, .38 + .23 * i, cyc))

    def queue(p, u, a, b=0.0, cyc=2, ph=0.0):
        p.r("Queue1", p=b + .4 * a * on(u, ph + .1, cyc), y=a * on(u, ph, cyc)).r("Queue2", p=.6 * b, y=1.4 * a * on(u, ph - .12, cyc))

    def oreilles(p, a, y=0.0):
        for c, k in (("_G", 1), ("_D", -1)):
            p.r("Oreille" + c, r=k * a, y=k * y)

    def bas(p, k, br):
        """La tete au sol : le garrot plonge, le cou descend jusqu'a ce que le mufle touche."""
        p.d("Bassin", z=-(2 + broute[1]) * s * k).r("Bassin", p=.45 * broute[0] * k).r("Torse", p=broute[0] * k)
        p.r("Cou1", p=br * .62 * k).r("Cou2", p=br * .38 * k)
    AN = [40.0]

    def regle(br):
        def f(p, u, t):
            bas(p, 1, br)
            p.plat("Tete", 34)
        return pose_a(O, Clip("x", 1, f, False), 0).point("Tete", MU)[2]
    a_, b_ = 0.0, 150.0
    for _ in range(18):
        m = (a_ + b_) / 2
        a_, b_ = (m, b_) if regle(m) > 1.2 * s else (a_, m)
    AN[0] = (a_ + b_) / 2
    log(nom, "cou qui broute", round(AN[0], 1), "mufle", round(regle(AN[0]), 1))

    def repos(p, u, t):
        """Elle broute, arrache, mache ; une fois par cycle elle releve la tete et ecoute."""
        k = 1 - cle(u, (0, 0), (.50, 0), (.60, 1), (.86, 1), (.98, 0), (1, 0))
        b = on(u, 0, 3)
        ar = sum(bosse(u, x, x + .018, x + .026, x + .055) for x in (.09, .20, .32, .43))      # coups de dents
        mac = (.5 + .5 * S(TAU * t * 2.6)) * (.35 + .65 * (1 - k)) * (1 - .8 * ar)
        lat = cle(u, (0, -7), (.12, -7), (.18, 5), (.30, 6), (.37, -2), (.48, -4), (.62, 0), (.68, 24), (.75, 22), (.80, -14), (.86, -10), (.95, -7), (1, -7))
        bas(p, k, AN[0] - 9 * ar)
        p.d("Bassin", z=.4 * s * b - 1.0 * s, y=.9 * s * on(u)).r("Bassin", r=1.4 * on(u)).r("Ventre", p=-.5 * b, r=-.8 * on(u))
        p.r("Cou1", y=.30 * lat, p=-1.0 * (1 - k) * b).r("Cou2", y=.25 * lat)
        p.mele("Tete", 1, 34 * k + (t1 + 2 * b) * (1 - k) - 7 * ar * k, lat, 4 * ar * k - .12 * lat)
        p.r("Machoire", p=2 + 9 * mac, y=4 * mac * S(TAU * t * 1.3))
        fl = lambda x: bosse(u, x, x + .012, x + .020, x + .045)
        oreilles(p, 6 * (1 - k))
        p.r("Oreille_G", r=-34 * (fl(.05) + fl(.27) + fl(.66)), y=20 * fl(.27)).r("Oreille_D", r=34 * (fl(.14) + fl(.38) + fl(.70) + fl(.76)), y=-20 * fl(.38))
        fo = bosse(u, .20, .24, .28, .33) + bosse(u, .40, .43, .46, .50) + bosse(u, .70, .73, .77, .82)
        queue(p, u, 3 + 26 * fo, 0, 8 if fo else 2)
        pend_(p, u, 2.5, 3)
        h = bosse(u, .52, .56, .60, .64)
        AR.pose(p, G=dict(dx=2 * s), D=dict(dx=-4 * s))
        AV.pose(p, G=dict(dx=6 * s * k + 1 * s, dy=1.5 * s * k, dz=3 * s * h), D=dict(dx=-5 * s * k - 1 * s, dy=1.5 * s * k))

    def marche(p, u, t):
        du, h = um
        L_ = vm * du * tm
        w, c_ = on(u, .02), C(TAU * u)
        p.d("Bassin", y=1.3 * s * w * lourd, z=(-3.0 + 1.0 * C(2 * TAU * (u - .32))) * s).r("Bassin", r=2.6 * w * lourd, y=-3.4 * c_, p=1.0 * on(u, .2, 2))
        p.r("Ventre", y=2.6 * C(TAU * (u - .06)), r=-1.2 * w).r("Torse", r=-2.4 * on(u, -.18), y=3 * C(TAU * (u - .2)), p=1.2 * on(u, .02, 2))
        p.r("Cou1", p=8 + dT + 3.4 * on(u, .02, 2), y=-2 * C(TAU * (u - .2))).r("Cou2", p=4 + 2.2 * on(u, -.05, 2))
        p.mele("Tete", .85, t1 + 2 + 3.0 * on(u, .30, 2), -1.5 * C(TAU * (u - .25)), 1.8 * w)
        p.r("Machoire", p=2 + 1.2 * on(u, .1, 2))
        oreilles(p, 5 * on(u, .1, 2), 5 * on(u, .3, 2))
        queue(p, u, 8, 3)
        pend_(p, u, 9, 2, 4)
        for c, d in (("_G", 0), ("_D", .5)):
            x, z, r = foulee(u - d, du, L_, h * s, talon=36, avant=-9)
            AR.pied(p, c, 1 * s + x, -1.5 * s, z, r)
            x, z, r = foulee(u - d - .24, du, L_, h * s, talon=30, avant=-8)
            p.d("Bras" + c, x=.07 * x, z=.10 * z)
            AV.pied(p, c, -3 * s + x, -1.5 * s, z, r)

    def course(p, u, t):
        """Galop : l'arriere chasse, l'avant recoit, un temps de suspension membres ramasses."""
        du, h = uc
        L_ = vc * du * tc
        f = C(TAU * (u - .33))                                  # +1 : corps etendu, -1 : ramasse
        z_ = C(TAU * (u - .90))
        p.d("Bassin", z=(-5.0 + 4.6 * z_) * s, x=1.8 * f * s).r("Bassin", p=-3 + 7 * f + 5 * C(TAU * (u - .63)), r=1.5 * on(u, .05))
        p.r("Ventre", p=4 - 6 * f).r("Torse", p=3 - 6 * f - 2 * C(TAU * (u - .63)))
        p.r("Cou1", p=13 + dT + 6 * f).r("Cou2", p=5 + 4 * f)
        p.mele("Tete", .85, t1 + 3 - 4 * f, 0, 1.5 * on(u, .1)).r("Machoire", p=5 + 4 * on(u, .3))
        oreilles(p, -14 - 10 * z_, 30)
        queue(p, u, 7, -30 + 12 * on(u, .2), 1)
        pend_(p, u, 14, 1, 22)
        for c, a, b in (("_G", .0, .42), ("_D", .11, .53)):
            x, z, r = foulee(u - a, du, L_, h * s, talon=44, avant=-9)
            AR.pied(p, c, 5 * s + x, -2.5 * s, z, r)
            x, z, r = foulee(u - b, du, L_, h * 1.1 * s, talon=38, avant=-8)
            p.d("Bras" + c, x=.09 * x, z=.12 * z)
            AV.pied(p, c, -4 * s + x, -2.5 * s, z, r)

    def mort(p, u, t):
        """Un sursaut, les genoux cedent, elle roule sur le flanc ; la patte du dessus se detend une derniere fois."""
        s_ = bosse(u, .0, .08, .12, .24)
        g_ = bosse(u, .12, .30, .36, .52)
        a = cle(u, (.26, 0), (.42, .35), (.62, 1), (1, 1))
        n = cle(u, (.36, 0), (.70, 1), (.75, .92), (.81, 1), (1, 1))
        reb = bosse(u, .60, .66, .68, .76)
        fr = bosse(u, .80, .84, .87, .95) * S(TAU * t * 7)
        zf = V["B0"][2] - demi
        p.d("Bassin", x=(-3 * s_ + 4 * a) * s, y=-9 * s * a, z=(2.5 * s_ - 11 * g_ + 2.5 * reb) * s - zf * a).r("Bassin", p=-3 * s_ + 7 * g_, r=-3 * s_ + 84 * a - 5 * reb)
        p.r("Ventre", p=5 * g_ - 2 * a).r("Torse", p=9 * g_ - 3 * a, y=-3 * a)
        kk = -.35 if gite else 1
        p.r("Cou1", p=-16 * s_ + (14 + dT) * g_ + 8 * a, y=-10 * n * kk).r("Cou2", p=-12 * s_ + 6 * g_, y=-8 * n * kk + 4 * reb)
        p.r("Tete", p=-10 * s_ + 4 * a - 8 * g_, y=-4 * n + t2 * n, r=-9 * s_)
        if gite:                                                # cornes larges : la tete se pose sur la gorge, pas sur la tempe
            p.mele("Tete", n, *gite)
        p.r("Machoire", p=2 + 20 * bosse(u, .02, .10, .22, .36) + 9 * n)
        oreilles(p, -20 * s_)
        queue(p, u, 2 * fr, 6 * a)
        for n_ in mou:
            p.mele(n_, .75, 6 * s_, 0, 78 * a)
        k = 1 - a
        if k > 0:
            AR.pose(p, G=dict(dx=2 * s), D=dict(dx=-4 * s))
            AV.pose(p, G=dict(dx=-2 * s, pitch=28 * g_), D=dict(dx=3 * s, pitch=42 * g_))
        m = doux(a, .12, .95)
        for q, (x, r) in {"Cuisse_G": (-14, -9), "Jambe_G": (22, 0), "Metat_G": (-16, 0), "Pied_G": (30, 0), "Cuisse_D": (14, 5), "Jambe_D": (4, 0), "Metat_D": (-6, 0), "Pied_D": (28, 0),
                          "Bras_G": (-22, -7), "Avbras_G": (12, 0), "Carpe_G": (32, 0), "Patte_G": (28, 0), "Bras_D": (8, 4), "Avbras_D": (22, 0), "Carpe_D": (20, 0), "Patte_D": (24, 0)}.items():
            i = O.i(q)
            p.L[i] = interp(quat(p.L[i]), quat(eul(x + (9 * fr if q in ("Cuisse_G", "Bras_G") else 0), 0, r)), float(m))
            p._m = None
        au_sol(p, ["Queue1", "Queue2"] + mou, 2.5 * s)
        au_sol(p, [q + c for c in ("_G", "_D") for q in ("Cuisse", "Jambe", "Metat", "Pied", "Bras", "Avbras", "Carpe", "Patte")], 3.2 * s - 45 * s * (1 - doux(a, .15, .95)))
    clips = [Clip("Repos", repos_, repos), Clip("Marche", tm, marche, vitesse=vm), Clip("Course", tc, course, vitesse=vc), Clip("Mort", 1.4 if s < 1.3 else 1.6, mort, False)]
    fondu(O, clips[-1], ("Bras", "Avbras", "Carpe", "Patte", "Cuisse", "Jambe", "Metat", "Pied"), 34)
    raideur(M_, O, W, clips, {"Pied_G": tuple(V["PB"]), "Patte_G": tuple(V["SB"])}, e)
    detache(M_, O, W, clips, 260, spec)
    return nom, M_, O, W, clips


@bete
def lainier():
    def extra(O, V):
        O("Cloche", "Cou1", V["LC"] + (0, 0, 5), V["LC"] - (0, 0, 9), 3, "-")
    return betail("C_Lainier", LAI, 1.0, 20.0, 26 / 30, 13 / 30, extra=extra, dur={"LANT": "Cloche"})


@bete
def cornebrousse():
    def extra(O, V):
        O.pair("HerbesA", "Torse", (24, 9, 134), (20, 24, 122), 6, "-")
        O("HerbesB", "Cou2", (72, 0, 125), (82, 0, 132), 6, "-")
        O("Bout", "Tete", (74, 42, 117), (74, 42, 97), 4, "-")

    def soft(M_, O, W, e, t_, chair):
        plantes(M_, O, W, np.isin(e, ("P1", "P2")), chair, t_, lambda q: "HerbesA_G" if q[1] > 0 else "HerbesA_D", .75)
        plantes(M_, O, W, e == "P3", chair, t_, lambda q: "HerbesB", .6)
        colle_a(O, W, np.where(e == "P4")[0], "Bout")
    return betail("C_Cornebrousse", COR, 1.6, 27.0, 1.2, 18 / 30, (.64, 8), (.27, 13), extra, {}, soft, 6.0, 4, (10, 0), 1.35, (7, 3.0), ("P1", "P2", "P3", "P4"), (-2, -24, 7))


VUES["cornebrousse"] = dict(vues=((-90, 5), (-38, 34)), n=8, px=(290, 230), cadre=((14, 0, 72), 290))
VUES["lainier"] = dict(vues=((-90, 5), (-38, 34)), n=8, px=(290, 230), cadre=((8, 0, 46), 190))


# ================================================================== 5. Caquet
@bete
def caquet():
    M_ = Modele("C_Caquet")
    e = etiquettes(M_)
    P = M_.P
    V = {k: np.array(q, float) for k, q in CAQ.items()}
    O = Os()
    O("Racine", None, (0, 0, 0), (0, 0, 10), 1, "-")
    O("Corps", "Racine", (0, 0, 23), (-7, 0, 26), 9)
    O("Cou1", "Corps", (9, 0, 29), (12.5, 0, 35.5), 5)
    O("Cou2", "Cou1", (12.5, 0, 35.5), (14, 0, 41), 4)
    O("Tete", "Cou2", (14, 0, 41.5), (24, 0, 42.5), 4)
    O("Bec", "Tete", (18, 0, 42), (23, 0, 40.5), 2, "-")
    O.pair("Aile", "Corps", (6.5, 7.5, 30), (-10, 9, 26), 3, "-")
    O("Queue1", "Corps", (-12, 0, 30), (-28, 0, 37), 3, "-")
    O("Queue2", "Queue1", (-28, 0, 37), (-50, 0, 36), 3, "-")
    O.pair("Cuisse", "Corps", V["HA"], V["GE"], 5, "%|")
    O.pair("Jambe", "Cuisse", V["GE"], V["JR"], 2.4, "%")
    O.pair("Metat", "Jambe", V["JR"], V["CH"], 1.8, "%")
    O.pair("Pied", "Metat", V["CH"], (6, 6, .8), 2, "%")
    grp(O, {"%": "JA"})
    inv, comp = M_.soude()
    nb = np.bincount(comp)
    chair = comp == int(np.argmax(nb))
    g = np.where(np.isin(e, ("JAG", "JAD")), e, "")
    W = poids(M_, O, g, net=2.6, lisse=4, petit=20)
    bride(M_, O, W, ("Cuisse_G", "Cuisse_D"), lambda P: np.where(e == "", np.clip((22 - P[:, 2]) / 5, 0, 1) * np.clip((np.abs(P[:, 1]) - 1) / 3, 0, 1), 1), petit=20)
    dur = {"TETE": "Tete", "MACH": "Bec", "AIG": "Aile_G", "AID": "Aile_D"}
    os4 = np.isin(e, ("JAG", "JAD")) & ~chair
    plume = (nb[comp] <= 12)
    recolle(M_, W, 13, ~plume, chair)
    zc = (np.bincount(comp, P[:, 2]) / np.maximum(nb, 1))[comp]      # chaque morceau de patte a son os
    for c, n in (("JAG", "_G"), ("JAD", "_D")):
        k = (e == c) & os4 & ~plume
        for a, b, q in ((-9, 3.0, "Pied"), (3.0, 8.7, "Metat"), (8.7, 99, "Jambe")):
            colle_a(O, W, np.where(k & (zc >= a) & (zc < b))[0], q + n)
    for a, b in dur.items():
        colle_a(O, W, np.where(e == a)[0], b)
    k = e == "QUEUE"
    q2 = doux(-P[:, 0], 22, 36)
    W[k] = 0
    W[k, O.i("Queue1")], W[k, O.i("Queue2")] = (1 - q2)[k], q2[k]
    colle_a(O, W, np.where(e == "P1")[0], "Queue1")
    W = quatre(W)
    PT = Trois(O, V["PB"], V["CH"], V["JR"], 1.3, 1.5, arriere=tuple(V["PA"]))
    vm, vc, tm, tc = 90.0, 330.0, 14 / 30, 8 / 30
    BEC = (24.6, 0, 40.6)

    def cou(p, x=0.0, z=0.0, y=0.0, tete=0.0, r=0.0):
        """Tete tenue : x avance, z monte, le regard reste a plat."""
        p.r("Cou1", p=5.0 * x - 2.2 * z, y=y * .3).r("Cou2", p=-1.5 * x - 1.0 * z, y=y * .3)
        p.mele("Tete", 1, tete, y, r)

    def bas(p, k, br):
        p.r("Corps", p=36 * k).d("Corps", z=-1.6 * k, x=-2.0 * k)
        p.r("Cou1", p=.5 * br * k).r("Cou2", p=.5 * br * k)

    def regle(br):
        def f(p, u, t):
            bas(p, 1, br)
            p.plat("Tete", 58)
        return pose_a(O, Clip("x", 1, f, False), 0).point("Tete", BEC)[2]
    a_, b_ = 0.0, 170.0
    for _ in range(18):
        m = (a_ + b_) / 2
        a_, b_ = (m, b_) if regle(m) > .4 else (a_, m)
    BR = (a_ + b_) / 2
    log("Caquet picore a", round(BR, 1), "bec", round(regle(BR), 1))

    def queue(p, a, y=0.0):
        p.r("Queue1", p=-a, y=y).r("Queue2", p=-.5 * a, y=.6 * y)

    def ailes(p, a, b=0.0):
        """a : ouvertes sur le cote ; b : battement."""
        for c, k in (("_G", 1), ("_D", -1)):
            p.r("Aile" + c, y=-k * 62 * a, r=k * (14 * a + b), p=4 * a)

    def repos(p, u, t):
        """Elle picore par saccades, se redresse, jette un oeil de cote, gratte la terre."""
        h = cle(u, (0, 0), (.40, 0), (.45, 1), (.93, 1), (.985, 0), (1, 0))      # tete haute
        pic = sum(bosse(u, x, x + .014, x + .020, x + .042) for x in (.035, .085, .135, .235, .285, .345))
        y = cle(u, (.45, 0), (.475, 42), (.55, 42), (.565, -38), (.64, -36), (.655, 12), (.70, 0), (.88, 0), (.895, 24), (.93, 20), (1, 0))
        gr = bosse(u, .69, .71, .86, .885)
        pas_ = cle(u, (0, 0), (.17, 0), (.20, 1), (.37, 1), (.41, 0), (1, 0))
        k = 1 - h
        bas(p, k * (.88 + .12 * pic), BR * (.80 + .20 * pic) * (1 if k > 0 else 0))
        p.d("Corps", z=-.6 + .25 * on(u, 0, 4) - .8 * gr, y=.5 * on(u) - 1.6 * gr).r("Corps", p=9 * gr, y=6 * pas_ * k, r=-4 * gr)
        p.r("Cou1", y=.3 * y - 10 * k * pas_).r("Cou2", y=.3 * y)
        p.mele("Tete", 1, 58 * k * (.75 + .25 * pic) + h * (4 + 22 * gr + 3 * on(u, .1, 4)), y - 14 * k * pas_, .15 * y)
        p.r("Bec", p=9 * bosse(u, .49, .50, .505, .52) + 9 * bosse(u, .60, .61, .615, .63) + 6 * k * (1 - pic))
        queue(p, -14 * k + 3 * on(u, .1, 4) + 5 * pic, 4 * on(u, 0, 2))
        ailes(p, .05 + .05 * gr, 2 * on(u, .2, 4))
        s_ = gr * C(TAU * t * 2.2)
        PT.pose(p, G=dict(dx=1.5), D=dict(dx=-1.5 + gr * (1 - 5.5 * s_), dz=gr * (2.2 + 2.0 * S(TAU * t * 2.2)), pitch=gr * (18 - 22 * s_)))

    def marche(p, u, t):
        L_, du = vm * .60 * tm, .60
        v2 = (2 * u + .10) % 1.0                                # la tete se fige dans l'air, puis rattrape le corps
        x = 1 - 2 * v2 / .62 if v2 < .62 else -1 + 2 * doux(v2, .62, 1.0)
        w = on(u, .02)
        p.d("Corps", z=-2.0 + .7 * C(2 * TAU * (u - .30)), y=.9 * w).r("Corps", r=4 * w, y=-5 * C(TAU * u), p=2 + 2 * on(u, .1, 2))
        cou(p, 2.6 * x, -.8 * abs(x), 0, 4)
        queue(p, 4 * on(u, .05, 2), 7 * on(u, .1))
        ailes(p, .03)
        for c, d in (("_G", 0), ("_D", .5)):
            a, z, r = foulee(u - d, du, L_, 5.0, talon=52, avant=-10)
            PT.pied(p, c, a, -1.6, z, r)

    def course(p, u, t):
        """Cou tendu, ailes a demi ouvertes, les doigts qui claquent."""
        du = .28
        L_ = vc * du * tc
        w = on(u, .02)
        p.d("Corps", z=-1.2 + 1.5 * C(2 * TAU * (u - .58)), y=.5 * w).r("Corps", p=17 + 3 * on(u, .1, 2), r=7 * w, y=-6 * C(TAU * u))
        p.r("Cou1", p=22 + 4 * on(u, .2, 2)).r("Cou2", p=4)
        p.mele("Tete", 1, 2 + 5 * on(u, .3, 2), 0, -3 * w).r("Bec", p=12)
        queue(p, 14 + 7 * on(u, .1, 2), 9 * on(u, .1))
        ailes(p, .42, 12 + 12 * on(u, .1, 2))
        for c, d in (("_G", 0), ("_D", .5)):
            a, z, r = foulee(u - d, du, L_, 8.0, talon=62, avant=-12)
            PT.pied(p, c, a + 2, -2.4, z, r)

    def mort(p, u, t):
        """Un bond, trois battements, elle bascule sur le flanc ; les pattes se raidissent."""
        sa = bosse(u, .02, .16, .18, .36)
        a = cle(u, (.16, 0), (.42, 1), (.47, .94), (.52, 1), (1, 1))
        b = bosse(u, .02, .08, .46, .66)
        fr = bosse(u, .60, .66, .72, .86) * S(TAU * t * 11)
        p.d("Corps", z=9 * sa - 12.4 * a, y=-3 * a).r("Corps", r=92 * a, p=-14 * sa + 4 * a, y=16 * a)
        p.r("Cou1", p=-16 * sa + 26 * a, y=-7 * a).r("Cou2", p=10 * a, y=-6 * a).r("Tete", p=14 * a + 3 * fr, y=2 * a).r("Bec", p=20 * bosse(u, .04, .12, .5, .7) + 8 * a)
        queue(p, 12 * sa + 3 * fr, 5 * a)
        bat = S(TAU * t * 6.5)
        ailes(p, .75 * b + .28 * a, b * 34 * bat + 3 * fr)
        PT.pose(p, G=dict(dx=1.5, dz=6 * sa), D=dict(dx=-1.5, dz=6 * sa))
        k = doux(a, .2, 1)
        for q, x in (("Cuisse_G", -14), ("Jambe_G", 14), ("Metat_G", -10), ("Pied_G", 46), ("Cuisse_D", 10), ("Jambe_D", 6), ("Metat_D", -4), ("Pied_D", 40)):
            local_(p, q, k, x + (6 * fr if q == "Cuisse_G" else 0), 0, 0)
        au_sol(p, ("Queue1", "Queue2", "Aile_G", "Aile_D", "Cuisse_D", "Jambe_D", "Metat_D", "Cuisse_G", "Jambe_G", "Metat_G", "Cou1", "Cou2"), 2.4 - 14 * (1 - doux(a, .2, .95)))
    clips = [Clip("Repos", 5.0, repos), Clip("Marche", tm, marche, vitesse=vm), Clip("Course", tc, course, vitesse=vc), Clip("Mort", 1.2, mort, False)]
    fondu(O, clips[-1], ("Cuisse", "Jambe", "Metat", "Pied"), 34)
    raideur(M_, O, W, clips, {"Pied_G": tuple(V["PB"]), "Pied_D": tuple(V["PB"] * (1, -1, 1))}, e)
    detache(M_, O, W, clips, 60, ~plume)
    return "C_Caquet", M_, O, W, clips


VUES["caquet"] = dict(vues=((-90, 5), (-38, 34)), n=8, px=(290, 230), cadre=((-8, 0, 25), 98))


# ================================================================== 6. Fouisson
@bete
def fouisson():
    return betail("C_Fouisson", FOU, .80, 18.0, 22 / 30, 12 / 30, (.62, 8), (.28, 13), None, {}, None, 5.0, 0, (0, 0), 1.0, (9, 4.0))


VUES["fouisson"] = dict(vues=((-90, 5), (-38, 34)), n=8, px=(290, 230), cadre=((14, 0, 34), 175))


# ================================================================== 7. Levraut
@bete
def levraut():
    M_ = Modele("C_Levraut")
    e, t_ = etiquettes(M_), M_.C[:, 3]
    P = M_.P
    V = {k: np.array(q, float) for k, q in LEV.items()}
    O = Os()
    O("Racine", None, (0, 0, 0), (0, 0, 10), 1, "-")
    O("Bassin", "Racine", (-9, 0, 18.5), (-15, 0, 19), 8)
    O("Ventre", "Bassin", (-4, 0, 19), (0, 0, 18.5), 7)
    O("Torse", "Ventre", (2, 0, 18.5), (8, 0, 18.5), 6.5)
    O("Cou", "Torse", (9.5, 0, 21), (12.5, 0, 26), 4)
    O("Tete", "Cou", (13, 0, 27.5), (21, 0, 28), 4)
    O.pair("OreilleA", "Tete", V["OA"], V["OB"], 2, "-")
    O.pair("OreilleB", "OreilleA", V["OB"], V["OC"], 2, "-")
    O("Queue", "Bassin", (-17, 0, 20.5), (-21, 0, 22), 3)
    O.pair("Bras", "Torse", V["EP"], V["CO"], 3, "@|")
    O.pair("Avbras", "Bras", V["CO"], V["CA"], 1.8, "@")
    O.pair("Carpe", "Avbras", V["CA"], V["BO"], 1.5, "@")
    O.pair("Patte", "Carpe", V["BO"], V["SB"] + (0, 0, 1), 1.5, "@")
    O.pair("Cuisse", "Bassin", V["HA"], V["GE"], 5, "%|")
    O.pair("Jambe", "Cuisse", V["GE"], V["JR"], 2.4, "%")
    O.pair("Metat", "Jambe", V["JR"], V["CH"], 1.8, "%")
    O.pair("Pied", "Metat", V["CH"], V["PB"] + (0, 0, 1), 1.8, "%")
    grp(O, {"@": "BR", "%": "JA"})
    inv, comp = M_.soude()
    nb = np.bincount(comp)
    chair = comp == int(np.argmax(nb))
    g = np.where(np.isin(e, ("BRG", "BRD", "JAG", "JAD")), e, "")
    W = poids(M_, O, g, net=2.6, lisse=4, petit=20)
    recolle(M_, W, 20, ~(nb[comp] <= 12) | np.isin(e, ("TETE", "ORG", "ORD")), chair)
    colle_a(O, W, np.where(e == "TETE")[0], "Tete")
    colle_a(O, W, np.where(e == "QUEUE")[0], "Queue")
    for a, c in (("ORG", "_G"), ("ORD", "_D")):
        tiges(W, O, np.where(e == a)[0], t_, "Tete", ["OreilleA" + c, "OreilleB" + c], (0, .22, .78))
    W = quatre(W)
    AR = Courte(O, V["PB"], V["CH"], V["JR"], .7, .0, kp=.62, arriere=tuple(V["PA"]))
    AV = Courte(O, V["SB"], V["BO"], V["CA"], 1.0, 4.0, ("Bras", "Avbras", "Carpe", "Patte"), .75, -1, tuple(V["SA"]))

    def oreilles(p, a=0.0, y=0.0, g_=0.0, d_=0.0):
        """a : couchees en arriere ; y : ecartees ; g_, d_ : chacune pivote."""
        for c, k, q in (("_G", 1, g_), ("_D", -1, d_)):
            p.r("OreilleA" + c, p=-a, r=-k * y, y=k * q).r("OreilleB" + c, p=-.45 * a, r=-.5 * k * y, y=.6 * k * q)

    def repos(p, u, t):
        """Tapi, le flanc qui bat ; il se dresse d'un coup, ecoute, retombe."""
        d = cle(u, (0, 0), (.44, 0), (.485, 1.06), (.51, 1), (.74, 1), (.79, -.05), (.82, 0), (1, 0))
        b = on(u, 0, 9)
        mu = S(TAU * t * 6.5) * (bosse(u, .06, .08, .20, .22) + bosse(u, .30, .32, .40, .42) + bosse(u, .86, .88, .95, .97))      # le nez qui fremit
        y = cle(u, (.0, 0), (.22, 0), (.24, 14), (.40, 14), (.43, 0), (.54, 0), (.56, 30), (.63, 30), (.65, -26), (.72, -24), (.76, 0), (1, 0))
        p.d("Bassin", z=-1.6 * (1 - d) + 3.2 * d, x=-3.0 * d).r("Bassin", p=-52 * d + .8 * b)
        p.r("Ventre", p=-9 * d - .8 * b).r("Torse", p=-6 * d + .5 * b)
        p.r("Cou", p=20 * d - 8 * (1 - d) + 2.0 * mu, y=.4 * y)
        p.mele("Tete", 1, 4 * (1 - d) - 2 * d + 2.2 * mu, y, .15 * y)
        a = 34 * (1 - d) * (1 - bosse(u, .23, .25, .40, .43)) - 16 * d
        fl = lambda x: bosse(u, x, x + .010, x + .016, x + .036)
        oreilles(p, a, 4 - 6 * d, 26 * (fl(.10) + fl(.34)) + 34 * bosse(u, .54, .56, .63, .66), 26 * (fl(.17) + fl(.90)) + 34 * bosse(u, .63, .65, .72, .75))
        p.r("Queue", p=-20 * d + 12 * (fl(.28) + fl(.47)))
        AR.pose(p, G=dict(dx=1), D=dict(dx=-1))
        AV.pose(p, G=dict(dx=1.0 - 4 * d, dz=17 * d, pitch=62 * d, pm=-30 * d), D=dict(dx=-1.0 - 3 * d, dz=15.5 * d, pitch=66 * d, pm=-30 * d))
    vm, vc, tm, tc = 90.0, 520.0, 18 / 30, 12 / 30

    def marche(p, u, t):
        """Petits bonds : l'avant tate, l'arriere rejoint d'un coup de reins."""
        du = .50
        L_ = vm * du * tm
        f = C(TAU * (u - .62))                                  # +1 : arriere en l'air
        p.d("Bassin", z=-.8 + 2.6 * f, x=.6 * on(u, .3)).r("Bassin", p=-3 + 12 * C(TAU * (u - .60)))
        p.r("Ventre", p=5 * on(u, .2)).r("Torse", p=4 - 9 * C(TAU * (u - .55)))
        p.r("Cou", p=-4 - 5 * C(TAU * (u - .60))).mele("Tete", .9, 5 + 3 * on(u, .1))
        oreilles(p, 14 + 10 * on(u, .25), 3)
        p.r("Queue", p=10 * on(u, .3))
        for c, a, b in (("_G", .0, .45), ("_D", .03, .56)):
            x, z, r = foulee(u - a, du, L_, 5.0, talon=46, avant=-8)
            AR.pied(p, c, 2 + x, -.6, z, r)
            x, z, r = foulee(u - b, du, L_, 3.6, talon=34, avant=-8)
            p.d("Bras" + c, x=.06 * x, z=.12 * z)
            AV.pied(p, c, -.5 + x, -.6, z, r)

    def course(p, u, t):
        """Bonds de lievre : detente, vol etendu, l'avant touche, l'arriere passe devant lui."""
        du = .15
        L_ = vc * du * tc
        f = C(TAU * (u - .32))                                  # +1 etendu, -1 ramasse
        z_ = 5.0 * bosse(u, .06, .28, .34, .52) + 2.6 * bosse(u, .56, .74, .80, .98)
        p.d("Bassin", z=-.8 + 1.5 * z_, x=1.0 * f).r("Bassin", p=-8 + 13 * f + 11 * C(TAU * (u - .52)))
        p.r("Ventre", p=8 - 17 * f).r("Torse", p=7 - 15 * f)
        p.r("Cou", p=10 + 4 * f).mele("Tete", .9, 3 + 4 * C(TAU * (u - .5)))
        oreilles(p, 52 + 9 * on(u, .55), 2)
        p.r("Queue", p=-22 + 14 * on(u, .3))
        for c, a, b in (("_G", .0, .46), ("_D", .035, .55)):
            x, z, r = foulee(u - a, du, L_, 5.0, talon=44, avant=-6)
            AR.pied(p, c, 7.5 + x, 1.0, z, r)
            x, z, r = foulee(u - b, du, L_, 5.0, talon=38, avant=-8)
            p.d("Bras" + c, x=.10 * x, z=.14 * z)
            AV.pied(p, c, .5 + x, -1.0, z, r)

    def mort(p, u, t):
        """Un dernier bond, tordu ; il retombe sur le flanc, une patte file encore."""
        sa = bosse(u, .0, .17, .20, .40)
        a = cle(u, (.14, 0), (.42, 1), (.47, .93), (.53, 1), (1, 1))
        fr = bosse(u, .56, .62, .70, .84) * S(TAU * t * 9)
        p.d("Bassin", z=10 * sa - 11.2 * a - 1.6 * (1 - a), y=-3 * a, x=2 * sa).r("Bassin", r=88 * a, p=-18 * sa + 4 * a, y=10 * a)
        p.r("Ventre", p=-12 * sa + 5 * a).r("Torse", p=-10 * sa + 6 * a, y=4 * a).r("Cou", p=-14 * sa + 6 * a, y=3 * a).r("Tete", p=-10 * sa + 8 * a, y=2 * a)
        oreilles(p, 30 * sa + 26 * a, 3 - 5 * a, 0, 20 * a)
        p.r("Queue", p=12 * fr)
        AR.pose(p, G=dict(dx=1, dz=8 * sa), D=dict(dx=-1, dz=8 * sa))
        AV.pose(p, G=dict(dx=1, dz=9 * sa), D=dict(dx=-1, dz=9 * sa))
        k = doux(a, .15, 1)
        for q, x in (("Cuisse_G", 34), ("Jambe_G", -30), ("Metat_G", 26), ("Pied_G", 20), ("Cuisse_D", 14), ("Jambe_D", -10), ("Metat_D", 12), ("Pied_D", 24), ("Bras_G", -28), ("Avbras_G", 18), ("Carpe_G", 14), ("Patte_G", 24), ("Bras_D", 4), ("Avbras_D", 14), ("Carpe_D", 12), ("Patte_D", 24)):
            local_(p, q, k, x + (11 * fr if q == "Cuisse_G" else 0), 0, 0)
        au_sol(p, ["OreilleA_D", "OreilleB_D", "OreilleA_G", "OreilleB_G"] + [q + c for c in ("_D", "_G") for q in ("Cuisse", "Jambe", "Metat", "Pied", "Bras", "Avbras", "Carpe", "Patte")], 1.8 - 14 * (1 - doux(a, .15, .95)))
    clips = [Clip("Repos", 5.4, repos), Clip("Marche", tm, marche, vitesse=vm), Clip("Course", tc, course, vitesse=vc), Clip("Mort", 1.1, mort, False)]
    fondu(O, clips[-1], ("Bras", "Avbras", "Carpe", "Patte", "Cuisse", "Jambe", "Metat", "Pied", "Oreille"), 34)
    raideur(M_, O, W, clips, {"Pied_G": tuple(V["PB"]), "Patte_G": tuple(V["SB"])}, e)
    detache(M_, O, W, clips, 20, np.isin(e, ("ORG", "ORD")))
    return "C_Levraut", M_, O, W, clips


VUES["levraut"] = dict(vues=((-90, 5), (-38, 34)), n=8, px=(290, 230), cadre=((0, 0, 28), 96))


# ================================================================== 8. Tisserelle
@bete
def tisserelle():
    M_ = Modele("C_Tisserelle")
    e, t_ = etiquettes(M_), M_.C[:, 3]
    P = M_.P
    O = Os()
    O("Racine", None, (0, 0, 0), (0, 0, 10), 1, "-")
    O("Corps", "Racine", (6, 0, 25), (18, 0, 26), 12)
    O("Pelote", "Corps", (-7, 0, 28), (-36, 0, 37), 18, "-")
    O("Queue1", "Pelote", (-40, 2, 31), (-48, 3, 14), 3, "-")
    O("Queue2", "Queue1", (-48, 3, 14), (-60, -4, 1.4), 3, "-")
    O("Queue3", "Queue2", (-60, -4, 1.4), (-77, -3, 1), 3, "-")
    for s, c in ((1, "_G"), (-1, "_D")):
        O("Lame" + c, "Corps", (21, s * 4.8, 23.6), (42, -s * 1.2, 9.5), 3, "-")
        O("Palpe" + c, "Corps", (17, s * 6.5, 23), (31, s * 10, 21), 3, "-")
    for c, k in (("G", 1), ("D", -1)):
        for i, q in enumerate(TIS):
            h, g_, b = (np.array(x, float) * (1, k, 1) for x in q)
            O("Femur%d_%s" % (i, c), "Corps", h, g_, 4, "-")
            O("Aiguille%d_%s" % (i, c), "Femur%d_%s" % (i, c), g_, b, 3, "-")
    W = np.zeros((len(P), len(O.nom)))
    colle_a(O, W, np.where(np.isin(e, ("", "TETE")))[0], "Corps")
    colle_a(O, W, np.where(e == "AILES")[0], "Pelote")
    for a, b in (("BA", "Lame_G"), ("BB", "Lame_D"), ("BRG", "Palpe_G"), ("BRD", "Palpe_D")):
        colle_a(O, W, np.where(e == a)[0], b)
    tiges(W, O, np.where(e == "QUEUE")[0], t_, "Pelote", ("Queue1", "Queue2", "Queue3"), (0, .16, .5, .85))
    for j_ in range(8):
        n = "%d_%s" % (j_ % 4, "GD"[j_ // 4])
        k = e == "P%d" % (j_ + 1)
        a, b = dist_seg(P, O.tete[O.i("Femur" + n)], O.bout[O.i("Femur" + n)]), dist_seg(P, O.bout[O.i("Aiguille" + n)], O.tete[O.i("Aiguille" + n)] + unit(O.tete[O.i("Aiguille" + n)] - O.bout[O.i("Aiguille" + n)]) * 12)
        _, comp = M_.soude()
        for c in np.unique(comp[k]):
            q = (comp == c) & k
            W[q] = 0
            W[q, O.i(("Femur" if a[q].mean() < b[q].mean() - .3 else "Aiguille") + n)] = 1
    _, comp = M_.soude()
    AI = [n for n in O.nom if n.startswith("Aiguille")]
    for c in np.unique(comp[e == "ECH"]):                       # le fil : un bout dans le chas, l'autre dans la pelote
        q = np.where(comp == c)[0]
        r = P[q[np.argmin(t_[q])]]
        d = [np.linalg.norm(r - (O.tete[O.i(n)] + unit(O.tete[O.i(n)] - O.bout[O.i(n)]) * 7)) for n in AI]
        f = np.clip(t_[q], 0, 1)
        f = f * f * (3 - 2 * f)
        W[q] = 0
        W[q, O.i(AI[int(np.argmin(d))])] = 1 - f
        W[q, O.i("Pelote")] = f
    W = quatre(W)
    I3 = np.eye(3)

    def patte(p, i, c, R, d=(0, 0, 0), serre=0, but=None):
        k = 1 if c == "G" else -1
        h, g_, b = (np.array(x, float) * (1, k, 1) for x in TIS[i])
        n = "%d_%s" % (i, c)
        deh = unit(np.array((b[0] - h[0], b[1] - h[1], 0)))
        q = R @ (b - np.array((b[0], b[1], 0)) * serre) + np.asarray(d, float) if but is None else np.asarray(but, float)
        p.ik2("Femur" + n, "Aiguille" + n, q, R @ (deh * .45 + (0, 0, 1.0)), bout=b)

    def ciseaux(p, k):
        """k > 0 : ouverts."""
        p.r("Lame_G", y=26 * k, p=-4 * k).r("Lame_D", y=-26 * k, p=-4 * k)

    def fil(p, u, a, cyc=1):
        p.r("Queue1", p=.5 * a * on(u, 0, cyc), y=.6 * a * on(u, .1, cyc)).r("Queue2", y=a * on(u, -.05, cyc)).r("Queue3", y=1.3 * a * on(u, -.2, cyc))
        au_sol(p, ("Queue1", "Queue2", "Queue3"), 1.2)

    def repos(p, u, t):
        """Elle tricote : les deux aiguilles de devant se croisent et cliquettent sous les ciseaux, la pelote tressaille a chaque maille."""
        b = on(u, 0, 2)
        k = cle(u, (.06, 0), (.13, 1), (.62, 1), (.70, 0), (1, 0))
        m_ = t * 3.0 * TAU
        cl = k * S(m_)
        p.d("Corps", z=-1.0 + .9 * b + 2.5 * k, y=.8 * on(u), x=-3 * k).r("Corps", r=1.2 * on(u, .1), p=.8 * b - 9 * k, y=2 * on(u, .3))
        p.r("Pelote", p=-3 * b + 2.2 * k * abs(S(m_ / 2)), y=3 * on(u, .2), r=5 * cl)
        ciseaux(p, .10 + .06 * b + .9 * (bosse(u, .74, .76, .765, .785) + bosse(u, .80, .82, .825, .845)) + .25 * k * max(0, S(m_ * .5)))
        for s, c in ((1, "_G"), (-1, "_D")):
            p.r("Palpe" + c, p=5 * on(u, .2 * s, 5) - 8 * k, y=s * (6 * k * C(m_ + s) - 4 * k))
        for i in range(4):
            for c, s in (("G", 0), ("D", .5)):
                q = 0 if i == 0 else bosse((u + s + i * .23) % 1, .40, .43, .44, .47)
                patte(p, i, c, I3, (0, 0, 6 * q))
                if i == 0 and k > .001:
                    z = 1 if c == "G" else -1
                    a = np.array(TIS[0][2], float) * (1, z, 1)
                    d = np.array((44 + 3.0 * C(m_ + z * .8), -z * (3 + 2.5 * S(m_)), 17 + z * 2.2 * S(m_)))
                    patte(p, 0, c, I3, but=a * (1 - k) + d * k + np.array((0, 0, 10)) * bosse(k, 0, .4, .6, 1))
        fil(p, u, 4)
    vm, vc, tm, tc = 140.0, 420.0, 11 / 30, 8 / 30

    def pas(v, T, duty, h, z, amp):
        L_ = v * duty * T

        def f(p, u, t):
            p.d("Corps", z=z + 1.2 * amp * C(2 * TAU * (u - .1)), y=1.0 * amp * on(u)).r("Corps", r=2.0 * amp * on(u, .1), p=1.5 * amp * on(u, .1, 2) + 2 * amp, y=2.5 * amp * on(u, .25))
            p.r("Pelote", y=-5 * amp * on(u, .15), p=-2.5 * amp * on(u, 0, 2) - 3 * amp, r=-3 * amp * on(u, .05))
            ciseaux(p, .15 * amp + .10 * on(u, .2, 2))
            for s, c in ((1, "_G"), (-1, "_D")):
                p.r("Palpe" + c, p=10 * on(u, .25 * s, 2) - 6, y=-3 * s)
            for i in range(4):
                for c, s in (("G", .5), ("D", 0)):
                    x, dz, r = foulee(u - (s + .5 * (i % 2) + .05 * i), duty, L_, h, talon=0, avant=0)
                    patte(p, i, c, I3, (x, -2.5 * (dz / h) * (1 if c == "G" else -1), dz))
            fil(p, u, 5 * amp)
        return f

    def attaque(p, u, t):
        """Elle se cabre, les quatre aiguilles de devant levees, et les plante l'une apres l'autre ; les ciseaux suivent.  Contact a 41 %."""
        a = cle(u, (0, 0), (.22, 1), (.30, 1.03), (.41, 0), (1, 0))
        d = cle(u, (0, 0), (.30, 0), (.41, 1), (.60, .92), (.90, 0), (1, 0))
        tr = 1.4 * S(TAU * t * 11) * bosse(u, .41, .43, .46, .60)
        p.d("Corps", x=-9 * a + 17 * d, z=9 * a - 5 * d + tr).r("Corps", p=-30 * a + 10 * d)
        p.r("Pelote", p=22 * a - 12 * d + 2 * tr, r=3 * tr)
        ciseaux(p, 1.25 * bosse(u, .10, .26, .43, .485) + .9 * bosse(u, .50, .55, .57, .61) + .08)
        for s, c in ((1, "_G"), (-1, "_D")):
            p.r("Palpe" + c, p=-34 * a + 6 * d, y=16 * s * a)
        for c, s in (("G", 1), ("D", -1)):
            for i in range(4):
                b = np.array(TIS[i][2], float) * (1, s, 1)
                if i == 0:
                    dl = .0 if c == "D" else .035
                    q = cles(u, (0, b), (.12, b + (4, 2 * s, 22)), (.22, (44, 25 * s, 72)), (.30, (42, 27 * s, 76)), (.41 + dl, (86, 9 * s, 1)), (.62, (86, 9 * s, 1)), (.76, (64, 24 * s, 13)), (.92, b), (1, b))
                    patte(p, 0, c, I3, but=q)
                elif i == 1:
                    q = cles(u, (0, b), (.12, b + (4, 0, 12)), (.24, (38, 42 * s, 44)), (.31, (38, 42 * s, 46)), (.43, (56, 33 * s, 1)), (.64, (56, 33 * s, 1)), (.78, (34, 42 * s, 9)), (.94, b), (1, b))
                    patte(p, 1, c, I3, but=q)
                else:
                    patte(p, i, c, I3, (3 * d, 0, 0))
        fil(p, u, 4, 2)

    def bond(p, u, t):
        """Elle se tasse, saute pattes groupees, retombe les huit pointes ensemble."""
        a = cle(u, (0, 0), (.20, 1), (.26, 0), (1, 0))
        v_ = bosse(u, .24, .44, .50, .70)
        z = 58 * max(0, 1 - ((u - .47) / .23) ** 2)
        d = cle(u, (.68, 0), (.73, 1), (.82, .8), (1, 0))
        p.d("Corps", z=-9 * a + z - 10 * d, x=-5 * a + 6 * v_).r("Corps", p=6 * a - 16 * bosse(u, .24, .32, .40, .52) + 12 * bosse(u, .48, .60, .66, .76))
        p.r("Pelote", p=-8 * a + 14 * bosse(u, .26, .36, .44, .60) - 14 * d)
        ciseaux(p, .1 + .8 * v_)
        for c, s in (("G", 1), ("D", -1)):
            for i in range(4):
                g_ = bosse(u, .27, .40, .48, .67)
                patte(p, i, c, I3, ((14 - 5 * i) * g_, 0, z * .96 + 5 * g_), serre=.30 * g_ + .06 * a - .06 * d)
        fil(p, u, 4)
        p.r("Queue1", p=-34 * v_)
        au_sol(p, ("Queue1", "Queue2", "Queue3"), 1.2)

    def appel(p, u, t):
        """La pelote perce la terre, tremble, et les aiguilles se deplient une a une."""
        k = cle(u, (0, 0), (.24, .62), (.34, .60), (.62, .82), (.86, 1.04), (.94, 1), (1, 1))
        tr = S(TAU * t * 9) * bosse(u, .16, .24, .40, .56)
        rl = 1 - doux(u, .10, .60)
        p.d("Corps", z=-70 * (1 - k), x=3 * tr).r("Corps", p=52 * rl, y=5 * tr, r=4 * tr)
        p.r("Pelote", p=-30 * rl, r=8 * tr)
        ciseaux(p, .1 + .9 * bosse(u, .84, .87, .885, .92) + .9 * bosse(u, .93, .95, .955, .985))
        for s, c in ((1, "_G"), (-1, "_D")):
            p.r("Palpe" + c, p=-20 * (1 - doux(u, .6, .9)))
        m = p.monde()[O.i("Corps")]
        for c, s in (("G", 1), ("D", -1)):
            for i in range(4):
                a_ = .26 + .055 * (3 - i) + (.03 if c == "D" else 0)
                b = np.array(TIS[i][2], float) * (1, s, 1)
                r0 = m[1] + m[0] @ (np.array((b[0] * .25, 7 * s, 78)) - O.tete[O.i("Corps")])      # repliees au-dessus du dos
                q = cles(u, (0, r0), (a_, r0), (a_ + .10, b * (1.12, 1.12, 1) + (0, 0, 46)), (a_ + .18, b), (1, b))
                if u < a_:
                    q = r0
                patte(p, i, c, I3, but=q)
        fil(p, u, 3)

    def mort(p, u, t):
        """Elle bascule sur le dos ; les aiguilles se referment comme une main."""
        s_ = bosse(u, .0, .10, .14, .30)
        a = cle(u, (.10, 0), (.42, 1), (.47, .94), (.53, 1), (1, 1))
        fr = bosse(u, .56, .62, .74, .92) * S(TAU * t * 10)
        p.d("Corps", z=11 * s_ + 9 * bosse(a, 0, .4, .6, 1) + 8.5 * a, y=-9 * a).r("Corps", r=-172 * a, p=-10 * s_ - 4 * a)
        p.r("Pelote", p=10 * s_ + 14 * a, y=7 * a)
        ciseaux(p, .1 + .8 * s_ + .35 * a)
        for s, c in ((1, "_G"), (-1, "_D")):
            p.r("Palpe" + c, p=24 * a, y=-10 * s * a)
        m = p.monde()[O.i("Corps")]
        for c, s in (("G", 1), ("D", -1)):
            for i in range(4):
                b = np.array(TIS[i][2], float) * (1, s, 1)
                d_ = .03 * i + (.04 if c == "D" else 0)
                q = doux(u, .34 + d_, .66 + d_)
                loc = b * (1 - q) + np.array((b[0] * .30 + 5, s * (5 + 2 * (i % 2)), -12 + 3 * (i % 2))) * q + (0, s * 2 * fr * (i % 2), 2 * fr)
                w_ = m[1] + m[0] @ (loc - O.tete[O.i("Corps")])
                x = doux(u, .08, .34)
                patte(p, i, c, m[0], but=(b + np.array((0, 0, 4 * s_))) * (1 - x) + w_ * x)
        fil(p, u, 5 * (1 - a))
    clips = [Clip("Repos", 5.0, repos), Clip("Marche", tm, pas(vm, tm, .60, 9, -1.5, .8), vitesse=vm), Clip("Course", tc, pas(vc, tc, .46, 12, -4, 1.3), vitesse=vc), Clip("Attaque", .9, attaque, False), Clip("Bond", .8, bond, False), Clip("Appel", 1.4, appel, False), Clip("Mort", 1.3, mort, False)]
    raideur(M_, O, W, clips, {"Aiguille%d_G" % i: TIS[i][2] for i in range(4)}, e)
    dit_portee(O, clips[3:4], "Aiguille0_D", np.array(TIS[0][2], float) * (1, -1, 1))
    return "C_Tisserelle", M_, O, W, clips


VUES["tisserelle"] = dict(vues=((-90, 5), (-38, 38)), n=8, px=(290, 230), cadre=((2, 0, 34), 175))


# ================================================================== 9. Suintant
@bete
def suintant():
    """Pas d'os vrais : douze points de traction, la gelee suit les plus proches."""
    M_ = Modele("C_Suintant")
    e, t_ = etiquettes(M_), M_.C[:, 3]
    P = M_.P
    BA_ = [(-42, 0, 4), (-21, 0, 6), (1, 0, 8), (22, 0, 7), (40, 0, 4)]
    HA_ = [(-18, 2, 25), (6, 1, 36), (26, 0, 42)]
    O = Os()
    O("Racine", None, (0, 0, 0), (0, 0, 10), 1, "-")
    for i, c in enumerate(BA_):
        O("Socle%d" % i, "Racine", c, np.add(c, (8, 0, 0)), 14, "-")
    for i, c in enumerate(HA_):
        O("Haut%d" % i, "Racine", c, np.add(c, (8, 0, 0)), 14, "-")
    O("Gorge", "Racine", (30, 0, 27), (48, 0, 23), 10, "TETE")
    O.pair("Flanc", "Racine", (-6, 29, 5), (-6, 38, 3), 12, "-")
    O.pair("Doigt", "Racine", (37, 19, 3), (48, 21, 2), 12, "-")
    noms = O.nom[1:]
    C_ = np.array([O.tete[O.i(n)] for n in noms])
    inv, comp = M_.soude()
    nb = np.bincount(comp)
    Q = np.stack([np.bincount(comp, P[:, k]) for k in range(3)], 1) / np.maximum(nb, 1)[:, None]
    X = np.where((nb[comp] < 700)[:, None] & (e != "P1")[:, None], Q[comp], P)
    d = (X[:, None] - C_[None]) / np.array((15.0, 15.0, 15.0))
    w = np.exp(-(d ** 2).sum(2))
    for j_, n in enumerate(noms):
        if n.startswith("Haut"):
            w[:, j_] *= sstep_(X[:, 2], 7, 24)
        if n == "Gorge":
            w[:, j_] *= .35 * (X[:, 0] > 16)
    w += 1e-9
    W = np.zeros((len(P), len(O.nom)))
    W[:, 1:] = w / w.sum(1)[:, None]
    colle_a(O, W, np.where(e == "TETE")[0], "Gorge")
    W = quatre(W)

    def corps(p, sx=(0,) * 5, sz=(0,) * 5, sy=(0,) * 5, hx=(0,) * 3, hz=(0,) * 3, hy=(0,) * 3, hp=(0,) * 3, go=(0, 0, 0), gr=(0, 0, 0), fl=(0, 0, 0), fg=0, do=(0, 0, 0), dd=None):
        for i in range(5):
            p.d("Socle%d" % i, sx[i], sy[i], sz[i])
        for i in range(3):
            p.d("Haut%d" % i, hx[i], hy[i], hz[i]).r("Haut%d" % i, p=hp[i])
        p.d("Gorge", *go).r("Gorge", *gr)
        for c, k in (("_G", 1), ("_D", -1)):
            p.d("Flanc" + c, fl[0], k * fl[1], fl[2])
            q = do if dd is None or k > 0 else dd
            p.d("Doigt" + c, q[0], k * q[1], q[2])

    def repos(p, u, t):
        """Elle respire a contretemps, une bulle pousse sous la peau, le crane pivote dans son jus."""
        o_ = lambda a, n=1: on(u, a, n)
        x = bosse(u, .55, .62, .66, .74)
        corps(p, sx=(-1.5 * o_(.1), 0, 0, 0, 2.0 * o_(.4, 2)), hx=(1.5 * o_(.2), 1.5 * o_(.3), 2.2 * o_(.4)), hy=(2.0 * o_(.1), 2.6 * o_(.2), 3.0 * o_(.3)), hz=(2.6 * o_(.0, 2) + 5 * x, 2.4 * o_(-.12, 2) - 2 * x, 2.2 * o_(-.24, 2)),
              go=(1.0 * o_(.1), 2.0 * o_(.25), 1.6 * o_(-.3, 2) - 1.5 * x), gr=(4 * o_(-.2, 2), 11 * o_(.2), 7 * o_(.35)), fl=(0, 2.0 * o_(.2, 2), .5), do=(3.0 * o_(.0), 1.0 * o_(.2), 0), dd=(3.0 * o_(.5), 1.0 * o_(.7), 0))
    vm, vc, tm, tc = 70.0, 200.0, 1.2, .6

    def etire(v, T, duty, h, lag, am):
        L_ = v * duty * T

        def f(p, u, t):
            F = [foulee(u - lag * (4 - i), duty, L_, h, talon=0, avant=0) for i in range(5)]
            sx, sz = [q[0] for q in F], [q[1] for q in F]
            H_ = [foulee(u - lag * a + .07, duty, L_, h, talon=0, avant=0) for a in (3.2, 2.0, .7)]
            te = (sx[4] - sx[0]) / L_                            # +1 : etiree, elle s'aplatit
            hz = [q[1] * 1.1 - 6 * am * te for q in H_]
            hx = [q[0] * .92 for q in H_]
            wy = [2.5 * am * on(u, .1 * i) for i in range(3)]
            G = foulee(u - .45 * lag + .05, duty, L_, h, talon=0, avant=0)
            corps(p, sx=sx, sz=sz, hx=hx, hz=hz, hy=wy, hp=[5 * am * on(u, .2 - .1 * i) for i in range(3)], go=(G[0], wy[2], G[1] * .8 - 3 * am * te), gr=(8 * am * on(u, .1), 5 * am * on(u, .3), 6 * am * on(u, .1)),
                  fl=((sx[2] + sx[1]) / 2, -3 * am * te, (sz[1] + sz[2]) * .3), do=(sx[4] + 1.5, -1.5 * te, sz[4] * .7))
        return f

    def attaque(p, u, t):
        """Elle se dresse en vague, le crane remonte sous la crete, et tout s'abat devant.  Contact a 41 %."""
        a = cle(u, (0, 0), (.24, 1), (.31, 1.04), (.41, 0), (1, 0))
        d = cle(u, (0, 0), (.30, 0), (.41, 1), (.52, .93), (.60, 1), (.92, 0), (1, 0))
        re = bosse(u, .41, .46, .50, .62) * S(TAU * t * 7)
        corps(p, sx=(6 * a + 4 * d, 5 * a + 9 * d, -2 * a + 16 * d, -9 * a + 28 * d, -14 * a + 40 * d), sz=(0, 0, 1 * a, 6 * a, 13 * a),
              hx=(-4 * a + 16 * d, -12 * a + 30 * d, -14 * a + 46 * d), hz=(-7 * a - 7 * d + 2 * re, 11 * a - 15 * d + 3 * re, 27 * a - 23 * d + 4 * re), hp=(0, -14 * a + 14 * d, -26 * a + 30 * d),
              go=(-9 * a + 40 * d, 0, 20 * a - 13 * d + 3 * re), gr=(-30 * a + 8 * d, 0, 0), fl=(-4 * a + 8 * d, -6 * a + 5 * d, 0), do=(-13 * a + 42 * d, -8 * a + 4 * d, 9 * a))

    def flaque(p, k, u, tr=0.0, ec=1.0):
        """k = 1 : une flaque ou tout a coule."""
        corps(p, sx=(-9 * k * ec, -5 * k, 0, 6 * k, 10 * k * ec), sz=(-1.5 * k, -3 * k, -4 * k, -3 * k, -1.5 * k), hx=(-6 * k, 1 * k, 9 * k), hz=(-20 * k + 2 * tr, -30.5 * k + 3 * tr, -35 * k + 3 * tr), hp=(-9 * k, 6 * k, 14 * k),
              go=(9 * k, 1 * k, -20 * k + 2 * tr), gr=(-6 * k, 12 * k, 24 * k), fl=(0, 9 * k * ec, -1 * k), do=(7 * k * ec, 5 * k, -.5 * k))

    def appel(p, u, t):
        """Une flaque suinte du sol, bouillonne, puis se dresse."""
        s_ = 1 - doux(u, .0, .34)
        k = cle(u, (0, 1), (.34, 1), (.58, .35), (.72, -.14), (.84, .06), (.94, 0), (1, 0))
        bu = S(TAU * t * 6) * bosse(u, .20, .34, .50, .66)
        flaque(p, k, u, 1.6 * bu)
        p.d("Racine", z=-24 * s_)

    def mort(p, u, t):
        """Un spasme, la peau lache : elle s'etale et rend ses os."""
        s_ = bosse(u, .0, .10, .15, .30)
        k = cle(u, (.08, 0), (.20, -.16), (.52, 1), (.60, .92), (.70, 1), (1, 1))
        flaque(p, k, u, 4 * s_ * S(TAU * t * 8), 1.5)
        p.d("Gorge", 3 * max(0, k), 0, 0).r("Gorge", p=-22 * s_)
    clips = [Clip("Repos", 4.8, repos), Clip("Marche", tm, etire(vm, tm, .52, 4.5, .10, 1), vitesse=vm), Clip("Course", tc, etire(vc, tc, .44, 9, .105, 1.6), vitesse=vc), Clip("Attaque", 1.0, attaque, False), Clip("Appel", 1.3, appel, False), Clip("Mort", 1.4, mort, False)]
    raideur(M_, O, W, clips, {"Socle0": (-42, 0, 0), "Socle4": (40, 0, 0)}, e)
    dit_portee(O, clips[3:4], "Doigt_G", (52, 21, 2))
    return "C_Suintant", M_, O, W, clips


VUES["suintant"] = dict(vues=((-90, 5), (-38, 38)), n=8, px=(290, 230), cadre=((6, 0, 26), 190))


# ================================================================== 10. Nocturin
@bete
def nocturin():
    M_ = Modele("C_Nocturin")
    e, t_, s_ = etiquettes(M_), M_.C[:, 3], M_.C[:, 0]
    P = M_.P
    V = {k: np.array(q, float) for k, q in NOC.items()}
    O = Os()
    O("Racine", None, (0, 0, 0), (0, 0, 10), 1, "-")
    O("Corps", "Racine", (0, 0, 130), (10, 0, 130), 9)
    O("Ventre", "Corps", (-7, 0, 128), (-22, 0, 125), 7)
    O("Tete", "Corps", (13, 0, 134), (27, 0, 134), 7)
    O.pair("Oreille", "Tete", V["OA"], V["OB"], 3, "-")
    O.pair("Patte", "Ventre", (-17, 4, 124), V["PA"] + (0, 0, -6), 2, "-")
    O.pair("Bras", "Corps", V["EP"], V["CO"], 3, "-")
    O.pair("Avbras", "Bras", V["CO"], V["PO"], 3, "-")
    for i in (1, 2, 3):
        O.pair("Doigt%d" % i, "Avbras", V["PO"], V["J%d" % i], 2, "-")
        O.pair("Bout%d" % i, "Doigt%d" % i, V["J%d" % i], V["T%d" % i], 2, "-")
    n = len(P)
    W = np.zeros((n, len(O.nom)))
    c_ = np.where(P[:, 1] > 0, "_G", "_D")
    corps_ = np.isin(e, ("", "TETE", "JAG", "JAD"))
    f = doux(P[:, 0], -3, -12)
    W[corps_, O.i("Corps")] = 1 - f[corps_]
    W[corps_, O.i("Ventre")] = f[corps_]
    k = np.isin(e, ("JAG", "JAD"))
    f = doux(P[:, 2], 124.5, 121)[k]
    for a in ("_G", "_D"):
        q = np.where(k & (c_ == a))[0]
        g_ = doux(P[q, 2], 124.5, 121)
        W[q] *= (1 - g_)[:, None]
        W[q, O.i("Patte" + a)] += g_
    colle_a(O, W, np.where(e == "TETE")[0], "Tete")
    cou = (e == "TETE") & (P[:, 0] < 18)
    f = doux(P[:, 0], 18, 12)[cou]
    W[cou] *= (1 - f)[:, None]
    W[cou, O.i("Corps")] += f
    for a, b in (("ORG", "Oreille_G"), ("ORD", "Oreille_D"), ("BRG", "Bras_G"), ("BRD", "Bras_D"), ("ALG", "Avbras_G"), ("ALD", "Avbras_D")):
        colle_a(O, W, np.where(e == a)[0], b)

    def ligne_(q, L, s):
        """Poids le long d'une ligne : L = [(place, os)]."""
        w = np.zeros((len(q), len(O.nom)))
        x = [a for a, _ in L]
        for i, (_, b) in enumerate(L):
            y = np.zeros(len(L))
            y[i] = 1
            for j_, c in zip(range(len(q)), c_[q]):
                w[j_, O.i(b if b in O.nom else b + c)] += np.interp(s[j_], x, y)
        return w
    D_ = [[(.0, "Avbras"), (.10, "Doigt%d" % i), (.40, "Doigt%d" % i), (.58, "Bout%d" % i)] for i in (1, 2, 3)]
    LC = [(.0, "Avbras"), (.05, "Bras"), (.45, "Bras"), (.8, "Ventre"), (1, "Patte")]
    LB, LE, LF = [(0, "Corps"), (.45, "Corps"), (.75, "Ventre")], [(0, "Bras"), (.6, "Bras"), (1, "Corps")], [(0, "Bras"), (.12, "Avbras")]
    for nm, a, b in (("PAN1", D_[0], D_[1]), ("PAN2", D_[1], D_[2]), ("PAN3", D_[2], LC), ("PAN4", LC, LB), ("MOUL", LE, LF)):
        q = np.where(e == nm)[0]
        t = np.clip(t_[q], 0, 1)[:, None]
        W[q] = ligne_(q, a, s_[q]) * (1 - t) + ligne_(q, b, s_[q]) * t
    _, comp = M_.soude()
    for i, nm in enumerate(("BA", "BB", "BC")):
        for c in np.unique(comp[e == nm]):
            q = np.where(comp == c)[0]
            L = np.linalg.norm(V["J%d" % (i + 1)] - V["PO"]) + np.linalg.norm(V["T%d" % (i + 1)] - V["J%d" % (i + 1)])
            s = np.linalg.norm(P[q] * (1, 0, 1) + np.abs(P[q, 1:2]) * (0, 1, 0) - V["PO"], axis=1) / L
            W[q] = ligne_(q, D_[i], s if np.ptp(s) > .3 else np.full(len(q), s.mean()))
    toile = np.isin(e, ("PAN1", "PAN2", "PAN3", "PAN4"))
    for c in np.unique(comp[e == "ROS"]):                       # effiloches et reprises : la toile ou elles sont piquees
        q = np.where(comp == c)[0]
        W[q] = epouse(M_, W, [P[q[np.argmin(t_[q])]] if np.ptp(t_[q]) > .3 else P[q].mean(0)], toile, 2)
    W = quatre(W)

    def ailes(p, ph, am, lev=6, pli=1.0, av=0.0, k=1.0, flou=1.0):
        """Un battement : ph la phase (0 : ailes en haut), am l'amplitude en degres. A la remontee l'aile se replie, les doigts trainent."""
        re = (.5 - .5 * S(ph)) ** 1.4 * pli                    # 1 au milieu de la remontee
        el, e1, e2, e3 = lev + am * C(ph), .34 * am * C(ph - .8), .30 * am * C(ph - 1.3), .42 * am * C(ph - 1.9)
        for c, s in (("_G", 1), ("_D", -1)):
            p.r("Bras" + c, r=s * k * el, y=s * (16 * re - av), p=-9 * S(ph) * k)
            p.r("Avbras" + c, r=s * k * (e1 - 9 * re), y=-s * 24 * re)
            for i, q in ((1, .8), (2, 1.0), (3, 1.2)):
                p.r("Doigt%d" % i + c, r=s * k * flou * e2 * q, y=s * (20 + 7 * (2 - i)) * re)
                p.r("Bout%d" % i + c, r=s * k * flou * e3 * q, y=s * 9 * re)

    def tete_(p, u, y=0, pi=0, r=0, nerv=1.0):
        p.r("Tete", p=pi, y=y, r=r)
        p.r("Oreille_G", y=.5 * y + 8 * nerv * on(u, .1, 3), p=-4 + 6 * nerv * on(u, .3, 2)).r("Oreille_D", y=.5 * y - 8 * nerv * on(u, .35, 3), p=-4 + 6 * nerv * on(u, .0, 2))

    def repos(p, u, t):
        """Vol sur place, cinq battements ; elle derive, se rattrape, tourne la tete vers un bruit."""
        ph = TAU * 5 * u
        z = -4.5 * S(ph)
        p.d("Corps", x=2.5 * on(u, .2), y=6 * on(u), z=z + 3 * on(u, .1, 2)).r("Corps", p=-30 + 4 * S(ph + .5), r=-7 * on(u, .25), y=4 * on(u, .1))
        p.r("Ventre", p=24 + 7 * S(ph - .4))
        ailes(p, ph + .35 * S(TAU * u), 40, 8)
        y = cle(u, (0, 0), (.2, 0), (.26, 26), (.44, 24), (.52, -20), (.74, -18), (.82, 0), (1, 0))
        tete_(p, u, y, 27 - 3 * S(ph + .5), .3 * y)
        for c, s in (("_G", 0), ("_D", 2)):
            p.r("Patte" + c, p=16 + 10 * S(ph - 1 + s))

    def vol(n, am, pi, z0, lat):
        def f(p, u, t):
            ph = TAU * n * u
            p.d("Corps", y=lat * on(u), z=z0 - .11 * am * S(ph)).r("Corps", p=pi + 5 * S(ph + .4), r=-2.2 * lat * on(u, .22), y=1.2 * lat * on(u, .1))
            p.r("Ventre", p=.5 * -pi + 6 * S(ph - .4))
            ailes(p, ph, am, 5, 1.15, 4)
            tete_(p, u, -1.0 * lat * on(u, .1), -.8 * pi - 4 * S(ph + .4), 1.6 * lat * on(u, .22), .5)
            for c, s in (("_G", 0), ("_D", 1)):
                p.r("Patte" + c, p=38 + 6 * S(ph - 1 + s))
        return f

    def attaque(p, u, t):
        """Elle se cabre ailes ouvertes, plonge griffes en avant, mord et repart d'un coup d'aile.  Contact a 40 %."""
        a = cle(u, (0, 0), (.20, 1), (.27, 1), (.38, 0), (1, 0))
        d = cle(u, (0, 0), (.25, 0), (.40, 1), (.50, .96), (.86, 0), (1, 0))
        ph = TAU * cle(u, (0, 0), (.22, 1.0), (.40, 1.5), (.52, 1.55), (.72, 2.4), (1, 3.0))
        p.d("Corps", x=-14 * a + 34 * d, z=16 * a - 52 * d - 3 * S(ph)).r("Corps", p=-30 - 26 * a + 26 * bosse(u, .25, .32, .34, .42) - 14 * d)
        p.r("Ventre", p=24 + 10 * a - 46 * d)
        ailes(p, ph, 40 + 16 * bosse(u, .1, .2, .6, .8), 8, 1 - .8 * d)
        tete_(p, u, 0, 27 + 16 * a - 6 * d + 24 * bosse(u, .37, .42, .45, .54), 8 * bosse(u, .42, .47, .50, .58) * S(TAU * t * 9))
        for c, s in (("_G", 1), ("_D", -1)):
            p.r("Patte" + c, p=16 - 64 * d - 20 * a, r=6 * s * d)

    def mort(p, u, t):
        """La toile claque, les baleines plient ; elle tombe en vrille et s'etale."""
        s0 = bosse(u, .0, .08, .13, .26)
        k = cle(u, (.08, 0), (.56, 1), (1, 1))
        h = 118.5 * min(1, max(0, (u - .10) / .46)) ** 2
        reb = 5 * bosse(u, .56, .60, .61, .67)
        f = 1 - doux(u, .44, .62)
        ph = TAU * t * 5.5
        a = doux(u, .54, .66)
        p.d("Corps", x=-6 * s0, z=-h + reb + 6 * s0).r("Corps", p=-30 * (1 - a) - 22 * s0 + 58 * bosse(u, .14, .30, .44, .58), r=(150 * bosse(u, .14, .34, .40, .56)) * f, y=cle(u, (.1, 0), (.56, 128), (.62, 134), (1, 134)))
        p.r("Ventre", p=24 * (1 - a) + 3 * a)
        for c, s in (("_G", 1), ("_D", -1)):
            fl = 9 * S(ph + s) * f * k
            p.r("Bras" + c, r=s * ((46 * k + fl) * f + 8 * (1 - k) - 5 * a), y=s * (22 * k * f + (6 if s > 0 else 17) * a))
            p.r("Avbras" + c, r=s * ((22 + fl) * k * f + 2 * a), y=-s * (30 * k * f + (4 if s > 0 else 30) * a))
            for i in (1, 2, 3):
                p.r("Doigt%d" % i + c, r=s * ((16 + 1.4 * fl) * k * f + 1.0 * a), y=s * ((18 + 7 * (2 - i)) * k * f + (2 if s > 0 else 20) * a))
                p.r("Bout%d" % i + c, r=s * ((14 + 2 * fl) * k * f + 1.5 * a))
            p.r("Patte" + c, p=16 + 40 * k * f + 60 * a)
        tete_(p, u, 24 * a, 27 * (1 - a) + 20 * s0 + 8 * a, 26 * a, 1 - k)
        p.r("Oreille_G", p=-26 * a).r("Oreille_D", p=-34 * a)
        if a > .5:
            au_sol(p, [q + c for c in ("_G", "_D") for q in ("Bras", "Avbras", "Doigt1", "Bout1", "Doigt2", "Bout2", "Doigt3", "Bout3")], 1.8)
    clips = [Clip("Repos", 2.0, repos), Clip("Marche", .8, vol(2, 44, -8, 0, 3.0), vitesse=200.0), Clip("Course", 16 / 30, vol(2, 54, 7, -2, 2.0), vitesse=480.0), Clip("Attaque", .8, attaque, False), Clip("Mort", 1.4, mort, False)]
    raideur(M_, O, W, clips, {}, e)
    detache(M_, O, W, clips, 14, ~np.isin(e, ("ROS", "BA", "BB", "BC")))
    dit_portee(O, clips[3:4], "Patte_G", V["PA"] + (0, 0, -7))
    dit_portee(O, clips[3:4], "Tete", (29, 0, 130))
    return "C_Nocturin", M_, O, W, clips


VUES["nocturin"] = dict(vues=((-90, 5), (-38, 38)), n=8, px=(290, 270), cadre=((0, 0, 92), 235))


# ================================================================== 11. Taupard
@bete
def taupard():
    M_ = Modele("C_Taupard")
    e, t_ = etiquettes(M_), M_.C[:, 3]
    P = M_.P
    V = {k: np.array(q, float) for k, q in TPD.items()}
    EP, CO, PO, HA, GE, CH = (V[k] for k in ("EP", "CO", "PO", "HA", "GE", "CH"))
    O = Os()
    O("Racine", None, (0, 0, 0), (0, 0, 10), 1, "-")
    O("Bassin", "Racine", (0, 0, 42), (0, 0, 54), 22)
    O("Ventre", "Bassin", (0, 0, 58), (0, 0, 70), 22)
    O("Torse", "Ventre", (-1, 0, 74), (-2, 0, 94), 24)
    O("Tete", "Torse", (12, 0, 99), (36, 0, 100), 12, "TETE")
    O.pair("Bras", "Torse", EP, CO, 10, "@|")
    O.pair("Avbras", "Bras", CO, PO, 10, "@")
    O.pair("Main", "Avbras", PO, PO + (10, 0, -14), 8, "@")
    O.pair("Cuisse", "Bassin", HA, GE, 10, "%|")
    O.pair("Jambe", "Cuisse", GE, CH, 8, "%")
    O.pair("Pied", "Jambe", CH, CH + (14, 1.5, -5), 6, "%")
    O("Tablier", "Bassin", (22, 0, 44), (24, 0, 25), 6, "-")
    O("Hotte", "Torse", (-22, 0, 84), (-28, 0, 60), 10, "-")
    O("Pierres", "Hotte", (-28, 0, 88), (-30, 0, 98), 8, "-")
    grp(O, {"@": "BR", "%": "JA"})
    g = np.where(np.isin(e, ("BRG", "BRD", "JAG", "JAD", "TETE")), e, "")
    inv, comp = M_.soude()
    nb = np.bincount(comp)
    W = poids(M_, O, g, net=2.6, lisse=6, petit=20)
    chair = (nb[comp] > 150) & np.isin(e, ("", "TETE", "BRG", "BRD", "JAG", "JAD"))
    recolle(M_, W, 20, ~(nb[comp] <= 12), chair)
    cou = (e == "TETE") & (P[:, 0] < 24)
    f = doux(P[:, 0], 24, 15)[cou]
    W[cou] *= (1 - f)[:, None]
    W[cou, O.i("Torse")] += f
    colle_a(O, W, np.where((e == "TETE") & (nb[comp] > 12) & ~chair & (P[:, 0] > 22))[0], "Tete")
    for a, b in (("AVG", "Main_G"), ("AVD", "Main_D"), ("PIG", "Pied_G"), ("PID", "Pied_D"), ("SELLE", "Hotte")):
        colle_a(O, W, np.where(e == a)[0], b)
    for c in np.unique(comp[(e == "SELLE") & (P[:, 2] > 92) & (nb[comp] < 60)]):
        q = np.where(comp == c)[0]
        if P[q, 2].min() > 82:
            colle_a(O, W, q, "Pierres")
    q = np.where(e == "TAPIS")[0]                               # tablier : la peau en haut, le vent en bas
    h_ = epouse(M_, W, P[q], chair & ~np.isin(e, ("JAG", "JAD", "BRG", "BRD")), 8)
    f = doux(P[q, 2], 50, 36)[:, None]
    W[q] = h_ * (1 - f)
    W[q, O.i("Tablier")] += f[:, 0]
    W = quatre(W)
    B = Bipede(O, CH, CH * (1, 1, 0) + (11, 2, .3), CH * (1, 1, 0) + (-6, 0, .3), lat=.30)
    HM = PO + np.array((0, 0, 0.0))

    def bras(p, c, d=(0, 0, 0), vers=(-.7, .7, -.1), k=1.0):
        s = 1 if c == "_G" else -1
        B.bras(p, c, (HM + np.asarray(d, float)) * (1, s, 1), np.asarray(vers, float) * (1, s, 1), "Torse", .985)

    def main(p, c, k, pi=0, y=0, r=0):
        s = 1 if c == "_G" else -1
        p.mele("Main" + c, k, pi, s * y, s * r)

    def suite(p, u, amp, cyc=2, vent=0):
        a_ = max(0.0, *[math.degrees(math.atan2(*(lambda v: (v[0], -v[2]))(p.point(j_) - p.monde()[O.i(j_)][1]))) for j_ in ("Cuisse_G", "Cuisse_D")])
        m = p.monde()[O.i("Bassin")][0]
        inc = math.degrees(math.asin(np.clip(-m[2, 0], -1, 1)))
        p.r("Tablier", p=-max(0, .8 * a_ - 10) - max(0, inc) * .6 - vent + amp * on(u, .1, cyc))
        au_sol(p, ("Tablier",), 7)
        p.r("Hotte", p=.6 * amp * on(u, .15, cyc), r=.7 * amp * on(u, .1, 1)).r("Pierres", p=.9 * amp * on(u, -.05, cyc), r=.8 * amp * on(u, .3, cyc))

    def renifle(u, t, *L_):
        return S(TAU * t * 5.5) * sum(bosse(u, a, a + .03, b - .03, b) for a, b in L_)

    def repos(p, u, t):
        """Il ne voit rien : il hume, tourne la tete, frotte ses griffes l'une contre l'autre."""
        b = on(u, 0, 2)
        y = cle(u, (0, 0), (.08, 0), (.16, 24), (.32, 22), (.42, -22), (.56, -20), (.64, 0), (1, 0))
        n_ = renifle(u, t, (.14, .32), (.41, .56))
        k = bosse(u, .64, .72, .90, .98)
        fr = k * S(TAU * t * 2.6)
        p.d("Bassin", z=-2.5 + .7 * b, y=1.6 * on(u)).r("Bassin", r=1.4 * on(u, .02))
        p.r("Ventre", p=2 + 1.2 * b, y=.15 * y).r("Torse", p=5 - 2.0 * b + 5 * k, y=.25 * y, r=-1.2 * on(u, .03))
        p.r("Tete", y=.8 * y, p=-5 + 3.2 * n_ - 6 * bosse(u, .12, .2, .5, .6) + 14 * k, r=.15 * y)
        for c, s in (("_G", 1), ("_D", -1)):
            bras(p, c, (2 * b * .4 + 20 * k + 3.5 * fr * s, -1 + 1 * on(u, .1) - 25 * k, 3 + .9 * b + 12 * k + 2.0 * fr * s), (-.7 + .3 * k, .7 + .3 * k, -.1))
            main(p, c, .9 * max(k, .15), 14 * (1 - k) - 14 * k + 10 * fr * s, -34 * k, 0)
            B.pied(p, c, 2.5 * s, .5, 0, 0, y=6)
        suite(p, u, 1.4)
    vm, vc, tm, tc = 100.0, 290.0, 22 / 30, 14 / 30

    def marche(p, u, t):
        """Il roule des epaules, court sur pattes ; les griffes raclent presque le sol."""
        w, c_ = on(u, .02), C(TAU * u)
        p.d("Bassin", y=4.2 * w, z=-4.6 + 1.6 * C(2 * TAU * (u - .33))).r("Bassin", r=6 * w, y=-9 * c_, p=4)
        p.r("Ventre", r=-2 * w, y=5 * c_, p=3).r("Torse", r=-9 * on(u, -.01), y=13 * C(TAU * (u - .03)), p=9 + 2 * C(2 * TAU * (u - .2)))
        p.r("Tete", y=-9 * C(TAU * (u - .05)), r=5 * on(u, -.06), p=-13 + 4 * C(2 * TAU * (u - .26)))
        for c, s in (("_G", 1), ("_D", -1)):
            m, m2 = -s * C(TAU * (u - .06)), -s * C(TAU * (u - .14))
            bras(p, c, (17 * m + 4, 0, 4 + 5 * abs(m)), (-.8, .6, -.1))
            main(p, c, .5, 10 - 26 * m2)
            x, z, r = foulee(u - (0 if s > 0 else .5), .60, vm * .60 * tm, 8, talon=30, avant=-12)
            B.pied(p, c, x + 1, -1.0, z, r, y=8)
        suite(p, u, 3.2)

    def course(p, u, t):
        """Il part a quatre pattes : les poings frappent, le bassin suit."""
        f = C(TAU * (u - .30))
        p.d("Bassin", z=-3 + 5 * C(TAU * (u - .30)), x=-4).r("Bassin", p=30 + 11 * C(TAU * (u - .62)), y=-3 * on(u, .1))
        p.r("Ventre", p=8 - 9 * f).r("Torse", p=10 - 8 * f, y=4 * on(u, .1))
        p.r("Tete", p=-36 + 4 * f - 8 * C(TAU * (u - .55)), r=3 * on(u, .2))
        for c, s, a, b in (("_G", 1, .0, .46), ("_D", -1, .09, .57)):
            x, z, r = foulee(u - b, .24, vc * .24 * tc, 20, talon=0, avant=0)
            q = np.array((52 + x, s * 37, 36 + z))
            B.bras(p, c, q, (-.35, .85 * s, .35))
            main(p, c, .92, 34 - 40 * (z / 20) - .25 * x, -4)
            x, z, r = foulee(u - a, .30, vc * .30 * tc, 13, talon=54, avant=-8)
            B.pied(p, c, x + 6, 0, z, r, y=6)
        suite(p, u, 6, 1, 8)

    def attaque(p, u, t):
        """La main droite part de derriere l'epaule et laboure en travers.  Contact a 41 %."""
        a = cle(u, (0, 0), (.22, 1), (.29, 1), (.41, 0), (1, 0))
        d = cle(u, (0, 0), (.28, 0), (.41, .72), (.50, 1), (.62, .95), (.92, 0), (1, 0))
        k = cle(u, (0, 0), (.14, 1), (.70, 1), (.97, 0), (1, 0))
        p.d("Bassin", x=-6 * a + 15 * d, z=-2.5 - 2 * a - 6 * d).r("Bassin", y=-20 * a + 20 * d, p=6 * d)
        p.r("Ventre", y=-9 * a + 10 * d, p=2 - 3 * a + 6 * d).r("Torse", y=-20 * a + 24 * d, p=5 - 10 * a + 14 * d, r=9 * a - 8 * d)
        p.r("Tete", y=34 * a - 34 * d, p=-5 - 4 * a - 8 * d)
        r0 = accompagne(p, "Torse", HM * (1, -1, 1))
        q = cles(u, (0, r0), (.20, (-16, -58, 118)), (.28, (-20, -56, 122)), (.35, (36, -56, 104)), (.41, (64, -26, 70)), (.50, (48, 26, 46)), (.62, (26, 40, 46)), (1, r0))
        B.bras(p, "_D", r0 * (1 - k) + q * k, np.array((-.7, -.7, -.1)) * (1 - k) + np.array((-.4, -.8, .4)) * k)
        main(p, "_D", .15 + .8 * k, 14 * (1 - k) + cle(u, (0, 0), (.22, -70), (.30, -72), (.41, 2), (.52, 30), (.7, 20), (1, 14)) * k, cle(u, (0, 0), (.3, 0), (.41, -14), (.52, -70), (.7, -50), (1, 0)), 0)
        bras(p, "_G", (14 * a - 10 * d, 4, 20 * a + 8 * d), (-.75, .6, .2))
        main(p, "_G", .5, 0)
        e_ = cle(u, (.24, 0), (.39, 1), (.68, 1), (.88, 0), (1, 0))
        B.pied(p, "_G", 2.5 + 17 * e_, .5, 6 * bosse(u, .24, .31, .33, .39) + 4 * bosse(u, .68, .76, .80, .88), 0, y=6)
        B.pied(p, "_D", -2.5, .5, 0, 26 * d, y=6)
        suite(p, u, 3, 2, 6 * d)

    def frappe(p, u, t):
        """Les deux pioches levees, il s'eleve sur la pointe des pieds et les plante dans le sol ; il les arrache.  Contact a 42 %."""
        a = cle(u, (0, 0), (.25, 1), (.32, 1.02), (.42, 0), (1, 0))
        d = cle(u, (0, 0), (.31, 0), (.42, 1), (.64, .95), (.90, 0), (1, 0))
        k = cle(u, (0, 0), (.14, 1), (.78, 1), (.98, 0), (1, 0))
        fr = bosse(u, .42, .44, .48, .60) * S(TAU * t * 9)
        ar = bosse(u, .54, .60, .62, .70) * S(TAU * t * 4)
        p.d("Bassin", x=-7 * a + 12 * d, z=-2.5 + 5 * a - 13 * d + 1.4 * fr).r("Bassin", p=-10 * a + 24 * d)
        p.r("Ventre", p=2 - 9 * a + 14 * d + ar).r("Torse", p=5 - 15 * a + 22 * d + 2 * ar, r=1.5 * ar)
        p.r("Tete", p=-5 + 4 * a - 30 * d + 4 * fr)
        for c, s in (("_G", 1), ("_D", -1)):
            r0 = accompagne(p, "Torse", HM * (1, s, 1))
            q = cles(u, (0, r0), (.10, (34, s * 44, 84)), (.23, (0, s * 30, 146)), (.31, (-8, s * 28, 146)), (.37, (44, s * 25, 112)), (.42, (66, s * 20, 24)), (.62, (65, s * 20, 25)), (.72, (52, s * 30, 44)), (1, r0))
            B.bras(p, c, r0 * (1 - k) + q * k, (-.4, .85 * s, .1))
            main(p, c, .15 + .82 * k, 14 * (1 - k) + k * cle(u, (0, 0), (.2, -96), (.31, -104), (.42, 34), (.62, 36), (.74, -20), (1, 10)), 0)
            B.pied(p, c, 2.5 * s, .5, 0, 28 * a + 6 * d, y=6)
        suite(p, u, 3, 2, -6 * a + 6 * d)
        p.d("Pierres", z=6 * bosse(u, .42, .46, .47, .53) + 3 * bosse(u, .53, .56, .57, .61))

    def appel(p, u, t):
        """La terre bouge, les pioches sortent, puis la lampe, puis lui ; il s'ebroue."""
        k = cle(u, (0, 0), (.20, .06), (.40, .46), (.52, .50), (.74, 1.0), (1, 1))
        l = 1 - doux(u, .55, .80)
        se = S(TAU * t * 9) * bosse(u, .16, .30, .52, .66)
        sh = S(TAU * t * 7) * bosse(u, .78, .84, .88, .97)
        zc = -150 * (1 - k)
        p.d("Bassin", z=-2.5 + zc, x=-12 * l, y=1.5 * se).r("Bassin", p=20 * l, r=3 * se + 5 * sh)
        p.r("Ventre", p=2 + 6 * l, r=3 * se).r("Torse", p=5 + 12 * l, r=-3 * se - 8 * sh, y=6 * se)
        p.r("Tete", p=-5 - 34 * l, r=14 * sh, y=-6 * se)
        for c, s, a in (("_G", 1, .0), ("_D", -1, .05)):
            r0 = accompagne(p, "Torse", HM * (1, s, 1))
            m_ = cle(u, (0, 1), (.62, 1), (.86, 0), (1, 0))
            q = cles(u, (0, (30, 24 * s, -46)), (.10 + a, (26, 26 * s, 6)), (.18 + a, (30, 30 * s, 40)), (.28 + a, (46, 36 * s, 22)), (.40, (46, 36 * s, 22)), (.60, (40, 38 * s, 22)), (.80, (24, 44 * s, 34)), (1, r0))
            B.bras(p, c, r0 * (1 - m_) + q * m_, np.array((-.7, .7 * s, -.1)) * (1 - m_) + np.array((-.5, .5 * s, .7)) * m_, k=.995)
            main(p, c, .15 + .80 * m_, 14 * (1 - m_) + m_ * cle(u, (0, -110), (.16 + a, -100), (.28 + a, 26), (.6, 34), (1, 14)))
            B.pied(p, c, 2.5 * s - 10 * l, .5, zc + 10 * bosse(u, .56 + a, .64 + a, .66 + a, .74 + a) * (1 - k if k < 1 else 1), 24 * l, y=6)
        suite(p, u, 3)
        p.d("Pierres", z=2.5 * abs(se) + 3 * abs(sh))

    def mort(p, u, t):
        """Il recule d'un pas, tombe a genoux, puis de tout son poids sur le flanc ; le minerai saute."""
        s_ = bosse(u, .0, .08, .12, .26)
        g_ = cle(u, (.10, 0), (.32, 1), (1, 1))
        a = cle(u, (.36, 0), (.62, 1), (.67, .95), (.73, 1), (1, 1))
        p.d("Bassin", x=-7 * s_ - 3 * g_ + 12 * a, z=-2.5 + 2 * s_ - 15.5 * g_ - 5.5 * a, y=-9 * a).r("Bassin", p=-7 * s_ + 6 * g_ + 6 * a, r=74 * a, y=-10 * a)
        p.r("Ventre", p=2 - 7 * s_ + 6 * g_, r=4 * a).r("Torse", p=5 - 13 * s_ + 14 * g_ - 8 * a, r=6 * a, y=8 * a)
        p.r("Tete", p=-5 - 14 * s_ + 26 * g_ - 18 * a, r=12 * a, y=-8 * a)
        for c, s in (("_G", 1), ("_D", -1)):
            bras(p, c, (12 * s_ - 4 * g_, 5 * s_, 16 * s_ + 2 * g_), (-.7, .7, -.1))
            main(p, c, .5 * (1 - a), 6)
            # a genoux : la jambe se couche derriere
            B.pied(p, c, 2.5 * s - 9 * g_, .5, 1.5 * g_, 58 * g_, y=6)
        q = doux(a, .05, 1)
        for n, d in (("Bras_D", (.86, -.50, .06)), ("Avbras_D", (.96, .22, .10)), ("Bras_G", (.55, .10, -.60)), ("Avbras_G", (.90, .10, -.30)), ("Cuisse_D", (.86, -.20, -.12)), ("Jambe_D", (-.40, -.70, -.08)), ("Cuisse_G", (.70, .10, -.30)), ("Jambe_G", (-.62, -.10, -.55))):
            vers_(p, n, d, q)
        for n, y, z in (("Main_D", 10, -34), ("Main_G", 14, 0)):
            p.mele(n, q, z + 6, y, 0)
        local_(p, "Pied_G", q, 30, 0, 0)
        local_(p, "Pied_D", q, 34, 0, 0)
        suite(p, u, 2 * (1 - a))
        p.r("Tablier", p=-10 * a)
        p.d("Pierres", z=0, x=0)
        p.d("Pierres", z=7 * bosse(u, .60, .66, .67, .74))
    clips = [Clip("Repos", 5.0, repos), Clip("Marche", tm, marche, vitesse=vm), Clip("Course", tc, course, vitesse=vc), Clip("Attaque", .9, attaque, False), Clip("Attaque2", 1.2, frappe, False), Clip("Appel", 1.5, appel, False), Clip("Mort", 1.5, mort, False)]
    raideur(M_, O, W, clips, {"Pied_G": tuple(B.BO), "Pied_D": tuple(B.BO * (1, -1, 1))}, e)
    detache(M_, O, W, clips, 20, np.isin(e, ("TAPIS", "SELLE", "AVG", "AVD")))
    dit_portee(O, clips[3:5], "Main_D", PO * (1, -1, 1) + (24, 0, -26))
    return "C_Taupard", M_, O, W, clips


VUES["taupard"] = dict(vues=((-90, 5), (-38, 36)), n=8, px=(290, 270), cadre=((12, 0, 60), 215))


# ================================================================== 12. Ravaudeur
@bete
def ravaudeur():
    M_ = Modele("C_Ravaudeur")
    e, t_ = etiquettes(M_), M_.C[:, 3]
    P = M_.P
    V = {k: np.array(q, float) for k, q in RAV.items()}
    EP, CO, PO, ep, co, po, HA, GE, CH, GR, AI0, AI1 = (V[k] for k in ("EP", "CO", "PO", "ep", "co", "po", "HA", "GE", "CH", "GR", "AI0", "AI1"))
    m1 = np.array((1, -1, 1.0))
    U0 = unit(AI0 - AI1)                                        # vers la pointe
    LG_ = float((AI0 - GR) @ U0)
    CHAS = AI0 - U0 * 468
    O = Os()
    O("Racine", None, (0, 0, 0), (0, 0, 10), 1, "-")
    O("Bassin", "Racine", (0, 0, 196), (0, 0, 216), 44)
    O("Ventre", "Bassin", (0, 0, 224), (-3, 0, 250), 44)
    O("Torse", "Ventre", (-6, 0, 262), (-16, 0, 304), 52)
    O("Tete", "Torse", (22, 0, 352), (46, 0, 398), 20, "TETE")
    O("EcharpeVoile", "Tete", (50, 0, 350), (54, 0, 316), 10, "-")
    O.pair("Bras", "Torse", EP, CO, 26, "@|")
    O.pair("Avbras", "Bras", CO, PO, 24, "@")
    O.pair("Main", "Avbras", PO, PO + (9, 1, -22), 10, "@")
    O.pair("PBras", "Torse", ep, co, 10, "#|")
    O.pair("PAvbras", "PBras", co, po, 8, "#")
    O.pair("PMain", "PAvbras", po, po + (13, -8, 0), 5, "-")
    O.pair("Cuisse", "Bassin", HA, GE, 18, "%")
    O.pair("Jambe", "Cuisse", GE, CH, 14, "%")
    O.pair("Pied", "Jambe", CH, CH + (40, 5, -12), 10, "%")
    O("Aiguille", "Main_D", GR, AI0, 5, "-")
    # le manteau : cinq pans de deux os, et la traine
    PANS = {}
    for n, az, r in (("AG", 42, (44, 58, 76)), ("AD", -42, (44, 58, 76)), ("CG", 112, (48, 62, 80)), ("CD", -112, (48, 62, 80)), ("AR", 180, (48, 60, 72))):
        h = np.array((math.cos(math.radians(az)), math.sin(math.radians(az)), 0))
        a, b, c = (np.array((-8, 0, z)) + h * q for z, q in zip((186, 104, 20 if n != "AR" else 52), r))
        O("Echarpe%s1" % n, "Bassin", a, b, 14, "-")
        O("Echarpe%s2" % n, "Echarpe%s1" % n, b, c, 14, "-")
        PANS[n] = (h, b - a, c - b)
    TR = np.array(((-80, 4, 52), (-122, 11, 17), (-172, 24, 5)), float)
    O("EcharpeT1", "EcharpeAR2", TR[0], TR[1], 10, "-")
    O("EcharpeT2", "EcharpeT1", TR[1], TR[2], 8, "-")
    FH, FB = np.array([(-32.5, -30 + 12 * i, 276.0) for i in range(6)]), np.array([(-32.5, -30 + 12 * i, 52.0) for i in range(6)])
    for i in range(6):
        O("FilH%d" % (i + 1), "Bassin", FH[i], FH[i] + (0, 0, 6), 2, "-")
        O("FilB%d" % (i + 1), "Bassin", FB[i], FB[i] - (0, 0, 6), 2, "-")
    grp(O, {"@": "BR", "%": "JA", "#": "AL"})
    g = np.where(np.isin(e, ("BRG", "BRD", "JAG", "JAD", "ALG", "ALD", "TETE")), e, "")
    inv, comp = M_.soude()
    nb = np.bincount(comp)
    W = poids(M_, O, g, net=2.6, lisse=8, petit=60)
    # pans du manteau
    q = np.where(e == "")[0]
    X, z = P[q], P[q, 2]
    th = np.degrees(np.arctan2(X[:, 1], X[:, 0] + 8))
    w = np.stack([np.exp(-(((th - a + 180) % 360 - 180) / 30) ** 2) for a in (42, -42, 112, -112, 180)], 1)
    w[:, 0] *= doux(X[:, 1], -9, 9)
    w[:, 1] *= doux(X[:, 1], 9, -9)
    w /= w.sum(1)[:, None]
    f1, f2 = doux(z, 200, 146), doux(z, 118, 74)
    A_ = W[q] * (1 - f1)[:, None]
    for i, n in enumerate(PANS):
        A_[:, O.i("Echarpe%s1" % n)] += f1 * (1 - f2) * w[:, i]
        A_[:, O.i("Echarpe%s2" % n)] += f1 * f2 * w[:, i]
    f3, f4 = doux(-X[:, 0], 64, 98) * doux(z, 80, 48), doux(-X[:, 0], 108, 138)
    A_ *= (1 - f3)[:, None]
    A_[:, O.i("EcharpeT1")] += f3 * (1 - f4)
    A_[:, O.i("EcharpeT2")] += f3 * f4
    W[q] = A_
    chair = (nb[comp] > 180) & np.isin(e, ("", "BRG", "BRD", "JAG", "JAD", "ALG", "ALD"))
    for a in ("", "BRG", "BRD", "JAG", "JAD", "ALG", "ALD"):    # chaque piece reste a son membre
        recolle(M_, W, 100, e != a, chair & (e == a))
    for a, b in (("TETE", "Tete"), ("CAGE", "Torse"), ("LANT", "Aiguille"), ("AVG", "Main_G"), ("AVD", "Main_D"), ("AIG", "PMain_G"), ("AID", "PMain_D")):
        colle_a(O, W, np.where(e == a)[0], b)
    q = np.where((e == "TETE") & (nb[comp] > 400))[0]
    f = doux(P[q, 2], 352, 318)
    W[q, O.i("Tete")] -= f
    W[q, O.i("EcharpeVoile")] += f
    q = np.where(e == "ECH")[0]
    W[q] = 0
    W[q, O.i("Aiguille")], W[q, O.i("Torse")] = 1 - t_[q], t_[q]
    for i in range(6):
        for n, c in (("FilH", P[:, 2] > 160), ("FilB", P[:, 2] <= 160)):
            colle_a(O, W, np.where((e == "P%d" % (i + 1)) & c)[0], "%s%d" % (n, i + 1))
    W = quatre(W)
    B = Bipede(O, CH, CH * (1, 1, 0) + (36, 5, .3), CH * (1, 1, 0) + (-14, 0, .3), lat=.22)
    EPD = EP * m1
    PDm = PO * m1
    perp = lambda v, d: unit(v - d * (v @ d))
    A0 = perp(EPD - GR, U0)
    F0 = np.stack([U0, A0, np.cross(U0, A0)], 1)
    AN = lambda yaw, el: np.array((math.cos(math.radians(el)) * math.cos(math.radians(yaw)), math.cos(math.radians(el)) * math.sin(math.radians(yaw)), math.sin(math.radians(el))))

    def tient(p, X, d, vers=(-.75, -.6, -.1)):
        """La main droite et l'aiguille : la prise en X, la pointe vers d ; le poignet se tourne tout seul vers l'epaule."""
        d = unit(np.asarray(d, float))
        X = np.asarray(X, float)
        S_ = p.monde()[O.i("Bras_D")][1]
        a = perp(S_ - X, d)
        R = np.stack([d, a, np.cross(d, a)], 1) @ F0.T
        B.bras(p, "_D", X + R @ (PDm - GR), vers, None, .985)
        p._oriente(O.i("Main_D"), R)
        return X, d

    def canne(p, pointe=(0, 0, 0), prise=(0, 0, 0)):
        """Prise et direction quand la pointe est au sol."""
        T = AI0 + pointe
        G = accompagne(p, "Torse", GR + np.asarray(prise, float))
        d = unit(T - G)
        return T - d * LG_, d

    def gauche(p, d=(0, 0, 0), vers=(-.75, .65, -.1), m_=.5, pi=0, y=0, r=0):
        B.bras(p, "_G", PO + np.asarray(d, float), vers, "Torse", .985)
        p.mele("Main_G", m_, pi, y, r)

    def coud(p, u, cyc, k=1.0, leve=0.0):
        """Les deux petits bras cousent : pique, tire le fil, revient."""
        x = (u * cyc) % 1
        o_ = cles(x, (0, (0, 0, 0)), (.16, (5, 9, -3)), (.30, (7, 15, 2)), (.62, (-4, -19, 25)), (.80, (2, -14, 12)), (1, (0, 0, 0))) * k
        B.bras(p, "_D", po * m1 + o_ + (0, 0, leve), (-.25, -.65, -.7), "Torse", .985, ("PBras", "PAvbras"))
        p.r("PMain_D", p=k * cle(x, (0, 0), (.16, 14), (.30, 24), (.62, -34), (.80, -20), (1, 0)), y=k * cle(x, (0, 0), (.30, 16), (.62, -18), (1, 0)))
        s = on(x, .1)
        B.bras(p, "_G", po + np.array((1.5 * s, 2 * s, 2.5 * on(x, .3))) * k + (0, 0, leve), (-.25, .65, -.7), "Torse", .985, ("PBras", "PAvbras"))
        p.r("PMain_G", p=7 * k * on(x, .2), r=8 * k * on(x, .45))

    def robe(p, u, amp=3.0, cyc=2, vent=0.0, gonfle=0.0, voile=0.0):
        """Le manteau pend a l'aplomb sous la ceinture ; les genoux et les chevilles le poussent, la traine reste au sol."""
        Rb = p.monde()[O.i("Bassin")][0]
        ya = math.atan2(Rb[1, 0], Rb[0, 0])
        Rz = eul(0, math.degrees(ya), 0)
        J = [(p.point("Cuisse" + c), 24) for c in ("_G", "_D")] + [(p.point("Jambe" + c), 20) for c in ("_G", "_D")] + [(p.point("Pied" + c), 12) for c in ("_G", "_D")]
        for i, (n, (h, v1, v2)) in enumerate(PANS.items()):
            h = Rz @ h
            for k, v in ((1, v1), (2, v2)):
                nom = "Echarpe%s%d" % (n, k)
                H0 = p.monde()[O.i(nom)][1]
                v = Rz @ v
                f = 0.0
                for q, m_ in J:
                    s = (H0[2] - q[2]) / -v[2]
                    if s < .15 or (s > 1.25 and k == 1):
                        continue
                    w_ = math.exp(-(np.linalg.norm(np.cross(q - H0, h) * (0, 0, 1)) / 42) ** 2)
                    f = max(f, w_ * ((q - H0) @ h + m_ - (v @ h) * min(s, 1.2)) / max(s, .5))
                f = f * f / (f + 8) if f > 0 else 0
                ph = .08 * i + .12 * k
                d = v + h * (f + gonfle * (1.0 + .5 * k)) + np.array((-vent * (.5 + .5 * k), 0, .55 * gonfle * k)) + Rz @ np.array((amp * k * .6 * on(u, ph, cyc), amp * k * .5 * on(u, ph + .25, cyc if cyc < 2 else cyc // 2), 0))
                montre(p, nom, O.bout[O.i(nom)] - O.tete[O.i(nom)], d)
                au_sol(p, (nom,), 24 if k == 1 else (9 if n != "AR" else 26))
        for k in (1, 2):
            v = eul(0, math.degrees(ya) * (1 - .4 * k) + amp * 1.2 * on(u, .1 + .14 * k, 1), 0) @ (TR[k] - TR[k - 1])
            nom = "EcharpeT%d" % k
            H0 = p.monde()[O.i(nom)][1]
            v[2] = max(v[2] - (H0[2] - TR[k - 1][2]) * .8, -abs(v[0]) * 1.2) + .5 * gonfle
            montre(p, nom, TR[k] - TR[k - 1], v)
            au_sol(p, (nom,), 13 if k == 1 else 5)
        if not libres[0]:                                       # les fils dorment, ramasses dans la poitrine
            for i in range(6):
                for q in ("FilH", "FilB"):
                    au_monde(p, "%s%d" % (q, i + 1), p.point("Torse", (-20, 0, 300)), np.eye(3))
        montre(p, "EcharpeVoile", (4, 0, -34), (4 - .30 * vent + voile + .35 * amp * on(u, .2, cyc), .3 * amp * on(u, .4, 1), -34 + .3 * abs(gonfle)))

    libres = [False]

    def repos(p, u, t):
        """Voute sur son aiguille ; les petites mains cousent sans cesse, il leve la tete comme s'il entendait un fil casser."""
        b = on(u, 0, 2)
        x = bosse(u, .52, .60, .74, .84)
        p.d("Bassin", z=-7 + 1.6 * b, y=3.5 * on(u)).r("Bassin", r=1.2 * on(u, .02))
        p.r("Ventre", p=3 + 1.0 * b).r("Torse", p=4 + 1.8 * b - 3 * x, y=2.5 * on(u, .1) + 5 * x)
        p.r("Tete", p=5 + 2.2 * on(u, .08, 2) - 15 * x, y=-7 * on(u, .2) + 22 * x, r=2.5 * on(u, .3) - 9 * x)
        gauche(p, (2 * b, 1 + 2 * on(u, .1), 2 + 2 * b + 7 * x), m_=.4, pi=-6 * b - 14 * x)
        X, d = canne(p, (0, 0, 0), (0, 0, 1.0 * b))
        tient(p, X, d)
        coud(p, u, 5, 1.0 - .75 * bosse(u, .54, .60, .70, .78))
        for c, s in (("_G", 1), ("_D", -1)):
            B.pied(p, c, 6 * s, 1, 0, 0, y=9)
        robe(p, u, 2.2, 2)
    vm, vc, tm, tc = 120.0, 300.0, 48 / 30, 26 / 30

    def marche(p, u, t):
        """Un pas de geant, lourd ; l'aiguille sert de canne et se plante avec le pied gauche."""
        w, c_ = on(u, .02), C(TAU * u)
        p.d("Bassin", y=9 * w, z=-13 + 4.2 * C(2 * TAU * (u - .33)), x=2 * on(u, .1, 2)).r("Bassin", r=4 * w, y=-6 * c_, p=3)
        p.r("Ventre", r=-1.5 * w, y=4 * c_, p=3).r("Torse", r=-5.5 * on(u, -.02), y=8 * C(TAU * (u - .03)), p=6 + 2.6 * C(2 * TAU * (u - .22)))
        p.r("Tete", p=-3 + 4.5 * C(2 * TAU * (u - .30)), y=-5 * C(TAU * (u - .06)), r=3.5 * on(u, -.08))
        m = -C(TAU * (u - .07))
        gauche(p, (30 * m + 4, 3, 7 + 9 * abs(m)), m_=.5, pi=-20 * C(TAU * (u - .16)) * -1)
        x, z, _ = foulee(u - .04, .52, vm * .52 * tm, 34)
        X, d = canne(p, (x + 6, 0, z), (.55 * x, 0, .5 * z))
        tient(p, X, d)
        coud(p, u, 2)
        for c, s in (("_G", 1), ("_D", -1)):
            x, z, r = foulee(u - (0 if s > 0 else .5), .62, vm * .62 * tm, 20, talon=36, avant=-16)
            B.pied(p, c, x + 4, -4, z, r, y=5)
        robe(p, u, 6, 2, 7)

    def course(p, u, t):
        """Il charge, l'aiguille couchee comme une lance ; le manteau vole derriere."""
        w, c_ = on(u, .02), C(TAU * u)
        c2 = C(2 * TAU * (u - .62))
        p.d("Bassin", y=6 * w, z=-24 + 8 * c2).r("Bassin", r=-3 * w, y=-9 * c_, p=13 + 2 * c2)
        p.r("Ventre", y=6 * c_, p=7).r("Torse", r=5 * w, y=9 * C(TAU * (u - .03)), p=11 - 4 * c2)
        p.r("Tete", p=-19 + 5 * C(2 * TAU * (u - .72)), y=-6 * C(TAU * (u - .06)))
        m = -C(TAU * (u - .06))
        gauche(p, (46 * m + 16, 6, 34 + 14 * m), (-.8, .5, .1), .6, -40 - 24 * m)
        G = accompagne(p, "Torse", (44 + 12 * C(TAU * (u - .06)), -116, 206 + 5 * c2))
        tient(p, G, AN(3 + 2.5 * on(u, .1), -7 + 3 * C(2 * TAU * (u - .75))), (-.8, -.5, .2))
        coud(p, u, 1, .8, 6)
        for c, s in (("_G", 1), ("_D", -1)):
            x, z, r = foulee(u - (0 if s > 0 else .5), .38, vc * .38 * tc, 40, talon=56, avant=-10)
            B.pied(p, c, x + 12, -5, z, r, y=4)
        robe(p, u, 7, 2, 30)

    def attaque(p, u, t):
        """Coup d'aiguille : il recule l'epaule, se fend et pousse les cinq metres droit devant.  Contact a 42 %."""
        a = cle(u, (0, 0), (.25, 1), (.33, 1.04), (.42, 0), (1, 0))
        d = cle(u, (0, 0), (.32, 0), (.42, 1), (.52, 1.02), (.64, .9), (.92, 0), (1, 0))
        k = cle(u, (0, 0), (.20, 1), (.72, 1), (.97, 0), (1, 0))
        p.d("Bassin", x=-20 * a + 46 * d, z=-7 - 10 * a - 26 * d).r("Bassin", y=-20 * a + 20 * d, p=-2 * a + 9 * d)
        p.r("Ventre", y=-9 * a + 9 * d, p=3 - 3 * a + 7 * d).r("Torse", y=-17 * a + 21 * d, p=4 - 5 * a + 14 * d, r=5 * a - 5 * d)
        p.r("Tete", y=38 * a - 38 * d, p=5 + 2 * a - 24 * d)
        X0, d0 = canne(p)
        q = cles(u, (0, X0), (.22, (-52, -138, 226)), (.32, (-66, -138, 230)), (.42, (166, -92, 176)), (.52, (170, -90, 172)), (.68, (84, -118, 176)), (1, X0))
        el = cle(u, (0, -30), (.22, -13), (.32, -13), (.42, -20), (.52, -21), (.68, -22), (.86, -50), (1, -60))
        tient(p, X0 * (1 - k) + q * k, d0 * (1 - k) + AN(3 * a + 5 * d, el) * k, np.array((-.75, -.6, -.1)) * (1 - k) + np.array((-.6, -.6, .3)) * k)
        gauche(p, np.array((52, 10, 62)) * a + np.array((-46, 26, 34)) * d, (-.6, .75, -.1), .6, -62 * a + 20 * d)
        coud(p, u, 1, 1 - bosse(u, .1, .25, .6, .9))
        e_ = cle(u, (.26, 0), (.41, 1), (.68, 1), (.88, 0), (1, 0))
        B.pied(p, "_G", 6 + 66 * e_, 1, 20 * bosse(u, .26, .33, .35, .41) + 14 * bosse(u, .68, .76, .80, .88), -12 * bosse(u, .30, .36, .37, .41), y=9 - 5 * e_)
        B.pied(p, "_D", -6 - 6 * a, 1, 0, 34 * d, y=9)
        robe(p, u, 4, 2, -10 * a + 16 * bosse(u, .32, .42, .46, .7))

    def balaye(p, u, t):
        """Balayage : l'aiguille part de derriere lui et fauche tout l'avant, de droite a gauche.  Contact a 46 %."""
        a = cle(u, (0, 0), (.28, 1), (.35, 1.03), (.46, .25), (.54, 0), (1, 0))
        d = cle(u, (0, 0), (.34, 0), (.46, .55), (.56, 1), (.66, 1), (.93, 0), (1, 0))
        k = cle(u, (0, 0), (.18, 1), (.76, 1), (.97, 0), (1, 0))
        p.d("Bassin", x=-10 * a + 18 * d, y=-10 * a + 8 * d, z=-7 - 14 * a - 18 * d).r("Bassin", y=-26 * a + 26 * d, p=4 * d)
        p.r("Ventre", y=-13 * a + 14 * d, p=3 + 6 * d).r("Torse", y=-21 * a + 24 * d, p=4 - 2 * a + 12 * d, r=7 * a - 8 * d)
        p.r("Tete", y=44 * a - 30 * d, p=5 - 6 * a - 12 * d)
        X0, d0 = canne(p)
        q = cles(u, (0, X0), (.16, (20, -150, 190)), (.28, (-52, -168, 196)), (.35, (-60, -164, 194)), (.41, (54, -178, 172)), (.46, (128, -116, 158)), (.52, (140, -26, 158)), (.60, (112, 26, 168)), (.72, (92, -50, 180)), (1, X0))
        ya = cle(u, (0, -14), (.16, -52), (.28, -142), (.35, -148), (.41, -66), (.46, -8), (.52, 44), (.60, 74), (.72, 40), (.88, -4), (1, -8))
        el = cle(u, (0, -66), (.16, -34), (.28, -10), (.35, -8), (.46, -21), (.60, -14), (.72, -20), (.88, -52), (1, -66))
        tient(p, X0 * (1 - k) + q * k, d0 * (1 - k) + AN(ya, el) * k, np.array((-.75, -.6, -.1)) * (1 - k) + np.array((-.4, -.6, .6)) * k)
        gauche(p, np.array((40, -6, 50)) * a + np.array((-40, 40, 46)) * d, (-.5, .8, .1), .6, -50 * a - 10 * d)
        coud(p, u, 1, 1 - bosse(u, .1, .25, .6, .9))
        e_ = cle(u, (.30, 0), (.45, 1), (.72, 1), (.92, 0), (1, 0))
        B.pied(p, "_G", 6 + 30 * e_, 1 + 14 * e_, 15 * bosse(u, .30, .37, .39, .45) + 11 * bosse(u, .72, .80, .84, .92), y=9 + 14 * e_)
        B.pied(p, "_D", -6 - 14 * a, 1 + 6 * a, 0, 24 * d, y=9 + 10 * a - 16 * d)
        robe(p, u, 4, 2, 4 * d)

    def bond(p, u, t):
        """Il se ramasse, saute droit, le manteau s'ouvre, et retombe de tout son poids.  Contact a 62 %."""
        c_ = cle(u, (0, 0), (.20, 1), (.26, .96), (.32, 0), (1, 0))
        v_ = max(0.0, 1 - ((u - .465) / .155) ** 2) if .31 < u < .62 else 0.0
        l = cle(u, (.58, 0), (.655, 1), (.72, .92), (.96, 0), (1, 0))
        ai = bosse(u, .27, .36, .58, .68)
        fr = bosse(u, .62, .64, .68, .80) * S(TAU * t * 8)
        h = 175 * v_
        p.d("Bassin", x=-6 * c_ + 8 * l, z=-7 - 62 * c_ - 58 * l + h + 1.5 * fr).r("Bassin", p=16 * c_ - 6 * ai + 17 * l)
        p.r("Ventre", p=3 + 8 * c_ - 6 * ai + 9 * l).r("Torse", p=4 + 14 * c_ - 14 * ai + 18 * l)
        p.r("Tete", p=5 - 22 * c_ + 10 * ai - 26 * l + 2 * fr)
        X0, d0 = canne(p)
        k = cle(u, (0, 0), (.20, .9), (.27, 1), (.80, 1), (.98, 0), (1, 0))
        S0 = p.point("Torse", (0, 0, 262))
        q = cles(u, (0, X0), (.20, S0 + (34, -122, -52)), (.30, S0 + (40, -118, -6)), (.42, S0 + (44, -112, 66)), (.54, S0 + (52, -110, 60)), (.62, S0 + (96, -96, -30)), (.72, S0 + (92, -96, -26)), (1, X0))
        el = cle(u, (0, -72), (.20, -16), (.32, -20), (.42, -52), (.54, -56), (.62, -36), (.72, -36), (.9, -66), (1, -74))
        tient(p, X0 * (1 - k) + q * k, d0 * (1 - k) + AN(-4, el) * k, np.array((-.75, -.6, -.1)) * (1 - k) + np.array((-.6, -.7, .2)) * k)
        gauche(p, np.array((-34, 10, 26)) * c_ + np.array((20, 40, 96)) * ai + np.array((34, 26, 10)) * l, (-.6, .8, .1), .6, 30 * c_ - 70 * ai + 10 * l)
        coud(p, u, 1, 1 - bosse(u, .05, .2, .8, .95), 14 * ai)
        for c, s, f in (("_G", 1, .0), ("_D", -1, .02)):
            pl = bosse(u, .30, .42 + f, .47, .62 - f)
            B.pied(p, c, 6 * s - 16 * pl + 10 * l * s, 1 + 10 * l + 5 * pl, h + 30 * pl, 34 * bosse(u, .24, .31, .36, .48) + 14 * pl, y=9 + 6 * l)
        robe(p, u, 3, 2, 0, 32 * bosse(u, .42, .56, .62, .78) + 14 * l, 6 * c_)

    def fils(p, u, X0, pts):
        """Les six fils : caches sous le manteau, ils sortent du chas, se plantent autour et se tendent."""
        for i in range(6):
            nH, nB = "FilH%d" % (i + 1), "FilB%d" % (i + 1)
            H = p.point("Torse", (-20, 0, 300))
            m_ = cle(u, (.29, 0), (.35, 1), (.86, 1), (.90, 0), (1, 0))      # monte au chas
            s = cle(u, (.375 + .012 * i, 0), (.44 + .012 * i, 1), (.76, 1), (.845, 0), (1, 0))
            Hw = H * (1 - m_) + X0 * m_
            au_monde(p, nH, Hw, np.eye(3))
            au_monde(p, nB, Hw * (1 - s) + pts[i] * s, np.eye(3))
    ETO_ = np.array([(118 + r * math.cos(math.radians(a)), -40 + r * math.sin(math.radians(a)), -4.0) for a, r in ((8, 250), (62, 235), (118, 260), (184, 270), (244, 240), (306, 245))])

    def appel(p, u, t):
        """Il leve l'aiguille a deux bras, la plante devant lui ; les fils jaillissent du chas, se plantent en etoile et se tendent.  Plantee a 34 %, fils tendus a 46 %."""
        a = cle(u, (0, 0), (.18, 1), (.27, 1.05), (.34, 0), (1, 0))
        d = cle(u, (0, 0), (.27, 0), (.34, 1), (.44, .92), (.80, .85), (.95, 0), (1, 0))
        tire = cle(u, (.42, 0), (.50, 1), (.74, 1.1), (.84, 0), (1, 0))
        k = cle(u, (0, 0), (.14, 1), (.86, 1), (.99, 0), (1, 0))
        vi = S(TAU * t * 9) * bosse(u, .34, .36, .42, .52) + .6 * S(TAU * t * 7) * bosse(u, .46, .52, .70, .82)
        p.d("Bassin", x=-10 * a + 18 * d - 12 * tire, z=-7 + 4 * a - 26 * d - 8 * tire).r("Bassin", p=-6 * a + 12 * d - 9 * tire, y=-4 * a)
        p.r("Ventre", p=3 - 6 * a + 8 * d - 5 * tire).r("Torse", p=4 - 12 * a + 14 * d - 12 * tire + .5 * vi, y=-8 * a + 6 * d)
        p.r("Tete", p=5 - 12 * a - 6 * d - 12 * tire + vi, y=6 * a)
        X0, d0 = canne(p)
        pt = cles(u, (0, AI0), (.18, (104, -66, 128)), (.27, (106, -58, 146)), (.34, (118, -40, -34)), (.86, (118, -40, -34)), (.93, (108, -80, 34)), (1, AI0))
        dd = cles(u, (0, U0), (.18, (.12, .06, -1)), (.27, (.10, .06, -1)), (.34, (.10, .05, -1)), (.86, (.10 + .0, .05, -1)), (1, U0))
        dd = unit(dd + np.array((.012 * vi, .008 * vi, 0)) + np.array((.05, 0, 0)) * tire)
        tient(p, X0 * (1 - k) + (pt - dd * LG_) * k, d0 * (1 - k) + dd * k, np.array((-.75, -.6, -.1)) * (1 - k) + np.array((-.5, -.85, .1)) * k)
        gauche(p, np.array((58, -14, 128)) * a + np.array((66, 4, 44)) * d + np.array((14, 16, 26)) * tire, (-.4, .85, .1), .7, -96 * a - 58 * d - 26 * tire + 3 * vi)
        coud(p, u, 1, 1 - bosse(u, .05, .2, .8, .95), 10 * tire)
        e_ = cle(u, (.20, 0), (.33, 1), (.84, 1), (.96, 0), (1, 0))
        B.pied(p, "_G", 6 + 34 * e_, 1 + 6 * e_, 18 * bosse(u, .20, .27, .29, .335) + 10 * bosse(u, .84, .89, .92, .965), y=9 + 6 * e_)
        B.pied(p, "_D", -6 - 6 * e_, 1, 0, 12 * d, y=9)
        robe(p, u, 3, 2, 0, 14 * bosse(u, .34, .40, .46, .62) + 6 * tire)
        X = p.point("Aiguille", CHAS)
        fils(p, u, X, ETO_)

    def mort(p, u, t):
        """La poitrine cede : il titube sur l'aiguille, tombe a genoux, l'aiguille lui echappe, il s'effondre en avant sous son manteau."""
        s_ = bosse(u, .0, .06, .11, .22)
        g1 = cle(u, (.12, 0), (.27, .42), (.34, .40), (.50, 1), (1, 1))      # a genoux
        a = cle(u, (.55, 0), (.78, 1), (.82, .955), (.87, 1), (1, 1))         # vers l'avant
        q = doux(u, .30, .50)
        fr = bosse(u, .50, .515, .54, .64) * S(TAU * t * 7) + bosse(u, .78, .80, .83, .93) * S(TAU * t * 7)
        p.d("Bassin", x=-16 * s_ - 6 * g1 - 16 * a, z=-7 - 8 * s_ - 112 * g1 - 16 * a + 1.2 * fr, y=4 * bosse(u, .12, .24, .32, .46)).r("Bassin", p=-7 * s_ + 6 * g1 + 34 * a, r=4 * bosse(u, .12, .24, .32, .46))
        p.r("Ventre", p=3 - 10 * s_ + 8 * g1 + 15 * a).r("Torse", p=4 - 17 * s_ + 12 * g1 + 12 * a, y=10 * s_ + 4 * a, r=-6 * s_ + 5 * a)
        p.r("Tete", p=5 - 24 * s_ + 14 * g1 - 12 * a + 2 * fr, r=8 * g1, y=10 * a)
        for c, s in (("_G", 1), ("_D", -1)):
            B.pied(p, c, 6 * s - 20 * q * (1 if s > 0 else 1.0), 1 + 4 * q, 2 * q, 58 * q, y=9)
            vers_(p, "Cuisse" + c, (.88, .36 * s, -.24), q)
            vers_(p, "Jambe" + c, (-.95, .05 * s, -.17), q)
            local_(p, "Pied" + c, q, 52, 0, 0)
        # main droite et aiguille
        lache = doux(u, .52, .58)
        X0, d0 = canne(p, (0, 0, 0), (0, 0, -40 * g1))
        tient(p, X0, d0)
        gauche(p, np.array((26, -60, 74)) * s_ + np.array((44, -66, 78)) * bosse(u, .12, .24, .46, .62), (-.5, .85, -.1), .7, -60 * bosse(u, .0, .08, .46, .62))
        for c, s in (("_G", 1), ("_D", -1)):
            vers_(p, "Bras" + c, (.80, .56 * s, -.34), a)
            vers_(p, "Avbras" + c, (.97, .10 * s, -.13), a)
            p.mele("Main" + c, a, -58, 12 * s, 0)
        coud(p, u, 5, 1 - doux(u, .40, .60))
        for c, s in (("_G", 1), ("_D", -1)):
            vers_(p, "PBras" + c, (.62, .60 * s, -.50), a)
            vers_(p, "PAvbras" + c, (.90, .30 * s, -.10), a)
        if u > .52:
            m_ = cle(u, (.52, 0), (.74, 1), (1, 1))
            m2 = m_ * m_ * (1.0 if u < .74 else 1.0)
            d1 = unit(np.array((.62, -.78, -.012)))

            T0 = tomb_[0] if tomb_[0] is not None else X0
            T1 = np.array((104.0, -176, 9 + 7 * bosse(u, .74, .77, .78, .82)))
            k = m2
            Rk = tourne(tomb_[1], unit(tomb_[1] * (1 - k) + d1 * k + np.array((.3, -.5, 0)) * k * (1 - k))) @ tomb_[2]
            au_monde(p, "Aiguille", T0 * (1 - k) + T1 * k, Rk)
        robe(p, u, 2 * (1 - q), 2, 0, 10 * bosse(u, .34, .46, .52, .66) + 12 * q + 16 * bosse(u, .60, .74, .80, .92), 14 * a)
    tomb_ = [None, None, np.eye(3)]
    p_ = Pose(O)                                                # place de l'aiguille quand il la lache
    tomb_[0], tomb_[1] = np.array(GR), np.array(U0)
    mort(p_, .52, .52 * 2.6)
    tomb_[0], tomb_[1] = p_.point("Aiguille", GR), unit(p_.point("Aiguille", AI0) - p_.point("Aiguille", GR))
    tomb_[2] = p_.monde()[O.i("Aiguille")][0].copy()
    clips = [Clip("Repos", 5.0, repos), Clip("Marche", tm, marche, vitesse=vm), Clip("Course", tc, course, vitesse=vc), Clip("Attaque", 1.3, attaque, False), Clip("Attaque2", 1.6, balaye, False), Clip("Bond", 1.5, bond, False), Clip("Appel", 2.4, appel, False), Clip("Mort", 2.6, mort, False)]
    raideur(M_, O, W, clips, {"Pied_G": tuple(B.BO), "Pied_D": tuple(B.BO * (1, -1, 1))}, e)
    detache(M_, O, W, clips, 100, np.isin(e, ("TETE", "LANT", "ECH", "AVG", "AVD", "AIG", "AID", "CAGE", "P1", "P2", "P3", "P4", "P5", "P6")))
    dit_portee(O, clips[3:7], "Aiguille", AI0)
    return "C_Ravaudeur", M_, O, W, clips


VUES["ravaudeur"] = dict(vues=((-90, 5), (-38, 40)), n=8, px=(330, 330), cadre=((40, 0, 215), 660))


# ================================================================== planche commune
RANGS = ((("decousu", 175), ("flecheur", 170), ("tisserelle", 165), ("suintant", 150), ("nocturin", 215), ("taupard", 190)),
         (("lainier", 195), ("cornebrousse", 300), ("fouisson", 190), ("caquet", 140), ("levraut", 120), ("", 120)))


def planche_betes3(e=1.36, az=-52, el=20):
    """Les onze petites a la meme echelle, sur deux rangs ; le Ravaudeur a part, echelle reduite, avec un champion de 200 cm."""
    from mathutils import Vector
    VITE[0] = True

    def nom_(cam, texte, c, haut, taille, ae):
        fo = bpy.data.curves.new("t", "FONT")
        fo.body, fo.size, fo.align_x = texte, taille, "CENTER"
        to = bpy.data.objects.new("t", fo)
        bpy.context.collection.objects.link(to)
        to.rotation_euler = cam.rotation_euler
        a, b = math.radians(ae[0]), math.radians(ae[1])
        v = Vector((math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b)))
        hau = Vector((-math.sin(b) * math.cos(a), -math.sin(b) * math.sin(a), math.cos(b)))
        to.location = Vector([float(q) for q in c]) + v * 900 - hau * haut

    def boite(X, ae):
        a, b = math.radians(ae[0]), math.radians(ae[1])
        D = np.array((-math.sin(a), math.cos(a), 0))
        H = np.array((-math.sin(b) * math.cos(a), -math.sin(b) * math.sin(a), math.cos(b)))
        x, y = X @ D, X @ H
        return D * (x.min() + x.max()) / 2 + H * (y.min() + y.max()) / 2, np.ptp(x), np.ptp(y)

    G_ = []
    for rang, haut, bas in ((RANGS[0], 205, 50), (RANGS[1], 195, 50)):
        L_ = []
        for nom, larg in rang:
            w, h = int(larg * e), int((haut + bas) * e)
            s, cam = scene((w, h))
            cx, cy, n_ = 0.0, 0.0, "Champion 2 m"
            if nom:
                n_, M_, O, W, clips = BETES[nom]()
                o = objet(M_)
                X = deforme(M_, O, W, pose_a(O, clips[0], .12))[0]
                pose_objet(o, X)
                d = np.array((-math.sin(math.radians(az)), math.cos(math.radians(az))))
                k = X[:, :2] @ d
                cx, cy = d * (k.min() + k.max()) / 2
                n_ = n_[2:]
            else:
                BV.bonhomme(0, 0)
            c = (cx, cy, (haut - bas) / 2 / math.cos(math.radians(el)))
            vise(cam, c, az, el, max(w, h) / e)
            nom_(cam, n_, c, (haut + bas) / 2 - 12, 17, (az, el))
            L_.append(rend(os.path.join(SQ.PREVIEW, "_f%d.png" % os.getpid())))
        G_.append(np.concatenate(L_, 1))
    lg = min(q.shape[1] for q in G_)
    G_ = np.concatenate([q[:, :lg] for q in G_[::-1]], 0)       # images du bas vers le haut
    n_, M_, O, W, clips = BETES["ravaudeur"]()
    H_, L_ = G_.shape[0], []
    for i, ae, w in ((0, (-42, 12), 500), (1, (-42, 56), 500)):
        X = deforme(M_, O, W, pose_a(O, clips[i], .12))[0]
        s, cam = scene((w, H_))
        o = objet(M_)
        pose_objet(o, X)
        BV.bonhomme(190, 40)
        c, lx, ly = boite(np.concatenate([X[(~np.isin(etiquettes(M_), ("P1", "P2", "P3", "P4", "P5", "P6")))], [(190, 70, 0), (190, 10, 200)]]), ae)
        k = max(lx * 1.06 / w, ly * 1.16 / H_)
        vise(cam, c, ae[0], ae[1], k * max(w, H_))
        cam.data.clip_end = 20000
        nom_(cam, "Ravaudeur (reduit)" if not i else "vue du jeu", c, k * (H_ / 2 - 14), 17 * k * e, ae)
        L_.append(rend(os.path.join(SQ.PREVIEW, "_f%d.png" % os.getpid())))
    ecris("planche_betes3", np.concatenate([G_] + L_, 1))
    log("planche_betes3")


# ------------------------------------------------------------------ lancement
def lance(A):
    os_, gros_ = "os" in A, "gros" in A
    quoi = [a[2:] for a in A if a.startswith("c=")]
    if A and A[0] == "planche":
        return planche_betes3()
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
