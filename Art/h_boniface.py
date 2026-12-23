"""Boniface, le Brasseur : moine enorme du Val d'Orsombre, tonsure, barbe rousse en deux tresses, tonneau qui luit sous le bras, maillet de tonnelier (voir CHAMPIONS_60.md, numero 73).

Lancer : pool.ps1 -Max 2 'h_boniface:croquis73' | 'h_boniface:champion73' | 'h_boniface:arme73'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from h_hilda import *
import h_hilda as HH
from h_nerys import couronne, disque
from h_olga import rayons
from h_theodule import boulons, dans, ferme_, plein
from h_tobrek import patine

brancher(sys.modules[__name__])
armes.coque = bd.coque

TEINT_ = (.690, .400, .275)
ROUSSE, ROUSSEC = A3(.300, .085, .022), A3(.760, .310, .080)
VERT, VERTC = A3(.120, .170, .040), A3(.470, .500, .160)


# ------------------------------------------------------------------ Motifs
def motif_houblon():
    """Cones de houblon et feuilles sur une tige qui ondule."""
    x, y = xy()[1], xy()[0]
    pl = lambda d, e=.006: np.clip(.5 - d / e, 0, 1)
    tige = np.abs(x - .5 - .10 * np.sin(y * TAU)) - .012
    A = pl(tige)
    for cx, cy, s in ((.70, .30, 1), (.30, .80, -1)):
        X, Y = (x - cx) * s, ((y - cy + .5) % 1) - .5
        w = .115 * np.sqrt(np.clip(1 - ((Y + .02) / .17) ** 2, 0, 1)) * (1 - .9 * np.clip(-Y, 0, 1))
        c = pl(np.abs(X) - w)
        ec = np.abs(((Y * 13 + 1.6 * np.abs(X) * 13 * .8) % 1) - .5)                # ecailles du cone
        A = np.maximum(A, c * (1 - pl(ec - .11, .05)) * (1 - pl(np.abs(X) - .006) * .8))
    for cx, cy, r in ((.28, .22, .9), (.72, .72, -.9)):                             # feuilles a trois lobes
        X, Y = x - cx, ((y - cy + .5) % 1) - .5
        R, a = np.hypot(X, Y), np.arctan2(X, Y) - r
        f = .135 * (.55 + .45 * np.abs(np.cos(1.5 * a)) ** .7)
        A = np.maximum(A, pl(R - f) * (1 - pl(np.abs(np.sin(1.5 * a + PI / 2)) * R - .006)))
    return A


# ------------------------------------------------------------------ Matieres
def matieres_boniface():
    cu = lambda c: (c, dict(rough=.5, edge=1.7, scale=.07, ao=6, bump=.1, cavity=.9))
    mats3(bure=((.215, .108, .052), dict(soie=1, lo=.6, hi=1.4)), capuce=((.078, .042, .028), dict(soie=1)), scap=((.400, .310, .185), dict(soie=1)), lin_=((.500, .430, .320), dict(soie=1)), laine_=((.210, .085, .055), dict(soie=1)),
          cuirt=cu((.165, .070, .028)), cuirn=cu((.060, .032, .022)), ambre=((1.0, .52, .05), dict(glow=1)), mousse=((1.0, .88, .58), dict(glow=1)), eclat=((1.0, 1.0, 1.0), dict(glow=1)))
    N = dict(genre=None)
    mk("chene", (.255, .128, .052), .58, .0, lo=.42, hi=1.7, edge=1.7, scale=.05, ao=7, bump=.16, cavity=.95, **N)
    mk("chenec", (.440, .260, .115), .58, .0, lo=.5, hi=1.5, edge=1.5, scale=.05, ao=6, bump=.14, cavity=.95, **N)
    mk("cercle", (.130, .128, .140), .40, .90, lo=.45, hi=2.1, edge=2.2, scale=.05, ao=5, bump=.08, cavity=.92, **N)
    patine("cercle", .55, (.58, .82), .08)
    mk("cuivb", (.520, .220, .085), .30, .95, lo=.45, hi=1.7, edge=1.9, scale=.05, ao=5, bump=.05, cavity=.9, **N)
    mk("etain", (.300, .310, .330), .32, .92, lo=.45, hi=1.8, edge=1.9, scale=.05, ao=5, bump=.06, cavity=.9, **N)
    mk("gres", (.170, .200, .250), .35, .05, lo=.5, hi=1.7, edge=1.5, scale=.07, ao=5, bump=.06, cavity=.9, **N)
    mk("corne_", (.330, .240, .140), .35, .0, lo=.4, hi=1.8, edge=1.5, scale=.06, ao=4, bump=.06, cavity=.9, **N)
    HH.image_motif("houblon", motif_houblon())
    brode("scap", "houblon", 15.0, (.560, .300, .050), (1.8, 9.5), .15, .9, .4)
    for n_, c_ in (("chene", (.36, .20, .09)), ("chenec", (.58, .38, .19)), ("cercle", (.24, .24, .27)), ("cuivb", (.66, .32, .14)), ("etain", (.44, .46, .50)), ("gres", (.26, .32, .42)), ("corne_", (.46, .35, .22)), ("ambre", (1, .62, .12)), ("mousse", (1, .92, .70))):
        M[n_].diffuse_color = (*c_, 1)
    M["crin"].diffuse_color = (.30, .12, .05, 1)


# ------------------------------------------------------------------ Objets
def tonneau(L_=46.0, R=17.0, r=13.6, n=15, cannelle=True):
    """Tonneau cercle, axe Z, bouge au milieu. Entre les douves, la biere luit."""
    L = []
    h = L_ / 2
    prof = lambda z: r + (R - r) * (1 - (z / h) ** 2)
    zz = np.linspace(-h, h, 9)
    L.append(net(lathe([(.02, -h + 3), *[(prof(z) - 1.8, z) for z in np.linspace(-h + 3, h - 3, 7)], (.02, h - 3)], 20, M["ambre"]), 0))
    for i in range(n):                                                            # douves
        a = i * TAU / n
        e = A3(math.cos(a), math.sin(a), 0)
        w = [prof(z) * math.tan(PI / n) * (.905 if i % 4 else .83) for z in zz]
        q = poutre([e * (prof(z) - .8) + (0, 0, z + .35 * math.sin(i * 2.4)) for z in zz], w, [1.15], "chene" if i % 4 else "chenec", tuple(e), 5, 8, 9, 22)
        L.append(q)
    for s in (1, -1):                                                              # fonds enfonces, en planches
        zf = s * (h - 2.6)
        for i in range(5):
            x = (i - 2) * r * .40
            l = math.sqrt(max(1, (r - 1.2) ** 2 - (abs(x) + r * .10) ** 2))
            L.append(poutre([(x, -l, zf), (x, l, zf)], [r * .19], [.8], "chenec" if i % 2 else "chene", (0, 0, 1), 6, 8, 2, 20))
        L.append(poutre([(-r * .86, 0, zf + s * 1.2), (r * .86, 0, zf + s * 1.2)], [2.0], [.8], "chene", (0, 0, 1), 5, 8, 2, 20))
    for z, m_ in ((-h + 2.2, "cercle"), (-h * .52, "cuivb"), (h * .52, "cuivb"), (h - 2.2, "cercle")):      # cercles
        k = prof(z)
        L.append(ferme_([(k - 1.0, z - 1.7), (k + 1.0, z - 1.7), (k + 1.2, z), (k + 1.0, z + 1.7), (k - 1.0, z + 1.7)], 30, m_, 24))
        L += [net(H.blob((math.cos(b) * (k + 1.1), math.sin(b) * (k + 1.1), z), (.9, .9, .9), "cercle", sub=1), 18) for b in (.3, .55, 2.4, 2.65, 4.5, 4.75)]
    if cannelle:                                                                   # robinet de laiton sur le fond avant, goutte qui luit
        z = h - 1.6
        L += [net(tube([(0, -r * .52, z), (0, -r * .52, z + 7.0)], [1.7, 1.5], 8, M["gold"]), 22), net(tube([(0, -r * .52, z + 6.0), (0, -r * .52 - 4.2, z + 6.6)], [1.4, 1.1], 8, M["gold"]), 22),
              net(tube([(0, -r * .52, z + 4.8), (0, -r * .52 + 4.0, z + 4.8)], [.9, .8], 7, M["gold"]), 22), poutre([(-3.0, -r * .52 + 4.2, z + 4.8), (3.0, -r * .52 + 4.2, z + 4.8)], [1.1], [.9], "gold", (0, 1, 0), 3, 8, 3, 20),
              net(H.blob((0, -r * .52 - 6.4, z + 6.7), (.95, 1.5, .95), "ambre", sub=2), 0), net(H.blob((0, -r * .52 - 9.8, z + 6.7), (.6, .9, .6), "ambre", sub=1), 0)]
    return L


def chope(r=4.6, h=10.0, mat="etain", bande="cuivb", couvercle=False, pleine=False, pans=14):
    """Chope debout, anse vers +Y."""
    L = [plein([(r * .55, 0), (r * 1.04, .2), (r * 1.10, 1.0), (r, 1.8), (r * .95, h * .5), (r, h - .6), (r * 1.06, h), (r * .90, h), (r * .86, h * .8), (.02, h * .78)], pans, mat, 18)]
    for z in ((h * .28, h * .74) if bande else ()):
        L.append(ferme_([(r * .90, z - .6), (r * 1.08, z - .6), (r * 1.08, z + .6), (r * .90, z + .6)], pans, bande, 20))
    a = np.linspace(-1.35, 1.35, 9)
    L.append(poutre(np.stack([0 * a, r * .92 + np.cos(a) * r * .95, h * .52 + np.sin(a) * h * .34], 1), [.85], [.60], mat if mat != "gres" else "gres", (1, 0, 0), 4, 8, 9, 20))
    if couvercle:
        L += [plein([(r * 1.10, h + .1), (r * 1.10, h + .8), (r * .75, h + 2.0), (r * .20, h + 2.9), (r * .22, h + 3.9), (.02, h + 4.3)], pans, mat, 18), poutre([(0, r * 1.0, h + .6), (0, r * 1.55, h + 2.2)], [.8, 1.1], [.5], bande or mat, (1, 0, 0), 4, 8, 3, 20)]
    if pleine:
        g = np.random.default_rng(int(r * 100))
        L.append(net(disque(r * .9, .6, "ambre", 14, .3), 0))
        setV(L[-1], getV(L[-1]) + (0, 0, h * .90))
        for i in range(11):
            b, q = g.uniform(0, TAU), g.uniform(.0, .85) * r
            e = g.uniform(1.0, 1.9)
            L.append(net(H.blob((math.cos(b) * q, math.sin(b) * q, h + .2 + g.uniform(-.3, .8)), (e, e, e * .8), "mousse", sub=1), 30))
        L.append(net(tube(spline([(r * .75, -r * .70, h + .3), (r * .82, -r * .80, h - 1.0), (r * .76, -r * .74, h * .55), (r * .76, -r * .74, h * .45)], 7), [.9, .8, .7, .6, .6, .8, .2], 6, M["mousse"]), 24))
    return L


def houblon(c, d, L_=5.0, seed=1):
    """Cone de houblon : ecailles vert dore en tuiles."""
    g = np.random.default_rng(seed)
    d = unit(d)
    u = unit(np.cross(d, (.3, .8, .2)))
    w = np.cross(d, u)
    out = []
    for r_ in range(4):
        t = 1 - r_ / 4
        for i in range(5):
            a = i * TAU / 5 + r_ * .63
            e = u * math.cos(a) + w * math.sin(a)
            p = np.asarray(c, float) + d * L_ * t * .62
            k = math.sin((t * .8 + .15) * PI) ** .6
            q = meche4([p - e * .1, p + e * L_ * .24 * k + d * L_ * .10, p + e * L_ * .22 * k + d * L_ * .34], L_ * .34, VERT * g.uniform(.8, 1.3), VERTC * g.uniform(.8, 1.1), 4, (.55, 1, .05), dehors=tuple(e), ep=.4)
            out.append(q)
    return out


def feuille_houblon(c, n, haut, L_, seed=1):
    e = [petale(c, unit(np.asarray(haut, float) * math.cos(a) + np.cross(n, haut) * math.sin(a)), n, L_ * k, L_ * .26, "crin", None, .25, .22, .25, 7, 5) for a, k in ((0, 1), (.95, .8), (-.95, .8))]
    for q in e:
        k = np.random.default_rng(seed).uniform(.8, 1.2)
        set_col(q, "peint", np.tile((*(VERT * 1.3 * k), 0), (len(q.data.vertices), 1)).astype(np.float32))
    return e


# ------------------------------------------------------------------ L'arme
def maillet73():
    """Maillet de tonnelier : tete de chene cerclee, coeur d'ambre entre deux cercles, une face cloutee."""
    armes.matieres()
    L = [poutre([(0, .5, -64), (0, -.6, -26), (0, .4, 20), (0, 0, 66)], [2.1, 1.9, 1.95, 2.3], [2.3, 2.05, 2.1, 2.6], "chenec", (1, 0, 0), 2.6, 9, 20, 20)]
    poignee(L, -26, 18, 2.2, "cuirt" if "cuirt" in M else "cuir", "cuivb", 2.0, 1.1)
    bagues(L, [(-29, 1.6, 3.2), (21, 1.6, 3.2), (-55, 1.4, 3.1)], "cuivb", seg=9)
    L.append(tailler(net(H.blob((0, .4, -66.5), (3.6, 3.6, 3.4), "cercle", sub=2), 20), 2.4, .7))
    zc, h, R = 82.0, 25.0, 15.0
    q = []
    prof = lambda x: R - 1.6 * (abs(x) / h) ** 2
    for s in (1, -1):                                                              # deux masses de chene a pans
        P = [(4.0, s * 3.2), (R + .4, s * 3.2), (R + .9, s * 5.0), (R + .2, s * 12.0), (R - .8, s * 20.0), (R - 1.2, s * (h - 1.6)), (R - 2.8, s * h), (.02, s * (h + (.9 if s < 0 else .2)))]
        o = lathe(P if s > 0 else P, 12, M["chene"], "masse")
        bpy_normales(o)
        q.append(tailler(net(o, 16), 5.0, .55, 14, 3 + s))
        for z, r_, m_ in ((s * 6.4, R + .7, "cercle"), (s * 20.4, R - .6, "cuivb")):
            q.append(ferme_([(r_ - 1.2, z - 1.9), (r_ + 1.0, z - 1.9), (r_ + 1.3, z), (r_ + 1.0, z + 1.9), (r_ - 1.2, z + 1.9)], 24, m_, 24))
            q += [net(H.blob((math.cos(b) * (r_ + 1.2), math.sin(b) * (r_ + 1.2), z), (1.0, 1.0, 1.0), "etain", sub=1), 18) for b in np.arange(8) * TAU / 8 + .2]
    o = lathe([(4.0, -3.4), (R - 1.4, -3.4), (R - .9, 0), (R - 1.4, 3.4), (4.0, 3.4)], 24, M["ambre"], "coeur")
    bpy_normales(o)
    q.append(net(o, 0))
    for i in range(8):                                                            # cage de fer sur le coeur d'ambre
        b = i * TAU / 8 + .2
        e = A3(math.cos(b), math.sin(b), 0)
        q.append(poutre([e * (R + .9) + (0, 0, -5.6), e * (R + .3), e * (R + .9) + (0, 0, 5.6)], [1.3, .85, 1.3], [.8], "cercle", tuple(e), 4, 8, 5, 20))
    for i, (rr, n) in enumerate(((0, 1), (6.2, 6), (11.0, 10))):                      # face cloutee
        for x in range(n):
            b = x * TAU / n + .3 * i
            c_ = plein([(1.9, h - .4), (1.9, h + .5), (1.2, h + 1.2), (.02, h + 1.3)], 7, "etain", 16)      # gros clous a tete plate
            setV(c_, getV(c_) + (math.cos(b) * rr, math.sin(b) * rr, 0))
            q.append(c_)
    q.append(tailler(plein([(R - 2.2, -h + 1.2), (.02, -h + 1.2), (.02, -h - 1.4), (R * .62, -h - 1.2), (R - 3.2, -h - .4), (R - 1.6, -h + .4)][::-1], 14, "chenec", 16), 4.0, .9, 14, 8))      # l'autre face : bois ecrase
    L += dans(q, (0, 0, zc), (0, 1, 0), (0, 0, 1))
    # Douille de fer, coiffe et anneau
    L.append(tailler(poutre([(0, 0, 58), (0, 0, 62), (0, 0, 67.5)], [3.2, 4.8, 4.2], [3.6, 5.6, 5.0], "cercle", (1, 0, 0), 5, 14, 5, 20), 3.4, .6))
    L.append(tailler(poutre([(0, 0, 97), (0, 0, 99.5), (0, 0, 102)], [4.6, 5.0, 3.0], [5.4, 5.8, 3.4], "cercle", (1, 0, 0), 5, 14, 5, 20), 3.4, .6))
    L.append(net(H.blob((0, 0, 103), (2.3, 2.3, 1.8), "cuivb", sub=2), 20))
    for s in (1, -1):                                                              # lien de cuir, cone de houblon, bouchon
        p = A3(s * 1.0, 3.0, 57)
        L.append(net(tube(spline([p, p + (s * 1.6, 1.6, -5), p + (s * 2.2, 1.8, -12 - 3 * s)], 8), .45, 5, M["cuirt"]), 24))
    L += houblon(A3(3.2, 4.8, 42.5), (0, 0, -1), 6.0, 4)
    L.append(net(tube([(-3.2, 4.8, 48.5), (-3.2, 4.8, 44.5)], [1.4, 1.2], 8, M["chenec"]), 20))
    return L


