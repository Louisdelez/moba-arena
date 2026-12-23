"""Ferrante, l'Armure Vide : armure de tournoi cannelee et noircie, personne dedans, une flamme violette (voir CHAMPIONS_60.md, numero 74).

Lancer : pool.ps1 -Max 2 'h_ferrante:croquis74' | 'h_ferrante:champion74' | 'h_ferrante:arme74'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from h_hilda import *
import h_hilda as HH
from heros4 import blason
from h_nerys import cadre_, tourne
from h_theodule import boulons, dans, ferme_, plein, tole
from h_tobrek import forgee

brancher(sys.modules[__name__])
armes.coque = bd.coque


# ------------------------------------------------------------------ Matieres
def matieres_ferrante():
    mats3(tabard=((.165, .108, .150), dict(soie=1)), tabardd=((.165, .108, .150), dict(soie=1)), tabardb=((.072, .046, .070), dict(soie=1)), galon=((.340, .270, .165), dict(soie=1)), linge=((.420, .365, .300), dict(soie=1)),
          cuirf=((.080, .044, .034), dict(rough=.5, edge=1.7, scale=.07, ao=6, bump=.1, cavity=.9)), cuirc=((.250, .130, .062), dict(rough=.5, edge=1.7, scale=.07, ao=6, bump=.1, cavity=.9)))
    N = dict(genre=None)
    mk("noirci", (.062, .062, .084), .38, .88, lo=.42, hi=2.3, edge=2.5, scale=.05, ao=7, bump=.12, cavity=.95, **N)
    mk("bruni", (.120, .108, .122), .36, .90, lo=.42, hi=2.1, edge=2.3, scale=.05, ao=6, bump=.10, cavity=.95, **N)
    mk("arete", (.300, .295, .330), .28, .95, lo=.45, hi=1.7, edge=1.9, scale=.05, ao=4, bump=.05, cavity=.9, **N)
    mk("laitf", (.330, .200, .078), .34, .94, lo=.40, hi=1.9, edge=2.0, scale=.05, ao=5, bump=.06, cavity=.92, **N)
    mk("suie", (.024, .017, .030), .75, 0, lo=.8, hi=1.3, edge=.4, scale=.05, ao=3, bump=.0, cavity=.5, **N)
    braise_("viol", (.215, .042, .62))
    braise_("viold", (.062, .010, .185))
    braise_("violc", (.52, .27, .95))
    for n_, c_ in (("noirci", (.15, .15, .19)), ("bruni", (.24, .22, .25)), ("arete", (.46, .46, .50)), ("laitf", (.50, .34, .15)), ("suie", (.04, .03, .05)), ("viol", (.62, .28, 1.0)), ("viold", (.26, .07, .52)), ("violc", (.92, .78, 1.0))):
        M[n_].diffuse_color = (*c_, 1)
    AT.MOTIFS["hautegarde"] = blason()


# ------------------------------------------------------------------ Outils
def langues(c, L, w, n=7, seed=0, penche=(0, 0, 0), mat="viol", coeur="violc", ouvre=.42, seg=5):
    """Langues de flamme torsadees."""
    g = np.random.default_rng(seed)
    c, out = A3(*c), []
    for i in range(n):
        a = TAU * i / n + g.uniform(-.3, .3)
        l = L * (1.1 if i == 0 else g.uniform(.5, 1.0))
        e, t = A3(math.cos(a), math.sin(a), 0) * w * (ouvre if i else 0), A3(-math.sin(a), math.cos(a), 0) * w
        p = A3(*penche) * l
        P = [c + e * .6, c + e * 1.7 + (0, 0, l * .22) + p * .10, c + e * 1.3 + t * .34 + (0, 0, l * .55) + p * .40, c + e * .4 + t * .10 + (0, 0, l * .80) + p * .72, c + e * .8 - t * .25 + (0, 0, l) + p]
        out.append(pointe(P, w * .25 * g.uniform(.8, 1.2), .03, coeur if i % 4 == 2 else mat, 10, seg, None, [.5, 1.05, .8, .42, .03], 0))
    return out


def eperon(k, ct):
    """Contrefort du talon et eperon de joute, molette usee."""
    x, L = k.p[0], []
    u, w = np.linspace(-1.35, 1.35, 20)[None], np.linspace(0, 1, 6)[:, None]
    r = 7.0 - .9 * w + .5 * np.sin(w * PI)
    L.append(coque(np.stack([x + np.sin(u) * r, 2.2 + np.cos(u) * r, 1.0 + 10.5 * w - 1.6 * (u / 1.35) ** 2 * w], 2), "bruni", "arete", (x, 1, 5), .8, .8, .3, .18, -.4, 20, 6, False, (1, 1, 1, 1), True, angle=18))
    P = [(x - 7.4, -2.5, 6.6), (x - 7.2, 3.5, 7.2), (x - 3.0, 9.4, 7.6), (x, 10.4, 7.7), (x + 3.0, 9.4, 7.6), (x + 7.2, 3.5, 7.2), (x + 7.4, -2.5, 6.6)]
    L.append(net(tube(spline(np.array(P, float), 22), .62, 6, M["laitf"]), 24))
    L.append(poutre([(x, 10.0, 7.7), (x, 13.0, 8.6), (x, 16.0, 8.4)], [.8, .6, .9], [.8, .6, .7], "laitf", (0, 0, 1), 4, 8, 5, 20))
    for i in range(7):
        a = i * TAU / 7
        L.append(pointe([(x, 16.8, 8.4), (x, 16.8 + math.cos(a) * 1.8, 8.4 + math.sin(a) * 1.8), (x, 16.8 + math.cos(a) * 3.4, 8.4 + math.sin(a) * 3.4)], .7, .05, "arete", 4, 5, None, [1, .8, .05], 14))
    for q in L:
        k.membre(q, "foot_l", ct)


def sangle(k, a, b, t, r, ct, tag_, x0=1.5, bias=.012):
    """Courroie de cuir et sa boucle, autour d'une piece."""
    d, f, l = repere(a, b)
    q = np.linspace(0, TAU, 29)
    P = np.array([a + (b - a) * (t + bias * math.sin(x)) + (f * math.cos(x) + l * math.sin(x)) * r for x in q])
    k.membre(net(poutre(P, [.42], [1.25], "cuirf", tuple(d), 3.4, 6, 28, 22), 22), tag_, ct)
    n = f * math.cos(x0) + l * math.sin(x0)
    c = a + (b - a) * t + n * (r + .6)
    s = np.cross(d, n)
    for u, v in ((s * 1.7, d * 1.9), (s * -1.7, d * 1.9), (d * 1.9, s * 1.7), (d * -1.9, s * 1.7)):
        k.membre(poutre([c + u - v, c + u + v], [.42], [.42], "laitf", tuple(n), 4, 5, 2, 20), tag_, ct)
    k.membre(poutre([c - s * 1.7, c + s * 1.4 + n * .4], [.28], [.28], "laitf", tuple(n), 4, 5, 2, 20), tag_, ct)


def lame_feu(P, r, mat="viol", n=11, seg=6):
    return pointe(P, r, .03, mat, n, seg, None, [.35, 1.0, .85, .45, .03], 0)


def fissure(P, N, r=.24, mat="viol"):
    """Felure qui luit : trait en zigzag pose sur la tole."""
    P = np.asarray(P, float) + np.asarray(N, float) * .1
    k = np.linspace(0, 1, len(P))
    return net(tube(P, np.maximum(r * np.sin(np.clip(k * .92 + .08, 0, 1) * PI) ** .6, .03), 4, M[mat]), 0)


