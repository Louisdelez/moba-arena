# Kit des epreuves (Lice et Nuee)

Fait par `Art/kit_epreuves.py`. Fichiers `Saved/Art/SM_E_<Nom>.mesh`, `T_E_<Nom>_C/_N/_M.png` (alpha de `_M` : lueur ; alpha de `_C` : couleur d'equipe, sur les deux Banneroles seulement).
Repere : pivot au sol et au centre, face vers +X, le sud du jeu est +Y. X, Y et H en cm, mesures sur le modele leger. « Bas » : profondeur enterree ; 0 pour ce qui se ramasse, vole ou se deplace (pose juste sur z = 0).

| Piece | X | Y | H | Bas | Triangles | Texture | Usage |
|---|---|---|---|---|---|---|---|
| `RoseeO` | 110 | 110 | 95 | -20 | 2378 | 1024 | fleur de rosee ouverte : elle soigne |
| `RoseeF` | 93 | 93 | 86 | -20 | 1714 | 1024 | la meme refermee et eteinte (meme pied, memes feuilles : on peut echanger les deux) |
| `CardonO` | 120 | 120 | 105 | -20 | 2274 | 1024 | chardon gonfle : il projette |
| `CardonF` | 120 | 120 | 24 | -20 | 1294 | 1024 | le meme, eclate, a plat |
| `Pilier` | 150 | 150 | 559 | -20 | 2382 | 1024 | colonne de gres prete a tomber, elle penche vers +X |
| `PilierSol` | 559 | 169 | 130 | -13 | 2138 | 1024 | la meme couchee en trois morceaux le long de X, pied vers -X |
| `Passe` | 89 | 260 | 330 | -20 | 2601 | 1024 | anneau de pierre cousu ; on entre par la face X, vide de 170 x 270 |
| `Bobine` | 60 | 60 | 85 | 0 | 612 | 1024 | ce que laisse un champion tombe |
| `Colis` | 85 | 85 | 80 | -19 | 710 | 1024 | caisse a casser |
| `ColisR` | 110 | 110 | 100 | -20 | 808 | 1024 | la grande caisse, laiton et violet |
| `Piece` | 34 | 34 | 10 | 0 | 238 | 512 | trois pieces trouees |
| `Perle` | 26 | 26 | 26 | 0 | 80 | 256 | perle taillee, blanche : le jeu la teinte |
| `Carte` | 70 | 12 | 100 | 0 | 28 | 512 | carte debout, dos brode des deux cotes (Y), tranche lumineuse |
| `AimantP` | 60 | 60 | 70 | 0 | 454 | 512 | aimant de forgeron |
| `MineP` | 70 | 70 | 50 | 0 | 412 | 512 | mine de laiton |
| `SoinP` | 60 | 60 | 70 | 0 | 564 | 512 | fiole rouge et or |
| `Meule` | 150 | 150 | 34 | 0 | 624 | 512 | arme : meule lancee a plat |
| `Croissant` | 130 | 150 | 16 | 0 | 262 | 512 | arme : lame de lune a plat, tranchant vers +X |
| `Couteau` | 70 | 14 | 6 | 0 | 214 | 256 | arme : couteau de lancer, pointe vers +X |
| `LanceG` | 190 | 22 | 22 | 0 | 440 | 512 | arme : lance de givre, pointe vers +X |
| `Papillon` | 50 | 70 | 14 | 0 | 300 | 512 | arme : papillon de nuit, tete vers +X |
| `Corbeau` | 80 | 130 | 26 | 0 | 796 | 512 | arme : corbeau en pique, bec vers +X |
| `PotFeu` | 40 | 40 | 48 | 0 | 286 | 512 | arme : pot a feu |
| `Automate` | 90 | 80 | 105 | 0 | 902 | 512 | arme : automate sur trois pattes, canon vers +X |
| `Ronce` | 130 | 130 | 90 | 0 | 772 | 512 | arme : gerbe de ronces qui sort du sol |
| `Comete` | 90 | 60 | 60 | 0 | 570 | 512 | arme : comete, tete vers +X, traine vers -X |
| `Prisme` | 60 | 60 | 80 | 0 | 328 | 512 | arme : prisme dans son anneau |
| `Faucheuse` | 300 | 420 | 260 | 0 | 5520 | 2048 | machine : moissonneuse de guerre, faux vers +X |
| `Canon` | 420 | 200 | 230 | 0 | 2920 | 2048 | machine : canon de siege, gueule vers +X |
| `Fontaine` | 300 | 300 | 260 | -20 | 7293 | 2048 | machine : fontaine des marais, trois lanternes |
| `Givrier` | 220 | 220 | 330 | -20 | 5683 | 2048 | machine : coeur de glace en cage |
| `Metier` | 520 | 1100 | 780 | -20 | 3878 | 2048 | piece maitresse de la Lice, seize fils tendus, face vers +X |
| `Porte` | 160 | 520 | 460 | -20 | 1468 | 1024 | porte d'arene, passage selon X de 372 de large et 316 de haut sous la clef |
| `Herse` | 40 | 380 | 330 | 0 | 1356 | 1024 | rideau de fils rouges qui ferme la porte ; il se leve d'un bloc |
| `Tribune` | 300 | 600 | 260 | -20 | 704 | 1024 | gradins vers +X, a repeter tous les 600 ; assises a 51, 99 et 147, a X = 64, -8 et -80 |
| `Public0` | 61 | 60 | 136 | 0 | 561 | 512 | spectateur tasse sur ses genoux |
| `Public1` | 60 | 60 | 135 | 1 | 568 | 512 | spectateur au fanion leve |
| `Public2` | 61 | 60 | 134 | 1 | 549 | 512 | spectateur a la lanterne |
| `Public3` | 61 | 60 | 135 | 0 | 546 | 512 | spectateur large, chapeau conique de jonc |
| `Echoppe0` | 260 | 420 | 340 | -20 | 3360 | 1024 | echoppe des tissus et bobines, comptoir vers +X |
| `Echoppe1` | 260 | 420 | 340 | -20 | 2441 | 1024 | echoppe des armes et fioles, comptoir vers +X |
| `ForgeDons` | 360 | 300 | 330 | -20 | 2077 | 1024 | forge aux dons : foyer dore, soufflet, enclume |
| `CoffreR` | 150 | 210 | 170 | -20 | 426 | 1024 | coffre aux reliques, lueur blanche |
| `Bannerole0` | 60 | 130 | 520 | -20 | 413 | 1024 | mat a potence, etoffe d'equipe |
| `Bannerole1` | 60 | 130 | 520 | -20 | 442 | 1024 | crosse de bois, etoffe d'equipe fendue |
| `Vasque` | 130 | 130 | 190 | -20 | 1028 | 1024 | vasque a feu |
| `Menhir0` | 190 | 150 | 390 | -20 | 1529 | 1024 | pierre levee a spirale |
| `Menhir1` | 189 | 151 | 390 | -20 | 1417 | 1024 | pierre levee percee d'un chas |
| `Gerbe` | 150 | 150 | 170 | -20 | 1832 | 1024 | gerbe de ble liee d'or |
| `RideauT` | 60 | 640 | 520 | -20 | 1106 | 1024 | rideau de theatre dechire |
| `BlocGel` | 238 | 200 | 170 | -20 | 1867 | 1024 | bloc de glace taille, sangle de fer et neige |
| `Fosse` | 300 | 300 | 40 | -5 | 1285 | 1024 | bouche de lave froide, presque plate |

Pas encore faites : aucune.
