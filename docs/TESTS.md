# Tester

Le jeu sait se lancer seul, jouer, prendre des captures et se fermer. Les résultats sont dans `Saved\Tests\<nom>`. Ces scripts demandent les graphismes du jeu (voir [Installation](INSTALLATION.md)).

## Les scripts

| Script | Ce qu'il vérifie |
|---|---|
| `Scripts\test_game.ps1` | une partie, avec captures à des moments choisis |
| `Scripts\test_input.ps1` | l'interface, avec des clics et des touches envoyés à la fenêtre du jeu |
| `Scripts\test_lancement.ps1` | des lancements en série, pour compter les plantages |
| `Scripts\test_reseau.ps1` | un serveur et plusieurs joueurs automatiques sur la même machine |
| `Scripts\simule.ps1`, `equilibrage.ps1` | des parties jouées par l'ordinateur sans image, pour l'équilibrage |
| `Scripts\captures.ps1` | refait les captures du jeu |

```powershell
.\Scripts\test_game.ps1 -Name essai -Hero 4 -Shots "20+30" -Play -Carte Val
.\Scripts\test_reseau.ps1 -Name reseau -Carte BoisTordu -Joueurs 2 -Duree 60
.\Scripts\test_lancement.ps1 -Fois 10
```

## Options utiles de la ligne de commande

À passer au jeu, ou par `-Extra` avec `test_game.ps1`.

| Option | Effet |
|---|---|
| `-MobaHero=N` | numéro du champion |
| `-MobaAutoPlay` | l'ordinateur joue à votre place |
| `-MobaShots=20+30` | captures à ces secondes |
| `-MobaSpeed=N`, `-MobaEnd=N` | vitesse du jeu, et seconde de fin |
| `-MobaVitrine` | tous les sorts, côte à côte |
| `-MobaBetes=…`, `-MobaPets=…`, `-MobaSbires` | défilé des créatures, des invocations, des sbires |
| `-MobaCamp=0` à `3` | combat contre un camp de la jungle |
| `-MobaEssaiTerres` | une partie de survie jouée pas à pas, qui dit ce qui marche |
| `-MobaVisite="…"` | visite guidée du mode survie, pour les captures |
| `-MobaServeur`, `-MobaConfig=…`, `-MobaPort=…` | lance un serveur |
| `-MobaRejoint=adresse:port` | rejoint un serveur au lancement |

## Pièges connus

- **Un ou deux jeux affichés à la fois, pas plus.** Un jeu occupe à lui seul une grande partie de la mémoire vidéo ; à plusieurs, les saccades et les textures floues ne veulent plus rien dire.
- **Mesurer la fluidité seul**, sans autre jeu ouvert.
- **Vérifier la date du journal** : `Saved\Tests\<nom>` garde celui de l'essai précédent.
- Une capture d'écran bloque le jeu une demi-seconde : l'image lente à cet instant n'est pas un défaut.
