# -*- coding: utf-8 -*-
"""Contenu du guide des personnages. [[url]] = source lue ; [[~url]] = vue seulement dans un resultat de recherche."""

LOL_GARVEUR = "https://www.riotgames.com/en/news/trip-down-lol-graphics-pipeline"
TRI = "https://wiki.leagueoflegends.com/en-us/Tristana/Development"
VAL = "https://www.riotgames.com/en/news/valorant-shaders-and-gameplay-clarity"
FID = "https://www.leagueoflegends.com/en-gb/news/dev/dev-the-latest-on-fiddlesticks-vgu/"
SENNA = "https://sketchfab.com/blogs/community/art-spotlight-high-noon-senna"
VALVE = "https://help.steampowered.com/en/faqs/view/0688-7692-4D5A-1935"
VALVE2 = "https://help.steampowered.com/fr/faqs/view/60E5-5E13-712C-5315"
AGILE = "https://www.riotgames.com/en/work-with-us/disciplines/dev-management/dont-go-chasing-waterfall-using-agile-methods-in-creative-development"
CLAR = "https://www.leagueoflegends.com/en-gb/news/dev/clarity-in-league/"
KIM = "https://80.lv/articles/creating-a-stylized-character-in-kimono-with-zbrush-marvelous-designer"
STY = "https://80.lv/articles/3d-character-production-stylized-details/"
PROPS = "https://80.lv/articles/stylized-pbr-weapons-workflow-for-creating-props/"
MCV = "https://mcvuk.com/business-news/behind-the-art-of-hades-we-value-artistic-integrity-and-excellence-in-artistic-craft-at-supergiant-however-were-first-and-foremost-a-game-design-lead-team/"
HADES = "https://gamedeveloper.com/art/learn-how-supergiant-brought-i-hades-i-hand-painted-characters-to-life"
ANA = "https://www.invenglobal.com/articles/1701/how-technical-artists-streamline-overwatch-character-development-in-the-case-of-ana"
OW = "https://www.gosugamers.net/overwatch/news/35188-interesting-insight-into-overwatch-tech-art"
VFXA = "https://www.vfxapprentice.com/blog/10-league-of-legends-vfx-design-tips"
UE = "https://dev.epicgames.com/documentation/en-us/unreal-engine/"

ESSENTIEL = [
    ("9 à 14 mois", f"pour un personnage de grand studio. Chez Riot, environ la moitié de ce temps passe avant la fabrication finale : idée, dessins, essais. [[https://archive.runeterra.net/na/riot-official/uQhBJ94M]] [[https://www.oneesports.gg/valorant/valorant-agent-design-neon-riot-games/]]"),
    ("15 à 20 personnes", "travaillent sur un champion de League of Legends pendant la fabrication. [[https://archive.runeterra.net/na/riot-official/uQhBJ94M]]"),
    ("La lumière est peinte", f"dans la texture, à la main. C'est de là que vient le côté dessin de League of Legends. [[{TRI}]]"),
    ("La silhouette d'abord", f"On doit reconnaître le personnage en ombre noire, vu de loin, avant d'ajouter un seul détail. [[{CLAR}]]"),
]

