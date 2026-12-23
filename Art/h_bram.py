"""Bram, le Cantinier : cuisinier de trois armees, barbe noire, tablier tache, marmite cabossee sur le dos comme une carapace, sac de pains, cartouchiere de piments, enorme poele de fonte (voir CHAMPIONS_60.md, 82).

Lancer : pool.ps1 'h_bram:croquis82' | 'h_bram:champion82' | 'h_bram:arme82'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from lot80 import *

brancher(sys.modules[__name__])
SQUELETTE = "Manny"
TEINT = (.560, .335, .225)
NOIR, GRIS = A3(.040, .032, .034), A3(.250, .228, .222)


# ------------------------------------------------------------------ Matieres
def matieres_():
    tissage("lin_", 256, 14)
    taches()
    taches("sauce", 11, f=3, lo=.62, hi=.95)
    veines()
    carreaux()
    rayures("raies", ((.25, .09), (.75, .04)), 0)
    rayures("liteau", ((.12, .05), (.24, .025), (.80, .02)), 0)
    dessin("cantine", [([(-.62, -.62), (.0, .0), (.40, .40)], [.075, .065, .075], 1), ([(.62, -.62), (.0, .0), (-.36, .36)], [.075, .065, .07], 1)] + [([(-.36 + d, .36 + d), (-.56 + d, .56 + d), (-.70 + d, .70 + d)], [.04, .038, .02], 1) for d in (-.12, -.04, .04, .12)] + [([(-.50, .26), (-.36, .36), (-.24, .50)], [.05, .06, .05], 1)] + [([(math.cos(a) * .92, math.sin(a) * .92), (math.cos(a + .28) * .95, math.sin(a + .28) * .95), (math.cos(a + .56) * .92, math.sin(a + .56) * .92)], [.04, .075, .02], 1) for a in np.arange(-1.2, 4.2, .60)],
           plein=[([(.52 + .20 * math.cos(a), .52 + .20 * math.sin(a)) for a in np.linspace(0, TAU, 18)[:-1]], 1)])
    mats3(veste=S_((.500, .062, .026)), veste2=S_((.230, .028, .018)), creme=S_((.660, .560, .400)), tablier=S_((.690, .600, .450)), torchon=S_((.640, .580, .480)), panta=S_((.135, .128, .125)), panta2=S_((.250, .215, .180)), guetre=S_((.330, .262, .165)), sac=S_((.360, .270, .150)),
          fil=S_((.880, .780, .580)), filr=S_((.620, .070, .028)), corde=S_((.480, .350, .190)), cuirb=CUIR_((.215, .100, .044)), cuirn=CUIR_((.088, .050, .036)), laiton=LAITON_((.640, .390, .110)),
          croute=((.560, .270, .075), dict(rough=.55, edge=1.7, scale=.06, ao=6, bump=.16, cavity=.9)), mie=((.860, .660, .380), dict(rough=.7, edge=1.2, scale=.06, ao=4)), ail=((.780, .690, .600), dict(rough=.45, edge=1.4, scale=.06, ao=5)), queue=((.130, .220, .050), dict(rough=.5, edge=1.4, scale=.06, ao=4)), piment=((.560, .018, .006), dict(rough=.40, edge=1.15, scale=.06, ao=5, bump=.04, cavity=.8)), piment2=((.800, .200, .012), dict(rough=.40, edge=1.15, scale=.06, ao=5)),
          bois_=((.300, .160, .075), dict(rough=.5, edge=1.8, scale=.06, ao=7, bump=.16, cavity=.95)), blanc_=((.880, .820, .700), dict(rough=.4, edge=1.2, scale=.06, ao=4)), jaune=GLOW_((1.0, .46, .04)), braise=GLOW_((1.0, .16, .02)), braise2=GLOW_((1.0, .46, .10)))
    acier_("fonte", (.070, .068, .078), rough=.46, lo=.5, hi=2.4, edge=2.8, bump=.16, scale=.05)
    acier_("fonte2", (.120, .112, .120), rough=.38, lo=.5, hi=2.2, edge=2.4, bump=.10, scale=.05)
    acier_("etain", (.300, .295, .300), rough=.34, lo=.5, hi=1.9, edge=2.2, bump=.10, scale=.05)
    acier_("rouille", (.250, .092, .036), .55, .55, lo=.45, hi=1.9, edge=2.2, bump=.14, scale=.05)
    brode("veste", "taches", 24.0, (.55, .46, .46), None, .0, .85, ton=True)
    brode("veste", "raies", 4.6, (.360, .036, .018), None, .0, .7)
    brode("creme", "taches", 22.0, (.66, .56, .46), None, .0, .8, ton=True)
    brode("tablier", "sauce", 38.0, (.74, .30, .15), None, .0, .85, ton=True)
    brode("tablier", "taches", 31.0, (.76, .68, .56), None, .0, .55, ton=True)
    brode("tablier", "lin_", 3.6, (.560, .470, .330), None, .0, .5)
    brode("torchon", "liteau", 9.0, (.600, .060, .024), None, .0, .95)
    brode("torchon", "taches", 18.0, (.72, .60, .48), None, .0, .7, ton=True)
    brode("panta", "taches", 22.0, (.60, .56, .52), None, .0, .8, ton=True)
    brode("panta", "raies", 3.0, (.085, .080, .080), None, .0, .8)
    brode("guetre", "taches", 18.0, (.50, .44, .38), None, .0, .85, ton=True)
    brode("sac", "lin_", 3.2, (.240, .170, .085), None, .0, .8)
    brode("sac", "taches", 20.0, (.62, .52, .44), None, .0, .8, ton=True)
    brode("bois_", "veines", 9.0, (.140, .068, .030), None, .0, .8)
    brode("croute", "taches", 9.0, (1.6, 1.7, 1.9), None, .0, .7, ton=True)
    for n, c in (("fonte", (.22, .21, .24)), ("fonte2", (.32, .31, .33)), ("etain", (.54, .53, .54)), ("rouille", (.44, .22, .12)), ("laiton", (.80, .58, .26)), ("braise", (1, .30, .08)), ("braise2", (1, .62, .24)), ("jaune", (1, .66, .14)), ("piment", (.90, .12, .04)), ("piment2", (.96, .44, .08)), ("croute", (.74, .44, .18)), ("ail", (.88, .82, .75))):
        M[n].diffuse_color = (*c, 1)


# ------------------------------------------------------------------ Garde-manger
def piment_(p, d, l=5.5, r=.95, mat="piment", seg=6, courbe=.35, cote=None):
    """Un piment et sa queue verte."""
    p, d = np.asarray(p, float), unit(d)
    c = unit(np.cross(d, (0, 1, 0))) if cote is None else unit(cote)
    P = [p, p + d * l * .3 + c * courbe * .3, p + d * l * .7 + c * courbe * 1.2, p + d * l + c * courbe * 3.4]
    return [net(tube(spline(np.array(P), 8), r * np.array([.55, .95, 1.0, .92, .78, .58, .34, .06]), seg, M[mat]), 30), net(tube([p + d * .3, p - d * .5, p - d * 1.7 + c * .4], [r * .72, r * .5, .16], 5, M["queue"]), 22)]


def ail_(p, d, r=1.9):
    """Tete d'ail : gousses en cotes, tige seche."""
    p, d = np.asarray(p, float), unit(d)
    o = lathe([(.05, -r), (r * .7, -r * .8), (r, -r * .15), (r * .82, r * .5), (r * .35, r * 1.0), (r * .20, r * 1.7), (.05, r * 1.9)], 14, M["ail"], "ail")
    V = getV(o)
    a = np.arctan2(V[:, 1], V[:, 0])
    V[:, :2] *= (1 - .14 * np.abs(np.cos(a * 3.5)) ** 4)[:, None]
    f = unit(np.cross((0, 1, 0) if abs(d[1]) < .9 else (1, 0, 0), d))
    setV(o, V @ np.stack([f, np.cross(d, f), d]) + p)
    return [net(o, 30)]


