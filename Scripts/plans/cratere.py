"""Le Cratere de Verival : cinq tours a tenir autour d'une etoile tombee (Domination). Camp bleu a gauche, rouge a droite.

Pates de maisons, rues, tours, soins, dalles de vitesse et buissons releves sur la vraie carte de Domination, puis rendus exactement symetriques :
la moitie droite est le miroir de la gauche. Les deux camps vivent sur une terrasse en croissant au bord d'un gouffre.
"""
import math

from .commun import *


class Cratere(Plan):
    NOM, TITRE = "Cratere", "Le Cratère de Verival"
    MIN_X = MIN_Y = -7700.0
    MAX_X = MAX_Y = 7700.0
    MARGE = 1800.0
    AXE = (1.0, 0.0)
    LANE_Z, BASE_Z, SPAWN_Z = 0.0, 104.0, 156.0
    CHASMS = ("gouffre",)


def moitie(p):
    """Contour symetrique tire de sa moitie gauche."""
    k = len(p)
    i0 = next(i for i in range(k) if p[i][0] <= 0 < p[i - 1][0])
    G = []
    for i in range(k):
        q = p[(i0 + i) % k]
        if q[0] > 0:
            break
        G.append(tuple(q))
    G = [(0.0, G[0][1])] * (G[0][0] < -30) + G + [(0.0, G[-1][1])] * (G[-1][0] < -30)
    return G + [mir(q) for q in reversed(G) if q[0] < -30]


P = Cratere()
R = releve("cratere")
FX, FY = -6380.0, 2550.0
P.OUTER = adoucit(moitie([tuple(p) for p in R["contour"]]))
P.ISLANDS = []
for p in R["iles"]:
    p = [tuple(q) for q in p]
    cx, cy = sum(q[0] for q in p) / len(p), sum(q[1] for q in p) / len(p)
    if cx > 200:
        continue
    genre = "gouffre" if cx < -4800 and cy > 1200 else ("ville" if cy < -550 else "mine")
    if abs(cx) <= 200:
        P.ISLANDS.append((genre, adoucit(moitie(p))))
    else:
        P.ISLANDS += [(genre, adoucit(p)), (genre, adoucit([mir(q) for q in reversed(p)]))]
P.SPAWNS = [(FX, FY, 330.0, 2), (-FX, FY, 330.0, 2)]
P.FOUNTAIN, P.CAP_SPAWN = (FX, FY), 0.0
P.BOUTIQUE = (-150.0, 545.0, .60)

# Tours, dans le sens des aiguilles d'une montre depuis le bas a gauche : (rang, x, y, nom, camp, cap)
_T = [(-2597, 4184, "la Vieille Mine"), (-4420, -1082, "la Fonderie"), (0, -4281, "la Grande Roue"), (4420, -1082, "le Puits de Cristal"), (2597, 4184, "l’Ossuaire")]
P.POINTS = [(i, x, y, n, "", math.degrees(math.atan2(200 - y, -x))) for i, (x, y, n) in enumerate(_T)]
P.TERTRES = [(x, y, 370.0, 600.0, 40.0) for x, y, _ in _T] + [(0.0, 238.0, 360.0, 560.0, 34.0)]
# Une voie entre deux tours voisines ; elle s'arrete au pied, du cote d'ou l'on vient
_AB = [(-2860, 3970), (-3000, 3800), (-3750, 3000), (-4350, 1700), (-4550, 800), (-4440, -770)]
_BC = [(-4320, -1390), (-3750, -2350), (-2850, -3250), (-1650, -3950), (-320, -4310)]
P.LANES = [_AB, _BC, [mir(p) for p in reversed(_BC)], [mir(p) for p in reversed(_AB)], [(2300, 4330), (900, 4900), (-900, 4900), (-2300, 4330)]]
P.ROUTES = P.LANES
P.SOINS = [(-1992, -2630, .22, 60, 40, 1), (1992, -2630, .22, 60, 40, 1), (0, 3845, .22, 60, 40, 1), (-137, 238, .12, 180, 180, 2), (137, 238, .12, 180, 180, 2)]
P.VITESSES = [(-1918, -1080), (1918, -1080), (0, 4900)]
P.BRUSHES = [(0, -5195, 300, 88, 0)]
for x, y, a, b, an in ((-2590, -1840, 290, 88, 98), (-1226, -1628, 205, 85, 130), (-225, -1350, 235, 88, 134), (-1370, -275, 245, 85, 20), (-305, 1180, 245, 85, 158),
                       (-2595, 1640, 275, 85, 88), (-2628, 852, 170, 80, 52), (-890, 3230, 270, 85, 92), (-3345, 5330, 250, 85, 35), (-667, 5246, 290, 92, 6)):
    P.BRUSHES += [(x, y, a, b, an), (-x, y, a, b, 180 - an)]
# Rampes des deux sorties de chaque terrasse, comme les dalles inclinees de la vraie carte
P.STAIRS = []
for a, b, c in (((-5534, 401), (-5266, 1199), (-4700, 500)), ((-4905, 3110), (-4535, 3930), (-4000, 3200))):
    P.STAIRS += [P.escalier(a, b, P.BASE_Z, P.LANE_Z, c), P.escalier(mir(a), mir(b), P.BASE_Z, P.LANE_Z, mir(c))]
P.LEVEL_SEEDS = [((-6330, 1950), P.BASE_Z), ((6330, 1950), P.BASE_Z), ((0, 300), P.LANE_Z)]
P.VOIE_L = 420.0
P.HAUT_ILOT = 74                       # les maisons font la hauteur, pas la terre
P.STYLE = "cratere"


def sculpte(t, X, Y, F, c):
    """Cuvette au centre, carrieres du bas plus hautes que la ville du haut."""
    import numpy as np

    def pas(a, b, x):
        q = np.clip((x - a) / (b - a), 0, 1)
        return q * q * (3 - 2 * q)
    r = np.hypot(X, Y - 100)
    h = -78 * np.exp(-(r / 1500) ** 2) + 74 * pas(1500, 3500, Y) * pas(4000, 3000, np.abs(X)) - 40 * pas(-1900, -3700, Y)
    return F + h * (1 - c["base"])


P.sculpte = sculpte
P.CIEL = dict(ciel=2.9, lune=3.0, teinte=(255, 226, 206), ambiance=(222, 206, 232), brume=(.034, .022, .036), vide=-1150)
