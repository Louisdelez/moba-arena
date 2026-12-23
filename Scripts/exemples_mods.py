"""Ecrit les mods d'exemple dans Mods\\ : un par sorte de chose qu'un mod peut ajouter.

    python -B Scripts\\exemples_mods.py            tous
    python -B Scripts\\exemples_mods.py carte      un seul
Les images sont peintes ici, avec numpy seulement.
"""
import json
import math
import os
import shutil
import struct
import sys
import zlib

import numpy as np

RACINE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Mods")


def png(nom, A):
    """Image de 0 a 1, en RVB ou RVBA."""
    A = (np.clip(A, 0, 1) * 255 + .5).astype(np.uint8)
    h, l, c = A.shape
    brut = np.concatenate([np.zeros((h, 1), np.uint8), A.reshape(h, -1)], 1).tobytes()
    bloc = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    os.makedirs(os.path.dirname(nom), exist_ok=True)
    with open(nom, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + bloc(b"IHDR", struct.pack(">IIBBBBB", l, h, 8, 6 if c == 4 else 2, 0, 0, 0)) + bloc(b"IDAT", zlib.compress(brut, 9)) + bloc(b"IEND", b""))


def ecrit(mod, chemin, X):
    p = os.path.join(RACINE, mod, chemin)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\r\n") as f:
        f.write(json.dumps(X, ensure_ascii=False, indent=2) + "\n")


# ------------------------------------------------------------------ un petit pinceau
T = 256
Y, X = np.mgrid[0:T, 0:T].astype(np.float32) / T * 2 - 1


