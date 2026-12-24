"""Pieces des deux epreuves : la Lice des Huit Fils et la Nuee (demande du 2026-12-23).

Lancer : pool.ps1 -Max 1 'kit_epreuves:essai roseeo roseef'     (apercu rapide sans cuisson -> preview\\epreuves_essai.png)
         pool.ps1 -Max 1 'kit_epreuves:roseeo roseef'            (cuisson, export SM_E_<Nom>, T_E_<Nom>_C/_N/_M)
         pool.ps1 -Max 1 'kit_epreuves:ligne RoseeO RoseeF'      (pieces finies relues, a la vraie camera du jeu)
         pool.ps1 -Max 1 'kit_epreuves:planche'                  (planche et notice)
Repere : pivot au sol, au centre, face vers +X, pied enterre de 20. Le Y de Blender est l'inverse de celui du jeu : le sud du jeu est -Y ici.
Methode des kits precedents : un modele detaille (couleur, usure, relief) projete sur un modele leger. Etiquettes :
  peau : fondu dans une peau commune   fin : reduit a part   lo : leger fait a la main   img : dans la texture seulement   roc : enveloppe
"""
import colorsys
import json
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import kit_terres_a as TA
import kit_terres_b as TB
from kit_terres_a import *
from kit_terres_b import cellules, dur, franc, lit_png, roc, terre, use, zone

SOL = -20.0
MESURES = os.path.join(OUT, "kit_epreuves.json")
RANGS = []


# ================================================================== Matieres
def mats():
    TA.mats()
    Q = U.M
    vif = dict(edge=.5, cavity=.5, ao=5, cool=0, genre=None)
    pl = dict(edge=1.2, cavity=.95, ao=10, bump=.25, bump_scale=.5, genre=None)
    pi = dict(edge=1.35, cavity=.95, ao=16, bump=.5, bump_scale=.22)
    # Fleurs
    Q["ros"] = paint("petale_rosee", (.004, .034, .046), (.012, .150, .175), (.070, .420, .420), .05, .5, tint=2.2, emis=.14, cool=0, **{**pl, "cavity": .85})
    Q["rosv"] = paint("petale_vif", (.020, .330, .360), (.090, .700, .680), (.480, .960, .860), .05, .4, tint=1.7, emis=.30, **vif)
    Q["goutte"] = paint("goutte_rosee", (.010, .230, .360), (.100, .640, .740), (.900, 1.0, 1.0), .05, .3, tint=2.6, emis=.48, **vif)
    Q["rosf"] = paint("petale_fane", (.030, .050, .054), (.095, .138, .138), (.215, .268, .245), .05, .85, tint=1.7, **pl)
    Q["feuv"] = paint("feuille_sombre", (.006, .018, .016), (.024, .060, .044), (.090, .165, .095), .05, .7, tint=1.7, **pl)
    Q["feuf"] = paint("feuille_seche", (.040, .030, .020), (.112, .088, .056), (.225, .185, .120), .05, .9, tint=1.6, **pl)
    Q["char"] = paint("chardon", (.022, .010, .040), (.076, .034, .118), (.200, .105, .275), .05, .7, tint=1.7, **pl)
    Q["chaf"] = paint("chardon_vide", (.034, .026, .036), (.096, .076, .092), (.200, .170, .180), .05, .9, tint=1.7, **pl)
    Q["viol"] = paint("violet_soie", (.070, .010, .190), (.220, .050, .480), (.520, .210, .840), .05, .55, tint=1.8, emis=.16, cool=0, **{**pl, "cavity": .8})
    Q["violv"] = paint("violet_vif", (.300, .050, .800), (.560, .200, 1.0), (.820, .520, 1.0), .05, .4, tint=1.5, emis=.34, **vif)
    Q["craq"] = paint("lueur_craquelure", (.500, .120, .010), (.960, .350, .045), (1.0, .740, .240), .05, .4, tint=1.3, emis=.50, **vif)
    Q["epin"] = paint("epine_or", (.180, .085, .016), (.520, .300, .070), (.960, .700, .270), .06, .40, .35, tint=1.6, **{**pl, "edge": 1.5})
    # Pierres
    Q["gres"] = paint("pierre_gres", (.150, .078, .036), (.400, .238, .120), (.660, .450, .255), .035, .88, tint=1.1, **pi)
    Q["gress"] = paint("pierre_gres_sombre", (.085, .042, .024), (.240, .134, .072), (.440, .280, .165), .035, .90, tint=1.0, **pi)
    Q["turq"] = paint("email_turquoise", (.006, .075, .085), (.018, .270, .270), (.130, .560, .500), .06, .28, tint=1.6, edge=1.5, cavity=.95, ao=8, bump=.15, cool=0, genre=None)
    Q["anc"] = paint("pierre_ancienne", (.042, .046, .062), (.122, .128, .156), (.270, .272, .294), .035, .84, tint=.9, moss=.10, **pi)
    Q["ancs"] = paint("pierre_ancienne_sombre", (.022, .025, .036), (.066, .071, .092), (.160, .164, .188), .035, .85, tint=.9, moss=.16, **pi)
    # Lumieres
    Q["filb"] = paint("fil_bleu_vif", (.030, .120, .700), (.160, .420, 1.0), (.720, .900, 1.0), .05, .35, tint=1.1, emis=.78, **vif)
    Q["filo"] = paint("fil_or_lueur", (.420, .150, .016), (.900, .460, .080), (1.0, .840, .400), .05, .45, tint=2.0, emis=.34, **{**vif, "cavity": .8})
    Q["filoc"] = paint("fil_or_creux", (.300, .070, .006), (.620, .200, .020), (.860, .400, .060), .05, .5, tint=1.0, emis=.30, **vif)
    Q["ambre"] = paint("lampe_ambre", (.60, .20, .020), (1.0, .50, .09), (1.0, .84, .40), .05, .4, tint=1.2, emis=.80, **vif)
    Q["nacre"] = paint("lueur_nacre", (.42, .46, .58), (.80, .84, .94), (1.0, 1.0, 1.0), .05, .25, tint=2.4, emis=.55, **{**vif, "edge": 1.2})
    Q["perl"] = paint("lueur_perle", (.250, .290, .390), (.580, .630, .750), (.960, .980, 1.0), .05, .22, tint=2.6, emis=.20, **{**vif, "edge": 1.4})
    Q["pris"] = paint("cristal_prisme", (.040, .006, .170), (.100, .018, .330), (.300, .110, .620), .05, .2, tint=1.7, emis=.06, **{**vif, "edge": 1.4})
    Q["cire"] = paint("cire_rouge", (.070, .006, .008), (.230, .022, .022), (.520, .110, .080), .05, .35, tint=1.0, **pl)
    Q["eclair"] = paint("lueur_eclair", (.050, .250, .800), (.300, .700, 1.0), (.800, .960, 1.0), .05, .3, tint=1.4, emis=.50, **vif)
    Q["sang"] = paint("fiole_rouge", (.110, .002, .006), (.480, .010, .018), (.950, .160, .080), .05, .2, tint=2.4, emis=.40, **{**vif, "edge": 1.2})
    # Glace
    Q["glac"] = paint("glace", (.014, .070, .140), (.060, .250, .400), (.360, .650, .800), .020, .16, tint=1.6, edge=1.7, cavity=.5, ao=16, bump=.25, bump_scale=.2, emis=.08, genre=None, cool=0, cav_col=(.01, .05, .12), edge_col=(.78, .93, 1.0))
    Q["glacv"] = paint("glace_vive", (.050, .260, .440), (.160, .560, .800), (.600, .900, .980), .030, .14, tint=1.2, edge=1.2, cavity=.3, ao=8, emis=.45, genre=None, cool=0, edge_col=(.85, .97, 1.0))
    Q["neig"] = paint("neige", (.30, .39, .55), (.56, .66, .80), (.78, .85, .92), .018, .72, edge=.35, cavity=.55, ao=26, bump=.22, bump_scale=.10, genre=None, cool=.15, cav_col=(.10, .17, .33), edge_col=(.88, .92, .96))
    # Betes et ronces
    Q["plum"] = paint("plume_noire", (.006, .006, .014), (.028, .026, .050), (.110, .104, .185), .05, .55, tint=1.6, edge=1.3, cavity=.9, ao=8, bump=.25, bump_scale=.5, genre=None)
    Q["ronc"] = paint("ronce_noire", (.010, .007, .010), (.040, .028, .034), (.130, .092, .096), .05, .65, tint=1.5, edge=1.4, cavity=.95, ao=9, bump=.45, bump_scale=.5, genre=None)
    Q["rougv"] = paint("rouge_vif", (.380, .010, .010), (.860, .050, .030), (1.0, .340, .200), .05, .4, tint=1.3, emis=.42, **vif)
    Q["ailp"] = paint("aile_sombre", (.020, .008, .012), (.075, .028, .030), (.210, .095, .070), .05, .8, tint=1.6, **pl)
    # Marais
    Q["maraf"] = paint("lanterne_marais", (.100, .400, .050), (.440, .950, .200), (.880, 1.0, .600), .05, .3, tint=1.2, emis=.66, **vif)
    Q["eaum"] = paint("eau_marais", (.004, .040, .034), (.016, .155, .115), (.150, .500, .330), .05, .12, tint=2.0, emis=.14, **vif)
    Q["eaumv"] = paint("eau_marais_vive", (.050, .320, .220), (.220, .720, .480), (.780, 1.0, .860), .05, .2, tint=2.0, emis=.30, **vif)
    Q["limon"] = paint("pierre_limon", (.022, .032, .026), (.076, .098, .078), (.190, .220, .165), .035, .85, tint=1.0, moss=.75, **pi)
    # Metaux et bois
    Q["orv"] = paint("metal_or", (.200, .095, .018), (.580, .340, .070), (1.0, .760, .290), .06, .32, .75, tint=.8, edge=1.6, cavity=.95, ao=6, bump=.2, bump_scale=.5, cool=.1, genre=None)
    Q["ferm"] = paint("metal_martele", (.034, .036, .048), (.104, .108, .134), (.290, .298, .340), .06, .42, .75, tint=.8, edge=1.6, cavity=.95, ao=10, bump=.35, bump_scale=.4)
    Q["laque"] = paint("bois_laque", (.012, .005, .022), (.050, .018, .082), (.160, .076, .225), .05, .55, tint=1.3, streak=(1, 1, .14), edge=1.4, cavity=.95, ao=10, bump=.4, bump_scale=.4)
    Q["indigo"] = paint("tissu_indigo", (.010, .010, .034), (.034, .032, .100), (.100, .094, .230), .05, .85, tint=.9, edge=.8, cavity=.95, ao=8, bump=.4, bump_scale=.6, genre=None)
    # Lice : seize fils du Grand Metier, etoffes
    for i in range(16):
        c = np.array(colorsys.hsv_to_rgb(i / 16, .86, 1.0)) ** 1.6
        c = c / max(c @ np.array((.30, .55, .15)), .22) * .34
        c = np.clip(c, .012, 1.0)
        Q["f%02d" % i] = paint("fil_%02d" % i, tuple(c * .30), tuple(c * .95), tuple(np.clip(c * .8 + .32, 0, 1)), .05, .4, tint=1.3, emis=.46, **vif)
    Q["etoff"] = paint("tissu_equipe", (.20, .20, .20), (.42, .42, .42), (.66, .66, .66), .05, .9, tint=1.2, team=1, streak=(1, 1, .22), edge=.7, bump=.35, bump_scale=.9, cool=0, cav_col=(.05, .05, .05), genre=None)
    Q["pourp"] = paint("tissu_pourpre", (.050, .006, .014), (.190, .022, .038), (.420, .080, .080), .04, .88, tint=1.3, streak=(1, 1, .2), edge=.9, cavity=.95, ao=14, bump=.4, bump_scale=.5, genre=None)
    Q["brun"] = paint("tissu_brun", (.034, .022, .018), (.110, .072, .054), (.230, .165, .120), .04, .9, tint=1.2, streak=(1, 1, .2), edge=.9, cavity=.95, ao=14, bump=.4, bump_scale=.5, genre=None)
    Q["olive"] = paint("tissu_olive", (.022, .030, .022), (.074, .096, .066), (.170, .205, .135), .04, .9, tint=1.2, streak=(1, 1, .2), edge=.9, cavity=.95, ao=14, bump=.4, bump_scale=.5, genre=None)
    Q["ecorce"] = paint("ecorce_brune", (.024, .017, .013), (.082, .060, .044), (.200, .158, .118), .05, .88, tint=1.2, streak=(1, 1, .3), edge=1.3, cavity=.95, ao=12, bump=.6, bump_scale=.4, genre=None)
    Q["acie"] = paint("metal_acier", (.070, .076, .094), (.225, .240, .280), (.560, .585, .640), .05, .34, .8, tint=1.0, edge=1.5, cavity=.95, ao=8, bump=.25, bump_scale=.5, genre=None)
    Q["lavf"] = paint("lave_vive", (.200, .016, .002), (.900, .170, .014), (1.0, .560, .110), .05, .5, tint=1.5, emis=.55, **vif)
    Q["lave"] = paint("lave_froide", (.007, .006, .008), (.027, .023, .026), (.092, .076, .074), .03, .9, tint=1.4, edge=1.3, cavity=.95, ao=14, bump=.55, bump_scale=.3, genre=None)
    synchro()


def debut():
    reset()
    mats()


# ================================================================== Livraison
def coque(q, n, sol):
    """Leger d'un rocher : enveloppe de ses points, reduite a n triangles."""
    P = getV(q).copy()
    P[:, 2] = np.maximum(P[:, 2], sol - 1.5)
    return net(KA.reduire(enveloppe(P[::max(1, len(P) // 6000)], "anc"), max(12, n)), 38)


def rase(o, z):
    b = bmesh.new()
    b.from_mesh(o.data)
    bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], dist=1e-4, plane_co=(0, 0, z), plane_no=(0, 0, 1), clear_inner=True)
    b.to_mesh(o.data)
    b.free()
    return o


def note(nom, d):
    T = json.load(open(MESURES)) if os.path.exists(MESURES) else {}
    T[nom] = d
    json.dump(T, open(MESURES, "w"), indent=0, sort_keys=True)


def vues(nm, cible, dist, az, el, sol=True, px=440, arg=False):
    """Trois quarts, camera du jeu cote face (+X), camera du jeu cote sud (-Y ici)."""
    s = terre() if sol else None
    A = []
    for a, e in ((az, el),) if arg else ((az, el), (0, 56), (-90, 56)):
        preview("_t_" + nm, cible, dist, az=a, el=e, samples=24, res=(px, px))
        p = os.path.join(PREVIEW, "_t_" + nm + ".png")
        A.append(lit_png(p))
        os.remove(p)
    if s:
        bpy.data.objects.remove(s)
    return A


def rendre(o, nom, cotes, budget, res=1024, part=.6, sol=SOL, maille=None, saillie=None, dist=None, cible=None, az=-38, el=32, touche=None, serre=1.0, cache=True, ilot=None, miettes=90):
    """Assemble, cale dans les cotes, fabrique le leger, cuit, exporte SM_E_<Nom>, fait les apercus. sol=None : objet libre (arme, objet a ramasser) pose juste sur z = 0."""
    nm = "SM_E_" + nom
    G = {k: [] for k in ("peau", "fin", "img", "masse", "lo", "roc")}
    for q in o:
        if q:
            G[q.get("m", "img")].append(q)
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
    P = np.concatenate([getV(q) for k in ("peau", "fin", "lo", "roc") for q in G[k]])
    v = P[P[:, 2] > -1] if sol is not None else P
    a, z = v.min(0), v.max(0)
    X, Y, H_ = cotes
    base = a[2] if sol is None else 0.0
    log(nm, "brut X %.0f..%.0f Y %.0f..%.0f Z %.0f..%.0f" % (a[0], z[0], a[1], z[1], P[:, 2].min(), z[2]), "cotes", cotes, sum(tris(q) for k in ("peau", "fin", "img", "roc") for q in G[k]), "triangles detailles", {k: len(q) for k, q in G.items()})
    c = np.array(((a[0] + z[0]) / 2, (a[1] + z[1]) / 2, base))
    k = np.array((X / (z[0] - a[0]), Y / (z[1] - a[1]), H_ / (z[2] - base)))
    log("calage", k.round(3), "ATTENTION" if k.min() < .92 or k.max() > 1.09 else "")
    for q in tout:
        setV(q, (getV(q) - c) * k)
    dim = float(max(cotes))
    h = maille or float(np.clip(dim / 160, .5, 4.0))
    L = []
    n_lo = sum(tris(q) for q in G["lo"])
    reste = max(40, budget - n_lo)
    sep = G["fin"] + G["roc"]
    n_peau = reste * (part if sep else 1.0) if G["peau"] or G["masse"] else 0
    if sep:
        w = np.array([aire(q) ** .62 * q.get("poids", 1.0) for q in sep])
        nf = np.maximum(w / w.sum() * (reste - n_peau), 10)
        L += [coque(q, float(n), -1e4 if sol is None else sol) if q["m"] == "roc" else allegee(q, float(n)) for q, n in zip(sep, nf)]
    if n_peau:
        src = fusion(G["peau"] + G["masse"])
        L.append(tendre(src, n_peau, h, -1e4 if sol is None else sol - 1.3 * h - 1.5, serre, miettes))
        bpy.data.objects.remove(src)
    L += [copy(q) for q in G["lo"]]
    for q in L:
        q.data.materials.clear()
        for w in list(q.data.color_attributes):
            q.data.color_attributes.remove(w)
    lo = join(L, nm)
    if sol is not None:
        rase(lo, sol)
    oriente(lo)
    if cache:
        voir(lo)
    dos_visibles(lo)
    log("leger :", tris(lo), "triangles, dont a la main", n_lo)
    for q in G["masse"] + G["lo"]:
        bpy.data.objects.remove(q)
    hi = join(G["peau"] + G["fin"] + G["img"] + G["roc"], nm + "_hi")
    dist = dist or dim * 1.75 + 40
    cible = cible or (0, 0, H_ * .42)
    if ESSAI[0]:
        lo.hide_render = True
        A = vues(nm, cible, dist, az, el)
        lo.hide_render, hi.hide_render = False, True
        lo.data.materials.clear()
        lo.data.materials.append(paint("argile", (.2, .2, .21), (.3, .3, .31), (.4, .4, .4), edge=.0, ao=6, genre=None))
        A += vues(nm, cible, dist, az, el, arg=True)
        RANGS.append(np.concatenate(A, 1))
        bpy.data.objects.remove(hi)
        bpy.data.objects.remove(lo)
        return
    redresse(hi, lo)
    saillie = ecart(hi, lo, saillie or max(1.2, h * 1.1))
    unwrap(lo, 62, ilot or (.003 if res >= 2048 else .005 if res >= 1024 else .009))
    cuit(hi, lo, nm[3:], res, touche=touche or float(np.clip(dim * .012, .5, 5)), saillie=saillie)
    bpy.data.objects.remove(hi)
    P = getV(lo)
    v = P[P[:, 2] > -1]
    m = np.ptp(v, axis=0)
    log("COTES %s : %.0f x %.0f x %.0f (X x Y x H) bas %.0f, %d triangles" % (nom, m[0], m[1], P[:, 2].max(), P[:, 2].min(), tris(lo)))
    note(nom, dict(x=round(float(m[0])), y=round(float(m[1])), h=round(float(P[:, 2].max())), bas=round(float(P[:, 2].min())), tri=tris(lo), res=res))
    export(lo, nm)
    A = vues(nm, cible, dist, az, el)
    save_png(nm, np.concatenate(A, 1), folder=PREVIEW)
    RANGS.append(np.concatenate(A, 1))
    bpy.data.objects.remove(lo)


# ================================================================== Outils de forme
def feuille(o, f, mats_, nu=26, nv=36, lu=4, lv=6, ep=1.6, t=.5, k=None, rel=None, us=None, vs=None, bout=6.0):
    """Lame fermee a bords minces (petale, feuille, aile, etoffe epaisse) : f(u, v, fin) -> points du milieu, u de -1 a 1, v de 0 a 1.
    k(u, v) : numero de matiere, rel(u, v) : relief en cm, t(u, v) : teinte."""
    mats_ = [mats_] if isinstance(mats_, str) else list(mats_)
    out = []
    for A, B, m in ((np.linspace(-1, 1, nu), np.linspace(0, 1, nv), "img"), (np.linspace(-1, 1, lu) if us is None else np.asarray(us, float), np.linspace(0, 1, lv) if vs is None else np.asarray(vs, float), "lo")):
        fin = m == "img"
        u, v = np.meshgrid(A, B, indexing="ij")
        a, b = u.shape
        P = np.stack(np.broadcast_arrays(*f(u, v, fin)), -1).astype(float)
        n = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1))
        n /= np.linalg.norm(n, axis=2)[..., None] + 1e-9
        e = ep / 2 * np.sqrt(np.clip(1 - np.abs(u) ** 5, 0, 1)) * np.clip(1 - np.abs(2 * v - 1) ** bout, 0, 1) ** .5
        R = rel(u, v) if rel and fin else 0 * u
        T, D = P + n * (e + R)[..., None], P - n * (e - .6 * R)[..., None]
        bord = (np.arange(a)[:, None] % (a - 1) == 0) | (np.arange(b)[None] % (b - 1) == 0)
        T[bord] = D[bord] = P[bord]
        i0 = np.arange(a * b).reshape(a, b)
        i1 = i0.copy()
        i1[~bord] = a * b + np.arange(int((~bord).sum()))
        V = np.concatenate([T.reshape(-1, 3), D[~bord]])
        F = [(i0[i, j], i0[i + 1, j], i0[i + 1, j + 1], i0[i, j + 1]) for i in range(a - 1) for j in range(b - 1)]
        F += [(i1[i, j + 1], i1[i + 1, j + 1], i1[i + 1, j], i1[i, j]) for i in range(a - 1) for j in range(b - 1)]
        q = mesh("feuille", V, F, M[mats_[0]], fin)
        if fin:
            net(q, 48)
            tt = np.clip(np.broadcast_to(t(u, v) if callable(t) else np.asarray(t, float), u.shape), 0, 1)
            set_col(q, "tint", np.r_[tt.reshape(-1), tt[~bord]].astype(np.float32))
            for w in mats_[1:]:
                q.data.materials.append(M[w])
            if k:
                kk = np.broadcast_to(k((u[:-1, :-1] + u[1:, 1:]) / 2, (v[:-1, :-1] + v[1:, 1:]) / 2), (a - 1, b - 1)).reshape(-1).astype(np.int32)
                q.data.polygons.foreach_set("material_index", np.r_[kk, kk])
        out.append(mode(q, m))
    o += out
    return out


def pique(o, K, R, mat, mat2=None, f2=.6, n=14, seg=7, k=3, ln=3, t=(.3, .8), lo=True, gros=1.12, strie=0.0):
    """Epine, filament, brin : tube effile dans la texture, tube a k pans et ln anneaux dans le maillage. mat2 : matiere de la pointe a partir de f2."""
    S = echine(K, n) if len(K) > 2 else np.linspace(np.asarray(K[0], float), np.asarray(K[1], float), n)
    r = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(R)), R)
    q = tube(S, r, seg, M[mat])
    if strie:
        P = getV(q)
        w = np.r_[np.tile(np.cos(np.arange(seg + 1) * math.pi), n), 0, 0]
        setV(q, P + getN(q) * (w * np.r_[np.repeat(r, seg + 1), 0, 0] * strie)[:, None])
    set_col(q, "tint", np.r_[np.repeat(np.linspace(t[0], t[1], n), seg + 1), t[0], t[1]].astype(np.float32))
    if mat2:
        q.data.materials.append(M[mat2])
        mi = np.r_[np.repeat(np.arange(n - 1), seg) >= f2 * (n - 1), np.zeros(seg, bool), np.ones(seg, bool)]
        q.data.polygons.foreach_set("material_index", mi.astype(np.int32))
    o.append(mode(q, "img"))
    if lo:
        j = np.linspace(0, n - 1, ln).round().astype(int)
        o.append(mode(boyau(S[j], np.maximum(r[j] * gros, .12), k, mat), "lo"))
    return q


def anneau_(pr, seg, mat, smooth=True):
    """Tour d'un profil ferme (piece trouee, bague)."""
    n = len(pr)
    a = np.arange(seg) / seg * TAU
    V = [(math.cos(b) * r, math.sin(b) * r, z) for r, z in pr for b in a]
    F = [(i * seg + j, i * seg + (j + 1) % seg, ((i + 1) % n) * seg + (j + 1) % seg, ((i + 1) % n) * seg + j) for i in range(n) for j in range(seg)]
    return mesh("anneau", V, F, M[mat], smooth)


def petale(o, K, W, seed, mats_, cup=.35, ep=1.8, lu=5, lv=7, tors=0.0, dent=.08, lueur=.78, nerf=.8, veines=9, teint=(.12, .62), epines=0, vs=None, pli=1.25):
    """Petale ou feuille le long d'un profil K (rayon, hauteur), largeurs W ; bords mordus, nervures en relief, qui luisent si deux matieres."""
    C = echine([(r, 0, z) for r, z in K], 80)
    Ws = echine([(i, 0, w) for i, w in enumerate(W)], 80)[:, 2]
    T = np.gradient(C, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    s = np.linspace(0, 1, 80)
    g = rng(seed)
    ph = g.uniform(0, 50)

    def bords(u, v):
        q = np.stack([v * 5.5 + ph, np.sign(u) * 3.0 + 7, 0 * v], -1).reshape(-1, 3)
        return 1.07 - dent * 1.2 * np.clip(fbm(q, 3, seed) + .12, 0, 1).reshape(u.shape) * np.abs(u) ** 3

    def f(u, v, fin):
        w = np.maximum(np.interp(v, s, Ws), .35)
        if epines:                                           # dents piquantes : le leger prend les memes sommets
            tri_ = 1 - np.abs(np.mod(v * epines, 1) * 2 - 1)
            w = w * (.62 + .62 * tri_ * (v < .93))
        w = w * (bords(u, v) if fin else .95)                # le leger reste en dedans : pas de bord noir
        c, z = np.interp(v, s, C[:, 0]), np.interp(v, s, C[:, 2])
        tx, tz = np.interp(v, s, T[:, 0]), np.interp(v, s, T[:, 2])
        e = cup * w * np.abs(u) ** pli
        x, y = c - tz * e, u * w
        a = math.radians(tors) * v
        return x * np.cos(a) - y * np.sin(a), x * np.sin(a) + y * np.cos(a), z + tx * e

    def vein(u, v):
        p = np.mod(v * veines - np.abs(u) * 2.4, 1) - .5
        return np.exp(-(p / .15) ** 2) * (np.abs(u) > .07) * np.clip((.97 - np.abs(u)) / .2, 0, 1) * np.clip(v * 8, 0, 1)

    def rel(u, v):
        w = np.maximum(np.interp(v, s, Ws), .35)
        return nerf * (.55 * vein(u, v) + .8 * np.exp(-(u * w / 1.1) ** 2) - .15)
    te = lambda u, v: teint[0] + (teint[1] - teint[0]) * v + .15 * vein(u, v) * (.6 + .4 * np.sin(v * 31 + u * 5 + ph)) + .12 * np.exp(-(u / .08) ** 2)
    if len(mats_) > 1:
        kk = lambda u, v: ((v > lueur + .05 * np.sin(u * 5 + ph) - .16 * np.abs(u) ** 2) | (np.abs(u) < .045) & (v > .12) | (np.abs(u) > .93) & (v > .25)).astype(int)
    else:
        kk = None
    return feuille(o, f, mats_, *((30, 46) if kk is None else (44, 72)), lu, lv, ep, te, kk, rel, vs=vs)


def tour_(o, n, a0, fab, g=None, jeu=0.0):
    """n fois fab(i) -> liste, tourne autour de Z."""
    for i in range(n):
        o += pose(fab(i), Z3, (0, 0, a0 + i * 360 / n + (g.normal() * jeu if g is not None else 0)))


def boite_(o, X0, X1, Y0, Y1, Z0, Z1, seed, mat, n=9, b=1.6, ecl=.6, ch=None, t=None, lo=True, axe="z", bas=False, r=Z3):
    """Bloc taille et son double leger a aretes abattues."""
    q = taille(X1 - X0, Y1 - Y0, Z1 - Z0, seed, M[mat], n, b, ecl, .4)
    if t is not None:
        teinte(q, t)
    c = ((X0 + X1) / 2, (Y0 + Y1) / 2, Z0)
    L = [mode(q, "img")]
    if lo:
        x, y, z = (X1 - X0) / 2, (Y1 - Y0) / 2, Z1 - Z0
        L.append(bxc(-x, x, -y, y, 0, z, ch or min(x, y, z / 2) * .22, axe, (1, 1), mat, bas) if ch != 0 else bx(-x, x, -y, y, 0, z, mat, "" if bas else "b"))
    o += pose(L, c, r)
    return q


# ================================================================== 1. Rosee et chardon
def rosee(ouverte):
    """Fleur de rosee : corolle bleu-vert, goutte de lumiere tenue par ses etamines. 110 x 110 x 95 ; fermee, le meme pied, eteint."""
    debut()
    g = rng(100)
    o = []
    fe = "feuv" if ouverte else "feuf"
    for i in range(7):                                       # rosette de feuilles au sol
        L = []
        l = g.uniform(.86, 1.05)
        petale(L, [(5, 7), (20 * l, 15 + g.normal() * 2), (36 * l, 9), (50 * l, 2.0)], (4, 8.5, 7.4, .5), 110 + i, (fe,), .45, 1.6, 4, 9, dent=.10, veines=7, epines=4, vs=np.linspace(0, 1, 9))
        o += pose(L, Z3, (0, 0, i * 360 / 7 + g.normal() * 6 + 14))
    pr = [(15, -22), (13, 0), (8, 10), (6.6, 22), (9, 30), (14, 34), (.01, 35)]
    tourne(o, pr, "feuv" if ouverte else "feuf", 8, seed=120, bosse=1.2, pl=[(15, -22), (13, 0), (7.6, 12), (7, 24), (14, 34)])
    for i in range(6):                                       # racines qui sortent de terre
        a = math.radians(i * 60 + g.normal() * 9 + 40)
        c, s = math.cos(a), math.sin(a)
        pique(o, [(c * 7, s * 7, 9), (c * 15, s * 15, 5), (c * 24, s * 24, -4)], (4.0, 2.8, 1.4), "feuv" if ouverte else "feuf", t=(.2, .5), k=4, strie=.12)
    if ouverte:
        ma = ("ros", "rosv")
        tour_(o, 7, 8, lambda i: (petale(L := [], [(6, 31), (22, 36 + (i % 2) * 5), (42, 42 + (i % 2) * 7), (56, 36 + (i % 2) * 10)], (5, 16, 16.5, 1.2), 130 + i, ma, .30, 2.0, 5, 7, dent=.12, lueur=.80), L)[1], g, 4)
        tour_(o, 5, 30, lambda i: (petale(L := [], [(5, 33), (16, 46), (27, 62), (38, 70 + (i % 2) * 4)], (4.5, 12.5, 12, 1.0), 140 + i, ma, .42, 1.8, 5, 7, dent=.10, lueur=.74), L)[1], g, 4)
        zz = [43, 45, 50, 57, 63, 70, 77, 84, 90, 95]        # la goutte
        rr = [.01, 6.6, 11.4, 13.6, 13.0, 10.0, 6.2, 3.2, 1.3, .01]
        S = echine([(r, 0, z) for r, z in zip(rr, zz)], 40)
        q = lathe([(max(.01, p[0]), p[2]) for p in S], 40, M["goutte"])
        P = getV(q)
        n = getN(q)
        ref = n @ np.array((.55, -.35, .76))                 # reflet dur, ventre plus profond, bord clair
        set_col(q, "tint", np.clip(.30 + .34 * np.clip((60 - P[:, 2]) / 16, -1, 1) * -1 + .5 * (ref > .93) + .35 * np.exp(-((ref + .15) / .16) ** 2), 0, 1).astype(np.float32))
        o += [mode(q, "img"), mode(lathe([(.01, 42.5), (10.6, 48.4), (14, 58), (10.6, 69.5), (4.2, 82), (.01, 95.6)], 9, M["goutte"], cap=False), "lo")]
        for i in range(7):                                   # etamines qui la tiennent
            a = i * TAU / 7 + .3
            c, s = math.cos(a), math.sin(a)
            h = g.uniform(-5, 5)
            pique(o, [(c * 5, s * 5, 33), (c * 16.5, s * 16.5, 44), (c * 18.5, s * 18.5, 62 + h), (c * 26, s * 26, 78 + h)], (1.7, 1.4, 1.1, .8), "ros", "rosv", .55, 18, 6, 3, 4, (.35, .9))
            o.append(mode(place(ico(2, M["epin"]), (c * 26.6, s * 26.6, 79 + h), s=(2.5, 2.5, 3.4)), "img"))
            o.append(mode(place(ico(1, M["epin"]), (c * 26.6, s * 26.6, 79 + h), s=(2.7, 2.7, 3.7)), "lo"))
        for i in range(26):                                  # perles d'eau sur les petales : posees ou le rayon tombe
            a, r = g.uniform(0, TAU), g.uniform(24, 50)
            B = B if i else BVHTree.FromPolygons([tuple(p) for q in o if q["m"] == "lo" for p in getV(q).tolist()], [tuple(int(k) + d for k in t) for q, d in zip([q for q in o if q["m"] == "lo"], np.r_[0, np.cumsum([len(q.data.vertices) for q in o if q["m"] == "lo"])]) for t in triangles(q)])
            h = B.ray_cast((math.cos(a) * r, math.sin(a) * r, 140), (0, 0, -1))
            if h[0] is not None and h[0].z > 30:
                o.append(mode(place(ico(2, M["goutte"]), (h[0].x, h[0].y, h[0].z + .4), s=g.uniform(.7, 1.6)), "img"))
        rendre(o, "RoseeO", (110, 110, 95), 1700, 1024, dist=250, cible=(0, 0, 40), touche=1.5, cache=False, saillie=1.8)
        return
    tour_(o, 6, 20, lambda i: (petale(L := [], [(6, 29), (17.5, 40), (18, 58), (9, 74), (1.5, 84 - (i % 3) * 4)], (6, 15, 14.5, 8, .8), 150 + i, ("rosf",), .62, 2.0, 5, 7, 34, dent=.14, teint=(.55, .12)), L)[1], g, 5)
    for i, (a, l) in enumerate(((35, 1), (170, .9), (268, 1.05))):      # trois petales tombants, bruns du bout
        L = []
        petale(L, [(6, 30), (20, 35), (31 * l, 24), (35 * l, 8)], (5, 11, 10, .8), 160 + i, ("rosf",), .30, 1.6, 5, 6, dent=.2, teint=(.5, .05))
        o += pose(L, Z3, (0, 0, a))
    for i in range(3):
        a = i * 2.2 + .6
        pique(o, [(math.cos(a) * 6, math.sin(a) * 6, 72), (math.cos(a) * 9, math.sin(a) * 9, 84), (math.cos(a) * 17, math.sin(a) * 17, 83)], (1.1, .9, .6), "feuf", t=(.4, .7))
    rendre(o, "RoseeF", (93, 93, 86), 1200, 1024, dist=250, cible=(0, 0, 36), touche=1.5, cache=False, saillie=1.8)


def roseeo():
    rosee(1)


def roseef():
    rosee(0)


def chardon(plein):
    """Chardon : boule d'ecailles tendue a craquer, la lumiere sort des joints, longues epines dorees, houppe violette. 120 x 120 x 105 ; vide : la peau a plat."""
    debut()
    g = rng(200)
    o = []
    n, rg = 11, 6

    def champ_(th, s):
        A, B = th / TAU * n + s * rg / 2, th / TAU * n - s * rg / 2
        return np.minimum(np.abs(A - np.round(A)), np.abs(B - np.round(B)))
    zc, R = 45.0, 32.0
    fe = "feuv" if plein else "feuf"
    for i in range(7 if plein else 0):                       # feuilles piquantes
        L = []
        l = g.uniform(.9, 1.06)
        petale(L, [(8, 6), (24 * l, 13 + g.normal() * 2), (42 * l, 8), (58 * l, 1.5)], (5, 9.5, 8.5, .5), 210 + i, (fe,), .5, 1.6, 4, 11, dent=.04, veines=10, epines=5, vs=np.linspace(0, 1, 11), nerf=1.0)
        o += pose(L, Z3, (0, 0, i * 360 / 7 + g.normal() * 5))
    tourne(o, [(13, -22), (12, 0), (9, 8), (12, 18), (.01, 20)] if plein else [(14, -22), (13, 0), (.01, 2)], fe, 7, seed=220, bosse=1.0)
    if plein:
        def boule(nt, ns, fin):
            s, th = np.meshgrid(np.linspace(0, 1, ns), np.arange(nt) / nt * TAU, indexing="ij")
            ph = np.radians(-66 + 130 * s)
            d = champ_(th, s)
            e = 5.0 * np.clip(d / .5, 0, 1) ** .55 if fin else 3.4
            r = R + e
            return np.stack([np.cos(th) * np.cos(ph) * r, np.sin(th) * np.cos(ph) * r, zc + np.sin(ph) * r * 1.05], -1), d, s, th
        X, d, s, th = boule(154, 100, True)
        q = nappe(X, "char", boucle=True, t=np.clip(.10 + 1.0 * np.clip(d / .5, 0, 1) + .12 * np.sin(s * 160), 0, 1))
        dehors(q, (0, 0, zc))
        o.append(mode(net(q, 40), "img"))
        s_ = np.linspace(.03, .97, 60)                       # la lumiere dans les joints, plus large vers le haut
        for i in range(n):
            for sg in (-1, 1):
                b, ph = (i + sg * s_ * rg / 2) * TAU / n, np.radians(-66 + 130 * s_)
                r = R + 1.0 + .5 * np.sin(s_ * 40 + i)
                w = (.55 + 1.0 * s_) * (1 + .35 * np.sin(s_ * 57 + i * 2.1 + sg))
                o.append(mode(teinte(tube(np.stack([np.cos(b) * np.cos(ph) * r, np.sin(b) * np.cos(ph) * r, zc + np.sin(ph) * r * 1.05], 1), w, 6, M["craq"]), .25 + .5 * ((i * 7 + sg) % 5) / 5), "img"))
        X, d, s, th = boule(11, 7, False)
        o.append(mode(dehors(nappe(X, "char", boucle=True), (0, 0, zc)), "lo"))
        for k in range(1, rg):                               # une epine par ecaille
            for j in range(n):
                th = (j + (k + 1) / 2) * TAU / n
                ph = math.radians(-66 + 130 * k / rg)
                u = np.array((math.cos(th) * math.cos(ph), math.sin(th) * math.cos(ph), math.sin(ph) * 1.05))
                p = u * (R + 3.4) + (0, 0, zc)
                l = (15, 20, 23.5, 22, 18)[k - 1] * g.uniform(.88, 1.08)
                u2 = u + (0, 0, .30) + g.normal(0, .06, 3)
                if p[2] + u2[2] * l < 3:
                    u2 = u + (0, 0, .75)
                pique(o, [p - u * 2.5, p + u * l * .5, p + u2 / np.linalg.norm(u2) * l], (3.9, 2.0, .25), "char", "epin", .30, 12, 7, 3, 3, (.5, .95))
        o.append(mode(lathe([(17, zc + 29), (12, zc + 34), (.01, zc + 35)], 24, M["craq"], cap=False), "img"))
        for i in range(34):                                  # houppe : trois couronnes de filaments
            c = i % 3
            a = i * 2.39996
            r0, r1, z1 = (12, 9, 5)[c], (31, 21, 11)[c] * g.uniform(.85, 1.1), (92, 101, 105)[c] + g.uniform(-4, 1.5)
            co, si = math.cos(a), math.sin(a)
            b = a + g.normal() * .16
            pique(o, [(co * r0, si * r0, zc + 27), (co * (r0 + 1.5), si * (r0 + 1.5), zc + 42), (math.cos(b) * r1, math.sin(b) * r1, z1)], (2.0, 2.1, .3), "viol", "violv", .58, 14, 6, 3, 3, (.15, .95))
        rendre(o, "CardonO", (120, 120, 105), 2300, 1024, dist=265, cible=(0, 0, 44), touche=1.5, cache=False, saillie=1.8)
        return

    # Vide : la peau a eclate en lambeaux, retournes a plat autour du trou
    for i in range(9):
        L = []
        l = g.uniform(.90, 1.08)
        ha = (i % 3) * 1.6
        petale(L, [(9, 9), (20, 15 + ha), (35 * l, 8 + ha), (47 * l, 2.4)], (6.5, 12.5, 9.5, .8), 230 + i, ("chaf", "chaf"), -.22, 2.2, 4, 6, dent=.26, veines=5, teint=(.75, .05), nerf=1.5)
        for sg in (-1, 1):                                   # les epines, molles, sur les bords
            for k, (r, w) in enumerate(((21, 11.5), (33 * l, 9.5))):
                a = sg * g.uniform(.35, .8)
                z = 11 + ha - 5 * k
                pique(L, [(r, sg * w * .75, z), (r + 9 * math.cos(a), sg * (w * .75 + 9 * abs(math.sin(a))), z + 1.5), (r + 21 * math.cos(a), sg * (w * .75 + 21 * abs(math.sin(a))), 1.4)], (3.0, 1.9, .25), "chaf", "epin", .48, 10, 6, 3, 3, (.3, .45))
        o += pose(L, Z3, (0, 0, i * 40 + g.normal() * 5))
    pr = [(16, -4), (17, 7), (14.5, 11.5), (11, 8), (7, 3.5), (.01, 2.6)]
    q = lathe(pr, 60, M["chaf"], cap=False)
    P = getV(q)
    a = np.arctan2(P[:, 1], P[:, 0])
    setV(q, P + np.stack([0 * a, 0 * a, 1.9 * np.sin(a * 9) * (P[:, 2] > 9)], 1))
    o += [mode(q, "img"), mode(lathe([(17, 0), (15.5, 11.5), (8, 4), (.01, 2.8)], 9, M["chaf"], smooth=False, cap=False), "lo"), mode(lathe([(9.5, 6.4), (7, 4.2), (.01, 3.3)], 30, M["void"], cap=False), "img")]
    for i in range(12):                                      # restes de houppe, encore violets
        a, r = i * 2.4, 14 + 3.5 * math.sqrt(i)
        c, s = math.cos(a), math.sin(a)
        pique(o, [(c * 5, s * 5, 3), (c * 10, s * 10, 15 + g.normal() * 2), (c * r, s * r, 23 - i * .6)], (1.5, 1.4, .3), "viol", "violv", .82, 10, 5, 3, 3, (.05, .6))
    rendre(o, "CardonF", (120, 120, 24), 1500, 1024, dist=250, cible=(0, 0, 8), touche=1.5, cache=False, saillie=1.8)

def cardono():
    chardon(1)


def cardonf():
    chardon(0)


# ================================================================== 2. Pilier de gres
def fut_gres(R, h, seed, mat="gres", fente=None):
    """Tambour cannele use par le vent : lits de gres, cannelures mangees, fentes. fente = (angle, pente, largeur, profondeur)."""
    q = KV.tambour(R, h, seed, mat, 14, .075, int(h / 2.6))
    P = getV(q)
    r = np.hypot(P[:, 0], P[:, 1])
    a = np.arctan2(P[:, 1], P[:, 0])
    k = sstep(R * .75, R * .96, r)
    lit = fbm(np.stack([0 * a + seed, a * .25, P[:, 2] / 9], 1), 4, seed)
    ero = np.clip(fbm(np.stack([np.cos(a) * 1.4, np.sin(a) * 1.4, P[:, 2] / 46 + seed], 1), 3, seed + 3) - .10, 0, 1)
    d = lit * 1.7 - ero * 8.5 * (.7 + .8 * np.abs(lit))
    if fente:
        for a0, pe, w, pr in fente:
            e = np.angle(np.exp(1j * (a - math.radians(a0) - pe * (P[:, 2] - h / 2) / R))) * R + 5 * fbm(np.stack([P[:, 2] / 14, 0 * a + seed, 0 * a], 1), 3, seed + 8)
            d = d - pr * np.clip(1 - np.abs(e) / w, 0, 1) ** .6
    n = np.stack([np.cos(a), np.sin(a), 0 * a], 1)
    setV(q, P + n * (d * k)[:, None])
    set_col(q, "tint", np.clip(.50 + 1.1 * lit - .5 * ero + .1 * rng(seed).normal(), 0, 1).astype(np.float32))
    return net(q, 32)


def mosaique(R, z, h, seed, n=30, trous=(), casse=.12):
    """Bande d'email turquoise : trois rangs de tesselles, des manques."""
    g = rng(seed)
    C, U_, V_, W, Hh = [], [], [], [], []
    for i in range(3):
        for j in range(n):
            a = (j + .5 * (i % 2)) * TAU / n
            if g.random() < casse or any(abs(math.remainder(a - math.radians(t), TAU)) < math.radians(w) * g.uniform(.6, 1.2) for t, w in trous):
                continue
            C.append((math.cos(a) * R, math.sin(a) * R, z + (i + .5) * h / 3))
            U_.append((-math.sin(a), math.cos(a), 0))
            W.append(TAU * R / n - 1.2)
    return ecailles(C, U_, ZZ, W, h / 3 - 1.2, 3.0, seed + 1, "turq", jeu=.05, ch=.25, dev=.03)


def chapiteau_gres(seed):
    """Chapiteau evase a feuilles plates et tailloir ecorne, base a z = 0, haut 104."""
    L = [fut_gres(47, 24, seed, "gres")]
    q = lathe([(.01, 18), (44, 18), (50, 22), (50, 28), (45, 31), (46, 44), (52, 58), (60, 68), (.01, 68)], 96, M["gres"])
    P = getV(q)
    a, r = np.arctan2(P[:, 1], P[:, 0]), np.hypot(P[:, 0], P[:, 1])
    f = np.abs(np.mod(a / TAU * 12, 1) - .5) * 2
    k = sstep(31, 36, P[:, 2]) * sstep(68, 60, P[:, 2]) * (r > 20)
    P[:, :2] *= (1 + k * (.10 * (f > .28) - .055 * (np.abs(f - .28) < .10)))[:, None]
    setV(q, P)
    setV(q, getV(q) + getN(q) * (fbm(getV(q) / 12, 4, seed) * 1.2)[:, None])
    L.append(teinte(net(q, 34), .55))
    q = bloc(128, 134, 38, seed + 2, "gres", 18, 7, 1.2, 1.2)
    P = getV(q)
    P[:, :2] *= (1 - .07 * np.clip((14 - P[:, 2]) / 14, 0, 1))[:, None]
    setV(q, P)
    eclat(q, (64, 55, 30), 42, seed + 3)                     # l'angle sud-est est parti
    eclat(q, (-67, -20, 40), 22, seed + 4)
    L.append(place(net(q, 28), (0, 0, 66)))
    return L


def pilier():
    """Colonne de gres fendue, tambours decales, morsure au tiers du bas, tout penche vers +X. 150 x 150 x 560."""
    debut()
    g = rng(300)
    o = [mode(place(bloc(134, 148, 54, 301, "gress", 18, 7, 1.4, 1.2), (-8, 0, -22)), "peau"), mode(place(bloc(116, 122, 26, 302, "gres", 16, 6, 1.4, 1.2), (-4, 0, 31), (0, 0, 3)), "peau")]
    q = lathe([(.01, 56), (55, 56), (58, 60), (57, 66), (50, 70), (52, 74), (47, 78), (.01, 78)], 90, M["gress"])
    setV(q, getV(q) + getN(q) * (fbm(getV(q) / 13, 4, 303) * 1.6)[:, None])
    o.append(mode(net(q, 34), "peau"))
    q = fut_gres(45, 88, 304, "gres", ((-20, .9, 4.5, 15), (150, -.5, 3, 9)))      # premier tambour, creve
    eclat(q, (40, -34, 78), 31, 305)
    o.append(mode(place(q, (0, 0, 76)), "peau"))
    haut_ = []                                               # tout ce qui penche, charniere a z = 164
    q = fut_gres(44, 98, 306, "gres", ((-26, -.8, 5, 16), (95, .6, 3, 8)))
    eclat(q, (44, -30, 4), 27, 307)
    haut_.append(place(q, (0, 0, 2), (0, 0, 9)))
    q = fut_gres(43.4, 92, 308, "gress", ((-40, .7, 4, 13), (200, .4, 3, 8)))
    haut_.append(place(q, (3.5, -3, 101), (0, 0, 31)))
    q = fut_gres(42.6, 92, 309, "gres", ((10, -.9, 4, 12),))
    haut_.append(place(q, (.5, 2, 193.5), (1, 0, 60)))
    haut_ += [place(k, (4, 1, 286), (1.0, 1.6, 0)) for k in chapiteau_gres(310)]
    haut_ = mode(haut_, "peau")
    haut_ += mode([place(mosaique(43.4, 0, 22, 312, 30, ((-30, 34),)), (.5, 2, 254)), place(mosaique(44.4, 0, 14, 313, 30, ((20, 30), (170, 24)), .2), (0, 0, 80))], "img")
    C, U_, V_, W = [], [], [], []                          # rosace d'email sur le tailloir, a moitie partie
    for r_, m_ in ((25, 18), (34, 24), (43, 30)):
        for j in range(m_):
            a = j * TAU / m_
            if g.random() < .16 or fbm(np.array([[math.cos(a) * 1.3, math.sin(a) * 1.3, 2.0]]), 2, 9)[0] > .12:
                continue
            c, s = math.cos(a), math.sin(a)
            C.append((c * r_, s * r_, 0)); U_.append((c, s, 0)); V_.append((-s, c, 0)); W.append(TAU * r_ / m_ - 1.4)
    haut_ += mode([place(ecailles(C, U_, V_, 7.4, W, 2.4, 345, "turq", jeu=.05, ch=.25, dev=.03), (4, 1, 390.6), (1.0, 1.6, 0))], "img")
    o += pose(haut_, (-6, 0, 163), (.5, 2.3, 0))
    for i, (x, y, s) in enumerate(((28, -36, 26), (40, -20, 19), (18, -44, 16))):      # cales tombees dans la morsure
        o.append(mode(place(caillou(s * 1.2, s, s * .8, 320 + i, "gress", 13, 3), (x, y, 158), tuple(g.uniform(-30, 30, 3))), "peau"))
    for i, (x, y, s, z) in enumerate(((62, -50, 32, 38), (56, 46, 20, 35), (-58, -54, 22, 35), (64, -8, 17, 35), (20, -64, 24, 36), (68, -66, 18, 34))):       # gravats sur le socle
        o.append(mode(place(caillou(s * 1.2, s, s * .8, 330 + i, ("gres", "gress")[i % 2], 13, 3), (x, y, z), tuple(g.uniform(-30, 30, 3))), "roc"))
    for z, a in ((222, 40), (330, 200)):                     # agrafes de fer tirees : elles cedent
        for s in (-1, 1):
            c, d = math.cos(math.radians(a)), math.sin(math.radians(a))
            t = np.array((-d, c, 0))
            p = np.array((c * 48 + 6, d * 48, z))
            o.append(mode(latte([p - t * 13 * s, p + (c * 2, d * 2, 0), p - t * 1.0 * s + (c * 2, d * 2, 0)], 6, 3, 340 + z, "rust", (0, 0, 1)), "img"))
    rendre(o, "Pilier", (150, 150, 560), 2900, 1024, .9, dist=1080, cible=(0, 0, 262), touche=3.4, maille=3.4, saillie=5, el=26)


def pilier_sol():
    """La meme, couchee le long de X et cassee en trois : le pied, le fut, le chapiteau. 560 x 170 x 130."""
    debut()
    g = rng(350)
    o = []

    def coupe(q, h, amp, seed):                              # cassure franche en haut du tambour
        return net(rabot(q, brisure(h, amp, seed, 42, 6)), 32)
    A = [place(bloc(134, 148, 54, 301, "gress", 18, 7, 1.4, 1.2), (0, 0, 0)), place(bloc(116, 122, 26, 302, "gres", 16, 6, 1.4, 1.2), (0, 0, 52), (0, 0, 3)), coupe(fut_gres(46, 122, 351, "gres", ((-150, .8, 5, 14), (170, -.6, 3, 9))), 92, 26, 352)]
    place(A[2], (0, 0, 76))
    A += [mosaique(46.6, 90, 14, 353, 30, ((160, 40),), .2)]
    o += pose(mode(A[:3], "peau") + mode(A[3:], "img"), (-280, 4, 61), (0, 90, 3))
    q = coupe(fut_gres(44, 196, 354, "gres", ((180, .5, 5, 14), (-120, -.7, 3.4, 10), (120, .5, 3, 8))), 168, 26, 355)
    P = getV(q)                                              # l'autre bout est casse aussi
    b = brisure(0, 24, 356, 42, 6)
    P[:, 2] = np.maximum(P[:, 2], 12 - b(P[:, 0], P[:, 1]))
    setV(q, P)
    o += mode(pose([net(q, 32)], (-86, -14, 40), (0, 90, -9)), "peau")
    B = [coupe(fut_gres(43, 118, 357, "gress", ((170, .8, 4, 12),)), 96, 22, 358)]
    B = [place(B[0], (0, 0, 0), (180, 0, 0))]                # cassure tournee vers le milieu
    B = mode([place(B[0], (0, 0, 78))] + [place(k, (0, 0, 74)) for k in chapiteau_gres(310)], "peau") + mode([mosaique(43.8, 44, 22, 359, 30, ((150, 40),))], "img")
    o += pose(B, (102, 2, 52), (0, 90, 4))
    for i in range(16):                                      # gravats entre les morceaux
        x = (-100, 96)[i % 2] + g.normal() * 22
        s = g.uniform(14, 40)
        y = g.uniform(-66, 66)
        o.append(mode(place(caillou(s * 1.2, s, s * .8, 360 + i, ("gres", "gress")[i % 2], 13, 3), (x, y, s * .2), tuple(g.uniform(-30, 30, 3))), "roc"))
    rendre(o, "PilierSol", (560, 170, 130), 2900, 1024, .84, dist=900, cible=(0, 0, 40), touche=3.4, maille=3.4, saillie=5, az=-62)


def piliersol():
    pilier_sol()


# ================================================================== 4. Passe
def passe():
    """Anneau de pierres sombres lace d'un seul fil bleu, chas d'aiguille sur la clef. 90 x 260 x 330 ; le vide au milieu fait 170 x 270."""
    debut()
    g = rng(400)
    o = []
    z0, ry, rz, H2 = 142.0, 108.0, 165.0, 45.0
    n = 13
    pt = lambda a, e=0.0: np.array((0, math.cos(a) * ry, z0 + math.sin(a) * rz)) + np.array((0, math.cos(a) / ry, math.sin(a) / rz)) / math.hypot(math.cos(a) / ry, math.sin(a) / rz) * e
    t = np.linspace(0, TAU, 721)                             # pas egal le long de l'ovale
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.array([pt(b) for b in t]), axis=0), axis=1))]
    ang = lambda f: float(np.interp(np.mod(f, 1) * L[-1], L, t))
    f0 = .25 - .5 / n                                        # la clef au sommet
    for i in range(n):
        a0, a, a1 = ang(f0 + i / n), ang(f0 + (i + .5) / n), ang(f0 + (i + 1) / n)
        if math.sin(a) * rz + z0 < -8:
            continue
        w = (90 if i == 0 else (76, 68, 72)[i % 3])
        h = H2 + (10 if i == 0 else (0, -4, 2)[i % 3])
        q = bloc(w, L[-1] / n + .4, h, 401 + i, ("ancs", "anc", "anc", "ancs", "mid")[(i * 2) % 5], 18, 5, 2.4, 1.9)
        eclat(q, (g.choice((-1, 1)) * w * .5, g.choice((-1, 1)) * L[-1] / n * .42, h * g.choice((.04, .96))), g.uniform(15, 25), 460 + i)
        P = getV(q)
        P[:, 1] *= 1 + (P[:, 2] - h / 2) / 128
        P[:, 2] -= h / 2
        setV(q, P)
        c = pt(a)
        nn = pt(a, 1) - c
        o.append(mode(place(q, tuple(c), (math.degrees(math.atan2(nn[2], nn[1])) - 90 + g.normal() * .8, 0, 0)), "peau"))
    for s in (-1, 1):                                        # sabots et marches de part et d'autre
        o.append(mode(place(bloc(86, 48, 52, 420 + s, "ancs", 13, 5, 1.6, 1.2), (0, s * 106, -22), (0, 0, s * 2)), "peau"))
        o.append(mode(place(bloc(58, 26, 74, 424 + s, "anc", 12, 5, 1.6, 1.2), (-4 * s, s * 116, -22), (s * 3, 0, 4)), "peau"))
    o.append(mode(place(bloc(84, 172, 26, 428, "ancs", 16, 4, 1.4, .9), (0, 0, -22)), "peau"))
    # Le fil : un seul, enroule autour de l'anneau, il traverse chaque joint en biais
    n_t = n * 40
    P, T0 = [], .25 + .5 / n + .012
    tours = n - 2
    for j in range(tours * 40 + 1):
        p = j / 40                                           # nombre de tours
        f = T0 + (p + .20 * math.sin(p * TAU)) / n
        a = ang(f)
        c, s = math.cos(p * TAU + 2.2), math.sin(p * TAU + 2.2)
        x = math.copysign(abs(c) ** .5, c) * 42.5
        e = math.copysign(abs(s) ** .5, s) * (H2 / 2 + 3.4)
        q = pt(a, e)
        q[0] = x
        P.append(q)
    P = np.array(P)
    P[:, 2] = np.maximum(P[:, 2], -30)
    cable(o, P, 2.9, 430, "filb", 2, 15, 4, .55, t=.55, seg=7)
    for q in o[-1:]:
        q["m"] = "lo"
    for i in range(1, n):                                    # gros points en croix sur les deux faces, a cheval sur les joints
        a = ang(f0 + i / n)
        if math.sin(a) * rz + z0 < 16:
            continue
        c, d = pt(a), pt(a + .02) - pt(a - .02)
        d /= np.linalg.norm(d)
        nn = pt(a, 1) - c
        for s in (-1, 1):
            for sg in (-1, 1):
                w = 39.5
                K = [c - d * 13 + nn * 11 * sg + (s * (w - 9), 0, 0), c - d * 10 + nn * 8.5 * sg + (s * w, 0, 0), c + (s * (w + 1.5), 0, 0), c + d * 10 - nn * 8.5 * sg + (s * w, 0, 0), c + d * 13 - nn * 11 * sg + (s * (w - 9), 0, 0)]
                o.append(mode(teinte(tube(echine(K, 16), [1.5] * 16, 6, M["filb"]), .35), "img"))
    for s in (-1, 1):                                        # chas d'aiguille sur la clef, noeuds du fil
        b = np.linspace(0, TAU, 41)
        o.append(mode(teinte(tube(np.stack([s * (45.4 + 0 * b), np.cos(b) * 7.5, 309 + np.sin(b) * 14], 1), [1.7] * 41, 7, M["filb"]), .7), "img"))
        o.append(mode(tube([(s * 45.4, 0, 294), (s * 45.4, 0, 286)], [1.7, .5], 6, M["filb"]), "img"))
        for sg in (-1, 1):
            K = echine([(s * 44, sg * 17, 296), (s * 46, sg * 15, 306), (s * 46, sg * 11, 318), (s * 42, sg * 12, 327)], 14)
            o.append(mode(teinte(tube(K, [1.5] * 14, 6, M["filb"]), .5), "img"))
    for i in range(8):                                       # eclats au pied
        s = g.uniform(8, 17)
        o.append(mode(place(caillou(s * 1.2, s, s * .8, 440 + i, "ancs", 12, 2), (g.uniform(-40, 40), (-1, 1)[i % 2] * g.uniform(84, 122), g.uniform(2, 6)), tuple(g.uniform(-30, 30, 3))), "img"))
    rendre(o, "Passe", (90, 260, 330), 3000, 1024, dist=720, cible=(0, 0, 150), touche=2.8, maille=2.4, saillie=3.6, az=-30, el=24)


# ================================================================== 5. Bobine
def lathe_lo(pr, n, mat, loc=Z3, r=Z3):
    return mode(place(lathe(pr, n, M[mat], smooth=False, cap=False), loc, r), "lo")


def bobine():
    """Bobine tombee, a demi renversee sur son fil qui se deroule : joues de bois noir cerclees de laiton, fil d'or lumineux, aiguille. 60 x 60 x 85."""
    debut()
    g = rng(500)
    L, o = [], []
    R, H0 = 18.5, 58.0
    for z0, s in ((0, 1), (H0, -1)):                         # joues taillees
        pr = [(.01, 0), (R * .5, 0), (R * .84, 0), (R, 2.0), (R, 6.0), (R * .80, 8.6), (R * .46, 9.4), (.01, 9.4)]
        q = lathe([(r, z0 + s * z) for r, z in pr], 48, M["poutre"], cap=False)
        P = getV(q)
        a = np.arctan2(P[:, 1], P[:, 0])
        setV(q, P * (1 - .035 * (np.abs(np.mod(a / TAU * 9 + .3 * s, 1) - .5) * 2)[:, None] * (1, 1, 0)) + getN(q) * (fbm(P / 7 + z0, 4, 501) * .8)[:, None])
        eclat(q, (R * math.cos(-1.9) * 1.12, R * math.sin(-1.9) * 1.12, z0 + s * 3), 8, 502)
        L.append(mode(net(q, 30), "img"))
        cercle(L, R + .4, z0 + s * 4.0, 4.4, 1.8, "laiton", 503 + int(z0), n=48, clous=8)
        for i in range(8):                                   # etoile de laiton clouee sur la joue
            a, l = i * TAU / 8 + .2, (15.5, 11.5)[i % 2]
            c, d = math.cos(a), math.sin(a)
            L.append(mode(tube([(c * 5.5, d * 5.5, z0 - s * .2), (c * 8, d * 8, z0 - s * .5), (c * l, d * l, z0 - s * .1)], (1.0, 1.5, .2), 4, M["laiton"]), "img"))
    L.append(mode(lathe([(4.2, H0 - 1), (6.0, H0), (6.0, H0 + 2.2), (3.8, H0 + 2.8), (3.5, H0 - 4), (.01, H0 - 5)], 20, M["laiton"], cap=False), "img"))
    L.append(mode(lathe([(.01, H0 - 1.5), (3.8, H0 - 1.5)], 14, M["void"], cap=False), "img"))
    n, m = 190, 44                                           # fil enroule, irregulier, plus sombre au creux
    z, a = np.meshgrid(np.linspace(8.4, H0 - 8.4, n), np.arange(m) / m * TAU, indexing="ij")
    u = (z - H0 / 2) / (H0 / 2 - 8.4)
    ph = (z / 4.6 + a / TAU + .12 * np.sin(a * 2 + z * .4)) * TAU
    r = 13.0 + 2.6 * (1 - u ** 4) + 1.9 * np.abs(np.cos(ph / 2)) ** .7 + .9 * np.sin(a + z * .19)
    q = nappe(np.stack([np.cos(a) * r, np.sin(a) * r, z], -1), "filo", boucle=True, t=np.clip(.0 + .75 * np.abs(np.cos(ph / 2)) + .25 * np.sin(z * .7 + a), 0, 1))
    q.data.materials.append(M["filoc"])
    q.data.polygons.foreach_set("material_index", (np.abs(np.cos(ph / 2)) < .38)[:-1].reshape(-1).astype(np.int32))
    L.append(mode(dehors(q, (0, 0, H0 / 2)), "img"))
    for i in range(4):                                       # tours laches en travers
        b = np.linspace(0, TAU, 40)
        w = g.uniform(-.5, .5, 2)
        L.append(mode(teinte(tube(np.stack([np.cos(b) * 18.0, np.sin(b) * 18.0, H0 / 2 + (i - 1.5) * 8 + np.cos(b) * 13 * w[0] + np.sin(b) * 13 * w[1]], 1), [1.15] * 40, 6, M["filo"]), .75), "img"))
    L.append(lathe_lo([(.01, 0), (R * .84, 0), (R + 1.2, 2), (R + 1.2, 6.2), (14, 9.6), (17.4, 20), (17.4, H0 - 20), (14, H0 - 9.6), (R + 1.2, H0 - 6.2), (R + 1.2, H0 - 2), (R * .84, H0), (6.0, H0 + .4), (4.6, H0 + 2.8), (.01, H0 - 1)], 12, "poutre"))
    K = [(10, -14, H0 - 14), (17.6, -8.6, H0 / 2 + 6), (18.6, -8, 14), (20.6, -9.4, 5)]
    pose(L, Z3, (-33, -12, 0))                               # le haut part vers le nord : la camera voit le fil
    zb = min(getV(q)[:, 2].min() for q in L)
    pose(L, (2, -11, -zb))
    o += L
    # Aiguille plantee contre la bobine, elle la retient
    p0, p1 = np.array((-19.0, 25.0, 0.0)), np.array((-8.0, 17.0, 85.0))
    d = (p1 - p0) / np.linalg.norm(p1 - p0)
    ln = float(np.linalg.norm(p1 - p0))
    A = [mode(lathe([(.1, 0), (1.5, 9), (1.9, 40), (2.2, ln - 20), (3.3, ln - 13), (2.9, ln - 5), (.6, ln)], 10, M["argent"]), "img"), mode(lathe([(.1, 0), (1.9, 12), (2.3, ln - 21), (3.5, ln - 13), (3.1, ln - 5), (.1, ln + .4)], 5, M["argent"], smooth=False, cap=False), "lo")]
    A.append(mode(place(ico(2, M["void"]), (0, 0, ln - 10), s=(4, 1.1, 4.4)), "img"))
    for q in A:
        aligne(q, p0, p0 + d, (0, 1, 0))
    o += A
    K = [(-8, 18, 74), (-12, 25, 55), (-20, 27, 30), (-24, 22, 10), (-28, 10, 2), (-28, -8, 1.8), (-18, -23, 1.8), (0, -28, 1.8), (17, -24, 1.8), (27, -8, 1.8), (27, 10, 1.8), (17, 24, 3), (0, 27, 6), (-14, 20, 8), (-17, 6, 6), (-6, 12, 10), (12, 18, 8), (22, 12, 3.4), (23, -4, 2.6), (15, -19, 2.4), (24, -26, 1.8)]
    cable(o, echine(K, 230), 1.8, 520, "filo", 2, 9, 4, .6, t=.7, seg=6)
    rendre(o, "Bobine", (60, 60, 85), 1400, 1024, sol=None, dist=190, cible=(0, 0, 36), touche=1.1, saillie=1.6)

# ================================================================== 6. Colis
def caisse_(nom, X, Y, Z, seed, bois, metal, lum, corde_m, riche):
    """Caisse a claire-voie : poteaux, traverses, planches disjointes sur un coeur de lumiere, ferrures, gros points de couture."""
    debut()
    g = rng(seed)
    o = []
    x, y = X / 2 - 3, Y / 2 - 3
    zb, zt = 5.0, Z - 9.0
    e = 7.4 if riche else 6.6
    o.append(mode(place(taille(2 * x - 9, 2 * y - 9, zt - zb + 2, seed, M[lum], 12, 1, 0, 0), (0, 0, zb)), "img"))       # la lumiere
    P = getV(o[-1])
    set_col(o[-1], "tint", np.clip(.5 + .7 * fbm(P / 13, 3, seed) + .25 * np.sin(P[:, 2] * .25), 0, 1).astype(np.float32))
    o.append(bx(-x + 2.6, x - 2.6, -y + 2.6, y - 2.6, SOL, zt + 2.4, bois[0], "b"))
    for k in range(4):                                       # quatre faces de planches
        W, D_ = (2 * y, x) if k % 2 == 0 else (2 * x, y)
        L = []
        n = 4 if riche else 4
        wl = (W - 2 * e) / n
        for i in range(n):
            c = -W / 2 + e + (i + .5) * wl
            j = g.uniform(1.6, 4.0)
            q = madrier((D_ - 3.0, c + g.normal() * .4, 0), (D_ - 3.0 + g.normal() * .5, c + g.normal() * 1.0, zt + .5), 4.2, wl - j, seed + 10 + k * 5 + i, bois[(i + k) % len(bois)], (1, 0, 0), usure=1.3, t=g.uniform(.2, .8))
            L.append(mode(q, "img"))
        if k in (0, 3):                                      # une planche fendue laisse passer un trait de lumiere
            L.append(mode(teinte(tube([(D_ - .6, 9, zb + 8), (D_ - .4, 7, zb + 15), (D_ - .4, 9.5, zb + 19), (D_ - .4, 6, zb + 28), (D_ - .4, 8, zb + 33), (D_ - .6, 5.5, zb + 47)], (.2, .7, 1.1, .9, .7, .15), 5, M[lum]), .8), "img"))
        for z, h in ((6.5, 11), (zt - 4.5, 11)):             # traverses hautes et basses
            L.append(mode(madrier((D_ - .5, -W / 2 + 2, z), (D_ - .5, W / 2 - 2, z), 6.4, h, seed + 40 + k + int(z), bois[1], (1, 0, 0), usure=1.0), "img"))
            L.append(bx(D_ - 3.4, D_ + 2.4, -W / 2 + 4, W / 2 - 4, z - h / 2, z + h / 2, bois[1], "x" + ("b" if z < 20 else "")))
        # fer plat en travers et ses clous, points de couture en croix
        zc = Z * .46
        for s in (-1, 1):
            cy = s * W * .20
            for d in (-1, 1):
                K = echine([(D_ - 4, cy - 7 * d, zc - 9), (D_ + 1.0, cy - 5.5 * d, zc - 7.5), (D_ + 1.9, cy, zc + d * .6), (D_ + 1.0, cy + 5.5 * d, zc + 7.5), (D_ - 4, cy + 7 * d, zc + 9)], 20)
                cable(L, K, 1.35, seed + 60 + k, corde_m, 2, 6, 3, .5, t=.6, seg=5)
        o += pose(L, Z3, (0, 0, 90 * k))
    for sx in (-1, 1):                                       # poteaux d'angle et cornieres
        for sy in (-1, 1):
            q = taille(e + 2.5, e + 2.5, Z - 4 + 20, seed + 70 + sx + 3 * sy, M[bois[2]], 10, 1.6, .8, .5)
            o.append(mode(place(q, (sx * (x - 1.6), sy * (y - 1.6), SOL)), "img"))
            w = e / 2 + 1.0
            o.append(place(bxc(-w, w, -w, w, SOL, Z - 4, 1.2, "z", (0, 1), bois[2]), (sx * (x - 1.6), sy * (y - 1.6), 0)))
            for z, h in ((1, 15), (Z - 18, 15)):
                q = taille(e + 5.4, e + 5.4, h, seed + 80 + sx + 3 * sy + z, M[metal], 9, 1.4, .3, .3)
                o.append(mode(place(q, (sx * (x - 1.4), sy * (y - 1.4), z)), "img"))
                w2 = e / 2 + 2.6
                o.append(place(bxc(-w2, w2, -w2, w2, z, z + h, 1.4, "z", (0, 1), metal), (sx * (x - 1.4), sy * (y - 1.4), 0)))
                rivets(rv := [], [(sx * (x - 1.4 + e / 2 + 2.8), sy * (y - 1.4), z + 4), (sx * (x - 1.4 + e / 2 + 2.8), sy * (y - 1.4), z + 11)], (sx, 0, 0), 1.2, "fer")
                rivets(rv, [(sx * (x - 1.4), sy * (y - 1.4 + e / 2 + 2.8), z + 4), (sx * (x - 1.4), sy * (y - 1.4 + e / 2 + 2.8), z + 11)], (0, sy, 0), 1.2, "fer")
                o += mode(rv, "img")
    # Couvercle : planches le long de X, un jour au milieu
    n = 5 if riche else 4
    wl = (2 * y - 4) / n
    for i in range(n):
        c = -y + 2 + (i + .5) * wl
        o.append(mode(madrier((-x + 1, c, zt + 3.8), (x - 1, c + g.normal() * .6, zt + 3.8 + g.normal() * .4), 4.4, wl - g.uniform(1.8, 3.6), seed + 100 + i, bois[(i + 1) % len(bois)], (0, 0, 1), usure=1.3, t=g.uniform(.25, .85)), "img"))
    o.append(bx(-x + 1, x - 1, -y + 2, y - 2, zt + 1.6, zt + 5.6, bois[0], "b"))
    for s in (-1, 1):                                        # deux barres et leurs clous
        q = madrier((s * x * .52, -y + 1, zt + 7), (s * x * .52, y - 1, zt + 7), 9, 4, seed + 120 + s, metal if riche else bois[2], (1, 0, 0), usure=.8)
        o += [mode(q, "img"), bx(s * x * .52 - 4.4, s * x * .52 + 4.4, -y + 1, y - 1, zt + 5.4, zt + 8.8, metal if riche else bois[2], "b")]
        rivets(rv := [], [(s * x * .52, -y + 5 + j * (2 * y - 10) / 4, zt + 9) for j in range(5)], (0, 0, 1), 1.4, "fer" if riche else "laiton")
        o += mode(rv, "img")
    if riche:                                                # sceau : une etoile de violet dans une rosace de laiton
        L = [mode(lathe([(.01, 0), (14, 0), (15, 1.4), (13, 3.2), (10.4, 3.2), (9.6, 1.8), (.01, 1.8)], 32, M["laiton"], cap=False), "img"), mode(lathe([(14.6, 0), (13.4, 3.4), (.01, 3.4)], 10, M["laiton"], smooth=False, cap=False), "lo")]
        S = [(math.cos(j * TAU / 16) * (9.4, 3.2, 6.4, 3.2)[j % 4], math.sin(j * TAU / 16) * (9.4, 3.2, 6.4, 3.2)[j % 4]) for j in range(16)]
        decoupe(L, S, 2.0, lum, (0, 0, 1.6), lo=False, t=.8)
        o += pose(L, (0, 0, zt + 7.0))
        for s in (-1, 1):                                    # anses
            b = np.linspace(0, math.pi, 17)
            fil(o, np.stack([np.cos(b) * 13, s * (y + 1 + 5 * np.sin(b)), Z * .70 - 11 * np.sin(b)], 1), 1.7, "laiton", 4, .4)
    else:                                                    # corde nouee par-dessus
        z = zt + 7.4
        K = [(0, -y - 3.4, 20), (0, -y - 3.6, z - 6), (0, -y + 1, z), (.6, -10, z + .6), (0, 0, z + 1.0), (-.6, 10, z + .6), (0, y - 1, z), (0, y + 3.6, z - 6), (0, y + 3.4, 20)]
        cable(o, echine(K, 90), 1.9, seed + 130, "chanvre", 3, 8, 4, .4, t=.55, seg=6)
        for s in (-1, 1):
            pique(o, [(0, 0, z + 1), (s * 5, 5 * s, z + 4), (s * 10, 3 * s, z + 1.4)], (1.9, 1.7, 1.2), "chanvre", t=(.5, .7))
        o.append(mode(place(ico(2, M["chanvre"]), (0, 0, z + 1.6), s=(3.6, 3.2, 2.6)), "img"))
    rendre(o, nom, (X, Y, Z), 1000 if not riche else 1300, 1024, dist=max(X, Y) * 2.15 + 40, cible=(0, 0, Z * .42), touche=1.5 if not riche else 1.8, saillie=1.8)


def colis():
    caisse_("Colis", 85, 85, 80, 600, ("wood", "poutre", "chene"), "fer", "ambre", "chanvre", False)


def colisr():
    caisse_("ColisR", 110, 110, 100, 650, ("laque", "laque", "poutre"), "laiton", "violv", "filo", True)


# ================================================================== 7. A ramasser
def tore(X, mat, smooth=True, t=None):
    """Surface fermee dans les deux sens depuis une grille (m, n, 3)."""
    X = np.asarray(X, float)
    m, n = X.shape[:2]
    F = [(i * n + j, i * n + (j + 1) % n, ((i + 1) % m) * n + (j + 1) % n, ((i + 1) % m) * n + j) for i in range(m) for j in range(n)]
    q = mesh("tore", X.reshape(-1, 3), F, M[mat], smooth)
    if t is not None:
        set_col(q, "tint", np.clip(np.broadcast_to(t, (m, n)), 0, 1).reshape(-1).astype(np.float32))
    return q


def lame(o, A, B, E, mats_, prof=((0, .2), (.4, 1), (1, 0)), nw=26, nv=64, lv=6, vs=None, t=.5, k=None, rel=None, lo=True, vif_=42):
    """Lame ou plume entre deux bords A(v) et B(v) ; prof : epaisseur relative du bord A (0) au bord B (1), E(v) : demi-epaisseur."""
    mats_ = [mats_] if isinstance(mats_, str) else list(mats_)
    pw, ph = np.array(prof, float).T
    out = []
    for fin in (True, False) if lo else (True,):
        w = np.linspace(0, 1, nw) if fin else pw
        v = np.linspace(0, 1, nv) if fin else (np.linspace(0, 1, lv) if vs is None else np.asarray(vs, float))
        W, V = np.meshgrid(w, v, indexing="ij")
        a, b = W.shape
        G = lambda f: np.stack(np.broadcast_arrays(*[np.asarray(c, float) + 0 * V for c in f(V)]), -1)
        P = G(A) * (1 - W)[..., None] + G(B) * W[..., None]
        n = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1))
        n /= np.linalg.norm(n, axis=2)[..., None] + 1e-9
        if n[..., 2].sum() < 0:
            n = -n
        h = np.interp(W, pw, ph) * (E(V) if callable(E) else E)
        R = np.asarray(rel(W, V)) * (h > .12) if rel and fin else 0 * W
        T, D = P + n * np.maximum(h + R, 0)[..., None], P - n * np.maximum(h + R, 0)[..., None]
        X = np.concatenate([T.reshape(-1, 3), D.reshape(-1, 3)])
        N = a * b
        i0 = np.arange(N).reshape(a, b)
        F = [(i0[i, j], i0[i + 1, j], i0[i + 1, j + 1], i0[i, j + 1]) for i in range(a - 1) for j in range(b - 1)]
        F += [tuple(N + q for q in f[::-1]) for f in F]
        c = [i0[i, 0] for i in range(a)] + [i0[a - 1, j] for j in range(1, b)] + [i0[i, b - 1] for i in range(a - 2, -1, -1)] + [i0[0, j] for j in range(b - 2, 0, -1)]
        F += [(c[i], c[i - 1], c[i - 1] + N, c[i] + N) for i in range(len(c))]
        q = mesh("lame", X, F, M[mats_[0]], fin)
        if fin:
            tt = np.clip(np.broadcast_to(t(W, V) if callable(t) else np.asarray(t, float), W.shape), 0, 1).reshape(-1)
            set_col(q, "tint", np.r_[tt, tt].astype(np.float32))
            for m in mats_[1:]:
                q.data.materials.append(M[m])
            if k:
                kk = np.broadcast_to(k((W[:-1, :-1] + W[1:, 1:]) / 2, (V[:-1, :-1] + V[1:, 1:]) / 2), (a - 1, b - 1)).reshape(-1).astype(np.int32)
                q.data.polygons.foreach_set("material_index", np.r_[kk, kk, np.zeros(len(c), np.int32)])
        bm = bmesh.new()
        bm.from_mesh(q.data)
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=.02)
        bmesh.ops.dissolve_degenerate(bm, edges=bm.edges[:], dist=.01)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        bm.to_mesh(q.data)
        bm.free()
        if fin:
            net(q, vif_)
        out.append(mode(q, "img" if fin else "lo"))
    o += out
    return out


def facettes(q, seed, a=.15, b=.95):
    """Chaque facette franche recoit sa valeur (cristal, glace)."""
    return KC.pans_teintes(q, seed)


def piece():
    """Trois pieces d'or trouees, usees, l'une sur les autres. 34 x 34 x 10."""
    debut()
    o = []

    def une(R, e, seed):
        na, a = 72, np.arange(72) / 72 * TAU
        rs = 2.7 / np.maximum(np.abs(np.cos(a)), np.abs(np.sin(a)))
        s = np.linspace(0, 1, 26)
        top = []
        for u in s:
            r = rs + (R - rs) * u
            bord = max(sstep(.80, .84, u), 1 - sstep(.10, .16, u))
            mot = sstep(.24, .30, u) * sstep(.74, .68, u) * ((np.abs(np.sin(a * 4)) > .80) * 1.0 + (np.abs(np.sin(a * 4)) < .34) * (abs(u - .48) < .09))
            z = e / 2 - .55 + .62 * bord + .42 * mot * sstep(.2, .6, mot) - (.35 if u in (0, 1) else 0)
            top.append((r, z + .16 * fbm(np.stack([np.cos(a) * r / 3, np.sin(a) * r / 3, 0 * a + seed], 1), 3, seed)))
        L = [np.stack([np.cos(a) * r, np.sin(a) * r, z], 1) for r, z in top] + [np.stack([np.cos(a) * r, np.sin(a) * r, -z], 1) for r, z in top[::-1]]
        q = net(tore(L, "orv", t=.5 + .12 * math.sin(seed)), 34)
        eclat(q, (R * math.cos(seed) * 1.06, R * math.sin(seed) * 1.06, .6), 2.4, seed)
        b = (np.arange(10) + .5) / 10 * TAU
        lo = [np.stack([np.cos(b) * r, np.sin(b) * r, 0 * b + z], 1) for r, z in ((3.1, e / 2), (R, e / 2), (R, -e / 2), (3.1, -e / 2))]
        return [mode(q, "img"), mode(tore(lo, "orv", False), "lo")]
    o += pose(une(10.4, 2.6, 701), (-6.2, -5.6, 1.35), (0, 0, 12))
    o += pose(une(10.0, 2.6, 702), (6.8, 5.6, 1.5), (3, -2, 40))
    o += pose(une(10.6, 2.6, 703), (2.0, -2.2, 6.0), (15, 15, 66))
    rendre(o, "Piece", (34, 34, 10), 260, 512, sol=None, dist=86, cible=(0, 0, 4), touche=.6, saillie=.8, el=40)


def perle():
    """Perle taillee : 80 facettes, blanche et lumineuse, le jeu la teinte. 26 x 26 x 26."""
    debut()
    q = ico(2, M["nacre"])
    P = getV(q)
    setV(q, P / np.linalg.norm(P, axis=1)[:, None] * 13 + (0, 0, 13))
    lo = mode(copy(q), "lo")
    for f in lo.data.polygons:
        f.use_smooth = False
    a = ico(5, M["perl"])                                    # meme taille, aretes adoucies, un reflet net
    P = getV(a)
    P /= np.linalg.norm(P, axis=1)[:, None]
    N = np.array([f.normal[:] for f in lo.data.polygons])
    D_ = np.array([f.normal[:] @ (np.array(lo.data.vertices[f.vertices[0]].co) - (0, 0, 13)) for f in lo.data.polygons])
    r = np.sort(D_[None] / np.maximum(P @ N.T, 1e-3), axis=1)
    i = np.argmin(D_[None] / np.maximum(P @ N.T, 1e-3), axis=1)
    setV(a, P * r[:, :1] + (0, 0, 13))
    g = rng(710)
    v = g.uniform(.05, .60, len(N)) + .34 * N[:, 2]
    ar = np.exp(-((r[:, 1] - r[:, 0]) / .35) ** 2)
    set_col(a, "tint", np.clip(v[i] + .55 * ar + .6 * np.exp(-((P @ np.array((.45, -.5, .74)) - 1) / .02) ** 2), 0, 1).astype(np.float32))
    bpy.data.objects.remove(q)
    rendre([mode(net(a, 12), "img"), lo], "Perle", (26, 26, 26), 80, 256, sol=None, dist=80, cible=(0, 0, 12), touche=.5, saillie=.8, cache=False)


def carte():
    """Carte debout, un peu renversee vers le nord : dos indigo brode d'or des deux cotes, tranche lumineuse. 70 x 12 x 100."""
    debut()
    g = rng(720)
    L = []
    W, H_, e, c = 35.0, 50.0, 2.6, 5.0
    S = [(W, -H_ + c), (W, H_ - c), (W - c, H_), (-W + c, H_), (-W, H_ - c), (-W, -H_ + c), (-W + c, -H_), (W - c, -H_)]
    t = np.linspace(0, 8, 161)[:-1]
    K = np.array([np.array(S[int(i)]) * (1 - i % 1) + np.array(S[(int(i) + 1) % 8]) * (i % 1) for i in t])
    K *= 1 - .035 * np.clip(fbm(np.c_[K / 9, 0 * K[:, 0]], 3, 721), 0, 1)[:, None] * 1.5
    decoupe(L, [tuple(p) for p in K], 2 * e, "indigo", (0, 0, -e), S2=S, t=.4)
    L.append(mode(teinte(tube([(p[0] * 1.004, p[1] * 1.004, 0) for p in np.r_[K, K[:2]]], [2.1] * 162, 8, M["filo"]), .8), "img"))   # la tranche
    or_, vf = "orv", "filo"
    D_ = []

    def trait(P, r=.75, mat=or_, ferme=False):
        P = [(x, y, e + .1 + .25 * r) for x, y in P]
        D_.append(teinte(tube(P + (P[:2] if ferme else []), [r] * (len(P) + (2 if ferme else 0)), 6, M[mat]), g.uniform(.4, .8)))
    for k in (.90, .82):                                     # double filet
        trait([(x * (k + (.03 if k > .85 else .0)), y * (k + (.045 if k > .85 else .03))) for x, y in S], .8 if k > .85 else .5, or_, True)
    a = np.linspace(0, TAU, 65)
    for r in (16.5, 13.8):
        trait([(math.cos(b) * r, math.sin(b) * r) for b in a], .75 if r > 15 else .45)
    for i in range(8):                                       # huit fils qui partent du chas
        b = i * TAU / 8 + TAU / 16
        d, n = np.array((math.cos(b), math.sin(b))), np.array((-math.sin(b), math.cos(b)))
        l = 26 / max(abs(d[0]) * 1.0, abs(d[1]) * .68)
        for s in (-1, 1):
            trait([tuple(d * 16.5 + n * s * 3), tuple(d * (16.5 + (l - 16.5) * .5) + n * s * 2.2), tuple(d * l * .97)], .5)
        trait([tuple(d * 5.5), tuple(d * 13)], .8, vf)
    q = np.linspace(-1, 1, 21)                               # le chas d'aiguille, au centre
    for s in (-1, 1):
        trait([(s * 4.6 * (1 - u * u) + 0 * u, u * 11.5) for u in q], .95, vf)
    for sx in (-1, 1):                                       # volutes de coin
        for sy in (-1, 1):
            b = np.linspace(0, 1.5 * TAU, 40)
            trait([(sx * (22 + math.cos(u) * 5.2 * (1 - u / 12)), sy * (36 + math.sin(u) * 5.2 * (1 - u / 12))) for u in b], .55)
            D_.append(place(ico(2, M[or_]), (sx * 22, sy * 36, e + .3), s=(1.3, 1.3, .7)))
    for q in list(D_):                                       # l'autre face
        D_.append(place(copy(q), Z3, (0, 180, 0)))
    L += mode(D_, "img")
    for q in L:                                              # voilee
        P = getV(q)
        P[:, 2] += 1.3 * (P[:, 0] / 35) ** 2 - .9 * np.sin(P[:, 1] / 30)
        setV(q, P)
    pose(L, (0, 0, 0), (90 - 3.4, 0, 0))
    rendre(L, "Carte", (70, 12, 100), 200, 512, sol=None, dist=235, cible=(0, 0, 48), touche=1.0, saillie=1.4, az=-62, el=30)


def aimantp():
    """Aimant de forgeron : fer a cheval epais, martele, poles a vif, clous et limaille colles, manche de cuir. 60 x 60 x 70."""
    debut()
    g = rng(730)
    L = []
    R = 23.5
    a = np.linspace(0, math.pi, 19)
    P = [(-R, 0, 55), (-R - .6, 0, 44), (-R - .8, 0, 36)] + [(-math.cos(b) * (R + .8), 0, 29 - math.sin(b) * (R - 5)) for b in a] + [(R + .8, 0, 36), (R + .6, 0, 44), (R, 0, 55)]
    P = np.array(P)
    q = latte(P, 13.5, 15.5, 731, "ferm", (0, 1, 0), usure=1.7, t=.5, ch=.2)
    X = getV(q)
    setV(q, X + getN(q) * (.9 * np.abs(fbm(X / 6, 2, 732)) + .5 * fbm(X / 3, 2, 733))[:, None])
    L.append(mode(net(q, 32), "img"))
    i = [0, 1, 4, 7, 10, 12, 14, 17, 20, 23, 24]
    b = boyau(P[i], np.full(len(i), 10.0), 4, "ferm")
    L.append(mode(b, "lo"))
    X = getV(b)                                              # section carree du leger, a plat
    d = X[:, 1]
    setV(b, np.c_[X[:, 0], np.sign(d) * np.minimum(np.abs(d) * 1.45, 7.4), X[:, 2]])
    for s in (-1, 1):                                        # poles : semelle d'acier et lueur
        L.append(mode(place(taille(15.5, 17, 9, 735 + s, M["argent"], 9, 1.4, .5, .3), (s * R, 0, 50)), "img"))
        L.append(mode(place(taille(13.5, 15, 3.0, 737 + s, M["eclair"], 8, 1.0, .1, .2), (s * R, 0, 58.6)), "img"))
        L.append(place(bxc(-7.8, 7.8, -8.5, 8.5, 49.5, 61.6, 1.8, "z", (0, 1), "argent"), (s * R, 0, 0)))
        L.append(mode(teinte(latte([(s * (R + .4) - 7.6, -8.4, 44), (s * (R + .4) + 7.6, -8.4, 44)], 1.6, 3, 739, "eclair", (0, 1, 0)), .5), "img"))
    b = np.linspace(.26, .74, 5) * math.pi                   # le manche a son propre volume, sinon la cuisson manque les lanieres
    L.append(mode(boyau(np.stack([-np.cos(b) * (R + .8), 0 * b, 29 - np.sin(b) * (R - 5)], 1), np.full(5, 11.6), 7, "leather" if "leather" in M else "cuir"), "lo"))
    for t in np.linspace(.29, .71, 11):                       # lanieres de cuir au bas du fer
        b = t * math.pi
        c = np.array((-math.cos(b) * (R + .8), 0, 29 - math.sin(b) * (R - 5)))
        n = np.array((-math.cos(b), 0, -math.sin(b)))
        u = np.linspace(0, TAU, 25)
        L.append(mode(teinte(tube([c + n * np.sign(math.cos(w)) * abs(math.cos(w)) ** .5 * 8.4 + np.array((0, 1, 0)) * np.sign(math.sin(w)) * abs(math.sin(w)) ** .5 * 8.8 for w in u], [2.4] * 25, 6, M["leather"] if "leather" in M else M["cuir"]), g.uniform(.2, .8)), "img"))
    for i in range(9):                                       # clous et eclats colles aux poles
        s = (-1, 1)[i % 2]
        p = np.array((s * R + g.uniform(-6, 6), g.uniform(-7, 7), 61))
        d = np.array((-s * g.uniform(.2, 1.0), g.normal() * .5, g.uniform(.1, .5)))
        d /= np.linalg.norm(d)
        l = g.uniform(7, 13)
        q = [lathe([(.1, 0), (.9, 3), (1.0, l - 1), (2.4, l - .8), (2.2, l), (.01, l + .2)], 7, M["rust"]), lathe([(.1, 0), (1.3, l * .5), (2.4, l), (.01, l + .2)], 3, M["rust"], smooth=False)]
        q = [aligne(k, p, p + d, (0, 1, .01)) for k in q]
        L += [mode(q[0], "img"), mode(q[1], "lo")]
    for i in range(7):
        s = (-1, 1)[i % 2]
        L.append(mode(place(caillou(4, 3, 3, 760 + i, "ferm", 8, 2), (s * (R + g.uniform(-9, 9)), g.choice((-8.5, 8.5)), g.uniform(42, 56))), "img"))
    L += mode([place(caillou(26, 22, 9, 770, "ancs", 10, 3), (0, 0, 1.5))], "roc")
    pose(L, Z3, (4, 0, 45))
    rendre(L, "AimantP", (60, 60, 70), 620, 512, sol=None, dist=185, cible=(0, 0, 32), touche=1.0, saillie=2.4)


def minep():
    """Mine de laiton : coque rivetee, pointes d'acier, la mise a feu rougeoie dans la fente. 70 x 70 x 50."""
    debut()
    g = rng(780)
    o = []
    zc, R = 23.0, 20.0
    n, m = 60, 96
    ph, a = np.meshgrid(np.linspace(-1.35, 1.5, n), np.arange(m) / m * TAU, indexing="ij")
    j6 = np.abs(np.mod(a / TAU * 6, 1) - .5) * 2             # 1 au joint des plaques
    r = R + .9 * (j6 < .86) + .5 * fbm(np.stack([np.cos(a) * 2, np.sin(a) * 2, ph * 2], -1).reshape(-1, 3), 3, 781).reshape(a.shape) - 3.2 * np.exp(-((ph - .10) / .085) ** 2)
    q = nappe(np.stack([np.cos(a) * np.cos(ph) * r, np.sin(a) * np.cos(ph) * r, zc + np.sin(ph) * r], -1), "laiton", boucle=True, t=np.clip(.35 + .3 * (np.floor(a / TAU * 6 + .5) % 2) + .2 * np.sin(ph * 9), 0, 1))
    q.data.materials.append(M["craq"])
    c = (ph[:-1] + ph[1:]) / 2
    q.data.polygons.foreach_set("material_index", (np.abs(c - .10) < .07).reshape(-1).astype(np.int32))
    o.append(mode(net(dehors(q, (0, 0, zc)), 34), "img"))
    o.append(mode(lathe([(.01, zc - 21), (12, zc - 17), (21, zc - 3), (20.5, zc + 6), (13, zc + 16.5), (.01, zc + 21)], 10, M["laiton"], smooth=False, cap=False), "lo"))
    P, N = [], []
    for i in range(6):
        for s in (-1, 1):
            for f in (-.75, .42, .72, 1.0):
                b = (i + .5) * TAU / 6 + s * .15 / math.cos(f)
                u = np.array((math.cos(b) * math.cos(f), math.sin(b) * math.cos(f), math.sin(f)))
                P.append(u * (R + 1.0) + (0, 0, zc)); N.append(u)
    rivets(rv := [], P, N, .95, "laiton")
    o += mode(rv, "img")
    piq = [(i * TAU / 6, .42, 18) for i in range(6)] + [((i + .5) * TAU / 6, -.30, 18) for i in range(6)]
    for b, f, l in piq:                                      # pointes sur embase
        u = np.array((math.cos(b) * math.cos(f), math.sin(b) * math.cos(f), math.sin(f)))
        p = u * (R - .5) + (0, 0, zc)
        A = [mode(lathe([(5.4, 0), (5.6, 1.8), (4.2, 3.0), (3.6, 3.0), (3.0, 5), (.15, l)], 16, M["ferm"], cap=False), "img"), mode(lathe([(5.6, 0), (4.0, 3.2), (.1, l + .3)], 5, M["ferm"], smooth=False, cap=False), "lo")]
        A.append(mode(lathe([(5.9, .4), (6.2, 1.6), (5.2, 2.6)], 16, M["cuivre"], cap=False), "img"))
        o += [aligne(k, p, p + u, (0, 0, 1)) for k in A]
    o += [mode(lathe([(10, zc + 17.5), (10.4, zc + 20.4), (8.6, zc + 22), (6.2, zc + 22), (5.8, zc + 20.6), (.01, zc + 20.6)], 26, M["ferm"], cap=False), "img"), mode(lathe([(10.4, zc + 17.5), (10.4, zc + 20.6), (8.4, zc + 22.2), (.01, zc + 22.2)], 8, M["ferm"], smooth=False, cap=False), "lo")]
    o += [mode(place(ico(3, M["craq"]), (0, 0, zc + 21), s=(5.8, 5.8, 5.2)), "img"), mode(lathe([(6.0, zc + 21.5), (3.4, zc + 25.6), (.01, zc + 27)], 6, M["craq"], smooth=False, cap=False), "lo")]
    for i in range(3):                                       # trois griffes de fer sur le bouton
        b = i * TAU / 3 + .5
        c, s = math.cos(b), math.sin(b)
        o.append(mode(tube([(c * 9, s * 9, zc + 21), (c * 7, s * 7, zc + 25.6), (c * 1.5, s * 1.5, zc + 27.4)], [1.1, 1.0, .5], 5, M["ferm"]), "img"))
    rendre(o, "MineP", (70, 70, 50), 520, 512, sol=None, dist=180, cible=(0, 0, 20), touche=1.0, saillie=1.6)


def soinp():
    """Fiole pansue, rouge et or : verre epais, cerclages, anses torses, cire et bouchon. 60 x 60 x 70."""
    debut()
    g = rng(790)
    o = []
    pr = [(.01, 5), (12, 5.4), (20, 9), (25, 17), (26, 25), (23, 33), (16, 40), (9.6, 45), (8.4, 50), (8.6, 55)]
    S = echine([(r, 0, z) for r, z in pr], 60)
    q = lathe([(max(.01, p[0]), p[2]) for p in echine([(r, 0, z) for r, z in pr], 120)], 160, M["sang"], cap=False)
    P = getV(q)
    n = getN(q)
    a = np.arctan2(P[:, 1], P[:, 0])
    ref = np.maximum(n @ np.array((.50, -.45, .74)), n @ np.array((-.3, -.86, .42)) - .03)
    bul = np.clip(fbm(P / 5.5, 2, 791) - .28, 0, 1) * 2.4
    set_col(q, "tint", np.clip(.22 + .38 * np.clip((26 - P[:, 2]) / 20, -.4, 1) + .9 * sstep(.972, .980, ref) + .5 * bul, 0, 1).astype(np.float32))
    o.append(mode(q, "img"))
    o.append(mode(lathe([(.01, 3), (14, 4), (25.5, 16), (26, 27), (16.5, 40), (9.4, 46), (9.0, 54)], 10, M["sang"], smooth=False, cap=False), "lo"))
    o += [mode(lathe([(.01, 0), (15, 0), (17, 2), (15, 5), (18.4, 7.6), (17, 9.6), (.01, 9)], 40, M["orv"], cap=False), "img"), mode(lathe([(.01, 0), (16.6, 0), (15.6, 4.4), (19, 8), (17, 10)], 10, M["orv"], smooth=False, cap=False), "lo")]
    o += [mode(lathe([(9.2, 44.4), (12, 45), (12.4, 47.4), (10, 48.8), (9.4, 52), (12, 54), (12.2, 56.6), (9, 57.6), (.01, 57)], 36, M["orv"], cap=False), "img"), mode(lathe([(12.4, 44.4), (12.4, 47.8), (9.8, 50), (12.4, 54), (12.2, 57), (7, 57.8)], 9, M["orv"], smooth=False, cap=False), "lo")]
    for i in range(6):                                       # six griffes d'or qui tiennent le ventre
        b = i * TAU / 6 + .26
        c, s = math.cos(b), math.sin(b)
        K = echine([(17, 0, 7), (23.4, 0, 12), (26.8, 0, 20), (26.6, 0, 27.5), (24.2, 0, 32.4), (20.8, 0, 36.4), (18.6, 0, 39.2)], 26)
        w = np.interp(np.linspace(0, 1, 26), [0, .5, .85, 1], [2.6, 2.2, 1.9, .7])
        q = tube(K, w, 8, M["orv"])
        P = getV(q)
        P[:, 1] *= 1.3
        setV(q, P)
        o.append(mode(place(q, Z3, (0, 0, math.degrees(b))), "img"))
        o.append(mode(place(boyau(K[[0, 9, 18, 25]], np.array((3.6, 3.3, 3.1, 1.7)), 4, "orv"), Z3, (0, 0, math.degrees(b))), "lo"))
    b = np.linspace(0, TAU, 65)
    o.append(mode(tube(np.stack([np.cos(b) * 26.6, np.sin(b) * 26.6, 25 + 1.4 * np.sin(b * 12)], 1), [1.0] * 65, 6, M["orv"]), "img"))
    for s in (-1, 1):                                        # anses
        K = echine([(s * 11, 0, 53), (s * 19, 0, 57), (s * 28, 0, 52), (s * 29.4, 0, 42), (s * 21.0, 0, 33.4)], 26)
        A = []
        cable(A, K, 1.9, 792, "orv", 2, 7, 4, .5, t=.6, seg=6)
        o += pose(A, Z3, (0, 0, 45))
    o += [mode(lathe([(8, 56), (8.6, 62), (9.6, 66), (8.4, 69.6), (.01, 70)], 20, M["ecorce"] if "ecorce" in M else M["cuir"], cap=False), "img"), mode(lathe([(9.4, 56), (9.8, 66.5), (8.2, 70), (.01, 70.4)], 8, M["cuir"], smooth=False, cap=False), "lo")]
    q = lathe([(.01, 71), (5, 70.8), (8.6, 69.4), (10.4, 66)] + [(10.8, 65 - i) for i in range(12)] + [(9.4, 53)], 90, M["cire"], cap=False)      # cire rouge coulee sur le bouchon
    P = getV(q)
    a = np.arctan2(P[:, 1], P[:, 0])
    cou = np.clip(np.sin(a * 4 + 1) * .5 + np.sin(a * 7) * .35 + .45, 0, 1)
    P[:, 2] = np.where(P[:, 2] < 66, 66 - (66 - P[:, 2]) * (.55 + .45 * cou), P[:, 2])
    P[:, :2] *= (1 + .07 * cou * (P[:, 2] < 66))[:, None]
    setV(q, P + getN(q) * (fbm(P / 4, 3, 793) * .5)[:, None])
    o.append(mode(q, "img"))
    rendre(o, "SoinP", (60, 60, 70), 700, 512, sol=None, dist=185, cible=(0, 0, 32), touche=1.0, saillie=3.0)


# ================================================================== 8. Armes de la Nuee
def meule():
    """Meule de moulin lancee a plat : sillons, frette de fer, dents, le bord chauffe a rouge. 150 x 150 x 34."""
    debut()
    g = rng(800)
    o = []
    R, r0, h = 66.0, 15.0, 15.0
    n = 200
    a = np.arange(n) / n * TAU
    s = np.linspace(0, 1, 46)
    T, tt = [], []
    for u in s:
        r = r0 + (R - r0) * u
        sec = np.mod(a / TAU * 8, 1)                         # huit harpes de sillons
        d = np.mod((sec - .5) * r * TAU / 8 * .9 + 60 - u * 9, 9.0) / 9.0
        sil = np.exp(-((d - .5) / .13) ** 2) * sstep(.10, .16, u) * sstep(.98, .93, u)
        joint = np.exp(-((np.minimum(sec, 1 - sec) * r * TAU / 8) / 1.5) ** 2)
        P = np.stack([np.cos(a) * r / 9, np.sin(a) * r / 9, 0 * a + 3], 1)
        z = h - 1.4 * u ** 2 - 2.6 * sil - 2.4 * joint + .9 * fbm(P, 4, 801) - 1.5 * np.clip(fbm(P * .7, 3, 803) - .18, 0, 1) * 5
        T.append(np.stack([np.cos(a) * r, np.sin(a) * r, z], 1))
        tt.append(np.clip(.5 + .8 * fbm(P * .5, 3, 804) - .4 * sil, 0, 1))
    L = T + [t * (1, 1, -1) for t in T[::-1]]
    o.append(mode(net(tore(L, "anc", t=np.array(tt + tt[::-1])), 32), "img"))
    b = np.arange(16) / 16 * TAU
    pl = [(r0, h - 1), (R, h - 2), (R, -h + 2), (r0, -h + 1)]
    o.append(mode(tore([np.stack([np.cos(b) * r, np.sin(b) * r, 0 * b + z], 1) for r, z in pl], "anc", False), "lo"))
    # Frette chauffee, tenue par des bandes
    a = np.linspace(0, TAU, 161)
    q = latte(np.stack([np.cos(a) * (R + 1.6), np.sin(a) * (R + 1.6), 0 * a], 1), 17, 4.6, 805, "ferm", (0, 0, 1), usure=.8, t=.5)
    o.append(mode(q, "img"))
    o.append(mode(teinte(tube(np.stack([np.cos(a) * (R + 3.3), np.sin(a) * (R + 3.3), .5 * np.sin(a * 9)], 1), 2.2 + .7 * np.sin(a * 13) + .5 * np.sin(a * 31), 7, M["craq"]), .5), "img"))
    b2 = np.r_[b, b[:1]] + TAU / 32
    o.append(mode(tore([np.stack([np.cos(b) * r, np.sin(b) * r, 0 * b + z], 1) for r, z in ((R - 1, 8.8), (R + 4.2, 8.4), (R + 4.2, -8.4), (R - 1, -8.8))], "ferm", False), "lo"))
    for i in range(12):                                      # dents de fer
        c = i * TAU / 12 + .1
        L = []
        A = lambda v: (R + 1 + 9.4 * v, -8 * (1 - v) + 5 * v, 0)
        B = lambda v: (R + 1 + 9.4 * v, 8 * (1 - v) + 5.4 * v, 0)
        lame(L, A, B, lambda v: 5.0 * (1 - .75 * v), ("ferm", "craq"), ((0, .6), (.5, 1), (1, .6)), 12, 12, vs=(0, 1), t=lambda w, v: .3 + .6 * v, k=lambda w, v: (v > .82).astype(int))
        o += pose(L, Z3, (0, 0, math.degrees(c)))
    for s in (-1, 1):                                        # moyeu en croix
        for i in range(4):
            c = i * TAU / 4 + .4
            q = madrier((math.cos(c) * 10, math.sin(c) * 10, s * (h - .2)), (math.cos(c) * 40, math.sin(c) * 40, s * (h - 1.4)), 10, 4, 810 + i, "rust", (-math.sin(c), math.cos(c), 0), usure=.8)
            o.append(mode(q, "img"))
            rivets(rv := [], [(math.cos(c) * 34, math.sin(c) * 34, s * (h + .8)), (math.cos(c) * 22, math.sin(c) * 22, s * (h + 1.2))], (0, 0, s), 1.8, "ferm")
            o += mode(rv, "img")
        o.append(mode(place(tore([np.stack([np.cos(a[:-1:4]) * r, np.sin(a[:-1:4]) * r, 0 * a[:-1:4] + z], 1) for r, z in ((11, 0), (11, 4), (13, 5.4), (18, 5.4), (20.5, 3.4), (20.5, 0))], "ferm"), (0, 0, s * (h - 2.6)), (0 if s > 0 else 180, 0, 0)), "img"))
        o.append(mode(place(tore([np.stack([np.cos(b[::2]) * r, np.sin(b[::2]) * r, 0 * b[::2] + z], 1) for r, z in ((11, 0), (11, 5), (20, 5), (20.5, 0))], "ferm", False), (0, 0, s * (h - 2.6)), (0 if s > 0 else 180, 0, 0)), "lo"))
    rendre(o, "Meule", (150, 150, 34), 760, 512, sol=None, dist=330, cible=(0, 0, 14), touche=2.2, saillie=2.6, cache=False)


def croissant():
    """Lame de lune, a plat, le tranchant vers +X : acier grave, fil bleu au bord, garde de cuir. 130 x 150 x 16."""
    debut()
    o = []
    R, r, dx = 75.0, 60.0, -23.4
    # intersection des deux cercles : les cornes
    x = (R * R - r * r + dx * dx) / (2 * dx)
    am = math.acos(np.clip(x / R, -1, 1)) * .995
    bm_ = math.acos(np.clip((x - dx) / r, -1, 1)) * .995
    ext = lambda v: (np.cos((2 * v - 1) * am) * R, np.sin((2 * v - 1) * am) * R, 0 * v)
    inte = lambda v: (np.cos((2 * v - 1) * bm_) * r + dx, np.sin((2 * v - 1) * bm_) * r, 0 * v)
    E = lambda v: 7.4 * np.clip(np.sin(np.pi * v), 0, 1) ** .45 + .25

    def rel(w, v):
        g_ = .9 * np.exp(-((w - .30 - .06 * np.sin(v * 60)) / .02) ** 2) + .8 * np.exp(-((w - .10) / .02) ** 2)
        br = np.clip(fbm(np.stack([w * 5, v * 34, 0 * w], -1).reshape(-1, 3), 3, 821).reshape(w.shape) - .22, 0, 1) * 5
        return -g_ - br * (w > .72) * .8
    lame(o, inte, ext, E, ("argent", "filb", "ferm"), ((0, .55), (.12, .9), (.52, 1), (.80, .5), (1, 0)), 60, 200, vs=np.r_[0, .06, .16, .30, .42, .5, .58, .70, .84, .94, 1], t=lambda w, v: .35 + .5 * w + .25 * np.sin(v * 90) * (w < .5) * .3, k=lambda w, v: np.where(np.abs(w - .30 - .06 * np.sin(v * 60)) < .022, 1, np.where(w > .945, 1, np.where(w < .10, 2, 0))), rel=rel)
    for i in range(11):                                      # prise de cuir au milieu du dos
        c = (i - 5) * .058
        p = np.array((math.cos(c) * r + dx + 3, math.sin(c) * r, 0))
        n = np.array((math.cos(c), math.sin(c), 0))
        u = np.linspace(0, TAU, 21)
        o.append(mode(teinte(tube([p + n * math.cos(w) * 7.4 + np.array((0, 0, 1)) * math.sin(w) * 8.0 for w in u], [2.1] * 21, 6, M["cuir"]), .3 + .5 * (i % 2)), "img"))
    K = np.array([(math.cos((i - 2.5) * .125) * r + dx + 3, math.sin((i - 2.5) * .125) * r, 0) for i in range(6)])
    b = boyau(K, np.full(6, 9.0), 6, "cuir")
    P = getV(b)
    P[:, 2] = np.clip(P[:, 2] * 1.05, -8.6, 8.6)
    setV(b, P)
    o.append(mode(b, "lo"))
    rendre(o, "Croissant", (130, 150, 16), 420, 512, sol=None, dist=310, cible=(0, 0, 6), touche=1.6, saillie=2.0, cache=False, el=44)


def couteau():
    """Couteau de lancer : lame en feuille, manche lace, anneau, un fil rouge. Pointe vers +X. 70 x 14 x 6."""
    debut()
    o = []
    w_ = lambda v: np.interp(v, [0, .06, .3, .62, .86, 1], [2.6, 4.2, 5.4, 6.6, 4.0, .15])
    lame(o, lambda v: (-9 + 44 * v, -w_(v), 0 * v), lambda v: (-9 + 44 * v, w_(v), 0 * v), lambda v: 1.9 * (1 - .5 * v), ("argent", "rougv"), ((0, 0), (.24, .55), (.5, 1), (.76, .55), (1, 0)), 34, 70, vs=(0, .3, .62, .86, 1), t=lambda w, v: .34 + .5 * (np.abs(w - .5) > .27) + .35 * (np.sin(v * 91 + w * 23) > .93) + .12 * np.sin(v * 9), k=lambda w, v: ((np.abs(w - .5) < .045) & (v < .66) & (v > .05)).astype(int), rel=lambda w, v: -.5 * (np.abs(w - .5) < .06) * (v < .68) - .4 * np.clip(np.sin(v * 41 + w * 7) - .82, 0, 1) * (np.abs(w - .5) > .34))
    o += [mode(place(taille(4.6, 13.6, 5.6, 831, M["ferm"], 8, 1.0, .5, .3), (-11, 0, -2.8)), "img"), bxc(-13.3, -8.7, -7, 7, -2.8, 2.8, 1.0, "y", (1, 1), "ferm", True)]
    for i in range(9):
        c = -13.8 - i * 1.55
        u = np.linspace(0, TAU, 15)
        o.append(mode(teinte(tube([(c + .7 * w / TAU, math.cos(w) * 2.7, math.sin(w) * 2.3) for w in u], [.95] * 15, 5, M["cuir"]), .3 + .45 * (i % 2)), "img"))
    o.append(mode(boyau([(-13, 0, 0), (-27.4, 0, 0)], (3.5, 3.3), 6, "cuir"), "lo"))
    u = np.linspace(0, TAU, 25)
    o.append(mode(tube([(-31 + math.cos(w) * 3.4, math.sin(w) * 3.7, 0) for w in u], [1.25] * 25, 7, M["ferm"]), "img"))
    b = np.arange(8) / 8 * TAU
    o.append(mode(tore([np.stack([-31 + np.cos(b) * r, np.sin(b) * r * 1.06, 0 * b + z], 1) for r, z in ((2.0, 0), (3.5, 1.3), (4.7, 0), (3.5, -1.3))], "ferm", False), "lo"))
    fil(o, [(-15, 2, 2.4), (-18, 4.6, 2.0), (-23, 5.8, .8), (-29, 5.2, .2), (-33, 6.6, .4)], .75, "rougv", 3, .4)
    rendre(o, "Couteau", (70, 14, 6), 280, 256, sol=None, dist=150, cible=(0, 0, 2), touche=.6, saillie=.9, cache=False, el=42)


def lanceg():
    """Lance de givre : longue aiguille a pans, eclats en collerette, traine de glacons. Pointe vers +X. 190 x 22 x 22."""
    debut()
    g = rng(840)
    o = []

    def eclat_(p, d, R, h, seed, mat, n=5):
        q = aiguille(Z3, R, h, seed, (0, 0, 1), mat, n, .62, .34)
        q = facettes(aligne(q, p, np.asarray(p, float) + d, (0, .3, 1)), seed)
        o.append(mode(copy(q), "lo"))
        o.append(mode(q, "img"))
    def fer(p, L, R, seed, mat, n=6, ep=.26):                # fer de lance : ventre pres de la garde, longue pointe
        P = []
        for t, k in ((0, .30), (ep * .55, .86), (ep, 1.0), (ep + .16, .80), (.80, .30), (1, .02)):
            a = np.arange(n) / n * TAU + .5 * (t > ep) + g.normal(0, .06, n)
            r = R * k * g.uniform(.90, 1.06, n)
            P += list(zip(np.full(n, p + L * t) + g.normal(0, abs(L) * .012, n) * (0 < t < 1), np.cos(a) * r, np.sin(a) * r))
        q = facettes(enveloppe(np.array(P), mat), seed)
        o.append(mode(copy(q), "lo"))
        o.append(mode(q, "img"))
    fer(-22, 117, 9.6, 841, "glac")
    fer(8, -103, 5.6, 842, "glac", 5, .12)
    fer(-14, 78, 5.0, 843, "glacv", 4, .2)
    for i in range(6):                                       # garde : eclats couches vers l'arriere
        a = i * TAU / 6
        d = np.array((-1.0, math.cos(a) * .30, math.sin(a) * .30))
        eclat_((2, math.cos(a) * 2.6, math.sin(a) * 2.6), d / np.linalg.norm(d), 3.4, 34 + 5 * (i % 2), 850 + i, ("glacv", "glac")[i % 2], 4)
    for i in range(5):
        a = i * TAU / 5 * 2 + .5
        d = np.array((-1.0, math.cos(a) * .22, math.sin(a) * .22))
        eclat_((-34 - i * 9, math.cos(a) * 2.0, math.sin(a) * 2.0), d / np.linalg.norm(d), 2.4, 22, 870 + i, ("glac", "glacv")[i % 2], 4)
    rendre(o, "LanceG", (190, 22, 22), 700, 512, sol=None, dist=350, cible=(0, 0, 8), touche=1.2, saillie=1.4, cache=False, az=-62, el=42)


def papillon():
    """Papillon de nuit, ailes ouvertes, dessins de braise. Tete vers +X. 50 x 70 x 14."""
    debut()
    g = rng(880)
    o = []

    def aile(K1, K2, seed, oc):
        C1, C2 = echine(K1, 40), echine(K2, 40)
        s_ = np.linspace(0, 1, 40)
        f = lambda C: lambda v: tuple(np.interp(v, s_, C[:, i]) for i in range(3))
        ner = lambda w, v: np.exp(-((np.mod(w * 5 + .3 * v, 1) - .5) / (.06 + .03 * v)) ** 2) * (v > .12)

        def k(w, v):
            y = np.hypot((w - oc[0]) * 1.1, v - oc[1])
            return (((y < .15) & (y > .075)) | ((v > .84) & (v < .90) & (np.mod(w * 7, 1) > .3)) | (ner(w, v) > .80) & (v < .74)).astype(int)
        lame(L, f(C1), f(C2), .55, ("ailp", "craq"), ((0, 1), (.5, .8), (1, .4)), 110, 130, vs=(0, .32, .66, .88, 1), t=lambda w, v: .15 + .55 * v + .3 * np.sin(v * 24 + w * 5) * .5, k=k, rel=lambda w, v: .35 * ner(w, v))
    for sg in (-1, 1):
        L = []
        aile([(5, 1.5, 0), (16, 12, 0), (25, 25, 0), (24, 35, 0)], [(-1, 1.5, 0), (1, 11, 0), (3, 23, 0), (9, 32, 0), (24, 35, 0)], 881, (.42, .60))
        aile([(1, 1.5, -.5), (1, 12, -.5), (0, 22, -.5), (-7, 28, -.5)], [(-6, 1.2, -.5), (-15, 5, -.5), (-24, 13, -.5), (-19, 22, -.5), (-7, 28, -.5)], 882, (.5, .62))
        for q in L:
            P = getV(q)
            P[:, 2] += 1.0 * np.sin(P[:, 0] * .5) * (P[:, 1] / 30) ** 2
            setV(q, P * (1, sg, 1))
            if sg < 0:
                q.data.flip_normals()
        o += pose(L, Z3, (sg * 17, 0, 0))
    q = tube(echine([(-17, 0, -1.6), (-10, 0, -.4), (-2, 0, .8), (5, 0, 1.2), (9.5, 0, .4), (12, 0, 0)], 34), 2.6 * np.interp(np.linspace(0, 1, 34), [0, .2, .5, .62, .75, .85, 1], [.15, .85, .8, 1.25, 1.1, .75, .7]) * (1 + .10 * np.sin(np.linspace(0, 1, 34) * 60)), 12, M["ailp"])
    P = getV(q)
    setV(q, P + getN(q) * (np.abs(fbm(P * (.5, 2, 2), 2, 883)) * 1.0)[:, None])
    o += [mode(q, "img"), mode(boyau([(-17, 0, -1.6), (-6, 0, .3), (4, 0, 1.2), (12.6, 0, 0)], (.4, 2.5, 3.5, 1.6), 5, "ailp"), "lo")]
    for sg in (-1, 1):
        fil(o, [(11, sg * 1.2, 1), (17, sg * 4, 3.4), (22, sg * 9, 3.8), (24.5, sg * 12, 2.8)], .5, "ailp", 3, .4)
        o.append(mode(place(ico(2, M["craq"]), (11.2, sg * 1.7, 1.0), s=.95), "img"))
    rendre(o, "Papillon", (50, 70, 14), 420, 512, sol=None, dist=150, cible=(0, 0, 5), touche=.8, saillie=.9, cache=False, el=46)


def corbeau():
    """Corbeau en pique, ailes ouvertes et fauchees, remiges bordees de lueur violette. Bec vers +X. 80 x 130 x 26."""
    debut()
    g = rng(890)
    o = []

    def plume(p, d, l, w, seed, nz=0.0, vif=True, courbe=0.0, lo=True):
        d = np.array(d, float) / np.linalg.norm(d)
        n = np.array((-d[1], d[0], 0))
        n /= np.linalg.norm(n) + 1e-9
        W = lambda v: w * np.interp(v, [0, .15, .55, .85, 1], [.45, .85, 1, .72, .06])
        c = lambda v, i: p[i] + d[i] * l * v + n[i] * courbe * l * v * v + (nz * l * v * v if i == 2 else 0)
        A = lambda v: tuple(c(v, i) + n[i] * W(v) * .42 for i in range(3))
        B = lambda v: tuple(c(v, i) - n[i] * W(v) * .58 for i in range(3))
        barb = lambda a, v: np.sin((v * l * 1.1 - np.abs(a - .42) * w * 1.5) * 2.2)
        ph = g.uniform(0, 6)
        lame(L, A, B, .6, ("plum", "violv"), ((0, 0), (.42, 1), (1, 0)), 26, 46, vs=(0, .82, 1), lo=lo, t=lambda a, v: .12 + .30 * v + .16 * barb(a, v) + .3 * (np.abs(a - .42) < .05), k=(lambda a, v: ((v > .90 + .03 * np.sin(a * 9 + ph)) | (a > .90) & (v > .45)).astype(int)) if vif else None, rel=lambda a, v: .18 * barb(a, v) + .5 * (np.abs(a - .42) < .045))
    for sg in (-1, 1):
        L = []
        S0, S1, S2 = np.array((10, 6, 1.0)), np.array((21, 33, 6.0)), np.array((8, 50, 7.0))
        for i in range(8):                                   # remiges primaires
            u = i / 7
            p = S1 * (1 - u) + S2 * u
            a = math.radians(196 - 72 * u)
            plume(p - (0, 0, u * .8), (math.cos(a), math.sin(a), -.05), 43 - 13 * (1 - u) ** 2 - 12 * u * u, 8.6, 891 + i, -.10, True, .10)
        for i in range(5):                                   # secondaires
            u = i / 4
            p = S0 * (1 - u) + S1 * u
            plume(p + (-4, 0, -.8), (-1, .06 + .10 * u, -.08), 32 - 4 * u, 9.4, 900 + i, -.06, True)
        for i in range(6):                                   # couvertures
            u = i / 5
            p = (S0 * (1 - u) + S1 * u) if u < .7 else S1
            plume(p + (3, 0, 1.6), (-1, .10 + .5 * u, -.10), 19, 8.6, 910 + i, 0, False, 0, False)
        for i in range(11):                                  # petites couvertures sur le bras
            u = i / 10
            p = S0 * (1 - u / .62) + S1 * (u / .62) if u < .62 else S1 * (1 - (u - .62) / .38) + S2 * (u - .62) / .38
            plume(p + (5.5, -1, 3.0 - 1.4 * u), (-1, .15 + .9 * max(0, u - .5), -.22), 13, 7.4, 925 + i, 0, False, 0, False)
        K = [S0 + (2, -2, 1), (S0 + S1) / 2 + (3, 0, 1.4), S1 + (1.5, 0, 1), S2 + (1, 2, 0)]
        k = echine(K, 24)
        q = tube(k, np.interp(np.linspace(0, 1, 24), [0, .5, 1], [4.6, 3.6, 1.4]), 10, M["plum"])
        P = getV(q)
        setV(q, P + getN(q) * (np.sin(P[:, 1] * 1.6 + np.abs(P[:, 0]) * .8) * .5)[:, None])
        L += [mode(q, "img"), mode(boyau(k[[0, 12, 18, 23]], (5, 4, 3, 1.2), 4, "plum"), "lo")]
        for q in L:
            if sg < 0:
                setV(q, getV(q) * (1, -1, 1))
                q.data.flip_normals()
        o += L
    L = o
    for i in range(5):                                       # queue
        a = math.radians(180 + (i - 2) * 13)
        plume(np.array((-16, 0, -1.0 - abs(i - 2) * .4)), (math.cos(a), math.sin(a), -.03), 27 - abs(i - 2) * 2.5, 7.6, 920 + i, 0, i % 2 == 0)
    S = echine([(-20, 0, -1), (-10, 0, 0), (4, 0, .5), (15, 0, .5), (22, 0, 1.2), (27, 0, 2.2), (31, 0, 1.6)], 60)
    q = tube(S, np.interp(np.linspace(0, 1, 60), [0, .2, .45, .65, .75, .87, 1], [1.5, 6.4, 8.2, 6.6, 5.4, 5.4, 2.6]), 28, M["plum"])
    P = getV(q)
    a = np.arctan2(P[:, 2], P[:, 1])
    setV(q, P + getN(q) * (.8 * np.abs(np.sin(P[:, 0] * .55 + 1.2 * np.abs(np.sin(a * 5)))) ** .6)[:, None])
    set_col(q, "tint", np.clip(.2 + .3 * np.sin(P[:, 0] * .55 + 1.2 * np.abs(np.sin(a * 5))) + .02 * P[:, 2], 0, 1).astype(np.float32))
    o += [mode(net(q, 40), "img"), mode(boyau(S[[0, 12, 28, 42, 52, 59]], (1.6, 7, 9, 6.4, 6, 2.8), 7, "plum"), "lo")]
    for a, b, z in ((.0, 1, 1.0), (.0, -1, -1.0)):           # bec ouvert
        K = echine([(29, 0, 2.2 + z * .8), (35, 0, 2.0 + z * 1.6), (41, 0, .2 + z * 1.0)], 14)
        o.append(mode(tube(K, np.linspace(2.5, .25, 14), 8, M["ferm"]), "img"))
        o.append(mode(boyau(K[[0, 7, 13]], (2.7, 1.9, .3), 4, "ferm"), "lo"))
    for sg in (-1, 1):
        o.append(mode(place(ico(3, M["violv"]), (27.4, sg * 4.2, 4.2), s=(1.7, 1.2, 1.3)), "img"))
    rendre(o, "Corbeau", (80, 130, 26), 900, 512, sol=None, dist=290, cible=(0, 0, 8), touche=1.2, saillie=2.6, cache=False, el=46)


def potfeu():
    """Pot a feu : terre cuite fendue sur la braise, filet de corde, trois langues de flamme. 40 x 40 x 48."""
    debut()
    g = rng(930)
    o = []
    pr = [(.01, 0), (8, 0), (10, 1.2), (15.5, 7), (18.4, 14), (17.6, 21), (13, 27), (9.4, 30), (9.6, 32.4), (12, 34), (12.2, 36), (10, 36.6), (8.6, 34.6), (.01, 33)]
    S = echine([(r, 0, z) for r, z in pr[:9]], 60)
    q = lathe([(max(.01, p[0]), p[2]) for p in S] + pr[9:], 90, M["cuite"], cap=False)
    P = getV(q)
    a = np.arctan2(P[:, 1], P[:, 0])
    setV(q, P + getN(q) * (.45 * np.sin(P[:, 2] * 1.7) + .6 * fbm(P / 4, 3, 933))[:, None])
    for i in range(9):                                       # fentes ouvertes sur la braise : lignes brisees qui se ramifient
        b, z = i * TAU / 9 + g.normal() * .15, g.uniform(9, 23)
        for br in range(3):
            K, c, h, d = [], b, z, g.uniform(0, TAU)
            for j in range(6):
                r = float(np.interp(h, [0, 1.2, 7, 14, 21, 27, 30], [8, 10, 15.5, 18.4, 17.6, 13, 9.4]))
                K.append((math.cos(c) * (r + .15), math.sin(c) * (r + .15), h))
                d += g.normal() * .7
                c, h = c + math.cos(d) * 2.6 / r, float(np.clip(h + math.sin(d) * 2.6, 2, 28))
            o.append(mode(teinte(tube(K, (1.05, .95, .8, .6, .4, .1), 5, M["craq"]), g.uniform(.2, .8)), "img"))
    o += [mode(net(q, 40), "img"), mode(lathe([(.01, 0), (9.6, 0), (18.6, 10.5), (18.4, 18), (10, 29), (12.6, 34.5), (10.6, 37), (.01, 35)], 9, M["cuite"], smooth=False, cap=False), "lo")]
    for i in range(6):                                       # filet
        for s in (-1, 1):
            t = np.linspace(0, 1, 26)
            b = i * TAU / 6 + s * t * TAU / 6 * 1.0
            z = 2 + 28 * t
            r = np.interp(z, [0, 7, 14, 21, 27, 30], [10.5, 16, 19, 18.3, 13.6, 10.4]) + .4
            o.append(mode(teinte(tube(np.stack([np.cos(b) * r, np.sin(b) * r, z], 1), [.85] * 26, 6, M["chanvre"]), g.uniform(.3, .8)), "img"))
    b = np.linspace(0, TAU, 41)
    for z in (30.2, 31.8):
        o.append(mode(tube(np.stack([np.cos(b) * 10.6, np.sin(b) * 10.6, z + 0 * b], 1), [1.0] * 41, 6, M["chanvre"]), "img"))
    for i in range(16):                                      # charbons dans le col
        a = i * 2.39996
        r = 9.0 * math.sqrt((i + .5) / 16)
        o.append(mode(place(caillou(4.6, 4.2, 3.6, 940 + i, "charbon", 9, 2), (math.cos(a) * r, math.sin(a) * r, 32.6), (i * 40, i * 25, 0)), "img"))
    for i in range(8):                                       # flammes : langues minces qui se tordent
        a = i * 2.39996
        c, s = math.cos(a), math.sin(a)
        r, h = .6 + .95 * i, (25, 20, 21, 16, 17, 13, 12, 10)[i]
        K = [(c * r, s * r, 32.5), (c * (r + 1.6) + s * 1.0, s * (r + 1.6) - c * 1.0, 32.5 + h * .35), (c * (r + .6) - s * 2.2, s * (r + .6) + c * 2.2, 32.5 + h * .7), (c * (r - .4) - s * .6, s * (r - .4) + c * .6, 32.5 + h)]
        pique(o, K, (1.5, 2.3, 1.2, .10), "craq", "ambre", .34, 18, 8, 3, 4, (.0, .9))
    rendre(o, "PotFeu", (40, 40, 48), 620, 512, sol=None, dist=135, cible=(0, 0, 21), touche=.8, saillie=1.2, cache=False)


def automate():
    """Petit automate de laiton sur trois pattes : chaudiere rivetee, oeil bleu, canon vers +X. 90 x 80 x 105."""
    debut()
    g = rng(940)
    o = []
    for i in range(3):                                       # pattes
        L = []
        hip, knee, foot = (13, 0, 42), (33, 0, 55), (41, 0, 3)
        for a, b, w, h, k in ((hip, knee, 7, 8.6, 1), (knee, foot, 6, 7.6, 2)):
            poutre(L, a, b, w, h, 941 + i * 7 + k, "laiton", (0, 1, 0))
        for p, r in ((hip, 6.6), (knee, 6.2)):
            L.append(mode(place(lathe([(.01, -6), (r * .7, -6), (r, -4.4), (r, 4.4), (r * .7, 6), (.01, 6)], 22, M["ferm"]), p, (90, 0, 0)), "img"))
            L.append(mode(place(lathe([(.01, -6), (r, -5), (r, 5), (.01, 6)], 6, M["ferm"], smooth=False, cap=False), p, (90, 0, 0)), "lo"))
        L.append(mode(tube(echine([(17, 3.4, 40), (28, 4, 40), (35, 3, 30), (38, 2, 17)], 20), [1.7] * 20, 7, M["cuivre"]), "img"))
        L += [mode(lathe([(.01, 0), (8.6, 0), (8.6, 1.8), (5, 4.6), (3.4, 9), (.01, 9)], 18, M["ferm"], cap=False), "img"), mode(lathe([(8.8, 0), (8.4, 2.2), (3.2, 8)], 6, M["ferm"], smooth=False, cap=False), "lo")]
        pose(L[-2:], (41, 0, 0))
        o += pose(L, Z3, (0, 0, 60 + i * 120))
    pr = [(.01, 34), (9, 35), (16, 40), (19.4, 48), (20, 58), (19.4, 68), (16, 76), (9, 82), (.01, 83.6)]
    S = echine([(r, 0, z) for r, z in pr], 70)
    q = lathe([(max(.01, p[0]), p[2]) for p in S], 72, M["laiton"], cap=False)
    P = getV(q)
    a = np.arctan2(P[:, 1], P[:, 0])
    j = np.abs(np.mod(a / TAU * 5 + .5, 1) - .5) * TAU / 5 * np.maximum(np.hypot(P[:, 0], P[:, 1]), 1)
    setV(q, P + getN(q) * (-1.1 * np.exp(-(j / .9) ** 2) + .5 * fbm(P / 8, 3, 943) - .8 * np.exp(-((P[:, 2] - 70) / .8) ** 2))[:, None])
    o += [mode(net(q, 36), "img"), mode(lathe([(.01, 33.6), (12, 36), (20.4, 49), (20.4, 67), (13.5, 79), (.01, 84)], 10, M["laiton"], smooth=False, cap=False), "lo")]
    for z, r in ((46, 19.4), (64, 20.2)):
        cercle(o, r, z, 4.2, 1.8, "ferm", 944, n=60, clous=14)
    A = [mode(lathe([(8.5, 0), (9.6, 2), (9.6, 7), (7.4, 9), (6.2, 14), (6.2, 24), (7.6, 25), (7.6, 28), (6.4, 29), (8.4, 33), (9.0, 35), (6.6, 35.4), (5.2, 32), (5.0, 26), (.01, 25)], 30, M["ferm"], cap=False), "img"), mode(lathe([(9.8, 0), (9.6, 8), (6.6, 12), (6.6, 25), (9.2, 35.4), (5.4, 34.6), (4.6, 27), (.01, 26)], 8, M["ferm"], smooth=False, cap=False), "lo")]
    A += [mode(lathe([(.01, 27), (5.2, 27)], 20, M["void"], cap=False), "img")]
    for z in (3.5, 17, 26.6):                                # canon et ses bagues
        A.append(mode(place(lathe([(r_, z_) for r_, z_ in ((7.0, -1.3), (8.4, -1.0), (8.4, 1.0), (7.0, 1.3))], 26, M["laiton"], cap=False), (0, 0, z), s=1.16 if z < 5 else .95), "img"))
    o += [aligne(k, (10, 0, 52), (11, 0, 52.4), (0, 1, 0)) for k in A]
    c = np.array((18.0, 0, 70.0))                            # l'oeil
    d = np.array((1, 0, .32))
    B = [mode(lathe([(8.4, -5), (8.6, 2.6), (7.6, 4), (6.4, 4), (6.0, 2.4), (.01, 2.4)], 28, M["ferm"], cap=False), "img"), mode(place(ico(3, M["eclair"]), (0, 0, 2.2), s=(6.0, 6.0, 2.8)), "img"), mode(lathe([(8.8, -5), (8.6, 3), (6.2, 4.4), (.01, 5.2)], 8, M["ferm"], smooth=False, cap=False), "lo")]
    o += [aligne(k, c, c + d, (0, 1, 0)) for k in B]
    o += pose(mode(engrenage(9.5, 3.6, 12, 945, "cuivre", 5), "img"), (-1, -20.6, 57), (90, 0, 0)) + pose(mode(engrenage(9.5, 3.6, 12, 946, "cuivre", 5), "img"), (-1, 20.6, 57), (90, 0, 0))
    for s in (-1, 1):
        o.append(mode(place(lathe([(.01, -2), (9.4, -2), (9.4, 2), (.01, 2)], 10, M["cuivre"], smooth=False, cap=False), (-1, s * 20.8, 57), (90, 0, 0)), "lo"))
    tourne(o, [(6.6, 81), (7, 84), (4.6, 86), (4.0, 96), (6.4, 98), (6.6, 101.6), (3.0, 105), (.01, 105)], "cuivre", 7, (-6, 0, 0), seed=947, seg=30)          # cheminee
    tourne(o, [(4.2, 79), (4.4, 84), (3, 87), (.01, 88.6)], "ferm", 6, (7, 6, 0), seed=948, seg=20)
    fil(o, [(-14, 0, 78), (-24, 0, 74), (-26, 0, 60), (-19, 0, 48)], 2.4, "cuivre", 4, .5)
    rendre(o, "Automate", (90, 80, 105), 900, 512, sol=None, dist=280, cible=(0, 0, 48), touche=1.4, saillie=1.8, cache=False)


def ronce():
    """Gerbe de ronces noires qui jaillit du sol, epines et pointes rouges. 130 x 130 x 90."""
    debut()
    g = rng(960)
    o = []
    n = 19
    for i in range(n):
        a = i * 2.39996 + g.normal() * .10
        c, s = math.cos(a), math.sin(a)
        k = (0, 1, 0, 2, 1, 0)[i % 6]
        r1, h, zt = ((62, 40, 13), (47, 76, 50), (25, 82, 88))[k]
        r1 *= g.uniform(.94, 1.04)
        t = g.normal() * 9
        K = [(c * 5, s * 5, -4), (c * 9 - s * t * .2, s * 9 + c * t * .2, h * .52), (c * r1 * .55 - s * t, s * r1 * .55 + c * t, h * .96), (c * r1 - s * t * .4, s * r1 + c * t * .4, zt)]
        S = echine(K, 44)
        R_ = np.interp(np.linspace(0, 1, 44), [0, .2, .6, 1], [5.2, 4.0, 2.6, .25])
        q = tube(S, R_ * (1 + .10 * np.sin(np.linspace(0, 1, 44) * 47 + i)), 9, M["ronc"])
        set_col(q, "tint", np.r_[np.repeat(np.linspace(.2, .7, 44), 10), .2, .7].astype(np.float32))
        q.data.materials.append(M["rougv"])
        q.data.polygons.foreach_set("material_index", np.r_[np.repeat(np.arange(43), 9) >= 36, np.zeros(9, bool), np.ones(9, bool)].astype(np.int32))
        o += [mode(q, "img"), mode(boyau(S[[0, 12, 24, 34, 43]], np.array((5.6, 4.0, 3.2, 2.4, .3)), 3, "ronc"), "lo")]
        for j in range(6):                                   # epines, celles du dehors aussi dans le maillage
            m = 8 + j * 5
            d = S[m + 1] - S[m - 1]
            d /= np.linalg.norm(d)
            u = np.cross(d, (-s, c, 0)) * (1 if j % 2 else -1) + np.array((-s, c, 0)) * g.normal() * .6
            u /= np.linalg.norm(u)
            l = 14.0 - j * 1.1
            pique(o, [S[m], S[m] + u * l * .6, S[m] + u * l + d * l * .5], (R_[m] * .95, 1.8, .15), "ronc", "rougv", .74, 8, 5, 3, 2, (.4, .6), lo=j in ((1, 4) if k else (2,)))
    for i in range(5):
        a = i * TAU / 5
        o.append(mode(place(caillou(22, 17, 13, 980 + i, "terre", 9, 2), (math.cos(a) * 13, math.sin(a) * 13, 1), (0, 0, i * 50)), "img"))
    q = lathe([(.01, 9), (9, 8), (19, 3), (23, 0)], 9, M["terre"], smooth=False, cap=False)
    o.append(mode(q, "lo"))
    rendre(o, "Ronce", (130, 130, 90), 900, 512, sol=None, dist=280, cible=(0, 0, 36), touche=1.4, saillie=1.8, cache=False)


def comete():
    """Comete : noyau noir fendu de lumiere, traine d'eclats effiles vers -X. 90 x 60 x 60."""
    debut()
    g = rng(990)
    o = []
    q = ico(7, M["charbon"])
    P = getV(q)
    P = chiseled(P / np.linalg.norm(P, axis=1)[:, None], rng(991), 14, .74, .96, .02)
    P = P * (20, 19, 19) + (22, 0, 0)
    setV(q, P)
    f = np.abs(fbm((P - (22, 0, 0)) / 17 + 5, 3, 992))
    setV(q, P + getN(q) * (-2.0 * np.exp(-(f / .05) ** 2) + .8 * fbm(P / 5, 3, 993))[:, None])
    q.data.materials.append(M["eclair"])
    vs = np.array([p.vertices[0] for p in q.data.polygons])
    q.data.polygons.foreach_set("material_index", (f < .042)[vs].astype(np.int32))
    o.append(mode(net(q, 28), "img"))
    o.append(mode(KA.reduire(enveloppe(P[::41] * (1, 1, 1), "charbon"), 90), "lo"))
    for i in range(24):                                      # la traine : longs eclats minces couches vers l'arriere
        c_ = i % 3
        a = i * 2.39996
        c, s = math.cos(a), math.sin(a)
        r0 = (21.0, 16, 8)[c_]
        x0 = (29, 14, 4)[c_] + g.uniform(-3, 3)
        x1 = (-14, -32, -46)[c_] * g.uniform(.80, 1.04)
        r1 = (24, 13, 4)[c_]
        L_ = x0 - x1
        K = [(x0, c * r0 * .93, s * r0 * .93), (x0 - L_ * .30, c * (r0 + 2.6) - s * 1.5, s * (r0 + 2.6) + c * 1.5), (x0 - L_ * .65, c * r1 * .95 - s * 4, s * r1 * .95 + c * 4), (x1, c * r1 * .7 - s * 9, s * r1 * .7 + c * 9)]
        pique(o, K, (.8, 3.7, 2.3, .12), "filb", "eclair", .46, 20, 6, 3, 4, (.0, .95))
    rendre(o, "Comete", (90, 60, 60), 640, 512, sol=None, dist=210, cible=(0, 0, 27), touche=1.1, saillie=1.6, cache=False, az=-55)


def prisme_():
    """Prisme : cristal taille dans une monture de laiton a trois griffes. 60 x 60 x 80."""
    debut()
    g = rng(1000)
    o = []
    P = []
    for z, r, n, a0 in ((2, .8, 3, 0), (22, 15, 6, .3), (40, 19.5, 6, .3), (58, 15.5, 6, .3), (79.5, .9, 3, .2)):
        for i in range(n):
            a = a0 + i * TAU / n + g.normal() * .05
            k = 1 + g.normal() * .05
            P.append((math.cos(a) * r * k, math.sin(a) * r * k, z + g.normal() * (1.6 if n > 3 else 0)))
    q = enveloppe(np.array(P), "pris")
    o.append(mode(copy(q), "lo"))
    q = facettes(q, 1001)
    o.append(mode(q, "img"))
    b = bmesh.new()                                          # aretes blanches
    b.from_mesh(q.data)
    for e in b.edges:
        if len(e.link_faces) == 2 and e.calc_face_angle(0) > .16:
            o.append(mode(tube([tuple(v.co) for v in e.verts], [.55, .55], 5, M["nacre"]), "img"))
    b.free()
    for i in range(3):                                       # eclats qui flottent dans la monture
        a = i * TAU / 3 + 1.35
        q = facettes(aiguille((math.cos(a) * 23, math.sin(a) * 23, 28 + i * 5), 3.4, 22, 1010 + i, (math.cos(a) * .15, math.sin(a) * .15, 1), "pris", 4), 1010 + i)
        o += [mode(copy(q), "lo"), mode(q, "img")]
    # Anneau de laiton incline et griffes
    L = []
    a = np.linspace(0, TAU, 73)
    L.append(mode(latte(np.stack([np.cos(a) * 26.4, np.sin(a) * 26.4, 0 * a], 1), 5.6, 3.6, 1020, "laiton", (0, 0, 1), usure=.5, t=.5), "img"))
    b = np.arange(16) / 16 * TAU
    L.append(mode(tore([np.stack([np.cos(b) * r, np.sin(b) * r, 0 * b + z], 1) for r, z in ((24.6, 2.8), (28.4, 2.8), (28.4, -2.8), (24.6, -2.8))], "laiton", False), "lo"))
    for i in range(12):
        c = i * TAU / 12
        L.append(mode(tube([(math.cos(c) * 28.4, math.sin(c) * 28.4, -1.6), (math.cos(c) * 28.4, math.sin(c) * 28.4, 1.6)], [.6, .6], 5, M["violv"]), "img"))
    for i in range(3):
        c = i * TAU / 3 + .35
        x, y = math.cos(c), math.sin(c)
        pique(L, [(x * 26, y * 26, 0), (x * 23, y * 23, 5), (x * 17.4, y * 17.4, 8)], (2.2, 1.9, .5), "laiton", None, .5, 10, 6, 3, 3)
        pique(L, [(x * 26, y * 26, 0), (x * 24, y * 24, -6), (x * 18.4, y * 18.4, -11)], (2.2, 1.9, .5), "laiton", None, .5, 10, 6, 3, 3)
    o += pose(L, (0, 0, 40), (16, -10, 0))
    rendre(o, "Prisme", (60, 60, 80), 620, 512, sol=None, dist=200, cible=(0, 0, 36), touche=.8, saillie=1.2, cache=False)

# ================================================================== 9. Machines de la Nuee
def couche_(L, c, d=(0, 1, 0), x=(0, 0, 1)):
    """Couche une liste modelisee autour de Z le long de d, origine en c."""
    c, d = np.asarray(c, float), np.asarray(d, float)
    for q in L:
        aligne(q, c, c + d, x)
    return L


def roue_(o, c, R, L, seed, bois="poutre", n=10, seg=18, cr=0, a0=0.0, cote_=1):
    """Roue d'axe Y : jante de bois, bandage de fer, rayons, moyeu ; cr : crampons."""
    g = rng(seed)
    A = []
    a = np.arange(110) / 110 * TAU
    e = R * .17
    pr = [(R - e, -L / 2 + 1), (R - e, L / 2 - 1), (R - 3, L / 2), (R - 3, -L / 2)]
    K = []
    for i in range(4):
        p, q = np.array(pr[i]), np.array(pr[(i + 1) % 4])
        K += [p + (q - p) * t for t in np.linspace(0, 1, 7)[:-1]]
    q = tore([np.stack([np.cos(a) * r, np.sin(a) * r, 0 * a + z], 1) for r, z in K], bois, t=.45 + .25 * np.sin(np.floor(a / TAU * 6) * 2.4)[None])
    P = getV(q)
    b = np.arctan2(P[:, 1], P[:, 0])
    j = np.abs(np.mod(b / TAU * 6, 1) - .5) * 2              # joints des jantes
    setV(q, P * (1 - (.02 * (j > .975))[:, None] * (1, 1, 0)) + getN(q) * (fbm(P / 6 + seed, 4, seed) * .9)[:, None])
    A.append(mode(net(q, 32), "img"))
    A.append(mode(net(tore([np.stack([np.cos(a) * r, np.sin(a) * r, 0 * a + z + .25 * np.sin(a * 17)], 1) for r, z in ((R - 3.4, -L / 2 - .8), (R, -L / 2 - .8), (R + .4, 0), (R, L / 2 + .8), (R - 3.4, L / 2 + .8))], "ferm", t=.5), 32), "img"))
    b = np.arange(seg) / seg * TAU
    A.append(mode(tore([np.stack([np.cos(b) * r, np.sin(b) * r, 0 * b + z], 1) for r, z in ((R - e, -L / 2), (R + .8, -L / 2), (R + .8, L / 2), (R - e, L / 2))], bois, False), "lo"))
    for i in range(n):
        c_ = a0 + i * TAU / n
        poutre(A, (math.cos(c_) * R * .12, math.sin(c_) * R * .12, 0), (math.cos(c_) * (R - e * .8), math.sin(c_) * (R - e * .8), 0), R * .115, L * .42, seed + 3 + i, bois, (-math.sin(c_), math.cos(c_), 0))
    m = [(.01, -L * .72), (R * .09, -L * .72), (R * .13, -L * .6), (R * .20, -L * .42), (R * .20, L * .42), (R * .13, L * .6), (R * .09, L * .72), (.01, L * .72)]
    A += [mode(lathe(m, 26, M["ferm"], smooth=False, cap=False), "img"), mode(lathe([m[0], m[2], m[3], m[4], m[5], m[7]], 8, M["ferm"], smooth=False, cap=False), "lo")]
    for i in range(cr):                                      # crampons
        c_ = (i + .5) * TAU / cr
        u = np.array((math.cos(c_), math.sin(c_), 0))
        t = np.array((-u[1], u[0], 0))
        q = taille(R * .10, 6.4, L * .98, seed + 40 + i, M["ferm"], 7, 1.2, .5, .3)
        w = bxc(-R * .05, R * .05, -3.2, 3.2, 0, L * .98, 1.4, "z", (1, 1), "ferm", True)
        for k, tag in ((q, "img"), (w, "lo")):
            P = getV(k)
            setV(k, t * P[:, :1] + u * (P[:, 1:2] + R + 2.4) + np.array((0, 0, 1.0)) * (P[:, 2:] - L * .49))
            A.append(mode(k, tag))
    o += couche_(A, c)


def plaques(o, S, n, mat, seed, R, z0, z1, pas=26.0, axe=None):
    """Rivets d'une chaudiere d'axe Z : coutures en anneaux et en long."""
    P, N = [], []
    for z in np.arange(z0, z1 + 1, pas):
        for i in range(n):
            b = (i + .5) * TAU / n
            for d in (-2.2, 2.2):
                P.append((math.cos(b) * R, math.sin(b) * R, z + d)); N.append((math.cos(b), math.sin(b), 0))
    rivets(rv := [], P, N, 1.5, mat)
    S += mode(rv, "img")


def faucheuse():
    """Moissonneuse de guerre a vapeur : rouleau de faux devant (+X), chaudiere au masque ardent, roues a crampons. 300 x 420 x 260."""
    debut()
    g = rng(1100)
    o = []
    for s in (-1, 1):                                        # longerons, traverses
        poutre(o, (-128, s * 62, 84), (66, s * 62, 84), 20, 24, 1101 + s, "poutre", (0, 1, 0))
        for x in (-110, -30, 50):
            o.append(mode(madrier((x - 9, s * 62, 84), (x + 9, s * 62, 84), 22.5, 26.5, 1104 + x + s, "ferm", (0, 1, 0), usure=.6), "img"))
        # bras du rouleau
        P = [(38, s * 118, 104), (70, s * 118, 96), (100, s * 118, 76)]
        q = latte(echine(P, 12), 9, 18, 1110 + s, "ferm", (0, 1, 0), usure=.8)
        o += [mode(q, "img")]
        for i, (p, r) in enumerate(((P[0], 13), (P[2], 15))):
            tourne(o, [(.01, -8), (r * .8, -8), (r, -6), (r, 6), (r * .8, 8), (r * .4, 9.5), (.01, 9.5)], "ferm", 9, p, (90, 0, 0), seed=1112 + i, seg=26)
        b = np.array(P)
        poutre(o, P[0], P[1], 9, 18, 1114 + s, "ferm", (0, 1, 0))
        poutre(o, P[1], P[2], 9, 18, 1116 + s, "ferm", (0, 1, 0))
        poutre(o, (38, 58 * s, 104), (38, s * 122, 104), 14, 14, 1118 + s, "ferm", (1, 0, 0))
    poutre(o, (-70, -122, 66), (-70, 122, 66), 13, 13, 1120, "ferm", (1, 0, 0))
    poutre(o, (40, -104, 38), (40, 104, 38), 10, 10, 1121, "ferm", (1, 0, 0))
    for s in (-1, 1):
        roue_(o, (-70, s * 128, 66), 63, 26, 1130 + s, n=8, seg=18, cr=12, a0=.2 * s)
        roue_(o, (40, s * 96, 38), 36, 18, 1140 + s, n=6, seg=14, cr=0, a0=.4)
        poutre(o, (40, s * 62, 38), (40, s * 62, 78), 12, 12, 1125 + s, "ferm", (1, 0, 0))
    # Chaudiere
    A = []
    R = 45
    pr = [(.01, -4), (R - 12, -4), (R - 4, 0), (R, 6), (R, 118), (R - 2, 122), (.01, 122)]
    tourne(A, pr, "ferm", 16, seed=1150, bosse=1.0, seg=90, t=.45)
    for z in (10, 46, 82, 114):
        cercle(A, R + .6, z, 8.5, 2.6, "laiton", 1151 + z, n=70)
    plaques(o, A, 22, "ferm", 1155, R + 2.4, 10, 114, 36)
    for i in range(4):                                       # tirants
        b = i * TAU / 4 + .5
        A.append(mode(tube([(math.cos(b) * (R + 3), math.sin(b) * (R + 3), 6), (math.cos(b) * (R + 3), math.sin(b) * (R + 3), 118)], [1.9, 1.9], 7, M["cuivre"]), "img"))
    # Masque de la porte : fentes de braise en eventail, comme un heaume
    F = [mode(lathe([(.01, 0), (R + 3, 0), (R + 4, 2), (R + 4, 8), (R + 1, 11), (R - 4, 12), (.01, 12)], 60, M["ferm"], smooth=False, cap=False), "img"), mode(lathe([(R + 4, 0), (R + 4, 8), (R - 2, 12), (R - 8, 14.6), (.01, 14.8)], 16, M["ferm"], smooth=False, cap=False), "lo")]
    F.append(mode(teinte(lathe([(R - 9, 12.6), (.01, 12.6)], 40, M["braise"], cap=False), .6), "img"))
    for i in range(9):                                       # barreaux
        x = (i - 4) * 8.6
        h = math.sqrt(max((R - 7) ** 2 - x * x, 4))
        F.append(mode(latte([(x, -h, 13), (x * .92, 0, 15.6), (x, h, 13)], 4.6, 4.2, 1160 + i, "ferm", (1, 0, 0), usure=1.0), "img"))
    F.append(mode(latte([(-R + 4, 9, 14.6), (0, 3, 17.6), (R - 4, 9, 14.6)], 9, 5, 1170, "laiton", (0, 1, 0), usure=.8), "img"))
    F.append(mode(tore([np.stack([np.cos(t_ := np.arange(48) / 48 * TAU) * r, np.sin(t_) * r, 0 * t_ + z], 1) for r, z in ((R - 9.5, 12), (R - 8, 16), (R - 3, 16), (R - 1, 12))], "laiton", False), "img"))
    F.append(mode(tore([np.stack([np.cos(t_ := np.arange(14) / 14 * TAU) * r, np.sin(t_) * r, 0 * t_ + z], 1) for r, z in ((R - 9.5, 14.4), (R - 8, 16.4), (R - 1, 12.4))], "laiton", False), "lo"))
    for i in range(12):
        b = i * TAU / 12
        rivets(rv := [], [(math.cos(b) * (R + .5), math.sin(b) * (R + .5), 11.2)], (0, 0, 1), 1.9, "laiton")
        F += mode(rv, "img")
    A += pose(F, (0, 0, 118))
    o += couche_(A, (-66, 0, 140), (1, 0, 0), (0, 1, 0))
    for x in (-40, 34):                                      # berceaux
        boite_(o, x - 8, x + 8, -58, 58, 92, 112, 1180 + x, "poutre", 10, 1.6, .8)
    # Cheminee et dome
    tourne(o, [(18, 176), (18, 184), (13.5, 187), (13, 226), (15, 228), (15, 233), (13, 235), (14, 243), (22, 254), (23, 259), (20, 260), (12.5, 247), (.01, 244)], "ferm", 12, (24, 0, 0), seed=1190, bosse=.8, seg=44)
    cercle(o, 14, 206, 7, 2.2, "laiton", 1191, (24, 0), 40, 8)
    o.append(mode(place(lathe([(12, 247), (.01, 247)], 20, M["braise"], cap=False), (24, 0, 0)), "img"))
    tourne(o, [(20, 176), (20, 188), (17, 191), (17, 200), (13, 209), (5, 213), (4, 220), (7, 222), (6, 226), (.01, 227)], "laiton", 12, (-26, 0, 0), seed=1192, bosse=.6, seg=44)
    for s in (-1, 1):                                        # tuyaux
        fil(o, [(-26, s * 14, 196), (-24, s * 38, 188), (-4, s * 53, 166), (26, s * 54, 150), (38, s * 62, 128), (38, s * 76, 112)], 4.6, "cuivre", 6, .8)
        for p, d in (((-4, s * 53, 166), (.8, .3 * s, -.6)), ((38, s * 72, 116), (0, .7 * s, -.7))):
            bride(rv := [], p, d, 5, "laiton", 6, 6)
            o += mode(rv, "img")
    # Foyer a l'arriere, grille de braise sur trois faces
    boite_(o, -128, -62, -44, 44, 92, 178, 1200, "ferm", 13, 2.2, .7, axe="z")
    for s in (-1, 1):
        o.append(mode(place(taille(40, 4, 40, 1201 + s, M["braise"], 8, .5, 0, .3), (-95, s * 43.4, 112)), "img"))
        for i in range(6):
            o.append(mode(madrier((-113 + i * 7.2, s * 46, 108), (-113 + i * 7.2, s * 46, 156), 3.6, 3, 1205 + i, "ferm", (1, 0, 0), usure=.8), "img"))
        for z in (110, 154):
            o.append(mode(madrier((-119, s * 46.4, z), (-71, s * 46.4, z), 5, 4, 1215 + z, "laiton", (0, 0, 1), usure=.6), "img"))
        rivets(rv := [], [(x, s * 44.6, z) for x in (-124, -66) for z in np.arange(98, 176, 11)], (0, s, 0), 1.6, "laiton")
        o += mode(rv, "img")
    boite_(o, -132, -58, -48, 48, 176, 184, 1220, "laiton", 12, 1.5, .5)
    # Plate-forme du conducteur, leviers, charbon
    for i in range(5):
        o.append(mode(madrier((-150, -48 + i * 24, 78), (-120, -48 + i * 24, 78), 22.5, 7, 1230 + i, ("wood", "chene")[i % 2], (0, 1, 0), usure=1.2), "img"))
    o.append(bx(-150, -120, -60, 60, 74.5, 81.5, "wood", ""))
    for i, (y, h, a) in enumerate(((-24, 62, 10), (-8, 70, -6), (18, 58, 14))):
        poutre(o, (-136, y, 80), (-136 - math.sin(math.radians(a)) * h * .4, y, 80 + h), 4, 5, 1240 + i, "ferm", (0, 1, 0))
        o.append(mode(place(ico(2, M["cuivre"]), (-136 - math.sin(math.radians(a)) * h * .4, y, 82 + h), s=5), "img"))
        o.append(mode(place(ico(1, M["cuivre"]), (-136 - math.sin(math.radians(a)) * h * .4, y, 82 + h), s=5.2), "lo"))
    # Rouleau de faux
    ax = np.array((102.0, 0, 76.0))
    A = [mode(lathe([(.01, -206), (6.4, -206), (7, -202), (7, 202), (6.4, 206), (.01, 206)], 16, M["ferm"], smooth=False, cap=False), "img"), mode(lathe([(.01, -206), (7.6, -206), (7.6, 206), (.01, 206)], 8, M["ferm"], smooth=False, cap=False), "lo")]
    for i, y in enumerate((-186, -148, -92, -46, 0, 46, 92, 148, 186)):
        q = engrenage(15, 9, 8, 1250 + i, "ferm", 0, .10) if False else [lathe([(.01, -5), (12, -5), (15, -3), (15, 3), (12, 5), (.01, 5)], 20, M["laiton"], smooth=False, cap=False)]
        A += pose(mode(q, "img"), (0, 0, y))
        A.append(mode(place(lathe([(7, -5.4), (15.4, -3.6), (15.4, 3.6), (7, 5.4)], 8, M["laiton"], smooth=False, cap=False), (0, 0, y)), "lo"))
        for j in range(3):
            L = []
            c1 = echine([(8, 6, 0), (24, 13, 0), (40, 11, 0), (54, -3, 0)], 30)
            c2 = echine([(10, -6, 0), (24, -1, 0), (37, -1.5, 0), (54, -3.4, 0)], 30)
            t = np.linspace(0, 1, 30)
            f = lambda C: lambda v: tuple(np.interp(v, t, C[:, k]) for k in range(3))
            lame(L, f(c1), f(c2), lambda v: 2.4 * (1 - .7 * v), ("argent", "ferm", "braise"), ((0, .55), (.45, 1), (1, 0)), 20, 40, vs=(0, .35, .7, 1), t=lambda w, v: .25 + .55 * w + .25 * np.sin(v * 50) * (w > .7), k=lambda w, v: np.where(w < .38, 1, 0), rel=lambda w, v: -.8 * np.clip(np.sin(v * 37 + 2 * w) - .75, 0, 1) * (w > .8))
            A += pose(L, (0, 0, y), (0, 0, j * 120 + i * 40))
    for s in (-1, 1):                                        # flasques d'extremite
        A.append(mode(place(net(tore([np.stack([np.cos(t_ := np.arange(60) / 60 * TAU) * r * (1 + .05 * np.sign(np.sin(t_ * 6))), np.sin(t_) * r * (1 + .05 * np.sign(np.sin(t_ * 6))), 0 * t_ + z], 1) for r, z in ((8, -3), (30, -2.4), (30, 2.4), (8, 3))], "ferm"), 30), (0, 0, s * 203)), "img"))
        A.append(mode(place(lathe([(.01, -3), (31, -2.6), (31, 2.6), (.01, 3)], 12, M["ferm"], smooth=False, cap=False), (0, 0, s * 203)), "lo"))
        rivets(rv := [], [(math.cos(b) * 23, math.sin(b) * 23, s * 206) for b in np.arange(8) * TAU / 8], (0, 0, s), 2.4, "laiton")
        A += mode(rv, "img")
    o += couche_(A, ax, (0, 1, 0))
    # Transmission : deux roues dentees et la chaine, au sud
    for (x, z, r, n) in ((102, 76, 24, 16), (10, 118, 17, 12)):
        for y in (-129,):
            o += pose(mode(engrenage(r, 7, n, 1280 + n, "laiton", 5), "img"), (x, y, z), (90, 0, 0))
            o.append(mode(place(lathe([(.01, -3.6), (r, -3.6), (r, 3.6), (.01, 3.6)], 14, M["laiton"], smooth=False, cap=False), (x, y, z), (90, 0, 0)), "lo"))
    poutre(o, (10, -60, 118), (10, -128, 118), 9, 9, 1290, "ferm", (1, 0, 0))
    for z0, z1 in ((101, 135), (53, 101)):
        a, b = np.array((102, -129.5, 76 + (24 if z0 > 60 else -24))), np.array((10, -129.5, 118 + (17 if z0 > 60 else -17)))
        o += mode(H.chaine(a, b, 3.6, "ferm") if "ferm" in H.Q else H.chaine(a, b, 3.6), "img")
        o.append(mode(boyau([a, (a + b) / 2, b], (3.4, 3.4, 3.4), 4, "ferm"), "lo"))
    # Lanternes et plaques de blindage
    for s in (-1, 1):
        q = taille(74, 5, 46, 1295 + s, M["ferm"], 13, 1.6, 1.6, .5)
        eclat(q, (37, 0, 46), 13, 1296)
        o.append(mode(place(q, (-6, s * 74, 92), (0, 0, 0)), "img"))
        o.append(bx(-43, 31, s * 74 - 2.6, s * 74 + 2.6, 92, 138, "ferm", ""))
        rivets(rv := [], [(-38 + i * 16, s * 77.4, z) for i in range(5) for z in (97, 133)], (0, s, 0), 1.9, "laiton")
        o += mode(rv, "img")
        for i in range(3):                                   # entailles de guerre peintes en travers : trois griffures de braise
            o.append(mode(latte([(-30 + i * 15, s * 77.0, 104), (-20 + i * 15, s * 77.0, 128)], 3.4, 1.6, 1300 + i, "braise", (1, 0, 0), usure=1.6), "img"))
    rendre(o, "Faucheuse", (300, 420, 260), 8200, 2048, sol=None, dist=760, cible=(10, 0, 95), touche=2.6, saillie=4.6, cache=False, az=-40, el=30)


def canon():
    """Gros canon de siege sur affut : tube de bronze frette, gueule vers +X, runes chauffees au rouge. 420 x 200 x 230."""
    debut()
    g = rng(1400)
    o = []
    # Tube, modelise le long de Z puis couche, un peu leve
    A = []
    pr = [(.01, -34), (6, -34), (11, -30), (12, -25), (7, -19), (9, -15), (24, -11), (35, -4), (41, 6), (42, 14), (39, 18), (39, 58), (42, 60), (43, 68), (39.5, 71), (36.5, 74), (34, 150), (37, 153), (37.5, 160), (33.6, 164), (31, 214), (33, 220), (37, 236), (41, 246), (42, 256), (39, 262), (33, 264), (24, 261), (22, 240), (21, 200), (.01, 200)]
    pl = [(.01, -34), (11, -30), (11, -24), (7.5, -17), (26, -11), (42, 6), (42, 16), (39.6, 58), (43.4, 62), (43.4, 69), (36.6, 75), (34, 150), (38, 154), (38, 161), (33, 166), (31, 214), (42.4, 247), (42.4, 257), (33, 264.5), (23, 258), (21, 215), (.01, 215)]
    q = tourne(A, pr, "bronze", 16, seed=1401, bosse=1.1, pl=pl, seg=110, t=.5)
    A.append(mode(teinte(lathe([(20.6, 214), (.01, 214)], 24, M["rougv"], cap=False), .7), "img"))
    A.append(mode(teinte(lathe([(21.2, 214), (22.0, 236), (22.6, 246)], 40, M["rougv"], cap=False), .15), "img"))
    for z, r in ((28, 39.6), (46, 39.4), (100, 36.6), (122, 35.8), (184, 33.2)):
        cercle(A, r + .6, z, 8, 3, "ferm", 1402 + z, n=64, clous=10)
    for k in range(12):                                      # gueule en dents
        b = (k + .5) * TAU / 12
        c, s = math.cos(b), math.sin(b)
        q = [enveloppe([(-5, 38, 258), (5, 38, 258), (-4, 44, 256), (4, 44, 256), (-2.6, 38, 266), (2.6, 38, 266), (0, 41, 274), (-4, 44, 248), (4, 44, 248)], "ferm")]
        q.append(mode(copy(q[0]), "lo"))
        mode(q[:1], "img")
        A += pose(q, Z3, (0, 0, math.degrees(b) - 90))
    prz, prr = [p[1] for p in pr[7:22]], [p[0] for p in pr[7:22]]
    for k in range(11):                                      # la fonte s'est fendue a la chauffe : longues crevasses rouges qui se ramifient
        b0, z0 = k * 2.39996, 62 + 150 * ((k * .618) % 1)
        depart = [(b0, z0, 0.0, 2.6, 11), ]
        for _ in range(3):
            depart.append((b0, z0, g.choice((-1, 1)) * g.uniform(.6, 1.1), 1.7, 6))
        T = []
        for i, (b, z, cap_, e, m) in enumerate(depart):
            if i:
                b, z = T[int(g.integers(2, len(T) - 2))]
            K = []
            d = cap_ + (0 if k % 2 else math.pi)
            for j in range(m):
                r = float(np.interp(z, prz, prr))
                K.append((math.cos(b) * (r + .5), math.sin(b) * (r + .5), z))
                if not i:
                    T.append((b, z))
                d2 = d + g.normal() * .62
                b, z = b + math.sin(d2) * 6.5 / r, float(np.clip(z + math.cos(d2) * 6.5, 60, 236))
            w = np.interp(np.linspace(0, 1, m), [0, .3, 1], [.5 if not i else 1, 1, .12]) * e
            A.append(mode(tube(K, w * 1.5, 6, M["void"]), "img"))
            K = [(x * 1.022, y * 1.022, z_) for x, y, z_ in K]
            A.append(mode(teinte(tube(K, w * .95, 6, M["rougv"]), .35), "img"))
    for s in (-1, 1):                                        # tourillons et dauphins
        L = []
        tourne(L, [(13, 0), (13, 30), (11, 33), (.01, 34)], "bronze", 10, seed=1430, seg=26)
        A += couche_(L, (0, s * 32, 96), (0, s, 0), (1, 0, 0))
    for z in (84, 142):
        L = []
        fil(L, [(36, 0, z - 11), (46, 0, z - 9), (49, 0, z), (46, 0, z + 9), (35, 0, z + 11)], 3.4, "ferm", 5, .6)
        A += L
    al = math.radians(9)
    ori = np.array((-98.0, 0, 133.0))
    o += couche_(A, ori, (math.cos(al), 0, math.sin(al)), (-math.sin(al), 0, math.cos(al)))
    # Flasques de l'affut
    for s in (-1, 1):
        S = [(-150, 14), (-138, 40), (-104, 52), (-96, 86), (-52, 92), (-46, 116), (-24, 130), (30, 134), (38, 118), (66, 112), (74, 74), (62, 46), (20, 40), (-60, 36), (-118, 8)]
        K = []
        for i in range(len(S)):
            a, b = np.array(S[i], float), np.array(S[(i + 1) % len(S)], float)
            K += [tuple(a + (b - a) * t + (0 if t == 0 else 1) * g.normal(0, .5, 2)) for t in np.linspace(0, 1, 6)[:-1]]
        L = []
        decoupe(L, K, 17, "poutre", (0, 0, -8.5), S2=S, t=.45)
        for i in range(5):                                   # joints de planches
            L.append(mode(tube([(-130, 22 + i * 22, 8.7), (70, 28 + i * 22, 8.7)], [.8, .8], 4, M["void"]), "img")) if 0 < i < 4 else None
        o += pose(L, (0, s * 58, 0), (90, 0, 0))
        y = s * 67.6
        for x0, z0, x1, z1 in ((-140, 30, -100, 46), (-90, 62, 64, 62), (-20, 44, -14, 128), (44, 48, 40, 116), (-60, 40, -58, 88)):
            o.append(mode(latte([(x0, y, z0), ((x0 + x1) / 2, y, (z0 + z1) / 2), (x1, y, z1)], 9, 3, 1440 + x0, "ferm", (0, 0, 1) if abs(x1 - x0) > abs(z1 - z0) else (1, 0, 0), usure=.8), "img"))
            n = 5 if abs(x1 - x0) + abs(z1 - z0) > 60 else 3
            rivets(rv := [], [(x0 + (x1 - x0) * t, y + s * 1.8, z0 + (z1 - z0) * t) for t in np.linspace(.08, .92, n)], (0, s, 0), 2.2, "laiton")
            o += mode(rv, "img")
        # susbande au-dessus du tourillon
        c = ori + np.array((math.cos(al), 0, math.sin(al))) * 96
        o.append(mode(latte([(c[0] + math.cos(b) * 17, s * 58, c[2] + math.sin(b) * 17) for b in np.linspace(-.1, math.pi + .1, 14)], 18, 5, 1450 + s, "ferm", (0, 1, 0), usure=.6), "img"))
        q = tube([(c[0] + math.cos(b) * 17.5, s * 58, c[2] + math.sin(b) * 17.5) for b in np.linspace(-.1, math.pi + .1, 7)], [1] * 7, 4, M["ferm"])
        bpy.data.objects.remove(q)
        b = np.linspace(-.1, math.pi + .1, 6)
        X = np.stack([np.stack([c[0] + np.cos(b) * r, 0 * b + s * 58 + w, c[2] + np.sin(b) * r], 1) for r, w in ((20, -9), (20, 9))])
        q = nappe(X, "ferm")
        if getN(q)[len(b) // 2, 2] < 0:
            q.data.flip_normals()
        o.append(mode(q, "lo"))
        roue_(o, (6, s * 84, 74), 74, 22, 1460 + s, "wood", 12, 20, 0, .1 * s)
        roue_(o, (-124, s * 70, 21), 21, 14, 1470 + s, "ferm", 5, 12, 0, .3)
    poutre(o, (6, -96, 74), (6, 96, 74), 15, 15, 1480, "ferm", (1, 0, 0))
    for x, z in ((-128, 24), (-74, 58), (50, 78)):           # entretoises
        poutre(o, (x, -52, z), (x, 52, z), 18, 18, 1482 + int(x), "poutre", (1, 0, 0))
    # Fleche arriere : bouclier de bois, crosse et anneau
    poutre(o, (-120, 0, 34), (-206, 0, 12), 30, 22, 1490, "poutre", (0, 1, 0), casse=(0, .2)) if False else poutre(o, (-120, 0, 34), (-200, 0, 14), 30, 22, 1490, "poutre", (0, 1, 0))
    for t in (.25, .6, .92):
        p = np.array((-120, 0, 34)) + np.array((-80, 0, -20)) * t
        o.append(mode(madrier(p - (4, 0, -1), p + (4, 0, -1), 33, 25, 1494 + int(t * 9), "ferm", (0, 1, 0), usure=.5), "img"))
    b = np.linspace(0, TAU, 21)
    o.append(mode(tube([(-206 + math.cos(w) * 9, math.sin(w) * 9, 13) for w in b], [2.8] * 21, 8, M["ferm"]), "img"))
    o.append(mode(tore([np.stack([-206 + np.cos(t_ := np.arange(8) / 8 * TAU) * r, np.sin(t_) * r, 0 * t_ + 13 + z], 1) for r, z in ((5.6, 0), (9, 3), (12.4, 0), (9, -3))], "ferm", False), "lo"))
    # Coin de pointage et vis, boulets
    q = enveloppe([(-98, -16, 96), (-98, 16, 96), (-50, -16, 96), (-50, 16, 96), (-98, -16, 104), (-98, 16, 104), (-50, -16, 116), (-50, 16, 116)], "chene")
    o += [mode(copy(q), "lo"), mode(q, "img")]
    boite_(o, -106, -34, -48, 48, 86, 97, 1500, "wood", 12, 1.6, 1.0)
    for i, (x, y, z) in enumerate(((-86, -34, 107), (-66, -36, 107), (-76, -35, 122))):
        q = ico(4, M["ferm"])
        P = getV(q)
        setV(q, P * 10.4 + getN(q) * (fbm(P * 2 + i, 3, 1510 + i) * 1.3)[:, None])
        o += [mode(place(q, (x, y, z)), "img"), mode(place(ico(2, M["ferm"]), (x, y, z), s=10.6), "lo")]
    # Cordes de recul
    for s in (-1, 1):
        cable(o, echine([(-126, s * 22, 128), (-140, s * 40, 104), (-124, s * 72, 84), (-96, s * 71, 66)], 50), 3.0, 1520 + s, "chanvre", 3, 12, 5, .8, t=.5)
    rendre(o, "Canon", (420, 200, 230), 6800, 2048, sol=None, dist=780, cible=(0, 0, 92), touche=2.6, saillie=3.4, cache=False, az=-48, el=28)


def fontaine():
    """Fontaine des marais : margelle moussue, racines tordues qui portent une vasque, trois lanternes vertes, eau lourde. Diametre 300, haut 260."""
    debut()
    g = rng(1600)
    o = []
    n = 12
    for i in range(n):                                       # margelle
        a = i * 360 / n
        for (r, dx, z0, h, k, m) in ((131, 34, -22, 60, 0, ("limon", "ancs", "limon")[i % 3]), (133, 38, 36, 20, .5, ("anc", "limon", "anc", "limon")[i % 4])):
            dy = 2 * (r + dx / 2) * math.tan(math.pi / n) - 1.6
            q = bloc(dx, dy, h, 1601 + i * 3 + int(k * 2), m, 13, 4, 2.0, 1.4)
            P = getV(q)
            P[:, 1] *= (r + P[:, 0]) / (r + dx / 2)
            setV(q, P)
            if g.random() < .5:
                eclat(q, (dx / 2, dy / 2 * g.choice((-1, 1)), h), g.uniform(12, 20), 1640 + i)
            o.append(mode(place(net(q, 30), (math.cos(math.radians(a + k * 0)) * r, math.sin(math.radians(a)) * r, z0 + (g.normal() * 1.0 if k else 0)), (g.normal() * .8, g.normal() * .8, a)), "peau"))
    th = np.linspace(0, TAU, 145)[:-1]                       # eau du bassin
    rr = np.linspace(116, 10, 60)
    A_, R_ = np.meshgrid(th, rr, indexing="ij")
    x, y = np.cos(A_) * R_, np.sin(A_) * R_
    w = fbm(np.stack([x / 26, y / 26, 0 * x], -1).reshape(-1, 3), 3, 1650, ridged=True).reshape(x.shape)
    rid = np.zeros_like(x)
    for k in range(3):                                       # ronds sous les chutes
        c = math.radians(-30 + 120 * k)
        d = np.hypot(x - math.cos(c) * 80, y - math.sin(c) * 80)
        rid = rid + np.cos(d * .42) * np.exp(-d / 26)
    q = nappe(np.stack([x, y, 44 + .9 * rid + .5 * w], -1), "eaum", boucle=False, t=np.clip(.10 + .55 * np.clip(rid, 0, 1) + .55 * np.clip(w - .55, 0, 1) * 2 + .25 * (R_ < 34), 0, 1))
    if getN(q)[:, 2].mean() < 0:
        q.data.flip_normals()
    b = bmesh.new(); b.from_mesh(q.data); bmesh.ops.remove_doubles(b, verts=b.verts[:], dist=.01); b.to_mesh(q.data); b.free()
    X = nappe(np.stack([np.r_[x, x[:1]][-2:], np.r_[y, y[:1]][-2:], np.full((2, 60), 44.0)], -1), "eaum", t=.2)
    if getN(X)[:, 2].mean() < 0:
        X.data.flip_normals()
    o += [mode(q, "img"), mode(X, "img"), mode(lathe([(118, 44.4), (.01, 44.4)], 12, M["eaum"], smooth=False, cap=False), "lo")]
    # Racines tordues
    for i in range(5):
        t = np.linspace(0, 1, 40)
        a = i * TAU / 5 + 2.6 * t + .3
        r = np.interp(t, [0, .12, .35, .65, .9, 1], [44, 30, 17, 14, 30, 46])
        z = np.interp(t, [0, .12, .35, .65, .9, 1], [26, 52, 84, 118, 140, 148])
        S = np.stack([np.cos(a) * r, np.sin(a) * r, z], 1)
        R0 = np.interp(t, [0, .3, .8, 1], [13, 11.5, 10, 6])
        o.append(mode(racine(S, R0, 1660 + i, "ecorce" if i % 2 else "root", maille=1.3), "img"))
        o.append(mode(boyau(S[[0, 5, 11, 18, 25, 32, 39]], R0[[0, 5, 11, 18, 25, 32, 39]] * 1.05, 6, "root"), "lo"))
    tourne(o, [(24, 30), (17, 60), (14, 140)], "limon", 8, seed=1668, seg=30, cap=False)
    # Vasque haute
    pr = [(.01, 138), (22, 139), (44, 145), (60, 156), (66, 167), (67, 172), (63, 175), (59, 172), (57, 168), (.01, 167)]
    q = tourne(o, pr, "limon", 14, seed=1670, bosse=1.8, pl=[(18, 138), (44, 145), (61, 156), (67.6, 168), (66.6, 175), (59, 173), (57.6, 168.4)], seg=110)
    P = getV(q)
    a = np.arctan2(P[:, 1], P[:, 0])
    f = np.abs(np.mod(a / TAU * 16, 1) - .5) * 2             # feuilles taillees sous la vasque
    setV(q, P + getN(q) * ((1.6 * (f > .3) - 1.6 * (np.abs(f - .3) < .10)) * sstep(142, 146, P[:, 2]) * sstep(166, 162, P[:, 2]))[:, None])
    for k in (0, 1, 2):
        c = math.radians(-30 + 120 * k)
        eclat(q, (math.cos(c) * 70, math.sin(c) * 70, 178), 15, 1672 + k)
    q = lathe([(r, 168.6 + .5 * math.sin(r * .8)) for r in np.linspace(58, .05, 40)], 60, M["eaum"], cap=False)
    P = getV(q)
    set_col(q, "tint", np.clip(.25 + .3 * np.sin(np.hypot(P[:, 0], P[:, 1]) * .8), 0, 1).astype(np.float32))
    o += [mode(q, "img"), mode(lathe([(58, 169), (.01, 169)], 12, M["eaum"], smooth=False, cap=False), "lo")]
    for k in range(3):                                       # les chutes
        a0 = -30 + 120 * k
        L = []

        def f(u, v, fin):
            x = 60 + 17 * np.sin(np.clip(v * 1.5, 0, 1) * math.pi / 2) + 3 * v + (1.6 * np.cos(u * 9 + 3 * np.sin(v * 7)) * sstep(.05, .3, v) if fin else 0)
            y = u * (11 + 7 * v ** 2) + (2.2 * np.sin(v * 8 + u * 3) * v if fin else 0)
            return x, y, 171 - 5 * np.clip(1 - v * 5, 0, 1) * 0 - 127 * v ** 1.55
        feuille(L, f, ("eaumv", "eaum"), 40, 80, 4, 7, 4.0, lambda u, v: .35 + .4 * np.abs(np.sin(u * 7 + 1.5 * np.sin(v * 5))) + .3 * (v > .9), lambda u, v: (np.sin(u * 11 + 2.4 * np.sin(v * 6) + k) < -.45).astype(int), lambda u, v: .8 * np.sin(u * 11 + 2.4 * np.sin(v * 6)))
        o += pose(L, Z3, (0, 0, a0))
        c = math.radians(a0)
        for i in range(12):                                  # ecume
            b, r = g.uniform(0, TAU), 20 * math.sqrt(g.random())
            o.append(mode(place(ico(2, M["eaumv"]), (math.cos(c) * 82 + math.cos(b) * r, math.sin(c) * 82 + math.sin(b) * r, 45), s=(g.uniform(1.5, 4), g.uniform(1.5, 4), 1.6)), "img"))
    # Trois potences de fer et leurs lanternes
    for k in range(3):
        a0 = -90 + 120 * k
        L = []
        S = echine([(8, 0, 160), (10, 0, 196), (24, 0, 232), (52, 0, 250), (78, 0, 244), (90, 0, 226), (84, 0, 214), (77, 0, 221)], 50)
        q = tube(S, np.interp(np.linspace(0, 1, 50), [0, .6, 1], [6.4, 4.4, 1.8]), 10, M["ferm"])
        P = getV(q)
        setV(q, P + getN(q) * (fbm(P / 5, 3, 1690 + k) * 1.0)[:, None])
        L += [mode(q, "img"), mode(boyau(S[[0, 10, 19, 27, 34, 40, 49]], (6.8, 6.2, 5.6, 5, 4.6, 3.6, 2.2), 6, "ferm"), "lo")]
        L += mode(KC.lanterne((86, 0, 217), 1700 + k, 1.45, "maraf"), "img")
        L.append(mode(place(lathe([(3, 1), (6, -6), (20.6, -13), (20.6, -17.6), (14.6, -19), (14.6, -47), (18.6, -49), (18.6, -55), (.01, -55)], 6, M["cuivre"], smooth=False, cap=False), (86, 0, 217)), "lo"))
        L.append(mode(tube([(86, 0, 215), (86, 0, 222)], [1.6, 1.6], 6, M["ferm"]), "img"))
        o += pose(L, Z3, (0, 0, a0))
    tourne(o, [(12, 160), (13, 172), (9, 178), (8, 214), (12, 220), (12, 226), (6, 232), (4, 246), (.01, 260)], "ferm", 8, seed=1710, seg=26)
    # Mousse, nenuphars, roseaux
    for i in range(9):
        a = i * TAU / 9 + g.normal() * .2
        if abs(math.remainder(a - math.radians(-30), TAU / 3)) < .35:
            a += .5
        r, s = g.uniform(72, 98), g.uniform(9, 15)
        b = np.linspace(.25, TAU - .25, 26)
        q = mesh("pad", np.r_[[(0, 0, .8)], np.stack([np.cos(b) * s, np.sin(b) * s, 1.4 + .5 * np.sin(b * 3)], 1)], [(0, j, j + 1) for j in range(1, 26)], M["feuv"])
        if getN(q)[:, 2].mean() < 0:
            q.data.flip_normals()
        o.append(mode(place(teinte(q, g.uniform(.3, .9)), (math.cos(a) * r, math.sin(a) * r, 44.6), (0, 0, g.uniform(0, 360))), "img"))
    for (a, m) in ((200, 7), (52, 5), (318, 4)):             # touffes de roseaux entre bassin et margelle
        for i in range(m):
            b = math.radians(a + g.normal() * 9)
            r = g.uniform(100, 111)
            h = g.uniform(34, 66)
            d = g.normal(0, 7, 2)
            p = np.array((math.cos(b) * r, math.sin(b) * r, 42))
            pique(o, [p, p + (d[0] * .3, d[1] * .3, h * .6), p + (d[0], d[1], h)], (1.9, 1.5, .4), "feuv", None, .6, 12, 6, 3, 3, (.3, .8))
            if i % 2 == 0:
                q = p + np.array((d[0], d[1], h)) * .92
                o.append(mode(place(lathe([(.01, -7), (2.2, -5), (2.4, 4), (.01, 7)], 10, M["ecorce"]), tuple(q)), "img"))
                o.append(mode(place(lathe([(.01, -7), (2.8, 0), (.01, 7)], 4, M["ecorce"], smooth=False, cap=False), tuple(q)), "lo"))
    rendre(o, "Fontaine", (300, 300, 260), 7000, 2048, .60, dist=760, cible=(0, 0, 95), touche=2.6, maille=3.0, saillie=3.6, cache=False, az=-40, el=30)


def givrier():
    """Coeur de glace serre dans une cage de fer ; la glace passe entre les barreaux. 220 x 220 x 330."""
    debut()
    g = rng(1800)
    o = []
    # Socle
    for i in range(8):
        a = i * 45 + 22.5
        q = bloc(46, 78, 44, 1801 + i, ("ancs", "anc")[i % 2], 13, 5, 2.0, 1.2)
        P = getV(q)
        P[:, 1] *= (84 + P[:, 0]) / 107
        setV(q, P)
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        o.append(mode(place(net(q, 30), (c * 82, s * 82, -22), (0, 0, a)), "peau"))
    o.append(mode(place(bloc(120, 120, 36, 1810, "ancs", 10, 3, .5, .5), (0, 0, -18), (0, 0, 20)), "peau"))
    b8 = np.arange(9) * TAU / 8
    for r, z, w, h in ((103, 12, 13, 5), (84, 25, 10, 9)):   # ceintures de fer
        P = np.stack([np.cos(b8) * r, np.sin(b8) * r, 0 * b8 + z], 1)
        for i in range(8):
            q = madrier(P[i], P[i + 1], w, h, 1812 + i, "ferm", (0, 0, 1), usure=.8)
            o.append(mode(q, "img"))
        rivets(rv := [], [((P[i] + P[i + 1]) / 2 * (1 + (h / 2 + .8) / r / math.cos(math.pi / 8)) + (P[i + 1] - P[i]) * t) * (1, 1, 0) + (0, 0, z) for i in range(8) for t in (-.3, 0, .3)], [((P[i] + P[i + 1]) / 2 * (1, 1, 0)) / np.linalg.norm((P[i] + P[i + 1])[:2] / 2) for i in range(8) for t in (-.3, 0, .3)], 2.0, "ferm")
        o += mode(rv, "img")
        t_ = np.arange(8) / 8 * TAU
        o.append(mode(tore([np.stack([np.cos(t_) * q_, np.sin(t_) * q_, 0 * t_ + z + e], 1) for q_, e in ((r - h * .6, w / 2), (r + h * .6, w / 2), (r + h * .6, -w / 2), (r - h * .6, -w / 2))], "ferm", False), "lo"))
    # Glace
    def eg(c, R, h, seed, axe, mat, n=6):
        q = facettes(aiguille(c, R, h, seed, axe, mat, n, .62, .38), seed)
        o.append(mode(copy(q), "lo"))
        P = getV(q)
        o.append(mode(q, "img"))
    eg((0, 0, 14), 44, 262, 1820, (.03, -.02, 1), "glacv", 7)
    eg((-10, 8, 14), 38, 214, 1821, (-.12, .10, 1), "glac", 6)
    eg((12, -8, 14), 36, 190, 1822, (.20, -.12, 1), "glac", 6)
    eg((4, 14, 14), 32, 178, 1823, (.06, .26, 1), "glac", 6)
    for i, (a, el, r, h, z) in enumerate(((-75, 38, 17, 104, 60), (-15, 30, 15, 98, 96), (40, 42, 17, 108, 50), (105, 34, 16, 100, 84), (160, 40, 18, 106, 60), (215, 28, 14, 96, 110), (268, 22, 13, 92, 150), (345, 50, 14, 104, 24), (75, 24, 12, 88, 150), (190, 55, 14, 100, 26))):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        e = math.radians(el)
        eg((c * 14, s * 14, z), r, h, 1830 + i, (c * math.cos(e), s * math.cos(e), math.sin(e)), ("glac", "glacv", "glac")[i % 3], 5 + i % 2)
    # Cage
    zz = np.array([14, 40, 80, 130, 180, 225, 262, 288, 300])
    rr = np.array([82, 86, 92, 94, 88, 74, 52, 28, 16.0])
    S = echine([(r, 0, z) for r, z in zip(rr, zz)], 60)
    for i in range(8):
        a = i * 45 + 22.5
        L = [mode(latte(S[::3], 11, 9, 1850 + i, "ferm", (0, 1, 0), usure=1.2), "img")]
        K = S[[0, 10, 22, 34, 44, 52, 59]]
        X = []
        for y, d in ((-5.7, -4.8), (5.7, -4.8), (5.7, 4.8), (-5.7, 4.8)):
            T = np.gradient(K, axis=0)
            T /= np.linalg.norm(T, axis=1)[:, None]
            nrm = np.stack([T[:, 2], 0 * T[:, 0], -T[:, 0]], 1)
            X.append(K + nrm * d + np.array((0, y, 0)))
        X = np.array(X)
        V = X.reshape(-1, 3)
        q = mesh("barreau", V, [(j * 7 + k, ((j + 1) % 4) * 7 + k, ((j + 1) % 4) * 7 + k + 1, j * 7 + k + 1) for j in range(4) for k in range(6)], M["ferm"], False)
        dehors(q, (90, 0, 130))
        if i % 1 == 0:
            q = q
        L.append(mode(q, "lo"))
        # petites pointes tournees vers la glace
        for z in (60, 158, 214):
            j = int(np.argmin(np.abs(S[:, 2] - z)))
            L.append(mode(tube([S[j] + (3, 0, 0), S[j] - (15, 0, 0)], [3.2, .3], 6, M["ferm"]), "img"))
        o += pose(L, Z3, (0, 0, a))
    t_ = np.linspace(0, TAU, 65)
    u_ = np.arange(16) / 16 * TAU
    for i, z in enumerate((78, 146, 222)):                   # cerceaux
        r = float(np.interp(z, S[:, 2], S[:, 0])) + 6.4
        cercle(o, r, z, 13, 5, "ferm", 1870 + i, n=64, clous=0)
        o.append(mode(tore([np.stack([np.cos(u_) * (r + e), np.sin(u_) * (r + e), 0 * u_ + z + h], 1) for e, h in ((-2.6, 6.6), (3, 6.6), (3, -6.6), (-2.6, -6.6))], "ferm", False), "lo"))
        for k in range(8):
            a = math.radians(k * 45 + 22.5)
            q = lathe([(5.6, 0), (6, 2), (4, 4.6), (.01, 5.4)], 6, M["laiton"], smooth=False)
            o.append(mode(aligne(q, (math.cos(a) * (r + 1.4), math.sin(a) * (r + 1.4), z), (math.cos(a) * (r + 9), math.sin(a) * (r + 9), z), (0, 0, 1)), "img"))
        for k in range(16):                                  # glacons pendus
            a = k * TAU / 16 + g.normal() * .1
            l = g.uniform(9, 27)
            p = np.array((math.cos(a) * (r + .5), math.sin(a) * (r + .5), z - 5))
            pique(o, [p, p - (0, 0, l * .5), p - (g.normal() * .8, 0, l)], (3.2, 2.0, .2), "glac", None, .6, 8, 6, 3, 2, (.5, .9), lo=l > 14)
    # Chapeau, anneau
    tourne(o, [(24, 292), (26, 296), (26, 304), (18, 309), (9, 312), (8, 318), (.01, 319)], "ferm", 10, seed=1890, seg=36)
    b = np.linspace(0, TAU, 25)
    o.append(mode(tube([(0, math.cos(w) * 9.4, 320 + math.sin(w) * 9.4 - 1.5) for w in b], [3] * 25, 9, M["ferm"]), "img"))
    k8 = np.arange(9) / 9 * TAU
    o.append(mode(tore([np.stack([0 * k8 + z, np.cos(k8) * r, 318.5 + np.sin(k8) * r], 1) for r, z in ((6, 0), (9.4, 3.3), (12.8, 0), (9.4, -3.3))], "ferm", False), "lo"))
    for i in range(16):                                      # neige sur le socle, glace en crue
        a = i * TAU / 16 + g.normal() * .15
        r = g.uniform(76, 96)
        q = caillou(g.uniform(30, 48), g.uniform(26, 40), g.uniform(11, 17), 1900 + i, "neig", 7, 3, .03)
        o.append(mode(place(q, (math.cos(a) * r, math.sin(a) * r, 21), (0, 0, math.degrees(a))), "roc"))
        if i % 2:
            eg((math.cos(a) * 88, math.sin(a) * 88, 16), g.uniform(5, 8), g.uniform(26, 46), 1930 + i, (math.cos(a) * .4, math.sin(a) * .4, 1), "glac", 5)
    for i in range(7):                                       # neige sur le chapeau et les cerceaux
        a = i * TAU / 7
        o.append(mode(place(caillou(15, 13, 6, 1950 + i, "neig", 6, 2, .03), (math.cos(a) * 15, math.sin(a) * 15, 306)), "img"))
    rendre(o, "Givrier", (220, 220, 330), 5600, 2048, .5, dist=800, cible=(0, 0, 140), touche=2.6, maille=2.6, saillie=3.4, cache=False, az=-38, el=26)

# ================================================================== 10. Le Grand Metier
def pierre_(o, X0, X1, Y0, Y1, Z0, Z1, seed, mat="gres", b=5.0, casse=1.5, rug=1.1, n=15, ecl=0.0, bas=False, r=Z3, ch=None):
    """Gros bloc d'appareil ebreche et son double leger a aretes abattues."""
    X, Y, Z = X1 - X0 - .8, Y1 - Y0 - .8, Z1 - Z0 - .8
    q = bloc(X, Y, Z, seed, mat, n, b, casse, rug)
    g = rng(seed + 7)
    if ecl:
        eclat(q, (g.choice((-1, 1)) * X / 2, g.choice((-1, 1)) * Y / 2, Z * g.choice((.1, 1.0))), ecl * g.uniform(.8, 1.2), seed)
    teinte(net(q, 30), float(g.uniform(.2, .85)))
    c = b * .55 if ch is None else ch
    L = [mode(q, "img"), mode(bxc(-X / 2, X / 2, -Y / 2, Y / 2, 0, Z1 - Z0, c, "z", (1, 1), mat, bas), "lo")]
    o += pose(L, ((X0 + X1) / 2, (Y0 + Y1) / 2, Z0), r)
    return q


def tesselles(o, a, b, h, seed, n=(0, -1, 0), mat="turq", rangs=3, w=9.0, casse=.12, trous=.10, ep=2.6):
    """Bande d'email de a a b (bord bas), hauteur h, normale n : trois rangs decales, des manques."""
    g = rng(seed)
    a, b, n = np.asarray(a, float), np.asarray(b, float), np.asarray(n, float)
    l = float(np.linalg.norm(b - a))
    u = (b - a) / l
    v = np.cross(n, u)
    if v[2] < 0 or (abs(v[2]) < .1 and v.sum() < 0):
        u, a = -u, b
        v = np.cross(n, u)
    m = max(2, int(l / w))
    C, W = [], []
    for i in range(rangs):
        for j in range(m + 1):
            t0, t1 = max(0, (j - .5 * (i % 2)) / m), min(1, (j + 1 - .5 * (i % 2)) / m)
            c = (t0 + t1) / 2
            if t1 - t0 < .2 / m or g.random() < casse or fbm(np.array([[c * l / 40 + seed, i * .15, 1.0]]), 2, seed)[0] > .42 - trous * 1.6:
                continue
            C.append(a + u * l * c + v * h * (i + .5) / rangs)
            W.append((t1 - t0) * l - 1.4)
    if C:
        o.append(mode(ecailles(C, u, v, W, h / rangs - 1.4, ep, seed + 1, mat, jeu=.05, ch=.22, dev=.03), "img"))


def bandage(o, a, b, w, h, seed, mat="ferm", x=(1, 0, 0), clous=True, lo=False, k=1.05):
    """Frette de metal autour d'une poutre : manchon un peu plus gros que le bois."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    q = madrier(a, b, w * k + 3, h * k + 3, seed, mat, x, usure=.6)
    o.append(mode(q, "img"))
    if lo:
        d = np.linalg.norm(b - a)
        o.append(mode(aligne(bx(-w * k / 2 - 1.5, w * k / 2 + 1.5, -h * k / 2 - 1.5, h * k / 2 + 1.5, 0, d, mat, ""), a, b, x), "lo"))
    if clous:
        t = (b - a) / np.linalg.norm(b - a)
        x = np.asarray(x, float)
        x = x - t * (x @ t)
        x /= np.linalg.norm(x)
        y = np.cross(t, x)
        c = (a + b) / 2
        P, N = [], []
        for s in (-1, 1):
            for f in (-.3, .3):
                P += [c + y * s * (h * k / 2 + 1.6) + x * w * f, c + x * s * (w * k / 2 + 1.6) + y * h * f]
                N += [y * s, x * s]
        rivets(rv := [], P, N, min(w, h) * .06, "laiton")
        o += mode(rv, "img")


def medaillon(o, c, d, R, seed, x=(0, 0, 1), mat="laiton", vif_="filo", e=9.0, n=8):
    """Disque de laiton aux huit fils : jante, huit rayons, chas au centre."""
    L = []
    pr = [(.01, 0), (R, 0), (R, e * .6), (R * .94, e), (R * .82, e), (R * .78, e * .5), (R * .30, e * .5), (R * .27, e * 1.1), (R * .16, e * 1.2), (.01, e * 1.2)]
    q = lathe(pr, 64, M[mat], smooth=False, cap=False)
    P = getV(q)
    setV(q, P + getN(q) * (fbm(P / 9 + seed, 3, seed) * .5)[:, None])
    L.append(mode(teinte(q, .45), "img"))
    L.append(mode(lathe([(R, 0), (R, e * .7), (R * .9, e), (.01, e * 1.05)], 14, M[mat], smooth=False, cap=False), "lo"))
    for i in range(n):
        a = i * TAU / n + .2
        c_, s = math.cos(a), math.sin(a)
        L.append(mode(tube([(c_ * R * .24, s * R * .24, e * .7), (c_ * R * .55, s * R * .55, e * .95), (c_ * R * .84, s * R * .84, e * .8)], [R * .05, R * .034, R * .05], 6, M[mat]), "img"))
        b = a + TAU / n / 2
        L.append(mode(teinte(tube([(math.cos(b) * R * .36, math.sin(b) * R * .36, e * .55), (math.cos(b) * R * .72, math.sin(b) * R * .72, e * .55)], [R * .035, R * .012], 5, M[vif_]), .5), "img"))
    b = np.linspace(0, TAU, 25)
    L.append(mode(tube([(math.cos(w) * R * .07, math.sin(w) * R * .15, e * 1.25) for w in b], [R * .026] * 25, 6, M[vif_]), "img"))
    o += couche_(L, c, d, x)


def metier():
    """Le Grand Metier : deux montants de gres et de bois noir, seize fils tendus par des poids de pierre, la toile commencee, la navette. 520 x 1100 x 780."""
    debut()
    g = rng(2000)
    o = []
    P0, P1 = np.array((4.0, 0, 642)), np.array((150.0, 0, 92))          # plan des fils : haut, bas
    pt = lambda u, y, d=0.0: P0 + (P1 - P0) * u + np.array((0, y, 0)) + np.array((.967, 0, .256)) * d
    for s in (-1, 1):
        Y = lambda a, b: (min(s * a, s * b), max(s * a, s * b))
        k = 2010 + 100 * (s > 0)
        # soubassement a degres
        for i, (x0, x1, m) in enumerate(((-260, -128, "gres"), (-128, 4, "gress"), (4, 134, "gres"), (134, 260, "gres"))):
            pierre_(o, x0, x1, *Y(322, 550), -22, 58, k + i, m, 7, 1.8, 1.4, 18, 24 if i in (0, 3) else 0)
        for i, (x0, x1, m) in enumerate(((-222, -72, "gres"), (-72, 84, "gres"), (84, 224, "gress"))):
            pierre_(o, x0, x1, *Y(340, 534), 58, 122, k + 10 + i, m, 6, 1.6, 1.4, 17, 20 if i != 1 else 0)
        for i, (x0, x1, m) in enumerate(((-198, -96, "gress"), (-96, 26, "gres"))):
            pierre_(o, x0, x1, *Y(356, 520), 122, 208, k + 20 + i, m, 6, 1.6, 1.4, 17, 18)
        pierre_(o, 128, 214, *Y(384, 494), 122, 186, k + 24, "gres", 6, 1.8, 1.4, 14, 18)
        for i, (x0, x1, m) in enumerate(((-184, -72, "gres"), (-72, 12, "gress"))):
            pierre_(o, x0, x1, *Y(366, 510), 208, 286, k + 30 + i, m, 6, 1.6, 1.4, 16, 20)
        # bandes d'email : dehors, dedans, devant
        for y, n in ((s * 534.6, s), (s * 339.4, -s)):
            tesselles(o, (-216, y, 78), (218, y, 78), 26, k + 40 + n, (0, n, 0), w=12, ep=3)
        tesselles(o, (224.6, s * 346, 78), (224.6, s * 528, 78), 26, k + 44, (1, 0, 0), w=12, ep=3)
        tesselles(o, (-190, s * 520.6, 232 - 90), (18, s * 520.6, 232 - 90), 18, k + 46, (0, s, 0), rangs=2, w=12, ep=3)
        for i in range(4):                                   # gravures : fils qui montent, creuses dans la face exterieure
            x = -168 + i * 30
            o.append(mode(teinte(tube([(x, s * 511, 214), (x + 3, s * 511.4, 246), (x - 2, s * 511, 280)], [2.2, 2.0, 1.6], 5, M["f%02d" % ((i * 4 + 2 * (s > 0)) % 16)]), .4), "img"))
        # charpente noire
        y = s * 440
        A = (((-128, y, 262), (-58, y, 706), 66, 62), ((190, y, 170), (6, y, 628), 54, 50), ((-104, y, 440), (92, y, 440), 40, 42))
        for i, (a, b, w, h) in enumerate(A):
            poutre(o, a, b, w, h, k + 50 + i, "poutre", (0, 1, 0), usure=1.6)
        for i, (a, b, w, h) in enumerate(A[:2]):
            a, b = np.array(a, float), np.array(b, float)
            for t in ((.12, .17), (.52, .56), (.88, .93)) if i == 0 else ((.06, .11), (.46, .51), (.90, .95)):
                bandage(o, a + (b - a) * t[0], a + (b - a) * t[1], w, h, k + 60 + i, "ferm" if t[0] < .8 else "laiton", (0, 1, 0), lo=True)
        for (x, z) in ((-100, 440), (82, 440)):              # chevilles
            o.append(mode(place(lathe([(.01, -40), (7, -40), (8.6, -36), (8.6, 36), (7, 40), (.01, 40)], 10, M["chene"], smooth=False), (x, y, z), (90, 0, 0)), "img"))
        # corne de bois noir et medaillon au bout de l'ensouple
        S = echine([(-64, y, 690), (-70, y + s * 14, 730), (-54, y + s * 52, 764), (-18, y + s * 90, 772), (14, y + s * 100, 748)], 60)
        R_ = np.interp(np.linspace(0, 1, 60), [0, .3, .75, 1], [33, 27, 15, 2])
        q = tube(S, R_, 22, M["poutre"])
        P = getV(q)
        setV(q, P + getN(q) * (np.sin(np.linalg.norm(P - S[0], axis=1) * .42) * 1.6 + fbm(P / 8, 3, k) * 1.8)[:, None])
        o.append(mode(net(q, 34), "img"))
        o.append(mode(boyau(S[[0, 10, 21, 32, 43, 53, 59]], R_[[0, 10, 21, 32, 43, 53, 59]] * 1.04, 7, "poutre"), "lo"))
        for j in (8, 22, 40):
            T = S[j + 1] - S[j - 1]
            q = lathe([(R_[j] * 1.02, -5), (R_[j] * 1.14, -4), (R_[j] * 1.14, 4), (R_[j] * 1.02, 5)], 26, M["laiton"], cap=False)
            o.append(mode(aligne(q, S[j], S[j] + T), "img"))
        medaillon(o, (-34, s * 505, 640), (0, s, 0), 72, k + 70, e=13)
    # Ensouple : rouleau de bois et toile enroulee
    L = []
    tourne(L, [(.01, -508), (38, -508), (40, -500), (40, -470), (34, -462), (34, 462), (40, 470), (40, 500), (38, 508), (.01, 508)], "poutre", 12, seed=2200, bosse=1.6, seg=40)
    a, z = np.meshgrid(np.linspace(0, TAU, 81)[:-1], np.linspace(-372, 372, 300), indexing="ij")
    r = 47 + 1.3 * np.sin(a * 3 + z * .012) + 1.0 * fbm(np.stack([np.cos(a) * 2, np.sin(a) * 2, z / 50], -1).reshape(-1, 3), 3, 2201).reshape(a.shape)
    q = nappe(np.stack([np.cos(a) * r, np.sin(a) * r, z], -1), "indigo", boucle=True, t=.4 + .25 * np.sin(z * .9))
    dehors(q, Z3)
    for i in range(16):
        q.data.materials.append(M["f%02d" % i])
    c = q.data.polygons
    zz = (z[:-1, :-1] + z[1:, 1:]) / 2
    aa = a[:-1, :-1]
    L.append(mode(q, "img"))
    L.append(mode(lathe([(34, -374), (48.6, -374), (48.6, 374), (34, 374)], 14, M["indigo"], smooth=False, cap=False), "lo"))
    for s in (-1, 1):
        for j in range(3):
            L.append(mode(tube([(math.cos(b) * (49 + j), math.sin(b) * (49 + j), s * (360 - j * 9)) for b in np.linspace(0, TAU, 41)], [2.2] * 41, 6, M["filo"]), "img"))
    for i in range(16):                                      # les seize couleurs, en bagues sur le rouleau
        y = (i - 7.5) * 46
        L.append(mode(teinte(tube([(math.cos(b) * 48.6, math.sin(b) * 48.6, y + 2.0 * math.sin(b * 3 + i)) for b in np.linspace(0, TAU, 41)], [3.6] * 41, 6, M["f%02d" % i]), .45), "img"))
    o += couche_(L, (-34, 0, 640), (0, 1, 0), (1, 0, 0))

    # Toile commencee : fond de nuit, dessins des seize fils
    def toile(u, v):
        y = (u - .5) * 742
        w = v * (.30 + .035 * np.sin(y * .031) + .02 * np.sin(y * .11 + 1))
        p = [pt(0, 0)[i] + (P1 - P0)[i] * w for i in range(3)]
        d = 3 + 5 * np.sin(v * math.pi) * np.sin(y * .018) + .9 * np.sin(y * 1.36) * (v > .02)
        return p[0] + .967 * d, y, p[2] + .256 * d

    def motif(u, v):
        y = (u - .5) * 16
        i = np.clip(np.floor(y + 8), 0, 15).astype(int)
        f = np.abs(np.mod(y, 1) - .5) * 2                    # 0 au milieu de la bande
        w = v * 4.2
        los = np.abs(np.mod(w, 1) - .5) * 2
        d = np.abs(f + los - 1) < .22
        coeur_ = (f + los) < .34
        fil_ = f < .10
        return np.where(d | coeur_ | fil_ | (np.abs(v - .93) < .035), i + 1, 0)
    q = drap(o, toile, ["indigo"] + ["f%02d" % i for i in range(16)], 620, 120, 18, 5, (1, 0, .4), lambda u, v: .35 + .3 * np.sin(u * 2200) * .5 + .2 * np.sin(v * 160), motif, dos=2.0)
    # Fils, poids
    for i in range(16):
        y = (i - 7.5) * 46
        d = 17 if i % 2 else -13
        m = "f%02d" % i
        U_ = np.array([.27, .40, .55, .70, .85, .985])
        D_ = np.array([4, d * .5, d, d * .9, d * .5, 0])
        K = np.array([pt(a, y, b) for a, b in zip(U_, D_)])
        S = echine(K, 60)
        q = tube(S, 4.6 + .7 * np.sin(np.linspace(0, 60, 60) + i), 9, M[m])
        set_col(q, "tint", np.r_[np.repeat(.5 + .35 * np.sin(np.linspace(0, 40, 60) + i), 10), .5, .5].astype(np.float32))
        o.append(mode(q, "img"))
        o.append(mode(boyau(K[[0, 2, 5]], (5.4, 5.4, 5.4), 4, m), "lo"))
        zp = 62 + 17 * (i % 2)
        c = np.array((P1[0] + 1, y, zp))
        R = 20 + g.uniform(-1.5, 1.5)
        L = []
        q = tore([np.stack([np.cos(t_ := np.arange(40) / 40 * TAU) * r, np.sin(t_) * r, 0 * t_ + z], 1) for r, z in ((6.4, -5), (R * .7, -9), (R, -6.5), (R + 1, 0), (R, 6.5), (R * .7, 9), (6.4, 5))], ("anc", "gress", "ancs")[i % 3], t=g.uniform(.3, .9))
        P = getV(q)
        setV(q, P + getN(q) * (fbm(P / 7 + i, 4, 2300 + i) * 2.0)[:, None])
        eclat(q, (R * math.cos(i), R * math.sin(i), 7), 8, 2320 + i)
        L.append(mode(net(q, 34), "img"))
        L.append(mode(tore([np.stack([np.cos(t_ := np.arange(9) / 9 * TAU) * r, np.sin(t_) * r, 0 * t_ + z], 1) for r, z in ((7, -8), (R + 1, -6), (R + 1, 6), (7, 8))], "anc", False), "lo"))
        L.append(mode(teinte(tube([(math.cos(b) * (R + 6) / 2 + (R + 6) / 2, 0, math.sin(b) * 11) for b in np.linspace(0, TAU, 25)], [2.4] * 25, 6, M[m]), .6), "img"))
        o += couche_(L, c, (1, 0, .1), (0, 0, 1))
    # Barres de lisses
    for j, (u, w, h, dz) in enumerate(((.55, 24, 26, 24), (.74, 18, 20, -22))):
        a, b = pt(u, -452, dz), pt(u, 452, dz)
        poutre(o, a, b, w, h, 2350 + j, "poutre", (1, 0, 0), usure=1.4)
        for i in range(16):
            y = (i - 7.5) * 46
            c = pt(u, y, dz)
            q = lathe([(w * .62, -4), (w * .72, -3), (w * .72, 3), (w * .62, 4)], 18, M["laiton"], cap=False)
            o.append(mode(aligne(q, c, c + (0, 1, 0)), "img"))
            if j == 0:
                o.append(mode(teinte(tube(echine([c, pt(u, y, 17 if i % 2 else -13)], 4) if False else [c, pt(u - .01, y, 17 if i % 2 else -13)], [1.8, 1.8], 5, M["f%02d" % i]), .7), "img"))
        for s in (-1, 1):
            bandage(o, pt(u, s * 420, dz), pt(u, s * 446, dz), w, h, 2360 + j, "ferm", (1, 0, 0), lo=True)
    # Navette : une barque de bois noir, bouts de laiton, bobine d'or
    L = []
    zz = np.linspace(-1, 1, 60)
    prof = np.clip(1 - np.abs(zz) ** 2.2, 0, 1) ** .7
    q = lathe([(max(.02, r * 25), z * 104) for r, z in zip(prof, zz)], 30, M["chene"], cap=False)
    P = getV(q)
    P[:, 0] *= .72
    P[:, 0] = np.where((P[:, 0] > 7) & (np.abs(P[:, 1]) < 13) & (np.abs(P[:, 2]) < 52), 3, P[:, 0])
    setV(q, P + getN(q) * (fbm(P * (.2, .2, .04), 3, 2370) * 1.2)[:, None])
    zone(q, lambda c: np.abs(c[:, 2]) > 80, "laiton")
    L.append(mode(net(q, 36), "img"))
    z6 = np.array([-1, -.8, -.45, 0, .45, .8, 1])
    q = lathe([(max(.02, r * 26), z * 105) for r, z in zip(np.clip(1 - np.abs(z6) ** 2.2, 0, 1) ** .7, z6)], 8, M["chene"], smooth=False, cap=False)
    setV(q, getV(q) * (.74, 1, 1))
    L.append(mode(q, "lo"))
    q = lathe([(6, -46), (9.5, -40), (11, 0), (9.5, 40), (6, 46)], 24, M["filo"], cap=False)
    P = getV(q)
    set_col(q, "tint", (.5 + .4 * np.sin(P[:, 2] * 2.0)).astype(np.float32))
    L.append(mode(place(q, (6, 0, 0)), "img"))
    c = pt(.375, 96, 30)
    o += couche_(L, c, (0, 1, .10), (.967, 0, .256))
    K = [c + (4, -40, -2), c + (6, -130, 14), pt(.33, -190, 22), pt(.335, -300, 16), pt(.31, -372, 8), pt(.36, -410, 26)]
    fil(o, K, 3.0, "filo", 4, 1.2)
    # Fosse des poids : deux bordures basses, cailloux
    for i in range(6):
        y0 = -322 + i * 107.3
        pierre_(o, 196, 232, y0, y0 + 107.3, -22, 26, 2400 + i, ("gres", "gress")[i % 2], 5, 1.8, 1.3, 13, 14 if i % 2 else 0)
        pierre_(o, 70, 104, y0, y0 + 107.3, -22, 22, 2410 + i, ("gress", "gres")[i % 2], 5, 1.8, 1.3, 13)
    o.append(bx(100, 200, -322, 322, -20, 6, "gress", "b"))
    q = nappe(np.stack([*np.meshgrid(np.linspace(100, 200, 20), np.linspace(-322, 322, 90), indexing="ij"), np.full((20, 90), 6.0) + 2.5 * fbm(np.stack([*np.meshgrid(np.arange(20) * .5, np.arange(90) * .5, indexing="ij"), np.zeros((20, 90))], -1).reshape(-1, 3), 3, 2420).reshape(20, 90)], -1), "gress")
    if getN(q)[:, 2].mean() < 0:
        q.data.flip_normals()
    o.append(mode(q, "img"))
    # Entretoise arriere et grand chas d'aiguille au milieu du faite
    poutre(o, (-112, -418, 356), (-112, 418, 356), 34, 38, 2430, "poutre", (1, 0, 0), usure=1.5)
    poutre(o, (-82, -418, 560), (-82, 418, 560), 30, 32, 2431, "poutre", (1, 0, 0), usure=1.5)
    b = np.linspace(0, TAU, 61)
    q = latte(np.stack([-34 + 0 * b, np.cos(b) * 40 * (1 - .25 * np.sin(b)), 716 + np.sin(b) * 58], 1), 22, 13, 2440, "laiton", (1, 0, 0), usure=.5)
    o.append(mode(q, "img"))
    t_ = np.arange(16) / 16 * TAU
    o.append(mode(tore([np.stack([-34 + x + 0 * t_, np.cos(t_) * (40 + e) * (1 - .25 * np.sin(t_)), 716 + np.sin(t_) * (58 + e)], 1) for e, x in ((-6.6, 0), (0, 11.5), (6.6, 0), (0, -11.5))], "laiton", False), "lo"))
    o.append(mode(teinte(tube(np.stack([-34 + 0 * b, np.cos(b) * 32.6 * (1 - .25 * np.sin(b)), 716 + np.sin(b) * 50.4], 1), [2.4] * 61, 7, M["filo"]), .6), "img"))
    rendre(o, "Metier", (520, 1100, 780), 13500, 2048, dist=1720, cible=(0, 0, 330), touche=5, saillie=6, cache=False, az=-32, el=24)


# ================================================================== 11. Porte et herse
def porte_():
    """Porte de la lice : deux pylones de gres a bandes d'email, linteau a clef, poutre noire et cornes. On passe selon X. 160 x 520 x 460."""
    debut()
    g = rng(2500)
    o = []
    for s in (-1, 1):
        Y = lambda a, b: (min(s * a, s * b), max(s * a, s * b))
        k = 2510 + 60 * (s > 0)
        for i, (x0, x1) in enumerate(((-80, 2), (2, 80))):
            pierre_(o, x0, x1, *Y(186, 260), -22, 56, k + i, ("gress", "gres")[(i + (s > 0)) % 2], 6, 1.8, 1.4, 15, 18)
        pierre_(o, -68, 68, *Y(191, 252), 56, 132, k + 4, "gres", 5, 1.7, 1.4, 17, 18)
        for i, (x0, x1) in enumerate(((-66, -8), (-8, 66))):
            pierre_(o, x0, x1, *Y(192, 250), 132, 212, k + 6 + i, ("gres", "gress")[(i + (s > 0)) % 2], 5, 1.7, 1.4, 14, 16)
        pierre_(o, -66, 66, *Y(191, 252), 212, 276, k + 9, "gres", 5, 1.7, 1.4, 17, 16)
        pierre_(o, -74, 74, *Y(186, 257), 276, 326, k + 10, "gress", 6, 1.7, 1.2, 16, 16)
        for x, n in ((66.6, 1), (-66.6, -1)):
            tesselles(o, (x + n * 1.0, *Y(194, 250)[:1], 226), (x + n * 1.0, *Y(194, 250)[1:], 226), 32, k + 14 + n, (n, 0, 0), rangs=4, w=9)
        tesselles(o, (-62, s * 252.4, 226), (62, s * 252.4, 226), 32, k + 18, (0, s, 0), rangs=4, w=9)
        for (a, b, w, h) in (((-14, s * 187, 6), (-14, s * 187, 320), 12, 10), ((14, s * 187, 6), (14, s * 187, 320), 12, 10)):       # glissieres de la herse
            poutre(o, a, b, w, h, k + 20 + int(a[0]), "ferm", (1, 0, 0), usure=.8)
        for n in (-1, 1):                                    # anneau et lanterne sur les faces
            L = []
            fil(L, [(66, 0, 196), (80, 0, 204), (92, 0, 200), (94, 0, 190)], 3.0, "ferm", 5, .7)
            L += mode(KC.lanterne((93, 0, 190), k + 30, 1.05, "ambre"), "img")
            L.append(mode(place(lathe([(3, 1), (15, -9.6), (15, -13), (10.4, -14), (10.4, -34), (14, -36), (13, -40), (.01, -40)], 6, M["cuivre"], smooth=False, cap=False), (93, 0, 190)), "lo"))
            if n < 0:
                pose(L, Z3, (0, 0, 180))
            pose(L, (-n * 21, s * 221, -6))
            o += L
    # Linteau : claveaux en coin, clef pendante
    Yk = [-258, -156, -56, 56, 156, 258]
    for i in range(5):
        y0, y1 = Yk[i], Yk[i + 1]
        z0 = 326 if i in (0, 4) else (330 if i != 2 else 316)
        q = pierre_(o, -70 - 4 * (i == 2), 70 + 4 * (i == 2), y0, y1, z0, 398 + 4 * (i == 2), 2650 + i, ("gres", "gress", "gres", "gress", "gres")[i], 5, 1.7, 1.4, 17, 18 if i in (1, 3) else 0)
    for n in (-1, 1):
        for a, b in ((-252, -62), (62, 252)):
            tesselles(o, (n * 70.8, a, 350), (n * 70.8, b, 350), 28, 2660 + n + int(a), (n, 0, 0), w=10)
        medaillon(o, (n * 73, 0, 360), (n, 0, 0), 38, 2670 + n, e=8)
    # Poutre noire et couverte
    for x in (-46, 0, 46):
        poutre(o, (x, -256, 411), (x, 256, 411), 42, 26, 2680 + x, "poutre", (1, 0, 0), usure=1.5)
        for y in (-190, 190):
            bandage(o, (x, y - 9, 411), (x, y + 9, 411), 42, 26, 2690 + x, "ferm", (1, 0, 0))
    for i in range(7):                                       # abouts de solives qui debordent sur les faces
        y = -222 + i * 74
        poutre(o, (-79, y, 431), (79, y, 431), 24, 18, 2700 + i, "poutre", (0, 1, 0), usure=1.4)
    for s in (-1, 1):
        S = echine([(0, s * 200, 432), (0, s * 206, 446), (0, s * 226, 456), (0, s * 250, 452)], 26)
        for x in (-34, 34):
            R_ = np.linspace(13, 1, 26)
            q = tube(S + (x, 0, 0), R_, 12, M["os"])
            P = getV(q)
            setV(q, P + getN(q) * (np.sin(np.linalg.norm(P - S[0], axis=1) * .9) * .6)[:, None])
            o += [mode(q, "img"), mode(boyau((S + (x, 0, 0))[[0, 9, 18, 25]], R_[[0, 9, 18, 25]] * 1.05, 5, "os"), "lo")]
    for i in range(5):                                       # griffures d'armes
        y, z = g.uniform(196, 246) * g.choice((-1, 1)), g.uniform(80, 190)
        o.append(mode(tube([(66.8, y - 9, z + 14), (67.4, y, z), (66.8, y + 7, z - 15)], [.3, 1.6, .3], 4, M["void"]), "img"))
    rendre(o, "Porte", (160, 520, 460), 5200, 1024, dist=920, cible=(0, 0, 205), touche=3.6, saillie=4.4, cache=False, az=-30, el=22)


def herse():
    """Herse de fils rouges tendus entre deux barres de fer, quatre fils en travers. Elle se leve. 40 x 380 x 330."""
    debut()
    g = rng(2800)
    o = []
    poutre(o, (0, -188, 314), (0, 188, 314), 26, 28, 2801, "poutre", (1, 0, 0), usure=1.4)
    poutre(o, (0, -188, 12), (0, 188, 12), 24, 20, 2802, "ferm", (1, 0, 0), usure=1.2)
    for y in (-150, -50, 50, 150):
        bandage(o, (0, y - 9, 314), (0, y + 9, 314), 26, 28, 2803 + y, "ferm", (1, 0, 0), lo=True)
    for s in (-1, 1):                                        # galets dans les glissieres
        for z in (314, 12):
            tourne(o, [(.01, 0), (15, 0), (19.4, 4), (19.4, 9), (13, 12), (.01, 12)], "laiton", 9, (0, s * 178, z), (90 if s < 0 else -90, 0, 0), seed=2810 + z, seg=26)
    for i in range(13):                                      # chaine : fils verticaux
        y = -168 + i * 28
        x = 5.5 if i % 2 else -5.5
        S = echine([(0, y, 300), (x, y + g.normal() * .8, 210), (x, y + g.normal() * .8, 110), (0, y, 22)], 60)
        r = 2.9 + .5 * np.sin(np.linspace(0, 70, 60) + i)
        q = tube(S, r, 8, M["rougv"])
        set_col(q, "tint", np.r_[np.repeat(.45 + .4 * np.sin(np.linspace(0, 50, 60) + i), 9), .5, .5].astype(np.float32))
        o += [mode(q, "img"), mode(boyau(S[[0, 30, 59]], (3.5, 3.5, 3.5), 4, "rougv"), "lo")]
        for z, d in ((299, 1), (23, -1)):                    # crochets
            o.append(mode(tube([(0, y, z + 6 * d), (3.4, y, z), (0, y, z - 6 * d), (-3.4, y, z)], [1.8] * 4, 6, M["ferm"]), "img"))
            o.append(mode(place(lathe([(4.4, -5), (5, 0), (4.4, 5)], 10, M["laiton"], cap=False), (0, y, z)), "img"))
    for j, z in enumerate((78, 140, 202, 262)):              # trame : passe devant, passe derriere
        Y = np.linspace(-176, 176, 105)
        S = np.stack([6.6 * np.cos((Y + 168) / 28 * math.pi) * (1 if j % 2 else -1), Y, z + 2.4 * np.sin(Y * .03 + j) + g.normal() * 1.5], 1)
        q = tube(S, 2.7, 8, M["rougv"]) if False else tube(S, [2.7] * 105, 8, M["rougv"])
        o += [mode(teinte(q, .65), "img"), mode(boyau(S[[0, 26, 52, 78, 104]] * (0, 1, 1), [3.6] * 5, 4, "rougv"), "lo")]
        for i in range(13):                                  # noeuds
            y = -168 + i * 28
            k = int(np.argmin(np.abs(Y - y)))
            o.append(mode(teinte(place(ico(2, M["rougv"]), tuple(S[k] * (0, 1, 1)), s=(7.4, 5.0, 4.6)), .85), "img"))
            if i % 2 == j % 2:
                o.append(mode(place(ico(1, M["rougv"]), tuple(S[k] * (0, 1, 1)), s=(7.6, 5.2, 4.8)), "lo"))
    for i in range(6):                                       # gros clous forges de la barre basse, sur les deux faces
        for s in (-1, 1):
            o.append(mode(place(lathe([(6.4, -1), (6.4, .8), (4.6, 2.2), (.01, 2.7)], 7, M["laiton"], smooth=False, cap=False), (12.2 * s, -150 + i * 60, 12), (0, 90 * s, 0)), "img"))
    rendre(o, "Herse", (40, 380, 330), 1500, 1024, sol=None, dist=690, cible=(0, 0, 150), touche=2.4, saillie=3.0, cache=False, az=-30, el=22)


# ================================================================== 12. Tribune et public
def tribune():
    """Gradins de gres et de bois, trois rangs tournes vers +X, mur et palissade au dos. Bouts francs : se repete tous les 600. 300 x 600 x 260."""
    debut()
    g = rng(2900)
    o = []

    def rangee_(x0, x1, z0, z1, n, seed, mats_=("gres", "gress", "gres")):
        c = np.linspace(-300, 300, n + 1)
        c[1:-1] += g.normal(0, 7, n - 1)
        for i in range(n):
            q = bloc(x1 - x0 - .6, c[i + 1] - c[i] - 1.2, z1 - z0 - .4, seed + i, mats_[(i * 2 + seed) % len(mats_)], 13, 4, 1.6, 1.3)
            if g.random() < .35:
                eclat(q, ((x1 - x0) / 2, (c[i + 1] - c[i]) / 2 * g.choice((-1, 1)), z1 - z0), g.uniform(9, 17), seed + 50 + i)
            o.append(mode(place(net(q, 30), ((x0 + x1) / 2, (c[i] + c[i + 1]) / 2, z0)), "img"))
            for k in (0, 1):                                 # tranche nette aux deux bouts du module
                pass
    B = [(126, 150, -22, 62), (28, 128, -22, 3), (28, 100, 0, 47), (-44, 28, 0, 95), (-116, -44, 0, 143), (-150, -114, -22, 196)]
    rangee_(124, 150, -22, 30, 6, 2910)
    rangee_(126, 149, 30, 62, 7, 2920, ("gress", "gres"))
    rangee_(98, 128, -22, 3, 7, 2930)
    for k, (x0, x1, zt) in enumerate(((28, 100, 47), (-44, 28, 95), (-116, -44, 143))):
        rangee_(x0, x1 - .5, zt - 48, zt - 4, 6 - k % 2, 2940 + k * 12)
        n = 4
        for j in range(n):                                   # assise : planches
            w = 72 / n
            c = np.r_[-300, np.sort(g.uniform(-160, 160, 1)), 300]
            for i in range(2):
                q = madrier((x0 + w * (j + .5), c[i] + .6, zt), (x0 + w * (j + .5), c[i + 1] - .6, zt), w - 1.4, 8, 2980 + k * 20 + j * 3 + i, ("wood", "chene", "wood", "poutre")[(i + j + k) % 4], (1, 0, 0), usure=1.3, t=g.uniform(.2, .85))
                o.append(mode(q, "img"))
                rivets(rv := [], [(x0 + w * (j + .5), c[i] + 8, zt + 4.2), (x0 + w * (j + .5), c[i + 1] - 8, zt + 4.2)], (0, 0, 1), 1.5, "ferm")
                o += mode(rv, "img")
        o.append(mode(madrier((x1 + 1.4, -300, zt - 3), (x1 + 1.4, 300, zt - 3), 11, 4, 2990 + k, "poutre", (0, 0, 1), usure=1.4), "img"))
        o.append(bx(x0, x1 + 2.6, -300, 300, zt - 9, zt + 4, "wood", "b" if k else ""))
        o.append(bx(x0, x1, -300, 300, -20, zt - 8, "gres", "bt" if k else "b"))
    o.append(bxc(125, 150, -300, 300, -20, 62, 3, "y", (1, 1), "gres", False))
    o.append(bx(98, 126, -300, 300, -20, 3, "gres", "b"))
    tesselles(o, (150.2, -299, 34), (150.2, 299, 34), 22, 3000, (1, 0, 0), w=12, casse=.10, ep=2.4)
    q = madrier((137, -300, 65), (137, 300, 65), 30, 7, 3001, "poutre", (1, 0, 0), usure=1.6)       # main courante
    o += [mode(q, "img"), bx(122, 152, -300, 300, 61.5, 68.5, "poutre", "")]
    # Mur du fond, palissade, poteaux et toiles tendues
    rangee_(-150, -115, -22, 60, 5, 3010)
    rangee_(-150, -115, 60, 130, 6, 3020, ("gress", "gres"))
    rangee_(-150, -114, 130, 192, 5, 3030)
    o.append(bxc(-150, -115, -300, 300, -20, 192, 3, "y", (1, 1), "gres", False))
    for i in range(20):
        y = -285 + i * 30
        h = 238 + g.uniform(-9, 9)
        o.append(mode(madrier((-134, y, 188), (-134, y + g.normal() * .8, h), 27.5, 7, 3040 + i, ("poutre", "wood", "poutre")[i % 3], (0, 1, 0), usure=1.5, t=g.uniform(.2, .8)), "img"))
        o.append(bx(-137.8, -130.2, y - 14, y + 14, 190, h, "poutre", "b"))
    for z in (204, 226):
        o.append(mode(madrier((-128, -300, z), (-128, 300, z), 8, 5, 3065 + z, "chene", (0, 0, 1), usure=1.0), "img"))
    for y in (-200, 0, 200):                                 # poteaux coiffes de laiton
        poutre(o, (-133, y, 180), (-133, y, 250), 20, 20, 3070 + y, "poutre", (1, 0, 0), usure=1.4)
        tourne(o, [(15, 246), (15, 251), (9, 253), (8, 256), (4, 260), (.01, 260)], "laiton", 8, (-133, y, 0), seed=3075 + y, seg=24)
        o.append(mode(place(taille(23, 23, 8, 3080 + y, M["ferm"], 8, 1.2, .3, .2), (-133, y, 212)), "img"))
    for j in range(3):                                       # festons d'etoffe entre les poteaux
        for a, b in (((-300, -211), (-189, -11), (11, 189), (211, 300))[j],) if j < 3 else ():
            pass
    F = [(-300, -210, .5, 1.0), (-190, -10, 0, 1.0), (10, 190, 0, 1.0), (210, 300, 0, .5)]
    for i, (a, b, u0, u1) in enumerate(F):
        def f(u, v, a=a, b=b, u0=u0, u1=u1):
            w = u0 + (u1 - u0) * u
            c = 34 * 4 * w * (1 - w)
            z = 240 - c * (.35 + .0 * v) - v * (15 + 16 * 4 * w * (1 - w))
            return -121 + 5 * v * np.sin(w * math.pi) + 1.6 * np.sin(v * 9 + w * 4) * np.sin(w * math.pi), a + (b - a) * u, z
        drap(o, f, ("pourp", "orv"), 70, 34, 5 if i in (1, 2) else 3, 3, (1, 0, .3), lambda u, v: .35 + .4 * np.sin(v * 11 + u * 5), lambda u, v: ((v > .86) & (v < .95)).astype(int), dos=1.0)
    for k in range(5):                                       # marches usees : escalier entre les rangs
        pass
    rendre(o, "Tribune", (300, 600, 260), 3600, 1024, dist=960, cible=(0, 0, 95), touche=3.4, saillie=4.2, cache=False, az=-32, el=30)


def public(v):
    """Spectateur encapuchonne assis (siege a 45, pieds a 0), face vers +X. 0 : tasse sur ses genoux. 1 : fanion leve. 2 : lanterne. 3 : large, chapeau de paille."""
    debut()
    g = rng(3100 + v)
    o = []
    rob = ("brun", "brun", "indigo", "olive")[v]
    sec = ("olive", "pourp", "brun", "indigo")[v]
    pen = (10, 0, 4, -3)[v]                                  # buste penche
    hs = (0, -14, -3, -4)[v]
    lar = (15, 14, 14.5, 18.5)[v]
    V_ = Vol((-34, -35, -1.5), (36, 35, 138), .85)
    ht = 108 + hs
    V_.add(limb([(-9, 0, 50), (-8 + pen * .3, 0, 74), (-3 + pen, 0, ht - 14)], [18.5, 17 + (v == 3) * 3, 14.5 + (v == 3) * 2]))
    V_.add(limb([(-3 + pen, -lar, ht - 13), (-1 + pen, 0, ht - 8), (-3 + pen, lar, ht - 13)], [8.5, 10, 8.5]), 4)
    for s in (-1, 1):
        V_.add(limb([(-6, s * 9, 52), (19, s * (10 + 3 * (v == 3)), 50), (23, s * (11 + 3 * (v == 3)), 24), (22, s * 11, 6)], [12, 11, 9.5, 9.5]), 4)
        V_.add(limb([(20, s * 12, 4), (33, s * 14, 3.4)], [5.4, 4.2]), 1.5)
    V_.add(limb([(-4, 0, 50), (19, 0, 49), (22, 0, 26), (20, 0, 7)], [15, 14, 13, 17]), 5)      # la robe tombe entre les genoux
    # bras
    M0 = {0: ((24 + 2, 8, 62), (25, -9, 60)), 1: ((20, 18, 60), (8, -23, 124)), 2: ((20, 14, 58), (27, -12, 64)), 3: ((16, -10, 74), (17, 9, 70))}[v]
    for s, m in ((1, M0[0]), (-1, M0[1])):
        e = np.array((-4 + pen, s * lar, ht - 14.0))
        m = np.array(m, float)
        c = (e + m) / 2 + (np.array((-3, s * 9, -8.0)) if not (v == 1 and s < 0) else np.array((2, -7, -10.0)))
        V_.add(limb([tuple(e), tuple(c), tuple(m)], [7.6, 6.8, 6.4]), 3)
    # pelerine
    V_.add(ell((-4 + pen * .9, 0, ht - 17), (17.5, lar + 8.5, 15)), 5)
    # capuche et vide du visage
    hc = np.array((3 + pen * 1.25, 0, ht + 9.0))
    V_.add(ell(tuple(hc), (12.6, 11.4, 14)), 3)
    if v != 3:
        V_.add(limb([tuple(hc + (-4, 0, 9)), tuple(hc + (-13, 0, 11)), tuple(hc + (-19, 0, 5))], [7.5, 5, 1.8]), 4)
    V_.sub(ell(tuple(hc + (9.5, 0, -1.5)), (8.4, 7.6, 10)), 1.2)
    q = V_.mesh(V_.D, M[rob], 42000)
    P = getV(q)
    crete = lambda x: 1 - np.abs(np.sin(x))                  # pli de drap : arete vive, creux rond
    a = np.arctan2(P[:, 1], P[:, 0] + 4)
    jupe = sstep(60, 46, P[:, 2]) * sstep(-2, 10, P[:, 0])
    ph = np.where(jupe > .5, P[:, 1] * .23 + .5 * np.sin(P[:, 2] * .07 + v), a * 4 + .6 * np.sin(P[:, 2] * .06 + v))
    c = crete(ph + .12 * fbm(P / 22, 2, 3109 + v)) ** .85
    cap_ = sstep(ht - 6, ht + 1, P[:, 2])                    # capuche : plis qui partent du visage vers la pointe
    c = c * (1 - cap_) + cap_ * crete(np.arctan2(P[:, 2] - hc[2], P[:, 1]) * 3 + P[:, 0] * .05) ** .85
    f = np.abs(fbm(P / 13, 3, 3110 + v))
    froi = np.exp(-(f / .045) ** 2)                          # froissures cassees
    pied = sstep(26, 2, P[:, 2] + 6 * fbm(P / 8, 2, 3112))   # ourlet crotte
    P = P + getN(q) * ((c - .42) * (3.0 - 1.4 * cap_) - .35 * froi)[:, None]
    t = np.interp(P[:, 2], [ht - 35, ht - 14, ht - 4, ht + 1], [1, .55, .25, 0])       # sous le mantelet, la robe rentre
    cx, rx, ry = -3 + pen * (1.05 - .25 * t), np.interp(t, [0, .25, .55, 1], [11, 14, 19.5, 21.5]), np.interp(t, [0, .25, .55, 1], [10, lar + 3, lar + 9.5, lar + 10.5])
    ro = np.hypot((P[:, 0] - cx) / rx, P[:, 1] / ry)
    dans = (P[:, 2] < ht - 1) & (ro > .84) & ~((v == 1) & (P[:, 1] < -16))
    kk = np.where(dans, .84 / np.maximum(ro, .01), 1)
    kk = 1 + (kk - 1) * sstep(ht - 50, ht - 31, P[:, 2])      # en douceur sous le bord, sinon la manche fait une tablette
    P[:, 0], P[:, 1] = cx + (P[:, 0] - cx) * kk, P[:, 1] * kk
    setV(q, P)
    set_col(q, "tint", np.clip(.02 + .74 * c - .25 * froi - .45 * pied + .16 * fbm(P / 9, 2, 3111), 0, 1).astype(np.float32))
    zone(q, lambda c: c[:, 2] > ht - 7, sec)
    zone(q, lambda c: (c[:, 2] < 9) & (c[:, 0] > 26), "cuir")
    zone(q, lambda c: np.sum(((c - hc - np.array((9.5, 0, -1.5))) / np.array((8.9, 8.1, 10.5))) ** 2, 1) < 1, "void")
    o.append(mode(net(q, 34), "peau"))
    # mantelet : sa propre etoffe, plis creux, bord dechire et galon passe
    def mantelet(a, t, plis):
        """Points du mantelet ; plis=0 : la forme moyenne, pour le leger."""
        dech = 4.5 * np.abs(np.mod(a / TAU * 11 + .25 * np.sin(a * 3 + v), 1) - .5) * 2 + 3.4 * fbm(np.stack([np.cos(a) * 3, np.sin(a) * 3, 0 * a + v], -1).reshape(-1, 3), 3, 3115).reshape(a.shape)
        pl = crete(a * 5 + .5 * np.sin(a * 2 + v) + .4 * t) ** .85
        ex = (pl - .4) * 4.4 * sstep(.15, .8, t) * plis + (1 - plis) * .9
        rx, ry = np.interp(t, [0, .25, .55, 1], [11, 14, 19.5, 21.5]) + ex, np.interp(t, [0, .25, .55, 1], [10, lar + 3, lar + 9.5, lar + 10.5]) + ex
        zc = np.interp(t, [0, .25, .55, 1], [ht + 1, ht - 4, ht - 14, ht - 35]) + dech * sstep(.75, 1, t) + (1 - plis) * .8 * (t > .9)
        cx = -3 + pen * (1.05 - .25 * t)
        return np.stack([cx + np.cos(a) * rx, np.sin(a) * ry, zc], -1), pl
    a, t = np.meshgrid(np.linspace(0, TAU, 181)[:-1], np.linspace(0, 1, 56), indexing="xy")
    X, pl = mantelet(a, t, 1)
    q = nappe(X, sec, boucle=True, t=np.clip(.04 + .80 * pl + .12 * np.sin(a * 60) * np.sin(t * 90), 0, 1))
    mil = (-3 + pen * .92, 0, ht - 20)
    dehors(q, mil)
    q.data.materials.append(M["ocre"])
    q.data.polygons.foreach_set("material_index", ((t > .86) & (t < .915))[:-1].reshape(-1).astype(np.int32))
    o.append(mode(q, "img"))
    aa = np.linspace(0, TAU, 4001)                           # leger : un sommet par pointe et par creux de l'ourlet
    ph = aa / TAU * 11 + .25 * np.sin(aa * 3 + v)
    a_ = np.interp(np.ceil(ph[0] * 2) / 2 + np.arange(22) / 2, ph, aa)
    a, t = np.meshgrid(a_, np.array((.06, .40, .74, 1.0)), indexing="xy")
    q = nappe(mantelet(a, t, 0)[0], sec, boucle=True)
    dehors(q, mil)
    o.append(mode(q, "lo"))
    b = np.linspace(0, TAU, 45)                              # bourrelet de la capuche autour du vide
    y, z = np.cos(b) * 8.1, -1.5 + np.sin(b) * 10.3
    x = 12.6 * np.sqrt(np.clip(1 - (y / 11.4) ** 2 - (z / 14.6) ** 2, .02, 1)) - .7
    o.append(mode(teinte(tube(np.stack([hc[0] + x, y, hc[2] + z], 1), 1.25 + .4 * np.sin(b * 5 + v), 8, M[sec]), .6), "img"))
    for s in (-1, 1):                                        # deux yeux pales au fond
        o.append(mode(place(ico(1, M["ambre"]), tuple(hc + (3.4, s * 3.3, -.5)), s=(.9, 1.25, .6)), "img"))
    if v == 0:
        b = np.linspace(-1.9, 1.9, 24)                       # mains jointes, echarpe
        o.append(mode(place(caillou(11, 14, 9, 3120, "cuir", 9, 2), (28, 0, 62)), "peau"))
    if v == 1:                                               # fanion
        poutre(o, (13, -26, 88), (3, -22, 134.4), 2.6, 2.6, 3121, "chene", (1, 0, 0))
        o.append(mode(place(caillou(9, 9, 10, 3122, "cuir", 9, 2), (9, -24, 119)), "peau"))
        top, bas = np.array((3.4, -22, 133)), np.array((7.4, -24, 113))
        drap(o, lambda u, w: ((top[0] * (1 - w) + bas[0] * w) - 25 * u - 1.0 * np.sin(u * 7), top[1] * (1 - w) + bas[1] * w + 3.4 * np.sin(u * 6 + w) * u, (top[2] * (1 - w) + bas[2] * w) * (1 - .42 * u) + .42 * u * 122 - 3 * u), ("pourp", "orv"), 30, 26, 4, 2, (0, -1, .1), lambda u, w: .4 + .4 * np.sin(u * 8), lambda u, w: ((np.abs(w - .5) < .10) | (np.hypot((u - .3) * 1.2, w - .5) < .22) & (np.hypot((u - .3) * 1.2, w - .5) > .13)).astype(int), dos=.8)
    if v == 2:                                               # lanterne tenue sur le genou
        o += mode(KC.lanterne((31, -12, 64), 3123, .72, "ambre"), "img")
        o.append(mode(place(lathe([(2, .6), (10, -6.6), (10, -9), (7.4, -9.6), (7.4, -23), (9.6, -24.6), (9.2, -27.4), (.01, -27.4)], 6, M["cuivre"], smooth=False, cap=False), (31, -12, 64)), "lo"))
        o.append(mode(place(caillou(8, 8, 8, 3124, "cuir", 9, 2), (30, -12, 65)), "peau"))
    if v == 3:                                               # grand chapeau conique de jonc noirci, bord effrange
        r, a = np.meshgrid(np.linspace(.004, 1, 60), np.linspace(0, TAU, 145)[:-1], indexing="ij")
        rr = 27.5 * r * (1 - .06 * np.abs(np.sin(a * 9.5 + 1)) * (r > .9) - .05 * np.clip(np.sin(a * 2 + 1), 0, 1))
        z = 15 - 21 * (rr / 27.5) ** .82 + .55 * np.abs(np.sin(rr * 1.45)) + .5 * np.abs(np.sin(a * 16)) + 1.3 * np.sin(a * 2 + .6) * (rr / 27) ** 2
        q = nappe(np.stack([np.cos(a) * rr, np.sin(a) * rr, z], -1), "paille", boucle=True, t=np.clip(.30 * np.abs(np.sin(rr * 1.45)) + .22 * np.abs(np.sin(a * 16)) - .10, 0, 1))
        if getN(q)[:, 2].mean() < 0:
            q.data.flip_normals()
        L = [mode(q, "img"), mode(lathe([(8, -4), (25.4, -5.4), (15, 3.2), (.01, 15.2)], 13, M["paille"], smooth=False, cap=False), "lo")]
        for i in range(9):                                   # brins casses
            b = i * TAU / 9 + g.normal() * .2
            L.append(mode(tube([(math.cos(b) * 24, math.sin(b) * 24, -3), (math.cos(b + .05) * 28, math.sin(b + .05) * 28, -6.5)], [.6, .2], 4, M["paille"]), "img"))
        o += pose(L, tuple(hc + (-1.5, 0, 6.5)), (0, 9, 0))
    rendre(o, "Public%d" % v, (60, 60, 135), 640, 512, sol=None, dist=300, cible=(0, 0, 62), touche=1.6, maille=1.5, saillie=3.8, cache=False, az=-38, el=22)

# ================================================================== 13. Echoppes, forge, coffre
def bobine_l(o, loc, r=Z3, R=9.0, L=24.0, seed=1, mat="filo", bois="chene"):
    """Bobine de marchand, posee debout sur z = 0, avec son leger."""
    A = mode(KA.bobine(R, L, seed, bois, mat, .80, 2.6, None, False, 26), "img")
    e = L * .10
    A.append(mode(lathe([(.01, 0), (R, 0), (R, e), (R * .78, e * 1.1), (R * .78, L - e * 1.1), (R, L - e), (R, L), (.01, L)], 8, M[bois], smooth=False, cap=False), "lo"))
    o += pose(A, loc, r)


def etoffe_roulee(o, a, b, R, seed, mat, bord="orv"):
    """Rouleau d'etoffe : spirale aux bouts, pan qui pend."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    L = float(np.linalg.norm(b - a))
    q = np.linspace(0, TAU, 49)[:-1]
    A = []
    z = np.linspace(0, L, 40)
    X = np.stack([np.stack([np.cos(q) * R * (1 + .02 * math.sin(w * .5 + seed)), np.sin(q) * R * (1 + .02 * math.cos(w * .4)), 0 * q + w], 1) for w in z])
    A.append(mode(dehors(nappe(X, mat, t=np.broadcast_to(.45 + .3 * np.sin(q * 6)[None], X.shape[:2])), (0, 0, L / 2)), "img"))
    # raccord de la boucle
    A.append(mode(dehors(nappe(X[:, [-1, 0]], mat, t=.4), (0, 0, L / 2)), "img"))
    for w, s in ((0, -1), (L, 1)):
        k = np.linspace(0, 4 * TAU, 90)
        A.append(mode(lathe([(R * .99, w), (.01, w + s * .3)], 28, M[mat], cap=False), "img"))
        A.append(mode(teinte(tube(np.stack([np.cos(k) * R * (.10 + .86 * k / k[-1]), np.sin(k) * R * (.10 + .86 * k / k[-1]), 0 * k + w + s * .3], 1), [R * .045] * 90, 4, M[mat]), .9), "img"))
        A.append(mode(tube([(math.cos(v) * R * 1.01, math.sin(v) * R * 1.01, w - s * 2.2) for v in np.linspace(0, TAU, 30)], [.8] * 30, 5, M[bord]), "img"))
    A.append(mode(lathe([(.01, 0), (R, 0), (R, L), (.01, L)], 8, M[mat], smooth=False, cap=False), "lo"))
    o += [aligne(k, a, b, (0, 0, 1)) for k in A]


def flacon(o, loc, h, seed, mat="sang", genre=0):
    L = mode(KA.fiole(h, seed, mat, genre), "img")
    w = (.38, .29, .41)[genre] * h
    L.append(mode(lathe([(w * .7, 0), (w, h * .2), (w * .9, h * .40), (h * .14, h * .66), (h * .16, h), (.01, h)], 6, M[mat], smooth=False, cap=False), "lo"))
    o += pose(L, loc, (0, 0, seed * 37 % 360))


def epee(o, a, b, seed, w=5.0, garde=11.0, vif_=None):
    """Epee posee ou plantee : a pommeau, b pointe ; plat vers la verticale."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    L = float(np.linalg.norm(b - a))
    A = []
    W = lambda v: w * np.interp(v, [0, .75, .92, 1], [1, .86, .55, .04])
    B0 = L * .24
    lame(A, lambda v: (B0 + (L - B0) * v, -W(v), 0 * v), lambda v: (B0 + (L - B0) * v, W(v), 0 * v), 1.0, ("acie",) + ((vif_,) if vif_ else ()), ((0, 0), (.5, 1), (1, 0)), 22, 44, vs=(0, .9, 1), t=lambda x, v: .4 + .4 * (np.abs(x - .5) > .3), k=(lambda x, v: (np.abs(x - .5) < .06).astype(int)) if vif_ else None, rel=lambda x, v: -.3 * (np.abs(x - .5) < .10))
    A += [mode(place(taille(3, garde * 2, 3.4, seed, M["laiton"], 7, .8, .3, .2), (B0 - 1.5, 0, -1.7)), "img"), bx(B0 - 3, B0, -garde, garde, -1.7, 1.7, "laiton", "")]
    A += [mode(boyau([(3, 0, 0), (B0 - 2, 0, 0)], (1.8, 1.7), 4, "cuir"), "lo"), mode(tube([(3, 0, 0), (B0 - 2, 0, 0)], [1.7, 1.7], 8, M["cuir"]), "img")]
    A += [mode(place(ico(2, M["laiton"]), (1.5, 0, 0), s=2.8), "img"), mode(place(ico(1, M["laiton"]), (1.5, 0, 0), s=2.9), "lo")]
    d = (b - a) / L
    y = np.cross((0, 0, 1.0), d) if abs(d[2]) < .95 else np.array((1.0, 0, 0))
    y /= np.linalg.norm(y)
    z = np.cross(d, y)
    for q in A:
        P = getV(q)
        setV(q, a + P[:, :1] * d + P[:, 1:2] * y + P[:, 2:] * z)
    o += A


def bouclier(o, c, d, R, seed, mat="poutre", vif_="pourp"):
    L = []
    pr = [(R, 0), (R, 2), (R * .92, 4), (R * .5, 7), (R * .26, 8), (R * .24, 13), (.01, 15)]
    q = lathe(pr, 48, M[mat], cap=False)
    zone(q, lambda c_: np.hypot(c_[:, 0], c_[:, 1]) < R * .25, "laiton")
    zone(q, lambda c_: np.hypot(c_[:, 0], c_[:, 1]) > R * .90, "ferm")
    zone(q, lambda c_: (np.hypot(c_[:, 0], c_[:, 1]) < R * .90) & (np.hypot(c_[:, 0], c_[:, 1]) > R * .27) & (np.sin(np.arctan2(c_[:, 1], c_[:, 0]) * 4) > 0), vif_)
    eclat(q, (R * 1.0, R * .15, 3), R * .22, seed)
    L += [mode(net(q, 36), "img"), mode(lathe([(R, 0), (R * .92, 4), (R * .26, 8), (R * .2, 13), (.01, 15)], 9, M[mat], smooth=False, cap=False), "lo")]
    rivets(rv := [], [(math.cos(a) * R * .95, math.sin(a) * R * .95, 3.4) for a in np.arange(12) * TAU / 12], (0, 0, 1), 1.2, "laiton")
    L += mode(rv, "img")
    o += couche_(L, c, d, (0, .3, 1))


def echoppe(v):
    """Echoppe du marche, comptoir vers +X. 0 : etoffes et bobines, toile violette. 1 : armes et fioles, toile rouge sombre. 260 x 420 x 340."""
    debut()
    g = rng(4000 + v * 200)
    o = []
    kk = 4000 + v * 200
    # Poteaux et cadre
    for s in (-1, 1):
        rondin(o, (-112, s * 190, -22), (-112, s * 190, 324), 17, 17, kk + 1 + s, "poutre", 7, cap=(False, True))
        rondin(o, (28, s * 196, -22), (28, s * 196, 226), 15, 15, kk + 4 + s, "poutre", 7, cap=(False, True))
        poutre(o, (-120, s * 190, 304), (40, s * 194, 218), 11, 12, kk + 7 + s, "poutre", (0, 1, 0))
        poutre(o, (-112, s * 190, 120), (28, s * 196, 120), 9, 10, kk + 9 + s, "wood", (0, 1, 0))
        for p, z in (((-112, s * 190), 292), ((28, s * 196), 208)):
            lien(o, (p[0], p[1], z), (0, 0, 1), 19, 19, kk + 11 + s, 4, 1.7, "chanvre", lo=False)
        pierre_(o, -128, -96, s * 190 - 17, s * 190 + 17, -22, 15, kk + 14 + s, "ancs", 4, 1.6, 1.2, 10)
        pierre_(o, 12, 44, s * 194 - 16, s * 194 + 16, -22, 13, kk + 17 + s, "anc", 4, 1.6, 1.2, 10)
    poutre(o, (-114, -208, 314), (-114, 208, 314), 13, 13, kk + 20, "poutre", (1, 0, 0))
    poutre(o, (34, -210, 222), (34, 210, 222), 12, 12, kk + 21, "poutre", (1, 0, 0))
    # Paroi du fond et etageres
    n = 12
    for i in range(n):
        w = 372 / n
        y = -186 + (i + .5) * w
        o.append(mode(madrier((-116, y, -4), (-116, y + g.normal(), 300 + g.uniform(-12, 8)), w - 1.6, 5, kk + 25 + i, ("wood", "poutre", "chene")[i % 3], (0, 1, 0), usure=1.4, t=g.uniform(.15, .8)), "img"))
    o.append(bx(-119, -113.4, -186, 186, -20, 300, "wood", "b"))
    for z in (112, 190):
        poutre(o, (-94, -182, z), (-94, 182, z), 36, 6, kk + 40 + z, "chene", (1, 0, 0))
    # Toile : grands plis, bord festonne, pieces cousues
    A_, B_, C_ = (("indigo", "brun", "orv") if v == 0 else ("pourp", "brun", "laiton"))
    xh, zh, xb, zb = -126, 334, 74, 226

    def toile(u, w):
        y = (u - .5) * 420
        k = np.clip(w / .84, 0, 1)
        x = xh + (xb - xh) * k + 4.0 * np.clip((w - .84) / .16, 0, 1)
        creux = 9 * np.sin(k * math.pi) * (1 - .35 * np.cos(u * TAU * 2)) + 3.4 * (1 - 2 * np.abs(np.sin(u * TAU * 4 + .5 * np.sin(k * 5)))) * k
        fest = np.clip((w - .84) / .16, 0, 1) * (24 + 9 * np.abs(np.sin(u * math.pi * 7)))
        return x + 2.0 * np.sin(u * 40) * np.clip((w - .8) / .2, 0, 1), y, zh + (zb - zh) * k ** 1.12 - creux - fest

    def bande_(u, w):
        b = np.mod(np.floor(u * 7 + .5), 2)
        return np.where((w > .955) | (np.abs(w - .85) < .010), 2, b).astype(int)
    q = drap(o, toile, (A_, B_, C_), 170, 90, 15, 8, (.3, 0, 1), lambda u, w: np.clip(.66 - .34 * w + .26 * (1 - np.abs(np.sin(u * TAU * 4 + .5 * np.sin(np.clip(w / .84, 0, 1) * 5)))) - .16 * (np.mod(w * 5.02, 1) < .035), 0, 1), bande_, dos=1.4, vs=(0, .18, .38, .60, .84, .92, 1))
    for (u, w, a, b) in ((.22, .42, 26, 20), (.71, .30, 22, 24), (.55, .66, 18, 16)):       # pieces rapportees, gros points
        c = np.array([np.asarray(t, float) for t in toile(np.array(u), np.array(w))])
        e1 = np.array([np.asarray(t, float) for t in toile(np.array(u), np.array(w + .02))]) - c
        e1 /= np.linalg.norm(e1)
        nn = np.cross(e1, (0, 1.0, 0))
        nn = nn if nn[2] > 0 else -nn
        K = [(-a, -b), (a * .9, -b * 1.05), (a, b), (-a * .95, b * .9)]
        L = []
        decoupe(L, K, 1.0, "ocre" if v == 0 else "cuir", lo=False, t=.4)
        for i in range(4):
            p, r = np.array(K[i], float) * .9, np.array(K[(i + 1) % 4], float) * .9
            m = max(3, int(np.linalg.norm(r - p) / 7))
            for j in range(m):
                t = (j + .5) / m
                m_ = p + (r - p) * t
                d = np.array((-(r - p)[1], (r - p)[0])) / np.linalg.norm(r - p)
                L.append(mode(tube([(*(m_ - d * 3), .8), (*m_, 1.9), (*(m_ + d * 3), .8)], [.7] * 3, 4, M["chanvre"]), "img"))
        for q in L:
            P = getV(q)
            setV(q, c + nn * 1.2 + P[:, :1] * e1 + P[:, 1:2] * np.array((0, 1.0, 0)) + P[:, 2:] * nn)
        o += L
    # Comptoir
    x0, x1, zc = 56, 122, 88
    for i in range(3):
        w = (x1 - x0 + 8) / 3
        o.append(mode(madrier((x0 + w * (i + .5), -204, zc), (x0 + w * (i + .5), 204 + g.normal() * 2, zc), w - 1.2, 8, kk + 60 + i, ("chene", "wood")[i % 2], (1, 0, 0), usure=1.5, t=g.uniform(.3, .8)), "img"))
    o.append(bx(x0, x1 + 8, -204, 204, zc - 4, zc + 4, "chene", ""))
    for i in range(13):
        w = 392 / 13
        y = -196 + (i + .5) * w
        o.append(mode(madrier((x1 - 1, y, -4), (x1 - 1, y, zc - 4), w - 1.5, 5, kk + 65 + i, ("wood", "poutre", "wood")[i % 3], (0, 1, 0), usure=1.4, t=g.uniform(.15, .8)), "img"))
    o.append(bx(x0 + 6, x1 + 1.6, -196, 196, -20, zc - 3, "wood", "bt"))
    for s in (-1, 1):
        for i in range(2):
            o.append(mode(madrier((x0 + 6 + i * 30 + 15, s * 196, -4), (x0 + 6 + i * 30 + 15, s * 196, zc - 4), 28, 5, kk + 80 + i + s, "poutre", (1, 0, 0), usure=1.4), "img"))
        poutre(o, (x1 + 3, s * 190, -20), (x1 + 3, s * 190, zc - 3), 13, 10, kk + 84 + s, "poutre", (0, 1, 0))
    poutre(o, (x1 + 4, -184, 70), (x1 + 4, 184, 70), 9, 6, kk + 86, "poutre", (0, 0, 1))
    zt = zc + 4.2
    # Lanterne au coin sud
    for s in (-1, 1):
        L = mode(KC.lanterne((50, s * 176, 212), kk + 90 + s, 1.15, "ambre"), "img")
        L.append(mode(place(lathe([(3.4, 1), (16, -10.5), (16, -14.5), (11.4, -15.5), (11.4, -37), (15.2, -39), (14.6, -43.6), (.01, -43.6)], 6, M["cuivre"], smooth=False, cap=False), (50, s * 176, 212)), "lo"))
        o += L
    if v == 0:
        mm = ("pourp", "indigo", "ocre", "olive", "bache", "vin")
        for i, (y, R) in enumerate(((-176, 12), (-150, 13), (-163, 12))):       # pile de rouleaux au bout sud
            etoffe_roulee(o, (x0 + 4, y, zt + R + (21 if i == 2 else 0)), (x1 + 4, y + g.normal() * 3, zt + R + (21 if i == 2 else 0)), R, kk + 100 + i, mm[i])
        for i, (y, h) in enumerate(((-118, 4), (-88, 3))):                      # etoffes pliees
            z = zt
            for j in range(h):
                e = g.uniform(6, 8)
                q = taille(46 - j, 25 - j, e, kk + 110 + i * 8 + j, M[mm[(i * 3 + j) % 6]], 9, 2.6, .2, .8)
                o += [mode(place(q, (92, y, z), (0, 0, g.normal() * 5)), "img")]
                z += e
            o.append(bx(68, 116, y - 13, y + 13, zt, z, mm[i], "b"))
        q = drap(o, lambda u, w: (x1 - 40 + 50 * np.clip(w / .45, 0, 1) + 1.5 + 2.6 * np.sin(u * 13) * np.clip(w - .45, 0, 1), -48 + 62 * u + 3 * np.sin(w * 6), zt + 1.0 + 1.2 * np.sin(u * 9 + w * 5) * (w < .42) - np.clip(w - .45, 0, 1) / .55 * 68), ("pourp", "orv"), 60, 90, 5, 6, (.6, 0, 1), lambda u, w: .4 + .35 * np.sin(u * 13), lambda u, w: ((np.abs(u - .10) < .025) | (np.abs(u - .90) < .025) | (np.abs(w - .95) < .02) | (np.abs(np.mod(w * 7, 1) - .5) + np.abs(u - .5) * 3 < .16)).astype(int), dos=.8, vs=(0, .4, .47, .7, 1))
        for i, (y, x, R, L_, m, h) in enumerate(((40, 84, 11, 27, "filo", 0), (64, 100, 9, 22, "filb", 0), (62, 76, 9, 22, "rougv", 0), (88, 88, 12, 30, "violv", 0), (114, 100, 9, 23, "maraf", 0), (113, 76, 9, 23, "filo", 0))):
            bobine_l(o, (x, y, zt), (0, 0, i * 40), R, L_, kk + 120 + i, m)
        bobine_l(o, (92, 146, zt + 10), (90, 0, 30), 10, 26, kk + 130, "filb")
        for i in range(2):                                   # grands ciseaux
            o.append(mode(latte([(74 + i * 4, 168, zt + 1.4 + i), (96, 176, zt + 1.4 + i), (118 - i * 5, 182 + i * 5, zt + 1.2)], 3.6, 1.6, kk + 135 + i, "acie", (0, 0, 1)), "img"))
        for z, m0 in ((196, 0), (118, 3)):                   # rayons du fond
            for i in range(9):
                y = -164 + i * 41
                if (i + m0) % 3 == 1:
                    bobine_l(o, (-94, y, z), Z3, 13, 34, kk + 140 + i + m0, ("filo", "filb", "violv", "rougv")[(i + m0) % 4])
                else:
                    etoffe_roulee(o, (-108, y, z + 13), (-76, y, z + 13), 13, kk + 150 + i + m0, mm[(i + m0) % 6])
        # Enseigne : bobine geante au poteau
        bobine_l(o, (44, 0, 262), (0, 0, 0), 23, 60, kk + 170, "filo", "poutre")
        poutre(o, (44, 0, 214), (44, 0, 264), 12, 12, kk + 171, "poutre", (0, 1, 0))
        for i in range(5):                                   # echeveaux pendus
            y = -120 + i * 60
            b = np.linspace(0, TAU, 25)
            m = ("filb", "ocre", "filo", "pourp", "violv")[i]
            for j in range(3):
                o.append(mode(teinte(tube(np.stack([40 + 2.4 * np.cos(b * 2 + j) + j * 1.5, y + np.cos(b) * (6 + j), 194 + np.sin(b) * (22 + j)], 1), [2.4] * 25, 6, M[m]), .3 + .25 * j), "img"))
            o.append(mode(bxc(-3.4, 3.4, -8, 8, 170, 218, 2, "z", (1, 1), m, True), "lo"))
            place(o[-1], (41, y, 0))
    else:
        for i, y in enumerate((-172, -146, -120)):           # epees couchees
            epee(o, (62, y, zt + 1.8), (128, y + g.normal() * 5, zt + 1.8), kk + 100 + i, 4.6 + i * .5, 10, ("filb", None, "rougv")[i])
        o.append(mode(place(taille(70, 86, 2.4, kk + 104, M["cuir"], 12, 1, .2, .5), (92, -146, zt - 1.6)), "img"))
        for i in range(9):                                   # fioles
            flacon(o, (74 + 24 * (i % 2) + g.normal() * 2, -76 + i * 13, zt), (22, 27, 24)[i % 3], kk + 110 + i, ("sang", "eaumv", "filb", "sang", "ambre")[i % 5], i % 3)
        q = [mode(q, "img") for q in (taille(30, 34, 18, kk + 120, M["wood"], 9, 1.6, .8, .6),)]
        # heaume
        L = []
        tourne(L, [(17, 0), (18, 8), (17, 20), (12, 30), (5, 35), (.01, 36)], "ferm", 10, seed=kk + 121, seg=36)
        L.append(mode(tube([(17.6, -10, 16), (19.4, 0, 14.6), (17.6, 10, 16)], [1.8, 2.0, 1.8], 5, M["void"]), "img"))
        L.append(mode(latte([(19.4, 0, 0), (19.6, 0, 16), (14, 0, 30), (0, 0, 37.4), (-14, 0, 30)], 4, 2.4, kk + 122, "laiton", (0, 1, 0)), "img"))
        for s in (-1, 1):
            pique(L, [(0, s * 16, 22), (3, s * 27, 26), (8, s * 31, 40)], (4, 3, .3), "os", None, .5, 12, 7, 4, 3)
        o += pose(L, (90, 70, zt), (0, 0, -12))
        bouclier(o, (100, 122, zt + 19), (.75, .1, .66), 23, kk + 125)
        q = lathe([(.01, 0), (15, 0), (17, 3), (17, 9), (12, 12), (12, 22), (22, 27), (24, 33), (.01, 34)], 14, M["ferm"], smooth=False)
        for i, (y, x) in enumerate(((168, 92),)):            # caisse de dagues plantees
            boite_(o, x - 20, x + 20, y - 18, y + 18, zt, zt + 20, kk + 130, "wood", 9, 1.6, .8)
            for j in range(5):
                p = np.array((x - 12 + 6 * j, y + g.uniform(-9, 9), zt + 20))
                o.append(mode(lathe([(.01, 0), (1.8, 0), (1.6, 9), (2.6, 10), (.01, 13)], 8, M[("cuir", "laiton")[j % 2]]), "img"))
                place(o[-1], tuple(p), (g.normal() * 9, g.normal() * 9, 0))
                o.append(mode(place(bx(-1.8, 1.8, -1.8, 1.8, 0, 12.6, "cuir"), tuple(p)), "lo"))
        for i in range(6):                                   # armes du fond : haches et lances
            y = -160 + i * 64
            rondin(o, (-104, y, 96), (-100, y + 6, 286 - 20 * (i % 2)), 4.6, 4.6, kk + 140 + i, "chene", 5)
            c = np.array((-100, y + 5, 262 - 20 * (i % 2)))
            if i % 2:
                S = [(-3, -9), (18, -17), (24, 0), (18, 17), (-3, 9)]
                L = []
                decoupe(L, S, 3, "acie", (0, 0, -1.5), t=.6)
                for q in L:
                    P = getV(q)
                    setV(q, c + np.c_[P[:, 2], P[:, 0], P[:, 1]])
                o += L
            else:
                q = enveloppe([(0, -6, 0), (0, 6, 0), (2.4, 0, 2), (-2.4, 0, 2), (0, -3, -14), (0, 3, -14), (0, 0, 32)], "acie")
                TB.dur(o, place(q, tuple(c + (0, 0, 14))))
        # Enseigne au faite de la toile : bouclier et deux grandes epees croisees
        poutre(o, (40, 0, 214), (40, 0, 290), 12, 12, kk + 159, "poutre", (0, 1, 0))
        for s in (-1, 1):
            epee(o, (46, s * 52, 318), (52, -s * 46, 232), kk + 160 + s, 7.5, 15, "rougv")
        bouclier(o, (55, 0, 272), (1, 0, .35), 30, kk + 150, "poutre", "pourp")
        L = []                                               # tonneau de lances au pied
        tonnelet(L, 21, 52, kk + 165, haut=False)
        for i in range(5):
            a = i * TAU / 5
            p = np.array((math.cos(a) * 9, math.sin(a) * 9, 20))
            t = p + (math.cos(a) * 15, math.sin(a) * 15, 108 + 10 * (i % 3))
            rondin(L, p, t, 3.6, 3.6, kk + 170 + i, "wood", 5)
            q = enveloppe([(-3.4, 0, 0), (3.4, 0, 0), (0, 1.6, 2), (0, -1.6, 2), (0, 0, 17)], "acie")
            TB.dur(L, aligne(q, t, t + (t - p)))
        o += pose(L, (100, -214 + 32, 0)) if False else pose(L, (-52, -160, 0))
    o.append(bx(-112, 60, -186, 186, -20, 1.5, "terre", "b"))
    o.append(mode(place(taille(172, 372, 6, kk + 190, M["terre"], 20, 1, .3, 1.5), (-26, 0, -4)), "img"))
    rendre(o, "Echoppe%d" % v, (260, 420, 340), 7600, 1024, dist=800, cible=(0, 0, 130), touche=2.6, saillie=3.6, cache=False, az=-32, el=28)


def forgedons():
    """Forge aux dons : foyer de pierre et de brique, braise doree, hotte de fer, grand soufflet, enclume sur son billot. 360 x 300 x 330."""
    debut()
    M["braise"] = M["craq"]                                  # ici la braise est d'or
    g = rng(4500)
    o = []
    # Table du foyer
    for z0, z1, e, k in ((-22, 38, 0, 0), (38, 82, 4, 40)):
        for i in range(3):
            y0, y1 = -112 + i * 66 + e, -112 + (i + 1) * 66 - (e if i == 2 else 0)
            if i == 0:
                y0 = -112 + e
            pierre_(o, -28 - e, 22 - e, y0 if i else -112 + e, y1, z0, z1, 4501 + k + i, ("ancs", "anc", "anc")[(i + k) % 3], 5, 1.8, 1.3, 14, 14)
            pierre_(o, -172 + e, -28 - e, y0 if i else -112 + e, y1, z0, z1, 4510 + k + i, ("anc", "ancs", "ancs")[(i + k) % 3], 5, 1.8, 1.3, 14, 0)
    ox, oy = -58, -14
    for i in range(12):                                      # margelle de briques autour du feu
        a = i * TAU / 12
        q = taille(17, 25, 15, 4530 + i, M["brique"], 8, 2, 1.0, .5)
        o.append(mode(teinte(place(q, (ox + math.cos(a) * 52, oy + math.sin(a) * 52, 80), (0, g.normal() * 2, math.degrees(a))), g.uniform(.1, .9)), "img"))
    b = np.arange(12) / 12 * TAU
    o.append(mode(place(tore([np.stack([np.cos(b) * r, np.sin(b) * r, 0 * b + z], 1) for r, z in ((43, 80), (43, 95), (61, 95), (61, 80))], "brique", False), (ox, oy, 0)), "lo"))
    lit_braises(o, 45, 82, 103, 4550, 70, (6, 13), "charbon", False, (ox, oy))
    o.append(mode(place(lathe([(45, 86), (36, 100), (20, 107), (.01, 109)], 10, M["charbon"], smooth=False, cap=False), (ox, oy, 0)), "lo"))
    for i in range(7):                                       # langues d'or
        a = i * 2.4
        r = 8 + 4 * i
        p = np.array((ox + math.cos(a) * r, oy + math.sin(a) * r, 98))
        h = (42, 30, 34, 22, 26, 18, 16)[i]
        pique(o, [p, p + (math.cos(a) * 6, math.sin(a) * 6, h * .4), p + (-math.sin(a) * 6, math.cos(a) * 6, h * .75), p + (math.cos(a) * 3, math.sin(a) * 3, h)], (5.6, 7.5, 4, .3), "craq", "etoi", .55, 16, 8, 4, 4, (.2, .95))
    # Piliers de brique, hotte, cheminee
    for y in (-100, 74):
        L = []
        for k in range(4):
            q = []
            briques(q, 30, 190, 4560 + k + int(y > 0) * 5, (), None, 82, 15, 9, 7, "brique", .02)
            L += cote([p for p in q if p], k, (-15, 15, -15, 15, 0))
        L = mode(L, "img")
        L.append(mode(bxc(-16, 16, -16, 16, 82, 190, 2, "z", (0, 0), "brique"), "lo"))
        o += pose(L, (-146, y, 0))
    H0, H1 = 184, 262
    cc = [((-166, -122), (4, -122), (4, 96), (-166, 96)), ((-142, -42), (-86, -42), (-86, 16), (-142, 16))]
    for i in range(4):                                       # hotte de toles rivetees
        a, b2 = np.array((*cc[0][i], H0), float), np.array((*cc[0][(i + 1) % 4], H0), float)
        c, d = np.array((*cc[1][(i + 1) % 4], H1), float), np.array((*cc[1][i], H1), float)
        u, v = np.meshgrid(np.linspace(0, 1, 50), np.linspace(0, 1, 34), indexing="ij")
        X = ((1 - u)[..., None] * a + u[..., None] * b2) * (1 - v)[..., None] + ((1 - u)[..., None] * d + u[..., None] * c) * v[..., None]
        n = np.cross(b2 - a, d - a)
        n /= np.linalg.norm(n)
        if n[2] < 0:
            n = -n
        bos = 1.2 * fbm(np.stack([u * 5, v * 4, 0 * u + i], -1).reshape(-1, 3), 3, 4570 + i).reshape(u.shape) - 1.6 * np.exp(-((np.mod(u * 3, 1) - .5) / .02) ** 2)
        q = nappe(X + n * bos[..., None], "ferm", t=.4 + .25 * (np.floor(u * 3 + .5) % 2))
        w = nappe(np.array([[a, d], [b2, c]]), "ferm")
        for k in (q, w):
            if float((getN(k) @ n).mean()) < 0:
                k.data.flip_normals()
        o += [mode(q, "img"), mode(w, "lo")]
        r = copy(w)
        r.data.flip_normals()
        o.append(mode(r, "lo"))
        r = copy(q)
        r.data.flip_normals()
        o.append(mode(r, "img"))
        P = [a + (b2 - a) * t + (d - a) * .06 for t in np.linspace(.05, .95, 9)]
        rivets(rv := [], [p + n * 1.2 for p in P], n, 2.0, "laiton")
        o += mode(rv, "img")
        o.append(mode(madrier(a, b2, 9, 9, 4580 + i, "laiton", (0, 0, 1), usure=.6), "img"))
        m = np.array(((a + b2) / 2))
        L = [bx(-4.5, 4.5, -4.5, 4.5, 0, float(np.linalg.norm(b2 - a)), "laiton", "")]
        o += mode([aligne(L[0], a, b2, (0, 0, 1))], "lo")
    L = []
    for k in range(4):
        q = []
        briques(q, 48, 322, 4590 + k, (), None, 258, 16, 9.6, 8, "brique", .02)
        L += cote([p for p in q if p], k, (-24, 24, -24, 24, 0))
    L = mode(L, "img") + [mode(bxc(-25, 25, -25, 25, 256, 326, 2, "z", (0, 0), "brique"), "lo")]
    for k in range(4):
        q = taille(14, 60, 12, 4600 + k, M["anc"], 9, 2.4, 1.0, .5)
        L.append(mode(place(place(q, (23, 0, 318)), Z3, (0, 0, 90 * k)), "img"))
    L.append(mode(tore([np.stack([np.cos(t_ := np.arange(4) / 4 * TAU + TAU / 8) * r, np.sin(t_) * r, 0 * t_ + z], 1) for r, z in ((23, 318), (23, 330), (43, 330), (43, 318))], "anc", False), "lo"))
    L.append(mode(place(lathe([(24, 321), (.01, 321)], 4, M["void"], smooth=False, cap=False), Z3, (0, 0, 45)), "img"))
    L.append(mode(place(lathe([(24, 321), (.01, 321)], 4, M["void"], smooth=False, cap=False), Z3, (0, 0, 45)), "lo"))
    o += pose(L, (-114, -13, 0))
    # Soufflet : deux flasques de bois, cuir plisse, tuyere vers le feu
    def souf(nt, ns, fin):
        s_, t = np.meshgrid(np.linspace(0, 1, ns), np.arange(nt) / nt * TAU, indexing="ij")
        return s_, t
    ct = np.array((-34.0, 100, 104))
    L = []
    ctr = [(0, -8), (14, -13), (40, -30), (66, -36), (88, -28), (96, 0), (88, 28), (66, 36), (40, 30), (14, 13), (0, 8)]
    K = [tuple(np.array(ctr[int(i)]) * (1 - i % 1) + np.array(ctr[(int(i) + 1) % 11]) * (i % 1)) for i in np.linspace(0, 11, 78)[:-1]]
    for j, (z, a) in enumerate(((0, 0), (0, -17))):
        A = []
        decoupe(A, K, 5, "chene", (0, 0, 0 if j == 0 else -2), S2=ctr, t=.5)
        for i in range(10):
            p = np.array(K[int(i * 7.4) + 4]) * .92
            A.append(mode(place(lathe([(2, 0), (1.8, 1), (.01, 1.8)], 8, M["laiton"]), (p[0] + 3, p[1], 5 if j else 5)), "img"))
        if j:
            A.append(mode(latte([(40, 0, 5), (60, 0, 9), (80, 0, 9), (112, 0, 6)], 8, 5, 4620, "poutre", (0, 1, 0)), "img"))
            A.append(bx(40, 112, -4, 4, 3, 10, "poutre", "b"))
        L += pose(A, (0, 0, 2 + 4 * j), (0, a, 0))
    m = 6
    for i in range(1, m):                                    # plis du cuir
        a = math.radians(17 * i / m)
        P = np.array([(x * math.cos(a) * (.985 if i % 2 else .93), y * (.985 if i % 2 else .90), x * math.sin(a) + 5) for x, y in K + K[:2]])
        L.append(mode(teinte(tube(P, [2.6] * len(P), 6, M["cuir"]), .3 + .4 * (i % 2)), "img"))
    R0 = [np.array([(x * .95, y * .94, 6.0) for x, y in ctr]), np.array([(x * .95 * math.cos(math.radians(17)), y * .94, x * .95 * math.sin(math.radians(17)) + 4) for x, y in ctr])]
    for tag, sub in (("lo", 11), ("img", 11)):
        q = nappe(np.stack(R0), "cuir", boucle=True, t=.15)
        dehors(q, (55, 0, 14))
        L.append(mode(q, tag))
    tourne(L, [(8, 0), (6.4, 8), (4, 22), (3.4, 38), (4.6, 40), (.01, 40)], "ferm", 8, (4, 0, 8), (0, -90, 0), seed=4630, seg=22)
    q = [setV(k, getV(k) * .86) for k in L]
    o += pose(L, tuple(ct), (0, 0, 26))
    for (x, y) in ((-18, 134), (4, 92), (40, 137)):          # chevalet
        rondin(o, (x, y, -20), (x, y, 102), 11, 11, 4640 + int(x + 60), "poutre", 6)
    poutre(o, (-24, 144, 98), (10, 80, 98), 12, 9, 4646, "poutre", (0, 0, 1))
    # Billot, enclume, marteau et le don en cours
    L = []
    rondin(L, (0, 0, -20), (0, 0, 44), 62, 58, 4650, "ecorce", 11, cap=(False, True), rug=1.4)
    cercle(L, 31.4, 34, 6, 2, "ferm", 4651, clous=6)
    q = [bx(-15, 15, -12, 12, 44, 54, "ferm"), bx(-10, 10, -8, 8, 54, 66, "ferm"), bx(-26, 20, -13, 13, 66, 82, "ferm", "")]
    L += mode(q, "lo")
    L += mode([place(taille(30, 24, 10, 4652, M["ferm"], 8, 2.4, .5, .4), (0, 0, 44)), place(taille(20, 16, 13, 4653, M["ferm"], 8, 2.4, .3, .4), (0, 0, 53.4)), place(taille(46, 26, 16, 4654, M["acie"], 11, 2, .9, .4), (-3, 0, 66))], "img")
    c_ = [aligne(lathe([(.01, -1), (11, -1), (9.6, 10), (5, 24), (.6, 34), (.01, 34.4)], 20, M["acie"]), (20, 0, 74), (21, 0, 74.5)), aligne(lathe([(11, -1), (9, 12), (.4, 34.4)], 7, M["acie"], smooth=False, cap=False), (20, 0, 74), (21, 0, 74.5))]
    L += [mode(c_[0], "img"), mode(c_[1], "lo")]
    pique(L, [(-18, -4, 84), (-4, 3, 84.4), (12, -2, 84)], (2.0, 2.5, 1.0), "craq", "etoi", .5, 14, 8, 4, 3, (.3, .9))
    marteau(L, (-6, -11, 84.4), (0, 0, 24), 44, (10, 22, 10), "ferm", 4656)
    q = [setV(k, getV(k) * 1.28) for k in L]
    o += pose(L, (98, -22, 0), (0, 0, -24))
    # Bac de trempe, sac de charbon, ratelier de pinces
    L = []
    tonnelet(L, 27, 58, 4660, creux=9, liquide="eaum")
    o += pose(L, (118, 88, 0))
    o.append(mode(place(caillou(64, 52, 46, 4670, "charbon", 16, 3), (66, -118, 6)), "roc"))
    for i in range(7):
        o.append(mode(place(caillou(17, 15, 13, 4671 + i, "charbon", 11, 2), (66 + g.uniform(-34, 34), -118 + g.uniform(-26, 26), 20 + g.uniform(-14, 6))), "roc"))
    poutre(o, (24, -108, 70), (24, 78, 70), 7, 5, 4680, "ferm", (0, 0, 1))
    for i in range(6):                                       # outils pendus a la barre
        y = -96 + i * 17
        l = g.uniform(34, 52)
        o.append(mode(latte([(29, y, 74), (30, y + 1, 70 - l * .5), (29, y - 1 + 2 * (i % 2), 70 - l)], 3, 2.6, 4681 + i, ("ferm", "rust", "ferm")[i % 3], (0, 1, 0)), "img"))
        o.append(mode(place(taille(5, 12 if i % 2 else 6, 9, 4690 + i, M["ferm"], 6, 1, .3, .2), (30, y, 66 - l)), "img"))
        o.append(bx(27.4, 32, y - 3, y + 3, 64 - l, 75, "ferm", "bX" if False else "b"))
    pierre_(o, 34, 172, -146, 134, -22, 5, 4700, "ancs", 5, 1.4, 1.6, 22, 24)      # dalle de travail
    rendre(o, "ForgeDons", (360, 300, 330), 6800, 1024, dist=830, cible=(-10, 0, 118), touche=2.8, saillie=5.6, cache=False, az=-32, el=28)


def coffrer():
    """Coffre aux reliques : pierre noire, grilles d'or, lueur blanche derriere, griffes aux angles. 150 x 210 x 170."""
    debut()
    g = rng(4800)
    o = []
    pierre_(o, -74, 74, -105, 105, -22, 20, 4801, "ancs", 6, 1.6, 1.3, 20, 18)
    X, Y, z0, z1 = 58.0, 88.0, 20.0, 104.0
    o.append(mode(place(taille(2 * X - 12, 2 * Y - 12, z1 - z0, 4802, M["nacre"], 12, 1, 0, .2), (0, 0, z0)), "img"))
    P = getV(o[-1])
    set_col(o[-1], "tint", np.clip(.45 + .7 * fbm(P / 16, 3, 4803) + .5 * np.exp(-((P[:, 2] - 62) / 26) ** 2), 0, 1).astype(np.float32))
    o.append(bx(-X + 1, X - 1, -Y + 1, Y - 1, z0, z1, "nacre", "bt"))

    def grille(L, W, h, x, seed):
        """Grille d'or : barreaux, volutes, chas d'aiguille au centre ; face vers +X."""
        n = max(3, int(W / 15))
        for i in range(n + 1):
            y = -W / 2 + W * i / n
            if abs(y) < 13:
                continue
            L.append(mode(tube([(x, y, z0 + 8), (x + 1, y, z0 + h / 2), (x, y, z0 + h - 8)], [2.3, 2.0, 2.3], 7, M["orv"]), "img"))
            for z in (z0 + h * .30, z0 + h * .70):
                L.append(mode(place(lathe([(2.0, -3), (3.6, 0), (2.0, 3)], 10, M["orv"], cap=False), (x + .6, y, z)), "img"))
        for i in range(n):
            y = -W / 2 + W * (i + .5) / n
            if abs(y) < 16:
                continue
            for s in (-1, 1):
                b = np.linspace(0, 1.3 * TAU, 26)
                r = 5.6 * (1 - b / 11)
                L.append(mode(tube(np.stack([0 * b + x + .4, y + np.cos(b) * r, z0 + h / 2 + s * (h * .30 - 6) + s * np.sin(b) * r], 1), [1.2] * 26, 5, M["orv"]), "img"))
        b = np.linspace(0, TAU, 33)
        L.append(mode(tube(np.stack([0 * b + x + 1.6, np.cos(b) * 11, z0 + h / 2 + np.sin(b) * (h / 2 - 13)], 1), [2.8] * 33, 7, M["orv"]), "img"))
        L.append(mode(tube(np.stack([0 * b + x + 1.6, np.cos(b) * 5, z0 + h / 2 + np.sin(b) * (h / 2 - 21)], 1), [1.4] * 33, 6, M["orv"]), "img"))
    for k in range(4):                                       # quatre cotes
        W, D_ = (2 * Y, X) if k % 2 == 0 else (2 * X, Y)
        L = []
        for z, h in ((z0 + 8, 18), (z1 - 7, 16)):
            q = taille(9, W - 8, h, 4810 + k + int(z), M["ancs"], 12, 1.8, 1.0, .5)
            L += [mode(place(q, (D_ - 2, 0, z - h / 2)), "img"), bx(D_ - 7, D_ + 2.6, -W / 2 + 4, W / 2 - 4, z - h / 2, z + h / 2, "ancs", "bx")]
            L.append(mode(madrier((D_ + 2.6, -W / 2 + 8, z), (D_ + 2.6, W / 2 - 8, z), 5, 1.8, 4815 + k + int(z), "orv", (0, 0, 1), usure=.5), "img"))
        grille(L, W - 34, z1 - z0, D_ - 1.6, 4820 + k)
        o += pose(L, Z3, (0, 0, 90 * k))
    for sx in (-1, 1):                                       # montants et griffes d'or
        for sy in (-1, 1):
            q = taille(20, 20, z1 - z0, 4830 + sx + 3 * sy, M["ancs"], 12, 2.4, 1.2, .6)
            o += [mode(place(q, (sx * (X - 6), sy * (Y - 6), z0)), "img"), place(bxc(-10, 10, -10, 10, z0, z1, 2.4, "z", (0, 0), "ancs"), (sx * (X - 6), sy * (Y - 6), 0))]
            d = np.array((sx, sy)) / math.sqrt(2)
            K = np.array([(sx * (X + 3) + d[0] * a, sy * (Y + 3) + d[1] * a, z) for a, z in ((10, 20), (3, 26), (2, 40), (4, 58), (1, 70))], float)
            pique(o, K, (7.4, 6.0, 5.2, 4.0, .5), "orv", None, .5, 24, 9, 5, 5, (.5, .6), strie=.05)
            for i in range(3):
                e = (i - 1) * .55
                r = np.array((d[0] * math.cos(e) - d[1] * math.sin(e), d[0] * math.sin(e) + d[1] * math.cos(e)))
                p = np.array((sx * (X + 3), sy * (Y + 3)))
                o.append(mode(tube([(*(p + r * 4), 25), (*(p + r * 13), 24), (*(p + r * 18), 20)], [3.4, 2.9, .4], 7, M["orv"]), "img"))
    # Couvercle bombe : cotes d'or, plaques de pierre, fentes de lumiere
    zc, R = z1 + 4, 60.0
    H_ = 58.0
    a, y = np.meshgrid(np.linspace(0, math.pi, 90), np.linspace(-Y - 4, Y + 4, 110), indexing="ij")
    fy = np.mod((y + Y + 4) / (2 * Y + 8) * 4, 1)
    fa = np.mod(a / math.pi * 5, 1)
    d = np.minimum(np.minimum(fy, 1 - fy) * (2 * Y + 8) / 4, np.minimum(fa, 1 - fa) * math.pi * R / 5)
    plaq = d > 6.2
    fente = plaq & (np.abs(fy - .5) < .035) & (np.abs(fa - .5) < .30)
    r = 1 + (-.030 * plaq - .05 * fente) + .012 * fbm(np.stack([np.cos(a) * 4, y / 14, np.sin(a) * 4], -1).reshape(-1, 3), 4, 4840).reshape(a.shape)
    q = nappe(np.stack([np.cos(a) * (R + 2) * r, y, zc + 5 + np.sin(a) * H_ * r], -1), "orv", t=np.clip(.45 + .3 * np.sin(y * .7) * ~plaq, 0, 1))
    dehors(q, (0, 0, zc))
    for m in ("ancs", "nacre"):
        q.data.materials.append(M[m])
    k = np.where(fente, 2, np.where(plaq, 1, 0))
    q.data.polygons.foreach_set("material_index", k[:-1, :-1].reshape(-1).astype(np.int32))
    o.append(mode(net(q, 34), "img"))
    a = np.linspace(0, math.pi, 9)
    q = nappe(np.stack([np.stack([np.cos(a) * (R + 2.6), 0 * a + y_, zc + 5 + np.sin(a) * (H_ + .6)], 1) for y_ in (-Y - 4, Y + 4)]), "orv")
    o.append(mode(dehors(q, (0, 0, zc)), "lo"))
    for s in (-1, 1):                                        # joues
        a2 = np.linspace(0, math.pi, 40)
        q = mesh("joue", [(math.cos(b) * (R + 1), s * (Y + 3.6), zc + 5 + math.sin(b) * H_) for b in a2] + [(-R - 1, s * (Y + 3.6), zc), (R + 1, s * (Y + 3.6), zc)], [tuple(range(42))], M["ancs"], False)
        w = mesh("joue", [(math.cos(b) * (R + 1), s * (Y + 4), zc + 5 + math.sin(b) * H_) for b in a] + [(-R - 1, s * (Y + 4), zc), (R + 1, s * (Y + 4), zc)], [tuple(range(11))], M["ancs"], False)
        for z in (q, w):
            if z.data.polygons[0].normal[1] * s < 0:
                z.data.flip_normals()
        o += [mode(q, "img"), mode(w, "lo")]
        for f in (.86, .45):
            o.append(mode(tube([(math.cos(b) * R * f, s * (Y + 4.2), zc + 6 + math.sin(b) * H_ * f) for b in a2], [2.6 if f > .5 else 1.7] * 40, 6, M["orv"]), "img"))
        for i in range(5):
            b = math.pi * (i + .5) / 5
            o.append(mode(tube([(math.cos(b) * R * .45, s * (Y + 4.2), zc + 6 + math.sin(b) * H_ * .45), (math.cos(b) * R * .86, s * (Y + 4.2), zc + 6 + math.sin(b) * H_ * .86)], [1.7, 1.7], 6, M["orv"]), "img"))
        o.append(mode(place(ico(2, M["nacre"]), (0, s * (Y + 4), zc + 18), s=(9, 2.4, 9)), "img"))
    q = taille(2 * R + 12, 2 * Y + 16, 11, 4850, M["orv"], 16, 2, .8, .4)
    o += [mode(place(q, (0, 0, z1 - 3)), "img"), bxc(-R - 6, R + 6, -Y - 8, Y + 8, z1 - 3, z1 + 8, 2, "z", (0, 1), "orv")]
    # Fermoir : oeil d'or et lueur
    L = [mode(place(taille(6, 30, 34, 4855, M["orv"], 8, 2, .4, .3), (0, 0, -17)), "img"), bxc(-3, 3.6, -15, 15, -17, 17, 2, "x", (1, 1), "orv", True)]
    b = np.linspace(0, TAU, 25)
    L.append(mode(tube(np.stack([0 * b + 3.6, np.cos(b) * 6, np.sin(b) * 11], 1), [1.8] * 25, 6, M["orv"]), "img"))
    L.append(mode(place(ico(3, M["nacre"]), (3.0, 0, 0), s=(2, 5, 10)), "img"))
    o += pose(L, (X + 9, 0, z1 + 1))
    rendre(o, "CoffreR", (150, 210, 170), 1900, 1024, dist=430, cible=(0, 0, 72), touche=1.9, saillie=4.6, cache=False, az=-34, el=30)


# ================================================================== 14. Autour de l'arene
def bannerole(v):
    """Mat et longue etoffe d'equipe brodee d'un fil d'or. 0 : potence droite, bas en pointe. 1 : crosse de bois tordu, etoffe fendue et dechiree. 60 x 130 x 520."""
    debut()
    g = rng(5000 + 50 * v)
    o = []
    pierre_(o, -29, 29, -62, -8, -22, 34, 5001 + v, ("gres", "anc")[v], 6, 1.8, 1.4, 14, 14)
    pierre_(o, -19, 19, -52, -17, 34, 54, 5003 + v, ("gress", "ancs")[v], 4, 1.6, 1.2, 11)
    yp = -35.0
    if v == 0:
        rondin(o, (0, yp, 40), (0, yp, 500), 12, 12, 5010, "poutre", 7, cap=(False, True), rug=.8)
        poutre(o, (0, yp - 17, 478), (0, 64, 478), 9, 11, 5011, "poutre", (1, 0, 0))
        poutre(o, (0, yp + 4, 420), (0, 8, 472), 6, 7, 5012, "poutre", (1, 0, 0))
        tourne(o, [(8, 494), (9.4, 500), (5, 504), (7, 509), (1, 520), (.01, 520)], "laiton", 8, (0, yp, 0), seed=5013, seg=24)
        for z in (90, 250, 400, 478):
            cercle(o, 6.9, z, 9, 2, "laiton", 5014 + z, (0, yp), 24, 4)
        zt, za, y0, y1 = 470.0, 116.0, -22.0, 60.0
    else:
        S = echine([(0, yp, 40), (3, yp - 3, 180), (-3, yp + 2, 330), (0, yp - 6, 440), (0, yp + 12, 500), (0, yp + 52, 512), (0, yp + 84, 488), (0, yp + 78, 466)], 90)
        R_ = np.interp(np.linspace(0, 1, 90), [0, .6, 1], [8.4, 6.4, 2.4])
        q = tube(S, R_, 18, M["poutre"])
        P = getV(q)
        a = np.r_[np.tile(np.arange(19) / 18 * TAU, 90), 0, 0]
        setV(q, P + getN(q) * (.9 * np.sin(a * 3 + P[:, 2] * .06) + 1.4 * fbm(P * (.12, .12, .03), 4, 5060))[:, None])
        o.append(mode(net(q, 40), "img"))
        i = [0, 14, 30, 44, 51, 57, 62, 67, 72, 77, 82, 89]
        o.append(mode(boyau(S[i], R_[i] * 1.08, 6, "poutre"), "lo"))
        o.append(mode(tube([(0, -20, 462), (0, 62, 462)], [2.8, 2.8], 8, M["ferm"]), "img"))
        o.append(bx(-2.8, 2.8, -20, 62, 459.4, 464.8, "ferm", ""))
        for y in (-14, 47):
            o.append(mode(tube([(0, y, 464), (0, y + (3 if y > 0 else 0), 490 if y > 0 else 470), (0, yp + (60 if y > 0 else 3), 508 if y > 0 else 474)], [1.4] * 3, 5, M["chanvre"]), "img"))
        for z in (120, 300):
            lien(o, (0, yp, z), (0, 0, 1), 17, 17, 5061 + z, 6, 1.7, "filo", lo=False)
        zt, za, y0, y1 = 462.0, 104.0, -18.0, 60.0
    H_ = zt - za
    yc, W = (y0 + y1) / 2, y1 - y0

    def f(u, w):
        y = yc + (u - .5) * W * (1 - .05 * np.sin(w * 5))
        x = 1 + (7 + 13 * w) * np.sin(w * 5.2 + u * 1.3 + v) * w ** .6 + 3.2 * np.sin(u * 15 + w * 2) * (.25 + .75 * w)
        if v == 0:
            bas = np.where(w > .80, (w - .80) * H_ * .55 * (1 - 2 * np.abs(u - .5) - .5), 0) * 2
        else:
            bas = np.where(w > .70, (w - .70) * H_ * .95 * (np.abs(u - .46) * 2 - .55 + .22 * np.sin(u * 23)), 0)
        return x, y, zt - w * H_ - bas

    def k(u, w):
        fil_ = np.abs(u - .5 - .27 * np.sin(w * 15) * (1 - .3 * w)) < .024
        bo = (np.abs(u - .06) < .022) | (np.abs(u - .94) < .022) | (np.abs(w - .035) < .008)
        chas = np.abs(np.hypot((u - .5) * W / 13, (w - .20) * H_ / 31) - 1) < .16
        noeud_ = np.zeros_like(u, bool)
        return np.where(chas | (fil_ & (np.hypot((u - .5) * W / 13, (w - .20) * H_ / 31) > 1) & (w > .06)) | noeud_, 1, np.where(bo, 2, 0)).astype(int)
    drap(o, f, ("etoff", "filo", "orv"), 120, 260, 6, 13, (1, 0, 0), lambda u, w: np.clip(.45 + .30 * np.sin(u * 15 + w * 2 + 1.2) + .12 * np.sin(w * 300) * .5, 0, 1), k, dos=1.0, us=(0, .2, .4, .6, .8, 1), vs=(0, .1, .2, .3, .4, .5, .6, .7, .78, .85, .93, 1))
    for i in range(7):                                       # anneaux
        y = y0 + 4 + (W - 8) * i / 6
        b = np.linspace(0, TAU, 17)
        o.append(mode(tube([(math.cos(w) * 7, y, zt + 6 + math.sin(w) * 8) for w in b], [1.1] * 17, 5, M["laiton"]), "img"))
    pique(o, [f(np.array(.5), np.array(.96)), (6, yc + 12, za - 8 + 14), (14, yc - 4, za - 26 + 14), (10, yc + 9, za - 44 + 14)], (1.8, 1.7, 1.6, .8), "filo", None, .5, 24, 6, 3, 4)
    rendre(o, "Bannerole%d" % v, (60, 130, 520), 1100, 1024, dist=960, cible=(0, 0, 245), touche=2.4, saillie=3.2, cache=False, az=-38, el=20)


def vasque():
    """Vasque a feu : pied de gres a trois griffes, coupe de bronze a bande d'email, braises et flammes. 130 x 130 x 190."""
    debut()
    g = rng(5200)
    o = []
    q = bloc(96, 96, 40, 5201, "gress", 15, 6, 1.7, 1.3)
    o += [mode(place(net(q, 30), (0, 0, -22)), "img"), bxc(-48, 48, -48, 48, SOL, 18, 5, "z", (0, 1), "gress")]
    tourne(o, [(36, 17), (37, 24), (30, 29), (21, 34), (16.5, 48), (15.5, 64), (19, 80), (26, 88), (27, 93), (20, 96), (.01, 96)], "gres", 10, seed=5202, bosse=1.6, pl=[(37, 17), (36.4, 25), (20, 36), (16, 60), (26.6, 87), (27, 94), (10, 97)], seg=70)
    for i in range(12):                                      # cannelures peintes du fut : entailles
        a = i * TAU / 12
        c, s = math.cos(a), math.sin(a)
        o.append(mode(tube([(c * 20, s * 20, 38), (c * 16.6, s * 16.6, 54), (c * 17.2, s * 17.2, 70), (c * 21.6, s * 21.6, 83)], [.5, 1.6, 1.6, .5], 5, M["gress"]), "img"))
    pr = [(.01, 92), (20, 93), (42, 101), (56, 114), (62, 128), (63, 137), (65, 140), (65, 145), (61, 147), (57, 144), (54, 136), (.01, 132)]
    q = tourne(o, pr, "bronze", 14, seed=5203, bosse=1.2, pl=[(20, 92), (43, 101), (58, 115), (63.4, 130), (65.6, 146), (56, 145), (53, 136), (.01, 133)], seg=110, cap=False)
    C, U_, W = [], [], []
    for i in range(2):
        for j in range(26):
            a = (j + .5 * i) * TAU / 26
            if g.random() < .10:
                continue
            C.append((math.cos(a) * 61.6, math.sin(a) * 61.6, 122 + i * 8.0))
            U_.append((-math.sin(a), math.cos(a), 0)); W.append(TAU * 61.6 / 26 - 1.6)
    o.append(mode(ecailles(C, U_, ZZ, W, 6.6, 3.0, 5204, "turq", jeu=.05, ch=.25, dev=.03), "img"))
    for i in range(3):                                       # griffes de bronze qui portent la coupe, anneaux
        a = i * TAU / 3 + .5
        c, s = math.cos(a), math.sin(a)
        K = [(c * 44, s * 44, 17), (c * 45, s * 45, 34), (c * 33, s * 33, 62), (c * 38, s * 38, 88), (c * 53, s * 53, 104), (c * 66, s * 66, 122), (c * 64, s * 64, 138)]
        pique(o, K, (8, 6, 4.6, 5, 5.4, 4, .8), "bronze", None, .5, 40, 9, 5, 7, (.4, .6), strie=.05)
        b = np.linspace(0, TAU, 21)
        e = a + TAU / 6
        o.append(mode(tube([(math.cos(e) * 65 + math.cos(e) * 1.5, math.sin(e) * 65 + math.sin(e) * 1.5, 128)] * 1 + [(math.cos(e) * (66 + 1.5) - math.sin(e) * math.sin(w) * 8, math.sin(e) * (66 + 1.5) + math.cos(e) * math.sin(w) * 8, 119 + math.cos(w) * 8) for w in b], [1.8] * 22, 6, M["ferm"]), "img"))
    M["braise"] = M["ambre"]
    lit_braises(o, 53, 135, 147, 5210, 54, (7, 13), lo=False)
    o.append(mode(lathe([(54, 138), (43, 147), (25, 151.5), (.01, 153)], 12, M["charbon"], smooth=False, cap=False), "lo"))
    for i in range(15):                                      # flammes : langues minces, couchees par le meme vent
        a = i * 2.39996
        r = 3 + 2.9 * i
        c, s = math.cos(a), math.sin(a)
        h = (47, 42, 45, 36, 40, 31, 35, 27, 32, 24, 28, 19, 23, 15, 18)[i]
        p = np.array((c * r, s * r, 141))
        pique(o, [p, p + (c * 4 - s * 2, s * 4 + c * 2, h * .32), p + (-s * 5 - 2, c * 5 + 5, h * .68), p + (-c * 2 - 5, -s * 2 + 11, h)], (3.4, 5.6 - i * .16, 2.9, .2), "craq", "ambre", .34, 20, 8, 4, 4, (.0, .85))
    rendre(o, "Vasque", (130, 130, 190), 1500, 1024, dist=430, cible=(0, 0, 84), touche=1.8, saillie=5.4, cache=False, az=-38, el=26)


def menhir(v):
    """Pierre levee cousue d'un fil : 0 griffe penchee, spirale. 1 pierre large, chas d'aiguille perce. 190 x 150 x 390."""
    debut()
    g = rng(5300 + v * 40)
    o = []
    k0 = 5300 + v * 40
    ep, La, h = ((148, 124, 384), (130, 134, 384))[v]
    V_ = Vol((-96, -92, -40), (96, 92, 394), 2.3)
    k = np.clip(V_.Z / h, 0, 1)
    dx = ((26 * k ** 2 - 10), (-6 * k))[v]
    X_, Y_ = V_.X - dx, V_.Y
    F = np.maximum(np.abs(X_) - ep / 2 * (1.10 - .50 * k ** 1.5), np.abs(Y_) - La / 2 * (1.06 - (.42, .22)[v] * k))
    F = np.maximum(F, V_.Z - h)
    F = np.maximum(F, KV.plan(V_, ((.35, .62, .70), (-.2, -.55, .80))[v], ((.70 * h + 18), (.80 * h + 26))[v]))
    F = np.maximum(F, KV.plan(V_, ((-.1, -.90, .42), (.1, .92, .38))[v], ((.42 * h + 34), (.38 * h + 44))[v]))
    for _ in range(13):
        q = np.array((g.choice((-1, 1)) * g.uniform(.3, 1), g.choice((-1, 1)) * g.uniform(.3, 1), g.uniform(-.05, .13)))
        q /= np.linalg.norm(q)
        c = np.array((0, 0, g.uniform(.05, .9) * h))
        z = c[2] / h
        F = np.maximum(F, KV.plan(V_, q, float(q @ c) + abs(q[0]) * ep / 2 * (1.10 - .50 * z) + abs(q[1]) * La / 2 * (1.06 - .3 * z) - ep * g.uniform(.05, .17)))
    if v == 1:                                               # chas d'aiguille, de part en part selon X
        F = np.maximum(F, 1 - np.sqrt(((V_.Y + 4) / 19) ** 2 + ((V_.Z - 268) / 50) ** 2) * 1.0) if False else np.maximum(F, 19 - np.sqrt((V_.Y + 4) ** 2 + (np.maximum(np.abs(V_.Z - 268) - 32, 0)) ** 2))
    p = KV.sculpte(V_, F, ("anc", "gress")[v], k0 + 1, 16000, 3.0, 30)
    b = bmesh.new()                                          # les grands plans gardent de longs triangles : on les recoupe avant de creuser les strates
    b.from_mesh(p.data)
    for _ in range(5):
        E = [e for e in b.edges if e.calc_length() > 6.5]
        if not E:
            break
        bmesh.ops.subdivide_edges(b, edges=E, cuts=1)
        bmesh.ops.triangulate(b, faces=[f for f in b.faces if len(f.verts) > 3])
    b.to_mesh(p.data)
    b.free()
    P = getV(p)
    lit = np.abs(fbm(np.stack([P[:, 0] / 60, P[:, 1] / 60, P[:, 2] / 11], 1), 3, k0 + 2))
    setV(p, P - getN(p) * (2.6 * np.exp(-(lit / .05) ** 2))[:, None])
    set_col(p, "tint", np.clip(.5 + .8 * fbm(P / (50, 50, 16), 3, k0 + 3), 0, 1).astype(np.float32))
    o.append(mode(net(p, 36), "peau"))
    pe = KV.Peau([p])

    def trait_(K, r, m="filb", fond=True, n=40):
        """Trait de lumiere au fond d'une gravure, plaque sur la pierre."""
        S = []
        for a in echine(K, n):
            v_ = (-math.copysign(1, a[0]), 0, 0) if abs(a[0]) > 100 else (0, -math.copysign(1, a[1]), 0)
            q, nn, _, _ = pe.t.ray_cast(tuple(a), v_)        # projete droit devant, le dessin ne se deforme pas
            if q is None:
                continue
            q, nn = np.asarray(q, float), np.asarray(nn, float)
            if not S or np.linalg.norm(q - S[-1][0]) > .8:   # deux points confondus font un tube sans normale
                S.append((q, nn))
        n = len(S)
        if n < 4:
            return
        if fond:
            o.append(mode(tube([a + b * .2 for a, b in S], [r * 2.1] * n, 6, M["void"]), "img"))
        o.append(mode(teinte(tube([a + b * r * 1.5 for a, b in S], r * np.interp(np.linspace(0, 1, n), [0, .1, .9, 1], [.3, 1, 1, .3]), 6, M[m]), .5), "img"))
    for sx in (-1, 1):                                       # gravures sur les deux grandes faces
        x = sx * 120
        if v == 0:
            b = np.linspace(0, 2.3 * TAU, 46)
            trait_([(x, 2 + math.cos(w) * (3 + w * 1.75), 178 + math.sin(w) * (3 + w * 1.9)) for w in b], 2.4, n=90)
            trait_([(x, 30, 178), (x, 34, 130), (x, 8, 92), (x, -14, 52)], 2.4)
            for i in range(4):
                trait_([(x, -30 + i * 5, 232 + i * 17), (x, 16 - i * 3, 238 + i * 17)], 1.8, n=16)
        else:
            t_ = np.linspace(0, TAU, 33)
            trait_([(x, -4 + math.cos(w) * 29, 268 + math.copysign(32, math.sin(w)) * (abs(math.sin(w)) > .05) + math.sin(w) * 29) for w in t_], 2.2, n=70)
    # Gros points de couture sur une fente de cote sud et nord
    for sy in (-1, 1):
        for i in range(5):
            z = 90 + i * 44
            trait_([(-26 + 6 * (i % 2), sy * 120, z - 9), (0, sy * 124, z), (26, sy * 120, z + 11)], 2.6, fond=False, n=18)
        trait_([(2, sy * 120, 66), (-5, sy * 120, 130), (6, sy * 120, 200), (0, sy * 120, 290)], 2.2, "void", False, 50)
    if v == 1:                                               # le fil passe dans le chas
        K = [(-88, -30, 6), (-80, -22, 90), (-73, -14, 180), (-60, -6, 241), (0, -4, 243), (58, -2, 241), (71, 10, 180), (80, 24, 90), (90, 38, 6)]
        cable(o, echine(K, 90), 3.6, k0 + 9, "filb", 3, 14, 5, .8, t=.55)
    for i in range(9):                                       # pierres de calage
        a = i * TAU / 9 + g.normal() * .2
        s = g.uniform(22, 38)
        rx, ry = 80, 62
        q = caillou(s * 1.2, s, s * .8, k0 + 10 + i, ("anc", "ancs", "limon")[i % 3] if v == 0 else ("gress", "gres", "gress")[i % 3], 14, 3)
        o.append(mode(place(q, (math.cos(a) * rx, math.sin(a) * ry, 2), tuple(g.uniform(-20, 20, 3))), "roc"))
    rendre(o, "Menhir%d" % v, (190, 150, 390), 1700, 1024, .72, dist=780, cible=(0, 0, 172), touche=3.0, maille=2.8, saillie=4.0, az=-34, el=22)


def gerbe():
    """Gerbe de ble dressee, serree d'un lien d'or. 150 x 150 x 170."""
    debut()
    g = rng(5500)
    o = []
    pr = [(.01, -20), (44, -20), (46, 0), (36, 36), (26, 66), (27, 78), (38, 98), (42, 104), (30, 108), (.01, 108)]
    S = echine([(r, 0, z) for r, z in pr], 60)
    q = lathe([(max(.01, p[0]), p[2]) for p in S], 120, M["paille"], cap=False)
    P = getV(q)
    a, r = np.arctan2(P[:, 1], P[:, 0]), np.hypot(P[:, 0], P[:, 1])
    f = np.abs(np.sin(a * 23 + .8 * np.sin(P[:, 2] * .05))) * .8 + np.abs(np.sin(a * 41 + 2)) * .5
    setV(q, P + np.stack([np.cos(a), np.sin(a), 0 * a], 1) * ((f - .5) * 4.4 * sstep(4, 20, r) + 4 * fbm(np.stack([np.cos(a) * 2, np.sin(a) * 2, P[:, 2] / 50], 1), 3, 5501))[:, None])
    set_col(q, "tint", np.clip(.05 + .62 * f + .2 * sstep(20, 0, P[:, 2]) * 0, 0, 1).astype(np.float32))
    o += [mode(q, "img"), mode(lathe([(52, -20), (51, 0), (39, 36), (28.5, 64), (29, 78), (43, 100), (58, 116), (55, 129), (40, 146), (20, 156), (.01, 159)], 16, M["paille"], smooth=False, cap=False), "lo")]
    q = lathe([(30, 80), (41, 101), (51, 115), (39, 135), (21, 147), (.01, 151)], 60, M["paille"], cap=False)      # fond sombre entre les epis
    o.append(mode(teinte(q, .0), "img"))

    def epi(p, n, l, lo, gros=1.35):
        """Epi de ble : grains en chevrons sur deux rangs, barbes fines."""
        n = n / np.linalg.norm(n)
        q = lathe([(.3, 0)] + [(2.35 * (1 - .55 * abs(2 * w - .8) ** 1.7) * (1.22 if i % 2 else .74), w * l) for i, w in enumerate(np.linspace(.06, .95, 17))] + [(.1, l)], 8, M["paille"])
        X = getV(q)
        b = np.arctan2(X[:, 1], X[:, 0])
        X[:, 2] += 1.2 * np.abs(np.cos(b)) * sstep(0, 3, X[:, 2])
        X[:, 0] *= 1.25
        X[:, :2] *= gros
        setV(q, X)
        set_col(q, "tint", np.clip(.42 + .5 * np.sin(X[:, 2] / l * 53) + g.uniform(-.15, .15), 0, 1).astype(np.float32))
        L = [mode(q, "img")]
        for j in range(5):
            b = j * TAU / 5 + g.normal() * .3
            z0 = l * (.35 + .13 * j)
            L.append(mode(teinte(tube([(math.cos(b) * 1.6, math.sin(b) * 1.6, z0), (math.cos(b) * 3.6, math.sin(b) * 3.6, z0 + l * .45)], [.34, .10], 3, M["paille"]), .95), "img"))
        if lo:
            L.append(mode(lathe([(2.6, -6), (4.4, l * .42), (.1, l * 1.08)], 4, M["paille"], smooth=False, cap=False), "lo"))
        rot = g.uniform(0, 180)
        o.extend(aligne(k, p, p + n) for k in [place(k, Z3, (0, 0, rot)) for k in L])
    def dome(k):
        return np.array((52 * k, 151 - 35 * k ** 2.2))
    for j, k in enumerate(np.linspace(.05, .97, 11)):        # dome d'epis couches en tuiles, du bord vers la pointe
        d = dome(k + .02) - dome(k - .02)
        d /= np.linalg.norm(d)
        nb = max(3, int(TAU * 52 * k / 5.6))
        for i in range(nb):
            a = (i + .5 * (j % 2)) * TAU / nb + g.normal() * .05
            c, s = math.cos(a), math.sin(a)
            fier = j > 1 and i % 5 == j % 5                  # un epi sur cinq se dresse : c'est lui qui fait la silhouette
            ph = (.75 if fier else .27 + .5 * max(0, .35 - k) / .35) + g.normal() * .07
            u = (d[0] * math.cos(ph) - d[1] * math.sin(ph), d[1] * math.cos(ph) + d[0] * math.sin(ph))
            r, z = dome(k)
            epi(np.array((c * r, s * r, z + 1.0)), np.array((c * u[0], s * u[0], u[1])) + g.normal(0, .05, 3), g.uniform(21, 28), fier)
    for i in range(44):                                      # epis couches qui debordent au-dessus du lien
        a = i * TAU / 44 + g.normal() * .06
        c, s = math.cos(a), math.sin(a)
        z = 112 - 7 * (i % 3)
        r = np.interp(z, [78, 102, 116], [29, 43, 53])
        n = np.array((c, s, .30 - .28 * (i % 3))) + g.normal(0, .08, 3)
        o.append(mode(teinte(tube(echine([(c * 27, s * 27, 80), (c * r * .92, s * r * .92, z - 9), (c * r, s * r, z)], 8), [1.1] * 8, 4, M["paille"]), g.uniform(.3, .8)), "img"))
        epi(np.array((c * r, s * r, z)), n, g.uniform(19, 25), i % 3 == 0)
    for i in range(46):                                      # pieds de tiges
        a = i * TAU / 46 + g.normal() * .05
        c, s = math.cos(a), math.sin(a)
        r0 = 45 + g.uniform(0, 8)
        o.append(mode(teinte(tube([(c * 32, s * 32, 44), (c * r0 * .9, s * r0 * .9, 14), (c * r0, s * r0, -4)], [1.5, 1.6, 1.5], 5, M["paille"]), g.uniform(.1, .8)), "img"))
        if i % 5 == 0:
            o.append(mode(boyau([(c * 34, s * 34, 38), (c * r0 * 1.05, s * r0 * 1.05, -6)], (3.4, 3.0), 3, "paille"), "lo"))
    for i in range(5):                                       # le lien
        z = 65 + i * 3.6
        b = np.linspace(0, TAU, 49)
        o.append(mode(teinte(tube(np.stack([np.cos(b) * (28.4 + 1.2 * math.sin(i)), np.sin(b) * (28.4 + 1.2 * math.sin(i)), z + 1.8 * np.sin(b * 2 + i)], 1), [2.5] * 49, 7, M["filo"]), .35 + .15 * (i % 3)), "img"))
    o.append(mode(lathe([(27, 61), (31.4, 64), (31.4, 80), (28, 83)], 12, M["filo"], smooth=False, cap=False), "lo"))
    for s in (-1, 1):
        fil(o, [(27, -14, 72), (34, -14 + s * 9, 82), (38, -14 + s * 17, 74), (34, -14 + s * 10, 64), (30, -14, 71)], 2.4, "filo", 4, .7)
        fil(o, [(30, -14, 71), (37, -14 + s * 5, 58), (40, -14 + s * 9, 38)], 2.3, "filo", 4, .7)
    rendre(o, "Gerbe", (150, 150, 170), 2600, 1024, dist=400, cible=(0, 0, 76), touche=1.6, saillie=8.5, cache=False, az=-38, el=28)


def rideaut():
    """Pan de rideau de theatre dechire, pendu a sa tringle, galon d'or. 60 x 640 x 520."""
    debut()
    g = rng(5600)
    o = []
    rondin(o, (0, -318, 498), (0, 318, 498), 15, 15, 5601, "poutre", 7, x=(1, 0, 0), cap=(True, True), rug=.8)
    for s in (-1, 1):
        tourne(o, [(8, 0), (13, 2), (13, 7), (7, 9), (10, 13), (.01, 15)], "laiton", 8, (0, s * 305, 498), (-90 * s, 0, 0), seed=5602, seg=22)
        rondin(o, (-7, s * 292, -22), (-7, s * 292, 506), 17, 17, 5604 + s, "poutre", 7, cap=(False, True), rug=1.0)
        pierre_(o, -29, 22, s * 292 - 26, s * 292 + 26, -22, 26, 5606 + s, "ancs", 5, 1.7, 1.3, 12, 12)
        bandage(o, (-7, s * 292, 40), (-7, s * 292, 54), 17, 17, 5608 + s, "laiton", (1, 0, 0), clous=False)
    # Bas du rideau : une grande dechirure en diagonale au milieu, deux accrocs
    yy = np.linspace(-282, 282, 57)
    bas = np.interp(yy, [-282, -205, -160, -110, -60, -20, 14, 40, 78, 130, 180, 226, 282], [8, 4, 60, 14, 96, 190, 330, 236, 270, 120, 150, 40, 10]) + 14 * np.sin(yy * .21) * (np.abs(yy) < 240) + g.normal(0, 7, 57)
    bas = np.maximum(bas, 4)

    def f(u, w):
        y = -282 + 564 * u
        zb = np.interp(y, yy, bas)
        z = 488 - (488 - zb) * w
        k = (488 - z) / 488
        pl = np.sin(y * .118 + .7 * np.sin(y * .021)) 
        x = 2 + (8.5 + 6 * k) * pl + 5 * k * np.sin(y * .02 + k * 3)
        x = x + 13 * np.clip(w - .75, 0, 1) * 4 * np.clip(zb / 330, 0, 1) * np.sin(y * .05 + 1) * .4
        return x, y + 5 * k * np.cos(y * .118) , z

    def k(u, w):
        y = -282 + 564 * u
        zb = np.interp(y, yy, bas)
        z = 488 - (488 - zb) * w
        gal = (np.abs(z - 34) < 4) | (np.abs(z - 47) < 1.8) | (np.abs(z - 455) < 4.5)
        m = np.abs(np.abs(np.mod(y / 47, 1) - .5) * 47 + np.abs(z - 66) * .9 - 16) < 2.4
        return (gal | m & (z < 92)).astype(int)
    us = np.r_[0, (np.arange(1, 24)) / 24, 1]
    pk = [0] + sorted({float(np.clip(x, .004, .996)) for x in ((np.array([y for y in np.linspace(-282, 282, 2257) if False]) + 282) / 564)}) + [1]
    y = np.linspace(-282, 282, 4000)
    pl = np.sin(y * .118 + .7 * np.sin(y * .021))
    ext = [i for i in range(1, 3999) if (pl[i] - pl[i - 1]) * (pl[i + 1] - pl[i]) <= 0]
    us = np.r_[0, [(y[i] + 282) / 564 for i in ext], 1]
    us = np.sort(np.r_[us, (us[1:] + us[:-1]) / 2])
    q = drap(o, f, ("pourp", "orv"), 560, 130, 5, 5, (1, 0, 0), lambda u, w: np.clip(.42 + .42 * np.sin((-282 + 564 * u) * .118 + .7 * np.sin((-282 + 564 * u) * .021)) + .12 * np.sin(u * 900), 0, 1), k, dos=1.6, us=us, vs=(0, .3, .62, .86, 1))
    for i in range(24):                                      # anneaux
        yb = -276 + i * 24
        b = np.linspace(0, TAU, 17)
        o.append(mode(tube([(math.cos(w) * 10.4, yb, 498 + math.sin(w) * 10.4) for w in b], [1.4] * 17, 5, M["laiton"]), "img"))
    for i in range(26):                                      # fils qui pendent du bord dechire
        yb = float(g.uniform(-190, 220))
        z = float(np.interp(yb, yy, bas)) + 5
        l = g.uniform(14, 52)
        x = float(f(np.array((yb + 282) / 564), np.array(1.0))[0])
        pique(o, [(x, yb, z), (x + 2, yb + g.normal() * 4, z - l * .5), (x + g.normal() * 4, yb + g.normal() * 6, max(2, z - l))], (1.3, 1.1, .5), "pourp" if i % 4 else "filo", None, .5, 10, 5, 3, 2, lo=i % 2 == 0)
    rendre(o, "RideauT", (60, 640, 520), 2600, 1024, dist=1050, cible=(0, 0, 235), touche=3.0, saillie=4.0, cache=False, az=-28, el=18)


def blocgel():
    """Gros bloc de glace taille a la scie, sangle de fer et anneau de halage, neige accrochee dessus. 240 x 200 x 170."""
    debut()
    g = rng(5700)
    o = []

    def glace_(w, d, h, seed, loc, r, couv):
        q = bloc(w, d, h, seed, "glac", 62, 9, 2.4, .8)
        for i in range(3):
            eclat(q, (g.choice((-1, 1)) * w / 2, g.choice((-1, 1)) * d / 2, h * g.uniform(.3, 1)), g.uniform(18, 34), seed + 10 + i)
        P = getV(q)
        fel = np.abs(fbm(P / 70 + seed, 3, seed + 3))
        fine = np.abs(fbm(P / 30 + seed, 3, seed + 5))
        veine = np.exp(-(fel / .016) ** 2)
        prof = sstep(0, h, P[:, 2])
        # neige : posee a plat, epaisse au milieu, elle deborde sur l'arete nord
        n_ = sstep(.02, .20, fbm(np.c_[P[:, :2] / 58, 0 * P[:, 0]] + seed, 3, seed + 6) + couv + .16 * sstep(0, d / 2, P[:, 1])) * sstep(h - 12, h - 3, P[:, 2])
        set_col(q, "tint", np.where(n_ > .4, .45 + .5 * n_, np.clip(.10 + .30 * prof + .80 * veine + .22 * np.exp(-(fine / .02) ** 2) + .22 * np.clip(fbm(P / 26, 3, seed + 4), -.4, 1), 0, 1)).astype(np.float32))
        setV(q, P - getN(q) * (1.2 * veine * (1 - n_))[:, None] + np.stack([0 * n_, 0 * n_, n_ * (4.5 + 2.4 * fbm(P / 17, 3, seed + 7))], 1))
        q.data.materials.append(M["neig"])
        F = np.array([p.vertices[:3] for p in q.data.polygons])
        q.data.polygons.foreach_set("material_index", (n_[F].mean(1) > .4).astype(np.int32))
        o.append(mode(place(net(q, 28), loc, r), "peau"))
        return q
    gros = glace_(196, 176, 172, 5701, (-14, 4, -24), (0, 0, 5), -.10)
    glace_(74, 112, 92, 5720, (82, -30, -22), (0, 4, -14), -.02)
    pe = KV.Peau([gros])
    for i in range(7):                                       # traits de scie : rainures claires sur le dessus et la face sud
        x = -92 + i * 26
        for K in ([(x, -78, 160), (x + 2, 10, 160), (x + 3, 84, 160)], [(x, -110, 138), (x + 5, -110, 84), (x + 8, -110, 40 + 9 * (i % 3))]):
            S = [pe.pres(tuple(k)) for k in echine(K, 14)]
            o.append(mode(tube([np.asarray(a) + np.asarray(b) * .25 for a, b in S], np.interp(np.linspace(0, 1, 14), [0, .2, .8, 1], [.2, .9, .7, .1]), 4, M["glacv"]), "img"))
    for x in (-58,):                                         # sangle de fer
        S = [(x + 6, -86.0, 34), (x + 4, -86.8, 70), (x + 2, -86.6, 118), (x + 1, -85.6, 145), (x, -76, 150.6), (x - 2, -30, 151), (x - 3, 20, 151), (x - 5, 82, 150.6), (x - 6, 92, 144), (x - 6, 94, 90), (x - 6, 94, 40)]
        q = latte(echine(S, 60), 15, 4, 5740, "ferm", (1, 0, 0), usure=1.2)
        o.append(mode(q, "img"))
        rivets(rv := [], [(x + 5, -89, z) for z in (44, 66, 88, 110, 132)], (0, -1, 0), 2.6, "laiton")
        rivets(rv, [(x - 1 - .03 * y, y, 153.2) for y in (-62, -40, 26, 48, 70)], (0, 0, 1), 2.6, "laiton")
        o += mode(rv, "img")
        o.append(mode(madrier((x - 12, -88.6, 34), (x + 24, -88.6, 34), 12, 6, 5741, "ferm", (0, 0, 1), usure=1.0), "img"))
        t_ = np.linspace(0, TAU, 25)
        o.append(mode(tube(np.stack([0 * t_ + x - 2, -6 + np.cos(t_) * 15, 160 + np.sin(t_) * 13], 1), [3.0] * 25, 8, M["ferm"]), "img"))
        b = np.arange(10) / 10 * TAU
        o.append(mode(tore([np.stack([x - 2 + e + 0 * b, -6 + np.cos(b) * (15 + r), 160 + np.sin(b) * (13 + r)], 1) for r, e in ((-3.2, 0), (0, 3.2), (3.2, 0), (0, -3.2))], "ferm"), "lo"))
    for i in range(13):                                      # eclats de glace au pied
        a = i * TAU / 13 + g.normal() * .15
        r = g.uniform(.94, 1.04)
        q = facettes(aiguille((math.cos(a) * 100 * r - 4, math.sin(a) * 86 * r, -8), g.uniform(7, 14), g.uniform(26, 54), 5760 + i, (math.cos(a) * .7, math.sin(a) * .7, 1), ("glac", "glacv", "glac")[i % 3], 5), 5760 + i)
        o += [mode(copy(q), "lo"), mode(q, "img")]
    rendre(o, "BlocGel", (240, 200, 170), 2100, 1024, dist=520, cible=(0, 0, 62), touche=2.6, maille=2.0, saillie=5.0, az=-40, el=32)


def fosse():
    """Bouche de lave froide : plaques de croute noire qui se chevauchent, fentes orange, bourrelet. 300 x 300 x 40."""
    debut()
    g = rng(5800)
    o = []

    def forme(r, a):
        """Hauteur du leger : bourrelet a 112, creux au milieu, bord fondu au sol."""
        lob = 1 + .07 * np.sin(a * 3 + 1) + .05 * np.sin(a * 5 + 2) + .03 * np.sin(a * 8)
        q = r / (150 * lob)
        return np.interp(q, [0, .35, .55, .70, .84, .94, 1.0, 1.1], [7, 9, 17, 30, 25, 10, -3, -16]) * (1 + .16 * np.sin(a * 4 + .6) + .10 * np.sin(a * 7)), lob
    n, m = 250, 640
    r, a = np.meshgrid(np.linspace(.3, 162, n), np.arange(m) / m * TAU, indexing="ij")
    x, y = np.cos(a) * r, np.sin(a) * r
    z, lob = forme(r, a)
    w = np.stack([x + 11 * fbm(np.stack([x / 40, y / 40, 0 * x], -1).reshape(-1, 3), 3, 5801).reshape(x.shape), y + 11 * fbm(np.stack([x / 40 + 9, y / 40, 0 * x], -1).reshape(-1, 3), 3, 5802).reshape(x.shape), 0 * x], -1).reshape(-1, 3)
    d1, d2, k = TB.cellules(w * (1, 1, 0), 34.0, 5803)
    d1, d2, k = d1.reshape(x.shape), d2.reshape(x.shape), k.reshape(x.shape)
    j = d2 - d1                                              # 0 au joint des plaques
    q_ = r / (150 * lob)
    larg = np.interp(q_, [0, .4, .7, .85, .95], [.115, .085, .050, .026, .0]) * (.35 + 1.3 * k)
    feu = j < larg
    cor = 1.1 * np.abs(np.sin((w[:, 0].reshape(x.shape) * np.cos(k * 6) + w[:, 1].reshape(x.shape) * np.sin(k * 6)) * .55))       # lave cordee
    h = 7.5 * np.clip((j - larg) / .20, 0, 1) ** .5 - 4.0 + (k - .5) * 5 + cor + 1.4 * fbm(np.stack([x / 9, y / 9, 0 * x], -1).reshape(-1, 3), 4, 5804).reshape(x.shape)
    h = np.where(feu, -5.5 + 1.2 * np.sin(x * .3) * np.sin(y * .27), h) * np.interp(q_, [0, .9, 1.05], [1, 1, .2])
    q = nappe(np.stack([x, y, z + h], -1), "lave", boucle=True, t=np.clip(np.where(feu, .02 + .75 * (1 - j / np.maximum(larg, .01)) * np.interp(q_, [0, .6, .95], [1, .75, .3]), .12 + .45 * k + .26 * cor), 0, 1))
    if getN(q)[:, 2].mean() < 0:
        q.data.flip_normals()
    q.data.materials.append(M["lavf"])
    q.data.polygons.foreach_set("material_index", feu[:-1].reshape(-1).astype(np.int32))
    o.append(mode(net(q, 40), "img"))
    nl = 22
    a = np.arange(nl) / nl * TAU
    R = np.array([0.01, 48, 80, 104, 124, 140, 152])
    X = []
    for r_ in R:
        z_, lb = forme(r_ * (1 + 0 * a), a)
        X.append(np.stack([np.cos(a) * r_ * (lb if r_ > 100 else 1), np.sin(a) * r_ * (lb if r_ > 100 else 1), forme(r_ * (lb if r_ > 100 else 1 + 0 * a), a)[0]], 1))
    q = nappe(np.array(X), "lave", boucle=True)
    if getN(q)[:, 2].mean() < 0:
        q.data.flip_normals()
    b = bmesh.new(); b.from_mesh(q.data); bmesh.ops.remove_doubles(b, verts=b.verts[:], dist=.05); b.to_mesh(q.data); b.free()
    o.append(mode(q, "lo"))
    for i in range(15):                                      # plaques soulevees et scories sur le bourrelet
        b = i * TAU / 15 + g.normal() * .14
        r_ = g.uniform(92, 128)
        zz = float(forme(np.array(r_), np.array(b))[0])
        s = g.uniform(17, 36)
        q = caillou(s * 1.3, s, s * .42, 5820 + i, "lave", 11, 3, .06)
        c = place(q, (math.cos(b) * r_, math.sin(b) * r_, zz + 1.5), (g.normal() * 9, -16 + g.normal() * 9, math.degrees(b)))
        o.append(mode(c, "roc"))
    rendre(o, "Fosse", (300, 300, 40), 1300, 1024, dist=590, cible=(0, 0, 8), touche=2.6, saillie=5.0, cache=False, az=-40, el=38)


ORDRE = ["RoseeO", "RoseeF", "CardonO", "CardonF", "Pilier", "PilierSol", "Passe", "Bobine", "Colis", "ColisR", "Piece", "Perle", "Carte", "AimantP", "MineP", "SoinP",
         "Meule", "Croissant", "Couteau", "LanceG", "Papillon", "Corbeau", "PotFeu", "Automate", "Ronce", "Comete", "Prisme", "Faucheuse", "Canon", "Fontaine", "Givrier",
         "Metier", "Porte", "Herse", "Tribune", "Public0", "Public1", "Public2", "Public3", "Echoppe0", "Echoppe1", "ForgeDons", "CoffreR", "Bannerole0", "Bannerole1",
         "Vasque", "Menhir0", "Menhir1", "Gerbe", "RideauT", "BlocGel", "Fosse"]


def planche(col=6):
    """Toutes les pieces finies : trois quarts, camera du jeu face et sud ; nom, cotes, triangles."""
    reset()
    T = json.load(open(MESURES))
    L = [n for n in ORDRE if n in T and os.path.exists(os.path.join(PREVIEW, "SM_E_%s.png" % n))]
    c, b = 220, 26
    lig = (len(L) + col - 1) // col
    W, H_ = col * (c * 2 + 6), lig * (c + b + 6)
    A = np.full((H_, W, 3), .055, np.float32)
    vm = Nodes("texte")
    e, out = vm.n("Emission"), vm.n("OutputMaterial")
    vm.l(e.outputs[0], out.inputs[0])
    for i, n in enumerate(L):
        a = lit_png(os.path.join(PREVIEW, "SM_E_%s.png" % n))
        a = np.concatenate([a[:440, :440], a[:440, 880:1320]], 1).reshape(220, 2, 440, 2, 3).mean((1, 3))
        x, y = (i % col) * (c * 2 + 6), H_ - (i // col + 1) * (c + b + 6)
        A[y + b:y + b + c, x:x + 2 * c] = a
        d = T[n]
        k = bpy.data.curves.new("t", "FONT")
        k.body = "%s   %d x %d x %d   %d tri" % (n, d["x"], d["y"], d["h"], d["tri"])
        k.size = 19
        q = bpy.data.objects.new("t", k)
        q.location = (x + 6, y + 8, 0)
        k.materials.append(vm.m)
        bpy.context.collection.objects.link(q)
    s = bpy.context.scene
    cam = bpy.data.objects.new("C", bpy.data.cameras.new("C"))
    s.collection.objects.link(cam)
    cam.data.type, cam.data.ortho_scale = "ORTHO", max(W, H_)
    cam.location = (W / 2, H_ / 2, 100)
    s.camera = cam
    s.render.resolution_x, s.render.resolution_y, s.cycles.samples = W, H_, 8
    s.render.filepath = os.path.join(PREVIEW, "_txt_e.png")
    bpy.ops.render.render(write_still=True)
    t = lit_png(os.path.join(PREVIEW, "_txt_e.png"))
    os.remove(os.path.join(PREVIEW, "_txt_e.png"))
    t = t / max(t.max(), 1e-3)
    save_png("planche_kit_epreuves", np.maximum(A, t * .92 * (t > .35)), folder=PREVIEW)
    log("planche", len(L), "pieces, manquent :", [n for n in ORDRE if n not in L])


USAGE = {
    "RoseeO": "fleur de rosee ouverte : elle soigne", "RoseeF": "la meme refermee et eteinte (meme pied, memes feuilles : on peut echanger les deux)", "CardonO": "chardon gonfle : il projette", "CardonF": "le meme, eclate, a plat",
    "Pilier": "colonne de gres prete a tomber, elle penche vers +X", "PilierSol": "la meme couchee en trois morceaux le long de X, pied vers -X", "Passe": "anneau de pierre cousu ; on entre par la face X, vide de 170 x 270", "Bobine": "ce que laisse un champion tombe",
    "Colis": "caisse a casser", "ColisR": "la grande caisse, laiton et violet", "Piece": "trois pieces trouees", "Perle": "perle taillee, blanche : le jeu la teinte", "Carte": "carte debout, dos brode des deux cotes (Y), tranche lumineuse", "AimantP": "aimant de forgeron", "MineP": "mine de laiton", "SoinP": "fiole rouge et or",
    "Meule": "arme : meule lancee a plat", "Croissant": "arme : lame de lune a plat, tranchant vers +X", "Couteau": "arme : couteau de lancer, pointe vers +X", "LanceG": "arme : lance de givre, pointe vers +X", "Papillon": "arme : papillon de nuit, tete vers +X", "Corbeau": "arme : corbeau en pique, bec vers +X", "PotFeu": "arme : pot a feu", "Automate": "arme : automate sur trois pattes, canon vers +X", "Ronce": "arme : gerbe de ronces qui sort du sol", "Comete": "arme : comete, tete vers +X, traine vers -X", "Prisme": "arme : prisme dans son anneau",
    "Faucheuse": "machine : moissonneuse de guerre, faux vers +X", "Canon": "machine : canon de siege, gueule vers +X", "Fontaine": "machine : fontaine des marais, trois lanternes", "Givrier": "machine : coeur de glace en cage",
    "Metier": "piece maitresse de la Lice, seize fils tendus, face vers +X", "Porte": "porte d'arene, passage selon X de 372 de large et 316 de haut sous la clef", "Herse": "rideau de fils rouges qui ferme la porte ; il se leve d'un bloc", "Tribune": "gradins vers +X, a repeter tous les 600 ; assises a 51, 99 et 147, a X = 64, -8 et -80",
    "Public0": "spectateur tasse sur ses genoux", "Public1": "spectateur au fanion leve", "Public2": "spectateur a la lanterne", "Public3": "spectateur large, chapeau conique de jonc", "Echoppe0": "echoppe des tissus et bobines, comptoir vers +X", "Echoppe1": "echoppe des armes et fioles, comptoir vers +X", "ForgeDons": "forge aux dons : foyer dore, soufflet, enclume", "CoffreR": "coffre aux reliques, lueur blanche",
    "Bannerole0": "mat a potence, etoffe d'equipe", "Bannerole1": "crosse de bois, etoffe d'equipe fendue", "Vasque": "vasque a feu", "Menhir0": "pierre levee a spirale", "Menhir1": "pierre levee percee d'un chas", "Gerbe": "gerbe de ble liee d'or", "RideauT": "rideau de theatre dechire", "BlocGel": "bloc de glace taille, sangle de fer et neige", "Fosse": "bouche de lave froide, presque plate",
}


def notice():
    """Ecrit Art/kit_epreuves.md depuis les mesures."""
    T = json.load(open(MESURES))
    A = ["# Kit des epreuves (Lice et Nuee)", "", "Fait par `Art/kit_epreuves.py`. Fichiers `Saved/Art/SM_E_<Nom>.mesh`, `T_E_<Nom>_C/_N/_M.png` (alpha de `_M` : lueur ; alpha de `_C` : couleur d'equipe, sur les deux Banneroles seulement).",
         "Repere : pivot au sol et au centre, face vers +X, le sud du jeu est +Y. X, Y et H en cm, mesures sur le modele leger. « Bas » : profondeur enterree ; 0 pour ce qui se ramasse, vole ou se deplace (pose juste sur z = 0).", "",
         "| Piece | X | Y | H | Bas | Triangles | Texture | Usage |", "|---|---|---|---|---|---|---|---|"]
    for n in ORDRE:
        if n in T:
            d = T[n]
            A.append("| `%s` | %d | %d | %d | %d | %d | %d | %s |" % (n, d["x"], d["y"], d["h"], d["bas"], d["tri"], d["res"], USAGE[n]))
    m = [n for n in ORDRE if n not in T]
    A += ["", "Pas encore faites : " + (", ".join(m) if m else "aucune") + ".", ""]
    open(os.path.join(ROOT, "Art", "kit_epreuves.md"), "w", encoding="utf-8").write("\n".join(A))
    log("notice", len(T), "pieces, manquent :", m)

def verif():
    """Noms employes mais inconnus dans ce fichier."""
    import builtins
    import re
    import types

    def noms(c):
        yield from c.co_names
        for k in c.co_consts:
            if isinstance(k, types.CodeType):
                yield from noms(k)
    G = globals()
    src = open(os.path.abspath(__file__), encoding="utf-8").read()
    for n, f in list(G.items()):
        if isinstance(f, types.FunctionType) and f.__code__.co_filename.endswith("kit_epreuves.py"):
            m = {q for q in noms(f.__code__) if q not in G and not hasattr(builtins, q) and not re.search(r"\.\s*%s\b" % q, src)}
            if m:
                log("INCONNUS dans", n, ":", m)
    debut()
    deb = src.index("# ================================================================== Outils de forme")
    log("mots absents des matieres :", sorted({w for w in re.findall(r'M\["([a-z0-9]{2,9})"\]', src[deb:])} - set(M)))

# ================================================================== Lancement
def lance(espace):
    import traceback
    A = sys.argv[sys.argv.index("--") + 1:]
    for w in A:                                              # "essai" et "cuire" basculent en cours de route
        if w in ("essai", "cuire"):
            ESSAI[0] = w == "essai"
            RANGS.clear()
            continue
        try:
            espace[w]() if w in espace else espace[w[:-1]](int(w[-1]))
        except Exception:
            log("ECHEC de", w)
            traceback.print_exc()
        if RANGS:                                            # une seule image pour toute la session
            m = max(q.shape[1] for q in RANGS)
            save_png("epreuves_essai" if ESSAI[0] else "epreuves_fini", np.concatenate([np.pad(q, ((0, 0), (0, m - q.shape[1]), (0, 0))) for q in RANGS[::-1]], 0), folder=PREVIEW)
    log("FINI")


if __name__ == "__main__":
    lance(globals())
