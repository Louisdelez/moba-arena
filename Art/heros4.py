"""Les champions, cinquieme version : vrai corps, visage taille en plans, une idee forte et une origine differente par champion (voir CONCEPTS.md).

Lancer : blender -b --factory-startup -P Art/heros4.py -- croquis0 | champion0
croquis = couleurs a plat, quelques secondes ; champion = peinture, export et apercus.
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import anatomie
import bd
from bd import *
from anatomie import Chair, prise, tete4, peau4, niveau, MAIN, AVANT, TRONC, BRAS, TETE, CUISSE, TIBIA, PIED

brancher(sys.modules[__name__])
_coque = bd._coque
A3 = lambda *a: np.array(a, float)
_mk = H.mk


def mk(k, c, *a, **kw):
    _mk(k, c, *a, **kw)
    M[k].diffuse_color = (*np.clip(np.array(c, float) * 1.25, 0, 1), 1)


AT.mk = mk


# ------------------------------------------------------------------ Pieces communes
def etiquette(o, f):
    """Etiquettes de peau variables dans une meme piece : f(P) -> (numero, tissu)."""
    P = getV(o)
    i, w = f(P)
    C = np.zeros((len(P), 4), np.float32)
    C[:, 0], C[:, 1], C[:, 3] = i, w, 1
    set_col(o, "skin", C)
    return o


def manteau(D, v, zh, zb, tr, tl, mat, trim=None, doublure=None, off=1.6, evase=(9, 20), plis=9, amp=2.2, ourlet=None, n=44, m=96, ax=-1.0, taille=99.0, seed=1, bord=1.3, ep=.6, nu=72, nv=26, cotes=(0, 1, 1, 1), wave=.45, serre=0.0):
    """Manteau d'une piece : epouse le buste jusqu'a la taille puis s'evase en pans. tr, tl = angles des bords (0 = devant, + = gauche), fonctions de z."""
    g = np.random.default_rng(seed).uniform(0, TAU, 4)
    w, u = np.linspace(0, 1, n)[:, None], np.linspace(0, 1, m)[None]
    Z = zh + (zb - zh) * w
    a, b = np.vectorize(tr)(Z), np.vectorize(tl)(Z) - TAU
    TH = a + (b - a) * u
    Zc = np.maximum(Z, taille - 6)
    G = enroule(v, D, (0, ax, 70), (0, ax, 170), TH, (Zc - 70) / 100, off, 34, 1.6)
    C = np.stack([0 * TH, 0 * TH + ax, 0 * TH], 2)
    R = np.linalg.norm((G - C)[..., :2], axis=2)
    R = np.where(Z < taille, flou(R, 3.0, 1), R)
    k = np.clip((taille - Z) / (taille - zb), 0, 1)
    dos = .5 - .5 * np.cos(TH)
    q = pli(TH * plis + g[0] + .8 * np.sin(TH * 2 + g[1]) + 1.3 * k * np.sin(TH * 3 + g[2]))
    R = R + (evase[0] + (evase[1] - evase[0]) * dos) * k ** 1.12 + q * amp * (k ** .75 + .10 * sstep(taille + 26, taille, Z))
    H_ = (ourlet(u) if ourlet else 0) * k ** 2
    G = np.stack([np.sin(TH) * R, ax - np.cos(TH) * R, np.broadcast_to(Z + H_, TH.shape)], 2)
    o = coque(G, mat, trim, (0, ax, (zh + zb) / 2), ep, bord, .24, .16, 0, nu, nv, False, cotes, True, doublure=doublure, angle=30)
    return etiquette(o, lambda P: (np.where(P[:, 2] > taille - 2, H.ID["auto"], H.ID["skirt"]), wave * np.clip((taille - P[:, 2]) / (taille - zb), 0, 1) ** 1.4)), G


def fourrure(P, dehors, L, rangs_=6, par=26, w=2.2, c=(.17, .125, .10), bout=(.52, .42, .31), seed=1, t="chest", base=4.2, a0=1.75, a1=-.75, gonfle=1.0):
    """Fourrure en touffes couchees : un boudin sombre couvert de rangs qui se recouvrent comme des tuiles, du bas vers le haut.
    dehors(p) = cote ou le poil tombe. Les pointes claires se detachent sur les racines sombres du rang du dessous."""
    g = np.random.default_rng(seed)
    S = spline(np.asarray(P, float), 60)
    c, bout = np.asarray(c, float), np.asarray(bout, float)
    B0 = np.interp(np.linspace(0, 1, 60), [0, .12, .88, 1], [.55, 1, 1, .55]) * base
    q = tube(S[::3], B0[::3] * .98, 9, M["crin"])
    set_col(q, "peint", np.tile((*c * .40, 0), (len(q.data.vertices), 1)).astype(np.float32))
    out = [net(q, 30)]
    T = unit(np.gradient(S, axis=0))
    for r in range(rangs_):
        f_ = r / max(1, rangs_ - 1)
        a = a1 + (a0 - a1) * f_                                              # rang du bas d'abord
        for i in range(par):
            f = np.clip((i + .5 * (r % 2) + g.uniform(-.30, .30)) / par, 0, 1)
            k = int(f * 59)
            p, d = S[k], unit(dehors(S[k]) * (1, 1, .0))
            d = unit(d - T[k] * (d @ T[k]))
            h_ = np.cross(T[k], d)
            h_ = h_ if h_[2] > 0 else -h_
            b = B0[k]
            l = (L(f) if callable(L) else L) * g.uniform(.80, 1.20) * (1.15 - .25 * f_)
            al = a + g.uniform(-.12, .12)
            e = d * math.cos(al) + h_ * math.sin(al)
            tg = d * math.sin(al) - h_ * math.cos(al)                          # le poil suit le boudin vers le bas
            X, s = [], T[k] * g.uniform(-.40, .40)
            for u, hh in ((-.10, .05), (.25, .60), (.62, .95), (1.0, 1.05)):
                bb = al - u * l / b * .62
                ee = d * math.cos(bb) + h_ * math.sin(bb)
                X.append(p + ee * (b + hh * gonfle * 1.5) + tg * u * l * .38 + s * l * u ** 1.5)
            cc = c * g.uniform(.75, 1.25)
            out.append(meche4(X, w * g.uniform(.80, 1.25), cc, cc + (bout - cc) * g.uniform(.55, 1.0), 6, (.75, 1.05, .92, .55, .02), dehors=e, ep=.36, vrille=g.uniform(-.5, .5)))
    return [tag(x, t) for x in out]


