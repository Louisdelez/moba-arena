"""Nerys, la Cartographe des Astres : astronome de l'observatoire de Sahr-Vey, son astrolabe et son compas geant (voir CHAMPIONS.md, numero 7).

Lancer : pool.ps1 -Max 2 'h_nerys:croquis7' | 'h_nerys:champion7' | 'h_nerys:arme7'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from heros4 import *
from h_odile import image_, voir_arme

brancher(sys.modules[__name__])

TEINT = (.190, .092, .058)
ASTRE, OR_ = (.085, .105, 1.0), A3(.62, .37, .10)
C0 = E0 + A3(0, 1.7, 2.6)


# ------------------------------------------------------------------ Outils
def carte(nom, A, G, tx, ty=None, dec=(0, 0), metal=.5):
    """Pose une image (couleur, couverture) et une image de lueur dans le repere de l'etoffe (cm)."""
    p = PASS[M[nom].name]
    k = object.__new__(Nodes)
    k.m, k.t = M[nom], p["tree"]
    at, mp = k.n("Attribute", attribute_name="uvm"), k.n("Mapping")
    k.l(at.outputs["Vector"], mp.inputs[0])
    mp.inputs["Scale"].default_value = (1 / tx, 1 / (ty or tx), 0)
    mp.inputs["Location"].default_value = (dec[0], dec[1], 0)
    a, g = k.n("TexImage", image=A), k.n("TexImage", image=G)
    k.l(mp.outputs[0], a.inputs[0])
    k.l(mp.outputs[0], g.inputs[0])
    p["C"] = k.mix(a.outputs[1], p["C"], a.outputs[0])
    s, c = k.n("SeparateColor"), k.n("CombineColor")
    k.l(p["A"], s.inputs[0])
    k.l(s.outputs[0], c.inputs[0])
    k.val(c.inputs[1], k.math("MAXIMUM", s.outputs[1], g.outputs[0]))
    k.l(s.outputs[2], c.inputs[2])
    p["A"] = c.outputs[0]


def ciel(res=1024, seed=3, grand=True):
    """Carte du ciel brodee : cercles d'or gradues, constellations reliees, etoiles qui luisent. Se repete."""
    g = np.random.default_rng(seed)
    q = (np.arange(res) + .5) / res
    y, x = np.meshgrid(q, q, indexing="ij")
    aa = 1.4 / res
    C, A, L = np.zeros((res, res, 3)), np.zeros((res, res)), np.zeros((res, res))
    voie = np.zeros((res, res))
    for a, b, f, h in ((1, 1, .2, 1), (2, 1, 1.7, .5), (1, 3, .6, .35), (3, 2, 2.9, .3), (5, 3, 4.1, .16), (7, 9, 1.1, .10)):
        voie += h * np.sin(TAU * (a * x + b * y) + f)
    voie = sstep(.1, 1.5, voie)                                                 # voie lactee : indigo puis violet
    C[:] = A3(.055, .050, .240) + (A3(.150, .060, .300) - A3(.055, .050, .240)) * voie[..., None]
    A[:] = voie * .62

    def pose(m, col, lu=0.0):
        nonlocal C, A, L
        m = np.clip(m, 0, 1)
        n = m + A * (1 - m)
        C = C + (np.asarray(col, float) - C) * (m / np.maximum(n, 1e-6))[..., None]
        A = n
        L = np.maximum(L * (1 - m), m * lu)
    boucle = lambda d: (d + .5) % 1 - .5
    if grand:
        for cx, cy, R in ((.5, .5, .40), (0, 0, .26)):
            dx, dy = boucle(x - cx), boucle(y - cy)
            r, a = np.hypot(dx, dy), np.arctan2(dy, dx)
            for k_, w in ((1.0, .0042), (.90, .0018), (.62, .0022), (.30, .0018)):
                pose(np.clip(.5 - (np.abs(r - R * k_) - w) / aa, 0, 1), OR_)
            n = 72 if R > .3 else 48
            t = np.abs((a / TAU * n) % 1 - .5) * TAU / n * r
            lg = np.where(np.round(a / TAU * n - .5) % 6 == 0, .84, .93)
            pose(np.clip(.5 - (np.abs(t - 0) - .0016) / aa, 0, 1) * (r < R * .995) * (r > R * lg), OR_)
            for i in range(12):
                b = i * TAU / 12
                u, v_ = dx * np.cos(b) + dy * np.sin(b), -dx * np.sin(b) + dy * np.cos(b)
                pose(np.clip(.5 - (np.abs(v_) - .0010) / aa, 0, 1) * (u > R * .30) * (u < R * .84) * .7, OR_ * .7)
    P = []
    while len(P) < (46 if grand else 30):                                       # etoiles
        p = g.uniform(0, 1, 2)
        if all(np.hypot(*boucle(p - q_)) > .085 for q_ in P):
            P.append(p)
    fait = set()
    for i, p in enumerate(P):                                                   # constellations : chaque etoile rejoint sa voisine
        d = [np.hypot(*boucle(q_ - p)) if k_ != i else 9 for k_, q_ in enumerate(P)]
        for k_ in np.argsort(d)[:1 + (i % 3 == 0)]:
            if (min(i, k_), max(i, k_)) in fait or d[k_] > .19:
                continue
            fait.add((min(i, k_), max(i, k_)))
            v_ = boucle(P[k_] - p)
            X, Y = boucle(x - p[0]), boucle(y - p[1])
            t = np.clip((X * v_[0] + Y * v_[1]) / (v_ @ v_), .12, .88)
            pose(np.clip(.5 - (np.hypot(X - t * v_[0], Y - t * v_[1]) - .0013) / aa, 0, 1) * .85, OR_ * 1.1)
    for i, p in enumerate(P):
        X, Y = np.abs(boucle(x - p[0])), np.abs(boucle(y - p[1]))
        s = (.034, .021, .015, .011)[min(3, i % 5)] * g.uniform(.85, 1.15)
        d = np.minimum(np.maximum(X / s + Y / (s * .16), 0), Y / s + X / (s * .16))        # quatre branches
        r = np.hypot(X, Y)
        pose(np.clip((1 - d) * 3, 0, 1), A3(.62, .68, 1.0) if i % 4 else A3(1.0, .82, .45), 1.0)
        pose(np.clip(.5 - (r - s * .22) / aa, 0, 1), (1, 1, 1), 1.0)
    for p in g.uniform(0, 1, (260, 2)):                                         # poussiere
        r = np.hypot(boucle(x - p[0]), boucle(y - p[1]))
        pose(np.clip(.5 - (r - g.uniform(.0008, .0024)) / aa, 0, 1), A3(.55, .60, 1.0), .8)
    return np.concatenate([C, A[..., None]], 2), np.repeat(L[..., None], 4, 2)


