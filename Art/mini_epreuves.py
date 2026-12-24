"""Petites cartes de l'Arene et de la Nuee, dessinees d'un seul tenant a partir du vrai terrain (aucune photo, aucun raccord).

Chaque point prend la couleur de ce qui s'y trouve : sol, eau, dalles, rochers, arbres, murs. Un leger relief, des bords nets.
Donnees : UnrealEditor-Cmd ... -run=MobaMonde -genre=<g> -mini=<cote>  ->  Saved/Monde/mini_<g>.sol / .haut / .txt
python Art/mini_epreuves.py 1 10 11 12 13        ->  Saved/Art/T_UI_MiniE<g>.png        (numpy seul)
"""
import math
import os
import sys

sys.dont_write_bytecode = True
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np                                                                     # noqa: E402
from terrain import RACINE, SORTIE, bruit, log, png, sstep                              # noqa: E402

F4 = np.float32
COTE = 25600.


def c(h):
    return np.array([int(h[k:k + 2], 16) / 255 for k in (0, 2, 4)], F4) ** 2.2


def mix(a, b, t):
    return a + (b - a) * np.asarray(t, F4)[..., None]


def flou(a, r):
    """Trois moyennes glissantes : un flou doux de rayon r pixels."""
    a = a.astype(F4)
    n = max(1, int(round(r)))
    for _ in range(3):
        for ax in (0, 1):
            p = np.pad(a, [(n + 1, n) if k == ax else (0, 0) for k in (0, 1)], mode="edge")
            s = np.cumsum(p, ax, dtype=np.float64)
            a = ((s[2 * n + 1:] - s[:-2 * n - 1]) if ax == 0 else (s[:, 2 * n + 1:] - s[:, :-2 * n - 1])).astype(F4) / (2 * n + 1)
    return a


#           sol clair  sol sombre  tache      roche clair roche sombre bord     feuillage  dehors 1   dehors 2
STYLES = {
    10: dict(s1="7E7248", s2="5B5738", ta="6E523A", r1="7E786C", r2="423E38", bo="C9BC94", fe="8E5A2A", f1="14160F", f2="2B2A1C", arbre=290),
    11: dict(s1="B08A54", s2="8E6A3C", ta="7E5C38", r1="947852", r2="50402C", bo="DCC592", fe="4F7638", f1="1C150E", f2="372818", arbre=280),
    12: dict(s1="6A6D4C", s2="4C563F", ta="454434", r1="6E7A62", r2="333D36", bo="C6CFA6", fe="4A7A62", f1="0F1A1A", f2="1D322E", arbre=300),
    13: dict(s1="6E5F62", s2="514649", ta="7A4632", r1="7C7072", r2="362E32", bo="C9A48E", fe="A8562E", f1="150F12", f2="2C2024", arbre=260),
}
# Les neuf places de l'Arene, dans l'ordre du jeu : sol clair, sol sombre, dehors 1, dehors 2, mur
PLACES = [("858070", "625A4A", "141A18", "26302C", "B9B196"), ("7C7868", "565B47", "0F2119", "1C3A2A", "B9B196"), ("A9B4C4", "7F8DA2", "0B1420", "1A2C44", "E6EEF8"),
          ("B08A54", "8A6638", "1E150D", "3A2917", "D9C08C"), ("6E7250", "4E5A42", "0D1C1A", "1A352F", "B6C09A"), ("6C5E62", "4A4246", "1A1014", "2F1E22", "C99C84"),
          ("77709A", "544E72", "15101F", "2A2040", "C4B8E0"), ("86713F", "5E5436", "1A1710", "35301E", "C9B48C"), ("727A44", "525C38", "0F2119", "1C3A2A", "BFC79A")]


