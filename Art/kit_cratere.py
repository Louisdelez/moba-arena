"""Kit du Cratere de Verival : ville d'ateliers batie autour d'une etoile tombee. Ardoise, cuivre verdi, laiton, brique, cristaux violets et bleus.

Lancer : pool.ps1 'kit_cratere:tour' ...      (tour essai : apercu rapide sans cuisson)
Repere : pivot au sol au milieu de la base, pieces longues sur Y, facade vers +X, pied enterre de 40.
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import apparition as A_
import kit_pont as KP
import kit_val as KV
from kit_pont import aiguille, boudin, bouquet, champ, enveloppe, face_x, gravure, noeud, tresse
from kit_val import *

YY, ZZ = np.array((0, 1.0, 0)), np.array((0, 0, 1.0))


# ================================================================== Matieres
def mats():
    KV.mats()
    Q = U.M
    Q["st"] = paint("pierre", (.074, .070, .082), (.196, .184, .190), (.372, .350, .335), .035, .82, tint=.75, edge=1.4, cavity=.92, ao=18, bump=.45, bump_scale=.18)
    Q["mid"] = paint("pierre_moyenne", (.056, .053, .066), (.146, .138, .150), (.286, .270, .272), .035, .84, tint=.75, edge=1.4, cavity=.92, ao=18, bump=.45, bump_scale=.18)
    Q["sd"] = paint("pierre_sombre", (.036, .034, .046), (.094, .090, .106), (.196, .188, .200), .035, .84, tint=.7, edge=1.4, cavity=.92, ao=18, bump=.45, bump_scale=.18)
    Q["brique"] = paint("pierre_brique", (.070, .030, .024), (.205, .088, .062), (.365, .190, .135), .05, .86, tint=1.5, edge=1.2, cavity=.95, ao=10, bump=.5, bump_scale=.4)
    Q["mortier"] = paint("pierre_mortier", (.050, .046, .048), (.118, .108, .106), (.205, .190, .180), .06, .95, edge=.4, cavity=.95, ao=8, bump=.5, bump_scale=.5)
    Q["ardoise"] = paint("pierre_ardoise", (.024, .028, .044), (.066, .077, .108), (.150, .168, .212), .05, .62, tint=.70, edge=1.4, cavity=.95, ao=10, bump=.5, bump_scale=.4)
    Q["cuivre"] = paint("cuivre", (.110, .046, .026), (.330, .150, .080), (.640, .360, .210), .05, .40, .85, tint=.8, edge=1.3, cavity=.95, ao=12, bump=.3, bump_scale=.4)
    Q["vert"] = paint("cuivre_verdi", (.036, .090, .082), (.092, .212, .184), (.215, .375, .315), .04, .62, .40, tint=.80, edge=1.0, cavity=.95, ao=14, bump=.4, bump_scale=.4, edge_col=(.62, .40, .26))
    Q["laiton"] = paint("laiton", (.120, .072, .024), (.350, .225, .078), (.700, .510, .230), .05, .36, .90, tint=.5, edge=1.3, cavity=.95, ao=10, bump=.25, bump_scale=.4)
    Q["fer"] = paint("fer", (.030, .031, .040), (.082, .084, .102), (.215, .218, .245), .06, .48, .80, tint=.5, edge=1.4, cavity=.9, ao=10, bump=.4, bump_scale=.4)
    Q["wood"] = paint("bois", (.034, .022, .017), (.108, .072, .052), (.235, .172, .124), .05, .9, tint=.8, streak=(1, 1, .14), edge=1.3, ao=12, bump=.6, bump_scale=.4)
    Q["poutre"] = paint("bois_poutre", (.024, .017, .016), (.070, .050, .043), (.165, .126, .104), .05, .9, tint=.6, streak=(1, 1, .14), edge=1.3, ao=12, bump=.6, bump_scale=.4)
    Q["crepi"] = paint("pierre_crepi", (.100, .084, .074), (.250, .215, .185), (.405, .362, .312), .025, .93, tint=.5, edge=.9, cavity=1.0, ao=20, bump=.5, bump_scale=.25)
    Q["lampe"] = paint("lampe", (.42, .17, .035), (.80, .42, .10), (1.0, .76, .36), .045, .4, emis=.75, edge=.2, cavity=.2, ao=4, cool=0, genre=None)
    Q["astre"] = paint("cristal_astre", (.070, .046, .310), (.190, .140, .690), (.430, .370, .900), .018, .16, tint=.7, edge=1.8, cavity=.4, ao=18, bump=.2, emis=.42, cool=0, genre=None, edge_col=(.84, .82, 1.0), cav_col=(.03, .02, .16))
    Q["nuit"] = paint("cristal_nuit", (.024, .022, .120), (.070, .064, .310), (.210, .200, .560), .018, .18, tint=.8, edge=1.8, cavity=.5, ao=18, bump=.2, emis=.14, cool=0, genre=None, edge_col=(.70, .70, 1.0), cav_col=(.015, .01, .08))
    Q["vive"] = Q["astre"]
    Q["vitre"] = paint("lampe_vitre", (.060, .036, .044), (.175, .098, .066), (.330, .205, .115), .030, .22, tint=1.0, emis=.22, edge=.4, cavity=.6, ao=10, cool=0, genre=None)
    Q["coeur"] = paint("coeur_etoile", (.12, .06, .58), (.27, .17, .86), (.62, .54, 1.0), .03, .3, tint=1.0, emis=.80, edge=.2, cavity=.2, ao=4, cool=0, genre=None)
    Q["sider"] = paint("metal_etoile", (.026, .024, .042), (.090, .084, .132), (.290, .275, .400), .03, .34, .85, tint=1.0, edge=1.5, cavity=.95, ao=22, bump=.35, bump_scale=.25, edge_col=(.62, .58, .80))
    Q["equipe"] = paint("email_equipe", (.30, .30, .30), (.52, .52, .52), (.78, .78, .78), .03, .30, team=1, emis=.55, edge=1.0, cavity=.4, ao=8, cool=0, genre=None, cav_col=(.14, .14, .14))
    Q["gem"] = paint("cristal_equipe", (.085, .085, .085), (.30, .30, .30), (.70, .70, .70), .020, .20, team=1, tint=1.05, emis=.55, edge=1.7, cavity=.3, ao=20, cool=0, genre=None, cav_col=(.08, .08, .08), edge_col=(.92, .92, .92))
    Q["vite"] = paint("lueur_vitesse", (.62, .30, .03), (.95, .60, .12), (1.0, .90, .48), .04, .3, emis=1.0, edge=.2, cavity=.2, ao=4, cool=0, genre=None)
    Q["bache"] = paint("tissu_bache", (.085, .052, .110), (.200, .130, .250), (.340, .250, .400), .035, .9, tint=1.0, streak=(1, 1, .25), edge=.8, cavity=.9, ao=18, bump=.45, bump_scale=.45, genre=None)
    Q["ocre"] = paint("tissu_ocre", (.150, .085, .030), (.330, .205, .085), (.500, .360, .190), .035, .9, tint=1.0, streak=(1, 1, .25), edge=.8, cavity=.9, ao=18, bump=.45, bump_scale=.45, genre=None)
    synchro()


def debut():
    reset()
    mats()


# ================================================================== Pieces repetees
FORMES = {"rect": [(-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5)],
          "ardoise": [(-.5, -.30), (-.24, -.5), (.24, -.5), (.5, -.30), (.5, .5), (-.5, .5)]}


def ecailles(C, U_, V_, W, Hh, E, seed, mat, forme="rect", jeu=.03, ch=.4, dev=.02):
    """Beaucoup de petites plaques biseautees en un seul objet : centre, axes de la face, largeur, hauteur, epaisseur."""
    g = rng(seed)
    C = np.asarray(C, float).reshape(-1, 3)
    n = len(C)
    if not n:
        return None
    U_, V_ = (np.broadcast_to(np.asarray(q, float), (n, 3)) + g.normal(0, dev, (n, 3)) for q in (U_, V_))
    U_ = U_ / np.linalg.norm(U_, axis=1)[:, None]
    N_ = np.cross(U_, V_)
    N_ /= np.linalg.norm(N_, axis=1)[:, None]
    V_ = np.cross(N_, U_)
    W, Hh, E = (np.broadcast_to(np.asarray(q, float), (n,)) for q in (W, Hh, E))
    S = np.array(FORMES[forme])
    k = len(S)
    m = np.minimum(W, Hh)[:, None]
    a = S[None, :, 0] * W[:, None] + g.normal(0, 1, (n, k)) * m * jeu
    b = S[None, :, 1] * Hh[:, None] + g.normal(0, 1, (n, k)) * m * jeu
    c = E[:, None] * ch
    r = np.hypot(a, b) + 1e-6
    ia, ib = a - np.sign(a) * np.minimum(c, np.abs(a) * .8), b - np.sign(b) * np.minimum(c, np.abs(b) * .8)
    z = np.stack([np.broadcast_to(-E[:, None] / 2, (n, k)), np.broadcast_to(E[:, None] / 2 - c, (n, k)), np.broadcast_to(E[:, None] / 2, (n, k)) + g.normal(0, .06, (n, k)) * E[:, None]], 1)
    A = np.stack([a, a, ia], 1)
    B = np.stack([b, b, ib], 1)
    V = C[:, None, None] + A[..., None] * U_[:, None, None] + B[..., None] * V_[:, None, None] + z[..., None] * N_[:, None, None]
    F = []
    for i in range(n):
        o = i * 3 * k
        for q in range(2):
            F += [(o + q * k + j, o + q * k + (j + 1) % k, o + (q + 1) * k + (j + 1) % k, o + (q + 1) * k + j) for j in range(k)]
        F.append(tuple(o + 2 * k + j for j in range(k)))
    q = mesh("ecailles", V.reshape(-1, 3), F, M[mat], False)
    set_col(q, "tint", np.repeat(g.uniform(0, 1, n), 3 * k).astype(np.float32))
    return q


def libres(L, T, z):
    """Intervalles libres d'une rangee a hauteur z, trous = (y0, y1, z0, z1)."""
    I = [(0.0, L)]
    for t in T:
        if t[2] < z < t[3]:
            I = [q for a, b in I for q in ((a, min(b, t[0])), (max(a, t[1]), b)) if q[1] - q[0] > 1]
    return I


def briques(o, L, H0, seed, trous=(), crete=None, z0=0.0, bl=33.0, bh=12.4, ep=11.0, mat="brique", manque=.015, x=0.0):
    """Parement de briques le long de Y, face en x ; crete(y) limite la hauteur."""
    g = rng(seed)
    C, W, Hh, G, GW, GH = [], [], [], [], [], []
    n = max(1, int(round((H0 - z0) / bh)))
    h = (H0 - z0) / n
    for i in range(n):
        z = z0 + (i + .5) * h
        for a, b in libres(L, trous, z):
            if crete is not None:
                q = np.linspace(a, b, 60)
                q = q[np.array([crete(p) for p in q]) > z + h * .3]
                if len(q) < 2:
                    continue
                a, b = q[0], q[-1]
            G.append((x - ep * .5 - 2.4, (a + b) / 2, z))
            GW.append(b - a)
            GH.append(h + .6)
            J = np.arange(a - bl * (.5 if i % 2 else 0) - (a % bl), b + bl, bl)
            J = np.unique(np.clip(J, a, b))
            for p, q in zip(J, J[1:]):
                if q - p > 4 and g.random() > manque:
                    C.append((x - ep / 2 + g.normal() * .7, (p + q) / 2, z))
                    W.append(q - p - 1.5)
                    Hh.append(h - 1.5)
    o.append(ecailles(C, YY, ZZ, W, Hh, ep, seed + 1, mat, jeu=.035, ch=.16, dev=.012))
    o.append(ecailles(G, YY, ZZ, GW, GH, ep, seed + 2, "mortier", jeu=0, ch=.01, dev=0))


def tole(o, C, U_, V_, W, H, e, seed, mat, clous=True):
    """Plaque de metal bombee avec ses rivets."""
    o.append(ecailles([C], U_, V_, W, H, e, seed, mat, jeu=.004, ch=.45, dev=0))


def rivets(o, P, N_, r, mat="laiton"):
    """Tetes de rivets : demi-spheres basses fusionnees."""
    P, N_ = np.asarray(P, float).reshape(-1, 3), np.asarray(N_, float)
    N_ = np.broadcast_to(N_, P.shape)
    V, F = [], []
    for p, n in zip(P, N_):
        n = n / np.linalg.norm(n)
        x = np.cross(n, (0, 0, 1.0) if abs(n[2]) < .9 else (1.0, 0, 0))
        x /= np.linalg.norm(x)
        y = np.cross(n, x)
        b = len(V)
        for h, k in ((-.1, 1.0), (.45, .82)):
            V += [p + (x * math.cos(a) + y * math.sin(a)) * r * k + n * r * h for a in np.arange(7) * TAU / 7]
        V.append(p + n * r * .72)
        F += [(b + i, b + (i + 1) % 7, b + 7 + (i + 1) % 7, b + 7 + i) for i in range(7)] + [(b + 7 + i, b + 7 + (i + 1) % 7, b + 14) for i in range(7)]
    o.append(mesh("rivets", np.array(V), F, M[mat], True))


def engrenage(R, e, n, seed, mat="laiton", rayons=5, dent=.13, moyeu=.22, jante=.24):
    """Roue dentee a plat, axe Z, milieu en z = 0."""
    g = rng(seed)
    k = 4 * n
    a = np.arange(k) / k * TAU
    r = np.where(np.isin(np.arange(k) % 4, (0, 1)), R, R * (1 - dent)) * (1 + g.normal(0, .004, k))
    a = a + np.where(np.arange(k) % 4 == 0, .16, np.where(np.arange(k) % 4 == 1, -.16, np.where(np.arange(k) % 4 == 2, -.10, .10))) * TAU / k
    ri = R * (1 - dent - jante)
    c = e * .16
    L = [(r, -e / 2 + c), (r, e / 2 - c), (r - c, e / 2), (np.full(k, ri + c), e / 2), (np.full(k, ri), e / 2 - c), (np.full(k, ri), -e / 2 + c), (np.full(k, ri + c), -e / 2), (r - c, -e / 2)]
    V = np.concatenate([np.stack([np.cos(a) * q, np.sin(a) * q, np.full(k, z)], 1) for q, z in L])
    m = len(L)
    F = [(i * k + j, i * k + (j + 1) % k, ((i + 1) % m) * k + (j + 1) % k, ((i + 1) % m) * k + j) for i in range(m) for j in range(k)]
    o = [net(mesh("roue", V, F, M[mat]), 28)]
    teinte(o[0], g.uniform(.3, .8))
    for i in range(rayons):
        q = i * TAU / rayons + .2
        o.append(madrier((math.cos(q) * R * moyeu * .7, math.sin(q) * R * moyeu * .7, 0), (math.cos(q) * (ri + c), math.sin(q) * (ri + c), 0), e * .55, R * .13, seed + i, mat, (0, 0, 1), usure=.2))
    o.append(lathe([(.01, -e * .75), (R * moyeu * .8, -e * .75), (R * moyeu, -e * .5), (R * moyeu, e * .5), (R * moyeu * .8, e * .75), (R * moyeu * .4, e * .75), (R * moyeu * .32, e * 1.0), (.01, e * 1.0)], 18, M[mat]))
    return o


def bride(o, p, d, r, mat="laiton", e=7.0, n=8):
    """Collerette boulonnee autour d'un tuyau."""
    p, d = np.asarray(p, float), np.asarray(d, float)
    d = d / np.linalg.norm(d)
    o.append(aligne(lathe([(r * .9, -e / 2), (r * 1.42, -e / 2), (r * 1.5, -e / 2 + 1), (r * 1.5, e / 2 - 1), (r * 1.42, e / 2), (r * .9, e / 2)], 22, M[mat], cap=False), p, p + d))
    x = np.cross(d, (0, 0, 1.0) if abs(d[2]) < .9 else (1.0, 0, 0))
    x /= np.linalg.norm(x)
    y = np.cross(d, x)
    for s in (-1, 1):
        rivets(o, [p + d * s * (e / 2 - .3) + (x * math.cos(a) + y * math.sin(a)) * r * 1.24 for a in np.arange(n) * TAU / n], d * s, r * .12 + .5, "fer")


