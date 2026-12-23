"""Outils communs aux champions 70, 76, 77, 78 et 79 (Naima, Gudrun, Sigebert, Moussa, Nacre). Ne contient aucun champion."""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import lot65
from lot65 import *
from h_hilda import chair_ as chairm_
from h_hilda import repere_etoffe, repere_membre
from h_perle import irise, use_

brancher(sys.modules[__name__])
_coque = bd._coque


def axes_main():
    """Ecrit les directions du monde des axes de la main (Z = manche, X = epaisseur, Y = largeur), pour bien pencher les armes."""
    for s, n in ((-1, "droite"), (1, "gauche")):
        O = monde((0, 0, 0), s)[0]
        log("main", n, "origine", np.round(O, 1), *["%s %s" % (a, np.round(monde(q, s)[0] - O, 2)) for a, q in (("X", (1, 0, 0)), ("Y", (0, 1, 0)), ("Z", (0, 0, 1)))])


def vers_main(d, s=-1):
    """Direction du monde -> repere de l'arme."""
    O = monde((0, 0, 0), s)[0]
    R = np.stack([monde(q, s)[0] - O for q in np.eye(3)])
    return R @ np.asarray(d, float)


def pose_axe(L, c, z, x=(0, -1, 0), s=1.0):
    """Pose des pieces dans le monde : leur axe Z suit z, leur epaisseur X regarde x."""
    z = unit(z)
    x = np.asarray(x, float)
    x = unit(x - z * (x @ z))
    R = np.stack([x, np.cross(z, x), z])
    for q in L:
        setV(q, getV(q) @ R * s + np.asarray(c, float))
    return L


# ------------------------------------------------------------------ Cheveux
def onde_(P, amp, pas, ph, n, monte=.25, axe=(0, 1.0, 0)):
    """Trajet qui ondule : la vague grandit de la racine vers la pointe."""
    S = spline(np.asarray(P, float), n)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(S, axis=0), axis=1))])
    T_ = unit(np.gradient(S, axis=0))
    o = unit(S - np.stack([0 * s, 0 * s + 2.0, S[:, 2]], 1))                        # vers l'exterieur du corps
    u = unit(np.cross(T_, o))
    k = np.clip((s / s[-1] - .10) / monte, 0, 1)
    a = s / pas * TAU + ph
    return S + u * (np.sin(a) * amp * k)[:, None] + o * (np.cos(a * 1.0 + .7) * amp * .45 * k)[:, None]


def tombee(v, az, p, fin, raie=0.0, seed=None, l0=.4, l1=1.6, large=1.0, recul=0.0, haut=1.0):
    """Trajet d'une meche libre : de la raie (p = 0 front .. 1 sommet arriere) au cote az (degres, 0 = devant, + = gauche), puis chute jusqu'au point fin."""
    a = math.radians(az)
    s, c = math.sin(a), -math.cos(a)
    d0 = A3(raie * .1, -.62 + 1.05 * p, 1.0 * haut)
    q = sur_crane(v, v.nu, [d0, d0 * .5 + A3(s * .62, c * .45, .62), (s * 1.0, c * .95, .22), (s * 1.0, c, -.42)], l0, l1, n=7)
    b = q[-1]
    f = np.asarray(fin, float)
    m1 = b + A3(s * 1.2 * large, c * .9 + recul * .3, -4.5)
    m2 = b * .45 + f * .55 + A3(s * 1.4 * large, recul, 0)
    return np.vstack([q, [m1, m2, f]])


def meche_o(P, w, c, bout, amp=1.0, pas=9.0, ph=0.0, n=18, larg=(.35, .9, 1.0, 1.05, .95, .75, .45, .04), ep=.45, vrille=.0, t="hair", lueur=0.0):
    return tag(meche4(onde_(P, amp, pas, ph, n), w, c, bout, n, larg, None, (0, 1.0, 168), ep=ep, vrille=vrille, lueur=lueur), t)


