"""Naima, la Dompteuse de Lames : navigatrice de Kaimana, manteau court de tapa, pantalon corail, cinq lames d'obsidienne en feuille qui flottent autour d'elle (voir CHAMPIONS_60.md, 70).

Lancer : pool.ps1 'h_naima:croquis70' | 'h_naima:champion70' | 'h_naima:arme70'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from lot76 import *

brancher(sys.modules[__name__])
_coque = bd._coque

SQUELETTE = "Quinn"
TEINT = (.330, .165, .092)
NOIR, BRUN = A3(.024, .017, .019), A3(.105, .058, .042)
CORAIL = (1.0, .27, .17)
ENCRE = (.018, .017, .026)


def matieres_():
    matieres()
    acier_("obsid", (.030, .026, .040), metal=.35, rough=.16, lo=.45, hi=3.2, edge=2.4, scale=.08)
    acier_("obsid2", (.070, .058, .078), metal=.35, rough=.18, lo=.5, hi=2.4, edge=2.2, scale=.08)
    acier_("fil_o", (.330, .270, .300), metal=.45, rough=.14, lo=.75, hi=1.5)
    mk("os_", (.560, .450, .300), .55, .0, lo=.55, hi=1.5, edge=1.2, scale=.12, ao=6, bump=.10, cavity=.9, genre=None)
    mk("nacre_n", (.560, .420, .360), .22, .10, lo=.65, hi=1.45, edge=1.3, scale=.10, ao=5, bump=.05, cavity=.8, genre=None)
    mk("cordeb", (.390, .255, .120), .85, .0, lo=.45, hi=1.7, edge=1.2, scale=.05, ao=7, bump=.15, cavity=1.0, genre=None)
    mk("cordec", (.560, .100, .062), .80, .0, lo=.45, hi=1.7, edge=1.2, scale=.05, ao=7, bump=.15, cavity=1.0, genre=None)
    braise_("lueur_n", CORAIL)
    braise_("lueur_c", (1.0, .66, .50))
    for n, c in (("obsid", (.07, .06, .09)), ("obsid2", (.16, .13, .17)), ("fil_o", (.55, .48, .52)), ("os_", (.72, .62, .46)), ("nacre_n", (.72, .60, .54)), ("cordeb", (.55, .40, .22)), ("cordec", (.72, .22, .15)), ("lueur_n", (1, .38, .28)), ("lueur_c", (1, .78, .66))):
        M[n].diffuse_color = (*c, 1)
    if "corail" not in M:
        mk("corail", (.560, .100, .062), .8, .0)
    if "cuir_o" not in M:
        mk("cuir_o", (.130, .062, .034), .52, .0, lo=.5, hi=1.8, edge=1.8, scale=.07, ao=6, bump=.1, cavity=.9)


# ------------------------------------------------------------------ Les cinq lames
def soeur(i, manche=False):
    """Lame d'obsidienne en feuille, taillee a coups de pierre ; i points de corail disent laquelle des cinq."""
    g = np.random.default_rng(40 + i)
    l, w = (62, 60, 52, 58, 48)[i], (8.4, 9.2, 8.0, 7.6, 8.8)[i]
    z0 = 10.0
    t = np.linspace(0, 1, 15)
    f = np.interp(t, [0, .07, .22, .40, .60, .80, .93, 1], [.20, .46, .86, 1.0, .88, .54, .20, 0])
    ec = lambda: [(float(a), float(max(0, b * w * (1 + (g.uniform(-.10, .06) if 0 < a < .95 else 0))))) for a, b in zip(t, f)]   # eclats : bord irregulier
    arc = g.uniform(1.5, 3.5) * (1 if i % 2 else -1)
    C = [(0, 0, z0), (0, arc * .7, z0 + l * .33), (0, arc, z0 + l * .62), (0, 0, z0 + l)]
    co = lambda q, a=.90: [(0, q), (.35, q * .85), (a - .22, q * .55), (a, 0), (1, 0)]
    ne = lambda q: [(a, -b) for a, b in co(q)]
    L = tranche(C, ec(), ec(), [(0, 1.9), (.25, 2.2), (.7, 1.5), (1, .10)],
                [(-1, .03, "fil_o"), (-.80, .42, "obsid2"), (-.44, .86, "obsid"), (ne(.17), 1.02, "obsid2"), (ne(.085), .92, "lueur_n"), (0, .78, "lueur_n"), (co(.085), .92, "obsid2"), (co(.17), 1.02, "obsid"), (.44, .86, "obsid2"), (.80, .42, "fil_o"), (1, .03, None)], 26, angle=11)
    S = spline(np.array(C, float), 60)
    for j_, q in enumerate(np.linspace(.16, .74, 5)):                               # nervures en creux, qui luisent
        k_ = int(q * 59)
        p, d = S[k_], unit(S[k_ + 1] - S[k_ - 1])
        e = np.cross(d, (1, 0, 0))
        wl = float(np.interp(q, t, f)) * w
        ep = float(np.interp(q, [0, .25, .7, 1], [1.9, 2.2, 1.5, .1]))
        for sy in (1, -1):
            for sx in (1, -1):
                X = lambda h: A3(sx * ep * np.interp(h, [0, .44, .80, 1], [1.05, .90, .46, .06]), 0, 0)
                L.append(net(tube([p + e * sy * wl * h + d * wl * .75 * h ** .8 + X(h) for h in (.10, .30, .50, .68)], [.30, .24, .17, .03], 4, M["lueur_n"]), 0))
        if j_ < 3:                                                                  # ecailles d'eclats sur le plat
            sy = 1 if (i + j_) % 2 else -1
            for sx in (1, -1):
                L.append(net(tube([p + d * 2.4 * math.cos(a) + e * sy * wl * (.42 + .24 * math.sin(a)) + A3(sx * ep * np.interp(.42 + .24 * math.sin(a), [0, .44, .80, 1], [1.05, .90, .46, .06]), 0, 0) for a in np.linspace(.3, 2.8, 7)], [.03, .12, .15, .16, .15, .12, .03], 4, M["fil_o"]), 0))
    # Soie : talon de pierre, ligature, bague d'os, points de corail
    z1 = -8.0 if manche else 1.5
    L.append(poutre([(0, 0, z0 + 2.5), (0, 0, z0 - 3), (0, 0, z1)], [2.6, 1.9, 1.5], [1.7, 1.5, 1.35], "obsid", (1, 0, 0), 3, 8, 5, 20))
    q = np.linspace(z1 + 1.0, z0 - 2.0, int((z0 - 3 - z1) * 4.5))
    a = q * TAU / 1.7
    L.append(net(tube(np.stack([np.cos(a) * 1.75, np.sin(a) * 2.0, q], 1), .52, 5, M["cordec" if i % 2 else "cordeb"]), 26))
    L.append(net(lathe([(1.9, z1 - .9), (2.5, z1 - .5), (2.6, z1 + .3), (2.2, z1 + 1.0)], 10, M["os_"], "bague"), 20))
    L.append(net(H.blob((0, 0, z1 - 1.5), (1.25, 1.25, 1.5), "nacre_n", sub=1), 20))
    for s in (1, -1):
        L += [net(x, 22) for x in cabochon((s * 1.75, 0, z0 - .6), 1.25, 1.6, "os_", None, (s, 0, 0), .5, 10)]
        for n_ in range(i + 1):
            L.append(net(H.blob((s * 2.15, ((n_ % 2) - .5) * (.0 if i == 0 else 1.0), z0 - .6 + (n_ - i / 2) * .62), (.28, .28, .28), "lueur_c", sub=1), 0))
    for n_, l_ in enumerate((9.5, 6.5)):                                            # deux brins qui trainent
        L.append(net(tube(spline([(0, 0, z1 - 1.6), (.4 - n_, 1.2 * (1 - 2 * n_), z1 - 2 - l_ * .5), (.8 - n_ * 1.4, .6, z1 - 2 - l_)], 7), [.30, .34, .34, .32, .30, .30, .10], 4, M["cordec"]), 24))
        L.append(net(H.blob((.8 - n_ * 1.4, .6, z1 - 2 - l_), (.62, .62, .8), "nacre_n" if n_ else "os_", sub=1), 22))
    # Poussiere d'obsidienne autour de la pointe
    C_ = S[g.integers(8, 56, 7)] + np.stack([g.uniform(-2.5, 2.5, 7), np.sign(g.normal(size=7)) * g.uniform(w * .85, w * 1.35, 7), g.uniform(-4, 4, 7)], 1)
    L.append(grains(C_, g.uniform(.30, .75, 7), "obsid2", i))
    return L


