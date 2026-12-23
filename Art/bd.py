"""La patte graphique du jeu : illustration peinte, entre la bande dessinee et les visuels de Valorant et League of Legends.

1. Les volumes sont tailles en grands plans francs (tailler, plans) : jamais de surface molle.
2. La lumiere est peinte dans la couleur : trois ou quatre tons nets, ombres violettes, lumieres chaudes, ombres portees.
3. Par-dessus : traits d'encre dans les creux, touches claires cassees sur les aretes, hachures a la limite de l'ombre, reflets decoupes.
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import atelier as AT
import blib
import peintre
from heros3 import *
from peintre import fond, norme, remplit, ss

GR = peintre.GR
PEAU = .83                      # signature de la peau dans la passe "doux"


# ------------------------------------------------------------------ 1. Taille en plans
def _plans(V, F, s, force=1.0, w=1.15, seed=1, tours=9, borne=.55):
    """Regroupe les faces par position et orientation, puis rabat chaque sommet sur les plans de ses faces : les aretes naissent aux intersections."""
    V0 = np.asarray(V, float)
    V = V0.copy()
    F = np.asarray(F)
    q = F.shape[1]
    A_, B_ = V[F[:, 2]] - V[F[:, 0]], V[F[:, q - 1]] - V[F[:, 1]]
    N = np.cross(A_, B_) if q == 4 else np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    a = np.linalg.norm(N, axis=1) + 1e-9
    N /= a[:, None]
    C = V[F].mean(1)
    K = int(np.clip(a.sum() * .5 / (s * s), 5, 900))
    if K >= len(F) // 3:
        return V0
    r = np.random.default_rng(seed)
    X = np.concatenate([C / s, N * w], 1).astype(np.float32)
    G = X[r.choice(len(F), K, False, a / a.sum())].copy()
    for _ in range(tours):
        d = np.concatenate([((x[:, None] - G[None]) ** 2).sum(2).argmin(1) for x in np.array_split(X, max(1, len(X) * K // 4000000 + 1))])
        W = np.bincount(d, a, K) + 1e-9
        G = np.stack([np.bincount(d, X[:, i] * a, K) / W for i in range(6)], 1).astype(np.float32)
        G[:, 3:] = unit(G[:, 3:]) * w
    c, n = G[:, :3] * s, unit(G[:, 3:])
    vi, fi = F.ravel(), np.repeat(np.arange(len(F)), q)
    pc, pn, wa = c[d[fi]], n[d[fi]], a[fi]
    S = np.bincount(vi, wa, len(V)) + 1e-9
    for _ in range(26):
        p = V[vi]
        e = ((p - pc) * pn).sum(1)
        V = V - np.stack([np.bincount(vi, e * pn[:, i] * wa, len(V)) / S for i in range(3)], 1)
    D = (V - V0) * force
    l = np.linalg.norm(D, axis=1, keepdims=True)
    return V0 + D * np.minimum(1, borne * s / np.maximum(l, 1e-9))


def tailler(o, s, force=.85, angle=13, seed=1, garde=None, w=1.15):
    """Taille une piece au ciseau : plans d'environ s centimetres. garde(P) = 0..1, zones a laisser fines."""
    me = o.data
    me.calc_loop_triangles()
    F = np.empty(len(me.loop_triangles) * 3, np.int32)
    me.loop_triangles.foreach_get("vertices", F)
    P = getV(o)
    Q = _plans(P, F.reshape(-1, 3), s, force, w, seed)
    if garde is not None:
        Q = Q + (P - Q) * np.clip(garde(P), 0, 1)[:, None]
    setV(o, Q)
    return net(o, angle)