def conduit(o, K, r, seed, mat="cuivre", brides=(0, 1), n=None):
    """Tuyau de metal le long d'un chemin, avec collerettes aux fractions donnees."""
    n = n or max(12, int(sum(np.linalg.norm(np.subtract(a, b)) for a, b in zip(K, K[1:])) / 6))
    S = echine(K, n)
    o.append(teinte(tube(S, [r] * n, 16, M[mat]), float(rng(seed).uniform(.2, .8))))
    T = np.gradient(S, axis=0)
    for f in brides:
        i = int(round(f * (n - 1)))
        bride(o, S[i], T[i], r)


# ------------------------------------------------------------------ Toits
def pan(o, O, u, up, L, sA, sB, h, genre, seed, trous=()):
    """Pan de toit : coin bas O, egout le long de u (longueur L), montee up ; arete haute de sA a sB a la hauteur h."""
    g = rng(seed)
    O, u, up = (np.asarray(q, float) for q in (O, u, up))
    n = np.cross(u, up)
    K = [O, O + u * L, O + u * sB + up * h, O + u * sA + up * h]
    V = [p - n * 1.5 for p in K] + [p - n * 8 for p in K]
    q = mesh("volige", V, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], M["poutre"], False)
    o.append(teinte(q, .2))
    lo, hi = lambda t: sA * t / h, lambda t: L - (L - sB) * t / h
    hors = lambda s, t: any(a < s < b and c < t < d for a, b, c, d in trous)
    if genre == "ardoise":
        P, w = 21.0, 25.0
        C = []
        for j in range(int(h / P) + 1):
            t = j * P
            for i in range(-1, int(L / w) + 2):
                s = (i + .5 * (j % 2)) * w + g.normal() * .8
                if lo(min(h, t + P * .5)) - w * .35 < s < hi(min(h, t + P * .5)) + w * .35 and not hors(s, t + P * .5) and g.random() > .012:
                    C.append(O + u * float(np.clip(s, lo(min(t, h)) + w * .3 if sA else w * .4, hi(min(t, h)) - w * .3 if sB < L else L - w * .4)) + up * (min(t + P * .78, h - 6) - 4) + n * (3.4 + g.uniform(0, .9)))
        o.append(ecailles(C, u, up - n * .085, w * g.uniform(.86, .99, len(C)), P * 1.62, 3.6, seed + 1, "ardoise", "ardoise", .035, .35, .016))
    else:
        w, P = 34.0, 64.0
        C, W, Hh, S = [], [], [], []
        for i in range(int(math.ceil(L / w))):
            a, b = i * w, min(L, (i + 1) * w)
            s = (a + b) / 2
            H_ = h if sA <= s <= sB else (h * s / sA if s < sA else h * (L - s) / (L - sB))
            t = 0.0
            while t < H_ - 4:
                e = min(P * g.uniform(.85, 1.15), H_ - t)
                if H_ - t - e < 16:
                    e = H_ - t
                if not hors(s, t + e / 2):
                    C.append(O + u * s + up * (t + e / 2) + n * (1.2 + g.uniform(0, .8)))
                    W.append(b - a - .6)
                    Hh.append(e + 2)
                t += e
            S.append((a, h if sA <= a <= sB else (h * a / sA if a < sA else h * (L - a) / (L - sB))))
        S.append((L, h if sB >= L else 0))
        c = g.random(len(C)) < .16                           # quelques feuilles neuves, encore rouges
        C, W, Hh = np.array(C), np.array(W), np.array(Hh)
        o.append(ecailles(C[~c], u, up, W[~c], Hh[~c], 3.2, seed + 1, "vert", "rect", .008, .4, .006))
        if c.any():
            o.append(ecailles(C[c], u, up, W[c], Hh[c], 3.2, seed + 2, "cuivre", "rect", .008, .4, .006))
        for i, (s, H_) in enumerate(S):                      # joints debout
            if H_ > 14 and not hors(s, H_ * .3):
                p = O + u * float(np.clip(s, 2, L - 2)) + n * 4
                o.append(madrier(p, p + up * (H_ - 2), 5, 6, seed * 7 + i, "vert", tuple(u), usure=.4))


def comble(DX, DY, h, genre, seed, deb=22.0, debY=16.0, croupe=0.0, trous=(), trous2=(), faite="fer"):
    """Toit a deux pans (croupe = 0) ou a croupes, faite le long de Y, boite centree DX x DY, naissance en z = 0."""
    o = []
    k = h / (DX / 2)                                         # pente
    ze = -deb * k
    a, z = DX / 2 + deb, h
    up = np.array((-a, 0, z - ze))
    H_ = np.linalg.norm(up)
    up /= H_
    L = DY + 2 * debY
    c = croupe + (debY if croupe else 0)
    pan(o, (a, -L / 2, ze), YY, up, L, c, L - c, H_, genre, seed, trous)
    pan(o, (-a, L / 2, ze), -YY, up * (-1, 1, 1), L, c, L - c, H_, genre, seed + 3, trous2)
    if croupe:
        ub = np.array((0, -c, z - ze))
        Hb = np.linalg.norm(ub)
        ub /= Hb
        pan(o, (a, L / 2, ze), (-1, 0, 0), ub, 2 * a, a, a, Hb, genre, seed + 5)
        pan(o, (-a, -L / 2, ze), (1, 0, 0), ub * (1, -1, 1), 2 * a, a, a, Hb, genre, seed + 7)
        for sx in (-1, 1):
            for sy in (-1, 1):
                o.append(madrier((sx * a, sy * L / 2, ze + 5), (0, sy * (L / 2 - c), z + 6), 14, 8, seed + 11 + sx + 2 * sy, "vert" if genre != "ardoise" else "ardoise", (sy, -sx, 0), usure=.8))
    y0, y1 = -L / 2 + c, L / 2 - c
    m = max(1, int((y1 - y0) / 38))
    for i in range(m):                                       # faitieres
        p, q = y0 + (y1 - y0) * i / m, y0 + (y1 - y0) * (i + 1) / m
        o.append(place(taille(30, q - p - .8, 11, seed * 3 + i, M["vert" if genre != "ardoise" else "ardoise"], 7, 4, .4), (0, (p + q) / 2, z - 1 + rng(seed + i).normal() * .6)))
    for s in (-1, 1):                                        # epis de faitage
        if faite:
            o.append(place(lathe([(.01, 0), (6, 0), (4, 7), (7.5, 13), (3, 19), (1.6, 34), (.2, 52)], 8, M[faite], smooth=False), (0, s * (L / 2 - c - 5), z + 8)))
    if not croupe:                                           # rives
        for s in (-1, 1):
            for sx in (-1, 1):
                o.append(madrier((sx * a, s * (L / 2 - 1), ze - 3), (0, s * (L / 2 - 1), z - 3), 8, 15, seed + 21 + s + 3 * sx, "poutre", (0, 1, 0), usure=.8))
    for sx in (-1, 1):
        o.append(madrier((sx * (a - 3), -L / 2, ze - 6), (sx * (a - 3), L / 2, ze - 6), 6, 11, seed + 31 + sx, "poutre", usure=.7))
    return o


def pignon(L, h, genre, seed):
    """Triangle de mur sous un toit a deux pans : base le long de Y de 0 a L, face vers +X en x = 0."""
    o, cr = [], lambda y: h * (1 - abs(2 * y / L - 1)) - 6
    if genre == "brique":
        briques(o, L, h, seed, (), cr)
    else:
        q = mesh("crepi", [(-3, 0, 0), (-3, L, 0), (-3, L / 2, h - 4), (-14, 0, 0), (-14, L, 0), (-14, L / 2, h - 4)], [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], M["crepi"], False)
        apply_mod(q, "SUBSURF", levels=4, render_levels=4, subdivision_type="SIMPLE")
        P = getV(q)
        setV(q, P + np.array((1.0, 0, 0)) * (fbm(P / 26 + seed, 3, seed) * 1.6)[:, None])
        o.append(teinte(q, .4))
        o += [madrier((0, L / 2, 0), (0, L / 2, h - 10), 12, 14, seed + 1, "poutre"), madrier((0, L * .20, h * .36), (0, L * .80, h * .36), 11, 13, seed + 2, "poutre")]
        for s in (-1, 1):
            o.append(madrier((-1, L / 2 + s * L * .30, 4), (-1, L / 2 + s * 8, h * .62), 9, 11, seed + 4 + s, "poutre"))
    return o


# ------------------------------------------------------------------ Facades (le long de Y, face vers +X en x = 0)
def fenetre(o, y, z, w, h, seed, volets=False, bois="poutre", pierre=True):
    g = rng(seed)
    o.append(ecailles([(-9, y, z + h / 2)], YY, ZZ, w, h, 3, seed, "lampe", jeu=0, ch=.1, dev=0))
    for s in (-1, 1):
        o.append(madrier((-2, y + s * (w / 2 + 2), z - 4), (-2, y + s * (w / 2 + 2), z + h + 4), 13, 8, seed + s, bois, usure=.6))
        if volets:
            v = []
            for i in range(3):
                v.append(madrier((0, (i + .5) * w / 6.2, 0), (0, (i + .5) * w / 6.2, h + 2), 3.4, w / 6.6, seed + 9 + i, "wood", usure=.8))
            v += [madrier((2.6, 1, q), (2.6, w / 2 - 1, q), 2.4, 6, seed + 14, "wood", usure=.5) for q in (h * .2, h * .8)]
            o += pose(v if s > 0 else pose(v, (0, 0, 0), (0, 0, 0)), (4, y + s * (w / 2 + 6), z - 1), (0, 0, -14 if s > 0 else 194) if s > 0 else (0, 0, 180 + 14))
    o.append(madrier((-6, y, z), (-6, y, z + h), 5, 4.4, seed + 3, bois, usure=.5))
    for k in ((.5,) if h < 60 else (.36, .70)):
        o.append(madrier((-6, y - w / 2, z + h * k), (-6, y + w / 2, z + h * k), 5, 3.8, seed + 4, bois, usure=.5))
    o.append(place(taille(17, w + 26, 9, seed + 5, M["st" if pierre else bois], 8, 2.6, .8), (2, y, z - 11)))
    o.append(place(taille(15, w + 24, 12, seed + 6, M["st" if pierre else bois], 8, 2.6, .8), (0, y, z + h + 1)))


def porte(o, y, w, h, seed, arc=False):
    g = rng(seed)
    n = max(3, int(w / 15))
    for i in range(n):
        o.append(madrier((-8, y - w / 2 + (i + .5) * w / n, -3), (-8, y - w / 2 + (i + .5) * w / n, h), 5, w / n - .6, seed + i, "wood", usure=.8))
    for k in (.16, .55, .88):
        o.append(madrier((-4.6, y - w / 2 + 2, h * k), (-4.6, y + w / 2 - 6, h * k), 2.4, 7, seed + 20, "fer", usure=.4))
    rivets(o, [(-3.2, y - w / 2 + 8 + i * (w - 18) / 4, h * k) for k in (.16, .55, .88) for i in range(5)], (1, 0, 0), 1.6, "fer")
    for s in (-1, 1):
        o.append(place(taille(22, 18, h + 2, seed + 30 + s, M["st"], 9, 3.4, 1.2), (-1, y + s * (w / 2 + 8), -2)))
    o.append(place(taille(26, w + 46, 20, seed + 33, M["st"], 10, 4, 1.2), (0, y, h)))
    o.append(place(taille(46, w + 30, 12, seed + 34, M["mid"], 10, 4, 1.4), (18, y, -6)))
    o.append(place(lathe([(.01, 0), (3, 0), (3.6, 3), (.01, 4.6)], 10, M["laiton"]), (-4.4, y + w * .32, h * .46), (0, 90, 0)))


def colombage(o, L, H0, seed, fen=(), pas=74.0):
    """Etage a pans de bois : sablieres, poteaux, echarpes, crepi ; fen = (y, z, w, h)."""
    g = rng(seed)
    q = place(block(11, L - 6, H0 - 6, seed, M["crepi"], 16, .8), (-9, L / 2, 3))
    o.append(q)
    o += [madrier((-3, -2, z), (-3, L + 2, z), 17, 15, seed + 1 + int(z), "poutre") for z in (6, H0 - 7)]
    Y = [7, L - 7]
    for y, z, w, h in fen:
        Y += [y - w / 2 - 11, y + w / 2 + 11]
    Y = sorted(Y)
    X = []
    for a, b in zip(Y, Y[1:]):
        k = int((b - a) / pas) if not any(a < f[0] < b for f in fen) else 0
        X += [a + (b - a) * (i + 1) / (k + 1) for i in range(k)]
    Y = sorted(Y + X)
    for i, y in enumerate(Y):
        o.append(madrier((-3, y, 10), (-3, y, H0 - 12), 14, 12.5, seed + 20 + i, "poutre"))
    for i, (a, b) in enumerate(zip(Y, Y[1:])):
        if b - a > 34 and not any(a < f[0] < b for f in fen):
            s = 1 if i % 2 else -1
            m = (a + b) / 2
            o.append(madrier((-4, m - s * (b - a) * .42, 14), (-4, m + s * (b - a) * .42, H0 - 15), 10, 11, seed + 50 + i, "poutre"))
    for i, (y, z, w, h) in enumerate(fen):
        f = []
        fenetre(f, y, z, w, h, seed + 70 + i * 9, True, "poutre", False)
        o += pose(f, (8, 0, 0))


def cote(L, k, B):
    """Pose une facade sur la boite B = (X0, X1, Y0, Y1, z) : k = 0 devant, 1 droite (+Y), 2 derriere, 3 gauche (-Y)."""
    X0, X1, Y0, Y1, z = B
    return pose(L, *(((X1, Y0, z), (0, 0, 0)), ((X1, Y1, z), (0, 0, 90)), ((X0, Y1, z), (0, 0, 180)), ((X0, Y0, z), (0, 0, -90)))[k])


def cheminee(o, x, y, z0, z1, wx, wy, seed, pots=1, mat="brique"):
    L = []
    for k in range(4):
        q = []
        w = wy if k % 2 == 0 else wx
        briques(q, w, z1, seed + k, (), None, z0, 26, 12.0, 9, mat, .02)
        L += cote([p for p in q if p], k, (-wx / 2, wx / 2, -wy / 2, wy / 2, 0))
    L.append(place(taille(wx + 14, wy + 14, 10, seed + 5, M["st"], 10, 3, 1.6), (0, 0, z1 - 1)))
    L.append(place(taille(wx + 6, wy + 6, 8, seed + 6, M["st"], 10, 3, 1.2), (0, 0, z1 - 26)))
    for i in range(pots):
        yy = (i - (pots - 1) / 2) * wy / max(1, pots) * 1.0
        L.append(place(lathe([(13, 0), (14.5, 3), (11.5, 8), (11, 27), (14, 31), (14, 35), (10.5, 35), (10, 12), (.01, 10)], 14, M["cuivre"]), (0, yy, z1 + 8)))
        L.append(place(lathe([(.01, 0), (10, 0), (.01, .5)], 12, M["void"]), (0, yy, z1 + 34)))
    o += pose(L, (x, y, 0))


def lucarne(o, x, y, z, w, h, d, genre, seed):
    """Lucarne : facade en x, profondeur d vers l'interieur du toit."""
    f = []
    f.append(place(block(d, w, h, seed, M["crepi"], 6, .3), (-d / 2, 0, 0)))
    e = []
    fenetre(e, 0, 12, w * .50, h * .62, seed + 1, False, "poutre", False)
    f += pose(e, (11, 0, 0))
    for s in (-1, 1):
        f.append(madrier((0, s * (w / 2 - 3), 0), (0, s * (w / 2 - 3), h), 10, 10, seed + 3 + s, "poutre"))
    t = comble(w, d + 6, w * .46, genre, seed + 9, 10, 8, faite=None)
    f += pose(t, (-d / 2 + 2, 0, h), (0, 0, 90))
    f += pose(pignon(w, w * .46, "crepi", seed + 17), (0, -w / 2, h))
    o += pose(f, (x, y, z))


