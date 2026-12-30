"""L'Ile Recousue : la grande carte du mode Survie (cinquante combattants, un seul reste).

Seize morceaux arraches aux royaumes des champions, recousus par les fils de la Tisseuse. Chaque region a son sol, ses murs et son plan :
villes a rues, cour de forteresse, vergers, marais, port, ruines. Entre elles, une campagne ouverte de bosquets et de rochers.
Repere : X vers la droite, Y vers le bas de l'ecran. 48 000 unites de bord a bord, 140 secondes de marche.
"""
import json
import math
import os
import random

from .commun import *


class Ile(Plan):
    NOM, TITRE = "Ile", "L'Île Recousue"
    MIN_X = MIN_Y = -24000.0
    MAX_X = MAX_Y = 24000.0
    MARGE = 1500.0
    PAS = 50.0
    AXE = (1.0, 0.0)
    LANE_Z = BASE_Z = SPAWN_Z = 0.0
    RIVER_Z = -92.0
    CHASMS = ("gouffre",)


P = Ile()
R = random.Random(1789)

# ------------------------------------------------------------------ Regions : cle, nom affiche, centre, rayon, genre, hauteur du sol
REGIONS = [
    ("noeud", "Le Nœud", 0, -300, 2700, "noeud", 150),
    ("hautegarde", "Hautegarde", -10600, -11200, 4300, "forteresse", 330),
    ("noctaine", "Noctaine", 10900, 4300, 4300, "ville", 60),
    ("sahrvey", "Sahr-Vey", 9300, -13400, 4200, "desert", 110),
    ("skarn", "Skarn", -900, -18000, 3900, "neige", 360),
    ("ilune", "Les Canopées d’Ilune", -13300, 6700, 4300, "canopee", 40),
    ("hoshira", "Hoshira", 3200, 18600, 3500, "port", -20),
    ("grom", "Les Carrières de Grom", -18800, -3000, 2900, "carriere", 240),
    ("cindrefer", "Cindrefer", 18600, -5600, 3100, "forge", 130),
    ("selmorne", "Sel-Morne", -5800, 16800, 3200, "marais", -50),
    ("tlaccan", "Tlaccan", 13000, 14300, 3000, "temple", 170),
    ("marches", "Les Marches", 1900, -9100, 2800, "plaine", 70),
    ("verival", "Verival", 4700, 9700, 2500, "ruine", 90),
    ("orsombre", "Orsombre", -4700, 7700, 2700, "verger", 20),
    ("lys", "Lys-Profonde", 19400, 5900, 2600, "noyee", -40),
    ("envers", "L’Envers", -9100, -2300, 2500, "envers", 80),
]
P.REGIONS = REGIONS
C = {r[0]: (r[2], r[3]) for r in REGIONS}
GRANDES = {"hautegarde", "noctaine", "sahrvey", "skarn", "ilune"}

# ------------------------------------------------------------------ Cote : dentelee, avec quelques baies
_A = [(0, 22900), (14, 21900), (27, 22900), (40, 21500), (52, 20300), (63, 20900), (76, 22400), (88, 22300), (99, 20100), (108, 21000), (120, 19700), (133, 19200), (146, 19700), (158, 20700),
      (170, 21700), (182, 22800), (194, 22400), (206, 20600), (217, 20200), (229, 20800), (241, 19900), (252, 21000), (263, 22900), (275, 22700), (287, 21200), (299, 19800), (310, 20900), (322, 19700), (334, 20600), (347, 22000)]
