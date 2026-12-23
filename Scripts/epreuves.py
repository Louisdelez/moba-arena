"""Les deux epreuves : la Lice (manches a deux) et la Nuee (survivre aux vagues).

    python -B Scripts\\epreuves.py

Ecrit Content/Moba/Donnees/lice.json, Content/Moba/Donnees/nuee.json, et la liste des images a peindre dans Art/EPREUVES_ICONES.md.
Tout se change ici : noms, textes, chiffres. Les regles s'ecrivent comme celles des mods (voir Mods/GUIDE.html).
"""
import json
import os

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ----------------------------------------------------------------------------------------------------------------------
#  Raccourcis pour ecrire une regle
# ----------------------------------------------------------------------------------------------------------------------
def R(quand, *faire, **k):
    return dict(quand=quand, faire=list(faire), **k)


def A(action, **k):
    return dict(action=action, **k)


DONS = []


def D(palier, cle, nom, pour, texte, image, stats=None, regles=(), **k):
    """palier : 0 Lin, 1 Soie, 2 Astre, 3 Relique. pour : tous, physique, magie, melee, distance, defense, soutien.
    k : force, force_niveau, niveau (stats par niveau), cumul (quand, stats, max), et les effets codes du jeu."""
    assert all(d["cle"] != cle for d in DONS), cle
    DONS.append(dict(cle=cle, nom=nom, palier=palier, pour=pour, texte=texte, image=image, **({"stats": stats} if stats else {}), **({"regles": list(regles)} if regles else {}), **k))


# ======================================================================================================================
#  LIN : de petits avantages nets
# ======================================================================================================================
D(0, "aiguille_vive", "Aiguille vive", "physique", "+20 % de vitesse d’attaque. Chaque troisième attaque pique : 12 à 80 dégâts magiques de plus.", "une fine aiguille d'acier lancée, un fil cuivré derrière elle",
  {"cadence": 0.20}, [R("touche", A("degats", valeur=12, par_niveau=4, magie=True), un_sur=3)])
D(0, "fil_de_vie", "Fil de vie", "tous", "+220 PV. Abattre un champion rend 15 % de vos PV.", "un fil rouge enroulé autour d'un cœur de laine sombre",
  {"pv": 220}, [R("elimination", A("soin", mes_pv=0.15))])
D(0, "semelles", "Semelles de liège", "tous", "+7 % de vitesse de déplacement. Les ralentissements perdent un tiers de leur force.", "une botte usée à semelle claire qui rebondit",
  {"vitesse_part": 0.07, "contre_ralentissement": 0.33})
D(0, "poche_cousue", "Poche cousue", "tous", "Vous trouvez 1 000 or dans une doublure.", "une doublure de manteau décousue d'où tombent des pièces", or_=1000)
D(0, "ourlet_de_fer", "Ourlet de fer", "defense", "+18 armure et résistance magique. Un coup reçu tend un bouclier de 40 à 200, au plus toutes les 10 s.", "un bord de cape serti d'écailles de fer",
  {"armure": 18, "resistance": 18}, [R("recu", A("bouclier", valeur=40, par_niveau=9.4, duree=4), recharge=10)])
D(0, "epingles", "Pelote d’épingles", "magie", "Vos sorts plantent des épingles : 24 à 110 dégâts magiques en 3 s.", "une pelote sombre hérissée d'épingles chauffées à blanc",
  None, [R("sort_touche", A("brulure", valeur=24, par_niveau=5, duree=3, magie=True), recharge=1)], force=10)
D(0, "coup_de_de", "Coup de dé", "tous", "Quatre relances de plus, et 400 or.", "deux dés d'os taillés qui roulent dans la poussière", or_=400, relances=4)
D(0, "point_de_fuite", "Point de fuite", "tous", "+10 hâte. Lancer un sort donne 18 % de vitesse pendant 1,5 s.", "une silhouette floue qui s'échappe par une couture ouverte",
  {"hate": 10}, [R("sort", A("vitesse", valeur=0.18, duree=1.5))])
D(0, "longue_portee", "Bras long", "tous", "+60 portée d’attaque et 8 % de vitesse d’attaque.", "un gant articulé dont la main s'étire au bout d'un fil",
  {"portee": 60, "cadence": 0.08})
D(0, "fil_rouge", "Fil rouge", "tous", "Tous vos dégâts vous soignent de 7 %.", "un fil rouge qui coule d'une blessure vers une main", {"soin_sur_degats": 0.07})
D(0, "gros_sel", "Gros sel", "physique", "Frapper une cible sous 40 % de ses PV fait 20 à 105 dégâts de plus.", "une poignée de sel gris jetée sur une plaie",
  None, [R("touche", A("si", vers="cible", test="pv_sous", valeur=0.40, faire=[A("degats", valeur=20, par_niveau=5, magie=False)]))], force=8)
D(0, "bon_voisin", "Bon voisin", "soutien", "Toutes les 6 s, vous et votre équipier proche êtes soignés de 18 à 95. +12 % de force des soins.", "deux mains de laine qui se passent une lanterne",
  {"force_des_soins": 0.12}, [R("chaque", A("soin", vers="allies", rayon=750, valeur=18, par_niveau=4.5), secondes=6)])
D(0, "ricochet", "Fil ricoché", "distance", "Une attaque sur quatre rebondit vers deux ennemis proches : 45 % de l’attaque.", "un trait qui rebondit entre trois clous",
  {"cadence": 0.10}, [R("touche", A("projectile", vers="ennemis", suit=True, nombre=2, rayon=600, vitesse=1500, attaque=0.45, magie=False), un_sur=4)])
D(0, "epines", "Épines de laiton", "defense", "+200 PV. Qui vous blesse reçoit 10 à 60 dégâts magiques, une fois par seconde.", "un col de laiton couvert d'épines, une goutte au bout",
  {"pv": 200}, [R("recu", A("degats", valeur=10, par_niveau=3, magie=True), recharge=1)])
D(0, "sursaut", "Réveil en sursaut", "tous", "Au début de chaque combat : 25 % de vitesse et 35 % de vitesse d’attaque pendant 7 s.", "une cloche de laiton secouée, des ondes d'air", debut=[A("vitesse", valeur=0.25, duree=7), A("cadence", valeur=0.35, duree=7)])
D(0, "gourmand", "Appétit", "defense", "+100 PV, puis 35 PV de plus par champion abattu, sans fin.", "une mâchoire de fer qui croque une bobine", {"pv": 100}, cumul=dict(quand="elimination", stats={"pv": 35}, max=99))
D(0, "mauvaise_foi", "Mauvaise foi", "tous", "Chaque manche perdue vous donne 9 de force et 90 PV, pour toujours. Elle compte aussi celles d’avant.", "un gant qui cache une carte dans sa manche", cumul=dict(quand="defaite", force=9, stats={"pv": 90}, max=12, avant=True))
D(0, "herboriste", "Herboriste", "tous", "Les fleurs de rosée vous rendent deux fois plus, et leur effet touche aussi votre équipier. +120 PV.", "une fleur bleue lumineuse dans un mortier", {"pv": 120}, fleurs=2.0)
D(0, "poussiere", "Main de poussière", "tous", "Au début du combat et à chaque champion abattu, deux rampants se lèvent pour vous pendant 14 s.", "une main de poussière qui sort du sol", None,
  [R("elimination", A("creature", nom="rampant", nombre=2, duree=14))], debut=[A("creature", nom="rampant", nombre=2, duree=14)])