def pain_(a, b, r, n=5, farine=True):
    """Pain long : croute, entailles de mie."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d, L = unit(b - a), np.linalg.norm(b - a)
    t = np.linspace(0, 1, 14)
    out = [net(tube(a + (b - a) * t[:, None], r * np.array([.30, .72, .92, 1, 1.03, 1, 1.02, 1.0, 1.03, 1, 1, .92, .72, .28]), 9, M["croute"]), 40)]
    n_ = unit(A3(0, -1, .2) - d * (A3(0, -1, .2) @ d))
    u = np.cross(d, n_)
    for s in (1, -1):
        for i in range(n):
            c = a + d * L * (.14 + .72 * i / (n - 1))
            m = n_ * s
            P = [c - d * r * .75 - u * r * .62 + m * r * .72, c + m * r * .97, c + d * r * .75 + u * r * .62 + m * r * .72]
            out.append(net(tube(spline(np.array(P), 5), [.12, .42 * r ** .5, .5 * r ** .5, .42 * r ** .5, .12], 5, M["mie"]), 30))
    return out


def cabosse(o, coups, seed=1, amp=.18):
    """Coups dans une tole : coups = [(centre, rayon, profondeur, direction)]."""
    P = getV(o)
    for c, r, h, d in coups:
        q = np.linalg.norm(P - A3(*c), axis=1) / r
        P = P + np.outer(np.clip(1 - q ** 2, 0, 1) ** 1.5 * h, unit(d))
    setV(o, P)
    return o


# ------------------------------------------------------------------ La poele
def poele_():
    """Poele de fonte grande comme un bouclier : manche forge et garni, fond qui rougeoie, deux oeufs qui n'ont rien demande."""
    L = []
    zc, R = 66.0, 25.0
    # Manche : barre forgee, bois, anneau
    L += tranche([(0, 0, 43.5), (0, 0, 24), (0, 0, 14)], [(0, 3.6), (.4, 2.5), (1, 2.1)], [(0, 3.6), (.4, 2.5), (1, 2.1)], [(0, 1.7), (1, 1.5)], [(-1, .35, "fonte2"), (-.66, 1, "fonte"), (.66, 1, "fonte2"), (1, .35, None)], 9, angle=16)
    L.append(net(lathe([(.1, -23.5), (2.0, -23), (2.5, -20), (2.3, -14), (1.9, -8), (2.0, 6), (2.4, 12), (2.7, 15.5), (2.2, 17), (.1, 17.2)], 10, M["bois_"], "manche"), 24))
    poignee(L, -8.6, 7.2, 1.95, "cuirb", "filr", 1.8, 1.0)
    bagues(L, [(-10.6, 1.0, 2.7), (9.4, 1.0, 2.7), (16.6, 1.5, 3.0), (-22.0, 1.4, 2.7)], "fonte2", seg=10)
    L.append(anneau_((0, 0, -26.8), (0, 1, 0), (0, 0, 1), 2.9, .75, "fonte2", 19, 6))
    ruban_(L, (0, -.8, 12.4), 26, 2.0, "torchon", None, 3, (.15, -.7, -.7))
    # Cuve, axe X ; le fond est vers -X
    o = lathe([(.05, -4.6), (9, -4.6), (17.6, -4.4), (19.6, -3.6), (22.4, .4), (24.6, 3.0), (25.4, 3.4), (25.4, 4.3), (24.2, 4.5), (22.0, 1.9), (19.0, -1.6), (17.4, -2.2), (9, -2.4), (.05, -2.4)], 40, M["fonte"], "cuve")
    V = getV(o)
    a = np.arctan2(V[:, 1], V[:, 0])
    V = np.stack([V[:, 2] + .22 * np.sin(a * 3 + 1) * (np.hypot(V[:, 0], V[:, 1]) > 15), V[:, 0], V[:, 1] + zc], 1)
    r_ = np.hypot(V[:, 1], V[:, 2] - zc)                                             # deux becs verseurs
    k_ = (np.exp(-((np.abs(np.arctan2(V[:, 2] - zc, V[:, 1])) - PI / 2 + PI / 2) / .16) ** 2) + np.exp(-((np.abs(np.arctan2(V[:, 2] - zc, V[:, 1])) - PI) / .16) ** 2)) * (r_ > 23)
    V[:, 1] *= 1 + .055 * k_
    setV(o, V)
    bpy_normales(o)
    cabosse(o, [((-4, 14, zc + 10), 6, 1.0, (1, 0, 0)), ((3, -20, zc + 14), 5, .9, (0, .7, -.7)), ((3, 6, zc + 25), 4, 1.3, (0, -.1, -1))])
    L.append(net(o, 22))
    for r0, e in ((25.1, .75),):
        A_ = np.linspace(0, TAU, 41)
        L.append(net(tube(np.stack([0 * A_ + 3.9, np.cos(A_) * r0, zc + np.sin(A_) * r0], 1), e, 6, M["fonte2"]), 26))
    # Dehors : cercles de chaleur et flamme en relief
    for r0, e, m_ in ((16.6, .62, "fonte2"), (13.6, .50, "braise"), (10.0, .50, "braise"), (6.6, .46, "braise2")):
        A_ = np.linspace(0, TAU, 33)
        L.append(net(tube(np.stack([0 * A_ - 4.7, np.cos(A_) * r0, zc + np.sin(A_) * r0], 1), e, 5, M[m_]), 26))
    L += [net(q, 22) for q in cabochon((-4.7, 0, zc), 3.4, 3.4, "braise2", "fonte2", (-1, 0, 0), 1.0, 14, 1.0)]
    for i in range(8):
        a = i * TAU / 8 + .2
        L.append(net(H.blob((-4.1, math.cos(a) * 18.6, zc + math.sin(a) * 18.6), (.7, 1.0, 1.0), "etain", sub=1), 20))
    # Attache du manche : patte rivetee
    L += tranche([(-1.6, 0, 40.5), (-3.6, 0, 46), (-4.9, 0, 53)], [(0, 3.4), (.5, 4.6), (1, 1.2)], [(0, 3.4), (.5, 4.6), (1, 1.2)], [(0, 1.0), (1, .7)], [(-1, .4, "fonte2"), (-.6, 1, "fonte2"), (.6, 1, "fonte2"), (1, .4, None)], 7, angle=16)
    for y, z in ((2.2, 46.0), (-2.2, 46.0), (0, 50.5)):
        L.append(net(H.blob((-5.1, y, z), (.8, .9, .9), "laiton", sub=1), 20))
    # Dedans : huile brulee, deux oeufs, un piment, une saucisse
    g = np.random.default_rng(7)
    x0 = -2.3
    for cy, cz, r0, s in ((-6.2, 72.0, 6.4, 1), (4.8, 61.5, 5.8, 2)):
        A_ = np.linspace(0, TAU, 21)[:-1]
        f = g.uniform(0, 6, 3)
        Rr = r0 * (1 + .14 * np.sin(A_ * 3 + f[0]) + .10 * np.sin(A_ * 5 + f[1]) + .05 * np.sin(A_ * 9 + f[2]))
        A2 = lambda q, h: [(x0 + h, cy + math.cos(a) * r * q, cz + math.sin(a) * r * q) for a, r in zip(A_, Rr)]
        n = len(A_)
        W = A2(1.0, .05) + A2(.92, .75) + A2(.55, .85) + [(x0 + 1.0, cy, cz)]
        F = [(i + j_ * n, (i + 1) % n + j_ * n, (i + 1) % n + (j_ + 1) * n, i + (j_ + 1) * n) for j_ in range(2) for i in range(n)] + [(i + 2 * n, (i + 1) % n + 2 * n, 3 * n) for i in range(n)]
        q = mesh("oeuf", np.array(W), F, M["blanc_"])
        bpy_normales(q)
        if getN(q)[-1][0] < 0:
            q.data.flip_normals()
        L.append(net(q, 40))
        L += [net(x, 0) for x in cabochon((x0 + .75, cy + .8 * s - 1, cz + .6), 2.5, 2.4, "jaune", None, (1, 0, 0), 1.7, 14)]
    L += piment_((x0 + 1.0, 9.0, 76.0), (0, -.45, .8), 9.5, 1.5, "piment", 7, .6, (0, 1, .3))
    L.append(net(tube(spline(np.array([(x0 + 1.2, -14.0, 58.5), (x0 + 1.5, -9.0, 55.0), (x0 + 1.4, -3.5, 54.0), (x0 + 1.1, .6, 51.8)]), 11), np.array([.35, 1.35, 1.6, 1.65, 1.65, 1.65, 1.65, 1.65, 1.6, 1.3, .35]), 8, M["croute"]), 40))
    for i in range(5):
        a = g.uniform(0, TAU)
        L.append(net(pointe([(x0 + .3, math.cos(a) * 14 - .8, zc + math.sin(a) * 13), (x0 + .9, math.cos(a) * 14 + .2, zc + math.sin(a) * 13 + 1.0), (x0 + .4, math.cos(a) * 14 + 1.2, zc + math.sin(a) * 13 + 2.4)], .75, .05, "queue", 5, 4, ((1, 0, 0), .3), [.3, 1, .05]), 20))
    return L


