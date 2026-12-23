"""Ormond, la Vieille Maree : tres vieil homme-tortue de Lys-Profonde, un sanctuaire sur la carapace et une porte de nacre au bras (voir CHAMPIONS.md, numero 25).

Lancer : pool.ps1 -Max 2 'h_ormond:croquis25' | 'h_ormond:champion25' | 'h_ormond:arme25'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from h_hilda import *
import h_hilda as HH

brancher(sys.modules[__name__])
armes.coque = bd.coque

TC = A3(0, -11.0, 161.5)                                                      # tete basse, tendue vers l'avant
PEAU, PEAUC, PEAUF, VENTRE = A3(.155, .225, .155), A3(.400, .440, .285), A3(.046, .088, .080), A3(.450, .410, .260)
COR, CORC, CORF = A3(.560, .110, .070), A3(.980, .430, .270), A3(.230, .035, .060)
ANE, ANEC = A3(.300, .055, .120), A3(.950, .420, .360)


# ------------------------------------------------------------------ Outils
def motif_houle(res=512):
    """Broderie du pagne : crete de vague qui s'enroule, deux lignes d'ecume dessous."""
    y, x, aa = xy(res)
    aa *= 2.4
    p = lambda d: np.clip(.5 - d / aa, 0, 1)
    A = np.zeros_like(x)
    for x0 in (-1, 0, 1):
        dx, dy = x - .56 - x0, y - .58
        r, a = np.hypot(dx, dy), np.arctan2(dy, dx)
        for q in range(2):                                                        # spirale
            rr = .035 + .036 * ((a + PI) / TAU + q)
            A = np.maximum(A, p(np.abs(r - rr * 1.9) - .017) * (r < .235))
        k = np.clip((x - x0 - .02) / .56, 0, 1)                                    # dos de la vague
        A = np.maximum(A, p(np.abs(y - (.30 + .485 * k ** 2.1)) - .020) * ((x - x0 > .02) & (x - x0 < .58)))
        A = np.maximum(A, p(np.abs(y - (.30 + .19 * np.clip((x - x0 - .58) / .44, 0, 1) ** .6 * 0)) - .020) * ((x - x0 > .58) | (x - x0 < .02)) * 0)
    A = np.maximum(A, p(np.abs(y - .30 - .0 * x) - .020))
    A = np.maximum(A, p(np.abs(y - .16 - .035 * np.sin(x * TAU * 2)) - .016))
    A = np.maximum(A, p(np.abs(y - .92 - .025 * np.sin(x * TAU * 2 + 1)) - .012))
    return HH.image_motif("houle", A)


def ecorche(o, clair=1.0, ventre=0.0):
    """Peau de vieille tortue : vert de mer, plis sombres, dessous creme, taches."""
    N, P = getN(o), getV(o)
    g = np.random.default_rng(5)
    a = g.uniform(-.55, .55, (6, 3))

    def f(p):
        t = sum(np.sin(p @ q + i * 1.7) for i, q in enumerate(a)) / 6
        c = melange(np.tile(PEAU * clair, (len(p), 1)), PEAUF, .42 - 1.0 * t)
        c = melange(c, PEAUC * clair, sstep(.30, .95, N[:, 2]) * .70)
        return melange(c, VENTRE, sstep(-.35, -.95, N[:, 2]) * .55 + ventre * sstep(-.2, -.9, N[:, 1]))
    return pelage(o, f)


def corail(c, d, L, r, seed=1, n=3, ouv=.62, t="chest", c0=None, c1=None, prof=2, coup=None):
    """Branche de corail : fourches courtes et rondes, bouts clairs."""
    g = np.random.default_rng(seed)
    c0, c1 = COR if c0 is None else np.asarray(c0, float), CORC if c1 is None else np.asarray(c1, float)
    out = []

    def pousse(p, d_, l, r_, niv, k0):
        d_ = unit(d_)
        e = unit(np.cross(d_, g.normal(size=3)))
        q = [p, p + d_ * l * .5 + e * l * .10, p + d_ * l + e * l * .04]
        fin = niv == 0
        o = tube(spline(q, 6), np.interp(np.linspace(0, 1, 6), [0, .5, .9, 1], [r_, r_ * .82, r_ * .84, r_ * (.45 if fin else .75)]), 6, M["crin"])
        V = getV(o)
        k = np.clip((V - p) @ d_ / l, 0, 1)
        kk = k0 + (1 - k0) * k / (niv + 1)
        C = melange(np.tile(c0 * g.uniform(.85, 1.15), (len(V), 1)), c1, kk ** 1.5)
        set_col(o, "peint", np.concatenate([np.clip(C, 0, 1), 0 * k[:, None]], 1).astype(np.float32))
        out.append(tag(net(o, 28), t))
        if niv == 0:
            return
        m = n if niv == prof else 2
        a0 = g.uniform(0, TAU)
        x = unit(np.cross(d_, (.3, .2, 1) if abs(d_[2]) < .9 else (1, 0, 0)))
        y = np.cross(d_, x)
        for i in range(m):
            a = a0 + i * TAU / m + g.uniform(-.3, .3)
            pousse(q[-1] - d_ * r_ * .3, d_ + (x * math.cos(a) + y * math.sin(a)) * ouv * g.uniform(.8, 1.25), l * g.uniform(.62, .85), r_ * .74, niv - 1, k0 + (1 - k0) / (niv + 1))
    pousse(np.asarray(c, float), d, L, r, prof, .05)
    return out


def anemone(p, d, l, w, seed=1, c0=None, c1=None, t="head", onde=.35, n=9, wave=0.0, lum=0.0):
    """Tentacule d'anemone : molle, ronde du bout, pointe claire."""
    g = np.random.default_rng(seed)
    p, d = np.asarray(p, float), unit(d)
    e = unit(np.cross(d, g.normal(size=3)))
    f = np.cross(d, e)
    u = np.linspace(0, 1, n)
    a = g.uniform(0, TAU)
    P = p + d * (l * u)[:, None] + e * (l * onde * .5 * np.sin(u * 4.2 + a) * u)[:, None] + f * (l * onde * .35 * np.sin(u * 3.1 + a * 2) * u)[:, None]
    o = tube(P, np.interp(u, [0, .3, .75, .93, 1], [w, w * .92, w * .72, w * .80, w * .30]), 6, M["crin_l" if lum else "crin"])
    V = getV(o)
    k = np.clip(np.linalg.norm(V - p, axis=1) / l, 0, 1)
    c0, c1 = ANE if c0 is None else np.asarray(c0, float), ANEC if c1 is None else np.asarray(c1, float)
    C = melange(np.tile(c0 * g.uniform(.8, 1.25), (len(V), 1)), c1 * g.uniform(.9, 1.08), sstep(.25, .85, k))
    set_col(o, "peint", np.concatenate([np.clip(C, 0, 1), (lum * sstep(.6, 1, k))[:, None]], 1).astype(np.float32))
    return tag(net(o, 34), t, wave)


def coquille(c, n, haut, R, mat, trim, cotes=7, creux=.34, ep=.6, t=None):
    """Coquille Saint-Jacques : cotes en eventail, bord festonne, charniere en haut."""
    c, n, h = np.asarray(c, float), unit(n), np.asarray(haut, float)
    h = unit(h - n * (h @ n))
    s = np.cross(h, n)

    def f(u, v):
        a = (u * 2 - 1) * 1.18
        r = R * (.10 + .90 * v) * (1 + .030 * np.cos(a * cotes / 1.18 * PI) * v ** 3)
        z = R * creux * np.sin(np.clip(v, 0, 1) * PI * .62) * (1 - .55 * (a / 1.18) ** 2) + R * .058 * np.cos(a * cotes / 1.18 * PI) * v ** .8
        x, y = np.sin(a) * r, .55 * R - np.cos(a) * r
        P = c + s * x[..., None] + h * y[..., None] + n * z[..., None]
        return P[..., 0], P[..., 1], P[..., 2]
    L = [coque(grille(f, 7, cotes * 4 + 1), mat, trim, tuple(c - n * R * 2), ep, max(.3, R * .05), .12, .1, -.2, cotes * 4, 6, False, (0, 1, 1, 1), True, angle=40)]
    q = c + h * R * .52 + n * R * .10
    L.append(poutre([q - s * R * .34, q + s * R * .34], [R * .13], [R * .11], trim, tuple(n), 3, 8, 3, 20))
    return [tag(x, t) for x in L] if t else L


