"""Outils communs aux champions 40, 41, 47, 48 et 49 (Nefret, Ombeline, Vesna, Kwame, Lazare). Ne contient aucun champion."""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import lot30
from lot30 import *
from h_hilda import chair_ as chairm_
from h_hilda import image_motif, repere_etoffe, repere_membre, xy
from h_hagen import crane_rase, menotte, taches, tatoue, tirets

brancher(sys.modules[__name__])
_coque = bd._coque
heros4.VUES = heros4.VUES + (("cote", 188, 6, 560, (820, 1000), (0, 0, 98)), ("visage", -90, 2, 120, (700, 800), (0, 0, 163)))
F_ = A3(0, -1, 0)
CR = A3(0, 1.7, 2.6)


# ------------------------------------------------------------------ Le corps
def carrure(k, trap=3.0, cou=1.05, large=5.0, x0=7.0):
    """Trapezes qui remontent vers la nuque et cou plus plein : a appeler juste apres Chair, avant la tete."""
    P = k.P
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
    P[:, 2] += trap * np.exp(-((x - x0) / large) ** 2) * sstep(137, 148, z) * sstep(165, 154, z) * sstep(-9, -2, y)
    r = 1 + (cou - 1) * sstep(145, 152, z) * sstep(172, 160, z)
    P[:, 0] *= r
    P[:, 1] = 1.0 + (P[:, 1] - 1.0) * r
    v, d = k.vt, unit(k.b - k.a)
    T = niveau(P, k.F, v.lo, v.n, v.h)
    k.T = smax(T, -v.full(mir(limb([k.a + d * 5.0, k.b, k.c], [8.0, 8.0, 8.0], 3))), 1.0).astype(np.float32)
    return k


def cotes_(k):
    """Ecrit les mesures utiles du corps : articulations et surface du tronc."""
    log("mesures", {n: tuple(round(float(q), 1) for q in getattr(k, n)) for n in "abchgpe"})
    for z in (84, 92, 100, 108, 116, 124, 130, 136, 140, 144, 147, 150, 153):
        r = []
        for a in (0, 45, 90, 135, 180):
            q = enroule(k.vt, k.T, (0, -1, 70), (0, -1, 170), np.array([[math.radians(a)]]), np.array([[(z - 70) / 100]]), 0, 34, 0)[0, 0]
            r.append("%5.1f %5.1f" % (q[0], q[1]))
        log("z", z, " | ".join(r))


SF_, SX_, SY_, SZ_ = [0, 3, 6, 10, 14, 18], [8.0, 11.0, 14.2, 18.2, 21.8, 24.6], [9.2, 11.2, 13.0, 14.9, 16.6, 17.9], [153.4, 153.0, 151.6, 148.8, 145.0, 140.4]


def pelerine(u, s, e=0.0, haut=0.0):
    """Point d'un col plat pose sur les epaules d'une femme (carrure 3 a 3.4) : u = tour (0 devant), s = 0 au cou .. 18 au bord du bras."""
    a = TAU * np.asarray(u, float)
    x, y, z = (np.interp(s, SF_, q) for q in (SX_, SY_, SZ_))
    av, w = .5 + .5 * np.cos(a), np.asarray(s, float) / 16.6
    return np.sin(a) * (x + e * .5), .2 - np.cos(a) * (y + e * .5), z + haut + e * .8 - 4.2 * av * w ** 1.2 - 1.0 * (1 - av) * w

