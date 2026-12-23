"""Les cinq icones de sorts de Bodil (256 x 256), dans la peinture de icones.py.

P Sang chaud   0 Coup de bord   1 Mur   2 Changement de garde   3 Cri du clan
Lancer : pool.ps1 -Max 2 -Timeout 900 'sorts_bodil:P 0 1' 'sorts_bodil:2 3'   puis   'sorts_bodil:planche'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from sorts_hagen import *
from icones import H, M, PI, S, X, Y
import h_bodil as C_

GUEDE_ = [(0, (.002, .006, .030)), (.25, (.008, .060, .30)), (.55, (.050, .42, 1.25)), (.82, (.45, 1.25, 2.2)), (1, (1.8, 2.5, 2.9))]
BLEU = (.15, .55, .95)
CHAUD_ = [(0, (.030, .003, .001)), (.25, (.28, .030, .008)), (.55, (1.15, .22, .05)), (.82, (2.1, .85, .25)), (1, (2.9, 2.2, 1.5))]


def peindre(mat, L):
    """Pose des motifs (nom, taille, couleur) sur une matiere rendue en direct : la broderie normale n'existe qu'a la cuisson."""
    from h_hagen import AT
    m = M[mat]
    t = m.node_tree
    for b in [n for n in t.nodes if n.type == "BSDF_PRINCIPLED"]:
        s = b.inputs["Base Color"]
        for nom, taille, coul in L:
            at = t.nodes.new("ShaderNodeAttribute")
            at.attribute_name = "uvm"
            v = t.nodes.new("ShaderNodeVectorMath")
            v.operation = "MULTIPLY_ADD"
            v.inputs[1].default_value, v.inputs[2].default_value = (1 / taille,) * 3, (.5, .5, 0)
            i = t.nodes.new("ShaderNodeTexImage")
            i.image = AT.MOTIFS[nom]
            i.extension = "CLIP"
            x = t.nodes.new("ShaderNodeMix")
            x.data_type = "RGBA"
            t.links.new(at.outputs["Vector"], v.inputs[0])
            t.links.new(v.outputs[0], i.inputs[0])
            t.links.new(i.outputs["Color"], x.inputs["Factor"])
            A_, B_ = [q for q in x.inputs if q.type == "RGBA"][:2]
            if s.is_linked:
                t.links.new(s.links[0].from_socket, A_)
            else:
                A_.default_value = s.default_value
            B_.default_value = (*coul, 1)
            t.links.new([q for q in x.outputs if q.type == "RGBA"][0], s)


def depart():
    base()
    C_.mats3(guede=C_.S_((.022, .120, .330)), cuirh=C_.CUIR_((.150, .076, .044)), cuirn=C_.CUIR_((.070, .042, .036)), ecru=C_.S_((.480, .425, .330)), bande=C_.S_((.420, .365, .280)), laineg=C_.S_((.120, .112, .112)))
    C_.matieres_()
    peindre("planche", [("guede_b", C_.RB * 2, (.016, .150, .520)), ("guede_c", C_.RB * 2, (.560, .520, .420))])
    mk("semelle", (.040, .030, .030), .6, lo=.5, hi=2.0, edge=1.8, scale=.06, ao=6)
    mk("bois_", (.28, .16, .080), .7, lo=.5, hi=1.7, edge=1.3, scale=.06, ao=6)
    mk("fer_", (.34, .34, .38), .3, .9, lo=.5, hi=1.8, edge=1.8, scale=.05, ao=6)
    mk("corne_", (.40, .30, .185), .32, lo=.45, hi=1.9, edge=1.5, scale=.10, ao=8, bump=.10)
    mk("creux_", (.012, .012, .020), .7)


def lampe(k=1.0):
    lumiere((.96, .98, 1), 2.7 * k, (.16, .52, 1), 9 * k, (.55, .82, 1), 8 * k, (.09, .11, .17))


def nuit(T, c=(0, 0), k=1.0, seed=3, genre="spirale"):
    fond(T, (.004, .009, .022), (.012, .042, .100), (.04, .26, .66), c, k, .85, seed, genre)


G_, D_ = (.6, 1.6, 3.0), (1.2, 2.0, 3.0)


def p():
    """Sang chaud : la botte file, le vent bleu s'enflamme derriere."""
    depart()
    mk("fourr", (.150, .125, .110), .95, lo=.4, hi=1.9, bump=1.0, bump_scale=1.6)
    mk("cousu", (.10, .46, .92), .6)
    mk("leather", (.150, .068, .032), .5, lo=.32, hi=2.1, edge=1.7, scale=.05, bump=.35, bump_scale=.8, cavity=.95)
    mk("dleather", (.052, .034, .030), .5, lo=.35, hi=2.4, edge=1.8, cavity=.9)
    mk("gold", (.36, .38, .44), .28, .95, lo=.5, hi=1.9, edge=2.0, scale=.05, ao=8, bump=.08, cavity=.9)
    b = I.botte(1, 0)
    g = np.random.default_rng(4)
    for rg in range(2):                                                            # revers de loup
        for i in range(15):
            t = i * TAU_ / 15 + rg * .21 + g.normal() * .06
            d = np.array((math.cos(t), math.sin(t), 0))
            c = np.array((0, 3, 59 - 5.0 * rg)) + d * (10.2 + .3 * rg)
            l = g.uniform(13, 25)
            b.append(C_.meche4([c, c + d * 2.4 + (0, 0, -l * .3), c + d * 3.6 + (0, 0, -l * .7), c + d * 4.6 + (0, 0, -l)], 3.6, C_.LOUP * g.uniform(.35, .8), C_.LOUPC * g.uniform(.30, .55), 6, (.7, 1.05, .9, .55, .02), dehors=tuple(d)))
    pose(b, (0, 0, -30), (0, 0, 76), 1.22)
    pose(b, (0, 0, 0), (0, -20, 0))
    pose(b, (-1, 0, 0))
    vue(55, 34)
    lampe(1.1)
    im = photo(b)
    T = Toile()
    nuit(T, (-.2, -.1), 1.35, 5, (12,))
    L = [([(.30, y * .5), (-.20, y * .8 - .05), (-.75, y + .02), (-1.5, y * 1.2 + .10)], [.03, w, w * .8, .01]) for y, w in ((-.52, .12), (-.22, .10), (.10, .12), (.42, .10), (.72, .06), (-.80, .05))]
    feu(T, L, GUEDE_, 4, .07, .95, 2.2, .45, .6, .9)
    feu(T, [([(.05, y * .7), (-.35, y * .9), (-.80, y + .03)], [.02, w, .01]) for y, w in ((-.36, .055), (.02, .045), (.30, .050))], CHAUD_, 7, .06, .95, 2.4, .5, .5, .9)
    sujet(T, im, G_, D_, 1.30, .9, 1.3)
    vitesse(T, [([(.55, y), (-.2, y + .02), (-1.1, y + .08)], .010) for y in (-.66, -.05, .60)], (.5, 1.2, 2.2), .9, im.a)
    etincelles(T, 40, (-.4, -.1), 1.1, GUEDE_, 5, 174, .4, .0055, .10, 2.2)
    fini(T, "p61_P")


