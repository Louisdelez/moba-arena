"""Pantin, la poupee de Zephyrine (champion 39), en compagnon : SM_C_PantinZ, variante.  Le Pantin du jeu (SM_C_Pantin) est celui de betes2.py : ne pas ecrire sous son nom.  Avant = +X, flotte entre z = 45 et z = 160.

Croquis : pool.ps1 'pantin:k_pantin' -> K_SM_C_PantinZ.png        Version peinte, exportee : pool.ps1 'pantin:pantin'
La geometrie est celle de h_zephyrine.pantin ; il n'y a ici que les matieres des compagnons, l'animation et l'export.
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from compagnons import *
import compagnons as CO
import h_zephyrine as Z

ECH, SOL = 1.62, 47.0


def pantin():
    reset()
    commun()
    N = dict(genre=None)
    mk("argentp", (.250, .280, .370), .38, .85, lo=.45, hi=1.8, edge=1.8, ao=6, bump=.06, **N)
    mk("laquew", (.660, .640, .620), .26, lo=.55, hi=1.35, edge=1.2, ao=7, bump=.05, **N)
    mk("laqueb", (.018, .030, .130), .24, lo=.5, hi=2.0, edge=1.7, ao=8, bump=.05, **N)
    mk("roil", (.030, .090, .480), .26, lo=.5, hi=1.7, edge=1.5, ao=7, bump=.05, **N)
    lueur("fil_a", (.42, .58, 1.0), 1.0)
    lueur("fil_b", (.80, .88, 1.0), 1.0)
    lueur("eclat", (1.0, 1.0, 1.0), .6)
    for n, c in (("argentp", (.42, .46, .58)), ("laquew", (.82, .80, .78)), ("laqueb", (.05, .08, .26)), ("roil", (.08, .18, .66))):
        M[n].diffuse_color = (*c, 1)
    L, G = Z.pantin("flotte", True, 92.0)
    ep = {"bras_d": A3(-6.6, 0, 41.5), "bras_g": A3(6.6, 0, 41.5)}
    o = []
    for q, g in zip(L, G):
        P = getV(q).astype(float)
        if g in ep:                                                                  # 1 = bras droit, 2 = bras gauche
            piece(q, 1 if g == "bras_d" else 2, sstep(1.0, 9.0, np.linalg.norm(P - ep[g], axis=1)))
        elif g == "tissu":
            q.data.materials[0] = M["equipe"]                                           # les basques portent la couleur du camp
            piece(q, 4, np.clip((33 - P[:, 2]) / 12, 0, 1) * .7)
        elif g == "fils":
            piece(q, 4, np.clip((P[:, 2] - 45) / 45, 0, 1) * .35)
        else:
            piece(q, 0)
        setV(q, np.stack([-P[:, 1], P[:, 0], P[:, 2]], 1) * ECH + (0, 0, SOL))            # face a +X, gauche = +Y
        o.append(q)
    log("epaules", [round(float(x), 1) for x in (0, 6.6 * ECH, 41.5 * ECH + SOL)])
    finir(o, "SM_C_PantinZ", 24000, 1024, pied=None)


if __name__ == "__main__":
    for what in sys.argv[sys.argv.index("--") + 1:]:
        CO.CUIT[0] = not what.startswith("k_")
        pantin()
    log("FINI")
