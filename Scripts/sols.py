"""Matiere des sols, partagee par toutes les cartes : l'image d'avant, pour le tiers du travail de la carte graphique.

Avant, chaque point du sol lisait les quatorze images des matieres, meme invisibles la, et refaisait une douzaine de bruits au sinus. Ici :
- les poids sont calcules d'abord ; une matiere qui ne peut pas se voir (poids nul, ou trop loin derriere la plus forte) n'est pas lue ;
- les grands motifs (ruines, boue, clairieres, taches, flaques) sont peints une fois pour toutes dans T_Champs<carte>0 a 3, a l'endroit exact ou l'ancienne formule les mettait ;
- le grain fin vient de T_Bruit, une image qui se repete (Art/bruits.py).
Les mondes sans fin et les cartes de mod n'ont pas de cadre fixe : tout y vient de T_Bruit.

Lancer : Scripts/run_unreal.ps1 -Module sols -Steps 'bruit,champs,matieres' -Log sols.log
"""
import os
import re
import struct
import traceback

import unreal

import build_world as W
from build_world import EAL, MEL, MP, ROOT, TOOLS, Mat, log

ART = os.path.join(os.path.dirname(W.HERE), "Saved", "Art")
COTE = 2048

# --------------------------------------------------------------------------- Bruits
BRUIT = """
struct NZ {
  float h(float2 p) { return frac(sin(dot(p, float2(127.1, 311.7))) * 43758.5453); }
  float v(float2 p) { float2 i = floor(p), f = frac(p); f = f * f * (3 - 2 * f); return lerp(lerp(h(i), h(i + float2(1, 0)), f.x), lerp(h(i + float2(0, 1)), h(i + float2(1, 1)), f.x), f.y); }
  float b(float2 p) { return v(p) * 0.5 + v(p * 2.1 + 7) * 0.27 + v(p * 4.3 + 3) * 0.15 + v(p * 8.9 + 1) * 0.08; }
} nz;
"""
# Un hachage qui tient loin de l'origine : le sinus se brouille au-dela de quelques centaines de metres
BRUIT2 = BRUIT.replace("return frac(sin(dot(p, float2(127.1, 311.7))) * 43758.5453);", "p -= floor(p / 2048.0) * 2048.0; float3 q = frac(float3(p.xyx) * 0.1031); q += dot(q, q.yzx + 33.33); return frac((q.x + q.y) * q.z);")

# Trois motifs par image : (echelle, decalage). Les memes nombres que dans la matiere.
COMMUN = [((980, 60), (1250, 0), (920, 33)), ((760, 19), (860, 77), (1700, 5))]
CHAMPS = {
    "": COMMUN + [((460, 11), (760, 41), (290, 27)), ((210, 0), (150, 0), (95, 0))],
    "Val": COMMUN + [((460, 11), (760, 41), (980, 60))],
    "Pont": COMMUN + [((460, 11), (760, 41), (520, 3)), ((640, 88), (120, 31), (980, 60))],
    "Cratere": COMMUN + [((460, 11), (760, 41), (980, 60))],
    "Ile": COMMUN + [((460, 11), (760, 41), (520, 3)), ((640, 88), (1300, 9), (480, 51)), ((540, 14), (420, 0), (980, 60))],
}


# Terres : decalages de T_Bruit pour lesquels les abords du point de depart ressemblent a l'ancienne formule (canal, x, y)
DEPART = {(980, 60): ("g", 51.0625, 27.9375), (1250, 0): ("r", 21.1875, 6.8125), (920, 33): ("r", 27.0625, 52.0625), (760, 19): ("r", 38.3125, 15.0625), (860, 77): ("g", 8.9375, 54.1875),
          (1700, 5): ("g", 51.9375, 40.8125), (760, 41): ("g", 24.0625, 26.0625), (460, 11): ("r", 36.9375, 24.9375)}


def champ(nom, ech, dec):
    """Le motif de cette echelle : dans l'image de la carte s'il y est, sinon dans l'image qui se repete."""
    if nom == "Terres" and (ech, dec) in DEPART:
        c, x, y = DEPART[ech, dec]
        return "BR(P.xy / %.1f + float2(%.4f, %.4f), %.1f).%s" % (ech, x, y, ech, c)
    for i, t in enumerate(CHAMPS.get(nom, ())) if nom is not None else ():
        if (ech, dec) in t:
            return "Ch%d.%s" % (i, "rgb"[t.index((ech, dec))])
    return "BR(P.xy / %.1f + %.1f, %.1f).r" % (ech, dec, ech)


def pose(code, nom):
    """Remplace @B<echelle>+<decalage>@ par le motif voulu."""
    return re.sub(r"@B(\d+)\+(\d+)@", lambda m: champ(nom, int(m.group(1)), int(m.group(2))), code)


# --------------------------------------------------------------------------- Outils de la matiere
# BR : bruit en image (r et g : deux bruits ; ba : pente du premier). LU, NO : couleur et relief d'une matiere, lisibles sous condition.
OUTILS = """
#undef BR
#undef LU
#undef NO
#define BR(p, s) Br.SampleLevel(View.MaterialTextureBilinearWrapedSampler, (p) * 0.015625, max(Lp - log2(s), 0.0))
#define LU(t, u, a, b) t.SampleGrad(View.MaterialTextureBilinearWrapedSampler, u, a, b)
#define NO(t, u, a, b) UnpackNormalMap(LU(t, u, a, b)).xy
float3 gX = ddx(P), gY = ddy(P);
float2 dX = gX.xy, dY = gY.xy;
float Lp = 0.5 * log2(max(max(dot(dX, dX), dot(dY, dY)), 1e-6)) + 5.0;
// Les joints ondulent : jamais deux fois la meme dalle
float2 on0 = -P.xy + float2(sin(P.y / 173 + 1.7 * sin(P.x / 311)), sin(P.x / 197 + 1.3 * sin(P.y / 281))) * 15 + float2(sin(P.y / 61 + 2 * sin(P.x / 97)), sin(P.x / 67 + 2 * sin(P.y / 89))) * 4;
float2 onx = ddx(on0) / 1500.0, ony = ddy(on0) / 1500.0;
on0 /= 1500.0;
float2 uk = float2(on0.x * 0.94 + on0.y * 0.34, on0.y * 0.94 - on0.x * 0.34), ukx = float2(onx.x * 0.94 + onx.y * 0.34, onx.y * 0.94 - onx.x * 0.34), uky = float2(ony.x * 0.94 + ony.y * 0.34, ony.y * 0.94 - ony.x * 0.34);
float2 uq = float2(on0.x * 0.766 - on0.y * 0.643, on0.y * 0.766 + on0.x * 0.643) + 0.37, uqx = float2(onx.x * 0.766 - onx.y * 0.643, onx.y * 0.766 + onx.x * 0.643), uqy = float2(ony.x * 0.766 - ony.y * 0.643, ony.y * 0.766 + ony.x * 0.643);
float2 ug = -P.xy / 1500.0, ugx = -dX / 1500.0, ugy = -dY / 1500.0, ut = -P.xy / 2100.0, utx = -dX / 2100.0, uty = -dY / 2100.0;
float2 ur = float2(P.x + P.y * 0.7, -P.z * 1.15) / 900.0, urx = float2(gX.x + gX.y * 0.7, -gX.z * 1.15) / 900.0, ury = float2(gY.x + gY.y * 0.7, -gY.z * 1.15) / 900.0;
"""