# ------------------------------------------------------------------ Tatouages geometriques (Toile : X -9..9 autour du membre, Z 12.5..-13.5 le long)
def frise(t, z0, z1, genre, n=9, dx=0.0, ep=.10):
    """Une bande de motif entre deux hauteurs. Rend un masque 0..1."""
    X, Z, px = t.X + dx, t.Z, t.px * 1.4
    h = z1 - z0
    v = (Z - z0) / h
    dans = np.clip(np.minimum(Z - z0, z1 - Z) / px + .5, 0, 1)
    u = (X + 9) / 18 * n % 1.0
    l = 18.0 / n
    cou = lambda d: np.clip(.5 - d / px, 0, 1)
    if genre == "plein":
        return dans
    if genre == "dents":                                                             # triangles pleins
        return dans * cou((v - (1 - np.abs(2 * u - 1))) * h * .7)
    if genre == "dents_":                                                            # retournes
        return dans * cou(((1 - v) - (1 - np.abs(2 * u - 1))) * h * .7)
    if genre == "chevron":
        q = (v * 3 + np.abs(2 * u - 1)) % 1.0
        return dans * cou((np.abs(q - .5) - .24) * h / 3)
    if genre == "losange":
        r = np.abs(2 * u - 1) + np.abs(2 * v - 1)
        return dans * np.maximum(cou((np.abs(r - .82) - .13) * l * .5), cou((r - .38) * l * .5))
    if genre == "traits":
        return dans * cou((np.abs(u - .5) - .22) * l)
    if genre == "lames":                                                             # feuilles dressees : les cinq soeurs
        w = .46 * np.maximum(np.sin(np.clip(v, 0, 1) * PI), 0) ** .8 * (1.15 - .5 * v)
        return dans * np.maximum(cou((np.abs(u - .5) - w) * l) * (1 - cou((np.abs(u - .5) - .05) * l)), 0)
    if genre == "grille":
        return dans * np.maximum(cou((np.abs(u - .5) - .40) * -l), cou((np.abs((v * 3) % 1 - .5) - .38) * -h / 3))
    return dans * 0


def motif_frises(nom, L, res=1024):
    """Etoffe imprimee a la planche : L = [(z0, z1, genre, n, valeur)] en 0..1 ; se repete dans les deux sens."""
    y, x = np.meshgrid((np.arange(res) + .5) / res, (np.arange(res) + .5) / res, indexing="ij")

    class T_:
        X, Z, px = x * 18 - 9, y * 18, 18.0 / res
    g = np.random.default_rng(4)
    A = np.zeros((res, res))
    for z0, z1, genre, n, v in L:
        A = np.maximum(A, frise(T_, z0 * 18, z1 * 18, genre, n) * v)
    grain = sum(np.sin(TAU * (a * x + b * y) + c) for a, b, c in zip(g.integers(-40, 40, 9), g.integers(-40, 40, 9), g.uniform(0, 6, 9))) / 9
    return motif(nom, (A * (1 - .55 * sstep(.25, .55, grain))).astype(np.float32))    # encre qui manque par endroits


# ------------------------------------------------------------------ Etoffes
def pantalon(k, mat, bas, R, plis=7, creux=1.0, fronce=((.05, .07, 40, 1.0), (.34, .1, 26, .8)), seed=3, m=58, nv=28, n=30, haut=(.4, 0, 0)):
    """Jambe ample autour de l'axe cheville-hanche. Rend la piece (cote gauche) et ses deux bouts, pour y coudre des pieces avant de la poser."""
    a, b = k.p + (0, 0, bas), k.h + haut
    return fourreau(a, b, (0, 1), R, mat, None, plis, creux, n, m, fronce=fronce, seed=seed, nv=nv), a, b