def eclats(contour, n, mat, ep=2.0, jeu=.45, seed=1, ecarte=None, biseau=1.3):
    """Lame brisee : le contour (y, z) est casse en n morceaux a bords francs, chacun biseaute. ecarte(c) -> decalage (x, y, z)."""
    g = np.random.default_rng(seed)
    C = np.asarray(contour, float)
    lo, hi = C.min(0), C.max(0)

    def coupe(P, a, d):
        """Garde le cote (p - a).d < 0."""
        Q = []
        for i in range(len(P)):
            p, q = P[i], P[(i + 1) % len(P)]
            x, y = (p - a) @ d, (q - a) @ d
            if x <= 0:
                Q.append(p)
            if x * y < 0:
                Q.append(p + (q - p) * (x / (x - y)))
        return np.array(Q)
    k = np.arange(n)
    S = np.stack([(lo[0] + hi[0]) / 2 + np.where(k % 2, 1, -1) * (hi[0] - lo[0]) * g.uniform(.10, .30, n), lo[1] + (hi[1] - lo[1]) * (k + .5 + g.uniform(-.2, .2, n)) / n], 1)
    out = []
    for i in range(n):
        P = C.copy()
        for q in range(n):
            if q != i and len(P) > 2:
                d = S[q] - S[i]
                l = np.linalg.norm(d)
                d = d / l
                P = coupe(P, (S[i] + S[q]) / 2 - d * jeu, d)
        if len(P) < 3:
            continue
        c = P.mean(0)
        r = np.linalg.norm(P - c, axis=1, keepdims=True)
        I = c + (P - c) * np.maximum(.25, 1 - biseau / np.maximum(r, .1))
        m = len(P)
        dx = np.asarray(ecarte(c) if ecarte else (0, 0, 0), float)
        e = ep * float(np.clip(r.min() / 2.5, .5, 1))
        V = [(0, *p) for p in P] + [(e, *p) for p in I] + [(-e, *p) for p in I]
        F = [(a, (a + 1) % m, m + (a + 1) % m, m + a) for a in range(m)] + [((a + 1) % m, a, 2 * m + a, 2 * m + (a + 1) % m) for a in range(m)] + [tuple(range(m, 2 * m)), tuple(range(2 * m, 3 * m))[::-1]]
        o = mesh("eclat", np.array(V) + dx, F, M[mat])
        bpy_normales(o)
        out.append(net(o, 12))
    return out


def rivets(P, N, r=.45, mat="dgold"):
    return [net(H.blob(tuple(np.asarray(p) + unit(n) * r * .2), (r, r, r), mat, sub=2), 25) for p, n in zip(P, N)]


def blason(res=1024):
    """Hautegarde : un pont a trois arches devant un demi-soleil, fendu d'un coup d'epee."""
    y, x = np.meshgrid((np.arange(res) + .5) / res * 2 - 1, (np.arange(res) + .5) / res * 2 - 1, indexing="ij")
    aa = 3.0 / res
    pl = lambda d: np.clip(.5 - d / aa, 0, 1)
    r, a = np.hypot(x, y + .10), np.arctan2(y + .10, x)
    A = pl(np.maximum(np.maximum(r - .40, .30 - r), -y - .08))
    A = np.maximum(A, pl(np.maximum(r - .22, -y - .08)))
    for i in range(9):
        b = PI * (i + .5) / 9
        u, w = x * np.cos(b) + (y + .10) * np.sin(b), -x * np.sin(b) + (y + .10) * np.cos(b)
        L = .92 if i % 2 == 0 else .72
        A = np.maximum(A, pl(np.maximum(np.abs(w) - .050 * np.clip((L - u) / (L - .46), 0, 1), np.maximum(.46 - u, u - L))))
    A = np.maximum(A, pl(np.maximum(np.abs(y + .20) - .065, np.abs(x) - .92)))
    pil = np.full_like(x, 9.0)
    for cx in (-.60, 0, .60):
        pil = np.minimum(pil, np.hypot((x - cx) / 1.0, np.minimum(y + .62, 0) * 0 + np.maximum(y + .62, 0)) - .235)
    A = np.maximum(A, pl(np.maximum(np.maximum(y + .30, -.92 - y), np.maximum(np.abs(x) - .92, -pil + .03))) * (y > -.92))
    f = x * .92 + y * .39 - .10 + .05 * np.sign(np.sin(y * 16)) * np.abs(np.sin(y * 16)) ** .5
    A = A * np.clip((np.abs(f) - .035) / aa + .5, 0, 1)
    img = bpy.data.images.new("blason", res, res, alpha=False, float_buffer=True)
    img.colorspace_settings.name = "Non-Color"
    img.pixels.foreach_set(np.repeat(np.clip(A, 0, 1)[..., None], 4, 2).astype(np.float32).ravel())
    img.update()
    return img


