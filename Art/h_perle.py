"""Perle, la Souffleuse de Bulles : plongeuse de Lys-Profonde, cuir corail et nacre, casque de verre dans le dos, canne de souffleur (voir CHAMPIONS_60.md, 35).

Lancer : pool.ps1 'h_perle:croquis35' | 'h_perle:champion35' | 'h_perle:arme35'
Les outils du debut (irise, use_, trapeze, morceau, couture_, piece_...) servent aussi a mes quatre autres champions.
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from lot30 import *
from h_ferreol import anneau_membre, poche_
from h_marla import sourire
from h_nerys import cadre_
from h_nerys import tourne as pose_

brancher(sys.modules[__name__])
_coque = bd._coque
SQUELETTE = "Quinn"
TEINT = (.520, .300, .180)
TURQ, TURQC = A3(.012, .165, .185), A3(.110, .600, .600)
CORAIL = (1.0, .46, .44)
val = lambda f, x: f(x) if callable(f) else f


# ------------------------------------------------------------------ Outils communs a 35-39
def _noeuds(nom):
    p = PASS[M[nom].name]
    k = object.__new__(Nodes)
    k.m, k.t = M[nom], p["tree"]
    return p, k


def irise(nom, c1=(.88, .50, .56), c2=(.26, .66, .68), force=.65, freq=1.5, ech=.05):
    """Reflets de nacre ou de verre : la couleur tourne avec la pente de la surface."""
    p, k = _noeuds(nom)
    d = k.n("VectorMath", operation="DOT_PRODUCT")
    k.l(k.n("NewGeometry").outputs["Normal"], d.inputs[0])
    d.inputs[1].default_value = (.60, -.35, .72)
    s = k.math("SINE", k.math("ADD", k.math("MULTIPLY", d.outputs["Value"], freq * PI), k.math("MULTIPLY", k.noise(ech, 3), 6.0)))
    s = k.math("ADD", k.math("MULTIPLY", s, .5), .5)
    p["C"] = k.mix(k.math("MULTIPLY", k.ramp(s, .56, .80), force), p["C"], c1)
    p["C"] = k.mix(k.math("MULTIPLY", k.ramp(s, .44, .20), force), p["C"], c2)


def use_(nom, c, seuil=(.52, .66), ech=.10, force=.7, etire=None, graine=1.0):
    """Taches et usure franches, par plaques."""
    p, k = _noeuds(nom)
    p["C"] = k.mix(k.math("MULTIPLY", k.ramp(k.noise(ech, 5, etire, seed=graine), *seuil), force), p["C"], c)


def trapeze(k, h=2.6, x=8.0, large=4.6):
    """Epaules qui remontent vers le cou : le cou garde une longueur naturelle."""
    P = k.P
    ax, z = np.abs(P[:, 0]), P[:, 2]
    P[:, 2] += h * np.exp(-((ax - x) / large) ** 2) * sstep(134, 148, z) * (1 - sstep(154, 161, z))
    k.T = niveau(k.P, k.F, k.vt.lo, k.vt.n, k.vt.h)
    d = unit(k.b - k.a)
    k.T = smax(k.T, -k.vt.full(mir(limb([k.a + d * 5.0, k.b, k.c], [8.0, 8.0, 8.0], 3))), 1.0).astype(np.float32)
    log("reperes", *("%s %s" % (n, np.round(getattr(k, n), 1)) for n in "abchgpe"))


def morceau(tv, D, a0, a1, zh, zb, mat, trim=None, off=1.0, ep=.6, bord=.5, t="auto", n=10, m=13, doublure=None, fil=None, dos=False, lisse=1.0, bombe=0.0, wave=0, cotes=(1, 1, 1, 1), far=36, ax=-1.2):
    """Panneau pose sur le tronc entre deux angles (0 = devant, + = gauche) ; zh(u), zb(u), a0(w), a1(w), off(u, w) : nombres ou fonctions."""
    u, w = np.linspace(0, 1, m)[None], np.linspace(0, 1, n)[:, None]
    Z = val(zh, u) + (val(zb, u) - val(zh, u)) * w
    A, B_ = val(a0, w), val(a1, w)
    TH = A + (B_ - A) * u
    G = enroule(tv, D, (0, ax, 70), (0, ax, 160), TH, (Z - 70) / 90, off(u, w) if callable(off) else off, far, lisse)
    if bombe:
        G = G + unit((G - (0, ax, 0)) * (1, 1, 0)) * (bombe * np.sin(u * PI) ** .6 * np.sin(w * PI) ** .6)[..., None]
    q = coque(G, mat, trim, (0, ax, float(np.mean(Z))), ep, bord, .22, .14, -.4, m, n, False, cotes if trim else (0, 0, 0, 0), dos, fil=fil, doublure=doublure, angle=24)
    return (tag(q, t, wave) if wave else tag(q, t)), G


def piece_(k, v, F, a, b, th0, th1, t0, t1, mat, trim=None, off=1.0, tg="calf_l", cotes="lr", ep=.5, bord=.4, n=9, m=11, fil=None, lisse=1.0, bombe=0.0, far=22, croix=None):
    """Piece rapportee sur un membre a-b (angle 0 = devant, + = dehors). croix = matiere des points de fil autour."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    u, w = np.linspace(0, 1, m)[None], np.linspace(0, 1, n)[:, None]
    T1, T0 = val(t1, u), val(t0, u)
    A, B_ = val(th0, w), val(th1, w)
    TH, T = np.broadcast_arrays(A + (B_ - A) * u, T1 + (T0 - T1) * w)
    G = enroule(v, F, a, b, TH, T, off, far, lisse)
    c = (a + b) / 2
    if bombe:
        d = repere(a, b)[0]
        r = G - a
        G = G + unit(r - (r @ d)[..., None] * d) * (bombe * np.sin(u * PI) ** .6 * np.sin(w * PI) ** .6)[..., None]
    k.membre(coque(G, mat, trim, tuple(c), ep, bord, .20, .13, -.35, m, n, False, (1, 1, 1, 1) if trim else (0, 0, 0, 0), fil=fil, angle=24), tg, cotes)
    if croix:
        B = np.concatenate([G[0, ::3], G[::3, -1], G[-1, ::-3], G[::-3, 0]])
        m_ = G.mean((0, 1))
        for p in B:
            e = unit(p - m_)
            o = unit(p - c - repere(a, b)[0] * ((p - c) @ repere(a, b)[0]))
            k.membre(net(tube([p - e * .9 + o * (ep + .10), p + o * (ep + .45), p + e * .8 + o * .12], [.13, .20, .10], 4, M[croix]), 0), tg, cotes)
    return G


def couture_(tv, D, P, off, mat, r=.30, t="auto", n=30, seg=5, ax=-1.2):
    """Cordon cousu sur le tronc le long de [(angle, z)]."""
    S = spline(np.array([(a, 0, z) for a, z in P], float), n)
    G = enroule(tv, D, (0, ax, 70), (0, ax, 160), S[:, :1], (S[:, 2:] - 70) / 90, off, 36, 0)[:, 0]
    G = flou(G, 1.2, 0)
    return tag(net(tube(G, r, seg, M[mat]), 26), t)


def couture_m(k, v, F, a, b, P, off, mat, r=.28, tg="calf_l", cotes="lr", n=26, far=22, seg=5):
    """Cordon cousu sur un membre le long de [(angle, position)]."""
    S = spline(np.array([(x, 0, t) for x, t in P], float), n)
    G = enroule(v, F, a, b, S[:, :1], S[:, 2:], off, far, 0)[:, 0]
    k.membre(net(tube(flou(G, 1.2, 0), r, seg, M[mat]), 26), tg, cotes)


