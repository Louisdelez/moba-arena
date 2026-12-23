"""Outils communs aux champions 65 a 69 (Gwenael, Magda, Sabran, Ulrike, Azhar). Ne contient aucun champion."""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import lot50
from lot50 import *
from h_hagen import cuir_plat, epauliere_, rayon_
from h_basile import tronc, lambeau

brancher(sys.modules[__name__])
_coque = bd._coque
VUES0 = heros4.VUES


def recule(d=1.0, dz=0.0):
    """Eloigne les vues en pied (ramures, cimiers, grands chapeaux)."""
    heros4.VUES = tuple((n, a, e, D * (d if D > 400 else 1), r, (c[0], c[1], c[2] + (dz if D > 400 else 0))) for n, a, e, D, r, c in VUES0)
    bd.VUES = heros4.VUES


# ------------------------------------------------------------------ Motifs
def veines(nom="veines", res=512, n=8, noeuds=((.30, .30), (.78, .74)), seed=2):
    """Fil du bois : lignes qui ondulent et s'ecartent autour des noeuds. Se repete sans couture."""
    y, x, _ = xy(res)
    d = .030 * np.sin(TAU * y) + .016 * np.sin(TAU * 2 * y + 1.3) + .010 * np.sin(TAU * (3 * y + x) + seed)
    A = np.zeros_like(x)
    for cx, cy in noeuds:
        X, Y = (x - cx + .5) % 1 - .5, (y - cy + .5) % 1 - .5
        r = np.hypot(X / .55, Y)
        d = d + np.sign(X) * .055 * np.exp(-(r / .11) ** 2)
        A = np.maximum(A, sstep(.030, .018, np.abs(r - .045)) * .8 + sstep(.026, .010, r))
    s = np.abs(((x + d) * n) % 1 - .5)
    f = .5 + .5 * np.sin(TAU * (y * 2 + np.floor((x + d) * n) * .37))
    A = np.maximum(A, sstep(.36, .48, s) * (.45 + .55 * f))
    return image_motif(nom, A)


def tissage(nom="tissage", res=256, n=16):
    """Toile grossiere : fils croises."""
    y, x, _ = xy(res)
    a, b = np.sin(TAU * n * x) * .5 + .5, np.sin(TAU * n * y) * .5 + .5
    q = (np.floor(x * n * 2) + np.floor(y * n * 2)) % 2
    return image_motif(nom, np.where(q > 0, a, b) ** 2 * .8)


def matelas(nom="matelas", res=512, n=3):
    """Piqures en losange et leur creux."""
    y, x, _ = xy(res)
    d = np.minimum(np.abs(((x + y) * n) % 1 - .5), np.abs(((x - y) * n) % 1 - .5))
    p = np.sin(TAU * n * 9 * (x + y)) * .5 + .5
    return image_motif(nom, np.maximum(sstep(.10, .0, d) * .55, sstep(.030, .012, d) * (.4 + .6 * (p > .4))))


def dessin(nom, L, res=1024, plein=()):
    """Image unique : L = [([(x, y)...], [largeurs], valeur)] en -1..1 (trait souple), plein = [(polygone, valeur)]."""
    x, y, tr = plan2(res)
    A = np.zeros_like(x)
    for P, v in plein:
        A = np.where(v > 0, np.maximum(A, tr(poly2(x, y, P)) * v), A * (1 - tr(poly2(x, y, P))))
    for P, W, v in L:
        Q = spline(np.array([(a, 0, b) for a, b in P], float), 34)[:, (0, 2)] if len(P) > 2 else np.linspace(P[0], P[1], 8)
        w = np.interp(np.linspace(0, 1, len(Q)), np.linspace(0, 1, len(W)), W)
        d = np.full(x.shape, 9.0)
        for a, b, r0, r1 in zip(Q, Q[1:], w, w[1:]):
            e, t = seg2(x, y, a, b)
            d = np.minimum(d, e - (r0 + (r1 - r0) * t))
        A = np.where(v > 0, np.maximum(A, tr(d) * v), A * (1 - tr(d)))
    return motif(nom, A.astype(np.float32))


