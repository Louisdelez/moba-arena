"""Le vecu des personnages : ce qui casse la symetrie et raconte d'ou ils viennent.

Appele apres la construction de chaque champion ou sbire : pieces cassees ou retirees, coups dans le metal, trophees,
bandages, fleches plantees, objets pendus. Meme repere que champion.py : avant = -Y, gauche du personnage = +X.
"""
import math
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np
import heroes as H
import champions as C5
from champion import *
from heroes import cloth, tdm

PI = math.pi
tube, meche, cristal = C5.tube, C5.meche, C5.cristal


def matieres():
    mk("lin", (.260, .220, .165), .92, lo=.35, hi=1.7, streak=(1, 1, .25), edge=.8, bump=.4, bump_scale=1.4)
    mk("papier", (.420, .345, .220), .85, lo=.5, hi=1.4, streak=(1, 1, .4), edge=.6, bump=.2)
    mk("plume_v", (.060, .062, .078), .7, lo=.35, hi=2.4, streak=(1, 1, .2), edge=1.0, genre=None)
    mk("rouille", (.105, .060, .040), .75, .5, lo=.35, hi=2.2, edge=1.6)
    mk("os_v", (.330, .275, .195), .65, lo=.30, hi=1.6, edge=1.2, cavity=.95, ao=6)
    mk("cire", (.110, .014, .014), .4, lo=.5, hi=2.0, edge=1.0, genre=None)
    M["pelage"] = C5.crin("pelage")


def materiau(q):
    return q.data.materials[0] if q.data.materials else None


def trouve(o, nom, mat):
    return [q for q in o if "skin" in q.data.color_attributes and materiau(q) == M[mat] and abs(float(get_col(q, "skin")[0, 0]) - H.ID[nom]) < .002]


def retire(o, L):
    for q in L:
        o.remove(q)
        bpy.data.objects.remove(q)


def colle(o, c, noms=None):
    """Point de la surface le plus proche de c, et sa normale."""
    best = None
    c = np.asarray(c, float)
    for q in o:
        if len(q.data.vertices) < 150 or (noms and abs(min(abs(float(get_col(q, "skin")[0, 0]) - H.ID[n]) for n in noms)) > .002):
            continue
        P = getV(q)
        d = ((P - c) ** 2).sum(1)
        k = int(d.argmin())
        if best is None or d[k] < best[0]:
            best = (float(d[k]), P[k].astype(float), getN(q)[k].astype(float))
    return best[1], best[2]


def cabosse(o, seed, n=26, mats_=("steel", "dsteel", "gold", "silver")):
    """Coups recus : creux ronds pousses dans les plaques, tous differents."""
    g = np.random.default_rng(seed)
    L = [q for q in o if materiau(q) in [M[m] for m in mats_ if m in M] and len(q.data.vertices) > 700]
    if not L:
        return
    for _ in range(n):
        q = L[g.integers(len(L))]
        P, N = getV(q), getN(q)
        k = g.integers(len(P))
        r = g.uniform(1.8, 4.2)
        d = np.linalg.norm(P - P[k], axis=1) / r
        w = np.clip(1 - d ** 2, 0, 1) ** 2 * (N @ N[k] > .2)
        setV(q, P - N[k] * (w * r * g.uniform(.16, .30))[:, None])


def griffe(o, pts, t, r=.55, noms=None):
    """Entaille profonde : sillon noir et bourrelets de metal repousse."""
    A = [colle(o, p, noms) for p in spline([tuple(p) for p in pts], 13)]
    P, N = np.array([a[0] for a in A]), np.array([a[1] for a in A])
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None] + 1e-6
    S = np.cross(T, N)
    w = np.sin(np.linspace(.12, PI - .05, 13)) ** .7
    out = [tag(tube(P + N * .02, r * w + .03, 6, M["void"]), t)]
    for s in (1, -1):
        out.append(tag(tube(P + S * (s * r * 1.05 * w)[:, None] + N * .10, r * .42 * w + .03, 5, M["steel"]), t))
    return out


def fleche(p, d, t, L=26, plume="crim", casse=False):
    """Fleche plantee : p sur la surface, d vers l'exterieur."""
    p, d = np.asarray(p, float), np.asarray(d, float)
    d = d / np.linalg.norm(d)
    L = L * (.45 if casse else 1)
    o = [tube([p - d * 2, p + d * L * .5, p + d * L], [.42, .40, .38 if not casse else .1], 6, M["wood"])]
    if not casse:
        u = np.cross(d, (0, 0, 1))
        u /= np.linalg.norm(u) + 1e-6
        w = np.cross(d, u)
        for k in range(3):
            a = k * 2 * PI / 3
            e = u * math.cos(a) + w * math.sin(a)
            q = mesh("plume", [tuple(p + d * (L - 9)), tuple(p + d * (L - 7.5) + e * 2.3), tuple(p + d * (L - .5) + e * 2.5), tuple(p + d * (L - 1.4))], [(0, 1, 2, 3)], M[plume], False)
            apply_mod(q, "SOLIDIFY", thickness=.22, offset=0)
            o.append(q)
    return [tag(q, t) for q in o]


def chainette(P, t, r=.62, mat="dsteel", wave=0.0):
    P = np.asarray(P, float)
    D = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    n = max(3, int(D[-1] / (r * 2.3)))
    o = []
    for i in range(n):
        s = (i + .5) / n * D[-1]
        p = np.array([np.interp(s, D, P[:, k]) for k in range(3)])
        q = np.array([np.interp(min(s + .3, D[-1]), D, P[:, k]) for k in range(3)]) - np.array([np.interp(max(s - .3, 0), D, P[:, k]) for k in range(3)])
        q /= np.linalg.norm(q) + 1e-6
        u = np.cross(q, (0, .3, 1) if abs(q[2]) < .85 else (1, .2, 0))
        u /= np.linalg.norm(u)
        e = u if i % 2 else np.cross(q, u)
        a = np.linspace(0, 2 * PI, 9)
        o.append(tag(tube([p + q * math.cos(z) * r * 1.7 + e * math.sin(z) * r for z in a], [r * .34] * 9, 5, M[mat]), t, wave))
    return o