def reflet_boule(c, r, d=(-.55, -.62, .56), mat="reflet", larg=.55, h=.012, a=(-.7, .7), axe=(0, 0, 1), n=11, x=.10):
    """Croissant blanc sur une boule de verre."""
    c, d = np.asarray(c, float), unit(d)
    s = unit(np.cross(axe, d))
    w = np.cross(d, s)
    t = np.linspace(a[0], a[1], n)
    P = c + (d * np.cos(t)[:, None] + w * np.sin(t)[:, None] + s * larg * .5) / math.sqrt(1 + larg ** 2 / 4) * r * (1 + h)
    return net(tube(P, np.sin(np.linspace(.04, .96, n) * PI) * r * x, 5, M[mat]), 0)


def coquille(R, mat, trim=None, cotes_=9, ouv=1.18, bombe=.34, plie=(0, 0), ep=.8, bord=.7, n=11, m=None, dents=.07, r0=.10, fil=None):
    """Coquille Saint-Jacques, repere local : charniere a l'origine, eventail vers +Y, bombee vers +Z. plie = chute (Y, X) en cm."""
    m = m or cotes_ * 4 + 1
    a, r = np.meshgrid(np.linspace(-1, 1, m), np.linspace(1, r0, n))
    c = np.abs(np.cos(a * cotes_ * PI / 2)) ** .8
    q = R * r * (1 + dents * c * sstep(.5, 1, r))
    th = a * ouv
    X, Y = np.sin(th) * q, np.cos(th) * q
    Z = R * bombe * np.sin(np.clip(r, 0, 1) ** .8 * PI * .80) + R * .055 * c * sstep(.05, .6, r) - plie[0] * np.clip(Y / R, 0, 1.3) ** 2 - plie[1] * (X / R) ** 2
    return coque(np.stack([X, Y, Z], 2), mat, trim, (0, R * .5, -R * 2), ep, bord, .24, .16, -.5, m + 4, n, False, (1, 0, 1, 1), True, fil=fil, angle=16)


# ------------------------------------------------------------------ Matieres
def matieres_():
    matieres()
    N = dict(genre=None)
    for n, c, r, e in (("verre1", (.030, .180, .210), .12, .06), ("verre2", (.120, .430, .450), .10, .12), ("verre3", (.420, .800, .780), .10, .16), ("rose1", (.560, .110, .110), .12, .16), ("rose2", (.930, .360, .330), .10, .30), ("reflet", (.86, .97, .97), .15, .22)):
        mk(n, c, r, .05, emis=e, lo=.62, hi=1.45, edge=1.3, scale=.05, ao=4, cavity=.4, **N)
    mk("nac", (.660, .600, .560), .24, .12, lo=.62, hi=1.30, edge=1.4, scale=.06, ao=6, bump=.04, cavity=.9, **N)
    irise("nac", (.84, .40, .44), (.26, .60, .62), .85, 2.0, .05)
    irise("verre2", (.78, .34, .42), (.10, .52, .56), .60, 1.7, .05)
    irise("verre3", (.95, .60, .62), (.36, .84, .84), .50, 1.8, .05)
    irise("rose2", (1.0, .62, .50), (.50, .36, .60), .45, 1.5, .05)
    mk("cuivr", (.420, .165, .095), .32, .95, lo=.45, hi=1.8, edge=2.0, scale=.05, ao=5, bump=.05, cavity=.9, **N)
    mk("plomb", (.070, .092, .110), .46, .75, lo=.5, hi=2.0, edge=2.1, scale=.06, ao=6, bump=.10, cavity=.95, **N)
    mk("laquec", (.540, .105, .080), .30, .12, lo=.5, hi=1.7, edge=1.9, scale=.05, ao=6, bump=.06, cavity=.95, **N)
    irise("laquec", (.80, .32, .24), (.36, .05, .10), .45, 1.5, .06)
    braise_("corail_a", (1.0, .24, .20))
    braise_("corail_b", (1.0, .66, .56))
    for n, c in (("verre1", (.05, .26, .30)), ("verre2", (.22, .60, .62)), ("verre3", (.62, .92, .90)), ("rose1", (.62, .16, .16)), ("rose2", (1, .48, .44)), ("reflet", (1, 1, 1)), ("nac", (.80, .72, .68)), ("cuivr", (.58, .27, .17)), ("laquec", (.68, .20, .15)), ("plomb", (.12, .15, .18)), ("corail_a", (1, .38, .33)), ("corail_b", (1, .74, .66))):
        M[n].diffuse_color = (*c, 1)