# La pierre du sol : grandes dalles des bases (K), pave des voies (V), ruine (Q). ka et kb disent si l'image des dalles, qui ronge le bord des ruines, compte ici.
PIERRE = """
float4 G = 0, D = 0, F = 0, K = 0, R = 0;
[branch] if (lK) { K = LU(tK, uk, ukx, uky); }
@RUINE_CALC@
[branch] if (lP)
{
  [branch] if (base < 0.998 && ru < 0.998) { K = lerp(LU(tV, uk, ukx, uky), K, base); }
  [branch] if (ru > 0.002) { K = lerp(K, LU(tQ, uq, uqx, uqy), ru); }
}
[branch] if (lG) { G = LU(tG, ug, ugx, ugy); }
[branch] if (lD) { D = LU(tD, ut, utx, uty); }
[branch] if (lF) { F = LU(tF, ug, ugx, ugy); }
float r = 0; float3 Nr = 0;
[branch] if (pente) { R = LU(tR, ur, urx, ury); Nr = UnpackNormalMap(LU(nR, ur, urx, ury)).xyz; r = smoothstep(0.86, 0.62, VN.z + (R.a - 0.5) * 0.22); }
"""

# Le relief de ce qui se voit, et rien d'autre
RELIEF = """
float2 n = 0;
[branch] if (r < 0.998 && plat)
{
  [branch] if (w.x > 0.002) { n -= NO(nG, ug, ugx, ugy) * 0.5 * w.x; }
  [branch] if (w.y > 0.002) { n -= NO(nD, ut, utx, uty) * 0.55 * w.y; }
  [branch] if (w.w > 0.002) { n -= NO(nF, ug, ugx, ugy) * 0.7 * w.w; }
  [branch] if (w.z > 0.002)
  {
    float2 m = 0;
    [branch] if (ru < 0.998)
    {
      float2 kn = 0;
      [branch] if (base < 0.998) { kn = -NO(nV, uk, ukx, uky); }
      [branch] if (base > 0.002) { kn = lerp(kn, -NO(nK, uk, ukx, uky), base); }
      m = float2(kn.x * 0.94 - kn.y * 0.34, kn.y * 0.94 + kn.x * 0.34);
    }
    [branch] if (ru > 0.002) { float2 qn = NO(nQ, uq, uqx, uqy); m = lerp(m, -float2(qn.x * 0.766 + qn.y * 0.643, qn.y * 0.766 - qn.x * 0.643), ru); }
    n += m * lerp(0.62, 0.74, jg) * w.z;
  }
}
"""

