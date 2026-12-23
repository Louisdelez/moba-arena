"""Plan de la carte "Bois Tordu" : un sablier de pierre au-dessus du vide, deux voies, des ilots de foret au milieu.

Repere : X vers la droite, Y vers le bas de l'ecran, comme sur la mini-carte. Unites Unreal (cm).
Tout le reste (relief, mini-carte, murets, arbres, tours, camps) est calcule a partir de ce fichier.
La zone jouable = l'interieur du contour exterieur, moins les ilots.
"""
import math

MIN_X, MAX_X, MIN_Y, MAX_Y = -7600.0, 7600.0, -4800.0, 4800.0


def _mirror(half, mid):
    return half + [mid] + [(-x, y) for x, y in reversed(half)]


# Voies, de la base bleue vers la base rouge. Celle du haut plonge au milieu, sous l'antre de l'araignee.
_TOP_HALF = [(-5030, -420), (-5030, -1400), (-4960, -2250), (-4480, -2780), (-3700, -2760), (-2900, -2330), (-2050, -1850), (-1300, -1380), (-650, -1090)]
_BOT_HALF = [(-5030, 420), (-5030, 1400), (-4960, 2250), (-4480, 2830), (-3700, 2960), (-2900, 2860), (-2000, 2700), (-1000, 2520)]
LANES = [_mirror(_TOP_HALF, (0, -1000)), _mirror(_BOT_HALF, (0, 2470))]
# Tours de voie, cote bleu : en plein milieu de la voie, a egale distance des deux bords (comme les cercles de pierre de la vraie carte).
LANE_TOWERS = [(-3060, -2518), (-3040, 2910)]


def _route(ln, t):
    """Chemin des sbires : les points trop proches d'une tour sont retires, la recherche de chemin la contourne des deux cotes."""
    return [p for p in ln if all(math.hypot(p[0] - sg * t[0], p[1] - t[1]) > 480 for sg in (1, -1))]


ROUTES = [_route(ln, t) for ln, t in zip(LANES, LANE_TOWERS)]

# Contour exterieur (moitie gauche, du haut vers le bas)
_OUTER_HALF = [
    (0, -3980), (-430, -3860), (-700, -3500), (-730, -3080), (-790, -2700), (-1150, -2440), (-1700, -2500), (-2350, -2790), (-3050, -3110), (-3750, -3330),
    (-4500, -3370), (-5300, -3170), (-6050, -2700), (-6700, -1950), (-7130, -1020), (-7270, 0), (-7130, 1020), (-6700, 1950), (-6050, 2700),
    (-5300, 3190), (-4500, 3430), (-3600, 3480), (-2600, 3330), (-1600, 3090), (-800, 2950), (0, 2905),
]
# Ilots : (nom, points). Ceux de gauche sont recopies a droite.
_ISLANDS_MID = [
    ("croissant", [(-880, -2010), (-450, -2130), (0, -2160), (450, -2130), (880, -2010), (960, -1850), (760, -1660), (400, -1500), (0, -1450), (-400, -1500), (-760, -1660), (-960, -1850)]),
    ("coeur", [(-1230, -520), (-820, -600), (0, -570), (820, -600), (1230, -520), (1470, -100), (1700, 280), (1300, 390), (600, 340), (0, 320), (-600, 340), (-1300, 390), (-1700, 280), (-1470, -100)]),
    ("trapeze", [(-600, 1120), (-280, 1190), (0, 1170), (280, 1190), (600, 1120), (650, 1380), (410, 1800), (200, 1860), (0, 1865), (-200, 1860), (-410, 1800), (-650, 1380)]),
]
_ISLANDS_SYM = [
    ("biais", [(-2960, -1590), (-2640, -1640), (-2200, -1440), (-1760, -1120), (-1540, -880), (-1720, -680), (-1850, -400), (-2060, -240), (-2400, -230), (-2610, -350), (-2650, -500), (-2540, -640), (-2470, -800), (-2475, -960), (-2560, -1100), (-2710, -1170), (-2870, -1130), (-2965, -1010), (-3010, -880), (-3085, -900), (-3105, -1080), (-3110, -1370)]),  # niche des golems, ouverte au sud-ouest
    ("borne", [(-3930, -2150), (-3640, -2220), (-3330, -2060), (-3270, -1870), (-3420, -1720), (-3660, -1690), (-3880, -1860)]),
    ("foret", [(-4760, -2290), (-4440, -2360), (-4190, -1900), (-3760, -1350), (-3420, -700), (-3290, 0), (-3420, 700), (-3760, 1350), (-4190, 1900), (-4440, 2360), (-4760, 2290), (-4720, 1750), (-4600, 1300), (-4230, 960), (-3980, 520), (-3900, 0), (-3980, -520), (-4230, -960), (-4600, -1300), (-4720, -1750)]),
    ("crosse", [(-2900, 990), (-2700, 1050), (-2645, 1500), (-2740, 1980), (-2940, 2340), (-3400, 2480), (-3900, 2470), (-3960, 2300), (-3680, 2130), (-3555, 1960), (-3530, 1790), (-3440, 1770), (-3360, 1860), (-3220, 1890), (-3070, 1830), (-2980, 1690), (-2975, 1520), (-3040, 1400), (-3130, 1310), (-3130, 1200), (-3040, 1070)]),  # niche des loups, ouverte au nord-ouest
    ("equerre", [(-1400, 770), (-1150, 800), (-1050, 1250), (-1040, 1900), (-1280, 2130), (-1950, 2210), (-2270, 2180), (-2370, 1950), (-2350, 1420), (-2240, 1210), (-2070, 1110), (-1950, 1130), (-1910, 1290), (-1850, 1440), (-1730, 1535), (-1570, 1535), (-1440, 1440), (-1390, 1290), (-1420, 1130), (-1510, 1010), (-1500, 870)]),  # niche des feux follets, ouverte au nord
]


