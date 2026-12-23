"""Ecrit la liste de photos des champions 6 a 29 pour le studio (MobaStudio.cpp), puis Art/tableaux.py les peint.
Usage : photos_champions.py fichier.txt 6 7 8 ...   |   photos_champions.py fichier.txt lieux"""
import os
import re
import sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A1, A3, ID, PI = "Unarmed/Attack/MM_Attack_01 t=0.1", "Unarmed/Attack/MM_Attack_03 t=0.53", "Unarmed/MM_Idle t=0.2", "Pistol/MF_Pistol_Idle_ADS t=0.2"
# champion : (pose, angle, hauteur visee, recul), (angle du portrait, ouverture, decalage)
P = {6: ((A1, 16, 20, 460), (26, 13, 4)), 7: ((A1, -20, 24, 480), (-20, 15, 6)), 8: ((A1, 14, 16, 470), (28, 14, 2)), 9: ((A3, -14, 30, 500), (24, 21, 14)),
     10: ((A3, 24, 20, 460), (24, 13, 3)), 11: ((A3, 12, 26, 500), (-22, 13, 3)), 12: ((A1, 18, 24, 480), (22, 14, 4)), 13: ((A1, 20, 22, 470), (26, 13, 3)),
     14: ((A1, -20, 26, 480), (-18, 13, 4)), 15: ((A1, -20, 26, 480), (40, 13, 2)), 16: ((A1, 16, 24, 480), (22, 14, 4)), 17: ((A1, 20, 26, 480), (24, 15, 5)),
     18: ((A3, 20, 18, 470), (22, 15, 5)), 19: ((A3, 14, 28, 480), (-20, 17, 9)), 20: ((A3, 22, 22, 470), (26, 13, 3)), 21: ((A1, 16, 20, 470), (24, 14, 3)),
     22: ((A1, -20, 26, 500), (26, 13, 3)), 23: ((A1, 16, 34, 510), (24, 17, 9)), 24: ((A1, 18, 24, 480), (24, 14, 4)), 25: ((A3, 16, 24, 520), (26, 15, 3)),
     26: ((A3, 14, 50, 600), (20, 21, 6)), 27: ((A3, 24, 20, 460), (24, 13, 4)), 28: ((A3, 18, 26, 480), (-22, 14, 6)), 29: ((A1, 20, 22, 470), (34, 15, 4))}
sys.path.insert(0, os.path.join(R, "Scripts"))
from champions_60 import SUITE          # noqa: E402
CH, DA, FI = "Unarmed/Attack/MM_ChargedAttack t=0.2", "Unarmed/Jump/MM_Dash t=0.4", "Unarmed/Attack/MM_Attack_03 t=0.8"      # bras ouverts, elan, garde haute : le visage reste degage
POSE = dict.fromkeys(range(30, 90), "D")
POSE.update({31: "C", 38: "S", 42: "S", 44: "S", 55: "C", 57: "C", 60: "C", 61: "S", 73: "S", 77: "S", 80: "C"})
for d in SUITE:      # 30 a 89 : l'angle alterne ; les cas a part sont repris dessous
    h, s, q = d["id"], 1 if d["id"] % 3 else -1, {"C": CH, "D": DA, "S": FI}[POSE[d["id"]]]
    P[h] = ((q, s * (8 + h * 5 % 21), 22 + 60 * (d["taille"] - 1.08) + (55 if q is DA else 0), 560 + 260 * max(0, d["taille"] - 1.08)), ((24 if h % 2 else -22), 14.5, 4))
P.update({})
LIEUX = {10: (-5900, -300, 12), 11: (-4300, -2780, 25), 12: (-3650, -1400, 60), 13: (-900, -1250, -70), 14: (0, 2470, 178), 15: (-5000, 2100, -95),
         16: (-300, -900, 5), 17: (1900, -1750, 150), 18: (4900, -2500, -140), 19: (5000, 1200, -60), 20: (-1500, -300, -60), 21: (600, 800, 140)}
L = []
if sys.argv[2] == "lieux":
    for k, (x, y, d) in LIEUX.items():
        L.append("name=fond%d env=1 x=%d y=%d dir=%d z=190 pitch=5 fov=72 w=1920 h=1080 wait=26 ev=1.2" % (k, x, y, d))
else:
    t = open(os.path.join(R, "Art", "tableaux.py"), encoding="utf-8").read()
    ac = [tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)) for h in re.findall(r'dict\(nom="[^"]+".*? a="([0-9A-F]{6})"', t)]
    ac += [d["accent"] for d in sorted(SUITE, key=lambda d: d["id"])]
    for h in map(int, sys.argv[2:]):
        (pose, az, look, dist), (paz, pf, pl) = P[h]
        a = "/".join("%.2f" % max(.05, c ** 1.6) for c in ac[h])
        e = "rim=260 rim2=130 fill=18 key=46 kp=150/-250/210 kc=1/0.82/0.66 fc=0.45/0.6/1 ev=-0.45 rc=%s rc2=%s" % (a, a)
        L.append("name=carte%d hero=%d anim=%s az=%d look=%d dist=%d w=2800 h=2800 el=-4 fov=36 %s wait=60" % (h, h, pose, az, look, dist, e))
        L.append("name=buste%d hero=%d anim=%s os=head az=%d look=%d dist=250 w=1024 h=1024 el=2 fov=%d wait=24 %s" % (h, h, ID, paz, pl, pf, e.replace("key=46", "key=70").replace("fill=18", "fill=30")))
open(sys.argv[1], "w", encoding="ascii").write("\n".join(L) + "\n")
print(len(L), "photos")
