"""Azhar, le Dragon des Dunes : lezard cornu elance, ecailles sable et rouille, braise bleue le long du dos, gants-griffes de bronze (voir CHAMPIONS_60.md, 69).

Lancer : pool.ps1 'h_azhar:croquis69' | 'h_azhar:champion69' | 'h_azhar:arme69'
La forme de dragon est faite ailleurs : ici, seulement le corps d'homme-dragon.
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from lot65 import *

brancher(sys.modules[__name__])
SQUELETTE = "Manny"
ROUILLE, SABLE, CREME, BRUN = A3(.330, .098, .036), A3(.560, .350, .165), A3(.740, .570, .350), A3(.085, .038, .028)


# ------------------------------------------------------------------ Matieres
def galets(nom="galets", nx=9, ny=11, seed=5, res=512):
    """Peau de lezard : grains polygonaux serres, sillon sombre entre eux ; se repete sans couture."""
    y, x, _ = xy(res)
    g = np.random.default_rng(seed)
    C = np.array([((i + .5 * (j_ % 2) + g.uniform(-.24, .24)) / nx, (j_ + .5 + g.uniform(-.24, .24)) / ny) for j_ in range(ny + ny % 2) for i in range(nx)])
    C[:, 1] *= ny / (ny + ny % 2)
    d1, d2 = np.full(x.shape, 9.0), np.full(x.shape, 9.0)
    for cx, cy in C:
        d = np.hypot((x - cx + .5) % 1 - .5, (y - cy + .5) % 1 - .5)
        d2 = np.where(d < d1, d1, np.minimum(d2, d))
        d1 = np.minimum(d1, d)
    e = (d2 - d1) * nx
    image_motif(nom, sstep(.34, .06, e))
    image_motif(nom + "_c", sstep(.42, .10, d1 * nx) * .9)


def matieres_():
    galets()
    taches()
    tissage()
    a = np.linspace(.5, PI * 2 - .5, 30)                                           # lune et dunes brodees
    dessin("lune", [([(x, y + .06 * math.sin(x * 7 + i * 1.6)) for x in np.linspace(-.90 + .12 * i, .90 - .12 * i, 9)], [.006, .036, .044, .036, .006], 1) for i, y in enumerate((-.30, -.48, -.66))]
           + [([(x, y - .055), (x, y + .055)], [.030, .004], 1) for x, y in ((-.55, .55), (.62, .30), (.40, .78), (-.70, .10))],
           plein=[([(math.cos(q) * .40 - .02, math.sin(q) * .40 + .25) for q in np.linspace(0, TAU, 30)], 1), ([(math.cos(q) * .33 + .13, math.sin(q) * .33 + .32) for q in np.linspace(0, TAU, 30)], -1)])
    mats3(nuit_=S_((.020, .034, .125)), nuit2=S_((.014, .020, .060)), lin=S_((.420, .310, .190)), fil=S_((.620, .420, .170)), cuir_=CUIR_((.230, .090, .040)), cuirn=CUIR_((.062, .036, .030)), parch=S_((.660, .530, .340)),
          bronze=LAITON_((.440, .225, .080)), bronze2=LAITON_((.215, .098, .046)), or_=LAITON_((.700, .440, .120)), corne=((.115, .070, .048), dict(rough=.34, edge=1.8, scale=.05, ao=6, bump=.14, cavity=.95)), cornec=((.560, .420, .270), dict(rough=.36, edge=1.5, scale=.05, ao=6, bump=.1, cavity=.9)),
          ventre=((.600, .420, .235), dict(rough=.42, edge=1.6, scale=.08, ao=6, bump=.08, cavity=.95)), croc=((.780, .690, .520), dict(rough=.3, edge=1.2, scale=.1, ao=4, bump=.04, cavity=.8)), braise=GLOW_((.07, .34, 1.0)), braise2=GLOW_((.48, .84, 1.0)), iris=GLOW_((.10, .46, 1.0)), eclat=GLOW_((.95, 1, 1)))
    acier_("tranchant", (.620, .430, .250), rough=.2, lo=.76, hi=1.3)
    M["peaul"] = peau4("peaul", rough=.46)
    brode("peaul", "galets", 9.5, (.36, .26, .24), None, .0, .85, rug=.7, ton=True)
    brode("peaul", "galets_c", 9.5, (1.45, 1.36, 1.22), None, .0, .8, rug=.34, ton=True)
    brode("nuit_", "taches", 26.0, (.45, .52, .62), None, .0, .8, ton=True)
    brode("nuit_", "asanoha", 7.0, (.055, .090, .250), None, .0, .8)
    embleme("nuit_", "lune", (11.0, 17.0), 19.0, (.720, .450, .130), .7, .4)
    brode("lin", "taches", 22.0, (.55, .50, .46), None, .0, .8, ton=True)
    for n, c in (("bronze", (.66, .42, .20)), ("bronze2", (.36, .22, .13)), ("or_", (.90, .66, .26)), ("corne", (.30, .21, .16)), ("cornec", (.74, .62, .46)), ("croc", (.92, .86, .74)), ("braise", (.25, .60, 1)), ("braise2", (.70, .93, 1)), ("iris", (.3, .7, 1)), ("tranchant", (.86, .70, .48))):
        M[n].diffuse_color = (*c, 1)


# ------------------------------------------------------------------ Ecailles en relief
def seul_(V, F, C, mat, nom, angle=14):
    """Une seule piece peinte, normales vers l'exterieur garanties par le sens des faces."""
    o = mesh(nom, np.array(V), F, M[mat], False)
    set_col(o, "peint", np.concatenate([np.clip(np.array(C), 0, 1), np.zeros((len(C), 1))], 1).astype(np.float32))
    return net(o, angle)


