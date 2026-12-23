"""Construit dans Unreal les cartes du Val, du Pont, du Cratere et de l'Ile, a partir de Saved/Art/_decor_<NOM>.json (fait par Art/decor_carte.py).

Etapes (variable MOBA_STEPS) : sol (matiere du terrain), level.   MOBA_ONLY = Val, Pont, Cratere ou Ile.
"""
import json
import os
import traceback

import unreal

import art_import as I
import build_world as W
from art_import import ART, load, mat_instance, tex_node, vide
from build_world import EAL, MEL, MP, ROOT, Mat, log

CARTES = ("Val", "Pont", "Cratere", "Ile")
NOMS = [n for n in CARTES if not I.ONLY or n in I.ONLY]

BRUIT = """
struct NZ {
  float h(float2 p) { return frac(sin(dot(p, float2(127.1, 311.7))) * 43758.5453); }
  float v(float2 p) { float2 i = floor(p), f = frac(p); f = f * f * (3 - 2 * f); return lerp(lerp(h(i), h(i + float2(1, 0)), f.x), lerp(h(i + float2(0, 1)), h(i + float2(1, 1)), f.x), f.y); }
  float b(float2 p) { return v(p) * 0.5 + v(p * 2.1 + 7) * 0.27 + v(p * 4.3 + 3) * 0.15 + v(p * 8.9 + 1) * 0.08; }
} nz;
"""

# Ce qui change d'une carte a l'autre : teintes des pierres (voies, bases, ruines, zone sauvage), part d'herbe, grisaille de la zone sauvage, neige
STYLE = {
    "val": dict(voie="0.0590, 0.0560, 0.0575", base="0.0500, 0.0530, 0.0640", ruine="0.0500, 0.0490, 0.0510", sauvage="0.0360, 0.0390, 0.0380", herbe=1.0, chemin=2.05, gris=.26, neige=0, axe="float2(0.7071, -0.7071)"),
    "pont": dict(voie="0.0700, 0.0790, 0.0980", base="0.0660, 0.0740, 0.0920", ruine="0.0600, 0.0680, 0.0850", sauvage="0.0560, 0.0640, 0.0800", herbe=.0, chemin=1.10, gris=.5, neige=1, axe="float2(0.7071, -0.7071)"),
    "cratere": dict(voie="0.0680, 0.0560, 0.0500", base="0.0580, 0.0560, 0.0640", ruine="0.0560, 0.0490, 0.0470", sauvage="0.0440, 0.0400, 0.0430", herbe=.22, chemin=1.20, gris=.30, neige=0, axe="float2(1, 0)"),
    # L'Ile : herbe et neige suivent le masque des regions (Bi : r neige, g sable, b terre de l'Envers, a sel)
    "ile": dict(voie="0.0640, 0.0580, 0.0560", base="0.0560, 0.0560, 0.0640", ruine="0.0520, 0.0500, 0.0500", sauvage="0.0420, 0.0430, 0.0400", herbe="(1 - saturate(Bi.r + Bi.g + Bi.b * 0.9 + Bi.a * 0.8))", chemin=1.55, gris=.22, neige="Bi.r", axe="float2(1, 0)"),
}

