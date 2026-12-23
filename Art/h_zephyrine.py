"""Zephyrine, la Marionnettiste : perruque poudree de travers, robe de scene bleu nuit coupee court devant, traine en rideau de theatre, pantalon raye, un fil d'argent a chaque doigt (voir CHAMPIONS_60.md, 39).

Lancer : pool.ps1 'h_zephyrine:croquis39' | 'h_zephyrine:champion39' | 'h_zephyrine:arme39'
Pantin, sa poupee, est modelee ici (fonction pantin) et exportee par pantin.py.
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from lot30 import *
from h_ferreol import anneau_membre
from h_grimald import bilan, drape, fonte, rapiece
from h_marla import sourire
from h_perle import _noeuds, cadre_, couture_, couture_m, irise, morceau, piece_, pose_, trapeze, use_

brancher(sys.modules[__name__])
_coque = bd._coque
SQUELETTE = "Quinn"
TEINT = (.690, .535, .480)
POUDRE, POUDREC = A3(.560, .550, .580), A3(.900, .890, .900)
CHATAIN, CHATAINC = A3(.060, .026, .018), A3(.200, .085, .045)


_tube = tube


def tube(P, r, seg=8, mat=None):
    """Comme blib.tube, avec un profil de rayons de n'importe quelle longueur."""
    P = np.asarray(P, float)
    if not np.isscalar(r) and len(r) != len(P):
        r = np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(r)), r)
    return _tube(P, r, seg, mat)


# ------------------------------------------------------------------ Matieres
def matieres_():
    matieres()
    N = dict(genre=None)
    mk("argent", (.520, .560, .650), .24, .95, lo=.5, hi=1.7, edge=2.0, scale=.05, ao=6, bump=.05, cavity=.95, **N)
    mk("argentp", (.250, .280, .370), .34, .95, lo=.42, hi=1.9, edge=2.2, scale=.05, ao=7, bump=.10, cavity=1.0, **N)
    mk("laqueb", (.018, .030, .130), .18, .10, lo=.5, hi=1.8, edge=2.0, scale=.06, ao=6, bump=.04, cavity=.95, **N)
    mk("laquew", (.660, .640, .620), .20, .0, lo=.55, hi=1.35, edge=1.4, scale=.06, ao=6, bump=.04, cavity=.9, **N)
    mk("roil", (.030, .090, .480), .20, .05, lo=.5, hi=1.6, edge=1.8, scale=.06, ao=5, bump=.04, cavity=.9, **N)
    mk("carton", (.620, .540, .380), .80, .0, lo=.5, hi=1.4, edge=1.3, scale=.06, ao=5, bump=.10, cavity=.8, **N)
    mk("fils", (.700, .760, .950), .22, .6, emis=.10, lo=.7, hi=1.4, edge=1.2, scale=.05, ao=3, bump=.02, cavity=.4, **N)
    irise("argent", (.62, .70, .95), (.30, .34, .62), .30, 1.4, .05)
    use_("laqueb", (.300, .330, .430), (.62, .70), .16, .50, graine=3)
    use_("laquew", (.200, .170, .160), (.62, .70), .10, .60, graine=5)
    braise_("fil_a", (.35, .50, 1.0))
    braise_("fil_b", (.74, .82, 1.0))
    braise_("saphir", (.16, .30, 1.0))
    for n, c in (("argent", (.70, .75, .86)), ("argentp", (.42, .46, .58)), ("laqueb", (.05, .08, .26)), ("laquew", (.82, .80, .78)), ("roil", (.08, .18, .66)), ("carton", (.78, .70, .52)), ("fils", (.84, .88, 1.0)), ("fil_a", (.46, .60, 1.0)), ("fil_b", (.82, .88, 1.0)), ("saphir", (.20, .36, 1.0))):
        M[n].diffuse_color = (*c, 1)


def etoile_(c, n, R, r=.45, ep=.5, mat="argent", k=5, tourne=0.0):
    """Etoile taillee a facettes, face vers n."""
    F_ = cadre_(unit(n), (0, 0, 1) if abs(unit(n)[2]) < .9 else (0, 1, 0))
    V, F = [(0, 0, ep * R * .55), (0, 0, -ep * R * .3)], []
    for i in range(2 * k):
        a = i * PI / k + PI / 2 + tourne
        q = R if i % 2 == 0 else R * r
        V.append((math.cos(a) * q, math.sin(a) * q, 0))
    for i in range(2 * k):
        F += [(0, 2 + i, 2 + (i + 1) % (2 * k)), (1, 2 + (i + 1) % (2 * k), 2 + i)]
    V = np.array(V)
    # repere local : x = cote, y = haut, z = normale
    s, f, h = np.cross((0, 0, 1) if abs(unit(n)[2]) < .9 else (0, 1, 0), unit(n)), unit(n), None
    s = unit(s)
    h = np.cross(f, s)
    o = mesh("etoile", np.asarray(c, float) + V[:, :1] * s + V[:, 1:2] * h + V[:, 2:3] * f, F, M[mat])
    bpy_normales(o)
    return net(o, 6)


def lune_(c, n, haut, R, w=.42, ep=1.0, mat="argent"):
    """Croissant epais, tourne vers n."""
    f = unit(n)
    h = unit(np.asarray(haut, float) - f * (np.asarray(haut, float) @ f))
    s = np.cross(h, f)
    a = np.linspace(-2.35, 2.35, 25)
    e = np.sin((a + 2.35) / 4.7 * PI) ** .8
    P = np.asarray(c, float) + (h * -np.cos(a)[:, None] + s * np.sin(a)[:, None]) * (R - R * w * .5 * e)[:, None]
    V, F = [], []
    for i in range(25):
        d = unit(P[i] - np.asarray(c, float))
        l = max(.04, R * w * .5 * e[i])
        V += [P[i] + d * l, P[i] + f * ep * (.3 + .7 * e[i]), P[i] - d * l, P[i] - f * ep * (.3 + .7 * e[i])]
        if i:
            F += [((i - 1) * 4 + q, (i - 1) * 4 + (q + 1) % 4, i * 4 + (q + 1) % 4, i * 4 + q) for q in range(4)]
    F += [(3, 2, 1, 0), (96, 97, 98, 99)]
    o = mesh("lune", np.array(V), F, M[mat])
    bpy_normales(o)
    return net(o, 20)


def bobine(c, ax, r=2.6, l=4.6, seg=14, mat="laqueb"):
    """Bobine : deux joues tournees, le fil d'argent enroule entre elles."""
    q = np.linspace(-l * .40, l * .40, 9)
    prof = [(.02, -l * .56), (r * .8, -l * .56), (r, -l * .50), (r, -l * .42), (r * .62, -l * .40)] + [(r * (.80 if i % 2 else .70), z) for i, z in enumerate(q)] + [(r * .62, l * .40), (r, l * .42), (r, l * .50), (r * .8, l * .56), (.02, l * .56)]
    A = bague_(c, prof[:5], mat, seg, ax, 24)
    B = bague_(c, prof[4:-4], "fils", seg, ax, 0)
    C = bague_(c, prof[-5:], mat, seg, ax, 24)
    return [A, B, C]


