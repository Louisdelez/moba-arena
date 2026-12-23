"""Le Pont de Givrenuit : une seule voie, un pont de pierre au-dessus du vide. Camp bleu en bas a gauche, rouge en haut a droite.

Contour, tours, soins et buissons releves sur la vraie carte a une voie, puis rendus exactement symetriques : le camp rouge est le reflet du bleu
de part et d'autre du milieu du pont, si bien que les buissons sont tous du cote nord et les soins du cote sud, comme sur la vraie carte.
"""
import math

from .commun import *


class Pont(Plan):
    NOM, TITRE = "Pont", "Le Pont de Givrenuit"
    MIN_X = MIN_Y = -7200.0
    MAX_X = MAX_Y = 7200.0
    MARGE = 1800.0
    AXE = (.7071, -.7071)
    LANE_Z = BASE_Z = 0.0
    SPAWN_Z = 104.0


def reflet(p):
    """Passe d'un camp a l'autre : reflet par rapport au milieu du pont."""
    return (p[1], p[0])


P = Pont()
R = releve("pont")
FX, FY = -5640.0, 5310.0
_C = [tuple(p) for p in R["contour"]]
_i = next(i for i in range(len(_C)) if _C[i][0] < _C[i][1] and _C[i - 1][0] >= _C[i - 1][1])
_B = [p for p in _C[_i:] + _C[:_i] if p[0] < p[1] - 60]      # moitie bleue, d'un bord du pont a l'autre
_B = pointe(_B + [(60000, -60000)], (FX, FY), 900, 760)
_B = [p for p in _B if p[0] < 50000]
_k = max(range(len(_B)), key=lambda i: math.hypot(_B[i][0] - _B[i - 1][0], _B[i][1] - _B[i - 1][1]) if max(abs(_B[i][0] - _B[i][1]), abs(_B[i - 1][0] - _B[i - 1][1])) < 3000 else 0)
_B = _B[_k:] + _B[:_k]
P.OUTER = adoucit(_B + [reflet(p) for p in reversed(_B)])
P.SPAWNS = [(FX, FY, 430.0, 4), (FY, FX, 430.0, 4)]
P.FOUNTAIN, P.CAP_SPAWN = (FX, FY), -45.0
P.LANES = [[(-4100, 3800), (-3050, 2770), (-1900, 1630), (-900, 620), (-140, -140), (620, -900), (1630, -1900), (2770, -3050), (3800, -4100)]]
BLEU = [("turret", 0, 1, -1617, 1385), ("turret", 0, 2, -2751, 2481), ("inhib", 0, 0, -3441, 3140), ("turret", -1, 4, -4523, 3757), ("turret", -1, 5, -4040, 4235), ("nexus", -1, 0, -4680, 4340)]
P.DAIS = {"nexus": (440.0, 560.0, 40.0), "turret": (240.0, 300.0, 0.0), "inhib": (240.0, 300.0, 0.0)}
P.STRUCTURES = []
for kind, voie, rang, x, y in BLEU:
    P.STRUCTURES += [("bleu", kind, voie, rang, x, y, -45.0), ("rouge", kind, voie, rang, y, x, 135.0)]
P.ROUTES = [[p for p in P.LANES[0] if all(math.hypot(p[0] - s[4], p[1] - s[5]) > 400 for s in P.STRUCTURES)]]
P.LEVEL_SEEDS = [((-140, -140), 0.0)]
P.BRUSHES = []
for x, y, a, b, an in ((-2397, 1197, 280, 112, 135), (-953, 17, 440, 150, 162)):
    P.BRUSHES += [(x, y, a, b, an), (y, x, a, b, 270 - an)]
# Coupes de glace : (x, y, part de vie, premiere, retour, forme)
P.SOINS = []
for x, y in ((-630, 1070), (-1770, 2340)):
    P.SOINS += [(x, y, .22, 90, 75, 1), (y, x, .22, 90, 75, 1)]
# Piliers a brasero, un tous les vingt metres sur les deux bords, comme sur la vraie carte
P.PILES = [(-2930, 1310), (-1507, -63), (-1640, 2704), (-211, 1317), (-3754, 2120), (-2450, 3444)]
P.PILES += [reflet(p) for p in P.PILES]
P.BOUTIQUE = (-72.0, 640.0, .60)     # angle depuis la sortie, distance, echelle ; l'angle s'inverse dans l'autre camp
P.VOIE_L = 900.0                     # le pont entier est dalle
P.STYLE = "pont"


def zone_base(np, X, Y):
    """Parvis larges aux deux bouts du pont."""
    t = np.clip((np.abs(X - Y) * .7071 - 4050) / 300, 0, 1)
    return t * t * (3 - 2 * t)


P.zone_base = zone_base
P.CIEL = dict(lune=2.7, ciel=2.9, teinte=(214, 228, 255), ambiance=(206, 218, 255), brume=(.014, .026, .046), vide=-1150)
