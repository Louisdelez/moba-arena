# Pivots des compagnons et des objets poses

Repere du jeu, en centimetres : x vers l'avant, y positif a DROITE du modele, z vers le haut. Taille = L (x) x l (y) x H (z).
Pieces animees : 1 bras droit, 2 bras gauche, 4 etoffe, 7 canon. Fichiers : `Saved\Art\<nom>.mesh`, `T_C_...` ou `T_P_..._C/_M/_N.png`.

## Creatures (`Art/compagnons.py`)

| Modele | Taille L x l x H | Epaule droite | Epaule gauche | Hanche | Bouche de tir / remarque |
|---|---|---|---|---|---|
| SM_C_Ours | 182 x 204 x 270 | (-4, 48, 191) | (-4, -48, 191) | 96 | bipede |
| SM_C_Lynx | 200 x 65 x 161 (dos vers 103) | - | - | 72 | quadrupede, pattes en diagonale |
| SM_C_Rampant | 87 x 74 x 35 | - | - | 19 | six pattes en deux trepieds alternes (groupes 0 et 1) |
| SM_C_Faucon | 110 x 198 x 32 (z de -16 a 16) | (9, 8, 4) | (9, -8, 4) | - | z = 0 au centre du corps, a placer en hauteur ; epaules = racines des ailes |
| SM_C_Tourelle | 135 x 98 x 125 | - | - | - | bouches (68, 9, 97) et (68, -9, 97), milieu (68, 0, 97) ; canon leve de 15 degres |
| SM_C_Pion | 158 x 87 x 165 (lance comprise, socle de 61) | (1, 22, 109) | (1, -22, 109) | - | pas de jambes, il glisse ; pointe de lance vers l'avant |
| SM_C_Revenant | 86 x 75 x 150 | (0, 18, 123) | (0, -18, 123) | 69 | bipede |
| SM_C_Dame | 145 x 120 x 291 | (-1, 21, 219) | (-1, -21, 219) | - | pas de jambes, elle flotte ; cloche dans la main droite |
| SM_C_Gland | 49 x 66 x 75 | (1, 16, 35) | (1, -16, 35) | 22 | bipede |

## Objets poses, z = 0 au sol (`Art/accessoires.py`)

| Modele | Taille L x l x H | Remarque |
|---|---|---|
| SM_P_Lanterne | 31 x 30 x 61 | |
| SM_P_Collet | 107 x 107 x 39 | piquet a l'arriere ; cordes jusqu'a z = -2 |
| SM_P_Machoire | 93 x 96 x 51 | ouverte, machoire du haut a l'arriere |
| SM_P_TourRoque | 122 x 122 x 257 | porte vers l'avant, banniere d'equipe a l'avant droit |
| SM_P_Tombe | 87 x 104 x 185 | epitaphe vers l'avant, stele penchee |
| SM_P_DagueSol | 46 x 37 x 53 | pointe enfoncee jusqu'a z = -5 |
| SM_P_BaliseV | 33 x 27 x 97 | oeil vers l'avant |
| SM_P_BaliseC | 53 x 58 x 95 | |
| SM_P_BaliseB | 69 x 47 x 97 | lunette vers l'avant, levee de 22 degres |
| SM_P_Etendard | 93 x 95 x 260 | pivot au pied de la hampe ; toile vers l'arriere (-X), decalee de 11 vers la gauche ; terre jusqu'a z = -2 |

## Projectiles et objets volants, centres sur l'origine, pointe vers +X (`Art/accessoires.py`)

| Modele | Taille L x l x H | Remarque |
|---|---|---|
| SM_P_Etoile | 62 x 59 x 55 | centree a z = 0, a placer en hauteur |
| SM_P_Ancre | 97 x 73 x 24 | a plat, organeau a l'arriere en (-45, 0, 0) |
| SM_P_Disque | 95 x 95 x 7 | a plat, tourne autour de z |
| SM_P_Boulet | 75 x 74 x 70 | gueule vers +X |
| SM_P_Carreau | 60 x 13 x 13 | |
| SM_P_Epingle | 73 x 24 x 9 | aiguille de x = -32 a 35, le fil depasse a l'arriere |
| SM_P_Boulon | 46 x 18 x 18 | flamme a l'arriere en (-23, 0, 0) |
| SM_P_PlumeLame | 67 x 19 x 5 | |
| SM_P_LuneJouet | 45 x 35 x 25 | croissant incline de 32 degres, dos rond vers +X |
| SM_P_Javelot | 150 x 24 x 11 | |
