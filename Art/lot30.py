"""Outils communs aux champions 30 a 34 (Tibalt, Morwenna, Kaoru, Thessaly, Balthazar). Ne contient aucun champion."""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import lot10
from lot10 import *
from h_marla import baudrier, gaine, tendre, tourne, colle_a
from h_odile import rides
from h_regnault import roue, tournage

brancher(sys.modules[__name__])
_coque = bd._coque
e0 = lambda x, y, z: E0 + A3(x, y, z)


# ------------------------------------------------------------------ Motifs
def toile_(res=512, n=1.0):
    y, x = np.meshgrid((np.arange(res) + .5) / res * n, (np.arange(res) + .5) / res * n, indexing="ij")
    return x, y, 2.0 * n / res


def rayures(nom, L=((.5, .12),), axe=0, res=256):
    """Fines raies : L = [(centre, demi-largeur)] ; axe 0 = raies verticales, 1 = horizontales."""
    x, y, aa = toile_(res)
    q = x if axe == 0 else y
    motif(nom, np.max([np.clip((w - np.abs(q - c)) / aa + .5, 0, 1) for c, w in L], 0))


# ------------------------------------------------------------------ Visages
def vieux(k=1.0, plus=None):
    """Rides d'Odile, dosees."""
    def f(Y):
        Z = Y + (rides(Y) - Y) * k
        return plus(Z) if plus else Z
    return f


def traits_age(teint, k=1.0, front=True):
    """Rides dessinees : sillons, pattes d'oie, poches, front."""
    ri = tuple(np.array(teint) * (.50, .35, .35))
    L = [([(1.70, -2.5), (2.65, -4.0), (3.35, -5.8), (3.62, -7.3)], [.03, .14, .12, .03], ri, .80 * k, True), ([(2.0, -1.10), (3.1, -1.62), (4.8, -1.05)], [.02, .08, .02], ri, .62 * k, True),
         ([(5.05, .28), (5.8, .85), (6.5, 1.15)], [.06, .05, .01], ri, .70 * k, True), ([(5.15, -.05), (6.0, .05), (6.8, -.05)], [.06, .05, .01], ri, .70 * k, True), ([(5.0, -.42), (5.8, -.85), (6.5, -1.35)], [.05, .05, .01], ri, .62 * k, True),
         ([(4.9, -3.4), (5.5, -4.8), (5.4, -6.4)], [.01, .08, .01], ri, .48 * k, True)]
    if front:
        L += [([(-4.3, 4.15), (-1.8, 4.55), (.4, 4.35), (2.6, 4.75), (4.5, 4.35)], [.01, .075, .07, .075, .01], ri, .60 * k, False), ([(-3.6, 5.40), (-1.2, 5.65), (1.2, 5.45), (3.8, 5.70)], [.01, .07, .07, .01], ri, .55 * k, False), ([(.55, 2.0), (.42, 3.3)], [.02, .09], ri, .60 * k, True)]
    return L


# ------------------------------------------------------------------ Etoffes
def dessus(G, i, j_, h=1.0, ax=-1.0):
    """Point pose sur une grille de manteau, et sa normale horizontale."""
    p = G[i, j_]
    n = unit((p - (0, ax, p[2])) * (1, 1, 0))
    return p + n * h, n


def allege(o, noms, ratio):
    """Reduit les pieces d'une matiere quand elles sont trop lourdes pour ce qu'on en voit."""
    for q in o:
        if q.data.materials and q.data.materials[0].name.split(".")[0] in noms and len(q.data.polygons) > 300:
            apply_mod(q, "DECIMATE", ratio=ratio)


def suit(o, taille, zb, wave=.45):
    """Meme poids de tissu que le manteau (heros4.manteau) pour ce qui est cousu dessus."""
    return etiquette(o, lambda P: (np.where(P[:, 2] > taille - 2, H.ID["auto"], H.ID["skirt"]), wave * np.clip((taille - P[:, 2]) / (taille - zb), 0, 1) ** 1.4))


def coutures(G, cols, i0, i1, mat, r, taille, zb, off=.75, wave=.45, seg=5):
    """Passepoils le long d'une etoffe, d'une rangee a l'autre."""
    out = []
    for j_ in cols:
        P = np.array([dessus(G, i, int(j_ + (0 if np.isscalar(j_) else 0)), off)[0] for i in range(i0, i1)])
        out.append(suit(net(tube(P, r, seg, M[mat]), 26), taille, zb, wave))
    return out


