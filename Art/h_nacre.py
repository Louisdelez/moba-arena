"""Nacre, la Tortue des Abysses : pretresse de Lys-Profonde, haute carapace de luth en goutte incrustee de nacre, lampes pendues au corail, robe d'ecailles vert d'eau, crosse de corail (voir CHAMPIONS_60.md, 79).

Lancer : pool.ps1 'h_nacre:croquis79' | 'h_nacre:champion79' | 'h_nacre:arme79'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from lot76 import *
from h_basile import tronc
from h_marla import colle_a
from h_ormond import corail, coquille

brancher(sys.modules[__name__])
_coque = bd._coque

SQUELETTE = "Quinn"
PEAU, PEAU2, CLAIR, VENTRE = A3(.042, .066, .088), A3(.105, .150, .170), A3(.460, .520, .500), A3(.400, .345, .310)      # luth : ardoise, reflets, taches pales, gorge rosee
COR0, COR1 = A3(.340, .085, .085), A3(.900, .560, .460)
TE = A3(0, -5.2, 170.6)


def motif_ecailles(nom="ecailles", n=4, res=512):
    """Ecailles en quinconce : un bord clair, un creux sombre sous la rangee du dessus."""
    y, x = np.meshgrid((np.arange(res) + .5) / res * n, (np.arange(res) + .5) / res * n, indexing="ij")
    A = np.zeros_like(x)
    for dr in (1, 0, -1):                                                           # la rangee du dessus recouvre celle du dessous
        i = np.floor(y) + dr
        u = (x + .5 * (i % 2)) % 1.0 - .5
        w = y - i                                                                   # 0 en bas de l'ecaille
        r = np.hypot(u, w - .62) / .62
        d = np.clip((1 - r) / .02, 0, 1)
        B_ = np.clip(1 - np.abs(r - .90) / .07, 0, 1) + .35 * np.clip(1 - np.abs(u) / .035, 0, 1) * (w < .7) + .25 * sstep(.9, .1, w)
        A = np.where(d > 0, B_, A)
    return motif(nom, np.clip(A, 0, 1).astype(np.float32))


def matieres_():
    taches()
    tissage()
    motif_ecailles()
    dessin("vague", [([(-.80, -.30), (-.40, .20), (.05, .46), (.45, .30), (.52, -.05), (.25, -.22), (.05, -.05)], [.02, .07, .09, .08, .06, .045, .006], 1), ([(-.85, -.55), (0, -.70), (.85, -.55)], [.01, .05, .01], 1)]
           + [([(-.62, .62), (-.62, .80)], [.04, .04], 1), ([(.70, .66), (.70, .80)], [.03, .03], 1)])
    mats3(eau=S_((.050, .270, .220), lo=.5, hi=1.7), eau2=S_((.018, .098, .100), lo=.45, hi=1.8), voile=S_((.300, .520, .440), lo=.6, hi=1.4), fil=S_((.640, .720, .640)), cuirb=CUIR_((.090, .062, .055)), nage=CUIR_((.050, .080, .105)), ventre_=CUIR_((.330, .270, .245)),
          argent=LAITON_((.400, .430, .410)), argent2=LAITON_((.190, .220, .215)), perle=((.700, .660, .620), dict(rough=.16, metal=.1, lo=.85, hi=1.25, edge=1.0)),
          corne=((.090, .080, .078), dict(rough=.36, edge=1.6, scale=.06, ao=6, bump=.1, cavity=.9)), bec=((.420, .370, .310), dict(rough=.36, edge=1.6, scale=.08, ao=6, bump=.1, cavity=.95)),
          iris=GLOW_((.10, .40, .27)), eclat=GLOW_((1.0, 1.0, 1.0)))
    braise_("lampe", (.10, .74, .50))
    mk("carap", (.022, .046, .066), .34, .10, lo=.40, hi=2.6, edge=2.4, scale=.06, ao=8, bump=.14, cavity=1.0, genre=None)
    mk("crete", (.230, .280, .270), .40, .05, lo=.45, hi=1.9, edge=1.8, scale=.06, ao=7, bump=.14, cavity=1.0, genre=None)
    mk("corail_", (.420, .120, .110), .55, .0, lo=.45, hi=2.1, edge=2.0, scale=.06, ao=7, bump=.30, cavity=1.0, genre=None)
    for n, c in (("nacre1", (.600, .580, .530)), ("nacre2", (.520, .370, .400)), ("nacre3", (.220, .470, .450))):
        mk(n, c, .18, .30, lo=.7, hi=1.3, edge=1.3, scale=.08, ao=5, bump=.04, cavity=.9, genre=None)
    irise("nacre1", (.80, .46, .52), (.36, .72, .66), .70, 1.6, .05)
    irise("nacre2", (.82, .56, .42), (.42, .40, .70), .60, 1.6, .05)
    irise("nacre3", (.30, .74, .60), (.40, .36, .66), .60, 1.7, .05)
    brode("eau", "ecailles", 9.0, (1.9, 2.0, 1.9), None, .0, .85, ton=True)
    brode("eau2", "ecailles", 13.0, (2.1, 2.1, 2.0), None, .0, .7, ton=True)
    brode("voile", "taches", 20.0, (.62, .70, .68), None, .0, .6, ton=True)
    embleme("voile", "vague", (6.2, 46.0), 13.5, (.016, .105, .120), .0, .5)
    for n, c in (("eau", (.22, .55, .46)), ("eau2", (.10, .30, .30)), ("voile", (.56, .74, .66)), ("argent", (.62, .66, .63)), ("argent2", (.40, .44, .43)), ("perle", (.86, .83, .80)), ("carap", (.10, .16, .21)), ("crete", (.46, .53, .51)), ("corail_", (.62, .27, .25)), ("nacre1", (.80, .78, .74)), ("nacre2", (.74, .60, .64)), ("nacre3", (.46, .72, .68)), ("lampe", (.62, 1, .85)), ("nage", (.18, .26, .32)), ("ventre_", (.56, .48, .44)), ("bec", (.64, .58, .50)), ("iris", (.62, .95, .78))):
        M[n].diffuse_color = (*c, 1)


def moucheter(o, clair=1.0, n=170, r=(.45, 1.15), gorge=None, seed=2, sombre=None):
    """Peau de luth : ardoise bleutee, reflets, semis de taches pales, gorge rosee."""
    V = getV(o)
    g = np.random.default_rng(seed)
    C = V[g.integers(0, len(V), n)] + g.normal(0, .2, (n, 3))
    R = g.uniform(*r, n)
    d = np.min(np.linalg.norm(V[:, None] - C[None], axis=2) / R, 1) if len(V) * n < 6e6 else np.concatenate([np.min(np.linalg.norm(q[:, None] - C[None], axis=2) / R, 1) for q in np.array_split(V, 24)])
    q = np.sin(V @ A3(.32, .25, .41) + 1) * .5 + np.sin(V @ A3(-.22, .47, .18) + 2) * .5
    K = melange(np.tile(PEAU * clair, (len(V), 1)), PEAU2 * clair, .45 + .45 * q)
    if gorge is not None:
        K = melange(K, VENTRE, gorge(V))
    K = melange(K, CLAIR * clair, sstep(1.0, .55, d) * .80)
    if sombre is not None:
        K = melange(K, PEAU * .5, sombre(V))
    set_col(o, "peint", np.concatenate([np.clip(K, 0, 1), np.zeros((len(V), 1))], 1).astype(np.float32))
    return o


def lanterne(p, r=3.4, ch=0.0, dirn=(0, 0, -1)):
    """Lampe des abysses : goutte de lumiere dans une cage d'argent, chapeau en coquille. p = point d'accroche."""
    p = np.asarray(p, float)
    L = []
    if ch:
        L += chaine_([p, p - (0, 0, ch * .5), p - (0, 0, ch)], .85, "argent2", .7, 5, 7)
        p = p - A3(0, 0, ch)
    c = p - A3(0, 0, r * 2.05)
    L.append(anneau_(p - (0, 0, r * .18), (1, 0, 0), (0, 0, 1), r * .30, r * .09, "argent", 11, 4))
    L.append(net(lathe([(.05, r * 1.75), (r * .28, r * 1.62), (r * .55, r * 1.25), (r * 1.02, r * .82), (r * 1.10, r * .66), (r * .86, r * .62), (.05, r * .74)][::-1], 10, M["argent"], "chapeau"), 24))
    L.append(net(lathe([(.05, -r * 1.35), (r * .22, -r * 1.22), (r * .62, -r * .86), (r * .70, -r * .70), (.05, -r * .60)], 10, M["argent"], "cul"), 24))
    for q in L[-2:]:
        setV(q, getV(q) + c)
    L.append(net(H.blob(tuple(c), (r * .70, r * .70, r * .86), "lampe", sub=2), 60))
    for i in range(5):
        a = i * TAU / 5 + .3
        d = A3(math.cos(a), math.sin(a), 0)
        L.append(net(tube([c + d * r * .95 + (0, 0, r * .70), c + d * r * 1.02, c + d * r * .62 - (0, 0, r * .78)], r * .075, 4, M["argent"]), 24))
    L.append(net(H.blob(tuple(c - (0, 0, r * 1.62)), (r * .24, r * .24, r * .32), "perle", sub=1), 60))
    return L


def perles(P, r, mat="perle", pas=2.15, grosse=0, sub=1):
    """Rang de perles le long d'une courbe ; une plus grosse toutes les `grosse`."""
    S = spline(np.asarray(P, float), 160)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(S, axis=0), axis=1))])
    n = max(2, int(s[-1] / (r * pas)))
    L = []
    for i, x in enumerate(np.linspace(0, s[-1], n)):
        c = [np.interp(x, s, S[:, a]) for a in range(3)]
        q = r * (1.38 if grosse and i % grosse == grosse // 2 else 1.0)
        L.append(net(H.blob(tuple(c), (q, q, q), mat, sub=sub if q > .92 else 1), 60))
    return L


# ------------------------------------------------------------------ La crosse
def crosse():
    """Crosse de corail rouge : hampe noueuse, grand crochet branchu, une lampe-perle pendue dans la courbe."""
    P = [(0, .5, -84), (0, -.7, -52), (0, .6, -18), (0, -.4, 18), (0, .5, 48), (0, 0, 76)]
    n = 64
    S = spline(np.asarray(P, float), n)
    ph = np.linspace(PI, -.42 * PI, 34)
    R_ = np.interp(ph, [-.42 * PI, 0, PI * .6, PI], [10.5, 13.5, 16.5, 17.5])
    C_ = A3(0, 17.5, 79)
    Q = np.stack([0 * ph + .9 * np.sin(ph * 2.0), C_[1] + np.cos(ph) * R_, C_[2] + np.sin(ph) * R_ * 1.06], 1)
    A_ = np.vstack([S[:-1], Q])
    k_ = np.linspace(0, 1, len(A_))
    r = np.interp(k_, [0, .10, .40, .62, .74, .90, 1], [2.0, 2.4, 2.5, 3.0, 3.6, 2.7, 1.4]) * (1 + .10 * np.sin(k_ * 75) + .07 * np.sin(k_ * 131 + 1))
    L = [fixe(net(tube(A_, r, 9, M["corail_"]), 30))]
    g = np.random.default_rng(4)
    for z in (-70, -61, -34, -27, 27, 33, 44, 57):                                  # noeuds et bourgeons
        a = g.uniform(0, TAU)
        d = A3(math.cos(a), math.sin(a), .25)
        L.append(net(H.blob(tuple(A3(0, 0, z) + d * 1.9), (1.5, 1.5, 1.9), "corail_", sub=1), 30))
    for i, (j_, l, s_, e) in enumerate(((68, 8.5, 1.6, -.5), (74, 11.0, 1.9, .3), (80, 9.0, 1.6, -.3), (86, 10.0, 1.6, .4), (91, 6.5, 1.3, -.3), (95, 5.0, 1.0, .2))):      # branches sur le dehors du crochet
        c = A_[j_]
        d = unit(c - C_) + A3(e, 0, .25)
        L += corail(c + unit(d) * 1.2, unit(d), l, s_, 10 + i, 3 if i % 2 else 2, .62, "hand_r", COR0, COR1, 2 if i in (1, 3) else 1)
    for j_, x in ((40, 1), (52, -1)):                                                # deux rameaux sur la hampe
        L += corail(A_[j_] + (x * 1.4, 0, 0), (x, .5 * x, .9), 5.0, 1.1, 30 + j_, 2, .6, "hand_r", COR0, COR1, 1)
    L += corail(A_[-1], unit(A_[-1] - A_[-4]), 4.5, 1.1, 41, 3, .7, "hand_r", COR0, COR1, 1)
    poignee(L, -12, 12, 2.6, "cuirb", "argent", 2.0, 1.05)
    bagues(L, [(-82, 2.2, 3.4), (-44, 1.5, 3.5), (-14, 1.3, 3.6), (14, 1.3, 3.6), (38, 1.5, 3.8), (64, 1.8, 4.3)], "argent", seg=12)
    L.append(net(lathe([(.05, -95), (1.1, -92.5), (2.5, -87), (2.9, -84), (2.2, -82.5)], 9, M["argent"], "talon", smooth=False), 14))
    q = np.linspace(0, 1, 40)                                                       # rang de perles qui monte en vrille
    L += perles(np.stack([np.cos(q * 4.2 * PI) * 3.4, np.sin(q * 4.2 * PI) * 3.4, 16.5 + q * 20], 1), .80, pas=2.3)
    for s in (1, -1):                                                               # coquilles de nacre a la naissance du crochet
        L += coquille((s * 3.0, .4, 71), (s, 0, .10), (0, 0, -1), 6.4, "nacre1", "argent", 7, .32, .7)
        L += [net(x, 22) for x in cabochon((s * 4.6, 0, 66.0), 1.2, 1.2, "perle", "argent", (s, 0, 0), .9, 12, .35)]
    # Lampe-perle : trois arceaux d'argent, coquille au-dessus
    c = C_ + A3(0, -.5, -1.5)
    h = c + A3(0, 0, 16.4)
    L += chaine_([h, h - (0, 0, 3.4), h - (0, 0, 7.0)], 1.0, "argent", .7, 5, 5)
    L.append(net(H.blob(tuple(c), (6.9, 6.9, 6.9), "lampe", sub=3), 60))
    for i in range(3):
        a = i * PI / 3 + .2
        d = A3(math.cos(a), math.sin(a), 0)
        t = np.linspace(-PI / 2, 1.5 * PI, 25)
        L.append(net(tube([c + (d * math.cos(x) + A3(0, 0, math.sin(x))) * 7.5 for x in t], .48, 5, M["argent"]), 24))
    L.append(net(tube([c + A3(math.cos(x), math.sin(x), 0) * 7.6 for x in np.linspace(0, TAU, 25)], .56, 5, M["argent2"]), 24))
    for z, s in ((7.4, 1), (-7.4, -1)):
        q = net(lathe([(.05, 2.4), (1.1, 1.8), (2.6, .2), (3.0, -.8), (2.0, -1.0), (.05, -.6)][::-1], 10, M["argent"], "calotte"), 24)
        setV(q, getV(q) * (1, 1, s) + c + A3(0, 0, z))
        if s < 0:
            q.data.flip_normals()
        L.append(q)
    L.append(net(H.blob(tuple(c - (0, 0, 11.2)), (1.1, 1.1, 1.6), "perle", sub=1), 60))
    ruban_(L, (0, -2.4, 62), 26, 2.2, "voile", "argent", 1, (.1, -.5, -.9))
    ruban_(L, (0, -2.0, 62), 18, 1.8, "eau", "argent", 2, (-.2, -.7, -.9))
    return L


def arme_seule():
    return crosse()


def vues_arme(c, h):
    return [("a", 0, 4, 560, (900, 900), c), ("b", 40, 14, 560, (900, 900), c), ("c", 0, 6, 190, (900, 900), (0, 8, 74))]


# ------------------------------------------------------------------ La tete
def tete_luth():
    """Vieille tortue luth : crane haut et etroit, grands yeux doux aux paupieres lourdes, rides, bec use, coiffe en coquille. Bec vers -Y, repere local."""
    v = Vol((-13, -23, -16), (13, 16, 15), .28)
    w = v.new()
    w.add(ell((0, 2.8, 2.6), (7.7, 9.6, 8.1)))
    w.add(limb([(0, -3, 1.8), (0, -8.6, -.4), (0, -12.6, -2.4)], [6.6, 5.4, 4.1]), 2.6)
    w.add(limb([(0, 1, -5.8), (0, -6.4, -7.2), (0, -11.2, -7.2)], [5.4, 4.1, 2.8]), 1.3)
    w.add(mir(ell((4.9, -.6, -2.8), (3.6, 5.8, 4.8))), 2.0)
    w.add(mir(limb([(1.6, -8.6, 5.8), (4.8, -7.6, 5.7), (8.0, -2.4, 3.9)], [1.1, 1.7, 1.2])), 1.0)      # arcade qui tombe vers la tempe : regard bon
    w.sub(mir(ell((5.0, -8.1, 1.7), (2.35, 2.3, 1.95))), .7)
    w.sub(mir(limb([(0, -16.4, -5.6), (3.0, -12.8, -5.7), (5.6, -7.0, -5.3), (7.4, -2.0, -3.4)], [.42, .46, .42, .10])), .4)      # commissure qui remonte : elle sourit presque
    w.sub(mir(ell((1.5, -16.4, -1.3), (.55, 1.2, .45))), .3)
    for s in (1, -1):
        for i in range(3):                                                         # poches sous les yeux
            w.sub(limb([(s * 2.4, -10.8 + .3 * i, -.4 - 1.25 * i), (s * 4.9, -10.2 + .5 * i, -1.5 - 1.35 * i), (s * 7.5, -6.2 + .7 * i, -.5 - 1.25 * i)], [.14, .52 - .06 * i, .14]), .30)
        for q in (-1, 0, 1, 2):                                                    # pattes d'oie
            w.sub(limb([(s * 7.0, -5.6, 1.4 + q * .7), (s * 8.4, -2.0, 1.2 + q * 1.7), (s * 8.4, 1.0, .8 + q * 2.4)], [.38, .42, .10]), .30)
        for i in range(3):                                                         # joues qui pendent
            w.sub(limb([(s * (6.4 + .3 * i), -6.6 + 2.4 * i, -4.4 - .3 * i), (s * (6.6 + .2 * i), -5.4 + 2.4 * i, -7.4), (s * 4.6, -4.6 + 2.4 * i, -10.2)], [.12, .50, .14]), .35)
    for i in range(3):                                                             # front plisse
        w.sub(limb([(-5.0, -7.6 + 1.2 * i, 6.6 + 1.0 * i), (0, -8.6 + 1.7 * i, 4.6 + 1.6 * i), (5.0, -7.6 + 1.2 * i, 6.6 + 1.0 * i)], [.10, .46, .10]), .30)
    for i in range(2):                                                             # et le dessus du nez
        w.sub(limb([(-2.8, -11.4 - 1.5 * i, 2.0 - 1.3 * i), (0, -11.8 - 1.5 * i, 2.8 - 1.4 * i), (2.8, -11.4 - 1.5 * i, 2.0 - 1.3 * i)], [.08, .36, .08]), .30)
    v.nu = w.D
    o = v.mesh(w.D, M["crin"], 7700)
    tailler(o, 1.9, .5, 15, 5, lambda P: sstep(3.6, 2.4, np.hypot(np.abs(P[:, 0]) - 5.0, P[:, 2] - 1.7)) * (P[:, 1] < -4))
    moucheter(o, 1.75, 170, (.35, 1.05), lambda p: np.maximum(sstep(-3.6, -7.0, p[:, 2]) * .85, sstep(-8.8, -12.4, p[:, 1]) * .55), 3, lambda p: sstep(2.7, 1.7, np.hypot(np.abs(p[:, 0]) - 5.0, (p[:, 2] - 1.7) * 1.15)) * (p[:, 1] < -5) * .9)
    T = [net(o, 22)]
    # Bec : etui de corne use, deux petites pointes comme chez les luths
    b = v.new()
    b.add(limb([(0, -5.0, -2.0), (0, -10.4, -2.8), (0, -13.4, -3.8), (0, -14.8, -5.2)], [6.65, 5.60, 4.1, 2.1]))
    b.D = smax(b.D, B(v, v.Y + 7.4 - .30 * np.abs(v.X)), .6)
    b.D = smax(b.D, B(v, v.Z + 4.2 - .95 * np.maximum(-v.Y - 11.2, 0) + .035 * v.X ** 2), .5)      # la corne ne monte haut qu'a la pointe
    b.D = smax(b.D, B(v, (-5.6 - 1.0 * np.exp(-((np.abs(v.X) - 1.5) / .8) ** 2) * (v.Y < -11) + .5 * np.exp(-(v.X / .6) ** 2) * (v.Y < -11)) - v.Z), .3)
    T.append(net(tailler(v.mesh(b.D.astype(np.float32), M["bec"], 2200), 2.6, .5, 14, 3), 22))
    b = v.new()
    b.add(limb([(0, -6.0, -6.9), (0, -10.6, -7.0), (0, -13.4, -6.7)], [4.5, 3.2, 1.4]))
    b.D = smax(b.D, B(v, v.Z + 6.3), .4)
    b.D = smax(b.D, B(v, v.Y + 8.6 - .4 * np.abs(v.X)), .5)
    T.append(net(tailler(v.mesh(b.D.astype(np.float32), M["bec"], 800), 2.4, .6, 14, 5), 22))
    for s in (1, -1):
        T += oeil65((s * 4.85, -7.75, 1.65), (s * .58, -.81, .03), 1.95, "iris", .42, 1.0, (25, -26, -24, PEAU2 * 1.5), .76)
        for i, (x, y, z) in enumerate(((6.6, -7.0, -3.0), (7.5, -4.4, -2.4), (8.0, -1.6, -1.6))):      # marques de pretresse : trois points de lumiere
            q = v.onto(w.D, [(0, y, z)], (s, 0, 0), .05)[0]
            T += [net(x_, 0) for x_ in cabochon(tuple(q), .52 - .08 * i, .52 - .08 * i, "lampe", None, (s, -.25, 0), .28, 9)]
    # Plaques de corne au sommet et vers la nuque
    for i, (x, y, a) in enumerate(((2.6, -2.4, 2.1), (-2.6, -2.4, 2.1), (0, 1.6, 2.6), (4.8, 1.8, 2.2), (-4.8, 1.8, 2.2), (0, 7.2, 2.5), (4.6, 6.8, 2.0), (-4.6, 6.8, 2.0))):
        p = v.onto(w.D, [(x, y, 0)], (0, 0, 1), .1)[0]
        n_ = unit(p - A3(0, 2.8, -2))
        T += [net(q, 24) for q in cabochon(tuple(p), a, a * .9, "carap" if i % 3 else "crete", None, tuple(n_), .7, 7)]
    # Coiffe : bandeau d'argent, grande coquille dressee, perles qui pendent aux tempes
    az = np.linspace(-1.9, 1.9, 25)
    C = A3(0, 2.6, 5.4)
    N = np.stack([np.sin(az), -np.cos(az), .42 + .0 * az], 1)
    d_ = rayons(v, w.D, C, N, .35, 18)
    F = C + unit(N) * d_[:, None]
    T.append(net(tube(F, .72, 7, M["argent"]), 24))
    T.append(net(tube(F + (0, .5, 1.5), .42, 5, M["argent2"]), 24))
    for i in range(2, 23, 2):
        n_ = unit(N[i])
        T += [net(q, 24) for q in cabochon(tuple(F[i] + n_ * .5), .62 if i != 12 else 1.5, .62 if i != 12 else 1.9, "perle" if i != 12 else "lampe", None if i != 12 else "argent", tuple(n_), .5 if i != 12 else 1.0, 9 if i != 12 else 16, .45)]
    T += coquille((0, 3.6, 14.6), (0, -1, .22), (0, -.16, -1), 12.4, "nacre1", "argent", 9, .26, .8)
    vo = lambda u, w: (np.sin((u * 2 - 1) * 1.25) * (9.0 + 1.6 * w), 2.6 + np.cos((u * 2 - 1) * 1.25) * (9.7 + 1.8 * w) + .5 * np.sin(u * 32) * w, 9.6 - (16.0 - 5.0 * np.abs(u * 2 - 1) ** 2) * w)
    T.append(net(coque(grille(vo, 10, 25), "voile", "argent", (0, 2, 0), .5, .7, .14, .12, 0, 20, 7, False, (0, 1, 1, 1), True, angle=40), 40))      # voile court sur la nuque
    T += perles([(np.sin(a) * 10.3, 2.6 + np.cos(a) * 11.1, 4.6 - 2.4 * np.cos(a * 1.2)) for a in np.linspace(-1.25, 1.25, 11)], .55, pas=2.6, grosse=5)
    for s in (1, -1):
        T += coquille((s * 7.6, 3.2, 8.4), (s * .55, -.85, .2), (-s * .75, 0, -.8), 6.0, "nacre3", "argent", 6, .30, .6)
        p = F[4 if s < 0 else 20]
        for i, (dy, l) in enumerate(((-.6, 11.5), (1.0, 14.5), (2.6, 9.5))):
            q = p + A3(s * .9, dy, -.4)
            T += perles([q, q + (s * 1.3, 0, -l * .4), q + (s * 1.5, .3, -l)], .50 + .06 * (i == 1), pas=2.3, grosse=5)
            T.append(net(H.blob(tuple(q + (s * 1.5, .3, -l - 1.2)), (.62, .62, 1.1), "argent" if i != 1 else "lampe", sub=1), 40))
    log("tete")
    return v, T


# ------------------------------------------------------------------ La carapace
class Luth:
    """Carapace en goutte : u = -1..1 (largeur), v = 0 (haut) .. 1 (pointe)."""
    W = ([0, .05, .15, .30, .48, .68, .86, 1.0], [15.5, 21.0, 26.5, 28.5, 26.0, 18.0, 8.6, 1.0])
    Y = ([0, .15, .35, .60, .80, 1.0], [13.0, 11.5, 11.5, 14.5, 19.5, 26.0])
    H_ = ([0, .10, .30, .55, .80, 1.0], [4.0, 9.5, 14.5, 12.5, 7.0, 1.0])
    ZT, ZB = 163.0, 58.0

    def __call__(s, u, v, off=0.0, plat=0.0):
        u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float))
        w, y, h = (np.interp(v, *q) for q in (s.W, s.Y, s.H_))
        z = s.ZT - (s.ZT - s.ZB) * v - 2.6 * u ** 2 * np.clip(1 - v * 3, 0, 1)
        P = np.stack([u * w, y + h * (1 - plat) * np.clip(1 - np.abs(u) ** 2.3, 0, 1) ** .62 - 2.0 * plat, z], -1)
        if np.any(off):
            P = P + s.n(u, v) * np.asarray(off, float)[..., None] if np.ndim(off) else P + s.n(u, v) * off
        return P

    def n(s, u, v):
        u, v = np.clip(u, -.95, .95), np.clip(v, .02, .97)
        a, b = s(u + .02, v) - s(u - .02, v), s(u, v + .012) - s(u, v - .012)
        N = unit(np.cross(b, a))
        return np.where(N[..., 1:2] < 0, -N, N)