D(0, "encre", "Encre noire", "tous", "Vos sorts tachent la cible : 12 armure et résistance magique en moins pendant 4 s, trois fois au plus.", "une goutte d'encre qui ronge une plaque d'armure",
  None, [R("sort_touche", A("stats", vers="cible", stats={"armure": -12, "resistance": -12}, duree=4, jusqu_a=3), recharge=0.5)], force=8)
D(0, "sablier", "Sablier fêlé", "tous", "Vos sorts d’invocateur reviennent 40 % plus vite. +8 hâte.", "un sablier fendu dont le sable remonte", {"hate": 8}, invocateurs=0.6)
D(0, "aiguisage", "Pierre à aiguiser", "physique", "+15 attaque et 8 létalité.", "une lame posée sur une meule mouillée, une étincelle", {"attaque": 15, "letalite": 8})
D(0, "chandelle", "Chandelle froide", "magie", "+30 puissance et 8 pénétration magique.", "une chandelle à flamme bleue dans une main gantée", {"puissance": 30, "perce_magie": 8})
D(0, "bouton", "Bouton de secours", "tous", "Sous 30 % de vos PV, un bouclier de 80 à 420 se tend. Une fois toutes les 40 s.", "un bouton de nacre géant retenu par un seul fil",
  None, [R("recu", A("si", vers="soi", test="pv_sous", valeur=0.30, faire=[A("bouclier", valeur=80, par_niveau=20, duree=5)]), recharge=0)], secours=40, niveau={"pv": 6})

# ======================================================================================================================
#  SOIE : de quoi changer sa facon de jouer
# ======================================================================================================================
D(1, "double_couture", "Double couture", "tous", "Lancer un sort a 30 % de chance de rendre 4 s à sa recharge. +15 hâte.", "deux aiguilles croisées qui cousent le même point", {"hate": 15},
  [R("sort", A("recharge", valeur=4, numero=k), numero=k, chance=0.30) for k in range(3)])
D(1, "coeur_de_geant", "Cœur de géant", "defense", "+420 PV et 6 PV par seconde. Vous grandissez de 15 %.", "un gros cœur de pierre moussue qui bat", {"pv": 420, "pv_regen": 6}, taille=1.15)
D(1, "deux_ombres", "L’ombre d’à côté", "tous", "Toutes les 14 s en combat, un double de vous-même se bat pendant 7 s.", "un personnage encapuchonné et son double d'ombre dos à dos", None,
  [R("chaque", A("si", vers="soi", test="en_combat", faire=[A("creature", nom="figurant", nombre=1, duree=7)]), secondes=14)], force=8)
D(1, "tisserande", "Toile tendue", "magie", "Vos sorts laissent une toile sous la cible : elle ralentit de 30 % et fait 14 à 60 dégâts toutes les demi-secondes, 3 s.", "une toile luisante tendue au ras du sol", None,
  [R("sort_touche", A("zone", vers="cible", rayon=190, duree=3, periode=0.5, faire=[A("degats", valeur=14, par_niveau=2.7, magie=True, ralentit=0.30, ralentit_duree=0.8)]), recharge=5)], force=14)
D(1, "eventreur", "Découd-vite", "physique", "Vos attaques font en plus 3,5 % des PV actuels de la cible.", "un découd-vite courbe qui ouvre une cuirasse", {"cadence": 0.12}, pv_actuels=0.035)
D(1, "dernier_mot", "Dernier mot", "tous", "Quand vous tombez, vous explosez : 90 à 500 dégâts bruts autour de vous.", "un crâne de tissu d'où sort une lumière qui déborde", {"pv": 150},
  [R("mort", A("effet", texte="onde", rayon=420, vers="soi"), A("degats", vers="ennemis", autour_de_moi=True, rayon=420, valeur=90, par_niveau=24, brut=True))])
D(1, "main_verte", "Pas de velours", "melee", "Abattre un champion vous rend invisible 2 s et rend 4 s à tous vos sorts.", "un pied qui se pose sans bruit sur une étoffe violette", {"attaque": 12, "vitesse_part": 0.04},
  [R("elimination", A("invisible", duree=2), A("recharge", valeur=4))])
D(1, "forteresse", "Drap de pierre", "defense", "Vous subissez 12 % de dégâts en moins. +20 armure et résistance magique.", "un drap plié qui se change en pierre taillée", {"armure": 20, "resistance": 20}, garde=0.12)
D(1, "canon_de_soie", "Trait de soie", "distance", "+100 portée d’attaque. Toucher de loin fait jusqu’à 15 % de dégâts en plus.", "une longue arbalète tendue d'un fil de soie doré", {"portee": 100}, loin=0.15)
D(1, "marteau", "Main lourde", "melee", "Toutes les 8 s, votre attaque étourdit 0,8 s et fait 6 % des PV de la cible.", "un gantelet énorme qui s'abat, le sol se fend", {"pv": 180},
  [R("touche", A("degats", vers="cible", ses_pv=0.06, magie=False, etourdit=0.8), A("effet", texte="onde", vers="cible", rayon=180), recharge=8)])
D(1, "sang_chaud", "Sang chaud", "physique", "+15 % de vol de vie. Le soin de trop devient un bouclier.", "une goutte de sang dorée qui tombe dans une coupe", {"vol_de_vie": 0.15}, trop_plein=0.20)
D(1, "volee", "Volée de plumes", "tous", "Toutes les 7 s, cinq plumes partent vers les ennemis proches : 25 à 130 dégâts chacune.", "cinq plumes d'acier en éventail", None,
  [R("chaque", A("projectile", vers="ennemis", suit=True, nombre=5, rayon=750, vitesse=1700, valeur=25, par_niveau=6, magie=True), secondes=7)], force=8)
D(1, "sceau", "Triple nœud", "magie", "Trois sorts sur la même cible la clouent 1,2 s et font 60 à 300 dégâts magiques.", "trois nœuds lumineux serrés autour d'un poignet", None,
  [R("sort_touche", A("marque", vers="cible", jusqu_a=3, duree=6, faire=[A("degats", vers="cible", valeur=60, par_niveau=14, magie=True, immobilise=1.2), A("effet", texte="eclat", vers="cible")]))], force=14)
D(1, "ame_soeur", "Âme sœur", "soutien", "Votre équipier et vous partagez les soins : 30 % de ce que l’un reçoit va aussi à l’autre. +20 % de force des soins.", "deux âmes de fumée liées par un ruban", {"force_des_soins": 0.20, "hate": 10}, partage=0.30)
D(1, "releveur", "Fil d’Ariane", "tous", "Vous relevez votre équipier deux fois plus vite, et il revient avec 75 % de ses PV. +200 PV.", "une main tendue au bout d'un long fil d'or", {"pv": 200}, releve=2.0)
D(1, "bourreau", "Coupe franche", "tous", "Vos coups achèvent un champion qui passe sous 6 % de ses PV.", "de grands ciseaux noirs qui se referment sur un fil", None, force=10, acheve=0.06)
D(1, "marchand", "Ami des marchands", "tous", "500 or tout de suite, et chaque don d’or grossit de 30 %.", "une balance d'épicier qui penche, une pièce en plus", or_=500, dons_or=0.30)
D(1, "marteleur", "Cloche fêlée", "tous", "Chaque sort que vous lancez sonne : 20 à 110 dégâts et 25 % de ralentissement autour de vous.", "une cloche fêlée qui vibre, une onde de poussière", {"pv": 150},
  [R("sort", A("effet", texte="onde", vers="soi", rayon=380), A("degats", vers="ennemis", autour_de_moi=True, rayon=380, valeur=20, par_niveau=5.3, magie=True, ralentit=0.25, ralentit_duree=1), recharge=1.5)])
