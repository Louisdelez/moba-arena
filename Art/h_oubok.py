"""Oubok, le Souffle-Venin : chasseur-rainette des tourbieres de Sel-Morne, sarbacane-fleur et cape de nenuphars (voir CHAMPIONS.md, 21).

Lancer : blender -b --factory-startup -P Art/h_oubok.py -- croquis21 | champion21 | arme21
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from heros4 import *
from anatomie import PASS
from blib import Nodes
from armes import acier_, bagues, braise_, courbe, filet_, miroir, poignee, ruban_, tranche
from h_marla import baudrier, colle_a, dents_, gaine, motif, seul, tendre, tourne, voir

brancher(sys.modules[__name__])

VERT, MOUSSE, ORANGE, CREME, ENCRE = A3(.105, .330, .060), A3(.030, .150, .070), A3(.880, .235, .012), A3(.600, .520, .200), A3(.012, .014, .018)


# ------------------------------------------------------------------ Peau de rainette
def peau_grenouille():
    """Peau humide ; l'alpha de la couleur par sommet dit ou se posent les pois noirs, nets quelle que soit la maille."""
    m = peau4("frog", rough=.26, doux=.45)
    p = PASS[m.name]
    k = object.__new__(Nodes)
    k.m, k.t = m, p["tree"]
    masque = k.n("Attribute", attribute_name="peint").outputs["Alpha"]
    tot = None
    for e, r0, sd in ((.185, .33, 0.0), (.40, .27, 7.0)):                          # grands pois et petits points entre eux
        mp = k.n("Mapping")
        k.l(k.n("TexCoord").outputs["Object"], mp.inputs[0])
        mp.inputs["Scale"].default_value = (e, e, e * .86)
        mp.inputs["Location"].default_value = (sd, sd * .7, sd * .3)
        vo = k.n("TexVoronoi", feature="F1")
        vo.inputs["Scale"].default_value = 1.0
        vo.inputs["Randomness"].default_value = .82
        k.l(mp.outputs[0], vo.inputs["Vector"])
        d = k.math("ADD", vo.outputs["Distance"], k.math("MULTIPLY", k.math("SUBTRACT", k.noise(.55, 2, seed=sd), .5), .22))
        s = k.ramp(d, r0 + .035, r0)
        tot = s if tot is None else k.math("MAXIMUM", tot, s)
    p["C"] = k.mix(k.math("MULTIPLY", tot, k.ramp(masque, .35, .65)), p["C"], tuple(ENCRE))
    m.diffuse_color = (.20, .48, .12, 1)
    return m


def robe(o, tete=False):
    """Couleurs : dos orange, flancs et membres verts, gorge et ventre creme, mains et pieds orange ; pois sur le dos et les membres."""
    P = getV(o)
    r = P - E0
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
    c = np.tile(VERT, (len(P), 1))
    if tete:
        c = melange(c, ORANGE, sstep(-1.0, 3.4, r[:, 2] + .25 * r[:, 1] * 0 + .6 * sstep(4, 0, x)) * sstep(-11.8, -9.0, r[:, 1]))
        c = melange(c, ORANGE * (1.0, 1.25, 1.4), sstep(2.6, 4.6, r[:, 2]) * .6)
        c = melange(c, CREME, sstep(-4.6, -5.9, r[:, 2]))
        c = melange(c, ORANGE * (1.05, 1.35, 1.5), sstep(-6.4, -9.4, r[:, 2]) * sstep(8.5, 4.5, x) * .92)                                             # le sac a venin luit sous la gorge
        c = melange(c, MOUSSE * .55, np.exp(-((r[:, 2] + 3.9 + .05 * x) / .80) ** 2) * sstep(9.9, 8.6, x) * .95)            # bande sombre au ras de la bouche
        c = melange(c, ENCRE, np.exp(-((r[:, 2] - .9 - .10 * (r[:, 1] + 6)) / .85) ** 2) * sstep(4.0, 6.0, x) * sstep(-6.5, -2, r[:, 1]) * .9)     # trait noir derriere l'oeil
        a = sstep(-3.4, -1.6, r[:, 2]) * sstep(-10.6, -8.6, r[:, 1])
    else:
        tr = (x < 19) & (z > 84)
        c = melange(c, ORANGE, np.where(tr, sstep(.5, 5.5, y) * sstep(84, 100, z), 0))
        c = melange(c, CREME, np.where(tr, sstep(-3.0, -7.5, y) * sstep(15, 10, x), 0))
        c = melange(c, ORANGE * (1.05, 1.35, 1.5), sstep(146, 153, z) * (x < 11) * sstep(2.0, -3.0, y) * .92)                                        # gorge
        c = melange(c, ORANGE * (1.0, 1.4, 2.0), np.where(tr, np.exp(-((x - 10.5) / 1.9) ** 2) * sstep(0, -5, y) * sstep(98, 106, z) * sstep(146, 138, z) * .75, 0))    # lisere orange entre ventre et flanc
        br = sstep(19, 24, x) * (z > 90)
        c = melange(c, MOUSSE, br * (np.sin(z * .62) > .35) * .85)
        c = melange(c, ORANGE, sstep(116, 108, z) * (x > 34))                                                                                    # avant-bras et mains
        jb = z < 84
        c = melange(c, MOUSSE, jb * (np.sin(z * .52 + 1) > .40) * .85)
        c = melange(c, ORANGE, sstep(26, 15, z))
        a = np.where(tr, sstep(-2.5, 2.0, y), .9) * (1 - sstep(107, 103, z) * (x > 34)) * sstep(10, 16, z)
    set_col(o, "peint", np.concatenate([np.clip(c, 0, 1), np.clip(a, 0, 1)[:, None]], 1).astype(np.float32))
    return o