def bande(o, a, b, r, t, mat="lin", tours=5, pan=None, seed=0):
    """Bandage enroule autour d'un membre de a vers b, avec un bout qui pend."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    u = np.cross(d, (0, 1, 0))
    u /= np.linalg.norm(u)
    w = np.cross(d, u)
    q = np.linspace(0, tours * 2 * PI, tours * 18)
    g = np.random.default_rng(seed)
    f = np.linspace(0, 1, len(q))
    R = np.interp(f, np.linspace(0, 1, 6), r * g.uniform(.96, 1.08, 6))
    C = a + (b - a) * f[:, None] + d * (np.sin(q * .5 + seed) * .5)[:, None]
    P = C + u * (np.cos(q) * R)[:, None] + w * (np.sin(q) * R)[:, None]
    h = np.linalg.norm(b - a) / tours * .62
    G = np.stack([P - d * h, P + (P - C) * .05, P + d * h], 0)
    out = [tag(cloth(G, mat, None, thick=.6), t)]
    if pan:
        p = P[-1]
        n = 12
        G = np.array([[p + np.array(pan) * i / (n - 1) + np.array((math.sin(i * .8 + seed) * .8 * i / n, math.cos(i * .7) * .7 * i / n, 0)) + d * k * 1.5 + np.array((k * 1.4, 0, 0)) for k in (-1, 0, 1)] for i in range(n)])
        out.append(tag(cloth(G, mat, None, thick=.45), t, .35))
    o += out


def brins(P, W, C, S, mat="pelage"):
    """Poils et cheveux fins, tous dans un seul maillage. P (N,n,3) chemins, W (N) rayons, C (N,n,4) couleurs, S (N,n,4) etiquettes."""
    P = np.asarray(P, float)
    N, n = P.shape[:2]
    T = np.gradient(P, axis=1)
    T /= np.linalg.norm(T, axis=2)[..., None] + 1e-6
    r = np.random.default_rng(N)
    O = r.normal(0, 1, (N, 1, 3)) * np.ones((1, n, 1))
    O -= T * (O * T).sum(2)[..., None]
    O /= np.linalg.norm(O, axis=2)[..., None] + 1e-6
    B_ = np.cross(T, O)
    R = np.asarray(W)[:, None] * np.interp(np.linspace(0, 1, n), [0, .2, .55, .85, 1], [.7, 1, .85, .45, .04])[None]
    a = np.array([0, 2.094, 4.189])
    V = (P[:, :, None] + R[..., None, None] * (O[:, :, None] * np.cos(a)[None, None, :, None] + B_[:, :, None] * np.sin(a)[None, None, :, None])).reshape(-1, 3)
    i, k, q = np.meshgrid(np.arange(N), np.arange(n - 1), np.arange(3), indexing="ij")
    b = ((i * n + k) * 3).ravel()
    q = q.ravel()
    F = np.stack([b + q, b + (q + 1) % 3, b + 3 + (q + 1) % 3, b + 3 + q], 1)
    o = mesh("brins", [tuple(v) for v in V], [tuple(int(z) for z in f) for f in F], M[mat])
    C = np.repeat(np.asarray(C, np.float32)[:, :, None], 3, 2).copy()
    C[..., :3] *= np.array([1.25, .85, .60], np.float32)[None, None, :, None]
    set_col(o, "peint", np.clip(C, 0, 1).reshape(-1, 4))
    set_col(o, "skin", np.repeat(np.asarray(S, np.float32)[:, :, None], 3, 2).reshape(-1, 4))
    return o


def fines(o, T, seed=3, par=5):
    """Meches fines posees sur chaque grosse meche : elles debordent, se separent et cassent l'aspect lisse des coiffures."""
    g = np.random.default_rng(seed)
    P, W, C, S = [], [], [], []
    for q in list(o) + list(T):
        nv = len(q.data.vertices)
        if not q.name.startswith("meche") or nv % 9 or nv < 63 or materiau(q) not in [M[m] for m in ("crin", "crin_b") if m in M]:
            continue
        n = nv // 9
        V, c = getV(q).reshape(n, 9, 3).astype(float), get_col(q, "peint").reshape(n, 9, 4)
        s = get_col(q, "skin").reshape(n, 9, 4)[:, 0]
        ax, L, H_ = V.mean(1), V[:, 6] - V[:, 0], V[:, 4] - V[:, 7]
        w = float(np.linalg.norm(L, axis=1).max())
        k = np.linspace(0, n - 1, 13)
        f = lambda A: np.stack([np.interp(k, np.arange(n), A[:, z]) for z in range(A.shape[1])], 1)
        ax, L, H_, c, s = f(ax), f(L), f(H_), f(c.mean(1)), s[np.round(k).astype(int)]
        t = np.linspace(0, 1, 13)[:, None]
        long = np.linalg.norm(np.diff(ax, axis=0), axis=1).sum()
        for _ in range(par):
            u, e = g.uniform(-.52, .52), g.uniform(-1, 1)
            p = ax + L * u + H_ * g.uniform(.45, .85) + L.mean(0) * (e * .30 * t ** 2) + H_.mean(0) * (g.uniform(0, .7) * t ** 1.5)
            p += np.sin(t * g.uniform(3, 8) + g.uniform(0, 6)) * L.mean(0) * .07
            p[-1] += (ax[-1] - ax[-2]) * g.uniform(.1, .9)
            P.append(p), W.append(max(.10, w * g.uniform(.055, .10)))
            v = c * 1.0
            v[:, :3] *= g.uniform(.55, 1.9)
            C.append(v), S.append(s)
    if P:
        o.append(brins(P, W, C, S, "crin"))
    P, W, C, S = [], [], [], []                              # petits cheveux et poils de barbe sur les masses lisses
    for q in list(o) + list(T):
        if materiau(q) not in [M[m] for m in ("crin", "hairb") if m in M] or q.name.startswith(("meche", "brins")) or len(q.data.vertices) < 400:
            continue
        V, N, s = getV(q).astype(float), getN(q).astype(float), get_col(q, "skin")
        c = get_col(q, "peint")[:, :3] if "peint" in q.data.color_attributes else np.tile((.115, .058, .031), (len(V), 1))
        k = np.linspace(0, 1, 13)[:, None]
        for i in g.integers(0, len(V), 1500 if materiau(q) == M.get("hairb") else 620):
            x, y, z_ = V[i] - EYE
            if (-1.2 < z_ < 4.6 and y < 2.5) or (-8.2 < z_ <= -1.2 and abs(x) < 3.6):      # ni les sourcils, ni la bouche
                continue
            d = np.array((V[i, 0] * .02, 1, .10)) if V[i, 2] > EYE[2] - 1 else np.array((0, -.25, -1.0))
            d = d + g.normal(0, .16, 3)
            d -= N[i] * (d @ N[i])
            z = np.linalg.norm(d)
            if z < .25:
                continue
            l = g.uniform(1.6, 3.4) if V[i, 2] > EYE[2] - 1 else g.uniform(1.0, 2.0)
            front = z_ > 4.6 and y < 3                       # ligne des cheveux : meches qui se soulevent
            P.append(V[i] - N[i] * .15 + d / z * (l * (1.35 if front else 1) * k) + N[i] * (l * ((.42 if front else .16) * k - (.26 if front else .10) * k ** 2)))
            W.append(g.uniform(.10, .19) if front else g.uniform(.07, .13))
            C.append(np.concatenate([np.tile(np.clip(c[i], .02, 1) * g.uniform(.6, 2.3), (13, 1)), 0 * k], 1))
            S.append(np.tile(s[i], (13, 1)))
    if P:
        P = np.array(P)[:, ::3]
        o.append(brins(P, W, np.array(C)[:, ::3], np.array(S)[:, ::3], "crin"))


def fourrure(o, noms, centre, R, seed, n=70, L=9.0, c=(.075, .055, .046), bout=(.23, .185, .145), t=None, bas=(0, 0, -1)):
    """Pelisse : meches epaisses plantees sur la surface, couchees vers le bas."""
    g = np.random.default_rng(seed)
    P, N = [], []
    for q in o:
        if any(abs(float(get_col(q, "skin")[0, 0]) - H.ID[k]) < .002 for k in noms) and len(q.data.vertices) > 150:
            P.append(getV(q)), N.append(getN(q))
    P, N = np.concatenate(P), np.concatenate(N)
    k = (np.linalg.norm((P - np.asarray(centre)) / np.asarray(R), axis=1) < 1) & (N @ (np.asarray(P.mean(0)) * 0 + (0, 0, 1)) > -.35)
    P, N = P[k], N[k]
    out, pris, BR = [], [], []
    for _ in range(n * 12):
        if len(pris) >= n or not len(P):
            break
        i = g.integers(len(P))
        if pris and min(np.linalg.norm(P[i] - q) for q in pris) < R[0] * .15:
            continue
        pris.append(P[i])
        p, m = P[i].astype(float), N[i].astype(float)
        d = np.asarray(bas, float) + g.normal(0, .28, 3)
        d -= m * (d @ m) * .8
        d /= np.linalg.norm(d) + 1e-6
        l = L * g.uniform(.65, 1.25)
        X = np.array([p + m * .6 - d * l * .2, p + m * (l * .20) + d * l * .30, p + m * (l * .16) + d * l * .72, p + m * (l * .02) + d * l])
        out.append(tag(meche(X, l * .13, np.array(c) * g.uniform(.45, .85), "pelage", 6, bout=np.array(bout) * g.uniform(.35, .6), axe=tuple(p - m * 9)), t or noms[0]))
        s = np.cross(d, m)
        k = np.linspace(0, 1, 6)[:, None]
        for _ in range(15):                                  # chaque touffe est un paquet de poils qui divergent
            u, h, z = g.normal(0, .15), g.uniform(-.02, .16), g.uniform(.7, 1.28)
            q = spline(X, 6) - p
            q = p + q * z + s * (l * (u * (1 - .5 * k) + g.normal(0, .10) * k ** 2)) + m * (l * (h + g.uniform(-.08, .16) * k ** 1.5) + .035 * np.sin(k * g.uniform(3, 7) + g.uniform(0, 6)))
            BR.append((q, l * g.uniform(.013, .027), np.array(c) * g.uniform(.6, 1.6), np.array(bout) * g.uniform(.6, 1.7)))
    if BR:
        k = np.linspace(0, 1, 6)[:, None]
        C = [np.concatenate([a + (b - a) * np.clip(k * 1.3 - .2, 0, 1), 0 * k], 1) for _, _, a, b in BR]
        s = get_col(out[0], "skin")[0]
        o.append(brins([b[0] for b in BR], [b[1] for b in BR], C, np.tile(s, (len(BR), 6, 1))))
    o += out