# ------------------------------------------------------------------ 0 : Kaldor, capitaine de Hautegarde
def gantelet():
    """Main d'acier geante, doigts articules a demi replies. Repere de la main, cote gauche."""
    L = []
    k = 1.38
    q = lambda *p: A3(*p) * k
    L.append(tailler(poutre([q(8.4, 3.0, 0), q(4.0, 3.2, 0), q(-.6, 3.6, .1)], [4.6, 5.6, 5.3], [2.9, 3.2, 2.4], "acier", (0, 1, 0), 3.4, 14, 7, 20), 3.2, .7))
    L.append(poutre([q(7.4, 5.0, 0), q(3.4, 5.8, 0), q(-.4, 5.3, 0)], [3.6, 4.6, 4.2], [.9, 1.3, .6], "petrole", (0, 1, 0), 4, 12, 6, 20))
    L.append(poutre([q(7.0, 5.7, 0), q(3.4, 6.7, 0), q(.4, 6.1, 0)], [.9, 1.1, .7], [.8, 1.1, .5], "dgold", (0, 1, 0), 4, 8, 6, 20))
    for i, (z, g) in enumerate(((3.45, 1.0), (1.05, 1.08), (-1.45, 1.02), (-3.85, .88))):
        N = [q(-.4, 4.0, z), q((-5.2) * g, 4.6 - i * .3, z * 1.10), q((-8.8 + i * .3) * g, 1.6 - i * .4, z * 1.13), q((-9.4 + i * .8) * g, -2.6 - i * .2, z * 1.10)]
        for a, b, w0, w1 in zip(N, N[1:], (1.72, 1.55, 1.36), (1.60, 1.40, .40)):
            d = unit(b - a)
            h = unit(A3(-.2, 1, 0) - d * d[1])
            L.append(poutre([a + d * .5, a * .45 + b * .55, b - d * .15], [w0 * g, w0 * g * 1.02, w1 * g], [w0 * g, w0 * g * .98, w1 * g], "acier", tuple(h), 3.6, 10, 4, 20))
            L.append(poutre([a + d * 1.0 + h * w0 * .8, a * .4 + b * .6 + h * w0 * .95], [w0 * .72 * g, w0 * .5 * g], [.75, .5], "petrole" if a is N[0] else "dgold", tuple(h), 4, 8, 3, 20))
        for p, w in zip(N[:3], (1.95, 1.62, 1.42)):
            L.append(net(H.blob(tuple(p), (w * g, w * g, w * g * .92), "sombre", sub=2), 25))
    T = [q(6.6, 1.8, 3.6), q(3.6, -1.6, 6.2), q(-.4, -3.6, 7.4), q(-4.2, -4.2, 7.2)]
    for a, b, w0, w1 in zip(T, T[1:], (2.0, 1.75, 1.45), (1.8, 1.5, .45)):
        d = unit(b - a)
        h = unit(A3(0, -.3, 1) - d * (d @ A3(0, -.3, 1)))
        L.append(poutre([a + d * .4, a * .45 + b * .55, b], [w0, w0, w1], [w0, w0, w1], "acier", tuple(h), 3.6, 10, 4, 20))
        L.append(net(H.blob(tuple(a), (w0 * 1.08,) * 3, "sombre", sub=2), 25))
    for o in L:
        P = getV(o)
        P = P - q(9, 3, 0) + A3(9, 3, 0)                                        # le poignet reste en place
        setV(o, P * -1)
        o.data.flip_normals()
        to_hand(o, 1)
    return L