P.OUTER = courbe([(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a, r in _A], 420)
P.OUTER = [(x + 210 * math.sin(i * 1.7) + 130 * math.sin(i * .63), y + 210 * math.cos(i * 1.31) + 130 * math.sin(i * .91)) for i, (x, y) in enumerate(P.OUTER)]

# ------------------------------------------------------------------ Routes : le reseau que suivent aussi les ordinateurs
LIENS = [("noeud", "envers"), ("noeud", "marches"), ("noeud", "noctaine"), ("noeud", "orsombre"), ("noeud", "verival"), ("hautegarde", "envers"), ("hautegarde", "skarn"), ("hautegarde", "grom"), ("hautegarde", "marches"),
         ("skarn", "marches"), ("skarn", "sahrvey"), ("sahrvey", "marches"), ("sahrvey", "cindrefer"), ("cindrefer", "noctaine"), ("cindrefer", "lys"), ("noctaine", "lys"), ("noctaine", "verival"), ("noctaine", "tlaccan"),
         ("lys", "tlaccan"), ("tlaccan", "verival"), ("tlaccan", "hoshira"), ("hoshira", "verival"), ("hoshira", "selmorne"), ("selmorne", "orsombre"), ("selmorne", "ilune"), ("ilune", "orsombre"), ("ilune", "envers"), ("ilune", "grom"), ("grom", "envers"), ("orsombre", "verival"), ("marches", "cindrefer")]
P.LIENS = LIENS


def _route(a, b):
    (ax, ay), (bx, by) = C[a], C[b]
    L = math.hypot(bx - ax, by - ay)
    nx, ny = -(by - ay) / L, (bx - ax) / L
    r = random.Random(a + b)
    k1, k2 = r.uniform(-.11, .11) * L, r.uniform(-.11, .11) * L
    pts = [(ax, ay), (ax + (bx - ax) * .33 + nx * k1, ay + (by - ay) * .33 + ny * k1), (ax + (bx - ax) * .67 + nx * k2, ay + (by - ay) * .67 + ny * k2), (bx, by)]
    return courbe(pts, 420, False)


P.LANES = P.ROUTES = [_route(a, b) for a, b in LIENS]
P.VOIE_L = 250.0


def _dist_route(x, y):
    return min(seg(x, y, a, b) for ln in P.LANES for a, b in zip(ln, ln[1:]))


# ------------------------------------------------------------------ Riviere : nait dans la neige, fait le tour du Noeud et se jette au sud et a l'est
def _bande(pts, larg):
    ln = courbe(pts, 380, False)
    g, d = [], []
    for i, p in enumerate(ln):
        a, b = ln[max(0, i - 1)], ln[min(len(ln) - 1, i + 1)]
        L = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
        w = larg * (.82 + .30 * math.sin(i * .37) + .14 * math.sin(i * .93))
        nx, ny = -(b[1] - a[1]) / L, (b[0] - a[0]) / L
        g.append((p[0] + nx * w, p[1] + ny * w))
        d.append((p[0] - nx * w, p[1] - ny * w))
    return g + d[::-1]


P.FLEUVE = [[(-4300, -15200), (-5200, -11400), (-4700, -7200), (-4900, -3300), (-3500, 1500), (-900, 3600), (1000, 5600), (900, 9000), (-1100, 12600), (-900, 16600), (-1500, 21500)],
            [(-900, 3600), (2300, 3900), (4900, 1700), (6300, -1800), (9500, -4600), (13400, -3300), (16100, 700), (22600, 900)]]
P.RIVER = [_bande(P.FLEUVE[0], 430), _bande(P.FLEUVE[1], 390)]


def _dist_fleuve(x, y):
    return min(seg(x, y, a, b) for ln in P.FLEUVE for a, b in zip(ln, ln[1:]))


# ------------------------------------------------------------------ Masses infranchissables : batiments, murailles, bosquets, rochers
P.ISLANDS, P.BRUSHES, P.CAMPS, P.TERTRES = [], [], [], []
PIECES, QUI = [], []                     # (x, y, rayon) deja pris, et le contour de la masse
P.BLOCS = []                             # (region, genre, x, y, largeur, profondeur, cap, rang) : les masses qui recoivent un batiment precis


def rect(cx, cy, w, h, an=0.0, ox=0.0, oy=0.0):
    """Rectangle tourne, aux coins casses, donne dans le repere d'une region."""
    c, s, b = math.cos(math.radians(an)), math.sin(math.radians(an)), min(w, h) * .16
    p = [(-w / 2 + b, -h / 2), (w / 2 - b, -h / 2), (w / 2, -h / 2 + b), (w / 2, h / 2 - b), (w / 2 - b, h / 2), (-w / 2 + b, h / 2), (-w / 2, h / 2 - b), (-w / 2, -h / 2 + b)]
    return [(cx + x * c - y * s + ox, cy + x * s + y * c + oy) for x, y in p]


def tache(cx, cy, r, g, k=9, creux=.26):
    """Masse naturelle, jamais ronde."""
    al = g.uniform(1, 1.7)
    an = g.uniform(0, math.pi)
    pts = []
    for i in range(k):
        t = 2 * math.pi * i / k + g.uniform(-.18, .18)
        q = r * g.uniform(1 - creux, 1 + creux * .6)
        x, y = math.cos(t) * q * al ** .5, math.sin(t) * q / al ** .5
        pts.append((cx + x * math.cos(an) - y * math.sin(an), cy + x * math.sin(an) + y * math.cos(an)))
    return courbe(pts, 130)


def pose(genre, poly):
    P.ISLANDS.append((genre, poly))
    cx, cy = sum(p[0] for p in poly) / len(poly), sum(p[1] for p in poly) / len(poly)
    QUI.append(poly)
    PIECES.append((cx, cy, max(math.hypot(p[0] - cx, p[1] - cy) for p in poly)))


# Batiments ou l'on entre : (nom, x, y, cap, region). Le sol passe dessous ; seuls leurs murs arretent (MobaBati.cpp). Leurs plans : Art/batis_ouverts.json
P.BATIS, P.EMPRISES, P.SEUILS, P.DEDANS = [], [], [], []
OUVERTS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Art", "batis_ouverts.json"), encoding="utf-8"))
P.OUVERTS = OUVERTS
_ROUTES = [(ln[i][0] + (ln[i + 1][0] - ln[i][0]) * k / 5, ln[i][1] + (ln[i + 1][1] - ln[i][1]) * k / 5) for ln in P.LANES for i in range(len(ln) - 1) for k in range(5)]


def _tour(p, pas=160):
    return [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for a, b in zip(p, p[1:] + p[:1]) for n in (max(1, int(math.dist(a, b) / pas)),) for k in range(n)]


def quartier(cle, an, liste, rue=480, route=230):
    """Pose les batiments d'une ville dans son repere tourne, facade vers la place (jamais vers le nord, qu'on ne voit pas) ; chacun glisse un peu s'il gene une route, une rue ou la cote."""
    cx, cy = C[cle]
    c, s = math.cos(math.radians(an)), math.sin(math.radians(an))
    essais = sorted(((u * 60, v * 60) for u in range(-11, 12) for v in range(-11, 12)), key=lambda q: math.hypot(*q))
    for nom, x, y, *t in liste:
        face = t[0] if t else (90 if abs(y) >= abs(x) or y < -900 else (0 if x < 0 else 180))
        ex, ey = OUVERTS[nom]["emprise"]
        cap = an + face + (t[1] if len(t) > 1 else 0)
        a, b = math.cos(math.radians(cap)), math.sin(math.radians(cap))
        monde = lambda u, v: (X + u * a - v * b, Y + u * b + v * a)
        for dx, dy in essais:
            X, Y = cx + (x + dx) * c - (y + dy) * s, cy + (x + dx) * s + (y + dy) * c
            p = [monde(*q) for q in ((-ex, -ey), (ex, -ey), (ex, ey), (-ex, ey))]
            bord = _tour(p)
            if any(poly_sdf(P.OUTER, *q) > -480 for q in p) or (route and any(poly_sdf(p, *q) < route for q in _ROUTES if math.dist(q, (X, Y)) < 2200)):
                continue
            pres = [QUI[i] for i, (u, v, r) in enumerate(PIECES) if math.hypot(u - X, v - Y) < r + 1600 + rue]
            if any(poly_sdf(q, *k) < rue for q in pres for k in bord) or any(poly_sdf(p, *k) < rue for q in pres for k in _tour(q)):
                continue
            P.BATIS.append((nom, X, Y, cap, cle))
            P.EMPRISES.append(p)
            QUI.append(p)
            PIECES.append((X, Y, math.hypot(ex, ey)))
            P.SEUILS += [(*monde(q[0], q[1]), math.radians(cap + q[3]), q[2]) for q in OUVERTS[nom]["portes"] if q[4]]
            P.DEDANS.append([monde(q[0], q[1]) for q in OUVERTS[nom]["butin"]])
            break
        else:
            print("pas de place pour", nom, "a", cle, (x, y))


def seuil(x, y, marge=90, loin=430):
    """Vrai devant une porte : rien ne s'y pose."""
    for u, v, a, l in P.SEUILS:
        if abs(x - u) < 700 and abs(y - v) < 700:
            k, w = (x - u) * math.cos(a) + (y - v) * math.sin(a), -(x - u) * math.sin(a) + (y - v) * math.cos(a)
            if -60 < k < loin and abs(w) < l / 2 + marge:
                return True
    return False


P.seuil = seuil


def herbe(x, y, a, b, an):
    P.BRUSHES.append((round(x), round(y), a, b, round(an)))


def camp(t, x, y, n, premier, encore=0, bonus=""):
    P.CAMPS.append((t, round(x), round(y), n, premier, encore, bonus))


def ville(cle, blocs, an, garde=None):
    """Pates de maisons autour d'une place, dans le repere tourne de la region."""
    cx, cy = C[cle]
    c, s = math.cos(math.radians(an)), math.sin(math.radians(an))
    for x, y, w, h, *t in blocs:
        X, Y = cx + x * c - y * s, cy + x * s + y * c
        if garde and not garde(X, Y):
            continue
        P.BLOCS.append((cle, "batiment", X, Y, w, h, an + (t[0] if t else 0), len(P.BLOCS)))
        pose("batiment", rect(X, Y, w, h, an + (t[0] if t else 0)))


# Noctaine : la capitale. Une grande place, le Grand Theatre au nord, deux couronnes d'immeubles et de maisons ; on entre partout
quartier("noctaine", 14, [("Theatre", 0, -2650, 90), ("Immeuble0", -2000, 350), ("Immeuble1", 2000, -250), ("Immeuble0", 1950, 1650), ("Immeuble1", 0, 2000), ("Maison0", -2550, -2200), ("Maison1", 2550, -2200),
                         ("Immeuble2", 3750, 700), ("Maison3", -3750, 700), ("Maison2", -3750, -900), ("Maison0", 3750, -1000), ("Immeuble1", 0, 3650), ("Maison1", -1900, 3350)])
# Hautegarde : la forteresse. Une enceinte carree percee de quatre portes, un donjon, des rues au cordeau
cx, cy = C["hautegarde"]
for k in range(4):
    for s in (-1, 1):
        a = math.radians(90 * k + 8)
        X, Y = 3500, s * 2130
        P.BLOCS.append(("hautegarde", "rempart", cx + X * math.cos(a) - Y * math.sin(a), cy + X * math.sin(a) + Y * math.cos(a), 300, 2650, 90 * k + 8, k))
        pose("rempart", rect(cx + X * math.cos(a) - Y * math.sin(a), cy + X * math.sin(a) + Y * math.cos(a), 300, 2650, 90 * k + 8))
quartier("hautegarde", 8, [("Donjon", 0, 0, 90)], 0, 0)
quartier("hautegarde", 8, [("Caserne0", -2100, -2100), ("Caserne1", 2100, -2100), ("Caserne0", 2100, 2100), ("Maison2", -2300, 0), ("Halle1", 0, -2450)], 430)

# Hoshira : le port. Hangars en rangs vers la mer, passerelles entre eux, et les maisons des pecheurs a l'entree
quartier("hoshira", -6, [("Hangar%d" % ((i + j) % 2), x, y, 0 if x < 0 else 180) for i, x in enumerate((-2250, -750, 750, 2250)) for j, y in enumerate((-1150, 950)) if (i, j) != (3, 0)] + [("Maison3", -900, -2900)])
# Cindrefer : la forge. Le haut fourneau et ses halles
ville("cindrefer", [(0, 0, 1000, 1000, 45)], 20)
quartier("cindrefer", 20, [("Halle1", -1800, 1350), ("Halle0", 1800, 1350), ("Halle1", 0, 2300)])# Tlaccan : la pyramide au centre de quatre terrasses
ville("tlaccan", [(0, 0, 1500, 1500), (-1750, -1500, 760, 560), (1750, -1500, 760, 560), (-1750, 1500, 760, 560), (1750, 1500, 760, 560), (0, -2050, 520, 420), (0, 2050, 520, 420), (-2150, 0, 420, 620), (2150, 0, 420, 620)], 30)
# Verival : la ville-atelier effondree autour d'un cristal
P.BLOCS.append(("verival", "cristal", *C["verival"], 440, 0, 0, 0))
pose("pierre", cercle(*C["verival"], 220, 12))
quartier("verival", 0, [("Maison0", -1750, -550, 0, 9), ("Maison1", 1750, -650, 180, -7), ("Maison2", 1450, 1350, 180, 8), ("Maison3", 0, -1900, 90, -5), ("Maison0", 0, 2150, 90, 4)])
# Sahr-Vey : la cite du verre. Fours ronds et murs de sable
cx, cy = C["sahrvey"]
for k in range(7):
    a = math.radians(k * 360 / 7 + 10)
    P.BLOCS.append(("sahrvey", "four", cx + 1750 * math.cos(a), cy + 1750 * math.sin(a), 780 + 100 * (k % 3), 0, math.degrees(a) + 180, k))
    pose("four", cercle(cx + 1750 * math.cos(a), cy + 1750 * math.sin(a), 390 + 50 * (k % 3), 18))
for k in range(9):
    a = k * 40 + 24
    P.BLOCS.append(("sahrvey", "mur", cx + 3200 * math.cos(math.radians(a)), cy + 3200 * math.sin(math.radians(a)), 420, 1250, a, k))
    pose("batiment", rect(cx + 3200 * math.cos(math.radians(a)), cy + 3200 * math.sin(math.radians(a)), 420, 1250, a))
P.BLOCS.append(("sahrvey", "grandfour", cx, cy, 1240, 0, 90, 0))
pose("four", cercle(cx, cy, 620, 22))
# Les Marches : la gare fantome, un long train arrete et trois granges
ville("marches", [(-1300, -250, 1500, 260), (500, -250, 1500, 260), (2150, -200, 1000, 260)], 12)
quartier("marches", 12, [("Grange", -1150, 1250, 90, 8), ("Grange", 1150, 1350, 90, -6), ("Grange", -1900, -2050, 90, 3)], 380)
# Grom : gradins de carriere ouverts d'un cote
cx, cy = C["grom"]
for r, trous in ((1250, (20, 150, 270)), (2250, (70, 200, 320))):
    n = 7 if r < 2000 else 11
    for k in range(n):
        a = 360 * k / n + 8
        if all(abs((a - t + 180) % 360 - 180) > 22 for t in trous) and poly_sdf(P.OUTER, cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) < -500:
            P.BLOCS.append(("grom", "gradin", cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a)), 420, 2 * math.pi * r / n * .80, a, k))
            pose("gradin", rect(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a)), 420, 2 * math.pi * r / n * .80, a))