def canon(a, b, T, R, mat="noirci", k=0, amp=.55, n=8, m=32, ep=1.0, bord=.8, haut=0.0, bas=0.0, trim="arete", fil=(.7, .35), x0=0.0, arete=0.0):
    """Tube de tole autour de a-b, cannele, bords en pointe vers l'avant (haut, bas : cm)."""
    fil = fil if n > 5 else None
    a, b = np.asarray(a, float), np.asarray(b, float)
    d, f, l = repere(a, b)
    L = np.linalg.norm(b - a)
    x, w = np.linspace(-PI, PI, m, endpoint=False)[None], np.linspace(0, 1, n)[:, None]
    q = np.exp(-(((x - x0 + PI) % TAU - PI) / .55) ** 2)
    t1, t0 = T[1] + haut / L * q, T[0] - bas / L * q
    t = t1 + (t0 - t1) * w
    r = np.interp(t, *R) + arete * np.exp(-(((x - x0 + PI) % TAU - PI) / .16) ** 2)
    if k:
        r = r + amp * pli(x * k) * np.sin(PI * np.clip(w, .02, .98)) ** .5
    G = a + (b - a) * t[..., None] + (f * np.cos(x)[..., None] + l * np.sin(x)[..., None]) * r[..., None]
    return coque(G, mat, trim, tuple((a + b) / 2), ep, bord, .32, .18, -.5, m, n, True, (1, 1, 0, 0), True, fil=fil, angle=18)


def dome(c, n, R, P1, k=10, amp=.7, mat="noirci", trim="arete", m=56, r=12, ep=1.1, bord=1.0, haut=(0, 0, 1), aplat=1.0, phi0=.10, fil=(.9, .4)):
    """Calotte cannelee en eventail : P1(angle) = ouverture en radians, angle 0 = cote, PI/2 = vers haut."""
    e1, e2, n = cadre_(n, haut)
    t, w = np.linspace(0, TAU, m, endpoint=False)[None], np.linspace(0, 1, r)[:, None]
    p = phi0 + (P1(t) - phi0) * w
    q = R + amp * pli(t * k) * np.sin(PI * np.clip(w, 0, 1) ** .8 * .96 + .04) ** .7
    G = np.asarray(c, float) + n * (np.cos(p) * q * aplat)[..., None] + (e1 * np.cos(t)[..., None] + e2 * np.sin(t)[..., None]) * (np.sin(p) * q)[..., None]
    return coque(G, mat, trim, tuple(np.asarray(c, float) - n * R * .4), ep, bord, .34, .2, -.5, m, r, True, (0, 1, 0, 0), True, fil=fil, angle=18)


ZB = [94, 100, 106, 112, 120, 128, 135, 141, 146, 150]
RX = [18.0, 16.8, 16.2, 17.4, 20.4, 22.6, 22.8, 20.8, 16.8, 12.8]
RF = [15.0, 14.0, 13.8, 15.8, 19.4, 20.6, 19.4, 16.2, 12.8, 10.4]
RB = [14.6, 13.4, 13.0, 13.8, 15.4, 16.2, 16.0, 14.8, 12.8, 11.0]
ALIM = lambda z: np.interp(z, [106, 122, 132, 140, 148], [1.52, 1.46, 1.16, .92, .66])


def buste(a, z, off=0.0, e=2.35):
    """Point du buste de fer : angle (0 = devant, + = gauche), hauteur."""
    a, z = np.broadcast_arrays(np.asarray(a, float), np.asarray(z, float))
    rx, ry = np.interp(z, ZB, RX) + off, np.where(np.cos(a) > 0, np.interp(z, ZB, RF), np.interp(z, ZB, RB)) + off
    r = (np.abs(np.sin(a) / rx) ** e + np.abs(np.cos(a) / ry) ** e) ** (-1 / e)
    return np.stack([np.sin(a) * r, -1.0 - np.cos(a) * r, z], -1)


def plaque_(A0, A1, Z, off=.0, k=0.0, amp=.75, c0=0.0, mat="noirci", m=30, ep=1.1, bord=1.0, trim="arete", fil=(.9, .4), cotes=(1, 1, 1, 1), centre=(0, -1, 125)):
    """Tole du buste entre deux bords A0(z), A1(z), cannelee en eventail autour de l'angle c0."""
    z = np.asarray(Z, float)
    u = np.linspace(0, 1, m)[None]
    a = A0(z)[:, None] * (1 - u) + A1(z)[:, None] * u
    w = np.linspace(0, 1, len(z))[:, None]
    f = pli((a - c0) / ALIM(z)[:, None] * k * PI) * amp * np.sin(PI * np.clip(w * .86 + .07, 0, 1)) ** .6 if k else 0
    return coque(buste(a, z[:, None], off + f), mat, trim, centre, ep, bord, .34, .2, -.5, m, len(z), False, cotes, True, fil=fil, angle=18)


# ------------------------------------------------------------------ L'arme
def masse_armes():
    """Masse a sept ailettes : fer noirci, tranchant use, coeur de flamme en cage. Une ailette est cassee."""
    armes.matieres()
    L = []
    L.append(poutre([(0, 0, -44), (0, 0, -10), (0, 0, 34)], [1.7, 1.9, 2.3], [1.7, 1.9, 2.3], "bruni", (1, 0, 0), 2.6, 8, 10, 18))
    armes.poignee(L, -27, 14, 2.0, "cuirf", "laitf")
    armes.bagues(L, [(-44, 1.5, 3.0), (-28, 1.3, 3.0), (15.5, 1.3, 3.0), (24, 1.1, 3.1), (31, 1.9, 4.4)], "laitf", seg=12)
    L.append(plein([(2.0, 16.6), (6.6, 17.2), (7.8, 18.2), (6.6, 19.2), (2.2, 19.9)], 14, "noirci", 16))
    L.append(plein([(.02, -54), (2.2, -53), (4.2, -50), (3.8, -47), (2.0, -45.2)], 8, "noirci", 16))
    L.append(ferme_([(3.6, -51.2), (4.7, -50.8), (4.7, -49.4), (3.6, -49.0)], 8, "arete", 16))
    # Tete : coeur de feu, deux plateaux, sept ailettes ajourees
    L.append(net(tube([(0, 0, 34), (0, 0, 44), (0, 0, 56), (0, 0, 70)], [3.4, 3.9, 3.9, 3.2], 9, M["viol"]), 0))
    L.append(plein([(2.2, 31.5), (7.2, 32.4), (8.6, 34.0), (8.0, 35.8), (4.0, 37.5), (2.0, 37.6)], 14, "noirci", 16))
    L.append(plein([(2.0, 67.0), (5.0, 67.4), (7.4, 69.4), (7.8, 71.0), (6.4, 72.6), (3.4, 75.0), (3.8, 77.0), (2.4, 82.0), (.04, 92.0)], 8, "noirci", 14))
    L.append(ferme_([(3.2, 74.6), (4.6, 75.2), (4.6, 76.6), (3.2, 77.2)], 8, "laitf", 16))
    ent = [(3.0, 35.0), (8.2, 34.4), (11.6, 38.0), (18.2, 44.5), (22.0, 51.4), (18.6, 54.6), (19.4, 59.5), (13.0, 67.5), (7.0, 72.0), (3.0, 72.0)]
    cas = [(3.0, 35.0), (8.2, 34.4), (11.4, 38.0), (13.6, 43.5), (11.0, 46.0), (15.4, 49.5), (12.2, 53.0), (14.6, 58.0), (12.0, 64.0), (7.0, 72.0), (3.0, 72.0)]
    trou = [(7.2, 45.0), (11.6, 46.6), (13.8, 50.4), (12.8, 55.6), (9.6, 59.6), (7.0, 60.0), (6.2, 52.0)]
    for i in range(7):
        b = i * TAU / 7 + .2
        c, s = math.cos(b), math.sin(b)
        for q in forgee(cas if i == 4 else ent, 1.45, ("arete", "noirci", "viol"), () if i == 4 else (trou,), 640, 1.7, .80, .46):
            P = getV(q)
            setV(q, np.stack([P[:, 0] * c - P[:, 1] * s, P[:, 0] * s + P[:, 1] * c, P[:, 2]], 1))
            L.append(q)
        for z, r in ((37.0, 9.0), (69.0, 8.0)):
            L.append(net(H.blob((-s * r, c * r, z), (1.5, 1.5, 1.5), "laitf", sub=1), 16))
    for i in range(7):                                                             # le feu passe entre les ailettes
        b = (i + .5) * TAU / 7 + .2
        e = A3(-math.sin(b), math.cos(b), 0)
        l = (15, 22, 12, 19, 25, 14, 20)[i]
        L.append(lame_feu([e * 3.0 + (0, 0, 42), e * 8.5 + (0, 0, 47), e * 10.0 + (0, 0, 42 + l * .7), e * 7.5 + (0, 0, 42 + l), e * 10 + (0, 0, 42 + l * 1.35)], 2.0, "viol"))
    # Une faveur de tournoi, nouee sous la tete
    for s, l in ((1, 15), (-1, 21)):
        P = [(s * 1.0, 3.0, 26.5), (s * 2.6, 4.4, 24.0), (s * 3.4, 5.2, 26 - l * .6), (s * 5.0, 4.6, 26 - l)]
        L.append(ruban(P, 1.9, "tabard", "galon", (0, 0, 1), "auto", 0, .3, .4, 14, [1, 1, 1, .8], .5 * s, 7, (0, 12, 0)))
    L.append(ferme_([(2.4, 24.6), (3.5, 25.0), (3.7, 26.4), (3.4, 28.0), (2.4, 28.4)], 10, "tabard", 24))
    return L


