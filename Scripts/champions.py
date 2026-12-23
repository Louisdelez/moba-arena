"""Les champions : statistiques, capacites, histoires. Ecrit Source/MobaArena/MobaChampionsTable.inl.

Lancer : <python de Blender> Scripts/champions.py
Les effets hors du commun sont dans MobaSorts.cpp ; ici, les nombres et les textes.
Une capacite : (nom, texte, visee, "parametres"). Visees : Line Ground Nova Dash Buff Heal Cone Unit Ally Blink.
"""
import os
import re
import unicodedata

ICI = os.path.dirname(os.path.abspath(__file__))
import sys                                                                              # noqa: E402
sys.path.insert(0, ICI)
from champions_recits import RECITS                                                      # noqa: E402
from champions_60 import SUITE                                                           # noqa: E402

for _i in range(30, 90):                                                                 # les ateliers rendent une histoire par fichier
    _p = os.path.join(ICI, "..", "Art", "recits", "%d.py" % _i)
    if os.path.exists(_p) and _i not in RECITS:
        _d = {}
        exec(compile(open(_p, encoding="utf-8").read(), _p, "exec"), _d)
        RECITS[_i] = _d["RECIT"]

# Statistiques par classe : HP, HP/s, mana, mana/s, attaque, armure, resistance, attaques/s, vitesse | par niveau
CLASSES = {
    "mage": ((530, .9, 390, 2.6, 51, 20, 30, .62, 332), (80, .11, 42, .16, 2.8, 3.6, .7, .016)),
    "tireur": ((520, .8, 290, 1.7, 57, 22, 28, .66, 330), (84, .12, 38, .12, 3.0, 3.6, .7, .033)),
    "assassin": ((560, 1.4, 300, 1.9, 60, 27, 30, .67, 345), (88, .15, 38, .13, 3.4, 3.6, 1.2, .028)),
    "combattant": ((600, 1.7, 290, 1.6, 61, 32, 31, .65, 343), (95, .18, 40, .12, 3.6, 3.8, 1.3, .028)),
    "tank": ((650, 1.9, 300, 1.7, 58, 37, 32, .62, 335), (104, .20, 42, .13, 3.3, 4.2, 1.5, .02)),
    "soutien": ((530, 1.1, 370, 2.7, 50, 24, 30, .63, 332), (82, .13, 46, .19, 2.7, 3.7, .8, .018)),
}

