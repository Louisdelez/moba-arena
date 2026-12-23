# Mission : monstres et petites betes des nouvelles cartes

Lis `Art/GUIDE_ATELIERS.md` (qualite, lanceur, interdits ; partie « Fabriquer une creature »), puis `Art/units.py` et `Art/compagnons.py` (modeles, cuisson, export), `Art/squelette.py` et `Art/betes.py` (os, poids, cinematique inverse, clips : lis `loup`, `golem`, `araignee`, `rampant`).
Fichiers a toi : `Art/monstres_val.py` (modeles) et `Art/betes_val.py` (squelettes et clips, `from squelette import *`, meme facon de lancer que `betes.py`). Lance Blender pour les clips avec le lanceur commun : `& 'E:\Moba Arena\Art\pool.ps1' -Max 1 -Timeout 400 'betes_val:<nom>'`.
Chaque bete : modele `SM_C_<Nom>` cuit et exporte, puis squelette avec exactement les memes noms de clips que le loup et le golem dans `betes.py` (repos, marche, attaque(s), mort) et le meme format d'export. Une vraie marche, du poids, de la vie au repos. Regarde les planches d'animation et corrige : pieds qui glissent, membres qui se tordent, pieces qui se detachent.
Style : heroic fantasy sombre, peint, matieres usees, un peu inquietant, jamais mignon ni cartoon (sauf Givrette, attendrissante mais naturelle), jamais lisse. Tout est invente par nous : aucune ressemblance avec un monstre de jeu connu.
Face a +X, pieds a z = 0, centimetres.

1. `Gardeau` : gardien de source, colosse voute de galets, de vase et de roseaux, lanterne d'eau bleue enfermee dans la poitrine, longs bras. Haut 270. Pesant.
2. `Roncier` : bete de ronces rouge sombre, demarche de taureau dresse, epines, braises entre les tiges, cornes de bois brule. Haut 250.
3. `Crapaud` : gros crapaud des marais couvert de champignons luisants violets, dos de mousse, gorge qui gonfle. Haut 170, large 200. Marche par petits bonds.
4. `Rapace` : oiseau coureur sans vol, bec tranchant, plumes sombres et crete ocre, longues pattes. Haut 140. Course nerveuse.
5. `Crabe` : crabe de riviere qui porte une lanterne de pierre moussue sur le dos, pacifique, se deplace de cote. Haut 95, large 150. Clips : repos, marche, peur (attaque), mort.
6. `Vouivre` : dragon a deux pattes et deux grandes ailes-bras, ecailles et membranes. Long 620, haut 330 pose. La couleur des membranes, de la crete et de la gorge est une couleur d'equipe (`team=1`) : le jeu la teint selon l'element (braise, onde, roche, vent). Clips en plus : vol sur place (`Vol`), souffle (`Attaque2`).
7. `Silure` : la bete geante du nord, un silure colossal et centenaire, moussu, un vieux moulin brise et des roseaux sur le dos, longs barbillons, gueule enorme, deux nageoires avant comme des bras. L'avant du corps sort du sol de sa fosse (pas de marche : clips repos, attaque, `Attaque2` (barbillons), `Attaque3` (gueule), mort). Long visible 700, haut 520.
8. `Givrette` : petite marmotte des neiges a oreilles touffues, echarpe tricotee effilochee, curieuse. Haut 62. Clips : repos, marche, content (attaque), mort courte (s'endort).

Budget : 15 000 a 30 000 triangles pour 1 a 5 et 8, 45 000 a 70 000 pour Vouivre et Silure ; textures 2048 pour ces deux-la.
Termine par `Saved/Art/preview/planche_monstres.png` et par `Art/monstres_val.md` : nom, taille, rayon conseille, vitesse de marche du clip (cm/s), duree et instant d'impact de chaque attaque.
