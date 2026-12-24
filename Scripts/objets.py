# -*- coding: utf-8 -*-
"""Catalogue des objets de Moba Arena : la seule table a modifier.

Lancer : D:/Programmes/Blender/5.3/python/bin/python.exe Scripts/objets.py
Ecrit  : Source/MobaArena/MobaObjetsTable.inl (code du jeu) et Art/OBJETS.md (liste des icones).

O(numero, nom, prix, rang, composants, statistiques, texte, effets, groupe, actif, image)
Rangs : 0 consommable, 1 depart, 2 bottes, 3 de base, 4 avance, 5 majeur, 6 balise (case a part).
Effets : "Nom:a/b/c". Dans le texte, {1a} est le parametre a du premier effet, {2b} le b du deuxieme.
Actif : (nom, recharge, cible 0 soi 1 ennemi 2 sol 3 allie, portee).
"""
import os
import re

L = {}
CLES = {"AD": "AD", "AP": "AP", "HP": "HP", "PVR": "HPRegen", "MANA": "Mana", "MANR": "ManaRegen", "ARM": "Armor", "RM": "MR", "AS": "AS", "MS": "MS", "MSP": "MSPct", "CRIT": "Crit", "DCRIT": "DegCrit",
        "HATE": "Hate", "VOL": "LifeSteal", "OMNI": "Omni", "LET": "Letalite", "PENA": "PenArm", "PENM": "PenMag", "PENMP": "PenMagPct", "SOIN": "SoinP", "TEN": "Tenacity", "RRAL": "ResRal"}
PCT = {"AS", "MSP", "CRIT", "DCRIT", "VOL", "OMNI", "PENA", "PENMP", "SOIN", "TEN", "RRAL"}


def O(n, nom, prix, rang, de=(), stats="", texte="", eff="", groupe="", actif=None, image=""):
    assert n not in L, n
    L[n] = dict(n=n, nom=nom, prix=prix, rang=rang, de=list(de), stats=dict((a, float(b)) for a, b in (s.split("=") for s in stats.split())), texte=texte,
                eff=[(e.split(":")[0], [float(x) for x in e.split(":")[1].split("/")] if ":" in e else []) for e in eff.split()], groupe=groupe, actif=actif, image=image)


