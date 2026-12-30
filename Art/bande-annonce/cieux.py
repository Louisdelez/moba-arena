# Place la lune dans chaque plan du decoupage : une tuile de ciel couvre 60 degres, elle est centree sur le regard de la camera pour cacher le raccord.
#   python cieux.py decoupage.txt
import math
import re
import sys

A_DROITE = 'sgec'                 # groupes de plans ou la lune est a droite (tuile retournee)
FIXE = {'a04_gardien': 163}       # la lune juste derriere la statue

f = sys.argv[1]
t = open(f, encoding='utf-8').read()
blocs = re.split(r'(?m)^(?=plan )', t)
for i, b in enumerate(blocs):
    if not b.startswith('plan '):
        continue
    nom = b.split()[1]
    caps = []
    for c in re.findall(r'(?m)^cam (.+)$', b):
        v = [float(x) for x in c.split()]
        caps.append(math.atan2(v[5] - v[2], v[4] - v[1]))
    m = math.degrees(math.atan2(sum(map(math.sin, caps)), sum(map(math.cos, caps))))
    ecart = max(abs((math.degrees(c) - m + 180) % 360 - 180) for c in caps)
    cap = FIXE.get(nom, m - (66.6 if nom[0] in A_DROITE else 6.6))
    cap = (cap + 180) % 360 - 180
    b = re.sub(r'(?m)^ciel .*\n', '', b)
    b = re.sub(r'(?m)^(prep .*\n)', lambda x: x.group(1) + 'ciel %.0f\n' % cap, b, count=1)
    blocs[i] = b
    print('%-18s regard %4.0f (+-%2.0f)  lune %4.0f' % (nom, m, ecart, cap))
open(f, 'w', encoding='utf-8', newline='\n').write(''.join(blocs))
