"""Champions, seconde version : anatomie d'adulte, vrais visages, armures ajustees au corps, peinture sombre et usee.

Repere Blender : avant = -Y, gauche du personnage = +X.
Lancer : blender -b --factory-startup -P Art/champion.py -- tete0 | champion0
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(os.path.dirname(HERE), "Scripts")]
import bpy
import numpy as np
import heroes as H
import peintre
from blib import *
from heroes import J, SIDES, cape, j, mk, panel, rig, tag, to_hand
from sdf import Vol, bead, box, ell, limb, mir, mirror, plate, smax, smin
from units import M, hairs, horn

RES = int(os.environ.get("MOBA_RES", 4096))
EYE = np.array((0, -3.4, 169.8), np.float32)           # milieu des yeux


def g3(P, c, s):
    return np.exp(-(((P - np.asarray(c)) / s) ** 2).sum(1))


# ------------------------------------------------------------------ Matieres
def peau(name="peau", rough=.52, shade=1.0, doux=.75, glow=False):
    """Peau peinte : couleur par sommet (attribut "peint"), ombres rouges, relief discret."""
    k = Nodes(name)
    at = k.n("Attribute", attribute_name="peint")
    c = at.outputs["Color"]
    n = k.noise(.55, 4)
    c = k.mix(1.0, c, k.mix(k.ramp(n, .30, .70), (.86, .84, .84), (1.10, 1.08, 1.06)), "MULTIPLY")
    a = k.n("AmbientOcclusion", samples=16)
    a.inputs["Distance"].default_value = 3.2
    occ = k.ramp(a.outputs["AO"], .15, .92, 0, 1, False)
    geo = k.n("NewGeometry")
    sp = k.n("SeparateXYZ")
    k.l(geo.outputs["Normal"], sp.inputs[0])
    c = k.mix(k.ramp(occ, .0, .85, .80 * shade, 0), c, k.mix(1.0, c, (.34, .14, .12), "MULTIPLY"))
    c = k.mix(k.ramp(geo.outputs["Pointiness"], .52, .62, 0, .30), c, k.mix(1.0, c, (1.5, 1.42, 1.35), "MULTIPLY"))
    bp = k.n("Bump")
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = .12, 1.0
    k.l(k.noise(3.2, 4, seed=3), bp.inputs["Height"])
    bs, em, out = k.n("BsdfPrincipled"), k.n("Emission"), k.n("OutputMaterial")
    k.l(c, bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = rough
    k.l(bp.outputs[0], bs.inputs["Normal"])
    k.l(bs.outputs[0], out.inputs[0])
    cm, ca = k.n("CombineColor"), k.n("CombineColor")
    for s, q in zip(cm.inputs, (occ, rough, 0.0)):
        k.val(s, q)
    for s, q in zip(ca.inputs, (0.0, at.outputs["Alpha"] if glow else (.14 if doux > 1.2 else 0.0), doux)):
        k.val(s, q)
    a2 = k.n("AmbientOcclusion", samples=12)
    a2.inputs["Distance"].default_value = .55
    ce = k.n("CombineColor")
    for s, q in zip(ce.inputs, (k.ramp(geo.outputs["Pointiness"], .535, .64, 0, .35), a2.outputs["AO"], k.ramp(geo.outputs["Pointiness"], .485, .43))):
        k.val(s, q)
    PASS[k.m.name] = {"tree": k.t, "out": out, "bsdf": bs.outputs[0], "em": em, "C": c, "M": cm.outputs[0], "A": ca.outputs[0], "E": ce.outputs[0], "_bs": bs,
                      **peintre.outils(k, bp.outputs[0], (1, 1, .7))}
    return k.m


def mats(**extra):
    H.mats(**extra)
    M["peau"] = peau()
    M["oeil"] = peau("oeil", .12, .18, 1.35)
    mk("steel", (.105, .118, .155), .42, .8, lo=.30, hi=2.3, edge=2.0, scale=.055, ao=13, bump=.10, bump_scale=.30, cavity=.9)
    mk("dsteel", (.040, .044, .066), .46, .75, lo=.36, hi=2.4, edge=2.0, scale=.06, ao=12, bump=.10, bump_scale=.30, cavity=.9)
    mk("gold", (.330, .175, .052), .40, 1.0, lo=.22, hi=2.0, edge=1.4, cool=.2, ao=8, scale=.10, bump=.12, bump_scale=.5, cavity=.9)
    mk("mail", (.060, .062, .078), .55, .55, bump=1.2, bump_scale=2.4, edge=.7, ao=10)
    mk("hairb", (.050, .025, .014), .55, lo=.50, hi=1.55, streak=(1, 1, .25), scale=.35, edge=.45, ao=5, bump=.4, bump_scale=2.0)


# ------------------------------------------------------------------ Tete
def oeil(s, iris, gaze=0.0, r=1.24, ou=(3.18, -5.30)):
    """Globe : blanc, iris a anneau sombre, pupille, reflet. Peint par anneaux."""
    a = np.concatenate([np.linspace(0, 40, 21), np.linspace(44, 180, 24)])
    seg = 40
    V, C, F = [], [], []
    for t in a:
        for k in range(seg):
            q = 2 * math.pi * k / seg
            V.append((math.sin(math.radians(t)) * math.cos(q) * r, -math.cos(math.radians(t)) * r, math.sin(math.radians(t)) * math.sin(q) * r))
            fib = .82 + .30 * abs(math.sin(q * 9 + math.sin(q * 23)))
            up = .78 + .42 * (math.sin(q) < 0) * min(1, t / 24)
            if t < 9.5:
                c = (.006, .005, .008)
            elif t < 25:
                c = tuple(np.array(iris) * fib * up * 1.7)
            elif t < 30:
                c = tuple(np.array(iris) * .22)
            else:
                w = .46 - .16 * min(1, (t - 30) / 45)
                c = (w, w * .93, w * .88)
            omb = 1 - .62 * sstep(.05, .75, math.sin(math.radians(min(t, 90))) * math.sin(q) * 1.5)      # ombre de la paupiere
            C.append((*(e * omb for e in c), 1))
    n = len(a)
    F = [((i + 1) * seg + k, (i + 1) * seg + (k + 1) % seg, i * seg + (k + 1) % seg, i * seg + k) for i in range(n - 1) for k in range(seg)]      # faces vers l'exterieur, sinon le jeu ne dessine pas l'oeil
    o = mesh("oeil", V, F, M["oeil"])
    set_col(o, "peint", np.array(C, np.float32))
    c = EYE + (s * ou[0], ou[1], 0)
    place(o, tuple(c), (0, 0, s * 5 + gaze))
    g = H.blob(tuple(c + (.38, -.97 * r, .42)), (.20, .10, .20), None, sub=2)
    g.data.materials.append(M["oeil"])
    set_col(g, "peint", np.tile((1, 1, 1, 1), (len(g.data.vertices), 1)))
    return [o, g]


def tete_homme(skin=(.500, .285, .190), iris=(.060, .160, .300), beard=.6, scar=True, h=.22):
    """Tete d'homme adulte. Renvoie le volume et les objets (peau, yeux)."""
    v = Vol(EYE + (-13, -14, -22), EYE + (13, 16, 16), h)
    E = EYE

    def p(x, y, z):
        return (E[0] + x, E[1] + y, E[2] + z)
    L = [([p(*a) for a in q], r) for q, r in []]
    v.add(ell(p(0, 1.7, 3.4), (7.35, 9.5, 8.3)))
    v.add(ell(p(0, -3.0, 5.2), (6.2, 5.4, 5.4)), 2.5)
    v.add(ell(p(0, -2.9, -3.0), (5.9, 5.2, 8.0)), 2.2)
    v.add(limb([p(0, 1.8, -6), p(0, 2.6, -14), p(0, 3.6, -24)], [5.3, 5.9, 7.4]), 2.0)
    v.add(mir(limb([p(6.0, 1.6, -4.2), p(5.75, .2, -7.6), p(4.0, -4.4, -10.1), p(1.4, -7.1, -11.1)], [1.5, 1.7, 1.45, 1.4])), 1.8)
    v.add(ell(p(0, -7.4, -10.7), (2.3, 1.75, 1.55)), 1.3)
    v.add(mir(limb([p(7.0, .4, -1.2), p(5.95, -4.2, -1.9), p(4.3, -6.35, -2.9)], [.6, 1.05, .95])), 2.6)
    v.add(mir(limb([p(6.5, -3.6, 1.6), p(4.4, -7.1, 2.55), p(2.0, -8.3, 2.1), p(.7, -8.35, 1.4)], [.75, .95, .95, .7])), 1.0)
    v.sub(mir(ell(p(3.25, -9.3, -.15), (2.30, 2.1, 1.40))), 1.3)
    v.sub(mir(ell(p(7.9, -4.2, 3.6), (1.7, 3.6, 2.6))), 1.6)
    v.sub(mir(ell(p(5.9, -7.6, -6.4), (1.4, 2.0, 2.4))), 2.6)
    # Muscles du cou, pomme d'Adam
    v.add(mir(limb([p(6.1, 2.4, -5.8), p(4.4, .2, -12.5), p(1.7, -2.0, -19.5)], [1.0, 1.45, 1.0])), 1.1)
    v.add(ell(p(0, -3.1, -14.2), (1.1, 1.0, 1.5)), 1.2)
    # Nez
    v.add(limb([p(0, -8.1, 1.7), p(0, -8.9, -.2), p(0, -10.1, -2.4), p(0, -10.9, -3.9)], [.62, .66, .74, .92]), .9)
    v.add(ell(p(0, -10.75, -4.15), (1.08, 1.02, .88)), .5)
    v.add(mir(limb([p(.60, -7.8, .8), p(.95, -8.6, -1.6), p(1.15, -9.0, -3.6)], [.60, .95, 1.10])), 1.1)
    v.add(ell(p(0, -9.1, -4.35), (1.0, 1.9, .70)), .5)
    v.add(mir(ell(p(1.42, -9.15, -4.40), (.80, 1.25, .78))), .45)
    v.sub(mir(ell(p(.72, -10.2, -5.12), (.42, .68, .40))), .22)
    # Bouche
    v.add(ell(p(0, -7.2, -7.1), (3.0, 2.0, 2.3)), 1.4)
    v.sub(limb([p(0, -9.75, -5.2), p(0, -9.65, -6.2)], [.22, .30]), .5)
    v.add(limb([p(-2.55, -8.2, -7.10), p(-1.1, -9.02, -6.72), p(0, -9.18, -6.90), p(1.1, -9.02, -6.72), p(2.55, -8.2, -7.10)], [.15, .30, .28, .30, .15], 25), .35)
    v.add(limb([p(-2.3, -8.2, -7.42), p(-.9, -8.96, -7.72), p(.9, -8.96, -7.72), p(2.3, -8.2, -7.42)], [.15, .38, .38, .15], 25), .40)
    lips = limb([p(-2.6, -8.3, -7.25), p(0, -9.4, -7.25), p(2.6, -8.3, -7.25)], [.25, .66, .25], 21)
    v.sub(limb([p(-2.75, -8.55, -7.20), p(-1.2, -9.62, -7.16), p(0, -9.85, -7.26), p(1.2, -9.62, -7.16), p(2.75, -8.55, -7.20)], [.10, .15, .15, .15, .10], 25), .18)
    v.sub(limb([p(-1.6, -8.9, -9.0), p(0, -9.3, -8.9), p(1.6, -8.9, -9.0)], [.3, .4, .3]), .9)
    v.sub(mir(limb([p(1.95, -9.2, -4.0), p(2.9, -8.75, -5.6), p(3.45, -7.9, -7.4)], [.16, .22, .14])), .7)
    for z_, w_ in ((4.7, 3.4), (6.0, 3.0)):                    # rides du front, entre les sourcils, poches
        v.sub(limb(v.onto(v.D, [p(-w_, 0, z_ - .1), p(-w_ * .4, 0, z_ + .12), p(w_ * .4, 0, z_ - .05), p(w_, 0, z_ + .05)]), [.03, .09, .09, .03]), .45)
    v.sub(mir(limb(v.onto(v.D, [p(.62, 0, 3.6), p(.55, 0, 2.3)]), [.06, .11])), .45)
    v.sub(mir(limb(v.onto(v.D, [p(1.9, 0, -1.75), p(3.2, 0, -2.35), p(4.6, 0, -2.0)]), [.05, .10, .04])), .5)
    # Paupieres : bourrelet autour du globe, fente en amande
    v.add(mir(ell(p(3.18, -5.22, .02), (1.66, 1.52, 1.60))), .7)
    x = np.abs(v.X - E[0]) - 3.18
    z = v.Z - E[2]
    up, lo = .66 * (1 - ((x + .18) / 1.55) ** 2) + .05 * x, -.50 * (1 - ((x - .10) / 1.60) ** 2) + .05 * x
    fente = np.maximum(np.maximum(z - up, lo - z) * .85, v.Y - (E[1] - 5.2))
    v.D = smax(v.D, -np.broadcast_to(fente, v.n), .10).astype(np.float32)
    v.sub(mir(limb([p(1.75, -6.35, .95), p(3.0, -6.75, 1.28), p(4.75, -5.95, .80)], [.07, .12, .08])), .25)
    # Oreilles
    R = rot(0, 0, -22)
    for s in (1, -1):
        q = rot(0, -8 * s, 24 * s)
        v.add(ell(p(s * 7.65, 1.5, -1.3), (.78, 1.95, 3.1), q), .5)
        v.sub(ell(p(s * 8.35, 1.0, -.9), (.62, 1.05, 1.9), q), .35)
        v.add(ell(p(s * 7.55, .1, -1.7), (.5, .55, .8), q), .4)
    if scar:                                               # cicatrice en travers du sourcil gauche
        S = v.onto(v.D, [p(4.6, 0, 5.0), p(4.1, 0, 3.0), p(4.5, 0, -2.2), p(4.8, 0, -4.4)], (0, -1, 0))
        v.sub(limb(S[:2], [.05, .10]), .3)
        v.sub(limb(S[2:], [.10, .05]), .3)
    o = v.mesh(v.D, M["peau"], 15000, 1, "tete")
    P = getV(o) - E
    A = P * (1, 1, 1)
    A[:, 0] = np.abs(A[:, 0])
    c = np.tile(np.array(skin, np.float32), (len(P), 1))
    n = fbm(P / 2.2, 3, 4)

    def mix(col, w):
        nonlocal c
        c = c + (np.array(col, np.float32) - c) * np.clip(w, 0, 1)[:, None]
    sk = np.array(skin)
    mix(sk * 1.18, g3(P, (0, -7, 5.0), (4.5, 4, 2.6)) * .8 + g3(P, (0, -10.5, -1.5), (.8, 2, 2.6)) * .8)
    mix(sk * (1.10, .70, .62), g3(A, (4.7, -6.4, -3.2), (2.3, 3, 1.8)) * .60 + g3(P, (0, -11, -4.2), (1.5, 1.2, 1.1)) * .55 + (A[:, 0] > 7.3) * .5)
    mix(sk * (.42, .32, .36), g3(A, (3.1, -7.8, .35), (2.5, 2.4, 1.35)) * .85)
    mix(sk * (.55, .42, .42), g3(A, (3.3, -7.6, -1.6), (1.9, 2, .7)) * .5)
    mix(sk * (.34, .28, .30), g3(A, (2.6, -8.6, -5.8), (.9, 1, 1.9)) * .35)
    li = lips[0](*(P + E).T)
    mix((sk[0] * .72, sk[1] * .46, sk[2] * .48), sstep(.16, -.05, li) * .8)
    jaw = sstep(-3.6, -7.2, P[:, 2] + .55 * np.clip(-6.0 - P[:, 1], -4, 3) * 0 + (6.8 - A[:, 0]) * -.25 + n * .8) * sstep(-13.6, -12.0, P[:, 2]) * sstep(3.5, .5, P[:, 1])
    mus = g3(P, (0, -9.3, -5.75), (2.6, 1.4, .75))
    mix(sk * (.30, .27, .31), (jaw * (1 - sstep(.9, .1, li)) + mus) * beard)
    if scar:
        for q, w in ((S[:2], .9), (S[2:], .9)):
            d = limb(q, [.10, .10])[0](*(P + E).T)
            mix(sk * (1.22, 1.12, 1.10), sstep(.30, .05, d) * w * .8)
    mix(sk * .55, sstep(-13, -18, P[:, 2]) * .8)
    c *= (1 + n * .10)[:, None]
    set_col(o, "peint", np.concatenate([np.clip(c, 0, 1), np.ones((len(c), 1))], 1))
    return v, [o] + oeil(1, iris) + oeil(-1, iris)