def smooth(pts, step=130.0):
    """Courbe fermee lisse (Catmull-Rom) passant par les points."""
    n, out = len(pts), []
    for i in range(n):
        a, b, c, d = pts[i - 1], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        k = max(2, int(math.hypot(c[0] - b[0], c[1] - b[1]) / step))
        for j in range(k):
            u = j / k
            out.append(tuple(.5 * (2 * b[q] + (c[q] - a[q]) * u + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * u * u + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * u ** 3) for q in (0, 1)))
    return out


OUTER = smooth(_OUTER_HALF + [(-x, y) for x, y in reversed(_OUTER_HALF[1:-1])])
ISLANDS = [(n, smooth(p)) for n, p in _ISLANDS_MID] + [(n, smooth(p)) for n, p in _ISLANDS_SYM] + [(n, smooth([(-x, y) for x, y in reversed(p)])) for n, p in _ISLANDS_SYM]

def _arc(cx, sg, r0, r1, ang):
    q = [math.radians(-ang + 2 * ang * i / 24) for i in range(25)]
    return [(cx + sg * r1 * math.cos(a), r1 * math.sin(a)) for a in q] + [(cx + sg * r0 * math.cos(a), r0 * math.sin(a)) for a in reversed(q)]


LAIR = (0, -3330, 620)          # antre de l'araignee, au-dessus de la voie du haut
RELIC = (0, 720)                # sanctuaire central
ALTARS = [(-2420, 420), (2420, 420)]
ALTAR_R, ALTAR_H = 235.0, 62.0  # plateau sureleve
RELIC_R, RELIC_H = 205.0, 36.0  # source de soin, un peu surelevee
FOUNTAIN_BLUE = (-6780, 0)
# Apparition : petit disque haut perche, serre devant par un parapet en croissant. Derriere le disque, un palier dalle de chaque cote ;
# de la, un large escalier en eventail descend vers la base entre la corne du croissant et le mur du fond (le meme au nord et au sud).
SPAWN_R, SPAWN_ANG, SPAWN_IN, SPAWN_OUT, SPAWN_WING = 430.0, 92.0, 446.0, 576.0, 800.0
# Boutique : petite echoppe encastree dans la muraille, ouverte sur le disque. Elle s'arrete avant le bout du parapet :
# borne, aile de mur et marches sont exactement les memes au nord et au sud.
ECHOPPE = (33.0, 536.0, 0.50)    # angle vers le nord, distance au centre du disque, echelle
ECHOPPE_BORDS, ECHOPPE_OUT = (18.5, 47.5), 674.0      # la muraille s'epaissit derriere elle entre ces deux angles
SHOP = (FOUNTAIN_BLUE[0] + ECHOPPE[1] * math.cos(math.radians(ECHOPPE[0])), -ECHOPPE[1] * math.sin(math.radians(ECHOPPE[0])), 150.0, 180.0 - ECHOPPE[0])      # x, y, rayon, cap
SPAWN_STEPS = 8                 # contremarches entre le disque et la base