def a0():
    """Coup de bord : la tranche du bouclier frappe, l'air eclate."""
    depart()
    o = montre_seule(C_.bouclier_fendu())
    pose(o, (0, 0, 0), (0, 38, 0))
    pose(o, (0, 0, 0), (0, 0, 52), 1.30)
    pose(o, (0, 0, 0), (0, -16, 0))
    pose(o, (-13, 0, -7))
    vue(55, 40, 8, 0)
    lampe(.62)
    im = photo(o)
    T = Toile()
    c = np.array((.44, .22))
    nuit(T, tuple(c), 1.5, 6, "rayons")
    vitesse(T, [([(-1.2, y - .30), (-.5, y - .1), (.3, y)], w) for y, w in ((.62, .016), (.40, .010), (-.45, .014), (-.70, .010), (.85, .010))], (.4, 1.1, 2.2), .9)
    for R, k in ((.92, .55), (.64, .85), (.40, 1.0)):
        arc(T, tuple(c), R, -78, 82, .10, GUEDE_, 1.0, 16, int(R * 20), k, 1.4, .8)
    sujet(T, im, G_, D_, .92, .95, 1.25, kg=.7, kd=.7)
    rayons(T, c, (.5, 1.4, 2.8), 1.1, 5, 5, .9)
    eclat(T, c, GUEDE_, .36, 1.1, ((14, .55), (75, .42), (-50, .46), (194, .30), (45, .30), (-18, .34)), .030)
    etincelles(T, 54, tuple(c), .95, GUEDE_, 6, 14, .9, .0065, .11, 2.5)
    fini(T, "p61_0")


