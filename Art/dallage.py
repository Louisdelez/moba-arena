"""Sols modernes, raccordables : grandes dalles calmes a joints fins, terre lissee, herbe, sous-bois et roche repeints.

Lancer : blender -b --factory-startup -P Art/dallage.py -- dalles dallesb terre herbe sousbois roche        (MOBA_RES=1024 pour un essai rapide)
Regle : la grande forme d'abord. Une dalle = un aplat, un chanfrein net, un liseré clair ; les accidents sont rares et francs.
Sorties : T_<nom>_C (couleur + hauteur dans alpha) et T_<nom>_N (relief).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from blib import *

RES = int(os.environ.get("MOBA_RES", "4096"))
TAU = 2 * math.pi


def col(*c):
    return np.array(c, np.float32)


def lerp(a, b, t):
    t = np.asarray(t, np.float32)
    return a + (b - a) * (t[..., None] if np.ndim(a) == 1 or np.ndim(b) == 1 or np.ndim(a) == 3 else t)


def agrandit(A, n):
    """Agrandissement periodique lisse d'une grille carree."""
    m = A.shape[0]
    x = (np.arange(n) + .5) * m / n - .5
    i, f = np.floor(x).astype(int), (x - np.floor(x)).astype(np.float32)
    f = f * f * (3 - 2 * f)
    B = A[i % m] * (1 - f)[:, None] + A[(i + 1) % m] * f[:, None]
    return (B[:, i % m] * (1 - f) + B[:, (i + 1) % m] * f).astype(np.float32)


def bruit(freq, octv=3, seed=0, ridged=False):
    """Bruit periodique ; calcule a la definition juste utile."""
    n = min(RES, max(256, int(2 ** math.ceil(math.log2(freq * 2 ** (octv - 1) * 6)))))
    a = (np.arange(n) + .5) / n
    X, Y = np.meshgrid(a, a)
    P = np.stack([X, Y, np.zeros_like(X)], -1).reshape(-1, 3)
    return agrandit(fbm(P * freq, octv, seed, freq, .5, ridged).reshape(n, n), RES)