arme_seule = poele_


# ------------------------------------------------------------------ Tete
def barbe_(v):
    """Grande barbe carree : un volume sillonne, puis des poils qui depassent ; deux coulees grises sous la bouche."""
    e = lambda x, y, z: tuple(E0 + A3(x, y, z))
    w = Vol(E0 + (-13, -17, -27), E0 + (13, 8, 4), .28)
    w.D = np.full(w.n, 9.0, np.float32)
    w.add(mir(limb([e(7.3, .6, .6), e(7.4, -.6, -4.0), e(6.4, -3.2, -8.4), e(3.4, -6.6, -11.0), e(0, -7.6, -12.0)], [.75, 1.5, 2.9, 3.5, 3.6])), 1.0)
    w.add(ell(e(0, -7.0, -15.6), (6.4, 3.9, 5.6)), 2.5)
    w.sub(ell(e(0, -11.0, -7.5), (2.7, 2.6, .75)), .8)
    w.add(mir(limb([e(.2, -10.0, -5.0), e(2.4, -9.8, -5.9), e(4.5, -8.0, -8.0), e(5.6, -6.8, -10.4)], [.75, 1.15, 1.0, .3])), .6)
    X, Y, Z = w.X - E0[0], w.Y - E0[1], w.Z - E0[2]
    a = np.arctan2(X, -(Y + 1.0))
    s = np.abs(np.sin(a * 24 + .55 * np.sin(Z * .5 + X * .4) + .9 * np.sin(Z * .23))) ** .6
    D = smax(w.D + .40 - .38 * s, np.broadcast_to(-19.6 + .8 * np.sin(a * 9) - Z, w.n).astype(np.float32), .8).astype(np.float32)
    o = w.mesh(D, M["crin"], 4000, 0, "barbe")
    P = getV(o) - E0
    a = np.arctan2(P[:, 0], -(P[:, 1] + 1.0))
    s = np.abs(np.sin(a * 24 + .55 * np.sin(P[:, 2] * .5 + P[:, 0] * .4) + .9 * np.sin(P[:, 2] * .23)))
    gr = np.exp(-((np.abs(P[:, 0]) - 2.9 - .06 * (-8 - P[:, 2])) / .70) ** 2) * sstep(-7.5, -11, P[:, 2])
    C = NOIR * (.55 + 1.5 * s[:, None] ** 1.2) * (1 - gr[:, None]) + GRIS * (.45 + .75 * s[:, None]) * gr[:, None]
    set_col(o, "peint", np.concatenate([C, np.zeros((len(P), 1))], 1).astype(np.float32))
    T = [tag(net(o, 34), "head")]
    g = np.random.default_rng(82)
    K = []
    for i in range(360):                                                           # poils couches, puis libres sur les bords
        b = g.uniform(-1.42, 1.42)
        z = g.uniform(-19.5, 0) if abs(b) > .85 else g.uniform(-19.5, -9.4)
        d = A3(math.sin(b), -math.cos(b), 0)
        p = E0 + A3(0, -1.0, z)
        t = np.arange(16, 2, -.25)
        q = w.at(D, p + d * t[:, None]) < 0
        if not q.any():
            continue
        p = p + d * t[int(np.argmax(q))]
        c = GRIS * g.uniform(.7, 1.1) if abs(abs(p[0]) - 2.9) < .7 and z < -9 else NOIR * g.uniform(1.0, 2.6)
        l = g.uniform(2.2, 4.4)
        dn = unit(A3(d[0] * .28 + g.normal(0, .12), d[1] * .22, -1))
        K.append(([p - d * .35, p + d * .22 + dn * l * .3, p + d * .30 + dn * l * .65, p + d * .15 + dn * l], g.uniform(.28, .50), c, c * 1.6, d))
    for i in range(90):                                                           # moustache : du milieu vers les coins
        s_, x = (1 if i % 2 else -1), g.uniform(.1, 4.6)
        z = np.interp(x, [0, 2.4, 4.6], [-5.0, -5.8, -7.9]) + g.uniform(-.8, .8)
        t = np.arange(16, 2, -.2)
        q = w.at(D, E0 + A3(s_ * x, 0, z) + A3(0, -1, 0) * t[:, None]) < 0
        if not q.any():
            continue
        p = E0 + A3(s_ * x, -t[int(np.argmax(q))], z)
        dn = unit(A3(s_ * (.9 - .12 * x), .22 + .05 * x, -.35 - .16 * x))
        l, c = g.uniform(1.8, 3.2), (GRIS if g.random() < .2 else NOIR * g.uniform(1.0, 3.0))
        K.append(([p + (0, .3, 0), p + (0, -.30, 0) + dn * l * .3, p + (0, -.34, 0) + dn * l * .65, p + dn * l + (0, -.1, 0)], g.uniform(.22, .36), c, np.asarray(c) * 1.6, (s_ * .15, -1, .1)))
    T.append(tag(poils(K, .5), "head"))
    return T


