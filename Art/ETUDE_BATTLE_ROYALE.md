# Étude : mode battle royale vu de dessus (50 combattants)

Étude faite le 23 décembre 2026, par lecture web seulement. Référence principale : Battlerite Royale (BRR), Stunlock Studios, accès anticipé le 26 septembre 2018, gratuit en février 2019.

**Règle d'usage** : les noms de lieux, d'objets et de champions cités ici servent à comprendre. Aucun ne doit passer dans notre jeu, ni aucun texte, ni le tracé de leur carte.

## Comment lire ce document

- **[V]** vérifié : lu dans une source, en priorité les notes de version officielles.
- **[W]** lu seulement en extrait de recherche : surtout le wiki du jeu (Fandom), qui refuse la lecture automatique directe. Le wiki est tenu par des joueurs et parfois périmé.
- **[C]** contradictoire entre sources.
- **[Calcul]** déduit par moi à partir de chiffres sourcés.
- **[?]** pas trouvé. Je ne comble pas de mémoire.
- Un numéro seul, comme (0.4) ou (1.0.2), renvoie à la note de version officielle de ce numéro : blog de Stunlock ou [recueil des notes sur Steam](https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=879160&count=100&maxlength=0&format=json).

Limites : les pages ont été lues avec un outil qui en extrait le contenu, je n'ai regardé aucune vidéo ni joué. Non lisibles : la critique d'IGN, celle d'Entertainment Focus (contrôle anti-robot, non contourné), la lettre de PUBG sur les bots (page disparue), la plupart des guides Steam (trop de requêtes).

---

# Partie 1 — Les faits

## 1. Déroulement d'une partie

