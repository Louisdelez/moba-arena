"""Pose le decor et les acteurs d'une carte a partir de son plan : python Art/decor_carte.py val|pont|cratere|ile

Ecrit Saved/Art/_decor_<NOM>.json (lu par Scripts/cartes.py dans Unreal), la grille des murs Content/Moba/Donnees/murs<NOM>.bin
et une vue de controle Saved/Art/preview/decor_<NOM>.png. Pur numpy : ni Blender ni carte graphique.
"""
import glob
import importlib
import json
import math
import os
import random
import struct
import sys

import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(ICI)
sys.path[:0] = [ICI, os.path.join(RACINE, "Scripts")]
import terrain as T
from plans.commun import poly_sdf, seg

ART = T.SORTIE


def boites():
    """Dimensions de chaque piece, lues dans son maillage : (min x y z, max x y z)."""
    f = os.path.join(ART, "_boites.json")
    B = json.load(open(f)) if os.path.exists(f) else {}
    for p in glob.glob(os.path.join(ART, "SM_*.mesh")):
        n, t = os.path.basename(p)[:-5], os.path.getmtime(p)
        if n.startswith("SM_Terrain") or (n in B and B[n][6] == t):
            continue
        with open(p, "rb") as h:
            nv, _ = struct.unpack("<II", h.read(8))
            v = np.frombuffer(h.read(nv * 12), "<f4").reshape(-1, 3)
        B[n] = [float(q) for q in (*v.min(0), *v.max(0))] + [t]
    json.dump(B, open(f, "w"))
    return B


