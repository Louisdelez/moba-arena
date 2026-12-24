"""Fabrique le mouvement assis des champions en selle : /Game/Moba/Betes/AN_Cavalier.

On part du repos debout (la respiration reste), et on tourne les cuisses, les mollets, les pieds et les bras image par image.
.\\Scripts\\run_unreal.ps1 -Module cavalier -Steps 'x' -Log cavalier.log
"""
import math

import unreal

from art_import import EAL, log

SRC = "/Game/Characters/Mannequins/Anims/Unarmed/MM_Idle"
DST = "/Game/Moba/Betes/AN_Cavalier"

# Os, os suivant, direction voulue (avant, dehors, haut), parent. L'ordre va du haut vers le bas de chaque chaine.
OS = (
    ("thigh", "calf", (.74, .56, -.38), "pelvis"),
    ("calf", "foot", (-.30, .10, -.95), "thigh"),
    ("foot", "ball", (.92, .26, -.28), "calf"),
)
BRAS = {
    "l": (("upperarm", "lowerarm", (.34, .26, -.90), "clavicle"), ("lowerarm", "hand", (.86, -.42, .02), "upperarm")),       # la main des renes
    "r": (("upperarm", "lowerarm", (.10, .42, -.90), "clavicle"), ("lowerarm", "hand", (.62, .26, -.74), "upperarm")),      # la main de l'arme, ecartee du flanc
}


def mul(a, b):
    ax, ay, az, aw = a
    bx, by, bz, bw = b
    return (aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx, aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz)


def inv(q):
    return (-q[0], -q[1], -q[2], q[3])


def tourne(q, v):
    r = mul(mul(q, (v[0], v[1], v[2], 0)), inv(q))
    return r[:3]


def unit(v):
    n = math.sqrt(sum(x * x for x in v)) or 1
    return tuple(x / n for x in v)


def entre(a, b):
    a, b = unit(a), unit(b)
    c = (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
    return unit((c[0], c[1], c[2], 1 + a[0] * b[0] + a[1] * b[1] + a[2] * b[2]))


def tq(t):
    q = t.rotation
    return (q.x, q.y, q.z, q.w)


def run():
    P, W, L = unreal.AnimPoseExtensions, unreal.AnimPoseSpaces.WORLD, unreal.AnimPoseSpaces.LOCAL
    if EAL.does_asset_exist(DST):
        EAL.delete_asset(DST)
    a = EAL.duplicate_asset(SRC, DST)
    opt = unreal.AnimPoseEvaluationOptions()
    nb = unreal.AnimationLibrary.get_num_frames(a) + 1
    ref = P.get_anim_pose_at_frame(a, 0, opt)
    pos = lambda p, n: (lambda t: (t.x, t.y, t.z))(P.get_bone_pose(p, n, W).translation)
    sub = lambda u, v: tuple(x - y for x, y in zip(u, v))
    # Le modele regarde vers +Y, sa gauche est +X. Au repos il se tient de trois quarts : on remet bassin et epaules face a la monture.
    avant, dehors = (0, 1, 0), (1, 0, 0)

    def droit(g, d):
        v = sub(pos(ref, g), pos(ref, d))
        x = math.atan2(v[1], v[0])
        log("%s : %.0f degres de trois quarts" % (g, math.degrees(x)))
        return (0, 0, math.sin(-x / 2), math.cos(-x / 2))
    corr = {"pelvis": droit("thigh_l", "thigh_r"), "spine_01": droit("clavicle_l", "clavicle_r")}
    corr["spine_01"] = droit("upperarm_l", "upperarm_r")
    cles = {}

    def cle(n, loc, q):
        K = cles.setdefault(n, ([], [], []))
        if K[1] and sum(x * y for x, y in zip(q, K[2][-1])) < 0:
            q = tuple(-x for x in q)
        K[0].append(loc.translation)
        K[1].append(unreal.Quat(*q))
        K[2].append(q)
    for f in range(nb):
        p = P.get_anim_pose_at_frame(a, f, opt)
        bassin = mul(corr["pelvis"], tq(P.get_bone_pose(p, "pelvis", W)))
        cle("pelvis", P.get_bone_pose(p, "pelvis", L), unit(mul(inv(tq(P.get_bone_pose(p, "root", W))), bassin)))
        cle("spine_01", P.get_bone_pose(p, "spine_01", L), unit(mul(inv(bassin), mul(corr["spine_01"], tq(P.get_bone_pose(p, "spine_01", W))))))
        for c, s in (("l", 1), ("r", -1)):
            neuf = {"pelvis": bassin, "clavicle": mul(corr["spine_01"], tq(P.get_bone_pose(p, "clavicle_" + c, W)))}
            for o, suite, (av, de, ha), par in OS + BRAS[c]:
                n = o + "_" + c
                rp = neuf[par]
                loc = P.get_bone_pose(p, n, L)
                r0 = mul(rp, tq(loc))                                        # l'os, une fois ses parents tournes
                bout = P.get_bone_pose(p, suite + "_" + c, L).translation
                d0 = tourne(r0, (bout.x, bout.y, bout.z))
                but = tuple(avant[i] * av + dehors[i] * de * s for i in range(2)) + (ha,)
                r1 = unit(mul(entre(d0, but), r0))
                neuf[o] = r1
                q = unit(mul(inv(rp), r1))
                cle(n, loc, q)

    c = a.controller
    c.open_bracket("Assis", False)
    un = unreal.Vector(1, 1, 1)
    for n, (T, R, _) in cles.items():
        log("%s : %s" % (n, c.set_bone_track_keys(n, T, R, [un] * len(T), False)))
    c.close_bracket(False)
    fin = P.get_anim_pose_at_frame(a, 0, opt)
    for n in ("pelvis", "calf_l", "foot_l", "ball_l", "calf_r", "foot_r", "hand_l", "hand_r"):
        log("%s %s" % (n, [round(x) for x in pos(fin, n)]))
    log("enregistre : %s" % EAL.save_loaded_asset(a, False))
    log("TERMINE")
