"""Marla, Boulet-Rouge : canonniere des corsaires de Hoshira, jambe de laiton et canon a gueule de requin-marteau (voir CHAMPIONS.md, 18).

Lancer : blender -b --factory-startup -P Art/h_marla.py -- croquis18 | champion18 | arme18
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from heros4 import *
from armes import acier_, bagues, braise_, courbe, filet_, miroir, poignee, ruban_, tranche

brancher(sys.modules[__name__])

TEINT = (.590, .345, .245)
ROSE, CLAIRE = A3(.700, .060, .200), A3(1.0, .300, .420)


# ------------------------------------------------------------------ Outils des tireurs (repris par Silas, Zaia et Oubok)
def motif(nom, A):
    """Enregistre une image 0..1 comme motif repetable."""
    res = A.shape[0]
    img = bpy.data.images.new(nom, res, res, alpha=False, float_buffer=True)
    img.colorspace_settings.name = "Non-Color"
    img.pixels.foreach_set(np.repeat(np.clip(A, 0, 1)[..., None], 4, 2).astype(np.float32).ravel())
    img.update()
    AT.MOTIFS[nom] = img


def raies(nom="raies", larg=.22, res=256):
    y = np.meshgrid(np.arange(res), (np.arange(res) + .5) / res, indexing="xy")[1]
    motif(nom, (np.abs(y - .5) < larg).astype(np.float32))


def gaine(v, D, a, b, T, off, mat, trim=None, plis=0, creux=.5, fronce=(), n=24, m=44, ep=.45, bord=.8, cotes=(0, 0), dos=False, seed=0, nv=20, lisse=1.2, far=24, **kw):
    """Etoffe qui epouse un membre : off = ecart (nombre ou ([t], [ecart])), plis en long, fronces en travers."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    p = np.random.default_rng(seed).uniform(0, TAU, 3)
    TH, t = np.linspace(-PI, PI, m, endpoint=False)[None], np.linspace(T[0], T[1], n)[:, None]
    o = np.broadcast_to(off if np.isscalar(off) else np.interp(t, *off), (n, m)).copy()
    if plis:
        o = o + creux * (pli(TH * plis + p[0] + .7 * np.sin(TH * 2 + p[1])) + 1) * .5
    for c, w, k, q in fronce:
        o = o + q * (pli(t * k + 1.3 * np.sin(TH + p[2])) + 1) * .5 * np.exp(-((t - c) / w) ** 2)
    G = enroule(v, D, a, b, TH, t, o, far, lisse, True)
    return coque(G, mat, trim, tuple((a + b) / 2), ep, bord, .20, .14, -.25 if not dos else 0, m, nv, True, (*cotes, 0, 0), dos, angle=30, **kw)


def baudrier(v, D, c, u, w, off, mat, trim=None, m=64, ep=.55, bord=.4, lisse=1.6, far=44):
    """Sangle qui fait le tour du buste dans un plan : c = centre, u = direction en biais (vers l'epaule). Rend la piece et p(angle, ecart)."""
    c, u = np.asarray(c, float), unit(u)
    f = A3(0, -1, 0)
    f = unit(f - u * (f @ u))
    nn = np.cross(u, f)

    def tour(ph, larg, o):
        d = u * np.cos(ph)[:, None] + f * np.sin(ph)[:, None]
        K = np.arange(far, 1, -.3)
        q = (c + nn * larg + d[:, None] * K[:, None]).reshape(-1, 3)
        W = v.at(D, q).reshape(len(ph), len(K)) - o
        i = np.maximum(np.argmax(W < 0, 1), 1)
        return d, K[i]
    ph = np.linspace(0, TAU, m, endpoint=False)
    rang, R0 = [], None
    for x in np.linspace(1, -1, 5):
        d, r = tour(ph, x * w, off)
        rang.append(c + nn * x * w + d * flou(r, lisse, 0, True)[:, None])
        if abs(x) < .1:
            R0 = flou(r, lisse, 0, True)
    o = coque(np.array(rang), mat, trim, tuple(c), ep, bord, .16, .12, -.3, m, 4, True, (1, 1, 0, 0) if trim else (0, 0, 0, 0), angle=28)

    def p(a, plus=0.0, x=0.0):
        """Point de la sangle a l'angle a (0 = epaule, pi/2 = devant), sa normale et sa direction."""
        r = np.interp(a % TAU, np.append(ph, TAU), np.append(R0, R0[0]))
        d = u * math.cos(a) + f * math.sin(a)
        r2 = np.interp((a + .05) % TAU, np.append(ph, TAU), np.append(R0, R0[0]))
        d2 = u * math.cos(a + .05) + f * math.sin(a + .05)
        t = unit(d2 * r2 - d * r)
        n_ = np.cross(t, nn)
        n_ = n_ if n_ @ d > 0 else -n_
        return c + d * r + n_ * plus + nn * x, n_, t
    return o, p


def tendre(G, ax=-1.2, k=.85):
    """Etoffe tendue : chaque rang passe d'un relief a l'autre au lieu de coller aux creux."""
    c = A3(0, ax, 0)
    P = (G - c)[..., :2]
    q = np.linspace(0, TAU, 180, endpoint=False)
    N = np.stack([np.cos(q), np.sin(q)])
    out = G.copy()
    for i in range(len(G)):
        r = np.linalg.norm(P[i], axis=1)
        e = P[i] / r[:, None]
        h = (P[i] @ N).max(0)
        cs = e @ N
        R = np.where(cs > .15, h[None] / np.maximum(cs, .15), 999).min(1)
        out[i, :, :2] = c[:2] + e * (r + (R - r) * k)[:, None]
    return out


def colle_a(o, P, d, off=.3):
    """Projette des points sur une piece deja faite : on arrive de loin, dans la direction -d."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    t = BVHTree.FromPolygons([tuple(p) for p in getV(o)], [tuple(f.vertices) for f in o.data.polygons])
    d = unit(np.asarray(d, float))
    out = []
    for p in P:
        p = np.asarray(p, float)
        h = t.ray_cast(Vector(p + d * 80), Vector(-d))[0]
        out.append((np.array(h) if h is not None else p) + d * off)
    return np.array(out)


def sourire(k=1.0, biais=.3):
    """Retouche de tete4 : coins de la bouche releves, pommettes qui poussent ; biais = un cote plus haut que l'autre."""
    def f(Y):
        Y = Y.copy()
        for s in (1, -1):
            q = k * (1 + s * biais)
            g_ = lambda c, w: np.exp(-(((Y - np.array(c)) / np.array(w)) ** 2).sum(1)) * (Y[:, 1] < 2)
            a = g_((s * 2.7, Y[:, 1].min() + 2.6, -7.3), (1.35, 4.0, 1.15))
            Y[:, 0] += s * .42 * a * q
            Y[:, 2] += .72 * a * q
            Y[:, 1] += .22 * a * q
            b = g_((s * 4.3, Y[:, 1].min() + 3.6, -3.9), (1.7, 4.5, 1.5))
            Y[:, 1] -= .42 * b * q
            Y[:, 2] += .22 * b * q
        return Y
    return f