def croquis_ciel(o, A, fond_, tx):
    """Couleur du croquis : la carte, sommet par sommet."""
    n = len(o.data.vertices)
    U = np.empty(n * 3, np.float32)
    o.data.attributes["uvm"].data.foreach_get("vector", U)
    U = U.reshape(-1, 3)
    B_ = np.stack([flou(flou(A[..., i], 6, 0, True), 6, 1, True) for i in range(4)], 2)
    h, w = A.shape[:2]
    q = B_[((U[:, 1] / tx) % 1 * h).astype(int) % h, ((U[:, 0] / tx) % 1 * w).astype(int) % w]
    c = np.asarray(fond_, float) * 1.2 * (1 - q[:, 3:]) + q[:, :3] * q[:, 3:]
    set_col(o, "peint", np.concatenate([c, 0 * q[:, 3:]], 1).astype(np.float32))
    return o


def cadre_(n, haut=(0, 0, 1)):
    """Repere (cote, haut, normale) d'un disque."""
    n = unit(n)
    h = np.asarray(haut, float)
    h = unit(h - n * (h @ n))
    return np.cross(h, n), h, n


def tourne(L, c, R, s=1.0):
    """Pieces modelees a plat (z = normale) -> posees en c dans le repere R."""
    out = []
    for o in (L if isinstance(L, list) else [L]):
        P = getV(o) * s
        setV(o, np.asarray(c, float) + P[:, :1] * R[0] + P[:, 1:2] * R[1] + P[:, 2:] * R[2])
        out.append(o)
    return out


def couronne(r0, r1, h, mat, seg=48, ch=.25, angle=20):
    """Anneau plat a aretes vives, a plat autour de Z."""
    return net(lathe([(r0, -h), (r0 + ch, -h - ch * .6), (r1 - ch, -h - ch * .6), (r1, -h), (r1, h), (r1 - ch, h + ch * .6), (r0 + ch, h + ch * .6), (r0, h), (r0, -h)], seg, M[mat], "couronne", cap=False), angle)


def disque(r, h, mat, seg=36, bombe=.0, ch=.3):
    return net(lathe([(.02, -h), (r - ch, -h), (r, -h + ch), (r, h - ch), (r - ch, h), (r * .6, h + bombe * .7), (.02, h + bombe)], seg, M[mat], "disque"), 20)


def barre(a, b, w0, w1, e, mat):
    """Reglet plat a plat dans le plan XY."""
    a, b = A3(*a), A3(*b)
    return poutre([a, b], [w0, w1], [e], mat, (0, 0, 1), 6, 8, 2, 20)


def etoile_(r, e, mat, n=4, creux=.24, tour=0.0, c=(0, 0, 0)):
    """Etoile a facettes, a plat."""
    V = [(0, 0, e), (0, 0, -e)]
    for i in range(2 * n):
        a = tour + i * PI / n
        q = r if i % 2 == 0 else r * creux
        V.append((math.sin(a) * q, math.cos(a) * q, 0))
    m = 2 * n
    F = [(0, 2 + (i + 1) % m, 2 + i) for i in range(m)] + [(1, 2 + i, 2 + (i + 1) % m) for i in range(m)]
    o = mesh("etoile", np.array(V, float) + np.array(c, float), F, M[mat])
    bpy_normales(o)
    return net(o, 5)