# --------------------------------------------------------------------------- Le sol commun (Val, Pont, Cratere, Ile, mods, Terres)
CODE = OUTILS + """
float big = smoothstep(0.30, 0.70, @B980+60@);
float wd = S.r, wk = S.g, wf = S.b, base = Zo.r, jg = Zo.g;
// Le dallage tombe en ruine par nappes. La boue recouvre des pans entiers, l'herbe des clairieres
float fa = @B1250+0@ + (1 - wk) * 0.14 - 0.06, fb = @B920+33@ + (1 - wk) * 0.15, fq = @B760+41@;
float boue = smoothstep(0.60, 0.74, @B760+19@) * (1 - base);
wd = max(wd - wk * 0.35 * (1 - base * 0.6), 0) + wk * boue * 1.05;
float pre = smoothstep(0.45, 0.58, @B860+77@) * (1 - wk) * HERBE;
wd *= 1 - pre * 0.70;
wf *= 1 - pre * 0.35;
float wg = saturate(1.05 - max(max(wd, wk), wf) * 1.15 + (big - 0.42) * 0.35 + pre * 0.30) * HERBE;
float4 w = float4(wg, wd + 0.02, wk * 1.15, wf), wh = smoothstep(0.0, 0.12, w), hi = w + float4(0.4154, 0.434, 0.62, 0.434) * wh;
float lo = max(max(w.x, w.y), max(w.z, w.w)) - 0.07, fo = Zo.a * (1 - base * 0.6);
// Ce qui peut se voir ici : le reste n'est pas lu
bool pente = VN.z < 0.97, plat = VN.z > 0.51, lP = plat && ((w.z > 0 && hi.z > lo) || NEIGE > 0.02 || SABLE > 0.02), lF = plat && w.w > 0 && hi.w > lo;
bool lG = (plat && w.x > 0 && hi.x > lo) || fo > 0.002 || (pente && HERBE > 0), lD = plat && (hi.y > lo || (fq > 0.613 && (wk + wd) * 1.4 > 0.4 && NEIGE < 0.98));
bool lK = (lP && base > 0.002) || ((lP || lD) && jg < 0.998 && ((base < 0.998 && abs(fa - 0.53) < 0.021) || (base > 0.002 && abs(fb - 0.5835) < 0.024)));
""" + PIERRE.replace("@RUINE_CALC@", """float ru = smoothstep(0.52, 0.54, fa + (K.a - 0.5) * 0.02) * (1 - base);
ru = max(max(ru, jg), smoothstep(0.575, 0.592, fb + (K.a - 0.5) * 0.03) * base);""") + """
// Tout se tient autour d'une seule teinte : le sol reste derriere les personnages
float3 moy = lerp(lerp(float3(@VOIE@), float3(@BASE@), base), lerp(float3(@RUINE@), float3(@SAUVAGE@), jg), ru);
float grain = BR(P.xy / 17.0, 17.0).r;
K.rgb = max(lerp(moy, K.rgb, lerp(0.40, 0.50, jg)), 0);
K.rgb += float3(0.014, 0.012, 0.010) * smoothstep(0.065, 0.015, dot(K.rgb, float3(0.30, 0.55, 0.15))) * (0.35 + 1.30 * grain) * (1 - jg * 0.8);
w = w + float4(G.a * 0.55 + 0.12, D.a * 0.7, K.a, F.a * 0.7) * 0.62 * wh;
w = max(w - (max(max(w.x, w.y), max(w.z, w.w)) - 0.07), 0);
w /= dot(w, 1);
float side = smoothstep(-0.6, 0.6, dot(P.xy, AXE) / 8000.0);
float3 camp = lerp(float3(0.96, 1.00, 0.99), float3(1.07, 0.95, 0.98), side);
[branch] if (w.y > 0)
{
  D.rgb = lerp(moy, D.rgb, 0.34);
  D.rgb = lerp(D.rgb, dot(D.rgb, float3(0.34, 0.50, 0.16)) * lerp(float3(1.12, 0.98, 0.88), float3(0.98, 1.02, 0.94), jg), 0.60);
  D.rgb *= 0.78 + 0.44 * grain;
  float2 pk = floor(P.xy / 13.0);                                                            // petits cailloux pris dans la terre
  float ph = nz.h(pk);
  [branch] if (ph > 0.92)
  {
    float2 pf = frac(P.xy / 13.0) - 0.5 - (float2(nz.h(pk + 17.0), nz.h(pk + 41.0)) - 0.5) * 0.55;
    D.rgb = lerp(D.rgb, float3(0.120, 0.112, 0.112) * (0.65 + ph * 0.5 + pf.y * 1.6), 0.6 * smoothstep(0.24, 0.17, length(pf * float2(1.0, 1.35))));
  }
}
G.rgb = lerp(dot(G.rgb, float3(0.32, 0.52, 0.16)) * float3(0.90, 1.05, 0.96), G.rgb, 0.52);
float3 g = G.rgb * lerp(float3(0.78, 0.94, 1.00), float3(1.08, 1.05, 0.86), big);
float3 c = g * w.x + D.rgb * lerp(0.92, 1.14, big) * w.y + K.rgb * lerp(1.02, 1.20, big) * lerp(float3(0.96, 0.99, 1.04), float3(1.04, 1.00, 0.96), smoothstep(0.35, 0.65, @B1700+5@)) * w.z + F.rgb * w.w;
""" + RELIEF + """
// Salissures larges : trainees de terre, suie, pierre delavee
float tache = 0;
[branch] if (w.z > 0)
{
  float ta = @B460+11@, tb = BR(P.xy / 130.0 + 71.0, 130.0).r;
  tache = smoothstep(0.47, 0.64, ta * 0.72 + tb * 0.28);
  c *= lerp(1, float3(0.70, 0.66, 0.63), tache * 0.46 * w.z);
  c *= lerp(1, float3(1.20, 1.17, 1.13), smoothstep(0.44, 0.32, ta * 0.6 + tb * 0.4) * w.z * 0.40);
}
// Flaques dans les creux
float fl = smoothstep(0.655, 0.673, fq + (0.42 - lerp(D.a, K.a, saturate(w.z * 1.5))) * 0.10) * smoothstep(0.62, 0.46, lerp(D.a * 0.75, K.a, saturate(w.z * 1.5))) * saturate((wk + wd) * 1.4 - 0.4) * 0.40 * (1 - NEIGE);
n *= 1 - fl;
c = lerp(c, c * float3(0.34, 0.40, 0.48), fl * 0.85);
[branch] if (r > 0)                                                                          // les talus : roche, et mousse par endroits
{
  c = lerp(c, lerp(R.rgb, dot(R.rgb, float3(0.32, 0.52, 0.16)) * float3(0.98, 1.00, 0.96), 0.45), r);
  c = lerp(c, G.rgb * 0.85, smoothstep(0.50, 0.68, BR(P.xy / 210.0 + P.z / 330.0 + 13.0, 210.0).r) * smoothstep(0.52, 0.86, VN.z) * r * HERBE * 0.75);
}
Nrm = normalize(lerp(VN + float3(n, 0), VN + float3(Nr.x * 0.7, -Nr.x * 0.4, -Nr.y) * 0.8, r));
c *= lerp(0.50, 1.0, S.a);
[branch] if (jg > 0)
{
  c = lerp(c, dot(c, float3(0.32, 0.52, 0.16)) * float3(0.94, 0.99, 1.02), jg * GRIS);
  c = lerp(c, c * 0.80 + float3(0.0080, 0.0086, 0.0084) * (0.7 + 0.6 * BR(P.xy / 95.0, 95.0).r), jg);
}
c *= lerp(camp, 1.0, jg * 0.5);
// Les chemins restent clairs, le sous-bois des massifs sombre et moussu : on voit tout de suite ou passer
c *= lerp(1.12, CHEMIN, jg) * (1 - fo) + fo;
c = lerp(c, lerp(c * 0.62, G.rgb * lerp(float3(0.42, 0.56, 0.46), float3(0.50, 0.50, 0.50), 1 - HERBE), 0.55), fo * (1 - r * 0.6));
Rgh = lerp(float3(0.90, 0, 0), float3(0.62, 0, 0), w.z * (1 - r) * (1 - tache * 0.8)) * (1 - fl * (1 - r) * 0.88);
Mist = 0;
@NEIGE_CODE@
@TERRES@
@EAU@
float deep = saturate((-P.z - 215.0) / 380.0);
[branch] if (deep > 0) { float3 MistCol = 0; @VIDE@ c *= 1 - deep; Mist = lerp(Mist, MistCol * deep, deep); }
return c * 0.68;
"""

