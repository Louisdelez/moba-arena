"""Relief, repartition du sol et mini-carte des cartes decrites dans Scripts/plans (le Bois-sans-Aube garde ground.py).

python Art/terrain.py val relief sol mini apercu        (numpy seul : ni Blender, ni carte graphique)
"""
import importlib
import math
import os
import struct
import sys
import time
import zlib
from collections import deque

sys.dont_write_bytecode = True
RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(RACINE, "Scripts")]
import numpy as np

SORTIE, VUES = os.path.join(RACINE, "Saved", "Art"), os.path.join(RACINE, "Saved", "Art", "preview")
T0 = time.time()
F4 = np.float32


def log(*a):
    print("[SOL %5.1fs]" % (time.time() - T0), *a, flush=True)


def sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def bruit(X, Y, s, o=4, seed=0):
    """Bruit de gradient en octaves, de -0.5 a 0.5 environ."""
    r, amp, tot = np.zeros(X.shape, F4), 1.0, 0.0
    for k in range(o):
        g = np.random.default_rng(seed * 101 + k)
        t = g.uniform(0, 2 * np.pi, (256, 256))
        gx, gy = np.cos(t).astype(F4), np.sin(t).astype(F4)
        x, y = X * (2 ** k / s) + 37.3 * k + 1000, Y * (2 ** k / s) + 11.7 * k + 1000
        i, j = np.floor(x).astype(np.int32), np.floor(y).astype(np.int32)
        u, v = (x - i).astype(F4), (y - j).astype(F4)
        i, j, i1, j1 = i & 255, j & 255, (i + 1) & 255, (j + 1) & 255
        U, V = u * u * u * (u * (u * 6 - 15) + 10), v * v * v * (v * (v * 6 - 15) + 10)
        a = gx[j, i] * u + gy[j, i] * v
        b = gx[j, i1] * (u - 1) + gy[j, i1] * v
        c = gx[j1, i] * u + gy[j1, i] * (v - 1)
        d = gx[j1, i1] * (u - 1) + gy[j1, i1] * (v - 1)
        r += amp * ((a + (b - a) * U) * (1 - V) + (c + (d - c) * U) * V)
        tot += amp
        amp *= .5
    return r * (1.25 / tot ** .5)


def seg(X, Y, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = np.clip(((X - a[0]) * dx + (Y - a[1]) * dy) / (dx * dx + dy * dy + 1e-9), 0, 1)
    return np.hypot(X - a[0] - t * dx, Y - a[1] - t * dy)


def poly(P, X, Y, pad=700):
    """Distance signee (negatif dedans), exacte pres du contour, bornee a pad au loin."""
    A = np.array(P, F4)
    D, I = np.full(X.shape, float(pad), F4), np.zeros(X.shape, bool)
    xs, ys = X[0], Y[:, 0]
    for a, b in zip(np.roll(A, 1, 0), A):
        i0, i1 = np.searchsorted(xs, (min(a[0], b[0]) - pad, max(a[0], b[0]) + pad))
        j0, j1 = np.searchsorted(ys, (min(a[1], b[1]) - pad, max(a[1], b[1]) + pad))
        s = np.s_[j0:j1, i0:i1]
        D[s] = np.minimum(D[s], seg(X[s], Y[s], a, b))
        j0, j1 = np.searchsorted(ys, (min(a[1], b[1]), max(a[1], b[1])))
        if j1 > j0:
            y = Y[j0:j1]
            I[j0:j1] ^= X[j0:j1] < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0]
    return np.where(I, -D, D)


def up(A, W, H):
    h, w = A.shape
    x, y = (np.arange(W) + .5) / W * w - .5, (np.arange(H) + .5) / H * h - .5
    i, j = np.clip(np.floor(x).astype(int), 0, w - 2), np.clip(np.floor(y).astype(int), 0, h - 2)
    u, v = np.clip(x - i, 0, 1).astype(F4), np.clip(y - j, 0, 1).astype(F4)
    T = A[:, i] * (1 - u) + A[:, i + 1] * u
    return T[j] * (1 - v)[:, None] + T[j + 1] * v[:, None]


def flou(A, s):
    k = np.exp(-(np.arange(-3 * s, 3 * s + 1) / s) ** 2 / 2).astype(F4)
    k /= k.sum()
    for ax in (0, 1):
        Q = np.pad(A, [(3 * s, 3 * s) if a == ax else (0, 0) for a in (0, 1)], mode="edge")
        A = sum(k[i] * (Q[i:i + A.shape[0]] if ax == 0 else Q[:, i:i + A.shape[1]]) for i in range(len(k)))
    return A.astype(F4)