# ------------------------------------------------------------------ L'arme
def croix():
    """Croix d'attelle : trois fleaux de laque bleue montes sur une hampe d'argent, tous les fils tendus jusqu'a la bague de la poignee."""
    L = []
    prof = [(.02, -47), (1.6, -46.6), (2.6, -44.4), (2.0, -42), (3.4, -40), (3.4, -39), (1.7, -36.5), (1.7, -24), (2.8, -22), (2.8, -20.8), (1.9, -18.5), (2.0, -14), (2.0, 14), (2.9, 16.4), (2.9, 17.6), (2.1, 20), (1.6, 30), (2.0, 42), (2.8, 44), (2.0, 46), (1.8, 56), (3.2, 60), (4.4, 65), (4.0, 70), (2.4, 73), (1.9, 80), (3.0, 85), (3.0, 88), (1.8, 91), (1.4, 97), (.02, 98)]
    L.append(net(lathe(prof, 14, M["laqueb"], "hampe"), 24))
    poignee(L, -14, 14, 2.15, "cuirb" if "cuirb" in M else "cuir", "argent", 1.4, .9)
    for z, r in ((-43.5, 3.0), (-21.4, 3.2), (17.0, 3.3), (43.8, 3.2), (61.0, 4.0), (69.5, 4.5), (86.6, 3.5)):
        L.append(bague_((0, 0, z), [(r - 1.2, -.9), (r - .1, -.8), (r + .3, 0), (r - .1, .8), (r - 1.2, .9)], "argent", 18))
    L += bobine((0, 0, -30.2), (0, 0, 1), 4.6, 9.0, 18)                               # la reserve de fil fait contrepoids
    L += [net(H.blob((0, 0, -48.4), (2.2, 2.2, 2.2), "argent", sub=2), 20)]
    for q in gland((0, 0, -50.4), 9, "roil", "argent", 1.7):
        L.append(q)
    for i in range(4):                                                               # chevilles d'accordage
        a = i * PI / 2 + .4
        e, z = A3(math.cos(a), math.sin(a), 0), 49.0 + 2.6 * (i % 2)
        L += [poutre([e * 1.2 + (0, 0, z), e * 5.4 + (0, 0, z)], [.62, .42], [.62], "argentp", (0, 0, 1), 4, 7, 4, 20), poutre([e * 5.2 + (0, 0, z), e * 7.8 + (0, 0, z)], [1.3, 1.0], [.45], "argent", (0, 0, 1), 4, 8, 4, 20)]
    A = A3(0, 0, 20.4)                                                                  # la bague ou tous les fils se rejoignent
    L.append(bague_(A, [(2.0, -1.2), (3.9, -1.0), (4.6, 0), (3.9, 1.0), (2.0, 1.2)], "argent", 20))
    fils = []

    def fleau(ax, z0, dem, monte, w, h, n, seed):
        """Un fleau cintre, ses incrustations, ses crochets."""
        ax = A3(*ax)
        s = np.cross((0, 0, 1), ax)
        x = np.linspace(-1, 1, 9)
        P = np.array([ax * q * dem + A3(0, 0, z0 + monte * abs(q) ** 1.7 - 1.0 * (abs(q) > .9)) for q in x])
        L.append(poutre(P, [w * .62, w * .90, w, w * 1.05, w * 1.3, w * 1.05, w, w * .90, w * .62], [h * .7, h * .9, h, h, h * 1.25, h, h, h * .9, h * .7], "laqueb", (0, 0, 1), 5, 12, 26, 22))
        for q in (1, -1):
            for f in (1, -1):                                                        # filet d'argent sur chaque flanc
                L.append(net(tube(spline([ax * q * t * dem + s * f * (w * np.interp(t, [0, .5, 1], [1.28, 1.02, .66])) + A3(0, 0, z0 + monte * t ** 1.7) for t in (.10, .35, .62, .90)], 14), [.12] + [.36] * 12 + [.12], 5, M["argent"]), 20))
            p = ax * q * dem + A3(0, 0, z0 + monte)
            b = np.linspace(0, 4.9, 20)                                                # volute au bout
            R = np.linspace(4.0, 1.2, 20)
            c = p + ax * q * .6 + (0, 0, 4.0)
            L.append(net(tube(c + (ax * q)[None] * (np.sin(b) * R)[:, None] + A3(0, 0, 1)[None] * (-np.cos(b) * R)[:, None], np.linspace(1.25, .7, 20), 7, M["argent"]), 24))
            L.append(net(H.blob(tuple(c + (0, 0, .3)), (1.1, 1.1, 1.1), "saphir", sub=2), 0))
        for i in range(n):                                                           # crochets et fils
            q = -1 + 2 * i / (n - 1)
            if abs(q) < .12:
                continue
            q *= .94
            p = ax * q * dem + A3(0, 0, z0 + monte * abs(q) ** 1.7 - h * .9)
            L.append(net(H.blob(tuple(p), (1.0, 1.0, .8), "argent", sub=1), 20))
            fils.append((p, ax * q))
        return P
    fleau((1, 0, 0), 65, 43, 10, 2.5, 2.0, 7, 1)
    fleau((0, 1, 0), 78, 27, 7, 2.1, 1.7, 4, 2)
    fleau((1, 0, 0), 88, 19, 5, 1.7, 1.5, 4, 3)
    for i, (p, d) in enumerate(fils):                                                 # les fils tendus, en harpe
        e = unit(d * (1, 1, 0))
        b = A + e * 4.4
        m_ = "fil_a" if i % 3 else "fil_b"
        L.append(net(tube([p, (p + b) / 2, b], .30 if i % 3 else .36, 5, M[m_]), 0))
        q = p + (b - p) * (.30 + .10 * (i % 3))
        L.append(net(H.blob(tuple(q), (.75, .75, 1.0), "argent" if i % 2 else "roil", sub=1), 20))
    # Couronnement : un gros saphir tenu par quatre doigts d'argent
    L += [net(H.blob((0, 0, 103.5), (5.0, 5.0, 5.4), "saphir", sub=3), 0), bague_((0, 0, 97.6), [(1.2, -1.6), (3.4, -1.0), (4.2, .4), (3.6, 1.4), (1.2, 1.4)], "argent", 18)]
    for i in range(4):
        a = i * PI / 2 + PI / 4
        e = A3(math.cos(a), math.sin(a), 0)
        L.append(net(pointe([e * 2.4 + (0, 0, 97), e * 5.9 + (0, 0, 100.5), e * 6.1 + (0, 0, 105), e * 3.7 + (0, 0, 109.5), e * 2.6 + (0, 0, 112.5)], 1.35, .06, "argent", 12, 7, None, [.8, 1.1, .95, .8, .5, .05]), 26))
    # Deux breloques : une petite main de bois et une etoile
    for s, l in ((1, 11), (-1, 8)):
        p = A3(s * 41, 0, 73.0)
        L.append(net(tube([p, p + (0, 0, -l)], .22, 4, M["fils"]), 0))
        q = p + (0, 0, -l)
        if s > 0:
            L += main_bois(q, (0, 0, -1), (0, -1, 0), 1.25, "laquew")
        else:
            L += [etoile_(q - (0, 0, 2.6), (0, -1, 0), 3.0, .44, .6, "argent"), etoile_(q - (0, 0, 2.6), (0, 1, 0), 3.0, .44, .6, "argent")]
    return L


arme_seule = croix


def vues_arme(c, h):
    return [("a", -90, 4, h * 2.75, (760, 1240), c), ("b", -48, 12, h * 2.75, (760, 1240), c), ("c", -70, 8, h * 1.35, (900, 1000), (c[0], c[1], c[2] + h * .25))]


# ------------------------------------------------------------------ Pantin
def main_bois(c, d, paume, k=1.0, mat="laquew", cote=1, ouvert=.30):
    """Petite main de bois articulee : paume, quatre doigts en deux phalanges, pouce."""
    d = unit(d)
    n = unit(np.asarray(paume, float) - d * (np.asarray(paume, float) @ d))
    s = np.cross(d, n) * cote
    c = np.asarray(c, float)
    L = [poutre([c, c + d * 1.5 * k, c + d * 2.8 * k], [.80 * k, 1.35 * k, 1.30 * k], [.55 * k, .70 * k, .50 * k], mat, tuple(n), 4, 9, 5, 22)]
    for i, l in enumerate((2.3, 2.7, 2.5, 1.9)):
        x = (i - 1.5) * .68 * k
        a = c + d * 2.75 * k + s * x
        q = unit(d + s * (i - 1.5) * ouvert * .5 + n * .10)
        m = a + q * l * .55 * k
        L += [net(tube([a, m], [.34 * k, .30 * k], 5, M[mat]), 24), net(H.blob(tuple(m), (.34 * k,) * 3, "argentp", sub=1), 20), net(tube([m, m + unit(q + n * .55) * l * .5 * k], [.30 * k, .20 * k], 5, M[mat]), 24)]
    a = c + d * 1.0 * k + s * -1.0 * k
    L.append(net(tube([a, a + unit(d * .6 - s) * 1.3 * k, a + unit(d * 1.2 - s * .6) * 2.3 * k], [.36 * k, .32 * k, .20 * k], 5, M[mat]), 24))
    return L


POSES = {
    "flotte": dict(tete=(0, -1.0, 51.5), cou=(0, 0, 44.5), epaule=(6.6, 0, 41.5), coude=((12.5, 1.5, 34.5), (-13.0, -1.0, 36.5)), main=((15.5, -5.5, 28.0), (-17.5, -6.0, 43.0)), hanche=(2.9, 0, 26.0), genou=((4.4, -3.2, 14.5), (-3.8, -1.0, 13.5)), pied=((4.6, .5, 3.2), (-4.8, 3.6, 2.4)), roulis=8),
    "file": dict(tete=(0, -8.5, 48.5), cou=(0, -4.5, 43.0), epaule=(6.4, -3.0, 40.5), coude=((9.5, -13.0, 41.0), (-12.5, 6.0, 37.0)), main=((7.5, -23.5, 43.0), (-16.0, 14.0, 41.0)), hanche=(2.9, 3.0, 26.0), genou=((3.8, -4.0, 17.5), (-3.8, 11.0, 17.5)), pied=((4.0, 3.5, 8.0), (-4.2, 21.0, 12.0)), roulis=-4),
    "danse": dict(tete=(0, -.5, 52.0), cou=(0, 0, 44.5), epaule=(6.6, 0, 41.5), coude=((16.5, -2.0, 43.5), (-16.5, 2.0, 43.5)), main=((25.5, -5.0, 47.5), (-25.5, 5.0, 47.5)), hanche=(2.9, 0, 26.0), genou=((9.0, -7.5, 21.0), (-2.6, .5, 14.0)), pied=((3.0, -5.0, 13.0), (-1.2, 0, 1.6)), roulis=0),
}