def trouer(o, C, r):
    """Vrais trous dans une etoffe : retire les faces proches des points C."""
    b = bmesh.new()
    b.from_mesh(o.data)
    F = [f for f in b.faces if any((np.array(f.calc_center_median()) - c) @ (np.array(f.calc_center_median()) - c) < r_ * r_ for c, r_ in zip(C, r))]
    bmesh.ops.delete(b, geom=F, context="FACES")
    b.to_mesh(o.data)
    b.free()
    return o


def tourne(L, c, r):
    """Incline un groupe de pieces autour de c (degres)."""
    R = rot(*r)
    for q in L:
        setV(q, (getV(q) - c) @ R.T + c)
    return L


def seul(k, cote):
    """Contexte : les pieces en double ne se posent que d'un cote."""
    class _S:
        def __enter__(s):
            s.f = type(k).membre
            k.membre = lambda q, t="auto", cotes="lr": s.f(k, q, t, cote)

        def __exit__(s, *a):
            del k.membre
    return _S()


def tournee(prof, mat, c=(0, 0, 0), seg=16, angle=24):
    """Piece de revolution couchee : prof = [(rayon, avancee)], l'avancee va vers l'avant (-Y)."""
    return net(place(lathe(prof, seg, M[mat]), c, (90, 0, 0)), angle)


def dents_(P, D, L, r, mat="os_d", angle=16):
    """Rangee de dents triangulaires : P = racines, D = directions, L = longueurs."""
    out = []
    for p, d, l in zip(P, D, L):
        p, d = np.asarray(p, float), unit(d)
        out.append(net(pointe([p - d * l * .25, p + d * l * .45, p + d * l], r, .03, mat, 6, 5, None, [.95, .8, .03]), angle))
    return out


def voir(i, prepare, arme, vues):
    """Montre une arme seule, couleurs a plat."""
    reset()
    prepare()
    L = arme()
    log("arme", i, "triangles", sum(len(q.data.loops) - 2 * len(q.data.polygons) for q in L))
    croquis("A%d" % i, vues)


# ------------------------------------------------------------------ Matieres
def matieres_():
    raies()
    mats3(marin=((.620, .560, .470), dict(soie=1)), gilet=((.330, .020, .024), dict(rough=.48, edge=1.9, scale=.07, ao=6, bump=.12, cavity=.95)), doubl=((.120, .030, .050), dict(soie=1)), toile=((.050, .038, .070), dict(soie=1)), rose=((.620, .050, .170), dict(soie=1)),
          feutre=((.052, .026, .036), dict(rough=.75, edge=1.5, scale=.06, ao=7, bump=.12, cavity=.9)), cuirb=((.150, .066, .034), dict(rough=.5, edge=1.7, scale=.07, ao=6, bump=.1, cavity=.9)), botte=((.085, .036, .030), dict(rough=.46, edge=1.8, scale=.07, ao=6, bump=.12, cavity=.9)),
          laiton=((.460, .255, .070), dict(rough=.30, metal=1.0, edge=2.0, scale=.05, ao=5, bump=.06, cavity=.95)), fer=((.045, .047, .062), dict(rough=.42, metal=.9, edge=2.0, scale=.05, ao=6, bump=.10, cavity=.95)), encre=((.022, .040, .085), dict(rough=.6, edge=.3, lo=.9, hi=1.2, bump=0, cavity=.1)),
          lueur=((1.0, .13, .20), dict(glow=1)), eclat=((1.0, 1.0, 1.0), dict(glow=1)))
    brode("marin", "raies", 4.2, (.520, .030, .070), None, .0, .95, .4)

    acier_("tranchant", (.420, .440, .500), rough=.20, lo=.78, hi=1.30)
    acier_("corps", (.042, .046, .066), rough=.34)
    acier_("bronze", (.300, .150, .060), rough=.34)
    acier_("requin", (.430, .022, .034), metal=.45, rough=.28, lo=.50, hi=1.9)
    acier_("os_d", (.640, .600, .500), metal=.05, rough=.35, lo=.70, hi=1.25)
    braise_("braise_r", (1.0, .10, .13))
    braise_("braise_c", (1.0, .55, .38))
    M["marin"].diffuse_color = (.75, .45, .42, 1)
    M["laiton"].diffuse_color, M["crin"].diffuse_color = (.62, .38, .12, 1), (.7, .1, .25, 1)


