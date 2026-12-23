"""Le peintre : transforme les matieres cuites en rendu stylise net (facon LoL actuel, Valorant).

Regle : les formes et les aretes portent le detail, jamais le bruit. Degrades lisses, ombres froides, lumieres chaudes,
reflets peints du metal, traits clairs sur les aretes, traits sombres dans les jointures. L'ancienne version decoupait la
surface en touches a bord dur : de loin cela faisait un camouflage, comme une vieille texture basse definition.
"""
import math

import bpy
import numpy as np

GR = {}          # reglages de la cuisson en cours


def outils(k, nrm, touche=(1, 1, .50), rot=(38, 22, 40), warp=.35):
    """Ajoute a une matiere les passes du peintre : position, normale, deux tailles de touches, poils."""
    geo, co = k.n("NewGeometry"), k.n("TexCoord")
    pos = k.n("VectorMath", operation="ADD")
    k.l(co.outputs["Object"], pos.inputs[0])
    pos.inputs[1].default_value = (5000, 5000, 5000)
    nn = k.n("VectorMath", operation="MULTIPLY_ADD")
    k.l(nrm, nn.inputs[0])
    nn.inputs[1].default_value, nn.inputs[2].default_value = (.5, .5, .5), (.5, .5, .5)
    out, maps = {"P": pos.outputs[0], "O": nn.outputs[0]}, []
    for q in (1, 2):
        nz = k.n("TexNoise")
        nm = k.n("Mapping")
        k.l(co.outputs["Object"], nm.inputs[0])
        k.l(nm.outputs[0], nz.inputs["Vector"])
        nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 1, 3
        off = k.n("VectorMath", operation="MULTIPLY_ADD")
        k.l(nz.outputs["Color"], off.inputs[0])
        k.l(co.outputs["Object"], off.inputs[2])
        mp = k.n("Mapping")
        k.l(off.outputs[0], mp.inputs[0])
        mp.inputs["Rotation"].default_value = tuple(math.radians(a * (1 if q == 1 else -1)) for a in rot)
        vo = k.n("TexVoronoi", feature="F1")
        k.l(mp.outputs[0], vo.inputs["Vector"])
        vo.inputs["Scale"].default_value = 1
        maps.append((q, mp, nm, off, touche, warp))
        out["V%d" % q] = vo.outputs["Color"]
    # Poils du pinceau : bruit tres etire dans le sens de la touche, et grandes nappes de teinte
    br = k.n("TexNoise")
    bm = k.n("Mapping")
    k.l(co.outputs["Object"], bm.inputs[0])
    bm.inputs["Rotation"].default_value = tuple(math.radians(a) for a in rot)
    k.l(bm.outputs[0], br.inputs["Vector"])
    br.inputs["Scale"].default_value, br.inputs["Detail"].default_value = 1, 2
    na = k.n("TexNoise")
    nm = k.n("Mapping")
    k.l(co.outputs["Object"], nm.inputs[0])
    k.l(nm.outputs[0], na.inputs["Vector"])
    na.inputs["Scale"].default_value, na.inputs["Detail"].default_value = 1, 2
    # Rayures : bords de grandes cellules tres etirees, casses par un bruit
    rm, rv = k.n("Mapping"), k.n("TexVoronoi", feature="DISTANCE_TO_EDGE")
    k.l(maps[1][3].outputs[0], rm.inputs[0])
    rm.inputs["Rotation"].default_value = (.5, .9, .3)
    k.l(rm.outputs[0], rv.inputs["Vector"])
    rv.inputs["Scale"].default_value = 1
    cs = k.n("CombineColor")
    k.l(rv.outputs["Distance"], cs.inputs[2])
    k.l(br.outputs[0], cs.inputs[0])
    k.l(na.outputs[0], cs.inputs[1])
    out["S"] = cs.outputs[0]
    maps.append((3, bm, nm, None, touche, 0))
    maps.append((4, rm, None, None, touche, 0))
    out["_maps"] = maps
    # Relais : la normale peinte revient par une image, en repere objet
    im = k.n("TexImage", interpolation="Closest")
    im.name = "PEINT"
    mp = k.n("NormalMap", space="OBJECT")
    k.l(im.outputs[0], mp.inputs["Color"])
    out["_relais"] = mp.outputs[0]
    nul = k.n("CombineColor")
    out["U"], out["W"], out["_us"] = nul.outputs[0], nn.outputs[0], None      # sans usure par defaut
    return out


