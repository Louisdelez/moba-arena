"""Odile, la Ravaudeuse : vieille couturiere du Faubourg des Ficelles, et son aiguille geante (voir CHAMPIONS.md, numero 6).

Lancer : pool.ps1 -Max 2 'h_odile:croquis6' | 'h_odile:champion6' | 'h_odile:arme6'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from heros4 import *

brancher(sys.modules[__name__])

TEINT = (.610, .425, .345)
GRIS, BLANC, FER = A3(.300, .290, .310), A3(.680, .665, .660), A3(.120, .112, .128)
ROUGE = (1.0, .055, .030)
BRIQUE, MOUTARDE, CANARD, PRUNE = (.310, .058, .036), (.430, .235, .040), (.018, .130, .155), (.088, .032, .070)


# ------------------------------------------------------------------ Etoffes en images
def image_(nom, A):
    """Tableau (h, w, 4) : couleur lineaire et lueur."""
    h, w = A.shape[:2]
    img = bpy.data.images.new(nom, w, h, alpha=True, float_buffer=True)
    img.colorspace_settings.name = "Non-Color"
    img.alpha_mode = "CHANNEL_PACKED"
    img.pixels.foreach_set(np.asarray(A, np.float32).ravel())
    img.update()
    return img


def etoffe(nom, img, tx, ty=None, dec=(0, 0), force=1.0, bord="REPEAT", k_=2.0):
    """Multiplie une matiere claire par une image posee dans le repere de l'etoffe (cm) ; l'alpha de l'image luit."""
    p = PASS[M[nom].name]
    k = object.__new__(Nodes)
    k.m, k.t = M[nom], p["tree"]
    at, mp = k.n("Attribute", attribute_name="uvm"), k.n("Mapping")
    k.l(at.outputs["Vector"], mp.inputs[0])
    mp.inputs["Scale"].default_value = (1 / tx, 1 / (ty or tx), 0)
    mp.inputs["Location"].default_value = (dec[0], dec[1], 0)
    im = k.n("TexImage", image=img, extension=bord)
    k.l(mp.outputs[0], im.inputs[0])
    c = k.mix(1.0, p["C"], im.outputs[0], "MULTIPLY")
    c = k.mix(1.0, c, (k_ / 2,) * 3, "ADD") if 0 else c
    p["C"] = k.mix(im.outputs[1], k.mix(force, p["C"], c), im.outputs[0])
    s, a = k.n("SeparateColor"), k.n("CombineColor")
    k.l(p["A"], s.inputs[0])
    k.l(s.outputs[0], a.inputs[0])
    k.val(a.inputs[1], k.math("MAXIMUM", s.outputs[1], im.outputs[1]))
    k.l(s.outputs[2], a.inputs[2])
    p["A"] = a.outputs[0]


def teint_croquis(o, A, tx, ty=None):
    """Pour le croquis seulement : la couleur de l'image, sommet par sommet (matieres dont le nom commence par peint)."""
    n = len(o.data.vertices)
    U = np.empty(n * 3, np.float32)
    if "uvm" not in o.data.attributes:
        return o
    o.data.attributes["uvm"].data.foreach_get("vector", U)
    U = U.reshape(-1, 3)
    h, w = A.shape[:2]
    i, k = ((U[:, 1] / (ty or tx)) % 1 * h).astype(int) % h, ((U[:, 0] / tx) % 1 * w).astype(int) % w
    C = A[i, k].copy()
    C[:, :3] *= .5
    set_col(o, "peint", C.astype(np.float32))
    return o


def patchwork(res=1024, T=50.0, seed=5):
    """Velours de recup : pieces inegales, motifs passes, surjets de fil rouge ou creme. Se repete tous les T cm."""
    g = np.random.default_rng(seed)
    q = (np.arange(res) + .5) / res * T
    y, x = np.meshgrid(q, q, indexing="ij")
    t = TAU / T
    X = x + .55 * np.sin(t * 2 * y + 1) + .30 * np.sin(t * (5 * y + 2 * x))
    Y = y + .55 * np.sin(t * 2 * x + 2) + .30 * np.sin(t * (4 * x - 3 * y))
    X, Y = X % T, Y % T
    pal = [A3(*BRIQUE), A3(*MOUTARDE), A3(*CANARD), A3(*PRUNE), A3(.300, .245, .175), A3(.040, .070, .110), A3(.205, .070, .030)]
    fil, creme = A3(*ROUGE), A3(.62, .52, .36)
    C, L = np.zeros((res, res, 3)), np.zeros((res, res))
    rangs_ = np.array([0, .19, .41, .58, .80, 1.0]) * T
    prec = []
    for r, (y0, y1) in enumerate(zip(rangs_, rangs_[1:])):
        n = (4, 3, 5, 3, 4)[r]
        cut = (np.arange(n) + g.uniform(-.22, .22, n) + .37 * r) / n * T
        cut = np.sort(cut % T)
        dernier = -1
        for i in range(n):
            a, b = cut[i], cut[(i + 1) % n]
            u = (X - a) % T
            w = (b - a) % T
            m = (Y >= y0) & (Y < y1) & (u < w)
            libres = [k for k in range(len(pal)) if k != dernier and k not in prec[-1:]]
            c_ = libres[int(g.integers(len(libres)))]
            dernier = c_
            prec.append(c_)
            c, c2 = pal[c_], pal[(c_ + 2 + i) % len(pal)]
            v = Y - y0
            k = int(g.integers(7))
            mo = np.zeros_like(X)
            if k == 1:                                                         # rayures
                mo = (np.sin((u * .9 + v * .4) * TAU / 1.9) > .35) * .75
            elif k == 2:                                                       # pois
                a_, b_ = (u + .85 * (np.floor(v / 1.7) % 2)) % 1.7 - .85, v % 1.7 - .85
                mo = (np.hypot(a_, b_) < .42) * 1.0
            elif k == 3:                                                       # ecossais
                mo = np.maximum((np.abs(u % 3.4 - 1.7) < .55) * .55, (np.abs(v % 3.4 - 1.7) < .55) * .55) + ((np.abs(u % 3.4 - .4) < .10) | (np.abs(v % 3.4 - .4) < .10)) * .8
            elif k == 4:                                                       # fleurettes
                a_, b_ = (u + 1.5 * (np.floor(v / 3.0) % 2)) % 3.0 - 1.5, v % 3.0 - 1.5
                rr, th = np.hypot(a_, b_), np.arctan2(b_, a_)
                mo = (rr < .95 * (.62 + .38 * np.cos(th * 5))) * 1.0 * (rr > .22)
            elif k == 5:                                                       # chevrons
                mo = (np.abs((v + np.abs(u % 2.4 - 1.2)) % 1.2 - .6) < .24) * .6
            col = c * (1 + .10 * np.sin(u * 1.3 + v * .7))[..., None]
            col = col + (c2 * 1.25 + .01 - col) * np.clip(mo, 0, 1)[..., None] * .75
            col = col * g.uniform(.82, 1.18)
            d = np.minimum(np.minimum(u, w - u), np.minimum(v, y1 - y0 - v))
            col = col * (.30 + .70 * sstep(.05, .30, d))[..., None] * (1 + .22 * np.exp(-((d - .55) / .22) ** 2))[..., None]
            C[m] = col[m]
            # Surjet : petits points en biais a cheval sur la couture (bord bas et bord gauche de chaque piece)
            for d_, s_, lim in ((v, u, w), (np.minimum(u, 0) + u, v, y1 - y0)):
                f = fil if g.random() < .62 else creme
                pt = np.abs((s_ + .55 * d_) % 1.45 - .72) - .15
                z = m & (d_ < .85) & (pt < 0) & (s_ > .3) & (s_ < lim - .3)
                C[z] = f * (.75 + .5 * (np.abs(pt) / .15))[z][:, None]
                if f is fil:
                    L[z] = 1
    A = np.concatenate([C * 2, L[..., None]], 2)
    A[L > 0, :3] *= .5                                                         # le fil qui luit garde sa vraie couleur
    return A