def plans(G, s, force=1.0, ferme=False, seed=1):
    """Meme taille, sur une grille avant de l'epaissir."""
    n, m = G.shape[:2]
    lu = np.linalg.norm(np.diff(G, axis=1), axis=2).sum(1).max()
    lv = np.linalg.norm(np.diff(G, axis=0), axis=2).sum(0).max()
    n1, m1 = int(np.clip(lv / s * 5, n, 70)), int(np.clip(lu / s * 5, m, 150))
    v, u = np.meshgrid(np.linspace(0, 1, n1), np.linspace(0, 1, m1), indexing="ij")
    G = bil(G, u, v)
    if ferme:
        G = G[:, :-1]
        m1 -= 1
    i = np.arange(n1 * m1).reshape(n1, m1)
    j_ = np.roll(i, -1, 1) if ferme else i[:, 1:]
    a = i if ferme else i[:, :-1]
    F = np.stack([a[:-1], j_[:-1], j_[1:], a[1:]], 2).reshape(-1, 4)
    H_ = _plans(G.reshape(-1, 3), F, s, force, 1.15, seed).reshape(n1, m1, 3)
    return np.concatenate([H_, H_[:, :1]], 1) if ferme else H_


PLANS = {}                      # matiere -> taille des plans en cm
_coque = AT.coque


def coque(G, mat, trim=None, dehors=(0, 0, 0), ep=.9, bord=1.2, rel=.34, arr=.20, bas=-.5, nu=18, nv=12, ferme=False, cotes=(1, 1, 1, 1), dos=False, relief=None, fil=None, angle=36, **kw):
    s = PLANS.get(mat)
    if s:
        G = np.asarray(G, float)
        if ferme:
            G = np.concatenate([G, G[:, :1]], 1)
        G = plans(G, s, 1.0, ferme, len(PLANS) + int(abs(G[0, 0, 2])) % 7)
        lu = np.linalg.norm(np.diff(G, axis=1), axis=2).sum(1).max()
        lv = np.linalg.norm(np.diff(G, axis=0), axis=2).sum(0).max()
        pas = s / 3.3
        nu, nv = int(np.clip(lu / pas, nu, 90)), int(np.clip(lv / pas, nv, 46))
        angle = 15
        if ferme:
            G = G[:, :-1]
    return _coque(G, mat, trim, dehors, ep, bord, rel, arr, bas, nu, nv, ferme, cotes, dos, relief, fil, angle, **kw)


def brancher(*mods):
    """Toutes les fonctions de fabrication passent par la coque taillee."""
    for m in (AT, sys.modules["heros3"], *mods):
        m.coque = coque


# ------------------------------------------------------------------ Meches decoupees
def meche4(pts, w, c, bout=None, n=11, larg=(.55, 1, .95, .70, .03), dehors=None, axe=None, ep=.55, vrille=0.0, mat="crin", lueur=0.0, fourche=0.0):
    """Meche taillee a la serpe : six pans plats, pointe seche."""
    P = spline(np.asarray(pts, float), n)
    t = np.linspace(0, 1, n)
    T = unit(np.gradient(P, axis=0))
    if dehors is not None:
        O = np.tile(np.asarray(dehors, float), (n, 1))
    else:
        a0 = np.asarray(axe if axe is not None else (0, -1, 168), float)
        O = P - np.stack([np.full(n, a0[0]), np.full(n, a0[1]), np.minimum(P[:, 2], a0[2])], 1)
    O = unit(O - T * (O * T).sum(1)[:, None])
    S = np.cross(T, O)
    if vrille:
        a = vrille * t
        S, O = S * np.cos(a)[:, None] + O * np.sin(a)[:, None], O * np.cos(a)[:, None] - S * np.sin(a)[:, None]
    W = np.interp(t, np.linspace(0, 1, len(larg)), larg) * w
    x, y = np.array([-1, -.38, .34, 1, .30, -.42]), np.array([0, .74, .92, .06, -.34, -.30])
    m = len(x)
    V = (P[:, None] + S[:, None] * (W[:, None] * x)[..., None] + O[:, None] * (W[:, None] * ep * y)[..., None]).reshape(-1, 3)
    F = [(i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k) for i in range(n - 1) for k in range(m)] + [tuple(range(m))[::-1]]
    o = mesh("meche4", V, F, M[mat])
    bpy_normales(o)
    c = np.asarray(c, float)
    col = np.tile(c, (n, 1))
    if bout is not None:
        col = col + (np.asarray(bout, float) - col) * sstep(.45, 1.0, t)[:, None]
    C = np.repeat(col[:, None], m, 1).reshape(-1, 3) * np.tile(np.array([.8, 1.0, 1.1, .85, .6, .6]), n)[:, None]
    L = np.repeat(lueur * sstep(.4, 1, t), m)[:, None]
    set_col(o, "peint", np.concatenate([np.clip(C, 0, 1), L], 1).astype(np.float32))
    return net(o, 18)