def usure(k, genre, bosse, arete, occ):
    """Imperfections sculptees, en unites de touche. Renvoie masques (fissure, eclat, salissure), normale abimee et taches.
    genre : pierre, metal, tissu, cuir, bois."""
    co = k.n("TexCoord")
    um = k.n("Mapping")
    k.l(co.outputs["Object"], um.inputs[0])
    geo = k.n("NewGeometry")
    sp = k.n("SeparateXYZ")
    k.l(geo.outputs["Normal"], sp.inputs[0])

    def vec(sc, src=None, dec=0.0):
        m = k.n("Mapping")
        k.l(src or um.outputs[0], m.inputs[0])
        m.inputs["Location"].default_value = (dec * 3.1 + 17, dec * 7.7 + 5, dec * 5.3 + 11)
        m.inputs["Scale"].default_value = sc if isinstance(sc, tuple) else (sc,) * 3
        return m.outputs[0]

    def bruit(sc, det=3, dec=0.0, src=None, coul=False, rough=.55):
        x = k.n("TexNoise")
        k.l(vec(sc, src, dec), x.inputs["Vector"])
        x.inputs["Scale"].default_value, x.inputs["Detail"].default_value, x.inputs["Roughness"].default_value = 1, det, rough
        return x.outputs["Color" if coul else 0]

    def cellules(sc, feature, src=None, dec=0.0, sortie="Distance", dist=None):
        x = k.n("TexVoronoi", feature=feature)
        if dist:
            x.distance = dist
        k.l(vec(sc, src, dec), x.inputs["Vector"])
        x.inputs["Scale"].default_value = 1
        return x.outputs[sortie]

    def tordu(amp, sc, dec=0.0, det=4):
        x = k.n("VectorMath", operation="MULTIPLY_ADD")
        k.l(bruit(sc, det, dec, coul=True, rough=.65), x.inputs[0])
        x.inputs[1].default_value = (amp,) * 3
        k.l(um.outputs[0], x.inputs[2])
        return x.outputs[0]
    M, R = k.math, k.ramp
    # Bord large : tout ce qui depasse a pris des coups
    bv = k.n("Bevel", samples=8)
    dt = k.n("VectorMath", operation="DOT_PRODUCT")
    k.l(bv.outputs[0], dt.inputs[0])
    k.l(geo.outputs["Normal"], dt.inputs[1])
    bord = R(M("SUBTRACT", 1.0, dt.outputs["Value"]), .015, .22)
    zero = k.n("Value").outputs[0]
    fis = ecl = sale = zero
    haut, tache = None, None                                   # hauteur, (masque, couleur, rugosite, metal)
    if genre == "pierre":
        t1, t2 = tordu(9, .075), tordu(4, .17, 3)
        z1, z2 = R(bruit(.050, 2, 1), .47, .58), R(bruit(.085, 2, 2), .48, .60)
        d1 = M("ADD", cellules(1 / 19, "DISTANCE_TO_EDGE", t1), M("MULTIPLY", M("SUBTRACT", 1.0, z1), .06))
        d2 = M("ADD", cellules(1 / 7.5, "DISTANCE_TO_EDGE", t2, 4), M("MULTIPLY", M("SUBTRACT", 1.0, z2), .09))
        ep = R(bruit(.22, 2, 5), .30, .75, .004, .026)          # largeur qui varie : la fissure s'ouvre et se referme
        c1 = k.ramp(M("DIVIDE", d1, ep), 1.0, .35)
        c2 = k.ramp(d2, .020, .006)
        fis = M("MAXIMUM", c1, M("MULTIPLY", c2, .75))
        # Eclats : morceaux partis des aretes, et plaques decollees en plein milieu
        n = bruit(.30, 4, 6, rough=.6)
        cel = cellules(.36, "F1", tordu(2.0, .35, 8), 7, "Color")
        sc = k.n("SeparateColor")
        k.l(cel, sc.inputs[0])
        ecl = R(M("ADD", M("MULTIPLY", bord, .52), M("MULTIPLY", M("ADD", n, M("MULTIPLY", M("SUBTRACT", sc.outputs[0], .5), .38)), 1.0)), .78, .82)
        plaq = R(M("ADD", bruit(.095, 5, 9, rough=.62), M("MULTIPLY", M("SUBTRACT", sc.outputs[1], .5), .05)), .605, .618)
        pq = M("MULTIPLY", R(cellules(.95, "F1", None, 10), .34, .12), R(bruit(.16, 2, 11), .52, .62))
        # Coups de burin : sillons obliques par endroits
        w = k.n("TexWave", wave_type="BANDS", bands_direction="DIAGONAL")
        k.l(vec(.22, tordu(1.4, .2, 12), 0), w.inputs["Vector"])
        w.inputs["Scale"].default_value, w.inputs["Distortion"].default_value = 1, 1.5
        bur = M("MULTIPLY", w.outputs[0], R(bruit(.065, 1, 13), .54, .62))
        haut = M("ADD", M("ADD", M("MULTIPLY", fis, -1.25), M("MULTIPLY", ecl, -.75)), M("ADD", M("ADD", M("MULTIPLY", plaq, -.85), M("MULTIPLY", pq, -.10)), M("ADD", M("MULTIPLY", bur, .20), M("MULTIPLY", bruit(.20, 2, 14, rough=.5), .30))))
        ecl = M("MAXIMUM", ecl, M("MULTIPLY", plaq, .50))
        vert = R(M("ABSOLUTE", sp.outputs[2]), .70, .35)
        coul = M("MULTIPLY", R(bruit((.42, .42, .030), 4, 15), .50, .68), vert)
        sale = M("MAXIMUM", coul, M("MULTIPLY", pq, .5))
        # Lichens : pastilles pales a bord net
        li = M("ADD", cellules(.17, "F1", tordu(1.6, .5, 16), 17), M("MULTIPLY", bruit(.9, 3, 18), .34))
        lm = M("MULTIPLY", R(li, .46, .40), R(bruit(.055, 2, 19), .53, .61))
        lc = k.mix(R(bruit(.25, 2, 20), .42, .58), (.250, .235, .120), (.205, .270, .215))
        tache = (M("MULTIPLY", lm, .80), lc, .95, 0.0)
    elif genre == "metal":
        d = cellules(.15, "SMOOTH_F1", tordu(2.5, .2), 1)
        cab = M("MULTIPLY", R(d, .0, .55), R(bruit(.09, 2, 2), .40, .60))                   # cabosses
        n = bruit(.42, 4, 3, rough=.62)
        ecl = R(M("ADD", M("MULTIPLY", bord, .46), n), .82, .87)                             # encoches du tranchant
        ro = M("ADD", bruit(.13, 6, 4, rough=.68), M("MULTIPLY", M("SUBTRACT", 1.0, occ), .16))
        rm = R(ro, .585, .635)
        pq = M("MULTIPLY", R(cellules(1.5, "F1", None, 5), .42, .15), R(ro, .52, .60))
        en = M("ADD", cellules((.11, .24, .040), "DISTANCE_TO_EDGE", tordu(1.2, .3, 6), 6), M("MULTIPLY", M("SUBTRACT", 1.0, R(bruit(.12, 2, 7), .45, .55)), .05))
        fis = M("MULTIPLY", R(en, .015, .005), .9)                                           # entailles de lame
        haut = M("ADD", M("ADD", M("MULTIPLY", cab, .95), M("MULTIPLY", ecl, -.60)), M("ADD", M("ADD", M("MULTIPLY", fis, -.55), M("MULTIPLY", pq, -.05)), M("MULTIPLY", M("MULTIPLY", rm, bruit(.6, 2, 8, rough=.5)), .22)))
        sale = M("MULTIPLY", R(bruit((.50, .50, .045), 4, 9), .50, .70), .75)
        rc = k.mix(R(bruit(.5, 4, 10), .38, .62), (.055, .022, .012), (.230, .092, .034))
        tache = (M("MULTIPLY", rm, .88), rc, .92, .10)
    elif genre in ("tissu", "cuir"):
        cu = genre == "cuir"
        pli = cellules(.75 if cu else .30, "DISTANCE_TO_EDGE", tordu(1.3 if cu else 3.0, .5 if cu else .25), 1)
        cre = M("MULTIPLY", R(pli, .10, .015), R(bruit(.13, 2, 2), .42, .58))                # craquelures / froissures
        us = R(M("ADD", M("MULTIPLY", bord, .42), bruit(.24, 5, 3, rough=.65)), .74, .86)      # rape jusqu'a la trame
        ecl = us
        # Pieces recousues : cellules carrees, une sur six, avec surpiqure
        x = k.n("TexVoronoi", feature="F1")
        x.distance = "CHEBYCHEV"
        k.l(vec((.115, .115, .085), tordu(.7, .3, 4), 5), x.inputs["Vector"])
        x.inputs["Scale"].default_value, x.inputs["Randomness"].default_value = 1, .55
        sc = k.n("SeparateColor")
        k.l(x.outputs["Color"], sc.inputs[0])
        choix = R(sc.outputs[0], .80, .81)
        dedans = R(x.outputs["Distance"], .40, .385)
        pie = M("MULTIPLY", choix, dedans)
        pts = M("MULTIPLY", M("MULTIPLY", choix, M("MULTIPLY", R(x.outputs["Distance"], .318, .328), R(x.outputs["Distance"], .368, .358))), R(cellules(1.15, "F1", None, 8), .46, .36))
        fil = k.n("TexWave", wave_type="BANDS", bands_direction="Z")
        k.l(vec(.52, tordu(.5, .5, 6), 0), fil.inputs["Vector"])        # trame assez grosse pour la texture, sinon elle moire
        fil.inputs["Scale"].default_value = 1
        haut = M("ADD", M("ADD", M("MULTIPLY", cre, -.50 if cu else -.42), M("MULTIPLY", pie, .42)), M("ADD", M("ADD", M("MULTIPLY", pts, .40), M("MULTIPLY", us, -.20)), M("ADD", M("MULTIPLY", bruit(.18, 3, 9, rough=.5), .45), M("MULTIPLY", fil.outputs[0], .0 if cu else .02))))
        fis = M("MULTIPLY", M("SUBTRACT", R(x.outputs["Distance"], .385, .400), R(x.outputs["Distance"], .405, .425)), M("MULTIPLY", choix, .65))
        fis = M("MAXIMUM", M("MULTIPLY", cre, .40), fis)
        sale = R(bruit(.075, 5, 10, rough=.62), .53, .66)
        tache = (M("MULTIPLY", pie, .55), None, .92, 0.0, sc.outputs[1])
    elif genre == "bois":
        fe = M("ADD", cellules((.38, .38, .026), "DISTANCE_TO_EDGE", tordu(1.6, .15), 1), M("MULTIPLY", M("SUBTRACT", 1.0, R(bruit(.10, 2, 2), .42, .56)), .10))
        fis = R(fe, .050, .012)
        ecl = R(M("ADD", M("MULTIPLY", bord, .50), bruit((.5, .5, .12), 4, 3)), .80, .88)
        haut = M("ADD", M("ADD", M("MULTIPLY", fis, -1.0), M("MULTIPLY", ecl, -.50)), M("MULTIPLY", bruit((1.5, 1.5, .09), 4, 4, rough=.7), .80))
        sale = R(bruit(.10, 4, 5), .54, .66)
        tache = None
    bp = k.n("Bump")
    bp.inputs["Strength"].default_value = {"pierre": .95, "metal": .60, "tissu": .70, "cuir": .75, "bois": .9}[genre]
    k.l(haut, bp.inputs["Height"])
    k.l(bosse, bp.inputs["Normal"])
    nn = k.n("VectorMath", operation="MULTIPLY_ADD")
    k.l(bp.outputs[0], nn.inputs[0])
    nn.inputs[1].default_value, nn.inputs[2].default_value = (.5, .5, .5), (.5, .5, .5)
    cc = k.n("CombineColor")
    for s, q in zip(cc.inputs, (fis, ecl, sale)):
        k.val(s, q)
    return {"U": cc.outputs[0], "W": nn.outputs[0], "_us": (um, bv, bp)}, tache