D(1, "chance", "Trèfle cousu", "physique", "+20 % de chance de critique et 20 % de dégâts critiques.", "un trèfle brodé sur un plastron", {"critique": 0.20, "degats_critiques": 0.20})
D(1, "grand_froid", "Grand froid", "tous", "Vos attaques et vos sorts ralentissent de 15 % pendant 1,5 s. Un ennemi ralenti subit 8 % de dégâts en plus.", "un souffle de givre qui fige une main", None,
  [R("touche", A("etat", vers="cible", ralentit=0.15, ralentit_duree=1.5)), R("sort_touche", A("etat", vers="cible", ralentit=0.15, ralentit_duree=1.5))], ralentis=0.08, force=6)
D(1, "collection", "Collectionneur", "tous", "Vous recevez deux broderies de lin tirées au sort.", "un coffret à bobines ouvert, deux brillent", tirage=[0, 0])
D(1, "tour_de_garde", "Tour de garde", "soutien", "Une tourelle vous suit à chaque combat.", "une petite tourelle de bois et de laiton sur trois pattes", {"pv": 150}, debut=[A("creature", nom="tourelle", nombre=1, duree=120)])
D(1, "meche", "Mèche courte", "tous", "Votre première attaque de chaque combat fait 15 % des PV de la cible et la projette.", "une mèche allumée très courte, une grosse étincelle", {"vitesse_part": 0.05},
  [R("touche", A("degats", vers="cible", ses_pv=0.15, magie=False, projete=0.6), A("effet", texte="onde", vers="cible", rayon=240), recharge=500)])

# ======================================================================================================================
#  ASTRE : une partie entiere se joue autour
# ======================================================================================================================
D(2, "second_souffle", "Fil de rechange", "tous", "Une fois par combat, la mort vous oublie : vous vous relevez sur place avec 45 % de vos PV.", "une silhouette tombée, un fil d'étoile la relève par le dos", {"pv": 150}, souffle=0.45)
D(2, "colosse", "Mille peaux", "defense", "+35 % de PV. Vous grandissez de 30 %.", "un colosse vêtu de mille pièces de cuir", None, taille=1.30, pv_part=0.35)
D(2, "pluie_d_astres", "Pluie d’astres", "magie", "Chaque sort qui touche fait tomber une étoile : 60 à 320 dégâts magiques autour de la cible, au plus toutes les 1,5 s.", "une étoile qui tombe en laissant une traînée dorée", None,
  [R("sort_touche", A("attends", duree=0.45, faire=[A("effet", texte="colonne", vers="cible", rayon=230), A("degats", vers="ennemis", rayon=230, valeur=60, par_niveau=15.3, puissance=0.20, magie=True)]), recharge=1.5)], force=25)
D(2, "machine_a_coudre", "Machine infernale", "physique", "+60 % de vitesse d’attaque. Vos attaques font 12 à 60 dégâts magiques de plus.", "une machine à coudre de guerre qui crache des aiguilles", {"cadence": 0.60},
  [R("touche", A("degats", vers="cible", valeur=12, par_niveau=2.8, magie=True))])
D(2, "maitre_du_temps", "Hors du temps", "tous", "+60 hâte. Abattre un champion rend toutes vos recharges, ultime compris.", "un cadran d'horloge brisé dont les aiguilles flottent", {"hate": 60},
  [R("elimination", A("recharge", valeur=999), A("recharge", valeur=999, numero=3))])
D(2, "geant_de_verre", "Verre soufflé", "tous", "Vous faites 32 % de dégâts en plus et vous en subissez 18 % de plus.", "un guerrier de verre soufflé incandescent, une fêlure", None, degats=0.32, garde=-0.18)
D(2, "tornade", "Œil du cyclone", "melee", "Des lames tournent autour de vous : 22 à 110 dégâts toutes les demi-secondes à qui est tout près.", "un tourbillon de lames autour d'un œil calme", {"pv": 250},
  [R("chaque", A("degats", vers="ennemis", autour_de_moi=True, rayon=270, valeur=11, par_niveau=2.6, attaque=0.05, puissance=0.03, magie=True), secondes=0.5)], lames=1)
D(2, "marionnettiste", "Marionnettiste", "tous", "Trois revenants combattent avec vous dès le début de chaque combat.", "une main immense tient trois pantins par des fils", None, force=12, debut=[A("creature", nom="revenant", nombre=3, duree=120)])
D(2, "duo_parfait", "Un seul corps", "soutien", "Tant que votre équipier est à moins de 700, vous faites tous deux 14 % de dégâts en plus et en subissez 14 % de moins.", "deux guerriers dos à dos dans une même cape", None, ensemble=0.14)
D(2, "chasse", "Grande chasse", "tous", "Vous voyez toujours vos adversaires. Aller vers eux donne 25 % de vitesse, et votre premier coup après 4 s de calme fait 12 % de leurs PV.", "un œil de rapace dont la pupille est une étoile", None,
  [R("touche", A("degats", vers="cible", ses_pv=0.12, magie=True), A("effet", texte="eclat", vers="cible"), recharge=12)], traque=0.25, force=10)
D(2, "echo", "Écho", "magie", "Chaque sort que vous lancez renvoie une onde de votre couleur devant vous : 70 à 340 dégâts magiques.", "une voix devenue onde de lumière dans une gorge de pierre", None,
  [R("sort", A("projectile", vers="point", nombre=3, angle=40, vitesse=1500, portee=1000, rayon=60, valeur=35, par_niveau=8, puissance=0.18, magie=True, traverse=True), recharge=2)], force=20)
D(2, "ombre_portee", "Marche-mur", "tous", "Votre fuite devient un bond : vous sautez 550 plus loin, et vous êtes intouchable 0,5 s.", "un personnage qui traverse un mur en laissant une trouée de tissu", {"vitesse_part": 0.08}, bond=1)
D(2, "sangsue", "Festin", "tous", "Tous vos dégâts vous soignent de 18 %. +150 PV.", "une gueule de velours rouge qui boit une étoile", {"soin_sur_degats": 0.18, "pv": 150})
D(2, "tresor", "Trésor cousu d’or", "tous", "3 500 or tout de suite.", "un coffre éventré, un flot d'or cousu ensemble", or_=3500)
D(2, "archiviste", "Livre des coutures", "tous", "Vous recevez une broderie de soie et une de lin tirées au sort, et trois relances.", "un livre dont les pages sont des tissus brodés", tirage=[1, 0], relances=3)
D(2, "lame_sainte", "Aiguille du monde", "physique", "Vos attaques percent 35 % de l’armure et font 8 % des PV manquants de la cible en dégâts bruts.", "une aiguille géante plantée dans un astre", {"perce_armure": 0.35, "attaque": 15},
  [R("touche", A("degats", vers="cible", pv_manquants=0.08, brut=True))])
D(2, "bouclier_vivant", "Cloche de verre", "defense", "Toutes les 12 s, une cloche vous entoure : bouclier de 12 % de vos PV pendant 6 s. Quand elle se pose, elle repousse tout le monde.", "une cloche de verre épaisse posée sur une fleur", {"pv": 200},
  [R("chaque", A("bouclier", mes_pv=0.12, duree=6), A("effet", texte="onde", vers="soi", rayon=330), A("etat", vers="ennemis", autour_de_moi=True, rayon=330, pousse=260), secondes=12)])