def balane(c, n, r, mat="os_", t="chest"):
    """Balane : petit cratere a pans."""
    q = net(lathe([(r, 0), (r * .92, r * .35), (r * .55, r * 1.05), (r * .40, r * .98), (r * .30, r * .45), (0, r * .40)], 7, M[mat], "balane", smooth=False), 12)
    n = unit(n)
    x = unit(np.cross(n, (.3, 1, .2)))
    P = getV(q)
    setV(q, np.asarray(c, float) + P[:, :1] * x + P[:, 1:2] * np.cross(n, x) + P[:, 2:] * n)
    return tag(q, t)


def algue(P, w, seed=1, t="cape", wave=.2, c=(.030, .120, .070), c2=(.180, .330, .110)):
    g = np.random.default_rng(seed)
    P = spline(np.asarray(P, float), 8)
    P[1:-1] += g.uniform(-.8, .8, (6, 3))
    return tag(meche4(P, w, A3(*c) * g.uniform(.8, 1.3), A3(*c2) * g.uniform(.8, 1.2), 12, (.5, .9, 1.1, .8, 1.0, .6, .03), dehors=(0, 1, .2), ep=.22, vrille=g.uniform(-.8, .8)), t, wave)


# ------------------------------------------------------------------ Armes
def trident_maree():
    """Petit trident de bronze : hampe de bois flotte, trois dents, une perle au milieu."""
    armes.matieres()
    L = [poutre([(0, .3, -52), (0, -.4, -20), (0, .3, 20), (0, 0, 58)], [1.6, 1.5, 1.5, 1.8], [1.6, 1.5, 1.5, 1.8], "bois", (1, 0, 0), 2.5, 9, 18, 20)]
    poignee(L, -13, 13, 1.75, "cuirp", "bronzc", 1.9, 1.05)
    bagues(L, [(-15, 1.3, 2.5), (15, 1.3, 2.5), (40, 1.3, 2.4), (54, 1.8, 3.0)], "bronzo", seg=9)
    q = np.linspace(20, 52, 46)                                                    # filet de bronze enroule
    L.append(net(tube(np.stack([np.cos(q * .42) * 1.95, np.sin(q * .42) * 1.95, q], 1), .42, 5, M["bronzc"]), 26))
    L.append(net(lathe([(1.9, 55), (3.6, 58), (4.4, 61.5), (3.2, 65), (2.2, 68)], 9, M["bronzo"], "douille"), 20))
    for s in (1, -1):                                                              # dents laterales, un peu en crochet
        P = [(0, s * 2.0, 61), (0, s * 7.2, 63.0), (0, s * 10.4, 69), (0, s * 10.2, 78), (0, s * 8.8, 92)]
        L.append(net(tube(spline(P[:4], 12), np.interp(np.linspace(0, 1, 12), [0, .5, 1], [2.1, 1.75, 1.35]), 7, M["bronzo"]), 24))
        L += tranche([(0, s * 10.35, 74), (0, s * 10.3, 84), (0, s * 8.9, 99)], [(0, 1.0), (.25, 3.0), (.7, 1.7), (1, 0)], [(0, 1.0), (.25, 2.6), (.7, 1.4), (1, 0)], [(0, 1.3), (.3, 1.2), (1, .1)], [(-1, .05, "nacret"), (-.35, .9, "bronzc"), (.35, .9, "nacret"), (1, .05, None)], 26, angle=9)
        L.append(net(pointe([(0, s * 10.8, 78), (0, s * 14.0, 76.5), (0, s * 15.6, 73)], 1.0, .04, "nacret", 7, 5, ((1, 0, 0), .6), None, 12), 12))
    L += tranche([(0, 0, 70), (0, 0, 84), (0, 0, 113)], [(0, 1.4), (.18, 4.2), (.6, 2.6), (1, 0)], [(0, 1.4), (.18, 4.2), (.6, 2.6), (1, 0)], [(0, 1.9), (.3, 1.6), (1, .1)], [(-1, .05, "nacret"), (-.42, .85, "bronzo"), (-.12, .55, "maree"), (.12, .85, "bronzo"), (.42, .85, "nacret"), (1, .05, None)], 34, angle=9)
    for s in (1, -1):                                                              # perle prise dans la douille
        for q in cabochon((s * 3.4, 0, 62.5), 2.3, 2.3, "maree", "bronzc", (s, 0, 0), 1.3, 14, .5):
            L.append(net(q, 20))
    ruban_(L, (0, 1.6, 38), 20, 2.0, "voilet", "bronzc", 1, (.1, .5, -.9))
    L.append(net(lathe([(1.7, -50), (2.8, -52), (3.1, -55), (2.0, -58), (.05, -62)][::-1], 8, M["bronzo"], "talon"), 18))
    return L