def graduations(res=256):
    """Metre-ruban : traits noirs, un long tous les cinq, un point rouge a chaque dizaine. 3.2 cm de large, 6 cm de long."""
    y, x = np.meshgrid((np.arange(res) + .5) / res, (np.arange(res) + .5) / res, indexing="ij")
    A = np.ones((res, res, 4), np.float32) * 2
    A[..., 3] = 0
    k = (y * 10) % 1
    lng = np.where(np.floor(y * 10) % 5 == 0, .52, .26)
    A[(np.abs(k - .5) < .19) & (x < lng)] = (.10, .07, .06, 0)
    A[(np.abs(x - .5) > .455)] = (.55, .40, .22, 0)
    A[np.hypot((x - .74) * 3.2, (y - .55) * 13) < .52] = (1.6, .14, .10, 0)
    return A


# ------------------------------------------------------------------ L'arme
def aiguille(pend=True):
    """Aiguille de voilier haute comme Odile : pointe a trois pans, chas orfevre, bobine de fil rouge qui luit."""
    import armes
    from armes import acier_, bagues, braise_, courbe, filet_, matieres, miroir, poignee, tranche
    matieres()
    braise_("fil_a", ROUGE)
    acier_("argent_b", (.300, .330, .420), rough=.26)
    mk("fil_m", (.330, .018, .014), .6, 0.0, lo=.6, hi=1.6, edge=1.2, scale=.2, ao=3, bump=.08, cavity=.9, genre=None)
    L = []

    def mir_(q, axe=1):
        return q + miroir(q, axe)
    # Fut a huit pans, grave
    L.append(net(lathe([(2.05, -45), (1.9, -30), (1.75, -10), (1.75, 14), (2.0, 34), (2.5, 56), (2.7, 60)], 8, M["argent_a"], "fut"), 12))
    for a in range(4):                                                            # gorges sombres sur un pan sur deux
        b = a * TAU / 4 + PI / 8 * 0
        d = A3(math.cos(b), math.sin(b), 0)
        L.append(net(tube([d * 1.95 + (0, 0, 21), d * 2.1 + (0, 0, 34), d * 2.55 + (0, 0, 55)], [.05, .42, .05], 4, M["corps"]), 20))
    # Pointe : lame a trois valeurs, coeur de fil rouge
    z0, z1 = 55.0, 116.0
    W = [(0, 2.6), (.10, 4.6), (.22, 6.3), (.42, 5.6), (.70, 3.1), (.90, 1.1), (1, 0)]
    co = lambda q: [(0, q), (.55, q), (.80, 0), (1, 0)]
    L += tranche([(0, 0, z0), (0, 0, z1)], W, W, [(0, 2.3), (.22, 2.5), (.6, 1.6), (1, .10)],
                 [(-1, 0, "tranchant"), (-.60, .72, "or_a"), (-.52, .92, "corps"), (co(-.24), 1.0, "or_a"), (co(-.15), .60, "fil_a"), (0, .50, "fil_a"), (co(.15), .60, "or_a"), (co(.24), 1.0, "corps"), (.52, .92, "or_a"), (.60, .72, "tranchant"), (1, 0, None)], 60)
    for s in (1, -1):                                                             # arete du troisieme pan
        L += tranche([(s * 2.0, 0, 57), (s * 5.4, 0, 66), (s * 4.0, 0, 80), (s * 1.4, 0, 100)], [(0, .9), (.35, 1.5), (1, 0)], [(0, .9), (.35, 1.5), (1, 0)], [(0, .9), (1, .1)], [(-1, .1, "tranchant"), (-.1, 1, "argent_a"), (1, .1, None)], 16, nrm=(0, 1, 0), angle=14)
    for i in range(5):                                                            # points de couture graves de part et d'autre du coeur
        z = 70 + i * 5.2
        for sy in (1, -1):
            w = float(courbe(W, np.array([(z - z0) / (z1 - z0)]))[0])
            L += filet_([(2.25 - i * .14, sy * .34 * w, z), (2.18 - i * .14, sy * .47 * w, z + 2.4)], .24, "or_a")
    # Collerettes : des a coudre emboites, picotes
    for zc, r, h, sens in ((50.5, 4.1, 8.5, 1), (19.0, 3.4, 6.0, -1)):
        L.append(net(lathe([(r * .72, zc - h / 2 * sens), (r * .80, zc - h * .40 * sens), (r * .92, zc + h * .25 * sens), (r * 1.12, zc + h * .30 * sens), (r * 1.18, zc + h * .42 * sens), (r * 1.05, zc + h * .5 * sens), (r * .6, zc + h * .46 * sens)], 14, M["or_a"], "de"), 18))
        for k in range(3):
            for i in range(10):
                a = (i + .5 * (k % 2)) * TAU / 10
                q = r * (.82 + .05 * k)
                L.append(net(H.blob((math.cos(a) * q, math.sin(a) * q, zc + (-.26 + .19 * k) * h * sens), (.36, .36, .36), "corps", sub=1), 0))
    poignee(L, -14, 15.5, 1.85, "fil_m", "fil_a", 1.35, .78)
    bagues(L, [(-15, 1.1, 2.7), (-43.5, 1.6, 3.1)], "or_a")
    # Bobine derriere la main
    zb = -28.5
    for s in (1, -1):
        L.append(net(lathe([(1.6, zb + s * 10.2), (3.4, zb + s * 9.8), (5.4, zb + s * 8.2), (5.7, zb + s * 7.2), (5.2, zb + s * 6.6), (2.0, zb + s * 6.4)], 14, M["bois"], "joue"), 20))
        L.append(net(tube([A3(math.cos(a) * 5.75, math.sin(a) * 5.75, zb + s * 7.4) for a in np.linspace(0, TAU, 29)], .34, 5, M["or_a"]), 24))
    prof = [(4.0 + .62 * math.sin(PI * (i + .5) / 13) + (.24 if i % 2 else -.10), zb - 6.6 + 13.2 * i / 12) for i in range(13)]
    L.append(net(lathe(prof, 16, M["fil_a"], "tour"), 12))
    for i in range(3):                                                            # tours croises, plus sombres
        a = np.linspace(0, TAU, 25)
        L.append(net(tube(np.stack([np.cos(a) * 4.95, np.sin(a) * 4.95, zb + (i - 1) * 3.0 + 1.9 * np.sin(a + i * 2.1)], 1), .34, 5, M["fil_m"]), 20))
    # Le chas : deux branches d'argent qui se referment, lisere d'or a l'interieur
    C = [(0, .8, -44), (0, 4.4, -50), (0, 7.0, -60), (0, 7.2, -72), (0, 4.4, -84), (0, .0, -90)]
    q = tranche(C, [(0, 1.8), (.45, 1.9), (1, 1.6)], [(0, 1.8), (.45, 2.5), (1, 1.6)], [(0, 2.0), (.5, 2.2), (1, 1.6)], [(-1, .05, "tranchant"), (-.45, .85, "argent_a"), (.15, 1.0, "corps"), (.45, .95, "or_a"), (1, .45, None)], 34)
    L += mir_(q)
    for t, l, w in ((.20, 10.0, 1.9),):                            # volutes qui s'echappent du chas
        P = spline(np.array(C, float), 40)
        p, d = P[int(t * 39)], unit(P[int(t * 39) + 2] - P[int(t * 39)])
        o_ = A3(0, 1, 0) - d * d[1]
        q = tranche([p + o_ * 1.2, p + o_ * 3.6 - d * l * .10, p + o_ * 5.0 + d * l * .35, p + o_ * 3.6 + d * l * .85], [(0, w), (.5, w * .8), (1, 0)], [(0, w), (.5, w * .8), (1, 0)], [(0, 1.5), (1, .15)], [(-1, .1, "argent_a"), (0, 1, "corps"), (1, .1, None)], 16, angle=16)
        L += mir_(q)
    L.append(net(pointe([(0, 0, -87), (0, 0, -92), (0, 0, -101)], 2.2, .05, "or_a", 9, 6, None, [.7, 1, .04]), 14))
    for s in (1, -1):
        L += [net(x, 24) for x in cabochon((s * 2.0, 0, -47.5), 1.9, 1.9, "fil_a", "or_a", (s, 0, 0), .8, 12, .6)]
    if not pend:                                                                  # (icones : le fil est refait a part)
        return L
    # Le fil : il sort de la bobine, passe le chas, y fait un noeud et retombe
    r = .62
    bas_ = unit(A3(-.74, -.60, -.32))                                             # le bas du monde dans la main
    pv = [(3.6, 3.0, -35), (5.0, 3.6, -44), (4.6, 2.6, -56), (2.0, .4, -66), (-1.6, -.6, -70), (-4.2, .4, -72)]
    p0 = A3(-4.2, .4, -72)
    b2 = unit(np.cross(bas_, (0, 0, 1)))
    P = np.vstack([np.array(pv, float), [p0 + bas_ * l + b2 * o_ + A3(0, 0, -1) * z for l, o_, z in ((9, 1, 2), (22, 4.5, 3), (36, 1.0, 1), (49, -3.5, 2), (60, -1.0, 5), (68, 4.0, 9))]])
    L.append(net(tube(spline(P, 110), np.interp(np.linspace(0, 1, 110), [0, .9, 1], [r, r, .18]), 6, M["fil_a"]), 24))
    P = np.vstack([[(-3.0, -.4, -71), (1.2, -.2, -73), (3.6, 4.4, -76), (2.0, 10.0, -77)], [A3(2.0, 10.0, -77) + bas_ * l + b2 * o_ for l, o_ in ((8, -1.5), (20, -4.5), (31, -2.0), (41, 2.5))]])
    L.append(net(tube(spline(P, 56), np.interp(np.linspace(0, 1, 56), [0, .85, 1], [r * .85, r * .85, .15]), 6, M["fil_a"]), 24))
    for a in np.linspace(0, TAU, 4)[:3]:                                          # noeud au bord du chas
        L.append(net(H.blob((-.8 + math.cos(a) * .9, -.4 + math.sin(a) * .9, -70.4), (1.35, 1.35, 1.2), "fil_a", sub=2), 14))
    return L