# ------------------------------------------------------------------ Petites pieces de costume
def bague(v, D, z, h, tilt=0.0, ph=0.0, mat="bande", trim=None, off=.4, ep=.5, ax=-1.2, m=56, bord=.35, t="belly", r=30, lisse=.8, coupe=None):
    """Bande qui fait le tour du tronc, de travers si l'on veut."""
    TH = np.linspace(-PI, PI, m, endpoint=False)[None]
    k = np.linspace(1, -1, 5)[:, None]
    Z = z + h * k + tilt * np.sin(TH + ph)
    G = enroule(v, D, (0, ax, 70), (0, ax, 160), TH, (Z - 70) / 90, off, r, lisse, True)
    return tag(coque(G, mat, trim, (0, ax, z), ep, bord, .16, .12, -.4, m, 4, True, (1, 1, 0, 0) if trim else (0, 0, 0, 0), angle=30), t)


def bandage(v, D, a, b, t0, t1, n, larg, mat="bande", off=.35, seed=1, dt=.5, m=26, ep=.32, r=16):
    """Bandes de tissu enroulees autour d'un membre, chacune un peu de travers et par-dessus la precedente."""
    g = np.random.default_rng(seed)
    L = np.linalg.norm(np.asarray(b, float) - np.asarray(a, float))
    out = []
    for i in range(n):
        tc = t0 + (t1 - t0) * (i + .5) / n
        TH = np.linspace(-PI, PI, m, endpoint=False)[None]
        k = np.linspace(1, -1, 4)[:, None]
        T = tc + (larg * k * g.uniform(.85, 1.15) + dt * g.uniform(.6, 1.3) * np.sin(TH + g.uniform(-.7, .7) + (i % 2) * PI)) / L
        G = enroule(v, D, a, b, TH, T, off + .16 * (i % 2) + g.uniform(0, .15) + .12 * (k + 1), r, .5, True)
        out.append(coque(G, mat, None, tuple((np.asarray(a) + np.asarray(b)) / 2), ep, .3, .1, .1, -.2, m, 3, True, (0, 0, 0, 0), angle=24))
    return out


def boucle4(c, n, d, w, h, mat="gold", r=.32):
    """Boucle rectangulaire a coins coupes et son ardillon."""
    c, n, d = np.asarray(c, float), unit(n), unit(d)
    e = np.cross(n, d)
    k = .28 * min(w, h)
    Q = [(w, h - k), (w - k, h), (-w + k, h), (-w, h - k), (-w, -h + k), (-w + k, -h), (w - k, -h), (w, -h + k), (w, h - k), (w - k, h)]
    P = np.array([c + d * x + e * y + n * r for x, y in Q])
    return [net(tube(P, [r] * len(P), 4, M[mat]), 30), net(tube([c + d * -w * .2 + n * r * 1.6, c + d * w * 1.05 + n * r * 1.8], [r * .7, r * .5], 5, M[mat]), 30)]


def perles(P, r, mat, mat2=None, chaque=6):
    """Chapelet de grosses perles le long d'un trajet ferme."""
    out = []
    for i, p in enumerate(P):
        o = H.blob(tuple(p), (r, r, r * .94), mat2 if mat2 and i % chaque == 0 else mat, sub=2)
        out.append(net(o, 25))
    return out


