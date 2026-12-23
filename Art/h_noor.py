"""Noor, la Lame des Mirages : assassin de Sahr-Vey, voile de sable et deux lames courbes de verre dore (voir CHAMPIONS_60.md, 51).

Lancer : pool.ps1 'h_noor:croquis51' | 'h_noor:champion51' | 'h_noor:arme51'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from lot50 import *

brancher(sys.modules[__name__])
_coque = bd._coque
SQUELETTE = "Quinn"

TEINT = (.375, .205, .125)
SAFRAN = (1.0, .70, .12)
CHEVEUX, REFLET = A3(.040, .024, .022), A3(.150, .085, .060)


# ------------------------------------------------------------------ Matieres
def matieres_():
    matieres()
    mk("verre_d", (.640, .270, .030), .10, .25, lo=.40, hi=1.9, edge=2.4, scale=.05, ao=4, bump=.0, cavity=.7, genre=None)
    mk("verre_f", (.900, .560, .170), .08, .15, lo=.60, hi=1.5, edge=2.4, scale=.05, ao=3, bump=.0, cavity=.5, genre=None)
    acier_("or_n", (.560, .330, .095), rough=.26, lo=.55, hi=1.45)
    acier_("acier_n", (.055, .045, .050), rough=.34)
    braise_("safran_a", (1.0, .40, .020))
    braise_("safran_b", (1.0, .66, .14))
    mk("cuir_n", (.095, .042, .028), .55, 0.0, lo=.6, hi=1.8, edge=1.6, scale=.08, ao=4, bump=.08, cavity=.9, genre=None)
    mk("soie_n", (.660, .255, .018), .55, 0.0, lo=.55, hi=1.6, edge=1.0, scale=.06, ao=5, bump=.03, cavity=.9, genre=None)
    for n, c in (("verre_d", (.78, .42, .09)), ("verre_f", (.98, .74, .34)), ("or_n", (.66, .46, .18)), ("acier_n", (.12, .10, .11)), ("safran_a", (1, .60, .10)), ("safran_b", (1, .82, .35)), ("soie_n", (.82, .40, .06))):
        M[n].diffuse_color = (*c, 1)


# ------------------------------------------------------------------ L'arme
def lame_mirage():
    """Sabre court de verre : le desert fondu par la foudre, taille en facettes, monture d'or noir, garde en soleil couche."""
    L = []
    # Poignee, anneau, gland de soie
    poignee(L, -10.5, 9.5, 1.75, "cuir_n", "or_n", 1.4, .85)
    bagues(L, [(-11.6, 1.2, 2.7), (10.6, 1.2, 2.8)], "or_n")
    a = np.linspace(-.35, TAU - 1.1, 24)
    L.append(net(tube(np.stack([0 * a, np.sin(a) * 4.0 + .6, -16.6 + np.cos(a) * 4.0], 1), np.interp(np.linspace(0, 1, 24), [0, .2, .8, 1], [1.05, 1.0, .8, .25]), 7, M["or_n"]), 24))
    L += [net(x, 20) for s in (1, -1) for x in cabochon((s * .9, .4, -12.6), 1.2, 1.2, "safran_b", "or_n", (s, 0, 0), .6, 10, .4)]
    c = A3(0, 1.0, -20.6)
    L.append(net(H.blob(tuple(c), (1.1, 1.1, 1.0), "or_n", sub=2), 22))
    for i in range(7):                                                            # gland
        b = i * TAU / 7
        L.append(net(tube([c, c + (math.cos(b) * .9, math.sin(b) * .9 + .4, -2.2), c + (math.cos(b) * 1.3, math.sin(b) * 1.3 + 1.2, -8.2 - (i % 3))], [.55, .62, .22], 5, M["soie_n"]), 22))
    # Garde : demi-soleil, rayons vers la lame
    L += tranche([(0, -10.5, 15.5), (0, -6.0, 12.6), (0, 0, 11.8), (0, 6.0, 12.6), (0, 11.5, 17.0)], [(0, .2), (.3, 1.6), (.5, 2.2), (.7, 1.6), (1, .2)], [(0, .2), (.3, 1.3), (.5, 1.7), (.7, 1.3), (1, .2)], [(0, .5), (.5, 1.9), (1, .5)], [(-1, .3, "or_n"), (-.3, 1.0, "acier_n"), (.3, 1.0, "or_n"), (1, .3, None)], 26, angle=20)
    for i, (y, l) in enumerate(((-6.4, 5.0), (-3.6, 7.2), (3.6, 7.2), (6.4, 5.2))):
        L.append(net(pointe([(0, y * .8, 13.0), (0, y * .95, 13.0 + l * .6), (0, y * 1.05, 13.0 + l)], .85, .04, "or_n", 7, 5, None, [1, .7, .03]), 16))
    for s in (1, -1):
        L += [net(x, 20) for x in cabochon((s * 2.0, 0, 13.0), 2.1, 2.1, "safran_a", "or_n", (s, 0, 0), .8, 12, .5)]
    # Lame : tranchant pale, ventre d'ambre, dos sombre cercle d'or
    C = [(0, 0, 14), (0, -.6, 32), (0, 1.2, 54), (0, 8.0, 76), (0, 20.5, 95), (0, 37.0, 108)]
    ext = [(0, 3.4), (.10, 3.8), (.38, 6.0), (.62, 9.0), (.78, 8.8), (.92, 4.4), (1, 0)]      # cote convexe, celui qui coupe
    dos = [(0, 2.8), (.35, 3.2), (.62, 3.7), (.85, 2.4), (1, 0)]
    q = tranche(C, dos, ext, [(0, 1.7), (.5, 1.5), (.85, 1.0), (1, .08)],
                [(-1, 0, "verre_f"), (-.70, .46, "verre_d"), (-.34, 1.0, "verre_f"), (-.22, 1.04, "verre_d"), (.10, .80, "safran_a"), (.24, .80, "acier_n"), (.62, 1.0, "or_n"), (.84, .86, "or_n"), (1, .30, None)], 60, angle=12)
    L += q
    S = spline(C, 90)
    T = unit(np.gradient(S, axis=0))
    N = np.cross(T, (1, 0, 0))
    X = lambda i: float(np.interp(i / 89, [0, .5, .85, 1], [1.7, 1.5, 1.0, .08]))
    for i, (i0, l, w) in enumerate(((17, 10.0, 1.35), (30, 10.0, 1.6), (43, 9.6, 1.9), (56, 9.0, 1.9), (68, 7.4, 1.4))):       # taille en ecailles sur le ventre de verre
        for s in (1, -1):
            p = S[i0] + N[i0] * -2.0 * np.interp(i0 / 89, [0, .6, 1], [.9, 2.3, .8])
            e = X(i0) * .92
            V = [p - T[i0] * l * .5 + (s * e * .75, 0, 0), p + N[i0] * w * 1.4 + (s * e * .9, 0, 0), p + T[i0] * l * .5 + (s * e * .75, 0, 0), p - N[i0] * w * 1.7 + (s * e * .55, 0, 0), p + (s * (e + .36), 0, 0)]
            f = [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)]
            m_ = mesh("facette", np.array(V), f if s > 0 else [g[::-1] for g in f], M["verre_f"])
            if (getN(m_)[4] @ A3(s, 0, 0)) < 0:
                m_.data.flip_normals()
            L.append(net(m_, 6))
    for i0 in (22, 38, 54, 68):                                                   # griffes d'or qui tiennent le verre au dos
        for s in (1, -1):
            k_ = X(i0)
            L.append(net(pointe([S[i0] + N[i0] * 1.5 + (s * k_ * 1.0, 0, 0), S[i0] + N[i0] * .1 + (s * k_ * 1.25, 0, 0), S[i0] - N[i0] * 2.2 + (s * k_ * 1.0, 0, 0)], .62, .05, "or_n", 7, 5, None, [1, .8, .05]), 16))
    g = np.random.default_rng(4)
    for i in range(9):                                                            # bulles prises dans le verre
        i0 = int(g.integers(14, 72))
        s = 1 if i % 2 else -1
        L.append(net(H.blob(tuple(S[i0] - N[i0] * g.uniform(.6, 2.6) + (s * X(i0) * .92, 0, 0)), (.52,) * 3, "safran_b", sub=1), 0))
    for i, (y, z, a, l, r) in enumerate(((2.6, 15.0, .16, 21, 1.9), (4.2, 14.5, .50, 14, 1.5), (3.4, 14.5, .30, 17, 1.4), (-3.4, 14.5, -.30, 13, 1.4), (-4.6, 14.0, -.62, 8.5, 1.1), (5.6, 14.0, .85, 8.5, 1.1))):       # le verre brut de la foudre, encore pris dans la garde
        L.append(cristal_((.5 * (-1) ** i, y, z), (.05 * (-1) ** i, math.sin(a), math.cos(a)), l, r, ("verre_d", "verre_f", "safran_a")[i % 3], 6, 40 + i))
    return L


