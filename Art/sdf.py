"""Atelier de sculpture par volumes : champs de distance fondus entre eux, plaques d'armure tirees du corps, maillage OpenVDB.

Vol(lo, hi, pas) porte une grille ; add/sub fondent une forme dans le champ courant ; mesh() en sort une peau lisse.
"""
import math

import bpy
import numpy as np
import openvdb

from blib import apply_mod, getN, getV, mesh, setV, spline


def smin(a, b, k):
    if k <= 0:
        return np.minimum(a, b)
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.minimum(a, b) - h * h * k * .25


def smax(a, b, k=0.0):
    return -smin(-a, -b, k)


# ------------------------------------------------------------------ Formes : (fonction, bas, haut)
def ell(c, r, R=None):
    c, r = np.asarray(c, np.float32), np.asarray((r, r, r) if np.isscalar(r) else r, np.float32)

    def f(x, y, z):
        p = [x - c[0], y - c[1], z - c[2]]
        if R is not None:
            p = [R[0, i] * p[0] + R[1, i] * p[1] + R[2, i] * p[2] for i in range(3)]
        a = np.sqrt((p[0] / r[0]) ** 2 + (p[1] / r[1]) ** 2 + (p[2] / r[2]) ** 2) + 1e-6
        b = np.sqrt((p[0] / r[0] ** 2) ** 2 + (p[1] / r[1] ** 2) ** 2 + (p[2] / r[2] ** 2) ** 2) + 1e-6
        return a * (a - 1) / b
    m = r if R is None else np.sqrt((np.abs(R) ** 2 @ (r ** 2)))
    return f, c - m, c + m


def limb(pts, rad, n=None, flat=None):
    """Courbe epaisse a rayon variable ; flat = (axe, facteur) ecrase la section dans une direction."""
    n = n or 5 * (len(pts) - 1) + 1
    S = spline(pts, n).astype(np.float32) if len(pts) > 2 else np.linspace(pts[0], pts[1], n).astype(np.float32)
    W = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(rad)), rad).astype(np.float32)
    if flat:
        ax = np.asarray(flat[0], np.float32)
        ax = ax / np.linalg.norm(ax)
        g = 1 / flat[1] - 1

    def f(x, y, z):
        d = None
        for a, b, ra, rb in zip(S, S[1:], W, W[1:]):
            v = b - a
            q = float(v @ v) + 1e-9
            px, py, pz = x - a[0], y - a[1], z - a[2]
            t = np.clip((px * v[0] + py * v[1] + pz * v[2]) / q, 0, 1)
            px, py, pz = px - t * v[0], py - t * v[1], pz - t * v[2]
            if flat:
                w = (px * ax[0] + py * ax[1] + pz * ax[2]) * g
                px, py, pz = px + ax[0] * w, py + ax[1] * w, pz + ax[2] * w
            e = np.sqrt(px * px + py * py + pz * pz) - (ra + (rb - ra) * t)
            d = e if d is None else np.minimum(d, e)
        return d
    return f, (S - W[:, None]).min(0), (S + W[:, None]).max(0)


def box(c, h, r=0.0, R=None):
    c, h = np.asarray(c, np.float32), np.asarray(h, np.float32)

    def f(x, y, z):
        p = [x - c[0], y - c[1], z - c[2]]
        if R is not None:
            p = [R[0, i] * p[0] + R[1, i] * p[1] + R[2, i] * p[2] for i in range(3)]
        q = [np.abs(p[i]) - h[i] + r for i in range(3)]
        o = np.sqrt(np.maximum(q[0], 0) ** 2 + np.maximum(q[1], 0) ** 2 + np.maximum(q[2], 0) ** 2)
        return o + np.minimum(np.maximum(q[0], np.maximum(q[1], q[2])), 0) - r
    m = np.full(3, np.linalg.norm(h)) if R is not None else h
    return f, c - m, c + m


def mir(p):
    """Forme symetrique : p et son reflet en X."""
    f, a, b = p
    m = max(abs(a[0]), abs(b[0]))
    return (lambda x, y, z: f(np.abs(x), y, z)), np.array([-m, a[1], a[2]]), np.array([m, b[1], b[2]])