def porte_nacre(R=28.0):
    """Bouclier-porte : deux battants de nacre dans un cadre rond de bronze, une fente de lumiere entre eux. Face vers +Z, charnieres sur X."""
    L = []
    g = np.random.default_rng(12)
    dome = lambda r: 5.2 * (1 - (np.minimum(r, R) / R) ** 2)
    # Cadre
    L.append(net(lathe([(R - 3.2, -1.6), (R + 1.2, -2.2), (R + 2.6, -.6), (R + 2.6, 1.4), (R + 1.2, 3.0), (R - .8, 3.6), (R - 2.6, 2.8), (R - 3.2, 1.6), (R - 3.2, -1.6)], 48, M["bronzo"], "cadre"), 22))
    a = np.linspace(0, TAU, 65)
    for r_, z, e, m_ in ((R + 1.3, 3.0, .50, "bronzc"), (R - 2.7, 2.9, .45, "bronzc")):
        L.append(net(tube(np.stack([np.cos(a) * r_, np.sin(a) * r_, 0 * a + z], 1), e, 5, M[m_]), 26))
    for i in range(24):                                                            # ecailles de vagues sur le cadre
        b = (i + .5) * TAU / 24
        e, t = A3(math.cos(b), math.sin(b), 0), A3(-math.sin(b), math.cos(b), 0)
        if i % 6 == 0:
            L += [net(q, 20) for q in cabochon(tuple(e * (R - .7) + (0, 0, 3.4)), 1.9, 1.9, "perle", "bronzc", (0, 0, 1), 1.2, 10, .45)]
        else:
            q = np.linspace(-1, 1, 7)
            L.append(net(tube(e * (R - .5 - 1.5 * (1 - q ** 2))[:, None] * 1.0 + t * (q * 2.3)[:, None] + (0, 0, 3.6), [.05, .4, .55, .6, .55, .4, .05], 5, M["bronzc"]), 24))
    L.append(net(lathe([(R - 2.8, -1.2), (R - 2.8, .2), (0, .2), (0, -1.2)], 32, M["bois"], "fond"), 20))
    # Battants : ecailles de nacre en eventail, de la charniere vers la fente
    N_ = ("nacre1", "nacre2", "nacre3")
    for s in (1, -1):
        for j_, (r0, r1, n) in enumerate(((3.0, 11.5, 3), (11.9, 19.4, 5), (19.8, R - 3.1, 7))):
            for i in range(n):
                a0, a1 = -PI / 2 + PI * i / n + .016 * 12 / r1, -PI / 2 + PI * (i + 1) / n - .016 * 12 / r1
                aa, rr = np.meshgrid(np.linspace(a0, a1, 7), np.linspace(r0, r1, 5))
                kk = (aa - a0) / (a1 - a0)
                rr = rr - .9 * (np.abs(kk * 2 - 1) ** 2) * (rr - r0) / (r1 - r0)
                X_ = np.maximum(np.cos(aa) * rr, 1.15)
                G = np.stack([s * X_, np.sin(aa) * rr, dome(rr) + 1.0 + .22 * (i % 2)], 2)
                q = coque(G, N_[(i * 2 + j_ + (s > 0)) % 3], "nacreb", (0, 0, -60), .8, .45, .14, .12, -.6, 6, 4, False, (1, 1, 1, 1), simple=True, gonfle=.35, angle=16)
                L.append(tailler(q, 3.6, .45, 12, int(g.integers(99))))
        y = np.linspace(-(R - 3.6), R - 3.6, 24)                                  # montant de bronze le long de la fente
        L.append(net(tube(np.stack([0 * y + s * 1.15, y, dome(np.abs(y)) + 1.5], 1), .62, 5, M["bronzc"]), 24))
        for y_ in (-13.5, 0, 13.5):                                               # pentures de bronze
            x1 = math.sqrt((R - 2.6) ** 2 - y_ ** 2)
            xs = np.linspace(x1, x1 * (.36 if y_ else .44), 9)
            P = np.stack([s * xs, 0 * xs + y_, dome(np.hypot(xs, y_)) + 2.2], 1)
            L.append(poutre(P, np.interp(np.linspace(0, 1, 9), [0, .7, 1], [2.0, 1.4, .9]), [.55] * 9, "bronzo", (0, 0, 1), 5, 8, 9, 20))
            p = P[-1]
            for e_ in (1, -1):                                                    # fin en volute
                b = np.linspace(0, 1, 9)
                L.append(net(tube(p + np.stack([-s * (3.0 * np.sin(b * 2.6)), e_ * (2.3 * (1 - np.cos(b * 2.6)) * .8), .1 - 0 * b], 1), np.interp(b, [0, 1], [.75, .28]), 5, M["bronzo"]), 24))
            L += [net(H.blob(tuple(P[q] + (0, 0, .6)), (.85, .85, .6), "bronzc", sub=1), 18) for q in (1, 4)]
    y = np.linspace(-(R - 4), R - 4, 20)                                           # lumiere entre les battants
    L.append(net(tube(np.stack([0 * y, y, dome(np.abs(y)) + 1.25], 1), np.interp(np.linspace(0, 1, 20), [0, .1, .9, 1], [.2, .95, .95, .2]), 5, M["maree"]), 0))
    # Serrure : une grosse perle dans une fleur de vagues, deux heurtoirs
    L.append(net(lathe([(7.0, 5.2), (7.2, 6.8), (6.0, 7.8), (4.6, 7.4), (4.4, 6.4), (0, 6.4)], 20, M["bronzo"], "serrure"), 20))
    for i in range(8):
        b = i * TAU / 8
        e, t = A3(math.cos(b), math.sin(b), 0), A3(-math.sin(b), math.cos(b), 0)
        L.append(net(pointe([e * 5.6 + (0, 0, 7.4), e * 8.2 + t * .8 + (0, 0, 7.0), e * 9.2 + t * 2.6 + (0, 0, 6.6)], 1.15, .06, "bronzc", 7, 5), 16))
    L.append(net(H.blob((0, 0, 7.8), (4.1, 4.1, 3.4), "maree", sub=2), 0))
    for i, b in enumerate((.6, 2.4, 4.3)):
        q = b + np.linspace(0, 1.3, 7)
        L.append(net(tube(np.stack([np.cos(q) * 3.0, np.sin(q) * 3.0, 0 * q + 10.2], 1), [.04, .3, .4, .4, .35, .25, .03], 4, M["ecume"]), 0))
    for s in (1, -1):
        c = A3(s * 13.6, -6.5, dome(15) + 3.0)
        q = np.linspace(0, TAU, 17)
        L.append(net(tube(c + np.stack([np.cos(q) * 3.4, np.sin(q) * 3.4 - 1.0, .5 * np.sin(q) + .4], 1), .75, 6, M["bronzc"]), 26))
        L.append(net(H.blob(tuple(c + (0, 2.6, .5)), (1.7, 1.7, 1.4), "bronzo", sub=1), 14))
    return L