def dechire(n=26, seed=3, a=(1.0, 9.0), trous=3):
    """Bas de tissu dechire : dents irregulieres et longues entailles."""
    g = np.random.default_rng(seed)
    x = np.sort(np.concatenate([[0, 1], g.uniform(.02, .98, n)]))
    y = np.where(np.arange(len(x)) % 2, 0, g.uniform(*a, len(x)))
    y[g.choice(np.arange(1, len(x) - 1), trous, False)] += g.uniform(8, 17, trous)
    return lambda u: np.interp(u, x, y)


def embleme(nom, img, centre, taille, couleur, metal=.0, rug=.6, force=1.0):
    """Peint une image unique sur une etoffe, dans son repere en centimetres."""
    if img not in AT.MOTIFS:
        AT.MOTIFS[img] = dessine_embleme(img)
    p = PASS[M[nom].name]
    k = object.__new__(Nodes)
    k.m, k.t = M[nom], p["tree"]
    at = k.n("Attribute", attribute_name="uvm")
    mp = k.n("Mapping")
    k.l(at.outputs["Vector"], mp.inputs[0])
    mp.inputs["Scale"].default_value = (1 / taille, 1 / taille, 0)
    mp.inputs["Location"].default_value = (.5 - centre[0] / taille, .5 - centre[1] / taille, 0)
    im = k.n("TexImage", image=AT.MOTIFS[img], extension="CLIP")
    k.l(mp.outputs[0], im.inputs[0])
    m = k.math("MULTIPLY", im.outputs[0], force)
    p["C"] = k.mix(m, p["C"], couleur)


def dessine_embleme(nom, res=1024):
    """Blason de Kaldor : soleil noir entre deux bois de cerf, flammes et vagues, trace au pinceau large."""
    y, x = np.meshgrid((np.arange(res) + .5) / res * 2 - 1, (np.arange(res) + .5) / res * 2 - 1, indexing="ij")
    A = np.zeros((res, res), np.float32)
    g = np.random.default_rng(5)
    aa = 3.0 / res
    grain = sum(np.sin(x * a + y * b + c) for a, b, c in g.uniform(-60, 60, (7, 3))) / 7 * .010

    def trait(P, W, val=1.0):
        P = spline(np.array([(a, 0, b) for a, b in P]), 40)[:, (0, 2)]
        W_ = np.interp(np.linspace(0, 1, 40), np.linspace(0, 1, len(W)), W)
        d = np.full((res, res), 9.0, np.float32)
        for (a, b), r in zip(P, W_):
            d = np.minimum(d, np.hypot(x - a, y - b) - r)
        A[:] = np.where(val > 0, np.maximum(A, np.clip(.5 - (d + grain) / aa, 0, 1)), A * (1 - np.clip(.5 - (d + grain) / aa, 0, 1)))
    r, a = np.hypot(x, y + .18), np.arctan2(x, y + .18)
    A[:] = np.clip(.5 - (np.abs(r - .36) - .050 - .018 * np.sin(a * 3 + 1) + grain) / aa, 0, 1)
    A[:] = np.maximum(A, np.clip(.5 - (r - .215 + grain) / aa, 0, 1))
    for i in range(12):                                                    # rayons en flammes
        b = i * TAU / 12
        if abs(math.atan2(math.sin(b), math.cos(b))) < .75:
            continue
        L = .30 if i % 2 else .20
        e, f = np.array((math.sin(b), math.cos(b))), np.array((math.cos(b), -math.sin(b)))
        o = np.array((0, -.18))
        trait([o + e * .44, o + e * (.44 + L * .5) + f * .05, o + e * (.44 + L)], [.050, .034, .003])
    for s in (1, -1):                                                      # bois de cerf
        trait([(s * .05, .12), (s * .30, .26), (s * .52, .52), (s * .44, .90)], [.030, .060, .055, .004])
        trait([(s * .34, .30), (s * .60, .32), (s * .78, .50)], [.040, .035, .003])
        trait([(s * .50, .55), (s * .70, .66), (s * .76, .84)], [.036, .028, .003])
        trait([(s * .46, .66), (s * .30, .74), (s * .26, .90)], [.030, .022, .003])
    trait([(-.12, -.18), (0, -.10), (.12, -.18)], [.004, .030, .004], -1)  # oeil dans le soleil
    trait([(-.12, -.18), (0, -.26), (.12, -.18)], [.004, .022, .004], -1)
    img = bpy.data.images.new("emb_" + nom, res, res, alpha=False, float_buffer=True)
    img.colorspace_settings.name = "Non-Color"
    img.pixels.foreach_set(np.repeat(np.clip(A, 0, 1)[..., None], 4, 2).astype(np.float32).ravel())
    img.update()
    return img


