# -*- coding: utf-8 -*-
"""Les Terres Decousues (mode survie) : tout ce qui se ramasse, se fabrique, se pose et s'abat.
Source unique : ecrit Source/MobaArena/MobaTerresTable.inl et Art/TERRES_ICONES.md.
Lancer : python Scripts/terres.py
"""
import os, re, sys
ICI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ---------------------------------------------------------------- Objets
# cle, nom, famille, pile, texte, reglages
# Familles : M matiere, O outil, A arme, T tete, C corps, B bottes, L talisman, N nourriture, P potion, G graine, S a poser, X special
PAL = [("pierre", "de pierre"), ("cuivre", "de cuivre"), ("fer", "de fer"), ("lune", "de lunargent"), ("etoile", "d'étoilite")]
OBJ = []
def o(cle, nom, fam, pile=99, texte="", **k): OBJ.append(dict(cle=cle, nom=nom, fam=fam, pile=pile, texte=texte, **k))

for c, n, t in [
    ("bois", "Bois", "Les arbres en donnent. La base de tout."),
    ("boisfer", "Bois-de-fer", "Coupé sur les plus vieux arbres, avec une hache de fer."),
    ("resine", "Résine", "Coule parfois d'un arbre abattu. Elle fait brûler les torches."),
    ("fibre", "Fibre", "Hautes herbes coupées."),
    ("pierre", "Pierre", "Se casse à la pioche dans tous les massifs."),
    ("silex", "Silex", "Éclat coupant, trouvé au sol ou en cassant la roche."),
    ("argile", "Argile", "Au bord de l'eau et dans les marais."),
    ("sable", "Sable", "Fondu au four, il devient du verre."),
    ("charbon", "Charbon", "Nourrit les fours."),
    ("m_cuivre", "Minerai de cuivre", "Affleure dans les massifs."),
    ("m_fer", "Minerai de fer", "Dès les premières grottes. Demande une pioche de cuivre."),
    ("m_lune", "Minerai de lunargent", "Dans les grottes profondes. Demande une pioche de fer."),
    ("m_etoile", "Fragment d'étoilite", "Tout au fond, ou dans les terres effilochées. Demande une pioche de lunargent."),
    ("gemme", "Gemme brute", "Elle luit encore un peu."),
    ("cuivre", "Lingot de cuivre", "Fondu au four."),
    ("fer", "Lingot de fer", "Fondu au four, avec le fil du Colosse dans l'âtre."),
    ("lune", "Lingot de lunargent", "Fondu au four, avec le fil de la Filandière dans l'âtre."),
    ("etoile", "Lingot d'étoilite", "Fondu au four, avec les fils de l'eau et du ciel dans l'âtre."),
    ("planche", "Planche", "Bois débité à l'établi."),
    ("bloc", "Pierre taillée", "Pierre équarrie à l'établi."),
    ("brique", "Brique", "Argile cuite."),
    ("verre", "Verre", "Sable fondu."),
    ("corde", "Corde", "Fibres tressées."),
    ("lin", "Lin", "Se cultive. Il devient du tissu."),
    ("tissu", "Tissu", "Laine ou lin, passé au métier."),
    ("peau", "Peau", "À tanner."),
    ("cuir", "Cuir", "Peau tannée."),
    ("laine", "Laine", "Se tond sur les lainiers, sans leur faire de mal."),
    ("plume", "Plume", "Les caquets en laissent partout."),
    ("os", "Os", "Reste des Décousus."),
    ("soie", "Soie", "Fil des tisserelles."),
    ("venin", "Venin", "Glande de tisserelle."),
    ("gelee", "Gelée", "Ce qui reste d'un suintant."),
    ("essence", "Essence", "Lumière tirée d'un feu follet."),
    ("ecaille", "Écaille de Vouivre", "Plus dure que le fer."),
    ("perle", "Perle du Silure", "Froide, même au soleil."),
    ("engrais", "Engrais", "Fait pousser une culture d'un cran."),
]: o(c, n, "M", 99, t)

for c, n, t in [
    ("fil_meule", "Fil du Colosse", "Premier fil. Dans l'âtre d'un four, il permet de fondre le fer."),
    ("fil_soie", "Fil de la Filandière", "Deuxième fil. Il permet de fondre le lunargent."),
    ("fil_eau", "Fil du Silure", "Troisième fil. Avec celui de la Vouivre, il permet de fondre l'étoilite."),
    ("fil_ciel", "Fil de la Vouivre", "Quatrième fil. Avec celui du Silure, il permet de fondre l'étoilite."),
    ("fil_aube", "Fil d'aube", "Le dernier. Il recoud le monde."),
]: o(c, n, "X", 9, t)

# Outils : v = force par coup, pal = palier
for i, (c, n) in enumerate(PAL):
    F = (18, 28, 42, 60, 85)[i]
    o("hache_" + c, "Hache " + n, "O", 1, "Coupe les arbres.", outil=1, pal=i + 1, v=F)
    o("pioche_" + c, "Pioche " + n, "O", 1, "Casse la roche et les minerais.", outil=2, pal=i + 1, v=F)
    o("houe_" + c, "Houe " + n, "O", 1, "Laboure la terre%s." % ("" if i < 2 else (", trois cases à la fois" if i < 4 else ", neuf cases à la fois")), outil=3, pal=i + 1, v=F)
