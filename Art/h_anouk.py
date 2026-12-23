"""Anouk, la Dame des Glaces Bleues : parka de phoque et de laine blanche brodee de rouge, capuche de fourrure rabattue, masque d'os sur le front, mains prises de givre, harpon de narval (voir CHAMPIONS_60.md, 38).

Lancer : pool.ps1 'h_anouk:croquis38' | 'h_anouk:champion38' | 'h_anouk:arme38'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from lot30 import *
from h_ferreol import anneau_membre
from h_grimald import bilan, drape, fonte, rapiece
from h_hilda import cristal_, repere_etoffe
from h_hilda import tresse as natte
from h_marla import sourire
from h_olga import rayons
from h_vauquelin import nez_rond
from h_perle import _noeuds, cadre_, couture_, couture_m, irise, morceau, piece_, pose_, trapeze, use_

brancher(sys.modules[__name__])
_coque = bd._coque
SQUELETTE = "Quinn"
TEINT = (.450, .222, .128)
NOIR_, NOIRC = A3(.012, .012, .018), A3(.085, .085, .120)
POIL, POILC = A3(.230, .240, .270), A3(.800, .800, .780)
CYAN = (.35, .95, 1.0)
FROID = ((.020, .110, .260), (.120, .560, .820), (.780, .970, 1.0))


# ------------------------------------------------------------------ Matieres
def matieres_():
    matieres()
    N = dict(genre=None)
    mk("os", (.600, .510, .370), .48, .0, lo=.38, hi=1.5, edge=1.7, scale=.05, ao=7, bump=.14, cavity=1.0, **N)
    mk("osc", (.760, .680, .540), .40, .0, lo=.45, hi=1.4, edge=1.6, scale=.05, ao=6, bump=.08, cavity=1.0, **N)
    mk("grave", (.330, .030, .024), .6, .0, lo=.5, hi=1.4, edge=1.2, scale=.05, ao=4, bump=.05, cavity=.7, **N)
    for n, c, r, e in (("glace1", (.014, .100, .230), .10, .05), ("glace2", (.070, .400, .640), .10, .14), ("glace3", (.460, .850, .960), .14, .24)):
        mk(n, c, r, .02, emis=e, lo=.55, hi=1.5, edge=1.8, scale=.05, ao=4, bump=.05, cavity=.5, **N)
    mk("givre", (.640, .790, .860), .55, .0, emis=.05, lo=.5, hi=1.4, edge=1.7, scale=.04, ao=5, bump=.22, cavity=.9, **N)
    mk("ferf", (.050, .056, .070), .42, .85, lo=.45, hi=2.0, edge=2.1, scale=.05, ao=6, bump=.12, cavity=.95, **N)
    irise("glace2", (.20, .74, .92), (.030, .16, .46), .55, 1.6, .05)
    irise("glace3", (.86, .97, 1.0), (.24, .62, .90), .55, 1.8, .05)
    use_("os", (.260, .170, .095), (.55, .68), .12, .6)
    braise_("cyan_a", (.20, .85, 1.0))
    braise_("cyan_b", (.74, .98, 1.0))
    for n, c in (("os", (.74, .65, .50)), ("osc", (.90, .83, .69)), ("grave", (.52, .08, .06)), ("glace1", (.05, .20, .38)), ("glace2", (.16, .56, .78)), ("glace3", (.64, .92, .98)), ("givre", (.78, .90, .95)), ("ferf", (.10, .11, .14)), ("cyan_a", (.36, .92, 1)), ("cyan_b", (.86, 1, 1))):
        M[n].diffuse_color = (*c, 1)


def glacon(a, b, w, e=.45, mat="glace2", haut=(1, 0, 0), t=.30, dents=0, seed=1):
    """Lame de glace a facettes ; dents > 0 : bords ebreches."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = unit(b - a)
    n = unit(np.asarray(haut, float) - d * (np.asarray(haut, float) @ d))
    s = np.cross(d, n)
    g = np.random.default_rng(seed)
    if not dents:
        m = a + (b - a) * t
        V = [a, m + s * w, m + n * w * e, m - s * w, m - n * w * e, b]
        F = [(0, 2, 1), (0, 3, 2), (0, 4, 3), (0, 1, 4), (5, 1, 2), (5, 2, 3), (5, 3, 4), (5, 4, 1)]
    else:
        k = np.r_[0, np.linspace(t * .6, .97, dents), 1]
        V, F = [], []
        for i, q in enumerate(k):
            r = np.interp(q, [0, t, .6, 1], [.45, 1, .78, .0]) * w * (1 + (.12 if i % 2 else -.10) * (0 < q < 1))
            c = a + (b - a) * q
            V += [c + s * r, c + n * r * e + s * r * .18, c + n * r * e * .9 - s * r * .30, c - s * r * g.uniform(.86, 1.1), c - n * r * e - s * r * .12, c - n * r * e * .9 + s * r * .30]
        for i in range(len(k) - 1):
            F += [(i * 6 + j_, i * 6 + (j_ + 1) % 6, i * 6 + 6 + (j_ + 1) % 6, i * 6 + 6 + j_) for j_ in range(6)]
        F += [tuple(range(6))[::-1], tuple(range(len(V) - 6, len(V)))]
    o = mesh("glacon", np.array(V), F, M[mat])
    bpy_normales(o)
    return net(o, 6)


def trace(G, P, mat, r=.34, h=1.0, n=24, seg=5, ax=-1.2):
    """Cordon cousu sur une grille d'etoffe le long de points (u, w) en 0..1."""
    S = spline(np.array([(a, b, 0) for a, b in P], float), n)
    out = []
    for a, b, _ in S:
        i, j_ = np.clip(b, 0, 1) * (G.shape[0] - 1), np.clip(a, 0, 1) * (G.shape[1] - 1)
        p = np.ravel(bil(G, np.array([[np.clip(a, 0, 1)]]), np.array([[np.clip(b, 0, 1)]])))
        out.append(p + unit((p - (0, ax, p[2])) * (1, 1, 0)) * h)
    return net(tube(np.array(out), r, seg, M[mat]), 24)