def pantin(pose="flotte", fils=True, haut=95.0):
    """Pantin, poupee de bois laque a l'echelle d'un bras (62 cm). Face vers -Y, pieds pres de z = 0. Rend (pieces, noms des groupes)."""
    q = POSES[pose]
    L, G = [], []

    def met(nom, *P):
        for p in P:
            for x in (p if isinstance(p, list) else [p]):
                L.append(x)
                G.append(nom)
    t, c = A3(*q["tete"]), A3(*q["cou"])
    ep = [A3(*q["epaule"]), A3(*q["epaule"]) * (-1, 1, 1)]
    ha = [A3(*q["hanche"]), A3(*q["hanche"]) * (-1, 1, 1)]
    b = (ha[0] + ha[1]) / 2 + (0, 0, 2.5)
    ax = unit(c - b)
    # Corps : un tonneau laque mi-parti, ceinture d'argent
    met("corps", bague_(b, [(.02, -1.0), (3.4, -1.0), (4.3, .8), (4.0, 3.6), (3.4, 5.4), (4.2, 8.4), (5.6, 12.6), (5.9, 15.4), (4.8, 17.6), (2.2, 18.6), (.02, 18.8)], "roil", 16, ax, 20))
    met("corps", bague_(b, [(3.5, 4.4), (4.3, 4.6), (4.3, 6.0), (3.6, 6.2), (3.5, 4.4)], "argent", 16, ax, 20))
    F_ = cadre_(ax, (0, -1, 0))
    dv = unit(A3(0, -1, 0) - ax * (A3(0, -1, 0) @ ax))
    co = np.cross(ax, dv)
    for i, z in enumerate((14.4, 11.4, 8.8)):
        met("corps", etoile_(b + ax * z + dv * (6.0 - .55 * i), dv, 1.05, .45, .7, "argent"))
    for s in (1, -1):                                                                # losanges de laque blanche
        for i, (a, z) in enumerate(((.75, 13.0), (1.55, 10.2), (2.4, 13.0), (.85, 7.8), (2.2, 7.6))):
            e = dv * math.cos(a) + co * s * math.sin(a)
            r = np.interp(z, [6, 8.4, 12.6, 15.4], [3.9, 4.35, 5.6, 5.8])
            p = b + ax * z + e * r
            u = np.cross(ax, e)
            V = [p + ax * 2.0, p + u * 1.25, p - ax * 2.0, p - u * 1.25, p + e * .55, p - e * .5]
            x = mesh("losange", np.array(V), [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)], M["laquew"])
            bpy_normales(x)
            met("corps", net(x, 6))
    # Basques et noeud dans le dos
    a, w = np.meshgrid(np.linspace(.62, TAU - .62, 33), np.linspace(0, 1, 7))
    R = 4.2 + 4.6 * w ** .8 + 1.0 * w * pli(a * 7)
    z = 5.0 - (7.0 + 4.0 * np.clip(-np.cos(a), 0, 1)) * w
    Gb = b + (dv[None, None] * np.cos(a)[..., None] + co[None, None] * np.sin(a)[..., None]) * R[..., None] + ax[None, None] * z[..., None]
    met("tissu", _coque(Gb, "nuit" if "nuit" in M else "laqueb", "argent", tuple(b), .30, .45, .2, .14, -.2, 32, 6, False, (0, 1, 1, 1), True, doublure="roil", angle=30))
    # Collerette plissee
    a, w = np.meshgrid(np.linspace(0, TAU, 57)[:-1], np.linspace(0, 1, 5))
    R = 2.4 + 4.6 * w
    Gc = c + (dv[None, None] * np.cos(a)[..., None] + co[None, None] * np.sin(a)[..., None]) * R[..., None] + ax[None, None] * (.2 - .9 * w + 1.15 * w ** .6 * np.sin(a * 11))[..., None]
    met("corps", _coque(Gc, "laquew", "argent", tuple(c - ax * 8), .28, .32, .1, .1, -.1, 56, 4, True, (0, 1, 0, 0), True, angle=24))
    # Tete : ovale de laque blanche, machoire a charniere, un oeil rond, un oeil en etoile
    Tt = []
    Tt.append(net(H.blob((0, 0, .6), (4.7, 5.0, 5.9), "laquew", sub=4), 0))
    Tt.append(net(tube([(0, 0, -5.0), (0, 0, -7.6)], [1.5, 1.7], 10, M["argentp"]), 24))
    fy = lambda x, z, h=0.0: A3(x, -5.0 * math.sqrt(max(.02, 1 - (x / 4.7) ** 2 - ((z - .6) / 5.9) ** 2)) - h, z)
    for s in (1, -1):
        Tt.append(net(tube(spline([fy(s * 1.25, -1.6, .02), fy(s * 1.32, -3.2, .02), fy(s * 1.2, -4.6, .02)], 8), .16, 4, M["sombre"]), 0))      # charnieres
        Tt.append(net(H.blob(tuple(fy(s * 2.75, -.9, -.12)), (.95, .30, .95), "roil", sub=2), 0))
        Tt.append(net(tube(spline([fy(s * .9, 3.0, .05), fy(s * 2.0, 3.75 + .3 * (s > 0), .05), fy(s * 3.1, 3.1, .05)], 8), [.05, .22, .26, .22, .05], 5, M["laqueb"]), 0))
    Tt += [net(H.blob(tuple(fy(-1.8, 1.55, -.2)), (1.12, .55, 1.25), "sombre", sub=2), 0), net(H.blob(tuple(fy(-1.55, 1.95, .30)), (.28, .2, .28), "eclat" if "eclat" in M else "fil_b", sub=1), 0), etoile_(fy(1.85, 1.6, .05), (.35, -1, .05), 1.75, .42, .45, "fil_a")]
    Tt.append(net(pointe([fy(0, .5, -.6), fy(0, .2, 1.1), fy(0, -.15, 1.9)], .62, .20, "laquew", 6, 8), 40))
    Tt.append(net(tube(spline([fy(-1.2, -1.75, .05), fy(-.4, -2.15, .1), fy(.5, -2.1, .1), fy(1.2, -1.55, .05)], 9), [.06, .24, .30, .24, .06], 5, M["roil"]), 0))
    # Bonnet pointu de travers, pompon-etoile
    P = [(0, .4, 3.9), (.8, 1.0, 7.2), (3.0, 2.0, 10.6), (6.4, 2.8, 11.4), (8.8, 3.0, 9.0)]
    Tt.append(net(tube(spline(P, 18), [5.05, 4.7, 3.7, 2.7, 1.8, 1.1, .5], 14, M["roil"]), 26))
    a = np.linspace(0, TAU, 27)
    Tt.append(net(tube(np.stack([np.cos(a) * 4.95, .35 + np.sin(a) * 5.15, 3.9 + .35 * np.sin(a * 5)], 1), 1.0, 7, M["laquew"]), 26))
    Tt.append(etoile_((9.2, 3.0, 7.4), (0, -1, 0), 2.1, .45, .8, "argent"))
    Tt.append(etoile_((9.2, 3.0, 7.4), (0, 1, 0), 2.1, .45, .8, "argent"))
    Rt = rot(math.degrees(math.atan2(t[1] - c[1], t[2] - c[2])) * -.55, q["roulis"], 0)
    for x in Tt:
        setV(x, getV(x) * .84 @ Rt.T + t - (0, 0, .5))
    met("tete", Tt)
    # Membres : bois tourne, rotules d'argent

    def os_(nom, A, B, r0, r1, mat, renfl=1.0):
        d = unit(B - A)
        l = np.linalg.norm(B - A)
        pr = [(.02, .5), (r0 * .8, .6), (r0 * 1.12, l * .20), (r0 * renfl, l * .45), (r1 * .92, l * .74), (r1 * 1.15, l * .84), (r1 * .7, l - .5), (.02, l - .4)]
        met(nom, bague_(A, pr, mat, 9, d, 24), net(H.blob(tuple(A), (r0 * .92,) * 3, "argentp", sub=2), 24))
    bouts = []
    for i, s in enumerate((1, -1)):
        nb, nj = ("bras_g", "jambe_g") if s > 0 else ("bras_d", "jambe_d")
        A, B, C = ep[i], A3(*q["coude"][i]), A3(*q["main"][i])
        os_(nb, A, B, 1.65, 1.25, "laquew")
        met(nb, bague_(A + unit(B - A) * 1.2, [(1.2, -1.6), (2.7, -1.2), (3.0, .8), (2.3, 2.6), (1.4, 2.8)], "roil", 12, unit(B - A), 24))
        os_(nb, B, C, 1.35, 1.0, "roil")
        d = unit(C - B)
        met(nb, bague_(C - d * 1.6, [(1.0, -1.3), (1.9, .9), (2.1, 1.3), (1.2, 1.1)], "laquew", 12, d, 24))
        met(nb, main_bois(C - d * .3, d, (0, -1, -.3) if abs(d[1]) < .8 else (0, 0, -1), 1.15, "laquew", s))
        bouts.append((C - d * 1.2, nb))
        A, B, C = ha[i], A3(*q["genou"][i]), A3(*q["pied"][i])
        os_(nj, A, B, 1.95, 1.45, "laqueb")
        os_(nj, B, C, 1.55, 1.05, "laquew", 1.15)
        d = unit(C - B)
        av = unit(A3(0, -1, 0) - d * (A3(0, -1, 0) @ d) * .8)
        met(nj, net(H.blob(tuple(C), (1.05,) * 3, "argentp", sub=2), 24), net(tube(spline([C + d * .6 - av * 1.2, C + d * 1.1 + av * 1.4, C + d * 1.2 + av * 3.8, C + d * .1 + av * 5.6, C - d * 1.3 + av * 5.9], 11), [1.25, 1.55, 1.45, .85, .35], 8, M["roil"]), 26), net(H.blob(tuple(C - d * 1.6 + av * 6.0), (.62,) * 3, "argent", sub=1), 20))
        bouts.append((B, nj))
    # Pitons et fils
    bouts += [(t - (0, 0, .5) + Rt @ A3(-2.6, .5, 6.4) * .84, "tete"), (c + A3(5.2, 0, -1.6), "corps"), (c + A3(-5.2, 0, -1.6), "corps")]
    for p, nom in bouts:
        met(nom, net(H.blob(tuple(p), (.55,) * 3, "argent", sub=1), 20))
        if fils:
            h = A3(p[0] * .30, p[1] * .30, haut)
            met("fils", net(tube([p, (p + h) / 2, h], [.17, .14, .05], 4, M["fil_a"]), 0))
    return L, G