o("ciseaux", "Ciseaux", "O", 1, "Tond la laine sans blesser la bête.", outil=4, pal=1)
o("seau", "Seau", "O", 1, "Pour traire, et pour arroser une culture.", outil=5, pal=1)
o("canne", "Canne à pêche", "O", 1, "Clic sur l'eau, puis de la patience.", outil=6, pal=1)

# Equipement : statistiques. force = puissance adaptee au champion (attaque, ou puissance magique x1.6)
ARM = [("cuir", "de cuir"), ("cuivre", "de cuivre"), ("fer", "de fer"), ("lune", "de lunargent"), ("etoile", "d'étoilite")]
for i, (c, n) in enumerate(PAL):
    o("arme_" + c, ("Tranchant " if i else "Tranchant ") + n, "A", 1, "Se fixe à l'arme de votre champion, quelle qu'elle soit.", pal=i + 1, force=(8, 18, 32, 50, 75)[i], va=(0, .05, .10, .15, .22)[i])
for i, (c, n) in enumerate(ARM):
    o("tete_" + c, "Casque " + n, "T", 1, "", pal=i + 1, pv=(40, 80, 140, 220, 330)[i], armure=(4, 8, 13, 19, 27)[i], rm=(3, 6, 10, 15, 22)[i])
    o("corps_" + c, "Plastron " + n, "C", 1, "", pal=i + 1, pv=(70, 140, 240, 370, 540)[i], armure=(8, 15, 24, 35, 48)[i], rm=(5, 10, 17, 25, 36)[i])
    o("bottes_" + c, "Bottes " + n, "B", 1, "", pal=i + 1, pv=(20, 40, 70, 110, 160)[i], armure=(3, 5, 8, 12, 17)[i], rm=(3, 5, 8, 12, 17)[i], ms=(20, 28, 36, 44, 54)[i])
o("arme_colosse", "Meule fendue", "A", 1, "Vos coups contre la roche et les bâtiments ennemis comptent double.", pal=3, force=36, pv=160)
o("arme_filandiere", "Croc de la Filandière", "A", 1, "Vos attaques empoisonnent : 30 dégâts en 3 secondes.", pal=4, force=48, va=.25)
o("arme_silure", "Harpon noyé", "A", 1, "Vos attaques ralentissent de 25 %.", pal=5, force=66, pv=220)
o("arme_vouivre", "Dent de Vouivre", "A", 1, "Vos attaques brûlent : 4 % de la vie de la cible en 3 secondes.", pal=5, force=82, va=.15)
for c, n, t, k in [
    ("tal_racine", "Talisman de racine", "Rend 1 % de la vie par seconde hors combat.", dict(pv=60)),
    ("tal_braise", "Talisman de braise", "Une chaleur qui pousse à frapper.", dict(force=20)),
    ("tal_plume", "Talisman de plume", "Le pas léger.", dict(ms=30)),
    ("tal_roc", "Talisman de roc", "Lourd comme il faut.", dict(armure=18, rm=18)),
    ("tal_ventre", "Talisman du ventre plein", "La faim vient deux fois moins vite.", dict(pv=80)),
    ("tal_mineur", "Talisman du mineur", "Outils 30 % plus rapides.", dict(armure=6)),
    ("tal_bourse", "Talisman de la bourse", "Deux fois plus d'or sur les monstres.", dict(ms=10)),
    ("tal_aube", "Talisman de l'aube", "Vous voyez plus loin la nuit et sous terre.", dict(pv=100, rm=10)),
]: o(c, n, "L", 1, t, pal=3, **k)
o("lanterne", "Lanterne de ceinture", "X", 1, "Dans le sac, elle éclaire autour de vous la nuit et sous terre.")
o("selle", "Selle", "X", 1, "Dans le sac, elle permet de monter la grande bête recousue (touche de rappel).")
o("carte", "Fil d'Ariane", "X", 9, "Ramène tout de suite à votre lit, avec le sac.")

# Nourriture : faim rendue, vie rendue en dix secondes, bienfait eventuel
for c, n, f, pv, t in [
    ("baies", "Baies", 10, 0, "Cueillies sur les buissons. On peut les replanter."),
    ("champignon", "Champignon", 8, 0, "Pousse à l'ombre."),
    ("carotte", "Carotte", 14, 0, "Se mange crue, se replante, et plaît aux fouissons."),
    ("courge", "Courge", 10, 0, "Meilleure en soupe."),
    ("ble", "Blé", 0, 0, "Pour le pain, et pour nourrir lainiers et cornebrousses."),
    ("lait", "Lait", 12, 40, "Efface les poisons."),
    ("oeuf", "Œuf", 6, 0, "Trouvé dans les nids."),
    ("viande", "Viande crue", 12, 0, "À cuire, si possible."),
    ("viande_cuite", "Viande grillée", 38, 80, "Tient au corps."),
    ("poisson", "Poisson", 10, 0, "Pêché à la canne."),
    ("poisson_cuit", "Poisson grillé", 32, 80, ""),
    ("pain", "Pain", 30, 40, "Trois gerbes de blé."),
    ("omelette", "Omelette aux champignons", 40, 120, "+8 % de vitesse pendant 5 minutes."),
    ("soupe", "Soupe de courge", 45, 160, "+15 % de vie maximale pendant 5 minutes."),
    ("ragout", "Ragoût", 60, 220, "+12 % de dégâts pendant 6 minutes."),
    ("tarte", "Tarte aux baies", 50, 120, "Récolte 25 % plus rapide pendant 6 minutes."),
    ("fromage", "Fromage", 26, 60, "Se garde longtemps."),
    ("festin", "Festin de l'aube", 100, 500, "+12 % de dégâts, de vie et de vitesse pendant 10 minutes."),
]: o(c, n, "N", 40, t, faim=f, soin=pv)