CHAINE = [
    ("Idée et histoire", "Designer, scénariste", "Une phrase qui dit le rêve du personnage. Riot l'appelle « The Dream ».", "Texte", f"[[{AGILE}]]"),
    ("Recherche visuelle", "Concept artist", "Des images de référence. Pour les tatouages de Mauga, Blizzard a travaillé avec un maître tatoueur samoan.", "Planche d'images", "[[https://overwatch.blizzard.com/en-us/news/24033787/making-mauga-dive-into-the-development-of-our-latest-larger-than-life-tank-hero-with-team-4/]]"),
    ("Silhouettes", "Concept artist", "Des dizaines d'ombres noires. On garde celle qu'on reconnaît tout de suite.", "Photoshop, Krita", f"[[{VALVE}]]"),
    ("Dessin final", "Concept artist", "Le personnage en couleur. Pour la série Arcane, jusqu'à 20 essais par personnage.", "Photoshop", "[[https://www.netflix.com/tudum/features/arcane-season-two-behind-the-scenes?inapp=true]]"),
    ("Planche technique", "Concept artist", "Vues de face et de dos, puis chaque arme à part.", "Photoshop", "[[https://overwatch.blizzard.com/en-us/news/23554829]]"),
    ("Maquette en jeu", "Designer, animateur", "Un personnage brouillon, fait de morceaux empruntés, pour savoir s'il est amusant.", "Moteur du jeu", "[[https://www.millenium.org/news/389897.html]]"),
    ("Sculpture", "Character artist", "Le modèle détaillé. Fiddlesticks n'a que des grandes et moyennes formes, aucun petit détail.", "ZBrush", f"[[{FID}]]"),
    ("Version légère", "Character artist", "On refait un maillage simple par-dessus la sculpture, puis on le déplie à plat (les UV).", "Maya, 3DCoat", f"[[{TRI}]]"),
    ("Peinture", "Character artist", "On transfère les reliefs dans une image, puis on peint par-dessus à la main.", "Substance Painter, Photoshop, 3DCoat", f"[[{FID}]]"),
    ("Squelette", "Technical artist", "Des os et des poignées pour pouvoir bouger le personnage.", "Maya", "[[https://gamedeveloper.com/design/rigging-nightmares-tech-art-meets-the-devil]]"),
    ("Animation", "Animateur", "Repos, course, attaques, sorts, mort, danse, rappel.", "Maya, MotionBuilder", f"[[{TRI}]]"),
    ("Effets", "VFX artist", "Feu, magie, impacts. La zone dessinée doit être la zone qui touche.", "Moteur du jeu, Houdini", f"[[{CLAR}]]"),
    ("Sons et voix", "Sound designer, acteurs", "Chez Riot, l'enregistrement final est prévu en une séance d'environ 4 heures, puis traduit en 16 langues.", "Studio audio", "[[https://www.leagueoflegends.com/en-us/news/dev/dev-the-voice-of-the-visionary/]]"),
    ("Grande illustration", "Illustrateur", "Le splash art. 4 à 6 semaines chez Riot.", "Photoshop", f"[[{TRI}]]"),
    ("Tests", "Designers, testeurs", "Chez Riot, l'équipe joue deux fois par jour avec le personnage.", "Le jeu", f"[[{AGILE}]]"),
    ("Skins", "Toute l'équipe", "Un skin garde toujours le trait principal du champion.", "Tous", f"[[{CLAR}]]"),
]