N, S = "nom", "sorts"
CHAMPIONS = [
    # ------------------------------------------------------------------ 6
    dict(id=6, nom="Odile", titre="la Ravaudeuse", role="Mage", f=1, d=1, lieu="Hautegarde, le Faubourg des Ficelles", accent=(1, .18, .14), corps=((.35, .12, .08), (.42, .33, .10)), taille=1.04, anim="Unarmed/Attack/MM_Attack_02",
         classe="mage", portee=600, plus=dict(HP=10), objets=(32, 156, 159, 9, 168, 170), debut=16,
         conseil="Gardez votre étourdissement prêt, puis lancez Bastien au milieu de la mêlée.",
         histoire="Couturière du Faubourg, elle rapièce les jouets, les manteaux et parfois les gens. Bastien, l'ours de sa fille, n'a jamais accepté de rester une peluche.",
         passif=("Dernier point", "Tous les quatre sorts, le fil est tendu : le prochain sort offensif étourdit ses cibles."),
         sorts=[("Coup d'aiguille", "Pique une cible. Si elle en meurt, la mana est rendue et la recharge réduite de moitié.", "Unit", "CD 4, Mana 60 , Range 625, Dmg 78 35, AP .75, Vit 1500"),
                ("Pluie d'épingles", "Une poignée d'épingles blesse tout le monde dans un cône.", "Cone", "CD 8, Mana 85, Range 600, Angle 50, Dmg 70 42, AP .8"),
                ("Dé à coudre", "Un allié gagne un bouclier et de la vitesse. Tant que le bouclier est là, ceux qui le frappent se piquent.", "Ally", "CD 13 .8, Mana 45, Range 800, Shield 60 38, MS .22, Dur 3, Color 1 .75 .35"),
                ("Bastien", "Le grand ours rapiécé tombe du ciel, brûle ce qui l'approche et se bat pour elle pendant 45 secondes. Relancer : lui montrer une cible.", "Ground", "CD 120 20, Mana 100, Range 625, Rad 270, Del .1, Dmg 150 110, AP .65")]),
    # ------------------------------------------------------------------ 7
    dict(id=7, nom="Nerys", titre="la Cartographe des Astres", role="Mage", f=1, d=1, lieu="L'observatoire de Sahr-Vey", accent=(.42, .45, 1), corps=((.05, .06, .22), (.35, .25, .08)), taille=1.08, anim="Unarmed/Attack/MM_Attack_02",
         classe="mage", portee=550, objets=(32, 156, 159, 9, 170, 168), debut=16,
         conseil="Semez des étoiles, puis repoussez-les sur vos adversaires pour les étourdir.",
         histoire="Elle dresse la carte d'un ciel qui n'existe plus au-dessus du Bois. Chaque étoile qui manque, elle la remplace.",
         passif=("Éclats d'étoile", "Toucher un champion avec un sort, ou monter de niveau, rapporte des éclats. À 40, Pose d'étoile se recharge plus vite ; à 60, Main du ciel ajoute des dégâts bruts ; à 80, Vent solaire s'élargit ; à 100, Conjonction achève les blessés ; à 120, puissance +15 %."),
         sorts=[("Pose d'étoile", "Une étoile tombe, blesse, puis reste six secondes au sol.", "Ground", "CD 6, Mana 45, Range 800, Rad 200, Del .55, Dmg 72 35, AP .65"),
                ("Main du ciel", "Attrape l'étoile ou le sbire le plus proche. Relancer : le jette, blesse et ralentit.", "Ground", "CD 11 .7, Mana 60, Range 950, Rad 225, Del .3, Dmg 70 40, AP .7, Slow .3 1.5"),
                ("Vent solaire", "Repousse ennemis et étoiles devant elle. Les étoiles projetées étourdissent.", "Cone", "CD 15, Mana 50, Range 700, Angle 56, Dmg 75 38, AP .6, Pousse 330"),
                ("Conjonction", "Toutes ses étoiles, et au moins trois, s'abattent sur une seule cible.", "Unit", "CD 110 12, Mana 100, Range 700, Dmg 80 42, AP .17, Vit 1700")]),
    # ------------------------------------------------------------------ 8
    dict(id=8, nom="Tobrek", titre="le Ferrailleur", role="Mage", f=0, d=1, lieu="Cindrefer", accent=(.25, 1, .72), corps=((.30, .15, .06), (.10, .22, .18)), taille=1.10, anim="Unarmed/Attack/MM_Attack_01",
         classe="mage", portee=550, plus=dict(HP=80, Armor=5), objets=(32, 158, 172, 168, 9, 170), debut=16,
         conseil="Installez trois tourelles, restez derrière elles et laissez venir.",
         histoire="Blaireau et mécanicien, chassé de la guilde pour avoir fait mieux avec des ordures que les maîtres avec de l'or.",
         passif=("Bon voisinage", "Se déplace 20 % plus vite près des tours alliées et de ses tourelles."),
         sorts=[("Tourelle de fortune", "Pose une tourelle qui tire toute seule. Trois au maximum ; elles s'arrêtent s'il s'éloigne.", "Ground", "CD 16 1, Mana 20, Range 350, Rad 60, Charges 3"),
                ("Volée de boulons", "Cinq fusées en éventail. Chacune fait moins mal si la précédente a déjà touché.", "Line", "CD 11 1, Mana 65, Range 1050, Rad 55, Vit 1900, Count 5, Angle 24, Dmg 65 34, AP .55"),
                ("Grenade à ressort", "Blesse et ralentit dans une zone ; étourdit ceux qui sont au centre.", "Ground", "CD 11 .4, Mana 85, Range 970, Rad 250, Del .4, Dmg 60 40, AP .6, Slow .35 2"),
                ("Surchauffe", "Le prochain sort est décuplé : tourelle géante, quatre salves de fusées ou grenade à trois rebonds.", "Buff", "CD 100 15, Mana 100, Color 1 .55 .15")]),
    # ------------------------------------------------------------------ 9
    dict(id=9, nom="Xhal", titre="la Faim d'Ailleurs", role="Mage", f=0, d=1, lieu="L'Envers", accent=(.62, 1, .12), corps=((.08, .03, .14), (.16, .24, .03)), taille=1.18, anim="Unarmed/Attack/MM_Attack_03",
         classe="mage", portee=500, plus=dict(HP=50, Armor=3), objets=(32, 158, 172, 36, 9, 168), debut=16,
         conseil="Posez la peste sur un sbire mourant : elle voyage toute seule jusqu'à vos adversaires.",
         histoire="Il fut un prophète qui priait un ciel vide. Un jour, quelque chose a répondu, et avait faim.",
         passif=("Mue", "S'il n'a pas été blessé depuis un moment, le premier coup d'un champion ne lui fait presque rien et ne peut pas le contrôler."),
         sorts=[("Appel de l'Envers", "Deux portes s'ouvrent et se referment l'une sur l'autre : blesse et réduit au silence.", "Ground", "CD 6, Mana 80, Range 900, Rad 400, Del .45, Dmg 78 38, AP .6, Silence 1.4"),
                ("Portée", "Fait éclore des rampants. Chaque autre sort lancé en prépare un de plus (trois au maximum).", "Ground", "CD 8, Mana 40, Range 450, Rad 60, Dmg 0 0"),
                ("Peste affamée", "Ronge une cible pendant quatre secondes. Si elle meurt, la peste saute sur sa voisine et rend de la mana.", "Unit", "CD 13 1.3, Mana 65, Range 650, Dmg 80 36, AP .8"),
                ("Festin", "Cloue une cible sur place et la dévore pendant deux secondes et demie. Bouger interrompt le festin.", "Unit", "CD 130 20, Mana 100, Range 700, Dmg 140 95, AP .8, Supprime 2.5")]),
    # ------------------------------------------------------------------ 10
    dict(id=10, nom="Lior", titre="le Voleur de Cartes", role="Tireur", f=0, d=1, lieu="Les Marches", accent=(.18, .62, 1), corps=((.28, .16, .07), (.06, .12, .26)), taille=1.08, anim="Pistol/MM_Pistol_Fire",
         classe="tireur", portee=550, objets=(31, 176, 138, 119, 114, 10), debut=15,
         conseil="Touchez avec Tir franc le plus souvent possible : tous vos sorts reviennent plus vite.",
         histoire="Il vole des cartes, pas des trésors. Les trésors sont à ceux qui savent lire ; lui, il sait surtout courir.",
         passif=("Élan du voleur", "Chaque sort qui touche accélère ses attaques de 10 % pendant 6 secondes, jusqu'à cinq fois."),
         sorts=[("Tir franc", "Un trait précis qui déclenche ses effets d'attaque. S'il touche, tous ses sorts gagnent 1,5 seconde.", "Line", "CD 5.5 .25, Mana 30, Range 1180, Rad 60, Vit 2000, Dmg 20 25, AD 1.25, AP .15, Phys, SurCoup"),
                ("Marque au trésor", "Marque le premier champion touché. Le toucher encore fait exploser la marque.", "Line", "CD 12, Mana 50, Range 1180, Rad 80, Vit 1700, Dmg 80 55, BAD .7, AP .75, Color 1 .8 .25"),
                ("Raccourci", "Se téléporte et tire sur l'ennemi le plus proche, d'abord celui qui porte la marque.", "Blink", "CD 26 3, Mana 90, Range 475, Dmg 80 50, BAD .5, AP .75"),
                ("Grande traversée", "Une onde d'énergie traverse toute la carte et tous les champions sur sa route.", "Line", "CD 115 15, Mana 100, Range 20000, Rad 160, Vit 2000, Dmg 330 170, BAD 1, AP .9, Perce, Canal .9")]),
    # ------------------------------------------------------------------ 11
    dict(id=11, nom="Isaure", titre="la Vitrailleuse", role="Mage", f=1, d=1, lieu="Les cathédrales de Hautegarde", accent=(1, .92, .55), corps=((.55, .50, .40), (.35, .08, .08)), taille=1.07, anim="Unarmed/Attack/MM_Attack_02",
         classe="mage", portee=550, objets=(32, 156, 165, 9, 159, 170), debut=16,
         conseil="Entravez, posez la rosace, frappez pour éclater le reflet, puis finissez par Plein midi.",
         histoire="Elle peignait la lumière pour les autres. Quand la nuit a gagné sa cathédrale, elle a décroché les vitraux et elle est partie avec.",
         passif=("Reflet", "Ses sorts laissent un reflet sur les ennemis. Une attaque, ou Plein midi, le fait éclater."),
         sorts=[("Entrave de plomb", "Retient sur place les deux premiers ennemis touchés.", "Line", "CD 11 .5, Mana 50, Range 1180, Rad 70, Vit 1250, PerceN 2, Dmg 80 38, AP .65, Root 2"),
                ("Vitrail protecteur", "Un panneau de verre part, puis revient : chaque passage protège les alliés traversés.", "Line", "CD 14 1, Mana 60, Range 1050, Rad 115, Vit 1500, Dur 2.5, Color .55 .8 1"),
                ("Rosace", "Une zone de lumière ralentit pendant cinq secondes. Relancer : elle éclate.", "Ground", "CD 10 .5, Mana 75, Range 1050, Rad 300, Del .1, Dmg 65 48, AP .8, Slow .3 .4"),
                ("Plein midi", "Après une seconde, un rayon immense traverse tout sur son passage.", "Line", "CD 60 10, Mana 100, Range 3300, Rad 120, Canal .8, Dmg 300 100, AP 1.15")]),
    # ------------------------------------------------------------------ 12
    dict(id=12, nom="Brannoc", titre="le Dernier Passeur", role="Soutien", f=0, d=1, lieu="Sel-Morne", accent=(.35, 1, .55), corps=((.07, .10, .09), (.16, .13, .08)), taille=1.20, anim="Unarmed/Attack/MM_Attack_01",
         classe="soutien", portee=425, plus=dict(HP=50, Armor=6), objets=(33, 203, 194, 206, 183, 182), debut=17,
         conseil="Accrochez une cible, sautez dessus, et laissez la lanterne derrière vous pour vos alliés.",
         histoire="Son bac a coulé une nuit de brume, avec ses passagers et lui. Il a repris le service le lendemain.",
         passif=("Droit de passage", "Les ennemis morts près de lui laissent parfois une âme. La ramasser donne pour toujours de l'armure et de la puissance."),
         sorts=[("Ancre jetée", "Accroche le premier ennemi et le tire vers lui. Relancer : il bondit au bout de la chaîne.", "Line", "CD 19 1.7, Mana 80, Range 1050, Rad 70, Vit 1850, Canal .45, Dmg 80 45, AP .8, Stun 1.4, Pousse -380"),
                ("Lanterne", "Pose une lanterne qui protège le premier allié venu. Cliquer dessus ramène cet allié jusqu'à Brannoc.", "Ground", "CD 21 1, Mana 50, Range 950, Rad 150, Shield 50 25, Dur 4"),
                ("Coup de gaffe", "Balaie tout sur une bande, dans le sens choisi, et ralentit.", "Line", "CD 12 .5, Mana 60, Range 500, Rad 170, Vit 0, Canal .25, Dmg 75 40, AP .7, Pousse 280, Slow .3 1"),
                ("Rive des noyés", "Cinq murs d'eau noire se dressent autour de lui. Le premier traversé fait très mal et ralentit presque à l'arrêt.", "Nova", "CD 130 15, Mana 100, Rad 420, Canal .4, Dmg 230 130, AP 1, Slow .9 2")]),
    # ------------------------------------------------------------------ 13
    dict(id=13, nom="Ysra", titre="la Peau-de-Lune", role="Combattante", f=1, d=1, lieu="Les Canopées d'Ilune", accent=(.55, .85, 1), corps=((.20, .13, .09), (.45, .48, .55)), taille=1.09, anim="Unarmed/Attack/MM_Attack_01",
         classe="assassin", portee=525, plus=dict(Mana=60), objets=(32, 156, 159, 9, 170, 168), debut=16,
         conseil="Lancez le javelot de très loin, puis bondissez en lynx sur la proie qu'il a marquée.",
         histoire="Chez elle, chaque enfant choisit une peau à la première lune. Elle a pris celle que personne n'avait jamais rendue.",
         passif=("Pistage", "Plus rapide dans les buissons et juste après. Le javelot et le collet marquent une proie : en lynx, elle bondit deux fois plus loin et frappe plus fort."),
         sorts=[("Javelot", "Plus il vole loin, plus il fait mal (jusqu'à trois fois).", "Line", "CD 6, Mana 55, Range 1450, Rad 42, Vit 1300, Dmg 70 22, AP .5"),
                ("Collet", "Un piège caché pendant deux minutes. Celui qui marche dessus saigne et devient visible.", "Ground", "CD 13 1, Mana 45, Range 850, Rad 70, Dmg 40 38, AP .2"),
                ("Chant de lune", "Soigne un allié, jusqu'au double s'il est très blessé, et accélère ses attaques.", "Ally", "CD 12, Mana 60, Range 900, Heal 40 24, AP .33, AS .3, Dur 6"),
                ("Peau-de-Lune", "Change de forme : elfe au javelot, ou lynx tout en griffes. Disponible dès le premier niveau.", "Buff", "CD 3, Mana 0"),
                ("Morsure", "Sa prochaine attaque mord : bien plus fort sur une cible blessée ou marquée.", "Buff", "CD 6, Mana 0, Dmg 10 26, AD .6, AP .45"),
                ("Bond", "Bondit et griffe à l'arrivée. Deux fois plus loin vers une proie marquée.", "Dash", "CD 6, Mana 0, Range 375, Rad 150, Vit 1500, Dmg 60 45, AP .3"),
                ("Coup de griffes", "Lacère tout ce qui est devant elle.", "Cone", "CD 6, Mana 0, Range 330, Angle 170, Dmg 75 52, AP .45")]),
    # ------------------------------------------------------------------ 14
    dict(id=14, nom="Ravane", titre="l'Encre Vivante", role="Assassin", f=1, d=0, lieu="Les archives de Noctaine", accent=(.95, .10, .16), corps=((.02, .02, .03), (.45, .42, .38)), taille=1.06, anim="Unarmed/Attack/MM_Attack_02",
         classe="assassin", portee=125, objets=(33, 131, 136, 128, 133, 195), debut=15,
         conseil="Posez une tache derrière la cible : vos plumes et vos ratures partent des deux côtés.",
         histoire="Elle a volé un livre que personne ne devait finir. Depuis, elle en est le dernier chapitre.",
         passif=("Mot de la fin", "Sa première attaque sur un ennemi sous la moitié de ses PV fait bien plus mal (une fois toutes les 10 secondes par cible)."),
         sorts=[("Plume volante", "Une plume-lame traverse tout. Ses doubles lancent la leur en même temps.", "Line", "CD 6, Mana 45, Range 925, Rad 50, Vit 1800, Dmg 80 38, BAD 1, Phys, Perce"),
                ("Tache", "Un double d'encre file à cet endroit. Relancer : elle échange sa place avec lui.", "Ground", "CD 20 1.5, Mana 35, Range 650, Rad 60, Vit 2200"),
                ("Rature", "Tranche tout autour d'elle et autour de ses doubles, qui ralentissent aussi.", "Nova", "CD 5 .3, Mana 40, Rad 290, Dmg 65 28, BAD .7, Phys"),
                ("Signature", "Hors d'atteinte un instant, elle signe une cible. Trois secondes plus tard, une part de tous les dégâts reçus éclate.", "Unit", "CD 115 15, Mana 60, Range 625, Dmg 0 0, AD 1, Phys")]),
    # ------------------------------------------------------------------ 15
    dict(id=15, nom="Corvan", titre="le Bretteur des Toits", role="Combattant", f=0, d=0, lieu="Les toits de Hautegarde", accent=(.45, .70, 1), corps=((.03, .04, .08), (.35, .05, .05)), taille=1.12, anim="Unarmed/Attack/MM_Attack_02",
         classe="combattant", portee=175, reserve=100, plus=dict(HP=-20), objets=(31, 109, 7, 115, 114, 140), debut=15,
         conseil="Deux estocs, puis le tourbillon : dès qu'un ennemi décolle, votre ultime est prêt.",
         histoire="Il se bat en duel pour des affaires d'honneur. Le plus souvent, celui des autres, et contre paiement.",
         passif=("Panache", "Marcher charge un bouclier qui se lève au premier coup d'un champion. Ses chances de critique sont doublées. Il n'utilise pas de mana."),
         sorts=[("Estoc", "Un coup d'épée long et étroit. Après deux coups au but, le suivant devient un tourbillon qui soulève.", "Line", "CD 4, Mana 0, Range 475, Rad 55, Vit 1250, Dmg 20 25, AD 1, Phys, SurCoup"),
                ("Voile de plumes", "Un mur de plumes avance doucement et arrête tous les projectiles ennemis.", "Line", "CD 25 1.5, Mana 0, Range 350, Rad 180, Vit 0"),
                ("Passe", "Traverse une cible d'un trait. Impossible deux fois de suite sur la même.", "Unit", "CD .5, Mana 0, Range 475, Dmg 60 12, BAD .2, AP .6"),
                ("Envol final", "Rejoint un champion en l'air et le garde suspendu une seconde sous une pluie de coups.", "Unit", "CD 70 20, Mana 0, Range 1400, Rad 350, Dmg 200 140, BAD 1.4, Phys, Air 1")]),
    # ------------------------------------------------------------------ 16
    dict(id=16, nom="Regnault", titre="le Grand Roque", role="Mage", f=0, d=1, lieu="La cour de Hautegarde", accent=(1, .80, .35), corps=((.55, .52, .45), (.04, .04, .05)), taille=1.12, anim="Unarmed/Attack/MM_Attack_01",
         classe="mage", portee=575, plus=dict(HP=115, Armor=8), objets=(32, 162, 156, 9, 170, 168), debut=16,
         conseil="Vos pions frappent à votre place : posez-les près des ennemis et restez loin.",
         histoire="Automate offert au roi pour perdre aux échecs. Il n'a jamais perdu, et le roi n'a jamais pardonné.",
         passif=("Tour en ruine", "S'il reste deux secondes sur les ruines d'une tour, il la relève pour 45 secondes (une fois toutes les trois minutes)."),
         sorts=[("En avant", "Ses pions glissent vers l'endroit choisi, blessent et ralentissent sur leur route.", "Line", "CD 11 1, Mana 50, Range 740, Rad 90, Vit 1500, Dmg 75 30, AP .4, Slow .25 1"),
                ("Pion", "Pose un pion pour dix secondes. Attaquer près de lui le fait frapper avec sa lance.", "Ground", "CD 9 .75, Mana 35, Range 525, Rad 60, Charges 2"),
                ("Roque", "Échange sa place avec un pion et gagne un bouclier.", "Ground", "CD 17 1.5, Mana 60, Range 1100, Rad 60, Vit 1900, Shield 80 45, AP .5, Dur 2"),
                ("Rang de tours", "Une rangée de tours avance, repousse tout, puis barre le passage aux ennemis.", "Line", "CD 115 15, Mana 100, Range 450, Rad 300, Vit 1400, Dmg 190 150, AP .75, Pousse 420")]),
    # ------------------------------------------------------------------ 17
    dict(id=17, nom="Aldrun", titre="la Fauconnière", role="Mage", f=1, d=1, lieu="Skarn", accent=(.30, 1, .75), corps=((.30, .26, .22), (.32, .06, .05)), taille=1.10, anim="Unarmed/Attack/MM_Attack_01",
         classe="mage", portee=525, plus=dict(HP=15), objets=(32, 156, 166, 9, 168, 170), debut=16,
         conseil="Tout part du faucon : placez-le d'abord, frappez ensuite.",
         histoire="Son clan lui a donné un œuf pour la consoler d'un deuil. Le faucon a éclos avec les aurores dans les ailes.",
         passif=("Serment du gant", "Ses attaques ajoutent des dégâts magiques, qui montent si elle frappe la même cible."),
         sorts=[("Va", "Envoie le faucon : il blesse sur sa route et à l'arrivée, puis y reste.", "Ground", "CD 6 .75, Mana 35, Range 815, Rad 175, Vit 1400, Dmg 62 30, AP .5"),
                ("Battement d'ailes", "Le faucon bat des ailes : blesse, puis le vent accélère les alliés et ralentit les ennemis.", "Buff", "CD 7, Mana 70, Rad 260, Dmg 70 46, AP .7, MS .3, Slow .25 1.2"),
                ("Reviens", "Le faucon rejoint un allié et le protège. Tant qu'il est posé sur lui, armure et résistance augmentent.", "Ally", "CD 9, Mana 60, Range 1100, Shield 60 33, AP .45, Dur 2.5, Dmg 60 30, Vit 1850"),
                ("Œil du cyclone", "Après un instant, le faucon aspire tous les ennemis proches et les projette vers lui.", "Buff", "CD 110 15, Mana 100, Rad 400, Del .6, Dmg 240 100, AP .9, Air .75, Pousse -330")]),
    # ------------------------------------------------------------------ 18
    dict(id=18, nom="Marla", titre="Boulet-Rouge", role="Tireuse", f=1, d=1, lieu="Les corsaires de Hoshira", accent=(1, .25, .35), corps=((.35, .05, .05), (.10, .11, .15)), taille=1.10, anim="Pistol/MM_Pistol_Fire",
         classe="tireur", portee=525, objets=(31, 118, 111, 7, 113, 10), debut=15,
         conseil="Grenailles contre une cible, boulets contre un groupe. Après une élimination, foncez.",
         histoire="Renvoyée de trois équipages pour excès d'enthousiasme. Le quatrième, c'est le sien.",
         passif=("Que la fête commence", "Après une élimination, une aide ou une tour détruite : vitesse folle qui s'éteint peu à peu, et attaques plus rapides."),
         sorts=[("Chargement", "Passe des grenailles (attaques de plus en plus rapides) aux boulets (portée, dégâts de zone, mais de la mana à chaque tir).", "Buff", "CD .8, Mana 0, Bascule"),
                ("Tir de chasse", "Un tir tendu, très loin : blesse, ralentit et montre le premier ennemi touché.", "Line", "CD 8 1, Mana 50, Range 1450, Rad 60, Vit 3200, Canal .55, Dmg 10 50, AD 1.5, Phys, Slow .4 2"),
                ("Mâchoires", "Trois pièges à requins en ligne. Ils mordent et retiennent le premier champion.", "Ground", "CD 22 2, Mana 70, Range 900, Rad 65, Dmg 70 48, AP 1, Root 1.5"),
                ("Salve royale", "Un boulet géant traverse la carte. Plus il vient de loin et plus la cible est blessée, plus il explose fort.", "Line", "CD 80 10, Mana 100, Range 20000, Rad 140, Vit 1900, Splash 400, Dmg 280 150, BAD 1.3, Phys, Exec .25, Canal .5")]),
    # ------------------------------------------------------------------ 19
    dict(id=19, nom="Silas", titre="le Fossoyeur d'Argent", role="Tireur", f=0, d=1, lieu="Les cimetières de Noctaine", accent=(.75, .85, 1), corps=((.16, .17, .20), (.05, .05, .07)), taille=1.13, anim="Pistol/MM_Pistol_Fire",
         classe="tireur", portee=550, objets=(31, 119, 120, 7, 10, 195), debut=15,
         conseil="Trois coups d'affilée sur la même cible : même les plus solides tombent.",
         histoire="Il enterre les gens deux fois : une fois comme il faut, une fois parce qu'ils ont insisté.",
         passif=("Pas de repos", "Se déplace plus vite vers les champions ennemis qu'il voit."),
         sorts=[("Pas de côté", "Une roulade courte. L'attaque suivante frappe plus fort.", "Dash", "CD 4 .5, Mana 30, Range 300, Rad 0, Vit 950, Dmg 0 0, AD .8"),
                ("Carreaux d'argent", "Capacité passive : le troisième coup d'affilée sur une cible inflige des dégâts bruts selon ses PV.", "Buff", "CD 0, Mana 0, Passif, Dmg 50 15, PVC .06"),
                ("Refus", "Repousse une cible. Contre un mur, elle y reste clouée et souffre deux fois.", "Unit", "CD 20 2, Mana 90, Range 550, Vit 2200, Dmg 50 35, BAD .5, Phys, Pousse 475"),
                ("Heure du crépuscule", "Attaque renforcée pendant plusieurs secondes. Pas de côté rend invisible un instant.", "Buff", "CD 100 15, Mana 80, Dur 8")]),
    # ------------------------------------------------------------------ 20
    dict(id=20, nom="Zaia", titre="la Lame-Retour", role="Tireuse", f=1, d=1, lieu="Les Caravanes de Sahr-Vey", accent=(1, .68, .12), corps=((.40, .20, .05), (.05, .25, .28)), taille=1.10, anim="Unarmed/Attack/MM_Attack_03",
         classe="tireur", portee=500, objets=(31, 116, 7, 109, 113, 115), debut=15,
         conseil="Gardez le Voile pour le sort qui compte, et lancez la chasse avant tout le monde.",
         histoire="Garde de caravane. Elle ne lance son disque qu'une fois par combat : il connaît le chemin du retour.",
         passif=("Course du sable", "Toucher un champion la fait accélérer pendant une seconde et demie."),
         sorts=[("Aller-retour", "Le disque traverse tout, puis revient. Il perd un peu de force à chaque cible.", "Line", "CD 9 .6, Mana 70, Range 1150, Rad 90, Vit 1500, Dmg 40 20, AD .8, AP .6, Phys, Perce"),
                ("Ricochet", "Pendant quatre secondes, ses attaques rebondissent d'un ennemi à l'autre.", "Buff", "CD 12, Mana 60, AS .25, Dur 4"),
                ("Voile du sort", "Un voile arrête le prochain sort ennemi et la soigne.", "Buff", "CD 22 1.5, Mana 0, Dur 1.5, Color .2 .9 .85"),
                ("Chasse ouverte", "Toute l'équipe accélère pendant huit secondes.", "Buff", "CD 110 20, Mana 100, Rad 1000, MS .24, Dur 8")]),
    # ------------------------------------------------------------------ 21
    dict(id=21, nom="Oubok", titre="le Souffle-Venin", role="Tireur", f=0, d=1, lieu="Sel-Morne", accent=(1, .55, .05), corps=((.08, .22, .06), (.40, .18, .03)), taille=1.04, anim="Unarmed/Attack/MM_Attack_02",
         classe="tireur", portee=550, objets=(31, 119, 111, 120, 7, 195), debut=15,
         conseil="Empoisonnez tout le monde, puis faites éclater le venin d'un seul coup.",
         histoire="Dans son marais, on dit bonjour de loin. Il trouve les visiteurs un peu pâles, surtout après.",
         passif=("Peau toxique", "Ses attaques empoisonnent : des dégâts bruts pendant six secondes, jusqu'à six doses."),
         sorts=[("Camouflage", "Se fond dans le décor et accélère. En sortir rend ses attaques plus rapides.", "Buff", "CD 16, Mana 40, Stealth, MS .10, Dur 10"),
                ("Calebasse", "Une flaque ralentit et empoisonne pendant trois secondes.", "Ground", "CD 13 1, Mana 70, Range 950, Rad 260, Del .3, Dmg 0 0, Slow .35 .7"),
                ("Contagion", "Fait éclater tout le venin des ennemis proches : plus il y a de doses, plus ça fait mal.", "Nova", "CD 12 1, Mana 60, Rad 1150, Dmg 20 12, Phys"),
                ("Grand souffle", "Pendant six secondes : plus de portée, plus d'attaque, et ses tirs traversent tout.", "Buff", "CD 90, Mana 100, Dur 6")]),
    # ------------------------------------------------------------------ 22
    dict(id=22, nom="Hilda", titre="Brise-Givre", role="Combattante", f=1, d=0, lieu="Skarn", accent=(.45, .88, 1), corps=((.06, .07, .09), (.42, .44, .46)), taille=1.24, anim="Unarmed/Attack/MM_Attack_03",
         classe="combattant", portee=175, plus=dict(HP=40), objets=(33, 37, 139, 11, 12, 13), debut=15,
         conseil="Touchez avec le bord de la hache, faites monter les entailles à cinq, puis tranchez.",
         histoire="Elle a fendu le lac gelé où son frère était tombé. La glace est restée sur la lame ; lui aussi, dit-elle.",
         passif=("Morsure du froid", "Ses coups entaillent et font saigner, jusqu'à cinq fois. À cinq entailles sur un champion, elle entre en fureur et gagne beaucoup d'attaque."),
         sorts=[("Grande volée", "Fait tourner sa hache. Le tranchant blesse plus et la soigne pour chaque champion touché.", "Nova", "CD 9 .75, Mana 30, Rad 440, Del .7, Dmg 50 30, AD 1.05, Phys"),
                ("Fend-genou", "Sa prochaine attaque frappe plus fort et ralentit presque à l'arrêt.", "Buff", "CD 5, Mana 30, AD .45, Phys, Slow .85 1"),
                ("Crochet", "Ramène devant elle tous les ennemis d'un cône. Ses coups ignorent aussi une part de l'armure.", "Cone", "CD 24 2.5, Mana 60, Range 535, Angle 52, Dmg 0 0, Phys, Pull, Slow .4 1"),
                ("Verdict du Nord", "Bondit sur une cible : dégâts bruts, plus forts à chaque entaille. Si elle meurt, peut recommencer.", "Unit", "CD 120 20, Mana 100, Range 475, Dmg 125 125, BAD .75, Phys")]),
    # ------------------------------------------------------------------ 23
    dict(id=23, nom="Itzel", titre="la Plume du Serpent", role="Combattante", f=1, d=0, lieu="Tlaccan", accent=(.10, .95, .55), corps=((.28, .14, .07), (.06, .30, .20)), taille=1.10, anim="Unarmed/Attack/MM_Attack_01",
         classe="combattant", portee=175, plus=dict(HP=-45, Armor=-4), objets=(33, 138, 119, 139, 140, 11), debut=15,
         conseil="Plongez sur une cible, soulevez-la avec Trois piqûres, puis chassez les autres avec le cercle.",
         histoire="Danseuse sacrée. À Tlaccan, la dernière danse de l'année se fait avec une lance, et face à quelqu'un.",
         passif=("Danse du jaguar", "Une attaque sur trois frappe plus fort et la soigne."),
         sorts=[("Trois piqûres", "Ses trois prochaines attaques frappent plus fort. La dernière soulève la cible.", "Buff", "CD 8 .5, Mana 30, Dmg 14 8, BAD .35, Phys, Air .65"),
                ("Souffle de plumes", "Un long coup de lance qui ralentit, puis des attaques plus rapides.", "Line", "CD 12 1, Mana 50, Range 900, Rad 60, Vit 0, Canal .3, Dmg 45 30, AD .7, Phys, Slow .5 1.5, AS .35, Dur 5"),
                ("Plongeon", "Fond sur une cible et ralentit autour d'elle.", "Unit", "CD 11 .5, Mana 50, Range 650, Rad 150, Vit 2300, Dmg 50 25, AP .6, Slow .3 .6"),
                ("Cercle du soleil", "Balaie autour d'elle et repousse tout le monde, sauf sa proie. Pendant trois secondes, ce qui vient de loin ne la touche plus.", "Nova", "CD 110 10, Mana 100, Rad 440, Dmg 80 95, BAD 1, Phys, Pousse 380, Stun .6")]),
    # ------------------------------------------------------------------ 24
    dict(id=24, nom="Ossian", titre="le Carillonneur", role="Combattant", f=0, d=0, lieu="Le cimetière de Hautegarde", accent=(.35, .75, 1), corps=((.17, .12, .08), (.22, .12, .30)), taille=1.18, anim="Unarmed/Attack/MM_Attack_03",
         classe="combattant", portee=175, objets=(33, 37, 151, 139, 11, 12), debut=15,
         conseil="Creusez des tombes avec Dernier coup, réveillez-les, puis lâchez tout ce monde sur une cible marquée.",
         histoire="Il sonnait pour les morts. Un hiver, il y en a eu tant que la cloche s'est fendue, et qu'ils ont répondu.",
         passif=("Glas", "Les ennemis morts près de lui laissent des tombes. Elles servent à relever des revenants."),
         sorts=[("Dernier coup", "Sa prochaine attaque frappe plus fort et le soigne ; si elle tue, elle creuse une tombe. Réveille aussi toutes les tombes proches.", "Buff", "CD 7 .75, Mana 25, Dmg 30 25, BAD .5, Phys, Heal 12 12"),
                ("Enclos", "Un cercle de pierres tombales enferme les ennemis pendant quatre secondes.", "Ground", "CD 20 1.5, Mana 70, Range 700, Rad 235, Del .4"),
                ("Brume de deuil", "Une boule de brume blesse et ralentit. Les revenants bondissent sur les ennemis marqués.", "Line", "CD 12 1, Mana 70, Range 900, Rad 90, Vit 1300, Splash 180, Dmg 70 33, AP .7, Slow .3 2"),
                ("La Dame du glas", "Une grande revenante marche avec lui, puis seule sur la voie s'il s'éloigne. Quelques revenants l'accompagnent.", "Ground", "CD 150 25, Mana 100, Range 600, Rad 60")]),
    # ------------------------------------------------------------------ 25
    dict(id=25, nom="Ormond", titre="la Vieille Marée", role="Tank", f=0, d=0, lieu="Lys-Profonde", accent=(.15, .85, .85), corps=((.12, .28, .24), (.42, .22, .18)), taille=1.28, anim="Unarmed/Attack/MM_Attack_01",
         classe="tank", portee=150, objets=(34, 203, 194, 11, 12, 13), debut=17,
         conseil="Collez-vous à un allié fragile, porte levée : rien ne passe.",
         histoire="Il gardait la porte d'une cité que la mer a prise. Il a gardé la porte.",
         passif=("Coups de marée", "Ses attaques marquent les champions ; les alliés peuvent continuer le compte. À quatre marques, la cible est étourdie."),
         sorts=[("Lame de fond", "Une vague blesse, ralentit fortement et pose une marque.", "Line", "CD 9 .5, Mana 45, Range 1000, Rad 75, Vit 1700, Dmg 75 45, PVM .025, Slow .7 1.8"),
                ("Je suis là", "Bondit vers un allié : tous les deux gagnent de l'armure et de la résistance.", "Ally", "CD 12 1, Mana 45, Range 650, Vit 1700, Dur 3"),
                ("Porte de nacre", "Lève sa porte dans une direction : elle arrête les projectiles et encaisse une grande part des coups de face.", "Line", "CD 17 1.5, Mana 40, Range 300, Rad 170, Vit 0, Dur 3"),
                ("Raz-de-marée", "Une vague soulève tout sur sa route et laisse une eau qui ralentit.", "Line", "CD 130 15, Mana 100, Range 1250, Rad 125, Vit 1400, Canal .4, Dmg 150 110, AP .6, Air 1.1, Perce")]),
    # ------------------------------------------------------------------ 26
    dict(id=26, nom="Cheneval", titre="le Dernier Chêne", role="Tank", f=0, d=0, lieu="Le Bois-sans-Aube", accent=(1, .52, .12), corps=((.14, .09, .05), (.10, .14, .05)), taille=1.34, anim="Unarmed/Attack/MM_Attack_03",
         classe="tank", portee=150, objets=(33, 183, 187, 13, 182, 12), debut=17,
         conseil="Clouez une cible avec vos racines et laissez des glands dans les buissons.",
         histoire="Le seul arbre qui se souvienne du soleil. Il marche pour vérifier qu'il ne s'est pas levé ailleurs.",
         passif=("Sève", "Régulièrement, sa prochaine attaque le soigne. Chaque sort lancé ou reçu raccourcit l'attente."),
         sorts=[("Coup de tronc", "Frappe le sol : une onde blesse, repousse et ralentit devant lui.", "Line", "CD 8 .5, Mana 45, Range 600, Rad 110, Vit 1800, Dmg 65 42, AP .4, PVC .02, Perce, Pousse 180, Slow .7 .6"),
                ("Racines avançantes", "Devient racines, hors d'atteinte, et fonce sur une cible qu'il cloue au sol.", "Unit", "CD 14 1, Mana 60, Range 525, Vit 1300, Dmg 60 28, AP .4, Root 1.2"),
                ("Gland éveillé", "Lance un gland qui attend, puis court après le premier ennemi et éclate. Deux fois plus fort dans un buisson.", "Ground", "CD 12, Mana 60, Range 1000, Rad 230, Del .5, Dmg 55 28, AP .35, PVM .05, Slow .45 2"),
                ("Forêt en marche", "Une vague de racines avance lentement sur toute la largeur et retient chaque champion touché.", "Line", "CD 120 10, Mana 100, Range 2600, Rad 120, Vit 800, Canal .4, Dmg 150 75, AP .75, Root 1.8")]),
    # ------------------------------------------------------------------ 27
    dict(id=27, nom="Arlo", titre="le Jongleur Écarlate", role="Assassin", f=0, d=0, lieu="Le cirque de Noctaine", accent=(1, .14, .10), corps=((.35, .03, .03), (.45, .40, .32)), taille=1.07, anim="Unarmed/Attack/MM_Attack_02",
         classe="assassin", portee=130, reserve=0, plus=dict(HP=50, Armor=4), objets=(32, 154, 162, 9, 159, 168), debut=16,
         conseil="Ne courez pas après les gens : courez après vos dagues.",
         histoire="Il promet au public qu'il ne rate jamais. Le public s'assoit loin.",
         passif=("Rappel", "Une élimination ou une aide rend presque tous ses sorts. Ramasser une dague au sol tranche tout autour de lui."),
         sorts=[("Dague rebondissante", "Touche une cible, puis deux autres. La dague retombe derrière la première.", "Unit", "CD 10 1, Mana 0, Range 625, Vit 1700, Dmg 85 34, AP .4"),
                ("En l'air", "Lance une dague au-dessus de lui et accélère. Elle retombe après une seconde.", "Buff", "CD 15 1, Mana 0, MS .6, Dur 1.25"),
                ("Tour de passe", "Apparaît près d'un ennemi, d'un allié ou d'une dague, et frappe l'ennemi le plus proche.", "Blink", "CD 14 1.5, Mana 0, Range 725, Dmg 30 18, AD .45, AP .28"),
                ("Grand final", "Tourne sur lui-même et crible les trois champions les plus proches pendant deux secondes et demie.", "Nova", "CD 90 15, Mana 0, Rad 550, Dmg 25 12, AP .19, BAD .16")]),
    # ------------------------------------------------------------------ 28
    dict(id=28, nom="Phalène", titre="la Charmeuse", role="Mage", f=1, d=1, lieu="Les Canopées d'Ilune", accent=(.85, .60, 1), corps=((.42, .36, .52), (.50, .46, .40)), taille=1.06, anim="Unarmed/Attack/MM_Attack_02",
         classe="mage", portee=550, objets=(32, 156, 159, 9, 168, 170), debut=16,
         conseil="Charmez d'abord : la lune revient ensuite toute seule sur une cible qui marche vers vous.",
         histoire="Elle ne ment jamais. Elle regarde les gens, et ils se mentent très bien tout seuls.",
         passif=("Poudre d'ailes", "Tous les neuf ennemis touchés par ses sorts, elle se soigne. Une élimination la soigne davantage."),
         sorts=[("Lune jouet", "Une petite lune part et revient. Au retour, ses dégâts sont bruts.", "Line", "CD 7, Mana 60, Range 880, Rad 100, Vit 1500, Dmg 42 25, AP .48, Perce"),
                ("Trois lucioles", "Elle accélère, et trois lucioles cherchent les ennemis proches, les champions d'abord.", "Buff", "CD 9 1, Mana 30, Rad 725, Vit 1500, Dmg 50 24, AP .4, MS .35, Dur 1.6"),
                ("Regard doré", "Charme le premier ennemi touché : il marche vers elle sans pouvoir rien faire.", "Line", "CD 13, Mana 60, Range 980, Rad 62, Vit 1550, Dmg 80 38, AP .7, Charme 1.5, Slow .4 1.5"),
                ("Vol de minuit", "S'envole un peu plus loin en lançant trois éclats. Trois envols en douze secondes ; une élimination en rend un.", "Dash", "CD 120 20, Mana 100, Range 480, Rad 600, Vit 1900, Dmg 60 30, AP .33")]),
    # ------------------------------------------------------------------ 29
    dict(id=29, nom="Oriel", titre="la Voix des Falaises", role="Soutien", f=0, d=1, lieu="Hautegarde", accent=(1, .85, .25), corps=((.16, .32, .52), (.30, .20, .06)), taille=1.10, anim="Unarmed/Attack/MM_Attack_01",
         classe="soutien", portee=550, objets=(58, 200, 201, 198, 205, 196), debut=16,
         conseil="Restez près de votre équipe et ne cessez jamais de jouer.",
         histoire="Les ponts de Hautegarde chantent dans le vent. Lui seul connaît les paroles.",
         passif=("Accord", "Après trois sorts, son attaque suivante résonne. L'effet dépend du dernier air : dégâts, cible affaiblie ou ralentie."),
         sorts=[("Refrain vaillant", "Blesse les deux ennemis les plus proches et donne de la force aux alliés autour.", "Nova", "CD 8, Mana 55, Rad 825, Dmg 42 33, AP .4"),
                ("Berceuse", "Le soigne, soigne l'allié le plus blessé, et protège tout le monde autour.", "Heal", "CD 10, Mana 80, Rad 900, Heal 38 20, AP .15, Shield 25 20, Dur 2, Color .45 1 .6"),
                ("Air de route", "Toute l'équipe proche accélère.", "Nova", "CD 14, Mana 60, Rad 750, MS .22, Dur 3, Color .6 .75 1"),
                ("Note tenue", "Une ligne de musique qui force tout le monde à danser sur place.", "Line", "CD 130 20, Mana 100, Range 950, Rad 140, Vit 2400, Dmg 150 95, AP .5, Stun 1.5, Perce")]),
]

