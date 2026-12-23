"""Arlo, le Jongleur Ecarlate : acrobate du Cirque de Noctaine (voir CHAMPIONS.md, fiche 27).

Lancer : pool.ps1 'h_arlo:croquis27' | 'h_arlo:champion27'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from heros4 import *

brancher(sys.modules[__name__])

TEINT = (.585, .385, .290)
JAIS, BLANC, ECAR = A3(.020, .017, .024), A3(.700, .660, .600), A3(.500, .022, .020)


# ------------------------------------------------------------------ Outils
def losanges(res=1024, n=4, m=2, seed=4):
    """Etoffe d'arlequin : seize losanges de trois couleurs, deux voisins jamais pareils. Images : noir, creme, couture."""
    v, u = np.meshgrid((np.arange(res) + .5) / res, (np.arange(res) + .5) / res, indexing="ij")
    a, b = n * u + m * v, n * u - m * v
    fa, fb = np.floor(a), np.floor(b)
    ci, cj = np.round((fa + fb + 1) % (2 * n)).astype(int), np.round((fa - fb) % (2 * m)).astype(int)
    g = np.random.default_rng(seed)
    cases = [(i, k) for i in range(2 * n) for k in range(2 * m) if (i + k) % 2 == 1]
    while True:
        K = {}
        for (i, k) in cases:
            vus = {K.get(((i + p) % (2 * n), (k + q) % (2 * m))) for p in (-1, 1) for q in (-1, 1)}
            libre = [c for c in (0, 0, 1, 2) if c not in vus]
            if not libre:
                break
            K[(i, k)] = libre[g.integers(len(libre))]
        if len(K) == len(cases) and min(sum(c == q for c in K.values()) for q in (0, 1, 2)) >= 4:
            break
    C = np.zeros((res, res), int)
    for (i, k), c in K.items():
        C[(ci == i) & (cj == k)] = c
    bord = np.minimum(np.minimum(a - fa, 1 - a + fa), np.minimum(b - fb, 1 - b + fb))
    aa = 3.0 / res * n
    dedans = np.clip((bord - .022) / aa, 0, 1)
    for nom, A in (("los_noir", (C == 1) * dedans), ("los_creme", (C == 2) * dedans), ("los_fil", 1 - dedans)):
        img = bpy.data.images.new(nom, res, res, alpha=False, float_buffer=True)
        img.colorspace_settings.name = "Non-Color"
        img.pixels.foreach_set(np.repeat(np.clip(A, 0, 1)[..., None], 4, 2).astype(np.float32).ravel())
        img.update()
        AT.MOTIFS[nom] = img


def oriente(L, c, z, n):
    """Pieces modelees autour de Z, face a -Y -> monde : Z suit z, la face regarde n."""
    z = unit(z)
    n = unit(np.asarray(n, float) - z * (np.asarray(n, float) @ z))
    R = np.stack([np.cross(-n, z), -n, z], 1)
    for q in L:
        setV(q, getV(q) @ R.T + np.asarray(c, float))
    return L


def grelot(p, r=1.5, mat="gold"):
    """Grelot fendu."""
    p = np.asarray(p, float)
    o = net(lathe([(0, 1.15 * r), (.34 * r, 1.1 * r), (.40 * r, .92 * r), (.80 * r, .62 * r), (1.0 * r, .10 * r), (1.08 * r, 0), (1.0 * r, -.10 * r), (.78 * r, -.66 * r), (.3 * r, -.97 * r), (0, -1.0 * r)][::-1], 9, M[mat], "grelot"), 22)
    setV(o, getV(o) + p)
    return [o, net(H.blob(tuple(p + (0, -.55 * r, -.62 * r)), (.62 * r, .5 * r, .15 * r), "noir", sub=1), 0)]


