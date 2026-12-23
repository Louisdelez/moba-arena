"""Os, poids et animations des monstres des nouvelles cartes.  Meme atelier que betes.py (voir squelette.py pour le repere).

  & 'E:\\Moba Arena\\Art\\pool.ps1' -Max 1 -Timeout 400 'betes_val:gardeau'        -> SK_C_Gardeau.rig + planche A_C_Gardeau.png
  ... 'betes_val:gardeau os'      os dessines            ... 'betes_val:gardeau c=Marche+Mort gros'   quelques clips, en grand
  ... 'betes_val:mesures C_Gardeau'                      ... 'betes_val:planche'   les huit betes ensemble
"""
import json
import os
import sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from squelette import *
from betes import Deux, Quadri, balance, bosse, cle, cles, colle_a, foulee, on, pose_monde, queue, rota, suit

S = math.sin
C = math.cos

# Etiquettes portees par la couleur de sommet (canal vert, numero / 64) : a quelle partie appartient chaque sommet.
ETIQ = ["", "BRG", "BRD", "JAG", "JAD", "TETE", "ROS", "ALG", "ALD", "BARBE", "QUEUE", "MACH", "GORGE", "EP", "CAGE", "OEIL", "P1", "P2", "P3", "P4", "P5", "P6", "P7", "P8",
        "PIG", "PID", "FIX", "CRETE", "AIG", "AID", "ARG", "ARD", "AVG", "AVD", "MOUL", "AILES", "BA", "BB", "BC", "BD", "BE", "BF", "ECH", "ORG", "ORD", "LANT"]


def etiquettes(M_):
    return np.array(ETIQ, object)[np.clip(np.round(M_.C[:, 1] * 64).astype(int), 0, len(ETIQ) - 1)]


def pend(p, nom, k=.8, p_=0, y=0, r=0):
    """Une chose qui pend : elle garde l'aplomb quel que soit le mouvement du parent."""
    p.mele(nom, k, p_, y, r)


def grp(O, D):
    """Dans les groupes des os pairs, un signe remplace le nom du membre : @ -> BRG ou BRD selon le cote ; | accepte aussi le corps."""
    for i, q in enumerate(O.grp):
        if q and q[-2:] in ("_G", "_D"):
            c, q = q[-1], q[:-2]
            for a, b in D.items():
                q = q.replace(a, b + c)
            O.grp[i] = q


def tiges(W, O, k, t, base, chaine, pas=None):
    """Tiges, algues, cordes : la racine tient a `base`, le reste passe d'un os de `chaine` au suivant. t : 0 a la racine, 1 au bout."""
    L = [base] + list(chaine)
    x = np.linspace(0, 1, len(L)) if pas is None else np.asarray(pas, float)
    W[k] = 0
    for i, n in enumerate(L):
        y = np.zeros(len(L))
        y[i] = 1
        W[k, O.i(n)] += np.interp(t[k], x, y)


def bride(M_, O, W, os_, f, petit=1500, mere=None):
    """Limite l'emprise de certains os : poids multiplies par f(P), le reste rendu a leur parent. Une petite piece est jugee sur son centre."""
    inv, comp = M_.soude()
    n = np.bincount(comp)
    Q = np.stack([np.bincount(comp, M_.P[:, k]) for k in range(3)], 1) / np.maximum(n, 1)[:, None]
    P = np.where((n[comp] < petit)[:, None], Q[comp], M_.P)
    for a in os_:
        i = O.i(a)
        k = np.clip(f(P), 0, 1)
        W[:, O.i(mere) if mere else O.par[i]] += W[:, i] * (1 - k)
        W[:, i] *= k