# ------------------------------------------------------------------ La tete
def rides(Y):
    """Un visage de 70 ans : sillons, poches, joues creuses, front plisse. Y : repere des yeux, avant = -y."""
    Y = Y.copy()
    dev = sstep(2.0, -1.0, Y[:, 1])

    def creux(K, W, p):
        P = spline(np.array([(a, 0, b) for a, b in K], float), 24)[:, (0, 2)] if len(K) > 2 else np.linspace(K[0], K[1], 16)
        for s in (1, -1):
            Q = P * (s, 1)
            d = np.min(np.stack([np.hypot(Y[:, 0] - a, Y[:, 2] - b) for a, b in Q], 1), 1)
            t = np.argmin(np.stack([np.hypot(Y[:, 0] - a, Y[:, 2] - b) for a, b in Q], 1), 1) / (len(Q) - 1)
            Y[:, 1] += p * np.exp(-(d / W) ** 2) * dev * np.sin(np.clip(t * .86 + .10, 0, 1) * PI) ** .5
    creux([(1.75, -2.4), (2.7, -4.0), (3.4, -5.8), (3.65, -7.4)], .34, .42)       # du nez a la bouche
    creux([(3.25, -7.6), (3.5, -8.9), (3.2, -10.0)], .30, .30)                    # amertume
    creux([(1.7, -1.05), (3.0, -1.80), (4.9, -1.15)], .26, .20)                   # poches
    for z in (4.4, 5.5, 6.6):
        creux([(.2, z + .1), (2.2, z), (4.4, z - .35)], .24, .13)
    creux([(.55, 2.2), (.50, 3.7)], .20, .16)
    for (x, z, rx, rz, p) in ((5.0, -4.4, 1.5, 2.0, .75), (3.9, -9.0, 1.3, .9, -.30), (3.0, -2.6, 1.3, .55, -.16)):       # joues creuses, bajoues, haut des joues
        Y[:, 1] += p * np.exp(-((np.abs(Y[:, 0]) - x) / rx) ** 2 - ((Y[:, 2] - z) / rz) ** 2) * dev
    return Y


def lunettes():
    """Petites lunettes rondes en laiton, basses sur le nez, chainette de perles."""
    L = []
    for s in (1, -1):
        c, n = E0 + A3(s * 3.35, -8.15, -1.25), unit(A3(s * .20, -1, .16))
        u = unit(np.cross((0, 0, 1), n))
        w = np.cross(n, u)
        a = np.linspace(0, TAU, 29)
        L.append(net(tube(c + u * np.cos(a)[:, None] * 2.35 + w * np.sin(a)[:, None] * 2.25, .24, 6, M["laiton"]), 30))
        a = np.linspace(1.9, 3.2, 9)
        L.append(net(tube(c - n * .05 + u * np.cos(a)[:, None] * 1.85 * s + w * np.sin(a)[:, None] * 1.75, [.03, .12, .17, .19, .19, .17, .14, .10, .03], 5, M["eclat"]), 0))
        ext = c + u * (2.35 * (1 if (u[0] * s) > 0 else -1))
        L.append(net(tube(spline([ext, E0 + (s * 6.9, -5.2, -.7), E0 + (s * 8.2, .2, -.1), E0 + (s * 8.4, 2.6, -.6), E0 + (s * 8.1, 3.8, -2.4)], 16), .20, 5, M["laiton"]), 30))
        P = spline([E0 + (s * 8.2, 1.4, -.5), E0 + (s * 9.3, .8, -5.0), E0 + (s * 9.0, 2.2, -10.5), E0 + (s * 7.0, 5.5, -13.5)], 15)
        for i, p in enumerate(P[1:]):
            L.append(net(H.blob(tuple(p), (.36,) * 3, "laiton" if i % 3 else "fil", sub=1), 0))
    L.append(net(tube(spline([E0 + (1.15, -8.75, -.55), E0 + (.5, -9.35, -.10), E0 + (-.5, -9.35, -.10), E0 + (-1.15, -8.75, -.55)], 10), .24, 6, M["laiton"]), 30))
    return L


