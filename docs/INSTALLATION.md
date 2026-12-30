# Installation

Ce guide explique comment ouvrir et compiler le projet à partir du dépôt. Pour seulement jouer, voir [Jouer](JOUER.md#installer-le-jeu).

> **À lire d'abord.** Le dépôt contient tout le code, les scripts de fabrication, les données, les cartes et les matières. Il ne contient **pas** les modèles, textures, animations et sons compilés (17 Go, à télécharger dans les [Releases](https://github.com/Louisdelez/moba-arena/releases)), ni les mannequins d'Epic Games (à copier depuis Unreal). Le code se compile sans eux, mais le jeu ne peut pas s'afficher tant qu'ils manquent. Voir [Ce qui n'est pas dans le dépôt](#ce-qui-nest-pas-dans-le-dépôt).

## Ce qu'il faut

| Outil | Version utilisée | À quoi il sert |
|---|---|---|
| Windows | 64 bits | seul système visé pour l'instant |
| Unreal Engine | 5.9, installé par l'Epic Games Launcher | le moteur |
| Visual Studio | une version acceptée par Unreal 5.9, avec « Développement de jeux en C++ » | compiler le C++ |
| Blender | 5.3 | refaire les graphismes (facultatif) |
| Go | 1.27 | compiler le [service central](CENTRAL.md) : comptes, amis, recherche de parties |
| PostgreSQL | 14 ou plus récent | la base du service ; il suffit que son dossier existe, le service s'occupe du reste |
| Carte graphique | compatible DirectX 12, Shader Model 6 | jouer |
| Place libre | environ 16 Go à télécharger, puis 17 Go une fois décompressés | les graphismes et les sons |

Repère de performance : sur une RTX 3060 et un Core i5-12400F, en 1920 × 1080 et qualité Haute (celle par défaut), la carte 5 contre 5 tourne à environ 250 images par seconde et utilise un peu moins de 5 Go de mémoire vidéo. Les autres modes sont dans [Performance](PERFORMANCE.md).

## 1. Récupérer le projet

Clonez le dépôt dans un dossier de votre choix. Tous les chemins de cette documentation partent de ce dossier.

## 2. Adapter les chemins

Les lanceurs et les scripts ont été écrits pour une machine précise. Remplacez ces chemins par les vôtres :

| Chemin écrit en dur | Ce que c'est | Où le chercher |
|---|---|---|
| `D:\Programmes\UE_5.9` | Unreal Engine | les `.bat` à la racine, `Scripts\*.ps1` |
| `D:\Programmes\Blender` | Blender | `Ouvrir Blender.bat`, `Art\*.ps1`, `Scripts\*.ps1`, `Scripts\objets.py` |
| `D:\Programmes\PostgreSQL`, `D:\Programmes\go` | PostgreSQL et Go | `Central\local.go` (ou la variable `MOBA_PG`), `Scripts\central.ps1` |
| `D:\Programmes\ArtCraft` | TextureCraft, pour la finition des champions | `Art\finition.py` |
| `E:\Moba Arena` | le dossier du projet | `Scripts\simule.ps1`, `Scripts\betes.ps1`, `Scripts\equilibrage.py`, `Art\betes_val.py`, `Art\betes2_rig.py`, `Art\betes3_rig.py` |

## 3. Ajouter ce qui manque

### Les mannequins d'Epic Games

Les champions utilisent le squelette et les animations des mannequins fournis avec Unreal. Leur licence n'autorise pas à les publier ici, mais ils sont déjà dans votre dossier d'Unreal 5.9. Depuis le dossier du projet, en adaptant le chemin d'Unreal :

```powershell
New-Item -ItemType Directory -Force Content\Characters
Copy-Item "D:\Programmes\UE_5.9\Templates\TemplateResources\High\Characters\Content\Mannequins" Content\Characters -Recurse
```

Vérifiez ensuite la présence de `Content\Characters\Mannequins\Anims\Unarmed\ABP_Unarmed.uasset`. Si le dossier manque dans votre installation, créez un projet à partir du modèle **Third Person** et copiez son dossier `Content\Characters\Mannequins`.

### Les graphismes du jeu

Ils sont, avec les sons, dans la Release [Graphismes du 30 décembre 2026](https://github.com/Louisdelez/moba-arena/releases/tag/graphismes-2026-12-30), en plusieurs archives. Il les faut toutes :

| Archive | Contenu |
|---|---|
| `graphismes-images-1.zip` et suivantes | textures des champions, créatures et décors (`Content\Moba\Art`) |
| `graphismes-modeles-1.zip` et suivantes | modèles 3D (`Content\Moba\Meshes`) |
| `graphismes-creatures-et-interface.zip` | créatures animées, icônes et portraits (`Content\Moba\Betes` et `Textures`) |
| `graphismes-batiments-et-sons.zip` | bâtiments ouverts de l'Île, bruitages, musiques et voix (`Content\Moba\Bati` et `Audio`) |

Décompressez-les **à la racine du projet**, là où se trouve `MobaArena.uproject` : les fichiers se rangent seuls au bon endroit. Avec [GitHub CLI](https://cli.github.com), depuis le dossier du projet :

```powershell
gh release download graphismes-2026-12-30 -R Louisdelez/moba-arena -D Saved\Graphismes
Get-ChildItem Saved\Graphismes\*.zip | ForEach-Object { tar -xf $_.FullName }
```

Le fichier `SHA256SUMS.txt` donne l'empreinte de chaque archive, pour vérifier le téléchargement avec `Get-FileHash`. Une fois tout décompressé, `Saved\Graphismes` peut être supprimé.

Ces graphismes correspondent au code publié le même jour. On peut aussi les refaire avec les scripts de [l'atelier](ATELIER.md), en comptant de longues heures de calcul ; cette reconstruction complète n'a pas encore été essayée d'un bout à l'autre.

### Les corps de base

Seulement pour refaire des champions : téléchargez le paquet **Human Base Meshes** (v1.4.1, licence CC0) sur le site de Blender, et décompressez-le dans `Art\base_blender\pack`.

## 4. Compiler et lancer

| Fichier | Effet |
|---|---|
| `Compiler.bat` | compile le C++ (éditeur Unreal fermé) |
| `Ouvrir dans Unreal.bat` | ouvre le projet dans l'éditeur |
| `Jouer.bat` | lance le jeu en plein écran, sans fabriquer d'exécutable |

Le jeu demande un compte. Fabriquez le service une fois :

```powershell
.\Scripts\central.ps1 -SansLinux
```

Le jeu le lance ensuite tout seul, et garde les comptes sur ce PC. Voir [Service central](CENTRAL.md) pour un service commun à plusieurs joueurs.

## 5. Fabriquer une version à distribuer

```powershell
.\Scripts\fabrique.ps1     # version autonome dans Saved\Fabrique, puis un essai de ses huit cartes
.\Scripts\distribue.ps1    # range deux dossiers prêts à donner : Distribution\Jeu et Distribution\Serveur
```

Le jeu y est en version finale (*Shipping*) : il garde ses réglages dans `%LOCALAPPDATA%\MobaArena`. Le serveur reste en version *Development*, qui montre sa fenêtre et son journal.

Fermez le jeu et Unreal avant de lancer la fabrication. Une fois fini, vérifiez que le dossier `Content\Moba\Donnees` est bien présent dans la version fabriquée : sans lui, la bataille royale ne démarre pas.

### La publier

```powershell
.\Scripts\publie.ps1 -Version 0.3.0 -Avant 0.2.0            # prépare dans Saved\Publication, sans rien envoyer
.\Scripts\publie.ps1 -Version 0.3.0 -Envoie                  # envoie dans un brouillon sur GitHub
.\Scripts\publie.ps1 -Version 0.3.0 -Ouvre                   # rend la version publique
```

Le jeu et le serveur sont coupés en morceaux d'environ 1 Mo (`Scripts\decoupe`), réunis dans des paquets que GitHub accepte. Epicube Hub voit la nouvelle version tout seul et ne télécharge que les morceaux absents du disque ; `moba-arena-serveur.exe` fait de même pour le serveur. Une version se sert des paquets des précédentes : **ne supprimez jamais une ancienne version de GitHub**. Les nouveautés s'écrivent dans `Scripts\distribution\notes\<version>.md`, en texte simple : Epicube Hub les montre telles quelles. Quand le réseau du jeu change, le numéro `FMobaPrise::Version` monte : les deux versions ne peuvent plus jouer ensemble, et le serveur se publie en même temps que le jeu.

## Ce qui n'est pas dans le dépôt

| Élément | Raison | Comment l'obtenir |
|---|---|---|
| `Content\Characters` | contenu d'Epic Games, non redistribuable ici | dossier d'Unreal 5.9 ([voir plus haut](#les-mannequins-depic-games)) |
| `Content\Moba\Art`, `Meshes`, `Betes`, `Textures`, `Bati`, `Audio` | 17 Go, trop lourd pour git | [Releases](https://github.com/Louisdelez/moba-arena/releases), ou scripts de l'atelier |
| `Art\base_blender` | téléchargeable à la source | site de Blender (CC0) |
| `Art\affiches\avant`, `apres` | images de travail, 250 Mo | `Scripts\affiches.ps1` |
| `Binaries`, `Intermediate`, `Saved`, `DerivedDataCache` | refaits par Unreal | compilation |
