"""Tibalt, l'Horloger des Heures Perdues : vieil horloger de Cindrefer, avant-bras de laiton et aiguille de clocher (voir CHAMPIONS_60.md, 30).

Lancer : pool.ps1 'h_tibalt:croquis30' | 'h_tibalt:champion30' | 'h_tibalt:arme30'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from lot30 import *

brancher(sys.modules[__name__])
_coque = bd._coque

TEINT = (.600, .392, .305)
BLANC, GRIS = A3(.700, .690, .680), A3(.330, .320, .335)
ROSE = (1.0, .40, .62)


# ------------------------------------------------------------------ Matieres
def matieres_():
    matieres()
    acier_("laiton_a", (.610, .295, .078), rough=.26, lo=.55, hi=1.45)
    acier_("bronze", (.225, .110, .048), rough=.34)
    braise_("rose_a", (1.0, .30, .52))
    braise_("rose_b", (1.0, .66, .80))
    mk("email", (.860, .760, .640), .42, .0, lo=.85, hi=1.20, edge=1.0, scale=.12, ao=4, bump=.02, cavity=.9, genre=None)
    M["laiton_a"].diffuse_color, M["bronze"].diffuse_color, M["rose_a"].diffuse_color, M["rose_b"].diffuse_color = (.66, .42, .14, 1), (.30, .16, .08, 1), (1, .42, .62, 1), (1, .75, .85, 1)


def montre(c, n, r, h=(0, 0, 1), m0="laiton_a", face="email", heure=(-1.0, .6), seg=16, anse=True, ticks=4, ep=.32):
    """Montre de gousset : boitier tourne, cadran, reperes, aiguilles, couronne et anse."""
    c, n = np.asarray(c, float), unit(n)
    h = unit(np.asarray(h, float) - n * (np.asarray(h, float) @ n))
    w = np.cross(h, n)
    e = ep * r
    L = [tournage(c, [(0, -e), (r * .72, -e), (r * .98, -e * .3), (r * 1.02, e * .25), (r * .96, e * .8), (r * .84, e * .85), (r * .80, e * .45)], m0, seg, tuple(n), 22),
         tournage(c, [(r * .82, e * .44), (0, e * .60)], face, seg, tuple(n), 0)]
    f = c + n * (e * .66)
    for i in range(ticks):
        a = i * TAU / ticks
        d = h * math.cos(a) + w * math.sin(a)
        L.append(net(tube([f + d * r * .56, f + d * r * .74], [r * .055] * 2, 4, M["sombre"]), 0))
    for a, l, q in ((heure[0], .42, .085), (heure[1], .62, .06)):
        d = h * math.cos(a) + w * math.sin(a)
        L.append(net(tube([f + n * e * .1 - d * r * .10, f + n * e * .1 + d * r * l], [r * q, r * q * .35], 4, M["sombre"]), 0))
    L.append(net(tube([c + h * r, c + h * r * 1.18, c + h * r * 1.30], [r * .16, r * .22, r * .18], 7, M[m0]), 24))
    if anse:
        L.append(anneau_(c + h * r * 1.52, h, w, r * .30, r * .065, m0, 11, 4))
    return L


# ------------------------------------------------------------------ L'arme
def aiguille_clocher():
    """Grande aiguille des heures du beffroi de Cindrefer : talon en croissant, tige ajouree, lune creuse au cadran rose, fer de lance."""
    L = []
    P = lambda *q: A3(*q)
    # Talon : contrepoids en croissant, pointe de canne
    L += tranche([(0, 0, -66), (0, 0, -74), (0, 0, -88)], [(0, 1.7), (.3, 2.1), (1, 0)], [(0, 1.7), (.3, 2.1), (1, 0)], [(0, 1.5), (1, .1)], [(-1, .05, "tranchant"), (0, 1, "laiton_a"), (1, .05, None)], 12)
    th = np.radians(np.linspace(28, 332, 25))
    C = [(0, math.sin(a) * 9.4, -57 + math.cos(a) * 9.4) for a in th]
    W = [(0, 0), (.16, 1.5), (.5, 4.2), (.84, 1.5), (1, 0)]
    L += tranche(C, W, [(t, v_ * .85) for t, v_ in W], [(0, .3), (.5, 2.1), (1, .3)], [(-1, .05, "tranchant"), (-.62, .75, "laiton_a"), (-.45, 1.0, "corps"), (.45, 1.0, "laiton_a"), (1, .35, None)], 46, angle=18)
    L += [net(tube([(0, 0, -30), (0, 0, -61)], [1.5, 1.5], 8, M["bronze"]), 24)] + [x for s in (1, -1) for x in cabochon((s * 1.7, 0, -57), 2.3, 2.3, "rose_a", "laiton_a", (s, 0, 0), .9, 12, .6)]
    # Manche
    poignee(L, -17, 15, 1.80, "cuirb" if "cuirb" in M else "cuir", "laiton_a", 1.5, .95)
    bagues(L, [(-18.5, 1.6, 2.9), (-29, 1.2, 2.4), (16.5, 1.6, 2.9)], "laiton_a")
    L.append(net(tube([(0, 0, -17), (0, 0, -30)], [1.7, 1.6], 8, M["bronze"]), 24))
    # Moyeu carre de l'arbre, avec sa roue a rochet
    L += roue((0, 0, 24.5), (1, 0, 0), 8.2, 14, .85, "bronze", .42, 5)
    L.append(poutre([(-2.4, 0, 24.5), (2.4, 0, 24.5)], [3.4], [3.4], "laiton_a", (0, 0, 1), 6, 12, 3, 20))
    for s in (1, -1):
        L += cabochon((s * 2.5, 0, 24.5), 1.9, 1.9, "rose_a", "laiton_a", (s, 0, 0), .7, 12, .5)
    # Tige : deux rails evases, entre eux une crosse, une roue d'echappement et son ancre
    q = tranche([(0, 1.4, 29), (0, 4.2, 40), (0, 6.2, 54), (0, 5.2, 68), (0, 6.6, 77)], [(0, 2.0), (.45, 1.7), (1, 2.2)], [(0, 2.0), (.45, 1.9), (1, 2.2)], [(0, 1.7), (.5, 1.45), (1, 1.6)],
                [(-1, .2, "laiton_a"), (-.55, .95, "corps"), (.05, 1.0, "laiton_a"), (.45, .9, "tranchant"), (1, .10, None)], 34, angle=20)
    L += deux(q)
    for z0, z1, a in ((32, 46, 1), (60, 74, -1)):                                 # volutes ajourees
        t = np.linspace(0, 1, 20)
        r = 2.7 * (1 - .72 * t)
        v_ = net(tube(np.stack([0 * t, 1.9 - np.cos(t * TAU * 1.05) * r + .4, (z0 + z1) / 2 + a * (np.sin(t * TAU * 1.05) * r * 1.25 + 1.0)], 1), np.interp(t, [0, .2, 1], [.35, .85, .45]), 6, M["laiton_a"]), 24)
        L += deux([v_])
    L += roue((0, 0, 54), (1, 0, 0), 4.7, 11, .75, "laiton_a", .40, 4, .2)
    L += [x for s in (1, -1) for x in cabochon((s * 1.0, 0, 54), 1.4, 1.4, "rose_b", None, (s, 0, 0), .6, 10)]
    L += deux([net(pointe([(0, 0, 61.5), (0, 2.6, 61.0), (0, 4.1, 57.4)], .85, .2, "bronze", 9, 5, None, [.9, 1.1, .4]), 20)])
    # La lune : anneau large, cadran rose qui luit, chiffres
    c, R = P(0, 0, 91), 12.6
    th = np.radians(np.linspace(180, 0, 21))
    q = tranche([(0, math.sin(a) * R, c[2] + math.cos(a) * R) for a in th], 2.7, 2.7, [(0, 2.0), (.5, 1.7), (1, 2.0)], [(-1, .20, "tranchant"), (-.55, .80, "laiton_a"), (-.30, 1.0, "corps"), (.30, 1.0, "laiton_a"), (1, .55, None)], 36, angle=20)
    L += deux(q)
    for s in (1, -1):
        L.append(tournage(c, [(9.9, .2), (9.5, .75), (0, .95)], "rose_a", 32, (s, 0, 0), 0))
        L.append(tournage(c, [(3.3, .9), (3.1, 1.6), (2.2, 1.9), (0, 2.0)], "laiton_a", 16, (s, 0, 0), 22))
        L.append(anneau_(c + (s * 1.0, 0, 0), (0, 1, 0), (0, 0, 1), 9.6, .42, "laiton_a", 33, 5))
        L.append(anneau_(c + (s * 1.0, 0, 0), (0, 1, 0), (0, 0, 1), 5.2, .20, "sombre", 29, 4))
        for i in range(12):
            a = i * TAU / 12
            d = P(0, math.sin(a), math.cos(a))
            L.append(net(tube([c + d * 6.4 + (s * 1.05, 0, 0), c + d * 8.6 + (s * .95, 0, 0)], [.62 if i % 3 == 0 else .30] * 2, 4, M["sombre"]), 0))
        for i in range(8):                                                        # vis du bord
            a = (i + .5) * TAU / 8
            L.append(net(H.blob(tuple(c + (s * 1.75, math.sin(a) * R, math.cos(a) * R)), (.55, .75, .75), "laiton_a", sub=1), 20))
        for a, l, w in ((.9, 5.6, .55), (-2.35, 8.2, .42)):
            d = P(0, math.sin(a), math.cos(a))
            L.append(net(tube([c + (s * 1.9, 0, 0), c + d * l + (s * 1.5, 0, 0)], [w, w * .3], 5, M["sombre"]), 0))
    # Ergots de part et d'autre de la lune
    q = tranche([(0, 12.4, 97), (0, 17.5, 101), (0, 20.0, 108), (0, 18.0, 116)], [(0, 2.2), (.4, 1.9), (1, 0)], [(0, 2.2), (.4, 2.0), (1, 0)], [(0, 1.6), (1, .12)], [(-1, .05, "tranchant"), (-.35, .9, "laiton_a"), (0, 1.05, "bronze"), (.45, .85, "tranchant"), (1, .05, None)], 18, angle=18)
    L += deux(q)
    # Fer : pique d'aiguille, coeur rose
    W = [(0, 2.6), (.10, 3.4), (.24, 7.6), (.40, 7.0), (.70, 3.2), (1, 0)]
    co = lambda v_: [(0, .15 * v_), (.12, v_), (.55, v_), (.80, 0), (1, 0)]
    kk = lambda v_: [(t, -y) for t, y in co(v_)]
    L += tranche([(0, 0, 103), (0, 0, 156)], W, W, [(0, 2.1), (.3, 1.9), (.8, 1.2), (1, .08)], [(-1, 0, "tranchant"), (-.62, .74, "laiton_a"), (-.52, .94, "corps"), (kk(.24), 1.0, "laiton_a"), (kk(.15), .55, "rose_a"), (co(.15), .55, "laiton_a"), (co(.24), 1.0, "corps"), (.52, .94, "laiton_a"), (.62, .74, "tranchant"), (1, 0, None)], 48)
    L.append(net(lathe([(2.6, 100.5), (3.4, 101.6), (3.4, 103.8), (2.5, 105.0)], 12, M["laiton_a"], "bague"), 20))
    return L


arme_seule = aiguille_clocher


# ------------------------------------------------------------------ La tete
def moustache():
    """Moustache blanche ciree, pointes en crochet."""
    L = []
    for s in (1, -1):
        for i, (dy, dz, w, l) in enumerate(((0, 0, .95, 1.0), (-.32, .32, .64, .90), (.05, -.40, .62, .82))):
            P = [e0(s * .15, -8.7 + dy, -4.95 + dz), e0(s * 2.0, -9.1 + dy, -5.35 + dz), e0(s * 4.6 * l, -7.9 + dy, -6.0 + dz), e0(s * 6.9 * l, -6.6 + dy, -5.0 + dz * .5), e0(s * 7.7 * l, -6.6 + dy, -3.0), e0(s * 6.7 * l, -7.1 + dy, -2.2)]
            L.append(meche4(P, w, BLANC * (.80 + .10 * i), BLANC * 1.15, 16, (.55, 1.15, 1.05, .62, .34, .05), dehors=(s * .15, -1, .25), ep=.72))
        L.append(meche4([e0(s * .4, -8.3, -8.6), e0(s * .3, -8.6, -9.6), e0(s * .1, -7.9, -11.4)], .62, BLANC * .8, BLANC, 7, (.7, 1, .5, .04), dehors=(0, -1, 0)))
    return L


def loupe():
    """Monocle d'horloger : une lentille devant l'oeil gauche, deux autres relevees sur leur charniere, sangle autour du crane."""
    L = []
    pv = e0(8.0, -4.6, 2.2)
    for i, (c, n, r, m_) in enumerate(((e0(3.35, -9.0, .05), (.16, -1, .03), 2.45, None), (e0(5.6, -8.4, 5.1), (.40, -.90, .55), 2.05, "rose_a"), (e0(9.6, -6.6, 5.6), (.85, -.55, .45), 1.65, "rose_b"))):
        n = unit(n)
        u = unit(np.cross((0, 0, 1), n))
        w = np.cross(n, u)
        L.append(bague_(c, [(r * .88, -.55), (r, -.6), (r * 1.13, -.1), (r * 1.13, .35), (r, .7), (r * .86, .6), (r * .84, -.3), (r * .88, -.55)], "laiton_a", 20, tuple(n), 24))
        if m_:
            L.append(tournage(c, [(r * .9, .1), (r * .5, .35), (0, .45)], m_, 16, tuple(n), 0))
        a = np.linspace(1.9, 3.1, 8)                                                # eclat de verre
        L.append(net(tube(c + n * (.5 if m_ else .1) + u * np.cos(a)[:, None] * r * .68 + w * np.sin(a)[:, None] * r * .68, [.03, .12, .19, .22, .20, .16, .10, .03], 5, M["eclat"]), 0))
        L.append(net(tube(spline([c + u * r * 1.05, (c + pv) / 2 + A3(.7, -.5, .3), pv], 7), .30, 5, M["bronze"]), 24))
        L.append(net(H.blob(tuple(c + u * r * 1.12), (.42, .42, .42), "laiton_a", sub=1), 20))
    L += roue(pv, (.86, -.5, .05), 1.9, 9, .35, "laiton_a", .5, 3)
    return L


def tete(k):
    v, T = tete4(k, TEINT, dict(menton=(0, -.45, -.35), menton2=(-.25, -.2, -.25), angle=(-.35, 0, -.05), arcade=(0, -.35, -.10), racine=(0, -.30, 0), nez=(0, -.80, -.30), base_nez=(0, -.20, -.10), aile=(.10, 0, 0), pommette=(.10, -.40, .10), joue=(-.60, .70, 0), bouche=(-.05, 0, .10), tempe=(-.25, .15, 0), oreille=(.35, 0, .1)), 12500, 1.0, retouche=vieux(.75),
                 iris=(.20, .36, .42), sourcil=tuple(BLANC * .9), levres=(.360, .170, .145), fronce=.05, epais=1.35, taches=30, regard=(.10, -.04),
                 sourcils=[(1.05, 1.95), (2.3, 2.75), (4.0, 3.40), (5.4, 3.0), (6.2, 2.2)], marques=traits_age(TEINT, .95) + [([(0, -3.0), (.3, -3.5)], [.5, .2], (.62, .27, .22), .35, False)])
    cap = v.nu - .4
    T.append(tag(couronne_cheveux(v, BLANC * .62), "head"))
    L = []
    for s in (1, -1):                                                               # cotes : meches peignees vers l'arriere
        for i in range(8):
            z = .50 - .125 * i
            y0 = -.34 + .035 * i if i < 5 else .02 + .06 * (i - 5)
            L.append([(s * 1.0, y0, z), (s * 1.0, y0 + .30, z + .05), (s * .90, y0 + .75, z - .02), (s * .62, y0 + 1.15, z - .16)])
    T += peignees(v, cap, L, BLANC * .74, BLANC * 1.15, 1.35, 3, l0=.35, l1=1.7, larg=(.25, 1, 1.1, .8, .04), ep=.62)
    L = []
    for i in range(13):                                                             # derriere : du haut du crane a la nuque
        x = -.72 + .12 * i
        L.append([(x * .85, .75, .62 - .2 * abs(x)), (x, 1.0, .22), (x * 1.02, 1.0, -.22), (x * .95, .92, -.62), (x * 1.05, .98, -.80)])
    T += peignees(v, cap, L, BLANC * .70, BLANC * 1.12, 1.25, 13, l0=.35, l1=1.3, larg=(.25, .9, 1.1, .9, .05), ep=.6)
    for s in (1, -1):                                                               # epis : deux ailes en bataille au-dessus des oreilles
        for i in range(7):
            p = sur_crane(v, cap, [(s * .96, -.20 + .15 * i, .34 - .04 * i), (s * .97, -.18 + .15 * i, .34 - .04 * i)], .1, .2, n=2)[0]
            l = 7.0 - .55 * i
            T.append(tag(meche4([p, p + (s * 1.7, 1.0, 1.0), p + (s * 3.0, 3.2, 2.2 - .3 * i), p + (s * 3.2, l, 3.0 - .75 * i)], 1.25, BLANC * .82, BLANC * 1.25, 9, (.5, 1.1, .9, .5, .03), dehors=(s, 0, .4), ep=.55), "head"))
    T += peignees(v, cap, [[(x, -.42, .95), (x * .95 + .02, .1, 1.05), (x * .8 + .04, .65, .75), (x * .6 + .03, .95, .35)] for x in (-.30, -.21, -.12, -.03, .06, .15, .24)], BLANC * .72, BLANC, .85, 5, l0=-.05, l1=.45, ep=.30, larg=(.05, .7, 1, .9, .2))
    T += [tag(q, "head") for q in moustache() + loupe()]
    P = [sur_crane(v, v.nu, [(math.sin(a), -math.cos(a), .42 + .10 * math.cos(a)), (math.sin(a), -math.cos(a), .42 + .1 * math.cos(a))], .3, .3, n=2)[0] for a in np.linspace(0, TAU, 36, endpoint=False)]
    r_ = np.array(P)
    G = np.stack([r_ + (0, 0, h) for h in (.85, .3, -.3, -.85)])
    T.append(tag(coque(G, "cuirb", "laiton_a", tuple(E0 + (0, 2, 3)), .45, .28, .12, .10, -.2, 36, 3, True, (1, 1, 0, 0), angle=30), "head"))
    for s in (1, -1):
        for i in range(3):                                                          # sourcils en bataille
            p = v.onto(v.D, [e0(s * (2.4 + 1.3 * i), -14, 2.7 + .25 * i)], (0, -1, 0), .1)[0]
            T.append(tag(meche4([p, p + (s * .7, -.7, .5), p + (s * 1.7, -.8, .35 - .3 * i)], .42, BLANC * .85, BLANC * 1.1, 6, (.6, 1, .7, .04), dehors=(0, -1, .3)), "head"))
    log("tete")
    return v, T


# ------------------------------------------------------------------ Le champion
def cadrans(res=512):
    """Motif : petits cadrans et aiguilles, semes en quinconce."""
    x, y, aa = toile_(res, 2.0)
    A = np.zeros_like(x)
    pl = lambda d: np.clip(.5 - d / aa, 0, 1)
    for cx, cy, a0 in ((.5, .5, .6), (1.5, 1.5, 2.2)):
        X_, Y_ = x - cx, y - cy
        r, a = np.hypot(X_, Y_), np.arctan2(X_, Y_)
        A = np.maximum(A, pl(np.abs(r - .40) - .020))
        A = np.maximum(A, pl(np.maximum(np.abs(r - .32) - .035, np.abs(((a / TAU * 12) % 1) - .5) * TAU / 12 * r - .010)) * (np.abs(((a / TAU * 12) % 1) - .5) < .5))
        for b, l, w in ((a0, .17, .020), (a0 + 1.9, .26, .014)):
            u, q = X_ * math.sin(b) + Y_ * math.cos(b), X_ * math.cos(b) - Y_ * math.sin(b)
            A = np.maximum(A, pl(np.maximum(np.abs(q) - w, np.maximum(-u - .04, u - l))))
    for cx, cy in ((.5, 1.5), (1.5, .5)):
        A = np.maximum(A, pl(np.abs(x - cx) + np.abs(y - cy) - .09))
    motif("cadrans", A)


def champion30():
    reset()
    rig("Manny")
    cadrans()
    rayures("fines", ((.5, .055),))
    mats3(prune=S_((.150, .046, .112)), manche=S_((.150, .046, .112)), rose_d=S_((.560, .215, .300)), gilet=S_((.330, .195, .062)), creme=S_((.600, .530, .430), lo=.70, hi=1.25), pantalon=S_((.092, .080, .092)), guetre=S_((.420, .355, .290)),
          cuirb=CUIR_((.135, .062, .034)), botte=CUIR_((.070, .036, .032)), lueur=GLOW_(ROSE), eclat=GLOW_((1, 1, 1)))
    matieres_()
    brode("prune", "cadrans", 13.0, (.600, .360, .150), (1.4, 14.0), .35, .9, 1.0)
    brode("rose_d", "cadrans", 9.0, (.780, .400, .470), None, .0, .55)
    brode("gilet", "feuilles", 5.0, (.560, .370, .130), None, .4, .7)
    brode("pantalon", "fines", 2.3, (.230, .200, .215), None, .0, .8)
    bd.PLANS.clear()
    bd.PLANS.update(prune=7.0, manche=6.5, rose_d=5.0, gilet=5.0, pantalon=6.0, guetre=5.0)
    o = []
    k = Chair(o, "homme", {"chest": .88, "clav": .92, "spine": .86, "pelvis": .92, "neck": .92, "upper": .86, "fore": .88, "mi": .90, "thigh": .83, "shin": .90})
    v, T = tete(k)
    tv, D = k.vt, k.T
    # Chemise, col casse, lavalliere
    o.append(peau_torse(k, "creme", 120, 150, 10))
    o.append(tag(col_montant(148.5, 157.0, 8.8, 7.6, "creme", None, 1.2, .55, h=lambda u: 1.2 * np.abs(np.cos(PI * u)) ** 3, doublure="creme"), "neck"))
    for s in (1, -1):
        o.append(tag(net(poutre([(s * 1.4, -8.2, 156.6), (s * 3.2, -9.4, 154.4), (s * 4.6, -9.0, 152.4)], [1.6, 1.7, .3], [.32, .32, .2], "creme", (0, -1, .3), 4, 8, 8, 22), 22), "neck"))
    o += [tag(q, "neck") for q in (coque(np.stack([[(math.sin(a) * (8.5 + dr), 1.0 - math.cos(a) * (8.5 + dr), z) for a in np.linspace(0, TAU, 32, endpoint=False)] for z, dr in ((153.2, 0), (152.2, .5), (150.8, .5), (149.8, .1))]), "rose_d", None, (0, 1, 151), .5, .3, .1, .1, -.2, 32, 4, True, (0, 0, 0, 0), angle=26),)]
    for s, l in ((1, 9.5), (-1, 8.0)):                                              # noeud plat et pans
        o.append(ruban([(0, -10.6, 150.2), (s * 3.4, -12.0, 151.6), (s * 6.6, -11.6, 150.0), (s * 3.6, -12.2, 148.6), (0, -10.8, 149.6)], 1.7, "rose_d", None, (0, .2, 1), "chest", 0, .35, .3, 20, [.45, .9, 1.1, .95, .45]))
        o.append(ruban([(0, -11.0, 149.8), (s * 1.9, -13.6, 146.0), (s * 2.8, -14.6, 149.8 - l)], 1.9, "rose_d", None, (1, 0, 0), "chest", 0, .35, .3, 16, [.5, 1.0, 1.25], vrille=[0, .2 * s, -.2 * s]))
    o += bouton((0, -12.3, 150.0), (0, -1, .1), 1.5, "rose_a", "chest", "laiton_a")
    # Gilet, et ses montres arretees
    corsage(k, D, lambda a: 145.5 - 8.5 * np.exp(-(a / .26) ** 2), lambda a: 97.5 - 5.0 * np.exp(-((np.abs(a) - .20) / .13) ** 2), "gilet", "laiton_a", .7, .6, .3, .3, None, .5, lisse=1.0)
    nor = lambda x, z: unit(np.cross(tv.onto(D, [(x + 1.5, 0, z)], (0, -1, 0), 0)[0] - tv.onto(D, [(x - 1.5, 0, z)], (0, -1, 0), 0)[0], (0, 0, 1)) + A3(0, 0, .10))
    ou = []
    r_ = np.random.default_rng(4)
    for x, z, r in ((-4.2, 139.0, 2.25), (4.3, 138.0, 2.0), (.3, 132.2, 2.3), (7.2, 131.6, 2.35), (-6.9, 131.8, 1.9), (-3.4, 125.6, 2.25), (3.9, 124.8, 2.1), (8.6, 124.0, 1.8), (-7.9, 123.6, 1.9), (.2, 118.4, 2.2), (6.4, 117.4, 2.2), (-5.7, 117.0, 2.1), (-1.9, 110.8, 1.95), (3.3, 110.2, 2.2), (-6.6, 109.6, 1.8), (7.6, 109.8, 1.8)):
        n = nor(x, z)
        n = n if n[1] < 0 else -n
        p = tv.onto(D, [(x, 0, z)], (0, -1, 0), 2.1)[0]
        ici = abs(x - 4.3) < .1 and z == 138.0
        ou.append((p, r))
        a = r_.uniform(0, TAU, 2)
        o += tags(montre(p, n, r, (r_.uniform(-.25, .25), 0, 1), "laiton_a" if len(ou) % 3 else "bronze", "rose_b" if ici else "email", a, 12), "chest" if z > 122 else "belly")
    for a, b, h in ((0, 3, 3.0), (4, 2, 2.4), (5, 6, 3.0), (8, 9, 3.0), (11, 13, 3.2), (7, 10, 2.0)):
        (p, r), (q, r2) = ou[a], ou[b]
        o += tags(chaine_([p + (0, -.8, r * 1.5), (p + q) / 2 + (0, -1.4, -h), q + (0, -.8, r2 * 1.5)], .56, "laiton_a", .7, 4, 7), "chest" if p[2] > 122 else "belly")
    # Redingote prune : taille pincee, devants coupes en rond, dos long
    ch = dechire(16, 5, (0, 1.2), 2)
    tr, tl = lambda z: -np.interp(z, [30, 84, 100, 126, 150], [1.05, .80, .66, .78, .62]), lambda z: np.interp(z, [30, 84, 100, 126, 150], [1.12, .86, .70, .82, .62])
    ourlet = lambda u: 26 * np.abs(np.cos(PI * u)) ** 2.4 - 3 * np.exp(-((u - .5) / .25) ** 2) + ch(u) * .5
    q, G = manteau(D, tv, 150.0, 36, tr, tl, "prune", "laiton_a", "rose_d", 1.7, (8, 19), 8, 2.5, ourlet, seed=7, bord=.9, taille=102)
    o.append(q)
    o += coutures(G, (30, 65), 3, 43, "laiton_a", .34, 102, 36) + coutures(G, (48,), 19, 43, "laiton_a", .30, 102, 36)
    L_, CC = revers(G, 7, "rose_d", "laiton_a", 21, 1.05, 1.3, 1.1, .55, "prune", .16)
    o += L_
    for i in (14, 18, 22):
        for j_ in (8, -9):
            p, n = dessus(G, i, j_, 1.3)
            o += tags(montre(p, n, 1.35, (0, 0, 1), "laiton_a", "email", (1, 2), 10, False, 0), "belly" if p[2] < 122 else "chest")
    for s in (1, -1):                                                               # martingale et boutons du dos
        p = tv.onto(D, [(s * 5.2, 0, 103.5)], (0, 1, 0), 4.6)[0]
        o += tags(montre(p, (s * .2, 1, 0), 1.7, (0, 0, 1), "laiton_a", "email", (1, 2.4), 12, False), "belly")
    for a, b in ((15, 23), (-24, -16)):                                              # rabats de poche
        Q_ = G[25:31, a:b]
        d = unit((Q_ - (0, -1, 0)) * (1, 1, 0))
        o.append(tag(coque(Q_ + d * np.array([.6, 1.2, 1.4, 1.5, 1.6, 1.7])[:, None, None], "prune", "laiton_a", (0, -1, 80), .5, .5, .2, .12, -.3, 9, 6, False, (1, 1, 1, 1), doublure="rose_d", angle=26), "skirt", lambda P: .45 * np.clip((102 - P[:, 2]) / 66, 0, 1) ** 1.4))
    G2 = enroule(tv, D, (0, -1.2, 70), (0, -1.2, 160), PI + np.linspace(-.45, .45, 14)[None], (103.5 + np.linspace(1.8, -1.8, 4)[:, None] - 70) / 90, 3.8, 34, 1.4)
    o.append(tag(coque(G2, "cuirb", "laiton_a", (0, -1, 103), .6, .4, .2, .12, -.3, 14, 4, False, (1, 1, 1, 1), angle=24), "belly"))
    o.append(tag(col_montant(148.5, 161.0, 10.4, 13.6, "prune", "laiton_a", 1.8, 1.55, h=lambda u: 1.8 * np.sin(PI * u), doublure="rose_d", evase=1.3, bord=.7), "neck"))
    # Manche gauche : fronces, coudiere de cuir, grand parement ; gant d'horloger sans doigts
    manche_(k, "manche", "l")
    avant_(k, "manche", "l")
    p = k.b + unit(A3(.35, 1, -.2)) * 6.0
    k.membre(tailler(plaque(k.vb, k.A, 2.0, 3.2, np.sqrt((k.vb.X - p[0]) ** 2 + (k.vb.Y - p[1]) ** 2 + (k.vb.Z - p[2]) ** 2) - 6.2, "cuirb", 700, .4), 3.6, .8), "auto", "l")
    a_, b_ = k.c + (k.b - k.c) * .08, k.c + (k.b - k.c) * .46
    k.membre(fourreau(b_, a_, (0, 1), ([0, .12, 1], [6.0, 6.5, 8.0]), "rose_d", "laiton_a", 0, 0, 12, 36, .6, .8, (1, 1), dos=True, nv=9), "lowerarm_l", "l")
    dd, ff, ll = repere(k.c, k.b)
    g_ = lambda u, w: np.moveaxis(k.c + (k.b - k.c) * (.02 + .10 * w)[..., None] + (ff * np.cos(TAU * u)[..., None] + ll * np.sin(TAU * u)[..., None]) * (5.9 - 1.0 * w + .55 * (1 - w) * np.sin(TAU * u * 11))[..., None], -1, 0)
    k.membre(_coque(grille(g_, 4, 67)[:, :-1], "creme", None, tuple(k.b), .28, .3, .1, .1, 0, 66, 3, True, (0, 0, 0, 0), True, angle=30), "lowerarm_l", "l")
    o.append(main_(k, 1, "chair", TEINT))
    # Epaule gauche : un reveil a deux cloches
    S, n = k.a + A3(3.6, -1.0, 11.6), unit(A3(.62, -.76, .10))
    u, w = unit(np.cross((0, 0, 1), n)), A3(0, 0, 1)
    R_ = []
    R_ += montre(S, n, 7.2, (0, 0, 1), "laiton_a", "email", (-1.05, .95), 26, False, 12, .42)
    R_.append(tournage(S, [(4.6, 3.10), (4.3, 3.35), (0, 3.45)], "rose_a", 20, tuple(n), 0))
    for a, l, q in ((-1.05, 3.6, .55), (.95, 5.2, .42), (2.6, 4.4, .22)):
        d = w * math.cos(a) + np.cross(w, n) * math.sin(a)
        R_.append(net(tube([S + n * 3.7, S + n * 3.7 + d * l], [q, q * .3], 5, M["sombre"]), 0))
    R_.append(net(H.blob(tuple(S + n * 3.7), (.8, .8, .8), "laiton_a", sub=2), 20))
    for s in (1, -1):
        ax = unit(w * .86 + u * s * .56)
        c = S + ax * 8.4
        R_.append(net(tube([S + ax * 6.6, c + ax * 1.5], [.55, .55], 6, M["bronze"]), 24))
        R_.append(tournage(c, [(4.9, -.2), (5.1, .25), (4.7, 1.8), (3.5, 3.3), (1.6, 4.2), (0, 4.4)], "laiton_a", 18, tuple(ax), 18))
        R_.append(tournage(c, [(4.7, -.1), (0, .4)], "sombre", 18, tuple(ax), 0))
        R_.append(net(H.blob(tuple(c + ax * 4.8), (.9, .9, .9), "bronze", sub=2), 20))
        p = S - w * 6.4 + u * s * 4.4                                              # pieds
        R_.append(net(pointe([p, p - w * 2.2 + u * s * 1.2, p - w * 4.6 + u * s * 1.6], 1.1, .3, "bronze", 7, 6, None, [.8, 1, .7]), 22))
    R_ += [net(tube([S + w * 6.8, S + w * 13.0 + u * .9], [.42, .42], 6, M["bronze"]), 24), net(tube([S + w * 13.2 + u * -.9, S + w * 13.2 + u * 2.7], [1.15, 1.15], 10, M["bronze"]), 22)]
    R_.append(anneau_(S + w * 16.4, u, w, 2.6, .42, "laiton_a", 21, 5))
    for q in R_:
        k.membre(q, "pad_l", "l")

    q = k.vb                                                                        # calotte de cuir qui le porte
    R_ = np.maximum(np.hypot((q.X - k.a[0] - 1.5) / 8.2, (q.Y - k.a[1]) / 7.4) * 7.5 - 7.5, k.a[2] - 2.5 - q.Z)
    k.membre(tailler(plaque(q, k.A, 1.6, 3.0, R_, "cuirb", 1500, .4), 4.0, .7), "pad_l", "l")
    a = np.linspace(0, TAU, 41)
    P = q.onto(k.A, np.stack([k.a[0] + 1.5 + np.cos(a) * 7.9, k.a[1] + np.sin(a) * 7.1, 0 * a + k.a[2] + 22], 1), (0, 0, -1), 3.35)
    P[:, 2] = np.maximum(P[:, 2], k.a[2] - 2.2)
    k.membre(net(tube(flou(P, 1.2, 0, True), .55, 6, M["laiton_a"]), 26), "pad_l", "l")
    # Bras droit : la manche s'arrete au coude, dessous une cage de laiton ou tournent les rouages
    manche_(k, "manche", "r", ((.12, .30, .60, 1.0), (1.4, 1.9, 1.7, 1.5)), (.12, 1.0), 8, None)
    k.membre(gaine(k.vb, k.A, k.b, k.a, (.10, .26), ([.10, .18, .26], [2.2, 2.9, 2.7]), "rose_d", "laiton_a", 0, 0, (), 7, 36, .6, .6, (1, 1), dos=True, nv=5, far=18), "upperarm_l", "r")
    d_, f_, l_ = repere(k.c, k.b)
    B_ = [net(H.blob(tuple(k.b), (4.0, 4.0, 4.0), "bronze", sub=3), 20), net(tube([k.b, k.b + unit(k.a - k.b) * 6], [3.3, 3.6], 12, M["sombre"]), 24)]
    prof = ([0, .10, .30, .62, .85, 1.0], [3.9, 4.6, 5.0, 6.0, 5.4, 4.2])
    LG = np.linalg.norm(k.b - k.c)
    for t in (.05, .36, .68, .93):
        r = float(np.interp(t, *prof)) + .35
        B_.append(bague_(k.c + (k.b - k.c) * t, [(r - .9, -.95), (r, -.8), (r + .25, 0), (r, .8), (r - .9, .95), (r - .9, -.95)], "laiton_a", 22, tuple(d_), 22))
    for i in range(7):
        a = i * TAU / 7
        P = [sur_bras(k, t, a + .55 * t, float(np.interp(t, *prof)))[0] for t in np.linspace(.04, .95, 9)]
        B_.append(net(tube(P, [.40, .52, .52, .52, .52, .52, .52, .52, .40], 6, M["bronze" if i % 2 else "laiton_a"]), 26))
    B_.append(net(tube([k.c + d_ * 1.0, k.b - d_ * 2], [.95, .95], 8, M["tranchant"]), 24))
    for i, (t, a, r, nb, m_) in enumerate(((.18, .3, 3.0, 10, "laiton_a"), (.28, 2.2, 2.6, 9, "bronze"), (.50, 1.0, 3.9, 13, "laiton_a"), (.58, -1.4, 3.0, 10, "bronze"), (.80, .2, 3.6, 12, "laiton_a"))):
        p, n_, _ = sur_bras(k, t, a, .9)
        B_ += roue(p, unit(n_ * .5 + d_ * .85), r, nb, .42, m_, .5, 4, i * .3)
    for t, a in ((.18, 1.6), (.50, -.4), (.52, 2.9), (.80, 1.9)):
        B_.append(net(H.blob(tuple(sur_bras(k, t, a, 2.0)[0]), (1.15, 1.15, 1.15), "rose_a", sub=2), 0))
    ext = unit(A3(.62, .30, .30) - d_ * (A3(.62, .30, .30) @ d_))                       # couronne du coude
    B_ += roue(k.b + ext * 4.6 - d_ * .6, ext, 6.6, 18, .75, "laiton_a", .42, 5) + roue(k.b + ext * 5.4 - d_ * 7.2, ext, 3.4, 11, .55, "bronze", .45, 4, .2)
    B_ += cabochon(tuple(k.b + ext * 5.6 - d_ * .6), 2.0, 2.0, "rose_a", "laiton_a", tuple(ext), .9, 14, .6)
    for q in B_:
        k.membre(q, "lowerarm_l", "r")
    o.append(gant_(k, -1, "bronze", .05, .30))
    o += [tag(to_hand(q, -1), "hand_r") for q in poing("laiton_a", "bronze", "laiton_a", .95)]
    # Ceinture, balancier a la hanche droite, montres pendues, cle de remontoir
    o.append(bague(tv, D, 99.5, 2.2, .4, .8, "cuirb", "laiton_a", 2.6, .8, t="pelvis", bord=.4))
    p = tv.onto(D, [(0, 0, 99.5)], (0, -1, 0), 4.0)[0]
    o += tags(boucle4(p, (0, -1, 0), (1, 0, 0), 2.7, 2.6, "laiton_a", .45), "pelvis")
    wv = lambda P: .20 * np.clip((98 - P[:, 2]) / 45, 0, 1)
    c0 = A3(-13.6, -13.8, 97.5)
    c1 = A3(-17.2, -18.2, 58.0)
    B_ = [net(poutre([c0, c1], [.75, .75], [.42, .42], "laiton_a", (0, -1, 0), 4, 8, 6, 22), 22)] + [net(tube([c0 + (c1 - c0) * t + (s * 1.6, 0, 0) for t in (.18, .80)], .34, 5, M["bronze"]), 24) for s in (1, -1)]
    B_ += [net(poutre([c0 + (c1 - c0) * t + (-2.4, 0, 0), c0 + (c1 - c0) * t + (2.4, 0, 0)], [.6], [.5], "laiton_a", (0, -1, 0), 4, 8, 3, 22), 22) for t in (.18, .5, .80)]
    n = unit(A3(-.28, -1, -.05))
    B_ += [tournage(c1, [(0, -1.5), (5.8, -1.1), (6.8, 0), (6.0, .9), (4.6, 1.2), (4.3, .8)], "laiton_a", 26, tuple(n), 20), tournage(c1, [(4.4, .8), (0, 1.5)], "rose_a", 20, tuple(n), 0)]
    for i in range(8):
        a = i * TAU / 8
        d = unit(np.cross((0, 0, 1), n)) * math.cos(a) + A3(0, 0, 1) * math.sin(a)
        B_.append(net(pointe([c1 + n * 1.5 + d * .4, c1 + n * 1.5 + d * 1.6, c1 + n * 1.3 + d * 3.9], .55, .03, "laiton_a", 5, 4, None, [.7, 1, .03]), 14))
    o += tags(B_, "skirt", wv)
    for x, y, z, l, r in ((14.6, -12.6, 98, 15, 3.0), (18.8, -7.0, 97, 25, 3.4), (20.6, -.5, 96, 11, 2.7), (-19.6, -4.5, 96.5, 17, 2.8)):
        a = A3(x, y, z)
        b = a * (1.10, 1.14, 1) + A3(.03 * x, -.8, -l)
        o += tags(chaine_([a, (a + b) / 2 + (.8, -.4, 0), b], .80, "laiton_a", .7, 4, 7), "skirt", wv)
        o += tags(montre(b - (0, 0, r * 1.75), unit(A3(x, y * 1.4, 0)), r, (0, 0, 1), "laiton_a" if r != 3.0 else "bronze", "email", (r, r * 2), 18, True, 12), "skirt", wv)
    c = A3(5.2, -17.4, 93.0)                                                        # la cle
    K_ = [net(tube([c, c - (0, 0, 9.5)], [.75, .75], 8, M["laiton_a"]), 24), net(poutre([c - (0, 0, 9.0), c - (0, 0, 12.0)], [1.2], [1.2], "bronze", (0, -1, 0), 6, 8, 3, 20), 20)]
    for s in (1, -1):
        a = np.linspace(-.4, 5.1, 18)
        K_.append(net(tube(c + np.stack([s * (2.6 + 2.2 * np.cos(a)), 0 * a, 1.8 + 1.9 * np.sin(a)], 1), .55, 6, M["laiton_a"]), 24))
    o += tags(K_ + chaine_([c + (0, .6, 3.0), c + (.2, 1.0, 5.5), c + (0, 1.4, 7.0)], .6, "laiton_a", .7, 4, 8), "pelvis")
    # Pantalon raye, souliers et guetres a boutons
    jambe_(k, "pantalon")
    tibia_(k, "pantalon")
    F = chausse(k, "botte", "sombre", 17, pointe_=1.10)
    semelle(k, F)
    vj = k.vj
    k.membre(tailler(plaque(vj, F, .15, 1.0, np.maximum(np.maximum(vj.Z - 25 - .12 * vj.Y, 2.9 - vj.Z), -vj.Y - 12.0 + .35 * vj.Z), "guetre", 3000, .3), 3.2, .8), "calf_l")
    for i in range(5):
        q = vj.onto(F, [(30, -3.2 + .25 * i, 5.5 + i * 4.2)], (1, 0, 0), 1.2)[0]
        k.membre(net(H.blob(tuple(q), (.45, .75, .75), "laiton_a", sub=2), 22), "calf_l")
    k.membre(gaine(vj, F, k.p, k.g, (.44, .52), ([.44, .52], [1.2, 1.2]), "cuirb", "laiton_a", 0, 0, (), 4, 34, .5, .3, (1, 1), nv=3), "calf_l")
    allege(o, ("botte",), .5)
    allege(o, ("chair",), .62)
    o += pour_arme(aiguille_clocher())
    log("corps")
    return o, T


if __name__ == "__main__":
    principal2(globals())