arme_seule = lame_mirage


# ------------------------------------------------------------------ La tete
def voile(v):
    """Voile court : il tombe du nez, tendu d'une oreille a l'autre, bord brode et sequins."""
    C0 = E0 + A3(0, 2.0, 0)
    n, m = 14, 41
    w, u = np.linspace(0, 1, n)[:, None], np.linspace(-1, 1, m)[None]
    TH = u * 1.62
    zt = -1.75 + 1.1 * np.abs(u) ** 1.6 - .9 * np.exp(-(u / .10) ** 2) * 0
    zb = -13.6 + 6.4 * np.abs(u) ** 1.4 + .7 * np.sin(u * 9)
    Z = zt + (zb - zt) * w
    G = enroule(v, v.nu, tuple(C0 - (0, 0, 20)), tuple(C0 + (0, 0, 10)), TH, np.clip((Z + 20) / 30, .28, 1), .35, 18, .8)
    R = np.linalg.norm((G - C0)[..., :2], axis=2)
    R0 = R[:3].max(0)
    for _ in range(3):
        R0 = np.convolve(np.pad(R0, 1, mode="edge"), (.25, .5, .25), "valid")
    R0 = np.maximum(R0, R[:4].max(0)) + .45 * np.exp(-(u[0] / .22) ** 2) + .15
    surf = np.where(Z > -7.5, R, 0)                                              # la joue et le menton, jamais l epaule
    R = np.maximum(R0 * (1 - .13 * w ** 1.2 * (1 - np.exp(-(u / .5) ** 2) * .4)), surf + .30) + .40 * w + .75 * pli(TH * 9 + 1.2 * np.sin(TH * 3) + w * .8) * (.06 + w) * (1 - .55 * np.exp(-(u / .16) ** 2)) + .42 * pli(w * 11 - 5.0 * u ** 2 + .8 * u) * np.sin(PI * np.clip(w * 1.1, 0, 1)) * (1 - np.abs(u) ** 3)
    G = np.stack([np.sin(TH) * R, C0[1] - np.cos(TH) * R, C0[2] + np.broadcast_to(Z, R.shape)], 2)
    o = [coque(G, "voile", "voile_b", tuple(C0), .22, .55, .10, .08, 0, 46, 14, False, (1, 1, 0, 0), True, angle=26)]
    P = G[0] + unit((G[0] - C0) * (1, 1, 0)) * .32
    o.append(net(tube(P, .17, 5, M["or_n"]), 24))
    for j_ in range(2, m - 2, 2):                                                 # sequins
        p = G[-1, j_] + unit((G[-1, j_] - C0) * (1, 1, 0)) * .30
        n_ = unit((G[-1, j_] - C0) * (1, 1, 0))
        o.append(tournage(p - (0, 0, .75), [(0, -.08), (.62, -.08), (.62, .10), (0, .16)], "or_n", 8, tuple(n_), 18))
    for s in (1, -1):                                                             # chainette jusqu'a l'oreille
        j_ = 0 if s < 0 else -1
        o += chaine_([G[0, j_], E0 + A3(s * 8.0, 2.6, .6), E0 + A3(s * 8.3, 4.4, -.2)], .30, "or_n", .7, 4, 7)
    return o