# ------------------------------------------------------------------ L'arme
def compas():
    """Compas d'observatoire : une branche de laiton, une branche de saphir, un arc gradue et un astre captif."""
    from armes import acier_, bagues, braise_, courbe, filet_, matieres, miroir, poignee, tranche
    matieres()
    braise_("astre", ASTRE)
    braise_("astre2", (.24, .30, 1.0))
    mk("saphir", (.050, .070, .420), .14, .15, emis=.10, lo=.5, hi=1.9, edge=1.8, scale=.05, ao=4, cavity=.7, genre=None)
    mk("saphir2", (.170, .220, .900), .14, .10, emis=.34, lo=.7, hi=1.5, edge=1.5, scale=.05, ao=4, cavity=.5, genre=None)
    acier_("laiton_a", (.500, .285, .080), rough=.27)
    acier_("bronze_a", (.150, .078, .034), rough=.36)
    mk("cuir_i", (.045, .040, .130), .5, 0.0, lo=.6, hi=1.8, edge=1.6, scale=.08, ao=4, bump=.08, cavity=.9, genre=None)
    L = []
    L.append(net(lathe([(1.5, -58), (1.9, -52), (1.6, -40), (1.6, 0), (1.8, 16), (2.3, 26)], 8, M["bronze_a"], "hampe"), 14))
    for i in range(3):                                                            # filets en spirale sur le bas de la hampe
        q = np.linspace(-50, -19, 40)
        a = q * .20 + i * TAU / 3
        L.append(net(tube(np.stack([np.cos(a) * 1.75, np.sin(a) * 1.75, q], 1), np.interp(q, [-50, -46, -23, -19], [.05, .34, .34, .05]), 4, M["laiton_a"]), 20))
    poignee(L, -15, 16, 1.80, "cuir_i", "laiton_a")
    bagues(L, [(-52, 1.2, 2.7), (-17, 1.5, 2.8), (17.6, 1.5, 2.8), (22.4, 1.0, 3.1)], "laiton_a")
    # Pommeau : petite sphere armillaire
    cp = A3(0, 0, -66.5)
    for n_, r_, e_ in (((1, 0, 0), 7.4, .42), ((0, 1, .35), 6.7, .36), ((.75, .5, .45), 6.0, .34)):
        L += tourne([couronne(r_ - .55, r_ + .35, e_, "laiton_a", 32, .15)], cp, cadre_(n_, (0, .3, 1)))
    L += [net(H.blob(tuple(cp), (2.6, 2.6, 2.6), "astre", sub=2), 14), net(tube([cp + (0, 0, 9.4), cp + (0, 0, 2.5)], [.7, .4], 6, M["laiton_a"]), 24), net(pointe([cp - (0, 0, 7), cp - (0, 0, 10), cp - (0, 0, 15)], 1.2, .04, "laiton_a", 8, 6, None, [.8, 1, .04]), 14)]
    # Charniere : roue dentee et rosace
    zc = 32.0
    for s in (1, -1):
        d = [disque(8.2, .55, "laiton_a", 36), couronne(6.1, 6.9, .9, "bronze_a", 36, .15), couronne(3.4, 4.0, 1.1, "laiton_a", 28, .15)]
        for i in range(16):
            a = i * TAU / 16
            d.append(barre((math.cos(a) * 7.7, math.sin(a) * 7.7, 0), (math.cos(a) * 9.7, math.sin(a) * 9.7, 0), 1.05, .70, .5, "laiton_a"))
        for i in range(8):
            a = i * TAU / 8
            d.append(etoile_(1.6, .7, "bronze_a", 2, .35, a, (math.sin(a) * 5.0, math.cos(a) * 5.0, .55)))
        L += tourne(d, (s * 2.6, 0, zc), cadre_((s, 0, 0)))
        L += [net(x, 24) for x in cabochon((s * 3.5, 0, zc), 3.0, 3.0, "astre", "laiton_a", (s, 0, 0), 1.3, 16, .7)]
    L.append(poutre([(0, 0, 24), (0, 0, 29), (0, 0, 40)], [2.4, 4.6, 3.6], [2.0, 2.1, 1.8], "bronze_a", (1, 0, 0), 4, 12, 6, 20))
    # Branches
    C = lambda s: [(0, s * 2.0, 31), (0, s * 7.6, 44), (0, s * 13.6, 64), (0, s * 15.0, 86), (0, s * 11.4, 107), (0, s * 6.0, 127)]
    wd, wo = [(0, 3.0), (.14, 3.4), (.45, 2.7), (.62, 2.9), (.70, 2.2), (.78, 2.6), (1, 0)], [(0, 3.0), (.14, 3.6), (.45, 2.9), (.62, 3.2), (.70, 2.3), (.78, 2.7), (1, 0)]
    ep = [(0, 2.0), (.5, 1.9), (.75, 1.5), (1, .10)]
    def branche(s, mats):
        a, b, c, d, e = mats
        q = tranche(C(s), wd if s > 0 else wo, wo if s > 0 else wd, ep, [(-1, .12, a), (-.72, .80, b), (-.62, 1.0, c), (-.18, 1.0, b), (-.10, .72, d), (.10, .72, b), (.18, 1.0, c), (.62, 1.0, b), (.72, .80, a), (1, .12, None)], 64)
        return q
    L += branche(1, ("tranchant", "laiton_a", "bronze_a", "astre", 0))
    L += branche(-1, ("saphir2", "laiton_a", "saphir", "astre2", 0))
    for s in (1, -1):
        P = spline(np.array(C(s), float), 64)
        for t, r_ in ((.70, 3.2), (.17, 4.0)):                                    # viroles
            p, d = P[int(t * 63)], unit(P[int(t * 63) + 1] - P[int(t * 63) - 1])
            L.append(poutre([p - d * 1.7, p - d * .5, p + d * .5, p + d * 1.7], [r_ * .92, r_, r_, r_ * .9], [2.1, 2.4, 2.4, 2.1], "laiton_a", (1, 0, 0), 4, 12, 4, 18))
            for x in (1, -1):
                L += [net(q, 22) for q in cabochon(tuple(p + A3(x * 2.3, 0, 0)), 1.1, 1.1, "astre2" if s > 0 else "laiton_a", "laiton_a", (x, 0, 0), .5, 10, .4)]
        for t in (.30, .38, .46, .54):                                            # etoiles gravees
            p = P[int(t * 63)]
            for x in (1, -1):
                L += tourne([etoile_(1.35, .25, "laiton_a", 4, .3)], p + A3(x * 1.95, 0, 0), cadre_((x, 0, 0)))
        t = .74                                                                   # ergot vers l'exterieur
        p, d = P[int(t * 63)], unit(P[int(t * 63) + 1] - P[int(t * 63) - 1])
        L += tranche([p + (0, s * 1.6, 0), p + A3(0, s * 5.4, 0) - d * .5, p + A3(0, s * 7.6, 0) + d * 5.5], [(0, 1.7), (.5, 1.3), (1, 0)], [(0, 1.7), (.5, 1.3), (1, 0)], [(0, 1.3), (1, .1)], [(-1, .1, "tranchant" if s > 0 else "saphir2"), (0, 1, "laiton_a"), (1, .1, None)], 14, angle=14)
    # Arc gradue, vis de reglage
    R = 40.0
    a = np.radians(np.linspace(-31, 31, 30))
    P = np.stack([0 * a, np.sin(a) * R, zc + np.cos(a) * R], 1)
    L += tranche(P[::3], 1.6, 1.6, .75, [(-1, .5, "laiton_a"), (-.62, 1, "bronze_a"), (.62, 1, "laiton_a"), (1, .5, None)], 30)
    for i in range(25):
        b = math.radians(-28 + i * 56 / 24)
        l = 1.5 if i % 4 == 0 else .8
        d = A3(0, math.sin(b), math.cos(b))
        for x in (1, -1):
            L.append(net(tube([A3(x * .82, 0, zc) + d * (R + 1.5), A3(x * .82, 0, zc) + d * (R + 1.5 - l * 1.5)], [.17, .17], 4, M["laiton_a"]), 0))
    for s in (1, -1):
        b = math.radians(31 * s)
        d, t_ = A3(0, math.sin(b), math.cos(b)), A3(0, math.cos(b), -math.sin(b)) * s
        p = A3(0, 0, zc) + d * R
        L.append(net(pointe([p, p + t_ * 2.0, p + t_ * 6.0], 1.7, .04, "laiton_a", 8, 6, None, [.6, 1, .04]), 14))
        L.append(net(tube([p - t_ * 1.2, p - t_ * .5, p + t_ * .5, p + t_ * 1.2], [2.0, 2.6, 2.6, 2.0], 10, M["laiton_a"]), 18))
    # L'astre captif, entre les pointes, et ses deux orbites
    ca = A3(0, 0, 97)
    v = H.blob(tuple(ca), (4.4, 4.4, 4.4), "astre", sub=2)
    L.append(net(v, 14))
    L.append(net(H.blob(tuple(ca + (0, 0, .2)), (3.0, 4.75, 3.0), "astre2", sub=2), 14))
    for n_, r_ in (((.82, .15, .55), 7.4), ((.55, -.55, .62), 9.2)):
        L += tourne([couronne(r_ - .38, r_ + .38, .20, "laiton_a", 36, .10)], ca, cadre_(n_, (0, 1, 0)))
        R_ = cadre_(n_, (0, 1, 0))
        L.append(net(H.blob(tuple(ca + R_[1] * r_ * .6 + R_[0] * r_ * .8), (1.0, 1.0, 1.0), "laiton_a", sub=2), 14))
    for s in (1, -1):                                                             # traits de lumiere qui tiennent l'astre
        L.append(net(tube(spline([ca, ca + (0, s * 5, 3.5), ca + (0, s * 9.4, 9.5)], 10), np.interp(np.linspace(0, 1, 10), [0, .5, 1], [.5, .22, .05]), 5, M["astre2"]), 0))
    # Ruban et plomb
    from armes import ruban_
    for i, l in enumerate((26, 18)):
        ruban_(L, (0, 0, 24), l, 1.4, "nuit" if "nuit" in M else "cuir_i", None, i * 2.1, (.25 * (1 - 2 * i), -.65, -.65))
    return L


