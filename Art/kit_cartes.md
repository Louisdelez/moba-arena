# Pieces des trois cartes

Fichiers : `Saved/Art/SM_K_<Nom>.mesh`, textures `T_K_<Nom>_C/_N/_M.png`. Cotes mesurees sur le maillage, en cm : Y x X x hauteur au-dessus du sol. Face vers +X, pied enterre d'environ 40. Toutes les directions sont celles d'Unreal (Y deja inverse a l'export).
Alpha de `_C` = couleur d'equipe, alpha de `_M` = lueur.
Peints par sommet, sans texture (a ajouter aux listes VC / vent) : Roseau0-1, Nenuphar0-1, Sapin0-2.

## Val d'Orsombre

- `Marche0` : 202 x 88 x 26 - marche entiere
- `Marche1` : 202 x 89 x 27 - marche en deux blocs
- `Marche2` : 203 x 89 x 26 - marche fendue
- `Marche3` : 202 x 89 x 26 - marche en trois blocs, ebrechee
- `Muraille0` : 302 x 147 x 217 - ligne de base, muret bas
- `Muraille1` : 310 x 146 x 219 - idem, plus de lierre et une breche en haut
- `MurailleBout` : 213 x 222 x 271 - tourelle de bout de muraille ; braises deja lumineuses, flamme du jeu au centre a z = 262
- `Borne` : 71 x 74 x 151 - borne de voie, moulin grave
- `Colonne0` : 134 x 164 x 262 - colonne brisee haute
- `Colonne1` : 244 x 153 x 119 - colonne brisee basse, chapiteau et tambour a terre
- `Souche` : 262 x 247 x 164 - souche avec cognee, lisiere de foret
- `Racines0` : 302 x 205 x 94 - amas de racines, bord de mur ou de foret
- `Racines1` : 323 x 201 x 97 - idem, plus dense
- `Galet0` : 161 x 120 x 22 - galets du gue, a semer dans l'eau
- `Galet1` : 128 x 116 x 20 - idem
- `Galet2` : 234 x 109 x 23 - idem, en trainee
- `Roseau0` : 159 x 161 x 198 - roseaux [PEINT PAR SOMMET, sans texture, vent]
- `Roseau1` : 150 x 162 x 134 - roseaux et iris [PEINT PAR SOMMET, sans texture, vent]
- `Nenuphar0` : 186 x 180 x 10 - nenuphars, pivot au niveau de l'eau [PEINT PAR SOMMET, sans texture]
- `Nenuphar1` : 188 x 173 x 17 - idem, en fleur [PEINT PAR SOMMET, sans texture]
- `Falaise0` : 465 x 276 x 345 - falaise de bord de carte, a poser tous les 420
- `Falaise1` : 451 x 264 x 354 - idem
- `Falaise2` : 456 x 274 x 344 - idem
- `FosseN` : 1430 x 1029 x 309 - couronne de pierres levees, rayon libre 560, ouverte de 120 degres vers -X, runes lumineuses
- `FosseS` : 1597 x 1318 x 273 - couronne de racines et d'os, rayon libre 550, meme ouverture vers -X, crane a l'oppose
- `Moulin` : 560 x 465 x 625 - moulin ruine, facade +X, roue brisee du cote -Y
- `Pontet` : 403 x 183 x 101 - ponton de bois casse, se franchit le long de Y
- `Barque` : 308 x 107 x 91 - barque echouee
- `Charrette` : 293 x 227 x 132 - charrette renversee, sacs
- `AutelMousse` : 166 x 139 x 160 - autel moussu : eau et bougies lumineuses

## Pont de Givrenuit

- `Parapet0` : 301 x 100 x 133 - garde-corps entier, a poser tous les 300
- `Parapet1` : 301 x 100 x 133 - idem, tresse
- `Parapet2` : 301 x 131 x 133 - idem, couronnement a demi emporte
- `ParapetCasse` : 318 x 191 x 133 - garde-corps ecroule du cote -Y, entier du cote +Y (se raccorde a un Parapet) ; eboulis jusqu'a x = 133
- `PileGel` : 147 x 144 x 331 - pile a brasero ; feu du jeu au centre a z = 330
- `Contrefort` : 601 x 303 x 736 vers le bas - sous le tablier, face +X, de z = -720 a 0, a poser tous les 600 (deux voisins ferment l'arche)
- `Geant0` : 437 x 334 x 472 - gardien barbu accoude, a l'exterieur du pont ; avant-bras vers z = 132, juste au-dessus d'un parapet
- `Geant1` : 436 x 333 x 452 - gardien au heaume couronne, epee plantee ; memes cotes
- `DalleG0` : 260 x 260 x 15 - dalle du tablier, rosace
- `DalleG1` : 260 x 260 x 15 - dalle du tablier, cadre carre
- `DalleG2` : 260 x 260 x 15 - dalle du tablier, bandes tressees
- `Glacon0` : 155 x 154 x 119 - stalagmites de glace, petites
- `Glacon1` : 218 x 219 x 212 - idem, moyennes
- `Glacon2` : 289 x 284 x 317 - idem, grandes
- `Congere0` : 260 x 156 x 58 - congere contre un parapet
- `Congere1` : 260 x 154 x 121 - congere et lance oubliee
- `Congere2` : 260 x 151 x 41 - congere en croissant
- `Sapin0` : 378 x 358 x 529 - sapin enneige [PEINT PAR SOMMET, sans texture, vent]
- `Sapin1` : 386 x 379 x 674 - idem [PEINT PAR SOMMET, sans texture, vent]
- `Sapin2` : 428 x 496 x 819 - idem [PEINT PAR SOMMET, sans texture, vent]
- `RocheG0` : 258 x 237 x 169 - rocher enneige dresse
- `RocheG1` : 304 x 227 x 98 - rocher enneige large
- `Chaine` : 430 x 50 x 26 - chaine tendue, a poser tous les 400 ; pivot sur son axe, donc a la hauteur voulue
- `Banniere0` : 160 x 92 x 366 - etendard dechire pendu, face +X, COULEUR D'EQUIPE
- `Banniere1` : 211 x 96 x 366 - etendard claquant vers -Y, COULEUR D'EQUIPE
- `Forge` : 464 x 325 x 316 - marchand : forge ouverte vers +X, feu lumineux
- `Remede` : 70 x 70 x 79 - coupe de glace de soin, contenu lumineux

## Cratere de Verival

- `Tour` : 307 x 307 x 422 - TOUR DE CAPTURE : cristal, anneaux et socle en COULEUR D'EQUIPE lumineuse (gris clair dans la texture, a teinter neutre / bleu / rouge)
- `Maison0` : 505 x 491 x 535 - maison d'horloger, ardoise et colombage
- `Maison1` : 500 x 474 x 517 - fonderie de brique, toit de cuivre verdi, porche ouvert
- `Maison2` : 452 x 452 x 495 - maison a observatoire, coupole de cuivre
- `Maison3` : 507 x 442 x 513 - maison d'alchimiste a verriere
- `Tente0` : 378 x 281 x 238 - etal de marche, auvent raye
- `Tente1` : 299 x 299 x 328 - etal rond, chapiteau raye
- `Muret0` : 304 x 73 x 96 - muret de brique, a poser tous les 300
- `Muret1` : 302 x 96 x 96 - idem, breche et cristaux
- `Cristal0` : 114 x 109 x 80 - cristaux lumineux, petits
- `Cristal1` : 160 x 177 x 150 - idem, moyens
- `Cristal2` : 253 x 272 x 262 - idem, grands
- `Etoile` : 728 x 622 x 409 - etoile tombee, centre de la carte, coeur lumineux
- `Rail` : 400 x 176 x 23 - voie droite, a poser tous les 400
- `Wagon` : 185 x 104 x 134 - wagonnet de cristaux ; roues a z = 20, a poser sur Rail au meme pivot
- `Grue` : 210 x 390 x 506 - grue de bois et cuivre, fleche vers +X
- `Tuyau` : 412 x 87 x 97 - conduites de cuivre, a poser tous les 400
- `Caisse0` : 146 x 89 x 120 - caisses empilees, posees a plat (pas de pied enterre)
- `Caisse1` : 148 x 114 x 75 - caisse ouverte de cristaux et tonneau
- `Reverbere` : 59 x 68 x 338 - reverbere a cristal ; lampe vers z = 260
- `Autel` : 702 x 703 x 51 - socle grave, dessus praticable a z = 40 ; seul le bouton central (rayon 20) monte a 51
- `Vitesse` : 264 x 264 x 7 - dalle de vitesse, chevrons lumineux vers +X

## Ile Recousue, lot B

- `FourVerre0` : 780 x 780 x 560 - four de verrier rond, gueule et coulee de verre vers +X, LUMINEUX
- `FourVerre1` : 780 x 779 x 560 - four de verrier eventre, bassin de verre fondu a ciel ouvert, LUMINEUX
- `GrandFour` : 1198 x 1200 x 898 - grand four, coupole de verre LUMINEUSE, huit cheminees, porte vers +X
- `MurSable0` : 311 x 402 x 300 - mur de terre battue effondre, breche, jarres de verre lumineuses ; a poser tous les 310
- `MurSable1` : 311 x 408 x 299 - idem, fenetre en ogive ; memes bouts, a poser tous les 310
- `Palmier0` : 365 x 386 x 620 - palmier penche [PEINT PAR SOMMET, sans texture, vent]
- `Palmier1` : 509 x 395 x 620 - deux palmiers croises [PEINT PAR SOMMET, sans texture, vent]
- `HautFourneau` : 960 x 960 x 980 - haut fourneau de Cindrefer, coulee vers +X, gueulard LUMINEUX
- `Halle0` : 899 x 700 x 432 - halle a quatre redents vitres, portail a engrenage vers +X, vitres lumineuses
- `Halle1` : 900 x 700 x 429 - halle a comble de cuivre cintre et lanterneau, deux cheminees, vitres lumineuses
- `Hangar0` : 878 x 501 x 419 - entrepot sur pilotis, grand toit releve, galerie de lanternes LUMINEUSES vers +X ; plancher vers z = 34
- `Hangar1` : 881 x 499 x 418 - hangar a deux nefs, barque en cale, guirlande de lanternes LUMINEUSES ; plancher vers z = 34
- `Ponton` : 402 x 203 x 51 - tablier de planches vers z = 42, bittes a 50 ; a poser bout a bout tous les 400
- `Lanternes` : 200 x 80 x 330 - mat a quatre lanternes LUMINEUSES, z = 230 a 290
- `Pyramide` : 1480 x 1480 x 860 - pyramide a degres, escalier vers +X, temple au sommet, jade lumineux
- `Terrasse` : 739 x 540 x 300 - terrasse a trois degres, escalier vers +X, dessus vers z = 225, autel, braseros de jade lumineux
- `Stele` : 160 x 90 x 320 - stele gravee, soleil et serpent, face vers +X
- `Loco` : 740 x 246 x 378 - locomotive sur sa voie, avant vers +Y dans le jeu (-Y dans Blender), foyer et fanaux lumineux
- `Voiture` : 740 x 246 x 335 - voiture sur la meme voie, a accrocher derriere la loco : meme axe, pas de 740, fenetres lumineuses
- `Grange` : 760 x 600 x 479 - grange des Marches, grand portail vers +X
- `Gradin0` : 402 x 404 x 311 - gradins de carriere, marches de 100 face vers +X, bloc detache ; a poser tous les 400
- `Gradin1` : 402 x 403 x 312 - idem, echelle et bloc equarri ; a poser tous les 400
- `ArbreGeant0` : 899 x 898 x 1149 - arbre geant, plate-forme vers z = 420, escalier en vis, lanternes de seve LUMINEUSES
- `ArbreGeant1` : 900 x 899 x 1149 - arbre geant a deux futs, porte dans le creux vers +X, deux plates-formes (z = 320 et 560), lanternes LUMINEUSES
- `Pilotis` : 418 x 420 x 430 - cabane de saunier sur pilotis, echelle et porte vers +X, fenetres lumineuses
- `Sel0` : 223 x 261 x 150 - croute de sel, cubes et plaques soulevees
- `Sel1` : 220 x 268 x 150 - croute de sel, colonnes autour d'un pieu mort
- `Colonnade` : 740 x 330 x 400 - colonnade noyee sur trois marches, un fut rompu, lampes d'onde lumineuses
- `Corail0` : 200 x 200 x 181 - corail branchu et gorgones
- `Corail1` : 200 x 200 x 180 - eponges a fond lumineux, corail cerveau, gorgone
- `TempleNoye` : 740 x 740 x 520 - rotonde noyee, dome-coquille creve vers l'avant, bassin et perle LUMINEUX, escalier vers +X
- `RocFlottant0` : 419 x 419 x 381 - rocher flottant, bas pointu a z = 60, arbre mort, fissures violettes lumineuses ; pivot au sol, donc a poser tel quel
- `RocFlottant1` : 421 x 419 x 380 - idem, bloc fendu et tour pendue a l'envers
- `Faille` : 520 x 200 x 560 - arche brisee face a +X, autre ciel LUMINEUX visible des deux cotes, fils de la Tisseuse
- `Haie` : 304 x 235 x 187 - haie taillee qui repart ; memes bouts, a poser tous les 300
- `Pommier` : 379 x 370 x 420 - pommier tordu [PEINT PAR SOMMET, sans texture, vent]

## Ile Recousue, lot A

- `CoffreC` : 110 x 79 x 85 - malle de bois et cuir, trois gros points de soie ; posee a plat (pas de pied enterre)
- `CoffreR` : 125 x 95 x 105 - malle riche, laiton et velours, fil d'or lumineux ; posee a plat
- `Etal` : 301 x 220 x 270 - marchand ambulant, charrette ouverte vers +X, fioles et lanternes lumineuses
- `Source` : 200 x 200 x 130 - vasque de soin, eau lumineuse
- `Ressort` : 240 x 240 x 34 - tremplin : toile lumineuse sur cercle de bois
- `Largage` : 150 x 150 x 210 - cocon de soie ouvert vers +X, malle et lueur doree dedans ; pied enterre de 17 seulement
- `Couture0` : 430 x 249 x 251 - crete recousue, points obliques ; a poser tous les 400, les trois variantes se suivent dans n'importe quel ordre
- `Couture1` : 417 x 247 x 252 - idem, points croises
- `Couture2` : 420 x 251 x 258 - idem, un point rompu et une agrafe d'os
- `Fil` : 640 x 90 x 330 - point de couture geant en arche le long de Y ; a tourner de 90 degres pour enjamber une Couture (dessous du cable vers z = 280 au milieu)
- `Aiguille` : 158 x 160 x 899 - aiguille d'os et d'argent plantee, chas en haut, fil qui pend ; pied enterre de 60
- `Noeud` : 900 x 900 x 620 - centre de la carte, autel de la Tisseuse ; plateau a z = 53 (rayon 375), marche a z = 25 au bord, socle central (rayon 88) a z = 110
- `PierreLevee` : 400 x 400 x 380 - pierres levees liees de soie, signes lumineux vers +X
- `Enceinte0` : 306 x 302 x 396 - mur a creneaux, a poser tous les 300 ; chemin de ronde a z = 331 ; flancs +-Y nus, toujours les cacher par un module ou par EnceinteBout
- `Enceinte1` : 309 x 302 x 396 - idem, contrefort, etendard et merlon ebreche
- `EnceinteBout` : 330 x 330 x 480 - tour de bout a brasero lumineux ; centre a 315 du centre du dernier module ; chemin de ronde a z = 329
- `Immeuble0` : 640 x 640 x 600 - Noctaine, boutique a store, toit de zinc brise ; trottoir compris (z = 9)
- `Immeuble1` : 640 x 640 x 600 - Noctaine, cafe d'angle, rotonde a dome cote +Y ; trottoir compris
- `Immeuble2` : 640 x 640 x 600 - Noctaine, atelier de costumes, rosace en toile, verriere cote -Y ; trottoir compris
- `Theatre` : 1450 x 900 x 820 - grand theatre de Noctaine, marquise et perron (marches a z = 10, 20, 30) vers +X
- `Donjon` : 1200 x 1200 x 1050 - forteresse de Hautegarde, porte vers +X
- `Caserne0` : 640 x 620 x 470 - Hautegarde, galerie de bois et ratelier d'armes vers +X
- `Caserne1` : 640 x 620 x 470 - Hautegarde, trois portes d'ecurie vers +X, tour de guet cote +Y