# ------------------------------------------------------------------ Tete
def tete_boniface(k):
    v, T = tete4(k, TEINT_, dict(menton=(0, -.30, -.10), menton2=(.90, -.55, -.40), angle=(1.55, -.15, -.45), arcade=(.10, -.20, -.02), racine=(.10, 0, 0), nez=(0, -1.35, -.30), base_nez=(0, -.70, 0), aile=(.78, -.46, .02), pommette=(.70, -.45, .02), joue=(1.45, -.70, -.15), bouche=(.05, 0, .10), levre=(0, -.10, .10), coin_ext=(.05, 0, -.18)), 13000, 1.10,
                 iris=(.36, .22, .06), sourcil=ROUSSE * .9, levres=(.480, .190, .140), poil=ROUSSE, barbe=.95, fronce=.02, epais=1.6, regard=(.06, -.02),
                 marques=[([(0, -2.2), (0, -3.5)], [.9, 1.45], (.800, .230, .150), .55, False), ([(3.9, -2.4), (5.2, -2.8)], [1.1, .7], (.800, .250, .170), .42, True),
                          ([(4.9, .30), (5.8, .85)], [.06, .02], (.38, .17, .12), .7, True), ([(4.9, -.05), (5.9, .10)], [.06, .02], (.38, .17, .12), .7, True), ([(3.6, 5.2), (4.6, 4.0)], [.03, .15, .03], (.85, .58, .46), .9, False)])
    # Couronne de cheveux : sous la tonsure seulement
    X, Y, Z = v.X - E0[0], v.Y - E0[1], v.Z - E0[2]
    th = np.degrees(np.arctan2(np.abs(X), -(Y + .5)))
    zl = np.interp(th, [0, 58, 70, 84, 96, 112, 142, 180], [30, 30, 1.6, -.6, -1.6, -2.4, -5.6, -7.4])
    s_ = np.abs(np.sin(np.arctan2(X, Z + 6) * 6)) ** .5
    D = smax(smax(v.nu - (.6 + .4 * s_), np.broadcast_to((zl - Z) * .8, v.n).astype(np.float32), .35), np.broadcast_to((Z - 4.9 - .35 * np.sin(X * 2.1)) * .9, v.n).astype(np.float32), .4).astype(np.float32)
    o = v.mesh(D, M["crin"], 3000)
    set_col(o, "peint", np.tile((*(ROUSSE * .75), 0), (len(o.data.vertices), 1)).astype(np.float32))
    T.append(tag(net(o, 24), "head"))
    r = np.random.default_rng(73)
    cap = v.nu - 1.3
    for lay, (el, l0) in enumerate(((-.42, 4.5), (-.10, 5.0), (.22, 4.6))):            # meches de la couronne, du bas vers le haut
        for i in range(21):
            a = 1.12 + (TAU - 2.24) * (i + .5 * (lay % 2)) / 20.5
            if a > TAU - 1.10:
                continue
            f = lambda e_: (math.sin(a), -math.cos(a), e_)
            P = sur_crane(v, cap, [f(el + .30), f(el + .04), f(el - .28)], -.1, .7 + .25 * lay, n=5)
            c = ROUSSE * r.uniform(.8, 1.4)
            T.append(tag(meche4(P, 1.75 * r.uniform(.8, 1.2), c, c + (ROUSSEC - c) * r.uniform(.4, .8), 6, (.45, 1, 1, .7, .05), ep=.36, vrille=r.uniform(-.3, .3)), "head"))
    for s in (1, -1):                                                              # sourcils broussailleux
        for i in range(4):
            x = 1.7 + 1.1 * i
            p = rayons(v, v.D, E0 + (s * x, 2, 1.75 + .25 * math.sin(i * 1.0)), (0, -1, 0), 0, 14)
            p = E0 + (s * x, 2 - p, 1.75 + .25 * math.sin(i * 1.0))
            T.append(tag(meche4([p + (-s * .5, .2, -.15), p + (s * .5, -.55, .35), p + (s * 1.7, -.2, .55 - .32 * i)], .62, ROUSSE * 1.2, ROUSSEC, 5, (.7, 1, .6, .04), dehors=(0, -1, .2), ep=.5), "head"))
    # Barbe : trois rangs qui descendent vers deux noeuds, moustache en crocs
    R1 = [E0 + (s * 3.3, -8.4, -12.6) for s in (1, -1)]
    for i in range(9):                                                            # masse sous le menton
        s = 1 if i % 2 else -1
        x = (i - 4) * .85
        c = ROUSSE * r.uniform(.8, 1.2)
        T.append(tag(meche4([E0 + (x, -6.6, -8.4), E0 + (x * 1.1, -8.6, -9.8), E0 + (x * .9 + s * .5, -9.4, -12.0), E0 + (s * 2.6 + x * .2, -8.8, -14.6)], 2.1, c, c + (ROUSSEC - c) * .6, 6, (.6, 1, .9, .3), dehors=(0, -1, 0), ep=.8), "head"))
    for lay in range(4):
        for i in range(19):
            a = -1.42 + 2.84 * (i + .5 * (lay % 2)) / 18.5
            e_ = (-.92, -.62, -.34, -.10)[lay] - .25 * math.cos(a) * (lay < 3) + .16 * abs(a) * (lay == 3)
            if lay == 3 and abs(a) < .62:
                continue
            c0 = E0 + (0, .5, -4.6)
            n_ = unit(A3(math.sin(a), -math.cos(a), e_))
            p = c0 + n_ * rayons(v, v.D, c0, n_, 0, 16)
            q = R1[0 if n_[0] >= 0 else 1]
            c = ROUSSE * r.uniform(.8, 1.5)
            m = p + (q - p) * .55 + n_ * (1.6 + .35 * lay)
            P = [p - n_ * .5, p + (q - p) * .22 + n_ * (1.3 + .3 * lay), m, p + (q - p) * r.uniform(.85, 1.0) + n_ * .8]
            T.append(tag(meche4(P, 1.75 * r.uniform(.85, 1.2), c, c + (ROUSSEC - c) * r.uniform(.5, 1.0), 7, (.45, 1, 1, .8, .25), dehors=tuple(n_), ep=.55, vrille=r.uniform(-.25, .25)), "head"))
    for s in (1, -1):
        for i, (x, z, l) in enumerate(((.5, -5.3, 7.4), (.9, -5.8, 6.4), (1.3, -5.0, 8.4))):
            y = -rayons(v, v.D, E0 + (s * x, 0, z), (0, -1, 0), 0, 14)
            p = E0 + (s * x, y, z)
            T.append(tag(meche4([p + (0, .3, .2), p + (s * l * .30, -1.1, -.5), p + (s * l * .68, .0, -1.6 + .3 * i), p + (s * l, 1.0, -1.7 + .5 * i)], 1.6, ROUSSE * (1.1 + .15 * i), ROUSSEC * 1.05, 8, (.55, 1, .9, .5, .03), dehors=(s * .2, -1, 0), ep=.7), "head"))
    # Deux grosses tresses, viroles d'etain et de cuivre
    tv, Dt = k.vt, k.T
    for i, s in enumerate((1, -1)):
        A = R1[i]
        z1 = 128 if s > 0 else 131
        w = tv.onto(Dt, [(s * 6.5, 0, 143), (s * 8.5, 0, (143 + z1) / 2), (s * 8.0, 0, z1)], (0, -1, 0), 5.4 if s > 0 else 7.4)
        P = [A + (0, 1.0, 3.0), A + (s * .6, -.4, -.8), w[0], w[1], w[2]]
        T += tresse(P, [2.6, 2.8, 2.7, 2.4, 1.9], ROUSSE * 1.15, ROUSSEC, 19, seed=5 + i)
        e, d = A3(*w[2]), unit(w[2] - w[1])
        T.append(tag(net(tube([e - d * 1.6, e - d * .9, e + d * .9, e + d * 1.6], [2.4, 2.8, 2.8, 2.3], 9, M["cuivb" if s > 0 else "etain"]), 22), "hair"))
        m = tv.onto(Dt, [(s * 7.6, 0, (143 + 137) / 2)], (0, -1, 0), 5.4)[0]
        for x in range(8):
            a = x * TAU / 8
            f = A3(math.cos(a), .5 * math.sin(a), 0)
            T.append(tag(meche4([e + d * .9 + f * .8, e + d * 3.4 + f * 1.7, e + d * 6.2 + f * 1.5, e + d * (8.2 + 1.6 * r.random()) + f * .4], 1.15, ROUSSE * 1.4, ROUSSEC * 1.1, 6, (.6, 1, .9, .5, .02), dehors=f), "hair"))
    for q in T:                                                                    # bajoues : la tete s'elargit vers le bas
        P = getV(q)
        z = P[:, 2] - E0[2]
        P[:, 0] *= 1 + .15 * np.exp(-((z + 6.0) / 4.8) ** 2)
        P[:, 1] = np.where(P[:, 1] < -4, P[:, 1] - .5 * np.exp(-((z + 6.5) / 4.0) ** 2), P[:, 1])
        setV(q, P)
    return v, T


