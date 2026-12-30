# Les sons

Tout ce qui s'entend dans le jeu : ce qui manquait, la liste complète de ce qu'il faut, comment c'est fabriqué et où c'est branché. Tout est calculé sur la machine, avec des modèles libres : aucun abonnement, aucune banque de sons achetée.

## Ce que l'audit a montré

Avant ce chantier, le jeu entier tenait avec **19 sons** calculés par une formule (`S_Cast`, `S_Impact`, `S_Buff`…).

| Constat | Conséquence |
|---|---|
| Un seul bruit de lancer pour les 366 sorts | une boule de feu, une faux et un piège mécanique s'entendaient pareil |
| Un seul bruit de coup et un seul de tir | impossible de reconnaître un champion à l'oreille |
| Aucune musique | menus et parties silencieux |
| Aucune ambiance | une forêt, un volcan et une grotte sonnaient pareil : rien |
| Aucune voix | ni champion, ni annonceur ; une tour perdue ne se remarquait qu'à l'écran |
| Les créatures muettes | loups, golems et maîtres frappaient avec le bruit d'un champion |
| `S_Buff` servait à 40 gestes | acheter, monter un sort, boire une potion et capturer un autel : le même son |
| Un son par bouton, partout | ouvrir, fermer, refuser, valider : aucune différence |
| Pas de gauche ni de droite | tout sortait au milieu |
| Un son chargé au moment de le jouer | une saccade possible la première fois |
| Deux réglages manquants | ni volume de musique, ni volume de voix |

## Le plan

Chaque nom de fichier commence par sa famille. Les phrases exactes données au modèle sont dans `Scripts/sons_liste.py` et `Scripts/sons_sorts.py` ; les répliques dans `Scripts/sons_voix.py`.

### Bruitages

| Famille | Noms | Contenu | Sons |
|---|---|---|---|
| Sorts | `C<champion>_<sort>` | le bruit propre de chaque sort des 90 champions, formes et métamorphoses comprises | 366 |
| Matières | `L_` `I_` `B_` `T_` | pour 28 matières (feu, givre, fil, rouille, encre…) : l'élan, la touche, le grand éclat, le trait | 108 |
| Armes | `F_` | le coup de base de 31 armes, de l'aiguille à la poêle | 31 |
| Partie | `J_` | tours, Nexus, autels, retour à la base, sorts d'invocateur, objets, niveau, mort, renaissance | 40 |
| Créatures | `K_<bête>_a`, `_c`, `_m` | attaque, cri et mort de 31 créatures | 85 |
| Interface | `U_` | survol, clic, onglet, ouvrir, fermer, refuser, verrouiller, acheter, vendre, compte à rebours… | 29 |
| Terres Décousues | `Te_` | bois, pierre, minerai, récolte, forge, marmite, portes, coffres, élevage, jour et nuit | 32 |
| L'Île Recousue | `Il_` | saut, atterrissage, coffres, largages, monture, toile | 9 |
| La Lice | `Li_` | manches, public, marché, décrets, pièges | 9 |
| La Nuée | `Nu_` | armes automatiques, perles, pièces, niveaux, évolutions, meneurs | 26 |

Un son entendu souvent existe en 2 à 7 variantes (`_v1`, `_v2`…) : le jeu ne joue jamais deux fois la même de suite.

### Ambiances (`A_`, 17) : plus jamais jouées

Un vent, une rivière ou une foule en boucle, une par carte et une par région des Terres. En continu pendant toute une partie, c'était insupportable : **aucune carte n'a plus de fond sonore**. Il reste la musique et ce qui se passe vraiment. Les fichiers sont gardés, le jeu ne les demande plus, et leurs deux réglages (volume, coupure) ont disparu avec eux. Ne pas les remettre.

### Musiques (`M_`, 17)

| Quand | Morceaux |
|---|---|
| Menus | `M_accueil`, `M_choix` |
| Une par carte | `M_bois`, `M_val`, `M_pont`, `M_cratere`, `M_ile`, `M_lice`, `M_nuee` |
| Selon le moment | `M_ile_fin` (la toile est petite), `M_marche` (entre deux manches), `M_maitre` (un maître se bat près de vous) |
| Terres | `M_terres_jour`, `M_terres_nuit`, `M_grotte` |
| Fin de partie | `M_victoire`, `M_defaite` |

En partie, la musique reste loin derrière. Le morceau fini, le jeu laisse une à deux minutes de calme avant de le reprendre. Elle baisse quand l'annonceur parle.

### Voix (français et anglais)

| Famille | Noms | Contenu |
|---|---|---|
| Champions | `V<champion>_<moment>` | 90 champions, 8 moments : au choix, début de partie, deux ordres de marche, ordre d'attaque, ultime, première victoire, mort |
| Annonceur | `N_<phrase>` | 48 phrases : premier sang, doublé à quintuplé, tours, inhibiteurs, objectifs, autels, toile, nuit, décrets, maîtres, victoire, défaite |

Chaque champion a sa voix, décrite d'après son histoire. Le français et l'anglais sont joués par la même voix. Soit 714 répliques et 48 annonces par langue, 1 524 fichiers. Un champion muet n'a que des bruits.

**Qui entend quoi.** Les ordres et la phrase de début ne s'entendent que chez soi. L'ultime et la mort s'entendent à la ronde. Un champion ne parle qu'à un ordre sur trois, et jamais deux fois en moins de 14 secondes.

## Fabriquer

