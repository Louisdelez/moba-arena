# Montures, porteurs et créatures des nouveaux champions

Sept créatures. Modèles dans `Art/betes2.py`, squelettes et animations dans `Art/betes2_rig.py`.
Planche commune : `Saved/Art/preview/planche_betes2.png` (le Porteciel y est réduit, les six autres sont à la même échelle).
Par créature : `V_SM_C_<Nom>.png` (modèle) et `A_C_<Nom>.png` (animations) dans le même dossier.

Fichiers exportés dans `Saved/Art` : `SM_C_<Nom>.mesh`, `T_C_<Nom>_C/N/M.png` et `SK_C_<Nom>.rig`, mêmes formats que les monstres du Val.
Toutes regardent vers +X, pieds à z = 0, en centimètres. Seuls des noms de clips connus du jeu sont utilisés.

Refaire une créature : `Art\pool.ps1 -Max 1 -Timeout 3400 'betes2:monture rig=monture'`.
Refaire seulement ses animations : `Art\pool.ps1 -Max 1 'betes2_rig:monture'`. La planche : `'betes2_rig:planche'`.

## Tailles et vitesses

Taille = longueur × largeur × hauteur du modèle au repos, en cm. Rayon = rayon de collision conseillé.
Vitesse = celle à laquelle les pieds ne glissent pas quand le clip est joué à vitesse normale (cm/s). Elle est aussi écrite dans le `.rig`.

| Créature | Taille | Rayon | Marche (durée, vitesse) | Course (durée, vitesse) | Triangles | Texture |
|---|---|---|---|---|---|---|
| Monture | 236 × 106 × 313 (bois compris) | 65 | 0,97 s, 150 | 0,57 s, 562 | 24 997 | 2048 |
| Porteciel | 1566 × 2684 × 697 | aucun, il vole | 1,90 s, 1250 | – | 39 447 | 2048 |
| Dragon | 430 × 169 × 271 (cornes comprises, garrot 170) | 90 | 1,20 s, 129 | 0,70 s, 420 | 35 000 | 2048 |
| Figurant | 70 × 74 × 166 (chapeau compris) | 30 | 0,97 s, 128 | 0,57 s, 397 | 12 044 | 1024 |
| Pantin | 63 × 75 × 195 (le pantin 150, la croix de bois à 184-195) | 30 | fixe | fixe | 9 946 | 1024 |
| PlanteTir | 115 × 82 × 133 | 30 | fixe | fixe | 8 605 | 1024 |
| PlanteLiane | 121 × 90 × 158 | 30 | fixe | fixe | 8 918 | 1024 |

## Attaques

Instant d'impact = temps depuis le début du clip, à vitesse normale. Tous les coups tombent autour de 40 % du clip, comme le jeu l'attend.