CHAMPIONS += SUITE
TOUS = 6 + len(CHAMPIONS)

# Capacites passives des six premiers
PASSIFS = {
    0: ("Second souffle", "Sans coup de champion pendant 8 secondes, il récupère vite ses PV. Plus il est blessé, plus il récupère."),
    1: ("La prime", "Toutes les 12 secondes, sa première attaque sur un champion fait plus mal, le montre et rapporte un peu d'or."),
    2: ("Verre en fusion", "Ses sorts mettent le feu. À la troisième brûlure, la cible explose et blesse ses voisins."),
    3: ("Cœur de pierre", "Dix secondes sans dégâts, et une carapace se reforme : un bouclier égal à 10 % de ses PV."),
    4: ("Entrée en scène", "Après 5 secondes sans toucher un champion, sa prochaine attaque contre l'un d'eux frappe bien plus fort et ralentit."),
    5: ("Goutte de lune", "Quand ses sorts touchent un ennemi, l'allié proche le plus blessé récupère des PV."),
}

MOTS = dict(CD=("CD", "CDPerLevel"), Mana=("Mana",), Range=("Range",), Rad=("Radius",), Vit=("Speed",), Del=("Delay",), Dmg=("Damage", "DamagePerLevel"), AD=("ADRatio",), AP=("APRatio",), BAD=("BADRatio",), PVM=("PVMoi",), PVC=("PVCible",), PerceN=("Perce",), Count=("Count",),
            Angle=("Angle",), Splash=("Splash",), Stun=("Stun",), Root=("Root",), Slow=("SlowPct", "SlowDur"), Pousse=("Pousse",), Exec=("Execute",), Heal=("Heal", "HealPerLevel"), Shield=("Shield", "ShieldPerLevel"), MS=("BuffMS",), AS=("BuffAS",), Dur=("BuffDur",), Charges=("Charges",), Canal=("Canal",))