def ecus_(K, mat="peaul"):
    """Ecailles carenees couchees sur la peau : K = [(point, normale, vers le bas, demi-largeur, longueur, hauteur, couleur)]. Six triangles chacune."""
    V, F, C = [], [], []
    for p, n, t, w, l, h, c in K:
        n = unit(n)
        t = unit(np.asarray(t, float) - n * (np.asarray(t, float) @ n))
        s = np.cross(n, t)
        i = len(V)
        V += [p - t * l * .45 - n * .10, p + s * w - n * .12, p - s * w - n * .12, p + n * h * .85, p + t * l * .62 + n * h, p + t * l * .34 - n * .15]
        F += [(i, i + 1, i + 3), (i, i + 3, i + 2), (i + 1, i + 4, i + 3), (i + 3, i + 4, i + 2), (i + 1, i + 5, i + 4), (i + 2, i + 4, i + 5)]
        c = np.asarray(c, float)
        C += [c * .70, c * .72, c * .62, c * 1.12, c * 1.45, c * .4]
    o = seul_(V, F, C, mat, "ecus")
    P = np.array([k[0] for k in K])
    q = np.array([o.data.polygons[i * 6].normal[:] for i in range(len(K))])
    if (q * np.array([unit(k[1]) for k in K])).sum(1).mean() < 0:
        o.data.flip_normals()
    U = np.repeat(np.array([(3 + 7.3 * i % 40, 20 + 3.1 * i % 50, 1) for i in range(len(K))]), 6, 0)
    at = o.data.attributes.new("uvm", "FLOAT_VECTOR", "POINT")
    at.data.foreach_set("vector", (U * (1, 1, 0) + np.tile([(0, 0, 0)] * 6, (len(K), 1))).astype(np.float32).ravel())
    return o


def piquants_(K, mat="peaul"):
    """Petites cornes : K = [(pied, direction, rayon, longueur, couleur du pied, couleur du bout)]."""
    V, F, C = [], [], []
    for p, d, r, l, c0, c1 in K:
        d = unit(d)
        u = unit(np.cross(d, (.3, .2, 1)))
        w = np.cross(d, u)
        i = len(V)
        V += [p - d * r * .5 + (u * math.cos(a) + w * math.sin(a)) * r for a in np.arange(5) * TAU / 5] + [p + d * l]
        F += [(i + j_, i + (j_ + 1) % 5, i + 5) for j_ in range(5)]
        C += [np.asarray(c0, float)] * 5 + [np.asarray(c1, float)]
    return seul_(V, F, C, mat, "piquants", 30)


def seme(q, garde, pas, w, l, h, vers, coul, seed=1):
    """Ecailles semees sur une peau deja faite : garde(P, N) choisit la zone, vers(P) couche les pointes."""
    P, N = getV(q), getN(q)
    i = np.where(garde(P, N))[0]
    g = np.random.default_rng(seed)
    g.shuffle(i)
    pris = np.zeros((0, 3))
    K = []
    for a in i:
        if len(pris) and ((pris - P[a]) ** 2).sum(1).min() < pas * pas:
            continue
        pris = np.vstack([pris, P[a]])
        k = g.uniform(.8, 1.2)
        K.append((P[a] + N[a] * .05, N[a], vers(P[a]), w * k, l * k, h * k, coul(P[a:a + 1])[0] * g.uniform(.78, 1.22)))
    return ecus_(K)


def robe(p):
    """Couleur de la peau du corps : ventre creme, flancs sable, dos rouille a bandes brunes."""
    n = fbm(p / 6.5, 3, 4)
    y = p[:, 1] + 1.0 + n * 7
    c = melange(np.tile(CREME, (len(p), 1)), SABLE, sstep(-9.5, -5.5, y))
    c = melange(c, ROUILLE, sstep(-3.0, 4.5, y) * .92)
    b = np.sin(p[:, 2] * .42 + n * 5 + np.abs(p[:, 0]) * .12)
    return melange(c, BRUN, sstep(.35, .80, b) * sstep(-4, 3, y) * .75)


def peau_l(k, zones, garde, ratio, t, f=robe, gonfle=0.0, nom="peau"):
    q = k.peau(zones, garde, "peaul", nom=nom)
    if gonfle:
        setV(q, getV(q) + getN(q) * gonfle)
    apply_mod(q, "DECIMATE", ratio=ratio)
    P = getV(q)
    set_col(q, "peint", np.concatenate([np.clip(f(P), 0, 1), np.zeros((len(P), 1))], 1).astype(np.float32))
    return tag(net(repere_etoffe(q, (float(P[:, 0].mean()), float(P[:, 1].mean())), 9.0), 28), t)