def calot_(v):
    """Calot de cantinier : piment, passepoil creme, cuillere de bois et laurier piques dans le rabat."""
    L = []
    X, Y, Z = v.X - E0[0], v.Y - E0[1], v.Z - E0[2]

    def f(u, w):
        a = TAU * u
        x, y = np.sin(a), -np.cos(a)
        r = np.interp(w, [0, .5, .85, 1], [1.0, .97, .80, .0])
        h = np.interp(w, [0, .5, .85, 1], [0, 4.8, 6.6, 6.7])
        px = np.interp(w, [0, .5, .85, 1], [1.0, .93, .60, .0])
        cr = np.interp(w, [.5, .85, 1], [0, .6, 1.0]) * (.4 + .8 * np.abs(y) ** 2) - .5 * np.sin(PI * np.clip((w - .6) / .4, 0, 1)) * (np.abs(x) < .4)
        return x * 8.75 * px * (1 + .02 * np.sin(5 * a)), y * 10.3 * r + 1.9, h + cr + .20 * pli(a * 5 + 3 * w)
    G = grille(f, 16, 53)[:, :-1]
    L.append(coque(G, "veste", None, (0, 2, 0), .5, .4, .14, .1, -.4, 44, 12, True, (0, 0, 0, 0), True, angle=30))

    def rab(u, w):
        a = TAU * u
        x, y = np.sin(a), -np.cos(a)
        h = -.4 + (4.0 + 1.5 * np.abs(y) ** 3 - 1.1 * np.exp(-((a - PI / 2) / .22) ** 2) - 1.1 * np.exp(-((a - 3 * PI / 2) / .22) ** 2)) * w
        return x * (9.6 - .5 * w), y * (11.2 - .4 * w) + 1.9, h
    G = grille(rab, 6, 61)[:, :-1]
    L.append(coque(G, "veste2", "creme", (0, 2, 2), .5, .55, .16, .12, 0, 52, 5, True, (0, 1, 0, 0), True, angle=30))
    P = lambda u, w: A3(*[float(np.asarray(q)) for q in rab(np.array(u), np.array(w))])
    p = P(.17, .5)
    n = unit(p * (1, 1, 0) - (0, 1.9, 0))
    L.append(net(tube([p + n * .9 + (0, 0, -3.2), p + n * .9 + (.4, .5, 4.5), p + n * .7 + (.8, 1.2, 7.5)], [.42, .46, .6], 6, M["bois_"]), 24))
    L.append(net(H.blob(tuple(p + n * .7 + (1.1, 1.6, 9.6)), (1.0, 1.7, 2.4), "bois_", sub=2), 30))
    for i, (d, l) in enumerate((((.25, -.55, 1), 6.5), ((-.05, -.9, .75), 6.0), ((.5, -.15, 1), 5.4))):
        d = unit(d)
        q = P(.12 + .02 * i, .8) + n * .7
        L.append(net(pointe([q, q + d * l * .45 + n * .5, q + d * l], 1.25, .05, "queue", 7, 5, (tuple(n), .22), [.25, 1, .05]), 20))
    p = P(0, .5) + (0, -.7, .2)                                                      # cocarde : une petite casserole de laiton
    L += [net(q, 22) for q in cabochon(tuple(p), 1.25, 1.25, "laiton", "fonte2", (0, -1, .1), .5, 12)]
    L.append(net(tube([p + (1.2, -.1, 0), p + (3.2, .2, .5)], [.32, .22], 5, M["laiton"]), 24))
    R, c0 = repere_calot()
    for q in L:
        setV(q, getV(q) @ R.T + c0)
        tag(q, "head")
    return L


def repere_calot():
    t, r_ = math.radians(-4), math.radians(9)
    return np.array([[1, 0, 0], [0, math.cos(t), -math.sin(t)], [0, math.sin(t), math.cos(t)]]) @ np.array([[math.cos(r_), 0, math.sin(r_)], [0, 1, 0], [-math.sin(r_), 0, math.cos(r_)]]), E0 + A3(.3, .4, 5.7)


def sous_calot(o, z=3.0):
    """Les cheveux s'arretent sous le rabat du calot : rien ne traverse le drap."""
    import bmesh
    R, c0 = repere_calot()
    b = bmesh.new()
    b.from_mesh(o.data)
    bmesh.ops.delete(b, geom=[v for v in b.verts if ((np.array(v.co) - c0) @ R)[2] > z], context="VERTS")
    b.to_mesh(o.data)
    b.free()
    return o


