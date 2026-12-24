# Héberger un serveur

Le serveur est le jeu lancé sans image : il ne demande pas de carte graphique, seulement un Windows 64 bits. Tous les modes peuvent se jouer en ligne.

> **Avertissement.** Le jeu est en version 0.1.0 et son serveur n'a pas été durci contre des personnes malveillantes. Un serveur est public : tout le monde peut y entrer. Installez-le de préférence sur une machine qui ne contient rien d'important. Pour jouer seulement avec ses amis, on ouvre une partie privée depuis le jeu : voir [Jouer](JOUER.md#ouvrir-sa-partie).

## Démarrer

Téléchargez [`moba-arena-serveur.exe`](https://github.com/Louisdelez/moba-arena/releases/latest/download/moba-arena-serveur.exe) et ouvrez-le : il pose le serveur à côté de lui, dans le dossier `Moba Arena Serveur`. Rouvrez-le pour mettre le serveur à jour : il ne télécharge que ce qui a changé, et ne touche ni aux réglages, ni aux mods, ni aux mondes.

À partir du dépôt, `Scripts\fabrique.ps1` puis `Scripts\distribue.ps1` le rangent dans `Distribution\Serveur` (voir [Installation](INSTALLATION.md)).

| Fichier | Effet |
|---|---|
| `Lancer le serveur.bat` | des parties qui s'enchaînent, réglées par `serveur.json` |
| `Lancer le monde survie.bat` | un monde partagé qui reste ouvert, réglé par `serveur-survie.json` |

`Start the server.bat` et `Start the survival world.bat` font la même chose, avec les messages en anglais. Chaque joueur voit le jeu dans sa propre langue.

Fermer la fenêtre arrête le serveur. En survie, le monde est alors sauvegardé. Un seul serveur par port.

## Rejoindre

Dans le jeu : page **Serveurs**, puis choisir le serveur dans la liste, ou taper son adresse IP ou son nom de domaine, par exemple `jeu.exemple.fr:7780`.

Relié au [service central](CENTRAL.md), le serveur apparaît dans la liste de tout le monde et passe par le relais : **aucun port à ouvrir**. La recherche automatique y envoie aussi des joueurs, puisqu'elle choisit dans cette même liste. C'est pareil pour les parties ouvertes depuis le jeu.

Sans service central, pour des personnes hors de chez vous :

1. autorisez le programme dans le pare-feu quand Windows le demande ;
2. sur une box, redirigez le port **UDP 7780** vers la machine ; sur une machine louée, ouvrez ce port dans son tableau de bord ;
3. donnez votre adresse internet et le port.

## Ce qu'il faut à la machine

Mesuré sur un Core i5-12400F, un serveur par ligne :

| Partie | Processeur | Mémoire | Envoi par joueur |
|---|---|---|---|
| dix joueurs, 5 contre 5 | 15 % d'un cœur | 0,5 Go | 7 Ko/s |
| cinquante joueurs, bataille royale | 22 % d'un cœur | 0,9 Go | 8 Ko/s, soit environ 3,5 Mbit/s en tout |

Au démarrage, la mémoire monte un instant jusqu'à 1 Go. Avec une seule personne ou deux, l'envoi monte à 20 Ko/s chacun : le serveur a peu de monde, il en profite.

## Réglages

```json
{
	"nom": "Mon serveur Moba Arena",
	"port": 7780,
	"cartes": ["BoisTordu", "Val", "Pont", "Cratere", "Ile", "Lice", "Nuee"],
	"par_equipe": 0,
	"terre": 0,
	"difficulte": 1,
	"depart": "auto",
	"minimum": 2,
	"attente": 45,
	"mods": []
}
```

| Clé | Rôle |
|---|---|
| `nom` | ce que les joueurs lisent dans la liste |
| `port` | 7780 par défaut |
| `cartes` | `BoisTordu` (3v3), `Val` (5v5), `Pont` (une voie), `Cratere` (Domination), `Ile` (battle royale), `Lice` (arène, 8 duos), `Nuee` (1 à 4 joueurs contre une horde), ou une carte de mod. Plusieurs cartes tournent d'une partie à l'autre |
| `par_equipe` | joueurs par équipe ; 0 : le nombre prévu par la carte. Pour `Nuee`, le nombre de places, de 1 à 4 |
| `terre` | `Nuee` seulement : 1 à 4 pour un terrain précis, 0 pour un terrain au hasard |
| `difficulte` | 0, 1 ou 2 : force des ordinateurs qui prennent les places vides |
| `depart` | `auto` : la partie part toute seule ; `hote` : la première personne arrivée décide |
| `minimum`, `attente` | personnes nécessaires, puis secondes d'attente, avant un départ automatique |
| `mods` | dossiers de `Mods` à activer ; les joueurs les reçoivent en se connectant |
| `central`, `cle_central`, `parties_auto` | lien avec le [service central](CENTRAL.md) : son adresse, la clé d'un serveur officiel, et `true` pour tenir les parties de la recherche automatique |

Pour un monde survie (`"cartes": ["Terres"]`) :

| Clé | Rôle |
|---|---|
| `monde` | nom de la sauvegarde ; un autre nom crée un autre monde |
| `graine` | un mot ou un nombre ; le même donne toujours le même monde ; vide : au hasard |
| `places` | de 1 à 50 |
| `garder_inventaire` | `true` : on garde son sac en mourant |
| `foyers_proteges` | `true` : personne ne construit ni ne casse autour du foyer d'un autre |

## Sauvegarder un monde

Arrêtez le serveur, puis copiez le dossier `MobaArena\Saved\Mondes`. Chaque monde y a son sous-dossier :

| Fichier | Rôle |
|---|---|
| `monde.bin` | le monde |
| `habitants\` | un fichier par personne : sac, niveau, position |
| `comptes.txt` | les personnes que le serveur connaît ; sans lui, chacun recommence avec un nouveau personnage |
| `monde_avant.bin`, `monde_avant2.bin`, `monde_avant3.bin` | trois copies : avant la dernière ouverture, un jour au moins, une semaine au moins |
| `verrou` | empêche deux jeux d'ouvrir le même monde |

Si `monde.bin` est abîmé, le jeu reprend la copie lisible la plus récente et le dit. Si aucune ne se lit, le monde ne s'ouvre pas et rien n'est effacé.

## Comment ça marche

Le serveur calcule toute la partie. Les clients envoient des ordres et affichent un *miroir* : des unités placées d'après les images reçues, 60 fois par seconde jusqu'à 12 joueurs et 30 fois au-delà. Le serveur n'envoie que ce que l'équipe peut voir, et rafraîchit moins souvent ce qui est loin. Le champion de chaque joueur lui obéit tout de suite ; si le serveur en décide autrement, sa position se corrige en douceur.

Un joueur et le serveur doivent avoir **la même version du jeu** : sinon, l'entrée est refusée avec un message clair. Le plan d'origine est dans [Art/PLAN_EN_LIGNE.md](../Art/PLAN_EN_LIGNE.md), et les choix faits pour la fluidité dans [Performance](PERFORMANCE.md).