# ------------------------------------------------------------------ Le canon
def marteau():
    """Canon de bord porte a la main : fut de bronze sombre, tete de requin-marteau en fonte laquee, dents forgees, gorge chauffee au rouge."""
    zc = 13.0
    L = []
    c = A3(0, 0, zc)
    # Fut : culasse, tonnerre, volee
    L.append(tournee([(5.2, -30), (8.4, -28.5), (9.6, -24), (10.2, -14), (10.0, -4), (9.2, 4), (8.4, 14), (7.9, 26), (8.4, 34)], "corps", c, 20, 26))
    for y, h, r in ((-25.5, 1.7, 11.2), (-4.0, 1.9, 11.4), (13.0, 1.3, 9.9), (29.0, 1.8, 9.9)):
        L.append(tournee([(r * .86, y - h), (r, y - h * .7), (r, y - h * .25), (r * .93, y - h * .1), (r * .93, y + h * .1), (r, y + h * .25), (r, y + h * .7), (r * .86, y + h)], "laiton", c, 20, 22))
        for i in range(8):
            a = i * TAU / 8 + .15
            L.append(net(H.blob((math.cos(a) * r, -y, zc + math.sin(a) * r), (.75, .75, .75), "laiton", sub=1), 20))
    for i in range(6):                                                            # cannelures du tonnerre
        a = i * TAU / 6 + TAU / 12
        e = A3(math.cos(a), 0, math.sin(a))
        L += tranche([c + e * 10.0 + (0, 22.5, 0), c + e * 10.6 + (0, 12, 0), c + e * 10.0 + (0, 7.0, 0)], [(0, .5), (.5, 1.5), (1, .3)], [(0, .5), (.5, 1.5), (1, .3)], .7, [(-1, .1, "laiton"), (-.4, 1, "bronze"), (.4, 1, "laiton"), (1, .1, None)], 10, nrm=e, angle=18)
    q = np.linspace(16, 26, 60)                                                   # cordage mouille autour de la volee
    L.append(net(tube(np.stack([np.cos(q * 2.9) * 8.9, -q, zc + np.sin(q * 2.9) * 8.9], 1), 1.0, 5, M["corde"]), 24))
    # Tete : marteau, front bombe, joues ; tout le bas est la machoire
    v = Vol((-31, -78, -8), (31, -28, 34), .55)
    w = v.new()
    w.add(limb([(0, -30, zc), (0, -40, zc + .5), (0, -50, zc + 1.5)], [9.2, 10.6, 11.6]))
    w.add(limb([(0, -50, zc + 4.0), (0, -60, zc + 6.5), (0, -67.5, zc + 7.0)], [10.0, 8.0, 5.0], None, ((0, 0, 1), .72)), 3.0)
    w.add(mir(limb([(0, -58, zc + 7.2), (10, -60.5, zc + 7.6), (20, -58.0, zc + 7.0), (27, -52.5, zc + 5.6)], [6.4, 6.6, 6.0, 4.6], None, ((0, 0, 1), .55))), 3.0)
    w.sub(mir(limb([(6.5, -70.5, zc + 7.5), (15.0, -69.0, zc + 7.5)], [2.2, 2.2])), 1.6)          # bord d'attaque echancre
    w.sub(limb([(0, -40, zc - 1.0), (0, -80, zc - 2.0)], [7.4, 10.4]), 1.2)                       # la gueule
    haut = smax(w.D, v.full(limb([(0, -20, -9.2), (0, -90, -9.2)], [16, 16])) * 0 + (zc - 2.2 - v.Z) * .95, .6)
    L.append(tailler(v.mesh(haut.astype(np.float32), M["requin"], 9500), 3.4, .85, 16, 3))
    w2 = v.new()                                                                  # machoire du bas : un fer a cheval epais
    w2.add(limb([(0, -30, zc), (0, -42, zc - 1.0)], [9.4, 11.0]))
    w2.add(mir(limb([(9.0, -42, zc - 4.0), (10.4, -54, zc - 8.0), (7.4, -65, zc - 11.5), (0, -70.5, zc - 13.0)], [3.6, 3.5, 3.2, 3.0])), 2.4)
    w2.add(limb([(0, -40, zc - 8.5), (0, -54, zc - 12.0), (0, -66, zc - 13.5)], [5.5, 5.0, 3.5], None, ((0, 0, 1), .6)), 3.0)
    w2.sub(limb([(0, -40, zc - 1.0), (0, -80, zc - 3.0)], [7.4, 9.6]), 1.2)
    bas = smax(w2.D, (v.Z - zc + 1.6) * .95, .6)
    L.append(tailler(v.mesh(bas.astype(np.float32), M["corps"], 6500), 3.2, .85, 16, 4))
    for s in (1, -1):                                                             # charnieres et boulons de machoire
        L.append(net(tube([(s * 9.0, -40, zc - 1.8), (s * 13.2, -40, zc - 1.8)], [3.6, 3.2], 8, M["laiton"]), 22))
        L.append(net(tube([(s * 13.0, -40, zc - 1.8), (s * 14.0, -40, zc - 1.8)], [1.7, 1.3], 6, M["corps"]), 22))
        e = A3(s * 26.5, -53.5, zc + 5.6)                                         # yeux au bout du marteau
        L += [net(q_, 22) for q_ in cabochon(e + (s * 3.0, -1.5, .4), 2.3, 2.3, "braise_c", "laiton", (s * .9, -.35, .25), 1.2, 12, .9)]
        L += [net(q_, 18) for q_ in cabochon(e + (s * 3.9, -1.9, .65), .55, 1.9, "corps", None, (s * .9, -.35, .25), .5, 8)]
        L.append(net(tube(spline([e + (s * 1.2, -4.0, 3.0), e + (s * 2.6, .5, 4.0), e + (s * 1.8, 5.5, 2.4)], 8), [.1, 1.0, 1.15, 1.2, 1.15, 1.0, .7, .1], 5, M["laiton"]), 20))
        L += filet_([(s * 4.0, -67.6, zc + 11.0), (s * 12.0, -64.5, zc + 11.4), (s * 21.5, -58.5, zc + 10.4)], .42, "laiton", (1,), 12)
        for i in range(4):                                                        # ouies incandescentes
            y = -31.5 - i * 3.0
            a = np.linspace(-.35, .85, 9)
            r = 9.9 + .42 * i
            L.append(net(tube(np.stack([s * np.cos(a) * r, y - 1.5 * np.cos(a * 1.6), zc + np.sin(a) * r], 1), [.05, .5, .72, .8, .8, .8, .72, .5, .05], 5, M["braise_r"]), 0))
    # Dents : deux rangs en haut, un rang en bas
    for rg, (r0, dy, l0, n) in enumerate(((9.6, 0, 6.0, 11), (8.4, 4.0, 4.2, 10))):
        A_ = np.linspace(-1.32, 1.32, n)
        L += dents_([(math.sin(a) * r0 * 1.08, -69.5 + dy + 9.5 * (1 - math.cos(a)), zc + 2.2 + 2.6 * math.cos(a)) for a in A_], [(-math.sin(a) * .22, -.30, -1) for a in A_], [l0 * (.72 + .45 * math.cos(a)) * (1.12 if i % 2 else .88) for i, a in enumerate(A_)], 1.42 - .3 * rg)
    A_ = np.linspace(-1.35, 1.35, 10)
    L += dents_([(math.sin(a) * 8.9, -70.5 + 17 * (1 - math.cos(a)), zc - 10.6 + 5.6 * (1 - math.cos(a))) for a in A_], [(-math.sin(a) * .15, -.18, 1) for a in A_], [5.0 * (.75 + .35 * math.cos(a)) * (.85 if i % 2 else 1.1) for i, a in enumerate(A_)], 1.35)
    # Fond de l'ame : la chaleur
    L.append(net(H.blob((0, -46.0, zc - 1.0), (7.6, 4.5, 7.6), "braise_r", sub=3), 0))
    L.append(net(H.blob((0, -49.8, zc - 1.0), (4.2, 2.6, 4.2), "braise_c", sub=2), 0))
    # Aileron dorsal (il sert de mire), nageoires et queue
    co = [(-1, .05, "tranchant"), (-.72, .8, "laiton"), (-.60, 1.0, "requin"), (.55, 1.0, "laiton"), (.70, .8, "requin"), (1, .1, None)]
    L += tranche([(0, -4, zc + 9.5), (0, 3.5, zc + 17), (0, 14.0, zc + 24.5)], [(0, 9.5), (.45, 6.0), (1, 0)], [(0, 9.0), (.45, 4.0), (1, 0)], [(0, 1.5), (.6, 1.0), (1, .15)], co, 24)
    for s in (1, -1):
        L += tranche([(s * 8.5, -18, zc + 1), (s * 15.0, -13, zc + 1.5), (s * 21.0, -4, zc - .5)], [(0, 5.0), (.45, 3.6), (1, 0)], [(0, 5.0), (.45, 2.6), (1, 0)], [(0, 1.1), (1, .1)], [(q_[0], q_[1], q_[2]) for q_ in co], 18, nrm=(0, .25, 1))
    for s, l in ((1, 1.0), (-1, .72)):                                            # caudale : grand lobe en haut
        L += tranche([(0, 27.5, zc), (0, 35.0, zc + s * 7 * l), (0, 45.0, zc + s * 19 * l)], [(0, 3.4), (.4, 4.6), (1, 0)], [(0, 3.4), (.4, 3.8), (1, 0)], [(0, 1.8), (.6, 1.1), (1, .12)], co, 20)
    L.append(net(H.blob((0, 29.5, zc), (3.2, 3.6, 3.2), "laiton", sub=2), 22))
    # Platine a silex, bassinet, gachette et poignee
    L.append(poutre([(-10.2, 19, zc + 3.5), (-10.8, 9, zc + 3.0), (-10.2, 0, zc + 2.0)], [2.9, 3.3, 2.2], [.9, 1.0, .8], "laiton", (1, 0, 0), 3.6, 10, 8, 22))
    L += tranche([(-12.0, 13, zc + 3), (-12.4, 15.5, zc + 9), (-12.2, 10.5, zc + 13.5), (-12.0, 5.5, zc + 12.5)], [(0, 1.7), (.5, 1.5), (1, 1.3)], [(0, 1.7), (.5, 1.5), (1, 1.3)], 1.0, [(-1, .3, "tranchant"), (0, 1, "corps"), (1, .3, None)], 16)
    L.append(net(pointe([(-12.0, 6.0, zc + 12.5), (-12.0, 3.5, zc + 11.0), (-12.0, 1.5, zc + 9.0)], 1.5, .1, "os_d", 5, 5), 14))
    L.append(net(H.blob((-11.4, 1.0, zc + 5.6), (1.7, 2.4, 1.1), "braise_c", sub=2), 0))
    L.append(poutre([(0, 1.6, 7.5), (0, .4, 2.0), (0, .2, -4.0), (0, 1.6, -10.5)], [2.2, 2.0, 2.1, 2.7], [3.2, 2.5, 2.5, 3.2], "bois", (0, 1, 0), 3.0, 12, 14, 24))
    for z in (4.2, 1.0, -2.2, -5.4):
        L.append(poutre([(0, .3, z + 1.1), (0, .3, z - 1.1)], [2.45], [2.95], "cuirb", (0, 1, 0), 3, 12, 3, 22))
    L.append(net(H.blob((0, 1.9, -11.8), (3.3, 3.7, 2.2), "laiton", sub=2), 22))
    L.append(net(tube(spline([(0, -4.5, 6.0), (0, -9.0, 1.5), (0, -7.0, -4.5), (0, -1.5, -8.0)], 14), .75, 6, M["laiton"]), 22))
    L.append(poutre([(0, -6, 7.0), (0, 14, 7.0)], [3.4, 4.2], [2.6], "bois", (0, 0, 1), 4, 12, 6, 22))
    # Poignee de portage, bout de chaine et ruban rose
    L.append(net(tube(spline([(0, 19.5, zc + 9.5), (0, 19.5, zc + 15.5), (0, 9.0, zc + 16.0)], 10), 1.0, 7, M["cuirb"]), 24))
    P = spline([(0, 1.9, -13.5), (1.0, 4.0, -19), (2.0, 7.5, -24), (2.0, 9.0, -30)], 9)
    for i in range(8):
        d = unit(P[i + 1] - P[i])
        u_ = unit(np.cross(d, (1, .2, 0) if i % 2 else (0, 1, .3)))
        L.append(net(tube([(P[i] + P[i + 1]) / 2 + d * math.sin(a) * 1.75 + u_ * math.cos(a) * 1.05 for a in np.linspace(0, TAU, 9)], .42, 5, M["laiton"]), 22))
    L.append(net(H.blob(tuple(P[-1] - (0, 0, 2.6)), (2.6, 2.6, 2.6), "fer", sub=2), 18))
    ruban_(L, (0, 31, zc - 2), 26, 1.7, "rose", None, 1, (.1, .55, -.85))
    ruban_(L, (0, 31, zc - 2), 18, 1.3, "rose", None, 3, (-.3, .75, -.55))
    return L