def tete(k):
    v, T = tete4(k, TEINT, dict(menton=(0, -.05, .30), menton2=(-.75, .05, .30), angle=(-.85, .10, .50), joue=(-.40, .25, .15), pommette=(.22, -.28, .38), tempe=(-.10, .05, 0), nez=(0, -.40, -.20), base_nez=(-.05, -.05, -.05), aile=(-.32, .10, .02), racine=(-.10, -.55, .15), bouche=(-.10, 0, .25), levre=(0, -.30, .30), arcade=(-.05, .30, .40), coin_ext=(.34, 0, .34), coin_int=(-.08, -.05, -.12), front=(0, .05, .60)), 10500, 1.02,
                 iris=(.62, .30, .05), sourcil=(.030, .018, .016), levres=(.330, .110, .085), fard=(.020, .012, .016), cils=True, fronce=.28, epais=1.10, regard=(0, .02),
                 marques=[([(4.6, .05), (5.8, .55), (7.0, 1.35)], [.16, .13, .01], (.016, .010, .012), .95, True), ([(3.3, -.80), (3.35, -1.7), (3.25, -2.9)], [.10, .09, .01], (.016, .010, .012), .9, True),
                          ([(0, 1.9), (0, 2.5)], [.11, .11], (1.0, .62, .16), .95, False), ([(0, 3.0), (0, 3.4)], [.09, .09], (1.0, .62, .16), .95, False), ([(0, 3.9), (0, 4.15)], [.07, .07], (1.0, .62, .16), .95, False),
                          ([(5.0, -1.4), (5.05, -1.42)], [.11, .11], (1.0, .62, .16), .95, True), ([(5.7, -1.0), (5.75, -1.02)], [.09, .09], (1.0, .62, .16), .95, True), ([(6.3, -.45), (6.35, -.47)], [.07, .07], (1.0, .62, .16), .95, True)])
    cap = v.nu - 1.35
    T.append(tag(tailler(crane_cheveux(v, CHEVEUX, 6.6, 2.2, -7.2, .7, 0, 4.5, gonfle=.7), 2.2, .7), "head"))
    L = []
    for s in (1, -1):                                                             # raie au milieu, bandeaux tires vers la nuque
        for i in range(6):
            x = .05 + .13 * i
            L.append([(s * x, -.62 + .10 * i, .82 - .05 * i), (s * (x + .34), -.25 + .08 * i, .72 - .12 * i), (s * (x * .5 + .72), .45, .20 - .10 * i), (s * .42, .98, -.30 - .06 * i), (s * .12, 1.0, -.55)])
        for i in range(3):
            L.append([(s * .92, -.42 + .16 * i, .30 - .10 * i), (s * .97, .15 + .1 * i, .02 - .12 * i), (s * .70, .75, -.30 - .1 * i), (s * .20, 1.0, -.56)])
    for i in range(5):
        x = -.4 + .2 * i
        L.append([(x * .5, -.1, 1.0), (x * 1.1, .55, .8), (x, .95, .2), (x * .3, 1.0, -.5)])
    T += peignees(v, cap, L, CHEVEUX * 1.3, REFLET, 1.5, 4, l0=.0, l1=.7, larg=(.2, .9, 1.05, .9, .25), ep=.40)
    for s, dx, l in ((1, 0, 12.5), (-1, .5, 8.5)):                                # meches libres le long du visage
        T.append(tag(meche4([e0(s * 2.2, -6.6, 7.6), e0(s * (6.6 + dx), -5.6, 5.4), e0(s * (8.3 + dx), -4.0, 0), e0(s * (8.0 + dx), -4.6, 4.5 - l)], .75, CHEVEUX * 1.4, REFLET, 11, (.4, 1, .9, .6, .03), ep=.5), "head"))
    # Bandeaux de soie croises, larme de verre au front
    def tour_t(h0, av, ar, w, off):
        a = np.linspace(0, TAU, 60, endpoint=False)
        G = np.array([[sur_crane(v, cap, [(math.sin(q), -math.cos(q), h0 + av * max(0, math.cos(q)) ** 2 + ar * max(0, -math.cos(q)) ** 1.3 + d)] * 2, off, off, n=2)[0] for q in a] for d in np.linspace(w, -w, 5)])
        return coque(G, "safran", "safran_f", tuple(E0 + (0, 2, 3)), .42, .30, .14, .10, -.2, 60, 5, True, (1, 1, 0, 0), angle=24)
    T += [tag(tour_t(.56, -.02, -.52, .075, .55), "head"), tag(tour_t(.44, .16, -.36, .065, .85), "head")]
    c = sur_crane(v, cap, [(0, -1, .54)] * 2, 1.7, 1.7, n=2)[0]
    T += tags([net(x, 14) for x in cabochon(tuple(c), 1.05, 1.45, "safran_b", "or_n", (0, -1, .35), .8, 10, .32)] + [net(pointe([c + (0, -.2, -1.6), c + (0, -.6, -2.6), c + (0, -.5, -3.6)], .42, .04, "or_n", 6, 5), 16)], "head")
    for s in (1, -1):
        for i in range(5):                                                        # sequins du bandeau
            a = s * (.30 + .20 * i)
            p = sur_crane(v, cap, [(math.sin(a), -math.cos(a), .30 + .12 * math.cos(a) ** 2)] * 2, .95, .95, n=2)[0]
            T.append(tag(tournage(p, [(0, -.08), (.66, -.08), (.66, .12), (0, .18)], "or_n", 9, tuple(unit((p - E0) * (1, 1, .1))), 18), "head"))
        p = e0(s * 8.5, 3.6, -2.4)                                                # boucles d'oreilles
        T += tags([anneau_(p - (0, 0, 1.2), (0, 1, 0), (0, 0, 1), 1.5, .20, "or_n", 17, 5), net(H.blob(tuple(p - (0, 0, 3.1)), (.48, .48, .62), "safran_b", sub=2), 0)], "head")
    T += tags(voile(v), "head")
    log("tete")
    return v, T


