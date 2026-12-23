"""Les cinq icones de sorts d'Ombeline (256 x 256), dans la peinture de icones.py.

P Double fond   0 Eclat marque   1 Traversee   2 Chaine de reflets   3 Vol de visage
Lancer : pool.ps1 -Max 1 -Timeout 900 'sorts_ombeline:P 0 1 2 3'   puis   'sorts_ombeline:planche'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import h_ombeline as O_
from sorts_lot40 import *
from sorts_lot40 import H, M, PI, S, X, Y

ROSE = (1.0, .45, .90)
RO = [(0, (.026, .003, .022)), (.25, (.32, .035, .25)), (.55, (1.15, .32, .95)), (.82, (1.9, 1.05, 1.75)), (1, (2.7, 2.2, 2.6))]
GL_ = [(0, (.004, .008, .022)), (.25, (.050, .085, .19)), (.55, (.30, .46, .80)), (.82, (1.1, 1.4, 1.9)), (1, (2.4, 2.6, 2.8))]
G_, D_ = (1.8, .55, 1.45), (.55, .85, 1.7)
LUM = dict(cle=(.96, .94, 1), kc=2.8, g=(1, .36, .80), kg=9, d=(.42, .62, 1), kd=8, amb=(.085, .080, .115))


def mat_():
    scene(O_, ROSE)
    mk("nuit_g", (.030, .036, .070), .05, .55, lo=.6, hi=1.6, edge=1.4, scale=.05, ao=4, cavity=.5, genre=None)


def tesson(P, mat, ep=2.2, x=0.0, t=(0, 0), tours=1):
    """Morceau de glace taille dans le plan face a nous."""
    P = np.asarray(P, float)
    c = P.mean(0)
    f = lambda Q: np.stack([Q[:, 0], x - (Q[:, 0] - c[0]) * t[0] - (Q[:, 1] - c[1]) * t[1], Q[:, 1]], 1)
    f.dehors = A3(0, -1, 0)
    return O_.morceau(P, f, mat, ep, ep * .9, tours, 9.0)


def dame(cx=0.0, cy=0.0, s=1.0):
    """Buste d'Ombeline de trois quarts, en masque : carre de travers, col haut."""
    x, y = (X - cx) / s, (Y - cy) / s
    m = sstep(1.05, .95, np.hypot(x / .155, (y - .52) / .20))
    l_ = np.interp(y, [-1.2, -.75, -.40, -.12, .02, .12, .20, .42], [.36, .30, .30, .40, .38, .20, .100, .090])
    m = np.maximum(m, sstep(.015, -.015, np.abs(x) - l_) * (y < .42))
    g, d = np.interp(y, [.40, .62, .74], [.215, .195, .02]), np.interp(y, [.12, .62, .74], [.235, .200, .02])   # cheveux : court a gauche, long a droite
    m = np.maximum(m, sstep(.012, -.012, np.maximum(-x - g, x - d)) * (y < .745) * np.where(x < 0, y > .40, y > .115 + .10 * (.24 - x)) * ((np.abs(x + .015) > .075) | (y > .56)))
    return I.flou(np.clip(m, 0, 1).astype(np.float32), 1.5)


def visage():
    """La vraie tete d'Ombeline, en maillages nus : (points, faces, couleurs par sommet)."""
    reset()
    rig("Quinn")
    O_.rayures("fines", ((.5, .09),))
    O_.mats3(perle=O_.S_((.44, .43, .47)), gant=O_.CUIR_((.085, .045, .080)), rose=O_.S_((.64, .27, .48)), eclat=O_.GLOW_((1, 1, 1)))
    O_.matieres_()
    v, L = O_.tete(O_.Chair([], "femme", {}))
    out = []
    for q in L:
        if "peint" in q.data.attributes:
            out.append((getV(q) - O_.E0 - O_.CR, [tuple(f.vertices) for f in q.data.polygons], np.array(O_.get_col(q, "peint"))))
    yeux = [v.onto(v.D, [O_.E0 + (s * 3.05, -14, .0)], (0, -1, 0), 0)[0] - O_.E0 - O_.CR for s in (1, -1)]
    return out, yeux