# ------------------------------------------------------------------ Le bicorne
def bicorne():
    """Bicorne de feutre, mordu devant et troue de balles ; cocarde rose, dents cousues."""
    c, L = E0 + A3(0, 3.2, 6.6), []

    def base_(x, s):
        return np.stack([22.5 * x, -s * 11.2 * (1 - np.abs(x) ** 2.3), -1.6 + 3.2 * np.abs(x) ** 2.0 - .8 * s * (1 - x * x)], -1)

    def rabat(s):
        def f(u, v):
            x = u * 2 - 1
            b = base_(x, s)
            h = 3.4 + (12.6 if s > 0 else 14.6) * (1 - np.abs(x) ** 1.9)
            if s > 0:                                                             # morsure : un arc de dents
                d = np.clip(1 - ((x - .47) / .20) ** 2, 0, 1) ** .5
                h = h - d * (6.8 + 1.6 * np.abs(np.sin((x - .47) * 40)))
            h = h + .35 * np.sin(x * 9 + s)
            t = b + np.stack([.6 * x, -s * (3.6 * (1 - x * x) + .4), h], -1)
            p = b + (t - b) * v[..., None]
            p[..., 1] += -s * 1.6 * np.sin(v * PI) * (1 - x * x)
            return p[..., 0], p[..., 1], p[..., 2]
        return coque(np.stack(f(*np.meshgrid(np.linspace(0, 1, 57), np.linspace(0, 1, 12))), -1) + c, "feutre", "laiton", tuple(c + (0, 0, 4)), .7, 1.0, .24, .16, 0, 44, 9, False, (0, 1, 0, 0), True, angle=24)
    a, b = rabat(1), rabat(-1)
    trouer(a, [c + A3(-9.6, -13.2, 7.2), c + A3(-4.6, -15.2, 9.4)], [1.7, 1.15])
    L += [a, b]
    for p, r in ((c + A3(-9.6, -12.2, 7.2), 2.0), (c + A3(-4.6, -14.2, 9.4), 1.4)):  # bord brule des trous
        n_ = unit(A3((p[0] - c[0]) * .06, -1, .25))
        e = unit(np.cross((0, 0, 1), n_))
        h = np.cross(n_, e)
        for i in range(7):
            q = i * TAU / 7
            d = e * math.cos(q) + h * math.sin(q)
            L.append(net(pointe([p + n_ * 1.2 + d * r * .85, p + n_ * 1.7 + d * r * 1.35, p + n_ * 1.5 + d * r * (1.8 + .3 * (i % 2))], .42, .03, "cuirb", 5, 4), 14))

    def dessous(u, v):                                                            # sous le bord, du crane a la ligne de pli
        a_ = TAU * u
        x = np.sin(a_)
        e = np.stack([x * 9.0, -np.cos(a_) * 10.4, 0 * a_ - .6], -1)
        x2 = np.sign(x) * np.abs(x) ** 1.15
        o_ = np.stack([22.5 * x2, -np.sign(np.cos(a_)) * 11.2 * (1 - np.abs(x2) ** 2.3), -1.6 + 3.2 * x2 ** 2 - .8 * np.sign(np.cos(a_)) * (1 - x2 * x2)], -1)
        p = e + (o_ - e) * v[..., None]
        return p[..., 0] + c[0], p[..., 1] + c[1], p[..., 2] + c[2]
    L.append(coque(grille(dessous, 5, 73)[:, :-1], "feutre", None, tuple(c + (0, 0, 60)), .4, .3, .1, .1, 0, 48, 3, True, (0, 0, 0, 0), True, angle=30))
    f = lambda u, v: (c[0] + np.sin(TAU * u) * 10.2 * np.interp(v, [0, .4, .8, 1], [.94, 1, .66, .03]), c[1] - np.cos(TAU * u) * 11.9 * np.interp(v, [0, .4, .8, 1], [.92, 1, .66, .03]), c[2] - .8 + np.interp(v, [0, .4, .8, 1], [0, 7, 11.5, 12.4]))
    L.append(coque(grille(f, 9, 33)[:, :-1], "feutre", None, tuple(c), .5, .3, .1, .1, 0, 32, 9, True, (0, 0, 0, 0), angle=24))
    p0 = c + A3(3.0, -16.4, 6.2)                                                  # cocarde rose, dent de requin au centre
    n_ = unit(A3(.10, -1, .20))
    for i in range(9):
        q = i * TAU / 9
        d = A3(math.cos(q), 0, math.sin(q))
        L.append(petale(p0 + n_ * .2, d, n_, 4.7 if i % 2 else 4.0, 1.7, "rose", None, .22, .4, .2, 6, 5))
    L += [net(x, 22) for x in cabochon(tuple(p0 + n_ * .9), 1.7, 1.7, "lueur", "laiton", tuple(n_), .8, 10, .6)]
    for x in (-15.5, -12.8, 14.4, 17.0):                                           # dents cousues au galon
        z = 3.4 + 12.6 * (1 - abs(x / 22.5) ** 1.9)
        y = -11.2 * (1 - abs(x / 22.5) ** 2.3) - 3.6 * (1 - (x / 22.5) ** 2) - 1.0
        L.append(net(pointe([c + A3(x, y, z - 1.8), c + A3(x, y - .5, z - 4.2), c + A3(x * 1.01, y - .2, z - 6.4)], 1.05, .03, "nacre", 6, 5, None, [.9, .85, .03]), 14))
    return [tag(q, "head") for q in tourne(L, c, (9, 6, -5))]


