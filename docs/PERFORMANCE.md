# Performance et fluidité

L'objectif : **240 images par seconde et plus** sur une carte graphique courante, sans saccade, avec le moins de délai possible entre un clic et l'écran. Et un serveur qui tient 60 calculs par seconde sur une machine modeste.

## Les repères

Mesures sur la version fabriquée, en partie, en 1920 × 1080 à 100 % de résolution, avec une RTX 3060 et un Core i5-12400F. « 1 % lent » est la durée des images les plus lentes : c'est elle qui se voit quand le jeu saccade.

En qualité Haute, celle par défaut :

| Mode | Images par seconde | Du plus chargé au plus calme | 1 % lent | Image la plus lente | Mémoire vidéo |
|---|---|---|---|---|---|
| Le Val d'Orsombre, 5 contre 5 | **253** | 218 à 287 | 4,9 ms | 6,6 ms | 4,7 Go |
| Le Bois-sans-Aube, 3 contre 3 | **256** | 251 à 265 | 4,4 ms | 5,3 ms | 4,8 Go |
| Le Pont de Givrenuit, mêlée | **249** | 228 à 289 | 4,7 ms | 5,0 ms | 4,3 Go |
| Le Cratère de Verival, domination | **285** | 275 à 291 | 3,8 ms | 6,1 ms | 4,5 Go |
| L'Île Recousue, 50 combattants | **323** | 305 à 340 | 3,6 ms | 7,0 ms | 5,2 Go |
| Les Terres Décousues, survie | **292** | 291 à 293 | 3,6 ms | 6,1 ms | 3,5 Go |
| La Lice des Huit Fils, 8 duos | **237** | 217 à 277 | 4,9 ms | 6,9 ms | 4,9 Go |
| La Nuée, vagues d'ennemis | **263** | 258 à 274 | 4,1 ms | 4,5 ms | 3,4 Go |
| Le Val d'Orsombre après quinze minutes | **236** | 221 à 251 | 4,8 ms | 6,2 ms | 4,7 Go |
| La Nuée après dix minutes, 130 ennemis | **207** | 204 à 209 | 5,2 ms | 7,1 ms | 3,0 Go |

Le chiffre dépend de l'endroit. Le Val descend un peu sous 240 au milieu des hautes herbes, et la Lice dans l'arène de la Forge froide, avec ses brasiers. Sur l'Île, le vol d'arrivée montre toute la carte : 150 images par seconde pendant environ sept secondes, puis 285.

« Avant » est la version du 24 décembre 2026 au matin. Les mêmes endroits, à l'arrêt, au niveau par défaut de chaque version :

| Carte, mêmes vues | Avant, en Très haute | Après, en Haute |
|---|---|---|
| Val d'Orsombre | 66 | **299** |
| Bois-sans-Aube | 61 | **280** |
| Pont de Givrenuit | 100 | **373** |
| Cratère de Verival | 76 | **300** |
| Île Recousue | 74 | **228** |
| Terres Décousues | 47 | **283** |

L'Île est vue pendant le vol, mesurée depuis le projet et non depuis la version fabriquée, un peu plus rapide.

Le 28 décembre 2026, tous les modèles 3D ont été refaits. Mêmes endroits, à l'arrêt, en Haute, avec l'ancienne puis la nouvelle version fabriquée :

| Carte | Anciens modèles | Nouveaux modèles | Vue la plus lourde | Mémoire vidéo |
|---|---|---|---|---|
| Val d'Orsombre | 288 | **280** | 250 | 4,7 → 5,0 Go |
| Bois-sans-Aube | 273 | **267** | 247 | 4,8 → 5,0 Go |
| Pont de Givrenuit | 338 | **340** | 255 | 4,3 → 4,6 Go |
| Cratère de Verival | 299 | **303** | 272 | 4,5 → 4,7 Go |
| Île Recousue, champion au sol | 328 | **317** | 295 | 5,2 → 5,3 Go |
| Terres Décousues | 303 | **295** | 260 | 3,6 → 4,2 Go |

Le même jour, on a ouvert les 38 bâtiments de l'Île. Les vues à l'arrêt, dans ses villes comme ailleurs, donnent de 305 à 375 images par seconde, avec la même mémoire vidéo (5,3 Go). En pleine partie, sur quatre bâtiments : de 238 à 259 devant la porte, de 230 à 246 à l'intérieur, toit effacé. Ces derniers chiffres sont un peu bas, car l'essai prend des photos pendant la mesure.

En plein combat, sur quarante secondes : Val 277 puis **271**, Lice 214 puis **221**, Nuée à la dixième minute 227 puis **234**. Deux combats ne se ressemblent jamais : un écart de quelques images n'y veut rien dire.

Le Val selon la qualité, dans une même scène :