def regle(PASS, mats, t):
    """Taille des touches en cm : t (petites) et 2.7 t (grandes)."""
    for m in mats:
        if PASS[m.name].get("_us"):
            um, bv, bp = PASS[m.name]["_us"]
            u = float(np.clip(t, 1.0, 5.5)) * GR.get("usure", 1.0)
            um.inputs["Scale"].default_value = (1 / u,) * 3
            bv.inputs["Radius"].default_value = 1.5 * u
            bp.inputs["Distance"].default_value = .62 * u
        for q, mp, nm, off, touche, warp in PASS[m.name]["_maps"]:
            if q == 4:
                mp.inputs["Scale"].default_value = (.30 / t, .085 / t, .16 / t)
                continue
            if q == 3:
                mp.inputs["Scale"].default_value = (5.0 / t, 5.0 / t, .45 / t)
                nm.inputs["Scale"].default_value = (.055 / t,) * 3
                continue
            s = t * (2.7 if q == 1 else 1.0)
            mp.inputs["Scale"].default_value = tuple(a / s for a in touche)
            nm.inputs["Scale"].default_value = (1.4 / s,) * 3
            off.inputs[1].default_value = (s * warp * 2,) * 3


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def moyenne(inv, n, X, w):
    s = np.bincount(inv, w, n) + 1e-9
    return np.stack([np.bincount(inv, X[:, k] * w, n) / s for k in range(X.shape[1])], 1).astype(np.float32)


