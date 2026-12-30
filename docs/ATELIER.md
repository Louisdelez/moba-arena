# L'atelier : fabriquer les graphismes

Les modèles, les textures, les icônes et les animations du jeu sont écrits en Python. Blender les calcule, puis Unreal les importe. Les bruitages, les musiques et les voix ont leur propre chaîne : voir [Les sons](SONS.md).

```mermaid
flowchart LR
    A["Art/*.py"] -->|Blender| B["Saved/Art"]
    B -->|"Scripts/art_import.py, rig_import.py"| C["Content/Moba"]
    D["Scripts/champions.py, objets.py, terres.py"] --> E["Tables C++ .inl"]
    E -->|compilation| F["Le jeu"]
    C --> F
```

## Lancer Blender

Toujours passer par les lanceurs : ils limitent le nombre de Blender ouverts en même temps et rangent les journaux dans `Saved\Art`.

```powershell
.\Art\pool.ps1 -Max 2 'decor:nexus' 'nature:falaise0'    # script:travail, plusieurs à la suite
.\Art\run.ps1 nature "arbreA arbreB" "plantes"            # un script, plusieurs groupes de travaux
```

## Les fichiers de `Art`

| Fichiers | Ce qu'ils fabriquent |
|---|---|
| `h_<nom>.py`, `heros4.py` | un champion par fichier : corps, tenue, arme |
| `sorts_<nom>.py`, `icones*.py`, `runes_icones*.py` | icônes de sorts, d'objets et de runes |
| `anatomie.py`, `visages.py`, `bd.py`, `peintre.py`, `armes.py` | outils communs : corps, visages, peinture, armes |
| `betes*.py`, `monstres_val.py`, `compagnons.py`, `squelette.py` | créatures, squelettes et animations |
| `kit_*.py`, `decor*.py`, `nature.py`, `foret.py`, `caverne.py` | décors |
| `terrain.py`, `ground.py`, `dallage.py`, `tiles.py` | relief et sols |
| `cadres.py`, `client.py`, `hud.py`, `ui.py`, `police.py` | interface et police du jeu |
| `tableaux.py`, `affiches/` | illustrations des champions |
| `curseurs_combat.py` | les curseurs de combat : l'épée et ses variantes |
| `bande-annonce/` | la bande-annonce : découpage, prises de vue dans le jeu, montage |

Depuis le 29 décembre 2026, les icônes, les cadres et les illustrations du jeu viennent d'une autre chaîne (voir [Crédits](CREDITS.md)). Relancer les scripts des lignes « icônes », « interface » et « illustrations » remettrait les anciennes images dans `Saved\Art`, et `ui.py curseurs` les anciens curseurs.

## Fabriquer un champion

La méthode complète et les règles de qualité sont dans [GUIDE_ATELIERS.md](../Art/GUIDE_ATELIERS.md). En bref, pour un champion numéro `N` :

```powershell
.\Art\pool.ps1 -Max 2 'h_<nom>:croquis<N>'                             # croquis, quelques secondes
$env:MOBA_RES='2048'; .\Art\pool.ps1 -Max 2 'h_<nom>:champion<N>'      # essai peint
$env:MOBA_RES='4096'; .\Art\pool.ps1 -Max 2 'h_<nom>:champion<N>'      # version finale
.\Art\pool.ps1 -Max 2 'finition:<N>'                                   # usure et coups de pinceau (TextureCraft)
```

Les images de contrôle sont dans `Saved\Art\preview`.

## Importer dans Unreal

```powershell
.\Scripts\import_nouveau.ps1 -Liste                                                    # montre ce qui est nouveau
.\Scripts\import_nouveau.ps1                                                           # l'importe
.\Scripts\run_unreal.ps1 -Module art_import -Steps tex -Only 'T_UI_'                   # une partie seulement
.\Scripts\run_unreal.ps1 -Module rig_import -Steps 'x' -Only 'Nom'                     # une créature et son squelette
.\Scripts\run_unreal.ps1 -Module bati_import -Steps 'images,matiere,modeles'          # les bâtiments, qui partagent une seule matière
```

Jamais pendant qu'un jeu tourne : les images chargées sont verrouillées et ne s'enregistrent pas.

## Fabriquer une carte

1. Le plan est écrit dans `Scripts/plans/<carte>.py` (`Scripts/layout.py` pour le Bois-sans-Aube).
2. `Art/terrain.py` en tire le relief, le sol et la mini-carte.
3. `Art/decor_carte.py` pose le décor.
4. `Scripts/importe_carte.ps1 -Carte Val` importe le tout et assemble le niveau.

### Les bâtiments où l'on entre

Sur l'Île Recousue, chaque bâtiment est fait de trois modèles : `SM_B_<Nom>_Bas` (les murs, coupés à 94 cm), `_Haut` (le reste des murs, les étages et le toit, qui s'effacent) et `_Dedans` (le rez-de-chaussée meublé).

