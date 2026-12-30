# Moba Arena

**Un MOBA de fantasy sombre sous Unreal Engine 5.9 : 90 champions, huit modes de jeu, un serveur à installer soi-même et des mods sans programmation.**

![L'accueil du jeu](docs/images/accueil.jpg)

Il y a mille ans, la nuit est tombée sur une forêt et ne s'est jamais relevée. Au-dessus d'elle dort la Tisseuse, une araignée géante dont les fils relient tous les royaumes. Celui qui tient le Bois-sans-Aube décide où mènent les fils : tout le monde y envoie donc quelqu'un.

**[Le site](https://moba-arena.epicube.ch)** · **[Télécharger le jeu](https://github.com/Louisdelez/epicube-hub/releases/latest/download/epicube-hub-windows-x86_64-setup.exe)** (par Epicube Hub, le launcher) · **[Télécharger le serveur](https://github.com/Louisdelez/moba-arena/releases/latest/download/moba-arena-serveur.exe)**

> **État du projet : version 0.2.0, en développement.** Le dépôt contient le code, les scripts, les données et les cartes. Les modèles, les textures et les sons (17 Go) se téléchargent à part, dans les [Releases](https://github.com/Louisdelez/moba-arena/releases), et les mannequins d'Epic Games se copient depuis Unreal : [l'installation](docs/INSTALLATION.md) explique tout.

## Les modes

| | |
|---|---|
| ![Combat dans le Bois-sans-Aube](docs/images/bois-combat.jpg) **Le Bois-sans-Aube** : 3 contre 3, deux voies, une jungle | ![Le Val d'Orsombre](docs/images/val.jpg) **Le Val d'Orsombre** : 5 contre 5, trois voies |
| ![Le Pont de Givrenuit](docs/images/pont.jpg) **Le Pont de Givrenuit** : une seule voie, du duel au 5 contre 5 | ![Le Cratère de Verival](docs/images/cratere.jpg) **Le Cratère de Verival** : domination, cinq tours à tenir |
| ![L'Île Recousue](docs/images/ile.jpg) **L'Île Recousue** : battle royale à 50 | ![Les Terres Décousues](docs/images/terres.jpg) **Les Terres Décousues** : survie dans un monde généré par une graine |
| ![La Lice des Huit Fils](docs/images/lice.jpg) **La Lice des Huit Fils** : arène à huit duos | ![Le choix de la carte](docs/images/cartes.jpg) **La Nuée** : 1 à 4 joueurs contre une horde |

## Ce qu'il y a dedans

- **90 champions** aux origines et aux silhouettes différentes, chacun avec un passif, quatre sorts et une histoire
- **214 objets**, des voies de runes à combiner et 20 sorts d'invocateur
- **Un compte** avec amis, messages, niveau sans fin, maîtrise des champions et honneur
- **Une recherche de parties automatique** : partie rapide, draft avec bannissements, et classée, de Fer à Challenger
- **Des parties hébergées sans ouvrir de port**, sur la machine d'un joueur ou sur un serveur dédié qui tourne sans carte graphique
- **En français et en anglais**, au choix dans les réglages
- **Des mods** pour ajouter champions, objets, runes, monstres, cartes et modes, avec un éditeur de texte et des images
- **Un atelier en Python** : modèles, textures, icônes et animations sont fabriqués par des scripts dans Blender

![Quelques champions](docs/images/champions.jpg)

## Jouer

1. Installez [Epicube Hub](https://github.com/Louisdelez/epicube-hub/releases/latest/download/epicube-hub-windows-x86_64-setup.exe) et connectez-vous, ou créez votre compte.
2. Dans la **Boutique**, ouvrez Moba Arena et cliquez sur **Installer**. Les mises à jour ne téléchargent ensuite que ce qui change.

Le compte est le même dans le jeu, dans Epicube Hub et sur [le site](https://moba-arena.epicube.ch).

## Compiler

Il faut Windows 64 bits, Unreal Engine 5.9 et Visual Studio avec les outils C++ pour le jeu.

1. Clonez le dépôt.
2. Téléchargez [les graphismes](https://github.com/Louisdelez/moba-arena/releases) et décompressez-les dans le dossier du projet.
3. Suivez [le guide d'installation](docs/INSTALLATION.md) pour copier les mannequins d'Epic et adapter les chemins.
4. Lancez `Compiler.bat`, puis `Jouer.bat`.

## Documentation

| Page | Pour |
|---|---|
| [Installation](docs/INSTALLATION.md) | ouvrir, compiler et fabriquer le jeu |
| [Jouer](docs/JOUER.md) | les modes et les commandes |
| [Champions](docs/CHAMPIONS.md) | les 90 champions |
| [Serveur](docs/SERVEUR.md) | héberger des parties ou un monde survie |
| [Service central](docs/CENTRAL.md) | comptes, recherche de parties, relais : sur ce PC ou sur une petite machine louée |
| [Mods](docs/MODS.md) | créer et partager un mod |
| [Architecture](docs/ARCHITECTURE.md) | comprendre le code |
| [Atelier](docs/ATELIER.md) | fabriquer les graphismes |
| [Les sons](docs/SONS.md) | bruitages, musiques et voix : la liste, la fabrication, le branchement |
| [Performance](docs/PERFORMANCE.md) | images par seconde, délai, serveur : les mesures et les choix |
| [Tests](docs/TESTS.md) | essais automatiques |
| [Crédits](docs/CREDITS.md) | licences et éléments de tiers |

## Contribuer

Les retours et les corrections sont bienvenus dans les *issues* et les *pull requests*. Trois usages à respecter :

- le code, les commentaires et les textes sont en français, et chaque texte affiché a son anglais dans `Content/Moba/Donnees/langues/en.txt` ;
- les fichiers `*Table.inl` sont écrits par des scripts : modifiez la source Python, jamais le résultat ;
- pas de contenu repris d'un autre jeu, ni de pack de ressources.

## English summary

To play, install [Epicube Hub](https://github.com/Louisdelez/epicube-hub/releases/latest/download/epicube-hub-windows-x86_64-setup.exe), then install Moba Arena from its store (**Boutique**). Website: [moba-arena.epicube.ch](https://moba-arena.epicube.ch/en/).

Moba Arena is a dark-fantasy MOBA built with Unreal Engine 5.9 (C++). It features 90 champions, eight game modes (3v3, 5v5, single lane, domination, 50-player battle royale, open-world survival, 2v2 arena and horde), accounts with friends, matchmaking, draft and ranked play, player-hosted matches through a relay, a self-hosted dedicated server and code-free modding. Art is generated by Python scripts running in Blender. The repository ships source code, scripts, data and maps. Compiled art assets (11 GB) are attached to the [Releases](https://github.com/Louisdelez/moba-arena/releases): extract them into the project folder. Epic's mannequins cannot be redistributed here, but they ship with Unreal Engine 5.9 and only need to be copied over (see the [installation guide](docs/INSTALLATION.md)). The game is available in English and French; code comments and documentation are in French.

## Licence

[MIT](LICENSE). Les éléments de tiers gardent leur propre licence : voir [les crédits](docs/CREDITS.md).

Moba Arena est un projet indépendant, sans lien avec Riot Games ni Epic Games.