def champion0():
    reset()
    rig("Manny")
    mats3(petrole=((.018, .082, .105), dict(laque=1)), manteau=((.020, .098, .120), dict(soie=1)), rouille=((.290, .060, .016), dict(soie=1)), brun=((.075, .050, .042), dict(soie=1)), cuirb=((.150, .070, .034), dict(rough=.5, edge=1.7, scale=.07, ao=6, bump=.1, cavity=.9)),
          bande=((.420, .340, .250), dict(soie=1)), lame=((.095, .112, .158), dict(rough=.26, metal=1.0, edge=2.2, scale=.04, ao=5, bump=.05, cavity=.85)), ember=((1.0, .25, .025), dict(glow=1)), chemise=((.480, .430, .360), dict(soie=1)))
    mk("acier", (.072, .084, .118), .30, .95, lo=.45, hi=2.1, edge=2.2, scale=.04, ao=5, bump=.05, cavity=.9, genre=None)
    mk("dgold", (.300, .150, .045), .36, 1.0, lo=.40, hi=1.9, edge=1.8, cool=.15, ao=5, scale=.05, bump=.05, cavity=.9, genre=None)
    AT.MOTIFS["hautegarde"] = blason()
    brode("manteau", "feuilles", 7.5, (.62, .36, .12), (2.6, 11.0), .0, .85, 3.0)
    brode("petrole", "asanoha", 5.0, (.05, .20, .24), None, .2, .55)
    brode("rouille", "asanoha", 6.5, (.62, .22, .06), None, .0, .45)
    M["acier"].diffuse_color, M["dgold"].diffuse_color = (.30, .33, .40, 1), (.42, .25, .09, 1)
    M["crin"].diffuse_color = (.10, .08, .07, 1)
    bd.PLANS.clear()
    bd.PLANS.update(manteau=8.0, rouille=5.5, brun=6.5, acier=5.0, petrole=5.0, chemise=4.0, cuirb=4.5, bande=3.0)
    teint = (.565, .345, .235)
    gris, noir = A3(.36, .33, .33), A3(.050, .034, .030)
    o = []
    k = Chair(o, "homme", {"chest": 1.10, "clav": 1.10, "neck": 1.12})
    v, T = tete4(k, teint, dict(menton=(0, -.5, -.3), menton2=(.25, -.3, -.3), angle=(.35, 0, -.35), arcade=(0, -.25, -.12), racine=(0, -.15, 0), nez=(0, -.30, -.10), base_nez=(0, -.15, 0), pommette=(.2, -.1, 0)), 14000,
                 iris=(.28, .17, .07), iris_g=(1.0, .30, .03), brillant=1, sourcil=noir * .7, poil=noir, barbe=.95, fronce=.42, levres=(.33, .15, .12), epais=1.05,
                 marques=[([(4.35, 5.4), (3.9, 3.4), (3.72, 1.5)], [.03, .20, .10], (.72, .36, .27), .95, False), ([(3.65, -1.1), (3.9, -2.8), (4.7, -4.6)], [.10, .19, .02], (.72, .36, .27), .95, False),
                          ([(4.25, 5.0), (3.86, 3.4), (3.72, 1.7)], [.01, .06, .02], (1.0, .36, .06), 1, False, .85), ([(3.70, -1.3), (3.95, -2.7), (4.45, -4.0)], [.02, .06, .01], (1.0, .36, .06), 1, False, .85)])
    # Cheveux rejetes en arriere, deux meches qui tombent, tempes grises
    T.append(tag(tailler(crane_cheveux(v, noir * 1.2, 7.4, 2.4, -7.6, .7, 0, 4.5, gonfle=.6), 2.6, .8), "head"))
    cap = v.nu - 1.0
    r = np.random.default_rng(8)
    for rg, (a, l0, l1, w_, nb) in enumerate((((-.98, .62), -.2, 1.3, 2.5, 7), ((-.70, .95), .6, 2.6, 2.9, 6), ((-.15, 1.2), 1.0, 3.6, 3.0, 5))):
        for i in range(nb):
            x = (-.82 + 1.64 * i / (nb - 1)) * (1 - .12 * rg) + r.uniform(-.05, .05)
            y0, z0 = a[0] + .42 * x * x, a[1] - .30 * abs(x) ** 1.5
            D_ = [(x, y0, z0), (x * 1.02, y0 + .5, z0 + .30 - .25 * abs(x)), (x * .95, y0 + 1.15, z0 - .10 - .25 * abs(x)), (x * .8, y0 + 1.75, z0 - .85)]
            c = gris if abs(x) > .62 and rg == 0 else noir * r.uniform(.8, 2.0)
            T.append(tag(meche4(sur_crane(v, cap, D_, l0, l1 * r.uniform(.8, 1.3), n=7), w_ * r.uniform(.7, 1.3), c, gris * .8 if r.random() < .3 else noir * 2.6, 9, (.35, 1, 1.05, .75, .03), ep=.42, vrille=r.uniform(-.5, .5)), "head"))
    for s in (1, -1):
        for i in range(5):                                                     # cotes et nuque
            z = .34 - i * .20
            T.append(tag(meche4(sur_crane(v, cap, [(s * .95, -.42 + i * .30, z + .10), (s * .98, .15 + i * .24, z - .05), (s * .80, .75 + i * .12, z - .35), (s * .5, 1.0, z - .75)], -.1, 1.6), 1.7, gris * r.uniform(.6, 1) if i < 2 else noir * r.uniform(.9, 1.7), noir * 2.4, 8, (.4, 1, .95, .7, .03)), "head"))
    for s, dx, l, w_ in ((1, 1.6, 8.5, 1.05), (1, 3.0, 5.6, .75), (-1, 2.2, 6.4, .85)):
        T.append(tag(meche4([E0 + (s * 1.4, -7.0, 8.0), E0 + (s * (dx + 1.4), -9.6, 7.8), E0 + (s * (dx + 3.0), -9.3, 4.2), E0 + (s * (dx + 3.4), -7.9, 8.0 - l * 1.25)], w_, noir * 1.6, gris * .8, 9, (.5, 1, .8, .5, .03)), "head"))
    log("tete")

    tv, D = k.vt, k.T
    # Chemise, echarpe rouille
    o.append(tag(k.peau(TRONC, lambda p: (p[:, 2] < 148.5) & (p[:, 2] > 96) & (np.abs(p[:, 0]) < 14) & (p[:, 1] < 4), "chemise", nom="chemise"), "auto"))
    setV(o[-1], getV(o[-1]) + getN(o[-1]) * .55)
    apply_mod(o[-1], "DECIMATE", ratio=.25)
    for i, (z, rx, e, tl) in enumerate(((151.0, 10.0, 2.9, 1.6), (154.6, 8.9, 2.5, -1.2))):
        a = np.linspace(0, TAU, 40, endpoint=False)[None]
        c = np.linspace(0, TAU, 11)[:, None]
        f_ = 1 + .16 * pli(a * 5 + c * 1.0 + i) + .10 * np.sin(a * 3 + i)
        X = np.stack([np.sin(a) * (rx + np.cos(c) * e * f_), .6 - np.cos(a) * (rx * 1.02 + np.cos(c) * e * f_) - 1.6 * np.cos(a) * (i == 0), z + tl * np.cos(a) + np.sin(c) * e * 1.05 * f_ - 1.5 * (np.cos(a) > 0) * np.cos(a)], 2)
        o.append(tag(coque(X[::-1], "rouille", None, (0, .6, z), .3, .3, .1, .1, 0, 40, 10, True, (0, 0, 0, 0)), "neck"))
    f = lambda u, w: (-3.2 - 1.5 * w + (u * 2 - 1) * (2.6 + 1.6 * w), -13.0 - 4.6 * np.sin(w * 2.4) + .9 * pli(u * 9 + 2 * w), 151 - 21 * w - 4 * (1 - u) * w)
    o.append(pan(f, "rouille", None, 16, 12, .5, .6, (0, 20, 140), "chest", .0, (0, 0, 0, 0), None, None, 12, 16))
    # Cuirasse d'acier et d'email petrole, arete au milieu ; soleil de Hautegarde raye d'un coup d'epee
    n, m = 14, 40
    w, u = np.linspace(0, 1, n)[:, None], np.linspace(-1, 1, m)[None]
    zt = 143.5 - 2.0 * np.exp(-(u / .22) ** 2) - 5 * np.abs(u) ** 3
    zb = 120.5 - 4.5 * np.exp(-(u / .30) ** 2) + 2.5 * np.abs(u)
    Z = zt + (zb - zt) * w
    G = enroule(tv, D, (0, -1, 70), (0, -1, 170), u * 1.75, (Z - 70) / 100, 1.0, 34, 2.0)
    G[..., 1] -= 2.4 * np.exp(-(u / .20) ** 2) * np.sin(w * PI * .9 + .2) + .8 * np.exp(-((np.abs(u) - .42) / .22) ** 2) * np.sin(w * PI)
    o.append(tag(coque(G, "acier", "dgold", (0, -1, 132), .9, 1.1, .42, .22, -.6, 40, 14, False, (1, 1, 0, 0), fil=(.7, .4), angle=20), "chest"))
    for i in range(3):
        z1 = 119.0 - 5.6 * i
        Z = z1 - 1.2 * np.exp(-(u / .3) ** 2) + (-7.0 - 1.6 * np.exp(-(u / .25) ** 2)) * w
        G = enroule(tv, D, (0, -1, 70), (0, -1, 170), u * 1.6, (Z - 70) / 100, .7 + 1.0 * w - .1 * i, 34, 1.6)
        G[..., 1] -= 1.1 * np.exp(-(u / .16) ** 2)
        o.append(tag(coque(G, "petrole" if i % 2 == 0 else "acier", "dgold", (0, -1, 112), .7, .6, .3, .16, -.5, 34, 5, False, (0, 1, 0, 0), angle=20), "belly"))
    c0 = tv.onto(D, [(5.6, 0, 134.6)], (0, -1, 0), 2.6)[0]                      # demi-soleil sur le coeur
    e1, e2, nn = unit(A3(1, .32, 0)), A3(0, .05, 1), unit(A3(.32, -1, .05))
    o += [tag(x, "chest") for x in cabochon(c0, 2.5, 2.5, "ember", "dgold", tuple(nn), .9, 10, .7)]
    for i in range(9):
        a = (-10 + i * 25) * PI / 180
        d = e1 * math.cos(a) + e2 * math.sin(a)
        l = 7.4 if i % 2 else 5.4
        o.append(tag(pointe([c0 + d * 3.1, c0 + d * (l * .72), c0 + d * l], .85, .03, "dgold", 5, 4, (tuple(nn), .55), [.9, .8, .03], 14), "chest"))
    # Bandouliere et fioles de braise
    o.append(bague(tv, D, 126.0, 1.9, 13.0, -.65, "cuirb", "dgold", 3.4, .6, t="chest", bord=.35))
    for u_ in (-.62, -.30, .02):
        th_ = u_ * 1.35
        p = enroule(tv, D, (0, -1.2, 70), (0, -1.2, 160), np.array([[th_]]), np.array([[(126.0 + 13.0 * math.sin(th_ - .65) - 70) / 90]]), 5.4, 30, 0)[0, 0]
        for x in (tube([p + (0, 0, -3.0), p + (0, 0, -2.4), p + (0, 0, 2.0), p + (0, 0, 2.6)], [.8, 1.35, 1.35, .8], 8, M["ember"]), tube([p + (0, 0, 2.2), p + (0, 0, 3.8)], [1.15, 1.05], 8, M["dgold"]), tube([p + (0, 0, -1.0), p + (0, 0, .4)], [1.6, 1.6], 8, M["cuir"])):
            o.append(tag(net(x, 25), "chest"))
    # Manteau long : ouvert devant, revers rouille, bas dechire
    ch = dechire(34, 7, (.4, 5), 4)
    tr, tl = lambda z: -np.interp(z, [26, 80, 100, 128, 150], [.55, .42, .62, .72, .55]), lambda z: np.interp(z, [26, 80, 100, 128, 150], [.75, .55, .72, 1.05, 1.0])
    q, G = manteau(D, tv, 150.5, 27, tr, tl, "manteau", "dgold", "rouille", 2.0, (10, 23), 8, 2.7, lambda u: ch(u) * .9, seed=4)
    o.append(q)
    at = np.empty(len(q.data.vertices) * 3, np.float32)
    q.data.attributes["uvm"].data.foreach_get("vector", at)
    at = at.reshape(-1, 3).max(0)
    embleme("manteau", "hautegarde", (at[0] * .5, at[1] * .80), 34, (.66, .38, .13))
    for bord_, s, larg in ((0, -1, 7), (-1, 1, 5)):                             # revers rabattus
        Q = G[:20, :larg + 1] if bord_ == 0 else G[:20, -larg - 1:][:, ::-1]
        Q = Q[:, ::-1]
        d = unit((Q - (0, -1, 0)) * (1, 1, 0))
        t_ = np.linspace(0, 1, larg + 1)[None, :, None]
        w_ = np.linspace(0, 1, 20)[:, None, None]
        Q = Q + d * (.9 + 1.6 * np.sin(t_ * PI * .6)) + A3(0, 0, -1.0) * t_ * 0
        o.append(tag(coque(Q * 1.0, "rouille", "dgold", (0, -1, 130), .6, .7, .24, .16, -.4, 8, 18, False, (0, 1, 1, 1), True, angle=26), "chest"))
        for i in (3, 7, 11, 15):                                               # boutons
            p = G[i, 9] if bord_ == 0 else G[i, -8]
            o.append(tag(net(H.blob(tuple(p + unit((p - (0, -1, p[2])) * (1, 1, 0)) * 1.1), (1.0, 1.0, 1.0), "dgold", sub=2), 25), "chest"))
    # Fourrure : autour de la nuque et sur l'epaule droite
    haut = lambda p: A3(p[0], p[1] - .5, 0) * (1, 1, 1) + A3(0, 0, 3.0)
    o += fourrure([(-12.5, -12.0, 137), (-15.5, -9.5, 143.5), (-15.5, -3.5, 148.5), (-13.5, 5.0, 151.0), (-7.5, 11.0, 152.0), (0, 12.5, 151.6), (7.5, 10.8, 151.0), (12.0, 6.0, 151.0)], haut, 9.0, 6, 34, 1.55, seed=3, base=3.5)
    o += fourrure([(-17.0, -9.5, 143.0), (-22.0, -5.5, 145.0), (-24.2, 1.0, 145.6), (-22.0, 7.5, 145.0), (-16.0, 11.5, 144.0)], lambda p: A3(p[0] * 1.2 + 12, p[1], 0), 11.5, 6, 22, 1.75, seed=5, t="pad_r", base=4.6)
    # Bras droit : manche du manteau, grand parement, gant
    k.membre(fourreau(k.c + (k.b - k.c) * .22, k.a, (0, .97), ([0, .10, .34, .50, .70, 1], [6.4, 7.0, 7.4, 8.2, 8.2, 8.8]), "manteau", None, 5, .7, 30, 44, fronce=((.36, .12, 30, .8), (.60, .10, 34, .6)), seed=5, nv=26), "auto", "r")
    a_, b_ = k.c + (k.b - k.c) * .10, k.c + (k.b - k.c) * .56
    k.membre(fourreau(b_, a_, (0, 1), ([0, .12, 1], [8.0, 8.7, 10.4]), "rouille", "dgold", 0, 0, 12, 36, .6, 1.0, (0, 1), dos=True, nv=10), "lowerarm_l", "r")
    k.membre(fourreau(k.c, b_, (-.06, .5), ([-.06, .5], [4.6, 5.6]), "cuir", None, 3, .3, 8, 24, nv=6), "lowerarm_l", "r")
    main = k.peau(MAIN, lambda p: p[:, 0] < 0, "cuir", nom="gant")
    setV(main, getV(main) + getN(main) * .28)
    apply_mod(main, "DECIMATE", ratio=.28)
    net(main, 26)
    o.append(tag(main, "hand_r"))
    o.append(tag(tailler(poutre([prise((5.6, 5.0, -.2))[0], prise((2.8, 5.6, -.2))[0], prise((.2, 5.0, -.2))[0]], [2.6, 3.4, 3.4], [.5, .8, .5], "acier", tuple(prise((0, 1, 0))[0] - prise((0, 0, 0))[0]), 4, 12, 5, 20), 2, .5), "hand_r"))
    # Bras gauche : grande prothese d'acier
    a, b, c = k.a, k.b, k.c
    d1, d2 = unit(b - a), unit(c - b)
    k.membre(tube([a + d1 * 1, a * .5 + b * .5, b], [7.0, 6.2, 5.6], 10, M["sombre"]), "upperarm_l", "l")
    for t_, r_ in ((.30, 8.4), (.48, 8.2), (.66, 7.9), (.82, 7.6)):
        p = a + (b - a) * t_
        k.membre(net(tube([p - d1 * 1.6, p - d1 * .9, p + d1 * .9, p + d1 * 1.6], [r_ - 1.2, r_, r_ + .2, r_ - .8], 12, M["acier"]), 20), "upperarm_l", "l")
    for s in (1, -1):                                                          # verins
        f_ = unit(np.cross(d1, (0, 0, 1))) * s
        k.membre(net(tube([a + d1 * 6 + f_ * 6.4 + (2, 0, 2), b - d1 * 1 + f_ * 6.6 + (2, 0, 2)], [1.3, 1.3], 8, M["dgold"]), 25), "upperarm_l", "l")
    k.membre(tailler(H.blob(tuple(b + (.8, 1.0, 0)), (8.2, 8.2, 8.2), "acier", sub=3), 5.5, 1.0), "lowerarm_l", "l")
    k.membre(net(tube([b + (3, 6.0, -2), b + (5.5, 12, -1), b + (6.0, 18, 3.0)], [4.0, 2.6, .1], 6, M["dgold"]), 20), "lowerarm_l", "l")
    d_, f_, l_ = repere(b, c)
    L_ = np.linalg.norm(c - b)

    def avant(u, w, e=0.0, t0=-.02, t1=.96, rr=(8.2, 10.6, 10.0, 8.6, 8.4)):
        th = TAU * u
        t_ = t0 + (t1 - t0) * w
        q_ = np.interp(t_, np.linspace(0, 1, len(rr)), rr) + e
        q_ = q_ / np.maximum(np.maximum(np.abs(np.cos(th)), np.abs(np.sin(th))), (np.abs(np.cos(th)) + np.abs(np.sin(th))) * .72) * .96
        P = b + d_ * (t_ * L_)[..., None] + (f_ * np.cos(th)[..., None] + l_ * np.sin(th)[..., None]) * q_[..., None]
        return P[..., 0], P[..., 1], P[..., 2]
    G = grille(avant, 14, 41)[:, :-1]
    k.membre(_coque(G, "acier", "dgold", tuple((b + c) / 2), .8, 1.3, .5, .25, -.4, 40, 10, True, (1, 1, 0, 0), angle=18), "lowerarm_l", "l")
    ext = math.atan2(unit(A3(.7, .5, .5)) @ l_, unit(A3(.7, .5, .5)) @ f_)
    for i, (t0, t1, la) in enumerate(((.02, .52, .20), (.36, .92, .17))):      # ecailles de bouclier sur le dessus
        def pl(u, w, t0=t0, t1=t1, la=la):
            x = u * 2 - 1
            return avant((ext / TAU + x * la) % 1.0, w, 2.0 + 1.6 * (1 - w) - .8 * x * x, t0 + .10 * np.abs(x), t1 - .12 * np.abs(x) ** 1.3)
        k.membre(coque(grille(pl, 12, 17), "petrole", "dgold", tuple((b + c) / 2), 1.0, .95, .42, .22, -1.4, 14, 10, False, (1, 1, 1, 1), fil=(.6, .4), angle=20), "lowerarm_l", "l")
    for s in (.5, .27, .73):                                                   # rainures incandescentes
        e_ = np.linspace(.12, .86, 7)
        P = np.array([np.array(avant(np.array((ext / TAU + s) % 1), np.array(x), .75, 0, 1)) for x in e_])
        k.membre(net(tube(P, [.05, .75, .8, .8, .8, .75, .05], 5, M["ember"]), 0), "lowerarm_l", "l")
    o += gantelet()
    # Epauliere : dome, trois lames, haute garde devant le cou
    S = a + A3(3.4, 0, 2.6)
    dd, nn_ = unit(A3(.66, 0, -.76)), unit(A3(.76, 0, .66))

    def ep_(u, s, e, sc=1.55):
        a__ = (u * 2 - 1) * 1.18
        R = 11.8 * sc
        x = s * sc
        so = 1.0 + e + .0075 * np.maximum(x, 0) ** 2 - .060 * np.clip(5 - x, 0, 20) ** 1.7
        P = S + dd * x[..., None] * np.ones(3) + nn_ * (R * np.cos(a__) - R + 9.0 + so)[..., None]
        return P[..., 0], P[..., 1] + np.sin(a__) * R, P[..., 2]
    for q in rangs(ep_, 4, 6.4, "acier", "dgold", tuple(S - nn_ * 12 + dd * 8), 2.4, 1.6, 1.6, -9.0, 1.0, 1.15, prem="petrole", fil=(.75, .42)):
        k.membre(q, "pad_l", "l")

    def garde(u, w):
        x = u * 2 - 1
        h_ = 23.0 * (1 - .62 * np.abs(x) ** 1.8)
        return 14.5 - 4.5 * x * x + w * 4.0 + 5.0 * w * w, .5 + x * (13.5 + 3.0 * w) - 2.0 * w, 147.5 - 4.5 * x * x + w * h_
    k.membre(coque(grille(garde, 9, 23)[::-1], "petrole", "dgold", (0, 0, 150), 1.1, 1.2, .5, .24, -.9, 18, 8, False, (1, 0, 1, 1), True, fil=(.7, .42), angle=20), "pad_l", "l")
    for i in range(4):
        for u_ in (.10, .90):
            p = np.array(ep_(np.array(u_), np.array(-9.0 + i * 6.4 + 3.4), 2.4))
            k.membre(rivets([p], [p - (S - nn_ * 6)], .95)[0], "pad_l", "l")
    p = S + nn_ * 11.6 + dd * -2.0                                              # soleil sur l'epaule
    for x in cabochon(tuple(p), 3.0, 3.0, "ember", "dgold", tuple(nn_), 1.1, 10, .85):
        k.membre(net(x, 22), "pad_l", "l")
    # Ceintures, boucle, fiole, sacoches, pan de tissu
    o.append(bague(tv, D, 101.5, 3.0, .4, .8, "cuirb", "dgold", 2.0, .8, t="pelvis", bord=.45))
    o.append(bague(tv, D, 96.0, 2.0, 3.6, 1.2, "cuir", "dgold", 3.2, .7, t="pelvis", bord=.35))
    p = tv.onto(D, [(1.0, 0, 101.5)], (0, -1, 0), 3.2)[0]
    o += [tag(x, "pelvis") for x in boucle4(p, (0, -1, 0), (1, 0, 0), 3.6, 3.4, "dgold", .55)] + [tag(net(x, 22), "pelvis") for x in cabochon(tuple(p), 1.8, 1.8, "ember", None, (0, -1, 0), .8, 8)]
    bord_ = dechire(9, 8, (.5, 4), 1)
    f = lambda u, w: ((u * 2 - 1) * (6.4 + 3.2 * w) + 7.5 + 3.0 * w, -15.6 - 8.0 * w ** 1.1 + 1.5 * pli(u * 11 + w * 3) * (.3 + w), 98 + (45 - 98 + bord_(u)) * w)
    o.append(pan(f, "rouille", "dgold", 24, 22, .5, .9, (0, 30, 70), "skirt", .35, (0, 0, 1, 1), "brun", (.6, .36), 18, 20))
    for x, y, z, sx, sz in ((-13.5, -10.5, 93.5, 3.6, 4.4), (-17.6, -3.0, 95.0, 3.0, 3.8)):
        rz = math.degrees(math.atan2(-x, -y))
        for q in (poutre([(0, 0, -sz), (0, 0, sz)], [sx], [2.3], "cuirb", (0, 1, 0), 3.4, 12, 4, 20), poutre([(0, -.3, sz * .1), (0, -.3, sz * 1.05)], [sx * 1.08], [2.7], "cuir", (0, 1, 0), 3.4, 12, 3, 20), net(H.blob((0, -3.0, sz * .15), (.9, .6, .9), "dgold", sub=2), 25)):
            o.append(tag(place(tailler(q, 2.6, .5), (x, y, z), (0, 0, -rz)), "pelvis"))
    q = lathe([(0, -5.0), (2.6, -4.8), (3.0, -3.0), (3.0, 1.0), (1.4, 3.0), (1.1, 4.6), (1.5, 4.7), (1.5, 6.0), (0, 6.1)], 10, M["acier"], "fiole")
    o.append(tag(place(net(q, 25), (15.6, -11.0, 91.0), (12, 8, 0)), "pelvis"))
    o.append(tag(place(net(tube([(0, 0, -1.8), (0, 0, .2)], [3.25, 3.25], 10, M["cuirb"]), 25), (15.6, -11.0, 91.0), (12, 8, 0)), "pelvis"))
    # Pantalon, bottes, greves ; genouillere forte a gauche
    a, b, c = k.h, k.g, k.p
    k.membre(fourreau(b + (0, 0, -6), a + (.4, 0, 0), (0, 1), ([0, .10, .30, .62, 1], [7.4, 8.8, 10.2, 11.0, 10.6]), "brun", None, 4, .8, 28, 52, fronce=((.10, .10, 40, 1.0), (.80, .12, 34, .8)), seed=3, nv=24))
    F = chausse(k, "cuir", "sombre", 43)
    vj = k.vj
    k.membre(tailler(plaque(vj, F, .1, .9, np.maximum(vj.Y + 13.5 + .30 * vj.Z, 1.2 - vj.Z), "acier", 1500, .3), 3.0, .8), "foot_l")
    k.membre(tailler(plaque(vj, F, .1, .9, np.maximum(np.maximum(2.2 - vj.Y, vj.Z - 9.5 - .3 * vj.Y), 1.0 - vj.Z), "acier", 900, .3), 3.0, .8), "foot_l")
    k.membre(tailler(plaque(vj, F, .1, 1.3, np.maximum(vj.Z - 2.3, .02 - vj.Z), "sombre", 1500, .3), 3.0, .6), "foot_l")
    jambiere(k, F, "acier", "dgold", 9, 45, 1.50, 1.8, 1.4, 6.5, .95, fil=(.6, .4))
    sangles_nettes(k, F, (14, 25, 35), "cuirb", "dgold", 1.1)
    k.membre(tailler(H.blob(tuple(b + (.4, -5.2, 1.5)), (6.4, 5.0, 7.4), "petrole", sub=3), 4.6, 1.0), "calf_l")
    k.membre(net(tube([b + (.4, -9.0, 3.0), b + (.5, -12.0, 4.6), b + (.6, -12.8, 8.0)], [2.4, 1.5, .1], 5, M["dgold"]), 18), "calf_l")
    for z in (76, 69):                                                         # sangles de cuisse et couteau
        TH = np.linspace(-PI, PI, 34, endpoint=False)[None]
        T_ = (z + 1.3 * np.linspace(1, -1, 4)[:, None] + .8 * np.sin(TH) - b[2]) / (a[2] - b[2])
        G = np.array([[b + (a - b) * t_ + (math.sin(h_) * 12.0, -math.cos(h_) * 12.0, 0) for t_, h_ in zip(rt, TH[0])] for rt in np.broadcast_to(T_, (4, 34))])
        k.membre(coque(G, "cuirb", "dgold", tuple((a + b) / 2), .6, .3, .16, .12, -.4, 34, 4, True, (1, 1, 0, 0)), "thigh_l", "r")
    o += [tag(x, "thigh_r") for x in (poutre([(-23.6, -4.0, 82), (-23.2, -5.0, 62)], [2.6, 1.6], [1.2, .9], "cuir", (1, 0, 0), 3, 10, 5, 22), poutre([(-23.7, -3.7, 84), (-23.8, -3.4, 93)], [1.3, 1.5], [1.2, 1.4], "bande", (1, 0, 0), 2.4, 8, 4, 22), poutre([(-23.6, -6.4, 83), (-23.7, -.8, 83.4)], [.9], [1.5], "dgold", (1, 0, 0), 4, 8, 3, 22))]
    import armes
    o += [to_hand(q, -1) for q in armes.soleil_couchant()]
    log("corps")
    return o, T