- `Art/batis_ouverts.json` donne leurs plans : murs, meubles, portes, pièces, places du butin.
- `Scripts/plans/ile.py` les pose (fonction `quartier`) : chacun glisse un peu s'il gêne une route ou une rue.
- `Art/terrain.py` aplanit le sol dessous, `Art/decor_carte.py` écrit `batis.txt` et ajoute leurs murs à la grille de la vue.
- Le contrôle, sans images : `Scripts\test_game.ps1 -Carte Ile -NoRender -Speed 6 -Extra '-MobaVisiteBati=marche:0/1'`. Un champion va dans chaque pièce et devant chaque caisse ; le journal finit par `BATI TERMINE`.

#### Quand le toit s'efface

Les règles viennent d'autres jeux vus de dessus, lues dans leur code quand il est public (décembre 2026).

| Chez nous (`MobaBati.cpp`) | D'où ça vient |
|---|---|
| Le toit part **avant** la porte : à 250 cm, si aucun mur ne cache l'intérieur | [survev](https://github.com/leia-uwu/survev) (surviv.io) et [Suroi](https://github.com/HasangerGames/suroi) lancent des rayons du joueur vers l'intérieur ; jusqu'à 5,5 et 9 fois son rayon (chez nous, 6 fois) |
| Tout le haut du bâtiment part **d'un bloc**, en 0,2 s | Suroi : 0,2 s ; ClassicUO, survev : fondu du toit entier |
| Il revient plus lentement (0,35 s), une demi-seconde après le dernier regard | survev : 0,5 s d'attente dans ses grands bâtiments, retour deux fois plus lent |
| Il part aussi quand un champion visible va passer derrière, 0,3 s d'avance | les toits qui restent opaques sont la grande plainte des joueurs de Diablo 4, de Diablo 2 Resurrected et de Path of Exile |
| Un champion caché par les murs ne se voit pas, même toit ouvert | Project Zomboid (d'après le module PeekAView) : ouvrir un mur à l'écran ne montre rien de plus, la vue du personnage décide ; Foxhole, d'après ses joueurs : les constructions arrêtent la vue |

Le contrôle : `-MobaVisiteBati=entre:0/4` (sans images) fait entrer, sortir et tourner un champion autour de chaque bâtiment, et compte le temps passé caché : il doit rester à zéro. `entre:Donjon+Maison0`, avec images, prend cinq photos à l'approche de la porte.

## Les sols et les versions légères

```powershell
.\Scripts\run_unreal.ps1 -Module sols -Steps 'bruit,champs,matieres' -Log sols.log    # les sols de toutes les cartes
.\Scripts\run_unreal.ps1 -Module art_import -Steps 'replis' -Only 'SM_K_'             # versions légères des décors
.\Scripts\run_unreal.ps1 -Module art_import -Steps 'finesse' -Only 'T_K_'            # images ramenées à leur taille utile
```

- **Les sols** partagent une seule recette, `Scripts/sols.py`. Les grands motifs (boue, ruines, clairières, flaques) sont peints une fois pour toutes dans les images `T_Champs…`, et le grain fin vient de `T_Bruit` (`Art/bruits.py`). À relancer après un changement de relief ou de plan.
- **Les versions légères** (« replis ») sont celles que le jeu affiche aux niveaux de qualité Haute et en dessous. L'étape `replis` les refait assez fines pour qu'on ne voie pas la différence ; le modèle d'origine n'est jamais touché. Pour les feuillages et les pièces fines, la part de triangles gardée est fixée dans la table `SECOURS` de `art_import.py`.
- **La taille des images** suit celle de l'objet à l'écran : trois points par centimètre, ce que la caméra du jeu montre au plus en 4K. `Scripts/finesse.py` mesure chaque objet et écrit la table, l'import l'applique. L'étape `finesse` la passe sur ce qui est déjà dans le jeu, par familles : toutes les images d'un coup remplissent la mémoire du PC.

## Changer un nombre ou un texte

Les statistiques, les textes et les prix sont dans `Scripts/champions.py`, `champions_60.py`, `objets.py`, `terres.py` et `epreuves.py`. Lancez le script modifié avec Python, puis recompilez le jeu. Le Python livré avec Blender suffit.

## Pour aller plus loin

- [CONCEPTS.md](../Art/CONCEPTS.md) : le monde et les règles de dessin
- [CHAMPIONS.md](../Art/CHAMPIONS.md) et [CHAMPIONS_60.md](../Art/CHAMPIONS_60.md) : les fiches de fabrication
- `Guide personnages.html` : une étude sourcée sur la création de personnages de jeu, à ouvrir dans un navigateur