# ------------------------------------------------------------------ L'arme
def narval():
    """Harpon de narval : la dent torse sert de hampe, un fer de glace bleue pris dans une douille d'os grave, la ligne lovee autour."""
    L = []
    m, n = 14, 104                                                                   # la dent, torsade profonde
    z = np.linspace(-92, 92, n)
    R = np.interp(z, [-92, -80, -40, 0, 45, 92], [.5, 1.35, 1.9, 2.2, 2.65, 3.1])
    a = np.linspace(0, TAU, m, endpoint=False)
    V, F = [], []
    for i in range(n):
        q = np.abs(np.sin(1.5 * a - z[i] * .165)) ** .7
        r = R[i] * (.80 + .30 * q)
        V.append(np.stack([np.cos(a) * r, np.sin(a) * r, 0 * a + z[i]], 1))
        if i:
            F += [((i - 1) * m + j_, (i - 1) * m + (j_ + 1) % m, i * m + (j_ + 1) % m, i * m + j_) for j_ in range(m)]
    F += [tuple(range(m))[::-1], tuple(range((n - 1) * m, n * m))]
    q = mesh("dent", np.concatenate(V), F, M["osc"])
    bpy_normales(q)
    L.append(net(q, 34))
    for k_ in range(3):                                                              # la glace a coule dans le creux de la torsade
        t = np.linspace(28, 90, 40)
        b = (t * .165 + k_ * PI) / 1.5
        r = np.interp(t, z, R) * .92
        L.append(net(tube(np.stack([np.cos(b) * r, np.sin(b) * r, t], 1), np.interp(t, [28, 50, 90], [.08, .42, .62]), 5, M["cyan_a" if k_ == 0 else "glace3"]), 0))
    poignee(L, -14, 14, 2.45, "cuirb" if "cuirb" in M else "cuir", "grave", 1.5, 1.0)
    bagues(L, [(-16, 1.3, 3.2), (16, 1.3, 3.3), (-60, 1.0, 2.6)], "os")
    # Talon : pic d'os et eperons de glace
    L.append(net(pointe([(0, 0, -78), (0, 0, -90), (0, 0, -104)], 2.4, .05, "os", 8, 8), 24))
    for i in range(5):
        b = i * TAU / 5
        e = A3(math.cos(b), math.sin(b), 0)
        L.append(cristal_([e * 1.2 + (0, 0, -80), e * 3.6 + (0, 0, -87), e * (4.6 + i % 2) + (0, 0, -94 - 3 * (i % 3))], 1.3, FROID, i))
    # Douille d'os gravee
    L.append(net(lathe([(3.0, 74), (4.4, 75), (4.9, 78), (4.2, 81), (4.0, 88), (4.6, 95), (6.2, 100), (6.4, 103), (5.0, 105)], 10, M["os"], "douille"), 20))
    for z_, r in ((78, 5.0), (90.5, 4.3), (101.5, 6.5)):
        L.append(bague_((0, 0, z_), [(r - .5, -.55), (r + .18, -.55), (r + .18, .55), (r - .5, .55)], "grave", 20))
    for i in range(10):
        b = i * TAU / 10
        e = A3(math.cos(b), math.sin(b), 0)
        L.append(net(tube([e * 4.15 + (0, 0, 83), e * 4.1 + (0, 0, 86), e * 4.5 + (0, 0, 88.6)], [.05, .34, .05], 4, M["grave"]), 0))
        if i % 2:
            L.append(net(H.blob(tuple(e * 4.35 + (0, 0, 94)), (.5, .5, .5), "grave", sub=1), 0))
    # Le fer de glace : une grande lame ebrechee, deux barbes, un coeur qui luit
    L += [glacon((0, 0, 97), (0, 0, 156), 9.6, .34, "glace2", (1, 0, 0), .24, 9, 4), glacon((0, 0, 100), (0, 0, 147), 5.4, .74, "glace3", (1, 0, 0), .22, 0)]
    for s in (1, -1):
        L += [glacon((s * 2.8, 0, 118), (s * 3.0, 0, 134), 2.0, .5, "cyan_b", (s, 0, 0), .5)]
        for (y0, z0), (y1, z1), (y2, z2), w_ in (((4.5, 122), (14.5, 114), (19.0, 98), 3.6), ((3.5, 108), (11.0, 101), (14.0, 88), 2.9)):
            L.append(cristal_([(0, s * y0, z0), (0, s * y1, z1), (0, s * y2, z2)], w_, FROID, int(z0) + s, ((1, 0, 0), .45), 6))
    g = np.random.default_rng(5)
    for i in range(16):                                                              # couronne de petits cristaux
        b = i * TAU / 16 + g.uniform(-.1, .1)
        e = A3(math.cos(b), math.sin(b), 0)
        l = g.uniform(7, 15) * (1.25 if i % 4 == 0 else 1)
        L.append(cristal_([e * 3.6 + (0, 0, 100), e * (6.0 + l * .20) + (0, 0, 101 + l * .5), e * (6.6 + l * .42) + (0, 0, 101 + l)], g.uniform(1.2, 1.9), FROID, i, None, 5))
    for i in range(5):                                                               # eclats qui flottent autour de la lame
        b = i * TAU / 5 + .4
        c = A3(math.cos(b) * (9 + 2 * (i % 2)), math.sin(b) * (13 + 3 * (i % 3)), 130 + 7 * (i % 3) - 3 * i)
        d = unit(g.normal(size=3) + (0, 0, 1.6))
        L.append(glacon(c - d * 2.4, c + d * 3.4, 1.35, .6, ("glace3", "cyan_a", "glace2")[i % 3], (1, .2, 0), .4))
    # La ligne : boucles serrees sous la douille, un lache, un flotteur de peau, des breloques
    t = np.linspace(0, TAU * 7, 120)
    L += [net(q, 0) for q in corde(np.stack([np.cos(t) * 3.7, np.sin(t) * 3.7, 58 + t / TAU * 1.75], 1), 1.0, "corde" if "corde" in M else "os", 40, 120, 2, 5)]
    P = [(0, 3.6, 58), (0, 7.0, 52), (0, 9.5, 42), (0, 7.8, 31), (0, 4.6, 24), (0, 2.9, 20)]
    L += [net(q, 0) for q in corde(P, .9, "corde" if "corde" in M else "os", 12, 40, 2, 5)]
    for i, (p, m_, r) in enumerate((((.2, 9.6, 41), "osc", 1.4), ((0, 8.6, 35), "grave", 1.1), ((.1, 8.9, 48.5), "osc", 1.2))):
        L.append(net(H.blob(p, (r, r, r * 1.2), m_, sub=2), 20))
    for i, (dz, l) in enumerate(((0, 8), (-2, 11), (2, 6))):
        p = A3((i - 1) * 1.2, -4.0, 76 + dz * .3)
        L += [net(tube(spline([p, p + (0, -1.8, -2.5), p + ((i - 1) * .6, -2.2, -l)], 7), .24, 4, M["cuirb" if "cuirb" in M else "cuir"]), 0), glacon(p + ((i - 1) * .6, -2.2, -l + .4), p + ((i - 1) * .7, -2.3, -l - 5), 1.0, .5, "glace3" if i != 1 else "osc", (1, 0, 0), .4)]
    return L


