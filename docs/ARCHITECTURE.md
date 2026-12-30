# Architecture

Le jeu est un projet Unreal Engine 5.9 écrit en C++ : un module pour tout le jeu, `MobaArena`, et un petit module à part pour dessiner l'interface, `MobaDessin`. Il n'utilise pas de Blueprint pour les règles. Les noms, les commentaires et les textes sont en français ; l'anglais du jeu est dans `Content/Moba/Donnees/langues/en.txt`.

## Les dossiers

| Dossier | Contenu |
|---|---|
| `Source/MobaArena` | le jeu : règles, champions, réseau, interface |
| `Source/MobaDessin`, `Shaders` | le dessin groupé de l'interface, chargé avant le jeu parce qu'il apporte son propre programme graphique |
| `Central` | le service des comptes, de la recherche de parties et du relais, en Go avec PostgreSQL : un programme à part, voir [Service central](CENTRAL.md) |
| `Scripts` | données du jeu (Python), import dans Unreal, tests, fabrication |
| `Art` | l'atelier : modèles, textures, icônes et animations, écrits en Python pour Blender |
| `Content/Moba` | cartes, matières, sons, polices et données chargées par le jeu |
| `Mods` | guide et exemples de mods |
| `Config` | réglages d'Unreal |
| `docs` | cette documentation |

## Le code

Sauf mention contraire, les fichiers sont dans `Source/MobaArena`.

### La partie

| Fichiers | Rôle |
|---|---|
| `MobaGameMode` | déroulement d'une partie, vagues, fin, options de test |
| `MobaCartes` | liste des cartes et des modes, avec leurs règles et leurs dimensions |
| `MobaPlayerController` | souris, clavier, caméra, ordres |
| `MobaUnit`, `MobaHero`, `MobaCreatures`, `MobaCompagnons` | toutes les unités : base commune, champions, sbires et monstres, créatures invoquées |
| `MobaWorld` | voies, fontaines, autels, boutiques et décor posés sur la carte |
| `MobaMarche` | la marche de toutes les unités : sur un sol lisse et dégagé, sans interroger la physique |
| `MobaVision` | brouillard : ce que chaque équipe voit, et les murs qui cachent. Calculé à côté du jeu, sur un autre cœur |
| `MobaHeroAnim`, `MobaBeteAnim` | animation des champions (le torse frappe pendant que les jambes courent) et des créatures |

### Champions, objets et runes

| Fichiers | Rôle |
|---|---|
| `MobaData` | structures communes et les premiers champions |
| `MobaChampionsTable.inl` | données des autres champions, **écrites par** `Scripts/champions.py` |
| `MobaSorts`, `MobaSorts60`, `MobaSorts60b` | effets des sorts qui sortent de l'ordinaire |
| `MobaObjets`, `MobaObjetsTable.inl` | effets des objets, et données **écrites par** `Scripts/objets.py` |
| `MobaRunes` | runes et sorts d'invocateur |

### Les modes à part

| Fichiers | Rôle |
|---|---|
| `MobaDomination` | le Cratère de Verival |
| `MobaSurvie` | la bataille royale sur l'Île Recousue |
| `MobaBati` | les bâtiments où l'on entre : murs solides, toit qui s'efface, lampes. Leurs plans sont lus dans `Content/Moba/Donnees/batis.txt` |
| `MobaBatiEssai` | essais de ces bâtiments (`-MobaVisiteBati=`) : photos, marche dans chaque pièce, comptes pendant une partie |
| `MobaMonde`, `MobaPaysage` | fabrication d'un monde à partir d'une graine, et son affichage |
| `MobaTerres*` | les Terres Décousues (mode survie) : règles, bêtes, réseau, sauvegarde |
| `MobaEpreuve*`, `MobaArene*`, `MobaNuee*` | base commune des épreuves, puis la Lice et la Nuée, avec leur partie en ligne (`MobaAreneReseau`, `MobaNueeReseau`) |

`MobaSurvie` désigne la bataille royale, et `MobaTerres` le mode survie : le nom du premier date d'avant le second.

### En ligne

| Fichiers | Rôle |
|---|---|
| `MobaReseau` | transport UDP : poignée de main, messages fiables, images compressées. Ne connaît pas le jeu |
| `MobaEnLigne` | salon, choix, chargement, partie, côté serveur et côté client |
| `MobaMiroir` | écriture et lecture des unités, affichage chez le client |
| `MobaPrevu` | chez le joueur : son propre champion obéit tout de suite, sans attendre la réponse du serveur |
| `MobaCadence` | le rythme du serveur : il dort entre deux images au lieu de tourner à vide |

### Le compte et le service central

| Fichiers | Rôle |
|---|---|
| `MobaEpicube` | le compte confié par Epicube Hub au lancement : un jeton signé, et la preuve qu'il est bien à nous |
| `MobaCentral` | le lien du jeu avec le service (JSON sur WebSocket) : compte, amis, groupe, recherche, sélection, bilan |
| `MobaPartieCentrale` | côté serveur : tient une partie confiée par le service, puis rend ses résultats |
| `MobaReseau` | passe aussi par le relais : chaque paquet porte alors le numéro d'un canal, et ce canal dit de quel compte il vient |
| `MobaHUDCompte`, `MobaHUDSocial`, `MobaHUDJouer`, `MobaHUDProfil` | connexion, bandeau des amis, groupe et sélection, profil et classement |