# ------------------------------------------------------------------ L'arme
def canne():
    """Canne de souffleur : verre torsade de deux couleurs, bec de nacre, et au bout la grosse bulle encore chaude, prise dans sa collerette d'eau figee."""
    L = []
    L.append(net(lathe([(0, -76), (1.6, -75.5), (2.7, -73.5), (2.3, -71.5), (1.25, -69), (1.15, -64), (1.9, -62.5)], 14, M["nac"], "bec"), 20))
    L.append(net(lathe([(1.45, -63), (1.55, -40), (1.7, -14), (1.7, 14), (1.95, 40), (2.6, 62)], 8, M["verre1"], "fut"), 12))
    for j_, (m_, r) in enumerate((("rose2", .78), ("verre3", .62), ("rose2", .78), ("verre3", .62))):              # torsade
        for z0, z1 in ((-61, -15), (15, 63)):
            z = np.linspace(z0, z1, 58)
            a = z * .155 + j_ * PI / 2
            R = np.interp(z, [-63, -14, 14, 63], [1.35, 1.6, 1.6, 2.45])
            L.append(net(tube(np.stack([np.cos(a) * R, np.sin(a) * R, z], 1), r, 5, M[m_]), 26))
    poignee(L, -13.5, 13.5, 1.8, "cuirb" if "cuirb" in M else "cuir", "nac", 1.6, 1.0)
    bagues(L, [(-15, 1.5, 3.0), (15, 1.5, 3.0), (-40, 1.1, 2.6), (39, 1.2, 3.0)], "cuivr")
    # Collier : deux coquilles dos a dos, bague de cuivre
    L.append(net(lathe([(2.3, 58), (4.0, 60), (4.4, 62), (3.4, 64), (3.0, 67), (4.2, 70)], 14, M["cuivr"], "collier"), 20))
    for s in (1, -1):
        L += pose_([coquille(9.4, "nac", "cuivr", 7, 1.10, .30, (2.0, 0), .7, .6, 8)], (s * 2.6, 0, 60.5), cadre_((s, 0, -.12), (0, 0, 1)))
        L += cabochon((s * 4.6, 0, 62.0), 1.7, 1.7, "corail_a", "cuivr", (s, 0, 0), 1.0, 12, .5)
    # La bulle : paraison corail, larme etiree, petites bulles qui bourgeonnent
    c, R = A3(0, 0, 87), 14.6
    a = np.linspace(.02, PI - .30, 15)
    prof = [(math.sin(x) * R, -math.cos(x) * R * 1.05) for x in a] + [(3.0, 16.6), (1.9, 20.0), (1.3, 23.5)]
    L.append(net(lathe([(r, z + c[2]) for r, z in prof], 26, M["rose2"], "bulle"), 0))
    P = [(0, 0, 109), (0, 1.0, 115), (0, 5.0, 119.5), (0, 9.5, 118.0), (0, 10.0, 113.8), (0, 6.6, 113.0), (0, 6.2, 115.6)]
    L.append(net(tube(spline(np.array(P, float), 26), np.interp(np.linspace(0, 1, 26), [0, .4, .8, 1], [1.45, 1.05, .6, .08]), 7, M["rose2"]), 30))
    for i in range(3):                                                               # fils de verre poses en spirale sur la bulle
        t = np.linspace(.42, 2.75, 34)
        f = t * 1.15 + i * TAU / 3
        r = np.sin(t) * R * 1.012
        L.append(net(tube(np.stack([np.cos(f) * r, np.sin(f) * r, c[2] - np.cos(t) * R * 1.062], 1), np.interp(np.linspace(0, 1, 34), [0, .2, .8, 1], [.1, .55, .55, .1]), 5, M["corail_b" if i else "reflet"]), 0))
    for s in (1, -1):
        L += [reflet_boule(c, R * 1.02, (s, -.50, .52), larg=.5, x=.075, a=(-.62, .66)), reflet_boule(c, R * 1.02, (s, .62, -.22), larg=.3, x=.040, a=(-.35, .35)), net(H.blob(tuple(c + unit(A3(s, -.80, .10)) * R * 1.0), (.95, .95, 1.3), "reflet", sub=2), 0)]
    for (x, y, z), r, m_ in (((3.5, 15.5, 95.5), 4.4, "verre3"), ((-2.5, 17.5, 103.0), 2.6, "rose2"), ((1.0, -16.0, 99.5), 3.3, "verre3"), ((-2.0, 13.2, 80.5), 2.5, "verre3"), ((1.5, -19.8, 106.0), 1.7, "rose2"), ((0, 20.8, 108.5), 1.4, "verre3")):
        L.append(net(H.blob((x, y, z), (r, r, r), m_, sub=3), 0))
        L.append(reflet_boule((x, y, z), r * 1.02, (.8, -.45, .5), larg=.5, x=.11, a=(-.6, .6)))
    # Collerette : l'eau figee en couronne, vagues qui se cassent
    g = np.random.default_rng(3)
    for i in range(9):
        a = i * TAU / 9 + .12
        e, f = A3(math.cos(a), math.sin(a), 0), A3(-math.sin(a), math.cos(a), 0)
        h = (22, 13, 17)[i % 3] * g.uniform(.92, 1.1)
        P = [(0, 0, 67) + e * 2.5, A3(0, 0, 70) + e * 9.5 + f * .5, A3(0, 0, 67 + h * .55) + e * 15.6 + f * 2.2, A3(0, 0, 67 + h) + e * 17.0 + f * 5.6, A3(0, 0, 70 + h * 1.12) + e * 19.5 + f * 10.5]
        q = pointe(P, 5.2, .05, "verre2" if i % 3 else "verre3", 14, 7, (tuple(e), .30), [.42, 1.0, .74, .36, .13, .03], 14)
        L.append(q)
        L.append(net(tube(spline(np.array(P, float), 13)[2:-1] + e * 1.25, np.r_[.05, [.30] * 8, .05], 4, M["reflet"]), 0))
        if i % 3 == 0:
            L.append(net(H.blob(tuple(A3(*P[-1]) + f * 2.6 + (0, 0, 2.4)), (1.05, 1.05, 1.05), "verre3", sub=2), 0))
    # Trouvailles nouees au fut : cordon, perle, dent, petite cloche de verre
    for i, (l, m_, r) in enumerate(((7.0, "nac", 1.35), (11.0, "corail_a", 1.1), (5.0, "verre3", 1.5))):
        p = A3((-1.2, .4, 1.4)[i], 3.2, 39)
        q = p + (.6 * (i - 1), 1.8, -l)
        L += [net(tube(spline([p, p + (0, 1.6, -1.5), q], 7), .26, 4, M["cuirb"] if "cuirb" in M else M["cuir"]), 24), net(H.blob(tuple(q), (r, r, r * 1.2), m_, sub=2), 0 if m_ != "nac" else 24)]
    return L


arme_seule = canne