# (id, titre, phrase, etapes, avec quoi, piege, chez nous)
PARTIES = [
    ("idee", "L'idée et la silhouette", "Ce qui fait qu'on se souvient du personnage.", [
        "Écrire une phrase : qui c'est, ce qu'on ressent en le jouant. Pour Hades II, les dessinateurs reçoivent une courte note et trois émotions à faire passer au premier regard. [[https://creativebloq.com/art/digital-art/hades-ii-artwork]]",
        "Choisir <b>un seul trait principal</b>. Yuumi reste un chat, même en skin. [[https://www.leagueoflegends.com/en-us/news/dev/clarity-in-league/]]",
        "Dessiner beaucoup d'ombres noires. Pour Venture, Blizzard a ajouté un grand sac à dos et un long manteau uniquement pour la silhouette. [[https://overwatch.blizzard.com/en-us/news/24072104]]",
        f"Placer les valeurs : pieds sombres, tête claire, le plus de contraste vers le haut du corps. Tester en noir et blanc <b>avant</b> la couleur. [[{VALVE}]]",
    ], "Photoshop, Krita, papier.", "Tout détailler partout. Valve demande de grandes zones calmes et très peu de zones détaillées.", "Une fiche par champion : pays, métier, humour, trait qu'on voit de loin."),
    ("corps", "Le corps", "La base sous les vêtements.", [
        "Bloquer les volumes avec des formes simples, puis vérifier la silhouette. [[https://80.lv/articles/modeling-and-texturing-a-stylized-hand-painted-3d-girl-model]]",
        "Apprendre la vraie anatomie avant de la simplifier. [[https://80.lv/articles/sculpting-stylized-characters-tips-from-julia-pishtar/]]",
        f"Ne pas repartir de zéro : l'artiste de Senna High Noon part d'un corps déjà sculpté. [[{SENNA}]] Le studio de Hades part de 2 corps pour presque tous ses personnages secondaires. [[{HADES}]]",
        "Refaire un maillage propre, avec plus de lignes aux coudes, genoux et épaules pour qu'ils plient bien. [[https://80.lv/articles/topology-for-game-and-game-based-characters]]",
    ], "ZBrush ou Blender pour sculpter. Maya, 3DCoat, TopoGun ou Blender pour le maillage léger.", "Fabriquer un corps avec des tubes et des boules : c'est exactement ce qui donnait l'effet pâte à modeler.", "Deux vrais corps humains libres de droits (Blender Studio), que je transforme pour chaque champion."),
    ("visage", "Le visage", "Ce que l'œil regarde en premier.", [
        "Tailler la tête en <b>plans</b>, comme du bois : arcade, pommette, mâchoire, côtés du nez. [[https://80.lv/articles/matt-mcdaid-mastering-the-stylized-art/]]",
        "Regrouper les petits détails en quelques grandes formes. [[https://80.lv/articles/matt-mcdaid-mastering-the-stylized-art/]]",
        f"Pour les expressions, deux écoles : des os dans le visage (environ 70 dans Overwatch) [[{OW}]] ou des formes enregistrées qu'on mélange. Beaucoup font mâchoire et yeux en os, le reste en formes. [[https://blenderartists.org/t/facial-rigging-how-do-you-decide-what-goes-to-bones-vs-blendshapes/1645021]]",
    ], "ZBrush, Blender. MetaHuman ou Character Creator pour du réaliste.", "Une tête lisse et symétrique : elle fait poupée. Il faut une cicatrice, un sourcil plus haut, un nez qui a vécu.", "Tête taillée en plans, traits peints, forme différente pour chaque champion."),
    ("peau", "La peau", "Deux recettes : peinte (League of Legends) ou calculée (Valorant).", [
        f"<b>Peinte</b> : couleur de base, ombres des creux, lumière venant du haut, puis reflets et saturation à la fin. [[{VALVE2}]]",
        f"<b>Façon Valorant</b> : le jeu calcule la lumière, mais les ombres de la peau virent au rouge, avec une petite lueur intérieure. [[{VAL}]]",
        "Mettre des zones de couleur : rouge là où le sang est proche (nez, joues, oreilles), jaune près de l'os, violet au coin des yeux. [[https://80.lv/articles/001agt-tutorial-skin-texturing-for-real-time-characters]]",
        "<b>Façon Arcane</b> : coups de pinceau visibles et couleurs qui changent à luminosité égale. [[https://80.lv/articles/creating-a-game-ready-character-with-an-arcane-aesthetic]]",
        "Ombre portée au bord net, ombre de volume au bord doux. [[https://creativebloq.com/digital-art/master-art-painting-fur-31514473]]",
    ], "Substance 3D Painter, 3DCoat, Photoshop, Krita, Blender.", "Ombrer en gris. La peau devient morte. Il faut décaler la couleur, jamais seulement l'assombrir.", "Peinte dans la texture : lumière du haut, ombres colorées, coups de pinceau."),
    ("yeux", "Les yeux", "Tout petits à l'écran, énormes sur le portrait.", [
        "Une boule, puis l'iris et la pupille à part. [[https://80.lv/articles/see-how-you-can-make-stylized-eyes-using-zbrush-in-this-tutorial]]",
        "Iris en dégradé, sombre en haut, clair en bas, avec une touche de couleur vive. [[https://80.lv/articles/see-how-you-can-make-stylized-eyes-using-zbrush-in-this-tutorial]]",
        "Un reflet blanc ajouté à part : sans lui, le regard est éteint. [[https://80.lv/articles/see-how-you-can-make-stylized-eyes-using-zbrush-in-this-tutorial]]",
    ], "ZBrush, Blender, Substance Painter.", "Un blanc d'œil vraiment blanc. On y peint l'ombre de la paupière.", "Yeux peints, un détail unique par champion (l'œil brûlé de Kaldor)."),
    ("cheveux", "Cheveux et barbe", "Trois méthodes selon le style.", [
        "<b>Mèches sculptées</b> : c'est le choix des jeux stylisés. Grands blocs d'abord, puis les mèches une par une, sans symétrie. [[https://80.lv/articles/guide-sculpting-stylized-hair-in-zbrush/]]",
        "<b>Cartes</b> : des bandes transparentes avec des cheveux dessinés. Plus réaliste, plus lourd à afficher. [[https://80.lv/articles/techniques-for-game-character-hair-creation]]",
        f"<b>Vrais cheveux simulés</b> : très beaux, réservés aux machines puissantes. [[~{UE}groom-scalability-and-performance-with-unreal-engine]]",
        "Peindre les grandes masses claires et sombres, puis un reflet cassé par des traits. [[https://creativebloq.com/advice/painting-hair-7-top-tips]]",
    ], "ZBrush, Blender, FiberShop (cartes), XGen ou Ornatrix (Maya), Houdini.", "Trop de mèches, c'est brouillon. Trop peu, c'est un casque.", "Mèches sculptées et peintes, barbe peinte sur la peau."),
    ("fourrure", "Fourrure, plumes, écailles", "Le plus facile à rater.", [
        "Commencer par un gros volume rond et continu, puis les grosses touffes, puis les petites qui bouchent les trous. [[https://80.lv/articles/creating-a-stylized-viking-warrior-in-zbrush-and-substance-painter]]",
        "Dessiner le sens du poil sur le modèle avant de sculpter. [[https://80.lv/articles/sculpting-and-grooming-a-humanoid-cat-character-with-zbrush-and-xgen]]",
        "Rester calme presque partout : des touffes marquées seulement au bord, aux joues, à la queue. [[https://sketchfab.com/blogs/community/art-spotlight-curious-fox]]",
        "Pour du duvet court : 4 couches transparentes empilées suffisent sur une doublure. [[https://80.lv/articles/outlaw-clothes-production-fluff-material]]",
    ], "ZBrush, XGen, Ornatrix, Houdini, Blender.", "Des pointes droites et régulières : on voit des griffes. C'est l'erreur que j'avais faite sur le premier col de Kaldor.", "Col refait en touffes couchées qui se recouvrent."),
    ("habits", "Les vêtements", "Ils racontent le métier et le pays du personnage.", [
        f"<b>Simuler</b> les grands tissus : on coud un patron virtuel, le tissu tombe tout seul, puis on garde les grands plis et on efface les petits. [[{KIM}]]",
        "<b>Sculpter à la main</b> les pièces courtes. Les plis se serrent aux coudes et aux genoux, et partent en triangle depuis le point tiré. [[https://80.lv/articles/tips-on-how-to-sculpt-clothes-folds-in-zbrush]]",
        f"Coutures d'abord, plis ensuite, pour qu'elles aient l'air de tirer sur le tissu. [[{STY}]]",
        f"Motifs et bordures dorées gardés dans un calque séparé. [[{KIM}]]",
    ], "Marvelous Designer ou CLO (tissu simulé), ZBrush, Blender, Substance Sampler (broderies).", "User tout de la même façon. L'usure va là où ça frotte : ourlets, coudes, poches.", "Manteaux d'une seule pièce avec plis, doublure, ourlet abîmé et motif du pays."),
    ("armures", "Armures et cuir", "Du dur posé sur du souple.", [
        "Séparer les grandes formes et les matières, tester la pose tôt, corriger les plaques qui bloquent les bras. [[https://80.lv/articles/knight-production-guide-hard-surface-modeling-workflow]]",
        f"Modéliser le métal et les sangles avec un outil précis plutôt qu'en sculpture. [[{STY}]]",
        "Métal peint : fort contraste, reflets vifs, bords cassés d'épaisseur variable. [[~https://polycount.com/discussion/191774/hand-painted-sculpt-defining-materials]]",
        "Or : une base un peu sombre, sinon les reflets ne se voient pas. [[https://80.lv/articles/how-to-make-magical-hand-painted-crystal-sword-in-3d]]",
    ], "Maya, 3ds Max, Blender, Plasticity, ZBrush, Substance Painter.", "Un trait clair identique sur toutes les arêtes : ça fait plastique.", "Plaques biseautées, rivets, arêtes peintes irrégulières."),
    ("bijoux", "Bijoux, pierres, parties qui brillent", "Peu nombreux, bien placés.", [
        "Pierre : dégradé de trois couleurs, facettes nettes, reflets ajoutés sur les arêtes. [[https://80.lv/articles/how-to-make-magical-hand-painted-crystal-sword-in-3d]]",
        "Profondeur : dans les orbes de Valorant, l'image intérieure glisse quand on bouge, on croit voir un nuage dans la gemme. [[https://playvalorant.com/en-us/news/dev/artists-engineers-and-the-tech-behind-spline/]]",
        "Garder la lumière pour les endroits les plus importants. [[~https://help.steampowered.com/en/faqs/view/299C-D7F9-09A5-98B6]]",
    ], "ZBrush, Blender, Substance Painter, matériaux du moteur.", "Tout faire briller. Si tout brille, on ne regarde plus rien.", "Une seule couleur lumineuse par champion."),
    ("armes", "Les armes", "Le deuxième trait qu'on reconnaît.", [
        f"Silhouette, puis version détaillée, puis version légère, puis peinture : aplats, arêtes, creux, variations, lumière. [[{PROPS}]]",
        "Mettre les dégâts nets à un seul endroit fort et rester plus doux ailleurs. [[https://80.lv/articles/sculpting-and-texturing-a-stylized-skull-axe]]",
        "Bouclier : une couche par matière, puis ombres froides et lumières chaudes. [[https://sketchfab.com/blogs/community/viking-shield-creating-stylized-textures-using-baked-maps]]",
        "Skins d'armes Valorant : même silhouette, même place à l'écran et mêmes temps d'animation que l'arme de base. [[https://playvalorant.com/en-us/news/dev/the-craft-and-fantasy-of-valorant-weapon-skins/]]",
        "Fusil stylisé : bords passés en grosses taches pour imiter des coups de pinceau. [[https://80.lv/articles/gunfire-reborn-s-dragonchaser-reimagined-as-painterly-3d-asset-in-wayfinder-s-style/]]",
    ], "Blender, Maya, 3ds Max, Plasticity, ZBrush, Marmoset Toolbag, Substance Painter.", "Une arme de taille réaliste : vue de haut, on ne la voit plus.", "Une arme unique par champion, un peu trop grande exprès."),
    ("creatures", "Animaux, monstres, animaux humanoïdes", "Le même travail, avec d'autres os.", [
        "Partir du squelette et regarder de vrais animaux. Une artiste de la GDC 2013 étudie ours, chevaux et aigles. [[https://gamedeveloper.com/art/video-breathing-life-into-your-game-s-creatures-through-animation]]",
        "Se souvenir que le « genou à l'envers » du chien est sa cheville : il marche sur ses orteils. [[https://schoolofmotion.com/blog/how-to-rig-quadrupeds-animation]]",
        "Mélanger humain et animal : Bel'Veth est une tête humaine posée sur un corps de raie, comme l'appât d'un poisson-pêcheur. [[https://www.gamedeveloper.com/game-platforms/behind-the-design-of-league-of-legends-bel-veth]]",
        "Attention aux petites créatures en nombre : celles de Bel'Veth faisaient ralentir le jeu. [[https://www.gamedeveloper.com/game-platforms/behind-the-design-of-league-of-legends-bel-veth]]",
    ], "ZBrush, Blender, Maya, Houdini.", "Coller une tête d'animal sur un corps humain. Le cou, les épaules et les mains doivent changer aussi.", "Un seul trait animal très marqué, jambes et bras compatibles avec les animations du jeu."),
    ("squelette", "Le squelette et le tissu qui bouge", "Ce qui permet au personnage de vivre.", [
        "Riot assemble ses squelettes avec des morceaux réutilisables : bras, jambes, colonne, cape. [[https://gamedeveloper.com/design/rigging-nightmares-tech-art-meets-the-devil]]",
        "Capes et queues : chaque os suit le précédent avec un petit retard. [[https://gamedeveloper.com/design/rigging-nightmares-tech-art-meets-the-devil]]",
        f"Vrai tissu dans Unreal : on peint ce qui bouge et ce qui reste fixe. [[{UE}clothing-tool-in-unreal-engine]]",
        f"Unreal peut transférer une animation d'un corps à un autre, même avec des os différents. [[{UE}ik-rig-animation-retargeting-in-unreal-engine]]",
    ], "Maya, Blender (Rigify, Auto-Rig Pro), AccuRIG, Mixamo, Unreal.", "Ajouter des os au milieu du corps : les animations existantes ne marchent plus.", "Le squelette standard d'Unreal, avec des os en plus au bout seulement."),
    ("animation", "L'animation", "Un bon personnage mal animé reste mauvais.", [
        "Chez Riot, l'animation se fait surtout à la main. [[https://kotaku.com/keeping-league-of-legends-champions-moving-1640138399]] Pour Hades, une grande partie part de vrais mouvements filmés, retravaillés. [[" + MCV + "]]",
        f"Trois passes : grandes poses, mouvement fluide, finitions. [[{TRI}]]",
        "Une attaque, c'est trois temps : on se prépare, on frappe, on revient. En jeu, la préparation est raccourcie pour rester nerveuse, sauf pour les armes lourdes. [[https://80.lv/articles/studying-game-animation-principles/]]",
        "Ordre chez Blizzard : repos, tir et course, et l'ultime en dernier. [[https://news.blizzard.com/en-us/article/24239492/1]]",
    ], "Maya, MotionBuilder, Blender, Cascadeur, Unreal.", "Juger l'animation de près. Il faut la regarder depuis la caméra du jeu.", "Animations d'Unreal adaptées, puis poses fortes propres à chaque champion."),
    ("effets", "Effets, sons, voix", "Ce qui donne la sensation de puissance.", [
        "Ordre de priorité chez Riot : la zone exacte, puis la lisibilité, puis le thème. [[https://www.leagueoflegends.com/en-us/news/dev/dev-behind-the-scenes-of-vfx-updates/]]",
        f"Le plus fort au tout début, fin rapide, jamais de noir ni de blanc purs. [[{VFXA}]]",
        f"Unreal coupe les effets trop loin ou trop nombreux pour garder le jeu fluide. [[{UE}performance-budgeting-using-effect-types-in-niagara-for-unreal-engine]]",
        "Son : une famille de bruits par champion. Pour les dragons d'un skin de Zyra, Riot a mélangé des cris de félins et de chameaux. [[~https://nexus.leagueoflegends.com/en-us/2018/07/the-stories-behind-leagues-sfx]]",
    ], "Niagara (Unreal), Houdini, EmberGen, Photoshop.", "Des effets plus beaux que clairs : on ne sait plus ce qui touche.", "Effets déjà en place, à recolorer selon chaque nouveau champion."),
    ("moteur", "Dans le moteur du jeu", "Le même modèle peut être superbe ou raté selon ce réglage.", [
        f"Valorant : ombres adoucies par un dégradé peint, bord rouge sur l'ennemi et bleu sur l'allié, plus fort en haut du corps. [[{VAL}]]",
        f"Plusieurs versions du modèle : la lointaine a moins de triangles et moins d'os. [[{UE}skeletal-mesh-lods-in-unreal-engine]]",
        "Morceaux séparés (tête, épaules, arme) fusionnés à la fin : 50 personnages passent de 150 à 50 opérations d'affichage. [[" + UE + "working-with-modular-characters-in-unreal-engine]]",
    ], "Unreal, Unity, ou un moteur maison comme chez Riot pour League of Legends.", "Régler le personnage sur fond gris : il faut le juger sur la carte, avec la lumière du jeu.", "Réglages faits directement dans une vraie partie."),
]

