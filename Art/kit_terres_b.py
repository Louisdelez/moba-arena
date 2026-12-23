"""Kit des Terres Decousues, atelier 3 : nature et grottes. Filons, choses a ramasser, cultures, labours, grottes, lieux.

Lancer : pool.ps1 -Max 1 'kit_terres_b:gfer0 gfer1'      (gfer0 essai : apercu rapide sans cuisson)
         pool.ps1 -Max 1 'kit_terres_b:ligne GFer0 GFer1 ...'     (pieces finies, cote a cote, a la vraie camera du jeu)
Repere : pivot au sol, au centre des cases occupees, face vers +X, pied enterre de 6 seulement (sols plats).
Sud du jeu (vers la camera) = -Y dans Blender : l'export inverse Y.
Deux sortes de pieces :
  cuites  : modele detaille projete sur un leger (outils de kit_ile_a : modes peau / fin / img / lo) ; textures T_S_<Nom>_C/_N/_M
  peintes : plantes peintes par sommet, vent dans l'alpha (comme les roseaux) ; pas de texture
"""
import json
import math
import os
import struct
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import kit_cratere as KC
import kit_ile_a as KA
import kit_ile_b as KB
import kit_val as KV
from kit_cratere import YY, ZZ, ecailles
from kit_ile_a import cable as _cable
from kit_ile_a import allegee, boyau, cable, fil, mode, nappe, rdp, repart, repere, tris
from kit_ile_b import Sommets, polaire
from kit_pont import aiguille, enveloppe
from kit_val import *
import bmesh
import bpy
import mathutils
import numpy as np
from sdf import ell, limb, smin

SOL = -6.0
RANGS = []                                                   # apercus de la session, mis en planche a la fin
MESURES = os.path.join(OUT, "kit_terres_b.json")


# ================================================================== Matieres
def mats():
    KA.mats()
    Q = U.M
    pi = dict(edge=1.35, cavity=.95, ao=16, bump=.5, bump_scale=.22)
    cr = dict(edge=1.7, cavity=.5, ao=12, bump=.12, cool=0, genre=None)
    # Roches
    Q["rn"] = paint("pierre_terres", (.036, .035, .046), (.104, .100, .114), (.232, .220, .222), .035, .84, tint=.8, moss=.08, **pi)
    Q["rns"] = paint("pierre_terres_sombre", (.020, .020, .029), (.058, .056, .069), (.140, .134, .142), .035, .85, tint=.8, moss=.04, **pi)
    Q["gris"] = paint("pierre_claire", (.092, .088, .090), (.245, .232, .222), (.450, .428, .395), .035, .84, tint=.8, moss=.22, **pi)
    Q["frais"] = paint("pierre_fraiche", (.190, .180, .170), (.400, .380, .350), (.620, .595, .550), .05, .80, tint=.6, **pi)
    Q["silex"] = paint("silex", (.030, .022, .017), (.105, .074, .050), (.300, .225, .150), .06, .32, tint=1.2, **cr)
    # Minerais
    Q["houil"] = paint("houille", (.0022, .0024, .0036), (.0062, .0068, .0095), (.026, .029, .038), .07, .30, tint=1.3, streak=(1, 1, .10), **{**cr, "edge": 2.2, "bump": .5})
    Q["vdg"] = paint("patine", (.006, .062, .054), (.026, .225, .180), (.200, .580, .440), .06, .80, tint=1.5, **{**cr, "edge": 1.2, "cavity": .9, "bump": .5})
    Q["cuor"] = paint("cuivre_natif", (.240, .062, .014), (.700, .225, .055), (1.0, .520, .200), .06, .34, .55, tint=1.0, **{**cr, "edge": 1.5, "bump": .3})
    Q["rouil"] = paint("croute_fer", (.075, .017, .007), (.270, .070, .020), (.520, .190, .062), .06, .93, tint=1.2, **{**cr, "edge": 1.0, "cavity": .95, "bump": .7})
    Q["acier"] = paint("fer_brut", (.036, .050, .080), (.130, .175, .255), (.400, .490, .620), .05, .34, .65, tint=1.2, **{**cr, "edge": 1.9, "bump": .25})
    Q["lunar"] = paint("lunargent", (.230, .275, .360), (.560, .640, .760), (.930, .965, 1.0), .05, .26, .45, tint=.9, **{**cr, "edge": 1.4})
    Q["lunev"] = paint("lueur_lune", (.200, .420, .880), (.500, .760, 1.0), (.900, .980, 1.0), .05, .3, tint=.8, emis=.62, edge=.6, cavity=.3, ao=5, cool=0, genre=None)
    Q["etom"] = paint("etoilite", (.420, .250, .070), (.860, .640, .280), (1.0, .930, .660), .05, .28, .40, tint=1.0, **{**cr, "edge": 1.8})
    Q["etov"] = paint("lueur_etoile", (.950, .560, .120), (1.0, .840, .400), (1.0, .975, .800), .05, .3, tint=.9, emis=.70, edge=.6, cavity=.3, ao=5, cool=0, genre=None)
    Q["rubis"] = paint("cristal_rubis", (.018, .0002, .002), (.100, .0006, .005), (.310, .006, .013), .03, .14, tint=2.2, emis=.05, **{**cr, "edge": .8})
    Q["agate"] = paint("agate", (.060, .012, .020), (.330, .175, .165), (.700, .580, .510), .05, .4, tint=3.4, **{**cr, "edge": .8})
    Q["agats"] = paint("agate_sombre", (.120, .020, .040), (.300, .070, .095), (.520, .200, .210), .05, .4, tint=1.0, **cr)
    Q["cri"] = paint("cristal_essence", (.050, .006, .230), (.180, .034, .560), (.440, .170, .900), .022, .16, tint=1.6, emis=.30, **cr)
    Q["crin"] = paint("cristal_essence_sombre", (.036, .012, .150), (.130, .046, .380), (.400, .210, .720), .022, .20, tint=1.1, emis=.12, **cr)
    Q["arg"] = paint("argile", (.165, .064, .030), (.430, .195, .092), (.660, .365, .195), .045, .62, tint=1.1, edge=.8, cavity=.95, ao=16, bump=.35, bump_scale=.3, genre=None)
    Q["argm"] = paint("argile_mouillee", (.078, .030, .016), (.215, .092, .045), (.390, .195, .105), .045, .58, tint=1.0, edge=.9, cavity=.95, ao=14, bump=.2, bump_scale=.3, genre=None)
    Q["argb"] = paint("terre_argile", (.040, .026, .019), (.112, .072, .050), (.225, .152, .104), .05, .93, tint=1.1, edge=1.1, cavity=.95, ao=14, bump=.7, moss=.20, bump_scale=.4, genre=None)
    Q["sable"] = paint("sable", (.250, .165, .085), (.500, .365, .205), (.720, .570, .360), .04, .92, tint=.9, edge=.6, cavity=.9, ao=16, bump=.7, bump_scale=.9, genre=None)
    # Bois mort, champignons
    Q["bmort"] = paint("bois_mort", (.058, .046, .040), (.176, .148, .128), (.385, .340, .295), .05, .9, tint=.9, streak=(1, 1, .12), edge=1.3, cavity=.95, ao=12, bump=.6, bump_scale=.4)
    Q["ecor"] = paint("racine_ecorce", (.034, .025, .020), (.110, .082, .064), (.250, .198, .152), .05, .88, tint=.8, edge=1.3, cavity=.95, ao=14, bump=.6, moss=.35, bump_scale=.4)
    Q["chap"] = paint("chapeau_brun", (.058, .019, .009), (.205, .074, .028), (.480, .235, .100), .05, .66, tint=1.4, edge=1.0, cavity=.8, ao=8, bump=.2)
    Q["aub"] = paint("bois_aubier", (.150, .088, .044), (.360, .235, .125), (.590, .430, .265), .05, .85, tint=1.6, edge=1.0, cavity=.95, ao=10, bump=.4, bump_scale=.4)
    Q["tsec"] = paint("terre_seche", (.052, .034, .023), (.118, .080, .053), (.225, .162, .110), .06, .96, tint=1.5, edge=1.1, cavity=.95, ao=8, bump=.7, bump_scale=.5, genre=None)
    Q["thum"] = paint("terre_humide", (.013, .008, .006), (.038, .024, .017), (.092, .060, .043), .06, .52, tint=1.5, edge=1.2, cavity=.95, ao=8, bump=.6, bump_scale=.5, genre=None)
    Q["flaq"] = paint("flaque", (.006, .006, .007), (.012, .011, .012), (.022, .021, .022), .03, .07, edge=.2, cavity=.4, ao=5, bump=0, cool=0, genre=None)
    Q["noir2"] = paint("ombre_terres", (.004, .003, .003), (.009, .007, .006), (.018, .014, .012), .05, .95, edge=.2, cavity=.3, ao=5, cool=0, genre=None)
    Q["rnm"] = paint("pierre_mousse", (.036, .035, .044), (.112, .108, .116), (.245, .232, .226), .035, .84, tint=.8, moss=.62, **pi)
    Q["noire"] = paint("pierre_noire", (.012, .012, .020), (.040, .040, .054), (.112, .112, .138), .035, .72, tint=.9, moss=0, **{**pi, "edge": 1.7})
    Q["noirc"] = paint("pierre_noire_claire", (.020, .019, .027), (.062, .060, .074), (.152, .148, .166), .035, .74, tint=.9, moss=0, **{**pi, "edge": 1.6})
    Q["jour"] = paint("lueur_jour", (.250, .400, .470), (.560, .680, .640), (.920, .900, .700), .02, .5, tint=2.2, emis=.50, edge=.2, cavity=.1, ao=4, cool=0, genre=None)
    Q["soleil"] = paint("lueur_pierre", (.150, .135, .110), (.360, .335, .270), (.620, .580, .460), .035, .8, tint=.9, emis=.04, edge=1.2, cavity=.95, ao=12, bump=.5, bump_scale=.22, cool=0, genre=None)
    Q["herbe"] = paint("herbe_grotte", (.018, .036, .010), (.075, .130, .030), (.210, .290, .080), .06, .8, tint=1.4, edge=.6, cavity=.8, ao=8, genre=None)
    Q["froid"] = paint("lueur_froide", (.002, .004, .007), (.020, .130, .190), (.260, .720, .840), .05, .5, tint=2.6, emis=.50, edge=.2, cavity=.2, ao=4, cool=0, genre=None)
    Q["abime"] = paint("abime", (.004, .012, .020), (.010, .036, .054), (.020, .080, .110), .03, .6, tint=1.6, emis=.10, edge=.2, cavity=.2, ao=4, cool=0, genre=None)
    Q["calcit"] = paint("pierre_calcite", (.090, .084, .086), (.290, .275, .256), (.600, .575, .520), .035, .34, tint=1.8, **{**pi, "edge": 1.2})
    Q["lumc"] = paint("chapeau_lum", (.006, .020, .034), (.018, .100, .135), (.085, .360, .370), .05, .5, tint=1.6, emis=.10, edge=.8, cavity=.6, ao=8, cool=0, genre=None)
    Q["luml"] = paint("lueur_lames", (.050, .380, .360), (.180, .740, .660), (.620, 1.0, .880), .05, .5, tint=1.0, emis=.55, edge=.4, cavity=.5, ao=4, cool=0, genre=None)
    Q["lumg"] = paint("lueur_gouttes", (.160, .640, .580), (.400, .900, .800), (.800, 1.0, .940), .05, .4, tint=.8, emis=.60, edge=.3, cavity=.2, ao=3, cool=0, genre=None)
    Q["lump"] = paint("pied_lum", (.060, .058, .084), (.165, .165, .215), (.340, .360, .420), .08, .7, tint=.8, streak=(1, 1, .2), edge=.9, cavity=.95, ao=9, bump=.3)
    Q["ossu"] = paint("os_vieux", (.095, .072, .048), (.300, .245, .172), (.560, .490, .370), .045, .70, tint=.8, edge=1.3, cavity=.95, ao=14, bump=.5, moss=.10, bump_scale=.3)
    Q["terreg"] = paint("terre_grasse", (.032, .023, .017), (.092, .069, .050), (.188, .148, .108), .05, .95, tint=1.0, edge=1.1, cavity=.95, ao=14, bump=.7, moss=.55, bump_scale=.4, genre=None)
    Q["papier2"] = paint("tissu_clair", (.150, .120, .085), (.330, .285, .215), (.540, .480, .380), .05, .9, tint=.8, edge=.8, cavity=.95, ao=10, bump=.5, bump_scale=.6, genre=None)
    Q["envers2"] = paint("lueur_envers", (.004, .003, .010), (.042, .016, .150), (.380, .200, .900), .04, .5, tint=2.2, emis=.45, edge=.2, cavity=.2, ao=4, cool=0, genre=None)
    Q["sceau"] = paint("lueur_sceau", (.300, .110, .015), (.780, .380, .070), (1.0, .760, .320), .04, .4, tint=.6, emis=.45, edge=.3, cavity=.2, ao=4, cool=0, genre=None)
    Q["paille"] = paint("paille", (.180, .115, .045), (.400, .285, .125), (.640, .500, .260), .08, .85, tint=1.0, edge=.8, cavity=.8, ao=4, genre=None)
    Q["pied"] = paint("chapeau_pied", (.240, .175, .115), (.500, .400, .290), (.740, .640, .500), .08, .75, tint=.6, streak=(1, 1, .2), edge=.8, cavity=.9, ao=8, bump=.3)
    synchro()


def debut():
    reset()
    mats()


# ================================================================== Livraison des pieces cuites
def terre():
    """Sol sombre pour les apercus : terre et herbe rase."""
    k = Nodes("sol_apercu")
    c = k.mix(k.ramp(k.noise(.012, 6), .40, .60), (.040, .034, .028), (.050, .062, .026))
    c = k.mix(k.ramp(k.noise(.11, 5, seed=3), .45, .70), c, (.095, .082, .062))
    bs, out = k.n("BsdfPrincipled"), k.n("OutputMaterial")
    k.l(c, bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = .95
    k.l(bs.outputs[0], out.inputs[0])
    o = mesh("sol", [(-4000, -4000, 0), (4000, -4000, 0), (4000, 4000, 0), (-4000, 4000, 0)], [(0, 1, 2, 3)], k.m, False)
    return o


def lit_png(p):
    i = bpy.data.images.load(p)
    i.colorspace_settings.name = "Non-Color"
    a = pixels(i)[:, :, :3].copy()
    bpy.data.images.remove(i)
    return a


def vue(nom, cible, dist, az, el, px=440, **k):
    preview("_t_" + nom, cible, dist, az=az, el=el, samples=24, res=(px, px), **k)
    p = os.path.join(PREVIEW, "_t_" + nom + ".png")
    a = lit_png(p)
    os.remove(p)
    return a


def rang(nm, vues):
    """Les vues d'une piece dans une seule image."""
    a = np.concatenate(vues, 1)
    save_png(nm, a, folder=PREVIEW)
    RANGS.append(a)


def note(nom, d):
    """Mesures gardees pour la notice."""
    T = json.load(open(MESURES)) if os.path.exists(MESURES) else {}
    T[nom] = d
    json.dump(T, open(MESURES, "w"), indent=0, sort_keys=True)


def zone(q, f, mat):
    """Autre matiere la ou f(centres des faces) est vrai."""
    me = q.data
    c, mi = np.empty(len(me.polygons) * 3, np.float32), np.empty(len(me.polygons), np.int32)
    me.polygons.foreach_get("center", c)
    me.polygons.foreach_get("material_index", mi)
    me.materials.append(M[mat])
    mi[np.asarray(f(c.reshape(-1, 3)), bool)] = len(me.materials) - 1
    me.polygons.foreach_set("material_index", mi)
    return q


def rase(o, z=SOL):
    """Coupe net tout ce qui descend sous z."""
    b = bmesh.new()
    b.from_mesh(o.data)
    bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], dist=1e-4, plane_co=(0, 0, z), plane_no=(0, 0, 1), clear_inner=True)
    b.to_mesh(o.data)
    b.free()
    return o