def gant_fer(ferme):
    """Gantelet trop grand. Repere de la main droite : +X vers le coude, +Y le dos, Z vers le pouce."""
    L, k = [], 1.42
    q = lambda *p: A3(*p) * k
    L.append(tailler(poutre([q(8.6, 3.0, 0), q(4.0, 3.5, 0), q(-.4, 3.9, .1)], [4.8, 6.0, 5.8], [2.8, 3.0, 2.3], "noirci", (0, 1, 0), 3.4, 14, 7, 20), 3.2, .7))
    for i, (x, y, w, h) in enumerate(((6.6, 5.1, 5.0, .9), (3.9, 5.7, 5.7, 1.0), (1.2, 5.7, 5.9, .9))):          # trois lames sur le dos
        L.append(poutre([q(x, y - 1.0, -w / k * .98), q(x, y, -w / k * .5), q(x, y + .25, 0), q(x, y, w / k * .5), q(x, y - 1.0, w / k * .98)], [2.6], [h], ("bruni", "noirci", "bruni")[i], (0, 1, 0), 4, 10, 9, 20))
    # Manchette evasee
    x = np.linspace(0, TAU, 40, endpoint=False)[None]
    w = np.linspace(0, 1, 7)[:, None]
    r = np.interp(w, [0, .25, .7, 1], [11.6, 9.9, 7.4, 7.0]) + .55 * pli(x * 12) * np.sin(PI * np.clip(w, .02, .98))
    X_ = 24.5 + (10.5 - 24.5) * w + 3.0 * np.exp(-((np.minimum(np.abs(x - PI / 2), TAU - np.abs(x - PI / 2))) / .7) ** 2) * (1 - w)
    G = np.stack([X_ + 0 * x, np.sin(x) * r + 2.2 - .5 * (1 - w), np.cos(x) * r], 2)
    L.append(coque(G, "noirci", "arete", (18, 2.2, 0), 1.1, 1.1, .34, .2, -.5, 40, 7, True, (1, 0, 0, 0), True, fil=(1.0, .45), angle=18))
    b = np.linspace(0, TAU, 25)
    L.append(net(tube(np.stack([0 * b + 11.2, np.sin(b) * 7.7 + 2.2, np.cos(b) * 7.7], 1), 1.0, 6, M["laitf"]), 24))
    for i, (z, g) in enumerate(((3.45, 1.0), (1.05, 1.08), (-1.45, 1.02), (-3.85, .88))):
        if ferme:
            N = [q(-.6, 4.1, z), q(-4.7 * g, 2.5, z * 1.05), q(-4.3 * g, -2.3, z * 1.05), q(-.5, -3.7, z)]
        else:
            N = [q(-.4, 4.0, z), q(-5.4 * g, 4.4 - i * .3, z * 1.14), q((-9.0 + i * .3) * g, 1.2 - i * .4, z * 1.20), q((-9.4 + i * .8) * g, -3.4 - i * .2, z * 1.16)]
        for a, b, w0, w1 in zip(N, N[1:], (1.86, 1.68, 1.48), (1.74, 1.52, .62 if ferme else .35)):
            d = unit(b - a)
            u = np.cross(d, (0, 0, 1.0))
            h = unit(u if u @ (a + b) > 0 else -u)
            L.append(poutre([a + d * .4, a * .45 + b * .55, b - d * .1], [w0 * g, w0 * g * 1.02, w1 * g], [w0 * g, w0 * g * .98, w1 * g], "noirci", tuple(h), 3.6, 10, 4, 20))
            L.append(poutre([a + d * .9 + h * w0 * .8, a * .4 + b * .6 + h * w0 * .98], [w0 * .74 * g, w0 * .5 * g], [.75, .5], "bruni", tuple(h), 4, 8, 3, 20))
        for j_, (p, w) in enumerate(zip(N[:3], (2.05, 1.76, 1.52))):
            L.append(net(H.blob(tuple(p), (w * g, w * g, w * g * .92), "laitf" if j_ == 0 else "bruni", sub=1 if j_ else 2), 25))
    T = [q(6.6, 1.0, 3.6), q(3.6, -2.4, 5.2), q(0, -5.6, 3.6), q(-3.4, -5.2, 2.4)] if ferme else [q(6.6, 1.8, 3.6), q(3.6, -1.6, 6.2), q(-.4, -3.6, 7.6), q(-4.2, -4.4, 7.4)]
    for a, b, w0, w1 in zip(T, T[1:], (2.1, 1.85, 1.6), (1.9, 1.6, .5)):
        d = unit(b - a)
        h = unit(A3(0, -.3, 1) - d * (d @ A3(0, -.3, 1)))
        L.append(poutre([a + d * .4, a * .45 + b * .55, b], [w0, w0, w1], [w0, w0, w1], "noirci", tuple(h), 3.6, 10, 4, 20))
        L.append(net(H.blob(tuple(a), (w0 * 1.1,) * 3, "bruni", sub=1), 25))
    if not ferme:
        L += [net(H.blob(tuple(q(3.6, .4, 0)), (4.6, 2.0, 5.0), "viold", sub=2), 0)]
        for o in L:
            setV(o, getV(o) * -1)
            o.data.flip_normals()
    return [to_hand(o, -1 if ferme else 1) for o in L]