# ------------------------------------------------------------------ Matieres
def matieres_():
    y, x = np.meshgrid((np.arange(512) + .5) / 512, (np.arange(512) + .5) / 512, indexing="ij")
    motif("tisse", ((np.abs(((x + y) * 4) % 1 - .5) < .16) ^ (np.abs(((x - y) * 4) % 1 - .5) < .16)).astype(np.float32))
    mats3(nenu=((.026, .150, .060), dict(soie=1)), nenu_c=((.110, .290, .050), dict(soie=1)), nenu_f=((.300, .270, .040), dict(soie=1)), envers=((.250, .060, .100), dict(soie=1)), pagne=((.420, .110, .014), dict(soie=1)), jonc=((.300, .220, .085), dict(soie=1)), tourbe=((.075, .052, .038), dict(soie=1)),
          roseau=((.370, .285, .085), dict(rough=.42, edge=1.6, scale=.06, ao=6, bump=.10, cavity=.9)), racine=((.105, .052, .030), dict(rough=.62, edge=1.8, scale=.06, ao=7, bump=.25, cavity=.95)), calebasse=((.430, .200, .045), dict(rough=.36, edge=1.6, scale=.05, ao=6, bump=.08, cavity=.9)),
          corde=((.300, .200, .095), dict(rough=.85, edge=1.0, scale=.2, ao=4, bump=.1, cavity=1.0)), fleur=((.900, .200, .010), dict(soie=1)), fleur_c=((.960, .520, .060), dict(soie=1)), lotus=((.760, .270, .370), dict(soie=1)), os=((.500, .370, .185), dict(rough=.5, edge=1.4, scale=.06, ao=6, bump=.08, cavity=.95)), nerv=((.330, .450, .110), dict(rough=.6, edge=.4, bump=0, cavity=.1)),
          lueur=((1.0, .40, .015), dict(glow=1)), iris=((1.0, .56, .03), dict(glow=1)), eclat=((1.0, 1.0, 1.0), dict(glow=1)))
    brode("pagne", "tisse", 7.0, (.760, .420, .060), (2.0, 12.0), .0, .8, .6)
    brode("jonc", "tisse", 3.2, (.130, .080, .030), None, .0, .7)
    acier_("os_d", (.560, .450, .270), metal=.05, rough=.35, lo=.70, hi=1.25)
    acier_("corps", (.060, .050, .040), metal=.3, rough=.45)
    acier_("cuivre", (.360, .150, .050), rough=.34)
    braise_("venin_b", (1.0, .36, .015))
    braise_("venin_c", (1.0, .80, .25))
    M["frog"] = peau_grenouille()
    M["crin"].diffuse_color = (.35, .5, .15, 1)


# ------------------------------------------------------------------ Outils
def nenuphar(c, nrm, tige, R, mat="nenu", trim="nenu_c", coupe=.16, creux=.10, onde=.05, seed=0, nerv=7, t="cape", wave=.4, bord=.55, nu=30):
    """Feuille de nenuphar : disque fendu cote tige, bord ourle, nervures en etoile."""
    g = np.random.default_rng(seed)
    c, n_ = np.asarray(c, float), unit(nrm)
    a = np.asarray(tige, float)
    a = unit(a - n_ * (a @ n_))
    b = np.cross(n_, a)
    ph = g.uniform(0, TAU, 3)

    def f(u, w, h=0.0):
        th = PI * coupe + (TAU - TAU * coupe) * u
        r = R * (.04 + .96 * w) * (1 + .035 * np.sin(th * 5 + ph[0]))
        z = -creux * R * w ** 2 + onde * R * np.sin(th * 3 + ph[1]) * w ** 2 + .035 * R * np.sin(th * 9 + ph[2]) * w ** 3 + h
        return c + a * (np.cos(th) * r)[..., None] + b * (np.sin(th) * r)[..., None] + n_ * z[..., None]
    G = f(*np.meshgrid(np.linspace(0, 1, 49), np.linspace(0, 1, 9)))
    L = [tag(coque(G, mat, trim, tuple(c - n_ * 40), .45, bord, .16, .12, -.2, nu, 6, False, (1, 1, 1, 1), True, doublure="envers", angle=24), t, wave)]
    for i in range(nerv):
        u = (i + .5) / nerv
        w = np.linspace(.04, .93, 7)
        L.append(tag(net(tube(f(np.full(7, u), w, .62), np.linspace(.55, .10, 7), 4, M["nerv"]), 24), t, wave))
    L.append(tag(net(H.blob(tuple(c + n_ * .4), (R * .07,) * 3, "nerv", sub=1), 20), t, wave))
    return L


def crane(c, n, s=1.0, haut=(0, 0, 1)):
    """Petit crane de rongeur ou d'oiseau, vide, oeil sombre."""
    c, n = np.asarray(c, float), unit(n)
    h = unit(np.asarray(haut, float) - n * (np.asarray(haut, float) @ n))
    e = np.cross(n, h)
    L = [net(tube([c - n * 1.5 * s, c - n * .2 * s, c + n * 1.2 * s - h * .4 * s, c + n * 2.9 * s - h * 1.0 * s], [.75 * s, 1.75 * s, 1.35 * s, .35 * s], 9, M["os"]), 26)]
    for q in (1, -1):
        L.append(net(H.blob(tuple(c + n * 1.05 * s + e * q * .82 * s + h * .72 * s), (.74 * s,) * 3, "corps", sub=1), 0))
        L.append(net(tube([c + n * .9 * s + e * q * .7 * s - h * 1.1 * s, c + n * 1.7 * s + e * q * .4 * s - h * 1.75 * s], [.30 * s, .06 * s], 4, M["os"]), 20))
    return L