# ------------------------------------------------------------------ Le champion
def champion82():
    reset()
    rig("Manny")
    matieres_()
    bd.PLANS.clear()
    bd.PLANS.update(veste=5.2, tablier=7.0, panta=7.0, guetre=6.0)
    o = []
    k = Chair(o, "homme", {"pelvis": 1.18, "spine": 1.26, "chest": 1.18, "neck": 1.30, "clav": 1.20, "upper": 1.26, "fore": 1.24, "mi": 1.20, "hand": 1.14, "thigh": 1.20, "shin": 1.18, "foot": 1.12, "toes": 1.1})
    D = k.T
    D = smin(D, k.vt.full(ell((0, -3.4, 111), (18.6, 15.2, 16))), 6).astype(np.float32)        # du coffre, pas de pectoraux
    D = smin(D, k.vt.full(ell((0, -3.2, 131), (19.0, 12.8, 13))), 6).astype(np.float32)
    k.T = D
    carrure(k, 4.4, 1.12)
    paupieres(.80, 1.0, .10)
    v, T = tete4(k, TEINT, dict(menton=(0, -.30, -.35), menton2=(.95, -.30, -.25), angle=(1.15, -.15, -.40), joue=(.95, -.50, 0), pommette=(.55, -.45, .10), arcade=(.10, -.75, -.30), racine=(.35, .10, 0), nez=(.25, -.30, -.25), base_nez=(.10, -.20, -.10), aile=(1.25, -.15, .05), tempe=(.25, 0, 0), front=(0, -.10, 0), oreille=(.25, 0, -.1), coin_ext=(0, 0, -.10)), 13500, 1.04,
                 iris=(.170, .085, .035), sourcil=NOIR * 1.4, levres=(.420, .180, .140), poil=NOIR * 1.6, barbe=.95, fronce=.10, epais=1.9, regard=(-.03, 0), retouche=vieux(1.05),
                 marques=traits_age(TEINT, 1.15) + [([(0, -1.6), (.35, -3.0)], [.9, 1.3], (.760, .300, .200), .40, False), ([(4.0, -2.2), (5.2, -2.6)], [1.1, .7], (.740, .300, .200), .34, True), ([(-4.7, 4.8), (-4.0, 3.2), (-3.9, 2.0)], [.03, .16, .04], (.80, .55, .45), .9, False), ([(3.2, -2.6), (4.3, -3.3)], [.28, .16], (.36, .14, .09), .7, False)])
    T.append(tag(net(sous_calot(crane_cheveux(v, NOIR * 1.1, 6.0, .4, -7.6, .35, 0, 16.0, gonfle=.15, faces=3600), 4.2), 40), "head"))
    T.append(tag(sous_calot(poils_ras(v, v.nu, lambda a: np.interp(a, [70, 90, 110, 180], [1.0, -1.4, -4.0, -8.0]), 6.6, 72, 180, 400, 3.0, .44, NOIR * 1.6, NOIR * 5.5, (.10, .35, -1), 4, .55, .22, GRIS * 1.4, .30), 3.0), "head"))
    T += barbe_(v)
    T += calot_(v)
    log("tete")
    tv = k.vt
    veste_82(o, k, tv, D)
    tablier_(o, k, tv, D)
    dos_(o, k, tv, D)
    bd.PLANS.pop("veste")                                                          # manches : vrais plis, pas de grands plans
    bras_(o, k)
    jambes_(o, k)
    o += [to_hand(q, -1) for q in incline(poele_(), (-.30, .12, .95))]
    for q in o:
        if q.name.startswith("cou") and not q.name.startswith("coque"):
            apply_mod(q, "DECIMATE", ratio=.35)
    allege(o, ("cuirn",), .60)
    log("corps")
    return o, T


def veste_82(o, k, tv, D):
    """Veste croisee de cuisinier militaire : col droit, deux rangs de boutons, coutures, basque courte ; foulard creme."""
    q = chairm_(k, TRONC, lambda p: (p[:, 2] > 99) & (p[:, 2] < 156.5), TEINT, "auto", 1.0, "veste", "veste", .8)
    P, N = getV(q), getN(q)
    a = np.arctan2(P[:, 0], -(P[:, 1] + 1))
    setV(q, P + N * (.8 + .40 * pli(P[:, 2] * .55 + 1.5 * np.sin(a * 2.2 + 1)) * sstep(142, 130, P[:, 2]) + .30 * pli(P[:, 2] * 1.0 + 3 * np.sin(a * 1.5)) * sstep(118, 106, P[:, 2]))[:, None])
    apply_mod(q, "DECIMATE", ratio=.42)
    o.append(repere_etoffe(tag(tailler(q, 5.5, .6), "auto")))
    e = arbre_(q)
    S = lambda x, z, d=(0, -1, 0), off=.4: A3(x, 0, z) * (1, 0, 1) + A3(0, 0, 0) + A3(*d) * (hauteur_(e, A3(x, 0, z), A3(*d), 40) + off)
    # Basque
    ourl = dechire(24, 5, (0, 1.2), 0)
    o.append(jupe([(18.6, 103), (20.4, 96), (22.4, 86)], 9, 1.1, "veste", "veste2", 2.5, 0, .84, -1.4, 3, .6, 1.0, 12, 90, "veste2", (.8, .3), lambda a: ourl((a % TAU) / TAU), .35, nv=9, nu=70))
    # Coutures du dos : milieu, deux decoupes
    for x0, x1 in ((0, 0), (9.0, 6.5), (-9.0, -6.5)):
        P_ = np.array([S(x0 + (x1 - x0) * t, 150 - 44 * t, (0, 1, 0)) for t in np.linspace(0, 1, 13)])
        o.append(tag(net(tube(flou(P_, .8, 0), .30, 4, M["veste2"]), 24), "chest"))
    # Foulard
    o.append(tour_etoffe((0, .2, 154.6), 9.6, 9.6, 2.7, "creme", (2.6, -2.6), 8, 3))
    o.append(tour_etoffe((0, -.4, 153.6), 10.2, 11.0, 2.2, "creme", (1.4, -4.2), 7, 5))
    c = A3(1.0, -13.4, 149.4)
    o += noue(tuple(c), (0, -1, .15), (0, 0, 1), "creme", 1.35, (13, 10), "chest", 1.9, "filr", 0)
    return e