def bassin(k, mat, z0=80, z1=104, gonfle=1.2, ratio=.35, plis=.35, seed=1):
    """Haut de pantalon qui ferme les hanches, avec quelques plis."""
    g = np.random.default_rng(seed).uniform(0, TAU, 3)
    q = k.peau(TRONC + CUISSE, lambda p: (p[:, 2] < z1) & (p[:, 2] > z0), mat, nom="bassin")
    P, N = getV(q), getN(q)
    a = np.arctan2(P[:, 0], -P[:, 1])
    setV(q, P + N * (gonfle + plis * np.sin(a * 9 + P[:, 2] * .35 + g[0]) + plis * np.sin(P[:, 2] * 1.1 + a * 3 + g[1]))[:, None])
    apply_mod(q, "DECIMATE", ratio=ratio)
    repere_etoffe(q)
    return tag(net(q, 26), "auto")


def anneau_corde(v, D, z, r, mat, off=.6, tilt=0.0, ph=0.0, vague=0.0, nv=0, tours=None, n=72, seg=5, t="belly", ax=-1.2, brins=2):
    """Corde torsadee qui fait le tour du tronc."""
    TH = np.linspace(-PI, PI, 49)
    Z = z + tilt * np.sin(TH + ph) + vague * np.sin(TH * nv)
    G = enroule(v, D, (0, ax, 70), (0, ax, 160), TH[None], ((Z - 70) / 90)[None], off, 30, 0)[0]
    G[:, :2] = flou(G[:, :2], 1.2, 0, False)
    G[-1] = G[0]
    return [tag(q, t) for q in corde(G, r, mat, tours, n, brins, seg)]


# ------------------------------------------------------------------ Betes
def rayons(v, D, C, N, off=0.0, far=45.0, pas=.35):
    """Dernier point du volume rencontre en venant du dehors le long de N depuis C (rend la distance)."""
    C, N = np.broadcast_arrays(np.asarray(C, float), unit(np.asarray(N, float)))
    K = np.arange(far, 0, -pas)
    W = v.at(D, (C[..., None, :] + N[..., None, :] * K[:, None]).reshape(-1, 3)).reshape(*C.shape[:-1], len(K))
    i = np.maximum(np.argmax(W < 0, -1), 1)
    a, b = np.take_along_axis(W, (i - 1)[..., None], -1)[..., 0], np.take_along_axis(W, i[..., None], -1)[..., 0]
    return K[i - 1] - pas * np.clip(a / (a - b + 1e-6), 0, 1) + off


def peint(o, f, lueur=0.0):
    """Comme pelage, mais f recoit les positions de la piece telles quelles (repere local de la tete)."""
    V = getV(o)
    C = np.clip(f(V), 0, 1)
    set_col(o, "peint", np.concatenate([C, np.full((len(C), 1), lueur)], 1).astype(np.float32))
    return o


def grosse_betes(k, ajouts, lo=(-50, -44, 74), hi=(50, 38, 170), r=12):
    """Tronc agrandi : le corps du mannequin sans les bras, plus une liste (forme, fondu). Installe k.vt et k.T."""
    from h_hilda import niveau
    tv = Vol(lo, hi, .6)
    D = niveau(k.P, k.F, tv.lo, tv.n, tv.h, r)
    d = unit(k.b - k.a)
    D = smax(D, -tv.full(mir(limb([k.a + d * 10.0, k.b, k.c], [13, 13, 13], 3))), 1.0).astype(np.float32)
    for q, f in ajouts:
        D = smin(D, tv.full(q), f).astype(np.float32)
    k.vt, k.T = tv, D
    return tv, D