# ------------------------------------------------------------------ Le heaume
def heaume():
    T = []
    C = A3(0, -1.0, 169.0)
    RZ = lambda z: np.interp(z, [-14, -9, -4, 2, 7, 11, 13.6, 14.8], [10.6, 11.0, 11.8, 12.4, 11.8, 9.4, 5.6, .6])

    def pt(a, z, off=0.0, av=0.0):
        a, z = np.broadcast_arrays(np.asarray(a, float), np.asarray(z, float))
        r = RZ(z) + off
        return C + np.stack([np.sin(a) * r, -np.cos(a) * (r * 1.14 + av * np.maximum(np.cos(a), 0)), z], -1)
    a = np.linspace(-PI, PI, 48, endpoint=False)[None]
    ar = np.abs(a)
    w = np.linspace(0, 1, 9)[:, None]
    zb = np.interp(ar, [0, .8, 1.3, 2.0, PI], [5.8, 4.6, 2.6, -2.0, -4.5])
    z = 14.7 + (zb - 14.7) * w ** 1.0
    q = RZ(z)
    G = pt(a, z, .35 * pli(a * 12) * np.sin(PI * np.clip(w, .05, .95)) ** .6)
    T.append(coque(G, "noirci", "arete", tuple(C), 1.0, 1.1, .34, .2, -.5, 48, 9, True, (0, 1, 0, 0), True, fil=(.9, .4), angle=18))
    b = np.linspace(-.50, 2.45, 15)                                                 # crete
    R = lambda t: np.interp(t, [-.5, .4, PI / 2, 2.4], [15.0, 15.0, 15.4, 15.0])
    P = np.stack([0 * b, -np.cos(b + .10) * R(b), np.sin(b + .10) * (R(b) + .2)], 1)
    P = P[P[:, 2] > 4]
    T.append(poutre(C + P, [.9], [np.interp(k_, [0, .5, 1], [1.2, 2.6, 1.0]) for k_ in np.linspace(0, 1, 7)], "bruni", (0, .2, 1), 3.4, 10, 18, 20))
    # Nuque et joues
    x = np.linspace(.86, TAU - .86, 34)[None]
    w = np.linspace(0, 1, 8)[:, None]
    zz = np.interp(np.minimum(x, TAU - x), [.86, 1.3, 2.0, PI], [5.0, 3.4, -1.0, -3.5]) * (1 - w) + np.interp(np.minimum(x, TAU - x), [.86, 1.5, 2.2, PI], [-9.0, -12.0, -13.6, -13.0]) * w
    T.append(coque(pt(x, zz, -.9 + 1.8 * w ** 3 * (np.cos(x) < 0)), "bruni", "arete", tuple(C), .9, 1.0, .3, .18, -.4, 34, 8, False, (0, 1, 1, 1), True, fil=(.9, .4), angle=18))
    # Baviere : menton en proue
    x = np.linspace(-1.22, 1.22, 34)[None]
    w = np.linspace(0, 1, 10)[:, None]
    zz = (-6.4 + 3.4 * (x / 1.22) ** 2) * (1 - w) + (-15.5 + 1.5 * (x / 1.22) ** 2) * w
    G = pt(x, zz, 1.0 + .9 * np.sin(w * PI) - .4 * w, 3.4 * np.sin(np.clip(w * .8 + .2, 0, 1) * PI) ** .8 * np.exp(-(x / .42) ** 2) + 1.0)
    T.append(coque(G, "noirci", "arete", tuple(C + (0, 0, -8)), 1.1, 1.1, .34, .2, -.5, 34, 10, False, (1, 1, 1, 1), True, fil=(1.0, .45), angle=18))
    # Visiere relevee, en deux lames, fente de vue entre les deux
    pv, th = C + (0, 0, 2.2), math.radians(62)

    def vis(h, x):
        z = 6.5 - 16.0 * h
        p = np.interp(h, [0, .25, .52, .78, 1], [0, 2.0, 7.0, 5.2, 1.5])
        r = 13.3 - .8 * np.abs(h - .4)
        X = np.sin(x) * r
        Y = -np.sign(np.cos(x)) * np.abs(np.cos(x)) ** .85 * (r * 1.14 + p * np.clip(np.cos(x), 0, 1) ** 1.6)
        Z = z - 2.2
        return pv + np.stack([X, Y * math.cos(th) + Z * math.sin(th), -Y * math.sin(th) + Z * math.cos(th)], -1)
    x = np.linspace(-1.42, 1.42, 40)[None]
    T.append(coque(vis(np.linspace(0, .27, 5)[:, None] + .03 * np.cos(x * 2), x), "bruni", "arete", tuple(C + (0, 0, 4)), .9, .8, .3, .18, -.4, 40, 5, False, (1, 1, 1, 1), True, angle=18))
    w = np.linspace(.36, 1, 10)[:, None]
    G = vis(w + .03 * np.cos(x * 2), x)
    G = G + unit(G - C) * (.40 * pli(x * 9) * np.sin(PI * (w - .36) / .64) ** .7)[..., None]
    T.append(coque(G, "noirci", "arete", tuple(C + (0, 0, 4)), 1.0, 1.0, .34, .2, -.5, 40, 10, False, (1, 1, 1, 1), True, fil=(.9, .4), angle=18))
    for s in (1, -1):                                                              # ouies et pivots
        for i in range(4):
            p0, p1 = vis(np.array(.60 + .02 * i), np.array(s * (.34 + .17 * i))), vis(np.array(.84), np.array(s * (.34 + .17 * i)))
            nn = unit((p0 + p1) / 2 - C - (0, 0, 5))
            T.append(poutre([p0 + nn * .9, (p0 + p1) / 2 + nn * 1.3, p1 + nn * .9], [.25, .55, .25], [.5], "viol", tuple(nn), 3, 6, 5, 20))
        T += dans([plein([(3.6, -1.0), (4.0, 0), (3.4, 1.2), (1.6, 1.5), (1.4, 2.4), (.02, 2.8)], 14, "laitf", 18)], C + (s * 13.2, -.6, 2.0), (s, 0, 0))
    # Dedans : le noir, puis le feu, puis un regard
    T.append(net(H.blob(tuple(C + (0, .8, -1.5)), (10.2, 11.0, 11.5), "viold", sub=3), 0))
    for s in (1, -1):
        e = C + (s * 3.9, -11.2, .4)
        T.append(poutre([e + (-s * 2.7, -.1, -1.5), e + (-s * .9, -.7, -.5), e + (s * 1.2, -.4, .7), e + (s * 2.9, .9, 2.3)], [.12, .95, .80, .06], [.55], "violc", (0, -1, .05), 3, 8, 9, 0))
    F = [((-7.6, -7.0, -7), (-9.0, -10.5, -1), (-8.0, -12.5, 5), (-9.0, -14.5, 11), 1.9), ((7.8, -7.0, -7), (9.2, -10.5, 0), (8.0, -12.8, 6), (9.8, -14.0, 13.5), 2.1), ((-3.4, -9.0, -9), (-4.6, -12.6, -5.2), (-2.6, -12.8, -2.6), (-3.6, -13.0, .2), 1.5),
         ((3.6, -9.0, -9), (4.8, -12.6, -5.4), (2.8, -12.8, -3.0), (4.0, -13.0, -.4), 1.5), ((0, -9.6, -8), (.4, -12.8, -5.0), (-.6, -13.0, -1.6), (.5, -13.2, 2.2), 1.6), ((-4.5, -10, 2), (-5.2, -13.2, 5), (-3.4, -16.2, 9), (-4.6, -17.6, 15.5), 1.7),
         ((4.0, -10, 2), (4.8, -13.4, 5), (3.0, -16.4, 10), (4.6, -18.0, 18), 1.9), ((0, -10, 3), (.4, -14, 6), (-1.0, -17, 11), (.8, -19, 19), 2.0)]
    for i, (p0, p1, p2, p3, r) in enumerate(F):
        T.append(lame_feu([C + p0, C + p1, C + p2, C + p3], r, "violc" if i in (4, 7) else "viol"))
    # Panache de tournoi, mange aux mites
    g = np.random.default_rng(74)
    c0, c1 = A3(.150, .085, .150), A3(.420, .330, .420)
    p = C + (0, 7.0, 13.6)
    T += dans([plein([(2.0, -2), (2.4, 0), (1.7, 2.4), (2.3, 3.6), (1.6, 4.2)], 9, "laitf", 18)], p, (0, .55, 1))
    H_ = []
    for i in range(22):
        a = g.uniform(-1, 1)
        l = g.uniform(17, 34) * (1 - .25 * abs(a))
        P = [p + (a * .8, .8, 3.0), p + (a * 3.5, 4.5, 9.0 + 2.0 * g.uniform(-1, 1)), p + (a * 7.0, 11.5, 6.0 - l * .12), p + (a * 8.5 + g.uniform(-1.5, 1.5), 15.0 + g.uniform(-1, 2), 2.0 - l * .62), p + (a * 9.0 + g.uniform(-2, 2), 14.0 + g.uniform(-1, 3), -l)]
        c = c0 * g.uniform(.7, 1.3)
        H_.append(tag(meche4(P, g.uniform(1.8, 3.0), c, c + (c1 - c) * g.uniform(.4, 1), 12, (.35, .8, 1, .9, .10), dehors=(0, 1, .3), ep=.35, vrille=g.uniform(-.7, .7), fourche=g.uniform(0, .5)), "hair"))
    return [tag(q, "head") for q in T] + H_