def png(nom, A, dossier=SORTIE):
    """Ligne 0 = Y minimal, comme V dans Unreal."""
    B = (np.clip(A, 0, 1) * 255 + .5).astype(np.uint8)
    h, w, c = B.shape
    brut = np.concatenate([np.zeros((h, 1), np.uint8), B.reshape(h, w * c)], 1).tobytes()

    def bloc(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    with open(os.path.join(dossier, nom + ".png"), "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + bloc(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, {1: 0, 3: 2, 4: 6}[c], 0, 0, 0)) + bloc(b"IDAT", zlib.compress(brut, 5)) + bloc(b"IEND", b""))


class Terrain:
    PAS = 40.0

    def __init__(s, P):
        s.P = P
        s.PAS = getattr(P, "PAS", Terrain.PAS)
        m = P.MARGE
        s.X0, s.X1, s.Y0, s.Y1 = P.MIN_X - m, P.MAX_X + m, P.MIN_Y - m, P.MAX_Y + m

    def grille(s, W, H):
        return np.meshgrid((s.X0 + (np.arange(W) + .5) / W * (s.X1 - s.X0)).astype(F4), (s.Y0 + (np.arange(H) + .5) / H * (s.Y1 - s.Y0)).astype(F4))

    def champs(s, X, Y):
        """Distances : hors du contour, dans un ilot, aux voies, a la riviere (negative dedans)."""
        P = s.P
        out = poly(P.OUTER, X, Y)
        xs, ys = X[0], Y[:, 0]

        def pres(q, pad):
            i0, i1 = np.searchsorted(xs, (min(c[0] for c in q) - pad, max(c[0] for c in q) + pad))
            j0, j1 = np.searchsorted(ys, (min(c[1] for c in q) - pad, max(c[1] for c in q) + pad))
            return np.s_[j0:j1, i0:i1]
        isl = np.full(X.shape, -700 if P.ISLANDS else -1e9, F4)
        for _, p in P.ISLANDS:
            k = pres(p, 700)
            if isl[k].size:
                isl[k] = np.maximum(isl[k], -poly(p, X[k], Y[k]))
        s.bat = np.full(X.shape, -700, F4)                   # batiments ou l'on entre : pas des ilots, le sol passe dessous
        for p in getattr(P, "EMPRISES", []):
            k = pres(p, 700)
            if s.bat[k].size:
                s.bat[k] = np.maximum(s.bat[k], -poly(p, X[k], Y[k]))
        S = [(a, b) for ln in P.LANES for a, b in zip(ln, ln[1:])]
        grand = len(S) > 200                                 # beaucoup de routes : la distance n'est utile que tout pres
        lane = np.full(X.shape, 1500 if grand else 1e9, F4)
        for q in S:
            k = pres(q, 1500) if grand else np.s_[:, :]
            if lane[k].size:
                lane[k] = np.minimum(lane[k], seg(X[k], Y[k], *q))
        riv = np.full(X.shape, 700, F4)
        for p in P.RIVER:
            riv = np.minimum(riv, poly(p, X, Y))
        return out, isl, lane, riv

    def prog(s, e, X, Y):
        (px, py), (qx, qy), (nx, ny) = e["p"], e["q"], e["n"]
        return seg(X, Y, e["p"], e["q"]) / e["run"], (X - px) * nx + (Y - py) * ny

    def etages(s, X, Y, d):
        """Etage de chaque point praticable, par remplissage ; puis pentes sous les escaliers."""
        P, st = s.P, s.PAS
        ny, nx = X.shape
        cut = np.zeros(X.shape, bool)
        for e in P.STAIRS:
            cut |= seg(X, Y, *e["cut"]) < st * .8
        libre = (d < 0) & ~cut
        lab = np.full(X.shape, np.nan, F4)
        for (x, y), z in P.LEVEL_SEEDS:
            i, j = int(round((x - s.X0) / st)), int(round((y - s.Y0) / st))
            assert libre[j, i], "graine hors terrain %s" % ((x, y),)
            assert not (lab[j, i] == lab[j, i] and lab[j, i] != z), "deux etages communiquent sans escalier %s" % ((x, y),)
            lab[j, i] = z
            Q = deque([(j, i)])
            while Q:
                j, i = Q.popleft()
                for a, b in ((j + 1, i), (j - 1, i), (j, i + 1), (j, i - 1)):
                    if 0 <= a < ny and 0 <= b < nx and libre[a, b] and lab[a, b] != z:
                        if lab[a, b] == lab[a, b]:
                            raise ValueError("deux etages communiquent vers (%.0f, %.0f)" % (s.X0 + b * st, s.Y0 + a * st))
                        lab[a, b] = z
                        Q.append((a, b))
        log("etages : %d cases sans etage" % int((libre & np.isnan(lab)).sum()))
        F = lab.copy()
        for e in P.STAIRS:
            u, cote = s.prog(e, X, Y)
            r = u * e["run"]
            on = (u < 1) & (((lab == e["lo"]) & (cote > -e["run"])) | (cut & (d < 0) & (cote > 0) & (r < st * 2)))
            F[on] = (e["hi"] + (e["lo"] - e["hi"]) * u)[on]
            F[cut & (d < 0) & np.isnan(F) & (r < st * 2)] = e["hi"]
        s.lab = lab.copy()
        for A in (F, s.lab):                                 # prolonge sous les ilots et vers l'exterieur
            for _ in range(90):
                un = np.isnan(A)
                if not un.any():
                    break
                Q = np.pad(A, 1, mode="edge")
                N = np.stack([Q[2:, 1:-1], Q[:-2, 1:-1], Q[1:-1, 2:], Q[1:-1, :-2]])
                k = (~np.isnan(N)).sum(0)
                A[:] = np.where(un & (k > 0), np.nansum(N, 0) / np.maximum(k, 1), A)
        s.lab = np.nan_to_num(s.lab)
        return np.nan_to_num(F, nan=0.0).astype(F4)

    def spawn(s, X, Y, base):
        """Disque d'apparition et ses marches en arc : hauteur, et distance au bord du disque."""
        P = s.P
        z, r = np.full(X.shape, -1e9, F4), np.full(X.shape, 1e9, F4)
        for x, y, R, n in P.SPAWNS:
            d = np.hypot(X - x, Y - y) - R
            z = np.maximum(z, P.SPAWN_Z + (base - P.SPAWN_Z) * np.clip(d / (n * P.TREAD), 0, 1))
            r = np.minimum(r, d - n * P.TREAD)
        return z, r

    def relief(s):
        P, st = s.P, s.PAS
        xs, ys = np.arange(s.X0, s.X1 + 1, st), np.arange(s.Y0, s.Y1 + 1, st)
        X, Y = np.meshgrid(xs.astype(F4), ys.astype(F4))
        out, isl, lane, riv = s.champs(X, Y)
        n1, n2 = bruit(X, Y, 1400, 3, 5), bruit(X, Y, 360, 4, 6)
        d = np.maximum(out, isl)
        for p in P.RAMPARTS:
            d = np.maximum(d, -poly(p, X, Y))
        F = s.etages(X, Y, d)
        base = P.zone_base(np, X, Y).astype(F4) if hasattr(P, "zone_base") else sstep(P.LANE_Z + 20, max(P.BASE_Z, P.LANE_Z + 40) - 20, s.lab)
        if P.RIVER:
            F = F + P.RIVER_Z * sstep(150, -150, riv + n2 * 60) * (1 - base)
        # Jungle : sol qui ondule doucement, plus haut que les voies par endroits
        jungle = (1 - base) * sstep(430, 900, lane) * sstep(-20, 260, riv)
        F = F + jungle * (24 + 46 * n1)
        if hasattr(P, "sculpte"):
            F = P.sculpte(s, X, Y, F, dict(out=out, isl=isl, lane=lane, riv=riv, n1=n1, n2=n2, base=base))
        # Ilots : masses rocheuses ; dehors : collines boisees au nord, ravin au sud
        hi = flou(F, 5) + P.__dict__.get("HAUT_ILOT", 118) + 90 * n2 + 60 * n1
        Z = F + (np.maximum(hi, F + 52) - F) * sstep(10, 100, isl)
        doux = flou(flou(F, 9), 9)                           # dehors : la hauteur des bases se fond dans celle des voies, sans cassure
        F = np.where(out > 0, F + (doux - F) * sstep(20, 420, out), F)
        for nom, p in P.ISLANDS:                             # gouffres : le sol tombe a pic
            if nom in P.CHASMS:
                g = -poly(p, X, Y)
                Z = np.where(g > 0, F - sstep(4, 90, g + n2 * 30) * 1150, Z)
        gy, gx = np.gradient(flou(out, 4), st)
        nord = sstep(.05, .75, -gy)
        colline = sstep(20, 170, out) * (120 + 60 * n2) + sstep(140, 1500, out) * (420 + 300 * n1)
        ravin = sstep(30, 130, out) * (170 + 70 * n2) + sstep(130, 900, out) * (420 + 170 * n1)
        if P.STYLE == "pont":
            # le pont tombe a pic dans le vide ; aux deux bouts, il s'appuie sur la montagne enneigee
            mont = sstep(4300, 5500, np.abs(X - Y) * .7071 + n2 * 260)
            haut = sstep(60, 900, out) * (260 + 190 * n1) + sstep(20, 200, out) * (30 + 40 * n2)
            colline = mont * haut - (1 - mont) * sstep(6, 60, out) * 1400
            ravin = mont * (sstep(40, 420, out) * (150 + 90 * n2) + sstep(420, 1800, out) * 420) + (1 - mont) * sstep(6, 60, out) * 1400
        Z = np.where(out > 0, F + colline * nord - ravin * (1 - nord), Z)
        plat = out < 44

        def bosse(x, y, r0, r1, h):
            nonlocal Z
            q = 1 - np.clip((np.hypot(X - x, Y - y) - r0) / (r1 - r0), 0, 1)
            Z = np.where(plat & (isl < 14), np.maximum(Z, F + h * q), Z)
        socles = [(x, y) + P.DAIS[k] for _, k, _, _, x, y, _ in P.STRUCTURES] + list(P.TERTRES)
        for q in socles:
            bosse(*q)
        zs, pied = s.spawn(X, Y, P.BASE_Z)
        Z = np.where((pied < 0) & plat & (isl < 14), np.maximum(Z, zs), Z)
        calme = sstep(-40, -150, d) * sstep(60, 220, pied)
        for e in P.STAIRS:
            u, _ = s.prog(e, X, Y)
            calme = calme * sstep(40, 190, u * e["run"] - e["run"])
        for x, y, r0, r1, h in socles:
            calme = calme * sstep(20, 150, np.hypot(X - x, Y - y) - r1)
        Z = Z + calme * (bruit(X, Y, 660, 3, 31) * 26 + bruit(X, Y, 240, 2, 32) * 9)
        if getattr(P, "BATIS", None):                        # sous une maison, le sol est plat ; il rejoint le terrain en pente douce
            reste, zz, ww, saut = np.ones(Z.shape, F4), np.zeros(Z.shape, F4), np.full(Z.shape, 1e-9, F4), []
            for q, p in zip(P.BATIS, P.EMPRISES):
                k = np.s_[max(0, int((min(c[1] for c in p) - 600 - s.Y0) / st)):int((max(c[1] for c in p) + 600 - s.Y0) / st) + 2, max(0, int((min(c[0] for c in p) - 600 - s.X0) / st)):int((max(c[0] for c in p) + 600 - s.X0) / st) + 2]
                e = poly(p, X[k], Y[k])
                z0 = float(np.median(Z[k][e < 0]))
                saut.append((round(float(np.abs(Z[k][(e > 0) & (e < 120)] - z0).max())), q[0], q[4]))
                w = 1 - sstep(90, 540, e)
                reste[k] *= 1 - w
                zz[k] += w * w * z0
                ww[k] += w * w
            Z = Z + (zz / ww - Z) * (1 - reste)
            log("batiments : %d, sol releve ou creuse d'au plus" % len(P.BATIS), sorted(saut)[-3:])
        # Sous les marches, le sol visible descend : les dalles posees par-dessus font l'escalier
        bas, Zv = np.zeros(Z.shape, bool), Z.copy()
        for e in P.STAIRS:
            u, cote = s.prog(e, X, Y)
            q = (u < 1 - 8 / e["run"]) & (d < 40) & (np.abs(Z - (e["hi"] + (e["lo"] - e["hi"]) * u)) < 8)
            Zv[q] = Z[q] - 24
            bas |= q
        q = (pied < -10) & (out < 60) & (pied > -P.SPAWNS[0][3] * P.TREAD if P.SPAWNS else False)
        Zv[q] = Z[q] - 24
        bas |= q
        ny, nx = Z.shape
        gy, gx = np.gradient(Z, st)
        N = np.stack([-gx, -gy, np.ones_like(Z)], 2)
        N /= np.linalg.norm(N, axis=2)[..., None]
        kx, ky = max(1, round((s.X1 - s.X0) / 4800)), max(1, round((s.Y1 - s.Y0) / 4800))
        k = 0
        for f in os.listdir(SORTIE):
            if f.startswith("SM_Terrain" + P.NOM) and f.endswith(".mesh"):
                os.remove(os.path.join(SORTIE, f))
        noms = []
        for gj in range(ky):
            for gi in range(kx):
                a, b = (nx - 1) * gi // kx, (nx - 1) * (gi + 1) // kx
                a2, b2 = (ny - 1) * gj // ky, (ny - 1) * (gj + 1) // ky
                q = np.s_[a2:b2 + 1, a:b + 1]
                V = np.stack([X[q], Y[q], Z[q]], 2).reshape(-1, 3)
                U = np.stack([(X[q] - s.X0) / (s.X1 - s.X0), (Y[q] - s.Y0) / (s.Y1 - s.Y0)], 2).reshape(-1, 2)
                w = b - a + 1
                i, j = np.meshgrid(np.arange(w - 1), np.arange(b2 - a2))
                A = (j * w + i).ravel()
                B, C, D = A + 1, A + w + 1, A + w
                e = d[q].ravel()
                off = np.maximum(np.maximum(e[A], e[B]), np.maximum(e[C], e[D])) > 10
                T = np.stack([np.stack([A, D, B], 1), np.stack([B, D, C], 1)], 1)
                m = bas[q].ravel()
                esc = (m[A] | m[B] | m[C] | m[D]) & ~off
                vrai, V[:, 2] = V[:, 2].copy(), Zv[q].ravel()
                for lettre, keep in (("T", ~off & ~esc), ("I", off), ("V", esc), ("E", esc)):
                    if lettre == "E":
                        V[:, 2] = vrai
                    if not keep.any():
                        continue
                    t = T[keep].reshape(-1, 3)
                    u, inv = np.unique(t, return_inverse=True)
                    nom = "SM_Terrain%s%s%d" % (P.NOM, lettre, k)
                    noms.append(nom)
                    with open(os.path.join(SORTIE, nom + ".mesh"), "wb") as h:
                        h.write(struct.pack("<II", len(u), len(t)))
                        for arr in (V[u], N[q].reshape(-1, 3)[u], U[u], np.ones((len(u), 4))):
                            h.write(arr.astype("<f4").tobytes())
                        h.write(inv.reshape(-1, 3).astype("<i4").tobytes())
                k += 1
        with open(os.path.join(SORTIE, "_hauteur_%s.bin" % P.NOM), "wb") as h:
            h.write(struct.pack("<II3f", nx, ny, s.X0, s.Y0, st))
            for A in (Z, d, base.astype(F4), riv):
                h.write(A.astype("<f4").tobytes())
        s.Z, s.d, s.X, s.Y = Z, d, X, Y
        log("relief : %d x %d, de %.0f a %.0f, %d morceaux" % (nx, ny, Z.min(), Z.max(), len(noms)))

    def lit(s):
        """Relit le relief deja calcule."""
        with open(os.path.join(SORTIE, "_hauteur_%s.bin" % s.P.NOM), "rb") as h:
            nx, ny, *_ = struct.unpack("<II3f", h.read(20))
            return [np.frombuffer(h.read(nx * ny * 4), "<f4").reshape(ny, nx) for _ in range(4)]

    def sol(s):
        P = s.P
        W = 4096
        H = int(round(W * (s.Y1 - s.Y0) / (s.X1 - s.X0) / 4)) * 4
        x, y = s.grille(W // 2, H // 2)
        out, isl, lane, riv = [up(f, W, H) for f in s.champs(x, y)]
        isl = np.maximum(isl, up(s.bat, W, H))
        n3 = up(bruit(x, y, 96, 2, 3), W, H)
        x, y = s.grille(W // 4, H // 4)
        n1, n2 = up(bruit(x, y, 1040, 4, 1), W, H), up(bruit(x, y, 340, 4, 2), W, H)
        Z, _, base, _ = s.lit()
        base = up(np.ascontiguousarray(base), W, H)
        X, Y = s.grille(W, H)
        d = np.maximum(out, isl)
        w = n1 * 90 + n2 * 70 + n3 * 26
        pas = np.zeros_like(X)
        for e in P.STAIRS:
            pas = np.maximum(pas, 1 - sstep(80, 330, seg(X, Y, e["p"], e["q"]) - e["run"] + w))
        for x, y, R, n in P.SPAWNS:
            pas = np.maximum(pas, 1 - sstep(60, 300, np.hypot(X - x, Y - y) - R - n * P.TREAD + w))
        slab = 1 - sstep(P.__dict__.get("VOIE_L", 330), P.__dict__.get("VOIE_L", 330) + 240, lane + w)
        for x, y, r0, r1, h in list(P.TERTRES) + [(q[4], q[5]) + P.DAIS[q[1]] for q in P.STRUCTURES]:
            slab = np.maximum(slab, (1 - sstep(r1, r1 + 240, np.hypot(X - x, Y - y) + w)) * .95)
        foret = (1 - base) * sstep(430, 700, lane)
        vieux = np.maximum(sstep(.10, .34, n1 + n2 * .5 + n3 * .15) * .62, sstep(.02, .30, n1 + n2 * .6 + n3 * .2) * .80 * foret)
        slab = np.maximum(np.maximum(slab, pas), vieux)
        nappe = sstep(.10, .40, n1 * .8 + n2 * .8 + n3 * .30)
        pied = sstep(-165, -20, d + w * .8)
        slab = np.maximum(slab * (1 - .42 * sstep(.08, .38, n2 + n1 * .5 + n3 * .35) * (1 - foret)), base * (1 - np.maximum(nappe * .50, pied * .66)))
        eau = sstep(120, -110, riv + n2 * 60 + n3 * 20) * (1 - base) if P.RIVER else np.zeros_like(X)
        berge = sstep(330, 60, riv + w) * (1 - eau) * (1 - base) * (1 - sstep(520, 200, lane) * .8) if P.RIVER else eau
        slab = slab * (1 - np.maximum(eau, berge * .75))
        lit = np.maximum(sstep(-130, -5, d + w * .8) * (1 - base * .75), sstep(-40, 30, d)) * (1 - eau)
        dirt = np.clip(1 - slab, 0, 1)
        sh = np.clip(sstep(-190, 15, d) * .62 + sstep(0, 60, d) * .2, 0, 1)
        png("T_Sol" + P.NOM, np.stack([dirt, slab, lit, 1 - sh], 2))
        # quatrieme valeur : sous-bois des ilots et des dehors, plus sombre que les chemins
        libre = getattr(P, "quatrieme", lambda s_, X_, Y_, c: sstep(-46, 34, c["d"] + w * .25))(s, X, Y, dict(out=out, isl=isl, lane=lane, n1=n1, n2=n2, n3=n3, d=d))
        jg = foret * sstep(90, 260, riv) if P.RIVER else foret
        png("T_Zone" + P.NOM, np.stack([base, np.clip(jg, 0, 1), eau, np.clip(libre, 0, 1)], 2)[::2, ::2])
        if hasattr(P, "biomes"):
            x, y = s.grille(W // 2, H // 2)
            png("T_Biome" + P.NOM, np.stack([np.clip(q, 0, 1) for q in P.biomes(np, x, y, n1[::2, ::2], n2[::2, ::2])], 2))
        log("sol : %d x %d" % (W, H))

    def apercu(s):
        """Relief ombre, etages et batiments : pour juger le plan d'un coup d'oeil."""
        P = s.P
        Z, d, base, riv = s.lit()
        gy, gx = np.gradient(Z, s.PAS)
        l = np.clip(.62 - gx * .55 - gy * .75, .12, 1.4)
        C = np.where((d > 0)[..., None], np.array((.20, .27, .24)), np.array((.58, .56, .50)))
        C = C * (1 - .35 * base[..., None]) + np.array((.42, .36, .20)) * base[..., None] * (d < 0)[..., None] * .6
        C = np.where(((riv < 0) & (d < 0) & (base < .5))[..., None], np.array((.22, .42, .52)), C) * l[..., None]
        H, W = Z.shape
        xs, ys = s.X0 + np.arange(W) * s.PAS, s.Y0 + np.arange(H) * s.PAS
        X, Y = np.meshgrid(xs, ys)
        for x, y, a, b, an in P.BRUSHES:
            c, q = math.cos(math.radians(an)), math.sin(math.radians(an))
            C[(np.abs((X - x) * c + (Y - y) * q) < a) & (np.abs(-(X - x) * q + (Y - y) * c) < b)] = (.25, .75, .35)
        for ln in P.ROUTES:
            for a, b in zip(ln, ln[1:]):
                i0, i1 = np.searchsorted(xs, (min(a[0], b[0]) - 90, max(a[0], b[0]) + 90))
                j0, j1 = np.searchsorted(ys, (min(a[1], b[1]) - 90, max(a[1], b[1]) + 90))
                k = np.s_[j0:j1, i0:i1]
                C[k][seg(X[k], Y[k], a, b) < 26] = (.95, .85, .5)
        for q in P.STRUCTURES:
            x, y, cap = q[4], q[5], math.radians(q[6])
            co = (.2, .5, 1) if q[0] == "bleu" else (1, .25, .2)
            C[np.hypot(X - x, Y - y) < {"nexus": 230, "inhib": 150, "turret": 110}[q[1]]] = co
            C[seg(X, Y, (x, y), (x + math.cos(cap) * 330, y + math.sin(cap) * 330)) < 24] = (1, 1, 1)
        for c in P.CAMPS:
            C[np.hypot(X - c[1], Y - c[2]) < 120] = (.9, .5, .95)
        for q in getattr(P, "POINTS", []):
            C[np.abs(np.hypot(X - q[1], Y - q[2]) - 300) < 30] = (1, .9, .3)
        for p in getattr(P, "EMPRISES", []):
            C[poly(p, X, Y) < 0] = (.78, .52, .40)
        png("carte_" + P.NOM, np.repeat(np.repeat(C, 2, 0), 2, 1), VUES)
        log("apercu")

    def mini(s):
        """Mini-carte peinte, aux memes regles que celle du Bois-sans-Aube."""
        P = s.P
        W = 1024
        H = int(round(W * (P.MAX_Y - P.MIN_Y) / (P.MAX_X - P.MIN_X)))
        X, Y = np.meshgrid(P.MIN_X + (np.arange(W) + .5) / W * (P.MAX_X - P.MIN_X), P.MIN_Y + (np.arange(H) + .5) / H * (P.MAX_Y - P.MIN_Y))
        X, Y = X.astype(F4), Y.astype(F4)
        out, isl, lane, riv = s.champs(X, Y)
        Zg, _, bg, _ = s.lit()
        u, v = (X - s.X0) / s.PAS, (Y - s.Y0) / s.PAS
        i, j = u.astype(int), v.astype(int)
        base = bg[j, i]
        n, n2 = bruit(X, Y, 1240, 4, 9), bruit(X, Y, 300, 3, 10)

        def c(h):
            return np.array([int(h[k:k + 2], 16) / 255 for k in (0, 2, 4)], F4) ** 2.2

        def mix(a, b, t):
            return a + (b - a) * np.asarray(t)[..., None]
        T = {"val": dict(v1="7A7868", v2="555A46", j1="3E4B38", j2="26322B", b="858070", f1="0F2119", f2="1C3A2A", bord="B9B196"),
             "pont": dict(v1="A9B4C4", v2="7F8DA2", j1="A9B4C4", j2="7F8DA2", b="98A3B4", f1="0B1420", f2="1A2C44", bord="E6EEF8"),
             "ile": dict(v1="867C66", v2="5F5B47", j1="4A5540", j2="2F3A32", b="858070", f1="0F1E1C", f2="1D3530", bord="B9B196"),
             "cratere": dict(v1="8C7E70", v2="5E5650", j1="6A5C54", j2="463E42", b="8A7C6C", f1="1A1420", f2="2E2434", bord="C9B48C")}[P.STYLE]
        cote = sstep(-5200, 5200, X * P.AXE[0] + Y * P.AXE[1])
        voie = mix(c(T["v1"]) * np.ones(X.shape + (3,)), c(T["v2"]), sstep(.02, .42, n + n2 * .5) * .55)
        jungle = mix(c(T["j1"]), c(T["j2"]), sstep(-.25, .30, n + n2 * .4))
        # Chaque morceau de l'Ile garde la couleur de son sol, avec une lisiere dechiree
        teinte = np.zeros(X.shape + (3,), F4)
        poids = np.zeros(X.shape, F4)
        for q in getattr(P, "REGIONS", []):
            k = 1 - sstep(.86, 1.22, np.hypot(X - q[2], Y - q[3]) / q[4] + n2 * .16 + n * .10)
            teinte += c({"noeud": "7E8796", "forteresse": "6E7C93", "ville": "6A6488", "desert": "B08A54", "neige": "B9C8DA", "canopee": "2E6A5C", "port": "8A6A60", "carriere": "8C8478", "forge": "7E4A38",
                         "marais": "8A938C", "temple": "5E7A40", "plaine": "9A8A52", "ruine": "6C6696", "verger": "6A6A34", "noyee": "3E7480", "envers": "7A4C7E"}[q[5]]) * k[..., None]
            poids += k
        if hasattr(P, "REGIONS"):
            t0 = teinte / np.maximum(poids, 1e-3)[..., None] * (.82 + .55 * n2 + .30 * n)[..., None]
            pt = np.minimum(poids, 1)
            jungle = mix(jungle, t0, pt * .86)
            voie = mix(voie, t0 * 1.35, pt * .45)
        G = mix(jungle, voie, 1 - sstep(300, 600, lane + n2 * 160))
        G = mix(G, c(T["b"]) * (1 + .3 * n2)[..., None], base * (.45 if hasattr(P, "REGIONS") else 1))
        joints = np.minimum(np.abs(np.mod(X + 60 * np.floor(Y / 210) * 2.3, 330) - 165) / 165, np.abs(np.mod(Y, 210) - 105) / 105)
        G = G * (1 + .20 * n2 + .10 * n - .14 * np.maximum(base, lane < 420) * (joints < .10))[..., None]
        if P.RIVER:
            e = sstep(90, -110, riv + n2 * 60) * (1 - base)
            onde = .5 + .5 * np.sin((X + Y) / 95 + n2 * 9)
            G = mix(G, mix(c("2E6277"), c("4C8FA0"), onde * .35), e * .92)
            G = mix(G, c("93B7B4"), np.exp(-((riv + n2 * 60 - 10) / 40) ** 2) * .40 * (1 - base))
        for e in P.STAIRS:
            pu, k = s.prog(e, X, Y)
            G = mix(G, c("BDB7A4"), ((pu < 1) & (k > 0)) * (np.mod(pu * e["steps"], 1) < .62) * .72)
        for x, y, R, nb in P.SPAWNS:
            f = np.hypot(X - x, Y - y)
            for k in range(nb + 1):
                G = mix(G, c("C6C0B0"), (np.abs(f - R - k * P.TREAD) < 15) * .7)
            col = mix(c("3F86C8"), c("C24A3C"), cote)
            G = mix(G, col, (1 - sstep(R * .7, R, f)) * .72)
            G = G + mix(c("1C4C86"), c("7A241E"), cote) * (np.exp(-(f / 1700) ** 2) * .85)[..., None]
        for q in getattr(P, "FOSSES", []):
            f = np.hypot(X - q[1], Y - q[2])
            G = mix(G, c({"silure": "2B4A42", "vouivre": "5A3A34"}[q[0]]), (1 - sstep(q[3] * .6, q[3], f)) * .85)
            G = mix(G, c("C2A25E"), (1 - sstep(8, 30, np.abs(f - q[3] * .72))) * .6)
        for x, y, r0, r1, h in P.TERTRES:
            f = np.hypot(X - x, Y - y)
            G = mix(G, c("8F8672"), (1 - sstep(r0, r1, f)) * .75)
            G = mix(G, c("C9B48C"), (1 - sstep(8, 30, np.abs(f - r0))) * .75)
        for x, y, a, b, an in P.BRUSHES:
            co, si = np.cos(np.radians(an)), np.sin(np.radians(an))
            p, q = ((X - x) * co + (Y - y) * si) / (a + 40), (-(X - x) * si + (Y - y) * co) / (b + 45)
            t = (1 - sstep(.78, 1.0, (p ** 4 + q ** 4) ** .25 + n2 * .12)) * (isl < 5) * (out < 5)
            G = mix(G, c("3F7A4C") * (1 + 1.1 * n2)[..., None], t)
        g = np.random.default_rng(5)
        px, py = (P.MAX_X - P.MIN_X) / W, (P.MAX_Y - P.MIN_Y) / H
        haut = np.zeros(X.shape, F4)
        hors = np.maximum(isl, out)
        for x, y, r in zip(g.uniform(P.MIN_X, P.MAX_X, 7600), g.uniform(P.MIN_Y, P.MAX_Y, 7600), g.uniform(80, 210, 7600)):
            i, j = min(int((x - P.MIN_X) / px), W - 1), min(int((y - P.MIN_Y) / py), H - 1)
            q = hors[j, i]
            if q < 25:
                continue
            r = min(r, 60 + q)
            a, b = int(r / px) + 2, int(r / py) + 2
            k = np.s_[max(0, j - b):j + b + 1, max(0, i - a):i + a + 1]
            haut[k] = np.maximum(haut[k], np.sqrt(np.clip(1 - ((X[k] - x) ** 2 + (Y[k] - y) ** 2) / r ** 2, 0, 1)) * (.55 + r / 420))
        bois = sstep(-6, 26, hors)
        gy, gx = np.gradient(haut)
        lum = np.clip(.42 + .62 * haut - (gx + gy * 1.2) * 1.15, .10, 1.7)
        Fo = mix(c(T["f1"]), c(T["f2"]), sstep(-.2, .3, n)) * lum[..., None]
        Fo = Fo * (1 - .62 * sstep(120, 1500, out))[..., None]
        G = G * (1 - .55 * np.exp(-(np.clip(-hors, 0, None) / 95) ** 2) * (1 - bois))[..., None]
        G = mix(G, Fo, bois)
        TOITS = dict(The="7A5C96", Don="6D7FA0", Imm="80688C", Cas="66789A", Mai="96705A", Hal="8E5A44", Han="A05848", Gra="9C8048")
        for (nom, x, y, cap, _), p in zip(getattr(P, "BATIS", []), getattr(P, "EMPRISES", [])):      # batiments ou l'on entre : un toit a deux pans, une ombre au pied
            e = poly(p, X, Y)
            a = math.radians(cap)
            cote_ = (X - x) * math.cos(a) + (Y - y) * math.sin(a)
            G = G * (1 - .5 * np.exp(-(np.clip(e, 0, None) / 90) ** 2) * (e > 0))[..., None]
            G = mix(G, c(TOITS[nom[:3]]) * (1 + .34 * np.where(cote_ > 0, 1, -1) * (1 if math.sin(a) + math.cos(a) > 0 else -1) + .5 * n2)[..., None], sstep(14, -14, e))
            G = mix(G, c(T["bord"]), (1 - sstep(10, 40, np.abs(e + 20))) * .55)
        for p in getattr(P, "MURAILLES", []):
            G = mix(G, c("9A9484") * (1 + .5 * n2)[..., None], sstep(8, -8, poly(p, X, Y)))
        G = mix(G, c(T["bord"]), np.maximum((1 - sstep(10, 36, np.abs(out + 4))) * .55, (1 - sstep(8, 30, np.abs(isl - 4))) * .42))
        G = np.clip(G * 1.12, 0, 1) ** (1 / 2.2)
        png("T_Minimap" + P.NOM, np.concatenate([G, np.ones(X.shape + (1,))], 2))
        log("mini-carte %d x %d" % (W, H))


if __name__ == "__main__":
    P = importlib.import_module("plans." + sys.argv[1]).P
    t = Terrain(P)
    for q in sys.argv[2:]:
        getattr(t, q)()
    log("FINI")