def poil_sphere(v, D, C, n, sens, L, w, c0, c1, seed=1, garde=None, leve=.22, far=22.0, ep=.5):
    """Poil couche seme tout autour d'une tete : n brins, sens(p) = vers ou il se couche. c0, c1 : couleurs ou fonctions de p."""
    g = np.random.default_rng(seed)
    C = np.asarray(C, float)
    i = np.arange(n) + .5
    z, a = 1 - 2 * i / n, i * 2.39996
    N = np.stack([np.cos(a) * np.sqrt(1 - z * z), np.sin(a) * np.sqrt(1 - z * z), z], 1)
    P = C + N * rayons(v, D, C, N, 0, far)[:, None]
    K = []
    for p, e in zip(P, N):
        if garde and not garde(p):
            continue
        t = np.asarray(sens(p), float)
        t = unit(t - e * (t @ e) + g.normal(0, .10, 3))
        l = (L(p) if callable(L) else L) * g.uniform(.75, 1.25)
        a0, a1 = (np.asarray(q(p) if callable(q) else q, float) for q in (c0, c1))
        a0 = a0 * g.uniform(.75, 1.25)
        K.append(([p - t * l * .12 - e * .25, p + t * l * .32 + e * l * leve * .55, p + t * l * .70 + e * l * leve * .85, p + t * l + e * l * leve * .45], w * g.uniform(.75, 1.25), a0, a0 + (a1 - a0) * g.uniform(.35, 1), e))
    return poils(K, ep)


def sabot_(k, c0, c1, corne="corne", s=1.0, fer=None, poil=(5.0, 7.0)):
    """Pied fourchu : boulet fourni, deux onglons a pans, ergots ; fer = bande de metal clouee au bas."""
    a = k.p
    v = Vol((a[0] - 13, -22, -.5), (a[0] + 14, 15, 26), .34)
    w = v.new()
    w.add(limb([a + A3(0, .6, 15), a + A3(0, .4, 6), (a[0], a[1] - 1.0, 7.4)], [5.7 * s, 5.1 * s, 5.5 * s]))
    fur = v.mesh(np.maximum(w.D, 5.6 - v.Z + .10 * v.Y).astype(np.float32), M["crin"], 1300)
    L = [(net(peint(tailler(fur, 2.2, .6, 18, 4), lambda p: np.tile(np.asarray(c0, float), (len(p), 1))), 24), "calf_l")]
    for dx, y1 in ((-2.85 * s, -12.0 * s), (2.85 * s, -12.8 * s)):
        q = v.new()
        q.add(limb([(a[0] + dx * .92, a[1] + 1.6, 5.2), (a[0] + dx, -5.0, 4.8), (a[0] + dx * 1.18, y1, 1.9)], [4.2 * s, 4.3 * s, 2.4 * s]))
        F_ = smax(np.maximum(q.D, .05 - v.Z), ((v.X - a[0]) * (-1 if dx > 0 else 1) + .28).astype(np.float32) * np.ones(v.n, np.float32), .5)
        F_ = np.maximum(F_, v.Z - (8.6 + .25 * v.Y))
        L.append((net(tailler(v.mesh(F_.astype(np.float32), M[corne], 620), 2.6, .8, 16, 2), 20), "foot_l"))
        if fer:                                                                    # bande de metal autour de l'onglon
            q2 = np.maximum(np.maximum(F_ - .55, v.Z - 3.0), 1.2 - v.Z)
            L.append((net(v.mesh(q2.astype(np.float32), M[fer], 420), 24), "foot_l"))
        L.append((net(pointe([(a[0] + dx * .7, a[1] + 5.6 * s, 7.4), (a[0] + dx * .8, a[1] + 7.2 * s, 5.0), (a[0] + dx * .8, a[1] + 6.8 * s, 2.8)], 1.3, .1, corne, 7, 6, None, [1, .9, .1]), 22), "foot_l"))
    g = np.random.default_rng(8)
    K = []
    for i in range(3):
        for j_ in range(18):
            t = (j_ + .5 * (i % 2)) * TAU / 18
            n = A3(math.sin(t), -math.cos(t), 0)
            p = A3(a[0], a[1] - 1.0, 11.8 - 1.7 * i) + n * A3(4.8, 5.1, 0) * s
            l = g.uniform(*poil) * (1.25 if n[1] > .4 else 1)
            c = np.asarray(c0, float) * g.uniform(.8, 1.3)
            K.append(([p + (0, 0, .8), p + n * 1.3 - (0, 0, l * .3), p + n * 2.0 - (0, 0, l * .68), p + n * 1.6 - (0, 0, l)], 1.2, c, c + (np.asarray(c1, float) - c) * g.uniform(.3, .9), n))
    L.append((poils(K), "foot_l"))
    return L