def champion18():
    reset()
    rig("Quinn")
    matieres_()
    bd.PLANS.clear()
    bd.PLANS.update(gilet=6.5, toile=7.5, feutre=7.5, rose=5.5, botte=6.0, marin=6.0)
    o = []
    k = Chair(o, "femme", {"pelvis": 1.18, "spine": 1.22, "chest": 1.13, "neck": 1.24, "clav": 1.14, "upper": 1.26, "fore": 1.24, "mi": 1.20, "hand": 1.14, "thigh": 1.17, "shin": 1.13, "foot": 1.08})
    v, T = tete4(k, TEINT, dict(menton=(0, .05, .75), menton2=(.35, 0, .60), angle=(.65, -.15, .35), arcade=(0, .35, .15), racine=(0, .30, 0), nez=(0, .55, .75), base_nez=(0, .30, .50), aile=(.12, .20, .45), pommette=(.40, -.35, .20), joue=(1.35, -.70, .10), bouche=(.45, .10, 1.05), levre=(0, -.10, .55), front=(0, -.15, 0), coin_ext=(.20, 0, .10)), 12500, 1.06, retouche=sourire(1.25, -.35),
                 iris=(.62, .20, .10), iris_g=None, sourcil=ROSE * .45, levres=(.560, .085, .110), fard=(.150, .040, .080), cils=True, fronce=.22, epais=1.05, taches=90,
                 marques=[([(4.9, -2.2), (4.6, -3.3)], [.26, .02], (.030, .045, .090), .95, False), ([(5.6, -2.0), (5.4, -3.0)], [.24, .02], (.030, .045, .090), .95, False), ([(4.15, -2.3), (3.8, -3.2)], [.22, .02], (.030, .045, .090), .95, False),
                          ([(-1.6, -6.0), (-2.2, -8.2), (-2.0, -9.6)], [.03, .12, .02], (.720, .420, .340), .9, False), ([(-5.0, 3.6), (-4.4, 1.6)], [.03, .13], (.720, .420, .340), .9, False)])
    # Cheveux courts, rose vif, en bataille sous le chapeau
    T.append(tag(tailler(crane_cheveux(v, ROSE * .62, 7.2, 1.8, -7.2, .8, .3, 4.5, gonfle=.7), 2.4, .85), "head"))
    cap = v.nu - 1.0
    r = np.random.default_rng(21)
    for i in range(11):                                                        # frange qui part sur le cote
        x = -.85 + 1.70 * i / 10
        q = sur_crane(v, cap, [(x * .5 + .05, -.55, .95), (x * .85, -.92 + .3 * x * x, .62)], .5, 1.6, n=4)
        e = q[-1]
        l = 2.6 + 2.6 * abs(x) + r.uniform(0, 1.6)
        T.append(tag(meche4(np.vstack([q, [e + (x * 1.4 + .5, -1.0, -l * .5), e + (x * 2.2 + 1.0, -.6, -l)]]), 1.75 * r.uniform(.8, 1.2), ROSE * r.uniform(.8, 1.2), CLAIRE, 10, (.4, 1, 1, .8, .03), dehors=(x * .5, -1, .2)), "head"))
    for s in (1, -1):
        for i in range(8):                                                     # tempes et nuque, coupees court
            a = .95 + i * .29
            x, y = s * math.sin(a), -math.cos(a)
            q = sur_crane(v, cap, [(x * .95, y * .9, .42), (x, y, -.02), (x * .95, y * .97, -.35)], .3, 1.4, n=4)
            e = q[-1]
            l = 3.4 + 1.8 * (i % 2) + r.uniform(0, 1.5)
            T.append(tag(meche4(np.vstack([q, [e + (x * 1.5, y * 1.5, -l * .55), e + (x * 2.6, y * 2.6, -l)]]), 2.1 * r.uniform(.8, 1.15), ROSE * r.uniform(.7, 1.15), CLAIRE * r.uniform(.8, 1), 9, (.4, 1, 1, .75, .03)), "head"))
    for s, n_ in ((1, 3), (-1, 1)):                                            # anneaux d'oreille
        for i in range(n_):
            p = E0 + A3(s * (8.0 + .1 * i), .6 + 1.2 * i, -3.2 + 1.7 * i)
            a = np.linspace(0, TAU, 13)
            T.append(tag(net(tube(p + np.stack([0 * a, np.sin(a) * 1.25, np.cos(a) * 1.25 - 1.0], 1), .26, 5, M["laiton"]), 20), "head"))
    T += bicorne()
    log("tete")
    tv, D = k.vt, k.T
    # Peau visible : gorge, avant-bras, main gauche
    o.append(tag(k.peau(TRONC, lambda p: (p[:, 2] > 132) & (p[:, 2] < 151), teint=TEINT, nom="gorge"), "auto"))
    a_ = np.linspace(-1.15, 1.15, 17)                                          # collier de dents, juste sous le cou
    peaux = [x for x in o + T if x.data.materials and x.data.materials[0] == M["chair"]]

    def sur_peau(p, d, off):
        """Le point le plus en avant parmi toutes les pieces de peau."""
        L_ = [colle_a(x, [p], d, off)[0] for x in peaux]
        return max(L_, key=lambda q_: float(np.dot(q_, unit(d))))
    P = [sur_peau((math.sin(a) * .5, -1.0, 149.2 - 1.8 * math.cos(a)), (math.sin(a), -math.cos(a), 0), .35) for a in a_]
    o.append(tag(net(tube(P, .58, 6, M["cuirb"]), 24), "neck"))
    for i, l in ((5, 2.6), (7, 3.3), (8, 4.6), (9, 3.3), (11, 2.6)):
        q = [sur_peau((P[i][0], -1.0, P[i][2] - l * u_), (math.sin(a_[i]) * .6, -1, 0), 1.25) for u_ in (.05, .55, 1.0)]        # la dent suit le sternum
        o.append(tag(net(pointe(q, .95 + .06 * l, .03, "nacre", 6, 5, None, [.8, .85, .03]), 14), "neck"))
        o.append(tag(net(H.blob(tuple(A3(*P[i]) + (0, -.45, 0)), (.8, .7, .7), "laiton", sub=1), 20), "neck"))
    q = k.peau(BRAS + AVANT, lambda p: p[:, 2] < 131, teint=TEINT, nom="bras")
    apply_mod(q, "DECIMATE", ratio=.6)
    o.append(tag(net(q, 24), "auto"))
    q = k.peau(MAIN, lambda p: p[:, 0] > 0, teint=TEINT, nom="main")
    apply_mod(q, "DECIMATE", ratio=.6)
    o.append(tag(net(q, 24), "hand_l"))
    q = k.peau(MAIN, lambda p: p[:, 0] < 0, "cuirb", nom="gant")
    setV(q, getV(q) + getN(q) * .25)
    apply_mod(q, "DECIMATE", ratio=.32)
    o.append(tag(net(q, 26), "hand_r"))

    def bras_pt(t, a, off, cote):
        """Point pose sur le bras : t = 0 au poignet, 1 au coude."""
        q_ = enroule(k.vb, k.A, tuple(k.c), tuple(k.b), np.array([[a]]), np.array([[t]]), off, 18, 0)[0, 0]
        return A3(q_[0] * cote, q_[1], q_[2])
    for c_, t_ in ((1, "lowerarm_l"), (-1, "lowerarm_r")):                     # tatouages : vagues, squales, anneaux
        for t0 in (.13, .175, .86) if c_ > 0 else (.86, .90):
            P = [bras_pt(t0, a, .04, c_) for a in np.linspace(0, TAU, 25)]
            o.append(tag(net(tube(P, .34, 5, M["encre"]), 0), t_))
        for j_ in range(3):
            P = [bras_pt(.30 + .11 * j_ + .035 * math.sin(a * 5 + j_ * 2), a, .04, c_) for a in np.linspace(0, TAU, 49)]
            o.append(tag(net(tube(P, .30 + .10 * np.sin(np.linspace(0, TAU, 49) * 5), 5, M["encre"]), 0), t_))
        for a0 in np.linspace(0, TAU, 5, endpoint=False):                      # ailerons entre deux vagues
            P = [bras_pt(.62 + .15 * u_, a0 + .28 * u_ ** 2, .05, c_) for u_ in np.linspace(0, 1, 6)]
            o.append(tag(net(tube(P, [1.15, .95, .72, .5, .28, .04], 5, M["encre"]), 0), t_))
    # Chemise rayee, grand col ouvert, manches bouffantes retroussees
    corsage(k, D, lambda a: 143.5 - 9.0 * np.exp(-(a / .42) ** 2), lambda a: 97.0 + 0 * a, "marin", "rose", .7, .5, 0, .6, None, .5, lisse=.9)
    o.append(tag(col_montant(146.0, 151.5, 11.8, 14.2, "marin", "rose", .6, 1.35, h=lambda u: 1.6 * np.sin(PI * u), doublure="marin", evase=.9), "neck"))
    k.membre(gaine(k.vb, k.A, k.b, k.a, (.10, .98), ([.10, .22, .50, .80, .98], [1.0, 2.7, 3.2, 2.4, 1.2]), "marin", None, 9, 1.3, ((.20, .10, 40, .5),), 22, 44, .45, dos=True, seed=4, nv=18, far=18), "auto")
    k.membre(gaine(k.vb, k.A, k.b, k.a, (.02, .17), ([.02, .10, .17], [1.7, 2.4, 1.9]), "marin", "rose", 5, .5, (), 8, 40, .6, .7, (1, 1), dos=True, seed=8, nv=6, far=18), "auto")
    # Gilet de cuir rouge, ouvert, recousu
    dc = dechire(20, 11, (0, 1.6), 1)

    def gilet(u, w_):
        th = .62 + (TAU - 1.24) * u
        ouv = 1 - np.minimum(u, 1 - u) * 2
        z = 147.5 - 46.5 * w_ - 4.0 * np.cos(th) * w_ + .5 * dc(u) * w_ ** 4
        th2 = np.sign(th - PI) * (np.abs(th - PI) + .20 * np.sin(np.clip(w_ * 1.15, 0, 1) * PI) * ouv ** 3) + PI
        G = enroule(tv, D, (0, -1.2, 70), (0, -1.2, 160), th2, (z - 70) / 90, 1.9, 34, 1.0)
        d_ = unit(G * (1, 1, 0))
        G = G + d_ * (9.0 * np.clip(w_ - .72, 0, 1) ** 1.3 + .9 * pli(th * 7 + 1) * np.clip(w_ - .35, 0, 1))[..., None]
        return G[..., 0], G[..., 1], G[..., 2]
    Gg = tendre(grille(gilet, 26, 80))
    qg = coque(Gg, "gilet", "laiton", (0, 0, 122), .9, 1.1, .26, .18, 0, 74, 22, False, (0, 1, 1, 1), True, doublure="doubl", fil=(.8, .35), angle=24)
    o.append(tag(qg, "auto"))
    for s in (0, 1):                                                           # revers en pointe
        Q = (Gg[:12, :6] if s == 0 else Gg[:12, -6:][:, ::-1])[:, ::-1]
        d_ = unit((Q - (0, -1, 0)) * (1, 1, 0))
        t_, w_ = np.linspace(0, 1, 6)[None, :, None], np.linspace(0, 1, 12)[:, None, None]
        P = Q[:, -1:] + (Q - Q[:, -1:]) * (1.45 * np.sin(np.clip(w_ * .98 + .06, 0, 1) * PI) ** .6 * (1 - .34 * (np.abs(w_ - .30) < .05))) + d_ * (.9 + .9 * np.sin(t_ * PI * .7))
        o.append(tag(coque(P, "gilet", "laiton", (0, -1, 130), .6, .7, .24, .14, -.4, 9, 13, False, (0, 1, 1, 1), True, angle=24), "chest"))
        for i in (14, 17, 20, 23):
            p = Gg[i, 4 if s == 0 else -5]
            o.append(tag(net(H.blob(tuple(p + unit(p * (1, 1, 0)) * 1.2), (1.25, 1.25, 1.25), "laiton", sub=2), 22), "belly"))
    c0 = A3(-7.4, 0, 115.0)                                                    # la machoire de l'equipage, cousue dans le dos
    for s, a_ in ((1, np.linspace(.18, PI - .18, 15)), (-1, np.linspace(.18, PI - .18, 15))):
        cad = colle_a(qg, [c0 + (math.cos(a) * 7.0, 0, s * (1.2 + math.sin(a) * 5.4)) for a in a_], (0, 1, 0), .15)
        o.append(tag(net(tube(cad, np.interp(a_, [.18, .7, PI - .7, PI - .18], [.25, 1.05, 1.05, .25]), 6, M["nacre"]), 24), "belly"))
        for a in np.linspace(.42, PI - .42, 7):
            p0, p1 = colle_a(qg, [c0 + (math.cos(a) * 6.6, 0, s * (1.2 + math.sin(a) * 5.0)), c0 + (math.cos(a) * 4.0, 0, s * (.7 + math.sin(a) * 1.7))], (0, 1, 0), .4)
            o.append(tag(net(pointe([p0, (p0 + p1) / 2 + (0, .3, 0), p1], .95, .03, "nacre", 5, 4, None, [1, .75, .03]), 14), "belly"))
    for i in range(6):                                                         # grande couture dans le dos
        a = 97 + i * 2.6
        P = tv.onto(D, [(-2.0, 0, a - .8), (2.0, 0, a + .8)], (0, 1, 0), 3.4)
        o.append(tag(net(tube([P[0], (P[0] + P[1]) / 2 + (0, .8, 0), P[1]], .42, 5, M["rose"]), 22), "belly" if a < 122 else "chest"))
    # Epaule gauche : hublot de laiton ; epaule droite : cordage
    S = k.a + A3(1.0, 0, 2.4)
    n0 = unit(A3(.72, -.10, .69))
    e1 = unit(np.cross((0, -1, 0), n0))
    e2 = np.cross(n0, e1)

    def dome(u, w_):
        a = TAU * u
        r_ = np.interp(w_, [0, 1], [3.6, 11.6])
        h_ = 8.6 - 7.4 * (r_ / 11.6) ** 2.2
        P = S + n0 * h_[..., None] + e1 * (np.cos(a) * r_ * 1.02)[..., None] + e2 * (np.sin(a) * r_)[..., None]
        return P[..., 0], P[..., 1], P[..., 2]
    k.membre(coque(grille(dome, 9, 41)[:, :-1], "gilet", "laiton", tuple(S - n0 * 6), .9, 1.5, .4, .2, -.7, 40, 8, True, (1, 1, 0, 0), fil=(.7, .4), angle=20), "pad_l", "l")
    for x in cabochon(tuple(S + n0 * 7.6), 3.8, 3.8, "lueur", "laiton", tuple(n0), 1.9, 16, 1.4):
        k.membre(net(x, 22), "pad_l", "l")
    for i in range(8):
        a = i * TAU / 8 + .2
        k.membre(net(H.blob(tuple(S + n0 * 6.9 + e1 * math.cos(a) * 7.8 + e2 * math.sin(a) * 7.8), (.95, .95, .95), "laiton", sub=1), 20), "pad_l", "l")
    for j_, (rr, z_) in enumerate(((8.6, .5), (9.4, -2.0), (9.8, -4.6))):       # trois tours de cordage a droite
        a = np.linspace(-2.2, 2.2, 14)
        for q in corde([S + A3(-4.0 + 0 * t, 0, 0) + A3(math.cos(t * .5) * rr * .95, math.sin(t * .72) * rr, 5.4 + z_ - 3.2 * (t * .42) ** 2) for t in a], 1.25, "corde", n=34):
            k.membre(q, "pad_l", "r")
    # Bandouliere de boulets, de l'epaule droite a la hanche gauche
    q, pt = baudrier(tv, D, (2.0, -1.0, 119.0), (-.52, 0, .85), 2.6, 3.2, "cuirb", "laiton")
    o.append(tag(q, "chest"))
    for i, a in enumerate((.50, .86, 1.22, 1.60, 1.98, 2.36)):
        p, n_, t_ = pt(a, 2.9)
        o.append(tag(net(H.blob(tuple(p), (3.35, 3.35, 3.35), "fer" if i != 2 else "lueur", sub=3), 0), "chest" if a < 1.7 else "belly"))
        b = [p - n_ * 2.6 + t_ * math.cos(h) * 3.0 + np.cross(n_, t_) * math.sin(h) * 3.0 for h in np.linspace(0, TAU, 15)]
        o.append(tag(net(tube([x + n_ * .9 for x in b], .85, 6, M["laiton"]), 22), "chest" if a < 1.7 else "belly"))
        for s in (1, -1):                                                      # griffes qui tiennent le boulet
            e = np.cross(n_, t_) * s
            o.append(tag(net(pointe([p - n_ * 1.6 + e * 3.4, p + n_ * 1.0 + e * 3.5, p + n_ * 3.0 + e * 1.7], .75, .2, "laiton", 7, 5), 20), "chest" if a < 1.7 else "belly"))
    for a in (3.4, 4.0, 4.6, 5.2):
        p, n_, t_ = pt(a, .8)
        o.append(tag(net(H.blob(tuple(p), (1.1, 1.1, 1.1), "laiton", sub=1), 20), "chest"))
    # Ceinture, boucle a machoire, echarpe rose et sacoche de poudre
    obi(k, 95.0, 4.2, "rose", None, 2.0, .9, plis=3)
    o.append(bague(tv, D, 94.0, 2.5, 1.0, .5, "botte", "laiton", 3.4, .9, t="pelvis", bord=.45))
    p = tv.onto(D, [(1.0, 0, 94.0)], (0, -1, 0), 4.8)[0]
    a = np.linspace(-.5, PI + .5, 15)
    o.append(tag(net(tube(np.stack([p[0] + np.cos(a) * 4.6, 0 * a + p[1] - .5, p[2] + 1.0 - np.sin(a) * 4.0], 1), np.interp(a, [-.5, .3, PI - .3, PI + .5], [.3, 1.0, 1.0, .3]), 6, M["laiton"]), 22), "pelvis"))
    a = np.linspace(.15, PI - .15, 7)
    o += [tag(x, "pelvis") for x in dents_([(p[0] + math.cos(t) * 4.2, p[1] - .7, p[2] + 1.0 - math.sin(t) * 3.6) for t in a], [(-math.cos(t) * .5, -.1, math.sin(t)) for t in a], [2.6] * 7, .8, "nacre")]
    for i, (dx, l, w_) in enumerate(((0, 40, 3.4), (3.4, 30, 2.8))):              # pans de l'echarpe a droite
        c0 = A3(-13.0 + dx, -12.0 - .8 * i, 96)
        o.append(ruban([c0, c0 + (-1.0, -2.6, -l * .3), c0 + (-2.4, -2.8, -l * .65), c0 + (-3.2, -1.6, -l)], w_, "rose", "laiton", (1, .35, 0), "skirt", .4, .35, .5, 28, [.5, .9, 1.1, 1.2, 1.0], vrille=[0, .3, -.2, .3]))
    o.append(tag(H.blob((-12.4, -12.2, 97.5), (3.0, 2.4, 3.0), "rose", sub=2), "pelvis"))
    p = A3(19.5, 1.0, 88)                                                     # poire a poudre
    o.append(tag(net(tube(spline([p + (0, -7, 4), p + (1.0, -4, -1), p + (.6, 2.0, -2.0), p + (-.4, 6.0, 1.0)], 12), [1.0, 1.8, 2.9, 3.7, 4.2, 4.4, 4.4, 4.2, 3.6, 2.8, 1.8, .8], 10, M["bois"]), 22), "pelvis"))
    o.append(tag(net(tube([p + (0, -7.2, 4.2), p + (-.2, -9.0, 5.8)], [1.3, .9], 7, M["laiton"]), 22), "pelvis"))
    # Culotte bouffante ; a droite botte a revers, a gauche jambe de laiton
    with seul(k, "r"):
        k.membre(gaine(k.vj, k.L, k.g, k.h + (.4, 0, 0), (.02, 1.0), ([.02, .14, .45, .80, 1.0], [1.0, 3.2, 3.4, 2.4, 1.6]), "toile", None, 7, 1.5, ((.10, .09, 40, .8),), 26, 48, .5, seed=3, nv=22, far=20))
        F = chausse(k, "botte", "sombre", 42, pointe_=1.05)
        k.membre(gaine(k.vj, F, k.p, k.g, (.80, 1.04), ([.80, .90, 1.04], [1.2, 2.8, 4.0]), "gilet", "laiton", 3, .6, (), 8, 40, .8, .9, (1, 1), dos=True, seed=2, nv=6, far=20), "calf_l")
        sangles_nettes(k, F, (11, 19), "cuirb", "laiton", 1.1)
        k.membre(tailler(plaque(k.vj, F, .2, 1.3, np.maximum(k.vj.Y + 13.0 + .30 * k.vj.Z, 1.2 - k.vj.Z), "laiton", 1300, .3), 3.0, .8), "foot_l")
    a, b, c = k.h, k.g, k.p
    with seul(k, "l"):
        ch = dechire(14, 5, (0, .05), 1)
        k.membre(gaine(k.vj, k.L, k.g, k.h + (.4, 0, 0), (.44, 1.0), ([.44, .56, .80, 1.0], [2.0, 3.2, 2.4, 1.6]), "toile", "rose", 7, 1.3, (), 18, 48, .5, .7, (1, 0), dos=True, seed=5, nv=16, far=20))
        k.membre(gaine(k.vj, k.L, k.g, k.h, (.20, .52), ([.20, .30, .52], [.9, 1.3, 1.5]), "bronze", "laiton", 0, 0, (), 10, 36, .8, 1.2, (1, 1), fil=(.6, .4), nv=8, far=20), "thigh_l")      # emboiture
        for t in (.30, .42):
            for i in range(8):
                p = enroule(k.vj, k.L, k.g, k.h, np.array([[i * TAU / 8 + .2]]), np.array([[t]]), 2.6, 20, 0)[0, 0]
                k.membre(net(H.blob(tuple(p), (.8, .8, .8), "laiton", sub=1), 20), "thigh_l")
        d_, f_, l_ = repere(c, b)
        K = b + A3(.2, -.6, 0)                                                 # genou : tambour, roue dentee, rotule
        k.membre(net(tube([K - (7.6, 0, 0), K + (7.6, 0, 0)], [5.6, 5.6], 16, M["corps"]), 22), "calf_l")
        for s in (1, -1):
            k.membre(net(tube([K + (s * 6.2, 0, 0), K + (s * 8.6, 0, 0)], [6.6, 6.2], 16, M["laiton"]), 22), "calf_l")
            k.membre(net(H.blob(tuple(K + (s * 8.8, 0, 0)), (1.2, 2.6, 2.6), "bronze", sub=2), 20), "calf_l")
            for i in range(10):
                q = i * TAU / 10
                e = A3(0, math.cos(q), math.sin(q))
                k.membre(poutre([K + (s * 7.4, 0, 0) + e * 6.0, K + (s * 7.4, 0, 0) + e * 8.0], [1.15, .8], [1.0], "laiton", (1, 0, 0), 4, 8, 3, 20), "calf_l")
        for x in cabochon(tuple(K + (0, -6.2, .6)), 3.3, 3.6, "lueur", "laiton", (0, -1, .08), 1.5, 12, 1.3):
            k.membre(net(x, 22), "calf_l")
        F2 = chausse(k, "laiton", "corps", 15, pointe_=1.05)
        G = [(0.02, 5.2), (.12, 5.0), (.24, 5.6), (.45, 7.4), (.62, 8.2), (.78, 7.4), (.90, 5.6)]
        k.membre(fourreau(c, b, (.10, .88), ([x for x, _ in G], [y for _, y in G]), "bronze", "laiton", 0, 0, 18, 36, .8, 1.2, (1, 1), nv=14), "calf_l")            # mollet de laiton
        for i in range(5):                                                     # fentes de chaudiere
            t = .36 + i * .085
            P = [c + (b - c) * t + (f_ * math.cos(q) + l_ * math.sin(q)) * (np.interp(t, [x for x, _ in G], [y for _, y in G]) + 1.0) for q in np.linspace(-.55, .55, 7)]
            k.membre(net(tube(P, [.05, .55, .75, .8, .75, .55, .05], 5, M["lueur"]), 0), "calf_l")
        for s in (1, -1):                                                      # verins derriere le mollet
            q = (l_ * s * .78 - f_ * .62)
            k.membre(net(tube([c + (b - c) * .10 + q * 6.0, c + (b - c) * .52 + q * 9.4], [1.0, 1.0], 8, M["tranchant"]), 22), "calf_l")
            k.membre(net(tube([c + (b - c) * .46 + q * 9.2, c + (b - c) * .94 + q * 7.6], [1.9, 1.7], 8, M["corps"]), 22), "calf_l")
            k.membre(net(tube([c + (b - c) * .44 + q * 9.1, c + (b - c) * .50 + q * 9.3], [2.3, 2.3], 8, M["laiton"]), 22), "calf_l")
        k.membre(net(tube([c + (-5.8, 0, 1.0), c + (5.8, 0, 1.0)], [3.0, 3.0], 10, M["corps"]), 22), "foot_l")      # cheville
        for s in (1, -1):
            k.membre(net(tube([c + (s * 5.2, 0, 1.0), c + (s * 6.8, 0, 1.0)], [3.6, 3.2], 10, M["laiton"]), 22), "foot_l")
        for y in (-8.5, -13.0):
            P = [k.vj.onto(F2, [(c[0] + x, y, 20)], (0, 0, 1), .7)[0] for x in (-2.6, 0, 2.6)]
            if max(p[2] for p in P) > 15:                                      # point tombe a cote du pied
                continue
            k.membre(net(tube(spline(P, 7), .7, 5, M["bronze"]), 22), "foot_l")
    o += [to_hand(q, -1) for q in marteau()]
    log("corps")
    return o, T


VA = [("a", 180, 6, 330, (900, 620), (0, -14, 14)), ("b", -125, 38, 330, (900, 620), (0, -14, 14)), ("c", -62, 6, 250, (900, 620), (0, -45, 14)), ("d", -90, 88, 330, (900, 620), (0, -14, 14))]

if __name__ == "__main__":
    if sys.argv[-1].startswith("arme"):
        voir(18, matieres_, marteau, VA)
        log("FINI")
    else:
        principal(globals())