def enseigne(o, x0, y, z, motif, seed, bras=56.0):
    """Enseigne pendue a une potence de fer, perpendiculaire a la facade."""
    L = [tube(echine([(0, 0, 0), (bras * .6, 0, 3), (bras, 0, 0)], 14), [2.6] * 14, 8, M["fer"]), tube(echine([(0, 0, -32), (bras * .30, 0, -24), (bras * .62, 0, 0)], 14), [2.1] * 14, 8, M["fer"])]
    t = np.linspace(0, 1.6 * TAU, 30)
    L.append(tube(np.stack([bras + 3 + np.cos(t) * (8 - t * .7), 0 * t, 2 + np.sin(t) * (8 - t * .7)], 1), [1.6] * 30, 6, M["fer"]))
    x = bras * .60
    for s in (-1, 1):
        L += H.chaine((x + s * 14, 0, 0), (x + s * 14, 0, -14), 2.2, "fer")
    c = np.array((x, 0, -38.0))
    L.append(aligne(lathe([(.01, -3), (24, -3), (25, 0), (24, 3), (.01, 3)], 26, M["wood"]), c, c + YY))
    q = np.linspace(0, TAU, 33)
    L.append(latte(np.stack([c[0] + np.cos(q) * 25, 0 * q, c[2] + np.sin(q) * 25], 1), 8, 2.6, seed, "laiton", (0, 1, 0), usure=.3))
    for s in (-1, 1):
        m = []
        if motif == "roue":
            m = engrenage(17, 3.4, 10, seed)
        elif motif == "etoile":
            m = [A_.lame(3, 7, 18 if i % 2 == 0 else 13, 3.4, 0, 3, "laiton", i * 45) for i in range(8)]
        elif motif == "fiole":
            m = [lathe([(.01, -13), (9, -12), (12, -5), (8, 2), (3.4, 7), (3.4, 15), (5, 16), (5, 18), (.01, 18)], 16, M["astre"])]
            for p in m:
                setV(p, getV(p) @ np.array([[1, 0, 0], [0, 0, .28], [0, 1, 0]]))
        else:                                                # marteau
            m = [place(taille(7, 34, 4, seed + 2, M["laiton"], 6, 1.2, 0, 0), (0, -4, -2)), place(taille(26, 11, 5, seed + 3, M["laiton"], 7, 1.8, 0, 0), (0, 10, -2.5))]
        P0 = [getV(p) for p in m]
        for p, V in zip(m, P0):                              # a plat (x, y) vers (x, z), normale vers +-Y
            setV(p, np.stack([c[0] + V[:, 0] * s, s * (3.2 + np.abs(V[:, 2])), c[2] + V[:, 1]], 1))
        L += m
    o += pose(L, (x0, y, z))


# ================================================================== Tour de capture
def tour_couleurs():
    """Apercus de la tour neutre, bleue et rouge, comme le jeu la teinte."""
    for nom, c in (("Neutre", (.80, .60, .20)), ("Bleu", (.05, .30, 1.0)), ("Rouge", (1.0, .10, .05))):
        tour(nom, c)


def tour(couleur="", c=None):
    """Tour de capture : socle rond de 300 et 60 de haut, mecanique de laiton et de pierre, cristal et anneaux a la couleur de l'equipe. 420 de haut."""
    debut()
    if couleur:
        k = np.array(c)
        for nm, e, tt in (("equipe", .50, 0), ("gem", .50, 1.05)):
            U.M[nm] = paint("eq_" + nm + couleur, tuple(k * (.12 if tt else .22) + .01), tuple(k * (.38 if tt else .55) + .02), tuple(np.minimum(k * .85 + .10, .95)), .02, .25, tint=tt, emis=e, edge=1.0, cavity=.3, ao=8, cool=0, genre=None)
        synchro()
    g = rng(100)
    o = [disc(120, 40, M["void"], 40)]
    # Socle : deux marches rondes, canal de lumiere entre les deux
    anneau(o, 100, 50, 62, -40, 16, ("sd", "mid", "sd"), 101, 1.4, 1.0, 9)
    o += [q for q in A_.assise(112, 151, 20, 33, 16, ("st", "mid", "st"), 105, 0, 360, .5, b=4, n=12, eclats=1.2) if q]
    o.append(lathe([(110, 24), (124, 24), (124, 35.4), (110, 35.4)], 96, M["equipe"], cap=False, smooth=False))
    o += gold_ring(148.5, 12, 9, 4, 16, "laiton", 96)
    anneau(o, 66, 45, 26, 28, 12, ("mid", "sd", "mid"), 109, 1.4, .9, 8)
    o += [q for q in A_.assise(58, 113, 50, 61, 12, ("st", "mid", "st"), 113, 0, 360, .5, b=4, n=12, eclats=1.0) if q]
    o += gold_ring(111, 40, 8, 3, 0, "laiton", 96)
    o.append(disc(60, 60, M["mid"], 40))
    for i in range(12):                                      # douze touches d'email sur la marche haute : le cadran de la prise
        a = math.radians(i * 30 + 15)
        c, s = math.cos(a), math.sin(a)
        q = taille(26, 9, 4, 120 + i, M["equipe"], 6, 1.2, 0, 0)
        o.append(place(q, (c * 93, s * 93, 59.4), (0, 0, i * 30 + 15)))
        q = taille(32, 15, 3, 140 + i, M["laiton"], 6, 1.2, 0, 0)
        o.append(place(q, (c * 93, s * 93, 58.8), (0, 0, i * 30 + 15)))
    # Fut central : pierre a pans, colliers de laiton, grande roue dentee
    f = lathe([(.01, 60), (50, 60), (50, 70), (42, 78), (36, 92), (34, 118), (38, 132), (46, 140), (46, 150), (.01, 150)], 8, M["st"], smooth=False)
    o.append(teinte(f, .6))
    o += gold_ring(38, 96, 12, 3, 8, "laiton", 40)
    G = engrenage(78, 13, 24, 160, "laiton", 6, .11, .5, .20)
    o += pose(G, (0, 0, 158))
    o.append(place(lathe([(.01, 0), (40, 0), (44, 5), (40, 10), (28, 15), (22, 24), (26, 32), (33, 36), (33, 40), (26, 40), (.01, 34)], 40, M["laiton"]), (0, 0, 163)))
    o.append(lathe([(.01, 0), (25, 0), (.01, 3)], 26, M["equipe"]))
    place(o[-1], (0, 0, 199))
    # Quatre bras courbes de laiton sur pieds de pierre
    for k in range(4):
        a = math.radians(45 + 90 * k)
        n = np.array((math.cos(a), math.sin(a), 0))
        t = np.array((-n[1], n[0], 0))
        o.append(place(taille(44, 40, 34, 170 + k, M["st"], 12, 5, 1.4), tuple(n * 112 + (0, 0, 32)), (0, 0, 45 + 90 * k)))
        o.append(place(taille(36, 31, 9, 175 + k, M["laiton"], 9, 3, 0, .2), tuple(n * 112 + (0, 0, 65)), (0, 0, 45 + 90 * k)))
        K = [n * 112 + (0, 0, 70), n * 122 + (0, 0, 116), n * 120 + (0, 0, 166), n * 102 + (0, 0, 214), n * 86 + (0, 0, 246), n * 82 + (0, 0, 272)]
        S = echine(K, 40)
        w = np.interp(np.linspace(0, 1, 40), [0, .12, .5, .85, 1], [24, 17, 15, 11, 4])
        P = []
        for sg in (-1, 1):                                   # deux flasques et une ame de pierre
            o.append(latte(S + t * sg * 8.4, 5, 19, 180 + k * 3 + sg, "laiton", tuple(t), usure=.35))
        o.append(latte(S[:36] + n * 0, 13, 12, 190 + k, "sd", tuple(t), usure=.6))
        for i in (3, 14, 26):
            rivets(o, [S[i] + t * sg * 11.4 for sg in (-1, 1)], t, 4.2, "laiton") if False else None
            o.append(aligne(lathe([(.01, -13.4), (4.4, -13.4), (5.4, -12), (5.4, 12), (4.4, 13.4), (.01, 13.4)], 12, M["fer"]), S[i], S[i] + t))
        e = S[-1]                                            # griffe terminee par une pointe d'email
        o += horn([tuple(e - (0, 0, 6)), tuple(e - n * 3 + (0, 0, 14)), tuple(e - n * 12 + (0, 0, 32))], 8, .8, M["laiton"], 16, 0, 9)
        q = engrenage(25, 8, 12, 195 + k, "laiton", 4)       # petite roue qui engrene la grande
        for p in q:
            aligne(p, n * 100 + (0, 0, 158), n * 100 + (0, 0, 159))
        o += q
        o.append(tube([tuple(n * 100 + (0, 0, 60)), tuple(n * 100 + (0, 0, 170))], [4.4, 4.4], 10, M["fer"]))
    # Deux anneaux d'email inclines, cercles de laiton
    for R, w, rx, ry, s in ((104, 23, 24, 8, 1), (85, 18, -36, 22, 2)):
        q = lathe([(R - 4, -w / 2), (R, -w / 2), (R, w / 2), (R - 4, w / 2)], 110, M["equipe"], cap=False, smooth=False)
        P = getV(q)
        V, F = [], []
        L = [q]
        # l'anneau est ferme : quatre faces
        n = 110
        a = np.arange(n) / n * TAU
        pr = [(R - 5, -w / 2 + 1.6), (R + 2.4, -w / 2 + 1.6), (R + 2.4, w / 2 - 1.6), (R - 5, w / 2 - 1.6)]
        V = np.concatenate([np.stack([np.cos(a) * r, np.sin(a) * r, np.full(n, z)], 1) for r, z in pr])
        F = [(i * n + j, i * n + (j + 1) % n, ((i + 1) % 4) * n + (j + 1) % n, ((i + 1) % 4) * n + j) for i in range(4) for j in range(n)]
        bpy.data.objects.remove(q)
        L = [mesh("anneau", V, F, M["equipe"], False)]
        for z in (-1, 1):                                    # joncs de laiton haut et bas
            q = np.linspace(0, TAU, 121)
            L.append(tube(np.stack([np.cos(q) * (R - 1), np.sin(q) * (R - 1), 0 * q + z * w / 2], 1), [2.7] * 121, 8, M["laiton"]))
        for i in range(8):                                   # agrafes
            q = i * TAU / 8 + .2
            L.append(place(taille(12, 12, w + 5, 210 + i + s * 10, M["laiton"], 7, 2, 0, 0), (math.cos(q) * (R - 1), math.sin(q) * (R - 1), -w / 2 - 2.5), (0, 0, math.degrees(q))))
        o += pose(L, (0, 0, 296), (rx, ry, 0))
    # Le cristal : grand fuseau taille, trois eclats en orbite
    c = enveloppe(fuseau(47, 214, 7, 220), "gem")
    o.append(pans_teintes(place(c, (0, 0, 208)), 240))
    for i in range(3):
        a = i * TAU / 3 + .5
        q = enveloppe(fuseau(11, 50, 5, 225 + i), "gem")
        o.append(pans_teintes(place(q, (math.cos(a) * 62, math.sin(a) * 62, 318 + i * 9), (10 * math.sin(a), -12, 0)), 241 + i))
    pe = Peau(o[:30])
    eboulis(o, 6, (118, 146, -60, 60), 230, (6, 14), ("st", "mid"), 0)
    if couleur:                                              # apercu teinte, sans cuisson ni export
        ESSAI[0] = True
    fini(o, "Tour" + couleur, 4096, cible=(0, 0, 176), dist=1330, az=-30, el=30, touche=3.0)


def pans_teintes(o, seed):
    """Chaque facette du cristal recoit sa valeur : la taille reste lisible meme quand il luit."""
    b = bmesh.new()
    b.from_mesh(o.data)
    bmesh.ops.dissolve_limit(b, angle_limit=math.radians(7), verts=b.verts[:], edges=b.edges[:])
    bmesh.ops.split_edges(b, edges=b.edges[:])
    b.to_mesh(o.data)
    b.free()
    g = rng(seed)
    L = np.array((.45, -.50, .74))
    t = np.zeros(len(o.data.vertices), np.float32)
    for f in o.data.polygons:
        t[list(f.vertices)] = np.clip(.46 + .40 * float(np.array(f.normal) @ L) + g.uniform(-.17, .17), .02, .98)
    set_col(o, "tint", t)
    return o


def fuseau(R, h, n, seed, taille_=(.0, .20, .60, .84, 1.0), rayon=(.10, .92, 1.0, .46, .03)):
    """Points d'un cristal en fuseau : pied court, long fut, pointe en biseau."""
    g = rng(seed)
    P = []
    for z, r in zip(taille_, rayon):
        a = np.arange(n) / n * TAU + (.5 * TAU / n if z in (taille_[2],) else 0) + g.normal(0, .05, n)
        q = R * r * g.uniform(.90, 1.05, n)
        P += list(zip(np.cos(a) * q, np.sin(a) * q, np.full(n, z * h) + g.normal(0, .018 * h, n) * (0 < z < 1)))
    return P