# Lys-Profonde : colonnades noyees
cx, cy = C["lys"]
for k in range(8):
    a = k * 45 + 22
    x, y = cx + 1650 * math.cos(math.radians(a)), cy + 1650 * math.sin(math.radians(a))
    if poly_sdf(P.OUTER, x, y) < -500:
        P.BLOCS.append(("lys", "colonnade", x, y, 340, 760, a, k))
        pose("ruine", rect(x, y, 340, 760, a))
P.BLOCS.append(("lys", "temple", cx, cy, 760, 760, 45, 0))
pose("ruine", rect(cx, cy, 760, 760, 45))
# Le Noeud : l'autel de la Tisseuse, au milieu de huit pierres levees
cx, cy = C["noeud"]
for k in range(8):
    a = math.radians(k * 45 + 22)
    P.BLOCS.append(("noeud", "pierre", cx + 1950 * math.cos(a), cy + 1950 * math.sin(a), 420, 0, math.degrees(a) + 180, k))
    pose("pierre", cercle(cx + 1950 * math.cos(a), cy + 1950 * math.sin(a), 210, 12))
P.BLOCS.append(("noeud", "noeud", cx, cy, 940, 0, 90, 0))
pose("pierre", cercle(cx, cy, 470, 20))
# L'Envers : gouffres et rochers flottants
cx, cy = C["envers"]
for x, y, r in ((-950, -700, 620), (1100, -350, 520), (100, 1150, 660), (-1350, 900, 380), (900, -1500, 400)):
    g = random.Random(int(x + y))
    pose("gouffre", tache(cx + x, cy + y, r, g, 9, .2))