def plume(c, d, n, L_, w, mats_=("fleur", "nenu")):
    """Plume : penne, barbes en deux tons, pointe noire."""
    c, d, n = np.asarray(c, float), unit(d), unit(n)
    n = unit(n - d * (n @ d))
    e = np.cross(d, n)
    L = [petale(c, d, n, L_, w * .80, mats_[0], None, .0, .26, .10, 8, 5, pointu=1.0), petale(c + d * L_ * .50, d, n, L_ * .56, w * .86, mats_[1], None, .0, .40, .10, 6, 5, pointu=1.0),
         net(tube([c - d * 1.6, c + d * L_ * .5, c + d * L_ * .96], [.42, .40, .10], 5, M["os"]), 24)]
    for t, s in ((.34, 1), (.58, -1), (.72, 1)):                                    # barbes ouvertes
        p = c + d * L_ * t + e * s * w * .26
        L.append(net(pointe([p, p + d * L_ * .10 + e * s * w * .20, p + d * L_ * .20 + e * s * w * .24], w * .13, .03, mats_[0] if t < .5 else mats_[1], 5, 4, (tuple(n), .45)), 18))
    return L


# ------------------------------------------------------------------ La sarbacane
def souffle_fleur():
    """Longue sarbacane de roseau tenue par une racine ; reservoir en calebasse, pavillon en fleur carnivore."""
    L = []
    zc = 9.5
    ax = lambda y: A3(.35 * math.sin(y * .06), y, zc + .0011 * (y + 10) ** 2 * (1 if y < -10 else .5))
    Y_ = np.array((34, 24, 8, -10, -28, -46, -62.0))
    P = np.array([ax(y) for y in np.linspace(34, -62, 34)])
    r = np.interp(np.linspace(34, -62, 34)[::-1], [-62, -30, 10, 34], [2.35, 2.75, 3.0, 2.5])[::-1]
    L.append(net(tube(P, r, 12, M["roseau"]), 26))
    for i, y in enumerate((22, 5.5, -13, -31, -48)):                                # noeuds du roseau et ligatures
        p, q = ax(y), ax(y - 1.8)
        rr = np.interp(y, [-62, 34], [2.5, 3.0])
        L.append(net(tube([ax(y + 1.1), ax(y + .4), ax(y - .4), ax(y - 1.1)], [rr * 1.02, rr * 1.30, rr * 1.30, rr * 1.02], 12, M["roseau"]), 22))
        if i in (0, 2, 4):
            s = np.linspace(0, TAU * 5, 56)
            yy = y - 2.0 - s / (TAU * 5) * 4.6
            L.append(net(tube(np.stack([ax(0)[0] * 0 + np.cos(s) * (rr + .35) + np.array([ax(t)[0] for t in yy]), yy, np.array([ax(t)[2] for t in yy]) + np.sin(s) * (rr + .35)], 1), .50, 4, M["fleur" if i != 2 else "corde"]), 24))
    # Embout de corne et lunette de cuivre
    L.append(net(tube([ax(33), ax(36), ax(39.5), ax(41)], [2.7, 2.1, 3.0, 3.3], 12, M["os_d"]), 24))
    L.append(net(tube([ax(31), ax(33.4)], [3.2, 3.2], 12, M["cuivre"]), 22))
    # Racine : poignee, vrilles autour du tube
    L.append(poutre([(0, 3.5, 7.6), (0, 1.0, 3.4), (0, .3, -2.0), (0, 1.6, -7.6), (.4, 4.6, -12.5)], [2.3, 2.0, 1.95, 2.0, 1.3], [3.4, 2.6, 2.5, 2.7, 1.8], "racine", (0, 1, 0), 2.4, 11, 18, 26))
    L.append(net(pointe([(.4, 4.0, -11.5), (.8, 7.0, -15.5), (.2, 6.0, -19.0), (-1.0, 3.5, -19.5)], 1.6, .15, "racine", 10, 6, None, [1, .8, .55, .1]), 26))
    for z in (2.6, .2, -2.2, -4.6):
        L.append(poutre([(0, .5, z + .9), (0, .5, z - .9)], [2.35], [2.95], "corde", (0, 1, 0), 3, 11, 3, 22))
    g = np.random.default_rng(5)
    for s, y0, y1, tr, r0 in ((1, 3.5, -20, 1.6, 1.25), (-1, 3.5, -16, 1.4, 1.15), (1, 3.5, 21, 1.35, 1.10), (-1, 3.5, 17, 1.1, 1.0)):
        a = np.linspace(-PI / 2, -PI / 2 + s * TAU * tr, 26)
        y = np.interp(np.linspace(0, 1, 26), [0, 1], [y0, y1])
        rr = np.interp(np.linspace(0, 1, 26), [0, .12, 1], [2.4, 3.35, 3.2])
        Q = np.array([ax(t) for t in y]) + np.stack([np.cos(a) * rr, 0 * a, np.sin(a) * rr], 1)
        L.append(net(tube(Q, np.interp(np.linspace(0, 1, 26), [0, .7, 1], [r0, r0 * .62, .12]), 6, M["racine"]), 26))
    L.append(net(tube(spline([(0, -3.0, 6.2), (0, -8.2, 2.4), (0, -7.0, -2.8), (0, -2.0, -5.6)], 14), .72, 6, M["racine"]), 24))       # pontet
    L.append(net(pointe([(0, -2.2, 4.2), (0, -4.0, 1.8), (0, -3.0, -.4)], .7, .1, "os_d", 6, 5), 16))
    # Calebasse de venin : panse, fenetre qui luit, bouchon, tuyau
    c = A3(0, -17.5, -.6)
    L.append(net(tube([c + (0, -6.6, -2.0), c + (0, -6.2, -2.0), c + (0, -3.6, -1.6), c, c + (0, 4.2, 1.0), c + (0, 7.0, 2.2), c + (0, 9.6, 3.4), c + (0, 11.2, 4.2)], [.6, 3.4, 6.4, 7.3, 5.6, 3.4, 2.9, 2.0], 14, M["calebasse"]), 26))
    for s in (1, -1):
        w = c + A3(s * 6.3, -.8, -.2)
        L += [net(q, 20) for q in cabochon(tuple(w), 3.4, 3.4, "venin_b", "cuivre", (s, -.12, -.03), 1.6, 14, 1.0)]
        for y, z, q in ((-1.2, -1.2, .55), (.7, .4, .75), (-.3, 1.5, .40)):
            L.append(net(H.blob(tuple(w + (s * 1.4, y, z)), (q, q, q), "venin_c", sub=1), 0))
    a = np.linspace(0, TAU, 25)
    for y, r_ in ((-4.4, 6.2), (5.4, 5.3)):
        L.append(net(tube(c + np.stack([np.cos(a) * r_, 0 * a + y, np.sin(a) * r_ + y * .3], 1), .55, 5, M["corde"]), 24))
    L.append(net(tube([ax(-14) - (0, 0, 2.2), c + (0, 1.5, 6.5)], [1.6, 1.9], 8, M["cuivre"]), 22))
    L.append(net(tube(spline([c + (0, -6.2, -2.0), c + (0, -11.0, -1.2), c + (0, -14.0, 3.0), c + (0, -14.5, 8.0)], 14), .85, 7, M["racine"]), 24))
    for i in range(3):                                                              # gouttes de venin
        L.append(net(pointe([c + (.4 - i * .5, -2 + i * 2.0, -6.4), c + (.4 - i * .5, -2 + i * 2.0, -8.0 - i % 2), c + (.4 - i * .5, -2 + i * 2.0, -9.4 - 1.6 * (i % 2))], .75, .15, "venin_b", 6, 5, None, [.25, .55, 1.0]), 12))
    # Pavillon : fleur carnivore, cinq grands petales inegaux, dents molles, gorge ardente
    b, d = ax(-61), unit(ax(-62) - ax(-58))
    L.append(net(tube([b - d * 5, b - d * 1, b + d * 3.0, b + d * 6.5], [2.7, 3.4, 5.0, 6.2], 12, M["nenu"]), 24))
    L.append(net(H.blob(tuple(b + d * 6.3), (5.3, 2.4, 5.3), "venin_b", sub=2), 0))
    L.append(net(H.blob(tuple(b + d * 7.8), (2.7, 1.8, 2.7), "venin_c", sub=2), 0))
    u_ = unit(np.cross(d, (1, 0, 0)))
    for i in range(6):
        q = i * TAU / 6 + PI / 2
        e = A3(1, 0, 0) * math.cos(q) + (u_ if u_[2] > 0 else -u_) * math.sin(q)
        l = 17.5 if i == 0 else 14.0 if i in (1, 5) else 12.0
        p0 = b + d * 4.4 + e * 4.4
        L.append(petale(p0, unit(d * .72 + e * .78), unit(e - d * .5), l, 8.6, "fleur", "fleur_c", .55 if i else .30, .55, .45, 11, 9, bord=.5))
        L.append(net(tube([p0 + unit(d * .72 + e * .78) * l * k_ - unit(e - d * .5) * (.55 if i else .30) * 0 + unit(-e + d * .3) * .4 for k_ in (.05, .35, .6)], [.55, .40, .08], 4, M["venin_c"]), 0))
        for s in (1, -1):
            f = e * math.cos(.42 * s) + np.cross(d, e) * math.sin(.42 * s)
            L.append(net(pointe([b + d * 5.6 + f * 5.2, b + d * 9.6 + f * 5.4, b + d * 12.4 + f * 3.4], .75, .05, "os_d", 6, 5), 18))
    for i in range(5):                                                              # sepales verts en arriere
        q = i * TAU / 5
        e = A3(1, 0, 0) * math.cos(q) + u_ * math.sin(q)
        L.append(petale(b - d * 1.0 + e * 3.2, unit(e * .95 - d * .45), unit(e * .4 + d), 8.5, 4.2, "nenu_c", None, -.35, .4, .3, 7, 5))
    # Eperon d'os sous le canon : une cote affutee
    co = [(-1, .05, "os_d"), (-.35, .9, "os_d"), (.15, 1.0, "racine"), (.45, 1.0, "racine"), (1, .5, None)]
    L += tranche([(0, -33, zc - 2.0), (0, -41, zc - 6.5), (0, -51, zc - 13.0), (0, -57, zc - 23.0)], [(0, 1.8), (.4, 1.7), (1, 0)], [(0, 1.8), (.4, 3.0), (.75, 2.0), (1, 0)], [(0, 1.3), (.6, .9), (1, .1)], co, 26)
    for y in (-33.5, -36.0):
        L.append(net(tube([ax(y) + (0, 0, -1.0) + (math.cos(q) * 3.2, 0, math.sin(q) * 4.2) for q in np.linspace(0, TAU, 17)], .55, 5, M["corde"]), 24))
    # Plumes, perles, petit crane
    for y0, sd, k_ in ((-49.5, 1, 1.0), (17, 2, .85)):
        g = np.random.default_rng(sd)
        p0 = ax(y0) - (0, 0, 3.0)
        for i in range(4):
            dx, dy = (i - 1.5) * .28, g.uniform(-.1, .35)
            m_ = (("fleur", "corps"), ("nenu_c", "nenu"), ("fleur_c", "fleur"), ("fleur", "nenu"))[i]
            q = p0 + A3((i - 1.5) * 1.1, i % 2, -2.8)
            L.append(net(tube([p0 + (0, 0, .5), q], .22, 4, M["corde"]), 24))
            L.append(net(H.blob(tuple(q - (0, 0, .2)), (.8, .8, .8), "os" if i % 2 else "cuivre", sub=1), 20))
            L += plume(q - (0, 0, .8), (dx, dy, -1), (1 if i % 2 else -1, -.35, .1), (19 + 4.0 * (i % 3)) * k_, 3.6, m_)
    L += crane(ax(9.5) + (0, 0, 4.3), (0, -1, .12), 1.5)
    return L