def meches(v, base, L, mat, faces, k=.16, h=None):
    """Chevelure sculptee : une calotte + des meches plates fondues."""
    w = v.new()
    w.D = base.astype(np.float32)
    for pts, r, ax in L:
        w.add(limb(pts, r, 5 * (len(pts) - 1) + 1, (ax, .50)), k)
    return w.mesh(w.D, M[mat], faces, 0, "cheveux")


def cheveux_arriere(v, seed=3):
    """Cheveux mi-longs coiffes en arriere, tempes et nuque."""
    E = EYE
    r = np.random.default_rng(seed)
    X, Y, Z = v.X - E[0], v.Y - E[1], v.Z - E[2]
    # Limite du cuir chevelu selon l'angle autour de la tete (0 = front, 180 = nuque)
    th = np.degrees(np.arctan2(np.abs(X), -(Y + .5)))
    zl = np.interp(th, [0, 14, 34, 48, 62, 74, 88, 104, 122, 150, 180], [6.6, 6.9, 7.6, 6.2, 2.6, .4, .8, 2.4, -2.0, -7.6, -8.6])
    ph = np.arctan2(X, Z + 5.0 + (Y + 8) * .22)
    lift = .55 + .55 * sstep(-9, 1, Y) * sstep(-7, 2, Z) + .35 * sstep(1, 8, Z)
    P = np.stack(np.broadcast_arrays(X, Y, Z), 3)
    wv = .16 * np.sin(Y * .42 + np.sin(X * .9) * 1.3) + .10 * np.sin(Y * .95 + X * 1.7 + 2)
    g1 = np.abs(np.sin((ph + wv * .55) * 8.5 + .4)) ** .55
    g2 = np.abs(np.sin((ph + wv * .30) * 27 + 1.1)) ** .7
    nais = sstep(-.3, 3.6, Z - zl)
    cap = smax(v.D - (.10 + (lift + .55 * g1 + .16 * g2 - .30) * nais), np.broadcast_to((zl - Z) * .7, v.n).astype(np.float32), .25).astype(np.float32)
    c = E + (0, 1.7, 2.6)

    def pose(dirs, lift):
        D = spline(np.array(dirs, float), 7)
        out = []
        for m, d in enumerate(D):
            d = d / np.linalg.norm(d)
            t_ = np.linspace(16, 3, 80)
            val = v.at(v.D, c + d * t_[:, None])
            kk = int(np.argmax(val < 0)) if (val < 0).any() else 79
            out.append(c + d * (t_[kk] + lift * (.35 + math.sin(math.pi * (m + .5) / 7))))
        return np.array(out), D[3] / np.linalg.norm(D[3])
    L = []
    for i in range(15):                                      # nuque
        a = math.radians(-80 + 160 * i / 16)
        K = [(math.sin(a), math.cos(a), .15), (math.sin(a) * .95, math.cos(a), -.35), (math.sin(a) * .85, math.cos(a) * .95, -.95 - r.uniform(0, .3))]
        P, ax = pose(K, .75 + r.uniform(0, .3))
        w = r.uniform(.75, 1.05)
        L.append((P, [w * .4, w, w, w * .9, w * .7, w * .45, .08], ax))
    return cap, L