# ------------------------------------------------------------------ Consommables
O(0, "Potion de vie", 50, 0, texte="Boire : rend {1a} PV en {1b} secondes. Cinq par case.", eff="Potion:120/15/5")
O(39, "Gourde de voyage", 150, 0, texte="Boire : rend {1a} PV en {1b} secondes. Deux gorgées, remplies à chaque retour à la boutique.", eff="Gourde:100/12/2", image="gourde de cuir rapiecee a bouchon de laiton, liquide rouge qui brille a la couture")
O(40, "Fiole trouble", 500, 0, texte="Boire : rend {1a} PV et {1d} mana en {1b} secondes ; vos coups et vos sorts brûlent les champions pendant ce temps. Trois gorgées, remplies à la boutique.", eff="Gourde:125/12/3/75", image="fiole triple en verre noir, liquide violet et vert qui se melangent mal")
O(41, "Balise de contrôle", 75, 0, texte="Poser : une balise visible qui dévoile et éteint les balises ennemies proches. Une seule sur la carte, deux par case.", eff="BaliseC:2", actif=("Poser", 1, 2, 600), image="balise trapue rose-rouge, pierre gravee et oeil de verre rubis")
O(42, "Élixir de granit", 500, 0, texte="Boire : pendant 3 minutes, +300 PV, +25 % ténacité et une taille plus imposante.", eff="Elixir:0", image="flacon carre gris acier, liquide orange, bouchon en ecrou")
O(43, "Élixir de braise", 500, 0, texte="Boire : pendant 3 minutes, +50 puissance, +15 % régénération du mana et 25 dégâts bruts à chaque sort sur un champion.", eff="Elixir:1", image="flacon rond bleu nuit, liquide azur etoile, col d'argent")
O(44, "Élixir de fureur", 500, 0, texte="Boire : pendant 3 minutes, +30 attaque et 12 % des dégâts physiques infligés aux champions rendus en PV.", eff="Elixir:2", image="flacon en griffe, liquide rouge sang, pointes de cuivre")
O(45, "Biscuit de route", 0, 0, texte="Croquer : rend 10 % des PV et du mana manquants en 5 secondes. Offert par la rune Biscuits.", eff="Biscuit:10/5", image="biscuit dore casse en deux avec empreinte de lune, miettes")
O(46, "Montre arrêtée", 650, 4, texte="Actif, une seule fois : {1a} secondes de stase. Rien ne vous touche, vous ne pouvez rien faire.", eff="Stase:2.5/1", actif=("Stase", 1, 0, 0), image="montre a gousset fendue, aiguilles figees, sable dore suspendu en l'air")
# ------------------------------------------------------------------ Balises gratuites
O(47, "Œillet de guet", 0, 6, texte="Poser une balise invisible qui voit pendant 90 à 120 secondes. Deux charges.", eff="Balise:0", actif=("Poser", 210, 2, 600), image="balise verte : piquet de bois a oeil de verre emeraude")
O(48, "Lentille de vérité", 0, 6, texte="Pendant 8 secondes, dévoile et éteint les balises et les pièges autour de vous. Deux charges.", eff="Balise:1", actif=("Balayer", 160, 0, 750), image="lentille rouge cerclee de laiton, rayon qui balaie")
O(49, "Longue-vue", 0, 6, texte="Pose de très loin une balise visible et fragile. Niveau 9.", eff="Balise:2", actif=("Poser", 198, 2, 4000), image="longue-vue bleue deployee, lueur froide au bout")
# ------------------------------------------------------------------ Objets de depart
O(15, "Lame d'apprenti", 450, 1, stats="AD=10 HP=80 VOL=2.5")
O(16, "Anneau d'apprenti", 400, 1, stats="AP=18 HP=90", texte="Rend {1a} mana par seconde, le double juste après avoir blessé un champion.", eff="ManaCombat:1")
O(17, "Bouclier d'apprenti", 450, 1, stats="HP=110", texte="Blessé par un champion, vous récupérez jusqu'à {1a} PV en 8 secondes. Vos attaques blessent les sbires de 5 de plus.", eff="Regain:45 CoupSbire:5")
O(50, "Sceau de vanité", 350, 1, stats="AP=15 HP=50", texte="Une élimination donne {1a} fragments de gloire, une assistance 1 ({1b} au plus). Chacun donne {1c} puissance ; la moitié se perd à la mort.", eff="Gloire:2/10/4", groupe="Gloire", image="anneau noir a pierre violette, runes qui s'allument")
O(51, "Larme de la Tisseuse", 400, 1, stats="MANA=240", texte="Toucher avec un sort augmente le mana maximum de {1a}, jusqu'à {1b}.", eff="Larme:5/360", groupe="Larme", image="grande larme bleue sertie d'or qui goutte")
O(52, "Faucille du glaneur", 450, 1, stats="AD=7", texte="Vos attaques rendent 3 PV. Cent sbires achevés : +350 or.", eff="Glaneur:100/350 VieCoup:3", image="petite faucille de fer, manche entoure de paille, epis coupes")
O(53, "Dague de passe-muraille", 400, 1, stats="AD=5 LET=5", texte="Chaque élimination ou assistance rend 40 PV et 20 or.", eff="Rapace:40/20", image="dague fine noire au pommeau en crochet, cape derriere")
O(54, "Carnet des routes", 400, 1, stats="HP=30 PVR=0.2 MANR=0.2", texte="Quête : vos coups sur les champions et les sbires achevés par vos alliés proches rapportent de l'or. À 400 or gagnés, 4 balises invisibles à chaque retour ; à 900, choisissez une récompense gratuite.", eff="Quete:400/900", groupe="Soutien", image="carnet de voyage a fermoir, boussole incrustee, cartes qui depassent")
O(55, "Œuf de braisille", 450, 1, texte="Compagnon de jungle : +20 % de dégâts aux monstres, vous soigne pendant la chasse et brûle le camp. Adulte à 40 monstres : vos coups ralentissent et brûlent les champions.", eff="Jungle:0/20", groupe="Jungle", image="oeuf a ecailles rouges fendille, petit museau de feu qui en sort")
O(56, "Œuf de rafalin", 450, 1, texte="Compagnon de jungle : +20 % de dégâts aux monstres, vous soigne pendant la chasse et brûle le camp. Adulte à 40 monstres : vous courez 30 % plus vite en entrant dans un buisson.", eff="Jungle:1/20", groupe="Jungle", image="oeuf bleu givre a plumes, petites ailes de vent")
O(57, "Œuf de moussard", 450, 1, texte="Compagnon de jungle : +20 % de dégâts aux monstres, vous soigne pendant la chasse et brûle le camp. Adulte à 40 monstres : un bouclier de 200 à 350 PV qui se refait hors combat.", eff="Jungle:2/20", groupe="Jungle", image="oeuf vert couvert de mousse et de champignons, deux yeux doux")
# ------------------------------------------------------------------ Bottes
O(3, "Bottes de marche", 300, 2, stats="MS=25")
O(30, "Bottes de vent", 1000, 2, [3], "MS=60 RRAL=25")
O(31, "Bottes du bourreau", 1100, 2, [3, 4], "MS=45 AS=25")
O(32, "Bottes de sorcier", 1100, 2, [3], "MS=45 PENM=12")
O(33, "Bottes de fer", 1200, 2, [3, 5], "MS=45 ARM=25", "Les attaques reçues font {1a} % de dégâts en moins.", "MoinsAttaque:10")
O(34, "Bottes lunaires", 1250, 2, [3, 18], "MS=45 RM=20 TEN=30")
O(58, "Bottes du sage", 900, 2, [3], "MS=45 HATE=10", "Vos sorts d'invocateur gagnent {1a} de hâte.", "HateInvo:10", image="bottes violettes a lacets d'or, petits sabliers au talon")
O(59, "Bottes liées", 900, 2, [3], "MS=40", "Rappel raccourci de 2 secondes ; +{1a} vitesse de plus hors combat.", "Marcheur:15", image="paire de bottes reliees par un lien de lumiere verte")
O(60, "Galop de vent", 1500, 2, [30], "MS=75 MSP=4 RRAL=25", "Amélioration : deux objets majeurs terminés.", "Sup", image="bottes de celerite ailees d'or, trainee de vent")
O(61, "Pas du boucher", 1600, 2, [31], "MS=50 AS=40", "Amélioration : deux objets majeurs terminés.", "Sup", image="bottes de bourreau a lames, eperons rouges")
O(62, "Pas de l'archimage", 1600, 2, [32], "MS=50 PENM=18 PENMP=7", "Amélioration : deux objets majeurs terminés.", "Sup", image="bottes de sorcier aux runes violettes ardentes")
O(63, "Marche de citadelle", 1700, 2, [33], "MS=50 ARM=35", "Les attaques reçues font {1a} % de dégâts en moins ; frappé physiquement, bouclier de 4 % des PV. Deux objets majeurs terminés.", "MoinsAttaque:12 BouclierPas:4/0 Sup", image="solerets de pierre et de fer, tourelle sur la cheville")
O(64, "Marche de l'éclipse", 1750, 2, [34], "MS=50 RM=30 TEN=30", "Touché par la magie, bouclier de 4 % des PV. Deux objets majeurs terminés.", "BouclierPas:4/1 Sup", image="bottes lunaires argentees, disque de lune noire")
O(65, "Pas de l'oracle", 1400, 2, [58], "MS=50 HATE=20", "Vos sorts d'invocateur gagnent {1a} de hâte, et en lancer un donne 10 % de vitesse. Deux objets majeurs terminés.", "HateInvo:20 PasInvo:10 Sup", image="bottes du sage flottantes, anneaux de sabliers")
# ------------------------------------------------------------------ Objets de base
O(1, "Épée longue", 350, 3, stats="AD=10")
O(2, "Grimoire usé", 400, 3, stats="AP=20")
O(4, "Arc court", 300, 3, stats="AS=12")
O(5, "Cotte de mailles", 300, 3, stats="ARM=15")
O(6, "Rubis brut", 400, 3, stats="HP=150")
O(18, "Cape de soie", 400, 3, stats="RM=20")
O(19, "Cristal de saphir", 300, 3, stats="MANA=300")
O(20, "Sablier terni", 250, 3, stats="HATE=5")
O(22, "Pioche de guerre", 875, 3, stats="AD=25")
O(23, "Baguette ardente", 850, 3, stats="AP=45")
O(66, "Perle de rosée", 300, 3, stats="PVR=1.2", image="perle rose nacree dans une griffe d'argent")
O(67, "Porte-bonheur", 200, 3, stats="MANR=0.9", image="petite fee de verre bleu en pendentif")
O(68, "Gant d'adresse", 600, 3, stats="CRIT=15", image="gant de cuir rouge a oeillets d'or, doigts agiles")
O(69, "Grande épée", 1300, 3, stats="AD=40", image="tres large epee a deux mains, acier brut et garde simple")
O(70, "Bâton démesuré", 1200, 3, stats="AP=65", image="baton gigantesque noueux couronne d'un cristal violet")
# ------------------------------------------------------------------ Objets avances
O(21, "Croc de vampire", 900, 4, [1], "AD=15 VOL=7")
O(24, "Ceinture de géant", 900, 4, [6], "HP=350")
O(25, "Marteau de Hautegarde", 1100, 4, [1, 6], "AD=15 HP=200", "Frapper donne {1a} de vitesse pendant 2 secondes.", "Rage:20")
O(26, "Grimoire d'échos", 850, 4, [2, 20], "AP=25 HATE=10")
O(27, "Gilet de ronces", 800, 4, [5, 5], "ARM=30", "Qui vous attaque reçoit {1a} dégâts magiques et ses soins sont réduits de 40 % pendant 3 secondes.", "Ronces:10/0")
O(28, "Manteau spectral", 1250, 4, [18, 6], "RM=35 HP=200", "Blessé par un champion, vous récupérez jusqu'à {1a} PV en 8 secondes.", "Regain:60")
O(29, "Lames jumelles", 1200, 4, [68, 4], "AS=15 CRIT=15 MSP=4")
O(71, "Arc recourbé", 700, 4, [4, 4], "AS=15", "Vos attaques infligent {1a} dégâts physiques en plus.", "CoupPhys:15", image="arc composite courbe a cornes, corde bleue")
O(72, "Fléau de patrouille", 1050, 4, [1, 1, 20], "AD=20 HATE=10", image="marteau d'armes a tete ronde cloutee, manche bleu")
O(73, "Dirk cranté", 1000, 4, [1, 1], "AD=20 LET=10", image="dague dentelee en scie, garde en griffes")
O(74, "Souffle court", 1450, 4, [22], "AD=20 PENA=18", image="arc noir brise dont s'echappe un souffle blanc")
O(75, "Appel de la meute", 800, 4, [1], "AD=15", "Vos dégâts physiques réduisent les soins de la cible de 40 % pendant 3 secondes.", "Plaie:0", image="hachette rouge a tete de loup, traces de griffes")
O(76, "Croissant de bûcheron", 1200, 4, [1, 1], "AD=20", "Vos attaques blessent aussi autour de la cible : {1a} % de votre attaque.", "Couperet:40/20", "Hydre", image="hache en croissant de lune, eclats de bois")
O(77, "Sceau de faille", 900, 4, [19, 20], "MANA=200 HATE=10", "Après un sort, votre prochaine attaque inflige {1a} % de votre attaque de base en plus. Recharge : 1,5 s.", "LameSort:100/0/0", "Lame de sort", image="sceau rond bleu et or fendu, energie dans la fissure")
O(78, "Carquois du zénith", 1300, 4, [22, 4], "AD=15 AS=15", "Vos attaques blessent les sbires de {1a} de plus.", "CoupSbire:20", image="carquois dore plein de fleches solaires")
O(79, "Buveuse de sorts", 1300, 4, [1, 18], "AD=25 RM=25", "Sous 30 % des PV, un bouclier de {1a} à {1b} absorbe la magie. Recharge : 90 s.", "LigneVie:110/280/1", "Ligne de vie", image="epee courte au coeur violet qui aspire des filaments")
O(80, "Ruban de vif-argent", 1300, 4, [18], "RM=30", "Actif : libère de tous les contrôles sauf les projections.", "Purge", "Vif-argent", ("Se libérer", 90, 0, 0), "ruban de mercure liquide noue autour d'un anneau")
O(81, "Éclat d'orage", 700, 4, [4], "AS=12", "Marcher et attaquer charge un éclair : l'attaque chargée inflige {1a} dégâts magiques en plus.", "Energie:60/0", image="pointe de cristal jaune ou court la foudre")
O(82, "Hache du foyer", 1200, 4, [1, 4, 4], "AD=20 AS=20", "Frapper donne {1a} de vitesse pendant 2 secondes.", "Rage:20", image="hache courte au tranchant rougeoyant, manche brule")
O(83, "Fronde d'éclaireur", 600, 4, [4], "AS=15", "Blesser un champion inflige {1a} dégâts magiques en plus. Recharge : 25 s, raccourcie par vos attaques.", "Premier:40/25", image="fronde de cuir et pierre bleue qui part")
O(84, "Sceau d'acier", 1100, 4, [1, 5, 5], "AD=15 ARM=30", image="medaillon d'acier frappe d'une lame, clous")
O(85, "Foreuse de Grom", 1150, 4, [1, 6], "AD=20 HP=250", image="foret spirale de mineur, poussiere de roche")
O(86, "Aileron de messager", 775, 4, [1, 1], "AD=15 MSP=4", image="petite aile de metal rouge sur une sangle")
O(87, "Brute de Cindrefer", 1300, 4, [1, 1, 20], "AD=25 LET=6 HATE=10", image="masse a engrenages et vapeur")
O(88, "Masque hanté", 1300, 4, [2, 6], "AP=30 HP=200", "En combat contre un champion, vos dégâts montent de {1a} % par seconde, jusqu'à {1b} %.", "Montee:2/6", image="masque de bois blanc aux orbites violettes")
O(89, "Alternateur de Cindrefer", 1100, 4, [2, 2], "AP=45", "Blesser un champion inflige {1a} dégâts magiques en plus. Recharge : 40 s.", "Premier:65/40", image="bobine de cuivre, arc bleu entre deux poles")
O(90, "Joyau piqué", 1100, 4, [2], "AP=25 PENMP=13", image="gemme violette craquelee, fumee noire")
O(91, "Feu follet en cage", 900, 4, [2], "AP=30 MSP=4", image="petite cage doree avec un feu follet blanc")
O(92, "Chapitre arraché", 1200, 4, [2, 19, 20], "AP=40 MANA=300 HATE=10", "Gagner un niveau rend {1a} % du mana.", "Chapitre:20", image="pages arrachees tenues par un sceau de cire bleue")
O(93, "Orbe d'amnésie", 800, 4, [2], "AP=25", "Vos dégâts magiques réduisent les soins de la cible de 40 % pendant 3 secondes.", "Plaie:1", image="sphere noire ou nage un visage vert")
O(94, "Brassard du chercheur", 1600, 4, [2, 2, 5], "AP=40 ARM=25", "Chaque ennemi achevé donne {1a} armure, jusqu'à {1b}.", "BrasArmure:0.5/15", image="brassard de cuir et de laiton a cadran solaire")
O(95, "Rempart de lierre", 1600, 4, [2, 2, 18], "AP=40 RM=25", image="ecu de feuillage lumineux, tige d'argent")
O(96, "Œil-de-faim", 1300, 4, [2, 6], "AP=25 HP=250 OMNI=5", image="oeil de metal rouge a paupiere d'ecailles")
O(97, "Catalyseur d'époques", 1300, 4, [6, 19], "HP=350 MANA=375", "Les dégâts reçus d'un champion rendent un peu de mana ; dépenser du mana rend un peu de vie.", "Eternite", "Éternité", image="prisme bleu et rouge dans trois anneaux de bronze")
O(98, "Miroir de poche", 900, 4, [2, 67], "AP=20 HATE=10 MANR=1.5", image="petit miroir a main turquoise, reflet etoile")
O(99, "Idole défendue", 600, 4, [67], "MANR=0.8 SOIN=8", image="statuette d'ivoire aux yeux bleus")
O(100, "Veste de mailles", 800, 4, [5, 5], "ARM=40", image="haubert epais plie, anneaux serres")
O(101, "Cape inversée", 850, 4, [18, 18], "RM=45", image="cape indigo retournee, doublure etoilee")
O(102, "Gemme de braise", 800, 4, [6, 20], "HP=200 HATE=10", image="gemme orange taillee en goutte, braise au centre")
O(103, "Cotte de gardien", 1000, 4, [5, 5], "ARM=40", "Les attaques reçues font {1a} dégâts de moins.", "Bloque:12", image="plastron de garde raye de coups")
O(104, "Targe de glace", 950, 4, [5, 19, 20], "ARM=25 MANA=300 HATE=10", image="petit bouclier rond en glace cercle de fer")
O(105, "Cendre de four", 1000, 4, [6, 6], "HP=150 HATE=5", "Blessé ou en combat, vous brûlez les ennemis proches : {1a} dégâts magiques par seconde.", "Immole:15/0", "Immolation", image="motte de cendre rouge dans une louche de fer")
O(106, "Plaque ailée", 800, 4, [6], "HP=200 MSP=4", image="petite plaque d'armure avec deux ailes d'argent")
O(107, "Bracelet de cristal", 800, 4, [6, 66], "HP=200 PVR=1.6", image="bracelet de quartz rose qui bat comme un coeur")
O(108, "Cendres funestes", 900, 4, [2, 2], "AP=30", "Vos sorts brûlent : {1a} dégâts en 3 secondes, le double sur les monstres.", "Brulure:21/0", image="urne ouverte, cendres incandescentes qui montent")
# ------------------------------------------------------------------ Objets majeurs : attaque et critique
O(7, "Lame du crépuscule", 3500, 5, [69, 22, 68], "AD=75 CRIT=25 DCRIT=30")
O(8, "Arc-tempête", 3100, 5, [69, 81, 68], "AD=50 AS=20 CRIT=25", "Marcher et attaquer charge un éclair : l'attaque chargée inflige {1a} dégâts magiques et donne 45 % de vitesse pendant 1,5 s.", "Energie:100/1")
O(10, "Faux sanglante", 3400, 5, [69, 21, 22], "AD=80 VOL=15", "Les soins en trop de vos attaques deviennent un bouclier de {1a} à {1b} PV.", "SangTrop:165/315")
O(35, "Arc du couchant", 3000, 5, [22, 71, 4], "AD=45 AS=40 MSP=4", "Toutes les trois attaques : {1a} à {1b} dégâts physiques en plus, davantage si la cible est blessée.", "Trois:120/200")
O(109, "Danseuse d'ombre", 2650, 5, [29, 4, 4], "AS=60 CRIT=25 MSP=8", "Vous traversez les unités.", "Fantome", image="double sabre fin croise, silhouettes fantomes")
O(110, "Canon du guetteur", 2650, 5, [29, 81], "AS=35 CRIT=25 MSP=4", "Marcher et attaquer charge un tir : l'attaque chargée porte 35 % plus loin et inflige {1a} dégâts magiques.", "Energie:40/2", image="long canon a lunette, bobine jaune")
O(111, "Ouragan de plumes", 2650, 5, [29, 4], "AS=40 CRIT=25 MSP=4", "À distance, vos attaques lancent deux traits sur les ennemis proches : {1a} % de votre attaque.", "Multitir:55", image="arbalete a trois arcs, tourbillon de plumes blanches")
O(112, "Percepteur", 2950, 5, [73, 22, 68], "AD=50 LET=10 CRIT=25", "Achève les champions sous {1a} % de leurs PV et donne {1b} or de plus.", "Execute:5/25", image="pistolet ancien orne de pieces, crane d'or")
O(113, "Œil du tyran", 3200, 5, [74, 68, 1], "AD=35 CRIT=25 PENA=35", "Jusqu'à {1a} % de dégâts en plus contre les champions qui ont plus de PV que vous.", "TueGeant:15", "Fatalité", image="grande arbalete d'acier a visee en oeil jaune")
O(114, "Memento de fer", 3000, 5, [74, 75, 68], "AD=35 CRIT=25 PENA=30", "Vos dégâts physiques réduisent les soins de 40 % pendant 3 secondes.", "Plaie:0", "Fatalité", image="fleche rouge a barbelures nouee d'un ruban noir")
O(115, "Arc du survivant", 3000, 5, [22, 21, 68], "AD=55 CRIT=25 VOL=10", "Sous 30 % des PV, un bouclier de {1a} à {1b} PV pendant 3 secondes. Recharge : 90 s.", "LigneVie:320/530/0", "Ligne de vie", image="arc rouge et or avec bouclier de lumiere")
O(116, "Voleuse de songes", 2900, 5, [72, 77, 68], "AD=60 HATE=15 CRIT=25", "Après un sort, votre prochaine attaque inflige {1a} % de votre attaque de base en plus et rend du mana.", "LameSort:125/0/3", "Lame de sort", image="faux courte bleue qui aspire une essence azur")
O(117, "Lames vives", 2650, 5, [29, 4, 4], "AS=40 CRIT=25 MSP=4", "Vos attaques raccourcissent de {1a} % les recharges de vos sorts.", "Vivacite:15", image="deux lames-pinceaux tenues dos a dos, trace d'encre bleue")
O(118, "Flèches de la dame sauvage", 3000, 5, [69, 68, 4], "AD=50 AS=35 CRIT=5", "Chaque attaque ajoute 0,4 % de critique, jusqu'à 25 %. Frapper un champion donne 30 % de vitesse d'attaque pendant 6 s, toutes les 40 s.", "Fauve:0.4/25", image="faisceau de fleches a plumes tigrees")
O(119, "Lame du roi sans ombre", 3200, 5, [21, 71, 22], "AD=40 AS=25 VOL=10", "Vos attaques infligent {1a} % des PV restants de la cible ({1b} % à distance). La troisième lui vole de la vitesse.", "RoiDechu:8/5", image="epee spectrale verte a couronne brisee")
O(120, "Fureur à deux mains", 3000, 5, [23, 71, 1], "AD=30 AP=30 AS=25", "Vos attaques infligent {1a} dégâts magiques et donnent 8 % de vitesse d'attaque, 4 fois. Au maximum, une attaque sur trois déclenche deux fois ses effets.", "Fureur:30", image="lame-totem en bois et os, flammes roses")
O(121, "Dernière borne", 3000, 5, [71, 71, 22], "AD=30 AS=35", "Vos attaques infligent {1a} dégâts magiques. Une fois sur deux, elles donnent de l'armure et de la résistance, puis de la pénétration.", "Terminus:30", "Fatalité", image="longue vue de fusil-rail bleu nuit et or")
O(122, "Bon sens perdu", 2800, 5, [71, 101, 4], "AS=50 RM=45 TEN=20", "Vos attaques infligent {1a} dégâts magiques.", "CoupMag:45", image="sabre courbe bleu translucide, esprit qui hurle")
O(123, "Cimeterre de vif-argent", 3200, 5, [80, 22, 68], "AD=40 CRIT=25 RM=35", "Actif : libère de tous les contrôles sauf les projections et accélère de 50 % pendant 1 s.", "Purge", "Vif-argent", ("Se libérer", 90, 0, 0), "cimeterre de mercure liquide")
O(124, "Optique de Cindrefer", 2800, 5, [78, 68, 1], "AD=50 AS=20 CRIT=25", "Plus la cible est loin, plus vos attaques font mal : jusqu'à {1a} %. Une élimination allonge votre portée de 100 pendant 8 s.", "Optique:10", image="lunette de tir a trois lentilles colorees")
O(125, "Carreaux du chasseur", 2650, 5, [29, 4], "AS=45 CRIT=25 MSP=4 HATE=10", "Après votre ultime, vos trois prochaines attaques sont critiques. Recharge : 45 s.", "Chasseur:3/45", image="trois carreaux noirs a pointe d'argent benis")
O(126, "Fil de foudre", 2700, 5, [81, 78], "AD=40 AS=35 MSP=4", "Vos trois premières attaques déchaînent un éclair qui saute sur {1b} ennemis : {1a} dégâts magiques. Recharge : 10 s.", "Statique:60/6", image="fil de cuivre tresse ou court un eclair bleu")
# ------------------------------------------------------------------ Letalite
O(127, "Spectre du colporteur", 2800, 5, [73, 86], "AD=55 LET=18 MSP=4", "Actif : +20 % de vitesse pendant 6 secondes et vous traversez les unités.", "Course:20/6", "", ("Hâte spectrale", 45, 0, 0), "katana spectral dans un fourreau de brume")
O(128, "Lauriers de l'arrogant", 3000, 5, [73, 72], "AD=60 LET=18 HATE=10", "Une élimination donne 15 attaque, +2 par victime depuis le début, pendant 90 secondes.", "Orgueil:15/2/90", image="couronne de lames autour d'une statue brisee")
O(129, "Lisière du Bois", 3000, 5, [73, 85], "AD=50 LET=15 HP=250", "Un voile arrête le prochain sort ennemi. Se refait après {1a} secondes sans dégâts.", "Voile:40", "Annulation", image="epee noire bordee de lune, voile sombre")
O(130, "Bonne fortune", 2700, 5, [73, 86], "AD=50 LET=15 MSP=4", "Hors combat, +{1a} létalité. Après une élimination, vitesse accrue pendant 2 secondes.", "Occasion:9", image="stylet courbe et masque de velours")
O(131, "Lame profanée", 2850, 5, [73, 76], "AD=55 LET=18 HATE=10", "Vos attaques blessent autour de la cible : {1a} % de votre attaque. Actif : tournoie, {1b} % de votre attaque.", "Couperet:40/80", "Hydre", ("Profanation", 10, 0, 450), "hache-hydre noire a trois gueules")
O(132, "Croc de vouivre", 2500, 5, [73, 22], "AD=55 LET=15", "Vos dégâts rongent les boucliers : {1a} % de moins sur la cible.", "RongeBouclier:50", image="lame en croc de vipere, venin vert")
O(133, "Rancune du greffier", 3000, 5, [74, 72], "AD=45 PENA=30 HATE=15", "Vos sorts ralentissent de {1a} % les ennemis sous la moitié de leurs PV.", "Rancune:30", "Fatalité", image="hache gelee enveloppee de chaines")
O(134, "Épée-bourrasque", 2900, 5, [73, 72], "AD=55 LET=10 HATE=10", "Marcher et attaquer charge un éclair : l'attaque chargée inflige {1a} dégâts et ralentit de 99 % un court instant.", "Energie:100/3", image="epee large traversee de foudre rouge")
O(135, "Arc de l'évidence", 2750, 5, [73, 72], "AD=55 LET=18 HATE=20", "Une élimination rend {1a} % de la recharge de votre ultime.", "Axiome:15", image="arc de cercle grave de formules dorees")
O(136, "Glaive éteint", 2600, 5, [73, 72], "AD=50 LET=15 HATE=15", "Vos attaques détruisent les balises en un coup de moins et devinent les balises proches.", "Ombre", image="glaive violet double pointe, oeil ferme")
O(137, "Ronge-rempart", 2900, 5, [73, 87], "AD=55 LET=20 HATE=15", "Après une élimination, votre prochaine attaque contre une tour inflige {1a} dégâts bruts.", "Bastion:400", image="belier en tete de taureau, pierres qui volent")
# ------------------------------------------------------------------ Combattants
O(37, "Couperet de Grom", 3000, 5, [25, 72], "AD=40 HP=400 HATE=20", "Vos dégâts physiques retirent {1a} % d'armure, {1b} fois.", "Entaille:6/5")
O(138, "Trois-serments", 3333, 5, [25, 77, 82], "AD=36 AS=30 HP=333 HATE=15", "Après un sort, votre prochaine attaque inflige {1a} % de votre attaque de base en plus. Frapper donne 20 de vitesse.", "LameSort:200/0/0 Rage:20", "Lame de sort", image="trois lames entrelacees or, bleu et rouge")
O(139, "Gage du lutteur", 3200, 5, [25, 22], "HP=400 TEN=20", "Attaque de base +{2a} %. Sous 30 % des PV, un bouclier de {1a} % de vos PV bonus. Recharge : 90 s.", "LigneVie:60/60/2 BaseAD:45", "Ligne de vie", image="poing de fer geant, sang et bouclier rouge")
O(140, "Danse des dettes", 3300, 5, [84, 72, 1], "AD=60 ARM=50 HATE=15", "{1a} % des dégâts reçus sont étalés sur 3 secondes. Une élimination efface le reste et vous soigne.", "Sursis:30", image="lame rouge dansant autour d'un crane")
O(141, "Gueule de la malemort", 3100, 5, [79, 72], "AD=60 RM=40 HATE=15", "Sous 30 % des PV, un bouclier de {1a} à {1b} absorbe la magie. Recharge : 90 s.", "LigneVie:200/360/1", "Ligne de vie", image="epee a gueule de demon violette")
O(142, "Guivre vorace", 3300, 5, [76, 21, 72], "AD=65 VOL=12 HATE=15", "Vos attaques blessent autour de la cible : {1a} % de votre attaque. Actif : balaie, {1b} % de votre attaque.", "Couperet:40/80", "Hydre", ("Croissant", 10, 0, 450), "hydre rouge a trois tetes en hache")
O(143, "Guivre colossale", 3300, 5, [76, 24], "AD=40 HP=600", "Vos attaques infligent {1b} % de vos PV en plus, et autour de la cible. Actif : votre prochaine attaque frappe bien plus fort.", "Titan:3/1", "Hydre", ("Croissant titanesque", 10, 0, 0), "enorme hydre de pierre verte")
O(144, "Entrave-marche", 3300, 5, [76, 82, 6], "AD=40 AS=25 HP=450", "Actif : balaie autour de vous et ralentit de {1b} % pendant 3 secondes.", "Balayage:80/35", "Hydre", ("Brise-pas", 15, 0, 450), "hallebarde a lames tournantes")
O(145, "Ciel entaillé", 3100, 5, [85, 72, 1], "AD=40 HP=400 HATE=10", "Votre première attaque contre un champion est critique et vous soigne. Recharge : 8 s par cible.", "CielFendu:120/6", image="epee qui fend un nuage dore")
O(146, "Soleil occulté", 2900, 5, [22, 72], "AD=60 HATE=15", "Deux coups rapprochés sur un champion : {1a} % de ses PV en dégâts et un bouclier. Recharge : 6 s.", "Eclipse:6/160", image="double lame et disque de soleil noir")
O(147, "Lance du pèlerin", 3100, 5, [85, 72, 1], "AD=45 HP=450", "+25 hâte pour vos sorts normaux. Chaque sort touchant un champion augmente les suivants de {1a} %, 4 fois.", "Chojin:3", image="lance de dragon bleue a pointe d'or")
O(148, "Plaque de prototype", 3000, 5, [25, 82], "AD=40 AS=20 HP=450", "+30 hâte pour votre ultime. Après l'avoir lancé : +{1a} % vitesse d'attaque et +{1b} % vitesse pendant 8 secondes.", "Surtension:30/15", image="plastron de cuivre a bobines rouges")
O(149, "Perce-carène", 3000, 5, [25, 22], "AD=40 HP=500 MSP=4", "Toutes les cinq attaques sur un champion ou un bâtiment : {1a} % de votre attaque de base et 5 % de vos PV en plus. Vos sbires proches subissent {1b} % de dégâts en moins.", "BriseCoque:120/20", image="ancre de fer qui brise une coque de navire")
O(150, "Lame-scie de Cindrefer", 3100, 5, [75, 85, 72], "AD=45 HP=450 HATE=15", "Vos dégâts physiques réduisent les soins de 40 % pendant 3 secondes.", "Plaie:0", image="tronconneuse a vapeur verte")
O(151, "Cotte du grand-veneur", 3300, 5, [85, 24], "AD=30 HP=550", "Vous gagnez {1a} % de vos PV bonus en attaque, davantage quand vous êtes blessé.", "Suzerain:2.5", image="cotte de mailles rouge sang a epaulieres de cornes")
O(152, "Fringale", 3000, 5, [21, 22, 20], "AD=60 OMNI=5 TEN=20", "Une élimination donne {1a} % d'omnivampirisme pendant 8 secondes.", "Faim:15", image="machoire de loup en acier, langue rouge")
O(153, "Harnais de survie", 2500, 5, [102, 107], "HP=600 HATE=15", "Sous 30 % des PV, vous récupérez {1a} à {1b} PV en 5 secondes et grandissez. Recharge : 120 s.", "Harnais:200/400", "Ligne de vie", image="harnais de sangles a fioles vertes")
O(154, "Entre chien et loup", 3100, 5, [77, 71, 2], "AP=70 AS=25 HP=300 HATE=20", "Après un sort, votre prochaine attaque frappe deux fois et vous soigne.", "LameSort:75/10/1", "Lame de sort", image="deux dagues soleil et lune")
O(155, "Poing de banquise", 2600, 5, [77, 100], "ARM=50 HP=300 HATE=15", "Après un sort, votre prochaine attaque inflige {1a} % de votre attaque de base et gèle le sol : ralentissement de 25 %.", "LameSort:150/0/2", "Lame de sort", image="gantelet d'acier couvert de glace")
# ------------------------------------------------------------------ Mages
O(9, "Coiffe de l'archimage", 3500, 5, [70, 70], "AP=130", "Votre puissance augmente de {1a} %.", "Coiffe:30")
O(36, "Masque de cendre", 3000, 5, [88, 108], "AP=60 HP=300", "Vos sorts brûlent {1b} % des PV de la cible en 3 secondes. En combat, vos dégâts montent jusqu'à {2b} %.", "Brulure:0/6 Montee:2/6")
O(156, "Écho du chœur vide", 2800, 5, [92, 23], "AP=100 MANA=600 HATE=10", "Vos sorts chargent un écho : {1a} dégâts magiques à la cible et à deux ennemis proches. Recharge : 12 s.", "Echo:75/12", image="diapason de cristal bleu qui resonne")
O(157, "Rancœur", 2700, 5, [92, 23], "AP=90 MANA=600 HATE=15", "+20 hâte pour votre ultime. Il brûle le sol sous les champions et retire {1a} de résistance magique.", "Malveillance:10", image="sceptre-serpent violet au sol fume")
O(158, "Torche d'encre ardente", 2800, 5, [92, 108], "AP=80 MANA=600 HATE=20", "Vos sorts brûlent : {1a} dégâts en 3 secondes. Chaque ennemi en feu augmente votre puissance de 4 %.", "Brulure:60/0 FeuNoir:4", image="torche de fer a flamme noire et mauve")
O(159, "Flamme sans lueur", 3200, 5, [70, 89], "AP=110 PENM=15", "Vos dégâts magiques et bruts font {1a} % de plus aux ennemis sous 40 % de leurs PV.", "FlammeOmbre:20", image="flamme noire a coeur blanc dans une main de fer")
O(160, "Grain d'orage", 2800, 5, [89, 91], "AP=90 PENM=15 MSP=6", "Retirer un quart des PV d'un champion en 2,5 secondes appelle la foudre : {1a} dégâts et un élan. Recharge : 30 s.", "Tempete:150/30", image="nuage d'orage en flacon")
O(161, "Fléau du tombeau", 3100, 5, [77, 91, 2], "AP=100 MSP=6 HATE=10", "Après un sort, votre prochaine attaque inflige {1a} % de votre attaque de base et {1b} % de votre puissance.", "LameSort:75/40/0", "Lame de sort", image="fleau d'os a trois cranes bleus")
O(162, "Dent d'aranéide", 2900, 5, [71, 26, 23], "AP=80 AS=50 HATE=15", "Vos attaques infligent {1a} dégâts magiques, plus {1b} % de votre puissance.", "DentNachor:15/15", image="grande dent de ver sculptee, runes roses")
O(163, "Sceptre des neiges lentes", 2600, 5, [23, 24], "AP=65 HP=400", "Vos sorts ralentissent de {1a} % pendant 1 seconde.", "SortLent:30", image="sceptre de glace a fleur de cristal")
O(164, "Ouvre-brèche", 3100, 5, [88, 96], "AP=70 HP=350 HATE=15", "En combat, vos dégâts montent jusqu'à {1b} %, puis vous gagnez 10 % d'omnivampirisme.", "Montee:2/8/10", image="dague-portail violette ouvrant une faille")
O(165, "Mire d'horizon", 2700, 5, [92, 89], "AP=110 HATE=25", "Toucher un champion à plus de 600 le révèle et augmente vos dégâts sur lui de {1a} % pendant 6 s.", "Horizon:10", image="telescope bleu et or pointe vers l'horizon")
O(166, "Élan des astres", 3000, 5, [91, 26, 6], "AP=70 HP=350 HATE=25 MSP=4", "Blesser un champion avec un sort donne {1a} de vitesse pendant 4 secondes.", "Cosmique:20", image="sphere de galaxie dans un anneau dore")
O(167, "Voile de la pleureuse", 3000, 5, [95, 23], "AP=105 RM=40", "Un voile arrête le prochain sort ennemi. Se refait après {1a} secondes sans dégâts.", "Voile:40", "Annulation", image="voile fantome vert pale sur un visage de pierre")
O(168, "Sablier d'or arrêté", 3250, 5, [94, 46], "AP=105 ARM=50", "Actif : {1a} secondes de stase. Rien ne vous touche, vous ne pouvez rien faire.", "Stase:2.5/0", "", ("Stase", 120, 0, 0), "grand sablier d'or au sable suspendu")
O(169, "Livre noir d'Ombeline", 2850, 5, [93, 88], "AP=75 HP=350 HATE=15", "Vos dégâts magiques réduisent les soins de 40 % pendant 3 secondes.", "Plaie:1", image="livre noir a machoire, langue marque-page")
O(170, "Bâton de l'Envers", 3000, 5, [90, 70], "AP=95 PENMP=40", groupe="Percée", image="baton creux dont la pointe avale la lumiere")
O(171, "Fleur de caveau", 3000, 5, [90, 26], "AP=75 PENMP=30 HATE=20", "Un champion qui meurt après vos coups fait éclore une fleur qui soigne votre équipe : {1a} PV.", "Crypte:150", "Percée", image="lys blanc pousse sur une tombe")
O(172, "Malédiction de la sangsue", 2900, 5, [90, 102], "AP=65 HP=350 HATE=15", "Vos dégâts magiques retirent {1a} % de résistance magique, 6 fois.", "SangMaudit:5/6", "Percée", image="poupee percee d'aiguilles rouges")
O(173, "Bâton des mille hivers", 2600, 5, [97, 23], "AP=45 HP=350 MANA=400", "Grandit pendant 10 minutes : jusqu'à +{1a} PV, +{1b} mana et +{1c} puissance, puis un niveau.", "Ages:200/200/30 Eternite", "Éternité", image="baton de pierre a trois anneaux qui tournent")
O(174, "Bâton du séraphin de verre", 2900, 5, [51, 92], "AP=70 MANA=600 HATE=25", "Votre puissance augmente de {2a} % du mana. À 360 mana gagnés, devient l'Étreinte du vitrail.", "Larme:5/360/175 ManaAP:1", "Larme", image="baton a ailes d'ange bleues")
O(175, "Étreinte du vitrail", 2900, 5, (), "AP=70 MANA=1000 HATE=25", "Puissance +{1a} % du mana. Sous 30 % des PV, un bouclier de {2b} % du mana. Recharge : 90 s.", "ManaAP:2 LigneVie:18/18/3", "Larme", image="grandes ailes blanches et bleues autour d'un baton")
O(176, "Lame-marée", 2900, 5, [51, 72, 1], "AD=35 MANA=500 HATE=15", "Votre attaque augmente de {2a} % du mana. À 360 mana gagnés, devient Mouramana.", "Larme:5/360/177 ManaAD:2", "Larme", image="katana bleu clair a garde en larme")
O(177, "Haute-marée", 2900, 5, (), "AD=35 MANA=860 HATE=15", "Attaque +{1a} % du mana. Vos coups sur les champions infligent en plus {2a} % du mana.", "ManaAD:2 Mouramana:1.2", "Larme", image="katana bleu incandescent, vague derriere")
O(178, "Recueil des vanités", 1500, 5, [50], "AP=20 HP=100", "Une élimination donne {1a} fragments de gloire, une assistance 2 ({1b} au plus). Chacun donne {1c} puissance ; à 10, +10 % de vitesse.", "Gloire:4/25/5", "Gloire", image="grimoire violet a clous d'or, ames qui sortent")
O(179, "Ceinture-fusée", 2650, 5, [89, 102], "AP=70 HP=300 HATE=15", "Actif : bondit en avant et lance un arc de fusées, {1a} dégâts magiques.", "Fusees:100/10", "", ("Propulsion", 40, 2, 350), "ceinture metallique a trois tuyeres")
O(180, "Clé de l'accompli", 2900, 5, [92, 70], "AP=90 MANA=400 HATE=10", "Actif : pendant 8 secondes, vos sorts font {1a} % de dégâts en plus et coûtent le double de mana.", "Actualise:15/8", "", ("Surcharge", 60, 0, 0), "cube d'energie bleu aux aretes dorees")
O(181, "Masque des profondeurs", 2650, 5, [102, 101], "HP=350 RM=45 HATE=15", "Les ennemis proches perdent {1a} % de résistance magique.", "Abyssal:30", image="masque de poisson des profondeurs, bronze vert")
# ------------------------------------------------------------------ Tanks
O(11, "Plastron de granit", 2700, 5, [103, 24], "ARM=75 HP=350", "Les coups critiques reçus font {1a} % de moins. Actif : ralentit de 70 % les ennemis proches pendant 2 secondes.", "Granit:30", "", ("Secousse", 90, 0, 450))
O(12, "Voile des anciens", 2700, 5, [28, 102], "RM=50 HP=400 HATE=10 PVR=2", "Soins et boucliers reçus : +{1a} %.", "SoinRecu:25")
O(13, "Cœur de titan", 3100, 5, [24, 24, 107], "HP=1000 PVR=2", "Si vous avez beaucoup de PV bonus, {1a} % de vos PV par seconde après 8 secondes sans être blessé.", "Titanesque:3")
O(182, "Cuirasse de ronces", 2450, 5, [27, 100, 6], "ARM=75 HP=150", "Qui vous attaque reçoit {1a} dégâts magiques, plus une part de votre armure, et ses soins sont réduits de 40 %.", "Ronces:20/10", image="armure herissee de longues epines noires")
O(183, "Cape de fournaise", 2700, 5, [105, 100], "ARM=50 HP=350 HATE=10", "Vous brûlez les ennemis proches : {1a} dégâts magiques par seconde, plus 1 % de vos PV bonus.", "Immole:20/1", "Immolation", image="cape dorée en flammes de soleil")
O(184, "Brasier muet", 2700, 5, [105, 101], "RM=40 HP=400 HATE=10", "Vous brûlez les ennemis proches : {1a} dégâts magiques par seconde ; ceux que vous achevez explosent.", "Immole:20/1/1", "Immolation", image="lanterne fendue a lumiere blanche et verte")
O(185, "Cœur de Skarn", 2500, 5, [104, 103], "ARM=75 MANA=400 HATE=20", "Les ennemis proches attaquent {1a} % moins vite.", "CoeurGele:20", image="coeur de glace bleu dans une cuirasse")
O(186, "Force du vieux bois", 2800, 5, [101, 106], "RM=55 HP=400 MSP=4", "Chaque sort reçu renforce : à 8, +70 résistance magique et +6 % de vitesse.", "ForceNature:8/70", image="cape de feuilles et d'ecorce en tempete")
O(187, "Tour jumelle", 2900, 5, [101, 28], "RM=80 HP=400 PVR=2", "Après 15 secondes sans dégâts magiques, un bouclier de {1a} % de vos PV absorbe la magie.", "Rook:15/15", image="tour d'echecs verte en armure")
O(188, "Plaque du noyé", 2900, 5, [100, 106], "ARM=55 HP=350 MSP=4", "Marcher donne de l'élan : jusqu'à {1a} de vitesse. L'attaque suivante le libère et inflige {1b} dégâts.", "Elan:40/60", "Élan", image="plastron rouille avec algues et ancre")
O(189, "Carapace changeante", 3200, 5, [100, 101, 102], "ARM=45 RM=45 HP=300", "Après 5 secondes de combat, armure et résistance magique bonus +{1a} %.", "Protee:30", image="armure changeante bronze et vert, formes mouvantes")
O(190, "Cœur de forge", 3000, 5, [24, 24, 6], "HP=900 PVR=1", "Près d'un champion, une charge se prépare en 3 secondes : l'attaque suivante inflige {1a} dégâts, plus 6 % de vos PV, et vous donne des PV pour toujours. Recharge : 30 s par cible.", "CoeurAcier:70/6", image="coeur mecanique rouge en acier")
O(191, "Long chagrin", 2800, 5, [100, 102], "ARM=60 HP=400 HATE=15", "En combat, toutes les 4 secondes, vous volez de la vie aux champions proches : {1a} dégâts magiques, 250 % rendus.", "Desespoir:30", image="visage de pierre en pleurs, chaines violettes")
O(192, "Veille d'hiver", 2400, 5, [51, 102, 6], "HP=550 MANA=500 HATE=15", "PV +{2a} % du mana. À 360 mana gagnés, devient Hiver sans fin.", "Larme:5/360/193 ManaPV:15", "Larme", image="bouclier de neige et de fourrure")
O(193, "Hiver sans fin", 2400, 5, (), "HP=550 MANA=860 HATE=15", "PV +{1a} % du mana. Ralentir ou immobiliser un champion donne un bouclier. Recharge : 8 s.", "ManaPV:15 HiverBouclier:100", "Larme", image="grand bouclier de glace orne de loup")
O(194, "Ouvreur de sentes", 2500, 5, [106, 100], "ARM=40 HP=300 MSP=4", "Vous courez plus vite ; à pleine allure, votre attaque ralentit de {1a} % et vos alliés proches courent {1b} % plus vite.", "Pionnier:50/12", "Élan", image="botte et drapeau plantes sur une crete")
O(195, "Seconde chance", 3200, 5, [69, 100], "AD=55 ARM=45", "À la mort, vous ressuscitez après 4 secondes avec {1a} % de vos PV de base. Recharge : 300 s.", "Ange:50/300", image="ange de pierre aux ailes repliees, aureole")
# ------------------------------------------------------------------ Soutien
O(14, "Sceptre lunaire", 2200, 5, [102, 98], "AP=25 HP=200 HATE=20 MANR=2", "Vos soins et boucliers rebondissent sur un autre allié : {1a} % de l'effet.", "Rebond:30")
O(38, "Égide des veilleurs", 2200, 5, [102, 5, 18], "HP=200 ARM=30 RM=30 HATE=10", "Actif : un bouclier de {1a} à {1b} PV pour vous et vos alliés proches pendant 2,5 secondes.", "Egide:200/360", "", ("Dévotion", 90, 0, 800))
O(196, "Pluie de grâce", 2300, 5, [102, 99], "HP=200 HATE=15 MANR=1.6 SOIN=10", "Actif : après 2,5 secondes, un pilier soigne vos alliés de {1a} à {1b} PV et blesse les ennemis.", "Redemption:200/400", "", ("Intervention", 90, 2, 5500), "pilier de lumiere tombant sur un calice")
O(197, "Calice lustral", 2300, 5, [102, 99], "HP=250 HATE=15 MANR=1.6 SOIN=12", "Actif : libère un allié de ses contrôles et le soigne de {1a} à {1b} PV.", "Mikael:100/250", "", ("Purifier", 120, 3, 650), "calice d'argent rempli d'eau pure")
O(198, "Encensoir de braise", 2200, 5, [99, 91], "AP=45 SOIN=10 MANR=2 MSP=4", "Vos soins et boucliers donnent à l'allié {1a} % de vitesse d'attaque et {1b} dégâts magiques par attaque pendant 6 secondes.", "Encens:25/20", image="encensoir dore, fumee rose, braises")
O(199, "Bâton des eaux vives", 2250, 5, [99, 91], "AP=35 SOIN=10 MANR=2 HATE=15", "Vos soins et boucliers donnent à vous deux {1a} puissance et {1b} hâte pendant 6 secondes.", "EauxVives:45/10", image="baton bleu d'ou coule une riviere")
O(200, "Échos de la crypte", 2200, 5, [98, 102], "AP=35 HP=200 HATE=20 MANR=2", "Blesser un champion garde un éclat d'âme, 2 au plus ; votre prochain soin ou bouclier les rend : {1a} PV et autant de dégâts.", "Helia:50", image="statue de femme d'ou sortent deux ames bleues")
O(201, "Chant de marche", 2200, 5, [102, 98], "AP=50 HATE=15 MANR=2 MSP=4", "Actif : +{1a} % de vitesse pour vous et vos alliés proches pendant 4 secondes.", "Chant:30/4", "", ("Inspiration", 75, 0, 1000), "cor de bataille ivoire et rubans verts")
O(202, "Mandat du régent", 2250, 5, [98, 23], "AP=60 HATE=20 MANR=2", "Ralentir ou immobiliser un champion le marque ; le coup d'un allié fait éclater la marque : {1a} % de ses PV.", "Mandat:10", image="sceau rouge et or, aigle imperial invente")
O(203, "Serment partagé", 2300, 5, [102, 100], "HP=200 ARM=40 HATE=10", "Vous prenez pour votre allié le plus proche {1a} % des dégâts que lui font les champions, et les dégâts qu'il leur inflige vous rendent {1b} % en PV.", "Serment:12/10", image="deux gantelets qui se serrent, ruban bleu")
O(204, "Convergence des givres", 2200, 5, [104, 6], "HP=300 ARM=25 RM=25 HATE=10", "Après votre ultime, une tempête de glace vous entoure 5 secondes : {1a} dégâts par seconde et ralentissement de 30 %.", "Zek:50/5", image="deux tornades de glace et de feu melees")
O(205, "Cœur de l'aube", 2500, 5, [99, 98], "AP=45 SOIN=16 MANR=2", "Votre régénération de mana augmente vos soins et votre puissance.", "Aurore:2/5", image="soleil levant dans un coeur de verre")
O(206, "Flûtes du bocage", 2000, 5, [104, 6], "HP=200 ARM=20 RM=20 HATE=15", "Ralentir ou immobiliser un champion donne {1a} % de vitesse et {1b} % de vitesse d'attaque à vos alliés proches.", "Flutes:20/25", image="flute de pan en os et cuivre, notes")
O(207, "Diadème du chœur", 2200, 5, [98, 99], "AP=40 SOIN=10 HP=200 MANR=2", "En combat, soigne toutes les 4 secondes l'allié proche le plus blessé de {1a} PV.", "Diademe:40", image="diademe d'argent a harpe miniature")
O(208, "Pierre de veille", 1100, 5, [102], "HP=150 HATE=10", "Garde jusqu'à 3 balises de contrôle, et vous pouvez en poser une de plus. PV, attaque, puissance et hâte de vos objets : +{1a} %.", "Veille:12", image="pierre bleue gravee d'un oeil ouvert")
O(209, "Chant de la plaie", 0, 5, (), "HP=200 PVR=0.8 MANR=0.8", "Récompense de quête. Après un sort, votre attaque inflige {1a} % de votre attaque de base et la cible reçoit 10 % de dégâts en plus.", "LameSort:150/0/4 QueteFin", "Soutien", image="lame fine rouge entouree de notes")
O(210, "Contre-astre", 0, 5, (), "HP=200 PVR=0.8 MANR=0.8", "Récompense de quête. Les dégâts des champions sont réduits de {1a} % pendant 2 secondes, puis une onde ralentit. Recharge : 18 s.", "Celeste:35/18 QueteFin", "Soutien", image="deux astres opposes sur un ecu")
O(211, "Tisse-rêves", 0, 5, (), "HP=200 PVR=0.8 MANR=0.8", "Récompense de quête. Soigner ou protéger un allié réduit le prochain coup qu'il reçoit et renforce sa prochaine attaque.", "Reves:100/60 QueteFin", "Soutien", image="attrape-reves bleu et rose, bulles")
O(212, "Traîneau des neiges", 0, 5, (), "HP=200 PVR=0.8 MANR=0.8", "Récompense de quête. Ralentir ou immobiliser un champion soigne votre allié le plus blessé et vous, et vous accélère. Recharge : 30 s.", "Traineau:120/30 QueteFin", "Soutien", image="petit traineau de bois sculpte, neige")
O(213, "Pique du domaine", 0, 5, (), "HP=200 PVR=0.8 MANR=0.8", "Récompense de quête. Vos sorts font exploser une faille : {1a} dégâts magiques, plus 3 % des PV. Recharge : 8 s.", "Zak:20/8 QueteFin", "Soutien", image="pique tordue violette, petit chien de l'ombre")

