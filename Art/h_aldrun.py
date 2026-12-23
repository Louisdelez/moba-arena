"""Aldrun, la Fauconniere : femme de Skarn, quarante-cinq ans, gant de cuir et coiffe a cornes de renne (voir CHAMPIONS.md, numero 17).
Le faucon est un autre modele ; son perchoir, c'est le gant gauche.

Lancer : blender -b --factory-startup -P Art/h_aldrun.py -- croquis17 | champion17 | arme17
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from heros4 import *
import armes
from armes import tranche, miroir, filet_, bagues, poignee, ruban_, acier_, braise_

brancher(sys.modules[__name__])
_coque = bd._coque

TEINT = (.560, .365, .285)
BLOND, CENDRE = A3(.300, .205, .105), A3(.520, .455, .360)
OS, OSC = A3(.330, .270, .190), A3(.600, .530, .410)
POIL, POILC = A3(.215, .190, .165), A3(.600, .560, .490)
ROUGE, AURORE = (.430, .035, .030), (.10, .85, .55)


# ------------------------------------------------------------------ Dessins
def runes(res=1024, n=6, seed=5):
    """Bande brodee : signes anguleux inventes entre deux rangs de losanges et de points. Une hauteur = une repetition."""
    y, x = np.meshgrid((np.arange(res) + .5) / res * n, (np.arange(res) + .5) / res * n, indexing="ij")
    D = np.full((res, res), 9., np.float32)

    def seg(a, b, w):
        nonlocal D
        a, b = np.asarray(a, float), np.asarray(b, float)
        for dx in (-n, 0, n):
            d = b - a
            t = np.clip(((x - a[0] - dx) * d[0] + (y - a[1]) * d[1]) / (d @ d + 1e-9), 0, 1)
            D = np.minimum(D, np.hypot(x - a[0] - dx - t * d[0], y - a[1] - t * d[1]) - w)
    G = [[((0, -1), (0, 1)), ((0, .95), (.5, .45)), ((0, .35), (.5, -.15))], [((-.4, -1), (-.4, 1)), ((.4, -1), (.4, 1)), ((-.4, .35), (.4, -.35))], [((0, -1), (0, 1)), ((0, 0), (.5, .75)), ((0, 0), (-.5, .75))], [((-.4, -1), (0, 1)), ((.4, -1), (0, 1)), ((-.2, -.05), (.2, -.05))],
         [((0, -1), (0, 1)), ((-.45, .5), (0, 1)), ((.45, .5), (0, 1)), ((-.35, -.4), (.35, -.4))], [((-.4, 1), (.4, 0)), ((.4, 0), (-.4, -1))]]
    for i in range(n):
        for a, b in G[i % len(G)]:
            seg((i + .5 + a[0] * .72, n / 2 + a[1] * 1.05), (i + .5 + b[0] * .72, n / 2 + b[1] * 1.05), .070)
    for y0 in (n / 2 - 1.75, n / 2 + 1.75):                                      # chaine de losanges
        for i in range(n * 2):
            c = (i * .5 + .25)
            for dx in (-n, 0, n):
                D = np.minimum(D, np.abs(np.abs(x - c - dx) + np.abs(y - y0) - .19) - .045)
    for y0 in (n / 2 - 2.30, n / 2 + 2.30, n / 2 - 1.38, n / 2 + 1.38):
        D = np.minimum(D, np.abs(y - y0) - .055)
    A = np.clip(.5 - D * res / n / 1.6, 0, 1).astype(np.float32)
    img = bpy.data.images.new("runes", res, res, alpha=False, float_buffer=True)
    img.colorspace_settings.name = "Non-Color"
    img.pixels.foreach_set(np.repeat(A[..., None], 4, 2).ravel())
    img.update()
    return img


# ------------------------------------------------------------------ Outils
def tresse(P, r, c, bout, n=16, t="hair", faces=(1, -1), plat=.72, seed=1, axe=(0, -1, 0)):
    """Natte : brins qui passent l'un sur l'autre en chevrons (d'apres l'outil de h_hilda)."""
    g = np.random.default_rng(seed)
    A = spline(np.asarray(P, float), 90)
    T = unit(np.gradient(A, axis=0))
    R = np.interp(np.linspace(0, 1, 90), np.linspace(0, 1, len(np.atleast_1d(r))), np.atleast_1d(r))
    O = unit(np.asarray(axe, float) - T * (T @ np.asarray(axe, float))[:, None])
    S = np.cross(T, O)
    c, bout = np.asarray(c, float), np.asarray(bout, float)
    core = tube(A[::4], R[::4] * .72, 8, M["crin"])
    set_col(core, "peint", np.tile((*c * .30, 0), (len(core.data.vertices), 1)).astype(np.float32))
    out = [tag(net(core, 30), t)]

    def p(q, x, y):
        k = int(np.clip(q, 0, 1) * 89)
        return A[k] + S[k] * x * R[k] + O[k] * y * R[k]
    dt = 1.0 / (n + 1.4)
    for face in faces:
        for i in range(n):
            s = 1 if i % 2 else -1
            q = i * dt
            X = [p(q - .3 * dt, s * .20, face * .40 * plat), p(q + .35 * dt, s * .92, face * .62 * plat), p(q + 1.15 * dt, s * .74, face * 1.02 * plat), p(q + 1.9 * dt, s * .02, face * plat), p(q + 2.4 * dt, -s * .34, face * .55 * plat)]
            k = i / max(1, n - 1)
            cc = (c + (bout - c) * k ** 1.3) * g.uniform(.82, 1.22)
            out.append(tag(meche4(X, float(np.interp(q, np.linspace(0, 1, 90), R)) * .62, cc, cc * 1.25, 8, (.35, .95, 1.05, .9, .25), dehors=p(q + dt, 0, face) - p(q + dt, 0, 0), ep=.60), t))
    return out


def corne(P, r0, r1, seg=9, n=18, seed=1):
    """Un merrain ou un andouiller : os clair, plus sombre a la base, facettes."""
    A = spline(np.asarray(P, float), n)
    t = np.linspace(0, 1, n)
    o = tube(A, np.interp(t, [0, .06, .5, 1], [r0 * 1.35, r0, r0 + (r1 - r0) * .45, r1]), seg, M["crin"])
    V = getV(o)
    k = np.array([np.argmin(np.linalg.norm(A - v, axis=1)) for v in V]) / (n - 1)
    g = np.random.default_rng(seed)
    col = OS * .62 + (OSC - OS * .62) * (k ** .7)[:, None]
    col = col * (1 + .16 * np.sin(k * 37 + V[:, 0] * 3 + seed))[:, None] * g.uniform(.92, 1.08, (len(V), 1))
    set_col(o, "peint", np.concatenate([np.clip(col, 0, 1), 0 * k[:, None]], 1).astype(np.float32))
    return net(o, 26)


def grelot(p, r=1.4, mat="bronze", d=(0, 0, 1)):
    """Grelot fendu, sa petite anse."""
    p = np.asarray(p, float)
    o = net(place(lathe([(0, -1.0 * r), (.5 * r, -.9 * r), (.95 * r, -.35 * r), (1.0 * r, -.05 * r), (1.12 * r, .02 * r), (1.0 * r, .12 * r), (.80 * r, .62 * r), (.34 * r, .98 * r), (0, 1.0 * r)], 10, M[mat], "grelot"), tuple(p), (0, 0, 0)), 22)
    L = [o, net(tube([p + (0, 0, .9 * r), p + (0, 0, 1.55 * r)], [.30 * r, .22 * r], 6, M[mat]), 24)]
    for a in (0, PI / 2):
        L.append(net(tube([p + A3(math.cos(a) * q * r * .92, math.sin(a) * q * r * .92, (-.42 - .52 * (1 - q * q)) * r) for q in (-1, -.5, 0, .5, 1)], [.05 * r, .14 * r, .16 * r, .14 * r, .05 * r], 4, M["sombre"]), 0))
    return L


def plume_(c, d, haut, L, w, c0, c1, n=8, seed=0):
    """Plume de faucon, barree de brun."""
    c, d, h = np.asarray(c, float), unit(d), np.asarray(haut, float)
    h = unit(h - d * (h @ d))
    s = np.cross(d, h)
    t = np.linspace(0, 1, n)
    W = np.interp(t, [0, .15, .35, .8, .93, 1], [.10, .30, .95, 1.0, .7, .04]) * w
    P = c + d * (L * t)[:, None] + h * (L * .10 * t ** 2)[:, None]
    V = np.stack([P - s * W[:, None] - h * (.15 * W)[:, None], P + h * .16, P + s * W[:, None] - h * (.15 * W)[:, None], P - h * .10], 1).reshape(-1, 3)
    F = [(i * 4 + q, i * 4 + (q + 1) % 4, (i + 1) * 4 + (q + 1) % 4, (i + 1) * 4 + q) for i in range(n - 1) for q in range(4)] + [(3, 2, 1, 0)]
    o = mesh("plume", V, F, M["crin"])
    bpy_normales(o)
    k = ((np.arange(n) % 2) * np.linspace(.4, 1, n))[:, None]
    col = np.asarray(c0, float) + (np.asarray(c1, float) - np.asarray(c0, float)) * k
    set_col(o, "peint", np.concatenate([np.repeat(col, 4, 0), np.zeros((n * 4, 1))], 1).astype(np.float32))
    return net(o, 14)


# ------------------------------------------------------------------ L'arme
def baton():
    """Baton court de la fauconniere : bois flotte, arceau de corne ou bat un eclat d'aurore, grelots et rubans."""
    armes.matieres()
    braise_("aurore_l", (.10, 1.0, .62))
    braise_("aurore_v", (.55, 1.0, .85))
    L = []
    B_ = [(0, 0, -44), (.5, .3, -28), (-.2, .1, -10), (0, 0, 8), (.3, -.5, 24), (0, 0, 38)]
    g = np.random.default_rng(3)
    A = spline(np.array(B_, float), 40)
    o = tube(A, np.interp(np.linspace(0, 1, 40), [0, .05, .45, .6, .9, 1], [1.2, 1.55, 1.35, 1.40, 1.75, 1.6]) * g.uniform(.93, 1.08, 40), 9, M["bois"])
    L.append(net(o, 22))
    for k in range(2):                                                           # racine qui s'enroule
        a = np.linspace(0, TAU * 1.7, 30) + k * PI
        z = np.linspace(14, 37, 30)
        c = np.stack([np.interp(z, A[:, 2], A[:, i]) for i in range(2)], 1)
        L.append(net(tube(np.c_[c[:, 0] + np.cos(a) * 1.75, c[:, 1] + np.sin(a) * 1.75, z], np.interp(np.linspace(0, 1, 30), [0, .2, .8, 1], [.10, .62, .70, .30]), 6, M["bois"]), 26))
    poignee(L, -9.0, 9.0, 1.55, "cuir", "laine_r", 1.6, .9)
    bagues(L, [(9.0, 1.2, 2.2), (-10.2, 1.2, 2.2), (12.2, .7, 2.0), (-42, 2.2, 2.0), (37.0, 1.8, 2.6)], "bronze")
    L.append(net(pointe([(0, 0, -43), (0, 0, -47), (0, 0, -51)], 1.75, .05, "bronze", 8, 8, None, [1, .7, .03]), 24))
    # Arceau : deux ramures qui se referment
    c = A3(0, 0, 55)
    for s in (1, -1):
        P = [(0, s * .8, 37), (0, s * 7.5, 40.5), (0, s * 13.2, 48), (0, s * 13.6, 58), (0, s * 9.2, 66.5), (0, s * 3.4, 71 if s > 0 else 69.4)]
        L.append(corne(P, 1.75, .35, 9, 26, 3 + s))
        for (y, z), (dy, dz), l, r in (((11.6, 45.2), (1, .10), 6.5, .95), ((14.0, 54.0), (1, .55), 8.0, 1.0), ((11.8, 63.2), (.80, 1), 7.5, .9), ((6.5, 68.8), (.25, 1), 5.5, .75)):
            d = unit(A3(.10 * s, s * dy, dz))
            L.append(corne([(0, s * (y - .9), z), A3(0, s * y, z) + d * l * .5 + (0, 0, -.3), A3(0, s * y, z) + d * l + (0, 0, l * .22)], r, .05, 7, 9, int(z)))
        L += [net(q, 24) for q in bagues_tore((0, s * 8.4, 41.2), (0, s, .55), 2.0, "laine_r")]
    # L'eclat d'aurore, tenu par trois fils
    L += eclat_aurore(c)
    for p in ((0, 12.2, 51.5), (0, -12.2, 51.5), (0, 4.2, 69.2)):
        L.append(net(tube([np.array(p), (np.array(p) + c) / 2 + (0, 0, -.5), c + unit(np.array(p) - c) * 4.0], .16, 4, M["bronze"]), 0))
    # Grelots sous l'arceau, rubans et plumes
    for s, y, z, l in ((1, 7.6, 39.4, 4.0), (1, 11.6, 43.8, 6.5), (-1, 7.6, 39.4, 5.6), (-1, 11.6, 43.8, 4.0), (1, 14.8, 45.0, 3.4)):
        p = A3(0, s * y, z)
        L.append(net(tube([p, p + (0, 0, -l)], .16, 4, M["cuir"]), 0))
        L += grelot(p + (0, 0, -l - 1.9), 1.35)
    for i, (y, l, m_, d) in enumerate(((1.4, 34, "laine_r", (.35, .60, -.7)), (-1.4, 27, "ruban_v", (-.30, -.75, -.6)), (.6, 22, "ruban_v", (-.45, .35, -.8)), (-1.0, 38, "laine_r", (.20, -.45, -.85)))):
        ruban_(L, (0, y, 36.0), l, 1.55, m_, None, i * 1.7, d)
    for i, (y, a) in enumerate(((1.6, .25), (1.2, .55), (-1.5, -.35))):
        L.append(plume_((0, y, 35), (.15, math.sin(a), -math.cos(a)), (1, 0, 0), 15 - i * 2, 1.7, (.62, .57, .49), (.19, .12, .075), 11, i))
    return L