def tignasse(v, cap, barbe_, seed=11):
    """Vraies meches taillees par-dessus la masse : balayees en arriere, tempes, nuque, et touffes de barbe."""
    import champions as C5
    M["crin"] = C5.crin()
    r = np.random.default_rng(seed)
    c = EYE + (0, 1.7, 2.6)
    brun, clair = np.array((.105, .052, .028)), (.30, .165, .085)
    o = []

    def pose(champ, dirs, l0, l1, w, n=13, centre=c):
        D = spline(np.array(dirs, float), 6)
        P = []
        for m, d in enumerate(D):
            d = d / np.linalg.norm(d)
            t_ = np.linspace(18, 2, 110)
            val = v.at(champ, centre + d * t_[:, None])
            k = int(np.argmax(val < 0)) if (val < 0).any() else 109
            P.append(centre + d * (t_[k] + l0 + (l1 - l0) * (m / 5) ** 1.6))
        o.append(C5.meche(P, w, brun * r.uniform(.72, 1.30), bout=clair, n=n))
    e = lambda q=.05: r.normal() * q
    for i in range(13):                                      # front : grandes meches vers l'arriere
        x = -.62 + 1.24 * i / 12 + e(.03)
        pose(cap, [(x * 1.05, -.93 + abs(x) * .30, .36 + abs(x) * .06), (x + e(), -.66, .82), (x * .94 + e(.05), -.05, 1.05), (x * .92 + e(.07), .55, .86), (x * .85 + e(.09), .95, .36)], .02, .55 + r.uniform(0, .5), r.uniform(1.0, 1.45), 16)
    for i in range(10):                                      # dessus, decalees
        x = -.55 + 1.10 * i / 9 + e(.04)
        pose(cap, [(x, -.30 + e(.12), 1.05), (x + e(), .40, .95), (x * .95 + e(.08), .95, .30), (x * .9 + e(.08), 1.0, -.10)], .25, .70 + r.uniform(0, .5), r.uniform(.9, 1.35), 15)
    for i in range(13):                                      # nuque
        x = -.85 + 1.70 * i / 12 + e(.04)
        pose(cap, [(x, .80 - abs(x) * .3, .42), (x * .95 + e(), .95 - abs(x) * .3, -.12), (x * .85 + e(.07), .95 - abs(x) * .25, -.66)], .15, .60 + r.uniform(0, .4), r.uniform(.8, 1.2))
    for s in (1, -1):                                        # tempes, au-dessus de l'oreille
        for i in range(6):
            z = .44 - i * .09
            pose(cap, [(s * (.78 + i * .03), -.66 + i * .08, z), (s * 1.0, -.05 + e(), z + .10), (s * .92, .50 + e(), z - .04), (s * .72, .95, z - .28)], .04, .45 + r.uniform(0, .35), r.uniform(.75, 1.1), 14)
    b = EYE + (0, -2.0, -6.0)
    for i in range(15):                                      # barbe : touffes courtes le long de la machoire
        q = -1.25 + 2.5 * i / 14
        d0 = (math.sin(q), -math.cos(q) * 1.05, -.30 - .12 * math.cos(q))
        d1 = (math.sin(q) * .80, -math.cos(q) * .95, -.95 - .55 * math.cos(q) + e(.08))
        pose(barbe_, [d0, tuple((np.array(d0) + d1) / 2 + (e(.03), 0, 0)), d1], .02, .55 + .55 * max(0, math.cos(q)) ** 3, r.uniform(.50, .74), 10, b)
    return o


