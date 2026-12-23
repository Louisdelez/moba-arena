# Guide des ateliers (modeles, icones)

Tu fabriques une partie des images du jeu Moba Arena (heroic fantasy sombre, dans l'esprit de League of Legends et de la peinture d'Arcane). Tout est fait maison : aucun modele, aucune image, aucune police telechargee. Seule base permise : le corps humain libre deja installe (`base_blender/pack`), utilise par `anatomie.Chair` et `tete4`.

## A lire d'abord
1. `Art/CHAMPIONS.md` : les fiches. Celle de ton champion est le contrat (corps, tenue, arme, couleur, numero, sorts).
2. `Art/CONCEPTS.md` : le monde, les regles de dessin.
3. Un champion complet en exemple : `Art/h_vesper.py` (tete animale, manteau, arme) ou `Art/h_elwen.py` (visage humain, veste), puis `Art/heros4.py` (outils communs : manteau, fourrure, etiquette, oeil_bete, pelage, eclats, croquis, lance).
4. Outils : `Art/bd.py` (coque, plans, tailler, meche4, bague, perles, embleme...), `Art/anatomie.py` (Chair, tete4, peau4), `Art/armes.py` (tranche, courbe, filet_, poignee, bagues, acier_, braise_ : lames baties en zones nettes), `Art/champions.py` et `Art/heroes.py` (Vol, plaque, filet, panel, to_hand...).
5. Regarde les images des six premiers champions pour le niveau attendu : `Captures/Les six champions.png` et `Captures/2 Collection.png`.

## Regles de qualite (le joueur est exigeant, chaque point vient de ses remarques)
- Proportions humaines NORMALES : jamais de grosse tete, jamais de cartoon, jamais de pate a modeler lisse. Les membres suivent le mannequin (Manny ou Quinn), sinon les animations cassent.
- Formes taillees en plans, matieres usees, petits details utiles (coutures, rivets, sangles, accrocs), et des zones calmes a cote. Tenue asymetrique.
- Un seul trait fort par champion, lisible de loin ; UNE couleur qui claque, le reste sourd. Ni noir pur ni blanc pur.
- Rien de copie d'un jeu existant : ni nom, ni costume, ni arme reconnaissable. En cas de ressemblance avec un personnage connu, change la silhouette.
- L'arme est grande, finie, travaillee : tranchant clair, corps sombre, filets, coeur lumineux. C'est la premiere chose que le joueur regarde.
- Visage : regard dessine, expression, pas de poupee.
- Personnages adultes, tenues habillees (pas de tenue legere mise en avant).

## Fabriquer un champion
Fichier a toi seul : `Art/h_<nom>.py`, fonction `champion<N>()` qui rend `(o, T)`, meme squelette que `h_vesper.py` (`from heros4 import *`, `brancher(...)`, `principal(globals())`). L'arme se modele dans ton fichier (origine dans la paume, axe long sur Z) puis `to_hand(q, -1)` pour la main droite, `to_hand(q, 1)` pour la gauche.
Repere : personnage debout en pose de reference, face a -Y, centimetres, hauteur 180 environ. Chaque piece porte une etiquette de peau (`tag(q, "head")`, voir `Scripts/skin_tags.py`) : `auto` pour ce qui epouse le corps, `skirt`, `cape`, `hair`, `poncho` pour les tissus, `head`, `chest`, `pelvis`, `pad_l`, `hand_r`... pour les pieces rigides.
Budget : environ 126 000 triangles au total, le corps cache sous les vetements ne se modele pas.