for c, n, t in [
    ("p_vie", "Potion de vie", "Rend 45 % de la vie en 4 secondes."),
    ("p_mana", "Potion d'esprit", "Rend 60 % de la ressource de votre champion."),
    ("p_vitesse", "Potion de vent", "+30 % de vitesse pendant 60 secondes."),
    ("p_nuit", "Potion de chat", "On y voit la nuit comme en plein jour, 5 minutes."),
    ("p_force", "Potion de colère", "+20 % de dégâts pendant 90 secondes."),
    ("p_garde", "Potion d'écorce", "25 % de dégâts en moins pendant 60 secondes."),
]: o(c, n, "P", 20, t)

for c, n, t in [
    ("g_ble", "Graines de blé", "Se plantent sur la terre labourée. Les caquets en raffolent."),
    ("g_courge", "Graines de courge", "Se plantent sur la terre labourée."),
    ("g_lin", "Graines de lin", "Se plantent sur la terre labourée."),
    ("pousse", "Pousse d'arbre", "Se replante partout où il y a de la terre."),
]: o(c, n, "G", 99, t)

# ---------------------------------------------------------------- A poser
# cle, nom, texte, taille en cases (x, y), pv, passage (0 bloque, 1 on passe dessus, 2 porte), vue bloquee, modele, type
POSE = []
def p(cle, nom, texte, tx, ty, pv, passe, vue, modele, genre="", pile=99, **k):
    o(cle, nom, "S", pile, texte); POSE.append(dict(cle=cle, tx=tx, ty=ty, pv=pv, passe=passe, vue=vue, modele=modele, genre=genre, **k))