def bagues_tore(c, ax, r, mat):
    c, ax = np.asarray(c, float), unit(ax)
    f = unit(np.cross((1, 0, 0), ax))
    g = np.cross(ax, f)
    return [tube([c + ax * h + (f * math.cos(a) + g * math.sin(a)) * r for a in np.linspace(0, TAU, 13)], .55, 5, M[mat]) for h in (-.8, 0, .8)]


def eclat_aurore(c, k=1.0):
    """Cristal d'aurore : un fuseau taille, un coeur plus clair, deux eclats en orbite."""
    c = np.asarray(c, float)
    L = []
    for q, R, h0, h1, m_, seg in ((c, 3.7, 7.4, 6.6, "aurore_l", 6), (c + (.0, 6.0, -4.5), 1.1, 2.5, 2.1, "aurore_v", 5), (c + (.2, -5.6, 5.2), 1.0, 2.4, 2.0, "aurore_v", 5)):
        L.append(net(tube([q + (0, 0, -h1 * k), q + (0, 0, -h1 * .30 * k), q + (0, 0, h0 * .22 * k), q + (0, 0, h0 * k)], [.05, R * .92 * k, R * k, .05], seg, M[m_]), 8))
    for s in (1, -1):
        L += tranche([c + (s * 2.9 * k, 0, -4.4 * k), c + (s * 3.5 * k, 0, 0), c + (s * 2.6 * k, 0, 4.8 * k)], [(0, 0), (.5, 1.1 * k), (1, 0)], [(0, 0), (.5, 1.1 * k), (1, 0)], [(0, .3), (1, .1)], [(-1, .1, "aurore_v"), (0, 1, "aurore_v"), (1, .1, None)], 8, angle=12)
    return L