def crane_(o, c, s, r, t, bete=True):
    import histoires as Hi
    sauve = M.get("bone")
    M["bone"] = M["os_v"]
    q = Hi.crane((0, 0, 0), 1.0, (0, 0, 0), bete)
    M["bone"] = sauve
    if len(q.data.polygons) > 1400:
        apply_mod(q, "DECIMATE", ratio=1400 / len(q.data.polygons))
    o.append(tag(place(q, c, r, s), t))


def fiole(o, c, mat, t, s=1.0, rz=0, wave=.10):
    L = [lathe([(.01, -3.6), (1.7, -3.4), (2.2, -1.8), (1.9, 0), (.8, 1.3), (.75, 2.4), (1.05, 2.6), (.01, 2.6)], 12, M[mat]), lathe([(.01, 2.2), (.8, 2.2), (.9, 3.6), (.01, 3.7)], 8, M["wood"]), tube([(math.cos(a) * 1.0, math.sin(a) * 1.0, 1.5) for a in np.linspace(0, 2 * PI, 11)], [.32] * 11, 5, M["dleather"])]
    o += [tag(place(q, c, (6, -5, rz), s), t, wave) for q in L]


def parchemin(o, c, t, L=13, w=2.6, seed=0, rz=0):
    n = 14
    G = np.array([[(x * w, -.5 - 1.5 * math.sin(i / n * 5 + seed) * i / n, -L * i / (n - 1) + (math.sin(x * 9 + seed) * .7 if i == n - 1 else 0)) for x in (-1, -.5, 0, .5, 1)] for i in range(n)])
    q = [cloth(G, "papier", None, thick=.3), H.blob((0, -1.0, .2), (2.1, .8, 2.1), "cire", sub=2), H.blob((.4, -1.6, .1), (1.0, .5, 1.0), "cire", sub=2)]
    for i in range(5):
        q.append(tube([(-w * .7, -1.1 - 1.5 * math.sin((3 + i * 2) / n * 5 + seed) * (3 + i * 2) / n, -L * (3 + i * 2) / n), (w * (.2 + .5 * ((i * 7 + seed) % 3) / 2), -1.1 - 1.5 * math.sin((3 + i * 2) / n * 5 + seed) * (3 + i * 2) / n, -L * (3 + i * 2) / n)], [.16, .12], 4, M["void"]))
    o += [tag(place(k, c, (0, 0, rz)), t, .22) for k in q]


def penne(pts, w, c, bout, g, axe):
    """Une plume : tige en relief, barbes en biais, dechirures en V de chaque cote."""
    n = 40
    P = spline(np.asarray(pts, float), n)
    t = np.linspace(0, 1, n)
    T = np.gradient(P, axis=0)
    l = np.linalg.norm(np.diff(P, axis=0), axis=1).sum()
    T /= np.linalg.norm(T, axis=1)[:, None] + 1e-6
    O = P - np.asarray(axe)
    O -= T * (O * T).sum(1)[:, None]
    O /= np.linalg.norm(O, axis=1)[:, None] + 1e-6
    S = np.cross(T, O)
    prof = np.array([(-1, 0), (-.5, .3), (-.07, .55), (0, 1.0), (.07, .55), (.5, .3), (1, 0), (.5, -.2), (-.5, -.2)])
    W = np.interp(t, [0, .10, .18, .45, .75, .93, 1], [.05, .06, .60, 1, .95, .62, .05])
    G, D = W * w * g.uniform(.65, 1.0), W * w
    for X in (G, D):
        X *= 1 + .05 * np.sin(np.arange(n) * g.uniform(.5, .9) + g.uniform(0, 6))
        for z in g.integers(9, n - 3, 3):                    # barbes separees : entaille nette, bord remonte ensuite
            X[z] *= g.uniform(.10, .45)
            X[z + 1] *= g.uniform(.6, .85)
    X = np.where(prof[None, :, 0] < 0, G[:, None], D[:, None]) * prof[None, :, 0]
    biais = np.abs(prof[None, :, 0]) ** 1.4 * (l * .13) * W[:, None]
    V = P[:, None] + S[:, None] * X[..., None] + T[:, None] * biais[..., None] + O[:, None] * (prof[None, :, 1] * w * .16 - np.abs(prof[None, :, 0]) ** 2 * w * .12)[..., None]
    m = 9
    F = [(i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k) for i in range(n - 1) for k in range(m)]
    V = V.reshape(-1, 3)
    a, b, d = V[F[2 * m + 2][0]], V[F[2 * m + 2][1]], V[F[2 * m + 2][3]]
    if np.dot(np.cross(b - a, d - a), O[2]) < 0:
        F = [q[::-1] for q in F]
    o = mesh("penne", [tuple(v) for v in V], F, M["pelage"])
    c, bout = np.asarray(c, float), np.asarray(bout, float)
    C = c + (bout - c) * (sstep(.62, .98, t) * .8)[:, None]
    C = C[:, None] * np.array([1.5, .95, .7, 3.4, .7, .95, 1.5, .5, .5])[None, :, None] * np.where(np.arange(n) % 2, 1.10, .90)[:, None, None]
    set_col(o, "peint", np.concatenate([np.clip(C, 0, 1), np.zeros((n, m, 1))], 2).reshape(-1, 4).astype(np.float32))
    return o


def plumes(o, c, d, t, n=5, L=14, mat="plume_v", seed=0, ouvre=.5, wave=.05):
    """Eventail de plumes : rachis et barbes ebouriffees."""
    g = np.random.default_rng(seed)
    d = np.asarray(d, float) / np.linalg.norm(d)
    u = np.cross(d, (0, 1, 0))
    u /= np.linalg.norm(u) + 1e-6
    for i in range(n):
        a = (i / max(1, n - 1) - .5) * 2 * ouvre + g.normal() * .08
        e = d * math.cos(a) + u * math.sin(a)
        l = L * g.uniform(.75, 1.15)
        P = [np.asarray(c, float) + e * l * k + np.array((0, 0, -1)) * (l * .22 * k * k) for k in (0, .33, .66, 1)]
        o.append(tag(penne(P, l * g.uniform(.10, .14), np.array((.050, .050, .066)) * g.uniform(.6, 1.7), (.20, .19, .21), g, np.asarray(c, float) - (0, 9, 0)), t, wave))