p("mur_bois", "Mur de bois", "Se raccorde tout seul à ses voisins.", 1, 1, 400, 0, 1, "S_MurBois", "mur")
p("mur_pierre", "Mur de pierre", "Trois fois plus solide que le bois.", 1, 1, 1200, 0, 1, "S_MurPierre", "mur")
p("mur_fort", "Mur cousu d'étoile", "Pierre et étoilite. Presque rien ne passe.", 1, 1, 3200, 0, 1, "S_MurFort", "mur")
p("cloture", "Clôture", "Arrête les bêtes, pas la vue.", 1, 1, 160, 0, 0, "S_Cloture", "mur")
p("porte_bois", "Porte de bois", "S'ouvre devant vous et vos amis.", 1, 1, 350, 2, 1, "S_PorteBois", "porte")
p("porte_pierre", "Porte de pierre", "S'ouvre devant vous et vos amis.", 1, 1, 1000, 2, 1, "S_PortePierre", "porte")
p("portillon", "Portillon", "Les bêtes n'ouvrent pas les portillons.", 1, 1, 160, 2, 0, "S_Portillon", "porte")
p("sol_bois", "Plancher", "On y marche un peu plus vite.", 1, 1, 120, 1, 0, "S_SolBois", "sol")
p("sol_pierre", "Dallage", "On y marche un peu plus vite.", 1, 1, 300, 1, 0, "S_SolPierre", "sol")
p("chemin", "Chemin", "+15 % de vitesse en le suivant.", 1, 1, 100, 1, 0, "S_Chemin", "sol")
p("passerelle", "Passerelle", "Se pose sur l'eau.", 1, 1, 200, 1, 0, "S_Passerelle", "eau")
p("tapis", "Tapis", "Pour les pieds et pour les yeux.", 2, 2, 60, 1, 0, "S_Tapis", "sol")
p("feu", "Feu de camp", "Éclaire, réchauffe et grille la viande.", 1, 1, 120, 0, 0, "S_Feu", "poste", poste=1, lum=900)
p("etabli", "Établi", "Outils, bois débité, pierre taillée.", 2, 1, 300, 0, 0, "S_Etabli", "poste", poste=2)
p("four", "Four", "Fond le minerai. Il lui faut du charbon ou du bois.", 1, 1, 500, 0, 0, "S_Four", "poste", poste=3, lum=500)
p("enclume", "Enclume", "Armes, armures et outils de métal.", 1, 1, 700, 0, 0, "S_Enclume", "poste", poste=4)
p("marmite", "Marmite", "Les vrais repas.", 1, 1, 250, 0, 0, "S_Marmite", "poste", poste=5, lum=420)
p("alambic", "Alambic", "Potions et engrais.", 2, 1, 250, 0, 0, "S_Alambic", "poste", poste=6)
p("metier", "Métier à tisser", "Tissu, cuir et talismans.", 2, 1, 250, 0, 0, "S_Metier", "poste", poste=7)
p("coffre", "Coffre", "24 places.", 1, 1, 300, 0, 0, "S_Coffre", "coffre", cases=24)
p("grand_coffre", "Grand coffre", "48 places.", 2, 1, 600, 0, 0, "S_GrandCoffre", "coffre", cases=48)
p("lit", "Lit", "On y revient après la mort. La nuit passe si tout le monde dort.", 2, 1, 200, 0, 0, "S_Lit", "lit")
p("torche", "Torche", "Les monstres n'apparaissent pas dans la lumière.", 1, 1, 60, 0, 0, "S_Torche", "lumiere", lum=800)
p("lampadaire", "Lanterne sur pied", "Éclaire loin.", 1, 1, 200, 0, 0, "S_Lampadaire", "lumiere", lum=1200)
p("brasero", "Brasero", "Éclaire et tient la nuit à distance.", 1, 1, 300, 0, 0, "S_Brasero", "lumiere", lum=1000)
p("mangeoire", "Mangeoire", "Les bêtes y mangent et se reproduisent seules.", 2, 1, 160, 0, 0, "S_Mangeoire", "mangeoire", cases=6)
p("nid", "Nid de paille", "Les caquets y pondent.", 1, 1, 60, 0, 0, "S_Nid", "nid")
p("puits", "Puits", "La terre labourée reste humide autour de lui.", 2, 2, 600, 0, 0, "S_Puits", "puits")
p("epouvantail", "Épouvantail", "Aucun nuisible n'approche des cultures.", 1, 1, 120, 0, 0, "S_Epouvantail", "epouvantail")
p("pics", "Pics", "Blessent les monstres qui marchent dessus.", 1, 1, 260, 1, 0, "S_Pics", "piege")
p("tour_bois", "Tourelle de guet", "Tire sur ce qui menace votre base.", 2, 2, 900, 0, 0, "S_TourBois", "tour", deg=38, portee=750)
p("tour_pierre", "Tourelle de pierre", "Plus haute, plus dure, plus forte.", 2, 2, 2200, 0, 1, "S_TourPierre", "tour", deg=85, portee=850)
p("tour_etoile", "Tourelle d'étoile", "La même magie que celles des grandes arènes.", 2, 2, 4500, 0, 1, "S_TourEtoile", "tour", deg=180, portee=950)
p("foyer", "Cœur du foyer", "Aucun monstre ne naît à moins de 24 cases, et la boutique s'y ouvre. Un seul par personne.", 2, 2, 5000, 0, 0, "S_Foyer", "foyer", pile=1, lum=1100)
p("balise", "Balise de couture", "On voyage de l'une à l'autre.", 2, 2, 1500, 0, 0, "S_Balise", "balise", pile=9, lum=700)
p("autel_fils", "Autel des fils", "On y change de champion, et on y appelle ce qui dort.", 3, 3, 3000, 0, 0, "S_AutelFils", "autel", pile=1, lum=800)
p("table", "Table", "", 2, 1, 120, 0, 0, "S_Table", "decor")
p("chaise", "Tabouret", "", 1, 1, 60, 0, 0, "S_Chaise", "decor")
p("tonneau", "Tonneau", "12 places.", 1, 1, 160, 0, 0, "S_Tonneau", "coffre", cases=12)
p("etagere", "Étagère", "", 1, 1, 120, 0, 0, "S_Etagere", "decor")
p("statue", "Statue", "Personne ne sait plus de qui.", 1, 1, 800, 0, 0, "S_Statue", "decor")
p("pot", "Pot fleuri", "", 1, 1, 40, 0, 0, "S_Pot", "decor")
p("banniere", "Bannière", "Aux couleurs de votre foyer.", 1, 1, 100, 0, 0, "S_Banniere", "decor")