# ------------------------------------------------------------------ Champion
def champion73():
    reset()
    rig("Manny")
    matieres_boniface()
    bd.PLANS.clear()
    bd.PLANS.update(bure=8.0, capuce=7.0, scap=8.0, cuirt=5.0, cuirn=5.0, lin_=5.0, laine_=5.0, chene=5.0)
    o = []
    k = Chair(o, "homme", {"pelvis": 1.36, "spine": 1.42, "chest": 1.24, "neck": 1.42, "clav": 1.24, "upper": 1.46, "fore": 1.42, "mi": 1.36, "hand": 1.24, "thigh": 1.36, "shin": 1.40, "foot": 1.20, "toes": 1.15}, poing=True)
    tv = Vol((-44, -44, 70), (44, 34, 166), .6)
    D = niveau(k.P, k.F, tv.lo, tv.n, tv.h, 12)
    d = unit(k.b - k.a)
    D = smax(D, -tv.full(mir(limb([k.a + d * 9.0, k.b, k.c, k.c + unit(k.c - k.b) * 24], [11.5, 11.5, 11.5, 15.0], 3))), 1.0).astype(np.float32)
    D = smin(D, tv.full(ell((0, -9.0, 108), (26.5, 23.5, 21.5))), 7).astype(np.float32)      # la bedaine
    D = smin(D, tv.full(ell((0, 1.0, 101), (26.5, 18.0, 15))), 6).astype(np.float32)
    D = smin(D, tv.full(ell((0, -4.0, 133), (22.0, 15.0, 12))), 6).astype(np.float32)
    k.vt, k.T = tv, D
    v, T = tete_boniface(k)
    P = getV(T[1])                                                                 # le cou reste sous la capuche
    P[:, :2] *= (1 - .30 * sstep(156, 149, P[:, 2]))[:, None]
    setV(T[1], P)
    log("tete")
    # Bure : haut ajuste jusqu'a la ceinture, bas large, releve et coince a droite
    a = np.linspace(-PI, PI, 72, endpoint=False)[None]
    zc = lambda b: 97.0 - 3.0 * np.cos(b)                                           # ceinture sous la bedaine, plus basse devant
    zt = 151.0
    v_ = np.linspace(0, 1, 22)[:, None]
    Z = zt + (zc(a) - zt) * v_
    G = enroule(tv, D, (0, -2, 70), (0, -2, 160), a, (Z - 70) / 90, 1.3, 46, 1.4, True)
    e = unit((G - A3(0, -2, 0)) * (1, 1, 0))
    G = G + e * (.8 * pli(a * 9 + 1.2 * np.sin(a * 2)) * sstep(.35, 1, v_))[..., None]
    o.append(tag(coque(G, "bure", None, (0, -2, 120), .8, .5, .2, .14, -.2, 72, 20, True, (0, 0, 0, 0), angle=30), "auto"))
    G0 = G[-1]
    ch = dechire(24, 73, (.0, 2.6), 1)
    aa = a[0]
    zh = 47.0 + 24.0 * np.exp(-((aa + .85) / .50) ** 2) + ch((aa % TAU) / TAU) + 2.0 * np.sin(aa * 3)
    w = np.linspace(0, 1, 20)[:, None]
    e0 = unit((G0 - A3(0, -2, 0)) * (1, 1, 0))
    serre = np.exp(-((aa + .85) / .55) ** 2)
    pl_ = pli(aa * 10 + .9 * np.sin(aa * 2 + 1) + 1.0 * w * np.sin(aa * 3))
    r_ = 1.5 * sstep(0, .12, w) + 4.5 * w - 3.0 * w ** 2 * (np.cos(aa) > 0) * np.cos(aa) + pl_ * (.4 + 2.0 * w ** .7) + serre * 2.5 * np.sin(np.clip(w, 0, 1) * PI) ** .7
    Gb = G0[None] + e0[None] * r_[..., None]
    Gb[..., 2] = G0[None, :, 2] + (zh - G0[:, 2])[None] * w
    ond = lambda P: .32 * np.clip((96 - P[:, 2]) / 50, 0, 1) ** 1.4
    o.append(tag(coque(Gb, "bure", "capuce", (0, -2, 75), .9, 1.1, .3, .16, -.3, 84, 18, True, (0, 1, 0, 0), True, doublure="capuce", fil=(.9, .35), angle=30), "skirt", ond))
    b0 = -.85                                                                       # pan de bure rabattu par-dessus la ceinture
    pt = lambda b_, off, dz=0.0: enroule(tv, D, (0, -2, 70), (0, -2, 160), np.array([[b_]]), np.array([[(zc(b_) + dz - 70) / 90]]), off, 46, 0)[0, 0]
    p0, n0 = pt(b0, 4.6), A3(math.sin(b0), -math.cos(b0), 0)
    t0 = A3(math.cos(b0), math.sin(b0), 0)
    f = lambda u, q: np.moveaxis(p0 + t0 * ((u * 2 - 1) * (4.0 + 4.5 * q))[..., None] + n0 * (1.0 + 4.2 * np.sin(np.clip(q * 1.4, 0, 1) * PI * .55) + 1.1 * pli(u * 9))[..., None] + A3(0, 0, 1) * (5.5 * np.sin(np.clip(q * 2.4, 0, 1) * PI * .5) - 17 * np.clip(q - .18, 0, 1) ** 1.1 * (1 - .25 * np.abs(u * 2 - 1)))[..., None], -1, 0)
    o.append(pan(f, "bure", "capuce", 16, 22, .8, .9, tuple(p0 - n0 * 20), "pelvis", 0, (0, 1, 1, 1), "capuce", None, 20, 12))
    # Scapulaire de laine ecrue brode de houblon : par-dessus la bedaine, coince dans la ceinture
    u = np.linspace(-1, 1, 19)[None]
    Zs = 149 + (zc(0) - 149) * np.linspace(0, 1, 18)[:, None]
    larg = np.interp(Zs, [94, 110, 130, 149], [12.5, 13.0, 12.5, 9.5])
    P = np.stack([np.broadcast_to(u * larg, (18, 19)), 0 * u * larg, np.broadcast_to(Zs, (18, 19))], 2)
    rr = rayons(tv, D, P + (0, 0, 0), np.broadcast_to(A3(0, -1, 0), P.shape), 0, 44)
    P[..., 1] = -flou(flou(rr, 1.0, 0), 1.0, 1) - 3.0 - .5 * pli(u * 4 + 1)
    o.append(tag(coque(P, "scap", "cuirt", (0, 20, 120), .8, 1.1, .35, .16, -.4, 18, 16, False, (0, 0, 1, 1), fil=(.8, .4), angle=28), "auto"))

    def sur(R_, xq, dos):                                                          # rang de la bure -> points poses dessus, a l'abscisse voulue
        k_ = (np.cos(aa) < -.05) if dos else (np.cos(aa) > .05)
        i = np.argsort(R_[k_, 0])
        return np.stack([xq, flou(np.interp(xq, R_[k_, 0][i], R_[k_, 1][i])[None], 2.0, 1)[0], np.interp(xq, R_[k_, 0][i], R_[k_, 2][i])], 1)
    lx = np.linspace(-1, 1, 19)
    ch2 = 1.5 * np.cos(lx * 9)
    B1 = np.stack([sur(R_, lx * (12.5 + 3.0 * t), False) + (0, -(1.6 + 1.4 * math.sin(min(1, t * 4) * PI / 2)), 0) for t, R_ in zip(np.linspace(0, 1, 19), Gb[:19])])
    B1[..., 2] = zc(0) + (52 + ch2 - zc(0))[None] * np.linspace(0, 1, 19)[:, None]
    o.append(tag(coque(B1, "scap", "cuirt", (0, 30, 70), .8, 1.2, .35, .16, -.4, 18, 18, False, (0, 1, 1, 1), True, fil=(.9, .4), angle=28), "skirt", ond))
    B2 = np.stack([sur(R_, lx * 11.0, True) + (0, 1.7, 0) for R_ in G[1:]] + [sur(R_, lx * (11.0 + 3.0 * t), True) + (0, 1.7 + 1.0 * t, 0) for t, R_ in zip(np.linspace(0, 1, 19), Gb[:19])][1:])
    z_ = np.concatenate([np.linspace(0, .5, 21), np.linspace(.5, 1, 19)[1:]])[:, None]
    B2[..., 2] = np.where(z_ < .5, B2[..., 2], zc(PI) + (50 + ch2 - zc(PI))[None] * (z_ - .5) * 2)
    for q_, t_, wv in ((B2[:22], "auto", 0), (B2[20:], "skirt", ond)):
        o.append(tag(coque(q_, "scap", "cuirt", (0, -30, 100), .8, 1.2, .35, .16, -.4, 18, 16, False, (0, 1 if t_ == "skirt" else 0, 1, 1), True, fil=(.9, .4), angle=28), t_, wv))
    # Camail et capuche rabattue
    vs = Vol((-46, -36, 118), (46, 34, 164), .7)
    S = niveau(k.P, k.F, vs.lo, vs.n, vs.h, 12)
    S = smin(S, vs.full(ell((0, -4.0, 133), (23.0, 16.5, 13))), 6).astype(np.float32)
    C_ = A3(0, 0, 137)
    E1 = np.radians(np.interp(np.abs(aa), [0, .5, 1.1, 1.6, 2.3, PI], [-12, 0, 8, 10, 0, -8]))
    E = np.radians(np.interp(np.abs(aa), [0, .8, 1.6, PI], [47, 52, 58, 56])) * (1 - w) + E1 * w
    N_ = np.stack([np.sin(aa) * np.cos(E), -np.cos(aa) * np.cos(E), np.sin(E)], 2)
    r_ = flou(flou(rayons(vs, S, C_, N_, 0, 50), 1.4, 0), 1.6, 1, True)
    Gc = C_ + N_ * (r_ + 3.4 + (.3 + 1.2 * w) * pli(aa * 9 + .8 * np.sin(aa * 2)) + 1.4 * w ** 2)[..., None]
    o.append(tag(coque(Gc, "capuce", "bure", (0, 0, 134), 1.0, 1.1, .3, .18, -.3, 72, 14, True, (0, 1, 0, 0), True, doublure="cuirn", fil=(.9, .35), angle=28), "poncho"))
    Pc = [(-4.5, -15.5, 145.0), (-10.5, -11.5, 149.5), (-14.0, -2, 153.0), (-12.5, 8.5, 155.5), (0, 14.0, 156.0), (12.5, 8.5, 155.5), (14.0, -2, 153.0), (10.5, -11.5, 149.5), (4.5, -15.5, 145.0)]
    q = tube(spline(Pc, 34), np.interp(np.linspace(0, 1, 34), [0, .1, .3, .5, .7, .9, 1], [1.0, 2.8, 4.0, 5.2, 4.0, 2.8, 1.0]), 12, M["capuce"])
    o.append(tag(tailler(net(q, 30), 5.0, .7, 15, 3), "chest"))
    q = lathe([(8.5, 6.0), (10.5, 2.0), (10.0, -5.0), (7.0, -12.0), (3.0, -17.0), (.02, -18.5)], 20, M["capuce"])      # sac de la capuche
    bpy_normales(q)
    setV(q, getV(q) * (1, .62, 1) @ rot(-16, 0, 6).T + (0, 19.5, 152.5))
    o.append(tag(tailler(net(q, 30), 5.0, .7, 15, 5), "chest"))
    o.append(tag(net(tube(spline([(0, 26.5, 135.5), (1.5, 28, 130), (.5, 29, 124)], 9), [1.0, .7, .6, .6, .6, .6, .7, 1.3, .3], 6, M["bure"]), 24), "chest"))
    log("bure")
    # Manches retroussees, avant-bras nus
    k.membre(fourreau(k.b, k.a, (.10, .95), ([.10, .3, .6, .95], [11.2, 10.8, 10.8, 9.6]), "bure", None, 6, 1.0, 22, 42, fronce=((.22, .12, 40, 1.1), (.60, .10, 32, .7)), seed=4, nv=18))
    d_, f_, l_ = repere(k.b, k.a)
    x = np.linspace(0, TAU, 33)
    for i, (t, rr_, e_) in enumerate(((.02, 9.6, 2.9), (.13, 10.4, 2.5))):              # bourrelets du retroussis
        c = k.b + (k.a - k.b) * t
        P = [c + (f_ * math.cos(b) + l_ * math.sin(b)) * (rr_ + .3 * math.sin(b * 5 + i)) + d_ * .5 * math.sin(b * 3 + i) for b in x]
        k.membre(tailler(net(tube(P, e_, 9, M["capuce" if i == 0 else "bure"]), 30), 3.4, .6, 15, i), "upperarm_l")
    q = chair_(k, AVANT + BRAS, lambda p: np.abs(p[:, 0]) > 32, TEINT_, "auto", .55, nom="bras")
    o.append(q)
    for c_, t in ((1, "hand_l"), (-1, "hand_r")):
        o.append(chair_(k, MAIN, lambda p, c_=c_: p[:, 0] * c_ > 0, TEINT_, t, .62, nom="main"))
    r = np.random.default_rng(7)
    for i in range(0):                                                            # poil roux des avant-bras : on dirait des croutes, retire
        t, b = r.uniform(.28, .85), r.uniform(-1.3, 1.3)
        ax = unit(k.c - k.b)
        ex = unit(A3(.62, -.42, .55) - ax * (A3(.62, -.42, .55) @ ax))
        n_ = ex * math.cos(b) + np.cross(ax, ex) * math.sin(b)
        c = k.b + (k.c - k.b) * t
        p = c + n_ * rayons(k.vb, k.A, c, n_, 0, 16)
        k.membre(meche4([p - n_ * .15, p + n_ * .35 + ax * .9, p + n_ * .25 + ax * 2.2], .34, ROUSSE * 1.3, ROUSSEC, 3, (.8, 1, .05), dehors=tuple(n_), ep=.3), "lowerarm_l")
    for q in bandage(k.vb, k.A, k.c, k.b, .02, .26, 4, 2.0, "lin_", .5, 6):
        k.membre(q, "lowerarm_l", "r")
    k.membre(fourreau(k.c, k.b, (.04, .26), ([.04, .26], [6.0, 6.8]), "cuirt", "cuivb", 0, 0, 6, 28, .8, .7, (1, 1), dos=True, nv=5), "lowerarm_l", "l")
    # Ceinture et chopes
    G2 = G0[None] + e0[None] * (2.0 + 2.2 * np.clip(np.cos(aa) * 1.6, 0, 1) + 1.0 * np.clip(-np.cos(aa) * 1.6, 0, 1))[None, :, None] + A3(0, 0, 1) * np.linspace(4.2, -4.2, 5)[:, None, None]
    o.append(tag(coque(G2, "cuirt", "cuirn", (0, -2, 95), 1.3, .9, .3, .18, -.5, 66, 5, True, (1, 1, 0, 0), angle=22), "pelvis"))
    p = pt(0, 7.6)
    q = [tailler(poutre([(-7.0, 0, .3), (7.0, 0, .3)], [5.4], [1.3], "cuivb", (0, 0, 1), 4, 16, 3, 20), 3.2, .4), poutre([(-4.6, 0, 1.5), (4.6, 0, 1.5)], [3.4], [1.0], "cercle", (0, 0, 1), 4, 14, 3, 20)]
    q += [net(H.blob((sx * 5.9, sy * 4.2, 1.6), (.9, .9, .7), "etain", sub=1), 18) for sx in (1, -1) for sy in (1, -1)] + [net(x_, 0) for x_ in cabochon((0, 0, 2.0), 2.8, 2.2, "ambre", "gold", (0, 0, 1), 1.4, 16, .5)]
    o += [tag(x_, "pelvis") for x_ in dans(q, p, (0, -1, .10))]
    for i, (b_, r__, h, m_, ba, cv, pl) in enumerate(((.56, 4.8, 11.0, "etain", "cuivb", True, False), (-1.36, 5.6, 11.0, "chenec", "cercle", False, True), (-1.90, 4.4, 10.5, "gres", None, True, False), (-2.45, 4.6, 9.5, "cuivb", None, False, False), (2.72, 4.8, 10.0, "chenec", "cuivb", False, False))):
        c = pt(b_, 5.2 + r__ + 1.2, -15.0)
        c = c + A3(math.sin(b_), -math.cos(b_), 0) * (.6 if abs(b_) < 1 else 2.0)
        nn = A3(math.sin(b_), -math.cos(b_), 0)
        t_ = A3(math.cos(b_), math.sin(b_), 0)
        up = unit(A3(0, 0, 1) + nn * .22 + t_ * (.12 if i % 2 else -.10))
        o += [tag(x_, "skirt", .04) for x_ in dans(chope(r__, h, m_, ba, cv, pl), c, up, tuple(t_ * (1 if i % 2 else -1) * .9 - nn * .4))]
        e_ = unit(t_ * (1 if i % 2 else -1) * .9 - nn * .4)
        o.append(tag(ruban([pt(b_, 5.8, 3.0) + nn * .8, pt(b_, 6.0, -3.0) + nn * 1.4, c + up * h * .62 + e_ * r__ * 1.5 + nn * .5], 1.3, "cuirn", None, tuple(t_), "pelvis", 0, .5, .4, 14, None, 0, 4, tuple(c - nn * 20)), "pelvis"))
    # Cles du cellier et cones de houblon
    p, nn = pt(-.50, 7.4, -3.5), A3(math.sin(-.50), -math.cos(.50), 0)
    x = np.linspace(0, TAU, 19)
    o += [tag(q_, "skirt", .04) for q_ in dans([net(tube(np.stack([np.cos(x) * 3.2, np.sin(x) * 3.2 - 1.5, 0 * x], 1), .4, 5, M["cercle"]), 24)] + [poutre([(x_, -4.6, .3 * i), (x_ * 1.5, -13.0 + abs(x_), .3 * i)], [.6], [.5], ("cuivb", "etain", "cercle")[i], (0, 0, 1), 4, 7, 3, 20) for i, x_ in enumerate((-1.6, 0, 1.7))] + [poutre([(x_ * 1.5, -12.4 + abs(x_), .3 * i), (x_ * 1.5 + 2.2, -12.0 + abs(x_), .3 * i)], [1.1], [.4], ("cuivb", "etain", "cercle")[i], (0, 0, 1), 5, 7, 2, 20) for i, x_ in enumerate((-1.6, 0, 1.7))], p, nn)]
    # Tonneau sous le bras gauche, corde passee sur l'epaule droite
    CT = A3(38.5, 9.5, 96.0)
    ax = unit(A3(.10, -1.0, .16))
    TB = dans(tonneau(), CT, ax, (0, 0, 1))
    o += [tag(q_, "pelvis") for q_ in TB]
    g = np.random.default_rng(3)
    for i in range(5):                                                            # guirlande de houblon sur le tonneau
        b = -.2 + .35 * i
        n_ = unit(A3(math.sin(b) * .8, 0, math.cos(b)) + A3(0, .0, 0))
        c = CT + n_ * 18.5 + ax * (-11.5 + 1.2 * (i % 2))
        o += [tag(q_, "pelvis") for q_ in (houblon(c, unit(A3(.5, .1, -.8) + n_ * .4), 5.4, i) if i % 2 == 0 else feuille_houblon(tuple(c), n_, unit(np.cross(n_, ax)), 6.0, i))]
    PR = [CT + ax * 11.5 + A3(-9, 0, 15.5)]
    sh = [(.45, .10), (.10, .22), (-.35, .45), (-.85, .82)]
    for b_, z_, of in ((1.12, 112, 4.0), (.80, 119, 4.0), (.45, 126.5, 4.8), (.05, 134, 5.4), (-.42, 141.5, 6.6), (-.80, 147, 7.0)):
        PR.append(enroule(tv, D, (0, -2, 70), (0, -2, 160), np.array([[b_]]), np.array([[(z_ - 70) / 90]]), of, 46, 0)[0, 0])
    PR += [A3(-17.5, -2.0, 157.5), A3(-13.0, 14.0, 152.0), A3(0.0, 25.0, 137.0), A3(16.0, 25.0, 118.0), CT - ax * 11.5 + A3(-10, 0, 13.0)]
    o += [tag(net(q_, 26), "chest") for q_ in corde(PR, 1.65, "corde", n=96, seg=6)]
    for s in (1, -1):                                                              # la corde fait le tour du tonneau
        c = CT + ax * 11.5 * s
        e1 = unit(np.cross(ax, (0, 0, 1)))
        e2 = np.cross(e1, ax)
        o += [tag(net(q_, 26), "pelvis") for q_ in corde([c + (e1 * math.cos(b) + e2 * math.sin(b)) * 17.6 for b in np.linspace(0, TAU, 17)], 1.25, "corde", n=52, seg=5)]
    # Torchon sur l'epaule droite
    ph = np.radians(np.linspace(-4, 184, 20))[:, None]
    xt = -20.5 + np.linspace(-4.6, 4.6, 11)[None] + .8 * np.cos(ph)
    Ct = np.stack([np.broadcast_to(xt, (20, 11)), 0 * xt + 0 * ph, 0 * xt + 0 * ph + 138], 2)
    Nt = np.stack([0 * xt + 0 * ph, np.cos(ph) + 0 * xt, np.sin(ph) + 0 * xt], 2)
    Gt = Ct + Nt * (flou(flou(rayons(vs, S, Ct, Nt, 0, 40), 1.6, 0), 1.6, 1) + 7.6 + .5 * pli(np.linspace(0, 6, 11))[None])[..., None]
    bas_ = lambda R_, sy: np.stack([R_ + A3(.4 * i * sy, sy * .35 * i, -3.2 * i) for i in range(1, 6)])
    Gt = np.concatenate([bas_(Gt[0], 1)[::-1], Gt, bas_(Gt[-1], -1)])
    o.append(tag(coque(Gt, "lin_", "ambre", (-20, 0, 130), .7, .7, .2, .12, -.3, 10, 26, False, (1, 1, 0, 0), True, fil=(1.6, .7), angle=30), "pad_r"))
    log("ceinture")
    # Jambes : braies de lin, bandes de laine, sabots pleins de paille
    k.membre(fourreau(k.g + (0, 0, -9), k.h + (.5, 0, 0), (0, .95), ([0, .10, .3, .7, .95], [9.4, 10.6, 11.2, 12.4, 12.0]), "lin_", None, 6, 1.0, 26, 44, fronce=((.06, .06, 40, 1.0), (.24, .12, 36, .8)), seed=3, nv=22))
    x = np.linspace(-PI, PI, 34, endpoint=False)[None]
    t = np.linspace(.90, .06, 16)[:, None]
    k.membre(coque(enroule(k.vj, k.L, k.p, k.g, x, t, .9 + .5 * np.sin(t * 46 + 1.5 * np.sin(x)), 24, .8, True), "laine_", None, tuple((k.p + k.g) / 2), .5, .5, .1, .1, 0, 34, 14, True, (0, 0, 0, 0), angle=30), "calf_l")
    for q in bandage(k.vj, k.L, k.p, k.g, .14, .86, 7, 2.1, "lin_", 1.7, 4, ep=.38):
        k.membre(q, "calf_l")
    vj = Vol((3, -36, -.4), (28, 14, 20), .42)
    w_ = vj.new()
    w_.add(limb([(14.0, 6.0, 5.2), (14.4, -4, 5.6), (15.8, -14, 5.2), (16.2, -23, 5.4), (16.4, -28.0, 8.6)], [6.8, 7.0, 7.3, 4.8, 1.5]))
    w_.add(ell((14.2, -8.0, 9.5), (6.6, 6.0, 4.6)), 2.0)                            # coup-de-pied
    w_.sub(ell((13.9, 3.6, 14.0), (5.9, 8.2, 8.5)), .6)
    w_.D = smax(w_.D, B(vj, 1.0 - vj.Z), .5)
    w_.sub(limb([(5, -4.0, .2), (24, -4.0, .2)], [2.2, 2.2]), .6)
    q = vj.mesh(w_.D, M["chenec"], 1900)
    k.membre(tailler(net(q, 22), 4.0, .8, 14, 4), "foot_l")
    k.membre(net(tube(spline([(8.0, -13.0, 4.5), (9.6, -13.6, 10.6), (15.6, -14.2, 13.0), (21.6, -13.6, 10.6), (23.4, -13.0, 4.5)], 14), .95, 6, M["cercle"]), 24), "foot_l")
    for i in range(30):                                                           # paille
        b = i * TAU / 30
        p = A3(13.9 + math.cos(b) * 5.6, 2.6 + math.sin(b) * 7.6, 11.6 - 1.6 * math.sin(b))
        e = unit(A3(math.cos(b) * .9, math.sin(b) * .9, r.uniform(.5, 1.4)))
        k.membre(poutre([p - e * 2, p + e * r.uniform(1.5, 3.4)], [.34, .16], [.14], "lin_" if i % 3 else "corde", tuple(np.cross(e, (0, .1, 1))), 3, 5, 2, 0), "foot_l")
    log("jambes")
    o += [to_hand(q, -1) for q in maillet73()]
    log("corps")
    return o, T


if __name__ == "__main__":
    point_entree(globals(), 73, maillet73, matieres_boniface)
