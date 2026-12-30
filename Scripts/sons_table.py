"""Ecrit Source/MobaArena/MobaSonsTable.inl : les sons que le jeu connait, combien de variantes a chacun, et la matiere et l'arme de chaque champion.

    python Scripts/sons_table.py            a relancer apres tout changement de sons_liste.py ou sons_sorts.py
"""
import os
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
from sons_liste import AMBIANCES, MUSIQUES, tout
from sons_sorts import SORTS

O = ["// Fabrique par Scripts/sons_table.py : ne pas changer a la main.", "#ifdef SONS_TABLE", "\t// nom, nombre de variantes"]
L = [(n, v[1]) for n, v in tout().items()] + [(n, 1) for n in AMBIANCES] + [(n, 1) for n in MUSIQUES]
for i in range(0, len(L), 8):
    O.append("\t" + " ".join('{ TEXT("%s"), %d },' % x for x in L[i:i + 8]))
O += ["#endif", "#ifdef SONS_HEROS", "\t// matiere des sorts, arme (@ : un petit trait de la meme matiere)"]
S = [SORTS[h] for h in sorted(SORTS)]
assert sorted(SORTS) == list(range(len(S)))
for i in range(0, len(S), 6):
    O.append("\t" + " ".join('{ TEXT("%s"), TEXT("%s") },' % (x[0], x[1]) for x in S[i:i + 6]))
O.append("#endif")
F = os.path.join(os.path.dirname(ICI), "Source", "MobaArena", "MobaSonsTable.inl")
T = "\r\n".join(O) + "\r\n"
if not os.path.exists(F) or open(F, encoding="utf-8", newline="").read() != T:
    open(F, "w", encoding="utf-8", newline="").write(T)
print("%d sons, %d champions" % (len(L), len(S)))