Dans `Central`, chaque fichier Go tient un sujet : `comptes`, `amis`, `groupes`, `files`, `choix`, `parties`, `serveurs`, `rangs`, `progres`, `relais`, `epicube`. Les tables de la base sont dans `Central/sql`, un fichier numéroté par changement, appliqué une seule fois au démarrage.

### Interface et effets

| Fichiers | Rôle |
|---|---|
| `MobaClient` | tout ce qui précède et suit la partie : accueil, salon, collection, profil |
| `MobaHUD`, `MobaHUD*` | l'écran de jeu, et ses variantes selon le mode |
| `MobaMenus`, `MobaReglages` | réglages, boutique, touches ; les niveaux de qualité sont dans `MobaReglages` |
| `MobaToile` (module `MobaDessin`) | envoie toute l'interface à la carte graphique en quelques lots |
| `MobaParticules`, `MobaFx` | effets visuels, sans Niagara |
| `MobaSon` | choisit et joue chaque bruitage, voix et musique : voir [Les sons](SONS.md) |
| `MobaStudio` | fait poser les champions pour fabriquer les images de l'interface |
| `MobaBanc` | banc d'essai : mesure des réglages l'un après l'autre dans la même partie (voir [Performance](PERFORMANCE.md)) |

### Langues

Le code n'écrit que du français. Au moment de dessiner un texte, `MobaLangue::Tr` (`MobaLangue.cpp`) en donne la version dans la langue choisie : la phrase entière d'abord, puis les modèles à trous (« Niveau %d »), puis un découpage. Ce qu'une personne a écrit (nom, discussion, monde) passe par `MobaLangue::Nom` et ne se traduit pas. En ligne, le serveur envoie du français et chaque client traduit chez lui.

Tout nouveau texte demande sa ligne dans `en.txt` : `Scripts/langues.py manque` donne la liste de ce qui manque, `Scripts/langues.py verifie` contrôle les trous. L'option `-MobaLangueManque` note dans le journal chaque texte affiché sans traduction.

### Mods

`MobaMods` lit et vérifie les fichiers, `MobaModsAct` exécute les actions et les règles, `MobaModsCarte` construit une carte à partir d'une image.

## Les données écrites par script

Ne modifiez jamais ces fichiers à la main : le prochain passage du script les écrase.

| Fichier produit | Source à modifier |
|---|---|
| `MobaChampionsTable.inl` | `Scripts/champions.py`, `champions_60.py`, `champions_recits.py`, `Art/recits/` |
| `MobaObjetsTable.inl` | `Scripts/objets.py` |
| `MobaTerresTable.inl` | `Scripts/terres.py` |
| `Content/Moba/Donnees/lice.json`, `nuee.json` | `Scripts/epreuves.py` |
| `Content/Moba/Donnees/murs.bin` | `Scripts/layout.py`, puis `Scripts/vision.py` |
| `Content/Moba/Donnees/murs<Carte>.bin`, `ile.txt` | `Scripts/plans/`, puis `Art/decor_carte.py` |
| `Central/heros.go` | `Scripts/central_heros.py` |
| `MobaBetes.inl` | `Art/betes.py` |
| `Guide personnages.html` | `Art/guide/contenu.py`, puis `Art/guide/page.py` |

## Quelques choix à connaître

- **Le service central ne connaît pas les règles du jeu.** Il fait se rencontrer les joueurs, puis reçoit un résultat. La machine qui héberge et les joueurs l'appellent tous : personne n'a de port à ouvrir.
- **Le serveur a toujours raison.** En ligne, le client affiche ce que le serveur lui envoie, avec 20 à 50 ms de retard selon la connexion, pour lisser les mouvements. Une seule chose est jouée d'avance : la marche de son propre champion, corrigée en douceur si le serveur répond autre chose. Héberger depuis le jeu lance un serveur à côté : il n'y a qu'un seul chemin à tester.
- **Le dernier coup annoncé est tenu.** `AMobaHero::CoupPrevu` (`MobaObjets.cpp`) refait le calcul d'une attaque sans la porter : il commande le trait sur la barre des sbires et l'épée dorée. Tout nouvel effet qui s'ajoute à chaque attaque doit y être écrit aussi.
- **Chaque joueur se voit en bleu.** Les camps sont échangés à la lecture, chez le client.
- **Une unité décide, puis marche, dans la même image.** Un ordre donné se voit donc à l'image suivante. L'ordre des calculs d'une image est décrit dans [Performance](PERFORMANCE.md).
- **Hors de Nanite, un décor posé en miroir se dessine à l'envers** quand il partage son groupe avec des exemplaires normaux : `AMobaScenery::Separe` met ces exemplaires à part au lancement de la carte.
- **Les ombres virtuelles sont coupées** (`r.Shadow.Virtual.Enable=0`), à cause de plantages de la carte graphique au lancement. Ne les remettez pas sans rejouer `Scripts/test_lancement.ps1`.
- **Pas de cible « Server ».** Unreal installé par le lanceur d'Epic ne sait pas la compiler ; le serveur est donc le jeu lancé avec `-MobaServeur -nullrhi`.