# ------------------------------------------------------------------ Pieces
def tresses_(L, z0, z1, R, mats_, tours=2.0, k=.62, ec=.55, n=54, seg=8, seed=1, noue=.08, a0=0.0):
    """Brins de bois tordus autour de l'axe Z : R(t) = rayon du fut. Rend les trajets."""
    g = np.random.default_rng(seed)
    t = np.linspace(0, 1, n)
    z = z0 + (z1 - z0) * t
    r = np.interp(t, *zip(*R))
    out = []
    for i, m in enumerate(mats_):
        a = a0 + i * TAU / len(mats_) + tours * TAU * t
        q = 1 + noue * np.sin(t * 23 + g.uniform(0, 6)) + noue * .7 * np.sin(t * 47 + g.uniform(0, 6))
        P = np.stack([np.cos(a) * r * ec, np.sin(a) * r * ec, z], 1)
        L.append(net(tube(P, r * k * q, seg, M[m]), 30))
        out.append(P)
    return out


def fixe(q):
    """Piece dont la grille est deja au juste nombre de triangles : on n'y touche plus."""
    q["fixe"] = 1
    return q


def lance65(i, cuit, g=None, bout=None):
    """Comme heros4.lance, mais les pieces fixe() gardent leur grille. bout(o, T) : assemblage particulier."""
    o, T = g["champion%d" % i]()
    n = {}
    for q in o:
        nt = len(q.data.loops) - 2 * len(q.data.polygons)
        if nt > 700 and not q.get("fixe"):
            apply_mod(q, "DECIMATE", ratio=max(.5, 700 / nt) if nt < 2500 else .55)
    for q in o + T:
        m = q.data.materials[0].name
        n[m] = n.get(m, 0) + len(q.data.loops) - 2 * len(q.data.polygons)
    log("lourd", sorted(((b, a) for a, b in n.items()), reverse=True)[:9])
    log("pieces", len(o) + len(T), "triangles", sum(n.values()))
    bilan(o + T, 14)
    if not cuit:
        croquis(str(i))
    elif bout:
        bout(o, T)
    else:
        bd.habille(bd.assemble4(o, i, RES, T))
        bd.montre(i)


heros4.lance = lance65


def ecaille(f, mat, trim, dehors, nu=4, nv=5, n=9, m=9, ep=.7, bord=.6, t=None, wave=0.0, dos=True, cotes=(0, 1, 1, 1), angle=26, **kw):
    """Petite lame de forme libre f(u, v), a peu de triangles."""
    q = coque(grille(f, n, m), mat, trim, dehors, ep, bord, .24, .16, -.4 if not dos else 0, nu, nv, False, cotes if trim else (0, 0, 0, 0), dos, simple=True, angle=angle, **kw)
    return q if t is None else tag(q, t, wave) if callable(wave) or wave else tag(q, t)


def incline(L, axe):
    """Penche une arme dans la main : l'axe Z passe sur axe (la main reste a l'origine)."""
    a, z = unit(axe), A3(0, 0, 1)
    w = np.cross(z, a)
    c, K = float(z @ a), np.array([[0, -w[2], w[1]], [w[2], 0, -w[0]], [-w[1], w[0], 0]])
    R = np.eye(3) + K + K @ K / (1 + c)
    for q in L:
        setV(q, getV(q) @ R.T)
    return L


def bilan(o, n=22):
    """Les pieces les plus lourdes, pour tenir le budget."""
    from skin_tags import TAGS
    L = sorted(((len(q.data.loops) - 2 * len(q.data.polygons), q.name.split(".")[0], q.data.materials[0].name, TAGS[int(get_col(q, "skin")[0][0])] if "skin" in q.data.color_attributes else "?") for q in o), reverse=True)
    log("bilan", sum(q[0] for q in L), " ".join("%d:%s/%s/%s" % q for q in L[:n]))
    S = {}
    for q in L:
        S[q[1] + "/" + q[2]] = S.get(q[1] + "/" + q[2], 0) + q[0]
    log("familles", sorted(((b, a) for a, b in S.items()), reverse=True)[:n])


def feuille65(c, d, n, l, mat="feuille", nerv="or_", ep=.45):
    """Feuille de chene legere : limbe lobe d'une seule face epaisse, nervure."""
    c, d, n = np.asarray(c, float), unit(d), unit(n)
    n = unit(n - d * (n @ d))
    e = np.cross(d, n)
    U, W = np.meshgrid(np.linspace(-1, 1, 5), np.linspace(0, 1, 11))
    lob = np.interp(W, [0, .1, .2, .3, .42, .52, .65, .75, .86, 1], [.05, .20, .13, .34, .20, .43, .24, .36, .22, .02])
    G = c + d * (W * l)[..., None] + e * (U * lob * l)[..., None] + n * ((-.10 * U ** 2 - .12 * W ** 2) * l)[..., None]
    return [coque(G, mat, None, tuple(c - n * 20), ep, .2, .1, .08, -.1, 4, 10, False, (0, 0, 0, 0), False, angle=26, simple=True), net(tube([c - d * l * .20, c + d * l * .4 + n * (.35 - .02 * l + ep), c + d * l * .93 - n * (.10 * l - ep)], [.34, .32, .08], 5, M[nerv]), 24)]