# ================================================================== Maisons-ateliers
def maison(v):
    """Ateliers a etage, facade vers +X. 0 : horloger, pans de bois et ardoise. 1 : fonderie de brique, toit de cuivre a croupes. 2 : observatoire a tourelle. 3 : souffleur de cristal, verriere eclairee."""
    debut()
    g = rng(300 + v)
    o = []
    if v == 0:
        B = (-182, 172, -212, 212)
        LY, LX = B[3] - B[2], B[1] - B[0]
        f = mur(LY, 160, 40, 301, [(64, 152, -40, 128), (214, 276, 48, 118), (320, 382, 48, 118)], hc=34, lc=66)
        porte(f, 108, 78, 124, 310)
        fenetre(f, 245, 50, 54, 64, 320, True)
        fenetre(f, 351, 50, 54, 64, 330, True)
        o += cote(f, 0, (*B, 0))
        f = mur(LX, 160, 40, 302, [(140, 200, 48, 118)], hc=36, lc=72)
        fenetre(f, 170, 50, 52, 64, 335)
        o += cote(f, 3, (*B, 0))
        f = mur(LX, 160, 40, 303, [(120, 180, 48, 118)], hc=36, lc=72)
        fenetre(f, 150, 50, 52, 64, 338)
        o += cote(f, 1, (*B, 0)) + cote(mur(LY, 160, 40, 304, (), hc=38, lc=84), 2, (*B, 0))
        B2 = (B[0] - 12, B[1] + 20, B[2] - 14, B[3] + 14, 164)
        L2, D2 = B2[3] - B2[2], B2[1] - B2[0]
        for y in np.arange(B2[2] + 20, B2[3], 46):           # abouts de solives
            o.append(madrier((B2[1] - 34, y, 158), (B2[1] + 6, y, 158), 14, 15, int(y) + 700, "poutre", (0, 1, 0)))
        for k, F in enumerate((((92, 34, 48, 58), (226, 34, 48, 58), (360, 34, 48, 58)), ((120, 34, 46, 56), (270, 34, 46, 56)), ((150, 34, 46, 56), (320, 34, 46, 56)), ((110, 34, 46, 56), (270, 34, 46, 56)))):
            f = []
            colombage(f, L2 if k % 2 == 0 else D2, 116, 340 + k * 100, F)
            o += cote(f, k, B2)
        zt = 164 + 116
        o += pose(comble(D2, L2, 178, "ardoise", 350, 24, 22, trous=()), ((B2[0] + B2[1]) / 2, 0, zt))
        o += cote(pignon(D2, 178, "crepi", 360), 1, (*B2[:4], zt)) + cote(pignon(D2, 178, "crepi", 370), 3, (*B2[:4], zt))
        lucarne(o, 160, -106, zt + 22, 80, 70, 130, "ardoise", 380)
        lucarne(o, 160, 106, zt + 22, 80, 70, 130, "ardoise", 390)
        cheminee(o, -70, -150, 300, 492, 50, 62, 400, 2)
        # Cadran d'horloger au milieu de la facade, entre les lucarnes
        c = np.array((B2[1] + 12, 0, zt + 44))
        L = [lathe([(.01, 0), (40, 0), (43, 3), (43, 9), (38, 11), (36, 8), (.01, 8)], 40, M["laiton"]), place(lathe([(.01, 0), (35, 0), (35, 1.2), (.01, 1.4)], 34, M["lampe"]), (0, 0, 8))]
        L += pose(engrenage(24, 3, 14, 411, "laiton", 4), (0, 0, 12))
        L += [madrier((0, 0, 16), (20, 14, 16), 3.2, 3, 412, "fer", (0, 0, 1), usure=.2), madrier((0, 0, 17), (-10, 28, 17), 2.6, 3, 413, "fer", (0, 0, 1), usure=.2)]
        o += face_x(L, *c)
        o.append(madrier((c[0] - 60, 0, zt + 30), (c[0] + 2, 0, zt + 38), 40, 22, 414, "poutre", (0, 1, 0)))
        enseigne(o, 196, -186, 214, "roue", 420)
    elif v == 1:
        B = (-190, 178, -214, 214)
        LY, LX = B[3] - B[2], B[1] - B[0]
        P = {0: [(150, 278, -40, 150)], 1: [(70, 128, 58, 122), (220, 278, 58, 122)], 2: [], 3: [(80, 138, 58, 122), (236, 294, 58, 122)]}
        E = {0: [(38, 92, 26, 92), (187, 241, 26, 92), (336, 390, 26, 92)], 1: [(90, 144, 26, 92), (224, 278, 26, 92)], 2: [], 3: [(90, 144, 26, 92), (224, 278, 26, 92)]}
        for k in range(4):
            L = LY if k % 2 == 0 else LX
            f = mur(L, 30, 44, 430 + k, [(t[0], t[1], -40, 200) for t in P[k] if t[2] < 0], z0=-40, hc=36, lc=70)
            briques(f, L, 164, 440 + k * 10, P[k], None, 30)
            e = []
            briques(e, L, 122, 445 + k * 10, E[k])
            for t in E[k]:
                fenetre(e, (t[0] + t[1]) / 2, t[2] + 2, t[1] - t[0] - 6, t[3] - t[2] - 4, 450 + int(t[0]) + k)
            for t in P[k]:
                if t[2] > 0:
                    fenetre(f, (t[0] + t[1]) / 2, t[2] + 2, t[1] - t[0] - 6, t[3] - t[2] - 4, 470 + int(t[0]) + k)
            f = [q for q in f if q]
            for y in (0, L):                                 # chaines d'angle en pierre
                for i in range(9):
                    w = 40 if i % 2 == 0 else 26
                    f.append(place(taille(16, w, 27, 480 + i + k * 20 + int(y > 0) * 10, M[("st", "mid")[i % 2]], 7, 3, .8), (-4, (w / 2 - 3) if y == 0 else (L - w / 2 + 3), 30 + i * 28.6)))
            o += cote(f, k, (*B, 0)) + cote([q for q in e if q], k, (*B, 176))
            o += cote([place(taille(22, L + 14, 13, 500 + k, M["st"], 18, 4, 1.2), (0, L / 2, 163)), place(taille(26, L + 20, 12, 505 + k, M["st"], 18, 4, 1.2), (0, L / 2, 296))], k, (*B, 0))
        # Grand porche de la fonderie : arc de claveaux, lueur du four au fond
        f = []
        for i in range(9):
            a0, a1 = math.pi * i / 9, math.pi * (i + 1) / 9
            q = taille(30, 24, 24, 510 + i, M[("st", "mid")[i % 2]], 8, 3.6, .8)
            Pp = getV(q)
            t = (a0 + a1) / 2 + Pp[:, 1] / 24 * (a1 - a0) * .98
            r = 64 + Pp[:, 2]
            setV(q, np.stack([Pp[:, 0] + 2, 214 - np.cos(t) * r, 88 + np.sin(t) * r], 1))
            f.append(q)
        for s in (-1, 1):
            for i in range(3):
                f.append(place(taille(30, 24, 30, 520 + i + 3 * (s > 0), M[("mid", "st")[i % 2]], 8, 3.6, .8), (2, 214 + s * 76, -2 + i * 30)))
        f.append(place(block(8, 150, 170, 530, M["void"], 4, .2), (-76, 214, -10)))
        for s in (-1, 1):                                    # joues et voute du four
            f.append(place(block(72, 10, 170, 534 + s, M["sd"], 5, .6), (-42, 214 + s * 70, -10)))
        f.append(place(block(72, 150, 10, 536, M["sd"], 5, .6), (-42, 214, 152)))
        f.append(place(block(88, 128, 8, 531, M["mid"], 6, .6), (-38, 214, -6)))
        f.append(place(block(30, 84, 62, 532, M["sd"], 8, 1), (-58, 214, 0)))
        f.append(place(block(16, 52, 84, 537, M["mid"], 6, 1), (-62, 214, 60)))
        f.append(ecailles([(-41.5, 214, 30)], YY, ZZ, 52, 30, 3, 533, "lampe", jeu=0, dev=0))
        o += cote(f, 0, (*B, 0))
        o += pose(comble(LX + 8, LY + 8, 104, "cuivre", 540, 26, 26, 150), (-6, 0, 308))
        cheminee(o, -86, 120, 330, 474, 74, 74, 560, 1)
        cheminee(o, -40, -120, 330, 440, 46, 46, 570, 1)
        # Lanterneau de cuivre sur le faite
        L = [place(block(58, 90, 34, 580, M["lampe"], 4, .1), (0, 0, 0))]
        for s in (-1, 1):
            for y in (-44, -15, 15, 44):
                L.append(madrier((s * 29, y, 0), (s * 29, y, 36), 6, 6, 581, "vert", usure=.3))
        L += pose(comble(62, 96, 24, "cuivre", 585, 9, 9, 24, faite=None), (0, 0, 35))
        o += pose(L, (-6, -8, 398))
        # Tuyaux qui grimpent en facade
        x = B[1]
        conduit(o, [(x + 14, -186, -20), (x + 14, -186, 120), (x + 14, -186, 262), (x + 16, -168, 288), (x + 18, -120, 290)], 10, 590, "cuivre", (.10, .42, .66), 60)
        conduit(o, [(x + 12, -160, -20), (x + 12, -160, 90), (x + 13, -146, 146), (x + 12, -120, 152)], 6.5, 591, "cuivre", (.2, .7), 40)
        o += pose([place(q, (0, 0, 0)) for q in engrenage(17, 5, 9, 592, "laiton", 4)], (x + 26, -186, 96), (0, 90, 0))
        enseigne(o, 180, 150, 240, "marteau", 595)
    elif v == 2:
        B = (-196, 160, -206, 74)
        LY, LX = B[3] - B[2], B[1] - B[0]
        f = mur(LY, 158, 40, 601, [(40, 118, -40, 126), (168, 230, 48, 118)], hc=34, lc=64)
        porte(f, 79, 68, 122, 610)
        fenetre(f, 199, 50, 54, 64, 620, True)
        o += cote(f, 0, (*B, 0))
        for k, s in ((1, 602), (2, 603), (3, 604)):
            T = [(150, 210, 48, 118)] if k == 3 else []
            f = mur(LY if k == 2 else LX, 158, 40, s, T, hc=36, lc=74)
            if T:
                fenetre(f, 180, 50, 52, 64, s + 40)
            o += cote(f, k, (*B, 0))
        z = 158
        for k in range(4):
            L = LY if k % 2 == 0 else LX
            E = {0: [(60, 114, 30, 96), (166, 220, 30, 96)], 3: [(96, 150, 30, 96), (216, 270, 30, 96)]}.get(k, [])
            f = []
            briques(f, L, 112, 630 + k * 10, E)
            for t in E:
                fenetre(f, (t[0] + t[1]) / 2, t[2] + 2, 48, 60, 640 + int(t[0]) + k)
            f.append(place(taille(20, L + 12, 11, 650 + k, M["st"], 16, 4, 1), (0, L / 2, -5)))
            o += cote([q for q in f if q], k, (*B, z))
        zt = z + 112
        t = comble(LY, LX, 158, "ardoise", 660, 20, 18)      # pignon face au joueur
        o += pose(t, ((B[0] + B[1]) / 2, (B[2] + B[3]) / 2, zt), (0, 0, -90))
        f = pignon(LY, 158, "brique", 670)
        fenetre(f, LY / 2, 34, 40, 50, 675)
        o += cote([q for q in f if q], 0, (*B, zt))
        o += cote([q for q in pignon(LY, 158, "brique", 672) if q], 2, (*B, zt))
        cheminee(o, -90, -140, 270, 452, 46, 56, 680, 2)
        # Tourelle d'observation
        T = []
        for k, zz in enumerate(np.arange(-40, 300, 34)):
            anneau(T, 62, 28, 34, zz, 12, ("mid", "sd", "st"), 690 + k, 1.4, 1.0, 5, k * .26)
        T.append(lathe([(66, -40), (66, 300)], 30, M["mortier"], cap=False))
        T += [q for q in A_.assise(56, 98, 298, 312, 12, ("st", "mid"), 700, 0, 360, .3, b=4, n=8, eclats=.8) if q]
        T += gold_ring(92, 286, 10, 4, 12, "laiton", 60)
        for i, (a, zz) in enumerate(((0, 60), (-52, 150), (8, 212))):
            f = []
            fenetre(f, 0, 0, 34, 54, 710 + i * 9)
            T += pose(f, (91 * math.cos(math.radians(a)), 91 * math.sin(math.radians(a)), zz), (0, 0, a))
        n = 26                                               # coupole de cuivre a cotes, fendue pour la lunette
        prf = [(94 * math.cos(q), 312 + 104 * math.sin(q)) for q in np.linspace(0, 1.50, 14)]
        d = lathe([(97, 306)] + prf + [(.01, 417)], 72, M["vert"])
        P = getV(d)
        a = np.arctan2(P[:, 1], P[:, 0])
        s = np.abs(np.mod(a * 12 / TAU + .5, 1) - .5)
        P[:, :2] *= (1 + .030 * np.clip(1 - s / .10, 0, 1))[:, None]
        setV(d, P)
        T.append(teinte(net(d, 40), .5))
        q = np.linspace(.12, 1.30, 16)
        for sg in (-1, 1):
            T.append(latte(np.stack([np.cos(q) * 97, 0 * q + sg * 17, 312 + np.sin(q) * 107], 1), 9, 9, 730 + sg, "laiton", (0, 1, 0), usure=.3))
        T.append(latte(np.stack([np.cos(q) * 95.5, 0 * q, 312 + np.sin(q) * 105.5], 1), 27, 3, 733, "lampe", (0, 1, 0), usure=0))
        L = [lathe([(.01, -30), (12, -30), (12, 34), (14, 36), (14, 44), (17, 46), (17, 88), (20, 91), (20, 98), (15, 98), (15, 92), (.01, 90)], 22, M["laiton"]), place(lathe([(.01, 0), (15, 0), (.01, 3)], 20, M["astre"]), (0, 0, 92))]
        T += pose(L, (34, 0, 372), (0, 48, 0))
        T.append(place(lathe([(.01, 0), (9, 0), (6, 9), (11, 18), (4, 27), (2, 44), (.2, 66)], 10, M["laiton"], smooth=False), (0, 0, 414)))
        o += pose([q for q in T if q], (92, 118, 0))
        enseigne(o, 166, -190, 214, "etoile", 740)
    else:
        B = (-196, 44, -214, 214)
        LY, LX = B[3] - B[2], B[1] - B[0]
        f = mur(LY, 150, 40, 801, [(282, 356, -40, 122)], hc=34, lc=68)
        porte(f, 319, 64, 118, 810)
        o += cote(f, 0, (*B, 0))
        for k, s in ((1, 802), (2, 803), (3, 804)):
            T = [(90, 150, 46, 114)] if k != 2 else []
            f = mur(LY if k == 2 else LX, 150, 40, s, T, hc=36, lc=74)
            if T:
                fenetre(f, 120, 48, 52, 62, s + 40)
            o += cote(f, k, (*B, 0))
        B2 = (B[0] - 10, B[1] + 16, B[2] - 10, B[3] + 10, 154)
        L2, D2 = B2[3] - B2[2], B2[1] - B2[0]
        for k, F in enumerate((((72, 32, 46, 54), (224, 32, 46, 54), (370, 32, 46, 54)), ((130, 32, 46, 54),), (), ((130, 32, 46, 54),))):
            f = []
            colombage(f, L2 if k % 2 == 0 else D2, 108, 820 + k * 100, F)
            o += cote(f, k, B2)
        zt = 154 + 108
        o += pose(comble(D2, L2, 150, "ardoise", 850, 22, 20, 74), ((B2[0] + B2[1]) / 2, 0, zt))
        lucarne(o, 42, 0, zt + 20, 84, 68, 110, "cuivre", 860)
        cheminee(o, -120, -120, 290, 470, 58, 58, 870, 1)
        cheminee(o, -110, 128, 290, 430, 44, 58, 880, 2)
        # Aile basse vitree : muret de brique, chassis de cuivre, lumiere du four a cristal
        C = (44, 192, -206, 40)
        W, Dp = C[3] - C[2], C[1] - C[0]
        for k, L in ((0, W), (1, Dp), (3, Dp)):
            f = mur(L, 8, 40, 890 + k, (), z0=-40, hc=48, lc=70)
            briques(f, L, 62, 900 + k * 10, (), None, 6)
            f.append(place(taille(20, L + 6, 8, 905 + k, M["st"], 14, 3, 1), (-3, L / 2, 60)))
            n = max(2, int(round(L / 41)))
            for i in range(n):
                f.append(ecailles([(-9, (i + .5) * L / n, 103)], YY, ZZ, L / n - 3, 72, 2.4, 910 + i, "vitre", jeu=0, ch=.1, dev=0))
            for i in range(n + 1):
                f.append(madrier((-7, np.clip(i * L / n, 4, L - 4), 66), (-7, np.clip(i * L / n, 4, L - 4), 142), 8, 7, 920 + i, "vert", usure=.3))
            f += [madrier((-7, 0, zz), (-7, L, zz), 8, 6, 930, "vert", usure=.3) for zz in (104, 142)]
            o += cote([q for q in f if q], k, (*C, 0))
        a, b = np.array((C[1] + 8, 0, 140.0)), np.array((C[0], 0, 206.0))
        up = (b - a) / np.linalg.norm(b - a)
        Hv = np.linalg.norm(b - a)
        n = 6
        Pn = [(C[2] + (i + .5) * W / n, (j + .5) * Hv / 3) for i in range(n) for j in range(3)]
        cs = [a + up * t + YY * y for y, t in Pn]
        sel = [i for i in range(len(cs)) if i % 7 not in (3,)]
        o.append(ecailles([cs[i] for i in sel], YY, up, W / n - 4, Hv / 3 - 4, 2.6, 940, "vitre", jeu=0, ch=.1, dev=.004))
        o.append(ecailles([cs[i] for i in range(len(cs)) if i not in sel], YY, up, W / n - 4, Hv / 3 - 4, 2.6, 941, "vert", jeu=0, ch=.1, dev=.004))
        nn = np.cross(YY, up)
        for i in range(n + 1):
            p = a + YY * (C[2] + i * W / n) + nn * 2
            o.append(madrier(p, p + up * Hv, 7, 9, 945 + i, "vert", (0, 1, 0), usure=.3))
        for j in range(4):
            p = a + up * (j * Hv / 3) + nn * 1.5
            o.append(madrier(p + YY * (C[2] - 4), p + YY * (C[3] + 4), 8, 7, 955 + j, "vert", tuple(nn), usure=.3))
        for s, y in ((-1, C[2]), (1, C[3])):                 # joues triangulaires
            q = mesh("joue", [(C[1], y, 140), (C[0], y, 140), (C[0], y, 204)], [(0, 1, 2), (2, 1, 0)], M["vert"], False)
            apply_mod(q, "SOLIDIFY", thickness=4, offset=0)
            o.append(teinte(q, .4))
        # Cristaux bruts et caisses devant la porte
        bouquet(o, (150, 92, 2), 6, 13, 62, 960, .7, "nuit", 2)
        o += caisse_(52, 961, (86, 176, 0), 12) + caisse_(38, 962, (132, 160, 0), -20)
        enseigne(o, 62, 190, 226, "fiole", 970)
    fini(o, "Maison%d" % v, 4096, cible=(0, 0, 200), dist=1640, az=-32, el=32, touche=3.2)