def lisse(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def bruit(g, n=6, etire=(1, 1)):
    r = np.random.default_rng(g)
    S = np.zeros((T, T), np.float32)
    amp = 1.0
    for o in range(n):
        k = 3 * 2 ** o
        G = r.random((k + 2, k + 2)).astype(np.float32)
        u, v = (X * .5 + .5) * k * etire[0] % k, (Y * .5 + .5) * k * etire[1] % k
        i, j = u.astype(int), v.astype(int)
        a, b = u - i, v - j
        a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
        S += amp * ((G[j, i] * (1 - a) + G[j, i + 1] * a) * (1 - b) + (G[j + 1, i] * (1 - a) + G[j + 1, i + 1] * a) * b)
        amp *= .5
    return S / (2 - .5 ** (n - 1))


def segment(ax, ay, bx, by, e0, e1=None):
    """Distance signee a un trait qui s'affine."""
    e1 = e0 if e1 is None else e1
    dx, dy = bx - ax, by - ay
    t = np.clip(((X - ax) * dx + (Y - ay) * dy) / (dx * dx + dy * dy), 0, 1)
    return np.hypot(X - ax - t * dx, Y - ay - t * dy) - (e0 + (e1 - e0) * t)


class Toile:
    """Fond sombre, formes eclairees par le haut a gauche, bords peints."""

    def __init__(s, fond, halo, g):
        s.g = g
        N = bruit(g, 6)
        d = np.hypot(X * .95, Y + .05)
        a = np.arctan2(Y, X)
        rais = .5 + .5 * np.sin(a * 9 + 5 * bruit(g + 1, 4))
        L = np.exp(-(d * 1.45) ** 2) * (.62 + .55 * N) + .20 * rais * np.exp(-(d - .55) ** 2 * 5) * N
        s.C = np.array(fond)[None, None] * (.35 + .9 * N[..., None]) + np.array(halo)[None, None] * L[..., None]

    def forme(s, D, clair, sombre, relief=.10, bord=.010, metal=0.0, ombre=.5):
        """D : distance signee, negative dedans."""
        N = bruit(s.g + 7, 6, (1, 1.8))
        D = D + (N - .5) * .022
        h = np.sqrt(np.clip(-D / relief, 0, 1))
        gy, gx = np.gradient(h, 2 / T)
        n = np.stack([-gx * relief * 1.6, -gy * relief * 1.6, np.ones_like(h)], -1)
        n /= np.linalg.norm(n, axis=-1, keepdims=True)
        l = np.clip(n @ (np.array([-.55, -.65, .52]) / 1.0), 0, 1)
        sp = np.clip(n @ (np.array([-.35, -.45, .82]) / 1.0), 0, 1) ** 24
        pas = np.floor((l * .8 + N * .30) * 5) / 5 * .55 + (l * .8 + N * .30) * .45
        col = np.array(sombre)[None, None] * (1 - pas[..., None]) + np.array(clair)[None, None] * pas[..., None] + sp[..., None] * metal
        m = lisse(bord * .6, -bord * .6, D)[..., None]
        o = lisse(.16, 0, np.roll(np.roll(D, 9, 0), 6, 1))[..., None] * ombre
        s.C = s.C * (1 - o * (1 - m))
        trait = lisse(bord * 2.6, bord * .4, np.abs(D))[..., None]
        s.C = s.C * (1 - m) + col * m
        s.C = s.C * (1 - .72 * trait) + np.array(sombre)[None, None] * .18 * trait
        return s

    def lueur(s, D, c, larg=.10, force=1.0, coeur=1.0):
        e = np.exp(-np.clip(D, 0, None) / larg) * force
        k = lisse(.012, -.02, D) * coeur
        s.C = s.C + np.array(c)[None, None] * e[..., None] * .75 + (np.array(c) * .4 + .6)[None, None] * k[..., None]
        return s

    def fini(s):
        N = bruit(s.g + 13, 5, (2.6, 1))
        C = s.C * (.90 + .22 * N[..., None])
        C *= (1 - .55 * lisse(.72, 1.35, np.hypot(X, Y)))[..., None]
        C = C / (1 + np.maximum(C - .75, 0) * .9)
        return np.clip(C, 0, 1) ** (1 / 1.12)


def eclair(pts, e=.05):
    D = np.full((T, T), 9., np.float32)
    n = len(pts) - 1
    for i in range(n):
        D = np.minimum(D, segment(*pts[i], *pts[i + 1], e * (1 - i / n) + .012, e * (1 - (i + 1) / n) + .008))
    return D


OR, BRUN, ACIER, NUIT = (.93, .70, .32), (.17, .085, .03), (.72, .80, .90), (.05, .07, .13)
FOUDRE = (.42, .86, 1.0)


# ------------------------------------------------------------------ 1. un champion
def champion():
    m = "exemple-champion"
    ecrit(m, "mod.json", dict(nom="Exemple : un champion", auteur="Moba Arena", version="1.0", description="Corentine, l’Horlogère des Tempêtes : une mage qui met la foudre en bouteille. À copier pour écrire le vôtre : tout est dans champions/corentine.json."))
    # Passif : une bobine et sa roue
    t = Toile((.03, .05, .09), (.10, .30, .42), 3)
    r = np.hypot(X, Y)
    a = np.arctan2(Y, X)
    dents = r - (.60 + .075 * np.clip(np.sin(a * 12) * 3, -1, 1))
    t.forme(np.maximum(dents, .36 - r), OR, BRUN, .09, metal=.5)
    t.lueur(eclair([(-.30, -.34), (.06, -.10), (-.10, .04), (.28, .36)], .06), FOUDRE, .09, 1.1)
    png(os.path.join(RACINE, m, "champions", "passif.png"), t.fini())
    # A : l'eclair en bouteille
    t = Toile((.03, .04, .09), (.08, .24, .40), 11)
    c, s_ = math.cos(.5), math.sin(.5)
    U, V = X * c + Y * s_, -X * s_ + Y * c
    panse = np.hypot(U, (V - .16) * 1.02) - .47
    col = np.maximum(np.abs(U) - .15, np.abs(V + .42) - .20)
    t.forme(np.minimum(panse, col), (.30, .62, .74), (.02, .08, .14), .22, metal=.55)
    t.lueur(eclair([(-.16, -.18), (.10, .06), (-.04, .16), (.12, .46)], .075), FOUDRE, .11, 1.2)
    t.forme(np.maximum(np.abs(U) - .19, np.abs(V + .66) - .10), (.62, .38, .18), BRUN, .08)
    t.forme(np.maximum(np.abs(U) - .20, np.abs(V + .40) - .035), OR, BRUN, .03, metal=.6)
    png(os.path.join(RACINE, m, "champions", "bouteille.png"), t.fini())
    # Z : la girouette
    t = Toile((.03, .05, .08), (.14, .28, .34), 23)
    t.forme(segment(0, .92, 0, -.52, .045), ACIER, NUIT, .05, metal=.5)
    fl = np.minimum(segment(-.62, -.18, .46, -.18, .035), np.maximum(np.maximum(X - .78, .40 - X), np.abs(Y + .18) - (.78 - X) * .72))
    queue = np.maximum(np.abs(X + .62) - .17, np.abs(Y + .18) - .17 - .35 * (-.45 - X))
    t.forme(np.minimum(fl, queue), OR, BRUN, .07, metal=.5)
    t.forme(np.hypot(X, Y + .60) - .11, OR, BRUN, .11, metal=.7)
    for k, (h, w) in enumerate(((.42, .78), (.60, .60), (.76, .42))):
        t.lueur(np.abs(np.hypot(X, (Y - h) * 3.2) - w) - .012, FOUDRE, .035, .55, .6)
    png(os.path.join(RACINE, m, "champions", "girouette.png"), t.fini())
    # E : saute-ruisseau, une botte et sa trainee
    t = Toile((.03, .04, .08), (.10, .22, .36), 31)
    tige = np.maximum(np.abs(X - .08 + .10 * (Y + .3)) - .21, np.maximum(Y - .32, -.74 - Y))
    pied = np.minimum(segment(.02, .40, .52, .47, .19, .13), segment(.02, .22, .02, .40, .20))
    for k in range(5):
        y = -.42 + k * .23
        t.lueur(segment(-.95 + .06 * (k % 2), y, -.24, y + .03, .006, .022), FOUDRE, .05, .8, .9)
    t.forme(np.minimum(tige, pied), (.52, .33, .20), (.10, .045, .025), .17, metal=.15)
    t.forme(segment(-.15, .60, .66, .62, .045), (.30, .22, .18), (.04, .02, .02), .04)
    for y in (-.62, -.20, .18):
        t.forme(segment(-.13 - .10 * (y + .3), y, .28 - .10 * (y + .3), y + .02, .030), OR, BRUN, .03, metal=.6)
    png(os.path.join(RACINE, m, "champions", "bottes.png"), t.fini())
    # R : le grand orage
    t = Toile((.04, .035, .10), (.16, .16, .44), 47)
    for g, (cx, cy, r_, k) in enumerate(((-.42, -.46, .34, .55), (.36, -.50, .38, .60), (0, -.62, .42, .75), (-.10, -.36, .30, 1.), (.62, -.34, .24, .8))):
        t.forme(np.hypot(X - cx, (Y - cy) * 1.25) - r_ - .06 * bruit(60 + g, 4), tuple(np.array((.42, .44, .66)) * k), (.03, .03, .10), .26, bord=.02)
    t.lueur(eclair([(-.05, -.30), (-.24, .06), (.03, .14), (-.16, .52), (-.02, .60), (-.12, .95)], .085), FOUDRE, .13, 1.2)
    t.lueur(eclair([(.44, -.22), (.32, .10), (.48, .20), (.36, .60)], .045), FOUDRE, .07, .8)
    t.lueur(eclair([(-.56, -.22), (-.62, .10), (-.48, .18), (-.58, .48)], .035), FOUDRE, .06, .7)
    png(os.path.join(RACINE, m, "champions", "orage.png"), t.fini())
    ecrit(m, "champions/corentine.json", {
        "_a_lire": "Les clés qui commencent par _ sont des notes : le jeu ne les lit pas.",
        "nom": "Corentine", "titre": "l’Horlogère des Tempêtes", "role": "Mage",
        "_modele": "Un champion de mod prend le corps, les gestes et les effets d’un champion du jeu, dans la couleur de votre choix.",
        "modele": "Zaia", "couleur": "#6FD8FF",
        "origine": "Les Hauts-Rouages", "conseil": "Touchez trois fois la même cible : la foudre fait le reste.",
        "histoire": "Elle réparait les horloges d’un phare où l’orage tombait à heure fixe. Un soir, la foudre est venue avec onze minutes d’avance. Corentine l’a mise en bouteille pour lui apprendre la ponctualité.",
        "recit": "Le phare des Hauts-Rouages n’éclairait pas la mer : il prévenait l’orage.\nChaque soir à neuf heures, une foudre bien élevée descendait dans le paratonnerre et remontait les horloges de toute la côte. Corentine graissait, réglait, notait.\nLe soir des onze minutes d’avance, trois villages ont brûlé, parce que personne n’avait encore fermé ses volets. Elle a pris une bouteille, un bouchon, et elle a attendu le lendemain sur le toit.\nDepuis, elle marche avec le temps qu’il fera. Quand on lui demande où elle va, elle regarde sa montre.",
        "base": {"pv": 590, "mana": 480, "mana_regen": 8, "attaque": 51, "armure": 22, "resistance": 30, "cadence": 0.64, "vitesse": 335, "portee": 550},
        "par_niveau": {"pv": 98, "mana": 28, "attaque": 3, "armure": 4.4, "resistance": 1.3, "cadence": 0.014},
        "passif": {
            "nom": "Trois tours de clé", "texte": "Vos sorts remontent leur cible. Au troisième, la foudre tombe : 30 dégâts magiques, plus 12 par niveau et 25 % de la puissance, et la cible est étourdie 0,6 seconde.",
            "regles": [{"quand": "sort_touche", "faire": [{"action": "marque", "jusqu_a": 3, "duree": 6, "faire": [
                {"action": "effet", "texte": "foudre", "vers": "cible"},
                {"action": "son", "texte": "Boom", "vers": "cible"},
                {"action": "degats", "valeur": 30, "par_niveau": 12, "puissance": 0.25, "etourdit": 0.6}]}]}]},
        "sorts": [
            {"nom": "Éclair en bouteille", "texte": "Lance une bouteille en ligne droite. Elle éclate sur le premier ennemi et brûle ceux qui l’entourent.", "type": "trait", "recharge": [7, 5], "mana": 55, "portee": 1000, "rayon": 70, "vitesse": 1500, "degats": [75, 235], "puissance": 0.7, "explosion": 210},
            {"nom": "Girouette", "texte": "Plante une girouette pendant 4 secondes : les ennemis proches sont ralentis de 30 % et piqués chaque seconde, les alliés vont plus vite.", "type": "sol", "recharge": [16, 12], "mana": 70, "portee": 850, "rayon": 280, "delai": 0.35, "degats": [30, 90], "puissance": 0.2,
             "faire": [{"action": "zone", "vers": "point", "rayon": 280, "duree": 4, "periode": 1,
                        "faire": [{"action": "degats", "valeur": [18, 58], "puissance": 0.12, "ralentit": 0.3, "ralentit_duree": 1.1}],
                        "allies": [{"action": "vitesse", "vers": "cible", "valeur": 0.2, "duree": 1.1}]}]},
            {"nom": "Saute-ruisseau", "texte": "Une enjambée de foudre : vous foncez, puis un bouclier vous couvre 2,5 secondes.", "type": "ruee", "recharge": [20, 14], "mana": 60, "portee": 480, "rayon": 130, "vitesse": 1700, "degats": [50, 170], "puissance": 0.4,
             "faire": [{"action": "bouclier", "vers": "soi", "valeur": [60, 200], "puissance": 0.35, "duree": 2.5}]},
            {"nom": "Le grand orage", "texte": "Après une seconde, l’orage s’abat sur une large zone, puis y revient quatre fois.", "type": "sol", "recharge": [120, 80], "mana": 100, "portee": 1100, "rayon": 420, "delai": 1.0, "degats": [150, 400], "puissance": 0.6, "ralentit": 0.4, "ralentit_duree": 1.5,
             "faire": [{"action": "annonce", "texte": "L’orage est à l’heure"},
                       {"action": "attends", "duree": 1.6, "faire": [{"action": "zone", "vers": "point", "rayon": 420, "duree": 3, "periode": 0.75, "faire": [{"action": "effet", "texte": "foudre", "vers": "cible"}, {"action": "degats", "valeur": [35, 85], "puissance": 0.18}]}]}]}],
        "depart": "Anneau d’apprenti",
        "objets": ["Grimoire d’échos", "Bottes de sorcier", "Écho du chœur vide", "Sceptre lunaire", "Coiffe de l’archimage", "Bâton de l’Envers"],
        "images": {"passif": "passif.png", "sorts": ["bouteille.png", "girouette.png", "bottes.png", "orage.png"],
                   "_autres": "« affiche » (1920 × 1080), « carte » (432 × 704) et « portrait » (256 × 256) remplacent celles du modèle."}})


# ------------------------------------------------------------------ 2. des objets et une voie de runes
def objets():
    m = "exemple-objets-et-runes"
    ecrit(m, "mod.json", dict(nom="Exemple : objets et runes", auteur="Moba Arena", version="1.0", description="Quatre objets (un actif, un effet à l’impact, un consommable, une base) et une voie de runes entière, la Voie du Sel."))
    t = Toile((.07, .035, .03), (.38, .15, .07), 71)      # lanterne
    t.forme(np.abs(np.hypot(X, Y + .66) - .17) - .035, OR, BRUN, .03, metal=.6)
    t.forme(np.maximum(np.abs(X) - .34 + .30 * np.clip(-.30 - Y, 0, 1), np.abs(Y + .38) - .12), OR, BRUN, .09, metal=.5)
    t.lueur(np.maximum(np.abs(X) - .30, np.abs(Y - .12) - .38), (1., .52, .16), .16, 1.0, .35)
    t.lueur(np.hypot(X * 1.5, (Y - .20) * .9 + .12 * np.abs(X)) - .16, (1., .72, .30), .13, 1.2)
    for x in (-.31, 0, .31):
        t.forme(segment(x, -.28, x * 1.05, .54, .028), OR, BRUN, .03, metal=.5)
    t.forme(np.maximum(np.abs(X) - .40, np.abs(Y - .60) - .09), OR, BRUN, .08, metal=.5)
    png(os.path.join(RACINE, m, "objets", "lanterne.png"), t.fini())
    t = Toile((.04, .05, .08), (.20, .26, .36), 83)      # crochet
    c, s_ = math.cos(.65), math.sin(.65)
    U, V = X * c + Y * s_, -X * s_ + Y * c
    an = np.arctan2(V + .20, U)
    croc = np.maximum(np.abs(np.hypot(U, V + .20) - .40) - .095 * (1 - .28 * np.clip(an + 2.2, 0, 3)), np.where((V > -.08) & (U < .30), .2, -9))
    t.forme(croc, ACIER, NUIT, .10, metal=.75)
    t.forme(segment(.40, -.16, .22, .86, .075), (.50, .30, .16), BRUN, .07)
    for v in (.12, .34, .56):
        t.forme(segment(.40 - .176 * (v + .16) - .09, v, .40 - .176 * (v + .16) + .09, v + .03, .026), (.80, .72, .58), (.16, .12, .08), .03)
    png(os.path.join(RACINE, m, "objets", "crochet.png"), t.fini())
    t = Toile((.03, .06, .06), (.10, .32, .30), 97)      # galet de sel
    p = np.maximum.reduce([np.abs(X * .80 + Y * .60) - .42, np.abs(X * .30 - Y * .95) - .46, np.abs(X * .98 + Y * .10) - .50, np.abs(Y) - .56])
    t.forme(p, (.86, .95, .96), (.16, .30, .36), .30, metal=.35)
    t.lueur(np.abs(p + .20) - .006, (.45, .95, .92), .05, .45, .4)
    png(os.path.join(RACINE, m, "objets", "sel.png"), t.fini())
    ecrit(m, "objets/objets.json", [
        {"nom": "Pierre à sel", "texte": "", "image": "sel.png", "prix": 450, "rang": "base", "stats": {"pv": 120, "hate": 5}},
        {"nom": "Lanterne du passeur", "image": "lanterne.png", "prix": 2600, "rang": "majeur", "composants": ["Pierre à sel", "Grimoire d’échos"],
         "texte": "Actif — Rappel des braises : soigne et accélère les alliés autour de vous, et révèle les environs.",
         "stats": {"puissance": 55, "pv": 250, "hate": 15, "force_des_soins": 0.1},
         "actif": {"nom": "Rappel des braises", "recharge": 60, "cible": "soi", "faire": [
             {"action": "soin", "vers": "allies", "rayon": 700, "valeur": 80, "par_niveau": 12, "puissance": 0.25},
             {"action": "vitesse", "vers": "allies", "rayon": 700, "valeur": 0.3, "duree": 2.5},
             {"action": "revele", "vers": "soi", "rayon": 1200, "duree": 3},
             {"action": "effet", "vers": "soi", "texte": "onde", "rayon": 700, "couleur": "#FFB050"}, {"action": "son", "texte": "Buff"}]}},
        {"nom": "Crochet du ferrailleur", "image": "crochet.png", "prix": 2900, "rang": "majeur", "composants": ["Pioche de guerre", "Rubis brut"],
         "texte": "Une attaque sur trois accroche : 6 % des PV maximum en dégâts, et la cible est ralentie. À chaque élimination, vous gagnez 5 attaque pendant une minute, jusqu’à 25.",
         "stats": {"attaque": 45, "pv": 300, "cadence": 0.2},
         "regles": [
             {"quand": "touche", "un_sur": 3, "faire": [{"action": "degats", "ses_pv": 0.06, "magie": False, "ralentit": 0.35, "ralentit_duree": 1}, {"action": "effet", "vers": "cible", "texte": "eclat", "couleur": "#C8D8E8"}]},
             {"quand": "elimination", "faire": [{"action": "stats", "stats": {"attaque": 5}, "duree": 60, "jusqu_a": 5}]}]},
        {"nom": "Poignée de sel", "image": "sel.png", "prix": 40, "rang": "consommable", "texte": "Jeter : aveugle une seconde les ennemis de la zone.",
         "actif": {"nom": "Jeter", "recharge": 1, "portee": 500, "cible": "sol", "faire": [{"action": "etat", "vers": "ennemis", "rayon": 200, "aveugle": 1}, {"action": "effet", "vers": "point", "rayon": 200, "couleur": "#DDF4F4"}]}}])
    r = lambda nom, texte, regles=None, **stats: {k: v for k, v in dict(nom=nom, texte=texte, stats=stats, regles=regles).items() if v}
    ecrit(m, "runes/voie-du-sel.json", {
        "nom": "Voie du Sel", "devise": "Tenir, ronger, conserver", "couleur": "#8FE0DC", "_ordre": "D’abord les trois runes majeures, puis trois rangs de trois.",
        "runes": [
            r("Croûte blanche", "Quand un champion vous blesse, un bouclier de 40, plus 8 par niveau, vous couvre 3 secondes. Recharge : 20 secondes.", [{"quand": "recu", "champions_seulement": True, "recharge": 20, "faire": [{"action": "bouclier", "vers": "soi", "valeur": 40, "par_niveau": 8, "duree": 3}]}]),
            r("Sel sur la plaie", "Vos sorts brûlent les champions : 4 % de leurs PV maximum en 3 secondes. Recharge : 8 secondes.", [{"quand": "sort_touche", "champions_seulement": True, "recharge": 8, "faire": [{"action": "brulure", "ses_pv": 0.04, "duree": 3}]}]),
            r("Marée basse", "Une élimination rend 15 % de vos PV et retire 5 secondes aux recharges.", [{"quand": "elimination", "faire": [{"action": "soin", "vers": "soi", "mes_pv": 0.15}, {"action": "recharge", "valeur": 5}]}]),
            r("Peau tannée", "+8 armure.", armure=8), r("Gorge sèche", "+8 résistance magique.", resistance=8), r("Os poli", "+90 PV.", pv=90),
            r("Pas crissant", "+2 % de vitesse.", vitesse_part=0.02), r("Main sûre", "+6 % de vitesse d’attaque.", cadence=0.06), r("Tête froide", "+6 hâte.", hate=6),
            r("Provision", "Toutes les 10 secondes hors combat, rend 3 % des PV.", [{"quand": "chaque", "secondes": 10, "faire": [{"action": "si", "test": "hors_combat", "vers": "soi", "faire": [{"action": "soin", "vers": "soi", "mes_pv": 0.03}]}]}]),
            r("Saumure", "Achever un sbire rend 6 PV.", [{"quand": "acheve", "faire": [{"action": "soin", "vers": "soi", "valeur": 6}]}]),
            r("Dernier grain", "Sous 30 % de PV, vos attaques vous soignent de 12. Recharge : 1 seconde.", [{"quand": "touche", "recharge": 1, "faire": [{"action": "si", "test": "pv_sous", "vers": "soi", "valeur": 0.3, "faire": [{"action": "soin", "vers": "soi", "valeur": 12}]}]}])]})


# ------------------------------------------------------------------ 3. un monstre
def monstre():
    m = "exemple-monstre"
    ecrit(m, "mod.json", dict(nom="Exemple : un monstre", auteur="Moba Arena", version="1.0", description="Vieille-Écorce, un ours couvert de mousse qui appelle ses petits. Il prend un camp de plus sur la carte 3 contre 3."))
    ecrit(m, "monstres/vieille-ecorce.json", {
        "nom": "Vieille-Écorce", "id": "vieille-ecorce", "modele": "ours", "couleur": "#7FB050", "taille": 1.25, "rayon": 95, "hauteur": 260, "force_des_petits": 0.25,
        "base": {"pv": 2100, "attaque": 60, "armure": 25, "resistance": 20, "cadence": 0.55, "portee": 160, "vitesse": 340}, "par_niveau": {"pv": 170, "attaque": 5},
        "or": 110, "experience": 260,
        "regles": [
            {"_note": "Une fois sur quatre, elle frappe le sol.", "quand": "attaque", "un_sur": 4, "faire": [
                {"action": "effet", "vers": "soi", "texte": "onde", "rayon": 300, "couleur": "#8FC060"}, {"action": "degats", "vers": "ennemis", "autour_de_moi": True, "rayon": 300, "valeur": 45, "par_niveau": 6, "projete": 0.5}]},
            {"_note": "Sous la moitié de ses PV, elle durcit.", "quand": "recu", "recharge": 12, "faire": [{"action": "si", "test": "pv_sous", "vers": "soi", "valeur": 0.5, "faire": [{"action": "bouclier", "vers": "soi", "mes_pv": 0.12, "duree": 5}]}]},
            {"_note": "Qui l’abat repart en courant.", "quand": "mort", "faire": [{"action": "effet", "vers": "soi", "texte": "colonne", "rayon": 180, "couleur": "#8FC060"}]}],
        "_camps": "« carte » : BoisTordu, Val, Pont, Cratere ou Ile. « ou » : la position en centimètres, x vers l’est, y vers le sud.",
        "camps": [{"carte": "BoisTordu", "ou": [0, 900], "angle": 90, "premier": 60, "retour": 120, "petits": 2}]})


# ------------------------------------------------------------------ 4. une carte entiere
def carte():
    m = "exemple-carte"
    ecrit(m, "mod.json", dict(nom="Exemple : une carte", auteur="Moba Arena", version="1.0", description="Le Val aux Deux Barques : deux voies, une rivière et une petite jungle, dessinées dans une image. Le jeu en tire le relief, les murs, les arbres, les buissons et la mini-carte."))
    cote, n = 9000.0, 900
    k = np.arange(n)
    Px, Py = np.meshgrid((k + .5) / n * cote - cote / 2, (k + .5) / n * cote - cote / 2)

    def trait(pts, e):
        D = np.full((n, n), 1e9)
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            dx, dy = bx - ax, by - ay
            t = np.clip(((Px - ax) * dx + (Py - ay) * dy) / max(dx * dx + dy * dy, 1), 0, 1)
            D = np.minimum(D, np.hypot(Px - ax - t * dx, Py - ay - t * dy))
        return D - e

    def cercle(x, y, r):
        return np.hypot(Px - x, Py - y) - r

    rng = np.random.default_rng(5)
    ond = np.zeros((n, n))
    for _ in range(9):
        a, b, c = rng.uniform(-1, 1, 3)
        ond += np.sin((Px * a + Py * b) / 260 + c * 9) / 9
    ond = ond + ond[::-1, ::-1]      # les bords ondulent de la meme facon chez les deux camps
    sym = lambda D: np.minimum(D, D[::-1, ::-1])
    haut = [(-3100, -500), (-2750, -1700), (-1700, -2450), (0, -2700), (1700, -2450), (2750, -1700), (3100, -500)]
    voies = sym(trait(haut, 400)) + ond * 45
    base = sym(cercle(-3150, 0, 1080)) + ond * 30
    clair = sym(np.minimum.reduce([cercle(-1350, -900, 480), cercle(-1350, 950, 460), cercle(0, 0, 900)]))
    couloir = sym(np.minimum.reduce([trait([(-1350, -900), (-1500, -2100)], 250), trait([(-1350, 950), (-1150, 2200)], 250), trait([(-1350, -900), (-500, -350)], 260), trait([(-1350, 950), (-500, 350)], 260), trait([(-2300, -350), (-1500, -850)], 220), trait([(-2300, 350), (-1500, 900)], 220), trait([(0, 0), (-250, -1500), (0, -2500)], 290)]))
    jungle = np.minimum(clair, couloir) + ond * 60
    eau = np.maximum(sym(trait([(0, 0), (-250, -1500), (0, -2700)], 190)) + ond * 50, np.minimum(jungle, voies) + 60)
    P = np.zeros((n, n, 3), np.uint8)
    P[jungle < 0] = (128, 96, 64)
    P[voies < 0] = (255, 255, 255)
    P[base < 0] = (128, 128, 128)
    P[(eau < 0) & (voies > -60)] = (0, 96, 255)

    def buisson(x, y, l, h, an):
        nonlocal P
        for s in (1, -1):
            c, d = math.cos(math.radians(an)), math.sin(math.radians(an))
            U, V = (Px - s * x) * c + (Py - s * y) * d, -(Px - s * x) * d + (Py - s * y) * c
            P[(np.abs(U) / l) ** 4 + (np.abs(V) / h) ** 4 < 1] = (0, 160, 0)
    buisson(-900, -2940, 330, 110, -8)
    buisson(900, -2940, 330, 110, 8)
    buisson(-1500, -1560, 200, 150, 80)
    buisson(-1230, 1620, 200, 150, 80)
    buisson(-760, 0, 130, 260, 0)
    png(os.path.join(RACINE, m, "cartes", "plan.png"), P / 255.0)
    # Hauteurs : la jungle domine les voies, les bases un peu moins
    H = np.where(np.minimum(jungle, np.minimum(voies, base)) > 0, .5, .12)
    H = np.where(jungle < 0, .55, H)
    H = np.where(voies < 0, .12, H)
    H = np.where(base < 0, .42, H)
    H = np.where(eau < 0, .16, H)
    for _ in range(3):
        for ax in (0, 1):
            r = 17
            C = np.cumsum(np.concatenate([np.repeat(np.take(H, [0], ax), r + 1, ax), H, np.repeat(np.take(H, [-1], ax), r, ax)], ax), ax)
            H = (np.take(C, range(2 * r + 1, 2 * r + 1 + n), ax) - np.take(C, range(0, n), ax)) / (2 * r + 1)
    png(os.path.join(RACINE, m, "cartes", "hauteurs.png"), np.repeat(H[..., None], 3, -1))
    # Une barque echouee, en .obj : la preuve qu'un modele de votre cru entre dans le jeu
    barque(os.path.join(RACINE, m, "cartes", "barque.obj"))
    rg = lambda x, y: [round(-x), round(-y)]
    deux = lambda ou, angle, **k: [dict(ou=list(ou), angle=angle, camp="bleu", **k), dict(ou=rg(*ou), angle=(angle + 180) % 360, camp="rouge", **({**k, "voie": 1 - k["voie"]} if "voie" in k else k))]
    bas = [[-x, -y] for x, y in haut][::-1]
    ecrit(m, "cartes/deux-barques.json", {
        "nom": "Le Val aux Deux Barques", "id": "deux-barques", "accueil": "Bienvenue au Val aux Deux Barques", "format": "Carte de mod · 3 contre 3",
        "texte": "Deux voies, une rivière, et deux barques que personne n’est venu reprendre.", "par_equipe": 3, "regle": "classique", "decor_auto": "foret",
        "_plan": "Vue du dessus, le nord en haut. Noir : mur · blanc : voie · gris : base · brun : jungle · vert : buisson · bleu : eau · magenta : vide.",
        "plan": "plan.png", "hauteurs": "hauteurs.png", "hauteur_max": 240, "cote": 9000,
        "_positions": "En centimètres depuis le centre : x vers l’est, y vers le sud. Un angle de 0 regarde l’est, 90 le sud.",
        "lumiere": {"soleil": "#FFE2B8", "brume": "#1A2230", "force": 1},
        "voies": [[list(p) for p in haut], bas],
        "fontaines": deux((-3820, 0), 0), "boutiques": deux((-3560, 640), 300), "nexus": deux((-3080, 0), 0),
        "inhibiteurs": deux((-2960, -960), 289, voie=0) + deux((-2960, 960), 71, voie=1),
        "tours": deux((-2560, 0), 0, rang=3) + deux((-2700, -1760), 312, voie=0, rang=2) + deux((-2700, 1760), 48, voie=1, rang=2) + deux((-1300, -2530), 351, voie=0, rang=1) + deux((-1300, 2530), 9, voie=1, rang=1),
        "autels": [{"ou": [-1350, 950], "angle": 0}, {"ou": [1350, -950], "angle": 180}], "sources": [[-250, -1500], [250, 1500]],
        "camps": [{"monstre": "loup", "ou": [-1350, -900], "angle": 60, "premier": 45, "retour": 60, "petits": 2}, {"monstre": "golem", "ou": [1350, 900], "angle": 240, "premier": 45, "retour": 60, "petits": 1},
                  {"monstre": "Gardeau", "ou": [0, 0], "angle": 90, "premier": 120, "retour": 180, "petits": 0}],
        "decor": [{"modele": "barque.obj", "ou": [-560, -2120], "angle": 24}, {"modele": "barque.obj", "ou": [560, 2120], "angle": 204}]})


def barque(nom):
    """Coque de bordages, deux bancs : sommets en centimetres, x vers l'avant, z vers le haut."""
    V, F, U = [], [], []

    def bande(A, B, u0, u1):
        d = len(V)
        for i, (p, q) in enumerate(zip(A, B)):
            V.extend([p, q])
            U.extend([(i / (len(A) - 1) * 2, u0), (i / (len(A) - 1) * 2, u1)])
        for i in range(len(A) - 1):
            a, b, c, e = d + 2 * i, d + 2 * i + 1, d + 2 * i + 2, d + 2 * i + 3
            F.extend([(a, b, e), (a, e, c), (a, e, b), (a, c, e)])      # visible des deux cotes

    N = 15
    xs = [-150 + 300 * i / (N - 1) for i in range(N)]
    large = lambda x, h: 62 * max(0.0, 1 - abs(x / 152) ** 2.6) ** .55 * (.42 + .58 * h ** .55)
    haut_ = lambda x, h: 6 + h * 44 + 22 * abs(x / 150) ** 2.4 * h
    for s in (1, -1):
        for b in range(4):
            h0, h1 = b / 4, (b + 1) / 4 + .03
            bande([(x, s * (large(x, h0) + 1.6 * b), haut_(x, h0)) for x in xs], [(x, s * (large(x, h1) + 1.6 * b + 1.2), haut_(x, h1)) for x in xs], b / 4, (b + 1) / 4)
    bande([(x, -large(x, 0), 6) for x in xs], [(x, large(x, 0), 6) for x in xs], 0, 1)

    def planche(x0, x1, y, z, e):
        c = [(x0, -y, z), (x1, -y, z), (x1, y, z), (x0, y, z), (x0, -y, z + e), (x1, -y, z + e), (x1, y, z + e), (x0, y, z + e)]
        d = len(V)
        V.extend(c)
        U.extend([(0, 0), (.2, 0), (.2, 1), (0, 1)] * 2)
        for q in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            F.extend([(d + q[0], d + q[1], d + q[2]), (d + q[0], d + q[2], d + q[3])])
    planche(-70, -44, 52, 34, 4)
    planche(30, 56, 52, 34, 4)
    with open(nom, "w", encoding="ascii", newline="\n") as f:
        f.write("# Une barque, pour l'exemple. Unites : centimetres.\no Barque\n")
        f.writelines("v %.2f %.2f %.2f\n" % v for v in V)
        f.writelines("vt %.4f %.4f\n" % u for u in U)
        f.writelines("f %d/%d %d/%d %d/%d\n" % (a + 1, a + 1, b + 1, b + 1, c + 1, c + 1) for a, b, c in F)
    # Le bois : fil dans la longueur, joints sombres, mousse
    N1, N2 = bruit(201, 6, (.6, 7)), bruit(207, 5)
    b = .5 + .5 * np.cos((Y * .5 + .5) * 4 * 2 * math.pi)
    C = np.array((.30, .19, .11))[None, None] * (.45 + 1.1 * N1[..., None]) * (1 - .55 * (b ** 12)[..., None])
    mo = lisse(.52, .70, N2)[..., None]
    png(nom[:-4] + ".png", C * (1 - .6 * mo) + np.array((.13, .18, .07))[None, None] * .6 * mo * (.6 + .8 * N1[..., None]))


# ------------------------------------------------------------------ 5. deux modes de jeu
def mode():
    m = "exemple-modes"
    ecrit(m, "mod.json", dict(nom="Exemple : deux modes de jeu", auteur="Moba Arena", version="1.0", description="Foire d’empoigne : sorts presque sans recharge, champions au hasard, première équipe à 30 éliminations. Chasse au trésor : pas de sbires, cinq minutes, l’or tombe à chaque élimination."))
    ecrit(m, "modes/foire-d-empoigne.json", {
        "nom": "Foire d’empoigne", "id": "foire", "carte": "Pont", "accueil": "Que la foire commence", "format": "5 contre 5 · 30 éliminations",
        "texte": "Champions au hasard, sorts presque sans recharge, retour immédiat. La première équipe à 30 éliminations gagne.",
        "par_equipe": 5, "champions_au_hasard": True, "niveau_depart": 6, "or_depart": 3500, "or_par_seconde": 8, "experience_par_seconde": 14,
        "recharge_des_sorts": 0.3, "attente_apres_la_mort": 0.35, "degats": 0.9, "vitesse": 1.1, "entre_les_vagues": 20, "victoire_eliminations": 30,
        "regles": [
            {"_note": "Tout le monde a du mana.", "quand": "chaque", "secondes": 2, "faire": [{"action": "mana", "vers": "soi", "valeur": 60}]},
            {"_note": "Une élimination remet d’aplomb.", "quand": "elimination", "faire": [{"action": "soin", "vers": "soi", "mes_pv": 0.2}, {"action": "vitesse", "vers": "soi", "valeur": 0.4, "duree": 3}]}]})
    ecrit(m, "modes/chasse-au-tresor.json", {
        "nom": "Chasse au trésor", "id": "tresor", "carte": "BoisTordu", "accueil": "Le trésor, c’est vous", "format": "3 contre 3 · 5 minutes",
        "texte": "Pas de sbires et cinq minutes. Chaque élimination rapporte gros ; à la fin, l’équipe qui en compte le plus l’emporte.",
        "sans_sbires": True, "victoire_temps": 300, "niveau_depart": 5, "or_depart": 1800, "or_par_seconde": 5, "experience_par_seconde": 10, "attente_apres_la_mort": 0.6,
        "regles": [
            {"quand": "elimination", "faire": [{"action": "or", "vers": "equipe", "valeur": 200}, {"action": "effet", "vers": "soi", "texte": "colonne", "rayon": 160, "couleur": "#FFC850"}, {"action": "son", "texte": "Gold"}]},
            {"quand": "apparait", "faire": [{"action": "vitesse", "vers": "soi", "valeur": 0.5, "duree": 6}]}]})


# ------------------------------------------------------------------ 6. le modele vide a copier
def vide():
    m = "_mon-mod"
    ecrit(m, "mod.json", {"_a_lire": "Copiez ce dossier, retirez le _ du début de son nom, puis cochez votre mod dans le jeu.", "nom": "Mon mod", "auteur": "Votre nom", "version": "1.0", "description": "Ce que votre mod ajoute."})
    ecrit(m, "objets/mon-objet.json", {"nom": "Mon premier objet", "texte": "Une attaque sur quatre soigne.", "prix": 1200, "rang": "avance", "composants": ["Épée longue"], "stats": {"attaque": 25}, "regles": [{"quand": "touche", "un_sur": 4, "faire": [{"action": "soin", "vers": "soi", "valeur": 30}]}]})


TOUT = dict(champion=champion, objets=objets, monstre=monstre, carte=carte, mode=mode, vide=vide)
if __name__ == "__main__":
    for q in sys.argv[1:] or TOUT:
        TOUT[q]()
        print("ecrit :", q)