def carapace_(o):
    S = Luth()
    U, V = np.meshgrid(np.sin(np.linspace(-PI / 2, PI / 2, 33)), np.linspace(0, 1, 30))
    D = (0, -12, 112)
    o.append(tag(fixe(coque(S(U, V), "carap", None, D, 1.4, .4, .1, .1, 0, 26, 20, False, (0, 0, 0, 0), True, angle=40)), "chest"))
    o.append(tag(fixe(coque(S(U * .985, V, 0, 1.0), "ventre_", None, (0, 60, 112), .8, .4, .1, .1, 0, 12, 14, False, (0, 0, 0, 0), True, angle=40)), "chest"))
    # Marqueterie : ecailles sombres, et des nacres qui coulent en vague d'une arete a l'autre
    r = np.random.default_rng(7)
    J = r.random((16, 12))

    def mt(i, j_):
        x, y = (j_ + .5) / 12 * 2 - 1, (i + .5) / 16
        f = np.sin(y * 8.0 + x * 2.6 - .6) + .45 * np.sin(x * 5 - y * 3)
        if f > -.10 and J[i, j_] > .10:                                              # la nacre du milieu est claire, celle du bord tire au vert et au rose
            return "nacre1" if f > .55 else ("nacre3" if J[i, j_] > .45 else "nacre2")
        return "carap" if J[i, j_] < .88 else "crete"
    o += tuiles(lambda u, v: S((u * 2 - 1) * .955, .025 + .945 * v, 1.2), 16, 12, mt, .10, 1.7, .15, D, True, .34, "chest", 18)
    t = np.linspace(.012, .985, 27)
    for i in range(5):                                                              # cinq aretes fines
        u = (-1 + i / 2) * .97
        k = 1 - abs(i - 2) / 2
        P = S(np.full(27, u), t, 1.9 + 1.1 * k)
        rr = (1.05 + .55 * k) * np.interp(t, [0, .06, .4, .85, 1], [.55, 1, 1, .7, .3]) * (1 + .26 * (np.arange(27) % 3 == 1))
        o.append(tag(fixe(net(tube(P, rr, 6, M["crete"]), 34)), "chest"))
        for j_ in range(1, 26, 3 if i == 2 else 6):                                  # dents usees
            n = S.n(u, t[j_])
            p = P[j_] + n * rr[j_] * .7
            o.append(tag(net(pointe([p, p + n * 1.1 - (0, 0, .5), p + n * 1.6 - (0, 0, 1.6)], rr[j_] * .85, .06, "crete", 4, 5, None, [1, .7, .05]), 24), "chest"))
    for v_, a in ((.14, 2.3), (.30, 2.9), (.47, 2.6), (.63, 2.1), (.77, 1.6)):         # lampes serties dans l'arete du milieu
        n = S.n(0.0, v_)
        o += [tag(net(q, 24 if i else 40), "chest") for i, q in enumerate(cabochon(tuple(S(0.0, v_, 3.4)), a, a * 1.25, "lampe", "argent", tuple(n), 1.5, 16, .7))]
    for u, v_, a in ((-.52, .22, 1.5), (.50, .36, 1.7), (-.48, .52, 1.4), (.54, .16, 1.3)):
        n = S.n(u, v_)
        o += [tag(net(q, 24 if i else 40), "chest") for i, q in enumerate(cabochon(tuple(S(u, v_, 2.6)), a, a, "lampe", "argent", tuple(n), 1.0, 12, .55))]
    # Lisere d'argent, perles prises dessus
    t = np.linspace(0, 1, 26)
    B_ = np.concatenate([S(np.full(26, -1.0), t[::-1]), S(np.linspace(-1, 1, 11)[1:-1], np.zeros(9)), S(np.full(26, 1.0), t)])
    o.append(tag(fixe(net(tube(B_, 1.15, 7, M["argent"]), 30)), "chest"))
    o.append(tag(net(H.blob(tuple(S(0.0, 1.0) - (0, 0, 1.6)), (1.8, 1.8, 2.8), "argent", sub=2), 40), "chest"))
    # Corail : une grande branche a gauche qui porte trois lampes, une petite a droite
    for P, rr, la, sd in (([S(.62, .03), (20.5, 18.0, 172), (26.5, 15.0, 184), (35.0, 9.0, 189), (42.5, 4.0, 186)], (3.0, 2.5, 2.1, 1.6, .9), ((.60, 3.4, 5.0), (.80, 4.2, 2.6), (.985, 3.2, 1.6)), 3),
                          ([S(-.86, .16), (-31.0, 17.0, 152), (-36.5, 12.5, 160), (-39.5, 6.0, 161)], (2.6, 2.1, 1.7, .9), ((.97, 3.6, 2.2),), 8)):
        Q = spline(np.asarray([tuple(p) for p in P], float), 26)
        x = np.linspace(0, 1, 26)
        o.append(tag(fixe(net(tube(Q, np.interp(x, np.linspace(0, 1, len(rr)), rr) * (1 + .10 * np.sin(x * 40)), 8, M["corail_"]), 30)), "chest"))
        o.append(tag(net(tailler(H.blob(tuple(Q[0]), (4.0, 2.8, 4.6), "corail_", sub=2), 2.4, .8, 14, sd), 24), "chest"))
        for i, (j_, l) in enumerate(((5, 7.5), (10, 9.5), (14, 7.0), (19, 7.5), (23, 4.5))):
            d = unit(Q[j_] - Q[j_ - 2])
            e = unit(np.cross(d, (.2, 1, .1)) * (1 if i % 2 else -1) + A3(0, .5 * (-1) ** i, .75))
            o += corail(Q[j_], e, l, float(np.interp(x[j_], np.linspace(0, 1, len(rr)), rr)) * .72, sd * 10 + i, 3 if i == 1 else 2, .62, "chest", COR0, COR1, 2 if i == 1 else 1)
        for t_, r_, ch in la:
            p = Q[int(t_ * 25)]
            o += tags(lanterne(p - (0, 0, 1.0), r_, ch), "chest")
    return S