# ------------------------------------------------------------------ La tete
def tete_aldrun(k):
    """Quarante-cinq ans, le vent sur la peau, une vieille balafre ; nattes blond cendre, coiffe de laine et de poil, cornes de renne."""
    e = lambda x, y, z: tuple(E0 + (x, y, z))
    ride, cic, peint = (.250, .115, .090), (.800, .585, .500), (.050, .420, .310)

    def rides(Y):                                                                # paupiere un peu lasse, sillon, joue creusee
        x, z = np.abs(Y[:, 0]), Y[:, 2]
        d = -.16 * np.exp(-((x - 3.4) / .9) ** 2 - ((z + 4.0) / 1.8) ** 2) - .10 * np.exp(-((x - 3.2) / 1.3) ** 2 - ((z + 1.7) / .5) ** 2)
        return Y - np.stack([0 * x, d * (Y[:, 1] < 0), 0 * x], 1)
    v, T = tete4(k, TEINT, dict(menton=(0, -.10, .20), menton2=(-.25, .10, .15), angle=(-.40, .05, .15), arcade=(0, -.10, -.24), racine=(0, .10, 0), nez=(0, .05, .20), base_nez=(0, .05, .15), aile=(.02, .05, .15), pommette=(.40, -.45, .10), joue=(-.30, .35, .05), bouche=(-.02, 0, .25), levre=(0, -.02, .25), front=(0, -.10, 0), coin_ext=(.25, 0, -.09)), 14000, 1.03, retouche=rides,
                 iris=(.075, .43, .31), sourcil=(.200, .135, .080), levres=(.340, .140, .120), fronce=.42, epais=.95, cils=True, taches=16,
                 marques=[([(2.0, 3.4), (3.0, 1.9)], [0.051, 0.170], cic, .95, False), ([(3.55, -1.0), (4.05, -3.0), (3.35, -5.2), (3.75, -7.4)], [0.10, 0.36, 0.30, 0.04], cic, 1.0, False), ([(3.86, -1.3), (4.40, -3.0), (3.68, -5.2), (3.98, -7.2)], [0.02, 0.12, 0.12, 0.02], ride, .95, False), ([(3.3, -2.7), (4.9, -2.3)], [0.034, 0.093], cic, .9, False), ([(2.8, -4.7), (4.3, -4.4)], [0.085, 0.034], cic, .9, False),
                          ([(1.70, -2.7), (2.60, -4.1), (3.20, -5.7)], [0.029, 0.123, 0.029], ride, .62, True), ([(5.1, .30), (6.2, .75)], [0.072, 0.014], ride, .6, True), ([(5.1, .02), (6.3, -.05)], [0.072, 0.014], ride, .6, True), ([(5.0, -.35), (6.0, -.85)], [0.058, 0.014], ride, .55, True), ([(-3.6, 5.0), (0, 5.3), (3.6, 5.0)], [0.014, 0.087, 0.014], ride, .5, False), ([(.45, 1.7), (.55, 2.9)], [0.072, 0.029], ride, .6, True),
                          ([(2.1, -1.25), (3.4, -1.55), (4.7, -1.05)], [.02, .075, .02], ride, .5, True), ([(-3.0, 6.0), (0, 6.3), (3.0, 6.0)], [.01, .07, .01], ride, .5, False), ([(2.05, -5.9), (2.45, -6.9)], [.06, .01], ride, .55, True), ([(2.0, -1.75), (3.5, -2.15), (5.3, -1.55)], [.04, .19, .03], peint, .90, True), ([(3.45, -2.75), (3.47, -2.78)], [.14, .14], peint, .9, True), ([(0, -8.6), (0, -10.4)], [.17, .11], peint, .90, False)])
    r = np.random.default_rng(6)
    H_ = []
    T.append(tailler(crane_cheveux(v, BLOND, 7.4, 2.0, -7.4, .9, 1.0, 5.0, gonfle=.9), 2.4, .85))
    cap = v.nu - 1.0
    for s in (1, -1):                                                            # bandeaux tires vers les nattes
        for i in range(8):
            f_ = i / 7
            T.append(meche4(sur_crane(v, cap, [(s * (.06 + .05 * i), -.95 + .10 * i, .72 - .02 * i), (s * (.62 + .04 * i), -.72 + .18 * i, .58 - .10 * i), (s * .98, -.30 + .14 * i, .08 - .05 * i), (s * .94, .05 + .05 * i, -.42)], -.1, .9), 1.5 * r.uniform(.85, 1.15), (BLOND + (CENDRE - BLOND) * r.uniform(0, .8)) * r.uniform(.8, 1.1), CENDRE * r.uniform(.8, 1.1), 11, (.4, 1, 1.05, .9, .6), vrille=r.uniform(-.25, .25)))
        T.append(meche4([e(s * 2.2, -8.2, 6.8), e(s * 6.6, -7.2, 3.2), e(s * 8.5, -5.2, -2.6), e(s * 7.6, -5.8, -9.5 + s)] if s < 0 else [e(3.6, -8.0, 6.8), e(7.8, -5.6, 3.6), e(9.4, -2.4, -.8), e(9.6, -1.6, -5.4)], 1.15 if s < 0 else .85, CENDRE * .9, CENDRE * 1.15, 12, (.5, 1, 1, .6, .03)))
        P = [e(s * 8.0, 1.0, -4.8), e(s * 9.8, -2.6, -11.5), e(s * 10.2, -9.6, -19.0), e(s * 9.4, -14.2, -28.5), e(s * 8.8, -15.4, -39.0 - 3 * s)]
        H_ += tresse(P, [1.7, 2.05, 2.05, 1.9, 1.4], BLOND * 1.25, CENDRE * 1.05, 14, seed=5 + s)
        q = np.array(P[-1])
        for z, m_ in ((.6, "laine_r"), (-.8, "bronze"), (-1.9, "laine_r")):
            H_.append(net(tube([q + (0, 0, z + .7), q + (0, 0, z - .5)], [1.45, 1.45], 9, M[m_]), 26))
        for i in range(5):
            a = i * TAU / 5
            H_.append(meche4([q + (math.cos(a) * .6, math.sin(a) * .6, -1.8), q + (math.cos(a) * 1.5, math.sin(a) * 1.3, -4.5), q + (math.cos(a) * .5, math.sin(a) * .5, -8.5)], .9, CENDRE * .85, CENDRE * 1.1, 6, (.7, 1.1, 1, .6, .03)))
    # Coiffe : calotte de laine brodee, bandeau de poil, cornes de renne
    D = v.nu
    x, y, z = v.X - E0[0], v.Y - E0[1], v.Z - E0[2]
    q = v.mesh(smax(smax(D - 2.75, -D + 1.4, .3), B(v, 5.7 - .55 * np.clip(y - 2, 0, 11) - z), .4).astype(np.float32), M["laine_v"], 2600)
    T.append(tailler(q, 3.0, .7, 20, 4))
    for a in np.linspace(-1.1, 1.1, 5):                                          # coutures de laine rouge sur la calotte
        Q = v.onto(D, [e(math.sin(a) * 9 * math.sin(t) * 1.0 + 0, 1.8 - math.cos(a) * 9 * math.sin(t), 2.6 + 9 * math.cos(t)) for t in np.linspace(.05, .95, 9)], (0, 0, 1), 2.8)
        T.append(net(tube(Q, .24, 5, M["laine_r"]), 0))
    an = np.linspace(-PI, PI, 25)
    P = [e(math.sin(a) * (8.1 + 1.9 * (.5 - .5 * math.cos(a))), 1.8 - math.cos(a) * (10.1 if math.cos(a) > 0 else 14.0), 6.3 - 4.6 * (.5 - .5 * math.cos(a)) ** 1.5) for a in an]
    T += fourrure(P, lambda p: p - A3(E0[0], E0[1] + 1.8, p[2]), 4.6, 3, 28, 1.6, tuple(POIL), tuple(POILC), seed=4, t="head", base=1.75, a0=1.6, a1=-.6, gonfle=.7)
    c = A3(*e(0, -10.9, 6.4))
    T += [net(q, 24) for q in cabochon(c, 1.5, 1.8, "aurore", "bronze", (0, -1, .15), .9, 12, .6)]
    for s in (1, -1):
        b = A3(*e(s * 6.1, .4, 9.6))
        M_ = [b, b + (s * 3.6, 1.4, 4.2), b + (s * 7.6, 3.0, 9.6), b + (s * 7.4, 2.0, 16.4), b + (s * 5.0, .2, 21.5)]
        T.append(corne(M_, 1.55, .12, 9, 24, 2 + s))
        for a_, d, l, r_ in ((.20, (s * .35, -1, .42), 9.0, .95), (.46, (s * 1.0, -.20, .30), 6.5, .80), (.63, (s * .95, .30, .55), 7.0, .80), (.80, (-s * .55, -.35, .9), 5.0, .62)):
            A = spline(np.array(M_), 30)
            p, d = A[int(a_ * 29)], unit(A3(*d))
            T.append(corne([p - d * .5, p + d * l * .5 + (0, 0, .2), p + d * l + (0, 0, l * .30)], r_, .05, 7, 9, int(a_ * 100)))
        T += [net(q, 24) for q in bagues_tore(b + (s * 1.6, .6, 1.9), (s * .62, .2, .76), 1.75, "laine_r")]
        p = b + (s * 7.4, 2.6, 8.2)
        T.append(net(tube([p, p + (0, 0, -3.0)], .15, 4, M["cuir"]), 0))
        T += grelot(p + (0, 0, -4.6), 1.05)
        T.append(ruban([b + (s * 1.0, 1.0, .4), b + (s * 3.8, 3.4, -4), b + (s * 4.4, 4.6, -11), b + (s * 5.6, 4.0, -19)], 1.0, "laine_r", None, (0, 1, 0), "hair", 0, .28, .3, 20, [.7, 1, 1, 1, 1.05], vrille=[0, .5 * s, -.4 * s, .4]))
    T = [q if "skin" in q.data.color_attributes else tag(q, "head") for q in T] + [q if "skin" in q.data.color_attributes else tag(q, "hair") for q in H_]
    log("tete")
    return v, T