def caisse_(s, seed, loc=(0, 0, 0), a=0.0, ouverte=False, h=None):
    """Caisse de bois cerclee de fer."""
    g = rng(seed)
    h = h or s * .9
    o = [place(block(s - 6, s - 6, h - 6, seed, M["void"], 4, .1), (0, 0, 2))]
    n = 4
    for k in range(4):
        L = []
        for i in range(n):
            z = (i + .5) * h / n
            L.append(madrier((0, -s / 2 + 1, z), (0, s / 2 - 1, z), 4.4, h / n - 1, seed + k * 10 + i, "wood", usure=1.2))
        for y in (-s / 2 + 5, s / 2 - 5):
            L.append(madrier((3, y, 0), (3, y, h), 4, 10, seed + k * 10 + 6 + int(y > 0), "wood", usure=.9))
        L.append(madrier((3, -s / 2 + 10, h * .12), (3, s / 2 - 10, h * .88), 3.4, 9, seed + k * 10 + 8, "wood", usure=.9))
        rivets(L, [(5.4, y, z) for y in (-s / 2 + 5, s / 2 - 5) for z in (6, h / 2, h - 6)], (1, 0, 0), 1.5, "fer")
        o += pose(pose(L, (s / 2 - 2, 0, 0)), (0, 0, 0), (0, 0, 90 * k))
    if not ouverte:
        for i in range(5):
            y = -s / 2 + (i + .5) * s / 5
            o.append(madrier((-s / 2, y, h), (s / 2, y, h), 4, s / 5 - .8, seed + 60 + i, "wood", (0, 0, 1), usure=1.2))
        for x in (-s * .32, s * .32):
            o.append(madrier((x, -s / 2, h + 3.4), (x, s / 2, h + 3.4), 9, 4, seed + 70, "wood", usure=.9))
    return pose(o, loc, (0, 0, a))