class Decor:
    def __init__(s, P, graine=7):
        s.P, s.r, s.B = P, random.Random(graine), boites()
        with open(os.path.join(ART, "_hauteur_%s.bin" % P.NOM), "rb") as h:
            s.nx, s.ny, s.x0, s.y0, s.st = struct.unpack("<II3f", h.read(20))
            s.Z, s.D, s.Ba, s.Ri = [np.frombuffer(h.read(s.nx * s.ny * 4), "<f4").reshape(s.ny, s.nx) for _ in range(4)]
        s.lots, s.props, s.lampes, s.acteurs, s.absents = {}, [], [], [], set()
        s.feux, s.poteaux, s.uniques, s.batis = [], [], [], []
        if getattr(P, "EMPRISES", None):                     # on entre dans ces batiments, mais rien ne se pose dedans ni devant leurs portes
            X, Y = np.meshgrid(s.x0 + np.arange(s.nx, dtype=np.float32) * s.st, s.y0 + np.arange(s.ny, dtype=np.float32) * s.st)
            for p in P.EMPRISES:
                i0, i1 = [int(np.clip((v - s.x0) / s.st, 0, s.nx)) for v in (min(q[0] for q in p) - 650, max(q[0] for q in p) + 650)]
                j0, j1 = [int(np.clip((v - s.y0) / s.st, 0, s.ny)) for v in (min(q[1] for q in p) - 650, max(q[1] for q in p) + 650)]
                k = np.s_[j0:j1, i0:i1]
                D = s.D.copy() if not s.D.flags.writeable else s.D
                D[k] = np.maximum(D[k], -T.poly(p, X[k], Y[k]))
                s.D = D

    # ------------------------------------------------------------ lecture du terrain
    def lit(s, A, x, y):
        u, v = min(max((x - s.x0) / s.st, 0), s.nx - 1.001), min(max((y - s.y0) / s.st, 0), s.ny - 1.001)
        i, j = int(u), int(v)
        u, v = u - i, v - j
        return float((A[j, i] * (1 - u) + A[j, i + 1] * u) * (1 - v) + (A[j + 1, i] * (1 - u) + A[j + 1, i + 1] * u) * v)

    def h(s, x, y):
        return s.lit(s.Z, x, y)

    def d(s, x, y):
        return s.lit(s.D, x, y)

    def base(s, x, y):
        return s.lit(s.Ba, x, y)

    def riv(s, x, y):
        return s.lit(s.Ri, x, y) if s.P.RIVER else 1e4

    def grad(s, x, y, e=34):
        gx, gy = s.d(x + e, y) - s.d(x - e, y), s.d(x, y + e) - s.d(x, y - e)
        g = math.hypot(gx, gy) or 1
        return gx / g, gy / g

    def glisse(s, x, y, voulu):
        for _ in range(12):
            q = voulu - s.d(x, y)
            if abs(q) < 3:
                break
            gx, gy = s.grad(x, y)
            q = max(-60, min(60, q))
            x, y = x + gx * q, y + gy * q
        return x, y

    def sol(s, x, y):
        """Hauteur du passage au pied d'un mur."""
        gx, gy = s.grad(x, y)
        return s.h(x - gx * 44, y - gy * 44)

    # ------------------------------------------------------------ pose
    def a(s, m):
        """La piece existe ? Sinon la premiere de remplacement."""
        for n in (m if isinstance(m, (list, tuple)) else (m,)):
            if n in s.B:
                return n
        s.absents.add(m if isinstance(m, str) else m[0])
        return None

    def add(s, m, x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None, pitch=0.0, roll=0.0, mat=None):
        m = s.a(m)
        if m:
            s.lots.setdefault(m + "|" + (mat or ""), []).append([round(float(q), 3) for q in (x, y, z, yaw, pitch, roll, sx, sx if sy is None else sy, sx if sz is None else sz)])

    def put(s, m, x, y, z, k, yaw=None, tilt=0.0, mat=None):
        r = s.r
        s.add(m, x, y, z, r.uniform(0, 360) if yaw is None else yaw, k, k, k * r.uniform(.92, 1.1), r.uniform(-tilt, tilt), r.uniform(-tilt, tilt), mat)

    def prop(s, m, x, y, z, yaw=0.0, k=1.0, mat=None, sc=None):
        m = s.a(m)
        if m:
            s.props.append(dict(m=m, x=round(x, 2), y=round(y, 2), z=round(z, 2), yaw=round(yaw, 2), s=sc or [k, k, k], mat=mat))

    def lampe(s, x, y, z, c, cd=11.0, rayon=620, nom="Lueur"):
        s.lampes.append([round(q, 1) for q in (x, y, z)] + [*c, cd, rayon, nom])

    def acteur(s, t, **k):
        s.acteurs.append(dict(t=t, **k))

    # ------------------------------------------------------------ outils
    def regulier(s, poly, pas, ferme=True):
        P = list(poly) + ([poly[0]] if ferme else [])
        D = [0.0]
        for a, b in zip(P, P[1:]):
            D.append(D[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
        n, out, i = max(3 if ferme else 1, int(round(D[-1] / pas))), [], 0
        for k in range(n + (0 if ferme else 1)):
            t = D[-1] * k / n
            while i < len(D) - 2 and D[i + 1] < t:
                i += 1
            u = (t - D[i]) / ((D[i + 1] - D[i]) or 1)
            out.append((P[i][0] + (P[i + 1][0] - P[i][0]) * u, P[i][1] + (P[i + 1][1] - P[i][1]) * u))
        return out

    def bruit(s, x, y, e, g=0.0):
        """Bruit lisse de 0 a 1, pour alterner les ambiances par pans."""
        def h(i, j):
            return (math.sin(i * 127.1 + j * 311.7 + g * 17.3) * 43758.5453) % 1.0
        u, v = x / e + g, y / e - g
        i, j = math.floor(u), math.floor(v)
        u, v = u - i, v - j
        u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
        return (h(i, j) * (1 - u) + h(i + 1, j) * u) * (1 - v) + (h(i, j + 1) * (1 - u) + h(i + 1, j + 1) * u) * v

    def cote(s, x, y):
        """-1 au fond du camp bleu, +1 au fond du camp rouge."""
        A = s.P.AXE
        return (x * A[0] + y * A[1]) / 9000.0

    def equipe(s, x, y):
        return "Bleu" if s.cote(x, y) < 0 else "Rouge"

    def sommet(s, m):
        return s.B[m][5] if m in s.B else 0.0

    def largeur(s, m):
        return s.B[m][4] - s.B[m][1] if m in s.B else 200.0

    def pilier(s, x, y, grand=False, froid=False):
        gx, gy = s.grad(x, y)
        z, b = s.h(x - gx * 40, y - gy * 40) - 2, s.base(x - gx * 60, y - gy * 60) > .5
        k = 1.18 if grand else 1.0
        eq = s.equipe(x, y)
        s.add("SM_PilierT" if b else "SM_PilierF", x, y, z, math.degrees(math.atan2(-gy, -gx)), k, mat="MI_PilierT_" + eq if b else None)
        s.add("SM_Flamme", x, y, z + 122 * k, 0, k, mat="MI_Flamme_" + eq if b else ("MI_Flamme_Bleu" if froid else None))
        s.feux.append((x - gx * 30, y - gy * 30, z + 205, eq if b else ("Bleu" if froid else ""), grand))
        s.poteaux.append((x, y))

    def libre(s, x, y, marge=0.0):
        """Vrai loin des batiments, des escaliers et des disques d'apparition."""
        return all(math.hypot(x - a, y - b) > c + marge for a, b, c in s.batis) and not s.P.sur_escalier(x, y)

    # ------------------------------------------------------------ regles du jeu
    def jeu(s):
        P = s.P
        for i, pts in enumerate(P.ROUTES):
            s.acteur("voie", id=i, pts=[[round(x, 1), round(y, 1)] for x, y in pts])
        for i, (x, y, ex, ey, an) in enumerate(P.BRUSHES):
            s.acteur("herbe", id=i, x=x, y=y, z=s.h(x, y), ex=ex, ey=ey, yaw=an)
        for t, x, y, n, premier, encore, bonus in P.CAMPS:
            s.acteur("camp", type=t, x=x, y=y, z=s.h(x, y), n=n, premier=premier, encore=encore, bonus=bonus, fin=getattr(P, "DEPARTS", {}).get(t, 0), yaw=P.cap_camp(x, y))
        for eq, kind, voie, rang, x, y, cap in P.STRUCTURES:
            z, b = s.h(x, y), eq == "bleu"
            E = "Bleu" if b else "Rouge"
            s.acteur("batiment", eq=eq, type=kind, voie=voie, rang=rang, x=x, y=y, z=z + 200, yaw=cap)
            s.prop("SM_PadN" if kind == "nexus" else "SM_Pad", x, y, z + 1, cap + (0 if kind == "nexus" else 22), .98 if kind == "nexus" else 1.16, "MI_%s_%s" % ("PadN" if kind == "nexus" else "Pad", E))
            if kind in P.DAIS and P.DAIS[kind][2] > 0:
                s.prop("SM_EstradeN" if kind == "nexus" else "SM_EstradeT", x, y, z - P.DAIS[kind][2], cap, 1.0, "MI_%s_%s" % ("EstradeN" if kind == "nexus" else "EstradeT", E))
            s.batis.append((x, y, P.DAIS.get(kind, (262, 334, 0))[1] + 20))
            s.lampe(x, y, z + (330 if kind == "turret" else 210), (90, 160, 255) if b else (255, 86, 70), 9 if kind == "nexus" else 6, 900 if kind == "nexus" else 600)
        for x, y, soin, premier, retour, forme in getattr(P, "SOINS", []):
            s.acteur("soin", x=x, y=y, z=s.h(x, y), soin=soin, premier=premier, retour=retour, forme=forme)
        for rang, x, y, nom, eq, cap in getattr(P, "POINTS", []):
            s.acteur("point", rang=rang, nom=nom, eq=eq, x=x, y=y, z=s.h(x, y), yaw=cap)
            s.batis.append((x, y, 330))
        for x, y in getattr(P, "VITESSES", []):
            s.acteur("vitesse", x=x, y=y, z=s.h(x, y) + 2)
        x, y = P.FOUNTAIN
        s.acteur("depart", x=x * .96, y=y * .96, z=s.h(x, y) + 130)

    def disque(s, x, y, cap, eq, k=1.2, boutique=None, marche=("SM_K_Marche%d", 4)):
        """Point d'apparition : le socle, sa tourelle, les marches en arc et la petite boutique contre le mur."""
        P, E = s.P, "Bleu" if eq == "bleu" else "Rouge"
        R, n = next((a[2], a[3]) for a in P.SPAWNS if math.hypot(a[0] - x, a[1] - y) < 5)
        s.acteur("fontaine", eq=eq, x=x, y=y, z=P.SPAWN_Z - 5, yaw=cap, k=k)
        s.batis.append((x, y, R + n * P.TREAD + 60))
        teinte = (96, 160, 255) if eq == "bleu" else (255, 92, 64)
        s.lampe(x, y, P.SPAWN_Z + 270, teinte, 7, 900)
        hm = (P.SPAWN_Z - P.BASE_Z) / max(1, n)
        for i in range(n):
            rr, z = R + (i + .5) * P.TREAD, P.SPAWN_Z - (i + .5) * hm
            nb = int(round(2 * math.pi * rr / 200))
            for j in range(nb):
                a = 2 * math.pi * (j + (i % 2) * .5) / nb
                px, py = x + math.cos(a) * rr, y + math.sin(a) * rr
                if s.d(px, py) > 46:
                    continue
                s.marche(px, py, z, math.degrees(a), 2 * math.pi * rr / nb, marche)
        for q in (-52, 52):
            a = math.radians(cap + q)
            s.lampe(x + math.cos(a) * (R + 260), y + math.sin(a) * (R + 260), P.SPAWN_Z - 30, teinte, 5, 520)
        if boutique:                                         # (angle depuis la sortie, distance, echelle)
            a = math.radians(cap + boutique[0])
            bx, by = x + math.cos(a) * boutique[1], y + math.sin(a) * boutique[1]
            s.acteur("boutique", eq=eq, x=bx, y=by, z=P.SPAWN_Z, yaw=math.degrees(a) + 180, k=boutique[2])
            s.batis.append((bx, by, 170))

    def marche(s, x, y, z, yaw, w, nom=("SM_K_Marche%d", 4), usure=1.0):
        r, m = s.r, nom[0] % s.r.randrange(nom[1])
        q = s.a(m)
        if not q:
            m = "SM_MarcheS%d" % r.randrange(4)
        L = s.largeur(m)
        t = 0.0 if m.startswith("SM_MarcheS") else s.sommet(m)
        s.add(m, x + r.uniform(-2, 2) * usure, y + r.uniform(-2, 2) * usure, z - t + r.uniform(-1.6, 1.6) * usure, yaw + r.uniform(-1.2, 1.2) * usure, 1.0 if L > 150 else 1.05, w / L * (1 if r.random() < .5 else -1), 1.0, r.uniform(-.9, .9) * usure, r.uniform(-.9, .9) * usure)

    def escaliers(s, nom=("SM_K_Marche%d", 4), feu=True):
        """Marches droites, larges, identiques des deux cotes ; un feu a chaque coin."""
        for e in s.P.STAIRS:
            (px, py), (qx, qy), (nx, ny) = e["p"], e["q"], e["n"]
            L = math.hypot(qx - px, qy - py)
            tx, ty = (qx - px) / L, (qy - py) / L
            hm = (e["hi"] - e["lo"]) / e["steps"]
            for k in range(e["steps"]):
                o = (k + .5) * s.P.TREAD
                a, b = -34.0, L + 34.0                       # rentre un peu dans les murs
                n = max(1, int(round((b - a) / 200)))
                w = (b - a) / n
                for i in range(n):
                    u = a + (i + .5) * w + ((k % 2) - .5) * w * .34
                    x, y = px + tx * u + nx * o, py + ty * u + ny * o
                    if s.d(x, y) > 74:
                        continue
                    s.marche(x, y, e["hi"] - (k + .5) * hm, math.degrees(math.atan2(ny, nx)), w * 1.01, nom)
            if feu:
                for x, y in ((px, py), (qx, qy)):
                    for off in (-60, e["run"] + 60):
                        a, b = s.glisse(x + nx * off, y + ny * off, 18)
                        if math.hypot(a - x - nx * off, b - y - ny * off) < 210 and all(math.hypot(a - u, b - v) > 200 for u, v in s.poteaux):
                            s.pilier(a, b, True)

    def bords(s, poly, pas, ecart=26):
        """Decoupe un contour en travees : milieu, normale vers le mur, cap, longueur."""
        Q = [s.glisse(x, y, ecart) for x, y in s.regulier(poly, pas)]
        out = []
        for k in range(len(Q)):
            (ax, ay), (bx, by) = Q[k], Q[(k + 1) % len(Q)]
            mx, my, L = (ax + bx) / 2, (ay + by) / 2, math.hypot(bx - ax, by - ay)
            if L < 8:
                continue
            gx, gy = s.grad(mx, my)
            nx, ny = (by - ay) / L, -(bx - ax) / L           # normale de la corde, tournee vers le mur
            if nx * gx + ny * gy < 0:
                nx, ny = -nx, -ny
            out.append(dict(k=k, a=(ax, ay), b=(bx, by), x=mx, y=my, g=(nx, ny), cap=math.degrees(math.atan2(-ny, -nx)), L=L, z=s.h(mx - nx * 44, my - ny * 44), base=s.base(mx - nx * 70, my - ny * 70) > .5))
        return out

    def numeros(s, nb=36, ecart=7500):
        """Le jeu ne sait eclaircir que 36 buissons a la fois : sur une grande carte, un meme numero ne revient que loin."""
        pris = []
        for x, y, *_ in s.P.BRUSHES:
            loin = {n: min([math.hypot(x - a, y - b) for a, b, k in pris if k == n] or [1e9]) for n in range(nb)}
            pris.append((x, y, max(range(nb), key=lambda n: (min(loin[n], 3 * ecart), -n))))
        s.pire = min((math.hypot(a[0] - b[0], a[1] - b[1]) for i, a in enumerate(pris) for b in pris[:i] if a[2] == b[2]), default=1e9)
        return [k for _, _, k in pris]

    def herbes(s, nuance="MI_Buisson%d", num=None):
        r = s.r
        for i, (x, y, ex, ey, an) in enumerate(s.P.BRUSHES):
            a = math.radians(an)
            for _ in range(int(ex * ey / 340)):              # rectangle arrondi, comme la zone qui cache vraiment
                u, v = r.uniform(-1, 1), r.uniform(-1, 1)
                q = (u ** 4 + v ** 4) ** .25
                if q > .98:
                    continue
                u, v = u * ex, v * ey
                px, py = x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a)
                if s.d(px, py) < 20:
                    s.put("SM_Haute%d" % r.randrange(3), px, py, s.h(px, py) - 2, r.uniform(.82, 1.12) * (1.04 - .22 * q * q), None, 3, nuance % (num[i] if num else i))

    def salissure(s, voies=(150, 170, 90), bases=(60, 56, 34), neige=False):
        """Voies et bases vecues : terre au pied des murs, gravats, dalles qui se soulevent."""
        r, P = random.Random(2212), s.P

        def zone(x, y):
            if not s.libre(x, y, 60) or s.riv(x, y) < 80:
                return 0
            return 2 if s.base(x, y) > .5 else (1 if P.lane_dist(x, y) < 620 else 0)
        for nom, nb, ecart, dmin, dmax, serre in (("SM_Talus", (voies[0], bases[0]), 180, 4, 52, 0), ("SM_Gravats", (voies[1], bases[1]), 220, 34, 700, 150), ("SM_DalleC", (voies[2], bases[2]), 280, 70, 700, 330)):
            pris, reste, essais = [], [0, *nb], 0
            while (reste[1] > 0 or reste[2] > 0) and essais < 60000:
                essais += 1
                x, y = r.uniform(P.MIN_X, P.MAX_X), r.uniform(P.MIN_Y, P.MAX_Y)
                d = -s.d(x, y)
                if not dmin < d < dmax or (serre and r.random() > .10 + math.exp(-d / serre)) or any(abs(x - a) < ecart and math.hypot(x - a, y - b) < ecart for a, b in pris):
                    continue
                q = zone(x, y)
                if not reste[q]:
                    continue
                reste[q] -= 1
                pris.append((x, y))
                t = r.uniform(.62, 1.06) * (1 if q == 1 else .85)
                if nom == "SM_Talus":
                    gx, gy = s.grad(x, y)
                    s.add("SM_Talus%d" % r.randrange(3), x, y, s.h(x, y) + r.uniform(-1, 3), math.degrees(math.atan2(gy, gx)) + 90 + r.uniform(-16, 16) + r.choice((0, 180)), t * 1.1, t * r.uniform(.8, 1.25), r.uniform(.9, 1.5))
                else:
                    s.add(nom + str(r.randrange(3)), x, y, s.h(x, y) - r.uniform(0, 2.5), r.uniform(0, 360), t, t, r.uniform(.75, 1.0), r.uniform(-1.5, 1.5), r.uniform(-1.5, 1.5))

    def candidats(s, n, dmin, dehors=False):
        """Places tirees au hasard dans les ilots (ou dehors), avec leur marge et la vue qu'elles bouchent."""
        r, P, out = s.r, s.P, []
        for _ in range(n):
            x, y = r.uniform(P.MIN_X - (P.MARGE * .8 if dehors else 0), P.MAX_X + (P.MARGE * .8 if dehors else 0)), r.uniform(P.MIN_Y - (P.MARGE * .8 if dehors else 0), P.MAX_Y + (P.MARGE * .8 if dehors else 0))
            d = s.d(x, y)
            if d > dmin:
                out.append((x, y, d, min(s.d(x, y - q) for q in (120, 240, 360))))
        return out

    def lueurs(s, maxi, ecart=800):
        """Une lumiere au plus par zone parmi les flammes, celles des escaliers d'abord."""
        garde = []
        s.r.shuffle(s.feux)
        s.feux.sort(key=lambda q: not q[4])
        for x, y, z, eq, _ in s.feux:
            if len(garde) < maxi and all((x - a) ** 2 + (y - b) ** 2 > ecart ** 2 for a, b in garde):
                garde.append((x, y))
                s.lampe(x, y, z, {"Bleu": (96, 160, 255), "Rouge": (255, 92, 64), "": (255, 150, 62)}[eq], 11, 620)

    # ------------------------------------------------------------ sorties
    def murs(s):
        """Cases de 50 cm qui arretent la vue."""
        P = s.P
        W, H = int(round((P.MAX_X - P.MIN_X) / 50)), int(round((P.MAX_Y - P.MIN_Y) / 50))
        X, Y = np.meshgrid(P.MIN_X + (np.arange(W) + .5) * 50, P.MIN_Y + (np.arange(H) + .5) * 50)

        def dedans(poly):
            q = np.zeros(X.shape, bool)
            i0, i1 = [int(np.clip((v - P.MIN_X) / 50 + o, 0, W)) for v, o in ((min(p[0] for p in poly), -1), (max(p[0] for p in poly), 2))]
            j0, j1 = [int(np.clip((v - P.MIN_Y) / 50 + o, 0, H)) for v, o in ((min(p[1] for p in poly), -1), (max(p[1] for p in poly), 2))]
            k = np.s_[j0:j1, i0:i1]
            x, y, r = X[k], Y[k], q[k]
            ax, ay = poly[-1]
            for bx, by in poly:
                if ay != by:
                    r ^= ((ay > y) != (by > y)) & (x < (bx - ax) * (y - ay) / (by - ay) + ax)
                ax, ay = bx, by
            return q
        M = ~dedans(P.OUTER)
        for n, p in P.ISLANDS:
            if n not in P.CHASMS and n != "borne":
                M |= dedans(p)
        for p in P.RAMPARTS:
            M |= dedans(p)
        for nom, x, y, cap, _ in getattr(P, "BATIS", []):    # murs des batiments ou l'on entre : une case d'epaisseur, les portes restent libres
            for bx, by, ex, ey, an, _, genre in P.OUVERTS[nom]["boites"]:
                if genre != "m":
                    continue
                a, b = math.radians(cap), math.radians(cap + an)
                u, v = x + bx * math.cos(a) - by * math.sin(a), y + bx * math.sin(a) + by * math.cos(a)
                r = math.hypot(ex, ey) + 60
                k = np.s_[max(0, int((v - r - P.MIN_Y) / 50)):int((v + r - P.MIN_Y) / 50) + 1, max(0, int((u - r - P.MIN_X) / 50)):int((u + r - P.MIN_X) / 50) + 1]
                p, q = (X[k] - u) * math.cos(b) + (Y[k] - v) * math.sin(b), -(X[k] - u) * math.sin(b) + (Y[k] - v) * math.cos(b)
                M[k] |= np.hypot(np.clip(np.abs(p) - ex, 0, None), np.clip(np.abs(q) - ey, 0, None)) < max(1, 26 * (abs(math.cos(b)) + abs(math.sin(b))) - min(ex, ey))      # assez epais pour ne laisser aucun jour
        f = os.path.join(RACINE, "Content", "Moba", "Donnees", "murs%s.bin" % P.NOM)
        M.astype(np.uint8).tofile(f)
        T.log("murs : %d x %d, %d cases pleines" % (W, H, M.sum()))

    def ecrit(s):
        P = s.P
        noms = sorted(os.path.basename(f)[:-5] for f in glob.glob(os.path.join(ART, "SM_Terrain%s*.mesh" % P.NOM)))
        json.dump(dict(nom=P.NOM, style=P.STYLE, terrain=noms, props=s.props, lots=s.lots, lampes=s.lampes, acteurs=s.acteurs,
                       bornes=[P.MIN_X, P.MIN_Y, P.MAX_X, P.MAX_Y], ciel=getattr(P, "CIEL", {})), open(os.path.join(ART, "_decor_%s.json" % P.NOM), "w"))
        n = sum(len(q) for q in s.lots.values())
        T.log("decor : %d pieces en %d lots, %d objets, %d lumieres, %d acteurs ; pieces absentes : %s" % (n, len(s.lots), len(s.props), len(s.lampes), len(s.acteurs), " ".join(sorted(s.absents)) or "aucune"))
        debord = [(m, q[0], q[1]) for m, L in s.lots.items() for q in L if m.startswith(("SM_Tree", "SM_K_Falaise", "SM_Rock")) and s.d(q[0], q[1]) < -10]
        T.log("arbres et rochers dans un passage :", len(debord), debord[:4])

    def controle(s):
        """Vue de dessus : passages, puis chaque piece a sa taille."""
        W = 1600
        k = W / (s.nx - 1)
        j, i = np.meshgrid(np.minimum((np.arange(int(s.ny * k)) / k).astype(int), s.ny - 1), np.minimum((np.arange(W) / k).astype(int), s.nx - 1), indexing="ij")
        D, Ri, Ba = s.D[j, i], s.Ri[j, i], s.Ba[j, i]
        I = np.where((D < 0)[..., None], np.array([.42, .42, .46]), np.array([.12, .15, .14])).astype(np.float32)
        I = np.where(((D < 0) & (Ba > .5))[..., None], np.array([.52, .50, .60]), I)
        if s.P.RIVER:
            I = np.where(((D < 0) & (Ri < 0))[..., None], np.array([.16, .34, .42]), I)
        coul = dict(SM_Tree=(.10, .42, .22), SM_Rock=(.62, .58, .50), SM_Haute=(.25, .75, .35), SM_Flamme=(1, .6, .1), SM_Mur=(.85, .80, .70), SM_K_Mur=(.95, .88, .75), SM_K_Marche=(.90, .85, .95), SM_Rempart=(.75, .65, .55), SM_K_Falaise=(.7, .5, .35))
        px = (s.nx - 1) * s.st / W

        def pt(m, x, y, kx=1.0):
            c = next((v for q, v in sorted(coul.items(), key=lambda q: -len(q[0])) if m.startswith(q)), (.75, .6, .9))
            b = s.B[m]
            ray = max(1.0, min(b[3] - b[0], b[4] - b[1]) * .38 * abs(kx) / px)
            u, v, q = (x - s.x0) / px, (y - s.y0) / px, int(ray) + 1
            yy, xx = np.mgrid[max(0, int(v) - q):min(I.shape[0], int(v) + q + 1), max(0, int(u) - q):min(W, int(u) + q + 1)]
            M = (xx - u) ** 2 + (yy - v) ** 2 <= ray * ray
            I[yy[M], xx[M]] = I[yy[M], xx[M]] * .35 + np.array(c) * .65
        for m, L in s.lots.items():
            for q in L:
                pt(m.split("|")[0], q[0], q[1], q[6])
        for q in s.props:
            pt(q["m"], q["x"], q["y"], q["s"][0])
        for a in s.acteurs:
            if "x" in a and a["t"] != "herbe":
                u, v = int((a["x"] - s.x0) / px), int((a["y"] - s.y0) / px)
                I[max(0, v - 4):v + 5, max(0, u - 4):u + 5] = {"camp": (1, .2, .9), "batiment": (.2, .6, 1) if a.get("eq") == "bleu" else (1, .25, .2)}.get(a["t"], (1, 1, 0))
        T.png("decor_" + s.P.NOM, I, os.path.join(ART, "preview"))


# ================================================================= Val d'Orsombre
def val(s):
    P, r = s.P, s.r
    s.jeu()
    x, y = P.FOUNTAIN
    s.disque(x, y, P.CAP_SPAWN, "bleu", 1.2, (118, 636, .60))
    s.disque(-x, -y, P.CAP_SPAWN + 180, "rouge", 1.2, (118, 636, .60))
    s.escaliers()
    for x, y in P.BORNES:
        s.prop(s.a(("SM_K_MurailleBout", "SM_PilierT")), x, y, s.h(x + 130, y) - 4, 0, .92)
        s.batis.append((x, y, 130))
    # Fosses des grands monstres : couronne de pierres au nord, de racines et d'os au sud
    for nom, x, y, ray in P.FOSSES:
        cap = P.cap_camp(x, y)
        # la couronne repose sur le bord de la cuvette, pas au fond de l'eau
        tour = [s.h(x + math.cos(math.radians(cap + q)) * 640, y + math.sin(math.radians(cap + q)) * 640) for q in range(80, 281, 10)]
        s.prop("SM_K_FosseN" if nom == "silure" else "SM_K_FosseS", x, y, sorted(tour)[len(tour) // 3] - 6, cap + 180, 1.0)
        T.log("fosse", nom, "bord a", int(sorted(tour)[len(tour) // 3]), "de", int(min(tour)), "a", int(max(tour)))
        s.lampe(x, y, s.h(x, y) + 420, (120, 220, 200) if nom == "silure" else (255, 170, 96), 16, 1100, "Fosse")
    for t, x, y, *_ in P.CAMPS:
        if t not in ("vouivre", "silure", "crabe", "vasard", "belier"):
            s.lampe(x, y - 60, s.h(x, y) + 230, dict(gardeau=(120, 170, 255), roncier=(255, 120, 80), crapaud=(150, 235, 180)).get(t, (190, 196, 220)), 13, 720, "Camp")

    # --- Pieces uniques, dans les ilots assez profonds, par paires opposees
    cand = [c for c in s.candidats(26000, 60) if poly_sdf(P.OUTER, c[0], c[1]) < -60 and all(math.hypot(c[0] - a, c[1] - b) > 900 for a, b, *_ in P.SPAWNS)]
    prof = max(c[2] for c in cand)
    T.log("places dans les ilots :", len(cand), "au plus profond", int(prof))
    liste = [("SM_K_Moulin", .80, 300, 620), ("SM_Geant", 1.0, 205, 290), ("SM_Carcasse", .85, 240, 170), ("SM_Arche", .9, 215, 400), ("SM_K_AutelMousse", 1.15, 95, 170), ("SM_Lame", 1.0, 120, 420), ("SM_K_Charrette", 1.0, 150, 150), ("SM_K_Colonne0", 1.0, 70, 260), ("SM_K_Pontet", 1.0, 200, 90), ("SM_Bataille", 1.05, 100, 280), ("SM_Offrandes", 1.2, 85, 170), ("SM_K_Colonne1", 1.15, 70, 140), ("SM_K_Souche", 1.2, 120, 130), ("SM_Chariot", 1.0, 165, 140), ("SM_K_AutelMousse", 1.0, 95, 160), ("SM_Gibet", 1.0, 95, 340), ("SM_K_Colonne0", .9, 70, 240), ("SM_Geant", .85, 180, 250)]
    lueur = {"SM_Geant": (60, (255, 150, 62), 13, 460), "SM_Offrandes": (80, (255, 160, 80), 11, 380), "SM_Lame": (170, (150, 170, 255), 9, 480), "SM_K_AutelMousse": (170, (150, 230, 190), 12, 460), "SM_K_Moulin": (260, (255, 170, 90), 16, 720)}
    for m, k, ray, ht in liste:
        if not s.a(m):
            continue
        for sg in (1, -1):
            ok = [c for c in cand if c[2] > ray * .60 + 30 and c[3] > (30 if ht > 200 else -60) and s.cote(c[0], c[1]) * sg < .04 and all(math.hypot(c[0] - a, c[1] - b) > 700 + ray for a, b, _ in s.uniques)]
            if not ok:
                continue
            c = max(ok, key=lambda c: min([math.hypot(c[0] - a, c[1] - b) for a, b, _ in s.uniques] or [1500]) * .5 - (c[2] - ray) * 2.0 + r.uniform(0, 300))
            z = s.h(c[0], c[1]) - 10
            s.prop(m, c[0], c[1], z, r.uniform(-24, 24) + 90 * (m.startswith("SM_K_") and "Moulin" not in m), k)
            s.uniques.append((c[0], c[1], ray * k))
            if m in lueur:
                h, col, cd, rr = lueur[m]
                s.lampe(c[0], c[1] + ray * .5, z + h, col, cd, rr, "Histoire")

    # --- Bords : remparts des bases, murets des voies, talus rocheux et racines de la jungle
    for nom, poly in [("bord", P.OUTER)] + P.ISLANDS:
        if nom == "borne":
            continue
        T0 = s.bords(poly, 292, 58)
        for t in T0:                                         # bases : rempart continu, plus bas quand il est entre la camera et le passage
            if not t["base"] or any(math.hypot(t["x"] - a["x"], t["y"] - a["y"]) < 150 for a in s.acteurs if a["t"] == "boutique"):
                continue
            m = s.a(("SM_K_Muraille%d" % (t["k"] % 2), "SM_MurB%d" % (t["k"] % 2)))
            s.add(m, t["x"], t["y"], t["z"] - 4, t["cap"], 1.0, t["L"] / s.largeur(m) * 1.015, .62 if t["g"][1] > .35 else .86)
            if t["k"] % 5 == 0 and all(math.hypot(t["a"][0] - u, t["a"][1] - v) > 420 for u, v in s.poteaux):
                s.pilier(*s.glisse(*t["a"], 8))
        for t in s.bords(poly, 196, 24):
            if t["base"]:
                continue
            x, y, (gx, gy) = t["x"], t["y"], t["g"]
            voie, eau = P.lane_dist(x, y) < 1000, s.riv(x - gx * 60, y - gy * 60) < 120
            if any(math.hypot(x - a, y - b) < c + 130 for _, a, b, c in P.FOSSES) and not voie:
                if t["k"] % 2 == 0:                          # falaise autour des fosses, derriere la couronne
                    m = "SM_K_Falaise%d" % r.randrange(3)
                    if s.a(m) and gy < .55:
                        s.add(m, x + gx * 95, y + gy * 95, t["z"] - 12, t["cap"] + r.uniform(-7, 7), .92, 1.05, .70 if gy < 0 else .42)
                continue
            n1, sud = s.bruit(x, y, 900), gy > .35
            dehors_sud = nom == "bord" and sud
            if (voie and n1 > .46) or (dehors_sud and n1 > .30):      # murets
                if t["k"] % 9 == 0 and all(math.hypot(x - u, y - v) > 760 for u, v in s.poteaux):
                    s.pilier(*s.glisse(*t["a"], 14))
                elif r.random() < .90:
                    s.add("SM_Mur%d" % (r.random() < .35), x, y, t["z"] - 3, t["cap"], 1.0, t["L"] / 200 * 1.03, r.uniform(.94, 1.06))
                    if r.random() < .30:
                        a, b = x + gx * 70, y + gy * 70
                        s.put("SM_TreeR%d" % r.randrange(2), a, b, s.h(a, b) - 8, r.uniform(.7, 1.0), None, 6)
                continue
            if voie and gy < -.25 and n1 < .20:              # vieux mur de soutenement
                s.add("SM_Rempart%d" % (r.random() < .42), x, y, t["z"] - 4, t["cap"], 1.0, t["L"] / 200 * 1.03, r.uniform(.95, 1.05))
                continue
            q, k = r.random(), t["L"] / 200
            a, b = x + gx * r.uniform(0, 26), y + gy * r.uniform(0, 26)
            z = s.h(a, b)
            if eau and q < .50:
                s.put(("SM_RockA", "SM_RockB", "SM_RockC")[r.randrange(3) if gy < 0 else 1], a, b, z - 14, r.uniform(1.0, 1.5) * k, None, 7)
            elif q < .30:
                s.put("SM_RockA", a, b, z - 12, r.uniform(.95, 1.45) * k, None, 7)
            elif q < .44:
                s.put("SM_RockB", a, b, z - 6, r.uniform(1.1, 1.7) * k, None, 7)
            elif q < .52 and gy < .1:
                s.put("SM_RockC", a + gx * 30, b + gy * 30, z - 20, r.uniform(.6, .9), None, 6)
            elif q < .68:
                m = s.a(("SM_K_Racines%d" % r.randrange(2), "SM_TreeR0"))
                if m.startswith("SM_K"):
                    s.add(m, x + gx * 10, y + gy * 10, t["z"] - 6, t["cap"] + r.uniform(-12, 12), r.uniform(.7, .95), None, r.uniform(.7, 1.0))
                else:
                    s.put(m, a, b, z - 8, r.uniform(.8, 1.2), None, 6)
            elif q < .84:
                s.put("SM_TreeR%d" % r.randrange(2), a, b, z - 8, r.uniform(.85, 1.25), None, 6)
            else:
                s.put("SM_Champ" + "ABC"[r.randrange(3)], a, b, z - 4, r.uniform(.6, .95), None, 5)
            if r.random() < .45:                             # fougeres au pied
                u = r.uniform(-90, 90)
                a, b = x - gx * r.uniform(6, 40) + gy * u, y - gy * r.uniform(6, 40) - gx * u
                if s.riv(a, b) > 60:
                    s.put("SM_Fern" if r.random() < .6 else "SM_Broad", a, b, s.h(a, b) - 2, r.uniform(.7, 1.15), None, 3, "MI_Herbe_Teal")

    # --- Foret des ilots
    def essence(x, y):
        if r.random() < .14:
            return "SM_TreeT%d" % r.randrange(4)
        return "SM_TreeN%d" % (r.randrange(2) + (2 if r.random() < .5 + s.cote(x, y) * .75 else 0))
    arbres, petits, grille = 0, 0, {}

    def loin(x, y, e):
        i, j = int(x // e), int(y // e)
        if any((x - a) ** 2 + (y - b) ** 2 < e * e for u in (-1, 0, 1) for v in (-1, 0, 1) for a, b in grille.get((i + u, j + v), ())):
            return False
        grille.setdefault((i, j), []).append((x, y))
        return True
    for x, y, d, vue in s.candidats(30000, 60):
        if poly_sdf(P.OUTER, x, y) > 0 or any(math.hypot(x - a, y - b) < c + 40 for a, b, c in s.uniques) or any(math.hypot(x - a, y - b) < c + 190 for _, a, b, c in P.FOSSES):
            continue
        if d > 84 and vue > (25 if d > 170 else -40) and loin(x, y, 205):      # pres d'un bord cache a la camera : arbre plus petit
            arbres += 1
            s.put(essence(x, y), x, y, s.h(x, y) - 14, r.uniform(.74, 1.08) if vue > 25 else r.uniform(.50, .66), None, 4)
        elif d > 66 and petits < 1500 and r.random() < .22:
            petits += 1
            q = r.random()
            m = "SM_TreeR%d" % r.randrange(2) if q < .18 else ("SM_Champ" + "ABC"[r.randrange(3)] if q < .28 else ("SM_RockA" if q < .42 else ("SM_RockC" if q < .47 else ("SM_Fern" if q < .78 else "SM_Broad"))))
            s.put(m, x, y, s.h(x, y) - 6, r.uniform(.65, 1.15), None, 5, "MI_Herbe_Teal" if m in ("SM_Fern", "SM_Broad") else None)
    # Sous-bois : larges feuilles et fougeres serrees, pour que chaque massif soit plein
    grille, bas = {}, 0
    for x, y, d, vue in s.candidats(52000, 34):
        if poly_sdf(P.OUTER, x, y) > 160 or any(math.hypot(x - a, y - b) < c * .8 for a, b, c in s.uniques) or any(math.hypot(x - a, y - b) < c + 60 for _, a, b, c in P.FOSSES) or s.base(x, y) > .5:
            continue
        if loin(x, y, 118):
            bas += 1
            s.put("SM_Broad" if s.bruit(x, y, 520, 31) > .48 else "SM_Fern", x, y, s.h(x, y) - 6, r.uniform(1.35, 2.25), None, 9, "MI_Herbe_Teal")
    T.log("massifs : %d arbres, %d petits, %d plantes basses" % (arbres, petits, bas))
    # Autour de la carte : grands arbres sur les collines du nord, plus bas au sud pour ne rien cacher
    dehors = []
    for x, y, d, _ in s.candidats(16000, 120, True):
        o = poly_sdf(P.OUTER, x, y)
        if not 170 < o < 1750 or any((x - a) ** 2 + (y - b) ** 2 < (430 if o < 700 else 560) ** 2 for a, b in dehors):
            continue
        sud = min(poly_sdf(P.OUTER, x - math.copysign(u, x), y - q) for q in (200, 450, 800) for u in (0, 400)) < 80
        dehors.append((x, y))
        k = r.uniform(.62, .80) if sud else r.uniform(1.15, 1.75)
        if r.random() < .80:
            s.put("SM_TreeN%d" % (r.randrange(2) + (2 if r.random() < .5 + s.cote(x, y) * .6 else 0)), x, y, s.h(x, y) - 20, k, None, 6)
        else:
            s.put("SM_TreeDead" if o > 420 else "SM_TreeT%d" % r.randrange(4), x, y, s.h(x, y) - 20, k * (.7 if o > 420 else 1), None, 6)

    # --- Riviere : galets sur les berges, roseaux en touffes, nenuphars dans les anses, une barque echouee
    n = [0, 0, 0]
    for _ in range(60000):
        x, y = r.uniform(P.MIN_X, P.MAX_X), r.uniform(P.MIN_Y, P.MAX_Y)
        q, d = s.riv(x, y), s.d(x, y)
        if d > -14 or abs(q) > 260 or any(math.hypot(x - a, y - b) < c - 20 for _, a, b, c in P.FOSSES):
            continue
        if -40 < q < 70 and n[0] < 130 and P.lane_dist(x, y) > 330 and s.bruit(x, y, 420, 3) > .45:
            n[0] += 1
            s.put("SM_K_Galet%d" % r.randrange(3), x, y, s.h(x, y) - 5, r.uniform(.6, 1.05), None, 3)
        elif -120 < q < 20 and d > -150 and n[1] < 190 and s.bruit(x, y, 380, 9) > .46:
            n[1] += 1
            s.put("SM_K_Roseau%d" % r.randrange(2), x, y, s.h(x, y) - 4, r.uniform(.75, 1.2), None, 4)
        elif q < -90 and d > -260 and n[2] < 90 and s.bruit(x, y, 460, 21) > .55 and s.h(x, y) < -76:
            n[2] += 1
            s.put("SM_K_Nenuphar%d" % r.randrange(2), x, y, P.EAU_Z, r.uniform(.8, 1.25), None, 0)
    T.log("riviere : galets %d, roseaux %d, nenuphars %d" % tuple(n))
    for sg in (1, -1):
        ok = [c for c in ((r.uniform(-5200, 5200), r.uniform(-5200, 5200)) for _ in range(5000)) if -230 < s.riv(*c) < -40 and -95 < s.d(*c) < -40 and P.lane_dist(*c) > 700 and s.cote(*c) * sg < 0]
        if ok:
            x, y = ok[0]
            gx, gy = s.grad(x, y)
            s.prop("SM_K_Barque", x, y, s.h(x, y) + 4, math.degrees(math.atan2(gy, gx)) + 78, 1.0)
    # --- Touffes et fleurs au pied des murs, brins epars dans les clairieres
    n = 0
    while n < 1500:
        x, y = r.uniform(P.MIN_X, P.MAX_X), r.uniform(P.MIN_Y, P.MAX_Y)
        d = s.d(x, y)
        if d < -8 and (d > -120 or (P.lane_dist(x, y) > 760 and s.bruit(x, y, 700, 5) > .60)) and s.riv(x, y) > 70 and s.base(x, y) < .5 and s.libre(x, y):
            n += 1
            q = r.random()
            s.put("SM_Tuft%d" % r.randrange(3) if q < .74 else ("SM_Fern" if q < .90 else "SM_Flower" + "AB"[r.randrange(2)]), x, y, s.h(x, y) - 1, r.uniform(.8, 1.3), None, 0, "MI_Herbe_Teal" if q < .90 else None)
    s.herbes()
    s.salissure()
    s.lueurs(84)


# ================================================================= Pont de Givrenuit
def pont(s):
    P, r = s.P, s.r
    s.jeu()
    x, y = P.FOUNTAIN
    a, l, k = P.BOUTIQUE
    s.disque(x, y, P.CAP_SPAWN, "bleu", 1.2, (a, l, k))
    s.disque(y, x, P.CAP_SPAWN + 180, "rouge", 1.2, (-a, l, k))
    # --- Brasero sur chaque pilier du pont
    for x, y in P.PILES:
        x, y = s.glisse(x, y, 6)
        gx, gy = s.grad(x, y)
        z = s.sol(x, y)
        cap = math.degrees(math.atan2(-gy, -gx))
        if s.a("SM_K_PileGel"):
            s.add("SM_K_PileGel", x, y, z - 4, cap, 1.0)
            s.add("SM_Flamme", x, y, z + 316, 0, 1.25)
            s.feux.append((x - gx * 40, y - gy * 40, z + 360, "", True))
        else:
            s.pilier(x, y, True)
        s.poteaux.append((x, y))
    # --- Garde-corps continu ; muraille plus haute autour des parvis ; bord casse la ou la vraie carte est effondree
    for t in s.bords(P.OUTER, 296, 30):
        x, y, (gx, gy) = t["x"], t["y"], t["g"]
        if any(math.hypot(x - a["x"], y - a["y"]) < 170 for a in s.acteurs if a["t"] == "boutique"):
            continue
        sud = gy > .35
        rentre = math.hypot(x, y) < 5200 and P.lane_dist(x, y) < 560      # creux du bord : pierre effondree
        m = s.a(("SM_K_ParapetCasse",)) if rentre else None
        m = m or s.a(("SM_K_Parapet%d" % r.choice((0, 1, 0, 1, 2)), "SM_Rempart%d" % r.randrange(2)))
        s.add(m, x, y, t["z"] - 4, t["cap"], 1.0, t["L"] / s.largeur(m) * 1.015, r.uniform(.96, 1.04) * (1.35 if t["base"] and not sud else 1.0))
        if t["base"]:
            if t["k"] % 3 == 0 and all(math.hypot(t["a"][0] - u, t["a"][1] - v) > 560 for u, v in s.poteaux):
                a, b = s.glisse(*t["a"], 26)
                if not sud and t["k"] % 2 == 0 and s.a("SM_K_Banniere0"):
                    s.add("SM_K_Banniere%d" % r.randrange(2), a + gx * 50, b + gy * 50, t["z"] - 6, t["cap"], 1.15, mat="MI_K_Banniere%d_%s" % (r.randrange(2), s.equipe(x, y)))
                    s.poteaux.append((a, b))
                else:
                    s.pilier(a, b, True)
        elif sud and t["k"] % 2 == 0:                        # arches et contreforts sous le pont, vus depuis le sud
            s.add("SM_K_Contrefort", x + gx * 34, y + gy * 34, -34, t["cap"] + 180, 1.0, t["L"] * 2 / 600 * 1.03, 1.0)
    # --- Dalles gravees au milieu de la voie, neige au pied des murs
    A, B = P.LANES[0][0], P.LANES[0][-1]
    n = 13
    for i in range(n):
        u = (i + .5) / n
        x, y = A[0] + (B[0] - A[0]) * u, A[1] + (B[1] - A[1]) * u
        if s.libre(x, y, -40):
            s.add("SM_K_DalleG%d" % (i % 3), x, y, s.h(x, y) - 9, -45 + r.uniform(-3, 3), 1.12, None, 1.0, r.uniform(-1, 1), r.uniform(-1, 1))
    pris, essais = [], 0
    while len(pris) < 120 and essais < 40000:
        essais += 1
        x, y = r.uniform(P.MIN_X, P.MAX_X), r.uniform(P.MIN_Y, P.MAX_Y)
        d = s.d(x, y)
        if -58 < d < -6 and s.libre(x, y, 40) and all(math.hypot(x - a, y - b) > 235 for a, b in pris) and all(math.hypot(x - q[0], y - q[1]) > 330 for q in P.SOINS):
            pris.append((x, y))
            gx, gy = s.grad(x, y)
            s.add("SM_K_Congere%d" % r.randrange(3), x, y, s.h(x, y) - 8, math.degrees(math.atan2(gy, gx)) + r.choice((0, 180)) + r.uniform(-14, 14) + 90, r.uniform(.6, 1.0), None, r.uniform(.6, 1.05))
    # --- Gardiens de pierre, accoudes au pont : derriere au nord, plus bas au sud pour ne rien cacher
    for i, (x, y, bas) in enumerate(((-2250, 620, 40), (620, -2250, 40), (560, 1000, 250), (1000, 560, 250))):
        x, y = s.glisse(x, y, 150)
        gx, gy = s.grad(x, y)
        s.prop("SM_K_Geant%d" % (i % 2), x, y, -bas, math.degrees(math.atan2(-gy, -gx)), 1.15)
        s.uniques.append((x, y, 260))
    for u, v in ((-3300, 200), (200, -3300)):                # chaines tendues vers la montagne
        x, y = s.glisse(u, v, 60)
        gx, gy = s.grad(x, y)
        for j in range(5):
            s.add("SM_K_Chaine", x + gx * (200 + j * 390), y + gy * (200 + j * 390), 40 - 26 * j + 9 * j * j, math.degrees(math.atan2(gy, gx)) + 90, 1.0, pitch=0)
    # --- Montagne des deux bouts : rochers, glace, sapins ; l'abri du marchand derriere la boutique
    for a in [q for q in s.acteurs if q["t"] == "boutique"]:
        q = math.radians(a["yaw"])
        s.prop("SM_K_Forge", a["x"] - math.cos(q) * 330, a["y"] - math.sin(q) * 330, a["z"] + 10, a["yaw"], 1.0)
        s.uniques.append((a["x"] - math.cos(q) * 330, a["y"] - math.sin(q) * 330, 300))
        s.lampe(a["x"] - math.cos(q) * 260, a["y"] - math.sin(q) * 260, a["z"] + 190, (255, 150, 70), 16, 760, "Forge")
    places = []
    for x, y, d, _ in s.candidats(26000, 60, True):
        if abs(x - y) * .7071 < 4700 or s.h(x, y) < -330 or any(math.hypot(x - a, y - b) < c for a, b, c in s.uniques):
            continue
        sud = min(poly_sdf(P.OUTER, x + v, y - q) for q in (200, 480, 800) for v in (0, -300, 300)) < 60
        if any((x - a) ** 2 + (y - b) ** 2 < (330 if d < 900 else 470) ** 2 for a, b in places) or d > 2300:
            continue
        places.append((x, y))
        q, z = r.random(), s.h(x, y)
        if d < 190 or (sud and q < .75):
            m = "SM_K_RocheG%d" % r.randrange(2) if q < .55 else "SM_K_Glacon%d" % r.randrange(3)
            s.put(m, x, y, z - 26, r.uniform(.8, 1.4) * (.7 if sud else 1), None, 6)
        elif q < .70:
            s.put("SM_K_Sapin%d" % r.randrange(3), x, y, z - 18, r.uniform(.42, .56) if sud else r.uniform(.75, 1.2), None, 4)
        elif q < .86:
            s.put("SM_K_RocheG%d" % r.randrange(2), x, y, z - 30, r.uniform(1.4, 2.6) * (.6 if sud else 1), None, 8)
        else:
            s.put("SM_K_Glacon%d" % r.randrange(3), x, y, z - 14, r.uniform(1.0, 1.7) * (.6 if sud else 1), None, 8)
    s.herbes("MI_BuissonG%d")
    s.salissure((40, 90, 60), (24, 40, 30))
    s.lueurs(60, 700)


# ================================================================= Cratere de Verival
def cratere(s):
    P, r = s.P, s.r
    s.jeu()
    x, y = P.FOUNTAIN
    a, l, k = P.BOUTIQUE
    s.disque(x, y, P.CAP_SPAWN, "bleu", 1.05, (a, l, k))
    s.disque(-x, y, P.CAP_SPAWN + 180, "rouge", 1.05, (-a, l, k))
    s.escaliers()
    centre = lambda p: (sum(q[0] for q in p) / len(p), sum(q[1] for q in p) / len(p))
    taille = lambda p: max(math.hypot(q[0] - centre(p)[0], q[1] - centre(p)[1]) for q in p)
    ilots = [(g, p, *centre(p), taille(p)) for g, p in P.ISLANDS]
    # --- L'etoile tombee, au coeur du cratere ; le socle grave des orages ; cristaux partout ou elle a touche
    etoile = min((q for q in ilots if q[0] == "mine"), key=lambda q: math.hypot(q[2], q[3] - 1900))
    s.prop("SM_K_Etoile", 0, etoile[3], s.h(0, etoile[3]) - 30, 90, 1.25)
    s.uniques.append((0, etoile[3], 470))
    s.lampe(0, etoile[3] + 260, s.h(0, etoile[3]) + 300, (150, 130, 255), 34, 1500, "Etoile")
    s.prop("SM_K_Autel", 0, 238, s.h(0, 238) - 37, 0, 1.0)
    s.batis.append((0, 238, 380))
    for rang, x, y, nom, eq, cap in P.POINTS:
        s.prop("SM_K_Autel", x, y, s.h(x, y) - 37, cap, 1.0)
    # --- Gouffres : le Nexus de chaque camp flotte au-dessus du vide
    for g, p, cx, cy, t in ilots:
        if g == "gouffre":
            E = "Bleu" if cx < 0 else "Rouge"
            s.prop("SM_RockC", cx, cy, -250, 0, 2.1)
            s.prop("SM_K_Cristal2" if s.a("SM_K_Cristal2") else "SM_Crystal", cx, cy, 250, 0, 2.0, "MI_K_Cristal2_%s" % E if s.a("SM_K_Cristal2") else None)
            s.lampe(cx, cy, 420, (96, 160, 255) if cx < 0 else (255, 92, 64), 30, 1500, "Nexus")
            for t in s.bords(p, 200, 22):                    # garde-corps cote terrasse, roche cote cratere
                m = "SM_K_Muret%d" % (t["k"] % 2) if t["base"] else "SM_RockA"
                if t["base"]:
                    m = s.a((m, "SM_Mur0"))
                    s.add(m, t["x"], t["y"], t["z"] - 4, t["cap"], 1.0, t["L"] / s.largeur(m) * 1.02, .62)
                elif t["k"] % 2 == 0:
                    s.put(m, t["x"] + t["g"][0] * 40, t["y"] + t["g"][1] * 40, t["z"] - 30, r.uniform(1.0, 1.5), None, 9)
    # --- Pates de maisons et carrieres
    s_petit = lambda *q: [m for m in q if s.a(m)] or ["SM_RockB"]
    for i, (g, p, cx, cy, t) in enumerate(ilots):
        if g == "gouffre" or (cx, cy) == (etoile[2], etoile[3]):
            continue
        mur = s.bords(p, 206, 18)
        for t0 in mur:                                       # tour du pate : muret de brique en ville, rochers en carriere
            x, y, (gx, gy) = t0["x"], t0["y"], t0["g"]
            q = r.random()
            if g == "ville" and q < .74:
                m = s.a(("SM_K_Muret%d" % (r.random() < .4), "SM_Mur%d" % (r.random() < .35)))
                s.add(m, x, y, t0["z"] - 4, t0["cap"], 1.0, t0["L"] / s.largeur(m) * 1.02, r.uniform(.92, 1.05) * (.8 if gy > .35 else 1))
            elif g == "ville" and q < .88:
                s.put(r.choice(s_petit("SM_K_Caisse0", "SM_K_Caisse1")), x + gx * 14, y + gy * 14, t0["z"] - 3, r.uniform(.9, 1.15), t0["cap"] + r.uniform(-20, 20), 2)
            else:
                m = "SM_Rock" + "AAB"[r.randrange(3)]
                s.put(m, x + gx * r.uniform(4, 26), y + gy * r.uniform(4, 26), t0["z"] - 12, r.uniform(1.0, 1.55) * t0["L"] / 200, None, 8)
            if g == "mine" and r.random() < .13:
                s.put("SM_K_Cristal%d" % r.randrange(2), x - gx * 6, y - gy * 6, t0["z"] - 6, r.uniform(.45, .8), None, 12)
                s.feux.append((x - gx * 40, y - gy * 40, t0["z"] + 90, "Bleu", False))
        # coeur du pate : la plus grande piece qui tient, tournee vers la rue du bas
        dedans = [c for c in s.candidats(0, 0)]
        pts = [(cx + r.uniform(-t, t), cy + r.uniform(-t, t)) for _ in range(500)]
        pts = sorted(((x, y, s.d(x, y)) for x, y in pts if s.d(x, y) > 60 and poly_sdf(p, x, y) < 0), key=lambda q: -q[2])
        poses = []
        for x, y, prof in pts:
            if any(math.hypot(x - a, y - b) < c + (190 if g == "ville" else 140) for a, b, c in poses) or len(poses) > 5:
                continue
            vue = min(s.d(x, y - q) for q in (150, 300, 420))
            z = s.h(x, y) - 8
            if g == "ville":
                if prof > 215 and vue > -230:
                    m, k = "SM_K_Maison%d" % r.randrange(4), min(1.0, prof / 290) * r.uniform(.86, .98)
                    s.prop(m, x, y, z, 90 + r.uniform(-16, 16), k)
                    s.lampe(x, y + 250 * k, z + 190, (255, 164, 84), 13, 640, "Maison")
                    poses.append((x, y, 250 * k))
                elif prof > 110:
                    s.prop("SM_K_Tente%d" % r.randrange(2), x, y, z, 90 + r.uniform(-60, 60), r.uniform(.72, .95))
                    poses.append((x, y, 130))
                else:
                    s.put(r.choice(s_petit("SM_K_Caisse0", "SM_K_Caisse1", "SM_Broad")), x, y, z, r.uniform(.8, 1.15), None, 3)
                    poses.append((x, y, 60))
            else:
                q = r.random()
                if prof > 230 and q < .34 and vue > -160:
                    s.prop("SM_K_Grue", x, y, z, r.uniform(20, 160), r.uniform(.78, .95))
                    poses.append((x, y, 200))
                elif prof > 190 and q < .72:
                    cap = r.uniform(-35, 35)
                    for j in (-1, 0, 1):
                        a, b = x - math.sin(math.radians(cap)) * 380 * j * .5, y + math.cos(math.radians(cap)) * 380 * j * .5
                        if s.d(a, b) > 90:
                            s.add("SM_K_Rail", a, b, s.h(a, b) - 6, cap, 1.0, .5)
                    s.prop("SM_K_Wagon", x, y, z + 12, cap, .95)
                    poses.append((x, y, 210))
                elif q < .86:
                    s.put("SM_K_Cristal%d" % r.randrange(3), x, y, z, r.uniform(.7, 1.05), None, 8)
                    s.lampe(x, y + 60, z + 150, (140, 120, 255), 11, 560, "Cristal")
                    poses.append((x, y, 110))
                else:
                    s.put("SM_RockC", x, y, z - 20, r.uniform(.55, .85), None, 8)
                    poses.append((x, y, 120))
        s.uniques += poses
    # --- Bord du cratere : falaise au sud, rempart des terrasses, murets et reverberes au nord
    for t0 in s.bords(P.OUTER, 240, 30):
        x, y, (gx, gy) = t0["x"], t0["y"], t0["g"]
        if any(math.hypot(x - q["x"], y - q["y"]) < 160 for q in s.acteurs if q["t"] == "boutique"):
            continue
        if t0["base"]:
            m = s.a(("SM_K_Muraille%d" % (t0["k"] % 2), "SM_MurB%d" % (t0["k"] % 2)))
            s.add(m, x, y, t0["z"] - 4, t0["cap"], 1.0, t0["L"] / s.largeur(m) * 1.015, .60 if gy > .35 else .86)
            if t0["k"] % 5 == 0:
                s.pilier(*s.glisse(*t0["a"], 8))
        elif y > 1400:                                       # carriere : falaises et rochers
            q = r.random()
            if q < .42:
                s.add("SM_K_Falaise%d" % r.randrange(3), x + gx * 60, y + gy * 60, t0["z"] - 14, t0["cap"] + r.uniform(-7, 7), .82, .86, .34 if gy > .2 else .66)
            else:
                s.put("SM_Rock" + "AAB"[r.randrange(3)], x + gx * 20, y + gy * 20, t0["z"] - 14, r.uniform(1.2, 1.9), None, 8)
        else:
            m = s.a(("SM_K_Muret%d" % (r.random() < .4), "SM_Rempart0"))
            s.add(m, x, y, t0["z"] - 4, t0["cap"], 1.0, t0["L"] / s.largeur(m) * 1.02, r.uniform(1.0, 1.15))
            if t0["k"] % 6 == 0:
                s.add("SM_K_Tuyau", x + gx * 80, y + gy * 80, t0["z"] + 20, t0["cap"], 1.0)
    for ln in P.LANES:                                       # reverberes le long de l'anneau
        for x, y in s.regulier(ln, 1050, False):
            gx, gy = s.grad(x, y)
            a, b = s.glisse(x, y, -26)
            if s.libre(a, b, -30) and all(math.hypot(a - u, b - v) > 420 for u, v in s.poteaux) and math.hypot(a - x, b - y) < 700:
                gx, gy = s.grad(a, b)
                s.add("SM_K_Reverbere", a, b, s.h(a, b) - 3, math.degrees(math.atan2(-gy, -gx)), 1.0)
                s.feux.append((a - gx * 50, b - gy * 50, s.h(a, b) + 260, "", True))
                s.poteaux.append((a, b))
    # --- Dehors : la ville continue au nord, la carriere au sud ; rien qui cache le jeu
    places = []
    for x, y, d, _ in s.candidats(17000, 150, True):
        o = poly_sdf(P.OUTER, x, y)
        if not 230 < o < 2000 or any((x - a) ** 2 + (y - b) ** 2 < (560 if o < 900 else 700) ** 2 for a, b in places):
            continue
        sud = min(poly_sdf(P.OUTER, x - math.copysign(u, x), y - q) for q in (200, 480, 800) for u in (0, 400)) < 80
        places.append((x, y))
        q, z = r.random(), s.h(x, y) - 20
        if sud or y > 2600:
            m = "SM_K_Falaise%d" % r.randrange(3) if q < .22 and not sud else ("SM_RockC" if q < .60 else "SM_K_Cristal%d" % r.randrange(3))
            s.put(m, x, y, z, r.uniform(.6, .9) * (1 if sud else 1.7), None, 6)
        elif q < .46:
            s.put("SM_K_Maison%d" % r.randrange(4), x, y, z, r.uniform(.95, 1.25), 90 + r.choice((0, 0, 90, -90)) + r.uniform(-20, 20), 0)
        elif q < .54:
            s.put("SM_K_Grue", x, y, z, r.uniform(1.0, 1.4), None, 2)
        else:
            s.put("SM_TreeN%d" % r.randrange(4), x, y, z, r.uniform(.9, 1.4), None, 6)
    if s.a("SM_K_Moulin"):                                   # la grande roue domine la tour du nord
        s.prop("SM_K_Moulin", 0, -6150, s.h(0, -6150) - 20, 90, 1.5)
    s.herbes()
    s.salissure((190, 230, 130), (18, 18, 14))
    s.lueurs(62, 760)


# ================================================================= L'Ile Recousue
def ile(s):
    P, r = s.P, s.r
    for i, pts in enumerate(P.ROUTES):
        s.acteur("voie", id=i, pts=[[round(x, 1), round(y, 1)] for x, y in pts])
    num = s.numeros()
    print('buissons : meme numero jamais a moins de', round(s.pire))
    for i, (x, y, ex, ey, an) in enumerate(P.BRUSHES):
        s.acteur("herbe", id=num[i], x=x, y=y, z=s.h(x, y), ex=ex, ey=ey, yaw=an)
    for t, x, y, n, premier, encore, bonus in P.CAMPS:
        s.acteur("camp", type=t, x=x, y=y, z=s.h(x, y), n=n, premier=premier, encore=encore, bonus=bonus, fin=0, yaw=r.uniform(0, 360))
    x, y = P.FOUNTAIN
    s.acteur("depart", x=x, y=y + 1100, z=s.h(x, y + 1100) + 130)
    region = {q[0]: q for q in P.REGIONS}

    # --- Donnees du mode : lues par le jeu (Source/MobaArena/MobaSurvie.cpp)
    L = ["region|%s|%s|%d|%d|%d|%.2f|%.2f|%.2f" % (q[0], q[1], q[2], q[3], q[4], *P.COUL[q[0]]) for q in P.REGIONS]
    L += ["caisse|%d|%d|%d|%d|%s|%d" % (x, y, s.h(x, y) + (2 if q else 0), riche, cle or "-", 1 if q else 0) for x, y, riche, cle, *q in P.CAISSES]
    L += ["marchand|%d|%d|%d|%s" % (x, y, s.h(x, y), cle) for x, y, cle in P.MARCHANDS]
    L += ["source|%d|%d|%d" % (x, y, s.h(x, y)) for x, y in P.FONTAINES]
    L += ["ressort|%d|%d|%d" % (x, y, s.h(x, y)) for x, y in P.PLAQUES]
    L += ["lien|%s|%s" % q for q in P.LIENS]
    open(os.path.join(RACINE, "Content", "Moba", "Donnees", "ile.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n")

    # --- Batiments ou l'on entre : leurs plans pour le jeu (Source/MobaArena/MobaBati.cpp), puis leur place
    L = []
    for nom, q in sorted(P.OUVERTS.items()):
        L.append("bati|%s|%.0f|%.0f|%.0f|%.0f|%.0f" % (nom, q["coupe"], q["murs"], q["haut"], *q["emprise"]))
        L.append("contour|" + "|".join("%.0f|%.0f" % tuple(p) for p in q["contour"]))
        L += ["piece|%.0f|%.0f|%.0f|%.0f" % tuple(p[1:5]) for p in q["pieces"]]
        L += ["porte|%.0f|%.0f" % tuple(p[:2]) for p in sorted((p for p in q["portes"] if p[4]), key=lambda p: (abs(p[3]), abs(p[1])))]      # la grande porte d'abord
        L += ["butin|%.0f|%.0f" % tuple(p[:2]) for p in q["butin"]]
        L += ["bloc|%.1f|%.1f|%.1f|%.1f|%.1f|%.0f|%s" % tuple(p[:7]) for p in q["boites"] if p[6] != "d"]
    open(os.path.join(RACINE, "Content", "Moba", "Donnees", "batis.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n")
    LANTERNE = dict(noctaine=(255, 196, 120), hautegarde=(150, 190, 255), hoshira=(255, 120, 80), cindrefer=(255, 140, 60), verival=(255, 170, 96), marches=(255, 200, 120))
    for nom, x, y, cap, cle in P.BATIS:
        s.acteur("bati", nom=nom, x=round(x, 1), y=round(y, 1), z=round(s.h(x, y), 2), yaw=round(cap, 2))
        a = math.radians(cap)
        u, v, sort = min(((q[0], q[1], q[3]) for q in P.OUVERTS[nom]["portes"] if q[4]), key=lambda q: (abs(q[2]), abs(q[1])))
        u, v = u + 130 * math.cos(math.radians(sort)), v + 130 * math.sin(math.radians(sort)) + (95 if nom != "Theatre" else 0)
        s.lampe(x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a), s.h(x, y) + 240, LANTERNE[cle], 26 if nom in ("Theatre", "Donjon") else 12, 1300 if nom in ("Theatre", "Donjon") else 680, nom)

    def deco(m, x, y, cap=0.0, k=1.0, sc=None, dz=-8, unique=False, mat=None):
        """Piece posee sur le sol ; celles qu'on ne voit qu'une fois deviennent des objets a part."""
        m = s.a(m)
        if not m:
            return None
        z = min(s.h(x + a, y + b) for a, b in ((0, 0), (120, 0), (-120, 0), (0, 120), (0, -120))) + dz
        sx, sy, sz = sc or (k, k, k)
        if unique:
            s.prop(m, x, y, z, cap, 1.0, mat, [sx, sy, sz])
        else:
            s.add(m, x, y, z, cap, sx, sy, sz, mat=mat)
        return z

    def repete(m, b, pas, k=1.0, haut=1.0, bouts=None):
        """Suite de pieces bout a bout le long de la profondeur d'un bloc."""
        _, _, x, y, w, h, an, _ = b
        c, q = math.cos(math.radians(an)), math.sin(math.radians(an))
        n = max(1, int(round(h / pas)))
        for i in range(n):
            u = -h / 2 + (i + .5) * h / n
            nom = s.a(m[r.randrange(len(m))] if r.random() < .7 else m[0]) or s.a(m)
            if nom:
                deco(nom, x - q * u, y + c * u, an + r.choice((0, 180)) + r.uniform(-1.5, 1.5), sc=(k, h / n / max(60, s.largeur(nom)) * 1.02, k * haut * r.uniform(.95, 1.05)))
        if bouts:
            for u in (-h / 2, h / 2):
                deco(bouts, x - q * u, y + c * u, an, k)

    # --- Batiments de chaque region
    for b in P.BLOCS:
        cle, genre, x, y, w, h, an, rang = b
        if genre == "rempart":
            repete(("SM_K_Enceinte0", "SM_K_Enceinte1", "SM_K_Muraille0"), b, 300, 1.0, 1.0, ("SM_K_EnceinteBout", "SM_K_MurailleBout"))
            for u in (-h / 2, h / 2):
                a = math.radians(an)
                s.feux.append((x - math.sin(a) * u, y + math.cos(a) * u, s.h(x, y) + 420, "Bleu", True))
        elif genre == "mur":
            repete(("SM_K_MurSable0", "SM_K_MurSable1", "SM_Rempart0"), b, 310)
        elif genre == "gradin":
            repete(("SM_K_Gradin0", "SM_K_Gradin1", "SM_K_Falaise0"), b, 400)
        elif genre == "haie":
            repete(("SM_K_Haie", "SM_TreeR0"), b, 300)
        elif genre in ("four", "grandfour"):
            deco((("SM_K_GrandFour",) if genre == "grandfour" else ()) + ("SM_K_FourVerre%d" % (rang % 2), "SM_K_Maison1"), x, y, an, w / (1240 if genre == "grandfour" else 800), unique=True)
            s.lampe(x + math.cos(math.radians(an)) * (w * .5 + 60), y + math.sin(math.radians(an)) * (w * .5 + 60), s.h(x, y) + 170, (255, 140, 50), 20, 900, "Four")
        elif genre == "colonnade":
            deco(("SM_K_Colonnade", "SM_K_Colonne0"), x, y, an, 1.0, unique=False)
        elif genre == "temple":
            deco(("SM_K_TempleNoye", "SM_Arche"), x, y, 90, 1.0, unique=True)
            s.lampe(x, y + 420, s.h(x, y) + 200, (90, 220, 220), 16, 900, "Temple")
        elif genre == "cristal":
            deco("SM_K_Cristal2", x, y, 0, 2.0)
        elif genre == "pierre":
            deco(("SM_K_PierreLevee", "SM_K_Colonne0"), x, y, an, 1.0)
        elif genre == "noeud":
            deco(("SM_K_Noeud", "SM_K_Etoile"), x, y, 90, 1.0, unique=True)
            s.lampe(x, y + 200, s.h(x, y) + 420, (190, 200, 255), 30, 1500, "Noeud")
        elif cle == "marches":
            if w > h * 2:                                    # le train fantome : la voie, la machine, les voitures
                n = max(1, int(round(w / 740)))
                for i in range(n):
                    u = -w / 2 + (i + .5) * w / n
                    a = math.radians(an)
                    deco(("SM_K_Loco", "SM_K_Wagon") if (x > 2600 and i == n - 1) else ("SM_K_Voiture", "SM_K_Wagon"), x + math.cos(a) * u, y + math.sin(a) * u, an + 90, 1.0, sc=(1, w / n / 748, 1), unique=True)
                    for j in (-1, 1):
                        deco("SM_K_Rail", x + math.cos(a) * (u + 185 * j), y + math.sin(a) * (u + 185 * j), an + 90, 1.0, dz=-4)
            else:
                deco(("SM_K_Grange", "SM_K_Moulin"), x, y, an + 90, min(w, h) / 610, unique=True)
        elif cle == "tlaccan":
            if w > 1200:
                deco(("SM_K_Pyramide", "SM_K_Autel"), x, y, 90 + an - 30, w / 1500, unique=True)
                s.lampe(x, y + 120, s.h(x, y) + 900, (120, 255, 150), 34, 1700, "Pyramide")
            else:
                deco(("SM_K_Terrasse", "SM_Rempart0"), x, y, an + (90 if w > h else 0), sc=(min(w, h) / 550, max(w, h) / 750, 1))
        elif cle == "cindrefer":
            if w >= 1000 and h >= 1000:
                deco(("SM_K_HautFourneau", "SM_K_Maison1"), x, y, 90, 1.02, unique=True)
                s.lampe(x, y + 560, s.h(x, y) + 240, (255, 120, 40), 34, 1300, "Fourneau")
            else:
                deco(("SM_K_Halle%d" % (rang % 2), "SM_K_Maison%d" % (rang % 4)), x, y, an + (0 if h > w else 90), sc=(min(w, h) / 715, max(w, h) / 915, 1), unique=True)
        elif cle == "hoshira":
            deco(("SM_K_Hangar%d" % (rang % 2), "SM_K_Maison%d" % (rang % 4)), x, y, an + (180 if rang % 3 == 0 else 0), 1.0, unique=True)
            s.lampe(x + 330, y + 380, s.h(x, y) + 260, (255, 120, 80), 11, 620, "Lanterne")
        elif cle == "hautegarde":
            if w > 1000:
                deco(("SM_K_Donjon", "SM_K_Maison2"), x, y, 90, 1.02, unique=True)
                s.lampe(x, y + 760, s.h(x, y) + 260, (120, 180, 255), 26, 1300, "Donjon")
            else:
                deco(("SM_K_Caserne%d" % (rang % 2), "SM_K_Maison%d" % (rang % 4)), x, y, an + 90, sc=(min(w, h) / 640, max(w, h) / 660, 1), unique=True)
        elif cle == "verival":
            if w < 600 and rang % 7 == 0:
                deco("SM_K_Cristal2", x, y, 0, 2.0)
            else:
                deco("SM_K_Maison%d" % (rang % 4), x, y, 90 + r.uniform(-8, 8), min(w, h) / 520, unique=True)
            s.lampe(x, y + min(w, h) * .55, s.h(x, y) + 190, (255, 170, 96), 11, 620, "Maison")
        else:                                                # Noctaine
            if w > 1300:
                deco(("SM_K_Theatre", "SM_K_Maison2"), x, y, 90, 1.0, unique=True)
                s.lampe(x, y + 620, s.h(x, y) + 260, (220, 150, 255), 34, 1500, "Theatre")
            else:
                deco(("SM_K_Immeuble%d" % (rang % 3), "SM_K_Maison%d" % (rang % 4)), x, y, 90 + an - 14 + 14, min(w, h) / 655, unique=False)
                if rang % 2:
                    s.lampe(x + 60, y + min(w, h) * .6, s.h(x, y) + 210, (255, 196, 120), 11, 640, "Vitrine")

    # --- Coutures : la crete fendue, les points de fil geants, les aiguilles
    for ln in P.COUTURES:
        for i, (x, y) in enumerate(s.regulier(ln, 390, False)[:-1] or ln[:1]):
            pts = s.regulier(ln, 390, False)
            a, b = pts[i], pts[min(i + 1, len(pts) - 1)]
            cap = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) - 90
            mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            deco(("SM_K_Couture%d" % r.randrange(3), "SM_K_Falaise%d" % r.randrange(3)), mx, my, cap, sc=(1.25, 1.05, r.uniform(.95, 1.2)), dz=-20)
            if i % 2 == 0 and s.a("SM_K_Fil"):
                deco("SM_K_Fil", mx, my, cap + 90 + r.uniform(-18, 18), 1.0, dz=-6)
        if r.random() < .45 and s.a("SM_K_Aiguille"):
            x, y = ln[r.choice((0, -1))]
            deco("SM_K_Aiguille", x, y, r.uniform(0, 360), r.uniform(.85, 1.1), unique=True)
            s.lampe(x, y + 60, s.h(x, y) + 260, (190, 200, 255), 9, 620, "Fil")

    # --- Masses naturelles : bosquets, rochers, arbres geants, souches, gouffres
    centre = lambda p: (sum(q[0] for q in p) / len(p), sum(q[1] for q in p) / len(p))
    NOIR = {"batiment", "rempart", "four", "gradin", "ruine", "pierre", "haie", "couture"}
    arbres = 0
    for g, p in P.ISLANDS:
        if g in NOIR:
            continue
        cx, cy = centre(p)
        t = max(math.hypot(a - cx, b - cy) for a, b in p)
        cle = P.region(cx, cy)
        zone = cle[0][0] if cle[1] < 1.15 else ""
        froid, sec, mal, sel = zone == "skarn", zone == "sahrvey", zone == "envers", zone == "selmorne"
        if g == "gouffre":
            for q in s.bords(p, 230, 24):
                s.put("SM_RockA" if r.random() < .6 else "SM_RockB", q["x"] + q["g"][0] * 26, q["y"] + q["g"][1] * 26, q["z"] - 34, r.uniform(1.0, 1.5), None, 10)
            m = s.a(("SM_K_RocFlottant%d" % r.randrange(2), "SM_RockC"))
            s.prop(m, cx, cy, s.h(*p[0]) - 60, r.uniform(0, 360), min(1.3, t / 420))
            s.lampe(cx, cy, s.h(*p[0]) + 60, (200, 90, 255), 18, 1100, "Envers")
            continue
        for q in s.bords(p, 215, 24):                        # le tour de la masse
            x, y, (gx, gy) = q["x"], q["y"], q["g"]
            u, k = r.random(), q["L"] / 200
            a, b = x + gx * r.uniform(4, 30), y + gy * r.uniform(4, 30)
            z = s.h(a, b)
            if froid:
                s.put("SM_K_RocheG%d" % r.randrange(2) if u < .72 else "SM_K_Glacon%d" % r.randrange(2), a, b, z - 22, r.uniform(.75, 1.15) * k, None, 7)
            elif sec:
                s.put("SM_RockB" if u < .5 else "SM_RockA", a, b, z - 14, r.uniform(1.1, 1.7) * k, None, 8)
            elif sel:
                s.put(s.a(("SM_K_Sel%d" % r.randrange(2), "SM_K_Racines0")) if u < .4 else "SM_K_Racines%d" % r.randrange(2), a, b, z - 10, r.uniform(.7, 1.0), q["cap"] + r.uniform(-20, 20), 3)
            elif u < .44 or g == "roche":
                s.put("SM_Rock" + "AAB"[r.randrange(3)], a, b, z - 14, r.uniform(1.0, 1.6) * k, None, 8)
            elif u < .60:
                s.put("SM_K_Racines%d" % r.randrange(2), x + gx * 10, y + gy * 10, q["z"] - 6, r.uniform(.7, .95), q["cap"] + r.uniform(-12, 12), 0)
            elif u < .86:
                s.put("SM_TreeR%d" % r.randrange(2), a, b, z - 8, r.uniform(.85, 1.25), None, 6)
            else:
                s.put("SM_Champ" + "ABC"[r.randrange(3)], a, b, z - 4, r.uniform(.6, .95), None, 5)
            if not froid and not sec and r.random() < .4:
                a, b = x - gx * r.uniform(6, 40), y - gy * r.uniform(6, 40)
                s.put("SM_Fern" if r.random() < .6 else "SM_Broad", a, b, s.h(a, b) - 2, r.uniform(.7, 1.15), None, 3, "MI_Herbe_Teal")
        pris = []
        for _ in range(int(60 + t * t / 5200)):              # le coeur : arbres, et sous-bois serre
            a, q = r.uniform(0, 2 * math.pi), t * math.sqrt(r.random())
            x, y = cx + math.cos(a) * q, cy + math.sin(a) * q
            d = s.d(x, y)
            if d < 60 or any((x - u) ** 2 + (y - v) ** 2 < e * e for u, v, e in pris):
                continue
            vue = min(s.d(x, y - q) for q in (120, 240, 360))
            z = s.h(x, y)
            if g == "arbre" and not pris and d > 190 and s.a("SM_K_ArbreGeant0"):
                s.prop("SM_K_ArbreGeant%d" % r.randrange(2), x, y, z - 20, r.uniform(0, 360), min(1.0, d / 260))
                s.lampe(x, y + 260, z + 260, (130, 255, 180), 11, 800, "Seve")
                pris.append((x, y, 330))
                continue
            nb = sum(1 for q in pris if q[2] == 210)
            grand = d > 84 and (vue > -40 or (nb < 3 and d > 96))
            pris.append((x, y, 210 if grand else 120))
            if grand:
                arbres += 1
                k = r.uniform(.74, 1.1) if vue > 25 else (r.uniform(.52, .68) if vue > -40 else r.uniform(.42, .56))
                if froid:
                    s.put("SM_K_Sapin%d" % r.randrange(3), x, y, z - 16, k * .72, None, 4)
                elif sec:
                    s.put(s.a(("SM_K_Palmier%d" % r.randrange(2), "SM_RockC")), x, y, z - 14, k * .9, None, 5)
                elif mal:
                    s.put("SM_TreeDead", x, y, z - 14, k * .8, None, 6)
                elif sel:
                    s.put("SM_TreeDead" if r.random() < .6 else "SM_K_Souche", x, y, z - 14, k * .8, None, 6)
                elif zone == "orsombre":
                    s.put(s.a(("SM_K_Pommier", "SM_TreeN0")), x, y, z - 14, k, None, 4)
                elif g == "roche":
                    s.put("SM_RockC", x, y, z - 30, k * 1.05, None, 8)
                else:
                    s.put("SM_TreeT%d" % r.randrange(4) if r.random() < .14 else "SM_TreeN%d" % (r.randrange(2) + (2 if s.bruit(x, y, 6200, 4) > .5 else 0)), x, y, z - 14, k, None, 4)
            elif froid:
                s.put("SM_K_Congere%d" % r.randrange(3), x, y, z - 10, r.uniform(.6, .9), None, 3)
            elif sec:
                s.put("SM_RockA", x, y, z - 12, r.uniform(.6, 1.1), None, 6)
            else:
                s.put("SM_Broad" if s.bruit(x, y, 520, 31) > .48 else "SM_Fern", x, y, z - 6, r.uniform(1.3, 2.1), None, 9, "MI_Herbe_Teal")
    T.log("masses : %d arbres" % arbres)

    # --- Cote : falaises et rochers au nord, plus bas au sud ; au-dela, le vide
    for q in s.bords(P.OUTER, 330, 40):
        x, y, (gx, gy) = q["x"], q["y"], q["g"]
        cle = P.region(x, y)[0][0]
        sud = gy > .3
        if q["k"] % 9 == 4:
            deco(("SM_K_Couture%d" % r.randrange(3), "SM_K_Falaise0"), x + gx * 90, y + gy * 90, q["cap"], sc=(1.1, 1.0, .7 if sud else 1.2))
        elif cle == "skarn":
            s.put("SM_K_RocheG%d" % r.randrange(2), x + gx * 60, y + gy * 60, q["z"] - 30, r.uniform(1.1, 1.6) * (.75 if sud else 1.2), None, 6)
        elif r.random() < .5:
            s.add("SM_K_Falaise%d" % r.randrange(3), x + gx * 70, y + gy * 70, q["z"] - 24, q["cap"] + r.uniform(-7, 7), .9, .84, .34 if sud else .8)
        else:
            s.put("SM_Rock" + "AAB"[r.randrange(3)], x + gx * 40, y + gy * 40, q["z"] - 20, r.uniform(1.5, 2.3) * (.8 if sud else 1), None, 8)

    # --- Rues et chemins : lanternes, charrettes, caisses, etals morts, steles ; chaque region a les siens
    PETIT = dict(noctaine=("SM_K_Reverbere", "SM_K_Caisse0", "SM_K_Tente1"), hautegarde=("SM_K_Banniere0", "SM_K_Caisse0", "SM_K_Colonne0"), hoshira=("SM_K_Lanternes", "SM_K_Barque", "SM_K_Caisse0"), cindrefer=("SM_K_Tuyau", "SM_K_Caisse1", "SM_K_Wagon"),
                 sahrvey=("SM_K_Tente0", "SM_K_Palmier0", "SM_K_Colonne1"), tlaccan=("SM_K_Stele", "SM_K_Colonne1", "SM_K_AutelMousse"), verival=("SM_K_Cristal1", "SM_K_Grue", "SM_K_Tente0"), marches=("SM_K_Charrette", "SM_K_Caisse0", "SM_K_Souche"),
                 grom=("SM_K_Grue", "SM_K_Wagon", "SM_K_Caisse0"), selmorne=("SM_K_Pilotis", "SM_K_Barque", "SM_K_Sel0"), lys=("SM_K_Corail0", "SM_K_Corail1", "SM_K_Colonne1"), orsombre=("SM_K_Charrette", "SM_K_Pommier", "SM_K_Moulin"),
                 skarn=("SM_K_PileGel", "SM_K_Glacon1", "SM_K_Sapin0"), ilune=("SM_K_Racines0", "SM_K_AutelMousse", "SM_K_Souche"), envers=("SM_K_Faille", "SM_K_Cristal0", "SM_TreeDead"), noeud=("SM_K_Fil", "SM_Offrandes", "SM_K_Colonne1"))
    occupe = [(q[0], q[1]) for q in P.CAISSES] + [(q[0], q[1]) for q in P.MARCHANDS] + list(P.FONTAINES) + list(P.PLAQUES)
    pris, n = [], 0
    for _ in range(90000):                                   # contre les murs seulement : jamais dans le passage
        if n >= 620:
            break
        x, y = r.uniform(P.MIN_X, P.MAX_X), r.uniform(P.MIN_Y, P.MAX_Y)
        d = s.d(x, y)
        if not -66 < d < -16 or s.riv(x, y) < 120 or P.seuil(x, y, 130):
            continue
        q, u = P.region(x, y)
        if u > 1.05 or any(abs(x - a) < 520 and math.hypot(x - a, y - b) < 520 for a, b in pris) or any(abs(x - a) < 260 and math.hypot(x - a, y - b) < 260 for a, b in occupe):
            continue
        m = s.a(PETIT[q[0]][(0, 0, 0, 1, 1, 2)[r.randrange(6)]])
        if not m or min(s.B[m][3] - s.B[m][0], s.B[m][4] - s.B[m][1]) > 260:
            continue                                         # trop gros pour le bord d'une rue
        n += 1
        pris.append((x, y))
        gx, gy = s.grad(x, y)
        q = 20 if all(abs(x - p[0][0]) > 3400 or poly_sdf(p, x, y) > 90 for p in P.EMPRISES) else -30      # contre une maison, l'objet reste dehors
        s.put(m, x + gx * q, y + gy * q, s.h(x, y) - 5, r.uniform(.85, 1.05), math.degrees(math.atan2(-gy, -gx)) + r.uniform(-14, 14), 1, "MI_K_Banniere0_Bleu" if m == "SM_K_Banniere0" else None)
        if m in ("SM_K_Reverbere", "SM_K_Lanternes", "SM_K_PileGel"):
            s.feux.append((x - gx * 50, y - gy * 50, s.h(x, y) + 260, "", m != "SM_K_PileGel"))
    T.log("objets des regions :", n)

    # --- Riviere : galets, roseaux, nenuphars ; ponts de bois la ou passent les routes
    n = [0, 0, 0]
    for _ in range(150000):
        x, y = r.uniform(P.MIN_X, P.MAX_X), r.uniform(P.MIN_Y, P.MAX_Y)
        q = s.riv(x, y)
        if abs(q) > 260 or s.d(x, y) > -14:
            continue
        if -40 < q < 70 and n[0] < 420 and s.bruit(x, y, 420, 3) > .45:
            n[0] += 1
            s.put("SM_K_Galet%d" % r.randrange(3), x, y, s.h(x, y) - 5, r.uniform(.6, 1.05), None, 3)
        elif -130 < q < 20 and n[1] < 560 and s.bruit(x, y, 380, 9) > .5:
            n[1] += 1
            s.put("SM_K_Roseau%d" % r.randrange(2), x, y, s.h(x, y) - 4, r.uniform(.75, 1.2), None, 4)
    # --- Touffes, fleurs et cailloux dans la campagne
    n = 0
    while n < 9000:
        x, y = r.uniform(P.MIN_X, P.MAX_X), r.uniform(P.MIN_Y, P.MAX_Y)
        d = s.d(x, y)
        if d > -8 or s.riv(x, y) < 70 or s.base(x, y) > .4 or not (d > -130 or s.bruit(x, y, 700, 5) > .60):
            continue
        n += 1
        q, u = P.region(x, y)
        zone, v = q[0] if u < 1 else "", r.random()
        if zone == "skarn":
            s.put("SM_K_Congere%d" % r.randrange(3) if v < .10 else "SM_Gravats%d" % r.randrange(3), x, y, s.h(x, y) - 6, r.uniform(.45, .8), None, 0)
        elif zone in ("sahrvey", "envers", "selmorne"):
            s.put("SM_Gravats%d" % r.randrange(3) if v < .7 else "SM_Tuft%d" % r.randrange(3), x, y, s.h(x, y) - 2, r.uniform(.6, 1.1), None, 0)
        else:
            s.put("SM_Tuft%d" % r.randrange(3) if v < .74 else ("SM_Fern" if v < .88 else "SM_Flower" + "AB"[r.randrange(2)]), x, y, s.h(x, y) - 1, r.uniform(.8, 1.3), None, 0, "MI_Herbe_Teal" if v < .88 else None)
    s.herbes(num=num)
    s.lueurs(170, 1500)


if __name__ == "__main__":
    mod = importlib.import_module("plans." + sys.argv[1])
    s = Decor(mod.P)
    globals()[mod.P.STYLE](s)
    s.murs()
    s.ecrit()
    s.controle()