def spawn_edge(k, a, m=math):
    """Devant le croissant : rayon des deux dernieres marches (k = 6 ou 7), qui en font le tour en ogive."""
    b = abs(a)
    t = (b - 26.0) / 34.0
    t = (abs(t) - abs(t - 1) + 1) / 2                        # borne entre 0 et 1
    pointe = (abs(16.0 - b) + 16.0 - b) / 32.0
    front = (640.0 if k == 6 else 694.0) + 34.0 * pointe
    return front + (SPAWN_R + k * 58.0 - front) * t * t * (3 - 2 * t)


def spawn_corne(a):
    """Rayon de la corne du croissant a l angle a : sa face borde les marches."""
    q = math.radians(max(53.4, abs(a)))
    return min(SPAWN_WING, 620.4 / (math.sin(q) - .1636 * math.cos(q)))


def _marches():
    """Aretes des huit contremarches, repere du disque (x vers la carte, y vers l exterieur) : depart contre la corne, arrivee sous le mur du fond, fleche."""
    W = [(x - FOUNTAIN_BLUE[0], y) for x, y in OUTER if x < -5500 and y > 0]
    c = [0.0]
    for p, q in zip(W, W[1:]):
        c.append(c[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))

    def mur(s):
        i = max(j for j in range(len(W) - 1) if c[j] <= s)
        t = (s - c[i]) / (c[i + 1] - c[i])
        return [W[i][q] + (W[i + 1][q] - W[i][q]) * t for q in (0, 1)]
    s0 = next(c[i] for i in range(len(W)) if W[i][1] > 1010)
    larg = [140.0, 140.0, 140.0, 145.0, 150.0, 180.0, 195.0]
    out = []
    for k in range(SPAWN_STEPS):
        ix, iy = (10.0 + 63.2 * k, 612.0 + 10.3 * k) if k < 7 else (418.0, 724.0)
        ox, oy = mur(s0 + sum(larg[:k]))
        d = math.hypot(ox - ix, oy - iy)
        dx, dy = (ox - ix) / d, (oy - iy) / d
        out.append((ix, iy, dx, dy, d + 48.0, .085 * d))
    return out


MARCHES = _marches()


def spawn_bord(k, x, y, m=math):
    """Distance a l arete de la contremarche k : negative du cote haut, positive du cote bas. Nombres ou, avec m=numpy, tableaux."""
    r, a = spawn_polar(x, y, m)
    fx, fy = -FOUNTAIN_BLUE[0] - abs(x), abs(y)
    ix, iy, dx, dy, d, b = MARCHES[k]
    px, py = fx - ix, fy - iy
    q = (px * dx + py * dy) / d
    q = (abs(q) - abs(q - 1) + 1) / 2
    e = px * dy - py * dx - 4 * b * q * (1 - q)
    g = r - 470.0                                            # le disque reste plat
    e = (e + g - abs(e - g)) / 2
    dev = (fy < 1.7320508 * fx) * 1.0                        # devant : les six premieres sont dans le parapet
    return e * (1 - dev) + (r - (510.0 if k < 6 else spawn_edge(k, a, m))) * dev


def spawn_polar(x, y, m=math):
    """Rayon et angle (degres) autour du disque d apparition du meme camp."""
    fx = -FOUNTAIN_BLUE[0] - abs(x)
    return m.hypot(fx, y), (math.degrees(math.atan2(y, fx)) if m is math else m.degrees(m.arctan2(y, fx)))