# ---------------------------------------------------------------- Recettes
# resultat, nombre, poste (0 main, 1 feu, 2 etabli, 3 four, 4 enclume, 5 marmite, 6 alambic, 7 metier), {ingredients}, secondes (0 : tout de suite)
R = []
def r(cle, n, poste, ing, t=0, fil=None): R.append(dict(cle=cle, n=n, poste=poste, ing=ing, t=t, fil=fil))
r("etabli", 1, 0, dict(bois=12)); r("corde", 1, 0, dict(fibre=3)); r("torche", 4, 0, dict(bois=1, resine=1)); r("feu", 1, 0, dict(bois=6, pierre=4))
r("hache_pierre", 1, 0, dict(bois=3, pierre=4)); r("pioche_pierre", 1, 0, dict(bois=3, pierre=5)); r("coffre", 1, 0, dict(bois=10)); r("g_ble", 2, 0, dict(ble=1)); r("chemin", 4, 0, dict(pierre=2))
r("planche", 2, 2, dict(bois=2)); r("bloc", 1, 2, dict(pierre=2)); r("houe_pierre", 1, 2, dict(bois=3, silex=2)); r("arme_pierre", 1, 2, dict(bois=2, silex=3, corde=1)); r("ciseaux", 1, 4, dict(cuivre=2)); r("seau", 1, 4, dict(cuivre=3)); r("canne", 1, 2, dict(bois=4, corde=2))
r("mur_bois", 2, 2, dict(planche=2)); r("mur_pierre", 2, 2, dict(bloc=3)); r("mur_fort", 2, 4, dict(bloc=4, etoile=1)); r("cloture", 3, 2, dict(bois=2)); r("porte_bois", 1, 2, dict(planche=4, corde=1)); r("porte_pierre", 1, 4, dict(bloc=5, fer=1)); r("portillon", 1, 2, dict(bois=3, corde=1))
r("sol_bois", 4, 2, dict(planche=2)); r("sol_pierre", 4, 2, dict(bloc=2)); r("passerelle", 2, 2, dict(planche=3, corde=1)); r("tapis", 1, 7, dict(tissu=2, laine=2))
r("four", 1, 2, dict(pierre=20, argile=6)); r("enclume", 1, 2, dict(cuivre=8, bloc=4)); r("marmite", 1, 4, dict(cuivre=5, bois=4)); r("alambic", 1, 4, dict(verre=6, cuivre=4, planche=4)); r("metier", 1, 2, dict(planche=8, corde=4))
r("grand_coffre", 1, 4, dict(planche=16, fer=3)); r("lit", 1, 2, dict(planche=6, laine=4)); r("lampadaire", 1, 4, dict(fer=2, verre=2, resine=2)); r("brasero", 1, 4, dict(fer=3, charbon=4))
r("mangeoire", 1, 2, dict(planche=6, bois=4)); r("nid", 1, 0, dict(fibre=8)); r("puits", 1, 2, dict(bloc=14, corde=3, bois=6)); r("epouvantail", 1, 2, dict(bois=4, fibre=8, tissu=1)); r("pics", 2, 2, dict(bois=6, silex=2))
r("tour_bois", 1, 2, dict(planche=16, corde=6, silex=8)); r("tour_pierre", 1, 4, dict(bloc=24, fer=6, gemme=1)); r("tour_etoile", 1, 4, dict(bloc=30, etoile=8, essence=10))
r("foyer", 1, 2, dict(bloc=10, planche=10, resine=6)); r("balise", 1, 4, dict(bloc=12, lune=2, soie=6, essence=4)); r("autel_fils", 1, 2, dict(bloc=20, os=12, essence=3))
r("table", 1, 2, dict(planche=5)); r("chaise", 1, 2, dict(planche=2)); r("tonneau", 1, 2, dict(planche=7)); r("etagere", 1, 2, dict(planche=6)); r("statue", 1, 2, dict(bloc=12)); r("pot", 1, 3, dict(argile=3, fibre=2), 6); r("banniere", 1, 7, dict(tissu=2, bois=2))
r("viande_cuite", 1, 1, dict(viande=1), 6); r("poisson_cuit", 1, 1, dict(poisson=1), 6); r("charbon", 1, 1, dict(bois=3), 8)
r("cuivre", 1, 3, dict(m_cuivre=2), 6); r("fer", 1, 3, dict(m_fer=2), 8, "fil_meule"); r("lune", 1, 3, dict(m_lune=2), 11, "fil_soie"); r("etoile", 1, 3, dict(m_etoile=2, gemme=1), 15, "fil_eau+fil_ciel"); r("brique", 2, 3, dict(argile=2), 5); r("verre", 1, 3, dict(sable=2), 5)
for i, (c, n) in enumerate(PAL[1:]):
    b = {"cuivre": "bois", "fer": "planche", "lune": "boisfer", "etoile": "boisfer"}[c]
    r("hache_" + c, 1, 4, {c: 3, b: 3}); r("pioche_" + c, 1, 4, {c: 4, b: 3}); r("houe_" + c, 1, 4, {c: 2, b: 3})
    r("arme_" + c, 1, 4, {c: 5, ("corde", "cuir", "gemme", "gemme")[i]: 2}); r("tete_" + c, 1, 4, {c: 5, "cuir": 1}); r("corps_" + c, 1, 4, {c: 8, "cuir": 2}); r("bottes_" + c, 1, 4, {c: 4, "cuir": 2})