CHIFFRES = [
    ("League of Legends", "7 000 à 10 000 triangles en général, 6 336 pour Garen", "Environ 9 mois", f"[[{TRI}]] [[{LOL_GARVEUR}]]"),
    ("Dota 2 (Juggernaut)", "Environ 11 000 triangles, dont tête 3 000 et arme 2 500", "Non publié", "[[https://www.dota2.com/workshop/requirements/juggernaut]]"),
    ("Overwatch", "Environ 30 000 triangles, 15 000 pour l'arme", "Jusqu'à 1 an rien que pour l'animation", f"[[{OW}]] [[https://news.blizzard.com/en-us/article/24239492/1]]"),
    ("Valorant", "Jamais publié par Riot", "10 à 14 mois", "[[https://www.oneesports.gg/valorant/valorant-agent-design-neon-riot-games/]]"),
    ("Dead Cells (petit studio)", "Modèle 3D transformé en image de 50 pixels de haut", "Un seul artiste la première année", "[[https://www.gamedeveloper.com/production/art-design-deep-dive-using-a-3d-pipeline-for-2d-animation-in-i-dead-cells-i-]]"),
    ("Kaldor, dans ton jeu", "126 000 triangles", "", ""),
]

# Logiciels gratuits ou libres : (nom, sert a, remplace, licence, adresse)
LIBRES = [
    ("Dessin et images", [
        ("PhotoCraft", "Retouche, calques, vrais fichiers PSD", "Photoshop", "Libre, encore jeune", "https://github.com/storytold/photocraft"),
        ("Krita", "Dessin et peinture au pinceau, le plus solide", "Photoshop", "Libre", "https://krita.org/en/"),
        ("GIMP", "Retouche d'images", "Photoshop", "Libre", "https://www.gimp.org/"),
        ("VectorCraft", "Logos, blasons, icônes", "Illustrator", "Libre, encore jeune", "https://github.com/storytold/vectorcraft"),
        ("Inkscape", "Logos, blasons, icônes", "Illustrator", "Libre", "https://inkscape.org/"),
    ]),
    ("Sculpture, modèle, vêtements, poils", [
        ("Blender", "Tout : sculpture, modèle, tissu, cheveux, squelette, animation", "ZBrush, Maya, Marvelous Designer", "Libre", "https://www.blender.org/support/faq/"),
        ("MPFB / MakeHuman", "Corps humains réglables", "Character Creator", "Libre", "https://static.makehumancommunity.org/mpfb/faq/use_in_closed_source.html"),
        ("Instant Meshes", "Refait un maillage léger", "TopoGun, Quad Remesher", "Libre", "https://github.com/wjakob/instant-meshes/blob/master/LICENSE.txt"),
        ("CADCraft", "Dessin technique précis", "AutoCAD", "Libre, encore jeune", "https://github.com/storytold/cadcraft"),
    ]),
    ("Textures et matières", [
        ("TextureCraft", "Peinture sur le modèle, usure, crasse, coups de pinceau", "Substance 3D Painter", "Libre, encore jeune", "https://github.com/storytold/texturecraft"),
        ("MaterialCraft", "Matières : cuir, pierre, métal, lave", "Substance 3D Designer", "Libre, encore jeune", "https://github.com/storytold/materialcraft"),
        ("Material Maker", "Matières par petites boîtes reliées", "Substance 3D Designer", "Libre", "https://github.com/RodZill4/material-maker"),
        ("ArmorPaint", "Peinture sur le modèle", "Substance 3D Painter", "Code libre, version prête à l'emploi à 19 $", "https://armorpaint.org/download"),
        ("xNormal", "Transfert des reliefs", "Marmoset Toolbag", "Gratuit", "https://xnormal.net/"),
    ]),
    ("Squelette et animation", [
        ("Rigify (dans Blender)", "Squelette humain et animal", "Maya", "Libre", "https://docs.blender.org/manual/en/dev/addons/rigify/index.html"),
        ("Mixamo", "Mouvements automatiques, humains seulement", "MotionBuilder", "Gratuit °", "https://helpx.adobe.com/creative-cloud/faq/mixamo-faq.html"),
        ("AniCraft", "Animation 2D", "Spine, Adobe Animate", "Libre, encore jeune", "https://github.com/storytold/anicraft"),
    ]),
    ("Effets, vidéo, son", [
        ("Unreal Engine", "Effets, matériaux, tissu, lumière, et le jeu lui-même", "Houdini, EmberGen", "Gratuit, puis 5 % après 1 M$ de ventes °", "https://www.unrealengine.com/license"),
        ("EffectCraft", "Effets et montage d'images animées", "After Effects", "Libre, encore jeune", "https://github.com/storytold/effectcraft"),
        ("FilmCraft", "Montage vidéo, pour une bande-annonce", "Premiere Pro", "Libre, encore jeune", "https://github.com/storytold/filmcraft"),
        ("Audacity", "Enregistrer et couper des sons", "Adobe Audition", "Libre", "https://www.audacityteam.org/"),
        ("SoundCraft", "Composer musique et sons", "Pro Tools", "Libre, encore jeune", "https://github.com/storytold/soundcraft"),
    ]),
]
PAYANTS = "ZBrush, Maya, 3ds Max, Marvelous Designer, Substance 3D, Photoshop, 3DCoat, Marmoset Toolbag, Houdini, Cascadeur"

