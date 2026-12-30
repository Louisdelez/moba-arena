# Tester

Le jeu sait se lancer seul, jouer, prendre des captures et se fermer. Les résultats sont dans `Saved\Tests\<nom>`. Ces scripts demandent les graphismes du jeu (voir [Installation](INSTALLATION.md)).

## Les scripts

| Script | Ce qu'il vérifie |
|---|---|
| `Scripts\test_game.ps1` | une partie, avec captures à des moments choisis |
| `Scripts\test_input.ps1` | l'interface, avec des clics et des touches envoyés à la fenêtre du jeu ; `-Son` note aussi chaque son et l'enregistre, sans haut-parleur |
| `Scripts\test_lancement.ps1` | des lancements en série, pour compter les plantages |
| `Scripts\test_reseau.ps1` | un serveur et plusieurs joueurs automatiques sur la même machine |
| `Scripts\essai_mondes.ps1` | des mondes de survie abîmés, incomplets ou tenus par un autre programme : rien ne doit se perdre |
| `Scripts\essai_paquets.ps1` | un serveur qui reçoit des messages abîmés : il doit rester debout |
| `Scripts\essai_compte.ps1` | le parcours complet avec un compte : inscription, recherche, sélection, partie hébergée par un joueur, bilan ; `-Coupe` : un joueur plante et retrouve sa partie ; `-Epicube` : avec des comptes Epicube, l'un créé dans le jeu, l'autre venu du launcher |
| `Scripts\essai_liste.ps1` | la liste des parties, commune à la recherche et au choix à la main : `-Partie hote`, `dedie` ou `privee` |
| `Scripts\essai_ecrans.ps1` | photographie les écrans du compte, avec des amis et des parties d'essai |
| `go test ./...` dans `Central` | le service central, avec une vraie base jetable |
| `Scripts\essai_quitter.ps1` | quitter une partie en ligne à chaque étape : le jeu revient au menu, le serveur hébergé s'arrête et sauve son monde |
| `Scripts\essai_robots.ps1` | seul contre l'ordinateur : quitter ou fermer le jeu arrête la partie, et une autre commence aussitôt |
| `Scripts\essai_identites.ps1` | changement d'identité, liste des joueurs verrouillée, sauvegarde ratée : aucun personnage n'est perdu |
| `Scripts\essai_foule.ps1` | une foule de faux joueurs, sur la carte choisie : le serveur doit garder son rythme |
| `Scripts\essai_delai.ps1` | en ligne : le temps entre l'ordre et le premier pas vu à l'écran, et la régularité de tout ce qui marche. Avec `-Joue -ExtraServeur '-MobaSauts' -ExtraJoueur '-MobaSauts'` : tout bond d'un champion que sa vitesse n'explique pas s'écrit dans les journaux (`SAUT`) |
| `Scripts\banc.ps1`, `banc.py` | images par seconde et coût de chaque réglage, mesurés dans une même partie : voir [Performance](PERFORMANCE.md) |
| `Scripts\essai_lien.ps1` | une partie en ligne avec un ping élevé et des paquets perdus |
| `Scripts\essai_coupure.ps1` | le serveur s'arrête net : le joueur est prévenu et son jeu reste ouvert |
| `Scripts\essaie_fabrique.ps1` | la version fabriquée : chaque carte se lance et joue. `fabrique.ps1` l'appelle à la fin |
| `Scripts\simule.ps1`, `equilibrage.ps1` | des parties jouées par l'ordinateur sans image, pour l'équilibrage |
| `Scripts\langues.py` | l'anglais du jeu : `manque` liste les textes sans traduction, `verifie` contrôle les trous |
| `Scripts\sons_essai.py` | une partie de chaque mode, sans haut-parleur : ce qu'on y entend, ce qui manque et à quel niveau ; voir [Les sons](SONS.md) |
| `Scripts\captures.ps1` | refait les captures du jeu |

```powershell
.\Scripts\test_game.ps1 -Name essai -Hero 4 -Shots "20+30" -Play -Carte Val
.\Scripts\test_reseau.ps1 -Name reseau -Carte BoisTordu -Joueurs 2 -Duree 60
.\Scripts\test_lancement.ps1 -Fois 10
.\Scripts\essai_foule.ps1 -Carte Ile -Joueurs 50 -Duree 60
.\Scripts\essai_delai.ps1 -Carte Val -Retard 20 -Perte 2
```