# ------------------------------------------------------------------ 2. Lumiere : deux soleils a ombre franche et un ciel doux
def lumiere(o, res, samples=10):
    s = bpy.context.scene
    W = Nodes("blanc")
    d, out, im = W.n("BsdfDiffuse"), W.n("OutputMaterial"), W.n("TexImage")
    W.l(d.outputs[0], out.inputs[0])
    d.inputs[0].default_value = (1, 1, 1, 1)
    img = bpy.data.images.new("bk_L", res, res, alpha=False, float_buffer=True)
    img.colorspace_settings.name = "Non-Color"
    im.image = img
    W.t.nodes.active = im
    mats_ = list(o.data.materials)
    idx = np.empty(len(o.data.polygons), np.int32)
    o.data.polygons.foreach_get("material_index", idx)
    for i in range(len(mats_)):
        o.data.materials[i] = W.m
    fond_ = s.world.node_tree.nodes.get("Background") if s.world and s.world.node_tree else None
    v = fond_.inputs[1].default_value if fond_ else 0
    if fond_:
        fond_.inputs[1].default_value = 0
    L = []
    for (x, y, z), col, ang in (((-.48, -.80, .62), (1, 0, 0), .02), ((.44, .74, .74), (0, 1, 0), .02), ((0, -.12, 1), (0, 0, 1), 2.4)):
        li = bpy.data.lights.new("PEINT", "SUN")
        li.energy, li.color, li.angle = PI, col, ang
        q = bpy.data.objects.new("PEINT", li)
        from mathutils import Vector
        q.rotation_euler = Vector((x, y, z)).to_track_quat("Z", "Y").to_euler()
        bpy.context.collection.objects.link(q)
        L.append(q)
    s.cycles.samples, s.render.bake.margin = samples, 0
    s.render.bake.use_selected_to_active = False
    only(o)
    bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT"})
    a = pixels(img)[:, :, :3].copy()
    bpy.data.images.remove(img)
    for q in L:
        bpy.data.objects.remove(q)
    if fond_:
        fond_.inputs[1].default_value = v
    for i, m in enumerate(mats_):
        o.data.materials[i] = m
    log("lumiere", res, "clair %.2f" % float((a.max(2) > .3).mean()))
    return a


# ------------------------------------------------------------------ 3. Le peintre
def net_(x, a, w=.014):
    return np.clip((x - a) / (2 * w) + .5, 0, 1)


def teinte(base, k, plus=0.0):
    return base * np.array(k, np.float32) + np.array(plus, np.float32)