# Campagne : bosquets, rochers et murs de ronces, jamais sur une route, une riviere ou une region batie
LIBRE = {"ilune": 420, "selmorne": 420, "orsombre": 420, "skarn": 440, "envers": 0}


def _region(x, y):
    q = min(REGIONS, key=lambda r: math.hypot(x - r[2], y - r[3]) / r[4])
    return q, math.hypot(x - q[2], y - q[3]) / q[4]


P.region = _region


def _couture():
    """Les bords ou deux morceaux de royaume se touchent : longues cretes de roche percees, cousues de fils geants."""
    r = random.Random(77)
    fils = []
    vus = set()
    for i, A in enumerate(REGIONS):
        for B in REGIONS[i + 1:]:
            ax, ay, ra, bx, by, rb = A[2], A[3], A[4], B[2], B[3], B[4]
            L = math.hypot(bx - ax, by - ay)
            if L > 13500:
                continue
            k = ra / (ra + rb)
            mx, my = ax + (bx - ax) * k, ay + (by - ay) * k
            tx, ty = -(by - ay) / L, (bx - ax) / L
            u = -4200.0
            plein = r.random() < .5
            while u < 4200:
                lg = r.uniform(900, 2100) if plein else r.uniform(700, 1150)
                if plein:
                    n = max(4, int(lg / 170))
                    f0 = r.uniform(0, 6)
                    ln = []
                    for j in range(n + 1):
                        w = u + lg * j / n
                        o = 260 * math.sin(w / 900 + f0) + 90 * math.sin(w / 330 + f0 * 2)
                        ln.append((mx + tx * w + (bx - ax) / L * o, my + ty * w + (by - ay) / L * o))
                    def bon(q):
                        z, d = _region(*q)
                        deux = sorted(math.hypot(q[0] - g[2], q[1] - g[3]) / g[4] for g in REGIONS)
                        return deux[1] - deux[0] < .42 and d > 1.0 and poly_sdf(P.OUTER, *q) < -900 and _dist_route(*q) > 620 and _dist_fleuve(*q) > 760
                    if all(bon(q) for q in ln) and not any(math.hypot(a - q[0], b - q[1]) < c + 470 for q in ln for a, b, c in PIECES):
                        larg = [r.uniform(120, 205) * (.55 if j in (0, n) else 1) for j in range(n + 1)]
                        g_, d_ = [], []
                        for j, q in enumerate(ln):
                            a, b = ln[max(0, j - 1)], ln[min(n, j + 1)]
                            m = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
                            g_.append((q[0] - (b[1] - a[1]) / m * larg[j], q[1] + (b[0] - a[0]) / m * larg[j]))
                            d_.append((q[0] + (b[1] - a[1]) / m * larg[j], q[1] - (b[0] - a[0]) / m * larg[j]))
                        P.ISLANDS.append(("couture", courbe(g_ + d_[::-1], 120)))
                        for q in ln[::2]:
                            QUI.append(P.ISLANDS[-1][1])
                            PIECES.append((q[0], q[1], 260))
                        fils.append(ln)
                u += lg
                plein = not plein
    return fils