def p():
    """Double fond : la dame n'est plus la, son reflet si."""
    geo, yeux = visage()
    mat_()
    F_ = []
    for V, F, C in geo:
        q = mesh("tete", V * 2.15, F, M["crin_l"])
        C = C * (.55, .50, .55, 1) if C.shape[1] == 4 else C * .55
        O_.set_col(q, "peint", C.astype(np.float32))
        F_.append(net(q, 40))
    for e in yeux:                                                                 # le regard luit dans la glace
        for r, m_ in ((.98, "lueur_m"), (.42, "eclat")):
            F_.append(H.blob(tuple(A3(*e) * 2.15 - (0, .15 if r > .9 else 1.1, 0)), (r * 2.15, r * .55, r * 2.15), m_, sub=3))
    pose(F_, (0, 0, 0), (4, 11, 16))
    pose(F_, (2, 0, 4))
    o = O_.miroir_lance()
    pose(o, (0, 0, -74))
    pose(o, (0, 0, 0), (0, 0, 90))
    o = [q for q in o if getV(q)[:, 2].min() < 50]
    pose(o, (0, 0, 0), (0, 13, 0), 1.36)
    pose(o, (2, 0, 1))
    vue(42, 32)
    lumiere(**LUM)
    im, iv = photo(o), photo(F_)
    T = Toile()
    fond(T, (.007, .005, .014), (.030, .020, .050), (.42, .10, .34), (.05, .05), 1.3, .8, 6)
    halo(T, (.05, .05), .85, (1.0, .30, .80), .7, 1.8)
    sujet(T, im, G_, D_, 1.15, .9, 1.35)
    # La glace : on repeint son fond, puis le visage
    q = math.radians(13)
    u, w = (X - .05) * math.cos(q) - (Y - .03) * math.sin(q), (X - .05) * math.sin(q) + (Y - .03) * math.cos(q)
    gl = sstep(1.02, .97, (np.abs(u / .46) ** 2.15 + np.abs(w / .735) ** 2.15)).astype(np.float32)
    v = np.clip(.5 + bruit(X * 1.6 + Y, Y * 2.2, 4, 5) * 1.2, 0, 1)
    fo = np.array((.020, .012, .045)) + v[..., None] * np.array((.10, .05, .17)) + np.exp(-(np.hypot(X + .15, Y - .30) / .40) ** 2)[..., None] * np.array((.70, .22, .60)) * .6
    T.couvre(fo, gl * .95)
    iv.a = iv.a * gl
    sujet(T, iv, (2.2, .9, 1.9), (.55, .85, 1.8), .80, .0, 1.35)
    T.couvre(np.array((.80, .24, .66)) * (.10 + iv.C.mean(2)[..., None] * .8), iv.a * .35)       # la couleur du reflet
    T.ajoute(np.exp(-((u + .46) / .16) ** 2) * gl * .35, (1.6, .6, 1.3))
    for a, l in ((2.1, .62), (.5, .48), (-2.2, .55), (1.2, .5), (3.5, .42)):         # fentes de la glace, hors du visage
        c = np.array((-.19, .47))
        e = c + np.array((math.cos(a), math.sin(a))) * l
        D = distance(ligne_brisee(c, e, int(a * 7 + 40), .07, 4))
        T.ajoute(np.exp(-(D / .0065) ** 2) * 1.2 * gl, (1.6, 1.4, 1.8))
        T.assombrit(np.exp(-((D - .012) / .008) ** 2) * .5 * gl)
    T.ajoute(sstep(.05, 0, np.abs(u - .55 * w + .28) - .012) * gl * .22, (1.4, 1.5, 1.9))
    etincelles(T, 26, (.05, .1), 1.1, RO, 6, None, .5, .0055, .06, 2.2, .5)
    fini(T, "p41_P")