def fiole(c, d, n, h=7.6, r=1.75, plein="safran_a"):
    """Fiole de fumee : verre ventru, bouchon, collier d'or, brides de cuir."""
    c, d, n = np.asarray(c, float), unit(d), unit(n)
    w = np.cross(d, n)
    L = [tournage(c, [(0, -h * .50), (r * .85, -h * .49), (r * 1.02, -h * .36), (r, h * .02), (r * .80, h * .20), (r * .46, h * .30), (r * .46, h * .40)], plein, 12, tuple(d), 20),
         tournage(c, [(r * .46, h * .36), (r * .66, h * .37), (r * .66, h * .44), (r * .46, h * .45)], "or_n", 10, tuple(d), 20), tournage(c, [(r * .50, h * .44), (r * .44, h * .62), (0, h * .64)], "bois", 8, tuple(d), 20),
         tournage(c, [(r * 1.0, -h * .50), (r * 1.18, -h * .47), (r * 1.18, -h * .22), (r * 1.02, -h * .20)], "cuir_n", 12, tuple(d), 20)]
    for s in (1, -1):
        L.append(net(tube([c + n * r * 1.05 + w * s * r * .5 - d * h * .22, c + n * r * 1.12 + w * s * r * .35 + d * h * .10, c + n * r * .8 + w * s * r * .1 + d * h * .36], .16, 4, M["or_n"]), 22))
    return L


# ------------------------------------------------------------------ Le champion
def dessins():
    x, y, pl = plan2()
    r = np.hypot(x, y - .06)
    L = [pl(np.maximum(np.abs(r - .30) - .035, -y + .06)), pl(np.maximum(r - .20, -y + .06))]
    for i in range(9):
        a = PI * (i + .5) / 9
        L.append(pl(np.maximum(ligne2(x, y, [(math.cos(a) * .40, .06 + math.sin(a) * .40), (math.cos(a) * (.80 if i % 2 == 0 else .62), .06 + math.sin(a) * (.80 if i % 2 == 0 else .62))], .030), -y + .06)))
    for i in range(6):                                                            # le mirage : le meme soleil, defait en vagues
        yy = -.05 - .14 * i
        L.append(pl(np.maximum(np.abs(y - yy - .035 * np.sin(x * 11 + i * 1.7)) - .030, np.abs(x + .05 * math.sin(i * 2)) - (.86 - .13 * i))))
    motif("mirage", np.max(L, 0))
    x, y, aa = toile_(512, 2.0)
    d = np.minimum(np.abs((x % 1) - .5) + np.abs((y % 1) - .5), 9)
    motif("losanges", np.maximum(np.clip((.035 - np.abs(d - .42)) / aa + .5, 0, 1), np.clip((.10 - d) / aa + .5, 0, 1)))


