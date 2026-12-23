"""Kit des Terres Decousues, atelier 2 : tout ce que le joueur construit (murs, portes, sols, postes, pieces maitresses).

Lancer : pool.ps1 -Max 1 'kit_terres_a:essai murbois_p murbois_b'      (apercu rapide : trois vues sur une bande, sans cuisson)
         pool.ps1 -Max 1 'kit_terres_a:murbois_p murbois_b'            (cuisson, export SM_S_<Nom>)
         pool.ps1 -Max 1 'kit_terres_a:scene_base'                     (petite base montee avec les fichiers exportes, vue du jeu)
Repere : pivot au sol, au centre des cases, face vers +X. Pied enterre de 6. Le Y de Blender est l'inverse de celui du jeu.
Methode de kit_ile_a.py : un modele detaille projete sur un modele leger. Etiquettes : peau, fin, img, masse, lo.
"""
import os
import re
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import kit_ile_a as KA
from kit_ile_a import *
from sdf import Vol, box, ell, limb, smax, smin

Z3 = (0, 0, 0)


# ================================================================== Matieres
def mats():
    KA.mats()
    Q = U.M
    Q["chanvre"] = paint("tissu_chanvre", (.105, .072, .040), (.270, .200, .118), (.455, .365, .240), .06, .9, tint=.7, edge=1.0, cavity=.95, ao=7, bump=.4, bump_scale=.7, genre=None)
    Q["etoi"] = paint("fil_etoilite", (.86, .52, .20), (1.0, .82, .48), (1.0, .96, .82), .05, .35, tint=.5, emis=.85, edge=.4, cavity=.25, ao=4, cool=0, genre=None)
    Q["noire"] = paint("pierre_noire", (.020, .021, .032), (.062, .063, .088), (.158, .156, .190), .03, .72, tint=.8, edge=1.5, cavity=.95, ao=16, bump=.5, bump_scale=.2)
    Q["noires"] = paint("pierre_noire_sombre", (.012, .012, .020), (.036, .036, .054), (.100, .098, .126), .03, .74, tint=.7, edge=1.4, cavity=.95, ao=16, bump=.5, bump_scale=.2)
    Q["moel"] = paint("pierre_moellon", (.066, .060, .060), (.178, .162, .152), (.350, .322, .292), .03, .88, tint=1.0, edge=1.3, cavity=.95, ao=16, bump=.5, bump_scale=.2, moss=.12)
    Q["moels"] = paint("pierre_moellon_sombre", (.040, .038, .042), (.112, .104, .104), (.236, .218, .206), .03, .88, tint=.9, edge=1.3, cavity=.95, ao=16, bump=.5, bump_scale=.2, moss=.20)
    Q["braise"] = paint("lampe_braise", (.36, .035, .008), (.95, .26, .030), (1.0, .70, .20), .11, .6, tint=1.3, emis=.85, edge=.3, cavity=.7, ao=6, cool=0, genre=None, cav_col=(.10, .008, .004))
    Q["charbon"] = paint("pierre_charbon", (.008, .007, .009), (.024, .022, .025), (.075, .068, .070), .08, .85, tint=.8, edge=1.6, cavity=.9, ao=8, bump=.6, bump_scale=.5)
    Q["paille"] = paint("paille", (.120, .078, .026), (.340, .235, .085), (.580, .440, .200), .07, .9, tint=1.1, edge=.8, cavity=.95, ao=8, bump=.4, bump_scale=.7, genre=None)
    Q["laine"] = paint("laine_soie", (.215, .180, .145), (.430, .380, .315), (.660, .605, .520), .05, .95, tint=.6, edge=.7, cavity=.95, ao=10, bump=.5, bump_scale=.7, genre=None)
    Q["cuite"] = paint("pierre_cuite", (.105, .042, .024), (.285, .128, .074), (.470, .260, .160), .04, .85, tint=.8, edge=1.2, cavity=.95, ao=14, bump=.5, bump_scale=.3)
    Q["grise"] = paint("bois_gris", (.040, .034, .032), (.128, .112, .100), (.270, .240, .212), .05, .92, tint=.9, edge=1.3, cavity=.95, ao=12, bump=.6, bump_scale=.4)
    Q["toit"] = paint("bois_bardeau", (.030, .022, .020), (.090, .068, .058), (.195, .156, .130), .05, .9, tint=1.0, edge=1.4, cavity=.95, ao=10, bump=.6, bump_scale=.4)
    Q["etoc"] = paint("fil_etoilite_mur", (.58, .27, .06), (.92, .55, .18), (1.0, .80, .42), .05, .4, tint=.6, emis=.62, edge=.4, cavity=.4, ao=4, cool=0, genre=None)
    Q["eauc"] = paint("eau_noire", (.008, .022, .028), (.022, .056, .064), (.120, .200, .205), .05, .12, tint=1.2, edge=.8, cavity=.6, ao=10, bump=.15, bump_scale=.3, cool=0, genre=None)
    Q["coeurm"] = paint("fil_coeur", (.26, .055, .008), (.80, .34, .065), (1.0, .76, .34), .10, .45, tint=1.4, emis=.50, edge=.7, cavity=.9, ao=5, cool=0, genre=None, cav_col=(.10, .014, .004))
    Q["nuee"] = paint("lampe_nuee", (.012, .030, .150), (.075, .210, .600), (.560, .820, 1.0), .10, .4, tint=1.6, emis=.50, edge=.3, cavity=.5, ao=5, cool=0, genre=None)
    Q["ragout"] = paint("ragout", (.050, .018, .010), (.190, .078, .030), (.420, .220, .090), .06, .45, tint=1.0, edge=.7, cavity=.9, ao=6, bump=.3, bump_scale=.6, genre=None)
    Q["mousse"] = paint("mousse", (.026, .028, .016), (.066, .072, .036), (.130, .136, .072), .08, .95, tint=1.0, edge=.7, cavity=.95, ao=6, bump=.5, bump_scale=.7, genre=None)
    synchro()


def debut():
    reset()
    mats()


MESURE = [False]


def mesure():
    """Premier mot de la commande : les pieces suivantes sont seulement mesurees (ecart entre detaille et leger), rien n'est ecrit."""
    MESURE[0] = True


# ================================================================== Livraison
def bande(noms, sortie):
    """Colle des apercus cote a cote et supprime les morceaux."""
    A = []
    for n in noms:
        p = os.path.join(PREVIEW, n + ".png")
        i = bpy.data.images.load(p)
        i.colorspace_settings.name = "Non-Color"
        A.append(pixels(i))
        bpy.data.images.remove(i)
        os.remove(p)
    save_png(sortie, np.concatenate(A, 1)[:, :, :3], folder=PREVIEW)


def ilots(nv, F):
    """Numero d'ilot de chaque face (faces qui partagent un sommet)."""
    L = np.arange(nv)
    while True:
        m = L[F].min(1)
        K = L.copy()
        np.minimum.at(K, F.ravel(), np.repeat(m, F.shape[1]))
        K = K[K]
        if (K == L).all():
            return L[F[:, 0]]
        L = K


def ouverts(n, F, I):
    """Ilots qui ne sont pas des volumes fermes."""
    E = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1)
    J = np.tile(I, 3)
    _, i, c = np.unique(E[:, 0].astype(np.int64) * n + E[:, 1], return_index=True, return_counts=True)
    return set(J[i[c == 1]].tolist())


def retourne(o, L, V, I, F, quoi):
    m = np.isin(ilots_poly(o, V, I, F), list(L))
    b = bmesh.new()
    b.from_mesh(o.data)
    b.faces.ensure_lookup_table()
    q = [b.faces[i] for i in np.nonzero(m)[0]]
    c = sum((f.calc_center_median() for f in q), q[0].calc_center_median() * 0) / len(q)
    bmesh.ops.reverse_faces(b, faces=q)
    b.to_mesh(o.data)
    b.free()
    log("%s : %d morceaux remis a l'endroit, %d faces, vers (%.0f %.0f %.0f)" % (quoi, len(L), len(q), *c))


def dehors_vu(lo, n=24, ouvert=.92):
    """Renvoie une fonction (point, normale) -> ce point du leger voit-il le ciel ? ouvert : jusqu'a quel angle sous le zenith (1 : l'horizon)."""
    B = BVHTree.FromPolygons([tuple(p) for p in getV(lo).tolist()], [tuple(int(k) for k in t) for t in triangles(lo)])
    k = np.arange(n) + .5
    ph, th = np.arccos(1 - ouvert * k / n), math.pi * (1 + 5 ** .5) * k
    D_ = np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1)

    def vu(p, n_):
        o_ = tuple(p + n_ * .25)
        return any(n_ @ e > .08 and B.ray_cast(o_, tuple(e))[0] is None for e in D_)
    return vu


def galbe(V, F, I):
    """Volume signe de chaque morceau ouvert, ferme par le milieu de son bord, rapporte a sa surface : une boite sans fond en a un, une feuille n'en a pas."""
    E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]])
    _, i, c = np.unique(np.sort(E, 1) @ np.array([len(V), 1], np.int64), return_index=True, return_counts=True)
    b, J = i[c == 1], np.tile(I, 3)
    m, q = (V[E[b, 0]] + V[E[b, 1]]) / 2, J[b]
    nb = np.maximum(1, np.bincount(q, minlength=len(V)))
    c0 = np.stack([np.bincount(q, m[:, k], len(V)) / nb for k in range(3)], 1)
    T = V[F] - c0[I][:, None]
    x = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    vol = np.bincount(I, np.einsum("ij,ij->i", T[:, 0], np.cross(T[:, 1], T[:, 2])) / 6, len(V))
    return vol / np.maximum(1e-9, np.bincount(I, np.linalg.norm(x, axis=1) / 2, len(V))) ** 1.5


def feuilles(V, F, I, K):
    """Met a zero le galbe des feuilles doublees d'un dos (memes faces, meme place, sens contraire) : leur sens est voulu."""
    D = {}
    for i in np.unique(I):
        m = I == i
        v = V[F[m].ravel()]
        D.setdefault(int(m.sum()), []).append((int(i), np.concatenate([v.min(0), v.max(0)])))
    for L in D.values():
        for a, (i, p) in enumerate(L):
            for j, q in L[a + 1:]:
                if K[i] * K[j] < 0 and np.abs(p - q).max() < 2.6:
                    K[i] = K[j] = 0
    return K


def envers(k, s):
    """k : galbe, s : votes (face, dos). Le volume decide, sauf si presque tous les votes disent le contraire (un bol vu du dedans) ; sans volume, les votes decident."""
    return s[1] > s[0] * 1.3 if abs(k) < .035 else s[1] > s[0] * 4 if k > 0 else s[0] < s[1] * 3 or s[0] + s[1] == 0


def oriente(lo):
    """Un morceau ouvert du modele leger qui montre son dos au ciel est a l'envers : retourne."""
    V, F = getV(lo), triangles(lo)
    I = ilots(len(V), F)
    X = ouverts(len(V), F, I)
    B = BVHTree.FromPolygons([tuple(p) for p in V.tolist()], [tuple(int(k) for k in t) for t in F])
    k = np.arange(40) + .5
    ph, th = np.arccos(1 - .9 * k / 40), math.pi * (1 + 5 ** .5) * k
    D_ = np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1)
    L, K = [], feuilles(V, F, I, galbe(V, F, I))
    for i in X:
        if abs(K[i]) < .035:                                 # une feuille : son sens est voulu (souvent doublee d'un dos)
            continue
        s = [0.0, 0.0]
        for t in F[I == i]:
            A = V[t]
            n = np.cross(A[1] - A[0], A[2] - A[0])
            a = float(np.linalg.norm(n))
            if a < .02:
                continue
            n = n / a
            for e in (0, 1):
                q = n if e == 0 else -n
                p = tuple(A.mean(0) + q * .3)
                s[e] += a * sum(1 for d in D_ if q @ d > .05 and B.ray_cast(p, tuple(d))[0] is None)
        if envers(K[i], s):
            L.append(i)
    if L:
        retourne(lo, L, V, I, F, "leger")


def dos_visibles(lo):
    """Le jeu ne dessine pas le dos des faces : part des rayons venus du ciel qui en touchent un d'abord."""
    V, F = getV(lo), triangles(lo)
    N = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    B = BVHTree.FromPolygons([tuple(p) for p in V.tolist()], [tuple(int(k) for k in t) for t in F])
    c, R = (V.min(0) + V.max(0)) / 2, float(np.linalg.norm(np.ptp(V, axis=0))) / 2
    n, L = 0, []
    for az, el in [(0, 56), (0, 89)] + [(a, 40) for a in range(0, 360, 60)]:
        a, e = math.radians(az), math.radians(el)
        d = np.array((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
        u = np.array((-math.sin(a), math.cos(a), 0))
        v = np.cross(d, u)
        for x in np.linspace(-R, R, 60):
            for y in np.linspace(-R, R, 60):
                h = B.ray_cast(tuple(c + d * R * 2 + u * x + v * y), tuple(-d))
                if h[0] is not None:
                    n += 1
                    if float(N[h[2]] @ d) < 0:
                        L.append((*h[0], int(h[2]), az))
    p = 100 * len(L) / max(1, n)
    log("dos visibles : %.1f %%" % p)
    if p > .3:
        L, I = np.array(L), ilots(len(V), F)
        k = I[L[:, 3].astype(int)]
        for i in sorted(set(k.tolist()), key=lambda i: -(k == i).sum())[:4]:
            v = V[F[I == i].ravel()]
            log("   dos : %.1f %%, morceau de %d faces de %s a %s, vu de %s" % (100 * (k == i).sum() / n, (I == i).sum(), v.min(0).round().astype(int).tolist(), v.max(0).round().astype(int).tolist(), sorted(set(L[k == i, 4].astype(int).tolist()))))


def redresse(hi, lo):
    """Meme chose pour les morceaux ouverts du detaille : ils doivent montrer leur face au leger, sinon la normale cuite est inversee."""
    V, F = getV(hi), triangles(hi)
    I = ilots(len(V), F)
    X = ouverts(len(V), F, I)
    T = V[F] - V[I][:, None]                                 # volume signe de chaque morceau ferme, pris depuis un de ses sommets
    w = np.bincount(I, np.einsum("ij,ij->i", T[:, 0], np.cross(T[:, 1], T[:, 2])) / 6, len(V))
    L = [int(k) for k in np.nonzero(w < -1e-3)[0] if int(k) not in X]
    if L:
        retourne(hi, L, V, I, F, "detaille, fermes")
        V, F = getV(hi), triangles(hi)
        I = ilots(len(V), F)
    Nf = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    B = BVHTree.FromPolygons([tuple(p) for p in V.tolist()], [tuple(int(k) for k in t) for t in F])
    A = getV(lo)[triangles(lo)]
    N_ = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0])
    g, S, visible = rng(78), {}, dehors_vu(lo)
    for t, n in zip(A, N_):
        a = float(np.linalg.norm(n))
        if a < .02:
            continue
        n = n / a
        for _ in range(int(np.clip(a / 2 / 3, 3, 80))):
            u, w = sorted(g.uniform(0, 1, 2))
            p = t[0] * u + t[1] * (w - u) + t[2] * (1 - w)
            if not visible(p, n):                            # une face enfouie ne vote pas
                continue
            h = B.ray_cast(tuple(p + n * 4.5), tuple(-n), 7.5)
            k = int(I[h[2]]) if h[0] is not None else -1
            if k in X:                                       # seul vote le morceau que le peintre verra
                s = S.setdefault(k, [0, 0])
                s[0 if float(Nf[h[2]] @ n) > 0 else 1] += 1
    K = feuilles(V, F, I, galbe(V, F, I))
    L = [k for k, s in S.items() if envers(K[k], s)]
    if L:
        retourne(hi, L, V, I, F, "detaille")


def ilots_poly(hi, V, I, F):
    """Ilot de chaque polygone, lu par son premier sommet."""
    S = np.full(len(V), -1)
    S[F.ravel()] = np.repeat(I, 3)
    p = np.empty(len(hi.data.polygons), int)
    hi.data.polygons.foreach_get("loop_start", p)
    l = np.empty(len(hi.data.loops), int)
    hi.data.loops.foreach_get("vertex_index", l)
    return S[l[p]]


def ecart(hi, lo, s0):
    """Choisit la saillie : la projection doit partir du dehors. Partie du dedans d'une piece, elle en peint l'interieur, noir, normale a l'envers.
    Blender lance ses rayons le long des normales lissees des sommets, pas de celles des faces : pres d'une arete la marge utile est plus courte. Seuls comptent les points qui voient le dehors."""
    V, F = getV(hi), triangles(hi)
    Nf = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    B = BVHTree.FromPolygons([tuple(p) for p in V.tolist()], [tuple(int(k) for k in t) for t in F])
    Vl, Fl = getV(lo), triangles(lo)
    lo.data.update()
    vn = np.empty(len(Vl) * 3)
    lo.data.vertices.foreach_get("normal", vn)
    A, Q = Vl[Fl], vn.reshape(-1, 3)[Fl]
    N_ = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0])
    visible = dehors_vu(lo)
    C = s0 + np.arange(0, 16) * .3
    C = C[C <= max(6.1, s0 + .7)]
    g, S = rng(77), []
    for t, q, n in zip(A, Q, N_):
        a = float(np.linalg.norm(n))
        if a < .02:
            continue
        n = n / a
        m = int(np.clip(a / 2 / 6, 2, 60))
        for _ in range(m):
            u, w = sorted(g.uniform(0, 1, 2))
            c = (u, w - u, 1 - w)
            p, d = c @ t, c @ q
            l = float(np.linalg.norm(d))
            if l < .05:
                continue
            if not visible(p, n):
                continue
            S.append((p, d, l, a / 2 / m))
    M_, T, X = np.zeros(len(C)), sum(s[3] for s in S) or 1.0, []
    for i, s in enumerate(C):
        Z = []
        for p, d, l, w in S:
            h = B.ray_cast(tuple(p + d * s), tuple(-d / l), s * 3 + 3)
            if h[0] is not None and float(Nf[h[2]] @ d) < 0:
                Z.append((h[2], p, d, w))
        M_[i] = sum(z[3] for z in Z) / T
        X.append(Z)
    i = int(np.nonzero(M_ <= M_.min() + .0004)[0][0])
    log("ecart : %.1f %% de noir avec une saillie de %.1f ; prise %.1f, reste %.1f %%" % (100 * M_[0], s0, C[i], 100 * M_[i]))
    if MESURE[0] and M_[0] > .004:                           # d'ou vient le reste
        log("noir par saillie", dict(zip(C.round(1).tolist(), (100 * M_).round(1).tolist())))
        I, G = ilots(len(V), F), {}
        O = ouverts(len(V), F, I)
        for f, p, d, w in X[i]:
            G.setdefault(int(I[f]), []).append((*p, *d, w))
        for k, l in sorted(G.items(), key=lambda q: -sum(z[6] for z in q[1]))[:6]:
            m, v = np.median(np.array(l), 0), V[F[I == k].ravel()]
            log("   %4.1f %% : morceau %s de %d faces, de %s a %s, pres de (%.0f %.0f %.0f) vers (%.1f %.1f %.1f)" % (100 * sum(z[6] for z in l) / T, "ouvert" if k in O else "ferme", int((I == k).sum()), v.min(0).round().astype(int).tolist(), v.max(0).round().astype(int).tolist(), *m[:6]))
    return float(C[i])


def rendre(o, nom, budget, res=512, cotes=None, part=.6, sol=-6, maille=None, saillie=None, dist=None, cible=None, az=-32, el=34, touche=None, serre=1.0, cache=True, ilot=None):
    """Assemble, cale dans les cotes si elles sont donnees, fabrique le modele leger, cuit, exporte, fait les apercus. part : budget donne a la peau."""
    nm = "SM_S_" + nom
    G = {k: [] for k in ("peau", "fin", "img", "masse", "lo")}
    for q in o:
        if q:
            G[q.get("m", "peau")].append(q)
    tout = [q for L in G.values() for q in L]
    garde = {q.name for q in tout}
    for q in [q for q in bpy.data.objects if q.type == "MESH" and q.name not in garde]:
        bpy.data.objects.remove(q)
    for q in tout:
        b = bmesh.new()                                      # volume ferme retourne : remis a l'endroit
        b.from_mesh(q.data)
        if b.edges and all(e.is_manifold for e in b.edges) and b.calc_volume(signed=True) < 0:
            bmesh.ops.reverse_faces(b, faces=b.faces[:])
            b.to_mesh(q.data)
        b.free()
    P = np.concatenate([getV(q) for k in ("peau", "fin", "lo") for q in G[k]])
    v = P[P[:, 2] > min(-1, P[:, 2].max() - 1)]
    a, z = v.min(0), v.max(0)
    log(nm, "brut X %.0f..%.0f Y %.0f..%.0f H %.0f" % (a[0], z[0], a[1], z[1], z[2]), "cotes", cotes, sum(tris(q) for k in ("peau", "fin", "img") for q in G[k]), "triangles detailles", {k: len(q) for k, q in G.items()})
    if cotes:
        c = (a + z) / 2 * (1, 1, 0)
        k = np.array((cotes[0] / (z[0] - a[0]), cotes[1] / (z[1] - a[1]), cotes[2] / z[2]))
        log("calage", k.round(3), "ATTENTION" if k.min() < .92 or k.max() > 1.09 else "")
        for q in tout:
            setV(q, (getV(q) - c) * k)
    dim = max(cotes) if cotes else float((z - a).max())
    H_ = float(z[2]) if not cotes else cotes[2]
    h = maille or float(np.clip(dim / 260, .8, 4.0))
    L = []
    n_lo = sum(tris(q) for q in G["lo"])
    reste = max(60, budget - n_lo)
    n_peau = reste * (part if G["fin"] else 1.0) if G["peau"] or G["masse"] else 0
    if G["fin"]:
        w = np.array([aire(q) ** .62 * q.get("poids", 1.0) for q in G["fin"]])
        nf = np.maximum(w / w.sum() * (reste - n_peau), 10)
        L += [allegee(q, float(k)) for q, k in zip(G["fin"], nf)]
    if n_peau:
        src = fusion(G["peau"] + G["masse"])
        L.append(tendre(src, n_peau, h, sol, serre))
        bpy.data.objects.remove(src)
    L += [copy(q) for q in G["lo"]]
    for q in L:
        q.data.materials.clear()
        for k in list(q.data.color_attributes):
            q.data.color_attributes.remove(k)
        P = getV(q)
        P[:, 2] = np.maximum(P[:, 2], sol)
        setV(q, P)
    log("leger : peau %d, fines %d, a la main %d" % (tris(L[len(G["fin"])]) if n_peau else 0, sum(tris(q) for q in L[:len(G["fin"])]), n_lo))
    lo = join(L, nm)
    oriente(lo)
    if cache:
        voir(lo)
    dos_visibles(lo)
    for q in G["masse"] + G["lo"]:
        bpy.data.objects.remove(q)
    hi = join(G["peau"] + G["fin"] + G["img"], nm + "_hi")
    dist = dist or dim * 2.0 + 50
    cible = cible or (0, 0, H_ * .45)
    vue = dict(samples=24, res=(620, 620))
    redresse(hi, lo)
    saillie = ecart(hi, lo, saillie or max(2.0, h * 1.1))
    if MESURE[0]:
        log("MESURE", nom)
        bpy.data.objects.remove(hi)
        bpy.data.objects.remove(lo)
        return
    if ESSAI[0]:
        lo.hide_render = True
        preview("tmp_a", cible, dist, az=az, el=el, **vue)
        preview("tmp_b", cible, dist, az=0, el=56, **vue)
        lo.hide_render, hi.hide_render = False, True
        lo.data.materials.clear()
        lo.data.materials.append(paint("argile", (.2, .2, .21), (.3, .3, .31), (.4, .4, .4), edge=.0, ao=6))
        preview("tmp_c", cible, dist, az=az, el=el, samples=10, res=(620, 620))
        bande(("tmp_a", "tmp_b", "tmp_c"), nm + "_essai")
        log("LEGER", nom, tris(lo), "triangles")
        bpy.data.objects.remove(hi)
        bpy.data.objects.remove(lo)
        return
    unwrap(lo, 62, ilot or .006)
    cuit(hi, lo, nm[3:], res, touche=touche, saillie=saillie)
    bpy.data.objects.remove(hi)
    P = getV(lo)
    v = P[P[:, 2] > min(-1, P[:, 2].max() - 1)]
    m = np.ptp(v, axis=0)
    log("COTES %s : %.0f x %.0f x %.0f (X x Y x H) bas %.0f, %d triangles, jeu x %.0f..%.0f y %.0f..%.0f" % (nom, m[0], m[1], P[:, 2].max(), P[:, 2].min(), tris(lo), v[:, 0].min(), v[:, 0].max(), -v[:, 1].max(), -v[:, 1].min()))
    export(lo, nm)
    preview("tmp_a", cible, dist, az=az, el=el, **vue)
    preview("tmp_b", cible, dist, az=0, el=56, **vue)
    bande(("tmp_a", "tmp_b"), nm)
    bpy.data.objects.remove(lo)


# ================================================================== Formes legeres faites a la main
def bx(X0, X1, Y0, Y1, Z0, Z1, mat="mid", sans="b"):
    """Boite legere ; sans : faces omises (b dessous, t dessus, x X y Y cotes)."""
    V = [(x, y, z) for z in (Z0, Z1) for x, y in ((X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1))]
    F = {"b": (3, 2, 1, 0), "t": (4, 5, 6, 7), "y": (0, 1, 5, 4), "X": (1, 2, 6, 5), "Y": (2, 3, 7, 6), "x": (3, 0, 4, 7)}
    return mode(mesh("bx", V, [f for k, f in F.items() if k not in sans], M[mat], False), "lo")


def bxc(X0, X1, Y0, Y1, Z0, Z1, ch=2.5, axe="x", bouts=(1, 1), mat="mid", bas=False):
    """Boite legere a quatre aretes abattues, tiree le long de axe ; bas : garder le dessous."""
    if axe == "x":
        a0, a1, b0, b1, l0, l1 = Y0, Y1, Z0, Z1, X0, X1
        f = lambda a, b, l: (l, a, b)
    elif axe == "y":
        a0, a1, b0, b1, l0, l1 = X0, X1, Z0, Z1, Y0, Y1
        f = lambda a, b, l: (a, l, b)
    else:
        a0, a1, b0, b1, l0, l1 = X0, X1, Y0, Y1, Z0, Z1
        f = lambda a, b, l: (a, b, l)
    S = [(a0 + ch, b0), (a1 - ch, b0), (a1, b0 + ch), (a1, b1 - ch), (a1 - ch, b1), (a0 + ch, b1), (a0, b1 - ch), (a0, b0 + ch)]
    V = [f(a, b, l) for l in (l0, l1) for a, b in S]
    F = [(i, (i + 1) % 8, (i + 1) % 8 + 8, i + 8) for i in range(8) if bas or axe == "z" or i != 0]
    F += [tuple(range(8))[::-1]] * bouts[0] + [tuple(range(8, 16))] * bouts[1]
    q = mesh("bxc", V, F, M[mat], False)
    c = np.array(((X0 + X1) / 2, (Y0 + Y1) / 2, (Z0 + Z1) / 2))
    p = q.data.polygons[1]
    if float((np.array(p.center) - c) @ np.array(p.normal)) < 0:
        q.data.flip_normals()
    return mode(q, "lo")


def bouchon(x, y, z0, z1, mat, e=.9):
    """Fond de texture pour le bout nu d'un module (x : abscisse du bout, y : demi-epaisseur)."""
    s = 1 if x > 0 else -1
    q = mesh("bouchon", [(x + s * e, -y + .1, z0), (x + s * e, y - .1, z0), (x + s * e, y - .1, z1), (x + s * e, -y + .1, z1)], [(0, 1, 2, 3) if s > 0 else (3, 2, 1, 0)], M[mat], False)
    return mode(q, "img")


def section(w, h, n, g, jeu=.09):
    """Section taillee a la hache : n pans dans un ovale w x h. Renvoie les sommets du polygone."""
    a = (np.arange(n) + .5) / n * TAU + g.normal(0, .09, n) * 6 / n + g.uniform(0, TAU / n)
    d = np.sqrt((np.cos(a) * w / 2) ** 2 + (np.sin(a) * h / 2) ** 2) * (1 - g.uniform(0, jeu, n))
    S = []
    for k in range(n):
        j = (k + 1) % n
        A_ = np.array(((math.cos(a[k]), math.sin(a[k])), (math.cos(a[j]), math.sin(a[j]))))
        S.append(np.linalg.solve(A_, (d[k], d[j])))
    S = np.array(S)
    S[:, 0] = np.clip(S[:, 0], -w / 2, w / 2)
    S[:, 1] = np.clip(S[:, 1], -h / 2, h / 2)
    return S


def rondin(o, a, b, w, h=None, seed=0, mat="wood", n=7, pa=0.0, pb=0.0, x=(1, 0, 0), coeur="clair", fin=0.0, lo=True, cap=(False, True), rug=1.0, arc=0.0, t=None, pointe=.22, pas=3.4, etq="img"):
    """Bois rond degrossi a la hache de a vers b : pans francs, fentes, bouts scies (cernes) ou tailles en pointe (pa, pb)."""
    h = h or w
    g = rng(seed * 7 + 3)
    a, b = np.asarray(a, float), np.asarray(b, float)
    L = float(np.linalg.norm(b - a))
    S = section(w, h, n, g)
    sub = max(3, int(round(26 / n)) + 1)
    C = np.concatenate([S[k] + (S[(k + 1) % n] - S[k]) * np.linspace(0, 1, sub, endpoint=False)[:, None] for k in range(n)])
    m = len(C)
    u0 = np.linspace(pa, L - pb, max(3, int((L - pa - pb) / pas)))
    R = []                                                   # (z, echelle, matiere, teinte)
    cernes = lambda z, s, k0: [(z, k0 * q, 1, .5 + .42 * math.cos(q * max(w, h) * 1.9)) for q in ((.97, .84, .70, .55, .40, .25, .10, .004)[::s])]
    R += cernes(0, -1, pointe if pa else .94)
    if pa:
        R += [(pa * q, pointe + (1 - pointe) * q, 1, .55) for q in np.linspace(0, 1, 6)[:-1]]
    R += [(z, 1.0, 0, None) for z in u0]
    if pb:
        R += [(L - pb * q, pointe + (1 - pointe) * q, 1, .55) for q in np.linspace(0, 1, 6)[:-1][::-1]] if False else [(L - pb + pb * q, 1 - (1 - pointe) * q, 1, .55) for q in np.linspace(0, 1, 6)[1:]]
    R += cernes(L, 1, pointe if pb else .94)
    z, k, c = (np.array([r[i] for r in R], float) for i in range(3))
    te = g.uniform(.2, .8) if t is None else t
    T = np.array([te if r[3] is None else r[3] for r in R])
    eff = 1 - fin * z / L
    V = np.concatenate([(C[None] * (k * eff)[:, None, None]), np.broadcast_to(z[:, None, None], (len(z), m, 1))], 2).reshape(-1, 3)
    th = np.tile(np.arange(m) / m * TAU, len(z))
    ez = np.repeat(z, m)
    r0 = min(w, h) / 2
    q = np.stack([np.cos(th) * w / 11, np.sin(th) * h / 11, ez / 70 + seed * 1.7], 1)
    f = fbm(q * 1.3, 4, seed, ridged=True)
    dv = (np.clip(fbm(q * (2.2, 2.2, 3), 3, seed + 2), -1, 1) * r0 * .07 - np.clip(f - .64, 0, .3) * r0 * .85) * rug
    dv *= np.repeat(np.where(k < .9, .25, 1.0), m)
    n2 = np.concatenate([V[:, :2] / (np.linalg.norm(V[:, :2], axis=1)[:, None] + 1e-6), 0 * V[:, :1]], 1)
    V = V + n2 * dv[:, None]
    F = [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(len(z) - 1) for j in range(m)]
    hi = mesh("rondin", V, F, M[mat])
    hi.data.materials.append(M[coeur])
    mi = np.repeat([1 if c[i] or c[i + 1] else 0 for i in range(len(z) - 1)], m)
    hi.data.polygons.foreach_set("material_index", mi.astype(np.int32))
    set_col(hi, "tint", np.clip(np.repeat(T, m) + .22 * np.clip(.6 - f, -.5, .5), 0, 1).astype(np.float32))
    net(hi, 26)
    out = [mode(hi, etq)]
    if lo:
        Z = [(0, pointe if pa else 1)] + ([(pa, 1)] if pa else []) + ([(L * .5, 1)] if arc else []) + ([(L - pb, 1)] if pb else []) + [(L, pointe if pb else 1)]
        V = [(p[0] * q * (1 - fin * zz / L), p[1] * q * (1 - fin * zz / L), zz) for zz, q in Z for p in S]
        F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(Z) - 1) for j in range(n)]
        F += [tuple(range(n))[::-1]] * bool(cap[0]) + [tuple(range((len(Z) - 1) * n, len(Z) * n))] * bool(cap[1])
        out.append(mode(mesh("rondin_lo", V, F, M[mat], False), "lo"))
    for q in out:
        aligne(q, a, b, x)
        if arc:
            P = getV(q)
            s = np.clip((P - a) @ (b - a) / L ** 2, 0, 1)
            P[:, 2] += arc * 4 * s * (1 - s)
            setV(q, P)
    o += out
    return out


def poutre(o, a, b, w, h, seed, mat="wood", x=(1, 0, 0), k=.97, sans=(), **kw):
    """Madrier et sa boite legere exacte ; sans : bouts omis (0 : cote a, 1 : cote b)."""
    q = mode(madrier(a, b, w, h, seed, mat, x, **kw), "img")
    a, b = np.asarray(a, float), np.asarray(b, float)
    L = float(np.linalg.norm(b - a))
    B = bx(-w / 2 * k, w / 2 * k, -h / 2 * k, h / 2 * k, 0, L, mat, ("b" if 0 in sans else "") + ("t" if 1 in sans else ""))
    arc = kw.get("arc", 0)
    aligne(B, a, b, x)
    if arc:
        P = getV(B)
        P[:, 2] += arc * .6
        setV(B, P)
    o += [q, B]
    return q


def champ_face(o, f, Y0, Y1, Z0, Z1, x, mat, s=1, pas=1.0, t=.5):
    """Face verticale sculptee par un champ : f(y, z) -> relief en cm vers le dehors ; s : sens de la face le long de X."""
    y, z = np.meshgrid(np.linspace(Y0, Y1, int((Y1 - Y0) / pas) + 1), np.linspace(Z0, Z1, int((Z1 - Z0) / pas) + 1), indexing="ij")
    q = nappe(np.stack([x + s * f(y, z), y, z], -1), mat, t=t)
    if getN(q)[:, 0].mean() * s < 0:
        q.data.flip_normals()
    o.append(mode(net(q, 40), "img"))
    return q


def lien(o, c, d, w, h, seed, tours=4, r=1.5, mat="chanvre", lo=True, x=(1, 0, 0), n=8, carre=4.0, bas=False, noeud_=True):
    """Corde serree autour d'une piece : c centre, d axe, section w x h."""
    g = rng(seed)
    c, d = np.asarray(c, float), np.asarray(d, float)
    d = d / np.linalg.norm(d)
    f = lambda a, e: np.stack([np.sign(np.cos(a)) * np.abs(np.cos(a)) ** (2 / carre) * (w / 2 + e), np.sign(np.sin(a)) * np.abs(np.sin(a)) ** (2 / carre) * (h / 2 + e)], 1)
    L = 2 * r * tours * .94
    out = []
    a = np.linspace(0, TAU, 37)
    for i in range(tours):
        z = -L / 2 + (i + .5) * L / tours
        p = np.c_[f(a, r * .6), z + g.normal(0, r * .12) + r * .35 * np.sin(a + i)]
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
        for k in range(2):
            e = s / (r * 2.4) + k * math.pi + i
            q = p + np.c_[p[:, :2] / np.linalg.norm(p[:, :2], axis=1)[:, None] * (np.cos(e) * r * .42)[:, None], np.sin(e) * r * .42]
            out.append(mode(teinte(tube(q, [r * .66] * len(q), 5, M[mat]), g.uniform(.3, .8)), "img"))
    if noeud_:                                               # noeud et deux brins qui pendent
        a0 = g.uniform(.3, 1.2)
        p = np.r_[f(np.array([a0]), r * 1.6)[0], 0]
        out.append(mode(place(ico(2, M[mat]), tuple(p), s=r * 1.9), "img"))
        u = p / np.linalg.norm(p)
        for k in (-1, 1):
            q = echine([p, p + u * r * 2 + (0, 0, k * r * 1.5), p + u * r * 2.0 + (k * r * 1.2, 0, k * r * 1.5 - r * 4.5)], 8)
            out.append(mode(tube(q, np.linspace(r * .6, r * .4, 8), 5, M[mat]), "img"))
    if lo:
        b = np.arange(n) / n * TAU + TAU / n / 2
        A, B_ = f(b, r * 1.25), f(b, -r)
        V = [(*p, z) for z in (-L / 2, L / 2) for p in A] + [(*p, L / 2) for p in B_] + ([(*p, -L / 2) for p in B_] if bas else [])
        F = [(j, (j + 1) % n, (j + 1) % n + n, j + n) for j in range(n)] + [(j + n, (j + 1) % n + n, (j + 1) % n + 2 * n, j + 2 * n) for j in range(n)]
        F += [((j + 1) % n, j, j + 3 * n, (j + 1) % n + 3 * n) for j in range(n)] if bas else []
        out.append(mode(mesh("lien_lo", V, F, M[mat], False), "lo"))
    for q in out:
        aligne(q, c, c + d, x)
    o += out
    return out


def pierre(o, X0, X1, Y0, Y1, Z0, Z1, seed, mat, ch=2.6, axe="x", bouts=(1, 1), n=8, usure=1.0, dur=False, bas=False, r=Z3, lo=True, t=None, joint=.5, long=(0, 0)):
    """Une pierre de mur : detaillee (long : de combien elle depasse les bouts du module) et legere a aretes abattues."""
    x0, x1 = X0 - long[0], X1 + long[1]
    j = joint
    if dur:
        q = taille(x1 - x0 - 2 * j, Y1 - Y0, Z1 - Z0 - 2 * j, seed, M[mat], n + 3, ch * 1.4, .7 * usure, .6)
        P = getV(q)
        setV(q, P + getN(q) * (fbm(P / 13 + seed, 4, seed) * .55)[:, None])
    else:
        q = block(x1 - x0 - 2 * j, Y1 - Y0, Z1 - Z0 - 2 * j, seed, M[mat], n, usure)
    if t is not None:
        teinte(q, t)
    c = ((X0 + X1) / 2, (Y0 + Y1) / 2, Z0)
    place(q, ((x0 + x1) / 2 - c[0], 0, j))
    L = [mode(q, "img")]
    if lo:
        L.append(place(bxc(X0 + j * (long[0] == 0), X1 - j * (long[1] == 0), Y0 + .4, Y1 - .4, Z0 + j, Z1 - j, ch, axe, bouts, mat, bas), tuple(-k for k in c)))
    o += pose(L, c, r)
    return L


# ================================================================== Murs
def murbois_p():
    """Poteau : gros pieu equarri, tete taillee en pointe, deux ligatures, coins de bois au pied. 34 x 34 x 230."""
    debut()
    o = []
    rondin(o, (0, 0, -8), (0, 0, 230), 29.5, 29.5, 6001, "wood", 8, 0, 22, pointe=.30, cap=(False, True))
    lien(o, (0, 0, 60), ZZ, 30, 30, 6002, 5, 1.7, n=8, carre=2.6)
    lien(o, (0, 0, 166), ZZ, 30, 30, 6003, 5, 1.7, n=8, carre=2.6)
    for i, a in enumerate((40, 130, 220, 310)):              # cales
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        q = madrier((c * 15.5, s * 15.5, -8), (c * 11.5, s * 11.5, 22 + 4 * (i % 2)), 11, 6, 6004 + i, "poutre", (-s, c, 0), casse=(0, .3))
        o += bte(q, 1.0)
    rivets(R := [], [(0, 15.6, 196), (0, -15.6, 196), (15.6, 0, 196), (-15.6, 0, 196)], [(0, 1, 0), (0, -1, 0), (1, 0, 0), (-1, 0, 0)], 2.2, "fer")
    o += mode(R, "img")
    rendre(o, "MurBois_P", 400, 512, dist=560, touche=2.4)


def murbois_b():
    """Bras : trois pieux serres, deux lisses fendues de chaque cote, ligatures. x de 0 a 50, epaisseur 26, haut 214."""
    debut()
    o = []
    for i, (x, z, w) in enumerate(((8.4, 200, 17), (24.8, 207, 16.4), (41.5, 198, 17))):
        rondin(o, (x, (.6, -.5, 0)[i], -8), (x + (.3, -.4, 0)[i], 0, z), w, 16.5, 6010 + i, "wood" if i != 1 else "grise", 6, 0, 15, pointe=.30, t=(.35, .62, .48)[i])
    for k, z in enumerate((60, 166)):
        for s in (-1, 1):                                    # la lisse file d'une case a l'autre
            q = madrier((-4, s * 9.6, z), (64, s * 9.6, z), 5.6, 13.5, 6020 + k, "poutre", (0, 1, 0), t=.5, usure=.8)
            o += [mode(q, "img"), bx(8, 50, s * 9.6 - 2.9, s * 9.6 + 2.9, z - 6.7, z + 6.7, "poutre", "xX" + ("Y" if s < 0 else "y"))]
        lien(o, (25 + 5 * k, 0, z), (.16 * (1 if k else -1), 0, 1), 7, 25.4, 6030 + k, 3, 1.5, n=4, carre=9, lo=False) if False else None
        for s in (-1, 1):                                    # croix de corde
            for e in (-1, 1):
                x0 = 25.5
                P = echine([(x0 - 9 * e, s * 8.4, z - 9.5), (x0 - 6 * e, s * 13.0, z - 6.4), (x0, s * 13.4 + .8 * s * (e > 0), z), (x0 + 6 * e, s * 13.0, z + 6.4), (x0 + 9 * e, s * 8.4, z + 9.5)], 16)
                KV.corde(R := [], P, 1.5, 1, "chanvre")
                P2 = P + (2.6 * e, 0, -2.4)
                KV.corde(R, P2, 1.5, 1, "chanvre")
                o += mode(R, "img")
                o.append(mode(boyau(P[[1, 8, 14]] + (1.2 * e, 0, -1), 2.3, 3, "chanvre"), "lo"))
    o.append(bouchon(50, 8, -6, 184, "poutre"))
    rendre(o, "MurBois_B", 400, 512, dist=560, cible=(25, 0, 104), touche=2.4, saillie=2.6)


ZP = (0, 41, 77, 112, 147, 182, 213, 238)                    # assises du mur de pierre, communes a tout ce qui le touche


def murpierre_p():
    """Poteau : pile de blocs chacun un peu de travers, chapeau a quatre pentes. 34 x 34 x 250."""
    debut()
    g = rng(6100)
    o = [mode(place(taille(26, 26, 236, 6099, M["moels"], 5, 1, 0, 0), (0, 0, -8)), "img")]
    Z = (-8, 34, 70, 102, 138, 170, 204, 229)
    for i, (a, b) in enumerate(zip(Z, Z[1:])):
        w, d = ((34, 33), (31, 33), (33, 30.5), (31, 32), (32.6, 31), (30.5, 32), (31.5, 31))[i]
        pierre(o, -w / 2, w / 2, -d / 2, d / 2, a, b, 6101 + i, ("moels", "moel", "moel", "moels", "moel", "moel", "moels")[i], 3.4, "z", (0, 1), 8, 1.05, r=(0, 0, g.normal() * 2.0), t=(.3, .7, .45, .5, .8, .35, .5)[i])
    q = block(34, 34, 21, 6120, M["moel"], 9, .9)            # chapeau
    P = getV(q)
    k = sstep(6, 21, P[:, 2])
    P[:, :2] *= (1 - .50 * k * np.maximum(np.abs(P[:, :1]), np.abs(P[:, 1:2]))[:, 0] / 17)[:, None]
    P[:, 2] = np.minimum(P[:, 2], 21.5 - .55 * np.maximum(np.abs(P[:, 0]), np.abs(P[:, 1])) + 1.0)
    setV(q, P)
    o.append(mode(place(teinte(net(q, 30), .75), (0, 0, 229)), "img"))
    V = [(x * 17 * k, y * 17 * k, z) for z, k in ((229.5, .98), (240, 1.0), (249.6, .22)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    o.append(mode(mesh("chapeau", V, [(i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + (j + 1) % 4 + 4, i * 4 + j + 4) for i in range(2) for j in range(4)] + [(8, 9, 10, 11)], M["moel"], False), "lo"))
    rendre(o, "MurPierre_P", 400, 512, dist=600, touche=2.6, saillie=3.0)


def murpierre_b():
    """Bras : moellons a joints creux ; les pierres paires passent d'une case a l'autre. x de 0 a 50, epaisseur 26, haut 238."""
    debut()
    g = rng(6130)
    o = [mode(place(taille(100, 19, 236, 6129, M["moels"], 5, 1, 0, 0), (40, 0, -8)), "img"), bx(0, 50, -9.4, 9.4, -6, 226, "moels", "bx")]
    EP = (26, 24.4, 25.6, 23.6, 25.2, 24.2, 26)
    C = (36, 0, 21, 0, 30, 0, 24)                            # demi-longueur de la pierre a cheval sur la limite ; 0 : joint sur la limite
    k = 0
    for i, (a, b) in enumerate(zip(ZP, ZP[1:])):
        a = -8 if i == 0 else a
        e = EP[i] / 2
        m = ("moels", "moel", "moel", "moels", "moel", "moel", "moels")[i]
        if C[i]:
            x = 50 - C[i]
            pierre(o, x, 50, -e, e, a, b, 6140 + i, m, 3.0, "x", (1, 0), 10, .95, t=(.35, 0, .72, 0, .55, 0, .62)[i], long=(0, C[i]))
            if x > 17:
                pierre(o, 0, x, -e + .8, e - .8, a, b, 6150 + i, ("moel", "moels")[k % 2], 3.0, "x", (0, 1), 8, 1.1, t=.45, long=(6, 0))
                k += 1
        else:
            x = (0, 32, 0, 0, 0, 29, 0)[i]
            if x:
                pierre(o, 0, x, -e + .6, e - .6, a, b, 6150 + i, "moels", 3.0, "x", (0, 1), 8, 1.1, long=(6, 0))
                pierre(o, x, 50, -e, e, a, b, 6160 + i, m, 3.0, "x", (1, 1), 8, 1.1)
            else:
                pierre(o, 0, 50, -e, e, a, b, 6160 + i, m, 3.0, "x", (0, 1), 9, 1.1, long=(6, 0))
    o.append(bouchon(50, 13, -6, 236, "moels"))
    rendre(o, "MurPierre_B", 400, 512, dist=600, cible=(25, 0, 112), touche=2.6, saillie=3.0)


def point(o, P, r, mat="etoi", trou=True, n=(0, 0, 1), k=3, lo=True):
    """Un point de couture lumineux : fil en arche, trou aux deux bouts."""
    P = np.asarray(P, float)
    S = echine(P, 14)
    o.append(mode(teinte(tube(S, np.full(14, r), 7, M[mat]), .7), "img"))
    if lo:
        o.append(mode(boyau(S[[0, 7, 13]] if len(P) > 2 else S[[0, 13]], r * 1.15, k, mat), "lo"))


ZF = (0, 58, 112, 164, 214, 254)


def murfort_p():
    """Poteau : pierre noire en gros blocs, agrafes de fil d'etoilite sur les joints, clou d'etoile au sommet. 34 x 34 x 270."""
    debut()
    o = [mode(place(taille(27, 27, 254, 6199, M["noires"], 5, 1, 0, 0), (0, 0, -8)), "img")]
    for i, (a, b) in enumerate(zip(ZF, ZF[1:])):
        w = (34, 32, 31.4, 32, 31)[i]
        pierre(o, -w / 2, w / 2, -w / 2, w / 2, a - 8 * (i == 0), b, 6201 + i, ("noires", "noire", "noires", "noire", "noires")[i], 4.4, "z", (0, 1), 8, 1.2, True, t=(.4, .7, .5, .8, .5)[i])
    q = taille(34, 34, 16, 6210, M["noire"], 13, 3, .6, .4)
    P = getV(q)
    P[:, 2] = np.minimum(P[:, 2], 17.5 - .56 * np.maximum(np.abs(P[:, 0]), np.abs(P[:, 1])))
    setV(q, P)
    o.append(mode(place(net(q, 27), (0, 0, 254)), "img"))
    V = [(x * 17 * k, y * 17 * k, z) for z, k in ((254.4, 1), (262, 1.0), (270.4, .30)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    o.append(mode(mesh("chapeau", V, [(i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + (j + 1) % 4 + 4, i * 4 + j + 4) for i in range(2) for j in range(4)] + [(8, 9, 10, 11)], M["noire"], False), "lo"))
    e = enveloppe([(math.cos(a) * (9.5 if i % 2 == 0 else 3.0), math.sin(a) * (9.5 if i % 2 == 0 else 3.0), 0) for i, a in enumerate(np.arange(8) * TAU / 8 + TAU / 8)] + [(0, 0, 3.2)], "etoi")
    P = getV(e)                                              # clou en etoile a quatre branches
    o.append(mode(mesh("clou", [(math.cos(a) * (9.0 if i % 2 == 0 else 2.4), math.sin(a) * (9.0 if i % 2 == 0 else 2.4), 267.0 if i % 2 == 0 else 270.6) for i, a in enumerate(np.arange(8) * TAU / 8)] + [(0, 0, 272.6)], [(i, (i + 1) % 8, 8) for i in range(8)], M["etoc"], False), "img"))
    bpy.data.objects.remove(e)
    for i, z in enumerate((112, 214)):                       # deux joints agrafes, un point fin par face
        for k in range(4):
            L = []
            for y in ((-5, 4) if (i + k) % 2 else (1,)):
                x = 16.0
                point(L, [(x - 2, y - 2.5, z - 8), (x + .5, y - 2, z - 6), (x + .8, y, z), (x + .5, y + 2, z + 6), (x - 2, y + 2.5, z + 8)], .95, "etoc", lo=False)
            o += pose(L, r=(0, 0, 90 * k))
    rendre(o, "MurFort_P", 400, 512, dist=640, touche=2.4, saillie=3.0)


def murfort_b():
    """Bras : grands blocs noirs, la limite entre deux cases est une plaie recousue de fil d'etoilite. x de 0 a 50, epaisseur 26, haut 254."""
    debut()
    o = [mode(place(taille(100, 20, 246, 6229, M["noires"], 5, 1, 0, 0), (40, 0, -8)), "img"), bx(0, 50, -10, 10, -6, 246, "noires", "bx")]
    for i, (a, b) in enumerate(zip(ZF, ZF[1:])):
        e = (26, 24, 25, 24, 25.6)[i] / 2
        m = ("noires", "noire", "noires", "noire", "noires")[i]
        if i in (1, 3):                                      # assise liee : un bloc a cheval sur la limite, un joint pres du poteau
            x = (0, 27, 0, 31, 0)[i]
            pierre(o, x, 50, -e, e, a, b, 6230 + i, m, 3.4, "x", (1, 0), 11, 1.1, True, t=(.4, .7, .45, .8, .5)[i], long=(0, 50 - x), joint=.7)
            pierre(o, 0, x, -e + .8, e - .8, a, b, 6240 + i, "noires", 3.4, "x", (0, 1), 9, 1.1, True, t=.55, long=(6, 0), joint=.7)
        else:
            pierre(o, 0, 50, -e, e, a - 8 * (i == 0), b, 6230 + i, m, 3.4, "x", (0, 1), 10, 1.0, True, t=(.4, .7, .45, .8, .5)[i], long=(6, 0), joint=.7)
    for s in (-1, 1):                                        # +Y et -Y : pentes opposees, le fil reste droit d'une case a l'autre
        for i, (z, x0, ep) in enumerate(((22, 41, 12.7), (40, 43, 12.7), (126, 42, 12.2), (143, 40.5, 12.2), (226, 42, 12.5), (240, 43, 12.5))):
            p = -s * .55 * (1 if i % 2 else -1)
            f = lambda x, y: (x, s * y, z + p * (50 - x))
            S = echine([f(x0, ep - 2.4), f(x0 + .8, ep + .5), f(x0 + 4, ep + .9), f(50, ep + 1.0), f(58, ep + .9)], 18)
            o.append(mode(teinte(tube(S, [1.0] * 18, 7, M["etoc"]), .6), "img"))
            L = []
            oeillet(L, f(x0, ep + .2), (0, s, 0), 1.5, "fer")
            o += L
    for i, y in enumerate((-4.5, 4.5)):                      # par-dessus le mur
        f = lambda x, z: (x, y * (1 + (50 - x) * .05 * (1 if i else -.6)), z)
        o.append(mode(teinte(tube(echine([f(41, 251), f(42, 253.8), f(45, 254.6), f(50, 254.8), f(58, 254.6)], 18), [1.0] * 18, 7, M["etoc"]), .6), "img"))
    o.append(bouchon(50, 13, -6, 252, "noires"))
    rendre(o, "MurFort_B", 400, 512, dist=640, cible=(25, 0, 124), touche=2.4, saillie=3.0)


def cloture_p():
    """Poteau de cloture : piquet court taille en pointe, pierres au pied, deux ligatures. Haut 95."""
    debut()
    o = []
    rondin(o, (0, 0, -8), (.8, .4, 95), 17.5, 17.5, 6301, "wood", 7, 0, 11, pointe=.34)
    for k, z in enumerate((36, 70)):
        lien(o, (.4, .2, z), ZZ, 18, 18, 6302 + k, 3, 1.6, n=7, carre=2.4)
    for i, (a, s) in enumerate(((20, 15), (110, 13), (195, 16), (290, 12))):
        c, d = math.cos(math.radians(a)), math.sin(math.radians(a))
        q = caillou(s, s * .85, s * .95, 6310 + i, ("moel", "moels")[i % 2], 14, 3)
        o.append(mode(place(q, (c * (17 - s * .46), d * (17 - s * .46), 1.5), (0, 0, a)), "fin"))
    rendre(o, "Cloture_P", 260, 512, dist=330, touche=1.8, cache=False)


def cloture_b():
    """Bras de cloture : deux perches fendues et un demi-piquet. x de 0 a 50."""
    debut()
    o = []
    for k, (z, w) in enumerate(((36, 9.5), (70, 10.5))):
        q = rondin(o, (-3, 0, z), (100, 0, z), w, w, 6320 + k, "grise" if k else "wood", 6, x=(0, 0, 1), lo=False, t=.6 - .2 * k)
        S = section(w, w, 6, rng((6320 + k) * 7 + 3))
        S = sorted([tuple(p) for p in S], key=lambda p: math.atan2(p[1], p[0]))
        L = mode(mesh("perche", [(p[0], p[1], x) for x in (0, 50) for p in S], [(i, (i + 1) % 6, (i + 1) % 6 + 6, i + 6) for i in range(6)], M["wood"], False), "lo")
        o.append(aligne(L, (0, 0, z), (1, 0, z), (0, 0, 1)))
    for s, x in ((1, 31),):                                  # piquet intermediaire, devant puis derriere
        q = madrier((x, -6.4, -8), (x + 1.5, -6.0, 84), 9, 4.6, 6330, "wood", casse=(0, .5))
        o += bte(q, 1.0)
        for z in (36, 70):
            for e in (-1, 1):
                P = echine([(x - 6 * e, 1, z - 7), (x - 5 * e, -7.6, z - 5.5), (x, -9.8, z), (x + 5 * e, -7.6, z + 5.5), (x + 6 * e, 1, z + 7)], 14)
                KV.corde(R := [], P, 1.3, 1, "chanvre")
                o += mode(R, "img")
                o.append(mode(boyau(P[[1, 7, 12]], 1.7, 3, "chanvre"), "lo"))
    o.append(bouchon(50, 3.6, 33, 39, "clair"))
    rendre(o, "Cloture_B", 200, 512, dist=330, cible=(25, 0, 42), touche=1.8, cache=False, saillie=2.4)


# ================================================================== Portes
def portebois_c():
    """Cadre de porte : deux montants doubles, linteau lie de corde, bobine porte-bonheur. 34 x 100 x 230, passage 76 x 200."""
    debut()
    o = []
    for s in (-1, 1):
        for i, x in enumerate((-8.2, 8.2)):
            rondin(o, (x, s * 44, -8), (x, s * 44, (230, 224, 226, 229)[i + (s > 0) * 2]), 16.6, 12, 6401 + i + 3 * (s > 0), ("wood", "grise")[(i + (s > 0)) % 2], 6, 0, 15, pointe=.32, cap=(False, True))
        lien(o, (0, s * 44, 48), ZZ, 33, 12, 6410 + s, 4, 1.6, carre=7)
        lien(o, (0, s * 36.5, 209.5), YY, 33, 20, 6414 + s, 4, 1.7, carre=3.4, bas=True)
    rondin(o, (0, -50, 209.5), (0, 50, 209.5), 32, 19, 6420, "wood", 8, x=(1, 0, 0), cap=(True, True), rug=.8)
    o += bte(madrier((0, -39, .5), (0, 39, .5), 30, 5, 6424, "poutre", usure=1.2), 1.0)      # seuil use
    b = bobine(6.5, 13, 6430, "clair", "vin", .74, 2.0, seg=18)                              # bobine pendue au linteau
    for q in b:
        place(q, (18.5, 10, 184))
    o += mode(b, "img")
    o.append(mode(place(lathe([(6.4, 184), (6.4, 197)], 7, M["clair"]), (18.5, 10, 0)), "lo"))
    fil(o, echine([(17, 12, 212), (18.4, 10, 206), (18.5, 10, 197)], 8), .8, "chanvre", 3)
    fil(o, echine([(24, 10, 190), (25.4, 11.5, 180), (24.4, 13, 171)], 8), .7, "vin", 3)
    rendre(o, "PorteBois_C", 900, 1024, dist=560, cible=(0, 0, 108), touche=2.4, saillie=2.6)


def ferrure(o, y0, y1, z, x, seed, s=1, h=7.0, vol=True):
    """Penture de fer forge sur le vantail : bande cloutee finie en fourche."""
    L = [madrier((x, y0, z), (x, y1 + 12 * s, z), 2.4, h, seed, "fer", usure=.5)] if False else []
    d = 1 if y1 > y0 else -1
    L.append(madrier((x, y0, z), (x, y1 - 11 * d, z), 2.4, h, seed, "fer", usure=.5))
    for e in ((-1, 1) if vol else ()):
        L.append(tube(echine([(x, y1 - 14 * d, z + e * 1), (x, y1 - 6 * d, z + e * 6), (x, y1 - 1 * d, z + e * 9), (x, y1 - 5 * d, z + e * 12.5)], 12), np.linspace(2.4, 1.0, 12), 6, M["fer"]))
    rivets(L, [(x + (1.1 if x > 0 else -1.1), y0 + (y1 - y0) * k, z) for k in (.12, .36, .60, .82)], (1 if x > 0 else -1, 0, 0), 1.7, "fer")
    o += mode(L, "img")
    a, b = sorted((y0, y1 - 8 * d))
    o.append(bx(min(x, x - 1.3), max(x, x + 1.3), a, b, z - h / 2, z + h / 2, "fer", "bx" if x > 0 else "bX"))


def portebois_v():
    """Vantail de bois : cinq planches, traverses en Z au dos, pentures devant, anneau, piece de cuir recousue. 90 x 200, pivot sur le gond."""
    debut()
    g = rng(6450)
    o = []
    for i in range(5):                                       # le vantail part vers -Y dans Blender, donc vers +Y dans le jeu
        y = -1 - 17.6 * (i + .5)
        q = madrier((0, y, 5), (g.normal() * .4, y, 202 - (2, 0, 3.5, .5, 2.5)[i]), 5.4, 17.2, 6451 + i, ("wood", "poutre", "wood", "grise", "wood")[i], casse=(0, .10), usure=1.0)
        o.append(mode(q, "img"))
    o.append(bx(-2.7, 2.7, -89, -1, 5, 201, "wood", ""))
    for z in (32, 172):
        q = madrier((-4.6, -4, z), (-4.6, -86, z), 4.4, 14, 6460 + z, "poutre", usure=.9)
        o += [mode(q, "img"), bx(-6.6, -2.6, -86, -4, z - 7, z + 7, "poutre", "X")]
    o += bte(madrier((-4.4, -9, 40), (-4.4, -81, 164), 4, 13, 6464, "poutre", usure=.9), 1.0)
    for z in (40, 164):
        ferrure(o, 0, -78, z, 3.6, 6466 + z)
        o.append(mode(lathe([(.01, z - 9), (3.4, z - 9), (3.6, z), (3.4, z + 9), (.01, z + 9)], 12, M["fer"]), "img"))
        o.append(mode(lathe([(3.5, z - 9), (3.5, z + 9), (.5, z + 9.2)], 6, M["fer"], smooth=False, cap=False), "lo"))
    t = np.linspace(0, TAU, 25)                              # anneau et sa plaque, des deux cotes
    for s in (-1, 1):
        o.append(mode(place(taille(2.4, 11, 16, 6470, M["fer"], 6, 1, 0, 0), (s * 3.6, -76, 96)), "img"))
        o.append(mode(tube(np.stack([s * (5.6 + 0 * t), -76 + np.sin(t) * 6.5, 99 + np.cos(t) * 6.5 - 3], 1), [1.4] * 25, 6, M["laiton"]), "img"))
        o.append(bx(*sorted((s * 2.7, s * 6.4)), -82, -70, 89, 110, "fer", "b" + ("x" if s > 0 else "X")))
    u, w = np.meshgrid(np.linspace(-1, 1, 16), np.linspace(-1, 1, 16), indexing="ij")     # piece de cuir recousue
    q = nappe(np.stack([3.6 + .5 * fbm(np.stack([u * 2, w * 2, 0 * u], -1).reshape(-1, 3), 3, 5).reshape(u.shape) - 1.2 * np.maximum(np.abs(u), np.abs(w)) ** 8, -56 + u * 15 + w * 1.5, 84 + w * 19 - u * 2.0], -1), "cuir", t=.6)
    if getN(q)[:, 0].mean() < 0:
        q.data.flip_normals()
    o.append(mode(q, "img"))
    for k in range(4):
        for j in range(5):
            f = -1 + 2 * (j + .5) / 5
            a, b = ((f, 1), (f, -1), (1, f), (-1, f))[k]
            du, dw = (0, .12) if k < 2 else (.15, 0)
            p = lambda u_, w_: (3.9, -56 + u_ * 15 + w_ * 1.5, 84 + w_ * 19 - u_ * 2.0)
            c0, c1 = p(a - du, b - dw), p(a + du, b + dw)
            o.append(mode(tube([c0, (4.9, (c0[1] + c1[1]) / 2, (c0[2] + c1[2]) / 2), c1], [.8, 1.0, .8], 5, M["chanvre"]), "img"))
    rendre(o, "PorteBois_V", 400, 512, dist=540, cible=(0, -44, 100), touche=2.2, saillie=2.2)


def portepierre_c():
    """Cadre de pierre : piedroits de blocs, linteau monolithe a clef. 34 x 100 x 250, passage 74 x 204."""
    debut()
    g = rng(6500)
    o = []
    Z = (-8, 40, 82, 128, 168, 206)
    for s in (-1, 1):
        for i, (a, b) in enumerate(zip(Z, Z[1:])):
            e = (13.0, 11.6)[(i + (s > 0)) % 2]
            y0, y1 = sorted((s * 50, s * (50 - e)))
            w = (34, 31.5, 33, 31, 33)[i]
            pierre(o, -w / 2, w / 2, y0, y1, a, b, 6501 + i + 7 * (s > 0), ("moels", "moel", "moel", "moels", "moel")[(i + (s > 0)) % 5], 2.6, "z", (0, 0), 9, 1.0)
        o += [mode(place(taille(26, 9, 214, 6520, M["moels"], 5, 1, 0, 0), (0, s * 45.5, -6)), "img"), bx(-13.4, 13.4, *sorted((s * 47.4, s * 41)), -6, 205, "moels")]      # l'ame ferme les joints
    q = bloc(34, 100, 40, 6530, "moel", 16, 4, 1.4)
    P = getV(q)
    P[:, 2] = np.minimum(P[:, 2], 41 - .10 * np.abs(P[:, 1]) - .16 * np.abs(P[:, 0]))
    setV(q, P)
    o += [mode(place(teinte(q, .6), (0, 0, 206)), "img"), bxc(-16.8, 16.8, -50, 50, 206.4, 243, 3, "y", (1, 1), "moel", True)]
    o += bte(place(taille(38, 24, 46, 6532, M["moels"], 11, 4, 1.0, .3), (0, 0, 204)), 1.0)
    R = 8.5                                                  # chas d'aiguille grave sur la clef, des deux cotes
    t = np.linspace(0, TAU, 33)
    for s in (-1, 1):
        o.append(mode(tube(np.stack([s * (18.8 + 0 * t), np.cos(t) * R * .55, 229 + np.sin(t) * R * 1.35], 1), [1.5] * 33, 7, M["laiton"]), "img"))
    o += bte(place(taille(32, 76, 6, 6534, M["moels"], 12, 1.6, .5, .4), (0, 0, -3)), 1.0)
    rendre(o, "PortePierre_C", 900, 1024, dist=600, cible=(0, 0, 116), touche=2.6, saillie=3.0)


def portepierre_v():
    """Vantail de pierre : dalle taillee, panneau grave d'une aiguille, armature de fer rivetee. 90 x 204, pivot sur le gond."""
    debut()
    o = []
    o += [mode(place(taille(6, 88, 199, 6550, M["st"], 20, 1.6, 0, 0), (0, -45, 5)), "img"), bx(-4, 4, -89, -1, 5, 204, "st", "")]

    def grave(y, z):                                         # panneau en creux, aiguille en relief, coup de ciseau autour
        y = y + 45
        P = np.stack([y, z, 0 * y], -1).reshape(-1, 3)
        n1, n2 = fbm(P / 24, 4, 6551).reshape(y.shape), fbm(P / 5, 3, 6552).reshape(y.shape)
        r = np.maximum(np.abs(y) - 27, np.maximum(z - 170 + .014 * y ** 2, 34 - z)) + n1 * 1.2
        a = np.abs(y) - np.interp(z, [44, 62, 122, 136, 148, 158], [0, 4.6, 6.6, 11.0, 9, 0]) + n2 * .5
        oeil = np.hypot(y / 4.2, (z - 138) / 11) - 1
        rel = sstep(1.4, 0, a) * sstep(0, .22, oeil) * (z > 42) * (z < 160)
        fi = np.abs(y - 13 * np.sin(z / 17.0)) - 2.0         # fil qui serpente derriere l'aiguille
        fl = sstep(.9, 0, fi) * (z > 40) * (z < 138) * .55
        fe = np.clip(1 - np.abs(y + 20 - (z - 70) * .32 + n1 * 14) / 1.5, 0, 1) * (z > 60) * (z < 150)
        return 4.0 - 2.4 * sstep(0, -3.2, r) * (1 - np.maximum(rel, fl)) + .9 * rel * (1 - np.abs(y) / 12) + .55 * n1 + .22 * n2 - 1.2 * fe - 1.0 * sstep(1.8, 0, np.abs(r - 2.5)) * .6
    for s in (-1, 1):
        champ_face(o, grave, -89, -1, 5, 204, 0, "st", s, 1.0, .55)
        for z in (17, 192):
            L = [madrier((s * 4.8, -1, z), (s * 4.8, -89, z), 2.6, 12, 6560 + z, "fer", usure=.5)]
            rivets(L, [(s * 6.0, -8 - i * 14.6, z) for i in range(6)], (s, 0, 0), 1.9, "fer")
            o += mode(L, "img")
            o.append(bx(*sorted((s * 4, s * 6.2)), -89, -1, z - 6, z + 6, "fer", "x" if s > 0 else "X"))
        for y in (-7, -83):
            o.append(mode(madrier((s * 4.7, y, 20), (s * 4.7, y, 190), 2.2, 9, 6566 + y, "fer", usure=.5), "img"))
        t = np.linspace(0, TAU, 25)
        o.append(mode(tube(np.stack([s * (6.6 + 0 * t), -78 + np.sin(t) * 7, 100 + np.cos(t) * 7], 1), [1.7] * 25, 7, M["laiton"]), "img"))
        o.append(bx(*sorted((s * 4, s * 7.4)), -85, -71, 92, 109, "laiton", "b" + ("x" if s > 0 else "X")))
    for z in (28, 180):
        o.append(mode(lathe([(.01, z - 10), (4.2, z - 10), (4.4, z), (4.2, z + 10), (.01, z + 10)], 12, M["fer"]), "img"))
        o.append(mode(lathe([(4.3, z - 10), (4.3, z + 10), (.5, z + 10.2)], 6, M["fer"], smooth=False, cap=False), "lo"))
    rendre(o, "PortePierre_V", 400, 512, dist=560, cible=(0, -44, 102), touche=2.4, saillie=2.4)


def portillon_c():
    """Deux poteaux de portillon, un clou et une corde. 20 x 100 x 100."""
    debut()
    o = []
    for s in (-1, 1):
        rondin(o, (0, s * 43.4, -8), (.5 * s, s * 43.4, 100 if s > 0 else 96), 15, 13, 6601 + s, "wood", 7, 0, 10, pointe=.34)
        for k, z in enumerate((30, 74)):
            lien(o, (0, s * 43.4, z), ZZ, 15.4, 13.4, 6604 + k + s, 3, 1.5, n=7, carre=2.4)
        for i, a in enumerate((25, 160, 255)):
            c, d = math.cos(math.radians(a)), math.sin(math.radians(a))
            k = 12 - i
            o.append(mode(place(caillou(k, k * .8, k * .9, 6610 + i + 5 * (s > 0), ("moel", "moels")[i % 2], 14, 3), (c * 10, s * 43.4 + d * 4 - s * 1.5, 1.0), (0, 0, a)), "fin"))
    rendre(o, "Portillon_C", 500, 512, dist=360, cible=(0, 0, 44), touche=1.8, cache=False)


def portillon_v():
    """Battant de portillon : quatre lattes, deux traverses, une echarpe, boucle de corde. 90 x 84, pivot sur le gond."""
    debut()
    o = []
    for i in range(5):
        y = -10 - i * 17.2
        q = madrier((1.6, y, 8), (1.6, y + (.8, -.6, .4, -.8, .3)[i], (82, 85, 80, 86, 82)[i]), 3.6, 9.5, 6651 + i, ("wood", "grise")[i % 2], casse=(0, .28), usure=1.1)
        o += [mode(q, "img"), bx(-.2, 3.4, y - 4.6, y + 4.6, 8, (80, 83, 78, 84, 80)[i], "wood", "")]
    for z in (26, 66):
        poutre(o, (-2.4, -1, z), (-2.4, -87, z), 4.4, 9, 6660 + z, "poutre", usure=1.0)
    poutre(o, (-2.2, -8, 30), (-2.2, -80, 62), 3.4, 8, 6664, "poutre", usure=1.0)
    R = []
    for i in range(5):
        rivets(R, [(3.8, -10 - i * 17.2, z) for z in (26, 66)], (1, 0, 0), 1.3, "fer")
    for z in (26, 66):
        R.append(lathe([(.01, z - 5), (2.6, z - 5), (2.6, z + 5), (.01, z + 5)], 10, M["cuirs"]))
    t = np.linspace(0, TAU, 21)
    KV.corde(R, np.stack([.4 + 4.5 * np.cos(t), -83 + 5.5 * np.sin(t), 71 + 0 * t + 2 * np.cos(t)], 1), 1.3, 1, "chanvre")
    o += mode(R, "img")
    rendre(o, "Portillon_V", 200, 512, dist=300, cible=(0, -44, 44), touche=1.8, cache=False)


# ================================================================== Sols : champs de hauteur periodiques, donc sans couture
def bruit(x, y, kx, ky, seed, n=3, z=.37):
    """Bruit de periode 100 cm ; kx, ky : nombre de motifs par case (entiers)."""
    s, a, t = 0, 1.0, 0.0
    for i in range(n):
        q = np.stack([x / 100 * kx * 2 ** i, y / 100 * ky * 2 ** i, 0 * x + z], -1).reshape(-1, 3)
        s = s + perlin(q, seed + 17 * i, (kx * 2 ** i, ky * 2 ** i, 64)).reshape(x.shape) * a
        t += a
        a *= .5
    return s / t


def champ_sol(f, mats_, pas=.8, E=56.0):
    """Grille un peu plus grande que la case : f(x, y) -> hauteur, numero de matiere, teinte."""
    n = int(2 * E / pas) + 1
    x, y = np.meshgrid(np.linspace(-E, E, n), np.linspace(-E, E, n), indexing="ij")
    z, k, t = f(x, y)
    q = nappe(np.stack([x, y, z], -1), mats_[0], t=t)
    for m in mats_[1:]:
        q.data.materials.append(M[m])
    if getN(q)[:, 2].mean() < 0:
        q.data.flip_normals()
    q.data.polygons.foreach_set("material_index", np.broadcast_to(k, x.shape)[:-1, :-1].reshape(-1).astype(np.int32))
    return mode(q, "img")


def carre(o, h, flanc, bas=-1.0):
    """Dalle legere de 100 x 100 et fonds de texture de ses flancs."""
    o.append(bx(-50, 50, -50, 50, bas, h, flanc, "b"))
    for a in range(4):
        q = mesh("flanc", [(50.9, -49.9, bas - 2), (50.9, 49.9, bas - 2), (50.9, 49.9, h - .6), (50.9, -49.9, h - .6)], [(0, 1, 2, 3)], M[flanc], False)
        o.append(mode(place(q, r=(0, 0, 90 * a)), "img"))


def solbois(v):
    """Plancher : cinq lames le long de Y, bouts decales, clous. Les lames filent d'une case a l'autre."""
    debut()
    TE = (.34, .66, .46, .24, .58)
    JO = (((-18,), (24,), (-30, 21), (6,), (-6,)), ((29,), (-26, 25), (10,), (-22,), (34,)))[v]

    def f(x, y):
        X, Y = np.mod(x + 50, 100), np.mod(y + 50, 100) - 50
        k = np.minimum((X / 20).astype(int), 4)
        u = X - k * 20 - 10
        d = 10 - np.abs(u) + .5 * bruit(x, y, 5, 4, 61)
        t = np.array(TE)[k]
        dz = np.array((.2, -.5, 0, -.25, .1))[k]
        num = 0 * k
        for r in range(5):
            for i, j in enumerate(JO[r]):
                d = np.where(k == r, np.minimum(d, np.abs(Y - j - .4 * np.sin(u))), d)
            if len(JO[r]) == 2:                              # lame courte posee en reparation
                m = (k == r) & (Y > JO[r][0]) & (Y < JO[r][1])
                t, dz, num = np.where(m, 1.05 - t, t), np.where(m, .45, dz), np.where(m, 1, num)
        g = bruit(x, y, 26, 2, 62, 3)
        fe = np.clip(1 - np.abs(bruit(x, y, 9, 1, 63, 2)) * 26, 0, 1) * np.clip(bruit(x, y, 3, 2, 64, 2) * 5, 0, 1)
        z = 5.7 + dz + .34 * g - .9 * fe - .28 * (u / 10) ** 2 - 2.8 * sstep(1.5, .3, d) - .5 * sstep(4, 1.5, d) + .3 * bruit(x, y, 2, 2, 65)
        return z, num, np.clip(t + .9 * g - .25 * fe, 0, 1)
    o = [champ_sol(f, ("wood", "grise"))]
    R = []
    for r in range(5):
        for j in JO[r]:
            P = [(-40 + r * 20 + e, j + s * 4.6, 5.9) for e in (-5.5, 5.5) for s in (-1, 1)]
            rivets(R, P, (0, 0, 1), 1.25, "fer")
    o += mode(R, "img")
    carre(o, 6, "poutre")
    rendre(o, "SolBois%d" % v, 80, 512, dist=230, cible=(0, 0, 2), el=48, touche=2.2, cache=False, saillie=2.4)


def solpierre(v):
    """Dallage : trois rangs decales, les dalles du bord sont a cheval sur deux cases."""
    debut()
    RY = (-38, -5, 28, 62)                                   # limites des rangs, le dernier passe d'une case a l'autre
    JX = ((-28, 22), (-46, 2), (-14, 34))
    TE = {(0, 0): .62, (0, 1): .30, (1, 0): .75, (1, 1): .45, (2, 0): .35, (2, 1): .66}

    def f(x, y):
        a = x + 1.5 * bruit(x, y, 4, 4, 71)
        b = y + 1.5 * bruit(x, y, 4, 4, 72)
        B = np.mod(b + 38, 100) - 38
        r = np.digitize(B, RY[1:3])
        z, m, t = 0 * x - 9, 0 * r, 0 * x + .5
        dd = 0 * x
        for i in range(3):
            y0, y1 = RY[i], RY[i + 1]
            for j in range(2):
                x0 = JX[i][j]
                x1 = JX[i][1] if j == 0 else JX[i][0] + 100
                A = np.mod(a - x0, 100)
                ici = (r == i) & (A < x1 - x0)
                d = np.minimum(np.minimum(A, x1 - x0 - A), np.minimum(B - y0, y1 - B))
                s = np.sin(i * 3.1 + j * 1.7)
                te, h = TE[i, j], .35 * s
                pente = (A - (x1 - x0) / 2) / 50 * .5 * np.cos(i + 2 * j) + (B - (y0 + y1) / 2) / 17 * .22 * s
                if (i, j) == ((0, 0), (1, 1))[v]:            # la dalle du milieu change d'une variante a l'autre
                    fente = np.abs(A - (x1 - x0) * .46 - .35 * (B - y0) - 3 * np.sin(B / 5)) if v == 0 else np.abs(B - (y0 + y1) / 2 - .5 * (A - (x1 - x0) / 2) - 2 * np.sin(A / 6))
                    d = np.minimum(d, fente * 1.1)
                    h -= .5
                z = np.where(ici, h + pente, z)
                dd = np.where(ici, d, dd)
                t = np.where(ici, te, t)
                m = np.where(ici, (i + j) % 2, m)
        g = bruit(x, y, 6, 6, 73, 4)
        ecl = sstep(.18, .42, bruit(x, y, 5, 5, 74, 2)) * sstep(9, 2, dd)
        joint = dd < 1.6
        z = 5.6 + z + .55 * g - 2.8 * sstep(2.6, .7, dd) - 1.3 * ecl - .5 * sstep(7, 2, dd)
        z = np.where(joint, np.maximum(z, 3.1 + .7 * bruit(x, y, 9, 9, 75)), z)
        gri = np.clip(1 - np.abs(bruit(x, y, 5, 5, 77, 3)) * 22, 0, 1) * sstep(.02, .2, bruit(x, y, 3, 3, 78, 2))      # fines fentes
        z = z - .8 * gri * (dd > 3) - .5 * sstep(.25, .5, bruit(x, y, 16, 16, 79, 2)) * (dd > 2)
        mo = joint & (bruit(x, y, 3, 3, 76, 2) > .10)
        return z, np.where(joint, np.where(mo, 3, 2), m), np.clip(t + .5 * g, 0, 1)
    o = [champ_sol(f, ("moel", "moels", "terre", "mousse"))]
    carre(o, 6, "moels")
    rendre(o, "SolPierre%d" % v, 80, 512, dist=230, cible=(0, 0, 2), el=48, touche=2.4, cache=False, saillie=2.4)


def chemin(v):
    """Chemin : dalles rondes et usees dans la terre battue, cailloux, mousse."""
    debut()
    S = np.array([(-43, -36), (-9, -29), (25, -44), (43, -9), (6, 3), (-29, 1), (-40, 33), (-4, 37), (27, 27)], float)
    TE = (.35, .7, .5, .8, .45, .3, .6, .4, .75)

    def f(x, y):
        a = x + 3.0 * bruit(x, y, 4, 4, 81)
        b = y + 3.0 * bruit(x, y, 4, 4, 82)
        d1, d2, i1 = 0 * x + 1e9, 0 * x + 1e9, 0 * x.astype(int)
        for i, (sx, sy) in enumerate(S):
            for ox in (-100, 0, 100):
                for oy in (-100, 0, 100):
                    d = np.hypot(a - sx - ox, b - sy - oy)
                    p = d < d1
                    d2 = np.where(p, d1, np.minimum(d2, d))
                    i1 = np.where(p, i, i1)
                    d1 = np.where(p, d, d1)
        e = (d2 - d1) / 2
        g = bruit(x, y, 6, 6, 83, 4)
        jeu = 3.6 + 2.2 * bruit(x, y, 3, 3, 84)
        if v == 1:                                           # dalle du milieu arrachee puis recassee
            e = np.where(i1 == 4, np.minimum(e - 1.5, np.abs(a - 3 + .4 * b) - .5), e)
        s = e - jeu
        h = np.array((.3, -.4, .1, .5, -.2, .2, -.5, .3, 0))[i1]
        dalle = 5.7 + h + .5 * g - 2.6 * np.exp(-np.maximum(s, 0) / 1.9)
        ca = bruit(x, y, 17, 17, 85, 2)
        terre = 2.5 + 1.0 * g + 1.7 * sstep(.16, .36, ca)
        z = np.where(s > 0, np.maximum(dalle, terre), terre)
        mo = bruit(x, y, 3, 3, 86, 2) > .13
        k = np.where((s > 0) & (dalle >= terre), i1 % 2, np.where(ca > .20, 0, np.where(mo, 3, 2)))
        return z, k, np.clip(np.where(s > 0, np.array(TE)[i1], .5) + .5 * g, 0, 1)
    o = [champ_sol(f, ("moel", "moels", "terre", "mousse"))]
    carre(o, 5, "terre")
    rendre(o, "Chemin%d" % v, 80, 512, dist=230, cible=(0, 0, 2), el=48, touche=2.2, cache=False, saillie=2.6)


def passerelle():
    """Passerelle : cinq planches le long de X sur deux longerons, un pieu sous chacun. Dessus a z = 6, pieds a z = -40."""
    debut()
    g = rng(6800)
    o = []
    for i in range(5):
        y = -40 + i * 20
        q = madrier((-54, y, 3.4), (54, y, 3.4), 18.2, 5.2, 6801 + i, ("wood", "grise", "wood", "poutre", "grise")[i], (0, 1, 0), usure=1.2, t=(.4, .6, .75, .5, .35)[i])
        o += [mode(q, "img"), bx(-50, 50, y - 9.1, y + 9.1, .8, 6, "wood", "b")]
        o += [mode(mesh("bout", [(s * 50.9, y - 8.6, 1), (s * 50.9, y + 8.6, 1), (s * 50.9, y + 8.6, 5.6), (s * 50.9, y - 8.6, 5.6)], [(0, 1, 2, 3) if s > 0 else (3, 2, 1, 0)], M["clair"], False), "img") for s in (-1, 1)]
    for s in (-1, 1):
        o += [mode(madrier((s * 33, -56, -5), (s * 33, 56, -5), 11, 11, 6810 + s, "poutre"), "img"), bx(s * 33 - 5.5, s * 33 + 5.5, -50, 50, -10.5, .8, "poutre", "btyY")]
        q = rondin(o, (s * 33, 0, -46), (s * 33, 0, 1), 13, 13, 6812 + s, "poutre", 5, lo=False)
        o.append(mode(place(lathe([(6.4, -40), (6.6, 0)], 4, M["poutre"], smooth=False, cap=False), (s * 33, 0, 0), (0, 0, 45)), "lo"))
        rivets(R := [], [(s * 33 + e, -40 + i * 20 + g.normal(), 6) for i in range(5) for e in (-2.5, 2.5)], (0, 0, 1), 1.3, "fer")
        o += mode(R, "img")
    rendre(o, "Passerelle", 80, 512, sol=-40, dist=300, cible=(0, 0, -10), el=36, touche=2.2, cache=False, saillie=2.0)


def tapis():
    """Tapis de laine : champ lie-de-vin, bordure petrole, etoile d'aiguilles au centre, un coin raccommode, franges. 200 x 200 x 3."""
    debut()
    g = rng(6850)
    n = 321
    x, y = np.meshgrid(np.linspace(-97, 97, n), np.linspace(-92, 92, n), indexing="ij")
    ax, ay = np.abs(x), np.abs(y)
    k = np.zeros(x.shape, int)                               # 0 vin, 1 petrole, 2 ocre, 3 laine, 4 sombre
    b = np.maximum(ax - 97, ay - 92)                         # distance au bord
    k = np.where(b > -20, 1, k)
    k = np.where((b > -22.5) & (b < -19.5) | (b > -4.5) & (b < -2.5), 2, k)
    s = np.where(ax - 97 > ay - 92, y, x)                    # dents de la bordure
    tri_ = np.abs(np.mod(s, 14) - 7) / 7
    k = np.where((b < -6) & (b > -18) & (np.abs(b + 12) < 5.2 * tri_), 2, k)
    k = np.where((b < -6) & (b > -18) & (np.abs(b + 12) < 5.2 * tri_ - 2.6), 0, k)
    r, a = np.hypot(x, y), np.arctan2(y, x)
    k = np.where((r < 60) & (r > 57) | (r < 53) & (r > 51.6), 2, k)
    k = np.where(r < 51.6, 1, k)
    for j in range(8):                                       # huit aiguilles
        t = j * TAU / 8
        u, w = x * math.cos(t) + y * math.sin(t), np.abs(-x * math.sin(t) + y * math.cos(t))
        L, W = (47, 7.0) if j % 2 == 0 else (32, 5.0)
        dans = (u > 0) & (w < W * np.interp(u / L, [0, .18, .5, 1], [.4, 1, .62, 0]))
        k = np.where(dans, 3 if j % 2 == 0 else 2, k)
        k = np.where(dans & (np.hypot((u - L * .30) / 5.5, w / 1.7) < 1), 4, k)
    k = np.where(r < 9, 2, np.where(r < 11, 4, k))
    k = np.where(r < 5, 0, k)
    for sx in (-1, 1):                                       # losanges des angles
        for sy in (-1, 1):
            d = np.abs(x - sx * 58) + np.abs(y - sy * 54)
            k = np.where(d < 13, 2, k)
            k = np.where(d < 10, 0, k)
            k = np.where(d < 5.5, 3, k)
    us = fbm(np.stack([x / 26, y / 26, 0 * x], -1).reshape(-1, 3), 4, 68).reshape(x.shape)
    k = np.where((us > .27) & (r > 14), 4, k)                # laine rasee par les pas
    crasse = fbm(np.stack([x / 38, y / 38, 0 * x + 9], -1).reshape(-1, 3), 4, 70).reshape(x.shape) + .35 * np.exp(-(y / 26) ** 2)      # passage des pieds
    z = 1.7 + .9 * fbm(np.stack([x / 60, y / 60, 0 * x + 3], -1).reshape(-1, 3), 2, 69).reshape(x.shape) + .22 * np.sin(x * 2.1) * np.sin(y * 2.1) + .35 * (k == 3) + .2 * (k == 2) - .5 * (us > .30) - 1.2 * sstep(-3, 0, b)
    q = nappe(np.stack([x, y, z], -1), "vin", t=.36 + .4 * us - .55 * crasse + .16 * np.sin(y * 1.4))
    for m in ("petro", "ocre", "laine", "cuirs"):
        q.data.materials.append(M[m])
    if getN(q)[:, 2].mean() < 0:
        q.data.flip_normals()
    q.data.polygons.foreach_set("material_index", k[:-1, :-1].reshape(-1).astype(np.int32))
    o = [mode(q, "img")]
    u, w = np.meshgrid(np.linspace(-1, 1, 26), np.linspace(-1, 1, 26), indexing="ij")     # piece recousue
    pc = lambda u_, w_, h: np.stack(np.broadcast_arrays(66 + u_ * 23 - w_ * 3, 62 + w_ * 20 + u_ * 4, h), -1)
    q = nappe(pc(u, w, 3.0 + .3 * np.sin(u * 7) - 1.2 * np.maximum(np.abs(u), np.abs(w)) ** 8), "toile", t=.42 + .2 * np.sin(w * 30))
    if getN(q)[:, 2].mean() < 0:
        q.data.flip_normals()
    o.append(mode(q, "img"))
    for e in range(4):
        for j in range(7):
            f = -1 + 2 * (j + .5) / 7
            a0, b0 = ((f, 1), (f, -1), (1, f), (-1, f))[e]
            du, dw = (.03, .15) if e < 2 else (.13, .04)
            o.append(mode(tube([pc(a0 - du, b0 - dw, 3.0), pc(a0, b0, 4.6), pc(a0 + du, b0 + dw, 3.0)], [.9, 1.2, .9], 5, M["laine"]), "img"))
    for s in (-1, 1):                                        # franges
        for i in range(56):
            xx = -96 + i * 192 / 55
            o.append(mode(tube(echine([(xx, s * 91, 1.9), (xx + g.normal() * .8, s * 95.5, 1.5), (xx + g.normal() * 1.6, s * g.uniform(98.5, 100), .7)], 7), np.linspace(1.4, .8, 7), 5, M["laine"]), "img"))
    V = [(xx, yy, 2.6 if abs(yy) < 99 else .5) for yy in (-100, -92, 0, 92, 100) for xx in (-97.5, 0, 97.5)]
    o.append(mode(mesh("tapis", V, [(i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3) for i in range(4) for j in range(2)], M["vin"], False), "lo"))
    for s in (-1, 1):
        q = mesh("bord", [(s * 97.5, -100, 0), (s * 97.5, 100, 0), (s * 97.5, 92, 2.6), (s * 97.5, -92, 2.6)], [(0, 1, 2, 3) if s > 0 else (3, 2, 1, 0)], M["vin"], False)
        o.append(mode(q, "lo"))
        o.append(mode(place(copy(q), (s * .5, 0, 0)), "img"))
    rendre(o, "Tapis", 80, 1024, dist=430, cible=(0, 0, 2), el=50, touche=1.8, cache=False, saillie=3.4, sol=-1)


def fondsols():
    """Apres cuisson : les bords des deux variantes d'un sol recoivent les memes couleurs, pour qu'aucune limite de case ne se voie."""
    import struct
    for nom in ("SolBois", "SolPierre", "Chemin"):
        for sfx in "CM":
            I = []
            for v in (0, 1):
                d = open(os.path.join(OUT, "SM_S_%s%d.mesh" % (nom, v)), "rb").read()
                n, _ = struct.unpack_from("<II", d)
                A = np.frombuffer(d, "<f4", n * 12, 8)
                V, N_, T_ = A[:3 * n].reshape(-1, 3), A[3 * n:6 * n].reshape(-1, 3), A[6 * n:8 * n].reshape(-1, 2) * (1, -1) + (0, 1)
                k = np.nonzero(N_[:, 2] > .9)[0]
                af = np.linalg.lstsq(np.c_[T_[k], np.ones(len(k))], V[k, :2], rcond=None)[0]                  # uv -> xy
                fa = np.linalg.lstsq(np.c_[V[k, :2], np.ones(len(k))], T_[k], rcond=None)[0]                  # xy -> uv
                p = os.path.join(OUT, "T_S_%s%d_%s.png" % (nom, v, sfx))
                i = bpy.data.images.load(p)
                i.colorspace_settings.name = "Non-Color"
                i.alpha_mode = "CHANNEL_PACKED"
                P = pixels(i).copy()
                bpy.data.images.remove(i)
                h, w = P.shape[:2]
                c, r = np.meshgrid((np.arange(w) + .5) / w, (np.arange(h) + .5) / h)
                XY = np.stack([c, r, np.ones_like(c)], -1) @ af
                I.append([p, P, XY, fa])
            t = np.linspace(-49.4, 49.4, 200)
            lisse = np.exp(-(np.arange(-8, 9) / 2.6) ** 2)
            lisse /= lisse.sum()

            def bord(q, ax, s):                              # profil de couleur le long d'un bord
                p, P, XY, fa = q
                S = 0
                for e in (49.2, 48.6, 48.0):
                    xy = np.stack([np.full(200, s * e), t], 1) if ax == 0 else np.stack([t, np.full(200, s * e)], 1)
                    uv = np.c_[xy, np.ones(200)] @ fa
                    S = S + P[np.clip((uv[:, 1] * P.shape[0]).astype(int), 0, P.shape[0] - 1), np.clip((uv[:, 0] * P.shape[1]).astype(int), 0, P.shape[1] - 1), :3]
                S = S / 3
                S = np.concatenate([S[:8][::-1], S, S[-8:][::-1]])
                return np.stack([np.convolve(S[:, j], lisse, "valid") for j in range(3)], 1)
            for ax in (0, 1):
                B = {(v, s): bord(I[v], ax, s) for v in (0, 1) for s in (-1, 1)}
                m = sum(B.values()) / 4
                log(nom, sfx, "axe", ax, "ecart avant", round(float(np.abs(B[0, 1] - B[0, -1]).mean()), 4))
                for v in (0, 1):
                    p, P, XY, fa = I[v]
                    dans = (np.abs(XY) < 53).all(-1)
                    for s in (-1, 1):
                        w = sstep(24, 0, 50 - s * XY[..., ax]) * dans
                        d = m - B[v, s]
                        u = np.clip(XY[..., 1 - ax], t[0], t[-1])
                        for j in range(3):
                            P[..., j] += w * np.interp(u, t, d[:, j])
            for p, P, XY, fa in I:
                save_png(os.path.basename(p)[:-4], np.clip(P, 0, 1), folder=OUT)


# ================================================================== Controle : assembler les fichiers exportes
def charge(nom, garde={}):
    """Relit SM_S_<nom>.mesh et ses textures, comme le fera le jeu."""
    if nom in garde and garde[nom].name in bpy.data.objects:
        return copy(garde[nom])
    import struct
    d = open(os.path.join(OUT, "SM_S_%s.mesh" % nom), "rb").read()
    n, nt = struct.unpack_from("<II", d)
    A = np.frombuffer(d, "<f4", n * 12, 8)
    V, N_, T_ = A[:3 * n].reshape(-1, 3) * (1, -1, 1), A[3 * n:6 * n].reshape(-1, 3) * (1, -1, 1), A[6 * n:8 * n].reshape(-1, 2) * (1, -1) + (0, 1)
    F = np.frombuffer(d, "<i4", nt * 3, 8 + n * 48).reshape(-1, 3)
    o = mesh(nom, V, F, None, True, T_)
    o.data.normals_split_custom_set_from_vertices([tuple(q) for q in N_])
    k = Nodes("m_" + nom)
    I = {}
    for s in "CMN":
        i = bpy.data.images.load(os.path.join(OUT, "T_S_%s_%s.png" % (nom, s)))
        i.colorspace_settings.name = "sRGB" if s == "C" else "Non-Color"
        i.alpha_mode = "CHANNEL_PACKED"
        I[s] = k.n("TexImage", image=i)
    bs, out, sm, nm, sn, cn = k.n("BsdfPrincipled"), k.n("OutputMaterial"), k.n("SeparateColor"), k.n("NormalMap"), k.n("SeparateColor"), k.n("CombineColor")
    k.l(I["C"].outputs[0], bs.inputs["Base Color"])
    k.l(I["M"].outputs[0], sm.inputs[0])
    k.l(sm.outputs[1], bs.inputs["Roughness"])
    k.l(sm.outputs[2], bs.inputs["Metallic"])
    k.l(I["N"].outputs[0], sn.inputs[0])
    k.l(sn.outputs[0], cn.inputs[0])
    k.l(k.math("SUBTRACT", 1.0, sn.outputs[1]), cn.inputs[1])
    k.l(sn.outputs[2], cn.inputs[2])
    k.l(cn.outputs[0], nm.inputs["Color"])
    k.l(nm.outputs[0], bs.inputs["Normal"])
    k.l(I["C"].outputs[0], bs.inputs["Emission Color"])
    k.l(k.math("MULTIPLY", I["M"].outputs[1], 1.6), bs.inputs["Emission Strength"])
    k.l(bs.outputs[0], out.inputs[0])
    o.data.materials.append(k.m)
    garde[nom] = o
    return copy(o)


def scene(nom, L, cible=(0, 0, 0), dist=1400, el=56, az=0, fov=45, res=(1600, 900), sol=True):
    """L : (piece, x, y, tour en degres) dans le repere de Blender ; camera du jeu au sud (+X)."""
    reset()
    charge.__defaults__[0].clear()
    for q in L:
        n, x, y, r = q[:4]
        place(charge(n), (x, y, q[4] if len(q) > 4 else 0), (0, 0, r))
    for q in list(charge.__defaults__[0].values()):
        bpy.data.objects.remove(q)
    if sol:
        k = Nodes("herbe")
        bs, out = k.n("BsdfPrincipled"), k.n("OutputMaterial")
        k.l(k.mix(k.ramp(k.noise(.012, 5), .35, .65), (.050, .058, .030), (.095, .088, .052)), bs.inputs["Base Color"])
        k.l(bs.outputs[0], out.inputs[0])
        mesh("sol", [(-3000, -3000, 0), (3000, -3000, 0), (3000, 3000, 0), (-3000, 3000, 0)], [(0, 1, 2, 3)], k.m)
    preview(nom, cible, dist, az=az, el=el, fov=fov, res=res, samples=40, sun=2.6, sky=.6)


def raccorde(L, C, mur_):
    """Pose un poteau par case et un bras vers chaque voisine, comme le fera le jeu. C : cases (i, j)."""
    for i, j in C:
        L.append((mur_ + "_P", i * 100, j * 100, 0))
        for a, (di, dj) in enumerate(((1, 0), (0, 1), (-1, 0), (0, -1))):
            if (i + di, j + dj) in C or (i + di, j + dj) in C.get("portes", ()) if isinstance(C, dict) else (i + di, j + dj) in C:
                L.append((mur_ + "_B", i * 100, j * 100, 90 * a))


def murs_(L, cases, portes, nom):
    for i, j in cases:
        L.append((nom + "_P", i * 100, j * 100, 0))
        for a, (di, dj) in enumerate(((1, 0), (0, 1), (-1, 0), (0, -1))):
            if (i + di, j + dj) in cases or (i + di, j + dj) in portes:
                L.append((nom + "_B", i * 100, j * 100, 90 * a))


def scene_murs():
    """Les quatre murs, leurs portes, les sols : raccords et lisibilite a la vue du jeu."""
    L = []
    for k, (nom, p) in enumerate((("MurBois", "PorteBois"), ("MurPierre", "PortePierre"), ("MurFort", None), ("Cloture", "Portillon"))):
        j0 = -9 + k * 5
        C = {(0, j0), (0, j0 + 1), (0, j0 + 3), (-1, j0), (-2, j0), (-2, j0 + 1), (-2, j0 + 2), (-2, j0 + 3), (-1, j0 + 3)} | (set() if p else {(0, j0 + 2)})
        po = {(0, j0 + 2)} if p else set()
        murs_(L, C, po, nom)
        for q in po:                                         # le vantail tourne autour du gond : y = -45 dans le jeu, +45 ici
            L += [(p + "_C", q[0] * 100, q[1] * 100, 0), (p + "_V", q[0] * 100, q[1] * 100 + 45, 35 if k == 0 else 0)]
        s = ("SolBois", "SolPierre", "SolPierre", "Chemin")[k]
        for i in (-1, 0, 1, 2, 3):
            for j in range(4):
                if (i, j0 + j) not in C and (i, j0 + j) not in po and (i < 3 or k == 3):
                    L.append((s + str((i * 3 + j * 5 + i * j) % 2), i * 100, (j0 + j) * 100, 0))
    scene("scene_murs", L, (0, -150, 60), 2000)
    scene("scene_murs_a", L, (0, -650, 60), 1150)
    scene("scene_murs_b", L, (0, 350, 60), 1150)

# ================================================================== Outils des postes
def decoupe(o, S, e, mat, loc=Z3, r=Z3, S2=None, t=.5, lo=True, m="img"):
    """Plaque decoupee : contour S (x, y) tire de z = 0 a e ; S2 : contour simple du modele leger."""
    out = []
    for P, tag in ((S, m), (S2 if S2 is not None else S, "lo")):
        if tag == "lo" and not lo:
            continue
        n = len(P)
        a = sum(P[i][0] * P[(i + 1) % n][1] - P[(i + 1) % n][0] * P[i][1] for i in range(n))
        P = list(P) if a > 0 else list(P)[::-1]
        V = [(p[0], p[1], z) for z in (0, e) for p in P]
        q = mesh("decoupe", V, [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], M[mat], False)
        out.append(mode(teinte(q, t), tag))
    o += pose(out, loc, r)
    return out


def drap(o, f, mats_, nu=60, nv=60, lu=6, lv=6, vers=(0, 0, 1), t=.5, k=None, dos=False, us=None, vs=None):
    """Etoffe : f(u, v) -> points, u et v de 0 a 1. k(u, v) : numero de matiere. dos : le modele leger a deux faces. us, vs : coupes du leger."""
    mats_ = [mats_] if isinstance(mats_, str) else list(mats_)
    u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing="ij")
    q = nappe(np.stack(np.broadcast_arrays(*f(u, v)), -1), mats_[0], t=t(u, v) if callable(t) else t)
    vers = np.asarray(vers, float)
    if float((getN(q) @ vers).mean()) < 0:
        q.data.flip_normals()
    for m in mats_[1:]:
        q.data.materials.append(M[m])
    if k:
        q.data.polygons.foreach_set("material_index", np.broadcast_to(k(u, v), u.shape)[:-1, :-1].reshape(-1).astype(np.int32))
    o.append(mode(q, "img"))
    u, v = np.meshgrid(us if us is not None else np.linspace(0, 1, lu), vs if vs is not None else np.linspace(0, 1, lv), indexing="ij")
    c = nappe(np.stack(np.broadcast_arrays(*f(u, v)), -1), mats_[0])
    if float((getN(c) @ vers).mean()) < 0:
        c.data.flip_normals()
    o.append(mode(c, "lo"))
    if dos:
        d, e = copy(q), copy(c)
        for w, m in ((d, "img"), (e, "lo")):
            setV(w, getV(w) - getN(w) * float(dos))          # True : 1 cm ; plus fin pour une lame etroite, dont la tranche se verrait
            w.data.flip_normals()
            o.append(mode(w, m))
    return q


def coussin(o, c, S, mat, seed, r=Z3, n=(9, 5), t=.55, plis=1.0):
    """Coussin : quatre coins pinces, bourrelet au milieu. S : longueurs X, Y, Z."""
    L = []
    for nu, nv, m in ((44, 30, "img"), (n[0], n[1], "lo")):
        u, v = np.meshgrid(np.linspace(-1, 1, nu), np.linspace(-1, 1, nv), indexing="ij")
        b = (np.clip(1 - np.abs(u) ** 2.6, 0, 1) * np.clip(1 - np.abs(v) ** 2.6, 0, 1)) ** .55
        w = (1 - .10 * (1 - u ** 2)) , (1 - .10 * (1 - v ** 2))
        p = fbm(np.stack([u * 2.2, v * 2.2, 0 * u + seed], -1).reshape(-1, 3), 3, seed).reshape(u.shape) * plis
        for s in (1, -1):
            z = s * b * S[2] / 2 * (1 + .25 * p) + S[2] * .06 * s
            q = nappe(np.stack([u * S[0] / 2 * w[1], v * S[1] / 2 * w[0], z], -1), mat, t=t)
            if getN(q)[:, 2].mean() * s < 0:
                q.data.flip_normals()
            if s > 0 or m == "img":
                L.append(mode(q, m))
    o += pose(L, c, r)


def buche(o, a, b, r, seed, brule=.5, mat="wood", n=6, lo=True):
    """Buche a demi brulee : ecorce dehors, charbon et braise au bout b."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    m = a + (b - a) * (1 - brule)
    rondin(o, a, m + (b - a) * .02, 2 * r, 2 * r, seed, mat, n, cap=(True, False), rug=1.4, lo=False)
    rondin(o, m, b, 1.86 * r, 1.86 * r, seed + 50, "charbon", n, 0, r * 1.2, coeur="braise", cap=(False, True), rug=1.6, pointe=.5, lo=False)
    if lo:
        S = [(math.cos(k * TAU / n) * r, math.sin(k * TAU / n) * r) for k in range(n)]
        L = float(np.linalg.norm(b - a))
        V = [(x * k, y * k, z) for z, k in ((0, 1), (L - r * 1.2, .96), (L, .5)) for x, y in S]
        q = mesh("buche", V, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(2) for j in range(n)] + [tuple(range(n))[::-1], tuple(range(2 * n, 3 * n))], M[mat], False)
        o.append(mode(aligne(q, a, b), "lo"))


def croute(q, seuil, seed, ech=6.0, prof=1.3):
    """Croute de charbon fendue sur la braise : seuil(P) de 0 (tout noir) a 1 (tout braise)."""
    P = getV(q)
    f = fbm(P / ech + seed, 4, seed, ridged=True)
    s = seuil(P) if callable(seuil) else seuil
    b = f > np.quantile(f, 1 - np.clip(s, 0, 1)) if np.ndim(s) == 0 else f > np.quantile(f, .02) + (1 - np.clip(s, 0, 1)) * (np.quantile(f, .98) - np.quantile(f, .02))
    setV(q, P + getN(q) * (np.where(b, -prof * .5, prof * .5) + .8 * fbm(P / 3.1, 3, seed + 1))[:, None])
    q.data.materials.clear()
    q.data.materials.append(M["charbon"])
    q.data.materials.append(M["braise"])
    q.data.polygons.foreach_set("material_index", np.array([int(sum(b[v] for v in p.vertices) * 2 > len(p.vertices)) for p in q.data.polygons], np.int32))
    return q


def lit_braises(o, R, z0, z1, seed, n=40, grain=(3.5, 8), mat2="charbon", lo=True, c=(0, 0)):
    """Tas de cendre, de charbons et de braises."""
    g = rng(seed)
    q = lathe([(R, z0), (R * .82, z0 + (z1 - z0) * .45), (R * .5, z0 + (z1 - z0) * .8), (.01, z1)], 40, M["charbon"], cap=False)
    P = getV(q)
    setV(q, P + np.array((0, 0, 1.0)) * (fbm(P / 6 + seed, 3, seed) * 2.2)[:, None])
    L = [mode(teinte(q, .35), "img")]
    for i in range(n):
        a, d = i * 2.4, math.sqrt(i / n) * R * .92
        s = g.uniform(*grain)
        z = z0 + (z1 - z0) * np.interp(d / R, [0, .5, .82, 1], [1, .8, .45, 0])
        chaud = d < R * .74 and g.random() < .68
        L.append(mode(place(caillou(s * 1.3, s, s * .9, seed * 9 + i, "braise" if chaud else mat2, 10, 2), (math.cos(a) * d, math.sin(a) * d, z + s * .12), tuple(g.uniform(-40, 40, 3))), "img"))
    if lo:
        q = lathe([(R, z0), (R * .72, z0 + (z1 - z0) * .75), (.01, z1 + 1.5)], 9, M["charbon"], cap=False)
        L.append(mode(q, "lo"))
    o += pose(L, (c[0], c[1], 0))


def feu():
    """Foyer de camp : couronne de pierres noircies, buches croisees a demi brulees, lit de braises. 100 x 100 x 45."""
    debut()
    g = rng(7000)
    o = []
    n = 10
    for i in range(n):
        a = i * 360 / n + g.normal() * 3
        s = (25, 21, 27, 22, 24, 20, 26, 23, 21, 25)[i]
        q = block(s * .86, s * 1.12, s * (.86, .7, .95, .74, .82)[i % 5] + 6, 7001 + i, M[("moel", "moels", "mid", "moels", "sd")[i % 5]], 9, 1.35)
        c, d = math.cos(math.radians(a)), math.sin(math.radians(a))
        o.append(mode(place(q, (c * 37.5, d * 37.5, -7), (g.normal() * 5, -9 + g.normal() * 4, a)), "peau"))
    for i in range(7):                                       # calage de petites pierres
        a = math.radians(i * 51 + 17)
        o.append(mode(place(caillou(9, 8, 8, 7020 + i, ("moel", "moels")[i % 2], 12, 2), (math.cos(a) * 46, math.sin(a) * 46, 1)), "img"))
    lit_braises(o, 31, 2, 12, 7030, 60)
    B = (((44, -20, 25), (-9, 5, 17), 6.6, .56), ((-20, -45, 23), (5, 9, 20), 6.0, .52), ((-45, 16, 24), (9, -3, 22), 6.8, .55), ((10, 47, 22), (-4, -8, 25), 5.6, .5), ((25, 33, 13), (-13, -15, 40), 5.0, .62), ((-24, 30, 11), (14, -11, 43), 5.0, .60))
    for i, (a, b, r, k) in enumerate(B):
        buche(o, a, b, r, 7040 + i, k, ("wood", "poutre", "wood", "grise", "wood", "poutre")[i])
    rendre(o, "Feu", 1300, 512, (100, 100, 45), 1.0, sol=-6, dist=250, cible=(0, 0, 14), touche=1.8, maille=1.5, saillie=2.8)


# ------------------------------------------------------------------ Outils poses sur les tables
def scie(o, loc, r, L=62, seed=1):
    n = 22
    S = [(0, 0)] + [(L * (i + (.5 if j else 0)) / n, -1.2 if j else 0) for i in range(n) for j in (0, 1)] + [(L, 0), (L, 6), (L * .5, 13), (0, 17)]
    L1 = []
    decoupe(L1, S, 1.0, "argent", S2=[(0, 0), (L, 0), (L, 6), (0, 17)], t=.7)
    decoupe(L1, [(2, -2), (-4, -4), (-15, -2), (-20, 5), (-17, 14), (-9, 19), (2, 18)], 3.4, "chene", (0, 0, -1.2), S2=[(2, -2), (-15, -3), (-20, 5), (-15, 17), (2, 18)])
    L1.append(mode(place(lathe([(.01, 0), (4.6, 0), (4.6, .5), (.01, .6)], 12, M["void"]), (-9, 7, 2.1)), "img"))
    rivets(R := [], [(-1, 3, 2.2), (-1, 13, 2.2)], (0, 0, 1), 1.3, "laiton")
    L1 += mode(R, "img")
    o += pose(L1, loc, r)


def marteau(o, loc, r, L=40, tete=(9, 20, 9), mat="fer", seed=1, bois="chene"):
    """Manche le long de X, tete en travers au bout."""
    L1 = []
    rondin(L1, (0, 0, 0), (L, 0, 0), 4.2, 4.2, seed, bois, 6, x=(0, 0, 1), cap=(True, True), fin=-.12, rug=.4)
    q = taille(*tete, seed + 1, M[mat], 8, 2.2, .3, .1)
    L1 += [mode(place(q, (L - 4, 0, -tete[2] / 2)), "img"), place(bxc(-tete[0] / 2, tete[0] / 2, -tete[1] / 2, tete[1] / 2, -tete[2] / 2, tete[2] / 2, 1.4, "y", (1, 1), mat, True), (L - 4, 0, 0))]
    o += pose(L1, loc, r)


def ciseau(o, loc, r, L=26, seed=1):
    L1 = []
    rondin(L1, (0, 0, 0), (L * .45, 0, 0), 3.6, 3.6, seed, "chene", 6, x=(0, 0, 1), cap=(True, True), rug=.3)
    decoupe(L1, [(L * .45, -1.2), (L * .55, -1.6), (L, -2), (L, 2), (L * .55, 1.6), (L * .45, 1.2)], 1.2, "argent", (0, 0, -.6), t=.75)
    o += pose(L1, loc, r)


def parchemin_(o, loc, r, w=30, h=42, seed=1, traits=True):
    f = lambda u, v: ((u - .5) * w, (v - .5) * h, .4 + 3.4 * np.clip(np.abs(u - .5) * 2 - .72, 0, 1) ** 1.5 * 4 + .4 * np.sin(v * 7 + u * 3))
    L1 = []
    drap(L1, f, "papier", 26, 26, 5, 2, t=.6)
    if traits:                                               # traits de plan a l'encre brune
        g = rng(seed)
        for K in ([(-.28, -.3), (.28, -.3), (.28, .1), (-.28, .1), (-.28, -.3)], [(-.34, .1), (0, .34), (.34, .1)], [(-.08, -.3), (-.08, -.08), (.08, -.08), (.08, -.3)]):
            P = [(a * w, b * h, .4 + .4 * math.sin((b + .5) * 7 + (a + .5) * 3) + .5) for a, b in K]
            L1.append(mode(teinte(tube(P, [.55] * len(P), 5, M["cuirs"], cap=False), .2), "img"))
    o += pose(L1, loc, r)


def pate(o, x, y, z, s, h, seed, mat="poutre", ecart=0.0, w=9.0):
    poutre(o, (x + ecart * np.sign(x), y, -8), (x, y, z), w, h, seed, mat, sans=(0, 1))


def etabli():
    """Etabli : plateau de chene, etau, grande scie, maillet, planche entamee, pierre taillee, plan, copeaux, bois range dessous. 100 x 200 x 105."""
    debut()
    g = rng(7100)
    o = []
    for i in range(5):                                       # plateau
        x = -36 + i * 18.4
        poutre(o, (x, -97 - g.uniform(0, 2), 76), (x, 97 + g.uniform(0, 2), 76), 18, 8.4, 7101 + i, "chene", t=(.45, .7, .35, .6, .5)[i], usure=1.2)
    for s in (-1, 1):
        for x in (-34, 34):
            poutre(o, (x * 1.12, s * 78, -8), (x, s * 74, 73), 12, 12, 7110 + s + int(x), "poutre", sans=(0, 1))
        poutre(o, (-40, s * 76, 22), (40, s * 76, 22), 8, 9, 7116 + s, "poutre", (0, 1, 0))
        poutre(o, (-42, s * 75, 68), (42, s * 75, 68), 9, 9, 7118 + s, "poutre", (0, 1, 0))
    for i in range(3):                                       # tablette basse
        poutre(o, (-22 + i * 22, -84, 28), (-22 + i * 22, 84, 28), 20, 4, 7120 + i, "wood")
    for i in range(6):                                       # bois debite range dessous
        poutre(o, (-20 + (i % 3) * 15 + g.normal(), -70 + g.normal() * 3, 35 + (i // 3) * 8), (-20 + (i % 3) * 15, 6 + g.normal() * 5, 35 + (i // 3) * 8), 13, 6.6, 7130 + i, ("clair", "wood", "grise")[i % 3], t=g.uniform(.2, .8))
    for i in range(3):
        rondin(o, (-18 + i * 17, 20, 38 + (i % 2) * 2), (-18 + i * 17, 78, 38), 14, 14, 7140 + i, "root", 7, x=(1, 0, 0), cap=(True, True))
    # Dosseret a outils
    poutre(o, (-46, -96, 92), (-46, 96, 92), 5, 16, 7150, "poutre", (1, 0, 0))
    for y in (-88, 0, 88):
        poutre(o, (-46, y, 72), (-46, y, 104), 7, 8, 7152 + y, "poutre", (1, 0, 0), sans=(0,))
    for i, y in enumerate((-70, -56, -42)):                  # ciseaux ranges dans le dosseret
        ciseau(o, (-41, y, 105), (0, 90, 0), 24, 7156 + i)
    # Etau au bout du plateau, cote droit
    for x, w in ((28, 12), (46, 9)):
        q = taille(w, 34, 24, 7160 + x, M["fer"], 9, 2.4, .3, .2)
        o += [mode(place(q, (x - (6 if x > 40 else 0), 66, 76)), "img"), place(bxc(-w / 2, w / 2, -17, 17, 0, 24, 2, "y", (1, 1), "fer"), (x - (6 if x > 40 else 0), 66, 76))]
    o.append(mode(aligne(lathe([(.01, 0), (3.4, 0), (3.4, 4), (2.6, 4), (2.6, 12), (.01, 12)], 14, M["laiton"]), (42, 66, 87), (50, 66, 87)), "img"))
    rondin(o, (48, 56, 80), (48, 76, 95), 2.8, 2.8, 7165, "fer", 5, cap=(True, True), rug=.2, coeur="fer")
    poutre(o, (31.5, 40, 96), (31.5, 92, 96), 5, 15, 7166, "clair", (1, 0, 0), casse=(.5, 0), t=.6)      # piece serree dans l'etau
    # Sur le plateau
    poutre(o, (-6, -92, 83.4), (-14, 28, 83.4), 21, 5, 7170, "clair", t=.75, casse=(0, .25))
    scie(o, (6, -34, 86.6), (0, 0, 62), 62)
    marteau(o, (28, -64, 85), (0, 0, 74), 38, (13, 24, 13), "chene", 7172, "clair")
    parchemin_(o, (-24, 58, 80.4), (0, 0, 82), 34, 48, 3)
    q = block(26, 30, 19, 7174, M["moel"], 10, .8)
    o += [mode(place(teinte(q, .7), (22, 14, 80), (0, 0, 14)), "img"), place(bxc(-13, 13, -15, 15, 0, 19, 2.4, "y", (1, 1), "moel"), (22, 14, 80), (0, 0, 14))]
    ciseau(o, (18, 26, 101), (0, 8, -58), 26, 7176)
    pot = lathe([(.01, 0), (6, 0), (8, 6), (7.4, 13), (8.4, 15), (7, 15), (6, 10), (.01, 9)], 16, M["cuite"])
    o += [mode(place(pot, (-34, 14, 80)), "img"), mode(place(lathe([(6.6, 0), (8.2, 7), (8.2, 15), (.5, 11)], 7, M["cuite"], cap=False), (-34, 14, 80)), "lo")]
    for i in range(9):
        a = g.uniform(0, TAU)
        o.append(mode(tube([(-34 + math.cos(a) * 3, 14 + math.sin(a) * 3, 88), (-34 + math.cos(a) * 6.5, 14 + math.sin(a) * 6.5, 98)], [.8, .8], 5, M["fer"]), "img"))
    for i in range(30):                                      # copeaux
        x, y = g.uniform(-30, 44), g.uniform(-88, 40)
        t = np.linspace(0, g.uniform(3, 7), 14)
        rr = 2.6 * (1 - t / 11)
        q = np.stack([np.cos(t) * rr, np.sin(t) * rr, t * .5], 1) @ rot(*g.uniform(0, 360, 3)).T + (x, y, 82.4)
        o.append(mode(teinte(latte(q, .7, 2.8, 7180 + i, "clair", (0, 0, 1), usure=0), g.uniform(.5, 1)), "img"))
    rendre(o, "Etabli", 2200, 1024, (100, 200, 105), dist=440, cible=(0, 0, 54), touche=2.0, saillie=2.4)


def four():
    """Four a fondre : socle de pierres, cloche de briques, gueule rouge vers +X, cheminee, soufflet, lingotiere. 100 x 100 x 170."""
    debut()
    g = rng(7200)
    o = []
    n = 9
    for z0, z1, R, k in ((-7, 17, 49, 0), (17, 35, 45.5, .5)):         # socle
        for i in range(n):
            a = (i + k) * 360 / n
            q = block(26, TAU * R / n - .4, z1 - z0 - .4, 7201 + i + int(k * 40), M[("moels", "moel", "mid", "moels")[(i * 3 + int(k * 2)) % 4]], 9, 1.15)
            o.append(mode(place(q, (math.cos(math.radians(a)) * (R - 13), math.sin(math.radians(a)) * (R - 13), z0), (0, g.normal() * 2, a)), "peau"))
    o.append(mode(lathe([(.01, 2), (36, 2), (36, 34), (.01, 34)], 24, M["moels"]), "peau"))
    pr = [(41.5, 34), (42, 48), (40, 64), (34.5, 80), (26, 93), (19, 100)]       # cloche
    zz = np.linspace(34, 100, 9)
    rr = np.interp(zz, [p[1] for p in pr], [p[0] for p in pr])
    C, U_, V_, W, Hh = [], [], [], [], []
    for i in range(8):
        z, r = (zz[i] + zz[i + 1]) / 2, (rr[i] + rr[i + 1]) / 2
        d = np.array((rr[i + 1] - rr[i], zz[i + 1] - zz[i]))
        hh = np.linalg.norm(d)
        d /= hh
        m = max(8, int(TAU * r / 21))
        for j in range(m):
            a = (j + .5 * (i % 2)) * TAU / m
            if abs(math.remainder(a, TAU)) * r < 24 and z < 80:
                continue
            C.append((math.cos(a) * (r - 3 + g.normal() * .5), math.sin(a) * (r - 3 + g.normal() * .5), z))
            U_.append((-math.sin(a), math.cos(a), 0)), V_.append((math.cos(a) * d[0], math.sin(a) * d[0], d[1]))
            W.append(TAU * r / m - 1.4), Hh.append(hh - 1.4)
    o.append(mode(ecailles(C, U_, V_, W, Hh, 8, 7230, "brique", jeu=.04, ch=.24, dev=.02), "img"))
    o.append(mode(lathe([(r - 3.4, z) for r, z in pr] + [(.01, 100)], 32, M["suie" if "suie" in M else "mortier"], cap=False), "img"))
    o.append(mode(lathe([(p[0] + .6, p[1]) for p in pr], 14, M["brique"], cap=False), "masse"))
    o.append(mode(lathe([(.01, 34)] + pr + [(.01, 100)], 14, M["brique"]), "masse"))
    # Gueule : arc de pierres, fond de braise
    yy = lambda a: (math.cos(a) * 24, 55 + math.sin(a) * 24)
    for i in range(7):
        a = math.pi * (i + .5) / 7
        y, z = yy(a)
        q = taille(17, 11.8, 11.5, 7240 + i, M[("moel", "moels")[i % 2]], 7, 2.2, .8, .3)
        o.append(mode(place(place(q, (0, 0, -5.5)), (40.5, y, z), (math.degrees(a) - 90, 0, 0)), "peau"))
    for s in (-1, 1):
        o.append(mode(place(block(17, 12, 24, 7250 + s, M["moels"], 7, 1.0), (40.5, s * 24, 33)), "peau"))
    o.append(mode(place(block(32, 64, 8, 7253, M["moel"], 9, 1.0), (35, 0, 28)), "peau"))        # sole
    u, w = np.meshgrid(np.linspace(-1, 1, 40), np.linspace(0, 1, 44), indexing="ij")                          # fond : mur de feu, plus clair en bas
    lg = np.where(w < .5, 1.0, np.sqrt(np.clip(1 - ((w - .5) / .5) ** 2, 0, 1)))
    r_ = fbm(np.stack([u * 3, w * 4, 0 * u], -1).reshape(-1, 3), 4, 7254, ridged=True).reshape(u.shape)
    q = nappe(np.stack([42.6 + 1.4 * r_ - 1.0 * np.abs(u), u * lg * 18.6, 36 + w * 37.6], -1), "braise", t=np.clip(1.15 - 1.1 * w + .7 * (r_ - .5), 0, 1))
    if getN(q)[:, 0].mean() < 0:
        q.data.flip_normals()
    o.append(mode(q, "peau"))
    o.append(mode(place(taille(9, 23, 5, 7255, M["fer"], 7, 1.4, .2, .1), (47.5, 0, 35.4)), "peau"))       # lingotiere, deux coulees rouges
    for s in (-1, 1):
        o.append(mode(teinte(place(taille(5.6, 8, 2, 7256 + s, M["braise"], 5, .7, 0, .1), (47.5, s * 5.4, 39.4)), .35), "img"))
    for i in range(16):                                      # charbons ardents dans la gueule
        s = g.uniform(4, 8)
        o.append(mode(place(caillou(s * 1.2, s, s, 7260 + i, "braise" if i % 4 else "charbon", 10, 2), (43 + g.uniform(-1, 2), g.uniform(-16, 16), 37 + g.uniform(0, 7)), tuple(g.uniform(-40, 40, 3))), "img"))
    # Cheminee
    f = []
    for k in range(4):
        q = []
        briques(q, 34, 160, 7270 + k, (), None, 84, 17, 11, 8, "brique", .02)
        f += cote([p for p in q if p], k, (-17, 17, -17, 17, 0))
    o += mode(pose(f, (-13, 0, 0)), "img")
    for j in range(9):                                       # briques d'angle, une fois sur deux en long
        for k in range(4):
            sx, sy = ((1, 1), (-1, 1), (-1, -1), (1, -1))[k]
            a, b = (15, 9.6) if (j + k) % 2 else (9.6, 15)
            q = taille(a, b, 7.5, 7300 + j * 4 + k, M["brique"], 6, 1.2, .5, .4)
            o.append(mode(teinte(place(q, (-13 + sx * (18.0 - a / 2), sy * (18.0 - b / 2), 84.4 + j * 8.4)), g.uniform(.1, .9)), "img"))
    o.append(mode(place(lathe([(23.4, 84), (23.4, 160)], 4, M["brique"], smooth=False), (-13, 0, 0), (0, 0, 45)), "masse"))
    for k in range(4):
        q = taille(11, 41, 11, 7280 + k, M[("moel", "moels")[k % 2]], 9, 2.4, 1.0, .4)
        o.append(mode(place(place(q, (16, 0, 159)), (0, 0, 0), (0, 0, 90 * k)), "peau"))
        place(q, (-13, 0, 0))
    o += [mode(place(lathe([(.01, 0), (15, 0), (.01, .4)], 4, M["void"], smooth=False), (-13, 0, 160.6), (0, 0, 45)), "peau")]

    # Cerclage de fer de la cloche
    a = np.linspace(math.radians(32), TAU - math.radians(32), 60)
    o.append(mode(latte(np.stack([np.cos(a) * 42.6, np.sin(a) * 42.6, 0 * a + 57], 1), 6, 2.4, 7290, "fer", (0, 0, 1), usure=.5), "peau"))
    rivets(R := [], [(math.cos(b) * 44, math.sin(b) * 44, 57) for b in np.linspace(.7, TAU - .7, 14)], [(math.cos(b), math.sin(b), 0) for b in np.linspace(.7, TAU - .7, 14)], 1.6, "fer")
    o += mode(R, "img")
    rendre(o, "Four", 1700, 1024, (100, 100, 170), sol=-6, dist=430, cible=(0, 0, 78), touche=2.4, maille=1.5, saillie=2.8)


def coffre():
    """Coffre du joueur : planches, deux ferrures, serrure, anses de corde, couvercle bombe. 70 x 95 x 75."""
    debut()
    o = []
    H0 = 41
    o.append(mode(place(taille(56, 81, 40, 7300, M["void"], 5, .6, 0, 0), (0, 0, 2)), "img"))
    for k in range(3):                                       # planches des quatre faces
        z = 7.5 + k * 13.4
        for s in (-1, 1):
            o.append(mode(madrier((s * 28.6, -42, z), (s * 28.6, 42, z), 5.4, 12.8, 7301 + k + 5 * s, ("wood", "chene", "wood")[k], t=(.5, .35, .7)[k]), "img"))
            o.append(mode(madrier((-28, s * 41, z), (28, s * 41, z), 5.4, 12.8, 7311 + k + 5 * s, ("chene", "wood", "chene")[k], (0, 1, 0)), "img"))
    o.append(bx(-31.2, 31.2, -43.6, 43.6, 1, H0, "wood"))
    for s in (-1, 1):
        poutre(o, (s * 30, -46.4, 4), (s * 30, 46.4, 4), 10, 9, 7320 + s, "poutre")          # plinthe
        poutre(o, (-30, s * 43, 4), (30, s * 43, 4), 9, 9, 7322 + s, "poutre", (0, 1, 0))
        poutre(o, (s * 30.6, -45.5, 39), (s * 30.6, 45.5, 39), 7, 6, 7324 + s, "poutre")
        poutre(o, (-30, s * 43, 39), (30, s * 43, 39), 6.5, 6, 7326 + s, "poutre", (0, 1, 0))
        for sy in (-1, 1):                                   # pieds
            o += [mode(place(taille(13, 13, 11, 7330 + s + 3 * sy, M["poutre"], 7, 2, .5, .2), (s * 28.5, sy * 41, -7)), "img"), bx(s * 28.5 - 6, s * 28.5 + 6, sy * 41 - 6, sy * 41 + 6, -6, 1, "poutre", "bt")]
    # Couvercle : sept lames cintrees
    zc, A, B_ = 43.0, 31.0, 27.0
    th = np.linspace(0, math.pi, 8)
    for i in range(7):
        a, b = th[i], th[i + 1]
        p, q = (np.array((math.cos(c) * A, 0, zc + math.sin(c) * B_)) for c in (a, b))
        d = q - p
        n_ = np.array((-d[2], 0, d[0]))
        n_ = -n_ / np.linalg.norm(n_)
        m = (p + q) / 2
        if (m - (0, 0, zc)) @ n_ < 0:
            n_ = -n_
        o.append(mode(madrier(m - YY * 44.5, m + YY * 44.5, np.linalg.norm(d) * .985, 4.6, 7340 + i, ("wood", "chene", "wood", "grise", "wood", "chene", "wood")[i], tuple(d), t=(.4, .7, .5, .6, .3, .65, .5)[i]), "img"))
    V = [(math.cos(a) * (A + 2), y, zc + math.sin(a) * (B_ + 2)) for y in (-44.6, 44.6) for a in th]
    o.append(mode(mesh("couvercle", V, [(i, i + 8, i + 9, i + 1) for i in range(7)] + [tuple(range(8)), tuple(range(8, 16))[::-1]], M["wood"], False), "lo"))
    for s in (-1, 1):
        o.append(mode(place(mesh("joue", [(math.cos(a) * A, 0, zc + math.sin(a) * B_) for a in th], [tuple(range(8))[::s]], M["wood"], False), (0, s * 44, 0)), "img"))
    # Ferrures : deux bandes qui font le tour, serrure
    t = np.linspace(-.04, math.pi + .04, 26)
    for y in (-29, 29):
        P = np.r_[[(33.4, y, 8), (33.4, y, 24), (33.6, y, 38)], np.stack([np.cos(t) * (A + 3.4), 0 * t + y, zc + np.sin(t) * (B_ + 3.4)], 1), [(-33.6, y, 38), (-33.4, y, 8)]]
        o.append(mode(latte(P, 8.4, 2.6, 7350 + y, "fer", (0, 1, 0), usure=.5), "img"))
        T = np.linspace(0, math.pi, 7)
        for w0, w1 in ((-4.2, 4.2),):
            K = [(34.8, 8), (34.8, 40)] + [(math.cos(a) * (A + 4.7), zc + math.sin(a) * (B_ + 4.7)) for a in T[1:-1]] + [(-34.8, 40), (-34.8, 8)]
            V = [(x, y + w, z) for w in (w0, w1) for x, z in K]
            m = len(K)
            o.append(mode(mesh("bande", V, [(i, i + m, i + m + 1, i + 1) for i in range(m - 1)], M["fer"], False), "lo"))
            K2 = [(x * .92, z - 2.2 if z > 41 else z) for x, z in K]
            for w, sg in ((w0, 1), (w1, -1)):
                V = [(x, y + w, z) for x, z in K] + [(x, y + w, z) for x, z in K2]
                o.append(mode(mesh("chant", V, [((i, i + 1, i + 1 + m, i + m) if sg > 0 else (i + m, i + m + 1, i + 1, i)) for i in range(m - 1)], M["fer"], False), "lo"))
        rivets(R := [], [(35, y, z) for z in (12, 24, 35)] + [(math.cos(a) * (A + 4.9), y, zc + math.sin(a) * (B_ + 4.9)) for a in (.35, .85, 1.35, 1.85)], [(1, 0, 0)] * 3 + [(math.cos(a), 0, math.sin(a)) for a in (.35, .85, 1.35, 1.85)], 1.7, "laiton")
        o += mode(R, "img")
    o += [mode(place(taille(4, 19, 20, 7360, M["laiton"], 9, 1.8, 0, .1), (34, 0, 27)), "img"), bx(32, 36, -9.4, 9.4, 27, 47, "laiton", "bx"), mode(place(taille(5, 9, 15, 7361, M["fer"], 7, 1.4, 0, .1), (35, 0, 39)), "img"), bx(33, 37.6, -4.4, 4.4, 39.4, 53.6, "fer", "x")]
    o += [mode(place(lathe([(.01, 0), (2.4, 0), (2.4, 1), (.01, 1)], 10, M["void"]), (35.6, 0, 34), (0, 90, 0)), "img"), mode(place(taille(1.6, 1.8, 5, 7362, M["void"], 4, .3, 0, 0), (36, 0, 28.5)), "img")]
    for s in (-1, 1):                                        # anses
        a = np.linspace(0, math.pi, 18)
        cable(o, np.stack([np.cos(a) * 11, s * (45.4 + 2.2 * np.sin(a)), 31 - 11 * np.sin(a)], 1), 2.2, 7370 + s, "chanvre", 3, 9, 4, .3)
        for x in (-11, 11):
            o += [mode(place(taille(6, 4, 7, 7374 + s + x, M["fer"], 5, 1, 0, .1), (x, s * 45, 29)), "img")]
    rendre(o, "Coffre", 1000, 512, (70, 95, 75), dist=230, cible=(0, 0, 32), touche=1.6, saillie=2.2)


def lit():
    """Lit : bois, matelas de paille, couverture de pieces cousues, oreiller de laine du cote -Y du jeu (+Y ici). 100 x 200 x 75."""
    debut()
    g = rng(7400)
    o = []
    for sy, h in ((1, 75), (-1, 50)):                        # tete et pied
        for sx in (-1, 1):
            rondin(o, (sx * 43.5, sy * 94, -8), (sx * 43.5, sy * 94, h), 12, 12, 7401 + sx + 3 * sy, "poutre", 7, 0, 5, pointe=.6, rug=.7)
        for i, z in enumerate((26, 42, 58) if sy > 0 else (24, 38)):
            poutre(o, (-40, sy * 94, z), (40, sy * 94, z), 5.4, 14.6, 7410 + i + 5 * sy, ("wood", "chene")[i % 2], (0, 1, 0), t=(.4, .7, .5)[i])
        poutre(o, (-41, sy * 94, h - 8), (41, sy * 94, h - 8), 8.4, 7, 7418 + sy, "poutre", (0, 1, 0))
    for s in (-1, 1):
        poutre(o, (s * 44, -92, 20), (s * 44, 92, 20), 7, 15, 7420 + s, "wood")
    # Matelas de paille
    o += [mode(place(taille(82, 178, 17, 7424, M["toile"], 14, 5, 0, .8), (0, 0, 24)), "img"), bx(-41, 41, -88, 88, 24, 41, "toile", "b")]
    for i in range(70):
        s, y = (1 if g.random() < .5 else -1), g.uniform(-80, 88)
        p = np.array((s * 40, y, g.uniform(27, 37)))
        o.append(mode(tube([p, p + (s * g.uniform(3, 7), g.normal() * 5, g.uniform(-4, 2))], [.7, .35], 4, M["paille"]), "img"))
    coussin(o, (0, 66, 48), (68, 36, 19), "laine", 7430, (6, 0, 2), (9, 6))
    # Couverture : seize pieces, gros points, un coin rabattu
    BU, BV = np.array((0, .13, .27, .47, .60, .78, .90, 1)), np.array((0, .22, .37, .62, .79, 1))        # pieces inegales
    LX, LY = len(BU) - 1, len(BV) - 1
    ca = rng(7437).choice(5, (LX, LY), p=(.32, .10, .30, .16, .12))
    for i in range(LX):
        for j in range(LY):
            while (i and ca[i, j] == ca[i - 1, j]) or (j and ca[i, j] == ca[i, j - 1]):
                ca[i, j] = (ca[i, j] + 1) % 5
    iu, iv = lambda u: np.clip(np.searchsorted(BU, u, "right") - 1, 0, LX - 1), lambda v: np.clip(np.searchsorted(BV, v, "right") - 1, 0, LY - 1)
    fu = lambda u: np.clip((u - BU[iu(u)]) / (BU[iu(u) + 1] - BU[iu(u)]), 0, 1)
    fv = lambda v: np.clip((v - BV[iv(v)]) / (BV[iv(v) + 1] - BV[iv(v)]), 0, 1)

    def f(u, v):
        S = (u * 2 - 1) * 72
        a = np.abs(S)
        yb = 40 + 5 * np.sin(u * 4 + 1)
        y = -91 + v * (yb + 91)
        bo = .9 * np.abs(np.sin(fu(u) * math.pi)) ** .4 * np.abs(np.sin(fv(v) * math.pi)) ** .4
        co = 6.5 * np.exp(-((a - 14) / 13.0) ** 2) * sstep(0, .25, v) + 3 * np.exp(-((v - .1) / .1) ** 2) * (a < 40)      # forme d'un dormeur parti
        plis = 1.6 * fbm(np.stack([u * 5, v * 6, 0 * u + 2], -1).reshape(-1, 3), 3, 7436).reshape(u.shape)
        d = np.maximum(a - 40, 0)
        x = np.sign(S) * (np.minimum(a, 40) + 7.6 * (1 - np.exp(-d / 5)) + .06 * d + 1.3 * np.sin(v * 21 + 2 * np.sign(S)) * d / 32)
        z = 43.5 + (co * .55 + plis + 1.6 * bo) * np.exp(-d / 9) - np.where(d > 0, d - 3.4 * (1 - np.exp(-d / 3.4)), 0)
        z = np.maximum(z, 14.5 + 2.0 * np.sin(v * 17))
        r_ = sstep(.90, 1.0, v)
        return x, y - 0 * r_, z + 2.2 * np.sin(r_ * math.pi)
    k = lambda u, v: ca[iu(u), iv(v)]
    sale = lambda u, v: fbm(np.stack([u * 6, v * 7, 0 * u + 8], -1).reshape(-1, 3), 4, 7438).reshape(u.shape)
    drap(o, f, ("vin", "ocre", "petro", "toile", "cuirs"), 150, 150, t=lambda u, v: .34 + .20 * np.sin(iu(u) * 2.3 + iv(v) * 1.7) + .5 * sale(u, v), k=k, us=(0, .10, .20, .245, .36, .5, .64, .755, .80, .90, 1), vs=np.linspace(0, 1, 7))
    pt = lambda u, v: np.array([float(np.asarray(q).reshape(-1)[0]) for q in f(np.array([[u]]), np.array([[v]]))])
    for i in range(1, LX):
        for j in range(21):
            v = (j + .5) / 21
            a, b = pt(BU[i] - .012, v), pt(BU[i] + .012, v)
            o.append(mode(tube([a, (a + b) / 2 + (0, 0, 1.3), b], [.7, .9, .7], 5, M["chanvre"]), "img"))
    for j in range(1, LY):
        for i in range(24):
            u = (i + .5) / 24
            a, b = pt(u, BV[j] - .014), pt(u, BV[j] + .014)
            o.append(mode(tube([a, (a + b) / 2 + (0, 0, 1.3), b], [.7, .9, .7], 5, M["chanvre"]), "img"))
    # Peau de bete jetee sur le pied du lit
    bord = lambda a: 1 + .16 * math.sin(a * 3 + 1) + .11 * math.sin(a * 5 + 2) + .07 * math.sin(a * 9)
    for i in range(1500):
        a, r = g.uniform(0, TAU), math.sqrt(g.uniform(0, 1))
        u, v = .47 + math.cos(a) * r * .33 * bord(a), .19 + math.sin(a) * r * .155 * bord(a)
        p = pt(u, float(np.clip(v, .01, .99)))
        L_ = g.uniform(5, 9)
        d = np.array(((u - .47) * 5 + g.normal() * 1.4, -4.6 + g.normal() * 1.2, 0))
        d = d / np.linalg.norm(d) * L_
        clair_ = abs(u - .47) < .05
        o.append(mode(teinte(tube([p + (0, 0, .4), p + d * .5 + (0, 0, 2.6), p + d + (0, 0, 1.2)], [1.5, 1.3, .2], 4, M["poutre" if clair_ else "grise" if r > .8 else "wood"]), float(np.clip(g.uniform(.1, .7) + (.2 if r > .8 else 0), 0, 1))), "img"))
    P = np.array([pt(u, .995) for u in np.linspace(.03, .97, 40)])                         # ourlet de laine
    o += [mode(teinte(tube(P + (0, 0, .4), [3.0] * 40, 8, M["laine"]), .7), "img"), mode(boyau(P[::5] + (0, 0, .4), 3.0, 4, "laine"), "lo")]
    # Fil d'aiguille pique dans la tete du lit
    o.append(mode(place(lathe([(.01, -2), (5, -2), (5.6, 0), (5, 2), (.01, 2)], 20, M["laiton"]), (0, 90.6, 58), (90, 0, 0)), "img"))
    rendre(o, "Lit", 1500, 1024, (100, 200, 75), dist=430, cible=(0, 0, 34), touche=2.0, saillie=2.6)


def torche():
    """Torche plantee : pieu, panier de fer, tete d'etoffe a la resine qui rougeoie. 20 x 20 x 150, flamme du jeu a z = 146."""
    debut()
    g = rng(7500)
    o = []
    rondin(o, (0, 0, -8), (.8, .3, 122), 7.4, 7.4, 7501, "wood", 6, rug=1.2, cap=(False, False), fin=-.18)
    lien(o, (.4, .2, 104), ZZ, 8.6, 8.6, 7502, 4, 1.3, n=6, carre=2.2)
    lien(o, (.2, 0, 70), ZZ, 8, 8, 7503, 5, 1.2, "cuirs", n=6, carre=2.2, noeud_=False)
    for i in range(4):                                       # pierres de calage
        a = i * TAU / 4 + .5
        s = (9, 7.6, 8.6, 7)[i]
        o.append(mode(place(caillou(s, s * .9, s * .9, 7505 + i, ("moel", "moels")[i % 2], 14, 3), (math.cos(a) * 5.6, math.sin(a) * 5.6, 1)), "fin"))
    zz = np.linspace(114, 146, 44)                           # etoffe a la resine : croute noire, braise dans les fentes et au sommet
    q = lathe([(.01, 113.6)] + [(float(np.interp(z, [114, 119, 128, 137, 143, 146], [4.4, 7.4, 8.6, 8.0, 6.4, 4.0])), float(z)) for z in zz] + [(2, 147), (.01, 147.4)], 56, M["charbon"])
    P = getV(q)
    a = np.arctan2(P[:, 1], P[:, 0])
    setV(q, P + getN(q) * (.9 * np.abs(np.sin(P[:, 2] * .42 + a * .5)))[:, None])
    o.append(mode(net(teinte(croute(q, lambda P: np.interp(P[:, 2], [114, 124, 138, 143, 147], [.10, .34, .52, .80, 1.0]), 7520, 5.0, 1.4), .6), 40), "img"))
    for i, (z, m) in enumerate(((118.5, "cuirs"), (126, "charbon"), (134, "cuirs"))):                       # bandes serrees
        t = np.linspace(0, TAU * 1.15, 40)
        R = float(np.interp(z, [114, 119, 128, 137, 143], [5, 8, 9.2, 8.6, 7])) + .5
        o.append(mode(latte(np.stack([np.cos(t + i) * R, np.sin(t + i) * R, z + 1.8 * np.sin(t * 1.0 + i * 2) + t * .35], 1), 4.2, 1.2, 7524 + i, m, (0, 0, 1), usure=1.4, t=.6), "img"))
    for i in range(9):                                       # lambeaux calcines au sommet
        b = i * TAU / 9 + g.normal() * .2
        c, s = math.cos(b), math.sin(b)
        o.append(mode(tube(echine([(c * 6, s * 6, 140), (c * 5.4, s * 5.4, 146), (c * (3 + g.normal()), s * (3 + g.normal()), 150 + g.normal())], 6), np.linspace(2.0, .3, 6), 5, M["charbon" if i % 3 else "braise"]), "img"))
    o.append(mode(lathe([(4.6, 113.4), (9.2, 122), (9.4, 132), (7.6, 143), (2.4, 150)], 7, M["braise"], cap=True), "lo"))
    for i in range(3):                                       # griffes de fer
        a = i * TAU / 3 + .4
        c, s = math.cos(a), math.sin(a)
        K = echine([(c * 4.2, s * 4.2, 108), (c * 9.2, s * 9.2, 118), (c * 9.8, s * 9.8, 131), (c * 7.4, s * 7.4, 141)], 14)
        fil(o, K, np.linspace(1.5, .9, 14), "fer", 3, .4)
    K = np.linspace(0, TAU, 25)
    o.append(mode(tube(np.stack([np.cos(K) * 9.6, np.sin(K) * 9.6, 0 * K + 124], 1), [1.2] * 25, 6, M["fer"]), "img"))
    rendre(o, "Torche", 500, 512, (20, 20, 150), dist=330, cible=(0, 0, 74), touche=1.5, cache=False, saillie=1.8)


# ================================================================== Second groupe de postes
def tourne(o, pr, mat, n=10, loc=Z3, r=Z3, seed=0, bosse=.4, pl=None, seg=40, t=None, etq="img", cap=True):
    """Piece tournee : profil detaille un peu bossele, profil leger (pl, ou le meme) a n pans."""
    pr = [tuple(map(float, p)) for p in pr]
    P = [pr[0]]
    for a, b in zip(pr, pr[1:]):                             # points intermediaires pour la bosse
        k = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 4))
        P += [(a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k) for i in range(1, k + 1)]
    q = lathe(P, seg, M[mat], cap=cap)
    V = getV(q)
    if bosse:
        k = np.clip(np.hypot(V[:, 0], V[:, 1]) / 4, 0, 1)
        setV(q, V + getN(q) * (fbm(V / 11 + seed * 1.3, 4, seed) * bosse * k)[:, None])
    net(q, 32)
    L = [mode(teinte(q, float(rng(seed).uniform(.35, .7)) if t is None else t), etq), mode(lathe(pl or pr, n, M[mat], smooth=False, cap=False), "lo")]
    o += pose(L, loc, r)
    return L[0]


def cercle(o, R, z, w, e, mat, seed, c=(0, 0), n=40, clous=0):
    """Cerclage de metal (dans la texture seulement)."""
    a = np.linspace(0, TAU, n + 1)
    L = [latte(np.stack([np.cos(a) * R + c[0], np.sin(a) * R + c[1], 0 * a + z], 1), w, e, seed, mat, (0, 0, 1), usure=.4)]
    if clous:
        b = np.arange(clous) * TAU / clous + .2
        rivets(L, np.stack([np.cos(b) * (R + e / 2) + c[0], np.sin(b) * (R + e / 2) + c[1], 0 * b + z], 1), np.stack([np.cos(b), np.sin(b), 0 * b], 1), 1.4, "fer")
    o += mode(L, "img")


def tonnelet(o, R, H0, seed, loc=Z3, r=Z3, n=12, ventre=1.14, mats_=("chene", "wood", "chene"), haut=True, creux=0.0, liquide=None, pans=10):
    """Tonneau : douelles bombees, cercles de fer, fond ou liquide."""
    g = rng(seed)
    L = []
    f = lambda z: R * (1 + (ventre - 1) * (1 - (2 * z / H0 - 1) ** 2))
    zz = np.linspace(0, H0, 12)
    for i in range(n):
        a = i * TAU / n
        w = TAU * R * ventre / n
        P = np.stack([np.cos(a) * (f(zz) - 1.6), np.sin(a) * (f(zz) - 1.6), zz + (g.uniform(-1, .6) if haut else 0) * (zz / H0)], 1)
        q = latte(P, w * .985, 3.6, seed * 5 + i, mats_[i % len(mats_)], (-math.sin(a), math.cos(a), 0), usure=.8)
        V = getV(q)                                          # douelle plus etroite aux deux bouts
        th = np.arctan2(V[:, 1], V[:, 0]) - a
        th = np.angle(np.exp(1j * th))
        rr = np.hypot(V[:, 0], V[:, 1])
        th *= f(np.clip(V[:, 2], 0, H0)) / (R * ventre) * (R * ventre) / np.maximum(f(np.clip(V[:, 2], 0, H0)), 1)
        th = np.clip(th, -math.pi / n * .99, math.pi / n * .99)
        setV(q, np.stack([np.cos(a + th) * rr, np.sin(a + th) * rr, V[:, 2]], 1))
        L.append(mode(q, "img"))
    for k, z in enumerate((.10, .32, .68, .90)):
        cercle(L, f(z * H0) + .9, z * H0, H0 * .055 + 1.2, 1.6, "fer" if k % 3 else "rust", seed + 40 + k, clous=2, n=36)
    zt = H0 - (creux or H0 * .045)
    L.append(mode(teinte(lathe([(R * .96, zt), (.01, zt)], 24, M[liquide or mats_[0]], cap=False), .45), "img"))
    if not liquide:
        for i in range(5):
            y = (i - 2) * R * .36
            d = math.sqrt(max((R * .92) ** 2 - y * y, 1))
            L.append(mode(madrier((-d, y, zt + .4), (d, y, zt + .4), R * .35, 1.6, seed + 60 + i, mats_[i % len(mats_)], (0, 1, 0), usure=.6), "img"))
    pr = [(R, 0), (f(H0 * .28), H0 * .28), (f(H0 * .72), H0 * .72), (R, H0), (R - 3.4, H0), (R - 3.6, zt), (.01, zt)]
    q = mode(lathe(pr, pans, M["chene"], smooth=False, cap=False), "lo")
    L.append(q)
    o += pose(L, loc, r)
    return L


def seau(o, loc, r=Z3, s=1.0, seed=1, eau=None, anse=True):
    L = []
    pr = [(.01, 0), (10, 0), (13, 22), (11.4, 22), (10.6, 17), (.01, 17)]
    q = lathe([(9.4, 1), (9.6, 0), (10, 0), (13, 22), (11.6, 22.2), (10.6, 16)], 14, M["wood"], smooth=False, cap=False)
    L += [mode(q, "img"), mode(teinte(lathe([(11, 17), (.01, 17.4)], 20, M[eau or "terre"], cap=False), .5), "img")]
    for z, R in ((5, 10.9), (17, 12.5)):
        cercle(L, R, z, 2.8, 1.1, "fer", seed + int(z), n=28)
    if anse:
        a = np.linspace(0, math.pi, 17)
        fil(L, np.stack([np.cos(a) * 12.4, 5 * np.sin(a), 20 + 11 * np.sin(a)], 1), .7, "fer", 3)
    L.append(mode(lathe([(9.8, 0), (12.9, 22), (11.2, 22), (10.4, 17), (.01, 17)], 8, M["wood"], smooth=False, cap=False), "lo"))
    o += pose(L, loc, r, s)


def enclume():
    """Enclume sur sa souche cerclee, fer rouge en travail, marteau, pinces, baquet de trempe. 100 x 100 x 90."""
    debut()
    g = rng(7600)
    o = []
    # Souche
    rondin(o, (-6, 2, -8), (-6, 2, 50), 58, 56, 7601, "root", 11, rug=1.4, lo=False, t=.45)
    o.append(mode(place(lathe([(30, -6), (27.5, 8), (26.5, 50), (.01, 50)], 11, M["root"], smooth=False, cap=False), (-6, 2, 0)), "lo"))
    cercle(o, 27.6, 39, 5.4, 1.6, "fer", 7603, (-6, 2), clous=10)
    for i, a in enumerate((25, 100, 170, 245, 320)):          # empattements de racine
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        q = KV.racine([(-6 + c * 20, 2 + s * 20, 17), (-6 + c * 30, 2 + s * 30, 4), (-6 + c * 41, 2 + s * 41, -5)], [8, 7, 4], 7604 + i)
        o.append(mode(q, "fin"))
    # Enclume, la corne vers la gauche de l'ecran
    v = Vol((-22, -48, -2), (22, 48, 42), .9)
    v.add(box((0, 0, 3.5), (15, 21, 4.5), 1.2))
    v.add(box((0, 0, 13), (7.6, 11.5, 10), 2), 9)
    v.add(box((0, 5, 29), (10.5, 23, 7.4), .6), 7)
    v.add(limb([(0, -14, 29), (0, -27, 31), (0, -44, 34.5)], [8.8, 6.6, 1.2]), 4)
    v.add(box((0, 27, 32), (8.4, 9, 4), .5), 2)
    D = np.maximum(v.D, np.broadcast_to(v.Z - 36.0, v.n))
    D = np.maximum(D, -(np.maximum(np.abs(v.X), np.abs(v.Y - 25)) - 2.2 + 0 * v.Z))       # trou carre
    o.append(mode(place(sculpte(v, D, "fer", 7610, 9000, .55, 11, .55), (-6, 4, 50)), "fin"))
    o[-1]["poids"] = 1.7
    o.append(mode(teinte(place(taille(19.5, 44, 1.6, 7611, M["argent"], 9, .6, .3, .2), (-6, 9, 85.2)), .45), "img"))
    # Fer rouge
    for x0, x1, m, t in ((-24, -4, "fer", .5), (-5, 3, "braise", .05), (2, 17, "braise", .6)):               # du noir au blanc
        k = np.linspace(0, 1, 10)
        o.append(mode(latte(np.stack([x0 + (x1 - x0) * k, 10 + 0 * k, 88 + 0 * k], 1), 5.0, 2.6, 7612 + x1, m, (0, 1, 0), t=t), "img"))
    o.append(bx(-24, 17, 7.6, 12.4, 86.6, 89.4, "fer"))
    marteau(o, (28, -2, 89.8), (0, 0, 158), 38, (10, 17, 10), "fer", 7614)
    for s in (-1, 1):                                        # pinces appuyees contre la souche
        P = echine([(35, 22 + s * 5, 1), (31, 22 + s * 3.4, 22), (25.5, 22, 42), (23.5, 22 - s * 3.6, 50), (22.6, 22 - s * .8, 57)], 16)
        fil(o, P, np.linspace(1.6, 1.9, 16), "fer", 4, .4)
    seau(o, (29, -32, -1), (0, 0, 40), 1.3, 7620, "eauc")
    rendre(o, "Enclume", 1500, 1024, (97, 97, 90), .5, dist=300, cible=(0, 0, 44), touche=1.8, saillie=4.2, cache=False)


def marmite():
    """Marmite ventrue pendue a un trepied de perches, ragout, louche, braises et pierres dessous. 100 x 100 x 130."""
    debut()
    g = rng(7700)
    o = []
    for i in range(9):                                       # foyer
        a = math.radians(i * 40 + 12)
        s = (17, 14, 18, 15, 17, 13, 18, 16, 14)[i]
        o.append(mode(place(caillou(s, s * 1.05, s * .9, 7701 + i, ("moel", "moels", "mid")[i % 3], 15, 3), (math.cos(a) * 30, math.sin(a) * 30, 2.5), (0, 0, math.degrees(a))), "fin"))
    lit_braises(o, 24, 1, 8, 7710, 34, (3, 7))
    for i, a in enumerate((20, 140, 262)):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        buche(o, (c * 33, s * 33, 9), (c * 5, s * 5, 13), 4.6, 7712 + i, .55, "root")
    A = [(-45, -45), (-47, 46), (48, 1)]                     # trepied
    for i, (x, y) in enumerate(A):
        d = np.array((-x, -y)) * .16
        rondin(o, (x, y, -8), (d[0] - 3, d[1], 130), 7.4, 7.4, 7720 + i, ("wood", "grise", "wood")[i], 6, pb=5, pointe=.5, fin=.14)
    lien(o, (-2, 0, 113), ZZ, 17, 17, 7725, 5, 1.5, n=7, carre=2.2, bas=True)
    o += mode(H.chaine((-1, 0, 110), (-1, 0, 80), 2.6, "fer"), "img")
    o.append(mode(boyau([(-1, 0, 110), (-1, 0, 80)], 1.6, 4, "fer"), "lo"))
    pr = [(.01, 22), (14, 23.5), (22.5, 31), (25.5, 42), (23.5, 54), (20.5, 60), (23.5, 64), (24, 66.5), (21.4, 67), (19.2, 62), (.01, 62)]
    tourne(o, pr, "charbon", 12, (-1, 0, 0), seed=7730, bosse=1.1, pl=[(.01, 22), (15, 24), (25.6, 40), (21, 59), (24.4, 66.6), (20.6, 66.6), (19.4, 62.5), (.01, 63.5)], t=.95)
    q = nappe(np.stack([*(lambda a, r: (np.cos(a) * r - 1, np.sin(a) * r, 63.4 + .9 * np.sin(r * .9 + a * 2) + 1.0 * np.cos(a * 5 + r)))(*np.meshgrid(np.linspace(0, TAU, 40), np.linspace(.1, 20, 14), indexing="ij"))], -1), "ragout", t=.5)
    if getN(q)[:, 2].mean() < 0:
        q.data.flip_normals()
    o.append(mode(q, "img"))
    for i in range(20):                                      # morceaux qui flottent
        a, r = i * 2.4, 18 * math.sqrt((i + .5) / 20)
        s = g.uniform(3.4, 5.6)
        o.append(mode(place(caillou(s * 1.2, s, s * .8, 7740 + i, ("ocre", "vin", "feuil", "laine")[i % 4], 11, 2), (math.cos(a) * r - 1, math.sin(a) * r, 63.0), tuple(g.uniform(-30, 30, 3))), "img"))
    a = np.linspace(0, math.pi, 19)                          # anse
    fil(o, np.stack([0 * a - 1, np.cos(a) * 23.6, 62 + 19 * np.sin(a)], 1), 1.3, "fer", 4, .5)
    for s in (-1, 1):
        o.append(mode(place(taille(6, 4, 8, 7750 + s, M["fer"], 5, 1, 0, .1), (-1, s * 23.6, 56)), "img"))
    fil(o, echine([(7, -6, 63), (17, -14, 78), (25, -20, 93)], 12), 1.5, "clair", 4)                # louche
    # Planche a decouper au pied, legumes, bol
    poutre(o, (28, 24, 4.6), (43, 41, 4.6), 17, 3, 7760, "clair", (1, -1, 0))
    for i in range(5):
        o.append(mode(place(caillou(6, 5, 4.4, 7762 + i, ("ocre", "vin")[i % 2], 11, 2), (31 + i * 2.7, 30 + (i * 5) % 9, 7.4)), "fin"))
    tourne(o, [(.01, 0), (5, 0), (8, 6), (7, 6.4), (4, 3), (.01, 3)], "cuite", 7, (38, -28, 0), seed=7765, bosse=.2)
    rendre(o, "Marmite", 1500, 1024, (100, 98, 130), dist=370, cible=(0, 0, 58), touche=1.8, saillie=3.2, cache=False)


def alambic():
    """Alambic : cucurbite de cuivre sur son four, col de cygne, serpentin dans une cuve, bonbonne lumineuse, fioles, herbes. 100 x 200 x 160."""
    debut()
    g = rng(7800)
    o = []
    # Socle de pierres du cote -Y (gauche de l'ecran) avec sa gueule de braise
    for z0, z1, R, k, n in ((-7, 20, 43, 0, 9), (20, 40, 40, .5, 9)):
        for i in range(n):
            a = (i + k) * 360 / n
            if z0 > 0 and (a < 21 or a > 339):
                continue
            q = block(22, TAU * R / n - .4, z1 - z0 - .4, 7801 + i + int(k * 40), M[("moels", "moel", "mid")[(i * 2 + int(k * 2)) % 3]], 8, 1.15)
            o.append(mode(place(q, (math.cos(math.radians(a)) * (R - 11), -50 + math.sin(math.radians(a)) * (R - 11), z0), (0, 0, a)), "peau"))
    o += [mode(place(lathe([(.01, 2), (31, 2), (31, 39), (.01, 39)], 20, M["moels"]), (0, -50, 0)), "peau"), mode(place(taille(4, 24, 19, 7820, M["braise"], 5, 1, 0, 0), (29.5, -50, 20)), "img")]
    for i in range(9):
        s = g.uniform(4, 7)
        o.append(mode(place(caillou(s * 1.2, s, s, 7822 + i, "braise" if i % 3 else "charbon", 10, 2), (34 + g.uniform(-2, 4), -50 + g.uniform(-9, 9), 22), tuple(g.uniform(-40, 40, 3))), "img"))
    # Cucurbite et chapiteau
    pr = [(.01, 38), (27, 38), (33, 46), (35.5, 60), (33, 74), (24, 86), (15.5, 92), (14.5, 97), (19, 102), (22, 110), (19.5, 121), (12, 130), (6.5, 135), (5.6, 141)]
    tourne(o, pr, "cuivre", 12, (0, -50, 0), seed=7830, bosse=.9, pl=[(27, 38), (35.6, 58), (31, 77), (15, 93), (15.5, 98), (22, 110), (17, 125), (6, 137), (5.8, 142)], seg=48)
    for z, R, m in ((62, 36, "laiton"), (95, 15.6, "laiton"), (111, 22.4, "laiton")):
        cercle(o, R, z, 4.6, 1.8, m, 7834 + int(z), (0, -50), clous=0 if R < 30 else 14, n=48)
    q = place(lathe([(.01, 0), (7.6, 0), (8.2, 1.4), (6.8, 2.2), (6.4, 1.2), (.01, 1.2)], 20, M["laiton"]), (35.2, -50, 72), (0, 78, 0))      # cadran
    o += [mode(q, "img"), mode(place(lathe([(.01, 0), (6.2, 0)], 16, M["papier"], cap=False), (37, -50, 72.4), (0, 78, 0)), "img"), mode(tube([(37.4, -50, 72.4), (38.2, -46.5, 75.5)], [.6, .3], 5, M["vin"]), "img")]
    # Col de cygne
    K = echine([(0, -50, 138), (0, -47, 150), (0, -34, 155.5), (0, -10, 147), (0, 22, 126), (0, 38, 113), (0, 45, 101)], 40)
    o.append(mode(teinte(tube(K, np.linspace(5.6, 3.6, 40), 16, M["cuivre"]), .7), "img"))
    i = rdp(K, 1.2)
    o.append(mode(boyau(K[i], np.linspace(5.6, 3.6, 40)[i], 6, "cuivre"), "lo"))
    for k in (3, 17, 30):
        bride(R_ := [], K[k], K[k + 1] - K[k], 4.6, "laiton", 4, 6)
        o += mode(R_, "img")
    # Cuve de refroidissement et serpentin
    tonnelet(o, 27, 78, 7850, (0, 58, -2), n=14, ventre=1.05, creux=11, liquide="eauc", pans=11, mats_=("wood", "chene", "wood"))
    t = np.linspace(0, 2.3 * TAU, 90)
    K = np.stack([np.cos(t) * 17, 58 + np.sin(t) * 17, 86 - t * 1.35], 1)
    o.append(mode(teinte(tube(np.r_[[(0, 45, 101), (6, 50, 95)], K], [3.2] * 92, 12, M["cuivre"]), .7), "img"))
    o.append(mode(boyau(np.r_[[(0, 45, 101)], K[:40:5]], 3.4, 5, "cuivre"), "lo"))
    fil(o, echine([(26, 56, 17), (35, 53, 17), (38.5, 48, 15), (39, 45, 11)], 14), 2.0, "cuivre", 4)                     # sortie
    # Bonbonne lumineuse au pied
    tourne(o, [(.01, 0), (8.4, 0), (10.6, 5), (10, 12), (5, 18), (3, 21), (3.8, 24)], "eauv", 9, (38.5, 37, 0), seed=7860, bosse=0, t=.6)
    cercle(o, 10.9, 6, 2.6, 1.0, "laiton", 7861, (38.5, 37), 24)
    # Planche de travail entre les deux, fioles, mortier
    poutre(o, (-34, -2, 44), (34, 2, 44), 32, 5, 7864, "chene", (0, 1, 0))
    for x in (-28, 28):
        poutre(o, (x, 0, -8), (x, 0, 42), 8, 24, 7866 + x, "poutre", (1, 0, 0), sans=(0, 1))
    for j, (x, y, h, m, gn) in enumerate(((22, -7, 20, "vin", 0), (27, 7, 16, "eauv", 2), (12, 8, 22, "gaz", 1), (3, -8, 15, "soiev", 2))):
        o += mode(pose(fiole(h, 7870 + j, m, gn), (x, y, 46.5)), "img")
        o.append(mode(place(lathe([(.30 * h, 0), (.36 * h, h * .25), (.15 * h, h * .62), (.14 * h, h), (.01, h)], 6, M[m], smooth=False, cap=False), (x, y, 46.5)), "lo"))
    tourne(o, [(.01, 0), (6, 0), (9, 8), (7.6, 8.6), (5, 3), (.01, 3)], "moel", 7, (-14, 1, 46.5), seed=7880, bosse=.3)
    fil(o, [(-14, 1, 50), (-20, 5, 63)], [1.6, 2.4], "clair", 4)
    rendre(o, "Alambic", 2600, 1024, (98, 192, 160), dist=560, cible=(0, 0, 70), touche=2.4, maille=1.8, saillie=2.6)


def metier():
    """Metier a tisser : bati lie de cordes, ensouples, chaine tendue, etoffe a motifs a demi tissee, navette, bobines. 100 x 200 x 155."""
    debut()
    g = rng(7900)
    o = []
    for s in (-1, 1):
        rondin(o, (-34, s * 88, -8), (-26, s * 88, 155), 13, 12, 7901 + s, "chene", 7, 0, 8, pointe=.5)      # montants du fond
        rondin(o, (40, s * 88, -8), (36, s * 88, 74), 13, 12, 7904 + s, "chene", 7, cap=(False, True))       # montants devant
        poutre(o, (-44, s * 88, 20), (47, s * 88, 20), 9, 11, 7907 + s, "poutre", (0, 1, 0))
        poutre(o, (-27, s * 87, 128), (37, s * 87, 72), 8, 9, 7910 + s, "poutre", (0, 1, 0))
        lien(o, (-27, s * 88, 134), ZZ, 14.5, 14, 7912 + s, 4, 1.4, n=6, carre=3)
        lien(o, (37, s * 88, 62), ZZ, 14.5, 14, 7914 + s, 3, 1.4, n=6, carre=3)
    rondin(o, (-27, -98, 145), (-27, 98, 145), 13, 13, 7920, "poutre", 8, cap=(True, True))                 # ensouple du haut
    rondin(o, (38, -98, 72), (38, 98, 72), 13, 13, 7921, "poutre", 8, cap=(True, True))                     # ensouple du bas
    rondin(o, (-22, -90, 28), (-22, 90, 28), 9, 9, 7922, "wood", 6, cap=(False, False))
    # Nappe : de l'ensouple du haut (chaine nue) a celle du bas (etoffe)
    A, B = np.array((-21, 0, 149.5)), np.array((43, 0, 77.0))
    ligne = lambda k: A + (B - A) * k
    k0 = .42                                                 # limite du tissage
    n_ = np.cross((0, 1, 0), B - A)
    n_ /= np.linalg.norm(n_)
    n_ *= np.sign(n_[2])
    f = lambda u, v: tuple((A[i] + (B[i] - A[i]) * (k0 + (1 - k0) * v) + n_[i] * (.5 - 1.6 * np.sin(v * math.pi) + .5 * np.sin(v * 160)) + ((u - .5) * 146 if i == 1 else 0)) + 0 * u for i in range(3))

    def motif(u, v):
        y, w = (u - .5) * 146, v * 56
        k = np.full(u.shape, 1)
        k = np.where(np.abs(y) > 62, 0, k)
        k = np.where((np.abs(np.abs(y) - 60) < 2), 2, k)
        d = np.abs(np.mod(y, 36) - 18) + np.abs(np.mod(w, 30) - 15) * 1.15
        k = np.where((d < 14) & (np.abs(y) < 56), 2, k)
        k = np.where((d < 11) & (np.abs(y) < 56), 0, k)
        k = np.where((d < 6) & (np.abs(y) < 56), 3, k)
        k = np.where((w < 3.4), 3, k)
        return k
    drap(o, f, ("vin", "petro", "ocre", "laine"), 170, 120, 2, 3, (.5, 0, 1), t=lambda u, v: .5 + .2 * np.sin(v * 330), k=motif)
    f2 = lambda u, v: (43.5 + 2 * np.sin(v * 3) + 3 * v, (u - .5) * 146, 77 - v * 44 + .6 * np.sin(u * 40))                # pan fini qui retombe devant
    drap(o, f2, ("vin", "petro", "ocre", "laine"), 170, 90, 2, 3, (1, 0, 0), t=lambda u, v: .5 + .2 * np.sin(v * 260), k=lambda u, v: motif(u, v * .8 + .2), dos=True)
    for i in range(50):
        y = -72 + i * 144 / 49
        o.append(mode(tube([(48, y, 33.5), (48.6, y + g.normal() * .6, 26 + g.normal())], [.9, .5], 5, M["laine"]), "img"))
    # Fils de chaine : chacun dans la texture, une nappe a claire-voie dans le leger (trois bandes)
    for i in range(64):
        y = -71 + i * 142 / 63
        p, q = ligne(0), ligne(k0 + .01)
        dz = 1.3 if i % 2 else -1.0
        o.append(mode(teinte(tube([(p[0], y, p[2]), ((p[0] + q[0]) / 2, y, (p[2] + q[2]) / 2 + dz), (q[0], y, q[2])], [.75] * 3, 5, M["etoc" if i % 16 == 8 else "soie"]), g.uniform(.4, .9)), "img"))
    p, q = ligne(0), ligne(k0)
    o.append(mode(mesh("chaine", [(p[0], -72, p[2]), (p[0], 72, p[2]), (q[0], 72, q[2]), (q[0], -72, q[2])], [(0, 3, 2, 1)], M["soie"], False), "lo"))
    r_ = ligne(.2)
    q = mesh("fond", [(p[0] - n_[0] * 1.6, -73, p[2] - n_[2] * 1.6), (p[0] - n_[0] * 1.6, 73, p[2] - n_[2] * 1.6), (ligne(k0 + .02)[0] - n_[0] * 1.6, 73, ligne(k0 + .02)[2] - n_[2] * 1.6), (ligne(k0 + .02)[0] - n_[0] * 1.6, -73, ligne(k0 + .02)[2] - n_[2] * 1.6)], [(0, 3, 2, 1)], M["cuirs"], False)
    o.append(mode(teinte(q, .1), "img"))
    # Peigne et baguettes
    c = ligne(k0 - .05)
    poutre(o, (c[0], -84, c[2] + 4), (c[0], 84, c[2] + 4), 5, 9, 7930, "clair", (1, 0, 0), t=.6)
    c = ligne(.16)
    rondin(o, (c[0], -84, c[2] + 1), (c[0], 84, c[2] + 1), 4.4, 4.4, 7931, "clair", 5, cap=(True, True), rug=.4)
    # Navette posee sur l'etoffe
    c = ligne(.62)
    q = place(ico(3, M["clair"]), (c[0] + 1, 20, c[2] + 4), (0, 48, 14), (5, 15, 3.4))
    o += [mode(q, "img"), mode(place(ico(1, M["clair"]), (c[0] + 1, 20, c[2] + 4), (0, 48, 14), (5.2, 15.5, 3.6)), "lo")]
    o.append(mode(place(lathe([(2.4, -6), (3.4, 0), (2.4, 6)], 14, M["etoi"]), (c[0] + 2.4, 20, c[2] + 6.2), (90, 0, 14)), "img"))
    # Panier de pelotes et bobines au pied
    tourne(o, [(.01, 0), (15, 0), (18, 12), (16, 12.6), (14, 7), (.01, 7)], "paille", 9, (20, -50, 0), seed=7940, bosse=1.0)
    for i, (x, y, r, m) in enumerate(((14, -55, 8, "vin"), (25, -46, 8.4, "petro"), (17, -42, 7, "ocre"), (26, -57, 7, "laine"))):
        L = [ico(3, M[m])]
        setV(L[0], getV(L[0]) * r)
        for j in range(9):
            t = np.linspace(0, TAU, 25)
            R = rot(*g.uniform(0, 360, 3))
            L.append(tube((np.stack([np.cos(t), np.sin(t), 0 * t + g.uniform(-.4, .4)], 1) * r * 1.0) @ R.T, [.8] * 25, 5, M[m]))
        o += mode(pose(L, (x, y, 15)), "img")
        o.append(mode(place(ico(1, M[m]), (x, y, 15), s=r * 1.03), "lo"))
    for i, (x, y, m) in enumerate(((18, 40, "etoi"), (30, 54, "vin"), (12, 60, "petro"))):
        o += mode(pose(bobine(8, 20, 7950 + i, "chene", m, .78, 2.4, seg=24), (x, y, 0)), "img")
        o.append(mode(place(lathe([(8, 0), (8, 3), (6.2, 3), (6.2, 17), (8, 17), (8, 20), (.01, 20)], 8, M["chene"], smooth=False, cap=False), (x, y, 0)), "lo"))
    rendre(o, "Metier", 2500, 1024, (96, 198, 155), dist=540, cible=(0, 0, 72), touche=2.0, saillie=2.4)


def grandcoffre():
    """Grand coffre : deux vantaux de couvercle plat bardes de fer, quatre ferrures, deux serrures, poignees. 90 x 190 x 95."""
    debut()
    o = []
    for k in range(4):
        z = 10 + k * 15.6
        for s in (-1, 1):
            o.append(mode(madrier((s * 37, -88, z), (s * 37, 88, z), 6, 15, 8001 + k + 5 * s, ("wood", "chene", "wood", "chene")[k], t=(.5, .35, .7, .45)[k]), "img"))
            o.append(mode(madrier((-37, s * 87, z), (37, s * 87, z), 6, 15, 8011 + k + 5 * s, ("chene", "wood", "chene", "wood")[k], (0, 1, 0)), "img"))
    o.append(bx(-40, 40, -90, 90, 2, 64, "wood"))
    for s in (-1, 1):
        poutre(o, (s * 39.5, -94, 5), (s * 39.5, 94, 5), 10, 14, 8020 + s, "poutre")
        poutre(o, (-38, s * 90, 5), (38, s * 90, 5), 9, 14, 8022 + s, "poutre", (0, 1, 0))
        poutre(o, (s * 40, -93.5, 63), (s * 40, 93.5, 63), 9, 8, 8024 + s, "poutre")
        poutre(o, (-38, s * 90, 63), (38, s * 90, 63), 8, 8, 8026 + s, "poutre", (0, 1, 0))
        for y in (-1, 1):
            poutre(o, (s * 39.6, y * 90, 8), (s * 39.6, y * 90, 62), 9.5, 9.5, 8030 + s + 3 * y, "poutre", sans=(0, 1))
    # Couvercle a trois pans
    K = [(-43, 68), (-31, 88), (31, 88), (43, 68)]
    for i in range(3):
        a, b = np.array(K[i], float), np.array(K[i + 1], float)
        d = b - a
        L_ = np.linalg.norm(d)
        n_ = np.array((-d[1], d[0])) / L_
        m = (1, 4, 1)[i]
        for j in range(m):
            p = a + d * (j + .5) / m - n_ * 0 + n_ * 1.0
            o.append(mode(madrier((p[0], -92, p[1]), (p[0], 92, p[1]), L_ / m * .985, 5, 8040 + i * 5 + j, ("wood", "chene", "wood", "grise")[(i + j) % 4], (d[0], 0, d[1]), t=(.35, .7, .5, .6)[(i + 2 * j) % 4]), "img"))
    V = [(x * 1.02, y, z + 2.6 * (z > 80)) for y in (-93, 93) for x, z in K]
    o.append(mode(mesh("couvercle", V, [(i, i + 1, i + 5, i + 4) for i in range(3)] + [(3, 2, 1, 0), (4, 5, 6, 7)], M["wood"], False), "lo"))
    for q in o[-1:]:
        dehors(q, (0, 0, 72))
    for s in (-1, 1):
        o.append(mode(mesh("joue", [(x * .98, s * 91.6, z) for x, z in K], [(0, 1, 2, 3) if s < 0 else (3, 2, 1, 0)], M["chene"], False), "img"))
    # Ferrures
    for y in (-70, -24, 24, 70):
        P = np.array([(44.4, y, 13), (44.4, y, 40), (44.8, y, 67), (33, y, 91.6), (0, y, 92.0), (-33, y, 91.6), (-44.8, y, 67), (-44.4, y, 13)])
        S = np.concatenate([P[i] + (P[i + 1] - P[i]) * np.linspace(0, 1, 6, endpoint=False)[:, None] for i in range(len(P) - 1)] + [P[-1:]])
        o.append(mode(latte(S, 10, 2.8, 8060 + y, "fer", (0, 1, 0), usure=.5), "img"))
        K1 = [(46, 12), (46, 67), (33.6, 93.4), (-33.6, 93.4), (-46, 67), (-46, 12)]
        K2 = [(41, 12), (41, 65), (31, 89), (-31, 89), (-41, 65), (-41, 12)]
        m = 6
        V = [(x, y + w, z) for w in (-5, 5) for x, z in K1] + [(x, y + w, z) for w in (-5, 5) for x, z in K2]
        F = [(i, i + m, i + m + 1, i + 1) for i in range(m - 1)] + [(i, i + 1, i + 1 + 2 * m, i + 2 * m) for i in range(m - 1)] + [(i + m, i + 3 * m, i + 1 + 3 * m, i + 1 + m) for i in range(m - 1)]
        o.append(mode(mesh("bande", V, F, M["fer"], False), "lo"))
        rivets(R := [], [(45.9, y, z) for z in (18, 34, 52)] + [(-24 + 16 * i, y, 93.5) for i in range(4)], [(1, 0, 0)] * 3 + [(0, 0, 1)] * 4, 2.1, "laiton")
        o += mode(R, "img")
    for y in (-47, 47):                                      # serrures
        o += [mode(place(taille(4.4, 24, 24, 8070 + y, M["laiton"], 9, 2, 0, .1), (45, y, 42)), "img"), bx(42, 47.2, y - 12, y + 12, 42, 66, "laiton", "bx")]
        o += [mode(place(taille(5, 11, 19, 8071 + y, M["fer"], 7, 1.6, 0, .1), (46, y, 58)), "img"), bx(43, 48.5, y - 5.5, y + 5.5, 58, 77, "fer", "x")]
        o += [mode(place(lathe([(.01, 0), (2.8, 0), (2.8, 1), (.01, 1)], 10, M["void"]), (47, y, 51), (0, 90, 0)), "img")]
    # Marque de la maison : une aiguille et son fil clous sur le devant
    decoupe(M_ := [], [(-.6, -20), (1.8, 6), (3.2, 14), (0, 20), (-3.2, 14), (-1.8, 6)], 1.4, "laiton", lo=False)
    o += mode(pose(M_, (43.8, 0, 37), (90, 0, 90)), "img")
    P = echine([(44.6, 0, 51), (45.0, 9, 45), (45.4, 0, 36), (45.0, -9, 28), (44.8, 0, 21), (44.8, 12, 19)], 30)
    o.append(mode(tube(P, [1.1] * 30, 6, M["vin"]), "img"))
    for s in (-1, 1):
        a = np.linspace(0, math.pi, 18)
        cable(o, np.stack([np.cos(a) * 14, s * (93.6 + 2.2 * np.sin(a)), 46 - 12 * np.sin(a)], 1), 2.6, 8080 + s, "chanvre", 3, 10, 4, .3)
    rendre(o, "GrandCoffre", 1100, 1024, (90, 190, 95), dist=430, cible=(0, 0, 44), touche=1.8, saillie=2.4)


def tonneau():
    """Tonneau : douelles, cercles de fer, bonde, robinet et gobelet, couvercle entrouvert. 70 x 70 x 100."""
    debut()
    o = []
    tonnelet(o, 29.5, 96, 8101, (0, 0, -1), n=15, ventre=1.16, pans=13)
    for i in range(3):                                       # couvercle pose de travers
        y = -13 + i * 13
        d = math.sqrt(27 ** 2 - y * y)
        poutre(o, (-d + 3, y, 97.6), (d + 2, y, 97.6), 12.6, 3.2, 8110 + i, ("wood", "grise", "wood")[i], (0, 1, 0))
    poutre(o, (2, -17, 100.2), (6, 17, 100.2), 6, 2.6, 8114, "poutre")
    fil(o, [(31, 0, 24), (40, 0, 24)], 2.4, "clair", 5)
    fil(o, [(37.6, 0, 24), (37.6, 0, 31)], 1.5, "clair", 4)
    rendre(o, "Tonneau", 800, 512, (70, 70, 100), dist=300, cible=(0, 0, 46), touche=1.8, cache=False)


def lampadaire():
    """Lampadaire : mat de bois taille, potence de fer courbe, lanterne d'or aux vitres piquees de fil. 45 x 45 x 230."""
    debut()
    o = []
    for i in range(7):
        a = i * TAU / 7
        s = (15, 12, 14, 13, 15, 12, 14)[i]
        o.append(mode(place(caillou(s, s, s * .95, 8201 + i, ("moel", "moels")[i % 2], 14, 3), (-8 + math.cos(a) * 11, math.sin(a) * 11, 1.5), (0, 0, math.degrees(a))), "fin"))
    rondin(o, (-8, 0, -8), (-9, 0, 214), 13, 13, 8210, "wood", 8, 0, 12, pointe=.4, fin=.22)
    lien(o, (-8.6, 0, 150), ZZ, 12, 12, 8211, 4, 1.4, n=7, carre=2.4)
    lien(o, (-8.2, 0, 40), ZZ, 13.6, 13.6, 8212, 4, 1.4, "cuirs", n=7, carre=2.4, noeud_=False)
    K = echine([(-8, 0, 176), (-4, 0, 200), (2, 0, 222), (9, 0, 228), (12, 0, 222), (12, 0, 216)], 34)          # potence
    fil(o, K, np.linspace(2.6, 1.5, 34), "fer", 5, .5)
    fil(o, echine([(-6, 0, 192), (2, 0, 196), (4, 0, 206), (-1, 0, 208), (-1, 0, 202)], 22), 1.2, "fer", 4, .6)
    # Lanterne
    c = (12, 0)
    tourne(o, [(1.2, 218), (3.2, 214), (4.5, 211), (12.6, 204), (13.4, 201), (10.6, 200.4)], "fer", 6, (12, 0, 0), seed=8220, bosse=.2, seg=6)
    tourne(o, [(.01, 172), (5, 172), (6, 168), (9.2, 174), (9.8, 177), (8.6, 178)], "fer", 6, (12, 0, 0), seed=8221, bosse=.2, seg=6)
    q = lathe([(8.2, 177), (9.6, 201)], 6, M["gaz"], smooth=False, cap=False)
    o += [mode(place(q, (12, 0, 0)), "img"), mode(place(lathe([(8.4, 177), (9.8, 201)], 6, M["gaz"], smooth=False, cap=False), (12, 0, 0)), "lo")]
    for i in range(6):
        a = i * TAU / 6
        o.append(mode(tube([(12 + math.cos(a) * 8.6, math.sin(a) * 8.6, 176), (12 + math.cos(a) * 10, math.sin(a) * 10, 202)], [1.1, 1.1], 6, M["fer"]), "img"))
        b = a + TAU / 12
        for z in (184, 192):                                 # points de fil noir sur la vitre
            p = np.array((12 + math.cos(b) * 8.2, math.sin(b) * 8.2, z))
            u = np.array((-math.sin(b), math.cos(b), 0))
            o.append(mode(tube([p - u * 2 - (0, 0, 1.6), p + u * 2 + (0, 0, 1.6)], [.45, .45], 5, M["fer"]), "img"))
    H_ = echine([(-9, 0, 205), (-15, 2, 196), (-15, 1, 176), (-18, 3, 160)], 20)                             # ruban noue
    V = lambda u, v: (np.interp(v, np.linspace(0, 1, 20), H_[:, 0]) - 1.5 * np.sin(v * 9), np.interp(v, np.linspace(0, 1, 20), H_[:, 1]) + (u - .5) * 7 * (1 + .3 * np.sin(v * 7)), np.interp(v, np.linspace(0, 1, 20), H_[:, 2]))
    drap(o, V, "vin", 10, 40, 2, 6, (-1, 0, .2), dos=True)
    rendre(o, "Lampadaire", 900, 512, (48, 34, 230), dist=520, cible=(0, 0, 112), touche=1.8, cache=False, saillie=2.2)


def brasero():
    """Brasero : vasque de fer nervuree sur trois pattes cambrees, braises, socle de pierre. 85 x 85 x 110."""
    debut()
    g = rng(8300)
    o = []
    for i in range(6):                                       # socle : six quartiers de pierre
        q = courbe(3, 41, i * 60 + .8, i * 60 + 59.2, -7, 9 + (i % 3) * 1.1, ("moel", "moels", "mid")[(i * 2) % 3], 8301 + i, 9, 3.2, .4, 1.4)
        o.append(mode(q, "peau"))
    for i in range(3):
        a = math.radians(120 * i + 30)
        c, s = math.cos(a), math.sin(a)
        K = echine([(c * 33, s * 33, 8), (c * 24, s * 24, 26), (c * 15, s * 15, 46), (c * 19, s * 19, 66), (c * 34, s * 34, 80), (c * 41.5, s * 41.5, 96), (c * 37, s * 37, 108)], 36)
        q = latte(K, 6.6, 5, 8310 + i, "fer", (-s, c, 0), usure=.5)
        o.append(mode(q, "img"))
        j = rdp(K, 1.4)
        o.append(mode(boyau(K[j], 3.5, 4, "fer"), "lo"))
        o.append(mode(place(taille(11, 11, 7, 8314 + i, M["fer"], 6, 2, .2, .1), (c * 33, s * 33, 7)), "img"))
    pr = [(.01, 60), (10, 61), (24, 68), (34, 79), (38, 90), (40.6, 92), (40.6, 95.6), (37, 96), (34, 89), (.01, 86)]
    tourne(o, pr, "fer", 12, seed=8320, bosse=.7, pl=[(.01, 60), (12, 61), (32, 76), (38, 89), (41, 92), (41, 96), (36.4, 96), (34.4, 90), (.01, 90)], seg=48)
    for i in range(12):                                      # nervures et clous
        a = i * TAU / 12
        K = np.array([(math.cos(a) * r, math.sin(a) * r, z) for r, z in ((11, 60.6), (24.4, 67.4), (34.6, 78.6), (38.8, 90))])
        o.append(mode(tube(echine(K, 12), [1.4] * 12, 6, M["rust"]), "img"))
    b = np.arange(18) * TAU / 18
    rivets(R := [], np.stack([np.cos(b) * 41, np.sin(b) * 41, 0 * b + 93.8], 1), np.stack([np.cos(b), np.sin(b), 0 * b], 1), 1.7, "laiton")
    o += mode(R, "img")
    cercle(o, 16.4, 46, 5, 2.2, "fer", 8330, clous=6)
    o.append(mode(lathe([(17, 43), (17.6, 48.6), (14, 48.6)], 9, M["fer"], smooth=False, cap=False), "lo"))
    lit_braises(o, 34, 89, 102, 8340, 64, (5, 11))
    for i in range(4):
        a = i * 1.9 + .3
        buche(o, (math.cos(a) * 27, math.sin(a) * 27, 98), (-math.cos(a) * 9, -math.sin(a) * 9, 106), 4, 8350 + i, .7, "root", 5)
    rendre(o, "Brasero", 1300, 512, (85, 85, 110), .5, dist=320, cible=(0, 0, 50), touche=1.8, cache=False)


def mangeoire():
    """Mangeoire : auge creusee dans un tronc, sur deux chevalets, foin et grain. 70 x 190 x 60."""
    debut()
    g = rng(8400)
    o = []
    for s in (-1, 1):                                        # chevalets
        poutre(o, (-30, s * 62, -8), (22, s * 62, 42), 9, 9, 8401 + s, "poutre", (0, 1, 0))
        poutre(o, (30, s * 62 + 9, -8), (-22, s * 62 + 9, 42), 9, 9, 8404 + s, "poutre", (0, 1, 0))
        lien(o, (0, s * 62 + 4.5, 21), YY, 16, 15, 8406 + s, 4, 1.4, n=6, carre=2.4, bas=True)
    for s in (-1, 1):                                        # flancs et fond
        poutre(o, (s * 23, -92, 37), (s * 29.5, 0, 38), 1, 1, 1) if False else None
        for j, (x, z, m) in enumerate(((21.2, 34.4, "poutre"), (26.4, 49.2, "wood"))):                       # deux planches par flanc, la haute rongee
            q = madrier((s * x, -93, z), (s * x, 93, z), 6.0, 15.4, 8410 + s + 4 * j, m, (1, 0, -s * .363), usure=1.5, casse=(.06, .06), t=(.3, .65)[j])
            if j:
                P = getV(q)
                P[:, 2] -= np.clip(fbm(np.stack([P[:, 1] / 13, 0 * P[:, 1] + s, 0 * P[:, 1]], 1), 3, 8411 + s) * 6, 0, 3.4) * (P[:, 2] > z + 3)
                setV(q, P)
            o.append(mode(q, "img"))
        V = [(s * x, y, z) for y in (-93, 93) for x, z in ((21.4, 27), (32.3, 57), (24.5, 57), (16, 30))]
        F = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (3, 2, 1, 0), (4, 5, 6, 7)]
        c = mesh("flanc", V, F if s < 0 else [f[::-1] for f in F], M["wood"], False)
        o.append(mode(c, "lo"))
        poutre(o, (-22, s * 86, 43), (22, s * 86, 43), 6, 25, 8414 + s, "chene", (0, 1, 0))                  # bouts
        o.append(mode(place(H.chaine((0, 0, 0), (0, 0, -1), 1), Z3) if False else tube([(0, 0, 0), (0, 0, .1)], [.1, .1], 4, M["fer"]), "img")) if False else None
        for y in (-48, 0, 48):
            o.append(mode(latte([(s * 22.6, y, 27), (s * 28.0, y, 42), (s * 32.8, y, 55.6), (s * 28.4, y, 58.8), (s * 24, y, 57.8)], 7, 1.8, 8420 + y + s, "fer", (0, 1, 0), usure=.5), "img"))
    poutre(o, (0, -90, 28), (0, 90, 28), 38, 6, 8416, "wood", sans=(0, 1))
    f = lambda u, v: ((u - .5) * 44, (v - .5) * 164, 48 + 6 * np.sin(u * math.pi) + 2.4 * np.sin(v * 9 + 1) + 1.6 * np.sin(v * 23 + u * 5) + 1.2 * np.sin(u * 17))
    q = drap(o, f, ("paille",), 40, 110, 4, 8, t=.35)
    for i in range(420):                                     # brins de foin
        x, y = g.uniform(-20, 20), g.uniform(-80, 80)
        z = float(f(np.array(x / 44 + .5), np.array(y / 164 + .5))[2]) + .6
        a, L_ = g.uniform(0, TAU), g.uniform(5, 11)
        d = np.array((math.cos(a) * L_, math.sin(a) * L_, g.uniform(-1, 3)))
        p = np.array((x, y, z))
        o.append(mode(teinte(tube([p - d / 2, p + (0, 0, 1.4), p + d / 2], [.55, .7, .4], 4, M["paille"]), g.uniform(.2, 1)), "img"))
    for i in range(11):                                      # pommes et racines, en volume
        s = g.uniform(8, 11)
        x, y = g.uniform(-14, 14), 42 + (i - 5) * 6.4 + g.normal() * 3
        z = float(f(np.array(x / 44 + .5), np.array(y / 164 + .5))[2])
        o.append(mode(place(caillou(s, s, s * .9, 8440 + i, ("vin", "ocre", "feuil", "vin")[i % 4], 14, 2), (x, y, z - s * .12)), "fin"))
    rendre(o, "Mangeoire", 620, 1024, (68, 190, 60), dist=420, cible=(0, 0, 28), touche=1.8, saillie=2.6, cache=False)


def nid():
    """Nid de ponte : couronne de branches tressees et de rubans, paille, trois oeufs. 80 x 80 x 30."""
    debut()
    g = rng(8500)
    o = []
    for i in range(190):                                     # brindilles entrelacees
        a0, L_ = g.uniform(0, TAU), g.uniform(.6, 1.3)
        t = np.linspace(0, 1, 12)
        a = a0 + t * L_ * g.choice((-1, 1))
        z0 = g.uniform(0, 25)
        r0 = np.interp(z0, [0, 9, 20, 25], [37.5, 37.4, 34.5, 30]) + g.uniform(-3.4, .6)
        rr = r0 + 2.6 * np.sin(t * math.pi * g.integers(1, 4) + g.uniform(0, 3)) + 5 * np.maximum(t - .8, 0)
        zz = z0 * (1 - .15 * ((r0 - 31) / 5) ** 2) + 2.6 * np.sin(t * math.pi * 2 + g.uniform(0, 6)) + 3 * np.maximum(t - .8, 0) * 4
        s = g.uniform(.8, 1.9)
        o.append(mode(teinte(tube(np.stack([np.cos(a) * rr, np.sin(a) * rr, np.maximum(zz, .5)], 1), s * np.interp(t, [0, .1, .8, 1], [.6, 1, .9, .4]), 6, M[("root", "wood", "grise", "poutre")[i % 4]]), g.uniform(.1, .9)), "img"))
    t = np.linspace(0, TAU * 1.4, 90)                        # ruban vole et fil d'etoilite
    o.append(mode(latte(np.stack([np.cos(t) * (34 + 2 * np.sin(t * 7)), np.sin(t) * (34 + 2 * np.sin(t * 7)), 14 + 5 * np.sin(t * 3.4)], 1), 5, 1.0, 8510, "vin", (0, 0, 1), usure=0), "img"))
    o.append(mode(tube(np.stack([np.cos(t + 1) * (32 + 3 * np.sin(t * 5)), np.sin(t + 1) * (32 + 3 * np.sin(t * 5)), 22 + 3 * np.sin(t * 4)], 1), [.5] * 90, 5, M["etoc"]), "img"))
    pr = [(39.5, -6), (39, 9), (35, 24), (28, 27.5), (22, 19), (13, 9.5), (.01, 7.5)]
    o += [mode(teinte(lathe([(34, -6), (33.6, 9), (30, 20), (26.5, 22)], 40, M["poutre"], cap=False), .1), "img"), mode(teinte(lathe([(28, 22), (22, 16.4), (13, 8), (.01, 6)], 40, M["paille"], cap=False), .12), "img"), mode(lathe(pr, 14, M["root"], smooth=False, cap=False), "lo")]
    for i in range(260):
        a, r = g.uniform(0, TAU), 27 * math.sqrt(g.uniform(0, 1))
        z = np.interp(r, [0, 13, 22, 28], [7, 9, 18, 25]) + .5
        b, L_ = g.uniform(0, TAU), g.uniform(4, 9)
        p = np.array((math.cos(a) * r, math.sin(a) * r, z))
        d = np.array((math.cos(b) * L_, math.sin(b) * L_, 0)) / 2
        o.append(mode(teinte(tube([p - d, p + (0, 0, .8), p + d], [.5, .7, .4], 4, M["paille"]), g.uniform(.2, 1)), "img"))
    for i, (x, y, a, b, m) in enumerate(((5, -7, 20, 10, "laine"), (-7, 4, -30, 60, "laine"), (8, 9, 10, 110, "ocre"))):
        q = ico(4, M[m])
        P = getV(q)
        P[:, :2] *= (1 - .16 * P[:, 2:])
        P = P * (7.4, 7.4, 9.6)
        setV(q, P)
        set_col(q, "tint", (.45 + .5 * (fbm(P / 2.2, 3, 8520 + i) > .28)).astype(np.float32))
        o.append(mode(place(q, (x, y, 14), (60, a, b)), "img"))
        o.append(mode(place(lathe([(.01, -9.6), (5.6, -6), (7.6, 0), (5.2, 6.4), (.01, 9.6)], 8, M[m], smooth=False), (x, y, 14), (60, a, b)), "lo"))
    rendre(o, "Nid", 600, 512, None, dist=230, cible=(0, 0, 10), el=42, touche=1.6, saillie=4.0, cache=False)


def puits():
    """Puits : margelle de grosses pierres, deux poteaux, treuil et corde, petit toit de bardeaux perce, seau. 190 x 190 x 210."""
    debut()
    g = rng(8600)
    o = []
    for z0, z1, R, k, n in ((-7, 24, 88, 0, 13), (24, 48, 84, .5, 13)):
        for i in range(n):
            a = (i + k) * 360 / n
            q = bloc(30, TAU * R / n - .5, z1 - z0 - .4, 8601 + i + int(k * 60), ("moels", "moel", "moel", "mid")[(i * 3 + int(k * 2)) % 4], 10, 3.4, 1.3)
            o.append(mode(place(q, (math.cos(math.radians(a)) * (R - 15), math.sin(math.radians(a)) * (R - 15), z0), (0, 0, a)), "peau"))
    n = 10
    for i in range(n):                                       # margelle
        a = (i + .3) * 360 / n
        R = 91
        q = taille(37, TAU * (R - 14) / n - .8, 13, 8640 + i, M[("moel", "moel", "moels")[i % 3]], 12, 3, 1.3, .5)
        o.append(mode(place(q, (math.cos(math.radians(a)) * (R - 18), math.sin(math.radians(a)) * (R - 18), 47.5), (g.normal() * 1.4, g.normal() * 1.4, a)), "peau"))
    o += [mode(lathe([(57, 20), (.01, 20)], 32, M["moels"], cap=False), "masse"), mode(teinte(lathe([(58, 27), (.01, 27)], 40, M["eauc"], cap=False), .35), "img")]
    for r in (18, 34, 47):                                   # ondes
        a = np.linspace(0, TAU, 60)
        o.append(mode(teinte(tube(np.stack([np.cos(a) * r + 6, np.sin(a) * r - 4, 0 * a + 26.8], 1), [.9] * 60, 5, M["eauc"]), 1), "img"))
    # Poteaux, faitage, treuil
    for s in (-1, 1):
        rondin(o, (0, s * 74, 40), (0, s * 72, 196), 15, 15, 8660 + s, "poutre", 8, cap=(False, False))
        lien(o, (0, s * 73.6, 70), ZZ, 15.6, 15.6, 8662 + s, 4, 1.6, n=7, carre=2.6)
        for e in (-1, 1):
            poutre(o, (e * 4, s * 72, 158), (e * 50, s * 72, 158 - 4), 8, 9, 8664 + s + 3 * e, "wood", (0, 1, 0))
            poutre(o, (e * 5, s * 73, 122), (e * 34, s * 73, 154), 7, 7, 8670 + s + 3 * e, "poutre", (0, 1, 0))
    rondin(o, (0, -90, 112), (0, 88, 112), 15, 15, 8680, "wood", 8, cap=(True, True))
    t = np.linspace(0, 7 * TAU, 160)
    cable(o, np.stack([np.cos(t) * 9.4, -13 + t * .62, 112 + np.sin(t) * 9.4], 1), 1.8, 8681, "chanvre", 2, 9, 4, leger=False)
    o.append(mode(aligne(lathe([(9, 0), (11, 1.5), (11, 28), (9, 29.5)], 8, M["chanvre"], smooth=False, cap=False), (0, -14, 112), (0, 15, 112)), "lo"))
    fil(o, [(10.6, 2, 112), (10.6, 2, 84)], 1.6, "chanvre", 4)
    seau(o, (10.6, 2, 52), (0, 0, 20), 1.35, 8684, "eauc")
    fil(o, echine([(0, -90, 112), (0, -93, 113), (3, -93.6, 126), (4, -90, 130), (4, -84, 131)], 14), 2.2, "fer", 5)                         # manivelle
    # Toit : deux versants de bardeaux, quelques-uns manquent
    for e in (-1, 1):
        A_ = np.array((e * 58.0, 0, 150.0))
        B_ = np.array((e * 2.0, 0, 205.0))
        d = (B_ - A_) / np.linalg.norm(B_ - A_)
        Lp = np.linalg.norm(B_ - A_)
        N1 = np.cross(YY, d) * (1 if e > 0 else -1)
        N1 = N1 * np.sign(N1[2])
        C, U_, V_, W, Hh = [], [], [], [], []
        nr = 6
        for i in range(nr):
            y = -90 + (6 if i % 2 else 0)
            while y < 88:
                w = g.uniform(13, 21)
                w = min(w, 91 - y)
                if w > 5 and not (e > 0 and i == 2 and 20 < y < 40) and not (e > 0 and i == 3 and 24 < y < 36):
                    c = A_ + d * Lp * (i + .55) / nr + N1 * (2.6 + g.normal() * .4) + YY * (y + w / 2)
                    C.append(c + d * g.normal() * 1.0), U_.append(YY), V_.append(d - N1 * .10), W.append(w - 1.0), Hh.append(Lp / nr * 1.42)
                y += w
        if e > 0:
            U_ = [-u for u in U_] if np.cross(YY, d) @ N1 < 0 else U_
        else:
            U_ = [-u for u in U_] if np.cross(YY, d) @ N1 < 0 else U_
        o.append(mode(ecailles(C, U_, V_, W, Hh, 3.0, 8690 + e, "toit", jeu=.03, ch=.3, dev=.03), "img"))
        for y in (-80, -40, 0, 40, 80):
            o.append(mode(madrier(A_ + YY * y - d * 1, B_ + YY * y, 6, 5, 8700 + y + e, "poutre", (0, 1, 0)), "img"))
        q = [A_ - d * 3 + N1 * 4.4, B_ + N1 * 4.4, B_ - N1 * 1.5, A_ - d * 3 - N1 * 1.5]
        V = [tuple(p + YY * y) for y in (-91, 91) for p in q]
        F = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (3, 2, 1, 0), (4, 5, 6, 7)]
        c = mesh("versant", V, F, M["toit"], False)
        if float(np.array(c.data.polygons[0].normal) @ N1) < 0:
            c.data.flip_normals()
        o.append(mode(c, "lo"))
        q = mesh("dessous", [tuple(A_ + YY * -90 + N1 * .4), tuple(A_ + YY * 90 + N1 * .4), tuple(B_ + YY * 90 + N1 * .4), tuple(B_ - YY * 90 + N1 * .4)], [(0, 1, 2, 3)], M["poutre"], False)
        o.append(mode(q, "img"))
        r2 = copy(q)
        r2.data.flip_normals()
        o.append(mode(place(r2, tuple(-N1 * .6)), "img"))
    rondin(o, (0, -94, 206), (0, 94, 206), 10, 9, 8720, "poutre", 7, cap=(True, True))
    rendre(o, "Puits", 2600, 1024, (190, 190, 210), .62, dist=640, cible=(0, 0, 88), touche=2.6, maille=2.6, saillie=3.6)


def epouvantail():
    """Epouvantail : croix de bois, manteau de sacs et de cuir en loques, crane de bete a cornes de branches sous un capuchon, corbeau. 62 x 100 x 190."""
    debut()
    g = rng(8800)
    o = []
    rondin(o, (-4, 0, -8), (-4, 0, 158), 9, 9, 8801, "wood", 7, cap=(False, False))
    rondin(o, (-3, -49, 125), (-3, 49, 131), 7, 7, 8802, "grise", 6, cap=(True, True))

    def f(u, v):                                             # manteau : cone ouvert devant, bas en lanieres
        a = (u - .5) * TAU * .95
        r = np.interp(v, [0, .12, .35, .7, 1], [8, 17, 16.5, 22, 30]) + (1.6 + 3.2 * v) * np.sin(a * 6 + v * 2) * np.clip(v * 2, 0, 1) + 2.4 * v * np.sin(a * 3 + 1)
        z = 138 - v * 92 - v ** 5 * (16 * np.abs(np.sin(a * 3.5 + .7)) ** 1.6 + 6 * np.sin(a * 2) - 6)
        return np.cos(a + math.pi) * r * .84 - 3, np.sin(a + math.pi) * r * 1.05, z
    pc = rng(8806).integers(0, 4, (9, 6))
    crasse = lambda u, v: fbm(np.stack([u * 7, v * 6, 0 * u + 4], -1).reshape(-1, 3), 4, 8807).reshape(u.shape)
    drap(o, f, ("toile", "cuirs", "toile", "petro"), 140, 100, 15, 6, (0, 0, 1), k=lambda u, v: np.where((np.abs(np.mod(u * 9, 1) - .5) > .47) | (np.abs(np.mod(v * 6, 1) - .5) > .46), 1, pc[np.minimum((u * 9).astype(int), 8), np.minimum((v * 6).astype(int), 5)]), t=lambda u, v: .55 - .45 * v + .7 * crasse(u, v) + .12 * np.sin(np.floor(u * 9) * 2 + np.floor(v * 6)))
    for q in o[-2:]:
        dehors(q, (-3, 0, 90))
    for q in list(o[-2:]):
        d = copy(q)
        setV(d, getV(d) - getN(d) * 1.0)
        d.data.flip_normals()
        o.append(mode(d, q["m"]))
    for s in (-1, 1):                                        # manches vides
        fm = lambda u, v: (-3 + np.cos(u * TAU) * np.interp(v, [0, .5, 1], [9.5, 7.6, 12]), s * (6 + v * (34 + 4 * np.sin(u * 23))), 128 + s * 1.6 * v + np.sin(u * TAU) * np.interp(v, [0, .5, 1], [10, 7.6, 11]) - 11 * v * (np.sin(u * TAU) < 0) + 1.0 * np.sin(v * 19 + u * 6))
        drap(o, fm, "toile", 60, 34, 8, 4, (0, 0, 1), t=lambda u, v: .45 - .3 * v + .5 * crasse(u, v))
        for q in o[-2:]:
            dehors(q, (-3, s * 25, 126))
        for q in list(o[-2:]):                               # doublure, vue par le bout de la manche
            d = copy(q)
            setV(d, getV(d) - getN(d) * 1.0)
            d.data.flip_normals()
            o.append(mode(d, q["m"]))
        o.append(mode(place(lathe([(9, 0), (.01, .4)], 16, M["void"], cap=False), (-3, s * 39, 126), (-90 * s, 0, 0)), "img"))
        for i in range(34):                                  # brindilles en guise de doigts
            a = g.uniform(0, TAU)
            p = np.array((-3 + math.cos(a) * 4, s * 37, 128 + math.sin(a) * 4))
            o.append(mode(teinte(tube([p, p + (math.cos(a) * 3, s * 5, math.sin(a) * 2), p + (math.cos(a) * 6 + g.normal(), s * g.uniform(8, 12), math.sin(a) * 3 - 4)], [1.1, .9, .3], 4, M["paille" if i % 3 else "root"]), g.uniform(.1, .8)), "img"))
        o.append(mode(place(lathe([(6, 0), (5.4, 6), (1.5, 11)], 6, M["paille"], smooth=False), (-3, s * 38, 127), (-90 * s, 0, 0)), "lo"))
    P = np.array([f(np.array(u), np.array(.42)) for u in np.linspace(.02, .98, 40)]).reshape(-1, 3)
    KV.corde(R := [], P * (1.05, 1.05, 1), 1.7, 1, "chanvre")
    for u in (.30, .44, .60, .71):                           # os et bobines pendus a la ceinture
        p = np.array([float(q) for q in f(np.array(u), np.array(.44))]) * (1.12, 1.12, 1)
        R.append(tube([p, p - (0, 0, 7)], [.5, .5], 5, M["chanvre"]))
        R.append(tube([p - (0, 0, 6), p - (0, 0, 8), p - (0, 0, 13), p - (0, 0, 16), p - (0, 0, 17)], [1.4, 1.9, 1.1, 1.9, 1.3], 7, M["os"]))
    o += mode(R, "img")
    # Capuchon de sac, puis crane de bete au regard vide
    def h(u, v):
        a = (u - .5) * TAU * .74 + math.pi
        r = np.interp(v, [0, .25, .6, 1], [1.5, 12, 14.5, 20]) + 1.0 * np.sin(a * 7 + v * 5) * v
        return np.cos(a) * r - 3 - 5 * (1 - v), np.sin(a) * r * 1.02, np.interp(v, [0, .25, .6, 1], [175, 170, 152, 130]) - 3 * np.abs(np.sin(a * 4)) * v ** 3
    drap(o, h, "cuirs", 80, 40, 10, 5, (0, 0, 1), t=lambda u, v: .5 + .4 * crasse(u, v))
    for q in o[-2:]:
        dehors(q, (-3, 0, 148))
    for q in list(o[-2:]):
        d = copy(q)
        setV(d, getV(d) - getN(d) * 1.0)
        d.data.flip_normals()
        o.append(mode(d, q["m"]))
    q = mode(H.crane((3, 0, 158), 1.0, (-16, 0, 90), True, 11), "fin")
    q["poids"] = 2.4
    o.append(q)
    for s in (-1, 1):
        o.append(mode(place(ico(2, M["void"]), (10, s * 6.2, 159), s=(2.6, 2.4, 2.4)), "img"))
        K = echine([(0, s * 6, 163), (-4, s * 15, 170), (-6, s * 23, 178), (-3, s * 28, 189)], 20)          # cornes de branches
        o.append(mode(KV.racine(K, np.linspace(2.4, .7, 20), 8820 + s, "root"), "fin"))
        fil(o, echine([(-5, s * 19, 174), (3, s * 22, 179), (7, s * 21, 186)], 8), np.linspace(1.5, .4, 8), "root", 4, .5)
        fil(o, echine([(-4, s * 26, 182), (-9, s * 32, 184), (-10, s * 37, 189)], 8), np.linspace(1.3, .4, 8), "root", 4, .5)
        o.append(mode(tube(echine([(-5, s * 20, 175), (-4, s * 20.6, 166), (-3, s * 19.6, 160)], 7), [.5] * 7, 5, M["vin"]), "img"))
    # Corbeau sur le bras
    v = Vol((-14, -20, -10), (14, 18, 14), .6)
    v.add(ell((0, 0, 0), (4.6, 8.4, 5.2)))
    v.add(ell((0, -8, 5.4), (3.7, 4.2, 3.8)), 2.5)
    v.add(limb([(0, 6, -.5), (0, 15, -3)], [3.4, 1.6], flat=((0, 0, 1), .45)), 2)
    o.append(mode(place(sculpte(v, v.D, "charbon", 8850, 2600, .5, 4, .6), (-2, 34, 139.6)), "fin"))
    o.append(mode(aligne(lathe([(1.7, 0), (.1, 7)], 8, M["fer"]), (-2, 23, 145), (-2, 16, 143.6)), "fin"))
    for i, a in enumerate((10, 85, 160, 235, 310)):          # motte au pied
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        z = (20, 16, 22, 17, 19)[i]
        o.append(mode(place(caillou(z, z, z * .8, 8860 + i, ("terre", "moels")[i % 2], 14, 3), (-4 + c * 12, s * 12, 0)), "fin"))
    rendre(o, "Epouvantail", 1780, 1024, None, dist=430, cible=(0, 0, 92), touche=2.0, cache=False, saillie=2.4)


def pics():
    """Chevaux de frise bas : deux troncs lies, pieux croises qui pointent des deux cotes le long de X. On marche dessus. 96 x 96 x 45."""
    debut()
    g = rng(8900)
    o = []
    k = 0
    for i, x in enumerate((-23, 23)):
        rondin(o, (x, -47, 9), (x, 47, 9 + g.normal()), 12, 12, 8901 + i, "poutre", 7, cap=(True, True), x=(1, 0, 0))
        for j in range(6):
            y = -39 + j * 15.6 + g.normal() * 1.2
            e = 1 if (i + j) % 2 else -1                     # une fois vers +X, une fois vers -X
            h = g.uniform(37, 45)
            a, b = (x - e * 13, y, -7), (x + e * (23 + g.normal() * 1.5), y + g.normal() * 3.4, h)
            rondin(o, a, b, 7.6, 7.6, 8910 + k, ("wood", "grise", "wood")[k % 3], 6, 0, 24, pointe=.05, cap=(False, False), coeur="clair", t=g.uniform(.3, .8))
            if k % 4 == 1:                                   # vieux sang sur quelques pointes
                a_, b_ = np.array(a, float), np.array(b, float)
                o.append(mode(teinte(tube([b_ - (b_ - a_) * .22, b_ - (b_ - a_) * .10, b_ - (b_ - a_) * .01], [2.6, 1.7, .4], 7, M["vin"]), .05), "img"))
            lien(o, np.array((x, y, 9.0)), (e * .35, 1, 0), 14.4, 14.4, 8930 + k, 2, 1.2, n=5, carre=2.2, lo=False, noeud_=k % 3 == 0)
            k += 1
    rendre(o, "Pics", 700, 512, (96, 96, 45), dist=270, cible=(0, 0, 16), touche=1.8, cache=False, saillie=2.2)


def table():
    """Table : trois planches epaisses, pieds en X, chandelle, ecuelle, couteau plante. 90 x 180 x 78."""
    debut()
    o = []
    for i in range(3):
        x = -29 + i * 29
        poutre(o, (x, -89 + (i == 1) * 2, 58), (x, 89 - (i == 0) * 3, 58), 28.6, 7, 9001 + i, ("wood", "grise", "wood")[i], t=(.55, .5, .25)[i], usure=1.6, casse=(0, .10))
    for x, y, r in ((30, 18, 5.4), (24, 26, 5.2), (-30, 30, 5.6), (-14, -62, 11)):                           # ronds de gobelets, brulure
        a = np.linspace(0, TAU * .86, 30) + x
        o.append(mode(teinte(tube(np.stack([x + np.cos(a) * r, y + np.sin(a) * r, 0 * a + 61.5], 1), [.55] * 30, 5, M["poutre"]), .02), "img"))
    for s in (-1, 1):
        poutre(o, (-34, s * 60, -8), (30, s * 60, 54), 10, 10, 9010 + s, "poutre", (0, 1, 0), sans=(0, 1))
        poutre(o, (34, s * 60 + 10, -8), (-30, s * 60 + 10, 54), 10, 10, 9013 + s, "poutre", (0, 1, 0), sans=(0, 1))
        poutre(o, (-41, s * 70, 52), (41, s * 70, 52), 9, 6, 9016 + s, "poutre", (0, 1, 0))
    poutre(o, (0, -66, 24), (0, 70, 24), 7, 8, 9019, "wood")
    o += mode(H.bougie((-10, 6, 61.5), 3.4, 9, 9020), "img")
    o.append(mode(place(lathe([(5.8, 0), (3.4, 2.4), (3.5, 8.6), (.6, 10), (.01, 12.4)], 7, M["wax"], smooth=False, cap=False), (-10, 6, 61.5)), "lo"))
    tourne(o, [(.01, 0), (7, 0), (12.4, 6.4), (11.2, 7), (7, 3), (.01, 3)], "clair", 9, (14, -46, 61.4), seed=9022, bosse=.3)
    for i in range(6):
        o.append(mode(place(caillou(7, 6, 5, 9024 + i, ("vin", "ocre")[i % 2], 13, 2), (14 + math.cos(i * 1.1) * 4.6, -46 + math.sin(i * 1.1) * 4.6, 66.4)), "fin"))
    tourne(o, [(.01, 0), (4.4, 0), (5, 9.6), (4.2, 9.6), (3.8, 3), (.01, 3)], "laiton", 8, (22, 40, 61.4), seed=9030, bosse=.2)
    L = []                                                   # couteau plante dans le bois
    decoupe(L, [(-1.6, 0), (0, -5), (1.8, 1), (1.6, 12), (-1.8, 12)], .9, "argent", (0, 0, -.45), t=.8)
    rondin(L, (0, 12, 0), (0, 22, 0), 2.8, 2.8, 9032, "cuir", 5, x=(1, 0, 0), cap=(True, True), rug=.2, coeur="laiton")
    o += pose(L, (26, -6, 64), (78, 0, 34))
    o.append(mode(place(taille(17, 11, 6, 9034, M["ocre"], 9, 3, .4, 1.0), (-22, -34, 61.4), (0, 0, 24)), "img"))       # miche
    o.append(place(bxc(-8, 8, -5, 5, 0, 6, 1.8, "x", (1, 1), "ocre"), (-22, -34, 61.4), (0, 0, 24)))
    drap(o, lambda u, v: (-43 + u * 84 + 0 * v, 60 + (v - .5) * 26 + 1.6 * np.sin(u * 7), 62.4 + .5 * np.sin(u * 40) * np.sin(v * 9)), ("vin", "ocre"), 70, 24, 2, 2, k=lambda u, v: (np.abs(v - .5) > .36).astype(int))
    rendre(o, "Table", 530, 1024, (90, 180, 82), dist=390, cible=(0, 0, 36), touche=1.8, cache=False, saillie=2.4)


def chaise():
    """Tabouret : assise de chene fendue, trois pieds ecartes, coussin de cuir cloute. 45 x 45 x 48."""
    debut()
    o = []
    for i in range(3):
        a = math.radians(120 * i + 60)
        c, s = math.cos(a), math.sin(a)
        rondin(o, (c * 19, s * 19, -8), (c * 10, s * 10, 38), 6.6, 6.6, 9101 + i, "wood", 6, cap=(False, False))
        b = math.radians(120 * i + 180)
        poutre(o, (c * 15.6, s * 15.6, 13), (math.cos(b) * 15.6, math.sin(b) * 15.6, 13), 3, 3.4, 9105 + i, "poutre", (0, 0, 1))
    tourne(o, [(.01, 36), (19, 36), (21.4, 38), (21.6, 41), (20, 42.6), (.01, 42.6)], "chene", 11, seed=9110, bosse=.6)
    q = tourne(o, [(18.4, 42), (18.8, 44.6), (15.4, 47.2), (8, 47.9), (.01, 48)], "cuirs", 11, seed=9111, bosse=1.2, cap=False, t=.7)
    a = np.arange(20) * TAU / 20
    rivets(R := [], np.stack([np.cos(a) * 18.8, np.sin(a) * 18.8, 0 * a + 43.4], 1), np.stack([np.cos(a), np.sin(a), 0 * a + .4], 1), 1.0, "laiton")
    o += mode(R, "img")
    for i in range(5):                                       # accroc recousu
        p = np.array((-5 + i * 3.2, 3 + i * .8, 47.7))
        o.append(mode(tube([p + (-.8, -2, -.3), p + (0, 0, .6), p + (.8, 2, -.3)], [.45] * 3, 5, M["chanvre"]), "img"))
    rendre(o, "Chaise", 400, 512, (45, 45, 48), dist=170, cible=(0, 0, 21), touche=1.4, cache=False, saillie=2.0)


def etagere():
    """Etagere : deux montants, quatre planches, livres, bocaux, crane, rouleaux, corde. 50 x 95 x 170."""
    debut()
    g = rng(9200)
    o = []
    for s in (-1, 1):
        poutre(o, (0, s * 43.5, -8), (0, s * 43.5, 170), 40, 6, 9201 + s, "wood", (1, 0, 0), casse=(0, .08), t=.2, usure=1.5)
    for i in range(5):
        y = -34 + i * 17
        o.append(mode(madrier((-19, y, 0), (-19, y, 164), 16.6, 2.6, 9205 + i, ("poutre", "wood", "poutre")[i % 3], (0, 1, 0)), "img"))
    o.append(bx(-20.4, -17.6, -41, 41, 2, 163, "poutre", "b"))
    Z = (12, 52, 92, 132)
    for i, z in enumerate(Z):
        poutre(o, (2, -42, z), (2, 42, z), 42, 5, 9210 + i, "wood", (1, 0, 0), t=(.35, .6, .45, .6)[i], sans=(0, 1))

    def livres(y0, y1, z, seed):
        r, y = rng(seed), y0
        H_ = []
        while y < y1 - 3:
            w, h, d = r.uniform(4, 7.6), r.uniform(20, 29), r.uniform(20, 25)
            m = ("vin", "petro", "cuir", "bache", "ocre", "cuirs")[int(r.integers(6))]
            t_ = r.normal() * 2.2
            o.extend(mode([place(q, (6 - (25 - d) / 2, y + w / 2, z), (t_, 0, 0)) for q in (taille(d, w * .94, h, int(r.integers(1e5)), M[m], 6, 1.1, .2, .2), place(taille(d - 1.4, w * .6, h + .1, int(r.integers(1e5)), M["papier"], 5, .4, 0, 0), (0, 0, .5)))], "img"))
            for k in (.22, .78):
                o.append(mode(place(taille(1.2, w * .98, 1.6, 7, M["laiton"], 4, .3, 0, 0), (6 - (25 - d) / 2 + d / 2, y + w / 2, z + h * k)), "img"))
            H_.append(h)
            y += w
        o.append(bx(-6, 17.4, y0, y, z, z + float(np.mean(H_)), "vin", "bx"))
        return y
    livres(-38, 6, Z[1] + 2.5, 9221)
    livres(-8, 38, Z[2] + 2.5, 9222)
    for j, (y, z, h, m, gn) in enumerate(((16, Z[1] + 2.5, 22, "vitren", 0), (30, Z[1] + 2.5, 26, "vin", 1), (-31, Z[2] + 2.5, 20, "gaz", 2), (-18, Z[2] + 2.5, 25, "ocre", 1))):
        o += mode(pose(fiole(h, 9230 + j, m, gn), (8, y, z)), "img")
        o.append(mode(place(lathe([(.30 * h, 0), (.36 * h, h * .28), (.15 * h, h * .64), (.14 * h, h), (.01, h)], 6, M[m], smooth=False, cap=False), (8, y, z)), "lo"))
    for i, (y, z) in enumerate(((-30, 21), (-16, 21), (-23, 33))):                                          # rouleaux
        o += mode([place(q, (4, y, z), (0, 0, 90)) for q in rouleau(34, 6.4, 9240 + i, "papier")], "img")
        o.append(mode(aligne(lathe([(.01, 0), (6.4, 0), (6.4, 34), (.01, 34)], 7, M["papier"], smooth=False), (-13, y, z), (21, y, z)), "lo"))
    tourne(o, [(.01, 0), (10, 0), (14, 9), (12.6, 20), (8, 25), (9.6, 28), (7.4, 28), (.01, 24)], "cuite", 9, (4, 18, Z[0] + 2.5), seed=9250, bosse=.5)
    o.append(mode(H.crane((6, 24, Z[3] + 14.6), 1.05, (0, 0, 78), seed=3), "img"))                          # dessus : crane, corde, chandelle
    o.append(mode(place(lathe([(5, 0), (9, 5), (9.8, 14), (7, 22), (.01, 24)], 8, M["bone"], smooth=False, cap=False), (4.6, 24, Z[3] + 2.5)), "lo"))
    t = np.linspace(0, 4 * TAU, 120)
    cable(o, np.stack([3 + np.cos(t) * (10 - t * .08), -22 + np.sin(t) * (10 - t * .08), Z[3] + 4.6 + t * .32], 1), 2.0, 9260, "chanvre", 2, 10, 4, leger=False)
    o.append(mode(place(lathe([(12.4, 0), (12.6, 9), (6.6, 12), (5, 6)], 9, M["chanvre"], smooth=False, cap=False), (3, -22, Z[3] + 2.5)), "lo"))
    o += mode(H.bougie((8, 2, Z[3] + 2.5), 3, 16, 9262), "img")
    o.append(mode(place(lathe([(4.8, 0), (3.1, 3), (3.1, 15), (.01, 20)], 6, M["wax"], smooth=False, cap=False), (8, 2, Z[3] + 2.5)), "lo"))
    rendre(o, "Etagere", 1000, 1024, (46, 95, 170), dist=400, cible=(0, 0, 80), touche=2.0, cache=False, saillie=2.4)


def statue():
    """Statue brisee d'une couturiere : robe a plis casses, mantelet, visage sous le voile, un bras perdu, aiguille de bronze, fentes recousues. 80 x 80 x 210."""
    debut()
    g = rng(9300)
    o = []
    for z0, z1, w in ((-7, 13, 78), (13, 32, 64)):
        o.append(mode(place(bloc(w, w, z1 - z0, 9301 + z0, "moels" if z0 < 0 else "moel", 14, 4, 2.2), (0, 0, z0)), "peau"))
    v = Vol((-36, -40, 26), (40, 40, 214), .95)
    a = np.arctan2(v.Y, v.X)
    zk = [28, 33, 60, 95, 122, 140, 156, 166]
    prof = np.interp(v.Z, zk, [29, 29, 24.5, 18.5, 15, 18.5, 16, 7])
    # Plis francs : cretes vives, creux larges, qui s'ouvrent vers le bas
    m = a * 5.5 + .010 * v.Z + .5 * np.sin(a * 2 + v.Z * .03)
    pli = (4.6 * (1 - 2 * np.abs(np.mod(m / math.pi, 1) - .5) * 2) + 1.6 * np.sin(a * 3 + 1)) * np.clip((118 - v.Z) / 62, 0, 1.1)
    D = (np.sqrt((v.X * 1.10) ** 2 + (v.Y * .94) ** 2) - prof - pli) * .72
    v.D = np.broadcast_to(np.maximum(D, np.maximum(30 - v.Z, v.Z - 166)), v.n).astype(np.float32).copy()
    v.sub(limb([(30, -22, 32), (22, -8, 70), (16, 4, 112)], [3.2, 2.6, .6]), .8)                             # longue fente dans la robe
    # Mantelet a bord net
    man = np.maximum(np.sqrt((v.X * 1.12) ** 2 + (v.Y * .86) ** 2) - np.interp(v.Z, [112, 118, 140, 158, 166], [27, 26, 23.5, 17, 9]) - 1.6 * np.abs(np.sin(a * 7)) * np.clip((150 - v.Z) / 30, 0, 1), np.maximum(116 + 5 * np.cos(a * 2) - v.Z, v.Z - 168)) * .8
    v.D = np.minimum(v.D, np.broadcast_to(man, v.n).astype(np.float32))
    # Tete : visage, puis voile qui l'encadre
    v.add(ell((3, 0, 178), (8.4, 7.4, 10.8)), 2)
    vo = ell((-2.5, 0, 180), (14.6, 13.6, 17.4))
    F = np.maximum(v.full(vo), -v.full(ell((-1.5, 0, 178.6), (12.0, 10.8, 14.6))))
    F = np.maximum(F, -(v.full(box((13, 0, 173), (9, 8.6, 17), 7))))                                          # ouverture du voile
    F = np.maximum(F, 160 - np.broadcast_to(v.Z, v.n))
    v.D = np.minimum(v.D, F.astype(np.float32))
    v.add(limb([(-9, 0, 188), (-14, 0, 166), (-17, 0, 136), (-18, 0, 104)], [9, 12, 12, 7], flat=((1, 0, 0), .42)), 3)          # pan du voile dans le dos
    v.add(limb([(11.0, 0, 183), (12.6, 0, 177)], [.9, 1.8]), .8)                                              # nez
    for s in (-1, 1):
        v.sub(limb([(12.0, s * 2.0, 180.6), (10.2, s * 5.2, 180.0)], [1.2, .7]), .4)
    v.sub(limb([(11.6, -2.2, 172.0), (12.2, 0, 171.4), (11.6, 2.2, 172.0)], [.5, .7, .5]), .3)
    # Bras droit entier, bras gauche casse au coude
    v.add(limb([(0, -18, 150), (8, -25, 130), (22, -18, 120)], [8.4, 7.4, 5.0]), 2.5)
    v.add(limb([(9, -25, 128), (13, -25, 110), (12, -23, 94)], [7.6, 8.4, 2.0], flat=((.3, 1, 0), .6)), 2)
    for k in range(4):                                       # doigts autour de l'aiguille
        v.add(limb([(22, -18, 116 + k * 3.0), (29.5, -16, 116.6 + k * 3.0), (30, -11.4, 117 + k * 3.0)], [2.0, 1.7, 1.4]), .7)
    v.add(limb([(0, 18, 150), (6, 25, 134)], [8.4, 7.6]), 2.5)
    cas = (v.X - 8) * .5 + (v.Y - 28) * .45 - (v.Z - 131) * .74 + 1.4 * np.sin(v.X * .9) + 1.2 * np.sin(v.Y * 1.3 + v.Z * .4)
    v.D = np.where(np.broadcast_to((v.Y > 15) & (v.Z > 116) & (v.Z < 141), v.n), np.maximum(v.D, np.broadcast_to(cas, v.n)), v.D).astype(np.float32)
    v.sub(ell((-10, 11, 193), (7, 8, 6)), .6)                # eclat perdu en haut du voile
    q = sculpte(v, v.D, "haute", 9310, 60000, .7, 9, .45)
    P = getV(q)                                              # crasse au pied, tete lavee par la pluie
    set_col(q, "tint", np.clip(.15 + (P[:, 2] - 30) / 230 + .3 * fbm(P / 17, 3, 9311), 0, 1).astype(np.float32))
    o.append(mode(net(q, 24), "peau"))
    corps = Peau([q])
    # Avant-bras tombe sur le socle
    v = Vol((-14, -8, -8), (22, 10, 10), .8)
    v.add(limb([(-9, 0, 0), (4, 0, 0), (11, 1, 0)], [6, 5, 3.6]))
    for k in range(4):
        v.add(limb([(11, -3 + k * 2.1, 0), (17, -3.6 + k * 2.6, -1), (18, -3.6 + k * 2.7, -4)], [1.7, 1.4, 1.1]), .8)
    o.append(mode(place(sculpte(v, v.D, "haute", 9315, 3000, .5, 7, .5), (30, 25, 18.5), (0, 0, 64)), "fin"))
    # Aiguille de bronze, un fil mince en descend et recoud la robe
    L = lathe([(.05, 0), (1.6, 22), (2.5, 60), (3.4, 92), (2.6, 106), (.05, 112)], 10, M["laiton"])
    P = getV(L)
    P[:, 0] *= .7
    P[:, 1] *= 1 + .8 * np.exp(-((P[:, 2] - 97) / 8) ** 2)
    setV(L, P)
    o.append(mode(place(L, (28.4, -14.4, 60)), "fin"))
    o.append(mode(place(place(ico(2, M["void"]), s=(2.2, 1.5, 4.8)), (28.4, -14.4, 157)), "img"))
    fil(o, echine([(28.4, -14.4, 156), (33, -9, 146), (31, -4, 122), (29, 2, 100), (24, 5, 96)], 40), .75, "etoc", 3, .6)
    for t in np.linspace(.04, .96, 10):                      # points sur la fente
        c = np.array((np.interp(t, [0, .5, 1], [30, 22, 16]), np.interp(t, [0, .5, 1], [-22, -8, 4]), np.interp(t, [0, .5, 1], [34, 70, 110])))
        w = 5.4 - 2.2 * t
        p = [corps.pres((44, c[1] + e * w, c[2] + e * 1.6))[0] for e in (-1, 1)]
        o.append(mode(tube(echine([p[0] - (1, 0, 0), p[0] + (.8, 0, 0), (p[0] + p[1]) / 2 + (2, 0, 0), p[1] + (.8, 0, 0), p[1] - (1, 0, 0)], 12), [.95] * 12, 6, M["etoc"]), "img"))
    K = np.array([corps.pres((math.cos(b) * 40, math.sin(b) * 40, 121 + 5 * math.cos(b * 2)))[0] for b in np.linspace(0, TAU, 40, endpoint=False)])
    o.append(mode(tube(np.r_[K, K[:1]], [1.2] * 41, 6, M["laiton"]), "img"))                                  # galon du mantelet
    # Offrandes
    for i, (x, y, r_, h) in enumerate(((34, -6, 2.8, 9), (34, -30, 3.2, 13), (27, -34, 2.6, 7))):
        o += mode(H.bougie((x, y, 12), r_, h, 9330 + i), "img")
        o.append(mode(place(lathe([(r_ * 1.6, 0), (r_, 3), (r_, h), (.01, h + r_ * 2)], 6, M["wax"], smooth=False, cap=False), (x, y, 12)), "lo"))
    lierre(o, Peau([q for q in o if q.get("m") == "peau"]), (-10, -38, 4), (.3, 0, 1), 120, 9340, 11, .8, 1.4)
    lierre(o, Peau([q for q in o if q.get("m") == "peau"]), (-30, 30, 14), (.1, -.2, 1), 110, 9341, 11, .8, 1.4)
    for q in o:
        if "m" not in q:
            mode(q, "img")
    rendre(o, "Statue", 2400, 1024, (80, 80, 210), .82, dist=470, cible=(0, 0, 100), touche=2.0, maille=1.1, saillie=2.6)


def pot():
    """Grand pot de terre fendu puis recousu, col ebreche, touffe de lames sombres et de chardons secs. 45 x 45 x 70."""
    debut()
    g = rng(9400)
    o = []
    pr = [(.01, -6), (11, -6), (12, 0), (17.6, 12), (18.4, 22), (15, 31), (13.6, 34), (17.4, 37), (17.6, 40), (14.6, 40.4), (13, 36), (.01, 35)]
    q = tourne(o, pr, "cuite", 11, seed=9401, bosse=1.3, seg=64, t=.35)
    P = getV(q)
    set_col(q, "tint", np.clip(.45 + .7 * fbm(P / 9, 4, 9402) - .5 * sstep(14, -2, P[:, 2]), 0, 1).astype(np.float32))
    for a, R in ((2.2, 6.5), (-1.1, 4.6), (3.9, 4.0)):      # ebrechures du col
        KV.eclat(q, (math.cos(a) * 18.5, math.sin(a) * 18.5, 42), R, 9403)
    net(q, 30)
    o.append(mode(teinte(place(lathe([(14, 0), (.01, 1)], 20, M["terre"], cap=False), (0, 0, 36.4)), .3), "img"))
    a = np.linspace(0, TAU, 121)                             # chevrons incises
    for z, h in ((26, 3.0),):
        zz = z + h * (np.abs(np.mod(a * 13 / TAU, 1) * 2 - 1) - .5) * 2
        R = np.interp(zz, [12, 22, 31], [17.6, 18.4, 15]) + .25
        o.append(mode(teinte(tube(np.stack([np.cos(a) * R, np.sin(a) * R, zz], 1), [.75] * 121, 5, M["cuirs"]), .3), "img"))
    K = []
    for k in range(14):                                      # fissure recousue
        z = 5 + k * 2.4
        R = np.interp(z, [0, 12, 22, 31, 34, 37], [12, 17.6, 18.4, 15, 13.6, 17]) + .3
        b = .1 + .10 * math.sin(k * 2.3) + .02 * k
        K.append((math.cos(b) * R, math.sin(b) * R, z))
    o.append(mode(tube(K, [.6] * 14, 5, M["void"]), "img"))
    for i in range(1, 13, 2):
        p = np.array(K[i])
        o.append(mode(tube([p * (1.0, 1, 1) + (0, -2.6, .8), p * (1.05, 1.05, 1), p * (1.0, 1, 1) + (0, 2.6, -.8)], [.45, .6, .45], 5, M["etoc"]), "img"))
    for i in range(22):                                      # lames coriaces, bords decoupes
        a = i * 2.4
        h, d = np.interp(i, [0, 21], [68, 42]) + g.normal() * 2, np.interp(i, [0, 21], [5, 23])
        c, s = math.cos(a), math.sin(a)
        w = g.uniform(3.6, 5.0)
        tw = g.normal() * .4

        def f(u, v):
            L_ = w * np.interp(v, [0, .2, .55, 1], [.7, 1, .8, .02]) * (1 + .22 * np.sign(np.sin(v * 46)) * (np.abs(u - .5) > .35))
            y = (u - .5) * L_
            return c * (1.5 + d * v ** 1.4) - s * y, s * (1.5 + d * v ** 1.4) + c * y, 35 + (h - 35) * np.sin(v * (1.75 + .3 * (i > 9))) + 1.6 * np.abs(u - .5) * 2 + tw * y * v
        drap(o, f, "feuil", 9, 26, 2, 4, (0, 0, 1), t=lambda u, v: .50 + .45 * v ** 2 + .25 * (np.abs(u - .5) < .1), dos=.2)
    for i, (a, h, d) in enumerate(((.5, 68, 6), (2.7, 62, 11), (4.3, 58, 14), (5.4, 64, 9))):                 # chardons secs
        c, s = math.cos(a) * d, math.sin(a) * d
        fil(o, echine([(0, 0, 36), (c * .4, s * .4, 50), (c, s, h - 5)], 10), .7, "root", 3)
        L = [place(ico(2, M["poutre"]), s=(2.6, 2.6, 3.0))]
        for j in range(30):
            u = np.array((g.normal(), g.normal(), g.normal() + .5))
            u /= np.linalg.norm(u)
            L.append(tube([u * 2.4, u * (4.6 + 1.6 * (u[2] > .4))], [.45, .1], 4, M["laine" if u[2] > .4 else "root"]))
        o += mode(pose(L, (c, s, h - 4)), "img")
        o.append(mode(place(lathe([(1, -2.6), (3.6, 0), (3.6, 3), (.01, 4.6)], 6, M["root"], smooth=False, cap=False), (c, s, h - 4)), "lo"))
    rendre(o, "Pot", 800, 512, None, dist=230, cible=(0, 0, 32), touche=1.6, cache=False, saillie=2.4)


def banniere():
    """Banniere : hampe et traverse, etoffe vin a l'aiguille d'or, bas dechire, glands. 40 x 90 x 250 ; l'etoffe regarde +X."""
    debut()
    g = rng(9500)
    o = []
    for i in range(6):
        a = i * TAU / 6
        s = (14, 12, 15, 11, 14, 12)[i]
        o.append(mode(place(caillou(s, s, s * .95, 9501 + i, ("moel", "moels")[i % 2], 14, 3), (-6 + math.cos(a) * 10, math.sin(a) * 10, 1.5)), "fin"))
    rondin(o, (-6, 0, -8), (-6, 0, 236), 9, 9, 9510, "wood", 7, cap=(False, False), fin=.15)
    rondin(o, (1, -45, 218), (1, 45, 218), 6, 6, 9511, "poutre", 6, cap=(True, True))
    lien(o, (-3, 0, 218), (1, 0, 0), 12, 13, 9512, 3, 1.4, n=6, carre=2.4, x=(0, 1, 0))
    v = [(-2.6, 0), (0, -12), (2.6, 0), (0, 14)]
    q = lathe([(4.4, 0), (5, 3), (2.4, 6), (1.8, 8)], 12, M["laiton"])
    o += [mode(place(q, (-6, 0, 234)), "img"), mode(place(lathe([(4.6, 0), (5, 3), (1.8, 8)], 6, M["laiton"], smooth=False, cap=False), (-6, 0, 234)), "lo")]
    d = []
    decoupe(d, [(-.2, 14), (-4.2, 5), (-1.6, 0), (1.6, 0), (4.2, 5), (.2, 14)], 1.8, "laiton", (0, 0, -.9))
    o += pose(d, (-6, 0, 238), (90, 0, 90))
    n = 7

    def f(u, w):
        y = (u - .5) * 80
        lg = 138 + 16 * np.cos((u - .5) * TAU) * 0 + 14 * (1 - np.abs(u - .5) * 2) - 9 * np.abs(np.sin(u * 17 + 1)) * (w > .8) * (w - .8) * 5
        z = 215 - w * lg
        x = 4.2 + 2.6 * np.sin(u * 9 + 1.2 * np.sin(w * 3)) * (.25 + w) + 5 * w * np.sin(w * 2.6 + .4)
        return x, y * (1 - .05 * np.sin(w * math.pi)), z

    def k(u, w):
        y, z = (u - .5) * 80, w * 145
        b = np.abs(y) > 33
        q = np.where(b, 1, 0)
        q = np.where(np.abs(np.abs(y) - 33.5) < 1.5, 2, q)
        q = np.where((z < 12), 1, q)
        q = np.where(np.abs(z - 12.5) < 1.5, 2, q)
        zz = z - 72                                          # aiguille au centre, dans un cercle
        r = np.hypot(y, zz)
        q = np.where((np.abs(r - 25) < 1.8), 2, q)
        a = np.abs(y) - np.interp(zz, [-40, -33, -26, -10, 44], [0, 3.6, 4.4, 2.8, 0])
        oeil = np.hypot(y / 1.7, (zz + 29) / 4.6) < 1
        q = np.where((a < 0) & (np.abs(zz) < 45) & ~oeil, 2, q)
        s = np.abs(y - 14 * np.sin((zz + 29) / 11.0)) < 1.3   # fil
        q = np.where(s & (zz > -30) & (zz < 32) & (a > 1), 3, q)
        return q
    drap(o, f, ("vin", "petro", "ocre", "laine"), 150, 220, 7, 8, (1, 0, 0), t=lambda u, w: .5 + .22 * np.sin(u * 9 + 1.2 * np.sin(w * 3)), k=k, dos=True)
    for i in range(8):                                       # anneaux de corde
        y = -36 + i * 72 / 7
        a = np.linspace(0, TAU, 17)
        o.append(mode(tube(np.stack([1.4 + np.cos(a) * 4.4, y + 0 * a, 217.4 + np.sin(a) * 4.6], 1), [1.0] * 17, 6, M["chanvre"]), "img"))
    for s in (-1, 1):                                        # glands
        c = (1, s * 43.5)
        fil(o, [(1, c[1], 215), (1.4, c[1], 196)], .8, "chanvre", 3)
        tourne(o, [(.3, 197), (2.6, 194), (1.6, 191), (3.2, 180), (.01, 180)], "ocre", 6, (1.4, c[1], 0), seed=9540, bosse=.4)
    rendre(o, "Banniere", 900, 1024, (34, 90, 250), dist=560, cible=(0, 0, 124), touche=2.0, cache=False, saillie=2.2)


# ================================================================== Pieces maitresses
def baliste(o, c, seed, s=1.0, r=Z3, fer=False):
    """Grande arbalete sur pivot, tiree vers +X ; origine : haut du pivot. fer : version de guerre a double arc et cristal de visee."""
    L = []
    bois, arc = ("cuirs", "sider") if fer else ("chene", "wood")
    poutre(L, (-60, 0, 3), (58, 0, 5), 14, 12, seed, "poutre" if fer else "chene", (0, 1, 0), usure=.8)
    poutre(L, (-52, 0, 11), (56, 0, 12), 7, 4, seed + 1, "clair", (0, 1, 0), t=.4)
    for x in (-40, -8, 26, 50):
        o_ = latte([(x, -8, 5), (x, -8.4, -4), (x, 0, -5.4), (x, 8.4, -4), (x, 8, 5)], 5, 1.8, seed + 2 + x, "fer", (1, 0, 0), usure=.4)
        L.append(mode(o_, "img"))
        rivets(R := [], [(x, -9, 1), (x, 9, 1)], [(0, -1, 0), (0, 1, 0)], 1.4, "laiton")
        L += mode(R, "img")
    for k in range(2 if fer else 1):                         # arcs
        z = 5 + 13 * k
        for e in (-1, 1):
            K = echine([(48, e * 3, z), (53, e * 22, z + 1), (47, e * 48, z + 2), (30, e * 72, z + 2), (23, e * 82, z + 2), (28, e * 89, z + 2)], 30)
            K = K * (1, 1 - .14 * k, 1)
            L.append(mode(latte(K, 9.5, 5.4, seed + 10 + k + e, arc, ZZ, usure=.7, t=.55), "img"))
            m = K[:15] - np.array((5.0, 0, 0))
            L.append(mode(latte(m, 8.4, 4.6, seed + 14 + k + e, "fer" if fer else "poutre", ZZ, usure=.7), "img"))
            j = [0, 8, 16, 23, 26, 29]
            L.append(mode(boyau(K[j] - np.array((1.6, 0, 0)), [6.6, 6.4, 5.4, 4.4, 4.0, 3.2], 4, arc), "lo"))
            for q in (6, 13, 20):                            # ligatures
                a = np.linspace(0, TAU, 13)
                p = K[q]
                for w in (-1.6, 0, 1.6):
                    L.append(mode(tube(np.stack([p[0] - 2 + np.cos(a) * 6.2, p[1] + w + 0 * a, p[2] + np.sin(a) * 6.4], 1), [.95] * 13, 5, M["laiton" if fer else "chanvre"]), "img"))
            fil(L, [K[27], (-14, 0, 15 + 7 * k)], .9, "etoc" if fer else "chanvre", 3)
    # Trait
    z = 17
    fil(L, [(-16, 0, z), (70, 0, z)], 2.2, "clair", 5)
    d = []
    decoupe(d, [(0, -5.6), (3, -4.4), (20, 0), (3, 4.4), (0, 5.6), (-3, 0)], 2.4, "etoc" if fer else "argent", (0, 0, -1.2), S2=[(0, -5.6), (20, 0), (0, 5.6)])
    L += pose(d, (68, 0, z), (90, 0, 0))
    for a in (0, 120, 240):
        d = []
        decoupe(d, [(0, 1), (3, 7.4), (15, 7.4), (18, 1)], .8, "vin", (0, 0, -.4), S2=[(0, 1), (3, 7.4), (18, 1)])
        L += pose(d, (-16, 0, z), (a, 0, 0))
    # Treuil
    rondin(L, (-52, -16, 5), (-52, 16, 5), 9, 9, seed + 30, "wood", 7, x=(1, 0, 0), cap=(True, True), rug=.5)
    for e in (-1, 1):
        for a in (30, 120):
            c_, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
            fil(L, [(-52 - c_ * 13, e * 18, 5 - s_ * 13), (-52 + c_ * 13, e * 18, 5 + s_ * 13)], 1.4, "fer" if fer else "clair", 4)
    if fer:                                                  # pavois et cristal de visee
        for e in (-1, 1):
            q = taille(3.4, 27, 40, seed + 40 + e, M["fer"], 8, 3, .4, .2)
            L += [mode(place(q, (38, e * 25, -8), (0, 0, e * 20)), "img"), place(bxc(-1.8, 1.8, -13, 13, 0, 39, 4, "x", (1, 1), "fer", True), (38, e * 25, -8), (0, 0, e * 20))]
            rivets(R := [], [(2.4, y, zz) for y in (-9, 9) for zz in (6, 20, 33)], (1, 0, 0), 1.7, "laiton")
            L += mode(pose(R, (38, e * 25, -8), (0, 0, e * 20)), "img")
        q = gem(24, 7.6, seed + 44, "astre", 6)
        L += mode([place(w, (52, 0, 33)) for w in (q if isinstance(q, list) else [q])], "fin")
        fil(L, echine([(50, -8, 15), (50, -12, 26), (50, -9, 36), (50, 0, 40), (50, 9, 36), (50, 12, 26), (50, 8, 15)], 24), 1.5, "laiton", 4, .5)
    o += pose(L, c, r, s)


def rayonne(o, f, n, a0=0.0):
    """Repete une fabrique f(i) -> liste d'objets autour de Z."""
    for i in range(n):
        o += pose(f(i), Z3, (0, 0, a0 + i * 360 / n))


def tourbois():
    """Tour de guet : quatre mats, croisillons, palissade basse, echelle, plate-forme a pieux, arbalete, fanion. 190 x 190 x 430."""
    debut()
    g = rng(9700)
    o = []
    P0, P1 = 82, 67
    C = [(1, 1), (-1, 1), (-1, -1), (1, -1)]
    at = lambda z: P0 + (P1 - P0) * z / 300
    for i, (x, y) in enumerate(C):
        rondin(o, (x * at(-8), y * at(-8), -8), (x * at(302), y * at(302), 302), 21, 21, 9701 + i, ("wood", "grise", "wood", "poutre")[i], 8, cap=(False, False), fin=.12)
        for j in range(4):                                   # pierres de calage
            a = j * TAU / 4 + i
            s = g.uniform(17, 24)
            px, py = x * 82 + math.cos(a) * 13, y * 82 + math.sin(a) * 13
            lim = 95 - s * .5
            o.append(mode(place(caillou(s * 1.1, s, s * .9, 9710 + i * 4 + j, ("moel", "moels", "mid")[j % 3], 15, 3), (float(np.clip(px, -lim, lim)), float(np.clip(py, -lim, lim)), 3), (0, 0, g.uniform(0, 360))), "fin"))
    for i in range(4):                                       # croisillons des quatre faces
        a, b = np.array(C[i], float), np.array(C[(i + 1) % 4], float)
        n_ = (a + b) / 2
        pt = lambda q, z, e=0.0: (*(q * at(z) + n_ * e), z)
        for z0, z1 in ((102, 196), (200, 286)):
            rondin(o, pt(a, z0, 9), pt(b, z1, 9), 10, 10, 9730 + i * 4 + z0, "wood", 6, rug=.8, x=(0, 0, 1), cap=(False, False))
            rondin(o, pt(b, z0, 1), pt(a, z1, 1), 10, 10, 9731 + i * 4 + z0, "grise", 6, rug=.8, x=(0, 0, 1), cap=(False, False))
        rondin(o, pt(a, 198, 8), pt(b, 198, 8), 13, 13, 9760 + i, "poutre", 6, x=(0, 0, 1), cap=(True, True))
        q = [pt(a, 198, 0), pt(b, 198, 0)][0]
        lien(o, (q[0], q[1], 198), ZZ, 26, 26, 9764 + i, 5, 1.8, n=7, carre=2.6)
        lien(o, (a[0] * at(108), a[1] * at(108), 108), ZZ, 24, 24, 9768 + i, 4, 1.8, n=7, carre=2.6)
        m = 7                                                # palissade basse, ouverte devant pour l'echelle
        for j in range(m):
            t = (j + .75) / (m + .5)
            if i == 3 and 2 <= j <= 4:
                continue
            p = a * (1 - t) + b * t
            h = 92 + g.uniform(-12, 12)
            rondin(o, (p[0] * 83, p[1] * 83, -8), (p[0] * at(90) * 1.0, p[1] * at(90) * 1.0, h), 19, 15, 9780 + i * 9 + j, ("wood", "grise", "poutre", "wood")[(i + j) % 4], 5, 0, 16, pointe=.18, fin=.05, rug=.9)
        if i != 3:
            poutre(o, pt(a, 58, 8), pt(b, 58, 8), 8, 11, 9820 + i, "poutre", tuple((*n_, 0)))
    # Plancher
    for k in (-60, 0, 60):
        poutre(o, (-88, k, 297), (88, k, 297), 12, 12, 9830 + k, "poutre", (0, 1, 0))
    for i in range(9):
        y = -80 + i * 20
        if i == 4:
            poutre(o, (-88, y, 306), (88, y, 306), 19.4, 6, 9840 + i, "wood", (0, 1, 0), t=.6)
        else:
            poutre(o, (-88 + g.uniform(0, 3), y, 306), (88 - g.uniform(0, 3), y, 306), 19.4, 6, 9840 + i, ("wood", "chene", "grise")[i % 3], (0, 1, 0))
    # Parapet : pieux, lisse, cordes
    for i in range(4):
        L = []
        for j in range(8):
            y = -78 + j * 22.3
            bas_ = j in (3, 4)
            rondin(L, (85, y, 296), (87.5, y + g.normal(), 338 + (0 if bas_ else 24) + g.uniform(-5, 5)), 17, 11, 9860 + i * 9 + j, ("wood", "grise", "wood", "poutre")[(i * 3 + j) % 4], 5, 0, 13, pointe=.2, rug=.8, x=(0, 1, 0))
        poutre(L, (79, -88, 328), (79, 88, 328), 6, 9, 9900 + i, "poutre")
        for y in (-56, 56):
            lien(L, (83.5, y, 328), YY, 18, 11, 9904 + i + y, 4, 1.4, n=6, carre=4, lo=False)
        o += pose(L, Z3, (0, 0, 90 * i))
    # Peau tendue et fanion de guet sur la face +X
    f = lambda u, v: (94.6 - v * 5 + 1.6 * np.sin(u * 8 + v * 3) - 2.0 * np.cos((u - .5) * 5), (u - .5) * (78 - 14 * np.sin(v * math.pi) + 7 * np.sin(v * 9 + 1) * v), 342 - v * (76 + 14 * np.cos((u - .5) * 9) + 7 * np.sin(u * 19)))
    aig = lambda u, v: np.where(((np.abs(u - .5) < np.interp(v, [.14, .22, .36, .86], [.0, .045, .055, 0])) & ~(np.hypot((u - .5) / .018, (v - .25) / .06) < 1)) | (np.abs(np.hypot((u - .5) * 1.1, v - .48) - .27) < .028), 1, 0)
    drap(o, f, ("cuir", "vin"), 90, 90, 6, 5, (1, 0, 0), k=aig, t=lambda u, v: .45 + .3 * np.sin(u * 5) * np.sin(v * 4), dos=True)
    for y in (-34, -12, 12, 34):
        L = []
        point(L, [(90, y, 350), (95, y + 1, 346), (96, y, 339), (94, y - 1, 334)], 1.5, "chanvre", lo=False)
        o += L
    # Echelle
    for s in (-1, 1):
        rondin(o, (95.5, s * 15, -8), (81, s * 13, 300), 6.4, 6.4, 9920 + s, "clair", 5, cap=(False, True), rug=.6)
    for i in range(13):
        z = 16 + i * 22.4
        x = 95.5 + (81 - 95.5) * (z + 8) / 308
        poutre(o, (x, -18, z), (x, 18, z + g.normal()), 4, 4.4, 9925 + i, "wood", (1, 0, 0), sans=(0, 1))
    # Arbalete
    rondin(o, (0, 0, 306), (0, 0, 346), 20, 20, 9940, "chene", 8, cap=(False, True))
    lien(o, (0, 0, 320), ZZ, 21, 21, 9941, 3, 1.8, "cuirs", n=8, carre=2.2, noeud_=False)
    o += [mode(lathe([(.01, 344), (15, 344), (15, 349), (.01, 349)], 22, M["fer"], smooth=False), "img"), mode(lathe([(15, 343.6), (15, 349)], 9, M["fer"], smooth=False), "lo")]
    baliste(o, (-6, 0, 356), 9950, .92, (0, -3, 0))
    for i in range(6):                                       # traits en reserve
        x, y = -66 + (i % 3) * 5, 58 + (i // 3) * 5
        fil(o, [(x, y, 308), (x - 5 + i, y + 4, 352 + (i * 7) % 9)], 1.5, "clair", 3)
        o.append(mode(place(taille(5, 5, 9, 9960 + i, M["vin"], 5, 1, 0, 0), (x - 5 + i, y + 4, 346 + (i * 7) % 9)), "img"))
    tonnelet(o, 12, 24, 9970, (-61, 60, 309), n=9, ventre=1.06, creux=3, liquide="void", pans=8)
    # Mat du fanion
    rondin(o, (-70, -70, 300), (-70, -70, 430), 9, 9, 9980, "wood", 6, 0, 9, pointe=.3, fin=.2)
    f = lambda u, v: (-70 + 3 * u + 7 * np.sin(u * 6 + .6 * v) * u + 6, -66 + u * 74, 420 - v * (38 - 30 * u) - 13 * u - 5 * np.sin(u * 7) * u)
    drap(o, f, ("vin", "ocre"), 60, 30, 7, 2, (1, 0, .4), k=lambda u, v: (np.abs(v - .5) < .11).astype(int), t=lambda u, v: .5 + .25 * np.sin(u * 6), dos=True)
    lien(o, (-70, -70, 402), ZZ, 9, 9, 9981, 8, 1.3, n=6, carre=2.2)
    q = KC.lanterne((-70, 73, 372), 9990, .95, "gaz")        # lanterne sur la corne opposee
    rondin(o, (-76, 73, 300), (-76, 73, 392), 8, 8, 9991, "wood", 6, 0, 7, pointe=.3)
    o += mode(q[:3], "fin") + mode(q[3:], "img")
    fil(o, [(-76, 73, 386), (-68, 73, 386)], 1.6, "fer", 3)
    rendre(o, "TourBois", 5600, 2048, (190, 190, 430), dist=980, cible=(0, 0, 212), touche=2.8, saillie=3.2)


def ronde(o, R, z, n, seed, enc=19, h=36):
    """Chemin de ronde : corbeaux a deux crans, anneau de pierres, merlons de trois pierres, l'un d'eux creve."""
    g = rng(seed)
    o.append(mode(lathe([(R - 3, z - 48), (R - 2, z - 44), (R + enc - 11, z - 14), (R + enc - 11, z - 3), (.01, z - 3)], 48, M["mortier"], cap=False), "img"))
    o.append(mode(lathe([(R - 2, z - 47), (R + enc - 10, z - 14), (R + enc - 10, z - 3), (.01, z - 3)], 16, M["moels"], cap=False), "masse"))
    for i in range(16):                                      # corbeaux
        a = (i + .5) * 22.5
        for z0, d, w in ((z - 44, 9, 12), (z - 29, 17, 14)):
            q = taille(26, w, 15.4, seed + i + int(d), M[("moels", "moel", "mid")[(i + int(d)) % 3]], 8, 2.6, .8, .5)
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            o.append(mode(place(q, (c * (R + d - 13), s * (R + d - 13), z0), (0, 0, a)), "peau"))
    for i in range(14):                                      # anneau
        q = courbe(R - 16, R + enc, i * 360 / 14 + 4.4, (i + 1) * 360 / 14 + 3.6, z - 14.5, z + g.uniform(-.6, .8), ("moel", "moels", "mid")[(i * 2) % 3], seed + 40 + i, 9, 3.0, .6, 1.6)
        o.append(mode(q, "peau"))
    w = TAU * (R + enc) / n * .60
    for i in range(n):
        a = (i + .5) * 360 / n + 22.5
        L = [bloc(24, w * .58, h * .5, seed + 70 + i, ("moel", "mid")[i % 2], 9, 3.0, 1.5), bloc(24, w * .40, h * .5, seed + 80 + i, "moels", 8, 3.0, 1.5)]
        e = 1 if i % 2 else -1
        place(L[0], (0, e * w * .21, 0)), place(L[1], (0, -e * w * .29, 0))
        if i != 6:
            L.append(place(bloc(23, w * .98, h * .5, seed + 90 + i, ("moels", "moel", "mid")[i % 3], 10, 3.0, 1.8), (0, 0, h * .5)))
            L.append(place(bloc(31, w + 7, 8.6, seed + 100 + i, ("moel", "moels")[i % 2], 10, 2.8, 1.8), (0, 0, h - .6), (g.normal() * 1.2, 0, 0)))
        else:                                                # creve : une pierre de travers, un moignon
            L.append(place(bloc(21, w * .42, h * .42, seed + 90, "moel", 9, 3.0, 2.4), (0, w * .24, h * .48), (0, 0, 9)))
        for q in L:
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            o.append(mode(place(q, (c * (R + enc - 13), s * (R + enc - 13), z - 1), (0, 0, a)), "peau"))


def tourpierre():
    """Tour de pierre : talus, contreforts, archeres eclairees, chemin de ronde a merlons, porte bardee, banniere, double arbalete de fer. 195 x 195 x 480."""
    debut()
    g = rng(10000)
    o = []
    R = 72
    T = [(a, 9, 175, 226) for a in (45, 135, 225, 315)] + [(0, 21, -10, 104)] + [(a, 9, 268, 300) for a in (0, 90, 180, 270)]
    tourelle(o, (0, 0), R, 20, 338, 10001, "moel", 36, 26, 14, 14, ((196, 222),), T, "moels")
    n = 13                                                   # soubassement
    for z0, z1, r, k in ((-7, 22, 96, 0), (21, 44, 90, .5)):
        for i in range(n):
            a = (i + k) * 360 / n
            if abs(math.remainder(a, 360)) < 17 and z0 > 0:
                continue
            q = bloc(26, TAU * r / n - .6, z1 - z0, 10010 + i + int(k * 40), ("moels", "mid", "moels", "moel")[(i * 3) % 4], 9, 4, 1.6)
            o.append(mode(place(q, (math.cos(math.radians(a)) * (r - 13), math.sin(math.radians(a)) * (r - 13), z0), (0, 0, a)), "peau"))
    o.append(mode(lathe([(.01, -6), (84, -6), (82, 40), (74, 60), (.01, 60)], 20, M["moels"]), "masse"))
    for i in range(4):                                       # contreforts d'angle
        a = 45 + 90 * i
        for z0, z1, d, w in ((-7, 40, 119, 40), (40, 84, 110, 36), (84, 126, 101, 32), (126, 160, 92, 28)):
            q = bloc(56, w, z1 - z0, 10050 + i * 5 + z0, ("moel", "moels", "moel", "mid")[(i + z0) % 4], 9, 4, 1.5)
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            o.append(mode(place(q, (c * (d - 28), s * (d - 28), z0), (0, 0, a)), "peau"))
        q = bloc(50, 28, 26, 10080 + i, "moel", 9, 4, 1.4)
        rabot(q, lambda x, y: 25 - .62 * (x + 25))
        o.append(mode(place(net(q, 27), (c * 62, s * 62, 159), (0, 0, a)), "peau"))
    for at, dl, z0, z1 in T:                                 # archeres : fente, fond de lumiere, encadrement
        if dl > 15:
            continue
        L = [mode(place(taille(3, 11, z1 - z0 - 8, 10090 + int(at), M["gaz"], 5, 1, 0, 0), (R - 9, 0, z0 + 4)), "img")]
        for y in (-1, 1):
            L.append(mode(place(taille(13, 7, z1 - z0, 10091 + int(at) + y, M["moels"], 8, 2.2, .8, .3), (R - 3, y * 8.4, z0)), "img"))
        for z in (z0 - 6, z1 - 3):
            L.append(mode(place(taille(17, 27, 9, 10094 + int(at + z), M["moel"], 8, 2.4, .8, .3), (R - 3, 0, z)), "img"))
            L.append(bx(R - 8, R + 5, -13, 13, z + .4, z + 8.6, "moel", "x"))
        L.append(mode(madrier((R - 2, 0, z0 + 2), (R - 2, 0, z1 - 2), 2.2, 2.2, 10099 + int(at), "fer"), "img"))
        o += pose(L, Z3, (0, 0, at))
    # Porte
    L = []
    for i in range(4):
        L.append(mode(madrier((79, -13.5 + i * 9, 6), (79, -13.5 + i * 9, 92), 8.8, 5, 10110 + i, ("wood", "poutre")[i % 2], (0, 1, 0)), "img"))
    for z in (26, 66):
        ferrure(L, -17, 17, z, 82.4, 10116 + z, h=6)
    L.append(bx(70, 82, -18, 18, 4, 92, "wood", "bx"))
    for i in range(7):
        a = math.pi * (i + .5) / 7
        q = taille(26, 13.4, 14, 10120 + i, M[("moel", "moels")[i % 2]], 7, 2.6, 1, .3)
        L.append(mode(place(place(q, (0, 0, -7)), (80, math.cos(a) * 25, 74 + math.sin(a) * 25), (math.degrees(a) - 90, 0, 0)), "peau"))
    for s in (-1, 1):
        for z0, z1 in ((-7, 24), (24, 50), (50, 75)):
            L.append(mode(place(block(26, 14, z1 - z0 - .4, 10130 + s + z0, M["moels" if z0 == 24 else "moel"], 7, 1.1), (80, s * 25, z0)), "peau"))
    L += [mode(place(block(17, 46, 11, 10140, M["moel"], 9, 1.4), (88, 0, -6)), "peau")]
    q = KC.lanterne((94, 0, 102), 10142, .8, "gaz")
    fil(L, echine([(78, 0, 112), (88, 0, 122), (94, 0, 116)], 10), 1.6, "fer", 4)
    L += mode(q[:3], "fin") + mode(q[3:], "img")
    o += L
    # Chemin de ronde
    ronde(o, R, 372, 8, 10160)
    o.append(mode(lathe([(R - 2, 366.6), (.01, 367)], 40, M["poutre"], cap=False), "img"))
    for i in range(9):                                       # plancher
        y = -64 + i * 16
        d = math.sqrt(72 ** 2 - y * y)
        o.append(mode(madrier((-d, y, 367.4), (d, y, 367.4), 15.4, 3.4, 10180 + i, ("wood", "poutre", "grise")[i % 3], (0, 1, 0)), "img"))
    # Banniere sur la face avant
    n0 = len(o)
    banniere_(o, 93, 0, 356, 50, 128, 10200, "petro", 0, False)
    T_ = o[n0]                                               # l'embleme epouse les plis : un rayon tire de face trouve la toile
    B = BVHTree.FromPolygons([tuple(p) for p in getV(T_).tolist()], [tuple(int(k) for k in t) for t in triangles(T_)])

    def toile_(p, e):
        h = B.ray_cast((150, float(p[1]), float(p[2])), (-1, 0, 0))
        return ((h[0].x if h[0] is not None else 92.0) + e, p[1], p[2])
    d = []
    decoupe(d, [(-.6, -40), (2.6, 6), (4.6, 24), (3, 34), (0, 40), (-3, 34), (-4.6, 24), (-2.6, 6)], 1.2, "ocre", lo=False)
    d = mode(pose(d, (103, 0, 296), (90, 0, 90)), "img")
    for q in d:
        P = getV(q)
        a_, b_ = P[:, 0].min(), max(1e-6, np.ptp(P[:, 0]))
        setV(q, np.array([toile_(p, -.4 + 1.3 * (p[0] - a_) / b_) for p in P]))
    o += d
    P = echine([(101, 0, 326), (103, 11, 316), (104, -10, 300), (105, 10, 284), (105, -8, 268), (105, 4, 256)], 40)
    P = np.array([toile_(p, 1.0) for p in P])
    o.append(mode(tube(P, [1.1] * 40, 6, M["etoc"]), "img"))
    # Arbalete double sur affut de pierre et de fer
    o.append(mode(lathe([(.01, 366), (30, 366), (28, 376), (20, 384), (17, 402), (22, 408), (22, 414), (.01, 414)], 26, M["moels"], smooth=False), "peau"))
    cercle(o, 20.6, 385, 5, 2, "fer", 10210, clous=8)
    cercle(o, 23, 411, 5, 2, "laiton", 10211, clous=8)
    baliste(o, (-6, 0, 424), 10220, 1.0, (0, -2, 0), True)
    # Provision et feu de guet
    tourne(o, [(.01, 368), (9, 368), (13, 384), (14.6, 386), (14.6, 389), (11, 389), (.01, 386)], "fer", 8, (-50, 40, 0), seed=10230, bosse=.3)
    lit_braises(o, 11.5, 387, 394, 10231, 22, (4, 7), c=(-50, 40))
    for i in range(7):
        x, y = -46 + (i % 4) * 5, -52 + (i // 4) * 5
        fil(o, [(x, y, 368), (x - 4 + i, y - 3, 410 + (i * 5) % 9)], 1.5, "clair", 3)
    lierre(o, Peau([q for q in o if q.get("m") in ("peau", "lo")]), (-60, 70, 4), (.1, .1, 1), 210, 10240, 15, .75, 2.0)
    for q in o:
        if "m" not in q:
            mode(q, "img")
    rendre(o, "TourPierre", 6800, 2048, (195, 195, 480), .72, dist=1080, cible=(0, 0, 232), touche=3.0, maille=2.6, saillie=5.2)


def epauliere(o, s, k, seed):
    """Lame d'epaule : coque de pierre noire, ourlet de laiton, rivets."""
    c = np.array((-4.0, s * (42 + k * 8.0), 324 - k * 17.0))
    r = np.array((31.0 - 2 * k, 21.0, 23.0))
    u = np.array((0, s * (.34 + .20 * k), 1.0))
    u /= np.linalg.norm(u)
    v = Vol(c - 36, c + 36, 1.4)
    p = (v.X - c[0]) * u[0] + (v.Y - c[1]) * u[1] + (v.Z - c[2]) * u[2]
    F = np.maximum(np.maximum(v.full(ell(c, r)), -v.full(ell(c, r - 5))), 1.5 - p)
    o.append(mode(sculpte(v, F, ("noire", "noires", "noire")[k], seed, 9000, 1.0, 12, .5), "peau"))
    e2 = np.cross(u, XX)
    P = []
    for b in np.linspace(0, TAU, 49):
        q = XX * math.cos(b) + e2 * math.sin(b)
        P.append(c + u * 2.6 + q * (1.015 / math.sqrt(float(((q / r) ** 2).sum()))))
    o.append(mode(tube(P, [2.0] * 49, 7, M["laiton"]), "img"))
    for i in range(3, 46, 6):
        q = P[i] + u * 6.5 - (P[i] - c) * .05
        o.append(mode(place(ico(2, M["laiton"]), tuple(q), s=2.1), "img"))


def touretoile():
    """Gardienne d'etoile, petite soeur de SM_Turret : robe de pierre noire cousue de lumiere, cape d'ecailles, nimbe d'aiguilles, baton au grand cristal. 195 x 195 x 540."""
    debut()
    g = rng(10300)
    o = []
    # Socle : deux assises rondes, anneau de lumiere
    for z0, z1, ra, rb, k, n in ((-7, 20, 50, 97, 0, 12), (18, 38, 48, 86, .5, 11)):
        for i in range(n):
            q = courbe(ra, rb, (i + k) * 360 / n + .6, (i + k + 1) * 360 / n - .6, z0, z1 + g.uniform(-.8, .8), ("noire", "noires", "mid")[(i * 2) % 3], 10301 + i + int(k * 40), 9, 3.4, .6, 1.8)
            if q:
                o.append(mode(q, "peau"))
    o.append(mode(lathe([(.01, 0), (70, 0), (70, 34), (.01, 34)], 40, M["noires"]), "peau"))
    a = np.linspace(0, TAU, 97)
    o.append(mode(tube(np.stack([np.cos(a) * 74, np.sin(a) * 74, 0 * a + 38.0], 1), [2.1] * 97, 7, M["etoc"]), "img"))
    for i in range(24):                                      # points de couture de l'anneau
        b = i * TAU / 24
        c, s = math.cos(b), math.sin(b)
        o.append(mode(tube([(c * 68, s * 68, 37), (c * 74, s * 74, 41), (c * 80, s * 80, 37)], [1.1, 1.5, 1.1], 5, M["laiton"]), "img"))
    zz = [30, 38, 70, 130, 200, 252, 300, 332, 350, 366]
    P_ = lambda z: np.interp(z, zz, [58, 58, 54, 43, 33, 27, 35, 38, 30, 14])
    E_ = lambda z: np.interp(z, zz, [1, 1, 1, .96, .90, .84, .70, .62, .62, .8])
    pli_ = lambda m: 1 - 4 * np.abs(np.mod(m / math.pi, 1) - .5)                                              # plis a aretes vives
    # Jupon de pierre pale, visible dans la fente et sous l'ourlet
    v = Vol((-62, -62, 32), (62, 62, 240), 1.8)
    an = np.arctan2(v.Y, v.X)
    D = (np.sqrt((v.X / E_(v.Z)) ** 2 + v.Y ** 2) - P_(v.Z) + 5.0 - 1.6 * pli_(an * 12)) * .74
    D = np.maximum(D, np.maximum(34 - v.Z, v.Z - 236))
    o.append(mode(sculpte(v, D, "haute", 10308, 24000, .7, 12, .3), "peau"))
    # Corps
    v = Vol((-66, -80, 30), (84, 80, 452), 1.8)
    an = np.arctan2(v.Y, v.X)
    kz = np.clip((262 - v.Z) / 120, 0, 1.2)
    D = (np.sqrt((v.X / E_(v.Z)) ** 2 + v.Y ** 2) - P_(v.Z) - (4.6 * pli_(an * 6.5 + .008 * v.Z + .5 * np.sin(an * 3)) + 1.8 * np.sin(an * 4 + 1)) * kz) * .70
    ourlet = 38 + 13 * np.abs(np.sin(an * 3.25 + .5)) ** 4 + 5 * np.abs(np.sin(an * 8.2)) ** 6                # bas dechiquete
    D = np.maximum(D, np.maximum(ourlet - v.Z, v.Z - 366))
    v.D = np.broadcast_to(D, v.n).astype(np.float32).copy()
    v.sub(limb([(62, 0, 30), (47, 0, 110), (31, 0, 200)], [18, 11, 1.5]), 2)                                  # robe fendue devant
    for s in (-1, 1):                                        # plastron
        v.add(ell((12, s * 13, 316), (17, 15, 19)), 1.4)
    v.add(ell((11, 0, 283), (15, 21, 15)), 1.6)
    v.sub(limb([(30, 0, 340), (32, 0, 306), (27, 0, 268)], [1.5, 1.3, 1.2]), .5)
    v.add(limb([(-4, 0, 356), (0, 0, 384)], [13, 11]), 8)
    v.add(ell((2, 0, 398), (20, 19, 25)), 7)                 # capuche
    v.add(limb([(-6, 0, 420), (-20, 0, 398), (-26, 0, 360), (-28, 0, 320)], [10, 18, 20, 14]), 8)
    v.sub(ell((19, 0, 393), (11, 11.5, 17)), 2)
    for s in (-1, 1):
        v.sub(limb([(6, s * 20, 412), (-4, s * 21, 392), (-8, s * 22, 366)], [1.2, 1.7, .6]), .8)
    B1 = [(0, -42, 334), (20, -56, 286), (50, -50, 262)]     # bras du baton
    B2 = [(0, 42, 334), (26, 58, 292), (62, 44, 290)]        # main ouverte
    for K in (B1, B2):
        v.add(limb(K, [15, 12, 6.8]), 5)
        s = np.sign(K[0][1])
        v.add(limb([K[1], (K[1][0] + 8, K[1][1] + s * 1, K[1][2] - 34), (K[1][0] + 6, K[1][1], K[1][2] - 68)], [13, 15.5, 3], flat=((-s * .3, 1, 0), .5)), 4)            # manche qui tombe
        for q in (-1, 0, 1):                                 # plis de la manche
            v.sub(limb([(K[1][0] + 6 + q * 6, K[1][1] + s * 9, K[1][2] - 8), (K[1][0] + 7 + q * 7, K[1][1] + s * 10, K[1][2] - 46)], [1.0, 2.0]), 1.2)
    v.add(ell((55, -50, 262), (7, 7.6, 8.4)), 2.5)
    for q in range(4):                                       # poing sur le baton
        z = 268.6 - q * 4.2
        v.add(limb([(53, -57, z), (61, -58, z), (65.4, -51, z - .4), (62, -44.6, z - .8)], [2.4, 2.5, 2.3, 1.7]), .6)
    v.add(ell((66, 44, 290), (8, 8, 4.4)), 2.5)
    for q in (-1.5, -.5, .5, 1.5):                           # doigts ouverts
        v.add(limb([(69, 44 + q * 4, 291), (77, 44 + q * 5.4, 295), (81, 44 + q * 6.2, 304)], [2.5, 2.1, 1.1]), .6)
    o.append(mode(sculpte(v, v.D, "noire", 10310, 90000, 1.3, 13, .5), "peau"))
    corps = Peau([o[-1]])
    o.append(mode(place(ico(3, M["void"]), (13, 0, 392), s=(8, 11, 15)), "peau"))
    for s in (-1, 1):                                        # yeux
        o.append(mode(place(ico(2, M["etoi"]), (20.4, s * 4.6, 395), (s * 14, 0, 0), (1.8, 3.0, 1.3)), "img"))
    K = np.array([corps.pres((46, math.cos(b) * 13, 393 + math.sin(b) * 18.5))[0] for b in np.linspace(0, TAU, 28, endpoint=False)])
    o.append(mode(tube(np.r_[K, K[:1]], [1.5] * 29, 6, M["laiton"]), "img"))                                  # bord de la capuche
    q = lathe([(15, 349), (26, 352), (25, 361), (17, 367), (14, 360)], 40, M["noires"], cap=False)            # gorgerin
    o.append(mode(place(q, (-1, 0, 0), s=(.84, 1, 1)), "peau"))
    for R_, z in ((26.2, 352.4), (18, 366.6)):
        o.append(mode(tube(np.stack([np.cos(a) * R_ * .85 - 1, np.sin(a) * R_ * 1.01, 0 * a + z], 1), [1.5] * 97, 6, M["laiton"]), "img"))
    # Epaules, puis cape d'ecailles : un volume lisse dans le maillage, les ecailles dans la texture
    for s in (-1, 1):
        for k in (2, 1, 0):
            epauliere(o, s, k, 10320 + k + 4 * s)
    Rc = lambda z: P_(z) + 3 + 5 * np.sin(np.clip((326 - z) / 258.5, 0, 1) * math.pi)
    C, U_, V_, W, Hh = [], [], [], [], []
    for i in range(12):
        z = 326 - i * 23.5
        R_ = float(Rc(z))
        m = 9 + (i % 2)
        for j in range(m):
            b = math.radians(92 + (268 - 92) * (j + .5) / m)
            C.append((math.cos(b) * R_ * max(float(E_(z)), .8) - 3, math.sin(b) * R_, z))
            U_.append((-math.sin(b), math.cos(b), 0)), V_.append((-math.cos(b) * .22, -math.sin(b) * .22, 1.0)), W.append(TAU * R_ * 176 / 360 / m * 1.12), Hh.append(35)
    o.append(mode(ecailles(C, U_, V_, W, Hh, 6, 10340, "noires", "ardoise", .05, .35, .05), "img"))
    v2 = Vol((-76, -76, 46), (12, 76, 352), 3.0)
    an = np.arctan2(v2.Y, v2.X + 3)
    F = (np.sqrt(((v2.X + 3) / np.maximum(E_(v2.Z), .8)) ** 2 + v2.Y ** 2) - Rc(v2.Z) - 3.5) * .74
    F = np.maximum(F, np.maximum(52 - v2.Z, v2.Z - 343))
    F = np.maximum(F, (math.radians(93) - np.abs(an)) * 30)
    o.append(mode(v2.mesh(np.broadcast_to(F, v2.n).astype(np.float32).copy(), M["noires"], 6000), "masse"))
    # Galons de bronze et coutures de lumiere sur la robe
    for s in (-1, 1):
        K = np.array([corps.pres(p)[0] for p in [(74, s * y, z) for y, z in ((25, 50), (21, 80), (17, 120), (12, 160), (7, 200), (5, 236))]])
        o.append(mode(tube(echine(K, 40) + (.8, 0, 0), [2.0] * 40, 7, M["laiton"]), "img"))
        K = np.array([corps.pres(p)[0] for p in [(50, s * y, z) for y, z in ((5, 262), (15, 296), (27, 330))]])
        o.append(mode(tube(echine(K, 20) + (1, 0, 0), [1.8] * 20, 7, M["laiton"]), "img"))
        for i in range(17):                                  # frise de points de bronze pres de l'ourlet
            b = s * (.50 + i * .075)
            p, n_ = corps.pres((math.cos(b) * 80, math.sin(b) * 80, 66))
            e = np.array((-math.sin(b), math.cos(b), 0)) * 2.6
            o.append(mode(tube([p - e - (0, 0, 5), p + n_ * 1.4, p + e + (0, 0, 5)], [.8, 1.3, .8], 5, M["laiton"]), "img"))
    for i, z in enumerate((54, 66, 86, 99, 121, 135, 158, 172, 190)):                                        # lacet qui referme la fente, points croises
        w = np.interp(z, [40, 200], [26, 8])
        e = 8.0 if i % 2 else -8.0
        P = [corps.pres((74, y, z + (e if y > 0 else -e)))[0] for y in (-w, w)]
        o.append(mode(teinte(tube(echine([P[0] - (1.5, 0, 0), P[0] + (1, 0, 0), (P[0] + P[1]) / 2 + (1.5, 0, 0), P[1] + (1, 0, 0), P[1] - (1.5, 0, 0)], 14), [1.35] * 14, 6, M["etoc"]), .7), "img"))
    o.append(mode(place(lathe([(.01, -4), (8, -3), (10, 0), (8, 3), (.01, 4)], 8, M["laiton"], smooth=False), (26.5, 0, 252), (0, 90, 0)), "img"))
    o.append(mode(place(ico(2, M["astre"]), (30, 0, 252), s=(4, 5, 6)), "img"))
    K = np.array([corps.pres((math.cos(b) * 60, math.sin(b) * 60, 252 + 3 * math.sin(b * 2)))[0] for b in np.linspace(0, TAU, 28, endpoint=False)])
    o.append(mode(tube(np.r_[K, K[:1]], [2.8] * 29, 7, M["laiton"]), "img"))
    for b0, b1, h, m in ((.62, 1.02, 128, "petro"), (-1.06, -.72, 92, "vin")):                                # echarpes nouees a la ceinture
        def f(u, v, b0=b0, b1=b1, h=h):
            z = 252 - v * h - 9 * v ** 4 * np.abs(np.sin(u * 7 + 1))
            b = b0 + (b1 - b0) * u + .05 * np.sin(v * 5)
            R_ = P_(z) + 5.5 * kz_(z) + 2.4 + 1.6 * np.sin(u * 9 + v * 3) * v
            return np.cos(b) * R_ * E_(z), np.sin(b) * R_, z
        kz_ = lambda z: np.clip((262 - z) / 120, 0, 1.2)
        drap(o, f, (m, "ocre"), 40, 70, 3, 7, (1, np.sign(b0), 0), k=lambda u, v: np.where((np.abs(u - .5) > .43) | (np.abs(v - .86) < .02), 1, 0), t=lambda u, v: .5 - .35 * v + .2 * np.sin(u * 9 + v * 3))
    # Nimbe d'aiguilles derriere la tete
    c0 = np.array((-16, 0, 398.0))
    a = np.linspace(-.15, math.pi + .15, 40)
    fil(o, np.stack([0 * a + c0[0], np.cos(a) * 34, c0[2] + np.sin(a) * 34], 1), 2.6, "laiton", 5, .25)
    for i in range(9):
        b = math.pi * (i + .0) / 8
        L_ = (34, 48, 44, 60, 72, 60, 44, 48, 34)[i]
        d = np.array((0, math.cos(b), math.sin(b)))
        q = lathe([(.1, 0), (2.6, 8), (3.4, L_ * .35), (2.2, L_ * .8), (.1, L_)], 7, M["laiton"], smooth=False)
        o.append(mode(aligne(q, c0 + d * 27, c0 + d * (28 + L_)), "fin"))
        if i % 2 == 0:
            o.append(mode(place(ico(2, M["etoc"]), tuple(c0 + d * 34 + (2, 0, 0)), s=3.0), "img"))
    # Baton et grand cristal
    X, Y = 58, -50
    o.append(mode(tube([(X, Y, 34), (X, Y, 250), (X, Y, 452)], [4.6, 4.0, 4.4], 10, M["sider"]), "img"))
    o.append(mode(boyau([(X, Y, 34), (X, Y, 250), (X, Y, 452)], [4.8, 4.2, 4.6], 6, "sider"), "lo"))
    for z in (60, 170, 296, 400, 440):
        tourne(o, [(4, z - 5), (7, z - 3), (7.4, z), (7, z + 3), (4, z + 5)], "laiton", 7, (X, Y, 0), seed=10350 + z, bosse=.2, cap=False)
    for k in range(4):                                       # griffes de bronze
        b = k * TAU / 4 + .4
        c, s = math.cos(b), math.sin(b)
        K = echine([(X + c * 3, Y + s * 3, 440), (X + c * 17, Y + s * 17, 452), (X + c * 21, Y + s * 21, 474), (X + c * 15, Y + s * 15, 497), (X + c * 19, Y + s * 19, 512)], 26)
        fil(o, K, np.interp(np.linspace(0, 1, 26), [0, .5, 1], [3.6, 3.2, .6]), "laiton", 5, .5)
    q = gem(96, 16, 10360, "astre", 6)
    q = q if isinstance(q, list) else [q]
    P = np.concatenate([getV(w) for w in q])
    for w in q:                                              # cale : base a 444, pointe a 540
        setV(w, (getV(w) - ((P[:, 0].min() + P[:, 0].max()) / 2, (P[:, 1].min() + P[:, 1].max()) / 2, P[:, 2].min())) * (1, 1, 96 / np.ptp(P[:, 2])) + (X, Y, 444))
        z = getV(w)[:, 2]
        set_col(w, "tint", np.clip((z - 444) / 96 * 1.1 - .1, 0, 1).astype(np.float32))
    o += mode(q, "fin")
    for i, (dx, dy, z, h) in enumerate(((26, 10, 470, 20), (-24, -14, 486, 16), (6, -27, 456, 14), (-10, 25, 505, 15))):          # eclats retenus par des fils
        w = gem(h, 4.2, 10362 + i, "astre", 5)
        o += mode([place(k, (X + dx, Y + dy, z), (12, 8 * i, 0)) for k in (w if isinstance(w, list) else [w])], "fin")
        fil(o, echine([(X, Y, 452), (X + dx * .6, Y + dy * .6, z - 14), (X + dx, Y + dy, z)], 12), .8, "etoc", 3)
    # Etoile au creux de la main
    for k, (r1, r2) in enumerate(((15, 4), (10, 3))):
        S = [(math.cos(i * TAU / 8 + k * TAU / 8) * (r1 if i % 2 == 0 else r2), math.sin(i * TAU / 8 + k * TAU / 8) * (r1 if i % 2 == 0 else r2)) for i in range(8)]
        d = []
        decoupe(d, S, 3.4 - k, "etoc", (0, 0, -1.7 + k * .5))
        o += pose(d, (72, 44, 322), (90, 0, 90))
    # Offrandes : cierges, crane
    for i in range(11):
        b = math.radians(-52 + i * 10.4 + g.normal() * 1.4)
        r = 90 if i % 2 else 80
        z = 19 if r > 86 else 37
        x, y, rr, h = math.cos(b) * r, math.sin(b) * r, g.uniform(2.6, 3.6), g.uniform(8, 17)
        o += mode(H.bougie((x, y, z), rr, h, 10380 + i), "img")
        o.append(mode(place(lathe([(rr * 1.6, 0), (rr, 3), (rr, h), (.01, h + rr * 2.2)], 6, M["wax"], smooth=False, cap=False), (x, y, z)), "lo"))
    o.append(mode(H.crane((70, -40, 46), .95, (0, 0, 55), seed=5), "fin"))
    for q in o:
        if "m" not in q:
            mode(q, "img")
    rendre(o, "TourEtoile", 8200, 2048, (195, 195, 540), .74, dist=1080, cible=(0, 0, 262), touche=3.0, maille=2.2, saillie=5.6)


def coeur_lumiere(o, c, s, seed):
    """Coeur de lumiere : pelote de fils d'etoilite serree, sombre au creux des fils, pointe vers le bas."""
    g = rng(seed)
    L = []

    def forme(h, e_):
        v = Vol((-18, -22, -28), (18, 22, 22), h)
        for e in (-1, 1):
            v.add(limb([(0, e * 7.4, 8), (0, e * 5, -4), (0, 0, -20)], [10.4 + e_, 9 + e_, 1.6 + e_]), 5)
        return v
    v = forme(.9, 0)
    q = sculpte(v, v.D, "coeurm", seed, 5000, .8, 6, .02)
    B = Peau([q])
    L.append(mode(q, "img"))
    for i in range(46):                                      # fils enroules, par trois passages serres
        R = rot(*g.uniform(0, 360, 3))
        t = np.linspace(0, TAU, 34)
        e = g.uniform(-.55, .55)
        for k in range(3):
            P = np.stack([np.cos(t), np.sin(t), 0 * t + e + k * .085], 1) @ R.T * 24
            P = np.array([(lambda a, b: a + b * (.35 + .035 * i))(*B.pres(p)) for p in P])
            L.append(mode(teinte(tube(P, [.62] * 34, 5, M["laiton" if i % 15 == 7 else "coeurm"]), np.clip(.18 + i / 60 + g.normal() * .14, 0, 1)), "img"))
    v = forme(2.4, 1.6)
    L.append(mode(v.mesh(v.D, M["etoi"], 150), "lo"))
    o += pose(L, c, Z3, s)


def foyer():
    """Coeur du foyer : dalle ronde, atre en fer a cheval, dosseret de pierre, coeur de lumiere tenu par des fils tendus, banc, chaudron, bois. 190 x 190 x 210."""
    debut()
    g = rng(10500)
    o = []
    for i in range(14):                                      # bordure de la dalle
        q = courbe(66, 95, i * 360 / 14 + .5, (i + 1) * 360 / 14 - .5, -7, 13 + (i % 3) * .8, ("moel", "moels", "mid")[(i * 2) % 3], 10501 + i, 9, 3.2, .5, 1.2)
        o.append(mode(q, "peau"))
    for i in range(9):
        for r0, r1 in ((36, 65),):
            q = courbe(r0, r1, i * 40 + 6, (i + 1) * 40 + 5, -4, 11 + g.uniform(-.7, .7), ("moels", "moel", "sd")[i % 3], 10520 + i, 8, 2.6, .6, .8)
            o.append(mode(q, "peau"))
    o.append(mode(lathe([(.01, -5), (80, -5), (80, 9), (.01, 9)], 32, M["terre"]), "peau"))
    # Atre en fer a cheval, ouvert vers +X ; centre recule
    cx = -20
    for z0, z1, R, k in ((8, 33, 48, 0), (33, 54, 45, .5)):
        n = 10
        for i in range(n):
            a = (i + k) * 360 / n
            d = abs(math.remainder(a, 360))
            if d < (40 if z0 < 30 else 58):
                continue
            q = block(23, TAU * R / n - .5, z1 - z0 - .3, 10540 + i + int(k * 40), M[("moel", "moels", "mid")[(i + int(k * 2)) % 3]], 9, 1.25)
            o.append(mode(place(q, (cx + math.cos(math.radians(a)) * (R - 11), math.sin(math.radians(a)) * (R - 11), z0), (0, g.normal() * 2, a)), "peau"))
    # Dosseret : deux montants cintres et une clef percee d'un chas
    for s in (-1, 1):
        K = [(-60, s * 50, 8, 34, 30), (-61, s * 48, 52, 31, 28), (-60, s * 43, 92, 28, 26), (-57, s * 34, 128, 26, 25), (-53, s * 20, 158, 25, 24)]
        for i, (x, y, z, w, d) in enumerate(K):
            a = (0, 5, 11, 22, 40)[i] * s
            q = bloc(w, d, 42, 10560 + i + 6 * (s > 0), ("moels", "moel", "mid", "moel", "moels")[i], 9, 4, 1.4)
            o.append(mode(place(q, (x, y, z), (a, 0, 0)), "peau"))
            if i:                                            # joints agrafes de fil
                for e in (-.22, .24):
                    p = np.array((x + w / 2 - .5, y + e * d, z + 1))
                    o.append(mode(teinte(tube(echine([p + (-1.5, -2, -8), p + (1.0, -1, -6), p + (1.2, 1, 6), p + (-1.5, 2, 8)], 10), [1.1] * 10, 6, M["etoc"]), .6), "img"))
    v = Vol((-24, -30, 0), (24, 30, 46), 1.4)
    F = np.maximum(np.sqrt((v.Y / 1.0) ** 2 + ((v.Z - 20) * 1.05) ** 2) - 22, np.abs(v.X) - 12)
    F = np.maximum(F, -((np.sqrt((v.Y / 6.5) ** 2 + ((v.Z - 21) / 13) ** 2) - 1) * 6.5))
    o.append(mode(place(sculpte(v, F, "moel", 10580, 7000, .8, 10, .7), (-51, 0, 168)), "peau"))
    t = np.linspace(0, TAU, 33)
    for x in (-38, -64):
        o.append(mode(tube(np.stack([0 * t + x, np.cos(t) * 8.6, 189 + np.sin(t) * 15], 1), [1.6] * 33, 7, M["laiton"]), "img"))
        for b in np.linspace(0, TAU, 16, endpoint=False):    # rayons graves autour du chas
            c, s = math.cos(b), math.sin(b)
            o.append(mode(tube([(x - .4, c * 12, 189 + s * 17), (x + (.7 if x > -50 else -1.6), c * 14, 189 + s * 18.4), (x - .4, c * 17, 189 + s * 20)], [.4, .9, .3], 5, M["void" if int(round(b * 8 / math.pi)) % 2 else "laiton"]), "img"))
    # Feu : cendres, buches, braises
    lit_braises(o, 33, 9, 20, 10590, 46, (4, 9), c=(cx, 0))
    for i, (a, L_) in enumerate(((20, 38), (140, 30), (255, 32), (315, 40))):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        buche(o, (cx + c * L_, s * L_, 14), (cx - c * 7, -s * 7, 31), 5.6, 10600 + i, .6, ("wood", "grise", "poutre", "wood")[i])
    coeur_lumiere(o, (cx, 0, 86), 1.45, 10610)
    # Fils tendus : du coeur vers la clef et vers six aiguilles plantees
    C0 = np.array((cx, 0, 88.0))
    fil(o, [C0 + (0, 0, 16), (-51, 0, 186)], 1.3, "etoc", 3)
    for s in (-1, 1):
        fil(o, [C0 + (0, s * 14, 10), (-52, s * 38, 128)], 1.1, "etoc", 3)
        for x, y, h in ((78, s * 40, 78), (44, s * 74, 66), (6, s * 86, 58)):
            if s > 0 and x < 70:
                continue                                     # le banc occupe ce cote
            d = np.array((x - cx, y, 0)) / 9.0
            q = lathe([(.1, -4), (2.0, 10), (2.8, h * .7), (4.0, h * .86), (3.0, h * .96), (.2, h + 3)], 8, M["laiton"], smooth=False)
            P = getV(q)
            P[:, 0] *= .7
            setV(q, P)
            aligne(q, (x, y, 9), (x + d[0], y + d[1], 9 + 60))
            o.append(mode(q, "fin"))
            e = np.array((x, y, 9)) + np.array((d[0], d[1], 60)) / np.linalg.norm((d[0], d[1], 60)) * h * .88
            fil(o, [C0 + (4, s * 10, -2), e], 1.0, "etoc", 3)
            o.append(mode(place(caillou(11, 10, 8, 10620 + int(x) + s, "moels", 12, 2), (x, y, 12)), "img"))
            for k in range(5):                               # tours de fil sur la tige
                b = np.linspace(0, TAU, 13)
                p = np.array((x, y, 9)) + np.array((d[0], d[1], 60)) / np.linalg.norm((d[0], d[1], 60)) * (h * .70 + k * 1.7)
                o.append(mode(tube(np.stack([p[0] + np.cos(b) * 3.6, p[1] + np.sin(b) * 3.8, p[2] + 0 * b], 1), [.9] * 13, 5, M["etoc" if k % 2 else "vin"]), "img"))
    # Banc : demi-tronc sur deux pierres, peau de bete, coussin
    for x in (-8, 44):
        o.append(mode(place(bloc(20, 24, 20, 10640 + x, "moels", 8, 3.4, 1.4), (x, 76 - abs(x - 18) * .2, 10), (0, 0, g.normal() * 8)), "peau"))
    q = rondin(o, (-26, 73, 35), (62, 73, 35), 32, 19, 10645, "chene", 9, x=(0, 1, 0), cap=(True, True), rug=1.2)
    for i in range(520):
        x, y = 26 + g.normal() * 11, 73 + g.uniform(-15, 15)
        L_ = g.uniform(5, 9)
        d = np.array((g.normal() * 2, (y - 73) * .5 + g.normal() * 1.5, -abs(y - 73) * .16))
        d = d / (np.linalg.norm(d) + 1e-6) * L_
        p = np.array((x, y, 45.2 - max(0, abs(y - 73) - 12) * .9))
        o.append(mode(teinte(tube([p, p + d * .5 + (0, 0, 2), p + d + (0, 0, .4)], [1.6, 1.3, .2], 4, M["laine" if abs(x - 26) < 5 else "grise"]), g.uniform(.1, .8)), "img"))
    o.append(bxc(1, 51, 56, 90, 43, 50, 3.0, "x", (1, 1), "laine"))                                            # epaisseur de la peau de bete
    coussin(o, (-10, 73, 48.5), (24, 24, 9), "vin", 10650, (0, -4, 12), (6, 4))
    # Chaudron pose, ecuelles, tas de bois
    tourne(o, [(.01, 11), (8, 11), (14.5, 18), (15.6, 26), (12.6, 33), (14.6, 36), (12.8, 36.4), (11, 32), (.01, 32)], "charbon", 10, (50, -50, 0), seed=10660, bosse=.8, t=.95)
    q = teinte(place(lathe([(11.4, 0), (.01, .6)], 20, M["ragout"], cap=False), (50, -50, 33)), .5)
    o.append(mode(q, "img"))
    a = np.linspace(0, math.pi, 15)
    fil(o, np.stack([50 + np.cos(a) * 14, -50 + np.sin(a) * 6, 34 + np.sin(a) * 13], 1), 1.1, "fer", 3)
    for i in range(6):
        x, z = (-14, 0, 14, -7, 7, 0)[i], (17, 17, 17, 28, 28, 39)[i]
        a, b = np.array((-34 + x * .7, -62 - x * .62, z)), np.array((-4 + x * .7, -84 - x * .1, z))
        if np.hypot(*b[:2]) > 90 or i == 0:
            b = a + (b - a) * .86
        rondin(o, a, b, 13, 12.4, 10670 + i, ("wood", "root", "grise")[i % 3], 7, x=(0, 0, 1), cap=(True, True))
    for i in range(18):                                      # points de lumiere entre les dalles
        b = i * 20 + 3
        c, s = math.cos(math.radians(b)), math.sin(math.radians(b))
        n_ = np.array((-s, c, 0))
        p = np.array((c * 65.5, s * 65.5, 12))
        o.append(mode(tube([p - (c * 6, s * 6, 1), p + (0, 0, 2.2), p + (c * 6, s * 6, -1)], [1.0, 1.4, 1.0], 5, M["etoc"]), "img"))
    for q in o:
        if "m" not in q:
            mode(q, "img")
    rendre(o, "Foyer", 6800, 2048, (190, 190, 210), .66, dist=620, cible=(0, 0, 76), touche=2.6, maille=1.9, saillie=3.2)


def balise():
    """Balise de couture : deux montants de pierre courbes, voile de nuit dechire sur une lentille de lumiere, recousu, grande aiguille en travers. 190 x 190 x 270."""
    debut()
    g = rng(10700)
    o = []
    for z0, z1, ra, rb, n, k in ((-7, 14, 58, 95, 13, 0), (12, 26, 30, 74, 10, .5)):
        for i in range(n):
            q = courbe(ra, rb, (i + k) * 360 / n + .5, (i + k + 1) * 360 / n - .5, z0, z1 + g.uniform(-.6, .8), ("noire", "moels", "noires")[(i * 2 + int(k * 2)) % 3], 10701 + i + int(k * 40), 9, 3.2, .5, 1.2)
            o.append(mode(q, "peau"))
    o.append(mode(lathe([(.01, -5), (60, -5), (60, 23), (.01, 23)], 32, M["noires"]), "peau"))
    # Montants : voussoirs qui montent en ogive
    axe = echine([(0, 70, 16), (0, 75, 70), (0, 72, 125), (0, 58, 178), (0, 32, 220), (0, 6, 244)], 60)
    Lg = longueur(axe)
    for s in (-1, 1):
        m = 9
        for i in range(m):
            a, b = (np.array([np.interp(Lg[-1] * q, Lg, axe[:, k]) for k in range(3)]) for q in (i / m, (i + 1) / m))
            a, b = a * (1, s, 1), b * (1, s, 1)
            w = np.interp(i, [0, m - 1], [40, 25]) * (1.06 if i % 2 else .97)
            q = bloc(w, w * .86, float(np.linalg.norm(b - a)) + 1.5, 10740 + i + 12 * (s > 0), ("noire", "noires", "mid")[(i + (s > 0)) % 3], 9, 4, 1.5)
            o.append(mode(aligne(q, a, b, XX), "peau"))
            if i:                                            # agrafes de fil sur les joints
                d = (b - a) / np.linalg.norm(b - a)
                e = np.cross(d, XX)
                for x in (-1, 1):
                    for y in (-.22, .22):
                        p = a + XX * x * (w * .52) + e * y * w
                        o.append(mode(tube(echine([p - d * 8 - XX * x * 2, p - d * 6 + XX * x * 1.6, p + d * 6 + XX * x * 1.6, p + d * 8 - XX * x * 2], 10), [1.5] * 10, 6, M["etoc"]), "img"))
        for j in range(5):                                   # cornes de pierre au dos du montant
            q = 12 + j * 9
            p, d = axe[q] * (1, s, 1), (axe[q + 1] - axe[q - 1]) * (1, s, 1)
            d /= np.linalg.norm(d)
            n_ = np.cross(d, XX) * s
            n_ *= np.sign(n_[1] * s + n_[2] * .6)
            h = (15, 21, 25, 22, 16)[j]
            b = p + n_ * (14 + h) + d * 9
            b[1] = np.clip(b[1], -94, 94)
            prisme(R := [], p + n_ * 10, b, 7, 2.2, 10770 + j + 6 * (s > 0), "noires", 5, x=XX)
            o += mode(R, "fin")
    # Voile : nappe en ogive ; au milieu la dechirure laisse voir la lumiere
    lar = lambda z: np.interp(z, axe[:, 2], axe[:, 1]) - 12
    fente = lambda z: 33 * np.sin(np.clip((z - 34) / 166, 0, 1) * math.pi) ** .8 * (1 + .10 * np.sin(z * .31) + .07 * np.sin(z * .83 + 1))
    for sx in (-1, 1):
        for s in (-1, 1):
            def f(u, v):                                     # u : du montant a la dechirure, v : de bas en haut
                z = 25 + v * 204
                y0, y1 = np.maximum(lar(z), .6), fente(z)
                y1 = np.minimum(y1, y0 - .5)
                y = y0 + (y1 - y0) * u
                x = sx * (2.0 + 3.4 * np.sin(u * math.pi * .5) + (2.2 * np.sin(v * 26 + u * 3) + 1.4 * np.sin(v * 11 + 2)) * u * np.clip((y0 - y1) / 20, 0, 1)) + 1.6 * np.sin(v * 7)
                return x, s * y, z
            sig = lambda u, v: np.where(u > .965, 1, 0)
            drap(o, f, ("petro", "etoc"), 40, 150, 3, 11, (sx, 0, 0), k=sig, t=lambda u, v: .30 + .30 * np.sin(v * 26 + u * 3) - .2 * u)

        def f2(u, v):
            z = 34 + v * 166
            return sx * (1.0 + 1.2 * np.sin(v * math.pi) * np.sin(u * math.pi)) + 0 * u, (u * 2 - 1) * (fente(z) + 3), z

        def lum(u, v):
            r = np.abs(u * 2 - 1)
            w = fbm(np.stack([u * 3, v * 9, 0 * u + sx], -1).reshape(-1, 3), 4, 10790, ridged=True).reshape(u.shape)
            return np.clip(1.02 - 1.15 * r ** 1.3 - .55 * np.abs(v - .5) + .9 * (w - .55), 0, 1)
        drap(o, f2, "nuee", 40, 110, 3, 7, (sx, 0, 0), t=lum)
        # Etoiles et fils dans la lumiere
        for i in range(12):
            z = 60 + i * 11.4 + g.normal() * 3
            y = g.uniform(-.55, .55) * float(fente(np.array(z)))
            o.append(mode(place(ico(1, M["etoi"]), (sx * 3.0, y, z), s=g.uniform(1.0, 2.2)), "img"))
        # Points de couture en travers de la dechirure
        for i, z in enumerate((44, 56, 166, 176, 186, 196, 206)):
            w = float(min(fente(np.array(z)) + 9, lar(z) - 3))
            e = 4 if i % 2 else -4
            fil(o, echine([(sx * 5, -w, z - e), (sx * 9.5, -w * .5, z - e * .4), (sx * 10, w * .5, z + e * .4), (sx * 5, w, z + e)], 14), 1.7, "etoc", 4, .3)
            for q in (-1, 1):
                L = []
                oeillet(L, (sx * 6.0, q * w, z + q * e), (sx, 0, 0), 2.4, "laiton")
                o += L
    # Grande aiguille en travers du sommet, son fil retombe
    a, b = np.array((44, -58, 188.0)), np.array((-34, 44, 262.0))
    Ln = float(np.linalg.norm(b - a))
    q = lathe([(.1, 0), (2.4, 12), (4.0, 40), (5.0, Ln * .62), (6.8, Ln * .82), (6.2, Ln * .92), (3, Ln * .985), (.2, Ln)], 12, M["argent"])
    P = getV(q)
    P[:, 0] *= 1 + .5 * np.exp(-((P[:, 2] - Ln * .87) / 14) ** 2)
    P[:, 1] *= .78
    setV(q, P)
    o.append(mode(aligne(q, a, b, (0, 0, 1)), "fin"))
    ch = a + (b - a) * .87
    d = (b - a) / Ln
    o.append(mode(aligne(place(ico(2, M["void"]), s=(2.6, 5.6, 7.6)), ch, ch + d, (0, 0, 1)), "img"))
    K = echine([tuple(ch + (4, -6, 4)), tuple(ch), tuple(ch + (-6, 8, -2)), (-46, 62, 214), (-40, 78, 160), (-30, 84, 90), (-34, 76, 34), (-52, 56, 18), (-66, 24, 17), (-70, -12, 16)], 90)
    cable(o, K, 2.6, 10800, "etoc", 2, 16, 4, .4)
    # Clef d'ogive : etoile de bronze
    for x in (-1, 1):
        S = [(math.cos(i * TAU / 16 + TAU / 4) * (21 if i % 4 == 0 else 13 if i % 2 == 0 else 6), math.sin(i * TAU / 16 + TAU / 4) * (21 if i % 4 == 0 else 13 if i % 2 == 0 else 6)) for i in range(16)]
        L = []
        decoupe(L, S, 4, "laiton")
        L.append(mode(place(ico(2, M["etoc"]), (0, 0, 4), s=(5, 5, 3)), "img"))
        o += pose(L, (x * 13, 0, 244), (90, 0, 90 * x))
    q = bloc(30, 40, 38, 10810, "noire", 11, 4, 1.8)         # clef : un coin plus large en haut, dos en batiere
    P = getV(q)
    P[:, 1] *= .62 + .42 * np.clip(P[:, 2] / 38, 0, 1)
    P[:, 2] -= np.clip(P[:, 2] - 24, 0, 20) * (np.abs(P[:, 1]) / 22) ** 1.5 * .9
    setV(q, P)
    o.append(mode(place(net(q, 27), (0, 0, 228)), "peau"))
    # Sol : cercle de points lumineux et cierges
    for i in range(20):
        c, s = math.cos(i * TAU / 20), math.sin(i * TAU / 20)
        p = np.array((c * 76, s * 76, 14.5))
        o.append(mode(tube([p - (c * 6, s * 6, 1), p + (0, 0, 2.4), p + (c * 6, s * 6, -1)], [1.1, 1.6, 1.1], 5, M["etoc"]), "img"))
    for i, (x, y, z) in enumerate(((56, -44, 24), (62, -32, 24), (80, -30, 13), (52, 48, 24), (74, 46, 13), (84, 26, 13))):
        rr, h = g.uniform(2.6, 3.6), g.uniform(9, 17)
        o += mode(H.bougie((x, y, z), rr, h, 10820 + i), "img")
        o.append(mode(place(lathe([(rr * 1.6, 0), (rr, 3), (rr, h), (.01, h + rr * 2.2)], 6, M["wax"], smooth=False, cap=False), (x, y, z)), "lo"))
    for q in o:
        if "m" not in q:
            mode(q, "img")
    rendre(o, "Balise", 6800, 2048, (190, 190, 270), .62, dist=740, cible=(0, 0, 118), touche=2.8, maille=2.0, saillie=3.4)


def autelfils():
    """Autel des fils : metier a tisser de pierre sur deux marches, chaine de lumiere, etoffe a demi tissee, table d'offrande, cinq bobines vides en arc. 290 x 290 x 190."""
    debut()
    g = rng(10900)
    o = []

    def marche(E, z0, z1, n, seed, prof=34):                 # marche carree a coins casses
        for k in range(4):
            L = []
            J = np.linspace(-E + 22, E - 22, n + 1)
            J[1:-1] += g.uniform(-4, 4, n - 1)
            for i, (a, b) in enumerate(zip(J, J[1:])):
                q = bloc(prof, b - a - .6, z1 - z0, seed + k * 10 + i, ("moels", "noire", "mid", "moel")[(i * 3 + k) % 4], 9, 3.6, 1.6)
                L.append(mode(place(q, (E - prof / 2, (a + b) / 2, z0)), "peau"))
            hb = z1 - z0 + (17 if E > 130 else 3)            # borne d'angle, effilee, clou de laiton
            q = bloc(33, 33, hb, seed + 60 + k, "noires", 9, 4, 1.8)
            P = getV(q)
            P[:, :2] *= (1 - .30 * np.clip((P[:, 2] - (z1 - z0) + 4) / 20, 0, 1))[:, None]
            setV(q, P)
            L.append(mode(place(net(q, 27), (E - 16.6, E - 16.6, z0)), "peau"))
            if E > 130:
                S = [(math.cos(i * TAU / 8) * (8.4 if i % 2 == 0 else 2.6), math.sin(i * TAU / 8) * (8.4 if i % 2 == 0 else 2.6)) for i in range(8)]
                decoupe(L, S, 1.6, "laiton", (E - 16.6, E - 16.6, z0 + hb - .6), lo=False)
            o.extend(pose(L, Z3, (0, 0, 90 * k)))
    marche(145, -7, 15, 5, 10901)
    marche(112, 12, 30, 4, 10980, 40)
    o.append(mode(place(taille(250, 250, 14, 10960, M["moels"], 12, 2, 0, 0), (0, 0, -3)), "peau"))
    for i in range(5):                                       # dallage du haut
        for j in range(5):
            w = 31
            q = taille(w - .8, w - .8, 14, 11000 + i * 5 + j, M[("moels", "noires", "sd", "moel")[(i * 2 + j * 3) % 4]], 7, 1.8, .8, .4)
            o.append(mode(place(q, (-62 + i * w, -62 + j * w, 14.6 + g.uniform(-.6, .8)), (0, 0, g.normal() * .6)), "peau"))
    # Metier : deux piliers a pans, linteau, traverse basse
    X = -44
    for s in (-1, 1):
        for i, (z0, z1, w) in enumerate(((26, 58, 42), (58, 92, 33), (92, 126, 31), (126, 158, 33))):
            q = bloc(w, w, z1 - z0 + .6, 11040 + i + 5 * (s > 0), ("noires", "noire", "mid", "noire")[i], 10, 6, 1.6)
            o.append(mode(place(q, (X, s * 86, z0), (0, 0, g.normal() * 2)), "peau"))
        q = lathe([(.1, 0), (2.4, 10), (3.6, 30), (2.0, 46), (.1, 50)], 8, M["laiton"], smooth=False)       # aiguilles dressees sur les piliers
        for y, h in ((0, 1.0), (-9, .72), (9, .72)):
            k = copy(q)
            place(k, s=(1, 1, h))
            o.append(mode(aligne(k, (X + 1, s * 86 + y, 156), (X + 1, s * 86 + y * 1.8, 170)), "fin")) if False else o.append(mode(place(k, (X, s * 96 + y * .8, 140), (-s * 0 + y * 1.1, 0, 0)), "fin"))
        a = np.linspace(0, 2.6 * TAU, 80)
        cable(o, np.stack([X + np.cos(a) * 19.4, s * 86 + np.sin(a) * 19.4, 98 + a * 1.4], 1), 2.2, 11060 + s, "etoc", 2, 14, 4, .3)
    q = bloc(38, 206, 30, 11070, "noire", 22, 6, 2.2)
    P = getV(q)
    P[:, 2] += -.0009 * P[:, 1] ** 2 * (P[:, 2] > 15) + 0
    setV(q, P)
    o.append(mode(place(net(q, 27), (X, 0, 157)), "peau"))
    for s in (-1, 1):                                        # frise de points sur le linteau, chas central
        for i in range(12):
            y = -82 + i * 15
            if abs(y) < 14:
                continue
            o.append(mode(tube([(X + s * 18.6, y - 5, 166), (X + s * 21, y, 171), (X + s * 18.6, y + 5, 176)], [1.3, 1.7, 1.3], 6, M["laiton"]), "img"))
        t = np.linspace(0, TAU, 33)
        o.append(mode(tube(np.stack([0 * t + X + s * 20, np.cos(t) * 8, 171 + np.sin(t) * 11], 1), [1.9] * 33, 7, M["laiton"]), "img"))
        o.append(mode(place(ico(3, M["etoc"]), (X + s * 18, 0, 171), s=(3, 5, 8)), "img"))
    rondin(o, (X + 4, -72, 42), (X + 4, 72, 42), 14, 14, 11080, "chene", 8, x=(1, 0, 0), cap=(False, False))     # ensouple basse
    # Chaine et etoffe
    A, B = np.array((X, 0, 158.0)), np.array((X + 10, 0, 44.0))
    for i in range(44):
        y = -66 + i * 132 / 43
        e = 1.2 if i % 2 else -1.2
        a, b = A + (e, y, 0), B + (e, y, 0)
        L_ = teinte(tube([a, (a + b) / 2 + (e, 0, 0), b], [.95] * 3, 5, M["etoc" if i % 3 else "soiev"]), g.uniform(.3, 1))
        o.append(mode(L_, "img"))
    for sx in (-1, 1):
        k0 = lambda y: .46 + .07 * np.sin(y / 13.0) + .05 * np.sin(y / 5.0 + 1)                              # haut du tissage, irregulier
        f = lambda u, v: tuple((B[i] + (A[i] - B[i]) * v * k0((u - .5) * 134)) + ((u - .5) * 134 if i == 1 else 0) + (sx * (1.7 + .5 * np.sin(v * 90) + 1.2 * np.sin(u * 9 + v * 3)) if i == 0 else 0) + 0 * u for i in range(3))

        def mo(u, v):
            y, z = (u - .5) * 134, v * 56
            q = np.zeros(u.shape, int)
            q = np.where((np.abs(np.mod(y, 34) - 17) + np.abs(z - 30) * .9) < 13, 1, q)
            q = np.where((np.abs(np.mod(y, 34) - 17) + np.abs(z - 30) * .9) < 7, 2, q)
            q = np.where((z < 7) | (np.abs(z - 50) < 2.4), 2, q)
            q = np.where((z > 9) & (z < 12), 1, q)
            return np.where(np.abs(y) > 61, 1, q)
        drap(o, f, ("petro", "ocre", "etoc"), 150, 80, 9, 3, (sx, 0, 0), k=mo, t=lambda u, v: .4 + .2 * np.sin(v * 180))
        q = [A + (sx * .6, -67, 0), A + (sx * .6, 67, 0), B + (sx * .6, 67, 40), B + (sx * .6, -67, 40)]
        c = mesh("chaine", [tuple(p) for p in q], [(0, 1, 2, 3)], M["etoc"], False)
        if float(np.array(c.data.polygons[0].normal)[0]) * sx < 0:
            c.data.flip_normals()
        o.append(mode(c, "lo"))
        q = copy(c)
        setV(q, getV(q) - (sx * .6, 0, 0))
        q.data.materials.clear()
        q.data.materials.append(M["noires"])
        o.append(mode(teinte(q, .1), "img"))
    poutre(o, (X + 4, -78, 112), (X + 4, 78, 112), 6, 8, 11090, "os", (1, 0, 0), t=.6)                        # peigne d'os
    # Table d'offrande devant le metier
    for s in (-1, 1):
        o.append(mode(place(bloc(34, 26, 34, 11100 + s, "noires", 9, 4, 1.6), (18, s * 34, 27)), "peau"))
    q = bloc(50, 112, 13, 11104, "noire", 16, 3.4, 1.8)
    o.append(mode(place(q, (18, 0, 60)), "peau"))
    tourne(o, [(.01, 0), (7, 0), (6, 3), (12, 8), (15, 13), (13.6, 13.6), (9, 9), (.01, 8)], "laiton", 10, (18, 0, 72.6), seed=11110, bosse=.4)
    q = nappe(np.stack([*(lambda a, r: (18 + np.cos(a) * r, np.sin(a) * r, 83 + 1.6 * np.cos(a * 3 + r * .5) * (r / 12) + (12 - r) * .3))(*np.meshgrid(np.linspace(0, TAU, 40), np.linspace(.1, 12.4, 10), indexing="ij"))], -1), "etoc", t=.6)
    if getN(q)[:, 2].mean() < 0:
        q.data.flip_normals()
    o.append(mode(q, "img"))
    o.append(mode(place(lathe([(12.6, 0), (6, 1.8), (.01, 2.6)], 10, M["etoi"], cap=False), (18, 0, 82.8)), "lo"))
    L = []                                                   # ciseaux de bronze
    for s in (-1, 1):
        decoupe(L, [(0, -1.4), (26, 0), (0, 2.2), (-3, 0)], 1.2, "argent", (0, 0, .2 + .6 * (s > 0)), (0, 0, s * 9), lo=False)
        t = np.linspace(0, TAU, 21)
        c = np.array((-13, -s * 5.0, .8))
        L.append(mode(tube(c + np.stack([np.cos(t) * 5.4, np.sin(t) * 3.8, 0 * t], 1), [1.0] * 21, 6, M["laiton"]), "img"))
        L.append(mode(tube([(0, 0, .8), c + (5, s * 1.4, 0)], [1.1, 1.1], 6, M["laiton"]), "img"))
    L.append(place(bx(-18, 25, -6, 6, 0, 1.8, "laiton"), Z3))
    o += pose(L, (22, -36, 72.8), (0, 0, 74))
    q = lathe([(.1, 0), (1.3, 6), (1.8, 26), (2.4, 34), (.2, 38)], 7, M["argent"])
    o.append(mode(aligne(q, (12, 22, 74), (22, 52, 74.4)), "fin"))
    # Cinq bobines vides, en arc devant ; un filet de lumiere eteint file de chacune vers le metier
    for i, (a, r, h) in enumerate(((-74, 112, 34), (-37, 116, 27), (0, 112, 22), (37, 116, 27), (74, 112, 34))):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        x, y = c * r, s * r
        z = 28 if max(abs(x), abs(y)) < 108 else 13
        q = bloc(34, 34, h - (z - 13), 11130 + i, ("noires", "noire")[i % 2], 9, 5, 1.6)
        o.append(mode(place(q, (x, y, z - 1), (0, 0, a)), "peau"))
        zt = 13 + h - 1
        L = [lathe([(.01, 0), (13.4, 0), (15.4, 1.6), (15.4, 4.4), (12.6, 6.4), (7.6, 7.4), (6.4, 10), (6.4, 32), (7.6, 34.6), (12.6, 35.6), (15.4, 37.6), (15.4, 40.4), (13.4, 42), (4, 42), (3.4, 39), (.01, 39)], 36, M["os"])]
        P = getV(L[0])
        setV(L[0], P + getN(L[0]) * (fbm(P / (6, 6, 26) + i * 3, 4, 11140 + i) * .8)[:, None])
        net(L[0], 34)
        teinte(L[0], .35 + .1 * i)
        for zz_ in (5, 37):
            t = np.linspace(0, TAU, 37)
            L.append(tube(np.stack([np.cos(t) * 15.6, np.sin(t) * 15.6, 0 * t + zz_ - 2 + (zz_ > 9) * 4], 1), [1.1] * 37, 6, M["laiton"]))
        for j in range(3):                                   # trois tours de vieux fil casse
            t = np.linspace(0, TAU, 25)
            L.append(tube(np.stack([np.cos(t) * 7.4, np.sin(t) * 7.4, 0 * t + 14 + j * 2.0 + np.sin(t) * .8], 1), [.8] * 25, 5, M[("vin", "petro", "ocre", "bache", "laine")[i]]))
        L.append(tube(echine([(7.4, 0, 14), (11, 2, 11), (13, 3, 3), (17, 3, -9)], 10), np.linspace(.8, .3, 10), 5, M[("vin", "petro", "ocre", "bache", "laine")[i]]))
        o += mode(pose(L, (x, y, zt), (0, 0, a)), "img")
        o.append(mode(place(lathe([(14, 0), (15.8, 3), (14, 6), (6.8, 8.4), (6.8, 33), (14, 36), (15.8, 39), (14, 42), (.01, 42)], 10, M["os"], smooth=False, cap=False), (x, y, zt), (0, 0, a)), "lo"))
        k = np.linspace(0, 1, 22)                            # rigole jusqu'au metier
        p0, p1 = np.array((x - c * 18, y - s * 18)), np.array((-22.0, y * .42))
        K = np.stack([p0[0] + (p1[0] - p0[0]) * k, p0[1] + (p1[1] - p0[1]) * k + 3 * np.sin(k * 9 + i), np.where(np.maximum(np.abs(p0[0] + (p1[0] - p0[0]) * k), np.abs(p0[1] + (p1[1] - p0[1]) * k)) < 111, 30.2, 15.6)], 1)
        o.append(mode(teinte(tube(K, [1.3] * 22, 5, M["etoc"]), .3), "img"))
    # Offrandes : cranes, cierges, pelotes d'os
    o.append(mode(H.crane((30, 44, 82), 1.0, (0, 0, 70), seed=7), "fin"))
    o.append(mode(H.crane((-96, -96, 40), 1.7, (0, 0, 30), True, 9), "fin"))
    for i, (x, y, z) in enumerate(((100, -100, 14), (112, -92, 14), (94, -112, 14), (102, 100, 14), (90, 110, 14), (-100, 92, 29), (-90, 102, 29), (34, -50, 72.6), (6, 48, 72.6), (-108, 20, 14), (-112, -14, 14))):
        rr, h = g.uniform(3, 4.4), g.uniform(10, 24)
        z = z if z > 50 else (29 if max(abs(x), abs(y)) < 108 else 14)
        o += mode(H.bougie((x, y, z), rr, h, 11160 + i), "img")
        o.append(mode(place(lathe([(rr * 1.6, 0), (rr, 3), (rr, h), (.01, h + rr * 2.2)], 6, M["wax"], smooth=False, cap=False), (x, y, z)), "lo"))
    for q in o:
        if "m" not in q:
            mode(q, "img")
    rendre(o, "AutelFils", 8000, 2048, (290, 290, 190), .70, dist=900, cible=(0, 0, 66), touche=3.0, maille=2.6, saillie=4.0)


def verif():
    """Noms employes mais inconnus, avant de lancer une longue serie."""
    import builtins
    import types

    def noms(c):
        yield from c.co_names
        for k in c.co_consts:
            if isinstance(k, types.CodeType):
                yield from noms(k)
    G, moi = globals(), {}
    src = open(os.path.abspath(__file__), encoding="utf-8").read()
    for n, f in list(G.items()):
        if isinstance(f, types.FunctionType) and f.__code__.co_filename.endswith("kit_terres_a.py"):
            m = {q for q in noms(f.__code__) if q not in G and not hasattr(builtins, q) and not re.search(r"\.\s*%s\b" % q, src)}
            if m:
                moi[n] = m
    log("inconnus", moi)
    debut()
    log("matieres absentes", sorted(set(re.findall(r'"([a-z]{2,9})"', src)) & {"suie", "bache", "wax", "bone", "sider", "astre", "toile", "root", "feuil", "void", "rust", "papier", "eauv", "gaz", "os"} - set(M)))


def scene_base():
    """Une petite base meublee : poutres, pierre, sols et premiers postes, a la vue du jeu."""
    L = []
    C = {(0, j) for j in range(8)} | {(-5, j) for j in range(8)} | {(i, 0) for i in range(-5, 1)} | {(i, 7) for i in range(-5, 1)}
    po = {(0, 3)}
    murs_(L, C - po, po, "MurBois")
    L += [("PorteBois_C", 0, 300, 0), ("PorteBois_V", 0, 345, 70)]
    for i in range(-4, 0):
        for j in range(1, 7):
            L.append(("SolBois%d" % ((i * 3 + j * 5 + i * j) % 2), i * 100, j * 100, 0))
    for i in range(1, 5):
        L.append(("Chemin%d" % (i % 2), i * 100, 300, 0))
    L += [("Tapis", -250, 350, 0, 6), ("Lit", -400, 550, 0, 6), ("Etabli", -400, 250, 0, 6), ("Coffre", -400, 400, 0, 6), ("Four", -400, 100, 0, 6), ("Torche", 100, 200, 0), ("Torche", 100, 400, 0), ("Feu", 230, 560, 0)]
    C = {(0, -7), (0, -6), (0, -4), (0, -3), (-4, -7), (-4, -6), (-4, -5), (-4, -4), (-4, -3), (-1, -7), (-2, -7), (-3, -7), (-1, -3), (-2, -3), (-3, -3)}
    murs_(L, C, {(0, -5)}, "MurFort")
    L += [("PortePierre_C", 0, -500, 0), ("PortePierre_V", 0, -455, 0)]
    for i in range(-3, 0):
        for j in range(-6, -3):
            L.append(("SolPierre%d" % ((i * 3 + j * 5 + i * j) % 2), i * 100, j * 100, 0))
    for j in range(-2, 8):
        L.append(("Cloture_P", 400, j * 100, 0))
        L += [("Cloture_B", 400, j * 100, 90)] * (j < 7) + [("Cloture_B", 400, j * 100, -90)] * (j > -2)
    scene("scene_base", L, (-120, 60, 40), 1750)
    scene("scene_base_a", L, (-180, 340, 60), 1050)
    scene("scene_base_b", L, (-60, -430, 60), 1050)


def scene_tours():
    """Les six pieces maitresses a la vue du jeu, puis les postes du second groupe."""
    L = [("TourBois", -330, -420, 0), ("TourPierre", -330, -130, 0), ("TourEtoile", -330, 160, 0), ("Balise", -300, 460, 0), ("Foyer", 40, -330, 0), ("AutelFils", 60, 120, 0), ("Banniere", 0, 400, 0), ("Statue", 60, 520, 0), ("Pot", 160, 440, 0)]
    scene("scene_tours", L, (-60, 30, 90), 1650)
    L = [("Enclume", -200, -420, 0), ("Marmite", -200, -290, 0), ("Alambic", -200, -110, 0), ("Metier", -200, 120, 0), ("GrandCoffre", -200, 340, 0), ("Etagere", -210, 510, 0), ("Tonneau", 0, -430, 0), ("Tonneau", 20, -355, 40), ("Brasero", 0, -240, 0), ("Puits", 10, -40, 0), ("Epouvantail", 0, 160, 0), ("Mangeoire", 0, 330, 0), ("Nid", 20, 490, 0),
         ("Pics", 200, -400, 0), ("Pics", 200, -304, 0), ("Table", 190, -110, 0), ("Chaise", 265, -150, 0), ("Chaise", 265, -70, 60), ("Lampadaire", 200, 90, 0), ("Torche", 200, 190, 0), ("Pot", 200, 280, 0), ("Banniere", 180, 400, 0), ("Statue", 180, 520, 0)]
    scene("scene_postes", L, (0, 40, 50), 1500)


if __name__ == "__main__":
    KV.lance(globals())