r("cuir", 1, 2, dict(peau=2)); r("tete_cuir", 1, 2, dict(cuir=3, corde=1)); r("corps_cuir", 1, 2, dict(cuir=6, corde=2)); r("bottes_cuir", 1, 2, dict(cuir=3, corde=1))
r("arme_colosse", 1, 4, dict(fil_meule=1, fer=10, pierre=60)); r("arme_filandiere", 1, 4, dict(fil_soie=1, lune=8, venin=12)); r("arme_silure", 1, 4, dict(fil_eau=1, etoile=6, perle=3)); r("arme_vouivre", 1, 4, dict(fil_ciel=1, etoile=6, ecaille=6))
r("tissu", 1, 7, dict(laine=2)); r("tissu", 1, 7, dict(lin=3))
r("tal_racine", 1, 7, dict(corde=4, essence=2, gemme=1)); r("tal_braise", 1, 7, dict(corde=2, charbon=20, gemme=1)); r("tal_plume", 1, 7, dict(plume=16, corde=2, gemme=1)); r("tal_roc", 1, 7, dict(bloc=12, corde=2, gemme=1)); r("tal_ventre", 1, 7, dict(pain=6, tissu=2, gemme=1)); r("tal_mineur", 1, 7, dict(fer=4, corde=2, gemme=1)); r("tal_bourse", 1, 7, dict(cuir=5, cuivre=10, gemme=1)); r("tal_aube", 1, 7, dict(lune=4, essence=8, gemme=2))
r("lanterne", 1, 4, dict(cuivre=4, verre=2, resine=3)); r("selle", 1, 7, dict(cuir=8, corde=4, fer=2)); r("carte", 1, 7, dict(soie=4, essence=1))
r("pain", 1, 1, dict(ble=3), 8); r("omelette", 1, 5, dict(oeuf=2, champignon=2), 8); r("soupe", 1, 5, dict(courge=2, lait=1), 10); r("ragout", 1, 5, dict(viande=2, carotte=2, champignon=1), 12); r("tarte", 1, 5, dict(baies=6, ble=3, oeuf=1), 12); r("fromage", 1, 5, dict(lait=3), 10); r("festin", 1, 5, dict(ragout=1, tarte=1, fromage=1, pain=2), 20)
r("p_vie", 1, 6, dict(baies=6, gelee=1), 6); r("p_mana", 1, 6, dict(essence=1, champignon=2), 6); r("p_vitesse", 1, 6, dict(plume=4, gelee=1), 6); r("p_nuit", 1, 6, dict(carotte=4, essence=1), 6); r("p_force", 1, 6, dict(venin=1, gelee=2), 6); r("p_garde", 1, 6, dict(resine=4, os=3), 6); r("engrais", 3, 6, dict(os=1, fibre=4), 4)

# ---------------------------------------------------------------- Gisements, arbres et plantes
# cle, nom, outil (0 main, 1 hache, 2 pioche), palier, pv, butin [(objet, min, max, chance)], xp, repousse en secondes, bloque le passage
G = [
    ("arbre", "Arbre", 1, 0, 100, [("bois", 4, 6, 1), ("resine", 1, 1, .45), ("pousse", 1, 1, .35)], 6, 1500, 1),
    ("arbre_vieux", "Vieil arbre", 1, 3, 340, [("boisfer", 3, 5, 1), ("bois", 6, 9, 1), ("resine", 1, 3, .8)], 22, 2700, 1),
    ("souche", "Bois mort", 1, 0, 50, [("bois", 2, 3, 1), ("champignon", 1, 1, .25)], 3, 1200, 1),
    ("rocher", "Rocher", 2, 0, 120, [("pierre", 4, 7, 1), ("silex", 1, 2, .5)], 6, 1800, 1),
    ("cailloux", "Cailloux", 0, 0, 1, [("pierre", 1, 2, 1), ("silex", 1, 1, .35)], 1, 700, 0),
    ("branche", "Branche morte", 0, 0, 1, [("bois", 1, 2, 1)], 1, 700, 0),
    ("herbes", "Hautes herbes", 0, 0, 1, [("fibre", 2, 3, 1), ("g_ble", 1, 1, .22), ("g_lin", 1, 1, .10), ("g_courge", 1, 1, .07)], 1, 800, 0),
    ("buisson", "Buisson à baies", 0, 0, 1, [("baies", 2, 4, 1)], 2, 480, 1),
    ("champignons", "Champignons", 0, 0, 1, [("champignon", 1, 2, 1)], 1, 700, 0),
    ("carottes", "Carottes sauvages", 0, 0, 1, [("carotte", 1, 2, 1)], 1, 1200, 0),
    ("argile", "Banc d'argile", 2, 0, 70, [("argile", 3, 5, 1)], 4, 1200, 1),
    ("dune", "Tas de sable", 0, 0, 1, [("sable", 3, 5, 1)], 1, 900, 0),
    ("g_charbon", "Filon de charbon", 2, 1, 130, [("charbon", 2, 4, 1), ("pierre", 1, 2, 1)], 8, 2400, 1),
    ("g_cuivre", "Filon de cuivre", 2, 1, 150, [("m_cuivre", 2, 4, 1), ("pierre", 1, 2, 1)], 10, 2400, 1),
    ("g_fer", "Filon de fer", 2, 2, 220, [("m_fer", 2, 4, 1), ("pierre", 1, 2, 1)], 16, 3000, 1),
    ("g_lune", "Filon de lunargent", 2, 3, 320, [("m_lune", 2, 3, 1)], 26, 3600, 1),
    ("g_etoile", "Filon d'étoilite", 2, 4, 480, [("m_etoile", 1, 3, 1)], 40, 4500, 1),
    ("g_gemme", "Poche de gemmes", 2, 3, 260, [("gemme", 1, 2, 1)], 24, 3600, 1),
    ("cristal", "Cristal d'essence", 2, 2, 160, [("essence", 1, 3, 1)], 14, 2400, 1),
]