# ------------------------------------------------------------------ Tete
def tete_lezard():
    """Lezard cornu : museau long et plat, arcades en visiere, couronne de cornes vers l'arriere, bijoux d'or."""
    e = lambda x, y, z: tuple(E0 + (x, y, z))
    v = Vol(E0 + (-13, -25, -16), E0 + (13, 15, 13), .21)
    w = v.new()
    w.add(ell(e(0, 2.6, 1.2), (7.3, 8.6, 6.6)))
    w.add(limb([e(0, -3, .4), e(0, -9.5, -2.0), e(0, -15.4, -3.9), e(0, -18.6, -4.7)], [5.7, 4.5, 3.4, 2.5]), 2.2)
    w.add(mir(limb([e(4.0, -4, -2.4), e(3.5, -10.5, -4.0), e(2.0, -17.0, -5.6)], [2.4, 1.9, 1.3])), 1.0)      # babines
    w.add(limb([e(0, 2.0, -7.2), e(0, -6.0, -8.6), e(0, -13.0, -8.7), e(0, -16.8, -8.0)], [4.9, 3.7, 2.7, 1.7]), .5)
    w.add(mir(ell(e(5.4, 1.4, -4.4), (3.2, 5.0, 4.2))), 1.6)                       # masseters
    w.add(mir(limb([e(1.8, -9.4, .9), e(4.7, -6.6, 3.9), e(7.7, -1.8, 4.9), e(8.4, 3.0, 5.0)], [.8, 1.55, 1.7, 1.1])), .9)      # visiere
    w.add(limb([e(0, -5.6, 4.6), e(0, -11.4, 1.0), e(0, -17.2, -2.6)], [1.2, 1.15, 1.0]), .9)
    w.sub(mir(ell(e(5.6, -6.0, 1.5), (2.1, 2.4, 1.7))), .6)
    w.sub(mir(limb([e(0, -20.8, -6.9), e(2.6, -17.6, -7.1), e(4.4, -10.0, -6.6), e(6.4, -2.6, -5.0)], [.36, .42, .42, .12])), .3)      # gueule
    w.sub(mir(limb([e(1.5, -20.0, -3.6), e(2.3, -18.2, -3.0)], [.62, .25])), .3)    # narines
    w.sub(mir(limb([e(3.2, -9.0, -.4), e(3.0, -13.6, -2.4)], [.55, .2])), .8)
    v.nu = w.D
    o = v.mesh(w.D, M["peaul"], 9800)
    tailler(o, 1.9, .55, 16, 5, lambda P: sstep(3.4, 2.0, np.hypot(np.abs(P[:, 0]) - 5.6, P[:, 2] - E0[2] - 1.5)) * (P[:, 1] < E0[1] - 3))

    def f(P):
        p = P - E0
        x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
        n = fbm(P / 3.6, 3, 9)
        c = np.tile(SABLE * 1.05, (len(p), 1))
        c = melange(c, ROUILLE * 1.1, sstep(-2.6, 1.2, z + .28 * (y + 8) + n * 3))
        c = melange(c, BRUN, sstep(2.2, .7, x + n * 1.5) * sstep(-3.5, -1, z + .3 * (y + 8)) * .85)                       # raie sombre du museau
        c = melange(c, CREME * 1.05, sstep(-4.6, -6.2, z + n * 1.5))
        c = melange(c, CREME * 1.1, np.exp(-(((x - 5.7) / 2.9) ** 2 + ((z + 1.6) / 1.5) ** 2)) * (y < -2) * .8)
        c = melange(c, BRUN * .6, np.exp(-(((x - 5.8) / 2.1) ** 2 + ((z - 1.4) / 1.6) ** 2)) * (y < -3))
        c = melange(c, BRUN, sstep(.2, .7, np.sin(y * 1.1 + x * .7 + n * 4)) * sstep(3.5, 5.5, x) * sstep(1.5, -1, z) * sstep(-5, -3.5, z) * .7)      # raies des joues
        return melange(c, BRUN * .5, np.exp(-((z + 6.95 - .02 * y) / .34) ** 2) * (y < -3) * .8)
    P = getV(o)
    set_col(o, "peint", np.concatenate([np.clip(f(P), 0, 1), np.zeros((len(P), 1))], 1).astype(np.float32))
    T = [net(repere_etoffe(o, (0, float(E0[1]) - 2), 7.0), 22)]
    loin = lambda p: np.hypot(np.abs(p[:, 0]) - 5.6, p[:, 2] - E0[2] - 1.5) > 3.4
    dos_ = lambda P, N: (P[:, 1] > E0[1] - 2.0) & (P[:, 2] > E0[2] - 11) & ((P[:, 2] > E0[2] - 5) | (P[:, 1] > E0[1] + 3)) & loin(P)
    nez_ = lambda P, N: (P[:, 1] < E0[1] - 2.5) & (P[:, 1] > E0[1] - 18) & (P[:, 2] - E0[2] > -5.2 - .10 * (P[:, 1] - E0[1])) & (N[:, 2] > -.35) & loin(P)
    T.append(seme(o, dos_, 1.55, 1.0, 2.2, .55, lambda p: A3(p[0] * .04, .9, -.8), lambda p: f(p) * 1.25, 3))
    T.append(seme(o, nez_, 1.25, .66, 1.25, .26, lambda p: A3(0, 1, .25), lambda p: f(p) * 1.25, 4))
    K, E = [], []
    g = np.random.default_rng(69)
    for s in (1, -1):
        T += oeil65(e(s * 5.35, -5.3, 1.45), (s * .74, -.66, .05), 1.75, "iris", .40, .42, (22, -26, 12, BRUN * .9), .78)
        # Cornes : deux grandes, trois moyennes derriere la joue
        T.append(pointe([e(s * 4.0, 3.0, 6.0), e(s * 6.4, 8.6, 10.6), e(s * 9.2, 16.0, 12.8), e(s * 11.4, 23.0, 11.6), e(s * 12.0, 28.4, 8.0)], 2.7, .08, "corne", 22, 9, None, [1, 1.0, .82, .55, .04], 26))
        for q, r in ((.14, 2.75), (.30, 2.62)):
            X = spline(np.array([e(s * 4.0, 3.0, 6.0), e(s * 6.4, 8.6, 10.6), e(s * 9.2, 16.0, 12.8), e(s * 11.4, 23.0, 11.6), e(s * 12.0, 28.4, 8.0)]), 50)
            i = int(q * 49)
            d = unit(X[i + 1] - X[i])
            T.append(net(tube([X[i] - d * .9, X[i] - d * .5, X[i] + d * .5, X[i] + d * .9], [r * .98, r * 1.14, r * 1.14, r * .98], 12, M["or_"]), 24))
        for a, b, c, r in (((7.2, 4.6, 3.6), (10.6, 9.4, 5.4), (13.2, 15.0, 4.6), 1.75), ((7.8, 4.8, -.6), (11.4, 8.8, -.6), (13.8, 13.0, -2.2), 1.55), ((7.6, 4.0, -4.6), (10.4, 7.0, -6.4), (12.0, 9.8, -9.2), 1.30), ((1.9, 5.6, 7.6), (2.9, 11.4, 9.4), (3.4, 16.4, 8.6), 1.35)):
            T.append(pointe([e(s * a[0], *a[1:]), e(s * b[0], *b[1:]), e(s * c[0], *c[1:])], r, .06, "corne", 11, 7, None, [1, .82, .05], 24))
        # Visiere et machoire herissees
        for i in range(7):
            t = i / 6
            p = np.array(e(s * np.interp(t, [0, .5, 1], [3.6, 6.9, 9.2]), np.interp(t, [0, .5, 1], [-8.6, -4.4, 2.2]), np.interp(t, [0, .5, 1], [3.6, 5.6, 5.9])))
            K.append((p, A3(s * (.35 + .4 * t), -.25 + .7 * t, .95), .78, 1.5 + 1.5 * t, ROUILLE, SABLE * 1.2))
        for i in range(9):
            t = i / 8
            p = np.array(e(s * np.interp(t, [0, .6, 1], [2.1, 5.2, 7.6]), np.interp(t, [0, .6, 1], [-16.4, -5.6, 2.6]), np.interp(t, [0, .6, 1], [-9.4, -9.8, -7.8])))
            K.append((p, A3(s * .55, .55, -.75), .70, 1.3 + 1.7 * t, SABLE, CREME * 1.1))
        for i in range(8):                                                         # crocs
            t = i / 7
            p = np.array(e(s * np.interp(t, [0, .3, 1], [1.2, 3.0, 5.2]), np.interp(t, [0, .3, 1], [-19.4, -16.2, -6.6]), np.interp(t, [0, 1], [-6.3, -6.1])))
            E.append((p, A3(s * .10, 0, -1), .34, 1.5 if i in (1, 3) else .95, CREME * 1.1, CREME * 1.25))
        # Bijoux : anneau de narine, chainette jusqu'a la corne, clous de pommette
        a_ = e(s * 2.9, -18.7, -4.4)
        T.append(anneau_(a_, unit(A3(s * .6, .6, 0)), (0, 0, 1), 1.15, .24, "or_", 13, 5))
        if s > 0:
            T += chaine_([a_, e(6.4, -13.0, -6.2), e(8.6, -5.0, -5.4), e(9.6, 1.4, -2.2), e(9.2, 5.6, .2)], .62, "or_", .62, 4, 8)
        for i, (x, y, z) in enumerate(((6.6, -3.4, -1.8), (7.5, -1.2, -1.4), (8.2, 1.0, -.9))):
            T.append(net(H.blob(e(s * x, y, z), (.62, .62, .62), "or_", sub=1), 20))
        for i in range(3):                                                         # ouies de braise
            T.append(net(tube([e(s * (6.8 - .5 * i), 5.6 - 1.2 * i, -7.2 - 1.9 * i), e(s * (7.2 - .5 * i), 3.4 - 1.4 * i, -8.4 - 1.9 * i), e(s * (6.2 - .5 * i), .8 - 1.4 * i, -9.0 - 1.9 * i)], [.10, .52, .08], 5, M["braise"]), 0))
    # Chanfrein : plaque d'or gravee et pierre bleue
    G = np.array([[np.array(e(x * np.interp(t, [0, .35, 1], [2.6, 2.0, .35]), -6.0 - 11.0 * t, 5.35 - 6.1 * t - .55 * x * x)) for x in np.linspace(-1, 1, 7)] for t in np.linspace(0, 1, 8)])
    T.append(coque(G, "or_", None, e(0, -10, -20), .5, .3, .1, .1, -.6, 6, 7, False, (0, 0, 0, 0), True, angle=22))
    T += [net(q, 22) for q in cabochon(e(0, -7.6, 5.0), 1.25, 1.7, "braise", "or_", (0, -.45, 1), .9, 14, .45)]
    T += [piquants_(K), piquants_(E)]
    # Crete du crane
    for i in range(5):
        p = A3(0, -2.6 + 3.1 * i, 7.0 + .5 * i - .14 * i * i)
        l = (3.2, 5.0, 6.4, 7.0, 6.4)[i]
        T.append(pointe([e(*(p - (0, 0, 1.0))), e(*(p + (0, l * .30, l * .60))), e(*(p + (0, l * .95, l * .95)))], 1.7, .06, "cornec" if i % 2 else "corne", 7, 6, ((1, 0, 0), .34), [1, .80, .05], 22))
    T = [tag(q, "head") for q in T]
    log("tete")
    return v, T


