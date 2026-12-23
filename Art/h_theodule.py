"""Theodule, le Scaphandrier : une cloche de cuivre vert-de-gris eclairee de l'interieur, un harpon a treuil sur l'avant-bras (voir CHAMPIONS_60.md, numero 71).

Lancer : pool.ps1 -Max 2 'h_theodule:croquis71' | 'h_theodule:champion71' | 'h_theodule:arme71'
Les outils du debut (dans, hublot, boulons, tuyau, etoile_mer...) servent aussi a mes quatre autres champions.
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from h_hilda import *
import h_hilda as HH
from h_nerys import cadre_, couronne, disque, tourne
from h_ormond import algue, balane, corail
from h_regnault import roue
from h_tobrek import patine

brancher(sys.modules[__name__])
armes.coque = bd.coque

H_ = A3(0, -1.5, 169.0)                                                        # centre du casque
COR, CORC = A3(.300, .085, .120), A3(.760, .400, .380)


# ------------------------------------------------------------------ Outils
def dans(L, c, n, haut=(0, 0, 1), s=1.0):
    """Pose des pieces modelees a plat (z = normale, y = haut) en c."""
    return tourne(L, c, cadre_(n, haut), s)


def ferme_(prof, seg, mat, angle=20, nom="tour"):
    """Anneau tourne a profil ferme, normales vers l'exterieur."""
    o = lathe([*prof, prof[0]], seg, M[mat], nom, cap=False)
    bpy_normales(o)
    return net(o, angle)


def plein(prof, seg, mat, angle=20, nom="plein"):
    o = lathe(prof, seg, M[mat], nom)
    bpy_normales(o)
    return net(o, angle)


def boulons(n, r, z, e, mat, a0=0.0, sub=1):
    return [net(H.blob((math.cos(a0 + i * TAU / n) * r, math.sin(a0 + i * TAU / n) * r, z), (e, e, e * .9), mat, sub=sub), 18) for i in range(n)]


def hublot(r, verre="hublot", serti="laiton", socle="cuiv", n=8, seg=28, bombe=.8, large=1.0):
    """Hublot visse : bride, anneau epais, boulons, verre qui luit."""
    e = large
    L = [ferme_([(r * .96, -1.6), (r + 3.0 * e, -1.6), (r + 3.0 * e, .1), (r + 2.6 * e, .5), (r * .96, .5)], seg, socle, 24),
         ferme_([(r - .1, .0), (r + 1.7 * e, .0), (r + 1.7 * e, 1.9), (r + 1.2 * e, 2.6), (r + .3, 2.6), (r - .1, 2.1)], seg, serti, 24)]
    L.append(net(disque(r, .5, verre, seg, bombe), 0))
    setV(L[-1], getV(L[-1]) + (0, 0, .7))
    if n:
        L += boulons(n, r + 2.3 * e, .75, .62 * e, serti, .2)
    return L


def tuyau(P, r, mat="caout", bagues_="laiton", n=40, coupe=True, seed=1, seg=9, pas=2.4):
    """Tuyau annele ; le bout coupe s'ouvre en lambeaux."""
    S = spline(np.asarray(P, float), n)
    k = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(S, axis=0), axis=1))])
    m = int(k[-1] / pas) * 4
    q = np.linspace(0, k[-1], m)
    X_ = np.stack([np.interp(q, k, S[:, i]) for i in range(3)], 1)
    R = r * np.where(np.arange(m) % 4 < 2, 1.0, .82)
    L = [net(tube(X_, R, seg, M[mat]), 26)]
    d = unit(X_[-1] - X_[-3])
    if coupe:
        g = np.random.default_rng(seed)
        u = unit(np.cross(d, (.3, 1, .2)))
        w = np.cross(d, u)
        for i in range(6):
            a = i * TAU / 6
            e = u * math.cos(a) + w * math.sin(a)
            l = r * g.uniform(1.0, 2.6)
            L.append(poutre([X_[-1] + e * r * .75, X_[-1] + e * r * 1.1 + d * l * .5, X_[-1] + e * r * g.uniform(1.2, 2.0) + d * l], [r * .5, r * .42, r * .12], [r * .16, r * .14, r * .08], mat, tuple(e), 3, 6, 4, 18))
        L.append(net(tube([X_[-1] - d * .2, X_[-1] + d * .35], [r * .62, r * .60], 8, M["sombre"]), 20))
    if bagues_:
        for t in (.02, .5) if coupe else (.02, .98):
            i = int(t * (m - 1))
            i = min(max(i, 1), m - 2)
            e = unit(X_[i + 1] - X_[i - 1])
            L.append(net(tube([X_[i] - e * r * .8, X_[i] - e * r * .55, X_[i] + e * r * .55, X_[i] + e * r * .8], [r * 1.02, r * 1.28, r * 1.28, r * 1.02], 12, M[bagues_]), 20))
    return L


def etoile_mer(p, n, R, c, seed=1, bras=5):
    """Etoile de mer : cinq bras bombes qui epousent leur support, un bout releve."""
    g = np.random.default_rng(seed)
    e1, e2, n = cadre_(n, (.2, .1, 1))
    out = []
    c = np.asarray(c, float)
    for i in range(bras):
        a = i * TAU / bras + seed
        e_ = e1 * math.cos(a) + e2 * math.sin(a)
        f = e1 * math.cos(a + .35) + e2 * math.sin(a + .35)
        l = R * g.uniform(.88, 1.12)
        q = pointe([p + n * .5, p + n * .55 + e_ * l * .5, p - n * .1 + e_ * l * .75 + f * l * .25, p + n * g.uniform(-.8, .9) + e_ * l * .85 + f * l * .5], R * .30, .2, "crin", 8, 7, (tuple(n), .62), [1.05, .95, .66, .18], 24)
        V = getV(q)
        k = np.clip(np.linalg.norm(V - p, axis=1) / l, 0, 1)
        C = melange(np.tile(c, (len(V), 1)), c * 1.9 + .05, sstep(.1, .8, (V - p) @ n / (R * .2))) * (1 - .25 * k)[:, None]
        set_col(q, "peint", np.concatenate([np.clip(C, 0, 1), 0 * k[:, None]], 1).astype(np.float32))
        out.append(net(q, 22))
        for t in (.25, .5, .72):                                                  # rang de pustules claires
            b = H.blob(tuple(p + n * (R * .30 * (1 - t * .7) * .62 + .15) + e_ * l * t * .92 + f * l * .30 * t ** 2), (R * .06,) * 3, "crin", sub=1)
            set_col(b, "peint", np.tile((*np.clip(c * 2.6 + .1, 0, 1), 0), (len(b.data.vertices), 1)).astype(np.float32))
            out.append(net(b, 0))
    return out


def eponge(c, d, r, h, seed=1, n=4):
    """Eponges en cheminee."""
    g = np.random.default_rng(seed)
    out = []
    for i in range(n):
        p = np.asarray(c, float) + g.uniform(-1, 1, 3) * r * (1.4, 1.2, .3)
        k = g.uniform(.6, 1.15)
        q = plein([(r * .7 * k, -1), (r * .85 * k, h * .4 * k), (r * 1.05 * k, h * .9 * k), (r * .9 * k, h * k), (r * .55 * k, h * .95 * k), (r * .45 * k, h * .5 * k), (.02, h * .45 * k)], 8, "crin", 16)
        V = getV(q)
        C = melange(np.tile(A3(.180, .110, .200), (len(V), 1)), A3(.560, .400, .520), sstep(.2, 1, V[:, 2] / h)) * (1 - .7 * (np.hypot(V[:, 0], V[:, 1]) < r * .6 * k))[:, None]
        set_col(q, "peint", np.concatenate([C, 0 * C[:, :1]], 1).astype(np.float32))
        out += dans([q], p, unit(np.asarray(d, float) + g.uniform(-.35, .35, 3)), (0, 1, .1))
    return out