def peins_bd(R, t, avant=(0, 0, 0), pied=None, force=1.0):
    m = R["P"][:, :, 0] > 100
    g = {k: (fond(v, m) if k in ("M", "E") else v)[m] for k, v in R.items()}
    L = fond(GR["L"], m)[m]
    P, N = g["P"] - 5000, norme(g["O"] * 2 - 1)
    C, occ, rg, met = g["C"].copy(), g["M"][:, 0], g["M"][:, 1], np.clip(g["M"][:, 2], 0, 1)
    emi, doux = np.clip(g["A"][:, 1], 0, 1), g["A"][:, 2]
    ar, con, cav = np.clip(g["E"][:, 0], 0, 1), g["E"][:, 1], g["E"][:, 2]
    br, na = g["S"][:, 0] - .5, g["S"][:, 1] - .5
    peau = np.abs(doux - PEAU) < .02
    yeux = doux > 1.2
    tete = P[:, 2] > 152
    ech = np.where(tete & (np.hypot(P[:, 0], P[:, 1] + 3) < 14), .42, 1.0)      # le visage se dessine plus fin
    lum = C @ np.array((.3, .59, .11), np.float32)
    base = np.maximum(lum[:, None] + (C - lum[:, None]) * 1.22, 0)
    base = base * (1 + na * .30)[:, None] * (1 + na[:, None] * np.array((.16, 0, -.20), np.float32))

    # Ton : lumiere des deux soleils, ciel, et une legere difference d'un plan a l'autre
    plan = np.sin(N[:, 0] * 8.3 + 1.1) * np.sin(N[:, 1] * 7.1 + .4) * np.cos(N[:, 2] * 6.7)
    T = .92 * np.maximum(L[:, 0], L[:, 1] * .86) + .30 * L[:, 2] + plan * .06
    T = T * (.65 + .35 * ss(.03, .42, occ))
    face = peau & tete                                                 # un visage reste lisible meme sous un chapeau ou une capuche
    T = np.where(face, np.maximum(T, .84 * np.clip(N @ np.array((-.428, -.714, .553), np.float32), 0, 1) * (.55 + .45 * ss(.03, .42, occ)) + .02), T)
    poil = br * np.where(peau, .05, .16)
    T1 = T + poil
    s1, s2, s3 = net_(T1, .17), net_(T1, .42), net_(T1, .82)
    pe = peau[:, None]
    omb = np.where(pe, teinte(base, (.36, .165, .235)), teinte(base, (.25, .205, .43), (.003, .002, .010)))
    dem = np.where(pe, teinte(base, (.76, .47, .43)), teinte(base, (.57, .49, .72), (.001, .001, .004)))
    cla = np.where(pe, teinte(base, (1.10, .97, .87)), teinte(base, (1.08, 1.0, .93)))
    vif = np.where(pe, teinte(base, (1.38, 1.30, 1.18), .015), teinte(base, (1.62, 1.48, 1.24), .012))
    c = omb + (dem - omb) * s1[:, None]
    c += (cla - c) * s2[:, None]
    c += (vif - c) * s3[:, None]
    # Rebond froid dans les ombres tournees vers le bas ou de cote
    rb = (1 - s1) * net_(-N[:, 2] * .7 + np.abs(N[:, 0]) * .35 + br * .3, .34, .03) * ss(.25, .7, occ)
    c += rb[:, None] * (base * np.array((.10, .22, .46), np.float32) + np.array((.002, .006, .018), np.float32))
    # Coups de pinceau : larges, a bord sec
    c *= (1 + .13 * net_(br, .115, .012) - .13 * net_(-br, .125, .012))[:, None] ** np.where(peau, .45, 1.0)[:, None]

    # Metal et laque : reflets decoupes en bandes obliques
    mt = net_(met, .22, .10) * (1 - emi)
    obl = (P[:, 0] * .62 + P[:, 2] * .74 - P[:, 1] * .28) / np.where(tete, 3.0, 5.6)
    bande = np.sin(obl * TAU + np.sin(obl * 2.3) * 1.4) * .16 + np.sin(obl * 2.7 * TAU + 1) * .07
    h = .62 * T + .38 * (.5 + .5 * (N[:, 2] * .75 - N[:, 1] * .35)) + bande + br * .03
    lq = met < .6
    q0, q1, q2, q3 = teinte(base, (.20, .16, .32), (.002, .002, .006)), teinte(base, (.62, .55, .70)), teinte(base, (1.35, 1.24, 1.05), .008), base * 2.1 + .16 * np.array((1.0, .97, .90), np.float32)
    q3 = np.where(lq[:, None], base * 2.2 + np.array((.050, .055, .085), np.float32), q3)
    pur = (met > .6)[:, None]                                          # or et acier : du brun franc au blanc
    q0 = np.where(pur, teinte(base, (.20, .125, .17), (.002, .001, .004)), q0)
    q1 = np.where(pur, teinte(base, (.80, .62, .54)), q1)
    q2 = np.where(pur, teinte(base, (1.75, 1.58, 1.22), .01), q2)
    k = q0 + (q1 - q0) * net_(h, .27)[:, None]
    k += (q2 - k) * net_(h, .52)[:, None]
    k += (q3 - k) * (net_(h, .80) * (net_(L[:, :2].max(1), .12, .05)))[:, None]
    c += (k - c) * mt[:, None]

    # Hachures a la limite de l'ombre
    hz = np.abs(((P[:, 0] * .58 + P[:, 2] * .80 - P[:, 1] * .42) / (1.30 * ech)) % 1 - .5) * 2
    ep_ = ss(.42, .19, T) * net_(T, .16, .02) * .62
    hach = net_(ep_ - hz + br * .25, 0, .06) * (1 - mt) * (1 - emi) * np.where(peau, .55, .80) * ~yeux
    c += (omb * 1.05 - c) * hach[:, None]

    # Ombre de contact puis encre dans les creux
    c *= (np.array((.40, .32, .52), np.float32) + np.array((.60, .68, .48), np.float32) * ss(.04, .62, occ)[:, None])
    encre = np.where(pe, np.array((.055, .012, .018), np.float32), np.array((.010, .006, .020), np.float32))
    tr = np.clip((1 - ss(.16, .46, con)) * np.where(peau, .80, 1.0) + net_(cav, .62, .12) * .45, 0, 1) * ~yeux
    c += (encre - c) * (tr * .92)[:, None]

    # Aretes : touches claires, cassees, plus vives du cote de la lumiere
    e = net_(ar * 1.5 * (.80 + br * 1.7), .44, .05) * (1 - tr) * ss(.08, .40, occ)
    hi = np.where(pe, base * 1.45 + .02, base * 1.95 + lum[:, None] * .45 + np.array((.050, .045, .040), np.float32))
    lo = base * np.array((.62, .62, .95), np.float32) + np.array((.012, .012, .034), np.float32)
    cible = lo + (hi - lo) * s1[:, None]
    c += (cible - c) * (e * np.where(peau, .45, .92) * (1 - emi))[:, None]

    if pied:
        z = ss(pied[0], pied[1], P[:, 2])[:, None]
        c *= pied[2] + (1.10 - pied[2]) * z
        c *= np.array((.90, .92, 1.10), np.float32) + (np.array((1, 1, 1), np.float32) - np.array((.90, .92, 1.10), np.float32)) * z
    c = np.where(yeux[:, None], C * (.75 + .60 * ss(.1, .8, occ))[:, None], c)
    ec = C * (1 + .5 * net_(br, .06, .02) - .35 * net_(-br, .08, .02))[:, None]       # lueurs : deux tons, comme une flamme dessinee
    c = c * (1 - emi[:, None]) + ec * emi[:, None]
    mk = np.stack([.45 + .55 * ss(.05, .7, occ), np.clip(np.where(met > .22, np.maximum(rg, .40), np.maximum(rg, .72)), 0, 1), met * .35], 1)

    def image(X):
        I = np.zeros((*m.shape, X.shape[1]), np.float32)
        I[m] = X
        return remplit(I, m)
    log("tons", "ombre %.0f%% clair %.0f%% vif %.0f%%" % tuple(100 * float(x) for x in ((s1 < .5).mean(), (s2 > .5).mean(), (s3 > .5).mean())))
    return image(np.clip(c, 0, 1)), image(mk), image(N * .5 + .5), m, len(P), 0, 0


