"""Sol de la carte : relief, repartition des matieres (T_Sol), mini-carte.

Lancer : blender -b --factory-startup -P Art/ground.py -- sol relief mini
"""
import math
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(os.path.dirname(HERE), "Scripts")]
import numpy as np
import layout as L
from blib import *

X0, X1, Y0, Y1 = L.MIN_X - 1200, L.MAX_X + 1200, L.MIN_Y - 800, L.MAX_Y + 800


def seg(X, Y, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = np.clip(((X - a[0]) * dx + (Y - a[1]) * dy) / (dx * dx + dy * dy), 0, 1)
    return np.hypot(X - a[0] - t * dx, Y - a[1] - t * dy)


def poly(P, X, Y, pad=700):
    """Distance signee (negatif dedans), exacte pres du contour, bornee a pad au loin."""
    A = np.array(P, np.float32)
    D = np.full(X.shape, float(pad), np.float32)
    I = np.zeros(X.shape, bool)
    xs, ys = X[0], Y[:, 0]
    B = np.roll(A, 1, 0)
    for a, b in zip(B, A):
        i0, i1 = np.searchsorted(xs, (min(a[0], b[0]) - pad, max(a[0], b[0]) + pad))
        j0, j1 = np.searchsorted(ys, (min(a[1], b[1]) - pad, max(a[1], b[1]) + pad))
        s = np.s_[j0:j1, i0:i1]
        D[s] = np.minimum(D[s], seg(X[s], Y[s], a, b))
        j0, j1 = np.searchsorted(ys, (min(a[1], b[1]), max(a[1], b[1])))
        if j1 > j0:
            y = Y[j0:j1]
            I[j0:j1] ^= X[j0:j1] < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0]
    return np.where(I, -D, D)


def fields(X, Y):
    """Renvoie : distance hors du contour, distance dans un ilot, distance aux voies."""
    out = poly(L.OUTER, X, Y)
    isl = np.full(X.shape, -1e9, np.float32)
    for _, p in L.ISLANDS:
        isl = np.maximum(isl, -poly(p, X, Y))
    lane = np.full(X.shape, 1e9, np.float32)
    for ln in L.LANES:
        for a, b in zip(ln, ln[1:]):
            lane = np.minimum(lane, seg(X, Y, a, b))
    return out, isl, lane


def nz(X, Y, s, o=4, seed=0, ridged=False):
    P = np.stack([X.ravel() / s, Y.ravel() / s, np.full(X.size, seed * 7.7)], 1)
    return fbm(P, o, seed, ridged=ridged).reshape(X.shape)


def up(A, W, H):
    """Agrandit une grille (bilineaire)."""
    h, w = A.shape
    x, y = (np.arange(W) + .5) / W * w - .5, (np.arange(H) + .5) / H * h - .5
    i, j = np.clip(np.floor(x).astype(int), 0, w - 2), np.clip(np.floor(y).astype(int), 0, h - 2)
    u, v = np.clip(x - i, 0, 1).astype(np.float32), np.clip(y - j, 0, 1).astype(np.float32)
    T = A[:, i] * (1 - u) + A[:, i + 1] * u
    return T[j] * (1 - v)[:, None] + T[j + 1] * v[:, None]


def grid(W, H):
    return np.meshgrid((X0 + (np.arange(W) + .5) / W * (X1 - X0)).astype(np.float32), (Y0 + (np.arange(H) + .5) / H * (Y1 - Y0)).astype(np.float32))