# ------------------------------------------------------------------ Chacun son histoire
def kaldor(o, T):
    """Le dernier de sa garde : corne droite brisee, trois griffures en travers du plastron, medailles des morts, fleches jamais retirees."""
    for q in trouve(o, "pad_r", "horn"):                     # la corne droite a casse net
        P = getV(q)
        m, k = 16, 25
        if len(P) >= 60 * m:
            c = P[k * m:(k + 1) * m].mean(0)
            g = np.random.default_rng(2)
            P[(k + 1) * m:] = c + g.normal(0, .35, (len(P) - (k + 1) * m, 3))
            P[k * m:(k + 1) * m] += g.normal(0, .55, (m, 3))
            setV(q, P)
    for i, x in enumerate((-4.5, 0, 4.5)):
        o += griffe(o, [(x + 9, -20, 141 - i * 1.4), (x + 2, -22, 131 - i * 1.2), (x - 6, -20, 119 - i)], "chest", .62 - .06 * i, ("chest", "auto", "belly"))
    for c, d, br in (((-24, 2, 158), (-.5, .35, .9), False), ((-29, -6, 153), (-.9, -.2, .55), True), ((19, 12, 146), (.35, .95, .5), False)):
        p, n = colle(o, c)
        o += fleche(p, np.array(d) + n * .4, "pad_r" if c[0] < 0 else "chest", 25, "crim", br)
    bande(o, np.array(j("upperarm", -1)) * .32 + np.array(j("lowerarm", -1)) * .68, np.array(j("upperarm", -1)) * .05 + np.array(j("lowerarm", -1)) * .95, 7.6, "upperarm_r", "crim", 3, (-5, 5, -21), 3)
    fourrure(o, ("pad_l",), (24, 2, 158), (17, 17, 15), 5, 64, 12.5)
    fourrure(o, ("chest",), (12, 9, 152), (17, 12, 9), 6, 40, 12)
    for i in range(5):                                       # medailles des compagnons tombes
        x = -13.5 + i * 2.6
        p, n = colle(o, (x, -20, 97), ("pelvis", "auto"))
        l = 7 + 5 * abs(math.sin(i * 2.1))
        q = p + n * 1.4
        o += chainette([q, q + (0, -.4, -l)], "pelvis", .42, "rouille", .12)
        b = lathe([(.01, 0), (1.9, 0), (1.9, .5), (.01, .5)], 7 if i % 2 else 12, M["rouille" if i % 2 else "gold"], smooth=False)
        o.append(tag(place(b, tuple(q + (0, -.8, -l - 1.8)), (90, 0, i * 25)), "pelvis", .16))
    p, n = colle(o, (15, -14, 96), ("pelvis", "auto"))
    parchemin(o, tuple(p + n * 1.2), "pelvis", 17, 2.7, 2, 40)
    cabosse(o, 1, 46)


def sylve(o, T):
    """La braconniere : crane de bete et plumes sur l'epaule droite, dents en collier, fioles d'herbes, cuisse bandee."""
    p, n = colle(o, (-26, -2, 156), ("pad_r",))
    crane_(o, tuple(p + (-3.5, -3, 2.0)), .66, (22, -14, -52), "pad_r")
    plumes(o, p + (2, 5, 3), (-.35, .55, .95), "pad_r", 7, 21, seed=2, ouvre=.75)
    K = spline([(-10, -8, 147), (-6.5, -14.5, 140.5), (0, -17, 137), (6.5, -14.5, 140.5), (10, -8, 147)], 17)
    K = np.array([colle(o, k, ("chest", "auto"))[0] + colle(o, k, ("chest", "auto"))[1] * .6 for k in K])
    o.append(tag(tube(K, [.32] * len(K), 5, M["dleather"]), "chest"))
    for i in range(1, 16):
        l = 2.4 + 1.9 * math.sin(i * 1.7) ** 2
        o.append(tag(tube([K[i], K[i] + (0, -.7, -l * .5), K[i] + (0, -.2, -l)], [.62, .5, .05], 6, M["os_v"]), "chest"))
    for i, x in enumerate((-7, -3.6, 9.6)):
        p, n = colle(o, (x, -19, 95), ("pelvis", "auto"))
        fiole(o, tuple(p + n * 2.0 + (0, 0, -2.5)), ("leaf", "crim", "leaf")[i] if "crim" in M else "leaf", "pelvis", .95 - .1 * i, i * 30)
    a, b = np.array(j("thigh", 1)), np.array(j("calf", 1))
    bande(o, a * .50 + b * .50 + (0, -1, 0), a * .25 + b * .75 + (0, -1, 0), 9.4, "thigh_l", "lin", 4, (5, -5, -13), 1)
    c, d = np.array(j("calf", -1)), np.array(j("foot", -1))      # couteau dans la botte
    p, n = colle(o, c * .6 + d * .4 + (-7, 0, 6), None)
    k = [tube([(0, 0, 2), (0, 0, 9)], [.95, .85], 8, M["leather"]), tube([(-1.9, 0, 1.6), (1.9, 0, 1.6)], [.6, .6], 6, M["gold"]), tube([(0, 0, 1.6), (0, 0, -6), (0, 0, -13)], [1.2, 1.1, .1], 4, M["steel"], smooth=False), H.blob((0, 0, 9.6), (1.2, 1.2, 1.0), "gold", sub=2)]
    o += [tag(place(q, tuple(p + n * .8 + (0, 0, 4)), (4, 8, 80)), "calf_r") for q in k]
    fourrure(o, ("pad_l",), (24, 2, 154), (15, 15, 11), 9, 46, 9.5, (.090, .050, .026), (.30, .19, .11))
    plumes(o, (9.5, 2, 174), (.75, .6, .25), "head", 3, 17, seed=5, ouvre=.35)
    cabosse(o, 2, 14)


def ignara(o, T):
    """Celle qui a brule son ordre : encensoir de braises, grimoire enchaine, col ebreche, bras fissure de lave."""
    p, n = colle(o, (15, -8, 97), ("pelvis", "auto"))
    p = p + n * 1.5
    o += chainette([p, p + (2.5, -2.5, -13)], "pelvis", .55, "gold", .18)
    c = p + (2.8, -2.8, -19)
    b = [lathe([(.01, -5.2), (2.0, -4.8), (4.3, -2.2), (4.6, 0), (4.2, .8), (.01, .8)], 14, M["gold"]), lathe([(4.2, 1.0), (4.0, 2.4), (2.4, 4.8), (.8, 6.4), (.01, 6.6)], 14, M["gold"]), H.blob((0, 0, .9), (3.7, 3.7, 1.6), "glow", sub=3)]
    for i in range(7):
        a = i * 2 * PI / 7
        b.append(tube([(math.cos(a) * 4.0, math.sin(a) * 4.0, 2.0), (math.cos(a) * 2.6, math.sin(a) * 2.6, 4.4)], [.9, .5], 5, M["fire"]))
    o += [tag(place(q, tuple(c), (8, 10, 0)), "pelvis", .22) for q in b]
    p, n = colle(o, (-15, -9, 97), ("pelvis", "auto"))       # grimoire
    c = p + n * 3.0 + (0, 0, -9)
    k = [block(9.5, 2.0, 12.5, 3, M["dleather"], 7, .6), block(8.6, 3.4, 11.4, 5, M["papier"], 6, .5), block(9.5, 2.0, 12.5, 4, M["dleather"], 7, .6)]
    for q, y in zip(k, (-2.3, 0, 2.3)):
        setV(q, getV(q) + (0, y, -6))
    for x, z in ((-4, -5.4), (4, -5.4), (-4, 5.4), (4, 5.4)):
        k.append(H.blob((x, -3.3, z), (1.5, .6, 1.5), "gold", sub=2))
    k += [tdm((0, -3.6, 0), 1.9, 2.6, "glow", 1.0), tube([(5.2, -2.4, 0), (5.6, 0, 0), (5.2, 2.4, 0)], [.9, .9, .9], 6, M["gold"])]
    o += [tag(place(q, tuple(c), (6, 9, -48)), "pelvis", .10) for q in k]
    o += chainette([p + n, p + n * 3 + (0, 0, -3)], "pelvis", .5, "gold", .05)
    for r_ in ([(-32, -10, 122), (-37, -16, 118), (-40, -18, 112)], [(-37, -16, 118), (-34, -20, 113)], [(-9, -14, 118), (-6, -16, 113), (-8, -17, 107), (-4, -17, 102)], [(-8, -17, 107), (-12, -15, 104)]):
        A = [colle(o, q) for q in r_]                        # la lave affleure
        o.append(tag(tube([a[0] + a[1] * .10 for a in A], [.18] + [.55] * (len(A) - 2) + [.15], 5, M["glow"]), "lowerarm_r" if r_[0][0] < -20 else "belly"))
    for i, (x, y, z, h) in enumerate(((23, 2, 160, 21), (28, 1, 157, 14), (19, 7, 161, 13))):          # flamme de laiton a gauche seulement
        o.append(tag(horn([(x, y, z), (x + 5 + i, y + 2, z + h * .5), (x + 1.5, y + 3, z + h * .85), (x + 6, y + 2, z + h)], 2.3 - .3 * i, .12, "gold", 18, 7), "pad_l"))
        o.append(tag(tube(spline([(x + .4, y - 1.6, z + 2), (x + 4.6 + i, y + .4, z + h * .5), (x + 1.6, y + 1.8, z + h * .82)], 10), np.linspace(.75, .1, 10), 5, M["glow"]), "pad_l"))
    parchemin(o, tuple(colle(o, (6, -18, 97), ("pelvis", "auto"))[0] + (0, -1.6, 0)), "pelvis", 15, 2.3, 5, 14)
    cabosse(o, 3, 16)