| Créature | Clip | Geste | Durée | Impact | Portée du geste (depuis l'origine) |
|---|---|---|---|---|---|
| Dragon | Attaque | morsure | 0,90 s | 0,37 s | 226 cm |
| | Attaque2 | deux coups de griffes, droite puis gauche | 1,10 s | 0,43 s, puis 0,74 s | 169 cm, puis 160 cm |
| Figurant | Attaque | fente, dague en avant | 0,80 s | 0,34 s | 111 cm |
| | Attaque2 | taillade de haut en bas | 0,90 s | 0,37 s | 83 cm |
| Pantin | Attaque | la croix bascule, les deux bras fauchent | 0,90 s | 0,34 s | 54 cm |
| PlanteTir | Attaque | elle se ramasse et crache ses épines | 0,80 s | départ à 0,32 s | bouche vers x = 31, z = 97 (pointée 30° vers le haut) |
| PlanteLiane | Attaque | coup de fouet déroulé, la gueule claque près du sol puis balaie vers la droite | 1,00 s | 0,40 s | 242 cm |

La Monture et le Porteciel n'attaquent pas.

## Autres clips

| Créature | Repos | Appel | Mort | En plus |
|---|---|---|---|---|
| Monture | 4,80 s | 0,80 s (elle se relève, les coutures se resserrent) | 0,70 s (elle s'effondre en étoffes) | |
| Porteciel | 2,40 s (vol sur place) | – | – | |
| Dragon | 5,00 s | 1,60 s (il se dresse et s'embrase de bleu) | 1,80 s (sur le flanc) | `Bond` 0,80 s |
| Figurant | 4,80 s | 0,90 s (le costume vide se remplit) | 1,40 s (il retombe à plat, le masque tombe en dernier) | |
| Pantin | 4,80 s (il pend à ses fils) | 0,90 s (la croix le hisse) | 1,30 s (les fils cassent) | |
| PlanteTir | 4,60 s | 0,90 s (elle pousse) | 1,20 s | |
| PlanteLiane | 5,00 s | 0,90 s (elle jaillit droite, puis s'enroule) | 1,30 s | |

## Assise de la Monture

Os à suivre : **`Selle`**, au milieu du siège. Au repos du squelette il est en (0, 0, 158), dans l'axe de la bête (y = 0).
Le plus simple est d'attacher le cavalier à cet os. Pour vérifier, sa position au fil de chaque clip :
x vers l'avant, z la hauteur (cm), i l'inclinaison (degrés, + = vers l'avant).

| Clip | 0 | 1/8 | 2/8 | 3/8 | 4/8 | 5/8 | 6/8 | 7/8 | fin |
|---|---|---|---|---|---|---|---|---|---|
| Repos z | 156,8 | 157,0 | 156,4 | 157,0 | 156,8 | 156,6 | 157,1 | 156,6 | 156,8 |
| Marche z | 152,6 | 152,4 | 154,2 | 154,4 | 152,6 | 152,4 | 154,2 | 154,4 | 152,6 |
| Marche x | 0,6 | 0,8 | -0,6 | -0,8 | 0,6 | 0,8 | -0,6 | -0,8 | 0,6 |
| Marche i | 0,9 | 0,3 | -0,9 | -0,3 | 0,9 | 0,3 | -0,9 | -0,3 | 0,9 |
| Course z | 156,4 | 153,7 | 150,5 | 148,9 | 149,6 | 152,3 | 155,5 | 157,1 | 156,4 |
| Course x | -0,8 | 0,4 | 1,4 | 1,5 | 0,8 | -0,4 | -1,4 | -1,5 | -0,8 |
| Course i | -1,5 | -2,4 | -1,6 | 0,5 | 2,7 | 3,6 | 2,8 | 0,7 | -1,5 |
| Appel z | 32,0 | 33,1 | 51,7 | 101,9 | 149,6 | 162,3 | 154,0 | 157,4 | 158,0 |
| Appel x | -4,0 | -5,1 | -7,9 | -3,9 | -0,4 | 0,2 | 0 | 0 | 0 |
| Appel i | 0 | 1,8 | 9,8 | 10,9 | 3,2 | -1,3 | 0 | 0 | 0 |
| Mort z | 158,0 | 158,6 | 128,7 | 91,9 | 54,3 | 33,4 | 32,9 | 32,0 | 32,0 |
| Mort x | 0 | -3,0 | -2,0 | -4,7 | -5,7 | -4,1 | -4,0 | -4,0 | -4,0 |
| Mort i | 0 | -5,0 | 2,3 | 7,0 | 5,2 | 0,4 | 0 | 0 | 0 |

Au repos, x reste entre -0,8 et 0,8 et l'inclinaison entre -0,4 et 0,4.
Au galop, le dos monte et descend de 8 cm et penche de 4 degrés au plus. Les sabots se posent à 0 (arrière gauche), 11 % (arrière droit), 40 % (avant gauche) et 52 % (avant droit) du clip ; les quatre sont en l'air de 79 à 100 %.

## À savoir pour les brancher dans le jeu

- **Monture** : ne faire monter le cavalier que vers la moitié de l'`Appel` (0,40 s) : avant, la selle est encore basse. Le tapis de selle porte la couleur d'équipe (`team=1`) ; c'est la seule matière d'équipe des sept créatures.
- **Porteciel** : le dessus du pont est à z = 0 et l'os `Passerelle` ne bouge jamais. Place libre sur le pont : x de -545 à 445, y de -136 à 136 ; rambardes à y = ±146, hautes d'environ 102, ouvertes sur les côtés entre x = -70 et x = 70 (pour sauter). Le ventre descend au plus bas à z = 305, et le bout des ailes à z = 20. Des lanières pendent sous le pont, jusqu'à z = -143 en vol.
- **Dragon** : les flammes bleues sont dans le modèle, cachées dans le corps ; elles ne sortent que pendant `Appel`. L'`Appel` dure 1,60 s : si le jeu le joue en 0,90 s, il ira presque deux fois plus vite.
- **Figurant** : le modèle fait déjà 165 cm, chapeau compris ; ne pas le réduire.
- **Pantin** : la croix de bois monte à 195 cm. La hauteur de barre de vie du jeu (180) tombe dans les fils : 215 conviendrait mieux.
- **PlanteTir** : la volée d'épines du clip sort de la fleur et y revient ; le vrai projectile est à faire partir par le jeu, à 40 % du clip.
- **PlanteLiane** : la gueule touche à 242 cm, plus loin que les 190 cm de portée réglés dans le jeu.
- **Plantes** : pendant `Appel`, elles partent de sous le sol (jusqu'à z = -168 pour PlanteTir et -256 pour PlanteLiane). Sur un pont ou un surplomb, on les verrait par-dessous.
