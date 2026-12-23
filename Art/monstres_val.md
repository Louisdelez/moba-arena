# Les monstres de la jungle du Val (carte 5 contre 5)

Quatorze bêtes. Modèles dans `Art/monstres_val.py`, squelettes et animations dans `Art/betes_val.py`.
Planche commune à la même échelle : `Saved/Art/preview/planche_monstres.png`.
Par bête : `V_SM_C_<Nom>.png` (modèle) et `A_C_<Nom>.png` (animations) dans le même dossier.

Fichiers exportés dans `Saved/Art` : `SM_C_<Nom>` (modèle et textures) et `SK_C_<Nom>.rig` (squelette et clips), mêmes formats que le loup et le golem.
Toutes regardent vers +X, pieds à z = 0, en centimètres.

Refaire une bête : `Art\pool.ps1 -Max 1 -Timeout 3400 'monstres_val:roncier rig=roncier'`.
Refaire seulement ses animations : `Art\pool.ps1 -Max 1 'betes_val:roncier'`. La planche : `'betes_val:planche'`.

## Tailles et vitesses

Taille = longueur × largeur × hauteur du modèle au repos, en cm. Rayon = rayon de collision conseillé.
Les durées sont arrondies à 1/30 de seconde à l'export (1,35 s devient 1,33 s) ; le fichier .rig contient aussi la vitesse de chaque marche.
Vitesse = celle à laquelle les pieds ne glissent pas quand le clip est joué à vitesse normale (cm/s).

| Bête | Taille | Rayon | Marche (durée, vitesse) | Course (durée, vitesse) | Triangles |
|---|---|---|---|---|---|
| Gardeau | 196 × 305 × 283 | 95 | 1,35 s, 65 | 0,80 s, 195 | 28 973 |
| Roncier | 214 × 245 × 253 | 90 | 1,05 s, 101 | 0,62 s, 300 | 30 000 |
| Crapaud | 203 × 240 × 163 | 100 | 0,95 s, 88 | 0,70 s, 157 | 29 498 |
| Rapace | 193 × 64 × 158 | 45 | 0,62 s, 122 | 0,44 s, 371 | 27 651 |
| Crabe | 144 × 153 × 96 | 60 | 0,66 s, 76 | 0,38 s, 172 | 28 444 |
| Vouivre | 637 × 932 × 342 | 170 | 1,50 s, 130 | 0,80 s, 448 | 67 997 |
| Silure | hors du sol : environ 760 × 780 × 561 | 230 | fixe | fixe | 67 752 |
| Givrette | 65 × 37 × 66 | 25 | 0,56 s, 60 | 0,40 s, 167 | 28 998 |
| Brumeloup | 262 (queue comprise) × 104 × 157 | 60 | 1,00 s, 114 | 0,56 s, 619 | 29 795 |
| Meulier | 154 × 218 × 213 | 85 | 1,30 s, 58 | 0,74 s, 187 | 30 046 |
| Meulot | 93 × 97 × 77 | 35 | 0,40 s, 116 | 0,30 s, 246 | 15 497 |
| Rapaceau | 84 × 47 × 82 | 28 | 0,40 s, 94 | 0,27 s, 370 | 24 598 |
| Vasard | 211 (mâchoires comprises) × 100 × 92 | 55 | 0,86 s, 47 | 0,42 s, 168 | 26 346 |
| Belier | 421 × 251 × 297 | 130 | 1,30 s, 104 | 0,72 s, 579 | 44 824 |

Les ailes de la Vouivre sont repliées en appui au sol : les 932 cm sont la largeur de pointe à pointe des ailes posées, pas l'encombrement du corps.

## Attaques

Instant d'impact = temps depuis le début du clip, à vitesse normale.