def barbe(v, seed=5):
    """Barbe courte et moustache."""
    E = EYE
    r = np.random.default_rng(seed)
    X, Y, Z = v.X - E[0], v.Y - E[1], v.Z - E[2]
    ax = np.abs(X)
    top = -4.9 - np.clip((5.6 - ax) * .55, 0, 1.9) + np.clip(Y + 2.6, 0, 2.2) * 2.7 * sstep(4.6, 5.6, ax)
    reg = np.maximum(np.maximum(np.maximum(Z - top, -12.9 - Z), (Y - .6 + (Z + 4) * .25) * .8), ax - 6.9)
    d = np.sqrt((X / 3.0) ** 2 + ((Z + 7.15) / 1.35) ** 2 + 0 * Y) * 1.35 - 1.35
    reg = smax(np.broadcast_to(reg, v.n), -np.broadcast_to(np.where(Y < 0, d, 9), v.n), .4)
    th = np.arctan2(X, -(Y - 1.5))
    st = np.abs(np.sin(th * 17 + .8 * np.sin(Z * 1.3 + X))) ** .6 * .24 + np.abs(np.sin(th * 41 + Z * .5)) * .08
    long = 1.0 * np.exp(-(X / 2.6) ** 2) * sstep(-7.5, -11.5, Z)
    cap = plate(v.D - (st + long + .16) * sstep(-.2, 2.2, -reg), -1.2, .10, reg, .25)
    L = []
    for i in range(9):                                              # menton
        x = -2.0 + 4.0 * i / 8
        q = v.onto(v.D, [E + (x, 0, -10.0), E + (x * .9, 0, -11.2)], (0, -1, 0), .30)
        L.append((np.vstack([q + (0, -.5, 0), q[1] + (-x * .35, .3, -1.5 - .9 * (1 - abs(x) / 2))]), [.45, .70, .12], (0, -1, 0)))
    for s in (1, -1):                                               # moustache
        for i in range(7):
            f = i / 6
            q = v.onto(v.D, [E + (s * (.15 + f * .8), 0, -5.45 - f * .1), E + (s * (1.2 + f * .9), 0, -5.85 - f * .1), E + (s * (2.5 + f * .7), 0, -6.9 - f * .5)], (0, -1, 0), .26)
            L.append((q, [.26, .40, .08], (0, -1, .3)))
    return cap, L


def sourcils(v):
    E, L = EYE, []
    for s in (1, -1):
        K = [(1.15, 1.45), (2.3, 1.95), (3.6, 2.45), (4.9, 2.40), (5.9, 1.65)]
        for dz, r in ((0, [.20, .33, .30, .22, .05]), (.26, [.06, .22, .24, .12, .03]), (-.20, [.18, .20, .16, .10, .03])):
            q = v.onto(v.D, [E + (s * x, 0, z + dz) for x, z in K], (0, -1, 0), -.02)
            L.append((q, r, (0, -1, 0)))
    return L

def tete_nue():
    reset()
    mats()
    v, o = tete_homme(beard=.25)
    o.append(meches(v, np.full(v.n, 9., np.float32), sourcils(v), "hairb", 1800, .10))


def tete0():
    reset()
    mats()
    v, o = tete_homme()
    cap, L = cheveux_arriere(v)
    log("cheveux")
    o.append(meches(v, cap, L, "hairb", 16000))
    masse, (cap, L) = cap, barbe(v)
    o.append(meches(v, cap, L, "hairb", 7000, .12))
    o += tignasse(v, masse, cap)
    o.append(meches(v, np.full(v.n, 9., np.float32), sourcils(v), "hairb", 1800, .10))
    log("tete", sum(len(q.data.polygons) for q in o))
    return o


# ------------------------------------------------------------------ Armure
def seg(v, a, b):
    """Coordonnees d'un membre : position 0..1 le long de a-b, distance a l'axe, ecarts X et Y."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = b - a
    q = float(d @ d)
    t = ((v.X - a[0]) * d[0] + (v.Y - a[1]) * d[1] + (v.Z - a[2]) * d[2]) / q
    dx, dy, dz = v.X - a[0] - t * d[0], v.Y - a[1] - t * d[1], v.Z - a[2] - t * d[2]
    return t.astype(np.float32), np.sqrt(dx * dx + dy * dy + dz * dz).astype(np.float32), dx, dy


def saw(x):
    """Lames d'ecrevisse : dent de scie adoucie, 0 en haut de lame, 1 au bord bas."""
    f = x - np.floor(x)
    return np.where(f < .88, f / .88, (1 - f) / .12)