# ------------------------------------------------------------------ Tete
def tete_tortue():
    """Tete de vieille tortue : crane bas, bec crochu, paupieres lourdes, sourcils et barbe d'anemones."""
    e = lambda x, y, z: tuple(TC + (x, y, z))
    v = Vol(TC + (-19, -27, -18), TC + (19, 24, 18), .34)
    w = v.new()
    w.add(ell(e(0, 4.0, 2.4), (11.6, 14.0, 10.2)))
    w.add(limb([e(0, -2, 1.0), e(0, -10.5, -2.0), e(0, -15.4, -3.8)], [9.4, 7.4, 5.7]), 3)
    w.add(limb([e(0, 0, -7.5), e(0, -8.5, -9.4), e(0, -13.5, -9.8)], [8.2, 5.8, 4.2]), 1.6)
    w.add(mir(ell(e(7.6, 0, -4.2), (5.0, 7.5, 5.4))), 2.6)                        # joues
    w.add(mir(limb([e(2.8, -10.6, 3.6), e(7.2, -8.0, 5.6), e(10.8, -1.5, 5.6)], [2.0, 2.9, 1.8])), 1.4)      # arcades
    w.sub(mir(ell(e(7.2, -10.8, 1.7), (2.9, 3.0, 2.5))), 1.0)
    w.sub(mir(limb([e(0, -21, -7.0), e(4.2, -15.5, -7.2), e(7.6, -8.0, -7.0), e(10.2, -1.5, -5.4)], [.6, .6, .55, .2])), .6)      # bouche
    for i, y in enumerate((9.0, 13.5, 18.0)):                                       # plis du cou
        w.sub(limb([e(-14, y, -11), e(-10, y - 1, 7), e(0, y - .5, 11.5), e(10, y - 1, 7), e(14, y, -11)], [.8] * 5), 1.3)
    for z, y0 in ((2.6, -11.5), (.6, -13.6)):                                      # rides du museau
        w.sub(limb([e(-5.5, y0 + 3, z - 1.4), e(0, y0, z + .8), e(5.5, y0 + 3, z - 1.4)], [.3, .45, .3]), .7)
    for s in (1, -1):                                                             # pattes d'oie
        for q in (-1, 0, 1):
            w.sub(limb([e(s * 10.2, -5.0, .6 + q * .7), e(s * 12.4, -1.0, .2 + q * 1.9)], [.40, .22]), .5)
    w.D = smin(w.D, v.full(limb([e(0, -4, 1.6), e(0, -11.5, -.2), e(0, -15.8, -2.0)], [7.0, 6.2, 4.7])), 2.0).astype(np.float32)      # museau large et court
    w.sub(mir(ell(e(2.2, -20.0, -.6), (.95, 2.0, .85))), .5)
    o = v.mesh(w.D, M["crin"], 10500)
    tailler(o, 2.8, .8, 15, 4, lambda P: sstep(4.4, 2.8, np.hypot(np.abs(P[:, 0]) - 7.6, P[:, 2] - TC[2] - 1)) * (P[:, 1] < TC[1] - 5))
    ecorche(o, 1.25)
    T = [net(o, 20)]
    # Bec de corne : dessus crochu, dessous court
    b = v.new()
    b.add(limb([e(0, -7.0, -3.8), e(0, -12.8, -4.6), e(0, -16.4, -5.8), e(0, -17.8, -8.2), e(0, -17.6, -10.2)], [9.4, 8.2, 5.8, 3.0, .7]))
    b.add(mir(limb([e(1.5, -15.8, -5.4), e(5.6, -9.8, -5.0), e(8.0, -4.5, -4.4)], [2.6, 2.2, .8])), 1.0)
    b.D = smax(b.D, B(v, v.Y - (TC[1] - 6.0) - .20 * np.abs(v.X)), .6)
    b.D = smax(b.D, B(v, v.Z - (TC[2] - 4.9 + .34 * np.maximum(-(v.Y - TC[1]) - 13.0, 0) - .012 * v.X ** 2)), .7)      # la corne ne couvre que le bord de la gueule
    b.D = smax(b.D, B(v, (TC[2] - 7.2 - .30 * np.maximum(-(v.Y - TC[1]) - 14, 0) ** 1.5) - v.Z), .4)
    q = v.mesh(b.D.astype(np.float32), M["corneb"], 2600)
    T.append(tailler(q, 3.4, .6, 14, 3))
    b = v.new()
    b.add(limb([e(0, -8.0, -10.0), e(0, -13.6, -10.2), e(0, -17.4, -9.2)], [5.6, 4.6, 2.0]))
    b.D = smax(b.D, B(v, v.Z - TC[2] + 8.1), .4)
    b.D = smax(b.D, B(v, v.Y - TC[1] + 10.0 - .4 * np.abs(v.X)), .5)
    T.append(tailler(v.mesh(b.D.astype(np.float32), M["corneb"], 900), 2.6, .8, 14, 5))
    r = np.random.default_rng(4)
    for s in (1, -1):
        T += oeil_bete(e(s * 6.9, -9.9, 1.6), (s * .52, -.85, .04), 2.75, "irisb", .74, .34, paup=(20, -34, -16, PEAU * .8))
        for i in range(9):                                                        # sourcils d'anemones
            k = i / 8
            p = TC + (s * (2.6 + 8.6 * k), -11.8 + 9.5 * k ** 1.3, 5.2 + 1.9 * math.sin(k * 2.6))
            for j_ in range(2):
                d = (s * (.55 + .5 * k), -.70 + .5 * k - .2 * j_, .10 + .35 * j_ - .3 * k)
                T.append(anemone(p + (0, .7 * j_, .6 * j_), d, (5.0 + 3.4 * math.sin(k * 2.8)) * r.uniform(.85, 1.2), .82, 10 * i + j_ + (s > 0) * 300, onde=.45, n=7))
        for i in range(5):                                                        # ouies : petites nageoires de joue
            d = unit(A3(s * 1.0, .45 + .12 * i, .55 - .32 * i))
            T.append(petale(e(s * 10.6, 3.0 + .5 * i, 1.5 - 2.0 * i), d, (0, -1, .2), 8.0 - .9 * abs(i - 1.5), 1.9, "voilet", "bronzc", .2, .25, .2, 9, 5, .25))
    # Barbe : trois rangs, les longs au milieu
    for lay, (n, l, y0, z0, w_) in enumerate(((13, 24, -9.0, -12.8, 1.25), (11, 17, -11.6, -11.8, 1.1), (9, 10.5, -14.2, -11.0, .95))):
        for i in range(n):
            a = (i + .5) / n * 2 - 1
            p = TC + (a * (8.4 - lay * 1.4), y0 + 6.5 * abs(a) ** 1.6, z0 + 3.4 * a * a)
            d = (a * .45 + r.uniform(-.1, .1), -.42 + .15 * lay * -1, -1)
            T.append(anemone(p, d, l * (1 - .50 * abs(a) ** 1.4) * r.uniform(.85, 1.15), w_, 500 + lay * 30 + i, ANE if (i + lay) % 4 else A3(.030, .200, .210), ANEC if (i + lay) % 4 else A3(.30, .92, .82), onde=.30, n=10))
    # Dessus du crane : plaques de corne, calotte de bronze a crete de corail
    for i, (x, y, z_, a) in enumerate(((0, -5.2, 9.6, 3.6), (4.6, -1.8, 9.8, 3.1), (-4.6, -1.8, 9.8, 3.1), (0, 2.6, 11.8, 3.9), (6.2, 5.0, 10.0, 3.0), (-6.2, 5.0, 10.0, 3.0), (0, 10.0, 10.6, 3.4))):
        p = v.onto(w.D, [e(x, y, 0)], (0, 0, 1), .15)[0]
        n_ = unit(p - TC - (0, 3, -4))
        T += cabochon(tuple(p), a, a * .92, "ecaillec" if i % 2 else "ecaille", None, tuple(n_), 1.0, 7)
    T += corail(v.onto(w.D, [e(-6.8, 8.0, 0)], (0, 0, 1), -.8)[0], (-.45, .25, 1), 6.0, 1.35, 9, 3, .7, "head", prof=1)
    c = TC + (13.2, 4.2, -2.6)                                                     # anneau d'oreille : perle
    a = np.linspace(0, TAU, 13)
    T = [q if "skin" in q.data.color_attributes else tag(q, "head") for q in T]
    v.D = w.D
    log("tete")
    return v, T


# ------------------------------------------------------------------ Champion
def matieres_ormond():
    mats3(bleum=((.024, .070, .120), dict(soie=1)), pagne=((.030, .300, .310), dict(soie=1)), voilet=((.040, .330, .330), dict(soie=1)), sable=((.330, .280, .190), dict(soie=1)), cuirp=((.115, .060, .036), dict(rough=.5, edge=1.7, scale=.07, ao=6, bump=.1, cavity=.9)),
          irisb=((.120, .850, .800), dict(soie=1, lo=.8, hi=1.2)), eclat=((1.0, 1.0, 1.0), dict(glow=1)), perle=((.620, .600, .640), dict(rough=.18, metal=.1, lo=.8, hi=1.3, edge=1.0)), tuile=((.045, .160, .200), dict(laque=1)), laqr=((.420, .060, .036), dict(laque=1)))
    M["bronzo"] = paint("bronzo", (.040, .170, .145), (.150, .105, .050), (.330, .205, .085), .075, .44, .80, edge=2.2, bump=.12, cavity=.95, ao=6, grain=.45, genre=None)
    mk("bronzc", (.460, .270, .085), .32, .95, lo=.5, hi=1.7, edge=1.8, scale=.05, ao=5, bump=.05, cavity=.9, genre=None)
    mk("ecaille", (.085, .105, .060), .38, .12, lo=.45, hi=2.1, edge=2.0, scale=.07, ao=7, bump=.12, cavity=.95, genre=None)
    mk("ecaillec", (.210, .195, .090), .36, .12, lo=.5, hi=1.8, edge=1.8, scale=.07, ao=6, bump=.12, cavity=.95, genre=None)
    mk("corneb", (.430, .330, .180), .40, .05, lo=.5, hi=1.5, edge=1.7, scale=.10, ao=6, bump=.10, cavity=.95, genre=None)
    mk("os_", (.480, .450, .390), .6, .0, lo=.6, hi=1.4, edge=1.3, scale=.10, ao=4, bump=.10, cavity=.95, genre=None)
    mk("nacre1", (.640, .620, .560), .20, .25, lo=.75, hi=1.25, edge=1.2, scale=.10, ao=4, bump=.03, cavity=.85, genre=None)
    mk("nacre2", (.600, .420, .440), .20, .25, lo=.75, hi=1.3, edge=1.2, scale=.10, ao=4, bump=.03, cavity=.85, genre=None)
    mk("nacre3", (.300, .560, .560), .20, .25, lo=.75, hi=1.3, edge=1.2, scale=.10, ao=4, bump=.03, cavity=.85, genre=None)
    mk("nacreb", (.760, .760, .720), .20, .25, lo=.8, hi=1.2, edge=1.2, scale=.10, ao=4, bump=.03, cavity=.85, genre=None)
    mk("nacret", (.560, .700, .690), .18, .45, lo=.7, hi=1.35, edge=1.7, scale=.05, ao=4, bump=.03, cavity=.8, genre=None)
    braise_("maree", (.060, .800, .780))
    braise_("ecume", (.78, 1.0, .96))
    motif_houle()
    for n_, c_ in (("bronzo", (.24, .20, .12)), ("bronzc", (.58, .37, .14)), ("ecaille", (.16, .19, .11)), ("ecaillec", (.32, .30, .15)), ("corneb", (.55, .44, .27))):
        M[n_].diffuse_color = (*c_, 1)
    M["crin"].diffuse_color = (.10, .08, .07, 1)