def _croissant(cx, sg):
    """Emprise du parapet : croissant qui serre le disque, epaissi a chaque bout par une corne qui borde l escalier."""
    A = sorted([-SPAWN_ANG + i * 2 * SPAWN_ANG / 72 for i in range(73)] + [-53.4, 53.4])
    P = []
    for a in A:
        r = SPAWN_OUT
        if ECHOPPE_BORDS[0] <= -a <= ECHOPPE_BORDS[1]:      # niche de la boutique, au nord
            r = max(r, ECHOPPE_OUT)
        if a == 53.4:
            P.append((a, r))
        P.append((a, spawn_corne(a) if abs(a) >= 53.4 else r))
        if a == -53.4:
            P.append((a, r))
    P += [(a, SPAWN_IN) for a in reversed(A)]
    return [(cx + sg * r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a, r in P]


RAMPARTS = [_croissant(FOUNTAIN_BLUE[0], 1), _croissant(-FOUNTAIN_BLUE[0], -1)]
CHASMS = ("foret",)             # ilots creuses en gouffre, derriere chaque Nexus
# Etages : les bases et la jungle dominent les voies (on descend pour sortir de la jungle), la grotte de l'araignee est au niveau de la voie
LANE_Z, BASE_Z, JUNGLE_Z, SPAWN_Z = 0.0, 180.0, 120.0, 420.0
RISER, TREAD = 20.0, 46.0       # hauteur et profondeur d'une marche
# Escaliers : (extremite dans un ilot ou dehors, autre extremite, niveau haut, niveau bas, un point du cote bas[, grand])
# grand = (marches, etendue au pied du mur interieur, etendue contre le mur exterieur) : grandes dalles en eventail
_STAIRS_SYM = [
    ((-4476, -2294), (-5534, -3252), BASE_Z, LANE_Z, (-4300, -3000), (4, 330, 780)),       # base -> voie du haut
    ((-4466, 2329), (-5567, 3244), BASE_Z, LANE_Z, (-4300, 3000), (4, 330, 780)),          # base -> voie du bas
    ((-4132, -1717), (-3742, -1804), JUNGLE_Z, LANE_Z, (-4137, -2433)),                    # jungle -> voie du haut
    ((-3689, -1745), (-3045, -1089), JUNGLE_Z, LANE_Z, (-2874, -1914)),
    ((-1823, -617), (-1345, -192), JUNGLE_Z, LANE_Z, (-1170, -973)),
    ((-4216, 1805), (-3628, 2166), JUNGLE_Z, LANE_Z, (-4334, 2552)),                       # jungle -> voie du bas
    ((-2780, 1865), (-2301, 1844), JUNGLE_Z, LANE_Z, (-2530, 2554)),
    ((-1096, 1629), (-525, 1481), JUNGLE_Z, LANE_Z, (-649, 2236)),
]
_STAIRS_MID = []                # la grotte de l'araignee est de plain-pied avec la voie du haut : pas d'escalier
LEVEL_SEEDS = [((-5700, -600), BASE_Z), ((5700, -600), BASE_Z), ((-3700, -2760), LANE_Z), ((0, 2470), LANE_Z), ((0, 720), JUNGLE_Z), ((0, -3400), LANE_Z)]
# Estrades : type -> (rayon plat, rayon au pied, hauteur)
DAIS = {"nexus": (440.0, 560.0, 54.0), "turret": (262.0, 334.0, 36.0), "inhib": (262.0, 334.0, 36.0)}

# Hautes herbes : (x, y, demi-longueur, demi-largeur, angle)
# Les neuf buissons de la vraie carte 3v3, releves un par un sur sa grille de deplacement ; nos ilots ont ete retailles sur les siens
# pour que chacun joue le meme role : toujours adosse a un mur, jamais au milieu d'un passage libre.
BRUSHES_SYM = [
    (-2835, -1685, 260, 105, -14),   # sur la pointe du biais : guette la voie du haut et cache l'entree de la jungle
    (-510, -685, 230, 105, 2),       # contre le mur nord du coeur, face a la grotte de l'araignee
    (-1160, 455, 360, 100, -5),      # contre le mur sud du coeur, de chaque cote de la source de soin
    (-2535, 1705, 215, 115, 0),      # bouche tout le couloir entre crosse et equerre, en haut des marches : on n'entre pas sans voir
]
BRUSHES_MID = [(0, 1960, 265, 105, 0)]      # dans le renfoncement au pied du trapeze, au milieu de la voie du bas
# Batiments cote bleu : (type, voie, rang, x, y)
STRUCTURES_BLUE = [
    ("turret", 0, 1) + LANE_TOWERS[0], ("turret", 0, 2, -5480, -2020), ("inhib", 0, 0, -5560, -1130),
    ("turret", 1, 1) + LANE_TOWERS[1], ("turret", 1, 2, -5480, 2020), ("inhib", 1, 0, -5560, 1130),
    ("turret", -1, 3, -5450, 0), ("nexus", -1, 0, -4560, 0),
]


def protege(lane, tier):
    """Batiment que garde une tour bleue : la tour de voie garde celle de la base, qui garde l'inhibiteur ; la derniere garde le Nexus."""
    k = {1: ("turret", lane, 2), 2: ("inhib", lane, 0), 3: ("nexus", -1, 0)}[tier]
    return next(q[3:] for q in STRUCTURES_BLUE if q[:3] == k)


def cap_tour(lane, tier):
    """Cap (degres) d'une tour bleue : elle tourne le dos a ce qu'elle protege et regarde le chemin par lequel l'ennemi arrive."""
    x, y = next(q[3:] for q in STRUCTURES_BLUE if q[:3] == ("turret", lane, tier))
    if tier == 1:                                            # le long de la voie, vers le milieu de la carte
        d, i = min((_seg(x, y, *LANES[lane][i], *LANES[lane][i + 1]), i) for i in range(len(LANES[lane]) - 1))
        a, b = LANES[lane][i], LANES[lane][i + 1]
        vx, vy = b[0] - a[0], b[1] - a[1]
    elif tier == 2:                                          # vers le grand escalier qui monte de la voie
        p, q = _STAIRS_SYM[lane][:2]
        vx, vy = (p[0] + q[0]) / 2 - x, (p[1] + q[1]) / 2 - y
    else:                                                    # devant le Nexus : vers l'interieur de la base, d'ou viennent les ennemis
        n = protege(lane, tier)
        vx, vy = x - n[0], y - n[1]
    g = protege(lane, tier)
    assert (x - g[0]) * vx + (y - g[1]) * vy > 0, "tour %d/%d tournee vers ce qu'elle protege" % (lane, tier)
    return math.degrees(math.atan2(vy, vx))

# Camps : (type, x, y, compagnons, 1re apparition, reapparition, bonus)
# Places entourees en rouge par le joueur sur l'image de la vraie carte (decembre 2026) : chacun dans un creux, adosse a son mur.
CAMPS_SYM = [
    ("golem", -2735, -905, 1, 30, 95, "ember"),              # niche creusee dans le biais
    ("wolf", -3235, 1625, 2, 30, 70, "tide"),                # niche creusee dans la crosse
    ("wisp", -1650, 1275, 2, 35, 60, "none"),                # niche creusee dans l'equerre
]
CAMPS_MID = [("boss", 0, -3400, 0, 240, 210, "none")]


def _seg(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    t = ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)
    t = 0.0 if t < 0 else (1.0 if t > 1 else t)
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def poly_sdf(poly, x, y):
    """Distance signee a un contour ferme : negatif a l'interieur."""
    best, inside = 1e9, False
    ax, ay = poly[-1]
    for bx, by in poly:
        best = min(best, _seg(x, y, ax, ay, bx, by))
        if (ay > y) != (by > y) and x < (bx - ax) * (y - ay) / (by - ay) + ax:
            inside = not inside
        ax, ay = bx, by
    return -best if inside else best


def lane_dist(x, y):
    """Distance au centre de la voie la plus proche."""
    return min(_seg(x, y, *ln[i], *ln[i + 1]) for ln in LANES for i in range(len(ln) - 1))


def sdf(x, y):
    """Negatif = terrain jouable, positif = vide ou ilot. Vaut la distance au bord."""
    return max([poly_sdf(OUTER, x, y)] + [-poly_sdf(p, x, y) for _, p in ISLANDS] + [-poly_sdf(p, x, y) for p in RAMPARTS])


NICHES = {"golem": "biais", "wolf": "crosse", "wisp": "equerre"}      # ilot dans lequel chaque camp a sa niche


def niche_edge(typ):
    """Bord de la niche d'un camp de gauche, d'une levre a l'autre."""
    x, y = next(c[1:3] for c in CAMPS_SYM if c[0] == typ)
    P = next(p for n, p in ISLANDS if n == NICHES[typ])      # le premier est celui de gauche
    ok = [math.hypot(a - x, b - y) < 335 for a, b in P]
    i = next(k for k in range(len(P)) if ok[k] and not ok[k - 1])
    out = []
    while ok[i % len(P)]:
        out.append(P[i % len(P)])
        i += 1
    return out


def in_niche(x, y, r=335.0):
    """Vrai pres d'un camp de jungle, des deux cotes de la carte."""
    return any(math.hypot(abs(x) + c[1], y - c[2]) < r for c in CAMPS_SYM)


def camp_cap(x, y):
    """Cap (degres) d'un camp : dos au mur, face a l'espace le plus ouvert, d'ou arrivent les joueurs."""
    vx = vy = 0.0
    for i in range(48):
        a = i * math.pi / 24
        d = 0.0
        while d < 700 and sdf(x + math.cos(a) * d, y + math.sin(a) * d) < -20:
            d += 25
        vx, vy = vx + math.cos(a) * d * d, vy + math.sin(a) * d * d
    return math.degrees(math.atan2(vy, vx))


def both(items):
    """Recopie en miroir une liste de tuples dont le 1er champ est X."""
    return list(items) + [(-i[0],) + tuple(i[1:]) for i in items]


def _stair(a, b, hi, lo, low, grand=None):
    """Escalier borne a la partie praticable du passage, avec sa normale vers le cote bas."""
    n = 240
    P = [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n + 1)]
    ok = [p for p in P if sdf(*p) < 8]
    p, q = ok[0], ok[-1]
    dx, dy = b[0] - a[0], b[1] - a[1]
    L_ = math.hypot(dx, dy)
    nx, ny = -dy / L_, dx / L_
    if (low[0] - a[0]) * nx + (low[1] - a[1]) * ny < 0:
        nx, ny = -nx, -ny
    k = int(round((hi - lo) / RISER))
    s = {"cut": (a, b), "p": p, "q": q, "n": (nx, ny), "hi": hi, "lo": lo, "steps": k, "run": k * TREAD, "grand": grand}
    s["R0"], s["R1"] = grand[1:] if grand else (s["run"], s["run"])
    if grand:
        s["run"] = (grand[1] + grand[2]) / 2
    return s