def tablier_(o, k, tv, D):
    """Tablier taché a bavette, torchon sur l'epaule, cartouchiere de piments, besace a pains, ceinture, louche."""
    q, B_ = cuir_plat(k, D, 139.0, 101, lambda w: np.interp(w, [0, .12, .5, 1], [.50, .58, .86, 1.02]), 0, "tablier", "filr", 3.6, 14, 30, .8, .7, (.7, .28), haut=lambda u, w: -1.2 * (1 - np.abs(u) ** 1.6) * (1 - w) ** 3)
    o.append(q)
    ond = lambda P: .42 * np.clip((101 - P[:, 2]) / 52, 0, 1) ** 1.3
    ou = dechire(20, 6, (0, 2.0), 1)

    def f(u, w):
        a = (u * 2 - 1) * (1.16 - .05 * w)
        z = 103 - 55 * w + (3.5 * np.abs(u * 2 - 1) ** 3 + ou(u)) * w ** 2
        r = np.interp(w, [0, .15, .5, 1], [22.0, 24.6, 25.6, 26.0]) + 1.0 * w * pli(a * 5.5 + .8 * np.sin(a * 2))
        return np.sin(a) * r, -1.0 - np.cos(a) * r * np.interp(w, [0, .3, 1], [.88, .84, .88]), z
    G = grille(f, 24, 41)
    o.append(tag(coque(G, "tablier", "filr", (0, 0, 70), .6, .9, .22, .15, 0, 34, 20, False, (0, 1, 1, 1), True, doublure="creme", fil=(.7, .28), angle=28), "skirt", ond))
    for u0, v0, w, h, m_, fo, to, kw in ((.66, .42, 6.2, 6.4, "torchon", "poche", 0, dict(bombe=.8)), (.26, .62, 5.0, 5.6, "veste", "carre", .12, dict(points="fil")), (.52, .84, 3.6, 3.4, "sac", "carre", -.2, dict(points="filr"))):
        for p in cousu(G, u0, v0, w, h, 1.0, m_, "filr" if fo == "poche" else None, fo, to, (0, 0, 70), 7, 9, .45, **kw):
            o.append(tag(p, "skirt", ond))
    # Coins de la bavette : sangles et boucles
    for s, j_ in ((1, -2), (-1, 1)):
        p = B_[1, j_]
        P_ = [p + (0, -.6, 0), p + (s * 1.6, 1.0, 5.6), p + (s * 2.4, 5.2, 11.5), A3(s * 11.5, 3.0, 157.0), A3(s * 10.5, 10.5, 150)]
        o.append(ruban(P_, 1.6, "tablier", "filr", (1, 0, 0), "chest", 0, .5, .3, 20, dehors=(0, 0, 130)))
        o += tags(bouton(p + (0, -1.2, .3), (0, -1, .1), 1.25, "laiton", "chest"), "chest")
    # Ceinture et boucle
    TH = np.linspace(-PI, PI, 57)[:-1]
    G2 = enroule(tv, D, (0, -1, 70), (0, -1, 170), TH[None], (np.array([104.2, 102.0, 99.6])[:, None] - 70) / 100, 5.0, 40, 1.0, True)
    o.append(tag(coque(G2, "cuirb", "cuirn", (0, -1, 102), .8, .6, .2, .14, -.6, 50, 3, True, (1, 1, 0, 0), angle=26), "pelvis"))
    c = G2[1, 28] + (0, -1.2, 0)
    o += tags(boucle4(c, (0, -1, 0), (1, 0, 0), 4.0, 3.4, "etain", .75), "pelvis")
    # Cartouchiere de piments : epaule gauche -> hanche droite
    X = [(12.5, 152.5), (9.0, 145), (3.0, 134), (-5.0, 122), (-13.0, 111)]
    P_ = repousse(k, tv.onto(D, [(x, 0, z) for x, z in X], (0, -1, 0), 5.4)[None], 5.6, 2, 0)[0]
    P_ = np.vstack([[(13.5, 8.0, 154.5), (13.4, .5, 158.0)], P_, [(-21.5, -2.0, 105.0), (-19.0, 9.0, 101.0)]])
    S = spline(P_, 60)
    S[:, 1] = flou(S[:, 1:2], 1.6, 0)[:, 0]
    o.append(ruban(S, 2.7, "cuirb", "cuirn", (.7, 0, .7), "chest", 0, .8, .5, 46, dehors=(0, 0, 128)))
    t_ = unit(np.gradient(S, axis=0))
    n0 = len(o)
    for i in range(17, 47, 3):
        n = unit(S[i] - A3(0, -1, S[i][2] - 1))
        d = unit(np.cross(n, t_[i]))
        d = d if d[2] < 0 else -d
        o += tags(piment_(S[i] + n * 1.75 - d * 3.4, d, 7.6, 1.25, "piment" if i % 4 else "piment2", 6, .22, t_[i]), "chest")
        o.append(tag(ruban([S[i] - t_[i] * 1.6 + n * .3, S[i] + n * 3.2, S[i] + t_[i] * 1.6 + n * .3], .9, "cuirn", None, tuple(d), "chest", 0, .35, .2, 7, dehors=tuple(S[i] - n * 6)), "chest"))
    # Torchon sur l'epaule droite
    P_ = [A3(-13.0, -14.6, 128), A3(-13.6, -13.4, 139), A3(-13.6, -9.6, 149.5), A3(-13.6, -1.0, 156.6), A3(-13.4, 8.0, 153.2), A3(-13.0, 13.6, 143)]
    G3 = np.array([repousse(k, np.array(P_)[None] + A3(dx, 0, 0), 4.6 if dx else 4.9, 3, 0)[0] for dx in np.linspace(-4.4, 4.4, 7)])
    G3 = np.array([spline(r, 26) for r in G3]).transpose(1, 0, 2)
    G3 = G3 + (.35 * np.sin(np.linspace(0, 11, 7)))[None, :, None] * A3(0, -1, .6)
    o.append(tag(coque(flou(G3, 1.0, 0), "torchon", "creme", (-13, 0, 135), .6, .5, .16, .12, 0, 9, 24, False, (1, 1, 1, 1), True, angle=28), "chest"))
    # Besace a pains, hanche gauche
    b = []
    c = A3(25.5, 3.0, 86.0)
    f = lambda u, w: (c[0] + np.sin(TAU * u) * np.interp(w, [0, .12, .6, .9, 1], [5.6, 6.0, 7.4, 6.4, .2]), c[1] - np.cos(TAU * u) * np.interp(w, [0, .12, .6, .9, 1], [10.4, 10.8, 11.6, 10.0, .2]) + .5 * np.sin(6 * PI * u) * w, c[2] + 12 - 25 * w + .6 * np.sin(4 * PI * u + 1) * (1 - w))
    b.append(coque(grille(f, 15, 45)[:, :-1], "sac", "cuirb", tuple(c), .6, .9, .2, .14, -.4, 34, 11, True, (1, 0, 0, 0), True, angle=28))
    for a_, l, r_, dy in (((25.0, -4.0, 86), 44, 2.9, -.22), ((27.5, 2.0, 84), 53, 3.0, .10), ((23.6, 8.0, 86), 40, 2.7, .30)):
        d = unit(A3(.16 + .04 * dy, dy, 1))
        b += pain_(A3(*a_), A3(*a_) + d * l, r_, 6)
    q = H.blob((28.6, -6.4, 98.5), (4.4, 5.4, 4.2), "croute", sub=2)
    b.append(net(q, 40))
    for i in range(3):
        b.append(net(tube([(28.0 + i, -11.0 + i * 2.8, 99.6), (30.6, -8.8 + i * 2.8, 102.4), (27.0, -7.0 + i * 2.8, 103.0)], [.15, .55, .15], 5, M["mie"]), 30))
    G4 = np.array([[c + A3(7.6 + 1.2 * math.sin(w * PI), (u - .5) * 17, 11.5 - 14 * w * (1 - .35 * abs(u * 2 - 1) ** 3)) for u in np.linspace(0, 1, 13)] for w in np.linspace(0, 1, 8)])
    b.append(coque(G4, "sac", "cuirb", tuple(c - (9, 0, 0)), .6, .7, .2, .14, -.2, 12, 7, False, (0, 1, 1, 1), True, fil=(.7, .28), angle=26))
    b += bouton(G4[-1, 6] + (1.0, 0, 1.6), (1, 0, 0), 1.2, "laiton", "pelvis")
    for p in cousu(G4, .24, .55, 2.4, 2.6, .7, "veste", None, "carre", .2, tuple(c), 6, 6, .4, points="fil"):
        b.append(p)
    o += tags(b, "pelvis")
    X = [(-12.0, 152.0), (-8.0, 143), (0, 131), (9.0, 119), (17.0, 109)]
    P_ = repousse(k, tv.onto(D, [(x, 0, z) for x, z in X], (0, -1, 0), 4.6)[None], 4.6, 2, 0)[0]
    P_ = np.vstack([[(-12.5, 9.5, 152.0), (-12.8, 1.0, 157.0)], P_, [(25.0, -6.5, 99.0)]])
    S = spline(P_, 40)
    S[:, 1] = flou(S[:, 1:2], 1.4, 0)[:, 0]
    o.append(ruban(S, 1.7, "sac", "cuirb", (.7, 0, -.7), "chest", 0, .6, .4, 34, dehors=(0, 0, 128)))
    # Louche et ecumoire, hanche droite
    for x, y, m_, z1, trou in ((-22.6, -7.0, "etain", 62, False), (-24.0, 1.0, "laiton", 67, True)):
        h = [A3(x + .6, y + .4, 104), A3(x, y - .6, 101), A3(x - 1.4, y, 86), A3(x - 2.0, y, z1 + 5)]
        o += tags([net(tube(spline(np.array(h), 14), np.interp(np.linspace(0, 1, 14), [0, 1], [.95, .62]), 6, M[m_]), 26)], "pelvis")
        q = lathe([(.05, -4.4), (2.6, -3.6), (4.4, -1.4), (5.0, 1.0), (4.6, 1.2), (3.9, -1.0), (2.2, -2.8), (.05, -3.4)] if not trou else [(.05, -1.6), (3.0, -1.2), (4.9, .2), (4.8, .8), (2.9, -.5), (.05, -.8)], 16, M[m_], "cuilleron")
        V = getV(q)
        setV(q, np.stack([-V[:, 2], V[:, 1], V[:, 0]], 1) + (x - 2.6, y, z1))
        bpy_normales(q)
        o.append(tag(net(q, 26), "pelvis"))
        if trou:
            for i in range(7):
                a = i * TAU / 6
                r0 = 2.7 if i < 6 else 0
                o += tags([net(w, 0) for w in cabochon((x - 1.25 - .10 * r0, y + math.cos(a) * r0, z1 + math.sin(a) * r0), .55, .55, "cuirn", None, (-1, 0, 0), .10, 8)], "pelvis")


