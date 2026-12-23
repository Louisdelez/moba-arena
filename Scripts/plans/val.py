"""Le Val d'Orsombre : 5 contre 5. Trois voies, deux jungles, une riviere en diagonale. Bases en bas a gauche (bleu) et en haut a droite (rouge).

Contours, buissons, tours, camps et fosses releves sur la vraie carte 5 contre 5 (grille de deplacement), puis rendus exactement symetriques par demi-tour.
"""
import math

from .commun import *


class Val(Plan):
    NOM, TITRE = "Val", "Le Val d'Orsombre"
    MIN_X = MIN_Y = -7800.0
    MAX_X = MAX_Y = 7800.0
    MARGE = 2200.0
    AXE = (.7071, -.7071)            # du camp bleu vers le camp rouge


P = Val()
R = releve("val")
FX, FY = -6960.0, 6960.0             # centre du disque d'apparition bleu
SR = 560.0


def _dans(p):
    return poly_sdf(P.OUTER, *p)


# Contour : la pointe de chaque base est arrondie autour du disque d'apparition
brut = [tuple(p) for p in R["contour"]]
OUT = []
for sg in (1, -1):
    cx, cy = FX * sg, FY * sg
    OUT.append((cx, cy))
loin = [p for p in brut if all(math.hypot(p[0] - a, p[1] - b) > 1000 for a, b in OUT)]
# Le contour tourne dans un sens : on remplace chaque pointe par un arc
P.OUTER = []
sens = sum(a[0] * b[1] - a[1] * b[0] for a, b in zip(brut, brut[1:] + brut[:1])) > 0
i0 = next(i for i in range(len(brut)) if brut[i] in loin and brut[i - 1] not in loin)
tour = brut[i0:] + brut[:i0]
trou = False
for p in tour + [tour[0]]:
    if p in loin:
        if trou:
            a, b = P.OUTER[-1], p
            c = min(OUT, key=lambda q: math.hypot(q[0] - a[0], q[1] - a[1]))
            t0, t1 = math.atan2(a[1] - c[1], a[0] - c[0]), math.atan2(b[1] - c[1], b[0] - c[0])
            dir_ = math.atan2(c[1], c[0])                    # l'arc passe par l'exterieur de la carte
            while t0 > dir_: t0 -= 2 * math.pi
            while t0 < dir_ - 2 * math.pi: t0 += 2 * math.pi
            while t1 > dir_ + 2 * math.pi: t1 -= 2 * math.pi
            while t1 < dir_: t1 += 2 * math.pi
            if t1 - t0 > 2 * math.pi:
                t0, t1 = t1, t0 + 2 * math.pi
            e0, e1 = math.acos(max(-1, min(1, 1))), 0
            n = 18
            for i in range(n + 1):
                t = t0 + (t1 - t0) * (.10 + .80 * i / n)
                P.OUTER.append((c[0] + 740 * math.cos(t), c[1] + 740 * math.sin(t)))
            trou = False
        if P.OUTER and p == P.OUTER[0]:
            break
        P.OUTER.append(p)
    else:
        trou = True
P.OUTER = adoucit(P.OUTER)
P.SPAWNS = [(FX, FY, SR, 6), (-FX, -FY, SR, 6)]
P.FOUNTAIN = (FX, FY)
P.CAP_SPAWN = -45.0
P.ISLANDS = []
for k, q in enumerate(R["iles"]):
    q = adoucit([tuple(p) for p in q])
    P.ISLANDS += [("i%d" % k, q), ("r%d" % k, [rot(p) for p in q])]
REMPARTS = ("i3", "i16")             # murailles qui ferment les bases (voir plus bas)
# Deux bornes de pierre dans chaque base, la ou la vraie carte a les siennes
P.BORNES = [(-4980, 3480), (-3430, 5060)]
for x, y in list(P.BORNES):
    P.ISLANDS += [("borne", cercle(x, y, 95, 14)), ("borne", cercle(-x, -y, 95, 14))]
P.BORNES += [rot(p) for p in P.BORNES]

# Voies : moitie bleue de chacune, l'autre moitie par demi-tour
_HAUT = [(-5480, 4760), (-5800, 4250), (-5880, 3520), (-6270, 2700), (-6270, 1500), (-6280, 200), (-6280, -1400), (-6270, -2700), (-6180, -3700), (-5950, -4480), (-5480, -5120)]
_BAS = [(-4760, 5380), (-4350, 5640), (-3560, 5700), (-2560, 6230), (-1400, 6220), (0, 6220), (1500, 6200), (2900, 6130), (3900, 5920), (4750, 5520), (5280, 4980)]
_MIL = [(-4940, 4900), (-3300, 3300), (-2500, 2500), (-1700, 1700), (-850, 850)]
P.LANES = [_HAUT + [rot(p) for p in reversed(_BAS[:-1])], _BAS + [rot(p) for p in reversed(_HAUT[:-1])], _MIL + [(0, 0)] + [rot(p) for p in reversed(_MIL)]]