IMAGES = {}                      # icones deja peintes (0 a 38) : aucune description


# ================================================================== Verifications et ecriture
def fr(x):
    s = ("%.1f" % x).rstrip("0").rstrip(".")
    return s.replace(".", ",")


NOMS = (("AD", "attaque"), ("AP", "puissance"), ("HP", "PV"), ("PVR", "PV par seconde"), ("MANA", "mana"), ("MANR", "mana par seconde"), ("ARM", "armure"), ("RM", "résistance magique"), ("AS", "% vitesse d'attaque"), ("CRIT", "% chance de critique"), ("DCRIT", "% dégâts critiques"),
        ("HATE", "hâte"), ("LET", "létalité"), ("PENA", "% pénétration d'armure"), ("PENM", "pénétration magique"), ("PENMP", "% pénétration magique"), ("VOL", "% vol de vie"), ("OMNI", "% omnivampirisme"), ("SOIN", "% soins et boucliers"), ("MS", "vitesse"), ("MSP", "% vitesse"), ("TEN", "% ténacité"), ("RRAL", "% résistance aux ralentissements"))


def texte(o):
    def p(m):
        return fr(o["eff"][int(m.group(1)) - 1][1]["abcd".index(m.group(2))])
    return re.sub(r"\{(\d)([abcd])\}", p, o["texte"])