def coiffure(v):
    """Cheveux gris tires vers un gros chignon traverse d'aiguilles."""
    T = [tailler(crane_cheveux(v, GRIS * .75, 7.6, 2.0, -7.2, .55, 0, 6.5, gonfle=.35, pointe_=.2), 2.6, .8)]
    cap = v.nu - .75
    r = np.random.default_rng(4)
    b = unit(A3(0, .62, .80))
    e = A3(1, 0, 0)
    f = np.cross(b, e)                                                           # f pointe vers la nuque ou le front
    f = f if f[1] < 0 else -f
    for rg in range(2):
        N = 26 - 4 * rg
        for i in range(N):
            a = TAU * (i + .5 * rg) / N
            th0 = math.radians(np.interp(abs(math.degrees(math.atan2(math.sin(a), math.cos(a)))), [0, 45, 90, 135, 180], [89, 97, 109, 116, 116]) - 16 * rg)
            h = f * math.cos(a) + e * math.sin(a)
            D = [b * math.cos(q) + h * math.sin(q) for q in np.linspace(th0, .30, 6)]
            q = sur_crane(v, cap, [tuple(x) for x in D], -.22 + .22 * rg, .95 + .3 * rg, n=8)
            c = GRIS * r.uniform(.75, 1.25) if r.random() < .75 else BLANC * r.uniform(.7, .95)
            T.append(meche4(q, 1.75 * r.uniform(.75, 1.2), c, c + (BLANC - c) * r.uniform(.2, .8), 9, (.06, .70, 1, .95, .6), ep=.42, vrille=r.uniform(-.25, .25)))
    # Chignon : boule tressee
    c0 = E0 + A3(0, 1.7, 2.6) + b * 13.6
    q = H.blob(tuple(c0), (5.0, 5.0, 4.4), "crin", sub=3)
    set_col(q, "peint", np.tile((*GRIS * .45, 0), (len(q.data.vertices), 1)).astype(np.float32))
    T.append(net(q, 24))
    for rg, (r0, n, h0, h1, tw) in enumerate(((5.6, 9, -.55, .75, 1.5), (4.0, 6, .35, 1.0, 1.7))):
        for i in range(n):
            P = []
            for t in np.linspace(0, 1, 7):
                el = (h0 + (h1 - h0) * t) * PI / 2
                a = TAU * i / n + tw * t + rg
                P.append(c0 + (e * math.cos(a) + f * math.sin(a)) * math.cos(el) * r0 * (1.02 if rg == 0 else 1.25) + b * math.sin(el) * (r0 * .92 + 1.3 * rg))
            c = GRIS * r.uniform(.8, 1.3)
            T.append(meche4(P, 2.5 - .5 * rg, c, BLANC * r.uniform(.75, 1.05) if i % 2 else c * 1.5, 12, (.4, 1, 1.05, .85, .10), ep=.52, axe=None, dehors=None if 0 else tuple(P[3] - c0)))
    # Meches echappees
    for s, dx, l in ((1, 0, 8.5), (-1, .4, 6.5), (1, .9, 5.0), (-1, 1.0, 9.5)):
        p = E0 + A3(s * (6.7 + dx * .3), -3.6 + dx * 1.4, 3.6)
        T.append(meche4([p, p + (s * 1.4, -1.0, -1.6), p + (s * 1.8, -.7, -l * .6), p + (s * .8, -1.6, -l)], .62, GRIS * 1.2, BLANC, 9, (.5, 1, .8, .5, .03)))
    # Aiguilles : a tricoter (bois, boule) et a coudre (chas), en eventail
    for i, (ang, l, dy, ty) in enumerate(((-58, 25, .30, 0), (-26, 21, -.10, 1), (4, 27, .25, 2), (33, 22, -.15, 1), (62, 26, .20, 0))):
        a = math.radians(ang)
        d = unit(e * math.sin(a) + (b * .86 + A3(0, .30 + dy, .55)) * math.cos(a))
        p0, p1 = c0 - d * 8.5, c0 + d * (l - 6)
        m_ = ("os", "acier_v", "bois")[ty]
        T.append(net(pointe([p0, p0 + d * 3, c0, p1], .62, .06, m_, 9, 7, None, [.06, .8, 1, 1]), 24))
        if ty == 1:
            w = unit(np.cross(d, (0, 1, .2)))
            q = np.linspace(0, TAU, 17)
            T.append(net(tube(p1 + d * 1.7 + d * np.cos(q)[:, None] * 2.0 + w * np.sin(q)[:, None] * .85, .40, 5, M["acier_v"]), 24))
            g = -1 if ang < 0 else 1
            P = [p1 + d * 2, p1 + A3(g * 2.0, 2.0, -.5), p1 + A3(g * 3.4, 3.8, -7), p1 + A3(g * 2.2, 5.0, -15), p1 + A3(g * 3.6, 4.4, -22)]
            T.append(net(tube(spline(P, 22), np.interp(np.linspace(0, 1, 22), [0, .85, 1], [.28, .28, .06]), 5, M["fil"]), 24))
        else:
            T.append(net(H.blob(tuple(p1 + d * .8), (1.55, 1.55, 1.55), "fil" if ty == 2 else "perle", sub=2), 16))
    return T


def pelote(S, n):
    """Pelote a epingles en guise d'epaulette : tomate de velours a cotes, epingles de verre."""
    n = unit(n)
    u = unit(np.cross(n, (0, 1, 0)))
    w = np.cross(n, u)
    o = H.blob((0, 0, 0), (1, 1, 1), "pelote", sub=4)
    P = getV(o)
    a = np.arctan2(P[:, 1], P[:, 0])
    k = np.hypot(P[:, 0], P[:, 1])
    r = 1 - .16 * np.abs(np.cos(a * 4)) ** 5 * k ** .7
    P = np.stack([P[:, 0] * r * 9.0, P[:, 1] * r * 9.4, P[:, 2] * (6.0 - 1.6 * np.exp(-(k / .28) ** 2) * (P[:, 2] > 0))], 1)
    setV(o, S + P[:, :1] * u + P[:, 1:2] * w + P[:, 2:] * n)
    L = [tailler(o, 3.4, .55, 16, 3)]
    for i in range(8):                                                         # fil dans les cotes
        b = (i + 0) * TAU / 8
        d = u * math.cos(b) + w * math.sin(b)
        t = np.linspace(.18, 1.45, 9)
        Q = np.array([S + d * (math.sin(x) * (9.2 * .87)) + n * (math.cos(x) * 6.0 + .10 - 1.2 * math.exp(-(x / .3) ** 2)) for x in t])
        L.append(net(tube(Q, [.10, .38, .40, .40, .40, .40, .40, .38, .10], 5, M["fil"]), 24))
    for i in range(6):                                                         # collerette de feuilles
        b = i * TAU / 6 + .3
        d = u * math.cos(b) + w * math.sin(b)
        L.append(petale(S + n * 4.7 + d * .6, d + n * .10, n, 6.2, 1.9, "canard", None, -.20, .3, .2, 7, 5))
    r_ = np.random.default_rng(9)
    for i in range(15):                                                        # epingles
        b, q = i * 2.4 + .4, .32 + .85 * ((i * .618) % 1)
        d = unit((u * math.cos(b) * .95 + w * math.sin(b)) * math.sin(q) + n * math.cos(q))
        p = S + (u * (d @ u) * 9.0 + w * (d @ w) * 9.4) + n * (d @ n) * 6.0
        l = r_.uniform(4.5, 8.5)
        d2 = unit(d + n * .25 + r_.normal(size=3) * .10)
        L.append(net(tube([p - d2 * 1, p + d2 * l], [.20, .20], 5, M["acier_v"]), 24))
        L.append(net(H.blob(tuple(p + d2 * l), (.95,) * 3, ("fil", "perle", "moutarde", "fil", "canard")[i % 5], sub=2), 14))
    return L