```mermaid
flowchart LR
    L["sons_liste.py, sons_sorts.py"] --> B["sons_bruits.py"]
    V["sons_voix.py"] --> P["sons_paroles.py"]
    L --> M["sons_musiques.py"]
    B --> S["Saved/Sons"]
    P --> S
    M --> S
    S -->|sons_import.py| C["Content/Moba/Audio"]
    L -->|sons_table.py| T["MobaSonsTable.inl"]
```

| Étape | Modèle | Licence | Contrôle |
|---|---|---|---|
| Bruitages, ambiances | [MOSS-SoundEffect 2.0](https://huggingface.co/OpenMOSS-Team/MOSS-SoundEffect-v2.0) | Apache 2.0 | CLAP mesure si le son ressemble à la phrase ; la meilleure prise est gardée |
| Voix | [Qwen3-TTS](https://huggingface.co/Qwen) | Apache 2.0 | Whisper relit chaque réplique et compare au texte ; la ressemblance de la voix est mesurée |
| Musiques | [ACE-Step 1.5](https://github.com/ace-step/ACE-Step-1.5) | MIT | Demucs cherche une voix cachée, CLAP compare à la demande |

```powershell
.\Scripts\sons_tout.ps1                                                       # tout ce qui manque, dans l'ordre (plusieurs heures)
.\Scripts\sons_tout.ps1 -Etapes musiques                                      # une seule étape
.\Scripts\run_unreal.ps1 -Module sons_import -Steps x -Log sons.log -SansImage  # importe ce qui a changé (« -Steps regle » : repose seulement les réglages)
python Scripts\sons_table.py                                                  # après un ajout ou un retrait dans les listes, puis compiler
```

Refaire un seul son : `sons_bruits.py --refait C6_3` ; donner une seconde chance aux moins ressemblants : `sons_bruits.py --mieux 0.18` ; un champion : `sons_paroles.py 6 --refait` ; une musique : `sons_musiques.py compose M_bois` ajoute deux prises, puis `voix` et `choisit` gardent la meilleure de toutes. `sons_paroles.py --rattrape` redit vingt-quatre fois chaque phrase encore mal comprise. Une seule de ces étapes à la fois, et jamais pendant qu'Unreal ou le jeu tourne : la carte graphique n'a pas la place. ACE-Step monte à 46 Go de mémoire virtuelle : ne rien lancer de lourd à côté, même sans carte graphique. S'il tombe, `sons_tout.ps1` le relance et il reprend au morceau suivant.

Les prises brutes, les modèles et les journaux sont hors du projet, dans `D:\Programmes\audio-outils`. Seuls les sons finis entrent dans `Content`.

## Dans le jeu

Le code du jeu continue de demander un son général, là où le geste se passe :

```cpp
Moba::Sound(this, TEXT("S_Impact"), Ou, 0.5f);
```

`MobaSon` en fait le vrai son : il cherche qui a fait le geste (le champion, le maître d'un familier, le lanceur d'un projectile) et prend sa matière, son arme ou son cri. Un mod qui utilise `S_Cast` ou `S_Boom` profite donc des nouveaux sons sans rien changer.

- **En ligne**, le serveur choisit le son et envoie son numéro sur deux octets. Chaque joueur choisit chez lui la variante, la langue et le volume.
- **Pas de fouillis** : un même son ne part jamais deux fois en 40 millisecondes, et au plus 3 ou 4 à la fois.
- **En rythme** : un bruit de sort, de coup ou de bouton qui enfle trop longtemps est recalé, pour qu'il s'entende quand on le voit.
- **Jamais de saturation** : un limiteur sur la sortie (`UMobaSon::Borne`) remonte le tout de 5 dB et retient les pointes quand trente sons partent ensemble.
- **Pas de saccade** : les sons se chargent en arrière-plan, ceux des champions présents d'abord.
- **Musique au fil de l'eau** : elle seule passe par le tampon audio d'Unreal. Tout son court est entier dans son fichier (`FORCE_INLINE`, posé par `sons_import.py`) ; gardé dans le tampon, il le remplit (« Cache blown » dans le journal) et la musique se tait après quelques secondes.
- **Gauche et droite** suivent la place à l'écran. Une tour qui tombe s'entend quatre fois plus loin qu'une épée.
- **Réglages**, page Son : volume et coupure séparés pour la musique, les sorts, l'interface, l'annonceur et les voix.

## Vérifier

```powershell
.\Scripts\test_game.ps1 -Name son1 -Hero 6 -Play -NoRender -Son -End 95
```

Pour les huit modes à la suite, `Scripts\sons_essai.py` (et `--en-ligne`) fait un relevé complet.

Pour les sorts : `-Focus 0/2420 -Extra "-MobaEquipe=0+1+2+3+4+5 -MobaDemo=0/2420"` fait lancer leurs quatre sorts aux six champions l'un après l'autre. Le journal écrit `SORT C6_3` pour chaque sort parti, même trop loin pour être entendu. Un sort rendu au joueur (pas de cible, pas de pion posé) ne fait pas de bruit. Une capacité passive joue le sien quand son effet se déclenche.

`-Son` enregistre tout ce que le jeu joue dans `Saved\Tests\son1\son.wav`, sans passer par les haut-parleurs, et note chaque son dans le journal avec son heure et son volume. Les sons demandés mais introuvables y sont écrits `SON absent`. Le relevé signale aussi un tampon plein et les secondes de silence total : quelques-unes sont normales, quand la musique se repose et que rien ne se bat près de vous. Dans un essai, le volume général du jeu n'est pas appliqué : à 80 %, un joueur entend 2 dB de moins.