# ------------------------------------------------------------------ Le personnage
def MATIERES():
    S_ = lambda c, **kw: (c, dict(soie=1, **kw))
    return dict(laine=S_((.052, .088, .096)), laine_v=S_((.060, .110, .108)), tunique=S_((.430, .385, .310), lo=.68, hi=1.26), laine_r=S_(ROUGE), braies=S_((.120, .100, .085)), doubl=S_((.330, .270, .200)), ruban_v=S_((.060, .400, .290)),
                cuir=((.200, .105, .052), dict(rough=.50, edge=1.7, scale=.07, ao=6, bump=.12, cavity=.9)), gant=((.265, .135, .060), dict(rough=.48, edge=1.8, scale=.06, ao=7, bump=.14, cavity=.95)), cuirn=((.085, .058, .042), dict(rough=.50, edge=1.7, scale=.07, ao=6, bump=.12, cavity=.9)),
                bronze=((.390, .220, .085), dict(rough=.34, metal=1.0, edge=1.9, scale=.05, ao=5, bump=.07, cavity=.95)), bois=((.250, .185, .125), dict(rough=.70, edge=1.6, scale=.09, ao=7, bump=.22, cavity=.95)),
                aurore=((.16, 1.0, .64), dict(glow=1)), eclat=((1.0, 1.0, 1.0), dict(glow=1)))