class Dos:
    """Repere de la carapace : (x, h) sur le plan du bord -> point du dome."""
    C, a, b, p = A3(0, 13.0, 121.5), 35.5, 44.0, 27.0
    d = unit(A3(0, 1, .20))
    ez = unit(A3(0, -.20, 1))

    def __call__(s, x, h, off=0.0):
        x, h = np.asarray(x, float), np.asarray(h, float)
        r2 = np.clip((x / s.a) ** 2 + (h / s.b) ** 2, 0, 1)
        z = s.p * (1 - r2) ** .58
        P = s.C + A3(1, 0, 0) * x[..., None] + s.ez * h[..., None] + s.d * z[..., None]
        if off:
            P = P + s.n(x, h) * off
        return P

    def n(s, x, h):
        x, h = np.asarray(x, float), np.asarray(h, float)
        z = s.p * np.clip(1 - (x / s.a) ** 2 - (h / s.b) ** 2, .05, 1) ** .58
        N = A3(1, 0, 0) * (x / s.a ** 2)[..., None] + s.ez * (h / s.b ** 2)[..., None] + s.d * (z / s.p ** 2)[..., None]
        return N / np.linalg.norm(N, axis=-1, keepdims=True)


def carapace(o):
    """Ecailles en gradins, anneau du bord, puis tout ce qui a pousse dessus en cent ans."""
    S = Dos()
    g = np.random.default_rng(25)
    a = np.linspace(0, TAU, 40, endpoint=False)
    r = np.linspace(1.0, .02, 12)[:, None]
    G = S(np.cos(a)[None] * r * S.a, np.sin(a)[None] * r * S.b)
    o.append(tag(coque(G, "ecaille", None, tuple(S.C - S.d * 30), 1.0, .4, .1, .1, 0, 40, 11, True, (0, 0, 0, 0), angle=40), "chest"))
    # Dessous de la carapace, visible sur les cotes : bourrelet de cuir pale
    for lay, (k, e_) in enumerate(((.93, 3.4), (.80, 3.0))):
        P = S.C + A3(1, 0, 0) * (np.cos(a) * S.a * k)[:, None] + S.ez * (np.sin(a) * S.b * k)[:, None] - S.d * (2.6 + lay * 2.0)
        q = tube(np.concatenate([P, P[:2]]), e_, 8, M["crin"])
        o.append(tag(net(ecorche(q, .8), 28), "chest"))
    H_ = [-34.5, -20.5, -6.0, 9.0, 23.0, 34.5]                                      # rangee du milieu : cinq grandes ecailles hexagonales
    lw = lambda h: 9.6 * (1 - .16 * abs(h) / 44)

    def ecaille(Q, i, etages=2):
        """Q = contour (n, 2) ferme, dans le plan ; gradins de croissance."""
        Q = np.asarray(Q, float)
        c = Q.mean(0)
        m = len(Q)
        for et in range(etages + 1):
            k1 = (.965, .72, .42)[et]
            q = c + (Q - c) * k1
            R_ = np.linspace(1, 0, 5 if et == 0 else 4)[:, None, None]
            X_ = c + (q - c)[None] * R_
            bas = .3 + (1.5, 2.6, 3.5)[et]
            G = S(X_[..., 0], X_[..., 1])
            N = S.n(X_[..., 0], X_[..., 1])
            ht = bas + (.8 if et == etages else .25) * (1 - R_[..., 0]) - 1.7 * (R_[..., 0] > .999)
            G = G + N * ht[..., None]
            o.append(tag(tailler(coque(G, ("ecaille", "ecaillec", "ecaille")[et] if (i + et) % 5 else "ecaillec", None, tuple(S.C - S.d * 20), .8, .3, .1, .1, 0, m, 4, True, (0, 0, 0, 0), True, angle=16), 3.4, .45, 14, i * 3 + et), "chest"))

    def bord(P, n=4):
        P = np.asarray(P, float)
        return np.concatenate([P[i] + (P[(i + 1) % len(P)] - P[i]) * np.linspace(0, 1, n, endpoint=False)[:, None] for i in range(len(P))])
    for i in range(5):
        h0, h1 = H_[i] + .35, H_[i + 1] - .35
        hm, e0, e1 = (h0 + h1) / 2, lw(h0) * .66, lw(h1) * .66
        ecaille(bord([(-e0, h0), (e0, h0), (lw(hm), hm), (e1, h1), (-e1, h1), (-lw(hm), hm)]), i)
    for s in (1, -1):                                                             # quatre grandes ecailles de chaque cote
        K = [-33.5, -13.3, 1.5, 16.0, 33.5]
        for i in range(4):
            h0, h1 = K[i] + .35, K[i + 1] - .35
            ex = lambda h, f=.80: S.a * f * math.sqrt(max(.02, 1 - (h / (S.b * f)) ** 2))
            hi = [q for q in H_ if h0 < q < h1]
            dedans = [(lw(h1) * (.70 if i < 3 else .62) + .7, h1)] + [(lw(q) * .66 + .8, q) for q in hi[::-1]] + [(lw((H_[1:][0]) if 0 else h0) * .70 + .7, h0)]
            mil = [(lw(q) + .8, q) for q in ((H_[j_] + H_[j_ + 1]) / 2 for j_ in range(5)) if h0 < q < h1]
            dedans = sorted(dedans + mil, key=lambda q: -q[1])
            dehors = [(ex(h0 + (h1 - h0) * t), h0 + (h1 - h0) * t) for t in (0, .33, .66, 1)]
            Q = [(s * x, h) for x, h in dedans + dehors]
            ecaille(bord(Q if s > 0 else Q[::-1], 2), 7 + i * 2 + (s > 0))
    for i in range(22):                                                           # ecailles du bord, relevees
        a0, a1 = i * TAU / 22 + .012, (i + 1) * TAU / 22 - .012
        aa, kk = np.meshgrid(np.linspace(a0, a1, 6), np.linspace(.785, .985, 3))
        G1 = S(np.cos(aa) * S.a * kk, np.sin(aa) * S.b * kk, 1.4)
        am = np.linspace(a0, a1, 6)
        w_ = .55 + .45 * np.sin((am - a0) / (a1 - a0) * PI)
        E = A3(1, 0, 0) * (np.cos(am) * S.a)[:, None] + S.ez * (np.sin(am) * S.b)[:, None]
        G2 = S.C + E * (1.03 + .055 * w_)[:, None] - S.d * 1.2
        G = np.concatenate([G1, G2[None]], 0)
        o.append(tag(tailler(coque(G, "ecaillec" if i % 3 else "ecaille", None, tuple(S.C - S.d * 12), 2.2, .5, .2, .1, -.4, 5, 5, False, (0, 0, 0, 0), True, angle=16), 3.4, .5, 14, i), "chest"))
    # Plaques de nacre qui ont remplace des ecailles perdues
    for x, h, R_, m_ in ((-15.5, 19.0, 4.4, "nacre3"), (-21.5, 11.5, 3.4, "nacre2"), (17.0, -9.0, 4.6, "nacre1"), (11.0, -20.0, 3.4, "nacre3"), (-13.5, -21.0, 3.8, "nacre2")):
        p, n_ = S(x, h, 3.6), S.n(x, h)
        o += [tag(net(q, 14), "chest") for q in cabochon(tuple(p), R_, R_ * .86, m_, "bronzc", tuple(n_), 1.3, 9, .5)]
    # Corail : un grand buisson sur l'epaule droite, deux petits
    for x, h, L_, r_, sd, dd, n in ((-20.0, 29.0, 13.5, 2.7, 3, (-.35, .15, 1), 4), (-26.0, 18.0, 8.5, 2.0, 5, (-.7, .3, .8), 3), (22.0, 22.0, 6.5, 1.6, 8, (.5, .4, .8), 3), (-16.0, -4.0, 6.0, 1.6, 11, (-.2, 1, .3), 3), (18.0, -22.0, 6.0, 1.5, 13, (.4, 1, 0), 3)):
        p, n_ = S(x, h, 1.0), S.n(x, h)
        o += corail(p, unit(n_ * .6 + unit(dd)), L_, r_, sd, n, .66, "chest", prof=2 if L_ > 8 else 1)
        o.append(tag(ecorche(tailler(H.blob(tuple(p + n_ * .4), (r_ * 2.1, r_ * 1.6, r_ * 1.7), "crin", sub=2), 2.0, .8), .8), "chest"))
    for i, (x, h) in enumerate(((-7, -29), (-11, -31), (25, 2), (27.5, -3), (23.5, 7), (-24, -12), (-27, -7), (6, -31), (9.5, -27))):
        o.append(balane(S(x, h, 2.6), S.n(x, h), g.uniform(1.3, 2.4)))
    for i in range(11):                                                           # algues qui pendent du bord
        x = -27 + 5.4 * i + g.uniform(-1, 1)
        h = -S.b * .93 * math.sqrt(max(.05, 1 - (x / S.a) ** 2)) + 2
        p = S(x, h, 1.0)
        l = g.uniform(12, 24)
        z0 = p[2]
        o.append(algue([p + (0, 0, 2), p + (0, 2.5, -2), p + (g.uniform(-2, 2), 4.0, -l * .5), p + (g.uniform(-3, 3), 3.0, -l)], g.uniform(1.3, 2.2), i, "cape", lambda P, z0=z0: .30 * np.clip((z0 - P[:, 2]) / 30, 0, 1) ** 1.3))
    # Petit sanctuaire, pose de travers tout en haut
    B0 = S(6.5, 26.0, 1.5)
    L = [poutre([(0, 0, -5.0), (0, 0, 1.0)], [9.6, 8.4], [9.0, 7.8], "pierrem", (0, 1, 0), 5, 12, 5, 20), poutre([(0, 0, 1.0), (0, 0, 2.4)], [7.4], [6.8], "bronzo", (0, 1, 0), 8, 12, 3, 20)]
    tailler(L[0], 3.4, .8, 14, 3)
    for sx in (1, -1):
        for sy in (1, -1):
            L.append(poutre([(sx * 5.2, sy * 4.6, 2.2), (sx * 5.0, sy * 4.4, 12.6)], [.85], [.85], "laqr", (0, 1, 0), 6, 8, 3, 20))
    for sy in (1, -1):
        L.append(poutre([(-5.4, sy * 4.5, 11.2), (5.4, sy * 4.5, 11.2)], [.5], [.8], "laqr", (0, 0, 1), 6, 8, 3, 20))
        for q in (-2.4, 0, 2.4):                                                  # grille du sanctuaire
            L.append(poutre([(q, sy * 4.4, 2.4), (q, sy * 4.4, 11.0)], [.28], [.28], "bronzc", (0, 1, 0), 6, 6, 3, 20))
    for sx in (1, -1):
        L.append(poutre([(sx * 5.1, -4.4, 11.2), (sx * 5.1, 4.4, 11.2)], [.8], [.5], "laqr", (1, 0, 0), 6, 8, 3, 20))
    L.append(net(H.blob((0, 0, 6.6), (3.4, 3.2, 3.6), "maree", sub=2), 0))
    L.append(net(H.blob((0, -2.2, 7.2), (1.5, 1.3, 1.6), "ecume", sub=1), 0))
    L += toit3((0, 0, 12.4), 10.4, 8.2, "tuile", "bronzc")
    for sx in (1, -1):                                                            # clochettes aux angles
        L.append(net(lathe([(.2, 0), (.7, -.4), (.85, -1.4), (1.2, -2.0), (0, -1.9)][::-1], 8, M["bronzc"], "clochette"), 20))
        setV(L[-1], getV(L[-1]) * 1.2 + (sx * 9.8, -9.8, 13.2))
    for q in L:
        o.append(tag(place(q, tuple(B0), (-13, 6, 12), 1.12), "chest"))
    for i, (x, h) in enumerate(((13.5, 25.0), (0.0, 29.5), (14.5, 19.0))):          # cierges de coquillage devant l'autel
        p = S(x, h, 2.0)
        o.append(tag(net(H.blob(tuple(p + (0, 0, 1.6)), (1.2, 1.2, 1.8), "perle", sub=1), 18), "chest"))
        o.append(tag(net(H.blob(tuple(p + (0, 0, 3.8)), (.8, .8, 1.3), "maree", sub=1), 0), "chest"))
    return S