arme_seule = narval


# ------------------------------------------------------------------ La tete
def masque():
    """Masque d'os, repere local : face vers -Y, haut +Z, centre a l'origine. Deux fentes, un museau, des signes rouges."""
    L = []
    U, W = np.meshgrid(np.linspace(-1, 1, 29), np.linspace(-1, 1, 27))
    la = 8.6 * np.interp(W, [-1, -.7, -.2, .3, .75, 1], [.40, .72, .95, 1.0, .86, .52])
    x, z = U * la, W * 10.0 - .9 * np.abs(U) ** 2 * (W > 0)
    y = -5.6 * (1 - np.abs(U) ** 2.4) * np.interp(W, [-1, -.5, .4, 1], [.55, .95, 1.0, .60])
    y = y - 2.4 * np.exp(-((U / .20) ** 2)) * np.interp(W, [-1, -.55, -.35, .15, .4, 1], [.2, .75, 1.0, .75, .15, 0])      # arete du nez
    y = y + 1.7 * np.exp(-(((np.abs(U) - .47) / .27) ** 2) - (((W - .18 - .10 * np.abs(U)) / .13) ** 2))                      # creux des yeux
    y = y - .9 * np.exp(-(((np.abs(U) - .50) / .30) ** 2) - (((W - .40) / .09) ** 2)) - .8 * np.exp(-(((np.abs(U) - .55) / .22) ** 2) - (((W + .22) / .16) ** 2))
    L.append(coque(np.stack([x, y, z], 2), "osc", "os", (0, 30, 0), 1.0, .7, .26, .16, -.3, 28, 26, False, (1, 1, 1, 1), True, angle=18))
    f = lambda u, w, h=.35: A3(np.interp(w, [-1, -.7, -.2, .3, .75, 1], [.40, .72, .95, 1.0, .86, .52]) * 8.6 * u, 0, w * 10.0) + A3(0, float(y[int(round((w + 1) * 13)), int(round((u + 1) * 14))]) - h - .75, 0)
    for s in (1, -1):
        L.append(net(tube([f(s * .20, .13, -.2), f(s * .44, .19, .0), f(s * .74, .29, -.2)], [.10, .85, .10], 6, M["sombre"]), 0))      # fentes des yeux
        L.append(net(tube([f(s * .16, .16, .15), f(s * .44, .24, .55), f(s * .80, .36, .15)], [.08, .20, .06], 4, M["cyan_a"]), 0))
        for w0, w1, u0 in ((-.12, -.42, .62), (-.18, -.50, .48), (-.10, -.32, .76)):
            L.append(net(tube([f(s * u0, w0), f(s * (u0 - .06), (w0 + w1) / 2, .45), f(s * (u0 - .16), w1)], [.06, .30, .06], 4, M["grave"]), 0))
        for i in range(4):
            L.append(net(H.blob(tuple(f(s * (.16 + .17 * i), .60 - .05 * i, .3)), (.42, .30, .42), "grave", sub=1), 0))
    L.append(net(tube([f(0, .92, .1), f(0, .72, .4), f(0, .46, .2)], [.08, .42, .08], 4, M["grave"]), 0))
    L.append(net(tube([f(-.42, -.66, .05), f(-.2, -.72, .3), f(0, -.73, .5), f(.2, -.72, .3), f(.42, -.66, .05)], [.08, .36, .45, .36, .08], 5, M["sombre"]), 0))
    for i in range(5):                                                               # petites dents taillees
        L.append(net(pointe([f((i - 2) * .10, -.68, .2), f((i - 2) * .10, -.79, .5)], .45, .05, "os", 3, 5), 20))
    for i, (u, l) in enumerate(((-.62, 6.5), (-.32, 9.0), (0, 11.0), (.32, 9.0), (.62, 6.5))):      # une crete d'aiguilles de glace
        p = f(u, .95, -.6)
        L.append(cristal_([p - (0, 0, 1), p + (u * 2.5, 1.2, l * .5), p + (u * 5.0, 3.0, l)], 1.3, FROID, i, None, 5))
    return L


