# Héberger un serveur

Le serveur est le jeu lancé sans image : il ne demande pas de carte graphique, seulement un Windows 64 bits. Tous les modes peuvent se jouer en ligne.

> **Avertissement.** Le jeu est en version 0.1.0 et son serveur n'a pas été durci contre des personnes malveillantes. Réservez-le à des gens de confiance, avec un mot de passe, et évitez de l'annoncer publiquement. Le mot de passe apparaît en clair dans le journal du serveur : n'y mettez pas un mot de passe que vous utilisez ailleurs.

## Démarrer

Le dossier `Distribution\Serveur` est produit par `Scripts\fabrique.ps1` puis `Scripts\distribue.ps1` (voir [Installation](INSTALLATION.md)).

| Fichier | Effet |
|---|---|
| `Lancer le serveur.bat` | des parties qui s'enchaînent, réglées par `serveur.json` |
| `Lancer le monde survie.bat` | un monde partagé qui reste ouvert, réglé par `serveur-survie.json` |

Fermer la fenêtre arrête le serveur. En survie, le monde est alors sauvegardé. Un seul serveur par port.

## Rejoindre

Dans le jeu : **Jouer**, **En ligne**, puis choisir le serveur dans la liste (même réseau) ou taper son adresse, par exemple `203.0.113.20:7780`.

Pour des personnes hors de chez vous :

1. autorisez le programme dans le pare-feu quand Windows le demande ;
2. sur une box, redirigez le port **UDP 7780** vers la machine ; sur une machine louée, ouvrez ce port dans son tableau de bord ;
3. donnez votre adresse internet et le port.

## Réglages

```json
{
	"nom": "Mon serveur Moba Arena",
	"mot_de_passe": "",
	"port": 7780,
	"cartes": ["BoisTordu", "Val", "Pont", "Cratere", "Ile"],
	"par_equipe": 0,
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
| `mot_de_passe` | vide : tout le monde peut entrer. Les caractères `"` et `\` ne sont pas acceptés |
| `port` | 7780 par défaut |
| `cartes` | `BoisTordu` (3v3), `Val` (5v5), `Pont` (une voie), `Cratere` (Domination), `Ile` (battle royale), ou une carte de mod. Plusieurs cartes tournent d'une partie à l'autre |
| `par_equipe` | joueurs par équipe ; 0 : le nombre prévu par la carte |
| `difficulte` | 0, 1 ou 2 : force des ordinateurs qui prennent les places vides |
| `depart` | `auto` : la partie part toute seule ; `hote` : la première personne arrivée décide |
| `minimum`, `attente` | personnes nécessaires, puis secondes d'attente, avant un départ automatique |
| `mods` | dossiers de `Mods` à activer ; les joueurs les reçoivent en se connectant |

Pour un monde survie (`"cartes": ["Terres"]`) :

| Clé | Rôle |
|---|---|
| `monde` | nom de la sauvegarde ; un autre nom crée un autre monde |
| `graine` | un mot ou un nombre ; le même donne toujours le même monde ; vide : au hasard |
| `places` | de 1 à 50 |
| `garder_inventaire` | `true` : on garde son sac en mourant |
| `foyers_proteges` | `true` : personne ne construit ni ne casse autour du foyer d'un autre |

## Sauvegarder un monde

Arrêtez le serveur, puis copiez le dossier `MobaArena\Saved\Mondes`. Faites-le régulièrement : à ce stade du projet, une sauvegarde peut encore se perdre.

## Comment ça marche

Le serveur calcule toute la partie. Les clients envoient des ordres et affichent un *miroir* : des unités placées d'après les images reçues, 30 fois par seconde. Le serveur n'envoie que ce que l'équipe peut voir. Le détail est dans [Art/PLAN_EN_LIGNE.md](../Art/PLAN_EN_LIGNE.md).