def champion51():
    reset()
    rig("Quinn")
    dessins()
    taches("usure", 6)
    rayures("raies", ((.18, .030), (.5, .10), (.82, .030)))
    mats3(ivoire=S_((.560, .480, .365), lo=.66, hi=1.30), safran=S_((.700, .275, .018), lo=.55, hi=1.55), safran_f=S_((.330, .110, .014)), voile=S_((.560, .425, .270), lo=.70, hi=1.30), voile_b=S_((.680, .270, .020)), saroual=S_((.082, .048, .060)), bande=S_((.430, .345, .240)), fil=S_((.690, .290, .030)),
          cuirb=CUIR_((.150, .066, .036)), botte=CUIR_((.110, .050, .034)))
    matieres_()
    brode("ivoire", "usure", 24.0, (.430, .335, .225), None, .0, .45)
    brode("ivoire", "losanges", 4.2, (.690, .280, .025), (1.5, 5.7), .0, .9)
    brode("saroual", "raies", 5.0, (.190, .095, .060), None, .0, .85)
    brode("saroual", "usure", 20.0, (.050, .028, .038), None, .0, .5)
    brode("safran", "usure", 22.0, (.520, .165, .012), None, .0, .55)
    brode("bande", "usure", 9.0, (.290, .215, .140), None, .0, .6)
    bd.PLANS.clear()
    bd.PLANS.update(ivoire=5.5, safran=5.5, saroual=6.0, cuirb=5.0, botte=4.5)
    o = []
    k = Chair(o, "femme", {"chest": .92, "neck": .94, "spine": .90, "upper": .92, "fore": .94, "mi": .95, "thigh": .95, "shin": .94})
    carrure(k, 1.8, 1.04)
    v, T = tete(k)
    tv, D = k.vt, k.T
    # Veste d'archere croisee, ivoire double de safran ; son soleil et son mirage dans le dos
    sur = lambda z: np.interp(z, [68, 88, 104, 118, 134, 146, 150], [-.95, -.86, -.80, -.42, .02, .42, .52])
    sous = lambda z: np.interp(z, [68, 88, 104, 118, 134, 146, 150], [.55, .62, .74, .40, -.05, -.44, -.52])
    pointes = lambda u: 15.0 * np.abs(np.sin(PI * (u * 3 + .06))) ** 1.6 - 5
    q, G = croisee(D, tv, 150.0, 66.0, sur, sous, "ivoire", "safran", "safran", 1.5, (8.4, 10.8), 8, 2.1, pointes, taille=101.0, seed=6, bord=1.5, dessus=1.3, fil=(.7, .35))
    o.append(q)
    z_ = (150 - 131.0) / 84.0
    a0, b0 = float(sur(131)), TAU + float(sous(131))
    centre_sur("ivoire", "mirage", G, (PI + .42 - a0) / (b0 - a0), z_, 22.0, (.700, .255, .016))
    o.append(tag(peau_torse(k, "voile", 118, 149.5, 9, 3, .5, .3), "auto"))
    for u_ in ((PI - 1.15 - a0) / (b0 - a0), (PI + 1.15 - a0) / (b0 - a0)):          # coutures du dos
        P = bil(G, np.full((1, 18), u_), np.linspace(.10, .55, 18)[None])[0]
        nn = lambda p: (p - (0, -1.0, p[2])) * (1, 1, 0)
        o.append(tirets(P + unit((P - (0, -1.0, 0)) * (1, 1, 0)) * .75, nn, "fil", 1.9, 1.1, .16, t="auto"))
    # Echarpe : deux tours, deux longues queues de mirage
    o += echarpe([(147.2, 11.6, 2.5, 2.2), (150.4, 9.2, 2.5, -1.2), (153.4, 7.7, 2.0, .8)], "safran", 6)
    q, pt = baudrier(tv, D, (0.5, -1.0, 121), (.60, 0, 1.0), 1.5, 3.4, "cuirb", "or_n")
    o.append(q)
    for a_ in (-.95, -.35, .30, .95):
        p_, d_, _ = pt(a_, .5)
        o += tags([net(q_, 18) for q_ in cabochon(tuple(p_ + d_ * .3), 1.1, 1.1, "verre_f", "or_n", tuple(d_), .7, 10, .3)], "auto")
    dt = dechire(9, 3, (0, 5), 2)
    for P, W, sd in (([(5.5, 8.5, 151), (11.5, 15.0, 144), (19.0, 21.0, 124), (26.0, 28.0, 100), (29.0, 37.0, 76), (39.0, 46.0, 56)], (3.2, 4.8, 6.6, 8.0, 8.6, 7.6), 1), ([(1.0, 9.5, 150), (3.0, 15.5, 141), (8.0, 21.0, 124), (11.0, 27.0, 104), (9.0, 33.0, 88), (14.0, 41.0, 74)], (3.0, 4.2, 5.4, 6.2, 6.4, 5.6), 4)):
        q, bas_ = drape(P, W, (0, -60, 110), "safran", "safran_f", "safran", 7, 1.7, sd, .45, .7, 30, 21, "cape", (0, 1, 1, 1), wave=lambda V: .75 * np.clip((146 - V[:, 2]) / 95, 0, 1) ** 1.3, ourlet=lambda x: dt(x) * .8)
        o.append(q)
        for p in bas_[1:-1:3]:                                                    # perles de verre au bout
            o.append(tag(cristal_(p + (0, 0, 1.0), (0, .25, -1), 4.2, .62, "verre_f", 5, int(abs(p[0] * 7))), "cape", .72))
    # Tresse sur l'epaule gauche
    P = [e0(1.0, 9.0, -6.0), A3(7.5, 8.6, 157.5), A3(12.5, 2.5, 153.6)] + [tv.onto(D, [(x, 0, z)], (0, -1, 0), 4.6)[0] for x, z in ((11.4, 144), (9.6, 134), (9.0, 124), (8.4, 115))]
    T += tresse(P, 1.75, CHEVEUX * 1.3, REFLET, pas=2.4, seed=3, fin=.45, t="hair")
    S = spline(P, 40)
    for i in (17, 25, 33, 38):
        d = unit(S[min(i + 1, 39)] - S[i - 1])
        T.append(tag(bague_(S[i], [(1.3, -.7), (1.85, -.55), (1.85, .55), (1.3, .7), (1.3, -.7)], "or_n", 14, tuple(d), 20), "hair"))
    d = unit(S[-1] - S[-3])
    T.append(tag(meche4([S[-1] - d, S[-1] + d * 2.5, S[-1] + d * 6.5], 1.25, CHEVEUX * 1.3, REFLET, 7, (.6, 1.1, .8, .05), dehors=(0, -1, 0), ep=.9), "hair"))
    # Epaule gauche : la foudre a vitrifie le sable, le verre a pousse
    q = k.vb
    R_ = np.maximum(np.hypot((q.X - k.a[0] - 1.2) / 7.4, (q.Y - k.a[1]) / 6.8) * 6.8 - 6.8, k.a[2] - 3.6 - q.Z)
    k.membre(tailler(plaque(q, k.A, 1.9, 3.1, R_, "cuirb", 1500, .4), 3.6, .7), "pad_l", "l")
    g = np.random.default_rng(9)
    S0 = k.a + A3(1.0, 0, 1.0)
    for i in range(17):
        th = g.uniform(-2.4, 2.4) if i > 5 else (-1.9, -1.0, -.2, .7, 1.5, 2.3)[i]
        el = g.uniform(.25, 1.25) if i > 5 else (.55, .85, 1.1, .9, .7, .45)[i]
        d = unit(A3(math.cos(th) * math.cos(el) * 1.0 + .35, math.sin(th) * math.cos(el), math.sin(el)))
        l = (6.0 + 5.5 * g.uniform(0, 1)) if i > 5 else (11, 14, 17.5, 15, 12.5, 9.5)[i]
        k.membre(cristal_(S0 + d * 5.4, d, l, 1.0 + l * .085, ("verre_d", "verre_f", "verre_d")[i % 3], 6, i + 20), "pad_l", "l")
    k.membre(net(H.blob(tuple(S0 + (1.6, -.6, 7.2)), (2.3, 2.3, 1.6), "safran_a", sub=2), 0), "pad_l", "l")
    # Manche gauche longue, evasee ; bras droit : manche courte, bandes, garde d'archere
    k.membre(fourreau(k.b, k.a, (-.10, 1.12), ([-.10, .25, .60, .88, 1.02, 1.12], [6.6, 6.7, 7.0, 7.0, 6.0, 3.4]), "ivoire", None, 4, .7, 22, 40, fronce=((.02, .10, 44, .8), (.55, .1, 34, .5)), seed=6, nv=18), "auto", "l")
    k.membre(fourreau(k.c, k.b, (.02, 1.10), ([.02, .10, .45, .80, 1.10], [9.2, 8.6, 7.0, 6.7, 6.3]), "ivoire", "safran", 5, .9, 24, 44, .5, 1.5, (1, 0), ((.92, .10, 44, .8),), seed=8, dos=True, nv=20), "lowerarm_l", "l")
    k.membre(gaine(k.vb, k.A, k.c, k.b, (.00, .40), .7, "bande", None, 0, 0, ((.2, .3, 60, .4),), 14, 30, .4, nv=8, far=16), "lowerarm_l", "l")
    k.membre(fourreau(k.b, k.a, (.42, 1.14), ([.42, .60, .85, 1.02, 1.14], [7.8, 7.4, 7.2, 6.4, 3.4]), "ivoire", "safran", 5, .7, 18, 40, .5, 1.3, (1, 0), seed=5, dos=True, nv=14), "auto", "r")
    PEAU = TEINT
    o.append(chair_(k, BRAS + AVANT, lambda p: (p[:, 0] < 0) & (np.abs(p[:, 0]) < 60), PEAU, "bras", .20))
    for q in bandage(k.vb, k.A, k.b, k.a, -.05, .32, 5, 1.5, "bande", .35, 4):
        k.membre(q, "upperarm_l", "r")
    k.membre(gaine(k.vb, k.A, k.c, k.b, (.12, .82), ([.12, .45, .82], [.9, 1.1, 1.3]), "cuirb", "or_n", 0, 0, (), 14, 34, .6, .6, (1, 1), nv=9, far=16), "lowerarm_l", "r")
    dg, fg, lg = repere(k.c, k.b)
    n_ = A3(.62, -.30, .70)
    n_ = unit(n_ - dg * (n_ @ dg))
    TH0 = math.atan2(n_ @ lg, n_ @ fg)
    for i, (t0, t1, la) in enumerate(((.16, .46, .62), (.40, .78, .72))):          # ecailles de verre sur la garde
        def ec(u, w, t0=t0, t1=t1, la=la):
            x = u * 2 - 1
            return TH0 + x * la * (1 - .45 * w ** 2), t0 + (t1 - t0) * (w - .16 * np.abs(x) ** 1.5 * (1 - w) * 0)
        U, W_ = np.meshgrid(np.linspace(0, 1, 11), np.linspace(0, 1, 8))
        th, tt = ec(U, W_)
        G_ = enroule(k.vb, k.A, k.c, k.b, th, tt, 1.9 + .5 * i + .5 * np.cos((U * 2 - 1) * 1.4), 16, .6)
        k.membre(coque(G_, "verre_d", "or_n", tuple((k.c + k.b) / 2), .7, .5, .25, .14, -.6, 11, 8, False, (1, 1, 1, 1), angle=12), "lowerarm_l", "r")
    for t in (.22, .72):
        anneau_membre(k, k.vb, k.A, k.c, k.b, t, .7, 1.7, "cuir_n", None, .5, .3, "lowerarm_l", "r", 28, far=16)
    o += [main_(k, -1, "chair", PEAU, 0, .55), poing_g(k, "chair", PEAU, 0, .55)]
    # Large ceinture de soie, ceinture basse aux fioles
    obi(k, 103.0, 5.0, "safran", "safran_f", 3.0, .8, "belly", 64, plis=3)
    o.append(bague(tv, D, 103.0, .9, .3, .5, "cuirb", None, 4.2, .6, t="belly"))
    p = tv.onto(D, [(-1.0, 0, 103.0)], (0, -1, 0), 5.4)[0]
    o += tags([net(x, 14) for x in cabochon(tuple(p), 2.5, 2.5, "safran_b", "or_n", (0, -1, 0), .9, 12, .5)] + [net(pointe([p + (math.sin(b) * 2.9, -.1, math.cos(b) * 2.9), p + (math.sin(b) * 4.6, .3, math.cos(b) * 4.6)], .62, .04, "or_n", 5, 5), 14) for b in np.arange(8) * TAU / 8], "belly")
    # bas de la veste a 101 : la ceinture basse suit l'evasement des basques
    ev = lambda th: 3.2 + 2.0 * (.5 - .5 * math.cos(th))
    TH = np.linspace(-PI, PI, 72, endpoint=False)[None]
    zl = lambda th: 93.5 + 2.2 * np.sin(th + .5)
    Zl = zl(TH) + np.linspace(1.5, -1.5, 5)[:, None]
    G3 = enroule(tv, D, (0, -1, 70), (0, -1, 170), TH, (np.maximum(Zl, 95) - 70) / 100, 34 * 0 + 4.8 + 1.6 * (.5 - .5 * np.cos(TH)), 34, 2.0, True)
    G3[..., 2] = np.broadcast_to(Zl, TH.shape if TH.shape == Zl.shape else (5, 72))
    o.append(tag(coque(G3, "cuirb", "or_n", (0, -1, 94), .7, .4, .18, .12, -.6, 72, 4, True, (1, 1, 0, 0), angle=26), "pelvis"))
    for i, (th, h, pl_) in enumerate(((-1.45, 8.0, "safran_a"), (-1.02, 6.8, "verre_f"), (-.62, 8.4, "safran_a"), (.42, 7.0, "safran_b"), (.82, 8.6, "safran_a"), (1.24, 7.2, "verre_f"), (1.66, 8.0, "safran_a"), (2.35, 7.0, "safran_b"), (-2.3, 7.4, "safran_a"))):
        j_ = int(round((th + PI) / TAU * 72)) % 72
        p = G3[2, j_]
        n = unit((p - (0, -1, p[2])) * (1, 1, 0))
        o += tags(fiole(p + n * 2.5 + (0, 0, -1.4), n * .10 + A3(0, 0, 1), n, h, 1.75 + .1 * (i % 2), pl_), "pelvis", .06)
        o.append(tag(poutre([p + n * .9 + (0, 0, 1.3), p + n * 3.9 + (0, 0, .7), p + n * 4.5 + (0, 0, -1.4)], [1.1, 1.15, 1.0], [.22], "cuir_n", tuple(n), 4, 8, 6, 20), "pelvis", .06))
    # Pan de soie sur la hanche droite
    f = lambda u, w: (-13.5 - 3.0 * w + (u * 2 - 1) * (3.0 + 2.2 * w), -15.2 - 3.6 * np.sin(w * 1.8) + .9 * pli(u * 9 + 2 * w) * (.3 + w), 101 - 43 * w - 5 * np.abs(u * 2 - 1) * w)
    o.append(pan(f, "safran", "safran_f", 20, 13, .4, .6, (0, 30, 80), "skirt", .4, (0, 1, 1, 1), None, None, 12, 18))
    # Deux fourreaux courbes croises aux reins
    for s in (1, -1):
        P = [(s * 24.0, 9.0, 113.0), (s * 12.0, 18.5, 106.0), (-s * 2.5, 23.5 + s * 1.2, 96.0), (-s * 16.0, 25.5, 82.0), (-s * 28.0, 25.0, 65.0)]
        S_1 = spline(P, 26)
        F_1 = tranche(P, [(0, 3.9), (.6, 4.6), (1, 1.4)], [(0, 3.9), (.6, 4.6), (1, 1.4)], [(0, 1.7), (1, .9)], [(-1, .4, "or_n"), (-.75, .95, "cuir_n"), (.75, .95, "or_n"), (1, .4, None)], 26, (0, 1, .35), 18)
        for t0 in (2, 9, 17, 23):
            i = t0
            d = unit(S_1[i + 1] - S_1[i - 1])
            F_1 += tranche([S_1[i] - d * .8, S_1[i] + d * .8], 4.9 if t0 < 20 else 3.3, 4.9 if t0 < 20 else 3.3, 2.1, [(-1, .7, "or_n"), (0, 1, "or_n"), (1, .7, None)], 3, (0, 1, .35), 18)
        o += tags(F_1, "pelvis", .08)
    # Saroual serre a la cheville, galon brode
    A_, B_ = k.p + (0, 0, 9), k.h + (.4, 0, 0)
    jb = fourreau(A_, B_, (0, 1), ([0, .05, .16, .34, .58, .80, 1], [5.4, 6.4, 9.1, 11.3, 11.5, 10.4, 9.0]), "saroual", None, 9, 1.3, 34, 60, fronce=((.06, .07, 40, 1.0), (.28, .1, 26, .8)), seed=3, nv=32)
    for a_ in (1.57, PI - .15, .25):
        k.membre(couture_sur(jb, A_, B_, a_, .10, .93, pas=2.2, l=1.3), "auto")
    pieces_jambe(k, jb, [(.10, 49, 6.2, 7.5, "botte", None, "losange", .06, "r"), (.25, 40, 4.0, 4.6, "bande", None, "carre", .12, "l"), (2.7, 74, 4.4, 5.0, "bande", None, "carre", -.10, "r"), (-2.8, 30, 3.6, 4.4, "botte", None, "carre", .1, "l")], A_, B_)
    k.membre(jb)
    k.membre(fourreau(A_, B_, (-.035, .045), ([-.035, 0, .045], [5.5, 6.0, 6.5]), "safran", "or_n", 0, 0, 6, 34, .6, .4, (1, 1), seed=2, dos=True, nv=5), "calf_l")
    # Bottines souples a pointe, bandes aux chevilles
    F = chausse(k, "botte", "sombre", 15, 0, 1.24)
    semelle(k, F, "sombre", 2.0)
    vj = k.vj
    sangles_nettes(k, F, (11.5, 16.5), "cuir_n", "or_n", .8)
    k.membre(tailler(plaque(vj, F, .1, .9, np.maximum(vj.Y + 12.5 + .30 * vj.Z, 1.2 - vj.Z), "cuirb", 1000, .3), 3.0, .7), "foot_l")
    for q in bandage(vj, F, k.p + (0, 0, -1), k.p + (0, 0, 14), .1, .95, 5, 1.5, "bande", .5, 7, r=16):
        k.membre(q, "calf_l")
    # Cuisse droite : l'eventail, cinq petites lames
    m0 = k.h + (k.g - k.h) * .40
    for t in (.30, .46):
        c_ = k.h + (k.g - k.h) * t
        k.membre(fourreau(c_ - (0, 0, 1.3), c_ + (0, 0, 1.3), (0, 1), ([0, 1], [13.2, 13.3]), "cuirb", None, 0, 0, 4, 36, .6, .3, (0, 0), nv=3), "thigh_l", "r")
    for i in range(5):
        a = -.50 + .25 * i
        d = unit(A3(.93, -.36, 0))
        u = np.cross((0, 0, 1), d)
        b = m0 + d * 13.9 - A3(0, 0, 5.0) + u * (i - 2) * .5
        ax = unit(A3(0, 0, 1) * math.cos(a) + u * math.sin(a))
        L_ = tranche([b + ax * 2, b + ax * 12.5], [(0, 1.0), (.5, 1.25), (1, 0)], [(0, 1.0), (.5, 1.25), (1, 0)], [(0, .4), (1, .05)], [(-1, 0, "verre_f"), (0, 1, "verre_d"), (1, 0, None)], 8, tuple(d), 10)
        L_.append(net(tube([b - ax * 3.5, b + ax * 2.4], [.55, .65], 6, M["or_n"]), 22))
        for q in L_:
            k.membre(q, "thigh_l", "r")
    k.membre(tailler(poutre([m0 + d * 13.6 - (0, 0, 9.5), m0 + d * 13.8 - (0, 0, 5), m0 + d * 13.7 - (0, 0, 1.0)], [1.8, 3.1, 3.7], [1.2, 1.5, 1.3], "cuirb", tuple(d), 4, 12, 6, 20), 2.6, .5), "thigh_l", "r")
    allege(o, ("botte",), .5)
    allege(o, ("ivoire", "safran", "or_n"), .74)
    W = lame_mirage()
    o += [to_hand(q, -1) for q in W]
    o += [to_hand(q, 1) for q in lame_mirage()]
    log("corps")
    return o, T


if __name__ == "__main__":
    principal2(globals())