class Mini:
    def __init__(s, g):
        s.g = g
        b = os.path.join(RACINE, "Saved", "Monde", "mini_%d" % g)
        d = np.fromfile(b + ".sol", np.uint8)
        s.n = n = int(round(math.sqrt(d.size / 6)))
        s.tui, s.fl, s.eau, s.pave, s.herbe, s.dur = d.reshape(6, n, n)
        s.h = np.fromfile(b + ".haut", F4).reshape(n, n)
        s.pas = COTE / n
        a = ((np.arange(n) + .5) * s.pas - COTE / 2).astype(F4)
        s.X, s.Y = np.meshgrid(a, a)
        s.L = [l.split() for l in open(b + ".txt", encoding="utf-8") if l.strip()]
        s.zones = [tuple(float(v) for v in l[2:]) for l in s.L if l[0] == "zone"]

    def px(s, v):
        return (v + COTE / 2) / s.pas

    def zone(s, x, y, r):
        """Morceau d'image autour d'un point, et la distance a ce point en cm."""
        i, j, k = int(s.px(x)), int(s.px(y)), int(r / s.pas) + 2
        w = np.s_[max(0, j - k):j + k + 1, max(0, i - k):i + k + 1]
        return w, s.X[w] - x, s.Y[w] - y

    def boules(s, H, masque, rayons, nb, seed, garde=None):
        """Domes serres : feuillages ou rochers vus du dessus."""
        g = np.random.default_rng(seed)
        for x, y, r in zip(g.uniform(-COTE / 2, COTE / 2, nb), g.uniform(-COTE / 2, COTE / 2, nb), g.uniform(*rayons, nb)):
            if not masque[min(int(s.px(y)), s.n - 1), min(int(s.px(x)), s.n - 1)]:
                continue
            w, dx, dy = s.zone(x, y, r)
            H[w] = np.maximum(H[w], np.sqrt(np.clip(1 - (dx * dx + dy * dy) / (r * r), 0, 1)) * (.55 + .45 * r / rayons[1]))
        return H

    def relief(s, H, f):
        gy, gx = np.gradient(H)
        return -(gx + gy * 1.25) * f

    def rond(s, G, x, y, r, col, a=1., bord=None, larg=22):
        w, dx, dy = s.zone(x, y, r + larg * 2)
        d = np.hypot(dx, dy)
        G[w] = mix(G[w], col, sstep(r + s.pas, r - s.pas, d) * a)
        if bord is not None:
            G[w] = mix(G[w], bord, sstep(larg / 2 + s.pas, larg / 2 - s.pas * .2, np.abs(d - r)))

    def ombre(s, G, x, y, r, f=.55):
        w, dx, dy = s.zone(x + r * .45, y + r * .55, r * 1.25)
        G[w] *= (1 - f * sstep(r * 1.2, r * .5, np.hypot(dx, dy)))[..., None]

    def boule(s, G, x, y, r, col, seed=0):
        """Un arbre ou un rocher seul : rond, eclaire en haut a gauche, cerne sombre."""
        w, dx, dy = s.zone(x, y, r * 1.2)
        an = np.arctan2(dy, dx)
        R = r * (1 + .045 * np.sin(an * 5 + seed) + .045 * np.sin(an * 8 + seed * 2.3))
        d = np.hypot(dx, dy) / R
        lum = np.clip(.95 - (dx + dy * 1.2) / r * .42, .35, 1.6) * (1 - .5 * sstep(.72, 1., d))
        G[w] = mix(G[w], col * lum[..., None], sstep(1 + s.pas / r, 1 - s.pas / r, d))

    def boite(s, G, x, y, a, b, cap, col, f=1.):
        co, si = math.cos(math.radians(cap)), math.sin(math.radians(cap))
        w, dx, dy = s.zone(x, y, math.hypot(a, b))
        p, q = np.abs(dx * co + dy * si), np.abs(-dx * si + dy * co)
        G[w] = mix(G[w], col, sstep(a + s.pas, a - s.pas, p) * sstep(b + s.pas, b - s.pas, q) * f)

    def eaux(s, G, e, n2, col1="24566C", col2="3F88A0", rive="A9CFCB"):
        """Eau unie, ondes discretes, rive claire."""
        k = sstep(.34, .60, e)
        onde = .5 + .5 * np.sin((s.X * .7 + s.Y) / 130 + n2 * 8)
        G = mix(G, mix(c(col1) * np.ones(G.shape, F4), c(col2), onde * .30 + .25 * (1 - sstep(.6, 1, e))), k * .96)
        return mix(G, c(rive), np.exp(-((e - .46) / .10) ** 2) * .55)

    # ----------------------------------------------------------------- la Nuee : un grand terrain ouvert
    def nuee(s):
        T = STYLES[s.g]
        X, Y, n = s.X, s.Y, s.n
        b1, b2, b3 = bruit(X, Y, 3600, 4, 9), bruit(X, Y, 1100, 3, 10), bruit(X, Y, 420, 3, 12)
        G = mix(c(T["s1"]) * np.ones((n, n, 3), F4), c(T["s2"]), sstep(-.22, .28, b1 + .45 * b2))
        G = mix(G, c(T["ta"]), sstep(.16, .30, b2 + .35 * b3 - .2 * b1) * .50)
        if s.g == 11:                                                      # rides du sable
            G = G * (1 + .055 * np.sin((X * .35 + Y) / 210 + b1 * 13 + b2 * 6))[..., None]
        if s.g == 13:                                                      # fissures de braise
            fi = np.abs(bruit(X, Y, 1900, 4, 31))
            G = mix(G, c("E8702A"), np.exp(-(fi / .011) ** 2) * sstep(.02, .22, bruit(X, Y, 4200, 3, 33)) * .85)
        G = G * (1 + .16 * b3)[..., None]
        G = G * np.clip(1 + s.relief(flou(s.h, 2), .030), .72, 1.32)[..., None]
        # Dalles
        p = flou(s.pave / 255., 1.2)
        jo = np.minimum(np.abs(np.mod(X + 90 * np.floor(Y / 260) * 2.3, 420) - 210) / 210, np.abs(np.mod(Y, 260) - 130) / 130)
        G = mix(G, c("9C9482") * (1 + .25 * b3 - .22 * (jo < .16))[..., None], sstep(.35, .7, p) * .85)
        # Eau
        G = s.eaux(G, flou(s.eau / 255., 1.5), b2, *(("2A5450", "4A8478", "A9C4A8") if s.g == 12 else ("24566C", "3F88A0", "A9CFCB")))
        # Rochers : ceux du terrain, et tout ce qui le ferme autour
        vide = s.dur == 255
        roc = flou((s.dur > 0).astype(F4), 2.2)
        mur = sstep(.42, .58, roc)
        G = G * (1 - .55 * sstep(.05, .5, np.roll(np.roll(flou((s.dur > 0).astype(F4), 5), 6, 0), 5, 1)) * (1 - mur))[..., None]
        H = s.boules(np.zeros((n, n), F4), roc > .3, (170, 420), 9000, 5)
        lum = np.clip(.62 + .42 * H + s.relief(flou(H, 1), 1.9), .22, 1.75)
        Ro = mix(c(T["r2"]) * np.ones((n, n, 3), F4), c(T["r1"]), sstep(.25, .95, H + .5 * b3)) * lum[..., None]
        loin = flou((s.dur > 0).astype(F4), 26)                            # au coeur de la masse, on s'enfonce dans le noir
        nuit = mix(c(T["f1"]) * np.ones((n, n, 3), F4), c(T["f2"]), sstep(-.2, .3, b2)) * np.clip(.55 + .6 * H, .3, 1.4)[..., None]
        Ro = mix(Ro, nuit, np.maximum(sstep(.62, .96, loin), flou(vide.astype(F4), 6)))
        G = mix(G, Ro, mur)
        G = mix(G, c(T["bo"]), np.exp(-((roc - .46) / .13) ** 2) * .62)
        # Ce qui est pose : arbres, puis decor, puis les quatre machines
        libre = roc < .35
        P = []
        for l in s.L:
            if l[0] == "noeud":
                P.append((float(l[3]), float(l[2]), l[1], int(l[4])))
        for y, x, k, v in sorted(P):
            j, i = min(int(s.px(y)), n - 1), min(int(s.px(x)), n - 1)
            if not libre[j, i]:
                continue
            if k.startswith("arbre") or k == "souche":
                r = T["arbre"] * (1.35 if k == "arbre_vieux" else (.55 if k == "souche" else 1)) * (.9 + .2 * (v % 7) / 6)
                s.ombre(G, x, y, r)
                s.boule(G, x, y, r, c(T["fe"]) * (.85 + .35 * (v % 5) / 4), v)
            elif k.startswith(("rocher", "g_", "cristal", "argile")):
                s.ombre(G, x, y, 120)
                s.boule(G, x, y, 130, c(T["r1"]) * 1.15, v)
            elif k == "buisson":
                s.boule(G, x, y, 95, c("4E7A3A"), v)
        for l in s.L:
            if l[0] != "meuble":
                continue
            m, x, y, cap = l[1], float(l[2]), float(l[3]), float(l[4])
            if m.startswith(("SM_E_Faucheuse", "SM_E_Canon", "SM_E_Fontaine", "SM_E_Givrier")):
                s.ombre(G, x, y, 330, .4)
                s.rond(G, x, y, 330, c("6E6552"), 1, c("E8C878"), 70)
                s.rond(G, x, y, 120, c("E8C878"))
            elif m == "SM_E_Gerbe":
                s.ombre(G, x, y, 110)
                s.boule(G, x, y, 125, c("E0B24A"), 3)
            elif "Ruine" in m or "Mur" in m:
                s.ombre(G, x, y, 210)
                s.boite(G, x, y, 230, 60, cap + (90 if "SM_K_M" in m else 0), c("B4AA94"))
            else:
                s.ombre(G, x, y, 90)
                s.boule(G, x, y, 105, c("B4AA94"), 1)
        return G

    # ----------------------------------------------------------------- l'Arene : neuf places fermees
    def bord(s, z):
        """Distance au bord d'une place, positive dedans : les memes formules que Bord() dans MobaEpreuvesSol.cpp."""
        x, y, r, f = np.abs(s.X - z[0]), np.abs(s.Y - z[1]), z[2], int(z[3])
        if f == 1:
            q = r * .62
            a, b = np.maximum(0, x - q), np.maximum(0, y - q)
            return r - q - np.where((a > 0) & (b > 0), np.hypot(a, b), np.maximum(x - q, y - q))
        if f == 2:
            return r - np.maximum(np.maximum(x, y), (x + y) * .7071)
        return r - np.hypot(x, y * (1.22 if f == 3 else 1))

    def arene(s):
        X, Y, n = s.X, s.Y, s.n
        b1, b2, b3 = bruit(X, Y, 1300, 4, 9), bruit(X, Y, 430, 3, 10), bruit(X, Y, 150, 3, 12)
        D = np.stack([np.hypot(X - z[0], Y - z[1]) for z in s.zones])
        pro = np.argmin(D, 0)
        cou = [np.stack([c(p[k]) for p in PLACES])[pro] for k in range(5)]
        d0 = np.take_along_axis(D, pro[None], 0)[0]
        ray = np.array([z[2] for z in s.zones], F4)[pro]
        be = np.take_along_axis(np.stack([s.bord(z) for z in s.zones]), pro[None], 0)[0].astype(F4)
        dedans = be > 0
        m = sstep(-9, 9, be)
        G = mix(cou[0], cou[1], sstep(-.22, .28, b1 + .45 * b2))
        G = G * (1 + .16 * b3 + .08 * b2)[..., None]
        G = G * np.clip(1 + s.relief(flou(s.h, 5), .055), .70, 1.35)[..., None]
        p = flou(s.pave / 255., 4)
        jo = np.minimum(np.abs(np.mod(X + 45 * np.floor(Y / 130) * 2.3, 210) - 105) / 105, np.abs(np.mod(Y, 130) - 65) / 65)
        G = G * (1 - (.20 * (jo < .13) * sstep(.30, .62, p)))[..., None]
        G = s.eaux(G, flou(s.eau / 255., 5), b2)
        vide = flou((s.dur == 255).astype(F4), 5) * (d0 < ray * .95)
        G = mix(G, c("0A0712"), sstep(.35, .6, vide))
        G = mix(G, c("C9B4F0"), np.exp(-((vide - .45) / .14) ** 2) * .6)
        for l in s.L:
            if l[0] == "lave":
                x, y = float(l[2]), float(l[3])
                s.rond(G, x, y, 150, c("C2451A"), 1, c("3A2622"), 46)
                s.rond(G, x, y, 80, c("FFB24A"), .9)
        he = flou((s.herbe > 0).astype(F4), 4)
        G = mix(G, c("3F7A4C") * (1 + 1.3 * b3)[..., None], sstep(.35, .6, he))
        # Dehors : une masse sombre et bosselee, comme sur les autres cartes
        H = s.boules(np.zeros((n, n), F4), be < -150, (90, 220), 26000, 5)
        lum = np.clip(.45 + .60 * H + s.relief(flou(H, 1), 3.0), .12, 1.7)
        F = mix(cou[2], cou[3], sstep(-.2, .3, b2)) * lum[..., None]
        F = F * (1 - .60 * sstep(ray + 350, ray + 1500, d0))[..., None]
        G = G * (1 - .45 * np.exp(-(np.clip(be, 0, None) / 90) ** 2) * m)[..., None]
        G = mix(F, G, m)
        G = mix(G, cou[1] * .35, sstep(-150, -138, be) * sstep(-34, -46, be) * .85)
        G = mix(G, cou[4] * .80, sstep(-46, -34, be) * sstep(12, 0, be) * .95)
        # Gradins et portes
        for l in s.L:
            if l[0] == "meuble" and l[1] == "SM_E_Tribune":
                x, y, cap = float(l[2]), float(l[3]), float(l[4])
                for k in (-80, 0, 80):
                    co, si = math.cos(math.radians(cap)), math.sin(math.radians(cap))
                    s.boite(G, x + co * k, y + si * k, 16, 290, cap, c("A8977A"), .55)
        for l in s.L:
            if l[0] != "meuble":
                continue
            q, x, y, cap = l[1], float(l[2]), float(l[3]), float(l[4])
            j, i = min(max(int(s.px(y)), 0), n - 1), min(max(int(s.px(x)), 0), n - 1)
            if q == "SM_E_Porte":
                s.boite(G, x, y, 90, 230, cap, c("E8C878"))
                s.boite(G, x, y, 90, 150, cap, c("5A3A2C"))
                continue
            if not dedans[j, i] or q.startswith(("SM_E_Tribune", "SM_E_Public", "SM_E_Fosse")):
                continue
            if q.startswith(("SM_K_Nenuphar", "SM_S_Fils")):
                continue
            r = {"SM_E_Metier": 0, "SM_E_Vasque": 60, "SM_K_Lanternes": 60, "SM_E_Gerbe": 85}.get(q, 95)
            if q == "SM_E_Metier":
                s.boite(G, x, y, 200, 520, cap, c("8A6A3C"))
                s.boite(G, x, y, 150, 460, cap, c("E8D9B0"), .8)
                continue
            col = c("E0B24A") if q in ("SM_E_Vasque", "SM_K_Lanternes", "SM_E_Gerbe") else (c("DCEBF8") if "lac" in q or "Gel" in q else c("CDC3AC"))
            s.ombre(G, x, y, r)
            s.boule(G, x, y, r, col, len(q))
        for l in s.L:
            if l[0] == "pilier":
                x, y = float(l[2]), float(l[3])
                s.ombre(G, x, y, 90)
                s.rond(G, x, y, 90, c("D8C8A4"), 1, c("5E5038"), 24)
            elif l[0] == "passe":
                s.rond(G, float(l[2]), float(l[3]), 95, c("4C3C7A"), .9, c("D9CBF4"), 40)
        return G

    def sort(s):
        G = s.arene() if s.g == 1 else s.nuee()
        G = np.clip(G * 1.10, 0, 1) ** (1 / 2.2)
        png("T_UI_MiniE%d" % s.g, np.concatenate([G, np.ones(G.shape[:2] + (1,), F4)], 2))
        log("petite carte %d : %d points" % (s.g, s.n))


if __name__ == "__main__":
    os.makedirs(SORTIE, exist_ok=True)
    for a in sys.argv[1:]:
        Mini(int(a)).sort()
