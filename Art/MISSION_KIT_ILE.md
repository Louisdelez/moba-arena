# Mission : pieces de decor de l'Ile Recousue (mode Survie, cinquante combattants)

Lis `Art/GUIDE_ATELIERS.md` (qualite, lanceur, interdits), `Art/MISSION_KIT.md` (reperes, export, style : tout reste valable) et `Art/kit_cartes.md` (ce qui existe deja, a ne pas refaire). Regarde `Saved/Art/preview/planche_kit_val.png` et `planche_kit_pont.png` : c'est le niveau attendu.

**L'idee de la carte.** La Tisseuse, araignee geante, a arrache un morceau a chacun des seize royaumes des champions et les a recousus en une seule ile. Chaque region garde son architecture ; la ou deux morceaux se touchent, on voit de vraies coutures geantes : roche fendue, fil de soie tendu, aiguilles plantees. Heroic fantasy sombre, pierre et bois peints, usure, salete, formes franches ; jamais lisse, jamais cartoon, rien de repris d'un jeu connu.

Meme methode que le kit precedent : une fonction par piece, un essai regarde et corrige, puis la version finale. Fichiers `Saved/Art/SM_K_<Nom>.mesh` et `T_K_<Nom>_C/_N/_M.png`, apercus dans `Saved/Art/preview`. Pivot au sol au centre, pied enterre de 40, face vers +X, longueur sur Y. Vue du jeu : camera a 56 degres, 14 m : le dessus et la face sud comptent le plus. Alpha de `_M` = lueur (fenetres, feux, verre, soie).
Budget : objets repetes 1 500 a 4 000 triangles, grands batiments uniques 12 000 a 22 000. Textures 1024 pour les petites pieces, 2048 pour les batiments.
Dimensions en cm : X x Y x hauteur. Chaque piece doit tenir DANS ces cotes (le jeu arrete les joueurs a cet endroit exactement), sans depasser de plus de 5 %.

## Lot A - `Art/kit_ile_a.py`
Objets du jeu, d'abord (vus en permanence, ils doivent se reconnaitre en une demi-seconde) :
- `CoffreC` 80 x 110 x 85 : malle de voyage en bois et cuir, fermee par trois gros points de couture. `CoffreR` 95 x 125 x 105 : malle riche, laiton et velours sombre, fil d'or lumineux.
- `Largage` 150 x 150 x 210 : cocon de soie qui contient une malle, encore suspendu a ses fils ; lueur doree a l'interieur.
- `Etal` 220 x 300 x 270 : charrette de marchand ambulant, auvent rapiece, fioles, rouleaux, lanterne ; ouverte vers +X. `Source` diametre 200, haut 130 : vasque ou coule une eau lumineuse.
- `Ressort` diametre 240, haut 34 : toile d'araignee tendue sur un cercle de bois, qui sert de tremplin.
Coutures : `Couture0`, `Couture1`, `Couture2` 260 x 420 x 250 : crete de roche fendue en deux, recousue ; les bouts se raccordent (a poser tous les 400). `Fil` 90 x 640 x 330 : un seul point de couture geant, cable de soie torsadee qui passe en arche au-dessus d'une crete, plante des deux cotes. `Aiguille` 160 x 160 x 900 : aiguille d'os et d'argent plantee dans le sol, chas en haut, fil qui pend.
Centre de la carte : `Noeud` diametre 900, haut 620 : autel de la Tisseuse, araignee de pierre et de bobines sur un plateau, soie lumineuse. `PierreLevee` diametre 400, haut 380.
Noctaine (capitale de theatres, toits de zinc, lampes a gaz) : `Theatre` 900 x 1450 x 820, facade a colonnes et marquise vers +X ; `Immeuble0`, `Immeuble1`, `Immeuble2` 640 x 640 x 600, toits de zinc, lucarnes, vitrines, tous differents.
Hautegarde (forteresse de ponts et de falaises, bleu petrole et pierre claire) : `Donjon` 1200 x 1200 x 1050 ; `Caserne0`, `Caserne1` 620 x 640 x 470 ; `Enceinte0`, `Enceinte1` 290 x 300 x 400, mur epais a creneaux qui se repete tous les 300 ; `EnceinteBout` 330 x 330 x 480.

## Lot B - `Art/kit_ile_b.py`
Sahr-Vey (cite du desert ou l'on souffle le verre) : `FourVerre0`, `FourVerre1` diametre 780, haut 560 : four rond de brique crue, bouches de feu, verre orange ; `GrandFour` diametre 1200, haut 900, coupole de verre ; `MurSable0`, `MurSable1` 400 x 310 x 300, terre battue effondree, a repeter ; `Palmier0`, `Palmier1` hauts de 620 (peints par sommet comme les arbres).
Cindrefer (guilde de mecaniciens) : `HautFourneau` 960 x 960 x 980, `Halle0`, `Halle1` 700 x 900 x 430.
Hoshira (port flottant aux mille lanternes) : `Hangar0`, `Hangar1` 500 x 880 x 420 ; `Ponton` 200 x 400 x 50 ; `Lanternes` 80 x 200 x 330, mat a quatre lanternes.
Tlaccan (temples dans la foret) : `Pyramide` 1480 x 1480 x 860, a degres, vegetation, sanctuaire lumineux en haut ; `Terrasse` 540 x 740 x 300 ; `Stele` 90 x 160 x 320.
Les Marches (plaines sans loi, trains fantomes) : `Loco` 250 x 740 x 380, `Voiture` 250 x 740 x 330 (meme voie, a la suite), `Grange` 600 x 760 x 480.
Grom (carrieres) : `Gradin0`, `Gradin1` 400 x 400 x 300, blocs tailles, traces d'outils, a repeter.
Les Canopees d'Ilune : `ArbreGeant0`, `ArbreGeant1` tronc de 480 de diametre, haut 1150, plate-forme et lanternes de seve ; la couronne ne depasse pas 900 de large.
Sel-Morne (marais sale) : `Pilotis` 420 x 420 x 430, cabane sur pilotis ; `Sel0`, `Sel1` 260 x 220 x 150, croutes de sel.
Lys-Profonde (cite noyee) : `Colonnade` 330 x 740 x 400 ; `Corail0`, `Corail1` 200 x 200 x 180 ; `TempleNoye` 740 x 740 x 520.
L'Envers (monde a l'envers) : `RocFlottant0`, `RocFlottant1` diametre 420, haut 380, bas pointu, flotte a 60 du sol ; `Faille` 200 x 520 x 560, arche brisee ou l'on voit un autre ciel (lueur violette).
Orsombre (vergers) : `Haie` 240 x 300 x 190, haie taillee qui repart, a repeter ; `Pommier` haut 420 (peint par sommet).

Termine par `Saved/Art/preview/planche_kit_ile_a.png` (ou `_b`) et ajoute une section `## Ile Recousue, lot A` (ou B) a `Art/kit_cartes.md` : une ligne par piece, cotes mesurees, usage. Un seul Blender a la fois (`pool.ps1 -Max 1`).