D(2, "pyromane", "Feu follet", "tous", "Vos dégâts allument la cible : 5 % de ses PV en 4 s. Un ennemi allumé en allume un autre en tombant.", "un feu follet blanc et or qui saute d'une tête à l'autre", None,
  [R("sort_touche", A("brulure", vers="cible", ses_pv=0.05, duree=4, magie=True), recharge=1), R("touche", A("brulure", vers="cible", ses_pv=0.05, duree=4, magie=True), recharge=1), R("elimination", A("brulure", vers="ennemis", rayon=600, ses_pv=0.08, duree=4, magie=True))], force=12)
D(2, "transcendance", "Hors du corps", "magie", "+90 puissance, puis 12 de plus par manche jouée.", "un corps en lotus dont l'esprit de lumière se détache", {"puissance": 90}, cumul=dict(quand="manche", stats={"puissance": 12}, max=20))
D(2, "champion", "Droit du plus fort", "physique", "+45 attaque, puis 7 de plus par manche jouée.", "un poing levé couronné de rayons", {"attaque": 45}, cumul=dict(quand="manche", stats={"attaque": 7}, max=20))

# ======================================================================================================================
#  RELIQUES : une au choix a la troisieme manche, ou au coffre du marchand
# ======================================================================================================================
D(3, "r_epee", "Ciseaux de la Tisseuse", "physique", "+75 attaque, 20 % de vol de vie. Vos critiques font 25 % de dégâts de plus.", "de grands ciseaux de guerre noirs et or", {"attaque": 75, "vol_de_vie": 0.20, "degats_critiques": 0.25})
D(3, "r_arc", "Cent-Coups", "distance", "+55 attaque, 45 % de vitesse d’attaque. Une attaque sur trois part en éventail.", "un arc composite chargé de trois traits", {"attaque": 55, "cadence": 0.45},
  [R("touche", A("projectile", vers="ennemis", suit=True, nombre=3, rayon=650, vitesse=1700, attaque=0.50, magie=False), un_sur=3)])
D(3, "r_baton", "Bâton des Neuf Soleils", "magie", "+150 puissance, 20 hâte, 15 pénétration magique.", "un sceptre où tournent neuf petits soleils", {"puissance": 150, "hate": 20, "perce_magie": 15})
D(3, "r_plastron", "Peau du Colosse", "defense", "+900 PV, 40 armure, 40 résistance magique.", "un plastron taillé dans la peau d'un géant de pierre", {"pv": 900, "armure": 40, "resistance": 40})
D(3, "r_masque", "Masque du Vide", "magie", "+95 puissance, 40 % de pénétration magique. Vos sorts brûlent 3 % des PV en 3 s.", "un masque lisse sans yeux qui avale la lumière", {"puissance": 95, "perce_magie_part": 0.40},
  [R("sort_touche", A("brulure", vers="cible", ses_pv=0.03, duree=3, magie=True), recharge=1)])
D(3, "r_dague", "Dague d’Avant-Minuit", "melee", "+65 attaque, 25 létalité, 6 % de vitesse. Abattre un champion rend 25 % de vos PV.", "une dague noire au tranchant de lune", {"attaque": 65, "letalite": 25, "vitesse_part": 0.06},
  [R("elimination", A("soin", mes_pv=0.25))])
D(3, "r_calice", "Calice des Vœux", "soutien", "+80 puissance, 400 PV, 35 % de force des soins. Toutes les 9 s, un bouclier de 90 à 400 pour vous et votre équipier.", "un calice d'argent d'où monte une vapeur d'étoile", {"puissance": 80, "pv": 400, "force_des_soins": 0.35},
  [R("chaque", A("bouclier", vers="allies", rayon=800, valeur=90, par_niveau=18, duree=4), secondes=9)])
D(3, "r_hache", "Hache des Deux Rives", "melee", "+60 attaque, 500 PV. Vos attaques touchent aussi autour de la cible.", "une hache à deux fers reliés par un fil d'eau", {"attaque": 60, "pv": 500},
  [R("touche", A("degats", vers="ennemis", rayon=280, attaque=0.40, magie=False))])
D(3, "r_miroir", "Miroir de Poche", "tous", "+400 PV, 25 hâte. Le premier sort de chaque combat qui vous touche ne vous blesse pas.", "un petit miroir ovale qui renvoie un éclair", {"pv": 400, "hate": 25}, voile=1, force=20)
D(3, "r_bottes", "Bottes de Sept Lieues", "tous", "+22 % de vitesse, 350 PV, 30 % de ténacité. Vos ruées et vos sauts rendent 6 % de vos PV.", "des bottes de géant dont les lacets sont des routes", {"vitesse_part": 0.22, "pv": 350, "tenacite": 0.30}, force=20)
D(3, "r_lanterne", "Lanterne du Passeur", "tous", "+500 PV. Votre équipier revient seul 5 s après être tombé, une fois par combat.", "une lanterne verte au bout d'une gaffe", {"pv": 500}, passeur=5, force=22)
D(3, "r_couronne", "Couronne de Fils", "tous", "Tous vos dons de stats sont grandis de 25 % : objets, broderies et forge.", "une couronne de fils d'or tressés, une étoile au front", None, stats_part=0.25)

# ----------------------------------------------------------------------------------------------------------------------
#  LA FORGE : un eclat au choix parmi trois ; valeurs pour lin, soie, astre
# ----------------------------------------------------------------------------------------------------------------------
FORGE = [
    ("f_attaque", "Limaille", "attaque", [12, 20, 34], "physique", "une limaille d'acier qui dessine une lame"),
    ("f_puissance", "Poudre de lune", "puissance", [20, 34, 58], "magie", "une poignée de poudre bleue lumineuse"),
    ("f_pv", "Cuir bouilli", "pv", [160, 270, 460], "tous", "un morceau de cuir bouilli cousu double"),
    ("f_armure", "Maille", "armure", [14, 24, 40], "tous", "un carré de cotte de mailles"),
    ("f_resistance", "Doublure d’ombre", "resistance", [14, 24, 40], "tous", "une étoffe noire qui boit un éclair"),
    ("f_cadence", "Ressort", "cadence", [0.14, 0.24, 0.40], "physique", "un ressort d'acier bleui tendu"),
    ("f_hate", "Engrenage", "hate", [10, 17, 28], "tous", "un engrenage de laiton qui tourne"),
    ("f_vitesse", "Plume", "vitesse_part", [0.03, 0.05, 0.085], "tous", "une longue plume prise dans le vent"),
    ("f_critique", "Œil de verre", "critique", [0.10, 0.17, 0.28], "physique", "un œil de verre à la pupille fine"),
    ("f_soin", "Goutte de sève", "soin_sur_degats", [0.04, 0.065, 0.11], "tous", "une goutte de sève rouge et or"),
    ("f_perce", "Poinçon", "perce", [0.08, 0.13, 0.22], "tous", "un poinçon qui traverse une plaque"),
    ("f_tenacite", "Racine", "tenacite", [0.08, 0.14, 0.24], "defense", "une racine tordue autour d'un poing"),
]