# Terres particulieres de l'Ile, posees par-dessus le sol commun
TERRES = """
if (Bi.g > 0.02)                                                                             // sable de Sahr-Vey : rides du vent, plaques de verre fondu
{
  float2 v = P.xy + float2(nz.b(P.xy / 340.0), nz.b(P.yx / 310.0)) * 260.0;
  float ri = abs(frac(dot(v, float2(0.82, 0.57)) / 46.0 + nz.b(P.xy / 120.0) * 1.4) - 0.5) * 2.0, du = nz.b(P.xy / 1300.0 + 9.0);
  float q = Bi.g * smoothstep(0.30, 0.62, 1.0 - wk * 0.55 + (0.5 - K.a) * 0.25 + (du - 0.5) * 0.9) * (1 - r * 0.45) * (1 - base * 0.35);
  float3 sa = lerp(float3(0.150, 0.092, 0.052), float3(0.235, 0.160, 0.092), smoothstep(0.30, 0.66, du)) * (0.82 + 0.30 * ri) * (0.80 + 0.40 * nz.b(P.xy / 21.0)) * lerp(0.62, 1.0, S.a);
  c = lerp(c, sa, q * 0.92);
  Nrm = normalize(lerp(Nrm, VN + float3(float2(0.82, 0.57) * (ri - 0.5) * 0.34, 0), q));
  float ve = smoothstep(0.655, 0.675, nz.b(P.xy / 480.0 + 51.0)) * Bi.g * (1 - r);
  c = lerp(c, float3(0.030, 0.058, 0.056) + 0.05 * smoothstep(0.50, 0.53, nz.v(P.xy / 34.0)) * smoothstep(0.58, 0.54, nz.v(P.xy / 34.0)), ve * 0.8);
  Rgh.x = lerp(lerp(Rgh.x, 0.92, q), 0.14, ve * 0.9);
}
if (Bi.b > 0.02)                                                                             // l'Envers : terre violette, craquelee, d'ou monte une lueur
{
  float2 v = P.xy + (float2(nz.b(P.xy / 230.0), nz.b(P.yx / 210.0 + 4.0)) - 0.5) * 230.0;
  float fi = abs(nz.b(v / 300.0 + 23.0) - 0.5), fe = smoothstep(0.022, 0.004, fi) * smoothstep(0.35, 0.80, Bi.b) * (1 - r);
  c = lerp(c, dot(c, float3(0.34, 0.50, 0.16)) * float3(1.02, 0.74, 1.24) * lerp(0.62, 0.92, nz.b(P.xy / 420.0)), Bi.b * 0.85);
  c = lerp(c, float3(0.010, 0.006, 0.014), smoothstep(0.050, 0.018, fi) * smoothstep(0.35, 0.80, Bi.b) * (1 - r) * 0.8);
  Mist += float3(0.42, 0.07, 0.50) * fe * (0.55 + 0.45 * sin(T * 0.7 + P.x / 260.0 + P.y / 330.0)) * 0.55;
}
if (Bi.a > 0.02)                                                                             // marais de Selmorne : croutes de sel, vase, eau morte
{
  float2 v = P.xy + (float2(nz.b(P.xy / 90.0), nz.b(P.yx / 80.0)) - 0.5) * 60.0, k = floor(v / 95.0), e = frac(v / 95.0);
  float2 m1 = 9.0;
  for (int i = -1; i <= 1; i++) for (int j = -1; j <= 1; j++) { float2 o = float2(i, j) + float2(nz.h(k + float2(i, j)), nz.h(k + float2(i, j) + 31.0)); float di = length(o - e); m1 = di < m1.x ? float2(di, m1.x) : float2(m1.x, min(m1.y, di)); }
  float jo = smoothstep(0.02, 0.10, m1.y - m1.x), se = smoothstep(0.47, 0.60, nz.b(P.xy / 540.0 + 14.0) + 0.05 * jo) * Bi.a * (1 - r) * (1 - wk * 0.45);
  c = lerp(c, c * float3(0.62, 0.66, 0.60), Bi.a * 0.55);
  c = lerp(c, float3(0.215, 0.225, 0.215) * lerp(0.55, 1.0, jo) * (0.80 + 0.36 * nz.b(P.xy / 30.0)) * lerp(0.70, 1.0, S.a), se * 0.80);
  float mo = smoothstep(0.42, 0.37, nz.b(P.xy / 540.0 + 14.0)) * Bi.a * (1 - r);
  c = lerp(c, float3(0.016, 0.026, 0.024), mo * 0.72);
  Nrm = normalize(lerp(Nrm, VN, mo * 0.9));
  Rgh.x = lerp(lerp(Rgh.x, 0.70, se), 0.13, mo);
}
"""