# ------------------------------------------------------------------ La tete
def tete_rainette():
    e = lambda x, y, z: tuple(E0 + (x, y, z))
    v = Vol(E0 + (-14, -20, -16), E0 + (14, 15, 13), .21)
    w = v.new()
    w.add(ell(e(0, 2.6, -1.6), (9.0, 9.2, 6.0)))
    w.add(limb([e(0, -1, -2.2), e(0, -6.6, -3.0), e(0, -10.2, -3.7)], [6.6, 5.7, 3.4], None, ((0, 0, 1), .78)), 3.4)
    w.add(mir(limb([e(6.0, 1.5, -3.4), e(5.0, -4.5, -3.8), e(2.4, -9.6, -4.2)], [4.0, 3.5, 2.6])), 2.4)
    w.add(ell(e(0, -1.6, -7.6), (8.2, 8.0, 4.4)), 2.0)                             # gorge gonflee
    w.add(limb([e(0, -6.4, -6.6), e(0, -9.6, -6.2)], [4.4, 2.9]), 2.0)
    w.add(mir(ell(e(5.6, -2.0, 3.3), (4.1, 4.5, 4.0))), 1.6)                       # bosses des yeux
    w.add(mir(limb([e(1.6, -11.4, -1.4), e(3.4, -7.6, 1.0), e(4.6, -5.2, 2.6)], [.6, 1.0, .9])), 1.4)      # arete du museau
    w.sub(limb([e(0, -9.6, .2), e(0, -5.0, 2.6), e(0, 0, 4.2)], [.8, 1.6, 2.0]), 2.0)
    w.sub(mir(limb([e(0, -14.6, -5.3), e(3.6, -12.2, -5.35), e(7.4, -7.0, -5.0), e(9.6, -1.6, -3.7), e(10.0, .6, -2.2)], [.34, .40, .42, .36, .12])), .35)             # bouche fendue jusqu'aux joues, le coin remonte
    w.sub(mir(ell(e(1.55, -13.1, -2.4), (.42, .7, .38))), .25)
    w.add(mir(ell(e(8.4, 2.6, -.6), (1.3, 2.2, 2.2))), .5)                         # tympan
    w.sub(mir(ell(e(9.9, 2.4, -.6), (.8, 1.5, 1.5))), .4)
    D = w.D
    v.nu = D
    o = v.mesh(D, M["frog"], 15000)
    tailler(o, 1.9, .70, 16, 3, lambda P: sstep(4.4, 3.0, np.hypot(np.abs(P[:, 0]) - 6.4, P[:, 2] - E0[2] - 3.9)) * (P[:, 1] < E0[1] - 2))
    robe(o, True)
    T = [net(o, 24)]
    for s in (1, -1):
        L = oeil_bete(e(s * 6.4, -3.7, 3.9), (s * .56, -.82, .12), 3.35, "iris", .80, .30, 2.0, paup=(24, -30, 9, ORANGE * .75))
        T += L
        T.append(net(tube(spline([e(s * 2.8, -5.4, 3.6), e(s * 4.6, -7.0, 6.6), e(s * 8.0, -5.4, 6.9), e(s * 10.0, -1.6, 4.8)], 10), [.1, .7, .85, .9, .9, .85, .8, .7, .5, .1], 5, M["frog"]), 24))      # arcade lourde : le regard se durcit
        robe(T[-1], True)
        for i in range(3):                                                          # peinture de chasse blanche sous l'oeil
            P = v.onto(D, spline([e(s * (5.2 + 1.3 * i), -20, -.6), e(s * (5.4 + 1.4 * i), -20, -3.4 + .3 * i)], 6), (0, -1, 0), .05)
            T.append(net(tube(P, np.linspace(.36, .06, 6), 5, M["os"]), 0))
    # Lotus derriere l'oeil gauche, tige de jonc, anneau d'os au tympan droit
    c = E0 + A3(7.6, 3.6, 5.6)
    n_ = unit(A3(.62, -.35, .72))
    e1 = unit(np.cross(n_, (0, 1, 0)))
    e2 = np.cross(n_, e1)
    for rg, (n, l, up) in enumerate(((7, 6.2, .35), (6, 5.0, .95), (4, 3.6, 2.2))):
        for i in range(n):
            q = i * TAU / n + rg * .5
            d = e1 * math.cos(q) + e2 * math.sin(q)
            T.append(petale(c + d * (1.4 - .4 * rg), unit(d + n_ * up), unit(n_ - d * .4), l, 2.7, "lotus" if rg < 2 else "fleur_c", None, -.18, .3, .4, 6, 5))
    T += [net(x, 18) for x in cabochon(tuple(c + n_ * 1.3), 1.3, 1.3, "lueur", None, tuple(n_), .9, 10)]
    a = np.linspace(0, TAU, 15)
    p = E0 + A3(-9.7, 2.4, -2.6)
    T.append(net(tube(p + np.stack([0 * a, np.sin(a) * 1.7, np.cos(a) * 1.7 - 1.3], 1), .34, 5, M["cuivre"]), 22))
    T += plume(p + (0, 0, -3.0), (-.10, .25, -1), (-1, -.3, 0), 10, 2.8, ("fleur", "corps"))
    return v, [tag(q, "head") for q in T]