def pointe_ferree(P, r, mat, bague_="or_", T=(.35, .62), prof=(1, 1.02, .78, .04), n=14, seg=8, casse=None, plat=None):
    """Defense ou corne simple : pointe courbe, bagues de metal ; casse = part gardee, chaussee de metal."""
    S = spline(np.asarray(P, float), 40)
    if casse:
        S = S[:int(40 * casse)]
    L = [net(pointe([tuple(q) for q in S[np.linspace(0, len(S) - 1, 7).astype(int)]], r, r * .55 if casse else .05, mat, n, seg, plat, [1, 1, .9, .8] if casse else list(prof)), 22)]
    R = lambda t: r * float(np.interp(t, np.linspace(0, 1, len(prof)), prof))
    for t in T:
        i = int(t * 39)
        if i >= len(S) - 1:
            continue
        d = unit(S[i + 1] - S[i - 1])
        q = R(t)
        L.append(net(tube([S[i] - d * .85, S[i] - d * .6, S[i] + d * .6, S[i] + d * .85], [q * 1.04, q * 1.26, q * 1.26, q * 1.04], 10, M[bague_]), 22))
    if casse:
        d = unit(S[-1] - S[-3])
        q = r * .82
        L.append(net(tube([S[-1] - d * 1.6, S[-1] - d * 1.2, S[-1] + d * .5, S[-1] + d * 1.5], [q * 1.1, q * 1.3, q * 1.1, .1], 10, M[bague_]), 22))
    return L


def miroir_(q, t):
    """Retourne une piece de droite a gauche (poing, main) et lui donne sa nouvelle etiquette."""
    setV(q, getV(q) * (-1, 1, 1))
    q.data.flip_normals()
    bpy_normales(q)
    return tag(net(q, 24), t)