NEIGE = """
// Neige tassee, congeres le long des murs, glace nue par plaques. Toujours vraie ici, la condition n'est pas ecrite : le compilateur des cartes sans SM6 refuse [branch] devant une constante
{
  float nb = @B520+3@ * 0.62 + @B120+31@ * 0.38;
  float ne = smoothstep(0.47, 0.60, nb + S.b * 0.34 - wk * 0.10 - base * 0.03 + (0.5 - K.a) * 0.16) * smoothstep(0.55, 0.80, VN.z) * NEIGE;
  float3 nei = float3(0.300, 0.345, 0.430) * (0.80 + 0.34 * BR(P.xy / 38.0, 38.0).r) * lerp(0.72, 1.0, S.a);
  c = lerp(c, nei, ne * 0.90);
  [branch] if (ne > 0) { n = lerp(n, float2(nz.v(P.xy / 21.0) - nz.v(P.xy / 21.0 + 0.7), nz.v(P.yx / 23.0) - nz.v(P.yx / 23.0 + 0.7)) * 0.35, ne); }
  float gl = smoothstep(0.60, 0.66, @B640+88@) * (1 - ne) * (1 - r) * (1 - base * 0.6) * NEIGE, fe = BR(P.xy / 90.0, 90.0).r;
  c = lerp(c, float3(0.040, 0.085, 0.130) + 0.05 * smoothstep(0.47, 0.50, fe) * smoothstep(0.55, 0.50, fe), gl * 0.75);
  Nrm = normalize(lerp(Nrm, VN + float3(n, 0), saturate(ne + gl * 0.8)));
  Rgh.x = lerp(lerp(Rgh.x, 0.78, ne), 0.16, gl * 0.85);
}
"""

EAU = """
// Riviere : eau peu profonde, courant lent, ecume sur la berge
float prof = EAUZ - P.z;
[branch] if (prof > -7.0 && Zo.b > 0.02)
{
  float2 cour = float2(0.80, 0.60);
  float2 u = P.xy + float2(BR(P.xy / 190.0 + T * 0.05, 190.0).r, BR(P.yx / 170.0 - T * 0.04, 170.0).r) * 60.0;
  float4 a = BR(u / 74.0 - cour * T * 0.30, 74.0), b = BR(u / 31.0 - cour * T * 0.42 + 9.0, 31.0);
  float2 on = (a.ba - 0.5) * 0.85 + (b.ba - 0.5) * 0.4;
  float bord = prof + (BR(P.xy / 46.0 + T * 0.10, 46.0).r - 0.5) * 9.0, mo = smoothstep(-1.0, 2.5, bord);
  float fond = 1 - exp(-max(prof, 0) / 19.0);
  float ca = pow(saturate(1 - abs(BR(u / 58.0 + T * 0.13, 58.0).r - BR(u / 58.0 - T * 0.11 + 5.0, 58.0).r) * 5.0), 5);      // reflets qui dansent sur le lit
  float3 lit = c * float3(0.42, 0.60, 0.62) + ca * float3(0.018, 0.040, 0.040) * (1 - fond * 0.5);
  float3 ea = lerp(lit, float3(0.0095, 0.0450, 0.0560) + float3(0.006, 0.026, 0.028) * smoothstep(0.42, 0.66, a.r), fond * 0.80);
  float ec = smoothstep(7.0, 2.0, bord) * smoothstep(-1.5, 1.5, bord) * smoothstep(0.38, 0.62, BR(P.xy / 27.0 - cour * T * 0.35, 27.0).r);
  ec = max(ec, smoothstep(0.715, 0.76, b.r * 0.55 + a.r * 0.45 + 0.05) * 0.35);
  ea = lerp(ea, float3(0.150, 0.205, 0.215), ec * 0.60);
  c = lerp(c * lerp(1.0, 0.55, smoothstep(-7.0, 0.0, prof)), ea, mo);                        // berge mouillee, plus sombre
  Nrm = normalize(lerp(Nrm, float3(on * (1 - ec), 1), mo));
  Rgh.x = lerp(lerp(Rgh.x, 0.34, smoothstep(-7.0, 0.0, prof)), lerp(0.09, 0.55, ec), mo);
}
"""

# Terres particulieres de l'Ile, posees par-dessus le sol commun
TERRES = """
[branch] if (Bi.g > 0.02)                                                                    // sable de Sahr-Vey : rides du vent, plaques de verre fondu
{
  float2 v = P.xy + float2(BR(P.xy / 340.0, 340.0).r, BR(P.yx / 310.0, 310.0).r) * 260.0;
  float ri = abs(frac(dot(v, float2(0.82, 0.57)) / 46.0 + BR(P.xy / 120.0, 120.0).r * 1.4) - 0.5) * 2.0, du = @B1300+9@;
  float q = Bi.g * smoothstep(0.30, 0.62, 1.0 - wk * 0.55 + (0.5 - K.a) * 0.25 + (du - 0.5) * 0.9) * (1 - r * 0.45) * (1 - base * 0.35);
  float3 sa = lerp(float3(0.150, 0.092, 0.052), float3(0.235, 0.160, 0.092), smoothstep(0.30, 0.66, du)) * (0.82 + 0.30 * ri) * (0.80 + 0.40 * BR(P.xy / 21.0, 21.0).r) * lerp(0.62, 1.0, S.a);
  c = lerp(c, sa, q * 0.92);
  Nrm = normalize(lerp(Nrm, VN + float3(float2(0.82, 0.57) * (ri - 0.5) * 0.34, 0), q));
  float ve = smoothstep(VERRE, @B480+51@) * Bi.g * (1 - r), ecl = nz.v(P.xy / 34.0);
  c = lerp(c, float3(0.030, 0.058, 0.056) + 0.05 * smoothstep(0.50, 0.53, ecl) * smoothstep(0.58, 0.54, ecl), ve * 0.8);
  Rgh.x = lerp(lerp(Rgh.x, 0.92, q), 0.14, ve * 0.9);
}
[branch] if (Bi.b > 0.02)                                                                    // l'Envers : terre violette, craquelee, d'ou monte une lueur
{
  float2 v = P.xy + (float2(BR(P.xy / 230.0, 230.0).r, BR(P.yx / 210.0 + 4.0, 210.0).r) - 0.5) * 230.0;
  float fi = abs(BR(v / 300.0 + 23.0, 300.0).r - 0.5), fe = smoothstep(0.022, 0.004, fi) * smoothstep(0.35, 0.80, Bi.b) * (1 - r);
  c = lerp(c, dot(c, float3(0.34, 0.50, 0.16)) * float3(1.02, 0.74, 1.24) * lerp(0.62, 0.92, @B420+0@), Bi.b * 0.85);
  c = lerp(c, float3(0.010, 0.006, 0.014), smoothstep(0.050, 0.018, fi) * smoothstep(0.35, 0.80, Bi.b) * (1 - r) * 0.8);
  Mist += float3(0.42, 0.07, 0.50) * fe * (0.55 + 0.45 * sin(T * 0.7 + P.x / 260.0 + P.y / 330.0)) * 0.55;
}
[branch] if (Bi.a > 0.02)                                                                    // marais de Selmorne : croutes de sel, vase, eau morte
{
  float2 v = P.xy + (float2(BR(P.xy / 90.0, 90.0).r, BR(P.yx / 80.0, 80.0).r) - 0.5) * 60.0, k = floor(v / 95.0), e = frac(v / 95.0);
  float2 m1 = 9.0; float fs = @B540+14@;
  for (int i = -1; i <= 1; i++) for (int j = -1; j <= 1; j++) { float2 o = float2(i, j) + float2(nz.h(k + float2(i, j)), nz.h(k + float2(i, j) + 31.0)); float di = length(o - e); m1 = di < m1.x ? float2(di, m1.x) : float2(m1.x, min(m1.y, di)); }
  float jo = smoothstep(0.02, 0.10, m1.y - m1.x), se = smoothstep(0.47, 0.60, fs + 0.05 * jo) * Bi.a * (1 - r) * (1 - wk * 0.45);
  c = lerp(c, c * float3(0.62, 0.66, 0.60), Bi.a * 0.55);
  c = lerp(c, float3(0.215, 0.225, 0.215) * lerp(0.55, 1.0, jo) * (0.80 + 0.36 * BR(P.xy / 30.0, 30.0).r) * lerp(0.70, 1.0, S.a), se * 0.80);
  float mo = smoothstep(0.42, 0.37, fs) * Bi.a * (1 - r);
  c = lerp(c, float3(0.016, 0.026, 0.024), mo * 0.72);
  Nrm = normalize(lerp(Nrm, VN, mo * 0.9));
  Rgh.x = lerp(lerp(Rgh.x, 0.70, se), 0.13, mo);
}
"""