def pied(k):
    """Pied palme a trois longs doigts, pastilles au bout."""
    a, b = k.p, k.e
    v = Vol((a[0] - 14, -31, -.5), (a[0] + 16, 13, 24), .36)
    w = v.new()
    w.add(limb([a + A3(-.2, .6, 15), a + A3(0, .4, 6), a + A3(0, .2, -1.6), (a[0] + .1, -5.0, 3.3)], [4.5, 3.9, 4.0, 3.2]))
    w.add(ell((a[0], a[1] + 3.0, 3.0), (3.2, 3.6, 2.8)), 2.0)
    B_ = A3(a[0] + .4, -9.0, 2.6)
    for x, y, r in ((-6.6, -20.5, 1.45), (.4, -25.5, 1.6), (7.6, -21.5, 1.45)):
        t = A3(a[0] + x, y, 1.6)
        w.add(limb([B_ + (x * .18, 1.5, .2), (B_ + t) / 2 + (0, 0, .9), t], [2.5, r * 1.05, r * .9]), 1.1)
        w.add(ell(tuple(t + (0, -.6, .05)), (2.2, 2.3, 1.5)), .4)
    for x0, y0, x1, y1 in ((-6.6, -20.5, .4, -25.5), (.4, -25.5, 7.6, -21.5)):       # palmure
        for q in np.linspace(.15, .85, 5):
            m = A3(a[0] + x0 + (x1 - x0) * q, (y0 + (y1 - y0) * q) * (.80 - .10 * math.sin(q * PI)) - .0, 1.35)
            w.add(limb([B_ + (0, 0, -.6), m], [1.0, .45], None, ((0, 0, 1), .8)), .7)
    D = np.maximum(w.D, .15 - v.Z)
    q = v.mesh(D.astype(np.float32), M["frog"], 3600)
    return robe(tailler(q, 2.0, .7, 18, 4))