def coque(q, n):
    """Leger d'un rocher : enveloppe de ses points, pied ecrase au sol, reduite a n triangles."""
    P = getV(q).copy()
    P[:, 2] = np.maximum(P[:, 2], SOL - 1.5)
    k = max(1, len(P) // 6000)
    c = enveloppe(P[::k], "rn")
    return net(KA.reduire(c, max(12, n)), 38)


def livre(o, nom, cotes, budget, res=1024, part=.6, maille=None, saillie=None, cale=True, dist=None, cible=None, az=-60, az2=-90, el=30, touche=None, serre=1.0, cache=True, ilot=None, miettes=90, gros=1.0, apres=None, uv=False):
    """Assemble, cale dans les cotes, fabrique le leger, cuit, exporte SM_S_<Nom>, une image d'apercu (trois quarts, jeu, argile). part : budget de la peau."""
    nm = "SM_S_" + nom
    G = {k: [] for k in ("peau", "fin", "img", "masse", "lo", "roc")}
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
    X, Y, H_ = cotes
    P = np.concatenate([getV(q) for k in ("peau", "fin", "lo", "roc") for q in G[k]])
    v = P[P[:, 2] > -1]
    a, z = v.min(0), v.max(0)
    log(nm, "brut X %.0f..%.0f Y %.0f..%.0f H %.0f" % (a[0], z[0], a[1], z[1], z[2]), "cotes", cotes, sum(tris(q) for k in ("peau", "fin", "img", "roc") for q in G[k]), "triangles detailles", {k: len(q) for k, q in G.items()})
    if cale:
        c = (a + z) / 2 * (1, 1, 0)
        k = np.array((X / (z[0] - a[0]), Y / (z[1] - a[1]), H_ / z[2]))
        if k.min() < .90 or k.max() > 1.10:
            log("ATTENTION calage", k.round(3))
        for q in tout:
            setV(q, (getV(q) - c) * k)
    dim = max(cotes)
    h = maille or float(np.clip(dim / 110, .5, 3.2))
    L = []
    n_lo = sum(tris(q) for q in G["lo"])
    reste = max(60, budget - n_lo)
    sep = G["fin"] + G["roc"]
    n_peau = reste * (part if sep else 1.0) if G["peau"] or G["masse"] else 0
    if sep:
        w = np.array([KA.aire(q) ** .62 * q.get("poids", 1.0) for q in sep])
        nf = np.maximum(w / w.sum() * (reste - n_peau) * 1.12, 8)
        L += [(coque if q.get("m") == "roc" else allegee)(q, float(k)) for q, k in zip(sep, nf)]
    if n_peau:
        src = KA.fusion(G["peau"] + G["masse"])
        L.append(KA.tendre(src, n_peau * 1.12, h, SOL - 1.3 * h - 1.5, serre, miettes))
        bpy.data.objects.remove(src)
    L += [copy(q) for q in G["lo"]]
    for q in L:
        q.data.materials.clear()
        for k in list(q.data.color_attributes):
            q.data.color_attributes.remove(k)
    lo = rase(join(L, nm))
    if cache:
        KA.voir(lo)
    log("leger :", tris(lo), "triangles, dont a la main", n_lo)
    for q in G["masse"] + G["lo"]:
        bpy.data.objects.remove(q)
    hi = join(G["peau"] + G["fin"] + G["img"] + G["roc"], nm + "_hi")
    dist = dist or (dim * 1.95 + 40) * gros
    cible = cible or (0, 0, H_ * .42)
    s = terre()
    lo.hide_render = True
    if ESSAI[0]:
        A = [vue(nm, cible, dist, az, el), vue(nm, cible, dist, az2, 56)]
        lo.hide_render, hi.hide_render = False, True
        lo.data.materials.clear()
        lo.data.materials.append(paint("argile_", (.2, .2, .21), (.3, .3, .31), (.4, .4, .4), edge=.0, ao=6, genre=None))
        rang(nm + "_essai", A + [vue(nm, cible, dist, az2, 56)])
        for q in (hi, lo, s):
            bpy.data.objects.remove(q)
        return
    s.hide_render = True
    lo.hide_render = False
    bpy.data.objects.remove(s)
    if not uv:
        unwrap(lo, 62, ilot or (.003 if res >= 2048 else .005 if res >= 1024 else .008))
    KA.cuit(hi, lo, nm[3:], res, touche=touche or float(np.clip(dim * .012, .7, 6)), saillie=saillie or max(2.4, h * 1.3))
    if apres:
        apres(nm[3:], lo)
    bpy.data.objects.remove(hi)
    P = getV(lo)
    v = P[P[:, 2] > -1]
    m = np.ptp(v, axis=0)
    log("COTES %s : %.0f x %.0f x %.0f (X x Y x H) bas %.0f, %d triangles" % (nom, m[0], m[1], P[:, 2].max(), P[:, 2].min(), tris(lo)))
    note(nom, dict(x=round(float(m[0])), y=round(float(m[1])), h=round(float(P[:, 2].max())), bas=round(float(P[:, 2].min())), tri=tris(lo), res=res, vc=0))
    export(lo, nm)
    s = terre()
    rang(nm, [vue(nm, cible, dist, az, el), vue(nm, cible, dist, az2, 56), vue(nm, cible, dist, az + 180, 40)])
    bpy.data.objects.remove(s)
    bpy.data.objects.remove(lo)


def plante(nom, parts, z, dist, haut=.6, az2=-90, case=54.0):
    """Plante peinte par sommet : parts = [(V, F, C, A[, haut])] ; haut : part de la normale tournee vers le ciel."""
    nm = "SM_S_" + nom
    vm = vc_mat()
    obs, ks = [], []
    for p in parts:
        V, F, C, A = p[:4]
        q = mesh("p", V, F, vm)
        vcol(q, C, A)
        obs.append(q)
        ks.append(np.full(len(V), p[4] if len(p) > 4 else haut))
    o = join(obs, nm)
    P = getV(o)
    P[:, 2] = np.maximum(P[:, 2], SOL)
    if nom[:-1] in ("Ble", "Carotte", "Courge", "Lin"):      # cultures : posees a z = 0, elles sortent des cretes du labour (6 de haut)
        P[:, 2] += 5
    if case:                                                 # rien ne sort de la case : les bouts sont rabattus en douceur
        b = case - 11
        for i in (0, 1):
            e = np.abs(P[:, i]) - b
            P[:, i] = np.where(e > 0, np.sign(P[:, i]) * (b + 11 * np.tanh(e / 13)), P[:, i])
    setV(o, P)
    k = np.concatenate(ks)[:, None]
    Nn = getN(o) * (1 - k) + np.array([0, 0, 1]) * k
    Nn /= np.linalg.norm(Nn, axis=1)[:, None] + 1e-9
    v = P[P[:, 2] > -1]
    m = np.ptp(v, axis=0)
    log("COTES %s : %.0f x %.0f x %.0f (X x Y x H) bas %.0f, %d triangles [sommets]" % (nom, m[0], m[1], P[:, 2].max(), P[:, 2].min(), tris(o)), "x %.0f..%.0f y %.0f..%.0f" % (v[:, 0].min(), v[:, 0].max(), v[:, 1].min(), v[:, 1].max()))
    if not ESSAI[0]:
        export(o, nm, get_col(o, "col"), Nn)
        note(nom, dict(x=round(float(m[0])), y=round(float(m[1])), h=round(float(P[:, 2].max())), bas=round(float(P[:, 2].min())), tri=tris(o), res=0, vc=1))
    s = terre()
    c = (0, 0, z)
    rang(nm + ("_essai" if ESSAI[0] else ""), [vue(nm, c, dist, -60, 30), vue(nm, c, dist, az2, 56), vue(nm, c, 1400, az2, 56, fov=22)])
    bpy.data.objects.remove(s)
    bpy.data.objects.remove(o)


# ================================================================== Outils de forme
def roc(w, d, h, seed, mat="rn", cuts=15, lo=.42, hi=.86, sub=5, rug=1.0, soft=.012, plat=0.0, morsures=2):
    """Rocher casse en grands plans francs, aretes vives, quelques morsures ; centre en (0, 0, 0)."""
    g = rng(seed)
    q = ico(sub, M[mat], "roc")
    P = getV(q)
    P = P * (1 + .24 * fbm(P * 1.2 + seed % 97 * 3.1, 2, seed))[:, None]
    P = chiseled(P, g, cuts, lo, hi, soft, plat)
    P /= np.abs(P).max(0)
    S = np.array((w, d, h)) * .5
    P = P * S
    m = float(S.min()) * 2
    setV(q, P)
    P = P + getN(q) * (fbm(P / (m * .28) + seed % 89, 4, seed + 1) * m * .030 * rug - np.clip(fbm(P / (m * .55) + 9, 3, seed + 9, ridged=True) - .62, 0, 1) * m * .16 * rug)[:, None]
    setV(q, P)
    for i in range(morsures):
        k = P[int(g.integers(len(P)))]
        eclat(q, k * 1.10, m * g.uniform(.12, .24), seed * 5 + i)
    return mode(teinte(net(q, 26), float(g.uniform(.1, .9))), "roc")


def dalle(w, d, h, seed, mat="rn", n=17, cuts=11):
    """Banc de roche litee (kit_val.banc)."""
    return mode(banc(w, d, h, seed, mat, n, cuts), "roc")


def pose1(o, q, loc=(0, 0, 0), r=(0, 0, 0), s=1.0, m=None):
    if m:
        mode(q, m)
    o.append(place(q, loc, r, s))
    return o[-1]


def dur(o, q):
    """Piece a facettes franches : telle quelle dans la texture et dans le maillage."""
    c = copy(q)
    o += [mode(q, "img"), mode(c, "lo")]
    return q


def cellules(P, r, seed):
    """Bruit cellulaire : distances aux deux germes les plus proches (en r) et hasard du premier."""
    P = np.asarray(P, np.float64) / r + seed * 7.31
    I = np.floor(P).astype(np.int64)
    d1, d2, k1 = np.full(len(P), 9.0), np.full(len(P), 9.0), np.zeros(len(P))
    for a in range(-1, 2):
        for b in range(-1, 2):
            for c in range(-1, 2):
                J = I + (a, b, c)
                h = (J[:, 0] * 73856093 ^ J[:, 1] * 19349663 ^ J[:, 2] * 83492791 ^ seed * 2654435) & 0x7FFFFFFF
                R = np.stack([((h * m) % 100003) / 100003.0 for m in (16807, 48271, 69621, 40692)], 1)
                d = np.linalg.norm(J + .12 + .76 * R[:, :3] - P, axis=1)
                m = d < d1
                d2 = np.where(m, d1, np.minimum(d2, d))
                k1 = np.where(m, R[:, 3], k1)
                d1 = np.where(m, d, d1)
    return d1, d2, k1


def croute(q, masque, r, h, seed, mat, bord=None):
    """Croute minerale en grains soudes sur une roche : masque(P) de 0 a 1, r taille des grains, h epaisseur."""
    P, N_ = getV(q), getN(q)
    m = np.clip(masque(P), 0, 1)
    d1, d2, k = cellules(P, r, seed)
    e1, e2, k2 = cellules(P, r * .46, seed + 5)
    dome = np.sqrt(np.clip(1 - (d1 / .78) ** 2, 0, 1)) * (.45 + .85 * k) + .34 * np.sqrt(np.clip(1 - (e1 / .8) ** 2, 0, 1)) * (.5 + .7 * k2)
    t = np.clip(.10 + .55 * dome + .30 * (k - .5) + .25 * fbm(P / 26, 3, seed), 0, 1)
    setV(q, P + N_ * (sstep(.10, .55, m) * h * (.30 + dome))[:, None])
    set_col(q, "tint", t.astype(np.float32))
    zone(q, lambda C: masque(C) > .22, mat)
    if bord:
        zone(q, lambda C: (masque(C) > .02) & (masque(C) <= .22), bord)
    return net(q, 40)


def use(q, amp=.5, pas=2.6, seed=0, tache=None, mat=None, coins=1.0):
    """Double detaille d'une piece a facettes : grain, aretes ebrechees, taches d'une autre matiere."""
    L = float(np.ptp(getV(q), axis=0).max())
    n = int(np.clip(math.ceil(math.log2(max(2, L * .55 / pas))), 2, 5))
    b = bmesh.new()
    b.from_mesh(q.data)
    bmesh.ops.triangulate(b, faces=b.faces[:])
    vifs = [e for e in b.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > .35]
    A = np.array([[v.co[:] for v in e.verts] for e in vifs]) if vifs else np.zeros((0, 2, 3))
    b.free()
    apply_mod(q, "SUBSURF", levels=n, render_levels=n, subdivision_type="SIMPLE")
    P, N_ = getV(q), getN(q)
    d = np.full(len(P), 1e9)
    for a, z in A:
        u = z - a
        t = np.clip((P - a) @ u / (u @ u + 1e-9), 0, 1)
        d = np.minimum(d, np.linalg.norm(P - a - t[:, None] * u, axis=1))
    w = pas * 1.5
    mord = np.clip(1 - d / w, 0, 1) * np.clip(fbm(P / (pas * 3.4) + seed, 3, seed) * 2.4 + .05, 0, 1.2) * coins
    c = P.mean(0)
    vers = (c - P) / (np.linalg.norm(c - P, axis=1)[:, None] + 1e-6)
    setV(q, P + N_ * (fbm(P / (pas * 2.2) + seed + 5, 4, seed + 2) * amp)[:, None] + vers * (mord * pas * .85)[:, None])
    if tache:
        zone(q, tache, mat)
    return net(q, 30)


def franc(o, q, amp=.5, pas=2.6, seed=0, tache=None, mat=None, coins=1.0):
    """Comme dur(), mais la texture vient d'un double use."""
    c = copy(q)
    o += [mode(use(q, amp, pas, seed, tache, mat, coins), "img"), mode(c, "lo")]
    return q


def lame_fer(R, e, seed, mat="acier"):
    """Cristal de fer en tablette : plaque a six ou sept pans, bords en biseau."""
    g = rng(seed)
    n = int(g.integers(6, 8))
    a = np.arange(n) / n * TAU + g.normal(0, .13, n)
    r = R * g.uniform(.80, 1.10, n)
    P = []
    for z, k in ((-.5, .90), (-.12, 1.0), (.5, .84)):
        P += list(zip(np.cos(a) * r * k, np.sin(a) * r * k, np.full(n, z * e)))
    return teinte(enveloppe(np.array(P), mat), g.uniform(.1, .9))


def rose_fer(o, c, axe, R, n, seed, ecart=.36, coude=7, tache=None):
    """Pile de tablettes un peu de travers, comme les pages d'un livre gonfle."""
    g = rng(seed)
    axe = np.asarray(axe, float) / np.linalg.norm(axe)
    for i in range(n):
        k = i - (n - 1) / 2
        r = R * (1 - .13 * abs(k)) * g.uniform(.86, 1.10)
        q = lame_fer(r, R * g.uniform(.15, .23), seed * 13 + i)
        place(q, (g.normal() * R * .10, g.normal() * R * .10, k * R * ecart), (g.normal() * 3 + k * coude * .5, k * coude, g.uniform(0, 60)))
        aligne(q, (0, 0, 0), axe)
        setV(q, getV(q) + np.asarray(c, float))
        franc(o, q, .45, 2.4, seed + i, tache, "rouil")


def eclats_(o, n, seed, mat, r0=34, r1=58, k=(5, 13), z=0.0, lo=True):
    """Eclats anguleux tombes au pied : enveloppes a peu de faces."""
    g = rng(seed)
    for i in range(n):
        a, r, s = g.uniform(0, TAU), g.uniform(r0, r1), g.uniform(*k)
        P = g.normal(size=(9, 3))
        P = P / np.linalg.norm(P, axis=1)[:, None] * (s * .62, s * .48, s * .40)
        q = enveloppe(P, mat if isinstance(mat, str) else mat[i % len(mat)])
        place(q, (math.cos(a) * r, math.sin(a) * r, z + s * .20), (0, 0, g.uniform(0, 360)))
        teinte(q, g.uniform(.1, .95))
        dur(o, q) if lo else o.append(mode(q, "img"))


def houille(w, d, h, seed, mat="houil"):
    """Bloc de charbon : parallelepipede fendu net, coins sautes."""
    g = rng(seed)
    P = []
    for x in (-1, 1):
        for y in (-1, 1):
            for z in (-1, 1):
                e = g.uniform(.03, .42, 3) * (1 if g.random() < .55 else .25)
                b = np.array((x, y, z), float) * (1 + g.normal(0, .05, 3))
                P += [b * (1 - e[0] * .9, 1, 1), b * (1, 1 - e[1] * .9, 1), b * (1, 1, 1 - e[2] * .9)]
    q = enveloppe(np.array(P) * (w / 2, d / 2, h / 2), mat)
    return teinte(q, g.uniform(.05, .95))


def cube(s, seed, mat="acier", b=.07):
    """Cube de cristal metallique, aretes juste abattues."""
    g = rng(seed)
    P = []
    S = s / 2 * g.uniform(.90, 1.10, 3)
    for x in (-1, 1):
        for y in (-1, 1):
            for z in (-1, 1):
                e = b * g.uniform(.6, 1.5) * (1 if g.random() < .8 else 3.2)
                P += [(x * (1 - e), y, z), (x, y * (1 - e), z), (x, y, z * (1 - e))]
    q = enveloppe(np.array(P, float) * S, mat)
    return teinte(q, g.uniform(.1, .9))


def corne(o, P, R, seed, mat="lunar", vif="lunev", plat=.52, k=9, n=9):
    """Croissant de metal natif : section en lentille striee, dos lumineux ; P : chemin, R : rayons."""
    def peau(nn, kk, detail):
        Q = echine(P, nn)
        r = np.interp(np.linspace(0, 1, nn), np.linspace(0, 1, len(R)), R)
        T = np.gradient(Q, axis=0)
        T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9
        c = Q.mean(0) + (0, 0, -8)
        A = Q - c                                            # vers l'exterieur de la courbe
        A = A - T * (A * T).sum(1)[:, None]
        A /= np.linalg.norm(A, axis=1)[:, None] + 1e-9
        B_ = np.cross(T, A)
        a = np.arange(kk) / kk * TAU
        l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]
        m = np.ones((nn, kk))
        if detail:
            m = 1 + .07 * np.cos(a * 9 + l[:, None] / 30 + seed) + .05 * fbm(np.stack([np.broadcast_to(np.cos(a) * 2, (nn, kk)), np.broadcast_to(np.sin(a) * 2, (nn, kk)), np.broadcast_to(l[:, None] / 14 + seed, (nn, kk))], -1).reshape(-1, 3), 3, seed).reshape(nn, kk)
        ca, sa = np.cos(a), np.sin(a)
        ca = np.sign(ca) * np.abs(ca) ** .92
        X = Q[:, None] + (A[:, None] * ca[None, :, None] * 1.0 + B_[:, None] * sa[None, :, None] * plat) * (r[:, None] * m)[..., None]
        return X, a, l
    X, a, l = peau(46, 30, True)
    q = nappe(X, mat, boucle=True, t=np.clip(.45 + .4 * np.cos(a * 9 + l[:, None] / 30 + seed) * .5 + .12 * np.sin(l / 9)[:, None], 0, 1))
    if (getN(q) * (getV(q) - np.repeat(X.mean(1), 30, 0))).sum() < 0:
        q.data.flip_normals()
    if vif:                                                  # la rainure interieure luit
        me = q.data
        me.materials.append(M[vif])
        j = np.array([p.vertices[0] % 30 for p in me.polygons])
        i = np.array([p.vertices[0] // 30 for p in me.polygons])
        mi = ((np.abs(j - 15) <= 2) & (i < 40)).astype(np.int32)
        me.polygons.foreach_set("material_index", mi)
    o.append(mode(q, "img"))
    X, a, l = peau(n, k if k < 9 else 6, False)
    q = nappe(X, mat, boucle=True)
    if (getN(q) * (getV(q) - np.repeat(X.mean(1), X.shape[1], 0))).sum() < 0:
        q.data.flip_normals()
    o.append(mode(net(q, 62), "lo"))


def couronne_rocs(o, seed, n, R, taille_, mats_=("rn", "rns"), h=(.7, 1.0), penche=16, z=0.0, sub=4, a0=0.0):
    """Rochers en rond qui s'appuient vers le centre : le pied commun a tous les filons."""
    g = rng(seed)
    for i in range(n):
        a = a0 + i * TAU / n + g.normal() * .16
        s = taille_ * g.uniform(.78, 1.22)
        q = roc(s, s * g.uniform(1.0, 1.35), s * g.uniform(*h), seed * 41 + i, mats_[i % len(mats_)], 13, .44, .86, sub)
        o.append(place(q, (math.cos(a) * R * g.uniform(.92, 1.06), math.sin(a) * R * g.uniform(.92, 1.06), z + s * .16), (g.normal() * 8, -penche + g.normal() * 8, math.degrees(a))))


# ================================================================== Filons
COT = (120, 120, 110)


def gpierre(v):
    """Rocher ordinaire, plus clair que les filons. 0 : gros bloc fendu en deux, cassure fraiche. 1 : bancs empiles. Eclats de silex au pied."""
    debut()
    g = rng(100 + v)
    o = []
    if v == 0:
        for s in (-1, 1):                                    # les deux moities : meme pierre, coupee par le meme plan
            q = roc(116, 104, 118, 101, "gris", 13, .62, .92, 5)
            P = getV(q)
            n = np.array((s * 1.0, .22 * s, .06 * s))
            n /= np.linalg.norm(n)
            onde = fbm(P / 24 + 3, 3, 4) * 5
            e = P @ n + onde * s
            c = e < 3.0
            P = P - n * np.minimum(e - 3.0, 0)[:, None]
            setV(q, P)
            net(q, 26)
            zone(q, lambda C, n=n, s=s: C @ n + fbm(C / 24 + 3, 3, 4) * 5 * s < 3.8, "frais")
            o.append(place(q, (s * 5, -s * 3, 46 - 12 * (s > 0)), (s * 3, s * 8, 0)))
        for i, (x, y, s) in enumerate(((-44, -34, 40), (40, -40, 34), (50, 22, 38), (-40, 40, 36), (6, -52, 24))):
            o.append(place(roc(s * 1.2, s, s * .9, 110 + i, "gris" if i % 2 else "rn", 13, sub=4), (x, y, s * .14), tuple(g.uniform(-20, 20, 3))))
    else:
        z = -8
        for i, (w, d, h, x, y, a) in enumerate(((116, 108, 40, 0, 0, 8), (98, 88, 30, -6, 8, -14), (82, 70, 28, 6, 10, 22), (56, 50, 30, -8, 14, -30))):
            q = dalle(w, d, h * 1.12, 120 + i, "gris" if i != 1 else "rn")
            o.append(place(q, (x, y, z + h / 2), (g.normal() * 3, g.normal() * 3, a)))
            z += h * .93
        q = roc(44, 38, 30, 128, "gris", 12, sub=4)          # bloc glisse, cassure vers le sud
        zone(q, lambda C: C[:, 1] < -9 + 4 * fbm(C / 12, 2, 5), "frais")
        o.append(place(q, (30, -36, 30), (24, -10, 20)))
        for i, (x, y, s) in enumerate(((-42, -44, 32), (48, -44, 26), (4, -54, 22), (-54, 6, 24))):
            o.append(place(roc(s * 1.2, s, s * .9, 130 + i, "gris", 13, sub=4), (x, y, s * .14), tuple(g.uniform(-20, 20, 3))))
    eclats_(o, 7, 140 + v, ("frais", "silex", "gris"), 46, 58, (8, 15))
    livre(o, "GPierre%d" % v, COT, 1100, saillie=4.5 if v == 0 else None)


def gcharbon(v):
    """Charbon : noir luisant, casse en paves. 0 : bancs dresses, roche et houille en alternance. 1 : coeur de houille qui creve sa gangue."""
    debut()
    g = rng(200 + v)
    o = []
    if v == 0:
        rx = 20                                              # les bancs plongent vers le nord
        for i, (y, e, h, w, m) in enumerate(((-45, 20, 46, 100, "gris"), (6, 18, 78, 112, "gris"), (47, 20, 104, 92, "rn"))):
            q = dalle(w, e * 1.35, h * 1.2, 210 + i, m, 17, 9)
            o.append(place(q, (g.normal() * 4, y, h * .42), (rx * .7, g.normal() * 3, g.normal() * 4)))
        for j, (y, e, h) in enumerate(((-21, 27, 74), (28, 25, 108))):      # deux veines de houille en paves
            x = -53
            while x < 46:
                w = g.uniform(17, 27)
                for z0, z1 in ((-10, h * .50), (h * .48, h * g.uniform(.80, 1.02) * (1 - .30 * ((x + w / 2) / 58) ** 2))):
                    q = houille(w * 1.04, e * g.uniform(.95, 1.25), (z1 - z0) * 1.04, 230 + int(x) + int(z0) + j * 100)
                    franc(o, place(q, (x + w / 2, y + (z0 + z1) / 2 * .24 + g.normal() * 1.6, (z0 + z1) / 2), (rx * .7 + g.normal() * 4, g.normal() * 5, g.normal() * 7)), .6, 2.4, i + int(x))
                x += w * .98
        for i in range(8):                                   # paves tombes devant
            s = g.uniform(9, 17)
            dur(o, place(houille(s * 1.2, s, s * .9, 260 + i), (g.uniform(-52, 52), g.uniform(-60, -50) if i < 6 else g.uniform(-20, 20) + 40 * (i % 2), s * .32), tuple(g.uniform(-18, 18, 2)) + (g.uniform(0, 90),)))
    else:
        couronne_rocs(o, 270, 7, 42, 44, ("gris", "rn"), (.9, 1.3), 22, a0=.3)
        L = [(0, 4, 40, 46, 0), (-18, -14, 32, 40, 1), (20, -10, 30, 38, 1), (-10, 24, 34, 44, 1), (24, 20, 28, 40, 1), (0, -28, 28, 30, 1), (2, 0, 34, 34, 2), (-16, 10, 26, 30, 2), (15, 6, 26, 32, 2), (-2, -14, 24, 26, 2), (2, 6, 24, 26, 3), (-30, 6, 24, 28, 1), (34, -2, 22, 26, 1)]
        for i, (x, y, s, h, e) in enumerate(L):
            z = (22, 34, 66, 92)[e]
            franc(o, place(houille(s, s * .9, h, 280 + i), (x, y, z), (g.normal() * 13, g.normal() * 13, g.uniform(0, 90))), .6, 2.4, i)
        for i in range(8):
            a, s = g.uniform(0, TAU), g.uniform(9, 17)
            dur(o, place(houille(s * 1.2, s, s * .9, 300 + i), (math.cos(a) * 54, math.sin(a) * 54, s * .3), tuple(g.uniform(-18, 18, 2)) + (g.uniform(0, 90),)))
    livre(o, "GCharbon%d" % v, COT, 1450, saillie=4)


def gcuivre(v):
    """Cuivre : croute de vert-de-gris en grains, crevee par du metal orange a vif. 0 : boule de croute et coeur eclate. 1 : roche fendue par une grosse veine orange."""
    debut()
    g = rng(320 + v)
    o = []

    def verdi(q, s, k=.0, r=10, h=5.0):
        return croute(q, lambda P: .5 + k + 1.7 * fbm(P / 34 + s, 3, 321 + s) + P[:, 2] / 160, r, h, 330 + s, "vdg", "cuor")
    if v == 0:
        o.append(place(verdi(roc(92, 88, 98, 321, "rns", 12, .58, .92, 6), 1, .02, 12, 6), (0, 6, 30), (0, 6, 10)))
        for i, (x, y, s) in enumerate(((-40, -26, 44), (36, -34, 46), (44, 20, 40), (-36, 34, 42), (2, -48, 32), (6, 48, 36))):
            q = roc(s * 1.2, s, s * .95, 340 + i, "rn" if i % 2 else "rns", 13, .5, .9, 5)
            if i % 2 == 0:
                verdi(q, 3 + i, .0, 7, 3.5)
            o.append(place(q, (x, y, s * .22), tuple(g.uniform(-16, 16, 2)) + (g.uniform(0, 360),)))
        pe = Peau(o)
        for i, (p, n, s) in enumerate((((-6, -36, 66), 8, 1.0), ((8, 4, 92), 6, .9), ((-42, -6, 44), 5, .7), ((40, -20, 40), 6, .8), ((26, 30, 66), 5, .8))):
            a, nn = pe.pres(p)                               # metal natif : lames epaisses qui soulevent la croute
            for j in range(n):
                d = nn * .8 + np.array((0, -.12, .45)) + g.normal(0, .42, 3)
                d /= np.linalg.norm(d)
                r = g.uniform(6.5, 10.5) * s
                u = g.normal(size=(13, 3))
                q = enveloppe(u / np.linalg.norm(u, axis=1)[:, None] * r * (1.05, .55, 1.75) * g.uniform(.85, 1.15, (13, 1)), "cuor")
                teinte(q, g.uniform(.1, .95))
                aligne(q, (0, 0, 0), d)
                setV(q, getV(q) + a + nn * r * .35 + g.normal(0, 7.5 * s, 3) * (1, 1, .7))
                franc(o, q, .5, 2.0, 350 + i * 10 + j)
    else:
        for s in (-1, 1):
            q = roc(70, 100, 108 if s < 0 else 88, 360 + s, "rns" if s < 0 else "rn", 10, .60, .94, 6)
            P = getV(q)
            P[:, 0] = np.maximum(P[:, 0] * -s, -20 + 4 * fbm(P / 20, 3, 7)) * -s
            setV(q, P)
            verdi(net(q, 26), 11 + s, -.14, 10, 5)
            o.append(place(q, (s * 32, 0, 34 if s < 0 else 26), (0, s * 9, 6)))
        for i, (x, y, s) in enumerate(((-40, -40, 36), (42, -38, 38), (46, 34, 34), (-44, 36, 34), (4, -52, 24))):
            q = roc(s * 1.2, s, s * .95, 366 + i, "rn" if i % 2 else "rns", 13, .5, .9, 5)
            if i in (1, 3):
                verdi(q, 20 + i, .05, 7, 3.5)
            o.append(place(q, (x, y, s * .22), tuple(g.uniform(-16, 16, 2)) + (g.uniform(0, 360),)))
        y, i = -46, 0                                        # la veine : crete de cuivre dechiquetee
        while y < 44:
            w = g.uniform(13, 21)
            h = 102 - 46 * (y / 52) ** 2 + g.uniform(-12, 9)
            for j in range(3):                               # trois eclats par pas, du pied a la crete
                hh = h * (1.0, .74, .46)[j] * g.uniform(.9, 1.06)
                u = g.normal(size=(12, 3))
                u = u / np.linalg.norm(u, axis=1)[:, None] * g.uniform(.80, 1.12, (12, 1))
                u[:, 2] = np.where(u[:, 2] > 0, u[:, 2] * g.uniform(.7, 1.0), -1.0)
                q = enveloppe(u * (19 - 3 * j, w * .84, hh * .62) + (0, 0, hh * .40), "cuor")
                teinte(q, g.uniform(.1, .95))
                place(q, ((0, -9, 9)[j] + g.normal() * 2 + y * .10, y + w / 2 + (0, -4, 5)[j], -4), (g.normal() * 9, (0, -13, 13)[j] + g.normal() * 6, g.uniform(0, 360)))
                franc(o, q, .7, 2.6, 380 + i * 3 + j, lambda C: fbm(C / 15 + 2, 3, 377) > .24, "vdg")
            y += w * .95
            i += 1
    livre(o, "GCuivre%d" % v, COT, 1500, saillie=4)


def gfer(v):
    """Fer : roses de tablettes d'acier gris bleu, serrees comme des pages, dans une gangue de rouille. 0 : trois roses. 1 : une grande dressee."""
    debut()
    g = rng(420 + v)
    o = []

    def rouille(q, s, k=.0):
        return croute(q, lambda P: .42 + k + 1.8 * fbm(P / 30 + s, 3, 421 + s), 6, 2.6, 430 + s, "rouil")
    o.append(place(rouille(roc(92, 88, 66, 422 + v, "rns", 14, .54, .90, 6), 1, .2), (0, 2, 16), (0, 0, 20 * v)))
    for i in range(7):
        a, s = i * TAU / 7 + .3 * v, g.uniform(30, 44)
        q = roc(s * 1.15, s, s * .85, 424 + i + v * 10, "rn" if i % 2 else "rns", 13, .5, .9, 5)
        if i % 3 != 1:
            rouille(q, 3 + i, .1)
        o.append(place(q, (math.cos(a) * 44, math.sin(a) * 44, s * .20), tuple(g.uniform(-14, 14, 2)) + (g.uniform(0, 360),)))

    def tache(s):
        return lambda C: 1.5 * fbm(C / 13 + s, 4, 440 + s) + .22 - C[:, 2] / 150 > .12
    L = [((-15, 4, 66), (.80, -.42, .42), 40, 6), ((23, -14, 46), (-.50, -.72, .50), 31, 5), ((14, 26, 62), (.35, .75, .55), 32, 4), ((-28, -28, 30), (-.62, -.55, .60), 24, 4), ((42, 14, 24), (.9, .2, .5), 18, 3)] if v == 0 else [((0, 6, 60), (.93, -.30, .16), 50, 7), ((-22, -34, 28), (-.35, -.80, .52), 25, 4), ((32, -28, 30), (.45, -.70, .60), 24, 4), ((6, 40, 34), (.2, .85, .5), 25, 3), ((-42, 14, 26), (-.8, .2, .6), 18, 3)]
    for i, (c, d, R, n) in enumerate(L):
        rose_fer(o, c, d, R, n, 450 + i * 9 + v * 60, .36, 6, tache(i))
    livre(o, "GFer%d" % v, COT, 1450)

def glune(v):
    """Lunargent : cornes et croissants d'argent pale qui s'enroulent hors de la roche, rainure bleue qui luit."""
    debut()
    g = rng(500 + v)
    o = []
    o.append(place(roc(86, 82, 58, 501 + v, "rns", 14, .5, .88), (0, 0, 10)))
    couronne_rocs(o, 503 + v, 7, 43, 40, ("rns", "rn"), (.6, .95), 12, a0=.2 * v)

    def crochet(x, y, a, H, L, R, seed, tour=1.0, k=9, n=9):
        """Monte puis se referme : vraie faucille dans le plan d'azimut a."""
        u = np.array((math.cos(a), math.sin(a), 0))
        t = np.linspace(0, 1, 7)
        th = math.pi * (1.02 - 1.28 * tour * t)              # arc de cercle, de la racine a la pointe
        c = np.array((x, y, H * .42)) + u * L * .5
        K = [np.array((x, y, -8.0))] + [c + u * math.cos(q) * L * .5 * (1 - .10 * i / 7) + np.array((0, 0, 1.0)) * math.sin(q) * H * .56 for i, q in enumerate(th)]
        corne(o, np.array(K), [R * .95, R, R * 1.02, R * .95, R * .80, R * .60, R * .36, R * .05], seed, k=k, n=n)
    if v == 0:
        crochet(-20, 8, -.7, 112, 66, 16, 510, .80)
        crochet(18, 16, -2.3, 90, 56, 13.5, 511, .76)
        crochet(-24, -16, -2.5, 66, 48, 11.5, 512, .74)
        crochet(24, -16, -.5, 70, 46, 11.5, 513, .78)
        crochet(0, -28, -1.35, 48, 40, 10, 514, .80)
        crochet(-2, 32, 1.5, 70, 42, 11, 515, .76)
    else:
        crochet(-34, 6, -.25, 118, 92, 20, 520, .90, n=11)    # le grand croissant
        crochet(28, -18, -2.4, 60, 46, 12, 521, .76)
        crochet(-10, -30, -1.2, 46, 42, 10.5, 522, .80)
        crochet(-22, 26, 2.0, 60, 44, 11, 523, .76)
        crochet(34, 20, .9, 60, 40, 10.5, 524, .76)
    for i in range(11):                                      # la lueur sourd entre les pierres
        a, r = i * TAU / 11 + g.normal() * .2, g.uniform(22, 50)
        d = np.array((math.cos(a) * .7, math.sin(a) * .7, 1))
        dur(o, aiguille((math.cos(a) * r, math.sin(a) * r, 8 + 24 * (1 - r / 60)), g.uniform(3, 5), g.uniform(16, 27), 530 + i + v * 20, d / np.linalg.norm(d), "lunev", 4, .8, .4))
    livre(o, "GLune%d" % v, COT, 1500)


def getoile(v):
    """Etoilite : eclats d'or blanc qui rayonnent d'un point. 0 : etoile entiere plantee dans la roche. 1 : grande lame tombee, roche fendue."""
    debut()
    g = rng(600 + v)
    o = []
    if v == 0:
        couronne_rocs(o, 601, 8, 44, 40, ("rns", "rn"), (.6, .9), 20)
        o.append(place(roc(74, 74, 40, 602, "rns", 12, .5, .9), (0, 0, 4)))
        c = np.array((0, 0, 44.0))
        n = 22
        for i in range(n):
            k = i + .5
            ph, th = math.acos(1 - 1.62 * k / n), math.pi * (1 + 5 ** .5) * k
            d = np.array((math.cos(th) * math.sin(ph), math.sin(th) * math.sin(ph), math.cos(ph))) + g.normal(0, .07, 3)
            d /= np.linalg.norm(d)
            L = (66 if i % 3 == 0 else 47 if i % 3 == 1 else 38) * g.uniform(.90, 1.08) * (1.0 if d[2] > .1 else .92)
            dur(o, aiguille(c + d * 4, (8.6 if i % 3 == 0 else 6.6), L, 610 + i, d, "etov" if i % 3 == 1 else "etom", 4 if i % 3 else 5, .86, .52))
        dur(o, place(houille(28, 28, 28, 640, "etov"), c, (20, 30, 40)))
    else:
        for s in (-1, 1):
            q = roc(58, 100, 66, 650 + s, "rns" if s < 0 else "rn", 14, .5, .88)
            o.append(place(q, (s * 34, 4, 16), (0, s * 20, -s * 6)))
        couronne_rocs(o, 652, 5, 47, 32, ("rn", "rns"), (.6, .9), 16, a0=.5)
        d = np.array((.16, .42, 1.0))
        d /= np.linalg.norm(d)
        dur(o, aiguille((-4, -16, -10), 21, 122, 660, d, "etom", 6, .92, .40))
        dur(o, aiguille((13, -20, -8), 11, 84, 661, d + (.16, -.10, 0), "etov", 5, .9, .42))
        dur(o, aiguille((-20, -8, -8), 10, 78, 662, d + (-.30, 0, 0), "etov", 5, .9, .42))
        for i in range(12):                                  # petits eclats qui giclent de la fente
            a = i * TAU / 12
            e = np.array((math.cos(a) * .9, math.sin(a) * 1.1, g.uniform(.5, 1.0)))
            e /= np.linalg.norm(e)
            dur(o, aiguille((math.cos(a) * 14, math.sin(a) * 26 - 4, 16), g.uniform(4, 6.5), g.uniform(32, 50), 670 + i, e, "etov" if i % 2 else "etom", 4, .84, .5))
    for i in range(6):                                       # eclats tombes, encore vifs
        a, s = g.uniform(0, TAU), g.uniform(5, 9)
        dur(o, place(houille(s * 1.6, s, s, 690 + i, "etov" if i % 2 else "etom"), (math.cos(a) * 55, math.sin(a) * 55, s * .3), tuple(g.uniform(-20, 20, 2)) + (g.uniform(0, 90),)))
    livre(o, "GEtoile%d" % v, COT, 1450)


def gemme_(c, s, d, seed, mat="rubis"):
    """Pierre precieuse brute : prisme court a six pans, tete a facettes, axe d."""
    g = rng(seed)
    if seed % 5 < 3:                                         # la plupart : dents a pans, comme dans une vraie geode
        q = aiguille(np.asarray(c, float) - np.asarray(d, float) * s * .3, s * .74, s * (2.5 if seed % 5 else 3.1), seed, d, mat, 6, .92, .36)
        return KC.pans_teintes(q, seed)
    P = []
    for z, r in ((.12, 1.0), (.95, .82), (1.62, .04)):
        a = np.arange(6) / 6 * TAU + (.52 if z > .5 else 0) + g.normal(0, .05, 6)
        q = r * g.uniform(.92, 1.06, 6)
        P += list(zip(np.cos(a) * q, np.sin(a) * q, np.full(6, z * 1.10) + g.normal(0, .03, 6)))
    q = enveloppe(np.array(P) * s, mat)
    aligne(q, (0, 0, 0), np.asarray(d, float))
    setV(q, getV(q) + np.asarray(c, float))
    return KC.pans_teintes(q, seed)


def geode(o, c, R, axe, ouvert, seed, n, taille_, ep=.16):
    """Boule de roche creuse, bord d'agate en bandes, gemmes a l'interieur. ouvert : distance du plan de coupe au centre (en R)."""
    g = rng(seed)
    axe = np.asarray(axe, float) / np.linalg.norm(axe)
    v = Vol(np.array(c) - R * 1.25, np.array(c) + R * 1.25, R / 66)
    x, y, z = v.X - c[0], v.Y - c[1], v.Z - c[2]
    r = np.sqrt(x * x + y * y + z * z) + 1e-6
    u = np.stack([np.broadcast_to(q / r, v.n) for q in (x, y, z)], -1).reshape(-1, 3)
    dehors_ = R * (1 + .13 * fbm(u * 1.9 + seed % 31, 3, seed)).reshape(v.n)
    F = np.maximum(r - dehors_, R * (1 - ep) - r)
    coupe = x * axe[0] + y * axe[1] + z * axe[2] - R * ouvert - (R * (.13 * fbm(u * 3.1 + 7, 3, seed + 2) - .16 * np.clip(fbm(u * 2.3 + 3, 2, seed + 8, ridged=True) - .55, 0, 1))).reshape(v.n)
    F = np.maximum(F, coupe)
    for i in range(12):                                      # dehors taille en pans
        q = g.normal(size=3)
        q /= np.linalg.norm(q)
        F = np.maximum(F, q[0] * x + q[1] * y + q[2] * z - R * g.uniform(.84, .98))
    q = sculpte(v, F, "rns", seed + 3, 220000, .8, 14)
    cc = np.asarray(c, float)

    C = getV(q) - cc                                         # bandes d'agate : portees par la teinte des sommets, donc fondues
    e = (1 - (np.linalg.norm(C, axis=1) / R + .035 * fbm(C / (R * .30) + 5, 4, seed + 5) + .010 * fbm(C / (R * .06), 2, seed + 6))) / ep
    ligne_ = np.exp(-((e - .30) / .075) ** 2) * .75 + np.exp(-((e - .52) / .05) ** 2) * .50 + np.exp(-((e - .80) / .11) ** 2)
    bord_ = lambda C: ((C - cc) @ axe) > R * (ouvert - .20)
    set_col(q, "tint", np.where((C @ axe > R * (ouvert - .22)) & (e < .99), np.clip(ligne_ + .12 * fbm(C / 3, 2, seed + 7), 0, 1), np.clip(.5 + .5 * fbm(C / 16, 3, seed + 9), 0, 1)).astype(np.float32))
    zone(q, lambda C: np.linalg.norm(C - cc, axis=1) < R * (1 - ep) * 1.035, "agats")
    zone(q, lambda C: (np.linalg.norm(C - cc, axis=1) > R * (1 - ep * .99)) & (np.linalg.norm(C - cc, axis=1) < R * (1 - ep * .14)) & bord_(C), "agate")
    o.append(q)
    k = 0
    for i in range(n * 2):                                   # gemmes sur la paroi interieure, pointees vers le centre
        j = i + .5
        ph, th = math.acos(1 - 2 * j / (n * 2)), math.pi * (1 + 5 ** .5) * j
        d = np.array((math.cos(th) * math.sin(ph), math.sin(th) * math.sin(ph), math.cos(ph)))
        d = d + g.normal(0, .06, 3)
        d /= np.linalg.norm(d)
        if d @ axe > ouvert * .92 - .06:
            continue
        s = R * taille_ * (.55 + .85 * g.random() ** 1.6)
        dd = -d + axe * .45 + g.normal(0, .16, 3)
        dur(o, gemme_(cc + d * R * (1 - ep) * .99, s, dd / np.linalg.norm(dd), seed * 7 + i))
        k += 1
    return k


def ggemme(v):
    """Gemmes : geode ouverte vers le ciel et vers le joueur, bord d'agate pale, rubis dedans. 0 : une grande. 1 : fendue en deux avec une petite."""
    debut()
    g = rng(700 + v)
    o = []
    if v == 0:
        geode(o, (0, 4, 48), 56, (.12, -.62, .80), .18, 701, 20, .26, .19)
        couronne_rocs(o, 702, 7, 47, 34, ("rns", "rn"), (.6, .95), 10)
        for i, (x, y, s) in enumerate(((-34, -50, 9), (30, -52, 11), (-4, -56, 8), (50, -26, 8))):
            dur(o, gemme_((x, y, 1), s, (g.normal() * .6, g.normal() * .6, .9), 720 + i))
    else:
        geode(o, (-22, 14, 52), 47, (.45, -.55, .72), .10, 731, 11, .33, .20)
        geode(o, (32, -20, 20), 33, (-.30, -.45, .85), .06, 741, 8, .38, .22)
        couronne_rocs(o, 742, 7, 47, 32, ("rns", "rn"), (.6, 1.0), 10, a0=.3)
        for i, (x, y, s) in enumerate(((-30, -48, 11), (-6, -52, 9), (-48, -22, 8), (4, -34, 12))):
            dur(o, gemme_((x, y, 1), s, (g.normal() * .6, g.normal() * .6, .9), 750 + i))
    livre(o, "GGemme%d" % v, COT, 1650, part=.80, maille=1.6, saillie=4)


def motte(w, d, h, seed, mat="arg", creux=.10):
    """Motte levee a la beche : bloc gras, une face lisse et creusee par la lame, les autres arrachees."""
    g = rng(seed)
    q = ico(5, M[mat], "motte")
    P = getV(q)
    u = np.abs(P).max(1)[:, None]
    P = P * (.45 + .55 / u) * (1 + .10 * fbm(P * 1.7 + seed, 3, seed))[:, None]      # entre la boule et le cube
    P[:, 1] = np.maximum(P[:, 1], -.80 + creux * (1.4 - P[:, 0] ** 2 * 1.4))          # coup de lame
    P[:, 2] = np.minimum(P[:, 2], .80 - .10 * P[:, 0])
    P[:, :2] *= (1 + .10 * P[:, 2:3])
    P = P * np.array((w, d, h)) * .5
    m = min(w, d, h)
    lisse = np.clip((P[:, 1] / d + .5) * 6, .12, 1)
    N0 = getN(q)
    setV(q, P)
    setV(q, P + getN(q) * ((fbm(P / (m * .22) + seed, 4, seed) * m * .055 - np.clip(fbm(P / (m * .5) + 7, 3, seed + 3, ridged=True) - .56, 0, 1) * m * .13) * lisse)[:, None])
    set_col(q, "tint", np.clip(.5 + .28 * np.sin(P[:, 2] / m * 9 + 3 * fbm(P / m, 2, seed)) + g.uniform(-.2, .2), 0, 1).astype(np.float32))
    return mode(net(q, 40), "roc")


def gargile():
    """Banc d'argile : talus brun entame a la beche ; trois gradins rouge brique, coups de lame creux cote a cote, paquets tombes au pied."""
    debut()
    g = rng(800)
    v = Vol((-64, -64, -12), (64, 64, 80), 1.05)
    x, y, z = v.X, v.Y, v.Z
    q3 = np.stack([np.broadcast_to(q / 34, v.n) for q in (x, y, z)], -1).reshape(-1, 3)
    b = fbm(q3, 4, 801).reshape(v.n)
    F = np.full(v.n, 1e3, np.float32)
    bas = 0
    for k, (h, y0, w) in enumerate(((72, 21, 21.0), (47, -5, 23.0), (22, -31, 25.0))):      # chaque gradin : coups de beche concaves, inegaux
        off = (5.0, 14.0, 0.0)[k]
        c = np.floor((x + off) / w)
        f = (x + off) / w - c - .5
        R_ = np.random.default_rng(810 + k)
        dy, dh = R_.uniform(-6.5, 6.5, 16), R_.uniform(-7, 4, 16)
        i = np.clip(c + 8, 0, 15).astype(int)
        mur_ = y0 + dy[i] - .0085 * x * x + 6.5 * (1 - (2 * f) ** 2) + (z - h + 24) * .24       # la fouille est en creux de fer a cheval
        F = np.minimum(F, np.maximum(z - h - dh[i] - 3 * b - .05 * (y - y0), (mur_ - y) * .92))
    F = np.minimum(F, z - 5 - 7 * b)
    r = np.sqrt((x / 1.0) ** 2 + ((y - 1) / .98) ** 2)
    F = np.maximum(F, (r - 59 - 6 * b + np.maximum(z, 0) * .22) * .95)
    q = sculpte(v, F, "arg", 802, 90000, .55, 11, .6)
    P, Nn = getV(q), getN(q)
    e = fbm(P * (.16, .16, .02), 3, 803)                     # filets laisses par la lame
    setV(q, P + Nn * (e * 1.1 * (1 - np.abs(Nn[:, 2])))[:, None])
    set_col(q, "tint", np.clip(.45 + .8 * fbm(P / (30, 30, 7), 3, 804) + .25 * (P[:, 2] / 70 - .5), 0, 1).astype(np.float32))
    zone(q, lambda C: C[:, 2] < 9 + 7 * fbm(C / 17, 3, 805), "argm")
    zone(q, lambda C: (C[:, 2] > 60 + 7 * fbm(C / 13, 3, 806)) | ((C[:, 1] > 26 + 8 * fbm(C / 15 + 4, 3, 807) + .0 * C[:, 0]) & (C[:, 2] > 4)) | (np.hypot(C[:, 0], C[:, 1]) > 55 - C[:, 2] * .22 + 6 * fbm(C / 12 + 9, 3, 808)), "argb")
    o = [mode(q, "peau")]
    for i, (x, y, z, w, d, h) in enumerate(((-26, -46, 6, 27, 21, 19), (10, -52, 5, 24, 20, 17), (36, -40, 6, 28, 22, 20), (-4, -36, 27, 25, 20, 16), (28, -12, 52, 24, 19, 15), (-46, -26, 7, 20, 17, 15))):
        o.append(place(motte(w, d, h, 820 + i, "arg" if i % 3 else "argm"), (x, y, z), (g.normal() * 16, g.normal() * 16, g.uniform(0, 360))))
    for i in range(8):
        a, s = g.uniform(-2.9, -.2), g.uniform(6, 11)
        o.append(place(motte(s * 1.3, s, s * .8, 830 + i, ("arg", "argb", "argm")[i % 3]), (math.cos(a) * 54, math.sin(a) * 54, s * .2), (g.normal() * 14, g.normal() * 14, g.uniform(0, 360))))
    for i, (x, y, s) in enumerate(((-30, 34, 17), (34, 40, 14), (48, 12, 13))):
        o.append(place(roc(s * 1.4, s, s, 840 + i, "rn", 12, .56, .9, 4, .8), (x, y, 62 - abs(x) * .3 if i < 2 else 16), (0, 0, 40 * i)))
    livre(o, "GArgile", (120, 120, 74), 1200, part=.70, maille=1.0)

def gcristal(v):
    """Cristal d'essence : grands prismes violets lumineux. 0 : gerbe. 1 : deux colonnes qui se croisent."""
    debut()
    g = rng(900 + v)
    o = []
    couronne_rocs(o, 901 + v, 8, 41, 38, ("rns", "rn"), (.6, .95), 18, a0=.2 * v)
    o.append(place(roc(78, 78, 40, 905 + v, "rns", 12, .5, .9), (0, 0, 4)))
    if v == 0:
        L = [(0, 4, 17, 118, .04, 0, 0), (19, -8, 12, 88, .30, -.4, 1), (-20, -4, 13, 94, .30, 3.5, 0), (4, -24, 11, 66, .42, -1.5, 1), (12, 24, 12, 84, .32, 1.1, 1), (-16, 24, 10, 68, .42, 2.2, 0), (36, 8, 8, 54, .62, .2, 0), (-38, 8, 8, 50, .64, 3.0, 1), (24, -32, 7, 42, .70, -.9, 0), (-24, -30, 8, 46, .66, -2.3, 1)]
    else:
        L = [(-20, -6, 18, 124, .42, .35, 0), (20, 6, 15, 112, .46, 3.3, 1), (0, -24, 10, 62, .40, -1.6, 0), (-4, 28, 11, 72, .36, 1.6, 1), (-38, -16, 8, 46, .66, 3.5, 1), (38, -18, 9, 52, .60, -.4, 0), (36, 26, 7, 40, .7, .7, 1), (-32, 26, 7, 42, .7, 2.4, 0), (16, -40, 6, 32, .7, -1.2, 1)]
    for i, (x, y, r, h, k, a, m) in enumerate(L):
        d = np.array((math.cos(a) * k, math.sin(a) * k, 1.0))
        q = aiguille((x, y, -8), r, h + 8, 910 + i + v * 20, d / np.linalg.norm(d), "crin" if m else "cri", 6, .90, .22)
        dur(o, KC.pans_teintes(q, 910 + i))
    for i in range(10):
        a, r = i * TAU / 10 + g.normal() * .2, g.uniform(44, 56)
        d = np.array((math.cos(a) * .8, math.sin(a) * .8, 1))
        dur(o, aiguille((math.cos(a) * r, math.sin(a) * r, -2), g.uniform(3, 5), g.uniform(13, 24), 940 + i + v * 20, d / np.linalg.norm(d), "cri" if i % 2 else "crin", 5, .85, .3))
    livre(o, "GCristal%d" % v, COT, 1300)


# ================================================================== Choses a ramasser
def fend(q, n, d, mat, seed=0, amp=2.0):
    """Tranche un rocher par le plan n.P = d ; la cassure prend la matiere mat."""
    n = np.asarray(n, float) / np.linalg.norm(n)
    P = getV(q)
    e = P @ n - d - fbm(P / 14 + seed, 3, seed) * amp
    setV(q, P - n * np.maximum(e, 0)[:, None])
    net(q, 26)
    return zone(q, lambda C: C @ n - d - fbm(C / 14 + seed, 3, seed) * amp > -.45, mat)


def cailloux():
    """Une poignee de pierres, de la tete au poing : une fendue (cassure pale), deux silex."""
    debut()
    g = rng(1000)
    o = []
    for i, (x, y, s, m, z) in enumerate(((-6, 5, 32, "gris", 0), (20, -5, 23, "rn", 0), (-26, -10, 22, "gris", 0), (4, -21, 17, "gris", 0), (-16, 25, 19, "rn", 0), (24, 19, 14, "gris", 0), (36, -19, 11, "rn", 0), (-39, 12, 11, "gris", 0), (-30, -27, 11, "silex", 0), (17, -33, 9, "gris", 0), (5, 2, 14, "gris", 20), (38, 8, 8, "silex", 0))):
        q = roc(s * 1.3, s, s * .80, 1001 + i, m, 12, .56, .90, 5 if s > 15 else 4, .8, morsures=1)
        if i in (0, 3):
            fend(q, (.25, -.75, .6), s * .22, "frais", 1001 + i, s * .06)
        o.append(place(q, (x, y, z + s * .24), tuple(g.uniform(-14, 14, 2)) + (g.uniform(-40, 40),)))
    livre(o, "Cailloux", (90, 66, 32), 420, 512, dist=250)


def branche():
    """Branche morte fourchue, tombee, bout casse."""
    debut()
    b, a = M["bmort"], M["aub"]
    P = echine([(-50, -10, 5), (-22, 3, 7.5), (6, -3, 9), (32, 8, 6), (53, 3, 10)], 40)
    o = [tronc(P, np.linspace(7.4, 2.4, 40), 1.0, 1100, b)]
    o.append(place(ico(3, a), P[0] + (0, 0, 0), s=(1.6, 5.6, 5.4)))
    for i, (k, d, r) in enumerate(((13, [(5, -16, 6), (22, -31, 13), (44, -36, 11)], 4.6), (22, [(8, 14, 6), (24, 27, 14), (28, 38, 12)], 4.2), (29, [(8, -10, 8), (18, -16, 20)], 3.0), (8, [(-2, 12, 8), (-8, 20, 17)], 3.2), (31, [(9, 9, 4), (20, 22, 5)], 2.4))):
        K = np.array([P[k]] + [P[k] + np.array(q) - (0, 0, 2) for q in d])
        o.append(tronc(echine(K, 22), np.linspace(r, r * .28, 22), .8, 1101 + i, b))
    for q in o:
        mode(q, "fin")
    livre(o, "Branche", (108, 78, 22), 420, 512, dist=260, touche=.6)


def chapeau_(o, p, r, h, seed, lean=(0, 0), chap="chap", pied="pied", lame_="pied", forme=0, points=None):
    """Un champignon : pied fendu, chapeau bossele, lamelles. forme 0 : bombe, 1 : plat creuse, 2 : pointu."""
    g = rng(seed)
    n = 72
    pr = [[(.01, .62), (.30, .60), (.60, .47), (.86, .22), (1.0, -.06), (.97, -.15), (.80, -.06), (.45, .02), (.16, .02)], [(.01, .16), (.34, .20), (.68, .30), (.94, .26), (1.0, .12), (.95, .05), (.74, .04), (.42, -.06), (.16, -.16)], [(.01, 1.25), (.16, 1.05), (.36, .66), (.66, .32), (1.0, -.08), (.95, -.16), (.74, .02), (.42, .12), (.16, .10)]][forme]
    K = echine([(a, b, 0) for a, b in pr], 30)[:, :2]
    a = np.arange(n) / n * TAU
    m = 1 + .07 * np.sin(a * 2 + seed) + .05 * np.sin(a * 3 + seed * 2.1) + .02 * np.sin(a * 7 + seed)
    for i in range(3):                                       # bord fendu et ronge
        e = np.abs((a - g.uniform(0, TAU) + math.pi) % TAU - math.pi)
        m = m - g.uniform(.08, .26) * np.clip(1 - e / g.uniform(.16, .34), 0, 1)
    R = K[:, :1] * (1 + (m[None] - 1) * K[:, :1] ** 1.5) * r
    Z = K[:, 1:] * r + .06 * r * np.sin(a * 3 + seed)[None] * K[:, :1] ** 2
    V = np.stack([np.cos(a)[None] * R, np.sin(a)[None] * R, Z], -1)
    j = np.arange(30)[:, None] >= 20                          # dessous : lamelles
    V[..., 2] -= np.where(j, .05 * r * np.abs(np.sin(a * 11))[None], 0)
    q = nappe(V, chap, boucle=True, t=np.clip(.12 + .62 * K[:, :1] ** 2.4 + .30 * fbm(V.reshape(-1, 3) / (r * .22) + seed, 3, seed).reshape(30, n), 0, 1))
    if getN(q)[:60, 2].mean() < 0:
        q.data.flip_normals()
    P = getV(q)
    e = np.clip(fbm(P / (r * .42) + seed * 1.7, 3, seed + 9, ridged=True) - .60, 0, 1)         # peau craquelee
    setV(q, P + (fbm(P / (r * .5) + seed, 3, seed) * r * .06 - e * r * .22)[:, None] * getN(q))
    zone(q, lambda C, r=r: (np.arange(len(C)) // n) >= 19, lame_)
    L = [mode(q, "fin")]
    if points:
        for i in range(int(6 + r * .5)):
            b, d = g.uniform(0, TAU), math.sqrt(g.uniform(.02, .75))
            z = np.interp(d, K[:16, 0], K[:16, 1]) * r
            L.append(mode(place(ico(2, M[points]), (math.cos(b) * d * r, math.sin(b) * d * r, z), s=(r * g.uniform(.035, .085), r * g.uniform(.035, .085), r * .045)), "img"))
    pose(L, (0, 0, 0), (lean[1], lean[0], g.uniform(0, 360)))
    top = np.array((math.sin(math.radians(lean[0])) * h, -math.sin(math.radians(lean[1])) * h, h))
    pose(L, top)
    t = np.linspace(0, 1, 14)
    S = np.stack([top[0] * t ** 1.7, top[1] * t ** 1.7, -8 + (h + 8 + r * .04) * t], 1)
    q = tronc(S, r * .25 * (1 + .55 * (1 - t) ** 2 + .15 * t ** 4), .4, seed, M[pied]) if r > 9 else tube(S, r * .24 * (1 + .6 * (1 - t) ** 2), 12, M[pied])
    L.append(mode(q, "fin"))
    o += pose(L, p)


def champignons():
    """Sept champignons bruns sur un bout de bois pourri."""
    debut()
    o = [mode(tronc(echine([(-27, 10, 1), (-8, 6, 5), (12, 9, 4), (28, 14, 1)], 24), [8, 9.5, 9, 5], .6, 1200, M["ecor"]), "fin")]
    for i, (x, y, z, r, h, l) in enumerate(((-5, -4, 0, 13.5, 21, (4, 8)), (13, -8, 0, 10.5, 14, (14, 10)), (-20, -8, 0, 9.5, 12, (-16, 10)), (4, 17, 2, 10, 17, (6, -14)), (24, 3, 0, 7, 9, (20, 0)), (2, -21, 0, 6.5, 8, (0, 20)), (-15, 15, 3, 7, 12, (-14, -10)))):
        chapeau_(o, (x, y, z), r, h, 1201 + i, l, forme=0 if i % 3 != 1 else 1)
    livre(o, "Champignons", (62, 56, 29), 900, 512, dist=200, touche=.7)


def dune():
    """Tas de sable souffle : arete vive et sinueuse, versant au vent ride (cote joueur), versant raide derriere, cailloux et os pris dedans."""
    debut()
    v = Vol((-62, -60, -12), (62, 60, 52), 1.0)
    x, y = v.X, v.Y
    q3 = np.stack([np.broadcast_to(q / 40, v.n) for q in (v.X, v.Y, v.Z)], -1).reshape(-1, 3)
    b = fbm(q3 * (1, 1, 0), 4, 1300).reshape(v.n)
    c = 14 + 11 * np.sin(x / 23 + .7) - x * .16               # l'arete, en S
    haut = 50 * np.cos(np.clip(np.abs((x + 5) / 57), 0, 1.4) * math.pi / 2) ** 1 + 4 * np.sin(x / 13) - 3
    d = y - c
    H_ = np.where(d < 0, haut + d * (.62 + .10 * np.sin(x / 17)) + 7 * b, haut - d * 1.25 + 3 * b)
    H_ = np.logaddexp(H_ / 3, (13 * (1 - (x / 56) ** 2 - ((y + 2) / 56) ** 2) + 5 * b) / 3) * 3
    rides = 2.1 * np.abs(np.sin((d + 7 * b + 2.5 * np.sin(x / 11)) / 2.9)) ** .75 * sstep(1, -7, d) * np.clip((haut + d * .62) / 12, .2, 1)
    q = sculpte(v, (v.Z - H_ - rides) * .62, "sable", 1301, 30000, .30, 6, .5)
    P = getV(q)
    dd = P[:, 1] - (14 + 11 * np.sin(P[:, 0] / 23 + .7) - P[:, 0] * .16)
    set_col(q, "tint", np.clip(.42 + .34 * fbm(P / 20, 3, 7) + .30 * np.exp(-(dd / 4.5) ** 2) - .22 * (dd > 3), 0, 1).astype(np.float32))
    o = [q]
    for i, (x, y, s) in enumerate(((-30, -34, 15), (33, -38, 11), (-14, -46, 9), (44, -8, 12), (-46, -4, 10))):
        k = roc(s * 1.5, s, s, 1310 + i, "gris" if i % 2 == 0 else "rn", 12, .56, .9, 4, .8, morsures=0)
        z = 43 * (1 - abs((x + 5) / 57) ** 2.1) + (y - (14 + 11 * math.sin(x / 23 + .7) - x * .16)) * .62
        o.append(place(k, (x, y, max(z, 0) + s * .36), (10, 14 * i, 40 * i)))
    livre(o, "Dune", (110, 106, 44), 640, 512, part=.72, dist=270)

def rondin(L, r0, r1, seed, creux=.45, nu_=.1):
    """Tronc couche selon X, pied en -X : ecorce fendue, plaques de bois nu, bouts casses avec cernes, coeur creux au pied. Renvoie la piece."""
    g = rng(seed)
    k, n = 96, 90
    a = np.arange(k) / k * TAU
    P, T, Z = [], [], []
    lob = 1 + .06 * np.sin(a * 2 + seed) + .05 * np.sin(a * 3 + 1.7 * seed)

    def dent(s):                                             # cassure du bout : longues dents de bois
        q = np.stack([np.cos(a) * 1.4, np.sin(a) * 1.4, np.full(k, s * 3.1 + seed)], 1)
        return 9 * np.clip(fbm(q, 2, seed + 2) + .1, 0, 1) + 7 * np.abs(np.sin(a * 5 + s)) ** 3 * np.clip(fbm(q * 2, 2, seed + 4) + .4, 0, 1)
    d0, d1 = dent(1), dent(2)
    for i in range(n):
        u = i / (n - 1)
        x = -L / 2 - d0 + (L + d0 + d1) * u
        r = (r0 + (r1 - r0) * u + 3.5 * np.exp(-(u / .10) ** 2)) * lob
        q = np.stack([np.cos(a) * r / 5, np.sin(a) * r / 5, x / 26], 1)
        e = fbm(q, 4, seed, ridged=True)
        nu = fbm(np.stack([np.cos(a) * 1.3, np.sin(a) * 1.3, x / 34], 1), 3, seed + 6) + nu_
        b = sstep(.10, .16, nu)                              # ecorce tombee
        rr = r - 2.6 * np.clip(e - .46, 0, .5) * 2 * (1 - b) - 1.7 * b + .3 * fbm(q * (3, 3, .6), 3, seed + 7)
        P.append(np.stack([x, np.cos(a) * rr + 2.5 * np.sin(u * 3 + seed), np.sin(a) * rr + 1.5 * np.sin(u * 4)], 1))
        fil_ = fbm(np.stack([np.cos(a) * r / 1.6, np.sin(a) * r / 1.6, x / 45], 1), 3, seed + 12)      # fil du bois
        rr = rr + b * .7 * fil_
        P[-1:] = []
        P.append(np.stack([x, np.cos(a) * rr + 2.5 * np.sin(u * 3 + seed), np.sin(a) * rr + 1.5 * np.sin(u * 4)], 1))
        T.append(np.where(b > .5, np.clip(.50 + .75 * fil_, 0, 1), np.clip(.9 - e, 0, 1)))
        Z.append(b > .5)

    def bout(B_, s, trou):
        c = B_.mean(0)
        L_ = []
        for u in np.linspace(.94, .02, 18):
            v = c + (B_ - c) * u
            r = np.linalg.norm((B_ - c)[:, 1:], axis=1) * u
            f = np.stack([v[:, 1] / 4, v[:, 2] / 4, 0 * r + s], 1)
            v[:, 0] = c[0] + (B_[:, 0] - c[0]) * u ** 3 + 1.6 * fbm(f, 3, seed + 8) * u + .3 * np.sin(r * 2.2)
            m = r < r0 * trou * (1 + .3 * fbm(f * .6, 2, seed + 9))
            v[:, 0] = np.where(m, v[:, 0] - s * 13, v[:, 0])
            L_.append((v, np.clip(.75 - .02 * r + .14 * np.sin(r * 2.2), 0, 1), m))
        return L_
    A, B_ = bout(P[0], -1, creux), bout(P[-1], 1, 0)
    X = [q[0] for q in A[::-1]] + P + [q[0] for q in B_]
    t = [q[1] for q in A[::-1]] + T + [q[1] for q in B_]
    q = nappe(np.array(X), "ecor", boucle=True, t=np.array(t))
    c = np.array(X)
    if (getN(q)[len(A) * k:-len(B_) * k, 1:] * (c[len(A):-len(B_)].reshape(-1, 3)[:, 1:])).sum() < 0:
        q.data.flip_normals()
    me = q.data
    for m in ("aub", "bmort", "noir2"):
        me.materials.append(M[m])
    mi = np.zeros((len(X) - 1, k), np.int32)
    na, nb = len(A), len(B_)
    mi[:na] = 1
    mi[-nb:] = 1
    mi[na:na + n - 1] = np.where(np.array(Z)[:-1], 2, 0)
    noir = np.array([w[2] for w in A[::-1]])
    mi[:na][noir] = 3
    me.polygons.foreach_set("material_index", mi.reshape(-1))
    return net(q, 42)


def boismort():
    """Tronc mort tombe : bout creux et cernes visibles, ecorce par plaques, moignons de branches, champignons en etagere, une seconde buche dessous."""
    debut()
    g = rng(1400)
    o = []
    q = rondin(84, 21, 16.5, 1401)
    o.append(mode(place(q, (-2, 6, 25), (20, 5, 24)), "fin"))
    q = rondin(58, 12, 10, 1402, .2, .2)
    o.append(mode(place(q, (22, -24, 11), (0, 3, -14)), "fin"))
    for i, (x, y, z, d, L, r) in enumerate(((14, 10, 36, (.35, .10, 1), 33, 6.5), (-16, 8, 38, (-.35, .35, 1), 17, 5.0), (30, 24, 26, (.3, 1, .35), 19, 5.0))):      # moignons
        d = np.array(d, float) / np.linalg.norm(d)
        p = np.array((x, y, z), float)
        K = echine([p - d * 6, p + d * L * .4 + (1, 0, 0), p + d * L * .75 + (0, 2, 0), p + d * L], 20)
        o.append(mode(tronc(K, np.linspace(r * 1.25, r * .72, 20), .9, 1410 + i, M["bmort"]), "fin"))
        c = teinte(aiguille(K[-1] - d * 2, r * .66, r * 1.1, 1420 + i, d + (.25, .1, 0), "aub", 6, .30, .9), .6)
        dur(o, c)
    pe = Peau([q for q in o if q.get("m") == "fin"])
    for i, (x, y, z, s) in enumerate(((-24, -30, 30, 11.5), (-9, -26, 22, 9), (-30, -30, 18, 7.5), (8, -20, 33, 8.5))):      # polypores
        a, nn = pe.pres((x, y, z))
        q = place(ico(4, M["chap"]), (0, 0, 0), s=(s, s, s * .34))
        V = getV(q)
        r = np.hypot(V[:, 0], V[:, 1])
        V[:, 2] = np.where(V[:, 2] < 0, V[:, 2] * .35, V[:, 2])
        V *= (1 + .10 * fbm(V / (s * .7) + i, 2, 1430 + i))[:, None]
        setV(q, V)
        set_col(q, "tint", np.clip(.15 + .75 * (r / s) ** 2 + .12 * np.sin(r * 2.2), 0, 1).astype(np.float32))
        o.append(mode(place(q, a + nn * s * .25, (8, 0, g.uniform(0, 360))), "fin"))
    for i, (x, y, s) in enumerate(((-44, 28, 13), (44, 2, 11), (-30, -34, 9))):
        o.append(place(roc(s * 1.4, s, s * .8, 1440 + i, ("rn", "gris")[i % 2], 11, .6, .92, 4), (x, y, s * .2), (0, 0, 40 * i)))
    livre(o, "BoisMort", (112, 90, 66), 1150, 1024, dist=290, cible=(0, 0, 22))

def souchepetite():
    """Souche abattue : cernes, deux coups de hache a des hauteurs differentes, echarde entre les deux, racines."""
    debut()
    g = rng(1500)
    k = 132
    a = np.arange(k) / k * TAU
    lob = np.abs(np.cos(a * 3 + .5 * np.sin(a * 2 + 1)))

    def haut(x, y):                                          # coupe penchee vers le joueur, marche a droite
        return 35 + x * .08 + y * .22 - (8 + x * .14) * sstep(4, 7, x + 1.6 * np.sin(y / 3.1))
    R0 = 18.5 + 2.6 * lob ** .6
    Z = np.linspace(0, 1, 56)
    sommet = haut(np.cos(a) * R0, np.sin(a) * R0)
    P, T = [], []
    for u in Z:                                              # ecorce fendue en longues plaques, evasee au pied
        z = -8 + (sommet + 8) * u
        f = np.clip(1 - z / 26, 0, 1.4)
        r = R0 + 7.5 * f ** 2 * (.3 + lob ** 2)
        q = np.stack([np.cos(a) * r / 4.6, np.sin(a) * r / 4.6, z / 24], 1)
        e = fbm(q, 4, 1501, ridged=True)
        r = r - 3.0 * np.clip(e - .46, 0, .5) * 2 + .7 * fbm(q * 3, 2, 5)
        x, y = np.cos(a) * r, np.sin(a) * r
        P.append(np.stack([x, y, z * (1 - u ** 6) + haut(x, y) * u ** 6], 1))
        T.append(np.clip(.85 - e * .9, 0, 1))
    B_ = P[-1]
    for u in np.linspace(.985, 0, 30):                       # coupe : cernes, fentes
        x, y = B_[:, 0] * u, B_[:, 1] * u
        r = np.hypot(x, y)
        z = haut(x, y) + .10 * np.sin(r * 2.3) + .7 * fbm(np.stack([x / 4, y / 4, 0 * x], 1), 3, 1503)
        for b, l in ((2.2, 1.0), (4.4, .75), (.3, .6)):
            z = z - 3.2 * np.exp(-(np.abs(np.angle(np.exp(1j * (a - b)))) * r / .9) ** 2) * (u > .12) * (u < l)
        P.append(np.stack([x, y, z], 1))
        T.append(np.clip(.66 + .13 * np.sin(r * 2.3 + .7 * np.sin(a * 3)) - .016 * r, 0, 1))
    q = nappe(np.array(P), "ecor", boucle=True, t=np.array(T))
    if getN(q)[-k:, 2].mean() < 0:
        q.data.flip_normals()
    F0 = (len(Z) - 1) * k
    zone(q, lambda C: (np.arange(len(C)) >= F0) | (C[:, 2] > haut(C[:, 0], C[:, 1]) - .35), "aub")
    o = [mode(net(q, 40), "fin")]
    for i in range(6):                                       # racines, dans le prolongement des cotes
        b = i * TAU / 6 + g.normal() * .10
        L = g.uniform(35, 43)
        K = [polaire(12, b, 17), polaire(23, b + .05, 8), polaire(L * .8, b + g.normal() * .22, 2.5), polaire(L * 1.1, b + g.normal() * .34, -7)]
        o.append(mode(racine(echine(K, 26), np.linspace(9.0, 2.4, 26), 1510 + i, "ecor"), "fin"))
    for i in range(7):                                       # echardes entre les deux coupes
        y = -13 + i * 4.2 + g.normal()
        x = 5.5 - 1.6 * math.sin(y / 3.1)
        dur(o, teinte(aiguille((x, y, 27), g.uniform(1.6, 2.6), g.uniform(8, 17), 1520 + i, (g.normal() * .12, g.normal() * .12, 1), "aub", 4, .5, .6), g.uniform(.3, .9)))
    for i in range(6):                                       # copeaux
        a, r = g.uniform(-2.7, -.3), g.uniform(31, 40)
        q = place(block(g.uniform(6, 11), 4, 1.4, 1530 + i, M["aub"], 3, .3), (math.cos(a) * r, math.sin(a) * r, 1.6), (g.normal() * 12, g.normal() * 12, g.uniform(0, 180)))
        o.append(mode(q, "fin"))
    livre(o, "SouchePetite", (86, 84, 44), 760, 512, dist=250)

# ================================================================== Plantes peintes par sommet
_BOULE = {}


def boule(s, c, r, bas, haut, A=0.0, sub=1, R=None):
    if sub not in _BOULE:
        q = ico(sub)
        _BOULE[sub] = (getV(q).copy(), [tuple(p.vertices) for p in q.data.polygons])
        bpy.data.objects.remove(q)
    V, F = _BOULE[sub]
    P = V if R is None else V @ R.T
    k = np.clip(P[:, 2:3] * .5 + .5, 0, 1) ** 1.3
    s.plus(np.asarray(c, float) + P * r, F, np.asarray(bas) * (1 - k) + np.asarray(haut) * k, A)


def ruban(s, K, W, C, A, creux=0.0, cote=None):
    """Lame le long de K, demi-largeurs W ; creux > 0 : pliee en gouttiere (trois points par section)."""
    K, W = np.asarray(K, float), np.asarray(W, float)[:, None]
    n = len(K)
    T = np.gradient(K, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9
    X = np.cross(T, (0, 0, 1.0)) if cote is None else np.broadcast_to(np.asarray(cote, float), K.shape)
    l = np.linalg.norm(X, axis=1)[:, None]
    X = np.where(l > .05, X / (l + 1e-9), (1.0, 0, 0))
    C = np.broadcast_to(np.asarray(C, float), (n, 3))
    A = np.broadcast_to(np.asarray(A, float), (n,))
    if creux:
        Z = np.cross(X, T)
        Z *= np.sign(Z[:, 2:3] + 1e-6)
        P = np.stack([K - X * W + Z * W * creux, K, K + X * W + Z * W * creux], 1).reshape(-1, 3)
        F = [(i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3) for i in range(n - 1) for j in (0, 1)]
        s.plus(P, F, (C[:, None] * np.array((1.06, .72, .94))[None, :, None]).reshape(-1, 3), np.repeat(A, 3))
    else:
        P = np.stack([K - X * W, K + X * W], 1).reshape(-1, 3)
        s.plus(P, [(i * 2, i * 2 + 1, i * 2 + 3, i * 2 + 2) for i in range(n - 1)], np.repeat(C, 2, 0), np.repeat(A, 2))


def courbe_(p, a, L, l0, l1, n, tors=0.0):
    """Chemin qui part de p, s'incline de l0 a l1 (radians depuis la verticale) dans l'azimut a."""
    t = np.linspace(0, 1, n)
    th = l0 + (l1 - l0) * t ** 1.4
    d = L / (n - 1)
    r, z = np.r_[0, np.cumsum(np.sin(th[1:]) * d)], np.r_[0, np.cumsum(np.cos(th[1:]) * d)]
    q = a + tors * t
    return np.asarray(p, float) + np.stack([np.cos(q) * r, np.sin(q) * r, z], 1)


def brin(s, p, a, L, l0, l1, w, bas, haut, n=4, A=1.0, creux=0.0):
    K = courbe_(p, a, L, l0, l1, n)
    t = np.linspace(0, 1, n)[:, None]
    ruban(s, K, w * np.clip(np.sin(np.pi * np.clip(t[:, 0] * .80 + .22, 0, 1)), .04, 1) ** .8, np.asarray(bas) * (1 - t) + np.asarray(haut) * t, A * t[:, 0] ** 1.6, creux)
    return K


def fronde(s, p, a, L, l0, l1, w, bas, haut, k=6, A=.8):
    """Feuille de carotte : nervure et folioles en dents."""
    n = k + 3
    K = courbe_(p, a, L, l0, l1, n)
    t = np.linspace(0, 1, n)
    c = np.asarray(bas) * (1 - t[:, None]) + np.asarray(haut) * t[:, None]
    q = np.unique(np.r_[0:n:2, n - 1])                       # nervure : une section sur deux suffit
    ruban(s, K[q], (.55 - .4 * t)[q], (c * .8)[q], (A * t ** 1.5)[q])
    T = np.gradient(K, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    X = np.cross(T, (0, 0, 1.0))
    X /= np.linalg.norm(X, axis=1)[:, None] + 1e-9
    P, F, C, W = [], [], [], []
    for i in range(1, n - 1):
        b = w * math.sin(math.pi * min(1, t[i] * .72 + .20)) ** .8
        for sg in (-1, 1):
            j = len(P)
            b_ = b * (1.0 if (i + (sg > 0)) % 2 else .70)
            tip = K[i] + X[i] * sg * b_ + T[i] * b_ * .75 + (0, 0, b * .16 * (-1) ** i)
            P += [K[i] - T[i] * L / n * .10, tip, K[i] + (K[min(i + 1, n - 1)] - K[i]) * .52]
            F.append((j, j + 1, j + 2))
            C += [c[i] * .62, c[i] * 1.28, c[i] * .92]
            W += [A * t[i] ** 1.5] * 3
    s.plus(P, F, C, W)


VERT0, VERT1 = np.array((.020, .036, .010)), np.array((.105, .175, .040))
RANGEES = (-33.3, 0.0, 33.3)                                 # cretes des labours


def herbes():
    """Touffe de hautes herbes : lames vert sourd, pointes seches, epis de graines."""
    reset()
    g, s = rng(1600), Sommets()
    pal = [np.array(c) for c in ((.135, .160, .042), (.095, .135, .038), (.215, .190, .062), (.290, .225, .085))]
    for i in range(52):
        a, r = g.uniform(0, TAU), 20 * g.random() ** .6
        L = g.uniform(66, 104) if i < 38 else g.uniform(34, 52)
        c = pal[int(g.choice(4, p=(.32, .30, .24, .14)))] * g.uniform(.8, 1.2)
        brin(s, (math.cos(a) * r, math.sin(a) * r, -3), a + g.normal() * .7, L, g.uniform(.02, .16), g.uniform(.45, 1.35), g.uniform(1.7, 2.9), c * .16, c * 1.35, 5, 1.0)
    for i in range(11):                                      # epis plumeux, clairs
        a, r = i * 2.4, 11 * g.random() ** .5
        K = brin(s, (math.cos(a) * r, math.sin(a) * r, -3), a + g.normal() * .5, g.uniform(82, 98), .04, g.uniform(.30, .75), .62, (.040, .036, .014), (.330, .250, .105), 4, .9)
        d = K[-1] - K[-2]
        th = math.acos(d[2] / np.linalg.norm(d))
        fronde(s, K[-1] - d * .12, a, 27, th, 1.35, 3.0, (.200, .130, .055), (.560, .410, .205), 8, 1.0)
        s.tige(courbe_(K[-1] - d * .1, a, 21, th, 1.1, 4), [.5, 1.7, 1.3, .2], 3, (.420, .300, .140), 1.0)
    plante("Herbes", s.parts(), 40, 300, .55)


def buisson(plein):
    """Buisson bas aux feuilles sombres. Plein : grappes de baies rouges ; vide : memes branches, sans baies."""
    reset()
    g = rng(1700)
    s = Sommets()
    B_ = [((0, 0, 40), (34, 32, 34)), ((-27, -10, 30), (26, 24, 26)), ((26, -13, 32), (27, 24, 27)), ((8, 25, 34), (29, 25, 28)), ((-18, 21, 30), (24, 22, 24)), ((3, -27, 24), (24, 20, 21))]
    B_ = [((c[0] * .86, c[1] * .86, c[2]), (R[0] * .86, R[1] * .86, R[2])) for c, R in B_]
    for i in range(9):
        a = i * TAU / 9 + g.normal() * .2
        s.tige([polaire(4, a, -5), polaire(13, a, 12), polaire(27, a + .2, 34)], [2.2, 1.7, .8], 4, (.060, .043, .032), 0)
    for i, (c, R) in enumerate(B_):
        V = ico(1)
        P = getV(V).copy()
        F = [tuple(q.vertices) for q in V.data.polygons]
        bpy.data.objects.remove(V)
        k = 1 + .22 * fbm(P * 1.8 + i * 3, 2, 1701)[:, None]
        s.plus(np.array(c) + P * np.array(R) * .56 * k, F, np.array((.007, .015, .006)) * (1 + 1.3 * np.clip(P[:, 2:3], 0, 1)), .10)
    parts = s.parts()
    parts[0] = parts[0] + (.35,)
    pal = [((.018, .046, .020), (.078, .168, .060), (.225, .325, .100)), ((.022, .044, .017), (.108, .174, .046), (.310, .340, .092)), ((.018, .050, .031), (.066, .164, .086), (.185, .315, .150))]
    V, F, C, _ = N.leaves(B_, 1702, 20, pal, 1.12, .30, 1.35)
    parts.append((V, [tuple(q) for q in F.tolist()], C, np.clip((V[:, 2] - 12) / 90, 0, 1) * .55, .62))
    if plein:
        s = Sommets()
        zs, n = [], 0
        for i in range(600):
            c, R = B_[int(g.integers(len(B_)))]
            u = g.normal(size=3) + (0, -.55, 1.0)
            u /= np.linalg.norm(u)
            p = np.array(c) + u * np.array(R) * 1.07
            if u[2] < -.1 or any(((((p - np.array(c2)) / np.array(R2)) ** 2).sum() < 1.0) for c2, R2 in B_) or any(np.linalg.norm(p - z) < 15 for z in zs):
                continue
            zs.append(p)
            for j in range(3 if n % 3 else 2):
                q = p + g.normal(0, 3.7, 3)
                boule(s, q, g.uniform(3.2, 4.5), (.075, .002, .008), (.560, .022, .034), .4)
            n += 1
            if n >= 11:
                break
        q = s.parts()[0]
        parts.append(q + (.12,))
    plante("BuissonPlein" if plein else "BuissonVide", parts, 32, 320, .6)


def ombelle(s, p, a, L):
    K = brin(s, p, a, L, .05, .22, .5, (.030, .045, .014), (.140, .180, .060), 3, .7)
    e = K[-1]
    for i in range(15):
        q, r = i * 2.4, 7.6 * math.sqrt((i + .3) / 15)
        c = e + np.array((math.cos(q) * r, math.sin(q) * r, 3.4 - r * r * .055))
        w = 1.5 + .5 * math.sin(i * 1.7)
        s.plus(np.array([c + (math.cos(b) * w, math.sin(b) * w, 0) for b in np.arange(4) * TAU / 4 + i] + [c + (0, 0, 1.2)]), [(j, (j + 1) % 4, 4) for j in range(4)], [(.30, .29, .22)] * 4 + [(.74, .72, .60)], .8)
        if i % 3:
            continue
        s.plus([e - (0, 0, 5), c + (.5, 0, -.5), c - (.5, 0, .5)], [(0, 1, 2)], (.100, .140, .045), .7)


def racine_(s, p, r, h, seed, penche=(0, 0)):
    """Collet de carotte qui depasse : orange vif, anneaux, attache verte."""
    g = rng(seed)
    pr = [(.80, -7), (1.0, h * .40), (.90, h * .78), (.46, h), (.10, h * .93)]
    n = 6
    a = np.arange(n) / n * TAU + g.uniform(0, 1)
    P = np.array([(math.cos(b) * r * k, math.sin(b) * r * k, z) for k, z in pr for b in a])
    P[:, 0] += P[:, 2] * penche[0]
    P[:, 1] += P[:, 2] * penche[1]
    C = np.array([(.30, .060, .008), (.70, .150, .014), (.88, .265, .034), (.48, .190, .030), (.085, .105, .020)])
    s.plus(P + np.asarray(p, float), [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(4) for j in range(n)] + [tuple(4 * n + j for j in range(n))], np.repeat(C, n, 0) * np.tile(1 + .14 * np.sin(a * 3), 5)[:, None], 0)


def carottessauvages():
    """Quatre touffes plumeuses, collets orange qui sortent de terre, deux ombelles blanches."""
    reset()
    g, s, r = rng(1800), Sommets(), Sommets()
    for i, (x, y, k) in enumerate(((-15, -8, 1.0), (13, 4, 1.1), (-5, 17, .85), (9, -20, .9))):
        racine_(r, (x, y, 0), 5.0 * k, 8.5 * k, 1801 + i, (g.normal() * .15, g.normal() * .15))
        for j in range(7):
            a = j * TAU / 7 + g.normal() * .25
            fronde(s, (x + math.cos(a) * 1.5, y + math.sin(a) * 1.5, 7 * k), a, g.uniform(21, 31) * k, .45, g.uniform(1.4, 2.0), 7.0 * k, VERT0 * 1.4, np.array((.130, .205, .046)) * g.uniform(.75, 1.3), 6)
    ombelle(s, (-10, 4, 4), 2.0, 38)
    ombelle(s, (5, -4, 4), -.6, 31)
    plante("CarottesSauvages", [s.parts()[0] + (.6,), r.parts()[0] + (.1,)], 14, 190)


def feuille_(s, p, d, L, w, c, A, chute=.5, n=4, creux=.28):
    """Feuille simple, pliee sur sa nervure, de p dans la direction d."""
    d = np.asarray(d, float) / np.linalg.norm(d)
    t = np.linspace(0, 1, n)
    K = np.asarray(p, float) + d * (t * L)[:, None] - np.array((0, 0, 1.0)) * (chute * L * t ** 2)[:, None]
    ruban(s, K, w * np.array([.12, 1.0, .72, .03] if n == 4 else np.sin(np.pi * np.clip(t * .9 + .06, 0, 1))), np.asarray(c) * (.50 + .75 * t)[:, None], A * (.4 + .6 * t), creux)


def pousse():
    """Jeune arbre d'une soixantaine de centimetres, lie a un tuteur."""
    reset()
    g, s = rng(1900), Sommets()
    e = lambda k, l, a: (np.array((.040, .030, .022)) + np.array((.110, .080, .052)) * np.clip(.5 + .5 * np.sin(a * 2 + l / 4), 0, 1)[..., None])
    K = echine([(0, 0, -6), (1, 0, 14), (-2, 1, 32), (1, -1, 50)], 8)
    s.tige(K, np.linspace(2.5, .8, 8), 6, e, np.linspace(0, .5, 8))
    s.tige([(6.5, 3, -6), (5, 2, 44)], [1.5, 1.2], 4, (.170, .125, .080), 0)
    for z in (22, 25):
        s.tige([(-3.4, -1.4, z), (2, -2.6, z + .6), (7.4, 1, z), (3, 4.4, z - .4), (-3.0, 2.4, z)], [.7] * 5, 3, (.300, .240, .150), 0)
    pal = [(.080, .155, .038), (.115, .185, .040), (.060, .125, .045)]
    bouts = [K[-1]]
    for i, (k, a, L) in enumerate(((4, .4, 17), (5, 2.6, 16), (5, -1.6, 18), (6, 1.4, 13), (6, -2.7, 12))):
        q = courbe_(K[k], a, L, 1.0, .55, 4)
        s.tige(q, [1.0, .8, .6, .3], 4, (.090, .066, .044), .5)
        bouts += [q[2], q[3]]
    for i, p in enumerate(bouts):
        for j in range(4 if i else 6):
            a = j * 2.4 + i * 1.1 + g.normal() * .3
            feuille_(s, p, (math.cos(a), math.sin(a), g.uniform(.15, .8)), g.uniform(9, 14), g.uniform(3.4, 4.6), np.array(pal[(i + j) % 3]) * g.uniform(.8, 1.25), .8, g.uniform(.3, .7))
    plante("Pousse", s.parts(), 28, 210, .55)


def pousse2():
    """Jeune arbre d'un metre soixante, tronc tors, feuillage encore clairseme."""
    reset()
    g, s = rng(1950), Sommets()

    def ec(seed):
        return lambda k, l, a: np.array((.030, .023, .018)) + np.array((.130, .098, .070)) * np.clip(.42 + .45 * np.sin(a * 3 + l / 9 + seed) + .25 * np.sin(l / 5 + a), 0, 1)[..., None]
    K = echine([(0, 0, -6), (5, -2, 22), (-3, 4, 58), (6, 0, 92), (2, 2, 122)], 12)
    s.tige(K, np.interp(np.linspace(0, 1, 12), [0, .12, .6, 1], [9.5, 6.4, 4.6, 2.4]), 8, ec(0), np.linspace(0, .15, 12), lambda l, a: 1 + .12 * np.cos(a * 3 + l / 11))
    for i in range(5):
        a = i * TAU / 5 + g.normal() * .2
        s.tige([polaire(4, a, 7), polaire(12, a, 0), polaire(20, a + .3, -6)], [3.6, 2.4, .8], 4, (.060, .045, .034), 0)
    B_ = [((4, 2, 132), (29, 28, 25))]
    for i, (k, a, L) in enumerate(((6, -.9, 40), (7, 1.2, 42), (8, 2.9, 40), (9, -2.3, 36), (9, .3, 34))):
        q = courbe_(K[k], a, L, 1.05, .40, 6)
        s.tige(q, np.linspace(3.0, 1.0, 6), 5, ec(i + 1), np.linspace(.05, .3, 6))
        B_.append((tuple(q[-1] + (0, 0, 6)), (22 + 3 * (i % 2), 21, 17)))
    for i, (c, R) in enumerate(B_):
        boule(s, c, np.array(R) * .66, (.014, .030, .013), (.040, .076, .026), .3)
    pal = [((.021, .052, .020), (.094, .194, .058), (.275, .370, .105)), ((.025, .052, .017), (.134, .206, .048), (.355, .380, .098))]
    V, F, C, _ = N.leaves(B_, 1951, 19, pal, .62, .35, 1.35)
    plante("Pousse2", [s.parts()[0] + (.25,), (V, [tuple(q) for q in F.tolist()], C, np.clip((V[:, 2] - 30) / 130, 0, 1) * .7, .6)], 78, 480)


# ================================================================== Cultures (une case, trois rangs sur les cretes du labour)
def pieds(g, n, dy=5.0, dx=.30):
    """n pieds par rang, en quinconce."""
    for k, y in enumerate(RANGEES):
        for i in range(n):
            yield -50 + (i + .5 + (.25 if k % 2 else -.10) + g.uniform(-dx, dx)) * 100 / n, y + g.uniform(-dy, dy)


def ble(e):
    """Ble : 0 pousses, 1 herbe drue, 2 tiges vertes a epis verts, 3 or mur, epis lourds."""
    reset()
    g, s = rng(2000 + e), Sommets()
    if e == 0:
        for x, y in pieds(g, 7):
            for j in range(3):
                brin(s, (x + g.normal(), y + g.normal(), -2), g.uniform(0, TAU), g.uniform(11, 17), .1, g.uniform(.4, 1.1), 1.25, (.060, .105, .022), (.280, .440, .090), 3, .5)
    elif e == 1:
        for x, y in pieds(g, 9, 6):
            for j in range(4):
                brin(s, (x + g.normal() * 1.5, y + g.normal() * 1.5, -2), g.uniform(0, TAU), g.uniform(24, 42), .06, g.uniform(.4, 1.2), 1.25, (.022, .042, .010), np.array((.150, .250, .052)) * g.uniform(.8, 1.25), 4, .8)
    else:
        mur = e == 3
        for x, y in pieds(g, 10 if e == 2 else 12, 9):
            a = g.uniform(0, TAU)
            h = g.uniform(56, 68) if not mur else g.uniform(66, 82)
            c0, c1 = ((.026, .044, .012), (.180, .235, .060)) if not mur else ((.085, .052, .016), (.640, .400, .105))
            k = g.uniform(.82, 1.18)
            K = brin(s, (x * .94, y, -2), a, h, .02, .24 if not mur else .34, .75, c0, np.array(c1) * k, 4, .8)
            for j in range(2 if not mur else 1):
                b = a + 2.2 + j * 2.6
                brin(s, K[1 + j], b, g.uniform(20, 30), .5, 1.9, 1.35, np.array(c1) * .35, np.array(c1) * .85, 4, .9)
            d = K[-1] - K[-2]
            th = math.acos(d[2] / np.linalg.norm(d))
            E = courbe_(K[-1] - d * .06, a, 23 if mur else 14, th, th + (1.45 if mur else .25), 5)
            r = np.array([1.2, 3.3, 2.9, 2.9, .4]) * (1.0 if mur else .74)
            b0, b1 = ((.300, .130, .024), (.960, .570, .140)) if mur else ((.070, .100, .025), (.260, .330, .095))
            zig = np.where((np.arange(5)[:, None] + np.arange(3)[None]) % 2 == 0, 1.0, 0.0)
            s.tige(E, r, 3, (np.array(b0) + (np.array(b1) - np.array(b0)) * zig[..., None]) * k, .95)
            if mur:                                          # barbes
                T = E[-1] - E[-2]
                T /= np.linalg.norm(T)
                for q in range(3):
                    u = T + g.normal(0, .30, 3)
                    s.plus([E[1 + q] + (.7, 0, 0), E[1 + q] - (.7, 0, 0), E[1 + q] + u * 14], [(0, 1, 2)], np.array((.92, .620, .210)) * k, 1.0)
    plante("Ble%d" % e, s.parts(), (8, 18, 36, 42)[e], 300, .6)


def carotte(e):
    """Carotte : 0 pousses, 1 petites touffes, 2 touffes, 3 collets orange qui sortent de terre."""
    reset()
    g, s, r = rng(2100 + e), Sommets(), Sommets()
    for i, (x, y) in enumerate(pieds(g, 3 if e else 4, 2.5, .10)):
        if e == 0:
            for j in range(4):
                a = j * TAU / 4 + g.normal() * .3
                fronde(s, (x, y, -1), a, g.uniform(9, 13), .5, 1.2, 3.4, (.060, .105, .024), (.270, .440, .105), 2, .5)
            continue
        k = (0, .52, .82, 1.0)[e]
        z = 9.5 if e == 3 else 0
        if e == 3:
            racine_(r, (x, y - 3, 0), g.uniform(6.4, 7.8), g.uniform(11, 14), 2110 + i, (g.normal() * .12, -.10 + g.normal() * .1))
        n = (0, 5, 7, 5)[e]
        for j in range(n):
            a = (j * TAU / n if e < 3 else math.pi / 2 + (j / (n - 1) - .5) * 4.5) + g.normal() * .20 + (i if e < 3 else 0)
            fronde(s, (x + math.cos(a) * 1.4, y + math.sin(a) * 1.4, z), a, g.uniform(26, 36) * k, .22 if e < 3 else .10, g.uniform(1.0, 1.75), 7.6 * k, VERT0 * 1.3, np.array((.105, .205, .046)) * g.uniform(.75, 1.3), (0, 5, 6, 6)[e], .8)
    P = [s.parts()[0] + (.6,)]
    if e == 3:
        P.append(r.parts()[0] + (.1,))
    plante("Carotte%d" % e, P, (4, 9, 14, 18)[e], 280)


def courge_(s, c, r, h, seed, cote=10, seg=20, vert=0.0, penche=(0, 0, 0)):
    """Courge a cotes, orange sale, queue tordue."""
    g = rng(seed)
    pr = np.array([(.30, .00), (.78, .06), (1.0, .34), (.99, .60), (.80, .86), (.46, .98), (.16, .90)])
    a = np.arange(seg) / seg * TAU
    rib = np.abs(np.cos(a * cote / 2)) ** .55
    k = 1 - .20 * (1 - rib)
    P = np.array([(math.cos(b) * r * q * k[j], math.sin(b) * r * q * k[j], z * h + .05 * h * rib[j] * (z > .8)) for q, z in pr for j, b in enumerate(a)])
    P[:, :2] *= 1 + .06 * np.sin(np.arctan2(P[:, 1], P[:, 0]) * 2 + seed)[:, None]
    H_ = np.repeat(pr[:, 1], seg)[:, None]
    R_ = np.tile(rib, len(pr))[:, None]
    C = (np.array((.130, .026, .005)) * (1 - R_) + np.array((.900, .270, .026)) * R_) * (.30 + .80 * H_ ** .8)
    b_ = np.clip(1.5 * fbm(P / (4.5, 4.5, 11) + seed * 3, 3, seed + 3)[:, None] + .10, 0, 1) * .62 + .45 * np.clip(1 - H_ / .30, 0, 1)
    C = C * (1 - b_) + np.array((.150, .070, .026)) * (.5 + .6 * R_) * b_
    m = np.clip(vert * 1.6 - .3 + .9 * fbm(P / 9 + seed, 2, seed)[:, None] + (H_ > .92) * .35 - .10, 0, 1)
    C = C * (1 - m) + (np.array((.030, .055, .014)) * (1 - R_) + np.array((.170, .230, .050)) * R_) * (.4 + .7 * H_) * m
    Rm = np.array(mathutils.Euler([math.radians(q) for q in penche]).to_matrix())
    c = np.asarray(c, float)
    s.plus(P @ Rm.T + c, [(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j) for i in range(len(pr) - 1) for j in range(seg)] + [tuple((len(pr) - 1) * seg + j for j in range(seg))], C, 0)
    q = g.uniform(0, TAU)
    K = np.array([(0, 0, h * .86), (0, 0, h * 1.06), (math.cos(q) * r * .16, math.sin(q) * r * .16, h * 1.20), (math.cos(q) * r * .42, math.sin(q) * r * .42, h * 1.22)])
    s.tige(K @ Rm.T + c, np.array([.17, .10, .085, .10]) * r, 5, (.125, .130, .045), 0)


def feuille_courge(s, p, a, r, seed, c, A=.4, h=14):
    """Grande feuille a cinq lobes sur sa queue, en cloche."""
    g = rng(seed)
    p = np.asarray(p, float)
    e = p + (math.cos(a) * h * .55, math.sin(a) * h * .55, h)
    s.tige([p, (p + e) / 2 + (0, 0, 2), e], [.9, .8, .6], 3, (.110, .150, .045), A * .5)
    n = 11
    b = a + np.linspace(-2.75, 2.75, n)
    R = r * np.where(np.arange(n) % 2 == 0, g.uniform(.92, 1.10, n), .70)
    P = [e] + [e + (math.cos(q) * R[i] * .62, math.sin(q) * R[i] * .62, 1.8 - .4 * (i % 2)) for i, q in enumerate(b)] + [e + (math.cos(q) * R[i], math.sin(q) * R[i], -r * .26 - (0 if i % 2 else r * .10) + g.normal() * .6) for i, q in enumerate(b)]
    F = [(0, 1 + i, 2 + i) for i in range(n - 1)] + [(1 + i, 1 + n + i, 2 + n + i, 2 + i) for i in range(n - 1)]
    c = np.asarray(c, float)
    C = [c * 1.15] + [c * (.95 if i % 2 == 0 else .55) for i in range(n)] + [c * (1.45 if i % 2 == 0 else .85) for i in range(n)]
    s.plus(P, F, C, [A * .6] + [A * .8] * n + [A] * n)


def courge(e):
    """Courge : 0 deux feuilles, 1 rosette, 2 lianes et fleurs jaunes, 3 grosses courges orange."""
    reset()
    g, s, f = rng(2200 + e), Sommets(), Sommets()
    pal = [np.array(c) for c in ((.058, .125, .036), (.085, .145, .034), (.045, .108, .044))]
    if e == 0:
        for i, (x, y) in enumerate(((-24, -2), (22, 3), (0, 31), (-2, -32))):
            for j in range(2):
                a = i + j * math.pi
                feuille_(s, (x, y, 2), (math.cos(a), math.sin(a), .55), 11, 4.4, (.135, .245, .055), .4, .5)
            s.tige([(x, y, -4), (x, y, 3)], [.8, .6], 4, (.150, .210, .080), 0)
        return plante("Courge0", s.parts(), 4, 280)
    lianes = {1: [(.3, 22), (2.3, 24), (-1.7, 22)], 2: [(.2, 44), (2.0, 46), (-2.6, 44), (-1.1, 42)], 3: [(.3, 46), (1.8, 46), (3.1, 45), (-1.0, 38), (-2.1, 42)]}[e]
    n = 0
    for i, (a, L) in enumerate(lianes):
        t = np.linspace(0, 1, 8)
        q = a + .55 * np.sin(t * 4 + i)
        K = np.stack([np.cos(q) * L * t, np.sin(q) * L * t, 3 + 3.2 * np.abs(np.sin(t * 7 + i)) * (1 - t)], 1)
        s.tige(K, np.linspace(1.7, .7, 8), 4, (.095, .130, .040), 0)
        for j in range(1, 7 if e > 1 else 6, 1 if e == 1 else 2 if e == 3 else 1):
            if e == 2 and j in (3, 5):
                continue
            b = q[j] + (1.1 if j % 2 else -1.1)
            r = {1: 10.5, 2: 13.5, 3: 12.5}[e] * g.uniform(.82, 1.12)
            lim = 53 - r
            c = np.clip(K[j], (-lim, -lim, 0), (lim, lim, 99))
            feuille_courge(s, c, b, r, 2210 + n, pal[n % 3] * g.uniform(.85, 1.25), .4, {1: 9, 2: 14, 3: 11}[e] * g.uniform(.8, 1.3))
            n += 1
    if e == 2:
        for i, (x, y, z) in enumerate(((22, -20, 15), (-26, 12, 16), (-8, -32, 14), (26, 26, 15))):       # fleurs
            for j in range(5):
                a = j * TAU / 5 + i
                feuille_(f, (x, y, z), (math.cos(a), math.sin(a), .75), 9, 3.2, (.900, .470, .035), .4, .15)
            s.tige([(x, y, 2), (x, y, z)], [.7, .7], 3, (.110, .150, .045), .2)
        courge_(f, (10, -8, 0), 8, 9, 2290, 8, 10, .9)
        courge_(f, (-16, -14, 0), 6.5, 8, 2291, 8, 12, .9)
    if e == 3:
        courge_(f, (-14, 6, -3), 25, 34, 2300, 10, 20, 0, (-10, 6, 0))
        courge_(f, (27, -19, -3), 19, 25, 2301, 9, 18, .06, (-14, -8, 0))
        courge_(f, (22, 28, -2), 13, 17, 2302, 7, 14, .26, (8, 12, 0))
    P = [s.parts()[0] + (.6,)]
    if f.n:
        P.append(f.parts()[0] + (.15,))
    plante("Courge%d" % e, P, (4, 9, 13, 16)[e], 300)


def lin(e):
    """Lin : 0 pousses, 1 brins fins, 2 tiges droites en boutons, 3 nappe de fleurs bleues."""
    reset()
    g, s, f = rng(2300 + e), Sommets(), Sommets()
    if e < 2:
        for x, y in pieds(g, (7, 9)[e], 6):
            for j in range((3, 5)[e]):
                a = g.uniform(0, TAU)
                L = (g.uniform(9, 14), g.uniform(20, 31))[e]
                K = brin(s, (x + g.normal() * 2, y + g.normal() * 2, -2), a, L, .05, (.8, .30)[e], (1.05, .65)[e], ((.060, .120, .050), (.036, .072, .030))[e], ((.260, .440, .180), (.190, .330, .135))[e], 3, .6)
                if e:
                    for q in (1, 2):
                        u = np.array((math.cos(a + q * 2), math.sin(a + q * 2), .9))
                        s.plus([K[q], K[q] + u * 5 + (1, 0, 0), K[q] + u * 6.5], [(0, 1, 2)], (.130, .235, .095), .5)
    else:
        for x, y in pieds(g, 15 if e == 2 else 14, 11):
            a = g.uniform(0, TAU)
            h = g.uniform(42, 56) if e == 2 else g.uniform(50, 66)
            K = brin(s, (x, y, -2), a, h, .02, .22, .55, (.020, .040, .018), (.135, .215, .085), 4, .8)
            for q in range(9 if e == 2 else 5):
                k = g.uniform(.15, .95)
                p = np.array([np.interp(k * 3, range(4), K[:, i]) for i in range(3)])
                u = np.array((math.cos(a + q * 2.4), math.sin(a + q * 2.4), 1.1))
                s.plus([p, p + u * 4 + (1.7, 0, 0), p + u * 8.0], [(0, 1, 2)], np.array((.110, .210, .085)) * (.5 + .9 * k), k)
            for q in range(2 if e == 3 else 1):
                p = K[-1] if q == 0 else K[-1] * .35 + K[-2] * .65 + np.array((math.cos(a + 2) * 7, math.sin(a + 2) * 7, 5))
                if q:
                    s.plus([K[-2], p + (.4, 0, 0), p - (.4, 0, 0)], [(0, 1, 2)], (.120, .190, .080), .8)
                if e == 2:
                    s.plus([p + (1.9, 0, 0), p + (-1, 1.6, 0), p + (-1, -1.6, 0), p + (0, 0, 5.5), p - (0, 0, 2.5)], [(0, 1, 3), (1, 2, 3), (2, 0, 3), (1, 0, 4), (2, 1, 4), (0, 2, 4)], [(.120, .220, .300)] * 3 + [(.210, .330, .720), (.060, .100, .040)], .8)
                    continue
                d = np.array((g.normal() * .35, -.30 + g.normal() * .3, 1.0))
                d /= np.linalg.norm(d)
                X = np.cross(d, (0, 1.0, .1))
                X /= np.linalg.norm(X)
                Y = np.cross(d, X)
                R = g.uniform(5.2, 6.8) * (1 if q == 0 else .85)
                k = g.uniform(.85, 1.15)
                P, F, C = [p], [], [(.340, .400, .700)]
                for j in range(5):
                    b = np.array((-.52, 0, .52)) + j * TAU / 5
                    i0 = len(P)
                    P += [p + (X * math.cos(b[i]) + Y * math.sin(b[i])) * R * (.88, 1.05, .88)[i] + d * R * (.38, .20, .38)[i] for i in range(3)]
                    C += [np.array((.050, .120, .660)) * k, np.array((.170, .330, .960)) * k, np.array((.070, .160, .760)) * k]
                    F += [(0, i0, i0 + 1), (0, i0 + 1, i0 + 2)]
                f.plus(P, F, C, .9)
    P = [s.parts()[0] + (.6,)]
    if f.n:
        P.append(f.parts()[0] + (.6,))
    plante("Lin%d" % e, P, (4, 12, 26, 32)[e], 290)


# ================================================================== Terre labouree
def boucle_png(nom, lo):
    """Accorde les bords opposes des trois textures d'une dalle (partie utile de .04 a .96) ; la tranche reprend la bande du bord."""
    uv = lo.data.uv_layers.active.data
    U_ = np.empty(len(uv) * 2, np.float32)
    uv.foreach_get("uv", U_)
    uv.foreach_set("uv", np.where(U_ < .038, .058, np.where(U_ > .962, .942, U_)).astype(np.float32))
    for c in "CNM":
        p = os.path.join(OUT, "T_%s_%s.png" % (nom, c))
        i = bpy.data.images.load(p)
        i.colorspace_settings.name = "Non-Color"
        i.alpha_mode = "CHANNEL_PACKED"
        A = pixels(i).copy()
        bpy.data.images.remove(i)
        n = A.shape[0]
        a, b = int(round(.04 * n)), int(round(.96 * n))
        for ax in (0, 1):
            B = A.swapaxes(0, ax)
            e0, e1 = B[a:a + 3].mean(0), B[b - 3:b].mean(0)
            k = 9
            fl = lambda e: np.stack([np.convolve(np.pad(e[:, q], k, "edge"), np.ones(2 * k + 1) / (2 * k + 1), "valid") for q in range(e.shape[1])], 1)
            d = (fl(e1) - fl(e0)) / 2
            w = int(.22 * n)
            t = np.linspace(1, 0, w)[:, None, None] ** 1.5
            B[a:a + w] += d[None] * t
            B[b - w:b] -= d[None] * t[::-1]
            B[:a] = np.minimum(B[:a], 1)
        save_png("T_%s_%s" % (nom, c), A)


def labour(humide):
    """Terre labouree, une case : trois sillons selon X, mottes cassees ; bords identiques, les dalles se touchent sans joint."""
    debut()
    g = rng(2400)                                            # memes sillons pour les deux etats
    pas = .5
    E = 66
    c = np.arange(-E, E + .01, pas)
    n = len(c)
    X, Y = np.meshgrid(c, c, indexing="ij")
    u, v = X * TAU / 100, Y * TAU / 100

    def tor(k, oc, seed):                                    # bruit qui boucle sur 100
        P = np.stack([(2.2 + np.cos(v)) * np.cos(u), (2.2 + np.cos(v)) * np.sin(u), np.sin(v)], -1).reshape(-1, 3)
        return fbm(P * k + seed, oc, seed).reshape(n, n)

    def crete(x, y):
        ph = y * TAU * 3 / 100 + .22 * np.sin(x * TAU / 100) + .14 * np.sin(2 * x * TAU / 100 + y * TAU / 100 + 1)
        return 2.9 + 2.3 * np.cos(ph + .30 * np.sin(ph))
    H_ = crete(X, Y) + .9 * tor(2.2, 4, 3)
    T = .45 + .30 * tor(1.6, 3, 5)
    for i in range(520):
        x0, y0 = g.uniform(-50, 50, 2)
        r = 1.1 + 4.2 * g.random() ** 3.2
        if g.random() > .12 + .17 * crete(x0, y0):
            continue
        q = g.uniform(0, TAU) + np.arange(6) / 6 * TAU + g.normal(0, .2, 6)
        o_ = r * g.uniform(.7, 1.1, 6)
        sl = g.uniform(.8, 1.7, 6)
        pn = g.normal(0, .16, 2)
        ht = r * g.uniform(.45, .80)
        z0, tt = float(crete(x0, y0)), g.uniform(-.18, .18)
        for dx in (-100, 0, 100):
            for dy in (-100, 0, 100):
                x, y = x0 + dx, y0 + dy
                if abs(x) > E + r * 2 or abs(y) > E + r * 2:
                    continue
                i0, i1 = (int(np.clip((x + s_ * r * 2 + E) / pas, 0, n)) for s_ in (-1, 1))
                j0, j1 = (int(np.clip((y + s_ * r * 2 + E) / pas, 0, n)) for s_ in (-1, 1))
                if i1 <= i0 or j1 <= j0:
                    continue
                a, b = X[i0:i1, j0:j1] - x, Y[i0:i1, j0:j1] - y
                m = np.max([(np.cos(q[k]) * a + np.sin(q[k]) * b - o_[k]) * sl[k] for k in range(6)], 0)
                z = z0 - .6 + ht + pn[0] * a + pn[1] * b - np.maximum(m, 0) * 1.6 - .22 * np.maximum(m + r * .5, 0)
                w = z > H_[i0:i1, j0:j1]
                H_[i0:i1, j0:j1] = np.where(w, z, H_[i0:i1, j0:j1])
                T[i0:i1, j0:j1] = np.where(w, .5 + tt, T[i0:i1, j0:j1])
    H_ = np.minimum(H_ + .28 * tor(9, 3, 7), 8.0)
    if not humide:                                           # croute craquelee dans les creux
        P = np.stack([(2.2 + np.cos(v)) * np.cos(u), (2.2 + np.cos(v)) * np.sin(u), np.sin(v)], -1).reshape(-1, 3)
        d1, d2, _ = cellules(P, .40, 5)
        H_ -= (.8 * np.clip(1 - (d2 - d1) / .12, 0, 1)).reshape(n, n) * np.clip((4.2 - crete(X, Y)) / 2, 0, 1)
    else:
        H_ = np.maximum(H_, 1.0 + 0 * H_)
    q = nappe(np.stack([X, Y, H_], -1), "thum" if humide else "tsec", t=np.clip(T, 0, 1))
    if getN(q)[:, 2].mean() < 0:
        q.data.flip_normals()
    if humide:
        zone(q, lambda C: C[:, 2] < 1.012, "flaq")
    o = [mode(net(q, 24), "img")]
    for i in range(9 if not humide else 4):                  # brins de paille
        x, y, a = g.uniform(-42, 42), g.uniform(-42, 42), g.uniform(0, TAU)
        z = H_[int((x + E) / pas), int((y + E) / pas)]
        o.append(mode(tube([(x - math.cos(a) * 5, y - math.sin(a) * 5, z + .6), (x, y, z + 1.2), (x + math.cos(a) * 5, y + math.sin(a) * 5, z + .4)], [.42, .5, .36], 5, M["paille"]), "img"))
    nx, ny = 7, 25                                           # leger : profil des sillons, jupe jusqu'a -6
    x, y = np.linspace(-50, 50, nx), np.linspace(-50, 50, ny)
    A, B = np.meshgrid(x, y, indexing="ij")
    Z = crete(A, B) + .9
    V = np.stack([A, B, Z], -1).reshape(-1, 3).tolist()
    UV = np.stack([.04 + .92 * (A + 50) / 100, .04 + .92 * (B + 50) / 100], -1).reshape(-1, 2).tolist()
    F = [(i * ny + j, (i + 1) * ny + j, (i + 1) * ny + j + 1, i * ny + j + 1) for i in range(nx - 1) for j in range(ny - 1)]
    for lig, du, dv in (([i * ny for i in range(nx)], 0, -.035), ([i * ny + ny - 1 for i in range(nx)][::-1], 0, .035), (list(range(ny))[::-1], -.035, 0), ([(nx - 1) * ny + j for j in range(ny)], .035, 0)):
        b = len(V)
        for k in lig:
            V += [V[k], [V[k][0], V[k][1], -6.0]]
            UV += [UV[k], [UV[k][0] + du, UV[k][1] + dv]]
        F += [(b + 2 * i + 1, b + 2 * i + 3, b + 2 * i + 2, b + 2 * i) for i in range(len(lig) - 1)]
    q = mesh("dalle", V, F, M["tsec"], True, UV)
    o.append(mode(q, "lo"))
    livre(o, "LabourHumide" if humide else "LabourSec", (100, 100, 6), 420, 512, cale=False, cache=False, dist=270, touche=.7, saillie=5.5, apres=boucle_png, uv=True)


# ================================================================== Grottes
def tunnel(o, xs, W, H0, sol_, mat0, bord, seed):
    """Boyau noir vu de l'interieur : sections en arche le long de xs, demi-largeurs W, hauteurs H0, sols sol_ ; roche jusqu'a x = bord, noir ensuite."""
    def peau(nx, k, rug):
        x = np.linspace(xs[0], xs[-1], nx)
        w, h, z0 = (np.interp(-x, -np.asarray(xs, float), q) for q in (W, H0, sol_))
        a = np.linspace(-.06, 1.06, k) * math.pi
        Y = np.cos(a)[None] * w[:, None] * (1 + .10 * np.sin(a * 5 + 1)[None])
        Z = z0[:, None] + np.maximum(np.sin(a), 0)[None] ** .82 * h[:, None] - 3 * (np.sin(a) < 0)[None]
        X = np.repeat(x[:, None], k, 1)
        P = np.stack([X, Y, Z], -1)
        if rug:
            e = fbm(P.reshape(-1, 3) / 30 + seed, 4, seed).reshape(nx, k)
            c = np.stack([X, 0 * Y, np.repeat((z0 + h * .4)[:, None], k, 1)], -1)
            P = P + (c - P) / (np.linalg.norm(c - P, axis=2, keepdims=True) + 1) * (e * rug)[..., None]
        q = nappe(P, mat0, boucle=True)
        F = P[-1]                                            # fond
        f = mesh("fond", np.concatenate([F, F.mean(0)[None]]), [(i, (i + 1) % k, k) for i in range(k)], M["noir2"])
        m = np.array((xs[0], 0, 80.0))
        for s in (q, f):
            C = getV(s)
            if ((C.mean(0) - C + (30, 0, 0) if s is f else np.stack([0 * C[:, 0], -C[:, 1], 90 - C[:, 2]], 1)) * getN(s)).sum() < 0:
                s.data.flip_normals()
        return q, f
    q, f = peau(40, 60, 9)
    zone(q, lambda C: C[:, 0] < bord + 14 * fbm(C / 26, 3, seed + 1), "noir2")
    o += [mode(q, "img"), mode(f, "img")]
    q, f = peau(4, 11, 0)
    o += [mode(q, "lo"), mode(f, "lo")]


def rocs(o, L, seed, cuts=15, sub=5, rug=1.0):
    """Liste de rochers : (x, y, z du centre, l, p, h, matiere, rotation)."""
    for i, (x, y, z, w, d, h, m, r) in enumerate(L):
        o.append(place(roc(w, d, h, seed + i, m, cuts, .48, .88, sub, rug), (x, y, z), r))


def marche_(o, x, y, z, w, d, h, seed, mat="gris", a=0.0):
    q = block(w, d, h, seed, M[mat], 13, 1.35)                 # w selon X
    teinte(q, float(rng(seed).uniform(.2, .8)))
    o.append(mode(place(q, (x, y, z), (0, 0, a)), "roc"))


def entreegrotte():
    """Gueule de roche ouverte vers +X : marches qui montent au seuil puis plongent dans le noir, etai de bois, lanterne, racines."""
    debut()
    g = rng(3000)
    o = []
    tunnel(o, (78, 40, -10, -58), (92, 88, 80, 66), (206, 204, 190, 160), (47, 40, 18, -4), "rns", 58, 3001)
    rocs(o, [(6, -152, 118, 190, 122, 300, "rnm", (0, 5, -10)), (2, 156, 104, 184, 128, 262, "rn", (0, -4, 12)),
             (-6, -52, 322, 168, 190, 128, "rnm", (7, 8, 12)), (-22, 74, 304, 150, 180, 112, "rn", (-9, 4, -14)),
             (-142, -56, 128, 158, 210, 292, "rn", (0, 0, 20)), (-146, 88, 96, 148, 200, 226, "rnm", (0, 0, -14)), (-84, 6, 330, 130, 170, 120, "rnm", (0, -10, 40)),
             (92, -178, 52, 124, 88, 150, "rn", (6, 0, 24)), (98, 176, 44, 130, 92, 128, "rnm", (-6, 0, -20)),
             (164, -172, 26, 86, 76, 84, "rnm", (0, 0, 50)), (176, 164, 18, 78, 80, 64, "rn", (0, 0, 10)), (208, -132, 8, 40, 46, 36, "rns", (0, 0, 70)), (120, -122, 30, 50, 44, 74, "rns", (4, 0, 12)), (128, 126, 26, 54, 46, 66, "rns", (0, 0, 40)),
             (-60, -206, 56, 120, 60, 150, "rnm", (0, 0, 8)), (-70, 206, 46, 130, 56, 124, "rns", (0, 0, -6)), (-206, 10, 60, 60, 150, 150, "rns", (0, 0, 4))], 3010)
    z = 48
    for i, (x, w, d) in enumerate(((92, 178, 46), (122, 190, 42), (152, 204, 40), (182, 216, 40), (210, 224, 38))):      # marches usees au milieu, en deux ou trois pierres
        n = 3 if i % 2 else 2
        J = np.linspace(-w / 2, w / 2, n + 1) + np.r_[0, g.uniform(-16, 16, n - 1), 0]
        for a, b in zip(J, J[1:]):
            marche_(o, x + g.normal() * 3, (a + b) / 2, z - 34 + g.normal() * 1.4, d + 8, b - a - 1.5, 34, 3040 + i * 5 + int(a) % 5, ("gris", "rnm", "gris")[i % 3], g.normal() * 2)
        z -= 9.4
    for i, (x, z) in enumerate(((56, 36), (28, 26), (0, 15))):                                 # marches qui descendent dans le noir
        marche_(o, x, 0, z - 26, 32, 160 - i * 10, 26, 3070 + i, "rns")
    # etai de mine
    for y, s in ((-88, 1), (88, 2)):
        o.append(mode(madrier((80, y, 28), (76, y * .93, 262), 23, 21, 3080 + s, "bmort", usure=1.4), "fin"))
    o.append(mode(madrier((80, -128, 270), (74, 126, 262), 24, 22, 3083, "bmort", usure=1.5, casse=(3, 6)), "fin"))
    o.append(mode(madrier((82, -80, 214), (80, -46, 258), 14, 13, 3084, "bmort", usure=1.2), "fin"))
    o.append(mode(madrier((82, 80, 206), (80, 44, 256), 14, 13, 3085, "bmort", usure=1.2), "fin"))
    for y in (-86, 86):                                      # liens de corde
        for k in range(4):
            q = np.linspace(0, TAU, 17)
            o.append(mode(tube(np.stack([80 + np.cos(q) * 16, y + np.sin(q) * 14.5, 250 + k * 3.4 + np.sin(q * 2 + k) * 1.4], 1), [2.0] * 17, 6, M["paille"]), "img"))
    L = KC.lanterne((102, -52, 238), 3090, 1.35)
    for q in L:
        mode(q, "fin")
    o += L
    o.append(mode(tube([(92, -52, 262), (102, -52, 252), (102, -52, 238)], [1.4, 1.4, 1.4], 6, M["fer"]), "fin"))
    for i, K in enumerate(([(20, -30, 392), (70, -20, 352), (96, 8, 290), (92, 16, 232), (98, 12, 196)], [(-10, 60, 366), (52, 74, 338), (88, 60, 296), (90, 52, 246)], [(30, -128, 300), (96, -132, 262), (108, -118, 180), (104, -126, 96), (116, -110, 44)], [(10, 120, 296), (84, 134, 250), (104, 122, 170), (106, 132, 96)])):
        o.append(mode(racine(echine(K, 40), np.linspace(9.5, 2.2, 40), 3100 + i, "ecor", maille=1.5), "fin"))
    livre(o, "EntreeGrotte", (460, 460, 420), 3000, 1024, dist=1180, az=-28, az2=0, el=26, cible=(20, 0, 150), touche=3.2, saillie=7, cache=True)


def sortiegrotte():
    """Le retour vers le jour : marches raides entre deux parois, breche claire en haut, rais de lumiere, racines et herbe qui entrent."""
    debut()
    g = rng(3200)
    o = []
    for s in (-1, 1):                                        # parois : bancs de roche empiles, en gradins vers le bas
        for c, (x, w, H_) in enumerate(((-82, 92, 352 - 26 * (s > 0)), (-6, 84, 222 + 18 * (s > 0)), (64, 74, 118 - 20 * (s > 0)))):
            z, i = -14, 0
            while z < H_ - 12:
                h = min(g.uniform(48, 74), H_ - z)
                q = dalle(w * g.uniform(.92, 1.10), 62 * g.uniform(.92, 1.12), h * 1.12, 3210 + c * 10 + i + 40 * (s > 0), ("rn", "rns", "rns")[(i + c) % 3], 15, 9)
                o.append(place(q, (x + g.normal() * 4, s * (101 + g.normal() * 3), z + h / 2), (g.normal() * 2.5, g.normal() * 3, g.normal() * 6)))
                z += h * .95
                i += 1
    rocs(o, [(-80, -6, 374, 104, 232, 92, "rnm", (3, 8, 4)), (108, -106, 18, 50, 46, 64, "rns", (0, 0, 20)), (110, 108, 12, 46, 42, 50, "rn", (0, 0, 50)), (-104, 0, 80, 50, 200, 180, "rns", (0, 0, 0)), (-50, -48, 330, 54, 50, 74, "rns", (0, 14, 0)), (-54, 58, 320, 50, 44, 60, "rn", (0, 10, 0))], 3290, sub=5)
    n = 9
    for i in range(n):                                       # marches
        x, z = 112 - i * 21, 15 + i * 19.5
        w = 158 - i * 5
        a = g.uniform(-22, 22)
        for y0, y1 in ((-w / 2, a), (a, w / 2)):
            marche_(o, x + g.normal() * 1.5, (y0 + y1) / 2, z - 36 + g.normal() * .8, 30, y1 - y0 - 1, 36, 3240 + i * 2 + int(y1 > a), ("gris", "rn")[(i + int(y1 > a)) % 2], g.normal() * 2)
            q = o[-1]                                        # le jour tombe en biais sur les marches
            m = -10 + (x + 60) * .16
            l = 46 - (x + 60) * .10
            zone(q, lambda C, m=m, l=l: np.abs(C[:, 1] - m + 16 * fbm(C / 12, 4, 3203)) < l, "soleil")
    q = roc(150, 160, 190, 3260, "rns", 9, .7, .95, 4)        # masse sous les marches
    P = getV(q)
    P[:, 2] = np.minimum(P[:, 2], 70 - P[:, 0] * .92)
    setV(q, P)
    o.append(mode(place(q, (-20, 0, 40)), "img"))
    # la breche : jour eclatant, dechire
    a = np.linspace(0, TAU, 25)[:-1]
    k = 1 + .10 * np.sin(a * 3 + 1) + .07 * np.sin(a * 7)
    C = np.stack([-84 + 0 * a, np.cos(a) * 60 * k, 254 + np.sin(a) * 84 * k], 1)
    q = mesh("jour", np.concatenate([C, [(-92, 0, 262)]]), [(i, (i + 1) % 24, 24) for i in range(24)], M["jour"])
    if getN(q)[:, 0].mean() < 0:
        q.data.flip_normals()
    set_col(q, "tint", np.r_[np.full(24, .25), 1.0].astype(np.float32))
    dur(o, q)
    for i in range(26):                                      # herbes et poussiere d'or dans la breche
        b = g.uniform(-2.6, -.5) if i < 18 else g.uniform(0, TAU)
        c = np.array((-78, math.cos(b) * 62, 254 + math.sin(b) * 86))
        L = g.uniform(16, 34)
        k = np.array([c, c + (5, g.normal() * 5, L * .5), c + (10 + g.uniform(0, 8), g.normal() * 12, L * (.8 if i % 2 else 1.0))])
        q = mesh("herbe", np.concatenate([k - (0, 1.9, 0) * np.array([[1], [.8], [.05]]), k + (0, 1.9, 0) * np.array([[1], [.8], [.05]])]), [(0, 3, 4, 1), (1, 4, 5, 2)], M["herbe"], False)
        dur(o, teinte(q, g.uniform(.1, .9)))
    for i, K in enumerate(([(-60, -44, 336), (-36, -46, 300), (-30, -58, 240), (-22, -54, 196)], [(-62, 40, 330), (-34, 46, 292), (-34, 38, 236), (-24, 44, 214)], [(-60, 2, 326), (-40, 6, 306), (-42, -2, 282)])):
        o.append(mode(racine(echine(K, 26), np.linspace(6, 1.4, 26), 3270 + i, "ecor", maille=1.4), "fin"))
    livre(o, "SortieGrotte", (260, 260, 420), 1900, 1024, dist=960, az=-28, az2=0, el=24, cible=(0, 0, 160), touche=2.4, saillie=5)


def descente():
    """Trou cercle de pierres : entonnoir noir, lueur froide au fond, echelle de corde accrochee a deux pieux."""
    debut()
    g = rng(3400)
    o = []
    n = 11
    for i in range(n):                                       # margelle : pierres couchees, de travers
        if i == 6:
            continue
        a = i * TAU / n + g.normal() * .05
        w, d, h = g.uniform(38, 50), g.uniform(50, 60), g.uniform(26, 38)
        q = roc(w, d, h * 1.15, 3401 + i, ("gris", "rn", "rnm")[i % 3], 11, .66, .94, 5, .7, .02)
        o.append(place(q, (math.cos(a) * 104, math.sin(a) * 104, h * .40), (g.normal() * 5, 9 + g.normal() * 5, math.degrees(a))))
    for i in range(9):
        a = i * TAU / 9 + .2 + g.normal() * .1
        s = g.uniform(20, 34)
        o.append(place(roc(s * 1.2, s, s * .9, 3420 + i, ("rns", "rn")[i % 2], 12, .5, .9, 4), (math.cos(a) * 124, math.sin(a) * 124, s * .12), tuple(g.uniform(-15, 15, 2)) + (g.uniform(0, 360),)))
    for i in range(6):                                       # deuxieme rang, par endroits
        a = (0, 1, 3, 4, 8, 9)[i] * TAU / n + .28
        q = roc(38, 46, 26, 3440 + i, ("rn", "gris")[i % 2], 11, .64, .94, 5, .7)
        o.append(place(q, (math.cos(a) * 100, math.sin(a) * 100, 41), (g.normal() * 6, 8 + g.normal() * 7, math.degrees(a) + g.normal() * 9)))

    def cone(k, m, rug):                                     # l'entonnoir : roche, puis noir, puis lueur
        r = np.interp(np.linspace(0, 1, m), [0, .35, .72, 1], [94, 78, 60, 1])
        z = np.interp(np.linspace(0, 1, m), [0, .35, .72, 1], [27, 13, 4, 2.2])
        a = np.arange(k) / k * TAU
        P = np.stack([np.cos(a)[None] * r[:, None], np.sin(a)[None] * r[:, None], np.repeat(z[:, None], k, 1)], -1)
        if rug:
            e = fbm(np.stack([P[..., 0] / 12, P[..., 1] / 12, 0 * P[..., 0]], -1).reshape(-1, 3), 4, 3450).reshape(m, k)
            P[..., 2] = np.maximum(P[..., 2] + e * rug * np.clip(r / 60 - .4, 0, 1)[:, None], 1.6)
        q = nappe(P, "rns", boucle=True)
        if getN(q)[:, 2].mean() < 0:
            q.data.flip_normals()
        return q
    q = cone(96, 60, 7)
    zone(q, lambda C: np.hypot(C[:, 0], C[:, 1]) < 72 + 6 * fbm(C / 18, 3, 3451), "noir2")
    zone(q, lambda C: np.hypot(C[:, 0], C[:, 1]) < 66, "froid")
    P = getV(q)
    r = np.hypot(P[:, 0] - 4, P[:, 1] + 5) * (1 + .45 * fbm(P / (17, 17, 99) + 3, 4, 3453))
    set_col(q, "tint", np.where(np.hypot(P[:, 0], P[:, 1]) > 74, .5, np.clip(.80 * np.exp(-(r / 30) ** 2) + .10 * fbm(P / 9, 3, 3454), 0, 1)).astype(np.float32))
    o += [mode(q, "img"), mode(cone(16, 4, 0), "lo")]
    # echelle de corde, cote ouest
    for s in (-1, 1):
        o.append(mode(madrier((-122, s * 25, -12), (-114, s * 23, 60), 11, 11, 3460 + s, "bmort", usure=1.3), "fin"))
        K = echine([(-116, s * 23, 47), (-96, s * 21, 58), (-74, s * 20, 40), (-56, s * 19, 17), (-34, s * 18, 6)], 30)
        cable(o, K, 2.6, 3465 + s, "paille", 3, k=4)
        for k in range(3):
            q = np.linspace(0, TAU, 13)
            o.append(mode(tube(np.stack([-116 + np.cos(q) * 8.5, s * 23.4 + np.sin(q) * 8.5, 44 + k * 3.6 + 0 * q], 1), [2.0] * 13, 6, M["paille"]), "img"))
    for i, k in enumerate((.36, .55, .72, .88)):
        K = echine([(-116, 0, 47), (-96, 0, 58), (-74, 0, 40), (-56, 0, 17), (-34, 0, 6)], 101)[int(k * 100)]
        o.append(mode(madrier(K + (0, -25, .5), K + (g.normal() * 2, 25, .5), 6, 6.5, 3470 + i, "aub", usure=1.0), "fin"))
    livre(o, "Descente", (280, 280, 62), 1900, 1024, dist=640, az=-32, az2=0, el=38, cible=(0, 0, 12), touche=1.8, saillie=4, cache=False)


def rocnoir(v):
    """Blocs de paroi : roche presque noire. 0 : eperon fendu. 1 : bancs couches. 2 : colonnes brisees. Se touchent et se chevauchent."""
    debut()
    g = rng(3600 + v)
    o = []
    if v == 0:
        rocs(o, [(-14, 12, 92, 142, 142, 262, "noire", (4, -6, 12)), (38, -32, 66, 108, 112, 190, "noire", (-6, 8, -20)), (-42, 48, 56, 104, 90, 170, "noirc", (-8, 0, 30)), (-46, -50, 42, 96, 84, 124, "noire", (6, -4, 50)), (54, 44, 40, 84, 90, 126, "noirc", (0, 6, 10)), (10, -74, 10, 44, 34, 44, "noirc", (0, 0, 30))], 3610, 17)
    elif v == 1:
        z = -14
        for i, (w, d, h, x, y, a) in enumerate(((176, 172, 62, 0, 0, 4), (158, 160, 50, -8, 6, -10), (150, 140, 56, 6, 10, 14), (118, 126, 44, -12, 14, -6), (94, 90, 42, 4, 20, 24))):
            q = dalle(w, d, h * 1.10, 3630 + i, ("noire", "noirc")[i % 2], 19, 10)
            o.append(place(q, (x, y, z + h / 2), (g.normal() * 3 + 3, g.normal() * 3, a)))
            z += h * .94
        rocs(o, [(58, -58, 22, 62, 58, 72, "noirc", (6, 0, 30)), (-64, -60, 16, 50, 52, 54, "noire", (0, 0, 10))], 3650)
    else:
        for i, (x, y, r, h) in enumerate(((-8, 14, 38, 232), (42, 26, 33, 196), (-52, 38, 32, 178), (22, -34, 35, 158), (-40, -28, 34, 202), (64, -28, 25, 104), (-66, -4, 22, 132), (-12, -68, 27, 92), (56, 66, 24, 128), (-6, 68, 28, 172), (-60, -62, 24, 58), (40, -72, 19, 48))):
            n = int(g.integers(5, 7))
            a = np.arange(n) / n * TAU + g.uniform(0, 1) + g.normal(0, .10, n)
            rr = r * g.uniform(.90, 1.10, n)
            p = g.normal(0, .22, 2)
            P = [(math.cos(b) * q * k, math.sin(b) * q * k, z_ + (p[0] * math.cos(b) + p[1] * math.sin(b)) * q * (z_ > 0)) for z_, k in ((-14, 1.08), (h * .5, 1.02), (h - 6, .97), (h, .86)) for b, q in zip(a, rr)]
            q = enveloppe(np.array(P), ("noire", "noirc")[i % 2])
            place(q, (x, y, 0), (g.normal() * 2.4, g.normal() * 2.4, 0))
            c = copy(q)
            q = use(teinte(q, g.uniform(.1, .9)), 1.6, 6.5, 3660 + i, coins=1.6)
            o += [mode(q, "img"), mode(c, "lo")]
        rocs(o, [(6, -84, 6, 36, 30, 34, "noirc", (0, 0, 20)), (78, 16, 6, 30, 40, 36, "noire", (0, 0, 20))], 3690)
    livre(o, "RocNoir%d" % v, (180, 180, 230), 760, 1024, dist=720, touche=2.2, saillie=4.5)

# ================================================================== Grottes, la suite
def concretion(o, x, y, R, h, seed, casse=False, penche=(0, 0)):
    """Stalagmite : coulees annelees, cotes verticales, pointe mouillee ; casse : tronconnee net."""
    g = rng(seed)
    n, k = 70, 60
    t = np.linspace(0, 1, n)
    a = np.arange(k) / k * TAU
    top = .70 if casse else 1.0
    z = -8 + (h + 8) * t
    A, T_ = np.meshgrid(a, t, indexing="xy")
    cs, sn = np.cos(A), np.sin(A)
    B3 = lambda ka, kz, s: np.stack([cs * ka, sn * ka, T_ * h / R * kz + s], -1).reshape(-1, 3)
    gros_ = fbm(B3(.8, .55, seed), 3, seed).reshape(n, k)                                   # renflements
    ph = T_ * h / (R * 1.05) + 1.5 * fbm(B3(.9, .30, seed + 5), 3, seed + 5).reshape(n, k)     # nappes de coulure, de travers
    an = np.mod(ph, 1)
    nap = (1 - an) ** 1.5 * np.clip(.65 + 1.3 * fbm(B3(1.1, .5, seed + 8), 2, seed + 8).reshape(n, k), .1, 1.2)
    f = fbm(B3(2.6, .22, seed + 2), 4, seed + 2, ridged=True).reshape(n, k)                   # cannelures verticales
    fin_ = np.clip((1 - T_ * top) / .10, 0, 1) ** .5                                       # pointe ronde
    r = R * (.07 + .93 * (1 - T_ * top) ** .92) * (1 + .55 * np.clip(1 - T_ * 4, 0, 1) ** 2)
    rr = r * (1 + .34 * gros_ + .15 * nap - .30 * np.clip(f - .52, 0, .5)) * (fin_ if not casse else 1)
    X = np.stack([cs * rr + penche[0] * T_ ** 1.5 * h, sn * rr + penche[1] * T_ ** 1.5 * h, np.repeat(z[:, None], k, 1)], -1)
    f = .5 + .5 * (f - nap * .5)
    if casse:
        c = X[-1].mean(0)
        L = [X]
        for u in (.8, .45, .02):
            w = c + (X[-1] - c) * u
            w[:, 2] += R * .10 * np.sin(a * 2 + u * 5) + R * .10 * g.normal(size=k) * (u > .1)
            L.append(w[None])
        X = np.concatenate(L)
        T_ = np.concatenate([T_, np.ones((3, k))])
        f = np.concatenate([f, np.full((3, k), .3)])
    q = nappe(X, "calcit", boucle=True, t=np.clip(.22 + .55 * T_ + .7 * (.60 - f), 0, 1))
    if (getN(q)[:, :2] * (getV(q)[:, :2] - X.reshape(-1, 3)[:, :2].mean(0))).sum() < 0:
        q.data.flip_normals()
    o.append(mode(place(net(q, 48), (x, y, 0)), "fin"))


def stalagmite(v):
    """Concretions pales et mouillees. 0 : groupe de cinq. 1 : une grande et une cassee."""
    debut()
    o = []
    if v == 0:
        for i, (x, y, R, h, p) in enumerate(((-6, 10, 25, 148, (.03, -.02)), (28, -10, 19, 98, (.08, -.05)), (-32, -12, 18, 84, (-.10, -.06)), (8, -34, 13, 52, (.0, -.1)), (-14, 40, 14, 66, (-.05, .1)))):
            concretion(o, x, y, R, h, 4000 + i, False, p)
        rocs(o, [(26, 30, 8, 44, 40, 34, "rns", (0, 0, 20)), (-34, 18, 6, 36, 34, 28, "rn", (0, 0, 70)), (-10, -40, 2, 30, 24, 18, "rns", (0, 0, 10))], 4010, sub=4)
        livre(o, "Stalagmite0", (112, 116, 150), 780, 512, dist=430, touche=1.4)
    else:
        for i, (x, y, R, h, p, c) in enumerate(((-6, 6, 31, 226, (.02, -.03), 0), (34, -20, 25, 74, (.02, .0), 1), (-38, -18, 16, 78, (-.08, -.05), 0), (12, 42, 15, 60, (.05, .1), 0))):
            concretion(o, x, y, R, h, 4020 + i, bool(c), p)
        K = []                                               # le bout casse, couche
        concretion(K, 0, 0, 17, 62, 4030)
        pose(K, (0, 0, 0), (0, 90, 0))
        pose(K, (-10, -46, 13), (0, 0, 8))
        o += K
        rocs(o, [(-24, 32, 8, 46, 42, 36, "rns", (0, 0, 20)), (46, 18, 5, 32, 34, 28, "rn", (0, 0, 70))], 4040, sub=4)
        livre(o, "Stalagmite1", (128, 128, 226), 900, 512, dist=560, touche=1.6)


def etai():
    """Boisage de mine : deux poteaux, chapeau, contrefiches, planches de ciel, coins et cordes. Le passage est selon X."""
    debut()
    g = rng(4100)
    o = []
    for s in (-1, 1):
        o.append(mode(madrier((3 * s, s * 126, -8), (-2 * s, s * 116, 232), 25, 25, 4101 + s, "bmort", usure=1.7), "fin"))
        o.append(mode(madrier((2, s * 118, 158), (0, s * 66, 228), 15, 16, 4104 + s, "bmort", usure=1.4), "fin"))
        o.append(place(roc(52, 50, 26, 4107 + s, "rns", 12, .6, .92, 4), (0, s * 126, 2), (0, 0, 30 * s)))
        for k in range(5):
            q = np.linspace(0, TAU, 17)
            o.append(mode(tube(np.stack([np.cos(q) * 17, s * 117 + np.sin(q) * 17, 206 + k * 3.6 + np.sin(q * 2 + k) * 1.6], 1), [2.1] * 17, 6, M["paille"]), "img"))
        o.append(mode(madrier((-15, s * 100, 230), (16, s * 104, 233), 9, 9, 4110 + s, "aub", usure=1.3), "fin"))      # coin frappe
    o.append(mode(madrier((0, -147, 244), (3, 147, 240), 27, 25, 4115, "bmort", usure=1.7, casse=(.10, .06)), "fin"))
    for i, (y, x0, x1, z) in enumerate(((-98, -47, 46, 0), (-58, -44, 49, 1), (-14, -49, 34, 0), (32, -40, 48, 1.5), (74, -48, 47, 0), (112, -36, 45, 1))):      # planches de ciel
        o.append(mode(madrier((x0, y + g.normal() * 4, 255 + z), (x1, y + g.normal() * 5, 255 + z + g.normal() * 2), 5.5, 33 + g.uniform(-5, 3), 4120 + i, "bmort" if i % 2 else "ecor", (0, 0, 1), casse=((.0, .16)[i % 2], (.18, .06, .10)[i % 3]), usure=1.5), "fin"))
    o.append(mode(madrier((-22, 88, 4), (28, 40, 6), 5.5, 26, 4130, "bmort", (0, 0, 1), casse=(.12, .30), usure=1.5), "fin"))      # planche tombee
    rocs(o, [(26, 104, 8, 34, 30, 28, "rn", (0, 0, 20)), (-26, -106, 8, 36, 32, 30, "rns", (0, 0, 50)), (30, -128, 4, 24, 24, 18, "rn", (0, 0, 0)), (-14, 60, 261, 40, 34, 14, "rns", (0, 0, 40)), (10, -60, 261, 30, 36, 12, "rn", (0, 0, 10))], 4140, sub=4)
    livre(o, "Etai", (100, 300, 264), 1100, 1024, dist=760, az=-24, az2=0, cible=(0, 0, 120), touche=1.8)


def champilum(v):
    """Champignons des grottes, lumineux : lueur sarcelle sous le chapeau. 0 : larges, en bouquet. 1 : hauts et greles."""
    debut()
    o = []
    if v == 0:
        L = ((-6, 6, 25, 52, (6, 8), 0), (22, -12, 18, 34, (14, 10), 1), (-28, -14, 15, 27, (-14, 12), 0), (8, 30, 14, 38, (4, -16), 0), (-4, -30, 11, 17, (0, 18), 1), (34, 14, 9, 19, (20, -4), 0), (-34, 14, 8, 15, (-20, -8), 0))
    else:
        L = ((-6, 4, 16, 100, (5, 6), 2), (15, -8, 13, 72, (10, 10), 2), (-19, -10, 11, 54, (-12, 8), 2), (10, 18, 10, 60, (8, -12), 2), (24, 6, 8, 34, (16, 0), 2), (-2, -24, 7, 25, (0, 18), 2), (-22, 12, 7, 38, (-14, -8), 2))
    for i, (x, y, r, h, l, f) in enumerate(L):
        chapeau_(o, (x, y, 0), r, h, 4200 + i + v * 20, l, "lumc", "lump", "luml", f, "lumg")
    rocs(o, [(-14, 20, 4, 44, 36, 20, "rns", (0, 0, 20)), (18, 6, 3, 40, 34, 18, "rn", (0, 0, 60)), (-20, -4, 2, 34, 30, 16, "rns", (0, 0, 100))], 4240, sub=4)
    livre(o, "ChampiLum%d" % v, ((94, 92, 64) if v == 0 else (78, 74, 118)), 1000, 512, dist=(260, 330)[v], touche=.9)


def os_long(L, r, seed):
    """Os long couche selon X, tetes noueuses, fendille."""
    t = np.linspace(0, 1, 26)
    R = r * (.62 + .75 * np.exp(-(t / .10) ** 2) + .85 * np.exp(-((1 - t) / .10) ** 2))
    P = np.stack([(t - .5) * L, 1.6 * np.sin(t * 3 + seed) * r * .4, r * .5 * np.sin(t * 3.1)], 1)
    q = tube(P, R, 14, M["ossu"])
    X = getV(q)
    u = np.abs(X[:, 0]) / (L / 2)
    X[:, 1] *= 1 + .42 * np.clip(u * 3 - 2, 0, 1)
    X[:, 1] += np.sign(X[:, 1]) * 0
    X[:, 0] += np.sign(X[:, 0]) * np.abs(X[:, 1]) * .28 * np.clip(u * 4 - 3, 0, 1)            # deux condyles
    setV(q, X + getN(q) * (fbm(X / (r * 1.6) + seed, 3, seed) * r * .16)[:, None])
    return teinte(q, float(rng(seed).uniform(.2, .8)))


def ossements():
    """Restes d'une grosse bete : crane, cotes dressees, vertebres, et le crane de celui qui est venu apres."""
    debut()
    g = rng(4300)
    o = []
    for i in range(6):                                       # cage : cotes arquees de part et d'autre de l'echine
        x = -38 + i * 14.5
        for s in (-1, 1):
            if (i, s) in ((4, -1), (1, 1)):
                continue
            H_ = (30, 38, 42, 40, 34, 25)[i] * g.uniform(.9, 1.1)
            K = [(x, s * 4 + 10, 6), (x - 3, s * 22 + 10, H_ * .55), (x - 6, s * 25 + 10, H_ * .95), (x - 9 + g.normal() * 2, s * 11 + 10, H_ * 1.18)]
            P = echine(K, 22)
            q = tube(P, np.linspace(3.1, 1.1, 22), 9, M["ossu"])
            X = getV(q)
            setV(q, X + getN(q) * (fbm(X / 5 + i, 3, 4301 + i) * .5)[:, None])
            o.append(mode(teinte(q, g.uniform(.1, .9)), "fin"))
    for i in range(8):
        q = lathe([(.01, -5), (4.6, -5), (3.6, 0), (4.8, 5), (.01, 5)], 10, M["ossu"], smooth=False)
        place(q, (0, 0, 0), (0, 90, 0))
        o.append(mode(place(q, (-46 + i * 11.4, 10 + g.normal(), 5), (0, g.normal() * 8, g.normal() * 10)), "fin"))
        o.append(mode(place(enveloppe(np.array([(-3, -1, 3), (3, -1, 3), (0, 1, 3), (-1, 0, 13), (1, 0, 12)], float), "ossu"), (-46 + i * 11.4, 10, 5), (0, g.normal() * 9 - 12, 0)), "fin"))
    c = H.crane((56, -4, 14), 1.55, (0, 6, 70), True, 1)
    c.data.materials[0] = M["ossu"]
    o.append(mode(c, "fin"))
    o[-1]["poids"] = 1.25
    c = H.crane((-22, -34, 9), .95, (12, -8, -24), False, 2)
    c.data.materials[0] = M["ossu"]
    c["poids"] = 3.2
    o.append(mode(c, "fin"))
    for i, (x, y, z, a, L, r) in enumerate(((10, -32, 4, 24, 44, 3.4), (22, -40, 3, -38, 34, 2.8), (-46, -22, 3, 70, 36, 3.0), (34, 34, 3, 12, 40, 3.2), (-30, 38, 3, -20, 30, 2.6), (2, -22, 3, 100, 22, 2.2))):
        o.append(mode(place(os_long(L, r, 4320 + i), (x, y, z), (0, g.normal() * 4, a)), "fin"))
    rocs(o, [(-54, 34, 3, 22, 18, 14, "rns", (0, 0, 20)), (52, 30, 2, 18, 20, 12, "rn", (0, 0, 60))], 4340, sub=4)
    livre(o, "Ossements", (152, 96, 48), 1500, 1024, dist=360, touche=.9, saillie=1.8)


def toile():
    """Toile basse tendue entre quatre pierres et deux os, un cocon au bord : peinte par sommet."""
    debut()
    g = rng(4400)
    s, d = Sommets(), Sommets()
    n = 13
    c = np.array((-6.0, 6.0, 15.0))
    B_ = []
    for i in range(n):
        a = i * TAU / n + g.normal() * .10
        r = g.uniform(96, 118)
        haut_ = (34, 5, 5, 26, 5, 5, 40, 5, 5, 30, 5, 5, 5)[i]
        B_.append(c * (1, 1, 0) + (math.cos(a) * r, math.sin(a) * r, haut_))
    pal = lambda t: np.array((.40, .41, .46)) * (.55 + .75 * t)

    def fil_(P, w, t, A=0.0, k=3):
        s.tige(np.asarray(P), np.full(len(P), w) if np.ndim(w) == 0 else w, k, pal(t), A)
    pt = lambda i, u: c + (B_[i % n] - c) * u - np.array((0, 0, 1.0)) * 11 * 4 * u * (1 - u) * .45
    for i in range(n):
        fil_([pt(i, u) for u in (0, .33, .66, 1)], .85, .55)
        if B_[i][2] < 6:                                     # ancrage au sol : le fil s'ouvre en patte
            for j in (-1, 1):
                fil_([pt(i, .93), B_[i] * (1.03, 1.03, 0) + (g.normal() * 3 + j * 5, j * 5, 0)], .6, .4)
    for k in range(1, 10):                                   # tours, qui pendent entre deux rayons
        u = (k + .3) / 10.4
        for i in range(n):
            if g.random() < .10 + .10 * (k > 7):
                if g.random() < .5:                          # fil rompu
                    p = pt(i, u)
                    fil_([p, p + (g.normal() * 3, g.normal() * 3, -6 - 5 * u)], .5, .7, .3)
                continue
            p, q = pt(i, u + g.uniform(-.012, .012)), pt(i + 1, u + g.uniform(-.012, .012))
            m = (p + q) / 2 + (c - (p + q) / 2) * .055 - (0, 0, 1.2)
            fil_([p, m, q], .58, .35 + .6 * g.random())
    for i, x in ((0, 1.0), (3, .9), (6, 1.15), (9, 1.0)):    # pierres d'ancrage
        b, h = B_[i], B_[i][2] + 5
        P = []
        for z, r in ((-6, 17), (h * .45, 14), (h * .88, 9), (h, 4)):
            P += [(b[0] + math.cos(q) * r * x * g.uniform(.8, 1.15), b[1] + math.sin(q) * r * x * g.uniform(.8, 1.15), z) for q in np.arange(6) * TAU / 6 + g.uniform(0, 1)]
        q = enveloppe(np.array(P), "rn")
        V, F = getV(q).copy(), [tuple(f.vertices) for f in q.data.polygons]
        No = np.array([f.normal[:] for f in q.data.polygons])
        bpy.data.objects.remove(q)
        for f, nn in zip(F, No):
            k = .35 + .65 * max(0, nn[2]) + .25 * max(0, -nn[1])
            d.plus(V[list(f)], [tuple(range(len(f)))], np.array((.105, .102, .120)) * k * g.uniform(.85, 1.15), 0)
    K = echine([(38, -52, 6), (50, -44, 9), (64, -34, 6)], 9)     # cocon ficele
    R = np.array([2, 7, 10, 11.5, 11, 10, 8, 5, 1.5])
    d.tige(K, R, 8, lambda k, l, a: np.array((.42, .42, .45)) * (.40 + .55 * np.clip(np.sin(l * 1.1 + a * 2) * .5 + .5, 0, 1) ** .7 * np.clip(.55 + .45 * np.sin(a + 1), 0, 1))[..., None], 0, lambda l, a: 1 + .06 * np.sin(l * 1.1 + a * 2))
    for i in range(5):
        p = K[2 + i]
        fil_([p + (0, 0, R[2 + i] * .8), pt((11, 12, 11, 10, 12)[i], .62)], .5, .5)
    plante("Toile", [s.parts()[0] + (.35,), d.parts()[0] + (.05,)], 12, 480, .3, case=None)


# ================================================================== Lieux
def besace(o, c, s, seed, mat="toile"):
    """Sac de voyage affaisse : toile froncee vers le col, col noue d'une corde, gueule qui s'evase, bretelles de cuir."""
    g = rng(seed)
    n, k = 70, 96
    a = np.arange(k) / k * TAU
    K = echine([(20, 0, 0), (25.5, 3, 0), (26, 12, 0), (22, 24, 0), (14, 33, 0), (6.2, 39, 0), (5.0, 42, 0), (8.5, 46, 0), (13, 49.5, 0), (12.6, 52.5, 0), (8.5, 52, 0), (3.5, 48.5, 0), (.4, 47.5, 0)], n)
    A, I = np.meshgrid(a, np.arange(n))
    r, z = K[:, 0][:, None], K[:, 1][:, None]
    col = np.exp(-((z - 41) / 9.0) ** 2)
    q3 = np.stack([np.cos(A) * 1.5, np.sin(A) * 1.5, np.repeat(z, k, 1) / 16 + seed], -1).reshape(-1, 3)
    b = fbm(q3, 3, seed).reshape(n, k)
    pli = np.abs(np.sin(A * 6.5 + 1.8 * b * 2 + z * .05)) ** .7
    rr = r * (1 + .16 * b * np.clip(1 - z / 36, 0, 1) - (.05 + .30 * col) * (1 - pli) * np.clip(z / 14, 0, 1)) * (1 + .10 * np.cos(A * 2 + 1))
    zz = z + np.where(z > 44, 3.2 * np.sin(A * 3 + 1) + 2 * np.sin(A * 7), 0) - 2.6 * np.exp(-((z - 10) / 7) ** 2) * np.sin(A * 3)
    pen = (np.clip(z, 0, 60) / 46) ** 1.8 * 9                 # le haut retombe d'un cote
    X = np.stack([np.cos(A) * rr + pen, np.sin(A) * rr * .92 - pen * .5, zz], -1)
    q = nappe(X, mat, boucle=True, t=np.clip(.62 * pli + .35 * b + .12, 0, 1))
    if (getN(q)[k * 5:k * 30, :2] * getV(q)[k * 5:k * 30, :2]).sum() < 0:
        q.data.flip_normals()
    q["poids"] = 2.6
    L = [mode(q, "fin")]
    for i in range(4):                                       # corde du col
        t = np.linspace(0, TAU, 21)
        L.append(mode(tube(np.stack([np.cos(t) * 5.6 + 7.4, np.sin(t) * 5.4 - 3.7, 39.4 + i * 1.7 + .6 * np.sin(t * 2 + i)], 1), [1.0] * 21, 6, M["paille"]), "img"))
    L.append(mode(corde_(echine([(12, -8, 42), (17, -13, 36), (18, -17, 25), (21, -20, 17)], 16), 1.0), "img"))
    for j, u in enumerate((-.75, .35)):                      # bretelles
        P_ = [(math.cos(u) * w * 1.03, math.sin(u) * w * .95, h) for w, h in ((24.5, 2), (28, 12), (24.5, 23), (17.5, 32))]
        P_ = [(x + (h / 46) ** 1.8 * 9, y - (h / 46) ** 1.8 * 4.5, h) for x, y, h in P_]
        q = latte(echine(P_, 14), 1.8, 5.2, seed + j, "cuir", (math.cos(u), math.sin(u), 0))
        L.append(mode(q, "fin"))
    o += pose(L, c, (0, 0, 0), s)
    return L


def corde_(P, r):
    return tube(P, [r] * len(P), 6, M["paille"])


def tombe():
    """Le sac d'un mort : stele de travers ceinte d'un fil d'or qui luit encore, sac ferme, tertre, gamelle."""
    debut()
    g = rng(4500)
    o = []
    v = Vol((-14, -30, -14), (14, 30, 92), .85)
    k = np.clip(v.Z / 82, 0, 1)
    F = np.maximum(np.abs(v.X) - 7.5 * (1.08 - .25 * k), np.abs(v.Y) - 21 * (1.0 - .06 * k))
    F = np.maximum(F, np.sqrt(v.Y ** 2 + (np.maximum(v.Z, 60) - 60) ** 2) - 20.5)
    for q, e in (((.2, .72, .66), 66), ((.5, -.80, .3), 27), ((-.6, .3, .7), 60), ((.7, .1, .7), 63)):
        F = np.maximum(F, plan(v, q, e))
    a = np.arctan2(v.Z - 50, v.Y)                            # grave : une aiguille et son fil
    r = np.sqrt(v.Y ** 2 + (v.Z - 50) ** 2)
    trait_ = np.minimum(np.abs(v.Y + .32 * (v.Z - 48)) + 40 * (np.abs(v.Z - 48) > 19), np.abs(r - 11.5 - 1.5 * np.sin(a * 2)))
    F = np.maximum(F, -np.maximum(trait_ - 1.5, 5.9 - v.X))
    q = sculpte(v, F, "gris", 4501, 16000, .9, 12)
    zone(q, lambda C: C[:, 2] < 12 + 6 * fbm(C / 9, 3, 5), "rnm")
    o.append(mode(place(q, (-20, 6, 0), (4, -9, 12)), "peau"))
    P = []                                                   # fil d'or noue autour
    for i in range(3):
        t = np.linspace(0, TAU, 33)
        L = np.stack([np.sign(np.cos(t)) * np.minimum(np.abs(np.cos(t)) * 12, 8.8), np.sin(t) * 21.8, 29 + i * 3.0 + 1.2 * np.sin(t * 2 + i)], 1)
        P.append(L)
    for L in P:
        q = tube(L, [.72] * len(L), 6, M["filor"])
        o.append(mode(place(q, (-20, 6, 0), (4, -9, 12)), "img"))
        q = boyau(L[:-1][::4], .9, 3, "filor", True)
        o.append(mode(place(q, (-20, 6, 0), (4, -9, 12)), "lo"))
    fil(o, echine([(-11, -10, 31), (-4, -17, 20), (4, -24, 6), (16, -30, 2.2), (27, -24, 1.6), (34, -32, 1.4)], 30), .7, "filor", 3)
    q = roc(78, 74, 26, 4510, "terreg", 9, .72, .97, 5, 1.3, .03)      # tertre
    o.append(place(q, (0, 2, 2)))
    besace(o, (14, -3, 9), .95, 4515)
    q = lathe([(.01, 1.2), (6, 1.2), (9.5, 5.5), (10.2, 5.2), (6.6, 0), (.01, 0)], 14, M["fer"])
    o.append(mode(place(q, (30, 24, 2.5), (14, -10, 0)), "fin"))
    for i in range(9):
        a, s = g.uniform(0, TAU), g.uniform(6, 13)
        o.append(place(roc(s * 1.3, s, s * .8, 4520 + i, ("gris", "rn")[i % 2], 11, .6, .92, 4), (math.cos(a) * 38, math.sin(a) * 36, s * .22), tuple(g.uniform(-20, 20, 2)) + (g.uniform(0, 360),)))
    o[-1]["poids"] = 1.0
    livre(o, "Tombe", (90, 88, 84), 1250, 1024, part=.20, dist=280, touche=.6, saillie=2.6)


def balafre():
    """Terres effilochees : le sol dechire comme une etoffe ; deux levres de terre recroquevillees, trame qui pend, points qui tiennent encore."""
    debut()
    g = rng(4600)
    o = []

    def ax(t):                                               # ligne de la dechirure, selon X
        return 9 * np.sin(t * 2.4 + .6) + 5 * np.sin(t * 6.1)

    def ouvre(t):
        return 30 * np.clip(1 - np.abs(t) ** 2.6, 0, 1) + 3

    def levre(s, nu, nv, fin):
        t = np.linspace(-1, 1, nu)
        u = np.linspace(0, 1, nv)
        T, Uu = np.meshgrid(t, u, indexing="ij")
        env = np.clip(1 - np.abs(T) ** 4, 0, 1) ** .7
        h = (44 + 12 * np.sin(T * 5 + s)) * env * (1 if s > 0 else .80)
        # du sol exterieur jusqu'au bord enroule : la levre monte, puis se retourne vers l'exterieur
        w = 58 * env + 4
        ang = np.clip((Uu - .45) / .55, 0, 1) * 2.35
        base = ouvre(T) + w * (1 - np.clip(Uu / .45, 0, 1) ** .8 * .72)
        Rr = 17 * env
        yy = np.where(Uu < .45, base, ouvre(T) + w * .28 - np.sin(ang) * Rr * .9 + (1 - np.cos(ang)) * Rr * .38)
        zz = np.where(Uu < .45, h * .74 * (Uu / .45) ** 1.7, h * .74 + (1 - np.cos(ang)) * h * .16 + np.sin(ang) * 4 * env)
        if fin:
            q3 = np.stack([T * 9, yy / 16, zz / 16 + s * 4], -1).reshape(-1, 3)
            e = fbm(q3, 4, 4601 + s).reshape(T.shape)
            zz = zz + e * 5 * env * (.4 + .6 * Uu)
            yy = yy + fbm(q3 * 2.1 + 7, 3, 4603 + s).reshape(T.shape) * 4 * env
            dent = 9 * np.abs(np.sin(T * 23 + 2 * np.sin(T * 7))) * env          # bord dechiquete
            yy = yy + np.where(Uu > .9, (Uu - .9) * dent * 6, 0)
        return np.stack([T * 147, ax(T) + s * yy, zz - 5 * (Uu < .02)], -1)
    for s in (-1, 1):
        X = levre(s, 150, 60, True)
        for m, nu, nv in (("img", 0, 0), ("lo", 17, 8)):
            X_ = X if m == "img" else levre(s, nu, nv, False)
            q = nappe(X_, "terreg", t=np.repeat(np.linspace(.35, .75, X_.shape[1])[None], X_.shape[0], 0))
            if getN(q)[: X_.shape[1], 2].mean() * 1 < 0 or getN(q).reshape(X_.shape)[:, 1:3, 2].mean() < 0:
                q.data.flip_normals()
            apply_mod(q, "SOLIDIFY", thickness=3.2, offset=-1, use_rim=True)
            if m == "img":                                   # dessous : trame de fils
                zone(q, lambda C, s=s: np.zeros(len(C), bool), "terre")
            o.append(mode(net(q, 40), m))
        if True:                                             # herbe et mottes sur le dos des levres
            for i in range(13):
                t = g.uniform(-.85, .85)
                P = levre(s, 41, 21, False)[int((t + 1) * 20), int(g.integers(3, 9))]
                k = g.uniform(8, 17)
                o.append(place(roc(k * 1.4, k, k * .8, 4610 + i + 20 * (s > 0), ("terreg", "rn", "terreg", "gris")[i % 4], 11, .6, .92, 4, 1.2), P + (0, 0, k * .1), tuple(g.uniform(-20, 20, 2)) + (g.uniform(0, 360),)))
    # le vide : fond noir et lueur
    t = np.linspace(-1, 1, 60)
    for m, tt in (("img", np.linspace(-1, 1, 260)), ("lo", np.linspace(-1, 1, 9))):
        w = np.linspace(-1, 1, 110 if m == "img" else 3)
        T, W = np.meshgrid(tt, w, indexing="ij")
        lu = np.zeros(T.shape)
        for j in range(12):                                  # la trame du dessous : fils qui courent, se croisent et s'eteignent
            wj = -.88 + 1.76 * j / 11 + .20 * np.sin(T * (2.6 + .5 * (j % 3)) + j * 1.9) + .07 * np.sin(T * 9 + j)
            d = np.abs(W - wj) * (ouvre(T) + 16)
            lu = np.maximum(lu, np.exp(-(d / (.8 + .5 * (j % 3 == 0))) ** 2) * np.clip(.62 + .5 * np.sin(T * 4.3 + j * 2.7), .12, 1))
        q = nappe(np.stack([T * 143, ax(T) + W * (ouvre(T) + 16), 1.4 + 0 * T], -1), "envers2", t=np.clip(lu + .10 * (1 - np.abs(W)), 0, 1))
        if getN(q)[:, 2].mean() < 0:
            q.data.flip_normals()
        o.append(mode(q, m))
    # points de couture qui tiennent, fils rompus qui pendent
    for i, t in enumerate((-.66, -.38, -.05, .24, .55)):
        a, b = levre(-1, 41, 21, False)[int((t + 1) * 20), 13], levre(1, 41, 21, False)[int((t + 1) * 20 + (i % 2)), 13]
        if i == 2:
            for p, d in ((a, 1), (b, -1)):                   # rompu
                fil(o, echine([p, p + (3, d * 12, 6), p + (6, d * 22, -4), p + (9, d * 24, -22)], 16), 1.7, "soie", 3)
            continue
        K = echine([a - (0, 6, -2), a + (0, 0, 5), (a + b) / 2 + (g.normal() * 4, 0, -7), b + (0, 0, 5), b + (0, 6, 2)], 26)
        if i % 2:
            cable(o, K, 2.5, 4640 + i, "soie", 3, k=4, eps=.4)
        else:
            fil(o, K, 1.9, "soiev", 4)
    for i in range(38):                                      # franges : la trame de la terre
        s = 1 if i % 2 else -1
        t = g.uniform(-.84, .84)
        p = levre(s, 41, 21, False)[int((t + 1) * 20), 19 + int(g.integers(2))]
        L = g.uniform(14, 34)
        K = echine([p, p + (g.normal() * 3, -s * 3 + g.normal() * 2, -L * .4), p + (g.normal() * 6, -s * 5 + g.normal() * 3, -L)], 8)
        K[:, 2] = np.maximum(K[:, 2], 2.0)
        fil(o, K, np.linspace(1.15, .35, 8), "soiev" if i % 5 == 0 else "soie", 3, eps=1.2)
    livre(o, "Balafre", (300, 200, 60), 2100, 1024, part=.0, dist=640, touche=1.5, saillie=4.5, cache=False, cible=(0, 0, 14))


def filspendus():
    """Rideau de fils qui pend du ciel : brins de soie pale, noeuds, objets pris dedans. Peint par sommet, le bas flotte au vent."""
    reset()
    g = rng(4700)
    s = Sommets()
    pal = [np.array(c) for c in ((.520, .450, .330), (.360, .335, .310), (.620, .470, .200), (.300, .360, .470))]
    nb, L_ = 17, Sommets()                                   # lambeau : la lisiere dechiree d'ou tombent les fils
    yb = np.linspace(-62, 62, nb)
    xb = 9 * np.sin(yb / 15) + 5 * np.sin(yb / 6.3 + 1)
    bas_ = np.array([(20, 34, 13, 27, 17, 38, 22)[i % 7] + g.uniform(-4, 4) for i in range(nb)])
    P = np.concatenate([np.stack([xb * .6, yb, np.full(nb, 300.0) - np.abs(np.sin(yb / 9)) * 5], 1), np.stack([xb + 4, yb, np.full(nb, 289.0)], 1), np.stack([xb * 1.3 - 2, yb + g.normal(size=nb), 300 - bas_], 1)])
    cb = np.array((.095, .070, .190))
    C = np.concatenate([np.tile(cb * 2.3, (nb, 1)), np.tile(cb * 1.1, (nb, 1)), np.tile(cb * .7, (nb, 1))]) * (.8 + .5 * np.abs(np.sin(np.tile(yb, 3) / 7)))[:, None]
    F = [(r * nb + i, r * nb + i + 1, (r + 1) * nb + i + 1, (r + 1) * nb + i) for r in range(2) for i in range(nb - 1)]
    L_.plus(P, F, C, .12)
    L_.plus(P - (1.2, 0, 0), [q[::-1] for q in F], C * .7, .12)
    for i in range(0, nb - 1, 2):                            # gros points pales le long de la lisiere
        p, q = P[i] + (1.5, 1, -2), P[nb + i + 1] + (1.8, 0, 1)
        L_.tige([p, (p + q) / 2 + (1.6, 0, 0), q], [.9, 1.1, .9], 3, (.560, .500, .390), .12)
    sort_ = lambda y: 300 - float(np.interp(y, yb, bas_)) + 5
    for i in range(6):                                       # boucles : un brin qui descend et remonte
        y0, w = -52 + 17 * i + g.normal() * 4, g.uniform(20, 46) * (1 if i < 3 else -1)
        x, L = g.normal() * 12, g.uniform(70, 235)
        u = np.linspace(-1, 1, 13)
        K = np.stack([x + 9 * np.sin(u * 2 + i), np.clip(y0 + w * (u + 1) / 2, -62, 62), 284 - L * (1 - np.abs(u) ** 2.6)], 1)
        c = pal[(2, 0, 3)[i % 3]] * g.uniform(.9, 1.25)
        s.tige(K, np.full(13, g.uniform(1.0, 1.8)), 3, lambda k, l, a, c=c: np.broadcast_to(c, k.shape + (3,)) * (.85 + .25 * np.sin(a + l / 5))[..., None], np.clip((300 - K[:, 2]) / 300, 0, 1) ** 1.4 * .9)
    for i in range(15):
        y = -58 + 116 * (i + .5) / 15 + g.normal() * 4
        x = 17 * math.sin(i * 1.7) + g.normal() * 6
        L = (g.uniform(250, 298), g.uniform(60, 150), g.uniform(150, 250), g.uniform(200, 290))[i % 4]
        n = 9
        t = np.linspace(0, 1, n)
        z0 = sort_(y)
        L = min(L, z0 - 4)
        x = 9 * math.sin(y / 15) + 5 * math.sin(y / 6.3 + 1)
        K = np.stack([x + 15 * np.sin(t * 5.5 + i) * t ** .8, y + 15 * np.sin(t * 4.6 + i * 2.1) * t ** .8 - y * .16 * t, z0 - L * t], 1)
        c = pal[int(g.choice(4, p=(.34, .22, .28, .16)))] * g.uniform(.85, 1.3)
        r = g.uniform(.8, 1.3) if i % 4 else g.uniform(2.0, 2.8)
        s.tige(K, r * np.interp(t, [0, .12, .9, 1], [.25, 1, .9, .35]), 3 if r < 1.5 else 4, lambda k, l, a, c=c: np.broadcast_to(c * (.55 + .70 * (l / l.max()))[..., None], k.shape + (3,)) * (.70 + .45 * np.abs(np.sin(a * 1.0 + l / 4.5)))[..., None], t ** 1.6 * .9)
        if i % 4 == 0:                                       # noeud
            p = K[int(g.integers(3, 7))]
            boule(s, p, (r * 2.6, r * 2.6, r * 3.6), c * .5, c * 1.25, .4)
        if i % 4 in (0, 2):                                  # bout effiloche
            for j in range(6):
                u = np.array((g.normal() * .5, g.normal() * .5, -1.0))
                s.plus([K[-1] + (.8, 0, 2), K[-1] - (.8, 0, -2), K[-1] + u * g.uniform(12, 20)], [(0, 1, 2)], c * 1.1, 1.0)
    d = Sommets()
    for x, y, z, k in ((8, -30, 96, 0), (4, 18, 130, 1), (4, 44, 70, 2), (10, -6, 178, 1), (-6, 2, 60, 0)):      # aiguille d'os, bobine, plume
        c0 = np.array((x, y, z), float)
        if k == 0:
            d.tige([c0 + (0, 0, 14), c0 + (0, 0, 9), c0, c0 - (0, 0, 24)], [1.0, 2.2, 1.7, .2], 5, (.480, .420, .320), .8)
        elif k == 1:
            d.tige([c0 + (0, 0, 8.4), c0 + (0, 0, 8), c0 + (0, 0, 6), c0 + (0, 0, 5.6), c0 - (0, 0, 5.6), c0 - (0, 0, 6), c0 - (0, 0, 8), c0 - (0, 0, 8.4)], [3, 5.6, 5.6, 4.4, 4.4, 5.6, 5.6, 3], 8, lambda q, l, a: np.where(((l > 2.6) & (l < 14.2))[..., None], np.array((.420, .090, .070)), np.array((.200, .130, .075))) * (.6 + .4 * np.sin(a + 1))[..., None], .75)
        else:
            for sg in (-1, 1):
                d.plus([c0 + (0, 0, 12), c0 + (sg * 4.2, 0, 2), c0 + (sg * 3.4, 0, -10), c0 - (0, 0, 19), c0], [(0, 1, 4), (1, 2, 4), (2, 3, 4)], [(.30, .30, .34), (.52, .52, .56), (.42, .42, .48), (.60, .58, .56), (.20, .20, .24)], .9)
    face = lambda p: (np.stack([-np.asarray(p[0])[:, 1], np.asarray(p[0])[:, 0], np.asarray(p[0])[:, 2]], 1),) + tuple(p[1:])      # etale selon X : vu de face par le joueur
    plante("FilsPendus", [face(s.parts()[0]) + (.25,), face(d.parts()[0]) + (.15,), face(L_.parts()[0]) + (.35,)], 150, 640, .25, case=None)


def pierres_mur(L):
    """Blocs de mur : enveloppe pour le leger."""
    return [mode(q, "roc") for q in L]


def ruine(v):
    """Pans de mur oublies, le long de X, face au joueur. A : baie en arc a moitie tombee. B : angle, porte et moellons."""
    debut()
    g = rng(4800 + v)
    o = []
    if v == 0:
        crete = lambda y: 214 - 1.05 * np.clip(y - 96, 0, 200) * 1.0 + 11 * math.sin(y / 13) - 46 * (y > 250)
        L = mur(300, 214, 44, 4801, [(112, 176, 58, 150)], crete, ("rn", "gris", "rnm"), -6, 36, 66, .75, 10)
        pose(L, (22, -150, 0))
        for i, a in enumerate((18, 48, 78)):                 # claveaux restants, d'un seul cote
            q = block(48, 25, 26, 4810 + i, M["gris"], 11, .7)
            r = 40
            L.append(place(place(q, (0, 0, r - 2), (0, 0, 0)), (0, -6 + 0, 142), (-(90 - a), 0, 0)))
        o += pierres_mur(L)
        sol_ = [(-38, -112, 34), (40, -74, 28), (44, 58, 40), (-40, 96, 34), (46, 118, 26), (-44, 20, 22), (42, 8, 20)]
    else:
        crete = lambda y: 96 + 118 * math.exp(-((y - 42) / 52) ** 2) + 26 * math.exp(-((y - 262) / 26) ** 2) + 9 * math.sin(y / 11)
        L = mur(300, 216, 42, 4821, [(150, 218, -10, 400)], crete, ("gris", "rn", "rn"), -6, 34, 60, .75, 10)
        pose(L, (30, -150, 0))
        K = mur(64, 120, 38, 4822, (), lambda y: 122 - y * 1.2, ("rn", "rnm"), -6, 34, 52, .75, 10)      # retour d'angle
        L += pose(K, (-12, -150 + 40, 0), (0, 0, 90))
        q = block(46, 92, 24, 4823, M["gris"], 13, .8)      # linteau tombe en travers du seuil
        L.append(place(q, (30, 34, 8), (26, 6, 12)))
        o += pierres_mur(L)
        sol_ = [(-34, 60, 36), (46, -60, 26), (-38, 112, 30), (48, 100, 34), (48, 136, 20), (-36, 14, 24), (52, -112, 24)]
    for i, (x, y, k) in enumerate(sol_):                     # moellons
        o.append(place(roc(k * 1.3, k, k * .85, 4830 + i + v * 20, ("gris", "rn", "rnm")[i % 3], 12, .62, .92, 5, .8), (x, y, k * .24), tuple(g.uniform(-18, 18, 2)) + (g.uniform(0, 360),)))
    for q in o:                                              # le mur court le long de X, face au sud
        place(q, (0, 0, 0), (0, 0, -90))
    pe = Peau([q for q in o])
    I = []
    for i, (p, d) in enumerate((((-120, -30, 190), (.3, 0, -1)), ((-60, -30, 180), (-.2, 0, -1)), ((104, -30, 100), (-.4, 0, -1))) if v == 0 else (((-104, -30, 196), (.1, 0, -1)), ((-128, -30, 150), (.3, 0, -1)), ((112, -30, 110), (0, 0, -1)))):
        lierre(I, pe, p, d, 190, 4850 + i + v * 10, 12, .85, 1.7, .10, .30, "ecor", "feuil")
    o += [mode(q, "img") for q in I]
    livre(o, "Ruine" + "AB"[v], (300, 120, 222), 1700, 1024, dist=840, az=-60, touche=2.2, saillie=5, cible=(0, 0, 90))


def ruinea():
    ruine(0)


def ruineb():
    ruine(1)


def camptente():
    """Abri de decousus, ouvert vers +X : toile rapiecee cousue de gros fil sur des perches tordues, paillasse, feu froid, sac."""
    debut()
    g = rng(4900)
    o = []
    zf = lambda x: 164 - 34 * ((90 - x) / 190) - 9 * math.sin(math.pi * (90 - x) / 190)      # faitage qui descend vers le fond

    def toit(nu, nv, relief):
        u, w = np.meshgrid(np.linspace(0, 1, nu), np.linspace(-1, 1, nv), indexing="ij")
        x = 92 - 188 * u
        f = 164 - 34 * u - 9 * np.sin(math.pi * u)
        t = np.abs(w)
        larg = (104 - 10 * u) * (1 + .05 * np.sin(u * 9))
        y = np.sign(w) * larg * t ** 1.08
        z = f * (1 - t) - 13 * np.sin(math.pi * t) * (1 - .25 * np.cos(u * TAU)) + 5 * t ** 3
        if relief:
            P = np.stack([x, y, z], -1)
            e = fbm(P.reshape(-1, 3) / 26, 4, 4901).reshape(nu, nv)
            pli = np.sin(t * 5 + u * 21 + 2 * np.sin(u * 7)) * t * 1.9
            z = z + e * 3.4 + pli
            x = x + np.where(u < .02, 5 * np.sin(w * 13), 0)
        return np.stack([x, y, np.maximum(z, 3)], -1)
    X = toit(130, 170, True)
    q = nappe(X, "toile", t=np.clip(.5 + .4 * fbm(X.reshape(-1, 3) / 40, 3, 4902), 0, 1).reshape(X.shape[:2]))
    if (getN(q)[:, 2]).mean() < 0:
        q.data.flip_normals()
    # pieces rapportees : rectangles de travers dans la toile
    pieces = [(40, -52, 36, 26, .3, "petro"), (-22, -66, 30, 34, -.2, "cuir"), (-64, -40, 26, 24, .5, "vin"), (10, -22, 24, 18, -.4, "papier2"), (62, -84, 20, 20, .1, "vin"), (34, 50, 38, 28, .2, "cuir"), (-40, 60, 34, 30, -.3, "petro"), (-70, 20, 20, 26, .2, "papier2"), (-6, -96, 26, 14, .1, "petro")]
    XY = lambda C, p: ((C[:, 0] - p[0]) * math.cos(p[4]) + (C[:, 1] - p[1]) * math.sin(p[4]), -(C[:, 0] - p[0]) * math.sin(p[4]) + (C[:, 1] - p[1]) * math.cos(p[4]))
    for p in pieces:
        def dans(C, p=p):
            a, b = XY(C, p)
            return (np.abs(a) < p[2] / 2 + np.sin(b / 3)) & (np.abs(b) < p[3] / 2 + np.sin(a / 4))
        zone(q, dans, p[5])
    P, N_ = getV(q), getN(q)
    e = np.zeros(len(P))
    for p in pieces:
        a, b = XY(P, p)
        e = np.maximum(e, np.clip(np.minimum(p[2] / 2 - np.abs(a), p[3] / 2 - np.abs(b)) / 1.2, 0, 1) * 1.3)
    setV(q, P + N_ * e[:, None])
    pe = Peau([q])
    apply_mod(q, "SOLIDIFY", thickness=2.4, offset=-1)
    o.append(mode(q, "img"))
    q = nappe(toit(8, 13, False), "toile")
    if (getN(q)[:, 2]).mean() < 0:
        q.data.flip_normals()
    apply_mod(q, "SOLIDIFY", thickness=2.6, offset=-1)
    o.append(mode(net(q, 50), "lo"))
    for j, p in enumerate(pieces):                           # points de couture
        c, s_ = math.cos(p[4]), math.sin(p[4])
        for k in range(26):
            u = k / 26 * 4
            f = u % 1
            a, b = ((f - .5) * p[2], -p[3] / 2) if u < 1 else (p[2] / 2, (f - .5) * p[3]) if u < 2 else ((.5 - f) * p[2], p[3] / 2) if u < 3 else (-p[2] / 2, (.5 - f) * p[3])
            n = np.array((0, -1.0)) if u < 1 else np.array((1.0, 0)) if u < 2 else np.array((0, 1.0)) if u < 3 else np.array((-1.0, 0))
            A, B = [np.array((a, b)) + n * d for d in (-2.6, 2.6)]
            pts = []
            for w in (A, B):
                x, y = p[0] + w[0] * c - w[1] * s_, p[1] + w[0] * s_ + w[1] * c
                m, nn = pe.pres((x, y, 164 - 34 * (92 - x) / 188 - abs(y) * 1.45))
                pts.append(m + nn * (.8 if nn[2] > 0 else -.8))
            o.append(mode(tube([pts[0], (pts[0] + pts[1]) / 2 + (0, 0, .8), pts[1]], [.75, .85, .75], 5, M["soie"]), "img"))
    # perches
    for x, s in ((86, 0), (-92, 1)):
        h = zf(x)
        for y in (-1, 1):
            o.append(mode(racine(echine([(x + 6, y * 78, -8), (x + 3, y * 40, h * .52), (x, -y * 4, h + 4), (x - 3, -y * 16, h + 22)], 30), np.linspace(5.4, 3.0, 30), 4920 + x + y, "bmort"), "fin"))
    o.append(mode(racine(echine([(112, 0, zf(108) + 3), (40, 3, zf(40) + 3), (-30, -3, zf(-30) + 2), (-106, 0, zf(-104) + 2)], 40), np.linspace(4.6, 3.6, 40), 4925, "bmort"), "fin"))
    for x in (90, -90):                                      # ligatures
        for k in range(4):
            q = np.linspace(0, TAU, 15)
            o.append(mode(tube(np.stack([x - 4 + k * 3 + 0 * q, np.cos(q) * 8, zf(x) + 3 + np.sin(q) * 8], 1), [1.4] * 15, 5, M["paille"]), "img"))
    for x, y in ((74, -1), (-74, -1), (70, 1), (-78, 1)):   # piquets et tendeurs
        o.append(mode(madrier((x * 1.08, y * 122, -8), (x * 1.04, y * 116, 20), 6, 6, 4930 + x + y, "bmort", usure=1.2), "fin"))
        fil(o, echine([(x, y * 96, 12), (x * 1.03, y * 107, 14), (x * 1.05, y * 117, 13)], 8), 1.2, "paille", 3)
    # dedans
    o.append(mode(place(block(120, 58, 9, 4940, M["paille"], 9, 1.2), (-14, -34, 0), (0, 0, 4)), "fin"))
    q = place(grid_box(15), (0, 0, 0))
    P = getV(q) * (104, 52, 7)
    P[:, 2] += 11 + 2.6 * fbm(P / 14, 3, 4941) + 1.5 * np.sin(P[:, 0] / 7 + P[:, 1] / 15)
    setV(q, P)
    q.data.materials.clear()
    q.data.materials.append(M["vin"])
    o.append(mode(place(q, (-18, -34, 0), (0, 0, 4)), "fin"))
    for q in sac((18, 34, 22), .82, 4945, "cuirs"):
        o.append(mode(q, "fin"))
    for q in KC.caisse_(36, 4946, (-34, 40, 0), 12):
        o.append(mode(q, "fin"))
    # feu froid devant
    for i in range(8):
        a = i * TAU / 8
        o.append(place(roc(17, 15, 13, 4950 + i, ("rns", "rn")[i % 2], 11, .6, .92, 4), (112 + math.cos(a) * 21, -16 + math.sin(a) * 21, 4), tuple(g.uniform(-15, 15, 2)) + (g.uniform(0, 360),)))
    o.append(place(roc(34, 32, 8, 4960, "houil", 9, .7, .95, 4, 1.6), (112, -16, 1)))
    for i in range(3):
        a = i * 2.1
        o.append(mode(tronc(np.array([(112 - math.cos(a) * 14, -16 - math.sin(a) * 14, 5), (112 + math.cos(a) * 4, -16 + math.sin(a) * 4, 10), (112 + math.cos(a) * 15, -16 + math.sin(a) * 15, 7)]), [3.6, 3.2, 2.4], .4, 4962 + i, M["houil"]), "fin"))
    livre(o, "CampTente", (252, 252, 188), 2600, 1024, dist=780, az=-30, az2=0, el=30, cible=(6, 0, 56), touche=1.8, saillie=4.5)


def cercleboss():
    """Cercle de pierres levees de dix metres : onze pierres gravees dont une couchee, dalles au ras du sol, fils tendus de l'une a l'autre, sceau au centre."""
    debut()
    g = rng(5000)
    o = []
    n = 11
    tetes = []
    for i in range(n):
        a = math.radians(i * 360 / n + 16.4)
        h = (236, 178, 252, 196, 150, 244, 186, 228, 160, 256, 200)[i]
        L, ep = g.uniform(74, 98), g.uniform(42, 54)
        s = stele(L, ep, h, 5010 + i, i % 3, 9000)
        for q in s:
            if q is s[0]:
                q.data.materials[0] = M[("rn", "gris", "rnm")[i % 3]]
        couche = i == 4
        if couche:
            pose(s, (0, 0, 0), (0, 82, 0))
            pose(s, (-h * .5, 0, 24))
        else:
            courbure(s, h, 20)
            pose(s, (0, 0, 0), (g.normal() * 3.4, g.normal() * 3, 0))
        for q in s[1:]:
            q.data.materials[0] = M["sceau"]
        r = 452 if not couche else 400
        c = (math.cos(a) * r, math.sin(a) * r, 0)
        pose(s, c, (0, 0, math.degrees(a) + 180 + (38 if couche else g.normal() * 5)))
        o += [mode(s[0], "roc")] + [mode(q, "img") for q in s[1:]]
        if not couche:                                       # tour de fil : contour vrai de la pierre a cette hauteur
            V = getV(s[0])
            zt = float(V[:, 2].max()) * .76
            S_ = V[np.abs(V[:, 2] - zt) < 9]
            m_ = S_.mean(0)
            t = np.linspace(0, TAU, 33)
            D = np.stack([np.cos(t), np.sin(t)], 1)
            R_ = np.array([np.max((S_[:, :2] - m_[:2]) @ d) for d in D])
            W = np.stack([m_[0] + D[:, 0] * R_ * .97, m_[1] + D[:, 1] * R_ * .97, zt + 2.5 * np.sin(t * 2 + i)], 1)
            d_ = W[int(np.argmin(np.linalg.norm(W[:, :2], axis=1)))]
            for e in (0, 3.4, 6.6):
                o.append(mode(tube(W + (0, 0, e), [1.7] * 33, 6, M["soie"]), "img"))
            tetes.append((i, d_ + (0, 0, 3), a, h))
        for j in range(3):                                   # calage au pied
            b = a + g.uniform(-.13, .13)
            k = g.uniform(22, 40)
            rr = r + g.uniform(-44, 30)
            o.append(place(roc(k * 1.4, k, k * .8, 5040 + i * 4 + j, ("rn", "rns", "rnm")[j], 11, .6, .92, 4), (math.cos(b) * rr, math.sin(b) * rr, k * .15), tuple(g.uniform(-15, 15, 2)) + (g.uniform(0, 360),)))
    for r, m, l in ((250, 13, 96), (352, 0, 0)):             # dalles usees, presque au ras du sol
        for i in range(m):
            if i in (3, 9):
                continue
            a = i * TAU / m + g.normal() * .04
            q = block(l * g.uniform(.7, 1.0), l * g.uniform(.9, 1.15), 11, 5100 + i, M[("gris", "rn", "rnm")[i % 3]], 11, 1.3)
            o.append(mode(place(q, (math.cos(a) * r, math.sin(a) * r, -5.5), (g.normal() * 1.0, g.normal() * 1.0, math.degrees(a) + g.normal() * 6)), "roc"))
    # le sceau : disque grave d'une aiguille et d'un oeil, fil lumineux dans les traits
    v = Vol((-150, -150, -9), (150, 150, 9), 1.9)
    r, a = np.sqrt(v.X ** 2 + v.Y ** 2), np.arctan2(v.Y, v.X)
    F = np.maximum(r - 138 - 3 * np.sin(a * 7), np.abs(v.Z) - 6.2)
    trait_ = np.minimum(np.abs(r - 116), np.abs(r - 104))
    oeil = np.abs(np.sqrt((v.X / 1.0) ** 2 + (v.Y / .46) ** 2) - 66) * .6
    aig = np.abs(v.Y - .02 * v.X) + 60 * (np.abs(v.X) > 92) - 1.5 * np.clip(1 - np.abs(v.X) / 92, 0, 1)
    ray = np.where((r > 78) & (r < 104), np.abs(np.mod(a * 12 / TAU + .5, 1) - .5) * TAU / 12 * r, 60)
    tr = np.minimum(np.minimum(trait_, oeil), np.minimum(aig, ray))
    F = np.maximum(F, -np.maximum(tr - 2.6, 2.4 - v.Z))
    f1 = np.abs(v.X * .62 + v.Y * .78 - 16 - 7 * np.sin(v.Y / 21))      # la dalle s'est fendue
    F = np.maximum(F, 1.8 - f1)
    q = sculpte(v, F, "gris", 5150, 30000, .5, 22, .5)
    zone(q, lambda C: (C[:, 2] > 1.2) & (C[:, 2] < 3.9) & (np.hypot(C[:, 0], C[:, 1]) < 119) & (fbm(C / 40, 3, 5151) > -.12), "sceau")
    o.append(mode(q, "roc"))
    # fils tendus entre les tetes
    for k, ((i, p, a, h), (j, q, b, h2)) in enumerate(zip(tetes, tetes[1:] + tetes[:1])):
        if (j - i) % n > 1:
            continue
        m = (p + q) / 2
        if k in (2, 6):                                      # rompus : deux bouts qui pendent
            for u, w in ((p, q), (q, p)):
                d = (w - u) / np.linalg.norm(w - u)
                fil(o, echine([u, u + d * 24 - (0, 0, 30), u + d * 34 - (0, 0, 90), u + d * 30 - (0, 0, 140)], 14), np.linspace(2.6, 1.2, 14), "soie", 3, eps=.8)
            continue
        K = echine([p, m * (.97, .97, 1) - (0, 0, 26 + 10 * (k % 2)), q], 20)
        fil(o, K, 2.1, "filor" if k % 3 == 1 else "soie", 3, eps=.6)
    livre(o, "CercleBoss", (1000, 1000, 262), 3700, 2048, dist=1900, az=-60, el=34, cible=(0, 0, 40), touche=4.5, saillie=9, ilot=.002)


# ================================================================== Planche
ORDRE = """GPierre0 GPierre1 GCharbon0 GCharbon1 GCuivre0 GCuivre1 GFer0 GFer1 GLune0 GLune1 GEtoile0 GEtoile1 GGemme0 GGemme1 GCristal0 GCristal1 GArgile
Cailloux Branche Herbes BuissonPlein BuissonVide Champignons CarottesSauvages Dune BoisMort SouchePetite Pousse Pousse2
Ble0 Ble1 Ble2 Ble3 Carotte0 Carotte1 Carotte2 Carotte3 Courge0 Courge1 Courge2 Courge3 Lin0 Lin1 Lin2 Lin3 LabourSec LabourHumide
EntreeGrotte SortieGrotte Descente RocNoir0 RocNoir1 RocNoir2 Stalagmite0 Stalagmite1 Etai ChampiLum0 ChampiLum1 Ossements Toile
Tombe Balafre FilsPendus RuineA RuineB CampTente CercleBoss""".split()


def planche(col=7):
    """Toutes les pieces finies : trois quarts et vue du jeu, nom, cotes et triangles."""
    reset()
    T = json.load(open(MESURES))
    L = [n for n in ORDRE if n in T and os.path.exists(os.path.join(PREVIEW, "SM_S_%s.png" % n))]
    c, b = 220, 26
    lig = (len(L) + col - 1) // col
    W, H_ = col * (c * 2 + 6), lig * (c + b + 6)
    A = np.full((H_, W, 3), .055, np.float32)
    vm = Nodes("texte")
    e, out = vm.n("Emission"), vm.n("OutputMaterial")
    vm.l(e.outputs[0], out.inputs[0])
    for i, n in enumerate(L):
        a = lit_png(os.path.join(PREVIEW, "SM_S_%s.png" % n))
        a = a[:440, :880].reshape(220, 2, 440, 2, 3).mean((1, 3))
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
    s.render.filepath = os.path.join(PREVIEW, "_txt.png")
    bpy.ops.render.render(write_still=True)
    t = lit_png(os.path.join(PREVIEW, "_txt.png"))
    os.remove(os.path.join(PREVIEW, "_txt.png"))
    t = t / max(t.max(), 1e-3)
    save_png("planche_kit_terres_b", np.maximum(A, t * .92 * (t > .35)), folder=PREVIEW)
    log("planche", len(L), "pieces, manquent :", [n for n in ORDRE if n not in L])


# ================================================================== Pieces finies, a la vraie camera du jeu
def charge(nom, loc=(0, 0, 0), rz=0.0):
    """Relit un .mesh exporte et ses textures, avec la matiere du jeu en gros (M_Prop, ou M_Leaf pour les plantes)."""
    with open(os.path.join(OUT, "SM_S_%s.mesh" % nom), "rb") as f:
        nv, nt = struct.unpack("<II", f.read(8))
        V, N_, UV, C = (np.frombuffer(f.read(nv * 4 * k), "<f4").reshape(-1, k).copy() for k in (3, 3, 2, 4))
        T = np.frombuffer(f.read(nt * 12), "<i4").reshape(-1, 3)
    V[:, 1] *= -1
    N_[:, 1] *= -1
    UV[:, 1] = 1 - UV[:, 1]
    q = mesh(nom, V, T, None, True, UV)
    q.data.normals_split_custom_set_from_vertices(N_.tolist())
    p = os.path.join(OUT, "T_S_%s_" % nom)
    k = Nodes("jeu_" + nom)
    bs, out = k.n("BsdfPrincipled"), k.n("OutputMaterial")
    k.l(bs.outputs[0], out.inputs[0])
    bs.inputs["Specular IOR Level"].default_value = .4
    if os.path.exists(p + "C.png") and json.load(open(MESURES)).get(nom, {}).get("vc", 0) == 0:
        I = {}
        for c in "CNM":
            i = bpy.data.images.load(p + c + ".png")
            i.alpha_mode = "CHANNEL_PACKED"
            i.colorspace_settings.name = "sRGB" if c == "C" else "Non-Color"
            I[c] = k.n("TexImage", image=i)
        s, sn, cn, nm = k.n("SeparateColor"), k.n("SeparateColor"), k.n("CombineColor"), k.n("NormalMap")
        k.l(I["M"].outputs[0], s.inputs[0])
        k.l(I["N"].outputs[0], sn.inputs[0])
        k.l(sn.outputs[0], cn.inputs[0])
        k.l(k.math("SUBTRACT", 1.0, sn.outputs[1]), cn.inputs[1])
        k.l(sn.outputs[2], cn.inputs[2])
        k.l(cn.outputs[0], nm.inputs["Color"])
        k.l(nm.outputs[0], bs.inputs["Normal"])
        k.l(k.mix(1.0, I["C"].outputs[0], (.72, .72, .72), "MULTIPLY"), bs.inputs["Base Color"])
        k.l(s.outputs[1], bs.inputs["Roughness"])
        k.l(s.outputs[2], bs.inputs["Metallic"])
        k.l(k.mix(.6, I["C"].outputs[0], k.mix(1.0, I["C"].outputs[0], I["C"].outputs[0], "MULTIPLY")), bs.inputs["Emission Color"])
        k.l(k.math("MULTIPLY", I["M"].outputs["Alpha"], 1.7), bs.inputs["Emission Strength"])
    else:
        a = k.n("Attribute", attribute_name="col")
        k.l(k.mix(1.0, a.outputs["Color"], (1.15, 1.15, 1.15), "MULTIPLY"), bs.inputs["Base Color"])
        bs.inputs["Roughness"].default_value = .72
        set_col(q, "col", C)
    q.data.materials.append(k.m)
    return place(q, loc, (0, 0, rz)), V


def calme(a, garde=.54):
    """Imitation de M_Calme : le decor perd de sa couleur dans le jeu."""
    c = np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)
    l = (c @ np.array((.30, .55, .15)))[..., None]
    mx, mn = c.max(-1, keepdims=True), c.min(-1, keepdims=True)
    s = (mx - mn) / np.maximum(mx, 1e-4)
    t = np.clip((s - .30) / .45, 0, 1)
    k = garde * (1 - .28 * t * t * (3 - 2 * t))
    ch = np.clip((c[..., :1] - c[..., 2:]) / np.maximum(mx, 1e-4) * 2.4 - .20, 0, 1) * np.clip((l - .10) / .35, 0, 1)
    k = k + (1 - k) * ch * .85
    f = np.clip((l - .03) / .37, 0, 1)
    f = f * f * (3 - 2 * f)
    lune = np.array((.70, .90, 1.36)) * (1 - f) + np.array((.90, .98, 1.12)) * f
    e = l * lune * (1 - k) + c * k
    e = np.clip(e, 0, 1)
    return np.where(e <= .0031308, e * 12.92, 1.055 * np.maximum(e, 1e-6) ** (1 / 2.4) - .055)


def ligne(noms, nom="terres_b_ligne", pas=170, par=6, dist=1400, el=56, rz=0.0, res=(1920, 1080), brut=False, colle=0, sous=None):
    """Aligne des pieces finies devant la camera du jeu : 56 degres, 14 m, champ de 45 degres, decor calme comme dans le jeu."""
    reset()
    terre()
    n = (len(noms) + par - 1) // par
    for i, w in enumerate(noms):
        p = ((i % par - (min(par, len(noms)) - 1) / 2) * pas, ((n - 1) / 2 - i // par) * pas * (1.0 if colle else 1.12), 0)
        charge(w, p, rz)
        if sous:                                             # la terre labouree dessous
            charge(sous, p, rz)
    preview("_ligne", (0, 0, 40), dist, az=-90, el=el, samples=40, res=res, fov=45, sun=2.6, sky=.50)
    p = os.path.join(PREVIEW, "_ligne.png")
    a = lit_png(p)
    os.remove(p)
    save_png(nom, a if brut else calme(a), folder=PREVIEW)


# ================================================================== Lancement
def buissonplein():
    buisson(1)


def buissonvide():
    buisson(0)


def laboursec():
    labour(0)


def labourhumide():
    labour(1)


SPECIAL = {}


def lance(espace):
    import traceback
    A = sys.argv[sys.argv.index("--") + 1:]
    if A[0] == "ligne":                                     # ligne [pas=100] [par=3] [nom=...] [dist=...] [el=...] [rz=...] Piece ...
        k = dict(q.split("=") for q in A[1:] if "=" in q)
        ligne([q for q in A[1:] if "=" not in q], **{a: b if a in ("nom", "sous") else int(b) for a, b in k.items()})
        return log("FINI")
    if A[0] == "planche":
        planche()
        return log("FINI")
    ESSAI[0] = "essai" in A
    for w in A:
        if w == "essai":
            continue
        try:
            espace[SPECIAL.get(w, w)]() if SPECIAL.get(w, w) in espace else espace[w[:-1]](int(w[-1]))
        except Exception:
            log("ECHEC de", w)
            traceback.print_exc()
        if RANGS:
            L, m = RANGS[::-1], 2 if len(RANGS) > 2 else 1
            while len(L) % m:
                L = [np.zeros_like(L[0])] + L
            save_png("terres_b_essai" if ESSAI[0] else "terres_b_fini", np.concatenate([np.concatenate(L[i:i + m][::-1], 1) for i in range(0, len(L), m)], 0), folder=PREVIEW)
    log("FINI")


if __name__ == "__main__":
    lance(globals())