Etapes, toujours avec le lanceur (jamais blender.exe directement) :
```
& 'E:\Moba Arena\Art\pool.ps1' -Max 2 -Timeout 300 'h_<nom>:croquis<N>'            # quelques secondes, couleurs a plat -> Saved\Art\preview\K<N>_face.png, _trois_quarts, _dos, _jeu, _portrait, _buste
$env:MOBA_RES='2048'; & '...\pool.ps1' -Max 2 -Timeout 500 'h_<nom>:champion<N>'     # essai peint -> C<N>_*.png
$env:MOBA_RES='4096'; & '...\pool.ps1' -Max 2 -Timeout 580 'h_<nom>:champion<N>'     # version finale
& '...\pool.ps1' -Max 2 -Timeout 300 'finition:<N>'                                  # coups de pinceau et usure (apres le 4096, une seule fois)
```
Le lanceur partage le PC entre tous les ateliers : une commande peut attendre une place, c'est normal. Lance les longues en arriere-plan (`run_in_background`) et avance sur le champion suivant pendant ce temps. Journaux : `Saved\Art\log_<script>_<travail>.txt`, erreurs `err_...`.
REGARDE chaque image produite (outil Read) et corrige : au moins trois tours de croquis avant de peindre, puis un vrai regard critique sur la version peinte (face, trois quarts, dos, portrait, jeu). Demande-toi : est-ce que ca tient a cote de Vesper et d'Elwen ?
Python : `D:\Programmes\Blender\5.3\python\bin\python.exe` (la commande `python` n'existe pas). PowerShell 5.1 : pas de `&&`.

## Icones de sorts
Fichier a toi : `Art/sorts_<nom>.py`, sur le modele de `Art/icones_sorts.py` (sujet rendu en 3D avec `photo`, repeint en 2D avec `Toile` : fond, halo, sujet, arc, feu, etincelles, fini). Cinq images par champion : `fini(T, "p<N>_P")` pour le passif, puis `p<N>_0`, `p<N>_1`, `p<N>_2`, `p<N>_3` (A, Z, E, R). Verifie dans `icones.fini` le nom de fichier exact ecrit dans `Saved\Art` : il doit finir par `T_UI_p<N>_P.png`, `T_UI_p<N>_0.png`...
256 x 256, plein cadre, sans bord, un seul sujet lisible a 40 pixels, fond sombre, couleur du champion. L'icone montre l'action du sort (l'etoile qui tombe, l'ancre qui part), pas un symbole abstrait. Cinq icones bien differentes entre elles : regarde-les ensemble en petit.

## Interdits
- Ne modifie AUCUN fichier partage (`heros4.py`, `bd.py`, `anatomie.py`, `armes.py`, `icones.py`, `pool.ps1`, `skin_tags.py`, `CHAMPIONS.md`...) ni les fichiers d'un autre atelier. S'il manque un outil, ecris-le dans ton fichier.
- Ne touche ni a `Source`, ni a `Scripts`, ni a `Content` ; ne lance pas Unreal : l'import dans le jeu est fait par le chef d'atelier.
- Ne supprime rien que tu n'as pas cree. N'arrete aucun programme que tu n'as pas lance.
- Pas de lecture du disque F:.
- Rien a telecharger, rien sur internet.

## Compte rendu final (court)
Pour chaque piece : fichiers ecrits, etat (croquis / peint 4096 / finition faite), nombre de triangles, ce qui te plait moins et ce qui n'est pas fini. Dis la verite, meme si une piece est moyenne.

## Fabriquer une creature ou un objet pose (atelier des compagnons)
Modeles statiques : `SM_C_<Nom>` pour ce qui vit ou se bat, `SM_P_<Nom>` pour les objets et projectiles. Exemples : `Art/soldats.py` (sbires, le niveau attendu : regarde `Saved\Art\preview\SM_MinionMelee.png` et `SM_MinionSuper.png`) et `Art/units.py` (loup, golem, araignee ; fonctions `reset`, `mats`, `piece`, `anim`, `done`).
Repere final : face a +X, pose au sol a z = 0, centimetres du jeu (un champion mesure 200). `U.done(o, "SM_C_Nom", 1024, distance, hauteur_visee)` cuit, exporte `Saved\Art\SM_C_Nom.mesh` et ses textures `T_C_Nom_C/_M/_N.png`, et fait l'apercu `Saved\Art\preview\SM_C_Nom.png`.
Animation par la matiere, portee par la couleur de sommet `anim` (R, G, B, A) :
- jambes d'un bipede : `anim(piece, 1.0 cote gauche | 0.0 cote droit, hauteur_de_hanche)` ; le code plie le genou et balance la jambe ;
- quadrupede : pattes en diagonale, groupes 0 et 1, meme fonction (voir `loup`) ;
- `piece(obj, 1, w)` bras droit ou aile droite, `piece(obj, 2, w)` bras gauche ou aile gauche, w = 0 a l'epaule et 1 au bout (nombre ou tableau par sommet) ; `piece(obj, 4, w)` etoffe qui flotte ; `piece(obj, 7)` canon ou tete de tir qui recule ; tout le reste `piece(obj, 0)`.
Couleur d'equipe : matiere avec `team=1` (voir `M["cloth"]` dans soldats.py), sur une petite partie seulement (ruban, tissu, cristal), pour distinguer les deux camps.
Budget : 12 000 a 30 000 triangles pour une creature, 1 500 a 8 000 pour un objet, 800 a 3 000 pour un projectile.
Ecris dans `Art/pivots_compagnons.md` une ligne par modele : nom, taille (L x l x H), epaule droite et epaule gauche en coordonnees du jeu (x avant, y a DROITE du personnage positif, z), hauteur de hanche, bouche de tir s'il y en a une.