# ----------------------------------------------------------------------------------------------------------------------
#  LES DECRETS : votes au deuxieme et au huitieme tour, ils valent pour tout le monde
# ----------------------------------------------------------------------------------------------------------------------
DECRETS = [
    ("d_feu", "La Lice brûle", "Le feu se referme deux fois plus tôt.", "un cercle de feu qui se resserre sur une arène vue du ciel", dict(feu=0.5)),
    ("d_fleurs", "Jardin sauvage", "Trois fois plus de fleurs et de cardons, et ils repoussent en 10 s.", "une arène envahie de fleurs lumineuses", dict(fleurs=3)),
    ("d_or", "Pluie d’or", "Chaque manche donne 500 or de plus à tout le monde.", "des pièces d'or qui tombent du ciel", dict(or_=500)),
    ("d_geants", "Bal des géants", "Tout le monde a 25 % de PV en plus et grandit de 20 %.", "deux géants qui dansent parmi des tours", dict(taille=1.2, pv_part=0.25)),
    ("d_vite", "Fièvre", "Les sorts se rechargent 40 % plus vite.", "une horloge dont les aiguilles brûlent", dict(hate=65)),
    ("d_lin", "Mercerie", "Chacun reçoit une broderie de lin tout de suite, puis une autre dans quatre manches.", "un étal de bobines et de rubans", dict(dons=1)),
    ("d_noir", "Nuit noire", "On ne voit que tout près de soi.", "deux paires d'yeux dans une nuit totale", dict(nuit=1)),
    ("d_lien", "Attachés", "Un fil relie les deux équipiers : proches, ils vont 15 % plus vite ; loin, ils ralentissent.", "deux poignets liés par une corde lumineuse", dict(lien=1)),
    ("d_sang", "Coups de foudre", "La foudre tombe toutes les 5 s près de chaque combattant.", "un éclair qui frappe un sol de pierre", dict(foudre=1)),
]

TERRAINS = [
    ("cloitre", "Le Cloître moussu"), ("givre", "La Cour de givre"), ("piliers", "Les Piliers d’Ocre"), ("lotus", "L’Étang aux lotus"),
    ("forge", "La Forge froide"), ("theatre", "Le Théâtre effiloché"), ("menhirs", "La Lande aux menhirs"), ("moisson", "Le Champ des serments"),
]

LICE = dict(
    degats=[15, 15, 15, 15, 20, 20, 20, 20, 30, 30, 30, 30, 35, 35, 35, 35, 100],
    niveaux=[3, 5, 7, 9, 11, 12, 13, 14, 15, 16, 17, 18],
    # manche -> or, broderie (0 non, 1 oui), relique, forge (palier + 1), relances
    dons=[dict(or_=600, broderie=1), dict(or_=900), dict(or_=500, relique=1), dict(or_=2300), dict(or_=500, broderie=1), dict(or_=2000), dict(or_=600, forge=2, relances=1), dict(or_=500, broderie=1), dict(or_=2000), dict(or_=600, forge=2, relances=1), dict(or_=500, broderie=1), dict(or_=2200), dict(or_=2200, forge=3)],
    prix_forge=750, prix_relique=4000, relances=3, marche=45, entree=4, feu=28,
)