def bobine(c, d, r, h, mat, tige=True):
    """Petite bobine de fil : deux joues de bois, un ventre de fil raye."""
    c, d = np.asarray(c, float), unit(d)
    u = unit(np.cross(d, (.2, 1, .1)))
    L = []
    for s in (1, -1):
        q = c + d * s * h * .5
        L.append(net(tube([q - d * h * .09, q - d * h * .04, q + d * h * .06, q + d * h * .09], [r * .70, r, r, r * .8], 10, M["bois"]), 24))
    k = np.linspace(-.40, .40, 9)
    L.append(net(tube([c + d * h * x for x in k], [r * (.78 + (.07 if i % 2 else 0)) for i in range(9)], 10, M[mat]), 14))
    return L


def ciseaux(c, s=1.0):
    """Ciseaux de couturiere pendus a la ceinture."""
    from armes import tranche
    c = np.asarray(c, float)
    L = []
    for k in (1, -1):
        L += [(x) for x in tranche([c + A3(k * .7, 0, 0) * s, c + A3(-k * .9, 0, -8) * s, c + A3(-k * 1.2, 0, -16) * s], [(0, .9 * s), (.4, 1.2 * s), (1, 0)], [(0, .9 * s), (.4, 1.0 * s), (1, 0)], [(0, .6 * s), (1, .2 * s)], [(-1, .1, "acier_v"), (0, 1, "acier_v"), (1, .1, None)], 10, nrm=(0, 1, 0))]
        a = np.linspace(0, TAU, 17)
        L.append(net(tube(c + np.stack([k * 2.2 + np.cos(a) * 1.9, 0 * a - .1 * k, 4.4 + np.sin(a) * 2.9], 1) * s, .55 * s, 6, M["laiton"]), 24))
    L.append(net(H.blob(tuple(c + A3(0, -.7, -.2) * s), (.75 * s, .5 * s, .75 * s), "laiton", sub=2), 20))
    return L