# ---------------------------------------------------------------- Cultures : graine -> plante, cinq etats (0 a 4), secondes par etat, recolte
CULT = [
    ("ble", "g_ble", "S_Ble", 75, [("ble", 2, 3, 1), ("g_ble", 1, 2, 1)]),
    ("carotte", "carotte", "S_Carotte", 70, [("carotte", 2, 4, 1)]),
    ("courge", "g_courge", "S_Courge", 95, [("courge", 1, 3, 1), ("g_courge", 1, 2, .7)]),
    ("lin", "g_lin", "S_Lin", 80, [("lin", 2, 4, 1), ("g_lin", 1, 2, 1)]),
]

# ---------------------------------------------------------------- Betes paisibles : modele, nourriture, produit
BETES = [
    ("lainier", "Lainier", "C_Lainier", 90, "ble", [("viande", 1, 2, 1), ("laine", 1, 1, 1), ("peau", 1, 1, .5)], 200, 95),
    ("cornebrousse", "Cornebrousse", "C_Cornebrousse", 180, "ble", [("viande", 2, 4, 1), ("peau", 1, 3, 1)], 210, 130),
    ("caquet", "Caquet", "C_Caquet", 35, "g_ble", [("viande", 1, 1, 1), ("plume", 1, 3, 1)], 190, 40),
    ("fouisson", "Fouisson", "C_Fouisson", 110, "carotte", [("viande", 2, 3, 1), ("peau", 1, 1, 1)], 220, 80),
    ("levraut", "Levraut", "C_Levraut", 25, "", [("viande", 1, 1, 1), ("peau", 1, 1, .6)], 380, 40),
]

# ---------------------------------------------------------------- Ecriture
FAM = "MOATCBLNPGSX"
def cpp(s): return 'TEXT("%s")' % s.replace("\\", "\\\\").replace('"', '\\"').replace("'", "’")
def n(v): return ("%gf" % v if "." in "%g" % v or "e" in "%g" % v else "%g.f" % v) if isinstance(v, float) else str(v)
IX = {x["cle"]: i for i, x in enumerate(OBJ)}
PX = {x["cle"]: i for i, x in enumerate(POSE)}
def butin(b): return "{ " + ", ".join("{ %d, %d, %d, %s }" % (IX[a], x, y, n(float(c))) for a, x, y, c in b) + " }"

def verifie():
    assert len(IX) == len(OBJ), "cle en double"
    for x in R:
        assert x["cle"] in IX, x["cle"]
        for a in x["ing"]: assert a in IX, (x["cle"], a)
    faits = {x["cle"] for x in R}
    trouves = {b[0] for g in G for b in g[5]} | {b[0] for c in CULT for b in c[4]} | {b[0] for b0 in BETES for b in b0[5]} | {"os", "soie", "venin", "gelee", "essence", "ecaille", "perle", "poisson", "lait", "oeuf", "laine"} | {x["cle"] for x in OBJ if x["fam"] == "X" and x["cle"].startswith("fil_")}
    for x in OBJ:
        if x["cle"] not in faits and x["cle"] not in trouves: print("! introuvable :", x["cle"])
    # chaque recette doit etre atteignable avec les outils et postes gagnes avant
    postes = {0: None, 1: "feu", 2: "etabli", 3: "four", 4: "enclume", 5: "marmite", 6: "alambic", 7: "metier"}
    eu, tour = set(), 0
    while True:
        tour += 1; av = len(eu)
        hache = max([0] + [i + 1 for i, (c, _) in enumerate(PAL) if "hache_" + c in eu]); pioche = max([0] + [i + 1 for i, (c, _) in enumerate(PAL) if "pioche_" + c in eu])
        for g in G:
            if g[2] == 0 or (g[2] == 1 and hache >= g[3]) or (g[2] == 2 and pioche >= g[3]):
                if g[0] in ("g_fer", "g_lune", "g_etoile") or True: eu |= {b[0] for b in g[5]}
        for c in CULT:
            if c[1] in eu and "houe_pierre" in eu: eu |= {b[0] for b in c[4]}
        for b in BETES: eu |= {q[0] for q in b[5]}
        eu |= {"os", "soie", "venin", "gelee", "essence"}
        if "seau" in eu: eu.add("lait")
        if "canne" in eu: eu.add("poisson")
        if "nid" in eu: eu.add("oeuf")
        if "arme_cuivre" in eu: eu.add("fil_meule")
        if "arme_fer" in eu: eu.add("fil_soie")
        if "arme_lune" in eu: eu |= {"fil_eau", "fil_ciel", "perle", "ecaille"}
        if "arme_etoile" in eu: eu.add("fil_aube")
        for x in R:
            if (postes[x["poste"]] is None or postes[x["poste"]] in eu) and all(a in eu for a in x["ing"]) and all(f in eu for f in (x["fil"] or "").split("+") if f): eu.add(x["cle"])
        if len(eu) == av: break
    manque = [x["cle"] for x in OBJ if x["cle"] not in eu]
    print("atteignable en %d tours ; manque : %s" % (tour, manque or "rien"))

