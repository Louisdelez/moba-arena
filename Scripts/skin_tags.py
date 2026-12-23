"""Etiquettes de peau des champions, partagees entre Blender (Art/heroes.py) et Unreal (art_import.py).

Chaque sommet porte un numero : "auto" (poids copies du mannequin le plus proche), une piece rigide, ou un tissu.
"""
TAGS = ["auto", "skirt", "cape", "hair", "head", "chest", "belly", "pelvis", "neck"]
for _s in "lr":
    TAGS += [_b + "_" + _s for _b in ("pad", "upperarm", "lowerarm", "hand", "thigh", "calf", "foot")]
TAGS += ["poncho"]                      # toujours ajouter a la fin : les numeros sont deja dans les fichiers
ID = {k: i for i, k in enumerate(TAGS)}


def _ss(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def _legs(x, z, amount):
    """Tissu entraine par les jambes : melange doux gauche/droite, genoux en bas."""
    t = _ss(97, 58, z) * amount
    s = _ss(-13, 13, x)
    u = _ss(56, 18, z) * .55
    return {"pelvis": 1 - t, "thigh_l": t * s * (1 - u), "thigh_r": t * (1 - s) * (1 - u), "calf_l": t * s * u, "calf_r": t * (1 - s) * u}


def weights(tag, x, y, z):
    """Poids {os: valeur} dans le repere Unreal de la pose de reference ; None = automatique."""
    n = TAGS[tag]
    if n == "auto":
        return None
    if n == "skirt":
        return _legs(x, z, .82)
    if n == "cape":
        a = _ss(104, 140, z)
        w = {k: v * (1 - a) for k, v in _legs(x, z, .34).items()}
        w["spine_05"] = a
        return w
    if n == "poncho":                    # tissu pose sur les epaules : suit le buste au centre, les bras sur les cotes
        c = "l" if x > 0 else "r"
        a = _ss(12, 32, abs(x))
        return {"spine_05": 1 - a, "clavicle_" + c: a * .30, "upperarm_" + c: a * .70}
    if n == "hair":
        a = _ss(140, 158, z)
        return {"head": a, "spine_05": 1 - a}
    if n == "chest":
        return {"spine_05": .6, "spine_04": .4}
    if n == "belly":
        return {"spine_02": .5, "spine_03": .5}
    if n == "neck":
        return {"neck_01": .6, "spine_05": .4}
    if n.startswith("pad_"):
        return {"upperarm_" + n[-1]: .45, "clavicle_" + n[-1]: .55}
    return {n: 1.0}