def torse(o):
    v = Vol((-31, -27, 78), (31, 23, 161), .42)
    X, Y, Z = v.X, v.Y, v.Z
    ax = np.abs(X)
    T = v.new()
    T.add(ell((0, -1.0, 127), (16.5, 11.0, 17)))
    T.add(ell((0, -2.2, 108), (13.0, 9.0, 14)), 4)
    T.add(ell((0, -1.5, 94), (15.2, 10.4, 9.5)), 4)
    T.add(mir(limb([(2, 2.6, 153), (10, 2.6, 149.5), (19, 2.4, 144)], [5.4, 5.4, 6.6])), 4)
    o.append(tag(T.mesh(T.D, M["mail"], 7000), "auto"))
    C = v.new()
    C.add(ell((0, -1.4, 128), (18.6, 13.0, 18)))
    C.add(mir(ell((7.4, -7.2, 132.5), (9.8, 7.2, 8.4))), 5)
    C.add(ell((0, -2.2, 108), (14.4, 10.6, 15)), 6)
    C.add(limb([(0, -12.6, 142), (0, -15.4, 131), (0, -13.4, 114), (0, -11, 103)], [1.4, 1.6, 1.5, 1.2]), 5)
    C.add(mir(limb([(6, 3, 149), (17, 2.4, 146)], [6.0, 6.4])), 5)
    C = C.D
    zl = 118.5 - 7.0 * np.exp(-(X / 7.5) ** 2) + 0 * Z
    U = smax(-v.full(ell((0, -2.0, 156), (10.8, 11.5, 11.5))), -v.full(mir(ell((26.0, 1.5, 138), (9.4, 13.5, 16)))), 1.0)
    U = smax(U, np.broadcast_to(zl - Z, v.n), 1.5).astype(np.float32)
    o.append(tag(v.mesh(plate(C, -.6, 1.5, U, .7), M["steel"], 11000), "chest"))
    o.append(tag(v.mesh(bead(C - 1.35, U + .30, .62), M["gold"], 5200), "chest"))
    o.append(tag(v.mesh(bead(C - 1.45, U + 2.6, .42), M["gold"], 3600), "chest"))
    # Belier en relief : deux cornes enroulees et un chanfrein
    for s in (1, -1):
        q = np.linspace(0, 1, 46)
        a, r = math.radians(200) - q * math.radians(500), 4.6 * (1 - .78 * q)
        P = v.onto(C, np.stack([s * (6.0 + np.cos(a) * r), 0 * q, 131.8 + np.sin(a) * r * .95], 1), (0, -1, 0), 1.5)
        o.append(tag(tube(P, .95 * (1 - .62 * q) * (1 + .12 * np.abs(np.sin(q * 60))), 9, M["gold"]), "chest"))
    w = v.new()
    P = v.onto(C, [(0, 0, 137.5), (0, 0, 133.5), (0, 0, 128.5), (0, 0, 124.5)], (0, -1, 0), 1.4)
    w.add(limb(P, [1.3, 1.9, 1.5, .5], None, ((0, 1, 0), .55)))
    for s in (1, -1):
        w.add(limb(v.onto(C, [(s * .8, 0, 136.8), (s * 3.2, 0, 136.4), (s * 4.6, 0, 134.6)], (0, -1, 0), 1.4), [1.0, .8, .2]), .5)
        w.sub(ell(tuple(P[1] + (s * 1.0, -1.0, .3)), (.55, .8, .35)), .2)
    o.append(tag(w.mesh(w.D, M["gold"], 2600), "chest"))
    # Plastron bas : lames articulees
    off = .25 + 1.0 * saw((zl - Z) / 5.4)
    L = smax(np.broadcast_to(np.maximum(Z - zl - 3.0, 100.5 - Z), v.n), -99, 0).astype(np.float32)
    o.append(tag(v.mesh(plate((C - off).astype(np.float32), -1.2, 0, L, .5), M["dsteel"], 8000), "belly"))
    # Ceinture et boucle
    W = np.broadcast_to(np.sqrt(X ** 2 + ((Y + 1.9) / .77) ** 2) - 14.9, v.n).astype(np.float32)
    o.append(tag(v.mesh(plate(W, -.8, 1.5, np.broadcast_to(np.abs(Z - 100.6) - 2.7, v.n), .5), M["dleather"], 2600), "pelvis"))
    for z in (98.4, 102.8):
        o.append(tag(v.mesh(bead(W - 1.4, np.broadcast_to(Z - z, v.n), .36), M["gold"], 1500), "pelvis"))
    w = v.new()
    w.add(ell((0, -14.6, 100.6), (4.6, 1.5, 4.2)))
    w.sub(ell((0, -16.2, 100.6), (3.0, 1.2, 2.7)), .3)
    for k in range(8):
        w.add(ell((4.4 * math.cos(k * math.pi / 4), -14.9, 100.6 + 4.0 * math.sin(k * math.pi / 4)), .75), .3)
    o += [tag(w.mesh(w.D, M["gold"], 1800), "pelvis"), tag(H.blob((0, -14.9, 100.6), (2.5, 1.0, 2.2), "ember", sub=3), "pelvis")]
    # Braconniere : trois lames evasees
    for i in range(3):
        zt = 98.5 - 4.9 * i
        F = np.broadcast_to(np.sqrt(X ** 2 + ((Y + 1.9) / .74) ** 2) - (15.0 + i * 1.75 + (zt - Z) * .34), v.n).astype(np.float32)
        zb = zt - 6.6 + .9 * np.cos(np.arctan2(X, -Y) * 6)
        R = np.broadcast_to(np.maximum(Z - zt - .8, zb - Z), v.n).astype(np.float32)
        o.append(tag(v.mesh(plate(F, -.2, 1.0, R, .4), M["steel" if i % 2 == 0 else "dsteel"], 3800), "pelvis"))
        o.append(tag(v.mesh(bead(F - .75, np.broadcast_to(zb + .35 - Z, v.n), .48), M["gold"], 2600), "pelvis"))
    # Gorgerin
    fr = np.clip(-Y / 9, 0, 1) ** 2
    G = np.broadcast_to(np.sqrt(X ** 2 + ((Y + .2) / 1.02) ** 2) - (8.6 + .20 * (Z - 146) + .7 * saw((154 - Z) / 4.6)), v.n).astype(np.float32)
    zt = 156.0 - 4.2 * fr
    R = np.broadcast_to(np.maximum(Z - zt, 143.5 - Z), v.n).astype(np.float32)
    o.append(tag(v.mesh(plate(G, -.3, .9, R, .4), M["dsteel"], 3600), "neck"))
    o.append(tag(v.mesh(bead(G - .55, R + .2, .62), M["gold"], 2400), "neck"))
    log("torse")


def epaule(o):
    S = np.array(j("upperarm", 1), float) + (1.5, 0, 1.6)
    v = Vol((6, -17, 116), (47, 21, 172), .42)
    X, Y, Z = v.X - S[0], v.Y - S[1], v.Z - S[2]
    u = np.array([.60, -.02, -.80])
    t = X * u[0] + Y * u[1] + Z * u[2]
    flute = .40 * np.abs(np.cos(np.arctan2(Y, X * .8 - Z * .6 + .01) * 5)) ** 2
    xin = (-8.8 + Z * .10) - X
    B = lambda a: np.broadcast_to(a, v.n).astype(np.float32)
    parts = []
    for k, (d, r, t0, t1, mat) in enumerate(((11.5, (11.4, 12.6, 11.6), 8.5, 17.5, "steel"), (6.0, (12.6, 13.6, 12.6), 2.5, 11.5, "dsteel"), (0.5, (13.8, 14.6, 13.4), -40, 5.0, "steel"))):
        P = v.full(ell(tuple(S + u * d), r))
        if k == 2:
            P = (P - B(flute * sstep(16, 4, np.abs(t + 5)))).astype(np.float32)
        lo = t1 + .9 * np.cos(np.arctan2(Y, Z * .6 + X * .8) * 4)
        R = B(np.maximum(np.maximum(t - lo, t0 - t), xin))
        parts += [v.mesh(plate(P, -.4, 1.2, R, .5), M[mat], 6500 if k == 2 else 3400), v.mesh(bead(P - .95, R + .30, .62 if k < 2 else .75), M["gold"], 3000)]
        if k == 2:
            parts.append(v.mesh(bead(P - 1.10, R + 2.9, .44), M["gold"], 2200))
    # Garde-cou dresse
    P = v.full(ell(tuple(S + (1.0, 0, 2.0)), (16.4, 16.0, 16.2)))
    R = B(np.maximum(np.maximum(X + 2.5 + .012 * Y ** 2, 6.6 - Z), Z - (14.4 - .055 * Y ** 2)))
    parts += [v.mesh(plate(P, -.2, 1.1, R, .5), M["dsteel"], 2600), v.mesh(bead(P - .45, R + .35, .66), M["gold"], 2400)]
    # Corne de belier, sortie d'une douille doree
    q = np.linspace(0, 1, 60)
    K = spline([S + (4, -1, 10), S + (12, -3, 17.5), S + (20, -4, 19), S + (26, -7, 13), S + (25, -11, 5.5), S + (18.5, -14, 3.0), S + (15.5, -15.5, 7.5)], 60)
    K = S + (4, -1, 9) + (K - S - (4, -1, 10)) * (.74, .80, .74)
    parts.append(tube(K, 3.5 * (1 - q) ** .72 * (1 + .10 * np.abs(np.sin(q * 62)) ** .5) + .15, 16, M["horn"]))
    parts.append(tube(K[2:9], [3.7, 4.4, 4.6, 4.2, 4.5, 4.4, 3.6], 20, M["gold"]))
    w = v.new()
    for a in np.linspace(0, 2 * math.pi, 9)[:-1]:           # rivets
        p = v.onto(v.full(ell(tuple(S + u * .5), (13.8, 14.6, 13.4))), [S + (3 + 9 * math.cos(a), 9.5 * math.sin(a), 0)], (0, 0, 1), 1.2)[0]
        w.add(ell(tuple(p), .75))
    parts.append(w.mesh(w.D, M["gold"], 900))
    for p in parts:
        o += [tag(p, "pad_l"), tag(mirror(p), "pad_r")]
    log("epaules")