def tete(k):
    peau = A3(*TEINT)
    v, T = tete4(k, TEINT, dict(angle=(1.15, -.10, .05), joue=(1.45, -1.75, .10), pommette=(1.00, -.70, .40), tempe=(.45, 0, 0), racine=(.16, .80, -.15), nez=(0, .35, .30), base_nez=(0, .10, .20), aile=(.62, -.12, .10), menton=(0, .10, .35), menton2=(.55, -.10, .20), levre=(0, -.40, .05), bouche=(.20, -.05, .15), arcade=(.12, .45, .20), coin_int=(.12, -.05, -.16), coin_ext=(.12, 0, .22), front=(0, -.20, .10), oreille=(-.10, 0, 0)), 12500, 1.03, retouche=vieux(.16, nez_rond(.75, sourire(.35, .10))),
                 iris=(.075, .040, .022), sourcil=(.014, .012, .016), levres=(.360, .110, .085), fronce=-.10, epais=1.55, cils=True, fard=(.300, .105, .075), taches=16, regard=(-.05, -.03), sourcils=[(1.35, 2.30), (2.6, 2.75), (4.1, 2.95), (5.4, 2.70), (6.3, 2.15)],
                 marques=[([(3.7, -3.0), (5.2, -3.2)], [1.1, .8], (.560, .150, .095), .60, True), ([(0, -3.4), (0, -3.9)], [.5, .8], (.560, .160, .110), .40, False), ([(4.9, .20), (5.8, .55)], [.06, .02], tuple(peau * (.5, .35, .35)), .6, True), ([(4.9, -.15), (5.9, -.10)], [.06, .02], tuple(peau * (.5, .35, .35)), .6, True), ([(1.75, -2.7), (2.75, -4.2), (3.3, -5.6)], [.03, .10, .02], tuple(peau * (.55, .38, .38)), .5, True)]
                 + [([(x, z), (x + .04, z)], [r_, r_], (.70, .90, .97), .85, True, .25) for x, z, r_ in ((4.4, -1.9, .13), (5.0, -1.6, .10), (5.5, -2.2, .12), (4.9, -2.5, .08), (5.9, -1.4, .08), (6.0, -2.9, .09))])
    r = np.random.default_rng(38)
    cap = v.nu - .45
    T.append(tag(tailler(crane_cheveux(v, NOIR_ * 1.4, 8.2, 2.2, -6.8, .5, 0, 6.5, gonfle=.35, pointe_=-.4), 2.6, .6), "head"))
    L = []
    for s in (1, -1):                                                                # deux nappes lisses, de la raie vers les nattes
        for i in range(11):
            q = i / 10
            a = .22 + 2.55 * q
            c, y = math.sin(a), -math.cos(a)
            L.append([(s * .04, -.78 + 1.35 * q, .92 - .10 * abs(q - .4)), (s * (.30 + .22 * math.sin(q * PI)), -.80 + 1.45 * q, .78), (s * (.78 + .16 * math.sin(q * PI)), -.52 + 1.05 * q, .30 - .05 * q), (s * .96, .02 + .42 * q, -.20), (s * .88, .32 + .15 * q, -.50)])
    T += peignees(v, cap, L, NOIR_ * 1.5, NOIRC, 1.75, 11, larg=(.3, 1, 1.15, 1.0, .5), ep=.40, l0=.2, l1=1.0, n=10, var=(.8, 1.9), vr=.25)
    for i in range(7):                                                               # nuque : meches separees par la raie du dos
        a = PI + (i - 3) * .20
        s, y = math.sin(a), -math.cos(a)
        p = sur_crane(v, cap, [(s * .4, y * .8, .75), (s * .9, y, .15), (s * .9 + .25 * np.sign(s + 1e-3), y * .9, -.40), (np.sign(s + 1e-3) * .82, y * .55, -.62)], .3, .8, n=6)
        T.append(tag(meche4(p, 1.7, NOIR_ * r.uniform(1, 2), NOIRC, 8, (.4, 1, 1.05, .9, .4), dehors=(s, y, .2), ep=.42), "head"))
    # Les deux longues nattes, viroles d'os, laine rouge, larmes de glace
    tv, D = k.vt, k.T
    for s in (1, -1):
        e = e0(s * 8.0, 1.6, -6.8)
        w = tv.onto(D, [(s * 9.4, 0, 146), (s * 9.0, 0, 134), (s * 8.4, 0, 119), (s * 7.6, 0, 104 if s > 0 else 107)], (0, -1, 0), 4.2)
        P = [e + (-s * .3, -.2, 1.8), e + (s * .9, -1.0, -2.6), w[0] + (s * .6, -1.6, 1.5), w[1], w[2], w[3]]
        T += natte(P, [2.0, 2.45, 2.5, 2.3, 2.0, 1.5], NOIR_ * 1.7, NOIRC, 21, "hair", (1, -1), .74, 3 + s)
        S_n = spline(np.array(P), 60)
        for i, (j_, m_, r_) in enumerate(((3, "laineR", 2.35), (22, "osc", 2.75), (24, "laineR", 2.7), (26, "osc", 2.75), (42, "laineR", 2.5), (58, "osc", 2.0))):
            d = unit(S_n[min(59, j_ + 1)] - S_n[j_ - 1])
            T.append(tag(net(tube([S_n[j_] - d * .9, S_n[j_] - d * .6, S_n[j_] + d * .6, S_n[j_] + d * .9], [r_ * .85, r_, r_, r_ * .85], 9, M[m_]), 24), "hair"))
        p, d = S_n[-1], unit(S_n[-1] - S_n[-3])
        for i in range(7):
            b = i * TAU / 7
            f = A3(math.cos(b), .6 * math.sin(b), 0)
            T.append(tag(meche4([p + f * .5, p + d * 2.6 + f * 1.5, p + d * 5.4 + f * 1.3, p + d * (7.6 + r.random()) + f * .3], 1.0, NOIR_ * 1.6, NOIRC, 6, (.6, 1, .9, .5, .02), dehors=f), "hair"))
        q = S_n[24] + unit(A3(s * .5, -1, 0)) * 2.6
        T += [tag(net(tube([q + (0, 0, .6), q + (0, -.3, -2.2)], .16, 4, M["os"]), 0), "hair"), tag(glacon(q + (0, -.3, -2.0), q + (0, -.3, -6.4), .95, .5, "glace3", (0, 1, 0), .4), "hair")]
    # Le masque, releve sur le haut du front, et ses lanieres
    c, R_ = e0(0, -5.6, 12.6), rot(-58, 0, 0)
    for q in masque():
        setV(q, (getV(q) * .98) @ R_.T + c)
        T.append(tag(q, "head"))
    for s in (1, -1):
        p = sur_crane(v, cap, [(s * .72, -.55, .72), (s * .98, -.10, .30), (s * .92, .45, .05), (s * .45, .92, .02), (0, 1, .02)], 1.5, 1.3, n=12)
        T.append(tag(ruban(p, .75, "laineR", None, (0, 0, 1), "head", 0, .4, .3, 16, dehors=tuple(e0(0, 1.7, 2.6))), "head"))
    p = sur_crane(v, cap, [(0, 1, .02)] * 2, 1.8, 1.8, n=2)[0]
    T.append(tag(net(H.blob(tuple(p), (1.6, .9, 1.3), "osc", sub=2), 20), "head"))
    for s in (1, -1):
        T.append(tag(ruban([p, p + (s * 1.2, 1.4, -2.5), p + (s * 2.0, 1.2, -6.5), p + (s * 2.2, 1.8, -10)], .8, "laineR", None, (1, 0, 0), "hair", .1, .35, .3, 12), "hair"))
    log("tete")
    return v, T