# ------------------------------------------------------------------ La tete
def crane_pt(v, d, off=0.0):
    d = unit(d)
    t = np.linspace(20, 2, 240)
    val = v.at(v.nu, C0 + d * t[:, None])
    k = int(np.argmax(val < 0))
    return C0 + d * (t[k] + off)


CONST = [(0, -.90, .50), (.30, -.70, .66), (.12, -.38, .95), (-.24, -.18, 1.0), (-.52, -.48, .74), (-.66, -.02, .76), (-.36, .38, .90), (.06, .28, 1.05), (.42, .02, .95), (.68, -.32, .66), (.76, .22, .62), (.48, .62, .72), (.0, .80, .78), (-.48, .78, .55), (-.82, .38, .38), (.86, .50, .22), (.28, 1.0, .30), (-.24, 1.05, .12), (-.90, -.02, .42), (.55, 1.0, -.10)]
LIENS = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0), (3, 6), (6, 7), (7, 8), (8, 9), (9, 1), (8, 10), (10, 11), (11, 12), (12, 13), (13, 14), (14, 5), (5, 4), (10, 15), (12, 16), (16, 17), (16, 19), (5, 18)]


def constellation(v):
    L = []
    for i, d in enumerate(CONST):
        r = (.85, .42, .60, .46, .44, .58, .42, .62, .44, .50, .42, .56)[i % 12]
        p = crane_pt(v, d, .05)
        if i == 0:
            n = unit(p - C0)
            L += tourne([etoile_(2.3, .55, "etoile", 4, .26), etoile_(1.35, .62, "laiton", 4, .4, PI / 4)], p + n * .15, cadre_(n))
        else:
            L.append(net(H.blob(tuple(p), (r, r, r), "laiton" if i % 4 else "astre", sub=2), 14))
    for a, b in LIENS:
        A_, B_ = unit(CONST[a]), unit(CONST[b])
        P = [crane_pt(v, A_ + (B_ - A_) * t, .03) for t in np.linspace(.12, .88, 7)]
        L.append(net(tube(P, .115, 4, M["laiton"]), 0))
    return L


def astrolabe():
    """L'aureole : couronne graduee, araignee a flammes, cercle excentre, alidade ; penchee en arriere pour se lire d'en haut."""
    L = [couronne(20.2, 23.0, .55, "laiton", 60, .25), couronne(17.6, 18.6, .45, "bronze", 56, .15), couronne(23.0, 23.7, .32, "bronze", 60, .1)]
    for i in range(48):                                                            # graduations
        a = i * TAU / 48
        l = 2.2 if i % 4 == 0 else 1.1
        d = A3(math.sin(a), math.cos(a), 0)
        for s in (1,):
            L.append(net(tube([d * 22.6 + (0, 0, s * .72), d * (22.6 - l) + (0, 0, s * .72)], [.20, .20], 4, M["bronze"]), 0))
    for i in range(12):                                                            # douze pointes autour
        a = (i + .5) * TAU / 12
        if i in (5, 6):
            continue
        d = A3(math.sin(a), math.cos(a), 0)
        g = 6.4 if i % 3 == 1 else 3.6
        L.append(net(pointe([d * 22.6, d * (23.4 + g * .35), d * (23.6 + g)], 1.25, .05, "laiton", 7, 4, ((0, 0, 1), .5), [.8, 1, .05]), 12))
    q = couronne(11.2, 12.4, .45, "laiton", 44, .2)                                # ecliptique excentre
    L += [place(q, (1.8, 5.6, .7))]
    from armes import tranche
    for i in range(9):                                                             # flammes de l'araignee : elles montrent les etoiles
        a = -2.0 + i * .5
        d, t_ = A3(math.sin(a), math.cos(a), 0), A3(math.cos(a), -math.sin(a), 0)
        p = A3(1.8, 5.6, .8) + d * 12.0
        s = 1 if i % 2 else -1
        L += tranche([p, p + d * 2.4 + t_ * s * 1.4, p + d * 4.6 - t_ * s * .2, p + d * 7.0 + t_ * s * .7], [(0, 1.0), (.4, .85), (1, 0)], [(0, 1.0), (.4, .85), (1, 0)], [(0, .4), (1, .1)], [(-1, .3, "laiton"), (0, 1, "laiton"), (1, .3, None)], 9, nrm=(0, 0, 1), angle=14)
    b = math.radians(33)                                                           # alidade
    d, t_ = A3(math.sin(b), math.cos(b), 0), A3(math.cos(b), -math.sin(b), 0)
    L += tranche([d * -26.5 + (0, 0, -.9), d * -10 + (0, 0, -.9), d * 10 + (0, 0, -.9), d * 27.5 + (0, 0, -.9)], [(0, 0), (.10, 1.4), (.5, 1.0), (.90, 1.4), (1, 0)], [(0, 0), (.10, 1.4), (.5, 1.0), (.90, 1.4), (1, 0)], .42, [(-1, .4, "laiton"), (0, 1, "laiton"), (1, .4, None)], 26, nrm=(0, 0, 1), angle=14)
    for i in range(6):                                                             # rayons fins derriere la tete
        a = (i + .5) * TAU / 6 + .15
        d = A3(math.sin(a), math.cos(a), 0)
        L.append(net(tube([d * 3, d * 18], [.34, .34], 5, M["bronze"]), 20))
    L.append(disque(4.0, .5, "bronze", 24))
    for a, r, m_, s in ((.62, 21.6, "astre", 2.3), (-1.15, 18.1, "astre", 1.7), (2.35, 21.6, "astre", 1.5), (-2.5, 18.1, "laiton", 1.6), (-.28, 21.6, "laiton", 1.4)):      # planetes enchassees
        p = A3(math.sin(a) * r, math.cos(a) * r, .4)
        L += [net(H.blob(tuple(p), (s, s, s), m_, sub=2), 14 if m_ == "astre" else 20)] + tourne([couronne(s + .25, s + .75, .3, "laiton", 20, .1)], p, cadre_((0, 0, 1), (0, 1, 0)))
    o_ = couronne(26.6, 27.3, .24, "laiton", 60, .1)                               # orbite penchee
    L += tourne([o_], (0, 0, 0), cadre_((.30, -.36, .88), (0, 1, 0)))
    R_ = cadre_((.30, -.36, .88), (0, 1, 0))
    for a, s in ((.9, 1.7), (-1.9, 1.2)):
        p = R_[1] * 27 * math.cos(a) + R_[0] * 27 * math.sin(a)
        L.append(net(H.blob(tuple(p), (s, s, s), "astre", sub=2), 14))
    n = unit(A3(0, -.92, .40))
    out = tourne(L, E0 + A3(0, 12.5, 4.5), cadre_(n))
    for s in (1, -1):                                                              # deux tiges le portent depuis la nuque
        P = [E0 + (s * 2.0, 10.4, -8.5), E0 + (s * 3.2, 14.2, -9.5), E0 + (s * 5.2, 13.6, -13.2)]
        out.append(net(tube(spline(P, 9), .55, 6, M["bronze"]), 24))
    return out


