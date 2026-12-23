"""Shizue, la Lame Silencieuse : assassin de Tsering, grande robe de laine grise aux manches nouees, clochettes sans battant, sabre a garde carree (voir CHAMPIONS_60.md, 55).

Lancer : pool.ps1 'h_shizue:croquis55' | 'h_shizue:champion55' | 'h_shizue:arme55'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from lot55 import *
from h_hagen import epauliere_

brancher(sys.modules[__name__])
_coque = bd._coque
SQUELETTE = "Quinn"
TEINT = (.500, .290, .195)
GRIS, CLAIR = A3(.150, .155, .172), A3(.520, .530, .560)                          # cheveux gris acier


# ------------------------------------------------------------------ Matieres
def matieres_():
    matieres()
    acier_("acier_s", (.270, .280, .315), rough=.26, lo=.6, hi=1.6)
    acier_("fer_s", (.060, .058, .070), rough=.36)
    acier_("argent_s", (.400, .395, .410), rough=.34, lo=.45, hi=1.6)
    braise_("eclat_b", (1.0, .86, .90))
    mk("laque_s", (.150, .014, .030), .26, .10, lo=.55, hi=1.8, edge=1.8, scale=.05, ao=6, bump=.03, cavity=.85, genre=None)
    for n, c in (("tranchant", (.72, .74, .80)), ("acier_s", (.46, .47, .52)), ("fer_s", (.12, .12, .14)), ("argent_s", (.60, .60, .62)), ("eclat_b", (1, .93, .95)), ("laque_s", (.30, .04, .07))):
        M[n].diffuse_color = (*c, 1)


# ------------------------------------------------------------------ L'arme
def cadre_carre(L, z, h, e, mat, clair, prof=1.25):
    """Garde en cadre carre, ouverte : quatre barres chanfreinees, quatre coins forges."""
    c = [(-h, z - h), (h, z - h), (h, z + h), (-h, z + h)]
    for i in range(4):
        (y0, z0), (y1, z1) = c[i], c[(i + 1) % 4]
        d = unit(A3(0, y1 - y0, z1 - z0))
        n = np.cross(d, (1, 0, 0))
        a, b = A3(0, y0, z0) + d * e * .6, A3(0, y1, z1) - d * e * .6
        L += tranche([a, b], e, e, prof, [(-1, .35, clair), (-.62, 1, mat), (.62, 1, clair), (1, .35, None)], 4, angle=14)
        L.append(tailler(poutre([A3(0, y0, z0) - d * e * 1.15, A3(0, y0, z0) + d * e * 1.15], [e * 1.12], [prof * 1.22], mat, (1, 0, 0), 5, 8, 4, 18), 1.5, .7, 14))
        for s in (1, -1):
            L += [net(q, 16) for q in cabochon((s * prof * 1.2, y0, z0), .62, .62, clair, None, (s, 0, 0), .35, 6)]


def lame_silence():
    """Sabre long, etroit, presque droit : fil pale, gorge blanche, garde en carre vide, gaine de corde bordeaux."""
    L = []
    poignee(L, -17.5, 7.0, 1.62, "bordeaux" if "bordeaux" in M else "cuir", "argent_s", 1.5, .92, True)
    bagues(L, [(-18.4, 1.1, 2.3), (7.6, 1.0, 2.35)], "argent_s", seg=8)
    L.append(tailler(poutre([(0, 0, -19.2), (0, 0, -21.0), (0, 0, -24.0)], [1.9, 2.5, 2.1], [1.6, 2.0, 1.6], "fer_s", (1, 0, 0), 6, 8, 5, 18), 2.0, .7, 14))
    cadre_carre(L, 17.0, 7.6, 1.35, "fer_s", "argent_s")
    # La soie traverse le carre vide ; plaque carree au centre
    L += tranche([(0, 0, 8.5), (0, 0, 25.0)], 1.35, 1.35, 1.0, [(-1, .4, "argent_s"), (-.6, 1, "fer_s"), (.6, 1, "argent_s"), (1, .4, None)], 6, angle=14)
    for s in (1, -1):
        q = tranche([(s * 1.0, -2.5, 17.0), (s * 1.0, 2.5, 17.0)], 2.5, 2.5, .7, [(-1, .3, "argent_s"), (-.70, 1, "laque_s"), (.70, 1, "argent_s"), (1, .3, None)], 4, angle=14)
        L += q
        L += [net(x, 0) for x in cabochon((s * 1.6, 0, 17.0), 1.05, 1.05, "eclat_b", "argent_s", (s, 0, 0), .5, 4, .3)]
    # Talon de lame
    L += tranche([(0, 0, 25.6), (0, 0, 31.5)], [(0, 3.4), (1, 2.5)], [(0, 3.6), (1, 3.0)], [(0, 1.5), (1, 1.15)], [(-1, .3, "argent_s"), (-.72, 1, "fer_s"), (.72, 1, "argent_s"), (1, .3, None)], 5, angle=14)
    # Lame
    C = [(0, 0, 29.0), (0, -.2, 60), (0, 0, 92), (0, 1.0, 118), (0, 1.9, 132)]
    wa = [(0, 2.0), (.10, 1.75), (.80, 1.65), (.96, 1.5), (1, 0)]
    wb = [(0, 2.9), (.05, 2.4), (.70, 2.45), (.88, 2.8), (.94, 1.5), (1, 0)]
    L += tranche(C, wa, wb, [(0, .95), (.8, .75), (1, .05)], [(-1, 0, "tranchant"), (-.40, .80, "acier_s"), (-.26, .62, "eclat_b"), (-.02, .62, "acier_s"), (.10, 1.0, "fer_s"), (.80, 1.0, "acier_s"), (1, .45, None)], 46, angle=12)
    S = spline(C, 90)
    for i in range(12):                                                           # comptes graves sur le dos sombre : les voeux tenus
        k_ = 6 + i * 3 + (i // 4) * 3
        T = unit(S[k_ + 1] - S[k_ - 1])
        for s in (1, -1):
            L.append(net(tube([S[k_] + (s * .93, .45, 0), S[k_] + (s * .93, 1.30, .55 if i % 4 < 3 else -1.6)], [.17, .13], 4, M["argent_s"]), 0))
    # Cordon, clochette sans battant, trois drapeaux de priere
    P = [(0, .6, -23.4), (.4, 3.0, -25.8), (.2, 6.6, -26.4), (0, 9.4, -29.6)]
    L.append(net(tube(spline(P, 12), .34, 5, M["bordeaux" if "bordeaux" in M else "cuir"]), 24))
    L += muette((0, 10.0, -33.0), 2.5, "argent_s", (0, .15, -1))
    S = spline(P, 40)
    for i, (k_, m_) in enumerate(((11, "blanc"), (22, "bordeaux"), (33, "gris_c"))):
        if m_ in M:
            p = S[k_]
            G = np.array([[p + (.35 * math.sin(v * 5 + i), (u - .5) * 3.4 + .5 * v, -.2 - v * (4.4 + .5 * i)) for u in np.linspace(0, 1, 5)] for v in np.linspace(0, 1, 6)])
            L.append(coque(G, m_, None, (-40, 0, -25), .16, .2, .06, .05, 0, 4, 5, False, (0, 0, 0, 0), True, angle=20))
    return L


arme_seule = lame_silence


# ------------------------------------------------------------------ La tete
def queue_haute(B_, L=62.0, seed=5):
    """Queue haute : gerbe qui monte, bascule et tombe droit dans le dos, meches inegales."""
    r = np.random.default_rng(seed)
    T = []
    for i in range(30):
        a = i * 2.39996
        q = math.sqrt((i + .5) / 30)
        x, y = math.cos(a) * q, math.sin(a) * q
        l = L * (1 - .30 * q * r.uniform(.4, 1.2))
        ex, z0 = 1 + .35 * r.uniform(-1, 1), B_[2]
        P = [B_ + (x * 1.6, y * 1.4, 0), B_ + (x * 3.4, 3.6 + y * 2.2, 4.8 + y * -1.0), B_ + (x * 5.0, 8.6 + y * 3.0, 3.2 - y * .8), B_ + (x * 5.4 * ex - 1.4, 11.4 + y * 3.4, -l * .24), B_ + (x * 3.0 * ex + 1.0, 11.0 + y * 2.4, -l * .50), B_ + (x * 6.4 * ex + 3.8, 9.6 + y * 3.6, -l * .76), B_ + (x * 5.6 * ex + 1.2 + r.uniform(-2.6, 2.6), 12.6 + y * 2.8, -l)]
        c = GRIS * r.uniform(.65, 1.55)
        T.append(tag(meche4(P, 1.75 * r.uniform(.75, 1.25), c, c + (CLAIR - c) * r.uniform(.25, .95), 13, (.45, .95, 1.1, 1.05, .95, .65, .04), ep=.55, vrille=r.uniform(-.5, .5)), "hair"))
    return T


def tete(k):
    ci, cb = (.620, .400, .330), (.260, .110, .085)
    F = dict(pommette=(.75, -.10, .30), tempe=(.25, .10, .10), joue=(.40, -.20, -.10), angle=(-.10, .10, .75), menton=(0, .35, .95), menton2=(-.15, .20, .85), nez=(.22, .75, .05), base_nez=(.10, .30, .10), aile=(.46, .10, .02), racine=(.18, .55, -.15), arcade=(.05, .45, -.10),
             coin_ext=(.10, .10, .18), coin_int=(.10, -.10, -.18), front=(.10, .10, .35), bouche=(.12, .05, .10), levre=(0, .12, .05), cote=(.25, 0, 0))
    v, T = tete4(k, TEINT, F, 10500, 1.0, iris=(.20, .21, .25), iris_g=(.80, .82, .84), sourcil=(.120, .115, .120), levres=(.400, .130, .115), fard=None, cils=False, fronce=.55, epais=1.15, regard=(0, -.04),
                 marques=traits_age(TEINT, .80) + [([(1.75, 4.9), (2.55, 2.9), (3.10, 1.2)], [.04, .26, .20], cb, .80, False), ([(1.85, 4.8), (2.60, 2.9), (3.12, 1.2)], [.02, .14, .11], ci, .95, False),
                          ([(3.35, -1.2), (3.85, -3.0), (4.85, -5.3)], [.20, .27, .03], cb, .80, False), ([(3.37, -1.2), (3.90, -3.0), (4.85, -5.2)], [.11, .15, .02], ci, .95, False),
                          ([(2.95, -3.0), (4.75, -2.7)], [.05, .02], cb, .55, False), ([(2.0, 3.0), (3.3, 2.7)], [.03, .05], cb, .55, False),
                          ([(5.0, -1.9), (6.0, -2.6), (6.3, -3.6)], [.5, .8, .4], (.560, .215, .150), .30, True)])
    cap = v.nu - 1.2
    T.append(tag(tailler(crane_cheveux(v, GRIS, 7.0, 2.0, -7.0, .7, 0, 5.0, gonfle=.6, pointe_=.3, faces=3600), 2.2, .7), "head"))
    L = []
    for s in (1, -1):                                                             # tout est tire vers le haut de la nuque
        for i in range(7):
            x = .06 + .14 * i
            L.append([(s * x, -.78 + .5 * x * x, .66 - .28 * x), (s * (x * 1.05 + .02), -.20, .95 - .30 * x), (s * x * .62, .52, .92 - .05 * i), (s * .10, .66, .80)])
        for i in range(5):
            L.append([(s * .96, -.36 + .22 * i, .30 - .16 * i), (s * .97, .10 + .16 * i, .38 - .14 * i), (s * .66, .62, .60 - .08 * i), (s * .12, .72, .78)])
    for i in range(5):
        x = -.44 + .22 * i
        L.append([(x, .78, -.62), (x * 1.1, .98, -.10), (x * .7, .96, .40), (x * .2, .74, .76)])
    T += peignees(v, cap, L, GRIS * 1.25, CLAIR, 1.45, 4, l0=.0, l1=.8, larg=(.2, .9, 1.05, .9, .25), ep=.42)
    for s, x, l, w in ((1, 7.6, 12.0, .70), (1, 6.6, 6.5, .5), (-1, 7.9, 15.0, .80), (-1, 7.0, 8.0, .5)):          # meches echappees aux tempes
        T.append(tag(meche4([e0(s * (x - 2.2), -5.4, 7.2), e0(s * x, -5.0, 3.6), e0(s * (x + .5), -4.6, -1.5), e0(s * (x + .1), -5.6, 4.0 - l)], w, GRIS * 1.3, CLAIR, 9, (.4, 1, .8, .5, .03), ep=.5), "head"))
    B_ = e0(0, 8.0, 12.4)
    T += queue_haute(B_)
    for dz, r_ in ((-31.2, 4.1), (-29.6, 4.3), (-28.0, 4.2)):                      # la queue est liee une seconde fois, a mi-dos
        T.append(tag(anneau_(B_ + A3(1.0, 11.0, dz), (1, 0, 0), (0, 1, .1), r_, .80, "bordeaux", 21, 6), "hair"))
    ax = unit(A3(0, .80, .75))
    for i, (h, r_, m_, e) in enumerate(((-1.6, 3.0, "bordeaux", .75), (-.2, 2.9, "bordeaux", .8), (1.2, 2.8, "bordeaux", .75))):
        T.append(tag(anneau_(B_ + ax * h, (1, 0, 0), np.cross(ax, (1, 0, 0)), r_, e, m_, 21, 6), "head"))
    T += tags(tranche([B_ + ax * -.2 + A3(-2.3, -3.0, 2.8), B_ + ax * -.2 + A3(2.3, -3.0, 2.8)], 2.1, 2.1, .7, [(-1, .3, "argent_s"), (-.62, 1, "fer_s"), (.62, 1, "argent_s"), (1, .3, None)], 4, tuple(unit(A3(0, -.75, .80))), 14), "head")
    for s, l in ((1, 25), (-1, 19)):                                              # deux pans de cordon
        p = B_ + A3(s * 2.6, 2.6, -1.4)
        T.append(ruban([p, p + (s * 3.2, 2.8, -4), p + (s * 4.4, 3.2, -l * .6), p + (s * 4.0, 4.4, -l)], 1.25, "bordeaux", None, (.4, 1, 0), "hair", .3, .3, .3, 16, [.5, 1, 1, 1.1], vrille=[0, .4 * s, -.3 * s, .3], dehors=(0, 0, 160)))
    T += tags(muette(e0(8.4, 3.4, -4.6), 1.05, "argent_s") + [anneau_(e0(8.4, 3.2, -2.9), (0, 1, 0), (0, 0, 1), .75, .16, "argent_s", 13, 4)], "head")
    log("tete")
    return v, T


# ------------------------------------------------------------------ Le champion
def dessins():
    x, y, pl = plan2(768)
    Y = y + .02
    w = np.interp(Y, [-.62, -.52, -.30, .10, .38, .56, .62], [.62, .60, .44, .36, .30, .16, .02])
    c = np.maximum(np.abs(x) - w, np.abs(Y) - .60)
    A = pl(np.abs(c + .035) - .035)                                               # la cloche, au trait
    A = np.maximum(A, pl(np.maximum(np.abs(np.abs(Y + .34) - .035) - .016, np.abs(x) - w + .05)))
    A = np.maximum(A, pl(np.abs(np.hypot(x, Y - .73) - .10) - .030))
    b = ligne2(x, y, [(-.86, -.62), (.86, .58)], .060)                            # la barre du silence
    A = np.maximum(A * (1 - pl(b - .065)), pl(b))
    for s in (1, -1):
        A = np.maximum(A, pl(ligne2(x, y, [(s * .80, -.86), (s * .80, -.70)], .03)))
    motif("cloche", A)
    x, y, aa = toile_(512, 1.0)
    motif("chevron", np.clip((.055 - np.abs(((y * 8 + np.abs(((x * 4) % 1) - .5) * 2) % 1) - .5)) / (aa * 8) + .5, 0, 1))
    rayures("tricot", ((.07, .035), (.18, .018), (.36, .055), (.50, .018), (.64, .055), (.82, .018), (.93, .035)), 1)
    rayures("tissage", ((.08, .06), (.27, .025), (.55, .085), (.80, .03)), 1)
    rayures("tissage2", ((.19, .02), (.36, .04), (.70, .025), (.92, .03)), 1)
    x, y, aa = toile_(512, 1.0)
    motif("piqure", np.clip((.018 - np.abs((x * 2 % 1) - .5)) / aa + .5, 0, 1) * (np.sin(TAU * y * 7) > -.25))
    x, y, pl = plan2(512)
    motif("carres", np.maximum(pl(np.abs(np.maximum(np.abs(x), np.abs(y)) - .62) - .07), pl(np.maximum(np.abs(x), np.abs(y)) - .20)))


def manche_vide(P, W, E, cote, mat, trim=None, doublure=None, plis=3, seed=0, n=24, m=26, bouts=(0, 0), t="skirt", wave=0.0, nv=20, nu=26):
    """Manche vide aplatie le long d'un trajet : W demi-largeurs, E demi-epaisseurs."""
    p = np.random.default_rng(seed).uniform(0, TAU, 3)
    S = spline(np.asarray(P, float), n)
    T = unit(np.gradient(S, axis=0))
    U = np.tile(np.asarray(cote, float), (n, 1))
    U = unit(U - T * (U * T).sum(1)[:, None])
    N = np.cross(T, U)
    k, a = np.linspace(0, 1, n)[:, None], np.linspace(0, TAU, m, endpoint=False)[None]
    w, e = (np.interp(k, np.linspace(0, 1, len(q)), q) for q in (W, E))
    q = 1 + .17 * pli(a * plis * 2 + p[0] + 2.2 * np.sin(k * 5 + p[1])) + .11 * pli(k * 30 + 2.0 * np.sin(a + p[2]))
    G = S[:, None] + U[:, None] * (np.cos(a) * w * q)[..., None] + N[:, None] * (np.sin(a) * e * q)[..., None]
    o = coque(G, mat, trim, tuple(S.mean(0)), .45, 1.1, .2, .14, 0, nu, nv, True, (*bouts, 0, 0), True, doublure=doublure, angle=28)
    zt, zb = S[:, 2].max(), S[:, 2].min()
    return tag(o, t, (lambda V: wave * np.clip((zt - V[:, 2]) / (zt - zb), 0, 1) ** 1.3) if wave else 0.0)