def a0():
    """Eclat marque : un long tesson se fiche, et sa marque s'allume."""
    mat_()
    g = np.random.default_rng(4)
    P = [(-9, -34), (-15, 4), (-5, 40), (4, 58), (13, 16), (8, -20), (1, -58)]
    o = []
    for i, Q in enumerate(O_.cellules(np.array([(-15, 2), (-10, -30), (1, -62), (9, -20), (13, 14), (4, 58), (-6, 38)]), 6, 6, .35)):
        o.append(tesson(Q, ("glace_c", "glace", "glace_r", "glace", "glace_c", "glace")[i % 6], 3.4, 0, g.normal(0, .10, 2), 1))
    pose(o, (0, 0, 0), (0, -146, 0))
    pose(o, (17, -10, 17))
    r = []
    for i in range(9):                                                            # eclats arraches
        a = g.uniform(0, TAU_)
        q = np.array([(math.cos(b) * g.uniform(.6, 1.1), math.sin(b) * g.uniform(.7, 1.5)) for b in np.arange(5) * TAU_ / 5]) * g.uniform(3.5, 7.5)
        t = tesson(q, ("glace", "glace_r", "glace_c")[i % 3], 1.6, 0, g.normal(0, .3, 2))
        pose([t], (0, 0, 0), (g.uniform(-40, 40), g.uniform(0, 360), g.uniform(-40, 40)))
        r.append(place(t, (-22 + math.cos(a) * g.uniform(24, 46), 8, -22 + math.sin(a) * g.uniform(24, 46))))
    vue(56, 34)
    lumiere(**LUM)
    point((-22, -16, -22), ROSE, 60, 6)
    im, ir = photo(o), photo(r)
    T = Toile()
    c = np.array((-.42, -.42))
    fond(T, (.006, .005, .013), (.026, .020, .046), (.50, .13, .42), tuple(c), 1.4, .8, 4, "rayons")
    rayons(T, c, (1.8, .7, 1.6), 1.3, 5, 7, 1.4)
    halo(T, c, .62, (1.3, .45, 1.1), 1.0, 1.7)
    for i in range(9):                                                            # etoile de fentes
        a = i * TAU_ / 9 + g.normal() * .15
        l = g.uniform(.5, .95)
        e = c + np.array((math.cos(a), math.sin(a))) * l
        k, _, _ = trait(ligne_brisee(c, e, 60 + i, .06, 3), [.030, .018, .002], 20)
        T.ajoute(np.clip(k, 0, 1) ** .8 * .85, (1.5, .9, 1.6))
    sujet(T, ir, G_, D_, 1.35, .8, 1.35)
    for R, w in ((.40, .034), (.56, .016)):                                        # la marque : losange dans un cercle
        anneau(T, c, R, w, ROSE, 1.0, 1.1, 3, .25)
    for s in (1.0, .62):
        L = [c + np.array(q) * .33 * s for q in ((0, 1.25), (.78, 0), (0, -1.25), (-.78, 0), (0, 1.25))]
        for a, b in zip(L, L[1:]):
            k, _, _ = trait([a, b], [.020 * s, .020 * s], 2)
            T.ajoute(np.clip(k, 0, 1) ** .6 * 1.3, (1.9, 1.0, 1.75))
    sujet(T, im, G_, D_, 1.45, 1.0, 1.4)
    halo(T, c, .16, (3, 1.8, 2.7), 1.2, 1.5)
    halo(T, c, .05, (3, 3, 3), 1.2, 1.6)
    etincelles(T, 50, tuple(c), 1.3, RO, 5, 45, .9, .0062, .10, 2.4)
    fini(T, "p41_0")