| Bête | Clip | Geste | Durée | Impact |
|---|---|---|---|---|
| Gardeau | Attaque | coup de poing droit | 1,15 s | 0,45 s |
| | Attaque2 | les deux poings au sol | 1,30 s | 0,52 s |
| Roncier | Attaque | coup de cornes | 1,00 s | 0,40 s |
| | Attaque2 | coup de griffe | 0,95 s | 0,40 s |
| Crapaud | Attaque | coup de langue (portée environ 120 cm devant la gueule) | 0,90 s | 0,36 s |
| | Attaque2 | bond et écrasement | 1,20 s | 0,50 s |
| Rapace | Attaque | coup de bec | 0,72 s | 0,29 s |
| | Attaque2 | saut, les serres devant | 0,95 s | 0,40 s |
| Crabe | Attaque | il prend peur et se tasse (aucun coup) | 1,70 s | aucun |
| Vouivre | Attaque | morsure | 1,10 s | 0,46 s |
| | Attaque2 | souffle | 2,20 s | jet de 0,88 s à 1,75 s |
| Silure | Attaque | claque de la main droite | 1,60 s | 0,72 s |
| | Attaque2 | coup de fouet des barbillons (jusqu'à x = 718) | 1,70 s | 0,78 s |
| | Attaque3 | il se dresse et engloutit (jusqu'à x = 733) | 2,30 s | 1,20 s |
| Givrette | Attaque | elle est contente et sautille (aucun coup) | 1,60 s | aucun |
| Brumeloup | Attaque | morsure | 0,90 s | 0,38 s |
| | Attaque2 | bond | 1,15 s | 0,51 s |
| Meulier | Attaque | poing droit | 1,25 s | 0,53 s |
| | Attaque2 | les deux poings au sol | 1,60 s | 0,74 s |
| Meulot | Attaque | il s'ouvre en deux et mord | 0,75 s | 0,31 s |
| Rapaceau | Attaque | coup de bec | 0,70 s | 0,27 s |
| Vasard | Attaque | il se dresse et cisaille | 1,05 s | 0,44 s |
| Belier | Attaque | coup de corne de côté | 1,30 s | 0,55 s |
| | Attaque2 | coup de bélier, le poteau ferré en avant | 1,70 s | 0,78 s |

## Autres clips

| Bête | Repos | Mort | En plus |
|---|---|---|---|
| Gardeau | 5,0 s | 2,2 s | |
| Roncier | 4,2 s | 1,9 s | |
| Crapaud | 4,0 s | 1,6 s | |
| Rapace | 4,6 s | 1,35 s | |
| Crabe | 4,6 s | 1,4 s | |
| Vouivre | 5,5 s | 2,6 s | `Vol`, boucle de 1,2 s, le corps à environ 118 cm du sol |
| Silure | 6,0 s | 3,4 s | |
| Givrette | 5,2 s | 2,2 s (elle s'endort) | |
| Brumeloup | 4,8 s | 1,8 s | `Appel`, hurlement de 2,6 s |
| Meulier | 5,4 s | 2,4 s (la meule se détache, roule et tombe à plat) | |
| Meulot | 3,6 s | 1,2 s | |
| Rapaceau | 4,0 s | 1,2 s | |
| Vasard | 5,0 s | 2,0 s | |
| Belier | 6,0 s | 2,8 s | |

## À savoir pour les brancher dans le jeu

- **`Vol` et `Attaque3`** ne sont pas dans la liste des clips connus de `MobaBeteAnim.cpp` : il faut les y ajouter pour que la Vouivre vole et que le Silure engloutisse.
- **Crabe** : il avance de côté. Le corps est tourné de 80 degrés à l'intérieur des clips Marche et Course ; le jeu le déplace vers +X comme les autres, sans rotation en plus.
- **Silure** : il sort d'une fosse. Le corps traverse le sol entre x = -480 et x = -170 et descend jusqu'à z = -320. Il faut un trou (ou de l'eau opaque) à cet endroit, sinon on voit la coupe avec le sol. Son origine (0, 0, 0) est sur la berge, 170 cm devant le bord avant de la fosse ; les mains s'appuient sur cette berge.
- **Brumeloup, le petit de la meute** : même modèle réduit à 0,6 environ. Multiplier aussi la vitesse de marche du clip par ce facteur.
- **Meulot** : il naît quand le Meulier meurt ; le faire apparaître vers la fin du clip Mort du Meulier, à côté de la meule tombée.
- **Couleur d'équipe** (`team=1`) : la gorge, la crête, les membranes et la pierre du front de la Vouivre ; les planches peintes du front et les chaînes du Belier.
