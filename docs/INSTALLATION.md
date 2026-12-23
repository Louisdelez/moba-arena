# Installation

Ce guide explique comment ouvrir et compiler le projet à partir du dépôt.

> **À lire d'abord.** Le dépôt contient tout le code, les scripts de fabrication, les données, les cartes et les matières. Il ne contient **pas** les modèles, textures et animations compilés (environ 11 Go), ni les mannequins d'Epic Games. Le code se compile sans eux, mais le jeu ne peut pas s'afficher tant qu'ils manquent. Voir [Ce qui n'est pas dans le dépôt](#ce-qui-nest-pas-dans-le-dépôt).

## Ce qu'il faut

| Outil | Version utilisée | À quoi il sert |
|---|---|---|
| Windows | 64 bits | seul système visé pour l'instant |
| Unreal Engine | 5.9, installé par l'Epic Games Launcher | le moteur |
| Visual Studio | une version acceptée par Unreal 5.9, avec « Développement de jeux en C++ » | compiler le C++ |
| Blender | 5.3 | refaire les graphismes (facultatif) |
| Carte graphique | compatible DirectX 12, Shader Model 6 | jouer |

Repère de performance : sur une RTX 3060, en 1920 × 1080 et qualité Ultra, la carte 5 contre 5 tourne autour de 65 images par seconde. Le jeu utilise alors environ 8 Go de mémoire vidéo.

## 1. Récupérer le projet

Clonez le dépôt dans un dossier de votre choix. Tous les chemins de cette documentation partent de ce dossier.

## 2. Adapter les chemins

Les lanceurs et les scripts ont été écrits pour une machine précise. Remplacez ces chemins par les vôtres :

| Chemin écrit en dur | Ce que c'est | Où le chercher |
|---|---|---|
| `D:\Programmes\UE_5.9` | Unreal Engine | les `.bat` à la racine, `Scripts\*.ps1` |
| `D:\Programmes\Blender` | Blender | `Ouvrir Blender.bat`, `Art\*.ps1`, `Scripts\*.ps1`, `Scripts\objets.py` |
| `D:\Programmes\ArtCraft` | TextureCraft, pour la finition des champions | `Art\finition.py` |
| `E:\Moba Arena` | le dossier du projet | `Scripts\simule.ps1`, `Scripts\betes.ps1`, `Scripts\equilibrage.py`, `Art\betes_val.py`, `Art\betes2_rig.py`, `Art\betes3_rig.py` |

## 3. Ajouter ce qui manque

### Les mannequins d'Epic Games

Les champions utilisent le squelette et les animations des mannequins fournis avec Unreal. Leur licence n'autorise pas à les publier ici, mais ils sont gratuits avec le moteur :

1. Dans Unreal 5.9, créez un projet à partir du modèle **Third Person**.
2. Copiez son dossier `Content\Characters\Mannequins` dans `Content\Characters\Mannequins` de ce projet.
3. Vérifiez la présence de `Anims\Unarmed\ABP_Unarmed.uasset` et de `Meshes\SK_Mannequin.uasset`.

### Les graphismes du jeu

Les dossiers `Art`, `Meshes`, `Betes` et `Textures` de `Content\Moba` sont produits par les scripts de [l'atelier](ATELIER.md). Compter de longues heures de calcul pour tout refaire. Cette reconstruction complète depuis un dépôt vide n'a pas encore été essayée d'un bout à l'autre.

### Les corps de base

Seulement pour refaire des champions : téléchargez le paquet **Human Base Meshes** (v1.4.1, licence CC0) sur le site de Blender, et décompressez-le dans `Art\base_blender\pack`.

## 4. Compiler et lancer

| Fichier | Effet |
|---|---|
| `Compiler.bat` | compile le C++ (éditeur Unreal fermé) |
| `Ouvrir dans Unreal.bat` | ouvre le projet dans l'éditeur |
| `Jouer.bat` | lance le jeu en plein écran, sans fabriquer d'exécutable |

## 5. Fabriquer une version à distribuer

```powershell
.\Scripts\fabrique.ps1     # exécutable autonome dans Saved\Fabrique
.\Scripts\distribue.ps1    # range deux dossiers prêts à donner : Distribution\Jeu et Distribution\Serveur
```

Fermez le jeu et Unreal avant de lancer la fabrication. Une fois fini, vérifiez que le dossier `Content\Moba\Donnees` est bien présent dans la version fabriquée : sans lui, la bataille royale ne démarre pas.

## Ce qui n'est pas dans le dépôt

| Élément | Raison | Comment l'obtenir |
|---|---|---|
| `Content\Characters` | contenu d'Epic Games, non redistribuable ici | modèle Third Person d'Unreal |
| `Content\Moba\Art`, `Meshes`, `Betes`, `Textures` | environ 11 Go | scripts de l'atelier |
| `Art\base_blender` | téléchargeable à la source | site de Blender (CC0) |
| `Art\affiches\avant`, `apres` | images de travail, 250 Mo | `Scripts\affiches.ps1` |
| `Binaries`, `Intermediate`, `Saved`, `DerivedDataCache` | refaits par Unreal | compilation |
