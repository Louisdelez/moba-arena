"""Kit du Pont de Givrenuit : une seule voie, un pont de pierre gele au-dessus du vide. Entrelacs graves, glace bleue, neige soufflee, bronze noirci.

Lancer : pool.ps1 'kit_pont:parapet0 parapet1' ...      (parapet0 essai : apercu rapide sans cuisson)
Repere : pivot au sol au milieu de la base, pieces longues sur Y, face vers +X, pied enterre de 40.
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import kit_val as KV
from kit_val import *

ZS = 0.0


# ================================================================== Matieres
def mats():
    KV.mats()
    Q = U.M
    gel = (.46, .57, .70)
    Q["st"] = paint("pierre", (.066, .076, .100), (.172, .190, .228), (.330, .360, .412), .035, .80, tint=.75, edge=1.5, cavity=.92, ao=18, bump=.45, bump_scale=.18, edge_col=gel)
    Q["mid"] = paint("pierre_moyenne", (.050, .058, .080), (.128, .142, .176), (.255, .278, .322), .035, .82, tint=.75, edge=1.5, cavity=.92, ao=18, bump=.45, bump_scale=.18, edge_col=gel)
    Q["sd"] = paint("pierre_sombre", (.032, .038, .056), (.084, .095, .124), (.175, .194, .232), .035, .82, tint=.7, edge=1.5, cavity=.92, ao=18, bump=.45, bump_scale=.18, edge_col=(.36, .46, .58))
    Q["neige"] = paint("neige", (.30, .39, .55), (.56, .66, .80), (.78, .85, .92), .018, .72, edge=.35, cavity=.55, ao=26, bump=.22, bump_scale=.10, genre=None, cool=.15, cav_col=(.10, .17, .33), edge_col=(.88, .92, .96))
    Q["glace"] = paint("glace", (.014, .070, .140), (.048, .215, .360), (.300, .590, .760), .020, .16, tint=1.0, edge=1.7, cavity=.5, ao=16, bump=.25, bump_scale=.2, emis=.10, genre=None, cool=0, cav_col=(.01, .05, .12), edge_col=(.74, .90, .98))
    Q["vive"] = paint("glace_vive", (.050, .260, .440), (.160, .560, .800), (.600, .900, .980), .030, .14, tint=.6, edge=1.2, cavity=.3, ao=8, emis=.75, genre=None, cool=0, edge_col=(.85, .97, 1.0))
    Q["soin"] = paint("lueur_soin", (.050, .420, .300), (.200, .800, .560), (.720, 1.0, .800), .05, .2, emis=1.0, edge=.3, cavity=.2, ao=4, genre=None, cool=0)
    Q["fer"] = paint("fer_froid", (.030, .034, .046), (.085, .094, .116), (.240, .262, .300), .06, .46, .75, tint=.5, edge=1.5, cavity=.9, ao=10, bump=.4, bump_scale=.4, edge_col=(.50, .58, .68))
    Q["bronze"] = paint("bronze", (.060, .036, .022), (.190, .118, .060), (.430, .300, .150), .05, .40, .80, tint=.4, edge=1.4, cavity=.95, ao=12, bump=.35, bump_scale=.4)
    Q["gris"] = paint("bois_gris", (.036, .036, .040), (.108, .106, .112), (.240, .240, .250), .05, .9, tint=.7, streak=(1, 1, .14), edge=1.4, ao=12, bump=.6, bump_scale=.4)
    Q["brun"] = paint("bois_brun", (.034, .024, .020), (.098, .070, .056), (.220, .172, .140), .05, .9, tint=.7, streak=(1, 1, .14), edge=1.4, ao=12, bump=.6, bump_scale=.4)
    synchro()


def debut():
    reset()
    mats()


# ================================================================== Outils du froid
def manteau(o, cible, zone, zr, ep=9.0, seed=0, pas=3.4, couv=.9, pente=.52, joint=(), mat="neige", levre=3.2):
    """Neige posee sur tout ce qui regarde le ciel dans zone = (x0, x1, y0, y1) et zr = (zmin, zmax).
    joint : cotes ("y0", "y1", "x0", "x1") qui touchent la piece voisine, ou l'epaisseur devient constante."""
    t = (cible if isinstance(cible, Peau) else Peau(cible)).t
    x0, x1, y0, y1 = zone
    nx, ny = max(6, int((x1 - x0) / pas)) + 1, max(6, int((y1 - y0) / pas)) + 1
    x, y = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(y0, y1, ny), indexing="ij")
    Z, ok, Nz = np.full(x.shape, -1e4), np.zeros(x.shape, bool), np.zeros(x.shape)
    haut = zr[1] + 2000
    for i in range(nx):
        for j in range(ny):
            u = float(np.clip(x[i, j], x0 + .4, x1 - .4)), float(np.clip(y[i, j], y0 + .4, y1 - .4))
            p, n, _, _ = t.ray_cast((u[0], u[1], haut), (0, 0, -1))
            if p is not None:
                Z[i, j] = p[2]
                Nz[i, j] = n[2]
                ok[i, j] = n[2] > pente - .24 and zr[0] < p[2] < zr[1]
    f = fbm(np.stack([x, y, 0 * x + seed * 7.3], -1).reshape(-1, 3) / 46, 3, seed).reshape(x.shape)
    for _ in range(2):                                       # pente lissee : le bord de la neige suit une courbe, pas la grille
        a, n_ = np.pad(Nz * ok, 1), np.pad(ok.astype(float), 1)
        Nz = sum(a[i:i + nx, j:j + ny] for i in range(3) for j in range(3)) / np.maximum(1, sum(n_[i:i + nx, j:j + ny] for i in range(3) for j in range(3)))
    cv = np.minimum(np.clip((couv - f) / .30, -1, 1), np.clip((Nz - pente + .10 * f) / .16, -1, 1))                    # couverture : la neige s'amincit puis passe sous la pierre
    d = ok.astype(float)                                     # distance au bord, en mailles
    e = ok.copy()
    for k in range(5):
        q = np.pad(e, 1, constant_values=True)
        zz = np.pad(Z, 1, mode="edge")
        v = e.copy()
        for a, b in ((0, 1), (2, 1), (1, 0), (1, 2)):
            sl = np.s_[a:a + nx, b:b + ny]
            v &= q[sl] & (np.abs(zz[sl] - Z) < pas * 2.4 if k == 0 else True)
        e = v
        d += e
    k = np.sqrt(np.clip(d / 5, 0, 1))
    k = np.maximum(k, .45 * ok)
    h = ep * np.where(cv > 0, k * sstep(0, 1, cv) ** .7 * (.80 + .60 * f), 0) - np.where(cv < .12, 1.4 + 2.5 * np.clip(.12 - cv, 0, 1), 0)
    bande = np.zeros(x.shape)
    for c in joint:
        s = {"y0": y - y0, "y1": y1 - y, "x0": x - x0, "x1": x1 - x}[c]
        w = sstep(26, 0, s)
        h = h * (1 - w) + ep * .72 * w * ok * np.clip(d / 2, 0, 1) * (cv > 0)
        bande = np.maximum(bande, w)
    S = Z + h - .5
    S0 = S.copy()
    for _ in range(3):                                       # la neige comble les creux et arrondit les bosses
        a, n_ = np.pad(S, 1, mode="edge"), np.pad(ok, 1)
        N_, D_ = np.zeros(x.shape), np.zeros(x.shape)
        for i in range(3):
            for j in range(3):
                b = a[i:i + nx, j:j + ny]
                m = n_[i:i + nx, j:j + ny] & (np.abs(b - S) < pas * 1.3)
                N_ += np.where(m, b, 0)
                D_ += m
        S = np.where(ok, N_ / np.maximum(D_, 1), S)
    S = np.where(cv > .12, np.maximum(S, Z + .30 * h), S0)
    S = S * (1 - bande) + S0 * bande
    V, idx = [], -np.ones(x.shape, int)
    P = np.pad(np.where(ok, S, np.nan), 1, constant_values=np.nan)
    g = rng(seed + 5)
    J = g.uniform(-.28, .28, x.shape + (2,)) * pas
    J[0], J[-1], J[:, 0], J[:, -1] = 0, 0, 0, 0
    vois = [(a, b) for a in (0, 1, 2) for b in (0, 1, 2) if (a, b) != (1, 1)]
    W = np.stack([P[a:a + nx, b:b + ny] for a, b in vois])
    has = np.isfinite(W).any(0)
    m = np.where(has, np.nanmax(np.where(np.isfinite(W), W, -1e9), 0), -1e9)
    ring = ~ok & has
    sur = ring & (np.abs(Z - m) < pas * 1.6)                 # la neige s'arrete sur la pierre
    zf = np.where(ok, S, np.where(sur, Z - 1.4, m - levre))
    XY = np.stack([x, y], -1) + J
    for i, j in zip(*np.nonzero(ring & ~sur)):               # au bord d'une arete, le sommet vient se poser sur l'arete
        q = [(a, b) for a in (i - 1, i, i + 1) for b in (j - 1, j, j + 1) if 0 <= a < nx and 0 <= b < ny and ok[a, b]]
        if not q:
            continue
        a = max(q, key=lambda c: Z[c])
        A, B = np.array((x[a], y[a])), np.array((x[i, j], y[i, j]))
        lo, hi_ = 0.0, 1.0
        for _ in range(5):
            t_ = (lo + hi_) / 2
            p, n, _, _ = t.ray_cast((*(A + (B - A) * t_), haut), (0, 0, -1))
            if p is not None and abs(p[2] - Z[a]) < pas * 1.2 and n[2] > .2:
                lo = t_
            else:
                hi_ = t_
        XY[i, j] = A + (B - A) * lo + (B - A) / (np.linalg.norm(B - A) + 1e-6) * 1.3 * max(0.0, float(cv[a]))
        zf[i, j] = Z[a] + (-levre if cv[a] > .12 else -3.0)
    for i in range(nx):
        for j in range(ny):
            if ok[i, j] or ring[i, j]:
                idx[i, j] = len(V)
                V.append((XY[i, j, 0], XY[i, j, 1], zf[i, j]))
    F = []
    lim = pas * 3.0
    for i in range(nx - 1):
        for j in range(ny - 1):
            q = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))
            if any(idx[a] < 0 for a in q) or not any(ok[a] for a in q):
                continue
            zq = [zf[a] for a in q]
            if max(zq) - min(zq) > lim + ep or max(cv[a] if ok[a] else -1 for a in q) < -.05:
                continue
            F.append(tuple(int(idx[a]) for a in q))
    for c in joint:                                          # retombee sur la tranche du module
        L = {"y0": [(i, 0) for i in range(nx)], "y1": [(i, ny - 1) for i in range(nx)][::-1], "x0": [(0, j) for j in range(ny)][::-1], "x1": [(nx - 1, j) for j in range(ny)]}[c]
        for a, b in zip(L, L[1:]):
            if ok[a] and ok[b] and min(cv[a], cv[b]) > 0:
                n0 = len(V)
                V += [(x[a], y[a], Z[a] - 1), (x[b], y[b], Z[b] - 1)]
                F.append((int(idx[a]), n0, n0 + 1, int(idx[b])))
    if len(F) < 4:
        return None
    q = mesh("neige", V, F, M[mat])
    b = bmesh.new()
    b.from_mesh(q.data)
    bmesh.ops.delete(b, geom=[w for w in b.verts if not w.link_faces], context="VERTS")
    b.to_mesh(q.data)
    b.free()
    q.data.polygons.foreach_set("use_smooth", [True] * len(q.data.polygons))
    q.data.set_sharp_from_angle(angle=math.radians(70))
    teinte(q, .5)
    o.append(q)
    return q


def stalactites(o, a, b, n, L, seed, r=.11, mat="glace"):
    """Glacons pendus le long d'un segment."""
    g = rng(seed)
    a, b = np.asarray(a, float), np.asarray(b, float)
    t = 0.0
    for i in range(n):
        t = (i + g.uniform(.1, .9)) / n
        l = L * (.25 + .9 * g.random() ** 1.7)
        p = a + (b - a) * t
        z = np.array([4, 0, -l * .25, -l * .6, -l])
        R = np.array([1.35, 1.15, .82, .46, .04]) * max(1.1, l * r)
        q = tube(np.stack([p[0] + 0 * z, p[1] + 0 * z + np.r_[0, 0, g.normal(0, .3, 3)], p[2] + z], 1), R, 6, M[mat])
        o.append(teinte(q, g.uniform(.1, .9)))


def enveloppe(P, mat, nom="cristal"):
    """Enveloppe convexe d'un nuage de points : facettes parfaitement planes."""
    b = bmesh.new()
    for p in P:
        b.verts.new(tuple(map(float, p)))
    r = bmesh.ops.convex_hull(b, input=b.verts[:])
    bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context="VERTS")
    bmesh.ops.dissolve_limit(b, angle_limit=math.radians(3), verts=b.verts[:], edges=b.edges[:])
    bmesh.ops.recalc_face_normals(b, faces=b.faces[:])
    m = bpy.data.meshes.new(nom)
    b.to_mesh(m)
    b.free()
    q = bpy.data.objects.new(nom, m)
    bpy.context.collection.objects.link(q)
    m.materials.append(M[mat] if isinstance(mat, str) else mat)
    m.polygons.foreach_set("use_smooth", [False] * len(m.polygons))
    return q