# ------------------------------------------------------------------ Le champion
def nappe(G):
    """Surface echantillonnee -> fonction (u, v) lisse."""
    n, m = G.shape[:2]

    def f(u, v):
        x, y = np.clip(np.asarray(u, float), 0, 1) * (m - 1), np.clip(np.asarray(v, float), 0, 1) * (n - 1)
        i, j_ = np.minimum(y.astype(int), n - 2), np.minimum(x.astype(int), m - 2)
        a, b = (y - i)[..., None], (x - j_)[..., None]
        P = (G[i, j_] * (1 - b) + G[i, j_ + 1] * b) * (1 - a) + (G[i + 1, j_] * (1 - b) + G[i + 1, j_ + 1] * b) * a
        return P[..., 0], P[..., 1], P[..., 2]
    return f


def champion79():
    reset()
    rig("Quinn")
    axes_main()
    matieres_()
    bd.PLANS.clear()
    bd.PLANS.update(cuirb=6.0)
    o = []
    k = Chair(o, "femme", {"pelvis": 1.12, "spine": 1.18, "chest": 1.12, "clav": 1.10, "neck": 1.25, "upper": 1.16, "fore": 1.20, "mi": 1.16, "hand": 1.16, "thigh": 1.10, "shin": 1.14, "foot": 1.2, "toes": 1.25})
    v, T = tete_luth()
    T = [tag(place(q, tuple(TE), (4, 0, 0), 1.0), "head") for q in T]
    tv, D = grosse_betes(k, [(limb([(0, 4.5, 143), (0, 1.0, 153), (0, -3.0, 163)], [10.5, 8.2, 7.2]), 4), (ell((0, -3.0, 110), (13.2, 11.2, 18)), 6)], (-40, -36, 72), (40, 32, 168), 9)
    # Cou plisse, bras, jambes
    w = tv.new()
    w.D = D.copy()
    for i, (z, y) in enumerate(((147.5, -7.5), (151, -8.5), (154.5, -9.6), (158, -10.6), (161, -11.4))):
        w.sub(limb([(-10, 5, z + 5), (-7.4, y + 4.5, z + 1.5), (0, y - .6, z - 1), (7.4, y + 4.5, z + 1.5), (10, 5, z + 5)], [.55] * 5), .9)
    q = tv.mesh(np.where(B(tv, tv.Z) > 134, w.D, 9).astype(np.float32), M["crin"], 4200)
    o.append(tag(net(moucheter(tailler(q, 3.4, .35, 14, 2), 1.1, 110, (.6, 1.4), lambda p: sstep(-2, -9, p[:, 1]) * .7), 24), "auto"))
    for zone, garde, tr, cap, sd in ((BRAS + AVANT, None, .30, 2.6, 3), (CUISSE + TIBIA, lambda p: p[:, 2] < 88, .20, 3.6, 4), (PIED + TIBIA, lambda p: p[:, 2] < 14, .42, 2.6, 6)):
        q = k.peau(zone, garde, "crin", nom="membre")
        apply_mod(q, "DECIMATE", ratio=tr)
        o.append(tag(net(moucheter(tailler(q, cap, .4, 14, sd), 1.45, 150, (1.0, 2.3), None, sd), 24), "auto"))
    ti = lambda i, j_: ("carap", "nacre3", "carap", "crete", "carap")[(i * 3 + j_ * 2) % 5]      # plaques sur les tibias et le haut des bras
    for a_, b_, vv, F_, t0, t1, th0, th1, n_, m_, tg in ((k.p, k.g, k.vj, k.L, .84, .26, -.95, 1.05, 7, 5, "calf_l"), (k.b, k.a, k.vb, k.A, .74, .46, .1, 2.6, 3, 5, "upperarm_l"), (k.b, k.a, k.vb, k.A, .30, .08, .1, 2.6, 3, 5, "upperarm_l")):
        U, W = np.meshgrid(np.linspace(th0, th1, 17), np.linspace(t0, t1, 14))
        G = enroule(vv, F_, a_, b_, U, W, .35, 18, .8)
        for q in tuiles(nappe(G), n_, m_, ti, .10, .75, .20, tuple((a_ + b_) / 2), True, .40, tg, 20):
            k.membre(q, tg)
    for c_, p_ in ((1, False), (-1, True)):
        L = patte_(k, c_, PEAU2 * 1.2, "corne", .40, 2.4, .72, poing_=p_)
        o += L
        moucheter(L[0], 1.2, 60, (.3, .7), None, 9)
    for x, r_ in ((-3.0, 1.1), (.2, 1.3), (3.4, 1.1)):                               # ongles et palmure du pied
        k.membre(net(pointe([(k.e[0] + x * 1.1, k.e[1] - 4.6, 3.0), (k.e[0] + x * 1.35, k.e[1] - 7.2, 2.3), (k.e[0] + x * 1.45, k.e[1] - 8.8, 1.1)], r_, .2, "bec", 7, 6, None, [.8, 1, .3], 14), 20), "foot_l")
    log("peau")
    nageoires_(o, k)
    robe_(o, k, tv, D)
    carapace_(o)
    parure_(o, k, tv, D)
    o += [to_hand(q, -1) for q in incline(crosse(), vers_main(unit(A3(-.13, -.10, .98))))]
    log("corps")
    return o, T