def a1():
    """Traversee : elle jaillit de la vitre qui eclate ; une fleche la ramene d'ou elle vient."""
    mat_()
    g = np.random.default_rng(6)
    C, choc = np.array([(-84, -84), (84, -84), (84, 84), (-84, 84)], float), np.array((5., 5.))
    o = []
    for i, P in enumerate(O_.etoile(C, choc, 17, (31, 44, 60), 9, .55)):
        c = P.mean(0)
        r = np.linalg.norm(c - choc)
        if r < 33:
            continue
        m_ = ("nuit_g", "glace_f", "nuit_g", "glace_f", "glace", "glace_r")[int(g.integers(0, 6))]
        t = tesson(P, m_, 1.6, 0, tuple((c - choc) / r * -.16 * math.exp(-(r - 32) / 26) * 2 + g.normal(0, .06, 2)))
        o.append(place(t, (0, -16 * math.exp(-(r - 32) / 16), 0)))
    r = []
    for i in range(13):
        q = np.array([(math.cos(b) * g.uniform(.6, 1.1), math.sin(b) * g.uniform(.7, 1.5)) for b in np.arange(4) * TAU_ / 4 + .3]) * g.uniform(2.6, 5.5)
        t = tesson(q, ("glace", "glace_r", "glace_c")[i % 3], 1.3, 0, g.normal(0, .3, 2))
        pose([t], (0, 0, 0), (g.uniform(-60, 60), g.uniform(0, 360), g.uniform(-60, 60)))
        r.append(place(t, (g.uniform(-34, 50), -18, g.choice((-1, 1)) * g.uniform(20, 46))))
    vue(56, 34)
    lumiere(**{**LUM, "kc": 2.2})
    im, ir = photo(o), photo(r)
    T = Toile()
    c0 = np.array((.06, .10))
    fond(T, (.030, .008, .030), (.12, .034, .11), (.9, .35, .80), tuple(c0), 1.2, .6, 5, "rayons")
    rayons(T, c0, (1.8, .8, 1.6), 1.0, 4, 6, 1.0)
    halo(T, c0, .62, (2.4, 1.2, 2.15), 1.25, 2.4)
    sujet(T, im, (1.9, .7, 1.6), (.6, .85, 1.7), 1.05, .35, 1.35)
    halo(T, c0, .50, (1.6, .8, 1.45), .55, 2.0)
    J = dict(hanche=(0, 0), cou=(.115, .30), tete=(.165, .405), genou_a=(.235, -.085), pied_a=(.175, -.36), orteil_a=(.26, -.385), genou_b=(-.10, -.25), pied_b=(-.36, -.30), orteil_b=(-.40, -.38), coude_a=(.30, .20), main_a=(.44, .33), coude_b=(-.10, .15), main_b=(-.25, .02))

    def elle(c, s):
        m, P = figure(J, c, s, 1.0)
        f = lambda *q: [np.asarray(c, float) + np.array(k) * s for k in q]
        for L, w in ((f((.02, .06), (-.12, -.08), (-.27, -.13), (-.44, -.09)), (.062, .105, .080, .004)), (f((.02, .02), (-.02, -.16), (-.14, -.28), (-.26, -.37)), (.066, .085, .055, .004)), (f((.07, .02), (.11, -.08), (.10, -.19)), (.066, .070, .035)),
                     (f((.20, .47), (.12, .45), (.065, .37), (.03, .29)), (.045, .075, .070, .020)), (f((.15, .43), (.03, .42), (-.07, .36)), (.05, .045, .003)), (f((.06, .27), (.16, .27)), (.06, .05))):
            k, _, _ = trait(L, [v * s for v in w], 16)
            m = np.maximum(m, sstep(0, .18, k))
        return np.clip(m, 0, 1).astype(np.float32)
    c, s = np.array((.04, .02)), 1.50
    for dx, k in ((-.62, .30), (-.33, .50)):                                       # les reflets qu'elle laisse
        e = elle(c + (dx, .02), s)
        T.couvre(np.array((.62, .16, .52), np.float32) * np.ones((S, S, 1), np.float32), e * k * .7)
        T.ajoute(np.clip(e - decale(I.flou(e, 1), 0, 4), 0, 1) * k, (2.0, 1.2, 1.9))
    L = []
    for y0, x1 in ((.44, .30), (.22, .10), (-.05, .05), (-.30, .10)):                # le vent du passage
        L.append(([(-1.1, y0 * 1.1), (-.55, y0 + .03), (x1 - .2, y0 + .02), (x1, y0 - .02)], [.003, .020, .018, .002]))
    feu(T, L, RO, 5, .03, 1.0, 2.4, .2, .3, .6)
    m = elle(c, s)
    peint(T, m, (.030, .008, .036), (2.0, 1.0, 1.8), (.55, .9, 1.9), 1.0)
    fleche(T, (.02, .10), .90, -42, -138, .12, [(a, tuple(np.array(b) * 1.1)) for a, b in GL_], 1.15, 5, .13)
    sujet(T, ir, G_, D_, 1.45, .8, 1.35)
    etincelles(T, 40, tuple(c0), 1.2, RO, 6, None, .5, .0055, .08, 2.2, .3)
    fini(T, "p41_1")