CODE = BRUIT + """
float big = smoothstep(0.30, 0.70, nz.b(P.xy / 980.0 + 60.0));
float wd = S.r, wk = S.g, wf = S.b, base = Zo.r, jg = Zo.g;
// Le dallage tombe en ruine par nappes
float ru = smoothstep(0.52, 0.54, nz.b(P.xy / 1250.0) + (1 - wk) * 0.14 - 0.06 + (K.a - 0.5) * 0.02) * (1 - base);
ru = max(max(ru, jg), smoothstep(0.575, 0.592, nz.b(P.xy / 920.0 + 33.0) + (1 - wk) * 0.15 + (K.a - 0.5) * 0.03) * base);
K = lerp(lerp(Voi, K, base), Q, ru);
// Tout se tient autour d'une seule teinte : le sol reste derriere les personnages
float3 moy = lerp(lerp(float3(@VOIE@), float3(@BASE@), base), lerp(float3(@RUINE@), float3(@SAUVAGE@), jg), ru);
K.rgb = max(lerp(moy, K.rgb, lerp(0.40, 0.50, jg)), 0);
D.rgb = lerp(moy, D.rgb, 0.34);
float grain = nz.b(P.xy / 17.0);
K.rgb += float3(0.014, 0.012, 0.010) * smoothstep(0.065, 0.015, dot(K.rgb, float3(0.30, 0.55, 0.15))) * (0.35 + 1.30 * grain) * (1 - jg * 0.8);
float2 vn2 = lerp(Voin.xy, Kn.xy, base), qn = float2(Qn.x * 0.766 + Qn.y * 0.643, Qn.y * 0.766 - Qn.x * 0.643);
// La boue recouvre des pans entiers, l'herbe des clairieres
float boue = smoothstep(0.60, 0.74, nz.b(P.xy / 760.0 + 19.0)) * (1 - base);
wd = max(wd - wk * 0.35 * (1 - base * 0.6), 0) + wk * boue * 1.05;
float pre = smoothstep(0.45, 0.58, nz.b(P.xy / 860.0 + 77.0)) * (1 - wk) * HERBE;
wd *= 1 - pre * 0.70;
wf *= 1 - pre * 0.35;
float wg = saturate(1.05 - max(max(wd, wk), wf) * 1.15 + (big - 0.42) * 0.35 + pre * 0.30) * HERBE;
float4 w = float4(wg, wd, wk * 1.15, wf), h = float4(G.a * 0.55 + 0.12, D.a * 0.7, K.a * 1.0, F.a * 0.7) * 0.62;
w.y += 0.02;
w = w + h * smoothstep(0.0, 0.12, w);
float top = max(max(w.x, w.y), max(w.z, w.w)) - 0.07;
w = max(w - top, 0);
w /= dot(w, 1);
float side = smoothstep(-0.6, 0.6, dot(P.xy, AXE) / 8000.0);
float3 camp = lerp(float3(0.96, 1.00, 0.99), float3(1.07, 0.95, 0.98), side);
D.rgb = lerp(D.rgb, dot(D.rgb, float3(0.34, 0.50, 0.16)) * lerp(float3(1.12, 0.98, 0.88), float3(0.98, 1.02, 0.94), jg), 0.60);
D.rgb *= 0.78 + 0.44 * grain;
float2 pk = floor(P.xy / 13.0);                                                              // petits cailloux pris dans la terre
float ph = nz.h(pk);
float2 pf = frac(P.xy / 13.0) - 0.5 - (float2(nz.h(pk + 17.0), nz.h(pk + 41.0)) - 0.5) * 0.55;
D.rgb = lerp(D.rgb, float3(0.120, 0.112, 0.112) * (0.65 + ph * 0.5 + pf.y * 1.6), 0.6 * step(0.92, ph) * smoothstep(0.24, 0.17, length(pf * float2(1.0, 1.35))));
G.rgb = lerp(dot(G.rgb, float3(0.32, 0.52, 0.16)) * float3(0.90, 1.05, 0.96), G.rgb, 0.52);
float3 g = G.rgb * lerp(float3(0.78, 0.94, 1.00), float3(1.08, 1.05, 0.86), big);
float3 c = g * w.x + D.rgb * lerp(0.92, 1.14, big) * w.y + K.rgb * lerp(1.02, 1.20, big) * lerp(float3(0.96, 0.99, 1.04), float3(1.04, 1.00, 0.96), smoothstep(0.35, 0.65, nz.b(P.xy / 1700.0 + 5.0))) * w.z + F.rgb * w.w;
float2 n = -(Gn.xy * 0.5 * w.x + Dn.xy * 0.55 * w.y + Fn.xy * 0.7 * w.w), kn = -vn2;
n += lerp(float2(kn.x * 0.94 - kn.y * 0.34, kn.y * 0.94 + kn.x * 0.34), -qn, ru) * lerp(0.62, 0.74, jg) * w.z;
// Salissures larges : trainees de terre, suie, pierre delavee
float ta = nz.b(P.xy / 460.0 + 11.0), tb = nz.b(P.xy / 130.0 + 71.0), tache = smoothstep(0.47, 0.64, ta * 0.72 + tb * 0.28);
c *= lerp(1, float3(0.70, 0.66, 0.63), tache * 0.46 * w.z);
c *= lerp(1, float3(1.20, 1.17, 1.13), smoothstep(0.44, 0.32, ta * 0.6 + tb * 0.4) * w.z * 0.40);
// Flaques dans les creux
float fl = smoothstep(0.655, 0.673, nz.b(P.xy / 760.0 + 41.0) + (0.42 - lerp(D.a, K.a, saturate(w.z * 1.5))) * 0.10) * smoothstep(0.62, 0.46, lerp(D.a * 0.75, K.a, saturate(w.z * 1.5))) * saturate((wk + wd) * 1.4 - 0.4) * 0.40 * (1 - NEIGE);
n *= 1 - fl;
c = lerp(c, c * float3(0.34, 0.40, 0.48), fl * 0.85);
float r = smoothstep(0.86, 0.62, VN.z + (R.a - 0.5) * 0.22);
c = lerp(c, lerp(R.rgb, dot(R.rgb, float3(0.32, 0.52, 0.16)) * float3(0.98, 1.00, 0.96), 0.45), r);
float mousse = smoothstep(0.50, 0.68, nz.b(P.xy / 210.0 + P.z / 330.0 + 13.0)) * smoothstep(0.52, 0.86, VN.z) * r * HERBE;      // les talus verdissent
c = lerp(c, G.rgb * 0.85, mousse * 0.75);
Nrm = normalize(lerp(VN + float3(n, 0), VN + float3(Rn.x * 0.7, -Rn.x * 0.4, -Rn.y) * 0.8, r));
c *= lerp(0.50, 1.0, S.a);
float gris = dot(c, float3(0.32, 0.52, 0.16));
c = lerp(c, gris * float3(0.94, 0.99, 1.02), jg * GRIS);
c = lerp(c, c * 0.80 + float3(0.0080, 0.0086, 0.0084) * (0.7 + 0.6 * nz.b(P.xy / 95.0)), jg);
c *= lerp(camp, 1.0, jg * 0.5);
// Les chemins restent clairs, le sous-bois des massifs sombre et moussu : on voit tout de suite ou passer
float fo = Zo.a * (1 - base * 0.6);
c *= lerp(1.12, CHEMIN, jg) * (1 - fo) + fo;
c = lerp(c, lerp(c * 0.62, G.rgb * lerp(float3(0.42, 0.56, 0.46), float3(0.50, 0.50, 0.50), 1 - HERBE), 0.55), fo * (1 - r * 0.6));
Rgh = lerp(float3(0.90, 0, 0), float3(0.62, 0, 0), w.z * (1 - r) * (1 - tache * 0.8)) * (1 - fl * (1 - r) * 0.88);
Mist = 0;
if (NEIGE > 0.02)                                                                            // neige tassee, congeres le long des murs, glace nue par plaques
{
  float nb = nz.b(P.xy / 520.0 + 3.0) * 0.62 + nz.b(P.xy / 120.0 + 31.0) * 0.38;
  float ne = smoothstep(0.47, 0.60, nb + S.b * 0.34 - wk * 0.10 - base * 0.03 + (0.5 - K.a) * 0.16) * smoothstep(0.55, 0.80, VN.z) * NEIGE;
  float3 nei = float3(0.300, 0.345, 0.430) * (0.80 + 0.34 * nz.b(P.xy / 38.0)) * lerp(0.72, 1.0, S.a);
  c = lerp(c, nei, ne * 0.90);
  n = lerp(n, float2(nz.v(P.xy / 21.0) - nz.v(P.xy / 21.0 + 0.7), nz.v(P.yx / 23.0) - nz.v(P.yx / 23.0 + 0.7)) * 0.35, ne);
  float gl = smoothstep(0.60, 0.66, nz.b(P.xy / 640.0 + 88.0)) * (1 - ne) * (1 - r) * (1 - base * 0.6) * NEIGE;
  c = lerp(c, float3(0.040, 0.085, 0.130) + 0.05 * smoothstep(0.47, 0.50, nz.b(P.xy / 90.0)) * smoothstep(0.55, 0.50, nz.b(P.xy / 90.0)), gl * 0.75);
  Nrm = normalize(lerp(Nrm, VN + float3(n, 0), saturate(ne + gl * 0.8)));
  Rgh.x = lerp(lerp(Rgh.x, 0.78, ne), 0.16, gl * 0.85);
}
@TERRES@
// Riviere : eau peu profonde, courant lent, ecume sur la berge
float prof = EAUZ - P.z;
if (prof > -7.0 && Zo.b > 0.02)
{
  float2 cour = float2(0.80, 0.60);
  float2 u = P.xy + float2(nz.b(P.xy / 190.0 + T * 0.05), nz.b(P.yx / 170.0 - T * 0.04)) * 60.0;
  float2 u1 = u / 74.0 - cour * T * 0.30, u2 = u / 31.0 - cour * T * 0.42 + 9.0;
  float a = nz.b(u1), b = nz.b(u2);
  float2 on = float2(nz.b(u1 + float2(0.16, 0)) - a, nz.b(u1 + float2(0, 0.16)) - a) * 1.7 + float2(nz.b(u2 + float2(0.16, 0)) - b, nz.b(u2 + float2(0, 0.16)) - b) * 0.8;
  float bord = prof + (nz.b(P.xy / 46.0 + T * 0.10) - 0.5) * 9.0, mo = smoothstep(-1.0, 2.5, bord);
  float fond = 1 - exp(-max(prof, 0) / 19.0);
  float ca = pow(saturate(1 - abs(nz.b(u / 58.0 + T * 0.13) - nz.b(u / 58.0 - T * 0.11 + 5.0)) * 5.0), 5);      // reflets qui dansent sur le lit
  float3 lit = c * float3(0.42, 0.60, 0.62) + ca * float3(0.018, 0.040, 0.040) * (1 - fond * 0.5);
  float3 ea = lerp(lit, float3(0.0095, 0.0450, 0.0560) + float3(0.006, 0.026, 0.028) * smoothstep(0.42, 0.66, a), fond * 0.80);
  float ec = smoothstep(7.0, 2.0, bord) * smoothstep(-1.5, 1.5, bord) * smoothstep(0.38, 0.62, nz.b(P.xy / 27.0 - cour * T * 0.35));
  ec = max(ec, smoothstep(0.715, 0.76, b * 0.55 + a * 0.45 + 0.05) * 0.35);
  ea = lerp(ea, float3(0.150, 0.205, 0.215), ec * 0.60);
  c = lerp(c * lerp(1.0, 0.55, smoothstep(-7.0, 0.0, prof)), ea, mo);                          // berge mouillee, plus sombre
  Nrm = normalize(lerp(Nrm, float3(on * (1 - ec), 1), mo));
  Rgh.x = lerp(lerp(Rgh.x, 0.34, smoothstep(-7.0, 0.0, prof)), lerp(0.09, 0.55, ec), mo);
}
float deep = saturate((-P.z - 215.0) / 380.0);
c *= 1 - deep;
Mist = lerp(Mist, MistCol * deep, deep);
return c * 0.68;
"""