def collet(mat, prof, n_, amp, seed, y=.6):
    """Etole drapee autour du cou : plis en croissant qui tombent devant. prof = [(w, rayon, z, chute devant)]."""
    p = np.random.default_rng(seed).uniform(0, TAU, 3)
    w, a = np.linspace(0, 1, 20)[:, None], np.linspace(0, TAU, 64, endpoint=False)[None]
    r, z, c = (np.interp(w, [q[0] for q in prof], [q[i] for q in prof]) for i in (1, 2, 3))
    q = amp * pli(w * TAU * n_ + 1.3 * np.sin(a + p[0]) + .8 * np.sin(a * 2 + p[1])) * (.45 + .55 * np.sin(w * PI)) + .25 * amp * np.sin(a * 5 + p[2] + w * 4)
    av = .5 + .5 * np.cos(a)
    r = r + q * .8 + av * w * 1.6
    G = np.stack([np.sin(a) * r, y - np.cos(a) * r * 1.02, z - c * av ** 1.6 + q * .7 + .9 * np.abs(np.sin(a)) ** 3 * w], 2)
    return [tag(coque(G, mat, None, (0, y, 146), .35, .3, .1, .08, 0, 60, 18, True, (0, 0, 0, 0), True, angle=24), "neck")]


def champion55():
    reset()
    rig("Quinn")
    dessins()
    taches("usure", 6)
    mats3(gris=S_((.165, .172, .195), lo=.55, hi=1.6), rabat=S_((.165, .172, .195), lo=.55, hi=1.6), laine=S_((.165, .172, .195), lo=.50, hi=1.6), gris_c=S_((.330, .328, .335), lo=.6, hi=1.4), bordeaux=S_((.255, .022, .050), lo=.5, hi=1.7), bordeauxf=S_((.105, .012, .028)), blanc=S_((.600, .580, .560), lo=.70, hi=1.25), raye=S_((.255, .024, .050)),
          bande=S_((.450, .420, .375)), pantalon=S_((.060, .052, .066)), feutre=S_((.115, .112, .125)), tablier=S_((.300, .285, .280), lo=.6, hi=1.4), fil=S_((.560, .530, .490)), botte=CUIR_((.075, .040, .036)), cuirs=CUIR_((.060, .040, .040)))
    matieres_()
    for m_ in ("gris", "rabat", "laine"):
        brode(m_, "chevron", 5.2, (.235, .242, .268), None, .0, .60)
        brode(m_, "usure", 26.0, (.090, .086, .100), None, .0, .60)
    brode("gris", "carres", 4.6, (.520, .500, .480), (1.8, 6.3), .0, .85)
    brode("tablier", "tissage", 9.0, (.330, .030, .062), None, .0, .95)
    brode("tablier", "tissage2", 9.0, (.075, .072, .085), None, .0, .9)
    brode("raye", "tricot", 3.4, (.600, .580, .560), None, .0, .95)
    brode("bordeaux", "piqure", 3.2, (.340, .045, .080), None, .0, .8)
    brode("bordeaux", "usure", 20.0, (.150, .010, .028), None, .0, .65)
    brode("blanc", "usure", 14.0, (.430, .400, .375), None, .0, .55)
    brode("bande", "usure", 9.0, (.290, .235, .200), None, .0, .65)
    brode("pantalon", "chevron", 4.0, (.105, .092, .112), None, .0, .6)
    brode("feutre", "usure", 12.0, (.190, .185, .200), None, .0, .6)
    bd.PLANS.clear()
    bd.PLANS.update(gris=6.0, bordeaux=5.5, gris_c=5.0, pantalon=5.5, botte=4.5, feutre=5.0)
    o = []
    k = Chair(o, "femme", {"chest": .92, "neck": 1.0, "spine": .96, "clav": 1.02, "upper": 1.02, "fore": 1.0, "mi": .98, "thigh": .98, "shin": .97})
    carrure(k, 2.8, 1.10)
    v, T = tete(k)
    tv, D = k.vt, k.T
    # Tunique grise puis gilet croise bordeaux
    o.append(tag(peau_torse(k, "gris_c", 118, 149.5, 9, 3, .5, .3), "auto"))
    sur = lambda z: np.interp(z, [84, 100, 112, 124, 136, 146, 150], [-.95, -.90, -.72, -.34, .10, .50, .62])
    sous = lambda z: np.interp(z, [84, 100, 112, 124, 136, 146, 150], [.55, .60, .55, .20, -.16, -.52, -.62])
    q, G = croisee(D, tv, 151.0, 93.0, sur, sous, "bordeaux", None, "bordeauxf", 1.4, (.5, .5), 8, .5, None, taille=100.0, seed=6, bord=1.2, dessus=1.2)
    o.append(q)
    nn = lambda p: (p - (0, -1.0, p[2])) * (1, 1, 0)
    for j_, d_, i1 in ((0, .95, 34), (-1, .55, 26)):                              # ganse rayee du croise
        P = G[:i1, j_] + unit((G[:i1, j_] - (0, -1, 0)) * (1, 1, 0)) * d_
        P = P + (G[:i1, 3 if j_ == 0 else -4] - G[:i1, j_]) * .55
        o.append(ruban(P[::3], 1.75, "raye", None, (1, 0, 0), "auto", 0, .4, .3, 34, dehors=(0, 0, 125)))
    cols = np.linspace(0, 1, G.shape[1])
    for u_, z0, z1 in ((.26, .06, .60), (.42, .06, .60), (.58, .06, .60), (.74, .06, .60)):                      # coutures du dos et des cotes
        P = bil(G, np.full((1, 18), u_), np.linspace(z0, z1, 18)[None])[0]
        o.append(tirets(P + unit((P - (0, -1.0, 0)) * (1, 1, 0)) * .62, nn, "fil", 1.9, 1.1, .16, t="auto"))
    # Col montant gris, ferme de travers
    o.append(col_montant(146.0, 156.6, 9.4, 7.1, "gris_c", "raye", 1.0, .30, 1.04, .55, .8, "neck", lambda u: 1.2 - 2.6 * np.abs(2 * u - 1) ** 3, 40, "bordeauxf", evase=.7))
    o += collet("blanc", [(0, 8.4, 154.0, 0), (.30, 10.2, 153.2, .9), (.62, 13.0, 149.4, 3.2), (1, 14.6, 144.6, 5.4)], 4.6, .85, 5)
    o += collet("blanc", [(0, 8.0, 152.2, -.4), (.5, 9.6, 155.6, .2), (1, 10.6, 151.4, .8)], 2.0, .5, 9)
    # Le khata : soie blanche en travers, clochettes sans battant
    for c_, w_, of, u_ in (((.5, -1.0, 122.5), 2.5, 3.0, (.62, 0, 1.0)), ((-.6, -1.0, 121.0), 1.3, 3.7, (.56, 0, 1.0))):
        q, pt = baudrier(tv, D, c_, u_, w_, of, "blanc", None)
        o.append(q)
        if w_ > 2:
            pt0 = pt
    for a_, r_ in ((-1.0, 3.1), (-.52, 2.8), (-.06, 2.5), (.40, 2.2), (.84, 1.9), (2.55, 2.6), (3.15, 2.3), (3.75, 2.0)):
        p_, d_, _ = pt0(a_, 1.2)
        p_ = p_ + d_ * (r_ * .95 + .8)
        o += tags(muette(p_ - (0, 0, r_ * 1.5), r_, "argent_s") + [net(tube([p_ - d_ * r_ * .8 + (0, 0, .6), p_ + (0, 0, .3), p_ - (0, 0, .5)], .26, 5, M["cuirs"]), 24)], "auto")
    n0 = tv.onto(D, [(11.0, 0, 144.5)], (0, -1, 0), 4.6)[0] + (0, 1.0, 1.0)
    o += noue(n0 + (0, 5.0, 3.6), (.25, .1, 1), (0, 1, 0), "blanc", 1.5, (1, 1), "auto", .5)[:1]
    for dx, l, sd in ((0, 38, 1), (4.5, 27, 5)):                                  # deux pans dans le dos, derriere l'epaule gauche
        P = [n0 + (0, 5.4, 4.0), n0 + (dx * .5 + 1.0, 13.5, 1.0), n0 + (dx + 1.6, 16.0, -l * .45), n0 + (dx + 2.6, 19.5, -l)]
        o.append(drape(P, (1.2, 2.9, 3.4, 3.8), (0, -30, 120), "blanc", None, None, 4, .55, sd, .32, .3, 18, 11, "cape", (0, 0, 0, 0), wave=lambda V: .5 * np.clip((146 - V[:, 2]) / 60, 0, 1) ** 1.3, ourlet=dechire(7, sd, (0, 2.2), 1))[0])
    # Epaule gauche : trois lames de feutre ourlees ; epaule droite nue sous une emmanchure cordee
    epauliere_(k, "l", 3, 5.0, "feutre", "raye", "bordeaux", .92, 5.2, -6.2, 1.0, 1.25, .8, 1.0, None)
    k.membre(fourreau(k.b, k.a, (.62, 1.12), ([.62, .80, 1.0, 1.12], [8.2, 7.6, 6.6, 3.6]), "gris_c", "bordeaux", 6, .8, 14, 40, .5, .9, (1, 0), seed=5, dos=True, nv=10), "auto", "r")
    k.membre(fourreau(k.b, k.a, (.46, 1.12), ([.46, .70, 1.0, 1.12], [8.4, 7.8, 6.6, 3.6]), "gris_c", "bordeaux", 6, .8, 16, 40, .5, .9, (1, 0), seed=8, dos=True, nv=12), "auto", "l")
    # Bras nus, avant-bras bandes ; bracelet de clochettes a gauche
    o.append(chair_(k, BRAS + AVANT, lambda p: np.abs(p[:, 0]) < 60, TEINT, "bras", .30))
    for c_, sd in (("l", 3), ("r", 7)):
        for q in bandage(k.vb, k.A, k.c, k.b, -.06, .84, 9, 2.0, "bande", .35, sd, r=16):
            k.membre(q, "lowerarm_l", c_)
        k.membre(ruban([k.c + (k.b - k.c) * .80 + A3(4.2, 1.8, -2.4), k.c + (k.b - k.c) * .82 + A3(5.6, 3.6, -6), k.c + (k.b - k.c) * .84 + A3(5.0, 5.2, -11)], 1.2, "bande", None, (0, 1, .2), "lowerarm_l", .1, .3, .2, 10, [.6, 1, .9]), "lowerarm_l", c_)
    p, n, d = sur_bras(k, .30, 0, 0)
    P = np.array([sur_bras(k, .20 + .02 * math.sin(a * 2), a, 5.1)[0] for a in np.linspace(0, TAU, 21)])
    k.membre(net(tube(P, .55, 6, M["bordeaux"]), 24), "lowerarm_l", "l")
    for a in np.linspace(-1.5, 1.6, 5):
        p, n, d = sur_bras(k, .20, a, 6.5)
        for q in muette(p - (0, 0, 1.2), 1.15, "argent_s", (0, 0, -1)):
            k.membre(q, "lowerarm_l", "l")
    o += [main_(k, -1, "chair", TEINT, 0, .55), main_(k, 1, "chair", TEINT, 0, .55)]
    for s in (1, -1):                                                             # bande qui passe dans la paume
        a = np.linspace(0, TAU, 21)
        m_ = A3(*j("middle_01", 1)) * .45 + k.c * .55
        dh = unit(A3(*j("middle_01", 1)) - k.c)
        e1 = unit(np.cross(dh, (0, 1, .3)))
        e2 = np.cross(dh, e1)
        if s > 0:
            k.membre(net(tube(m_ + np.outer(np.cos(a) * 2.6, e1) + np.outer(np.sin(a) * 4.6, e2), .5, 5, M["bande"]), 24), "hand_l", "l")
    # Robe rabattue a la taille : bourrelet, manches nouees devant, ceinture rayee
    k.tronc(bague(tv, D, 101.0, 4.4, .8, .4, "laine", None, 3.3, 1.2, m=64, t="belly"))
    obi(k, 106.6, 1.9, "raye", None, 3.4, .7, "belly", 60)
    obi(k, 96.6, 1.6, "cuirs", "argent_s", 4.6, .7, "pelvis", 60)
    N0 = A3(4.6, -21.0, 99.5)
    for s in (1, -1):                                                             # du dos vers le noeud
        P = [A3(s * 9, 14.0, 102.5), A3(s * 19.5, 8.5, 102.0), A3(s * 23.6, -3.0, 101.0), A3(s * 16.5 + 1, -14.5, 100.2), N0 + (s * 2.0, .6, .4)]
        o.append(manche_vide(P, [4.2, 4.6, 4.2, 3.4, 2.0], [2.6, 2.9, 2.6, 2.1, 1.5], (0, 0, 1), "laine", None, None, 3, 3 + s, t="belly"))
    o.append(tag(tailler(H.blob(tuple(N0 - (0, .6, 0)), (4.0, 2.9, 3.7), "laine", sub=3), 1.8, .5), "belly"))
    o.append(tag(manche_vide([N0 + (-2.6, .2, 3.4), N0 + (-.3, -2.4, 1.2), N0 + (.6, -2.6, -1.6), N0 + (1.6, -.6, -4.2)], [2.1, 2.5, 2.4, 1.6], [1.0, 1.2, 1.2, .9], (1, 0, .5), "laine", None, None, 2, 9, n=14, t="belly", nv=10), "belly"))
    for s, l, sd in ((1, 40, 11), (-1, 31, 12)):                                  # les deux manches qui pendent, poignets doubles
        P = [N0 + (s * .8, -.2, -1.8), N0 + (s * 3.4, -1.6, -9), N0 + (s * 5.0 + 1.0, -3.4, -l * .55), N0 + (s * 5.6 + 1.5, -5.2, -l)]
        o.append(manche_vide(P, [2.2, 4.4, 5.6, 7.2], [1.3, 2.2, 2.2, 2.6], (1, 0, .1), "laine", "raye", "bordeaux", 3, sd, bouts=(0, 1), wave=.42))
    # Le haut de la robe retombe derriere : cloche barree
    f = lambda u, w: ((u * 2 - 1) * (15.5 + 1.6 * w) * (1 - .10 * w * np.abs(u * 2 - 1)), 13.4 + 5.6 * w ** .7 - 7.5 * np.abs(u * 2 - 1) ** 2.2 * (1 - .25 * w) + .8 * pli(u * 13 + 1.5 * w) * (.2 + w), 102.5 - (28.5 - 7.0 * np.abs(u * 2 - 1) ** 2.4) * w)
    o.append(pan(f, "rabat", "raye", 22, 21, .7, 1.5, (0, -20, 90), "skirt", .26, (0, 1, 1, 1), "bordeaux", None, 18, 16))
    embleme("rabat", "cloche", (17.0, 13.0), 19.0, (.640, .610, .590))
    # Jupe de la robe, fendue sur la jambe droite
    ju = jupe([(17.4, 99), (21.5, 84), (25.4, 62), (28.0, 39)], 8, 2.0, "gris", "raye", 1.35, -.42, .86, -1.2, 4, .65, 1.7, 22, 96, "bordeaux", None, lambda a: 2.0 * np.sin(a * 2 + 1) - 3.0 * np.cos(a), .36, nv=16, nu=84)
    o.append(ju)
    suj = lambda L: [etiquette(q, lambda P: (np.full(len(P), H.ID["skirt"]), .36 * np.clip((99 - P[:, 2]) / 60, 0, 1) ** 1.4)) for q in L]
    ax0, ax1 = (0, -1.2, 30), (0, -1.2, 100)
    for th_, z_, w_, h_, m_ in ((2.55, 60, 9, 11, "feutre"), (-2.35, 70, 7, 8, "bordeauxf"), (.62, 54, 8, 9, "gris_c"), (-1.7, 52, 7, 8, "feutre")):
        o += suj(colle(ju, ax0, ax1, th_, (z_ - 30) / 70, w_, h_, m_, None))
    for a_ in (-2.75, -1.35, 2.2, 3.05):                                          # coutures de la jupe
        o += suj([couture_sur(ju, ax0, ax1, a_, .18, .92, pas=2.6, l=1.6, w=.2)])
    # Tablier raye de Tsering, sur la hanche gauche
    ft = lambda u, w: (np.sin(1.05 + .95 * u) * (20.6 + 9.0 * w ** .9 + .5 * pli(u * 15 + w)), -1.4 - np.cos(1.05 + .95 * u) * (18.6 + 7.8 * w ** .9 + .5 * pli(u * 15 + w)), 97.5 - 38 * w - 2.0 * np.sin(u * 3) * w)
    o.append(pan(ft, "tablier", "cuirs", 18, 15, .5, .7, (0, -1.4, 80), "skirt", .30, (0, 1, 1, 1), "bordeauxf", None, 14, 16))
    for u_ in np.linspace(.06, .94, 9):
        p = A3(*[float(q) for q in ft(np.array(u_), np.array(1.0))])
        o.append(tag(net(tube([p + (0, 0, .4), p + (.2, .1, -1.6), p + (.1, .2, -4.4)], [.5, .62, .15], 5, M["bordeaux"]), 24), "skirt", .30))
    # Fourreau laque a la hanche gauche, long, drapeaux de priere
    P = [(19.5, -19.5, 108.0), (23.5, -7.0, 101.0), (27.5, 8.0, 91.5), (31.0, 24.0, 79.5), (34.0, 41.0, 64.5)]
    F_ = tranche(P, [(0, 3.1), (1, 2.5)], [(0, 3.1), (1, 2.5)], [(0, 1.7), (1, 1.3)], [(-1, .45, "argent_s"), (-.80, .95, "laque_s"), (.80, .95, "argent_s"), (1, .45, None)], 24, (1, .1, .2), 18)
    S = spline(P, 40)
    for i, w_ in ((1, 3.9), (9, 3.7), (22, 3.5), (38, 3.3)):
        d = unit(S[min(i + 1, 39)] - S[i - 1])
        F_ += tranche([S[i] - d * 1.1, S[i] + d * 1.1], w_, w_, 2.2, [(-1, .7, "fer_s"), (0, 1, "fer_s"), (1, .7, None)], 3, (1, .1, .2), 18)
    o += tags(F_, "pelvis", .06)
    o += tags([net(q, 26) for q in corde([S[9] + (1.6, 0, 2.4), S[15] + (3.2, 0, -2.0), S[22] + (1.6, 0, 2.2)], .42, "bordeaux", n=22)], "pelvis", .06)
    for i, m_ in enumerate(("blanc", "bordeaux", "gris_c", "blanc", "bordeaux")):
        p = S[11 + 2 * i] + A3(2.6 + .5 * math.sin(i * 1.3), 0, -.6 - 2.0 * math.sin(PI * (i + .5) / 5))
        G_ = np.array([[p + (.7 * v + .4 * math.sin(v * 5 + i), (u - .5) * 5.0 * .86, -(u - .5) * 2.6 - v * 6.4) for u in np.linspace(0, 1, 5)] for v in np.linspace(0, 1, 7)])
        o.append(tag(coque(G_, m_, None, (0, 5, 85), .2, .2, .06, .05, 0, 4, 6, False, (0, 0, 0, 0), True, angle=20), "skirt", .20))
    # Pantalon bouffant rentre dans de hautes bottes de feutre, pointe relevee
    A_, B_ = k.p + (0, 0, 24), k.h + (.4, 0, 0)
    jb = fourreau(A_, B_, (0, 1), ([0, .06, .16, .36, .60, .82, 1], [6.4, 8.2, 10.2, 10.6, 10.8, 10.0, 8.8]), "pantalon", None, 8, 1.1, 30, 56, fronce=((.05, .07, 40, 1.0), (.34, .1, 26, .8)), seed=3, nv=28)
    for a_ in (1.57, PI - .15):
        k.membre(couture_sur(jb, A_, B_, a_, .08, .93, pas=2.2, l=1.3), "auto")
    pieces_jambe(k, jb, [(.05, 52, 6.0, 7.0, "feutre", None, "carre", .05, "r"), (.2, 53, 5.4, 6.2, "gris_c", None, "carre", -.08, "l"), (2.8, 72, 4.4, 5.0, "bordeauxf", None, "carre", -.10, "r")], A_, B_)
    k.membre(jb)
    F = chausse(k, "feutre", "sombre", 33, 0, 1.22)
    semelle(k, F, "cuirs", 2.2)
    bout(k, F, "botte", 10.0)
    k.membre(net(pointe([k.e + (.2, -4.5, 1.4), k.e + (.2, -8.6, 1.8), k.e + (.2, -12.0, 3.4), k.e + (.1, -12.8, 6.4), k.e + (.1, -11.0, 8.2)], 2.8, .3, "botte", 12, 8, None, [1, .92, .72, .50, .30], 24), 24), "foot_l")
    piece_jambe(k, F, 12, 31, -.62, .62, "bordeaux", "raye", .8, bombe=.2)
    couture_jambe(k, F, PI, "fil", 1.1, 12, 31, "calf_l")
    piece_jambe(k, F, 8, 17, PI - .8, PI + .8, "botte", None, .8)
    sangles_nettes(k, F, (33.0,), "raye", None, 1.5)
    sangles_nettes(k, F, (19.5,), "cuirs", "argent_s", .8)
    p = k.g + A3(6.4, -4.6, -17.6)
    for q in noue(p, (.8, -.6, 0), (0, 0, 1), "raye", 1.0, (9, 7), "calf_l", 1.0):
        k.membre(q, "calf_l")
    allege(o, ("gris", "bordeaux"), .80)
    allege(o, ("feutre", "botte"), .5)
    o += [to_hand(q, -1) for q in lame_silence()]
    log("corps")
    return o, T


if __name__ == "__main__":
    principal2(globals())