def oeil65(c, n, r=1.9, iris="iris", pup=.30, fente=1.0, paup=(20, -26, 9, (.05, .03, .02)), ri=.68):
    """Oeil de bete dont les paupieres couvrent vraiment l'iris : iris affleurant au globe, paupieres par-dessus."""
    c, n = np.asarray(c, float), unit(n)
    s = unit(np.cross((0, 0, 1), n))
    h0 = math.sqrt(1 - ri * ri)
    L = [net(H.blob(tuple(c), (r, r, r), "noir", sub=3), 0)]
    L += cabochon(c + n * r * (h0 - .02), r * ri, r * ri, iris, None, n, r * (1.02 - h0), 20)
    L += cabochon(c + n * r * .985, r * pup * fente, r * pup / max(fente, .3) ** .5 * 1.05, "noir", None, n, r * .05, 14)
    L += cabochon(c + n * r * 1.02 + (0, 0, r * .20) - s * r * .24, r * .13, r * .13, "eclat", None, n, r * .04, 8)
    hi, lo, pente, col = paup
    h, k = np.cross(n, s), 1 if c[0] > 0 else -1
    for z0, z1, p in ((82, hi, -pente), (-82, lo, pente * .25)):
        az, w = np.meshgrid(np.radians(np.linspace(-100, 100, 17)), np.linspace(0, 1, 7))
        el = np.radians(z0 + (z1 + p * np.sin(az) * k - z0) * w)
        G = c + ((n * np.cos(az)[..., None] + s * np.sin(az)[..., None]) * np.cos(el)[..., None] + h * np.sin(el)[..., None]) * r * (1.12 + .09 * (w[..., None] > .9))
        q = coque(G, "crin", None, tuple(c), r * .10, r * .10, .05, .05, 0, 16, 6, False, (0, 0, 0, 0), True, angle=30)
        set_col(q, "peint", np.tile((*col, 0), (len(q.data.vertices), 1)).astype(np.float32))
        L.append(q)
    return L


def coupe_z(q, z):
    """Coupe nette d'une piece a la hauteur z : tout ce qui depasse au-dessus s'en va."""
    import bmesh
    b = bmesh.new()
    b.from_mesh(q.data)
    bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=(0, 0, z), plane_no=(0, 0, 1), clear_outer=True)
    b.to_mesh(q.data)
    b.free()
    return q


def coupe_plan(q, co, no, r=.5, mat="or_", garde=None, t="auto"):
    """Coupe nette par un plan (la partie du cote de no s'en va) et ourlet pose sur la coupe. Rend l'ourlet."""
    import bmesh
    co, no = np.asarray(co, float), unit(np.asarray(no, float))
    b = bmesh.new()
    b.from_mesh(q.data)
    bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=co, plane_no=no, clear_outer=True)
    b.to_mesh(q.data)
    b.free()
    V = getV(q)
    P = V[np.abs((V - co) @ no) < .02]
    if garde is not None:
        P = P[garde(P)]
    u = unit(np.cross(no, (0, 0, 1)))
    w = np.cross(u, no)
    c = P.mean(0)
    a = np.arctan2((P - c) @ w, (P - c) @ u)
    B = np.linspace(-PI, PI, 41)
    X = [P[(a >= B[i]) & (a < B[i + 1])].mean(0) for i in range(40) if ((a >= B[i]) & (a < B[i + 1])).any()]
    X = np.array(X)
    for _ in range(2):
        X = (np.roll(X, 1, 0) + 2 * X + np.roll(X, -1, 0)) / 4
    X = X + unit(X - c) * .45
    return tag(net(tube(np.concatenate([X, X[:1]]), r, 6, M[mat]), 28), t)