SEULS = dict(Phys="bMagic = false", Perce="bPierce = true", Pull="bPull = true", Stealth="bStealth = true", SurCoup="bSurCoup = true", Bascule="bBascule = true", Passif="bPassif = true")
CCS = ("Air", "Silence", "Aveugle", "Desarme", "Charme", "Peur", "Provoque", "Endormi", "Supprime", "Cloue")


def f(v):
    v = float(v)
    return ("%d" % v) if v == int(v) else ("%g" % v) + "f"


def t(s):
    return 'TEXT("%s")' % s.replace("\\", "\\\\").replace('"', '\\"')


def coul(c):
    return "C(%s)" % ", ".join("%.3ff" % v for v in c)


def capacite(nom, desc, genre, par, accent):
    L = ["A = FMobaAbility()", "A.Name = %s" % t(nom), "A.Desc = %s" % t(desc), "A.Type = EMobaCast::%s" % genre]
    c = accent
    for bout in par.split(","):
        m = bout.split()
        if not m:
            continue
        if m[0] == "Color":
            c = tuple(float(x) for x in m[1:4])
        elif m[0] in SEULS:
            L.append("A." + SEULS[m[0]])
        elif m[0] in CCS:
            L.append("A.CC[ECC::%s] = %s" % (m[0], f(m[1])))
        else:
            for champ, v in zip(MOTS[m[0]], m[1:]):
                L.append("A.%s = %s" % (champ, f(v)))
            assert len(m) - 1 <= len(MOTS[m[0]]), bout
    L.append("A.Color = %s" % coul(c))
    return "\t\t" + "; ".join(L) + "; H.Abilities.Add(A);"


