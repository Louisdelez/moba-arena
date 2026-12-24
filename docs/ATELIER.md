# L'atelier : fabriquer les graphismes

Les modèles, les textures, les icônes, les animations et les sons du jeu sont écrits en Python. Blender les calcule, puis Unreal les importe.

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
```

Jamais pendant qu'un jeu tourne : les images chargées sont verrouillées et ne s'enregistrent pas.

## Fabriquer une carte

1. Le plan est écrit dans `Scripts/plans/<carte>.py` (`Scripts/layout.py` pour le Bois-sans-Aube).
2. `Art/terrain.py` en tire le relief, le sol et la mini-carte.
3. `Art/decor_carte.py` pose le décor.
4. `Scripts/importe_carte.ps1 -Carte Val` importe le tout et assemble le niveau.

## Les sols et les versions légères

```powershell
.\Scripts\run_unreal.ps1 -Module sols -Steps 'bruit,champs,matieres' -Log sols.log    # les sols de toutes les cartes
.\Scripts\run_unreal.ps1 -Module art_import -Steps 'replis' -Only 'SM_K_'             # versions légères des décors
```

- **Les sols** partagent une seule recette, `Scripts/sols.py`. Les grands motifs (boue, ruines, clairières, flaques) sont peints une fois pour toutes dans les images `T_Champs…`, et le grain fin vient de `T_Bruit` (`Art/bruits.py`). À relancer après un changement de relief ou de plan.
- **Les versions légères** (« replis ») sont celles que le jeu affiche aux niveaux de qualité Haute et en dessous. L'étape `replis` les refait assez fines pour qu'on ne voie pas la différence ; le modèle d'origine n'est jamais touché.

## Changer un nombre ou un texte

Les statistiques, les textes et les prix sont dans `Scripts/champions.py`, `champions_60.py`, `objets.py`, `terres.py` et `epreuves.py`. Lancez le script modifié avec Python, puis recompilez le jeu. Le Python livré avec Blender suffit.

## Pour aller plus loin

- [CONCEPTS.md](../Art/CONCEPTS.md) : le monde et les règles de dessin
- [CHAMPIONS.md](../Art/CHAMPIONS.md) et [CHAMPIONS_60.md](../Art/CHAMPIONS_60.md) : les fiches de fabrication
- `Guide personnages.html` : une étude sourcée sur la création de personnages de jeu, à ouvrir dans un navigateur