def gorn(o, T):
    """La colline qui marche : un arbre a pousse sur son epaule gauche, une epee rouillee est restee dans son dos."""
    retire(o, trouve(o, "pad_l", "teal")[:7])
    import decor as D
    mk("ecorce", (.070, .050, .040), .9, lo=.4, hi=2.4, edge=1.4, bump=.6, bump_scale=.8)
    mk("feuille", (.055, .110, .042), .8, lo=.4, hi=2.2, edge=.8, genre=None)
    mk("chapeau", (.180, .070, .030), .5, lo=.5, hi=2.0, edge=.9)
    g = np.random.default_rng(7)
    p = np.array((36.0, 4, 170))
    L = [([p + (0, 0, -8), p + (3, 1, 6), p + (-1, 3, 18), p + (6, 4, 31), p + (15, 2, 40)], 5.4), ([p + (0, 3, 17), p + (-10, 5, 26), p + (-14, 9, 36)], 3.0), ([p + (4, 4, 28), p + (2, 10, 38), p + (-4, 13, 45)], 2.4), ([p + (9, 3, 34), p + (22, 0, 37), p + (30, -4, 34)], 2.2), ([p + (2, 1, 2), p + (12, -6, -4), p + (15, -10, -16)], 2.8), ([p + (-2, 0, 0), p + (-12, -8, -6), p + (-11, -14, -17)], 2.6), ([p + (0, 3, 0), p + (4, 14, -6), p + (2, 18, -20)], 2.6)]
    bouts = []
    for i, (q, r) in enumerate(L):
        n = 24
        P = np.array(spline([tuple(a) for a in q], n))
        o.append(tag(D.tronc(P, np.linspace(r, r * .30, n), 1.3, 20 + i, M["ecorce"]), "pad_l"))
        if i < 4:
            bouts += [P[-1], P[-6], P[-10]]
    for b in bouts:
        for _ in range(9):
            c = b + g.normal(0, 4.4, 3) + (0, 0, 1.5)
            d = g.normal(0, 1, 3) + (0, 0, .4)
            d /= np.linalg.norm(d)
            o.append(tag(meche([c, c + d * 3.4, c + d * 7 + (0, 0, -1.6)], g.uniform(1.6, 2.6), np.array((.040, .092, .034)) * g.uniform(.6, 1.7), "pelage", 5, larg=(.2, .9, 1, .7, .05), ep=.18, bout=(.18, .19, .06), axe=tuple(c - d * 8 - (0, 0, 9))), "pad_l", .02))
    e = [tube([(0, 0, 0), (0, 0, 40)], [2.6, 2.9], 4, M["rouille"], smooth=False), tube([(-8, 0, 41), (0, 0, 40), (8, 0, 41)], [1.1, 1.5, 1.1], 6, M["rouille"]), tube([(0, 0, 41), (0, 0, 53)], [1.1, 1.0], 8, M["leather"]), H.blob((0, 0, 54.5), (2, 2, 2), "rouille", sub=2)]
    o += [tag(place(q, (-13, 15, 146), (-38, -16, 20)), "chest") for q in e]
    for c, d in (((-30, 12, 165), (-.4, .8, .8)), ((-19, 20, 140), (-.3, 1, .35)), ((-41, 8, 160), (-.8, .5, .5))):
        p, n = colle(o, c)
        o += fleche(p, d, "chest" if c[0] > -25 else "pad_r", 32, "lin", c[0] == -19)
    for i in range(9):                                       # champignons sur le flanc
        p, n = colle(o, (26 + g.normal() * 7, -14 + g.normal() * 3, 150 + g.normal() * 9), ("pad_l", "chest"))
        s = g.uniform(.6, 1.35)
        o += [tag(tube([p, p + n * 2.4 * s, p + n * 3.4 * s + (0, 0, 1.4 * s)], [.7 * s, .6 * s, .6 * s], 6, M["lin"]), "pad_l"), tag(place(lathe([(.01, 1.9), (1.5, 1.5), (2.7, 0), (2.4, -.5), (.01, -.2)], 10, M["chapeau"]), tuple(p + n * 3.4 * s + (0, 0, 1.6 * s)), (g.uniform(-15, 15), g.uniform(-15, 15), 0), s), "pad_l")]
    p, n = colle(o, (17, -14, 97), ("pelvis",))              # lanterne d'un voyageur
    p = p + n * 2
    o += chainette([p, p + (1, -2, -11)], "pelvis", .7, "dsteel", .16)
    c = p + (1, -2, -19)
    k = [H.blob((0, 0, 0), (2.4, 2.4, 3.4), "teal", sub=2), lathe([(.01, 5.5), (3.9, 4.4), (4.2, 3.8), (.01, 3.8)], 6, M["dsteel"], smooth=False), lathe([(.01, -5), (4.1, -5), (3.9, -4), (.01, -4)], 6, M["dsteel"], smooth=False)] + [tube([(math.cos(a) * 3.6, math.sin(a) * 3.6, -4.4), (math.cos(a) * 3.6, math.sin(a) * 3.6, 4.2)], [.42, .42], 5, M["dsteel"]) for a in np.arange(6) * PI / 3]
    o += [tag(place(q, tuple(c), (6, 8, 0)), "pelvis", .2) for q in k]


def vesper(o, T):
    """L'assassin aux visages : masques de ses victimes a la ceinture, bras droit bande, couteaux partout, echarpe qui file."""
    for s, L in (("pad_r", trouve(o, "pad_r", "dsteel") + trouve(o, "pad_r", "silver")),):
        pics = [q for q in L if len(q.data.vertices) < 500 and getV(q)[:, 2].max() > 160]
        retire(o, pics)
    e, h = np.array(j("lowerarm", -1)), np.array(j("hand", -1))
    bande(o, np.array(j("upperarm", -1)) * .4 + e * .6, e * .98 + h * .02, 6.9, "upperarm_r", "lin", 5, (-4, 6, -17), 4)
    for i, (x, rz) in enumerate(((-12.5, -36), (-4.8, -14), (12.0, 36))):          # masques
        p, n = colle(o, (x, -20, 94), ("pelvis", "auto"))
        v = Vol((-5, -5, -6.5), (5, 4, 6.5), .3)
        a = v.new()
        a.add(ell((0, 1.4, 0), (3.6, 3.6, 5.0)))
        a.add(limb([(0, -1.6, 1.2), (0, -2.9, -1.2)], [.6, .8 + .5 * (i == 1)]), .7)
        F = plate(a.D, -.5, .45, np.broadcast_to(np.maximum(v.Y - .8, (v.Z - 2.2) * (1 if i == 2 else -9)), v.n).astype(np.float32), .3)
        for s in (1, -1):
            F = smax(F, -v.full(ell((s * 1.55, -2.0, .9), (.95, 2.4, .55 + .2 * i), rot(0, s * (14 - i * 14), 0))), .15)
        F = smax(F, -v.full(ell((0, -2.4, -2.6), (1.3 - .4 * i, 2.0, .32 + .3 * (i == 1)))), .15)
        q = v.mesh(F.astype(np.float32), M[("os_v", "silver", "gold")[i]], 900)
        o.append(tag(place(q, tuple(p + n * 2.0 + (0, 0, -5 - i * 1.5)), (8, 0, rz), 1.05), "pelvis", .10))
        o += chainette([p + n * 1.0, p + n * 1.8 + (0, 0, -2)], "pelvis", .35, "silver", .03)
    for i in range(5):                                       # couteaux de lancer en travers du torse
        f = i / 4
        p, n = colle(o, (11 - 19 * f, -20, 139 - 21 * f), ("chest", "auto", "belly"))
        k = [tube([(0, 0, 4.6), (0, 0, 0), (0, 0, -6.4)], [.45, 1.15, .06], 4, M["silver"], smooth=False), tube([(0, 0, 4.4), (0, 0, 8.0)], [.5, .45], 6, M["dleather"]), lathe([(.7, 8.0), (1.25, 8.6), (.7, 9.2)], 9, M["silver"], cap=False)]
        o += [tag(place(q, tuple(p + n * 1.5), (0, 38 + f * 6, 0), .95), "chest") for q in k]
    a, b = np.array(j("thigh", 1)), np.array(j("calf", 1))
    for i in range(3):                                       # et sur la cuisse
        p, n = colle(o, a * .5 + b * .5 + (8 - i * 4.5, -9 - i * 1.0, 0), None)
        k = [tube([(0, 0, 4), (0, 0, 0), (0, 0, -8)], [.45, 1.15, .06], 4, M["silver"], smooth=False), tube([(0, 0, 4), (0, 0, 8.6)], [.55, .5], 6, M["dleather"])]
        o += [tag(place(q, tuple(p + n * .9), (4, 6, 40 - i * 40)), "thigh_l") for q in k]
    n_, m_ = 34, 9                                           # echarpe dechiree
    for s, (dx, L, w) in enumerate(((13, 92, 5.4), (24, 66, 4.0))):
        G = np.zeros((n_, m_, 3))
        for i in range(n_):
            t = i / (n_ - 1)
            for k in range(m_):
                u = k / (m_ - 1) * 2 - 1
                G[i, k] = (4 + dx * t + u * w * (1 - .35 * t) * .9 + 3 * math.sin(t * 7 + s), 13 + 27 * t + 2.4 * math.sin(u * 3 + t * 9 + s) - 5 * t * t, 151 - L * t + u * 2.0 + 3 * math.sin(t * 8 + s * 2) - (3.5 * abs(math.sin(k * 2.3 + s)) if i == n_ - 1 else 0))
        o.append(tag(cloth(G, "purple" if "purple" in M else "crim", None, thick=.6), "cape", lambda P: np.clip((151 - P[:, 2]) / 100, 0, 1) ** 1.2))
    for i, x in enumerate((6.5, 9.4)):
        p, n = colle(o, (x, -19, 96), ("pelvis", "auto"))
        fiole(o, tuple(p + n * 2.0 + (0, 0, -2)), "glow", "pelvis", .8, i * 40)
    plumes(o, colle(o, (25, 3, 158), ("pad_l",))[0], (.7, .5, .8), "pad_l", 7, 19, seed=8, ouvre=.8)
    cabosse(o, 5, 22)