# ------------------------------------------------------------------ Epaules
def cadran_soleil(r=12.0, gros=True):
    """Cadran solaire : coupe de laiton, douze heures, style dresse."""
    L = [net(lathe([(.02, -1.0), (r * .55, -.8), (r * .92, .6), (r, 1.5), (r, 2.3), (r * .95, 2.6), (r * .86, 2.3), (r * .80, 1.4), (r * .5, .9), (.02, .8)], 36, M["laiton"], "coupe"), 18), couronne(r * .52, r * .58, .35, "bronze", 30, .1)]
    setV(L[1], getV(L[1]) + (0, 0, 1.0))
    for i in range(12):
        a = i * TAU / 12
        d = A3(math.sin(a), math.cos(a), 0)
        L.append(barre(d * r * .64 + (0, 0, 1.35), d * r * .80 + (0, 0, 1.7), .55 if i % 3 else .95, .30 if i % 3 else .55, .3, "bronze"))
        if i % 3 == 0:
            L.append(net(H.blob(tuple(d * r * .97 + (0, 0, 2.5)), (.95, .95, .95), "astre", sub=2), 14))
    if gros:                                                                       # le style : une aile ajouree
        V = [(0, -r * .50), (0, r * .62), (r * .95, r * .30)]
        from armes import tranche
        L += tranche([(0, -r * .52, 1.0), (0, 0, r * .42), (0, r * .42, r * .92)], [(0, .9), (.5, 1.2), (1, .1)], [(0, .9), (.5, 1.2), (1, .1)], [(0, .55), (1, .3)], [(-1, .3, "laiton"), (0, 1, "laiton"), (1, .3, None)], 12, nrm=(1, 0, 0), angle=14)
        L += tranche([(0, r * .42, r * .92), (0, r * .36, r * .45), (0, r * .50, 1.0)], [(0, .1), (.5, 1.0), (1, 1.1)], [(0, .1), (.5, 1.0), (1, 1.1)], .45, [(-1, .3, "laiton"), (0, 1, "laiton"), (1, .3, None)], 10, nrm=(1, 0, 0), angle=14)
        L.append(net(tube([(0, -r * .05, 1.0), (0, r * .10, r * .50)], [.35, .30], 5, M["laiton"]), 20))
    return L