- **Joueurs** [V] : prototype à 6, puis 10, puis 20 ([annonce de mai 2018](https://blog.stunlock.com/dev-update-may-9th/)). Passage à **30 joueurs, ou 15 équipes de 2**, pendant la bêta ([bêta fermée](https://blog.stunlock.com/battlerite-royale-closed-beta-session/)). Essais ponctuels à 40, et salons privés jusqu'à 40 ([0.2](https://blog.stunlock.com/battlerite-royale-patch-0-2/)), ramenés à 30 en octobre 2019 ([notes Steam](https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=879160&count=100&maxlength=0&format=json)). **Aucune source ne montre de parties à 50** : à cette taille, nous n'avons pas de modèle direct.
  - [C] La [FAQ officielle](https://blog.stunlock.com/battlerite-royale-faq/) dit encore 20 : elle date d'avant le passage à 30.
- **Modes** [V] : seul, ou à deux. Pas d'équipes plus grandes : le studio jugeait qu'il aurait fallu tout redessiner. Un joueur seul ne pouvait pas être versé dans la file à deux.
- **Préparation** [V] : tout le monde attend, avec une petite bourse pour acheter ses premiers sorts et un consommable. Au début sur une île à part, puis en 4 points de la vraie carte, pour l'apprendre et alléger la machine ([0.2](https://blog.stunlock.com/battlerite-royale-patch-0-2/)). L'attente n'a cessé d'être raccourcie : 3 min, 2 min, 1 min 30 ([0.3](https://blog.stunlock.com/battlerite-royale-patch-0-3/)), puis 80 s au plus et 20 s une fois les joueurs connectés ([1.0.2](https://blog.stunlock.com/battlerite-royale-patch-1-0-2/)).
- **Arrivée** : une grande bête volante traverse la carte, on saute quand on veut et on dirige sa chute ([GameSpace](https://gamespace.com/reviews/battlerite-royale-review/)) [V]. Très vite le studio en a mis **deux, avec la moitié des joueurs sur chacune**, car tout le monde sautait au même endroit ([0.1.1](https://blog.stunlock.com/battlerite-royale-patch-0-1-1/)) [V]. Trajets dans des directions différentes, 15 joueurs chacune ([wiki](https://battleriteroyale.fandom.com/wiki/Wyverns)) [W]. L'atterrissage repousse les ennemis proches, puis laisse un court instant où l'on peut être touché (0.2) [V].
- **Durée** [V] : environ 10 minutes selon le studio et la presse ([3rd Strike](https://3rd-strike.com/battlerite-royale-preview/)). Maximum possible : **13 min 20 s, puis 12 min** à partir de mars 2019 ([1.0.2](https://blog.stunlock.com/battlerite-royale-patch-1-0-2/)).

## 2. La zone qui se referme

- **Forme** [V] : un cercle sûr montré d'avance, dehors une brume verte mortelle. Elle alterne attente et fermeture. À la fin elle recouvre tout [W].
- **Six cercles.** Valeurs après les versions [1.0.1](https://blog.stunlock.com/battlerite-royale-patch-1-0-1/) et [1.0.2](https://blog.stunlock.com/battlerite-royale-patch-1-0-2/), en unités de leur jeu :

| Cercle | Rayon | Attente avant fermeture | Durée de fermeture |
|---|---|---|---|
| 1 | 200 (avant : 225) | [?] | 45 s (avant : 50) |
| 2 | 130 (avant : 145) | 75 s (avant : 65) | 35 s (avant : 40) |
| 3 | 80 (avant : 90) | 60 s (avant : 50) | 30 s (avant : 40) |
| 4 | 40 | 45 s (avant : 40) | environ 80 s [Calcul] |
| 5 | 10 | 45 s (avant : 35) | 30 s (avant : 90) |
| 6 | fermeture totale [W] | [?] | 30 s (avant : 60) |

- [Calcul] Le studio annonce que la zone bouge environ 35 % du temps, contre 42,5 % avant. Avec 12 min au total, cela donne 80 s pour le cercle 4 et environ 245 s d'attente pour les cercles 1 et 6 réunis. Les deux versions donnent le même résultat, donc c'est solide.
- **Leçon du studio** [V] : attentes plus longues, fermetures plus courtes. Le joueur bien placé est récompensé, et la pression arrive plus tôt dans la partie.
- **Dégâts** [W] : de **3 à 15 points de vie par seconde** au fil de la partie ([wiki](https://battleriteroyale.fandom.com/wiki/Death_Vortex)). Avec des champions à environ 120 points de vie [W], cela fait 2,5 % à 12,5 % par seconde [Calcul]. Ces dégâts passent sous la vie récupérable et rongent la vraie vie ; un bouclier les arrête.
- **La zone comme arme** [V] : on peut y pousser l'adversaire ([Ten Ton Hammer](https://www.tentonhammer.com/articles/battlerite-royale-10-tips-to-win)). Un portail ne peut plus y envoyer quelqu'un depuis la [1.0](https://blog.stunlock.com/battlerite-royale-patch-1-0/).
- **Repères ailleurs** : [PUBG](https://pubg.wiki.gg/wiki/The_Playzone) [V], 9 phases, dégâts de 0,4 % à 11 % par seconde. [Supervive](https://supervive.wiki.gg/wiki/Time_of_Day) [V, page signalée comme périmée], premier cercle à 2 min 30, fins de partie après 13 min.

## 3. La carte

- **Taille** : 30 fois une carte d'arène du jeu d'origine ([studio](https://press.stunlock.com/royale-map/), [Steam](https://store.steampowered.com/app/879160/Battlerite_Royale/)) [V]. [C] Une partie de la presse a écrit 20 fois ([PCGamesN](https://www.pcgamesn.com/battlerite/battlerite-battle-royale)) ; le studio fait foi.
- **Taille en marche** [Calcul] : leurs champions avancent d'environ 3,9 à 4,2 unités par seconde [W] ([Shen Rao](https://battleriteroyale.fandom.com/wiki/Shen_Rao), [Ulric](https://battleriteroyale.fandom.com/wiki/Ulric)). Le premier cercle (400 unités de large) se traverse donc à pied en **environ 100 secondes**. Taille exacte de l'île entière : [?].
- **Régions** : 14 lieux nommés ([wiki](https://battleriteroyale.fandom.com/wiki/Map)) [W], tous très différents : bourgs, mine, forêt, désert et oasis, tombeau, ruines de temple, château écroulé, plateau gelé, marché, baie. Le studio voulait que le décor donne envie d'explorer [V].
- **Relief et circulation** [V] : plusieurs morceaux d'île reliés par des **ponts**, de l'eau, un village de pêcheurs, des bâtiments où l'on entre ([mai 2018](https://blog.stunlock.com/dev-update-may-17th/)). **Pas de toits** : sauter à travers gênait et déséquilibrait ([bêta](https://blog.stunlock.com/battlerite-royale-closed-beta-session/)).
- **Buissons** pour se cacher ou tendre une embuscade [V] ([TGG](https://thegg.net/previews/battlerite-royale-pc-preview-a-rather-fun-and-promising-moba-battle-royale-title/)). Les murs coupent la vue [V] ([Save or Quit](https://saveorquit.com/2018/09/11/preview-battlerite-royale/)).
- **Corrections apportées après sortie** ([1.0](https://blog.stunlock.com/battlerite-royale-patch-1-0/)) [V], très parlantes :
  - bourg rendu asymétrique, belle maison plus riche mais avec **une seule issue** ;
  - village dont le centre n'était pas clair, et où l'on circulait mal ;
  - longs murs de château percés pour pouvoir passer ;
  - butin réparti plus également, un peu meilleur dans la salle centrale ;
  - deux régions ajoutées, une petite région supprimée et fusionnée avec sa voisine.
- **Objets de décor utiles** [V] : caisses de dynamite, champignons, poisson, urnes maudites, mannequins. Plaques de saut : recharge de 30 s, passée à 60 s (0.1.1), et elles commencent la partie en recharge (0.3).
- **Contre les temps morts** : deux trajets d'arrivée, monture, plaques de saut, évènements annoncés, croix rouge sur la carte là où quelqu'un vient de mourir (Ten Ton Hammer) [V]. Un testeur trouve l'île grande d'aspect, mais assez petite pour croiser vite du monde (TGG).
- Nombre total de caisses, de buissons, de plaques de saut : [?].

## 4. Butin

- **Orbes à casser** ([wiki](https://battleriteroyale.fandom.com/wiki/Orbs)) [W] : ordinaire (au moins un objet commun, un peu d'or), dorée (or), épique (au moins un objet rare, plus d'or), largage (au moins un légendaire, beaucoup d'or). Certaines se cassent en frappant ; d'autres s'activent en restant à côté, environ 1,5 s puis un délai selon la rareté.
- **Quatre raretés** [V] : commun, rare, épique, légendaire.
- **Équipement** [W] : 4 emplacements, tous passifs, chacun donnant presque toujours un peu de vie maximale en plus. Une dizaine d'objets seulement. Exemples de barèmes [V] : vitesse de déplacement 6/8/10/12 %, vie maximale 14/21/28/35 %, vitesse de monture 9/12/15/18 %. Le légendaire ajoute un effet.
- **Le studio a resserré les écarts** [V] : les objets communs ont été renforcés pour se rapprocher des légendaires (0.1.1).
- **Consommables** : 4 emplacements [V] ([0.4](https://blog.stunlock.com/battlerite-royale-patch-0-4/)) ; piles de 4/3/2/1 selon la rareté [W]. Potions, potion qui remplit l'ultime, tourelle, pièges, ressort, baril explosif, faux coffre, déguisement en tonneau, météore, bottes à fusée, grappin, plaque de saut portable. Potion de soin : 50 % de la vie maximale [V], 5 s à boire [W].
- **Or** : bourse de départ de 100, passée à **160** (0.1.1) [V] ; plafond de **900** [V] (3rd Strike) ; tas communs de 8 en moyenne, rares 16 (0.4) [V]. Prix de l'équipement 60/120/180/360 selon la rareté [W] ; légendaire monté à **450** ([1.1](https://blog.stunlock.com/battlerite-royale-patch-1-1/)) [V]. Remplacer un objet rembourse une partie de l'ancien : 75 %, puis 50 % (0.4) [V].
- **Marchands** : **11 actifs par partie**, tirés parmi davantage d'emplacements possibles [W]. Quatre types (général, sorts, équipement légendaire, consommables). Ajoutés pour **réduire le hasard** (bêta) [V]. Le marchand de sorts les vend tous ([0.5](https://blog.stunlock.com/battlerite-royale-patch-0-5/)) [V]. Le général a toujours 9 potions (0.4) [V].
- **Sort manquant** [V] : la chance monte à chaque caisse ouverte (0.3). Moyenne ramenée de 6-9 caisses à **5-6 caisses** par nouveau sort (0.5).
- **Recycler** [V] : on détruit un objet au sol contre 20 % de sa valeur en or ; 0,35 s pour commun et rare, 3 s épique, 5 s légendaire (0.4).
- **Évènements** : réapparition de caisses, **8 puis 10 par lieu** ([0.2.1](https://blog.stunlock.com/battlerite-royale-patch-0-2-1/)) [V] ; largage qui met 30 s à tomber [W] et garantit au moins un objet utile (0.3) [V] ; orbe mystérieuse, annoncée sans dire où, qui transforme en grosse bête pour un temps [W]. Minutes exactes : [?].

## 5. Champions et montée en puissance

- **Au départ** [V] : l'attaque de base et l'ultime (barre vide), plus deux sorts communs et un consommable achetés pendant la préparation. Sept capacités en tout ([Mainiso](https://review.mainiso.com/battlerite-royale/)).
- **Pourquoi pas tous les sorts d'emblée** [V] : avec l'arsenal complet, les parties se ressemblaient et on ne se sentait pas vulnérable (bêta).
- **Pas de niveaux dans la partie** : la puissance vient de la rareté des sorts et de l'équipement. La FAQ précise que la puissance suit la rareté, et que la version légendaire débloque un effet en plus [V].
- **Écart entre raretés** [W] : exemple d'un coup d'épée à 10 / 10,8 / 11,6 / 12,4, soit environ +8 % par cran ([Raigon](https://battleriteroyale.fandom.com/wiki/Raigon)). [C] La page générale du wiki donne un exemple à +20 %. L'ultime n'a pas de rareté.
- **Niveau de puissance affiché** à côté de la vie de chacun [V] : de 0 à 50 ([KeenGamer](https://www.keengamer.com/articles/previews/battlerite-royale-cb-impressions/)). Un écart de 10 se sent nettement (Mainiso).
- **Vie récupérable** : deux couches ([wiki](https://battleriteroyale.fandom.com/wiki/Health)) [W]. Les **40 premiers points** perdus se récupèrent par les soins ordinaires ; au-delà, c'est la vie maximale qui baisse, et seuls potions, champignons et fontaines la rendent. La presse confirme cette vie maximale qui fond (Mainiso, [Gamereactor](https://www.gamereactor.eu/battlerite-royale-preview/)) [V]. Régénération hors combat : [?].
- **Soin sur un mort** [V] : la zone laissée par un vaincu soigne 60 points de vie en 6 s, reste 15 s, et ne se consomme que si quelqu'un est là (0.4). C'est la réponse du studio aux « charognards ». Une potion tombe toujours (0.1.1).
- **Équilibrage propre au mode** [V] : dégâts montés, soins, boucliers et contrôles réduits, pour que les gens tombent au bon rythme ([août 2018](https://allpatchnotes.com/g/battlerite/battlerite-royale-details)). Les champions de soutien ont été les plus durs à adapter.
- Changer d'objet ou de sort : l'inventaire est verrouillé pendant la chute (1.0) [V]. Règle « seulement hors combat » : [?].

## 6. Vision, monstres, monture, mort

- **Vision** [V] : ligne de vue coupée par les murs, buissons, quelques sorts d'invisibilité. Un objet révèle tout dans un rayon de 6/8/10/12 **quand on reste immobile** (1.0.2).
- **Bruit** : rien trouvé de précis sur BRR [?]. PUBG a beaucoup misé dessus : on devine le danger à l'oreille avant de le voir ([Game Developer](https://www.gamedeveloper.com/design/designing-the-giant-battle-royale-maps-of-i-playerunknown-s-battlegrounds-i-)) [V].
- **Monstres neutres** : presque aucun. Des porteurs de trésor pendant l'évènement d'hiver, retirés ensuite (0.5) [V]. Un testeur regrettait l'absence d'ennemis sur la carte (Save or Quit) [V]. **C'est un manque que nous pouvons combler.**
- **Monture** [W] : tout le monde l'a d'office. Lancer un sort ou recevoir un coup fait descendre ; désarçonné, on est ralenti environ deux secondes. Des carottes ramassées donnent une accélération (5 au plus). Vitesse chiffrée : [?].
- **Mort** [V] : définitive en solo. L'inventaire tombe, étalé sur un court moment pour éviter l'à-coup (0.2). Toujours un tas d'or légendaire (0.4).
- **À deux** : autels de résurrection, passés de 5 à **7**, un seul usage [W], environ 10 s à tenir [W]. Le revenant reçoit des sorts communs en début de partie, rares ou épiques plus tard (0.1.2) [V].
- **Spectateur** [V] : on peut continuer à regarder ou quitter aussitôt. Tableau des scores visible à tout moment en observateur (0.4).
- **Score** [V] : +5 pour une élimination si on a blessé la cible dans les 10 dernières secondes, +5 de plus pour le coup final (0.4). La place finale compte aussi.
- **Classement** [V] : ligues ; 20 parties jouées pour entrer au tableau (1.0) ; perte protégée pour les bonnes places (0.1.1).

## 7. Affichage à l'écran

- **Confirmé** [V] : cercle blanc de la zone sûre ; carte avec marchands, fontaines, plaques de saut, caisses et largages (3rd Strike) ; trajets des deux bêtes volantes visibles de tous (0.1.2) ; croix rouge des morts ; niveau de puissance à côté de la vie ; signe au-dessus d'un ennemi qui prépare son ultime ([guide Steam](https://steamcommunity.com/sharedfiles/filedetails/?id=1633806793)) ; inventaire du partenaire sur Tab ou M (1.0).
- **Critiques reçues** [V] : mini-carte difficile à lire, couleurs mal distinguées par les daltoniens (bêta) ; sac plein, impossible de savoir ce que fait un objet au sol sans en lâcher un (Save or Quit).
- **Non confirmé par écrit** [?] : compteur de joueurs restants, compteur d'éliminations, minuterie de zone, emplacement exact des éléments. Très probables, mais je n'ai pas de texte qui les décrive.

## 8. Pourquoi ça n'a pas pris, et ce que font les autres

### La chute de Battlerite Royale
- **Chiffres** [V] ([SteamCharts](https://steamcharts.com/app/879160)) : moyenne de 3 090 joueurs en octobre 2018, 1 720 en novembre, 871 en décembre, 306 en janvier. Le passage au gratuit fait un pic à 2 975 en février 2019, puis 204 de moyenne en avril et 82 en juin.
- **Raison officielle** [V] : les gens essaient, mais ne restent pas ([Stunlock](https://blog.stunlock.com/the-future-of-battlerite/)). Dernière mise à jour de contenu en octobre 2019.
- **Critiques qui reviennent** [V] :
  - vendu 20 € à part, alors qu'il devait être un mode du jeu existant ; communauté coupée en deux (TGG, [Mein-MMO](https://mein-mmo.de/en/battlerite-royale-at-the-launch-of-the-best-sellers-on-steam-does-it-hold-up,274496/)) ;
  - **le butin pèse plus que le talent**, et celui qui gagne tôt creuse l'écart (Gamereactor, KeenGamer) ;
  - le meilleur plan est d'attendre et d'achever les blessés (KeenGamer, [Chalgyr](https://www.chalgyr.com/2018/11/PC-Preview-BattleriteRoyale.html?m=0), [NoobFeed](https://www.noobfeed.com/articles/battlerite-royale-pc-preview)) ;
  - début de partie brouillon, certains champions perdus sans leurs sorts clés (Mainiso) ;
  - mur d'apprentissage, vétérans qui écrasent les nouveaux (NoobFeed) ;
  - une seule carte, attentes longues (3rd Strike).

### Les autres
- **Supervive** (2024 à février 2026), le plus proche de notre idée :
  - rythme jour et nuit [V, page signalée comme périmée] : à chaque nouveau jour, les camps de monstres reviennent, le plafond de niveau monte (6, 9, 11, 13, 15) et un cercle se ferme ; la nuit, un boss ou un largage ([minutage](https://supervive.wiki.gg/wiki/Time_of_Day)). **Il se passe toujours quelque chose dans la minute** ;
  - tuer un joueur donne de l'expérience au-delà du plafond ([Dignitas](https://dignitas.gg/articles/how-to-thrive-in-supervive-a-general-introduction)) [V] : se battre rapporte plus que se cacher ;
  - arrêté faute de joueurs fidèles ; objets essentiels à débloquer au hasard hors partie très mal reçus ([PCGamesN](https://www.pcgamesn.com/supervive/shutting-down-announcement)) [V].
- **Eternal Return** (toujours en service, dernières notes vues : fin 2025) : zones interdites **par quartier**, avec un compteur de survie personnel au lieu d'une mort immédiate [W]. Son mode solo à 18 joueurs ([notes 8.4](https://playeternalreturn.com/posts/news/2953?hl=en-US)) [V] : 18 minutes au plus, **2 retours en jeu** permis au début, boss et largages à chaque phase, avec des récompenses qui n'apparaissent que s'il reste assez de monde.
  - [C] Retrait du solo permanent : règles et équilibrage trop différents d'un mode à l'autre selon [la direction](https://www.pcgamesn.com/eternal-return/solo-mode) ; pas assez de joueurs par file selon [Wikipédia](https://en.wikipedia.org/wiki/Eternal_Return_(video_game)). Les deux peuvent être vrais.
- **Brawl Stars, survie** : 10 joueurs, moins de deux minutes ([Red Bull](https://www.redbull.com/in-en/competitive-analysis-brawl-stars)) [W]. Un vaincu ne rend **qu'une partie** de sa puissance : 1 cube plus un tiers des siens, 5 au plus ([wiki](https://brawlstars.fandom.com/wiki/Showdown)) [W]. Très bon frein à l'emballement.
- **Honor of Kings** : 100 joueurs, carte annoncée 150 fois plus grande, monstres à chasser pour l'expérience, et un **boss qui n'arrive que quand il reste peu de monde** ([SCMP](https://www.scmp.com/abacus/games/article/3028900/chicken-dinner-moba-we-played-honor-kings-battle-royale-mode)) [W].
- **Dota 2, mode temporaire de 2018** : 8 équipes de 3, tunnels qui s'écroulent, monstres gardant des coffres avant la rencontre des autres équipes ([PC Gamer](https://www.pcgamer.com/the-underhollow-dota-2s-battle-royale-with-cheese-is-now-live/), [GamingOnLinux](https://www.gamingonlinux.com/2018/06/the-underhollow-a-battle-royale-like-mode-for-dota-2-is-live-and-its-damn-fun/)) [W].
- **Realm Royale** : d'environ 105 000 joueurs à 5 000 en deux mois, équilibrage critiqué ([PCGamesN](https://www.pcgamesn.com/realm-royale/realm-royale-losing-players)) [W].
- Fangs et Omega Strikers ne sont pas des battle royales : écartés.

**À retenir** : presque tous sont morts d'un manque de joueurs. Notre mode se joue contre des bots, donc ce risque n'existe pas. Les autres reproches (hasard, emballement, charognards, début confus, une seule carte) restent valables pour nous.

## 9. Les bots

- **Pourquoi en mettre** [V] : dans PUBG, beaucoup de débutants mouraient sans avoir touché personne ([PCGamesN](https://www.pcgamesn.com/playerunknowns-battlegrounds/pubg-bots-update-71)). Plus le joueur est fort, moins il en croise. Même principe chez Fortnite ([PC Gamer](https://www.pcgamer.com/fortnite-is-getting-skill-based-matchmaking-and-bots/)) [W].
- **Comment PUBG les règle** [V] : précision qui **varie avec la distance** ; balles qu'on peut esquiver ; objectifs de butin **selon la phase de partie**, tirés des données de vrais joueurs ; attention aux dangers du décor.
- **Battlerite Royale** : entraînement contre 9 bots seulement, jugés beaucoup trop faciles et sans réglage de difficulté (Mainiso) [V] ; parties portées à 20 combattants en octobre 2019 (1.3.0) [V]. Des joueurs disaient les reconnaître à leurs pauses entre deux actions ([forum Steam](https://steamcommunity.com/app/879160/discussions/0/1681441347877844609/)) et à leurs morts dans la zone [W]. Ce sont des avis de joueurs, pas des données.
- **Ce qui trahit un bot de Fortnite** ([Charlie Intel](https://www.charlieintel.com/fortnite/how-to-identify-bots-in-fortnite-296358/)) [V] : tir au hasard, sauts et ronds sans but, fouille sans ramasser, **systèmes jamais utilisés** (véhicules, distributeurs), pseudos en deux mots et un nombre.
- **Ce qui paraît humain** : une [étude](https://ar5iv.labs.arxiv.org/html/2303.02160) avec des centaines d'avis [V] classe d'abord la **fluidité du mouvement** (environ 40 % des remarques « humain », 49 % des remarques « robot »), puis un but visible, l'attention au décor, et ne pas se cogner aux murs. Le gain est venu de virages plus fins, moins de demi-tours secs et moins de chocs.
- **Coût machine** : Unreal fournit de quoi classer les personnages par importance et n'animer finement que les plus proches ([Significance Manager](https://dev.epicgames.com/documentation/en-us/unreal-engine/significance-manager-in-unreal-engine), [Animation Budget Allocator](https://dev.epicgames.com/documentation/en-us/unreal-engine/animation-budget-allocator-in-unreal-engine)) [V].

---

# Partie 2 — Ce qu'on en retient pour notre mode

Base : 50 combattants (1 humain, 49 bots), marche à 340 unités par seconde, carte 5 contre 5 de 15 000 de côté (44 s de marche). « Source » : repris d'un chiffre lu. « Calcul » : converti à notre échelle. « Jugement » : mon choix, à régler en jouant.

### La carte

1. **Taille : 48 000 × 48 000 unités jouables, soit 141 secondes à pied d'un bord à l'autre.** C'est 3,2 fois notre 5 contre 5 en côté, 10 fois en surface. *Calcul* : le premier cercle de BRR se traverse en 100 s pour 30 joueurs ; à densité égale, 50 joueurs demandent 132 s (environ 45 000), plus une bordure. Ne pas dépasser 55 000 : au-delà, on marche seul.
2. **16 régions très différentes : 5 grandes et 11 petites**, centres espacés d'environ 12 000 unités (35 s de marche). Cela fait 3 combattants par région au départ. *Source* pour l'ordre de grandeur (14 lieux pour 30), *jugement* pour le nombre.
3. **Île ronde ou découpée, coins non jouables, un fleuve et 5 ou 6 ponts, plus des gués.** Aucune région à moins de 3 sorties, sauf une ou deux « belles maisons » riches à issue unique, choisies exprès. *Source* pour ponts, longs murs percés et maison risquée ; *jugement* pour les nombres.
4. **On entre dans les bâtiments** (décision du 2026-12-28, contre le conseil de l'étude) : le toit s'efface juste avant qu'un champion visible passe dessous ou derrière, et dès que le joueur voit l'intérieur par une porte (règles de surviv.io et de Suroi, détails dans `docs/ATELIER.md`), les murs arrêtent la marche et la vue, le rez-de-chaussée seul se visite. **Buissons partout sur les trajets** : un groupe toutes les 6 à 8 secondes de marche. *Source* pour les toits, *jugement* pour l'espacement.
5. **Monture pour tous dès l'arrivée : 545 unités par seconde (×1,6), 88 s d'un bord à l'autre**, appel de 1,5 s. Un sort ou un coup fait descendre, avec 1 s de ralentissement. *Source* pour les règles, *jugement* pour les chiffres (vitesse de BRR non trouvée).
6. **12 plaques de saut, recharge 60 s, en recharge au début.** *Source* pour la recharge et le départ, *jugement* pour le nombre.

### Le déroulement

7. **Préparation de 30 secondes, arrivée en 30 à 40 secondes sur deux trajets croisés, 25 combattants chacun.** Trajets affichés, saut libre, chute dirigée, petit choc à l'atterrissage. Pas d'attente : il n'y a personne à connecter. *Source* pour les deux trajets, *jugement* pour les durées.
8. **Partie de 16 min 40 au plus après l'atterrissage, environ 18 minutes en tout.** *Jugement*, calé sur la demande de 15 à 20 minutes (BRR : 12 au plus ; Eternal Return solo : 18 au plus).
9. **Six fermetures, zone en mouvement 35 % du temps** (350 s sur 1 000). *Source* pour le nombre et la part, *calcul* et *jugement* pour les valeurs :

| Fermeture | Rayon visé | Attente | Durée | Commence à | Finie à | Dégâts dehors (vie max par s) | Survivants visés à la fin |
|---|---|---|---|---|---|---|---|
| départ | île entière | | | 0:00 | | | 50 |
| 1 | 18 000 | 180 s | 80 s | 3:00 | 4:20 | 2 % | 36 |
| 2 | 12 500 | 140 s | 60 s | 6:40 | 7:40 | 3 % | 24 |
| 3 | 8 000 | 115 s | 55 s | 9:35 | 10:30 | 5 % | 15 |
| 4 | 4 500 | 95 s | 50 s | 12:05 | 12:55 | 7,5 % | 8 |
| 5 | 2 000 | 70 s | 45 s | 14:05 | 14:50 | 10 % | 4 |
| 6 | 0 | 50 s | 60 s | 15:40 | 16:40 | 12,5 % | 1 |

10. **Le bord n'avance jamais plus vite qu'un marcheur** : 305 unités par seconde au pire à la première fermeture, 183 à la deuxième, puis de moins en moins. Cercle suivant décentré mais toujours contenu dans le précédent. *Calcul.*
11. **Dégâts de zone de 2 à 12,5 % de la vie maximale par seconde, sans tenir compte de l'armure ; un bouclier les absorbe.** *Source convertie* (BRR : environ 2,5 à 12,5 %).
12. **Rythme des morts : environ 3 par minute, une toutes les 20 secondes**, régulier jusqu'à 8 survivants, puis ralenti. *Calcul* (BRR : 29 éliminations en 12 min au plus, soit 2,4 par minute). Un **régulateur caché** compare les survivants au tableau : trop de monde, les bots cherchent la bagarre ; pas assez, ils fouillent et se cachent. *Jugement*, inspiré de la règle Fortnite qui punit les parties trop peuplées selon la phase ([wiki](https://fortnite.fandom.com/wiki/The_Storm)) [W].

### Butin et puissance

13. **420 caisses au départ** : 360 ordinaires, 60 riches (rare au minimum). 40 par grande région, 20 par petite, soit 8,4 par combattant. *Calcul* : avec la courbe ci-dessus, un combattant vit en moyenne 7 à 8 minutes et ouvre une dizaine de caisses. À vérifier en jeu.
14. **Trois vagues de réapparition** (vers 5:00, 8:30 et 11:00), 4 lieux dans la zone sûre, 10 caisses chacun, montrés sur la carte. *Source* pour les 10 par lieu, *jugement* pour les horaires.
15. **4 largages, un après chacune des fermetures 1 à 4.** 30 s de descente visible de tous, au moins un légendaire, toujours utile à celui qui le prend. *Source* pour la chute et la garantie, *jugement* pour le nombre.
16. **Au départ : attaque, passif, ultime en recharge pendant 2 minutes, et un sort au choix parmi A, Z et E.** La **première caisse** donne toujours un sort manquant, et l'arsenal est complet après 5 caisses au plus (environ 2 minutes). *Source* pour le principe et les 5-6 caisses, *jugement* pour la garantie : le début bancal est l'un des gros reproches faits à BRR.
17. **Quatre raretés avec de petits écarts : +8 % par cran, et un effet spécial au légendaire.** 4 emplacements d'équipement, 4 de consommables. Écart total visé entre bien et mal équipé : 25 % au plus. *Source* pour les 8 % et les emplacements, *jugement* pour le plafond.
18. **Un vaincu ne donne pas tout son avantage** : son butin tombe, mais l'or est plafonné, et on ne porte jamais plus de 2 fois le prix d'un légendaire. *Source* pour les deux idées (plafond 900 pour un légendaire à 450 dans BRR ; partage partiel dans Brawl Stars).
19. **18 marchands actifs, tirés parmi une trentaine d'emplacements.** Ils ont toujours des potions, et au moins 5 vendent tous les sorts. Reprise de l'ancien objet à moitié prix. *Calcul* : 11 pour 30 joueurs dans BRR donnent 18 pour 50.
20. **22 camps de monstres (16 petits, 4 moyens, 2 grands) et un boss vers 9:30.** Ils reviennent une fois, à la fermeture 2. Ils donnent de l'or et des consommables, **jamais mieux qu'une élimination**. Un petit camp se fait en 10 s, un grand en 30 s et s'entend de loin. *Source* pour le retour par phase (Supervive), *jugement* pour les nombres. C'est notre vraie différence avec BRR, et nous avons déjà les monstres.

### Vie, mort, affichage

21. **Vie en deux couches** : le premier tiers perdu remonte seul après 6 s hors combat ; au-delà, il faut une potion (50 % de la vie en 5 s) ou une fontaine (une par région). *Source* pour les deux couches et la potion, *jugement* pour le délai et les fontaines.
22. **Contre les charognards** : chaque mort laisse 15 s une zone qui rend 50 % de la vie en 6 s, plus une potion. La croix sur la carte n'apparaît que 10 s plus tard. *Source* pour la zone de soin et la croix, *jugement* pour le retard.
23. **Une seule vie, pour tout le monde** (décision du 2026-12-28) : à la mort, la partie s'arrête, l'écran de fin donne la place, puis retour au lobby. L'étude proposait une seconde chance au début, abandonnée : mort avant 4:20, l'humain pouvait revenir une fois, avec ses sorts et sans ses objets. Même droit pour les bots, sinon c'est injuste ; un retour ne compte pas comme une élimination dans le tableau du point 9. *Source* pour l'idée (Eternal Return solo), *jugement* pour la règle.
24. **À l'écran** : survivants, éliminations, minuterie et numéro de zone, flèche et temps de marche jusqu'à la zone sûre, 4 cases d'équipement, 4 de consommables, or, mini-carte avec cercle actuel et prochain cercle. Puissance de l'ennemi visible près de sa vie. L'objet au sol montre « mieux » ou « moins bien » sans rien lâcher. À la mort : place, éliminations, dégâts, puis **Rejouer** en premier bouton. *Source* pour les défauts à éviter, *jugement* pour la liste.

### Les bots

25. **49 bots avec un but visible à chaque instant** (fouiller, se soigner, fuir la zone, chasser, acheter), qui utilisent **tout** : monture, buissons, marchands, consommables, camps, plaques.
    - Virages souples, jamais de surplace ni de demi-tour sec. Réaction de 0,25 à 0,6 s, erreur de visée qui grandit avec la distance.
    - Cinq tempéraments : fouilleur, chasseur, prudent, opportuniste, embusqué. Trois niveaux de force mélangés, et jamais plus de 2 bots sur l'humain dans les 3 premières minutes.
    - Aucun bot ne meurt bêtement dans la zone avant la fermeture 4.
    - Mêmes règles que le joueur : butin réel, pas de triche sur la vision.
    - Calcul complet pour les 12 plus proches environ, allégé pour les autres, combats lointains simplifiés.
    - *Source* pour les principes, *jugement* pour les nombres.

---

## Ce qui reste incertain

- **Non trouvé** : taille exacte de l'île, nombre de caisses, vitesse de la monture, attentes des cercles 1 et 6 séparément, minutes exactes des évènements, sons, détail complet de l'écran de jeu, courbe des survivants dans un vrai battle royale vu de dessus.
- **À confirmer en jouant** : la densité (points 1, 2 et 13) et le rythme des morts (point 12). Ce sont les deux réglages qui feront la réussite du mode. Conseil : prévoir dès le début un multiplicateur unique pour le nombre de caisses, et un autre pour l'agressivité des bots.
- **À trancher par nous** : le mode ignore-t-il les niveaux de champion ? BRR n'en a pas, Supervive en a. Mon conseil : ne pas en mettre, la rareté suffit et se lit mieux.