def bras(o):
    a, b, c = (np.array(j(n, 1), float) for n in ("upperarm", "lowerarm", "hand"))
    v = Vol((13, -30, 92), (58, 14, 153), .42)
    B = lambda x: np.broadcast_to(x, v.n).astype(np.float32)
    T = v.new()
    T.add(limb([a, (a + b) / 2, b], [7.0, 7.1, 5.5]))
    T.add(limb([b, b * .62 + c * .38, c], [5.5, 5.9, 3.9]), 2)
    P = [(T.mesh(T.D, M["mail"], 5200), "auto")]
    t, r, dx, dy = seg(v, a, b)
    F = B(r - 7.3 + .9 * t - .8 * saw((t - .30) * 4.6))
    R = B((np.abs(t - .60) - .24) * 27)
    P += [(v.mesh(plate(F, -.6, .5, R, .4), M["steel"], 3000), "upperarm_l"), (v.mesh(bead(F - .3, R + .25, .55), M["gold"], 1800), "upperarm_l")]
    # Cubitiere
    n = np.array([.62, .70, .35])
    n /= np.linalg.norm(n)
    w = v.new()
    w.add(ell(tuple(b + n * .8), (6.9, 7.1, 7.1)))
    w.add(limb([b + n * 5, b + n * 9.5 + (0, 0, 1.5)], [3.4, .5]), 3)
    P.append((w.mesh(w.D, M["steel"], 2600), "lowerarm_l"))
    d = (v.X - b[0]) * n[0] + (v.Y - b[1]) * n[1] + (v.Z - b[2]) * n[2]
    P.append((v.mesh(bead(v.full(ell(tuple(b + n * .8), (7.1, 7.3, 7.3))), B(d - 1.2), .62), M["gold"], 1500), "lowerarm_l"))
    # Canon d'avant-bras et manchette evasee
    t, r, dx, dy = seg(v, b, c)
    rid = 1.0 * np.maximum(0, (dx * .55 + dy * .80) / (r + .1)) ** 6
    F = B(r - np.interp(t, [.1, .32, .62, .95], [7.0, 6.9, 6.0, 4.9]) - rid)
    R = B(np.maximum(.12 - t, t - .95) * 28)
    P.append((v.mesh(plate(F, -.4, .8, R, .5), M["steel"], 3800), "lowerarm_l"))
    P += [(v.mesh(bead(F - .7, B((t - q) * 28), w_), M["gold"], 1400), "lowerarm_l") for q, w_ in ((.14, .70), (.30, .46))]
    F2 = B(r - np.interp(t, [.52, .97], [8.7, 5.4]) - rid * .8)
    R2 = B(np.maximum(.55 + .05 * np.cos(np.arctan2(dy, dx) * 3) - t, t - .99) * 28)
    P += [(v.mesh(plate(F2, -.1, .9, R2, .4), M["dsteel"], 3400), "lowerarm_l"), (v.mesh(bead(F2 - .6, R2 + .25, .62), M["gold"], 2600), "lowerarm_l")]
    for p, k in P:
        o += [tag(p, k), tag(mirror(p), k[:-1] + "r" if k != "auto" else k)]
    log("bras")


def gantelet(o):
    """Poing ganté de fer, modele autour de l'axe de prise ; la main gauche est son symetrique."""
    v = Vol((-10, -9, -9), (14, 10, 10), .24)
    G, L = v.new(), v.new()
    G.add(limb([(12, 3.4, 0), (6.5, 3.2, 0)], [3.7, 3.9]))
    G.add(ell((3.6, 2.7, -.3), (4.9, 3.0, 5.0)), 1.5)
    for z, k in ((3.3, 1.0), (.8, 1.06), (-1.8, 1.0), (-4.1, .86)):
        K = [np.array(q) * (k, k, 1) + (0, 0, z) for q in ((-.2, 4.1, 0), (-5.0, 2.9, 0), (-5.0, -2.2, 0), (-1.0, -3.9, 0))]
        for p, q, r0, r1 in zip(K, K[1:], (1.62, 1.50, 1.34), (1.50, 1.34, 1.15)):
            G.add(limb([p, q], [r0 * k, r1 * k], 2), .25)
        # Lames sur les phalanges et bosse a la jointure
        m = (K[0] + K[1]) / 2 + (-.25, .75, 0)
        L.add(ell(tuple(m), (2.35 * k, 1.25, 1.42), rot(0, 0, 14)), .15)
        L.add(ell(tuple(K[1] * .5 + K[2] * .5 + (-.75, 0, 0)), (1.2, 2.05 * k, 1.36)), .15)
        L.add(ell(tuple(K[0] + (.1, 1.0, 0)), (1.55, 1.15, 1.35)), .2)
    G.add(limb([(7.2, 1.6, 2.8), (4.4, -1.6, 5.0), (.6, -4.3, 4.6), (-2.6, -4.6, 3.3)], [2.0, 1.75, 1.5, 1.2]), .5)
    L.add(ell((2.4, -3.6, 5.6), (2.2, 1.3, 1.2), rot(0, 0, 35)), .1)
    D = v.full(ell((4.4, 3.3, -.2), (4.6, 3.6, 5.2)))
    R = np.broadcast_to(np.maximum(np.maximum(3.6 - v.Y, v.X - 8.6), 1.0 - v.X), v.n).astype(np.float32)
    parts = [(G.mesh(G.D, M["dsteel"], 6000), 0), (L.mesh(L.D, M["steel"], 5200), 0), (v.mesh(plate(D, -.2, .9, R, .3), M["steel"], 1500), 0), (v.mesh(bead(D - .75, R + .1, .34), M["gold"], 1400), 0)]
    for p, _ in parts:
        q = copy(p)
        setV(q, -getV(q))
        q.data.flip_normals()
        o += [to_hand(p, -1), to_hand(q, 1)]
    log("gantelets")


