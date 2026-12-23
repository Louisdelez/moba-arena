# Les deux épreuves : la Lice et la Nuée (demande du 2026-12-23)

Deux modes de jeu courts, avec tous les champions.

**La Lice des Huit Fils.** Huit duos, chaque duo tenu par un fil. On se bat deux contre deux dans de petites arènes ; entre deux combats, tout le monde se retrouve au **Marché du Métier**, une place autour d'un métier à tisser géant, pour acheter et choisir des *broderies* (améliorations). Perdre raccourcit le fil. Le dernier duo dont le fil tient a gagné.
Huit arènes de 40 m : un cloître moussu, une cour de givre, des piliers d'ocre dans le désert, un étang aux lotus, une forge froide, un théâtre effiloché, une lande aux menhirs, un champ moissonné.

**La Nuée.** Seul ou jusqu'à quatre contre des centaines de créatures, quinze minutes, puis un boss. Les armes tirent toutes seules, on ramasse des perles de lumière, on choisit une carte à chaque niveau. Quatre champs de bataille : moisson noire, dunes, marais aux lanternes, front des cendres.

**Vue.** Caméra à 56 degrés, à 14 m (17 m dans la Nuée) : le dessus et la face sud (+Y, vers l'écran) comptent le plus. Un champion mesure 200 cm.
**Style.** Heroic fantasy sombre, peint, usé, sale, formes franches, une seule couleur qui claque par pièce. Jamais lisse, jamais jouet, jamais mignon, jamais cartoon. Rien de repris d'un jeu connu.

Lis d'abord `Art/GUIDE_ATELIERS.md` (qualité, lanceur, interdits), puis ta partie. Python : `D:\Programmes\Blender\5.3\python\bin\python.exe`. Un seul Blender à la fois par atelier (`pool.ps1 -Max 1`) : un verrou commun à tout le PC fait attendre ton tour, c'est normal, ne relance pas. Pas d'Unreal, pas de code du jeu, rien à télécharger, rien à lire sur F:, ne touche qu'à tes fichiers, n'arrête aucun programme que tu n'as pas lancé.

## Atelier A - pièces de la Lice et de la Nuée : `Art/kit_epreuves.py`
Lis `Art/MISSION_KIT.md`, `Art/MISSION_KIT_ILE.md` (repères, export) et `Art/kit_terres_a.py` ; reprends ses fonctions en les important. Regarde `Saved/Art/preview/planche_kit_ile_a.png` et `planche_kit_terres_b.png` : c'est le niveau attendu.
Fichiers `Saved/Art/SM_E_<Nom>.mesh` et `T_E_<Nom>_C/_N/_M.png` (alpha de `_M` = lueur). Pivot au sol, au centre ; pied enterré de 20 cm ; face vers +X ; cotes en cm : X x Y x hauteur, à 5 % près.
Dans cet ordre (les premières pièces sont les plus importantes) :

Ce qui sert à jouer, et doit se reconnaître en une demi-seconde (textures 512 à 1024, 600 à 3 000 triangles) :
1. `RoseeO` 110 x 110 x 95 : fleur de rosée ouverte, grande corolle bleu-vert lumineuse, goutte qui brille au cœur (elle soigne). `RoseeF` : la même, refermée et éteinte.
2. `CardonO` 120 x 120 x 105 : gros chardon gonflé, violet et or, prêt à éclater (il projette ceux qui le touchent). `CardonF` : le même, vidé, à plat.
3. `Pilier` 150 x 150 x 560 : colonne de grès ocre fendue, prête à tomber. `PilierSol` 560 x 170 x 130 : la même, couchée et cassée en trois, le long de X.
4. `Passe` 90 x 260 x 330 : anneau de pierre cousu de fil lumineux, on y entre par la face X ; l'intérieur est vide (le jeu y met la lumière).
5. `Bobine` 60 x 60 x 85 : bobine de fil lumineux renversée : ce que laisse un champion tombé, pour qu'on le relève.
6. `Colis` 85 x 85 x 80 : caisse de bois bardée, cousue, une lumière passe entre les planches (à casser pour ce qu'elle contient). `ColisR` 110 x 110 x 100 : la grande, laiton et violet.
7. `Piece` 34 x 34 x 10 : petit tas de trois pièces d'or trouées. `Perle` 26 x 26 x 26 : perle taillée, lisse et lumineuse (blanche : le jeu la teinte), 80 triangles. `Carte` 70 x 12 x 100 : carte debout, dos brodé d'or, tranche lumineuse. `AimantP` 60 x 60 x 70, `MineP` 70 x 70 x 50, `SoinP` 60 x 60 x 70 : aimant de forgeron, mine de laiton à pointes, fiole rouge et or.

Pour les armes de la Nuée (256 à 512, 150 à 900 triangles, sens de la marche vers +X) :
8. `Meule` 150 x 150 x 34 (à plat), `Croissant` 130 x 150 x 16 (lame de lune à plat), `Couteau` 70 x 14 x 6, `LanceG` 190 x 22 x 22 (lance de givre), `Papillon` 50 x 70 x 14, `Corbeau` 80 x 130 x 26 (ailes ouvertes, en piqué), `PotFeu` 40 x 40 x 48, `Automate` 90 x 80 x 105 (petit automate de laiton sur trois pattes, canon vers +X), `Ronce` 130 x 130 x 90 (gerbe de ronces noires aux pointes rouges), `Comete` 90 x 60 x 60, `Prisme` 60 x 60 x 80.

Machines de la Nuée (une par champ de bataille, 1024 à 2048, 3 000 à 9 000 triangles) :
9. `Faucheuse` 300 x 420 x 260 (moissonneuse de guerre à vapeur, lames devant vers +X), `Canon` 420 x 200 x 230 (gros canon de siège sur affût, gueule vers +X), `Fontaine` diamètre 300, haut 260 (fontaine des marais, vasque et trois lanternes), `Givrier` 220 x 220 x 330 (cœur de glace serré dans une cage de fer).

Décor de la Lice (1024, à répéter ou à voir de près) :
10. `Metier` 520 x 1100 x 780 : le Grand Métier, deux montants de pierre et de bois noir, seize fils de couleur tendus et lumineux, navette, poids ; la pièce maîtresse, 14 000 triangles, texture 2048.
11. `Porte` 160 x 520 x 460 : porte d'arène, deux pylônes et un linteau, on passe selon X ; `Herse` 40 x 380 x 330 : rideau de fils tendus lumineux qui la ferme (il se lève).
12. `Tribune` 300 x 600 x 260 : gradins de bois et de pierre, trois rangs, tournés vers +X, sans spectateurs, bouts francs pour se répéter tous les 600. `Public0`, `Public1`, `Public2`, `Public3` 60 x 60 x 135 : spectateurs encapuchonnés assis, quatre silhouettes différentes (une lève un fanion, une tient une lanterne), 500 triangles chacun.
13. `Echoppe0`, `Echoppe1` 260 x 420 x 340 : échoppes du marché (tissus et bobines ; armes et fioles), comptoir vers +X. `ForgeDons` 360 x 300 x 330 : forge à soufflet, enclume, braise dorée. `CoffreR` 150 x 210 x 170 : coffre aux reliques, grilles d'or, lueur blanche.
14. `Bannerole0`, `Bannerole1` 60 x 130 x 520 : mât et longue étoffe brodée d'un fil ; matière d'équipe sur l'étoffe (`team=1`, voir le guide). `Vasque` 130 x 130 x 190 : vasque à feu sur pied. `Menhir0`, `Menhir1` 190 x 150 x 390. `Gerbe` 150 x 150 x 170 : gerbe de blé liée. `RideauT` 60 x 640 x 520 : pan de rideau de théâtre déchiré. `BlocGel` 240 x 200 x 170 : gros bloc de glace taillé. `Fosse` 300 x 300 x 40 : bouche de lave froide, croûte noire et fentes orange, presque plate.
Fin : `Saved/Art/preview/planche_kit_epreuves.png` et `Art/kit_epreuves.md` (une ligne par pièce : cotes mesurées, triangles, usage).

## Atelier B - images de la Lice : `Art/icones_lice.py`
Lis `Art/GUIDE_ICONES.md`, `Art/icones.py`, `Art/icones_objets.py`, `Art/icones_terres.py`, puis `Art/EPREUVES_ICONES.md` : fais les familles « Broderies de lin », « de soie », « d'astre », « Reliques », « Éclats de forge » et « Décrets ». Une image par ligne, `Saved/Art/T_UI_E_<cle>.png`, 256 x 256, même facture que `T_UI_I25.png` et les images de sorts. Chaque palier a sa lumière (écrite dans le titre de la famille), pour qu'on devine le palier d'un coup d'œil ; à 40 pixels, le sujet doit rester clair.
Fais aussi l'affiche du mode, `T_UI_Carte6.png`, même format que `T_UI_Carte4.png` et `T_UI_Carte5.png` : deux duos dos à dos dans une arène ronde, gradins sombres, un cercle de feu, des fils lumineux tendus au-dessus d'eux.
Fin : `Saved/Art/preview/planche_icones_lice.png`.

## Atelier C - images de la Nuée : `Art/icones_nuee.py`
Mêmes lectures ; fais les familles « Armes de la Nuée », « Armes évoluées », « Passifs », « Pactes », « Atelier » et « Faveurs » de `Art/EPREUVES_ICONES.md`, mêmes règles, mêmes noms de fichiers. Une arme évoluée se reconnaît comme la même arme, devenue immense.
Fais aussi l'affiche `T_UI_Carte7.png` (un champion seul, de dos, au centre d'une marée d'yeux rouges, éclairs et lames autour de lui, lune basse) ; quatre vignettes de terrain 512 x 288, `T_UI_NT0.png` (moisson noire), `T_UI_NT1.png` (dunes), `T_UI_NT2.png` (marais aux lanternes), `T_UI_NT3.png` (front des cendres) ; et huit pictogrammes d'interface comme `T_UI_GTFaim.png` (même taille, même facture) : `T_UI_GEFil` (bobine), `T_UI_GEDuo` (deux casques), `T_UI_GECrane`, `T_UI_GETemps` (sablier), `T_UI_GEPiece` (pièce trouée), `T_UI_GECible` (viseur), `T_UI_GEDe` (dé), `T_UI_GEFlamme`.
Fin : `Saved/Art/preview/planche_icones_nuee.png`.