peintre.peins = peins_bd


# ------------------------------------------------------------------ Assemblage et apercus
def assemble4(o, i, res, tete, leger=.6):
    for q in o + tete:
        if "skin" not in q.data.color_attributes:
            tag(q, "auto")
        for k in [a.name for a in q.data.color_attributes if a.name not in ("skin", "tint", "peint")]:
            q.data.color_attributes.remove(q.data.color_attributes[k])
    for q in o + tete:
        if len(q.data.polygons) > 500 and not q.get("net"):
            apply_mod(q, "DECIMATE", ratio=.75 if q in tete else leger)
    n = sum(len(p.vertices) - 2 for q in o + tete for p in q.data.polygons)
    log("triangles", n)
    n0 = sum(len(q.data.vertices) for q in tete)
    b = join(tete + [q for q in o if q not in tete], "SK_H%d" % i)
    P = getV(b).copy()
    big = P.copy()
    big[:n0] = EYE + (P[:n0] - EYE) * 2.0
    setV(b, big)
    unwrap(b, 66, .0015)
    setV(b, P)
    GR.update(degats=.0, vif=.95)
    GR["L"] = lumiere(b, res)
    bake(b, "H%d" % i, res, 16, 1.9, (0, -1, 0), (0, 120, .66))
    export(b, "SK_H%d" % i, get_col(b, "skin"))
    return b