P.COUTURES = _couture()
essais = 0
while essais < 26000:
    essais += 1
    x, y = R.uniform(-23000, 23000), R.uniform(-23000, 23000)
    if poly_sdf(P.OUTER, x, y) > -650:
        continue
    q, u = _region(x, y)
    dans = u < 1
    if dans and (q[0] not in LIBRE or not LIBRE[q[0]]) and u < .97:
        continue
    r = R.uniform(190, 430) if dans else R.choice((R.uniform(230, 420), R.uniform(380, 760), R.uniform(600, 980)))
    if _dist_route(x, y) < r + 330 or _dist_fleuve(x, y) < r + 560:
        continue
    ecart = 430 if r < 450 else 560
    if any(abs(x - a) < 2600 and math.hypot(x - a, y - b) < r * 1.18 + c + ecart for a, b, c in PIECES):
        continue
    genre = {"skarn": "roche", "selmorne": "souche", "orsombre": "haie", "ilune": "arbre"}.get(q[0] if dans else "", None) or R.choice(("bosquet", "bosquet", "bosquet", "roche"))
    if genre == "haie":
        an = R.choice((12, 102))
        P.BLOCS.append(("orsombre", "haie", x, y, 260, r * 2.4, an + 90, 0))
        pose(genre, rect(x, y, r * 2.4, 260, an))
    else:
        pose(genre, tache(x, y, r, R))