def champion7():
    reset()
    rig("Quinn")
    S_ = lambda c, **k: (c, dict(soie=1, **k))
    NUIT = (.020, .026, .098)
    mats3(peint_nuit=S_(NUIT), peint_traine=S_((.016, .020, .082)), nuit=S_(NUIT), nuit2=S_((.046, .050, .190)), indigo=S_((.105, .095, .480)), collant=S_((.022, .020, .052)), ivoire=S_((.500, .450, .360)), papier=S_((.520, .430, .290)),
          laiton=((.480, .275, .078), dict(rough=.28, metal=1.0, edge=2.0, scale=.05, ao=5, bump=.04, cavity=.9)), bronze=((.170, .088, .038), dict(rough=.36, metal=1.0, edge=1.9, scale=.05, ao=5, bump=.05, cavity=.9)), gant=((.420, .235, .068), dict(rough=.34, metal=.9, edge=1.8, scale=.05, ao=4, bump=.05, cavity=.9)),
          cuirb=((.105, .050, .034), dict(rough=.5, edge=1.7, scale=.07, ao=6, bump=.1, cavity=.9)), astre=(ASTRE, dict(glow=1)), etoile=((.42, .47, 1.0), dict(glow=1)), eclat=((1.0, 1.0, 1.0), dict(glow=1)))
    M["laiton"].diffuse_color, M["bronze"].diffuse_color, M["gant"].diffuse_color = (.60, .38, .13, 1), (.24, .13, .06, 1), (.52, .32, .11, 1)
    A1, G1 = ciel(1024, 3, True)
    ia, ig = image_("ciel_c", A1), image_("ciel_g", G1)
    carte("peint_traine", ia, ig, 74.0, None, (.5, -.02))
    carte("peint_nuit", ia, ig, 58.0, None, (.1, .15))
    A2, G2 = ciel(512, 8, False)
    carte("nuit", image_("ciel2_c", A2), image_("ciel2_g", G2), 26.0)
    bd.PLANS.clear()
    bd.PLANS.update(peint_nuit=7.0, peint_traine=8.0, nuit=6.0, nuit2=5.5, indigo=6.0)
    o = []
    k = Chair(o, "femme", {"chest": .98, "neck": .94, "spine": .97, "upper": .98, "fore": .98, "mi": .98, "hand": 1.08, "thigh": 1.0, "shin": 1.0})
    ORP = (.92, .60, .20)
    pt = lambda x, z, r: ([(x, z), (x + .01, z - .04)], [r, r], tuple(np.array(ASTRE) * .5 + .5), 1, False, .9)
    v, T = tete4(k, TEINT, dict(menton=(0, .10, .95), menton2=(-.45, .15, .85), angle=(-.35, 0, .65), arcade=(0, .35, .20), racine=(0, .45, 0), nez=(0, .80, .55), base_nez=(0, .30, .30), aile=(.24, .05, .20), pommette=(.25, -.40, .20), joue=(.05, .05, .25), bouche=(.05, -.20, .45), levre=(0, -.42, .45), front=(0, -.15, .10), coin_ext=(.34, 0, .30), coin_int=(.05, 0, .02)), 15000, 1.04,
                 iris=(.20, .19, .92), sourcil=(.030, .016, .014), levres=(.300, .095, .085), fard=(.120, .090, .420), cils=True, fronce=.10, epais=.78, trait_=1.2, regard=(0, .03),
                 marques=[([(0, -8.35), (0, -9.9)], [.13, .10], ORP, .95, False), ([(1.95, -1.55), (3.3, -1.85), (4.9, -1.45)], [.02, .085, .02], ORP, .95, True), ([(0, 1.6), (0, 3.6)], [.06, .13], ORP, .95, False),
                          pt(4.5, -2.7, .13), pt(5.3, -3.4, .10), pt(4.9, -4.3, .15), pt(5.7, -4.7, .09), pt(-4.6, -2.8, .12), pt(-5.4, -3.8, .14), pt(-5.0, -4.9, .09),
                          ([(4.5, -2.7), (5.3, -3.4), (4.9, -4.3), (5.7, -4.7)], [.03, .03, .03], ORP, .8, False), ([(-4.6, -2.8), (-5.4, -3.8), (-5.0, -4.9)], [.03, .03, .03], ORP, .8, False)])
    h = T[0]                                                                   # crane rase : ombre bleutee, naissance nette
    P = getV(h) - E0
    C = get_col(h, "peint").copy()
    th = np.degrees(np.arctan2(np.abs(P[:, 0]), -(P[:, 1] + .5)))
    zl = np.interp(th, [0, 14, 34, 50, 66, 80, 94, 112, 142, 180], [6.6, 6.9, 7.2, 6.0, 4.4, 1.6, .4, -1.5, -5.0, -7.2])
    q = (sstep(-.10, .25, P[:, 2] - zl) * (np.abs(P[:, 0]) < 7.6))[:, None]
    C[:, :3] = C[:, :3] * (1 - q) + np.array((.070, .046, .056)) * q
    set_col(h, "peint", C.astype(np.float32))
    T += [tag(x, "head") for x in constellation(v) + astrolabe()]
    for s in (1, -1):                                                          # boucles : petit systeme solaire
        p = E0 + A3(s * 8.5, 1.4, -4.2)
        L = [net(tube([p + (0, 0, .8), p + (0, -.2, -3.5 - (s > 0) * 2)], [.16, .16], 5, M["laiton"]), 0)]
        p1 = p + A3(0, -.2, -5.2 - (s > 0) * 2)
        L += tourne([couronne(1.5, 1.95, .16, "laiton", 24, .08)], p1, cadre_((s * .5, -1, 0))) + [net(H.blob(tuple(p1), (.85, .85, .85), "astre", sub=2), 14), net(pointe([p1 - (0, 0, 1.8), p1 - (0, 0, 2.6), p1 - (0, 0, 4.8)], .42, .03, "laiton", 6, 5, None, [.7, 1, .05]), 14)]
        T += [tag(x, "head") for x in L]
    log("tete")
    tv, D = k.vt, k.T
    # Combinaison : epaules et gorge ; col ouvert
    q = k.peau(TRONC, lambda p: (p[:, 2] > 128) & (p[:, 2] < 151.5), "nuit2", nom="gorge")
    setV(q, getV(q) + getN(q) * .30)
    apply_mod(q, "DECIMATE", ratio=.4)
    o.append(tag(net(q, 24), "auto"))
    k.membre(fourreau(k.b, k.a, (.02, 1.02), ([0, .2, .5, .8, 1.02], [4.7, 5.0, 5.4, 6.0, 6.0]), "nuit2", None, 4, .22, 16, 32, seed=4, nv=16, fronce=((.15, .10, 34, .3),)), "auto")
    # Gorgerin de laiton : trois arcs gradues
    for i, (z0, h_, off, m_) in enumerate(((151.5, 4.2, .7, "laiton"), (147.6, 4.6, 1.0, "nuit"), (143.2, 5.0, 1.3, "laiton"))):
        u, w = np.linspace(-1, 1, 41)[None], np.linspace(0, 1, 6)[:, None]
        Z = z0 - h_ * w - (2.4 + 1.6 * i) * np.exp(-(u / .42) ** 2) * (.4 + .6 * w) + 1.0 * np.abs(u)
        G = enroule(tv, D, (0, .2, 70), (0, .2, 170), u * (2.6 - .55 * i), (Z - 70) / 100, off + .9 * w, 30, 1.4)
        o.append(tag(coque(G, m_, "laiton" if m_ != "laiton" else "bronze", (0, 0, 138), .6, .5, .22, .14, -.4, 40, 5, False, (1, 1, 1, 1), angle=22), "chest"))
    for q in cabochon((0, -11.6, 141.8), 2.4, 3.0, "astre", "laiton", (0, -1, .28), 1.1, 16, .7):
        o.append(tag(q, "chest"))
    # Corsage brode, coutures d'or, pointe en bas
    haut = lambda a: 141.0 - 4.5 * np.exp(-(a / .40) ** 2) - 3.0 * np.exp(-((np.abs(a) - 1.5) / .5) ** 2)
    corsage(k, D, haut, lambda a: 101.0 - 9.0 * np.exp(-(a / .38) ** 2) + 1.5 * np.abs(np.sin(a)), "nuit", "laiton", .7, .6, .5, .5, (.6, .3), .7, lisse=1.2)
    for s in (1, -1):                                                          # baleines d'or
        P = tv.onto(D, [(s * x, 0, z) for x, z in ((4.6, 139), (5.4, 130), (4.2, 118), (2.6, 104), (.8, 95.0))], (0, -1, 0), 1.7)
        o.append(tag(net(tube(spline(P, 24), np.interp(np.linspace(0, 1, 24), [0, .1, .9, 1], [.05, .32, .32, .05]), 5, M["laiton"]), 24), "belly"))
    for z, r_ in ((131.5, 1.5), (124, 1.15), (117, .9), (110.5, .75)):          # phases de lune sur le devant
        p = tv.onto(D, [(0, 0, z)], (0, -1, 0), 2.0)[0]
        o.append(tag(croissant3(p, r_ * 1.5, r_ * .75, "laiton", None, 2.3, .4) if z != 124 else cabochon(tuple(p), 1.3, 1.3, "astre", "laiton", (0, -1, 0), .5, 12, .35)[0], "belly"))
    # Epaules : cadran solaire a gauche, quart de cercle gradue a droite
    n_ = unit(A3(.60, -.16, .78))
    for q in tourne(cadran_soleil(12.6), k.a + A3(3.4, -.6, 5.0), cadre_(n_, (.25, 1, .1))):
        k.membre(q, "pad_l", "l")
    n_ = unit(A3(.62, -.22, .75))
    R_ = cadre_(n_, (-.55, .1, .45))
    L = cadran_soleil(9.4, False)
    for r0, r1, m_ in ((9.8, 11.4, "laiton"), (12.0, 13.4, "nuit2"), (13.4, 14.4, "laiton")):      # arcs qui s'ouvrent vers le bras
        a = np.radians(np.linspace(102, 258, 24))
        g_ = np.stack([np.stack([np.sin(a) * r, np.cos(a) * r, 1.2 - 0 * a - .035 * (r - 8) ** 2], 1) for r in np.linspace(r0, r1, 4)])
        L.append(coque(g_, m_, "bronze" if m_ == "laiton" else None, (0, 0, -30), .7, .35, .15, .1, -.3, 24, 3, False, (1, 1, 1, 1), True, angle=20))
    for i in range(14):
        a = math.radians(108 + i * 144 / 13)
        L.append(net(tube([(math.sin(a) * 13.6, math.cos(a) * 13.6, .75), (math.sin(a) * 14.6, math.cos(a) * 14.6, .35)], .22, 4, M["bronze"]), 0))
    for q in tourne(L, k.a + A3(3.0, -.6, 4.6), R_):
        k.membre(q, "pad_l", "r")
    # Gants d'or jusqu'au-dessus du coude
    for z_, nom in ((lambda p: p[:, 0] > 0, "hand_l"), (lambda p: p[:, 0] < 0, "hand_r")):
        q = k.peau(MAIN, z_, "gant", nom="gant")
        setV(q, getV(q) + getN(q) * .18)
        apply_mod(q, "DECIMATE", ratio=.42)
        o.append(tag(net(q, 24), nom))
    k.membre(fourreau(k.c, k.b, (-.03, 1.0), ([-.03, .10, .45, .8, 1.0], [3.35, 3.6, 4.7, 5.3, 5.1]), "gant", None, 3, .16, 18, 34, fronce=((.06, .06, 60, .22), (.94, .10, 40, .35)), seed=2, nv=18), "auto")
    k.membre(fourreau(k.b, k.a, (-.04, .30), ([-.04, .12, .30], [5.0, 5.5, 6.4]), "gant", "laiton", 0, 0, 8, 34, .5, .6, (0, 1), dos=True, nv=6), "auto")
    for t0, m_ in ((.16, "laiton"), (.24, "bronze"), (.78, "laiton")):
        r_ = float(np.interp(t0, [0, .45, .8, 1], [3.6, 4.9, 5.5, 5.4]))
        k.membre(fourreau(k.c, k.b, (t0, t0 + .035), ([t0, t0 + .035], [r_ + .25, r_ + .35]), m_, None, 0, 0, 4, 28, .5, .3, (0, 0), nv=3), "lowerarm_l")
    d_, f_, l_ = repere(k.c, k.b)                                              # eventail grave sur l'avant-bras gauche
    ext = unit(A3(.75, .35, .55) - d_ * (A3(.75, .35, .55) @ d_))
    p = k.c + (k.b - k.c) * .50 + ext * 5.4
    for q in tourne([disque(3.6, .4, "laiton", 24), couronne(2.3, 2.7, .55, "bronze", 20, .1), etoile_(2.4, .9, "astre", 4, .28)], p, cadre_(ext, d_)):
        k.membre(q, "lowerarm_l", "l")
    # Robe : jupe fendue a gauche, basques en pointes, traine
    ourl = lambda a: -2.5 * np.cos(a) * -1 + 1.0 * np.sin(a * 5)
    q = jupe([(12.6, 101), (15.6, 90), (19.4, 68), (25.6, 40), (34.0, 9.5)], 13, 2.2, "peint_nuit", "laiton", ouvert=1.12, centre=.52, squash=.84, y=-1.2, seed=7, ep=.5, bord=1.5, n=20, m=100, doublure="indigo", fil=(.8, .35), ourlet=ourl, wave=.34, nv=18)
    o.append(croquis_ciel(q, A1, NUIT, 58.0))
    def basque(u, w):
        a = TAU * u
        bas = 20.0 + 9.5 * np.abs(np.cos(a * 2.0)) ** 1.6                         # quatre pointes
        r = 13.6 + 7.6 * w ** .85 + .8 * pli(a * 12) * w
        return np.sin(a) * r, -1.2 - np.cos(a) * r * .90, 102.5 - bas * w
    o.append(tag(coque(grille(basque, 14, 97)[:, :-1], "nuit2", "laiton", (0, -1.2, 90), .55, 1.2, .24, .16, 0, 84, 10, True, (0, 1, 0, 0), True, doublure="indigo", fil=(.6, .3), angle=24), "skirt", lambda P: .12 * np.clip((102 - P[:, 2]) / 30, 0, 1)))
    for i in range(4):                                                         # plombs aux quatre pointes
        a = i * PI / 2
        p = A3(math.sin(a) * 21.4, -1.2 - math.cos(a) * 21.4 * .90, 72.4)
        for q in (net(pointe([p, p - (0, 0, 2.2), p - (0, 0, 6.5)], 1.15, .04, "laiton", 8, 6, None, [.5, 1, .04]), 14), net(H.blob(tuple(p + (0, 0, .4)), (.8, .8, .8), "astre", sub=2), 14)):
            o.append(tag(q, "skirt", .12))
    cape = cape3("peint_traine", "laiton", haut=148.0, bas=11, w0=13.5, w1=31, y0=12.0, y1=40, plis=4.5, creux=2.8, seed=4, ourlet=lambda u: 11 * np.abs(u * 2 - 1) ** 1.5 + 2.2 * np.abs(np.sin(u * PI * 5)), doublure="indigo", bord=1.7, fil=(.8, .4), enrobe=9, nu=52, nv=26)
    o.append(croquis_ciel(cape, A1, (.016, .020, .082), 74.0))
    for s in (1, -1):                                                          # fibules de la traine
        for q in tourne([disque(3.0, .5, "laiton", 24), etoile_(2.6, 1.1, "astre", 4, .3)], (s * 11.0, 10.4, 147.6), cadre_((s * .30, .82, .45))):
            o.append(tag(q, "chest"))
    # Ceinture : cercle gradue, instruments, tubes a cartes
    o.append(bague(tv, D, 102.0, 1.6, .0, 0, "laiton", "bronze", 1.8, .9, t="pelvis", bord=.35))
    p = tv.onto(D, [(0, 0, 97.0)], (0, -1, 0), 3.2)[0]
    for q in tourne([disque(4.6, .5, "laiton", 30), couronne(3.3, 3.7, .75, "bronze", 28, .1), etoile_(3.6, 1.0, "laiton", 4, .22, PI / 4), etoile_(3.9, 1.3, "etoile", 4, .24)], p + A3(0, -.6, 0), cadre_((0, -1, .12))):
        o.append(tag(q, "pelvis"))
    chn = lambda P, r=.26: [tag(net(H.blob(tuple(x), (r, r, r * 1.5), "laiton", sub=1), 0), "pelvis", .06) for x in spline(np.array(P, float), 22)]
    o += chn([(-3.5, -14.4, 98.5), (-7.5, -15.4, 94), (-12.5, -12.6, 97.5)]) + chn([(3.5, -14.4, 98.5), (9.0, -15.6, 92.0), (15.2, -9.0, 97.5)])
    from armes import tranche                                                  # petit quart de cercle suspendu a droite
    c = A3(-16.4, -11.0, 86.0)
    R_ = cadre_((-.80, -.60, 0))
    a = np.radians(np.linspace(-50, 50, 12))
    L = [coque(np.stack([np.stack([np.sin(a) * r, -np.cos(a) * r, 0 * a], 1) for r in (5.6, 7.4)]), "laiton", None, (0, 0, -20), .5, .2, .1, .1, -.3, 14, 2, False, (0, 0, 0, 0), True, angle=20), barre((0, 0, 0), (-5.2, -4.5, 0), .6, .6, .4, "laiton"), barre((0, 0, 0), (5.2, -4.5, 0), .6, .6, .4, "laiton"), barre((0, .5, .5), (1.6, -7.6, .5), .4, .3, .25, "bronze"), net(H.blob((0, 0, 0), (1.2, 1.2, 1.0), "laiton", sub=2), 18)]
    o += [tag(q, "pelvis", .06) for q in tourne(L, c + A3(0, 0, 6), R_)]
    for i, (x, y, z, t_, m_) in enumerate(((17.8, 5.0, 95.0, .25, "cuirb"), (16.0, 9.4, 96.5, .40, "nuit2"))):       # tubes a cartes sur la hanche gauche
        d = unit(A3(.18, t_ + .3, -1))
        a_, b_ = A3(x, y, z) - d * 10, A3(x, y, z) + d * 12
        o.append(tag(net(tube([a_, a_ + d * 1, b_ - d * 1, b_], [2.4, 2.6, 2.6, 2.3], 12, M[m_]), 24), "pelvis"))
        for t in (.03, .5, .95):
            q = a_ + (b_ - a_) * t
            o.append(tag(net(tube([q - d * .9, q + d * .9], [2.9, 2.9], 12, M["laiton"]), 24), "pelvis"))
        if i == 0:
            o.append(tag(net(tube([a_ - d * 5, a_ + d * 1], [1.7, 1.7], 10, M["papier"]), 24), "pelvis"))
    # Jambes : collants, hautes bottes brodees, greve de laiton
    q = k.peau(CUISSE + TIBIA, lambda p: (p[:, 2] < 77) & (p[:, 2] > 40), "collant", nom="jambes")
    setV(q, getV(q) + getN(q) * .10)
    apply_mod(q, "DECIMATE", ratio=.4)
    o.append(tag(net(q, 24), "auto"))
    F = chausse(k, "nuit2", "bronze", 46, pointe_=1.04)
    k.membre(fourreau(k.p, k.g, (.88, 1.22), ([.88, 1.0, 1.10, 1.22], [6.0, 6.7, 7.3, 8.4]), "nuit2", "laiton", 0, 0, 8, 38, .5, .9, (0, 1), dos=True, nv=7), "calf_l")
    jambiere(k, F, "laiton", "bronze", 10, 42, 1.35, 1.4, .9, 5.5, .7, fil=None)
    sangles_nettes(k, F, (12, 34), "cuirb", "laiton", .8)
    p = k.vj.onto(F, [(k.g[0], 0, 44)], (0, -1, 0), 3.4)[0]
    for q in tourne([etoile_(3.0, 1.0, "etoile", 4, .26)], p, cadre_((0, -1, .2))):
        k.membre(q, "calf_l")
    o += [to_hand(q, -1) for q in compas()]
    log("corps")
    return o, T


if __name__ == "__main__":
    if sys.argv[-1].startswith("arme"):
        voir_arme(compas, 7)
        log("FINI")
    else:
        principal(globals())