# ------------------------------------------------------------------ La tete
def tete(k):
    peau = np.array(TEINT)
    v, T = tete4(k, TEINT, dict(menton=(0, -.05, .45), menton2=(-.45, 0, .45), angle=(-.45, -.15, .45), arcade=(.05, .50, .35), racine=(.08, .30, -.05), nez=(0, .30, .75), base_nez=(0, -.05, .45), aile=(.38, -.10, .42), pommette=(.25, -.55, -.10), joue=(.62, -1.05, .05), bouche=(.35, -.25, .30), levre=(0, -.75, .25), front=(0, -.55, .10), coin_ext=(.15, -.10, .30), tempe=(.10, 0, 0), oreille=(.15, 0, -.1)), 12500, 1.0, retouche=sourire(.50, .35),
                 iris=(.32, .17, .05), sourcil=tuple(TURQ * .55), levres=(.440, .165, .140), fronce=-.14, epais=1.35, cils=True, fard=(.560, .165, .130), taches=46, regard=(.12, .04),
                 sourcils=[(1.25, 2.25), (2.5, 3.05), (4.1, 3.55), (5.4, 3.25), (6.2, 2.45)],
                 marques=[([(-4.6, -2.5), (0, -2.85), (4.6, -2.5)], [.15, .75, .15], tuple(peau * (1.15, .66, .58)), .42, False), ([(0, -9.35), (.05, -9.75)], [.10, .04], tuple(peau * (.5, .4, .4)), .6, False),
                          ([(4.15, -1.55), (4.2, -1.56)], [.13, .13], (.80, .92, .90), .95, True), ([(4.85, -1.25), (4.9, -1.26)], [.09, .09], (.80, .92, .90), .95, True)])
    cap = v.nu - .45
    r = np.random.default_rng(35)
    T.append(tag(tailler(crane_cheveux(v, TURQ * .8, 7.3, 1.9, -7.0, .5, 0, 5.5, gonfle=.35, pointe_=.7), 2.2, .7), "head"))
    X0 = -.34                                                                        # raie a sa droite
    L = []
    for i in range(19):                                                              # calotte arriere, du tourbillon vers la nuque
        a = .95 + (TAU - 1.9) * i / 18
        s, c = math.sin(a), -math.cos(a)
        b = a + r.uniform(-.10, .10)
        L.append([(X0 * .5 + s * .25, .15 + c * .25, 1.0), (s * .82, .05 + c * .82, .58), (math.sin(b), -math.cos(b), .02), (math.sin(b + .12) * .98, -math.cos(b + .12) * .98, -.42 - .16 * abs(c) + r.uniform(-.16, .18))])
    T += peignees(v, cap, L, TURQ, TURQC, 1.85, 5, larg=(.25, .95, 1.15, .8, .03), ep=.55, l0=.15, l1=1.5, var=(.7, 1.9), vr=.6)
    L = []
    for i in range(11):                                                              # de la raie vers sa gauche
        q = i / 10
        L.append([(X0 + .04, -.62 + .95 * q, .86 + .22 * q), (.12, -.86 + 1.05 * q, .84 + .18 * q), (.62, -.80 + .95 * q, .52 + .10 * q), (.97, -.46 + .72 * q, .04), (1.02, -.30 + .62 * q, -.34 - .10 * q)])
    T += peignees(v, cap, L, TURQ * 1.1, TURQC * 1.1, 1.75, 8, larg=(.3, 1, 1.15, .9, .04), ep=.55, l0=.55, l1=2.0, n=11, var=(.8, 1.6), vr=.45)
    L = []
    for i in range(7):                                                               # vers sa droite, plaque par l'eau
        q = i / 6
        L.append([(X0 - .04, -.60 + .9 * q, .86 + .2 * q), (-.74, -.62 + .85 * q, .58), (-1.0, -.32 + .7 * q, .10), (-1.0, -.10 + .55 * q, -.30)])
    T += peignees(v, cap, L, TURQ * .95, TURQC * .95, 1.45, 9, larg=(.3, 1, 1.05, .8, .04), ep=.42, l0=.35, l1=1.1, n=10, var=(.8, 1.5))
    for x, z, dx, l, w in ((-1.6, 7.2, 3.6, 4.6, .95), (-.4, 7.5, 4.4, 5.4, .85), (1.4, 7.3, 4.2, 5.8, .80), (-3.0, 6.9, -1.2, 4.2, .62), (3.2, 6.6, 3.3, 7.0, .72)):      # meches mouillees collees au front
        W = v.onto(v.D, [e0(x + dx * t, -16, z - l * t ** 1.5) for t in (0, .3, .6, .85, 1.0)], (0, -1, 0), .42)
        T.append(tag(meche4(W, w * 1.15, TURQ * r.uniform(.9, 1.4), TURQC * 1.05, 10, (.6, 1.1, 1, .6, .03), dehors=(0, -1, .1), ep=.42), "head"))
    for i in range(9):                                                               # nuque : pointes qui rebiquent
        a = PI + (i - 4) * .27
        s, c = math.sin(a), -math.cos(a)
        p = sur_crane(v, cap, [(s * .95, c * .95, -.55), (s * .92, c * .92, -.86)], .5, .9, n=4)
        T.append(tag(meche4([p[0], p[-1], p[-1] + A3(s * 1.4, c * 1.4, -1.3), p[-1] + A3(s * 3.4 + r.uniform(-.6, .6), c * 3.0, -1.4 + r.uniform(-.5, .8))], 1.35, TURQ * r.uniform(.9, 1.5), TURQC, 9, (.6, 1.05, .9, .6, .03), dehors=(s, c, .3), ep=.5, vrille=r.uniform(-.4, .4)), "head"))
    for i, (d, l) in enumerate((((.10, .30, 1.10), 1), ((-.25, .55, .95), -1), ((.35, .62, .85), 1))):                    # epis du sommet
        p = sur_crane(v, cap, [d, d], .9, .9, n=2)[0]
        T.append(tag(meche4([p, p + (l * .9, .8, 1.5), p + (l * 2.4, 2.2, 2.0), p + (l * 3.7, 3.4, 1.0)], 1.25, TURQ * 1.3, TURQC * 1.1, 9, (.6, 1, .8, .5, .03), dehors=(0, .2, 1), ep=.5), "head"))
    # Barrette : petite coquille et gouttes de verre ; boucles d'oreilles
    p = sur_crane(v, cap, [(-.93, -.34, .36)] * 2, 1.6, 1.6, n=2)[0]
    T += [tag(q, "head") for q in pose_([coquille(3.4, "nac", "cuivr", 6, 1.15, .32, (0, 0), .3, .28, 6)], p + (.3, 0, -1.4), cadre_((-.92, -.36, .25), (.1, .55, 1))) + [net(H.blob(tuple(p + (-.7, -.2, -1.2)), (.75, .75, .75), "corail_a", sub=2), 0)]]
    for s, l in ((1, 3.2), (-1, 1.6)):
        q = e0(s * 8.1, 1.2, -4.0)
        T += [tag(x, "head") for x in (anneau_(q - (0, 0, .7), (0, 1, 0), (0, 0, 1), .75, .16, "cuivr", 13, 5), net(H.blob(tuple(q - (0, 0, 1.2 + l * .5)), (.85, .85, .85 + .1 * l), "nac", sub=2), 24))]
        if s > 0:
            T.append(tag(net(H.blob(tuple(q - (0, 0, 5.0)), (.55, .55, .95), "corail_a", sub=2), 0), "head"))
    log("tete")
    return v, T


# ------------------------------------------------------------------ Le casque
def casque():
    """Casque de plongee en verre, repere local : axe vers +Z, hublot vers +Y. A l'interieur, un fond d'eau et un poisson."""
    R = 14.2
    L = [net(lathe([(math.sin(a) * R, -math.cos(a) * R) for a in np.linspace(.85, 1.55, 6)] + [(R * .97, .2)], 30, M["verre1"], "eau"), 0),
         net(lathe([(R * .985, -.3)] + [(math.sin(a) * R, -math.cos(a) * R) for a in np.linspace(1.66, 2.95, 11)] + [(.02, R)], 30, M["verre2"], "verre"), 0)]
    x = np.linspace(0, TAU, 49)                                                       # ligne d'eau
    L.append(net(tube(np.stack([np.cos(x) * R * 1.005, np.sin(x) * R * 1.005, .55 * np.sin(x * 5)], 1), .34, 5, M["verre3"]), 0))
    L += [bague_((0, 0, z), [(r - 1.6, -h), (r, -h), (r + .7, -h * .4), (r + .7, h * .4), (r, h), (r - 1.6, h), (r - 1.6, -h)], m_, 32, (0, 0, 1), 20) for z, r, h, m_ in ((-10.6, 11.2, 1.9, "cuivr"), (-13.4, 12.3, 1.3, "nac"))]
    for i in range(10):
        a = i * TAU / 10
        L.append(net(H.blob((math.cos(a) * 12.0, math.sin(a) * 12.0, -10.6), (.9, .9, .9), "nac", sub=1), 18))
    for a in (0, PI):                                                                 # quatre cotes de cuivre qui montent vers la valve
        for q in (-.72, .72):
            t = np.linspace(1.02, 3.0, 14)
            d = A3(math.sin(a + q), math.cos(a + q), 0)
            L.append(net(tube(d * (np.sin(t) * R * 1.02)[:, None] + A3(0, 0, 1) * (-np.cos(t) * R * 1.02)[:, None], .62, 6, M["cuivr"]), 26))
    L.append(net(lathe([(4.4, 13.0), (4.6, 14.2), (3.2, 15.2), (2.4, 15.6), (2.4, 17.2), (1.7, 18.0), (0, 18.2)], 14, M["cuivr"], "valve"), 20))
    L += [poutre([(-3.6, 0, 16.6), (3.6, 0, 16.6)], [.8], [.7], "nac", (0, 0, 1), 4, 8, 3, 20)]
    # Hublot : bague de cuivre, le poisson qui regarde dehors
    c, n = A3(0, R * .985, 1.0), A3(0, 1, .05)
    H1 = [ferme(9.2, 1.9), ferme(10.4, .9, "nac")]
    L += pose_(H1, c - (0, 3.0, 0), cadre_(n))
    f = lambda x_, z_, h=.35: A3(x_, math.sqrt(max(1, (R + h) ** 2 - x_ ** 2 - z_ ** 2)), z_)
    L.append(net(pointe([f(4.6, -3.0), f(2.4, -2.9, .9), f(-.6, -2.5, 1.1), f(-3.6, -2.0, .5)], 2.7, .05, "corail_a", 12, 8, ((0, 1, 0), .45), [.25, .95, .85, .16]), 0))      # corps
    for z_ in (.9, -4.9):
        L.append(net(pointe([f(-3.0, -2.0, .6), f(-5.0, -2.0 + (z_ + 2) * .45, .6), f(-6.3, z_, .4)], 1.1, .04, "corail_b", 6, 5, ((0, 1, 0), .3), [.7, 1, .05]), 0))
    L.append(net(pointe([f(1.6, -.8, .9), f(.2, 1.1, .7), f(-1.8, .6, .5)], 1.3, .04, "corail_b", 7, 5, ((0, 1, 0), .3), [.8, 1, .05]), 0))
    L += [net(H.blob(tuple(f(3.0, -2.5, 1.5)), (.75, .5, .75), "reflet", sub=2), 0), net(H.blob(tuple(f(3.15, -2.5, 1.95)), (.38, .3, .38), "sombre", sub=2), 0)]
    for x_, z_, r in ((5.6, .8, .75), (4.6, 3.2, .55), (6.0, 5.0, .42), (-4.0, 4.6, .60)):
        L.append(net(H.blob(tuple(f(x_, z_, .2)), (r, .4, r), "reflet", sub=2), 0))
    for a, b in (((-.62, .40, .52), 1.0), ((.66, .50, .40), .7), ((-.55, -.60, .55), 1.0)):                    # reflets de verre
        L.append(reflet_boule((0, 0, 0), R * 1.012, a, larg=.35, x=.060 * b, a=(-.50, .55)))
    return L