P.HAUT_ILOT = 96

# ------------------------------------------------------------------ Buissons : le long des masses et des routes, un groupe toutes les six a huit secondes de marche
essais = 0
while essais < 30000 and len(P.BRUSHES) < 330:
    essais += 1
    x, y = R.uniform(-22500, 22500), R.uniform(-22500, 22500)
    if poly_sdf(P.OUTER, x, y) > -500 or _dist_fleuve(x, y) < 520 or not 200 < _dist_route(x, y) < 2600:
        continue
    if any(abs(x - q[0]) < 1500 and math.hypot(x - q[0], y - q[1]) < 1500 for q in P.BRUSHES):
        continue
    pres = [(math.hypot(x - a, y - b) - c, a, b) for a, b, c in PIECES if abs(x - a) < 1700 and abs(y - b) < 1700]
    if not pres:
        continue
    d, a, b = min(pres)
    if not 60 < d < 330:
        continue
    an = math.degrees(math.atan2(y - b, x - a)) + 90
    A = R.uniform(190, 330)
    if max((-poly_sdf(p, x, y) for p in [q[1] for q in P.ISLANDS] + P.EMPRISES if abs(p[0][0] - x) < 2600 and abs(p[0][1] - y) < 2600), default=-1e9) > -70 or seuil(x, y, 260, 560):
        continue
    herbe(x, y, round(A), R.choice((84, 92, 100)), an)