def champion25():
    reset()
    rig("Manny")
    matieres_ormond()
    M["pierrem"] = paint("pierrem", (.080, .090, .092), (.190, .200, .185), (.360, .360, .310), .06, .80, moss=.55, edge=1.8, bump=.30, bump_scale=.3, cavity=.95, ao=8, genre=None)
    M["pierrem"].diffuse_color = (.30, .32, .28, 1)
    brode("pagne", "houle", 10.5, (.620, .560, .400), (1.6, 23), .1, .9, 2.0)
    bd.PLANS.clear()
    bd.PLANS.update(bleum=7.0, pagne=7.0, voilet=6.0, sable=6.0, cuirp=7.0)
    o = []
    k = Chair(o, "homme", {"pelvis": 1.30, "spine": 1.40, "chest": 1.34, "neck": 1.55, "clav": 1.34, "upper": 1.44, "fore": 1.50, "mi": 1.48, "hand": 1.30, "thigh": 1.46, "shin": 1.58, "foot": 1.46, "toes": 1.40}, poing=False)
    tv = Vol((-44, -36, 76), (44, 32, 166), .6)
    D = niveau(k.P, k.F, tv.lo, tv.n, tv.h, 12)
    d = unit(k.b - k.a)
    D = smax(D, -tv.full(mir(limb([k.a + d * 9.0, k.b, k.c], [12.5, 12.5, 12.5], 3))), 1.0).astype(np.float32)
    D = smin(D, tv.full(ell((0, -3.5, 114), (25.0, 20.5, 23))), 7).astype(np.float32)
    D = smin(D, tv.full(ell((0, 6.0, 140), (26.0, 15.0, 16))), 6).astype(np.float32)
    k.vt, k.T = tv, D
    v, T = tete_tortue()
    # Tronc, long cou plisse
    w = tv.new()
    w.D = D.copy()
    w.add(limb([(0, 5, 146), (0, -2, 154), (0, -8, 160)], [14.0, 11.5, 10.0]), 5)
    for i, (z, y) in enumerate(((149, -9), (152.5, -12), (156, -15))):
        w.sub(limb([(-14, 4, z + 7), (-9, y + 1, z + 1), (0, y - 3.5, z - 1), (9, y + 1, z + 1), (14, 4, z + 7)], [.8] * 5), 1.3)
    k.T = w.D
    q = tv.mesh(np.where(B(tv, tv.Z) > 92, w.D, 9).astype(np.float32), M["crin"], 7500)
    tailler(q, 5.0, .60, 14, 2)
    o.append(tag(ecorche(q, 1.0, .5), "auto"))
    q = k.peau(BRAS + AVANT, None, "crin", nom="bras")
    apply_mod(q, "DECIMATE", ratio=.45)
    o.append(tag(ecorche(tailler(q, 4.0, .50, 14, 3)), "auto"))
    q = k.peau(CUISSE + TIBIA, lambda p: p[:, 2] < 84, "crin", nom="jambes")
    apply_mod(q, "DECIMATE", ratio=.35)
    o.append(tag(ecorche(tailler(q, 4.5, .85, 14, 4)), "auto"))
    q = k.peau(PIED + TIBIA, lambda p: p[:, 2] < 14, "crin", nom="pieds")
    apply_mod(q, "DECIMATE", ratio=.45)
    o.append(tag(ecorche(tailler(q, 3.4, .85, 14, 6)), "auto"))
    for c_, t in ((1, "hand_l"), (-1, "hand_r")):
        q = k.peau(MAIN, lambda p, c_=c_: p[:, 0] * c_ > 0, "crin", nom="main")
        apply_mod(q, "DECIMATE", ratio=.5)
        o.append(tag(ecorche(tailler(q, 2.4, .7, 16, 5), 1.05), t))
        for d_ in ("index", "middle", "ring", "pinky", "thumb"):                   # griffes emoussees
            a, b = np.array(j(d_ + "_02", 1), float), np.array(j(d_ + "_03", 1), float)
            e_ = unit(b - a)
            q = pointe([b + e_ * 1.2, b + e_ * 3.2, b + e_ * 5.2 + (0, 0, -.5)], 1.25, .25, "corneb", 6, 6, None, [.8, 1, .3], 14)
            setV(q, getV(q) * (c_, 1, 1))
            if c_ < 0:
                q.data.flip_normals()
            o.append(tag(net(q, 14), t))
    for x, r_ in ((-3.4, 2.0), (0, 2.3), (3.4, 1.9)):                               # trois ongles larges par pied
        k.membre(net(pointe([(k.e[0] + x * 1.1, k.e[1] - 6.0, 3.4), (k.e[0] + x * 1.25, k.e[1] - 10.0, 2.8), (k.e[0] + x * 1.3, k.e[1] - 13.4, .8)], r_, .3, "corneb", 7, 7, None, [.8, 1, .35], 14), 14), "foot_l")
    # Ecailles sur les bras et les tibias
    g = np.random.default_rng(6)
    for a, b, V_, F_, t, n, k0, k1 in ((k.b, k.c, k.vb, k.A, "lowerarm_l", 10, .10, .80), (k.a, k.b, k.vb, k.A, "upperarm_l", 8, .42, .92), (k.g, k.p, k.vj, k.L, "calf_l", 9, .10, .75)):
        for i in range(n):
            t_ = k0 + (k1 - k0) * (i + .5) / n
            an = g.uniform(-1.1, 1.1)
            ex = A3(.62, -.62, .48) if t != "calf_l" else A3(.35, -1, 0)
            dd = unit(b - a)
            ex = unit(ex - dd * (ex @ dd))
            cr = np.cross(dd, ex)
            c = a + (b - a) * t_
            n_ = ex * math.cos(an) + cr * math.sin(an)
            K_ = np.arange(18, 1, -.3)
            val = V_.at(F_, c + n_ * K_[:, None])
            r0 = K_[np.argmax(val < 0)]
            for q in cabochon(tuple(c + n_ * (r0 + .2)), g.uniform(1.4, 2.5), g.uniform(1.3, 2.1), "ecaille" if i % 3 else "ecaillec", None, tuple(n_), .8, 6):
                k.membre(q, t)
    # Plastron : grandes plaques de ventre, couture au milieu
    Z = [139, 128, 116.5, 105.0, 95.0]
    for s in (1, -1):
        for i in range(4):
            a0, a1 = .02, (.72, .86, .84, .70)[i]
            aa, zz = np.meshgrid(np.linspace(a0, a1, 7) * s, np.linspace(Z[i] - .35, Z[i + 1] + .35, 6))
            zz = zz + 2.4 * np.abs(aa) ** 1.4 * (1 if i < 2 else -.6)
            G = enroule(tv, k.T, (0, -1, 70), (0, -1, 170), aa, (zz - 70) / 100, 1.1, 40, 1.0)
            o.append(tag(tailler(coque(G, "corneb", "ecaillec", (0, 4, 118), 1.0, .8, .25, .16, -.8, 6, 5, False, (1, 1, 1, 1), simple=True, gonfle=.35, angle=16), 5.0, .5, 14, i + 5 * (s > 0)), "auto"))
    S = carapace(o)
    log("carapace")
    # Harnais de bronze qui tient la carapace : deux sangles et une grande coquille au sternum
    for s in (1, -1):
        P = [(s * 23.0, 9.0, 151.0), (s * 20.5, -3.0, 153.5), (s * 17.0, -12.0, 148.5)] + [tuple(tv.onto(k.T, [(s * x, 0, z)], (0, -1, 0), 2.6)[0]) for x, z in ((12.5, 141), (6.0, 134.5))]
        o.append(tag(ruban(P, 2.6, "cuirp", "bronzc", (1, 0, 0), "chest", 0.0, .8, .5, 34, None, 0, 5, (0, 4, 130)), "chest"))
        P = [tuple(tv.onto(k.T, [(s * x, 0, z)], (0, -1, 0), 2.6)[0]) for x, z in ((5.0, 131), (12.0, 122.5), (19.0, 115.5))] + [(s * 27.5, -3.0, 110.5), (s * 29.5, 8.0, 108.5)]
        o.append(tag(ruban(P, 2.2, "cuirp", "bronzc", (0, 0, 1), "chest", 0.0, .8, .5, 34, None, 0, 5, (0, 4, 120)), "chest"))
    c = tv.onto(k.T, [(0, 0, 133.0)], (0, -1, 0), 3.2)[0]
    o += [tag(net(q, 26), "chest") for q in coquille(c, (0, -1, .12), (0, 0, 1), 9.0, "bronzo", "bronzc", 7, .30, .9)]
    o += [tag(net(q, 0 if i == 0 else 20), "chest") for i, q in enumerate(cabochon(tuple(c + (0, -3.6, 1.0)), 2.7, 2.7, "maree", "bronzc", (0, -1, .1), 1.6, 14, .6))]
    # Epaule gauche : trois coquilles de bronze oxyde en ecailles ; epaule droite : une seule, mangee de corail
    for i, (dx, dz, R_, t_) in enumerate(((13.5, -8.0, 12.5, "upperarm_l"), (9.0, -.5, 13.5, "pad_l"), (3.0, 6.5, 13.0, "pad_l"))):
        n_ = unit(A3(.80 - .24 * i, -.42, .42 + .24 * i))
        o += [tag(net(q, 26), t_) for q in coquille(k.a + A3(dx, -1.0, dz) + n_ * 7.4, n_, unit(A3(-.6, 0, 1)), R_, "bronzo", "bronzc", 7, .36, 1.0)]
    n_ = unit(A3(-.50, -.40, .80))
    SR = k.a * (-1, 1, 1)
    o += [tag(net(q, 26), "pad_r") for q in coquille(SR + A3(-5.0, -1.0, 3.0) + n_ * 8.0, n_, unit(A3(.7, 0, .8)), 13.5, "bronzo", "bronzc", 7, .36, 1.0)]
    o += corail(SR + A3(-5.5, -2.5, 14.0), (-.45, -.25, 1), 6.5, 1.7, 21, 3, .7, "pad_r", prof=1)
    o += [balane(SR + A3(-10.5, -5.0, 10.0), (-.6, -.4, .7), 1.8, t="pad_r"), balane(SR + A3(-8.6, -8.0, 7.6), (-.5, -.7, .5), 1.3, t="pad_r")]
    # Avant-bras droit de bronze
    k.membre(fourreau(k.c, k.b, (.10, .84), ([.10, .18, .62, .84], [8.4, 8.8, 10.8, 11.6]), "bronzo", "bronzc", 0, 0, 12, 32, .9, .8, (1, 1), dos=True, nv=9), "lowerarm_l", "r")
    for t_ in (.32, .52, .70):
        k.membre(fourreau(k.c, k.b, (t_ - .025, t_ + .025), ([0, 1], [8.9, 13.1]), "bronzc", None, 0, 0, 4, 30, .5, .3, (0, 0), nv=3), "lowerarm_l", "r")
    k.membre(fourreau(k.c, k.b, (.08, .30), ([.08, .20, .30], [8.0, 8.5, 8.9]), "cuirp", "bronzc", 0, 0, 5, 28, .7, .5, (1, 1), nv=4), "lowerarm_l", "l")
    k.membre(fourreau(k.c, k.b, (.62, .84), ([.62, .75, .84], [10.8, 11.4, 11.4]), "cuirp", "bronzc", 0, 0, 5, 28, .7, .5, (1, 1), nv=4), "lowerarm_l", "l")
    # Ceinture de coquillages, pagne bleu nuit a vagues, tassettes de bronze
    a = np.linspace(-PI, PI, 60, endpoint=False)[None]
    G = enroule(tv, k.T, (0, -1, 80), (0, -1, 120), a, (np.linspace(97.0, 90.5, 5)[:, None] - 80) / 40, 1.6, 40, 1, True)
    o.append(tag(coque(G, "cuirp", "bronzc", (0, -1, 93), 1.0, .6, .2, .14, -.4, 60, 4, True, (1, 1, 0, 0)), "pelvis"))
    for i in range(13):
        an = -1.85 + 3.7 * i / 12
        p = enroule(tv, k.T, (0, -1, 80), (0, -1, 120), np.array([[an]]), np.array([[(93.2 - 80) / 40]]), 3.6, 40, 0)[0, 0]
        n_ = unit(A3(math.sin(an), -math.cos(an), .05))
        if i == 6:
            o += [tag(net(q, 26), "pelvis") for q in coquille(p + n_ * .4, n_, (0, 0, 1), 6.6, "nacre1", "bronzc", 7, .30, .7)]
        elif i % 3 == 1:                                                          # etoile de mer
            e1, e2 = unit(np.cross((0, 0, 1), n_)), A3(0, 0, 1)
            for q in range(5):
                b = q * TAU / 5 + .3 * i
                e_ = e1 * math.cos(b) + e2 * math.sin(b)
                x_ = pointe([p + n_ * .8, p + n_ * .7 + e_ * 2.4, p + e_ * 4.4], 1.35, .35, "crin", 6, 6, (tuple(n_), .7), [1, .85, .4], 20)
                set_col(x_, "peint", np.tile((*(COR * 1.2), 0), (len(x_.data.vertices), 1)).astype(np.float32))
                o.append(tag(net(x_, 20), "pelvis"))
        else:
            o += [tag(net(q, 26), "pelvis") for q in coquille(p, n_, (0, 0, 1), 3.9 if i % 2 else 3.3, ("nacre2", "nacre3", "nacre1")[i % 3], "nacreb", 5, .34, .5)]
    ch = dechire(14, 8, (.2, 3.0), 1)
    f = lambda u, w_: ((u * 2 - 1) * (12.0 + 3.6 * w_), -21.5 - 5.5 * w_ ** 1.1 + .030 * ((u * 2 - 1) * 14) ** 2 + .9 * pli(u * 11 + 1) * w_, 92.0 - (56 - 9 * np.abs(u * 2 - 1) ** 1.6 - ch(u)) * w_)
    o.append(pan(f, "pagne", "bronzc", 22, 24, .7, 1.1, (0, 30, 70), "skirt", .30, (0, 1, 1, 1), "bleum", (.8, .4), 20, 18))
    o.append(jupe([(22.0, 93.0), (25.5, 80), (27.5, 62)], 12, 1.6, "bleum", "bronzc", .9, 0, .88, -1.2, 5, .6, .9, 14, 90, None, None, None, .30))
    for s in (1, -1):                                                             # tassettes : trois lames par hanche
        for i in range(3):
            z0 = 91.0 - 8.6 * i
            aa, zz = np.meshgrid(np.linspace(.72, 1.95, 9) * s, np.linspace(z0, z0 - 11.0, 5))
            r_ = 24.2 + 1.7 * i + (z0 - zz) * .16
            zz = zz - 1.4 * np.cos((np.abs(aa) - 1.33) * 2.4)
            G = np.stack([np.sin(aa) * r_, -1.2 - np.cos(aa) * r_ * .92, zz], 2)
            o.append(tag(coque(G, "bronzo", "bronzc", (0, -1, z0), .9, .8, .25, .2, -.5, 10, 5, False, (1, 1, 1, 1), fil=None, angle=20), "skirt", .06 + .05 * i))
            for x in (.95, 1.72):
                p = A3(math.sin(x * s) * (24.2 + 1.7 * i + 1.5), -1.2 - math.cos(x) * (24.2 + 1.7 * i + 1.5) * .92, z0 - 3.0)
                o.append(tag(net(H.blob(tuple(p), (1.0, 1.0, 1.0), "bronzc", sub=1), 18), "skirt", .06 + .05 * i))
    for i, (x, l) in enumerate(((-15.5, 20), (-18.5, 26), (15.0, 17))):              # filets de coquillages et perles
        y = -21.0 + .030 * x * x * .9
        for q in range(int(l / 3.4)):
            z = 88 - 3.4 * q
            wv = .30 * ((92 - z) / 50) ** 1.4
            p = (x + .5 * math.sin(q), y - 2.5 - .06 * q, z)
            o.append(tag(net(H.blob(p, (1.15, 1.15, 1.3) if q % 3 else (1.8, 1.5, 1.5), ("perle", "nacre2", "bronzc")[q % 3], sub=1), 18), "skirt", wv))
    # Greves de bronze et bandes de jonc
    F = k.L.copy()
    jambiere(k, F, "bronzo", "bronzc", 12, 42, 1.35, 1.4, 1.2, 6.0, .9, fil=(.6, .4))
    for q in coquille(k.g + (.5, -12.6, -1.5), (0, -1, .1), (0, 0, 1), 6.2, "bronzo", "bronzc", 5, .34, .8):
        k.membre(net(q, 26), "calf_l")
    sangles_nettes(k, F, (17, 28), "cuirp", "bronzc", 1.2)
    for q in bandage(k.vj, k.L, k.p, k.g, .06, .20, 3, 2.0, "sable", .6, 4):
        k.membre(q, "calf_l")
    # Bouclier-porte, face vers l'exterieur et le ciel
    b, c = k.b, k.c
    d2 = unit(c - b)
    ext = unit(A3(.74, -.42, .52) - d2 * (A3(.74, -.42, .52) @ d2))
    cot = np.cross(d2, ext)
    m2 = b + (c - b) * .62 + ext * 12.5
    for q in porte_nacre():
        P = getV(q)
        setV(q, m2 + cot * P[:, :1] - d2 * P[:, 1:2] + ext * P[:, 2:])
        if np.linalg.det(np.stack([cot, -d2, ext])) < 0:
            q.data.flip_normals()
        o.append(tag(q, "lowerarm_l"))
    for i, (b_, r_) in enumerate(((3.6, 1.6), (3.85, 1.2), (4.05, 1.0))):              # la mer s'est aussi installee sur la porte
        p = m2 + cot * math.cos(b_) * 28.5 - d2 * math.sin(b_) * 28.5 + ext * 3.0
        o.append(balane(p, ext, r_ * 1.3, t="lowerarm_l"))
    p = m2 + cot * math.cos(.95) * 28.5 - d2 * math.sin(.95) * 28.5 + ext * 2.0
    o += corail(p, ext * .5 + cot * .4 - d2 * .6, 5.5, 1.5, 31, 3, .7, "lowerarm_l", prof=1)
    o += [to_hand(q, -1) for q in trident_maree()]
    log("corps")
    return o, T


def armes_ormond():
    """Les deux armes cote a cote, pour le croquis seul."""
    L = trident_maree()
    for q in porte_nacre():
        P = getV(q)
        setV(q, np.stack([P[:, 2] + 0, P[:, 0] + 52, P[:, 1] + 40], 1))
        L.append(q)
    return L


if __name__ == "__main__":
    point_entree(globals(), 25, armes_ormond, matieres_ormond)