def gant_mou(c, d, n, mat, s=1.0, seed=0):
    """Gant jete au sol, ramasse, pendu a la ceinture."""
    g = np.random.default_rng(seed)
    d, n = unit(d), unit(n)
    u = np.cross(d, n)
    c = A3(*c)
    L = [poutre([c, c + d * 3 * s, c + d * 5.0 * s, c + d * 9.5 * s], [2.9 * s, 2.3 * s, 2.0 * s, 2.7 * s], [.9 * s, .9 * s, .8 * s, .7 * s], mat, tuple(n), 3, 10, 9, 24)]
    for i in range(4):
        b = c + d * 9.0 * s + u * (i - 1.5) * 1.35 * s
        w = g.uniform(-.25, .25)
        L.append(poutre([b, b + (d + u * (i - 1.5) * .12 + n * .10) * 3.0 * s, b + (d + u * ((i - 1.5) * .16 + w) - n * .15) * (5.6 - abs(i - 1.3) * .5) * s], [.68 * s, .66 * s, .40 * s], [.55 * s], mat, tuple(n), 3, 7, 6, 24))
    b = c + d * 6.0 * s + u * 2.2 * s
    L.append(poutre([b, b + (d * .8 + u * .9) * 2.4 * s, b + (d * 1.3 + u * .7) * 3.8 * s], [.75 * s, .7 * s, .4 * s], [.6 * s], mat, tuple(n), 3, 7, 5, 24))
    L.append(poutre([c + d * 1.0 * s, c + d * 1.9 * s], [3.2 * s, 2.9 * s], [1.15 * s], "galon", tuple(n), 3, 10, 2, 24))
    return L