def trace_sur(o, A, B_, TH, T, off=.3, loin=60.0):
    """Points poses sur le vrai relief d'une piece, autour de l'axe A-B : TH = angles (0 devant, + dehors), T = hauteur 0..1."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    b = BVHTree.FromPolygons([tuple(p) for p in getV(o)], [tuple(p.vertices) for p in o.data.polygons])
    A, B_ = np.asarray(A, float), np.asarray(B_, float)
    d, f, l = repere(A, B_)
    P = []
    for th, t in zip(np.asarray(TH, float).ravel(), np.asarray(T, float).ravel()):
        c = A + (B_ - A) * t
        r = f * math.cos(th) + l * math.sin(th)
        q = b.ray_cast(Vector(c + r * loin), Vector(-r))[0]
        P.append((np.array(q) if q is not None else c + r * 14) + r * off)
    return np.array(P)


def eclair_(p, q, amp=1.6, r=.24, mat="etin", n=7, seed=1, fourche=True):
    """Petit eclair casse entre deux points, avec une branche."""
    g = np.random.default_rng(seed)
    p, q = np.asarray(p, float), np.asarray(q, float)
    t = np.linspace(0, 1, n)
    P = p + (q - p) * t[:, None] + g.uniform(-amp, amp, (n, 3)) * np.sin(t * PI)[:, None] ** .5
    L = [net(tube(P, r * np.interp(t, [0, .2, .8, 1], [.3, 1, .8, .1]), 4, M[mat]), 0)]
    if fourche:
        i = n // 2
        e = P[i] + (q - p) * .28 + g.uniform(-amp, amp, 3) * 1.6
        L.append(net(tube([P[i], (P[i] + e) / 2 + g.uniform(-amp, amp, 3) * .5, e], [r * .7, r * .5, r * .1], 4, M[mat]), 0))
    return L


def corne_spirale(s, C, ph0, ph1, R0, R1, x0, x1, r0, mat, n=84, seg=9, stries=26, relief=.075, incl=0.0):
    """Corne de belier : enroulee sur le cote de la tete. Rend la piece, le trajet et les rayons."""
    t = np.linspace(0, 1, n)
    a = ph0 + (ph1 - ph0) * t
    R = R0 + (R1 - R0) * t ** .9
    P = np.stack([s * (x0 + (x1 - x0) * t ** 1.15), C[1] + np.sin(a) * R, C[2] + np.cos(a) * R - incl * np.sin(a) * R], 1)
    r = r0 * np.interp(t, [0, .10, .45, .80, .95, 1], [.86, 1.0, .80, .46, .20, .03])
    u = (t * stries) % 1.0
    q = tube(P, r * (1 + relief * (1 - u) ** 1.5 * np.interp(t, [0, .85, 1], [1, .8, 0])), seg, M[mat])
    return fixe(net(q, 26)), P, r


def touffes(q, n, L, w, c0, c1, seed=1, boucle=True, garde=None, leve=.35, ep=.5, serre=1.6):
    """Frisettes en virgule (boucle) ou poils courts couches vers le bas, semes sur une toison : elle ne ressemble plus a des billes."""
    g = np.random.default_rng(seed)
    V, N = getV(q), getN(q)
    c0, c1 = np.asarray(c0, float), np.asarray(c1, float)
    K, pris = [], np.zeros((0, 3))
    for i in g.permutation(len(V)):
        p, e = V[i], N[i]
        if len(K) >= n:
            break
        if (garde and not garde(p)) or (len(pris) and np.min(((pris - p) ** 2).sum(1)) < serre ** 2):
            continue
        pris = np.vstack([pris, p])
        l = L * g.uniform(.75, 1.25)
        if boucle:
            t = unit(np.cross(e, g.normal(size=3)))
            b = np.cross(e, t)
            P = [p + (t * math.cos(a) + b * math.sin(a)) * l * r_ + e * h_ for a, r_, h_ in ((0, .46, -.30), (1.75, .42, .16), (3.4, .36, .20), (5.0, .20, .26))]      # virgule couchee sur la boucle
        else:
            t = A3(0, 0, -1) + g.normal(0, .28, 3)
            t = unit(t - e * (t @ e))
            P = [p - t * l * .1 - e * .3, p + t * l * .30 + e * l * leve * .55, p + t * l * .70 + e * l * leve * .70, p + t * l + e * l * leve * .30]
        a = c0 * g.uniform(.75, 1.3)
        K.append((P, w * g.uniform(.75, 1.25), a, a + (c1 - a) * g.uniform(.3, 1), e))
    return poils(K, ep)


def fourrure(P, base, faces, rangs_, tour_, L, w, c0, c1, seed=1, t="chest", larg=(.6, 1, 1, .6), h=.62, mat="crin", dehors=.55, ep=.42):
    """Rouleau de fourrure : un boudin bossele et des poils courts couches qui se recouvrent, creux sombres et pointes claires. Rend [boudin, poils]."""
    g = np.random.default_rng(seed)
    c0, c1 = np.asarray(c0, float), np.asarray(c1, float)
    S = spline(np.asarray(P, float), 80)
    R_ = np.interp(np.linspace(0, 1, 80), np.linspace(0, 1, len(larg)), larg) * base
    m = base + 4
    v = Vol(S.min(0) - m, S.max(0) + m, h)
    w_ = v.new()
    w_.add(limb([tuple(p) for p in S[::4]], list(R_[::4] - .5)))
    D = w_.D - (.55 * np.sin(v.X * .55 + seed) * np.sin(v.Y * .60 + 1.3) * np.sin(v.Z * .70 + .4))
    o = v.mesh(D.astype(np.float32), M[mat], faces)
    peint(o, lambda p: np.tile(c0 * .75, (len(p), 1)) * (1 + .22 * np.sin(p @ A3(.9, .7, 1.1)))[:, None])
    T = unit(np.gradient(S, axis=0))
    K = []
    for i in range(rangs_):
        for j_ in range(tour_):
            q = np.clip((i + .5 * (j_ % 2) + g.uniform(.05, .5)) / rangs_, .004, .996) * 79
            k = int(q)
            p = S[k] + (S[min(k + 1, 79)] - S[k]) * (q - k)
            r = float(np.interp(q, np.arange(80), R_))
            u = unit(np.cross(T[k], (.1, .2, 1)))
            a = TAU * (j_ + g.uniform(-.25, .25)) / tour_
            d = u * math.cos(a) + np.cross(T[k], u) * math.sin(a)
            bas = A3(0, 0, -1) + unit(A3(p[0], p[1], 0) + 1e-6) * dehors + T[k] * (.45 * math.sin(q * .55 + a) + g.normal(0, .16))
            y = bas - d * (bas @ d)
            if np.linalg.norm(y) < .25:
                y = y + np.cross(d, T[k]) * .4
            y = unit(y)
            l = L * g.uniform(.75, 1.3)
            z = p + d * r
            f = l * l / (2 * r)                                                     # le poil suit le rond du boudin
            c = c0 * g.uniform(.8, 1.3)
            K.append(([z - y * l * .15 - d * .3, z + y * l * .32 + d * .75, z + y * l * .70 + d * (.80 - f * .34), z + y * l + d * (.55 - f * .62)], w * g.uniform(.8, 1.25), c, c + (c1 - c) * g.uniform(.55, 1.0), d))
    return [tag(fixe(net(o, 60)), t), tag(brins(K, ep, mat), t)]


def brins(K, ep=.42, mat="crin", larg=(.70, 1.0, .80), angle=70):
    """Poils couches, 10 triangles chacun : deux pans et une arete douce, pas de dessous (il est colle a la peau). Meme liste que poils."""
    V, F, C, DD = [], [], [], []
    for P, w, c0, c1, d in K:
        P, d = np.asarray(P, float), np.asarray(d, float)
        T = unit(np.gradient(P, axis=0))
        O = unit(d[None] - T * (T @ d)[:, None])
        S_ = np.cross(T, O)
        o0 = len(V)
        c0, c1 = np.asarray(c0, float), np.asarray(c1, float)
        for i in range(3):
            q = w * larg[i]
            V += [P[i] - S_[i] * q, P[i] + O[i] * q * ep, P[i] + S_[i] * q]
            c = c0 + (c1 - c0) * (0, .45, .9)[i]
            C += [c * .84, c * 1.06, c * .92]
        V.append(P[3])
        C.append(c1)
        DD += [d] * 10
        for i in range(2):
            a, b = o0 + i * 3, o0 + i * 3 + 3
            F += [(a, a + 1, b + 1, b), (a + 1, a + 2, b + 2, b + 1)]
        F += [(o0 + 6, o0 + 7, o0 + 9), (o0 + 7, o0 + 8, o0 + 9)]
    o = mesh("brins", np.array(V), F, M[mat])
    if (np.einsum("ij,ij->i", getN(o), np.array(DD)) > 0).mean() < .5:
        o.data.flip_normals()
    set_col(o, "peint", np.concatenate([np.clip(np.array(C), 0, 1), np.zeros((len(C), 1))], 1).astype(np.float32))
    return fixe(net(o, angle))


def boucles(P, base, faces, n, R, r, c0, c1, seed=1, t="chest", larg=(.6, 1, 1, .6), h=.60, mat="crin", tours=1.30, bas_=-.55, serre=1.28, teinte=None, garde=None):
    """Laine d'astrakan : un boudin sombre couvert de boucles en colimacon, chacune un vrai rouleau de laine. Rend [boudin, boucles]."""
    g = np.random.default_rng(seed)
    c0, c1 = np.asarray(c0, float), np.asarray(c1, float)
    S = spline(np.asarray(P, float), 80)
    R_ = np.interp(np.linspace(0, 1, 80), np.linspace(0, 1, len(larg)), larg) * base
    m = base + 3
    v = Vol(S.min(0) - m, S.max(0) + m, h)
    w_ = v.new()
    w_.add(limb([tuple(p) for p in S[::4]], list(R_[::4])))
    o = v.mesh(w_.D, M[mat], faces)
    peint(o, lambda p: np.tile(c0, (len(p), 1)) * (1 + .22 * np.sin(p @ A3(.9, .7, 1.1)))[:, None])
    V, N = getV(o), getN(o)
    C, D_ = np.zeros((0, 3)), []
    T_ = o.data
    T_.calc_loop_triangles()
    tr = np.array([q.vertices[:] for q in T_.loop_triangles])
    ar = np.linalg.norm(np.cross(V[tr[:, 1]] - V[tr[:, 0]], V[tr[:, 2]] - V[tr[:, 0]]), axis=1)
    k = g.choice(len(tr), 5000, p=ar / ar.sum())
    u = g.dirichlet((1, 1, 1), 5000)
    a = (V[tr[k]] * u[..., None]).sum(1)
    b = unit((N[tr[k]] * u[..., None]).sum(1))
    for p, e in zip(a, b):
        if len(C) >= n:
            break
        if e[2] < bas_ or (garde and not garde(p)) or (len(C) and np.min(((C - p) ** 2).sum(1)) < (serre * R) ** 2):
            continue
        C = np.vstack([C, p])
        D_.append(e)
    s = np.linspace(0, 1, 10)
    A_ = np.radians((-20, 52, 128, 200))                                            # demi-rond : le dessous ne se voit pas
    VV, F, K, DD = [], [], [], []
    for p, e in zip(C, D_):
        x = unit(np.cross(e, g.normal(size=3)))
        y = np.cross(e, x) * (1 if g.random() < .5 else -1)
        q = R * g.uniform(.82, 1.18)
        th = s * TAU * tours * g.uniform(.85, 1.1)
        rh = q * (1.0 - .82 * s ** .9)
        Q = p + x * (np.cos(th) * rh)[:, None] + y * (np.sin(th) * rh)[:, None] + e * (-.25 * r + 1.05 * r * s ** .9 - .5 * (1 - s) ** 2 * r)[:, None]
        rr = r * q / R * np.interp(s, [0, .10, .30, .7, 1], [.18, .70, 1.0, .95, .42])
        TT = unit(np.gradient(Q, axis=0))
        B1 = unit(np.cross(TT, np.tile(e, (10, 1))))
        B2 = np.cross(B1, TT)
        o0 = len(VV)
        c = c0 + (c1 - c0) * g.uniform(.25, .75)
        for i in range(10):
            for j_, z in enumerate(A_):
                VV.append(Q[i] + B1[i] * math.cos(z) * rr[i] + B2[i] * math.sin(z) * rr[i])
                K.append((c * (.72 + .55 * s[i]) + (c1 - c0) * .30 * s[i]) * (1.18 if j_ in (1, 2) else .45))
                DD.append(e)
        for i in range(9):
            for j_ in range(3):
                a_ = o0 + i * 4 + j_
                F.append((a_, a_ + 1, a_ + 5, a_ + 4))
    B_ = mesh("boucles", np.array(VV), F, M[mat])
    if (np.einsum("ij,ij->i", getN(B_), np.array(DD)) > 0).mean() < .5:
        B_.data.flip_normals()
    set_col(B_, "peint", np.concatenate([np.clip(np.array(K), 0, 1), np.zeros((len(K), 1))], 1).astype(np.float32))
    L = [o, B_]
    if teinte:
        L = [teinte(q) for q in L]
    return [tag(fixe(net(q, 75)), t) for q in L]