# ------------------------------------------------------------------ Dagues
def dague(l=62.0):
    """Dague de lancer : lame en feuille longue, ame noire, trait de rubis, garde en losange, anneau au pommeau."""
    import armes
    L = []
    W = [(0, 2.1), (.07, 3.0), (.14, 2.35), (.40, 3.7), (.62, 5.0), (.76, 4.3), (.90, 1.9), (1, 0)]
    co = [(0, .30), (.55, .26), (.80, 0), (1, 0)]
    cn = [(t, -v_) for t, v_ in co]
    ce = [(t, v_ + .10 * (v_ > 0)) for t, v_ in co]
    cen = [(t, -v_) for t, v_ in ce]
    z0 = 10.5
    L += armes.tranche([(0, 0, z0), (0, 0, l)], W, W, [(0, 1.5), (.45, 1.35), (.85, .8), (1, .08)],
                       [(-1, 0, "tranchant"), (-.60, .78, "or_a"), (-.52, .95, "corps"), (cen, 1.0, "or_a"), (cn, 1.12, "rubis"), (0, .72, "rubis"), (co, 1.12, "or_a"), (ce, 1.0, "corps"), (.52, .95, "or_a"), (.60, .78, "tranchant"), (1, 0, None)], 44)
    lw = lambda z: float(armes.courbe(W, np.array([(z - z0) / (l - z0)]))[0])
    for i in range(3):                                                            # chapelet de losanges graves au plus large
        z, h = 39.5 + i * 4.6, 1.55 - .28 * i
        for s in (1, -1):
            P = [(s * 1.34, y, z + dz) for y, dz in ((0, -h * 1.3), (h * .8, 0), (0, h * 1.3), (-h * .8, 0), (0, -h * 1.3))]
            L.append(net(tube(P, [.17] * 5, 4, M["or_a"]), 20))
    # Garde : losange creux, deux cornes vers la lame
    for s in (1, -1):
        q = armes.tranche([(0, .8, 8.6), (0, 5.0, 7.6), (0, 9.2, 9.4), (0, 10.6, 14.6)], [(0, 1.7), (.5, 1.35), (1, 0)], [(0, 1.8), (.5, 1.25), (1, 0)], [(0, 1.7), (.6, 1.2), (1, .12)], [(-1, .2, "or_a"), (-.45, .95, "corps"), (.45, .95, "or_a"), (1, .2, None)], 20, angle=16)
        r = armes.tranche([(0, 4.6, 7.4), (0, 7.4, 5.0), (0, 8.0, 1.8)], [(0, .9), (1, 0)], [(0, .9), (1, 0)], [(0, .9), (1, .1)], [(-1, .1, "or_a"), (0, 1, "or_a"), (1, .1, None)], 9, angle=14)
        L += q + r if s > 0 else armes.miroir(q + r, 1)
        if s < 0:
            for x in q + r:
                bpy.data.objects.remove(x)
    P = [(0, 4.9), (3.6, 9.0), (0, 14.6), (-3.6, 9.0)]
    n_ = 4
    for m_, k, e in (("or_a", 1.0, 1.9), ("corps", .74, 2.3), ("rubis", .46, 2.75)):
        V = [(e * s, y * k, 9.4 + (z - 9.4) * k) for s in (1, -1) for y, z in P] + [((e - .5) * s, y * k * 1.16, 9.4 + (z - 9.4) * k * 1.16) for s in (1, -1) for y, z in P]
        F = [(0, 1, 2, 3), (7, 6, 5, 4)] + [(a, 8 + a, 8 + (a + 1) % n_, (a + 1) % n_) for a in range(n_)] + [(4 + a, 4 + (a + 1) % n_, 12 + (a + 1) % n_, 12 + a) for a in range(n_)] + [(8 + a, 12 + a, 12 + (a + 1) % n_, 8 + (a + 1) % n_) for a in range(n_)]
        o = mesh("losange", V, F, M[m_])
        bpy_normales(o)
        L.append(net(o, 12))
    armes.poignee(L, -7.6, 6.2, 1.35, "ecar", "or_a", 1.5, .85)
    armes.bagues(L, [(6.6, .9, 1.95), (-8.0, .9, 1.9)], "or_a", seg=10)
    a = np.linspace(0, TAU, 19)
    L.append(net(tube(np.stack([0 * a, np.sin(a) * 2.7, -11.4 - np.cos(a) * 2.7], 1), .72, 7, M["or_a"]), 24))
    armes.ruban_(L, (0, .6, -13.8), 17, 1.25, "ecar", None, 1.0, (.1, .35, -.95))
    armes.ruban_(L, (0, -.3, -13.8), 12, 1.0, "creme", None, 3.0, (-.2, -.25, -.95))
    return L


def petite(l=15.0, m_="ecar"):
    """Petite dague au fourreau, pour les ceintures. Pointe en bas, manche vers +Z."""
    L = [poutre([(0, 0, 0), (0, 0, -l * .55), (0, 0, -l)], [1.75, 1.55, .45], [.75, .7, .4], "cuir", (0, 1, 0), 3, 8, 5, 22), poutre([(0, 0, -.2), (0, 0, -2.4)], [2.0], [.95], "gold", (0, 1, 0), 3, 8, 3, 22), poutre([(0, 0, -l + 2.6), (0, 0, -l - .4)], [1.1, .5], [.8, .4], "gold", (0, 1, 0), 3, 8, 3, 22),
         poutre([(-3.0, 0, 1.5), (0, 0, .9), (3.0, 0, 1.5)], [.75, 1.0, .75], [.7, .9, .7], "acier", (0, 0, 1), 3, 7, 5, 22), poutre([(0, 0, 1.2), (0, 0, 6.6)], [1.0, .85], [.95, .8], m_, (0, 1, 0), 2.4, 8, 4, 22)]
    a = np.linspace(0, TAU, 12)
    L.append(net(tube(np.stack([np.sin(a) * 1.35, 0 * a, 8.0 - np.cos(a) * 1.35], 1), .40, 5, M["gold"]), 24))
    L.append(net(H.blob((0, -.95, 1.1), (.8, .5, .8), "rubis", sub=1), 0))
    return L