def ferme(r, e, mat="cuivr"):
    return bague_((0, 0, 0), [(r - .5, -1.6), (r + e, -1.6), (r + e, 1.8), (r + e * .5, 2.9), (r - .5, 2.4), (r - .5, -1.6)], mat, 28, (0, 0, 1), 20)


# ------------------------------------------------------------------ Le champion
def champion35():
    reset()
    rig("Quinn")
    rayures("cotes", ((.5, .16),), 1)
    mats3(cuirc=CUIR_((.560, .115, .085)), cuirf=CUIR_((.260, .046, .050)), neop=S_((.016, .078, .092), lo=.5, hi=1.8, rough=.45), neop2=S_((.040, .185, .200), lo=.55, hi=1.6), tablier=CUIR_((.330, .210, .140)), lin=S_((.560, .520, .460)), cuirb=CUIR_((.115, .052, .036)), botte=CUIR_((.205, .078, .056)),
          lueur=GLOW_(CORAIL), eclat=GLOW_((1, 1, 1)))
    matieres_()
    brode("cuirc", "ecailles", 5.5, (.700, .230, .180), (1.0, 13.0), .0, .55, 5.0)
    brode("neop", "cotes", 1.7, (.030, .130, .150), None, .0, .55)
    brode("neop2", "vagues", 6.0, (.110, .330, .340), None, .0, .6)
    brode("lin", "cotes", 1.3, (.420, .370, .310), None, .0, .5)
    brode("nac", "ecailles", 4.2, (.560, .330, .330), (1.6, 11.0), .0, .55, 3.0)
    use_("cuirc", (.250, .050, .046), (.56, .66), .13, .70)
    use_("tablier", (.050, .026, .022), (.54, .62), .09, .92, graine=3)
    use_("neop", (.060, .200, .205), (.60, .68), .11, .55, graine=2)
    use_("botte", (.420, .220, .160), (.60, .70), .16, .60)
    use_("lin", (.300, .200, .150), (.58, .66), .12, .55)
    bd.PLANS.clear()
    bd.PLANS.update(cuirc=5.5, neop=6.0, neop2=8.0, tablier=5.5, cuirf=5.0, lin=4.5)
    o = []
    k = Chair(o, "femme", {"chest": 1.08, "clav": 1.10, "neck": 1.10, "spine": 1.05, "pelvis": 1.06, "upper": 1.12, "fore": 1.12, "mi": 1.10, "thigh": 1.08, "shin": 1.08})
    trapeze(k, 3.0)
    v, T = tete(k)
    tv, D = k.vt, k.T
    # Combinaison : cuir corail, flancs de neoprene, fermeture de nacre deportee
    corsage(k, D, lambda a: 151.0 + 0 * a, lambda a: 94.0 + 0 * a, "cuirc", None, .55, .3, 0, .2, None, .3, lisse=1.1)
    for s in (1, -1):
        o.append(morceau(tv, D, s * .95, s * 1.95, lambda u: 141 - 9 * np.abs(u * 2 - 1) ** 2, 95, "neop", "cuirf", 1.0, .4, .45)[0])
        o.append(couture_(tv, D, [(s * .50, 149), (s * .62, 136), (s * .50, 120), (s * .62, 97)], 1.15, "cuirf", .34))
        o.append(couture_(tv, D, [(PI - s * .52, 147), (PI - s * .70, 132), (PI - s * .42, 114), (PI - s * .60, 97)], 1.15, "cuirf", .34))
    zf = np.linspace(147, 100, 24)                                                   # fermeture : dents de nacre
    af = -.20 + .05 * np.sin(zf * .12)
    for i, (a, z) in enumerate(zip(af, zf)):
        q = enroule(tv, D, (0, -1.2, 70), (0, -1.2, 160), np.array([[a]]), np.array([[(z - 70) / 90]]), 1.0, 36, 0)[0, 0]
        o.append(tag(net(poutre([q + (-.95, 0, 0), q + (.95, 0, 0)], [.62], [.55], "nac", (0, 0, 1), 3, 6, 2, 20), 20), "chest" if z > 122 else "belly"))
    o.append(morceau(tv, D, PI - .40, PI + .40, lambda u: 143 - 3 * np.abs(u * 2 - 1), lambda u: 101 + 5 * np.abs(u * 2 - 1), "neop2", "cuirf", 1.0, .4, .45, fil=(.5, .3))[0])      # empiecement du dos
    # Gorgerin de nacre et bague du casque : le cou reste court et habille
    n, m = 9, 48
    a = np.linspace(-PI, PI, m, endpoint=False)[None]
    w = np.linspace(0, 1, n)[:, None]
    zb = 141.5 - 5.0 * np.exp(-(a / .55) ** 2) - 1.8 * np.cos(a * 6)
    Z = 153.0 + (zb - 153.0) * w
    G = enroule(tv, D, (0, .8, 70), (0, .8, 170), a, (np.minimum(Z, 151.5) - 70) / 100, 1.5 + .5 * w, 30, 1.4, True)
    G[..., 2] = Z
    d = unit((G - (0, .8, 0)) * (1, 1, 0))
    R_ = np.linalg.norm((G - (0, .8, 0))[..., :2], axis=2)
    R_ = 9.6 * (1 - sstep(0, .30, w)) + np.maximum(R_, 9.6) * sstep(0, .30, w)
    G = np.stack([d[..., 0] * R_, .8 + d[..., 1] * R_, Z], 2)
    o.append(tag(coque(G, "nac", "cuivr", (0, .8, 140), .7, .8, .3, .18, -.4, m, n, True, (0, 1, 0, 0), fil=(.6, .35), angle=20), "chest"))
    o += tags([bague_((0, .8, z), [(r - 1.4, -h), (r, -h), (r + .6, -h * .4), (r + .6, h * .4), (r, h), (r - 1.4, h), (r - 1.4, -h)], m_, 36, (0, -.06, 1), 20) for z, r, h, m_ in ((152.6, 9.7, 1.5, "cuivr"), (155.2, 9.0, 1.1, "cuirc"))], "neck")
    for i in range(8):
        b = i * TAU / 8 + .2
        o.append(tag(net(H.blob((math.sin(b) * 10.3, .8 - math.cos(b) * 10.3, 152.6 - .06 * math.cos(b) * 10), (.8, .8, .8), "nac", sub=1), 18), "neck"))
    p = tv.onto(D, [(0, 0, 139.0)], (0, -1, 0), 2.0)[0]                                # fermoir : coquille et perle qui luit
    o += tags(pose_([coquille(5.6, "nac", "cuivr", 7, 1.2, .30, (0, 0), .4, .4, 7)], p + (0, -.4, 2.4), cadre_((0, -1, .22), (0, .1, -1))), "chest")
    o += tags(cabochon(tuple(p + (0, -2.3, .6)), 1.7, 1.7, "corail_a", "cuivr", (0, -1, .2), 1.2, 14, .5), "chest")
    # Harnais du casque
    for s in (1, -1):
        o.append(morceau(tv, D, lambda w: s * (.60 - .10 * w), lambda w: s * (.74 - .10 * w), 142, 103, "cuirb", "cuivr", 1.7, .5, .3, m=5, n=12)[0])
        o.append(morceau(tv, D, lambda w: PI - s * (.62 - .2 * w), lambda w: PI - s * (.46 - .2 * w), 146, 103, "cuirb", "cuivr", 1.7, .5, .3, m=5, n=12)[0])
        p = enroule(tv, D, (0, -1.2, 70), (0, -1.2, 160), np.array([[s * .63]]), np.array([[(122 - 70) / 90]]), 2.5, 36, 0)[0, 0]
        o += tags(boucle4(p, unit(A3(s * .55, -1, 0)), (0, 0, 1), 1.9, 1.9, "cuivr", .36), "belly")
    c = A3(-2.0, 24.5, 137.5)
    o += tags(pose_(casque(), c, cadre_((-.10, .24, .97), (0, 1, 0)) if 0 else np.stack([unit(np.cross(A3(0, 1, -.22), A3(-.16, .22, 1))), unit(A3(0, 1, -.22)), unit(A3(-.16, .22, 1))])), "chest")
    for s in (1, -1):                                                                # pattes qui tiennent la bague du casque
        o.append(tag(ruban([(s * 8.5, 9.0, 141), (s * 11.5, 14.5, 136), (s * 10.5 - 2, 17.5, 127.5), (s * 5.5, 12.5, 121)], 1.5, "cuirb", "cuivr", (s, .4, 0), "chest", 0, .5, .3, 16), "chest"))
    # Tuyau : du casque a la valve de poitrine, par-dessus l'epaule gauche
    P = spline(np.array([(7.5, 26.5, 126), (15.5, 21, 135), (15.0, 9, 150.5), (12.6, -5, 149.0), (9.8, -13.5, 138.5), (8.2, -14.4, 129.5)], float), 64)
    P = spline(P, 112)
    o.append(tag(net(tube(P, np.where(np.arange(112) % 4 < 2, 1.60, 1.22), 8, M["laquec"]), 24), "chest"))
    p = tv.onto(D, [(8.0, 0, 127.0)], (0, -1, 0), 1.6)[0]
    o += tags([tournage(p, [(0, -.6), (3.4, -.6), (3.7, .4), (3.2, 1.6), (2.4, 2.0), (0, 2.1)], "cuivr", 18, (.35, -1, .05))] + cabochon(tuple(p + (.7, -2.1, .1)), 1.7, 1.7, "verre3", "nac", (.35, -1, .05), .8, 14, .4), "chest")
    # Epaule gauche : grande coquille et sa petite soeur ; epaule droite : rouleau de corde et flotteur
    A_ = k.a + A3(-6.5, 0, 9.6)
    Rm = lambda f_, n_: np.stack([np.cross(unit(f_), unit(n_)), unit(f_), unit(n_)])
    f_, n_ = unit(A3(.90, .05, -.44)), unit(A3(.44, -.05, .90))
    for q in pose_([coquille(19.5, "laquec", "nac", 9, 1.15, .26, (7.5, 6.5), .9, .9, 12, fil=(.7, .4))], A_, Rm(f_, n_)):
        k.membre(q, "pad_l", "l")
    f_, n_ = unit(A3(.55, 0, -.83)), unit(A3(.83, 0, .55))
    for q in pose_([coquille(15.0, "nac", "cuivr", 9, 1.05, .24, (4.0, 6.0), .8, .8, 10)], k.a + A3(3.6, 0, 1.8), Rm(f_, n_)):
        k.membre(q, "pad_l", "l")
    k.membre(net(H.blob(tuple(A_ + (1.0, 0, 1.6)), (2.3, 2.3, 2.0), "cuivr", sub=2), 20), "pad_l", "l")
    for i, (r, dz) in enumerate(((8.4, 5.4), (8.8, 2.9), (8.6, .4))):
        x = np.linspace(0, TAU, 40)
        ax_, fx = unit(A3(.62, 0, .78)), A3(0, 1, 0)
        gx = np.cross(ax_, fx)
        c0 = k.a + A3(-.6, 0, 0) + ax_ * dz
        for q in corde(c0 + fx * (np.cos(x) * r)[:, None] + gx * (np.sin(x) * r * .92)[:, None], 1.35, "corde", n=60):
            k.membre(q, "pad_l", "r")
    p = k.a + A3(8.4, -3.0, -5.0)
    k.membre(net(H.blob(tuple(p), (3.9, 3.9, 3.9), "verre2", sub=3), 0), "upperarm_l", "r")
    k.membre(reflet_boule(p, 3.95, (.85, -.5, .5), larg=.4, x=.10, a=(-.55, .6)), "upperarm_l", "r")
    for i in range(5):
        b = i * TAU / 5
        q = np.linspace(.12, PI - .12, 11)
        k.membre(net(tube(np.stack([np.cos(b + q * .5) * np.sin(q) * 4.1, np.sin(b + q * .5) * np.sin(q) * 4.1, np.cos(q) * 4.1], 1) + p, .30, 4, M["corde"]), 24), "upperarm_l", "r")
    k.membre(net(tube(spline([p + (0, 0, 4.0), p + (-1.5, .6, 6.5), p + (-4.0, 1.5, 8.5)], 8), .42, 5, M["corde"]), 24), "upperarm_l", "r")
    # Bras gauche : manche de neoprene, long gant a feu ; bras droit : manche roulee, bandes de lin
    manche_(k, "neop", "l", ((-.06, .10, .55, 1.0), (1.1, 1.3, 1.1, 1.0)), seed=5, creux=.4)
    avant_(k, "tablier", "l", ((.02, .30, .70, 1.06), (1.6, 2.0, 2.5, 3.2)), (.02, 1.06), 6, "cuirf", (1, 1), ((.30, .10, 45, .7), (.62, .10, 45, .7)), 3, .5, dos=True)
    for t in (.26, .52, .78):
        anneau_membre(k, k.vb, k.A, k.c, k.b, t, .75, 3.1, "cuirb", "cuivr", .5, .25, "lowerarm_l", "l", 30, .5)
    couture_m(k, k.vb, k.A, k.c, k.b, [(1.55, .05), (1.75, .5), (1.6, 1.0)], 3.2, "cuirf", .34, "lowerarm_l", "l")
    o.append(gant_(k, 1, "tablier", .30, .42))
    manche_(k, "neop", "r", ((.18, .36, .60, 1.0), (1.9, 1.3, 1.1, 1.0)), (.18, 1.0), 8, None, creux=.4, fronce=((.60, .10, 50, .5),))
    k.membre(gaine(k.vb, k.A, k.b, k.a, (.06, .22), ([.06, .14, .22], [1.9, 2.5, 2.2]), "neop2", "cuirf", 0, 0, (), 7, 34, .6, .5, (1, 1), dos=True, nv=5, far=18), "upperarm_l", "r")
    o.append(chair_(k, AVANT + BRAS, lambda p: (p[:, 0] < 0) & (np.abs(p[:, 0]) > np.interp(p[:, 2], [100, 130], [20, 27])), TEINT, "bras", .5))
    o.append(main_(k, -1, "chair", TEINT))
    for i, t in enumerate((.10, .16, .22)):                                           # bracelets de perles et de verre
        d_, f_, l_ = repere(k.c, k.b)
        c0 = k.c + (k.b - k.c) * t
        if i != 1:
            k.membre(anneau_(c0, unit(f_ + d_ * .1), l_, 3.75 + .2 * i, .42, "verre2" if i else "cuivr", 21, 6), "lowerarm_l", "r")
        else:
            for x in np.linspace(0, TAU, 15)[:-1]:
                k.membre(net(H.blob(tuple(c0 + (f_ * math.cos(x) + l_ * math.sin(x)) * 3.95), (.72, .72, .72), "nac" if int(x * 2.2) % 3 else "corail_a", sub=1), 20), "lowerarm_l", "r")
    for q in bandage(k.vb, k.A, k.c, k.b, .36, .84, 6, 1.25, "lin", .45, 4):
        k.membre(q, "lowerarm_l", "r")
    # Ceinture, outils de verrier, filet de flotteurs
    o.append(bague(tv, D, 99.0, 2.3, .5, .5, "cuirb", "cuivr", 2.0, .8, t="pelvis", bord=.4))
    o.append(bague(tv, D, 95.0, 1.5, 3.0, 1.1, "cuirf", "cuivr", 2.8, .7, t="pelvis", bord=.3))
    p = tv.onto(D, [(0, 0, 99.2)], (0, -1, 0), 3.4)[0]
    o += tags(boucle4(p, (0, -1, 0), (1, 0, 0), 3.1, 2.8, "cuivr", .5) + cabochon(tuple(p), 1.5, 1.5, "corail_a", "nac", (0, -1, 0), .9, 12, .4), "pelvis")
    wv = lambda Q: .22 * np.clip((97 - Q[:, 2]) / 45, 0, 1)
    pt = lambda a, z, off: enroule(tv, D, (0, -1.2, 70), (0, -1.2, 160), np.array([[a]]), np.array([[(z - 70) / 90]]), off, 40, 0)[0, 0]
    B0 = [(pt(1.15, 90, 7.0) + (0, 0, -3), 5.0, "verre2"), (pt(1.62, 86, 7.2) + (0, 0, -2), 4.2, "rose2"), (pt(1.30, 82, 8.0) + (0, 0, -9), 3.6, "verre3")]
    for i, (p, r, m_) in enumerate(B0):
        o.append(tag(net(H.blob(tuple(p), (r, r, r), m_, sub=3), 0), "skirt", wv))
        d = unit((p - (0, -1.2, p[2])) * (1, 1, 0))
        o.append(tag(reflet_boule(p, r * 1.02, d + (0, -.3, .5), larg=.4, x=.10, a=(-.55, .6)), "skirt", wv))
        for j_ in range(6):
            b = j_ * TAU / 6 + i
            for s in (1, -1):
                q = np.linspace(.10, PI - .10, 10)
                if j_ % 2 == 0 or s > 0:
                    o.append(tag(net(tube(np.stack([np.cos(b + s * q * .5) * np.sin(q) * r * 1.05, np.sin(b + s * q * .5) * np.sin(q) * r * 1.05, np.cos(q) * r * 1.05], 1) + p, .26, 4, M["corde"]), 24), "skirt", wv))
        o.append(tag(net(tube(spline([p + (0, 0, r), (p + pt(1.35, 99, 3.4)) / 2 + d * 1.2, pt(1.35, 98, 3.4)], 9), .42, 5, M["corde"]), 24), "skirt", wv))
    c0 = pt(-1.35, 97.5, 4.0)                                                         # etui : pince, ciseaux, palette
    d = unit((c0 - (0, -1.2, c0[2])) * (1, 1, 0))
    e = np.cross((0, 0, 1), d)
    o.append(tag(poutre([c0 + d * .8 + (0, 0, 1.5), c0 + d * 1.6 + (0, 0, -8), c0 + d * 1.8 + (0, 0, -17)], [4.4, 4.2, 2.8], [1.0], "cuirb", tuple(d), 4, 12, 6, 20), "pelvis"))
    o.append(tag(poutre([c0 + d * 1.6 + (0, 0, -5), c0 + d * 2.0 + (0, 0, -7.6)], [4.6], [1.2], "cuivr", tuple(d), 4, 12, 3, 20), "pelvis"))
    for x, l, m_ in ((-2.4, 8.5, "plomb"), (0, 10.5, "cuivr"), (2.4, 7.0, "plomb")):
        q = c0 + d * 1.6 + e * x
        o.append(tag(poutre([q, q + (0, 0, l * .6) + d * .5, q + (0, 0, l) + d * 1.4], [.55, .5, .7], [.45], m_, tuple(d), 4, 7, 5, 20), "pelvis"))
        o.append(tag(anneau_(q + (0, 0, l + 1.3) + d * 1.6, e, (0, 0, 1), 1.35, .36, m_, 15, 5) if x else net(H.blob(tuple(q + (0, 0, l + .8) + d * 1.5), (1.3, 1.3, 1.5), "corail_a", sub=2), 0), "pelvis"))
    # Tablier de verrier brule, releve ; pans arriere en queue de raie
    ch = dechire(9, 5, (0, 1.6), 1)
    def jupon(a0, a1, z0, z1, r1, ourlet, creux=1.0, plis=5, r0=3.0):
        def f(u, w):
            a = a0 + (a1 - a0) * u
            q = np.vectorize(lambda x: np.linalg.norm((pt_[int(round(x * 20))] - (0, -1.2, 0))[:2]))(u)
            r = q + r1 * w ** 1.1 + creux * pli(u * TAU * plis / 2 + 1.0) * w ** .8
            z = z0 + (z1 - z0 + ourlet(u)) * w
            return np.sin(a) * r, -1.2 - np.cos(a) * r, z
        pt_ = [pt(a0 + (a1 - a0) * i / 20, z0, r0) for i in range(21)]
        return f
    o.append(pan(jupon(-1.10, .15, 95, 66, 7.0, lambda u: ch(u) + 9 * np.abs(u - .35) ** 1.5, .8, 5, 2.6), "tablier", "cuirf", 20, 17, .5, .8, (0, 0, 80), "skirt", .30, (1, 1, 1, 1), "cuirb", (.6, .3), 18, 14))
    q = [jupon(-1.10, .15, 95, 66, 7.0, lambda u: 0 * u, .8, 5, 2.6)(np.array(x), np.array(y)) for x, y in ((.40, .28), (.86, .28), (.40, .78), (.86, .78))]
    G = bil(np.array(q, float).reshape(2, 2, 3), *np.meshgrid(np.linspace(0, 1, 8), np.linspace(0, 1, 6))) + unit(A3(-.35, -1, .15)) * .9
    o.append(tag(coque(G, "cuirb", "cuirf", (0, 0, 80), .5, .5, .2, .14, -.3, 8, 6, False, (1, 1, 1, 1), angle=24), "skirt", .15))
    for s, zb_ in ((1, 44), (-1, 52)):
        o.append(pan(jupon(*((PI - 1.30, PI - .06) if s > 0 else (PI + .06, PI + 1.30)), 96, zb_, 17, lambda u: 26 * np.abs(u - .22) ** 1.25, 1.7, 6, 2.4), "neop2", "nac", 24, 21, .5, .9, (0, 0, 80), "skirt", .40, (1, 1, 1, 1), "cuirc", (.7, .35), 22, 18))
        for q in (.20, .42, .66, .86):                                                 # nervures cousues, comme une aile de raie
            a0, a1 = (PI - 1.30, PI - .06) if s > 0 else (PI + .06, PI + 1.30)
            P = [jupon(a0, a1, 96, zb_, 17, (lambda u: 26 * np.abs(u - .22) ** 1.25), 1.7, 6, 3.3)(np.array(.22 + (q - .22) * (.55 + .45 * w)), np.array(float(w))) for w in np.linspace(.04, .93, 9)]
            o.append(tag(net(tube(spline(np.array(P, float), 14), np.interp(np.linspace(0, 1, 14), [0, 1], [.62, .30]), 5, M["cuirf" if q != .42 else "nac"]), 26), "skirt", lambda Q, z=zb_: .40 * np.clip((96 - Q[:, 2]) / (96 - z), 0, 1) ** 1.4))
    # Jambes : neoprene, panneaux corail, genouilleres, coutures jusque derriere
    jambe_(k, "neop", ((-.02, .12, .45, .80, 1.0), (.8, 1.0, .9, .9, .9)), fronce=((.08, .07, 60, .45), (.90, .06, 60, .4)), creux=.3)
    tibia_(k, "neop", (.40, 1.03), ((.40, .55, .85, 1.03), (.7, .8, 1.0, 1.0)), ((.95, .06, 60, .5),), 4, .3)
    piece_(k, k.vj, k.L, k.g, k.h, lambda w: .75 + .1 * w, lambda w: 2.15 - .1 * w, .08, lambda u: .92 - .10 * np.abs(u * 2 - 1), "cuirc", "cuirf", 1.35, "thigh_l", "lr", .45, .45, 12, 11, (.5, .3))
    couture_m(k, k.vj, k.L, k.g, k.h, [(PI, .02), (PI - .15, .45), (PI + .1, .95)], 1.5, "cuirf", .34, "thigh_l")
    couture_m(k, k.vj, k.L, k.g, k.h, [(PI + .9, .30), (PI + .2, .56), (PI - .75, .62)], 1.5, "cuirf", .30, "thigh_l")
    piece_(k, k.vj, k.L, k.g, k.h, PI - .75, PI + .45, .60, .84, "cuirf", "cuirb", 1.45, "thigh_l", "r", .45, .35, 7, 8, croix="lin")
    piece_(k, k.vj, k.L, k.p, k.g, lambda w: -.95 + .1 * w, lambda w: .95 - .1 * w, lambda u: .80 + .10 * np.abs(u * 2 - 1), lambda u: 1.12 - .06 * np.abs(u * 2 - 1), "nac", "cuivr", 1.5, "calf_l", "lr", .7, .55, 10, 13, (.5, .3), bombe=1.0)
    for t in (.84, 1.03):
        anneau_membre(k, k.vj, k.L, k.p, k.g, t, .8, 1.5, "cuirb", "cuivr", .5, .25, "calf_l", "lr", 30, .3, 18)
    for z, s in ((77, "l"), (71, "l")):
        anneau_membre(k, k.vj, k.L, k.g, k.h, (z - k.g[2]) / (k.h[2] - k.g[2]), .9, 2.0, "cuirb", "cuivr", .5, .25, "thigh_l", s, 32, .5, 20)
    p = (k.g + (k.h - k.g) * .56) + A3(10.4, -1.0, 0)                                   # couteau de plongee
    k.membre(poutre([p + (0, 0, 9), p + (0, 0, 0), p + (-.6, 0, -11)], [1.9, 2.1, 1.2], [.9], "cuirc", (1, 0, 0), 4, 10, 6, 20), "thigh_l", "l")
    k.membre(poutre([p + (0, 0, 10), p + (.2, 0, 17)], [1.0, 1.3], [1.0], "nac", (1, 0, 0), 3, 8, 4, 20), "thigh_l", "l")
    k.membre(poutre([p + (0, -2.4, 9.6), p + (0, 2.4, 9.6)], [.8], [1.1], "cuivr", (1, 0, 0), 4, 8, 3, 20), "thigh_l", "l")
    # Grosses bottes : tige epaisse, semelle de plomb, coque de cuivre, trois sangles
    F = chausse(k, "botte", "plomb", 29, pointe_=1.10)
    vj = k.vj
    F = (F - .9).astype(np.float32)                                                  # epaisses : on dirait qu'elles marchent seules
    k.membre(tailler(plaque(vj, F, -.2, .9, np.maximum(vj.Z - 27, 3.4 - vj.Z), "botte", 3600, .4), 3.6, .8), "foot_l")
    k.membre(tailler(plaque(vj, F, .3, 2.5, np.maximum(vj.Z - 4.2, .02 - vj.Z), "plomb", 1700, .5), 3.4, .7), "foot_l")
    k.membre(tailler(plaque(vj, F, .3, 2.0, np.maximum(vj.Y + 12.0 + .35 * vj.Z, 3.6 - vj.Z), "cuivr", 1300, .4), 3.4, .8), "foot_l")
    k.membre(tailler(plaque(vj, F, .3, 1.9, np.maximum(np.maximum(1.4 - vj.Y, vj.Z - 12.5), 3.6 - vj.Z), "cuirf", 1000, .4), 3.2, .8), "foot_l")
    G = gaine(vj, F, k.p, k.g, (.42, .70), ([.42, .52, .62, .70], [1.0, 1.9, 2.9, 3.4]), "cuirc", "nac", 0, 0, (), 9, 40, .9, .9, (1, 1), dos=True, nv=8, far=20)
    k.membre(G, "calf_l")
    for z in (9.5, 15.5, 21.5):
        T_ = (z + np.linspace(1.0, -1.0, 5)[:, None] - k.p[2]) / (k.g[2] - k.p[2])
        k.membre(coque(enroule(vj, F, k.p, k.g, np.linspace(-PI, PI, 34, endpoint=False)[None], T_, .9, 18, 1.0, True), "cuirb", "cuivr", tuple(k.p + (k.g - k.p) * (z / 45)), .6, .3, .12, .12, -.2, 34, 3, True, (1, 1, 0, 0)), "calf_l")
        q = enroule(vj, F, k.p, k.g, np.array([[.95]]), np.array([[(z - k.p[2]) / (k.g[2] - k.p[2])]]), 1.7, 20, 0)[0, 0]
        for x in boucle4(q, unit(A3(.8, -.6, 0)), (0, 0, 1), 1.5, 1.3, "cuivr", .32):
            k.membre(x, "calf_l")
    couture_m(k, vj, F, k.p, k.g, [(PI, .10), (PI, .30), (PI, .46)], 1.1, "cuirf", .45, "calf_l")
    allege(o, ("botte", "plomb", "cuirb", "neop2"), .5)
    allege(o, ("corde", "nac", "cuirf", "crin"), .62)
    allege(o, ("chair",), .55)
    allege(o, ("neop", "cuirc", "laquec"), .72)
    allege(o, ("corde",), .8)
    o += pour_arme(canne())
    log("corps")
    return o, T


if __name__ == "__main__":
    principal2(globals())