# Terres propres au mode survie. Bj : r cendres, g lande, b grotte, a sous-bois (en surface) ou profondeur dans la roche (sous terre)
TERRES2 = """
// Ce monde a ses couleurs : herbe olive et vive dans les prairies, terre et pierre brunes, pour que chaque region se reconnaisse
{
  float lu = dot(c, float3(0.34, 0.50, 0.16)), he = saturate(w.x * 1.15) * HERBE * (1 - r);
  c = lerp(c, lu * lerp(float3(0.80, 1.24, 0.50), float3(1.28, 1.22, 0.44), big) * 1.22, he * 0.70);
  c *= lerp(1, float3(1.16, 1.00, 0.80), saturate(w.y + w.z + w.w * 0.5) * (1 - Bi.r) * (1 - Bj.b) * (1 - Bi.g * 0.9));
  c = lerp(c, c * float3(1.10, 1.12, 1.02), Bi.g * (1 - r));
}
[branch] if (Bj.r > 0.02)                                                                    // cendres : scories, suie, craquelures ou couve la braise
{
  float2 v = P.xy + (float2(BR(P.xy / 230.0, 230.0).r, BR(P.yx / 210.0 + 4.0, 210.0).r) - 0.5) * 240.0;
  float fi = abs(BR(v / 280.0 + 41.0, 280.0).r - 0.5), zo = smoothstep(0.50, 0.60, BR(P.xy / 1100.0 + 27.0, 1100.0).r), q = Bj.r * (1 - r * 0.35);
  float3 ce = lerp(float3(0.036, 0.031, 0.032), float3(0.098, 0.086, 0.080), smoothstep(0.32, 0.66, BR(P.xy / 340.0 + 5.0, 340.0).r)) * (0.66 + 0.66 * BR(P.xy / 24.0, 24.0).r) * lerp(0.62, 1.0, S.a);
  c = lerp(c, lerp(dot(c, float3(0.34, 0.50, 0.16)) * float3(0.92, 0.82, 0.78), ce, 0.62), q * 0.90);
  c = lerp(c, float3(0.009, 0.007, 0.007), smoothstep(0.046, 0.016, fi) * zo * smoothstep(0.35, 0.80, Bj.r) * (1 - r) * 0.85);
  Mist += float3(0.95, 0.19, 0.025) * smoothstep(0.017, 0.003, fi) * zo * smoothstep(0.35, 0.80, Bj.r) * (1 - r) * (0.60 + 0.40 * sin(T * 0.8 + P.x / 240.0 + P.y / 310.0)) * 0.55;
  Rgh.x = lerp(Rgh.x, 0.94, q * 0.8);
}
[branch] if (Bj.g > 0.02)                                                                    // lande : herbe rousse, bruyere par plaques
{
  float br = smoothstep(0.54, 0.66, BR(P.xy / 420.0 + 61.0, 420.0).r) * (1 - wk) * (1 - r), l0 = dot(c, float3(0.34, 0.50, 0.16));
  c = lerp(c, l0 * float3(1.62, 0.98, 0.52), Bj.g * 0.58 * (1 - r * 0.7));
  c = lerp(c, float3(0.088, 0.044, 0.082) * (0.55 + 0.9 * BR(P.xy / 19.0, 19.0).r) * lerp(0.7, 1.0, S.a), br * Bj.g * 0.62);
}
[branch] if (Bj.b > 0.5)                                                                     // grottes : pierre froide et mouillee ; la roche pleine se perd dans le noir
{
  float hu = smoothstep(0.52, 0.66, BR(P.xy / 380.0 + 19.0, 380.0).r) * (1 - r);
  c = lerp(c, dot(c, float3(0.34, 0.50, 0.16)) * float3(0.90, 0.98, 1.10), 0.62) * lerp(1.0, 0.72, hu);
  Rgh.x = lerp(Rgh.x, 0.30, hu * 0.8);
  c *= 1 - 0.985 * smoothstep(0.10, 0.85, Bj.a);
}
else { c *= 1 - 0.16 * Bj.a * (1 - r); }
"""