def revers(G, larg, mat, trim, n=21, k=1.30, haut=1.6, bosse=1.5, bord=.6, doublure=None, cran=None, puis=.5, t="chest", fil=None, exp_=.62):
    """Deux revers rabattus le long des bords d'un manteau. cran : hauteur (0..1) de l'encoche."""
    out, CC = [], []
    for b_ in (0, -1):
        Q = (G[:n, :larg + 1] if b_ == 0 else G[:n, -larg - 1:][:, ::-1])[:, ::-1]
        d = unit((Q - (0, -1, 0)) * (1, 1, 0))
        t_, w_ = np.linspace(0, 1, larg + 1)[None, :, None], np.linspace(0, 1, n)[:, None, None]
        a = k * np.sin(np.clip(w_ ** exp_ * .95 + .06, 0, 1) * PI) ** puis
        if cran is not None:
            a = a * (1 - .42 * np.exp(-((w_ - cran) / .035) ** 2))
        C = Q[:, -1:] + (Q - Q[:, -1:]) * a + d * (haut + bosse * np.sin(t_ * PI * .66))
        out.append(tag(coque(C, mat, trim, (0, -1, 130), .6, bord, .22, .14, -.4, 9, n, False, (0, 1, 1, 1), True, doublure=doublure, angle=24, fil=fil), t))
        CC.append(C)
    return out, CC


def peau_torse(k, mat, z0=96, z1=150, x=14, y=4, gonfle=.25, ratio=.25, **kw):
    q = k.peau(TRONC, lambda p: (p[:, 2] < z1) & (p[:, 2] > z0) & (np.abs(p[:, 0]) < x) & (p[:, 1] < y), mat, nom="torse", **kw)
    setV(q, getV(q) + getN(q) * gonfle)
    apply_mod(q, "DECIMATE", ratio=ratio)
    return tag(net(q, 26), "auto")


def bouton(p, n, r, mat, t, sertir=None):
    n = unit(n)
    return [tag(net(x, 22), t) for x in cabochon(tuple(p), r, r, mat, sertir, tuple(n), r * .55, 10, r * .28)]


def poing(m1, m2, m3=None, k=1.0):
    """Gantelet articule ferme sur l'arme (repere de l'arme) : dos de la main et phalanges."""
    L = [poutre([(7.8, 5.0, 0), (4.0, 5.9, -.1), (.2, 5.1, -.2)], [3.2, 4.0, 4.1], [.8, 1.0, .7], m2, (0, 1, 0), 4, 12, 6, 20)]
    for z, g_ in ((2.85, 1.0), (.85, 1.05), (-1.25, 1.0), (-3.2, .88)):
        N = [A3(-.2, 3.35, z), A3(-3.9 * g_, 2.5 * g_, z), A3(-3.7 * g_, -1.5 * g_, z), A3(-.7, -3.0 * g_, z)]
        for i in range(3):
            p, q_ = N[i], N[i + 1]
            d = unit(q_ - p)
            o_ = unit(np.cross(d, (0, 0, 1)))
            o_ = o_ if o_ @ ((p + q_) / 2 - A3(-1.2, .6, z)) > 0 else -o_
            L.append(poutre([p + d * .5 + o_ * .95, (p + q_) / 2 + o_ * 1.15, q_ - d * .3 + o_ * .95], [.92 * g_ * k, 1.0 * g_ * k, .85 * g_ * k], [.46, .56, .40], m1 if i != 1 else (m3 or m2), tuple(o_), 4, 8, 4, 22))
        L.append(net(H.blob((-.6, 4.7, z), (1.05, .8, .95), m1, sub=2), 22))
    return L


def gant_(k, c_, mat, gonfle=.2, ratio=.34):
    return main_(k, c_, mat, None, gonfle, ratio, angle=26)