def a2():
    """Chaine de reflets : quatre chaines se tendent et un losange de glace les verrouille."""
    mat_()
    g = np.random.default_rng(5)
    mk("maille", (.420, .440, .520), .24, .95, lo=.40, hi=1.9, edge=2.0, scale=.06, ao=8, bump=.10, cavity=.9)
    o = []
    for i, (a, b) in enumerate((((-78, 14, 62), (-8, -4, 8)), ((78, 10, 70), (9, -5, 7)), ((-80, -8, -58), (-9, -4, -8)), ((74, -10, -66), (8, -5, -9)))):
        a, b = A3(*a), A3(*b)
        m = (a + b) / 2 + A3(0, -6, -4 if i < 2 else 5)
        o += chaine([a, m, b], 6.0, 2.0, "maille", i)
        n = unit(b - a)
        for t in (.22, .52):                                                        # un miroir pris dans la chaine
            c = a + (b - a) * t + A3(0, -7, -2 if i < 2 else 2)
            P = np.array([(0, 13), (6.2, 0), (0, -13), (-6.2, 0)])
            q = tesson(P, ("glace", "glace_c", "glace_r")[(i + int(t * 10)) % 3], 2.6, 0, g.normal(0, .16, 2))
            pose([q], (0, 0, 0), (0, math.degrees(math.atan2(n[0], n[2])) + 14, 0))
            o.append(place(q, tuple(c)))
    c = []
    for s, w, m_ in ((((0, 33), (0, 0), (-19, 0)), 0, "glace"), (((0, 33), (19, 0), (0, 0)), 0, "glace_c"), (((-19, 0), (0, 0), (0, -33)), 0, "glace_f"), (((0, 0), (19, 0), (0, -33)), 0, "glace_r")):
        P = np.array(s, float)
        q = P.mean(0)
        P = q + (P - q) * .94
        c.append(tesson(P, m_, 4.0, -15, tuple(np.array((q[0], q[1] * .6)) * -.030)))
    for q in ((0, 35), (20.5, 0), (0, -35), (-20.5, 0)):
        c.append(H.blob((q[0], -15, q[1]), (3.4, 3.4, 3.4), "maille", sub=3))
    L = [A3(q[0], -15, q[1]) for q in ((0, 35), (20.5, 0), (0, -35), (-20.5, 0), (0, 35))]
    for a, b in zip(L, L[1:]):
        c.append(tu([a, b], [2.0, 2.0], 10, "maille"))
    vue(54, 34)
    lumiere(**{**LUM, "kc": 3.0, "g": (.60, .70, 1), "kg": 8})
    point((0, -34, 0), ROSE, 46, 6)
    im, ic = photo(o), photo(c)
    T = Toile()
    fond(T, (.004, .007, .018), (.018, .030, .066), (.20, .24, .50), (0, 0), 1.3, .8, 8, "rayons")
    halo(T, (0, 0), .75, (.75, .35, .95), .8, 1.7)
    sujet(T, im, (.7, .95, 1.7), (1.5, .5, 1.3), 1.45, 1.0, 1.4)
    for a in (45, 135, 225, 315):
        u = rot2(a)
        k, _, _ = trait([u * .10, u * .7, u * 1.4], [.07, .030, .004], 10)
        T.ajoute(np.clip(k, 0, 1) ** 1.4 * .55, (1.5, .6, 1.35))
    anneau(T, (0, 0), .74, .030, ROSE, 1.0, .8, 3, .4)
    sujet(T, ic, G_, D_, 1.45, 1.1, 1.4)
    halo(T, (0, .02), .13, (3, 2.2, 2.9), 1.1, 1.5)
    etincelles(T, 34, (0, 0), 1.2, RO, 6, None, .5, .0058, .08, 2.3, .3)
    fini(T, "p41_2")