# --------------------------------------------------------------------------- Le sol du Bois-sans-Aube (3 contre 3)
BOIS = OUTILS + """
float big = smoothstep(0.30, 0.70, @B980+60@);
float wd = S.r, wk = S.g, wf = S.b;
// Le dallage tombe en ruine par nappes, davantage loin des bases et au bord des voies
float loin = smoothstep(5600, 3800, abs(P.x));
float base = smoothstep(4540.0, 4600.0, abs(P.x)) * smoothstep(120.0, 160.0, P.z);          // les bases gardent les grandes dalles calmes
float socle = smoothstep(1100.0, 1040.0, length(float2(abs(P.x) - 4560.0, P.y))) * smoothstep(130.0, 160.0, P.z);      // avancee de la base devant le Nexus
base = max(base, socle);
float ant = smoothstep(1010.0, 640.0, length(P.xy - float2(0, -3400.0)) + (@B210+0@ - 0.5) * 260.0);      // grotte de l araignee
float jg = max(smoothstep(26.0, 96.0, P.z + (@B150+0@ - 0.5) * 34.0) * smoothstep(4640.0, 4560.0, abs(P.x)) * (1 - socle), ant);      // jungle et grotte : sol de donjon, gris et sombre
float fa = @B1250+0@ + (1 - wk) * 0.14 + loin * 0.05 - 0.11, fb = @B920+33@ + (1 - wk) * 0.15, fq = @B760+41@;
// La boue remonte des joints puis recouvre des pans entiers ; clairieres d herbe dans la jungle
float boue = smoothstep(0.62, 0.74, @B760+19@) * loin;
wd = max(wd - wk * 0.35 * (1 - base * 0.6), 0) + wk * boue * 1.05;
float pre = smoothstep(0.47, 0.58, @B860+77@) * (1 - wk);
pre *= 1 - jg * 0.75;
wd *= 1 - pre * 0.80;
wf *= 1 - pre * 0.35;
float wg = saturate(1.05 - max(max(wd, wk), wf) * 1.15 + (big - 0.42) * 0.35) * (1 - jg * 0.62) * (1 - smoothstep(1500.0, 1050.0, length(P.xy - float2(0, -3400.0))) * 0.85);
float4 w = float4(wg, wd, wk * 1.15, wf), wh = smoothstep(0.0, 0.12, w), hi = w + float4(0.4154, 0.434, 0.62, 0.434) * wh;
float lo = max(max(w.x, w.y), max(w.z, w.w)) - 0.07;
// Ce qui peut se voir ici : le reste n'est pas lu
bool pente = VN.z < 0.97, plat = VN.z > 0.51, lP = plat && w.z > 0 && hi.z > lo, lF = plat && w.w > 0 && hi.w > lo, lG = plat && w.x > 0 && hi.x > lo, lD = plat && ((w.y > 0 && hi.y > lo) || (fq > 0.613 && (wk + wd) * 1.4 > 0.4));
bool lK = (lP && base > 0.002) || ((lP || lD) && jg < 0.998 && ((base < 0.998 && abs(fa - 0.53) < 0.021) || (base > 0.002 && abs(fb - 0.5835) < 0.024)));
""" + PIERRE.replace("@RUINE_CALC@", """float ru = max(smoothstep(0.52, 0.54, fa + (K.a - 0.5) * 0.02) * (1 - base), jg);
ru = max(ru, smoothstep(0.575, 0.592, fb + (K.a - 0.5) * 0.03) * base);""") + """
// Clarte : le sol reste derriere les personnages. Les dalles gardent leur dessin, mais tout se tient autour d'une seule teinte
float3 moy = lerp(lerp(float3(0.0500, 0.0545, 0.0715), float3(0.0460, 0.0500, 0.0650), base), lerp(float3(0.0440, 0.0475, 0.0620), float3(0.0315, 0.0340, 0.0440), jg), ru);      // les voies, plus claires et bleutees, se detachent de la jungle
float grain = BR(P.xy / 17.0, 17.0).r;
K.rgb = max(lerp(moy, K.rgb, lerp(0.40, 0.50, jg)), 0);
K.rgb += float3(0.014, 0.012, 0.010) * smoothstep(0.065, 0.015, dot(K.rgb, float3(0.30, 0.55, 0.15))) * (0.35 + 1.30 * grain) * (1 - jg * 0.9);      // terre seche dans les joints : jamais un trait noir et net
w = w + float4(G.a * 0.55 + 0.12, D.a * 0.7, K.a, F.a * 0.7) * 0.62 * wh;
w = max(w - (max(max(w.x, w.y), max(w.z, w.w)) - 0.07), 0);                                  // melange franc, borde comme au pinceau
w /= dot(w, 1);
float3 camp = lerp(float3(0.96, 1.00, 0.99), float3(1.07, 0.95, 0.98), smoothstep(-5200, 5200, P.x));
[branch] if (w.y > 0)
{
  D.rgb = lerp(moy, D.rgb, 0.30);
  D.rgb = lerp(D.rgb, dot(D.rgb, float3(0.34, 0.50, 0.16)) * float3(1.12, 0.98, 0.88), 0.62 * (1 - jg));      // chemins : terre seche, sans mousse
  D.rgb *= lerp(1, 0.78 + 0.44 * grain, 1 - jg);
  float2 pk = floor(P.xy / 13.0);                                                            // petits cailloux pris dans la terre
  float ph = nz.h(pk);
  [branch] if (ph > 0.92)
  {
    float2 pf = frac(P.xy / 13.0) - 0.5 - (float2(nz.h(pk + 17.0), nz.h(pk + 41.0)) - 0.5) * 0.55;
    D.rgb = lerp(D.rgb, float3(0.120, 0.108, 0.116) * (0.65 + ph * 0.5 + pf.y * 1.6), 0.6 * smoothstep(0.24, 0.17, length(pf * float2(1.0, 1.35))) * (1 - jg));
  }
}
G.rgb = lerp(dot(G.rgb, float3(0.32, 0.52, 0.16)) * float3(0.92, 1.03, 1.02), G.rgb, 0.45);      // herbe rase, presque grise : le vert vif reste aux soins
float3 g = G.rgb * lerp(float3(0.78, 0.92, 1.04), float3(1.10, 1.05, 0.90), big);
float3 c = g * w.x + D.rgb * lerp(0.92, 1.14, big) * w.y + K.rgb * lerp(1.02, 1.20, big) * lerp(float3(0.96, 0.99, 1.04), float3(1.04, 1.00, 0.96), smoothstep(0.35, 0.65, @B1700+5@)) * w.z + F.rgb * w.w;
""" + RELIEF + """
// Salissures larges : trainees de terre, suie, pierre delavee ; elles ignorent le motif des dalles
float tache = 0;
[branch] if (w.z > 0)
{
  float ta = @B460+11@, tb = BR(P.xy / 130.0 + 71.0, 130.0).r;
  tache = smoothstep(0.47, 0.64, ta * 0.72 + tb * 0.28) * (1 - jg);
  c *= lerp(1, float3(0.70, 0.66, 0.63), tache * 0.46 * w.z);
  c *= lerp(1, float3(1.20, 1.17, 1.13), smoothstep(0.44, 0.32, ta * 0.6 + tb * 0.4) * w.z * (1 - jg) * 0.40);
}
// Flaques dans les creux
float eau = smoothstep(0.655, 0.673, fq + (0.42 - lerp(D.a, K.a, saturate(w.z * 1.5))) * 0.10) * smoothstep(0.62, 0.46, lerp(D.a * 0.75, K.a, saturate(w.z * 1.5))) * saturate((wk + wd) * 1.4 - 0.4) * 0.40;
n *= 1 - eau;
c = lerp(c, c * float3(0.34, 0.40, 0.48), eau * 0.85);
// Bases : une bande de pierre plus sombre, a moitie effacee, relie les tours, les inhibiteurs et le Nexus
[branch] if (abs(P.x) > 4560.0 && P.z > 158.0 && P.z < 202.0)
{
  float2 q = float2(6780.0 - abs(P.x), P.y), s1 = float2(1330.0, 0), s2 = float2(1220.0, 1130.0), s3 = float2(1300.0, 2020.0), s4 = float2(2220.0, 0), qa = float2(q.x, abs(q.y));
  float rc = length(q), di = min(min(length(qa - s1), min(length(qa - s2), length(qa - s3))) - 410.0, length(qa - s4) - 636.0), da = min(abs(rc - 1330.0), min(abs(rc - 1663.0), abs(rc - 2402.0)));
  float db = abs((di < 34.0 ? abs(di) : da) + (BR(P.xy / 75.0 + 3.0, 75.0).r - 0.5) * 13.0);      // incrustation usee : le trace tremble
  float reste = smoothstep(0.44, 0.50, @B290+27@ + (BR(P.xy / 130.0 + 71.0, 130.0).r - 0.5) * 0.25);      // et manque par endroits
  float bz = smoothstep(4560.0, 4600.0, abs(P.x)) * smoothstep(158.0, 166.0, P.z) * smoothstep(202.0, 194.0, P.z) * step(1160.0, rc) * smoothstep(0.93, 0.98, VN.z) * saturate(w.z * 2 - 0.6);
  float pan = smoothstep(27.0, 25.0, db) * bz * lerp(0.30, 0.90, reste) * (1 - tache * 0.45);
  float met = smoothstep(24.0, 25.5, db) * smoothstep(34.0, 32.5, db) * bz * reste * (1 - tache * 0.75);
  c = lerp(c, c * float3(0.62, 0.62, 0.68), pan * 0.55);
  c *= 1 - smoothstep(42.0, 34.0, db) * bz * (1 - met) * (1 - pan) * 0.12;
}
c = lerp(c, R.rgb, r);
Nrm = normalize(lerp(VN + float3(n, 0), VN + float3(Nr.x * 0.7, -Nr.x * 0.4, -Nr.y) * 0.8, r));
c *= lerp(0.50, 1.0, S.a);
[branch] if (jg > 0)
{
  c = lerp(c, dot(c, float3(0.32, 0.52, 0.16)) * float3(0.93, 0.97, 1.06), jg * lerp(0.74, 0.86, ant));      // presque plus de couleur
  c = lerp(c, c * 0.62 + float3(0.0130, 0.0132, 0.0142) * (0.7 + 0.6 * @B95+0@), jg) * lerp(1.0, 0.78, ant);      // la terre reste lisible, jamais noire
}
c *= lerp(camp, 1.0, jg * 0.7);
Mist = 0;
float deep = saturate((-P.z - 185.0) / 380.0);
[branch] if (deep > 0) { float3 MistCol = 0; @VIDE@ c *= 1 - deep; Mist = MistCol * deep * deep; }
Rgh = lerp(float3(0.90, 0, 0), float3(0.62, 0, 0), w.z * (1 - r) * (1 - tache * 0.8)) * (1 - eau * (1 - r) * 0.88);
return c * 0.68;
"""