def manche_(k, mat, c_, off=((-.06, .10, .55, 1.0), (1.9, 2.0, 1.7, 1.5)), T=(-.06, 1.0), seed=5, trim=None, plis=4, creux=.8, fronce=((.06, .10, 55, .9), (.50, .08, 55, .5)), cotes=(0, 0), t="auto", dome=.80, m=40, n=24, ep=.45, bord=.7, lisse=1.2, nv=24, **kw):
    """Haut de manche ajuste sur le bras, ferme en dome sur l'epaule."""
    p = np.random.default_rng(seed).uniform(0, TAU, 3)
    TH, t_ = np.linspace(-PI, PI, m, endpoint=False)[None], np.linspace(T[0], T[1], n)[:, None]
    o = np.broadcast_to(np.interp(t_, *off), (n, m)).copy() + creux * (pli(TH * plis + p[0] + .7 * np.sin(TH * 2 + p[1])) + 1) * .5
    for c, w, kk, q in fronce:
        o = o + q * (pli(t_ * kk + 1.3 * np.sin(TH + p[2])) + 1) * .5 * np.exp(-((t_ - c) / w) ** 2)
    G = enroule(k.vb, k.A, k.b, k.a, TH, t_, o, 18, lisse, True)
    if dome:
        d, R0 = unit(k.a - k.b), G[-1]
        C = R0.mean(0)
        R = np.linalg.norm(R0 - C, axis=1).mean()
        G = np.concatenate([G] + [(C + (R0 - C) * max(.02, math.cos(q * PI / 2)) + d * R * dome * math.sin(q * PI / 2))[None] for q in (.22, .44, .66, .86, 1.0)])
    k.membre(coque(G, mat, trim, tuple((k.a + k.b) / 2), ep, bord, .20, .14, -.25, m, nv, True, (cotes[1], cotes[0], 0, 0) if False else (*cotes, 0, 0), False, angle=30, **kw), t, c_)


def avant_(k, mat, c_, off=((.18, .55, .95, 1.10), (1.3, 1.6, 1.9, 1.5)), T=(.18, 1.10), seed=6, trim=None, cotes=(0, 0), fronce=((.92, .10, 55, .9),), plis=4, creux=.7, t="lowerarm_l", dos=False, **kw):
    """Bas de manche ajuste sur l'avant-bras."""
    k.membre(gaine(k.vb, k.A, k.c, k.b, T, tuple(off), mat, trim, plis, creux, fronce, 20, 40, .45, seed=seed, nv=15, far=18, cotes=cotes, dos=dos, **kw), t, c_)


def jambe_(k, mat, off=((-.02, .12, .45, .80, 1.0), (.8, 1.4, 1.3, 1.2, 1.0)), T=(-.02, 1.0), fronce=((.08, .08, 50, .7), (.85, .08, 40, .5)), plis=4, creux=.7, seed=3, c_="lr", **kw):
    k.membre(gaine(k.vj, k.L, k.g, k.h + (.4, 0, 0), T, tuple(off), mat, None, plis, creux, fronce, 26, 44, .45, seed=seed, nv=22, far=20, **kw), "auto", c_)


def tibia_(k, mat, T=(.40, 1.03), off=((.40, .55, .85, 1.03), (.9, 1.3, 1.5, 1.2)), fronce=((.94, .08, 50, .7),), plis=4, creux=.6, seed=9, c_="lr", **kw):
    """Bas du pantalon : du mollet au genou."""
    k.membre(gaine(k.vj, k.L, k.p, k.g, T, tuple(off), mat, None, plis, creux, fronce, 22, 44, .45, seed=seed, nv=16, far=20, **kw), "calf_l", c_)


def bague_(P, prof, mat, seg=20, ax=(0, 0, 1), angle=24):
    """Piece tournee ouverte (anneau) : prof ferme, sans bouchon."""
    o = lathe(prof, seg, M[mat], "tour", cap=False)
    ax = unit(ax)
    f = unit(np.cross((0, 1, 0) if abs(ax[1]) < .9 else (1, 0, 0), ax))
    g = np.cross(ax, f)
    V = getV(o)
    setV(o, np.asarray(P, float) + V[:, :1] * f + V[:, 1:2] * g + V[:, 2:3] * ax)
    return net(o, angle)


def couronne_cheveux(v, c, bas=((0, 30), (50, 16), (66, 2.6), (84, 1.2), (100, -.8), (130, -5.5), (180, -7.5)), haut=((0, -30), (50, -8), (66, 3.0), (82, 4.8), (120, 6.0), (180, 6.4)), ep=.7, freq=6.0, faces=4200, lueur=0.0):
    """Masse de cheveux entre deux hauteurs (crane degarni) ; angles depuis le visage, en degres."""
    X, Y, Z = v.X - E0[0], v.Y - E0[1], v.Z - E0[2]
    th = np.degrees(np.arctan2(np.abs(X), -(Y - 1.5)))
    zb, zh = np.interp(th, *zip(*bas)), np.interp(th, *zip(*haut))
    s = np.abs(np.sin((Z - .5 * Y) * freq * .16)) ** .5
    D = smax(getattr(v, "nu", v.D) - (ep + .5 * s), np.broadcast_to(np.maximum(zb - Z, Z - zh) * .7, v.n).astype(np.float32), .5).astype(np.float32)
    o = v.mesh(D, M["crin"], faces, 0, "calotte")
    P = getV(o) - E0
    s = np.abs(np.sin((P[:, 2] - .5 * P[:, 1]) * freq * .16))
    C = np.asarray(c, float)[None] * (.55 + .6 * s)[:, None]
    set_col(o, "peint", np.concatenate([np.clip(C, 0, 1), np.full((len(P), 1), lueur)], 1).astype(np.float32))
    return o