def main():
    ici = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    N = max(L) + 1
    assert sorted(L) == list(range(N)), sorted(set(range(N)) - set(L))
    for o in L.values():
        somme = sum(L[c]["prix"] for c in o["de"])
        assert somme <= o["prix"], (o["n"], o["nom"], somme, o["prix"])
        for c in o["de"]:
            assert L[c]["rang"] <= o["rang"] or o["rang"] == 2, (o["nom"], L[c]["nom"])
        for k in o["stats"]:
            assert k in CLES, k
        texte(o)
    effets = sorted({e for o in L.values() for e, _ in o["eff"]})
    q = lambda s: 'TEXT("%s")' % s.replace("\\", "\\\\").replace('"', '\\"')
    num = lambda x: ("%g" % x) + ("f" if "." in "%g" % x or "e" in "%g" % x else ".f")
    S = ["// Ecrit par Scripts/objets.py : ne pas modifier a la main.", "// %d objets, %d effets." % (N, len(effets)), "#if defined(OBJETS_EFFETS)", "enum class EEff : uint8 { Rien, %s, Nb };" % ", ".join(effets), "#elif defined(OBJETS_TABLE)"]
    for n in range(N):
        o = L[n]
        st = " ".join("I.Bonus.%s = %s;" % (CLES[k], num(v / 100 if k in PCT else v)) for k, v in o["stats"].items())
        lignes = ["+%s%s%s" % (fr(o["stats"][k]), " " if not t.startswith("%") else " ", t) for k, t in NOMS if k in o["stats"]]
        ef = " ".join("I.Effets.Add({ EEff::%s, { %s } });" % (e, ", ".join(num(x) for x in (p + [0] * 4)[:4])) for e, p in o["eff"])
        a = o["actif"]
        ac = "I.Actif = %s; I.ActifCD = %s; I.ActifCible = %d; I.ActifPortee = %s;" % (q(a[0]), num(a[1]), a[2], num(a[3])) if a else ""
        S.append("Add(%s, %s, %s, %d, %d, { %s }, %s, [](FMobaItem& I) { %s %s %s });" % (q(o["nom"]), q(", ".join(lignes)), q(texte(o)), o["prix"], o["rang"], ", ".join(map(str, o["de"])), q(o["groupe"]), st, ef, ac))
    S.append("#endif")
    with open(os.path.join(ici, "Source", "MobaArena", "MobaObjetsTable.inl"), "w", encoding="utf-8-sig", newline="\n") as f:
        f.write("\n".join(S) + "\n")
    RG = ("Consommable", "Départ", "Bottes", "Base", "Avancé", "Majeur", "Balise")
    M = ["# Icones des objets", "", "Une image par objet : `Saved/Art/T_UI_I<numero>.png`, 256 x 256, pleine, sans bord. Les objets 0 a 38 existent deja (ne pas les refaire).", ""]
    for n in range(N):
        o = L[n]
        if o["image"]:
            M.append("- **%d** %s (%s) : %s" % (n, o["nom"], RG[o["rang"]].lower(), o["image"]))
    with open(os.path.join(ici, "Art", "OBJETS.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(M) + "\n")
    c = [sum(o["rang"] == r for o in L.values()) for r in range(7)]
    print(N, "objets", dict(zip(RG, c)), len(effets), "effets")
    print(" ".join(effets))


if __name__ == "__main__":
    main()