def sol():
    W, H, k = 4096, 2720, 4
    x, y = grid(W // 2, H // 2)
    F = [up(f, W, H) for f in fields(x, y)]
    n3 = up(nz(x, y, 48, 2, 3), W, H)
    x, y = grid(W // k, H // k)
    n1, n2 = up(nz(x, y, 520, 4, 1), W, H), up(nz(x, y, 170, 4, 2), W, H)
    X, Y = grid(W, H)
    out, isl, lane = F
    d = np.maximum(out, isl)
    w = n1 * 90 + n2 * 70 + n3 * 26
    base = np.maximum(sstep(4350, 4600, np.abs(X) + n2 * 60), 1 - sstep(980, 1070, np.hypot(np.abs(X) - 4560, Y))) * (d < 60)
    pas = np.zeros_like(X)                                   # abords des escaliers et des estrades : dalles
    enfoui = np.zeros_like(X)                                # escaliers de la jungle : noyes dans la terre, qui coule jusque sur la voie
    for s in L.STAIRS:
        if not s["grand"]:
            c = [(s[k][0] + s["n"][0] * s["run"] * .5, s[k][1] + s["n"][1] * s["run"] * .5) for k in "pq"]
            enfoui = np.maximum(enfoui, 1 - sstep(60, 250, seg(X, Y, *c) - s["run"] / 2 + w * 1.5))
            continue
        pas = np.maximum(pas, 1 - sstep(120, 330, seg(X, Y, (s["p"][0] + s["n"][0] * s["run"] / 2, s["p"][1] + s["n"][1] * s["run"] / 2), (s["q"][0] + s["n"][0] * s["run"] / 2, s["q"][1] + s["n"][1] * s["run"] / 2)) - s["run"] / 2 + w))
    # Dalles : pleines sur les voies et dans les bases, en lambeaux dans la jungle
    slab = 1 - sstep(330, 560, lane + w)
    for a in [L.RELIC] + L.ALTARS:
        slab = np.maximum(slab, (1 - sstep(300, 560, np.hypot(X - a[0], Y - a[1]) + w)) * .95)
    slab = np.maximum(slab, pas)
    foret = (1 - sstep(4350, 4600, np.abs(X))) * sstep(430, 640, lane)      # jungle : vieux dallage crevasse, a moitie mange par la boue
    slab = np.maximum(slab, np.maximum(sstep(.10, .34, n1 + n2 * .5 + n3 * .15) * .62, sstep(-.16, .10, n1 + n2 * .6 + n3 * .2) * .86 * foret))
    lx, ly, lr = L.LAIR
    lair = 1 - sstep(lr - 60, lr + 260, np.hypot(X - lx, Y - ly) + w)
    slab = np.maximum(slab * (1 - lair), lair * sstep(-.20, .06, n2 + n3 * .3) * .80)      # grotte : roche nue fendue
    # Voies et bases : terre amassee au pied des murs, nappes de boue sechee ou les dalles disparaissent a moitie
    nappe = sstep(.10, .40, n1 * .8 + n2 * .8 + n3 * .30)
    pied = sstep(-165, -20, d + w * .8)
    slab = np.maximum(slab * (1 - enfoui) * (1 - .42 * sstep(.08, .38, n2 + n1 * .5 + n3 * .35) * (1 - foret)), base * (1 - np.maximum(nappe * .50, pied * .66)))
    # Feuilles mortes et mousse : au pied des murs, dans les ilots, hors jeu
    lit = np.maximum(sstep(-130, -5, d + w * .8) * (1 - base * .75), sstep(-40, 30, d))
    lit = np.maximum(lit * (1 - enfoui * .6), lair * .25)
    dirt = np.clip(1 - slab, 0, 1)
    # Ombre douce au pied des murets et sous les arbres
    sh = np.clip(sstep(-190, 15, d) * .62 + lair * .30 + sstep(0, 60, d) * .2, 0, 1)
    save_png("T_Sol", np.stack([dirt, slab, lit, 1 - sh], 2)[::-1])      # ligne 0 du PNG = Y minimal, comme V dans Unreal
    save_png("_sol", np.stack([dirt, slab, lit], 2)[::-1][::3, ::3], False, PREVIEW)
    log("repartition du sol")


def prog(s, X, Y):
    """Avancee u dans l'escalier (0 palier, 1 pied), etendue locale R, cote (+ = vers le bas), projection sur le palier."""
    (px, py), (qx, qy), (nx, ny) = s["p"], s["q"], s["n"]
    dx, dy = qx - px, qy - py
    k = ((X - px) * dx + (Y - py) * dy) / (dx * dx + dy * dy)
    c = np.clip(k, 0, 1)
    R = s["R0"] + (s["R1"] - s["R0"]) * c * c * (3 - 2 * c)
    return seg(X, Y, s["p"], s["q"]) / R, R, (X - px) * nx + (Y - py) * ny, k


def marche_z(s, u, R):
    """Hauteur du sol dans un escalier : pente reguliere, ou grandes marches plates reliees par de courtes pentes."""
    hi, lo = s["hi"], s["lo"]
    if not s["grand"]:
        return hi + (lo - hi) * u
    m = s["grand"][0]
    rise = (hi - lo) / (m + 1)
    w = rise / .72 / 2 * m / R                               # demi-largeur d'une contremarche en pente, en fraction de marche
    z = np.full(np.shape(u), float(hi))
    for e in range(m + 1):
        z = z - rise * np.clip((u * m - e) / (2 * w) + .5, 0, 1)
    return z


def grand_z(s, X, Y):
    u, R, side, k = prog(s, X, Y)
    return np.where((k > 0) & (side < 0), np.where(u * R < 40, marche_z(s, -u, R), s["hi"]), marche_z(s, u, R))


def levels(X, Y, step, d):
    """Etage de chaque point praticable : remplissage depuis les graines, bloque par les escaliers ; puis rampes."""
    from collections import deque
    ny, nx = X.shape
    cut = np.zeros(X.shape, bool)
    for s in L.STAIRS:
        cut |= seg(X, Y, *s["cut"]) < step * .8
    free = (d < 0) & ~cut
    lab = np.full(X.shape, np.nan, np.float32)
    for (x, y), z in L.LEVEL_SEEDS:
        i, j = int(round((x - X0) / step)), int(round((y - Y0) / step))
        if not free[j, i]:
            raise ValueError("graine hors terrain : %s" % ((x, y),))
        if lab[j, i] == lab[j, i] and lab[j, i] != z:
            raise ValueError("deux etages communiquent sans escalier : %s" % ((x, y),))
        lab[j, i] = z
        Q = deque([(j, i)])
        while Q:
            j, i = Q.popleft()
            for a, b in ((j + 1, i), (j - 1, i), (j, i + 1), (j, i - 1)):
                if 0 <= a < ny and 0 <= b < nx and free[a, b] and lab[a, b] != z:
                    if lab[a, b] == lab[a, b]:
                        raise ValueError("deux etages communiquent vers (%.0f, %.0f)" % (X0 + b * step, Y0 + a * step))
                    lab[a, b] = z
                    Q.append((a, b))
    lost = int((free & np.isnan(lab)).sum())
    F = lab.copy()
    for s in L.STAIRS:
        pu, R, side, _ = prog(s, X, Y)
        r = pu * R
        on = (pu < 1) & (((lab == s["lo"]) & (side > -R)) | (cut & (d < 0) & (side > 0) & (r < step * 2)))
        F[on] = marche_z(s, pu, R)[on]
        F[cut & (d < 0) & np.isnan(F) & (r < step * 2)] = s["hi"]
    log("etages : %d cases sans etage" % lost)
    # Prolonge le sol sous les murets, les ilots et vers le vide
    for _ in range(60):
        un = np.isnan(F)
        if not un.any():
            break
        P = np.pad(F, 1, mode="edge")
        N = np.stack([P[2:, 1:-1], P[:-2, 1:-1], P[1:-1, 2:], P[1:-1, :-2]])
        k = (~np.isnan(N)).sum(0)
        m = np.nansum(N, 0) / np.maximum(k, 1)
        F = np.where(un & (k > 0), m, F)
    return np.nan_to_num(F, nan=0.0).astype(np.float32)


def flou(A, s):
    """Flou gaussien, s en cases."""
    k = np.exp(-(np.arange(-3 * s, 3 * s + 1) / s) ** 2 / 2)
    k /= k.sum()
    for ax in (0, 1):
        P = np.pad(A, [(3 * s, 3 * s) if a == ax else (0, 0) for a in (0, 1)], mode="edge")
        A = np.apply_along_axis(lambda q: np.convolve(q, k, "valid"), ax, P)
    return A.astype(np.float32)


def relief():
    step = 40.0
    xs, ys = np.arange(X0, X1 + 1, step), np.arange(Y0, Y1 + 1, step)
    X, Y = np.meshgrid(xs.astype(np.float32), ys.astype(np.float32))
    out, isl, _ = fields(X, Y)
    n1, n2 = nz(X, Y, 700, 3, 5), nz(X, Y, 180, 4, 6)
    d = np.maximum(out, isl)
    for p in L.RAMPARTS:
        d = np.maximum(d, -poly(p, X, Y))
    F = levels(X, Y, step, d)
    # Ilots : talus rocheux qui dominent leurs voisins ; exterieur : la pierre s'arrete et plonge dans le vide
    cr = -poly(dict(L.ISLANDS)["croissant"], X, Y)
    sud = (F < 60) & (np.gradient(isl, step, axis=0) < -.05) & (cr < -60)      # bord sud face a une voie : aplomb, derriere le mur de soutenement
    hi = flou(F, 6) + 84 + 34 * n2 + 60 * flou(sud.astype(np.float32), 2)
    Z = F + (np.maximum(hi, F + 46) - F) * np.where(sud, sstep(10, 58, isl), sstep(14, 104, isl))
    drop = sstep(44, 130, out) * (210 + 60 * n2) + sstep(130, 700, out) * (330 + 160 * n1)
    fosse = np.full(X.shape, -1e9, np.float32)               # gouffres : la dalle s arrete net et la roche plonge
    for nm, p in L.ISLANDS:
        if nm in L.CHASMS:
            fosse = np.maximum(fosse, -poly(p, X, Y))
    Z = np.where(fosse > 0, F - sstep(30, 120, fosse) * (F + 400 + 50 * n2) - sstep(120, 330, fosse) * 90, Z)
    Z = np.where(out > 0, F - drop, Z)
    # Terrasses, estrades des batiments, autels : pentes douces habillees de marches
    flat = out < 44

    def rise(x, y, r0, r1, h):
        nonlocal Z
        q = 1 - np.clip((np.hypot(X - x, Y - y) - r0) / (r1 - r0), 0, 1)
        Z = np.where(flat & (isl < 14), np.maximum(Z, F + h * q), Z)
    for sg in (1, -1):
        for kind, _, _, x, y in L.STRUCTURES_BLUE:
            rise(x * sg, y, *L.DAIS[kind])
    for a in L.ALTARS:
        rise(a[0], a[1], L.ALTAR_R, L.ALTAR_R + 110, L.ALTAR_H)
    rise(L.RELIC[0], L.RELIC[1], L.RELIC_R, L.RELIC_R + 85, L.RELIC_H)
    sr = L.spawn_polar(X, Y, np)[0]                          # aire d apparition
    pied = L.spawn_bord(7, X, Y, np)
    Z = np.where((pied < 40) & (out < 44), np.maximum(Z, L.spawn_z(X, Y, np)), Z)
    # Sol tasse par endroits : creux et bosses doux, jamais contre les murs, les marches ni les socles
    calme = sstep(-40, -150, d)
    for s in L.STAIRS:
        pu, R, _, _ = prog(s, X, Y)
        calme = calme * sstep(40, 190, pu * R - R)
    for sg in (1, -1):
        for kind, _, _, x, y in L.STRUCTURES_BLUE:
            calme = calme * sstep(20, 150, np.hypot(X - x * sg, Y - y) - L.DAIS[kind][1])
    for x, y, r1 in [(a[0], a[1], L.ALTAR_R + 110) for a in L.ALTARS] + [(L.RELIC[0], L.RELIC[1], L.RELIC_R + 85)]:
        calme = calme * sstep(20, 150, np.hypot(X - x, Y - y) - r1)
    calme = calme * sstep(60, 220, pied)
    Z = Z + calme * (nz(X, Y, 330, 3, 31) * 14 + nz(X, Y, 120, 2, 32) * 5)
    # Sous les marches, le sol visible descend de 26 : les dalles ne percent pas entre les pierres
    low = np.zeros(Z.shape, bool)
    big = np.zeros(Z.shape, np.int32)
    Zv = Z.copy()
    for i, s in enumerate(L.STAIRS):
        pu, R, side, k = prog(s, X, Y)
        q = (pu * R < R - 8) & (d < 40) & (np.abs(Z - marche_z(s, pu, R)) < 8)
        if s["grand"]:
            q &= (k <= 0) | (side > 0)
            Zv[q] = s["lo"]
            big[q] = i + 1
        else:
            n3 = nz(X, Y, 125, 3, 21)                        # la terre remonte par vagues et par les bords : elle recouvre des bouts de marches
            couvre = 26 * sstep(.10, .38, n3) + 22 * sstep(-95, -20, d) + 7 * sstep(-.35, .1, n3)
            Zv[q] = Z[q] - 25 + np.minimum(couvre, 31)[q]
        low |= q
    q = (pied < 34) & (out < 60)                # escalier du spawn : sol invisible fin dessous, sol visible au niveau de la base
    Zv[q] = L.BASE_Z - 6
    corne = np.maximum(*(-poly(p, X, Y) for p in L.RAMPARTS))
    Zv[q & (L.spawn_bord(0, X, Y, np) < -52) & (sr > 395) & (corne < 60)] = L.SPAWN_Z - 11      # palier : on le voit entre les dalles
    big[q] = 99
    low |= q
    for x, y, r1 in [(a[0], a[1], L.ALTAR_R + 92) for a in L.ALTARS] + [(L.RELIC[0], L.RELIC[1], L.RELIC_R + 72)]:      # plateaux sculptes : on voit la pierre, pas le sol
        q = np.hypot(X - x, Y - y) < r1
        Zv[q] = F[q] - 24
        low |= q
    ny, nx = Z.shape
    gy, gx = np.gradient(Z, step)
    N = np.stack([-gx, -gy, np.ones_like(Z)], 2)
    N /= np.linalg.norm(N, axis=2)[..., None]
    parts = 4
    for k in range(parts):
        a, b = (nx - 1) * k // parts, (nx - 1) * (k + 1) // parts
        s = np.s_[:, a:b + 1]
        V = np.stack([X[s], Y[s], Z[s]], 2).reshape(-1, 3)
        U = np.stack([(X[s] - X0) / (X1 - X0), (Y[s] - Y0) / (Y1 - Y0)], 2).reshape(-1, 2)
        w = b - a + 1
        i, j = np.meshgrid(np.arange(w - 1), np.arange(ny - 1))
        q = (j * w + i).ravel()
        A, B, C, D = q, q + 1, q + w + 1, q + w
        e = d[s].ravel()
        off = np.maximum(np.maximum(e[A], e[B]), np.maximum(e[C], e[D])) > 10      # ilots et vide : a part, interdits aux unites
        T = np.stack([np.stack([A, D, B], 1), np.stack([B, D, C], 1)], 1)
        m = low[s].ravel()
        esc = (m[A] | m[B] | m[C] | m[D]) & ~off
        g = big[s].ravel()
        g = np.maximum(np.maximum(g[A], g[B]), np.maximum(g[C], g[D])) * esc
        true, V[:, 2] = V[:, 2].copy(), Zv[s].ravel()
        # E : pente invisible sous les pieds, dans les escaliers ; V : le sol qu on y voit
        for nm, keep in (("SM_Terrain%d", ~off & ~esc), ("SM_TerrainI%d", off), ("SM_TerrainV%d", esc), ("SM_TerrainE%d", esc)):
            if nm == "SM_TerrainE%d":
                V[:, 2] = true
            fin = nm == "SM_TerrainE%d"
            t = T[keep & (g == 0) if fin else keep].reshape(-1, 3)
            u, inv = np.unique(t, return_inverse=True)
            VV, NN, UU, TT = [V[u]], [N[s].reshape(-1, 3)[u]], [U[u]], [inv.reshape(-1, 3)]
            if fin:                                          # grandes marches : sol invisible dix fois plus fin, vraiment en marches
                n, c = 5, len(u)
                a0, b0 = np.meshgrid(np.arange(n) / (n - 1), np.arange(n) / (n - 1))
                i0, j0 = np.meshgrid(np.arange(n - 1), np.arange(n - 1))
                qa = (j0 * n + i0).ravel()
                tt = np.concatenate([np.stack([qa, qa + n, qa + 1], 1), np.stack([qa + 1, qa + n, qa + n + 1], 1)])
                for e in np.nonzero(g)[0]:
                    x, y = V[A[e], 0] + a0.ravel() * step, V[A[e], 1] + b0.ravel() * step
                    VV.append(np.stack([x, y, L.spawn_z(x, y, np) if g[e] == 99 else grand_z(L.STAIRS[g[e] - 1], x, y)], 1))
                    NN.append(np.tile([0., 0., 1.], (n * n, 1)))
                    UU.append(np.tile(U[A[e]], (n * n, 1)))
                    TT.append(tt + c)
                    c += n * n
            VV, NN, UU, TT = (np.concatenate(q) for q in (VV, NN, UU, TT))
            with open(os.path.join(OUT, nm % k + ".mesh"), "wb") as h:
                h.write(struct.pack("<II", len(VV), len(TT)))
                for arr in (VV, NN, UU, np.ones((len(VV), 4))):
                    h.write(arr.astype("<f4").tobytes())
                h.write(TT.astype("<i4").tobytes())
    with open(os.path.join(OUT, "_hauteur.bin"), "wb") as h:      # relu par Unreal pour poser le decor
        h.write(struct.pack("<II3f", nx, ny, X0, Y0, step))
        h.write(Z.astype("<f4").tobytes())
        h.write(d.astype("<f4").tobytes())
    log("relief : %d x %d, de %.0f a %.0f" % (nx, ny, Z.min(), Z.max()))


def mini():
    """Mini-carte peinte : dallage clair des voies, mousse de la jungle, foret serree sur les massifs et tout autour."""
    W, H = 1024, 512                                         # puissances de deux : reduction nette dans le jeu
    X, Y = np.meshgrid(L.MIN_X + (np.arange(W) + .5) / W * (L.MAX_X - L.MIN_X), L.MIN_Y + (np.arange(H) + .5) / H * (L.MAX_Y - L.MIN_Y))
    X, Y = X.astype(np.float32), Y.astype(np.float32)
    out, isl, lane = fields(X, Y)
    rem = np.full(X.shape, -1e9, np.float32)
    for p in L.RAMPARTS:
        rem = np.maximum(rem, -poly(p, X, Y))
    n, n2 = nz(X, Y, 620, 4, 9), nz(X, Y, 150, 3, 10)

    def c(h):                                                # couleur affichee -> lumiere
        v = np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)
        return v ** 2.2

    def mix(a, b, t):
        return a + (b - a) * np.asarray(t)[..., None]

    def lueur(G, col, t):
        return G + col * np.asarray(t)[..., None]
    side = sstep(-5200, 5200, X)
    # Sols : pierre usee sur les voies et dans les bases, mousse sombre dans la jungle
    voie = mix(mix(c("6E7480"), c("7C7070"), side), c("4C5046"), sstep(.02, .42, n + n2 * .5) * .55)
    jungle = mix(c("3A433F"), c("262F30"), sstep(-.25, .30, n + n2 * .4))
    base = np.maximum(1 - sstep(260, 560, lane + n2 * 160), sstep(4150, 4650, np.abs(X) + n2 * 120))
    G = mix(jungle, voie, base)
    dalle = np.minimum(np.abs(np.mod(X + 60 * np.floor(Y / 210) * 2.3, 330) - 165) / 165, np.abs(np.mod(Y, 210) - 105) / 105)   # joints des dalles, a peine
    G = G * (1 + .20 * n2 + .10 * n - .16 * base * (dalle < .10))[..., None]
    for s in L.STAIRS:                                       # marches : stries claires et ombre a leur pied
        pu, R, cote, k = prog(s, X, Y)
        on = (pu < 1) & (cote > (-60 if s["grand"] else 0)) & ((k <= 0) | (cote > 0))
        band = np.mod(pu * s["grand"][0], 1) < .72 if s["grand"] else np.mod(pu * R, 92) < 46
        G = mix(G, c("ABA79A") if s["grand"] else c("8D8878"), on * (.10 + .90 * band) * (.85 if s["grand"] else .62))
    sr, sa = L.spawn_polar(X, Y, np)                         # disque du spawn et ses marches en plumes
    for k in range(8):
        G = mix(G, c("BDB8AA"), (np.abs(L.spawn_bord(k, X, Y, np)) < 11) * ((np.abs(sa) > 60) | (k > 5)) * (rem < 0) * (out < 0) * .72)
    f = np.hypot(np.abs(X) - abs(L.FOUNTAIN_BLUE[0]), Y)
    G = mix(G, mix(c("3F86C8"), c("C24A3C"), side), (1 - sstep(300, 430, f)) * .72)
    G = lueur(G, mix(c("1C4C86"), c("7A241E"), side), np.exp(-(f / 1500) ** 2) * .85)
    lx, ly, lr = L.LAIR                                      # antre de l'araignee
    dl = np.hypot(X - lx, Y - ly)
    G = mix(G, c("2A2236"), (1 - sstep(lr * .7, lr + 260, dl)) * .92)
    G = lueur(G, c("6A36A0"), np.exp(-(dl / 430) ** 2) * .60)
    for x, y in L.ALTARS + [L.RELIC]:                        # plateaux des autels
        d = np.hypot(X - x, Y - y)
        G = mix(G, c("6D6860"), (1 - sstep(215, 250, d)) * .8)
        G = mix(G, c("B9A06A") if x else c("6FC58E"), (1 - sstep(8, 34, np.abs(d - 238))) * .85)
    for x, y, a, b, an in L.BRUSHES_SYM + [(-q[0], q[1], q[2], q[3], -q[4]) for q in L.BRUSHES_SYM] + L.BRUSHES_MID:      # buissons
        co, si = np.cos(np.radians(an)), np.sin(np.radians(an))
        u, v = ((X - x) * co + (Y - y) * si) / (a + 40), (-(X - x) * si + (Y - y) * co) / (b + 45)
        t = (1 - sstep(.78, 1.0, (u ** 4 + v ** 4) ** .25 + n2 * .12)) * (isl < 5)
        G = mix(G, c("3F7A4C") * (1 + 1.1 * n2)[..., None], t)
    # Massifs et dehors : cimes serrees, eclairees d'en haut a gauche
    g = np.random.default_rng(5)
    px, py = (L.MAX_X - L.MIN_X) / W, (L.MAX_Y - L.MIN_Y) / H
    haut = np.zeros(X.shape, np.float32)
    m = 5200
    for x, y, r in zip(g.uniform(L.MIN_X, L.MAX_X, m), g.uniform(L.MIN_Y, L.MAX_Y, m), g.uniform(75, 190, m)):
        i, j = int((x - L.MIN_X) / px), int((y - L.MIN_Y) / py)
        q = max(isl[min(j, H - 1), min(i, W - 1)], out[min(j, H - 1), min(i, W - 1)])
        if q < 25:
            continue
        r = min(r, 60 + q)
        a, b = int(r / px) + 2, int(r / py) + 2
        s = np.s_[max(0, j - b):j + b + 1, max(0, i - a):i + a + 1]
        haut[s] = np.maximum(haut[s], np.sqrt(np.clip(1 - ((X[s] - x) ** 2 + (Y[s] - y) ** 2) / r ** 2, 0, 1)) * (.55 + r / 420))
    bois = sstep(-6, 26, np.maximum(isl, out))
    gy, gx = np.gradient(haut)
    lum = np.clip(.42 + .62 * haut - (gx + gy * 1.2) * 1.15, .10, 1.7)
    F = mix(c("101D24"), c("1A3034"), sstep(-.2, .3, n)) * lum[..., None]
    F = F * (1 - .62 * sstep(120, 1500, out))[..., None]     # la foret s'enfonce dans la nuit
    G = G * (1 - .55 * np.exp(-(np.clip(-np.maximum(isl, out), 0, None) / 95) ** 2) * (1 - bois))[..., None]      # ombre au pied des massifs
    G = mix(G, F, bois)
    mur = sstep(-8, 8, rem)                                  # muraille de la base
    G = mix(G, c("8E8A84") * (1 + .5 * n2)[..., None], mur * (1 - sstep(30, 70, rem) * .55))
    lis = np.maximum((1 - sstep(10, 34, np.abs(out + 4))) * .55, (1 - sstep(8, 30, np.abs(isl - 4))) * .42)      # lisere clair des chemins
    G = mix(G, c("B9B196"), lis)
    G = np.clip(G * 1.12, 0, 1)
    save_png("T_Minimap", np.concatenate([G, np.ones(X.shape + (1,), np.float32)], 2)[::-1], True)
    log("mini-carte")


for w in sys.argv[sys.argv.index("--") + 1:]:
    globals()[w]()
log("FINI")