# ------------------------------------------------------------------ Lancement
def croquis(nom, vues=None):
    """Couleurs a plat et contours, sans peinture : pour juger la silhouette en quelques secondes."""
    from mathutils import Vector
    s = bpy.context.scene
    s.render.engine = "BLENDER_WORKBENCH"
    sh = s.display.shading
    sh.light, sh.color_type, sh.show_cavity, sh.cavity_type, sh.show_shadows, sh.shadow_intensity = "STUDIO", "VERTEX", True, "BOTH", True, .45
    for o in bpy.context.scene.objects:                                        # couleurs a plat : matiere, ou couleur peinte par sommet
        if o.type != "MESH":
            continue
        me = o.data
        vi = np.empty(len(me.loops), np.int32)
        me.loops.foreach_get("vertex_index", vi)
        mi = np.empty(len(me.polygons), np.int32)
        me.polygons.foreach_get("material_index", mi)
        n = np.empty(len(me.polygons), np.int32)
        me.polygons.foreach_get("loop_total", n)
        C = np.array([(*m.diffuse_color[:3], 1) for m in me.materials])[np.repeat(mi, n)]
        if "peint" in me.color_attributes:
            p = np.array([m.name.startswith(("crin", "chair", "peint")) for m in me.materials])[np.repeat(mi, n)]
            C[p] = get_col(o, "peint")[vi][p] * 1.25
            C[:, 3] = 1
        a = me.color_attributes.new("aplat", "FLOAT_COLOR", "CORNER")
        a.data.foreach_set("color", C.astype(np.float32).ravel())
        me.color_attributes.active_color = a
    sh.show_object_outline, sh.object_outline_color = True, (.02, .01, .03)
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
    bpy.context.collection.objects.link(cam)
    s.camera, cam.data.clip_end, cam.data.lens = cam, 5000, 92
    for n, az, el, d_, res, c in vues or VUES:
        a, e = math.radians(az), math.radians(el)
        d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
        cam.location, cam.rotation_euler = Vector(c) + d * d_, d.to_track_quat("Z", "Y").to_euler()
        s.render.resolution_x, s.render.resolution_y = res
        s.render.filepath = os.path.join(OUT, "preview", "K%s_%s.png" % (nom, n))
        bpy.ops.render.render(write_still=True)
    log("croquis", nom)