# ------------------------------------------------------------------ Gants-griffes
def gants_(o, k, c_="lr"):
    """Gant de cuir, dos de main et phalanges de bronze, quatre longues griffes courbes, avant-bras en lames ; braise dans les rainures."""
    d, f, l = repere(k.c, k.b)
    out = lambda q, t: k.membre(q, t, c_)
    J = {n: [A3(*j(n + "_0%d" % i, 1)) for i in (1, 2, 3)] for n in ("thumb", "index", "middle", "ring", "pinky")}
    paume = unit(np.cross(J["index"][0] - J["pinky"][0], J["middle"][0] - k.c))
    c0 = np.mean([J[n][0] for n in ("index", "middle", "ring", "pinky")], 0)
    ext = paume if paume @ (c0 - A3(0, 0, c0[2])) > 0 else -paume                    # vers le dos de la main
    av = unit(c0 - k.c)
    e = unit(np.cross(av, ext))
    # Dos de la main : ecu de bronze a carene
    c = (k.c + c0) / 2 + ext * 2.5
    G = np.array([[c + av * (x * 5.0) + e * (y * np.interp(x, [-1, 0, 1], [2.9, 4.0, 4.6])) + ext * (.9 - 1.3 * y * y + .35 * x) for y in np.linspace(-1, 1, 7)] for x in np.linspace(-1, 1, 7)])
    out(coque(G, "bronze", "or_", tuple(c - ext * 20), .8, .55, .2, .15, -.5, 6, 6, False, (1, 1, 1, 1), angle=22), "hand_l")
    out(net(tube([c - av * 4.0 + ext * 1.7, c + ext * 2.1, c + av * 4.4 + ext * 1.9], [.30, .62, .20], 5, M["braise"]), 0), "hand_l")
    for i, n in enumerate(("index", "middle", "ring", "pinky", "thumb")):
        A = J[n]
        s = 1.0 if n != "pinky" else .86
        for a, b in ((A[0], A[1]), (A[1], A[2])):
            u = unit(b - a)
            q = unit(ext - u * (ext @ u))
            L_ = np.linalg.norm(b - a)
            out(poutre([a + u * .3 + q * .9, (a + b) / 2 + q * 1.2, b - u * .2 + q * .9], [1.05 * s, 1.2 * s, 1.0 * s], [.45, .62, .45], "bronze2" if a is A[0] else "bronze", tuple(q), 4, 8, 4, 22), "hand_l")
        u = unit(A[2] - A[1])
        q = unit(ext - u * (ext @ u))
        p = A[2]
        l_ = 15.0 * s if n != "thumb" else 10.0
        K = [p - u * 1.0 + q * .5, p + u * 1.6 + q * .9, p + u * (l_ * .55) + q * .7, p + u * l_ - q * (l_ * .24)]
        out(pointe(K, 1.42 * s, .04, "bronze", 14, 8, (tuple(e), .62), [1, 1.05, .66, .03], 22), "hand_l")
        out(net(tube([K[1] + q * .95, K[2] + q * .62, K[3] * .72 + K[2] * .28 + q * .40], [.34, .24, .04], 4, M["braise2"]), 0), "hand_l")
        out(net(tube([p - u * .6, p + u * .6], [1.55 * s, 1.55 * s], 9, M["or_"]), 22), "hand_l")
    # Avant-bras : manchette de cuir, trois lames, aileron
    TH = np.linspace(-PI, PI, 28, endpoint=False)[None]
    t = np.linspace(0, 1, 7)[:, None]
    G = enroule(k.vb, k.A, k.c, k.b, TH, .02 + .74 * t, .8 + .9 * t ** 2, 18, 1.0, True)
    out(coque(G, "cuir_", "or_", tuple((k.c + k.b) / 2), .7, .7, .25, .2, -.3, 26, 6, True, (1, 1, 0, 0), True, angle=24), "lowerarm_l")
    lames_bras(k, "bronze", "or_", .10, .84, 3, 1.9, 2.0, bord=.55, pt=2.2)
    dir_ = unit(A3(.62, .62, .48) - d * (A3(.62, .62, .48) @ d))
    for i, (x, h) in enumerate(((.30, 4.8), (.52, 6.4), (.74, 7.6))):                 # ailerons tournes vers le coude
        p = k.c + (k.b - k.c) * x + dir_ * 6.2
        out(pointe([p - dir_ * 1.4, p + dir_ * h * .55 + d * h * .30, p + dir_ * h * .80 + d * h * 1.05], 1.75, .05, "bronze", 8, 6, (tuple(np.cross(d, dir_)), .36), [1, .72, .04], 22), "lowerarm_l")