def champion6():
    reset()
    rig("Quinn")
    S_ = lambda c, **k: (c, dict(soie=1, **k))
    mats3(peint_velours=S_((.50, .50, .50), lo=.62, hi=1.5), brique=S_(BRIQUE), moutarde=S_(MOUTARDE), canard=S_(CANARD), prune=S_(PRUNE), doubl=S_((.120, .040, .075)), jupon=S_((.052, .036, .058)), lin=S_((.400, .335, .235)), lin2=S_((.300, .235, .150)), metre=S_((.50, .50, .50), lo=.8, hi=1.2),
          creme=S_((.520, .465, .370)), pelote=S_((.360, .050, .034)), bande=S_((.470, .400, .290)), rayure=S_((.105, .060, .085)),
          botte=((.095, .042, .034), dict(rough=.45, edge=1.7, scale=.07, ao=6, bump=.1, cavity=.9)), cuirb=((.170, .078, .036), dict(rough=.5, edge=1.7, scale=.07, ao=6, bump=.1, cavity=.9)), os=((.480, .400, .290), dict(rough=.45, edge=1.3)), perle=((.480, .440, .380), dict(laque=1)),
          laiton=((.420, .245, .070), dict(rough=.32, metal=1.0, edge=1.9, scale=.05, ao=5, bump=.05, cavity=.9)), acier_v=((.330, .355, .430), dict(rough=.26, metal=1.0, edge=1.9, scale=.05, ao=5, bump=.05, cavity=.85)), fil=(ROUGE, dict(glow=1)), eclat=((1.0, 1.0, 1.0), dict(glow=1)))
    PW, GR_ = patchwork(), graduations()
    etoffe("peint_velours", image_("patchwork", PW), 50.0)
    AT.MOTIFS["metre_r"] = image_("metre_r", GR_)
    etoffe("metre", AT.MOTIFS["metre_r"], 3.2, 13.0)
    for m, c in (("metre", (.66, .36, .070)),):
        p = PASS[M[m].name]
        k_ = object.__new__(Nodes)
        k_.m, k_.t = M[m], p["tree"]
        p["C"] = k_.mix(1.0, p["C"], tuple(2 * x for x in c), "MULTIPLY")
        M[m].diffuse_color = (*c, 1)
    brode("brique", "feuilles", 6.0, (.170, .024, .016), None, .0, .55)
    brode("canard", "nuages", 9.0, (.045, .230, .250), None, .0, .45)
    brode("jupon", "asanoha", 5.0, (.095, .060, .100), (1.5, 26), .0, .7, 8.0)
    bd.PLANS.clear()
    bd.PLANS.update(peint_velours=6.5, brique=5.5, canard=5.5, moutarde=5.0, jupon=7.0, lin=6.5, creme=4.0, botte=5.0)
    o = []
    k = Chair(o, "femme", {"chest": .95, "neck": .92, "spine": .93, "clav": .96, "upper": .95, "fore": .96, "mi": .95, "hand": 1.08, "thigh": .96, "shin": .98})
    ri = tuple(np.array(TEINT) * (.52, .36, .35))
    clair = tuple(np.minimum(np.array(TEINT) * 1.22, 1))
    v, T = tete4(k, TEINT, dict(menton=(0, -.55, .55), menton2=(-.45, -.25, .60), angle=(-.45, 0, .25), arcade=(0, -.10, -.35), racine=(0, .05, 0), nez=(0, -.60, -.55), base_nez=(0, -.15, -.25), aile=(-.05, 0, -.10), pommette=(.15, -.30, .15), joue=(-.35, .55, -.10), bouche=(.30, .10, .72), levre=(0, .30, .10), tempe=(-.25, .15, 0), coin_ext=(.10, 0, -.12), oreille=(.25, 0, -.35)), 15500, 1.02, retouche=rides,
                 iris=(.16, .32, .30), sourcil=tuple(GRIS * 1.25), levres=(.360, .135, .125), fronce=-.10, epais=.62, taches=46, trait_=.85, fard=(.330, .150, .150),
                 sourcils=[(1.15, 2.15), (2.5, 2.78), (4.1, 2.95), (5.3, 2.30), (6.0, 1.55)],
                 marques=[([(1.70, -2.5), (2.65, -4.0), (3.35, -5.8), (3.62, -7.3)], [.03, .14, .13, .03], ri, .80, True), ([(3.35, -7.5), (3.55, -8.7), (3.30, -9.8)], [.02, .10, .02], ri, .65, True),
                          ([(2.0, -1.10), (3.1, -1.62), (4.8, -1.05)], [.02, .08, .02], ri, .60, True), ([(5.05, .28), (5.8, .85), (6.5, 1.15)], [.06, .05, .01], ri, .72, True), ([(5.15, -.05), (6.0, .05), (6.8, -.05)], [.06, .05, .01], ri, .72, True), ([(5.0, -.42), (5.8, -.85), (6.5, -1.35)], [.05, .05, .01], ri, .66, True),
                          ([(-4.3, 4.15), (-1.8, 4.55), (.4, 4.35), (2.6, 4.75), (4.5, 4.35)], [.01, .075, .07, .075, .01], ri, .60, False), ([(-3.6, 5.40), (-1.2, 5.65), (1.2, 5.45), (3.8, 5.70)], [.01, .07, .07, .01], ri, .55, False), ([(-2.8, 6.55), (0, 6.72), (3.0, 6.60)], [.01, .06, .01], ri, .45, False),
                          ([(.55, 2.0), (.42, 3.3)], [.02, .09], ri, .60, True), ([(2.45, -6.50), (2.95, -6.12), (3.25, -5.70)], [.13, .09, .01], tuple(np.array(ri) * .55), .85, True), ([(1.0, -5.75), (1.1, -6.25)], [.02, .05], ri, .5, True), ([(1.75, -5.95), (1.9, -6.5)], [.02, .05], ri, .5, True), ([(.35, -5.6), (.35, -6.1)], [.02, .045], ri, .45, True), ([(1.3, -8.0), (1.4, -8.5)], [.045, .01], ri, .45, True),
                          ([(4.9, -3.4), (5.5, -4.8), (5.4, -6.4)], [.01, .07, .01], ri, .42, True), ([(-.2, -2.4), (0, -.2)], [.10, .16], clair, .35, False)])
    T += [tag(q, "head") for q in lunettes() + coiffure(v)]
    for s in (1, -1):                                                          # dormeuses : un bouton de nacre
        T += [tag(q, "head") for q in cabochon(tuple(E0 + (s * 8.45, 1.3, -4.6)), .85, .85, "perle", "laiton", (s, -.5, 0), .3, 10, .3)]
    log("tete")
    tv, D = k.vt, k.T
    # Chemisier a col montant, broche
    q = k.peau(TRONC, lambda p: (p[:, 2] < 150) & (p[:, 2] > 126) & (np.abs(p[:, 0]) < 9) & (p[:, 1] < 4), "creme", nom="chemise")
    setV(q, getV(q) + getN(q) * .25)
    apply_mod(q, "DECIMATE", ratio=.25)
    o.append(tag(net(q, 24), "auto"))
    o.append(tag(col_montant(147.0, 154.6, 8.4, 6.9, "creme", "moutarde", 1.4, 0, h=lambda u: -.9 * np.cos(TAU * u), doublure="creme"), "neck"))
    a = np.linspace(0, TAU, 100, endpoint=False)[None]
    c = np.linspace(0, 1, 5)[:, None]
    rr = 6.7 + 3.3 * c + .85 * np.sin(a * 16) * c                               # petite fraise au bord du col
    X = np.stack([np.sin(a) * rr, 1.7 - np.cos(a) * rr, 154.4 - .9 * np.cos(a) + 2.2 * c + .9 * np.cos(a * 16) * c], 2)
    T.append(tag(coque(X, "bande", None, (0, 1.4, 140), .25, .3, .1, .1, 0, 96, 4, True, (0, 0, 0, 0), True, angle=22), "neck"))
    for i in range(3):                                                         # jabot court
        z0, L_, w_ = 147.0 - i * 4.4, 7.0 + .5 * i, 3.6 + .75 * i
        f = lambda u, w: ((u * 2 - 1) * w_ * (.45 + .75 * w), -10.2 - .5 * i - 2.6 * w ** .8 + 1.0 * np.sin(u * TAU * 2.5 + i) * w, z0 - L_ * w)
        o.insert(0, pan(f, "bande", None, 7, 21, .3, .3, (0, 20, z0), "chest", 0, (0, 0, 0, 0), None, None, 20, 5))
    o += [tag(x, "chest") for x in cabochon((0, -12.6, 147.6), 2.1, 2.1, "fil", "laiton", (0, -1, .25), .9, 14, .6)]
    # Corsage prune lace de rouge
    corsage(k, D, lambda a: 137.5 - 9.0 * np.exp(-(a / .34) ** 2) + 2.0 * np.abs(a), lambda a: 97.0 + 0 * a, "prune", "laiton", 1.5, .5, 0, .2, None, .5, lisse=1.2)
    for i in range(6):
        z = 126.5 - i * 4.6
        for s in (1, -1):
            P = [tv.onto(D, [(s * x, 0, z + s * 0 - dz)], (0, -1, 0), 2.1)[0] for x, dz in ((2.6, 0), (0, 2.3), (-2.6, 4.6))]
            o.append(tag(net(tube(P, .26, 5, M["fil"]), 20), "belly"))
    # Jupe longue, volant ; tablier de toile
    k.tronc(jupe([(13.4, 101), (16.0, 90), (18.6, 66), (22.0, 38), (25.5, 17.5)], 15, 1.9, "jupon", "prune", squash=.86, y=-1.0, seed=4, ep=.5, bord=1.4, n=18, m=90, doublure="sombre", wave=.30), "skirt") if 0 else o.append(jupe([(13.4, 101), (16.0, 90), (18.6, 66), (22.0, 38), (25.5, 17.5)], 15, 1.9, "jupon", "prune", squash=.86, y=-1.0, seed=4, ep=.5, bord=1.4, n=18, m=90, doublure="sombre", wave=.30))
    tx = lambda u, w: (u * 2 - 1) * (8.6 + 6.0 * w)
    ty = lambda u, w: -12.6 - 2.2 * np.clip(w * 5, 0, 1) - 9.0 * w + 6.4 * np.abs(u * 2 - 1) ** 2.2 * (.5 + .5 * w) + .9 * pli(u * TAU * 2.5) * w
    ch = dechire(16, 8, (0, 1.4), 1)
    f = lambda u, w: (tx(u, w), ty(u, w), 101.5 - 66 * w + 4.0 * np.abs(u * 2 - 1) ** 3 * w + .5 * ch(u) * w ** 5)
    o.append(pan(f, "lin", "lin2", 26, 27, .5, 1.2, (0, 40, 80), "skirt", .30, (0, 1, 1, 1), "lin2", (.7, .3), 24, 24))
    pt = lambda u, w, off=0.0: A3(float(tx(np.array(u), np.array(w))), float(ty(np.array(u), np.array(w))) - .9 - off, float(101.5 - 66 * w + 4.0 * abs(u * 2 - 1) ** 3 * w))
    for u0, u1, w0, w1, m_, tr_ in ((.07, .48, .17, .43, "lin2", "moutarde"), (.55, .93, .21, .42, "canard", "lin2"), (.58, .84, .56, .73, "brique", None)):       # poches et piece rapportee
        g_ = lambda u, w: tuple(np.moveaxis(np.array([[pt(u0 + (u1 - u0) * a, w0 + (w1 - w0) * b, (1.5 * math.sin(a * PI) ** .5 * (1 - .4 * b)) if tr_ else .1) for a, b in zip(ra, rb)] for ra, rb in zip(u, w)]), -1, 0))
        o.append(pan(g_, m_, tr_, 7, 10, .5, .8, (0, 40, 80), "skirt", .12, (1, 1, 1, 1), None, None, 9, 6))
        n_ = 9
        for i in range(n_):                                                    # gros points rouges autour
            for a, b in (((u0 + (u1 - u0) * (i + .5) / n_), w1), ) if tr_ else (((u0 + (u1 - u0) * (i + .5) / n_), w1), ((u0 + (u1 - u0) * (i + .5) / n_), w0)):
                p = pt(a, b, .55)
                o.append(tag(net(tube([p + (-.35, 0, -.95), p + (0, -.35, 0), p + (.35, 0, .95)], [.12, .26, .12], 5, M["fil"]), 0), "skirt", .12))
        if not tr_:
            for i in range(4):
                for a in (u0, u1):
                    p = pt(a, w0 + (w1 - w0) * (i + .5) / 4, .55)
                    o.append(tag(net(tube([p + (-.9, 0, -.3), p + (0, -.35, 0), p + (.9, 0, .3)], [.12, .26, .12], 5, M["fil"]), 0), "skirt", .12))
    for u_, w_, m_, r_, h_ in ((.13, .155, "canard", 1.7, 5.2), (.235, .135, "fil", 1.9, 6.0), (.345, .15, "moutarde", 1.7, 5.0), (.435, .17, "creme", 1.5, 4.6), (.64, .19, "prune", 1.6, 5.0), (.75, .18, "fil", 1.6, 5.2)):
        o += [tag(q, "skirt", .10) for q in bobine(pt(u_, w_, 1.7), (.12 * (1 if u_ < .3 else -1), .05, 1), r_, h_, m_)]
    p = pt(.86, .185, 1.6)                                                     # craie et metre pliant
    o.append(tag(poutre([p + (0, 0, -2), p + (.8, 0, 4.5)], [1.0], [.45], "os", (0, 1, 0), 5, 8, 2, 20), "skirt", .10))
    # Manteau en patchwork
    ch = dechire(20, 9, (.2, 2.6), 2)
    tr, tl = lambda z: -np.interp(z, [22, 80, 104, 128, 150], [1.10, .98, .78, .74, .60]), lambda z: np.interp(z, [22, 80, 104, 128, 150], [1.22, 1.06, .82, .74, .60])
    q, G = manteau(D, tv, 150.0, 21, tr, tl, "peint_velours", "brique", "doubl", 1.9, (15, 25), 7, 2.5, lambda u: ch(u) * .8 - 3 * np.sin(PI * u) ** 2, seed=6, bord=1.5, taille=100)
    o.append(teint_croquis(q, PW, 50.0))
    etq = lambda P: (np.where(P[:, 2] > 98, H.ID["auto"], H.ID["skirt"]), .45 * np.clip((100 - P[:, 2]) / 79, 0, 1) ** 1.4)
    dehors = lambda p: unit((p - A3(0, -1, p[2])) * (1, 1, 0))
    for b_ in (4, -5):                                                         # surjet rouge le long des bords
        for i in range(24, 43, 1):
            p, q_ = G[i, b_], G[min(43, i + 1), b_]
            d, t_ = dehors(p), unit(q_ - p)
            s_ = np.cross(t_, d)
            o.append(etiquette(net(tube([p + d * .9 - s_ * 1.0 - t_ * .5, p + d * 1.45, p + d * .9 + s_ * 1.0 + t_ * .5], [.14, .34, .14], 5, M["fil"]), 0), etq))
    for b_ in (0, 1):                                                          # col chale
        Q = (G[:25, :9] if b_ == 0 else G[:25, -9:][:, ::-1])[:, ::-1]
        d = unit((Q - (0, -1, 0)) * (1, 1, 0))
        t_, w_ = np.linspace(0, 1, 9)[None, :, None], np.linspace(0, 1, 25)[:, None, None]
        c_ = Q[:, -1:] + (Q - Q[:, -1:]) * (1.40 * np.sin(np.clip(w_ * .98 + .10, 0, 1) * PI) ** .5)
        c_ = c_ + d * (1.0 + 1.9 * np.sin(t_ * PI * .7))
        o.append(tag(coque(c_, "brique", "moutarde", (0, -1, 130), .7, .7, .24, .14, -.4, 10, 22, False, (0, 1, 1, 1), True, angle=24), "chest"))
        for i, m_ in ((9, "perle"), (15, "canard"), (21, "laiton")):           # boutons depareilles
            p = c_[i, 4] + d[i, 4] * .8
            o += [tag(x, "chest") for x in cabochon(tuple(p), 1.15, 1.15, m_, "laiton", tuple(d[i, 4]), .35, 10, .3)]
    # Metre-ruban autour du cou
    P = [(-9.5, -16.8, 103), (-9.4, -16.6, 116), (-9.0, -15.2, 130), (-9.2, -10.5, 144), (-8.8, -2.0, 153.0), (-4.5, 6.0, 155.2), (3.5, 6.4, 155.2), (8.6, -1.5, 153.2), (9.4, -10.5, 144), (9.6, -15.6, 130), (10.2, -16.6, 121)]
    o.append(ruban(P, 1.55, "metre", None, (1, 0, 0), "chest", 0, .35, .3, 70, dehors=(0, 0, 128)))
    for p, z in ((P[0], -1), (P[-1], -1)):
        o.append(tag(poutre([A3(*p) + (0, -.2, .8), A3(*p) + (0, -.2, -.9)], [1.75], [.42], "laiton", (0, 1, 0), 5, 8, 2, 20), "chest"))
    # Manches gigot : canard a gauche, brique a droite ; avant-bras ajuste, revers patchwork
    for c_, m_, sd in (("l", "canard", 5), ("r", "brique", 8)):
        k.membre(fourreau(k.c + (k.b - k.c) * .20, k.a, (0, 1.17), ([0, .12, .36, .50, .60, .74, .88, 1, 1.09, 1.17], [4.6, 5.3, 6.1, 6.2, 7.0, 9.4, 10.6, 9.6, 6.6, 2.0]), m_, None, 6, .75, 30, 46, fronce=((.40, .10, 30, .55), (.20, .10, 34, .35)), seed=sd, nv=30), "auto", c_)
        a_, b_ = k.c + (k.b - k.c) * .10, k.c + (k.b - k.c) * .46
        k.membre(teint_croquis(fourreau(b_, a_, (0, 1), ([0, .12, 1], [5.9, 6.6, 7.8]), "peint_velours", "moutarde", 0, 0, 12, 36, .6, .8, (1, 1), dos=True, nv=10, seed=sd), PW, 50), "lowerarm_l", c_)
        for i in range(12):                                                    # surjet de la couture d'epaule
            pass
    for q in bandage(k.vb, k.A, k.c, k.b, .56, .68, 2, 1.0, "fil", 1.6, 3):     # brassards de fil
        bpy.data.objects.remove(q)
    # Mains : peau fripee, des d'argent a gauche, paumelle de voilier a droite
    for s, t in ((1, "hand_l"), (-1, "hand_r")):
        q = k.peau(MAIN, lambda p, s=s: p[:, 0] * s > 0, teint=TEINT, nom="main")
        apply_mod(q, "DECIMATE", ratio=.45)
        o.append(tag(net(q, 24), t))
    for d in ("thumb", "index", "middle", "ring", "pinky"):
        a, b = A3(*j(d + "_02", 1)), A3(*j(d + "_03", 1))
        e = unit(b - a)
        g_ = 1.12 if d == "thumb" else .92 if d == "pinky" else 1.0
        o.append(tag(net(tube([b - e * .3, b + e * .15, b + e * .3, b + e * 2.0, b + e * 2.9, b + e * 3.3], [1.26 * g_, 1.32 * g_, 1.12 * g_, .98 * g_, .78 * g_, .15], 9, M["acier_v"]), 20), "hand_l"))
        a_ = np.linspace(0, TAU, 13)
        u = unit(np.cross(e, (0, 1, 0)))
        o.append(tag(net(tube(b + e * .9 + u * np.cos(a_)[:, None] * 1.10 * g_ + np.cross(e, u) * np.sin(a_)[:, None] * 1.10 * g_, .17, 4, M["fil"]), 0), "hand_l"))
    o.append(tag(tailler(poutre([prise((6.6, 4.4, 0))[0], prise((3.4, 5.5, 0))[0], prise((.4, 5.0, 0))[0]], [3.0, 3.7, 3.7], [.5, .7, .5], "cuirb", tuple(prise((0, 1, 0))[0] - prise((0, 0, 0))[0]), 4, 12, 5, 20), 2, .5), "hand_r"))
    o += [tag(x, "hand_r") for x in cabochon(tuple(prise((3.2, 6.1, 0))[0]), 1.6, 1.6, "laiton", "acier_v", tuple(prise((0, 1, 0))[0] - prise((0, 0, 0))[0]), .5, 10, .5)]
    k.membre(fourreau(k.c, k.b, (-.02, .13), ([-.02, .06, .13], [3.9, 4.4, 4.7]), "cuirb", "laiton", 0, 0, 6, 26, .5, .35, (1, 1), nv=4), "lowerarm_l", "r")
    # Pelote d'epaule
    n_ = unit(A3(.62, -.10, .78))
    for q in pelote(k.a + A3(2.8, -.5, 6.6), n_):
        k.membre(q, "pad_l", "l")
    k.membre(coque(grille(lambda u, w: tuple(np.moveaxis(k.a + A3(2.8, -.5, 6.6) - n_ * 3.6 + unit(np.cross(n_, (0, 1, 0))) * (np.cos(TAU * u) * (8.0 + 3.6 * w))[..., None] + np.cross(n_, unit(np.cross(n_, (0, 1, 0)))) * (np.sin(TAU * u) * (8.6 + 3.6 * w))[..., None] - n_ * (3.4 * w ** 1.6 + .5 * np.sin(TAU * u * 9) * w)[..., None], -1, 0)), 6, 61)[:, :-1], "moutarde", "brique", tuple(k.a), .5, .7, .2, .14, 0, 54, 5, True, (0, 1, 0, 0), True, angle=24), "pad_l", "l")
    # Epaule droite : rangee d'aiguilles piquees dans un ecusson
    # Ceinture, ciseaux, clefs, grosse bobine dans le dos
    o.append(bague(tv, D, 101.0, 2.4, .5, .6, "cuirb", "laiton", 3.2, .8, t="pelvis", bord=.4))
    o += [tag(x, "pelvis") for x in boucle4(tv.onto(D, [(0, 0, 101.0)], (0, -1, 0), 4.6)[0], (0, -1, 0), (1, 0, 0), 3.0, 2.9, "laiton", .5)]
    import armes
    armes.matieres()
    o += [tag(q, "pelvis") for q in ciseaux((-13.6, -13.6, 92.5), 1.0)]
    o.append(tag(net(tube(spline([(-13.4, -13.2, 97), (-12.6, -12.8, 99.5), (-12.0, -12.0, 101)], 6), .35, 5, M["cuirb"]), 24), "pelvis"))
    cb, db = A3(0, 21.8, 103.5), unit(A3(1, 0, -.20))
    for s in (1, -1):
        q = cb + db * s * 11.0
        o.append(tag(net(tube([q - db * s * 1.6, q - db * s * .9, q + db * s * .5, q + db * s * 1.1], [6.0, 8.8, 8.8, 7.2], 16, M["bois"]), 24), "pelvis"))
        o.append(tag(net(tube([q + db * s * .6, q + db * s * 1.9], [3.6, 3.0], 10, M["laiton"]), 24), "pelvis"))
        for i in range(6):
            a = i * TAU / 6
            u = unit(np.cross(db, (0, 1, 0)))
            o.append(tag(net(H.blob(tuple(q + db * s * 1.0 + (u * math.cos(a) + np.cross(db, u) * math.sin(a)) * 5.4), (.8, .8, .8), "laiton", sub=1), 20), "pelvis"))
    kk = np.linspace(-9.6, 9.6, 15)
    o.append(tag(net(tube([cb + db * x for x in kk], [6.6 + .8 * math.cos(x / 9.6 * 1.4) + (.32 if i % 2 else -.12) for i, x in enumerate(kk)], 16, M["fil"]), 12), "pelvis"))
    u, w = unit(np.cross(db, (0, 1, 0))), np.cross(db, unit(np.cross(db, (0, 1, 0))))
    for i in range(4):
        a = np.linspace(0, TAU, 25)
        o.append(tag(net(tube(cb + db * ((i - 1.5) * 4.0 + 2.2 * np.sin(a + i))[:, None] + u * np.cos(a)[:, None] * 7.65 + w * np.sin(a)[:, None] * 7.65, .36, 5, M["brique"]), 20), "pelvis"))
    for s in (1, -1):                                                          # sangles de la bobine
        q = cb + db * s * 13.4
        o.append(ruban([q + (0, -.5, 0), q + (s * 1.5, -5, 1.5), q + (s * 2.0, -10.5, .5), (s * 14.2, -1.0, 101.0)], 1.3, "cuirb", None, (0, 0, 1), "pelvis", 0, .6, .3, 16))
    P = [cb + (5, 5.5, -5.5), cb + (6.5, 7.5, -14), cb + (4.0, 8.0, -26), cb + (6.0, 9.0, -38), cb + (3.5, 10.5, -50)]        # bout de fil qui traine
    o.append(tag(net(tube(spline(P, 30), np.interp(np.linspace(0, 1, 30), [0, .85, 1], [.42, .42, .08]), 5, M["fil"]), 24), "skirt", lambda Q: .5 * np.clip((100 - Q[:, 2]) / 50, 0, 1)))
    # Bas rayes, bottines a boutons
    for i, (t0, t1) in enumerate(((.24, .33), (.33, .42), (.42, .51))):
        k.membre(fourreau(k.p, k.g, (t0 - .006, t1 + .006), ([t0, t1], [5.4 + i * .3, 5.7 + i * .3]), "moutarde" if i % 2 else "rayure", None, 0, 0, 5, 30, .4, .3, (0, 0), seed=i, nv=4), "calf_l")
    F = chausse(k, "botte", "sombre", 19, pointe_=1.04)
    vj = k.vj
    for z in (6.5, 10, 13.5, 17):
        p = vj.onto(F, [(30, -3.6, z)], (1, 0, 0), 1.2)[0]
        k.membre(net(H.blob(tuple(p), (.5, .7, .7), "laiton", sub=2), 25), "calf_l")
    k.membre(tailler(plaque(vj, F, .1, 1.2, np.maximum(vj.Z - 2.4, .02 - vj.Z), "sombre", 1500, .3), 3.0, .6), "foot_l")
    o += [to_hand(q, -1) for q in aiguille()]
    log("corps")
    return o, T


# ------------------------------------------------------------------ Vue de l'arme seule
def voir_arme(f, num, ech=2.75, garde=None):
    reset()
    import armes
    armes.tissus()
    L = f()
    log("arme", num, "triangles", sum(len(q.data.loops) - 2 * len(q.data.polygons) for q in L))
    P = np.concatenate([getV(q) for q in L])
    lo, hi = P.min(0), P.max(0)
    c = tuple((lo + hi) / 2)
    h = max(hi[2] - lo[2], (hi[1] - lo[1]) * 1.9)
    n = h * ech
    croquis("A%s" % num, [("a", 0, 0, n, (420, 840), c), ("b", -48, 12, n, (420, 840), c), ("c", 0, 0, n * .42, (420, 840), (c[0], c[1], hi[2] - h * .20)), ("d", -35, 10, n * .42, (420, 840), (c[0], c[1], lo[2] + h * .22))])


if __name__ == "__main__":
    if sys.argv[-1].startswith("arme"):
        voir_arme(aiguille, 6)
        log("FINI")
    else:
        principal(globals())