def elwen(o, T):
    """La pretresse de la lune fendue : un croissant brise flotte dans son dos, ses eclats tenus par des coutures d'or."""
    mk("lune", (.330, .370, .490), .34, .30, lo=.55, hi=2.0, edge=1.9, cavity=.9, ao=6, bump=.35, genre=None)       # pierre de lune claire, jamais rouillee
    c = np.array((0, 20, 168))
    g = np.random.default_rng(4)
    for a0, a1, dr in ((-42, 40, 0), (52, 96, 2.2), (108, 138, 5.5), (151, 171, 9.5), (-60, -52, 4), (184, 197, 14)):
        a = np.radians(np.linspace(a0, a1, max(5, int((a1 - a0) / 5))) + 58)
        k = np.linspace(-1, 1, len(a))
        w = 5.4 * np.clip(1 - ((np.degrees(a) - 58 - 40) / 175) ** 2, .15, 1)
        R = 30 + dr
        V, F = [], []
        for i, z in enumerate(a):
            e = np.array((math.cos(z), .10 * math.sin(z * 2), math.sin(z)))
            jag = g.uniform(-1.0, 1.0) if i in (0, len(a) - 1) else 0
            for q, y in ((R - w[i] + jag, 0), (R - w[i] * .3, -1.4), (R + w[i] * .55 + jag, 0), (R - w[i] * .3, 1.4)):
                V.append(tuple(c + e * q + (0, y, 0)))
            if i:
                F += [((i - 1) * 4 + q, (i - 1) * 4 + (q + 1) % 4, i * 4 + (q + 1) % 4, i * 4 + q) for q in range(4)]
        F += [(3, 2, 1, 0), tuple(len(V) - 4 + q for q in range(4))]
        q = mesh("lune", V, F, M["lune"], False)
        apply_mod(q, "SUBSURF", subdivision_type="SIMPLE", levels=2, render_levels=2)
        P = getV(q)
        setV(q, P + getN(q) * (fbm(P / 5, 3, 3) * .55)[:, None])
        o.append(tag(q, "chest"))
        for z in (a[0], a[-1]):                              # bords de cassure et fils d'or
            e = np.array((math.cos(z), 0, math.sin(z)))
            o.append(tag(tube([c + e * (R - 4.6), c + e * (R - 1.5) + (0, -1.2, 0), c + e * (R + 2.6)], [.3, .62, .3], 5, M["gold"]), "chest"))
        m = c + np.array((math.cos(a[len(a) // 2]), 0, math.sin(a[len(a) // 2]))) * (R - 1.5) + (0, -1.8, 0)
        o.append(tag(H.blob(tuple(m), (1.3, .7, 1.3), "moon", sub=2), "chest"))
    for z0, z1 in ((40, 52), (96, 108), (138, 151)):         # coutures d'or entre les eclats
        P = [c + np.array((math.cos(math.radians(z + 58)), 0, math.sin(math.radians(z + 58)))) * (30 + (z - 40) * .07 + s) for z, s in ((z0 - 4, 1), ((z0 + z1) / 2, -2.5), (z1 + 4, 1.5))]
        o.append(tag(tube(spline([tuple(p) for p in P], 9), [.26] * 9, 5, M["gold"]), "chest"))
    for r_ in ([(16, -9, 156), (21, -8, 161), (26, -4, 160)], [(21, -8, 161), (22, -10, 154), (26, -9, 150)], [(-12, -15, 126), (-7, -17, 121), (-9, -17, 113), (-4, -18, 107)], [(-7, -17, 121), (-2, -18, 118)]):
        A = [colle(o, q) for q in spline(r_, 9)]              # argent recolle a l'or
        o.append(tag(tube([a[0] + a[1] * .08 for a in A], [.20] + [.42] * 7 + [.15], 5, M["gold"]), "pad_l" if r_[0][0] > 15 else "belly"))
    for i, (x, l) in enumerate(((-13, 11), (-10, 18), (-7, 8), (11.5, 14), (14, 21))):          # astres pendus a la ceinture
        p, n = colle(o, (x, -18, 98), ("pelvis", "auto"))
        q = p + n * 1.6
        o += chainette([q, q + (0, -1.8, -l)], "pelvis", .34, "silver", .20)
        e = q + (0, -2.2, -l - 2)
        if i % 2:
            o.append(tag(C5.croissant(tuple(e), 2.2, .75, "silver", .9, 18), "pelvis", .24))
        else:
            o += [tag(tdm(tuple(e), 1.5, 2.5, "moon", 1.0), "pelvis", .24), tag(tube([e + (-2.4, 0, 0), e, e + (2.4, 0, 0)], [.05, .5, .05], 4, M["gold"], smooth=False), "pelvis", .24)]
    n_, m_ = 30, 15                                          # voile d'un seul cote
    G = np.zeros((n_, m_, 3))
    for i in range(n_):
        t = i / (n_ - 1)
        for k in range(m_):
            u = k / (m_ - 1)
            G[i, k] = (-18 - 13 * t - 9 * u + 2.6 * math.sin(u * 8 + t * 4), 3 + 17 * u + 9 * t + 2.2 * math.cos(u * 7 + t * 5), 151 - 74 * t - 9 * u * (1 - t) - (4 * abs(math.sin(k * 1.9)) if i == n_ - 1 else 0))
    o.append(tag(cloth(G, "night", "silver", (1, 1, 0), thick=.6), "cape", lambda P: np.clip((151 - P[:, 2]) / 90, 0, 1) ** 1.3))
    cabosse(o, 6, 18)


# ------------------------------------------------------------------ Sbires (face a -Y, taille humaine, avant reduction)
def fanion(pied, haut, w, h, seed, mat="cloth", bois="wood", t=None):
    """Fanion d'equipe en lambeaux sur une hampe tordue."""
    g = np.random.default_rng(seed)
    a, b = np.asarray(pied, float), np.asarray(haut, float)
    P = np.array(spline([tuple(a), tuple(a * .6 + b * .4 + g.normal(0, 1.6, 3)), tuple(a * .25 + b * .75 + g.normal(0, 1.6, 3)), tuple(b)], 16))
    o = [tube(P, np.linspace(1.5, 1.0, 16), 7, M[bois]), tube([b, b + (0, 0, 5), b + (0, 0, 13)], [1.9, 1.7, .1], 4, M["iron"], smooth=False)]
    n, m = 20, 13
    G = np.zeros((n, m, 3))
    for i in range(n):
        q = i / (n - 1)
        for k in range(m):
            u = k / (m - 1)
            G[i, k] = b + (u * w * (1 - .12 * q), 2.5 * math.sin(u * 5 + q * 4 + seed) * (.2 + u), -3 - q * h * (1 - .30 * abs(math.sin(k * 1.3 + seed)) * (q > .7)) - 5 * u * u)
    sauve, H.DECHIRE = H.DECHIRE, 1.6
    H.DECHIRE = 1.6
    o.append(cloth(G, mat, None, thick=.6))
    H.DECHIRE = sauve
    return o


def sbire_melee(o):
    """Le conscrit : un seul epaulement, une corne cassee, sa couverture sur le dos, un fanion rapiece."""
    import units as U
    o += fanion((-7, 11, 112), (-13, 17, 214), 34, 46, 3)
    o.append(U.limb([(-17, 13.5, 121), (0, 16.5, 122), (17, 13.5, 121)], [4.6, 5.6, 4.6], "leather", 10, 18, .6))      # couverture roulee
    for x in (-9, 9):
        o.append(tube([(x, 15.5 + 6.2 * math.cos(z), 122 + 6.2 * math.sin(z)) for z in np.linspace(0, 2 * PI, 15)], [.9] * 15, 5, M["robe"]))
    e, s = np.array(J["lowerarm_r"]), np.array(J["upperarm_r"])
    bande(o, s * .7 + e * .3, s * .15 + e * .85, 7.6, "upperarm_r", "robe", 4, (-6, 5, -18), 2)
    crane_(o, (-15, -9, 95), .55, (10, 0, -38), "pelvis", False)
    c = np.array(J["hand_l"]) + (4, -8, 1)                   # fleches dans l'ecu
    for d, p in (((.25, -1, .45), (4, -4, 8)), ((-.2, -1, .15), (-5, -4, -7))):
        o += fleche(c + p, d, "hand_l", 22, "robe")


def sbire_mage(o):
    """Le porte-cire : bougies fondues sur les epaules, grimoire, lanterne pendue au baton."""
    import histoires as Hi
    Hi.Q["wax"], Hi.Q["fire"] = M["bone"], M["eye"]
    for i, (x, y, r, h) in enumerate(((16, 1, 3.0, 17), (21.5, -3, 2.4, 9), (12, 5, 2.2, 11), (19, 6, 2.6, 13), (-15, 2, 2.8, 8), (-20, -1, 2.3, 14))):
        z = max(float(getV(q)[:, 2][(np.abs(getV(q)[:, 0] - x) < 3) & (np.abs(getV(q)[:, 1] - y) < 3)].max(initial=0)) for q in o if 130 < getV(q)[:, 2].mean() < 175)
        o += Hi.bougie((x, y, min(z, 156) - 1.5), r, h, i)
    p = np.array((-13, -23, 170.0))
    o.append(tube(spline([tuple(p), tuple(p + (-9, -3, 7)), tuple(p + (-17, -4, 3))], 9), [1.3] * 9, 6, M["wood"]))
    q = p + (-17, -4, 2)
    o += chainette([q, q + (0, 0, -9)], "hand_r", .7, "iron")
    o += [place(z, tuple(q + (0, 0, -16))) for z in (H.blob((0, 0, 0), (2.6, 2.6, 3.4), "eye", sub=2), lathe([(.01, 6), (4.4, 4.6), (4.6, 3.9), (.01, 3.9)], 6, M["iron"], smooth=False), lathe([(.01, -5), (4.4, -5), (4.2, -4), (.01, -4)], 6, M["iron"], smooth=False), *[tube([(math.cos(a) * 3.8, math.sin(a) * 3.8, -4.4), (math.cos(a) * 3.8, math.sin(a) * 3.8, 4.4)], [.5, .5], 4, M["iron"]) for a in np.arange(6) * PI / 3])]
    for i in range(3):                                       # rouleaux dans le dos
        o.append(tube([(-8 + i * 7, 14, 104 + i * 3), (-5 + i * 6, 15.5, 134 + i * 6)], [2.7, 2.7], 9, M["bone"]))
    bande(o, np.array(J["lowerarm_l"]) * .5 + np.array(J["hand_l"]) * .5, np.array(J["hand_l"]) * .95 + np.array(J["lowerarm_l"]) * .05, 4.9, "lowerarm_l", "bone", 3, (3, -2, -13), 5)


def sbire_canon(o):
    """Machine rafistolee : boucliers cloues en blindage, trophees, sac, planche de secours (face a +X, taille du jeu)."""
    import units as U
    for x, s, r, m in ((-20, 1, 13, "tmetal"), (16, 1, 11, "iron"), (-4, -1, 14, "iron"), (28, -1, 10, "tmetal")):
        q = [lathe([(.01, 2.6), (r * .28, 2.4), (r * .34, 1.2), (r * .92, .4), (r, -.6), (r * .9, -1.0), (.01, -.4)], 18, M[m]), lathe([(r * .88, .9), (r * 1.02, .5), (r * 1.02, -.9), (r * .88, -.7)], 18, M["gold"], cap=False)]
        P = getV(q[0])
        P[:, 2] -= 2.2 * np.exp(-(((P[:, :2] - (r * .4, r * .2)) / (r * .32)) ** 2).sum(1))
        setV(q[0], P)
        o += [place(z, (x, s * 34.5, 45), (-90 * s, 12, 0)) for z in q]
    crane_(o, (50, -13, 42), .95, (10, 0, 100), "pelvis", True)
    o += [U.limb([(-46, 16, 40), (-58, 18, 47), (-52, 20, 57)], [7.5, 9, 3.4], "leather", 10, 14, .9, 2), place(block(74, 8, 3.4, 811, M["wood"], 7, 1.0), (-8, -22, 52), (16, -5, 9))]
    for q in fanion((-44, -20, 36), (-54, -25, 116), 30, 34, 6):
        o.append(q)
    for i in range(4):
        a = -.5 + i * .33
        o.append(tube([(-6 + i * 9, 20, 36), (-6 + i * 9, 24 + 3 * math.sin(a), 55 + i * 2)], [1.4, 1.1], 5, M["wood"]))


def sbire_super(o):
    """Le bourreau : chaines brisees aux poignets, cranes a la ceinture, etendard dans le dos."""
    o += fanion((9, 15, 112), (17, 22, 236), 44, 62, 9)
    for s, n in ((1, 24), (-1, 15)):
        h = np.array(J["hand_l"]) * (s, 1, 1) + (s * 4, 5, 0)
        o += chainette([h, h + (s * 3, 1, -n * .5), h + (s * 2, 3, -n)], "hand_l", 1.35, "iron")
    for i, x in enumerate((-13, -5, 11)):
        crane_(o, (x, -19.5 + abs(x) * .2, 90 - i * 2), .66, (8, 0, x * 2.4), "pelvis", False)
    for c, d in (((-22, -4, 158), (-.6, -.4, .8)), ((15, 14, 146), (.3, 1, .5))):
        o += fleche(c, d, "chest", 30, "robe", c[0] > 0)


def araignee(o):
    """Filandre a survecu a tout : lances plantees dans le dos, banniere d'une armee disparue, chaine rompue, oeil creve, proies pendues."""
    import units as U
    g = np.random.default_rng(3)
    L = [((-62, 28, 196), (.10, .42, .92), 96, 1), ((-104, -34, 186), (-.35, -.55, .80), 78, 0), ((-30, -26, 158), (.35, -.50, .85), 64, 0), ((-140, 14, 176), (-.55, .25, .85), 56, 0)]
    for i, (p, d, l, b) in enumerate(L):
        p, d = np.array(p, float), np.array(d, float) / np.linalg.norm(d)
        o.append(tube([p - d * 16, p + d * l * .5 + g.normal(0, 1.5, 3), p + d * l], [2.3, 2.1, 1.8 if i < 2 else .3], 7, M["wood"]))
        o.append(blob_(p, (7, 7, 4), "flesh"))
        if b:
            n, m = 20, 15
            G = np.zeros((n, m, 3))
            for a in range(n):
                q = a / (n - 1)
                for k in range(m):
                    u = k / (m - 1)
                    G[a, k] = p + d * l * .95 + (-u * 46, 5 * math.sin(u * 6 + q * 3) * (.2 + u), -q * 50 * (1 - .3 * abs(math.sin(k * 1.7)) * (q > .7)) - 9 * u)
            H.DECHIRE = 1.8
            o.append(cloth(G, "banniere", None, thick=1.0))
            H.DECHIRE = 0
    s = np.array((-84, 52, 186.0))                           # epee jusqu'a la garde
    d = np.array((.2, .55, .8))
    d /= np.linalg.norm(d)
    u = np.cross(d, (1, 0, 0))
    u /= np.linalg.norm(u)
    o += [tube([s - d * 5, s + d * 13], [3.4, 3.0], 4, M["iron"], smooth=False), tube([s + d * 13 - u * 13, s + d * 13, s + d * 13 + u * 13], [1.7, 2.4, 1.7], 7, M["gold"]), tube([s + d * 13, s + d * 28], [1.9, 1.7], 8, M["leather"]), blob_(s + d * 30, (3, 3, 3), "gold")]
    q = np.linspace(0, 2 * PI, 40)                           # collier de fer et chaine rompue
    o.append(tube([(50 + 5 * math.cos(a), math.sin(a) * 40, 97 + math.cos(a) * 33) for a in q], [4.4] * 40, 6, M["iron"], smooth=False))
    o += chainette([(52, 38, 88), (56, 56, 66), (40, 70, 38), (22, 76, 16)], "chest", 4.6, "iron") + chainette([(50, -36, 86), (46, -52, 70), (40, -56, 54)], "chest", 4.6, "iron")
    for p in ((-150, 40, 74), (-120, -48, 72), (-176, -8, 70)):          # proies ficelees
        p = np.array(p, float)
        z = g.uniform(17, 25)
        o.append(blob_(p, (z * .55, z * .5, z), "soie_b", rough=.10))
        for k in range(5):
            a = np.linspace(0, 2 * PI, 17)
            h = -z * .75 + k * z * .36
            r = z * .56 * math.sqrt(max(.1, 1 - (h / z) ** 2)) * 1.06
            o.append(tube([p + (math.cos(w) * r, math.sin(w) * r * .92, h + 3 * math.sin(w + k)) for w in a], [.9] * 17, 5, M["soie_b"]))
        o.append(tube([p + (0, 0, z * .9), p + (6, 0, z + 22)], [1.6, 1.0], 5, M["soie_b"]))
    e = [np.array(p, float) for p in ((112, -4, 118), (112, -13, 107), (104, -24, 95), (94, -31, 84))]          # l'oeil creve et sa cicatrice
    o.append(tube(spline([tuple(p) for p in e], 14), 1.9 * np.sin(np.linspace(.2, PI - .1, 14)) + .4, 6, M["cicatrice"]))
    crane_(o, (40, 41, 143), .95, (-20, 30, 60), "chest", True)


def blob_(c, r, mat, rough=0.0, seed=1):
    import units as U
    return U.blob(tuple(np.asarray(c, float)), r, mat, sub=3, rough=rough, seed=seed)


def loup(o):
    import units as U
    q = np.linspace(0, 2 * PI, 30)
    o.append(tube([(33 + 6 * math.cos(a), math.sin(a) * 15.5, 66 + math.cos(a) * 17) for a in q], [2.0] * 30, 6, M["rouille"], smooth=False))
    o += chainette([(40, -9, 52), (45, -14, 40), (38, -20, 28)], "chest", 1.9, "rouille")
    for p, d in (((-14, 9, 64), (-.4, .5, .9)), ((-30, -11, 58), (-.5, -.7, .6))):
        o += fleche(p, d, "chest", 25, "lin", p[1] < 0)
    o.append(tube(spline([(59, 9.5, 82), (57, 9.6, 75), (59, 8.6, 68)], 9), [.2, .7, .9, 1, 1, 1, .9, .7, .2], 5, M["cicatrice"]))


def golem(o):
    """Bati par quelqu'un : fers aux poignets, heaume avale par la pierre, champignons, epee plantee."""
    import soldats as S
    c = [q for q in chainette([(36, 88, 60), (44, 96, 34), (34, 92, 8)], "chest", 4.4, "rouille")]
    a = np.linspace(0, 2 * PI, 26)
    c += [tube([(20 + math.cos(w) * 25, 66 + math.sin(w) * 25, 66) for w in a], [4.6] * 26, 6, M["rouille"], smooth=False), tube([(20 + math.cos(w) * 25, -66 + math.sin(w) * 25, 66) for w in a], [4.6] * 26, 6, M["rouille"], smooth=False)]
    o += c
    h = S.heaume("rouille", "gold", None, 0)
    h = [q for q in h if materiau(q) != M["eye"]]
    for q in h:
        if len(q.data.polygons) > 300:
            apply_mod(q, "DECIMATE", ratio=.35)
        setV(q, (getV(q) - (0, 0, 168)) * 1.15)
        for k in list(q.data.color_attributes):
            q.data.color_attributes.remove(k)
        o.append(place(q, (18, -58, 146), (-28, 24, 120)))
    p, d = np.array((-16.0, 34, 146)), np.array((-.25, .35, .9))
    d /= np.linalg.norm(d)
    u = np.array((.8, .6, 0))
    o += [tube([p - d * 10, p + d * 44], [4.2, 4.6], 4, M["rouille"], smooth=False), tube([p + d * 44 - u * 15, p + d * 44, p + d * 44 + u * 15], [2, 2.8, 2], 7, M["rouille"]), tube([p + d * 44, p + d * 62], [2.1, 1.9], 8, M["leather"])]
    g = np.random.default_rng(6)
    for i in range(12):
        x, y = g.uniform(-34, 12), g.uniform(24, 78)
        z = max((float(getV(q)[:, 2][(np.abs(getV(q)[:, 0] - x) < 5) & (np.abs(getV(q)[:, 1] - y) < 5)].max(initial=0)) for q in o[:4] + o[6:10]), default=0)
        if z > 60:
            s = g.uniform(1.0, 2.6)
            o += [tube([(x, y, z - 2), (x + s, y, z + 3.4 * s)], [.9 * s, .7 * s], 6, M["lin"]), place(lathe([(.01, 2.1), (1.7, 1.6), (3.0, 0), (2.6, -.6), (.01, -.2)], 11, M["chapeau"]), (x + s, y, z + 3.2 * s), (g.uniform(-16, 16), g.uniform(-16, 16), 0), s)]


def monstres():
    """Matieres des pieces ajoutees aux monstres."""
    matieres()
    mk("cicatrice", (.300, .200, .220), .6, lo=.5, hi=1.7, edge=1.2, genre=None)
    mk("soie_b", (.330, .330, .360), .8, lo=.4, hi=1.7, edge=.9, ao=8, genre=None)
    mk("banniere", (.150, .030, .036), .92, lo=.35, hi=1.9, streak=(1, 1, .22), edge=.8)
    mk("chapeau", (.180, .070, .030), .5, lo=.5, hi=2.0, edge=.9)


def prepare(i):
    """Avant la construction : quels tissus se dechirent, et comment."""
    H.DECHIRE, H.BRAISE = (1.0, .9, .9, .8, 1.2, .45)[i], ("glow" if i == 2 else None)


def raconte(i, o, T):
    H.DECHIRE, H.BRAISE = 0, None
    matieres()
    (kaldor, sylve, ignara, gorn, vesper, elwen)[i](o, T)
    fines(o, T, 3 + i)
    log("vecu", i, len(o), "pieces")