ETAPES = [
    ("A_sculpt_f", "1. Une vraie tête", "La base libre de droits, neutre."),
    ("A_plan_f", "2. Taillée en plans", "Arcade, pommettes, mâchoire et nez deviennent nets."),
    ("K0_buste", "3. Volumes et couleurs", "Habits, armure et arme posés, couleurs à plat. Ici, avec l'ancien col raté."),
    ("C0_buste", "4. Peinture", "Lumière du haut, ombres colorées, traits, usure."),
]
CHAMPIONS = [
    ("Kaldor", "Humain au bras d'acier", "Hautegarde, ville de ponts", "Ex-capitaine à la grande épée forgée autour d'un morceau de soleil couchant.", "#e0762c"),
    ("Sylve", "Elfe et son renard de brume", "Les Marches, plaines sans loi", "Chasseuse de primes à grand chapeau et poncho. Ne rate jamais, ne paie jamais.", "#7fa36a"),
    ("Ignara", "Être de verre fumé", "Sahr-Vey, cité du désert", "Née dans le dernier four de sa ville. Le feu se voit sous sa peau fendue.", "#ff5a2a"),
    ("Gorn", "Rhinocéros humanoïde", "Les Carrières de Grom", "Tailleur de pierre dont la peau devient granit. Crochet de grue au bout d'une chaîne.", "#9aa0a8"),
    ("Vesper", "Chauve-souris humanoïde", "Noctaine, ville de théâtres", "Vedette le soir, tueur à minuit. Ailes portées comme une cape, éventail de dagues.", "#9a6be0"),
    ("Elwen", "Humaine et son poisson-lanterne", "Hoshira, port flottant", "Infirmière des quais. Elle a volé un éclat de lune pour soigner les pauvres.", "#6fc3e8"),
]