def _mx(p):
    return (-p[0], p[1])


STAIRS = [_stair(*s) for s in _STAIRS_SYM + _STAIRS_MID] + [_stair(_mx(s[0]), _mx(s[1]), s[2], s[3], _mx(s[4]), *s[5:]) for s in _STAIRS_SYM]


def seg_dist(x, y, s):
    return _seg(x, y, *s["p"], *s["q"])


def lair_edge():
    """Bord de la grotte, d'une levre de l'entree a l'autre (ouest, nord, est)."""
    P = [p for p in OUTER if p[1] < -2560 and abs(p[0]) < 1000]
    return sorted(P, key=lambda p: math.atan2(p[0] - LAIR[0], LAIR[1] - p[1]))


def stair_u(s, x, y):
    """Avancee dans l'escalier : 0 au palier, 1 au pied ; None du cote du palier."""
    (px, py), (qx, qy), (nx, ny) = s["p"], s["q"], s["n"]
    dx, dy = qx - px, qy - py
    k = ((x - px) * dx + (y - py) * dy) / (dx * dx + dy * dy)
    if k > 0 and (x - px) * nx + (y - py) * ny < 0:
        return None
    c = min(1, max(0, k))
    return seg_dist(x, y, s) / (s["R0"] + (s["R1"] - s["R0"]) * c * c * (3 - 2 * c))


def spawn_z(x, y, m=math):
    """Hauteur dans l aire d apparition : disque et palier, marches, puis niveau de la base."""
    h = (SPAWN_Z - BASE_Z) / SPAWN_STEPS
    w = h / .72                                              # largeur de la pente d une contremarche
    z = SPAWN_Z
    for k in range(SPAWN_STEPS):
        t = spawn_bord(k, x, y, m) / w + .5
        z = z - h * (abs(t) - abs(t - 1) + 1) / 2
    return z


def in_chasm(x, y):
    return any(n in CHASMS and poly_sdf(p, x, y) < 0 for n, p in ISLANDS)


def on_stairs(x, y):
    return spawn_bord(7, x, y) < 40 or any((stair_u(s, x, y) or 9) < 1.06 for s in STAIRS)
