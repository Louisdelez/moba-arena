"""Finition des champions avec TextureCraft (suite ArtCraft, logiciel libre) : coups de pinceau, usure des bords, crasse.

Travail : finition.py -- <numero du champion> [taille]
Part de T_H<i>_C/_M.png et SK_H<i>.mesh (Saved/Art), garde les originaux dans Saved/Art/brut, reecrit les textures.
La cuisson se fait sur le processeur : celle sur carte graphique se fige avec TextureCraft 0.7.4.
"""
import json
import os
import shutil
import struct
import subprocess
import sys
import time

import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ARGS = sys.argv[sys.argv.index("--") + 1:]
sys.argv = [sys.argv[0], "--"]
sys.path.insert(0, HERE)
from blib import OUT, log, save_png                                  # noqa: E402

TC = r"D:\Programmes\ArtCraft\texturecraft\texturecraft-0.7.4-windows-x64-portable\texturecraft-cli.exe"
BRUT, TMP = os.path.join(OUT, "brut"), os.path.join(OUT, "tcraft")


def lis(p):
    im = bpy.data.images.load(p)
    im.colorspace_settings.name = "Non-Color"
    im.alpha_mode = "CHANNEL_PACKED"
    w, h = im.size
    A = np.empty(w * h * 4, np.float32)
    im.pixels.foreach_get(A)
    bpy.data.images.remove(im)
    return A.reshape(h, w, 4)[::-1].copy()


def maille(nom, obj):
    """Notre format -> OBJ (Y en haut). Rend positions (cm), UV et triangles."""
    with open(os.path.join(OUT, nom + ".mesh"), "rb") as h:
        nv, nt = struct.unpack("<II", h.read(8))
        r = lambda k: np.frombuffer(h.read(4 * nv * k), "<f4").reshape(nv, k)
        V, N, U = r(3).copy(), r(3).copy(), r(2).copy()
        r(4)
        T = np.frombuffer(h.read(12 * nt), "<i4").reshape(nt, 3)
    V[:, 1] *= -1
    N[:, 1] *= -1
    f = lambda X: np.stack([X[:, 0], X[:, 2], -X[:, 1]], 1)
    with open(obj, "w") as h:
        h.write("o corps\nusemtl corps\n")
        np.savetxt(h, f(V) / 100, "v %.5f %.5f %.5f")
        np.savetxt(h, np.stack([U[:, 0], 1 - U[:, 1]], 1), "vt %.6f %.6f")
        np.savetxt(h, f(N), "vn %.3f %.3f %.3f")
        np.savetxt(h, np.repeat(T + 1, 3, 1), "f %d/%d/%d %d/%d/%d %d/%d/%d")
    return V, U, T


def zone(U, T, garde, n):
    """Image blanche sur les triangles gardes (dans les textures)."""
    M = np.zeros((n, n), np.float32)
    for a, b, c in U[T[garde]] * n:
        x0, y0 = np.maximum(np.floor(np.minimum(np.minimum(a, b), c)).astype(int) - 1, 0)
        x1, y1 = np.minimum(np.ceil(np.maximum(np.maximum(a, b), c)).astype(int) + 2, n)
        d = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if abs(d) < 1e-9:
            continue
        y, x = np.mgrid[y0:y1, x0:x1] + .5
        s = ((x - a[0]) * (c[1] - a[1]) - (y - a[1]) * (c[0] - a[0])) / d
        t = ((b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0])) / d
        M[y0:y1, x0:x1][(s > -.08) & (t > -.08) & (s + t < 1.08)] = 1
    return M