def lance(i, cuit, g=None):
    o, T = (g or globals())["champion%d" % i]()
    for q in o:                                                                # on garde les grands plans, on retire les faces inutiles
        nt = len(q.data.loops) - 2 * len(q.data.polygons)
        if nt > 700:
            apply_mod(q, "DECIMATE", ratio=max(.5, 700 / nt) if nt < 2500 else .55)
    n = {}
    for q in o + T:
        m = q.data.materials[0].name
        n[m] = n.get(m, 0) + len(q.data.loops) - 2 * len(q.data.polygons)
    log("lourd", sorted(((b, a) for a, b in n.items()), reverse=True)[:8])
    log("pieces", len(o) + len(T), "triangles", sum(n.values()))
    if cuit:
        habille(assemble4(o, i, RES, T))
        montre(i)
    else:
        croquis(str(i))


def principal(g=None):
    """Point d'entree commun a tous les fichiers de champions."""
    for what in sys.argv[sys.argv.index("--") + 1:]:
        lance(int("".join(c for c in what if c.isdigit())), what.startswith("champion"), g)
    log("FINI")


# ------------------------------------------------------------------ Betes
def pelage(o, f, lueur=0.0):
    """Couleur par sommet : f(P relatif aux yeux) -> (n, 3)."""
    C = np.clip(f(getV(o) - E0), 0, 1)
    set_col(o, "peint", np.concatenate([C, np.full((len(C), 1), lueur)], 1).astype(np.float32))
    return o