def arme_seule():
    L = []
    for i in range(5):
        L += bouge(soeur(i, i == 0), (0, (i - 2) * 24, 0))
    return L


def vues_arme(c, h):
    return [("a", 0, 0, 330, (1300, 900), c), ("b", -48, 14, 330, (1000, 900), c), ("c", 0, 4, 120, (900, 1000), (0, -36, 40))]


def soeurs(o, k):
    """Une dans la main, une contre l'avant-bras gauche, trois en eventail derriere le dos."""
    L = incline(soeur(0, True), vers_main(unit(A3(-.42, -.62, .50))) * .9 + A3(0, 0, .55))
    o += [to_hand(q, -1) for q in L]
    d = unit(k.c - k.b)
    n = unit(np.cross(d, (0, 0, 1)))
    ex = unit(A3(.75, .45, .55) - d * (A3(.75, .45, .55) @ d))
    o += tags(pose_axe(soeur(4), k.b + d * -2.0 + ex * 10.5, unit(d + ex * .16), (.45, -1, .2), .92), "lowerarm_l")
    for i, c, z, x in ((1, (-21, 23, 139), (-.62, .10, .80), (.15, -1, .1)), (2, (22, 24, 141), (.80, .12, .62), (-.2, -1, .05)), (3, (-15, 27, 108), (-.78, .22, -.66), (.1, -1, -.15))):
        o += tags(pose_axe(soeur(i), c, z, x, .98), "chest")