def a1():
    """Mur : le grand bouclier de face, tout ce qui arrive repart."""
    depart()
    o = montre_seule(C_.bouclier_fendu())
    pose(o, (0, 0, 0), (0, 6, 0), 1.06)
    pose(o, (0, 0, -5))
    f = []
    for (x, z, a, l) in ((-33, 31, 128, 30), (36, 27, 52, 30), (30, -30, -40, 26)):   # fleches renvoyees, pointe vers le dehors
        d = np.array((math.cos(math.radians(a)), -.35, math.sin(math.radians(a))))
        d /= np.linalg.norm(d)
        q = np.array((x, -14.0, z))
        f += [tu([q - d * l * .62, q + d * 5], 1.25, 8, "bois_"), tu([q + d * 4, q + d * 5, q + d * 13], [.5, 3.4, .1], 6, "fer_", None, False)]
        for k in range(3):
            t = TAU_ * k / 3
            h = np.cross(d, (0, 1, 0)) * math.cos(t) + np.array((0, 1, 0)) * math.sin(t)
            f.append(tu([q - d * l * .60, q - d * l * .60 + h * 4 - d * 4, q - d * l * .22 + h * .6], [.4, 1.2, .3], 4, "guede", None, False))
    vue(56, 34)
    lampe(1.05)
    im, if_ = photo(o), photo(f)
    T = Toile()
    nuit(T, (0, 0), 1.4, 8, "rayons")
    halo(T, (0, -.05), .95, (.10, .45, 1.3), .9, 2.4)
    q = np.hypot(X, Y + .09)
    b = sstep(1.02, .97, q) * sstep(.55, 1.0, q)                                   # muraille : alveoles de lumiere
    h = np.abs(np.sin(X * 10 + Y * 5.8) * np.sin(X * 10 - Y * 5.8) * np.sin(Y * 11.6))
    T.ajoute(b * (.25 + .55 * h), (.12, .55, 1.4))
    anneau(T, (0, -.09), .97, .035, BLEU, 1.0, 1.1, 3, .4)
    sujet(T, im, G_, D_, 1.35, .85, 1.3)
    for (x, z, a) in ((-33, 31, 128), (36, 27, 52), (30, -30, -40)):
        c = proj([(x, -14, z)])[0] - u_(a) * .20
        halo(T, c, .16, (.4, 1.2, 2.6), .8, 1.5)
        eclat(T, c, GUEDE_, .14, .9, tuple((a + s, .20) for s in (0, 60, -60, 120, -120)), .014)
        vitesse(T, [([c + u_(a + 90) * k, c + u_(a) * .3 + u_(a + 90) * k, c + u_(a) * .62 + u_(a + 90) * k], .010) for k in (-.05, .05)], (.6, 1.4, 2.4), .8)
    sujet(T, if_, (1.6, 1.8, 2.4), D_, 1.5, .9, 1.2)
    etincelles(T, 30, (0, 0), 1.25, GUEDE_, 5, None, .5, .0055, .07, 2.2, .7)
    fini(T, "p61_1")


def a2():
    """Changement de garde : d'un cote la lame brulante, de l'autre le bouclier froid."""
    depart()
    e = C_.epee_courte()
    e = [q for q in e]
    pose(e, (0, 0, -34), (0, 0, 0))
    pose(e, (0, 0, 0), (0, 0, 90))
    pose(e, (0, 0, 0), (0, 24, 0), 1.10)
    pose(e, (-22, 0, -2))
    b = C_.bouclier_fendu()
    pose(b, (0, 0, 0), (0, 24, 0), .98)
    pose(b, (27, 0, -6))
    vue(55, 34)
    lampe(1.05)
    ib = photo(b)
    lumiere((1, .95, .88), 2.7, (1, .40, .12), 9, (1, .62, .30), 8, (.15, .11, .10))
    ie = photo(e)
    T = Toile()
    u = u_(66)                                                                    # la separation suit l'epee
    n = np.array((u[1], -u[0]))
    t = X * n[0] + Y * n[1] - .02
    nuit(T, (.5, 0), 1.4, 4)
    A = T.C.copy()
    fond(T, (.020, .007, .004), (.085, .026, .012), (.75, .18, .045), (-.5, 0), 1.4, .85, 6)
    m = sstep(-.012, .012, t)[..., None]
    T.C = T.C * (1 - m) + A * m
    im = ib
    im.a = im.a * sstep(-.004, .010, t)
    sujet(T, im, G_, D_, 1.35, .8, 1.3)
    ie.a = ie.a * sstep(.004, -.010, t - .0)
    sujet(T, ie, (2.8, 1.3, .6), (2.8, 1.7, .9), 1.45, .8, 1.3)
    q = np.exp(-(np.abs(t) / .016) ** 1.4)
    T.ajoute(q, (2.0, 2.4, 2.8))
    T.ajoute(np.exp(-np.abs(t) / .07) * .5, (.5, .9, 1.5))
    arc(T, (0, 0), .90, 236, 96, .13, CHAUD_, 1.0, 0, 3, .95, 2.0, .9, .7)           # les deux fleches qui tournent
    arc(T, (0, 0), .90, 56, -84, .13, GUEDE_, 1.0, 0, 5, .95, 2.0, .9, .7)
    for a, C in ((92, CHAUD_), (-88, GUEDE_)):
        c = u_(a) * .855
        d = u_(a - 90)
        q, w = (X - c[0]) * d[0] + (Y - c[1]) * d[1], np.abs(-(X - c[0]) * d[1] + (Y - c[1]) * d[0])
        k = np.minimum((.24 - q) * .62 - w, q + .05 + .35 * np.maximum(0, .10 - w)) / .02      # pointe franche, base echancree
        T.couvre(np.asarray(C[3][1]) * .9, sstep(0, 1, k))
        T.ajoute(flou(sstep(0, 1, k), 6) * .6, C[2][1])
    etincelles(T, 20, (-.4, 0), .9, CHAUD_, 6, None, .5, .0055, .06, 2.0)
    etincelles(T, 20, (.4, 0), .9, GUEDE_, 7, None, .5, .0055, .06, 2.0)
    fini(T, "p61_2")