def habille(o):
    """Apercu fidele au rendu du jeu : couleur peinte, lisere blanc decoupe, contour a l'encre."""
    mt = o.data.materials[0]
    t = mt.node_tree
    k = object.__new__(Nodes)
    k.m, k.t = mt, t
    bs = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
    out = next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL")
    st = bs.inputs["Emission Strength"].links[0].from_socket
    k.l(k.math("ADD", st, .42), bs.inputs["Emission Strength"])
    bs.inputs["Specular IOR Level"].default_value = .15
    geo = k.n("NewGeometry")
    d = k.n("VectorMath", operation="DOT_PRODUCT")
    k.l(geo.outputs["Normal"], d.inputs[0])
    k.l(geo.outputs["Incoming"], d.inputs[1])
    vt = k.n("VectorTransform", vector_type="NORMAL", convert_from="WORLD", convert_to="CAMERA")
    k.l(geo.outputs["Normal"], vt.inputs[0])
    sx = k.n("SeparateXYZ")
    k.l(vt.outputs[0], sx.inputs[0])
    cote = k.math("ADD", k.math("MULTIPLY", sx.outputs[0], -.80), k.math("MULTIPLY", sx.outputs[1], .45))
    r = k.math("MULTIPLY", k.ramp(d.outputs["Value"], .40, .36), k.ramp(cote, .40, .46))
    em, ad = k.n("Emission"), k.n("AddShader")
    em.inputs[0].default_value = (1.0, .93, .97, 1)
    k.l(k.math("MULTIPLY", r, 1.15), em.inputs[1])
    k.l(bs.outputs[0], ad.inputs[0])
    k.l(em.outputs[0], ad.inputs[1])
    k.l(ad.outputs[0], out.inputs[0])
    h = copy(o)
    h.name = "contour"
    setV(h, getV(h) + getN(h) * .22)
    c = Nodes("encre")
    g2, tr, e2, mx, o2 = c.n("NewGeometry"), c.n("BsdfTransparent"), c.n("Emission"), c.n("MixShader"), c.n("OutputMaterial")
    e2.inputs[0].default_value = (.006, .004, .012, 1)
    c.l(g2.outputs["Backfacing"], mx.inputs[0])
    c.l(tr.outputs[0], mx.inputs[1])
    c.l(e2.outputs[0], mx.inputs[2])
    c.l(mx.outputs[0], o2.inputs[0])
    h.data.materials.clear()
    h.data.materials.append(c.m)
    return h


VUES = (("face", -78, 6, 560, (820, 1000), (0, 0, 98)), ("trois_quarts", -45, 14, 560, (820, 1000), (0, 0, 98)), ("dos", 118, 22, 560, (820, 1000), (0, 0, 98)), ("jeu", -90, 56, 900, (560, 560), (0, 0, 90)), ("portrait", -62, 5, 150, (820, 820), (3, 0, 158)), ("buste", -100, 8, 235, (820, 1000), (0, 0, 138)))


def montre(i):
    seuls = os.environ.get("MOBA_VUES")
    for n, a, e, d, res, c in VUES:
        if not seuls or n in seuls.split(","):
            lumieres("C%d_%s" % (i, n), c, d, a, e, res, 24, 24)