# ------------------------------------------------------------------ Relief : chaque region a sa hauteur, les pentes sont larges et douces


def sculpte(t, X, Y, F, c):
    import numpy as np

    def pas(a, b, x):
        q = np.clip((x - a) / (b - a), 0, 1)
        return q * q * (3 - 2 * q)
    H, W = np.zeros_like(X), np.zeros_like(X) + 1e-3
    for cle, nom, x, y, r, genre, h in REGIONS:
        u = np.hypot(X - x, Y - y) / r
        w = np.exp(-(np.clip(u - .55, 0, None) / .62) ** 2)
        H, W = H + w * h, W + w
    F = F + H / np.maximum(W, .55) + (90 * c["n1"] + 16 * c["n2"])
    cx, cy = C["noeud"]                                                # l'autel est au fond d'une large coupe
    u = np.hypot(X - cx, Y - cy)
    F = F - 92 * pas(1750, 700, u)
    return F


P.sculpte = sculpte
P.LEVEL_SEEDS = [((C["noeud"][0], C["noeud"][1] + 1100), 0.0)]


def _pres(np, X, Y, cle, bord=.16, bruit=None):
    x, y, r = next((q[2], q[3], q[4]) for q in REGIONS if q[0] == cle)
    u = np.hypot(X - x, Y - y) / r + (0 if bruit is None else bruit)
    q = np.clip((1 + bord - u) / (2 * bord), 0, 1)
    return q * q * (3 - 2 * q)


def zone_base(np, X, Y):
    """Sols paves : les villes."""
    b = np.zeros_like(X)
    o = .05 * np.sin(X / 370 + 1.7 * np.sin(Y / 530)) + .05 * np.sin(Y / 410 + 1.3 * np.sin(X / 290))
    for cle, k in (("noctaine", 1), ("hautegarde", 1), ("hoshira", .95), ("cindrefer", .85), ("tlaccan", .8), ("verival", .85), ("lys", .8), ("noeud", .9)):
        b = np.maximum(b, k * _pres(np, X, Y, cle, .10, o + .14))
    return b


def biomes(np, X, Y, n1, n2):
    """Neige, sable, sol de l'Envers, croute de sel : quatre masques de 0 a 1."""
    o = n1 * .55 + n2 * .30
    return (_pres(np, X, Y, "skarn", .16, o - .12), _pres(np, X, Y, "sahrvey", .16, o - .10), _pres(np, X, Y, "envers", .14, o - .08), _pres(np, X, Y, "selmorne", .16, o - .05))


P.zone_base, P.biomes = zone_base, biomes
P.STYLE = "ile"
P.FOUNTAIN, P.CAP_SPAWN = C["noeud"], 0.0
P.CIEL = dict(ciel=2.9, lune=3.1, teinte=(255, 232, 214), ambiance=(226, 214, 226), brume=(.018, .026, .036), vide=-900)

# ------------------------------------------------------------------ Regles : caisses, marchands, fontaines, plaques de saut, monstres
_libre = lambda x, y, m: poly_sdf(P.OUTER, x, y) < -max(m, 260) and all(math.hypot(x - a, y - b) > c + m or -poly_sdf(QUI[i], x, y) < -m for i, (a, b, c) in enumerate(PIECES))
P.COUL = {"noeud": (.75, .80, .95), "hautegarde": (.35, .60, .80), "noctaine": (.62, .45, .85), "sahrvey": (.95, .66, .30), "skarn": (.70, .86, 1.0), "ilune": (.35, .80, .55), "hoshira": (.95, .45, .40), "grom": (.72, .66, .58),
          "cindrefer": (1.0, .52, .22), "selmorne": (.78, .84, .80), "tlaccan": (.50, .78, .30), "marches": (.86, .74, .42), "verival": (.60, .55, 1.0), "orsombre": (.62, .78, .36), "lys": (.30, .72, .78), "envers": (.80, .35, .85)}