def griffes_seules():
    """Pour les voir sans le corps."""
    L = []
    k = Chair(L, "homme", {"hand": 1.05, "fore": 1.08}, poing=False)
    gants_(L, k, "l")
    return L


# ------------------------------------------------------------------ Corps
def champion69():
    reset()
    rig("Manny")
    matieres_()
    bd.PLANS.clear()
    bd.PLANS.update(bronze=11.0, cuir_=9.0)
    o = []
    k = Chair(o, "homme", {"chest": 1.05, "clav": 1.10, "spine": .98, "pelvis": .96, "neck": 1.28, "upper": 1.10, "fore": 1.10, "mi": 1.04, "hand": 1.05, "thigh": 1.06, "shin": 1.02}, poing=False)
    carrure(k, 3.0, 1.06)
    v, T = tete_lezard()
    tv, D = k.vt, k.T
    av = lambda P, e=1.6: tv.onto(D, P, (0, -1, 0), e)
    dos = lambda P, e=1.6: tv.onto(D, P, (0, 1, 0), e)
    membre_ = lambda p: melange(robe(p), ROUILLE * .9, (sstep(-.2, .5, fbm(p / 7.0, 3, 8)) * .6))
    o.append(peau_l(k, TRONC + TETE, lambda p: (p[:, 2] < E0[2] - 5) & (p[:, 2] > 90) & ((p[:, 2] < 153) | (np.abs(p[:, 0]) < 12)), .34, "auto", gonfle=.1))
    zv = lambda P: np.interp(P[:, 2], [96, 100, 116, 132, 146, 150], [8, 8.6, 9.6, 10.4, 7.0, 5.0])
    o.append(tag(seme(o[-1], lambda P, N: (P[:, 1] < 4.0) & (np.abs(P[:, 0]) > zv(P)) & (P[:, 2] > 100) & (P[:, 2] < 149) & (np.abs(P[:, 0]) < 21), 2.35, 1.30, 2.7, .42, lambda p: A3(p[0] * .02, 0, -1), lambda p: robe(p) * 1.12, 5), "auto"))
    o.append(tag(seme(o[0], lambda P, N: (P[:, 2] > 147.5) & (np.abs(P[:, 0]) < 13), 1.75, 1.15, 2.5, .55, lambda p: A3(0, .15, -1), lambda p: robe(p) * 1.12, 6), "auto"))
    o.append(peau_l(k, BRAS + AVANT, None, .36, "auto", membre_, nom="bras"))
    o.append(peau_l(k, CUISSE + TIBIA, lambda p: p[:, 2] > 7, .30, "auto", membre_, nom="jambes"))
    for c_, t in ((1, "hand_l"), (-1, "hand_r")):
        o.append(peau_l(k, MAIN, lambda p, c_=c_: p[:, 0] * c_ > 0, .40, t, lambda p: np.tile(CUIRG, (len(p), 1)), .35, "main"))
    relief_(o, k, tv, D)
    ventre_(o, k, tv, D)
    queue_(o)
    harnachement(o, k, tv, D, av, dos)
    pagne_(o, k, tv, D, av)
    gants_(o, k)
    jambes(o, k)
    log("corps")
    return o, T


CUIRG = A3(.150, .060, .034)


def relief_(o, k, tv, D):
    """Ecailles carenees du dos, des epaules, des cuisses ; frange de piquants sur les flancs ; crete et braise le long du dos."""
    g = np.random.default_rng(7)
    K, Q = [], []

    def coul():
        c = (ROUILLE, SABLE * .9, ROUILLE * 1.35, BRUN * 1.8)[g.choice(4, p=(.42, .28, .20, .10))]
        return c * g.uniform(.8, 1.2)
    for i, z in enumerate(np.arange(149, 97, -3.3)):                                # dos
        for j_ in range(19):
            a = PI + (j_ - 9 + .5 * (i % 2)) * .165
            p = enroule(tv, D, (0, -1, 70), (0, -1, 170), np.array([[a]]), np.array([[(z - 70) / 100]]), .05, 34, 0)[0, 0]
            m_ = 1.25 - .5 * abs(j_ - 9) / 9
            K.append((p, A3(math.sin(a), -math.cos(a), .12), (0, 0, -1), 1.55 * m_, 3.6 * m_, .95 * m_, coul()))
    o.append(tag(ecus_(K), "auto"))
    for V_, F, a, b, T_, n, m, w, t, garde in ((k.vb, k.A, k.b, k.a, (.02, .98), 10, 12, 1.25, "upperarm_l", 1.9), (k.vj, k.L, k.g, k.h, (.06, .92), 11, 15, 1.45, "thigh_l", 2.0), (k.vj, k.L, k.p, k.g, (.66, .98), 5, 13, 1.2, "calf_l", 1.9)):
        K = []
        d, f, l = repere(a, b)
        for i in range(n):
            x = T_[0] + (T_[1] - T_[0]) * i / (n - 1)
            for j_ in range(m):
                th = (j_ + .5 * (i % 2)) * TAU / m
                p = enroule(V_, F, a, b, np.array([[th]]), np.array([[x]]), .05, 20, 0)[0, 0]
                nn = f * math.cos(th) + l * math.sin(th)
                if nn @ A3(.80, .45, .15) < -.35:                                    # face interieure lisse
                    continue
                h = 1 + .25 * (nn @ A3(.7, .6, 0))
                K.append((p, nn, -d, w * h, 3.0 * h, .75 * h, coul()))
        k.membre(ecus_(K), t)
    for z in np.arange(140, 104, -3.4):                                            # frange des flancs
        for s in (1, -1):
            a = s * 1.72
            p = enroule(tv, D, (0, -1, 70), (0, -1, 170), np.array([[a]]), np.array([[(z - 70) / 100]]), -.3, 34, 0)[0, 0]
            Q.append((p, A3(s, .35, -.35), .95, g.uniform(2.6, 3.8), SABLE, CREME * 1.1))
    o.append(tag(piquants_(Q), "auto"))
    # Crete du dos et ligne de braise
    Z = np.linspace(153, 100, 13)
    P = tv.onto(D, [(0, 0, z) for z in Z], (0, 1, 0), .3)
    o.append(tag(net(tube(spline(P, 40) + (0, .35, 0), .62 + .22 * np.sin(np.arange(40) * 1.9), 5, M["braise"]), 0), "auto"))
    for i, (z, p) in enumerate(zip(Z, P)):
        h = 7.6 * math.sin(.55 + 2.0 * i / 12) ** .8
        o.append(tag(pointe([p - (0, 1.0, -1.2), p + (0, h * .62, .4), p + (0, h, -h * .62)], 1.9, .06, "cornec" if i % 3 == 1 else "corne", 7, 6, ((1, 0, 0), .32), [1, .78, .05], 22), "chest" if z > 122 else "belly"))