class Vol:
    def __init__(s, lo, hi, h):
        s.lo, s.h = np.asarray(lo, np.float32), h
        s.n = np.ceil((np.asarray(hi) - s.lo) / h).astype(int) + 1
        ax = [s.lo[i] + np.arange(s.n[i], dtype=np.float32) * h for i in range(3)]
        s.ax = ax
        s.X, s.Y, s.Z = ax[0][:, None, None], ax[1][None, :, None], ax[2][None, None, :]
        s.D = np.full(s.n, 99., np.float32)

    def new(s, v=99.):
        """Nouveau champ sur la meme grille."""
        o = object.__new__(Vol)
        o.__dict__.update(s.__dict__)
        o.D = np.full(s.n, v, np.float32)
        return o

    def full(s, p):
        """Champ complet d'une forme sur toute la grille."""
        return np.broadcast_to(p[0](s.X, s.Y, s.Z), s.n).astype(np.float32)

    def _sl(s, p, m):
        i0 = np.clip(np.floor((p[1] - m - s.lo) / s.h).astype(int), 0, s.n)
        i1 = np.clip(np.ceil((p[2] + m - s.lo) / s.h).astype(int) + 1, 0, s.n)
        return np.s_[i0[0]:i1[0], i0[1]:i1[1], i0[2]:i1[2]]

    def _op(s, p, k, fn, m):
        q = s._sl(p, m)
        d = p[0](s.X[q[0]], s.Y[:, q[1]], s.Z[:, :, q[2]])
        s.D[q] = fn(s.D[q], d)
        return s

    def add(s, p, k=0.0):
        return s._op(p, k, lambda a, b: smin(a, b, k), max(k, 2) + 4 * s.h)

    def sub(s, p, k=0.0):
        return s._op(p, k, lambda a, b: smax(a, -b, k), k + 2 * s.h)

    def at(s, D, P):
        """Valeur interpolee d'un champ aux points P (N,3)."""
        q = (np.asarray(P, np.float32) - s.lo) / s.h
        i = np.clip(np.floor(q).astype(int), 0, s.n - 2)
        f = np.clip(q - i, 0, 1)
        r = 0
        for dx in (0, 1):
            for dy in (0, 1):
                for dz in (0, 1):
                    r = r + D[i[:, 0] + dx, i[:, 1] + dy, i[:, 2] + dz] * (f[:, 0] if dx else 1 - f[:, 0]) * (f[:, 1] if dy else 1 - f[:, 1]) * (f[:, 2] if dz else 1 - f[:, 2])
        return r

    def onto(s, D, P, d=(0, -1, 0), off=0.0, far=40.0):
        """Projette des points sur la surface D = off, en venant de l'exterieur le long de -d."""
        P, d = np.asarray(P, np.float32), np.asarray(d, np.float32)
        out = P.copy()
        t = np.arange(far, -far, -s.h * .7)
        for i, p in enumerate(P):
            v = s.at(D, p + d * t[:, None]) - off
            k = np.argmax(v < 0)
            if v[k] < 0:
                a, b = v[k - 1] if k else 1, v[k]
                out[i] = p + d * (t[k] + s.h * .7 * (-b) / (a - b + 1e-6))
        return out

    def mesh(s, D, mat, faces=None, smooth=0, name="v"):
        D = np.minimum(D, 99).astype(np.float32)
        for a in range(3):                                   # bords fermes
            for e in (0, -1):
                q = [slice(None)] * 3
                q[a] = e
                D[tuple(q)] = np.maximum(D[tuple(q)], s.h * .5)
        g = openvdb.FloatGrid(3.0)
        g.copyFromArray(np.clip(D / s.h, -3, 3))
        P, T, Q = g.convertToPolygons(0.0, 0.0)
        if not len(P):
            raise ValueError("volume vide : " + name)
        P = P * s.h + s.lo
        F = [tuple(q) for q in Q] + [tuple(q) for q in T]
        o = mesh(name, P, F, mat)
        v = P[Q]
        if len(Q) and float((np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0]) * v[:, 0]).sum()) < 0:
            o.data.flip_normals()
        if smooth:
            apply_mod(o, "SMOOTH", factor=.5, iterations=smooth)
        if faces and len(F) * 2 > faces:
            apply_mod(o, "DECIMATE", ratio=faces / (len(F) * 2))
        o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))
        return o


def bead(a, b, r):
    """Boudin de rayon r le long de l'intersection des surfaces a = 0 et b = 0."""
    return np.sqrt(a * a + b * b) - r


def plate(C, lo, hi, reg, k=.5):
    """Plaque entre deux decalages du champ C, limitee a la region reg < 0, bords adoucis."""
    return smax(smax(C - hi, lo - C, k * .4), reg, k)


def mirror(o):
    """Copie symetrique en X."""
    c = o.copy()
    c.data = o.data.copy()
    bpy.context.collection.objects.link(c)
    setV(c, getV(c) * (-1, 1, 1))
    c.data.flip_normals()
    return c