| Qualité | Images par seconde |
|---|---|
| Très haute | 87 |
| **Haute**, par défaut | 256 |
| Moyenne | 261 |
| Basse | 278 |
| Très basse | 333 |

En ligne :

| | Avant | Après |
|---|---|---|
| ordre, puis premier pas à l'écran, sans ping | 49 ms | l'image suivante, moins de 5 ms |
| ordre, puis premier pas à l'écran, ping de 40 ms | 114 ms | l'image suivante, moins de 5 ms |
| réserve qui lisse les mouvements des autres | 48 à 59 ms | 19 à 24 ms ; 33 à 38 ms avec un ping de 40 ms |
| données reçues par joueur, à dix | 11 Ko/s | 7 Ko/s |
| images envoyées, à cinquante joueurs | 20 par seconde | 30 par seconde, pour le même débit |

Le serveur, sans carte graphique :

| | Avant | Après |
|---|---|---|
| processeur, dix joueurs | 26 % d'un cœur | 20 % d'un cœur |
| mémoire, dix joueurs | 1,4 Go | 0,5 Go |
| mémoire, cinquante joueurs | 2,0 Go | 0,8 Go |

Mesures prises sur le même programme d'essai. Le serveur fabriqué demande encore un peu moins : 15 % d'un cœur à dix joueurs, 22 % à cinquante. Il tient ses 60 calculs par seconde dans les deux cas.

## Les niveaux de qualité

| Niveau | Ce qui change |
|---|---|
| Très haute | lumière et reflets calculés en direct (Lumen), lissage TSR, brume, tous les détails des modèles (Nanite) |
| **Haute**, par défaut | lumière plus simple, versions légères mais fines des décors, lissage temporel net, ombres précises |
| Moyenne | comme Haute, ombres et textures d'ombre plus petites |
| Basse | lissage rapide (FXAA), ombres courtes |
| Très basse | sans ombres |

Au premier lancement, le jeu note la machine pendant quelques secondes et choisit le niveau le plus beau qui suive la fréquence de l'écran. Le choix se change ensuite dans les réglages. La résolution de rendu reste à 100 % à tous les niveaux.

De Haute à Basse, le gain est modeste : ce qui coûte encore, ce sont les modèles, les sols et l'herbe, gardés partout. Sur une petite carte graphique, « Très basse » ou une résolution de rendu réduite aident davantage.

## Ce qui rend le jeu rapide

### L'image

- **Les sols** ne lisent que les matières qui se voient à cet endroit, et leurs grands motifs sont peints d'avance (`Scripts/sols.py`).
- **Les ombres** couvrent exactement ce que la caméra montre, sur une seule grande image au lieu de quatre.
- **Les décors** ont une version légère assez fine pour qu'on ne la distingue pas du modèle d'origine.
- **Les images des décors** ont la taille que l'écran peut montrer, pas plus (`Scripts/finesse.py`). Sans cette mesure, les nouveaux modèles demandaient 2 Go de mémoire vidéo de plus.
- **Les bâtiments** partagent une seule matière et les mêmes images (`Scripts/bati_import.py`). Ceux de l'Île ne montrent leurs meubles et n'allument leurs lampes que toit ouvert.
- **L'interface** part vers la carte graphique en quelques lots au lieu de centaines (`MobaDessin`).
- **Derrière les menus**, le monde n'est pas dessiné.
- **Tout est compilé d'avance.** La carte se dessine déjà derrière l'écran de chargement, grottes comprises : une variante de matière préparée en pleine partie arrêterait l'image 50 ms.

### Le calcul

- **La marche** (`MobaMarche`) : sur un sol lisse et dégagé, une unité avance sans interroger la physique. Les hauteurs sont relevées une fois, case par case. Près d'un mur ou d'une marche, le moteur reprend la main. Les gestes se jouent toujours sur place (`UMobaMarche::TickCharacterPose`) : les coups des mannequins portent un déplacement du corps, que la marche légère ne lit pas ; il s'accumulait, et le moteur le dépensait d'un coup au premier mur, en téléportant le champion de 1 à 40 m.
- **Le brouillard** (`MobaVision`) est calculé sur un autre cœur pendant que la partie continue.
- **La physique** du moteur ne tourne que dix fois par seconde : aucune règle du jeu ne s'en sert.
- **Le programme** ne charge que les modules d'Unreal dont il a besoin (`MobaArena.Target.cs`).

### Le délai entre le clic et l'écran

- Une unité **décide puis marche dans la même image** : le premier pas se voit sur la toute première image qui suit le clic.
- `r.GTSyncType=1` cale le début du calcul sur la fin de l'affichage précédent : pas de file d'images en attente.
- **NVIDIA Reflex**, quand la carte le permet, retarde le calcul jusqu'au dernier moment utile. Réglage « Faible latence », page Vidéo.