def nageoires_(o, k):
    """Longues nageoires sous l'avant-bras, rayees de cartilage, tachees de clair ; bracelets de nacre."""
    d = unit(k.b - k.c)
    ex = A3(.60, .72, .30)
    ex = unit(ex - d * (ex @ d))
    pr = lambda u: np.interp(u, [0, .10, .35, .62, .85, 1], [.12, .42, .88, 1.0, .72, .20])

    def f(u, w):
        A_ = k.c + d * ((-.02 + .98 * u) * np.linalg.norm(k.b - k.c))[..., None]
        l = 17.0 * pr(u) * (1 - .05 * np.cos(u * 34))
        q = A_ + ex * (3.0 + l * w)[..., None] + d * (9.0 * w ** 1.5 * (.4 + u))[..., None] + np.cross(d, ex) * (1.1 * np.sin(u * 17) * w + 2.0 * w ** 2)[..., None]
        return q[..., 0], q[..., 1], q[..., 2]
    G = grille(f, 12, 30)
    k.membre(fixe(coque(G, "nage", "voile", tuple(k.c + d * 12 - np.cross(d, ex) * 50), .55, .9, .14, .12, 0, 30, 8, False, (0, 1, 1, 1), True, angle=40)), "lowerarm_l")
    for u in np.linspace(.10, .92, 6):                                              # rayons
        P = np.stack(f(np.full(9, u), np.linspace(0, .95, 9)), 1)
        k.membre(net(tube(P, np.linspace(.85, .28, 9), 5, M["crete"]), 30), "lowerarm_l")
    g = np.random.default_rng(3)
    for i in range(12):
        u, w = g.uniform(.12, .9), g.uniform(.25, .85)
        p = np.array([float(x) for x in f(np.array(u), np.array(w))])
        k.membre(net(H.blob(tuple(p), (g.uniform(.6, 1.15),) * 2 + (1.0,), "voile", sub=1), 60), "lowerarm_l")
    lames_bras(k, "nacre1", "argent", .10, .62, 3, 1.1, 1.35, bord=.6, pt=1.6)
    for t in (.06, .66):
        anneau_membre(k, k.vb, k.A, k.c, k.b, t, 1.3, 1.2, "argent", "argent2", .8, .4, "lowerarm_l", "lr", 24)
    e = unit(k.a - k.b)                                                             # bracelet de perles au bras
    x = unit(np.cross(e, (0, 1, 0)))
    y = np.cross(e, x)
    for t in (.36, .42):
        c = k.b + (k.a - k.b) * t
        th = np.linspace(0, TAU, 21)[:-1]
        N = x * np.cos(th)[:, None] + y * np.sin(th)[:, None]
        r = rayons(k.vb, k.A, c, N, .55, 14)
        for p in c + N * r[:, None]:
            k.membre(net(H.blob(tuple(p), (.85, .85, .85), "perle", sub=1), 60), "upperarm_l")