def colle(q, a, b, th, t, w, h, mat, trim, fil="fil", n=5, m=5, ep=.35):
    """Piece d'etoffe cousue qui epouse vraiment le tissu q (rayons lances vers l'axe a-b). th : 0 devant, pi derriere. Rend piece et points de couture."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    B = BVHTree.FromPolygons([tuple(p) for p in getV(q)], [tuple(p.vertices) for p in q.data.polygons])
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = unit(b - a)
    f = unit(A3(0, -1, 0) - d * (d @ A3(0, -1, 0)))
    l = np.cross(f, d)
    l = l * (1 if l[0] > 0 else -1)

    def P(x, z, e):
        an = th + x / 13.0
        o = a + (b - a) * t + d * z
        r = f * math.cos(an) + l * math.sin(an)
        c = B.ray_cast(Vector(o + r * 40), Vector(-r))[0]
        return (np.array(c) if c is not None else o + r * 13) + r * e
    G = np.array([[P((u - .5) * w + .5 * math.sin(v * 5), (.5 - v) * h + .4 * math.sin(u * 6), .30) for u in np.linspace(0, 1, m + 2)] for v in np.linspace(0, 1, n + 2)])
    L = [coque(G, mat, trim, tuple(a + (b - a) * t), ep, .55, .2, .12, -.4, m, n, False, (1, 1, 1, 1), angle=30)]
    for k_ in range(18):                                                           # gros points faits a la main
        u = k_ / 18 * 4
        s, v = int(u), u % 1
        x, z = ((v - .5, .5), (.5, .5 - v), (.5 - v, -.5), (-.5, v - .5))[s]
        i_, o_ = P(x * w * .88, z * h * .88, .95), P(x * w * 1.13, z * h * 1.13, .30)
        L.append(net(tube([i_, (i_ + o_) / 2 + unit(i_ - a - d * ((i_ - a) @ d)) * .35, o_], .24, 4, M[fil]), 26))
    return L


def clochette(c, r=2.0, mat="or_", d=(0, 0, -1)):
    """Petite cloche ouverte et son battant."""
    c, d = np.asarray(c, float), unit(d)
    q = lathe([(.18 * r, 1.05 * r), (.52 * r, .95 * r), (.72 * r, .35 * r), (.80 * r, -.35 * r), (1.12 * r, -.85 * r), (1.02 * r, -1.0 * r), (.60 * r, -.55 * r), (.05, -.2 * r)], 12, M[mat], "cloche")
    u = unit(np.cross(d, (.2, 1, .1)))
    R = np.stack([u, np.cross(-d, u), -d], 1)
    setV(q, getV(q) @ R.T + c)
    bpy_normales(q)
    return [net(q, 26), anneau_(c - d * r * 1.25, u, d, r * .30, r * .10, mat, 9, 4), net(H.blob(tuple(c + d * r * .95), (r * .30,) * 3, "noir", sub=1), 0)]


def poils_membre(v, D, a, b, T, par, rg, L, w, c, bout, seed=1, off=.1, couche=.35, garde=None, lisse=.6, tombe=(0, 0, -.25)):
    """Poil couche vers a, seme sur la surface vraie d'un membre ou du tronc."""
    g = np.random.default_rng(seed)
    a, b, c, bout = (np.asarray(q, float) for q in (a, b, c, bout))
    d = unit(b - a)
    TH = (np.arange(par)[None] + .5 * (np.arange(rg)[:, None] % 2) + g.uniform(-.3, .3, (rg, par))) * TAU / par
    t = np.linspace(T[0], T[1], rg)[:, None] + g.uniform(-.35, .35, (rg, par)) * (T[1] - T[0]) / max(1, rg - 1)
    P = enroule(v, D, a, b, TH, t, off, 30, 0)
    A = a + (b - a) * t[..., None]
    K = []
    for i in range(rg):
        for j_ in range(par):
            p = P[i, j_]
            if garde and not garde(p):
                continue
            n = unit(p - A[i, j_])
            l = L * g.uniform(.72, 1.28)
            e = unit(-d + np.asarray(tombe, float) + g.normal(0, .12, 3))
            cc = c * g.uniform(.72, 1.25)
            K.append(([p - e * l * .12 - n * .15, p + e * l * .30 + n * l * .16 * couche * 2, p + e * l * .68 + n * l * .20 * couche * 2, p + e * l + n * l * .10 * couche * 2], w * g.uniform(.75, 1.25), cc, cc + (bout - cc) * g.uniform(.35, 1), n))
    return poils(K)