### En ligne

- **Son propre champion obéit tout de suite** (`MobaPrevu`). Le jeu refait chez le joueur la même marche que le serveur, puis compare. L'écart est le plus souvent nul ; sinon, il se rattrape en douceur.
- **La réserve d'images** qui lisse les mouvements des autres s'adapte à la connexion : environ 20 ms quand elle est bonne, davantage quand elle tremble.
- **Le serveur envoie peu** : seulement ce que l'équipe voit, moins souvent ce qui est loin, et uniquement ce qui a changé depuis la dernière image reçue.
- **Il parle souvent** : 60 images par seconde jusqu'à 12 joueurs, 30 au-delà.

### Le serveur

- **Il dort entre deux calculs** (`MobaCadence`) au lieu de tourner à vide, comme le fait Unreal par défaut.
- **Ce que chacun voit** est calculé une fois par équipe, puis gardé en mémoire pour l'image.
- **Il ne garde pas les images.** Un serveur n'affiche rien : les textures et la peau des modèles sont jetées dès leur lecture (`Deleste`, dans `MobaGameMode.cpp`).

## Le déroulement d'une image

1. Les clics et les touches arrivent.
2. Le jeu attend le bon moment pour commencer (Reflex, limite d'images).
3. Les images du serveur sont lues, et son propre champion est corrigé s'il le faut.
4. Chaque unité décide, puis marche.
5. Les effets avancent, puis la caméra suit.
6. Côté serveur, l'état de la partie part vers les joueurs.
7. L'image est dessinée.

Un calcul placé au mauvais endroit coûte une image de retard. Pour tout ce qui suit une unité (barre de vie, cercle, effet), passer **après** la marche.

## Mesurer

Le banc d'essai lance une seule partie et y essaie des réglages l'un après l'autre. Chaque ligne donne un nom, puis des réglages du moteur ou des ordres.

```powershell
.\Scripts\banc.ps1 -Carte Val -Nom ombres -Qualite 3 -Cas @('base', 'courtes | r.Shadow.DistanceScale 0.5 | photo')
python .\Scripts\banc.py Saved\Banc\ombres
```

| Option | Effet |
|---|---|
| `-Vif` | la partie continue pendant la mesure ; sinon le temps est arrêté, pour comparer deux réglages au centième |
| `-T`, `-Duree`, `-Pause` | seconde de départ, durée de chaque mesure, attente avant de mesurer |
| `-Editeur` | utilise les graphismes du projet au lieu de la version fabriquée |

Les ordres du banc (`vue`, `galerie`, `clic`, `suit`, `course`, `chasse`, `clavier`…) sont décrits en tête de `Source/MobaArena/MobaBanc.cpp`. `qualite 2` change de niveau sans changer de scène : c'est la seule façon juste de comparer deux niveaux, car deux parties ne se battent jamais au même endroit. Trois autres servent à vérifier la fluidité :

| Ordre | Ce qu'il compte |
|---|---|
| `clic 1` | le nombre d'images entre un ordre et le premier pas |
| `suit 1` | la régularité du pas de tout ce qui marche à l'écran |
| `chasse 0.7` | en ligne, l'écart entre le champion montré et celui du serveur, en plein combat |

Pour mesurer une fin de partie sans attendre : `-T 900 -Extra '-MobaSpeed=8'`, avec l'ordre `vitesse 1` dans le premier cas.

Pour trouver une matière compilée en pleine partie, ajouter `-LogCmds="LogPSOHitching Verbose"` : chaque ligne « Missed » du journal est une variante que le chargement n'avait pas préparée.

Deux réglages servent à comparer avec l'ancien comportement : `moba.Marche` (0 : physique du moteur ; 1 : marche légère ; 2 : les deux, avec l'écart noté dans le journal) et `moba.Prevu` (0 : attendre le serveur ; 1 : jouer d'avance ; 2 : jouer d'avance et noter les écarts).

## Essayé, et écarté

| Idée | Pourquoi non |
|---|---|
| Ombres virtuelles | plantages de la carte graphique au lancement |
| Résolution de rendu réduite, textures chargées à la demande | image floue |
| Modèles de personnages simplifiés | ils perdent leur dessin, pour un gain trop faible |
| `r.OneFrameThreadLag 0` avec la synchronisation verticale et `r.GTSyncType 2` | blocage connu du moteur |
| Animations calculées une image sur deux | les mouvements sautent |
| Séparer les ombres en deux images, ou les garder d'une image à l'autre | plus lent que la seule grande image |
| Calculer la peau, le ciel ou les filtres en parallèle sur la carte graphique (`r.SkinCache.AsyncCompute`…) | aucun gain, ou un peu plus lent, sur une RTX 3060 |
| Hautes herbes sans transparence ou sans vent | 0,05 ms seulement |