# ================================================================== Marche, murets
def tente(v):
    """Etals de marche ouverts vers +X. 0 : auvent tendu de toile violette, comptoir de cristaux. 1 : parasol pointu ocre, etal rond de mecaniques."""
    debut()
    g = rng(1000 + v)
    o = []
    if v == 0:                                               # 300 (Y) x 220 (X) x 250
        for x, h in ((84, 226), (-92, 178)):
            for y in (-138, 138):
                o.append(madrier((x, y, -30), (x + g.normal() * 3, y + g.normal() * 3, h), 13, 13, 1001 + x + y, "poutre"))
                o.append(place(taille(30, 30, 14, 1005 + x + y, M["mid"], 8, 4, 1.4), (x, y, -4)))
            o.append(madrier((x, -146, h - 4), (x, 146, h - 4), 11, 12, 1010 + x, "poutre"))
        nu, nv = 60, 64
        u, w = np.meshgrid(np.linspace(0, 1, nu), np.linspace(-1, 1, nv), indexing="ij")
        x = 122 - 236 * u
        z = 236 - 66 * u - 16 * np.sin(math.pi * np.clip((u - .15) / .75, 0, 1)) * (1 - w ** 2 * .7) - 7 * np.abs(np.sin(w * math.pi * 1.5)) * np.sin(math.pi * u) + 1.6 * np.sin(w * 22 + u * 5)
        y = w * 158
        q = mesh("bache", np.stack([x, y, z], -1).reshape(-1, 3), [(i * nv + j, i * nv + j + 1, (i + 1) * nv + j + 1, (i + 1) * nv + j) for i in range(nu - 1) for j in range(nv - 1) if (j // 7) % 2 == 0], M["bache"])
        r = mesh("bache", np.stack([x, y, z], -1).reshape(-1, 3), [(i * nv + j, i * nv + j + 1, (i + 1) * nv + j + 1, (i + 1) * nv + j) for i in range(nu - 1) for j in range(nv - 1) if (j // 7) % 2 == 1], M["ocre"])
        for m in (q, r):
            if getN(m)[:, 2].mean() < 0:
                m.data.flip_normals()
            apply_mod(m, "SOLIDIFY", thickness=1.6, offset=-1)
            set_col(m, "tint", np.clip(.5 + .5 * fbm(getV(m) / 40, 3, 3), 0, 1).astype(np.float32))
            o.append(m)
        for i in range(9):                                   # lambrequin decoupe
            a, b = -158 + i * 35.1, -158 + (i + 1) * 35.1
            t = np.linspace(0, 1, 9)
            L = 26 * np.sin(np.pi * t) ** .5 + 6
            P = np.concatenate([np.stack([122 + 0 * t + 1.5 * np.sin(t * 6), a + (b - a) * t, 236 - 7 * np.abs(np.sin((a + (b - a) * t) / 158 * math.pi * 1.5)) * 0 + 1], 1), np.stack([124 + 3 * np.sin(t * 6 + i), a + (b - a) * t, 235 - L], 1)])
            m = mesh("lambrequin", P, [(k, 9 + k, 10 + k, k + 1) for k in range(8)], M["ocre" if i % 2 else "bache"], False)
            apply_mod(m, "SOLIDIFY", thickness=1.4, offset=0)
            o.append(teinte(m, g.uniform(.2, .8)))
        for s in (-1, 1):
            corde(o, [(122, s * 158, 236), (150, s * 176, 120), (164, s * 186, 0)], 1.7, 3)
            o.append(madrier((164, s * 186, -14), (158, s * 184, 16), 6, 6, 1020 + s, "wood"))
        # Comptoir
        for i in range(4):
            o.append(madrier((44 + i * 15, -126, 78), (44 + i * 15, 126, 78), 14.2, 5.4, 1025 + i, "wood"))
        for y in (-116, 0, 116):
            for xx in (48, 86):
                o.append(madrier((xx, y, -20), (xx, y, 76), 10, 10, 1030 + y + xx, "poutre"))
        for i in range(7):
            o.append(madrier((95, -112 + i * 37.3, 8), (95, -112 + i * 37.3, 74), 4, 35, 1040 + i, "wood", (1, 0, 0)))
        for i, (yy, k) in enumerate(((-96, 0), (-46, 1), (2, 2), (52, 0), (98, 1))):      # bacs garnis
            o += pose(plateau(40, 40, 11, 1050 + i, k), (68, yy, 81), (0, 0, g.normal() * 5))
        o += caisse_(48, 1070, (-50, -96, 0), 8) + caisse_(42, 1071, (-52, -96, 44), 24) + caisse_(54, 1072, (-52, 92, 0), -10)
        o += sac((-30, 20, 24), 1.1, 1073) + sac((-52, -20, 23), 1.0, 1074)
        o.append(tube([(60, 60, 222), (60, 60, 196)], [1.4, 1.4], 6, M["fer"]))
        o += lanterne((60, 60, 192), 1075)
        fini(o, "Tente0", 2048, cible=(10, 0, 108), dist=1080, az=-30, el=30)
    else:                                                    # rond, diametre 280, haut 300
        o.append(madrier((0, 0, -30), (0, 0, 296), 12, 12, 1101, "poutre"))
        n, m = 96, 26
        a, r = np.meshgrid(np.arange(n) / n * TAU, np.linspace(0, 1, m), indexing="ij")
        ondes = np.cos(a * 8)
        R = 6 + 136 * r * (1 + .035 * ondes * r)
        z = 286 - 108 * r ** .72 - 7 * (1 - ondes) * r ** 2 + 5 * r ** 8 * ondes
        V = np.stack([np.cos(a) * R, np.sin(a) * R, z], -1).reshape(-1, 3)
        for k, mt in ((0, "ocre"), (1, "bache")):
            F = [(i * m + j, i * m + j + 1, ((i + 1) % n) * m + j + 1, ((i + 1) % n) * m + j) for i in range(n) for j in range(m - 1) if (i // 12) % 2 == k]
            q = mesh("parasol", V, F, M[mt])
            if getN(q)[:, 2].mean() < 0:
                q.data.flip_normals()
            apply_mod(q, "SOLIDIFY", thickness=1.6, offset=-1)
            o.append(teinte(q, .4 + .2 * k))
        for i in range(8):
            q0 = i * TAU / 8
            c, s = math.cos(q0), math.sin(q0)
            o.append(tube(echine([(c * 6, s * 6, 278), (c * 60, s * 60, 224), (c * 140, s * 140, 176)], 16), [2.6] * 16, 7, M["poutre"]))
            o.append(tube([(c * 6, s * 6, 196), (c * 78, s * 78, 206)], [2.2, 2.2], 6, M["poutre"]))
            o.append(place(lathe([(.01, 0), (3.4, -2), (4.4, -7), (.01, -16)], 9, M["laiton"]), (c * 142, s * 142, 176)))
            t = np.linspace(0, 1, 9)                         # festons
            q1 = q0 + t * TAU / 8
            Rf = 142 * (1 + .035 * np.cos(q1 * 8))
            zt = 286 - 108 - 7 * (1 - np.cos(q1 * 8)) + 5 * np.cos(q1 * 8)
            P = np.concatenate([np.stack([np.cos(q1) * Rf, np.sin(q1) * Rf, zt], 1), np.stack([np.cos(q1) * (Rf + 2), np.sin(q1) * (Rf + 2), zt - 7 - 15 * np.sin(np.pi * t) ** .6], 1)])
            q = mesh("feston", P, [(k, 9 + k, 10 + k, k + 1) for k in range(8)], M["bache" if i % 2 == 0 else "ocre"], False)
            apply_mod(q, "SOLIDIFY", thickness=1.4, offset=0)
            o.append(teinte(q, .5))
        o.append(place(lathe([(.01, 0), (13, 0), (9, 8), (12, 16), (4, 24), (.2, 44)], 10, M["laiton"], smooth=False), (0, 0, 284)))
        for i in range(10):                                  # etal en anneau, ouvert derriere
            a0 = -135 + i * 27
            o.append(courbe(58, 104, a0 + .6, a0 + 26.4, 70, 77, "wood", 1110 + i, 9, 2, .3, .6))
            q0 = math.radians(a0 + 13.5)
            for rr in (64, 98):
                o.append(madrier((math.cos(q0) * rr, math.sin(q0) * rr, -10), (math.cos(q0) * rr, math.sin(q0) * rr, 70), 8, 8, 1125 + i, "poutre"))
            if i % 2 == 0:
                o += pose(plateau(34, 36, 10, 1140 + i, (2, 0, 1)[i // 2 % 3]), (math.cos(q0) * 82, math.sin(q0) * 82, 77), (0, 0, a0 + 13.5))
            else:
                L = engrenage(g.uniform(12, 17), 4, 10, 1150 + i, ("laiton", "cuivre")[i // 2 % 2], 4)
                o += pose(L, (math.cos(q0) * 84, math.sin(q0) * 84, 80), (g.uniform(0, 14), 0, 0))
                L = engrenage(g.uniform(8, 11), 3.4, 8, 1160 + i, "laiton", 4)
                o += pose(L, (math.cos(q0 + .12) * 70, math.sin(q0 + .12) * 70, 85), (g.uniform(10, 30), 0, 0))
        o += caisse_(44, 1170, (-86, 96, 0), 30) + caisse_(40, 1171, (-104, -70, 0), 12)
        o.append(tube([(60, -20, 214), (60, -20, 190)], [1.4, 1.4], 6, M["fer"]))
        o += lanterne((60, -20, 186), 1172)
        fini(o, "Tente1", 2048, cible=(0, 0, 130), dist=1080, az=-30, el=26)


def lanterne(p, seed, s=1.0, mat="lampe"):
    """Petite lanterne de cuivre pendue en p."""
    L = [lathe([(.01, 0), (3, 0), (4, -4), (13, -9), (14, -12), (.01, -12)], 6, M["cuivre"], smooth=False), lathe([(.01, -38), (12, -38), (13, -35), (12, -33), (.01, -33)], 6, M["cuivre"], smooth=False), lathe([(.01, -33), (9.4, -32), (9.4, -13), (.01, -12)], 6, M[mat], smooth=False)]
    L += [tube([(math.cos(a) * 11.4, math.sin(a) * 11.4, -36), (math.cos(a) * 11.4, math.sin(a) * 11.4, -10)], [1.3, 1.3], 5, M["cuivre"]) for a in np.arange(6) * TAU / 6]
    return pose(L, p, s=s)


def plateau(w, d, h, seed, genre):
    """Bac de marchand : 0 cristaux, 1 rouages, 2 fioles et pots."""
    g = rng(seed)
    o = [place(block(w - 2, d - 2, 3, seed, M["wood"], 4, .4), (0, 0, 0))]
    for s in (-1, 1):
        o += [madrier((s * w / 2, -d / 2, h / 2), (s * w / 2, d / 2, h / 2), 2.6, h, seed + 1, "wood"), madrier((-w / 2, s * d / 2, h / 2), (w / 2, s * d / 2, h / 2), 2.6, h, seed + 2, "wood", (0, 1, 0))]
    if genre == 0:
        for i in range(12):
            a = g.uniform(0, TAU)
            o.append(aiguille((g.uniform(-w * .34, w * .34), g.uniform(-d * .34, d * .34), 2), g.uniform(3, 5.4), g.uniform(12, 24), seed * 5 + i, (math.cos(a) * .7, math.sin(a) * .7, 1), "astre" if i % 3 else "nuit", 5))
    elif genre == 1:
        for i in range(6):
            o += pose(engrenage(g.uniform(6, 11), 3, 8, seed * 5 + i, ("laiton", "cuivre", "fer")[i % 3], 3), (g.uniform(-w * .28, w * .28), g.uniform(-d * .28, d * .28), 5 + i * 1.6), (g.normal() * 22, g.normal() * 22, 0))
    else:
        for i in range(7):
            x, y = (-.28 + .28 * (i % 3)) * w, (-.28 + .28 * (i // 3)) * d
            k = g.uniform(.8, 1.2)
            q = lathe([(.01, 0), (4.6, 0), (6, 4), (5.6, 10), (2.4, 14), (2.4, 19), (3.4, 20), (.01, 21)] if i % 2 else [(.01, 0), (5, 0), (6.6, 6), (5.4, 13), (6, 15), (.01, 15.5)], 12, M[("astre", "cuivre", "lampe", "vert")[i % 4]])
            o.append(place(q, (x, y, 3), s=k))
    return o


def muret(v):
    """Muret de brique 300 (Y) x 46 (X) x 92 : socle de pierre, chaperon ; 1 : breche rapiecee de cuivre."""
    debut()
    g = rng(1200 + v)
    o = []
    rangee(o, 25, -150, 150, -40, 62, 50, 75, 1201 + v, ("mid", "sd", "mid"), .9, 9, .6)
    cr = None if v == 0 else (lambda y: 78 if abs(y - 160) > 46 else 40 + abs(y - 160) * .5 + 5 * math.sin(y))
    for s in (0, 1):
        f = []
        briques(f, 300, 78, 1210 + v * 7 + s, (), cr if s == 0 else (lambda y: cr(300 - y)) if cr else None, 21, 33, 11.4, 16)
        o += pose([q for q in f if q], ((18, -150, 0), (-18, 150, 0))[s], (0, 0, 180 * s))
    o.append(place(block(8, 299, 50, 1220, M["mortier"], 8, .2), (0, 0, 20)) if v == 0 else place(block(8, 299, 22, 1220, M["mortier"], 8, .2), (0, 0, 20)))
    J = ([-150, -76, 4, 72, 150], [-150, -92, -34, 52, 104, 150])[v]
    for i, (a, b) in enumerate(zip(J, J[1:])):
        if v and i == 2:
            continue
        q = taille(54, b - a + .3, 15, 1225 + i + v * 9, M[("st", "mid", "st", "st", "mid")[i]], 13, 5, 1.6)
        P = getV(q)
        P[:, 2] += (P[:, 2] > 8) * 4 * (1 - (P[:, 0] / 27) ** 2)
        setV(q, P)
        o.append(vecu(place(q, (0, (a + b) / 2, 77)), 1230 + i, .8, .006, 0, 1.4, (8, 16)))
    if v == 0:
        for y in (-75, 75):                                  # lampes scellees
            o.append(place(taille(8, 26, 34, 1240, M["laiton"], 7, 2.4, 0, 0), (24, y, 34)))
            o.append(place(taille(7, 15, 22, 1241, M["lampe"], 5, 1.5, 0, 0), (27, y, 40)))
        conduit(o, [(33, -150, 14), (33, 0, 14), (33, 150, 14)], 6, 1245, "cuivre", (.17, .5, .83), 40)
    else:
        for s in (0, 1):                                     # tole rivee sur la breche
            L = []
            for k, (y, z, w, h, a) in enumerate(((6, 50, 74, 44, 3), (34, 58, 40, 36, -5))):
                c = np.array((20.6 + k * 1.8, y, z))
                q = [ecailles([(0, 0, 0)], YY, ZZ, w, h, 2.6, 1250 + k, ("cuivre", "vert")[k], jeu=.01, dev=0)]
                rivets(q, [(1.4, yy, zz) for yy in np.linspace(-w / 2 + 4, w / 2 - 4, 6) for zz in (-h / 2 + 4, h / 2 - 4)], (1, 0, 0), 1.7, "laiton")
                L += pose(q, tuple(c), (a, 0, 0))
            o += pose(L, (0, 0, 0), (0, 0, 180 * s))
        for i in range(9):
            q = ecailles([(0, 0, 5)], (1, 0, 0), YY, 32, 15, 11, 1260 + i, "brique", jeu=.05)
            o.append(place(q, (g.uniform(30, 58), g.uniform(-50, 70), 0), (g.normal() * 12, g.normal() * 12, g.uniform(0, 360))))
        bouquet(o, (36, -72, -2), 6, 8, 46, 1270, .6, "nuit", 2)
        bouquet(o, (0, 24, 62), 5, 6, 34, 1271, .7, "nuit", 2)
    eboulis(o, 5, (28, 40, -140, 140), 1280 + v, (6, 16), ("mid", "sd"))
    fini(o, "Muret%d" % v, 1024, cible=(0, 0, 36), dist=640, el=34)


# ================================================================== Etoile et cristaux
def cristal(v):
    """Grappes de cristal d'etoile : 80, 150 et 260 de haut."""
    debut()
    g = rng(1300 + v)
    o = []
    if v == 0:
        L = [(0, 0, 14, 80, .10), (17, 12, 10, 56, .45), (-18, 8, 11, 62, .40), (6, -20, 9, 46, .55), (-10, -18, 7, 34, .7), (28, -8, 7, 30, .8), (-6, 26, 7, 32, .8)]
    elif v == 1:
        L = [(0, 0, 23, 150, -.08), (28, 18, 17, 104, .34), (-30, 12, 19, 122, .30), (10, -34, 15, 84, .42), (46, -14, 11, 56, .6), (-46, -20, 12, 64, .55), (-14, 44, 12, 58, .6), (32, 48, 8, 36, .8), (-34, -46, 9, 40, .7)]
    else:
        L = [(0, 0, 38, 262, .06), (44, 26, 27, 178, .28), (-46, 20, 30, 206, .24), (14, -54, 24, 146, .36), (74, -20, 17, 98, .5), (-74, -30, 19, 112, .46), (-20, 70, 19, 104, .5), (52, 76, 13, 66, .66), (-56, -76, 14, 72, .6), (92, 40, 11, 52, .7), (50, -84, 12, 56, .7)]
    for i, (x, y, r, h, k) in enumerate(L):
        d = np.array((x, y, 0.0)) / (math.hypot(x, y) + 1e-6) * k + g.normal(0, .03, 3)
        d[2] = 1
        ax = d / np.linalg.norm(d)
        o.append(aiguille((x, y, -22), r, h + 22, 1310 + i + v * 20, ax, "astre" if i in (0, 2, 3, 6) else "nuit", 6, .86, .26, g.uniform(.12, .60)))
        if i < 3:                                            # aiguille accolee, plus fine
            o.append(aiguille((x + r * .75, y - r * .62, -20), r * .46, (h + 20) * .66, 1330 + i + v * 20, ax, "nuit" if i != 1 else "astre", 5, .88, .25, g.uniform(.2, .7)))
    R = max(math.hypot(x, y) for x, y, *_ in L)
    for i in range(8 + 4 * v):                               # roche soulevee, metal fondu
        a = i * TAU / (8 + 4 * v) + g.normal() * .15
        s = g.uniform(.24, .46) * R + 5
        q = banc(s * 1.25, s * 1.5, s * 1.0, 1340 + i + v * 20, ("sider", "sd", "mid")[i % 3], (7, 10, 15)[v], (4, 6, 8)[v])
        d = R * g.uniform(.80, 1.04)
        o.append(place(q, (math.cos(a) * d, math.sin(a) * d, -s * .55), (g.normal() * 6, 26 + g.normal() * 6, math.degrees(a))))
    for i in range(10 + 5 * v):
        a, d = g.uniform(0, TAU), R * g.uniform(.7, 1.25)
        o.append(aiguille((math.cos(a) * d, math.sin(a) * d, -4), g.uniform(2, 5) * (1 + .4 * v), g.uniform(9, 22) * (1 + .4 * v), 1360 + i + v * 20, (math.cos(a) * .8, math.sin(a) * .8, 1), "astre" if i % 3 == 0 else "nuit", 5, .8, .3))
    H1 = (80, 150, 262)[v]
    fini(o, "Cristal%d" % v, 1024 if v == 0 else 2048, -24, cible=(0, 0, H1 * .42), dist=(320, 540, 880)[v], el=30)


def etoile():
    """L'etoile tombee, 700 (Y) x 600 (X) x 420 : coque de metal fendue en plaques, coeur de cristal qui creve la surface, dalles soulevees."""
    debut()
    g = rng(1400)
    o = []
    # Coque : cellules sur une boule, ecartees ; dedans, la lumiere
    n, R = 34, 196.0
    k = np.arange(n) + .5
    ph, th = np.arccos(1 - 2 * k / n), math.pi * (1 + 5 ** .5) * k
    S = np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1) + g.normal(0, .07, (n, 3))
    S /= np.linalg.norm(S, axis=1)[:, None]
    m = 9000
    q = np.arange(m) + .5
    ph, th = np.arccos(1 - 2 * q / m), math.pi * (1 + 5 ** .5) * q
    P = np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1)
    i_ = (P @ S.T).argmax(1)
    trou = np.array((.62, -.30, .72))
    trou /= np.linalg.norm(trou)
    ax = np.array((1.0, 1.24, .96))
    L = []
    for i in range(n):
        w = float(S[i] @ trou)
        if w > .74:                                          # la ou l'etoile s'est ouverte
            continue
        c = P[i_ == i]
        c = S[i] + (c - S[i]) * .93
        e = 16 + 40 * max(0, w - .1) ** 1.2 + g.uniform(-4, 9)
        r = R + e
        F1 = np.concatenate([c[::3] * r, c[::3] * (R - 42), (S[i] + (c[::5] - S[i]) * .72) * (r + 9)])
        q = enveloppe(F1 * ax, "sider")
        b = bmesh.new()
        b.from_mesh(q.data)
        bmesh.ops.bevel(b, geom=b.edges[:], offset=2.6, segments=1, affect="EDGES")
        bmesh.ops.triangulate(b, faces=[f for f in b.faces if len(f.verts) > 4])
        bmesh.ops.subdivide_edges(b, edges=[f for f in b.edges if f.calc_length() > 16], cuts=3, use_grid_fill=True)
        b.to_mesh(q.data)
        b.free()
        V = getV(q)
        setV(q, V + getN(q) * (fbm(V / 26 + i, 4, i) * 3.2 - 4 * np.clip(fbm(V / 40 + 7, 3, i + 5, ridged=True) - .6, 0, 1) * 4)[:, None])
        net(q, 26)
        L.append(teinte(q, g.uniform(0, 1)))
    b = ico(4, M["coeur"], "coeur")
    L.append(place(b, s=(R - 30, (R - 30) * 1.24, (R - 30) * .96)))
    # Cristaux qui jaillissent de l'ouverture
    x = np.cross(trou, (0, 0, 1.0))
    x /= np.linalg.norm(x)
    y = np.cross(trou, x)
    for i in range(23):
        a, d = i * 2.4, math.sqrt(i / 23)
        p = trou * 96 + (x * math.cos(a) + y * math.sin(a)) * d * 124
        v = trou + (x * math.cos(a) + y * math.sin(a)) * d * .78 + g.normal(0, .06, 3)
        v /= np.linalg.norm(v)
        L.append(aiguille(p, (42 - 24 * d) * g.uniform(.85, 1.15), (262 - 142 * d) * g.uniform(.82, 1.12), 1420 + i, v, ("astre", "nuit", "astre")[i % 3], 6, .84, .28))
    for i, s in enumerate(S):                                # pointes entre les plaques
        if s[2] > -.2 and s @ trou < .6 and i % 3 == 0:
            j = np.argsort(-(S @ s))[1]
            c = S[i] + S[j]
            c /= np.linalg.norm(c)
            for e in range(3):
                v = c + g.normal(0, .22, 3)
                v /= np.linalg.norm(v)
                L.append(aiguille(c * ax * (R - 24) + g.normal(0, 9, 3), g.uniform(8, 15), g.uniform(70, 124), 1450 + i * 3 + e, v, "astre" if e == 0 else "nuit", 5, .84, .28))
    o += pose(L, (-16, 0, 96), (0, -6, 0))
    # Bourrelet du sol : dalles et rochers rejetes
    for i in range(30):
        a = i * TAU / 30 + g.normal() * .05
        rr = np.array((math.cos(a) * 246, math.sin(a) * 300)) * g.uniform(.93, 1.05)
        s = g.uniform(62, 112)
        q = banc(s, s * 1.2, s * .66, 1500 + i, ("sd", "mid", "sd")[i % 3], 13, 10)
        o.append(place(q, (rr[0] - 6, rr[1], g.uniform(-2, 16)), (g.normal() * 9, -30 + g.normal() * 9, math.degrees(math.atan2(rr[1], rr[0])))))
    for i in range(9):                                       # rubans de metal fondu
        a = i * TAU / 9 + g.normal() * .2
        c, s = math.cos(a), math.sin(a)
        K = [(c * 200, s * 246, 40), (c * 236, s * 290, 40 + g.uniform(0, 22)), (c * 268, s * 322, 18), (c * 290, s * 345, -14)]
        o.append(latte(echine(K, 26), 26 * g.uniform(.6, 1.2), 9, 1540 + i, "sider", (-s, c, 0), (0, .5), 1.6))
    for i in range(26):
        a, r = g.uniform(0, TAU), g.uniform(1.0, 1.10)
        s = g.uniform(9, 26)
        o.append(place(caillou(s * 1.2, s, s * .8, 1560 + i, ("sd", "sider", "mid")[i % 3], 14, 3), (math.cos(a) * 284 * r - 4, math.sin(a) * 336 * r, s * .1), tuple(g.uniform(-30, 30, 3))))
    for i in range(6):
        a = i * 1.1 + .4
        bouquet(o, (math.cos(a) * 262 - 6, math.sin(a) * 312, 4), 5, 11, g.uniform(48, 84), 1590 + i, .7, "nuit", 0)
    fini(o, "Etoile", 4096, cible=(0, 0, 150), dist=1960, az=-34, el=34, touche=4.0)


# ================================================================== Rails, machines
def rail():
    """Voie droite de 400 (Y), ecartement 70, dessus du rail a z = 20. Se raccorde bout a bout."""
    debut()
    g = rng(1600)
    o = []
    n, m = 34, 90                                            # lit de pierre cassee, meme profil aux deux bouts
    x, y = np.meshgrid(np.linspace(-88, 88, n), np.linspace(-200, 200, m), indexing="ij")
    b = sstep(0, 34, 200 - np.abs(y))
    P3 = np.stack([x, y, 0 * x], -1).reshape(-1, 3)
    z = 7 * sstep(88, 58, np.abs(x)) - 3 + b * (2.6 * fbm(P3 / 12, 3, 3).reshape(x.shape) + 2 * fbm(P3 / 40, 2, 4).reshape(x.shape)) - 9 * sstep(78, 88, np.abs(x))
    q = mesh("lit", np.stack([x, y, z], -1).reshape(-1, 3), [(i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1) for i in range(n - 1) for j in range(m - 1)], M["sd"])
    o.append(teinte(q, .3))
    for i in range(110):
        s = g.uniform(6, 15)
        o.append(place(caillou(s * 1.2, s, s * .8, 1610 + i, ("sd", "mid", "sd", "nuit")[i % 4 if i % 12 == 3 else i % 3], 12, 2), (g.uniform(-78, 78), g.uniform(-190, 190), 3 + g.uniform(-1, 2)), tuple(g.uniform(-40, 40, 3))))
    for i in range(8):
        y = -175 + i * 50
        o.append(place(madrier((-62 + g.normal() * 2, 0, 0), (62 + g.normal() * 2, 0, 0), 23 * g.uniform(.9, 1.08), 10, 1740 + i, "wood", (0, 1, 0), (.12, .12), 1.4), (0, y, 6.5), (0, 0, g.normal() * 1.6)))
        for s in (-1, 1):
            o.append(place(taille(22, 13, 2.6, 1750 + i, M["fer"], 6, .8, 0, 0), (s * 35, y, 11)))
            rivets(o, [(s * 35 + d, y + e, 13.4) for d, e in ((-8, 3), (8, -3))], (0, 0, 1), 2.1, "fer")
    pr = [(-6, 0), (6, 0), (6, 1.6), (1.7, 2.6), (1.7, 6.4), (4, 7.4), (4, 9.6), (3, 10.4), (-3, 10.4), (-4, 9.6), (-4, 7.4), (-1.7, 6.4), (-1.7, 2.6), (-6, 1.6)]
    ys = np.linspace(-200, 200, 41)
    for s in (-1, 1):
        V = np.array([(s * 35 + a + .35 * math.sin(y / 31 + s) * (abs(y) < 180), y, 13 + b) for y in ys for a, b in pr])
        k = len(pr)
        F = [(i * k + j, (i + 1) * k + j, (i + 1) * k + (j + 1) % k, i * k + (j + 1) % k) for i in range(40) for j in range(k)]
        q = mesh("rail", V, F, M["fer"], False)
        o.append(teinte(q, .7))
        o.append(place(taille(4, 40, 6, 1760 + s, M["fer"], 6, 1, 0, 0), (s * 35 + 3.4, 0, 14.6)))
    fini(o, "Rail", 1024, -40, cible=(0, 0, 4), dist=720, el=42)


def wagon():
    """Wagonnet de mine, 150 (Y) x 96 (X) x 130, ecartement 70 : cuve de tole rivee pleine de cristaux. Roues a z = 20 : se pose sur le rail sans reglage."""
    debut()
    g = rng(1800)
    o = []
    for s in (-1, 1):
        o.append(madrier((s * 25, -72, 44), (s * 25, 72, 44), 12, 14, 1801 + s, "wood"))
        for y in (-42, 42):
            L = pose([lathe([(.01, -5), (17, -5), (19, -4), (19, 4), (22.5, 5), (22.5, 8), (17, 8), (14, 4), (.01, 4)], 28, M["fer"])] + [madrier((math.cos(a) * 3, math.sin(a) * 3, 6), (math.cos(a) * 16, math.sin(a) * 16, 6), 3, 5, 1810, "fer", (0, 0, 1), usure=.2) for a in np.arange(5) * TAU / 5] + [place(lathe([(.01, 0), (5, 0), (4, 5), (.01, 6)], 10, M["laiton"]), (0, 0, 7))], (0, 0, 0), (0, 90 * -s, 0))
            o += pose(L, (s * 35, y, 42.5))
    for y in (-42, 42):
        o.append(tube([(-40, y, 42.5), (40, y, 42.5)], [4.4, 4.4], 10, M["fer"]))
        o.append(madrier((-34, y, 52), (34, y, 52), 12, 9, 1820 + y, "wood", (0, 1, 0)))
    # Cuve evasee : quatre toles, cornieres, bandeau
    zb, zh = 56, 108
    bas, haut = np.array([(26, 50), (-26, 50), (-26, -50), (26, -50)], float), np.array([(46, 72), (-46, 72), (-46, -72), (46, -72)], float)
    for i in range(4):
        a, b = bas[i], bas[(i + 1) % 4]
        c, d = haut[i], haut[(i + 1) % 4]
        nu, nv = 18, 12
        u, w = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing="ij")
        X = [(a[k] * (1 - u) + b[k] * u) * (1 - w) + (c[k] * (1 - u) + d[k] * u) * w for k in (0, 1)]
        P = np.stack([X[0], X[1], zb + (zh - zb) * w], -1).reshape(-1, 3)
        q = mesh("tole", P, [(p * nv + r, p * nv + r + 1, (p + 1) * nv + r + 1, (p + 1) * nv + r) for p in range(nu - 1) for r in range(nv - 1)], M[("cuivre", "vert")[i % 2] if i % 2 else "fer"])
        N_ = getN(q)
        if (N_[:, :2] * P[:, :2]).sum() < 0:
            q.data.flip_normals()
            N_ = -N_
        setV(q, P + N_ * (fbm(P / 17 + i, 3, 1830 + i) * 2.4 - 2.2 * np.clip(fbm(P / 26 + 4, 2, i) - .2, 0, 1))[:, None])
        apply_mod(q, "SOLIDIFY", thickness=3, offset=-1)
        o.append(teinte(q, g.uniform(.2, .8)))
        nn = N_.mean(0)
        nn /= np.linalg.norm(nn)
        A3, C3 = np.array((*a, zb)), np.array((*c, zh))
        o.append(madrier(A3 + nn * 1.5, C3 + nn * 1.5, 7, 7, 1840 + i, "fer", tuple(np.r_[a / np.linalg.norm(a), 0]), usure=.5))
        B3, D3 = np.array((*b, zb)), np.array((*d, zh))
        o.append(madrier(C3 + (0, 0, 1), D3 + (0, 0, 1), 7, 8, 1845 + i, "laiton", (0, 0, 1), usure=.5))
        rivets(o, [A3 * (1 - t) * (1 - s) + B3 * t * (1 - s) + (C3 * (1 - t) + D3 * t) * s + nn * 1.4 for t in np.linspace(.10, .90, 6) for s in (.14, .84)], nn, 2.0, "laiton")
    o.append(place(taille(54, 102, 6, 1850, M["fer"], 7, 1.5, 0, 0), (0, 0, 52)))
    for i in range(12):                                      # chargement
        s = g.uniform(16, 26)
        o.append(place(caillou(s * 1.2, s, s, 1860 + i, "sd", 14, 3), (g.uniform(-26, 26), g.uniform(-52, 52), 92), tuple(g.uniform(-30, 30, 3))))
    for i in range(22):
        a = i * 2.4
        d = math.sqrt(i / 22)
        p = np.array((math.cos(a) * d * 32, math.sin(a) * d * 56, 88))
        v = np.array((math.cos(a) * d * .85, math.sin(a) * d * .85, 1.0)) + g.normal(0, .14, 3)
        o.append(aiguille(p, g.uniform(7, 11) * (1.15 - .4 * d), g.uniform(30, 50) * (1.1 - .35 * d), 1880 + i, v / np.linalg.norm(v), "astre" if i % 2 == 0 else "nuit", 6, .85, .28))
    for s in (-1, 1):                                        # attelages
        t = np.linspace(0, TAU, 25)
        o.append(tube(np.stack([np.cos(t) * 6, s * (82 + np.sin(t) * 8), 0 * t + 46], 1), [2.4] * 25, 8, M["fer"]))
        o.append(madrier((0, s * 60, 46), (0, s * 76, 46), 8, 7, 1890 + s, "fer"))
    fini(o, "Wagon", 2048, -40, cible=(0, 0, 74), dist=520, az=-34, el=32)


def grue():
    """Grue de bois et de cuivre, 500 de haut, fleche vers +X : portee 230, bloc de cristal au crochet."""
    debut()
    g = rng(1900)
    o = []
    for i, (x, y) in enumerate(((-52, -52), (52, -52), (52, 52), (-52, 52))):
        o.append(place(bloc(103.6, 103.6, 58, 1901 + i, ("sd", "mid")[i % 2], 12, 5, 1.6), (x, y, -40)))
    o += gold_ring(62, 18, 9, 4, 12, "laiton", 60)
    G = engrenage(66, 12, 26, 1910, "laiton", 6, .10, .3, .22)
    o += pose(G, (0, 0, 32))
    # Mat : quatre montants, croisillons, plate-forme
    Z = (36, 150, 264, 372)
    e = lambda z: 38 - 16 * (z - 36) / 336
    M4 = [(1, 1), (-1, 1), (-1, -1), (1, -1)]
    for sx, sy in M4:
        o.append(madrier((sx * e(36), sy * e(36), 34), (sx * e(372), sy * e(372), 384), 14, 14, 1920 + sx + 2 * sy, "poutre"))
        for z in Z:
            o.append(place(taille(20, 20, 12, 1925 + int(z) + sx + sy * 2, M["cuivre"], 7, 2.4, 0, .2), (sx * e(z), sy * e(z), z - 6)))
    for i, (z0, z1) in enumerate(zip(Z, Z[1:])):
        for k in range(4):
            a, b = M4[k], M4[(k + 1) % 4]
            o.append(madrier((a[0] * e(z0), a[1] * e(z0), z0), (b[0] * e(z1), b[1] * e(z1), z1), 7, 9, 1940 + i * 4 + k, "wood", (1, 1, 0)))
            o.append(madrier((a[0] * e(z1), a[1] * e(z1), z1), (b[0] * e(z1), b[1] * e(z1), z1), 9, 10, 1960 + i * 4 + k, "wood", (0, 0, 1)))
    for i in range(7):
        o.append(madrier((-48 + i * 16, -50, 390), (-48 + i * 16, 50, 390), 15, 6, 1980 + i, "wood", (1, 0, 0), casse=(.2, .2)))
    # Tete tournante, fleche en A, contrepoids
    o.append(place(lathe([(.01, 0), (34, 0), (38, 4), (38, 14), (30, 18), (.01, 18)], 32, M["laiton"]), (0, 0, 394)))
    for s in (-1, 1):
        o.append(madrier((-96, s * 21, 420), (236, s * 9, 470), 13, 17, 1990 + s, "poutre", (0, 1, 0)))
        o.append(madrier((0, s * 18, 412), (-8, s * 10, 500), 12, 12, 1992 + s, "poutre", (0, 1, 0)))
        o.append(tube([(-8, s * 8, 496), (228, s * 8, 474)], [2.4, 2.4], 8, M["fer"]))
        o.append(tube([(-8, s * 8, 496), (-92, s * 18, 430)], [2.4, 2.4], 8, M["fer"]))
    for t in (.12, .38, .56, .74, .92):
        x, w = -96 + 332 * t, 21 - 12 * t
        o.append(madrier((x, -w, 420 + 50 * t), (x, w, 420 + 50 * t), 9, 11, 2000 + int(t * 50), "wood", (1, 0, 0)))
    o.append(place(taille(22, 30, 14, 2005, M["cuivre"], 8, 3, 0, .2), (-8, 0, 492)))
    o.append(place(bloc(54, 58, 56, 2006, "mid", 12, 5, 1.4), (-92, 0, 364)))
    for s in (-1, 1):
        o.append(madrier((-92, s * 31, 360), (-92, s * 31, 424), 12, 5, 2007 + s, "fer", (1, 0, 0)))
    # Treuil a roue dentee
    L = pose(engrenage(30, 8, 18, 2010, "laiton", 5), (0, 0, 28)) + [lathe([(.01, -26), (15, -26), (15, -22), (10, -20), (10, 20), (15, 22), (15, 26), (.01, 26)], 20, M["wood"])]
    o += pose(L, (-40, 0, 446), (90, 0, 0))
    # Poulie, cable, crochet, bloc suspendu
    o += pose([lathe([(.01, -5), (15, -5), (15, -3), (11, 0), (15, 3), (15, 5), (.01, 5)], 26, M["laiton"])], (228, 0, 466), (90, 0, 0))
    o.append(tube([(-40, 0, 456), (224, 0, 482)], [1.9, 1.9], 7, M["root"]))
    o.append(tube([(243, 0, 466), (243, 0, 300)], [1.9, 1.9], 7, M["root"]))
    c = np.array((243.0, 0, 292))
    o.append(place(taille(16, 12, 20, 2020, M["cuivre"], 7, 3, 0, 0), tuple(c)))
    t = np.linspace(-.3, 4.1, 20)
    o.append(tube(np.stack([c[0] + np.cos(t) * 11, 0 * t, c[2] - 12 + np.sin(t) * -11 + 0], 1), np.linspace(4, 1.8, 20), 9, M["fer"]))
    B_ = c - (0, 0, 84)
    for i in range(7):
        d = np.array((math.cos(i * 2.4) * .5 * (i > 0), math.sin(i * 2.4) * .5 * (i > 0), 1.0 if i % 2 == 0 else -1.0))
        o.append(aiguille(B_ - d / np.linalg.norm(d) * 14, 19 - 5 * (i > 0), 58 - 14 * (i > 0), 2030 + i, d / np.linalg.norm(d), "astre" if i % 2 == 0 else "nuit", 6, .85, .3))
    for k in range(4):                                       # elingue
        a = k * TAU / 4 + .4
        o.append(tube(echine([c - (0, 0, 22), B_ + (math.cos(a) * 26, math.sin(a) * 26, 12), B_ + (math.cos(a) * 22, math.sin(a) * 22, -24), B_ - (0, 0, 42)], 24), [2.0] * 24, 7, M["root"]))
    o += caisse_(50, 2050, (74, 72, 16), 14)
    fini(o, "Grue", 2048, cible=(50, 0, 236), dist=1500, az=-52, el=20)


def tuyau():
    """Conduites de cuivre, 400 (Y) : gros tuyau (rayon 17) et petit (rayon 9) sur berceaux de fer, vanne au milieu. Se raccorde bout a bout."""
    debut()
    g = rng(2100)
    o = []
    y = np.linspace(-200, 200, 80)
    for x, z, r, m, s in ((-10, 42, 17, "cuivre", 1), (26, 32, 9, "vert", 2)):
        P = np.stack([x + 0 * y, y, z + 0 * y], 1)
        q = tube(P, [r] * 80, 22, M[m])
        V = getV(q)
        b = sstep(0, 30, 200 - np.abs(V[:, 1]))
        N_ = getN(q)
        N_[:, 1] = 0
        setV(q, V + N_ * (b * (fbm(V / 24, 3, 2101 + s) * 1.0 - 3.6 * np.clip(fbm(V / 40 + 3, 2, 2105 + s) - .28, 0, 1)))[:, None])
        set_col(q, "tint", np.clip(.5 + .8 * fbm(V / (60, 60, 30), 3, 2107 + s), 0, 1).astype(np.float32))
        o.append(q)
        for yy in ((-200, -100, 100, 200) if s == 1 else (-200, -66, 66, 200)):
            if abs(yy) == 200:                               # demi-collerette a chaque bout : entiere une fois raccordee
                sg = 1 if yy > 0 else -1
                o.append(aligne(lathe([(r * .9, -4), (r * 1.42, -4), (r * 1.5, -3), (r * 1.5, 0), (r * .9, 0)], 22, M["laiton"], cap=False), (x, yy, z), (x, yy + sg, z)))
                rivets(o, [(x + math.cos(a) * r * 1.24, yy - sg * 3.8, z + math.sin(a) * r * 1.24) for a in np.arange(8) * TAU / 8], (0, -sg, 0), r * .12 + .5, "fer")
            else:
                bride(o, (x, yy, z), (0, 1, 0), r)
    for yy in (-150, -50, 50, 150):                          # berceaux
        o.append(place(taille(86, 24, 40, 2110 + int(yy), M["mid"], 9, 4, 1.4), (6, yy, -34)))
        o.append(place(taille(74, 12, 8, 2115 + int(yy), M["fer"], 7, 2, 0, .2), (6, yy, 6)))
        o += [madrier((x, yy, 10), (x, yy, z - r + 1), 9, 9, 2120 + int(yy + x), "fer", usure=.5) for x, z, r in ((-10, 42, 17), (26, 32, 9))]
        for x, z, r in ((-10, 42, 17), (26, 32, 9)):
            t = np.linspace(-.15, math.pi + .15, 17)
            o.append(latte(np.stack([x + np.cos(t) * (r + 1.4), 0 * t + yy, z + np.sin(t) * (r + 1.4)], 1), 9, 2.6, 2130, "fer", (0, 1, 0), usure=.3))
    # Vanne a volant et manometre
    o.append(place(lathe([(.01, 0), (22, 0), (24, 4), (24, 34), (20, 40), (12, 44), (9, 62), (.01, 62)], 22, M["cuivre"]), (-10, 0, 22)))
    o += pose(engrenage(24, 5, 6, 2140, "laiton", 6, .05, .2, .16), (-10, 0, 92), (0, 6, 0))
    o.append(tube([(-10, 0, 80), (-10, 0, 94)], [3.4, 3.4], 9, M["fer"]))
    o.append(tube(echine([(-10, -76, 58), (-10, -76, 72), (0, -76, 78)], 10), [3.0] * 10, 8, M["laiton"]))
    L = [lathe([(.01, 0), (13, 0), (15, 2), (15, 8), (12, 9), (12, 7), (.01, 7)], 26, M["laiton"]), place(lathe([(.01, 0), (11.5, 0), (.01, .6)], 22, M["lampe"]), (0, 0, 7.2)), madrier((0, 0, 9), (7, 5, 9), 1.6, 1.6, 2150, "fer", (0, 0, 1), usure=0)]
    o += pose(L, (0, -76, 80), (0, 52, 0))
    conduit(o, [(26, 66, 32), (26, 78, 44), (14, 84, 58), (-2, 84, 60)], 5, 2160, "cuivre", (.5,), 30)
    fini(o, "Tuyau", 1024, cible=(4, 0, 30), dist=720, el=34)


def caisse(v):
    """0 : deux caisses fermees. 1 : caisse ouverte pleine de cristaux et tonneau cercle de cuivre."""
    debut()
    g = rng(2200 + v)
    if v == 0:
        o = caisse_(74, 2201, (0, -16, 0), 6) + caisse_(50, 2202, (-4, -12, 72), 28, h=42) + caisse_(46, 2203, (10, 54, 0), -16)
        q = np.linspace(0, TAU, 25)
        fini(o, "Caisse0", 1024, -12, cible=(0, 6, 46), dist=440, el=32)
        return
    o = caisse_(76, 2210, (0, -30, 0), -8, True, 54)
    for i in range(20):
        a, d = i * 2.4, math.sqrt(i / 20)
        v_ = np.array((math.cos(a) * d * .8, math.sin(a) * d * .8, 1.0)) + g.normal(0, .15, 3)
        o.append(aiguille((math.cos(a) * d * 27, -30 + math.sin(a) * d * 27, 34), g.uniform(5.5, 9), g.uniform(26, 44) * (1.1 - .4 * d), 2220 + i, v_ / np.linalg.norm(v_), "astre" if i % 2 == 0 else "nuit", 6, .85, .28))
    for i in range(60):                                      # paille
        a = g.uniform(0, TAU)
        p = np.array((math.cos(a) * g.uniform(20, 34), -30 + math.sin(a) * g.uniform(20, 34), g.uniform(48, 56)))
        d = np.array((math.cos(a), math.sin(a), g.uniform(-.2, .6))) * g.uniform(8, 18)
        o.append(tube([p, p + d * .6 + (0, 0, 2), p + d + (0, 0, -3)], [.8, .7, .4], 4, M["ocre"]))
    c = [madrier((-34, 0, 0), (34, 0, 0), 4, 14, 2240 + i, "wood", (0, 0, 1)) for i in range(4)]        # couvercle pose contre
    for i, q in enumerate(c):
        place(q, (0, -24 + i * 15.5, 0))
    c += [madrier((x, -32, 3.6), (x, 30, 3.6), 9, 4, 2245, "wood", (1, 0, 0)) for x in (-22, 22)]
    o += pose(c, (48, -34, 30), (0, 66, -8))
    t = lathe([(.01, 0), (20, 0), (25, 14), (27, 31), (25, 48), (20, 62), (18, 62), (18, 59), (.01, 59)], 28, M["wood"])
    P = getV(t)
    a = np.arctan2(P[:, 1], P[:, 0])
    P[:, :2] *= (1 - .022 * (np.abs(np.sin(a * 8)) < .16))[:, None]
    setV(t, P)
    b = [teinte(net(t, 35), .6)]
    q = np.linspace(0, TAU, 33)
    for z, r in ((8, 23.4), (22, 26.8), (42, 26.8), (55, 23.0)):
        b.append(latte(np.stack([np.cos(q) * r, np.sin(q) * r, 0 * q + z], 1), 5.4, 2, 2250, "cuivre", (0, 0, 1), usure=.4))
    o += pose(b, (-4, 44, 0))
    fini(o, "Caisse1", 1024, -12, cible=(6, 0, 34), dist=400, el=34)


def reverbere():
    """Reverbere d'atelier, 300 de haut : pied de pierre, fut de fer, lanterne de cuivre ou brule un eclat d'etoile."""
    debut()
    g = rng(2300)
    o = [place(bloc(56, 56, 56, 2301, "mid", 11, 5, 1.6), (0, 0, -40)), place(taille(44, 44, 12, 2302, M["st"], 11, 4, 1.2), (0, 0, 15))]
    f = lathe([(.01, 26), (15, 26), (16, 32), (12, 38), (9, 52), (11.5, 58), (11.5, 64), (8, 70), (6.6, 120), (5.4, 214), (8, 218), (8, 224), (5, 230), (4, 240), (.01, 240)], 8, M["fer"], smooth=False)
    o.append(teinte(f, .5))
    o += gold_ring(8.2, 88, 7, 2, 0, "laiton", 24) + gold_ring(6.6, 160, 6, 2, 0, "laiton", 24)
    for k in range(4):                                       # consoles en volute
        a = k * TAU / 4 + TAU / 8
        c, s = math.cos(a), math.sin(a)
        t = np.linspace(0, 5.6, 26)
        P = [(c * 5, s * 5, 196), (c * 16, s * 16, 206), (c * 24, s * 24, 222)]
        o.append(tube(echine(P + [(c * 25, s * 25, 236)], 20), np.linspace(2.8, 2.2, 20), 7, M["fer"]))
        r = 7.5 * (1 - t / 7)
        o.append(tube(np.stack([c * (13 + np.cos(t) * r), s * (13 + np.cos(t) * r), 190 + np.sin(t) * r], 1), np.linspace(2.2, 1.2, 26), 6, M["fer"]))
    b = [lathe([(.01, 236), (25, 236), (28, 240), (28, 244), (22, 248), (.01, 248)], 6, M["cuivre"], smooth=False),
         lathe([(33, 288), (34, 291), (24, 302), (13, 312), (8, 316), (9, 320), (5, 324), (.01, 338)], 6, M["vert"], smooth=False), lathe([(.01, 286), (32, 286), (33, 289), (.01, 290)], 6, M["cuivre"], smooth=False)]
    for k in range(6):
        a = k * TAU / 6
        b.append(tube([(math.cos(a) * 25, math.sin(a) * 25, 245), (math.cos(a) * 31, math.sin(a) * 31, 289)], [2.0, 2.0], 6, M["cuivre"]))
        a += TAU / 12
        b.append(tube([(math.cos(a) * 20.5, math.sin(a) * 20.5, 266), (math.cos(a + TAU / 6) * 20.5, math.sin(a + TAU / 6) * 20.5, 266)], [.01, .01], 4, M["cuivre"])) if False else None
    o += [q for q in b if q]
    o.append(place(enveloppe(fuseau(12, 42, 6, 2310), "coeur"), (0, 0, 246)))
    for i in range(3):
        a = i * TAU / 3
        o.append(aiguille((math.cos(a) * 9, math.sin(a) * 9, 247), 4.4, 22, 2320 + i, (math.cos(a) * .5, math.sin(a) * .5, 1), "astre", 5))
    # Petite plaque et tuyau d'alimentation
    conduit(o, [(26, 0, -10), (22, 0, 24), (13, 0, 52), (11, 0, 84)], 3.4, 2330, "cuivre", (.3, .95), 24)
    fini(o, "Reverbere", 1024, cible=(0, 0, 146), dist=960, az=-30, el=20)


# ================================================================== Centre
def gravure_ronde(R, brins, w, jeu, prof, seed, r0=0.0, champ_de=None, mat="st", glace=None, nr=None, ep=20.0, lit=1.0):
    """Medaillon grave : dessus a z = 0, maille polaire. champ_de(r, a) : 1 dans le champ creuse."""
    pas = 2.1
    nr, na = nr or int((R - r0) / pas), int(TAU * R / 2.6)
    r, a = np.meshgrid(np.linspace(max(r0, .5), R, nr), np.arange(na) / na * TAU, indexing="ij")
    x, y = np.cos(a) * r, np.sin(a) * r
    P3 = np.stack([x, y, 0 * x + seed], -1).reshape(-1, 3)
    h = champ(np.stack([x, y], -1).reshape(-1, 2), brins, w, jeu).reshape(x.shape)
    z = prof * h * champ_de(r, a) + fbm(P3 / 36, 4, seed).reshape(x.shape) * lit + .35 * fbm(P3 / 7, 3, seed + 1).reshape(x.shape)
    z = np.minimum(z, -(3.5 - (R - r)))
    if r0 > 1:
        z = np.minimum(z, -(3.5 - (r - r0)))
    V = np.stack([x, y, z], -1).reshape(-1, 3)
    F = [(i * na + j, (i + 1) * na + j, (i + 1) * na + (j + 1) % na, i * na + (j + 1) % na) for i in range(nr - 1) for j in range(na)]
    n0 = len(V)
    V = np.concatenate([V, V[-na:] * (1, 1, 0) - (0, 0, ep)])
    b = (nr - 1) * na
    F += [(b + j, n0 + j, n0 + (j + 1) % na, b + (j + 1) % na) for j in range(na)]
    o = [teinte(net(mesh("medaillon", V, F, M[mat]), 40), .6)]
    if glace:
        o.append(place(lathe([(.01 + r0, 0), (R - 4, 0)], 90, M[glace], cap=False), (0, 0, -prof * .62)))
        if getN(o[-1])[:, 2].mean() < 0:
            o[-1].data.flip_normals()
    return o


def autel():
    """Grand socle grave au centre de la carte : diametre 700, haut 40. Deux marches rondes, medaillon d'etoile, filets de laiton, eclats de lumiere violette."""
    debut()
    g = rng(2400)
    o = []
    for q in A_.assise(300, 351, -40, 19, 30, ("mid", "sd", "mid", "st"), 2401, 0, 360, b=6, n=11, eclats=1.4):
        o.append(vecu(q, len(o), 1.0, .006, .1, 1.6, (8, 20)))
    for q in A_.assise(262, 316, 6, 40, 26, ("st", "mid", "st"), 2440, 0, 360, .5, b=6, n=12, eclats=1.4):
        o.append(vecu(q, len(o), .8, .005, .06, 1.6, (8, 20)))
    o += gold_ring(314, 24, 9, 4, 26, "laiton", 160)
    o.append(disc(262, 30, M["sd"], 90))
    # Couronne de seize dalles gravees : chaque dalle porte un signe
    for i in range(16):
        a0 = i * 22.5
        q = courbe(184, 257, a0 + .5, a0 + 22, 20, 38, ("mid", "st", "sd", "st")[i % 4], 2470 + i, 26, 4, .6, .8)
        P = getV(q)
        a, r = np.degrees(np.arctan2(P[:, 1], P[:, 0])), np.hypot(P[:, 0], P[:, 1])
        u, w = (np.mod(a - a0 - 11.25 + 180, 360) - 180) / 11.25 * 42, r - 220
        L = [[noeud(1, 3, 12, 6, n=70)], [np.stack([np.linspace(-20, 20, 30), 9 * np.sin(np.linspace(-3.1, 3.1, 30)), 0 * np.linspace(0, 1, 30)], 1) + (0, d, 0) for d in (-10, 10)], [np.array([(0, -22, 0), (0, 22, 0)]), np.array([(-16, -8, 0), (0, 8, 0), (16, -8, 0)]), np.array([(-16, 8, 0), (0, 22, 0), (16, 8, 0)])], [noeud(2, 5, 11, 6, n=90)]][i % 4]
        L = [np.stack([np.interp(np.linspace(0, 1, 40), np.linspace(0, 1, len(b)), b[:, k]) for k in range(3)], 1) if len(b) < 20 else b for b in L]
        haut = P[:, 2] > 37
        h = champ(np.stack([u, w], 1), L, 2.6, 0.0)
        P[:, 2] -= 3.0 * (1 + np.clip(h, -1, 0)) * haut
        setV(q, P)
        o.append(net(q, 30))
        # fil de laiton entre les dalles
        c, s = math.cos(math.radians(a0)), math.sin(math.radians(a0))
        o.append(madrier((c * 186, s * 186, 37.4), (c * 256, s * 256, 37.4), 3.6, 3, 2500 + i, "laiton", (-s, c, 0), usure=.3))
    for r, z, w in ((259.5, 38.4, 3.4), (180, 39.0, 4.2)):
        q = np.linspace(0, TAU, 181)
        o.append(tube(np.stack([np.cos(q) * r, np.sin(q) * r, 0 * q + z], 1), [w] * 181, 8, M["laiton"]))
    # Medaillon : etoile a huit branches prise dans un entrelacs, fond de cristal
    b = [noeud(3, 16, 132, 23)]
    f = lambda r, a: sstep(0, 1.8, r - 94) * sstep(0, 1.8, 172 - r)
    o += pose(gravure_ronde(178, b, 6.6, 3.8, 6.0, 2520, 92, f, "st", "nuit"), (0, 0, 39.5))
    o.append(place(lathe([(.01, 0), (90, 0)], 60, M["astre"], cap=False), (0, 0, 35.2)))
    if getN(o[-1])[:, 2].mean() < 0:
        o[-1].data.flip_normals()
    for i in range(16):                                      # l'etoile : lames de pierre et de laiton
        a = i * 22.5
        l = 88 if i % 4 == 0 else 74 if i % 2 == 0 else 50
        w = (17, 7.5, 12, 7.5)[i % 4] if i % 2 == 0 else 7
        o.append(A_.lame(4, 26 if i % 2 == 0 else 22, l, w, 38.6, 6.0 if i % 2 == 0 else 3.6, "laiton" if i % 2 == 0 else "st", a))
    q = np.linspace(0, TAU, 121)
    o.append(tube(np.stack([np.cos(q) * 91, np.sin(q) * 91, 0 * q + 39.4], 1), [4.0] * 121, 8, M["laiton"]))
    o.append(place(lathe([(.01, 6), (12, 5), (17, 1), (18, -4), (.01, -4)], 24, M["laiton"]), (0, 0, 42)))
    o.append(place(enveloppe([(math.cos(a) * 9, math.sin(a) * 9, 0) for a in np.arange(6) * TAU / 6] + [(math.cos(a) * 5, math.sin(a) * 5, 5) for a in np.arange(6) * TAU / 6], "coeur"), (0, 0, 46)))
    for k in range(8):                                       # huit bornes basses encastrees dans la marche, eclat au creux
        a = math.radians(k * 45 + 22.5)
        c, s = math.cos(a), math.sin(a)
        o.append(place(taille(30, 34, 5, 2540 + k, M["laiton"], 9, 2, 0, .2), (c * 290, s * 290, 38.2), (0, 0, k * 45 + 22.5)))
        o.append(place(enveloppe([(x * 9, y * 11, 0) for x, y in ((1, .5), (.5, 1), (-.5, 1), (-1, .5), (-1, -.5), (-.5, -1), (.5, -1), (1, -.5))] + [(x * 5, y * 7, 3.4) for x, y in ((1, 1), (-1, 1), (-1, -1), (1, -1))], "astre"), (c * 290, s * 290, 43), (0, 0, k * 45 + 22.5)))
    eboulis(o, 12, (320, 350, -120, 120), 2560, (5, 13), ("mid", "sd"))
    fini(o, "Autel", 4096, cible=(0, 0, 0), dist=1500, az=-30, el=42, touche=3.6)


def vitesse():
    """Dalle de vitesse : diametre 260, a plat (6 de haut), trois chevrons lumineux vers +X."""
    debut()
    g = rng(2600)
    o = [q for q in A_.assise(100, 131, -40, 5, 14, ("mid", "sd", "st"), 2601, 0, 360, b=4, n=10, eclats=1.0) if q]
    o.append(disc(101, 2.0, M["sd"], 60))
    q = np.linspace(0, TAU, 121)
    o += [tube(np.stack([np.cos(q) * r, np.sin(q) * r, 0 * q + 4.4], 1), [2.8] * 121, 8, M["laiton"]) for r in (101, 129)]
    # Plateau de fer decoupe en lames, chevrons encastres
    C, W, Hh = [], [], []
    for i in range(9):
        y = -88 + i * 22
        w = math.sqrt(97 ** 2 - (abs(y) + 10.5) ** 2) if abs(y) + 10.5 < 97 else 0
        if w > 14:
            C.append((0, y, 3.2))
            W.append(2 * w)
            Hh.append(21)
    o.append(ecailles(C, (1, 0, 0), YY, W, Hh, 4, 2610, "fer", jeu=.003, ch=.3, dev=0))
    for k, x0 in enumerate((-37, 3, 43)):
        e, L = 20, (46, 61, 53)[k]
        for s in (-1, 1):
            for m, ep, dz, gr in (("laiton", 5.4, 5.0, 4.5), ("vite", 4.4, 6.4, 0)):
                A2 = [(x0 + 28 + gr, 0 if True else 0), (x0 + 28 - L * .82 + gr - 0, s * (L + gr)), (x0 + 28 - L * .82 - e - gr, s * (L + gr)), (x0 + 28 - e - gr, 0)]
                P = [(x, y, dz) for x, y in A2] + [(x, y, dz - ep) for x, y in A2]
                F = [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3)]
                q = mesh("chevron", P, F if s > 0 else [f[::-1] for f in F], M[m], False)
                o.append(teinte(q, .5))
    for i in range(14):                                      # diodes d'eclat dans la margelle
        a = i * TAU / 14
        o.append(place(taille(10, 5, 2.4, 2630 + i, M["vite"], 5, .8, 0, 0), (math.cos(a) * 115, math.sin(a) * 115, 4.2), (0, 0, math.degrees(a))))
    rivets(o, [(math.cos(a) * 93, math.sin(a) * 93, 5) for a in np.arange(20) * TAU / 20 + .08], (0, 0, 1), 2.4, "laiton")
    fini(o, "Vitesse", 1024, cible=(0, 0, 0), dist=560, az=-30, el=46)


if __name__ == "__main__":
    KV.lance(globals())