# ------------------------------------------------------------------ Petites pieces repetees
def tuiles(P, n, m, mats_, jeu=.08, ep=.9, biseau=.18, dehors=(0, 0, 0), quin=False, coupe=0.0, t="chest", angle=20):
    """Carreaux biseautes poses sur une surface P(u, v) -> (x, y, z). n rangs, m par rang ; mats_(i, j) -> matiere."""
    par = {}
    D = np.asarray(dehors, float)
    for i in range(n):
        for j_ in range(m):
            u0, u1 = (j_ + jeu / 2 + .5 * (quin and i % 2)) / m, (j_ + 1 - jeu / 2 + .5 * (quin and i % 2)) / m
            v0, v1 = (i + jeu / 2) / n, (i + 1 - jeu / 2) / n
            c = [(u0, v0), (u1, v0), (u1, v1 - coupe / n), ((u0 + u1) / 2, v1), (u0, v1 - coupe / n)] if coupe else [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
            Q = np.array([[float(q) for q in P(np.array(a), np.array(b))] for a, b in c])
            g = Q.mean(0)
            N = unit(np.cross(Q[1] - Q[0], Q[-1] - Q[0]))
            N = N if N @ (g - D) > 0 else -N
            par.setdefault(mats_(i, j_), []).append((Q, g + (Q - g) * (1 - biseau) + N * ep, N))
    out = []
    for mat, L in par.items():
        V, F = [], []
        for Q, H_, N in L:
            o0, q = len(V), len(Q)
            V += list(Q) + list(H_)
            F += [tuple(o0 + q + a for a in range(q))] + [(o0 + a, o0 + (a + 1) % q, o0 + q + (a + 1) % q, o0 + q + a) for a in range(q)]
        o = mesh("tuiles", np.array(V), F, M[mat])
        bpy_normales(o)
        if (getN(o) * (getV(o) - D)).sum() < 0:
            o.data.flip_normals()
        out.append(tag(net(o, angle), t))
    return out


def grains(C, R, mat, seed=0):
    """Nuage de petits eclats a huit faces : C = centres, R = rayons."""
    g = np.random.default_rng(seed)
    V, F = [], []
    for c, r in zip(C, np.broadcast_to(R, (len(C),))):
        B = np.linalg.qr(g.normal(size=(3, 3)))[0] * (r * g.uniform(.6, 1.3, (3, 1)))
        o0 = len(V)
        V += [c + B[0], c - B[0], c + B[1], c - B[1], c + B[2], c - B[2]]
        F += [tuple(o0 + q for q in f) for f in ((0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5))]
    o = mesh("grains", np.array(V), F, M[mat])
    bpy_normales(o)
    return net(o, 10)


def ourle(o, P, r, mat, t, seg=6, ferme=False):
    """Boudin ou passepoil le long de P."""
    P = np.asarray(P, float)
    if ferme:
        P = np.concatenate([P, P[:1]])
    o.append(tag(net(tube(P, r, seg, M[mat]), 26), t))


def piece_jambe(k, F, z0, z1, a0, a1, mat, trim=None, off=.9, c_="lr", t="calf_l", m=12, n=7, ep=.45, bord=.35, a="p", b="g", bombe=0.0, **kw):
    """Renfort cousu sur une jambe, entre deux hauteurs et deux angles (0 = devant, positif vers l'exterieur)."""
    A, B_ = getattr(k, a), getattr(k, b)
    U, W = np.meshgrid(np.linspace(a0, a1, m), np.linspace(1, 0, n))
    Z = z0 + (z1 - z0) * W
    G = enroule(k.vj, F, A, B_, U, (Z - A[2]) / (B_[2] - A[2]), off + bombe * np.sin(W * PI) * np.cos((U - (a0 + a1) / 2) / max(.01, (a1 - a0)) * PI), 20, .8)
    k.membre(coque(G, mat, trim, tuple((A + B_) / 2), ep, bord, .18, .12, -.4, m, n, False, (1, 1, 1, 1) if trim else (0, 0, 0, 0), angle=24, **kw), t, c_)
    return G


def couture_jambe(k, F, a, mat="fil", off=.9, z0=14, z1=88, t="auto", c_="lr", seuil=52, **kw):
    """Points de couture tout le long de la jambe, du mollet a la hanche, a l'angle a."""
    for A, B_, lo, hi in ((k.p, k.g, z0, min(z1, k.g[2] - 1)), (k.g, k.h, max(z0, k.g[2] + 1), z1)):
        if hi - lo < 3:
            continue
        Z = np.linspace(lo, hi, 14)
        P = enroule(k.vj, F, A, B_, np.full((1, 14), a), ((Z - A[2]) / (B_[2] - A[2]))[None], off, 20, 0)[0]
        N = lambda p, A=A, B_=B_: p - (A + (B_ - A) * ((p[2] - A[2]) / (B_[2] - A[2])))
        k.membre(tirets(P, N, mat, **kw), t, c_)


def noue(c, d, haut, mat, s=1.0, L=(9, 7), t="skirt", w=1.6, trim=None, wave=.2):
    """Noeud simple : un bourrelet et deux bouts qui tombent ; d = vers l'exterieur."""
    c, d = np.asarray(c, float), unit(d)
    u = unit(np.cross(haut, d))
    out = [tag(tailler(H.blob(tuple(c + d * .5), (1.5 * s, 1.3 * s, 1.35 * s), mat, sub=2), 1.2, .7), t if t != "skirt" else "pelvis")]
    for k_, l in zip((1, -1), L):
        out.append(ruban([c, c + d * 1.4 + u * k_ * 1.2 * s - (0, 0, .25 * l), c + d * 1.8 + u * k_ * 2.0 * s - (0, 0, .65 * l), c + d * 1.4 + u * k_ * 2.4 * s - (0, 0, l)], w * s, mat, trim, tuple(u), t, wave, .35, .3, 14, [.5, .9, 1.05, 1.1], vrille=[0, .25 * k_, -.1 * k_, .2 * k_], dehors=tuple(c - d * 20)))
    return out


def drape(P, W, dedans, mat, trim=None, doublure=None, plis=4, amp=.6, seed=0, ep=.5, bord=.8, n=26, m=21, t="chest", cotes=(0, 1, 1, 1), angle=30, wave=0.0, bombe=.12, ourlet=None):
    """Etoffe posee le long d un chemin : largeur W (demi), plis dans la longueur. Rend la piece et son bord bas."""
    S = spline(np.asarray(P, float), n)
    T_ = unit(np.gradient(S, axis=0))
    N = unit(S - np.asarray(dedans, float))
    N = unit(N - T_ * (N * T_).sum(1)[:, None])
    U = np.cross(T_, N)
    w = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(W)), W)[:, None]
    u, v = np.linspace(-1, 1, m)[None], np.linspace(0, 1, n)[:, None]
    q = amp * pli(u * plis * .5 + .35 * np.sin(v * 5 + seed) + seed) * sstep(1.02, .82, np.abs(u)) - bombe * w * u ** 2
    G = S[:, None] + U[:, None] * (w * u)[..., None] + N[:, None] * q[..., None]
    if ourlet is not None:
        G = G + T_[:, None] * (ourlet((u + 1) / 2) * sstep(.75, 1, v))[..., None]
    return tag(coque(G, mat, trim, tuple(dedans), ep, bord, .2, .14, -.2, m, n, False, cotes, True, doublure=doublure, angle=angle), t, wave), G[-1]


if __name__ == "__main__":
    for sexe, s in (("femme", "Quinn"), ("homme", "Manny")):
        reset()
        rig(s)
        log(sexe)
        cotes_(Chair([], sexe))
    log("FINI")