def flou(A, px):
    if A.ndim == 3:
        return np.stack([flou(A[:, :, k], px) for k in range(A.shape[2])], 2)
    f = np.fft.fftfreq(A.shape[0])
    g = np.exp(-2 * (math.pi * px) ** 2 * f ** 2)
    return np.fft.irfft2(np.fft.rfft2(A) * g[:, None] * g[:A.shape[1] // 2 + 1], A.shape).astype(np.float32)


def sites(n, seed, jeu=.36, detente=2):
    """Centres de dalles periodiques, en rangees decalees, un peu detendus pour eviter les eclats."""
    r = np.random.default_rng(seed)
    g = np.stack(np.meshgrid(np.arange(n), np.arange(n)), -1).reshape(-1, 2).astype(float)
    g[:, 0] += .5 * (g[:, 1] % 2)
    p = np.mod((g + .5 + r.uniform(-jeu, jeu, g.shape)) / n, 1)
    q = r.uniform(0, 1, (12000, 2))
    for _ in range(detente):
        d = np.mod(q[:, None] - p[None] + .5, 1) - .5
        i = np.argmin((d ** 2).sum(2), 1)
        for k in range(len(p)):
            if (i == k).any():
                p[k] = np.mod(p[k] + d[i == k, k].mean(0) * .5, 1)
    return p


def mosaique(p, wx, wy):
    """Pour chaque texel : numero de la dalle, distance au bord (fraction de tuile), position par rapport au centre, direction du bord."""
    a = (np.arange(RES, dtype=np.float32) + .5) / RES
    X, Y = np.meshgrid(a, a)
    X, Y = X + wx, Y + wy
    b1 = np.full((RES, RES), 9., np.float32)
    I = np.zeros((RES, RES), np.int32)
    for k, (x, y) in enumerate(p.astype(np.float32)):
        d = (np.mod(X - x + .5, 1) - .5) ** 2 + (np.mod(Y - y + .5, 1) - .5) ** 2
        m = d < b1
        b1[m], I[m] = d[m], k
    P = p.astype(np.float32)[I]
    DX, DY = np.mod(X - P[..., 0] + .5, 1) - .5, np.mod(Y - P[..., 1] + .5, 1) - .5
    E = np.full((RES, RES), 9., np.float32)
    NX, NY = np.zeros_like(E), np.zeros_like(E)
    # Seuls les voisins proches bordent une dalle
    D = np.mod(p[None] - p[:, None] + .5, 1) - .5
    for k in range(len(p)):
        m = I == k
        if not m.any():
            continue
        dx, dy = DX[m], DY[m]
        e, nx, ny = np.full(len(dx), 9., np.float32), np.zeros(len(dx), np.float32), np.zeros(len(dx), np.float32)
        for j in np.argsort((D[k] ** 2).sum(1))[1:15]:
            v = D[k, j]
            L_ = float(np.hypot(*v))
            u = v / L_
            q = L_ / 2 - (dx * u[0] + dy * u[1])
            t = q < e
            e, nx, ny = np.where(t, q, e), np.where(t, u[0], nx), np.where(t, u[1], ny)
        E[m], NX[m], NY[m] = e, nx, ny
    return I, E, DX, DY, NX.astype(np.float32), NY.astype(np.float32)


def fissures(I, p, size, choisis, seed, par=2):
    """Fissures brisees : partent du bord d une dalle, avancent par segments droits, s affinent et se ramifient. Renvoie l intensite."""
    r = np.random.default_rng(seed)
    px = size / RES
    F_ = np.zeros((RES, RES), np.float32)
    D = np.mod(p[None] - p[:, None] + .5, 1) - .5

    def trait(a, b, w0, w1, k):
        lo, hi = np.minimum(a, b) - 6, np.maximum(a, b) + 6
        ii, jj = np.arange(int(lo[0] / px), int(hi[0] / px) + 1), np.arange(int(lo[1] / px), int(hi[1] / px) + 1)
        X, Y = (ii + .5)[None] * px, (jj + .5)[:, None] * px
        d = b - a
        t = np.clip(((X - a[0]) * d[0] + (Y - a[1]) * d[1]) / (d @ d + 1e-6), 0, 1)
        e = np.hypot(X - a[0] - t * d[0], Y - a[1] - t * d[1])
        v = np.clip((w0 + (w1 - w0) * t) / px - e / px + .5, 0, 1).astype(np.float32)
        s = np.ix_(jj % RES, ii % RES)
        F_[s] = np.maximum(F_[s], v * (I[s] == k))

    def court(a, an, L_, w, k, fils):
        nb = int(r.integers(4, 7))
        for z in range(nb):
            an += r.normal(0, .42)
            b = a + np.array([math.cos(an), math.sin(an)]) * L_ / nb * r.uniform(.7, 1.3)
            trait(a, b, w * (1 - z / nb) + .35, w * (1 - (z + 1) / nb) + .35, k)
            if fils and r.random() < .42:
                court(b, an + r.choice([-1, 1]) * r.uniform(.6, 1.1), L_ * r.uniform(.25, .45), w * .55 * (1 - z / nb) + .2, k, False)
            a = b
    for k in np.nonzero(choisis)[0]:
        R = np.sort(np.hypot(*D[k].T))[1] * size / 2
        for _ in range(int(r.integers(1, par + 1))):
            q = r.uniform(0, TAU)
            c = p[k] * size
            court(c + np.array([math.cos(q), math.sin(q)]) * R * 1.35, q + math.pi + r.normal(0, .45), R * r.uniform(1.0, 2.0), r.uniform(.8, 1.5), k, True)
    return F_


def ecrit(nom, C, H, size, force=1.0):
    px = size / RES
    gx, gy = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) / (2 * px), (np.roll(H, -1, 0) - np.roll(H, 1, 0)) / (2 * px)
    n = np.stack([-gx * force, -gy * force, np.ones_like(H)], 2)
    n /= np.linalg.norm(n, axis=2)[..., None]
    n[:, :, 1] *= -1
    lo, hi = np.percentile(H, 1), np.percentile(H, 99)
    save_png("T_%s_C" % nom, np.concatenate([np.clip(C, 0, 1), np.clip((H - lo) / (hi - lo + 1e-6), 0, 1)[..., None]], 2), True)
    save_png("T_%s_N" % nom, n * .5 + .5)
    k = max(1, RES // 1024)
    save_png("tile_%s" % nom, np.clip(C, 0, 1)[::k, ::k], True, PREVIEW)
    log("texture", nom, RES, "moyenne", C.mean((0, 1)).round(3), "ecart", round(float((C @ col(.3, .59, .11)).std()), 4))


def eclaire(C, H, size, k=1.0):
    """Lumiere douce peinte : ombre dans les creux, clair sur les aretes ; le reste vient du moteur."""
    px = size / RES
    d1, d2 = H - flou(H, 3.0 / px), H - flou(H, 16 / px)
    c = np.clip(1 + np.clip(d1 / 3.0, -1, 0) * .42 * k + np.clip(d2 / 8, -1, 0) * .36 * k, .3, 1)
    C = C * c[..., None]
    return lerp(C, C * col(.72, .74, 1.08), np.clip((1 - c) * .9, 0, 1)) * (1 + np.clip(d1 / 2.2, 0, 1) * .16)[..., None]


def pierres(size, seed, dens, r0, r1, pal):
    """Pierres plates eparses, a facettes nettes : hauteur, couleur, masque, ombre portee."""
    r = np.random.default_rng(seed)
    px = size / RES
    H, M_, OM = np.zeros((RES, RES), np.float32), np.zeros((RES, RES), np.float32), np.zeros((RES, RES), np.float32)
    C = np.zeros((RES, RES, 3), np.float32)
    nid = r.uniform(0, size, (max(3, dens // 9), 2))
    for i in range(dens):
        R = r0 + (r1 - r0) * r.random() ** 2.6
        x, y = nid[r.integers(len(nid))] + r.normal(0, 46, 2) if r.random() < .72 else r.uniform(0, size, 2)
        k = int(R * 1.7 / px) + 3
        jj, ii = np.meshgrid(np.arange(-k, k + 1), np.arange(-k, k + 1), indexing="ij")
        ix, iy = (int(x / px) + ii) % RES, (int(y / px) + jj) % RES
        X, Y = ii * px, jj * px
        nb = int(r.integers(5, 8))
        an = np.sort(r.uniform(0, TAU, nb)) * .35 + np.arange(nb) * TAU / nb * .65
        e = np.min([R * r.uniform(.72, 1.05) - (X * math.cos(a) + Y * math.sin(a)) for a in an], 0)
        h = np.clip(e / (R * .30), 0, 1) * R * .26 + (X * r.normal(0, .05) + Y * r.normal(0, .05)) * (e > R * .30)
        m = np.clip(e / px + .5, 0, 1)
        c = pal[int(r.integers(len(pal)))] * r.uniform(.85, 1.18)
        t = m > M_[iy, ix] * .5
        H[iy, ix] = np.where(t & (m > 0), h, H[iy, ix])
        C[iy, ix] = np.where((t & (m > 0))[..., None], c * (1 + .16 * np.clip(e / (R * .30), 0, 1) * (e < R * .34))[..., None], C[iy, ix])
        M_[iy, ix] = np.maximum(M_[iy, ix], m)
        OM[iy, ix] = np.maximum(OM[iy, ix], np.clip(1 + e / (R * .5), 0, 1))
    return H, C, M_, OM * (1 - M_)


def crasse(C, H, G, top, E, n2, n3, seed, force=1.0):
    """Sol vecu : voile de poussiere, croutes de terre sechee par-dessus les dalles, zones frottees, piqures."""
    k = bruit(4, 4, seed) + n2 * .45 + np.clip(1 - E / 60, 0, 1) * .30 + n3 * .16
    g1, g2 = bruit(28, 3, seed + 1), bruit(80, 2, seed + 2)
    use = sstep(.10, .30, bruit(10, 3, seed + 3) - k * .4) * top      # frotte par les pas : pierre a nu, griffee
    C = C * (1 + .15 * use + .10 * use * np.sign(g2) * (np.abs(g2) > .16))[..., None]
    pi = sstep(.30, .40, g2 + g1 * .35) * sstep(-.05, .22, bruit(7, 2, seed + 4)) * top
    C, H = C * (1 - .30 * pi)[..., None], H - pi * 1.1
    voile = sstep(.02, .40, k + g1 * .12) * top
    C = lerp(C, C * col(.70, .63, .56) + col(.010, .008, .006), voile * .80 * force)
    cr = sstep(.33, .39, k + g1 * .22 + g2 * .08 - (1 - force) * .2) * top      # croute : bord franc, irregulier
    T = G * (1.02 + g1 * .30 + g2 * .16)[..., None]
    C = lerp(C, T, cr * .93)
    H = np.where(cr > .01, H + cr * (np.maximum(flou(H, 9 * RES / 1024) * .55 + 1.9, 1.0) + g1 * 1.5 + g2 * .7 - H), H)
    return C, H


GRIS = np.array([(.158, .162, .205), (.182, .180, .218), (.142, .148, .192), (.196, .188, .212), (.165, .160, .188)], np.float32)
SOL = [col(.070, .056, .056), col(.118, .092, .082), col(.160, .124, .102)]


def terreau(seed):
    """Terre lisse : trois tons fondus et de larges coups de pinceau."""
    n1, n2, n3 = bruit(4, 4, seed), bruit(11, 3, seed + 1), bruit(34, 2, seed + 2)
    s = n1 + n2 * .45 + n3 * .10
    G = lerp(np.broadcast_to(SOL[0], (RES, RES, 3)), SOL[1], sstep(-.30, .06, s))
    return lerp(G, SOL[2], sstep(.10, .42, s)) * (1 + n3 * .10)[..., None], n1 * 3.5 + n2 * 1.6 + n3 * .5, n1, n2


def dalles(nom="Dalles", seed=5, ruine=.44):
    """Grandes dalles polygonales : aplat par dalle, chanfrein net, joint fin, quelques fissures dessinees."""
    size = 1500.0
    n1, n2, n3 = bruit(3, 3, seed + 10), bruit(9, 3, seed + 11), bruit(40, 2, seed + 12)
    wx, wy = (bruit(4, 2, seed + 13) * 18 + bruit(12, 3, seed + 17) * 9 + bruit(36, 3, seed + 15) * 3.6) / size, (bruit(4, 2, seed + 14) * 18 + bruit(12, 3, seed + 18) * 9 + bruit(36, 3, seed + 16) * 3.6) / size
    p = sites(7, seed, .42, 1)
    p = p[np.random.default_rng(seed + 9).random(len(p)) > .27]      # des dalles manquent a l appel : leurs voisines s etendent
    I, E, DX, DY, NX, NY = mosaique(p, wx, wy)
    E, DX, DY = E * size, DX * size, DY * size
    r = np.random.default_rng(seed)
    nb = len(p)
    if ruine:                                                # une dalle sur deux s'est rompue en grands morceaux
        q = sites(11, seed + 3, .42, 1)
        I2, E2, *_ = mosaique(q, wx * 1.6, wy * 1.6)
        rompu = (r.random(nb) < ruine)[I]
        E2 = E2 * size
    log(nom, "mosaique")
    vieux = np.random.default_rng(seed + 90).uniform(0, 1, nb) ** 2.2      # certaines dalles sont bien plus rongees que d'autres
    jo = np.clip(2.4 + 4.4 * n2 + 6.5 * vieux[I] + 5 * bruit(19, 2, seed + 91), 1.0, 13)
    ch = 5.4                                                 # largeur du chanfrein
    top = sstep(jo - .5, jo + .7, E)
    H = np.clip((E - jo) / ch, 0, 1) * 3.2
    tx, ty, tv = r.normal(0, .014, nb), r.normal(0, .014, nb), r.uniform(-1, 1, nb)
    H = H + top * (DX * tx[I] + DY * ty[I] + n2 * 1.1 + np.random.default_rng(seed + 92).normal(0, 1.5, nb)[I])      # tassees, de travers
    lis = np.exp(-((E - jo - ch * .92) / 1.5) ** 2)            # lisere clair au sommet du chanfrein
    # Coins ebreches : morceaux francs, pris sur le bord
    b = np.maximum(bruit(9, 3, seed + 20) + np.clip(1 - E / 40, 0, 1) * .42, bruit(27, 3, seed + 22) + np.clip(1 - E / 22, 0, 1) * .40)
    ebr = sstep(.44, .455, b) * top * (E < 54)
    H = H - ebr * 3.4
    # Fissures : peu de dalles, trait fin et long, eclairci d'un cote
    fis = fissures(I, p, size, r.random(nb) < .40 + ruine * .35, seed + 21, 3) * top
    if ruine:
        c2 = sstep(1.6, .7, E2) * rompu * top
        pt = (r.random(len(q)) < (.22 if ruine > .3 else 0))[I2] & rompu               # morceau disparu
        H = H + rompu * top * (np.clip(E2 / 4.0, 0, 1) - 1) * 2.6 + rompu * top * r.normal(0, 1.1, len(q))[I2]
        lis = np.maximum(lis, np.exp(-((E2 - 4.2) / 1.3) ** 2) * rompu * .8)
        fis = np.maximum(fis, c2)
        top = top * (1 - pt)
        lis = lis * (1 - pt)
    H = H - fis * 2.6
    # Couleur : une teinte par dalle, un degrade par dalle, tres peu de bruit
    C = GRIS[r.integers(0, len(GRIS), nb)][I] * (1 + .17 * tv[I] + (DX * np.cos(tv * 9)[I] + DY * np.sin(tv * 9)[I]) / 150 * .085)[..., None]
    a = tv * 3
    u, v = DX * np.cos(a)[I] + DY * np.sin(a)[I], -DX * np.sin(a)[I] + DY * np.cos(a)[I]
    m = RES // 2
    st = perlin(np.stack([u[::2, ::2].ravel() / 120, v[::2, ::2].ravel() / 11, I[::2, ::2].ravel() * 3.7], 1), seed).reshape(m, m)      # coups de pinceau dans le sens de la taille
    st = st.repeat(2, 0).repeat(2, 1)
    C = C * (1 + .13 * n1 + .060 * st + .05 * n2 + .025 * n3)[..., None]
    C = lerp(C, C * col(1.16, 1.02, .86), sstep(.02, .40, bruit(3, 3, seed + 30)) * .55)      # nappes plus chaudes
    # Pierre vecue : taches claires et sombres au pinceau, bords polis par les pas, piqures
    m1, m2 = bruit(15, 3, seed + 50), bruit(46, 3, seed + 51)
    C = C * (1 + .13 * sstep(.04, .30, m1 + .4 * m2) - .16 * sstep(.04, .34, .4 * m2 - m1))[..., None]
    C = C * (1 + .20 * sstep(30, 5, E) * sstep(-.05, .22, n2 + m1 * .6))[..., None]
    pi = sstep(.36, .44, bruit(105, 1, seed + 52)) * sstep(-.02, .20, m1)
    C, H = C * (1 - .26 * pi)[..., None], H - pi * .6
    C = C * (.78 + .22 * sstep(0, 52, E + m1 * 26))[..., None]
    C = C + (C * 1.42 + .010 - C) * (lis * top * (1 - ebr) * .62 * sstep(-.12, .22, n2 + n3 * .5))[..., None]
    C = lerp(C, C * col(1.20, 1.17, 1.12), ebr * .7)
    C = C * (1 - .56 * np.clip(fis, 0, 1))[..., None]
    k = max(1, int(1.6 / (size / RES)))
    C = C * (1 + .34 * np.clip(np.roll(fis, (k, k), (0, 1)) - fis, 0, 1))[..., None]
    G, g, g1, _ = terreau(seed + 40)
    mo = sstep(.10 - ruine * .12, .34, bruit(5, 4, seed + 41) + n3 * .08)      # mousse sourde dans certains joints
    vert = lerp(np.broadcast_to(col(.046, .066, .050), (RES, RES, 3)), col(.100, .132, .082), sstep(-.3, .4, n2 + n3 * .3))
    G = lerp(G * .74, vert, mo * .8)
    C = lerp(C, vert, mo * sstep(20, 4, E) * top * .40)
    C, H = crasse(C, H, lerp(np.broadcast_to(SOL[1], (RES, RES, 3)), SOL[2], sstep(-.3, .4, g1)), top, E, n2, n3, seed + 60, .85)
    C = lerp(G, C, top)
    H = np.where(top > .02, H * top + (g * .3 - 1.2) * (1 - top), g * .3 - 1.2)
    if ruine:                                                # la terre et les cailloux occupent les trous
        h, c, mm, om = pierres(size, seed + 7, 150, 5, 22, [col(.150, .150, .185), col(.125, .122, .155), col(.175, .160, .165)])
        mm, om = mm * (1 - top), om * (1 - top)
        C = lerp(C * (1 - .4 * om)[..., None], c, mm)
        H = H + (h - .5) * mm
    ecrit(nom, eclaire(C, H, size, .55), H, size, .8)


def dallesb():
    dalles("DallesB", 19, .55)


def terre():
    """Chemin de terre calme : aplats fondus, plaques de boue a peine fendues, pierres plates groupees."""
    size = 1500.0
    G, g, n1, n2 = terreau(60)
    p = sites(16, 61, .42, 1)
    I, E, *_ = mosaique(p, bruit(8, 3, 62) * .010, bruit(8, 3, 63) * .010)
    E = E * size
    mz = sstep(.06, .30, bruit(4, 3, 64))                    # boue sechee par nappes
    fe = sstep(2.6, .9, E) * mz
    r = np.random.default_rng(65)
    G = G * (1 + mz * r.uniform(-.09, .09, len(p))[I])[..., None]
    G = G + G * (np.exp(-((E - 5) / 2.2) ** 2) * mz * .20)[..., None]
    G = G * (1 - .52 * fe)[..., None]
    H = g * .8 + mz * np.clip(E / 6, 0, 1) * 1.7
    h, c, mm, om = pierres(size, 66, 300, 5, 34, [col(.165, .162, .195), col(.138, .134, .168), col(.190, .172, .172)])
    G = lerp(G * (1 - .42 * om)[..., None], c, mm)
    H = np.where(mm > .5, H * .3 + h + 1.0, H)
    mo = sstep(.20, .36, bruit(6, 4, 67)) * (1 - mm * .6)
    G = lerp(G, lerp(np.broadcast_to(col(.050, .070, .046), (RES, RES, 3)), col(.106, .134, .074), sstep(-.3, .4, n2)), mo * .8)
    ecrit("Terre", eclaire(G, H, size), H, size, .9)


def brins(G, H, size, seed, nb, lg, la, tons, flux, dens, eclat=.55):
    """Brins peints un par un, en touffes : base sombre, pointe claire, couches de bas en haut."""
    r = np.random.default_rng(seed)
    px = size / RES
    for i in range(nb):
        x, y = r.uniform(0, size, 2)
        ix0, iy0 = int(x / px) % RES, int(y / px) % RES
        if r.random() > dens[iy0, ix0]:
            continue
        L_, w = r.uniform(*lg), r.uniform(*la)
        a = flux[iy0, ix0] + r.normal(0, .42)
        k = int(L_ / px) + 3
        jj, ii = np.meshgrid(np.arange(-k, k + 1), np.arange(-k, k + 1), indexing="ij")
        X, Y = ii * px, jj * px
        u, v = X * math.cos(a) + Y * math.sin(a), -X * math.sin(a) + Y * math.cos(a)
        q = u / L_
        v = v - r.normal(0, .16) * L_ * q * q
        e = w * np.clip(1 - q, 0, 1) ** .6 * np.clip(q * 9, 0, 1) - np.abs(v)
        m = np.clip(e / px + .5, 0, 1) * ((q > 0) & (q < 1))
        iy, ix = (iy0 + jj) % RES, (ix0 + ii) % RES
        c = tons[int(r.integers(len(tons)))] * r.uniform(.86, 1.16)
        base = G[iy, ix]
        c = base * .55 + c * .45                              # le brin garde la teinte de sa nappe
        c = c[...] * (.62 + eclat * 1.25 * np.clip(q, 0, 1))[..., None] * (1 + .10 * np.sign(v))[..., None]
        G[iy, ix] = base + (c - base) * (m * .92)[..., None]
        H[iy, ix] = np.maximum(H[iy, ix], m * (.6 + 2.6 * np.clip(q, 0, 1)))
    return G, H


def herbe():
    """Herbe calme : larges nappes fondues, puis touffes de brins dessines. Vert sourd tire vers le bleu."""
    size = 900.0
    n1, n2, n3 = bruit(3, 3, 80), bruit(8, 3, 81), bruit(26, 2, 82)
    s = n1 + n2 * .5 + n3 * .08
    A, B, C_ = col(.040, .066, .046), col(.070, .108, .062), col(.112, .150, .076)
    G = lerp(np.broadcast_to(A, (RES, RES, 3)), B, sstep(-.32, .08, s))
    G = lerp(G, C_, sstep(.12, .50, s)).copy()
    flux = bruit(3, 2, 83) * 5 + 1.2
    d = sstep(-.30, .25, bruit(9, 3, 84))
    H = n1 * 2.5 + n2 * 1.0
    hb = np.zeros_like(H)
    G, hb = brins(G, hb, size, 85, 9000, (13, 26), (1.3, 2.3), [A * 1.25, B, B * 1.1], flux, d * .75 + .12, .42)
    G, hb = brins(G, hb, size, 86, 5200, (15, 32), (1.4, 2.6), [B * 1.15, C_, C_ * col(1.12, 1.05, .85)], flux, d ** 2 * .8, .60)
    H = H + hb
    ecrit("Herbe", eclaire(G, H, size), H, size, .75)


def sousbois():
    """Sol de foret : terre sombre, mousse par nappes, feuilles mortes dessinees et groupees, quelques brindilles."""
    size = 900.0
    G, g, n1, n2 = terreau(90)
    G = (G * col(.80, .84, .90)).copy()
    mo = sstep(.02, .30, bruit(5, 4, 91))
    vert = lerp(np.broadcast_to(col(.040, .062, .046), (RES, RES, 3)), col(.086, .116, .064), sstep(-.35, .4, n2))
    G = lerp(G, vert, mo * .85).copy()
    H = g + mo * 1.2
    px = size / RES
    r = np.random.default_rng(92)
    d = sstep(-.05, .35, bruit(6, 3, 93)) * .85 + .06
    tons = [col(.150, .092, .052), col(.176, .118, .058), col(.118, .070, .052), col(.128, .108, .070), col(.100, .072, .074)]
    for i in range(1500):
        x, y = r.uniform(0, size, 2)
        i0, j0 = int(x / px) % RES, int(y / px) % RES
        if r.random() > d[j0, i0]:
            continue
        L_ = r.uniform(6, 13)
        k = int(L_ * 1.4 / px) + 3
        jj, ii = np.meshgrid(np.arange(-k, k + 1), np.arange(-k, k + 1), indexing="ij")
        a = r.uniform(0, TAU)
        X, Y = ii * px, jj * px
        u, v = X * math.cos(a) + Y * math.sin(a), -X * math.sin(a) + Y * math.cos(a)
        q = np.clip(u / L_, -1, 1)
        e = L_ * r.uniform(.34, .50) * (1 - np.abs(q) ** 1.7) * (1 - .25 * q) - np.abs(v)
        m = np.clip(e / px + .5, 0, 1) * (np.abs(u) < L_)
        om = np.clip(1 + (e + 1.6) / 2.6, 0, 1) * (np.abs(u) < L_ * 1.1) * (1 - m)
        iy, ix = (j0 + jj) % RES, (i0 + ii) % RES
        c = tons[int(r.integers(5))] * r.uniform(.8, 1.2)
        c = c * (1 + .22 * np.sign(v) + .10 * q)[..., None] * (1 - .30 * np.clip(1.2 - np.abs(v) / .6, 0, 1))[..., None]      # deux moities, une nervure
        b = G[iy, ix] * (1 - .38 * om)[..., None]
        G[iy, ix] = b + (c - b) * m[..., None]
        H[iy, ix] = H[iy, ix] * (1 - m * .5) + m * (1.4 + .8 * np.abs(v) / L_ * 2)
    h, c, mm, om = pierres(size, 94, 46, 5, 20, [col(.130, .132, .165), col(.110, .112, .142)])
    G = lerp(G * (1 - .42 * om)[..., None], c, mm)
    H = np.where(mm > .5, H * .3 + h + 1.2, H)
    ecrit("Sousbois", eclaire(G, H, size), H, size, .85)


def roche():
    """Roche taillee en grands pans : chaque pan est un plan franc, avec une arete claire."""
    size = 900.0
    n1, n2, n3 = bruit(3, 3, 100), bruit(10, 3, 101), bruit(40, 2, 102)
    r = np.random.default_rng(103)
    p, q = sites(5, 104, .46, 0), sites(11, 105, .46, 0)
    I, E, DX, DY, *_ = mosaique(p, bruit(5, 3, 106) * .012, bruit(5, 3, 107) * .012)
    J, F_, EX, EY, *_ = mosaique(q, bruit(7, 3, 108) * .008, bruit(7, 3, 109) * .008)
    E, F_ = E * size, F_ * size
    tx, ty = r.normal(0, .16, len(p)), r.normal(0, .16, len(p))
    ux, uy = r.normal(0, .15, len(q)), r.normal(0, .15, len(q))
    H = (DX * tx[I] + DY * ty[I] + EX * ux[J] + EY * uy[J]) * size
    H = H - sstep(7, 0, E) * 7 + r.normal(0, 2.0, len(q))[J] * sstep(0, 3, F_)
    pan = -(tx[I] + ux[J]) * .5 - (ty[I] + uy[J]) * .8           # pan tourne vers la lumiere : plus clair
    C = lerp(np.broadcast_to(col(.112, .114, .152), (RES, RES, 3)), col(.200, .192, .214), sstep(-.30, .30, pan + n1 * .10))
    C = C * (1 + .10 * n1 + .05 * n2 + .025 * n3)[..., None]
    ar = np.exp(-((F_ - 1.4) / 1.2) ** 2) * sstep(-.1, .2, pan) + np.exp(-((E - 7.5) / 1.6) ** 2) * .8
    C = C * (1 + .34 * np.clip(ar, 0, 1) * (.4 + .6 * sstep(-.2, .3, n2)))[..., None]
    C = C * (1 - .62 * sstep(5, .5, E))[..., None]
    mo = sstep(.20, .42, bruit(5, 4, 110)) * .55
    C = lerp(C, col(.060, .080, .056) * (1 + n2 * .5)[..., None], mo)
    ecrit("Roche", eclaire(C, H * .6, size), H * .6, size, 1.0)

# ------------------------------------------------------------------ Voies : dalles peintes, lisibles depuis la camera du jeu
VIOLET = np.array([(.152, .158, .226), (.172, .172, .236), (.138, .148, .212), (.188, .180, .232), (.158, .168, .220), (.178, .165, .212)], np.float32)


def trace(X, Y, pts, w):
    """Trait en relief creux passant par des points : 1 au coeur du trait."""
    e = np.full(X.shape, 1e9, np.float32)
    for (ax, ay), (bx, by) in zip(pts[:-1], pts[1:]):
        dx, dy = bx - ax, by - ay
        k = np.clip(((X - ax) * dx + (Y - ay) * dy) / (dx * dx + dy * dy + 1e-6), 0, 1)
        e = np.minimum(e, np.hypot(X - ax - k * dx, Y - ay - k * dy))
    return np.clip((w - e) / 1.4 + .5, 0, 1).astype(np.float32)


def motifs(k, R):
    """Gravures des anciens : lune, arbre, triskel, oeil, racine. Points en cm autour du centre de la dalle."""
    c = lambda x, y, r, a0=0, a1=360, n=22: [(x + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), y + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    if k == 0:
        return [c(-R * .10, 0, R * .92, 48, 312), c(R * .24, 0, R * .74, 66, 294), c(R * .52, 0, R * .13), [(R * .52, R * .34), (R * .52, R * .62)], [(R * .52, -R * .34), (R * .52, -R * .62)]]      # croissant de lune et son etoile
    if k == 1:
        return [[(0, -R), (0, R * .55)], [(0, -R * .30), (-R * .55, R * .25), (-R * .55, R * .70)], [(0, -R * .30), (R * .55, R * .25), (R * .55, R * .70)], c(0, R * .78, R * .20)]
    if k == 2:
        o = [c(0, 0, R)]
        for q in range(3):
            a = q * 120
            o.append([((R * .10 + R * .72 * u) * math.cos(math.radians(a + 230 * u)), (R * .10 + R * .72 * u) * math.sin(math.radians(a + 230 * u))) for u in np.linspace(0, 1, 16)])
        return o
    if k == 3:
        return [[(-R, 0), (-R * .45, R * .46), (R * .45, R * .46), (R, 0), (R * .45, -R * .46), (-R * .45, -R * .46), (-R, 0)], c(0, 0, R * .24), [(0, R * .66), (0, R)], [(0, -R * .66), (0, -R)]]
    return [[(-R * .7, -R * .8), (0, R * .8), (R * .7, -R * .8)], [(-R * .42, -R * .15), (R * .42, -R * .15)], c(0, R * .10, R * 1.0, 200, 340)]


def voie(nom="Voie", seed=31, ruine=0.0, lum=(-.741, .667), grille=10):
    """Dalles de la voie : tailles inegales, bords peints clair et ombre, eclats francs, gravures, mousse et herbes dans les joints."""
    size = 1500.0
    n1, n2, n3 = bruit(3, 3, seed + 10), bruit(9, 3, seed + 11), bruit(30, 2, seed + 12)
    wx, wy = (bruit(4, 2, seed + 13) * 19 + bruit(13, 3, seed + 17) * 10 + bruit(34, 3, seed + 15) * 4.6) / size, (bruit(4, 2, seed + 14) * 19 + bruit(13, 3, seed + 18) * 10 + bruit(34, 3, seed + 16) * 4.6) / size
    p = sites(grille, seed, .40, 2)
    p = p[np.random.default_rng(seed + 9).random(len(p)) > .24]
    I, E, DX, DY, NX, NY = mosaique(p, wx, wy)
    E, DX, DY = E * size, DX * size, DY * size
    r = np.random.default_rng(seed)
    nb = len(p)
    rang = np.bincount(I.ravel(), minlength=nb)               # surface : les gravures vont sur les plus grandes
    vieux = np.random.default_rng(seed + 90).uniform(0, 1, nb) ** 2      # certaines dalles sont bien plus rongees que d'autres
    jo = np.clip(3.2 + 5.0 * n2 + 8.5 * vieux[I] + 6 * bruit(19, 2, seed + 91) + (1.6 if ruine else 0), 1.5, 17)
    top = sstep(jo - .9, jo + .9, E)
    manque = (r.random(nb) < .05 + ruine * .11)[I]                  # dalles parties : la terre affleure
    casse = (r.random(nb) < .34 + ruine * .36)[I] & ~manque
    q = sites(17, seed + 3, .42, 1)
    I2, E2, _, _, MX, MY = mosaique(q, wx * 1.8, wy * 1.8)
    E2 = E2 * size
    trou = casse & (np.random.default_rng(seed + 4).random(len(q)) < .26 + ruine * .10)[I2]
    top = top * (1 - manque) * (1 - trou * sstep(.5, 2.0, E2))
    log(nom, "mosaique", nb, "dalles")
    tx, ty, tv = r.normal(0, .020, nb), r.normal(0, .020, nb), r.uniform(-1, 1, nb)
    haut = r.normal(0, 2.0, nb)
    H = np.clip((E - jo) / 7.5, 0, 1) ** .8 * 4.4 + haut[I] + DX * tx[I] + DY * ty[I] + n2 * .7
    H = H + casse * (np.clip((E2 - 1.2) / 4.5, 0, 1) - 1) * 3.0
    # Eclats : grands morceaux francs partis des bords
    b = np.maximum(bruit(8, 3, seed + 20) + np.clip(1 - E / 50, 0, 1) * .46, bruit(24, 3, seed + 22) + np.clip(1 - E / 24, 0, 1) * .42)
    ebr = sstep(.42, .435, b) * (E < 66)
    H = H - ebr * 3.2
    fis = fissures(I, p, size, r.random(nb) < .34 + ruine * .2, seed + 21, 1)
    gros = np.clip(flou(fis, 1.1 / (size / RES)) * 2.6, 0, 1)
    joint2 = casse * sstep(2.6, 1.0, E2)
    fis = np.maximum(gros, joint2) * top
    H = H - fis * 3.0
    # Couleur : un ton franc par dalle, de l'ardoise bleue au violet, quelques-unes plus chaudes
    C = VIOLET[r.integers(0, len(VIOLET), nb)][I] * (1 + .20 * tv[I])[..., None]
    pt = np.random.default_rng(seed + 5).uniform(-1, 1, len(q))
    C = C * (1 + casse * .13 * pt[I2])[..., None]
    # Coups de pinceau larges, coupes net, dans le sens de la dalle
    a = tv * 3
    u, v = DX * np.cos(a)[I] + DY * np.sin(a)[I], -DX * np.sin(a)[I] + DY * np.cos(a)[I]
    m = max(256, RES // 2)
    z = RES // m
    st = perlin(np.stack([u[::z, ::z].ravel() / 95, v[::z, ::z].ravel() / 17, I[::z, ::z].ravel() * 3.7], 1), seed).reshape(m, m).repeat(z, 0).repeat(z, 1)
    C = C * (1 + .070 * sstep(.05, .14, st) - .060 * sstep(-.06, -.15, st) + .09 * n1 + .05 * n2)[..., None]
    # Lumiere peinte : le bord tourne vers la lune s'eclaire d'un trait large, l'autre tombe dans l'ombre
    f = -(NX * lum[0] + NY * lum[1]) * -1
    larg = 9.5 * (1 + .55 * sstep(-.2, .3, n3 + n2 * .6))
    bord = np.clip(1 - (E - jo) / larg, 0, 1) * top
    net = sstep(.04, .16, bord)
    casse_t = sstep(-.06, .14, n3 + .8 * n2)                 # le trait est rompu par endroits
    C = C * (1 + net * np.clip(f, 0, 1) * .42 * casse_t - net * np.clip(-f, 0, 1) * .26)[..., None]
    C = C + (C * col(1.5, 1.52, 1.62) - C) * (np.exp(-((E - jo - 2.2) / 1.7) ** 2) * top * casse_t * (.16 + .34 * np.clip(f, 0, 1)))[..., None]
    f2 = MX * lum[0] + MY * lum[1]
    C = C * (1 + casse * top * np.clip(1 - E2 / 6, 0, 1) * np.clip(f2, 0, 1) * .5)[..., None]
    C = C * (1 - .22 * sstep(34, 4, E + n2 * 22) * (1 - net))[..., None]
    C = lerp(C, C * col(.66, .66, .76), ebr * .75)
    k = max(1, int(3.0 / (size / RES)))
    cr = np.clip(ebr - np.roll(ebr, (int(-k * lum[1]), int(-k * lum[0])), (0, 1)), 0, 1)
    C = C * (1 + .75 * cr * top)[..., None]
    C = lerp(C, np.broadcast_to(col(.030, .028, .050), (RES, RES, 3)), np.clip(fis, 0, 1) * .82)
    C = C * (1 + .55 * np.clip(np.roll(fis, (int(-k * lum[1]), int(-k * lum[0])), (0, 1)) - fis, 0, 1) * top)[..., None]
    # Gravures sur les plus grandes dalles entieres
    ordre = [i for i in np.argsort(-rang) if not manque[I == i][:1].any() and not casse[I == i][:1].any()][:26]
    for j, i in enumerate(ordre[:0]):                          # plus aucune gravure au sol : que de la pierre usee
        w = I == i
        R = float(np.percentile(E[w], 99)) * .74
        an = r.uniform(0, TAU)
        X, Y = DX[w] * math.cos(an) + DY[w] * math.sin(an), -DX[w] * math.sin(an) + DY[w] * math.cos(an)
        g = np.max([trace(X, Y, tr, max(1.9, R * .050)) for tr in motifs(j % 5, R)], 0) * (n2[w] + n3[w] * .9 > -.04)      # gravures a demi effacees
        A = np.zeros((RES, RES), np.float32)
        A[w] = g * top[w]
        cl = np.clip(np.roll(A, (int(-k * lum[1]), int(-k * lum[0])), (0, 1)) - A, 0, 1)
        C = lerp(C, C * col(.36, .36, .46), A * .92) * (1 + .60 * cl)[..., None]
        H = H - A * 2.6
    # Terre et mousse entre les dalles, touffes qui debordent
    G, g, g1, _ = terreau(seed + 40)
    mo = sstep(.06, .30, bruit(5, 4, seed + 41) + n3 * .10)
    sec = lerp(np.broadcast_to(SOL[1] * .92, (RES, RES, 3)), SOL[2] * .92, sstep(-.3, .4, g1))      # terre seche des chemins
    vert = lerp(np.broadcast_to(col(.030, .056, .052), (RES, RES, 3)), col(.082, .138, .090), sstep(-.25, .3, n2 + n3 * .4))
    G = lerp(G * col(.70, .66, .66), vert, mo * .70)
    C = lerp(C, vert * 1.05, sstep(.50, .56, mo * sstep(22, 3, E + n3 * 16)) * top * .55)
    C, H = crasse(C, H, sec, top, E, n2, n3, seed + 70)
    om = np.clip(1 - flou(1 - top, 3.0 / (size / RES)) * 1.2, 0, 1)
    C = lerp(G * (.55 + .45 * om)[..., None], C, top)
    H = np.where(top > .02, H * top + (g * .3 - 1.8) * (1 - top), g * .3 - 1.8)
    h, c, mm, o2 = pierres(size, seed + 7, 190 if ruine else 150, 4, 24, [col(.150, .154, .200), col(.122, .124, .172), col(.182, .172, .196)])
    vis = 1 - top * (.0 if ruine else .55)
    mm, o2 = mm * np.where(top > .5, (g1 > (.05 if ruine else .16)) * 1.0, 1.0), o2 * (1 - top * .5)
    C = lerp(C * (1 - .45 * o2)[..., None], c, mm)
    H = H + h * mm
    dens = np.clip((1 - top) * 1.2 + sstep(16, 4, E) * .7, 0, 1) * sstep(.10, .45, mo) * (.9 if ruine else .7)
    C, hb = brins(C.copy(), np.zeros_like(H), size, seed + 60, 5200 if ruine else 3600, (15, 34), (2.4, 4.2), [col(.055, .120, .092), col(.090, .175, .110), col(.130, .205, .120)], bruit(3, 2, seed + 61) * 6 + 1.0, dens, .75)
    H = H + hb * .8
    ecrit(nom, eclaire(C, H, size, .75), H, size, .8)


def voieb():
    voie("VoieB", 47, 1.0, (.206, .976), 11)


if __name__ == "__main__":
    for what in sys.argv[sys.argv.index("--") + 1:]:
        globals()[what]()
    log("FINI")