def semelle(k, F, mat="sombre", h=2.4):
    k.membre(tailler(plaque(k.vj, F, .1, 1.2, np.maximum(k.vj.Z - h, .02 - k.vj.Z), mat, 1300, .3), 3.0, .6), "foot_l")


def bout(k, F, mat, y=13.5, faces=1100):
    k.membre(tailler(plaque(k.vj, F, .1, .9, np.maximum(k.vj.Y + y + .30 * k.vj.Z, 1.2 - k.vj.Z), mat, faces, .3), 3.0, .8), "foot_l")


def sur_bras(k, t, a, r=0.0, seg=1):
    """Point sur l'avant-bras (seg = 1, t de la main vers le coude) ou le bras (seg = 0, du coude vers l'epaule) ; a = angle, r = rayon."""
    A, B_ = (k.c, k.b) if seg else (k.b, k.a)
    d, f, l = repere(A, B_)
    n = f * math.cos(a) + l * math.sin(a)
    return A + (B_ - A) * t + n * r, n, d


# ------------------------------------------------------------------ Meches
def peignees(v, cap, L, c, bout_, w=1.6, seed=1, larg=(.30, 1, 1.05, .8, .05), ep=.42, l0=.0, l1=.9, n=9, var=(.8, 1.25), t="head", vr=.35):
    """Meches couchees sur le crane. L = liste de trajets [(x, y, z), ...] en directions depuis le centre de la tete."""
    r = np.random.default_rng(seed)
    out = []
    for K in L:
        q = sur_crane(v, cap, K, l0 + r.uniform(-.1, .2), l1 * r.uniform(.7, 1.3), n=n)
        cc = np.asarray(c, float) * r.uniform(*var)
        out.append(tag(meche4(q, w * r.uniform(.75, 1.25), cc, cc + (np.asarray(bout_, float) - cc) * r.uniform(.3, 1), n + 1, larg, ep=ep, vrille=r.uniform(-vr, vr)), t))
    return out


def tresse(P, r, c, bout_, mat="crin", brins=3, pas=2.6, seed=0, fin=.35, seg=6, t="hair", lueur=0.0):
    """Tresse a trois brins le long de P (tubes peints)."""
    g = np.random.default_rng(seed)
    P = np.asarray(P, float)
    L = np.linalg.norm(np.diff(spline(P, 60), axis=0), axis=1).sum()
    n = max(14, int(L / r * 1.5))
    S = spline(P, n)
    T_ = unit(np.gradient(S, axis=0))
    u = unit(np.cross(T_, (.2, 1, .1)))
    w = np.cross(T_, u)
    s = np.linspace(0, L, n)
    R = r * np.interp(s / L, [0, .06, .85, 1], [.7, 1, .85, fin])
    out = []
    for b in range(brins):
        a = s / (r * pas) * PI + b * TAU / brins
        X = S + u * (np.sin(a) * R * .72)[:, None] + w * (np.sin(2 * a) * R * .38)[:, None]
        o = tube(X, R * .56, seg, M[mat])
        V = getV(o)
        k = np.argmin(((V[:, None] - S[None]) ** 2).sum(-1), 1) / (n - 1)
        C = melange(np.tile(np.asarray(c, float) * g.uniform(.85, 1.2), (len(V), 1)), np.asarray(bout_, float), sstep(.45, 1, k)) * (1 + .25 * np.sin(k * n * 1.7 + b * 2))[:, None]
        set_col(o, "peint", np.concatenate([np.clip(C, 0, 1), np.full((len(C), 1), lueur)], 1).astype(np.float32))
        out.append(tag(net(o, 34), t))
    return out


def reteint(o, C, lueur=0.0):
    C = np.asarray(C, float)
    C = np.broadcast_to(C, (len(o.data.vertices), 3)) if C.ndim == 1 else C
    L = np.broadcast_to(np.asarray(lueur, float), (len(C),))
    set_col(o, "peint", np.concatenate([np.clip(C, 0, 1), L[:, None]], 1).astype(np.float32))
    return o


def pour_arme(L):
    return [to_hand(q, -1) for q in L]
