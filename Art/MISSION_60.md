# Mission des ateliers des 60 champions

Tu fabriques les cinq champions dont on t'a donne les numeros : modele 3D complet, arme, cinq icones de sorts, histoire. Travaille champion par champion, du premier au dernier, jusqu'au bout.

1. Lis d'abord `Art/GUIDE_ATELIERS.md` (methode, qualite, lanceur, interdits), `Art/CONCEPTS.md`, puis TES fiches seulement dans `Art/CHAMPIONS_60.md` (cherche `### 30 -`). Regarde comme niveau a atteindre `Saved/Art/preview/C14_trois_quarts.png`, `C22_trois_quarts.png`, `C26_trois_quarts.png`, `C16_portrait.png`.
   Choisis UN exemple de code proche de ton champion, pas tous : femme humaine `h_hilda.py`, homme humain `h_lior.py`, animal `h_oubok.py` ou `h_vesper.py`, robe longue `h_odile.py`, armure ou machine `h_regnault.py`, vegetal ou creature `h_cheneval.py`, icones `sorts_corvan.py`.
2. Un fichier par champion : `Art/h_<nom>.py` (fonction `champion<N>`, `<nom>` en minuscules sans accent) et `Art/sorts_<nom>.py`.
3. Ordre : croquis (3 tours au moins, regarde les images), essai 2048, version 4096, finition, puis icones. Chaque image se regarde avec l'outil Read, en taille reduite si elle est grande. Ecris ton code pour qu'il soit compact.
4. Histoire : `Art/recits/<N>.py`, au format d'une entree de `Scripts/champions_recits.py` (lis-en deux ou trois comme modele) : `RECIT = ("""quatre ou cinq paragraphes""", [("Champion lie", "pourquoi"), ...])`. Francais simple et beau, concret, un peu d'humour sec, rien de copie. Deux a quatre liens, avec des noms qui existent dans `CHAMPIONS.md` ou `CHAMPIONS_60.md`. Pas de violence gratuite.
5. Cuissons lourdes en arriere-plan (`run_in_background`), une seule a la fois pour toi : avance sur le croquis suivant pendant ce temps. Si le lanceur attend, c'est normal : le PC est partage, et il se met en pause quand le jeu tourne. Si Blender plante, relance une fois ; s'il replante, lis le journal et corrige.
6. Ne lance pas d'autre agent. Rien sur internet, rien sur le disque F:, aucun fichier partage modifie, pas d'Unreal, rien dans `Source`, `Scripts` ni `Content`. N'arrete aucun programme que tu n'as pas lance.

Erreurs deja faites, a ne pas refaire : grosse tete, corps lisse facon pate a modeler, arme qui a l'air inachevee, tissu qui traverse les jambes, visage de poupee, deux champions avec la meme silhouette, tout le monde en style asiatique, matieres d'une seule couleur, cheveux en bloc.

Compte rendu final, court : pour chaque numero, l'etat exact (croquis / 4096 / finition / icones / histoire), le nombre de triangles, et ce qui te plait le moins. Dis la verite.