# Couleur de la brume du vide : la formule de art_import.vide, a l'identique
VIDE = """
struct NV {
  float h(float2 p) { return frac(sin(dot(p, float2(127.1, 311.7))) * 43758.5453); }
  float v(float2 p) { float2 i = floor(p), f = frac(p); f = f * f * (3 - 2 * f); return lerp(lerp(h(i), h(i + float2(1, 0)), f.x), lerp(h(i + float2(0, 1)), h(i + float2(1, 1)), f.x), f.y); }
  float b(float2 p) { return v(p) * 0.5 + v(p * 2.1 + 7) * 0.27 + v(p * 4.3 + 3) * 0.15 + v(p * 8.9 + 1) * 0.08; }
} nv;
float2 uv0 = P.xy / 2100.0;
float nn = nv.b(uv0 + T * float2(0.020, 0.008) + nv.b(uv0 * 1.7 - T * 0.014) * 1.3), sv = smoothstep(-6000, 6000, P.x);
MistCol = lerp(lerp(float3(0.0035, 0.0085, 0.0130), float3(0.0080, 0.0050, 0.0135), sv), lerp(float3(0.018, 0.070, 0.082), float3(0.056, 0.028, 0.088), sv), smoothstep(0.34, 0.80, nn));
"""

MATIERES = (("G", "Herbe"), ("D", "Terre"), ("K", "Dalles"), ("V", "Voie"), ("Q", "VoieB"), ("F", "Sousbois"), ("R", "Roche"))


def image(m, asset):
    """Une image donnee entiere a la matiere, qui decide elle-meme ou la lire."""
    e = m.node("TextureObject")
    e.set_editor_property("texture", asset)
    e.set_editor_property("sampler_type", W.MEL_sampler(asset))
    return e