def norme(N):
    return N / (np.linalg.norm(N, axis=1)[:, None] + 1e-6)


def touches(V, N):
    """Numero de touche par texel : cellule + orientation (les deux faces d'une cape restent separees)."""
    q = np.round(V * 4095).astype(np.int64)
    ax = np.argmax(np.abs(N), 1)
    sg = np.take_along_axis(N, ax[:, None], 1)[:, 0] > 0
    i = q[:, 0] | q[:, 1] << 12 | q[:, 2] << 24 | (ax * 2 + sg).astype(np.int64) << 36
    u, inv = np.unique(i, return_inverse=True)
    return len(u), inv.ravel()


def remplit(A, m):
    """Etend les couleurs hors des ilots (pyramide) : pas de liseres dans les mipmaps."""
    niv = [(A * m[..., None], m.astype(np.float32))]
    while niv[-1][0].shape[0] > 4:
        a, w = niv[-1]
        h = a.shape[0] // 2
        niv.append((a.reshape(h, 2, h, 2, -1).sum((1, 3)), w.reshape(h, 2, h, 2).sum((1, 3))))
        s = np.maximum(niv[-1][1], 1e-6)
        niv[-1] = (niv[-1][0] / s[..., None] * np.minimum(s, 1)[..., None], np.minimum(s, 1))
    a, w = niv[-1]
    r = a / np.maximum(w, 1e-6)[..., None]
    for a, w in niv[-2::-1]:
        r = r.repeat(2, 0).repeat(2, 1)
        r = np.where(w[..., None] > .01, a / np.maximum(w, 1e-6)[..., None], r)
    return r.astype(np.float32)