def voisins(M_, chair, petit):
    """Pour chaque petite piece : ses sommets et les sommets de chair les plus proches de sa racine."""
    from mathutils.kdtree import KDTree
    inv, comp = M_.soude()
    n = np.bincount(comp)
    gros = (n[comp] >= petit) & chair
    ii = np.where(gros)[0]
    K = KDTree(len(ii))
    for a in ii:
        K.insert(M_.P[a], int(a))
    K.balance()
    ordre = np.argsort(comp, kind="stable")
    b = np.concatenate([[0], np.cumsum(n)])
    for c in range(len(n)):
        q = ordre[b[c]:b[c + 1]]
        if len(q) and not gros[q[0]]:
            D = [K.find(M_.P[a]) for a in q]
            o = np.argsort([d[2] for d in D])[:max(2, len(q) // 6)]
            yield q, [D[k][1] for k in o], D[o[0]][2]


def recolle(M_, W, petit=60, sauf=None, chair=None):
    """Epines, galets, ecailles... : chaque petite piece suit exactement la chair ou elle est plantee, quelle que soit son etiquette."""
    chair = np.ones(len(W), bool) if chair is None else chair
    for q, v, d in voisins(M_, chair, petit):
        if sauf is None or not sauf[q[0]]:
            W[q] = W[v].mean(0)


def detache(M_, O, W, clips, petit=60, sauf=None):
    """Controle : de combien une petite piece s'eloigne de la chair ou elle est plantee (cm), au pire de tous les clips."""
    if VITE[0]:
        return
    L = [(q, v) for q, v, d in voisins(M_, np.ones(len(W), bool), petit) if d < 6 and (sauf is None or not sauf[q[0]])]
    if not L:
        return
    A, B = np.array([q[0] for q, v in L]), np.array([v[0] for q, v in L])
    C_ = np.array([M_.P[q].mean(0) for q, v in L])
    d0 = np.linalg.norm(M_.P[A] - M_.P[B], axis=1)
    pire = np.zeros(len(L))
    ou = [""] * len(L)
    for c in clips:
        for i in range(0, c.n + 1, 2):
            X = deforme(M_, O, W, pose_a(O, c, i / c.n))[0]
            d = np.linalg.norm(X[A] - X[B], axis=1) - d0
            for k in np.where(d > pire)[0]:
                pire[k], ou[k] = d[k], c.nom
    o = np.argsort(-pire)[:4]
    log("pieces %d, plus decollees : %s" % (len(L), "  ".join("%.1f cm %s %s" % (pire[k], C_[k].round(0).tolist(), ou[k]) for k in o)))


def main_sol(p, c, bouts, zmin=3.0, a="Bras", b="Avbras", h="Main"):
    """La main ne traverse jamais le sol : si un de ses bouts (os, point au repos) descend trop, le coude plie."""
    for _ in range(2):
        z = min(p.point(n + c, q)[2] for n, q in bouts(c))
        if z < zmin:
            m = p.monde()
            A, K, F = (m[p.O.i(n + c)][1] for n in (a, b, h))
            u = unit(F - A)
            w = (K - A) - u * ((K - A) @ u)                    # le coude garde son cote
            w = w if np.linalg.norm(w) > .5 else np.array((-1.0, 0, 0))
            l1, l2 = np.linalg.norm(K - A), np.linalg.norm(F - K)
            v = F + (0, 0, zmin - z) - A
            d = float(np.clip(np.linalg.norm(v), abs(l1 - l2) + .5, (l1 + l2) * .998))
            u = unit(v)
            w = unit(w - u * (w @ u))
            q = np.clip((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1)
            K1 = A + u * l1 * q + w * l1 * math.sqrt(1 - q * q)
            ia, ib = p.O.i(a + c), p.O.i(b + c)
            Ra, Rb = m[ia][0], m[ib][0]                         # rotation la plus courte depuis la pose courante : aucune torsion
            p._oriente(ia, tourne(unit(K - A), unit(K1 - A)) @ Ra)
            p._oriente(ib, tourne(unit(F - K), unit(A + u * d - K1)) @ Rb)


def pole(p, a, but, sens=1, lat=0.0):
    """Direction du genou : toujours du meme cote de la ligne hanche-cheville, meme quand le pied remonte derriere. Le genou ne se retourne jamais."""
    v = unit(np.asarray(but, float) - p.monde()[p.O.i(a)][1])
    return np.array((-v[2] * sens, lat, v[0] * sens))


def rabote(x, lim, e):
    """x plafonne a lim, avec un arrondi de largeur e."""
    return x if x <= lim - e else lim if x >= lim + e else x - (x - lim + e) ** 2 / (4 * e)


def dessous(p, a, but, r):
    """Jarret repousse sous la hanche : une patte qui revient vers l'avant se plie, elle ne passe pas a travers la hanche."""
    T = p.monde()[p.O.i(a)][1]
    v = np.asarray(but, float) - T
    return T + (v[0], v[1], rabote(v[2], -max(.4 * r, math.sqrt(max(r * r - v[0] ** 2, 0))), .2 * r))


def portee(p, a, but, l, k=.92):
    """Un bras ne se tend jamais tout a fait : le coude ne claque pas."""
    T = p.monde()[p.O.i(a)][1]
    v = np.asarray(but, float) - T
    d = max(1e-6, float(np.linalg.norm(v)))
    return T + v * rabote(d, k * l, .14 * l) / d


SOUPLES = ("Algues", "Barbe", "CrinA", "CrinB", "Queue", "Echarpe", "Herbes", "Bout", "Collier", "Roseaux", "Menton")


def brusque(Q):
    """Plus grande rotation de chaque os entre deux cles, en degres."""
    return np.degrees(2 * np.arccos(np.clip(np.abs((Q[1:] * Q[:-1]).sum(2)), 0, 1)))


def doucir(O, clips, lim=26):
    """Chaines molles qui claquent d'une cle a l'autre (passage a l'aplomb, contact du sol) : le mouvement est etale sur quelques cles."""
    for c in clips:
        Q, _ = cuis(O, c)
        g = brusque(Q).max(0)
        js = [j for j, n in enumerate(O.nom) if n.startswith(SOUPLES) and g[j] > lim]
        if not js:
            continue
        T = Q[:, js].copy()
        for _ in range(14):
            if brusque(T).max() < lim * 1.25:
                break
            if c.boucle:
                A, B = np.concatenate([T[-2:-1], T[:-1]]), np.concatenate([T[1:], T[1:2]])
            else:
                A, B = np.concatenate([T[:1], T[:-1]]), np.concatenate([T[1:], T[-1:]])
            A, B = A * np.where((A * T).sum(2) < 0, -1, 1)[..., None], B * np.where((B * T).sum(2) < 0, -1, 1)[..., None]
            T = A * .25 + T * .5 + B * .25
            T /= np.linalg.norm(T, axis=2, keepdims=True)
            for k in range(1, len(T)):
                T[k] *= np.where((T[k] * T[k - 1]).sum(1) < 0, -1, 1)[:, None]

        def f(p, u, t, f0=c.f, T=T, js=js, n=c.n):
            f0(p, u, t)
            k = min(int(u * n + 1e-6), n - 1)
            for i, j in enumerate(js):
                p.L[j] = interp(T[k, i], T[k + 1, i], u * n - k)
            p._m = None
        c.f = f
    return clips


def dit_sauts(O, clips, lim=45):
    for c in clips:
        g = brusque(cuis(O, c)[0])
        for j in np.where(g.max(0) > lim)[0]:
            k = int(g[:, j].argmax())
            log("  saut %-9s %-10s %3.0f deg cle %d/%d  %s" % (c.nom, O.nom[j], g[k, j], k, c.n, g[max(0, k - 3):k + 4, j].round(0).astype(int).tolist()))


def sauts(A):
    """Controle : rotations trop rapides et poids fautifs."""
    for a in A:
        nom, M_, O, W, clips = BETES[a]()
        W = quatre(W)
        log("sauts", nom, "poids fautifs", int((~np.isfinite(W).all(1) | (np.abs(W.sum(1) - 1) > .01)).sum()))
        dit_sauts(O, doucir(O, clips))


VITE = [False]


def raideur(M_, O, W, clips, pieds={}, e=None):
    """Controles chiffres : bas du modele, etirement des aretes, glissement des pieds pendant l'appui. pieds : os -> point au repos."""
    if VITE[0]:
        return
    T = M_.T
    E = np.unique(np.sort(np.concatenate([T[:, (0, 1)], T[:, (1, 2)], T[:, (0, 2)]]), 1), axis=0)
    L0 = np.linalg.norm(M_.P[E[:, 0]] - M_.P[E[:, 1]], axis=1)
    k = L0 > .8
    E, L0 = E[k], L0[k]
    for c in clips:
        zs, pire, X0 = [], (0, None, 0), None
        g = {n: [] for n in pieds}
        for i in range(c.n + 1):
            p = pose_a(O, c, i / c.n)
            X = deforme(M_, O, W, p)[0]
            zs.append(X[:, 2].min())
            if zs[-1] <= min(zs):
                bas = O.nom[int(np.argmax(W[int(np.argmin(X[:, 2]))]))]
            r = np.linalg.norm(X[E[:, 0]] - X[E[:, 1]], axis=1) / L0
            j = int(np.argmax(r))
            if r[j] > pire[0]:
                pire = (r[j], M_.P[E[j, 0]].round(0).tolist(), i / c.n, float(np.quantile(r, .999)), E[j, 0])
            for n in pieds:
                g[n].append(p.point(n, pieds[n]))
        s = ""
        if c.vitesse and pieds:
            for n in pieds:
                A = np.array(g[n])
                v = np.diff(A, axis=0) * IPS
                b = A[:-1, 2] < A[:, 2].min() + 1.2
                b &= A[1:, 2] < A[:, 2].min() + 1.2
                s += "  %s glisse %.0f cm/s max (appui %.0f%%)" % (n, np.abs(v[b, 0] + c.vitesse).max() if b.any() else -1, 100 * b.mean())
        log("controle %-9s bas %.1f (%s)..%.1f  etirement %.1f (99.9%% : %.1f) en %s a u=%.2f%s" % (c.nom, min(zs), bas, max(zs), pire[0], pire[3], [*pire[1], "" if e is None else e[pire[4]]], pire[2], s))


def au_sol(p, noms, sol=4.0):
    """Une chaine molle ne traverse pas le sol : chaque os trop bas se couche dessus."""
    O = p.O
    for n in noms:
        i = O.i(n)
        R, T = p.monde()[i]
        q = p.point(n)
        L = max(1e-6, float(np.linalg.norm(q - T)))
        v = (q - T) / L
        bas = float(np.clip((sol - T[2]) / L, -1, .85))
        if v[2] < bas - 1e-4:
            h = np.array((v[0], v[1], 0.0))
            h = unit(h) if np.linalg.norm(h) > .05 else np.array((1.0, 0, 0))
            p._oriente(i, tourne(v, h * math.sqrt(1 - bas * bas) + (0, 0, bas)) @ R)


class Trois:
    """Deux pattes a trois segments (jarret vers l'arriere) : sabots, serres.  boule, cheville, jarret : points au repos, cote gauche."""

    def __init__(s, O, boule, cheville, jarret, kx=.38, kz=.5, noms=("Cuisse", "Jambe", "Metat", "Pied"), kp=.7, sens=1, arriere=None, repli=0.0):
        s.O, s.b, s.a, s.j, s.kx, s.kz, s.n, s.kp = O, np.array(boule, float), np.array(cheville, float), np.array(jarret, float), kx, kz, noms, kp
        s.sens, s.repli = sens, repli                          # repli : degres par cm de lever, le jarret part en arriere au lieu de monter dans la hanche
        s.t = s.b if arriere is None else np.array(arriere, float)      # talon : appui quand la pointe est levee

    def pied(s, p, c, dx=0, dy=0, dz=0, pitch=0, ouvre=0, pm=0):
        k = 1 if c == "_G" else -1
        m = np.array((1, k, 1))
        b0, a0, j0 = (s.b if pitch >= 0 else s.t) * m, s.a * m, s.j * m
        b = b0 + (dx, dy * k, dz)
        a = b + ry(math.radians(pitch)) @ (a0 - b0)
        pm = pm + pitch * s.kp - dx * s.kx + dz * s.kz
        j_ = a + ry(math.radians(pm)) @ (j0 - a0)
        p.ik2(s.n[0] + c, s.n[1] + c, j_, pole(p, s.n[0] + c, j_, s.sens, (.16 + ouvre) * k))
        p.plat(s.n[2] + c, p=pm)
        p.plat(s.n[3] + c, p=pitch)

    def pose(s, p, **kw):
        for c in ("_G", "_D"):
            s.pied(p, c, **kw.get(c[1], {}))

    def pas(s, p, u, duty, L, h, dy=0, **kw):
        for c, d in (("_G", 0), ("_D", .5)):
            x, z, r = foulee(u - d, duty, L, h, **kw)
            s.pied(p, c, x, dy, z, r, pm=-s.repli * z)


def plantes(M_, O, W, sel, chair, t, dest, force=.92, n=6):
    """Joncs, mousses, lanieres : la racine suit la chair ou elle pousse, le bout suit un os qui balance. dest(P racine) -> nom de l'os."""
    inv, comp = M_.soude()
    q = np.where(sel)[0]
    ra = {}
    for a in q:
        c = comp[a]
        if c not in ra or t[a] < t[ra[c]]:
            ra[c] = a
    kk = list(ra)
    if not kk:
        return
    w = dict(zip(kk, epouse(M_, W, M_.P[[ra[c] for c in kk]], chair, n)))
    i = {c: O.i(dest(M_.P[ra[c]])) for c in kk}
    f = doux(t[q], .0, 1.0) * force
    for a, k in zip(q, f):
        W[a] = w[comp[a]] * (1 - k)
        W[a, i[comp[a]]] += k


def longues(M_):
    """Sommets des tiges qui courent sur le corps (leur place le long de la tige est ecrite dans l'alpha)."""
    inv, comp = M_.soude()
    m = np.full(comp.max() + 1, 9.0)
    np.minimum.at(m, comp, M_.C[:, 3])
    return m[comp] < .9


BETES = {}
VUES = {}
IMPACT = {}


def bete(f):
    BETES[f.__name__] = f
    return f


# ================================================================== 1. Gardeau
@bete
def gardeau():
    M_ = Modele("C_Gardeau")
    e, t_ = etiquettes(M_), M_.C[:, 3]
    O = Os()
    O("Racine", None, (0, 0, 0), (0, 0, 10), 1, "-")
    O("Bassin", "Racine", (-12, 0, 88), (-8, 0, 108), 42)
    O("Ventre", "Bassin", (-8, 0, 108), (-10, 0, 146), 44)
    O("Torse", "Ventre", (-10, 0, 146), (-18, 0, 200), 50)
    O("Cou", "Torse", (10, 0, 190), (34, 0, 190), 24)
    O("Tete", "Cou", (30, 0, 194), (80, 0, 200), 26, "|TETE")
    O("Machoire", "Tete", (38, 0, 178), (84, 0, 172), 12, "MACH")
    O.pair("Bras", "Torse", (0, 74, 184), (9, 102, 138), 25, "@|")
    O.pair("Avbras", "Bras", (9, 102, 138), (36, 103, 56), 22, "@")
    O.pair("Main", "Avbras", (36, 103, 56), (54, 102, 32), 17, "@")
    O.pair("Doigts", "Main", (54, 102, 32), (68, 101, 6), 10, "-")
    O.pair("Cuisse", "Bassin", (-10, 32, 84), (2, 40, 52), 27, "%|")
    O.pair("Jambe", "Cuisse", (2, 40, 52), (-8, 42, 20), 22, "%")
    O.pair("Pied", "Jambe", (-8, 42, 20), (36, 44, 8), 16, "%")
    O("Roseaux1", "Torse", (-55, 0, 214), (-62, 0, 238), 8, "-")
    O("Roseaux2", "Roseaux1", (-62, 0, 238), (-72, 0, 272), 8, "-")
    O("Lanterne", "Torse", (49, 0, 171), (49, 0, 100), 20, "CAGE")
    O("Barbe", "Machoire", (58, 0, 166), (58, 0, 130), 8, "-")
    O.pair("Algues", "Avbras", (14, 104, 120), (16, 104, 76), 8, "-")
    grp(O, {"@": "BR", "%": "JA"})
    g = e.copy()
    for a, b in (("ORG", "BRG"), ("ORD", "BRD"), ("ALG", "BRG"), ("ALD", "BRD"), ("ROS", ""), ("BARBE", "MACH")):
        g[e == a] = b
    W = poids(M_, O, g, net=2.4, lisse=9, petit=1500)
    bride(M_, O, W, ("Bras_G", "Bras_D"), lambda P: np.where((e == "") | (e == "ROS"), np.clip((np.abs(P[:, 1]) - 38) / 26, 0, 1), 1))
    for a, b in (("ORG", "Doigts_G"), ("ORD", "Doigts_D")):
        colle_a(O, W, np.where(e == a)[0], b)
    recolle(M_, W, 150, np.isin(e, ("ORG", "ORD", "ROS", "BARBE", "ALG", "ALD", "CAGE", "TETE", "MACH")), ~np.isin(e, ("ROS", "BARBE", "ALG", "ALD")))
    tiges(W, O, e == "ROS", t_, "Torse", ("Roseaux1", "Roseaux2"))
    tiges(W, O, e == "BARBE", t_, "Machoire", ("Barbe",))
    for a, c in (("ALG", "_G"), ("ALD", "_D")):                # la racine reste collee au bras, le bout pend
        k = e == a
        q = (np.clip(t_, 0, 1) ** 1.4 * .75)[k, None]
        W[k] *= 1 - q
        W[k, O.i("Algues" + c)] += q[:, 0]
    D = Deux(O, (24, 44, 0), (-8, 42, 20))

    def bouts(c):
        k = 1 if c == "_G" else -1
        return [("Doigts", (68, 114 * k, 4)), ("Doigts", (72, 101 * k, 2)), ("Doigts", (66, 88 * k, 4)), ("Main", (40, 102 * k, 30))]

    def pend_(p, u, amp, cyc=2, lev=0):
        """Ce qui flotte : roseaux, algues, barbe, lanterne."""
        for c in ("_G", "_D"):
            main_sol(p, c, bouts, 3)
        p.r("Roseaux1", p=-lev + amp * on(u, .05, cyc), r=.6 * amp * on(u, .3, cyc)).r("Roseaux2", p=-lev + 1.6 * amp * on(u, -.10, cyc), r=amp * on(u, .16, cyc))
        pend(p, "Lanterne", .4, .7 * amp * on(u, -.2, cyc), 0, .5 * amp * on(u, -.1, 1))
        pend(p, "Barbe", .6, amp * on(u, -.15, cyc))
        for c, k in (("_G", 1), ("_D", -1)):
            pend(p, "Algues" + c, .55, lev + 1.3 * amp * on(u, -.18 + .06 * k, cyc), 0, .8 * amp * on(u, .1 * k, cyc))

    def repos(p, u, t):
        b = on(u, 0, 2)
        p.d("Bassin", y=2.5 * on(u), z=-3 + 1.4 * b).r("Bassin", r=1.2 * on(u))
        p.r("Ventre", p=1.0 * b, r=-.6 * on(u)).r("Torse", p=1 - 2.2 * b, r=-1.6 * on(u, .03))
        reg = cle(u, (0, 0), (.12, 0), (.27, 20), (.45, 18), (.62, -17), (.80, -15), (.93, 0), (1, 0))
        p.r("Cou", y=reg * .4, p=1.5 * b).r("Tete", y=reg * .6, r=-reg * .25, p=2 + 1.5 * on(u, -.1, 2)).r("Machoire", p=2 + 2 * on(u, -.2, 2))
        for c, k in (("_G", 1), ("_D", -1)):
            p.r("Bras" + c, p=-3 + 2.5 * on(u, -.06, 2), r=-1.5 * k * (1 + b)).r("Avbras" + c, p=-5 - 3 * on(u, -.1, 2)).r("Main" + c, p=6 + 3 * on(u, -.16, 2))
            p.r("Doigts" + c, p=8 + 10 * bosse(u, *( (.2, .28, .34, .44) if k > 0 else (.66, .74, .80, .90))))
        pend_(p, u, 3.0)
        D.pose(p)

    def pas(duty, L_, h, z, amp, pen):
        def f(p, u, t):
            w, c_ = on(u, .02), C(TAU * u)
            choc = max(0, C(2 * TAU * (u - .10))) ** 2            # le poids tombe juste apres la pose
            p.d("Bassin", y=9 * amp * w, z=z + 5 * amp * C(2 * TAU * (u - .33)), x=2 * amp * on(u, .1, 2)).r("Bassin", r=5.5 * amp * w, y=-6 * amp * c_, p=pen * .4)
            p.r("Ventre", r=-3 * amp * w, y=4 * amp * c_, p=pen * .3 + 2 * choc).r("Torse", r=-7 * amp * on(u, -.01), y=9 * amp * C(TAU * (u - .03)), p=pen * .3 + 3 * choc)
            p.r("Cou", y=-4 * amp * c_, p=-2 * choc).r("Tete", y=-4 * amp * c_, r=4 * on(u, -.08), p=-pen * .6 + 4 * C(2 * TAU * (u - .18))).r("Machoire", p=3 + 5 * choc)
            for c, k in (("_G", 1), ("_D", -1)):
                m = C(TAU * (u - .06)) * k                        # le bras oppose a la jambe, en retard
                m2 = C(TAU * (u - .13)) * k
                p.r("Bras" + c, p=-2 + 17 * amp * m, r=(-5 - 3 * w * k) * k).r("Avbras" + c, p=-14 * amp ** .5 - 9 * amp * max(0, -m2) - 3).r("Main" + c, p=12 + 12 * amp * m2).r("Doigts" + c, p=16 + 8 * m2)
            pend_(p, u, 5 * amp, 2, 3 * amp)
            D.pas(p, u, duty, L_, h, talon=16, avant=-10)
        return f

    def poing(k):
        """Un seul bras : il le leve tres haut, tout le corps bascule, puis il l'abat."""
        c, o = ("_G", "_D") if k > 0 else ("_D", "_G")

        def f(p, u, t):
            a = cle(u, (0, 0), (.26, 1), (.32, .96), (.40, 0), (1, 0))
            d = cle(u, (0, 0), (.28, -.12), (.40, 1), (.47, .93), (.62, .90), (1, 0))
            tr = 2.2 * S(TAU * u * 9) * bosse(u, .39, .41, .43, .60)
            p.d("Bassin", x=-12 * a + 15 * d, y=-7 * k * a, z=-2 * a - 16 * d + tr).r("Bassin", p=-6 * a + 9 * d, y=(-11 * a + 9 * d) * k)
            p.r("Ventre", p=-8 * a + 12 * d, y=(-10 * a + 9 * d) * k).r("Torse", p=-12 * a + 22 * d, y=(-20 * a + 20 * d) * k, r=(9 * a - 7 * d) * k)
            p.r("Cou", y=(14 * a - 12 * d) * k, p=4 * a - 9 * d).r("Tete", y=(16 * a - 14 * d) * k, p=8 * a - 16 * d + tr).r("Machoire", p=16 * a + 10 * d)
            p.r("Bras" + c, p=-132 * a - 60 * d, r=(-16 * a + 8 * d) * k).r("Avbras" + c, p=-38 * a - 6 * d).r("Main" + c, p=-20 * a + 14 * d).r("Doigts" + c, p=62 * max(a, d))
            p.r("Bras" + o, p=24 * a + 6 * d, r=(14 * a + 8 * d) * k).r("Avbras" + o, p=-18 * a - 24 * d).r("Main" + o, p=10 * a)
            pend_(p, u, 3, 2, 8 * a - 12 * d)
            D.pose(p, **{o[1]: dict(dx=-9 * bosse(u, .02, .2, .75, 1)), c[1]: dict(dx=20 * bosse(u, .24, .39, .72, 1), dz=12 * bosse(u, .24, .31, .32, .39), pitch=0)})
        return f

    def ecrase(p, u, t):
        """Les deux bras ensemble, comme un pan de berge qui tombe."""
        a = cle(u, (0, 0), (.28, 1), (.33, .97), (.40, 0), (1, 0))
        d = cle(u, (0, 0), (.30, -.12), (.40, 1), (.48, .94), (.64, .91), (1, 0))
        tr = 2.8 * S(TAU * u * 9) * bosse(u, .39, .41, .43, .62)
        p.d("Bassin", x=-16 * a + 15 * d, z=2 * a - 22 * d + tr).r("Bassin", p=-9 * a + 14 * d).r("Ventre", p=-12 * a + 16 * d).r("Torse", p=-19 * a + 27 * d)
        p.r("Cou", p=8 * a - 14 * d).r("Tete", p=10 * a - 24 * d + tr).r("Machoire", p=22 * a + 14 * d)
        for c, k in (("_G", 1), ("_D", -1)):
            p.r("Bras" + c, p=-140 * a - 58 * d, r=(6 * a + 9 * d) * k).r("Avbras" + c, p=-30 * a - 4 * d).r("Main" + c, p=-22 * a + 12 * d).r("Doigts" + c, p=60 * max(a, d))
        pend_(p, u, 3, 2, 10 * a - 14 * d)
        D.pose(p, G=dict(dx=-8 * bosse(u, .02, .2, .75, 1)), D=dict(dx=-8 * bosse(u, .02, .2, .75, 1)))

    def mort(p, u, t):
        """Les genoux cedent, il tombe a genoux, puis le tas de pierres s'affaisse en avant."""
        a = cle(u, (0, 0), (.10, .10), (.36, 1), (1, 1))          # a genoux
        r1 = bosse(u, .34, .38, .40, .50)
        b = cle(u, (.40, 0), (.50, .10), (.70, 1), (.76, .965), (.82, 1), (1, 1))      # affaissement
        q = S(TAU * u * 7) * bosse(u, .02, .1, .2, .36)
        p.d("Bassin", x=-6 * a + 6 * b, z=-40 * a + 2.5 * r1 - 5 * b, y=3 * q).r("Bassin", p=-8 * a + 26 * b, r=3 * q)
        p.r("Ventre", p=8 * a + 8 * b, r=2 * q).r("Torse", p=10 * a + 12 * b - 5 * r1, r=13 * b, y=-9 * b)
        p.r("Cou", p=12 * a - 6 * b).r("Tete", p=16 * a - 20 * b, r=26 * b, y=16 * b).r("Machoire", p=10 * a - 2 * b)
        for c, k in (("_G", 1), ("_D", -1)):
            v = cle(u, (.44 + .03 * k, 0), (.70 + .03 * k, 1), (1, 1))
            p.r("Bras" + c, p=-16 * a - 34 * v, r=(-6 * a - 34 * v) * k).r("Avbras" + c, p=-14 * a - 26 * v).r("Main" + c, p=16 * a - 18 * v).r("Doigts" + c, p=20 * a - 20 * v)
        D.pose(p, G=dict(dx=-30 * a, dz=2 * a, pitch=52 * a, ouvre=.25 * a), D=dict(dx=-34 * a, dz=2 * a, pitch=54 * a, ouvre=.25 * a))
        pend_(p, u, 4 * (1 - b), 2, 10 * bosse(u, .45, .55, .62, .8))
    clips = [Clip("Repos", 5.0, repos), Clip("Marche", 1.35, pas(.64, 56, 15, -9, 1, 5), vitesse=56 / .64 / 1.35), Clip("Course", .80, pas(.50, 78, 24, -8, 1.35, 16), vitesse=78 / .50 / .80),
             Clip("Attaque", 1.15, poing(-1), False), Clip("Attaque2", 1.3, ecrase, False), Clip("Mort", 2.2, mort, False)]
    raideur(M_, O, W, clips, {"Pied_G": (24, 44, 0), "Pied_D": (24, -44, 0)})
    detache(M_, O, W, clips, 150, np.isin(e, ("ROS", "BARBE", "ALG", "ALD")))
    return "C_Gardeau", M_, O, W, clips


# ================================================================== 2. Roncier
@bete
def roncier():
    M_ = Modele("C_Roncier")
    e, t_ = etiquettes(M_), M_.C[:, 3]
    O = Os()
    O("Racine", None, (0, 0, 0), (0, 0, 10), 1, "-")
    O("Bassin", "Racine", (-14, 0, 106), (-9, 0, 122), 34)
    O("Ventre", "Bassin", (-9, 0, 122), (-3, 0, 150), 34)
    O("Torse", "Ventre", (-3, 0, 150), (-8, 0, 200), 46)
    O("Crin", "Torse", (-28, 0, 216), (-52, 0, 244), 14)
    O("Cou", "Torse", (16, 0, 192), (48, 0, 193), 26)
    O("Tete", "Cou", (52, 0, 194), (100, 0, 172), 24, "TETE")
    O("Machoire", "Tete", (56, 0, 178), (100, 0, 152), 9, "MACH")
    O("Queue1", "Bassin", (-36, 0, 111), (-66, 2, 95), 8, "-")
    O("Queue2", "Queue1", (-66, 2, 95), (-79, 5, 62), 8, "-")
    O("Queue3", "Queue2", (-79, 5, 62), (-92, 0, 26), 8, "-")
    O.pair("Bras", "Torse", (4, 60, 182), (-9, 90, 138), 23, "@|")
    O.pair("Avbras", "Bras", (-9, 90, 138), (25, 92, 90), 17, "@")
    O.pair("Main", "Avbras", (25, 92, 90), (34, 92, 72), 14, "@")
    O.pair("Doigts", "Main", (34, 92, 73), (44, 92, 46), 10, "-")
    O.pair("Cuisse", "Bassin", (-12, 27, 106), (15, 35, 66), 27, "%|")
    O.pair("Jambe", "Cuisse", (15, 35, 66), (-22, 37, 33), 15, "%")
    O.pair("Metat", "Jambe", (-22, 37, 33), (0, 37, 14), 10, "%")
    O.pair("Pied", "Metat", (0, 37, 14), (22, 37, 4), 10, "%")
    grp(O, {"@": "BR", "%": "JA"})
    g = e.copy()
    for a, b in (("ORG", "BRG"), ("ORD", "BRD"), ("QUEUE", ""), ("PIG", "JAG"), ("PID", "JAD")):
        g[e == a] = b
    W = poids(M_, O, g, net=2.4, lisse=6, petit=1200, souple=longues(M_) & (e != "TETE"))
    bride(M_, O, W, ("Bras_G", "Bras_D"), lambda P: np.where(e == "", np.clip((np.abs(P[:, 1]) - 34) / 24, 0, 1), 1))
    bride(M_, O, W, ("Crin",), lambda P: np.clip((P[:, 2] - 214) / 20, 0, 1))
    for a, b in (("ORG", "Doigts_G"), ("ORD", "Doigts_D"), ("PIG", "Pied_G"), ("PID", "Pied_D"), ("TETE", "Tete"), ("MACH", "Machoire")):
        colle_a(O, W, np.where(e == a)[0], b)
    tiges(W, O, e == "QUEUE", t_, "Bassin", ("Queue1", "Queue2", "Queue3"))
    recolle(M_, W, 24, np.isin(e, ("ORG", "ORD", "TETE", "MACH", "PIG", "PID")))
    D = Trois(O, (16, 37, 0), (0, 37, 14), (-22, 37, 33), .30, .6)

    def bouts(c):
        k = 1 if c == "_G" else -1
        return [("Doigts", (40, 104 * k, 47)), ("Doigts", (46, 92 * k, 43)), ("Doigts", (40, 80 * k, 49))]

    def pend_(p, u, amp, cyc=2, lev=0, q=9):
        for c in ("_G", "_D"):
            main_sol(p, c, bouts, 2)
        p.r("Crin", p=-lev + amp * on(u, .05, cyc), r=.5 * amp * on(u, .3, cyc))
        for i in range(3):
            p.r("Queue%d" % (i + 1), p=lev * .8 + .4 * q * on(u, .2 - .12 * i, cyc), y=q * on(u, -.12 * i, 1))

    def repos(p, u, t):
        b = on(u, 0, 3)                                         # souffle court de bete en colere
        s_ = bosse(u, .55, .59, .62, .70)                       # il renacle
        p.d("Bassin", y=3 * on(u), z=-3 + 1.2 * b, x=1.5 * on(u, .2)).r("Bassin", r=1.6 * on(u), p=2)
        p.r("Ventre", p=1.2 * b + 2, r=-1.0 * on(u)).r("Torse", p=3 - 2.8 * b - 5 * s_, r=-1.6 * on(u, .03))
        reg = cle(u, (0, 0), (.10, 0), (.22, 24), (.38, 21), (.52, 0), (.70, 0), (.80, -20), (.92, -17), (1, 0))
        p.r("Cou", y=reg * .5, p=2.0 * b + 4).r("Tete", y=reg * .5, r=-reg * .3, p=1 + 1.5 * on(u, -.08, 3) - 9 * s_ + 14 * bosse(u, .62, .68, .70, .82)).r("Machoire", p=2 + 1.5 * b + 13 * s_)
        for c, k in (("_G", 1), ("_D", -1)):
            p.r("Bras" + c, p=4 - 3 * b, r=-4 * k - 2.0 * k * b).r("Avbras" + c, p=-10 + 3 * on(u, -.1, 3)).r("Main" + c, p=4 * on(u, -.16, 3)).r("Doigts" + c, p=14 + 9 * on(u, .1 * k, 3))
        pend_(p, u, 3)
        g_ = bosse(u, .06, .12, .13, .19)                       # un sabot gratte le sol
        r_ = cle(u, (.02, 0), (.09, 1), (.13, 1), (.22, -1.1), (.34, 0), (1, 0))
        D.pose(p, D=dict(dx=13 * r_, dz=11 * bosse(u, .02, .07, .11, .15) + 5 * bosse(u, .22, .26, .29, .34), pitch=-10 * g_ + 30 * bosse(u, .12, .2, .25, .33)))

    def pas(duty, L_, h, z, amp, pen, tal=26):
        def f(p, u, t):
            w, c_ = on(u, .02), C(TAU * u)
            choc = max(0, C(2 * TAU * (u - .09))) ** 2
            p.d("Bassin", y=6 * w, z=z + 4.5 * amp * C(2 * TAU * (u - .34)), x=2 * amp * on(u, .1, 2)).r("Bassin", r=4.0 * w, y=-8 * amp * c_, p=pen * .35)
            p.r("Ventre", r=-2.5 * w, y=6 * amp * c_, p=pen * .35 + 1.5 * choc).r("Torse", r=-6 * on(u, -.02), y=13 * amp * C(TAU * (u - .03)), p=pen * .4 + 3 * choc)
            p.r("Cou", y=-6 * amp * c_, p=4 - pen * .1 - 2 * choc).r("Tete", y=-5 * amp * c_, r=3 * on(u, -.08), p=-pen * .3 + 4 * C(2 * TAU * (u - .2))).r("Machoire", p=4 + 4 * choc + pen * .2)
            for c, k in (("_G", 1), ("_D", -1)):
                m, m2 = C(TAU * (u - .05)) * k, C(TAU * (u - .12)) * k
                p.r("Bras" + c, p=pen * -.4 + 26 * amp * m, r=(-9 - 3 * w * k) * k, y=5 * k).r("Avbras" + c, p=-22 * amp - 16 * amp * max(0, -m2)).r("Main" + c, p=8 * m2).r("Doigts" + c, p=20 + 10 * m2)
            pend_(p, u, 5 * amp, 2, 2 * pen * .3)
            D.pas(p, u, duty, L_, h, talon=tal, avant=-12)
        return f

    def cornes(p, u, t):
        """Coup de cornes : il se ramasse, tete au sol, et encorne de bas en haut."""
        a = cle(u, (0, 0), (.25, 1), (.31, .96), (.40, .1), (.50, 0), (1, 0))
        d = cle(u, (0, 0), (.27, -.08), (.40, 1), (.52, .92), (.66, .45), (1, 0))
        q = cle(u, (.30, 0), (.40, .75), (.47, 1), (.62, .5), (1, 0))               # la tete releve apres le contact
        p.d("Bassin", x=-15 * a + 24 * d, z=-15 * a - 5 * d).r("Bassin", p=14 * a + 4 * d)
        p.r("Ventre", p=13 * a + 2 * d).r("Torse", p=17 * a + 3 * d - 7 * q, r=-5 * a + 4 * d, y=-7 * a + 7 * d)
        p.r("Cou", p=17 * a + 12 * d - 27 * q, y=-6 * a + 6 * d).r("Tete", p=26 * a + 24 * d - 48 * q, r=-10 * a + 14 * q).r("Machoire", p=5 * a + 16 * q)
        for c, k in (("_G", 1), ("_D", -1)):
            p.r("Bras" + c, p=40 * a + 30 * d, r=(-16 * a - 20 * d) * k).r("Avbras" + c, p=-30 * a - 34 * d).r("Main" + c, p=-6 * a).r("Doigts" + c, p=40 * max(a, d))
        pend_(p, u, 4, 2, -10 * a + 16 * d)
        D.pose(p, G=dict(dx=24 * bosse(u, .26, .39, .74, 1), dz=10 * bosse(u, .26, .32, .33, .39)), D=dict(dx=-16 * bosse(u, .02, .18, .78, 1), dz=5 * bosse(u, .02, .09, .10, .18), pitch=18 * bosse(u, .3, .4, .6, .8)))

    def griffe(p, u, t):
        """Revers de griffes du bras droit, tout le buste tourne."""
        a = cle(u, (0, 0), (.26, 1), (.31, .95), (.40, 0), (1, 0))
        d = cle(u, (0, 0), (.28, -.1), (.40, .8), (.47, 1), (.60, .85), (1, 0))
        p.d("Bassin", x=-9 * a + 17 * d, y=-4 * a + 3 * d, z=-7 * a - 8 * d).r("Bassin", y=-14 * a + 13 * d, p=3 * d)
        p.r("Ventre", y=-13 * a + 13 * d, p=5 * d).r("Torse", y=-24 * a + 27 * d, r=7 * a - 8 * d, p=-6 * a + 14 * d)
        p.r("Cou", y=18 * a - 17 * d, p=4).r("Tete", y=20 * a - 20 * d, p=-4 * a - 4 * d, r=-6 * a).r("Machoire", p=5 + 16 * bosse(u, .2, .34, .55, .8))
        p.r("Bras_D", p=-62 * a - 58 * d, r=44 * a - 6 * d, y=-26 * a + 40 * d).r("Avbras_D", p=-46 * a - 10 * d).r("Main_D", p=-24 * a + 18 * d).r("Doigts_D", p=-14 * a + 34 * d)
        p.r("Bras_G", p=18 * a + 34 * d, r=-14 * a - 10 * d).r("Avbras_G", p=-34 * a - 30 * d).r("Doigts_G", p=30 * max(a, d))
        pend_(p, u, 4, 2, -5 * a + 8 * d)
        D.pose(p, D=dict(dx=22 * bosse(u, .26, .39, .74, 1), dz=9 * bosse(u, .26, .32, .33, .39)), G=dict(dx=-10 * bosse(u, .02, .18, .78, 1), dz=5 * bosse(u, .02, .09, .10, .18)))

    def mort(p, u, t):
        """Il se cabre, tombe a genoux, puis s'effondre sur le flanc : le tas de ronces se tasse."""
        c0 = bosse(u, .02, .12, .16, .30)
        a = cle(u, (.10, 0), (.36, 1), (1, 1))
        r1 = bosse(u, .34, .39, .41, .50)
        b = cle(u, (.42, 0), (.52, .10), (.70, 1), (.76, .955), (.83, 1), (1, 1))
        p.d("Bassin", x=-10 * c0 - 4 * a - 4 * b, y=16 * b, z=4 * c0 - 42 * a + 2.5 * r1 - 5 * b).r("Bassin", p=-10 * c0 - 8 * a + 6 * b, r=-47 * b)
        p.r("Ventre", p=-10 * c0 + 10 * a + 2 * b, r=-16 * b).r("Torse", p=-16 * c0 + 16 * a - 6 * r1 + 4 * b, r=-14 * b, y=-8 * b)
        p.r("Cou", p=-14 * c0 + 14 * a - 8 * b, y=8 * b, r=8 * b).r("Tete", p=-22 * c0 + 18 * a - 14 * b, r=10 * b, y=10 * b).r("Machoire", p=20 * c0 + 6 * a + 6 * b)
        for c, k in (("_G", 1), ("_D", -1)):
            p.r("Bras" + c, p=-30 * c0 - 14 * a - (82 if k > 0 else 40) * b, r=(-20 * c0 - 8 * a) * k + 24 * b * (k < 0)).r("Avbras" + c, p=-34 * c0 - 12 * a - 14 * b).r("Doigts" + c, p=-10 * c0 + 26 * a)
        pend_(p, u, 4 * (1 - b), 2, 8 * c0, 6 * (1 - b))
        x = dict(dx=-34 * a, dz=1 * a, pitch=62 * a, pm=10 * a)
        D.pose(p, G=x, D=dict(dx=-30 * a - 4 * b, dy=-6 * b, dz=1 * a + 2 * b, pitch=60 * a, pm=10 * a))
    clips = [Clip("Repos", 4.2, repos), Clip("Marche", 1.05, pas(.62, 66, 17, -7, 1, 8), vitesse=66 / .62 / 1.05), Clip("Course", .62, pas(.42, 78, 27, -9, 1.3, 26, 36), vitesse=78 / .42 / .62),
             Clip("Attaque", 1.0, cornes, False), Clip("Attaque2", .95, griffe, False), Clip("Mort", 1.9, mort, False)]
    raideur(M_, O, W, clips, {"Pied_G": (16, 37, 0), "Pied_D": (16, -37, 0)})
    detache(M_, O, W, clips, 24)
    return "C_Roncier", M_, O, W, clips


# ================================================================== 3. Crapaud
def autour(p, nom, axe, deg):
    """Rotation d'un os autour d'un axe quelconque."""
    i = p.O.i(nom)
    p.L[i] = p.L[i] @ rota(unit(axe), deg)
    p._m = None
    return p


@bete
def crapaud():
    M_ = Modele("C_Crapaud")
    e, t_ = etiquettes(M_), M_.C[:, 3]
    O = Os()
    O("Racine", None, (0, 0, 0), (0, 0, 10), 1, "-")
    O("Bassin", "Racine", (-62, 0, 56), (-24, 0, 66), 52)
    O("Torse", "Bassin", (-24, 0, 66), (22, 0, 74), 52, "|MACH")
    O("Tete", "Torse", (24, 0, 78), (98, 0, 78), 42, "|TETE")
    O("Machoire", "Tete", (22, 0, 56), (106, 0, 50), 20, "MACH")
    O("Gorge", "Machoire", (62, 0, 34), (66, 0, 26), 17, "MACH")
    O.pair("Joue", "Machoire", (54, 28, 36), (56, 34, 28), 15)
    for c in ("_G", "_D"):
        O.grp[O.i("Joue" + c)] = "MACH"
    O.pair("Paupiere", "Tete", (50, 40.5, 108), (60, 50, 110), 5, "-")
    O("Langue", "Tete", (20, 0, 56), (92, 0, 54), 5, "P3")
    O("Grappe", "Bassin", (-32, 0, 108), (-36, 0, 160), 20, "P4")
    O.pair("Bras", "Torse", (34, 54, 50), (16, 88, 36), 21, "@|")
    O.pair("Avbras", "Bras", (16, 88, 36), (48, 86, 11), 15, "@")
    O.pair("Main", "Avbras", (48, 86, 11), (74, 88, 3), 13, "@")
    O.pair("Cuisse", "Bassin", (-56, 44, 46), (-6, 84, 46), 28, "%|")
    O.pair("Jambe", "Cuisse", (-6, 84, 46), (-66, 84, 14), 17, "%")
    O.pair("Pied", "Jambe", (-66, 84, 14), (-28, 96, 6), 11, "%")
    O.pair("Orteils", "Pied", (-28, 96, 6), (6, 98, 3), 14, "%")
    grp(O, {"@": "BR", "%": "JA"})
    g = e.copy()
    g[np.isin(e, ("OEIL",))] = "TETE"
    W = poids(M_, O, g, net=2.2, lisse=16, petit=150)
    bride(M_, O, W, ("Bras_G", "Bras_D", "Cuisse_G", "Cuisse_D"), lambda P: np.where(e == "", np.clip((np.abs(P[:, 1]) - 40) / 26, 0, 1) * np.clip((104 - P[:, 2]) / 26, 0, 1), 1))
    recolle(M_, W, 150, np.isin(e, ("OEIL", "TETE", "MACH", "P1", "P2", "P3", "P4")), ~np.isin(e, ("OEIL", "P1", "P2", "P3", "P4")))
    for a, b in (("OEIL", "Tete"), ("TETE", "Tete"), ("P1", "Paupiere_G"), ("P2", "Paupiere_D"), ("P3", "Langue"), ("P4", "Grappe")):
        colle_a(O, W, np.where(e == a)[0], b)
    dent = (e == "MACH") & np.isin(M_.soude()[1], np.where(np.bincount(M_.soude()[1]) < 60)[0])
    colle_a(O, W, np.where(dent)[0], "Machoire")

    def patte(p, ou, c, dx=0, dy=0, dz=0, pitch=0, orteils=0):
        k = 1 if c == "_G" else -1
        m = np.array((1, k, 1))
        if ou == "AV":
            b0, a0 = np.array((60, 87, 0.0)) * m, np.array((48, 86, 11.0)) * m
            a = b0 + (dx, dy * k, dz) + ry(math.radians(pitch)) @ (a0 - b0)
            p.ik2("Bras" + c, "Avbras" + c, a, (-.8, .57 * k, .17))
            p.plat("Main" + c, p=pitch)
        else:
            b0, a0 = np.array((-28, 96, 6.0)) * m, np.array((-66, 84, 14.0)) * m      # il pivote sur la racine des orteils
            a = b0 + (dx, dy * k, dz) + ry(math.radians(pitch)) @ (a0 - b0)
            p.ik2("Cuisse" + c, "Jambe" + c, a, (.9, .4 * k, .22))
            p.plat("Pied" + c, p=pitch)
            p.plat("Orteils" + c, p=orteils)

    def pose(p, **kw):
        for ou in ("AV", "AR"):
            for c in ("_G", "_D"):
                patte(p, ou, c, **kw.get(ou + c, kw.get(ou, {})))

    def gorge(p, k):
        """La gorge gonfle : 0 au repos, 1 pleine."""
        p.d("Gorge", x=14 * k, z=-7 * k)
        for c, s in (("_G", 1), ("_D", -1)):
            p.d("Joue" + c, x=5 * k, y=17 * k * s, z=-1 * k)

    def yeux(p, k):
        for c, s in (("_G", 1), ("_D", -1)):
            autour(p, "Paupiere" + c, (-.74, .62 * s, 0) if s > 0 else (.74, .62, 0), 58 * k)

    def repos(p, u, t):
        b = on(u, 0, 2)
        gr = bosse(u, .50, .58, .66, .74)                       # il coasse
        r2 = bosse(u, .76, .80, .82, .87)
        p.d("Bassin", z=-1 + 1.0 * b + 2 * gr).r("Bassin", p=-1.5 * gr, r=.8 * on(u))
        p.r("Torse", p=-1.2 * b - 3 * gr, r=.6 * on(u, .1)).r("Tete", y=cle(u, (0, 0), (.08, 0), (.16, 9), (.36, 8), (.46, 0), (.80, 0), (.88, -7), (.96, -6), (1, 0)), p=-1 * b - 4 * gr + 2 * r2)
        p.r("Machoire", p=1.5 * gr)
        gorge(p, .14 + .12 * on(u, 0, 10) * (1 - gr) + 1.0 * gr + .35 * r2)
        yeux(p, max(bosse(u, .10, .125, .135, .17), bosse(u, .60, .66, .69, .74) * .55, bosse(u, .90, .92, .93, .96)))
        p.r("Grappe", p=1.6 * on(u, .1, 2) + 2 * gr, r=1.5 * on(u, .3))
        pose(p, AV_G=dict(dx=3 * bosse(u, .30, .33, .5, .9), dz=5 * bosse(u, .29, .32, .33, .36)))

    def bonds(T_, L_, haut, h, pi):
        def f(p, u, t):
            z = cle(u, (0, -4), (.05, -5), (.20, 7 * haut), (.35, 19 * haut), (.50, 6 * haut), (.60, -3), (.68, -5), (.82, -1), (.92, -2), (1, -4))
            nez = cle(u, (0, -2), (.05, -5), (.18, -17), (.34, -7), (.48, 7), (.60, 4), (.72, -1), (.86, -1), (1, -2)) * pi
            ch = bosse(u, .52, .60, .64, .84)
            p.d("Bassin", z=z, x=cle(u, (0, -5), (.20, 7), (.45, 5), (.62, 4), (.85, -4), (1, -5))).r("Bassin", p=nez)
            p.r("Torse", p=.25 * nez + 1 * ch).r("Tete", p=-.5 * nez - 1 * ch).r("Machoire", p=0)
            gorge(p, .10 + .45 * ch + .10 * on(u, .1, 4) * (1 - ch))
            yeux(p, .75 * bosse(u, .53, .58, .62, .72))
            p.r("Grappe", p=cle(u, (0, 0), (.18, -9), (.36, 1), (.52, 11), (.64, -7), (.76, 4), (.90, -1), (1, 0)))
            for c, dc in (("_G", .012), ("_D", -.012)):
                x, dz, r = foulee(u - .50 + dc, .60, L_, h, talon=22, avant=-20)
                patte(p, "AV", c, x, 2 * bosse(u, .1, .3, .4, .5), dz, r)
                x, dz, r = foulee(u - .62 + dc, .60, L_, h * 1.0, talon=44, avant=-8)
                patte(p, "AR", c, x, 0, dz, max(r, -6), min(r * .8, math.degrees(math.asin(min(1, (dz + 1) / 38)))))
        return f

    def langue(p, u, t):
        """La langue part comme un fouet : contact a 40 %."""
        a = cle(u, (0, 0), (.22, 1), (.30, .95), (.39, 0), (1, 0))
        d = cle(u, (0, 0), (.24, -.1), (.38, 1), (.50, .75), (.75, 0), (1, 0))
        l = cle(u, (.30, 0), (.40, 1), (.44, 1), (.58, 0), (1, 0))
        g_ = bosse(u, .28, .37, .52, .62)
        av = bosse(u, .60, .68, .74, .88)                       # il avale
        p.d("Bassin", x=-10 * a + 13 * d, z=-6 * a - 1 * d).r("Bassin", p=-5 * a + 4 * d)
        p.r("Torse", p=-4 * a + 4 * d).r("Tete", p=-9 * a + 2 * d - 14 * g_ + 6 * av).r("Machoire", p=25 * g_)
        p.d("Langue", x=122 * l, z=-3 * l).r("Langue", p=4 * l + 3 * S(TAU * 3 * l) * l)
        gorge(p, .1 + .55 * a * (1 - g_) + .7 * av)
        yeux(p, max(.35 * a, .95 * av))
        p.r("Grappe", p=-6 * a + 9 * d)
        pose(p, AR=dict(pitch=10 * d))

    def ecrase(p, u, t):
        """Il saute et retombe de tout son poids : contact a 42 %."""
        z = cle(u, (0, 0), (.13, -13), (.19, -4), (.31, 66), (.36, 54), (.42, -11), (.47, -8), (.53, -10), (.72, -5), (1, 0))
        nez = cle(u, (0, 0), (.13, -5), (.21, -22), (.31, -6), (.38, 12), (.43, 1), (1, 0))
        v = bosse(u, .17, .25, .36, .418)
        k = bosse(u, .39, .425, .58, .85)
        p.d("Bassin", z=z, x=cle(u, (0, 0), (.13, -9), (.31, 9), (.42, 12), (.7, 6), (1, 0))).r("Bassin", p=nez)
        p.r("Torse", p=.2 * nez - 4 * k).r("Tete", p=-.5 * nez - 9 * k + 4 * bosse(u, .5, .56, .6, .7)).r("Machoire", p=11 * k)
        gorge(p, .1 + .5 * bosse(u, .05, .12, .16, .25) + .95 * k)
        yeux(p, max(.7 * bosse(u, .36, .42, .50, .66), 0))
        p.r("Grappe", p=cle(u, (0, 0), (.13, 4), (.22, -14), (.36, -6), (.44, 18), (.52, -10), (.62, 6), (.74, -2), (1, 0)))
        s_ = cle(u, (0, 0), (.38, 0), (.43, 1), (.58, .8), (.85, 0), (1, 0))
        pose(p, AV=dict(dx=10 * v + 8 * s_, dy=12 * s_ + 4 * v, dz=52 * v, pitch=28 * v), AR=dict(dx=-24 * v - 2 * s_, dy=9 * s_, dz=50 * v, pitch=62 * v, orteils=40 * v))

    def mort(p, u, t):
        """Un dernier gonflement, puis il se vide et s'etale."""
        g_ = bosse(u, .02, .14, .20, .34)
        a = cle(u, (0, 0), (.18, 0), (.46, 1), (.53, .93), (.60, 1), (1, 1))
        b = cle(u, (.45, 0), (.80, 1), (1, 1))
        p.d("Bassin", z=3 * g_ - 13 * a - 2 * b).r("Bassin", p=-5 * g_ + 2 * a, r=5 * a)
        p.r("Torse", p=-6 * g_ + 4 * a, r=2 * a).r("Tete", p=-11 * g_ + 9 * a, r=4 * a, y=5 * a).r("Machoire", p=7 * a - 5 * b)
        gorge(p, .12 + 1.0 * g_ * (1 - a) + .05 * a + .25 * a * (1 - b))
        yeux(p, .3 * g_ + .75 * a + .25 * b)
        p.d("Langue", x=40 * cle(u, (.30, 0), (.52, 1), (1, 1))).r("Langue", p=10 * a, y=9 * a)
        p.r("Grappe", p=-7 * g_ + 12 * a, r=9 * a)
        pose(p, AV_G=dict(dx=16 * a, dy=17 * a), AV_D=dict(dx=5 * a, dy=22 * a), AR_G=dict(dx=-26 * a, dy=16 * a, pitch=0), AR_D=dict(dx=-13 * a, dy=22 * a))
    clips = [Clip("Repos", 4.0, repos), Clip("Marche", .95, bonds(.95, 50, 1.0, 20, 1.0), vitesse=50 / .60 / .95), Clip("Course", .70, bonds(.70, 66, 1.35, 30, 1.25), vitesse=66 / .60 / .70),
             Clip("Attaque", .9, langue, False), Clip("Attaque2", 1.2, ecrase, False), Clip("Mort", 1.6, mort, False)]
    raideur(M_, O, W, clips, {"Main_G": (60, 87, 0), "Orteils_G": (-28, 96, 6)})
    detache(M_, O, W, clips, 60, np.isin(e, ("P1", "P2", "P3", "P4", "OEIL")))
    return "C_Crapaud", M_, O, W, clips


# ================================================================== 4. Rapace
@bete
def rapace():
    M_ = Modele("C_Rapace")
    e, t_ = etiquettes(M_), M_.C[:, 3]
    O = Os()
    O("Racine", None, (0, 0, 0), (0, 0, 10), 1, "-")
    O("Bassin", "Racine", (-36, 0, 91), (-12, 0, 88), 19)
    O("Torse", "Bassin", (-12, 0, 88), (20, 0, 93), 20)
    O("Cou1", "Torse", (24, 0, 96), (38, 0, 109), 12)
    O("Cou2", "Cou1", (38, 0, 109), (37, 0, 124), 9)
    O("Tete", "Cou2", (42, 0, 129), (62, 0, 137), 11, "|TETE")
    O("Machoire", "Tete", (49, 0, 128.5), (82, 0, 127), 5, "MACH")
    O("Crete", "Tete", (46, 0, 141), (30, 0, 152), 6, "CRETE")
    O("Queue", "Bassin", (-48, 0, 94), (-92, 0, 102), 9, "QUEUE")
    O.pair("Aile", "Torse", (9, 15, 96), (-22, 24, 84), 7, "-")
    O.pair("Cuisse", "Bassin", (-6, 13, 82), (11, 15, 61), 14, "%|")
    O.pair("Jambe", "Cuisse", (11, 15, 61), (-14, 15, 33.4), 7, "%")
    O.pair("Metat", "Jambe", (-14, 15, 33.4), (1, 15, 7.5), 5, "%")
    O.pair("Pied", "Metat", (1, 15, 7.5), (20, 16, 2), 7, "%")
    grp(O, {"%": "JA"})
    g = e.copy()
    g[np.isin(e, ("QUEUE", "AIG", "AID", "CRETE"))] = ""
    W = poids(M_, O, g, net=2.6, lisse=5, petit=150)
    bride(M_, O, W, ("Cuisse_G", "Cuisse_D"), lambda P: np.where(e == "", np.clip((94 - P[:, 2]) / 16, 0, 1) * np.clip((np.abs(P[:, 1]) - 3) / 8, 0, 1), 1))
    spec = np.isin(e, ("QUEUE", "AIG", "AID", "CRETE", "TETE", "MACH"))
    recolle(M_, W, 60, spec, ~spec)
    for a, b in (("TETE", "Tete"), ("MACH", "Machoire"), ("CRETE", "Crete"), ("QUEUE", "Queue"), ("AIG", "Aile_G"), ("AID", "Aile_D")):
        colle_a(O, W, np.where(e == a)[0], b)
    D = Trois(O, (28, 15, 0), (1, 15, 7.5), (-14, 15, 33.4), .55, .10, kp=.35, arriere=(-9, 15, 0), repli=1.5)

    def ailes(p, k, u=0, bat=0, cyc=2):
        for c, s in (("_G", 1), ("_D", -1)):
            autour(p, "Aile" + c, (.35, 0, .94), -s * (30 * k + bat * on(u, .06 * s, cyc)))
            autour(p, "Aile" + c, (1, 0, 0), s * (24 * k + .6 * bat * on(u, .1, cyc)))

    def cou(p, k, y=0):
        """k > 0 : le cou se ramasse en arriere ; k < 0 : il se tend vers l'avant. La tete garde l'horizontale."""
        p.r("Cou1", p=-24 * k, y=y * .35).r("Cou2", p=-20 * k, y=y * .3)

    def repos(p, u, t):
        b = on(u, 0, 2)
        # regards secs, tenus : un oiseau ne tourne pas la tete lentement
        y = cle(u, (.08, 0), (.11, 42), (.24, 42), (.27, 14), (.36, 14), (.39, -38), (.58, -38), (.61, -10), (.72, -10), (.75, 0), (1, 0))
        r = cle(u, (.08, 0), (.11, 12), (.24, 12), (.27, -9), (.36, -9), (.39, 0), (.48, 0), (.50, -20), (.58, -20), (.61, 0), (1, 0))
        pk = bosse(u, .76, .82, .84, .92)                      # un coup de bec au sol, pour voir
        z = cle(u, (.08, 0), (.11, 1), (.36, 1), (.39, -.6), (.72, -.6), (.76, 0), (1, 0))
        p.d("Bassin", z=-2 + .8 * b - 4 * pk, x=-4 * pk, y=1.2 * on(u)).r("Bassin", p=26 * pk + .8 * b, r=1.5 * on(u))
        p.r("Torse", p=-1.2 * b + 7.5 * pk)
        cou(p, .12 * z + .05 * b - 1.3 * pk, y)
        p.r("Cou2", p=8 * pk).r("Tete", y=y * .35, r=r, p=-1.5 * z - 22 * pk).r("Machoire", p=1 + 9 * bosse(u, .50, .52, .55, .58) + 11 * bosse(u, .79, .81, .82, .85))
        p.r("Crete", p=8 - 14 * bosse(u, .09, .12, .3, .5) - 20 * bosse(u, .38, .41, .55, .7) + 2 * b)
        p.r("Queue", p=2 * b - 12 * pk, y=7 * on(u, .1) + 7 * bosse(u, .60, .62, .63, .66) * S(TAU * u * 30))
        ailes(p, .05 * b + .3 * bosse(u, .60, .62, .64, .70) + .25 * pk)
        D.pose(p, D=dict(dx=-3 * bosse(u, .24, .28, .32, .36), dz=15 * bosse(u, .24, .28, .32, .36), pitch=35 * bosse(u, .24, .28, .32, .36)))

    def pas(duty, L_, h, z, amp, pen, tal):
        def f(p, u, t):
            w, c_ = on(u, .02), C(TAU * u)
            bob = C(2 * TAU * (u - .16))
            p.d("Bassin", y=2.2 * w, z=z + 2.6 * amp * C(2 * TAU * (u - .34)), x=1.5 * on(u, .1, 2)).r("Bassin", r=3.0 * w, y=-6 * amp * c_, p=pen + 1.5 * bob)
            p.r("Torse", r=-3.5 * w, y=8 * amp * c_, p=-pen * .2 - 2 * bob)
            cou(p, .22 * bob * amp - pen * .035, -5 * amp * c_)
            p.r("Tete", y=-1 * amp * c_, r=1.5 * w, p=-pen * .8 - 1.5 * bob + (-24 - 20) * pen * .035 * -.0).r("Machoire", p=2 + pen * .35)
            p.r("Crete", p=pen * 1.3 + 5 * on(u, .1, 2))
            p.r("Queue", p=-pen * .7 + 4 * on(u, .2, 2), y=9 * amp * on(u, .3))
            ailes(p, .10 + pen * .016, u, 5 * amp)
            D.pas(p, u, duty, L_, h, dy=-3.5, talon=tal, avant=-22)
        return f

    def bec(p, u, t):
        """Le cou se ramasse, le bec tombe comme une hache. Contact a 40 %."""
        a = cle(u, (0, 0), (.25, 1), (.31, .96), (.39, 0), (1, 0))
        d = cle(u, (0, 0), (.27, -.05), (.40, 1), (.48, .92), (.66, .25), (1, 0))
        p.d("Bassin", x=-9 * a + 17 * d, z=-3 * a - 9 * d).r("Bassin", p=-10 * a + 14 * d)
        p.r("Torse", p=-10 * a + 10 * d)
        p.r("Cou1", p=-34 * a + 42 * d).r("Cou2", p=-26 * a + 40 * d).r("Tete", p=44 * a - 44 * d, r=6 * S(TAU * u * 6) * bosse(u, .41, .45, .54, .64)).r("Machoire", p=26 * bosse(u, .22, .34, .38, .405) + 8 * bosse(u, .55, .6, .62, .7))
        p.r("Crete", p=-34 * max(a, .8 * d))
        p.r("Queue", p=16 * a - 14 * d)
        ailes(p, .9 * a + .55 * d, u, 7 * d, 6)
        D.pose(p, G=dict(dx=20 * bosse(u, .24, .38, .72, 1), dz=9 * bosse(u, .24, .31, .33, .39)), D=dict(dx=-9 * bosse(u, .02, .16, .76, 1), dz=5 * bosse(u, .02, .08, .1, .16), pitch=16 * bosse(u, .28, .4, .55, .75)))

    def serres(p, u, t):
        """Saut, les deux ergots en avant. Contact a 42 %."""
        v = bosse(u, .16, .26, .50, .66)
        a = bosse(u, .0, .12, .15, .24)
        k = cle(u, (.20, 0), (.34, .8), (.42, 1), (.50, .75), (.64, 0), (1, 0))
        rc = bosse(u, .62, .70, .74, .95)
        p.d("Bassin", x=-8 * a + 16 * v - 4 * rc, z=-16 * a + 40 * v - 13 * rc).r("Bassin", p=9 * a - 34 * v + 7 * rc)
        p.r("Torse", p=4 * a - 6 * v + 3 * rc)
        cou(p, .8 * a + .7 * v + .3 * rc)
        p.r("Tete", p=6 * a + 58 * v - 4 * rc).r("Machoire", p=20 * bosse(u, .18, .32, .48, .7))
        p.r("Crete", p=-38 * max(v, a * .6)).r("Queue", p=-12 * a + 30 * v)
        ailes(p, .4 * a + 1.5 * v + .5 * rc, u, 20 * v, 5)
        lv = bosse(u, .18, .27, .47, .63)
        for c, dx in (("_G", 7), ("_D", -6)):
            D.pied(p, c, dx=(44 + dx) * k + 4 * lv, dz=(48 + dx * .8) * lv, pitch=-52 * k + 26 * bosse(u, .16, .22, .25, .32), pm=-34 * k)

    def mort(p, u, t):
        """Un sursaut, une patte lache, il tombe sur le flanc ; un dernier coup de patte."""
        s_ = bosse(u, .0, .08, .12, .22)
        a = cle(u, (.08, 0), (.24, .22), (.52, 1), (1, 1))
        reb = bosse(u, .50, .57, .59, .68)
        tw = bosse(u, .66, .70, .71, .77)
        p.d("Bassin", x=-7 * s_, z=5 * s_ - 69 * a + 4 * reb, y=-14 * a).r("Bassin", p=-10 * s_ + 7 * a, r=84 * a - 5 * reb)
        p.r("Torse", p=-8 * s_ + 4 * a, y=-1 * a)
        p.r("Cou1", p=-26 * s_ + 30 * a - 10 * reb, y=-4 * a + 5 * reb).r("Cou2", p=-22 * s_ + 26 * a, y=-4 * a).r("Tete", p=30 * s_ - 18 * a, y=3 * a, r=6 * a).r("Machoire", p=24 * s_ + 13 * a)
        p.r("Crete", p=-34 * s_ + 26 * a).r("Queue", p=16 * s_ + 8 * a, y=-8 * a)
        ailes(p, 1.1 * s_ + .35 * a)
        for c, k in (("_G", 1), ("_D", -1)):
            p.r("Cuisse" + c, p=(-20 + 10 * k) * a - 26 * tw * (k > 0) - 14 * s_, r=(-7 if k > 0 else 38) * a).r("Jambe" + c, p=(42 - 12 * k) * a - 8 * tw * (k > 0) + 12 * s_).r("Metat" + c, p=(-26 + 8 * k) * a - 16 * tw * (k > 0)).r("Pied" + c, p=58 * a + 14 * tw * (k > 0))
    v1, v2 = 44 / .58 / .62, 62 / .38 / .44
    clips = [Clip("Repos", 4.6, repos), Clip("Marche", .62, pas(.58, 44, 13, -4, 1, 3, 32), vitesse=v1), Clip("Course", .44, pas(.38, 62, 22, -7, 1.35, 13, 40), vitesse=v2),
             Clip("Attaque", .72, bec, False), Clip("Attaque2", .95, serres, False), Clip("Mort", 1.35, mort, False)]
    raideur(M_, O, W, clips, {"Pied_G": (18, 15, 0), "Pied_D": (18, -15, 0)})
    detache(M_, O, W, clips, 60, spec)
    return "C_Rapace", M_, O, W, clips


# ================================================================== 5. Crabe lanternier
def blocs(M_, O, W, k, os_):
    """Chaque morceau des sommets k suit un seul os : celui dont il est le plus pres."""
    _, comp = M_.soude()
    D_ = np.stack([dist_seg(M_.P, O.tete[O.i(n)], O.bout[O.i(n)]) for n in os_], 1)
    for c in np.unique(comp[k]):
        q = (comp == c) & k
        W[q] = 0
        W[q, O.i(os_[int(np.argmin(D_[q].mean(0)))])] = 1


@bete
def crabe():
    M_ = Modele("C_Crabe")
    e, t_ = etiquettes(M_), M_.C[:, 3]
    PT = [((19, 27, 27), (37, 48, 43), (51, 61, 21), (57, 67, 0)), ((7, 31, 27), (13, 55, 47), (18, 70, 23), (20, 75.5, 0)), ((-6, 31, 27), (-12, 54, 46), (-18, 69, 23), (-20, 74.5, 0)), ((-18, 26, 27), (-33, 45, 41), (-46, 58, 20), (-51, 64, 0))]
    O = Os()
    O("Racine", None, (0, 0, 0), (0, 0, 10), 1, "-")
    O("Corps", "Racine", (0, 0, 28), (12, 0, 30), 40)
    O("Lanterne", "Corps", (-4, 0, 41), (-4, 0, 94), 18, "LANT")
    O("Mousse", "Lanterne", (-4, 0, 76), (-4, 0, 62), 18, "-")
    O("Herbes", "Corps", (-28, 0, 33), (-44, 0, 26), 10, "-")
    O("Bouche", "Corps", (33, 0, 31), (34, 0, 20), 5, "BARBE")
    O.pair("Oeil", "Corps", (28, 9, 35), (34, 11.8, 50), 4, "-")
    O.pair("Bras", "Corps", (24, 21, 27), (37, 43, 31), 6, "BR")
    O.pair("Avbras", "Bras", (37, 43, 31), (51, 39, 25), 6, "BR")
    O.pair("Main", "Avbras", (51, 39, 25), (82, 18, 17), 9, "BR")
    for c, s, ex in (("_G", 1, 1.22), ("_D", -1, .92)):
        O("Pince" + c, "Main" + c, (51 + 13.2 * ex, s * (39 - 8.9 * ex), 25 + 1.7 * ex), (51 + 33 * ex, s * (39 - 20 * ex), 22), 5, "PI" + c[1])
    for c, k in (("G", 1), ("D", -1)):
        for i, q in enumerate(PT):
            h, g_, a, b = (np.array(x, float) * (1, k, 1) for x in q)
            n = "%d_%s" % (i, c)
            O("Femur" + n, "Corps", h, g_, 4, "-")
            O("Tibia" + n, "Femur" + n, g_, a, 4, "-")
            O("Tarse" + n, "Tibia" + n, a, b, 3, "-")
    for i, q in enumerate(O.grp):
        if q in ("BR_G", "BR_D"):
            O.grp[i] = q.replace("_", "")
    g = np.where(np.isin(e, ("LANT", "BARBE", "BRG", "BRD", "PIG", "PID")), e, "")
    W = poids(M_, O, g, net=2.6, lisse=2, petit=60)
    for nm, os_ in (("BRG", ("Bras_G", "Avbras_G", "Main_G")), ("BRD", ("Bras_D", "Avbras_D", "Main_D"))):
        blocs(M_, O, W, e == nm, os_)
    for j_, nm in enumerate(("BA", "BB", "BC", "BD", "BE", "BF", "ECH", "FIX")):
        n = "%d_%s" % (j_ % 4, "GD"[j_ // 4])
        blocs(M_, O, W, e == nm, ("Femur" + n, "Tibia" + n, "Tarse" + n))
    for a, b in (("LANT", "Lanterne"), ("BARBE", "Bouche"), ("PIG", "Pince_G"), ("PID", "Pince_D"), ("P6", "Oeil_G"), ("P7", "Oeil_D")):
        colle_a(O, W, np.where(e == a)[0], b)
    colle_a(O, W, np.where(e == "")[0], "Corps")
    tiges(W, O, e == "P5", t_, "Lanterne", ("Mousse",))
    tiges(W, O, e == "P8", t_, "Corps", ("Herbes",))
    VER = np.array((-.48, .76, .44))

    def patte(p, i, c, R, d=(0, 0, 0), serre=0, tar=0):
        """Pointe de la patte posee en R @ repos + d. serre : elle se replie vers le corps. tar : angle du tarse."""
        k = 1 if c == "G" else -1
        h, g_, a, b = (np.array(x, float) * (1, k, 1) for x in PT[i])
        n = "%d_%s" % (i, c)
        deh = unit(np.array((b[0] - h[0], b[1] - h[1], 0)))
        bb = b - np.array((b[0], b[1], 0)) * serre
        Rt = R @ rota(np.cross((0, 0, 1), deh), tar)
        q = R @ bb + np.asarray(d, float)
        p.ik2("Femur" + n, "Tibia" + n, q + Rt @ (a - b), R @ (deh * .35 + (0, 0, 1.0)), bout=a)
        p._oriente(O.i("Tarse" + n), Rt)

    def pince(p, c, x=0, y=0, z=0, pp=0, yy=0, rr=0, ouvre=0):
        k = 1 if c == "_G" else -1
        m = p.monde()[O.i("Corps")]
        q = m[1] + m[0] @ (np.array((51 + x, (39 + y) * k, 25 + z)) - O.tete[O.i("Corps")])
        p.ik2("Bras" + c, "Avbras" + c, q, m[0] @ (VER * (1, k, 1)))
        p._oriente(O.i("Main" + c), m[0] @ eul(pp, yy * k, rr * k))
        autour(p, "Pince" + c, (.559 * k, .829, 0), -ouvre)

    def pend_(p, u, a, cyc=2):
        p.r("Lanterne", r=a * on(u, -.08, cyc), p=.6 * a * on(u, .12, cyc))
        p.r("Mousse", r=-1.6 * a * on(u, -.16, cyc), p=1.4 * a * on(u, .0, cyc)).r("Herbes", p=2 * a * on(u, .1, cyc), y=3 * a * on(u, .2, 1))

    I3 = np.eye(3)

    def repos(p, u, t):
        b = on(u, 0, 2)
        p.d("Corps", z=-1.5 + 1.0 * b, y=1.5 * on(u)).r("Corps", r=1.2 * on(u, .1), p=1.0 * b)
        pend_(p, u, 1.3)
        p.r("Bouche", p=5 * on(u, 0, 9)).r("Oeil_G", p=6 * on(u, .1) - 14 * bosse(u, .3, .33, .5, .55), y=16 * bosse(u, .3, .33, .5, .55), r=-6 * bosse(u, .7, .72, .8, .84)).r("Oeil_D", p=5 * on(u, .3) + 26 * bosse(u, .60, .62, .64, .67), y=-20 * bosse(u, .08, .11, .24, .3))
        for c, u0 in (("_G", .06), ("_D", .54)):                # elle pique dans la vase et porte a sa bouche
            f1 = bosse(u, u0, u0 + .06, u0 + .09, u0 + .15) + bosse(u, u0 + .24, u0 + .29, u0 + .32, u0 + .38)
            m_ = bosse(u, u0 + .10, u0 + .17, u0 + .21, u0 + .27) + bosse(u, u0 + .33, u0 + .39, u0 + .41, u0 + .46)
            pince(p, c, x=5 * f1 - 9 * m_, y=-9 * f1 - 13 * m_, z=-7 * f1 + 7 * m_ + .8 * b, pp=22 * f1 - 14 * m_, yy=-8 * f1 - 26 * m_, ouvre=16 * bosse(u, u0, u0 + .05, u0 + .07, u0 + .10) + 16 * bosse(u, u0 + .24, u0 + .28, u0 + .30, u0 + .33) + 3)
        for i in range(4):
            for c, s in (("G", 0), ("D", .5)):
                q = bosse((u + s + i * .23) % 1, .40, .43, .44, .47)
                patte(p, i, c, I3, (0, 0, 6 * q), tar=-8 * q)

    def pas(duty, L_, h, z, amp):
        """De cote : le corps se met en travers (80 degres), le flanc droit ouvre la route."""
        def f(p, u, t):
            R = rz(math.radians(80))
            p.d("Corps", z=z + 1.4 * amp * C(2 * TAU * (u - .1)), x=1.5 * amp * on(u, .2, 2)).r("Corps", y=80, r=3 + 1.6 * amp * on(u, .1, 2), p=2.0 * amp * on(u))
            pend_(p, u, 2.6 * amp)
            p.r("Bouche", p=4 * on(u, 0, 3)).r("Oeil_G", p=4 * on(u, 0, 2)).r("Oeil_D", p=5 * on(u, .1, 2), y=-14, r=8)
            for c, k in (("_G", 1), ("_D", -1)):
                pince(p, c, x=-4 + 1.5 * on(u, .1 * k), y=-5, z=4 + 2 * on(u, .2 + .2 * k, 2), pp=-8 + 4 * on(u, .25 * k, 2), yy=-10, ouvre=5)
            for i in range(4):
                for c, s in (("G", .5), ("D", 0)):
                    x, dz, r = foulee(u - (s + .5 * (i % 2) + .04 * i), duty, L_, h, talon=0, avant=0)
                    ext = x * (1 if c == "D" else -1)             # vers le dehors du corps
                    patte(p, i, c, R, (x, 0, dz), tar=-.55 * ext * amp ** .5)
        return f

    def peur(p, u, t):
        """Il sursaute, se plaque au sol et se cache derriere ses pinces ; la lanterne tremble."""
        s_ = bosse(u, .0, .07, .09, .17)
        k = cle(u, (.05, 0), (.20, 1), (.70, 1), (.92, .08), (1, 0))
        tr = k * S(TAU * t * 11) * bosse(u, .12, .2, .55, .8)
        p.d("Corps", z=9 * s_ - 13 * k + .5 * tr, x=-5 * s_ - 6 * k).r("Corps", p=-8 * s_ + 5 * k, r=.8 * tr)
        p.r("Lanterne", r=1.6 * tr + 4 * s_, p=6 * s_ - 3 * k + 1.0 * k * S(TAU * t * 13)).r("Mousse", r=-5 * tr, p=6 * s_).r("Herbes", p=10 * s_ + 3 * tr)
        look = bosse(u, .50, .56, .62, .68)                    # un oeil risque un regard
        p.r("Oeil_G", p=62 * k - 50 * look, r=8 * k).r("Oeil_D", p=66 * k, r=-8 * k).r("Bouche", p=8 * k)
        for c, q in (("_G", 1), ("_D", -1)):
            pince(p, c, x=-1 * k + 6 * s_, y=-19 * k + 7 * s_, z=5 * k + 12 * s_ + .6 * tr, pp=-58 * k - 22 * s_, yy=26 * k, rr=0, ouvre=14 * s_)
        for i in range(4):
            for c in "GD":
                patte(p, i, c, I3, (0, 0, 5 * s_), serre=.13 * k, tar=9 * k)

    def mort(p, u, t):
        """Les pattes lachent, il se couche de travers, la lanterne penche."""
        s_ = bosse(u, .0, .10, .14, .26)
        a = cle(u, (.10, 0), (.38, 1), (.44, .92), (.50, 1), (1, 1))
        b = cle(u, (.40, 0), (.66, 1), (.73, .94), (.80, 1), (1, 1))
        p.d("Corps", z=4 * s_ - 13.5 * a, y=-3 * b).r("Corps", r=-4 * s_ + 11 * a, p=-6 * s_ + 4 * a)
        p.r("Lanterne", r=5 * a + 15 * b, p=5 * b).r("Mousse", r=-12 * b, p=3 * s_).r("Herbes", p=6 * a)
        p.r("Oeil_G", p=50 * b, r=-18 * b).r("Oeil_D", p=64 * b, r=14 * b).r("Bouche", p=6 * a)
        for c, k in (("_G", 1), ("_D", -1)):
            pince(p, c, x=5 * a, y=6 * a, z=9 * s_ - (6 if k > 0 else 0) * a, pp=-16 * s_ + 6 * a, yy=8 * a, rr=-14 * a, ouvre=14 * s_ + 8 * b)
        for i in range(4):
            for c, d in (("G", .0), ("D", .06)):
                q = cle(u, (.14 + .03 * i + d, 0), (.52 + .03 * i + d, 1), (1, 1))
                patte(p, i, c, I3, (0, 0, (10 if c == "G" else 3) * q + 5 * bosse(u, .1, .2, .3, .5)), serre=.36 * q, tar=46 * q)
    clips = [Clip("Repos", 4.6, repos), Clip("Marche", .66, pas(.60, 30, 8, -1.5, 1), vitesse=30 / .60 / .66), Clip("Course", .38, pas(.52, 34, 10, -3, 1.4), vitesse=34 / .52 / .38),
             Clip("Attaque", 1.7, peur, False), Clip("Mort", 1.4, mort, False)]
    raideur(M_, O, W, clips, {"Tarse%d_G" % i: tuple(PT[i][3]) for i in range(4)})
    return "C_Crabe", M_, O, W, clips


# ================================================================== 6. Vouivre
def le_long(P, L):
    """Fraction (0 a 1) de la longueur d'une ligne brisee ou se projette chaque point."""
    L = np.asarray(L, float)
    l = np.linalg.norm(np.diff(L, axis=0), axis=1)
    c = np.r_[0, np.cumsum(l)]
    D, F = [], []
    for i in range(len(l)):
        ab = L[i + 1] - L[i]
        t = np.clip((P - L[i]) @ ab / (ab @ ab), 0, 1)
        D.append(np.linalg.norm(P - L[i] - t[:, None] * ab, axis=1))
        F.append((c[i] + t * l[i]) / c[-1])
    k = np.argmin(D, 0)
    return np.array(F)[k, np.arange(len(P))]


def epouse(M_, W, Q, chair, n=6):
    """Poids de la chair la plus proche de chaque point Q (moyenne de n voisins)."""
    from mathutils.kdtree import KDTree
    ii = np.where(chair)[0]
    K = KDTree(len(ii))
    for a in ii:
        K.insert(M_.P[a], int(a))
    K.balance()
    return np.array([np.mean([W[j] for _, j, _ in K.find_n(q, n)], 0) for q in np.asarray(Q, float)]).reshape(len(Q), W.shape[1])


def doux(x, a, b):
    x = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return x * x * (3 - 2 * x)


@bete
def vouivre():
    M_ = Modele("C_Vouivre")
    e, t_, s_ = etiquettes(M_), M_.C[:, 3], M_.C[:, 0]
    x_, a_ = M_.P[:, 0], np.abs(M_.P[:, 1])
    e[np.isin(e, ("JAG", "JAD")) & ((x_ < -108) | (x_ < -86) & (M_.P[:, 2] > 100))] = ""      # la queue n'est pas une cuisse
    k = np.isin(e, ("BRG", "BRD")) & (x_ < -30)
    e[k] = np.where(a_[k] > 30, np.where(M_.P[k, 1] > 0, "JAG", "JAD"), "")
    EP, CO, WR = np.array((52, 46, 192.0)), np.array((5, 118, 205.0)), np.array((85, 225, 220.0))
    HA, GE, JA_, CH = (-50, 34, 142), (-12, 47, 90), (-70, 48, 50), (-38, 48, 10)
    DO = [[WR, np.array((95, 340, 238.0)), np.array((58, 456, 236.0))], [WR, np.array((8, 326, 230.0)), np.array((-80, 414, 210.0))], [WR, np.array((-26, 272, 214.0)), np.array((-132, 320, 184.0))]]
    FL = [WR + (-8, -2, 0), (WR + CO) / 2 + (-13, 4, 0), CO + (-14, 0, 0), np.array((-14, 74, 194.0)), np.array((-26, 44, 180.0)), np.array((-66, 33, 170.0)), np.array((-104, 25, 160.0))]
    O = Os()
    O("Racine", None, (0, 0, 0), (0, 0, 10), 1, "-")
    O("Bassin", "Racine", (-74, 0, 150), (-32, 0, 152), 38)
    O("Ventre", "Bassin", (-32, 0, 152), (8, 0, 160), 40)
    O("Torse", "Ventre", (8, 0, 160), (62, 0, 184), 46)
    for i, (a, b, r) in enumerate((((72, 0, 192), (105, 0, 205), 30), ((105, 0, 205), (133, 0, 227), 24), ((133, 0, 227), (160, 0, 255), 20), ((160, 0, 255), (192, 0, 284), 17))):
        O("Cou%d" % (i + 1), "Cou%d" % i if i else "Torse", a, b, r)
    O("Tete", "Cou4", (201, 0, 288), (285, 0, 270), 16)
    O("Machoire", "Tete", (201, 0, 279), (272, 0, 248), 8, "MACH")
    O("Goitre", "Cou4", (192, 0, 262), (200, 0, 246), 12, "-")
    QU = [(-80, 0, 152), (-130, 0, 150), (-200, 0, 130), (-248, 0, 107), (-294, 0, 87), (-336, 0, 73)]
    for i in range(5):
        O("Queue%d" % (i + 1), "Queue%d" % i if i else "Bassin", QU[i], QU[i + 1], (33, 25, 17, 11, 7)[i])
    O.pair("Bras", "Torse", EP, CO, 20, "@|")
    O.pair("Avbras", "Bras", CO, WR, 13, "@")
    O.pair("Main", "Avbras", WR, WR + (27, 0, -11), 9, "-")
    for i, q in enumerate(DO):
        O.pair("Doigt%da" % (i + 1), "Avbras", q[0], q[1], 7, "-")
        O.pair("Doigt%db" % (i + 1), "Doigt%da" % (i + 1), q[1], q[2], 6, "-")
    O.pair("Cuisse", "Bassin", HA, GE, 27, "%|")
    O.pair("Jambe", "Cuisse", GE, JA_, 13, "%")
    O.pair("Metat", "Jambe", JA_, CH, 9.5, "%|^")
    O.pair("Pied", "Metat", CH, (2, 48, 3), 9, "^")
    grp(O, {"@": "BR", "%": "JA", "^": "PI"})
    inv, comp = M_.soude()
    nb = np.bincount(comp)
    voile_ = np.isin(e, ("BRG", "BRD")) & (nb[comp] > 100) & (nb[comp] < 600)      # la petite voile devant le coude
    g = e.copy()
    W = poids(M_, O, g, net=2.6, lisse=5, petit=90)
    P = M_.P
    a = np.abs(P[:, 1])
    bride(M_, O, W, ("Cuisse_G", "Cuisse_D"), lambda P: np.where(e == "", np.clip((156 - P[:, 2]) / 26, 0, 1) * np.clip((np.abs(P[:, 1]) - 8) / 14, 0, 1), 1))
    bride(M_, O, W, ("Bras_G", "Bras_D"), lambda P: np.where(e == "", np.clip((np.abs(P[:, 1]) - 24) / 26, 0, 1), 1))
    rig_ = {"TETE": "Tete", "MACH": "Machoire", "AVG": "Main_G", "AVD": "Main_D"}
    memb = ("BA", "BB", "BC", "BD", "BE", "BF")
    doigt = tuple("P%d" % i for i in range(1, 7))
    spec = np.isin(e, tuple(rig_) + memb + doigt + ("GORGE",)) | voile_
    feuille = (e == "") & (nb[comp] > 150) & (nb[comp] < 2500) & (a < 14)            # voiles de la nuque et de la queue
    chair = ~spec & (nb[comp] > 2500)
    W[feuille] = epouse(M_, W, P[feuille], chair)
    recolle(M_, W, 90, spec | feuille, chair | np.isin(e, ("PIG", "PID")))
    for q, n in rig_.items():
        colle_a(O, W, np.where(e == q)[0], n)

    def w_doigt(i, c, s):
        L = np.array(DO[i])
        fa = np.linalg.norm(L[1] - L[0]) / (np.linalg.norm(L[1] - L[0]) + np.linalg.norm(L[2] - L[1]))
        k = doux(s, fa - .07, fa + .07)
        w = np.zeros((len(s), len(O.nom)))
        w[:, O.i("Doigt%da%s" % (i + 1, c))], w[:, O.i("Doigt%db%s" % (i + 1, c))] = 1 - k, k
        return w
    x_ = np.linspace(0, 1, 61)
    lf = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.array(FL), axis=0), axis=1))]
    XF = np.stack([np.interp(x_ * lf[-1], lf, np.array(FL)[:, k]) for k in range(3)], 1)
    for c, k, D_, B_ in (("_G", 1, doigt[:3], memb[:3]), ("_D", -1, doigt[3:], memb[3:])):
        m = np.array((1, k, 1))
        for i in range(3):
            q = np.where(e == D_[i])[0]
            W[q] = w_doigt(i, c, le_long(P[q] * m, DO[i]))
        WF = epouse(M_, W, XF * m, chair, 10)                   # flanc : exactement les poids de la peau
        WF = np.stack([np.interp(np.arange(61), np.arange(61), WF[:, j]) for j in range(WF.shape[1])], 1)
        for i, (A, B) in enumerate(((0, 1), (1, 2), (2, None))):
            q = np.where(e == B_[i])[0]
            s, t = s_[q], t_[q][:, None]
            wb = w_doigt(B, c, s) if B is not None else WF[np.clip(np.round(s * 60).astype(int), 0, 60)]
            W[q] = w_doigt(A, c, s) * (1 - t) + wb * t
        q = np.where(voile_ & (P[:, 1] * k > 0))[0]
        L1 = np.array([EP + (24, 6, 12), CO + (6, 4, 10), WR + (6, -6, 6)])
        k_ = np.linspace(0, 1, 13)
        L1r = np.stack([np.interp(k_ * np.sum(np.linalg.norm(np.diff(L1, axis=0), axis=1)), np.r_[0, np.cumsum(np.linalg.norm(np.diff(L1, axis=0), axis=1))], L1[:, j_]) for j_ in range(3)], 1)
        L2 = L1r + (np.array((78.0, 40, 196)) * (1 - k_)[:, None] + (WR + (8, -8, 2)) * k_[:, None] - L1r) * .55
        s = le_long(P[q] * m, L2)
        d1, d2 = (np.min([dist_seg(P[q] * m, L[i], L[i + 1]) for i in range(len(L) - 1)], 0) for L in (L1, L2))
        t = (d1 / np.maximum(d1 + d2, 1e-6))[:, None]
        lib = np.zeros((len(q), len(O.nom)))
        lib[:, O.i("Torse")], lib[:, O.i("Avbras" + c)] = 1 - s, s
        W[q] = epouse(M_, W, P[q], chair, 8) * (1 - t) + lib * t
    q = np.where(e == "GORGE")[0]
    f = le_long(P[q], [(232, 0, 256), (211, 0, 260), (190, 0, 258), (168, 0, 238), (146, 0, 214)])
    h = (.9 * np.sin(PI * np.clip(f, 0, 1)) ** .7)[:, None]
    w = epouse(M_, W, P[q], chair, 8)
    mj = (.6 * (1 - doux(f, .05, .35)))[:, None]
    w *= 1 - mj
    w[:, O.i("Machoire")] += mj[:, 0]
    w *= 1 - h
    w[:, O.i("Goitre")] += h[:, 0]
    W[q] = w
    o_ = np.argsort(-W, 1)[:, :4]                               # quatre os au plus
    V = np.zeros_like(W)
    np.put_along_axis(V, o_, np.take_along_axis(W, o_, 1), 1)
    W = V / np.maximum(V.sum(1, keepdims=True), 1e-9)

    # ---- outils de pose
    WG = np.array((84, 98, 16.0))                               # poignet pose au sol
    BM = np.array((24, 0, -16.0))                               # du poignet a l'appui des griffes
    PLI = [((-.66, .20, .72), (-.95, .08, .26)), ((-.76, .13, .63), (-.97, .00, .14)), ((-.86, .04, .50), (-.99, -.05, .06))]
    p0 = Pose(O)
    p0.ik2("Bras_G", "Avbras_G", WG, (-1, .45, .1))
    Rr = p0.monde()[O.i("Avbras_G")][0]
    OUV = [(unit(q[1] - q[0]), unit(q[2] - q[1])) for q in DO]
    FER = [(Rr.T @ unit(np.array(x)), Rr.T @ unit(np.array(y))) for x, y in PLI]
    LON = [(np.linalg.norm(q[1] - q[0]), np.linalg.norm(q[2] - q[1])) for q in DO]

    def arc(u, v, k):
        w = math.acos(float(np.clip(u @ v, -1, 1)))
        return u if w < 1e-3 else (S((1 - k) * w) * u + S(k * w) * v) / S(w)

    def doigts(p, c, ouvre, plie=0, sol=None, plafond=None):
        """ouvre : 0 aile repliee, 1 aile tendue. plie : les doigts flechissent vers le haut (degres). sol : hauteur mini des bouts."""
        k = 1 if c == "_G" else -1
        m = np.array((1, k, 1.0))
        R0 = p.monde()[O.i("Avbras" + c)][0]
        for i in range(3):
            for j_, sg in enumerate("ab"):
                n = O.i("Doigt%d%s%s" % (i + 1, sg, c))
                d = rx(math.radians(plie * (.6 + .9 * j_))) @ arc(FER[i][j_], OUV[i][j_], ouvre)
                v = R0 @ (d * m)
                w = .55 * max(0.0, 1 - ouvre / .35)             # repliee, l'aile garde sa pente quand l'avant-bras balance
                if w > 0:
                    v = unit(v * (1 - w) + unit(np.array(PLI[i][j_])) * m * w)
                if sol is not None:
                    z0 = p.monde()[n][1][2]
                    if plafond is not None and v[2] > (plafond - z0) / LON[i][j_]:
                        h = max(-.95, min(.95, (plafond - z0) / LON[i][j_]))
                        v = unit(np.array((v[0], v[1], 0.0))) * math.sqrt(1 - h * h) + (0, 0, h)
                    bas = (sol - z0) / LON[i][j_]
                    if v[2] < bas:
                        v = unit(np.array((v[0], v[1], 0.0))) * math.sqrt(max(0.0, 1 - min(bas, .95) ** 2)) + (0, 0, min(bas, .95))
                p._oriente(n, tourne(R0 @ (OUV[i][j_] * m), v) @ R0)

    def bras(p, c, but, ouvre=0, plie=0, pitch=0, vers=(-1, .45, .1), sol=6, main=None, plafond=None):
        """Poignet amene en `but` (cote gauche, reflete a droite)."""
        k = 1 if c == "_G" else -1
        m = np.array((1, k, 1.0))
        p.ik2("Bras" + c, "Avbras" + c, np.asarray(but, float) * m, np.array(vers) * m)
        if main is None:
            p.plat("Main" + c, p=pitch)
        else:
            p.r("Main" + c, p=main)
        doigts(p, c, ouvre, plie, sol, plafond)

    def appui(p, c, dx=0, dy=0, dz=0, pitch=0, ouvre=0, plie=0):
        b = WG + BM + (dx, dy, dz)
        bras(p, c, b - ry(math.radians(pitch)) @ BM, ouvre, plie, pitch)

    def cou(p, k, y=0, tend=0):
        """k > 0 : le cou se ramasse en S ; tend > 0 : il se tend vers l'avant et le bas."""
        for i, (a_, b_) in enumerate(((-17, 26), (-15, 20), (9, 2), (13, -9))):
            p.r("Cou%d" % (i + 1), p=a_ * k + b_ * tend, y=y * .25)

    def tete(p, k, pi, y, r=0):
        p.mele("Tete", k, pi, y, r)
    T3 = Trois(O, (12, 48, 0), CH, JA_, .28, .22, kp=.55, arriere=(-62, 48, 0), repli=1.0)

    def gonfle(p, k):
        p.d("Goitre", x=5.5 * k, z=-8 * k)

    def repos(p, u, t):
        b = on(u, 0, 2)
        y = cle(u, (.06, 0), (.20, 26), (.36, 23), (.52, -24), (.72, -20), (.88, 0), (1, 0))
        l_ = bosse(u, .60, .68, .74, .84)                      # il hume l'air, la gueule entrouverte
        p.d("Bassin", x=2 * on(u), y=2.5 * on(u, .1), z=-7 + 1.6 * b).r("Bassin", r=1.6 * on(u, .1), p=.7 * b)
        p.r("Ventre", p=-1.0 * b).r("Torse", p=-1.6 * b, r=-1.2 * on(u, .1))
        cou(p, .35 + .07 * on(u, -.08, 2) + .25 * l_, y)
        tete(p, .75, 4 - 14 * l_ + 1.5 * b, y * 1.15, y * .25)
        p.r("Machoire", p=3 + 2 * on(u, .1, 2) + 9 * l_)
        gonfle(p, .25 + .25 * on(u, -.06, 2) + .5 * l_)
        queue(p, u, 5, 9, .13, 2)
        fr = bosse(u, .40, .43, .47, .52) * S(TAU * t * 6)      # un frisson parcourt les ailes
        for c, k in (("_G", 1), ("_D", -1)):
            appui(p, c, ouvre=.02 + .02 * on(u, .05 * k, 2) + .05 * bosse(u, .39, .43, .48, .55), plie=2 * b + 5 * fr)
        T3.pose(p, G=dict(dx=6, dy=5), D=dict(dx=-12, dy=5))

    def pas(duty, L_, h, z, amp, pen, tal, dec):
        def f(p, u, t):
            w, c_ = on(u, .02), C(TAU * u)
            p.d("Bassin", y=4 * w, z=z + 4 * amp * C(2 * TAU * (u - .32)), x=2 * on(u, .1, 2)).r("Bassin", r=3.6 * w, y=-7 * amp * c_, p=pen + 1.5 * on(u, .2, 2))
            p.r("Ventre", y=5 * amp * C(TAU * (u - .08)), p=-1.5 * on(u, .1, 2)).r("Torse", r=-5.5 * on(u, -.10), y=8 * amp * C(TAU * (u - .16)), p=-pen * .3 + 2.0 * amp * on(u, .35, 2))
            cou(p, .30 - pen * .02 + .09 * amp * on(u, .30, 2), -7 * amp * C(TAU * (u - .2)), pen * .035)
            tete(p, .7, 5 + pen * .3 + 1.6 * on(u, .2, 2), -2.5 * amp * C(TAU * (u - .24)), 1.5 * w)
            p.r("Machoire", p=4 + pen * .5 + 1.5 * on(u, .2, 2))
            gonfle(p, .2 + .2 * on(u, .1, 2))
            queue(p, u, 5, 9 * amp, .13, 3)
            T3.pas(p, u, duty, L_, h, dy=-4, talon=tal, avant=-12)
            for c, d in (("_G", dec), ("_D", dec + .5)):
                x, dz, r = foulee(u - d, duty, L_, h * 1.15, talon=tal * .8, avant=-10)
                l_ = max(0, dz) / h
                appui(p, c, x, 0, dz, r, ouvre=.03 + .05 * l_, plie=6 * amp * on(u, d + .3, 1))
        return f

    def morsure(p, u, t):
        """Le cou se ramasse, la gueule s'ouvre, puis toute la masse part vers l'avant. Contact a 42 %."""
        a_ = cle(u, (0, 0), (.27, 1), (.33, .97), (.41, 0), (1, 0))
        d = cle(u, (0, 0), (.29, -.04), (.42, 1), (.52, .94), (.76, .2), (1, 0))
        sc = S(TAU * t * 5.5) * bosse(u, .44, .48, .56, .68)    # il secoue sa prise
        p.d("Bassin", x=-20 * a_ + 34 * d, z=-7 - 10 * a_ - 12 * d).r("Bassin", p=-7 * a_ + 5 * d)
        p.r("Ventre", p=-4 * a_ + 4 * d).r("Torse", p=-7 * a_ + 8 * d, r=2 * sc)
        cou(p, .35 + 1.15 * a_ - .35 * d, 7 * sc, .98 * d)
        tete(p, .8, 6 + 12 * a_ + 16 * d, 13 * sc, 9 * sc)
        p.r("Machoire", p=3 + 36 * bosse(u, .20, .35, .395, .425) + 5 * bosse(u, .60, .66, .7, .82))
        gonfle(p, .3 + .5 * a_)
        for i in range(5):
            p.r("Queue%d" % (i + 1), p=(5 * a_ - 3 * d) * (1 - .1 * i), y=5 * on(u, -.08 * i) * bosse(u, 0, .2, .7, 1))
        for c, k in (("_G", 1), ("_D", -1)):
            m_ = bosse(u, .10, .22, .28, .38) if k > 0 else 0
            appui(p, c, dx=(26 if k > 0 else 0) * cle(u, (.22, 0), (.38, 1), (.70, 1), (.92, 0), (1, 0)), dz=14 * m_ + 9 * (k > 0) * bosse(u, .70, .78, .82, .92), pitch=0, ouvre=.05 + .16 * a_ + .10 * d, plie=8 * d)
        T3.pose(p, G=dict(dx=6, dy=5), D=dict(dx=-12, dy=5, pitch=20 * d))

    def souffle(p, u, t):
        """Il se dresse, les ailes s'ouvrent, la gorge se gonfle ; puis le jet, de 40 a 80 %."""
        a_ = cle(u, (0, 0), (.30, 1), (.36, 1), (.43, .30), (.78, .22), (.96, 0), (1, 0))      # dresse
        d = cle(u, (.34, 0), (.42, 1), (.78, .94), (.92, 0), (1, 0))                              # souffle
        inspi = bosse(u, .06, .30, .36, .46)
        tr = d * S(TAU * t * 14)
        bal = d * S(TAU * (u - .42) / .40)                      # le jet balaie
        p.d("Bassin", x=-16 * a_ + 10 * d, z=-7 - 9 * a_ - 8 * d + .5 * tr).r("Bassin", p=-19 * a_ + 2 * d)
        p.r("Ventre", p=-10 * a_ + 2 * d).r("Torse", p=-14 * a_ + 5 * d + .4 * tr, y=3 * bal)
        cou(p, .35 + .95 * a_ * (1 - d) + .25 * inspi - .30 * d, 13 * bal, .72 * d)
        tete(p, .85, 6 - 6 * inspi + 9 * d + .7 * tr, 15 * bal, -3 * bal)
        p.r("Machoire", p=3 + 7 * inspi + 33 * d + 1.2 * tr)
        gonfle(p, .2 + 1.5 * inspi + .15 * d + .1 * tr)
        for i in range(5):
            p.r("Queue%d" % (i + 1), p=(9 if i < 2 else 4) * a_ + 2 * d, y=(6 * on(u, .1 - .08 * i)) * bosse(u, 0, .2, .8, 1))
        lv = cle(u, (.04, 0), (.28, 1), (.36, 1), (.46, .80), (.76, .74), (.95, 0), (1, 0))
        for c, k in (("_G", 1), ("_D", -1)):
            q0, q1 = WG, np.array((42, 186, 214.0))
            q = q0 * (1 - lv) + q1 * lv + np.array((-24, 26, 0)) * 4 * lv * (1 - lv) * .5 + (0, 0, 5 * S(TAU * t * 1.4 + k) * lv)
            bras(p, c, q, ouvre=.02 + .80 * lv, plie=-10 * inspi + 14 * d * lv + 2.5 * tr, pitch=0 if lv < .02 else 28 * min(1, 3 * lv), sol=6)
        T3.pose(p, G=dict(dx=14, dy=9), D=dict(dx=-14, dy=9))

    def vol(p, u, t):
        """Vol sur place : la descente est ample et ouverte, la remontee repliee ; le corps monte et descend a contretemps."""
        w = u + .035 * S(TAU * u)                               # descente un peu plus lente que la remontee
        el, dn = C(TAU * w), S(TAU * w)
        up = max(0.0, -dn) ** 1.3
        cb = C(TAU * (u - .62))
        p.d("Bassin", z=118 + 14 * cb, x=4 * on(u, .2)).r("Bassin", p=-36 + 4 * on(u, .05))
        p.r("Ventre", p=4 - 2 * on(u, .1)).r("Torse", p=5 - 4 * on(u, .12))
        for i, a_ in enumerate((14, 17, 6, -2)):
            p.r("Cou%d" % (i + 1), p=a_ + 3.0 * on(u, -.05 - .06 * i))
        tete(p, .85, 9 + 2 * on(u, .1), 0)
        p.r("Machoire", p=6 + 3 * on(u, .3))
        gonfle(p, .3 + .3 * on(u, .3))
        for i in range(5):
            p.r("Queue%d" % (i + 1), p=(-4, 2, 7, 10, 12)[i] + 5 * on(u, -.12 - .1 * i), y=3 * on(u, -.1 * i))
        for c, k in (("_G", 1), ("_D", -1)):
            p.r("Bras" + c, r=k * (8 + 42 * el), y=-k * (4 + 9 * dn), p=9 * dn - 6 * up)
            p.r("Avbras" + c, r=k * (4 + 17 * C(TAU * (w - .09)) - 9 * up), y=-k * 26 * up, p=5 * dn)
            p.r("Main" + c, p=30, y=-12 * k)
            doigts(p, c, 1 - .30 * up, 13 * S(TAU * (w - .04)) - 4)
            q = on(u, -.12 + .03 * k)
            p.r("Cuisse" + c, p=22 + 5 * q + 4 * k, r=-6 * k).r("Jambe" + c, p=20 + 6 * on(u, -.2)).r("Metat" + c, p=-8 + 5 * on(u, -.28)).r("Pied" + c, p=46 + 6 * on(u, -.3))

    def mort(p, u, t):
        """Il se cabre une derniere fois, les ailes cherchent l'air, puis l'avant s'effondre ; le cou tombe en dernier."""
        s1 = bosse(u, .0, .13, .17, .32)
        a_ = cle(u, (.16, 0), (.30, .35), (.44, 1), (.49, .95), (.55, 1), (1, 1))                 # corps a terre
        n_ = cle(u, (.30, 0), (.46, .35), (.62, 1), (.67, .93), (.73, 1), (1, 1))                 # cou
        der = bosse(u, .78, .83, .85, .95)                      # dernier souffle
        p.d("Bassin", x=-10 * s1 + 14 * a_, z=-7 - 6 * s1 - 80 * a_ + 1.2 * der).r("Bassin", p=-15 * s1 + 3 * a_, r=6 * a_)
        p.r("Ventre", p=-6 * s1 + 1 * a_).r("Torse", p=-12 * s1 + 3 * a_ - 1.2 * der, r=2 * a_)
        for i, (x, z, r) in enumerate(((-16, 28, 0), (-14, 24, 4), (6, -8, 6), (10, -26, 6))):
            p.r("Cou%d" % (i + 1), p=x * (.35 + s1) * (1 - n_) + z * n_, y=11 * n_, r=r * n_)
        p.mele("Tete", .85, 5 - 16 * s1 - 5 * n_, 48 * n_, -16 * n_)
        p.r("Machoire", p=3 + 28 * bosse(u, .05, .13, .25, .40) + 9 * n_ + 5 * der)
        gonfle(p, .6 * s1 - .25 * n_ + .4 * der)
        for i in range(5):
            p.r("Queue%d" % (i + 1), p=5 * s1 + (9, 7, -1, -6, -5)[i] * a_, y=(-9 - 3 * i) * a_ + 9 * S(TAU * u * 3 - i) * bosse(u, .1, .2, .4, .6))
        for c, k in (("_G", 1), ("_D", -1)):
            l_ = bosse(u, .04, .16, .20, .36)
            fin = np.array((74, 208, 17.0)) if k > 0 else np.array((104, 132, 17.0))
            b_ = cle(u, (.18, 0), (.46, 1), (1, 1))
            q = WG * (1 - b_) + fin * b_ + np.array((-18, 54, 118)) * l_
            bras(p, c, q, ouvre=.02 + .75 * l_ + (.80 if k > 0 else .55) * b_ * (1 - l_), plie=-8 * l_, pitch=34 * l_, vers=(-1, .45, .1 + .9 * b_), sol=5, plafond=(300 * (1 - b_) + 34) if b_ > .3 else None)
            T3.pied(p, c, dx=(10 if k > 0 else -14) + 26 * a_, dy=5 + 26 * a_, dz=0, pitch=0, ouvre=.7 * a_, pm=-32 * a_)
    clips = [Clip("Repos", 5.5, repos), Clip("Marche", 1.5, pas(.64, 125, 24, -11, 1, 2, 38, .27), vitesse=125 / .64 / 1.5), Clip("Course", .80, pas(.46, 165, 36, -17, 1.4, 7, 46, .40), vitesse=165 / .46 / .8),
             Clip("Attaque", 1.1, morsure, False), Clip("Attaque2", 2.2, souffle, False), Clip("Vol", 1.2, vol), Clip("Mort", 2.6, mort, False)]
    raideur(M_, O, W, clips, {"Pied_G": (4, 48, 0), "Main_G": tuple(WR + BM)}, e)
    detache(M_, O, W, clips, 90, spec)
    return "C_Vouivre", M_, O, W, clips


# ================================================================== 7. Silure
def chaine_w(O, noms, f, k=.045):
    """Poids le long d'une chaine d'os : f (0 a 1) sur la longueur totale, raccord doux a chaque jointure."""
    l = np.array([np.linalg.norm(O.bout[O.i(n)] - O.tete[O.i(n)]) for n in noms])
    b = np.cumsum(l)[:-1] / l.sum()
    W = np.zeros((len(f), len(O.nom)))
    reste = np.ones(len(f))
    for n, x in zip(noms[:-1], b):
        m = doux(f, x - k, x + k)
        W[:, O.i(n)] += reste * (1 - m)
        reste = reste * m
    W[:, O.i(noms[-1])] += reste
    return W


@bete
def silure():
    M_ = Modele("C_Silure")
    e, t_ = etiquettes(M_), M_.C[:, 3]
    P = M_.P
    EP, CO, WR = np.array((62, 128, 128.0)), np.array((38, 232, 150.0)), np.array((132, 268, 40.0))
    GB = [(302, 104, 172), (352, 150, 176), (396, 214, 130), (420, 262, 62), (452, 290, 22), (505, 296, 12), (560, 276, 9)]
    PB = [[(x, y, 92), (x + 26, y * 1.18, 50), (x + 30, y * 1.25, 18), (x + 40 + l * .3, y * 1.5, 5)] for x, y, l in ((316, 36, 96), (290, 82, 112))]
    RM = eul(-9, 9, 8)
    HUB = np.array((-80, 0, 268.0)) + RM @ (np.array((50, 0, 113.0)) * 1.34)
    O = Os()
    O("Racine", None, (0, 0, 0), (0, 0, 10), 1, "-")
    O("Corps0", "Racine", (-400, 0, -190), (-335, 0, 0), 112)
    O("Corps1", "Corps0", (-335, 0, 0), (-215, 0, 155), 118)
    O("Corps2", "Corps1", (-215, 0, 155), (-70, 0, 204), 124)
    O("Torse", "Corps2", (-70, 0, 204), (70, 0, 196), 126)
    O("Tete", "Torse", (95, 0, 190), (320, 0, 190), 100, "-")
    O("Machoire", "Tete", (118, 0, 150), (310, 0, 110), 60, "-")
    O("Gorge", "Torse", (70, 0, 112), (170, 0, 88), 60, "-")
    O("Moulin", "Torse", (-80, 0, 268), (-60, 0, 450), 30, "-")
    O("Ailes", "Moulin", HUB, HUB + RM @ np.array((60, 0, 0.0)), 30, "-")
    O("Roseaux_G", "Torse", (-78, 60, 270), (-78, 60, 340), 30, "-")
    O("Roseaux_D", "Torse", (-78, -60, 270), (-78, -60, 340), 30, "-")
    O.pair("Bras", "Torse", EP, CO, 42, "@|")
    O.pair("Avbras", "Bras", CO, WR, 28, "@")
    O.pair("Main", "Avbras", WR, WR + (70, 0, -26), 30, "@")
    O.pair("Palme", "Main", WR + (66, 6, -22), WR + (150, 10, -34), 40, "-")
    for i in range(6):
        O.pair("Barbe%d" % (i + 1), "Barbe%d" % i if i else "Tete", GB[i], GB[i + 1], 8, "-")
    for j_, n in enumerate("AB"):
        for i in range(3):
            O.pair("Menton%s%d" % (n, i + 1), "Menton%s%d" % (n, i) if i else "Machoire", PB[j_][i], PB[j_][i + 1], 6, "-")
    grp(O, {"@": "BR"})
    inv, comp = M_.soude()
    nb = np.bincount(comp)
    chair = comp == int(np.argmax(nb))
    g = np.where(np.isin(e, ("BRG", "BRD")), e, "")
    W = poids(M_, O, g, net=2.4, lisse=6, petit=120)
    bride(M_, O, W, ("Bras_G", "Bras_D"), lambda P: np.where(e == "", np.clip((np.abs(P[:, 1]) - 78) / 50, 0, 1) * np.clip((190 - P[:, 2]) / 40, 0, 1), 1))
    # tete et machoire : franche dans la fente de la gueule, fondue derriere la commissure
    q = np.where(chair & (g == ""))[0]
    x, y, z = P[q].T
    T = doux(x, 48, 150)[:, None]
    d = x - (270 - 150 * np.sqrt(np.clip(1 - (y / 170) ** 2, 0, 1)))
    h = np.clip(-d * 1.1, 1.0, 75)
    kz = doux((z - 149) / h, -1, 1)[:, None]
    w = W[q] * (1 - T)
    w[:, O.i("Tete")] += (T * kz)[:, 0]
    w[:, O.i("Machoire")] += (T * (1 - kz))[:, 0]
    gg = .75 * np.exp(-((x - 105) / 55) ** 2 - (y / 85) ** 2) * doux(z, 150, 110)
    w *= 1 - gg[:, None]
    w[:, O.i("Gorge")] += gg
    W[q] = w
    # tout ce qui est plante dans la peau
    ANC = [((-196, 58, 240), (-222, 84, 402), 62)]
    for p0, d0, l0 in (((-30, 118, 268), (-.35, .85, .75), 92), ((-150, -106, 238), (-.5, -.9, .6), 74), ((96, -112, 262), (.15, -.75, .9), 58)):
        ANC.append((p0, np.array(p0) + unit(d0) * (l0 + 14), 13))
    rig_ = {"TETE": "Tete", "OEIL": "Tete", "MACH": "Machoire", "MOUL": "Moulin", "AILES": "Ailes"}
    spec = np.isin(e, tuple(rig_) + ("P1", "P2", "P3", "P4", "P5", "P6", "ARG", "ARD", "ROS"))
    libre = ~spec & ~chair
    dist = np.zeros(len(P))
    from mathutils.kdtree import KDTree
    ii = np.where(chair)[0]
    K = KDTree(len(ii))
    for a in ii:
        K.insert(P[a], int(a))
    K.balance()
    k = np.where(libre)[0]
    dist[k] = [K.find(P[a])[2] for a in k]
    mou = libre & (nb[comp] > 100)                              # cordes couchees et nageoire du dos : sommet par sommet
    W[mou] = epouse(M_, W, P[mou], chair, 8)
    recolle(M_, W, 120, spec | mou, chair)
    for a, b, r in ANC:
        k = libre & (dist > 3) & (P[:, 0] > -270) & (dist_seg(P, np.array(a, float), np.array(b, float)) < r)
        pris = np.zeros(len(nb), bool)
        pris[np.unique(comp[k & (nb[comp] < 100)])] = True
        q = pris[comp] | (k & mou)
        W[q] = epouse(M_, W, [a], chair, 10)[0]
    for a, b in rig_.items():
        colle_a(O, W, np.where(e == a)[0], b)
    q = np.where(e == "ROS")[0]
    ra = {}
    for a in q:                                                 # racine : le point le plus bas de chaque tige
        c = comp[a]
        if c not in ra or P[a, 2] < P[ra[c], 2]:
            ra[c] = a
    kk = list(ra)
    wr = dict(zip(kk, epouse(M_, W, P[[ra[c] for c in kk]], chair, 6)))
    t = (doux(t_[q], .0, 1.0) * .9)[:, None]
    W[q] = np.array([wr[comp[a]] for a in q]) * (1 - t)
    for c, k in (("_G", 1), ("_D", -1)):
        kq = np.array([P[ra[comp[a]], 1] * k > 0 for a in q])
        W[q[kq], O.i("Roseaux" + c)] += t[kq, 0]
    for c, k, nm in (("_G", 1, "ARG"), ("_D", -1, "ARD")):
        m = np.array((1, k, 1))
        q = np.where(e == nm)[0]
        f = doux(np.linalg.norm((P[q] * m - WR)[:, :2], axis=1), 48, 96)
        W[q] = 0
        W[q, O.i("Main" + c)], W[q, O.i("Palme" + c)] = 1 - f, f
        for lb, noms, L in (("P1" if k > 0 else "P2", ["Barbe%d" % i for i in range(1, 7)], GB), ("P3" if k > 0 else "P5", ["MentonA%d" % i for i in (1, 2, 3)], PB[0]), ("P4" if k > 0 else "P6", ["MentonB%d" % i for i in (1, 2, 3)], PB[1])):
            q = np.where(e == lb)[0]
            W[q] = chaine_w(O, [n + c for n in noms], le_long(P[q] * m, L), .04 if len(noms) > 3 else .10)
    o_ = np.argsort(-W, 1)[:, :4]
    V = np.zeros_like(W)
    np.put_along_axis(V, o_, np.take_along_axis(W, o_, 1), 1)
    W = V / np.maximum(V.sum(1, keepdims=True), 1e-9)

    # ---- outils de pose
    VC = np.array((-.53, .63, .58))
    RB = [unit(np.array(GB[i + 1], float) - GB[i]) for i in range(6)]
    LB = [float(np.linalg.norm(np.array(GB[i + 1], float) - GB[i])) for i in range(6)]
    HAUT = [unit(np.array(v)) for v in ((.30, .55, .78), (-.10, .45, .89), (-.55, .30, .78), (-.86, .10, .50), (-.97, -.10, .10), (-.90, -.20, -.35))]
    FOUET = [unit(np.array(v)) for v in ((.90, .22, -.36), (.88, .06, -.47), (.94, -.10, -.32), (.99, -.14, -.05), (.99, -.12, .0), (.99, -.10, .0))]
    MOU_ = [unit(np.array(v)) for v in ((.62, .60, -.50), (.50, .62, -.60), (.60, .75, -.28), (.55, .83, .0), (.40, .92, .0), (.20, .98, .0))]

    def arc(u, v, k):
        w = math.acos(float(np.clip(u @ v, -1, 1)))
        return u if w < 1e-3 else (S((1 - k) * w) * u + S(k * w) * v) / S(w)

    def barbe(p, c, dirs, sol=7):
        """Directions (cote gauche, repere du modele) de chaque os du grand barbillon ; il se couche sur le sol au lieu de le traverser."""
        m = np.array((1, 1 if c == "_G" else -1, 1.0))
        for i in range(6):
            n = O.i("Barbe%d%s" % (i + 1, c))
            v = unit(np.asarray(dirs[i], float)) * m
            z0 = p.monde()[n][1][2]
            bas = float(np.clip((sol - z0) / LB[i], -1, .8))
            if v[2] < bas:
                v = unit(np.array((v[0], v[1], 0.0))) * math.sqrt(1 - bas * bas) + (0, 0, bas)
            p._oriente(n, tourne(RB[i] * m, v))

    def flotte(p, u, c, dirs, a, cyc=1, dec=0.0):
        """Le barbillon tate l'eau et la vase : onde lente de la racine vers le bout."""
        L = []
        for i, d in enumerate(dirs):
            k = a * (.35 + .22 * i)
            L.append(rota((0, 0, 1), k * on(u, dec - .11 * i, cyc)) @ rota((0, 1, 0), .8 * k * on(u, dec + .3 - .11 * i, cyc)) @ d)
        barbe(p, c, L)

    def menton(p, u, a, cyc=1, tire=0):
        for c, k in (("_G", 1), ("_D", -1)):
            for n, d in (("A", 0), ("B", .2)):
                for i in range(3):
                    p.r("Menton%s%d%s" % (n, i + 1, c), p=tire * (1 - .2 * i) + a * (1 + .3 * i) * on(u, d - .12 * i + .1 * k, cyc), r=.7 * a * on(u, d + .4 - .12 * i, cyc))
                au_sol(p, ["Menton%s%d%s" % (n, i + 1, c) for i in range(3)], 5)

    def corps(p, lev=0, av=0, r=0, y=0, tete=0):
        """lev > 0 : l'avant se dresse (degres) ; av : il sort de la fosse (cm)."""
        p.d("Corps0", x=.75 * av, z=.65 * av)
        p.r("Corps1", p=-.55 * lev, y=.35 * y, r=.2 * r).r("Corps2", p=-.30 * lev, y=.35 * y, r=.4 * r).r("Torse", p=-.15 * lev, y=.30 * y, r=.4 * r)
        p.r("Tete", p=tete)

    def main_(p, c, but=WR, pitch=0, palme=0, y=0, r=0, vers=VC):
        m = np.array((1, 1 if c == "_G" else -1, 1.0))
        p.ik2("Bras" + c, "Avbras" + c, np.asarray(but, float) * m, vers * m)
        p.plat("Main" + c, p=pitch, y=y * m[1], r=r * m[1]).r("Palme" + c, p=palme)

    def moulin(p, u, t, a, tourne_=0, cyc=1):
        p.r("Moulin", r=a * on(u, -.1, cyc), p=.7 * a * on(u, .15, cyc))
        autour(p, "Ailes", RM @ np.array((1, 0, 0.0)), tourne_)
        for c, k in (("_G", 1), ("_D", -1)):
            p.d("Roseaux" + c, x=(3 + 1.6 * a) * on(u, .08 * k, cyc), y=(3 + 1.6 * a) * on(u, .3 + .08 * k, cyc))

    def repos(p, u, t):
        b = on(u, 0, 2)
        corps(p, 1.2 * b + 1.0 * on(u, .2), 5 * on(u, .1), 1.4 * on(u, .05), 3.2 * on(u), 1.5 - 1.6 * on(u, -.08, 2))
        g_ = bosse(u, .55, .62, .66, .76)                      # une grande goulee
        p.r("Tete", p=-4 * g_).r("Machoire", p=2.5 + 2 * on(u, -.05, 2) + 15 * g_)
        p.d("Gorge", z=-6 * (.5 + .5 * on(u, -.1, 2)) - 12 * bosse(u, .60, .68, .72, .84))
        menton(p, u, 5)
        cr = 6 * on(u, .1) + 5 * bosse(u, .30, .315, .40, .48) + 1.2 * S(TAU * u * 12) * bosse(u, .29, .31, .33, .40)
        moulin(p, u, t, .7, cr)
        flotte(p, u, "_G", RB, 9, 1, 0)
        flotte(p, u, "_D", RB, 9, 1, .37)
        gr = bosse(u, .16, .22, .25, .30)                      # la main se souleve et se repose, les doigts jouent
        main_(p, "_G", WR + (12 * gr, 6 * gr, 30 * gr), 12 * gr, -18 * gr + 2 * b)
        main_(p, "_D", WR, 0, 2 * on(u, .3, 2))

    def claque(p, u, t):
        """La main droite se leve et retombe a plat de tout son poids. Contact a 45 %."""
        a_ = cle(u, (0, 0), (.30, 1), (.37, 1), (.45, 0), (1, 0))
        d = cle(u, (0, 0), (.36, 0), (.45, 1), (.62, .95), (.90, 0), (1, 0))
        ch = bosse(u, .44, .47, .49, .72)
        corps(p, 13 * a_ - 5 * d, 16 * a_ + 34 * d, -9 * a_ + 8 * d, 7 * a_ - 9 * d, -5 * a_ + 5 * d)
        p.r("Machoire", p=3 + 19 * bosse(u, .10, .34, .42, .55))
        p.d("Gorge", z=-12 * a_ - 9 * ch)
        menton(p, u, 7, 2, -9 * a_ + 7 * d)
        moulin(p, u, t, .6 + 2.6 * ch * abs(S(TAU * t * 4)), 13 * a_ - 22 * d + 5 * ch * S(TAU * t * 4))
        for c, dc in (("_G", 0), ("_D", .3)):
            flotte(p, u, c, [arc(x, h_, .38 * a_) for x, h_ in zip(RB, HAUT)], 9, 1, dc)
        main_(p, "_G", WR + (0, 6 * a_, 0))
        q0, q1, q2 = WR, np.array((150, 262, 318.0)), np.array((236, 196, 38.0))
        q = q0 + (q1 - q0) * a_ + (q2 - q0) * d + np.array((30, 0, 10)) * 4 * a_ * d
        l_ = bosse(u, .74, .80, .86, .94)
        main_(p, "_D", q + (0, 0, 26 * l_), -62 * a_ + 10 * l_, -26 * a_ + 24 * bosse(u, .37, .41, .43, .455), vers=VC + np.array((0, .2, .3)) * a_)

    def fouet(p, u, t):
        """Les deux grands barbillons se dressent en arriere, puis fouettent droit devant, de la racine au bout. Contact a 46 %."""
        a_ = cle(u, (0, 0), (.30, 1), (.35, 1), (.44, 0), (1, 0))
        d = cle(u, (0, 0), (.34, 0), (.44, 1), (.58, .9), (.90, 0), (1, 0))
        corps(p, 11 * a_ - 5 * d, -10 * a_ + 26 * d, 0, 4 * S(TAU * u) * a_, -12 * a_ + 9 * d)
        p.r("Machoire", p=3 + 9 * a_ + 13 * bosse(u, .36, .43, .55, .75))
        p.d("Gorge", z=-10 * a_)
        menton(p, u, 7, 2, 10 * a_ - 12 * d)
        moulin(p, u, t, .8 + d, 9 * a_ - 14 * d)
        for c, dc in (("_G", 0), ("_D", .018)):
            L = []
            for i in range(6):
                v = u - .013 * i - dc                           # chaque anneau part apres le precedent
                h_ = cle(v, (0, 0), (.27, 1), (1, 1))
                f = cle(v, (.33, 0), (.42, 1), (1, 1))
                r = cle(v, (.60, 0), (.88, 1), (1, 1))
                x = arc(arc(arc(RB[i], HAUT[i], h_), FOUET[i], f), RB[i], r)
                L.append(rota((0, 1, 0), 7 * S(TAU * t * 3.2 - .8 * i) * bosse(u, .45, .50, .56, .75)) @ x)
            barbe(p, c, L)
        for c in ("_G", "_D"):
            main_(p, c, WR, 0, -8 * a_ + 5 * d)

    def gueule(p, u, t):
        """Il se dresse hors de la fosse, la gueule s'ouvre et aspire ; puis il s'abat et referme tout. Contact a 52 %."""
        a_ = cle(u, (0, 0), (.30, 1), (.40, 1.04), (.52, 0), (1, 0))
        d = cle(u, (0, 0), (.38, 0), (.52, 1), (.64, .96), (.92, 0), (1, 0))
        o_ = cle(u, (.08, 0), (.30, .85), (.44, 1), (.50, .8), (.535, 0), (1, 0))
        ch = bosse(u, .51, .54, .56, .80)
        asp = bosse(u, .22, .30, .38, .46) * S(TAU * t * 11)
        corps(p, 24 * a_ - 8.5 * d, 30 * a_ + 84 * d, 0, 3 * on(u, .1, 2) * a_, -13 * a_ + 9 * d - 6 * o_ * (1 - a_))
        p.r("Machoire", p=2.5 + 41 * o_ + .8 * asp + 7 * bosse(u, .62, .67, .70, .80))
        p.d("Gorge", z=-26 * o_ - 10 * ch, x=6 * o_)
        menton(p, u, 8, 3, -26 * o_ + 10 * ch)
        moulin(p, u, t, .8 + 2.5 * ch * abs(S(TAU * t * 3.5)), 18 * a_ - 26 * d + 1.5 * asp)
        for c, dc in (("_G", 0), ("_D", .3)):
            flotte(p, u, c, [arc(arc(x, h_, .62 * min(1, a_)), f_, .55 * d) for x, h_, f_ in zip(RB, HAUT, FOUET)], 10, 2, dc)
        for c, k in (("_G", 1), ("_D", -1)):
            l_ = bosse(u, .30, .40, .44, .52)
            r_ = bosse(u, .74 + .05 * k, .80 + .05 * k, .82 + .05 * k, .90 + .05 * k)
            main_(p, c, WR + (58 * d - 14 * a_, 26 * d + 14 * a_, 74 * l_ + 24 * r_), -24 * l_ + 10 * r_, -14 * l_)

    def mort(p, u, t):
        """Un dernier dressement, un rale, puis la masse retombe et glisse dans la fosse ; le moulin s'incline."""
        s1 = cle(u, (0, 0), (.16, 1), (.24, 1.05), (.42, 0), (1, 0))
        a_ = cle(u, (.22, 0), (.44, 1), (.49, .94), (.55, 1), (1, 1))
        g_ = cle(u, (.50, 0), (.92, 1), (1, 1))                  # il glisse vers la fosse
        ch = bosse(u, .43, .46, .48, .72)
        der = bosse(u, .74, .80, .82, .92)
        corps(p, 19 * s1 - 6.5 * a_ + .6 * der, 18 * s1 - 10 * a_ - 22 * g_, 5 * s1 - 6 * a_, 6 * S(TAU * u * 2) * s1 + 5 * a_, -12 * s1 + .5 * a_)
        p.r("Tete", r=-5 * a_).r("Machoire", p=3 + 30 * bosse(u, .06, .15, .27, .42) + 3 * a_ + 5 * der)
        p.d("Gorge", z=-15 * s1 + 9 * a_ - 5 * der)
        menton(p, u, 7 * (1 - a_), 3, -10 * s1 - 24 * a_)
        moulin(p, u, t, 1.5 * s1 + 2.2 * ch * abs(S(TAU * t * 3.3)), 20 * s1 - 74 * cle(u, (.42, 0), (.60, 1.08), (.70, .96), (.78, 1), (1, 1)))
        p.r("Moulin", r=11 * cle(u, (.46, 0), (.70, 1), (.76, .94), (.84, 1), (1, 1)), p=6 * a_)
        for c, dc in (("_G", 0), ("_D", .3)):
            flotte(p, u, c, [arc(arc(x, h_, .45 * max(0, min(1, s1))), m_, a_) for x, h_, m_ in zip(RB, HAUT, MOU_)], 14 * (1 - a_), 2, dc)
        for c, k in (("_G", 1), ("_D", -1)):
            l_ = bosse(u, .08, .17, .23, .40)
            main_(p, c, WR + (np.array((26, 34, -4.0)) if k > 0 else np.array((-34, 46, -4.0))) * a_ + (0, 0, 60 * l_), -20 * l_, -12 * l_, y=(-14 if k > 0 else 42) * a_)
    clips = [Clip("Repos", 6.0, repos), Clip("Attaque", 1.6, claque, False), Clip("Attaque2", 1.7, fouet, False), Clip("Attaque3", 2.3, gueule, False), Clip("Mort", 3.4, mort, False)]
    raideur(M_, O, W, clips, {}, e)
    k = (P[:, 0] > -110) & chair                                # l'avant ne doit pas s'enfoncer dans le sol
    for c in clips:
        L = [deforme(M_, O, W, pose_a(O, c, i / c.n))[0] for i in range(0, c.n + 1, 2)]
        z = [float(X[k, 2].min()) for X in L]
        i = int(np.argmin(z))
        j_ = np.where(k)[0][int(np.argmin(L[i][k, 2]))]
        ho = [X[chair & (np.abs(X[:, 2]) < 12) & (P[:, 0] < -150), 0] for X in L]
        log("avant %-9s z mini %.1f a u=%.2f (%s, repos %s)  portee x %.0f  trou x %.0f..%.0f" % (c.nom, z[i], 2 * i / c.n, O.nom[int(np.argmax(W[j_]))], P[j_].round(0).tolist(), max(float(X[:, 0].max()) for X in L), min(float(q.min()) for q in ho if len(q)), max(float(q.max()) for q in ho if len(q))))
    detache(M_, O, W, clips, 120, spec)
    return "C_Silure", M_, O, W, clips


# ================================================================== 8. Givrette
def quatre(W):
    """Quatre os au plus par sommet, somme 1."""
    o_ = np.argsort(-W, 1)[:, :4]
    V = np.zeros_like(W)
    np.put_along_axis(V, o_, np.take_along_axis(W, o_, 1), 1)
    return V / np.maximum(V.sum(1, keepdims=True), 1e-9)


@bete
def givrette():
    M_ = Modele("C_Givrette")
    e = etiquettes(M_)
    P = M_.P
    HE, BO, WR = np.array((-3, 11.2, 3.5)), np.array((11, 11.8, 0.0)), np.array((13.8, 7.0, 25.2))
    LB = np.linalg.norm(np.array((5, 8.5, 35)) - (6.5, 11.2, 27.5)) + np.linalg.norm(np.array((6.5, 11.2, 27.5)) - WR)
    PE = [(13, 5, 38.5), (16.2, 6.8, 30.5), (16.8, 7, 24), (16.6, 6.6, 17.5)]
    O = Os()
    O("Racine", None, (0, 0, 0), (0, 0, 10), 1, "-")
    O("Bassin", "Racine", (-3, 0, 12), (-1, 0, 19), 13)
    O("Ventre", "Bassin", (-1, 0, 20), (1, 0, 28), 12)
    O("Thorax", "Ventre", (1, 0, 29), (3, 0, 38), 10.5)
    O("Cou", "Thorax", (3, 0, 40), (5, 0, 45), 8)
    O("Tete", "Cou", (5, 0, 47), (15, 0, 49), 9)
    O("Truffe", "Tete", (17, 0, 48.5), (20, 0, 48.9), 2, "P4")
    O.pair("Paupiere", "Tete", (12, 4.75, 50.7), (14, 6.5, 51), 2, "-")
    O.pair("Oreille", "Tete", (2, 6.4, 54.8), (1.5, 8, 62), 3, "-")
    O("Queue1", "Bassin", (-12, 0, 8), (-22, 0, 5.5), 6)
    O("Queue2", "Queue1", (-22, 0, 5.5), (-33, 1.5, 6), 5)
    O.pair("Bras", "Thorax", (5, 8.5, 35), (6.5, 11.2, 27.5), 4.4, "@|")
    O.pair("Avbras", "Bras", (6.5, 11.2, 27.5), WR, 3.2, "@")
    O.pair("Main", "Avbras", WR, (18, 6.8, 22.5), 2.6, "AV")
    O.pair("Cuisse", "Bassin", (0, 9, 13), (9, 11.5, 12), 6.5, "%|")
    O.pair("Jambe", "Cuisse", (9, 11.5, 12), HE, 5, "%|")
    O.pair("Pied", "Jambe", HE, (14, 11.8, 1.5), 4.4, "%")
    for i in range(3):
        O("Echarpe%d" % (i + 1), "Echarpe%d" % i if i else "Thorax", PE[i], PE[i + 1], 3, "-")
    grp(O, {"@": "BR", "%": "JA"})
    O.grp = [q.replace("_", "") if q in ("AV_G", "AV_D") else q for q in O.grp]
    inv, comp = M_.soude()
    nb = np.bincount(comp)
    chair = comp == int(np.argmax(nb))
    g = np.where(np.isin(e, ("BRG", "BRD", "JAG", "JAD")), e, "")
    W = poids(M_, O, g, net=2.6, lisse=5, petit=300)
    bride(M_, O, W, ("Bras_G", "Bras_D"), lambda P: np.where(e == "", np.clip((np.abs(P[:, 1]) - 5) / 4, 0, 1) * np.clip((41 - P[:, 2]) / 5, 0, 1), 1))
    bride(M_, O, W, ("Cuisse_G", "Cuisse_D", "Jambe_G", "Jambe_D"), lambda P: np.where(e == "", np.clip((np.abs(P[:, 1]) - 4.5) / 5, 0, 1) * np.clip((24 - P[:, 2]) / 8, 0, 1), 1))
    dur = {"OEIL": "Tete", "P2": "Paupiere_G", "P3": "Paupiere_D", "P4": "Truffe", "ORG": "Oreille_G", "ORD": "Oreille_D", "AVG": "Main_G", "AVD": "Main_D"}
    spec = np.isin(e, tuple(dur) + ("P1", "ECH")) & ~chair
    recolle(M_, W, 300, spec, chair)
    for a, b in dur.items():
        colle_a(O, W, np.where((e == a) & ~chair)[0], b)
    q = np.where((e == "TETE") & ~chair & (P[:, 0] > 9))[0]      # incisives, moustaches
    colle_a(O, W, q, "Tete")
    q = np.where((e == "ECH") & ~chair)[0]
    W[q] = epouse(M_, W, P[q], chair, 30)
    for n in ("Bras_G", "Bras_D", "Tete"):
        W[q, O.i("Thorax" if n != "Tete" else "Cou")] += W[q, O.i(n)]
        W[q, O.i(n)] = 0
    q = np.where(e == "P1")[0]
    ct = chaine_w(O, ["Echarpe1", "Echarpe2", "Echarpe3"], le_long(P[q], PE), .12)
    f = doux(P[q, 2], 40, 34)[:, None]
    W[q] = 0
    W[q, O.i("Thorax")] = 1
    W[q] = W[q] * (1 - f) + ct * f
    W = quatre(W)

    def pied(p, c, dx=0, dy=0, dz=0, pitch=0, mini=0.0):
        k = 1 if c == "_G" else -1
        m = np.array((1, k, 1))
        b = (BO + (dx, dy, dz)) * m
        q = b + ry(math.radians(pitch)) @ ((HE - BO) * m)
        q = dessous(p, "Cuisse" + c, q, mini) if mini else q
        p.ik2("Cuisse" + c, "Jambe" + c, q, pole(p, "Cuisse" + c, q, 1, .30 * k))
        p.plat("Pied" + c, p=pitch)

    def main_(p, c, but, pitch=0, y=0, vers=(-.75, .95, -.4)):
        k = 1 if c == "_G" else -1
        m = np.array((1, k, 1))
        q = np.asarray(but, float) * m
        q = portee(p, "Bras" + c, q, LB) if vers is None else q
        p.ik2("Bras" + c, "Avbras" + c, q, np.array(vers) * m if vers is not None else pole(p, "Bras" + c, q, -1, .55 * k))
        p.plat("Main" + c, p=pitch, y=y * k)

    def mains(p, u, a=0, z=0, cyc=1):
        """Les mains devant la poitrine : elles suivent le thorax."""
        R, T = p.monde()[O.i("Thorax")]
        for c, k in (("_G", 1), ("_D", -1)):
            q = T + R @ (WR * (1, k, 1) - O.tete[O.i("Thorax")] + (0, 0, z + a * on(u, .15 * k, cyc)))
            p.ik2("Bras" + c, "Avbras" + c, q, R @ np.array((-.75, .95 * k, -.4)))
            p.r("Main" + c, p=14 * a * on(u, .15 * k + .1, cyc))

    def yeux(p, k):
        for c, s in (("_G", 1), ("_D", -1)):
            autour(p, "Paupiere" + c, (-.78 * s, .62, 0), 74 * k)

    def flaire(p, t, k):
        p.d("Truffe", z=.30 * k * S(TAU * t * 5.5), x=.12 * k * S(TAU * t * 5.5 + 1))

    def pan(p, u, a, cyc=1, pp=0, r=0):
        for i in range(3):
            p.r("Echarpe%d" % (i + 1), p=pp * (1 - .2 * i) + a * on(u, -.10 * i, cyc), r=r * (1 - .3 * i) + .7 * a * on(u, .25 - .10 * i, cyc))

    def repos(p, u, t):
        b = on(u, 0, 3)
        d_ = bosse(u, .34, .40, .60, .68)                      # elle se dresse, curieuse
        y = cle(u, (.05, 0), (.08, 24), (.20, 24), (.23, -6), (.32, -6), (.36, 0), (.44, -30), (.54, -28), (.58, 14), (.66, 12), (.70, 0), (1, 0))
        r = cle(u, (.08, 0), (.11, 9), (.20, 9), (.23, 0), (.44, 0), (.47, -14), (.54, -14), (.58, 0), (1, 0))
        fr = bosse(u, .76, .80, .90, .95)                      # elle se frotte le museau
        p.d("Bassin", z=.2 + 2.6 * d_, x=.8 * d_).r("Bassin", p=-3 * d_ + 5 * fr)
        p.r("Ventre", p=.8 * b + 1 * d_ + 7 * fr).r("Thorax", p=-1.2 * b - 2 * d_ + 9 * fr, y=.12 * y)
        p.r("Cou", p=-2 * d_ + 6 * fr, y=.35 * y).r("Tete", p=2 - 5 * d_ + 7 * fr + 1.0 * b, y=.50 * y, r=r)
        flaire(p, t, bosse(u, .10, .12, .18, .22) + bosse(u, .24, .26, .32, .36) + bosse(u, .45, .47, .54, .58))
        yeux(p, bosse(u, .06, .075, .08, .10) + bosse(u, .41, .425, .43, .45) + bosse(u, .69, .705, .71, .73) + .85 * bosse(u, .77, .80, .90, .93))
        for c, k in (("_G", 1), ("_D", -1)):
            tr = bosse(u, .26 if k > 0 else .50, .27 if k > 0 else .51, .28 if k > 0 else .52, .30 if k > 0 else .54)
            p.r("Oreille" + c, p=-10 * d_ + 22 * tr + 10 * fr, y=k * 12 * tr, r=-k * (6 * d_ - 8 * fr))
        p.r("Queue1", y=6 * on(u) + 12 * on(u, 0, 6) * bosse(u, .55, .58, .64, .70), p=-3 * d_).r("Queue2", y=9 * on(u, -.12) + 14 * on(u, -.1, 6) * bosse(u, .55, .58, .64, .70))
        pan(p, u, 1.6, 2, 2 * d_)
        if fr > .001:
            R, T = p.monde()[O.i("Tete")]
            Rt, Tt = p.monde()[O.i("Thorax")]
            for c, k in (("_G", 1), ("_D", -1)):
                w = S(TAU * t * 3.2 + (0 if k > 0 else .5))
                q0 = Tt + Rt @ (WR * (1, k, 1) - O.tete[O.i("Thorax")] + (0, 0, .3 * b))
                q1 = T + R @ (np.array((13.5 + 1.5 * w, k * 4.9, 43.0 + 2.6 * w)) - O.tete[O.i("Tete")])
                p.ik2("Bras" + c, "Avbras" + c, q0 * (1 - fr) + q1 * fr, Rt @ np.array((-.75, .95 * k, -.4)))
                p.r("Main" + c, p=-40 * fr, y=-18 * k * fr)
        else:
            mains(p, u, .3, 0, 3)
        for c in ("_G", "_D"):
            pied(p, c)

    def pas(duty, L_, h, x0, amp, bond=False):
        def f(p, u, t):
            w, c_ = on(u, .02), C(TAU * u)
            if bond:                                            # course par petits bonds : les deux arriere, puis les deux avant
                fl = C(TAU * (u - .02))
                p.d("Bassin", x=-6, z=5.5 + 3.2 * C(TAU * (u - .62)) ).r("Bassin", p=50 + 13 * C(TAU * (u - .86)))
                p.r("Ventre", p=15 + 10 * fl).r("Thorax", p=13 + 7 * fl)
                cq, tq = -34 - 8 * fl, 4 * on(u, .2)
            else:
                p.d("Bassin", x=-6 + .5 * on(u, .1, 2), y=1.5 * w, z=4.6 + .8 * C(2 * TAU * (u - .33))).r("Bassin", p=52, r=0)
                p.L[O.i("Bassin")] = eul(0, -7 * c_, 4 * w) @ p.L[O.i("Bassin")]
                p.r("Ventre", p=14, r=-6 * c_).r("Thorax", p=12 + 1.5 * on(u, .2, 2), r=-8 * C(TAU * (u - .1)))
                cq, tq = -36, 2.0 * on(u, .15, 2)
            p.r("Cou", p=cq)
            p.mele("Tete", .96, 5 + tq, -2 * c_ * (not bond), 1.5 * w * (not bond))
            flaire(p, t, .6)
            for c, k in (("_G", 1), ("_D", -1)):
                p.r("Oreille" + c, p=8 * amp + 5 * amp * on(u, .1, 1 if bond else 2))
            p.mele("Queue1", .9, 4 + 5 * on(u, .3, 1 if bond else 2), 9 * on(u, .2) * (not bond))
            p.r("Queue2", p=5 * on(u, .15, 1 if bond else 2), y=12 * on(u, .05) * (not bond))
            p.mele("Echarpe1", .95, 66 + 7 * on(u, .1, 2), 0, 34)
            p.r("Echarpe2", p=10 + 9 * on(u, 0, 2)).r("Echarpe3", p=4 + 10 * on(u, -.12, 2))
            for c, s, s2 in (("_G", 0, .25), ("_D", .5, .75)):
                if bond:
                    s, s2 = (.0 if c == "_G" else .05), (.47 if c == "_G" else .56)
                x, z, r = foulee(u - s, duty, L_, h * .8, talon=27, avant=-6)
                pied(p, c, -7 + x, -1.2, z, r)
                x, z, r = foulee(u - s2, duty, L_ * (1 if not bond else .92), h * .6, talon=40, avant=-14)
                main_(p, c, (x0 + x, 7.4, 4.0 + z), r, 0, None)
        return f

    def content(p, u, t):
        """Deux petits sauts de joie, les mains qui battent, puis elle se secoue."""
        h1, h2 = bosse(u, .12, .19, .21, .29), bosse(u, .38, .45, .47, .55)
        c1, c2, c3 = bosse(u, .02, .09, .10, .15), bosse(u, .28, .32, .34, .40), bosse(u, .54, .58, .60, .70)
        h, c_ = h1 + h2, c1 + c2 + c3
        sh = bosse(u, .68, .72, .84, .92) * S(TAU * t * 9)
        p.d("Bassin", z=.2 + 15 * h - 1.8 * c_, x=2 * h1 - 2 * h2).r("Bassin", p=8 * c_ - 7 * h, y=14 * h1 - 14 * h2 + 5 * sh)
        p.r("Ventre", p=7 * c_ - 4 * h, y=4 * sh).r("Thorax", p=7 * c_ - 8 * h, y=6 * sh)
        p.r("Cou", p=-6 * c_ - 3 * h, y=5 * sh).r("Tete", p=-6 * c_ - 8 * h + 3 * bosse(u, .66, .7, .9, 1), y=8 * sh, r=10 * h1 - 10 * h2 + 9 * sh)
        yeux(p, .75 * bosse(u, .14, .19, .24, .30) + .75 * bosse(u, .40, .45, .50, .56) + 1.0 * bosse(u, .68, .71, .86, .90))
        for c, k in (("_G", 1), ("_D", -1)):
            p.r("Oreille" + c, p=-14 * c_ + 26 * h + 14 * sh * k, r=-k * 12 * h)
        p.r("Queue1", p=-24 * h + 6 * c_, y=16 * S(TAU * t * 5) * bosse(u, .05, .12, .6, .8) + 8 * sh).r("Queue2", p=-18 * h, y=20 * S(TAU * t * 5 - .8) * bosse(u, .05, .12, .6, .8) + 10 * sh)
        pan(p, u, 3, 3, -34 * h + 10 * c_, 12 * sh)
        R, T = p.monde()[O.i("Thorax")]
        bat = bosse(u, .10, .15, .56, .66)
        for c, k in (("_G", 1), ("_D", -1)):
            cl = .5 + .5 * S(TAU * t * 6)
            q = np.array((16.5, 7.0 + 3.6 * cl, 33.0 + 3 * h)) * bat + WR * (1 - bat)
            p.ik2("Bras" + c, "Avbras" + c, T + R @ (q * (1, k, 1) - O.tete[O.i("Thorax")]), R @ np.array((-.75, .95 * k, -.4)))
            p.r("Main" + c, p=-34 * bat, y=-22 * k * bat)
            z = max(0.0, 15 * h - 4.0 * min(1, 3 * h))
            pied(p, c, -1.5 * h, 0, z, 30 * h)

    def mort(p, u, t):
        """Elle baille, ses yeux se ferment, elle se roule en boule sur sa queue."""
        ba = bosse(u, .04, .14, .20, .30)
        a = cle(u, (.20, 0), (.62, 1), (1, 1))
        b = cle(u, (.34, 0), (.78, 1), (1, 1))
        so = bosse(u, .80, .88, .90, .99)
        p.d("Bassin", z=.2 - 1.6 * a + .3 * so, x=-1 * a).r("Bassin", p=-3 * ba + 43 * a, r=-4 * b)
        p.r("Ventre", p=-3 * ba + 27 * a - .8 * so, r=-20 * b).r("Thorax", p=-5 * ba + 20 * a - 1.2 * so, r=-24 * b)
        p.r("Cou", p=-9 * ba + 6 * a, r=-26 * b)
        p.r("Tete", p=-14 * ba - 8 * a, r=-18 * b, y=-30 * b)
        yeux(p, .9 * bosse(u, .06, .12, .20, .26) + cle(u, (.22, 0), (.40, .6), (.44, .35), (.56, 1), (1, 1)) * (u > .20))
        flaire(p, t, .5 * bosse(u, .30, .34, .40, .46))
        for c, k in (("_G", 1), ("_D", -1)):
            p.r("Oreille" + c, p=12 * ba + 34 * b, r=-k * 10 * b)
        p.r("Queue1", p=-40 * a, y=-58 * b).r("Queue2", y=-62 * b, p=4 * b)
        pan(p, u, 1.5, 2, 0)
        p.mele("Echarpe1", .9 * a, 58, 20, 40 * a)
        R, T = p.monde()[O.i("Thorax")]
        for c, k in (("_G", 1), ("_D", -1)):
            q0 = T + R @ (WR * (1, k, 1) - O.tete[O.i("Thorax")])
            q1 = np.array((21.0 if k > 0 else 25.0, 9.0 if k > 0 else -1.0, 4.4))
            q = q0 * (1 - a) + q1 * a
            p.ik2("Bras" + c, "Avbras" + c, q, (1 - a) * (R @ np.array((-.75, .95 * k, -.4))) + a * np.array((-.6, .9 * k, .3)))
            p.mele("Main" + c, a, 6, 16)
            pied(p, c, 1.5 * a, 1.2 * a)
    clips = [Clip("Repos", 5.2, repos), Clip("Marche", .56, pas(.60, 20, 5, 17, 1), vitesse=20 / .60 / .56), Clip("Course", .40, pas(.36, 24, 7, 17, 1.6, True), vitesse=24 / .36 / .40),
             Clip("Attaque", 1.6, content, False), Clip("Mort", 2.2, mort, False)]

    def sur_neige(f):
        """L'echarpe traine sur la neige au lieu de la traverser."""
        def g_(p, u, t):
            f(p, u, t)
            au_sol(p, ("Echarpe1", "Echarpe2", "Echarpe3"), 1.6)
        return g_
    for c in clips[1:]:
        c.f = sur_neige(c.f)
    raideur(M_, O, W, clips, {"Pied_G": tuple(BO), "Main_G": (17.5, 6.8, 21.4)})
    detache(M_, O, W, clips, 300, spec)
    return "C_Givrette", M_, O, W, clips


# ================================================================== 9. Brumeloup
@bete
def brumeloup():
    M_ = Modele("C_Brumeloup")
    e, t_ = etiquettes(M_), M_.C[:, 3]
    P = M_.P
    O = Os()
    O("Racine", None, (0, 0, 0), (0, 0, 10), 1, "-")
    O("Bassin", "Racine", (-60, 0, 101), (-40, 0, 104), 14)
    O("Ventre", "Bassin", (-38, 0, 105), (-12, 0, 104), 14)
    O("Torse", "Ventre", (-10, 0, 101), (26, 0, 103), 21)
    O("Cou1", "Torse", (30, 0, 109), (54, 0, 121), 15)
    O("Cou2", "Cou1", (54, 0, 121), (76, 0, 129), 11)
    O("Tete", "Cou2", (84, 0, 131), (125, 0, 121), 10)
    O("Machoire", "Tete", (85.7, 0, 123.8), (118, 0, 111.5), 4, "-")
    O.pair("Paupiere", "Tete", (102.6, 6.3, 130.4), (106, 9, 130), 2, "-")
    O.pair("Oreille", "Tete", (85.8, 6, 139.3), (84.7, 9.6, 156), 3, "-")
    O("Queue1", "Bassin", (-64, 0, 102), (-88, 0, 90), 6, "QUEUE|")
    O("Queue2", "Queue1", (-88, 0, 90), (-110, 0, 68), 5, "QUEUE")
    O("Queue3", "Queue2", (-110, 0, 68), (-123, 0, 45), 4, "QUEUE")
    O.pair("Bras", "Torse", (35, 10.5, 98), (18, 13.8, 76), 10, "@|")
    O.pair("Avbras", "Bras", (18, 13.8, 76), (29, 14.5, 29.5), 5, "@")
    O.pair("Carpe", "Avbras", (29, 14.5, 29.5), (32, 15, 8), 4, "@")
    O.pair("Patte", "Carpe", (32, 15, 7), (46, 15, 3), 5, "@")
    O.pair("Cuisse", "Bassin", (-46, 10, 92), (-30, 14.8, 62.5), 12, "%|")
    O.pair("Jambe", "Cuisse", (-30, 14.8, 62.5), (-64, 14, 39), 6, "%")
    O.pair("Metat", "Jambe", (-64, 14, 39), (-54, 14.5, 8), 4, "%")
    O.pair("Pied", "Metat", (-54, 14.5, 7), (-40, 14.5, 3), 5, "%")
    O.pair("CrinA", "Cou2", (62, 7, 128), (54, 18, 92), 6, "-")
    O.pair("CrinB", "Torse", (24, 8, 120), (14, 19, 88), 6, "-")
    O("Barbe", "Torse", (42, 0, 96), (40, 0, 70), 6, "-")
    grp(O, {"@": "BR", "%": "JA"})
    inv, comp = M_.soude()
    nb = np.bincount(comp)
    chair = comp == int(np.argmax(nb))
    g = np.where(np.isin(e, ("BRG", "BRD", "JAG", "JAD", "QUEUE")), e, "")
    W = poids(M_, O, g, net=2.6, lisse=5, petit=260)
    bride(M_, O, W, ("Cuisse_G", "Cuisse_D"), lambda P: np.where(e == "", np.clip((112 - P[:, 2]) / 16, 0, 1) * np.clip((np.abs(P[:, 1]) - 2) / 6, 0, 1), 1))
    bride(M_, O, W, ("Bras_G", "Bras_D"), lambda P: np.where(e == "", np.clip((116 - P[:, 2]) / 16, 0, 1) * np.clip((np.abs(P[:, 1]) - 3) / 6, 0, 1), 1))
    dur = {"TETE": "Tete", "MACH": "Machoire", "OEIL": "Tete", "P3": "Paupiere_G", "P4": "Paupiere_D", "ORG": "Oreille_G", "ORD": "Oreille_D"}
    spec = np.isin(e, tuple(dur) + ("P1", "P2", "BARBE"))
    pattes = np.isin(e, ("BRG", "BRD", "JAG", "JAD")) & (nb[comp] > 260)
    recolle(M_, W, 260, spec, chair | pattes)
    for a, b in dur.items():
        colle_a(O, W, np.where(e == a)[0], b)
    plantes(M_, O, W, np.isin(e, ("P1", "P2")), chair, t_, lambda q: ("CrinA" if q[0] > 42 else "CrinB") + ("_G" if q[1] > 0 else "_D"))
    plantes(M_, O, W, e == "BARBE", chair, t_, lambda q: "Barbe" if q[0] > 26 else "Torse")
    W = quatre(W)
    AR = Trois(O, (-41, 14.5, 0), (-54, 14.5, 8), (-64, 14, 39), .45, .40, arriere=(-57, 14.5, 0))
    AV = Trois(O, (40, 15, 0), (32, 15, 8), (29, 14.5, 29.5), .42, 2.3, ("Bras", "Avbras", "Carpe", "Patte"), .8, -1, (29, 15, 0))

    def yeux(p, k):
        for c, s in (("_G", 1), ("_D", -1)):
            autour(p, "Paupiere" + c, (-.66 * s, .72, 0), 72 * k)

    def pend_(p, u, a, cyc=1, vent=0):
        """Joncs et mousses : l'aplomb, avec un retard et un balancement."""
        for i, (n, d) in enumerate((("CrinA_G", 0), ("CrinA_D", .4), ("CrinB_G", .15), ("CrinB_D", .55), ("Barbe", .3))):
            p.mele(n, .8, vent + a * on(u, d, cyc), 0, .8 * a * on(u, d + .27, cyc))

    def tete(p, k, pi, y=0, r=0):
        p.mele("Tete", k, pi, y, r)

    def oreilles(p, a, y=0):
        for c, k in (("_G", 1), ("_D", -1)):
            p.r("Oreille" + c, p=-a, y=k * y, r=k * a * .25)

    def repos(p, u, t):
        b = on(u, 0, 3)
        y = cle(u, (.04, 0), (.12, 22), (.30, 20), (.42, -26), (.62, -24), (.74, 0), (1, 0))
        fl = bosse(u, .76, .80, .90, .96)                      # il flaire le sol
        p.d("Bassin", z=-2.2 + .5 * b, y=1.6 * on(u), x=1 * on(u, .2)).r("Bassin", r=1.5 * on(u, .05), p=1.5 * fl)
        p.r("Ventre", p=.6 * b).r("Torse", p=-.9 * b + 5 * fl, r=-1.2 * on(u, .05))
        p.r("Cou1", p=17 + 1.2 * b + 24 * fl, y=y * .35).r("Cou2", p=7 + 14 * fl, y=y * .35)
        tete(p, .8, 5 + 1.0 * on(u, -.06, 3) + 30 * fl, y * 1.05, -.12 * y)
        p.r("Machoire", p=3 + 3.0 * (.5 + .5 * on(u, -.05, 3)) + 5 * bosse(u, .46, .49, .56, .60))
        yeux(p, .12 + .88 * (bosse(u, .10, .112, .118, .135) + bosse(u, .39, .402, .408, .425) + bosse(u, .70, .712, .718, .735)))
        oreilles(p, 4 * on(u, .3) + 24 * bosse(u, .46, .48, .56, .60) + 10 * fl, 0)
        for c, u0 in (("_G", .22), ("_D", .52)):
            p.r("Oreille" + c, y=(26 if c == "_G" else -26) * (bosse(u, u0, u0 + .012, u0 + .02, u0 + .04) + bosse(u, u0 + .05, u0 + .062, u0 + .07, u0 + .09)))
        for i in range(3):
            p.r("Queue%d" % (i + 1), p=3 + 2 * on(u, .1 - .1 * i), y=(6 + 2 * i) * on(u, -.10 * i))
        pend_(p, u, 2.6, 2)
        AR.pose(p, G=dict(dx=5), D=dict(dx=-8))
        AV.pose(p, G=dict(dx=-3), D=dict(dx=5))

    def marche(p, u, t):
        L_, du = 72, .63
        w, c_ = on(u, .02), C(TAU * u)
        p.d("Bassin", y=1.8 * w, z=-4.0 + 1.3 * C(2 * TAU * (u - .32))).r("Bassin", r=3.0 * w, y=-4.5 * c_, p=1.0 * on(u, .2, 2))
        p.r("Ventre", y=4 * C(TAU * (u - .06)), r=-1.5 * w).r("Torse", r=-3.0 * on(u, -.18), y=4 * C(TAU * (u - .2)), p=1.4 * on(u, .02, 2))
        p.r("Cou1", p=24 + 2.6 * on(u, .02, 2), y=-3 * C(TAU * (u - .2))).r("Cou2", p=9 + 1.8 * on(u, -.05, 2))
        tete(p, .75, 7 + 1.5 * on(u, -.1, 2), -1.5 * C(TAU * (u - .25)), 1.5 * w)
        p.r("Machoire", p=5 + 1.5 * on(u, .1, 2))
        yeux(p, .15)
        oreilles(p, 8 + 3 * on(u, .1, 2))
        for i in range(3):
            p.r("Queue%d" % (i + 1), p=4 + 3 * on(u, .1 - .1 * i, 2), y=(7 + 2 * i) * on(u, .1 - .10 * i))
        pend_(p, u, 6, 2, 6)
        for c, d in (("_G", 0), ("_D", .5)):
            x, z, r = foulee(u - d, du, L_, 13, talon=42, avant=-12)
            AR.pied(p, c, 3 + x, -2.5, z, r)
            x, z, r = foulee(u - d - .23, du, L_, 13, talon=34, avant=-10)
            p.d("Bras" + c, x=.07 * x, z=.12 * z)
            AV.pied(p, c, -3 + x, -2.5, z, r)

    def course(p, u, t):
        """Galop : l'arriere chasse, le dos se detend, l'avant recoit ; un temps de suspension, membres ramasses."""
        L_, du = 104, .30
        f = C(TAU * (u - .30))                                  # +1 : corps etendu, -1 : ramasse
        p.d("Bassin", z=-8 + 5.5 * C(TAU * (u - .52)), x=3 * f).r("Bassin", p=-9 + 10 * f + 7 * C(TAU * (u - .93)))
        p.r("Ventre", p=8 - 11 * f).r("Torse", p=4 - 8 * f)
        p.r("Cou1", p=17 + 7 * f).r("Cou2", p=7 + 4 * f)
        tete(p, .85, 8 + 3 * on(u, .1))
        p.r("Machoire", p=9 + 4 * on(u, .3))
        yeux(p, .2)
        oreilles(p, 40 + 4 * on(u, .2))
        for i in range(3):
            p.r("Queue%d" % (i + 1), p=16 - 6 * i + 8 * on(u, .25 - .12 * i))
        pend_(p, u, 9, 1, 34)
        for c, a, b in (("_G", .0, .42), ("_D", .10, .53)):
            x, z, r = foulee(u - a, du, L_, 24, talon=48, avant=-12)
            AR.pied(p, c, 14 + x, -4, z, r)
            x, z, r = foulee(u - b, du, L_, 26, talon=42, avant=-10)
            p.d("Bras" + c, x=.08 * x, z=.12 * z)
            AV.pied(p, c, -8 + x, -4, z, r)

    def morsure(p, u, t):
        """Il se tasse, detend les quatre pattes, la gueule claque a 42 %, puis il secoue et recule."""
        a = cle(u, (0, 0), (.24, 1), (.30, .96), (.40, 0), (1, 0))
        d = cle(u, (0, 0), (.27, -.03), (.42, 1), (.54, .92), (.80, .1), (1, 0))
        sc = S(TAU * t * 7) * bosse(u, .44, .48, .56, .66)
        p.d("Bassin", x=-13 * a + 27 * d, z=-2 - 11 * a - 5 * d).r("Bassin", p=-1 * a + 3 * d)
        p.r("Ventre", p=5 * a - 3 * d).r("Torse", p=5 * a - 4 * d, y=3 * sc)
        p.r("Cou1", p=17 - 19 * a + 11 * d, y=6 * sc).r("Cou2", p=7 - 17 * a + 6 * d, y=5 * sc)
        tete(p, .85, 5 + 9 * a + 8 * d, 13 * sc, 14 * sc)
        p.r("Machoire", p=3 + 33 * bosse(u, .16, .33, .385, .425) + 7 * bosse(u, .60, .68, .74, .9))
        yeux(p, .25 * max(a, d))
        oreilles(p, 46 * max(a, d))
        for i in range(3):
            p.r("Queue%d" % (i + 1), p=(14 - 4 * i) * d - 8 * a, y=9 * on(u, -.1 * i, 2) * bosse(u, 0, .2, .8, 1))
        pend_(p, u, 5, 3, -16 * a + 30 * bosse(u, .30, .40, .46, .70))
        lg, ld = bosse(u, .27, .33, .36, .41), bosse(u, .72, .79, .83, .90)
        av_ = cle(u, (.27, 0), (.41, 1), (.74, 1), (.90, 0), (1, 0))
        AR.pose(p, G=dict(dx=5), D=dict(dx=-8 - 3 * a, pitch=26 * d))
        AV.pose(p, G=dict(dx=-3 + 24 * av_, dz=9 * lg + 6 * ld), D=dict(dx=5 + 17 * cle(u, (.29, 0), (.42, 1), (.70, 1), (.86, 0), (1, 0)), dz=8 * bosse(u, .29, .35, .37, .42) + 6 * bosse(u, .68, .75, .79, .86)))

    def bond(p, u, t):
        """Il se dresse et retombe des deux pattes avant, griffes ouvertes. Contact a 44 %."""
        a = bosse(u, .0, .13, .16, .24)
        h = bosse(u, .15, .28, .34, .44)
        d = cle(u, (.30, 0), (.44, 1), (.58, .9), (.86, 0), (1, 0))
        ch = bosse(u, .43, .47, .50, .70)
        p.d("Bassin", x=-9 * a + 8 * h + 15 * d, z=-2 - 10 * a - 7 * h - 4 * d - 4 * ch).r("Bassin", p=2 * a - 37 * h + 4 * d)
        p.r("Ventre", p=3 * a - 5 * h + 3 * d).r("Torse", p=4 * a - 7 * h + 4 * ch)
        p.r("Cou1", p=17 - 12 * a + 8 * h + 4 * d).r("Cou2", p=7 - 8 * a + 8 * h)
        tete(p, .85, 5 + 6 * a - 6 * h + 10 * d)
        p.r("Machoire", p=3 + 27 * bosse(u, .10, .24, .40, .56))
        yeux(p, .2 * max(h, d))
        oreilles(p, 44 * max(a, h, d))
        for i in range(3):
            p.r("Queue%d" % (i + 1), p=18 * h - 6 * a + 5 * d)
        pend_(p, u, 5, 3, 22 * h - 26 * d * (1 - h))
        AR.pose(p, G=dict(dx=8, pitch=12 * h), D=dict(dx=-4, pitch=12 * h))
        lv = bosse(u, .15, .26, .35, .44)
        rt = bosse(u, .70, .77, .82, .90)
        for c, k in (("_G", 1), ("_D", -1)):
            x = 34 * lv + 25 * d * (1 - .0) + (3 if k > 0 else -3)
            AV.pied(p, c, x, -1.5 + 3 * lv, 66 * lv + 6 * rt, 30 * lv - 34 * bosse(u, .34, .40, .42, .445), pm=-86 * lv)

    def appel(p, u, t):
        """Il s'assoit a demi, leve la gueule et hurle."""
        a = cle(u, (0, 0), (.24, 1), (.76, 1), (1, 0))
        vb = a * S(TAU * t * 9) * bosse(u, .28, .34, .66, .74)
        p.d("Bassin", x=2 * a, z=-2 - 9 * a).r("Bassin", p=-11 * a)
        p.r("Ventre", p=-3 * a).r("Torse", p=-4 * a - 1.2 * bosse(u, .1, .22, .26, .5))
        p.r("Cou1", p=17 * (1 - a) - 13 * a + .3 * vb, y=5 * on(u) * a).r("Cou2", p=7 * (1 - a) - 11 * a)
        tete(p, .85, 5 * (1 - a) - 47 * a + .8 * vb, 7 * on(u) * a, 5 * a)
        p.r("Machoire", p=3 + 20 * bosse(u, .22, .32, .66, .78) + 1.0 * vb)
        yeux(p, .8 * bosse(u, .16, .26, .70, .82))
        oreilles(p, 42 * a)
        for i in range(3):
            p.r("Queue%d" % (i + 1), p=2 - 2 * a, y=5 * on(u, -.1 * i))
        pend_(p, u, 4, 3, 5 * a)
        AR.pose(p, G=dict(dx=5), D=dict(dx=-8))
        AV.pose(p, G=dict(dx=-3), D=dict(dx=5))

    def mort(p, u, t):
        """Les pattes avant cedent, il s'affaisse, roule sur le flanc ; un dernier frisson."""
        s_ = bosse(u, .0, .07, .10, .20)
        g_ = bosse(u, .10, .26, .32, .46)                      # genoux a terre
        a = cle(u, (.24, 0), (.40, .35), (.60, 1), (1, 1))
        n = cle(u, (.34, 0), (.68, 1), (.73, .93), (.79, 1), (1, 1))
        reb = bosse(u, .58, .64, .66, .74)
        fr = bosse(u, .82, .85, .87, .94) * S(TAU * t * 9)
        so = bosse(u, .76, .82, .86, .96)
        p.d("Bassin", x=-4 * s_ + 6 * a, y=-13 * a, z=-2 + 3 * s_ - 13 * g_ - 78.5 * a + 3 * reb).r("Bassin", p=-3 * s_ + 7 * g_, r=-3 * s_ + 84 * a - 4 * reb)
        p.r("Ventre", p=5 * g_ - 3 * a).r("Torse", p=9 * g_ - 5 * a - 1.0 * so, y=-3 * a)
        p.r("Cou1", p=17 * (1 - a) + 14 * g_ + 4 * a, y=-13 * n).r("Cou2", p=7 * (1 - a) + 6 * g_ - 4 * a, y=-9 * n + 3 * reb)
        p.r("Tete", p=6 * a - 10 * g_, y=6 * n, r=-9 * s_)
        p.r("Machoire", p=4 + 24 * bosse(u, .02, .09, .20, .34) + 10 * n)
        yeux(p, .1 + .75 * cle(u, (.60, 0), (.88, 1), (1, 1)))
        oreilles(p, 34 * s_ + 12 * a)
        for i in range(3):
            p.r("Queue%d" % (i + 1), p=8 * s_ - 7 * a, y=(-7 + 3 * i) * a + 1.5 * fr)
        for i, c in enumerate(("CrinA_G", "CrinA_D", "CrinB_G", "CrinB_D", "Barbe")):
            p.mele(c, .75, 6 * s_, 0, (58 if c.endswith("_G") else 84 if c.endswith("_D") else 74) * a)
        k = 1 - a
        if k > .0:
            AR.pose(p, G=dict(dx=5), D=dict(dx=-8))
            AV.pose(p, G=dict(dx=-3, pitch=30 * g_), D=dict(dx=5, pitch=44 * g_))
        fin = {"Cuisse_G": (-12, -9), "Jambe_G": (24, 0), "Metat_G": (-18, 0), "Pied_G": (34, 0), "Cuisse_D": (16, 5), "Jambe_D": (6, 0), "Metat_D": (-4, 0), "Pied_D": (30, 0),
               "Bras_G": (-26, -7), "Avbras_G": (14, 0), "Carpe_G": (34, 0), "Patte_G": (30, 0), "Bras_D": (8, 4), "Avbras_D": (26, 0), "Carpe_D": (22, 0), "Patte_D": (26, 0)}
        m = doux(a, .12, .95)
        for q, (x, r) in fin.items():                          # des appuis au sol vers la pose relachee
            i = O.i(q)
            p.L[i] = interp(quat(p.L[i]), quat(eul(x + (4 * fr if q in ("Cuisse_G", "Bras_G") else 0), 0, r)), float(m))
            p._m = None
        au_sol(p, ("Queue1", "Queue2", "Queue3", "CrinA_G", "CrinA_D", "CrinB_G", "CrinB_D", "Barbe"), 5)
    v1, v2 = 72 / .63 / 1.0, 104 / .30 / .56
    clips = [Clip("Repos", 4.8, repos), Clip("Marche", 1.0, marche, vitesse=v1), Clip("Course", .56, course, vitesse=v2), Clip("Attaque", .9, morsure, False), Clip("Attaque2", 1.15, bond, False),
             Clip("Appel", 2.6, appel, False), Clip("Mort", 1.8, mort, False)]
    raideur(M_, O, W, clips, {"Pied_G": (-44, 14.5, 0), "Patte_G": (40, 15, 0)})
    detache(M_, O, W, clips, 260, spec)
    return "C_Brumeloup", M_, O, W, clips


# ================================================================== 10. Meulier
@bete
def meulier():
    M_ = Modele("C_Meulier")
    e, t_ = etiquettes(M_), M_.C[:, 3]
    P = M_.P
    NM = unit(np.array((.955, 0, -.295)))
    CM = np.array((14, 0, 116.0))
    EP, CO, WR = np.array((14, 55, 150.0)), np.array((24, 82, 102.0)), np.array((46, 78, 48.0))
    HA, GE, CH = np.array((-26, 27, 66.0)), np.array((-14, 33, 41.0)), np.array((-24, 34, 15.0))
    O = Os()
    O("Racine", None, (0, 0, 0), (0, 0, 10), 1, "-")
    O("Bassin", "Racine", (-26, 0, 72), (-26, 0, 92), 34)
    O("Torse", "Bassin", (-24, 0, 98), (2, 0, 152), 46)
    O("Meule", "Torse", CM, CM + NM * 40, 30, "-")
    O("Tete", "Torse", (30, 0, 172), (62, 0, 182), 15, "-")
    O("Machoire", "Tete", (30, 0, 163), (64, 0, 157), 8, "-")
    O.pair("Epaule", "Torse", (0, 38, 154), (10, 72, 158), 22, "@|")
    O.pair("Bras", "Epaule", EP, CO, 18, "@")
    O.pair("Avbras", "Bras", CO, WR, 16, "@")
    O.pair("Main", "Avbras", WR, (56, 78, 6), 17, "@")
    O.pair("Cuisse", "Bassin", HA, GE, 18, "%|")
    O.pair("Jambe", "Cuisse", GE, CH, 14, "%")
    O.pair("Pied", "Jambe", CH, (6, 35, 6), 12, "%")
    O("Ble", "Torse", (-8, 0, 178), (-14, 0, 215), 10, "-")
    grp(O, {"@": "BR", "%": "JA"})
    inv, comp = M_.soude()
    nb = np.bincount(comp)
    chair = comp == int(np.argmax(nb * np.array([1.0 if (e[np.argmax(comp == c)] in ("", "BRG", "BRD", "JAG", "JAD")) else 0.0 for c in range(len(nb))])))
    g = np.where(np.isin(e, ("BRG", "BRD", "JAG", "JAD")), e, "")
    W = poids(M_, O, g, net=2.8, lisse=3, petit=100)
    bride(M_, O, W, ("Cuisse_G", "Cuisse_D"), lambda P: np.where(e == "", np.clip((84 - P[:, 2]) / 18, 0, 1) * np.clip((np.abs(P[:, 1]) - 6) / 10, 0, 1), 1))
    bride(M_, O, W, ("Epaule_G", "Epaule_D"), lambda P: np.where(e == "", np.clip((np.abs(P[:, 1]) - 30) / 16, 0, 1), 1))
    dur = {"LANT": "Meule", "CAGE": "Torse", "P5": "Bassin", "TETE": "Tete", "MACH": "Machoire", "EP": "Epaule", "ARG": "Avbras_G", "ARD": "Avbras_D", "AVG": "Main_G", "AVD": "Main_D",
           "P1": "Cuisse_G", "P2": "Cuisse_D", "P3": "Jambe_G", "P4": "Jambe_D", "PIG": "Pied_G", "PID": "Pied_D"}
    for a, b in dur.items():
        q = (e == a) & ~chair
        if a == "EP":
            colle_a(O, W, np.where(q & (P[:, 1] > 0))[0], "Epaule_G")
            colle_a(O, W, np.where(q & (P[:, 1] < 0))[0], "Epaule_D")
        else:
            colle_a(O, W, np.where(q)[0], b)
    q = np.isin(e, ("BRG", "BRD")) & ~chair & (nb[comp] > 120)   # le bloc du bras
    colle_a(O, W, np.where(q & (P[:, 1] > 0))[0], "Bras_G")
    colle_a(O, W, np.where(q & (P[:, 1] < 0))[0], "Bras_D")
    fixe = np.isin(e, tuple(dur) + ("ROS",)) & ~chair | q
    recolle(M_, W, 100, fixe, chair)
    q = np.where(e == "ROS")[0]
    f = doux(P[q, 2], 172, 214)[:, None] * .9
    W[q] = 0
    W[q, O.i("Torse")], W[q, O.i("Ble")] = 1 - f[:, 0], f[:, 0]
    W = quatre(W)
    BP, BM = np.array((4, 35, 0.0)), np.array((58, 78, 0.0))
    XM = -8                                                     # les poings travaillent un peu plus pres du corps

    def pied(p, c, dx=0, dy=0, dz=0, pitch=0, vers=(1, .35, .1)):
        m = np.array((1, 1 if c == "_G" else -1, 1.0))
        b = (BP if pitch >= 0 else np.array((-38, 35, 0.0)))
        a = (b + (dx, dy, dz)) * m + ry(math.radians(pitch)) @ ((CH - b) * m)
        p.ik2("Cuisse" + c, "Jambe" + c, a, np.array(vers) * m)
        p.plat("Pied" + c, p=pitch)

    def poing(p, c, dx=0, dy=0, dz=0, pitch=0, y=0, vers=(-.35, 1, .1), av=0):
        m = np.array((1, 1 if c == "_G" else -1, 1.0))
        if av:
            p.d("Epaule" + c, x=av)
        a = (BM + (dx, dy, dz)) * m + eul(pitch, y * m[1]) @ ((WR - BM) * m)
        p.ik2("Bras" + c, "Avbras" + c, a, np.array(vers) * m)
        p.plat("Main" + c, p=pitch, y=y * m[1])

    def meule_(p, deg):
        autour(p, "Meule", NM, deg)

    def repos(p, u, t):
        b = on(u, 0, 2)
        p.d("Bassin", z=-7 + .9 * b, y=1.6 * on(u)).r("Bassin", r=1.2 * on(u, .05))
        p.r("Torse", p=2 - 1.3 * b, r=-.8 * on(u, .05), y=2.5 * on(u, .3))
        y = cle(u, (.06, 0), (.18, 17), (.40, 15), (.54, -18), (.78, -16), (.92, 0), (1, 0))
        p.r("Tete", p=2 + 1.2 * on(u, -.06, 2), y=y, r=.25 * y)
        ma = bosse(u, .42, .45, .47, .50) + bosse(u, .51, .54, .56, .59) + bosse(u, .60, .63, .65, .69)      # il moud
        p.r("Machoire", p=1.5 + 7 * ma, y=5 * ma * S(TAU * u * 11))
        p.d("Epaule_G", z=.9 * b).d("Epaule_D", z=.9 * on(u, -.05, 2))
        meule_(p, 13 * cle(u, (.40, 0), (.70, 1), (.76, .97), (1, 0)) + .5 * S(TAU * t * 7) * bosse(u, .42, .46, .64, .70))
        p.d("Ble", x=2.5 * on(u, .1, 2), y=2.5 * on(u, .4, 2))
        for c in ("_G", "_D"):
            poing(p, c, XM + (3 if c == "_G" else -6))
            pied(p, c, dx=(-4 if c == "_G" else 3))

    def marche(p, u, t):
        """Appui sur les poings, comme un grand singe : la masse passe d'un cote a l'autre."""
        L_, du = 48, .64
        w, c_ = on(u, .02), C(TAU * u)
        ch = .5 + .5 * C(2 * TAU * (u - .04))                   # le coup a chaque pose
        p.d("Bassin", y=5 * w, z=-9 + 2.0 * C(2 * TAU * (u - .32))).r("Bassin", r=4.5 * w, y=-6 * c_, p=1.2 * on(u, .1, 2))
        p.r("Torse", r=-5.5 * on(u, -.12), y=8 * C(TAU * (u - .22)), p=3 + 1.6 * on(u, .3, 2))
        p.r("Tete", p=-1 + 2.2 * on(u, .2, 2), y=-3 * C(TAU * (u - .26)), r=2 * w)
        p.r("Machoire", p=2 + 2.5 * ch)
        meule_(p, 6 * on(u, .1))
        p.d("Ble", x=-3 + 3 * on(u, .1, 2), y=4 * on(u, .3))
        for c, d in (("_G", 0), ("_D", .5)):
            x, z, r = foulee(u - d, du, L_, 13, talon=26, avant=-9)
            pied(p, c, x, 0, z, r)
            x, z, r = foulee(u - d - .27, du, L_, 19, talon=16, avant=-10)
            poing(p, c, XM + x, 2 + .15 * z, z, r, av=.12 * x)

    def course(p, u, t):
        """Il se jette d'un double appui des poings au double appui des pieds."""
        L_, du = 58, .42
        f = C(TAU * (u - .16))
        p.d("Bassin", z=-8 + 7 * C(TAU * (u - .60)), x=3 * on(u)).r("Bassin", p=3 + 8 * C(TAU * (u - .92)))
        p.r("Torse", p=5 + 7 * f, r=2 * on(u, .1), y=2 * on(u))
        p.r("Tete", p=-7 - 8 * f).r("Machoire", p=7 + 4 * on(u, .3))
        meule_(p, 5 * on(u, .2))
        p.d("Ble", x=-9 + 5 * on(u, .2), z=-2, y=2 * on(u))
        for c, a, b in (("_G", .50, .0), ("_D", .58, .09)):
            x, z, r = foulee(u - a, du, L_, 20, talon=34, avant=-10)
            pied(p, c, x + 2, 0, z, r)
            x, z, r = foulee(u - b, du, L_, 26, talon=20, avant=-14)
            poing(p, c, XM + 2 + x, 3 + .15 * z, z, r, av=.14 * x)

    def poing_(p, u, t):
        """Le poing droit monte par-dessus l'epaule et tombe comme une pierre de taille. Contact a 42 %."""
        a = cle(u, (0, 0), (.27, 1), (.33, 1), (.42, 0), (1, 0))
        d = cle(u, (0, 0), (.32, 0), (.42, 1), (.60, .95), (.88, 0), (1, 0))
        ch = bosse(u, .41, .44, .46, .66)
        p.d("Bassin", x=-9 * a + 13 * d, y=7 * a - 5 * d, z=-7 - 2 * a - 9 * d - 2 * ch).r("Bassin", p=-7 * a + 6 * d, y=-8 * a + 9 * d, r=5 * a - 4 * d)
        p.r("Torse", p=2 - 11 * a + 13 * d, y=-15 * a + 15 * d, r=6 * a - 5 * d)
        p.r("Tete", p=2 + 9 * a - 10 * d, y=12 * a - 14 * d).r("Machoire", p=2 + 17 * bosse(u, .12, .28, .40, .52))
        meule_(p, -26 * a + 34 * d + 1.2 * ch * S(TAU * t * 12))
        p.d("Ble", x=-3 * a + 9 * ch, y=3 * S(TAU * t * 3) * ch)
        poing(p, "_G", XM + 3 + 2 * d, 2)
        l_ = bosse(u, .72, .79, .84, .92)
        R, T = p.monde()[O.i("Torse")]
        haut = T + R @ (np.array((12, -92, 226.0)) - O.tete[O.i("Torse")])
        q0 = np.array((WR[0] + XM - 6, -WR[1], WR[2]))
        q1 = np.array((106, -46, 49.0))
        k = max(0.0, a)
        q = q0 * (1 - k) * (1 - d) + haut * k + q1 * d * (1 - k) if k + d > 0 else q0
        q = q0 + (haut - q0) * k + (q1 - q0) * d + np.array((26, -6, 30)) * 4 * k * d + (0, 0, 20 * l_)
        p.ik2("Bras_D", "Avbras_D", q, np.array((-.35 - .3 * k, -1, .1 - .5 * k)))
        p.plat("Main_D", p=-104 * k + 8 * l_, y=24 * d)
        pied(p, "_G", dx=-4 + 0 * d, pitch=0)
        pied(p, "_D", dx=3 - 4 * d, pitch=16 * d)

    def ecrase(p, u, t):
        """Il se dresse sur les pieds, la meule tourne a plein, et il retombe de tout son poids. Contact a 46 %."""
        a = cle(u, (0, 0), (.30, 1), (.36, 1.02), (.46, 0), (1, 0))
        d = cle(u, (0, 0), (.36, 0), (.46, 1), (.62, .92), (.90, 0), (1, 0))
        ch = bosse(u, .45, .48, .50, .72)
        p.d("Bassin", x=-13 * a + 10 * d, z=-7 + 3 * a - 15 * d - 2 * ch).r("Bassin", p=-19 * a + 7 * d)
        p.r("Torse", p=2 - 22 * a + 15 * d, r=1.2 * ch * S(TAU * t * 9))
        p.r("Tete", p=2 + 21 * a - 13 * d).r("Machoire", p=2 + 21 * bosse(u, .10, .28, .44, .58))
        meule_(p, 360 * cle(u, (.06, 0), (.46, .74), (.80, 1), (1, 1)))
        p.d("Ble", x=-6 * a + 11 * ch, z=-3 * ch)
        for c, k in (("_G", 1), ("_D", -1)):
            m = np.array((1, k, 1.0))
            R, T = p.monde()[O.i("Torse")]
            haut = T + R @ (np.array((44, 92 * k, 214.0)) - O.tete[O.i("Torse")])
            q0 = np.array((WR[0] + XM + (3 if k > 0 else -6), WR[1], WR[2])) * m
            q1 = np.array((94, 58, 49.0)) * m
            l_ = bosse(u, .70 + .04 * k, .78 + .04 * k, .82 + .04 * k, .92 + .04 * k)
            q = q0 + (haut - q0) * a + (q1 - q0) * d + np.array((30, 8 * k, 26)) * 4 * max(0, a) * d + (0, 0, 17 * l_)
            p.ik2("Bras" + c, "Avbras" + c, q, np.array((-.4 - .3 * a, 1, .1 - .4 * a)) * m)
            p.plat("Main" + c, p=-84 * a + 8 * l_, y=-14 * k * d)
        pied(p, "_G", dx=-4)
        pied(p, "_D", dx=3)

    def mort(p, u, t):
        """Les joints lachent : il s'affaisse en tas, la meule quitte sa poitrine, roule et tombe a plat."""
        s_ = bosse(u, .0, .08, .12, .24)
        a = cle(u, (.12, 0), (.30, .30), (.46, 1), (.51, .95), (.57, 1), (1, 1))
        b = cle(u, (.20, 0), (.52, 1), (.57, .96), (.63, 1), (1, 1))
        n = cle(u, (.34, 0), (.60, 1), (.66, .93), (.72, 1), (1, 1))
        p.d("Bassin", x=-4 * s_ - 10 * a, z=-7 + 2 * s_ - 39 * a).r("Bassin", p=-5 * s_ - 8 * a, r=5 * a)
        p.r("Torse", p=2 - 9 * s_ + 34 * a, r=7 * a, y=-7 * a)
        p.r("Tete", p=2 + 12 * s_ + 26 * n, r=-20 * n, y=10 * n).r("Machoire", p=2 + 17 * s_ + 15 * n, r=7 * n)
        p.d("Tete", x=12 * n, z=-13 * n)
        p.d("Ble", x=-4 * s_ + 7 * bosse(u, .44, .48, .50, .7))
        for c, k in (("_G", 1), ("_D", -1)):
            m = np.array((1, k, 1.0))
            p.d("Epaule" + c, z=-9 * b, y=5 * k * b, x=4 * b)
            q0 = np.array((WR[0] + XM + (3 if k > 0 else -6), WR[1], WR[2]))
            q1 = np.array((66.0, 104, 40)) if k > 0 else np.array((28.0, 116, 36))
            q = q0 + (q1 - q0) * b + (0, 0, 16 * 4 * b * (1 - b) * .4)
            p.ik2("Bras" + c, "Avbras" + c, q * m, np.array((-.5, 1, .1 - .5 * b)) * m)
            p.plat("Main" + c, p=-64 * b, y=(-26 if k > 0 else 34) * k * b, r=(14 if k > 0 else -10) * b)
            pied(p, c, dx=(-4 if k > 0 else 3) + (24 if k > 0 else 12) * a, dy=(11 if k > 0 else 16) * a, vers=(1, .35 + 1.6 * a, .1 + .4 * a))
        # la meule : elle tombe sur sa tranche, roule vers l'avant, bascule a plat
        k1 = cle(u, (.16, 0), (.34, 1), (1, 1))                 # sur la tranche
        k2 = cle(u, (.30, 0), (.62, 1), (1, 1))                 # roule
        k3 = cle(u, (.52, 0), (.72, 1), (.75, .90), (.80, 1), (.83, .97), (.87, 1), (1, 1))      # a plat
        if k1 > 0:
            tr = tourne(NM, unit(np.array((.36, .93, 0))))      # debout, roulant en biais vers l'avant
            av = np.array((.93, -.36, 0))
            roule = rota(unit(np.array((.36, .93, 0))), math.degrees(74 * k2 / 60))
            R1 = roule @ tr
            T1 = np.array((44, 0, 61.0)) + av * 74 * k2 + (0, 0, 7 * bosse(u, .33, .36, .37, .42))
            ax = unit(np.cross((.36, .93, 0), (0, 0, 1)))
            R2 = rota(ax, 88 * k3) @ R1
            h = 61 * math.cos(math.radians(88 * k3)) + 16.5 * math.sin(math.radians(88 * k3))
            T2 = np.array((T1[0], T1[1], T1[2] - 61 + h)) + np.array((.36, .93, 0)) * -30 * k3
            pose_monde(p, "Meule", k1, R2, T2)
    clips = [Clip("Repos", 5.4, repos), Clip("Marche", 1.3, marche, vitesse=48 / .64 / 1.3), Clip("Course", .74, course, vitesse=58 / .42 / .74), Clip("Attaque", 1.25, poing_, False), Clip("Attaque2", 1.6, ecrase, False), Clip("Mort", 2.4, mort, False)]
    raideur(M_, O, W, clips, {"Pied_G": tuple(BP), "Main_G": tuple(BM)}, e)
    detache(M_, O, W, clips, 100, fixe)
    return "C_Meulier", M_, O, W, clips


# ================================================================== 11. Meulot
@bete
def meulot():
    M_ = Modele("C_Meulot")
    e = etiquettes(M_)
    P = M_.P
    PT = [((17, 17, 38), (30, 35, 41), (37, 40, 9)), ((-15, 18, 38), (-28, 35, 41), (-35, 40, 9))]
    O = Os()
    O("Racine", None, (0, 0, 0), (0, 0, 10), 1, "-")
    O("Corps", "Racine", (0, 0, 40), (10, 0, 40), 20, "MACH")
    O("Couvercle", "Corps", (-22, 0, 42), (20, 0, 52), 20, "TETE")
    O("Ble", "Couvercle", (-6, 0, 64), (-10, 0, 82), 5, "-")
    for i, q in enumerate(PT):
        for c, k in (("G", 1), ("D", -1)):
            h, g_, a = (np.array(x, float) * (1, k, 1) for x in q)
            n = "%d_%s" % (i, c)
            O("Femur" + n, "Corps", h, g_, 7, "-")
            O("Tibia" + n, "Femur" + n, g_, a, 7, "-")
            O("Pied" + n, "Tibia" + n, a, a + (6, 0, -6), 7, "-")
    W = np.zeros((len(P), len(O.nom)))
    W[:, O.i("Corps")] = 1
    colle_a(O, W, np.where(e == "TETE")[0], "Couvercle")
    for nm, n in (("BA", "0_G"), ("BB", "1_G"), ("BD", "0_D"), ("BE", "1_D")):
        blocs(M_, O, W, e == nm, ("Femur" + n, "Tibia" + n))
    for nm, n in (("BC", "0_G"), ("FIX", "1_G"), ("BF", "0_D"), ("ECH", "1_D")):
        colle_a(O, W, np.where(e == nm)[0], "Pied" + n)
    q = np.where(e == "ROS")[0]
    f = doux(P[q, 2], 63, 80) * .9
    W[q] = 0
    W[q, O.i("Couvercle")], W[q, O.i("Ble")] = 1 - f, f

    def patte(p, i, c, d=(0, 0, 0), pitch=0, haut=1.0):
        k = 1 if c == "G" else -1
        h, g_, a = (np.array(x, float) * (1, k, 1) for x in PT[i])
        n = "%d_%s" % (i, c)
        deh = unit(np.array((a[0] - h[0], a[1] - h[1], 0)))
        b = np.array((a[0] + (11.5 if pitch >= 0 else -5.5), a[1], 0.0))      # le galet bascule sur sa pointe ou sur son talon
        p.ik2("Femur" + n, "Tibia" + n, b + np.asarray(d, float) + ry(math.radians(pitch)) @ (a - b), deh * .45 + (0, 0, haut))
        p.plat("Pied" + n, p=pitch)

    def repos(p, u, t):
        """Il ne tient pas en place : petits pas sur place, regards secs, il croque dans le vide."""
        y = cle(u, (.05, 0), (.08, 20), (.24, 20), (.27, -8), (.38, -8), (.41, -26), (.60, -26), (.63, 6), (.80, 6), (.84, 0), (1, 0))
        b = on(u, 0, 6)
        cr = bosse(u, .66, .69, .70, .73) + bosse(u, .74, .77, .78, .81)
        p.d("Corps", z=-2 + .8 * b + 2 * bosse(u, .40, .43, .55, .62), y=1.2 * on(u, .1, 2)).r("Corps", y=y, r=.15 * y + 1.2 * on(u, 0, 3), p=1.2 * b)
        p.r("Couvercle", p=-2 - 1.5 * on(u, .1, 6) - 17 * cr)
        p.d("Ble", x=1.4 * on(u, .2, 3) + 3 * cr, y=1.6 * on(u, .4, 3) - .06 * y)
        for i in range(2):
            for c, s in (("G", 0), ("D", .5)):
                q = bosse((u * 2 + s + .27 * i) % 1, .30, .36, .38, .44)
                patte(p, i, c, (0, 0, 6 * q), -12 * q)

    def pas(duty, L_, h, z, amp):
        def f(p, u, t):
            p.d("Corps", z=z + 2.6 * amp * C(2 * TAU * (u - .30)), y=1.4 * on(u)).r("Corps", r=3.5 * amp * on(u, .05), p=3 + 3.5 * amp * on(u, .1, 2), y=4 * C(TAU * u))
            p.r("Couvercle", p=-4 - 5 * amp * (.5 + .5 * on(u, .3, 2)))
            p.d("Ble", x=-2 * amp + 2 * on(u, .1, 2), y=1.5 * on(u, .3))
            for i in range(2):
                for c, s in (("G", 0), ("D", .5)):
                    x, dz, r = foulee(u - s - .5 * i, duty, L_, h, talon=30, avant=-12)
                    patte(p, i, c, (x, 0, dz), r)
        return f

    def mord(p, u, t):
        """Il se tasse, bondit, et le couvercle claque. Contact a 42 %."""
        a = bosse(u, .0, .18, .22, .34)
        v = bosse(u, .24, .36, .44, .60)
        d = cle(u, (.22, 0), (.42, 1), (.56, .9), (.88, 0), (1, 0))
        tr = bosse(u, .44, .47, .56, .68) * S(TAU * t * 11)
        p.d("Corps", x=-7 * a + 25 * d, z=-2 - 10 * a + 13 * v).r("Corps", p=7 * a - 16 * bosse(u, .24, .34, .37, .42) + 9 * d, y=5 * tr, r=5 * tr)
        p.r("Couvercle", p=-2 - 42 * bosse(u, .16, .34, .385, .425) - 7 * bosse(u, .60, .68, .72, .85))
        p.d("Ble", x=-5 * a + 5 * bosse(u, .42, .46, .48, .6))
        for i in range(2):
            for c, k in (("G", 1), ("D", -1)):
                rt = cle(u, (.24, 0), (.42, 1), (.62 + .06 * i, 1), (.80 + .06 * i, 0), (1, 0))
                rl = bosse(u, .62 + .06 * i, .69 + .06 * i, .73 + .06 * i, .80 + .06 * i)
                patte(p, i, c, (21 * rt, 0, 12 * v * (1 if i == 0 else .7) + 6 * rl), -26 * v * (i == 0) + 16 * v * (i == 1))

    def mort(p, u, t):
        """Les pattes lachent ; il roule sur le dos, le couvercle s'ouvre, le grain s'eteint."""
        s_ = bosse(u, .0, .10, .14, .26)
        a = cle(u, (.14, 0), (.38, 1), (.44, .92), (.50, 1), (1, 1))
        b = cle(u, (.30, 0), (.60, 1), (.67, .94), (.74, 1), (1, 1))
        p.d("Corps", z=5 * s_ - 17 * a, y=-5 * b).r("Corps", r=-6 * s_ + 24 * b, p=-9 * s_ + 6 * a, y=9 * b)
        p.r("Couvercle", p=-22 * s_ - 25 * b, r=7 * b)
        p.d("Ble", x=2 * b, y=-4 * b, z=-4 * b)
        for i in range(2):
            for c, k in (("G", 1), ("D", -1)):
                q = cle(u, (.12 + .04 * i, 0), (.46 + .05 * i, 1), (1, 1))
                patte(p, i, c, (np.array(((9 if i == 0 else -8), 10 * k, -3.0))) * q + (0, 0, 7 * s_ + (5 * q if (k > 0) else 0)), (18 if i == 0 else -24) * q, 1 - .55 * q)
    v1, v2 = 26 / .56 / .40, 34 / .46 / .30
    clips = [Clip("Repos", 3.6, repos), Clip("Marche", .40, pas(.56, 26, 9, -2, 1), vitesse=v1), Clip("Course", .30, pas(.46, 34, 13, -3, 1.4), vitesse=v2), Clip("Attaque", .75, mord, False), Clip("Mort", 1.2, mort, False)]
    raideur(M_, O, W, clips, {"Pied0_G": (43, 40, 0), "Pied1_G": (-29, 40, 0)}, e)
    return "C_Meulot", M_, O, W, clips


# ================================================================== 12. Rapaceau
@bete
def rapaceau():
    M_ = Modele("C_Rapaceau")
    e, t_ = etiquettes(M_), M_.C[:, 3]
    HA, GE, JR, CH = (-3, 7.5, 41.0), (6.5, 9.0, 31.0), (-7.5, 9.0, 17.5), (.5, 9.0, 3.6)
    O = Os()
    O("Racine", None, (0, 0, 0), (0, 0, 10), 1, "-")
    O("Bassin", "Racine", (-16, 0, 48.5), (-5, 0, 47), 11)
    O("Torse", "Bassin", (-5, 0, 47), (9, 0, 49), 12)
    O("Cou1", "Torse", (10.5, 0, 51), (16.8, 0, 58), 6.5)
    O("Cou2", "Cou1", (16.8, 0, 58), (17.4, 0, 64), 5)
    O("Tete", "Cou2", (17.6, 0, 66), (28, 0, 70), 7, "|TETE")
    O("Machoire", "Tete", (21, 0, 65), (40, 0, 63.6), 3, "MACH")
    O("Crete", "Tete", (19, 0, 75), (12, 0, 80), 3, "CRETE")
    O("Queue", "Bassin", (-22, 0, 51), (-37, 0, 55), 4, "QUEUE")
    O.pair("Aile", "Torse", (5, 10.5, 51), (-8, 14, 45), 4, "-")
    O.pair("Cuisse", "Bassin", HA, GE, 7, "%|")
    O.pair("Jambe", "Cuisse", GE, JR, 3.4, "%")
    O.pair("Metat", "Jambe", JR, CH, 2.4, "%")
    O.pair("Pied", "Metat", CH, (13, 9.6, 1), 4, "%")
    grp(O, {"%": "JA"})
    spec = np.isin(e, ("QUEUE", "AIG", "AID", "CRETE", "TETE", "MACH"))
    g = np.where(np.isin(e, ("QUEUE", "AIG", "AID", "CRETE")), "", e)
    W = poids(M_, O, g, net=2.6, lisse=4, petit=90)
    bride(M_, O, W, ("Cuisse_G", "Cuisse_D"), lambda P: np.where(e == "", np.clip((49 - P[:, 2]) / 9, 0, 1) * np.clip((np.abs(P[:, 1]) - 2) / 4.5, 0, 1), 1))
    recolle(M_, W, 60, spec, ~spec)
    for a, b in (("TETE", "Tete"), ("MACH", "Machoire"), ("CRETE", "Crete"), ("QUEUE", "Queue"), ("AIG", "Aile_G"), ("AID", "Aile_D")):
        colle_a(O, W, np.where(e == a)[0], b)
    D = Trois(O, (17, 9, 0), CH, JR, .7, .20, kp=.35, arriere=(-6, 9, 0), repli=2.8)

    def ailes(p, k, u=0, bat=0, cyc=2):
        for c, s in (("_G", 1), ("_D", -1)):
            autour(p, "Aile" + c, (.35, 0, .94), -s * (30 * k + bat * on(u, .06 * s, cyc)))
            autour(p, "Aile" + c, (1, 0, 0), s * (34 * k + .8 * bat * on(u, .1, cyc)))

    def cou(p, k, y=0):
        p.r("Cou1", p=-24 * k, y=y * .35).r("Cou2", p=-20 * k, y=y * .3)

    def repos(p, u, t):
        """Affame, jamais tranquille : il guette, reclame bec ouvert en battant des moignons, sautille, se gratte."""
        b = on(u, 0, 3)
        y = cle(u, (.03, 0), (.05, 34), (.13, 34), (.15, -30), (.25, -30), (.27, 0), (.52, 0), (.545, 26), (.60, 26), (.62, 8), (1, 0))
        r = cle(u, (.03, 0), (.05, -14), (.13, -14), (.15, 18), (.25, 18), (.27, 0), (1, 0))
        crie = bosse(u, .29, .33, .46, .51)
        ouv = crie * (.55 + .45 * S(TAU * u * 21))
        saut = bosse(u, .60, .64, .66, .70) + .8 * bosse(u, .70, .74, .76, .80)
        tas = bosse(u, .57, .60, .61, .64) + .7 * bosse(u, .68, .70, .71, .73) + bosse(u, .78, .81, .82, .88)
        p.d("Bassin", z=-1.6 + .5 * b + 6.5 * saut - 3.4 * tas - 1.5 * crie).r("Bassin", p=-9 * crie - 5 * saut + 5 * tas, r=2 * on(u))
        p.r("Torse", p=-1.5 * b - 6 * crie)
        cou(p, .10 * b - .55 * crie + .35 * tas, y)
        p.r("Tete", y=y * .35, r=r, p=-14 * crie + 4 * tas).r("Machoire", p=1 + 30 * ouv)
        p.r("Crete", p=6 - 34 * crie - 20 * bosse(u, .03, .05, .2, .27) + 2 * b)
        p.r("Queue", p=2 * b + 16 * crie - 14 * saut, y=9 * on(u, .1, 2) + 8 * crie * S(TAU * u * 24))
        ailes(p, .06 * b + .75 * crie + .6 * saut, u, 17 * crie + 20 * saut, 24)
        for c, k in (("_G", 1), ("_D", -1)):
            D.pied(p, c, dx=1.5 * k, dz=6.0 * saut, pitch=16 * saut)

    def pas(duty, L_, h, z, amp, pen, tal):
        def f(p, u, t):
            w, c_ = on(u, .02), C(TAU * u)
            bob = C(2 * TAU * (u - .16))
            p.d("Bassin", y=1.3 * w, z=z + 1.7 * amp * C(2 * TAU * (u - .34)), x=1.0 * on(u, .1, 2)).r("Bassin", r=5.5 * w, y=-8 * amp * c_, p=pen + 2.5 * bob)
            p.r("Torse", r=-6 * w, y=9 * amp * c_, p=-pen * .2 - 2.5 * bob)
            cou(p, .34 * bob * amp - pen * .030, -4 * amp * c_)
            p.r("Tete", y=-2 * amp * c_, r=3 * w, p=-pen * .75 - 2 * bob).r("Machoire", p=3 + pen * .8 + 3 * bob)
            p.r("Crete", p=pen * 1.2 + 6 * on(u, .1, 2))
            p.r("Queue", p=-pen * .7 + 6 * on(u, .2, 2), y=12 * amp * on(u, .3))
            ailes(p, .12 + pen * .035, u, 7 * amp + pen * .5)
            D.pas(p, u, duty, L_, h, dy=-3.0, talon=tal, avant=-22)
        return f

    def bec(p, u, t):
        """Coup de bec, puis il tire et secoue. Contact a 38 %."""
        a = cle(u, (0, 0), (.20, 1), (.27, .96), (.37, 0), (1, 0))
        d = cle(u, (0, 0), (.25, -.05), (.38, 1), (.50, .94), (.72, .2), (1, 0))
        ti = bosse(u, .42, .50, .60, .74)
        p.d("Bassin", x=-5 * a + 11 * d - 5 * ti, z=-2 * a - 5 * d).r("Bassin", p=-11 * a + 19 * d - 4 * ti)
        p.r("Torse", p=-10 * a + 11 * d)
        p.r("Cou1", p=-32 * a + 30 * d - 16 * ti).r("Cou2", p=-24 * a + 26 * d).r("Tete", p=42 * a - 40 * d + 10 * ti, r=13 * S(TAU * u * 7) * ti, y=9 * S(TAU * u * 7 + 1) * ti).r("Machoire", p=32 * bosse(u, .16, .30, .35, .385) + 10 * bosse(u, .66, .72, .75, .85))
        p.r("Crete", p=-36 * max(a, .8 * d)).r("Queue", p=18 * a - 18 * d)
        ailes(p, 1.0 * a + .8 * d, u, 11 * d + 8 * a, 9)
        D.pose(p, G=dict(dx=11 * bosse(u, .20, .36, .74, 1), dz=5 * bosse(u, .20, .28, .30, .37) + 3 * bosse(u, .74, .84, .88, 1)), D=dict(dx=-6 * bosse(u, .02, .14, .78, 1), dz=3 * bosse(u, .02, .08, .1, .15), pitch=16 * bosse(u, .24, .38, .55, .75)))

    def mort(p, u, t):
        """Il part a la renverse, bat des moignons, se fige pattes repliees."""
        s_ = bosse(u, .0, .08, .12, .24)
        a = cle(u, (.08, 0), (.24, .25), (.46, 1), (1, 1))
        reb = bosse(u, .44, .51, .53, .62)
        tw = bosse(u, .58, .63, .65, .72) + .5 * bosse(u, .74, .78, .79, .85)
        p.d("Bassin", x=-4 * s_, z=4 * s_ - 28.5 * a + 2.5 * reb, y=-6 * a).r("Bassin", p=-12 * s_ + 6 * a, r=88 * a - 6 * reb)
        p.r("Torse", p=-9 * s_ + 4 * a)
        p.r("Cou1", p=-28 * s_ + 14 * a - 10 * reb, y=-6 * a).r("Cou2", p=-22 * s_ + 14 * a, y=-6 * a).r("Tete", p=30 * s_ - 8 * a, y=5 * a).r("Machoire", p=30 * s_ + 14 * a)
        p.r("Crete", p=-34 * s_ + 24 * a).r("Queue", p=18 * s_ + 8 * a, y=-8 * a)
        ailes(p, 1.2 * s_ + .3 * a, u, 20 * bosse(u, .06, .14, .36, .52), 14)
        for c, k in (("_G", 1), ("_D", -1)):
            p.r("Cuisse" + c, p=(-26 + 10 * k) * a - 22 * tw * (k > 0) - 14 * s_, r=(-6 if k > 0 else 22) * a).r("Jambe" + c, p=(46 - 10 * k) * a - 8 * tw * (k > 0) + 12 * s_).r("Metat" + c, p=(-30 + 8 * k) * a - 18 * tw * (k > 0)).r("Pied" + c, p=64 * a + 14 * tw * (k > 0))
    v1, v2 = 21 / .56 / .40, 34 / .34 / .27
    clips = [Clip("Repos", 4.0, repos), Clip("Marche", .40, pas(.56, 21, 7, -2, 1, 4, 30), vitesse=v1), Clip("Course", .27, pas(.34, 34, 9.5, -3.4, 1.3, 15, 30), vitesse=v2), Clip("Attaque", .70, bec, False), Clip("Mort", 1.2, mort, False)]
    raideur(M_, O, W, clips, {"Pied_G": (11, 9, 0), "Pied_D": (11, -9, 0)}, e)
    detache(M_, O, W, clips, 60, spec)
    return "C_Rapaceau", M_, O, W, clips


# ================================================================== 13. Vasard
@bete
def vasard():
    """Pas de pattes : une onde part de la queue, souleve chaque anneau, l'avance et le repose. Un anneau pose ne bouge plus."""
    M_ = Modele("C_Vasard")
    e, t_ = etiquettes(M_), M_.C[:, 3]
    P = M_.P
    VAS = [(-76, 13, 14), (-56, 21, 21), (-33, 28, 28), (-8, 32, 32), (17, 31, 32), (40, 26, 30), (58, 20, 30)]
    XS = np.array([q[0] for q in VAS], float)
    n = len(VAS)
    O = Os()
    O("Racine", None, (0, 0, 0), (0, 0, 10), 1, "-")
    for i, (x, r, z) in enumerate(VAS):
        O("Anneau%d" % i, "Racine", (x, 0, z * .55), (x + 12, 0, z * .55), r, "-")
    O("Tete", "Anneau6", (64, 0, 34), (92, 0, 34), 14, "TETE")
    O("Mandib_G", "Tete", (81, 11, 31), (112, 14, 27), 6, "BA")
    O("Mandib_D", "Tete", (81, -11, 31), (112, -14, 27), 6, "BB")
    O("Herbes_G", "Anneau3", (0, 24, 44), (-20, 34, 30), 6, "-")
    O("Herbes_D", "Anneau3", (0, -24, 44), (-20, -34, 30), 6, "-")
    inv, comp = M_.soude()
    nb = np.bincount(comp)

    def par_x(X):
        """Poids des anneaux le long du corps : raccord doux entre voisins, la nuque passe a la tete."""
        w = np.zeros((len(X), len(O.nom)))
        k = np.clip(np.searchsorted(XS, X) - 1, 0, n - 2)
        f = np.clip((X - XS[k]) / (XS[k + 1] - XS[k]), 0, 1)
        f = f * f * (3 - 2 * f)
        w[np.arange(len(X)), O.i("Anneau0") + k] = 1 - f
        w[np.arange(len(X)), O.i("Anneau0") + k + 1] = f
        q = np.clip((X - 60) / 12, 0, 1)
        w *= (1 - q)[:, None]
        w[:, O.i("Tete")] += q
        return w
    W = par_x(P[:, 0])
    chair = np.isin(e, ("",)) & (nb[comp] > 1500)
    # chaque coquille, galet ou baton reste rigide et suit la peau a l'endroit ou il est cimente
    for c in np.unique(comp[~chair & (e == "")]):
        q = np.where(comp == c)[0]
        x0 = P[q, 0].mean() + (0.18 * np.ptp(P[q, 0]) if len(q) > 60 else 0)
        W[q] = par_x(np.array([x0]))
    for a, b in (("TETE", "Tete"), ("BA", "Mandib_G"), ("BB", "Mandib_D")):
        colle_a(O, W, np.where(e == a)[0], b)
    for c in np.unique(comp[e == "ROS"]):                       # herbes d'eau : la racine suit la peau, le bout traine
        q = np.where(comp == c)[0]
        r = q[np.argmin(t_[q])]
        w = par_x(P[[r], 0])
        f = doux(t_[q], .1, 1)[:, None] * .75
        h = np.zeros((1, len(O.nom)))
        h[0, O.i("Herbes_G" if P[r, 1] > 0 else "Herbes_D")] = 1
        W[q] = w * (1 - f) + h * f if abs(P[r, 0] + 8) < 34 else w
    W = quatre(W)

    def corps(p, dx=0, dy=0, dz=0, ecr=0, tan=None):
        """Place les anneaux ; chacun s'incline vers ses voisins, le dos se bombe quand le corps se tasse."""
        dx, dy, dz = (np.broadcast_to(np.asarray(q, float), (n,)) for q in (dx, dy, dz))
        gz, gy = np.gradient(dz, XS), np.gradient(dy, XS)
        pi_ = np.clip(-np.degrees(np.arctan(gz)) * .7, -26, 26)
        for i in range(n):                                      # le bourrelet pose reste ou il est quand l'anneau s'incline
            h_ = VAS[i][2] * .55
            a_ = math.radians(pi_[i])
            p.d("Anneau%d" % i, dx[i] + h_ * S(a_), dy[i], dz[i] - h_ * (1 - C(a_))).r("Anneau%d" % i, p=pi_[i], y=np.clip(math.degrees(math.atan(gy[i])) * .8, -25, 25), r=0 if tan is None else tan[i])
        p.r("Tete", p=-.75 * pi_[-1])

    def herbes(p, u, k=1, cyc=2):
        for c, s in (("_G", 1), ("_D", -1)):
            p.r("Herbes" + c, p=5 * k * on(u, .1, cyc), r=4 * k * s * on(u, .3, cyc))

    def machoires(p, k):
        """k > 0 : ouvertes."""
        p.r("Mandib_G", y=24 * k, p=-5 * k).r("Mandib_D", y=-24 * k, p=-5 * k)

    ph = np.arange(n) / n

    def repos(p, u, t):
        """Un frisson lent remonte le corps ; la tete tate la vase, les machoires essaient quelque chose."""
        f = np.array([bosse((u * 2 - .55 * q) % 1, .0, .16, .22, .40) for q in ph])
        so = on(u, 0, 2)
        y = cle(u, (.10, 0), (.24, 1), (.40, .9), (.56, -1), (.74, -.8), (.90, 0), (1, 0))
        av = np.clip(np.arange(n) - 3, 0, 3) / 3
        corps(p, dx=-1.6 * f, dy=5.5 * y * av ** 1.5, dz=1.2 * so * (.3 + .7 * np.sin(np.linspace(.3, 2.6, n))) + 3.4 * f + av ** 2 * (2 * on(u, .2) + 1))
        ma = bosse(u, .30, .34, .35, .385) + .8 * bosse(u, .40, .43, .44, .475) + bosse(u, .64, .70, .73, .765)
        p.r("Tete", y=17 * y, p=5 * on(u, .1) - 7 * ma + 4, r=5 * y)
        machoires(p, .12 + .08 * so + .85 * ma)
        herbes(p, u)

    def rampe(L_, duty, h, lag, ec):
        def f(p, u, t):
            dx, dz = np.zeros(n), np.zeros(n)
            for i in range(n):
                x, z, r = foulee(u - lag * i, duty, L_, h, talon=0, avant=0)
                dx[i], dz[i] = x, z
            cy = 2.2 * np.sin(TAU * (u - lag * np.arange(n)) + 1.2) * (dz / max(h, 1))      # le poids passe d'un flanc a l'autre
            corps(p, dx=dx, dy=cy, dz=dz, tan=3.0 * np.sin(TAU * (u - lag * np.arange(n))) * (dz / max(h, 1)))
            p.r("Tete", p=2 - 7 * ec * on(u - lag * 6, .05), y=7 * on(u, .3), r=3 * on(u, .1))
            machoires(p, .25 + .25 * ec * (.5 + .5 * on(u, .2)))
            herbes(p, u, 1.1 * ec, 1)
        return f

    def mord(p, u, t):
        """L'avant se dresse, machoires grandes ouvertes, et s'abat ; il cisaille. Contact a 42 %."""
        a = cle(u, (0, 0), (.24, 1), (.31, 1.03), (.41, 0), (1, 0))
        d = cle(u, (0, 0), (.30, 0), (.42, 1), (.60, .95), (.86, 0), (1, 0))
        av = np.clip(np.arange(n) - 2, 0, 4) / 4
        ti = bosse(u, .45, .50, .58, .70) * S(TAU * u * 7)
        corps(p, dx=av * (-13 * a + 25 * d) - (1 - av) * 2 * a, dy=6 * ti * av ** 2, dz=av ** 1.7 * (34 * a - 1.5 * d) + 4 * bosse(u, .42, .46, .48, .6) * np.sin(np.linspace(0, PI, n)))
        p.r("Tete", p=-24 * a + 15 * d, y=9 * ti, r=11 * ti)
        ou_ = bosse(u, .08, .26, .37, .425)
        machoires(p, .12 + 1.5 * ou_ - .35 * bosse(u, .41, .44, .58, .72) + .4 * bosse(u, .50, .53, .54, .57))
        herbes(p, u, 3 * (a + d), 3)

    def mort(p, u, t):
        """Il se tord, se dresse une derniere fois, puis se vide : le corps s'etale et les coquilles s'affaissent."""
        s_ = bosse(u, .0, .10, .16, .34)
        a = cle(u, (.16, 0), (.50, 1), (.56, .95), (.62, 1), (1, 1))
        to = bosse(u, .04, .14, .30, .56) * S(TAU * u * 3.2)
        i_ = np.arange(n)
        av = np.clip(i_ - 2, 0, 4) / 4
        corps(p, dx=(i_ - 3) * 3.2 * a - 7 * s_ * av, dy=9 * to * np.sin(i_ * 1.1) + a * np.array([-9, -4, 1, 3, 2, -4, -12.0]), dz=26 * s_ * av ** 1.7 - a * np.array([2, 4, 6, 7.5, 7, 6, 7.0]),
              tan=a * np.array([4, 7, 11, 14, 13, 16, 20.0]) + 10 * to)
        p.d("Tete", z=-7 * a).r("Tete", p=-20 * s_ + 7 * a, y=-17 * a + 10 * to, r=13 * a)
        p.r("Mandib_G", y=24 * (1.3 * s_ + .35 * a), p=1 * a).r("Mandib_D", y=-24 * (1.3 * s_ + .85 * a), p=-9 * a)
        herbes(p, u, 3 * (1 - a))
    v1, v2 = 25 / .62 / .86, 38 / .54 / .42
    clips = [Clip("Repos", 5.0, repos), Clip("Marche", .86, rampe(25, .62, 9, .125, 1), vitesse=v1), Clip("Course", .42, rampe(38, .54, 13, .125, 1.7), vitesse=v2), Clip("Attaque", 1.05, mord, False), Clip("Mort", 2.0, mort, False)]
    raideur(M_, O, W, clips, {"Anneau2": (-33, 0, 0), "Anneau5": (40, 0, 0)}, e)
    return "C_Vasard", M_, O, W, clips


# ================================================================== 14. Belier des Ecluses
@bete
def belier():
    M_ = Modele("C_Belier")
    e, t_ = etiquettes(M_), M_.C[:, 3]
    P = M_.P
    EP, CO, CA, BO = (62, 38, 160), (32, 46, 108), (53, 48, 56), (49, 49, 20)
    HA, GE, JR, CH = (-98, 34, 158), (-70, 44, 104), (-122, 45, 64), (-103, 46, 20)
    O = Os()
    O("Racine", None, (0, 0, 0), (0, 0, 10), 1, "-")
    O("Bassin", "Racine", (-108, 0, 160), (-70, 0, 160), 48)
    O("Ventre", "Bassin", (-58, 0, 158), (-12, 0, 160), 56)
    O("Torse", "Ventre", (-4, 0, 168), (58, 0, 180), 62)
    O("Cou", "Torse", (84, 0, 186), (124, 0, 178), 46)
    O("Tete", "Cou", (142, 0, 172), (208, 0, 118), 34, "|TETE")
    O("Machoire", "Tete", (166, 0, 130), (214, 0, 90), 12, "MACH")
    O("Algues", "Tete", (208, 0, 168), (212, 0, 140), 10, "-")
    O("Queue1", "Bassin", (-160, 0, 174), (-180, 0, 154), 7, "QUEUE")
    O("Queue2", "Queue1", (-180, 0, 154), (-176, 3, 90), 7, "QUEUE")
    O.pair("Bras", "Torse", EP, CO, 30, "@|")
    O.pair("Avbras", "Bras", CO, CA, 18, "@")
    O.pair("Carpe", "Avbras", CA, BO, 14, "@")
    O.pair("Patte", "Carpe", BO, (64, 49, 4), 15, "@")
    O.pair("Cuisse", "Bassin", HA, GE, 36, "%|")
    O.pair("Jambe", "Cuisse", GE, JR, 18, "%")
    O.pair("Metat", "Jambe", JR, CH, 13, "%")
    O.pair("Pied", "Metat", CH, (-88, 46, 4), 15, "%")
    O("Collier", "Cou", (112, 0, 176), (112, 0, 92), 20, "-")
    O("Bout1", "Torse", (84, 61, 158), (85, 68, 124), 6, "-")
    O("Bout2", "Bout1", (85, 68, 124), (85, 68, 88), 6, "-")
    grp(O, {"@": "BR", "%": "JA"})
    inv, comp = M_.soude()
    nb = np.bincount(comp)
    chair = comp == int(np.argmax(nb))
    SP = ("CAGE", "P2", "ECH", "AIG", "AID", "P1", "BARBE")
    g = np.where(np.isin(e, SP), "", e)
    W = poids(M_, O, g, net=2.6, lisse=5, petit=260)
    bride(M_, O, W, ("Cuisse_G", "Cuisse_D"), lambda P: np.where(e == "", np.clip((186 - P[:, 2]) / 40, 0, 1) * np.clip((np.abs(P[:, 1]) - 8) / 18, 0, 1), 1))
    bride(M_, O, W, ("Bras_G", "Bras_D"), lambda P: np.where(e == "", np.clip((196 - P[:, 2]) / 40, 0, 1) * np.clip((np.abs(P[:, 1]) - 12) / 18, 0, 1), 1))
    spec = np.isin(e, SP + ("TETE", "MACH", "QUEUE"))
    pattes = np.isin(e, ("BRG", "BRD", "JAG", "JAD")) & chair
    recolle(M_, W, 260, spec, chair | pattes)
    for a, b in (("TETE", "Tete"), ("MACH", "Machoire")):
        colle_a(O, W, np.where(e == a)[0], b)
    # sabots et fers : rigides
    for a, n in (("BRG", "Patte_G"), ("BRD", "Patte_D"), ("JAG", "Pied_G"), ("JAD", "Pied_D")):
        q = (e == a) & ~chair & (P[:, 2] < 30)
        ok = np.zeros(len(nb), bool)
        ok[np.unique(comp[q])] = True
        haut = np.zeros(len(nb))
        np.maximum.at(haut, comp, P[:, 2])
        colle_a(O, W, np.where((e == a) & ~chair & ok[comp] & (haut[comp] < 30))[0], n)
    chaine_w_ = chaine_w(O, ["Queue1", "Queue2"], doux(172 - P[e == "QUEUE"][:, 2], 0, 40), .2)
    W[e == "QUEUE"] = chaine_w_
    # le tablier et la mousse : chaque madrier d'un bloc, porte par le dos sous lui (jamais par les pattes)
    dos = chair & (P[:, 2] > 176) & (P[:, 0] < 100)
    c_ = np.unique(comp[e == "CAGE"])
    Q = np.array([P[comp == c].mean(0) for c in c_])
    for c, w in zip(c_, epouse(M_, W, Q, dos, 12)):
        W[comp == c] = w
    q = np.where(e == "P2")[0]
    W[q] = epouse(M_, W, P[q], dos, 12)
    # chaines : maillon par maillon
    for nm, fin in (("ECH", "Collier"), ("P1", None), ("AIG", None), ("AID", None)):
        for c in np.unique(comp[e == nm]):
            q = np.where(comp == c)[0]
            k, ce = float(t_[q].mean()), P[q].mean(0)
            w = np.zeros(len(O.nom))
            if nm == "ECH":
                w[O.i("Cou")], w[O.i("Collier")] = 1 - .9 * k, .9 * k
            elif nm == "P1":
                w[O.i("Bout1")] = 1 - doux(k, .40, .60)
                w[O.i("Bout2")] = doux(k, .40, .60)
                w = w * doux(k, 0, .12) + (1 - doux(k, 0, .12)) * np.eye(len(O.nom))[O.i("Torse")]
            else:
                f = doux(k, .05, .95)
                w[O.i("Tete")], w[O.i("Torse")] = 1 - f, f
            W[q] = w
    q = np.where(e == "BARBE")[0]
    f = doux(t_[q], .1, 1) * .85
    W[q] = 0
    W[q, O.i("Tete")], W[q, O.i("Algues")] = 1 - f, f
    W = quatre(W)
    AR = Trois(O, (-86, 46, 0), CH, JR, .24, .26, kp=.6, arriere=(-116, 46, 0))
    AV = Trois(O, (68, 49, 0), BO, CA, .26, 1.05, ("Bras", "Avbras", "Carpe", "Patte"), .7, -1, (38, 49, 0))

    def pend_(p, u, a, cyc=1, vent=0, bal=0):
        """Chaines, algues, queue : l'aplomb, avec du retard et du poids."""
        p.mele("Collier", .85, vent * .5 + a * on(u, .08, cyc), 0, .7 * a * on(u, .33, cyc) + bal)
        p.mele("Bout1", .9, vent * .8 + 1.4 * a * on(u, .02, cyc), 0, 1.2 * a * on(u, .27, cyc) + bal)
        p.mele("Bout2", .9, vent + 2.2 * a * on(u, -.10, cyc), 0, 1.6 * a * on(u, .17, cyc) + bal)
        p.mele("Algues", .85, vent + 1.6 * a * on(u, -.05, cyc), 0, a * on(u, .2, cyc) + bal)

    def queue_(p, u, a, k=0, cyc=1):
        p.r("Queue1", p=k + .5 * a * on(u, .1, cyc), y=a * on(u, .3, cyc), r=.4 * a * on(u, .3, cyc)).r("Queue2", p=.8 * k + .6 * a * on(u, 0, cyc), y=1.2 * a * on(u, .18, cyc), r=.8 * a * on(u, .18, cyc))

    def repos(p, u, t):
        """Il souffle comme une forge ; il rumine, balance lentement ses vantaux, gratte le sol d'un sabot."""
        b = on(u, 0, 2)
        y = cle(u, (.05, 0), (.22, 1), (.38, .9), (.56, -.8), (.70, -.7), (.84, 0), (1, 0))
        gr = bosse(u, .72, .76, .78, .82) + bosse(u, .82, .86, .88, .93)
        ru = bosse(u, .06, .5, .56, .68) * on(u, 0, 11)
        p.d("Bassin", z=-6 + 1.3 * b, y=2.4 * on(u, .02)).r("Bassin", r=1.2 * on(u, .05), p=.6 * b)
        p.r("Ventre", p=-.8 * b, r=-.4 * on(u, .05)).r("Torse", p=-1.4 * b + 2, r=-1.0 * on(u, .05))
        p.r("Cou", p=8 + 1.6 * on(u, -.06, 2) + 5 * gr, y=7 * y).r("Tete", p=-3 + 1.2 * on(u, -.10, 2) + 3 * gr, y=8 * y, r=5 * y)
        p.r("Machoire", p=3 + 2.5 * ru + 6 * bosse(u, .70, .74, .90, .95), y=3 * ru)
        pend_(p, u, 1.8, 2)
        queue_(p, u, 10, 0, 2)
        AR.pose(p, G=dict(dx=6), D=dict(dx=-9))
        k = cle(u, (.72, 0), (.755, 1), (.80, -1), (.82, -1), (.855, 1), (.91, -1), (.93, -1), (.97, 0), (1, 0))
        AV.pose(p, G=dict(dx=-4), D=dict(dx=5 + 9 * k, dz=12 * gr + 5 * bosse(u, .93, .95, .955, .975), pitch=22 * gr))

    def marche(p, u, t):
        """Un pas de boeuf de halage : quatre temps, la tete plonge a chaque pose d'un anterieur."""
        L_, du = 92, .68
        w, c_ = on(u, .02), C(TAU * u)
        av = C(2 * TAU * (u - .23 - .06))
        p.d("Bassin", y=5 * w, z=-10 + 2.2 * C(2 * TAU * (u - .34))).r("Bassin", r=3.2 * w, y=-3.5 * c_, p=.8 * on(u, .2, 2))
        p.r("Ventre", y=3 * C(TAU * (u - .08)), r=-1.4 * w).r("Torse", r=-4.0 * on(u, -.20), y=3.2 * C(TAU * (u - .22)), p=1.4 * av)
        p.r("Cou", p=9 + 3.4 * av, y=-2.5 * C(TAU * (u - .24))).r("Tete", p=-1 + 2.4 * C(2 * TAU * (u - .33)), r=3 * on(u, -.18))
        p.r("Machoire", p=4 + 2 * av)
        pend_(p, u, 4.5, 2)
        queue_(p, u, 14, 4)
        for c, d in (("_G", 0), ("_D", .5)):
            x, z, r = foulee(u - d, du, L_, 17, talon=30, avant=-8)
            AR.pied(p, c, 4 + x, -5, z, r)
            x, z, r = foulee(u - d - .23, du, L_, 19, talon=30, avant=-8)
            p.d("Bras" + c, x=.10 * x, z=.10 * z)
            AV.pied(p, c, -2 + x, -5, z, r)

    def course(p, u, t):
        """La charge : galop lourd, front baisse, vantaux en avant."""
        L_, du = 150, .36
        f = C(TAU * (u - .30))
        p.d("Bassin", z=-13 + 8 * C(TAU * (u - .54)), x=6 * f).r("Bassin", p=-3 + 7 * f + 4 * C(TAU * (u - .95)))
        p.r("Ventre", p=4 - 6 * f).r("Torse", p=5 - 4.5 * f, r=2 * on(u))
        p.r("Cou", p=9 + 3 * f).r("Tete", p=2 + 3 * on(u, .1), r=-2 * on(u))
        p.r("Machoire", p=9 + 5 * on(u, .3))
        pend_(p, u, 9, 1, 24)
        queue_(p, u, 14, 36)
        for c, a, b in (("_G", .0, .44), ("_D", .12, .57)):
            x, z, r = foulee(u - a, du, L_, 34, talon=42, avant=-10)
            AR.pied(p, c, 12 + x, -7, z, r)
            x, z, r = foulee(u - b, du, L_, 40, talon=40, avant=-10)
            p.d("Bras" + c, x=.11 * x, z=.13 * z)
            AV.pied(p, c, -8 + x, -6, z, r)

    def corne(p, u, t):
        """Il baisse la tete, l'arrache de cote et vers le haut : la corne ferree balaie. Contact a 42 %."""
        a = cle(u, (0, 0), (.24, 1), (.31, 1), (.42, .1), (.52, 0), (1, 0))
        d = cle(u, (0, 0), (.29, 0), (.42, 1), (.52, 1.06), (.66, .7), (.90, 0), (1, 0))
        ch = bosse(u, .41, .44, .47, .60) * S(TAU * t * 9)
        p.d("Bassin", x=-9 * a + 13 * d, z=-6 - 6 * a - 2 * d, y=5 * a - 7 * d).r("Bassin", p=3 * a - 2 * d, y=-3 * a + 4 * d)
        p.r("Ventre", y=-3 * a + 4 * d).r("Torse", p=6 * a - 6 * d, y=-5 * a + 8 * d, r=5 * a - 7 * d + ch)
        p.r("Cou", p=8 + 13 * a - 19 * d, y=-17 * a + 22 * d).r("Tete", p=-3 + 9 * a - 9 * d, y=-14 * a + 20 * d, r=20 * a - 26 * d + 2 * ch)
        p.r("Machoire", p=3 + 13 * bosse(u, .12, .30, .44, .62))
        pend_(p, u, 5, 2, -10 * a + 6 * d, 14 * a - 26 * d * bosse(u, .30, .42, .50, .74))
        queue_(p, u, 12, 8 * d, 2)
        AR.pose(p, G=dict(dx=6), D=dict(dx=-9, pitch=12 * d))
        rt = lambda s: cle(u, (.26 + s, 0), (.40 + s, 1), (.70 + s, 1), (.86 + s, 0), (1, 0))
        lv = lambda s: bosse(u, .26 + s, .32 + s, .34 + s, .40 + s) + .7 * bosse(u, .70 + s, .77 + s, .80 + s, .86 + s)
        AV.pose(p, G=dict(dx=-4 + 6 * rt(.05), dz=7 * lv(.05)), D=dict(dx=5 + 21 * rt(0), dz=13 * lv(0)))

    def belier_(p, u, t):
        """Le coup de belier : il se ramasse sur l'arriere, se jette, et le poteau ferre frappe a 46 %. Le choc remonte tout le corps."""
        a = cle(u, (0, 0), (.28, 1), (.35, 1.03), (.46, 0), (1, 0))
        d = cle(u, (0, 0), (.34, 0), (.46, 1), (.50, .90), (.64, .86), (.90, 0), (1, 0))
        ch = bosse(u, .455, .475, .49, .66)
        vb = ch * S(TAU * t * 11)
        p.d("Bassin", x=-38 * a + 54 * d - 6 * ch, z=-6 - 17 * a - 6 * d + 3 * ch).r("Bassin", p=-5 * a + 4 * d + 3 * ch)
        p.r("Ventre", p=-3 * a + 3 * d - 4 * ch).r("Torse", p=-3 * a + 3 * d - 4 * ch, r=1.0 * vb)
        p.r("Cou", p=8 - 13 * a + 7 * d - 7 * ch).r("Tete", p=-3 + 25 * a + 4 * d - 5 * ch, r=1.6 * vb)
        p.r("Machoire", p=3 + 11 * bosse(u, .08, .24, .36, .45) + 9 * bosse(u, .50, .56, .66, .8))
        pend_(p, u, 4, 3, -20 * a + 46 * bosse(u, .44, .49, .52, .72))
        queue_(p, u, 10, 26 * d - 8 * a, 2)
        # l'arriere pousse sans quitter le sol ; l'avant fait un pas, recoit, puis revient
        AR.pose(p, G=dict(dx=6, pitch=24 * d), D=dict(dx=-9, pitch=28 * d))
        for c, s, x0 in (("G", 0, -4), ("D", .035, 5)):
            x = cle(u, (.02 + s, 0), (.13 + s, -20), (.345 + s, -20), (.455 + s, 50), (.70 + s, 50), (.84 + s, 0), (1, 0))
            z = bosse(u, .02 + s, .07 + s, .08 + s, .13 + s) * 8 + bosse(u, .345 + s, .39 + s, .41 + s, .455 + s) * 24 + bosse(u, .70 + s, .76 + s, .78 + s, .84 + s) * 12
            AV.pied(p, "_" + c, dx=x0 + x, dz=z, pitch=20 * bosse(u, .345 + s, .37 + s, .39 + s, .43 + s))

    def mort(p, u, t):
        """Les anterieurs plient, le front s'ecrase au sol, puis l'arriere descend et la masse se couche."""
        s_ = bosse(u, .0, .07, .11, .20)
        g_ = cle(u, (.10, 0), (.30, 1), (.34, .96), (.38, 1), (1, 1))      # a genoux
        a = cle(u, (.30, 0), (.58, 1), (.62, .97), (.67, 1), (1, 1))        # l'arriere tombe et le corps penche
        n = cle(u, (.24, 0), (.44, 1), (.48, .92), (.53, 1), (1, 1))
        so = bosse(u, .74, .82, .86, .97)
        p.d("Bassin", x=-10 * s_ + 14 * g_ + 6 * a, y=-9 * a, z=-6 + 4 * s_ - 14 * g_ - 71 * a + 1.5 * so).r("Bassin", p=-6 * s_ + 13 * g_ * (1 - a) + 1 * a, r=17 * a)
        p.r("Ventre", p=4 * g_ * (1 - .8 * a), r=1 * a).r("Torse", p=5 * g_ * (1 - .95 * a) - 1.2 * so, r=1 * a, y=-3 * a)
        p.r("Cou", p=8 - 16 * s_ + 6 * g_ - 9 * n, y=-9 * n).r("Tete", p=-3 - 14 * s_)
        p.mele("Tete", .95 * cle(u, (.13, 0), (.34, .8), (.44, 1), (1, 1)), -24 - 9 * n + 4 * bosse(u, .36, .44, .47, .56), -14 * n, 2 * n)      # menton pose au sol, les cornes calent la tete
        p.r("Machoire", p=3 + 18 * bosse(u, .02, .09, .22, .36) + 1 * n)
        pend_(p, u, 3 * (1 - n), 2, 14 * bosse(u, .26, .36, .42, .56))
        for c in ("Bout1", "Bout2"):
            p.mele(c, .9 * a, -58 if c == "Bout1" else -84, 0, 0)
        p.mele("Collier", .8 * n, 62, 0, 0)
        queue_(p, u, 5 * (1 - a), 6 * s_ - 4 * a)
        for c, k in (("G", 1), ("D", -1)):
            AR.pied(p, "_" + c, dx=(6 if k > 0 else -9) + (34 if k > 0 else 20) * a, dy=(20 if k > 0 else 7) * a, dz=0, pitch=0, ouvre=.9 * a, pm=-46 * a)
            AV.pied(p, "_" + c, dx=(-4 if k > 0 else 5) - (22 if k > 0 else 30) * g_ - 6 * a, dy=(12 if k > 0 else 2) * a, dz=3 * g_, pitch=78 * g_, ouvre=.5 * a, pm=22 * g_)
        au_sol(p, ("Bout1", "Bout2", "Collier"), 4)
    v1, v2 = 92 / .68 / 1.3, 150 / .36 / .72
    clips = [Clip("Repos", 6.0, repos), Clip("Marche", 1.3, marche, vitesse=v1), Clip("Course", .72, course, vitesse=v2), Clip("Attaque", 1.3, corne, False), Clip("Attaque2", 1.7, belier_, False), Clip("Mort", 2.8, mort, False)]
    raideur(M_, O, W, clips, {"Pied_G": (-98, 46, 0), "Patte_G": (54, 49, 0)}, e)
    detache(M_, O, W, clips, 260, spec)
    return "C_Belier", M_, O, W, clips


VUES["belier"] = dict(cadre=((20, 0, 140), 560), n=7, px=(400, 330))
VUES["givrette"] = dict(vues=((-48, 12),), cadre=((0, 0, 30), 96), n=8, px=(330, 300))
VUES["silure"] = dict(vues=((-52, 14),), cadre=((90, 0, 190), 1080), n=7, px=(440, 360))
VUES["vouivre"] = dict(cadre=((-10, 0, 185), 760), n=7, px=(400, 340))


def bonhomme(x, y):
    """Silhouette d'un champion de 200 cm, pour l'echelle."""
    V, F = [], []
    a, b = np.linspace(0, TAU, 17)[:-1], np.linspace(-PI / 2, PI / 2, 9)
    for c, r in (((0, 0, 187), (10, 9, 13)), ((0, 0, 150), (15, 24, 27)), ((0, 0, 116), (13, 19, 20)), ((0, 11, 78), (9.5, 9.5, 34)), ((0, -11, 78), (9.5, 9.5, 34)), ((0, 12, 28), (7.5, 7.5, 30)), ((0, -12, 28), (7.5, 7.5, 30)),
                 ((5, 12, 4), (15, 6, 5)), ((5, -12, 4), (15, 6, 5)), ((0, 29, 142), (7, 7, 26)), ((0, -29, 142), (7, 7, 26)), ((3, 33, 104), (6, 6, 25)), ((3, -33, 104), (6, 6, 25))):
        o0 = len(V)
        for q in b:
            V += [(x + c[0] + r[0] * math.cos(q) * math.cos(k), y + c[1] + r[1] * math.cos(q) * math.sin(k), c[2] + r[2] * math.sin(q)) for k in a]
        F += [(o0 + i * 16 + j, o0 + i * 16 + (j + 1) % 16, o0 + (i + 1) * 16 + (j + 1) % 16, o0 + (i + 1) * 16 + j) for i in range(8) for j in range(16)]
    me = bpy.data.meshes.new("champion")
    me.from_pydata([tuple(float(k) for k in q) for q in V], [], F)
    m = bpy.data.materials.new("champion")
    m.diffuse_color = (.10, .16, .30, 1)
    me.materials.append(m)
    bpy.context.collection.objects.link(bpy.data.objects.new("champion", me))


RANGS = ((("silure", 1130), ("vouivre", 860)), (("belier", 620), ("gardeau", 340), ("roncier", 390), ("meulier", 330), ("crapaud", 340)),
         (("brumeloup", 410), ("vasard", 330), ("rapace", 330), ("crabe", 270), ("rapaceau", 220), ("meulot", 220), ("givrette", 190)))


def planche_monstres(e=1.36, az=-52, el=9):
    """Toutes les betes, premiere pose du repos, a la meme echelle ; un champion de 200 cm ouvre chaque rang."""
    VITE[0] = True
    R = []
    for rang, (haut, bas) in zip(RANGS, ((575, 130), (330, 60), (215, 60))):
        L_ = []
        for nom, larg in (("", 120),) + rang:
            w, h = int(larg * e), int((haut + bas) * e)
            s, cam = scene((w, h))
            cx, cy = 0.0, 0.0
            if nom:
                if not os.path.exists(os.path.join(ART, "SM_C_%s.mesh" % nom.capitalize())):
                    log("planche : manque", nom)
                    continue
                n_, M_, O, W, clips = BETES[nom]()
                o = objet(M_)
                X = deforme(M_, O, W, pose_a(O, clips[0], .12))[0]
                pose_objet(o, X)
                q = X[X[:, 2] > -bas]
                d = np.array((-math.sin(math.radians(az)), math.cos(math.radians(az))))        # droite de l'image
                k = (q[:, :2] @ d)
                cx, cy = d * (k.min() + k.max()) / 2
            else:
                bonhomme(0, 0)
            zc = (haut - bas) / 2 / math.cos(math.radians(el))
            fo = bpy.data.curves.new("t", "FONT")               # le nom, sous la bete
            fo.body, fo.size, fo.align_x = (nom.capitalize() if nom else "2 m"), 26, "CENTER"
            to = bpy.data.objects.new("t", fo)
            bpy.context.collection.objects.link(to)
            vise(cam, (cx, cy, zc), az, el, max(w, h) / e)
            from mathutils import Vector
            to.rotation_euler = cam.rotation_euler
            a, b = math.radians(az), math.radians(el)
            v = Vector((math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b)))
            to.location = Vector((float(cx), float(cy), float(zc))) + v * 900 - Vector((-math.sin(b) * math.cos(a), -math.sin(b) * math.sin(a), math.cos(b))) * ((haut + bas) / 2 - 12)
            L_.append(rend(os.path.join(PREVIEW, "_e%d.png" % os.getpid())))
        R.append(np.concatenate(L_, 1))
    w = max(A.shape[1] for A in R)
    R = [np.concatenate([A, np.broadcast_to(A[-1:, -1:], (A.shape[0], w - A.shape[1], 3))], 1) for A in R]
    ecris("planche_monstres", np.concatenate(R[::-1], 0))
    log("planche_monstres")


def lance(A):
    if A[0] == "planche":
        return planche_monstres()
    if A[0] == "sauts":
        return sauts(A[1:] or list(BETES))
    if A[0] == "mesures":
        for n in A[1:]:
            mesures(n)
        return
    os_, gros_ = "os" in A, "gros" in A
    quoi = [a[2:] for a in A if a.startswith("c=")]
    for a in A:
        if a not in BETES:
            continue
        nom, M_, O, W, clips = BETES[a]()
        W, clips = quatre(W), doucir(O, clips)
        voir = [c for c in clips if not quoi or c.nom in quoi[0].split("+")]
        exporte(nom, M_, O, W, clips)
        dit_sauts(O, clips, 60)
        planche(nom, M_, O, W, voir, **{**dict(os_=os_), **VUES.get(a, {}), **(dict(n=6, px=(560, 480)) if gros_ else {})})


if __name__ == "__main__":
    lance(sys.argv[sys.argv.index("--") + 1:])
