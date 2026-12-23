# Guide des ateliers d'icônes

Tu fabriques des icônes de jeu (objets, runes ou sorts d'invocateur) pour Moba Arena. Tout est fait par nous, de A à Z : aucune image trouvée, aucun pack, aucune marque ni dessin copié de League of Legends ou d'un autre jeu. Les idées écrites dans `Art/OBJETS.md` sont les nôtres ; tu peux les améliorer.

## Résultat attendu
- Une image par numéro : `Saved/Art/T_UI_I<n>.png` (objets), `T_UI_R<V><K>.png` (runes), `T_UI_S<n>.png` (sorts d'invocateur). Même taille, même cadrage et même absence de bord que celles qui existent déjà.
- Style : **peinture numérique d'heroic fantasy sombre**, comme une icône d'objet d'un grand MOBA d'aujourd'hui. Matière lisible (métal rayé, cuir usé, verre, os), lumière venue d'en haut à gauche, lisière de lumière froide, fond sombre coloré qui fait ressortir l'objet, un seul sujet, une seule couleur qui claque.
- À 38 pixels, on doit reconnaître l'objet d'un coup d'œil : silhouette simple, de travers (diagonale), qui remplit 80 à 90 % du cadre.
- Interdit : aplat lisse, pâte à modeler, jouet, dégradé vide, fond noir pur, symbole plat de type « application », texte.
- Deux icônes ne se ressemblent jamais : change l'angle, la forme du fond, la couleur, la matière. Les objets d'une même famille gardent un air de parenté (couleur ou motif).

## Outils
- `Art/icones.py` (outils communs : sculpture, rendu Cycles transparent, peinture par-dessus), `Art/icones_objets.py` (24 exemples complets, I15 à I38), `Art/icones_sorts.py` (sorts d'invocateur), `Art/runes_icones.py` (runes). **Lis-les d'abord**, puis réutilise leurs fonctions en les important ; ne modifie aucun de ces fichiers.
- Regarde les images existantes avant de commencer : `Saved/Art/T_UI_I7.png`, `T_UI_I25.png`, `T_UI_I27.png`, `T_UI_I36.png`, `T_UI_I14.png`. C'est le niveau minimum.
- Écris ton propre fichier (nom donné dans ta mission). Construis d'abord une petite bibliothèque (lames, flacons, gemmes, anneaux, armures, livres, plumes, flammes…), puis une fonction par icône.
- Rendu : `& 'E:\Moba Arena\Art\pool.ps1' -Max 1 -Timeout 900 'ton_fichier:lot0' 'ton_fichier:lot1'` (PowerShell, chemins absolus). Mets 6 à 10 icônes par lot. Un verrou commun à tout l'ordinateur limite le nombre de Blender : ta commande peut attendre son tour, c'est normal, ne la relance pas. Journaux : `Saved/Art/log_<fichier>_<lot>.txt`.
- Python simple : `D:\Programmes\Blender\5.3\python\bin\python.exe`.

## Méthode
1. Essaie 3 ou 4 icônes, monte une planche, **regarde-la** (outil Read sur le PNG) à 100 % et à 38 pixels, compare avec les icônes existantes, corrige.
2. Fais le reste par lots. Regarde chaque lot. Refais tout ce qui est flou, vide, trop sombre, trop lisse ou confus.
3. Termine par une planche complète `Saved/Art/preview/planche_<fichier>.png` avec les numéros.

## Règles
- Ne touche qu'à tes propres fichiers. Pas d'Unreal, pas de compilation, pas de code du jeu.
- Aucun téléchargement. Rien à lire sur le disque F:.
- N'arrête aucun programme que tu n'as pas lancé.
- Rapport final court : liste des images faites, celles dont tu n'es pas satisfait, chemin de la planche.