def melange(a, b, k):
    return np.asarray(a, float) + (np.asarray(b, float) - np.asarray(a, float)) * np.clip(k, 0, 1)[:, None]


def oeil_bete(c, n, r=1.9, iris="iris", ri=.72, pup=.30, fente=1.0, blanc="noir", paup=None):
    """Oeil d'animal : globe sombre, iris qui luit, pupille ronde ou fendue, deux eclats."""
    c, n = np.asarray(c, float), unit(n)
    s = unit(np.cross((0, 0, 1), n))
    L = [net(H.blob(tuple(c), (r, r, r), blanc, sub=3), 0)]
    L += cabochon(c + n * r * .78, r * ri, r * ri, iris, None, n, r * .34, 20)
    L += cabochon(c + n * r * 1.04, r * pup * fente, r * pup / max(fente, .3) ** .5 * 1.05, "noir", None, n, r * .12, 14)
    L += cabochon(c + n * r * 1.10 + (0, 0, r * .30) - s * r * .24, r * .15, r * .15, "eclat", None, n, r * .06, 8)
    if paup:                                                                   # paupieres : (bord haut, bord bas, pente vers le nez) en degres
        hi, lo, pente, col = paup
        h, k = np.cross(n, s), 1 if c[0] > 0 else -1
        for z0, z1, p in ((82, hi, -pente), (-82, lo, pente * .25)):
            az, w = np.meshgrid(np.radians(np.linspace(-96, 96, 17)), np.linspace(0, 1, 7))
            el = np.radians(z0 + (z1 + p * np.cos(az) * 0 - p * np.sin(az) * k * -1 - z0) * w)
            G = c + ((n * np.cos(az)[..., None] + s * np.sin(az)[..., None]) * np.cos(el)[..., None] + h * np.sin(el)[..., None]) * r * (1.07 + .10 * (w[..., None] > .9))
            q = coque(G, "crin", None, tuple(c), r * .10, r * .10, .05, .05, 0, 16, 6, False, (0, 0, 0, 0), True, angle=30)
            set_col(q, "peint", np.tile((*col, 0), (len(q.data.vertices), 1)).astype(np.float32))
            L.append(q)
    return L


if __name__ == "__main__":
    principal()