P.CAISSES, P.MARCHANDS, P.FONTAINES, P.PLAQUES = [], [], [], []
_pris = []


def _place(x, y, r0, r1, marge, ecart, essais=500, eau=True):
    for _ in range(essais):
        a, q = R.uniform(0, 2 * math.pi), R.uniform(r0, r1)
        u, v = x + math.cos(a) * q, y + math.sin(a) * q
        if _libre(u, v, marge) and not seuil(u, v) and (eau or _dist_fleuve(u, v) > 520) and all(math.hypot(u - s, v - t) > ecart for s, t in _pris):
            _pris.append((u, v))
            return round(u), round(v)
    return None


# Dans chaque batiment, deux caisses au plus loin des portes ; le theatre et le donjon en ont davantage. Une sur trois est riche
for i, ((nom, *_), pts) in enumerate(zip(P.BATIS, P.DEDANS)):
    for k, q in enumerate(pts[:{"Theatre": 6, "Donjon": 4}.get(nom, 2 + (i % 3 == 0))]):
        _pris.append(q)
        P.CAISSES.append((round(q[0]), round(q[1]), 1 if k == 0 and (i % 3 == 1 or nom in ("Theatre", "Donjon")) else 0, P.BATIS[i][4], 1))
for cle, nom, x, y, r, genre, h in REGIONS:
    q = _place(x, y, 250, r * .55, 130, 420)
    if q:
        P.FONTAINES.append(q)
    for _ in range(2):
        q = _place(x, y, 300, r * .85, 150, 700)
        if q:
            P.MARCHANDS.append((*q, cle))
    n = (40 if cle in GRANDES else 20) - sum(1 for q in P.CAISSES if q[3] == cle) * 2 // 3      # ce qui est dedans n'est plus dehors
    n = max(n, 8)
    for i in range(n):
        q = _place(x, y, 60, r * .98, 62, 260)
        if q:
            P.CAISSES.append((*q, 1 if i % 7 == 3 else 0, cle))
# un peu de butin sur les chemins, pour qu'on ne marche jamais pour rien
for ln in P.LANES:
    for k in (.36, .5, .64):
        p = ln[int(len(ln) * k)]
        q = _place(p[0], p[1], 0, 620, 62, 300) if _region(*p)[1] > 1.05 else None
        if q:
            P.CAISSES.append((*q, 0, ""))
for a in range(12):
    q = _place(12500 * math.cos(math.radians(a * 30 + 9)), 12500 * math.sin(math.radians(a * 30 + 9)), 0, 2600, 200, 600, eau=False)
    if q:
        P.PLAQUES.append(q)
# monstres : seize petits camps, quatre moyens, deux grands
_types = ["crabe", "rapace", "roncier", "crapaud", "gardeau"]
_n = {"crabe": 0, "rapace": 3, "roncier": 0, "crapaud": 0, "gardeau": 0}
i = 0
for k in range(400):
    if len(P.CAMPS) >= 20:
        break
    a, d = R.uniform(0, 2 * math.pi), R.uniform(4500, 19500)
    x, y = d * math.cos(a), d * math.sin(a)
    if _region(x, y)[1] < .9 or any(math.hypot(x - c[1], y - c[2]) < 4300 for c in P.CAMPS):
        continue
    q = _place(x, y, 0, 900, 260, 500, 120, False)
    if q:
        t = _types[i % 5]
        camp(t, *q, _n[t], 20, 230)
        i += 1
P.PROFIL = dict(regions=len(REGIONS), coutures=len(P.COUTURES), masses=len(P.ISLANDS), batis=len(P.BATIS), buissons=len(P.BRUSHES), caisses=len(P.CAISSES), marchands=len(P.MARCHANDS), fontaines=len(P.FONTAINES), plaques=len(P.PLAQUES), camps=len(P.CAMPS))
if __name__ == "__main__":
    print(P.PROFIL)