# ======================================================================================================================
#  LA NUEE
# ======================================================================================================================
#  degats, recharge (s), nombre, taille (rayon), duree : une valeur par niveau, de 1 a 5
ARMES = [
    dict(cle="a_couteaux", nom="Couteaux de lancer", geste="tir", texte="Une volée de couteaux vers l’ennemi le plus proche.", evo="e_couteaux", passif="p_nombre", degats=[18, 26, 34, 42, 52], recharge=[1.0, 0.95, 0.90, 0.85, 0.80], nombre=[2, 2, 3, 3, 4], rayon=[34] * 5, vitesse=1600, portee=1100, image="trois couteaux de lancer en éventail"),
    dict(cle="a_meules", nom="Meules errantes", geste="orbite", texte="Des meules tournent autour de vous et broient ce qu’elles touchent.", evo="e_meules", passif="p_zone", degats=[22, 32, 42, 54, 68], recharge=[0.5] * 5, nombre=[2, 3, 3, 4, 5], rayon=[75, 80, 85, 92, 100], orbite=[300, 310, 320, 330, 340], image="deux meules de pierre reliées par une chaîne"),
    dict(cle="a_eclair", nom="Aiguille d’orage", geste="foudre", texte="La foudre tombe sur des ennemis au hasard.", evo="e_eclair", passif="p_hate", degats=[45, 62, 80, 100, 125], recharge=[2.2, 2.0, 1.8, 1.6, 1.4], nombre=[2, 3, 4, 5, 6], rayon=[130, 135, 140, 150, 160], portee=1400, image="une aiguille de cuivre dressée, un éclair dessus"),
    dict(cle="a_braises", nom="Semelles de braise", geste="trace", texte="Vos pas laissent un chemin de braises.", evo="e_braises", passif="p_vitesse", degats=[12, 17, 23, 30, 38], recharge=[0.45] * 5, nombre=[1] * 5, rayon=[95, 105, 115, 125, 140], duree=[2.4, 2.7, 3.0, 3.3, 3.8], image="une empreinte de botte en braises"),
    dict(cle="a_lune", nom="Croissants de lune", geste="retour", texte="Deux croissants partent, puis reviennent à travers la foule.", evo="e_lune", passif="p_critique", degats=[26, 36, 48, 60, 76], recharge=[1.9, 1.8, 1.7, 1.6, 1.45], nombre=[1, 2, 2, 3, 3], rayon=[70, 75, 80, 88, 96], vitesse=1150, portee=780, image="un croissant de lune affûté comme un boomerang"),
    dict(cle="a_ronces", nom="Ronces affamées", geste="zone", texte="Des ronces sortent du sol sous les ennemis et les retiennent.", evo="e_ronces", passif="p_duree", degats=[14, 19, 25, 32, 40], recharge=[4.2, 4.0, 3.8, 3.5, 3.2], nombre=[1, 1, 2, 2, 3], rayon=[190, 205, 220, 235, 255], duree=[3.0, 3.2, 3.5, 3.8, 4.2], ralentit=0.45, portee=900, image="des ronces noires aux épines rouges"),
    dict(cle="a_essaim", nom="Essaim de fil", geste="suiveurs", texte="Des papillons de fil cherchent leur proie.", evo="e_essaim", passif="p_nombre", degats=[20, 28, 37, 47, 60], recharge=[1.7, 1.6, 1.5, 1.35, 1.2], nombre=[2, 3, 4, 5, 6], rayon=[40] * 5, vitesse=850, portee=1300, image="des papillons pliés dans du fil doré"),
    dict(cle="a_onde", nom="Cloche de bronze", geste="onde", texte="Une onde part de vous et repousse tout.", evo="e_onde", passif="p_zone", degats=[32, 44, 58, 74, 95], recharge=[3.0, 2.85, 2.7, 2.5, 2.25], nombre=[1] * 5, rayon=[330, 360, 390, 425, 470], pousse=160, image="une cloche de bronze qui sonne, une onde visible"),
    dict(cle="a_lance", nom="Lances de givre", geste="traverse", texte="Des lances percent toute une rangée.", evo="e_lance", passif="p_attaque", degats=[34, 47, 62, 78, 98], recharge=[1.6, 1.5, 1.4, 1.3, 1.15], nombre=[1, 1, 2, 2, 3], rayon=[55, 58, 62, 66, 72], vitesse=1900, portee=1300, image="une lance de glace fine"),
    dict(cle="a_bombe", nom="Pots à feu", geste="bombe", texte="Des pots éclatent au milieu de la foule.", evo="e_bombe", passif="p_zone", degats=[48, 66, 86, 108, 138], recharge=[2.6, 2.45, 2.3, 2.1, 1.9], nombre=[1, 2, 2, 3, 3], rayon=[190, 200, 215, 230, 250], portee=850, image="un pot de terre dont la mèche brûle"),
    dict(cle="a_tourelle", nom="Automate de garde", geste="tourelle", texte="Un petit automate se pose et tire tout autour.", evo="e_tourelle", passif="p_duree", degats=[15, 21, 28, 36, 46], recharge=[9, 8.6, 8.2, 7.6, 7.0], nombre=[1, 1, 2, 2, 3], rayon=[34] * 5, duree=[6, 6.5, 7, 7.5, 8.5], cadence=0.40, portee=800, image="un automate de laiton sur trois pattes, canon levé"),
    dict(cle="a_faux", nom="Grande faux", geste="arc", texte="Une faux balaie devant vous.", evo="e_faux", passif="p_attaque", degats=[42, 58, 76, 96, 122], recharge=[1.5, 1.45, 1.35, 1.25, 1.1], nombre=[1] * 5, rayon=[330, 345, 360, 380, 405], angle=150, image="une grande faux à la lame usée"),
    dict(cle="a_encre", nom="Puits d’encre", geste="aspire", texte="Une flaque d’encre attire la foule, puis éclate.", evo="e_encre", passif="p_pv", degats=[55, 75, 98, 124, 158], recharge=[6.0, 5.7, 5.4, 5.0, 4.5], nombre=[1, 1, 1, 2, 2], rayon=[240, 255, 270, 290, 320], duree=[1.6] * 5, portee=750, image="un encrier renversé qui avale la lumière"),
    dict(cle="a_garde", nom="Voile d’épines", geste="aura", texte="Une aura blesse tout ce qui vous approche.", evo="e_garde", passif="p_armure", degats=[11, 15, 20, 26, 33], recharge=[0.5] * 5, nombre=[1] * 5, rayon=[230, 250, 270, 292, 320], image="un voile sombre brodé d'épines lumineuses"),
    dict(cle="a_rayon", nom="Prisme d’aube", geste="rayon", texte="Un rayon balaie la foule sans s’arrêter.", evo="e_rayon", passif="p_degats", degats=[16, 22, 29, 37, 47], recharge=[4.5, 4.3, 4.1, 3.8, 3.4], nombre=[1, 1, 1, 2, 2], rayon=[60, 65, 70, 76, 84], duree=[1.8, 1.9, 2.0, 2.2, 2.5], portee=900, image="un prisme de verre qui découpe un rai d'aube"),
    dict(cle="a_corbeaux", nom="Corbeaux", geste="ronde", texte="Des corbeaux fondent sur les plus blessés.", evo="e_corbeaux", passif="p_regen", degats=[30, 41, 54, 68, 86], recharge=[2.4, 2.25, 2.1, 1.95, 1.75], nombre=[2, 2, 3, 4, 5], rayon=[80, 84, 88, 94, 100], portee=1200, image="un corbeau en plongée, bec ouvert"),
]
EVOS = [
    dict(cle="e_couteaux", de="a_couteaux", nom="Mille lames", texte="Les couteaux partent sans arrêt et percent.", degats=60, recharge=0.16, nombre=2, perce=True, image="une tempête de couteaux dorés"),
    dict(cle="e_meules", de="a_meules", nom="Moulin du bout du monde", texte="Sept meules géantes, qui tournent sans fin.", degats=95, recharge=0.4, nombre=7, rayon=125, orbite=390, image="une roue de moulin géante faite de meules"),
    dict(cle="e_eclair", de="a_eclair", nom="Colère du ciel", texte="Chaque éclair saute sur trois ennemis.", degats=150, recharge=0.8, nombre=7, rayon=180, chaine=3, image="un arbre de foudre renversé"),
    dict(cle="e_braises", de="a_braises", nom="Route des volcans", texte="Vos pas s’ouvrent, et la lave éclate derrière vous.", degats=62, recharge=0.35, rayon=185, duree=5.5, eclate=True, image="une route de lave fendue"),
    dict(cle="e_lune", de="a_lune", nom="Marée de lunes", texte="Six croissants qui grandissent en revenant.", degats=100, recharge=1.2, nombre=6, rayon=125, portee=920, image="six croissants en ronde autour d'une lune pleine"),
    dict(cle="e_ronces", de="a_ronces", nom="Forêt carnivore", texte="Les ronces couvrent le champ, et rendent de la vie.", degats=58, recharge=2.4, nombre=5, rayon=290, duree=5, ralentit=0.6, vie=0.4, image="une gueule de ronces et de fleurs"),
    dict(cle="e_essaim", de="a_essaim", nom="Nuage de soie", texte="Une nuée de papillons qui éclatent en touchant.", degats=72, recharge=0.55, nombre=6, rayon=120, eclate=True, image="un nuage de papillons blancs lumineux"),
    dict(cle="e_onde", de="a_onde", nom="Bourdon des morts", texte="Trois ondes de suite ; elles étourdissent.", degats=120, recharge=1.9, nombre=3, rayon=560, etourdit=0.6, image="une cloche énorme fêlée d'où sort une lumière"),
    dict(cle="e_lance", de="a_lance", nom="Hiver debout", texte="Les lances gèlent ce qu’elles traversent, et se brisent en éclats.", degats=130, recharge=0.75, nombre=4, rayon=85, etourdit=0.5, eclate=True, image="une forêt de lances de glace"),
    dict(cle="e_bombe", de="a_bombe", nom="Comète domestique", texte="Des comètes tombent partout.", degats=190, recharge=1.0, nombre=4, rayon=300, image="une comète tenue par une chaîne"),
    dict(cle="e_tourelle", de="a_tourelle", nom="Régiment de laiton", texte="Quatre automates, qui tirent deux fois plus vite.", degats=58, recharge=5.5, nombre=4, duree=11, cadence=0.18, image="quatre automates en rang"),
    dict(cle="e_faux", de="a_faux", nom="Moissonneuse", texte="La faux fait un tour complet et rend de la vie.", degats=165, recharge=0.85, rayon=470, angle=360, vie=0.6, image="une faux qui trace un cercle rouge"),
    dict(cle="e_encre", de="a_encre", nom="Page blanche", texte="L’encre avale tout l’écran, puis efface.", degats=230, recharge=3.4, nombre=3, rayon=430, duree=1.8, image="un tourbillon d'encre qui efface une page"),
    dict(cle="e_garde", de="a_garde", nom="Couronne d’orage", texte="L’aura double et freine tout ce qui entre.", degats=56, recharge=0.4, rayon=470, ralentit=0.35, image="une couronne d'épines traversée d'éclairs"),
    dict(cle="e_rayon", de="a_rayon", nom="Aube totale", texte="Quatre rayons qui ne s’éteignent jamais.", degats=62, recharge=2.6, nombre=4, rayon=95, duree=2.6, portee=1100, image="un soleil levant derrière un prisme"),
    dict(cle="e_corbeaux", de="a_corbeaux", nom="Parlement noir", texte="Dix corbeaux, et chaque proie abattue en appelle un autre.", degats=115, recharge=1.3, nombre=10, rayon=120, image="une nuée de corbeaux formant un visage"),
]
#  Armes de depart, selon la facon de se battre du champion ; elles grandissent comme les autres, a sa couleur.
SIGNATURES = [
    dict(cle="s_combattant", nom="Taille large", geste="arc", texte="Une large taille devant vous, à votre couleur.", evo="v_combattant", passif="p_attaque", degats=[38, 52, 68, 86, 110], recharge=[1.1, 1.05, 1.0, 0.92, 0.82], nombre=[1] * 5, rayon=[290, 305, 320, 338, 360], angle=130, image="une taille d'épée en arc large"),
    dict(cle="s_tireur", nom="Tir de barrage", geste="tir", texte="Une rafale droit devant.", evo="v_tireur", passif="p_hate", degats=[20, 28, 36, 46, 58], recharge=[0.75, 0.72, 0.68, 0.62, 0.55], nombre=[1, 2, 2, 3, 3], rayon=[36] * 5, vitesse=1900, portee=1200, image="trois traits lumineux parallèles"),
    dict(cle="s_mage", nom="Trait d’école", geste="traverse", texte="Un trait de magie qui traverse la foule.", evo="v_mage", passif="p_degats", degats=[34, 47, 61, 78, 100], recharge=[1.25, 1.2, 1.12, 1.03, 0.92], nombre=[1, 1, 2, 2, 3], rayon=[58, 62, 66, 72, 80], vitesse=1500, portee=1150, image="un trait de magie dans une main ouverte"),
    dict(cle="s_assassin", nom="Éventail de lames", geste="eventail", texte="Des lames courtes partent en éventail.", evo="v_assassin", passif="p_critique", degats=[21, 29, 38, 48, 62], recharge=[1.0, 0.95, 0.9, 0.83, 0.74], nombre=[4, 5, 5, 6, 7], rayon=[32] * 5, vitesse=1700, portee=620, angle=70, image="cinq dagues en éventail"),
    dict(cle="s_tank", nom="Pas de charge", geste="onde", texte="Chaque pas lourd fait trembler le sol autour de vous.", evo="v_tank", passif="p_pv", degats=[30, 41, 54, 69, 88], recharge=[1.7, 1.62, 1.52, 1.4, 1.25], nombre=[1] * 5, rayon=[270, 290, 310, 335, 365], pousse=60, image="un pied d'acier qui fend le sol"),
    dict(cle="s_soutien", nom="Lucioles gardiennes", geste="suiveurs", texte="Des lucioles frappent, et rendent un peu de vie.", evo="v_soutien", passif="p_regen", degats=[17, 24, 32, 41, 52], recharge=[1.15, 1.1, 1.03, 0.95, 0.85], nombre=[2, 2, 3, 3, 4], rayon=[40] * 5, vitesse=1000, portee=1100, vie=0.25, image="des lucioles dans un bocal ouvert"),
]
SIGN_EVOS = [
    dict(cle="v_combattant", de="s_combattant", nom="Danse des lames", texte="La taille fait le tour, deux fois.", degats=140, recharge=0.62, nombre=2, rayon=430, angle=360, image="un tourbillon d'épées"),
    dict(cle="v_tireur", de="s_tireur", nom="Pluie de plomb", texte="Sept traits percent sans arrêt.", degats=62, recharge=0.28, nombre=5, perce=True, image="une pluie de traits lumineux"),
    dict(cle="v_mage", de="s_mage", nom="Œuvre complète", texte="Des traits énormes, dans tous les sens.", degats=135, recharge=0.7, nombre=6, rayon=120, rond=True, image="une étoile de six traits de magie"),
    dict(cle="v_assassin", de="s_assassin", nom="Minuit partout", texte="Les lames partent en cercle et reviennent.", degats=74, recharge=0.62, nombre=14, angle=360, perce=True, image="un cercle de dagues autour d'une ombre"),
    dict(cle="v_tank", de="s_tank", nom="Tremblement", texte="Le sol se soulève loin autour de vous, et la foule vacille.", degats=125, recharge=0.95, nombre=2, rayon=520, etourdit=0.4, image="un sol fendu en étoile sous un poing"),
    dict(cle="v_soutien", de="s_soutien", nom="Voie lactée", texte="Des étoiles sans nombre, qui soignent toute l’équipe.", degats=60, recharge=0.42, nombre=5, vie=0.5, equipe=True, image="un ruban d'étoiles autour d'une main"),
]
#  valeur gagnee a chaque niveau (5 niveaux)
PASSIFS = [
    ("p_attaque", "Pierre à aiguiser", "+10 % de dégâts d’arme.", "armes", 0.10, "une pierre à aiguiser usée"),
    ("p_degats", "Lentille", "+8 % de tous les dégâts.", "degats", 0.08, "une lentille de verre cerclée de laiton"),
    ("p_hate", "Métronome", "+10 % de vitesse d’arme et de sort.", "hate", 0.10, "un métronome de bois en marche"),
    ("p_zone", "Compas", "+11 % de taille des effets.", "zone", 0.11, "un compas ouvert qui trace un cercle"),
    ("p_duree", "Bobine", "+12 % de durée des effets.", "duree", 0.12, "une grosse bobine de fil doré"),
    ("p_nombre", "Éventail", "Des projectiles en plus : 1, 1, 2, 2, puis 3.", "nombre", 0.6, "un éventail déplié"),
    ("p_critique", "Œil de verre", "+8 % de chance de critique.", "critique", 0.08, "un œil de verre dans un écrin"),
    ("p_vitesse", "Lacets", "+9 % de vitesse de déplacement.", "vitesse", 0.09, "une paire de lacets qui flottent"),
    ("p_pv", "Doublure", "+140 PV.", "pv", 140, "une doublure de laine épaisse"),
    ("p_regen", "Tisane", "+3 PV par seconde.", "regen", 3, "une tasse fumante aux herbes"),
    ("p_armure", "Boucles de fer", "8 % de dégâts reçus en moins.", "armure", 0.08, "des boucles de ceinture en fer"),
    ("p_portee", "Aimant", "+35 % de portée de ramassage.", "aimant", 0.35, "un aimant en fer à cheval"),
    ("p_savoir", "Carnet", "+10 % d’expérience.", "savoir", 0.10, "un carnet corné plein de notes"),
]
#  Marches passes au cours de la partie : un avantage, un prix
PACTES = [
    ("k_verre", "Pacte de verre", "+45 % de dégâts, mais 30 % de PV en moins.", dict(degats=0.45, pv_part=-0.30), "un cœur de verre serré dans un gant"),
    ("k_enclume", "Pacte d’enclume", "+50 % de PV, mais 12 % de vitesse en moins.", dict(pv_part=0.50, vitesse=-0.12), "une enclume attachée à une cheville"),
    ("k_nuee", "Pacte de la foule", "Un tiers d’ennemis en plus, et 45 % d’expérience en plus.", dict(foule=0.33, savoir=0.45), "une foule d'yeux rouges et une étoile"),
    ("k_vite", "Pacte de hâte", "+35 % de vitesse d’arme, mais 25 % de dégâts reçus en plus.", dict(hate=0.35, armure=-0.25), "une montre dont le verre éclate"),
    ("k_geant", "Pacte du géant", "+45 % de taille des effets, mais 15 % de dégâts en moins.", dict(zone=0.45, degats=-0.15), "une main de géant au-dessus d'une ville"),
    ("k_or", "Pacte d’or", "Deux fois plus d’or, mais les soins rendent moitié moins.", dict(or_=1.0, soins=-0.5), "une main dorée qui ne se referme plus"),
    ("k_seul", "Pacte de solitude", "+30 % de critique, mais une arme de moins.", dict(critique=0.30, armes=-1), "une seule chaise dans une grande salle"),
    ("k_sang", "Pacte de sang", "Chaque ennemi abattu rend 1 PV, mais plus rien d’autre ne vous soigne.", dict(vampire=1, soins=-1.0), "une signature à l'encre rouge"),
]
#  Achetees avec l'or garde d'une partie a l'autre : cle, nom, texte, effet, valeur par rang, rangs, prix du premier rang
ATELIER = [
    ("u_degats", "Fil tranchant", "de tous les dégâts", "degats", 0.04, 10, 120, "un fil tendu qui coupe une pomme"),
    ("u_pv", "Double doublure", "PV", "pv", 60, 10, 100, "un manteau à deux épaisseurs"),
    ("u_armure", "Cotte légère", "de dégâts reçus en moins", "armure", 0.025, 8, 140, "une cotte de mailles fine"),
    ("u_regen", "Herbes sèches", "PV par seconde", "regen", 0.7, 8, 110, "un bouquet d'herbes suspendu"),
    ("u_vitesse", "Semelles cloutées", "de vitesse", "vitesse", 0.02, 8, 130, "une semelle cloutée"),
    ("u_hate", "Ressort neuf", "de vitesse d’arme", "hate", 0.03, 8, 180, "un ressort neuf bien huilé"),
    ("u_zone", "Grand compas", "de taille des effets", "zone", 0.03, 8, 160, "un très grand compas"),
    ("u_duree", "Grosse bobine", "de durée des effets", "duree", 0.04, 6, 120, "une bobine énorme"),
    ("u_critique", "Bon œil", "de chance de critique", "critique", 0.02, 8, 150, "un œil qui vise"),
    ("u_aimant", "Aimant fort", "de portée de ramassage", "aimant", 0.12, 6, 90, "un aimant qui attire des clous"),
    ("u_savoir", "Vieux carnet", "d’expérience", "savoir", 0.03, 8, 170, "un vieux carnet relié"),
    ("u_or", "Bourse percée", "d’or gagné", "or", 0.08, 8, 120, "une bourse d'où fuient des pièces"),
    ("u_nombre", "Main de plus", "projectile", "nombre", 1, 2, 900, "une main mécanique en plus"),
    ("u_vies", "Fil de secours", "retour après une chute, même seul", "vies", 1, 2, 700, "un fil noué autour d'un poignet"),
    ("u_relances", "Dé pipé", "relance de cartes", "relances", 1, 5, 110, "un dé dont toutes les faces brillent"),
]
FAVEURS = [
    ("b_fureur", "Fureur", "Dégâts doublés", "un poing en feu"), ("b_vent", "Vent arrière", "Vitesse et vitesse d’arme", "un souffle dans une cape"),
    ("b_pierre", "Peau de pierre", "Presque plus de dégâts reçus", "un avant-bras de pierre"), ("b_aimant", "Appel", "Toutes les perles viennent à vous", "des perles aspirées vers une main"),
]
TERRES = [
    dict(cle="moisson", nom="La Moisson noire", bio="prairie", machine="faucheuse", boss="ravaudeur", texte="Des champs brûlés de lune, des haies, et des épouvantails qui se sont levés.", betes=["decousu", "flecheur", "nocturin", "loup"], elites=["louvard", "gardeau"]),
    dict(cle="dunes", nom="Les Dunes décousues", bio="sables", machine="canon", boss="vouivre", texte="Du sable, des os de géants, et le ciel trop grand.", betes=["suintant", "rapace", "vasard", "flecheur"], elites=["golem", "vasard"]),
    dict(cle="lanternes", nom="Le Marais aux lanternes", bio="marais", machine="fontaine", boss="silure", texte="De l’eau noire, des lumières qui bougent, et rien qui dorme.", betes=["tisserelle", "suintant", "roncier", "nocturin"], elites=["crapaud", "gardeau"]),
    dict(cle="front", nom="Le Front des cendres", bio="cendres", machine="givre", boss="colosse", texte="Une guerre finie depuis longtemps. Personne ne l’a dit aux soldats.", betes=["decousu", "taupard", "loup", "flecheur"], elites=["golem", "belier"]),
]