def aiguille(c, R, h, seed, axe=(0, 0, 1), mat="glace", n=6, epaule=.55, pointe=.40, t=None):
    """Aiguille a pans francs : base, epaule irreguliere, pointe en biseau."""
    g = rng(seed)
    P = []
    for z, r in ((-.06, 1.0), (.0, 1.0), (1 - pointe, epaule), (1 - pointe * .45, epaule * .62)):
        a = np.arange(n) / n * TAU + g.uniform(0, .5) * (z > .1) + g.normal(0, .12, n)
        q = R * r * g.uniform(.80, 1.08, n)
        P += list(zip(np.cos(a) * q, np.sin(a) * q, np.full(n, z * h) + g.normal(0, .045 * h, n) * (z > .1)))
    e = R * epaule * .22
    P += [(g.normal() * e, g.normal() * e, h), (g.normal() * e, g.normal() * e, h * .965)]
    o = enveloppe(P, mat)
    aligne(o, (0, 0, 0), axe)
    V = getV(o)
    setV(o, V + np.asarray(c, float))
    return teinte(o, g.uniform(.05, .95) if t is None else t)


def bouquet(o, c, n, R, h, seed, ouverture=.45, mat="glace", vif=0):
    """Touffe d'aiguilles qui s'ecartent du centre ; vif : combien sont lumineuses."""
    g = rng(seed)
    for i in range(n):
        a = i * 2.4 + g.normal() * .3
        k = math.sqrt(i / max(1, n))
        d = np.array((math.cos(a) * k * ouverture, math.sin(a) * k * ouverture, 1.0))
        hi = h * (1 - .62 * k) * g.uniform(.85, 1.12)
        p = np.asarray(c, float) + (math.cos(a) * k * R * 1.7, math.sin(a) * k * R * 1.7, 0)
        o.append(aiguille(p, R * (1 - .45 * k) * g.uniform(.85, 1.15), hi, seed * 31 + i, d / np.linalg.norm(d), "vive" if i < vif else mat))


# ------------------------------------------------------------------ Entrelacs graves
def noeud(p, q, a, b, forme=2.0, sx=1.0, sy=1.0, n=260, ph=0.0):
    """Noeud ferme : ruban qui passe dessus dessous ; forme 2 = rond, 6 = carre. Renvoie (x, y, hauteur -1 a 1)."""
    t = np.linspace(0, TAU, n + 1)
    f = p * t + ph
    r = (a + b * np.cos(q * t)) / (np.abs(np.cos(f)) ** forme + np.abs(np.sin(f)) ** forme) ** (1 / forme)
    return np.stack([np.cos(f) * r * sx, np.sin(f) * r * sy, np.sin(q * t)], 1)


def tresse(L, A, tours, n=200, brins=3):
    """Natte a trois brins le long de y."""
    u = np.linspace(-.5, .5, n)
    return [np.stack([A * np.sin(TAU * tours * u + TAU * i / brins), L * u, np.sin(2 * (TAU * tours * u + TAU * i / brins))], 1) for i in range(brins)]


def champ(P, brins, w, jeu):
    """Hauteur du ruban aux points P (N,2) : 0 sur le ruban, -1 au fond."""
    S = np.concatenate([b[:-1] for b in brins])
    E = np.concatenate([b[1:] for b in brins])
    v = E[:, :2] - S[:, :2]
    q = (v ** 2).sum(1) + 1e-9
    e = (S[:, 2] + E[:, 2]) / 2
    H_ = np.full(len(P), -1.0)
    for i in range(0, len(P), 3000):
        d = P[i:i + 3000, None] - S[None, :, :2]
        t = np.clip((d * v).sum(-1) / q, 0, 1)
        d = np.sqrt(((d - t[..., None] * v) ** 2).sum(-1))
        k = np.where(d < w + jeu, e, -9).max(1)
        dt = np.where(e[None] > k[:, None] - .7, d, 99).min(1)
        h = -.20 * np.clip(dt / w, 0, 1) ** 3 - .15 * (1 - k) * (dt < w) - .80 * sstep(w - .5, w + 1.7, dt)
        dessous = (dt >= w - .5) & (d.min(1) < w)            # joint du croisement : peu profond, le ruban du dessous reste lisible
        h = np.where(dessous, np.maximum(h, -.46), h)
        H_[i:i + 3000] = np.where(k > -5, np.maximum(h, -1.0), -1.0)
    return H_


def gravure(W, H, brins, w, jeu, prof, seed, pas=1.7, ep=40.0, champ_de=None, mat="st", ch=4.0, coins=2, rayures=3, glace=.0, lit=.8):
    """Dalle gravee W (x) x H (y), dessus a z = 0 : ruban en relief dans un champ creuse. glace : part du creux remplie de glace bleue."""
    g = rng(seed)
    nx, ny = int(W / pas) + 1, int(H / pas) + 1
    x, y = np.meshgrid(np.linspace(-W / 2, W / 2, nx), np.linspace(-H / 2, H / 2, ny), indexing="ij")
    Q = np.stack([x, y], -1).reshape(-1, 2)
    P3 = np.c_[Q, np.full(len(Q), seed * 3.1)]
    h = champ(Q + np.stack([fbm(P3 / 30, 2, seed), fbm(P3 / 30 + 5, 2, seed)], 1) * 1.2, brins, w, jeu).reshape(x.shape)
    dans = champ_de(x, y) if champ_de else np.ones_like(x)   # 1 dans le champ grave, 0 sur le cadre
    z = prof * h * dans
    z = z + fbm(P3 / 34, 4, seed).reshape(x.shape) * lit + fbm(P3 / 7, 3, seed + 1).reshape(x.shape) * .35
    d = np.minimum(W / 2 - np.abs(x), H / 2 - np.abs(y))
    c = ch * (1 + .7 * fbm(P3 / 16, 3, seed + 2).reshape(x.shape))
    z = np.minimum(z, -(c - d))
    for i in range(coins):                                   # coins et bords partis
        s = np.sign(g.normal(size=2))
        k = int(g.integers(2))
        u = s * (1, 1) if g.random() < .5 else s * ((g.uniform(-.7, .7), 1) if k else (1, g.uniform(-.7, .7)))
        c0 = u * (W / 2, H / 2)
        r = np.hypot(x - c0[0], y - c0[1]) - g.uniform(14, 30) * (1 + .4 * fbm(P3 / 14, 3, seed + 9 + i).reshape(x.shape))
        z = np.where(r < 0, np.minimum(z, r * g.uniform(.5, .9) - 1.5), z)
    for i in range(rayures):                                 # fentes
        a, p0 = g.uniform(0, TAU), (g.uniform(-W * .3, W * .3), g.uniform(-H * .3, H * .3))
        n = np.array((-math.sin(a), math.cos(a)))
        t = (x - p0[0]) * math.cos(a) + (y - p0[1]) * math.sin(a)
        e = np.abs((x - p0[0]) * n[0] + (y - p0[1]) * n[1] + 7 * fbm(np.stack([t / 26, 0 * t + i, 0 * t], -1).reshape(-1, 3), 3, seed + i).reshape(x.shape))
        z -= prof * .9 * np.clip(1 - e / 2.6, 0, 1) * (t > -10) * (t < max(W, H) * g.uniform(.25, .6))
    V = np.stack([x, y, z], -1).reshape(-1, 3)
    F = [(i * ny + j, (i + 1) * ny + j, (i + 1) * ny + j + 1, i * ny + j + 1) for i in range(nx - 1) for j in range(ny - 1)]
    B = [i * ny for i in range(nx)] + [(nx - 1) * ny + j for j in range(1, ny)] + [i * ny + ny - 1 for i in range(nx - 2, -1, -1)] + [j for j in range(ny - 2, 0, -1)]
    n0, nb = len(V), len(B)
    V = np.concatenate([V, V[B] * (1, 1, 0) + (0, 0, -ep)])
    F += [(B[i], n0 + i, n0 + (i + 1) % nb, B[(i + 1) % nb]) for i in range(nb)]
    o = net(mesh("gravure", V, F, M[mat]), 40)
    teinte(o, g.uniform(.3, .75))
    out = [o]
    if glace:
        n = 34
        x, y = np.meshgrid(np.linspace(-W / 2 + ch * 2, W / 2 - ch * 2, n), np.linspace(-H / 2 + ch * 2, H / 2 - ch * 2, n), indexing="ij")
        P3 = np.stack([x, y, 0 * x + seed], -1).reshape(-1, 3)
        q = champ_de(x, y) if champ_de else 1.0
        z = -(1 - q) * 14 - prof * (.58 + (1 - glace) * .9 * np.clip(fbm(P3 / 60, 3, seed + 4) * 1.6 + .3, 0, 1.4)).reshape(x.shape)
        q = mesh("glace", np.stack([x, y, z], -1).reshape(-1, 3), [(i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1) for i in range(n - 1) for j in range(n - 1)], M["glace"])
        set_col(q, "tint", np.clip(.5 + .5 * fbm(P3 / 26, 3, 8), 0, 1).astype(np.float32))
        flag_cull(q, np.zeros(n * n))
        out.append(q)
    return out


def face_x(L, x, y, z, a=0):
    """Dresse des pieces plates modelisees dessus vers +Z : dessus vers +X (a : tourne autour de Z)."""
    return pose(L, (x, y, z), (0, 90, a))


def boudin(o, brins, r, f, mat="st", ecr=1.0):
    """Entrelacs en relief sur une surface : f(u, v, h) donne le point monde."""
    for b in brins:
        P = np.array([f(u, v, h) for u, v, h in b])
        o.append(teinte(tube(P, [r] * len(P), 8, M[mat]), .55))


# ================================================================== Garde-corps
def parapet(v):
    """Garde-corps massif 300 (Y) x 90 (X) x 130 : soubassement, piliers bas, panneau d'entrelacs, couronnement enneige."""
    debut()
    g = rng(30 + v)
    o = []
    rangee(o, 45, -150, 150, -40, 62, 90, 100, 31 + v, ("sd", "sd", "mid"), 1.0, 12, .8)
    rangee(o, 33, -150, 150, 22, 42, 66, 75, 34 + v, ("mid", "sd", "mid"), 1.0, 9, 1.0)
    rangee(o, 33, -150, 150, 64, 42, 66, 60, 37 + v, ("mid", "sd", "st"), 1.0, 9, 1.0)
    for y in (-75, 75):
        o.append(place(taille(82, 38, 84, 40 + v + int(y > 0), M[("st", "mid")[int(y > 0)]], 12, 5, 1.6), (0, y, 22)))
        o.append(place(taille(88, 46, 9, 44 + v + int(y > 0), M["mid"], 10, 3, .8), (0, y, 20)))
        o.append(place(taille(88, 46, 9, 46 + v + int(y > 0), M["mid"], 10, 3, .8), (0, y, 98)))
    if v == 0:
        b = [noeud(2, 7, 25, 11, 3.0, 1.0, 1.32)]
    elif v == 1:
        b = [q * (1, 1, 1) for q in tresse(94, 22, 2)]
    else:
        b = [noeud(3, 8, 24, 11, 3.0, 1.0, 1.34)]
    f = lambda x, y: sstep(0, 1.5, 37 - np.abs(x)) * sstep(0, 1.5, 47 - np.abs(y))
    o += face_x(gravure(82, 106, b, 4.4, 2.6, 4.6, 50 + v, 1.35, 12, f, "st", 3, 1 + v, 2 + 2 * v, glace=.55), 37.5, 0, 64)
    # Couronnement : la ou les modules se touchent, toujours le meme profil
    J = ((-150, -58, 40, 150), (-150, -34, 62, 150), (-150, -46, 34, 150))[v]
    for i, (a, b) in enumerate(zip(J, J[1:])):
        if v == 2 and i == 1:                                # pierre centrale a demi emportee
            q = place(bloc(94, b - a + .3, 21, 60, "st", 26, 5, 1.0), (0, (a + b) / 2, 106))
            fr = brisure(118, 16, 63, 40, 7)
            P = getV(q)
            P[:, 2] = np.where(P[:, 0] > -46, np.minimum(P[:, 2], np.maximum(fr(P[:, 0], P[:, 1] + 6) - np.clip(P[:, 0] + 6, 0, 60) * .42, 106.5)), P[:, 2])
            setV(q, P)
            o.append(net(q, 30))
            continue
        o.append(place(bloc(94, b - a + .3, 21, 56 + i + v * 5, ("st", "mid", "st")[i], 14, 5, 1.6), (0, (a + b) / 2, 106)))
    pe = Peau(o)
    zone = (-52, 52, -150, 150)
    manteau(o, pe, zone, (104, 132), 8.5, 70 + v, 3.2, (.24, .30, .12)[v], joint=("y0", "y1"))
    manteau(o, pe, (33, 60, -150, 150), (12, 40), 5.0, 73 + v, 3.0, .35, joint=("y0", "y1"))
    for a, b, n, l in (((47.5, -146, 108), (47.5, -60, 108), 9, 26), ((47.5, 62, 108), (47.5, 146, 108), 9, 30), ((44, -92, 98), (44, -58, 98), 4, 20)):
        stalactites(o, a, b, n, l, 80 + v + n + int(l))
    stalactites(o, (47.5, -44, 108), (47.5, 40, 108), 5 if v != 2 else 0, 15, 90 + v)
    if v == 2:
        for i in range(7):
            s = g.uniform(9, 30)
            o.append(place(bloc(s * 1.3, s, s * .7, 95 + i, ("st", "mid")[i % 2], 8, 3, 2), (g.uniform(50, 66), g.uniform(-60, 60), -2), tuple(g.uniform(-24, 24, 3))))
        bouquet(o, (30, -8, 104), 5, 5, 26, 99, .7)
    fini(o, "Parapet%d" % v, 2048, cible=(0, 0, 58), dist=720, el=34)