def dos_(o, k, tv, D):
    """La marmite, portee comme une carapace : elle a recu une fleche, deux balles et un cheval."""
    L = []
    c, K_ = A3(0, 13.0, 129.0), 1.16
    pr = [(16.6, 0), (18.2, .4), (18.4, 1.8), (17.4, 2.6), (17.6, 5), (17.8, 8), (17.7, 11), (17.4, 14), (16.4, 17), (14.2, 19.4), (11, 20.4), (6, 20.9), (.05, 21.0)]
    q = lathe(pr, 36, M["fonte"], "marmite", cap=False)
    V = getV(q)
    V = np.stack([V[:, 0], V[:, 2], V[:, 1]], 1) + c
    setV(q, V)
    bpy_normales(q)
    if (getN(q) @ A3(0, 1, 0)).mean() < 0:
        q.data.flip_normals()
    coups = [((9, 33, 139), 7.0, 2.2, (-.4, -1, -.3)), ((-13, 28, 119), 6.0, 1.9, (.7, -.6, .4)), ((-4, 34, 137), 4.5, 1.0, (0, -1, 0)), ((15, 25, 121), 4.5, 1.3, (-1, -.3, .3))]
    L.append(net(cabosse(q, coups), 26))
    # Fond : l'embleme de la cantine, peint au pochoir
    U = np.linspace(-1, 1, 15)
    G = np.array([[(x * 11.6, 21.35 - .010 * (x * x + z * z) * 90, z * 11.6) for x in U] for z in U[::-1]]) + c
    for cc, r, h, d in coups:
        w = np.linalg.norm(G - A3(*cc), axis=2) / r
        G = G + (np.clip(1 - w ** 2, 0, 1) ** 1.5 * h)[..., None] * unit(d)
    rr = np.hypot(U[None] * 1.0, U[:, None])
    G = c * (1, 0, 1) + (G - c * (1, 0, 1)) * np.where(rr > 1, 1 / np.maximum(rr, 1e-6), 1)[..., None] ** A3(1, 0, 1)
    q = coque(G, "fonte", None, tuple(c), .25, .2, .1, .1, -.3, 14, 14, False, (0, 0, 0, 0), angle=24)
    centre_sur("fonte", "cantine", G, .5, .5, 20.5, (.700, .590, .400))
    L.append(q)
    for r0, y, e, m_ in ((17.9, 5.4, .62, "fonte2"), (14.4, 19.6, .50, "fonte2")):
        A_ = np.linspace(0, TAU, 41)
        L.append(net(tube(np.stack([np.cos(A_) * r0, 0 * A_ + y, np.sin(A_) * r0], 1) + c, e, 5, M[m_]), 26))
    for s in (1, -1):                                                              # anses
        for t in (1, -1):
            L.append(net(H.blob(tuple(c + (s * 17.4, 6.0, t * 5.4)), (1.5, 2.0, 1.7), "fonte2", sub=1), 20))
        A_ = np.linspace(-PI / 2, PI / 2, 13)
        L.append(net(tube(np.stack([s * (17.8 + np.cos(A_) * 4.4), 0 * A_ + 6.0, np.sin(A_) * 5.4], 1) + c, 1.05, 7, M["fonte2"]), 26))
    # Fleche, balles
    p, d = c + A3(-6.4, 20.2, -8.4), unit(A3(-.45, 1, -.42))
    L.append(net(tube([p - d * 1.0, p + d * 9.0], [.42, .42], 6, M["bois_"]), 24))
    L.append(net(pointe([p + d * 8.6, p + d * 10.5 + (.2, 0, .3)], .42, .05, "bois_", 4, 4), 10))
    for i in range(6):
        a = i * TAU / 6
        L.append(net(pointe([p + A3(math.cos(a), -.1, math.sin(a)) * .3, p + A3(math.cos(a), .35, math.sin(a)) * 1.9], .7, .05, "etain", 4, 4), 10))
    for x, z in ((8.6, -9.0), (12.4, 4.0)):
        r = math.hypot(x, z)
        y = np.interp(r, [0, 6, 11, 14.2, 16.4], [21, 20.9, 20.4, 19.4, 17]) + .1
        n = unit(A3(x * .05, 1, z * .05))
        L += [net(w, 0) for w in cabochon(tuple(c + (x, y, z)), 1.0, 1.0, "cuirn", "etain", tuple(n), .15, 10, .9)]
    # Bretelles et corde
    for s in (1, -1):
        P_ = [c + A3(s * 15.0, 5.5, 12.0), A3(s * 14.0, 9.0, 153.6), A3(s * 14.0, .0, 158.4), A3(s * 15.2, -9.5, 150.0), A3(s * 17.6, -11.4, 138), A3(s * 22.0, -4.0, 124.0), c + A3(s * 18.0, 4.5, -8.0)]
        o.append(ruban(P_, 1.9, "cuirb", "cuirn", (1, 0, 0), "auto", 0, .7, .4, 40, dehors=(0, 0, 134)))
        o += tags(boucle4(A3(s * 16.6, -12.6, 142.5), (s * .2, -1, .1), (1, 0, 0), 2.6, 2.1, "etain", .45), "chest")
    # Tresse d'ail a gauche, grappe de piments a droite
    a = c + A3(18.8, 9.0, -5.2)
    P_ = np.array([a, a + (1.0, .8, -6), a + (.4, .6, -13), a + (-1.0, 0, -20)])
    L += corde(P_, .7, "corde", None, 18, 2, 4)
    S = spline(P_, 40)
    g = np.random.default_rng(3)
    for i in range(9):
        b = i * 2.4
        d = unit(A3(math.cos(b) * .9 + .2, math.sin(b) * .8 + .35, .5))
        L += ail_(S[6 + i * 4] + d * 1.8, d * (1, 1, -.4) + (0, 0, -.6), g.uniform(1.6, 2.1))
    a = c + A3(-18.8, 8.0, -5.2)
    P_ = np.array([a, a + (-.8, .8, -5), a + (-.6, .6, -11), a + (.4, .2, -16)])
    L += corde(P_, .6, "corde", None, 14, 2, 4)
    S = spline(P_, 40)
    for i in range(17):
        b = i * 2.4
        d = unit(A3(math.cos(b) - .1, math.sin(b) + .1, -.9))
        L += piment_(S[5 + i * 2] + d * .5, d, g.uniform(4.6, 6.4), .92, "piment" if i % 4 else "piment2", 6, .3)
    for q in L:
        setV(q, (getV(q) - c) * (K_, 1.08, K_) + c + (0, 0, 1.5))
    o += tags(L, "chest")
    # Noeud du tablier dans les reins
    p = tv.onto(D, [(1.0, 0, 97.0)], (0, 1, 0), 3.4)[0]
    o += noue(tuple(p + (0, 1.6, 0)), (0, 1, .1), (0, 0, 1), "tablier", 1.6, (19, 15), "skirt", 2.0, "filr", .3)