def main():
    out = ["// Ecrit par Scripts/champions.py : ne pas modifier a la main.", "#ifdef CHAMPIONS_TABLE", "\tFMobaAbility A;"]
    noms = {0: "Kaldor", 1: "Sylve", 2: "Ignara", 3: "Gorn", 4: "Vesper", 5: "Elwen"}
    for d in CHAMPIONS:
        noms[d["id"]] = d["nom"]
    for k, d in enumerate(CHAMPIONS):
        assert d["id"] == k + 6
        b, p = CLASSES[d["classe"]]
        b, p = list(b), list(p)
        for cle, v in d.get("plus", {}).items():
            b[dict(HP=0, HPRegen=1, Mana=2, ManaRegen=3, AD=4, Armor=5, MR=6, AS=7, MS=8)[cle]] += v
        if "reserve" in d:                                              # pas de mana : une reserve fixe, ou rien
            b[2], b[3], p[2], p[3] = d["reserve"], d.get("regen", 0), 0, 0
        out.append("\t{ // %d - %s" % (d["id"], d["nom"].upper()))
        out.append("\t\tFMobaHeroDef H; H.Name = %s; H.Title = %s; H.Role = %s; H.bFemale = %s; H.bRanged = %s; H.Origin = %s;" % (t(d["nom"]), t(d["titre"]), t(d["role"]), "true" if d["f"] else "false", "true" if d["d"] else "false", t(d["lieu"])))
        out.append("\t\tH.Lore = %s; H.Story = %s;" % (t(d["conseil"]), t(d["histoire"])))
        out.append("\t\tH.ColorA = %s; H.ColorB = %s; H.Accent = %s; H.Scale = %.2ff; H.AttackAnim = %s;" % (coul(d["corps"][0]), coul(d["corps"][1]), coul(d["accent"]), d["taille"], t(d["anim"])))
        out.append("\t\tH.Base = Base(%s, %d); H.PerLevel = Growth(%s);" % (", ".join(f(v) for v in b), d["portee"], ", ".join(f(v) for v in p)))
        for s in d["sorts"]:
            out.append(capacite(*s, d["accent"]))
        assert len(set(d["objets"])) == 6
        out.append("\t\tH.PassifNom = %s; H.Passif = %s;" % (t(d["passif"][0]), t(d["passif"][1])))
        out.append("\t\tH.Build = { %s }; H.Debut = %d; Out.Add(H);" % (", ".join(map(str, d["objets"])), d["debut"]))
        out.append("\t}")
    for i, (a, b) in PASSIFS.items():
        out.append("\tOut[%d].PassifNom = %s; Out[%d].Passif = %s;" % (i, t(a), i, t(b)))
    nu = {"".join(x for x in unicodedata.normalize("NFD", v) if not unicodedata.combining(x)): v for v in noms.values()}
    accents = re.compile(r"\b(%s)\b" % "|".join(k for k, v in nu.items() if k != v))      # les ateliers ecrivent parfois les noms sans accent
    for i in range(TOUS):
        recit, liens = RECITS.get(i, ("", []))
        recit, liens = accents.sub(lambda m: nu[m[0]], recit), [(nu.get(q, q), accents.sub(lambda m: nu[m[0]], w)) for q, w in liens]
        recit = "|".join(re.sub(r"\s+", " ", x).strip() for x in recit.strip().split("\n\n") if x.strip())
        if recit:                                                        # une chaine trop longue ne passe pas dans le compilateur : on la coupe
            out.append("\tOut[%d].Recit = %s;" % (i, "\n\t\t".join([t(recit[k:k + 900]) for k in range(0, len(recit), 900)])))
        for qui, quoi in liens:
            assert qui in noms.values(), qui
            out.append("\tOut[%d].Liens.Add(%s);" % (i, t("%s : %s" % (qui, quoi))))
    out.append("#endif")
    p = os.path.join(ICI, "..", "Source", "MobaArena", "MobaChampionsTable.inl")
    open(p, "w", encoding="utf-8", newline="\n").write("\n".join(out) + "\n")
    print("ok : %d champions, %d histoires" % (6 + len(CHAMPIONS), sum(1 for i in range(TOUS) if RECITS.get(i, ("",))[0])))


if __name__ == "__main__":
    main()
