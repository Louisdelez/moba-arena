"""Donne au service central ce qu'il doit savoir des champions : leur role et s'ils frappent de loin, dans l'ordre du jeu.
A relancer quand un champion est ajoute :  python Scripts/central_heros.py"""
import os
import re

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CPP = os.path.join(RACINE, "Source", "MobaArena")
LETTRES = {"Comb": "c", "Tire": "t", "Mage": "m", "Assa": "a", "Tank": "k", "Sout": "s"}

suite = ""
for f in ("MobaData.cpp", "MobaChampionsTable.inl"):
    for m in re.finditer(r'H\.Name = TEXT\("[^"]+"\);.*?H\.Role = TEXT\("(\w{4})\w*"\);([^\n]*)', open(os.path.join(CPP, f), encoding="utf-8-sig").read()):
        l = LETTRES[m.group(1)]
        suite += l.upper() if "H.bRanged = true" in m.group(2) else l
assert len(suite) == 90, len(suite)
with open(os.path.join(RACINE, "Central", "heros.go"), "w", encoding="utf-8", newline="\n") as s:
    s.write('package main\n\n// Fabrique par Scripts/central_heros.py : une lettre par champion, dans l\'ordre du jeu. c combattant, t tireur, m mage, a assassin, k tank,\n// s soutien ; en majuscule quand il frappe de loin.\nconst roles = "%s"\n' % suite)
print(suite)