def bras_(o, k):
    """Manches roulees au coude, doublure creme ; avant-bras nus, brulures ; bracelet de cuir, bande."""
    for s, c_ in ((1, "l"), (-1, "r")):
        manche_(k, "veste", c_, ((.04, .14, .55, 1.0), (1.3, 1.9, 2.0, 1.7)), (.04, 1.0), 7 + s, None, 7, 1.7, ((.26, .12, 40, 1.3), (.56, .10, 60, 1.0), (.84, .08, 30, 1.0)), dome=.62, m=52, n=28, nv=22)
        for t, e, w_, m_ in ((1.045, 3.9, 2.5, "creme"), (.955, 3.3, 1.9, "veste2")):
            anneau_membre(k, k.vb, k.A, k.c, k.b, t, w_, e, m_, "filr", 1.2, .4, "lowerarm_l", c_, 28)
    o.append(chairm_(k, AVANT, None, TEINT, "auto", .55, nom="avant"))
    o.append(chairm_(k, MAIN, None, TEINT, "auto", .6, nom="mains"))
    anneau_membre(k, k.vb, k.A, k.c, k.b, .16, 3.4, .9, "cuirb", "cuirn", .8, .4, "lowerarm_l", "l", 28)
    for q in bandage(k.vb, k.A, k.c, k.b, .05, .34, 4, 1.7, "creme", .45, 5):
        k.membre(q, "lowerarm_l", "r")


def jambes_(o, k):
    """Pantalon de drap gris a bande piment, genouilleres, guetres de toile boutonnees, godillots."""
    o.append(bassin(k, "panta", 78, 101, 1.6, .35, .3))
    jb, a, b = pantalon(k, "panta", 20, ([0, .06, .18, .36, .60, .82, 1], [9.4, 10.0, 10.4, 10.8, 12.2, 12.6, 11.6]), 6, 1.2, ((.12, .08, 40, 1.0), (.36, .10, 30, .9), (.84, .10, 30, .6)), 4, m=52, nv=22, n=28)
    for th, t, w, h, m_ in ((0, .47, 9.0, 9.5, "cuirb"), (2.9, .62, 8.0, 9.0, "panta2"), (3.4, .24, 6.0, 7.0, "panta2")):
        for p in colle(jb, a, b, th, t, w, h, m_, None):
            k.membre(p, "auto", "lr" if th == 0 else ("l" if t > .5 else "r"))
    e = arbre_(jb)
    d = unit(b - a)
    for th, m_, r_ in ((PI / 2, "filr", .9), (PI, "panta2", .35)):                    # bande piment dehors, couture derriere
        f = unit(A3(0, -1, 0) - d * (d @ A3(0, -1, 0)))
        l = np.cross(f, d)
        l = l * (1 if l[0] > 0 else -1)
        n = f * math.cos(th) + l * math.sin(th)
        P_ = np.array([a + (b - a) * t + n * (hauteur_(e, a + (b - a) * t, n, 40) + .25) for t in np.linspace(.08, .97, 18)])
        k.membre(ruban(flou(P_, 1.0, 0), r_, m_, None, tuple(np.cross(n, d)), "auto", 0, .35, .2, 26, dehors=tuple((a + b) / 2)) if th < 3 else net(tube(flou(P_, 1.0, 0), r_, 5, M[m_]), 24), "auto")
    k.membre(jb, "auto")
    F = chausse(k, "cuirn", "sombre", 20, 1.8, .4)
    q = gaine(k.vj, F, k.p, k.g, (-.03, .60), ((-.03, .08, .3, .5, .60), (1.5, 1.2, 1.6, 2.0, 2.4)), "guetre", "cuirb", 3, .5, ((.10, .10, 60, .5), (.40, .12, 50, .5)), 18, 44, .7, .9, seed=5, nv=14, far=20, cotes=(1, 1))
    e = arbre_(q)
    for i in range(7):                                                             # boutons sur le cote
        t = .03 + .085 * i
        c = k.p + (k.g - k.p) * t
        n = unit(A3(.96, -.28, 0))
        k.membre(net(H.blob(tuple(c + n * (hauteur_(e, c, n, 30) + .4)), (.75, .75, .75), "laiton", sub=1), 20), "calf_l")
    k.membre(q, "calf_l")
    for t in (.0, .34):
        anneau_membre(k, k.vj, F, k.p, k.g, t, 1.0, 2.2 if t < .1 else 2.9, "cuirb", "cuirn", .5, .25, "calf_l", "lr", 30)


if __name__ == "__main__":
    recule(1.05, 4)
    principal2(globals())