def parapetcasse():
    """Garde-corps a demi eboule : entier a gauche (-Y), a terre a droite (+Y)."""
    debut()
    g = rng(130)
    o = []
    rangee(o, 45, -150, 150, -40, 62, 90, 100, 131, ("sd", "mid", "sd"), 1.4, 13, 1.6)
    rangee(o, 33, -150, -14, 22, 42, 66, 66, 134, ("mid", "sd", "mid"), 1.3, 9, 1.4)
    rangee(o, 33, -150, -48, 64, 42, 66, 52, 137, ("mid", "st", "sd"), 1.3, 9, 1.6)
    q = place(bloc(66, 52, 42, 139, "mid", 22, 4, 1), (0, 14, 22), (0, 0, 3))
    o.append(rabot(q, lambda x, y, f=brisure(44, 22, 5, 34, 6): f(x, y - 14)))
    q = place(bloc(64, 44, 40, 140, "st", 22, 4, 1), (2, -28, 64), (0, 0, -2))
    o.append(rabot(q, lambda x, y, f=brisure(82, 22, 9, 30, 6): f(x, y + 28) - (y + 30) * .5))
    o.append(place(taille(82, 38, 84, 141, M["st"], 12, 5, 2.4), (0, -75, 22)))
    o += [place(taille(88, 46, 9, 142 + i, M["mid"], 10, 3, 1.4), (0, -75, z)) for i, z in enumerate((20, 98))]
    q = place(bloc(82, 38, 60, 145, "mid", 22, 4, 1), (3, 77, 20), (0, 3, 6))      # moignon du second pilier
    o.append(rabot(q, lambda x, y, f=brisure(50, 24, 14, 30, 6): f(x, y - 77)))
    o.append(place(bloc(94, 92, 21, 146, "st", 14, 5, 2.0), (0, -104, 106)))
    q = place(bloc(94, 50, 21, 147, "mid", 24, 5, 1), (0, -34, 106), (4, 0, -3))
    P = getV(q)
    P[:, 1] = np.minimum(P[:, 1], -26 + 13 * fbm(np.stack([P[:, 0] / 16, P[:, 2] / 16, 0 * P[:, 0]], 1), 3, 3) - P[:, 0] * .25)
    setV(q, P)
    o.append(net(q, 30))
    f = lambda x, y: sstep(0, 1.5, 37 - np.abs(x)) * sstep(0, 1.5, 47 - np.abs(y))
    k = gravure(82, 106, [noeud(2, 7, 25, 11, 3.0, 1.0, 1.32)], 4.4, 2.6, 4.6, 150, 1.35, 13, f, "st", 3, 4, 4)
    o += pose(k, (78, 58, 15), (6, 14, 24))                  # le panneau est tombe a plat, encore lisible
    o.append(place(bloc(90, 74, 21, 152, "st", 14, 5, 2.4), (24, 112, 26), (-14, 22, 34)))
    o.append(place(bloc(60, 40, 38, 153, "mid", 10, 5, 2), (70, 124, -8), (12, 30, 14)))
    for i in range(20):
        s = 7 + 30 * g.random() ** 1.6
        o.append(place(bloc(s * 1.3, s, s * .75, 160 + i, ("st", "mid", "sd")[i % 3], 7, 3, 2), (g.uniform(-34, 118), g.uniform(-8, 150) if i % 4 else g.uniform(-60, 0), (18 if i % 3 == 0 else -1)), tuple(g.uniform(-30, 30, 3))) if s < 60 else None)
    P0 = [q for q in o if q]
    pe = Peau(P0)
    manteau(P0, pe, (-52, 52, -150, 60), (100, 134), 8.0, 170, 3.2, .26, joint=("y0",))
    manteau(P0, pe, (-50, 118, -20, 150), (6, 74), 7.0, 171, 3.0, -.06, .6, joint=("y1",))
    stalactites(P0, (47.5, -146, 108), (47.5, -40, 108), 11, 30, 172)
    bouquet(P0, (40, 26, 20), 6, 8, 44, 175, .8)
    bouquet(P0, (-20, 122, 18), 4, 6, 30, 176, .8)
    fini(P0, "ParapetCasse", 2048, cible=(14, 0, 46), dist=760, el=38)


def pilegel():
    """Pile de pont a brasero, 140 x 140 x 320. Le feu du jeu se pose a z = 330."""
    debut()
    g = rng(200)
    o = []
    for i, (x, y) in enumerate(((-35, -35), (35, -35), (35, 35), (-35, 35))):
        o.append(place(bloc(69.6, 69.6, 66, 201 + i, ("sd", "mid", "sd", "mid")[i], 12, 5, 1.6), (x, y, -40)))
    o.append(place(taille(128, 128, 14, 206, M["st"], 16, 6, 1.6), (0, 0, 25)))
    o.append(place(taille(112, 112, 12, 207, M["mid"], 14, 5, 1.2), (0, 0, 38)))
    # Fut : coeur sombre, quatre faces gravees, quatre colonnettes d'angle
    z0, h = 49, 156
    o.append(place(block(84, 84, h, 208, M["sd"], 12, .4), (0, 0, z0)))
    B_ = [tresse(150, 17, 2.4)]
    f = lambda x, y: sstep(0, 1.5, 24.5 - np.abs(x)) * sstep(0, 1.5, 70 - np.abs(y))
    for k in range(4):
        L = gravure(60, h, B_[0], 4.6, 2.8, 5.0, 210 + k, 1.6, 10, f, "st" if k % 2 else "mid", 3, 1, 2, glace=.75)
        pose(L, (0, 0, 0), (90, 0, 0))                       # la natte monte
        o += pose(pose(L, (0, -45.5, 0)), (0, 0, z0 + h / 2), (0, 0, 90 * k))
    for x in (-1, 1):
        for y in (-1, 1):
            q = lathe([(.01, 0), (13, 0), (13, 7), (10.5, 11), (9.8, h * .5 - 7), (12.4, h * .5 - 4), (12.4, h * .5 + 4), (9.8, h * .5 + 7), (10.5, h - 11), (13, h - 7), (13, h), (.01, h)], 14, M["mid"], smooth=False)
            o.append(place(teinte(net(q, 34), g.uniform(.3, .8)), (x * 43, y * 43, z0)))
    o.append(place(taille(116, 116, 12, 220, M["mid"], 14, 4, 1.2), (0, 0, z0 + h)))
    o.append(place(bloc(134, 134, 26, 221, "st", 20, 7, 2.4), (0, 0, z0 + h + 11)))
    zt = z0 + h + 37                                         # 242
    for k in range(4):                                       # tetes de belier stylisees aux quatre faces
        q = gravure(22, 96, [noeud(1, 9, 1, .0, n=8)] if False else tresse(90, 5.4, 4, 160), 2.2, 1.4, 3.0, 225 + k, 1.2, 6, lambda x, y: sstep(0, 1, 8.5 - np.abs(x)) * sstep(0, 1, 43 - np.abs(y)), "mid", 2, 0, 0)
        o += pose(face_x(q, 68.5, 0, zt - 13), (0, 0, 0), (0, 0, 90 * k))
    # Brasero : socle, coupe de fer, cornes de bronze
    o.append(place(taille(84, 84, 12, 230, M["mid"], 12, 5, 1.4), (0, 0, zt - 1)))
    o.append(place(lathe([(.01, 0), (30, 0), (24, 7), (20, 16), (26, 24), (.01, 24)], 8, M["st"], smooth=False), (0, 0, zt + 10)))
    c = lathe([(.01, zt + 30), (22, zt + 31), (38, zt + 38), (50, zt + 50), (56, zt + 64), (57, zt + 74), (52, zt + 76), (47, zt + 68), (38, zt + 58), (.01, zt + 56)], 48, M["fer"])
    P = getV(c)
    a = np.arctan2(P[:, 1], P[:, 0])
    P[:, :2] *= (1 + .03 * np.cos(a * 12) * sstep(zt + 34, zt + 60, P[:, 2]))[:, None]
    setV(c, P)
    o.append(c)
    q = np.linspace(0, TAU, 49)
    o.append(latte(np.stack([np.cos(q) * 57, np.sin(q) * 57, 0 * q + zt + 66], 1), 9, 4, 231, "bronze", (0, 0, 1), usure=.5))
    for k in range(8):
        a = k * TAU / 8 + TAU / 16
        c, s = math.cos(a), math.sin(a)
        o += horn([(c * 24, s * 24, zt + 26), (c * 52, s * 52, zt + 40), (c * 68, s * 68, zt + 62), (c * 66, s * 66, zt + 88)], 6.0, 1.0, M["bronze"], 22, 0, 9)
    for k in range(34):
        a, r = k * 2.4, 3 + 7.4 * math.sqrt(k)
        o.append(place(caillou(19, 15, 14, 240 + k, "sd", 14, 2), (math.cos(a) * r, math.sin(a) * r, zt + 64 + (3 if r < 20 else 0)), (k * 40, k * 25, k * 70)))
    o.append(place(lathe([(.01, 0), (47, 0), (30, 7), (.01, 11)], 28, M["fire"]), (0, 0, zt + 60)))
    pe = Peau(o)
    manteau(o, pe, (-74, 74, -74, 74), (zt - 8, zt + 6), 9, 260, 3.4, .5)
    manteau(o, pe, (-74, 74, -74, 74), (20, 58), 8, 261, 3.4, .35)
    for k in range(4):
        a = k * TAU / 4
        R = lambda x, y: (x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a))
        p, q = R(66, -56), R(66, 56)
        stalactites(o, (*p, zt - 24), (*q, zt - 24), 13, 44, 270 + k)
    bouquet(o, (44, 50, 24), 5, 7, 44, 280, .7)
    fini(o, "PileGel", 2048, cible=(0, 0, 150), dist=1120, az=-28, el=30)


def contrefort():
    """Contrefort et demi-arches sous le tablier : 600 (Y) x 200 (X), de z = -720 a 0, face +X. Deux modules cote a cote ferment l'arche."""
    debut()
    g = rng(300)
    o = []
    R, zs, a0 = 196.0, -318.0, 28.0                          # rayon de l'arche (centre en y = +-300), naissance, epaisseur des claveaux
    # Corniche du tablier et modillons
    rangee(o, 100, -300, 300, -24, 24, 196, 120, 301, ("mid", "st", "mid"), 1.0, 13, .8)
    rangee(o, 92, -300, 300, -52, 28.5, 184, 100, 304, ("sd", "mid", "sd"), 1.0, 12, 1.0)
    for i in range(12):
        y = -275 + i * 50
        o.append(place(taille(34, 24, 30, 310 + i, M[("st", "mid")[i % 2]], 9, 5, 1.6), (88, y, -82)))
    # Mur au-dessus des arches, taille au ras des claveaux
    z = -84.0
    k = 0
    while z > zs - 2:
        h = min(44 * g.uniform(.9, 1.1), z - zs) if z - zs > 14 else z - zs
        if h < 6:
            break
        z -= h
        w = math.sqrt(max(0, (R + a0) ** 2 - (z + h - zs) ** 2)) if z + h - zs < R + a0 else 0
        fin = 300 - w                                        # bord de l'arche en haut de l'assise
        for s in (-1, 1):
            a, L = 84.0, max(0, fin + 18 - 84)
            nb = max(1, int(round(L / 74)))
            J = np.linspace(a, a + L, nb + 1)
            if w == 0:
                J[-1] = 300
            J[1:-1] += g.uniform(-10, 10, max(0, nb - 1))
            for i, (p, q) in enumerate(zip(J, J[1:])):
                b = bloc(150, q - p + .3, h + .3, 330 + k, ("mid", "sd", "mid", "st")[int(g.integers(4))], 11, 5, 1.3)
                k += 1
                place(b, (62 - 75 + g.normal() * 1.6, s * (p + q) / 2, z))
                P = getV(b)
                d = np.stack([np.abs(P[:, 1]) - 300, P[:, 2] - zs], 1)
                r = np.linalg.norm(d, axis=1)
                m = r < R + a0 - 3
                d2 = d / r[:, None] * (R + a0 - 3)
                P[m, 1] = np.sign(P[m, 1]) * np.minimum(300, 300 + d2[m, 0])
                P[m, 2] = zs + d2[m, 1]
                setV(b, P)
                o.append(b)
    # Claveaux et intrados sombre
    n = 9
    for s in (-1, 1):
        for i in range(n):
            t0, t1 = math.pi / 2 * i / n, math.pi / 2 * (i + 1) / n
            tm = (t0 + t1) / 2
            q = taille(176, (t1 - t0) * R, a0 + 4, 400 + i + 20 * (s > 0), M[("st", "mid", "st", "sd")[int(g.integers(4))]], 9, 4, 1.4)
            P = getV(q)
            u = P[:, 1] / ((t1 - t0) * R)                    # -0,5 a 0,5 : angle ; z : rayon
            t = tm + u * (t1 - t0) * .985
            rr = R + P[:, 2]
            setV(q, np.stack([P[:, 0] - 10 + 4 * g.normal(), s * (300 - np.cos(t) * rr), zs + np.sin(t) * rr], 1))
            o.append(q)
    # Pile : trois etages a glacis, de plus en plus large vers le bas
    for z0, z1, w, x in ((-208, -52, 168, 96), (-430, -208, 186, 108), (-640, -430, 210, 122)):
        z = z1
        r = 0
        while z > z0 + 4:
            h = min(46 * g.uniform(.92, 1.08), z - z0)
            if z - h - z0 < 14:
                h = z - z0
            z -= h
            J = [-w / 2, w / 2] if r % 3 == 1 else [-w / 2, g.uniform(-26, 26), w / 2]
            for a, b in zip(J, J[1:]):
                k += 1
                o.append(place(bloc(x + 96, b - a + .3, h + .3, 500 + k, ("mid", "sd", "st", "mid")[int(g.integers(4))], 12, 6, 1.7), ((x - 96) / 2 + g.normal() * 1.6, (a + b) / 2, z)))
            r += 1
        if z1 < -60:                                         # glacis en pente sur le ressaut
            q = place(taille(44, w + 6, 34, 480 + int(-z1), M["st"], 16, 5, 1.6), (x - 14, 0, z1 - 6))
            P = getV(q)
            P[:, 2] = np.minimum(P[:, 2], z1 + 26 - np.clip(P[:, 0] - (x - 34), 0, 60) * .78)
            setV(q, P)
            o.append(net(q, 27))
    b = [noeud(3, 8, 44, 17, 2.0)]
    f = lambda x, y: sstep(0, 2, 66 - np.hypot(x, y))
    o += face_x(gravure(150, 150, b, 6.4, 4, 7, 520, 1.9, 12, f, "st", 5, 2, 3, glace=.8), 100, 0, -132)
    # Pied : la pile se perd dans la roche et la glace
    for i in range(13):
        s = g.uniform(80, 150)
        o.append(place(banc(s, s * 1.1, s * .9, 530 + i, ("sd", "mid")[i % 2], 13, 10), (g.uniform(-60, 90), -110 + i * 18.5 + g.normal() * 8, -655 + g.uniform(-26, 34)), (g.normal() * 12, g.normal() * 12, g.uniform(0, 360))))
    pe = Peau(o)
    manteau(o, pe, (90, 150, -110, 110), (-450, -175), 9, 540, 3.6, .7, .45)
    manteau(o, pe, (60, 150, -140, 140), (-700, -560), 12, 541, 4.0, .4)
    for s in (-1, 1):                                        # rideaux de glace sous l'arche et la corniche
        for i in range(16):
            t = g.uniform(.52, 1.5)
            p = np.array((g.uniform(20, 78), s * (300 - math.cos(t) * (R - 2)), zs + math.sin(t) * (R - 2)))
            stalactites(o, p, p + (0, 6, 0), 1, g.uniform(40, 150), 550 + i + 20 * (s > 0), .085)
        stalactites(o, (99, s * 100, -22), (99, s * 292, -22), 22, 54, 590 + s)
        stalactites(o, (91, s * 100, -52), (91, s * 292, -52), 12, 40, 593 + s)
    stalactites(o, (x + 1, -88, -206), (x + 1, 88, -206), 0, 60, 596)
    stalactites(o, (100, -80, -24), (100, 80, -24), 12, 40, 597)
    stalactites(o, (112, -90, -470), (112, 90, -470), 14, 90, 598, .09)
    for i, (y, z, h) in enumerate(((-96, -640, 150), (100, -650, 190), (20, -660, 120), (-40, -670, 100))):
        bouquet(o, (96, y, z), 5, 20, h, 600 + i, .5)
    # Longs crocs de glace sous la roche, vers le vide
    stalactites(o, (30, -120, -690), (60, 120, -690), 0, 60, 620)
    fini(o, "Contrefort", 4096, -724, cible=(0, 0, -350), dist=2100, az=-26, el=8, cible2=(0, 0, -200), dist2=1700, touche=4.0)