def tole(a, b, T, R, th, c0, mat, trim="laiton", ep=.9, bord=.8, haut=0.0, bas=0.0, arete=0.0, n=12, m=19, fil=(.6, .35), dos=True, creux=None, rel=.32):
    """Plaque cintree autour de l'axe a-b : R(t) rayon, th demi-ouverture, c0 angle du milieu, haut / bas = pointe en cm."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d, f, l = repere(a, b)
    L = np.linalg.norm(b - a)
    w, u = np.meshgrid(np.linspace(0, 1, n), np.linspace(-1, 1, m), indexing="ij")
    t1, t0 = T[1] + haut / L * (1 - np.abs(u) ** 1.4), T[0] - bas / L * (1 - np.abs(u) ** 1.4)
    t = t1 + (t0 - t1) * w
    r = np.interp(t, *R) + arete * np.exp(-(u / .20) ** 2)
    if creux:
        r = r + creux(u, w)
    G = a + (b - a) * t[..., None] + (f * np.cos(c0 + u * th)[..., None] + l * np.sin(c0 + u * th)[..., None]) * r[..., None]
    return coque(G, mat, trim, tuple((a + b) / 2 - f * math.cos(c0) * 4 - l * math.sin(c0) * 4), ep, bord, rel, .18, -.5, m, n, False, (1, 1, 1, 1), dos, fil=fil, angle=18)


# ------------------------------------------------------------------ Matieres
def matieres_theodule():
    mats3(toile=((.235, .180, .105), dict(soie=1)), toileb=((.115, .088, .058), dict(soie=1)), marine=((.040, .072, .098), dict(soie=1)), galon=((.300, .270, .190), dict(soie=1)),
          cuirg=((.100, .048, .026), dict(rough=.5, edge=1.7, scale=.07, ao=6, bump=.1, cavity=.9)), caout=((.040, .030, .032), dict(rough=.5, edge=1.8, scale=.06, ao=5, bump=.05, cavity=.95)))
    N = dict(genre=None)
    mk("cuiv", (.330, .125, .052), .40, .85, lo=.42, hi=1.9, edge=2.2, scale=.045, ao=7, bump=.10, cavity=.95, **N)
    patine("cuiv", .80, (.50, .78), .07)
    mk("verdi", (.070, .235, .195), .55, .45, lo=.45, hi=1.9, edge=2.0, scale=.055, ao=7, bump=.12, cavity=.95, **N)
    mk("laiton", (.470, .270, .080), .32, .95, lo=.45, hi=1.7, edge=1.9, scale=.05, ao=5, bump=.05, cavity=.9, **N)
    patine("laiton", .55, (.60, .85), .10)
    mk("plomb", (.082, .092, .118), .48, .75, lo=.5, hi=1.9, edge=2.0, scale=.06, ao=6, bump=.10, cavity=.95, **N)
    mk("acierh", (.235, .255, .305), .30, .95, lo=.45, hi=1.8, edge=2.1, scale=.05, ao=5, bump=.05, cavity=.9, **N)
    mk("os_", (.470, .440, .370), .6, .0, lo=.6, hi=1.4, edge=1.3, scale=.10, ao=4, bump=.10, cavity=.95, **N)
    mk("ombre", (.030, .020, .026), .7, 0, lo=.8, hi=1.2, edge=.4, scale=.05, ao=3, bump=.0, cavity=.5, **N)
    braise_("hublot", (1.0, .62, .13))
    braise_("eau", (.62, .30, .045))
    braise_("vif", (1.0, .90, .55))
    for n_, c_ in (("cuiv", (.44, .20, .10)), ("verdi", (.12, .33, .27)), ("laiton", (.60, .38, .14)), ("plomb", (.13, .15, .19)), ("acierh", (.36, .38, .44)), ("hublot", (1.0, .72, .22)), ("eau", (.75, .40, .08)), ("vif", (1, .92, .62))):
        M[n_].diffuse_color = (*c_, 1)
    M["crin"].diffuse_color = (.10, .08, .07, 1)


# ------------------------------------------------------------------ L'arme
def harpon():
    """Harpon a treuil. Repere : Z = avant-bras vers la main (poignet a l'origine), Y = dehors, X = cote de la manivelle."""
    armes.matieres()
    L = []
    # Brassard de cuivre et selle
    L.append(plein([(6.6, -24.5), (8.9, -24.5), (9.4, -23.4), (9.0, -22.4), (8.4, -14), (7.5, -5), (7.9, -4.2), (7.9, -2.4), (6.4, -2.2)], 22, "cuiv", 20))
    for z, r in ((-23.4, 9.9), (-13.5, 8.8), (-3.3, 8.3)):
        L.append(ferme_([(r - 1.0, z - 1.1), (r, z - .8), (r, z + .8), (r - 1.0, z + 1.1)], 22, "laiton", 20))
        L += [q for q in boulons(9, r + .1, z, .62, "laiton", .3)]
    L.append(poutre([(0, 9.2, -26), (0, 9.6, -12), (0, 9.4, 9)], [4.2, 4.4, 3.2], [2.0, 2.2, 1.6], "plomb", (0, 1, 0), 5, 10, 6, 20))
    L.append(poutre([(0, 12.0, -27), (0, 12.0, 17)], [2.3], [1.5], "acierh", (0, 1, 0), 6, 8, 2, 20))
    # Treuil : tambour de corde, deux joues, l'une dentee, l'autre avec sa lampe
    c = A3(0, 17.0, -15.0)
    q = [plein([(4.6, -5.0), (4.6, 5.0)], 14, "plomb", 20)]
    a = np.linspace(0, TAU * 7.4, 150)
    q.append(net(tube(np.stack([np.cos(a) * (5.6 + .35 * np.sin(a * .37)), np.sin(a) * (5.6 + .35 * np.sin(a * .37)), np.linspace(-4.3, 4.3, 150)], 1), .82, 5, M["corde"]), 24))
    q.append(ferme_([(3.0, 4.9), (9.4, 4.9), (9.9, 5.3), (9.9, 6.1), (9.4, 6.5), (3.0, 6.5)], 24, "verdi", 20))
    q += boulons(8, 7.6, 6.7, .7, "laiton", .1)
    x = hublot(4.0, "hublot", "laiton", "plomb", 0, 18, .9, .7)
    for p in x:
        setV(p, getV(p) + (0, 0, 6.6))
    q += x + [poutre([(-.2, -.4, 8.4), (2.2, 2.2, 8.5)], [.42, .12], [.2], "ombre", (0, 0, 1), 3, 6, 2, 20)]
    L += dans(q, c, (1, 0, 0), (0, 1, 0))
    L += roue(c + (-5.8, 0, 0), (1, 0, 0), 9.6, 16, 1.0, "laiton", .30, 5, .1)
    # Manivelle sur la joue dentee
    e = unit(A3(0, .55, -.84))
    m_ = c + (-8.2, 0, 0)
    L.append(net(tube([c + (-6, 0, 0), c + (-9.4, 0, 0)], [2.2, 1.9], 8, M["plomb"]), 20))
    L.append(poutre([m_, m_ + e * 6, m_ + e * 12.5], [1.5, 1.1, 1.3], [.8], "acierh", (1, 0, 0), 4, 8, 5, 20))
    L.append(net(tube([m_ + e * 12.0 + (.6, 0, 0), m_ + e * 12.0 + (-1.0, 0, 0), m_ + e * 12.0 + (-6.5, 0, 0), m_ + e * 12.0 + (-7.2, 0, 0)], [1.2, 1.45, 1.6, .8], 8, M["cuirg"]), 24))
    # Etriers du treuil
    for s in (1, -1):
        L.append(poutre([(s * 3.8, 9.5, -21), (s * 4.2, 16.0, -16)], [1.6, 2.0], [.7], "plomb", (1, 0, 0), 4, 8, 4, 20))
        L.append(poutre([(s * 3.8, 9.5, -8), (s * 4.2, 16.0, -13.5)], [1.6, 2.0], [.7], "plomb", (1, 0, 0), 4, 8, 4, 20))
    # Canon : ressort de laiton entre deux colliers, foyer jaune derriere
    y = 15.2
    for z, r, m2 in ((-1.5, 3.6, "laiton"), (15.0, 3.6, "laiton")):
        q = [ferme_([(1.9, -1.6), (r, -1.6), (r + .5, -1.0), (r + .5, 1.0), (r, 1.6), (1.9, 1.6)], 14, m2, 20)]
        L += dans(q, (0, y, z), (0, 0, 1), (0, 1, 0))
        L.append(poutre([(0, 12, z), (0, y - 3.0, z)], [2.0, 1.6], [1.2], "plomb", (0, 0, 1), 4, 8, 3, 20))
    a = np.linspace(0, TAU * 6.5, 120)
    L.append(net(tube(np.stack([np.cos(a) * 2.7, y + np.sin(a) * 2.7, np.linspace(0, 13.6, 120)], 1), .48, 5, M["laiton"]), 24))
    L.append(net(tube([(0, y, .2), (0, y, 13.2)], [1.75, 1.75], 8, M["hublot"]), 0))
    # Le harpon : hampe a pans, douille, fer a barbes
    i0 = len(L)
    L.append(poutre([(0, y, -5), (0, y, 20), (0, y, 50)], [1.45, 1.35, 1.6], [1.45, 1.35, 1.6], "acierh", (0, 1, 0), 2.6, 8, 8, 18))
    for z, r in ((21, 2.3), (24, 2.0), (38, 2.4)):
        L += dans([ferme_([(1.2, -1.0), (r, -.8), (r, .8), (1.2, 1.0)], 10, "laiton", 18)], (0, y, z), (0, 0, 1), (0, 1, 0))
    L += dans([plein([(1.7, -5), (2.9, -4), (3.5, 0), (3.0, 4.5), (1.6, 6.5)], 9, "plomb", 16)], (0, y, 47), (0, 0, 1), (0, 1, 0))
    co = [(-1, .04, "tranchant"), (-.62, .80, "corps"), (-.20, 1.0, "hublot"), (.20, 1.0, "corps"), (.62, .80, "tranchant"), (1, .04, None)]
    fer = [(0, 1.6), (.10, 2.4), (.22, 7.6), (.40, 6.8), (.75, 3.9), (1, 0)]
    F_ = tranche([(0, y, 48), (0, y, 66), (0, y, 90)], fer, fer, [(0, 1.7), (.25, 2.0), (.7, 1.3), (1, .1)], co, 36, angle=10)
    L += F_
    for s in (1, -1):                                                              # grandes barbes, vers l'arriere
        P = [(0, y + s * 4.6, 60.5), (0, y + s * 9.0, 56.5), (0, y + s * 11.0, 49.5), (0, y + s * 10.0, 42.0)]
        L += tranche(P, [(0, 2.4), (.4, 2.2), (1, 0)], [(0, 2.4), (.4, 1.8), (1, 0)], [(0, 1.5), (.5, 1.1), (1, .1)], [(-1, .05, "tranchant"), (-.35, 1, "corps"), (.35, 1, "tranchant"), (1, .05, None)], 16, angle=10)
        P = [(s * 1.4, y, 60), (s * 6.0, y, 56.5), (s * 8.2, y, 50.5), (s * 7.6, y, 45)]
        L += tranche(P, [(0, 1.9), (.4, 1.7), (1, 0)], [(0, 1.9), (.4, 1.4), (1, 0)], [(0, 1.3), (.5, 1.0), (1, .1)], [(-1, .05, "tranchant"), (-.35, 1, "corps"), (.35, 1, "tranchant"), (1, .05, None)], 14, (0, 1, 0), 10)
    for q in L[i0:]:                                                               # hampe raccourcie, fer grossi
        V = getV(q)
        z = V[:, 2].copy()
        V[:, 2] = np.where(z < 42, -5 + (z + 5) * .74, 29.8 + (z - 42) * 1.06)
        V[:, 0] *= 1.12
        V[:, 1] = y + (V[:, 1] - y) * 1.12
        setV(q, V)
    # La corde : du tambour a l'oeil de la douille, avec du mou
    P = [c + (0, 6.0, 2.0), (2.6, y + 6.4, -4), (4.4, y + 3.4, 8), (4.6, y - 2.4, 19), (2.8, y - .6, 28), (.2, y + 2.8, 31.5)]
    L += [net(q, 26) for q in corde(P, 1.0, "corde", n=70, seg=5)]
    a = np.linspace(0, TAU, 13)
    L.append(net(tube(np.stack([0 * a, y + 3.4 + np.cos(a) * 1.7, 31.5 + np.sin(a) * 1.7], 1), .5, 5, M["laiton"]), 24))
    for i, (z, l) in enumerate(((-26, 5.0), (-23.5, 6.2), (-21, 4.4))):               # dents de peche, en porte-bonheur
        p = A3(3.2 + .5 * i, 8.0, z + 2)
        L.append(net(pointe([p, p + (1.6, -1.0, -l * .3), p + (2.0, -2.4, -l)], .95, .04, "os_", 6, 6, None, [.7, 1, .04]), 14))
    return L


# ------------------------------------------------------------------ Champion
ZT = [88, 96, 104, 114, 124, 134, 141, 146, 150, 154]
RX = [18.5, 20.0, 21.5, 24.0, 25.6, 25.6, 24.0, 21.0, 17.0, 14.0]
RY = [15.5, 16.8, 18.0, 20.4, 21.6, 21.0, 19.4, 17.4, 15.0, 13.4]


def coffre(a, z, off=0.0, e=2.5):
    """Point du coffre de cuivre : angle (0 = devant, + = gauche), hauteur."""
    a, z = np.broadcast_arrays(np.asarray(a, float), np.asarray(z, float))
    rx, ry = np.interp(z, ZT, RX) + off, np.interp(z, ZT, RY) + off
    r = (np.abs(np.sin(a) / rx) ** e + np.abs(np.cos(a) / ry) ** e) ** (-1 / e)
    return np.stack([np.sin(a) * r, -1.8 - np.cos(a) * r, z], -1)


def normale(a, z):
    d = .02
    return unit(np.cross(coffre(a + d, z) - coffre(a - d, z), coffre(a, z + 1) - coffre(a, z - 1)))


def panneau(a0, a1, z0, z1, mat, trim="laiton", off=.4, ep=.9, bord=1.0, n=9, m=17, fil=(.6, .35), riv=0, coins=0.0, t="chest"):
    """Tole rivetee sur le coffre."""
    v, u = np.meshgrid(np.linspace(0, 1, n), np.linspace(-1, 1, m), indexing="ij")
    k = 1 - coins * np.abs(v * 2 - 1) ** 5
    a, z = (a0 + a1) / 2 + (a1 - a0) / 2 * u * k, z1 + (z0 - z1) * v
    G = coffre(a, z, off)
    L = [coque(G, mat, trim, (0, -1.8, (z0 + z1) / 2), ep, bord, .32, .18, -.5, m, n, False, (1, 1, 1, 1), fil=fil, angle=18)]
    if riv:
        for i in range(riv):
            f = (i + .5) / riv
            for x, y in ((a0 + (a1 - a0) * .07, z0 + (z1 - z0) * f), (a1 - (a1 - a0) * .07, z0 + (z1 - z0) * f)):
                L.append(net(H.blob(tuple(coffre(x, y, off + ep + .9)), (.75,) * 3, "laiton", sub=1), 18))
    return [tag(q, t) for q in L]


def casque(k):
    """Casque : cloche a pans, crete, grand hublot avec quelqu'un derriere, quatre petits."""
    T = []
    q = plein([(12.4, -15.0), (13.8, -13.4), (15.2, -8), (15.8, -1), (15.2, 5.0), (13.2, 10.2), (9.6, 14.0), (5.0, 16.0), (.02, 16.6)], 34, "cuiv", 20)
    setV(q, getV(q) * (1, 1.04, 1))
    T += [tailler(q, 5.5, .55, 15, 5)]
    for z, r in ((-13.2, 14.6), (10.0, 13.7)):                                     # joncs
        T.append(ferme_([(r - .8, z - 1.0), (r + .3, z - .7), (r + .3, z + .7), (r - .8, z + 1.0)], 34, "laiton", 24))
        setV(T[-1], getV(T[-1]) * (1, 1.04, 1))
    # Crete d'avant en arriere, decoupee en vagues
    n, m = 5, 30
    a, h = np.meshgrid(np.linspace(.62, 2.72, m), np.linspace(0, 1, n))
    R = lambda b: np.interp(b, [0, .5, 1.0, PI / 2, 2.1, 2.7, 3.2], [16.0, 16.1, 16.2, 16.4, 16.4, 16.2, 15.9])
    ha = (6.2 + 1.4 * np.abs(np.sin((a - .62) * 6.0)) ** .7) * np.clip(np.sin((a - .55) / 2.25 * PI), .12, 1) ** .55
    for s in (1, -1):
        r = R(a) - .4 + ha * h
        G = np.stack([0 * a + s * (1.5 - 1.15 * h), -np.cos(a) * r * 1.04, np.sin(a) * r], 2)
        T.append(coque(G, "verdi", "laiton", (-s * 20, 0, 6), .35, .7, .2, .14, -.2, 28, 4, False, (0, 1, 1, 1), angle=20))
    for i in range(7):
        b = .80 + i * .29
        for s in (1, -1):
            T.append(net(H.blob((s * 1.9, -math.cos(b) * (R(b) + .9) * 1.04, math.sin(b) * (R(b) + .9)), (.6,) * 3, "laiton", sub=1), 18))
    # Grand hublot : la lumiere, l'eau, et quelqu'un
    r = 8.4
    q = hublot(r, "hublot", "laiton", "cuiv", 10, 32, .5, 1.0) + [ferme_([(r - .6, -5.5), (r + 3.2, -5.5), (r + 2.6, -1.4), (r - .6, -1.4)], 32, "cuiv", 24)]
    v = Vol((-r - 1, -r - 1, -.2), (r + 1, r + 1, 3.2), .22)
    ax, Y_ = np.abs(v.X), v.Y
    D = np.hypot(v.X / 2.75, (Y_ - .7) / 3.4) * 2.9 - 2.9                                                      # visage
    D = smin(D, np.hypot(v.X / 2.35, (Y_ + 1.7) / 1.9) * 2.0 - 2.0, .5)                                          # barbe courte
    D = np.minimum(D, np.maximum(np.hypot(v.X / 3.0, (Y_ - 3.0) / 3.0) * 3.0 - 3.0, 2.6 - Y_))                    # bonnet de marin
    D = np.minimum(D, np.hypot(np.maximum(ax - 2.75, 0), Y_ - 2.95 - .10 * v.X) - .72)                            # son revers
    D = np.minimum(D, np.hypot(v.X - 1.0, Y_ - 6.35) - .95)                                                       # son pompon
    D = np.minimum(D, np.maximum(ax - 1.7, np.abs(Y_ + 3.6) - 1.8))
    D = smin(D, np.maximum(Y_ + 3.8 + .05 * v.X ** 2, ax - 9), 1.0)                                               # epaules
    D = np.maximum(np.maximum(D, np.hypot(v.X, v.Y) - r + .2), np.abs(v.Z - 1.5) - .28)
    q.append(net(v.mesh(B(v, D).copy(), M["ombre"], 1100), 20))
    for s in (1, -1):                                                              # deux yeux fatigues
        q.append(poutre([(s * .60, .85, 1.86), (s * 1.35, 1.12, 1.86), (s * 2.0, .92, 1.86)], [.06, .30, .06], [.12], "vif", (0, 0, 1), 3, 6, 6, 0))
    x = np.linspace(-1, 1, 15)
    V = [(X_ * r * .985 * math.sqrt(max(0, 1 - .36)), -r * .60 + .28 * math.sin(X_ * 7), 1.95) for X_ in x]      # niveau d'eau, sous le menton
    q.append(net(tube(V, .16, 4, M["vif"]), 0))
    for x_, y_, e in ((4.6, -2.6, .55), (5.2, .4, .42), (4.4, 3.0, .60), (-5.0, -1.8, .45), (-4.4, 3.9, .38)):
        q.append(net(H.blob((x_, y_, 1.6), (e, e, e * .6), "vif", sub=1), 0))
    for s in (1, -1):                                                              # barreaux de garde, un de tordu
        q.append(net(tube(spline([(s * 5.0, -8.8, 2.2), (s * (5.3 if s > 0 else 6.4), -3.5, 4.2), (s * 5.1, 3.5, 4.2), (s * 4.6, 9.0, 2.2)], 10), .62, 6, M["laiton"]), 24))
    q.append(poutre([(-10.6, -1.8, .6), (-10.6, 1.8, .6)], [1.0], [1.3], "plomb", (0, 0, 1), 4, 8, 3, 20))      # charniere
    q.append(net(tube([(10.4, 0, .4), (13.2, 0, 1.2)], [.8, .7], 6, M["laiton"]), 20))
    q.append(poutre([(13.0, -2.0, 1.2), (13.0, 2.0, 1.2)], [.9], [.5], "laiton", (0, 0, 1), 3, 8, 3, 20))      # ecrou a ailettes
    T += dans(q, (0, -17.2, -1.4), (0, -1, -.03))
    # Sourcil : l'abattant releve, de travers
    a, h = np.meshgrid(np.linspace(-1.12, 1.12, 21), np.linspace(0, 1, 5))
    G = np.stack([np.sin(a) * (10.4 + 1.6 * h), -15.0 - 8.6 * h * np.cos(a * .8) + 2.0 * np.abs(a) ** 2 * .6, -1.0 + np.cos(a) * (10.8 + 1.4 * h) + 1.3 * np.sin(a) * h - 1.4 * h], 2)
    T.append(coque(G, "verdi", "laiton", (0, -14, -6), .7, .8, .25, .16, -.4, 22, 5, False, (0, 1, 1, 1), True, angle=20))
    # Hublots de cote, de front, d'arriere
    for n, r, d, bo in (((.90, -.40, .05), 4.9, 15.3, 8), ((-.90, -.40, .05), 4.9, 15.3, 8)):
        n = unit(n)
        q = hublot(r, "hublot", "laiton", "verdi", bo, 22, .7, .85)
        if n[0] > 0:                                                               # verre fele, repare d'une agrafe
            q += [net(tube(spline([(-3.6, 2.4, 1.75), (-1.2, .8, 1.95), (.2, 1.4, 1.95), (3.2, -1.6, 1.8)], 9), [.05, .2, .22, .2, .22, .2, .22, .16, .04], 4, M["ombre"]), 0), net(tube([(.2, 1.4, 1.95), (1.0, 3.6, 1.8)], [.2, .04], 4, M["ombre"]), 0)]
        else:
            q += [net(tube([(-4.9 * math.cos(b), -4.9 * math.sin(b), 2.0), (0, 0, 2.9), (4.9 * math.cos(b), 4.9 * math.sin(b), 2.0)], .45, 5, M["laiton"]), 24) for b in (.4, .4 + PI / 2)]
        T += dans(q, n * (d, d * 1.04, d), n)
    for s in (1, -1):                                                              # raccords d'air, derriere
        n = unit(A3(s * .52, .80, .10))
        T += dans([plein([(3.6, -1.5), (3.9, .4), (3.2, .8), (3.2, 2.4), (3.9, 2.8), (3.9, 4.6), (2.6, 5.0)], 12, "laiton", 20)], n * (14.6, 15.0, 14.6), n)
    for q in T:
        setV(q, getV(q) + H_)
    return [tag(q, "head") for q in T]


def champion71():
    reset()
    rig("Manny")
    matieres_theodule()
    bd.PLANS.clear()
    bd.PLANS.update(cuiv=8.5, verdi=7.0, plomb=5.0, toile=5.0, toileb=5.0, marine=7.0, cuirg=4.5)
    o = []
    k = Chair(o, "homme", {"pelvis": 1.20, "spine": 1.15, "chest": 1.12, "neck": 1.2, "clav": 1.2, "upper": 1.35, "fore": 1.38, "mi": 1.35, "hand": 1.34, "thigh": 1.34, "shin": 1.36, "foot": 1.25, "toes": 1.25}, poing=True)
    T = casque(k)
    log("tete")
    g = np.random.default_rng(71)
    # Coffre
    a = np.linspace(-PI, PI, 64, endpoint=False)[None]
    G = coffre(a, np.linspace(146, 103.5, 14)[:, None])
    o.append(tag(coque(G, "cuiv", None, (0, -1.8, 125), .8, .5, .1, .1, -.3, 64, 14, True, (0, 0, 0, 0), angle=18), "chest"))
    for z, h, m_ in ((104.5, 1.8, "laiton"), (112.0, .9, "plomb")):
        o.append(tag(coque(coffre(a, np.linspace(z + h, z - h, 4)[:, None], 1.0), m_, None, (0, -1.8, z), .7, .4, .1, .1, -.3, 60, 3, True, (0, 0, 0, 0), angle=24), "chest"))
    for i in range(26):
        o.append(tag(net(H.blob(tuple(coffre((i + .5) * TAU / 26, 104.5, 2.0)), (.8,) * 3, "cuiv", sub=1), 18), "chest"))
    for s in (1, -1):
        o += panneau(*sorted((s * .66, s * 1.42)), 115, 140, "verdi" if s > 0 else "cuiv", riv=4, coins=.05, off=.6)
        o += panneau(*sorted((s * 1.72, s * 2.55)), 114, 140, "cuiv" if s > 0 else "verdi", riv=4, coins=.05, off=.6)
    # Hublot de poitrine : un poisson y habite
    q = hublot(9.4, "hublot", "laiton", "cuiv", 12, 36, .7, 1.15)
    x = np.linspace(-1, 1, 21)
    for lay, (y0, m_, z_) in enumerate(((-1.2, "eau", 1.5),)):                       # eau : disque coupe a la ligne
        b0 = math.asin(y0 / 9.4)
        P = [(math.cos(b) * 9.3, math.sin(b) * 9.3) for b in np.linspace(-PI - b0, b0, 26)] + [(9.2 * u, y0 + .45 * math.sin(u * 8)) for u in x[::-1][1:-1]]
        V = [(p[0], p[1], z_) for p in P] + [(0, -5, z_ + .25)]
        e = mesh("eau", V, [(i, (i + 1) % len(P), len(P)) for i in range(len(P))], M[m_])
        bpy_normales(e)
        if getN(e)[-1][2] < 0:
            e.data.flip_normals()
        q.append(net(e, 0))
        q.append(net(tube([(9.2 * u, y0 + .45 * math.sin(u * 8), z_ + .15) for u in x], .22, 4, M["vif"]), 0))
    f = [poutre([(-3.6, -4.4, 2.0), (-1.8, -4.2, 2.0), (.8, -4.3, 2.0), (3.0, -4.6, 2.0), (4.0, -4.7, 2.0)], [.25, 1.5, 1.9, 1.1, .3], [.3, .45, .5, .4, .2], "ombre", (0, 0, 1), 2.2, 10, 14, 24)]
    f += [petale((-3.0, -4.4, 2.0), (-.8, .6, 0), (0, 0, 1), 2.8, 1.0, "ombre", None, .05, .12, .1, 6, 5), petale((-3.0, -4.4, 2.0), (-.8, -.55, 0), (0, 0, 1), 2.6, .9, "ombre", None, .05, .12, .1, 6, 5), petale((.4, -2.7, 2.0), (-.7, .7, 0), (0, 0, 1), 2.0, .8, "ombre", None, .05, .12, .1, 6, 5), net(H.blob((2.9, -4.2, 2.55), (.32, .32, .2), "vif", sub=1), 0)]
    q += f
    for x_, y_, e in ((5.2, -3.4, .5), (5.6, -2.3, .34), (-5.6, -5.4, .4), (-6.2, 3.8, .5)):
        q.append(net(H.blob((x_, y_, 1.9), (e, e, e * .5), "vif", sub=1), 0))
    n_ = normale(0, 126.5)
    o += [tag(x_, "chest") for x_ in dans(q, coffre(0, 126.5, 1.6), n_ if n_[1] < 0 else -n_)]
    # Collerette, bague de cou et ecrous a ailettes
    z = np.array([157, 154, 151.5, 148.5, 145, 141.5, 138.5])
    rx, ry = np.array([16.4, 16.6, 18.8, 23.4, 27.0, 29.2, 30.2]), np.array([16.2, 16.4, 17.6, 19.6, 21.8, 23.2, 24.0])
    aa, vv = np.meshgrid(a[0], np.linspace(0, 1, 13))
    f = np.linspace(0, 1, 7)
    zz, xx, yy = np.interp(vv, f, z), np.interp(vv, f, rx), np.interp(vv, f, ry)
    zz = zz - 3.2 * vv ** 3 * np.abs(np.cos(aa)) ** 3
    r = (np.abs(np.sin(aa) / xx) ** 2.3 + np.abs(np.cos(aa) / yy) ** 2.3) ** (-1 / 2.3)
    G = np.stack([np.sin(aa) * r, -1.6 - np.cos(aa) * r, zz], 2)
    o.append(tag(coque(G, "cuiv", "laiton", (0, -1.6, 140), 1.1, 1.5, .4, .24, -.6, 64, 12, True, (0, 1, 0, 0), True, fil=(1.0, .45), angle=18), "chest"))
    for i in range(12):
        b = (i + .5) * TAU / 12
        j_ = int((b + PI) / TAU * 64) % 64
        p, q_ = G[9, j_], G[8, j_]
        nn = unit(p - A3(0, -1.6, 134))
        o.append(tag(net(H.blob(tuple(p + nn * 1.2), (1.25,) * 3, "laiton", sub=1), 16), "chest"))
    Gf = np.concatenate([G, G[:, :1]], 1)

    def col(b, v_):                                                               # point de la collerette
        i, x_ = int(round(v_ * 12)), ((b + PI) % TAU) / TAU * 64
        return Gf[i, int(x_)] * (1 - x_ % 1) + Gf[i, int(x_) + 1] * (x_ % 1)
    cen = A3(0, -1.6, 134)
    for i, b0 in enumerate((-2.62, -.62, .62, 2.62)):                              # toles rapportees entre les cotes
        G2 = np.array([[col(x, y) for x in np.linspace(b0 - .42, b0 + .42, 13)] for y in (.42, .50, .58, .67, .75, .84)])
        G2 = G2 + unit(G2 - cen) * 1.0
        o.append(tag(coque(G2, "verdi" if i in (0, 2) else "cuiv", "laiton", (0, -1.6, 130), .7, .8, .3, .18, -.6, 13, 6, False, (1, 1, 1, 1), angle=16), "chest"))
    for b0 in (-2.10, -1.12, 0, 1.12, 2.10, PI - .01):
        P = np.array([col(b0, y) for y in (.25, .42, .58, .75, .92)])
        o.append(tag(poutre(P + unit(P - cen) * 1.2, [1.2, 1.4, 1.6, 1.8, 1.9], [.8], "laiton", tuple(unit(P[2] - cen)), 4, 8, 8, 20), "chest"))
    o.append(tag(tourne([ferme_([(14.6, -4.4), (20.4, -4.4), (20.9, -3.6), (20.4, -2.6), (18.4, -2.0), (18.2, 1.4), (17.4, 2.2), (14.6, 2.2)], 36, "laiton", 24)], (0, -1.5, 155.6), np.eye(3))[0], "chest"))
    for i in range(8):
        b = (i + .5) * TAU / 8
        e, t = A3(math.sin(b), -math.cos(b), 0), A3(math.cos(b), math.sin(b), 0)
        c = A3(0, -1.5, 155.4) + e * 18.6
        o.append(tag(net(tube([c - e * 1.0, c + e * 1.8], [1.2, 1.0], 7, M["plomb"]), 20), "chest"))
        o.append(tag(poutre([c + e * 1.4 - t * 2.1, c + e * 1.7, c + e * 1.4 + t * 2.1], [.95, .7, .95], [.45], "plomb", tuple(e), 3, 8, 5, 20), "chest"))
    log("coffre")
    # Ventre : soufflet de toile ciree, ceinture de plombs
    z_ = np.linspace(105, 91, 25)
    G = coffre(a, z_[:, None], 0) + (coffre(a, z_[:, None], 1) - coffre(a, z_[:, None], 0)) * (1.7 * np.abs(np.cos((z_ - 91) / 14 * PI * 3.5)) ** .7 - 1.4)[:, None, None]
    o.append(tag(coque(G, "caout", None, (0, -1.8, 98), .4, .4, .1, .1, 0, 48, 24, True, (0, 0, 0, 0), angle=22), "belly"))
    o.append(tag(coque(coffre(a, np.linspace(94.5, 88.0, 5)[:, None], 2.2), "cuirg", "laiton", (0, -1.8, 91), 1.0, .6, .2, .14, -.4, 60, 4, True, (1, 1, 0, 0), angle=24), "pelvis"))
    for i, b in enumerate((-2.55, -1.95, -1.35, -.78, .78, 1.35, 1.95, 2.55, PI)):
        p = coffre(b, 90.6, 4.4)
        e = unit((p - A3(0, -1.8, 90.6)) * (1, 1, 0))
        q = poutre([p + (0, 0, 4.6), p + (0, 0, 3.6), p - (0, 0, 3.8), p - (0, 0, 4.8)], [3.0, 3.6, 3.6, 3.0], [1.4, 1.9, 1.9, 1.4], "plomb", tuple(e), 5, 12, 5, 20)
        o.append(tag(tailler(q, 2.8, .5, 14, i), "pelvis"))
        o.append(tag(poutre([p + e * 1.9 + (0, 0, 2.6), p + e * 1.9 - (0, 0, 2.6)], [.9], [.35], "laiton", tuple(e), 4, 8, 2, 20), "pelvis"))
    p = coffre(0, 91, 3.6)
    o += [tag(q, "pelvis") for q in dans([disque(5.0, .8, "laiton", 26, .3), couronne(3.4, 4.2, 1.1, "cuiv", 26, .2), *boulons(6, 4.5, 1.0, .5, "laiton")] + [net(pointe([(0, -2.4, 1.2), (0, 0, 1.5), (0, 2.4, 1.2)], .5, .3, "plomb", 6, 6, None, [1, 1, 1]), 20), net(tube([(math.sin(b) * 2.2, -math.cos(b) * 2.2 + .2, 1.3) for b in np.linspace(-1.2, 1.2, 9)], [.1, .4, .5, .5, .5, .5, .5, .4, .1], 5, M["plomb"]), 20), net(tube([(-1.2, 1.4, 1.4), (1.2, 1.4, 1.4)], .35, 5, M["plomb"]), 20)], p, (0, -1, 0))]
    # Tablier de plomb : deux saumons sur des sangles, et basques de toile marine dechirees
    for s, z0, l in ((1, 82, 13), (-1, 78, 15)):
        x = s * 7.2
        w = lambda P: .16 * np.clip((90 - P[:, 2]) / 30, 0, 1)
        q = poutre([(x, -21.6, z0), (x, -22.2, z0 - 1.5), (x * 1.05, -23.2, z0 - l + 1.5), (x * 1.05, -23.2, z0 - l)], [4.8, 5.6, 5.0, 4.2], [1.2, 1.7, 1.7, 1.2], "plomb", (0, -1, 0), 5, 12, 6, 20)
        o.append(tag(tailler(q, 3.2, .5, 14, 9 + s), "skirt", w))
        for dx in (-2.8, 2.8):
            o.append(tag(poutre([(x + dx, -20.4, 90), (x + dx, -22.6, z0), (x + dx, -24.6, z0 - 3), (x + dx * 1.02, -25.0, z0 - l + 2.5)], [1.05], [.35], "cuirg", (0, -1, 0), 4, 8, 7, 20), "skirt", w))
        o.append(tag(tube([(x - 1.8, -24.6, z0 - l * .55), (x + 1.8, -24.6, z0 - l * .55)], .42, 5, M["laiton"]), "skirt", w))
    ch = dechire(20, 71, (.5, 5.0), 3)
    o.append(jupe([(20.5, 90), (24.5, 78), (27.0, 62), (28.0, 52)], 9, 1.9, "marine", "galon", 1.75, 0, .86, -1.5, 5, .6, 1.2, 16, 90, "toileb", (.9, .4), lambda b: ch((b % TAU) / TAU), .30))
    # Jambes : toile epaisse, genouilleres, greves
    k.membre(fourreau(k.g + (0, 0, -3), k.h + (.6, 0, 0), (-.06, .98), ([-.06, .08, .35, .7, .98], [9.0, 10.0, 11.0, 12.0, 11.6]), "toile", None, 5, .8, 26, 46, fronce=((.06, .07, 44, .9), (.80, .12, 34, .8)), seed=3, nv=22))
    k.membre(fourreau(k.p, k.g, (.18, 1.02), ([.18, .45, .8, 1.02], [8.6, 10.2, 10.0, 9.0]), "toile", None, 5, .7, 22, 44, fronce=((.95, .10, 40, .9),), seed=5, nv=18))
    for s in (1, -1):
        c = k.g + (.3, -8.0, 1.0)
        q = [plein([(7.0, -2.6), (7.6, -1.8), (7.4, 0), (6.0, 2.4), (3.4, 3.8), (.02, 4.2)], 20, "cuiv" if s > 0 else "verdi", 18), ferme_([(6.8, -2.8), (8.0, -2.6), (8.2, -1.6), (7.6, -.9), (6.8, -1.2)], 20, "laiton", 24), *boulons(8, 7.8, -1.2, .6, "laiton")]
        q += [plein([(2.4, 3.6), (2.6, 4.6), (1.6, 5.2), (.02, 5.3)], 8, "laiton", 16)]
        for x in dans(q, c, (.06, -1, .08)):
            k.membre(x, "calf_l", "l" if s > 0 else "r")
    F = chausse(k, "cuirg", "plomb", 25, 0, .80)
    RJ = ([.0, .18, .45, .8, 1.0], [8.4, 9.6, 11.3, 11.2, 10.4])
    k.membre(tole(k.p, k.g, (.22, .80), RJ, 1.25, 0, "cuiv", bas=3.0, haut=2.0, arete=1.0), "calf_l", "l")
    k.membre(tole(k.p, k.g, (.22, .50), RJ, 1.30, 0, "verdi", bas=3.0, arete=1.0, n=8), "calf_l", "r")
    k.membre(tole(k.p, k.g, (.47, .82), (RJ[0], [x + .9 for x in RJ[1]]), 1.22, 0, "cuiv", bas=3.0, haut=2.0, arete=1.0, n=8), "calf_l", "r")
    d_, f_, l_ = repere(k.p, k.g)
    for t_, b in ((.34, 1.1), (.34, -1.1), (.70, 1.05), (.70, -1.05)):
        n_ = f_ * math.cos(b) + l_ * math.sin(b)
        k.membre(net(H.blob(tuple(k.p + (k.g - k.p) * t_ + n_ * (np.interp(t_, *RJ) + 1.6)), (.9,) * 3, "laiton", sub=1), 18), "calf_l")
    for t_, w_ in ((.40, 1.7), (.78, 1.4)):                                        # cuissards : deux sangles, un couteau de plongee a droite
        k.membre(fourreau(k.g, k.h, (t_ - .03, t_ + .03), ([0, 1], [11.9, 13.4]), "cuirg", "laiton", 0, 0, 4, 36, .7, .3, (1, 1), dos=True, nv=3), "thigh_l", "r")
    d_, f_, l_ = repere(k.g, k.h)
    n_ = l_ * .92 + f_ * .38
    c_ = k.g + (k.h - k.g) * .36 + n_ * 13.6
    for q in dans([poutre([(0, -13, 0), (0, -11, 0), (0, 5, 0)], [1.2, 2.6, 3.0], [.9, 1.4, 1.5], "cuirg", (0, 0, 1), 4, 10, 6, 20), poutre([(0, 5.0, 0), (0, 6.4, 0)], [3.8], [1.8], "laiton", (0, 0, 1), 4, 10, 2, 20), poutre([(0, 6.4, 0), (0, 10, 0), (0, 14, 0)], [1.5, 1.8, 1.5], [1.3, 1.5, 1.3], "bois", (0, 0, 1), 3, 8, 5, 20), net(H.blob((0, 14.6, 0), (2.0, 1.4, 1.8), "laiton", sub=2), 20)], c_, n_, d_):
        k.membre(q, "thigh_l", "r")
    for z in (18, 33):
        t_ = (z - k.p[2]) / (k.g[2] - k.p[2])
        k.membre(fourreau(k.p, k.g, (t_ - .03, t_ + .03), ([0, 1], [np.interp(t_, *RJ) - .3] * 2), "cuirg", "laiton", 0, 0, 4, 32, .7, .3, (1, 1), dos=True, nv=3), "calf_l")
    # Souliers de plomb : semelle en billot, coque de laiton, sangles, soufflet a la cheville
    x0, e = k.p[0], k.e
    for i, z in enumerate((9.5, 12.2, 14.9, 17.6)):
        c_, r_ = k.p + (k.g - k.p) * ((z - k.p[2]) / (k.g[2] - k.p[2])), (8.0, 7.5, 7.7, 8.4)[i]
        a_ = np.linspace(0, TAU, 25)
        k.membre(net(tube(np.stack([c_[0] + np.cos(a_) * r_, c_[1] + .6 + np.sin(a_) * r_ * 1.10, 0 * a_ + z], 1), 1.75, 8, M["caout"]), 30), "calf_l" if i > 1 else "foot_l")
    k.membre(tole(A3(x0, 1.6, 4), A3(x0, 1.6, 13), (0, 1), ([0, 1], [8.6, 8.9]), 1.15, PI, "cuiv", haut=2.0, n=6, m=15), "foot_l")      # talonniere
    S_ = [(x0 - .2, 9.5, 2.5), (x0 - .1, 8.2, 2.5), (x0 + .2, 0, 2.5), (e[0] + .2, -10, 2.5), (e[0] + .5, -20.5, 2.5), (e[0] + .5, -23.5, 2.5)]
    k.membre(tailler(poutre(S_, [5.0, 6.4, 6.6, 7.8, 7.0, 4.6], [2.4, 2.5, 2.5, 2.5, 2.5, 2.3], "plomb", (0, 0, 1), 5, 16, 14, 20), 4.0, .4, 14, 5), "foot_l")
    k.membre(poutre([(x, y, 5.2) for x, y, _ in S_], [5.4, 6.8, 7.0, 8.2, 7.4, 4.9], [.55], "laiton", (0, 0, 1), 5, 16, 14, 20), "foot_l")
    q = net(H.blob((e[0] + .4, e[1] - 1.0, 5.4), (7.3, 8.6, 6.8), "cuiv", sub=3), 20)
    P = getV(q)
    P[:, 2] = np.maximum(P[:, 2], 5.0)
    setV(q, P)
    k.membre(tailler(q, 3.6, .7, 14, 3), "foot_l")
    k.membre(net(tube([(e[0] - 6.4, e[1] + 1.0, 5.6), (e[0] - 4.4, e[1] + .4, 10.0), (e[0] + .4, e[1] + .2, 11.8), (e[0] + 5.2, e[1] + .4, 10.0), (e[0] + 7.4, e[1] + 1.0, 5.6)], 1.0, 7, M["laiton"]), 22), "foot_l")
    for y in (-3.0, 3.5):
        k.membre(poutre([(x0 - 7.0, y, 5.0), (x0 - 5.6, y - .4, 9.5), (x0, y - 1.0, 13.4 if y < 0 else 15), (x0 + 5.8, y - .4, 9.5), (x0 + 7.2, y, 5.0)], [1.3], [.45], "cuirg", (0, -.4, 1), 4, 8, 9, 22), "foot_l")
    log("jambes")
    # Bras : manches de toile, cercles, coudieres
    for s, c_ in ((1, "l"), (-1, "r")):
        k.membre(fourreau(k.b, k.a, (-.08, 1.0), ([-.08, .1, .5, 1.0], [7.6, 8.2, 9.2, 9.6]), "toile", None, 5, .6, 20, 40, fronce=((.10, .12, 46, .8), (.55, .10, 40, .5)), seed=8 + s, nv=16), "auto", c_)
        for t in (.34, .62):
            k.membre(fourreau(k.b, k.a, (t - .05, t + .05), ([0, 1], [9.4, 11.0]), "cuiv" if t < .5 else "verdi", "laiton", 0, 0, 4, 30, .8, .5, (1, 1), dos=True, nv=3), "upperarm_l", c_)
        ext = unit(A3(.80, .55, .05))
        q = [plein([(6.2, -3.0), (6.8, -2.0), (6.6, 0), (5.2, 2.4), (2.6, 3.6), (.02, 3.8)], 18, "cuiv", 18), ferme_([(6.0, -3.2), (7.2, -3.0), (7.4, -2.0), (6.8, -1.4), (6.0, -1.6)], 18, "laiton", 24), plein([(1.8, 3.2), (2.0, 4.4), (.02, 4.8)], 6, "laiton", 16)]
        for x in dans(q, k.b + ext * 6.2, ext):
            k.membre(x, "lowerarm_l", c_)
    # Avant-bras gauche : trois viroles et un large poignet
    for t0, t1, r0, r1, m_ in ((.60, .92, 9.4, 10.0, "cuiv"), (.34, .64, 8.9, 9.8, "verdi"), (.08, .38, 8.0, 9.2, "cuiv")):
        k.membre(fourreau(k.c, k.b, (t0, t1), ([t0, t1], [r0, r1]), m_, "laiton", 0, 0, 8, 32, .9, .8, (1, 1), dos=True, nv=6), "lowerarm_l", "l")
    d = unit(k.c - k.b)
    for x in dans(boulons(8, 9.4, 0, .7, "laiton") + boulons(8, 10.4, -10.5, .7, "laiton", .3), k.c - d * 4.0, d):
        k.membre(x, "lowerarm_l", "l")
    ex = unit(A3(.62, -.62, .48) - d * (A3(.62, -.62, .48) @ d))                      # manometre au poignet
    q = hublot(3.2, "hublot", "laiton", "plomb", 0, 16, .5, .8) + [poutre([(.4, -.6, 1.95), (-1.6, 1.7, 1.95)], [.4, .1], [.15], "ombre", (0, 0, 1), 3, 6, 2, 20)]
    for x in dans(q, k.c - d * 9.5 + ex * 10.4, ex, -d):
        k.membre(x, "lowerarm_l", "l")
    # Gants de cuir a bouts ferres
    for c_, t in ((1, "hand_l"), (-1, "hand_r")):
        q = k.peau(MAIN, lambda p, c_=c_: p[:, 0] * c_ > 0, "cuirg", nom="gant")
        setV(q, getV(q) + getN(q) * .8)
        apply_mod(q, "DECIMATE", ratio=.42)
        o.append(tag(tailler(q, 2.6, .75, 16, 5), t))
    m1, h_ = [A3(*j(d_ + "_01", 1)) for d_ in ("index", "middle", "ring", "pinky")], A3(*j("hand_l"))
    dos = unit(np.cross(m1[0] - h_, m1[3] - h_))
    dos = dos if dos @ A3(.6, .5, .3) > 0 else -dos
    q = poutre([h_ + dos * 2.6, h_ + (m1[1] - h_) * .5 + dos * 3.6, (m1[1] + m1[2]) / 2 + dos * 2.9], [4.4, 5.2, 5.4], [1.2, 1.4, .9], "cuiv", tuple(dos), 4, 12, 5, 18)
    o.append(tag(tailler(q, 2.6, .5), "hand_l"))
    for i, a_ in enumerate(m1):
        o.append(tag(net(H.blob(tuple(a_ + dos * 2.2), (1.5, 1.5, 1.4), "laiton", sub=1), 16), "hand_l"))
    # Epaules : droite, dome a cotes ; gauche, le meme mange par la mer
    for s in (1, -1):
        n = unit(A3(.74, -.12, .66))
        q = [tailler(plein([(12.6, -6.0), (13.2, -3.6), (12.8, 0), (11.0, 4.2), (7.8, 7.4), (3.8, 9.0), (.02, 9.4)], 28, "cuiv" if s < 0 else "verdi", 18), 5.0, .45, 15, 4), ferme_([(12.2, -7.0), (14.0, -6.8), (14.4, -5.2), (13.8, -3.8), (12.4, -4.0)], 28, "laiton", 24), *boulons(10, 14.0, -4.4, .85, "laiton")]
        for i in range(5):                                                        # cotes
            b = i * PI / 5 + .3
            q.append(net(tube([(math.cos(b) * x, math.sin(b) * x, z) for x, z in ((-13.1, -1.5), (-11.2, 4.4), (-7.6, 7.9), (0, 9.8), (7.6, 7.9), (11.2, 4.4), (13.1, -1.5))], .75, 6, M["laiton" if i == 2 else "cuiv"]), 24)) if s < 0 else None
        q.append(plein([(2.6, 8.8), (2.8, 10.4), (1.8, 11.2), (.02, 11.4)], 8, "laiton", 16)) if s < 0 else None
        for x in dans([y for y in q if y], k.a + n * 5.0 + (3.5, 0, 1.0), n, (0, 1, .1), 1.17):
            k.membre(x, "pad_l", "l" if s > 0 else "r")
    S = k.a + A3(12.0, -1.5, 11.5)
    for c, d_, l, r, sd, n in ((S + (.5, 1.5, 1.0), (.30, .10, 1), 10.5, 2.1, 3, 4), (S + (5.5, 0, -3.5), (.95, -.05, .55), 7.0, 1.6, 5, 3), (S + (-1.0, 7.0, -1.0), (.2, .9, .6), 6.5, 1.5, 9, 3), (S + (2.0, -5.0, -1.0), (.3, -.8, .7), 4.5, 1.3, 12, 3)):
        o += corail(c, d_, l, r, sd, n, .66, "pad_l", COR, CORC, 2 if l > 7 else 1)
    o += [tag(q, "pad_l") for q in eponge(S + (-4.5, -3.0, .5), (-.25, -.3, 1), 1.7, 6.5, 4, 4)]
    p = k.a + unit(A3(.62, -.62, .42)) * 17.6 + (3.6, 0, .8)
    o += [tag(q, "pad_l") for q in etoile_mer(p, unit(A3(.62, -.70, .38)), 6.6, (.420, .130, .045), 2)]
    for v_, r in (((13.5, -8.0, -1.5), 1.5), ((15.5, -5.5, -3.0), 1.2), ((12.0, -10.5, -3.5), 1.1), ((16.5, -2.0, 0), 1.6), ((4.0, -13.0, 3.0), 1.3)):
        n = unit(A3(*v_) + (0, 0, 5))
        o.append(balane(k.a + n * 17.0 + (3.5, 0, 1.0), n, r, t="pad_l"))
    o += [tag(q, "head") for q in etoile_mer(H_ + unit(A3(.55, -.25, .78)) * 16.9, unit(A3(.55, -.25, .78)), 4.6, (.380, .100, .050), 5)]
    o += [balane(H_ + unit(A3(*v_)) * (15.3, 15.9, 15.6), unit(A3(*v_)), r, t="head") for v_, r in (((.75, .1, .65), 1.4), ((.88, .25, .42), 1.0), ((.62, .35, .72), 1.1))]
    # Algues : epaule, ceinture, brassard
    for i in range(9):
        b = -.7 + .28 * i
        n = unit(A3(math.cos(b) * .9, math.sin(b), 0))
        p = k.a + n * 14.5 + (3.5, 0, 3.0)
        l = g.uniform(10, 19)
        o.append(algue([p, p + n * 1.8 + (0, 0, -4), p + n * 2.4 + (g.uniform(-1.5, 1.5), 0, -l * .6), p + n * 1.8 + (g.uniform(-2, 2), 0, -l)], g.uniform(1.0, 1.7), i, "pad_l", 0.0))
    for i, b in enumerate((1.1, 1.65, 2.3, -1.5, -2.2, -2.7)):
        p = coffre(b, 88, 4.6)
        l = g.uniform(14, 26)
        n = unit((p - A3(0, -1.8, 88)) * (1, 1, 0))
        o.append(algue([p, p + n * 2 + (0, 0, -5), p + n * 4.5 + (g.uniform(-2, 2), 0, -l * .6), p + n * 5.5 + (g.uniform(-3, 3), 0, -l)], g.uniform(1.2, 2.0), 20 + i, "skirt", lambda P: .30 * np.clip((90 - P[:, 2]) / 40, 0, 1) ** 1.3))
    # Dos : une grosse bouteille, une petite, volant, tuyaux coupes
    B_ = A3(4.5, 25.5, 0)
    q = tailler(plein([(2.0, 98), (6.0, 99), (9.6, 102.5), (10.2, 106), (10.2, 134), (9.4, 139), (6.4, 143), (3.0, 144.6), (2.4, 148), (.02, 148)], 26, "cuiv", 20), 5.5, .4, 16, 5)
    setV(q, getV(q) + B_)
    L = [q]
    for z, r in ((108, 10.9), (121, 10.7), (133, 10.9)):
        q = ferme_([(r - 1.0, z - 1.5), (r, z - 1.2), (r, z + 1.2), (r - 1.0, z + 1.5)], 26, "laiton" if z != 121 else "plomb", 24)
        setV(q, getV(q) + B_)
        L.append(q)
    q = plein([(1.6, 104), (4.4, 105), (6.2, 108), (6.2, 128), (4.6, 131.5), (2.0, 133), (1.8, 137), (.02, 137)], 18, "verdi", 20)
    setV(q, getV(q) + (-13.0, 23.0, 0))
    L.append(q)
    for z in (111, 125):
        q = ferme_([(5.6, z - 1.1), (6.8, z - .9), (6.8, z + .9), (5.6, z + 1.1)], 18, "laiton", 24)
        setV(q, getV(q) + (-13.0, 23.0, 0))
        L.append(q)
    L += tuyau([(-13, 23, 136), (-13, 23.5, 142), (-6, 25, 146), (2.5, 25.5, 147)], 1.5, "laiton", None, 20, False, pas=1.4, seg=8)
    a_ = np.linspace(0, TAU, 25)
    L += dans([net(tube(np.stack([np.cos(a_) * 5.0, np.sin(a_) * 5.0, 0 * a_ + 3.0], 1), .85, 6, M["verdi"]), 24), net(tube([(0, 0, -2), (0, 0, 4)], [1.3, 1.1], 7, M["laiton"]), 24), *[net(tube([(0, 0, 3.0), (math.cos(b) * 4.8, math.sin(b) * 4.8, 3.0)], .6, 5, M["verdi"]), 24) for b in np.arange(5) * TAU / 5]], B_ + (0, 0, 148), (0, .1, 1), (0, 1, 0))
    L += dans(hublot(3.6, "hublot", "laiton", "plomb", 6, 18, .5, .8), B_ + (0, 10.2, 127), (0, 1, 0))
    o += [tag(q, "chest") for q in L]
    n = unit(A3(-.52, .80, .10))
    p = H_ + n * (18.5, 19.0, 18.5)
    R_ = [p, p + n * 5 + (0, 0, 1.5), (-20, 17, 163), (-25.0, 6.0, 160.5), (-22.5, -12.0, 155.0), (-18.0, -24.5, 143.0), (-17.5, -28.0, 130), (-19.5, -27.5, 119)]      # passe sur l'epaule, pend devant
    o += [tag(q, "chest") for q in tuyau(R_, 2.3, "caout", "laiton", 60, True, 3)]
    n = unit(A3(.52, .80, .10))
    p = H_ + n * (18.5, 19.0, 18.5)
    o += [tag(q, "hair") for q in tuyau([p, p + n * 4 + (0, 0, 1), (16.5, 29, 164), (19.0, 32, 153), (17.0, 34.5, 140), (20.5, 33.0, 128)], 2.3, "caout", "laiton", 50, True, 5)]
    o += [tag(q, "cape", lambda P: .30 * np.clip((104 - P[:, 2]) / 60, 0, 1) ** 1.2) for q in tuyau([(-13, 24, 105), (-13.5, 27, 97), (-17, 31, 86), (-12, 34, 72), (-16, 35, 60), (-13, 38, 50)], 1.8, "caout", "laiton", 50, True, 7)]
    # Le harpon, sangle a l'avant-bras droit
    b, c = k.b * (-1, 1, 1), k.c * (-1, 1, 1)
    z_ = unit(c - b)
    y_ = unit(A3(-.45, -.25, .85) - z_ * (A3(-.45, -.25, .85) @ z_))
    x_ = np.cross(y_, z_)
    for q in harpon():
        P = getV(q)
        setV(q, c + P[:, :1] * x_ + P[:, 1:2] * y_ + P[:, 2:] * z_)
        o.append(tag(q, "lowerarm_r"))
    q = net(tube([(0, 0, -6.0), (0, 0, -5), (0, 0, 5), (0, 0, 6.0)], [1.4, 1.9, 1.9, 1.4], 8, M["plomb"]), 22)
    o.append(to_hand(q, -1))
    log("corps")
    return o, T


if __name__ == "__main__":
    point_entree(globals(), 71, harpon, matieres_theodule)