def a3():
    """Vol de visage : le masque de miroir, dont une moitie prend les traits et l'or d'un autre."""
    reset()
    rig("Quinn")
    O_.rayures("fines", ((.5, .09),))
    O_.mats3(perle=O_.S_((.44, .43, .47)), gant=O_.CUIR_((.085, .045, .080)), rose=O_.S_((.64, .27, .48)), eclat=O_.GLOW_((1, 1, 1)))
    O_.matieres_()
    k = O_.Chair([], "femme", {})
    v, _ = O_.tete(k)
    o = []
    s_, ax, u, w = O_.masque(v, o)
    noms = [q.data.materials[0].name.split(".")[0] if q.data.materials else "" for q in o]
    geo = [(np.stack([(getV(q) - s_) @ u, -((getV(q) - s_) @ ax), (getV(q) - s_) @ w], 1), [tuple(f.vertices) for f in q.data.polygons], n) for q, n in zip(o, noms)]
    mat_()                                                                         # scene neuve : on repose le masque face a nous
    for n, c, r in (("feu_c", (.900, .560, .170), .10), ("feu_f", (.560, .180, .050), .10), ("feu_n", (.260, .060, .030), .10)):
        mk(n, c, r, .55, emis=.05, lo=.55, hi=1.6, edge=1.5, scale=.045, ao=4, cavity=.5, genre=None)
    g = np.random.default_rng(3)
    L = []
    for i, (V, F, n) in enumerate(geo):
        c = V.mean(0)
        n = {"glace": "glace", "glace_c": "glace_c", "glace_f": "glace_f", "glace_r": "glace_r", "lueur_m": "lueur_m", "lueur_p": "lueur_p", "argent_m": "argent_m", "argent_f": "argent_f"}.get(n, n if n in M else "glace")
        autre = c[0] > .8 and n.startswith("glace")
        if autre:
            n = ("feu_c", "feu_f", "feu_c", "feu_n")[i % 4]
        V = V * (1, 1, 1) * 4.1
        if autre:                                                                  # la moitie volee se detache
            V = V + A3(5.0 + .10 * c[0] * 4, -3, .06 * c[2] * 4) + g.normal(0, .5, 3)
        q = mesh("m", V, F, M[n])
        bpy_normales_(q)
        L.append(net(q, 16))
    pose(L, (0, 0, 0), (0, -9, 14), 1.0)
    vue(56, 32, 2, 0, (3, 0, 0))
    lumiere(**{**LUM, "kc": 3.6, "d": (1, .62, .22), "amb": (.050, .045, .070)})
    im = photo(L)
    T = Toile()
    fond(T, (.008, .005, .014), (.036, .020, .046), (.42, .13, .34), (-.25, .1), 1.3, .8, 5)
    halo(T, (-.35, .1), .70, (1.1, .35, .95), .8, 1.8)
    halo(T, (.50, .1), .62, (1.6, .70, .16), .9, 1.8)
    F_ = [(0, (.03, .008, .002)), (.25, (.42, .13, .02)), (.55, (1.4, .66, .14)), (.82, (2.2, 1.5, .6)), (1, (3, 2.7, 1.9))]
    r = np.random.default_rng(7)
    Q = []
    for i in range(13):                                                           # le visage vole arrive par la droite
        y = r.uniform(-.75, .80)
        Q.append(([(1.25, y * 1.3 + r.normal() * .06), (.95, y * 1.15), (.62, y), (.35, y * .85)], [.004, .045, .038, .010]))
    feu(T, Q, F_, 5, .07, 1.0, 2.4, .1, .45, .9)
    sujet(T, im, G_, (1.9, 1.05, .35), 1.45, 1.0, 1.4)
    R_ = rot(0, -9, 14).T                                                          # les traits du masque : yeux creves de lumiere, bouche
    pt = lambda x, z, y=-18: proj([A3(x, y, z) @ R_])[0]
    for s, c1, c2 in ((-1, (1.9, .55, 1.6), 4), (1, (2.3, 1.25, .30), 7)):
        x0 = 15.5 if s > 0 else -13.5
        a, b, m0 = pt(x0 - s * 8.5, 6.4), pt(x0 + s * 8.5, 10.6), pt(x0, 9.6)
        for w, col_, op in ((.074, (.012, .006, .016), 1.0), (.040, c1, .0)):
            q, _, _ = trait([a, m0, b], [.004, w, .004], 14)
            if op:
                T.couvre(np.broadcast_to(np.array(col_, np.float32), (S, S, 3)), sstep(0, .25, q))
            else:
                T.ajoute(np.clip(q, 0, 1) ** .8 * 1.3, col_)
        halo(T, m0, .045, (3, 2.7, 2.9), 1.2, 1.5)
        q, _, _ = trait([pt(x0 - s * 9, 13), pt(x0, 19), pt(x0 + s * 10, 16)], [.010, .024, .003], 14)       # sourcil
        T.couvre(np.broadcast_to(np.array((.020, .010, .024), np.float32), (S, S, 3)), sstep(0, .3, q) * .85)
        q, _, _ = trait([pt(s * 1.5, -20.5), pt(s * 6, -18), pt(s * 13, -20.5)], [.022, .030, .003], 14)      # levres
        T.couvre(np.array(c1, np.float32) * .28 * np.ones((S, S, 1), np.float32), sstep(0, .25, q))
        q, _, _ = trait([pt(s * 1.5, -20.8), pt(s * 6, -20.4), pt(s * 13, -20.6)], [.007, .008, .002], 14)
        T.couvre(np.broadcast_to(np.array((.012, .006, .016), np.float32), (S, S, 3)), sstep(0, .3, q))
        q, _, _ = trait([pt(s * 2.5, 8), pt(s * 3.0, -2), pt(s * 5.5, -10), pt(s * 2.0, -11.5)], [.003, .010, .018, .004], 14)      # aile du nez
        T.couvre(np.broadcast_to(np.array((.030, .012, .034), np.float32), (S, S, 3)), sstep(0, .4, q) * .7)
    k, _, _ = trait(ligne_brisee((.055, .95), (.02, -.95), 4, .03, 5), [.012, .020, .012], 30)
    T.ajoute(np.clip(k, 0, 1) ** .7 * .9, (2.4, 1.6, 2.2))
    etincelles(T, 36, (.4, 0), 1.0, F_, 5, 0, .8, .0060, .08, 2.3)
    etincelles(T, 24, (-.4, 0), 1.0, RO, 6, 180, .8, .0060, .08, 2.3)
    fini(T, "p41_3")


def bpy_normales_(q):
    O_.bpy_normales(q)


rig = O_.rig
SORTS = dict(zip("P0123", (p, a0, a1, a2, a3)))

if __name__ == "__main__":
    lance(SORTS, 41)