# ------------------------------------------------------------------ Champion
def champion74():
    reset()
    rig("Manny")
    matieres_ferrante()
    bd.PLANS.clear()
    bd.PLANS.update(tabard=6.0, tabardd=6.0, tabardb=6.0, cuirf=4.5)
    o = []
    k = Chair(o, "homme", {"chest": 1.05}, poing=True)
    g = np.random.default_rng(74)
    T = heaume()
    log("heaume")
    # Le vide : une lueur sombre a la place du corps
    x = np.linspace(-PI, PI, 32, endpoint=False)[None]
    z = np.linspace(147, 92, 14)[:, None]
    o.append(tag(coque(buste(x, z, -3.4 + .8 * np.sin(x * 5 + z * .5)), "viold", None, (0, -1, 120), .2, .3, .1, .1, 0, 32, 14, True, (0, 0, 0, 0), angle=0), "auto"))
    # Plastron cannele, fendu
    V = np.linspace(0, 1, 24)
    Z = 147.5 - 38.0 * V
    fc = np.interp(V, [0, .10, .22, .34, .44, .55, .66, .78, .90, 1], [-.34, -.16, -.27, -.01, -.13, .12, -.03, .15, .04, .10])
    fw = np.interp(V, [0, .12, .35, .60, .85, 1], [.02, .06, .115, .10, .055, .02])
    ci, wi = (lambda z: np.interp(z, Z[::-1], fc[::-1])), (lambda z: np.interp(z, Z[::-1], fw[::-1]))
    o.append(tag(plaque_(lambda z: ci(z) + wi(z), lambda z: ALIM(z), Z, 0, 3.0, m=32), "chest"))
    o.append(tag(plaque_(lambda z: -ALIM(z), lambda z: ci(z) - wi(z), Z, 0, 3.0, m=32), "chest"))
    o.append(tag(plaque_(lambda z: PI - ALIM(z) - .05, lambda z: PI + ALIM(z) + .05, np.linspace(148, 107, 12), 0, 0, c0=PI, m=26, fil=None), "chest"))
    for i, b in enumerate((8, 12, 16)):                                             # le feu leche la fente
        q0 = buste(ci(Z[b]), Z[b], -1.0)
        o.append(tag(lame_feu([q0, q0 + (0, -3.2, 2.0), q0 + (g.uniform(-1, 1), -4.2, 5.5), q0 + (g.uniform(-1.5, 1.5), -3.6, 9.0 + i)], 1.25, "violc" if i == 1 else "viol"), "chest"))
    for a0, z0, sa, n_ in ((-.30, 133, -1, 6), (.10, 126, 1, 5), (-.04, 121, -1, 4)):     # felures filles
        P, A_, z_ = [], a0, z0
        for i in range(n_):
            P.append(buste(A_, z_, 1.75))
            A_, z_ = A_ + sa * g.uniform(.05, .13), z_ + g.uniform(-1.6, 2.6)
        P = np.array(P)
        o.append(tag(fissure(P, unit(P - A3(0, -1, 125)), .34), "chest"))
    # Dossiere de ventre en pointe et arret de lance
    x = np.linspace(-1.42, 1.42, 40)[None]
    w = np.linspace(0, 1, 9)[:, None]
    zt = 112.5 + 9.5 * np.exp(-(x / .45) ** 2) + 1.5 * (x / 1.42) ** 2
    zz = zt + (105.5 - zt) * w
    G = buste(x, zz, 1.7 + .55 * pli(x * 11) * np.sin(PI * np.clip(w * .85 + .1, 0, 1)) ** .6 + .8 * w ** 4)
    o.append(tag(coque(G, "bruni", "arete", (0, -1, 110), 1.0, 1.0, .34, .2, -.5, 40, 9, False, (1, 1, 1, 1), True, fil=(.9, .4), angle=18), "chest"))
    p = buste(-.80, 131, 1.2)
    n = unit(p - A3(0, -1, 131))
    for q in (poutre([p, p + n * 5.0, p + n * 9.0 + (0, 0, 1.4)], [1.3, 1.2, 1.7], [1.4, 1.3, 1.0], "laitf", (0, 0, 1), 4, 8, 6, 20), poutre([p + (0, 0, 3), p - (0, 0, 3.5)], [1.9, 1.7], [1.4], "laitf", tuple(n), 4, 8, 3, 20), *[net(H.blob(tuple(p + n * 1.3 + (0, 0, s * 2.0)), (.65,) * 3, "arete", sub=1), 16) for s in (1, -1)]):
        o.append(tag(q, "chest"))
    # Gorgerin
    x = np.linspace(-PI, PI, 36, endpoint=False)[None]
    for z0, z1, r0, r1, m_ in ((157.5, 151, 13.2, 14.2, "noirci"), (153.0, 145.0, 14.6, 18.6, "bruni")):
        w = np.linspace(0, 1, 5)[:, None]
        r = r0 + (r1 - r0) * w ** 1.6
        o.append(tag(coque(np.stack([np.sin(x) * r * 1.04, -.4 - np.cos(x) * r * 1.02, z0 + (z1 - z0) * w - 2.2 * np.exp(-(x / .6) ** 2) * w], 2), m_, "arete", (0, 0, 150), 1.0, 1.0, .34, .2, -.4, 36, 5, True, (1, 1, 0, 0), True, fil=(.9, .4), angle=18), "chest"))
    o += [tag(q, "chest") for q in langues((0, 0, 150), 12, 8, 7, 3, ouvre=1.0)]
    # Tabard dechire : reste du cote gauche, tout le dos
    ro = lambda z: .50 + .10 * np.sin(z * .55) + .09 * np.sin(z * 1.7 + 1) + .28 * sstep(118, 106, z)
    x, zz = np.linspace(0, 1, 26)[None], np.linspace(149, 101, 26)[:, None]
    A_ = ro(zz) * (1 - x) + (ALIM(zz) + .05) * x
    o.append(tag(coque(buste(A_, zz, 2.8 + .50 * pli(x * 11 + zz * .03) + .7 * sstep(112, 104, zz)), "tabard", "galon", (0, 0, 125), .5, 1.1, .2, .14, -.3, 22, 24, False, (0, 0, 0, 1), True, fil=(1.4, .5), angle=30), "chest"))
    x = np.linspace(0, 1, 56)[None]
    A_ = PI + (x * 2 - 1) * (ALIM(zz) + .02)
    b_ = coque(buste(A_, zz, 3.4 + (.30 + .95 * sstep(144, 104, zz)) * pli(x * 36 + 1.6 * (x - .5) * np.sin(zz * .10)) + .7 * np.exp(-(((zz - 136) + 22 * np.abs(x - .5)) / 3.5) ** 2) + .7 * sstep(112, 104, zz)), "tabardd", "galon", (0, 0, 125), .5, 1.1, .2, .14, -.3, 44, 16, False, (0, 0, 1, 1), True, fil=(1.4, .5), angle=30)
    o.append(tag(b_, "chest"))
    log("cuirasse")
    # Taille : sangles et feu dans le vide, puis braconniere en quatre lames
    for a_ in (-1.15, -.45, .35, 1.1, 2.2, -2.2):
        o.append(tag(poutre([buste(a_, 108, .6), buste(a_, 104, -.4), buste(a_, 100, .8)], [1.5], [.4], "cuirf", tuple(unit(buste(a_, 104) - A3(0, -1, 104))), 4, 8, 6, 20), "belly"))
    for i in range(9):
        a_ = -PI + (i + .5) * TAU / 9
        q0 = buste(a_, 102, -2.0)
        e = unit((q0 - A3(0, -1, 102)) * (1, 1, 0))
        o.append(tag(lame_feu([q0, q0 + e * 2.6 + (0, 0, 2), q0 + e * 2.2 + (0, 0, 5), q0 + e * 3.6 + (0, 0, 8.5)], 1.3, "viol"), "belly"))
    x = np.linspace(-PI, PI, 40, endpoint=False)[None]
    cone = lambda x, z, off=0.0: np.stack([np.sin(x) * (np.interp(z, [40, 60, 90, 103], [32, 29.5, 23.0, 17.6]) + off), -1.2 - np.cos(x) * (np.interp(z, [40, 60, 90, 103], [30, 27.0, 20.0, 15.0]) + off), z + 0 * x], 2)
    for i, z0 in enumerate((102.5, 98.5, 94.5, 90.5)):
        w = np.linspace(0, 1, 4)[:, None]
        o.append(tag(coque(cone(x, z0 - 5.4 * w, .9 * w + .25 * pli(x * 13)), ("bruni", "noirci")[i % 2], "arete", (0, -1, 95), .8, .7, .3, .18, -.4, 40, 4, True, (0, 1, 0, 0), True, angle=18), "pelvis"))
    # Tassettes en lames
    for s in (1, -1):
        for i in range(4):
            u, w = np.linspace(-1, 1, 20)[None], np.linspace(0, 1, 4)[:, None]
            z0 = 87.5 - 6.6 * i
            z = z0 - (8.4 + (3.6 * (1 - u ** 2) if i == 3 else 1.2 * (1 - u ** 2))) * w
            a_ = s * (.86 + u * (.52 - .02 * i))
            f = .45 * pli((u + 1) * PI * 4) * np.sin(PI * np.clip(w, .05, .95))
            o.append(tag(coque(cone(a_, z, 1.6 + 1.3 * w + f), ("noirci", "bruni")[i % 2], "arete", (0, -1, 75), .9, .8, .32, .18, -.4, 20, 4, False, (0, 1, 1, 1), True, fil=(.7, .35) if i == 3 else None, angle=18), "skirt"))
            for u_ in (-.82, .82):
                p = cone(np.array([[s * (.86 + u_ * .5)]]), np.array([[z0 - 2.0]]), 3.2)[0, 0]
                o.append(tag(net(H.blob(tuple(p), (.75,) * 3, "laitf", sub=1), 16), "skirt"))
        for i in range(3):                                                         # flancs, plus courts
            u, w = np.linspace(-1, 1, 16)[None], np.linspace(0, 1, 4)[:, None]
            z = 87.5 - 6.6 * i - (8.4 + 1.6 * (1 - u ** 2)) * w
            o.append(tag(coque(cone(s * (1.92 + u * .50), z, .9 + 1.3 * w + .4 * pli((u + 1) * PI * 4) * np.sin(PI * np.clip(w, .05, .95))), ("noirci", "bruni")[i % 2], "arete", (0, -1, 75), .9, .8, .32, .18, -.4, 16, 4, False, (0, 1, 1, 1), True, angle=18), "skirt"))
    # Pans du tabard
    ch, ch2 = dechire(16, 74, (.5, 7.0), 3), dechire(26, 12, (.5, 9.0), 5)
    wv = lambda P: .30 * np.clip((96 - P[:, 2]) / 50, 0, 1)
    f = lambda q, w_: ((q * 2 - 1) * (8.0 + 3.0 * w_), -1.2 - np.interp(99 - 56 * w_, [40, 60, 90, 103], [31.5, 28.0, 21.0, 16.0]) - 2.4 - .95 * pli(q * 12 + 1 + .6 * w_) * w_ ** .7 + .02 * ((q * 2 - 1) * 9) ** 2, 99 - (58 - ch(q)) * w_)
    a_ = pan(f, "tabard", "galon", 26, 26, .55, 1.1, (0, 30, 70), "skirt", wv, (0, 0, 1, 1), "tabardb", (1.4, .5), 22, 22)
    o.append(a_)
    f = lambda q, w_: ((q * 2 - 1) * (15.0 + 6.5 * w_), -1.2 + np.interp(100 - 66 * w_, [34, 60, 90, 103], [35, 29.0, 22.0, 17.0]) + 2.9 + 1.5 * pli(q * 31 + 1.2 * w_) * w_ ** .7 - .012 * ((q * 2 - 1) * 15) ** 2 * (1 - .4 * w_), 100 - (66 - ch2(q)) * w_)
    o.append(pan(f, "tabard", "galon", 40, 26, .55, 1.1, (0, -30, 80), "cape", wv, (0, 0, 1, 1), "tabardb", (1.4, .5), 34, 24))
    for q, nom, h in ((b_, "tabardd", .50),):
        at = np.empty(len(q.data.vertices) * 3, np.float32)
        q.data.attributes["uvm"].data.foreach_get("vector", at)
        at = at.reshape(-1, 3).max(0)
        embleme(nom, "hautegarde", (at[0] * .5, at[1] * h), 30, (.42, .33, .20), .0, .8, .62)
    # Ceinture et gants ramasses
    w = np.linspace(0, 1, 4)[:, None]
    o.append(tag(coque(cone(x, 97.5 + 3.0 * np.sin(x) - 4.6 * w, 4.4), "cuirf", "laitf", (0, -1, 95), .8, .6, .25, .15, -.4, 40, 4, True, (1, 1, 0, 0), True, angle=24), "pelvis"))
    for i in range(13):
        a_ = -PI + (i + .5) * TAU / 13
        p = cone(np.array([[a_]]), np.array([[95.2 + 3.0 * math.sin(a_)]]), 5.6)[0, 0]
        e = unit((p - A3(0, -1.2, p[2])) * (1, 1, 0))
        o.append(tag(poutre([p + (0, 0, 2.0), p, p - (0, 0, 2.0)], [1.0, 1.7, 1.0], [.6], "laitf", tuple(e), 3.0, 8, 5, 20), "pelvis"))
    for a_, mat, s, dz, sd in ((1.62, "cuirc", 1.20, -3, 1), (1.98, "linge", 1.10, -1.5, 2), (-1.50, "cuirf", 1.18, -3, 3)):
        p = cone(np.array([[a_]]), np.array([[90.0 + dz]]), 7.0)[0, 0]
        e = unit((p - A3(0, -1.2, p[2])) * (1, 1, 0))
        o += [tag(q, "skirt", .15) for q in gant_mou(p, (0, 0, -1) + e * .20, e, mat, s, sd)]
        o.append(tag(net(tube(spline([p - (0, 0, 1.0), p + e * .8 + (0, 0, 2.5), p - e * .6 + (0, 0, 6.0)], 8), .45, 5, M["cuirf"]), 24), "skirt", .15))
    log("braconniere")
    # Epaules : grande-garde a gauche, spaliere brisee a droite
    n = unit(A3(.74, -.16, .66))
    c = k.a + (2.6, -.6, -1.0)
    k.membre(dome(c, n, 16.4, lambda t: 1.46 + .22 * np.sin(t + .3) ** 2 + .16 * np.cos(t * 2), 11, .95, m=56, r=10, ep=1.3, bord=1.3, haut=(0, 0, 1)), "pad_l", "l")
    for q in dans([plein([(5.4, -1.0), (5.8, .2), (4.8, 1.4), (3.0, 1.9), (2.6, 3.4), (1.2, 4.6), (.02, 7.6)], 12, "laitf", 16), *boulons(6, 4.3, 1.6, .55, "arete")], c + n * 16.6, n):
        o.append(tag(q, "pad_l"))
    u, w = np.linspace(-1, 1, 26)[None], np.linspace(0, 1, 9)[:, None]                 # haute-piece : l'aile qui garde le cou
    a_ = -.25 + u * 1.15
    G = np.stack([15.6 + 3.8 * w - 3.2 * (1 - np.cos(a_)) * 1.6 + .5 * pli(u * 12) * w, -4.0 - np.sin(-a_) * -14.0 * (1 + .1 * w), 150.0 + 15.5 * w * (1 - .62 * np.abs(u) ** 2.4) - 3.0 * u ** 2], 2)
    o.append(tag(coque(G, "bruni", "arete", (0, -2, 150), 1.1, 1.2, .34, .2, -.5, 26, 9, False, (0, 1, 1, 1), True, fil=(1.0, .45), angle=18), "pad_l"))
    br = dechire(18, 5, (.0, .55), 0)
    n = unit(A3(-.76, -.10, .62))
    c = k.a * (-1, 1, 1) + (-1.8, -.4, -1.0)
    o.append(tag(dome(c, n, 13.6, lambda t: 1.52 + .10 * np.cos(t * 2) - .75 * np.exp(-((((t - 5.2 + PI) % TAU) - PI) / .30) ** 2) - .38 * np.exp(-((((t - 4.6 + PI) % TAU) - PI) / .18) ** 2), 9, .85, m=56, r=9, ep=1.2, bord=1.1, haut=(0, 0, 1)), "pad_r"))
    o.append(tag(dome(c + n * .4, n, 10.4, lambda t: 1.35 + 0 * t, 0, 0, "viold", None, m=24, r=6, ep=.2, bord=.2, fil=None), "pad_r"))
    for q in dans([plein([(3.2, -.6), (3.4, .4), (2.6, 1.6), (1.0, 2.2), (.02, 2.4)], 10, "laitf", 16)], c + n * 13.8, n):
        o.append(tag(q, "pad_r"))
    # Bras : canons, coudieres a aile, avant-bras. Entre les pieces, du feu.
    for s, ct in ((1, "l"), (-1, "r")):
        k.membre(net(tube([k.a, k.a * .5 + k.b * .5, k.b, k.b * .5 + k.c * .5, k.c], [5.6, 5.2, 5.4, 4.8, 4.4], 9, M["viold"]), 0), "auto", ct)
        for i, (t0, t1, r) in enumerate(((.62, .90, 11.4), (.46, .72, 10.4), (.30, .56, 9.4)) if s > 0 else ((.52, .78, 10.0), (.36, .62, 9.2))):
            k.membre(canon(k.b, k.a, (t0, t1), ([t0, t1], [r, r + .4]), ("bruni", "noirci")[i % 2], 0, n=4, m=32, ep=.9, bas=1.5, x0=1.3), "upperarm_l", ct)
        for q in langues(k.b + (0, 0, -3), 15, 7.0, 6, 7 + s, ouvre=.9):
            k.membre(q, "lowerarm_l", ct)
        ext = unit(A3(.82, .52, .08))
        for q in (dome(k.b + ext * .5, ext, 8.6, lambda t: 1.36 + .10 * np.cos(t * 2), 8, .6, "noirci", m=40, r=7), *dans([plein([(2.4, -.4), (2.6, .5), (1.4, 1.6), (.02, 3.8)], 8, "laitf", 16)], k.b + ext * 8.9, ext)):
            k.membre(q, "lowerarm_l", ct)
        u, w = np.linspace(-1, 1, 24)[None], np.linspace(0, 1, 7)[:, None]                 # aile de coudiere
        d1, d2 = unit(A3(.30, -.50, .80)), unit(A3(.25, -.86, -.42))
        cc = k.b + A3(2.8, -5.0, 0)
        side = unit(np.cross(d1, d2))
        side = side if side @ A3(1, .2, .1) > 0 else -side
        an = u * 1.05
        dd = d2[None, None] * np.cos(an)[..., None] + unit(d1 - d2 * (d1 @ d2))[None, None] * np.sin(an)[..., None]
        G = cc + side * (5.0 - 1.2 * w ** 2 + .35 * pli(u * 14) * w)[..., None] + dd * (2.0 + (9.6 - 2.2 * u ** 2) * w)[..., None]
        k.membre(coque(G, "bruni", "arete", tuple(cc - side * 20), .9, .9, .32, .18, -.4, 24, 7, False, (0, 1, 1, 1), True, fil=(.8, .35), angle=18), "lowerarm_l", ct)
        k.membre(canon(k.c, k.b, (.18, .82), ([.18, .5, .82], [6.6, 8.2, 8.7]), "noirci", 10, .5, n=7, m=44, haut=1.5, x0=1.2), "lowerarm_l", ct)
        sangle(k, k.c, k.b, .50, 10.0, ct, "lowerarm_l", 2.6)
    o += gant_fer(True) + gant_fer(False)
    log("bras")
    # Jambes
    k.membre(net(tube([k.h, k.h * .5 + k.g * .5, k.g, k.g * .5 + k.p * .5, k.p, k.p - (0, 3, 3)], [7.4, 7.0, 6.2, 6.0, 4.8, 4.0], 10, M["viold"]), 0), "auto")
    k.membre(canon(k.g, k.h, (.13, .84), ([.13, .5, .84], [10.0, 11.8, 12.2]), "noirci", 9, .5, n=6, m=40, bas=2.0), "thigh_l")
    k.membre(canon(k.g, k.h, (.09, .20), ([0, 1], [10.4, 12.0]), "bruni", 0, n=4, m=32, ep=.8, bas=1.0), "thigh_l")
    kn = unit(A3(.10, -1, .06))
    for q in (dome(k.g + kn * 2.6, kn, 9.8, lambda t: 1.30 + .14 * np.cos(t * 2 + PI), 9, .7, "noirci", m=46, r=8, aplat=1.10), *dans([plein([(2.8, -.6), (3.0, .5), (1.6, 1.8), (.02, 4.6)], 8, "laitf", 16)], k.g + kn * 13.6, kn)):
        k.membre(q, "calf_l")
    u, w = np.linspace(-1, 1, 26)[None], np.linspace(0, 1, 7)[:, None]                     # aile de genouillere, dehors
    an = u * 1.25
    G = k.g + np.stack([9.6 + .6 * np.cos(an) - 1.6 * w ** 2 + .35 * pli(u * 14) * w, 1.0 + np.cos(an) * (1.5 + 9.0 * w) - 2.0, np.sin(an) * (3.0 + 7.4 * w)], 2)
    k.membre(coque(G, "bruni", "arete", tuple(k.g), .9, .9, .32, .18, -.4, 26, 7, False, (0, 1, 1, 1), True, fil=(.8, .35), angle=18), "calf_l")
    for q in langues(k.g + (0, 5.5, -4), 16, 6.0, 5, 9, (0, .25, 0), ouvre=.8):
        k.membre(q, "calf_l")
    RJ = ([.06, .12, .22, .50, .70, .84], [8.6, 7.3, 7.2, 10.0, 10.9, 9.4])
    k.membre(canon(k.p, k.g, (.07, .80), RJ, "noirci", 7, .45, n=9, m=40, haut=1.0, arete=1.7), "calf_l", "l")
    k.membre(canon(k.p, k.g, (.07, .46), RJ, "noirci", 7, .45, n=8, m=40, haut=4.0, arete=1.7), "calf_l", "r")            # greve droite fendue en deux, on voit au travers
    k.membre(canon(k.p, k.g, (.60, .80), RJ, "noirci", 7, .45, n=5, m=40, haut=1.0, bas=-4.0, arete=1.7), "calf_l", "r")
    for t_, r_ in ((.30, 10.0), (.62, 12.6)):
        sangle(k, k.p, k.g, t_, r_, "l", "calf_l", 1.15)
    sangle(k, k.p, k.g, .24, 9.2, "r", "calf_l", 1.15)
    for i in range(2):                                                               # lames sous la genouillere
        k.membre(canon(k.p, k.g, (.77 + .07 * i, .88 + .07 * i), ([0, 1], [11.4 - .8 * i] * 2), ("bruni", "noirci")[i % 2], 0, n=3, m=24, ep=.6, bord=.6, bas=1.4), "calf_l")
    for q in langues(k.p + (k.g - k.p) * .42, 17, 8.0, 7, 21, ouvre=.95):
        k.membre(q, "calf_l", "r")
    for ct in "lr":
        eperon(k, ct)
    for t_ in (.44, .60):
        d_, f_, l_ = repere(k.p, k.g)
        for b in (1.5, -1.5):
            nn = f_ * math.cos(b) + l_ * math.sin(b)
            q0 = k.p + (k.g - k.p) * .52 + nn * 10.4
            if t_ < .5:
                k.membre(poutre([q0 - d_ * 5.5 + nn * .8, q0 + nn * .2, q0 + d_ * 5.5 + nn * .8], [1.2], [.4], "cuirf", tuple(nn), 4, 8, 5, 20), "calf_l", "r")
    # Sabatons en patte d'ours
    x0, e = k.p[0], k.e
    v = Vol((x0 - 12, e[1] - 13, -1), (x0 + 14, 11, 16), .5)
    D = v.full(ell((e[0] + .4, e[1] + 1.0, 2.6), (8.4, 9.0, 5.8)))
    D = smin(D, v.full(limb([(x0, 2.0, 5.0), (x0 + .4, -5.0, 4.8), (e[0], e[1] + 2, 3.2)], [6.2, 6.6, 6.6], 3)), 3.0)
    D = smin(D, v.full(limb([(x0, 1.5, 6), (x0, .8, 13)], [6.0, 6.0], 2)), 2.0)
    sc = ((-v.Y + .30 * np.abs(v.X - x0) ** 1.3 * .5) / 3.6) % 1.0
    D = D + 1.0 * (1 - sc) * sstep(3.0, -1.0, v.Y) - .3
    D = np.maximum(D, .2 - v.Z)
    q = v.mesh(np.broadcast_to(D, v.n).astype(np.float32).copy(), M["noirci"], 3000)
    k.membre(net(tailler(q, 2.6, .35, 18, 2), 18), "foot_l")
    k.membre(net(tube([(e[0] - 7.6, e[1] + 1.5, 1.2), (e[0] - 6.6, e[1] - 4.6, 1.2), (e[0] + .4, e[1] - 8.6, 1.2), (e[0] + 7.4, e[1] - 4.6, 1.2), (e[0] + 8.4, e[1] + 1.5, 1.2)], .9, 6, M["arete"]), 24), "foot_l")
    log("jambes")
    o += [to_hand(q, -1) for q in masse_armes()]
    log("corps")
    return o, T


if __name__ == "__main__":
    point_entree(globals(), 74, masse_armes, matieres_ferrante)
