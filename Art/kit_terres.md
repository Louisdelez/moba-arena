# Pieces des Terres Decousues

## Construire (atelier 2, `Art/kit_terres_a.py`)

Fichiers : `Saved/Art/SM_S_<Nom>.mesh`, textures `T_S_<Nom>_C/_N/_M.png`. Cotes mesurees sur le maillage, en cm : X x Y x hauteur au-dessus du sol, puis triangles. Pivot au sol, au centre des cases ; pied enterre de 6 ; face vers +X. Directions et coordonnees : celles du jeu (Y deja inverse a l'export). Alpha de `_M` = lueur.

**Les 53 pieces sont pretes a importer. Tout a ete recuit le 23 decembre au soir sauf les sols, le chemin et le tapis (memes noms, memes cotes) : ce qui etait deja importe est a reimporter. Prevu pour une matiere a une seule face.**

### Murs (groupe 1)

- `MurBois_P` : 32 x 32 x 230, 136 tri - poteau : gros pieu, au centre de chaque case de mur
- `MurBois_B` : 50 x 32 x 207, 220 tri - bras : trois pieux et deux lisses, x de 0 a 50 ; un par voisine, tourne de 0, 90, 180 ou 270
- `MurPierre_P` : 34 x 34 x 250, 172 tri - poteau de blocs a chapeau
- `MurPierre_B` : 50 x 25 x 238, 206 tri - bras de moellons ; une pierre sur deux passe d'une case a l'autre
- `MurFort_P` : 34 x 34 x 270, 128 tri - poteau de pierre noire, clou d'etoile et points de fil lumineux
- `MurFort_B` : 50 x 25 x 253, 118 tri - bras noir ; la limite entre deux cases est recousue de fil lumineux
- `Cloture_P` : 33 x 33 x 95, 255 tri - piquet
- `Cloture_B` : 50 x 16 x 87, 92 tri - deux perches et un demi-piquet

### Portes (groupe 1) : dans l'axe Y, on passe le long de X. Vantail : pivot sur le gond, a poser a y = -45 du centre de la case ; il va de y = 0 a y = 89, ferme a 0 degre

- `PorteBois_C` : 44 x 104 x 230, 368 tri - cadre ; passage libre 76 x 199 ; une bobine pend au linteau du cote +X
- `PorteBois_V` : 13 x 92 x 201, 118 tri - vantail de planches ; pentures cote +X, traverses en Z cote -X
- `PortePierre_C` : 38 x 100 x 250, 222 tri - cadre ; passage libre 74 x 204
- `PortePierre_V` : 15 x 93 x 204, 112 tri - dalle gravee d'une aiguille des deux cotes
- `Portillon_C` : 29 x 104 x 100, 492 tri - deux poteaux ; passage 72
- `Portillon_V` : 8 x 86 x 84, 96 tri - battant de lattes ; meme gond, y = -45

### Sols (groupe 1) : dessus a z = 6 (chemin : 5), dessous nu. Melanger 0 et 1 au hasard SANS les tourner : leurs quatre bords se repondent

- `SolBois0` : 100 x 100 x 6, 10 tri - plancher, lames le long de Y
- `SolBois1` : 100 x 100 x 6, 10 tri - idem, autre dessin
- `SolPierre0` : 100 x 100 x 6, 10 tri - dallage, joints moussus
- `SolPierre1` : 100 x 100 x 6, 10 tri - idem, autre dessin
- `Chemin0` : 100 x 100 x 5, 10 tri - dalles usees dans la terre
- `Chemin1` : 100 x 100 x 5, 10 tri - idem, une dalle cassee
- `Passerelle` : 100 x 100 x 6, 74 tri - planches le long de X, longerons le long de Y, pieds jusqu'a z = -40 ; se prolonge des deux cotes
- `Tapis` : 195 x 200 x 3, 20 tri - tapis de laine, franges aux bouts Y, a poser sur un sol (+6)

### Premiers postes (groupe 1)

- `Feu` : 100 x 100 x 45, 1248 tri - feu de camp sans flamme ; braises lumineuses ; flamme du jeu au centre, z = 24
- `Etabli` : 100 x 200 x 105, 713 tri - le plateau est a z = 81 ; dosseret du cote -X, etau du cote -Y
- `Four` : 100 x 100 x 170, 1495 tri - gueule rouge et lingotiere cote +X (z = 40 a 75) ; fumee du jeu a x = -13, z = 172
- `Coffre` : 70 x 95 x 75, 392 tri - serrure cote +X ; d'une seule piece, le couvercle ne s'ouvre pas
- `Lit` : 100 x 200 x 75, 458 tri - oreiller du cote -Y ; dessus du matelas a z = 44
- `Torche` : 20 x 20 x 150, 496 tri - tete rougeoyante ; flamme du jeu a z = 146

### Autres postes

- `Enclume` : 93 x 93 x 90, 1494 tri - table de l'enclume a z = 87, corne du cote +Y ; fer rouge lumineux
- `Marmite` : 100 x 98 x 130, 1482 tri - trepied, ragout a z = 63 ; braises ; fumee du jeu au centre
- `Alambic` : 98 x 192 x 160, 2503 tri - foyer et cuivre du cote +Y, cuve et serpentin du cote -Y ; braises et fioles lumineuses
- `Metier` : 96 x 198 x 155, 817 tri - etoffe a demi tissee, face +X
- `GrandCoffre` : 90 x 190 x 95, 418 tri - deux serrures cote +X ; d'une seule piece
- `Tonneau` : 70 x 70 x 100, 232 tri - robinet cote +X
- `Lampadaire` : 48 x 34 x 230, 890 tri - lanterne lumineuse a x = 12, z = 189
- `Brasero` : 85 x 85 x 110, 1241 tri - braises a z = 100 ; flamme du jeu a z = 104
- `Mangeoire` : 68 x 190 x 60, 610 tri - auge le long de Y, foin et racines
- `Nid` : 78 x 76 x 28, 396 tri - trois oeufs
- `Puits` : 190 x 190 x 210, 2549 tri - treuil le long de Y, eau a z = 27, toit de bardeaux
- `Epouvantail` : 68 x 99 x 190, 1770 tri - regarde +X
- `Pics` : 96 x 96 x 45, 336 tri - pieux croises, pointes vers +X et vers -X ; on marche dessus
- `Table` : 90 x 180 x 82, 524 tri - plateau a z = 62
- `Chaise` : 45 x 45 x 48, 270 tri - tabouret a trois pieds
- `Etagere` : 46 x 95 x 170, 710 tri - face +X, dos plein cote -X
- `Statue` : 80 x 80 x 210, 2129 tri - couturiere voilee, face +X ; fil lumineux
- `Pot` : 45 x 42 x 71, 742 tri - grand pot recousu, plante et fleurs
- `Banniere` : 34 x 90 x 250, 896 tri - etoffe face +X, visible aussi de dos

### Pieces maitresses

- `TourBois` : 190 x 190 x 430, 3892 tri - guet de rondins ; arbalete au sommet, pointe vers +X, trait a x = 72, z = 370
- `TourPierre` : 195 x 195 x 480, 3562 tri - archeres eclairees, porte cote +X ; double arbalete, tir a x = 80, z = 441
- `TourEtoile` : 195 x 195 x 540, 7396 tri - gardienne ; cristal du baton a x = 58, y = 50, z = 492 : c'est de la que part le tir
- `Foyer` : 190 x 190 x 210, 4861 tri - coeur de lumiere a x = -20, z = 88 ; banc du cote -Y ; ouvert vers +X
- `Balise` : 190 x 190 x 270, 5751 tri - arche dans l'axe Y, on la regarde le long de X ; lumiere au centre, z = 115
- `AutelFils` : 290 x 290 x 190, 6941 tri - metier face +X ; cinq bobines vides en arc, voir la table ci-dessous

Bobines de `AutelFils` (centre, z du dessous ; rayon 16, haut 42 ; le fil gagne se pose entre z + 9 et z + 33, rayon 13) : (31, 108, 46), (93, 70, 39), (112, 0, 34), (93, -70, 39), (31, -108, 46)

## Nature et grottes

**Atelier 3 terminé : 67 pièces, toutes exportées.** Planche : `Saved/Art/preview/planche_kit_terres_b.png`. Changées depuis la première note de cette section, à réimporter : `GGemme0/1`, `GCristal0/1` et les seize cultures (`Ble`, `Carotte`, `Courge`, `Lin`, relevées pour sortir du labour).

`Art/kit_terres_b.py`, aperçus `Saved/Art/preview/SM_S_<Nom>.png` (trois quarts, vue du jeu, autre côté). Cotes en cm : X x Y x hauteur au-dessus du sol. Pied enterré de 6 au plus. Pivot au sol, au centre des cases. Alpha de `_M` = lueur, alpha de `_C` = 0 partout.

### Filons (roche sombre commune, une case, bloquent)

- `GPierre0` : 120 x 120 x 110 - 1132 tri, texture 1024 - rocher gris clair fendu en deux, cassure pâle, éclats de silex
- `GPierre1` : 120 x 120 x 110 - 945 tri, texture 1024 - bancs de roche grise empilés
- `GCharbon0` : 120 x 114 x 110 - 902 tri, texture 1024 - bancs dressés, deux veines de houille noire en pavés
- `GCharbon1` : 120 x 120 x 110 - 1157 tri, texture 1024 - tas de houille noire luisante qui crève sa gangue
- `GCuivre0` : 120 x 120 x 110 - 1280 tri, texture 1024 - boule de vert-de-gris en grains, éclats de cuivre orange
- `GCuivre1` : 120 x 120 x 110 - 1150 tri, texture 1024 - roche verdie fendue par une veine de cuivre orange
- `GFer0` : 120 x 120 x 110 - 1310 tri, texture 1024 - roses de tablettes gris bleu serrées comme des pages, gangue de rouille
- `GFer1` : 120 x 120 x 110 - 1299 tri, texture 1024 - une grande rose de fer dressée, gangue de rouille
- `GLune0` : 120 x 120 x 110 - 1407 tri, texture 1024 - cornes d'argent pâle, rainure bleue [LUEUR]
- `GLune1` : 120 x 120 x 110 - 1346 tri, texture 1024 - un grand croissant d'argent et quatre petits [LUEUR]
- `GEtoile0` : 120 x 120 x 110 - 1235 tri, texture 1024 - étoile d'aiguilles or blanc qui rayonnent [LUEUR]
- `GEtoile1` : 120 x 120 x 110 - 1170 tri, texture 1024 - grande lame d'or blanc plantée dans une roche fendue [LUEUR]
- `GGemme0` : 120 x 120 x 110 - 1458 tri, texture 1024 - géode ouverte, bord d'agate pâle, rubis dedans [LUEUR faible]
- `GGemme1` : 120 x 120 x 110 - 1459 tri, texture 1024 - deux géodes, rubis dedans et au pied [LUEUR faible]
- `GCristal0` : 120 x 120 x 110 - 1148 tri, texture 1024 - gerbe de prismes violets (cristal d'essence) [LUEUR]
- `GCristal1` : 120 x 120 x 110 - 1140 tri, texture 1024 - deux colonnes violettes qui se croisent [LUEUR]
- `GArgile` : 119 x 118 x 74 - 1156 tri, texture 1024 - talus brun entamé, trois gradins d'argile brique taillés à la bêche, paquets au pied

### À ramasser

- `Cailloux` : 90 x 66 x 32 - 464 tri, texture 512 - douze pierres, une fendue, deux silex
- `Branche` : 108 x 78 x 22 - 456 tri, texture 512 - branche morte fourchue
- `Herbes` : 106 x 105 x 101 - 999 tri, [PEINT PAR SOMMET, sans texture, vent] - touffe de hautes herbes à épis
- `BuissonPlein` : 104 x 101 x 85 - 1518 tri, [PEINT PAR SOMMET, sans texture, vent] - buisson sombre, grappes de baies rouges
- `BuissonVide` : 104 x 101 x 79 - 938 tri, [PEINT PAR SOMMET, sans texture, vent] - le même buisson, feuille pour feuille, sans les baies
- `Champignons` : 62 x 56 x 29 - 995 tri, texture 512 - sept champignons bruns sur un bout de bois
- `CarottesSauvages` : 72 x 78 x 46 - 962 tri, [PEINT PAR SOMMET, sans texture, vent] - quatre touffes, collets orange, deux ombelles blanches
- `Dune` : 107 x 106 x 44 - 681 tri, texture 512 - tas de sable à arête vive, rides de vent
- `BoisMort` : 110 x 89 x 66 - 1144 tri, texture 1024 - deux bûches mortes, bouts cassés, moignons, champignons en étagère (gisement « souche »)
- `SouchePetite` : 84 x 76 x 44 - 710 tri, texture 512 - souche abattue, cernes, racines, copeaux (ce qui reste d'un arbre coupé)
- `Pousse` : 39 x 38 x 54 - 830 tri, [PEINT PAR SOMMET, sans texture, vent] - jeune arbre lié à un tuteur
- `Pousse2` : 96 x 101 x 164 - 1025 tri, [PEINT PAR SOMMET, sans texture, vent] - jeune arbre au feuillage clairsemé

### Cultures (une case, trois rangs selon X, sur les crêtes du labour ; à poser à z = 0 : le pied est déjà relevé de 3 à 5 pour sortir de la terre)

- `Ble0` : 99 x 89 x 19 - 252 tri, [PEINT PAR SOMMET, sans texture, vent] - pousses
- `Ble1` : 106 x 103 x 42 - 648 tri, [PEINT PAR SOMMET, sans texture, vent] - herbe drue
- `Ble2` : 106 x 104 x 82 - 1290 tri, [PEINT PAR SOMMET, sans texture, vent] - tiges vertes, épis verts
- `Ble3` : 108 x 105 x 94 - 1440 tri, [PEINT PAR SOMMET, sans texture, vent] - MÛR : or, épis lourds
- `Carotte0` : 97 x 86 x 12 - 480 tri, [PEINT PAR SOMMET, sans texture, vent] - pousses
- `Carotte1` : 97 x 91 x 19 - 900 tri, [PEINT PAR SOMMET, sans texture, vent] - petites touffes
- `Carotte2` : 104 x 101 x 28 - 1386 tri, [PEINT PAR SOMMET, sans texture, vent] - touffes
- `Carotte3` : 103 x 100 x 42 - 1458 tri, [PEINT PAR SOMMET, sans texture, vent] - MÛR : neuf collets orange hors de terre
- `Courge0` : 62 x 77 x 9 - 136 tri, [PEINT PAR SOMMET, sans texture, vent] - deux feuilles, quatre plants
- `Courge1` : 49 x 53 x 23 - 819 tri, [PEINT PAR SOMMET, sans texture, vent] - rosette
- `Courge2` : 101 x 101 x 29 - 1536 tri, [PEINT PAR SOMMET, sans texture, vent] - lianes, fleurs jaunes, courgettes vertes
- `Courge3` : 91 x 92 x 45 - 1704 tri, [PEINT PAR SOMMET, sans texture, vent] - MÛR : trois courges orange à côtes
- `Lin0` : 98 x 89 x 14 - 252 tri, [PEINT PAR SOMMET, sans texture, vent] - pousses
- `Lin1` : 98 x 91 x 39 - 810 tri, [PEINT PAR SOMMET, sans texture, vent] - brins fins
- `Lin2` : 104 x 100 x 64 - 945 tri, [PEINT PAR SOMMET, sans texture, vent] - tiges droites, boutons bleutés
- `Lin3` : 105 x 101 x 71 - 1344 tri, [PEINT PAR SOMMET, sans texture, vent] - MÛR : nappe de fleurs bleues

### Terre labourée (bords identiques : les dalles se touchent sans joint, dans les deux sens ; ne pas tourner d'un quart de tour)

- `LabourSec` : 100 x 100 x 6 - 408 tri, texture 512 - trois sillons selon X, terre brune craquelée, brins de paille
- `LabourHumide` : 100 x 100 x 6 - 408 tri, texture 512 - les mêmes sillons, terre noire, eau au fond

### Grottes

- `EntreeGrotte` : 460 x 460 x 418 - 3024 tri, texture 1024 - gueule de roche ouverte vers +X, marches jusqu'au seuil (48 de haut), trou noir, étai, lanterne allumée [LUEUR]
- `SortieGrotte` : 259 x 258 x 420 - 1718 tri, texture 1024 - marches raides de +X vers -X (haut à 170), brèche claire en haut, jour posé sur les marches [LUEUR] ; le rai lui-même est à faire en lumière
- `Descente` : 280 x 280 x 62 - 2094 tri, texture 1024 - trou cerclé de pierres, échelle de corde côté -X, lueur froide au fond [LUEUR] ; le fond est à 2 au-dessus du sol plat
- `RocNoir0` : 180 x 180 x 230 - 729 tri, texture 1024 - bloc de paroi : éperon fendu
- `RocNoir1` : 180 x 180 x 230 - 756 tri, texture 1024 - bloc de paroi : bancs couchés
- `RocNoir2` : 180 x 180 x 230 - 637 tri, texture 1024 - bloc de paroi : colonnes brisées
- `Stalagmite0` : 102 x 113 x 150 - 903 tri, texture 512 - groupe de cinq concrétions pâles
- `Stalagmite1` : 122 x 126 x 227 - 1009 tri, texture 512 - une grande concrétion, une cassée, son bout au sol
- `Etai` : 100 x 300 x 264 - 1147 tri, texture 1024 - boisage de mine, passage selon X (200 de large au sol, 225 sous le chapeau au milieu)
- `ChampiLum0` : 94 x 91 x 64 - 1109 tri, texture 512 - bouquet de champignons larges, dessous sarcelle [LUEUR]
- `ChampiLum1` : 78 x 73 x 118 - 1085 tri, texture 512 - champignons hauts et grêles [LUEUR]
- `Ossements` : 152 x 97 x 48 - 1572 tri, texture 1024 - cage d'une grosse bête, son crâne, un crâne d'homme, os épars
- `Toile` : 239 x 226 x 45 - 2085 tri, [PEINT PAR SOMMET, sans texture, vent] - toile basse tendue entre quatre pierres, un cocon

### Lieux

- `Tombe` : 90 x 88 x 84 - 1255 tri, texture 1024 - le sac d'un mort : stèle de travers ceinte d'un fil d'or, sac fermé, tertre [LUEUR]
- `Balafre` : 300 x 201 x 60 - 2357 tri, texture 1024 - terres effilochées : le sol déchiré comme une étoffe, selon X, franges et points qui tiennent encore [LUEUR]
- `FilsPendus` : 130 x 58 x 300 - 1909 tri, [PEINT PAR SOMMET, sans texture, vent] - rideau étalé selon X, face au joueur : un lambeau de toile à 300 d'où pendent fils, boucles, bobines et aiguilles
- `RuineA` : 300 x 120 x 222 - 1875 tri, texture 1024 - pan de mur selon X, face à +Y (joueur), baie à moitié tombée, lierre
- `RuineB` : 300 x 120 x 222 - 1875 tri, texture 1024 - angle de mur selon X, face à +Y (joueur), porte, linteau tombé
- `CampTente` : 251 x 246 x 189 - 2182 tri, texture 1024 - abri de décousus ouvert vers +X, toile rapiécée, paillasse, feu froid
- `CercleBoss` : 1000 x 999 x 262 - 4254 tri, texture 2048 - onze pierres levées gravées dont une couchée, dalles au ras du sol, sceau au centre (r 145), fils d'or de l'une à l'autre ; intérieur libre jusqu'à r 340 [LUEUR]

### Peints par sommet, sans texture (à ajouter aux listes VC / vent de `Scripts/art_import.py`)

`SM_S_Herbes`, `SM_S_BuissonPlein`, `SM_S_BuissonVide`, `SM_S_CarottesSauvages`, `SM_S_Pousse`, `SM_S_Pousse2`, `SM_S_Ble0`, `SM_S_Ble1`, `SM_S_Ble2`, `SM_S_Ble3`, `SM_S_Carotte0`, `SM_S_Carotte1`, `SM_S_Carotte2`, `SM_S_Carotte3`, `SM_S_Courge0`, `SM_S_Courge1`, `SM_S_Courge2`, `SM_S_Courge3`, `SM_S_Lin0`, `SM_S_Lin1`, `SM_S_Lin2`, `SM_S_Lin3`, `SM_S_Toile`, `SM_S_FilsPendus`.

Les plantes sont déjà dans `VC`. Restent à ajouter : `SM_S_Toile` et `SM_S_FilsPendus` dans `VC`, et `SM_S_FilsPendus` aussi dans `SWAY` (sinon le rideau ne bouge pas).

Le vent est dans l'alpha des sommets (0 au pied et sur les fruits, 1 aux pointes ; pour `FilsPendus`, 0 en haut et 1 en bas) ; normales déjà tournées vers le ciel ; matière à deux faces.

### À savoir

- `SortieGrotte` : le jour est peint sur les marches et dans la brèche ; le rai lui-même demande une lumière dans le moteur.
- `EntreeGrotte` et `SortieGrotte` se lisent de face (+X) ; `SortieGrotte` montre sa brèche lumineuse par derrière aussi : l'adosser à la paroi.
- `RocNoir0/1/2` posés tous les 180 : la base est pleine, le haut laisse des vides ; tourner au hasard par quarts de tour et doubler la rangée si on ne doit rien voir derrière.
- `LabourSec` contre `LabourHumide` : la limite est nette, au bord de la case.
- `Descente` : posée sur un sol plat, le trou n'est pas creusé ; c'est la peinture qui fait la profondeur.

<!-- nature et grottes : fin -->