def robe_(o, k, tv, D):
    """Robe de pretresse : corsage d'ecailles, pelerine, haut col, jupe longue fendue a gauche, tablier d'ecailles, etole brodee."""
    q, G = tronc(k, D, -PI, PI, lambda a: 141.0 - 7.0 * np.exp(-(a / .5) ** 2), 95, "eau2", "argent", 1.0, 0, 57, 14, (1, 0, 0, 0), .7, .9, None, "auto")
    o.append(q)
    corps = q
    a = np.linspace(-PI, PI, 73)[None]
    z = np.linspace(0, 1, 24)[:, None]
    zt = 137.0 - 8.0 * np.exp(-(a / .55) ** 2)
    G = enroule(tv, D, (0, -1, 70), (0, -1, 170), a + 0 * z, (zt + (97.5 - zt) * z - 70) / 100, 2.2, 36, 1.0, True)
    g = np.random.default_rng(5).random((40, 60))
    teinte = lambda i, j_: "nacre3" if g[i, j_] > .90 else ("voile" if g[i, j_] > .74 else ("eau2" if g[i, j_] < .16 else "eau"))
    o += tuiles(nappe(G), 12, 30, teinte, .06, 1.0, .20, (0, -1, 116), True, .42, "auto", 20)
    # Pelerine : trois rangs d'ecailles plus grandes sur une doublure sombre
    pel = lambda u, s, e=0.0: pelerine(u, s, e, .6)
    G = grille(lambda u, w: pel(u, 1.5 + 14.8 * w, .3), 9, 61)
    o.append(tag(fixe(coque(G[:, :-1], "eau2", "argent", (0, 0, 120), .8, .9, .2, .16, 0, 44, 6, True, (0, 1, 0, 0), True, angle=40)), "auto"))
    for r_ in range(4):
        s0, s1 = 1.8 + 3.7 * r_, 7.0 + 3.7 * r_
        o += tuiles(lambda u, w, s0=s0, s1=s1, r_=r_: pel((u + .5 * (r_ % 2) / 26) % 1.0 if np.ndim(u) == 0 else u, s0 + (s1 - s0) * w, 1.6 + .9 * w - .9 * (1 - w)), 1, 26, lambda i, j_, r_=r_: teinte(r_ + 20, j_), .05, .9, .20, (0, 0, 125), False, .40, "auto", 20)
    o.append(col_montant(147, 163.5, 10.2, 13.0, "eau2", "argent", y=1.4, ouv=1.7, ep=.8, bord=.9, t="neck", doublure="voile"))
    # Jupe longue
    prof = [(14.6, 99), (18.4, 90), (21.4, 70), (25.0, 42), (28.5, 11)]
    fes = lambda a: .3 - 1.25 * (np.sin(a * 12 + .6) + .27 * np.sin(a * 24 + 1.2))    # plis couches d'un seul cote : pas de liseres blancs
    ond = lambda P: .32 * np.clip((99 - P[:, 2]) / 88, 0, 1) ** 1.4
    o.append(fixe(jupe(prof, 9, .9, "eau", "argent", 1.15, .92, .90, -1.6, 4, .7, 1.4, 24, 120, "eau2", (.9, .4), fes, .32, nv=11, nu=66)))
    o[-1] = net(o[-1], 62)                                                          # plis ronds
    prof2 = [(15.4, 98.5), (19.6, 90), (23.2, 74), (26.4, 56)]
    o.append(fixe(jupe(prof2, 9, .8, "eau2", "argent", 1.7, .92, .90, -1.6, 4, .6, 1.2, 18, 110, "voile", None, lambda a: 3.6 * np.abs(np.sin(a * 6.5)) - 9 * dos_(a), .17, nv=8, nu=62)))
    R = spline([(r, 0, z_) for r, z_ in prof2], 30)

    def tb(u, w):
        a = .92 + .52 + (TAU - 1.04) * u
        z_ = 98.0 - 23.0 * w
        r = np.interp(-z_, -R[:, 2], R[:, 0]) + 2.0 + 1.2 * w
        return np.sin(a) * r, -1.6 - np.cos(a) * r * .90, z_
    for q in tuiles(tb, 7, 30, lambda i, j_: teinte(i + 28, j_), .06, 1.0, .20, (0, -1.6, 86), True, .42, "skirt", 20):
        o.append(tag(q, "skirt", ond))
    # Etole claire devant, brodee d'une vague, terminee par des coquilles
    rz = lambda z_: np.interp(-z_, [-p[1] for p in prof], [p[0] for p in prof])
    et = lambda u, w: ((u * 2 - 1) * (4.8 + 2.6 * w) - 1.0 * w, -1.6 - np.interp(-(97 - 74 * w), [-98.5, -90, -74, -56, -42, -11], [15.4, 19.6, 23.2, 26.4, 26.6, 28.5]) * .90 - 4.4 - .6 * w + .020 * ((u * 2 - 1) * 7) ** 2 + .5 * pli(u * 7) * w, 97 - (70 + 7 * (1 - np.abs(u * 2 - 1))) * w)
    o.append(fixe(pan(et, "voile", "argent", 22, 15, .6, 1.0, (0, 30, 60), "skirt", ond, (0, 1, 1, 1), "eau2", (.8, .35), 8, 15)))
    for u in (.08, .5, .92):
        p = A3(*[float(x) for x in et(np.array(u), np.array(.985))])
        o += [tag(net(q, 26), "skirt", ond) for q in coquille(p + (0, -.9, -1.6), (0, -1, .05), (0, 0, 1), 2.7, "nacre1" if u == .5 else "nacre2", "argent", 5, .30, .4)]
    return corps