# ------------------------------------------------------------------ Tete
def tete(k):
    e = lambda x, y, z: tuple(E0 + (x, y, z))
    v, T = tete4(k, TEINT, dict(menton=(0, -.45, -.35), menton2=(-.15, -.3, -.2), angle=(-.10, 0, .1), pommette=(.25, -.25, .10), joue=(-.35, .25, 0), nez=(0, -.1, 0), bouche=(.12, 0, .22), front=(0, .1, .2)), 13000, 1.02,
                 iris=(.10, .16, .10), iris_g=(.10, .16, .10), sourcil=JAIS * 1.5, levres=(.400, .075, .070), poil=JAIS, barbe=.16, fronce=.30, fard=(.10, .030, .040), epais=1.0,
                 marques=[([(2.6, -7.02), (3.35, -6.72), (3.95, -5.95)], [.075, .085, .01], (.150, .030, .035), .95, True), ([(3.95, -5.0), (4.15, -5.4), (4.35, -5.0)], [.02, .12, .02], (.10, .012, .016), .0, False),
                          ([(-4.6, -3.7), (-4.6, -4.75), (-4.6, -5.8)], [.015, .40, .015], (.050, .010, .016), .95, False)])
    # Demi-masque de cuir laque : long nez busque, arcades en virgule, rides taillees
    x, y, z = v.X - E0[0], v.Y - E0[1], v.Z - E0[2]
    D = v.D
    reg = np.maximum(np.maximum(-(z + 2.6 + .30 * np.abs(x) ** 1.0 * .55 - .95 * np.exp(-(x / 2.4) ** 2)), z - 6.4 + .055 * x * x), y + 1.6 - .12 * np.abs(x))
    trou = v.full(mir(limb([e(1.95, -9, -.15), e(3.5, -9, .12), e(5.45, -7, .55)], [.62, 1.12, .34], None, ((0, 1, 0), 9.0))))
    w = v.new()
    w.D = smax(D - 1.0, B(v, reg), .3).astype(np.float32)
    w.add(limb([e(0, -8.0, 3.2), e(0, -9.8, 1.0)], [1.6, 2.1]), 1.2)                                       # racine du nez
    w.add(mir(limb([e(1.0, -8.9, 1.9), e(3.2, -8.3, 3.3), e(5.8, -6.1, 4.2), e(7.4, -3.4, 3.7)], [.8, .95, .80, .2])), .5)      # arcades
    w.add(mir(limb([e(2.2, -8.3, -1.9), e(4.6, -7.2, -2.3), e(6.4, -4.9, -1.6)], [.7, .85, .4])), .7)                       # pommettes
    for z0 in (5.0, 6.2):
        w.sub(limb([e(-3.4, -8.0, z0 - .5), e(0, -9.6, z0 + .2), e(3.4, -8.0, z0 - .5)], [.10, .24, .10]), .3)
    nz = Vol(e(-3.4, -26, -10), e(3.4, -7.2, 5), .17)                                       # le long nez busque, dans son propre volume
    nz.add(limb([e(0, -8.2, 2.2), e(0, -11.2, .9), e(0, -14.6, .1), e(0, -18.6, -2.0), e(0, -21.8, -5.0), e(0, -23.4, -8.2)], [2.15, 1.75, 1.70, 1.30, .85, .20], None, ((1, 0, 0), .80)), .3)
    nz.add(ell(e(0, -14.2, 1.0), (.85, 2.3, 1.0)), .9)                                     # sa bosse
    nz.add(mir(ell(e(1.35, -10.6, -.5), (.85, 1.6, 1.0))), .6)                               # ses ailes
    for i in range(4):                                                                    # plis sur le dos du nez
        yy, zz = -10.6 - i * 1.5, 1.2 - i * .28
        nz.sub(limb([e(-1.8, yy + .5, zz - 1.4), e(0, yy, zz + 1.75), e(1.8, yy + .5, zz - 1.4)], [.05, .22, .05]), .22)
    T.append(tag(tailler(nz.mesh(nz.D, M["laqr"], 2400), 1.3, .55, 17, 6), "head"))
    P_ = smax(smax(w.D, -trou, .12), -(D + .10), .05).astype(np.float32)
    P_ = np.maximum(P_, B(v, y + 1.2)).astype(np.float32)
    q = v.mesh(P_, M["laqr"], 7200)
    T.append(tag(tailler(q, 1.5, .55, 17, 5), "head"))
    bords = v.mesh(smax(bead(D - .95, smax(B(v, reg), -trou, .1), .22), B(v, y + 1.6), .1).astype(np.float32), M["gold"], 2600)
    T.append(tag(net(bords, 0), "head"))
    for s in (1, -1):                                                                     # rubans du masque
        T.append(tag(ruban([e(s * 7.6, -1.8, 2.6), e(s * 8.3, 2.0, 2.7), e(s * 7.0, 7.4, 2.5), e(s * 1.2, 10.6, 2.2)], .85, "ecar", None, (0, 0, 1), "head", 0, .25, .2, 14, dehors=tuple(E0 + (0, 2, 2))), "head"))
    for l, dx, sd in ((13, 2.4, 0), (10, -2.2, 1)):
        T.append(ruban([e(0, 10.8, 2.0), e(dx * .8, 13.0, .5), e(dx * 1.5, 13.2, -l * .5), e(dx * 1.9, 12.4 + sd, -l)], 1.15, "ecar", None, (1, 0, 0), "hair", .2, .25, .2, 16, [.5, 1, 1, 1.05], vrille=[0, .4, -.3, .5]))
    # Cheveux plaques, une meche blanche
    T.append(tag(tailler(crane_cheveux(v, JAIS * 1.2, 7.8, 1.9, -7.6, .55, .1, 6.5, gonfle=.35), 2.0, .8), "head"))
    cap = v.nu - .9
    r = np.random.default_rng(12)
    for rg, (y0, z0, l1, w_, nb) in enumerate(((-.98, .62, 1.1, 2.0, 9), (-.62, 1.0, 1.7, 2.3, 8), (-.05, 1.2, 2.0, 2.3, 7))):
        for i in range(nb):
            x0 = (-.84 + 1.68 * i / (nb - 1)) * (1 - .10 * rg)
            blanc = rg < 3 and abs(x0 - .42 + .06 * rg) < .13
            D_ = [(x0, y0 + .40 * x0 * x0, z0 - .32 * abs(x0) ** 1.5), (x0 * 1.0, y0 + .55, z0 + .34 - .28 * abs(x0)), (x0 * .88, y0 + 1.20, z0 - .02 - .25 * abs(x0)), (x0 * .62, y0 + 1.75, z0 - .85)]
            T.append(tag(meche4(sur_crane(v, cap, D_, -.15, l1 * r.uniform(.8, 1.2), n=8), w_ * r.uniform(.85, 1.15), BLANC * r.uniform(.85, 1.05) if blanc else JAIS * r.uniform(.9, 1.9), BLANC if blanc else JAIS * 3.4, 10, (.35, 1, 1.05, .8, .03), ep=.32, vrille=r.uniform(-.15, .15)), "head"))
    for s in (1, -1):
        for i in range(5):
            z0 = .36 - i * .19
            T.append(tag(meche4(sur_crane(v, cap, [(s * .95, -.44 + i * .28, z0 + .08), (s * .98, .15 + i * .22, z0 - .08), (s * .78, .78 + i * .1, z0 - .38), (s * .42, 1.0, z0 - .72)], -.2, 1.1), 1.55, JAIS * r.uniform(.9, 1.7), JAIS * 3.0, 8, (.4, 1, .95, .7, .03), ep=.35), "head"))
        T.append(tag(meche4([e(s * 7.2, -2.6, 1.6), e(s * 7.7, -3.2, -1.2), e(s * 7.4, -4.4, -3.6)], .75, JAIS * 1.3, JAIS * 3, 7, (.8, 1, .7, .02), dehors=(s, -.2, 0)), "head"))      # pattes en pointe
    for i, (x, l) in enumerate(((2.6, 5.2), (3.8, 4.0))):                                  # deux meches echappees sur le masque
        T.append(tag(meche4([e(x, -5.6, 8.8), e(x + 1.6, -9.0, 8.6), e(x + 2.9, -10.0, 5.4), e(x + 2.5, -9.8, 9.0 - l * 1.1)], .72, BLANC if i == 0 else JAIS * 1.6, None, 10, (.5, 1, .8, .5, .03), dehors=(.2, -1, .2)), "head"))
    a = np.linspace(0, TAU, 13)                                                          # un anneau a l'oreille
    T.append(tag(net(tube(np.array(e(8.0, 1.4, -3.9)) + np.stack([0 * a, np.cos(a) * 1.1, np.sin(a) * 1.1], 1), .24, 6, M["gold"]), 22), "head"))
    return v, T