def entrees(m, nom, uv0=None):
    """Les images communes a tous les sols ; nom : carte dont les grands motifs sont peints, None : aucune."""
    from art_import import load, tex_node
    A = lambda n: load(ROOT + "/Art/T_" + n)
    inp = {"Br": (image(m, A("Bruit")), "")}
    for k, n in MATIERES:
        inp["t" + k], inp["n" + k] = (image(m, A(n + "_C")), ""), (image(m, A(n + "_N")), "")
    if nom is not None:
        for i in range(len(CHAMPS[nom])):
            inp["Ch%d" % i] = (tex_node(m, A("Champs%s%d" % (nom or "Bois", i)), None, uv0), "RGB")
    return inp


def assemble(nom, q=None, terres="", bruit=BRUIT, eau=None, **mots):
    """Le texte de la matiere d'une carte. q : son style (cartes.STYLE) ; None : le Bois-sans-Aube. eau : hauteur de la riviere. mots : HERBE, NEIGE, SABLE, CHEMIN, GRIS, AXE, VERRE."""
    t = BOIS if q is None else CODE
    if q is not None:
        mots = {**dict(HERBE=q["herbe"], NEIGE=q["neige"], SABLE=0, CHEMIN=q["chemin"], GRIS=q["gris"], AXE=q["axe"], VERRE="0.655, 0.675"), **mots}
        t = t.replace("@NEIGE_CODE@", NEIGE if mots["NEIGE"] else "").replace("@TERRES@", terres).replace("@EAU@", EAU.replace("EAUZ", "(%.1f)" % eau) if eau else "")
        for k in ("voie", "base", "ruine", "sauvage"):
            t = t.replace("@%s@" % k.upper(), q[k])
        for k, v in mots.items():
            t = re.sub(r"\b%s\b" % k, v if isinstance(v, str) else "%.3f" % v, t)
    return bruit + pose(t.replace("@VIDE@", VIDE), nom)


def sorties(m, x, spec=.34):
    m.out(x, "Mist", MP.MP_EMISSIVE_COLOR)
    m.out(x, "", MP.MP_BASE_COLOR)
    m.out(x, "Nrm", MP.MP_NORMAL)
    k = m.node("ComponentMask", r=True, g=False, b=False, a=False)
    MEL.connect_material_expressions(x, "Rgh", k, "")
    m.out(k, "", MP.MP_ROUGHNESS)
    m.out(m.node("Constant", r=spec), "", MP.MP_SPECULAR)
    m.m.set_editor_property("tangent_space_normal", False)


# --------------------------------------------------------------------------- Etapes
def cadre(nom):
    """x0, y0, largeur, hauteur de ce que couvrent les images d'une carte."""
    if nom == "":
        L = W.L
        return L.MIN_X - 1200, L.MIN_Y - 800, L.MAX_X - L.MIN_X + 2400, L.MAX_Y - L.MIN_Y + 1600
    with open(os.path.join(ART, "_hauteur_%s.bin" % nom), "rb") as h:
        nx, ny, x0, y0, st = struct.unpack("<II3f", h.read(20))
    return x0, y0, (nx - 1) * st, (ny - 1) * st


def importe(noms, srgb=False, repete=False, brut=False):
    C, T = unreal.TextureCompressionSettings, unreal.TextureAddress
    tasks = []
    for n in noms:
        t = unreal.AssetImportTask()
        t.filename, t.destination_path = os.path.join(ART, n + ".png"), ROOT + "/Art"
        t.automated = t.replace_existing = t.save = True
        tasks.append(t)
    TOOLS.import_asset_tasks(tasks)
    for n in noms:
        a = EAL.load_asset(ROOT + "/Art/" + n)
        a.set_editor_property("srgb", srgb)
        a.set_editor_property("compression_settings", C.TC_VECTOR_DISPLACEMENTMAP if brut else C.TC_BC7)
        for ax in ("address_x", "address_y"):
            a.set_editor_property(ax, T.TA_WRAP if repete else T.TA_CLAMP)
        EAL.save_loaded_asset(a)
        log("image", n)


def step_champs():
    """Peint les grands motifs avec l'ancienne formule, sur la carte graphique, puis les range comme images."""
    monde = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    R = unreal.RenderingLibrary
    for nom in CHAMPS:
        x0, y0, lx, ly = cadre(nom)
        for i, t in enumerate(CHAMPS[nom]):
            n = "T_Champs%s%d" % (nom or "Bois", i)
            m = Mat("M_TmpChamps", shading_model=unreal.MaterialShadingModel.MSM_UNLIT)
            x = m.custom(BRUIT + "float2 P = float2(%.1f, %.1f) + UV * float2(%.1f, %.1f); return float3(%s);" % (x0, y0, lx, ly, ", ".join("nz.b(P / %.1f + %.1f)" % f for f in t)), {"UV": (m.node("TextureCoordinate"), "")}, 3)
            m.out(x, "", MP.MP_EMISSIVE_COLOR)
            MEL.recompile_material(m.m)
            rt = R.create_render_target2d(monde, COTE, COTE, unreal.TextureRenderTargetFormat.RTF_RGBA8, unreal.LinearColor(0, 0, 0, 1), False)
            rt.set_editor_property("target_gamma", 1.0)                                         # des nombres, pas des couleurs
            R.draw_material_to_render_target(monde, rt, m.m)
            R.export_render_target(monde, rt, ART, n + ".png")
            R.release_render_target2d(rt)
            log("motifs", n)
    EAL.delete_asset(ROOT + "/Materials/M_TmpChamps")
    importe(["T_Champs%s%d" % (nom or "Bois", i) for nom in CHAMPS for i in range(len(CHAMPS[nom]))])


def step_bruit():
    importe(["T_Bruit"], repete=True, brut=True)


def step_matieres():
    """Refait les sept sols d'un coup, et dit ce qu'ils coutent."""
    import art_import
    import atelier
    import cartes
    art_import.step_sol()
    cartes.step_sol()
    atelier.step_sol()
    atelier.step_terres()
    for n in ("M_Ground", "M_SolVal", "M_SolPont", "M_SolCratere", "M_SolIle", "M_SolMod", "M_Terres"):
        s = MEL.get_statistics(EAL.load_asset(ROOT + "/Materials/" + n))
        log(n, ":", s.get_editor_property("num_pixel_shader_instructions"), "instructions,", s.get_editor_property("num_pixel_texture_samples"), "lectures")


def run():
    for e in os.environ.get("MOBA_STEPS", "bruit,champs,matieres").split(","):
        try:
            {"champs": step_champs, "bruit": step_bruit, "matieres": step_matieres}[e]()
        except Exception:
            log("ERREUR", e, traceback.format_exc())
    log("fini")