def cadre(nom):
    d = json.load(open(os.path.join(ART, "_decor_%s.json" % nom)))
    with open(os.path.join(ART, "_hauteur_%s.bin" % nom), "rb") as h:
        import struct
        nx, ny, x0, y0, st = struct.unpack("<II3f", h.read(20))
    return d["style"], x0, y0, (nx - 1) * st, (ny - 1) * st


def step_sol():
    for nom in NOMS:
        if not os.path.exists(os.path.join(ART, "_decor_%s.json" % nom)):
            continue
        style, x0, y0, lx, ly = cadre(nom)
        q = STYLE[style]
        m = Mat("M_Sol" + nom)
        wp, vn = m.node("WorldPosition"), m.node("VertexNormalWS")
        P = {"P": (wp, "")}
        uv0 = m.custom("return (P.xy - float2(%.1f, %.1f)) / float2(%.1f, %.1f);" % (x0, y0, lx, ly), P, 2)
        ond = "float2 q = -P.xy + float2(sin(P.y / 173 + 1.7 * sin(P.x / 311)), sin(P.x / 197 + 1.3 * sin(P.y / 281))) * 15 + float2(sin(P.y / 61 + 2 * sin(P.x / 97)), sin(P.x / 67 + 2 * sin(P.y / 89))) * 4; "
        uv = m.custom("return -P.xy / 1500.0;", P, 2)
        uvk = m.custom(ond + "return float2(q.x * 0.94 + q.y * 0.34, q.y * 0.94 - q.x * 0.34) / 1500.0;", P, 2)
        uvq = m.custom(ond + "return float2(q.x * 0.766 - q.y * 0.643, q.y * 0.766 + q.x * 0.643) / 1500.0 + 0.37;", P, 2)
        uvt = m.custom("return -P.xy / 2100.0;", P, 2)
        uvr = m.custom("return float2(P.x + P.y * 0.7, -P.z * 1.15) / 900.0;", P, 2)
        A = lambda n: load(ROOT + "/Art/T_" + n)
        inp = {"P": (wp, ""), "VN": (vn, ""), "T": (m.node("Time"), ""), "S": (tex_node(m, A("Sol" + nom), None, uv0), "RGBA"), "Zo": (tex_node(m, A("Zone" + nom), None, uv0), "RGBA"), "MistCol": (vide(m, wp), "")}
        for k, n, u in (("G", "Herbe", uv), ("D", "Terre", uvt), ("K", "Dalles", uvk), ("Voi", "Voie", uvk), ("Q", "VoieB", uvq), ("F", "Sousbois", uv), ("R", "Roche", uvr)):
            inp[k] = (tex_node(m, A(n + "_C"), None, u, True), "RGBA")
            inp[k + "n"] = (tex_node(m, A(n + "_N"), None, u, True), "RGB")
        if style == "ile":
            inp["Bi"] = (tex_node(m, A("Biome" + nom), None, uv0), "RGBA")
        texte = lambda v, d: v if isinstance(v, str) else "%.*f" % (d, v)
        code = CODE.replace("@TERRES@", TERRES if style == "ile" else "")
        for a, b in (("@VOIE@", q["voie"]), ("@BASE@", q["base"]), ("@RUINE@", q["ruine"]), ("@SAUVAGE@", q["sauvage"]), ("HERBE", texte(q["herbe"], 2)), ("CHEMIN", "%.2f" % q["chemin"]), ("GRIS", "%.2f" % q["gris"]), ("NEIGE", texte(q["neige"], 1)), ("AXE", q["axe"]), ("EAUZ", "(-62.0)" if style in ("val", "ile") else "(-9999.0)")):
            code = code.replace(a, b)
        x = m.custom(code, inp, 3, ("Nrm", "Rgh", "Mist"))
        m.out(x, "Mist", MP.MP_EMISSIVE_COLOR)
        m.out(x, "", MP.MP_BASE_COLOR)
        m.out(x, "Nrm", MP.MP_NORMAL)
        k = m.node("ComponentMask", r=True, g=False, b=False, a=False)
        MEL.connect_material_expressions(x, "Rgh", k, "")
        m.out(k, "", MP.MP_ROUGHNESS)
        m.out(m.node("Constant", r=.34), "", MP.MP_SPECULAR)
        m.m.set_editor_property("tangent_space_normal", False)
        m.done()
        if style == "pont":                                  # hautes herbes prises par le givre
            for i in range(4):
                mi = mat_instance("MI_BuissonG%d" % i, "M_Buisson")
                MEL.set_material_instance_scalar_parameter_value(mi, "Numero", i)
                MEL.set_material_instance_vector_parameter_value(mi, "Tint", unreal.LinearColor(.62, .86, 1.10, 1))
                MEL.set_material_instance_scalar_parameter_value(mi, "TintA", .72)
                EAL.save_loaded_asset(mi)
        log("sol de la carte", nom)