# ================================================================== Geants
def pans(o, seed, cote=26.0, force=.8, lim=2.6, tours=3):
    """Taille au ciseau : la surface est ramenee sur les plans moyens de petites plages, sans la deformer."""
    P, Nn = getV(o), getN(o)
    g = rng(seed)
    L = cote * .9
    Q = np.c_[P, Nn * L].astype(np.float32)
    aire = sum(f.area for f in o.data.polygons)
    C = Q[g.choice(len(Q), min(len(Q), int(aire / cote ** 2)), replace=False)]
    for t in range(tours):
        j = np.concatenate([((q[:, None] - C[None]) ** 2).sum(-1).argmin(1) for q in np.array_split(Q, max(1, len(Q) // 1500))])
        k = np.maximum(np.bincount(j, minlength=len(C)), 1)
        C = np.stack([np.bincount(j, Q[:, i], len(C)) / k for i in range(6)], 1).astype(np.float32)
    n = C[:, 3:] / (np.linalg.norm(C[:, 3:], axis=1)[:, None] + 1e-6)
    e = ((P - C[j, :3]) * n[j]).sum(1)
    setV(o, P - n[j] * (np.clip(e * force, -lim, lim))[:, None])
    return o


def geant(v):
    """Statue de guerrier gardien a mi-corps, accoude au pont depuis l'exterieur : 420 (Y) x 360 (X) x 460. Avant-bras a z = 132, visage barre de givre."""
    debut()
    g = rng(700 + v)
    w = Vol((-192, -216, -46), (182, 216, 468), 3.1)
    A = lambda p, k=8.0: w.add(p, k)
    m = lambda s, P: [(x, s * y, z) for x, y, z in P]
    # Torse
    A(ell((-92, 0, 60), (80, 112, 120)))
    A(ell((-84, 0, 196), (84, 126, 112)), 40)
    A(trait([(-96, 0, 270), (-60, 0, 330), (-24, 0, 366)], [62, 52, 40]), 40)
    for s in (-1, 1):
        A(ell((-40, s * 52, 226), (54, 60, 50)), 24)         # pectoraux
        A(trait(m(s, [(-80, 30, 312), (-84, 84, 306), (-84, 128, 290)]), [44, 46, 50]), 30)
    if v == 0:
        bras = {1: ([(-80, 142, 282), (-30, 182, 214), (44, 168, 170)], [54, 45, 40], [(44, 168, 170), (84, 84, 166), (94, -22, 164)], [37, 33, 23]),
                -1: ([(-80, 142, 282), (-24, 184, 216), (40, 172, 172)], [54, 45, 40], [(40, 172, 172), (110, 96, 166), (122, 8, 164)], [37, 33, 23])}
    else:
        bras = {1: ([(-80, 142, 282), (-20, 186, 226), (52, 170, 176)], [54, 45, 40], [(52, 170, 176), (90, 142, 238), (104, 112, 286)], [37, 33, 25]),
                -1: ([(-80, 142, 282), (-24, 184, 216), (40, 172, 172)], [54, 45, 40], [(40, 172, 172), (96, 96, 166), (112, 0, 162)], [37, 33, 23])}
    for s in (-1, 1):
        a, ra, b, rb = bras[s]
        A(trait(m(s, a), ra), 14)
        A(trait(m(s, b), rb), 12)
    # Epaulieres : lames superposees
    for s in (-1, 1):
        c = np.array((-78, s * 138, 288))
        E = ell(c, (74, 74, 70))
        for i, (dz, r) in enumerate(((0, 0), (-26, 6), (-52, 11))):
            q = w.new()
            q.add(ell(c + (4, s * 6, 0), (70 + r, 68 + r, 66 + r)))
            q.D = np.maximum(q.D, -(w.full(ell(c + (4, s * 6, 0), (60 + r, 58 + r, 56 + r)))))
            n = np.array((.10, s * .55, -.83))
            n /= np.linalg.norm(n)
            t = plan(w, n, float(n @ c) + 22 - dz * .82)
            q.D = np.maximum(np.maximum(q.D, t), -(t + 34))
            w.D = np.minimum(w.D, q.D)
        A(trait([(c[0], c[1], c[2] + 62), (c[0] - 4, c[1] + s * 10, c[2] + 84)], [15, 3]), 4)
    # Canons d'avant-bras et mains
    for s in (-1, 1):
        a, ra, b, rb = bras[s]
        S = echine(m(s, b), 21)
        d = np.gradient(S, axis=0)
        d /= np.linalg.norm(d, axis=1)[:, None]
        ax = S[17] - S[6]                                    # canon a huit pans, bourrelets et cannelures
        Lc = float(np.linalg.norm(ax))
        ax /= Lc
        e1 = np.cross((0, 0, 1.0), ax)
        e1 /= np.linalg.norm(e1)
        e2 = np.cross(ax, e1)
        rx, ry, rz = w.X - S[6][0], w.Y - S[6][1], w.Z - S[6][2]
        t = rx * ax[0] + ry * ax[1] + rz * ax[2]
        ca, cb = rx * e1[0] + ry * e1[1] + rz * e1[2], rx * e2[0] + ry * e2[1] + rz * e2[2]
        oc = np.max(np.stack(np.broadcast_arrays(*[ca * math.cos(k * TAU / 8 + .39) + cb * math.sin(k * TAU / 8 + .39) for k in range(8)])), 0)
        R_ = 47 - 13 * np.clip(t / Lc, 0, 1)
        bour = 7.5 * ((t < 13) | (t > Lc - 12)) + 4.5 * (np.abs(t - Lc * .52) < 6) - 3.4 * ((np.abs(t - Lc * .30) < 2.6) | (np.abs(t - Lc * .74) < 2.6))
        w.D = np.minimum(w.D, np.maximum(np.maximum(oc - R_ - bour, -t), t - Lc).astype(np.float32))
        el = np.array(m(s, [a[2]])[0])                       # cubitiere a pointe
        dh = el - np.array((-30, 0, 200.0))
        dh /= np.linalg.norm(dh)
        A(ell(el + dh * 8, (42, 42, 38)), 4)
        A(trait([tuple(el + dh * 34), tuple(el + dh * 62)], [20, 3]), 3)
        p, t = S[-1], d[-1]
        if v == 1 and s == 1:
            continue
        up = np.array((0, 0, 1.0))                           # main a plat, doigts ecartes
        lat = np.cross(up, t)
        A(ell(p + t * 16 + (0, 0, -4), (30, 28, 17)), 8)
        for i in range(4):
            r = p + t * 30 + lat * (i - 1.5) * 13
            A(trait([tuple(r), tuple(r + t * 20 + up * 5), tuple(r + t * 36 - up * 9)], [9.5, 9, 7]), 3)
        A(trait([tuple(p + t * 6 + lat * 22), tuple(p + t * 24 + lat * 36), tuple(p + t * 40 + lat * 34 - up * 6)], [10, 9, 7]), 4)
    # Tete
    T = np.array((4, 0, 372.0)) if v == 0 else np.array((0, -12, 372.0))
    if v == 0:
        A(ell(T + (0, 0, -4), (50, 42, 56)), 10)
        A(ell(T + (22, 0, -34), (32, 32, 28)), 12)           # machoire
        A(trait([tuple(T + (40, 0, 18)), tuple(T + (62, 0, -10)), tuple(T + (54, 0, -16))], [8, 11, 8]), 6)
        for s in (-1, 1):
            w.sub(ell(T + (46, s * 18, 5), (18, 13, 8)), 4)
            A(ell(T + (36, s * 17, 4), (11, 9, 6)), 2)
            A(trait([tuple(T + (52, s * 4, 14)), tuple(T + (48, s * 22, 18)), tuple(T + (32, s * 38, 10))], [8, 8, 6]), 4)
            A(ell(T + (38, s * 27, -12), (14, 11, 12)), 8)
            A(trait([tuple(T + (56, s * 6, -24)), tuple(T + (50, s * 24, -34)), tuple(T + (40, s * 34, -58))], [9, 9, 5]), 4)      # moustache
        # Casque conique : bandeau, nasal, arete
        r = np.sqrt((w.X - T[0] + 2) ** 2 * .82 + (w.Y - T[1]) ** 2)
        z = w.Z - T[2]
        q = np.maximum(np.maximum(r - np.interp(z, [10, 40, 66, 96], [54, 51, 33, 3]).astype(np.float32), 12 - z), z - 96)
        w.D = np.minimum(w.D, q)
        q = np.maximum(r - 59, np.abs(z - 21) - 9)
        w.D = np.minimum(w.D, q)
        A(box(T + (56, 0, 4), (6, 6, 22), 3), 2)
        A(trait([tuple(T + (52, 0, 28)), tuple(T + (38, 0, 66)), tuple(T + (0, 0, 98))], [7, 7, 6]), 3)
        for s in (-1, 1):
            A(trait([tuple(T + (0, s * 52, 28)), tuple(T + (-2, s * 34, 66)), tuple(T + (-2, 0, 94))], [6, 6, 5]), 3)
            A(box(T + (14, s * 45, -16), (17, 5, 26), 4), 3)  # garde-joues
        # Barbe en meches et trois nattes
        for i in range(15):
            u = (i - 7) / 7
            p = T + (46 - 24 * u * u, u * 40, -40 - 6 * (1 - abs(u)))
            l = 74 * (1 - .45 * abs(u)) * g.uniform(.85, 1.1)
            A(trait([tuple(p), tuple(p + (14, u * 6, -l * .45)), tuple(p + (4, u * 2, -l))], [13, 11, 3]), 3)
        for u in (-1, 0, 1):
            for j in range(7):
                k = T + (58 - abs(u) * 14 + 3 * math.cos(j * 3.14), u * 24 + 4 * math.cos(j * 3.14 + 1), -84 - j * 13 + abs(u) * 14)
                A(ell(k, (12 - j * .5, 12 - j * .5, 9)), 2)
            A(trait([tuple(T + (56 - abs(u) * 14, u * 24, -172 + abs(u) * 14)), tuple(T + (54 - abs(u) * 14, u * 24, -186 + abs(u) * 14))], [15, 13]), 1)
    else:
        # Heaume ferme : fente en croix, couronne de pointes
        q = w.new()
        Z = w.Z - T[2]
        X, Y = w.X - T[0], w.Y - T[1]
        r = np.maximum(np.sqrt((X * .92) ** 2 + (Y * 1.12) ** 2), (np.abs(Y) * .92 + X * .62) * 1.04)      # avant en etrave
        q.D = np.maximum(np.maximum(r - np.interp(Z, [-62, -40, 20, 54, 76], [46, 53, 56, 46, 10]).astype(np.float32), Z - 76), -62 - Z)
        q.D = np.maximum(q.D, -np.maximum(np.maximum(np.abs(Z - 8) - 5.5, np.abs(Y) - 44), 26 - X))
        q.D = np.maximum(q.D, -np.maximum(np.maximum(np.abs(Y) - 4.5, np.abs(Z + 18) - 34), 26 - X))
        for i in range(5):
            for s in (-1, 1):
                q.sub(ell((T[0] + 42, T[1] + s * (14 + (i % 2) * 9), T[2] - 18 - i * 8), (22, 3.4, 3.4)))
        w.D = smin(w.D, np.maximum(np.maximum(r - 40, Z - 60), -70 - Z), 6)
        w.D = np.minimum(w.D, q.D)
        w.D = np.minimum(w.D, np.maximum(r - 60, np.abs(Z - 27) - 7))
        for i in range(9):
            a = i * TAU / 9
            c = np.array((math.cos(a) * 55, math.sin(a) * 49, 30))
            h = 46 if i % 2 == 0 else 30
            A(trait([tuple(T + c), tuple(T + c * (1.08, 1.08, 1) + (0, 0, h * .6)), tuple(T + c * (1.05, 1.05, 1) + (0, 0, h))], [10, 7, 1.5]), 2)
        # Epee plantee, pointe sur le parapet
        E = np.array((112, 104, 0.0))
        t = np.maximum(np.abs(w.X - E[0]) * 1.0 + np.abs(w.Y - E[1]) * .34 - 9.5 - .0 * w.Z, np.abs(w.Y - E[1]) - 21)
        bl = np.maximum(np.maximum(t, w.Z - 258), 134 + np.abs(w.Y - E[1]) * .8 - w.Z)
        w.D = np.minimum(w.D, bl)
        A(box((E[0], E[1], 264), (11, 58, 9), 3), 2)
        for s in (-1, 1):
            A(ell((E[0], E[1] + s * 58, 264), (14, 13, 14)), 3)
        A(trait([(E[0], E[1], 268), (E[0], E[1], 330)], [10, 10]), 2)
        A(ell((E[0], E[1], 342), (17, 17, 15)), 2)
        p = np.array((E[0], E[1], 300))                      # poing ferme sur la fusee
        A(ell(p + (-8, 4, -4), (26, 27, 25)), 8)
        for i in range(4):
            z = 280 + i * 12.5
            A(trait([(p[0] - 14, p[1] - 20, z), (p[0] + 14, p[1] - 17, z), (p[0] + 19, p[1] + 8, z)], [8.5, 8.8, 8]), 2)
        # Cape a plis dans le dos
        for i in range(9):
            u = (i - 4) / 4
            A(trait([(-128, u * 84, 306), (-160 - 10 * math.cos(i * 2), u * 122, 170), (-164, u * 134, 20), (-160, u * 138, -46)], [20, 24, 27, 28]), 10)
    # Col de fourrure
    for i in range(30):
        a = i * TAU / 30 + g.normal() * .08
        for k in (0, 1):
            c = np.array((-58 + math.cos(a) * (62 + k * 16), math.sin(a) * (80 + k * 22), 326 - k * 20 + 8 * math.cos(a) * -1))
            d = np.array((math.cos(a) * 22, math.sin(a) * 26, -30 + g.normal() * 6))
            if (c + d)[0] < 52:
                A(trait([tuple(c), tuple(c + d * .6 + (0, 0, 6)), tuple(c + d)], [16, 12, 3]), 4)
    # Baudrier et grand noeud sur la poitrine
    if v == 0:
        A(trait([(-14, 116, 262), (24, 40, 214), (20, -30, 158), (-20, -104, 96)], [13, 13, 13, 13], flat=((1, 0, .2), .55)), 3)
    A(trait([(-92 + 92 * math.cos(a), 122 * math.sin(a), 84) for a in np.linspace(-2.2, 2.2, 21)], [16] * 21, flat=((0, 0, 1), 1.3)), 3)
    # La pierre : bords casses, fissures, pied rompu
    w.D = np.maximum(w.D, -44 - w.Z)
    w.D = np.maximum(w.D, -181 - w.X)
    for c, r in (((-78, -204, 340), 44), ((-160, 150, 330), 38)) if v == 0 else (((-70, 214, 352), 46), ((-150, -170, 300), 40)):
        w.sub(ell(c, r), 3)
    s = sculpte(w, w.D, "st", 720 + v, 110000, 1.3, 40, .4)
    pans(s, 730 + v, 15.5, .75, 1.5)
    net(s, 34)
    o = [s]
    P = getV(s)                                              # tons : armure plus sombre, visage plus clair
    set_col(s, "tint", np.clip(.45 + .30 * fbm(P / 90, 2, 4) + .15 * (P[:, 2] > 330) - .2 * (P[:, 2] < 120), 0, 1).astype(np.float32))
    # Givre : une barre de glace en travers du visage, coulures dessous
    n = np.array((.0, .52, .85)) if v == 0 else np.array((0, -.48, .88))
    c = T + (40, 0, 8)
    bx = fbm(np.stack(np.broadcast_arrays(w.X, w.Y, w.Z), -1).reshape(-1, 3)[::1] / 22, 3, 9).reshape(w.n) if False else 0
    band = np.abs(plan(w, n, float(n @ c))) - 11.5 - 4 * np.sin(w.Y / 9 + 1) * np.cos(w.Z / 13)
    gi = np.maximum(np.maximum(w.D - 5.5 - 2.0 * np.sin(w.Y / 6) * np.sin(w.Z / 7 + 1), band), np.maximum(T[0] - w.X, T[2] - 74 - w.Z))
    gi = np.maximum(gi, np.abs(w.Y - T[1]) - 66)
    q = w.mesh(np.broadcast_to(gi, w.n).astype(np.float32).copy(), M["glace"], 5000, 0)
    facette(q, 740, 11, (.35, 1.6))
    net(q, 22)
    P = getV(q)
    set_col(q, "tint", np.clip(.5 + fbm(P / 14, 3, 5), 0, 1).astype(np.float32))
    o.append(q)
    pe = Peau([s])
    bas = P[(P[:, 0] > T[0] + 30) & (getN(q)[:, 2] < -.35)]
    for i in range(16):
        if len(bas):
            p = bas[int(g.integers(len(bas)))]
            stalactites(o, p + (2, 0, 2), p + (2, 3, 2), 1, g.uniform(12, 34), 750 + i, .13)
    manteau(o, pe, (-190, 40, -215, 215), (240, 420), 11, 760 + v, 3.6, .36, .66)
    manteau(o, pe, (-10, 60, -56, 56), (380, 470), 7, 762 + v, 2.8, .30, .55)
    manteau(o, pe, (20, 175, -215, 215), (150, 240), 8, 764 + v, 3.2, -.02, .74)
    for i in range(18):                                      # glacons sous les bras et les epaulieres
        y = g.uniform(-190, 190)
        a, nn = pe.pres((g.uniform(20, 120), y, 128))
        if nn[2] < -.3:
            stalactites(o, a, a + (0, 5, 0), 2, g.uniform(18, 60), 770 + i, .10)
    bouquet(o, (-60, -190, 300), 5, 12, 60, 790, .8) if v == 0 else bouquet(o, (-60, -150, 334), 5, 11, 54, 791, .8)
    fini(o, "Geant%d" % v, 4096, -44, cible=(-10, 0, 215), dist=1420, az=-24, el=22, touche=3.4)


# ================================================================== Sol, glace, neige
def dalleg(v):
    """Dalle du tablier gravee d'entrelacs, 260 x 260 x 14 (dessus a z = 14), le creux est pris dans la glace."""
    debut()
    if v == 0:
        b = [noeud(3, 11, 76, 23), noeud(2, 5, 27, 12)]
        f = lambda x, y: sstep(0, 4.5, 112 - np.hypot(x, y))
    elif v == 1:
        b = [noeud(3, 16, 76, 21, 5.0, ph=.0), noeud(1, 4, 30, 9, 2.0)]
        f = lambda x, y: sstep(0, 3.4, 109 - np.maximum(np.abs(x), np.abs(y)))
    else:
        b = [q + (s * 62, 0, 0) for s in (-1, 1) for q in tresse(226, 27, 3)] + [noeud(1, 4, 13.5, 4.5, n=120) + (0, y, 0) for y in (-76, 0, 76)]
        f = lambda x, y: sstep(0, 1.6, 113 - np.abs(y)) * np.maximum(sstep(0, 1.6, 36 - np.abs(np.abs(x) - 62)), sstep(0, 1.6, 23.5 - np.abs(x)) * sstep(0, 1.6, 25 - np.abs(np.mod(y + 38, 76) - 38)))
    o = pose(gravure(259.6, 259.6, b, (6.4, 6.0, 5.4)[v], 3.4, 5.2, 800 + v, 1.62, 54, f, ("st", "mid", "st")[v], 4.5, 3, 5, glace=(.30, .22, .34)[v], lit=1.1), (0, 0, 14))
    pe = Peau(o)
    for i, z in enumerate(((60, 130, 50, 130), (-130, -40, -130, -80), (-130, -70, 60, 130))[: 2 + v % 2]):
        manteau(o, pe, z, (6, 16), 3.0, 810 + v * 4 + i, 3.0, -.06, .4)
    fini(o, "DalleG%d" % v, 2048, cible=(0, 0, 0), dist=560, el=50)


def glacon(v):
    """Stalagmites de glace bleue : 0 touffe de 120, 1 grande de 210, 2 orgue de 320."""
    debut()
    # Glace plus profonde que celle des petits glacons : elle doit se detacher de la neige
    U.M["glace"] = paint("glace_bleue", (.010, .052, .120), (.034, .160, .300), (.150, .390, .590), .018, .16, tint=.65, edge=1.8, cavity=.5, ao=18, bump=.3, bump_scale=.18, emis=.10, genre=None, cool=0, cav_col=(.01, .05, .12), edge_col=(.66, .86, .96))
    U.M["vive"] = paint("glace_vive_bleue", (.040, .210, .390), (.110, .430, .690), (.380, .740, .900), .024, .14, tint=.5, edge=1.3, cavity=.3, ao=8, emis=.50, genre=None, cool=0, edge_col=(.80, .95, 1.0))
    synchro()
    g = rng(850 + v)
    o = []
    H0 = (120, 212, 318)[v]
    if v == 0:
        L = [(0, 0, 21, 120, .05), (24, 22, 15, 84, .3), (-26, 14, 16, 92, .25), (12, -30, 17, 74, .3), (-16, -26, 12, 58, .4), (40, -6, 11, 48, .5), (-44, -8, 10, 44, .5), (4, 44, 11, 50, .5)]
    elif v == 1:
        L = [(0, 0, 31, 212, .04), (32, 26, 22, 146, .18), (-34, 16, 24, 164, .16), (8, -40, 20, 116, .22), (52, -14, 16, 84, .35), (-54, -22, 17, 92, .3), (-18, 50, 15, 74, .4), (36, 62, 12, 50, .5), (70, 20, 10, 40, .5)]
    else:
        L = [(0, 0, 40, 318, .03), (40, 30, 30, 236, .10), (-42, 22, 32, 262, .09), (6, -52, 29, 196, .14), (66, -18, 22, 142, .22), (-70, -24, 24, 160, .2), (-26, 66, 21, 128, .26), (44, 78, 17, 92, .36), (-60, -68, 16, 84, .4), (52, -70, 15, 70, .45), (90, 34, 13, 58, .5)]
    for i, (x, y, r, h, k) in enumerate(L):
        d = np.array((x, y, 0.0)) / (math.hypot(x, y) + 1e-6) * k + g.normal(0, .03, 3)
        d[2] = 1
        ax = d / np.linalg.norm(d)
        o.append(aiguille((x, y, -34), r * 1.12, h + 34, 860 + i + v * 20, ax, "glace", 6 + i % 2, .50, .42))
        if i in (0, 2):                                      # coeur clair visible par une face
            o.append(aiguille((x + r * .42, y - r * .36, -30), r * .62, (h + 30) * .74, 880 + i + v * 20, ax, "vive", 5, .55, .4))
    R = max(math.hypot(x, y) for x, y, *_ in L)
    for i in range(12 + 5 * v):                              # eclats au pied
        a, d = g.uniform(0, TAU), R * g.uniform(.6, 1.35)
        o.append(aiguille((math.cos(a) * d, math.sin(a) * d, -8), g.uniform(3, 8), g.uniform(16, 38), 900 + i + v * 20, (math.cos(a) * .7, math.sin(a) * .7, 1), "glace", 5))
    b = grid_box(3)                                          # neige tassee autour
    bpy.data.objects.remove(b)
    n, m = 26, 72
    r, a = np.meshgrid(np.linspace(.001, 1, n), np.arange(m) * TAU / m, indexing="ij")
    x, y = r * np.cos(a), r * np.sin(a)
    P3 = np.stack([x, y, 0 * x + v], -1).reshape(-1, 3)
    z = (9 + 5 * v) * (1 - r ** 2.2) * (1 + .7 * fbm(P3 * 2.6, 3, 6).reshape(x.shape)) + 2.2 * fbm(P3 * 7, 3, 8).reshape(x.shape) - 16 * r ** 5 - 1
    k = R * 1.42 * (1 + .30 * r * fbm(np.stack([np.cos(a), np.sin(a), 0 * a + v], -1).reshape(-1, 3) * 1.4, 3, 5).reshape(x.shape))
    q = mesh("neige", np.stack([x * k, y * k, z], -1).reshape(-1, 3), [(i * m + j, (i + 1) * m + j, (i + 1) * m + (j + 1) % m, i * m + (j + 1) % m) for i in range(n - 1) for j in range(m)], M["neige"])
    o.append(teinte(q, .5))
    fini(o, "Glacon%d" % v, 1024 if v == 0 else 2048, -36, cible=(0, 0, H0 * .42), dist=(430, 660, 960)[v], el=28)


def congere(v):
    """Congere allongee 260 (Y) x 130 (X) x 45 : dos en pente douce au vent, levre soufflee vers +X."""
    debut()
    g = rng(950 + v)
    nx, ny = 66, 124
    a, b = np.meshgrid(np.linspace(0, 1, nx), np.linspace(-1, 1, ny), indexing="ij")
    P3 = np.stack([a * 1.4, b * 2.2, 0 * a + v * 3], -1).reshape(-1, 3)
    f = fbm(P3 * 1.4, 3, 951 + v).reshape(a.shape)
    w = 65 * np.clip(1 - np.abs(b) ** 2.6, 0, 1) ** .62 * (1 + .16 * np.sin(b * 5 + v * 2))
    cx = (16 * np.sin(b * 2.6 + v * 1.7), 20 * b * b - 8, 13 * np.sin(b * 4.4 + 1))[v]
    x = cx + (a * 2 - 1) * (w + 1.5)
    y = b * 130
    H1 = (1 - np.abs(b) ** 2.2) * (1 + .22 * np.sin(b * 6.1 + v * 2.2)) * (44, 38, 42)[v]
    s0 = .64 + .06 * np.sin(b * 5 + v)
    pr = np.where(a < s0, sstep(0, 1, a / s0) ** 1.15, np.clip((1 - a) / (1 - s0), 0, 1) ** .62)
    z = H1 * pr * (1 + .26 * f) + H1 / 44 * 2.4 * fbm(P3 * 6, 3, 955 + v).reshape(a.shape) + 2.3 * np.sin(a * 26 + 7 * b + 5 * f) * sstep(0, .3, a) * sstep(s0 + .02, s0 - .15, a) - 3 - 4 * (np.abs(a - .5) > .49)
    x = x + np.where(a > s0 - .04, 9 * pr * np.clip((1 - a) / (1 - s0), 0, 1) ** .5 * (1 - np.abs(b) ** 2), 0)      # la levre avance
    q = mesh("neige", np.stack([x, y, z], -1).reshape(-1, 3), [(i * ny + j, (i + 1) * ny + j, (i + 1) * ny + j + 1, i * ny + j + 1) for i in range(nx - 1) for j in range(ny - 1)], M["neige"])
    o = [teinte(q, .5)]
    for i in range(6):                                       # pierres prises dans la neige
        s = g.uniform(14, 34)
        yy = g.uniform(-104, 104)
        o.append(place(caillou(s * 1.2, s, s * .8, 960 + i + v * 9, ("mid", "sd")[i % 2], 14, 3), (g.uniform(8, 48) * (1 if i % 3 else -1), yy, g.uniform(2, 13)), tuple(g.uniform(-30, 30, 3))))
    if v == 0:
        bouquet(o, (24, -58, 8), 6, 8, 48, 970, .8)
    elif v == 1:                                             # une lance oubliee
        o.append(tube([(-18, 10, 6), (6, 28, 46), (30, 46, 86)], [2.4, 2.3, 2.1], 8, M["gris"]))
        o += [aligne(lathe([(.01, 0), (3.6, 0), (4.6, 7), (1.6, 12), (7.2, 18), (.2, 44)], 4, M["fer"], smooth=False), (30, 46, 86), (56, 65, 129))]
    else:
        o.append(place(bloc(46, 34, 20, 975, "st", 12, 5, 2), (30, 40, 4), (24, 18, 30)))
        bouquet(o, (-22, 70, 10), 4, 6, 32, 976, .8)
    fini(o, "Congere%d" % v, 1024, -10, cible=(0, 0, 10), dist=560, el=38)


def rocheg(v):
    """Rochers enneiges : 0 dresse (170 de haut), 1 couche et large."""
    debut()
    U.M["roc"] = paint("pierre_roche", (.036, .042, .060), (.098, .110, .142), (.215, .238, .284), .022, .84, tint=.8, edge=1.4, cavity=1.0, ao=30, bump=.5, bump_scale=.16, edge_col=(.42, .52, .64))
    synchro()
    g = rng(1000 + v)
    o = []
    L = [(0, 0, 60, 130, 120, 190, 8), (58, -52, 26, 104, 92, 110, -12), (-46, 66, 30, 112, 100, 124, 10), (50, 60, 8, 78, 70, 66, 20), (-60, -52, 14, 84, 90, 84, -8), (92, 6, 0, 52, 46, 44, 16)] if v == 0 else \
        [(0, -20, 26, 150, 170, 104, 6), (30, 86, 16, 110, 96, 78, -14), (-34, -96, 14, 100, 84, 72, 12), (78, -44, 4, 62, 60, 46, 22), (76, 40, -2, 44, 40, 34, 10), (-70, 60, 6, 60, 70, 50, 4)]
    for i, (x, y, z, a, b, c, t) in enumerate(L):
        q = banc(a, b, c, 1010 + i + v * 9, "roc", 24, 12)
        facette(q, 1020 + i, 24, (.22, 2.6), .7)
        net(q, 32)
        o.append(place(q, (x, y, z), (g.normal() * 5, t, g.uniform(0, 360))))
    pe = Peau(o)
    manteau(o, pe, (-140, 140, -150, 150), (30, 240) if v == 0 else (18, 200), 12, 1030 + v, 3.8, .9, .60)
    manteau(o, pe, (-140, 140, -150, 150), (6, 30) if v == 0 else (2, 18), 9, 1032 + v, 3.8, .3, .60)
    bouquet(o, (84, -78, -6), 7, 13, 76, 1040 + v, .7, vif=1)
    bouquet(o, (-20, 118, -6), 4, 10, 50, 1042 + v, .7)
    for i in range(9):
        a, nn = pe.pres((g.uniform(40, 100), g.uniform(-100, 100), g.uniform(50, 100) * (1 if v == 0 else .6)))
        if nn[2] < .1:
            stalactites(o, a, a + (0, 6, 0), 2, g.uniform(12, 34), 1050 + i, .12)
    fini(o, "RocheG%d" % v, 2048, cible=(0, 0, 60 if v == 0 else 34), dist=840 if v == 0 else 740, el=34)


# ================================================================== Sapins (peints par sommet)
def sapin(v):
    """Sapin tordu par le vent, charge de neige : 500, 650 et 800 de haut. Couleur par sommet, vent dans l'alpha."""
    reset()
    g = rng(1100 + v)
    Ht, Lm, vent = (510, 655, 800)[v], (150, 172, 196)[v], (.6, 2.3, -1.2)[v]
    VV, FF, CC, AA = [], [], [], []

    def pousse(P, F, C, A):
        n = sum(len(q) for q in VV)
        VV.append(np.asarray(P, float))
        FF.extend([tuple(int(k) + n for k in f) for f in F])
        CC.append(np.broadcast_to(np.asarray(C, float), (len(P), 3)).copy())
        AA.append(np.broadcast_to(np.asarray(A, float), (len(P),)).copy())
    z = np.linspace(-40, Ht, 40)
    u = np.clip(z / Ht, 0, 1)
    tx = (34 * np.sin(u * 5.2 + v) * u ** .7 + 58 * math.cos(vent) * u ** 1.8) * (.8 + .2 * v)
    ty = (30 * np.cos(u * 4.6 + v * 2) * u ** .7 + 58 * math.sin(vent) * u ** 1.8) * (.8 + .2 * v)
    ty -= ty[0]
    tx -= tx[0]
    T = np.stack([tx, ty, z], 1)
    R = (15 + 3.4 * v) * (1 - u) ** .82 + 1.6 + 13 * np.exp(-np.clip(z + 40, 0, 999) / 26)
    M["root"] = vc_mat()
    t = racine(T, R, 1101 + v, "root", .012)
    P, Nn = getV(t), getN(t)
    b = np.clip(.5 + .8 * fbm(P / (9, 9, 40), 4, 3), 0, 1)[:, None]
    C = np.array((.020, .016, .018)) * (1 - b) + np.array((.110, .082, .074)) * b
    nv = sstep(.10, .62, Nn @ np.array((math.cos(vent + 3.1) * .8, math.sin(vent + 3.1) * .8, .6)) + .4 * fbm(P / 22, 3, 7))[:, None]      # neige plaquee du cote du vent
    C = C * (1 - nv * .85) + np.array((.60, .69, .81)) * nv * .85
    pousse(P, [tuple(p.vertices) for p in t.data.polygons], C, 0)
    bpy.data.objects.remove(t)
    for i in range(6):                                       # racines apparentes
        a = i * TAU / 6 + g.normal() * .3
        l = g.uniform(42, 74)
        q = racine(echine([(math.cos(a) * 8, math.sin(a) * 8, 26), (math.cos(a) * l * .5, math.sin(a) * l * .5, 6), (math.cos(a + .3) * l, math.sin(a + .3) * l, -18)], 20), np.linspace(10, 3, 20), 1110 + i, "root")
        P = getV(q)
        b = np.clip(.5 + .8 * fbm(P / 9, 3, 3), 0, 1)[:, None]
        pousse(P, [tuple(p.vertices) for p in q.data.polygons], np.array((.020, .016, .018)) * (1 - b) + np.array((.105, .080, .072)) * b, 0)
        bpy.data.objects.remove(q)
    neige0, neige1 = np.array((.42, .53, .70)), np.array((.80, .87, .93))
    niv = (11, 13, 15)[v]
    for i in range(niv):
        k = i / (niv - 1)
        zz = Ht * (.17 + .79 * k ** .92)
        nb = int(round(7 - 3 * k))
        for j in range(nb):
            a = i * 1.1 + j * TAU / nb + g.normal() * .22
            L = Lm * (1 - k) ** .78 * g.uniform(.72, 1.15) * (1 + .38 * math.cos(a - vent)) + 16
            if g.random() < .10 and k < .7:
                continue                                     # branches perdues
            o0 = np.array([np.interp(zz + g.normal() * 9, z, T[:, q]) for q in range(3)])
            d = np.array((math.cos(a), math.sin(a), 0))
            s = np.linspace(0, 1, 9)
            tomb = .30 + .22 * (1 - k)
            S = o0 + d * (L * s)[:, None] + np.stack([0 * s, 0 * s, L * (.10 * s - tomb * s ** 1.7 + .20 * s ** 5)], 1) + np.array((math.cos(vent), math.sin(vent), 0)) * (L * .20 * s ** 2)[:, None]
            Tg = np.gradient(S, axis=0)
            Tg /= np.linalg.norm(Tg, axis=1)[:, None]
            lat = np.cross((0, 0, 1.0), Tg)
            lat /= np.linalg.norm(lat, axis=1)[:, None]
            # Bois de la branche
            n0 = [S + np.array((0, 0, 1.0)) * (2.6 * (1 - s) + .5)[:, None], S + lat * (2.6 * (1 - s) + .5)[:, None], S - lat * (2.6 * (1 - s) + .5)[:, None]]
            pousse(np.concatenate(n0), [(q * 9 + e, q * 9 + e + 1, ((q + 1) % 3) * 9 + e + 1, ((q + 1) % 3) * 9 + e) for q in range(3) for e in range(8)], (.050, .038, .036), .15)
            # Rameaux d'aiguilles : lames dentees qui pendent de part et d'autre
            teint = np.array(((.018, .062, .062), (.026, .076, .060), (.016, .050, .062))[int(g.integers(3))]) * g.uniform(.85, 1.25)
            nr = int(np.clip(L / 9.5, 5, 17))
            for e in range(nr + 1):
                q = .10 + .90 * e / nr
                p = np.array([np.interp(q, s, S[:, c]) for c in range(3)])
                tg = np.array([np.interp(q, s, Tg[:, c]) for c in range(3)])
                la = np.array([np.interp(q, s, lat[:, c]) for c in range(3)])
                for sg in ((-1, 1) if e < nr else (0,)):
                    l = (L * .40 * (1 - q) ** .7 * (.4 + 1.2 * q ** .5) + 13) * g.uniform(.8, 1.2)
                    dd = la * sg * g.uniform(.75, 1.0) + tg * g.uniform(.55, .85) + np.array((0, 0, -.32 + g.normal() * .12))
                    dd /= np.linalg.norm(dd)
                    w = np.cross(dd, (0, 0, 1.0))
                    w /= np.linalg.norm(w) + 1e-9
                    ns = 7
                    r = np.linspace(0, 1, ns)
                    c = p + dd * (l * r)[:, None] + np.stack([0 * r, 0 * r, -l * .30 * r ** 2], 1)
                    la_ = (6.4 + l * .10) * np.array([.35, 1, .52, .92, .44, .62, .03]) * g.uniform(.85, 1.15)
                    V = np.concatenate([c + (0, 0, 1.6), c - w * la_[:, None] + dd * 3.4 - (0, 0, 2.6), c + w * la_[:, None] + dd * 3.4 - (0, 0, 2.6)])
                    F = [(f, f + 1, ns + f + 1, ns + f) for f in range(ns - 1)] + [(f + 1, f, 2 * ns + f, 2 * ns + f + 1) for f in range(ns - 1)]
                    cl = teint * (.70 + .85 * r[:, None])
                    sn = np.clip(1.25 - r * 2.2 + g.normal() * .35, 0, 1)[:, None] * (.9 if g.random() < .60 else .15)
                    C = np.concatenate([cl * (1 - sn) + neige1 * .92 * sn, cl * .80 * (1 - sn * .45) + neige0 * sn * .45, cl * .80 * (1 - sn * .45) + neige0 * sn * .45])
                    pousse(V, F, C, np.tile(.35 + .65 * r, 3) * (.4 + .6 * q))
            # Coussin de neige sur le dos de la branche
            if L > 26 and g.random() < .88:
                ns, nc = 11, 7
                a0, a1 = g.uniform(.10, .22), g.uniform(.72, .98)
                r = np.linspace(a0, a1, ns)
                c = np.stack([np.interp(r, s, S[:, q]) for q in range(3)], 1)
                la = np.stack([np.interp(r, s, lat[:, q]) for q in range(3)], 1)
                pr = np.sin(np.linspace(.0, math.pi, ns)) ** .55
                wd = (L * .105 + 6) * pr * (1 + .28 * np.sin(np.arange(ns) * 2.1 + i + j))
                ang = np.linspace(-1, 1, nc)
                V = (c[:, None] + la[:, None] * (wd[:, None] * ang[None])[..., None] + np.array((0, 0, 1.0)) * ((3.2 + L * .035) * pr[:, None] * np.sqrt(np.clip(1 - ang ** 2, 0, 1))[None] - 2.0 * np.abs(ang)[None] ** 3 * 3 + 1.2)[..., None]).reshape(-1, 3)
                F = [(x * nc + y, (x + 1) * nc + y, (x + 1) * nc + y + 1, x * nc + y + 1) for x in range(ns - 1) for y in range(nc - 1)]
                kk = np.clip(1.05 - np.abs(np.tile(ang, ns)) ** 2.2 * .95, 0, 1)[:, None]
                pousse(V, F, neige0 * (1 - kk) + neige1 * kk, .12 + .2 * np.repeat(r, nc))
    # Pointe du sommet
    c = T[-1]
    for e in range(7):
        a = e * TAU / 7
        r = np.linspace(0, 1, 5)
        d = np.array((math.cos(a) * .55, math.sin(a) * .55, 1.0 if e else 2.0))
        d /= np.linalg.norm(d)
        w = np.cross(d, (math.cos(a + 1), math.sin(a + 1), 0))
        P = c - (0, 0, 14) + d * (r * 34)[:, None]
        la_ = np.array([2, 5, 3, 3.4, .1])
        pousse(np.concatenate([P - w * la_[:, None], P + w * la_[:, None]]), [(f, f + 1, 5 + f + 1, 5 + f) for f in range(4)], np.tile(np.array((.026, .076, .064)) * (1 - r[:, None] * .75) + neige1 * r[:, None] * .75, (2, 1)), .8)
    V, C, A = np.concatenate(VV), np.concatenate(CC), np.concatenate(AA)
    # Ombre interieure : plus sombre pres du tronc et sous les branches hautes
    ax = np.stack([np.interp(V[:, 2], z, T[:, 0]), np.interp(V[:, 2], z, T[:, 1])], 1)
    r = np.linalg.norm(V[:, :2] - ax, axis=1) / (Lm * np.clip(1 - V[:, 2] / Ht, .08, 1) ** .8 + 12)
    C = C * (.50 + .55 * sstep(.05, .85, r))[:, None] * np.where(C[:, :1] > .3, 1.05, 1)
    plante("Sapin%d" % v, [(V, FF, np.clip(C, 0, .95), A)], Ht * .46, Ht * 2.35, .35)


# ================================================================== Chaine, bannieres, forge, remede
def chaine():
    """Grosse chaine tendue : 400 (Y), pivot dans l'axe des maillons (z = 0 au milieu de la chaine), se raccorde bout a bout."""
    debut()
    o = []
    g = rng(1200)
    pas_, r = 50.0, 7.2
    for i in range(8):
        y = -175 + i * pas_
        L, W = pas_ / 2 + r + 6.4 - r, 15.5                   # demi-longueur et demi-largeur de l'axe du fer
        q = np.linspace(0, TAU, 49)
        P = np.stack([0 * q, np.sign(np.cos(q)) * (L - W) + np.cos(q) * W, np.sin(q) * W], 1)
        P[np.abs(np.cos(q)) < 1e-6, 1] = 0
        a = math.radians((90 if i % 2 else 0) + g.normal() * 5)
        P = np.stack([-P[:, 2] * math.sin(a), P[:, 1] + y, P[:, 2] * math.cos(a)], 1)
        m = tube(P, r * (1 + .10 * np.cos(q * 2) ** 2), 14, M["fer"])
        V = getV(m)
        setV(m, V + getN(m) * (fbm(V / 9, 4, i) * .7 - 1.6 * np.clip(fbm(V / 14 + 4, 3, i + 9) - .35, 0, 1))[:, None])
        facette(m, 1210 + i, 7, (.12, .5))
        o.append(teinte(net(m, 40), g.uniform(.2, .8)))
    pe = Peau(o)
    manteau(o, pe, (-26, 26, -200, 200), (-4, 40), 5.5, 1220, 2.2, .45, .45)
    for i in range(24):
        a, nn = pe.pres((g.uniform(-14, 14), g.uniform(-190, 190), -30))
        stalactites(o, a + (0, 0, 1.5), a + (0, 2, 1.5), 1, g.uniform(8, 34), 1230 + i, .13)
    fini(o, "Chaine", 1024, -200, cible=(0, 0, 0), dist=780, el=30)


def banniere(v):
    """Etendard dechire sur sa hampe, couleur d'equipe. 0 : gonfalon pendu a une traverse (face +X), 330 de haut. 1 : flamme fendue, claquee vers +Y."""
    debut()
    # Laine lourde, sans les craquelures du tissu ordinaire
    U.M["cloth"] = paint("tissu_etendard", (.15, .15, .15), (.36, .36, .36), (.60, .60, .60), .045, .9, team=1, streak=(1, 1, .22), edge=.7, cavity=.85, ao=16, bump=.5, bump_scale=.5, cool=0, cav_col=(.05, .05, .05), genre=None)
    synchro()
    g = rng(1300 + v)
    o = []
    for i in range(6):                                       # cairn qui tient la hampe
        a = i * TAU / 6 + g.normal() * .2
        s = g.uniform(30, 42)
        o.append(place(bloc(s, s * .8, s * .9, 1301 + i + v * 9, ("mid", "sd", "st")[i % 3], 9, 4, 2), (math.cos(a) * 28, math.sin(a) * 28, -12), (g.normal() * 12, g.normal() * 12, math.degrees(a))))
    o.append(place(bloc(40, 40, 46, 1310 + v, "sd", 9, 4, 2), (0, 0, -40)))
    pk = (6 if v else 0, 5 if v else 0)
    top = np.array((pk[0] * 3.0, pk[1] * -4.0, 322.0))
    o.append(tube(echine([(0, 0, -30), (top[0] * .2, top[1] * .2, 80), (top[0] * .55, top[1] * .55, 190), tuple(top)], 30), np.linspace(5.4, 3.8, 30), 10, M["brun"], wob=.3, seed=v))
    for z in (60, 150, 240):
        c = top * (z / 322) * (1, 1, 0) + (0, 0, z)
        o.append(place(lathe([(6.4, -5), (7.4, -4), (7.4, 4), (6.4, 5)], 12, M["bronze"], cap=False), tuple(c)))
    o.append(place(lathe([(.01, 0), (5, 0), (8, 5), (4, 11), (10.5, 20), (.2, 48)], 4, M["fer"], smooth=False), tuple(top - (0, 0, 4)), (0, 0, 45)))
    nu, nv = 150, 260
    if v == 0:
        LY, LZ = 108.0, 196.0
        z0 = 288.0

        def drap(u, w):
            """u : -0,5 a 0,5 en largeur ; w : 0 en haut, 1 en bas."""
            u, w = np.asarray(u, float), np.asarray(w, float)
            y = u * LY * (1 - .10 * w) + 7 * np.sin(w * 4 + 1) * w
            x = 13 + 9 * np.sin(u * 9.5 + w * 2.2) * (.35 + w) + 13 * np.sin(w * 4.4 + u * 2) * w + 16 * w ** 2
            return np.stack([x, y, z0 - LZ * w - 5 * np.sin(u * math.pi * 3) ** 2 * (1 - w)], -1)
        o.append(madrier((11, -66, 291), (11, 66, 291), 8, 8, 1320, "brun", (1, 0, 0), usure=1))
        o += [place(lathe([(.01, -7), (6, -6), (7.4, 0), (5, 6), (.01, 12)], 10, M["bronze"]), (11, s * 68, 291), (-90 * s, 0, 0)) for s in (-1, 1)]
        q = np.linspace(0, TAU, 25)
        o.append(tube(np.stack([5.5 + np.cos(q) * 11, np.sin(q) * 6.6, 291 + np.sin(q) * 6], 1), [1.6] * 25, 6, M["root"]))
        for u in np.linspace(-.46, .46, 6):
            q = np.linspace(0, TAU, 17)
            o.append(tube(np.stack([11.5 + np.cos(q) * 6.2, u * LY + 0 * q, 289 + np.sin(q) * 7], 1), [1.3] * 17, 5, M["root"]))
        bas = lambda u: .80 + .16 * np.abs(u * 2) ** 1.0 * -1 + .10 * np.sin(u * 21) + .07 * np.sin(u * 47 + 1) + .10
        dech = [(-.18, 1.0, .52, .035), (.24, 1.0, .60, .05), (.40, 1.0, .74, .04)]
        trous_ = [(.17, .44, .055, .040), (-.30, .66, .05, .03)]
    else:
        LY, LZ = 176.0, 108.0
        z0 = 300.0

        def drap(u, w):
            """w : le long du vol (0 a la hampe) ; u : en hauteur."""
            u, w = np.asarray(u, float), np.asarray(w, float)
            c = top * ((z0 + (u - .5) * LZ) / 322)[..., None] * (1, 1, 0)
            y = 4 + w * LY * .96
            x = 17 * np.sin(w * 7.4 + u * 1.6) * w ** .8 + 6 * np.sin(w * 15 + u * 5) * w
            z = z0 + (u - .5) * LZ * (1 - .18 * w) - 34 * w ** 1.6 + 6 * np.sin(w * 9 + 2) * w
            return np.stack([x, y, z], -1) + c
        bas = lambda u: 1.0 - .46 * np.clip(1 - np.abs(u) / .16, 0, 1) - .10 * np.abs(np.sin(u * 23)) + .05 * np.sin(u * 51) - .05
        dech = [(.33, 1.0, .62, .04), (-.36, 1.0, .55, .04)]
        trous_ = [(.20, .42, .05, .05), (-.24, .30, .035, .04)]
        for u in (-.44, -.16, .14, .44):
            c = drap(np.array(u), np.array(0.0))
            q = np.linspace(0, TAU, 17)
            o.append(tube(np.stack([c[0] + np.cos(q) * 7, c[1] - 5 + np.sin(q) * 7, c[2] + 0 * q], 1), [1.4] * 17, 5, M["root"]))
    U_, W_ = np.meshgrid(np.linspace(-.5, .5, nu), np.linspace(0, 1, nv), indexing="ij")
    fin = bas(U_) + .02 * fbm(np.stack([U_ * 30, W_ * 30, 0 * U_], -1).reshape(-1, 3), 2, 3).reshape(U_.shape)
    W2 = np.minimum(W_, fin)
    P = drap(U_, W2)
    mort = W_ > fin + .012
    for a, h, b, l in dech:
        mort |= (np.abs(U_ - a - .02 * np.sin(W_ * 30)) < l * np.clip((W_ - b) / (h - b), 0, 1)) & (W_ > b)
    for a, b, ra, rb in trous_:
        mort |= ((U_ - a) / ra) ** 2 + ((W_ - b) / rb) ** 2 < 1 + .5 * np.sin(np.arctan2(W_ - b, U_ - a) * 5)
    F = [(i * nv + j, i * nv + j + 1, (i + 1) * nv + j + 1, (i + 1) * nv + j) for i in range(nu - 1) for j in range(nv - 1) if not (mort[i, j] or mort[i + 1, j] or mort[i, j + 1] or mort[i + 1, j + 1])]
    q = mesh("drap", P.reshape(-1, 3), F, M["cloth"])
    b_ = bmesh.new()
    b_.from_mesh(q.data)
    bmesh.ops.delete(b_, geom=[k for k in b_.verts if not k.link_faces], context="VERTS")
    b_.to_mesh(q.data)
    b_.free()
    apply_mod(q, "SOLIDIFY", thickness=1.6, offset=0)
    q.data.polygons.foreach_set("use_smooth", [True] * len(q.data.polygons))
    o.append(q)
    # Noeud brode et galon, en bronze
    e = 1e-3
    B_ = [noeud(2, 5, .23, .10, n=200)]
    for b in B_:
        for sg in (-1, 1):
            c = b.copy()
            if v == 0:
                uu, ww = c[:, 0] * 1.05, .40 + c[:, 1] * .60
            else:
                uu, ww = c[:, 0] * 1.0, .30 + c[:, 1] * .62
            K = drap(uu, ww)
            n = np.cross(drap(uu + e, ww) - K, drap(uu, ww + e) - K)
            n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12
            K = K + n * (sg * (1.5 + .5 * c[:, 2:3]))
            t = tube(K, [2.5] * len(K), 6, M["bronze"])
            o.append(t)
    if v == 0:
        for u in (-.47, .47):
            w = np.linspace(.03, float(bas(np.array(u))) - .05, 40)
            for sg in (-1, 1):
                o.append(tube(drap(np.full(40, u), w) + (sg * 1.4, 0, 0), [1.8] * 40, 5, M["bronze"]))
    pe = Peau(o[:7])
    manteau(o, pe, (-60, 60, -60, 60), (4, 60), 7, 1340 + v, 3.2, .5, .5)
    if v == 0:
        manteau(o, Peau([q for q in o if q.name.startswith("latte")]), (4, 20, -66, 66), (280, 300), 5, 1342, 2.2, .7)
        stalactites(o, (11, -60, 287), (11, 60, 287), 9, 16, 1345, .10)
    fini(o, "Banniere%d" % v, 2048, cible=(4, 40 if v else 0, 170), dist=960, az=-24, el=20)


def forge():
    """Forge froide de marchand : 420 (Y) x 320 (X) x 300, ouverte vers +X. Mur du fond et retours de pierre, auvent en appentis, enclume devant."""
    debut()
    g = rng(1400)
    o = []
    X0, Y1 = -155, 205
    o += pose(mur(410, 196, 36, 1401, (), lambda y: 196 - 40 * max(0, y - 330) / 80, hc=36, lc=70), (X0 + 36, -Y1, 0))
    o += pose(mur(170, 150, 34, 1402, (), lambda y: 150 - max(0, y - 70) * .8, hc=36, lc=62), (X0 + 172, -Y1 + 34, 0), (0, 0, 90))
    o += pose(mur(150, 110, 34, 1403, (), lambda y: 110 - max(0, y - 60) * .7, hc=36, lc=62), (X0 + 2, Y1 - 34, 0), (0, 0, -90))
    for i in range(20):                                      # sol dalle
        a, b = divmod(i, 5)
        o.append(vecu(place(taille(74, 78, 46, 1410 + i, M[("sd", "mid", "sd", "st")[int(g.integers(4))]], 9, 4, 1.4), (-112 + a * 76, -164 + b * 82, -40)), 1410 + i, 2.0, .012, .3, 1.4))
    # Charpente de l'appentis : haut devant, bas derriere
    xa, za, xb, zb = 26, 282, -160, 212
    d = np.array((xb - xa, 0, zb - za), float)
    Lp = np.linalg.norm(d)
    d /= Lp
    for y in (-184, 0, 184):
        o.append(madrier((xa - 14, y, -30), (xa - 14, y + g.normal() * 3, za - 8), 20, 20, 1440 + y, "brun"))
        o.append(place(taille(34, 34, 16, 1444 + y, M["mid"], 9, 4, 1.2), (xa - 14, y, 4)))
        o.append(madrier((xa - 14, y, za - 66), (xa + 34, y, za - 16), 11, 12, 1448 + y, "brun", (0, 1, 0)))
        for s in (-1, 1):
            if abs(y + s * 50) < 190:
                o.append(madrier((xa - 14, y, za - 66), (xa - 14, y + s * 52, za - 16), 11, 12, 1452 + y + s, "brun", (1, 0, 0)))
    o.append(madrier((xa - 14, -218, za - 10), (xa - 14, 218, za - 10), 20, 20, 1460, "brun"))
    o.append(madrier((xb + 22, -212, zb - 14), (xb + 22, 212, zb - 14), 18, 18, 1461, "brun"))
    for i in range(8):
        y = -196 + i * 56
        p = np.array((xa + 34, y, za + 14))
        o.append(madrier(p, p + d * (Lp + 44), 11, 13, 1465 + i, "brun", (0, 1, 0)))
    trou = lambda a, b, r: ((a - 330) / 42) ** 2 + ((b - 120) / 34) ** 2 < 1 or r.random() < .02
    U.M["ardoise"] = paint("bardeau_bois", (.026, .028, .036), (.082, .086, .100), (.200, .206, .224), .05, .86, tint=1.0, edge=1.5, cavity=.95, ao=10, bump=.6, bump_scale=.4, edge_col=(.45, .54, .64))
    synchro()
    toit = []
    bardeaux(toit, (xa + 40, -216, za + 24), (0, 1, 0), d, 15, int((Lp + 44) / 27), 28.8, 27, 1475, trou, ep=5)
    o += toit
    # Foyer eteint dans l'angle : manteau de pierre, hotte de fer, braises mourantes
    fy = -118
    f = []
    rangee(f, 52, -58, 58, 0, 34, 104, 56, 1480, ("mid", "sd"), 1.2, 9)
    rangee(f, 50, -58, 58, 34, 28, 100, 40, 1484, ("sd", "mid", "st"), 1.2, 8)
    f = [q for q in f]
    f.append(place(taille(108, 122, 11, 1488, M["st"], 13, 4, 1.6), (0, 0, 61)))
    f.append(place(taille(62, 74, 3, 1489, M["void"], 6, 1, 0, 0), (6, 0, 71)))
    for i in range(38):
        a, r = i * 2.4, 5 * math.sqrt(i)
        f.append(place(caillou(12, 10, 9, 1490 + i, "sd", 12, 2), (6 + math.cos(a) * r * .9, math.sin(a) * r * 1.1, 75), (i * 40, i * 25, i * 70)))
    f.append(place(lathe([(.01, 0), (20, 0), (12, 2.4), (.01, 3.4)], 18, M["fire"]), (6, 0, 74)))
    h = lathe([(62, 120), (64, 126), (30, 178), (24, 190), (24, 262)], 4, M["fer"], smooth=False, cap=False)
    P = getV(h) @ rot(0, 0, 45).T
    setV(h, P * (.92, 1.05, 1))
    apply_mod(h, "SOLIDIFY", thickness=3, offset=-1)
    f.append(teinte(h, .4))
    o += pose(f, (X0 + 88, fy, 4))
    # Enclume sur billot
    b = lathe([(.01, 0), (27, 0), (28, 6), (25, 30), (26, 52), (.01, 53)], 22, M["brun"])
    P = getV(b)
    setV(b, P + getN(b) * (fbm(P / (6, 6, 30), 3, 3) * 1.6)[:, None])
    en = [b]
    v = Vol((-22, -58, 48), (22, 50, 98), 1.0)
    F = np.minimum(np.maximum(np.maximum(np.abs(v.X) - 9, np.abs(v.Y) - 14), np.abs(v.Z - 68) - 12), np.maximum(np.maximum(np.abs(v.X) - 15, np.abs(v.Y) - 22), np.abs(v.Z - 55.5) - 4))
    F = smin(F, np.maximum(np.maximum(np.abs(v.X) - 11.5, np.abs(v.Y - 6) - 30), np.abs(v.Z - 85) - 7.5), 4)
    F = smin(F, trait([(0, -22, 85), (0, -40, 86), (0, -54, 89)], [9.5, 6, 1.4])[0](v.X, v.Y, v.Z), 3)
    en.append(sculpte(v, F, "fer", 1530, 5000, .35, 7))
    en += [place(q, (4, 6, 95), (90, 0, 66)) for q in (tube([(0, 0, 0), (0, 0, 46)], [2.2, 2.0], 8, M["brun"]),)]
    en.append(place(taille(11, 27, 12, 1532, M["fer"], 7, 2.4, .6), (-16, 0, 93), (0, 0, -24)))
    o += pose(en, (82, -56, 5), (0, 0, 24))
    # Comptoir, coffre, armes, tonneau
    o += [madrier((74, 74, 78), (78, 196, 78), 46, 7, 1540, "brun", (1, 0, 0)), madrier((100, 72, 78), (104, 198, 78), 9, 9, 1541, "gris", (1, 0, 0))]
    for y in (84, 186):
        for x in (60, 94):
            o.append(madrier((x, y, 0), (x, y, 76), 9, 9, 1545 + x + y, "brun"))
    for i, (y, a) in enumerate(((98, 12), (128, -8), (156, 20))):
        L = H.epee() if False else None
        q = [aligne(lathe([(.01, 0), (2.4, 0), (4.4, 3), (4.0, 44), (.2, 58)], 4, M["fer"], smooth=False), (0, 0, 0), (0, 0, 1))]
        P = getV(q[0])
        setV(q[0], P * (1, .30, 1))
        q += [taille(4, 18, 4, 1550 + i, M["bronze"], 6, 1.2, 0, 0), place(tube([(0, 0, -15), (0, 0, 0)], [1.9, 1.9], 7, M["root"]), (0, 0, 0))]
        o += pose(pose(q, (0, 0, 0), (0, 84, 0)), (58, y, 86), (0, 0, a))
    for i, (x, y) in enumerate(((-96, 60), (-104, 108), (-60, 88))):
        t = lathe([(.01, 0), (19, 0), (24, 14), (26, 30), (24, 47), (19, 60), (17, 60), (17, 57), (.01, 57)], 22, M["brun"])
        P = getV(t)
        a = np.arctan2(P[:, 1], P[:, 0])
        P[:, :2] *= (1 - .02 * (np.abs(np.sin(a * 7)) < .18))[:, None]
        setV(t, P)
        o.append(place(teinte(t, g.uniform(.2, .8)), (x, y, 5), (0, 0, i * 30)))
        for z in (14, 46):
            q = np.linspace(0, TAU, 25)
            o.append(latte(np.stack([x + np.cos(q) * 25.4, y + np.sin(q) * 25.4, 0 * q + 5 + z], 1), 5, 1.8, 1560 + i, "fer", (0, 0, 1), usure=.3))
    # Marteau d'enseigne pendu a l'auvent
    ens = [madrier((0, 0, 0), (0, 0, -52), 6, 6, 1570, "brun"), place(taille(18, 44, 18, 1571, M["bronze"], 9, 4, 1), (0, 0, -68))]
    o += pose(ens, (xa + 36, 96, za - 30), (6, 0, 0)) + H.chaine((xa + 36, 96, za - 6), (xa + 36, 96, za - 30), 3.2, "fer")
    pe = Peau([q for q in o if len(q.data.vertices) > 12])
    pn = (0, 0, 1)
    manteau(o, pe, (-220, 74, -222, 222), (175, 320), 13, 1580, 4.6, .55, .55)
    manteau(o, pe, (70, 150, -205, 205), (-4, 30), 6, 1581, 4.2, .15, .6)
    manteau(o, pe, (-160, 40, 160, 210), (60, 130), 9, 1582, 3.8, .9, .6)
    stalactites(o, (xa + 38, -210, za + 12), (xa + 38, 210, za + 12), 44, 46, 1583)
    bouquet(o, (118, 180, 4), 6, 9, 48, 1590, .8)
    fini(o, "Forge", 4096, cible=(-10, 0, 120), dist=1180, az=-26, el=30, touche=3.2)


def remede():
    """Relique de soin a ramasser : coupe de glace pleine de lumiere, 70 x 70 x 80."""
    debut()
    g = rng(1700)
    o = []
    for q in ring(0.01, 1, 1, 0, 0, M["st"], 1) if False else ():
        o.append(q)
    for i in range(7):                                       # couronne de pierre basse
        o.append(courbe(16, 34, i * 360 / 7 + 2, (i + 1) * 360 / 7 - 2, -14, 7, ("st", "mid")[i % 2], 1701 + i, 9, 2.6, .5, .6))
    o.append(place(lathe([(.01, 0), (19, 0), (19, 4), (.01, 5)], 14, M["mid"], smooth=False), (0, 0, 1)))
    pied = [aiguille((math.cos(a) * 6, math.sin(a) * 6, 4), 5.2, 26, 1710 + i, (math.cos(a) * -.05, math.sin(a) * -.05, 1), "glace", 5, .8, .2) for i, a in enumerate(np.arange(5) * TAU / 5)]
    o += pied
    # Coupe : huit petales de glace a pans
    for i in range(8):
        a = i * TAU / 8 + .2
        h = 38 if i % 2 == 0 else 29
        d = np.array((math.cos(a), math.sin(a), 0))
        t = np.array((-d[1], d[0], 0))
        P = []
        for z, r, w, e in ((24, 6, 6, 4), (33, 19, 10, 4.5), (45, 27, 11.5, 4), (24 + h, 30, 7, 2.6), (30 + h * 1.18, 33, 1.2, .8)):
            P += [d * r + t * w + (0, 0, z), d * r - t * w + (0, 0, z), d * (r + e * .4) + (0, 0, z - e), d * (r - e) + t * w * .6 + (0, 0, z + 1), d * (r - e) - t * w * .6 + (0, 0, z + 1)]
        b1 = [P[k] for k in range(0, 15)]
        b2 = [P[k] for k in range(10, 25)]
        o += [teinte(enveloppe(b1, "glace"), .35 + .3 * (i % 2)), teinte(enveloppe(b2, "glace"), .75 + .2 * (i % 2))]
    # Lumiere : nappe et flamme douce en trois gouttes
    q = lathe([(.01, 47), (12, 46.5), (21, 44), (22, 40), (.01, 38)], 26, M["soin"])
    P = getV(q)
    P[:, 2] += 1.6 * np.sin(P[:, 0] / 4) * np.cos(P[:, 1] / 4)
    setV(q, P)
    o.append(q)
    for x, y, z, r, h in ((0, 0, 47, 8.4, 32), (9, 5, 45, 4.6, 17), (-7, 8, 45, 4.0, 14), (-2, -10, 45, 4.4, 16)):
        a = np.linspace(0, 1, 13)
        rr = r * np.sin(np.pi * a ** .62) ** .9 + .05
        o.append(place(lathe(list(zip(rr, a * h)), 12, M["soin"]), (x, y, z)))
    q = np.linspace(0, TAU, 33)
    o.append(latte(np.stack([np.cos(q) * 11, np.sin(q) * 11, 0 * q + 25], 1), 5, 3, 1730, "bronze", (0, 0, 1), usure=.5))
    pe = Peau(o[:8])
    manteau(o, pe, (-38, 38, -38, 38), (0, 12), 3.4, 1740, 1.7, .25)
    bouquet(o, (25, -18, 2), 4, 3.4, 18, 1741, .8)
    bouquet(o, (-22, 20, 2), 4, 3.2, 16, 1742, .8)
    fini(o, "Remede", 1024, -16, cible=(0, 0, 36), dist=260, el=30)


if __name__ == "__main__":
    KV.lance(globals())