def dos_(a):
    return np.clip(-np.cos(a), 0, 1) ** 2


def parure_(o, k, tv, D):
    """Colliers de perles, pendentif-lampe, ceinture de nacre, chapelets, chevillieres."""
    pt = lambda x, z_, e: tv.onto(D, [(x, 0, z_)], (0, -1, 0), e)[0]
    L = []
    for x1, z1, zb, r, gr, e in ((8.0, 146.5, 139.5, .95, 0, 2.6), (10.5, 145.5, 133.5, 1.15, 6, 3.3), (13.0, 143.5, 125.5, 1.25, 5, 3.8)):
        X = np.linspace(-x1, x1, 15)
        L += perles([pt(x, zb + (z1 - zb) * (abs(x) / x1) ** 1.9, e) for x in X], r, pas=2.05, grosse=gr, sub=2 if gr else 1)
    p = pt(0, 129.0, 4.6)
    L += coquille(p + (0, -.8, 0), (0, -1, .10), (0, 0, 1), 5.6, "nacre1", "argent", 7, .30, .7)
    L += [net(q, 24) for q in cabochon(tuple(p + (0, -2.9, .6)), 1.9, 2.3, "lampe", "argent", (0, -1, .1), 1.3, 14, .5)]
    o += tags(L, "chest")
    q, G = tronc(k, D, -PI, PI, 101.5, 94.5, "argent2", "argent", 3.0, 0, 57, 4, (1, 1, 0, 0), .8, 1.0, None, "pelvis")
    o.append(q)
    for i in range(17):                                                             # plaques de nacre sur la ceinture
        a = -PI + (i + .5) * TAU / 17
        if abs(a) < .25:
            continue
        p = enroule(tv, D, (0, -1, 70), (0, -1, 170), np.array([[a]]), np.array([[(98.0 - 70) / 100]]), 4.2, 36, 0)[0, 0]
        n = unit(A3(math.sin(a), -math.cos(a), 0))
        o += [tag(net(x, 22), "pelvis") for x in cabochon(tuple(p), 1.9, 2.3, ("nacre1", "nacre2", "nacre3")[i % 3], "argent", tuple(n), .8, 8, .4)]
    c = tv.onto(D, [(0, 0, 97.5)], (0, -1, 0), 4.6)[0]
    o += tags(coquille(c + (0, -.6, 0), (0, -1, .05), (0, 0, 1), 6.6, "nacre3", "argent", 9, .30, .8), "pelvis")
    o += tags([net(x, 24) for x in cabochon(tuple(c + (0, -3.0, 1.0)), 1.7, 1.7, "perle", "argent", (0, -1, .1), 1.3, 14, .45)], "pelvis")
    ond = lambda P: .30 * np.clip((97 - P[:, 2]) / 60, 0, 1) ** 1.4
    for a0, a1, dz in ((-1.35, -.42, 11), (-1.35, -.55, 17), (.45, 1.30, 9)):         # guirlandes de perles sur la hanche
        X = np.linspace(0, 1, 9)
        A_ = a0 + (a1 - a0) * X
        z_ = 94.0 - dz * (1 - (2 * X - 1) ** 2)
        r = np.interp(-z_, [-98.5, -90, -74], [15.4, 19.6, 23.2]) + 4.0
        o += tags(perles(np.stack([np.sin(A_) * r, -1.6 - np.cos(A_) * r * .90, z_], 1), .85, pas=2.15, grosse=6), "skirt", ond)
    p = A3(math.sin(-1.15) * 24.5, -1.6 - math.cos(-1.15) * 24.5 * .90, 92)              # petite lampe de priere a la hanche droite
    o += tags(lanterne(p, 3.0, 5.0), "skirt", ond)
    for x_, l in ((1.05, 26), (1.22, 20)):                                          # algues seches et tablettes
        p = A3(math.sin(x_) * 24.0, -1.6 - math.cos(x_) * 24.0 * .90, 93)
        o.append(tag(meche4([p, p + (.6, -.6, -l * .3), p + (1.6, -.4, -l * .7), p + (1.2, .6, -l)], 1.3, A3(.030, .110, .070), A3(.150, .300, .130), 12, (.5, .9, 1.1, .8, 1.0, .6, .03), dehors=(1, -.6, .2), ep=.22, vrille=.6), "skirt", ond))
    e = unit(k.g - k.p)
    for t, r in ((.13, .95), (.19, .95), (.52, .8)):                                # chevilles
        c = k.p + (k.g - k.p) * t
        x = unit(np.cross(e, (0, 1, 0)))
        y = np.cross(e, x)
        th = np.linspace(0, TAU, 19)[:-1]
        N = x * np.cos(th)[:, None] + y * np.sin(th)[:, None]
        for p in c + N * rayons(k.vj, k.L, c, N, .6, 14)[:, None]:
            k.membre(net(H.blob(tuple(p), (r, r, r), "perle", sub=1), 60), "calf_l")
    anneau_membre(k, k.vj, k.L, k.p, k.g, .16, 1.5, 1.0, "argent", "argent2", .8, .4, "calf_l", "lr", 24)
    for q in coquille(k.g + (.4, -7.6, 1.0), (0, -1, .1), (0, 0, 1), 5.0, "nacre1", "argent", 7, .32, .6):
        k.membre(net(q, 26), "calf_l")


if __name__ == "__main__":
    recule(1.06, 3)
    principal2(globals())