def champion17():
    reset()
    rig("Quinn")
    mats3(**MATIERES())
    AT.MOTIFS["runes"] = runes()
    brode("laine", "runes", 17.0, (.480, .050, .038), (1.6, 17.6), .0, .97, .6)
    brode("tunique", "runes", 13.0, (.440, .045, .036), (.8, 13.0), .0, .97, .5)
    brode("gant", "feuilles", 8.0, (.120, .055, .026), None, .0, .60)
    M["crin"].diffuse_color, M["bronze"].diffuse_color = (.30, .26, .22, 1), (.50, .33, .16, 1)
    bd.PLANS.clear()
    bd.PLANS.update(laine=6.5, tunique=5.5, laine_v=4.0, gant=5.0, cuir=4.5, cuirn=4.5, braies=5.0)
    o = []
    k = Chair(o, "femme", {"chest": 1.0, "neck": 1.0, "spine": 1.03, "upper": 1.04, "fore": 1.05, "mi": 1.05, "thigh": 1.02, "shin": 1.02})
    v, T = tete_aldrun(k)
    tv, D = k.vt, k.T
    r = np.random.default_rng(2)
    # Tunique de laine claire, fendue, brodee en bas
    corsage(k, D, lambda a: 148.0 - 3.5 * np.exp(-(a / .45) ** 2), lambda a: 97.0 + 0 * a, "tunique", "laine_r", .6, .8, .0, .3, (.5, .32), .8, lisse=1.6)
    for a0, w, l in ((0, .95, 40),):
        f = lambda u, q, a0=a0, w=w, l=l: (np.sin(a0 + (u - .5) * w) * (16.0 + 5.0 * q), -1.0 - np.cos(a0 + (u - .5) * w) * (16.0 + 7.0 * q) * .84 + .8 * np.sin(u * 14) * q, 101 - l * q)
        o.append(pan(f, "tunique", "laine_r", 20, 17, .5, .9, (0, 0, 90), "skirt", .5, (0, 1, 1, 1), "doubl", None, 14, 12))
    # Manteau : laine sombre brodee de runes rouges, double de peau
    tr, tl = lambda z: np.interp(z, [44, 96, 118, 150], [-1.0, -.62, -.50, -.36]), lambda z: np.interp(z, [44, 96, 118, 150], [1.15, .70, .56, .40])
    q, G = manteau(D, tv, 149.5, 46, tr, tl, "laine", "laine_r", "doubl", 2.0, (8, 15), 7, 1.8, lambda u: 9.0 * np.abs(np.cos(PI * u)) ** 1.6 - 5.0 * np.sin(PI * u) ** 6, seed=4, taille=101, bord=1.6, ep=.8)
    o.append(q)
    # Fourrure au bas du manteau et sur les bords
    A = G[-1, 3:-3:4] + (0, 0, .5)
    o += [etiquette(q, lambda P: (H.ID["skirt"], .45)) for q in fourrure(A, lambda p: (p - A3(0, -1, p[2])) * (1, 1, 0), 5.4, 2, 42, 2.2, tuple(POIL), tuple(POILC), seed=9, t="skirt", base=1.9, a0=1.5, a1=-.6, gonfle=.7)]
    # Grand col de fourrure : epais a droite, ouvert devant
    P = [(-8.0, -13.5, 131.0), (-12.5, -10.6, 142.5), (-16.5, -3.0, 149.0), (-14.5, 7.5, 152.5), (-5.5, 12.6, 154.0), (5.0, 12.6, 154.0), (13.0, 7.8, 152.5), (15.0, -2.5, 149.5), (11.5, -10.4, 143.0), (7.8, -13.4, 133.0)]
    o += fourrure(P, lambda p: A3(p[0], p[1] - 1, 0) + A3(0, -3 if p[1] < -6 else 0, 0), 9.8, 5, 30, 2.6, tuple(POIL), tuple(POILC), seed=3, t="chest", base=3.9, a0=1.75, a1=-.75, gonfle=1.0)
    k_ = k.a * (-1, 1, 1)
    o += fourrure([(-22.0, -7.5, 143.0), (-25.5, 1.5, 145.0), (-22.5, 9.0, 143.5)], lambda p: A3(-1, .10 * p[1], 0), 10.5, 4, 11, 2.4, tuple(POIL), tuple(POILC), seed=8, t="pad_r", base=3.6)
    # Epauliere de cuir a gauche : la ou l'oiseau se pose
    S = k.a + A3(-1.0, .2, 1.0)
    ax = unit(A3(.55, 0, .83))
    for i, (r0, h0, m_) in enumerate(((12.6, -7.0, "gant"), (11.6, -2.8, "gant"), (10.2, 1.2, "gant"))):
        def ep_(u, w, r0=r0, h0=h0):
            a = (u - .5) * TAU * .86
            e1 = unit(A3(1, 0, 0) - ax * ax[0])
            e2 = np.cross(ax, e1)
            R = r0 * (1 - .52 * (1 - w) ** 1.7)
            P = S + (e1 * np.cos(a)[..., None] + e2 * np.sin(a)[..., None]) * R[..., None] + ax * (h0 + 7.8 * (1 - w) ** 1.15 - .6 * np.abs(np.sin(a * 2.5)) * w)[..., None]
            return P[..., 0], P[..., 1], P[..., 2]
        k.membre(coque(grille(ep_, 9, 31), m_, "laine_r" if i == 0 else "bronze", tuple(S - ax * 8), .75, .7, .22, .14, -.2, 24, 7, False, (0, 1, 1, 1), True, angle=28), "pad_l", "l")
    for a in np.linspace(-2.2, 2.2, 9):
        e1 = unit(A3(1, 0, 0) - ax * ax[0])
        p = S + (e1 * math.cos(a) + np.cross(ax, e1) * math.sin(a)) * 11.4 + ax * -4.6
        k.membre(net(H.blob(tuple(p), (.75, .75, .75), "bronze", sub=2), 22), "pad_l", "l")
    # Manches de laine ; poignet de poil a droite ; grand gant a gauche
    k.membre(fourreau(k.b, k.a, (.02, 1.12), ([.02, .22, .55, .82, .98, 1.12], [5.6, 6.3, 6.9, 6.9, 5.9, 2.0]), "laine_v", None, 5, .6, 28, 44, fronce=((.10, .12, 40, .7),), dos=True, seed=5, nv=20), "auto")
    k.membre(fourreau(k.c, k.b, (.10, 1.12), ([.10, .40, .75, 1.0, 1.12], [5.2, 5.6, 6.2, 6.1, 5.4]), "laine_v", None, 4, .5, 22, 40, fronce=((.90, .10, 40, .6),), dos=True, seed=8, nv=16), "auto", "r")
    d_, f_, l_ = repere(k.c, k.b)
    c = k.c + d_ * 3.2
    A = [c + (f_ * math.cos(a) + l_ * math.sin(a)) * 5.0 for a in np.linspace(0, TAU, 15)]
    c_ = c * (-1, 1, 1)
    o += fourrure([p * (-1, 1, 1) for p in A], lambda p: p - c_ - (unit(d_ * (-1, 1, 1)) * ((p - c_) @ unit(d_ * (-1, 1, 1)))), 4.6, 3, 17, 1.6, tuple(POIL), tuple(POILC), seed=12, t="lowerarm_r", base=1.7, a0=1.5, a1=-.6, gonfle=.7)
    k.membre(fourreau(k.c, k.b, (.0, 1.20), ([.0, .08, .30, .60, .95, 1.20], [4.6, 5.2, 6.4, 7.8, 9.0, 9.9]), "gant", "laine_r", 5, .5, 30, 48, .9, .9, (0, 1), fronce=((.12, .10, 34, .8), (.45, .10, 30, .5)), dos=True, seed=6, nv=22), "lowerarm_l", "l")
    k.membre(fourreau(k.c, k.b, (1.02, 1.24), ([1.02, 1.12, 1.24], [8.4, 9.0, 9.4]), "doubl", None, 0, 0, 6, 36, .5, .4, (0, 0), dos=True, nv=4), "lowerarm_l", "l")
    q = k.peau(MAIN, lambda p: p[:, 0] > 0, "gant", nom="gant")
    setV(q, getV(q) + getN(q) * .55)
    apply_mod(q, "DECIMATE", ratio=.55)
    o.append(tag(tailler(net(q, 26), 2.0, .5, 18, 3), "hand_l"))
    for t_, w in ((.20, 1.25), (.52, 1.4), (.82, 1.4)):                          # sangles et boucles
        R = float(np.interp(t_, [0, .08, .30, .60, .95, 1.20], [4.6, 5.2, 6.4, 7.8, 9.0, 9.9])) + 1.45
        c = k.c + (k.b - k.c) * t_
        k.membre(_coque(np.stack([np.stack([c + d_ * h + (f_ * math.cos(a) + l_ * math.sin(a)) * R for a in np.linspace(0, TAU, 32, endpoint=False)]) for h in (w, w * .33, -w * .33, -w)]), "cuirn", None, tuple(c), .5, .4, .12, .1, 0, 32, 3, True, (0, 0, 0, 0), angle=30), "lowerarm_l", "l")
        for x in boucle4(c + f_ * (R + .55), f_, l_, 2.4, 2.5, "bronze", .38):
            k.membre(x, "lowerarm_l", "l")
    for i in range(3):                                                           # griffures du faucon
        a = -.5 + i * .34
        Q = [k.c + (k.b - k.c) * t_ + (f_ * math.cos(a + .25 * t_) + l_ * math.sin(a + .25 * t_)) * (R_ + .72) for t_, R_ in ((.30, 6.4), (.38, 6.8), (.46, 7.2))]
        k.membre(net(tube(Q, [.05, .24, .05], 5, M["cuirn"]), 0), "lowerarm_l", "l")
    c = k.c + (k.b - k.c) * .52
    b = c + (0, .5, -8.4)                                                        # jets : lanieres, anneau, grelots
    k.membre(net(tube([b + (math.cos(a) * 1.7, 0, math.sin(a) * 1.7) for a in np.linspace(0, TAU, 15)], .34, 6, M["bronze"]), 24), "lowerarm_l", "l")
    for i, (dx, l) in enumerate(((1.6, 15), (-1.2, 20))):
        q = ruban([b + (dx * .3, 0, -1.6), b + (dx, .6, -l * .5), b + (dx * 1.8, .2, -l)], .75, "cuir", None, (1, 0, 0), "lowerarm_l", .0, .3, .3, 16, [.8, 1, 1, 1.1], vrille=[0, .5, -.3])
        k.membre(q, "lowerarm_l", "l")
        for x in grelot(b + (dx * 1.8, .2, -l - 1.8), 1.25):
            k.membre(x, "lowerarm_l", "l")
    q = k.peau(MAIN + AVANT, lambda p: (p[:, 0] < 0) & (p[:, 2] < 112), teint=TEINT, nom="main")
    apply_mod(q, "DECIMATE", ratio=.6)
    o.append(tag(net(q, 24), "auto"))
    k.membre(fourreau(k.c, k.b, (-.02, .06), ([-.02, .06], [3.6, 3.9]), "laine_r", None, 0, 0, 4, 26, .5, .3, (0, 0), nv=3), "lowerarm_l", "r")
    # Ceinture large, boucle ronde, aumoniere, chaperon de faucon, corne d'appel, plumes
    o.append(bague(tv, D, 103.0, 4.6, 0, 0, "cuir", "bronze", 4.6, .9, t="pelvis", bord=.5, r=24))
    o.append(bague(tv, D, 95.6, 1.1, -3.4, .8, "laine_r", None, 5.4, .6, t="pelvis", r=24))
    p = tv.onto(D, [(0, 0, 103.0)], (0, -1, 0), 5.8)[0]
    o += [tag(net(x, 24), "pelvis") for x in cabochon(p, 2.6, 2.6, "aurore", "bronze", (0, -1, 0), .9, 16, 1.0)]
    for i in range(10):
        a = i * TAU / 10
        o.append(tag(net(H.blob(tuple(p + (math.cos(a) * 3.9, .3, math.sin(a) * 3.9)), (.55, .5, .55), "bronze", sub=1), 20), "pelvis"))
    c = A3(-14.5, -9.5, 92.0)
    q = Vol(c + (-7, -6, -8), c + (7, 6, 8), .35)
    q.add(ell(tuple(c), (4.8, 3.0, 5.4)))
    q.add(ell(tuple(c + (0, 0, 4.4)), (2.6, 2.2, 2.2)), 1.2)
    o.append(tag(tailler(q.mesh(q.D, M["cuirn"], 1200), 2.6, .8), "pelvis"))
    o.append(tag(net(tube([c + (math.cos(a) * 2.7, math.sin(a) * 2.3, 3.6) for a in np.linspace(0, TAU, 13)], .42, 5, M["laine_r"]), 24), "pelvis"))
    o += [tag(x, "pelvis") for x in cabochon(c + (0, -3.0, 0), 1.2, 1.2, "bronze", "bronze", (-.2, -1, 0), .5, 10, .3)]
    c = A3(11.5, -12.0, 92.5)                                                     # chaperon : le capuchon du faucon, son plumet rouge
    q = Vol(c + (-5, -6, -5), c + (5, 5, 6), .28)
    q.add(ell(tuple(c), (3.0, 3.3, 3.2)))
    q.add(limb([tuple(c + (0, -2.4, -.6)), tuple(c + (0, -4.4, -1.4))], [1.5, .5]), 1.0)
    q.D = np.maximum(q.D, c[2] - 2.2 - q.Z)
    o.append(tag(tailler(q.mesh(q.D, M["gant"], 900), 1.8, .8), "pelvis"))
    for i in range(5):
        o.append(tag(plume_(c + (0, .3, 2.8), (math.sin(i * 1.3) * .45, math.cos(i * 1.3) * .45, 1), (0, -1, 0), 5.5, .75, (.42, .04, .035), (.60, .10, .07), 6, i), "pelvis"))
    for x in corde([c + (0, 0, 3), c + (.6, 1.0, 6.5), c + (.2, 1.6, 10.0)], .32, "cuir", n=10):
        o.append(tag(x, "pelvis"))
    o += [tag(x, "pelvis") for x in (corne([(19.5, -4.5, 97.0), (21.5, -5.5, 90.0), (21.0, -9.0, 84.0), (18.0, -12.5, 82.0)], .9, 2.3, 10, 18, 5),)]
    o.append(tag(net(tube([(18.4, -12.0, 82.1), (17.7, -12.9, 81.9)], [2.55, 2.65], 12, M["bronze"]), 24), "pelvis"))
    for i, (x, l) in enumerate(((-18.5, 17), (-19.8, 14), (-17.0, 13))):
        o.append(tag(plume_((x, -3.0 + i * 2.4, 98.0), (-.12, .06 * i, -1), (-1, -.4, 0), l, 1.9, (.62, .57, .49), (.19, .12, .075), 12, i), "skirt", .1))
    # Dos : une ramure de laine rouge cousue, six rubans de vent et leurs grelots
    dz = lambda x, z, h=3.3: tv.onto(D, [(x, 0, z)], (0, 1, 0), h)[0]
    for s in (1, -1):
        for Q in (((.0, 113.0), (1.8, 121.0), (6.6, 126.5), (7.6, 135.5)), ((3.2, 123.4), (7.4, 121.8), (10.6, 123.8)), ((6.9, 128.6), (4.6, 131.6), (3.6, 136.0)), ((1.0, 117.5), (4.2, 114.6), (7.6, 115.2))):
            o.append(tag(net(tube(np.array([dz(s * x, z) for x, z in spline(np.array(Q, float), 9)]), [.30] + [.55] * 7 + [.18], 5, M["laine_r"]), 26), "chest"))
    o += [tag(net(x, 24), "chest") for x in cabochon(dz(0, 128.0, 3.6), 1.9, 2.4, "aurore", "bronze", (0, 1, 0), .9, 12, .7)]
    for i, (x, x1, l, w_, m_) in enumerate(((-11.6, -14.2, 27, 1.35, "laine_r"), (-9.2, -10.4, 33, .85, "ruban_v"), (10.4, 11.0, 22, .85, "laine_r"), (12.6, 14.8, 31, 1.25, "ruban_v"))):
        z0 = 145.0
        P = [dz(x, z0, 4.4)] + [dz(x + (x1 - x) * q + .9 * math.sin(q * 5 + i * 1.9), z0 - l * q, h) for q, h in ((.33, 4.4), (.68, 5.4), (1.0, 7.4))]
        o.append(ruban(P, w_, m_, None, (1, 0, 0), "cape", .35, .3, .3, 22, [.6, 1, .9, 1.1, 1.35], vrille=[0, .45 * (-1) ** i, -.4 * (-1) ** i, .5]))
        o += [tag(q, "cape", .35) for q in grelot(P[-1] + A3(0, .2, -1.7), 1.05)]
    # Collier d'os et grelots sur la poitrine
    A = spline(np.array([(-9.5, -13.0, 139), (-4.5, -16.0, 130.5), (0, -17.0, 127.5), (4.5, -16.0, 130.5), (9.5, -13.0, 139)], float), 15)
    for x in corde(A, .30, "cuir", n=30):
        o.append(tag(x, "chest"))
    for i in range(2, 13):
        p = A[i] + (0, -.6, -.6)
        if i == 7:
            o += [tag(net(x, 24), "chest") for x in cabochon(p + (0, -.4, -1.6), 1.7, 2.3, "aurore", "bronze", (0, -1, 0), .8, 12, .55)]
        elif i % 2:
            o.append(tag(corne([p, p + (0, -.4, -2.0), p + (.2, .2, -4.0)], .60, .05, 6, 6, i), "chest"))
    # Braies, bottes de renne lacees de rouge
    k.membre(fourreau(k.g + (0, 0, -4), k.h + (.2, 0, 0), (0, 1), ([0, .10, .30, .60, 1], [6.2, 6.8, 7.8, 8.9, 9.6]), "braies", None, 5, .6, 24, 46, fronce=((.12, .10, 40, .7),), seed=3, nv=20))
    F = chausse(k, "cuir", "sombre", 44, 0, 1.0, True)
    vj = k.vj
    k.membre(tailler(plaque(vj, F, .1, 1.2, np.maximum(vj.Z - 2.6, .02 - vj.Z), "cuirn", 1300, .3), 3.0, .6), "foot_l")
    d_, f_, l_ = repere(k.p, k.g)
    for s in (1, -1):                                                            # lacets croises
        t_ = np.linspace(.10, .80, 40)
        a = s * np.linspace(0, TAU * 2.0, 40)
        Q = np.array([k.p + (k.g - k.p) * q + (f_ * math.cos(b) + l_ * math.sin(b)) * float(np.interp(q, [0, .3, .6, .85], [5.0, 5.6, 7.4, 7.8])) for q, b in zip(t_, a)])
        X_ = Q + 0
        g_ = np.stack([vj.at(F, X_ + e) - vj.at(F, X_ - e) for e in np.eye(3) * .4], 1)
        X_ = X_ - unit(g_) * (vj.at(F, X_) - .35)[:, None]
        k.membre(net(tube(X_[::2], .48, 5, M["laine_r"]), 0), "calf_l")
    for s in (1, -1):
        c = (k.p + (k.g - k.p) * .90) * (s, 1, 1)
        A = [c + (math.sin(a) * 7.0, -math.cos(a) * 7.2, .6) for a in np.linspace(0, TAU, 17)]
        o += fourrure(A, lambda p, c=c: (p - c) * (1, 1, 0), 7.0, 3, 15, 2.2, tuple(POIL), tuple(POILC), seed=11 + s, t="calf_l" if s > 0 else "calf_r", base=2.5)
    o += [to_hand(q, -1) for q in baton()]
    log("corps")
    return o, T


def voir_arme(f, nom, vues=None):
    """L'arme seule, couleurs a plat."""
    reset()
    armes.tissus()
    mats3(**MATIERES())
    M["bronze"].diffuse_color, M["crin"].diffuse_color = (.50, .33, .16, 1), (.55, .48, .38, 1)
    L = f()
    P = np.concatenate([getV(q) for q in L])
    lo, hi = P.min(0), P.max(0)
    log("arme", nom, "triangles", sum(len(q.data.loops) - 2 * len(q.data.polygons) for q in L), "de", lo.round(), "a", hi.round())
    c, h = tuple((lo + hi) / 2), max(hi[2] - lo[2], (hi[1] - lo[1]) * 1.6)
    croquis("A" + str(nom), vues or [("a", 0, 0, h * 2.75, (420, 1000), c), ("b", -55, 12, h * 2.75, (420, 1000), c), ("c", -15, 6, h * 1.35, (420, 1000), (0, 0, 52))])


if __name__ == "__main__":
    if sys.argv[-1].startswith("arme"):
        voir_arme(baton, 17)
        log("FINI")
    else:
        principal(globals())
