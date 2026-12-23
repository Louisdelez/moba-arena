# Mission : pieces de decor des nouvelles cartes

Lis `Art/GUIDE_ATELIERS.md` (qualite, lanceur, interdits) puis regarde comment sont faites les pieces existantes : `Art/decor.py` (murs, barrieres, estrades), `Art/salissure.py`, `Art/vecu.py`, `Art/nature.py`, `Art/foret.py`, `Art/dallage.py`. Images du niveau voulu : `Captures/` (carte du Bois-sans-Aube) et `Saved/Art/preview/SM_MurB0.png`, `SM_Rempart0.png`, `SM_MarcheS0.png`.
Fichiers a toi : `Art/kit_val.py`, `Art/kit_pont.py`, `Art/kit_cratere.py`. Une fonction par piece. Meme cuisson et meme export que `decor.py` (fichier `Saved/Art/SM_K_<Nom>.mesh`, textures `T_K_<Nom>_C/_N/_M.png`, apercu dans `Saved/Art/preview`).
Style : heroic fantasy sombre, pierre et bois peints, usure, mousse, eclats, jamais lisse, jamais cartoon, formes franches en plans. Le jeu est vu de haut (camera a 56 degres, 14 m) : la face du dessus et la face tournee vers la camera (+Y du monde quand la piece est au nord d'un passage) comptent le plus. Tout est invente par nous : ne reprends pas un decor de jeu connu.
Reperes (centimetres) : pivot au sol, au milieu de la base ; les pieces longues (murs, marches, parapets) sont allongees sur Y, leur face vers +X (cote joueur), et leurs bouts se raccordent sans trou quand on les repete. Le pied descend de 40 sous z = 0 pour s'enterrer. Couleur d'equipe (`team=1` ou alpha de la couleur, comme `SM_PilierT`) seulement la ou c'est dit.
Un essai de chaque piece, regarde-la, corrige-la, puis version finale. Termine par trois planches `Saved/Art/preview/planche_kit_val.png`, `_pont.png`, `_cratere.png` et par `Art/kit_cartes.md` : une ligne par piece (nom, L x l x h, usage).

## Val d'Orsombre (5 contre 5 : vallee de moulins, forets, rivieres)
- `SM_K_Marche0..3` : grande marche de pierre, 200 (Y) x 84 (X) x 26 de haut, dessus use, nez ebreche, un peu de mousse. Pour des escaliers larges et propres mais vecus.
- `SM_K_Muraille0..1` : rempart de base, 300 (Y) x 130 (X) x 210 de haut, gros blocs, couronnement a merlons larges, lierre ; `SM_K_MurailleBout` : tour ronde basse de fin de rempart (diametre 210, haut 270) avec vasque.
- `SM_K_Borne` : borne de voie sculptee, 60 x 60 x 150. `SM_K_Colonne0..1` : colonnes brisees (hautes 260 et 120).
- `SM_K_Souche`, `SM_K_Racines0..1` : racines geantes qui debordent des talus (300 x 160 x 90). `SM_K_Galet0..2` : groupes de galets de riviere. `SM_K_Roseau0..1`, `SM_K_Nenuphar0..1` : plantes d'eau (peintes par sommet, comme `foret.py`).
- `SM_K_Falaise0..2` : pan de falaise 420 (Y) x 200 x 340, stratifiee, mousse en haut, pour border les fosses des grands monstres. `SM_K_FosseN` : couronne de pierres levees gravees pour la fosse du nord (rayon interieur 560, ouverte de 120 degres vers -X), `SM_K_FosseS` : couronne de racines et d'os pour la fosse du sud, meme mesure.
- `SM_K_Moulin` : moulin a eau en ruine (500 x 420 x 620), roue brisee ; `SM_K_Pontet` : petit pont de bois casse (380 x 160 x 90) ; `SM_K_Barque` ; `SM_K_Charrette` ; `SM_K_AutelMousse` (160 x 120 x 150).

## Pont de Givrenuit (une voie, pont de pierre gele au-dessus du vide)
- `SM_K_Parapet0..2` : garde-corps massif 300 (Y) x 90 x 130, glace et neige sur le dessus, le 2 est ebreche. `SM_K_ParapetCasse` : 300, a moitie effondre.
- `SM_K_PileGel` : gros pilier de pont avec brasero (140 x 140 x 320, flamme non modelisee, feu pose par le jeu a z = 330). `SM_K_Contrefort` : contrefort et arche sous le pont, vu de cote depuis le sud (600 large sur Y x 200 x 700 vers le BAS : z de -720 a 0).
- `SM_K_Geant0..1` : statue de guerrier-gardien a mi-corps, accoudee au pont depuis l'exterieur (420 x 360 x 460), visage barre de givre.
- `SM_K_DalleG0..2` : dalles de pont gravees d'entrelacs (260 x 260 x 14). `SM_K_Glacon0..2` : stalagmites de glace bleue (120 a 320 de haut). `SM_K_Congere0..2` : tas de neige allonges (260 x 130 x 45). `SM_K_Sapin0..2` : sapins enneiges tordus (500 a 800 de haut, peints par sommet comme `foret.py`). `SM_K_RocheG0..1` : rochers enneiges.
- `SM_K_Chaine` : grosse chaine tendue (400 long, en travers du vide), `SM_K_Banniere0..1` : etendard dechire sur mat (couleur d'equipe), `SM_K_Forge` : abri du marchand du froid (420 x 320 x 300, ouvert vers +X).
- `SM_K_Remede` : relique de soin a ramasser, coupe de glace luisante (70 x 70 x 80).

## Cratere de Verival (Dominion : ville-atelier autour d'une etoile tombee)
- `SM_K_Tour` : tour de conquete, socle rond (diametre 300, haut 60) + mecanisme de laiton et de pierre + cristal en haut (haut total 420) ; cristal et bagues en couleur d'equipe. C'est la piece la plus importante : elle doit se lire de loin, neutre, bleue ou rouge.
- `SM_K_Maison0..3` : ateliers et maisons de deux etages, toits d'ardoise et de cuivre, cheminees, enseignes (400 a 520 de cote, 380 a 520 de haut), chacun different. `SM_K_Tente0..1` : etals de marche. `SM_K_Muret0..1` : muret de brique 300 long.
- `SM_K_Cristal0..2` : grappes de cristaux de l'etoile (80 a 260 de haut, violet-bleu lumineux). `SM_K_Etoile` : l'etoile tombee, bloc de metal et de cristal a moitie enterre (700 x 600 x 420).
- `SM_K_Rail` : 400 de voie ferree droite, `SM_K_Wagon` : wagonnet plein de cristaux, `SM_K_Grue` : grue de bois et de cuivre (500 de haut), `SM_K_Tuyau` : tuyaux de cuivre (400 long), `SM_K_Caisse0..1`, `SM_K_Reverbere`.
- `SM_K_Autel` : grand socle grave au centre (diametre 700, haut 40). `SM_K_Vitesse` : dalle de vitesse (diametre 260, plate, chevrons lumineux).