def jambes(o):
    a, b, c, e = (np.array(j(n, 1), float) for n in ("thigh", "calf", "foot", "ball"))
    v = Vol((-1.5, -27, -.6), (31, 17, 101), .45)
    X, Y, Z = v.X, v.Y, v.Z
    B = lambda x: np.broadcast_to(x, v.n).astype(np.float32)
    T = v.new()
    T.add(limb([a + (-.5, 0, 5), a * .74 + b * .26 + (.6, -.6, 0), a * .4 + b * .6 + (.6, -1.4, 0), b], [9.4, 10.0, 8.8, 6.3]))
    T.add(limb([b, b * .70 + c * .30 + (.9, 2.9, 0), b * .32 + c * .68 + (.2, 1.0, 0), c], [5.7, 7.5, 5.2, 3.9]), 2)
    P = [(T.mesh(T.D, M["mail"], 6000), "auto")]
    T = T.D
    t, r, dx, dy = seg(v, a, b)
    F = B(T - 1.0 * saw((t - .16) * 5.2))
    R = B(np.maximum(.16 - t, t - .84) * 43)
    P.append((v.mesh(plate(F, -.2, .7, R, .4), M["dsteel"], 4600), "thigh_l"))
    P.append((v.mesh(bead(F - .5, B((t - .82) * 43), .55), M["gold"], 1500), "thigh_l"))
    # Tassette en ecu
    K = v.full(ell((9.8, -1.8, 84), (12.4, 13.6, 34)))
    ang = np.arctan2(X - 5.5, -(Y + 1.0)) - .78
    zb = 63.0 + 13.5 * np.abs(ang) ** 1.35
    R = B(np.maximum(np.maximum(zb - Z, Z - 86.5), (np.abs(ang) - .92) * 12))
    P += [(v.mesh(plate(K, .0, 1.3, R, .5), M["steel"], 4200), "skirt"), (v.mesh(bead(K - 1.0, R + .35, .62), M["gold"], 2600), "skirt"), (v.mesh(bead(K - 1.20, R + 2.9, .46), M["gold"], 1700), "skirt")]
    # Genouillere
    w = v.new()
    w.add(ell(tuple(b + (.2, -2.4, .6)), (7.3, 7.0, 7.6)))
    w.add(limb([b + (0, -8.2, 7), b + (0, -10.2, 1), b + (0, -8.0, -6)], [.8, 1.3, .7]), 3)
    w.add(ell(tuple(b + (6.4, -1.8, .6)), (2.0, 6.4, 6.2)), 1.2)
    P.append((w.mesh(smax(w.D, B(Y - b[1] - 2.2), .6), M["steel"], 3600), "calf_l"))
    P.append((v.mesh(bead(v.full(ell(tuple(b + (.2, -2.4, .6)), (7.5, 7.2, 7.8))), B(np.abs(Z - b[2] - .6) - 4.6), .50), M["gold"], 2200), "calf_l"))
    P.append((horn([b + (0, -9.6, 1), b + (0, -13.2, 2.5), b + (0, -14.6, 6.5)], 1.9, .2, "gold", 12, 9), "calf_l"))
    # Greve a arete
    w = v.new()
    w.D = T.copy()
    w.add(limb([b + (.3, -6.4, -6), (b + c) / 2 + (.3, -6.6, 2), c + (.2, -4.0, 5)], [1.3, 1.4, 1.0]), 3.5)
    F = w.D
    zt = 43.0 + 2.6 * np.clip(-(Y + 2) / 8, -1, 1)
    R = B(np.maximum(Z - zt, 11.0 - Z))
    P += [(v.mesh(plate(F, -.2, 1.3, R, .5), M["steel"], 5200), "calf_l")]
    P += [(v.mesh(bead(F - 1.1, B(Z - q), k), M["gold"], 1500), "calf_l") for q, k in ((zt - .3, .72), (zt - 3.2, .46), (11.6 + 0 * Z, .62))]
    sh = np.abs(X - b[0] - .6 - (b[2] - Z) * .04) - np.interp(Z, [14, 24, 36, 41], [.6, 2.4, 4.6, 5.0])
    P.append((v.mesh(bead(F - 1.2, B(np.maximum(np.maximum(sh, Z - 38.5), np.where(Y < b[1], -9, 9))), .46), M["gold"], 1500), "calf_l"))
    for q, k in ((33, 1.0), (28, .8), (23.5, .62)):
        P.append((v.mesh(bead(v.full(ell(tuple(b * ((q - c[2]) / (b[2] - c[2])) + c * (1 - (q - c[2]) / (b[2] - c[2])) + (.6, -6.6 + (33 - q) * .06, 0)), (2.0 * k, 3.0, 2.0 * k))), B(F - 1.1), .44), M["gold"], 500), "calf_l"))
    # Soleret a lames
    w = v.new()
    w.add(limb([(c[0], c[1] + 3.6, 4.4), (c[0] + .7, -6.5, 6.0), (e[0] + .2, e[1] - .5, 4.4), (e[0] + .5, -21.0, 2.7)], [4.3, 4.7, 4.7, 2.5]))
    w.add(limb([c + (0, 0, 7), c + (0, -.4, 0)], [5.3, 5.0]), 2.5)
    F = B(w.D - .75 * saw(-(Y - .012 * (X - e[0]) ** 2) / 3.5) * sstep(2, -3, Y))
    P += [(v.mesh(smax(F, B(.15 - Z), .3), M["dsteel"], 5600), "auto"), (v.mesh(smax(w.D - .5, B(np.maximum(Z - 1.6, .02 - Z)), .3), M["dleather"], 1500), "auto")]
    for p, k in P:
        o += [tag(p, k), tag(mirror(p), k[:-1] + "r" if k[-2:] == "_l" else k)]
    log("jambes")


def espadon(o):
    """Grande epee large, gouttiere et runes, garde en cornes."""
    mk("lame", (.250, .265, .310), .28, .9, lo=.45, hi=1.8, edge=2.0, scale=.08, ao=6, bump=.25, bump_scale=.8, streak=(1, 1, .3))
    L = [(0, 6.6, 14), (0, 8.6, 18), (0, 7.9, 30), (0, 7.2, 60), (0, 7.4, 92), (0, 8.0, 112), (0, 5.4, 124), (0, .15, 138)]
    V, F = [], []
    for _, w, z in L:
        e = 1.0 if z < 130 else .06
        V += [(.75 * e, w * .20, z), (1.55 * e, w * .32, z), (1.0 * e, w * .72, z), (0, w, z), (-1.0 * e, w * .72, z), (-1.55 * e, w * .32, z), (-.75 * e, w * .20, z),
              (-.75 * e, -w * .20, z), (-1.55 * e, -w * .32, z), (-1.0 * e, -w * .72, z), (0, -w, z), (1.0 * e, -w * .72, z), (1.55 * e, -w * .32, z), (.75 * e, -w * .20, z)]
    m = 14
    for q in range(len(L) - 1):
        F += [(q * m + k, q * m + (k + 1) % m, q * m + m + (k + 1) % m, q * m + m + k) for k in range(m)]
    F += [tuple(range(m))[::-1], tuple(range(len(V) - m, len(V)))]
    S = [mesh("lame", V, F, M["lame"], False)]
    apply_mod(S[0], "SUBSURF", subdivision_type="SIMPLE", levels=2, render_levels=2)
    v = Vol((-7, -27, -34), (7, 27, 32), .3)
    g = v.new()
    for s in (1, -1):
        g.add(limb([(0, 0, 13.5), (0, s * 9, 12.6), (0, s * 17, 15.5), (0, s * 21.5, 22), (0, s * 18.5, 28)], [2.7, 2.6, 2.1, 1.4, .3], 26, ((1, 0, 0), .8)), 1)
        g.add(limb([(0, s * 6, 15), (0, s * 9, 20), (0, s * 7.2, 25)], [1.7, 1.1, .3]), .8)
    g.add(ell((0, 0, 14), (3.3, 5.4, 4.6)), 1.5)
    q = np.broadcast_to(.16 * np.sin((np.abs(v.Y) + v.Z * .5) * 3.4) * (np.abs(v.Y) > 5), v.n)
    S.append(v.mesh((g.D - q).astype(np.float32), M["gold"], 6000))
    p = v.new()
    p.add(ell((0, 0, -26.5), (3.4, 3.4, 3.9)))
    for k in range(6):
        p.sub(limb([(3.7 * math.cos(k * math.pi / 3), 3.7 * math.sin(k * math.pi / 3), -31), (3.9 * math.cos(k * math.pi / 3), 3.9 * math.sin(k * math.pi / 3), -22)], [.8, .8]), .4)
    p.add(ell((0, 0, -30.4), (1.5, 1.5, 1.4)), .3)
    S.append(p.mesh(p.D, M["gold"], 1500))
    zz = np.linspace(-24, 11, 90)
    S.append(tube(np.stack([0 * zz, 0 * zz, zz], 1), 1.75 + .28 * np.abs(np.sin(zz * 1.15)), 16, M["leather"]))
    for x in (1, -1):
        S.append(H.blob((x * 3.2, 0, 14.4), (.9, 2.2, 2.2), "ember", sub=3))
        for i, k in enumerate((0, 3, 1, 4, 2, 5)):          # runes dans la gouttiere
            for q in B_rune(k, 2.3):
                P = getV(q)
                setV(q, np.stack([x * (1.0 + P[:, 2] * .3), P[:, 0], P[:, 1] + 30 + i * 12.5], 1))
                S.append(q)
    o += [to_hand(q, -1) for q in S]


RUNES = [[(0, -1.6), (0, 1.6)], [(0, 1.6), (.9, .7)], [(0, .6), (.9, -.3)]], [[(-.7, -1.6), (-.7, 1.6)], [(-.7, 1.6), (.8, .4), (-.7, -.4)]], [[(0, -1.6), (0, 1.6)], [(-.9, .6), (0, 1.6), (.9, .6)]], \
    [[(-.8, -1.6), (.8, 1.6)], [(-.8, 1.6), (.8, -1.6)]], [[(-.7, -1.6), (-.7, 1.6)], [(.7, -1.6), (.7, 1.6)], [(-.7, .6), (.7, -.6)]], [[(0, -1.6), (-.9, 0), (0, 1.6), (.9, 0), (0, -1.6)]]


