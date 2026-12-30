# Crédits et licences

## Le projet

Le code, les scripts, les données, les textes et les images originales de ce dépôt sont sous [licence MIT](../LICENSE), tout comme les graphismes publiés dans les [Releases](https://github.com/Louisdelez/moba-arena/releases).

## Éléments de tiers présents dans le dépôt

| Élément | Où | Licence |
|---|---|---|
| Roboto (Bold, Bold Condensed, Medium), Christian Robertson, Google | `Content/Moba/Polices/Roboto-*.ttf` | [Apache 2.0](https://www.apache.org/licenses/LICENSE-2.0) |

La police `BoisTordu.ttf` est dessinée par `Art/police.py` et fait partie du projet.

## Éléments de tiers nécessaires, mais absents du dépôt

| Élément | Usage | Licence |
|---|---|---|
| [Unreal Engine](https://www.unrealengine.com/eula) 5.9 | moteur | contrat de licence d'Epic Games |
| Mannequins d'Epic Games (modèle Third Person) | squelette et animations des champions | contrat de licence d'Epic Games |
| Human Base Meshes, Blender Studio | corps de départ des champions ; les modèles des Releases en dérivent | CC0 |

La licence MIT de ce dépôt ne s'applique pas à ces éléments. Une version fabriquée du jeu reste soumise au contrat d'Epic Games.

## Comment les images ont été faites

- Les modèles, textures et décors sont calculés par les scripts Python de `Art`, dans Blender.
- Depuis la fin décembre 2026, les modèles 3D sont affinés ou redessinés sur la machine de l'auteur. Les scripts de `Art` donnent la forme, les squelettes et les mouvements. La peinture vient de dessins faits par [FLUX 3 Klein](https://huggingface.co/black-forest-labs/flux-3-image-klein) (Black Forest Labs, FLUX Kommunity License 1.0), guidés par les rendus du jeu puis corrigés par script. Les corps des champions, les créatures et quelques statues sont mis en volume par [Pixal3D](https://huggingface.co/TencentARC/Pixal3D) (MIT).
- Les bâtiments de l'île sont dessinés comme par un architecte, avec plans et étages, dans Blender et [Bonsai](https://bonsaibim.org/).
- Les affiches et portraits des champions ont d'abord été peints par le générateur d'images de ChatGPT, à partir de rendus 3D du jeu et des consignes de `Art/affiches`. Fin décembre 2026, FLUX 3 Klein les a repeints, ainsi que l'écran d'accueil et les petites cartes, sur la machine de l'auteur.
- Les icônes, runes, rangs, emblèmes, titres et cartes des modes sont dessinés sur la machine de l'auteur par [Ming-Image-0.2](https://huggingface.co/inclusionAI/Ming-Image-0.2-Design) (inclusionAI, MIT), puis mis au format du jeu par script. Quelques outils partent d'une silhouette faite par script et peinte par FLUX 3 Klein.

## Comment les sons ont été faits

Tout est calculé sur la machine de l'auteur, avec des modèles libres. Aucune banque de sons, aucune voix enregistrée.

- Bruitages et ambiances : [MOSS-SoundEffect 2.0](https://huggingface.co/OpenMOSS-Team/MOSS-SoundEffect-v2.0), Apache 2.0.
- Voix des champions et de l'annonceur : [Qwen3-TTS](https://huggingface.co/Qwen), Apache 2.0. Chaque voix est inventée à partir d'une description ; aucune n'imite une personne.
- Musiques : [ACE-Step 1.5](https://github.com/ace-step/ACE-Step-1.5), MIT.

## Marques

Moba Arena est un projet indépendant. Il n'est ni affilié à Riot Games, Epic Games, Blizzard, Mojang ou Stunlock Studios, ni approuvé par eux. League of Legends, Valorant, Diablo, Minecraft et Battlerite sont cités dans les documents de travail comme références ; ces marques appartiennent à leurs propriétaires. Aucun fichier de ces jeux n'est présent dans le dépôt.