def tcraft(i, obj, n):
    """Peinture, crasse et usure par TextureCraft. Rend les trois images."""
    p = lambda x: os.path.join(TMP, x).replace("\\", "/")
    c = lambda id_, **k: dict(id=id_, params=k)
    pas = [
        c("textureSet.resolution", resolution=n),
        c("bake.run", cpu=True, resolution=2048, antialiasing=1, maps=["ambientOcclusion", "curvature"], curvatureMethod="mesh", ao=dict(rays=32, maxDistance=.12)),
        c("resource.import", path=os.path.join(BRUT, "T_H%d_C.png" % i).replace("\\", "/")),
        c("layer.add.fill", name="Crasse", color="#33211a"), c("mask.add.black"),
        c("effect.add.generator", generator="dirt", wearLevel=.5, wearContrast=.45, grungeAmount=.8), c("mask.export", path=p("crasse%d.png" % i)), c("layer.remove"),
        c("layer.add.fill", name="Usure", color="#c9d2e2"), c("mask.add.black"),
        c("effect.add.generator", generator="edgeWear", wearLevel=.52, wearContrast=.75, grungeAmount=.8), c("mask.export", path=p("usure%d.png" % i)), c("layer.remove"),
        c("layer.add.image", name="T_H%d_C.png" % i, channel="baseColor", projection="uv"),
        c("effect.add.filter", target="content", filter="anisotropicKuwahara", radius=4 * n / 4096)]
    sortie = p("H%d.tcraft" % i)
    if os.path.exists(sortie):
        os.remove(sortie)
    with open(p("lot%d.json" % i), "w", encoding="utf-8") as f:
        json.dump(dict(open=obj.replace("\\", "/"), steps=pas, save=sortie), f)
    t = time.time()
    r = subprocess.run([TC, "batch", p("lot%d.json" % i)], capture_output=True, text=True, timeout=100, stdin=subprocess.DEVNULL)
    if r.returncode:
        raise RuntimeError("TextureCraft : " + r.stderr[-400:] + r.stdout[-300:])
    r = subprocess.run([TC, "export", sortie, p("exp%d" % i), "--size", str(n), "--format", "png"], capture_output=True, text=True, timeout=100, stdin=subprocess.DEVNULL)
    if r.returncode:
        raise RuntimeError("TextureCraft : " + r.stderr[-400:])
    log("TextureCraft %.0f s" % (time.time() - t))
    e = [f for f in os.listdir(p("exp%d" % i)) if "baseColor" in f][0]
    return lis(p("exp%d/%s" % (i, e))), lis(p("crasse%d.png" % i))[..., 0], lis(p("usure%d.png" % i))[..., 0]


def finition(i, n=4096, pinceau=.70, crasse=.42, usure=.60):
    os.makedirs(BRUT, exist_ok=True)
    os.makedirs(TMP, exist_ok=True)
    for x in "CM":
        a, b = os.path.join(OUT, "T_H%d_%s.png" % (i, x)), os.path.join(BRUT, "T_H%d_%s.png" % (i, x))
        marque = b + ".fait"                                         # evite de finir deux fois la meme image
        if not (os.path.exists(marque) and abs(os.path.getmtime(a) - float(open(marque).read())) < 2):
            shutil.copy2(a, b)
    C, M = (lis(os.path.join(BRUT, "T_H%d_%s.png" % (i, x))) for x in "CM")
    n = C.shape[0]
    obj = os.path.join(TMP, "H%d.obj" % i)
    V, U, T = maille("SK_H%d" % i, obj)
    K, D, W = tcraft(i, obj, n)
    G = V[T].mean(1)
    tete = zone(U, T, (G[:, 2] > 150) & (np.abs(G[:, 0]) < 13) & (G[:, 1] < 12), n)
    log("lu", C.shape, "alpha C %.2f-%.2f M %.2f-%.2f" % (C[..., 3].min(), C[..., 3].max(), M[..., 3].min(), M[..., 3].max()), "metal %.2f" % M[..., 2].mean(), "tete %.3f" % tete.mean())
    lueur = np.clip(M[..., 3] * 4, 0, 1) if M[..., 3].min() < .5 else np.zeros((n, n), np.float32)
    libre, metal, t = 1 - lueur, M[..., 2:3], tete[..., None]
    c = C[..., :3]
    b = c + (K[..., :3] - c) * pinceau * (1 - .85 * t) * libre[..., None]
    d = (D * libre)[..., None] * crasse * (1 - .9 * t)
    b = b * (1 - d * np.array([.62, .74, .80], np.float32))
    W = np.clip((W - .30) / .45, 0, 1)                                    # les fins traits de plis ne sont pas de l'usure
    u = (W * libre)[..., None] * usure * (1 - t) * np.where(metal > .5, 1, .12)
    l = b.mean(-1, keepdims=True)
    clair = np.where(metal > .5, np.array([.74, .79, .88], np.float32) * (.55 + .6 * l), b * 1.30 + .07)
    b = b + (clair - b) * u
    M[..., 1] = np.clip(M[..., 1] + d[..., 0] * .25 - u[..., 0] * metal[..., 0] * .18, 0, 1)
    save_png("T_H%d_C" % i, np.concatenate([np.clip(b, 0, 1), C[..., 3:]], -1)[::-1])
    save_png("T_H%d_M" % i, M[::-1])
    for x in "CM":
        a = os.path.join(OUT, "T_H%d_%s.png" % (i, x))
        with open(os.path.join(BRUT, "T_H%d_%s.png.fait" % (i, x)), "w") as f:
            f.write(str(os.path.getmtime(a)))
    log("finition H%d" % i, "FINI")


if __name__ == "__main__":
    finition(int(ARGS[0]))