def niveau(nom):
    d = json.load(open(os.path.join(ART, "_decor_%s.json" % nom)))
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    act = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    path = ROOT + "/Maps/" + nom
    if EAL.does_asset_exist(path):
        les.load_level(path)
        for a in act.get_all_level_actors():
            if not isinstance(a, unreal.WorldSettings):
                act.destroy_actor(a)
    else:
        les.new_level(path)
    V, R, LC = unreal.Vector, unreal.Rotator, unreal.LinearColor
    M = lambda n: load(ROOT + "/Meshes/" + n)
    ciel = d["ciel"]

    def spawn(cls, x=0, y=0, z=0, yaw=0, name=None, folder=None, pitch=0):
        a = act.spawn_actor_from_class(cls, V(x, y, z), R(roll=0, pitch=pitch, yaw=yaw))
        if name:
            a.set_actor_label(name)
        if folder:
            a.set_folder_path(folder)
        return a

    # --- Relief et vide
    sol = load(ROOT + "/Materials/M_Sol" + nom)
    for n in d["terrain"]:
        part = n[len("SM_Terrain" + nom)]                    # T passages, I ilots, E pente invisible des escaliers, V sol visible sous les marches
        a = spawn(unreal.StaticMeshActor, name=n[3:], folder="Relief")
        c = a.static_mesh_component
        c.set_static_mesh(M(n))
        c.set_material(0, sol)
        c.set_editor_property("can_ever_affect_navigation", part in "TE")
        if part == "E":
            c.set_editor_property("visible", False)
        if part == "V":
            c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    a = spawn(unreal.StaticMeshActor, 0, 0, ciel.get("vide", -540), name="Vide", folder="Relief")
    c = a.static_mesh_component
    c.set_static_mesh(EAL.load_asset("/Engine/BasicShapes/Plane"))
    c.set_material(0, load(ROOT + "/Materials/M_Void"))
    c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    c.set_editor_property("can_ever_affect_navigation", False)
    c.set_editor_property("cast_shadow", False)
    a.set_actor_scale3d(V(620, 620, 1))

    # --- Lumiere
    sun = spawn(unreal.DirectionalLight, 0, 0, 2000, ciel.get("cap", -118), "Lune", "Lumiere", ciel.get("site", -50))
    c = sun.get_component_by_class(unreal.DirectionalLightComponent)
    c.set_mobility(unreal.ComponentMobility.MOVABLE)
    col = lambda q: unreal.Color(r=q[0], g=q[1], b=q[2], a=255)
    for key, val in (("intensity", ciel.get("lune", 2.9)), ("light_color", col(ciel.get("teinte", (236, 236, 250)))), ("atmosphere_sun_light", True), ("dynamic_shadow_distance_movable_light", 9000), ("light_source_angle", 2.2)):
        c.set_editor_property(key, val)
    spawn(unreal.SkyAtmosphere, name="Atmosphere", folder="Lumiere")
    sky = spawn(unreal.SkyLight, 0, 0, 1500, name="Ciel", folder="Lumiere").get_component_by_class(unreal.SkyLightComponent)
    sky.set_mobility(unreal.ComponentMobility.MOVABLE)
    for key, val in (("real_time_capture", True), ("intensity", ciel.get("ciel", 2.7)), ("light_color", col(ciel.get("ambiance", (255, 218, 184))))):
        sky.set_editor_property(key, val)
    fog = spawn(unreal.ExponentialHeightFog, 0, 0, -260, name="Brume", folder="Lumiere").get_component_by_class(unreal.ExponentialHeightFogComponent)
    for key, val in (("fog_density", .020), ("fog_height_falloff", .55), ("start_distance", 1500.0), ("fog_inscattering_luminance", LC(*ciel.get("brume", (.010, .022, .034)), 1))):
        try:
            fog.set_editor_property(key, val)
        except Exception as e:
            log("brume", key, e)
    pp = spawn(unreal.PostProcessVolume, name="Rendu", folder="Lumiere")
    pp.set_editor_property("unbound", True)
    s = pp.get_editor_property("settings")
    V4 = unreal.Vector4
    for key, val in {"auto_exposure_method": unreal.AutoExposureMethod.AEM_MANUAL, "auto_exposure_apply_physical_camera_exposure": False, "auto_exposure_bias": ciel.get("expo", 0.9),
                     "bloom_intensity": 0.50, "motion_blur_amount": 0.0, "vignette_intensity": 0.32, "color_saturation": V4(1.07, 1.07, 1.07, 1), "color_contrast": V4(1.05, 1.05, 1.05, 1),
                     "color_gain_shadows": V4(.98, 1.0, 1.10, 1), "color_gain_highlights": V4(1.04, 1.01, .95, 1)}.items():
        s.set_editor_property("override_" + key, True)
        s.set_editor_property(key, val)
    pp.set_editor_property("settings", s)
    for x, y, z, r, g, b, cd, ray, n in d["lampes"]:
        p = spawn(unreal.PointLight, x, y, z, 0, n, "Lumiere").get_component_by_class(unreal.PointLightComponent)
        p.set_mobility(unreal.ComponentMobility.MOVABLE)
        for k, v in (("intensity_units", unreal.LightUnits.CANDELAS), ("intensity", cd), ("attenuation_radius", ray), ("light_color", unreal.Color(r=int(r), g=int(g), b=int(b), a=255)), ("cast_shadows", False), ("specular_scale", .6)):
            p.set_editor_property(k, v)

    # --- Regles du jeu
    T, K, MT, BF = unreal.MobaTeam, unreal.MobaKind, unreal.MobaMonsterType, unreal.MobaBuff
    eq = {"bleu": T.BLUE, "rouge": T.RED, "": T.NEUTRAL}

    def acteur(cls, q, n, props, folder="Jeu"):
        a = spawn(cls, q.get("x", 0), q.get("y", 0), q.get("z", 0), q.get("yaw", 0), n, folder)
        for k, v in props.items():
            a.set_editor_property(k, v)
        if q.get("k"):
            a.set_actor_scale3d(V(q["k"], q["k"], q["k"]))
        return a
    for q in d["acteurs"]:
        t = q["t"]
        if t == "voie":
            acteur(unreal.MobaLane, {}, "Voie_%d" % q["id"], dict(lane_id=q["id"], points=[V(x, y, 0) for x, y in q["pts"]]))
        elif t == "herbe":
            acteur(unreal.MobaBrush, q, "Herbes", dict(numero=q["id"], extent=unreal.Vector2D(q["ex"], q["ey"])), "Jungle")
        elif t == "camp":
            acteur(unreal.MobaCamp, q, "Camp_" + q["type"], dict(type=getattr(MT, q["type"].upper()), helpers=q["n"], first_spawn=q["premier"], respawn_time=q["encore"], fin=q.get("fin", 0), crest={"ember": BF.EMBER, "tide": BF.TIDE}.get(q["bonus"], BF.NONE)), "Jungle")
        elif t == "fontaine":
            acteur(unreal.MobaFountain, q, "Fontaine_" + q["eq"], dict(team=eq[q["eq"]]), "Batiments")
        elif t == "boutique":
            acteur(unreal.MobaShop, q, "Boutique_" + q["eq"], dict(team=eq[q["eq"]]), "Batiments")
        elif t == "batiment":
            acteur(unreal.MobaStructure, q, "%s_%s_%d_%d" % (q["type"], q["eq"], q["voie"], q["rang"]), dict(structure_kind={"turret": K.TURRET, "inhib": K.INHIBITOR, "nexus": K.NEXUS}[q["type"]], lane=q["voie"], tier=q["rang"], structure_team=eq[q["eq"]]), "Batiments")
        elif t == "soin":
            acteur(unreal.MobaRelic, q, "Soin", dict(soin=q["soin"], premier=q["premier"], retour=q["retour"], forme=q["forme"]))
        elif t == "point":
            acteur(unreal.MobaPoint, q, "Tour_%d" % q["rang"], dict(rang=q["rang"], nom=q["nom"], depart=eq[q["eq"]]))
        elif t == "vitesse":
            acteur(unreal.MobaVitesse, q, "Vitesse", {})
        elif t == "depart":
            spawn(unreal.PlayerStart, q["x"], q["y"], q["z"], name="Depart", folder="Jeu")
    x0, y0, x1, y1 = d["bornes"]
    nav = spawn(unreal.NavMeshBoundsVolume, 0, 0, 130, name="Navigation", folder="Jeu")
    nav.set_actor_scale3d(V((x1 - x0) / 200, (y1 - y0) / 200, 3.8))
    for q in (nav, pp):                                      # invisibles aux rayons qui cherchent le sol
        q.get_editor_property("brush_component").set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)

    # --- Decor
    for q in d["props"]:
        a = spawn(unreal.StaticMeshActor, q["x"], q["y"], q["z"], q["yaw"], q["m"][3:], "Decor")
        c = a.static_mesh_component
        c.set_static_mesh(M(q["m"]))
        c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        c.set_editor_property("can_ever_affect_navigation", False)
        a.set_actor_scale3d(V(*q["s"]))
        if q["mat"]:
            c.set_material(0, load(ROOT + "/Materials/" + q["mat"]))
    sc = spawn(unreal.MobaScenery, name="Decor", folder="Decor")
    n = 0
    for cle, L in d["lots"].items():
        mesh, mat = cle.split("|")
        sm = M(mesh)
        if not sm:
            log("maillage absent", mesh)
            continue
        tr = [unreal.Transform(V(q[0], q[1], q[2]), R(roll=q[5], pitch=q[4], yaw=q[3]), V(q[6], q[7], q[8])) for q in L]
        sc.add_batch(sm, tr, not mesh.startswith(("SM_Grass", "SM_Haute", "SM_Tuft", "SM_Fern", "SM_Flower", "SM_Broad", "SM_Flamme", "SM_Talus", "SM_K_Nenuphar", "SM_K_Roseau")), 0)
        if mat:
            sc.get_editor_property("batches")[-1].set_material(0, load(ROOT + "/Materials/" + mat))
        n += len(tr)
    les.save_current_level()
    log("niveau %s enregistre : %d acteurs, %d pieces de decor, %d lumieres" % (nom, len(act.get_all_level_actors()), n, len(d["lampes"])))


def step_level():
    for nom in NOMS:
        if os.path.exists(os.path.join(ART, "_decor_%s.json" % nom)):
            niveau(nom)


def run():
    for e in os.environ.get("MOBA_STEPS", "sol,level").split(","):
        try:
            {"sol": step_sol, "level": step_level}[e]()
            log("etape", e, "faite")
        except Exception:
            unreal.log_error("[MOBA] ERREUR dans %s\n%s" % (e, traceback.format_exc()))
    log("TERMINE")