def large(I, m, q):
    """Moyenne large d'une image d'ilots : reduite, floutee, agrandie."""
    n = m.shape[0] // q
    w = m.astype(np.float32).reshape(n, q, n, q).sum((1, 3))
    a = I.reshape(n, q, n, q, -1).sum((1, 3))
    k = np.exp(-(np.arange(-4, 5) / 1.9) ** 2 / 2)
    X = np.concatenate([a, w[..., None]], 2)
    for ax in (0, 1):
        X = sum(np.roll(X, i - 4, ax) * v for i, v in enumerate(k))
    X = X[..., :-1] / np.maximum(X[..., -1:], 1e-6)
    return X.repeat(q, 0).repeat(q, 1).astype(np.float32)


def fond(A, m, r=2):
    """Fond le grain de l'occlusion dans les ilots, sans baver au dela."""
    k = np.exp(-(np.arange(-r, r + 1) / (r * .55)) ** 2 / 2).astype(np.float32)
    X = np.concatenate([A * m[..., None], m[..., None].astype(np.float32)], 2).astype(np.float32)
    for ax in (0, 1):
        X = sum(np.roll(X, i - r, ax) * q for i, q in enumerate(k))
    return np.where(m[..., None], X[..., :-1] / np.maximum(X[..., -1:], 1e-6), A).astype(np.float32)