def ecrit():
    L = ["// Ecrit par Scripts/terres.py : ne pas modifier a la main.", "#pragma once", "namespace ETerre { enum Objet : int32 { " + ", ".join(re.sub("[^a-z0-9_]", "", x["cle"]) + "_ = %d" % i for i, x in enumerate(OBJ)) + ", NbObjets = %d }; }" % len(OBJ)]
    L.append("static const FMobaTerreObjet GTerreObjets[] = {")
    for x in OBJ:
        L.append("\t{ TEXT(\"%s\"), %s, %d, %d, %s, %d, %d, %s, %s, %s, %s, %s, %s, %s, %s, %d }," % (x["cle"], cpp(x["nom"]), FAM.index(x["fam"]), x["pile"], cpp(x["texte"]), x.get("outil", 0), x.get("pal", 0), n(float(x.get("v", 0))), n(float(x.get("force", 0))), n(float(x.get("va", 0))), n(float(x.get("pv", 0))), n(float(x.get("armure", 0))), n(float(x.get("rm", 0))), n(float(x.get("ms", 0))), "%s, %s" % (n(float(x.get("faim", 0))), n(float(x.get("soin", 0)))), PX.get(x["cle"], -1)))
    L.append("};"); GENRES = ["", "mur", "porte", "sol", "eau", "poste", "coffre", "lit", "lumiere", "mangeoire", "nid", "puits", "epouvantail", "piege", "tour", "foyer", "balise", "autel", "decor"]
    L.append("namespace EPose { enum Genre : int32 { Rien, Mur, Porte, Sol, Eau, Poste, Coffre, Lit, Lumiere, Mangeoire, Nid, Puits, Epouvantail, Piege, Tour, Foyer, Balise, Autel, Decor }; }")
    L.append("static const FMobaTerrePose GTerrePoses[] = {")
    for x in POSE: L.append("\t{ %d, %d, %d, %s, %d, %d, TEXT(\"%s\"), %d, %d, %s, %d, %s, %s }," % (IX[x["cle"]], x["tx"], x["ty"], n(float(x["pv"])), x["passe"], x["vue"], x["modele"], GENRES.index(x["genre"]), x.get("poste", 0), n(float(x.get("lum", 0))), x.get("cases", 0), n(float(x.get("deg", 0))), n(float(x.get("portee", 0)))))
    L.append("};"); L.append("static const FMobaTerreRecette GTerreRecettes[] = {")
    for x in R: L.append("\t{ %d, %d, %d, { %s }, %s, { %s } }," % (IX[x["cle"]], x["n"], x["poste"], ", ".join("{ %d, %d }" % (IX[a], b) for a, b in x["ing"].items()), n(float(x["t"])), ", ".join(str(IX[f]) for f in (x["fil"] or "").split("+") if f)))
    L.append("};"); L.append("namespace EGise { enum Genre : int32 { " + ", ".join(g[0] + "_" for g in G) + ", Nb }; }"); L.append("static const FMobaTerreGisement GTerreGisements[] = {")
    for c, nom, ou, pal, pv, b, xp, rep, bl in G: L.append("\t{ TEXT(\"%s\"), %s, %d, %d, %s, %s, %d, %s, %s }," % (c, cpp(nom), ou, pal, n(float(pv)), butin(b), xp, n(float(rep)), "true" if bl else "false"))
    L.append("};"); L.append("static const FMobaTerreCulture GTerreCultures[] = {")
    for c, g, m, t, b in CULT: L.append("\t{ TEXT(\"%s\"), %d, TEXT(\"%s\"), %s, %s }," % (c, IX[g], m, n(float(t)), butin(b)))
    L.append("};"); L.append("static const FMobaTerreBete GTerreBetes[] = {")
    for c, nom, m, pv, no, b, vi, h in BETES: L.append("\t{ TEXT(\"%s\"), %s, TEXT(\"%s\"), %s, %d, %s, %s, %s }," % (c, cpp(nom), m, n(float(pv)), IX.get(no, -1), butin(b), n(float(vi)), n(float(h))))
    L.append("};")
    open(os.path.join(ICI, "Source", "MobaArena", "MobaTerresTable.inl"), "w", encoding="utf-8-sig", newline="\n").write("\n".join(L) + "\n")
    noms = dict(zip(FAM, ["matière", "outil", "arme", "casque", "plastron", "bottes", "talisman", "nourriture", "potion", "graine", "à poser", "spécial"]))
    with open(os.path.join(ICI, "Art", "TERRES_ICONES.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("# Icones des Terres Decousues (%d objets)\n\nEcrit par Scripts/terres.py. Une image par ligne : `Saved/Art/T_UI_TR_<cle>.png`.\n\n" % len(OBJ))
        for x in OBJ: f.write("- `%s` (%s) : %s. %s\n" % (x["cle"], noms[x["fam"]], x["nom"], x["texte"]))
    print("%d objets, %d a poser, %d recettes, %d gisements" % (len(OBJ), len(POSE), len(R), len(G)))

if __name__ == "__main__":
    verifie(); ecrit()