def a3():
    """Cri du clan : la corne de guerre, et tout le fjord repond."""
    depart()
    P = C_.spline(np.array([(-46, 0, 20), (-34, 0, 4), (-16, 0, -10), (4, 0, -14), (22, -2, -6), (33, -6, 8)], float), 40)
    r = np.interp(np.linspace(0, 1, 40), [0, .1, .4, .75, 1], [2.2, 2.8, 6.2, 11.0, 17.0])
    b = [tu(P, r, 28, "corne_")]
    d = P[-1] - P[-2]
    d /= np.linalg.norm(d)

    def bague_(i, k, w, m_):
        t = P[min(i + 1, 39)] - P[i - 1]
        t /= np.linalg.norm(t)
        h = np.cross(t, (0, 1, 0))
        h /= np.linalg.norm(h)
        w_ = np.cross(t, h)
        a = np.linspace(0, TAU_, 41)
        b.append(tu(P[i] + np.outer(np.cos(a), h) * r[i] * k + np.outer(np.sin(a), w_) * r[i] * k, w, 8, m_))
        return h, w_
    for i, w, m_ in ((3, 1.0, "fer_"), (12, 1.1, "fer_"), (14, .8, "guede_l"), (16, 1.1, "fer_"), (27, 1.3, "fer_"), (29, .9, "guede_l"), (31, 1.3, "fer_")):
        bague_(i, 1.03, w, m_)
    h, w_ = bague_(39, 1.0, 2.2, "fer_")
    bague_(38, .90, 1.0, "guede_l2")
    q = tu([P[-1] - d * 6, P[-1] - d * .2], [7, 14.6], 28, "creux_")                    # l'interieur du pavillon
    b.append(q)
    for s in (0,):                                                                 # courroie
        b += [tu([P[13] + (0, -6, 5), (-12, -8, 26), (6, -8, 30), P[29] + (0, -9, 9)], [1.5, 1.7, 1.7, 1.5], 7, "cuirh", 20)]
    pose(b, (-6, 0, -9), (0, 0, 0), 1.08)
    vue(56, 34, 4, 0)
    lampe(1.1)
    im = photo(b)
    T = Toile()
    c = proj([P[-1] * 1.08 + (-6, 0, -9)])[0]
    nuit(T, tuple(c), 1.6, 7, "rayons")
    a = math.degrees(math.atan2(d[2], d[0]))
    for i, R in enumerate((.30, .50, .72, .96, 1.24)):                             # ondes du cri
        arc(T, tuple(c - u_(a) * .06), R, a - 62, a + 62, .11, GUEDE_, 1.0, 0, 3 + i, 1.0 - .12 * i, 1.8, .85, .8)
        arc(T, tuple(c - u_(a) * .06), R, a + 62, a - 62, .07, GUEDE_, 1.0, 0, 13 + i, .7 - .1 * i, 1.2, .7, .8)
    rayons(T, c, (.4, 1.3, 2.7), 1.2, 4, 6, 1.2)
    sujet(T, im, G_, D_, 1.35, .95, 1.35)
    halo(T, c, .30, (.4, 1.3, 2.6), .9, 1.6)
    halo(T, c, .10, (2.6, 2.9, 3), 1.1, 1.8)
    etincelles(T, 46, tuple(c), 1.1, GUEDE_, 6, a, .55, .006, .10, 2.3)
    fini(T, "p61_3")


if __name__ == "__main__":
    lancer(dict(zip("P0123", (p, a0, a1, a2, a3))), 61, "sorts_p61")