## Options utiles de la ligne de commande

À passer au jeu, ou par `-Extra` avec `test_game.ps1`.

| Option | Effet |
|---|---|
| `-MobaHero=N` | numéro du champion |
| `-MobaAutoPlay` | l'ordinateur joue à votre place |
| `-MobaShots=20+30` | captures à ces secondes |
| `-MobaSpeed=N`, `-MobaEnd=N` | vitesse du jeu, et seconde de fin |
| `-MobaEquipe=0+1+2+3+4+5` | les champions de la partie, votre équipe d'abord |
| `-MobaChoix=jeu/lice` ou `jeu/nuee` | lance la Lice ou la Nuée, sur le niveau `Terres` |
| `-MobaUI=mode+salon+voir14` | un écran par capture : `accueil`, `mode`, `collection`, `voirN`, `pickN`, `runes`, `shop`, `score`… (liste dans `AMobaHUD::Auto`) ; `tipX_Y` garde l'écran et place la souris à ce point, en pixels |
| `-MobaFocus=x/y`, `-MobaCam=a/b/c` | où regarde la caméra ; son inclinaison, sa distance et sa hauteur, sans interface |
| `-MobaMatchClock` | compte les secondes des captures depuis le début de la partie |
| `-MobaVitrine` | tous les sorts, côte à côte |
| `-MobaBetes=…`, `-MobaPets=…`, `-MobaSbires` | défilé des créatures, des invocations, des sbires |
| `-MobaPose=n/x/y+…` | pose ces champions là, immobiles |
| `-MobaBalises=n/x/y+…` | ces champions posent une balise de guet là, à 12 secondes de partie |
| `-MobaCoups` | écrit dans le journal chaque dernier coup prévu, puis le dégât réel |
| `-MobaPointe=sbire`, `tour`, `protege`, `allie` ou `rien` | pose la souris là, pour contrôler le curseur |
| `-MobaCamp=0` à `3` | combat contre un camp de la jungle |
| `-MobaEssaiTerres` | une partie de survie jouée pas à pas, qui dit ce qui marche |
| `-MobaVisite="…"` | visite guidée du mode survie, pour les captures |
| `-MobaLangue=en` ou `fr` | la langue du jeu, sans toucher aux réglages |
| `-MobaLangueManque` | note dans le journal chaque texte affiché sans anglais (`SANS ANGLAIS`) |
| `-MobaQualite=0` à `4` | le niveau de qualité, sans toucher aux réglages |
| `-MobaDevine` | note dans le journal le niveau que le jeu choisirait tout seul au premier lancement |
| `-MobaServeur`, `-MobaConfig=…`, `-MobaPort=…` | lance un serveur |
| `-MobaRejoint=adresse:port` | rejoint un serveur au lancement |
| `-MobaCentral=ws://127.0.0.1:7791` | l'adresse du service central, sans toucher aux réglages |
| `-MobaCompte=nom`, `-MobaFile=bois_draft`, `-MobaAccepte` | un compte d'essai qui cherche une partie tout seul, et accepte d'héberger ; seulement contre un service de cette machine |

Les scripts d'essai lancent le jeu sans compte, sauf ceux qui portent `-MobaCompte`.

## Pièges connus

- **Un ou deux jeux affichés à la fois, pas plus.** Un jeu occupe à lui seul une grande partie de la mémoire vidéo ; à plusieurs, les saccades et les textures floues ne veulent plus rien dire.
- **Mesurer la fluidité seul**, sans autre jeu ouvert.
- **Une mesure d'images par seconde se fait sur la version fabriquée** (`Scripts\banc.ps1` le fait par défaut) : lancé depuis l'éditeur, le jeu est plus lent et prend plus de mémoire.
- **Vérifier la date du journal** : `Saved\Tests\<nom>` garde celui de l'essai précédent.
- Une capture d'écran bloque le jeu une demi-seconde : l'image lente à cet instant n'est pas un défaut.

## Lire le journal

| Ligne | Sens |
|---|---|
| `IMAGES` | images par seconde en moyenne, et nombre d'images lentes |
| `LENTE` | une image de plus de 33 ms, avec l'heure de la partie |
| `LU EN JEU` | un fichier lu sur le disque en pleine partie : il manque au préchargement |