def ventre_(o, k, tv, D):
    """Plaques claires du ventre, larges et basses ; filets de braise entre celles de la poitrine."""
    for i, z in enumerate(np.arange(146.0, 99.0, -4.2)):
        w = float(np.interp(z, [100, 116, 132, 146], [.52, .56, .60, .36]))
        q, G = tronc(k, D, -w, w, z, lambda a, z=z, w=w: z - 4.9 - .9 * np.cos(a / w * PI / 2), "ventre", None, np.linspace(.25, 1.0, 4)[:, None], 0, 11, 4, (0, 0, 0, 0), .4, .55, None, "auto")
        o.append(q)
        if 2 <= i <= 5:
            P = [bil(G, np.array([[u]]), np.array([[1.0]]))[0, 0] + (0, .10, -.10) for u in np.linspace(.04, .96, 11)]
            o.append(tag(net(tube(P, .30 * np.sin(np.linspace(.2, PI - .2, 11)), 4, M["braise"]), 0), "auto"))


def queue_(o):
    """Longue queue qui s'enroule vers la gauche : ecailles, epines, deux anneaux d'or."""
    P = np.array([(0, 7.0, 100), (.5, 16.0, 92), (2.5, 27.0, 74), (8.0, 38.0, 50), (17.0, 44.0, 28), (29.0, 41.0, 14), (39.0, 31.0, 11.5), (44.0, 20.0, 14.5)], float)
    n = 44
    S = spline(P, n)
    s = np.linspace(0, 1, n)
    R = np.interp(s, [0, .10, .30, .60, .85, 1], [8.0, 7.2, 5.4, 3.6, 1.9, .35])
    q = tube(S, R, 11, M["peaul"])
    T_ = unit(np.gradient(S, axis=0))
    haut = unit(A3(0, .25, 1) - T_ * (T_ @ A3(0, .25, 1))[:, None])
    V = getV(q)
    i = np.argmin(((V[:, None] - S[None]) ** 2).sum(-1), 1)
    X = V - S[i]
    up = (X * haut[i]).sum(1) / np.maximum(R[i], .1)
    c = melange(np.tile(CREME * .95, (len(V), 1)), ROUILLE, sstep(-.45, .25, up))
    c = melange(c, BRUN, sstep(.2, .6, np.sin(s[i] * 46)) * sstep(-.3, .3, up) * .8)
    set_col(q, "peint", np.concatenate([np.clip(c, 0, 1), np.zeros((len(V), 1))], 1).astype(np.float32))
    cote = np.cross(T_, haut)
    a = np.arctan2((X * cote[i]).sum(1), (X * haut[i]).sum(1))
    at = q.data.attributes.new("uvm", "FLOAT_VECTOR", "POINT")
    at.data.foreach_set("vector", np.stack([(a + PI) * 6 + 3, s[i] * 120, 0 * a], 1).astype(np.float32).ravel())
    o.append(tag(net(q, 30), "pelvis"))
    g = np.random.default_rng(3)
    K, Q = [], []
    for x in range(2, n - 3):
        for j_ in range(7):
            th = (j_ - 3 + .5 * (x % 2)) * .40
            nn = haut[x] * math.cos(th) + cote[x] * math.sin(th)
            w = max(.5, R[x] * .24)
            K.append((S[x] + nn * R[x] * .97, nn, T_[x], w, w * 2.7, w * .7, (ROUILLE, SABLE, BRUN * 1.8)[g.choice(3, p=(.5, .35, .15))] * g.uniform(.8, 1.2)))
        for s_ in (1, -1):
            if x % 2:
                nn = unit(cote[x] * s_ + haut[x] * -.1)
                Q.append((S[x] + nn * R[x] * .92, unit(nn + T_[x] * .8), max(.3, R[x] * .16), max(1.0, R[x] * .55), SABLE, CREME * 1.1))
    o += [tag(ecus_(K), "pelvis"), tag(piquants_(Q), "pelvis")]
    for x in range(2, n - 4, 2):
        h = 1.6 + R[x] * .72
        o.append(tag(pointe([S[x] + haut[x] * R[x] * .8, S[x] + haut[x] * (R[x] + h * .6) + T_[x] * h * .45, S[x] + haut[x] * (R[x] + h * .85) + T_[x] * h * 1.25], .5 + R[x] * .17, .05, "corne", 5, 5, (tuple(cote[x]), .36), [1, .75, .05], 22), "pelvis"))
    for x in (17, 31):
        d = T_[x]
        o.append(tag(net(tube([S[x] - d * 1.5, S[x] - d * 1.0, S[x] + d * 1.0, S[x] + d * 1.5], [R[x] * 1.10, R[x] * 1.24, R[x] * 1.22, R[x] * 1.06], 14, M["or_"]), 24), "pelvis"))


