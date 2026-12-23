# Architecture

Le jeu est un projet Unreal Engine 5.9 avec un seul module C++, `MobaArena`. Il n'utilise pas de Blueprint pour les règles. Les noms, les commentaires et les textes sont en français.

## Les dossiers

| Dossier | Contenu |
|---|---|
| `Source/MobaArena` | le jeu : règles, champions, réseau, interface |
| `Scripts` | données du jeu (Python), import dans Unreal, tests, fabrication |
| `Art` | l'atelier : modèles, textures, icônes et animations, écrits en Python pour Blender |
| `Content/Moba` | cartes, matières, sons, polices et données chargées par le jeu |
| `Mods` | guide et exemples de mods |
| `Config` | réglages d'Unreal |
| `docs` | cette documentation |

## Le code

Tous les fichiers sont dans `Source/MobaArena`.

### La partie

| Fichiers | Rôle |
|---|---|
| `MobaGameMode` | déroulement d'une partie, vagues, fin, options de test |
| `MobaCartes` | liste des cartes et des modes, avec leurs règles et leurs dimensions |
| `MobaPlayerController` | souris, clavier, caméra, ordres |
| `MobaUnit`, `MobaHero`, `MobaCreatures`, `MobaCompagnons` | toutes les unités : base commune, champions, sbires et monstres, créatures invoquées |
| `MobaWorld` | voies, fontaines, autels, boutiques et décor posés sur la carte |
| `MobaVision` | brouillard : ce que chaque équipe voit, et les murs qui cachent |
| `MobaBeteAnim` | animation des créatures |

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
| `MobaMonde`, `MobaPaysage` | fabrication d'un monde à partir d'une graine, et son affichage |
| `MobaTerres*` | les Terres Décousues (mode survie) : règles, bêtes, réseau, sauvegarde |
| `MobaEpreuve`, `MobaArene`, `MobaNuee*` | base commune des épreuves, puis la Lice et la Nuée |

`MobaSurvie` désigne la bataille royale, et `MobaTerres` le mode survie : le nom du premier date d'avant le second.

### En ligne

| Fichiers | Rôle |
|---|---|
| `MobaReseau` | transport UDP : poignée de main, messages fiables, images compressées. Ne connaît pas le jeu |
| `MobaEnLigne` | salon, choix, chargement, partie, côté serveur et côté client |
| `MobaMiroir` | écriture et lecture des unités, affichage chez le client |

### Interface et effets

| Fichiers | Rôle |
|---|---|
| `MobaClient` | tout ce qui précède et suit la partie : accueil, salon, collection, profil |
| `MobaHUD`, `MobaHUD*` | l'écran de jeu, et ses variantes selon le mode |
| `MobaMenus`, `MobaReglages` | réglages, boutique, touches |
| `MobaParticules`, `MobaFx` | effets visuels, sans Niagara |
| `MobaStudio` | fait poser les champions pour fabriquer les images de l'interface |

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
| `MobaBetes.inl` | `Art/betes.py` |
| `Guide personnages.html` | `Art/guide/contenu.py`, puis `Art/guide/page.py` |

## Quelques choix à connaître

- **Le client ne calcule rien.** En ligne, il affiche ce que le serveur lui envoie, avec environ 80 ms de retard pour lisser les mouvements. Héberger depuis le jeu lance un serveur à côté : il n'y a qu'un seul chemin à tester.
- **Chaque joueur se voit en bleu.** Les camps sont échangés à la lecture, chez le client.
- **Les ombres virtuelles sont coupées** (`r.Shadow.Virtual.Enable=0`), à cause de plantages de la carte graphique au lancement. Ne les remettez pas sans rejouer `Scripts/test_lancement.ps1`.
- **Pas de cible « Server ».** Unreal installé par le lanceur d'Epic ne sait pas la compiler ; le serveur est donc le jeu lancé avec `-MobaServeur -nullrhi`.