# ------------------------------------------------------------------ La tete
def tete(k):
    peau = A3(*TEINT)
    v, T = tete4(k, TEINT, dict(angle=(-.75, .10, .55), joue=(-.20, .55, .05), pommette=(.45, -.62, .75), tempe=(-.25, 0, 0), racine=(-.10, -.45, .20), nez=(0, -.95, -.45), base_nez=(0, -.35, -.15), aile=(-.30, .05, .15), menton=(0, -.55, -.50), menton2=(-.35, -.20, -.10), levre=(0, -.28, .02), bouche=(-.18, .05, 0), arcade=(.05, -.20, .30), coin_int=(-.05, -.05, -.05), coin_ext=(.18, 0, .30), front=(0, .10, .35), oreille=(-.10, 0, 0)), 12500, .985, retouche=vieux(.02, sourire(.36, -.7)),
                 iris=(.150, .230, .520), sourcil=(.075, .035, .028), levres=(.420, .030, .055), fronce=-.10, epais=.75, cils=True, fard=(.060, .080, .240), taches=0, regard=(.16, -.02), sourcils=[(1.45, 2.85), (2.7, 3.70), (4.1, 4.15), (5.4, 3.75), (6.4, 2.90)],
                 marques=[([(3.9, -3.0), (4.7, -2.7)], [1.05, .85], (.800, .270, .280), .55, True), ([(0, 1.0), (0, -3.0)], [.35, .40], (.800, .700, .670), .55, False), ([(0, 5.0), (0, 6.2)], [2.4, 1.6], (.780, .690, .670), .45, False), ([(3.05, -4.55), (3.09, -4.55)], [.24, .24], (.020, .012, .016), .98, False),
                          ([(-3.3, -1.6), (-3.35, -2.6), (-3.15, -3.4)], [.16, .13, .02], (.050, .080, .300), .75, False), ([(5.0, .55), (6.3, 1.50)], [.18, .02], (.040, .060, .220), .85, True), ([(1.7, -2.5), (2.6, -3.9), (3.1, -5.0)], [.02, .07, .01], tuple(peau * (.62, .48, .48)), .45, True)])
    r = np.random.default_rng(39)
    cap = v.nu - .4
    T.append(tag(tailler(crane_cheveux(v, CHATAIN * 1.3, 6.6, 1.8, -6.4, .4, 0, 7.0, gonfle=.25, pointe_=-.3, faces=3000), 2.4, .6), "head"))      # ses vrais cheveux, tires dessous
    for i in range(6):                                                               # et quelques meches qui s'echappent, a gauche
        q = i / 5
        p = E0 + A3(7.4 + .7 * math.sin(q * 3), 1.0 + 4.6 * q, 2.8 - 1.6 * q)
        T.append(tag(meche4([p, p + (1.1, -.4 + .3 * q, -2.4), p + (.7, .2, -5.0 - 2 * r.random()), p + (1.5, -.5, -7.6 - 3 * r.random())], .85, CHATAIN * 1.7, CHATAINC, 9, (.5, 1, .9, .6, .03), dehors=(1, 0, 0), ep=.5, vrille=.8), "head"))
    # La perruque : un seul bloc, construit droit puis bascule
    W = []
    c = E0 + A3(0, 1.7, 2.6)
    S = lambda th, el, R: c + A3(math.sin(th) * math.cos(el) * R * .94, -math.cos(th) * math.cos(el) * R, math.sin(el) * R)

    def met(P, w, k_=0.0, n=10, larg=(.7, 1, 1.05, 1, .8), ep=.42, vr=.0, dehors=None):
        a = POUDRE * r.uniform(.78, 1.12)
        P = np.asarray(P, float)
        W.append(meche4(P, w, a, a + (POUDREC - a) * r.uniform(.55, 1.0), n, larg, dehors=tuple(unit(P[len(P) // 2] - c)) if dehors is None else dehors, ep=ep, vrille=vr))
    for lay, (N, dR, w) in enumerate(((17, 0, 2.05), (12, .9, 1.7))):                       # le grand front bouffant
        for i in range(N):
            th = ((i + .5 * (lay % 2)) / (N - .5) * 2 - 1) * 1.62
            u = abs(th) / 1.62
            top = 16.8 - 3.4 * u ** 2 + dR
            b = .34 + .22 * r.random()                                                # tout le pouf part en biais : rien d'un bonnet a cotes
            met([S(th, .52 - .30 * u, 8.6), S(th + b * .12, .62 - .24 * u, 11.4 + dR), S(th + b * .45, .94 - .14 * u, 14.6 - 1.6 * u + dR + r.uniform(-.3, .5)), S(th * 1.04 + b * .9, 1.30, top - .6), S(th * 1.10 + b * 1.3, 1.62 + .10 * u, top - 1.4), S(th * 1.12 + b * 1.5, 2.0, 12.6)], w * r.uniform(.72, 1.25), n=13)
    t = np.linspace(-1, 1, 30)                                                         # une torsade ferme la lisiere d'une tempe a l'autre
    for i in range(3):
        a = t * 11 + i * TAU / 3
        P = np.array([S(q * 1.66, .50 - .41 * abs(q) ** 1.5 + .085 * math.sin(b_), 10.7 + .95 * math.cos(b_)) for q, b_ in zip(t, a)])
        met(P, 1.35, n=30, larg=(.4, 1, 1.05, 1, .4), ep=.62, dehors=(0, -.9, .4))
    for i, (th, l) in enumerate(((-.62, 6.5), (-.80, 9.0))):                    # accroche-coeurs echappes sur le front et la tempe
        p, q = S(th, .30, 10.6), np.linspace(0, 1, 14)
        met(p + np.stack([np.sin(q * 9 + i) * 1.0 * q ** .5 - .6 * i, -.5 * np.sin(q * PI), -l * q], 1), .62, n=14, larg=(.6, 1, .9, .7, .06), dehors=(0, -1, 0), vr=2.0)
    for lay, (N, dR) in enumerate(((13, 0), (9, .8))):                                    # l'arriere, lisse jusqu'au catogan
        for i in range(N):
            th = PI + ((i + .5 * (lay % 2)) / (N - .5) * 2 - 1) * 1.45
            met([S(th, 1.34, 13.4 + dR), S(th, .85, 12.6 + dR), S(th, .30, 11.0 + dR), S(PI + (th - PI) * .8, -.25, 10.2 + dR), S(PI + (th - PI) * .42, -.66, 10.4 + dR * .5)], 2.05 * r.uniform(.9, 1.1), n=11)

    def rouleau(o_, ax, l, rr, i, h=(0, 0, 1)):
        """Un boudin de cheveux autour de l'axe ax ; l'enroulement se voit aux deux bouts."""
        ax = unit(ax)
        h = unit(A3(*h) - ax * (A3(*h) @ ax))
        s_ = np.cross(ax, h)
        for q in range(5):
            a = np.linspace(0, TAU * 1.06, 13) + 1.2 * i + q * .25
            P = o_ + ax * (((q + .5) / 5 - .5) * l) + np.outer(np.cos(a) * rr, h) + np.outer(np.sin(a) * rr, s_) + np.outer(a * .10, ax)
            W.append(meche4(P[::2], l / 8.6, POUDRE * r.uniform(.8, 1.1), POUDREC * r.uniform(.85, 1), 13, (1, 1, 1, 1), ep=.40, axe=None, dehors=None))
        for e in (-1, 1):
            W.append(tresse_plate(o_ + ax * (e * l * .53), ax * e, np.linspace(0, TAU * 1.7, 18), rr))
    for s in (1, -1):                                                                # trois rouleaux de chaque cote
        for i, (z, y, l, rr) in enumerate(((1.2, 3.6, 7.4, 1.95), (-2.4, 4.4, 6.8, 1.85), (-5.8, 5.2, 6.0, 1.70))):
            rouleau(E0 + A3(s * (8.9 - .35 * i), y, z), A3(-s * .22, 1, -.10), l, rr, i)
    for i, (th, el, R, l, rr, bi) in enumerate(((.62, .80, 15.4, 9.5, 2.7, .25), (.30, 1.10, 17.0, 10.5, 3.0, .05), (-.75, 1.42, 17.6, 10.5, 2.9, -.20), (-1.0, .84, 14.6, 8.0, 2.3, -.55))):      # quatre grosses coques en travers du pouf
        o_ = S(th, el, R)
        rouleau(o_, A3(math.cos(th), math.sin(th) * .9, bi), l, rr, i, unit(o_ - c))
    p = c + A3(0, 9.4, -7.2)                                                             # catogan : anglaises, grand noeud bleu roi
    for i in range(5):
        x = (i - 2) * 1.5
        l = 20 - 2.2 * abs(i - 2) + r.uniform(-1, 1)
        t = np.linspace(0, 1, 26)
        P = p + np.stack([x * (1 + .4 * t) + np.sin(t * 15 + i * 2.1) * 1.15 * (1 - .4 * t), 1.0 + 2.2 * np.sin(t * PI * .5) + np.cos(t * 15 + i * 2.1) * 1.15 * (1 - .4 * t), -l * t], 1)
        a_ = POUDRE * r.uniform(.8, 1.1)
        W.append(meche4(P, 1.35, a_, POUDREC, 22, (.6, 1, 1.05, 1, .85, .5, .05), dehors=(0, 1, 0), ep=.55, vrille=5.5))
    for q in W:
        tag(q, "hair" if getV(q)[:, 2].min() < 154 else "head")
    N_ = [tag(q, "head") for q in noeud(p + (0, 2.6, .6), (0, 1, .1), (0, 0, 1), 8.2, "roi", "argent", (15, 18))]
    # Epingles, lune de carton sur son fil de fer
    for th, el, R in ((-.95, .70, 13.6), (-.45, 1.02, 16.2), (.62, .92, 15.6), (1.25, .55, 12.4), (2.4, .9, 14.0), (-2.5, .75, 13.8)):
        q = S(th, el, R + 1.2)
        N_ += [tag(x, "head") for x in (etoile_(q, unit(q - c), 1.7, .44, .6, "argent"), net(tube([q, q - unit(q - c) * 4], .22, 4, M["argentp"]), 20))]
    q = S(.35, 1.25, 16.5)
    m_ = q + A3(4.6, -.6, 9.0)
    N_ += [tag(net(tube(spline([q - (0, 0, 2), q + (.4, 0, 4.5), q + (3.0, -.3, 8.0), m_ + (-1.0, 0, 3.8)], 12), .30, 5, M["argentp"]), 24), "head"), tag(lune_(m_, (.15, -1, 0), (.35, 0, 1), 4.6, .62, .55, "carton"), "head"), tag(net(tube([m_ + (-1.0, 0, 3.8), m_ + (-1.2, 0, 2.2)], .16, 4, M["fils"]), 0), "head")]
    q = S(-.30, 1.30, 17.0)
    N_ += [tag(net(tube(spline([q - (0, 0, 2), q + (-1.6, 0, 3.0), q + (-4.4, -.3, 5.0)], 9), .26, 5, M["argentp"]), 24), "head"), tag(etoile_(q + (-5.0, -.3, 5.0), (0, -1, 0), 2.3, .44, .4, "carton"), "head"), tag(etoile_(q + (-5.0, -.3, 5.0), (0, 1, 0), 2.3, .44, .4, "carton"), "head")]
    Rw = rot(0, 9.5, -5)                                                                # de travers : elle a glisse vers la droite
    for q in W + N_:
        setV(q, (getV(q) - c) @ Rw.T + c + A3(-.7, .3, .1))
        T.append(q)
    log("tete")
    return v, T


def tresse_plate(p, ax, t, rr):
    """Bout de rouleau : une spirale de cheveux."""
    u = unit(np.cross(ax, (0, .2, 1)))
    w = np.cross(ax, u)
    R = np.linspace(rr * 1.0, rr * .12, len(t))
    q = tube(p + np.outer(np.cos(t) * R, u) + np.outer(np.sin(t) * R, w), np.linspace(.62, .30, len(t)), 5, M["crin"])
    set_col(q, "peint", np.tile((*(POUDREC * .92), 0), (len(q.data.vertices), 1)).astype(np.float32))
    return net(q, 30)


def noeud(c, n, haut, L, mat, trim, pans=(16, 20), k=1.0):
    """Grand noeud de soie : deux coques bouffantes, un coulant, deux pans fendus."""
    n = unit(n)
    h = unit(np.asarray(haut, float) - n * (np.asarray(haut, float) @ n))
    s = np.cross(h, n)
    c = np.asarray(c, float)
    out = []
    for e in (1, -1):
        U, W_ = np.meshgrid(np.linspace(-1, 1, 9), np.linspace(0, 1, 15))
        a = W_ * PI * 1.0
        x = np.sin(a) ** .8 * L * (1 + .06 * U ** 2)
        z = np.interp(W_, [0, .18, .5, .82, 1], [.22, .62, 1.0, .62, .22]) * L * .50 * U
        y = np.cos(a) * L * .20 * np.interp(W_, [0, .3, .7, 1], [.2, 1, 1, .2]) + .25 * np.sin(U * 7) * np.sin(a)
        P = c + (s * e)[None, None] * x[..., None] + h[None, None] * (z + x * .16)[..., None] + n[None, None] * (y + .6)[..., None]
        out.append(coque(P, mat, trim, tuple(c + s * e * L * .5 + h * L * .08), .35, .35, .16, .12, -.2, 9, 14, False, (0, 0, 1, 1), True, angle=30))
        l = pans[0 if e > 0 else 1]
        out.append(ruban([c + n * .6, c + s * e * 2.2 - h * l * .3 + n * 1.4, c + s * e * 4.2 - h * l * .7 + n * 1.0, c + s * e * 4.8 - h * l + n * 1.8], 1.9 * k, mat, trim, tuple(s), "hair", .1, .35, .3, 18, larg=(.45, .9, 1.1, 1.2), dehors=tuple(c - n * 40)))
    out.append(poutre([c + n * .8 + h * 1.5, c + n * 1.7, c + n * .8 - h * 1.5], [1.35 * k, 1.5 * k, 1.35 * k], [.9], mat, tuple(n), 4, 9, 6, 24))
    return out


# ------------------------------------------------------------------ Le champion
def champion39():
    reset()
    rig("Quinn")
    rayures("raies", ((.25, .20), (.5, .035), (.0, .035)), 0)
    x, y, aa = toile_()

    def et_(cx, cy, R, r_, k):
        a, d = np.arctan2(x - cx, y - cy), np.hypot(x - cx, y - cy)
        b = np.abs((a * k / TAU + .5) % 1 - .5) * 2
        return np.clip((R + (r_ - R) * b ** .7 - d) / aa + .5, 0, 1)
    motif("astres", np.max([et_(.28, .30, .13, .035, 4), et_(.74, .72, .10, .040, 5), et_(.72, .20, .045, .016, 4), et_(.22, .78, .050, .018, 4), np.clip((.016 - np.hypot(x - .50, y - .52)) / aa + .5, 0, 1), np.clip((.013 - np.hypot(x - .46, y - .08)) / aa + .5, 0, 1), np.clip((.013 - np.hypot(x - .06, y - .52)) / aa + .5, 0, 1)], 0))
    mats3(nuit=S_((.020, .030, .098), lo=.45, hi=2.0, rough=.60), roi=S_((.030, .075, .400), lo=.45, hi=1.8, rough=.40), rideau=S_((.030, .048, .235), lo=.35, hi=2.1, rough=.66), satin=S_((.420, .440, .520), lo=.5, hi=1.6, rough=.34), raye=S_((.480, .480, .510), lo=.5, hi=1.5, rough=.60), dentelle=S_((.660, .640, .640), lo=.55, hi=1.35, rough=.7), cuirn=CUIR_((.030, .028, .044)), cuirb=CUIR_((.075, .045, .046)), noirr=S_((.014, .013, .022), rough=.4), doubl=S_((.240, .260, .340), lo=.5, hi=1.6),
          lueur=GLOW_((.35, .50, 1.0)), eclat=GLOW_((1, 1, 1)))
    matieres_()
    brode("nuit", "astres", 11.0, (.560, .600, .720), None, .75, .95)
    brode("raye", "raies", 5.2, (.030, .070, .330), None, .0, .95)
    brode("rideau", "feuilles", 10.0, (.115, .165, .560), None, .25, .85)                  # velours damasse du rideau
    brode("satin", "feuilles", 5.5, (.060, .110, .420), None, .2, .8)
    brode("dentelle", "astres", 3.4, (.330, .340, .440), None, .0, .7)
    use_("nuit", (.330, .340, .400), (.62, .72), .07, .45, graine=2)                      # poudre et craie de scene
    use_("rideau", (.110, .120, .200), (.58, .70), .06, .60, graine=4)
    use_("raye", (.210, .190, .190), (.58, .70), .08, .60, graine=3)
    use_("satin", (.200, .190, .240), (.60, .70), .09, .55)
    use_("cuirn", (.140, .140, .170), (.60, .70), .16, .5)
    bd.PLANS.clear()
    bd.PLANS.update(nuit=7.5, rideau=8.0, raye=6.5, satin=5.5, dentelle=5.5, doubl=8.0, cuirn=5.0, roi=6.0)
    o = []
    k = Chair(o, "femme", {"spine": .95, "chest": .98, "clav": 1.02, "neck": .98, "upper": .95, "fore": .95, "thigh": .98, "shin": .98})
    trapeze(k, 2.8)
    v, T = tete(k)
    tv, D = k.vt, k.T
    AX = (0, -1.2)
    pt = lambda a_, z_, off: enroule(tv, D, (0, -1.2, 70), (0, -1.2, 160), np.array([[a_]]), np.array([[(z_ - 70) / 90]]), off, 40, 0)[0, 0]
    nm = lambda a_: A3(math.sin(a_), -math.cos(a_), 0)
    # Chemisette de dentelle, corps de robe, piece d'estomac
    corsage(k, D, lambda a: 150.5 + 0 * a, lambda a: 135.0 + 0 * a, "dentelle", None, .45, .3, 0, .0, None, .3, lisse=1.0, nv=8, m=64)
    corsage(k, D, lambda a: 145.5 - 6.5 * np.exp(-(a / .62) ** 2) + 2.5 * np.exp(-((np.abs(a) - 1.0) / .35) ** 2) - 3.0 * np.exp(-(((np.abs(a) - PI)) / .8) ** 2), lambda a: 98.5 - 5.0 * np.exp(-(a / .34) ** 2), "nuit", "argent", 1.25, .6, .5, .5, (.8, .3), .5, lisse=1.0)
    q, Gs = morceau(tv, D, lambda t: -.44 + .30 * t ** 1.3, lambda t: .44 - .30 * t ** 1.3, 140.0, lambda u: 99.0 - 7.0 * (1 - np.abs(u * 2 - 1)) ** 1.1, "satin", "argent", 2.0, .6, .5, "auto", 14, 11, fil=(.9, .3))
    o.append(q)
    for i, z in enumerate((136.5, 129.0, 121.8, 115.0, 108.6)):                          # l'echelle de noeuds
        s_ = 1 - .13 * i
        p = pt(0, z, 3.4)
        for e in (1, -1):
            o.append(tag(petale(p, unit(A3(e, -.25, .22)), (0, -1, 0), 5.0 * s_, 1.9 * s_, "roi", "argent", .4, .35, .4, 6, 5, .3), "chest" if z > 118 else "belly"))
        o.append(tag(net(H.blob(tuple(p + (0, -.8, 0)), (1.0 * s_, .8, 1.0 * s_), "argent", sub=2), 22), "chest" if z > 118 else "belly"))
    for s in (1, -1):
        for a0, m_ in ((.98, "argent"), (1.72, "argentp"), (2.45, "argent")):              # baleines
            o.append(couture_(tv, D, [(s * a0, 143), (s * a0 * .97, 128), (s * a0 * .93, 112), (s * a0 * .97, 100)], 1.9, m_, .32, "auto", 26))
    # Le dos : lacage, et les pitons ou l'on accrochait des fils, coupes net
    for i in range(8):
        z = 138 - 4.6 * i
        for s in (1, -1):
            p = pt(PI + s * .27, z, 2.0)
            o.append(tag(anneau_(p, (1, 0, 0), (0, 0, 1), .85, .26, "argent", 11, 4), "auto"))
            if i < 7:
                P = [pt(PI + s * .27, z, 2.3), pt(PI, z - 2.3, 2.9 + .3 * s), pt(PI - s * .27, z - 4.6, 2.3)]
                o.append(tag(net(tube(spline(P, 8), .30, 5, M["satin"]), 24), "auto"))
    for s in (1, -1):
        p = pt(PI + s * .72, 136, 1.9)
        o.append(tag(anneau_(p + nm(PI + s * .72) * .8, (0, 0, 1), nm(PI + s * .72), 1.7, .42, "argent", 17, 6), "chest"))
        for j_, l in enumerate((9, 14)):
            q = p + nm(PI + s * .72) * 1.6
            o.append(tag(net(tube(spline([q, q + (s * (1 + j_), 1.2, -l * .4), q + (s * (2.4 - j_), .8, -l)], 10), [.24, .24, .20, .10], 4, M["fils"]), 0), "chest"))
    # Collerette empesee : elle habille le cou, haute derriere, ouverte devant
    a, w = np.meshgrid(np.linspace(.30, TAU - .30, 121), np.linspace(0, 1, 6))
    dos = .5 - .5 * np.cos(a)
    R = 6.6 + (6.2 + 3.4 * dos) * w
    z = 153.0 + 1.6 * dos + (1.0 + 5.4 * dos ** 1.5) * w + 1.45 * w ** .7 * np.sin(a * 17)
    Gf = np.stack([np.sin(a) * R, .9 - np.cos(a) * R * .98, z], 2)
    o.append(tag(_coque(Gf, "dentelle", "argent", (0, .9, 140), .30, .40, .12, .10, -.2, 120, 5, False, (0, 1, 1, 1), True, angle=24), "neck"))
    o.append(col_montant(148.8, 156.0, 7.9, 6.5, "noirr", "argent", .7, .0, 1.02, .6, .4, "neck"))
    o += tags(cabochon((0, -7.2, 153.6), 1.5, 1.9, "saphir", "argent", (0, -1, .1), 1.1, 16, .45), "neck")
    p = A3(0, -7.6, 151.4)
    o += tags([net(tube([p, p + (0, -.6, -2.6)], .20, 4, M["fils"]), 0), etoile_(p + (0, -.7, -4.0), (0, -1, .1), 1.7, .44, .6, "argent")], "neck")
    # La robe : courte devant, ouverte sur le pantalon, longue derriere
    prof = [(14.6, 101.5), (22.0, 95), (28.5, 82), (32.0, 62), (34.5, 40)]
    ch = dechire(34, 39, (.0, 3.2), 3)
    ourl = lambda t: 33 * np.clip(np.cos(t), 0, 1) ** .8 + 4 - ch((t % TAU) / TAU)
    ouvert = 2.35
    o.append(jupe(prof, 8, 3.4, "nuit", "argent", ouvert, 0.0, .86, -1.2, 39, .55, .9, 20, 92, "roi", (.9, .4), ourl, .40, nv=15, nu=74))
    ws = lambda P: .34 * np.clip((101 - P[:, 2]) / 60, 0, 1) ** 1.4
    Rj = lambda z: np.interp(z, [40, 62, 82, 95, 101.5], [34.5, 32, 28.5, 22, 14.6])
    # Basques en feston devant, sur les hanches
    for s in (1, -1):
        th = np.linspace(.42, 1.75, 21)[None] * s
        w = np.linspace(0, 1, 9)[:, None]
        q = np.sin((np.abs(th) - .42) / 1.33 * PI)
        Z = 101.8 - (6 + 12.5 * q ** .7) * w
        R = np.maximum(Rj(Z) * .97, 15) + 2.4 + 2.2 * np.sin(w * PI) * q
        o.append(tag(coque(np.stack([np.sin(th) * R, -1.2 - np.cos(th) * R * .88, Z], 2), "roi", "argent", (0, -1.2, 95), .6, .6, .22, .14, -.3, 20, 8, False, (1, 1, 1, 1), True, doublure="satin", fil=(.8, .35), angle=28), "skirt", ws))
    # Trois petales tombent de la ceinture devant : ils ferment la robe sur le pantalon
    for c0, larg_, l, m_, dR in ((-.40, .34, 17.5, "nuit", .0), (.40, .34, 17.5, "nuit", .0), (0, .30, 24.0, "satin", 1.3)):
        u, w = np.linspace(-1, 1, 15)[None], np.linspace(0, 1, 12)[:, None]
        th = c0 + u * larg_ * (1 - .12 * w)
        Z = 101.6 - l * w * (1 - .55 * np.abs(u) ** 1.8)
        Gp = drape(tv, D, th, Z, 3.4, 0, lisse=1.6, bas=88.0)
        Gp = Gp + unit((Gp - (0, -1.2, 0)) * (1, 1, 0)) * (dR + 2.6 * w ** .8 + .45 * np.cos(u * 7) * w)[..., None]
        o.append(tag(coque(Gp, m_, "argent", (0, -1.2, 92), .55, .7, .22, .14, -.2, 14, 11, False, (0, 1, 1, 1), True, doublure="roi", fil=(.8, .32), angle=28), "skirt", ws))
        o += [tag(x_, "skirt", ws) for x_ in gland(tuple(Gp[-1, 7] + (0, -.3, .4)), 6.0, "roi" if c0 else "argentp", "argent", 1.1)]
    # Le rideau de scene : trois festons releves par des cordons, franges d'argent, glands
    B = [PI - 1.42, PI - .48, PI + .48, PI + 1.42]
    for e in range(2):                                                               # deux rangs, celui du dessous plus long
        z0, sag, dr = ((101.5, 21, 3.6), (93.0, 34, 1.7))[e]
        if e:
            B2 = [PI - 1.30, PI, PI + 1.30]
        else:
            B2 = B
        for i in range(len(B2) - 1):
            u, w = np.linspace(0, 1, 27)[None], np.linspace(0, 1, 17)[:, None]
            arc_ = np.sin(u * PI) ** .75
            th = B2[i] + (B2[i + 1] - B2[i]) * (u + .05 * np.sin(u * TAU) * w)
            Z = z0 - (7.5 + sag * arc_) * w
            pl = 1.25 * pli(w * (5.5 + 1.5 * e) + .25 * np.cos(u * TAU)) * arc_ + .8 * pli(u * 6 + .4 * w) * (1 - arc_) * w
            R = Rj(Z) + 3.3 + dr + pl + 2.6 * np.sin(w * PI * .85) * arc_
            Gd = np.stack([np.sin(th) * R, -1.2 - np.cos(th) * R * .88, np.broadcast_to(Z, R.shape)], 2)
            o.append(tag(coque(Gd, "rideau", "argent", (0, -1.2, 95), .7, 1.0, .26, .16, -.3, 26, 16, False, (1, 1, 1, 1), True, doublure="roi", angle=28), "skirt", ws))
            for j_ in range(1, 26):                                                    # franges
                p = Gd[-1, j_]
                n_ = unit((p - (0, -1.2, p[2])) * (1, 1, 0))
                l = 4.2 + .5 * (j_ % 2)
                if j_ % (1 + e) == 0:
                    o.append(tag(net(tube([p + n_ * .1, p + n_ * .5 - (0, 0, l * .6), p + n_ * .2 - (0, 0, l)], [.30, .42, .12], 4, M["argent" if j_ % 2 else "argentp"]), 0), "skirt", ws))
    for i, a_ in enumerate(B):                                                          # cordons et glands
        n_ = nm(a_)
        P = [A3(math.sin(a_) * r_, -1.2 - math.cos(a_) * r_ * .88, z_) for r_, z_ in ((18.5, 102), (26.5, 96), (29.0, 90))]
        o += [tag(net(x_, 0), "skirt", ws) for x_ in corde(P, 1.15, "argent", 6, 16, 2, 5)]
        o += [tag(x_, "skirt", ws) for x_ in gland(tuple(P[-1]), 9.5, "argentp", "argent", 1.8)]
    o += tags(noeud(A3(0, 18.5, 102.0), (0, 1, .15), (0, 0, 1), 13.5, "roi", "argent", (30, 36), 1.6), "pelvis")
    o.append(bague(tv, D, 100.6, 1.9, .0, 0, "noirr", "argent", 2.0, .7, t="pelvis", bord=.35))
    # Chatelaine : ciseaux d'argent (jamais servis depuis), bobines
    p, n_ = pt(-1.05, 97, 6.8), nm(-1.05)
    e = np.cross((0, 0, 1), n_)
    C = []
    for s in (1, -1):
        c = p + (0, 0, -6.5) + e * s * 1.7
        C.append(anneau_(c, e, (0, 0, 1), 1.55, .42, "argent", 17, 6))
        C.append(poutre([c - (0, 0, 1.4), p - (0, 0, 10.6), p - (0, 0, 14) - e * s * .6, p - (0, 0, 20.5) - e * s * 1.7], [.42, .70, .62, .12], [.30], "argent", tuple(n_), 4, 7, 9, 20))
    C += [net(H.blob(tuple(p - (0, 0, 10.6) + n_ * .3), (.55,) * 3, "saphir", sub=1), 0)]
    for q in ((0, 0, 1.0), ):
        C += [net(x_, 24) for x_ in chaine_([p + (0, 0, 3.5) - n_ * 2.0, p + (0, 0, -1.0), p - (0, 0, 4.8)], .85, "argentp")]
    o += [tag(x_, "skirt", ws) for x_ in C]
    for i, a_ in enumerate((.80, 1.08, 1.36)):
        p = pt(a_, 95 - 2.2 * (i % 2), 9.4)
        o += [tag(x_, "skirt", ws) for x_ in bobine(p - (0, 0, 5), nm(a_ + 1.2), 2.3, 4.0, 12, ("laqueb", "laquew", "roil")[i]) + [net(tube([p + (0, 0, 4), p - (0, 0, 2.6)], .28, 4, M["argentp"]), 0), net(tube(spline([p - (0, 0, 7), p + n_ * .3 - (0, 0, 11), p + e * .8 - (0, 0, 16 + 3 * i)], 9), [.20, .18, .06], 4, M["fils"]), 0)]]
    # Manches : bouffante et longue a gauche, retroussee a droite sur le brassard aux bobines
    for c_, sd in (("l", 5), ("r", 8)):
        manche_(k, "nuit", c_, ((-.06, .10, .45, .75, 1.0), (1.0, 1.4, 2.1, 3.7, 2.7)), seed=sd, plis=9, creux=1.7, fronce=((.06, .08, 55, 1.1), (.90, .08, 55, .9)))
        for i, a_ in enumerate((-.75, .55, 1.75, 2.95)):                                  # rubans piques en long, comme des cotes de rideau
            couture_m(k, k.vb, k.A, k.b, k.a, [(a_, .13), (a_, .40), (a_, .70), (a_, .97)], np.interp(np.linspace(.13, .97, 26), [.10, .45, .75, 1.0], [3.4, 4.5, 6.2, 5.0])[:, None], "argent" if i % 2 else "roi", .42, "upperarm_l", c_)
        piece_(k, k.vb, k.A, k.b, k.a, .72, 1.58, .30, .66, "satin", "roi", 4.4, "upperarm_l", c_, .5, .45, 9, 9, bombe=.8)     # creve doublee de satin
        k.membre(gaine(k.vb, k.A, k.b, k.a, (.02, .12), ([.02, .12], [2.6, 2.8]), "roi", "argent", 0, 0, (), 6, 34, .5, .5, (1, 1), dos=True, nv=5, far=20), "upperarm_l", c_)
        d_, f_, l_ = repere(k.b, k.a)
        for tier, (t0, l, ev) in enumerate(((.05, 9.5, 5.2), (.03, 6.0, 3.8))):             # engageantes : deux volants de dentelle au coude
            a, w = np.meshgrid(np.linspace(0, TAU, 57)[:-1], np.linspace(0, 1, 7))
            dn = unit(k.c - k.b)
            R = 5.3 + ev * w ** .8 + .9 * w * pli(a * 9 + tier)
            bas = l * (1 + .45 * np.clip(-np.cos(a - PI * .0), 0, 1))
            f2 = unit(f_ - dn * (f_ @ dn))
            l2 = np.cross(dn, f2)
            P = k.b + d_ * .8 + dn[None, None] * (bas * w)[..., None] + (f2[None, None] * np.cos(a)[..., None] + l2[None, None] * np.sin(a)[..., None]) * R[..., None]
            k.membre(coque(P, "dentelle", "argent", tuple(k.b), .30, .45, .14, .12, -.2, 56, 6, True, (0, 1, 0, 0), True, angle=28), "lowerarm_l", c_)
    avant_(k, "roi", "l", ((.06, .30, .70, 1.10), (1.0, 1.1, 1.2, 1.2)), (.06, 1.10), 7, "argent", (1, 0), ((.60, .30, 40, .5),))
    for i in range(6):                                                               # petits boutons du poignet
        p = enroule(k.vb, k.A, k.c, k.b, np.array([[1.75]]), np.array([[.12 + .09 * i]]), 1.8, 20, 0)[0, 0]
        for x_ in cabochon(tuple(p), .62, .62, "argent", None, tuple(unit(p - (k.c + (k.b - k.c) * (.12 + .09 * i)))), .5, 8):
            k.membre(net(x_, 22), "lowerarm_l", "l")
    k.membre(gaine(k.vb, k.A, k.c, k.b, (.04, .74), ([.04, .4, .74], [.6, .7, .9]), "cuirn", "argent", 0, 0, (), 12, 36, .5, .5, (1, 1), dos=True, nv=10, far=18), "lowerarm_l", "r")
    for i in range(4):
        t = .14 + .15 * i
        p = enroule(k.vb, k.A, k.c, k.b, np.array([[1.35]]), np.array([[t]]), 3.4, 20, 0)[0, 0]
        for x_ in bobine(p, unit(k.b - k.c), 1.9, 5.0, 12, ("laquew", "roil")[i % 2]):
            k.membre(x_, "lowerarm_l", "r")
        P = enroule(k.vb, k.A, k.c, k.b, np.linspace(-PI, PI, 25)[:, None], np.full((25, 1), t), 1.4, 18, .5)[:, 0]
        k.membre(net(tube(P, .42, 5, M["cuirb"]), 24), "lowerarm_l", "r")
    # Mains poudrees, une bague et un fil d'argent a chaque doigt
    r = np.random.default_rng(9)
    for s in (1, -1):
        o.append(main_(k, s, "chair", TEINT))
        for i, d in enumerate(("index", "middle", "ring", "pinky", "thumb")):
            a, b = np.array(j(d + "_02", s), float), np.array(j(d + "_03", s), float)
            e = unit(b - a)
            u = unit(np.cross(e, (.1, .2, 1)))
            p = b + e * .5
            R = 1.02 if d != "thumb" else 1.2
            tg = "hand_l" if s > 0 else "hand_r"
            o.append(tag(anneau_(p, u, np.cross(e, u), R, .36, "argent", 13, 6), tg))
            if s > 0:                                                                # main libre : les fils pendent et luisent
                q = p + e * 2.0
                l = 30 + 5 * (i % 3) - 6 * (d == "thumb")
                x_ = (i - 2) * 1.7
                P = [p + u * R * .6, q + (0, -.6, -1.6), q + (.4 * x_, -2.4, -l * .35), q + (.9 * x_, .4 * x_ - 1.0, -l * .7), q + (.7 * x_ + r.uniform(-2, 2), 2.0, -l)]
                o.append(tag(net(tube(spline(P, 16), [.26, .26, .24, .22, .20, .05], 5, M["fil_a" if i % 2 else "fil_b"]), 0), tg))
                o.append(tag(net(H.blob(tuple(P[-1]), (.55, .55, .9), "argent", sub=1), 20), tg))
    # Le pantalon raye, long, sur des bottines a boutons
    jambe_(k, "raye", ((-.02, .12, .45, .80, 1.0), (1.2, 1.9, 1.9, 1.7, 1.6)), plis=7, creux=1.3, fronce=((.08, .10, 45, 1.2), (.30, .08, 40, .5), (.86, .10, 36, .9)))
    tibia_(k, "raye", (.17, 1.03), ((.17, .30, .60, .85, 1.03), (3.3, 2.8, 2.1, 1.9, 1.7)), ((.93, .09, 46, 1.1), (.30, .12, 48, 1.3), (.55, .07, 40, .5)), 7, 1.2)
    k.membre(gaine(k.vj, k.L, k.p, k.g, (.90, 1.00), ([.90, 1.00], [3.5, 3.7]), "roi", "argent", 0, 0, (), 6, 40, .5, .5, (1, 1), dos=True, nv=5, far=22), "calf_l")      # jarretieres : elles ferment le genou
    d_, f_, l_ = repere(k.p, k.g)
    q = enroule(k.vj, k.L, k.p, k.g, np.array([[.95]]), np.array([[.95]]), 4.2, 22, 0)[0, 0]
    e_ = unit(q - (k.p + (k.g - k.p) * .95))
    for e in (1, -1):
        k.membre(petale(q, unit(np.cross(d_, e_) * e + d_ * .3), tuple(e_), 5.4, 2.1, "roi", "argent", .4, .35, .4, 6, 5, .3), "calf_l")
        k.membre(ruban([q, q + np.cross(d_, e_) * e * 1.6 - d_ * 4 + e_ * .6, q + np.cross(d_, e_) * e * 2.8 - d_ * 9 + e_ * .4], 1.1, "roi", "argent", tuple(np.cross(d_, e_)), "calf_l", .1, .3, .3, 9, larg=(.5, 1, 1.1), dehors=tuple(q - e_ * 30)), "calf_l")
    k.membre(net(H.blob(tuple(q + e_ * .5), (1.1, 1.1, 1.1), "argent", sub=2), 22), "calf_l")
    k.membre(gaine(k.vj, k.L, k.p, k.g, (.13, .24), ([.13, .24], [4.0, 3.6]), "nuit", "argent", 0, 0, (), 6, 40, .5, .5, (1, 1), dos=True, nv=5, far=22), "calf_l")
    couture_m(k, k.vj, k.L, k.g, k.h, [(PI / 2, .02), (PI / 2, .5), (PI / 2, .97)], 2.3, "argent", .42, "thigh_l")
    couture_m(k, k.vj, k.L, k.p, k.g, [(PI / 2, .24), (PI / 2, .6), (PI / 2, 1.0)], 2.6, "argent", .42, "calf_l")
    couture_m(k, k.vj, k.L, k.g, k.h, [(PI, .02), (PI + .1, .45), (PI, .92)], 2.2, "roi", .34, "thigh_l")
    piece_(k, k.vj, k.L, k.p, k.g, -.70, .72, .84, 1.12, "roi", "argent", 2.3, "calf_l", "l", .45, .4, 9, 9, croix="satin")
    piece_(k, k.vj, k.L, k.g, k.h, PI - .75, PI + .60, .30, .54, "nuit", "satin", 2.4, "thigh_l", "r", .45, .4, 9, 9, croix="satin")
    piece_(k, k.vj, k.L, k.p, k.g, PI - .65, PI + .60, .50, .74, "satin", "roi", 2.5, "calf_l", "l", .45, .4, 9, 9, croix="roi")
    F = chausse(k, "cuirn", "sombre", 15, pointe_=1.10)
    semelle(k, F, "sombre", 2.0)
    bout(k, F, "argentp", 15.0, 800)
    vj = k.vj
    for i in range(4):
        z = 4.6 + 2.6 * i
        q = enroule(vj, F, k.p, k.g, np.array([[1.25]]), np.array([[(z - k.p[2]) / (k.g[2] - k.p[2])]]), .8, 20, 0)[0, 0]
        for x_ in cabochon(tuple(q), .70, .70, "argent", None, (1, -.3, 0), .5, 8):
            k.membre(net(x_, 22), "foot_l" if z < 9 else "calf_l")
    q = k.e + A3(-.6, 3.6, 5.2)
    for e in (1, -1):
        k.membre(petale(q, unit(A3(e, -.2, .35)), (0, -.5, 1), 4.0, 1.5, "roi", "argent", .4, .3, .4, 6, 5, .28), "foot_l")
    k.membre(net(H.blob(tuple(q + (0, -.2, .5)), (.9, .9, .8), "argent", sub=2), 22), "foot_l")
    allege(o, ("cuirn", "sombre", "cuirb", "noirr"), .5)
    allege(o, ("chair",), .55)
    W_ = croix()
    bilan(o)
    bilan(T)
    bilan(W_)
    fonte(o, T, W_)
    o += pour_arme(W_)
    log("corps")
    return o, T


if __name__ == "__main__":
    principal2(globals())