def harnachement(o, k, tv, D, av, dos):
    """Echarpe bleu nuit en travers du torse, collier de plaques d'or, epauliere de bronze a gauche, bracelets."""
    P = np.concatenate([av([(16.0, 0, 97.5), (13.6, 0, 103.5), (6.0, 0, 114), (-3.0, 0, 127), (-10.0, 0, 139)], 3.0), [(-13.8, -5.6, 150.6), (-14.0, 3.0, 153.6)], dos([(-11.6, 0, 144), (-4.0, 0, 131), (6.0, 0, 117), (13.6, 0, 104.5), (15.5, 0, 98)], 3.7)])
    for dx, w_, m_ in ((0, 4.6, "nuit_"), (0, 1.5, "nuit2")):
        q = ruban(P + (0, 0, 0) if w_ > 2 else P + unit(P * (1, 1, 0)) * .9 + (1.6, 0, 1.2), w_, m_, "or_" if w_ > 2 else None, (.75, 0, .66), "auto", 0, .7, .4, 54, [.8, .9, .9, .85, .9, 1.0, 1, 1, .9, .85, .9, .9, .8], dehors=(0, 0, 128))
        o.append(q)
    p = av([(-3.6, 0, 128.0)], 4.6)[0]
    o += tags([net(q, 22) for q in cabochon(tuple(p), 2.6, 2.6, "braise", "or_", (-.2, -1, .1), 1.5, 16, .9)], "chest")
    for i in range(6):
        a = i * TAU / 6 + .5
        o.append(tag(net(pointe([p + A3(math.cos(a) * 3.0, -.1, math.sin(a) * 3.0), p + A3(math.cos(a) * 5.6, .3, math.sin(a) * 5.6)], .9, .06, "or_", 3, 4), 16), "chest"))
    # Collier : deux rangs de plaques au ras du cou
    for rg, (n, z0, r, l) in enumerate(((13, 146.0, 13.6, 6.4), (12, 150.2, 11.0, 5.0))):
        for i in range(n):
            a = (i + .5 - n / 2) * .205
            d = A3(math.sin(a), -math.cos(a), 0)
            z = z0 + 5.2 * (1 - math.cos(a * 1.05))
            c = A3(0, .5, z) + d * (r + 1.0 * abs(a))
            q = poutre([c + (0, 0, l * .45), c + d * 1.0, c + d * 1.5 - (0, 0, l * .55)], [1.05, 1.35, .75 if i % 2 else .2], [.34], "or_" if (i + rg) % 3 else "bronze", tuple(d), 4, 8, 4, 22)
            o.append(tag(q, "chest"))
            if rg == 0 and i % 3 == 0:
                o.append(tag(net(H.blob(tuple(c + d * 1.7), (.62, .5, .62), "braise", sub=1), 0), "chest"))
    # Epauliere gauche : trois lames, epines ; bracelets d'or a droite
    f_, S, nn_ = epauliere_(k, "l", 3, 6.0, "bronze", "or_", "bronze2", 1.10, 7.8, -7.0, 2.4, 1.14, 1.0, .9, fil=(.6, .25))
    for i in range(3):
        for u_, h in ((.22, 3.4), (.5, 5.6), (.78, 3.4)):
            p = f_(u_, -7.0 + i * 6.0 + 3.6, 1.4)
            d = unit(p - (S - nn_ * 6))
            k.membre(pointe([p - d * .6, p + d * h * .6 + (0, .2, .1), p + d * h + (0, 1.0, -.4)], 1.05, .05, "cornec", 6, 6, None, [1, .7, .04], 24), "pad_l", "l")
    for t in (.34, .46, .70):
        anneau_membre(k, k.vb, k.A, k.b, k.a, t, 1.1 if t < .6 else 1.7, 1.5, "or_" if t != .46 else "bronze", None, .8, .3, "upperarm_l", "r", 22)
    # Etui a histoires dans le dos : rouleaux et courroie
    c, u = A3(-15.0, 13.8, 97.0), unit(A3(-.55, .25, .80))
    w = unit(np.cross(u, (0, 1, 0)))
    o += tags([net(tube([c - u * 9.4, c - u * 9.0, c + u * 8.0, c + u * 8.4], [3.0, 3.7, 3.7, 3.4], 11, M["cuir_"]), 24), net(tube([c - u * 10.0, c - u * 9.6, c - u * 7.4, c - u * 7.0], [2.4, 4.0, 4.1, 3.6], 11, M["or_"]), 22), net(tube([c + u * 5.6, c + u * 6.0, c + u * 8.4, c + u * 8.9], [3.7, 4.2, 4.2, 3.4], 11, M["or_"]), 22)], "pelvis")
    for i, (x, y, h) in enumerate(((1.2, .7, 5.4), (-1.3, .5, 4.0), (.1, -1.4, 6.6))):
        q = c + u * 8.0 + w * x + np.cross(u, w) * y
        o += tags([net(tube([q, q + u * h], [1.15, 1.15], 8, M["parch"]), 24), anneau_(q + u * (h - 1.8), w, np.cross(u, w), 1.2, .24, "nuit_", 11, 4)], "pelvis")


def pagne_(o, k, tv, D, av):
    """Pagne d'armure : lames de bronze et de cuir sur les hanches, longs pans bleu nuit devant et derriere, ceinture a pierre de braise."""
    ond = lambda P: .30 * np.clip((98 - P[:, 2]) / 55, 0, 1) ** 1.4
    dh = dechire(18, 6, (.2, 1.6), 0)

    def dev(u, w):
        x = u * 2 - 1
        return x * (9.4 + 1.8 * w), -(14.6 + 7.4 * w ** 1.2 + 1.4 * (1 - x * x)) - .8 + .8 * pli(x * 7) * w, 98 - (56 - 8.0 * np.abs(x) ** 1.6 * w) * w
    o.append(fixe(pan(dev, "nuit_", "or_", 20, 17, .5, 1.0, (0, 0, 80), "skirt", ond, (0, 1, 1, 1), "nuit2", (.8, .3), 14, 16)))
    for s in (1, -1):                                                              # derriere : deux pans, la queue passe entre
        def der(u, w, s=s):
            a = PI - s * (.30 + .06 * w + .92 * u)
            r = np.interp(w, [0, .3, 1], [15.4, 18.6, 26.6]) + 1.1 * pli(a * 9) * w
            return np.sin(a) * r, -1.0 - np.cos(a) * r * .88, 98 - (47 - 9.0 * (1 - u) - dh(np.clip(u, 0, 1))) * w
        o.append(fixe(pan(der, "nuit_", "or_", 18, 17, .5, .9, (0, -1, 80), "skirt", ond, (0, 1, 1, 1), "nuit2", (.8, .3), 14, 14)))
    for rg, (z0, h_, r0, m_, tr) in enumerate(((94.0, 25.0, 15.8, "cuir_", "cuirn"), (96.0, 18.0, 17.0, "bronze", "or_"), (98.0, 10.5, 18.0, "bronze2", "or_"))):
        n = 5
        for s in (1, -1):
            for i in range(n):
                a = s * (.72 + (i + .5 * (rg % 2)) * .37)
                if a * s > 2.5:
                    continue

                def ec(u, w, a=a, z0=z0, h_=h_, r0=r0):
                    x = u * 2 - 1
                    b = a + x * .225 * np.interp(w, [0, .5, .82, 1], [.92, 1.0, .84, .10])
                    r = r0 + 5.6 * w + .9 * (1 - x * x)
                    return np.sin(b) * r, -1.0 - np.cos(b) * r * .86, z0 - h_ * w
                o.append(ecaille(ec, m_, tr, (0, -1, 80), 4, 5, t="skirt", wave=ond))
    q, G = tronc(k, D, -PI, PI, 101.5, 95.0, "cuirn", "or_", 2.3, 0, 41, 4, (1, 1, 0, 0), .6, 1.1, None, "pelvis")
    o.append(q)
    p = av([(0, 0, 98.2)], 3.9)[0]
    G = np.array([[p + A3(x * 6.4 * np.interp(abs(t), [0, 1], [1, .55]), -1.2 + 1.6 * x * x, t * 4.4) for x in np.linspace(-1, 1, 9)] for t in np.linspace(1, -1, 6)])
    o.append(tag(coque(G, "or_", "bronze2", (0, 0, 98), .8, .5, .2, .15, -.5, 8, 5, False, (1, 1, 1, 1), angle=22), "pelvis"))
    o += tags([net(q, 22) for q in cabochon(tuple(p + (0, -1.5, 0)), 2.5, 1.9, "braise", "or_", (0, -1, 0), 1.4, 14, .6)], "pelvis")
    for x in (-15.4, -11.2, 11.2, 15.4):
        c = av([(x, 0, 98.2)], 3.6)[0]
        o.append(tag(net(H.blob(tuple(c), (1.1, .8, 1.1), "or_", sub=2), 22), "pelvis"))
    for i in range(3):                                                             # breloques d'or sur la cuisse droite
        P = []
        for w in np.linspace(0, 1, 7):                                             # chainettes posees sur les lames
            a, z = -(.52 + .05 * i + (.92 + .08 * i) * w), 96.5 - (8.0 + 3.6 * i) * math.sin(w * PI) ** .8
            r = 18.6 + 6.0 * (98 - z) / 18 + .5 * i
            P.append(A3(math.sin(a) * r, -1.0 - math.cos(a) * r * .88, z))
        o.append(tag(net(tube(spline(np.array(P), 16), .34, 5, M["or_"]), 26), "pelvis"))