def coudre(L, mat, periode, ou):
    """Raccorde le motif d'une etoffe fermee : nombre entier de motifs sur le tour, et la couture tourne du cote cache.
    ou(centre) -> direction ou ranger la couture (None : on n'y touche pas)."""
    nom = M[mat].name
    for o in L:
        me = o.data
        if "uvm" not in me.attributes or nom not in [m_.name for m_ in me.materials if m_]:
            continue
        U = np.empty(len(me.vertices) * 3, np.float32)
        me.attributes["uvm"].data.foreach_get("vector", U)
        U = U.reshape(-1, 3)
        P = getV(o)
        ok = np.abs(U).sum(1) > 1e-6                                                 # les tranches n'ont pas de repere : elles restent unies
        q = np.unique(np.round(U[ok, 0], 2))
        d = ou(P[ok].mean(0))
        if d is None or len(q) < 6:
            continue
        lu = float(q[-1] + (q[-1] - q[-2]))
        c0 = P[ok].mean(0)
        i = int(np.argmax([unit(P[ok & (np.abs(U[:, 0] - x) < .03)].mean(0) - c0) @ np.asarray(d, float) for x in q]))
        k = max(1, round(lu / periode)) * periode / lu
        x = (U[:, 0] - q[i]) % lu
        U[ok, 0] = (x * k + periode)[ok]
        me.attributes["uvm"].data.foreach_set("vector", U.ravel())


