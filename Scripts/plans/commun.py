"""Outils communs aux plans des cartes : geometrie, escaliers, symetries, points de depart des calculs.

Un plan (val.py, pont.py, cratere.py) decrit une carte et rien d'autre. Art/terrain.py en tire le relief, le sol et la mini-carte ;
Scripts/cartes.py en tire le niveau. Repere : X vers la droite, Y vers le bas de l'ecran, centimetres.
"""
import json
import math
import os

ICI = os.path.dirname(os.path.abspath(__file__))


def releve(nom):
    with open(os.path.join(ICI, nom + ".json")) as h:
        return json.load(h)


def rot(p):
    """Demi-tour autour du centre : passe du camp bleu au camp rouge."""
    return (-p[0], -p[1])


def mir(p):
    return (-p[0], p[1])


def adoucit(P, n=1, k=.22):
    """Coupe les angles d'un contour ferme."""
    for _ in range(n):
        Q = []
        for i in range(len(P)):
            a, b = P[i], P[(i + 1) % len(P)]
            Q += [(a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k), (b[0] + (a[0] - b[0]) * k, b[1] + (a[1] - b[1]) * k)]
        P = Q
    return [tuple(p) for p in P]


def courbe(pts, step=130.0, ferme=True):
    """Courbe lisse (Catmull-Rom) passant par les points."""
    n, out = len(pts), []
    for i in range(n if ferme else n - 1):
        g = (lambda k: pts[k % n]) if ferme else (lambda k: pts[min(max(k, 0), n - 1)])
        a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
        k = max(2, int(math.hypot(c[0] - b[0], c[1] - b[1]) / step))
        for j in range(k):
            u = j / k
            out.append(tuple(.5 * (2 * b[q] + (c[q] - a[q]) * u + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * u * u + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * u ** 3) for q in (0, 1)))
    return out if ferme else out + [tuple(pts[-1])]


def cercle(x, y, r, n=40):
    return [(x + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def seg(px, py, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = ((px - a[0]) * dx + (py - a[1]) * dy) / ((dx * dx + dy * dy) or 1)
    t = 0.0 if t < 0 else (1.0 if t > 1 else t)
    return math.hypot(px - a[0] - t * dx, py - a[1] - t * dy)


def poly_sdf(poly, x, y):
    """Distance signee a un contour ferme : negatif a l'interieur."""
    best, dedans = 1e9, False
    a = poly[-1]
    for b in poly:
        best = min(best, seg(x, y, a, b))
        if (a[1] > y) != (b[1] > y) and x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0]:
            dedans = not dedans
        a = b
    return -best if dedans else best


def pointe(P, c, coupe, r, n=20):
    """Arrondit l'extremite d'un contour autour du point c : enleve ce qui est a moins de coupe, puis met un arc de rayon r qui passe par le dehors."""
    k = len(P)
    pres = [math.hypot(p[0] - c[0], p[1] - c[1]) < coupe for p in P]
    if not any(pres):
        raise ValueError("contour trop loin de %s" % (c,))
    i0 = next(i for i in range(k) if not pres[i] and pres[i - 1])
    Q = [P[(i0 + i) % k] for i in range(k)]
    while math.hypot(Q[-1][0] - c[0], Q[-1][1] - c[1]) < coupe:
        Q.pop()
    a, b, m = Q[-1], Q[0], math.atan2(c[1], c[0])            # l'arc va de a a b
    ang = lambda p: (math.atan2(p[1] - c[1], p[0] - c[0]) - m + math.pi) % (2 * math.pi) - math.pi      # 0 = vers le dehors
    t0, t1 = ang(a), ang(b)
    return Q + [(c[0] + r * math.cos(m + t0 + (t1 - t0) * (.06 + .88 * i / n)), c[1] + r * math.sin(m + t0 + (t1 - t0) * (.06 + .88 * i / n))) for i in range(n + 1)]


class Plan:
    """Ce que chaque carte definit ; les valeurs par defaut conviennent a une carte sans ce detail."""
    NOM = ""
    TITRE = ""
    OUTER, ISLANDS, RAMPARTS, CHASMS = [], [], [], ()
    LANES, ROUTES, STAIRS, LEVEL_SEEDS = [], [], [], []
    RIVER, BRUSHES, CAMPS, STRUCTURES, DAIS = [], [], [], [], {}
    TERTRES = []                    # (x, y, rayon plat, rayon au pied, hauteur) : pentes douces
    LANE_Z, BASE_Z, SPAWN_Z = 0.0, 180.0, 336.0
    RISER, TREAD = 26.0, 84.0

    def sdf(s, x, y):
        return max([poly_sdf(s.OUTER, x, y)] + [-poly_sdf(p, x, y) for _, p in s.ISLANDS] + [-poly_sdf(p, x, y) for p in s.RAMPARTS])

    def lane_dist(s, x, y):
        return min(seg(x, y, a, b) for ln in s.LANES for a, b in zip(ln, ln[1:]))

    def glisse(s, x, y, voulu):
        """Ecarte un point des murs jusqu'a la marge voulue (negative : dans le passage)."""
        for _ in range(30):
            d = s.sdf(x, y)
            if d <= voulu:
                break
            gx, gy = s.sdf(x + 20, y) - s.sdf(x - 20, y), s.sdf(x, y + 20) - s.sdf(x, y - 20)
            g = math.hypot(gx, gy) or 1
            x, y = x - gx / g * (d - voulu) * .7, y - gy / g * (d - voulu) * .7
        return round(x), round(y)

    def escalier(s, a, b, hi, lo, bas, marches=None):
        """Escalier borne a la partie praticable du passage, avec sa normale vers le cote bas."""
        n = 240
        P = [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n + 1)]
        ok = [p for p in P if s.sdf(*p) < 8]
        p, q = ok[0], ok[-1]
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy)
        nx, ny = -dy / L, dx / L
        if (bas[0] - a[0]) * nx + (bas[1] - a[1]) * ny < 0:
            nx, ny = -nx, -ny
        k = marches or int(round((hi - lo) / s.RISER))
        return {"cut": (a, b), "p": p, "q": q, "n": (nx, ny), "hi": hi, "lo": lo, "steps": k, "run": k * s.TREAD}

    def cap_camp(s, x, y):
        """Cap (degres) d'un camp : dos au mur, face a l'espace le plus ouvert."""
        vx = vy = 0.0
        for i in range(48):
            a = i * math.pi / 24
            d = 0.0
            while d < 700 and s.sdf(x + math.cos(a) * d, y + math.sin(a) * d) < -20:
                d += 25
            vx, vy = vx + math.cos(a) * d * d, vy + math.sin(a) * d * d
        return math.degrees(math.atan2(vy, vx))

    def cap_voie(s, voie, x, y, rouge=False):
        """Cap d'une tour : le long de sa voie, vers l'ennemi."""
        ln = s.LANES[voie]
        i = min(range(len(ln) - 1), key=lambda i: seg(x, y, ln[i], ln[i + 1]))
        a, b = ln[i], ln[i + 1]
        return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) + (180 if rouge else 0)

    def sur_escalier(s, x, y):
        for e in s.STAIRS:
            if seg(x, y, e["p"], e["q"]) < e["run"] * 1.05 and (x - e["p"][0]) * e["n"][0] + (y - e["p"][1]) * e["n"][1] > -40:
                return True
        return any(math.hypot(x - a, y - b) < r + n * s.TREAD + 60 for a, b, r, n in s.SPAWNS)

    SPAWNS = []                     # (x, y, rayon du disque, nombre de marches)