def jambes(o, k):
    """Genouilleres et chevillieres de bronze, bandes bleu nuit, pieds a trois griffes."""
    F = k.L
    for q in bandage(k.vj, F, k.p, k.g, .16, .56, 7, 2.0, "nuit_", .5, 4):
        k.membre(q, "calf_l")
    for q in bandage(k.vj, F, k.p, k.g, .02, .12, 2, 1.7, "lin", .5, 6):
        k.membre(q, "calf_l")
    for t, m_ in ((.135, "or_"), (.60, "or_")):
        anneau_membre(k, k.vj, F, k.p, k.g, t, 1.3, 1.5, m_, None, .9, .3, "calf_l", "lr", 26)
    c = k.vj.onto(F, [(k.g[0] + .2, 0, k.g[2] + .6)], (0, -1, 0), 1.7)[0]                                                     # genouillere en feuille, une corne au milieu
    G = np.array([[c + A3(x * 5.4 * np.interp(t, [0, .3, .7, 1], [.25, 1, .85, .15]), 3.4 * x * x - .8 * math.sin(t * PI), 8.0 - 17.5 * t) for x in np.linspace(-1, 1, 7)] for t in np.linspace(0, 1, 8)])
    k.membre(coque(G, "bronze", "or_", tuple(k.g + (0, 12, 0)), .8, .55, .2, .15, -.5, 6, 7, False, (1, 1, 1, 1), angle=22), "calf_l")
    k.membre(pointe([c + (0, -.4, 1.0), c + (0, -3.4, 2.0), c + (0, -5.0, 4.6)], 1.3, .05, "cornec", 7, 6, None, [1, .75, .04], 24), "calf_l")
    anneau_membre(k, k.vj, F, k.p, k.g, .93, 1.2, 1.0, "cuirn", None, .6, .3, "calf_l", "lr", 26)
    a = k.p
    v = Vol((a[0] - 11, -27, -.5), (a[0] + 12, 13, 20), .33)
    w = v.new()
    w.add(limb([a + A3(0, .4, 6), (a[0], a[1] - .6, 6.6), (a[0] + .4, -5.0, 4.8), (a[0] + .6, -10.0, 3.6)], [4.6, 4.8, 4.6, 4.0]))
    G_ = []
    for dx in (-3.6, .5, 4.4):
        L_ = 1.0 if dx == .5 else .86
        w.add(limb([(a[0] + dx * .5, -9.0, 3.2), (a[0] + dx, -10 - 6.0 * L_, 3.5), (a[0] + dx * 1.18, -10 - 10.5 * L_, 1.9)], [2.5, 2.0, 1.45]), .9)
        q = A3(a[0] + dx * 1.18, -10 - 10.5 * L_, 2.1)
        G_.append(pointe([q + (0, .6, .5), q + (dx * .04, -2.4, 1.0), q + (dx * .08, -5.6, -1.7)], 1.35, .05, "corne", 9, 7, None, [1, .85, .04], 24))
    w.add(limb([(a[0], a[1] + 2.0, 3.4), (a[0], a[1] + 6.4, 2.0)], [2.8, 1.5]), 1.0)
    G_.append(pointe([(a[0], a[1] + 5.8, 2.4), (a[0], a[1] + 8.4, 2.4), (a[0], a[1] + 10.4, .5)], 1.2, .05, "corne", 7, 6, None, [1, .8, .04], 24))
    D = np.maximum(w.D, .05 - v.Z).astype(np.float32)
    q = tailler(v.mesh(D, M["peaul"], 2300), 2.2, .6, 18, 3)
    P = getV(q)
    n = fbm(P / 4.0, 3, 5)
    c_ = melange(np.tile(ROUILLE * 1.05, (len(P), 1)), SABLE, sstep(3.6, 1.4, P[:, 2] + n * 2))
    c_ = melange(c_, BRUN, sstep(.25, .75, np.sin(P[:, 1] * 1.0 + n * 3)) * .6)
    set_col(q, "peint", np.concatenate([np.clip(c_, 0, 1), np.zeros((len(P), 1))], 1).astype(np.float32))
    k.membre(net(repere_etoffe(q, (float(a[0]), -6.0), 6.0), 26), "foot_l")
    for q in G_:
        k.membre(q, "foot_l")


def arme_seule():
    return griffes_seules()


if __name__ == "__main__":
    recule(1.10, 4)
    principal2(globals())