# ------------------------------------------------------------------ Le champion
def champion38():
    reset()
    rig("Quinn")
    x, y, aa = toile_()
    tri = lambda x_, y_, h, w: np.clip((h * (1 - np.abs(x_) / w) - y_) / aa + .5, 0, 1) * (y_ > 0)
    X2 = (x * 2) % 1 - .5
    q = np.max([tri(X2, y - .10, .22, .44), np.clip((.018 - np.abs(y - .05)) / aa + .5, 0, 1), np.clip((.018 - np.abs(y - .93)) / aa + .5, 0, 1), tri(X2, .90 - y, .22, .44), np.clip((.070 - np.hypot(X2 * .5, y - .5)) / aa + .5, 0, 1), np.clip((.024 - np.abs(np.hypot((np.abs(X2) - .5) * .5, y - .5) - .10)) / aa + .5, 0, 1)], 0) * (1 - tri(X2, y - .10, .10, .20))
    motif("frise", q)
    motif("grains", np.clip((.16 - np.hypot((x * 2) % 1 - .5, (y * 2) % 1 - .5)) / aa * .5 + .5, 0, 1))
    mats3(phoque=S_((.090, .108, .135), lo=.45, hi=1.9, rough=.42), laineb=S_((.640, .620, .570), lo=.5, hi=1.4, rough=.85), laineR=S_((.420, .024, .022), lo=.5, hi=1.6, rough=.8), peaub=CUIR_((.330, .215, .130)), cuirb=CUIR_((.115, .058, .038)), doubl=S_((.250, .200, .165), lo=.5, hi=1.5), bottes=S_((.480, .460, .420), lo=.5, hi=1.5, rough=.8), mitan=S_((.055, .060, .080), lo=.5, hi=1.7),
          lueur=GLOW_(CYAN), eclat=GLOW_((1, 1, 1)))
    matieres_()
    brode("laineb", "frise", 9.0, (.430, .020, .020), None, .0, .95)
    brode("laineR", "grains", 2.2, (.780, .700, .560), None, .0, .8)
    brode("bottes", "frise", 6.5, (.360, .020, .022), None, .0, .85)
    brode("mitan", "frise", 6.0, (.560, .530, .460), None, .0, .75)
    use_("phoque", (.018, .020, .030), (.56, .62), .20, .92, graine=2)                   # les ocelles du pelage
    use_("phoque", (.300, .330, .370), (.60, .70), .13, .60, graine=6)
    use_("laineb", (.330, .290, .240), (.60, .72), .08, .6, graine=3)
    use_("bottes", (.230, .180, .130), (.56, .68), .10, .7, graine=4)
    use_("peaub", (.130, .070, .040), (.56, .68), .10, .7)
    bd.PLANS.clear()
    bd.PLANS.update(phoque=8.0, laineb=6.0, peaub=6.0, doubl=8.0, bottes=5.0, cuirb=4.5)
    o = []
    k = Chair(o, "femme", {"chest": 1.06, "clav": 1.10, "neck": 1.12, "spine": 1.12, "pelvis": 1.10, "upper": 1.12, "fore": 1.10, "mi": 1.08, "thigh": 1.08, "shin": 1.08})
    trapeze(k, 3.2, 8.2, 4.8)
    v, T = tete(k)
    tv, D = k.vt, k.T
    pt = lambda a_, z_, off: enroule(tv, D, (0, -1.2, 70), (0, -1.2, 160), np.array([[a_]]), np.array([[(z_ - 70) / 90]]), off, 40, 0)[0, 0]
    # La parka : courte devant, echancree aux hanches, longue pointe ronde derriere
    n, m = 40, 96
    TH = np.linspace(-PI, PI, m, endpoint=False)[None]
    w = np.linspace(0, 1, n)[:, None]
    zb = lambda a: 73 + 15 * np.exp(-((np.abs(a) - 1.62) / .38) ** 2) - 43 * sstep(1.75, 2.75, np.abs(a)) - 5 * np.exp(-(a / .55) ** 2)
    Z = 150.0 + (zb(TH) - 150.0) * w
    G = drape(tv, D, TH, Z, 1.9, 0, lisse=1.8, bas=98.0)
    r_ = np.clip((101 - Z) / 50, 0, 1.3)
    dos = .5 - .5 * np.cos(TH)
    ex = r_ * (6.5 + 10 * dos ** 2) + 1.4 * pli(TH * 8 + .7 * np.sin(TH * 2)) * np.clip(r_ * 2.2, 0, 1) + .5 * np.sin(Z * .8 + 2 * np.sin(TH * 2)) * np.exp(-((Z - 102) / 7) ** 2)
    G = G + unit((G - (0, -1.2, 0)) * (1, 1, 0)) * ex[..., None]
    wv = lambda P: .34 * np.clip((96 - P[:, 2]) / 56, 0, 1) ** 1.4
    et = lambda q_: etiquette(q_, lambda P: (np.where(P[:, 2] > 98, H.ID["auto"], H.ID["skirt"]), wv(P)))
    o.append(et(coque(G, "phoque", "peaub", (0, -1.2, 110), .9, .7, .26, .16, -.3, 92, 30, True, (0, 1, 0, 0), True, doublure="doubl", angle=28)))
    out = unit((G - (0, -1.2, 0)) * (1, 1, 0))
    # Bande de laine brodee qui suit l'ourlet, puis sa fourrure
    s_ = np.linspace(0, 1, 7)[:, None]
    I_ = np.stack([np.interp(1 - .21 * s_[:, 0], w[:, 0], G[:, j_, c_]) for j_ in range(m) for c_ in range(3)], 1).reshape(7, m, 3)[::-1]
    O_ = unit((I_ - (0, -1.2, 0)) * (1, 1, 0))
    o.append(et(coque(I_ + O_ * 1.45, "laineb", "laineR", (0, -1.2, 70), .5, .55, .24, .14, -.3, 92, 6, True, (1, 1, 0, 0), True, angle=26)))
    H1 = G[-1] + out[-1] * .4
    H1 = np.vstack([H1, H1[:1]])
    l_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(H1, axis=0), axis=1))]
    H1 = np.stack([np.interp(np.linspace(0, l_[-1], 97), l_, H1[:, c_]) for c_ in range(3)], 1)      # touffes a pas egal, meme sur les grands bords du dos
    fr = fourrure(H1 + (0, 0, .3), lambda p: p - A3(0, -1.2, p[2]), 4.8, 2, 88, 2.3, POIL * .9, POILC, 7, "skirt", 1.35)
    o += [et(q) for q in fr]
    # Empiecements de laine blanche : plastron et dos, broderies en relief
    for a0, a1, z0, z1, b_ in ((-.86, .86, 147, 121, 9), (PI - .92, PI + .92, 147, 117, 11)):
        q, Gp = morceau(tv, D, lambda t, a0=a0, a1=a1: (a0 + a1) / 2 - (a1 - a0) / 2 * (.80 + .20 * np.sin(t * PI)), lambda t, a0=a0, a1=a1: (a0 + a1) / 2 + (a1 - a0) / 2 * (.80 + .20 * np.sin(t * PI)), z0, lambda u, z1=z1, b_=b_: z1 - b_ * (1 - np.abs(u * 2 - 1)) ** 1.2, "laineb", "laineR", 3.0, .6, .6, "auto", 13, 19, fil=(.9, .45))
        o.append(q)
        if a0 > 1:
            Gd = Gp
        else:
            Gv = Gp
    Gr = np.roll(G, m // 2, 1)                                                         # la spirale du narval, brodee en grand sur le pan du dos
    for tr_, r__, m__ in ((0, .85, "laineR"), (PI, .60, "osc")):
        sp = [(.5 + .105 * t ** .85 * math.sin(t * TAU * 1.75 + tr_), .615 - .175 * t ** .85 * math.cos(t * TAU * 1.75 + tr_)) for t in np.linspace(.06, 1, 24)]
        o.append(et(trace(Gr, sp, m__, r__, 1.0, 70, 6)))
    p = np.ravel(bil(Gr, np.array([[.5]]), np.array([[.615]])))
    o += [et(x_) for x_ in cabochon(tuple(p + (0, 1.4, 0)), 2.2, 2.2, "cyan_a", "osc", (0, 1, .15), 1.2, 16, .6)]
    for s in (1, -1):
        o.append(tag(trace(Gd, [(.5 + s * .40, .10), (.5 + s * .44, .30), (.5 + s * .36, .52), (.5 + s * .22, .74), (.5 + s * .06, .90)], "laineR", .42, .8, 22), "chest"))
        for i in range(6):
            t = .10 + .15 * i
            a_ = .5 + s * np.interp(t, [.10, .30, .52, .74, .90], [.40, .44, .36, .22, .06])
            p = np.ravel(bil(Gd, np.array([[a_]]), np.array([[t]])))
            e = unit((p - (0, -1.2, p[2])) * (1, 1, 0))
            o.append(tag(net(H.blob(tuple(p + e * 1.5), (.85, .85, .85), "osc" if i % 2 else "glace3", sub=1), 18), "chest"))
    for i, z_ in enumerate((142, 135, 128)):                                           # brandebourgs : boutons d'os, ganses rouges
        p = pt(0, z_, 4.4)
        o.append(tag(poutre([p + (-2.4, 0, .3), p + (0, -.7, 0), p + (2.4, 0, -.3)], [.45, .85, .45], [.45, .8, .45], "osc", (0, -1, 0), 3, 9, 7, 24), "chest"))
        for s in (1, -1):
            o.append(tag(net(tube(spline([p + (s * 1.2, -.1, 0), pt(s * .20, z_ + .5, 4.0), pt(s * .34, z_ + 1.8, 3.9), pt(s * .42, z_ - .2, 3.9), pt(s * .32, z_ - 1.6, 3.9), pt(s * .18, z_ - .4, 4.0)], 18), .42, 5, M["laineR"]), 24), "chest"))
    # Coutures de la peau : flancs, reins, longue pointe du dos
    for s in (1, -1):
        o.append(et(trace(G, [(.5 + s * .245, .02), (.5 + s * .25, .40), (.5 + s * .245, .92)], "laineR", .40, .9, 34)))
        o.append(et(trace(G, [((.0 + s * .150) % 1, .34), ((.0 + s * .160) % 1, .55), ((.0 + s * .140) % 1, .76)], "laineR", .40, .9, 26)))
        for i, t in enumerate((.42, .54, .66)):
            j_ = int(round(((s * (.128 + .008 * i)) % 1) * (m - 1)))
            p = G[int(t * (n - 1)), j_]
            e = unit((p - (0, -1.2, p[2])) * (1, 1, 0))
            for q in cabochon(tuple(p + e * .8), 1.25, 1.25, "osc", None, tuple(e), .8, 12):
                o.append(et(net(q, 22)))
            o.append(et(net(H.blob(tuple(p + e * 1.6), (.5, .5, .5), "grave", sub=1), 0)))
            q = p + e * 1.2
            o.append(et(net(tube(spline([q, q + (0, .4, -2.5), q + (0, .6, -5.2)], 6), .22, 4, M["cuirb"]), 0)))
            o.append(et(glacon(q + (0, .6, -5.0), q + (0, .7, -9.4), .95, .5, "glace3" if i % 2 == 0 else "osc", (0, 1, 0), .4)))
    # La capuche rabattue : un sac de peau, le bord de grande fourrure remonte sous la machoire
    a = np.linspace(-2.72, 2.72, 40)                                                   # angle depuis le dos
    ring = lambda q: np.stack([np.sin(q) * np.interp(np.abs(q), [0, 1.2, 2.72], [11.8, 13.6, 7.2]), 1.0 + np.cos(q) * np.interp(np.abs(q), [0, 1.2, 2.72], [12.0, 11.0, 11.4]), np.interp(np.abs(q), [0, 1.0, 1.9, 2.72], [155.5, 155.0, 152.0, 146.0])], -1)
    q_ = ring(a)
    vv = np.linspace(0, 1, 14)[:, None]
    c = A3(0, 15.0, 127.0)
    bas = np.stack([np.sin(a) * np.interp(np.abs(a), [0, 1.2, 2.72], [3.0, 10.0, 9.0]), np.interp(np.abs(a), [0, .8, 1.6, 2.72], [19.5, 18.0, 10.0, -9.5]), np.interp(np.abs(a), [0, .8, 1.6, 2.2, 2.72], [122, 128, 139, 144, 145.0])], -1)
    Gc = q_[None] * (1 - vv[..., None]) + bas[None] * vv[..., None]
    gon = np.sin(np.clip(vv, 0, 1) * PI) ** .8 * np.interp(np.abs(a), [0, 1.0, 1.9, 2.72], [8.5, 7.0, 2.6, .6])[None]
    d = unit(np.stack([np.sin(a), np.cos(a), 0 * a + .25], -1))[None]
    Gc = Gc + d * (gon + .8 * pli(vv * 7 + 1.4 * np.cos(a * 2)[None]) * np.sin(vv * PI))[..., None]
    o.append(tag(coque(Gc, "phoque", "laineR", (0, 2, 140), .8, .7, .24, .16, -.3, 38, 13, False, (0, 1, 1, 1), True, doublure="doubl", fil=(.9, .4), angle=28), "chest"))
    for u in (.5, .33, .67):
        o.append(tag(trace(Gc, [(u, .04), (u, .35), (.5 + (u - .5) * .8, .70), (.5 + (u - .5) * .4, .97)], "laineR", .42, .75, 22, ax=0), "chest"))
    o += fourrure(ring(np.linspace(-2.74, 2.74, 30)), lambda p: p - A3(0, 1.0, p[2]), lambda f: 7.2 - 2.2 * abs(f * 2 - 1), 5, 28, 2.5, POIL, POILC, 3, "chest", 2.5)
    p = bas[20]
    for i, l in enumerate((9, 12.5, 8)):                                              # pendeloques au bout de la capuche
        q = p + ((i - 1) * 2.0, 1.6, 0)
        o.append(tag(net(tube(spline([q, q + (0, 1.2, -l * .5), q + (0, .6, -l)], 7), .30, 4, M["cuirb"]), 0), "chest"))
        o += tags([net(H.blob(tuple(q + (0, 1.1, -l * .55)), (.9, .9, 1.0), "grave", sub=1), 20), glacon(q + (0, .6, -l + .6), q + (0, .5, -l - 6.5), 1.5, .5, "glace2" if i == 1 else "osc", (1, 0, 0), .35)], "chest")
    # Cou : tour de laine, collier de perles rouges et dent d'ours
    o.append(col_montant(147.5, 154.6, 9.6, 7.9, "laineb", "laineR", .6, .0, 1.02, .7, .6, "neck"))
    for i in range(15):
        a_ = (i / 14 * 2 - 1) * 1.05
        p = pt(a_, 148.5 - 5.5 * math.cos(a_ * 1.35) ** 2, 4.0)
        o.append(tag(net(H.blob(tuple(p), (.95, .95, .95), ("grave", "osc", "grave", "glace3")[i % 4], sub=1), 18), "chest"))
    # Manches de phoque, bandes brodees, manchettes de fourrure
    for c_, sd in (("l", 5), ("r", 8)):
        manche_(k, "phoque", c_, ((-.06, .10, .55, 1.0), (1.7, 1.9, 1.7, 1.6)), seed=sd, creux=.9)
        avant_(k, "phoque", c_, ((.20, .45, .80, 1.10), (2.6, 2.4, 1.9, 1.6)), (.20, 1.10), sd + 3, None, (0, 0), ((.92, .10, 55, .8),), 4, .7)
        k.membre(gaine(k.vb, k.A, k.b, k.a, (.38, .66), ([.38, .66], [4.0, 4.0]), "laineb", "laineR", 0, 0, (), 7, 36, .5, .5, (1, 1), dos=True, nv=6, far=20), "upperarm_l", c_)
        k.membre(gaine(k.vb, k.A, k.c, k.b, (.28, .50), ([.28, .50], [4.5, 4.4]), "laineb", "laineR", 0, 0, (), 6, 34, .5, .5, (1, 1), dos=True, nv=5, far=20), "lowerarm_l", c_)
        d_, f_, l_ = repere(k.c, k.b)
        c0, b = k.c + (k.b - k.c) * .20, np.linspace(0, TAU, 21)
        P = c0 + (f_ * np.cos(b)[:, None] + l_ * np.sin(b)[:, None]) * 5.6
        for q in fourrure(P, lambda p: p - c0, 3.6, 2, 19, 1.8, POIL, POILC, sd, "lowerarm_l", 1.35):
            k.membre(q, "lowerarm_l", c_)
        # Les mains : peau bleuie, plaques de givre, cristaux sur les jointures
        s = 1 if c_ == "l" else -1
        o.append(main_(k, s, "givre", None, .06, .55))
        g = np.random.default_rng(sd)
        ho = unit(A3(.78, -.10, .55) - d_ * (A3(.78, -.10, .55) @ d_))
        co = np.cross(d_, ho)
        for i in range(12):
            t = g.uniform(-.40, .10)
            p = c0 + (k.c - k.b) * (.20 - t * 1.0) + ho * g.uniform(1.3, 2.0) + co * g.uniform(-2.8, 2.8)
            e = unit(ho + co * g.uniform(-.6, .6) - d_ * g.uniform(-.1, .8))
            l = g.uniform(2.2, 5.2)
            k.membre(cristal_([p - e * 1.2, p + e * l * .5, p + e * l], g.uniform(.6, 1.05), FROID, i, None, 5), "hand_l", c_)
        for i in range(9):                                                           # le givre remonte sur la manche
            b_ = g.uniform(-1.6, 1.6) + PI * .1
            t = g.uniform(.24, .62)
            p = c0 + (k.b - k.c) * (t - .20) + (f_ * math.cos(b_) + l_ * math.sin(b_)) * 6.2
            e = unit(p - (c0 + (k.b - k.c) * (t - .20)) + d_ * 2.0)
            k.membre(cristal_([p - e * 1.6, p + e * 1.2, p + e * g.uniform(2.6, 4.6)], .85, FROID, 20 + i, None, 5), "lowerarm_l", c_)
    # Ceinture tissee, couteau en demi-lune, ligne lovee, lampe a graisse
    Zc = 101.0 + 3.1 * np.linspace(1, -1, 5)[:, None] + .5 * np.sin(TH + .4)            # la ceinture passe par-dessus la peau, meme dans le dos
    Rg = np.linalg.norm(G[..., :2] - (0, -1.2), axis=2)
    Rb = np.stack([np.interp(-Zc[:, j_], -Z[:, j_], Rg[:, j_]) for j_ in range(m)], 1).max(0)
    Rb = np.maximum(Rb, np.maximum(np.roll(Rb, 1), np.roll(Rb, -1))) + 1.5
    o.append(et(repere_etoffe(coque(np.stack(np.broadcast_arrays(np.sin(TH) * Rb, -1.2 - np.cos(TH) * Rb, Zc), 2), "laineR", "osc", (0, -1.2, 101), .8, .4, .16, .12, -.4, 80, 4, True, (1, 1, 0, 0), angle=30))))
    q = A3(0, -1.2 - float(Rb[m // 2]) - 1.4, 101)
    o += tags([net(lathe([(1.2, -.4), (3.2, -.4), (3.6, .2), (3.0, .9), (1.4, .9), (1.2, -.4)], 9, M["osc"], "anneau", cap=False), 20)], "pelvis")
    P = getV(o[-1])
    setV(o[-1], P[:, [0, 2, 1]] * (1, -1, 1) + q)
    bpy_normales(o[-1])
    p, n_ = pt(-1.18, 92, 7.6), A3(math.sin(-1.18), -math.cos(-1.18), 0)
    e = np.cross((0, 0, 1), n_)
    b = np.linspace(-1.25, 1.25, 17)
    C = np.array([p + e * math.sin(x_) * 6.2 + A3(0, 0, -math.cos(x_) * 6.4) for x_ in b])
    I2 = np.array([p + e * math.sin(x_) * 4.4 + A3(0, 0, -1.4 + .4 * math.cos(x_)) for x_ in b])
    q = coque(np.stack([I2, (I2 + C) / 2 + n_ * .1, C]), "ferf", None, tuple(p - n_ * 20), .45, .3, .2, .1, -.3, 16, 3, False, (0, 0, 0, 0), True, angle=20)
    ws = lambda P: .15 * np.clip((100 - P[:, 2]) / 30, 0, 1)
    o += [tag(x_, "skirt", ws) for x_ in (q, poutre([p + (0, 0, -1.2), p + (0, 0, 3.0)], [1.0], [.7], "ferf", tuple(n_), 4, 8, 3, 20), poutre([p - e * 4.6 + (0, 0, 4.0), p + (0, 0, 4.6), p + e * 4.6 + (0, 0, 4.0)], [1.2, 1.35, 1.2], [1.2], "osc", tuple(n_), 3, 10, 7, 20), net(tube(spline([p + (0, 0, 5.4), p + (0, 0, 8.0) - n_ * 1.4, pt(-1.18, 101, 4.6)], 7), .36, 5, M["cuirb"]), 0), net(tube(C + n_ * .1, [.05] + [.24] * 15 + [.05], 4, M["glace3"]), 0))]
    p, n_ = pt(1.22, 92, 7.4), A3(math.sin(1.22), -math.cos(1.22), 0)
    e = np.cross((0, 0, 1), n_)
    for i in range(4):
        o += [tag(net(x_, 0), "skirt", ws) for x_ in corde(np.stack([p + e * math.cos(b_) * (5.4 - .35 * i) + A3(0, 0, 1) * math.sin(b_) * (6.6 - .4 * i) + n_ * (i * 1.1 - 1.4) for b_ in np.linspace(0, TAU, 21)]), .95, "corde", 10, 32, 2, 5)]
    o.append(tag(poutre([p + (0, 0, 8.0) + n_ * .4, p + (0, 0, 4.6) + n_ * .4], [1.3], [2.8], "laineR", tuple(e), 4, 9, 3, 22), "skirt", ws))
    # Jambes : culotte de peau, hautes bottes de fourrure a mosaiques
    jambe_(k, "peaub", ((-.02, .12, .45, .80, 1.0), (1.2, 1.5, 1.3, 1.2, 1.0)), creux=.8)
    couture_m(k, k.vj, k.L, k.g, k.h, [(PI, .02), (PI - .1, .45), (PI, .95)], 2.0, "cuirb", .40, "thigh_l")
    couture_m(k, k.vj, k.L, k.g, k.h, [(PI / 2, .02), (PI / 2, .45), (PI / 2, .95)], 2.0, "cuirb", .40, "thigh_l")
    k.membre(gaine(k.vj, k.L, k.g, k.h, (.22, .40), ([.22, .40], [3.3, 3.4]), "laineb", "laineR", 0, 0, (), 6, 40, .5, .5, (1, 1), dos=True, nv=5, far=22), "thigh_l")
    piece_(k, k.vj, k.L, k.g, k.h, PI - .60, PI + .70, .52, .78, "phoque", "cuirb", 1.9, "thigh_l", "l", .45, .4, 9, 9, croix="laineR")
    F = chausse(k, "peaub", "cuirb", 13, pointe_=1.04)
    semelle(k, F, "cuirb", 2.2)
    vj = k.vj
    F2 = smin(F, k.L, 1.5).astype(np.float32)
    k.membre(gaine(vj, F2, k.p, k.g, (.12, 1.02), ([.12, .30, .60, .90, 1.02], [1.6, 1.7, 1.6, 2.2, 2.9]), "bottes", "cuirb", 2, .4, ((.20, .08, 60, .6),), 22, 42, .7, .6, (1, 0), dos=True, nv=18, far=22), "calf_l")
    for t0, t1, m_, of in ((.80, .97, "mitan", 3.0), (.46, .60, "mitan", 2.5)):
        k.membre(gaine(vj, F2, k.p, k.g, (t0, t1), ([t0, t1], [of, of + .3]), m_, "laineR", 0, 0, (), 5, 40, .5, .5, (1, 1), dos=True, nv=4, far=22), "calf_l")
    b = np.linspace(0, TAU, 23)
    d_, f_, l_ = repere(k.p, k.g)
    c0 = k.p + (k.g - k.p) * 1.03
    Pk = enroule(vj, F2, k.p, k.g, b[:-1, None], np.full((22, 1), 1.02), 2.8, 22, .5)[:, 0]
    for q in fourrure(np.vstack([Pk, Pk[:1]]), lambda p: p - c0, 4.0, 2, 24, 1.9, POIL, POILC, 9, "calf_l", 1.25):
        k.membre(q, "calf_l")
    for q in (1, -1):                                                                # lanieres croisees jusque derriere
        t_ = np.linspace(0, 1, 34)
        P_ = enroule(vj, F2, k.p, k.g, (q * (t_ * TAU * 1.0))[:, None], (.06 + .38 * t_)[:, None], 3.2, 20, .4)[:, 0]
        k.membre(net(tube(P_, .46, 5, M["cuirb"]), 24), "calf_l")
    couture_m(k, vj, F2, k.p, k.g, [(PI, .14), (PI, .40), (PI, .78)], 2.3, "laineR", .42, "calf_l", n=30)
    k.membre(tailler(plaque(vj, F, .1, 1.1, np.maximum(vj.Y + 11.0 + .30 * vj.Z, 1.2 - vj.Z), "phoque", 1000, .3), 3.0, .8), "foot_l")
    allege(o, ("cuirb", "doubl", "peaub"), .5)
    allege(o, ("corde", "givre"), .6)
    W_ = narval()
    bilan(o)
    bilan(T)
    bilan(W_)
    fonte(o, T, W_)
    o += pour_arme(W_)
    log("corps")
    return o, T


if __name__ == "__main__":
    principal2(globals())