# Batiments cote bleu : (type, voie, rang, x, y), places de la vraie carte. Voie 0 en haut, 1 en bas, 2 au milieu
BLEU = [
    ("turret", 0, 1, -6454, -3006), ("turret", 0, 2, -5923, 736), ("turret", 0, 3, -6266, 3148), ("inhib", 0, 0, -6264, 3864),
    ("turret", 2, 1, -1589, 1039), ("turret", 2, 2, -2387, 2623), ("turret", 2, 3, -3784, 3739), ("inhib", 2, 0, -4232, 4227),
    ("turret", 1, 1, 3069, 6406), ("turret", 1, 2, -516, 5952), ("turret", 1, 3, -3154, 6182), ("inhib", 1, 0, -3983, 6199),
    ("turret", -1, 4, -5687, 5165), ("turret", -1, 5, -5258, 5628), ("nexus", -1, 0, -5884, 5776),
]
P.DAIS = {"nexus": (440.0, 560.0, 54.0), "turret": (262.0, 334.0, 36.0), "inhib": (262.0, 334.0, 36.0)}
CAP_BASE = {4: -62.0, 5: -28.0}
for kind, voie, rang, x, y in BLEU:
    if kind == "turret" and rang < 4:
        x, y = P.glisse(x, y, -310)
    cap = CAP_BASE[rang] if rang > 3 else (P.cap_voie(voie, x, y) if kind == "turret" and rang < 3 else -45.0)
    if rang == 3:
        cap = {0: -90.0, 1: 0.0, 2: -45.0}[voie]
    P.STRUCTURES += [("bleu", kind, voie, rang, x, y, cap), ("rouge", kind, voie, rang, -x, -y, cap + 180)]
_T = [s[4:6] for s in P.STRUCTURES]
P.ROUTES = [[p for p in ln if all(math.hypot(p[0] - x, p[1] - y) > 470 for x, y in _T)] for ln in P.LANES]

# Escaliers : les trois sorties de chaque base descendent vers les voies
_E = [((-5700, 2520), (-6900, 2700), (-6300, 1500)), ((-2500, 5720), (-2600, 6900), (-1500, 6250)), ((-3680, 3080), (-3040, 3700), (-2600, 2600))]
P.STAIRS = []
for sg in (1, -1):
    for a, b, c in _E:
        P.STAIRS.append(P.escalier(*[(q[0] * sg, q[1] * sg) for q in (a, b)], P.BASE_Z, P.LANE_Z, (c[0] * sg, c[1] * sg)))
P.LEVEL_SEEDS = [((-5000, 5000), P.BASE_Z), ((5000, -5000), P.BASE_Z), ((0, 0), P.LANE_Z)]

P.RIVER = [adoucit([tuple(p) for p in q], 2) for q in R["riviere"]]
P.RIVER_Z, P.EAU_Z = -96.0, -62.0
# Fosses des deux grands monstres (creusees dans la berge)
P.FOSSES = [("silure", -2500, -3060, 590), ("vouivre", 2500, 3060, 590)]
P.BRUSHES = []
for x, y, a, b, an in R["herbes"]:
    P.BRUSHES += [(x, y, a, b, an), (-x, -y, a, b, an)]
# Camps : (type, x, y, compagnons, premiere apparition, reapparition, bonus), positions de la vraie carte, chacun dans son creux
_C = [("gardeau", -3614, -466, 0, 90, 300, "tide"), ("brumeloup", -3655, 992, 2, 90, 135, "none"), ("crapaud", -5345, -992, 0, 102, 135, "none"),
      ("rapace", -612, 1978, 4, 90, 135, "none"), ("roncier", 380, 3400, 0, 90, 300, "ember"), ("meulier", 1080, 4700, 1, 102, 135, "none")]
P.CAMPS = []
for t, x, y, *r in _C:
    x, y = P.glisse(x, y, -190)
    P.CAMPS += [(t, x, y) + tuple(r), (t, -x, -y) + tuple(r)]
P.CAMPS += [("crabe", 3065, 2265, 0, 210, 150, "none"), ("crabe", -3065, -2265, 0, 210, 150, "none"), ("vouivre", 2500, 3060, 0, 300, 300, "none"), ("silure", -2500, -3060, 0, 1200, 360, "none")]
# Avant le Silure, la fosse du nord loge trois Vasards puis le Belier : (camp, heure de depart)
P.CAMPS += [("vasard", -2500, -3060, 2, 300, 0, "none"), ("belier", -2500, -3060, 0, 720, 0, "none")]
P.DEPARTS = {"vasard": 660, "belier": 1170}
P.STYLE = "val"
P.HAUT_ILOT = 168                                         # massifs de la jungle : assez hauts pour lire les chemins
P.CIEL = dict(ciel=3.3, lune=3.1)