def champion21():
    reset()
    rig("Manny")
    matieres_()
    bd.PLANS.clear()
    bd.PLANS.update(nenu=6.5, nenu_c=5.5, nenu_f=6.0, pagne=6.0, tourbe=6.0, envers=6.0)
    o = []
    k = Chair(o, "homme", {"chest": .88, "clav": .90, "spine": .84, "neck": 1.05, "upper": .80, "fore": .88, "mi": .90, "hand": 1.10, "thigh": .92, "shin": .86})
    v, T = tete_rainette()
    log("tete")
    tv, D = k.vt, k.T
    # Corps : peau de rainette
    q = k.peau(TRONC + TETE, lambda p: (p[:, 2] < E0[2] - 7) & (p[:, 2] > 90) & ((p[:, 2] < 153) | (np.abs(p[:, 0]) < 11)), "frog", nom="torse")
    apply_mod(q, "DECIMATE", ratio=.68)
    o.append(tag(net(robe(q), 26), "auto"))
    q = k.peau(BRAS + AVANT + MAIN, None, "frog", nom="bras")
    apply_mod(q, "DECIMATE", ratio=.56)
    o.append(tag(net(robe(q), 26), "auto"))
    q = k.peau(CUISSE + TIBIA, lambda p: (p[:, 2] < 92) & (p[:, 2] > 15), "frog", nom="jambes")
    apply_mod(q, "DECIMATE", ratio=.50)
    o.append(tag(net(robe(q), 26), "auto"))
    k.membre(pied(k), "foot_l")
    for d in ("thumb", "index", "middle", "ring", "pinky"):                      # pastilles au bout des doigts
        a, b = np.array(j(d + "_02", 1), float), np.array(j(d + "_03", 1), float)
        e = unit(b - a)
        q = net(H.blob(tuple(b + e * 2.7), (1.35, 1.35, 1.25), "frog", sub=2), 20)
        k.membre(robe(q), "hand_l")
    # Colliers de petits cranes, amulette de venin
    def surface(a, z, off):
        return enroule(tv, D, (0, -1.0, 70), (0, -1.0, 160), np.array([[a]]), np.array([[(z - 70) / 90]]), off, 34, 0)[0, 0]
    for (z0, creux_, n, s_, off, am) in ((147.5, 7.0, 9, .95, 1.4, 1.35), (143.0, 16.0, 11, 1.15, 1.6, 1.30)):
        A_ = np.linspace(-am, am, 33)
        P = np.array([surface(a, z0 - creux_ * math.cos(a / am * PI / 2) ** 1.6, .7) for a in A_])
        o.append(tag(net(tube(P, .42, 5, M["corde"]), 24), "chest"))
        for i in range(n):
            f_ = i / (n - 1)
            p, w_ = P[2 + int(round(f_ * 28))], 1 - abs(f_ - .5) * .8
            nn = unit(A3(p[0] * .05, -1, .0))
            o += [tag(x, "chest") for x in crane(p + nn * 1.0 * s_ - (0, 0, 1.0), unit(nn - (0, 0, .75)), s_ * w_ * (1.35 if i == n // 2 else 1.0))]
            if i < n - 1:
                p2 = P[min(32, 2 + int(round((f_ + .5 / (n - 1)) * 28)))]
                o.append(tag(net(H.blob(tuple(p2), (.85, .85, .85), "fleur" if i % 2 else "cuivre", sub=1), 20), "chest"))
    # Baudrier de jonc, carquois de flechettes a la hanche gauche
    q, pt = baudrier(tv, D, (0, -1.0, 118.0), (-.55, 0, .84), 2.3, 1.5, "jonc", "corde")
    o.append(tag(q, "chest"))
    c0, c1 = A3(18.5, 3.0, 78.0), A3(22.5, -5.0, 104.0)
    dq = unit(c1 - c0)
    o.append(tag(net(tube([c0 - dq * 1.0, c0, c0 + dq * 9, c1 - dq * 1.5, c1], [2.4, 3.6, 3.9, 4.2, 4.7], 12, M["roseau"]), 24), "pelvis"))
    for t in (.14, .5, .90):
        p = c0 + (c1 - c0) * t
        o.append(tag(net(tube([p - dq * 1.1, p + dq * 1.1], [4.6, 4.7], 12, M["corde" if t != .5 else "fleur"]), 24), "pelvis"))
    e1 = unit(np.cross(dq, (1, 0, 0)))
    e2 = np.cross(dq, e1)
    for i in range(8):
        a = i * 2.4
        p = c1 - dq * 6 + (e1 * math.cos(a) + e2 * math.sin(a)) * (2.7 * math.sqrt((i + .5) / 8))
        d = unit(dq + (e1 * math.cos(a) + e2 * math.sin(a)) * .16)
        l = 13 + 3.5 * (i % 3)
        o.append(tag(net(tube([p, p + d * l], .28, 4, M["os"]), 24), "pelvis"))
        for h in range(3):
            b = h * TAU / 3 + i
            f = unit(np.cross(d, e1) * math.cos(b) + np.cross(d, e2) * math.sin(b))
            o.append(tag(petale(p + d * (l - 4.6), unit(d + f * .30), unit(np.cross(d, f)), 5.0, 2.1, ("fleur", "fleur_c", "nenu_c")[i % 3], None, .02, .22, .05, 5, 4), "pelvis"))
    # Pagne : culotte de toile, ceinture tressee, feuilles et grand pan tisse
    k.membre(gaine(k.vj, k.L, k.g, k.h + (.3, 0, 0), (.44, 1.02), ([.44, .60, .85, 1.02], [2.3, 2.2, 1.5, 1.0]), "tourbe", "jonc", 6, 1.0, (), 14, 44, .45, .6, (1, 0), dos=True, seed=3, nv=12, far=20))
    o.append(bague(tv, D, 95.5, 3.4, .6, .4, "tourbe", None, 1.0, .5, t="pelvis"))
    a = np.linspace(0, TAU, 49)
    for z, m_, off in ((98.6, "corde", 2.2), (96.6, "fleur", 2.7), (94.6, "corde", 2.4)):
        P = np.array([surface(t, z - .5 * math.cos(t), off) for t in a])
        o.append(tag(net(tube(P, .95 + .16 * np.sin(a * 24), 6, M[m_]), 24), "pelvis"))
    for rg, (n, l, w_, off) in enumerate(((11, 27, 10.5, 1.6), (11, 19, 9.0, 3.2))):
        for i in range(n):
            t = (i + .5 * rg) * TAU / n
            if abs((t + PI) % TAU - PI) < .42:
                continue
            p = surface(t, 95.0, off)
            d_ = A3(math.sin(t), -math.cos(t), 0)
            ll = l * (1 + .10 * math.sin(i * 2.7)) * (1.12 if math.sin(t) < 0 else 1.0)
            o.append(tag(petale(p, unit(d_ * .34 - (0, 0, 1)), unit(d_ + (0, 0, .34)), ll, w_, ("nenu", "nenu_c", "nenu", "nenu_f")[(i + rg) % 4], "nerv", .16, .45, .30, 11, 9, bord=.35), "skirt", .35))
            o.append(tag(net(tube([p + d_ * .8, p + d_ * (.8 + ll * .20) - (0, 0, ll * .45), p + d_ * (.6 + ll * .22) - (0, 0, ll * .82)], [.45, .34, .06], 4, M["nerv"]), 24), "skirt", .35))
    for s0, y0, l, m_ in ((1, -12.5, 46, "pagne"), (-1, 11.0, 44, "pagne")):
        c = A3(0, y0, 94.5)
        o.append(ruban([c, c + (0, -s0 * 2.4, -l * .3), c + (1.0, -s0 * 3.6, -l * .65), c + (1.6, -s0 * 3.0, -l)], 11.5, m_, "corde", (1, 0, 0), "skirt", .42, .5, .8, 24, [.80, .98, 1.05, 1.0], m=9, dehors=(0, -s0, 0)))
        for i in range(6):                                                         # franges a perles
            p = c + A3(1.6 + (i - 2.5) * 1.95, -s0 * 3.0, -l)
            o.append(tag(net(tube([p, p - (0, 0, 4.2 + i % 2)], .28, 4, M["corde"]), 24), "skirt", .45))
            o.append(tag(net(H.blob(tuple(p - (0, 0, 4.6 + i % 2)), (.85, .85, 1.0), "os" if i % 2 else "cuivre", sub=1), 20), "skirt", .45))
    p = surface(0, 96.6, 3.6)
    o += [tag(x, "pelvis") for x in crane(p + (0, -1.2, .6), (0, -.85, -.5), 2.5)]
    for s in (1, -1):
        o.append(tag(net(H.blob(tuple(p + (s * 2.4, -2.9, 1.7)), (.75, .5, .75), "lueur", sub=2), 0), "pelvis"))
    # Calebasse a droite
    c = surface(-1.45, 88.0, 7.0)
    o.append(tag(net(tube([c + (0, 0, -6.4), c + (0, 0, -6.0), c + (0, 0, -3.4), c, c + (0, 0, 3.4), c + (0, 0, 5.6), c + (0, 0, 7.6), c + (0, 0, 9.0)], [.5, 2.8, 5.0, 5.5, 3.8, 2.3, 2.5, 1.6], 12, M["calebasse"]), 26), "pelvis"))
    o.append(tag(net(tube([c + (0, 0, 8.6), c + (0, 0, 11.0)], [1.5, 1.8], 8, M["racine"]), 22), "pelvis"))
    for z, r_ in ((-3.6, 5.05), (3.2, 4.05)):
        o.append(tag(net(tube(c + np.stack([np.cos(a[::2]) * r_, np.sin(a[::2]) * r_, 0 * a[::2] + z], 1), .48, 5, M["corde"]), 24), "pelvis"))
    o += [tag(net(x, 20), "pelvis") for x in cabochon(tuple(c + (-2.6, -4.7, -.2)), 2.0, 2.0, "lueur", "cuivre", (-.45, -.9, 0), 1.0, 12, .7)]
    # Bras : jonc enroule a droite, feuille liee a gauche ; chevilles de corde
    for x in bandage(k.vb, k.A, k.c, k.b, .10, .74, 6, 2.1, "jonc", .30, 3, m=20):
        k.membre(x, "lowerarm_l", "r")
    with seul(k, "l"):
        lames_bras(k, "nenu", "nerv", .12, .84, 2, .5, 1.7)

    def tour(V_, A_, a_, b_, t, mat, r_, off, tg, cote):
        P = [enroule(V_, A_, tuple(a_), tuple(b_), np.array([[q_]]), np.array([[t]]), off, 20, 0)[0, 0] for q_ in np.linspace(0, TAU, 21)]
        k.membre(net(tube(P, r_, 5, M[mat]), 24), tg, cote)
    for t, m_ in ((.16, "corde"), (.48, "fleur"), (.80, "corde")):
        tour(k.vb, k.A, k.c, k.b, t, m_, .55, 1.0, "lowerarm_l", "l")
    for t, m_ in ((.46, "corde"), (.53, "fleur"), (.60, "corde")):
        tour(k.vb, k.A, k.b, k.a, t, m_, .60, .35, "upperarm_l", "r")
    for t, m_, c_ in ((.30, "corde", "lr"), (.35, "fleur", "lr"), (.40, "corde", "lr"), (.80, "corde", "l"), (.85, "corde", "l")):
        tour(k.vj, k.L, k.p, k.g, t, m_, .62, .35, "calf_l", c_)
    p = k.g + A3(3.0, -6.0, -6.5)
    for i in range(2):
        for x in plume(p + (2.0 * i, 1.0 * i, 0), (.15, .1, -1), (.5, -1, 0), 12 - 2 * i, 3.2, (("fleur", "corps"), ("nenu_c", "nenu"))[i]):
            k.membre(x, "calf_l", "l")
    # Cape de nenuphars : grandes feuilles qui se recouvrent, une seule dressee derriere la tete
    for i, (x, y, z, R, mat, nz, tx, w_, t) in enumerate((
            (-3, 25.5, 73, 17.5, "nenu", .10, .1, .60, "cape"), (13, 24.0, 82, 15.5, "nenu_f", .12, -.3, .55, "cape"), (-15, 23.5, 87, 15.0, "nenu_c", .14, .3, .52, "cape"),
            (3, 22.5, 99, 17.0, "nenu_c", .16, -.1, .42, "cape"), (-12, 20.0, 111, 14.5, "nenu", .22, .3, .32, "cape"), (15, 20.0, 110, 14.0, "nenu", .22, -.3, .32, "cape"),
            (0, 18.6, 124, 15.0, "nenu", .28, 0, .18, "cape"))):
        o += nenuphar((x, y, z), (x * .018, 1, nz), (tx, 0, 1), R, mat, "nerv", seed=i, t=t, wave=w_, creux=.13)
    o += nenuphar((-17.5, 3.0, 151.0), (-.42, -.10, .90), (.9, 0, .3), 16.0, "nenu", "nerv", seed=11, t="pad_r", wave=0, creux=.16)
    o += nenuphar((-23.5, 2.0, 146.0), (-.80, -.10, .60), (.6, 0, .8), 11.5, "nenu_c", "nerv", seed=15, t="pad_r", wave=0, creux=.16)
    o += nenuphar((18.0, 3.5, 150.0), (.46, -.06, .88), (-.9, .1, .3), 12.5, "nenu_c", "nerv", seed=12, t="pad_l", wave=0, creux=.16)
    o += nenuphar((-10.5, 15.5, 161.0), (-.10, -.90, .30), (.45, 0, -1), 17.0, "nenu_c", "nerv", seed=13, t="chest", wave=0, creux=-.16, bord=.7)
    P = np.array([(math.sin(t) * 9.6, 1.6 - math.cos(t) * 8.6, 151.4 - 3.0 * math.cos(t)) for t in np.linspace(0, TAU, 33)])
    for dz in (0, 1.8):
        o.append(tag(net(tube(P * (1 - .035 * dz, 1 - .02 * dz, 1) + (0, 0, dz), .95 + .14 * np.sin(np.linspace(0, TAU * 16, 33)), 6, M["corde"]), 24), "neck"))
    o += [to_hand(q, -1) for q in souffle_fleur()]
    log("corps")
    return o, T


VA = [("a", 180, 6, 380, (900, 620), (0, -18, 4)), ("b", -125, 32, 380, (900, 620), (0, -18, 4)), ("c", -62, 10, 300, (900, 620), (0, -40, 4)), ("d", 200, 10, 150, (900, 620), (0, -4, 2))]

if __name__ == "__main__":
    if sys.argv[-1].startswith("arme"):
        voir(21, matieres_, souffle_fleur, VA)
        log("FINI")
    else:
        principal(globals())