def peins(R, t, avant=(0, 0, 0), pied=None, force=1.0):
    """Rendu net et moderne : degrades lisses, couleurs franches, aretes dessinees, metal a reflets peints, degats rares et lisibles.
    R : passes brutes. Renvoie couleur, masques et normale objet peints (images completes) et le masque d'ilots."""
    m = R["P"][:, :, 0] > 100
    g = {k: (fond(v, m) if k in ("M", "E", "U") else v)[m] for k, v in R.items()}
    P, N = g["P"] - 5000, norme(g["O"] * 2 - 1)
    C, occ, rg, met = g["C"].copy(), g["M"][:, 0], g["M"][:, 1], g["M"][:, 2]
    team, emi, doux = g["A"][:, 0], np.clip(g["A"][:, 1], 0, 1), g["A"][:, 2]
    ar, con, cav = np.clip(g["E"][:, 0], 0, 1), g["E"][:, 1], g["E"][:, 2]
    br, na = g["S"][:, 0] - .5, g["S"][:, 1] - .5
    ne = (team > .5)[:, None]                                          # couleurs d'equipe : gris neutres
    us = GR.get("degats", 1.0)
    fis, ecl, sale = ss(.40, .90, g["U"][:, 0]) * .80 * us, ss(.25, .80, g["U"][:, 1]) * .70 * us, g["U"][:, 2] * .22 * us
    Np = norme(N + (norme(g["W"] * 2 - 1) - N) * .72 * us)
    # Aretes ravivees : l'ecart entre la normale et sa moyenne alentour est amplifie, les plans se lisent comme tailles au ciseau
    I = np.zeros((*m.shape, 3), np.float32)
    I[m] = Np
    fl = large(I, m, max(1, m.shape[0] // 512))[m]
    vif = GR.get("vif", .85) * (1 - np.clip(doux, 0, 1) * .8)[:, None]
    Nv = norme(Np + (Np - norme(fl)) * vif)
    Np = norme(Np + (Np - norme(fl)) * vif * .55)

    # Couleur de base : franche, avec une lente derive de teinte a l'echelle de l'objet
    lum = C @ np.array((.3, .59, .11), np.float32)
    base = np.maximum(lum[:, None] + (C - lum[:, None]) * np.where(ne, 1, 1.16), 0)
    base *= (1 + na * .24 + br * .07 * (1 - np.clip(doux, 0, 1)))[:, None]
    base *= 1 + np.where(ne, 0, 1) * na[:, None] * np.array((.10, 0, -.12), np.float32) * (1 - np.clip(doux, 0, 1) * .6)[:, None]

    # Lumiere peinte : un seul grand degrade, du bleu dans l'ombre vers le chaud en haut
    k = np.array((avant[0] * .55 - .18, avant[1] * .55 - .10, .80), np.float32)
    k /= np.linalg.norm(k)
    s = ss(-.70, .95, Nv @ k)[:, None]
    froid = np.where(ne, (.58, .58, .58), (.55, .55, .72)).astype(np.float32)
    chaud = np.where(ne, (1.26, 1.26, 1.26), (1.30, 1.23, 1.10)).astype(np.float32)
    c = base * (froid + (chaud - froid) * s)
    c *= (1 + .13 * ss(.02, .16, br) - .13 * ss(-.02, -.16, br))[:, None] ** (1 - np.clip(doux, 0, 1) * .7)[:, None]      # quelques coups de pinceau francs dans le sens de la matiere
    if not pied:                                                       # decor : le haut prend la lumiere, le bas se fond dans l'ombre
        z0, z1 = np.percentile(P[:, 2], (2, 98))
        z = ss(z0, z1, P[:, 2])[:, None]
        c *= .80 + .30 * z
        c *= np.where(ne, 1, np.array((.92, .95, 1.10)) + (1 - np.array((.92, .95, 1.10))) * z)

    # Metal : ciel clair, ligne d'horizon sombre et rebond chaud, en bandes douces
    h = Np[:, 2] + .35 * (Np @ np.array(avant, np.float32))
    mt = (np.clip(met, 0, 1) * (1 - emi))[:, None]
    ref = .74 + .95 * ss(.18, .80, h) - .40 * np.exp(-((h - .02) / .20) ** 2) - .30 * ss(.86, 1.0, h)
    c = c * (1 + mt * (ref - 1)[:, None]) + mt * base * (np.exp(-((h + .55) / .26) ** 2) * .42)[:, None] * np.array((1.4, 1.05, .75), np.float32)
    c += mt * (np.exp(-((h - .74) / .10) ** 2) * .045)[:, None]

    # Creux : bleu nuit fondu, puis trait net dans les jointures
    c *= np.where(ne, (.30, .30, .30), (.26, .23, .36)) + np.where(ne, (.70,) * 3, (.74, .77, .64)) * ss(.02, .88, occ)[:, None]
    c *= (1 - .62 * (1 - ss(.10, .58, con)) * (1 - doux * .55))[:, None]
    c *= (1 - .22 * cav * (1 - doux * .5))[:, None]
    c *= 1 - sale[:, None] * np.where(ne, (.42, .42, .42), (.40, .46, .56)).astype(np.float32)

    # Degats : cassure fraiche plus claire, fissure sombre
    lu0 = lum[:, None]
    c += ((base * 1.30 + lu0 * .30 + .010) * (.55 + .70 * s) - c) * ecl[:, None]
    c *= 1 - fis[:, None] * np.where(ne, (.80, .80, .80), (.84, .84, .76)).astype(np.float32)

    # Aretes : trait clair continu, plus vif vers le haut
    e = np.clip(ar * 1.45 * (1 - .5 * ecl) * (1 - fis) * ss(-.70, .45, N[:, 2]) * ss(.12, .55, occ), 0, 1)[:, None]
    hi = np.minimum(base * 2.15 + (.035 + lu0 * .36) * np.where(ne, (1, 1, 1), (1.0, .96, .88)), 1.05)
    c += (hi - c) * e * .88
    # Les pieds se perdent dans l'ombre, le haut accroche l'oeil
    if pied:
        z = ss(pied[0], pied[1], P[:, 2])[:, None]
        c *= pied[2] + (1.12 - pied[2]) * z
        c *= np.where(ne, 1, np.array((.90, .94, 1.12)) + (np.array((1.0, 1.0, 1.0)) - (.90, .94, 1.12)) * z)
    yeux = (doux > 1.2)[:, None]                                       # les yeux restent clairs et nets
    c = np.where(yeux, C * (.70 + .65 * ss(.1, .8, occ))[:, None], c)
    c = c * (1 - emi[:, None]) + C * (1 + br * .20)[:, None] * emi[:, None]
    mk = np.stack([ss(-.3, .5, con) * (.35 + .65 * occ) * .4 + .6 * occ, np.clip(np.maximum(rg, .36) + .03 - e[:, 0] * .10, .2, 1), met * .80], 1)

    def image(X):
        I = np.zeros((*m.shape, X.shape[1]), np.float32)
        I[m] = X
        return remplit(I, m)
    return image(np.clip(c, 0, 1)), image(mk), image(Np * .5 + .5), m, len(P), 0, 0