# ------------------------------------------------------------------ La tete
def coiffure(v):
    """Longs cheveux ondules : raie a gauche, une vague sur l'epaule gauche, le reste dans le dos, trois tresses fines et un peigne d'os."""
    g = np.random.default_rng(11)
    T = [tag(crane_cheveux(v, NOIR * 1.1, 6.9, 2.4, -7.4, .75, 1.6, 7.0, faces=2600, gonfle=.9, pointe_=.5), "head")]
    z = lambda h: E0[2] - h
    c0, c1 = NOIR * 1.5, A3(.120, .060, .046)

    def m(az, p, fin, w, amp=1.0, **kw):
        cc = c0 * g.uniform(.7, 1.45)
        P = tombee(v, az, p, fin, 1.7, **{a: kw.pop(a) for a in ("l0", "l1", "large", "recul", "haut") if a in kw})
        T.append(meche_o(P, w * g.uniform(.85, 1.2), cc, cc + (c1 - cc) * g.uniform(.3, 1.0), amp * g.uniform(.8, 1.25), g.uniform(21.0, 27.0), kw.pop("ph", 0) + g.uniform(-.7, .7), larg=(.40, .95, 1.0, 1.05, 1.1, 1.05, .85, .55, .04), ep=.50, vrille=g.uniform(-.7, .7), **kw))
    # Dos : trois couches, bouts a des hauteurs differentes
    for lay, (n, l0, l1, L0, L1, w) in enumerate(((9, .4, 2.2, 45, 54, 3.0), (10, 1.0, 3.6, 38, 50, 2.7), (8, 1.8, 4.8, 28, 44, 2.2))):
        for i in range(n):
            f = (i + .5 * (lay % 2) + .5) / (n + .5 * (lay % 2)) * 2 - 1
            az = 180 + f * (80 - 6 * lay)
            s = math.sin(math.radians(az))
            l = g.uniform(L0, L1) - 10 * abs(f) ** 2
            y = 15.4 - 4.5 * abs(f) ** 2 + 1.9 * lay
            m(az, .35 + .55 * (1 - abs(f)) + g.uniform(-.08, .08), (s * (12.5 + 2.5 * lay) + g.uniform(-1.5, 1.5), y, z(l)), w, 1.9, l0=l0, l1=l1, ph=f * 2.4 + lay * 1.3, large=1.9, recul=1.6, n=19)
    for i in range(9):                                                                # petites meches de la raie : pas de casque lisse au-dessus du front
        s = 1 if i % 2 else -1
        a = 26 + 15 * (i // 2) + g.uniform(-4, 4)
        q = sur_crane(v, v.nu, [(.17 + .03 * s, -.74 + .09 * (i // 2), .95), (.12 + s * .42, -.66 + .10 * (i // 2), .72), (s * math.sin(math.radians(a + 34)), -math.cos(math.radians(a + 34)), .30), (s * math.sin(math.radians(a + 60)), -math.cos(math.radians(a + 60)), -.02)], .5, 1.5 + .12 * i, n=9)
        T.append(meche_o(q, g.uniform(1.0, 1.7), c0 * g.uniform(.9, 1.7), c0 * g.uniform(1.6, 2.4), .35, 13, i, 10, (.35, .9, 1.05, .95, .55, .05), .50, .3 * s))
    # Cote gauche : la vague qui passe devant l'epaule
    for i, (az, p, x, y, l, w) in enumerate(((54, .02, 11.4, -14.2, 34, 1.7), (62, .08, 12.6, -13.6, 41, 2.0), (72, .16, 14.2, -11.8, 44, 2.1), (84, .24, 15.8, -9.0, 38, 2.1), (76, .10, 12.4, -15.6, 29, 1.6))):
        m(az, p, (x, y, z(l)), w, 1.8, l0=.6 + .3 * i, l1=2.6 + .5 * i, ph=i * .8, large=1.8, n=20)
    # Cote droit : ramene derriere l'oreille
    for i, (az, p, l, w) in enumerate(((-72, .02, 34, 2.1), (-84, .10, 40, 2.4), (-96, .22, 43, 2.5), (-106, .32, 37, 2.3))):
        P = np.vstack([sur_crane(v, v.nu, [(.17, -.60 + p, 1.0), (-.42, -.62 + p * .8, .72), (-.86, -.30 + p * .5, .42), (-.98, .22 + p * .3, .10), (-.80, .62, -.36)], .5 + .2 * i, 1.3 + .2 * i, n=8), [(-10.6 - .5 * i, 7.6 + .6 * i, z(15)), (-13.0 - i, 11.6 + i, z(l * .66)), (-11.5 + 1.5 * i, 14.5 + .5 * i, z(l))]])
        cc = c0 * g.uniform(.8, 1.4)
        T.append(meche_o(P, w, cc, cc + (c1 - cc) * .8, 1.6, 23.0, i * .9, 19, (.40, .95, 1.0, 1.05, 1.1, 1.05, .85, .55, .04), .52, .5 - .3 * i))
    # Petites meches qui s'echappent du front et de la nuque
    for az, p, fin, w in ((26, -.02, (6.6, -13.0, z(5.5)), .55), (40, -.02, (9.0, -12.2, z(11.5)), .60), (-40, -.02, (-9.6, -8.8, z(10.5)), .42)):
        q = sur_crane(v, v.nu, [(.17, -.72, .92), (math.sin(math.radians(az)) * .8, -math.cos(math.radians(az)), .62), (math.sin(math.radians(az * 1.35)), -math.cos(math.radians(az * 1.35)), .16)], .6, 1.7, n=5)
        T.append(meche_o(np.vstack([q, [(q[-1] + A3(*fin)) / 2 + (np.sign(az) * .9, -.4, 0), fin]]), w, c0 * 1.2, c1, .55, 7.0, az, 12, (.6, 1, 1, .7, .04)))
    from h_thessaly import natte_
    for (x, y), l, ph in (((8.6, -7.6), 27, 0), ((10.8, -4.2), 33, 1.4)):            # tresses fines, perles d'os et de corail
        q = sur_crane(v, v.nu, [(.25, -.30 + .2 * ph, 1.0), (.72, -.42 + .2 * ph, .60), (.99, -.36 + .25 * ph, .10)], 1.6, 2.2, n=5)
        P = np.vstack([q, [(x + 1.0, y - .6, z(9)), (x + 3.4, y - 5.0, z(18)), (x + 2.6, y - 8.0, z(l))]])
        n_, S_, D_ = natte_(P, .62, NOIR * 2.0, A3(.16, .08, .055), None, "hair", 6, 0, .7, int(l))
        T.append(n_)
        for q_, m_ in ((.62, "os_"), (.80, "cordec"), (.96, "nacre_n")):
            i = int(q_ * (len(S_) - 1))
            T.append(tag(net(tube([S_[i] - D_[i] * .75, S_[i] + D_[i] * .75], [.95, .95], 8, M[m_]), 22), "hair"))
    # Peigne d'os et d'obsidienne au-dessus de l'oreille droite
    p = sur_crane(v, v.nu, [(-.90, -.06, .52)] * 2, 2.0, 2.0, n=2)[0]
    d = unit(p - (E0 + CR))
    h = unit(A3(-.25, .35, 1) - d * (A3(-.25, .35, 1) @ d))
    e = np.cross(d, h)
    L = [poutre([p + e * x + h * (1.2 - .035 * x * x) for x in (-3.6, -1.8, 0, 1.8, 3.6)], [.9, 1.25, 1.4, 1.25, .9], [.42], "os_", tuple(d), 4, 8, 7, 20)]
    for i in range(5):                                                                # cinq dents, cinq feuilles
        x = (i - 2) * 1.55
        L.append(net(petale(p + e * x + h * (1.9 - .035 * x * x), unit(h + e * (i - 2) * .20 + d * .15), d, 4.6 - .5 * abs(i - 2), .95, "lueur_n" if i == 2 else "obsid", None, .10, .34, .10, 7, 5), 20))
        L.append(net(H.blob(tuple(p + e * x + h * (.9 - .035 * x * x) + d * .5), (.34, .34, .34), "cordec", sub=1), 20))
    T += tags(L, "head")
    return T


def tete(k):
    sk = A3(*TEINT)
    b = lambda P, w=.13, al=.92, sy=True: (P, [w] * len(P), ENCRE, al, sy)
    menton = [b([(0, -8.75), (0, -11.2)], .13, .92, False), b([(.62, -8.85), (.62, -10.9)], .10), b([(1.22, -9.0), (1.22, -10.4)], .08),
              *[b([(x, -11.4), (x + .32, -10.9), (x + .64, -11.4)], .07) for x in (.02, .72)], b([(1.85, -8.95), (1.86, -8.96)], .13), b([(2.45, -8.65), (2.46, -8.66)], .11), b([(2.95, -8.15), (2.96, -8.16)], .09)]
    v, T = tete4(k, TEINT, dict(nez=(0, .75, .45), base_nez=(0, .25, .25), aile=(1.05, -.20, .10), racine=(.35, .85, -.25), arcade=(.10, .35, .20), pommette=(.45, -.60, .30), joue=(.95, -.75, .15), bouche=(.25, -.10, .0), levre=(0, -1.15, .0), menton=(0, -.05, .35), menton2=(.05, -.05, .30), angle=(-.15, -.35, .55), tempe=(.20, 0, .10), front=(0, -.35, .30), coin_ext=(.20, .0, .28), coin_int=(.05, 0, -.03), nuque=(0, .3, 0)), 11000, 1.02,
                 iris=(.130, .058, .020), sourcil=tuple(NOIR), levres=(.400, .125, .095), cils=True, fronce=.10, epais=1.25, fard=(.260, .060, .045), trait_=1.30, regard=(-.06, .02),
                 sourcils=[(1.15, 2.15), (2.5, 2.75), (4.2, 3.10), (5.6, 2.80), (6.6, 2.05)],
                 marques=menton + [([(4.9, 3.75), (4.92, 3.75)], [.14, .14], ENCRE, .9, True), ([(5.7, 3.35), (5.72, 3.35)], [.11, .11], ENCRE, .9, True), ([(6.4, 2.75), (6.42, 2.75)], [.09, .09], ENCRE, .9, True),
                                   ([(2.2, -4.9), (3.05, -5.9), (3.35, -7.0)], [.02, .07, .02], tuple(sk * .5), .40, True)], taches=26)
    for q in T:
        if q.name.startswith("cou"):
            apply_mod(q, "DECIMATE", ratio=.6)
    T += coiffure(v)
    # Boucles d'oreilles : anneau d'os, eclat d'obsidienne
    for s in (1, -1):
        p = e0(s * 8.0, 2.0, -3.6)
        T += tags([anneau_(p - (0, 0, 1.5), (0, 1, 0), (0, 0, 1), 1.55, .30, "os_", 17, 5), net(pointe([p - (0, 0, 2.7), p - (0, 0, 4.4), p - (0, 0, 7.6)], .72, .04, "obsid2", 6, 5, ((1, 0, 0), .55), [.5, 1, .04]), 14), net(H.blob(tuple(p - (0, 0, 2.6)), (.45, .45, .45), "lueur_n", sub=1), 0)], "head")
    log("tete")
    return v, T


# ------------------------------------------------------------------ Tatouages
def encre_bras(genre):
    def dessin(t):
        L = {"haut_l": [(-13, -12.2, "plein", 1), (-11.8, -8.6, "dents", 8), (-8.3, -7.7, "plein", 1), (-7.3, -2.2, "lames", 9), (-1.8, -1.2, "plein", 1), (-.8, 2.6, "losange", 6), (3.0, 3.6, "plein", 1), (4.0, 7.2, "dents_", 8), (7.6, 9.6, "chevron", 9)],
             "bas_l": [(10.4, 11.2, "plein", 1), (6.6, 10.0, "dents", 8), (5.6, 6.2, "plein", 1), (1.0, 5.2, "grille", 6), (.0, .6, "plein", 1), (-4.0, -.4, "losange", 6), (-5.0, -4.4, "plein", 1), (-8.4, -5.4, "dents_", 8)],
             "bas_r": [(4.4, 5.2, "plein", 1), (1.2, 4.0, "dents", 8), (.2, .8, "plein", 1), (-1.6, -.2, "traits", 16)],
             "haut_r": [(-9.4, -8.6, "plein", 1), (-8.2, -4.4, "lames", 9), (-4.0, -3.2, "plein", 1), (-2.8, .0, "dents_", 8)]}[genre]
        A = np.zeros_like(t.A)
        for z0, z1, ge, n in L:
            A = np.maximum(A, frise(t, z0, z1, ge, n))
        t.pose(ENCRE, A * .90)
    return dessin


# ------------------------------------------------------------------ Le champion
def manteau_tapa(o, k):
    """Manteau court d'ecorce battue, raide, ouvert devant ; ourlet en pointes, cinq feuilles imprimees dans le dos."""
    tv, D = k.vt, k.T
    pointes = lambda u: -2.6 * np.abs(((u * 9) % 1) * 2 - 1) + 1.0 + 3.6 * np.cos((u * 2 - 1) * PI)
    q, G = veste_(tv, D, "tapa", "tapa_f", "corail_f", 147.5, 94.0, lambda w: .66 + .34 * w ** .8, 1.6, lambda w: .8 + 7.5 * w ** 1.7, 7, .8, pointes, bord=1.5, ep=.75, fil=(.9, .45), nu=76, nv=20, seed=4)
    suit(q, 103, 92, .30)
    o.append(q)
    centre_sur("tapa", "cinq", G, .5, .40, 27.0, (.095, .036, .022), force=.92)
    o += [suit(x, 103, 92, .30) for x in cousu(G, .27, .72, 4.6, 4.2, 1.1, "tapa_p", None, "carre", .12, (0, -1, 118), points="fil") + cousu(G, .70, .60, 3.6, 4.4, 1.1, "corail_f", None, "carre", -.10, (0, -1, 118), points="fil")]
    for u_ in (.24, .5, .76):                                                        # coutures des laizes
        P = bil(G, np.full((1, 20), u_), np.linspace(.04, .95, 20)[None])[0]
        P = P + unit((P - (0, -1, 0)) * (1, 1, 0)) * .85
        if u_ == .5:
            continue
        o.append(suit(tirets(P, lambda p: (p - (0, -1.0, p[2])) * (1, 1, 0), "fil", 2.0, 1.2, .18), 103, 92, .30))
    # Col plat de tapa sombre, ouvert devant
    n, m = 9, 61
    U = np.linspace(.135, .865, m)[None]
    W = np.linspace(0, 1, n)[:, None]
    P = pelerine(U, 1.0 + (11.0 + 2.6 * np.cos(TAU * U)) * W, 1.7, 1.0)               # plus court dans la nuque : il reste sous les cheveux
    o.append(tag(coque(np.stack(np.broadcast_arrays(*P), 2), "tapa_p", "cordec", (0, 0, 128), .7, .9, .25, .18, -.2, 56, 8, False, (1, 1, 1, 1), True, doublure="corail_f", angle=28), "chest"))
    # Emmanchures larges et raides, a bord en dents
    for c_, T0 in (("l", .60), ("r", .52)):
        k.membre(fourreau(k.b, k.a, (T0, 1.26), ([T0, .74, .88, 1.0, 1.12, 1.26], [11.4, 9.8, 8.8, 8.2, 7.2, 4.6]), "tapa", "tapa_f", 5, .7, 16, 40, .7, 1.2, (1, 0), ((T0 + .10, .08, 40, .4),), seed=5, dos=True, nv=12), "auto", c_)


def champion70():
    reset()
    rig("Quinn")
    axes_main()
    taches()
    motif_frises("tapa1", [(.02, .05, "plein", 1, 1), (.07, .20, "dents", 7, 1), (.22, .24, "plein", 1, 1), (.28, .44, "losange", 5, .9), (.48, .50, "plein", 1, 1), (.52, .65, "dents_", 7, 1), (.67, .70, "plein", 1, 1), (.74, .94, "chevron", 7, .75)])
    motif_frises("tapa2", [(.05, .45, "dents", 4, 1), (.55, .95, "dents_", 4, 1)], 512)
    motif_frises("vagues_c", [(.10, .35, "chevron", 6, .8), (.60, .72, "traits", 18, .7)], 512)
    tissage()
    dessin("cinq", [([(math.sin(a) * .16, math.cos(a) * .16), (math.sin(a) * .5, math.cos(a) * .5), (math.sin(a) * .90, math.cos(a) * .90)], [.03, .135, .004], 1) for a in np.arange(5) * TAU / 5] + [([(math.sin(a) * .26, math.cos(a) * .26), (math.sin(a) * .78, math.cos(a) * .78)], [.018, .006], -1) for a in np.arange(5) * TAU / 5]
           + [([(math.sin(a) * .52, math.cos(a) * .52), (math.sin(a) * .70, math.cos(a) * .70)], [.028, .028], 1) for a in np.arange(5) * TAU / 5 + PI / 5], plein=[([(math.sin(a) * .11, math.cos(a) * .11) for a in np.arange(10) * TAU / 10], 1)])
    mats3(tapa=S_((.480, .315, .165), lo=.55, hi=1.45), tapa_p=S_((.300, .165, .075), lo=.55, hi=1.5), tapa_f=S_((.085, .040, .026)), corail=S_((.600, .105, .062), lo=.45, hi=1.55), corail_f=S_((.280, .040, .030), lo=.5, hi=1.6), bandeau=S_((.330, .200, .095)), fil=S_((.640, .500, .320)),
          cuir_o=CUIR_((.130, .062, .034)), eclat=GLOW_((1, 1, 1)))
    matieres_()
    brode("tapa", "tapa1", 21.0, (.120, .050, .028), None, .0, .85)
    brode("tapa", "taches", 34.0, (.72, .60, .48), None, .0, .55, ton=True)
    brode("tapa_p", "tapa2", 7.0, (.080, .034, .022), None, .0, .85)
    brode("corail", "vagues_c", 24.0, (.400, .048, .034), None, .0, .75)
    brode("corail", "taches", 30.0, (.66, .52, .55), None, .0, .60, ton=True)
    brode("corail_f", "tapa2", 8.0, (.520, .110, .070), None, .0, .75)
    brode("corail_f", "taches", 18.0, (1.5, 1.5, 1.4), None, .0, .5, ton=True)
    brode("bandeau", "tissage", 7.0, (.150, .078, .036), None, .0, .8)
    M["crin"].diffuse_color = (.08, .06, .06, 1)
    bd.PLANS.clear()
    o = []
    k = Chair(o, "femme", {"chest": .98, "clav": 1.04, "spine": .96, "neck": 1.04, "upper": 1.06, "fore": 1.05, "mi": 1.02, "thigh": 1.02, "shin": 1.02})
    carrure(k, 4.0, 1.12)
    log("E0", E0)
    v, T = tete(k)
    tv, D = k.vt, k.T
    o.append(chair_(k, TRONC, lambda p: p[:, 2] > 96, TEINT, "buste", .55))
    # Brassiere : bande tissee, rangs de cordes, deux cordes qui montent a la nuque
    haut = lambda a: 137.6 + 1.6 * np.cos(a * 2) - 1.2 * np.exp(-(a / .35) ** 2)
    bas = lambda a: 115.5 - 1.0 * np.cos(a)
    corsage(k, D, haut, bas, "bandeau", None, .55, .5, 0, .2, None, .4, lisse=1.6, m=72)
    for i in range(8):
        z = 137.4 - 2.75 * i
        o += anneau_corde(tv, D, z, 1.32 if i in (0, 7) else 1.18, "cordec" if i in (1, 4, 5) else "cordeb", 1.30, .4, 1.57, (-1.1, -1.1, -.7, -.2, .3, .2, 0, 0)[i], 2, 11, 60, 5, "chest")
    for s in (1, -1):                                                                # croisillon de cordes devant
        P = [tv.onto(D, [(s * x, 0, z)], (0, -1, 0), 2.3)[0] for x, z in ((1.6, 128.6), (4.4, 133.0), (7.6, 137.6))]        # du medaillon vers l'epaule
        o += tags([net(q, 0) for q in corde(P, .72, "cordec", None, 20, 2, 5)], "chest")
        P = [tv.onto(D, [(s * 8.6, 0, z)], (0, -1, 0), 1.0)[0] for z in (137.6, 141.5, 145.5)]
        o += tags([net(q, 0) for q in corde([*P, (s * 7.4, -4.6, 151.8), (s * 6.6, 1.8, 155.0), (s * 3.0, 6.3, 155.4), (0, 7.0, 155.0)], .62, "cordeb", None, 36, 2, 4)], "auto")
    p = tv.onto(D, [(0, 0, 127.6)], (0, -1, 0), 2.7)[0]
    o += tags([net(q, 20) for q in cabochon(tuple(p), 3.0, 3.0, "nacre_n", "os_", (0, -1, .1), 1.0, 18, .6)] + [net(q, 0) for q in cabochon(tuple(p + (0, -.95, 0)), .95, 1.9, "lueur_n", "obsid", (0, -1, .1), .6, 10, .35)], "chest")
    collier(o, tv, D)
    ceinture_(o, k)
    # Bras tatoues
    for s in (1, -1):
        for zone, a, b, n in ((BRAS, k.b, k.a, "haut"), (AVANT, k.c, k.b, "bas")):
            q = chairm_(k, zone, lambda p, s=s: p[:, 0] * s > 0, TEINT, "auto", .7, nom="bras")
            c_ = "l" if s > 0 else "r"
            o.append(tatoue(q, a * (s, 1, 1), b * (s, 1, 1), n + "_" + c_, encre_bras(n + "_" + c_), tour=2.4 * s))
    o += [main_(k, s, "chair", TEINT, ratio=.55) for s in (1, -1)]
    bracelets(o, k)
    manteau_tapa(o, k)
    jambes_(o, k)
    soeurs(o, k)
    log("corps")
    return o, T


def collier(o, tv, D):
    """Trois rangs au cou : corde, perles d'os et de nacre, eclat d'obsidienne."""
    f = lambda a, r, z, dz: A3(math.sin(a) * r, .6 - math.cos(a) * r * 1.02, z - dz * (.5 + .5 * math.cos(a)) ** 1.6)
    P = np.array([f(a, 7.7, 154.0, 3.4) for a in np.linspace(-PI, PI, 33)])
    o += tags([net(q, 0) for q in corde(P, .55, "cordec", None, 56, 2, 5)], "neck")
    for i, a in enumerate(np.linspace(-1.75, 1.75, 23)):
        p = f(a, 8.4, 152.6, 6.4) + (0, -.5, 0)
        o.append(tag(net(H.blob(tuple(p), (.62, .62, .62) if i % 3 else (.55, .55, .95), ("os_", "nacre_n", "obsid")[i % 3], sub=1), 22), "chest"))
    p = f(0, 8.4, 152.6, 6.4) + (0, -.9, -1.0)
    o += tags(pose_axe([net(petale((0, 0, 0), (0, 0, 1), (1, 0, 0), 6.4, 1.7, "obsid", None, .05, .5, .0, 9, 7), 14), net(H.blob((0, 0, .2), (.8, .9, .7), "os_", sub=1), 22), net(tube([(.55, 0, 1.2), (.62, 0, 4.6)], [.20, .05], 4, M["lueur_n"]), 0)], p, (0, .05, -1), (0, -1, 0)), "chest")


def ceinture_(o, k):
    """Paréo court noue a droite, trois grosses cordes, boucle de coquillage, bouts qui pendent."""
    tv, D = k.vt, k.T
    ond = lambda P: .30 * np.clip((99 - P[:, 2]) / 40, 0, 1) ** 1.3

    def f(u, w):                                                                     # pan drape de la hanche droite vers la gauche
        a = -1.15 + (TAU * .93) * u
        r = 16.8 + 5.4 * w ** .8 + 1.7 * pli(a * 8 + 3.4 * w + 1.4 * np.sin(a * 2)) * (.25 + .75 * w) + .5 * pli(a * 17 - 2 * w) * w
        z = 101.5 - (17 + 9.0 * np.sin(a * .5 + 1.9) ** 2 + 1.2 * np.sin(a * 3)) * w
        return np.sin(a) * r * 1.02, -1.6 - np.cos(a) * r * .88, z
    o.append(pan(f, "corail_f", "tapa_f", 16, 81, .55, 1.0, (0, -1.6, 90), "skirt", ond, (0, 1, 1, 1), "tapa_f", (.7, .4), 62, 12))
    for z, r, m_, of in ((101.6, 1.25, "cordeb", 3.2), (98.9, 1.35, "cordec", 4.0), (96.0, 1.25, "cordeb", 4.7)):
        o += anneau_corde(tv, D, z, r, m_, of, .8, .6, 0, 0, None, 84, 6, "pelvis")
    p = tv.onto(D, [(-7.6, 0, 98.8)], unit((-.35, -1, 0)), 4.6)[0]
    n = unit(A3(-.40, -1, .05))
    s = unit(np.cross((0, 0, 1), n))
    L = []
    for i in range(9):                                                               # coquille en eventail
        a = (i - 4) * .30
        d = A3(0, 0, 1) * math.cos(a) + s * math.sin(a)
        L.append(net(petale(p - (0, 0, 2.2), unit(d + n * .10), n, 6.0 - .16 * abs(i - 4) ** 1.5, 1.05, "nacre_n" if i % 2 else "os_", None, -.10, .45, .25, 7, 5, pointu=0), 20))
    L += [net(x, 20) for x in cabochon(tuple(p - (0, 0, 2.2) + n * .7), 1.5, 1.2, "lueur_n", "os_", tuple(n), .6, 12, .5)]
    o += tags(L, "pelvis")
    for i, (dx, l, m_) in enumerate(((-2.6, 27, "cordeb"), (-.6, 34, "cordec"), (1.4, 22, "cordeb"))):
        a = p + s * dx - (0, 0, 3.2)
        P = [a, a + n * 1.6 - (0, 0, l * .35), a + n * 2.6 + s * dx * .3 - (0, 0, l * .7), a + n * 2.4 + s * dx * .5 - (0, 0, l)]
        o += tags([net(q, 0) for q in corde(P, .62, m_, None, 34, 2, 5)], "skirt", ond)
        e = A3(*P[-1])
        o += tags(gland(e + (0, 0, .6), 5.2, m_, "nacre_n", 1.0), "skirt", .30)
        for q in (.42, .72) if i != 1 else (.55,):
            c = spline(np.array(P, float), 30)[int(q * 29)]
            o.append(tag(net(H.blob(tuple(c), (1.0, 1.0, .85), "os_" if i else "obsid", sub=1), 22), "skirt", ond))


def bracelets(o, k):
    """Avant-bras droit gaine de corde tressee ; poignet gauche : trois anneaux."""
    TH = np.linspace(0, TAU, 25)
    for i in range(6):
        t = .16 + .075 * i
        P = np.array([sur_bras(k, t + .010 * math.sin(a * 3 + i * PI), a, 0)[0] for a in TH])
        G = enroule(k.vb, k.A, k.c, k.b, TH[None], np.full((1, 25), t), .55, 18, 0)[0]
        G[-1] = G[0]
        for q in corde(G, .78, "cordec" if i in (1, 4) else "cordeb", None, 38, 2, 4):
            k.membre(net(q, 0), "lowerarm_l", "r")
    for t, r, m_ in ((.10, .50, "os_"), (.16, .42, "cordec"), (.21, .50, "obsid")):
        G = enroule(k.vb, k.A, k.c, k.b, TH[None], np.full((1, 25), t), .7, 18, 0)[0]
        G[-1] = G[0]
        k.membre(net(tube(G, r, 6, M[m_]), 24), "lowerarm_l", "l")
    G = enroule(k.vb, k.A, k.b, k.a, TH[None], np.full((1, 25), .40), .5, 18, 0)[0]       # brassard de corde au bras droit
    G[-1] = G[0]
    for q in corde(G, .60, "cordec", None, 40, 2, 5):
        k.membre(net(q, 0), "auto", "r")


def jambes_(o, k):
    """Pantalon ample serre sous le mollet, pieces cousues ; pieds nus dans des sandales de corde."""
    o.append(bassin(k, "corail", 88, 103.5, 1.3, .3, .25))
    jb, a, b = pantalon(k, "corail", 13, ([0, .05, .14, .32, .55, .80, 1], [4.6, 7.0, 9.8, 11.0, 11.0, 10.4, 9.2]), 7, 1.5, ((.10, .09, 20, 1.1), (.86, .10, 18, .5)), 3, m=46, nv=22, n=26)
    fixe(jb)
    for a_ in (1.57, PI + .25):                                                       # coutures du cote et de derriere
        k.membre(couture_sur(jb, a, b, a_, .10, .95, pas=2.3, l=1.4, w=.18), "auto")
    pieces_jambe(k, jb, [(-.25, 53, 5.6, 6.4, "tapa_p", None, "carre", .10, "l"), (2.75, 66, 4.6, 5.4, "corail_f", None, "carre", -.12, "l"), (.15, 38, 4.4, 5.0, "corail_f", None, "carre", -.10, "r"), (PI - .35, 44, 4.8, 5.6, "tapa_p", None, "carre", .10, "r")], a, b)
    k.membre(jb)
    # Pieds
    o.append(chair_(k, PIED + TIBIA, lambda p: p[:, 2] < 27, TEINT, "pieds", .30))
    vj = k.vj
    k.membre(tailler(plaque(vj, k.L, .1, 1.3, np.maximum(vj.Z - 1.7, .02 - vj.Z), "cuir_o", 1300, .3), 3.0, .6), "foot_l")
    k.membre(tailler(plaque(vj, k.L, .45, 1.5, np.maximum(np.abs(vj.Z - 1.5) - .55, .02 - vj.Z), "cordeb", 1100, .3), 3.0, .3), "foot_l")
    for y0, w_ in ((-13.6, 1.0), (-9.4, 1.1), (-5.2, 1.0)):
        k.membre(tailler(plaque(vj, k.L, .10, .95, np.maximum(np.abs(vj.Y - y0 + .35 * vj.Z - .25 * (vj.X - 14)) - w_, 1.5 - vj.Z), "cuir_o" if w_ > 1 else "bandeau", 520, .3), 2.4, .5), "foot_l")
    TH = np.linspace(0, TAU, 25)
    for i, z in enumerate((9.8, 11.8, 13.8)):                                        # corde aux chevilles
        G = enroule(vj, k.L, k.p, k.g, TH[None], (z + .5 * np.sin(TH + i) - k.p[2])[None] / (k.g[2] - k.p[2]), .6, 16, 0)[0]
        G[-1] = G[0]
        for q in corde(G, .84, "cordec" if i == 1 else "cordeb", None, 36, 2, 4):
            k.membre(net(q, 0), "calf_l")


if __name__ == "__main__":
    principal2(globals())