def ecrit(nom, X):
    p = os.path.join(RACINE, "Content", "Moba", "Donnees", nom)
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        json.dump(X, f, ensure_ascii=False, indent=1)
    print(nom, os.path.getsize(p) // 1024, "ko")


def net(X):
    """or_ -> or ; les idees d'images ne partent pas dans le jeu."""
    if isinstance(X, dict):
        return {("or" if k == "or_" else k): net(v) for k, v in X.items() if k != "image"}
    return [net(v) for v in X] if isinstance(X, (list, tuple)) else X


def principal():
    lice = dict(LICE, dons=LICE["dons"], broderies=DONS, forge=[dict(cle=c, nom=n, stat=s, valeurs=v, pour=p) for c, n, s, v, p, _ in FORGE], decrets=[dict(cle=c, nom=n, texte=t, **k) for c, n, t, _, k in DECRETS], terrains=[dict(cle=c, nom=n) for c, n in TERRAINS])
    ecrit("lice.json", net(lice))
    P = lambda L, cles: [dict(zip(cles, x)) for x in L]
    nuee = dict(armes=ARMES + SIGNATURES, evolutions=EVOS + SIGN_EVOS, passifs=P(PASSIFS, ["cle", "nom", "texte", "effet", "valeur"]), pactes=[dict(cle=c, nom=n, texte=t, effets=k) for c, n, t, k, _ in PACTES],
                atelier=P(ATELIER, ["cle", "nom", "texte", "effet", "valeur", "rangs", "prix"]), faveurs=P(FAVEURS, ["cle", "nom", "texte"]), terres=TERRES)
    ecrit("nuee.json", net(nuee))
    for a in ARMES + SIGNATURES:
        assert any(e["cle"] == a["evo"] and e["de"] == a["cle"] for e in EVOS + SIGN_EVOS), a["cle"]
        assert any(p[0] == a["passif"] for p in PASSIFS), a["cle"]
    L = ["# Images des deux épreuves", "", "Écrit par `Scripts/epreuves.py`. Une image 256 x 256 par ligne : `Saved/Art/T_UI_E_<cle>.png`.", ""]
    def bloc(titre, X):
        L.append(f"\n## {titre} ({len(X)})")
        L.extend(f"- `{c}` : **{n}** — {i}" for c, n, i in X)
    noms = ["Broderies de lin (fil écru, lumière froide et douce, gris bleu)", "Broderies de soie (or et cuivre, lumière chaude)", "Broderies d’astre (blanc et violet, éclats d’étoile, très lumineux)", "Reliques (objets uniques, un seul sur fond de nuit, métal noble)"]
    for k in range(4):
        bloc(noms[k], [(d["cle"], d["nom"], d["image"]) for d in DONS if d["palier"] == k])
    bloc("Éclats de forge (petits objets de métal, simples)", [(c, n, i) for c, n, _, _, _, i in FORGE])
    bloc("Décrets (scènes, comme une vignette de carte)", [(c, n, i) for c, n, _, i, _ in DECRETS])
    bloc("Armes de la Nuée (l’arme en action, une seule couleur vive)", [(a["cle"], a["nom"], a["image"]) for a in ARMES + SIGNATURES])
    bloc("Armes évoluées (la même arme devenue immense, dorée et violette)", [(a["cle"], a["nom"], a["image"]) for a in EVOS + SIGN_EVOS])
    bloc("Passifs (petits objets d’établi, usés, posés sur du bois sombre)", [(p[0], p[1], p[5]) for p in PASSIFS])
    bloc("Pactes (rouge et noir, une main ou un symbole fort)", [(p[0], p[1], p[4]) for p in PACTES])
    bloc("Atelier (objets de couturière et d’artisan)", [(p[0], p[1], p[7]) for p in ATELIER])
    bloc("Faveurs (forces de la nature, très lisibles)", [(p[0], p[1], p[3]) for p in FAVEURS])
    with open(os.path.join(RACINE, "Art", "EPREUVES_ICONES.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    print(len(DONS), "broderies et reliques ;", sum(1 for x in L if x.startswith("- ")), "images")


if __name__ == "__main__":
    principal()