def B_rune(k, s):
    return [tube([(x * s * .55, z * s, 0) for x, z in ([L[0]] + [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(L, L[1:]) for _ in (0,)] + [L[-1]] if len(L) == 2 else L)], [.24] * (3 if len(L) == 2 else len(L)), 6, M["ember"]) for L in RUNES[k]]


def drape(o):
    """Cape usee, tabard, col de fourrure."""
    o.append(cape("crim", "gold", 151, 24, 22, 41, 14.5, 45, 16, 3.4, 9, 1, (1, 1, 0), 40, 61))
    for s, k in SIDES:
        o.append(tag(H.blob((s * 15.5, 10.5, 150.5), (3.2, 2.0, 3.2), "gold", sub=3), "chest"))
    o += [panel("crim", "gold", -18.4, 98, 41, 7.6, 9.6, 3.5, 1, 6), panel("crim", "gold", 15.4, 97, 46, 10, 13, 5, 2, 6)]
    col = H.limb([(-23, -1, 149), (-16, 8.5, 153.5), (0, 12.5, 154.5), (16, 8.5, 153.5), (23, -1, 149)], [3.6, 5.6, 6.0, 5.6, 3.6], "fur", 14, 40)
    o += [tag(hairs(col, 900, 8.5, 1.1, "fur", 3, (0, .55, -.75), .7), "chest"), tag(col, "chest")]


def assemble(o, i, res, tete, leger=.42):
    """Fusion, depliage (tete agrandie pour plus de detail), cuisson, export."""
    for q in o:
        if "skin" not in q.data.color_attributes:
            tag(q, "auto")
        for k in [a.name for a in q.data.color_attributes if a.name not in ("skin", "tint", "peint")]:
            q.data.color_attributes.remove(q.data.color_attributes[k])
    for q in o + tete:                                      # allegement pour le jeu
        if len(q.data.polygons) > 500:
            apply_mod(q, "DECIMATE", ratio=.62 if q in tete else leger)
    n0 = sum(len(q.data.vertices) for q in tete)
    o = join(tete + [q for q in o if q not in tete], "SK_H%d" % i)
    P = getV(o).copy()
    big = P.copy()
    big[:n0] = EYE + (P[:n0] - EYE) * 2.4
    setV(o, big)
    unwrap(o, 66, .0015)
    setV(o, P)
    log("depliage", len(P))
    bake(o, "H%d" % i, res, 16, 1.7, (0, -1, 0), (0, 125, .55))
    export(o, "SK_H%d" % i, get_col(o, "skin"))
    return o


def champion0(res=2048):
    """Kaldor, le chevalier au belier."""
    reset()
    rig("Manny")
    mats(crim=((.125, .011, .014), dict(cloth=1, lo=.30, hi=1.7, bump=.4, bump_scale=1.6, scale=.10)), ember=((1.0, .30, .04), dict(glow=1)), fur=((.085, .062, .052), dict(rough=.9, streak=(1, 1, .3), lo=.3, hi=2.0)), horn=((.150, .118, .098), dict(rough=.5, streak=(1, 1, .4), edge=1.4, lo=.3, hi=2.2)))
    v, T = tete_homme()
    tag(T[0], "auto")
    cap, L = cheveux_arriere(v)
    T.append(meches(v, cap, L, "hairb", 6000))
    masse, (cap, L) = cap, barbe(v)
    T.append(meches(v, cap, L, "hairb", 4500, .12))
    T += tignasse(v, masse, cap)
    T.append(meches(v, np.full(v.n, 9., np.float32), sourcils(v), "hairb", 900, .10))
    for q in T[1:]:
        tag(q, "head")
    log("tete")
    o = []
    for f in (torse, epaule, bras, gantelet, jambes, espadon, drape):
        f(o)
    tri = sorted(((sum(len(p.vertices) - 2 for p in q.data.polygons), q.name) for q in o + T), reverse=True)
    log("pieces", len(tri), sum(q[0] for q in tri), tri[:14])
    return o, T


def vues(i):
    c = (0, 0, 98)
    for n, a, e, d, res, t in (("face", -78, 6, 560, (820, 1000), c), ("trois_quarts", -45, 14, 560, (820, 1000), c), ("dos", 118, 22, 560, (820, 1000), c), ("jeu", -90, 56, 900, (560, 560), (0, 0, 90)), ("portrait", -62, 5, 150, (820, 820), (3, 0, 158))):
        lumieres("C%d_%s" % (i, n), t, d, a, e, res, 40, 24)

def lumieres(name, target, dist, az, el, res=(900, 1100), samples=48, fov=30, sun=3.0):
    """Eclairage de presentation : cle chaude, contre-jour bleu, fond de nuit."""
    for q in [q for q in bpy.data.objects if q.name.startswith("LUM")]:
        bpy.data.objects.remove(q)
    for e, col, up, ha in ((3.4, (.36, .56, 1.0), 62, az - 42), (2.0, (1.0, .42, .20), 74, az + 222), (.9, (.75, .85, 1.0), 40, az + 60)):
        li = bpy.data.lights.new("LUM", "SUN")
        li.energy, li.color, li.angle = e, col, .25
        q = bpy.data.objects.new("LUM", li)
        q.rotation_euler = (math.radians(up), 0, math.radians(ha))
        bpy.context.collection.objects.link(q)
    w = bpy.context.scene.world
    f0 = preview.__globals__
    preview_nuit(name, target, dist, az, el, res, samples, fov, sun)


def preview_nuit(name, target, dist, az, el, res, samples, fov, sun):
    s = bpy.context.scene
    keep = [(q, q.data.energy) for q in bpy.data.objects if q.name.startswith("LUM")]
    dat = [(q.data, q.rotation_euler.copy()) for q, _ in keep]
    real = bpy.ops.render.render

    def avant(sc, *_):
        for d, r in dat:
            if not any(o.data == d for o in sc.objects):
                q = bpy.data.objects.new("LUM", d)
                q.rotation_euler = r
                sc.collection.objects.link(q)
        bg = sc.world.node_tree.nodes["Background"]
        bg.inputs[0].default_value, bg.inputs[1].default_value = (.055, .070, .110, 1), .9
    bpy.app.handlers.render_pre.clear()
    bpy.app.handlers.render_pre.append(avant)
    preview(name, target, dist, az, el, res, samples, fov, sun, .3)
    bpy.app.handlers.render_pre.clear()

if __name__ == "__main__":
    for what in sys.argv[sys.argv.index("--") + 1:]:
        if what == "tete0":
            v = tete_nue()
            for n, a, e in (("nue_face", -90, 2), ("nue_34", -48, 6)):
                lumieres("_tete_" + n, tuple(EYE + (0, 1, -2.5)), 66, a, e, (640, 760), 32)
            tete0()
            for n, a, e in (("face", -90, 4), ("trois_quarts", -52, 8), ("profil", 0, 4), ("dos", 130, 25)):
                lumieres("_tete_" + n, tuple(EYE + (0, 1, -2.5)), 74, a, e, (640, 760), 32)
        elif what.startswith("apercu"):                      # silhouette sans cuisson
            import vecu
            i = int(what[-1])
            vecu.prepare(i)
            o, T = globals()["champion%d" % i]()
            vecu.raconte(i, o, T)
            vues(i)
        elif what.startswith("champion"):
            import vecu
            i = int(what[-1])
            vecu.prepare(i)
            o, T = globals()[what]()
            vecu.raconte(i, o, T)
            assemble(o, i, RES, T)
            vues(i)
        else:
            globals()[what]()
    log("FINI")