# ------------------------------------------------------------------ Le champion
def champion27():
    reset()
    rig("Manny")
    losanges()
    mats3(arl=((.500, .022, .020), dict(soie=1)), ecar=((.500, .022, .020), dict(soie=1)), nuit=((.034, .027, .040), dict(soie=1)), creme=((.640, .560, .440), dict(soie=1)), ruche=((.660, .600, .510), dict(soie=1, lo=.70, hi=1.25)), doubl=((.120, .016, .030), dict(soie=1)),
          laqr=((.420, .012, .012), dict(laque=1)), gant=((.044, .030, .036), dict(rough=.5, edge=1.8, scale=.07, ao=6, bump=.08, cavity=.9)), rubis=((1.0, .085, .050), dict(glow=1)))
    import armes
    armes.matieres()
    brode("arl", "los_noir", 30.0, (.026, .020, .032), None, .0, 1.0, .5)
    brode("arl", "los_creme", 30.0, (.640, .560, .440), None, .0, 1.0, .5)
    brode("arl", "los_fil", 30.0, (.330, .180, .060), None, .0, .8, .5)
    M["arl"].diffuse_color = (.62, .10, .09, 1)
    bd.PLANS.clear()
    bd.PLANS.update(arl=6.0, ecar=5.0, nuit=5.5, creme=5.0, doubl=5.5)
    o = []
    k = Chair(o, "homme", {"chest": .95, "clav": .98, "spine": .86, "upper": .97, "fore": .97, "mi": .97, "thigh": .97, "shin": .98})
    v, T = tete(k)
    log("tete")
    tv = k.vt
    D = (k.T + 2.2 * np.exp(-((tv.Z - 108.5) / 9.0) ** 2)).astype(np.float32)                  # taille d'acrobate, bien prise
    # --- Collerette : deux rangs de tuyaux, un peu affaissee a droite
    for i, (r0, r1, z0, n_, h_) in enumerate(((7.6, 20.5, 151.6, 15, 2.5), (7.4, 17.0, 153.4, 14, 2.2))):
        def f(u, w, r0=r0, r1=r1, z0=z0, n_=n_, h_=h_, i=i):
            a = TAU * u
            R = r0 + (r1 - r0) * w * (1 + .035 * np.sin(a * 3 + i))
            s_ = np.sin(a * n_ + i)
            z = z0 + h_ * w ** .8 * np.sign(s_) * np.abs(s_) ** .7 - 1.6 * w * w - 1.3 * w * np.sin(a) * -1 + 1.8 * w * np.cos(a) * -1 * .9
            return np.sin(a) * R, .4 - np.cos(a) * R * 1.0, z
        q = coque(grille(f, 6, 121)[:, :-1], "ruche", "ecar" if i == 0 else None, (0, 0, 140), .30, .55, .16, .12, 0, 120, 5, True, (0, 1, 0, 0) if i == 0 else (0, 0, 0, 0), True, angle=30)
        T.append(tag(q, "neck"))
    o.append(tag(col_montant(147.5, 154.0, 9.6, 8.0, "nuit", "gold", 1.0, 0, h=None), "neck"))
    # --- Pourpoint a losanges, ferme par quatre gros boutons
    hh = lambda a: 149.0 - 5.0 * np.exp(-((np.abs(a) - 1.55) / .42) ** 2)
    corsage(k, D, hh, lambda a: 97.0 - 5.5 * np.exp(-(a / .30) ** 2), "arl", "gold", 1.0, .75, .8, .5, None, .6, "auto", 84, 22, lisse=1.1)
    n, m = 18, 9                                                                      # patte de boutonnage noire, de travers
    w, u = np.linspace(0, 1, n)[:, None], np.linspace(-1, 1, m)[None]
    G = enroule(tv, D, (0, -1, 70), (0, -1, 170), .10 - .16 * w + u * (.20 - .03 * w), (148 - 54.0 * w - 70) / 100, 2.3, 34, 1.0)
    o.append(tag(coque(G, "nuit", "gold", (0, -1, 122), .5, .5, .2, .14, -.3, 8, 22, False, (1, 1, 1, 1), angle=24), "auto"))
    for i, z in enumerate((141.5, 131.5, 121.0, 110.5)):
        p = tv.onto(D, [(.9 - 2.0 * (148 - z) / 54, 0, z)], (0, -1, 0), 3.4)[0]
        o.append(tag(net(H.blob(tuple(p), (2.1, 1.3, 2.1), "creme", sub=2), 20), "chest" if z > 125 else "belly"))
        o.append(tag(net(H.blob(tuple(p + (0, -1.25, 0)), (.7, .45, .7), "ecar", sub=1), 0), "chest" if z > 125 else "belly"))
    G = enroule(tv, D, (0, -1, 70), (0, -1, 170), PI + np.linspace(-1, 1, 7)[None] * (.115 - .02 * w), (147.5 - 49.5 * w - 70) / 100, 2.3, 34, 1.0)       # patte de laçage dans le dos
    o.append(tag(coque(G, "nuit", "gold", (0, -1, 122), .5, .5, .2, .14, -.3, 6, 22, False, (1, 1, 1, 1), angle=24), "auto"))
    for i in range(6):
        z = 141.5 - 7.2 * i
        q = [tv.onto(D, [(s * 1.25, 0, z + 1.6 * s_)], (0, 1, 0), 3.2)[0] for s, s_ in ((-1, 1), (1, -1), (1, 1), (-1, -1))]
        o += [tag(net(tube([q[a], (q[a] + q[b]) / 2 + (0, .35, 0), q[b]], [.26, .30, .26], 5, M["creme"]), 24), "chest" if z > 125 else "belly") for a, b in ((0, 1), (2, 3))]
    # --- Basques en pointes, un grelot au bout de chacune ; une seule longue queue, derriere a gauche
    for rg, (N, L0, r0, dph) in enumerate(((8, 22, 15.6, .0), (8, 17, 16.6, .39))):
        for i in range(N):
            th = dph + i * TAU / N
            L_ = L0 * (1 + .16 * math.sin(i * 2.7 + rg))
            mt = ("ecar", "nuit", "creme", "ecar", "nuit", "ecar", "creme", "nuit")[(i + 3 * rg) % 8]

            def f(u, w, th=th, L_=L_, r0=r0):
                x = u * 2 - 1
                a = th + x * .46 * (1 - w ** 2.4 * .97)
                R = r0 + 5.5 * w ** .9 - .8 * x * x + .7 * np.sin(x * 3 + i) * w
                return np.sin(a) * R, -1.4 - np.cos(a) * R * .84, 99.5 - L_ * w
            o.append(pan(f, mt, "gold", 12, 11, .4, .5, (0, -1.4, 95), "skirt", .25, (0, 1, 1, 1), "doubl", None, 8, 9))
            p = np.array([float(q) for q in f(np.array(.5), np.array(1.0))])
            o += [tag(q, "skirt", .25) for q in grelot(p + (0, 0, -1.4), 1.45)]
    ch = dechire(8, 4, (.2, 2.2), 1)

    def queue(u, w):
        x = u * 2 - 1
        a = 2.45 + x * .52 * (1 - .82 * w ** 1.6)
        R = 17.6 + 12.5 * w ** 1.1 + 1.6 * np.sin(x * 5 + 1) * w
        return np.sin(a) * R, -1.4 - np.cos(a) * R * .90, 99 - (64 + ch(u) * .5) * w
    o.append(pan(queue, "ecar", "gold", 24, 17, .5, .8, (0, -1.4, 80), "skirt", .5, (0, 1, 1, 1), "nuit", (.6, .3), 14, 20))
    # --- Manches : ballon a creves a gauche, losanges ajustes a droite
    k.membre(fourreau(k.b, k.a, (.30, 1.0), ([.30, .38, .55, .78, .94, 1.0], [6.0, 7.8, 10.2, 10.6, 8.6, 6.2]), "creme", None, 7, .9, 20, 56, seed=5, nv=18), "auto", "l")
    d_, f_, l_ = repere(k.b, k.a)
    for i in range(9):                                                                # bandes ecarlates et noires par-dessus le ballon
        a = i * TAU / 9

        def f(u, w, a=a):
            t = .30 + .69 * w
            th = a + (u * 2 - 1) * .24
            R = np.interp(t, [.30, .38, .55, .78, .94, 1.0], [6.3, 8.5, 11.5, 11.9, 9.6, 6.6])
            P = k.b + (k.a - k.b) * t[..., None] + (f_ * np.cos(th)[..., None] + l_ * np.sin(th)[..., None]) * R[..., None]
            return P[..., 0], P[..., 1], P[..., 2]
        k.membre(coque(grille(f, 12, 6), "ecar" if i % 3 else "nuit", None, tuple((k.a + k.b) / 2), .45, .4, .2, .12, -.1, 4, 11, False, (0, 0, 0, 0), angle=26), "auto", "l")
    k.membre(fourreau(k.b, k.a, (.22, .36), ([.22, .29, .36], [6.0, 6.6, 6.3]), "nuit", "gold", 0, 0, 6, 34, .5, .4, (1, 1), nv=4), "auto", "l")
    k.membre(fourreau(k.c + (k.b - k.c) * .20, k.a, (0, .99), ([0, .14, .36, .52, .75, .90, 1], [4.7, 5.6, 6.2, 6.4, 7.0, 7.6, 6.6]), "arl", None, 5, .35, 30, 46, fronce=((.36, .10, 34, .5),), seed=3, nv=28), "auto", "r")
    S = k.a + A3(-.5, 0, 2.5)                                                          # aileron d'epaule a droite : trois languettes
    for i, (a0, mt) in enumerate(((-.85, "nuit"), (0, "ecar"), (.85, "creme"))):
        def f(u, w, a0=a0):
            x = u * 2 - 1
            a = a0 + x * .46 * (1 - .9 * w ** 2.6)
            t = w * 13.5
            P = S + A3(.72, 0, -.70) * t[..., None] + (A3(.70, 0, .72) * np.cos(a)[..., None] + A3(0, 1, 0) * np.sin(a)[..., None]) * (8.6 + 1.0 * np.sin(w * PI))[..., None] - A3(.70, 0, .72) * 1.0
            return P[..., 0], P[..., 1], P[..., 2]
        k.membre(coque(grille(f, 10, 9), mt, "gold", tuple(S - (0, 0, 6)), .5, .5, .22, .14, -.3, 8, 8, False, (0, 1, 1, 1), angle=22), "pad_l", "r")
        p = np.array([float(q) for q in f(np.array(.5), np.array(1.0))])
        for q in grelot(p + A3(.9, 0, -1.0), 1.3):
            k.membre(q, "pad_l", "r")
    # --- Avant-bras gauche : manche noire lacee de creme ; gants
    k.membre(fourreau(k.c + (k.b - k.c) * .20, k.b + (k.a - k.b) * .30, (0, 1), ([0, .2, .55, .8, 1], [4.6, 5.3, 6.1, 6.2, 6.0]), "nuit", None, 4, .3, 22, 40, fronce=((.72, .10, 40, .5),), seed=8, nv=18), "auto", "l")
    for t0 in (.36, .50, .64, .78):
        G = enroule(k.vb, k.A, k.c, k.b, np.linspace(-PI, PI, 24, endpoint=False)[None], t0 + np.linspace(.024, -.024, 3)[:, None] + .035 * np.sin(np.linspace(-PI, PI, 24, endpoint=False))[None], 1.3, 16, 1, True)
        k.membre(coque(G, "ecar", None, tuple((k.b + k.c) / 2), .4, .3, .1, .1, -.1, 24, 2, True, (0, 0, 0, 0), angle=26), "lowerarm_l", "l")
    q = k.peau(MAIN, lambda p: p[:, 0] < 0, "gant", nom="gant")                              # les deux mains sont fermees sur une dague
    setV(q, getV(q) + getN(q) * .18)
    apply_mod(q, "DECIMATE", ratio=.34)
    g_ = mirror(q)
    g_.data.materials.clear()
    g_.data.materials.append(M["creme"])
    o += [tag(net(q, 26), "hand_r"), tag(net(g_, 26), "hand_l")]
    for cote, mt, tr in (("l", "creme", "ecar"), ("r", "gant", "gold")):                       # crispins evases
        a_, b_ = k.c + (k.b - k.c) * .04, k.c + (k.b - k.c) * .40
        k.membre(fourreau(b_, a_, (0, 1), ([0, .08, .55, 1], [8.0, 7.7, 5.9, 4.3]), mt, tr, 0, 0, 12, 34, .5, .6, (1, 0), dos=True, nv=9), "lowerarm_l", cote)
        k.membre(fourreau(a_ - (b_ - a_) * .06, a_ + (b_ - a_) * .10, (0, 1), ([0, .5, 1], [4.3, 4.9, 4.6]), tr, None, 0, 0, 5, 26, .4, .3, (0, 0), nv=3), "lowerarm_l", cote)
    # --- Baudrier de dagues, ceinture, balles de jonglage
    o.append(bague(tv, D, 124.5, 1.9, 13.5, .62, "cuir", "gold", 3.2, .6, t="chest", bord=.35))
    pt = lambda th, e: enroule(tv, D, (0, -1.2, 70), (0, -1.2, 160), np.array([[th]]), np.array([[(124.5 + 13.5 * math.sin(th + .62) - 70) / 90]]), e, 30, 0)[0, 0]
    for th in (-1.02, -.68, -.34, .34, .66):
        p, t_ = pt(th, 4.6), unit(pt(th + .1, 4.6) - pt(th - .1, 4.6))
        n_ = unit((p - (0, -1.2, p[2])) * (1, 1, 0))
        z_ = unit(np.cross(n_, t_) * -1)
        z_ = z_ if z_[2] > 0 else -z_
        o += [tag(q, "chest") for q in oriente(petite(12.5, "ecar" if th > 0 else "nuit"), p + z_ * 1.5, z_, n_)]
    o.append(bague(tv, D, 99.0, 2.5, .6, .8, "cuir", "gold", 3.0, .8, t="pelvis", bord=.45))
    p = tv.onto(D, [(0, 0, 99.0)], (0, -1, 0), 4.3)[0]
    o += [tag(x, "pelvis") for x in boucle4(p, (0, -1, 0), (1, 0, 0), 3.0, 3.6, "gold", .5)] + [tag(net(x, 14), "pelvis") for x in cabochon(tuple(p), 1.6, 2.0, "rubis", None, (0, -1, 0), .8, 4)]
    for th in (.62, .98, 1.34, -.70, -1.10):                                             # dagues pendues a la ceinture
        n_ = A3(math.sin(th), -math.cos(th), 0)
        p = enroule(tv, D, (0, -1, 80), (0, -1, 120), np.array([[th]]), np.array([[.46]]), 5.4, 40, 0)[0, 0]
        o += [tag(q, "pelvis") for q in oriente(petite(16.0, "ecar"), p + (0, 0, -1.0), unit(A3(0, 0, 1) - n_ * .22 + A3(-n_[1], n_[0], 0) * .20), n_)]
    for i, (x, y, z, mt) in enumerate(((-17.4, -4.6, 84.5, "ecar"), (-19.2, .2, 83.0, "creme"), (-17.8, -1.8, 79.0, "nuit"))):       # trois balles dans un filet
        q = H.blob((x, y, z), (2.9, 2.9, 2.9), mt, sub=3)
        o.append(tag(net(q, 0), "pelvis", .1))
        for a in (0, PI / 3, 2 * PI / 3):
            t_ = np.linspace(0, TAU, 13)
            o.append(tag(net(tube(A3(x, y, z) + np.stack([np.cos(t_) * math.cos(a), np.cos(t_) * math.sin(a), np.sin(t_)], 1) * 2.98, .17, 4, M["corde"]), 0), "pelvis", .1))
    for x, y, z in ((-17.4, -4.6, 87), (-19.2, .2, 85.8)):
        o.append(tag(net(tube([(x, y, z), (x * .94, y * .8 - .5, z + 5), (-15.2, -1.6, 97.5)], .30, 5, M["corde"]), 0), "pelvis", .05))
    # --- Jambes : droite a losanges, gauche noire a galon ; bas rayes, chaussons a rubans
    pr = ([0, .06, .16, .34, .62, 1], [5.5, 6.0, 6.8, 8.0, 9.3, 9.8])
    k.membre(fourreau(k.g + (0, 0, -6), k.h + (.4, 0, 0), (0, 1), pr, "arl", None, 4, .3, 28, 52, fronce=((.12, .06, 46, .6), (.86, .10, 34, .5)), seed=3, nv=26), "auto", "r")
    k.membre(fourreau(k.g + (0, 0, -6), k.h + (.4, 0, 0), (0, 1), pr, "nuit", None, 5, .5, 28, 52, fronce=((.12, .06, 46, .8), (.84, .10, 34, .6)), seed=4, nv=26), "auto", "l")
    a_, b_ = k.g + (0, 0, -6), k.h + (.4, 0, 0)
    t_ = np.linspace(.03, .93, 18)
    G = np.array([[a_ + (b_ - a_) * t + A3(math.cos(h), math.sin(h), 0) * (np.interp(t, *pr) + .75) for h in np.linspace(-.22, .14, 5)] for t in t_])
    o.append(tag(coque(G, "ecar", "gold", tuple((a_ + b_) / 2), .4, .35, .14, .1, -.1, 4, 18, False, (0, 0, 1, 1), angle=26), "auto"))
    for cote, mt in (("l", "ecar"), ("r", "nuit")):                                        # jarretieres nouees
        k.membre(fourreau(k.g + (0, 0, -7), k.g + (0, 0, -3), (0, 1), ([0, .5, 1], [6.3, 6.9, 6.7]), mt, "gold", 0, 0, 5, 34, .5, .4, (1, 1), nv=4), "calf_l", cote)
    for dx, l in ((1, 11), (-.4, 14)):
        o.append(ruban([(20.2, -4.0, 45.5), (22.5, -5.6, 43), (22.4 + dx, -6.2, 45 - l * .6), (21.8 + dx * 2, -5.8, 45 - l)], 1.5, "ecar", None, (.3, 1, 0), "calf_l", 0, .3, .25, 14, [.5, 1, 1, 1.05], vrille=[0, .3, -.3, .2]))
    B_ = np.linspace(.30, .84, 9)
    for i, (t0, t1) in enumerate(zip(B_[:-1], B_[1:])):
        R_ = [float(np.interp(t, [.28, .5, .70, .86], [4.9, 6.4, 6.9, 6.2])) + (.18 if i % 2 else 0) for t in (t0, t1)]
        k.membre(fourreau(k.p, k.g, (t0 - .006, t1 + .006), ([t0, t1], R_), "creme" if i % 2 else "ecar", None, 0, 0, 6, 36, .4, .3, (0, 0), seed=i, nv=4), "calf_l", "r")
    k.membre(fourreau(k.p, k.g, (.26, .86), ([.26, .5, .70, .86], [4.8, 6.4, 6.9, 6.3]), "creme", None, 4, .25, 20, 40, seed=6, nv=16), "calf_l", "l")
    for i in range(4):                                                                 # losanges noirs cousus sur le bas gauche
        t0 = .38 + i * .115
        c = k.p + (k.g - k.p) * t0
        n_ = unit(A3(.45, -.90, 0))
        s_ = A3(-n_[1], n_[0], 0)
        R0 = float(np.interp(t0, [.26, .5, .70, .86], [4.8, 6.4, 6.9, 6.3])) + .95
        V = [c + n_ * (R0 - (.5 if abs(x) > .5 else 0)) + s_ * x * 1.8 + A3(0, 0, z) for x, z in ((0, -2.5), (1, 0), (0, 2.5), (-1, 0))]
        q = mesh("piece", V + [p - n_ * 1.2 for p in V], [(0, 1, 2, 3)] + [(a, 4 + a, 4 + (a + 1) % 4, (a + 1) % 4) for a in range(4)], M["nuit"])
        bpy_normales(q)
        if np.array(q.data.polygons[0].normal) @ n_ < 0:
            q.data.flip_normals()
        o.append(tag(net(q, 10), "calf_l"))
    F = chausse(k, "ecar", "sombre", 11.5, pointe_=1.08)
    vj = k.vj
    k.membre(tailler(plaque(vj, F, .35, .95, np.maximum(np.maximum(vj.Y + 12.0 + .5 * vj.Z, vj.Z - 6.5), 1.2 - vj.Z), "nuit", 1300, .3), 2.4, .5), "foot_l")      # bout renforce
    for i, (z0, z1, ph) in enumerate(((11, 16, 0), (16, 21.5, PI), (21.5, 26, 0))):        # rubans croises sur la cheville
        TH = np.linspace(-PI, PI, 30, endpoint=False)[None]
        for s in (1, -1):
            Z = (z0 + z1) / 2 + s * (z1 - z0) * .62 * np.cos(TH + ph) + np.linspace(.75, -.75, 3)[:, None]
            G = enroule(vj, F, k.p, k.g, TH, (Z - k.p[2]) / (k.g[2] - k.p[2]), .95 + .25 * (s > 0), 16, 1.0, True)
            k.membre(coque(G, "nuit", None, tuple(k.p + (0, 0, z0)), .35, .3, .1, .1, -.1, 30, 2, True, (0, 0, 0, 0), angle=26), "calf_l")
    for cote in (1, -1):
        p = A3(k.e[0] + .3, -21.3, 4.6) * (cote, 1, 1)
        o += [tag(q, "foot_l" if cote > 0 else "foot_r") for q in grelot(p, 1.3)]
    # --- Les dagues
    q = [to_hand(x, -1) for x in dague()]
    o += q
    for x in q:
        o.append(tag(mirror(x), "hand_l"))
    coudre(o, "arl", 30.0, lambda c: (1, .25, 0) if c[2] < 92 else ((0, 1, 0) if abs(c[0]) < 8 else (.35, .1, -1)))      # cuisse : dedans ; buste : dos ; manche : dessous
    log("corps")
    return o, T


if __name__ == "__main__":
    principal(globals())
