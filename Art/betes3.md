# Créatures des Terres Décousues

Modèles dans `Art/betes3.py`, squelettes et animations dans `Art/betes3_rig.py`.
Par créature : `V_SM_C_<Nom>.png` (modèle) et `A_C_<Nom>.png` (animations) dans `Saved/Art/preview`.

Fichiers exportés dans `Saved/Art` : `SM_C_<Nom>.mesh`, `T_C_<Nom>_C/N/M.png` et `SK_C_<Nom>.rig`, mêmes formats que les autres bêtes.
Toutes regardent vers +X, pieds à z = 0, en centimètres. Seuls des noms de clips connus du jeu sont utilisés.

Refaire une créature : `Art\pool.ps1 -Max 1 -Timeout 3400 'betes3:decousu rig=decousu'`.
Refaire seulement ses animations : `Art\pool.ps1 -Max 1 'betes3_rig:decousu'`.

**Les douze créatures sont prêtes à importer.** Planche commune : `Saved/Art/preview/planche_betes3.png` (la refaire : `Art\pool.ps1 -Max 1 'betes3_rig:planche'`).

## Lignes pour `MobaBetes.inl`

```
{ TEXT("C_Decousu"), 95.0f, 330.0f },
{ TEXT("C_Flecheur"), 95.0f, 300.0f },
{ TEXT("C_Lainier"), 90.0f, 330.0f },
{ TEXT("C_Cornebrousse"), 90.0f, 330.0f },
{ TEXT("C_Caquet"), 90.0f, 330.0f },
{ TEXT("C_Fouisson"), 90.0f, 330.0f },
{ TEXT("C_Levraut"), 90.0f, 520.0f },
{ TEXT("C_Tisserelle"), 140.0f, 420.0f },
{ TEXT("C_Suintant"), 70.0f, 200.0f },
{ TEXT("C_Nocturin"), 200.0f, 480.0f },
{ TEXT("C_Taupard"), 100.0f, 290.0f },
{ TEXT("C_Ravaudeur"), 120.0f, 300.0f },
```

## Tailles et vitesses

Taille = longueur × largeur × hauteur du modèle au repos, en cm. Rayon = rayon de collision conseillé.
Vitesse = celle à laquelle les pieds ne glissent pas quand le clip est joué à vitesse normale (cm/s). Elle est aussi écrite dans le `.rig`.

| Créature | Taille | Rayon | Marche (durée, vitesse) | Course (durée, vitesse) | Triangles | Texture |
|---|---|---|---|---|---|---|
| Decousu | 59 × 82 × 174 | 35 | 1,07 s, 95 | 0,60 s, 330 | 14 677 | 1024 |
| Flecheur | 81 × 60 × 170 (l'arc et la flèche dépassent devant) | 30 | 1,00 s, 95 | 0,57 s, 300 | 14 318 | 1024 |
| Lainier | 137 × 58 × 104 (cornes comprises, garrot 85) | 40 | 0,87 s, 90 | 0,43 s, 330 | 9 663 | 1024 |
| Cornebrousse | 217 × 148 × 157 (cornes comprises, garrot 135) | 65 | 1,20 s, 90 | 0,60 s, 330 | 11 921 | 1024 |
| Caquet | 89 × 27 × 53 (queue et crête comprises) | 20 | 0,47 s, 90 | 0,27 s, 330 | 5 176 | 1024 |
| Fouisson | 134 × 56 × 83 (piquants compris, garrot 70) | 35 | 0,73 s, 90 | 0,40 s, 330 | 7 927 | 1024 |
| Levraut | 49 × 26 × 47 (bois compris) | 15 | 0,60 s, 90 | 0,40 s, 520 (par bonds) | 4 472 | 1024 |
| Tisserelle | 122 × 90 × 60 (fil qui traîne compris) | 40 | 0,37 s, 140 | 0,27 s, 420 | 9 298 | 1024 |
| Suintant | 112 × 85 × 58 | 40 | 1,20 s, 70 | 0,60 s, 200 | 4 724 | 1024 |
| Nocturin | 68 × 164 × 46, corps à z = 130 | 35 | 0,80 s, 200 (vol) | 0,53 s, 480 (vol) | 5 260 | 1024 |
| Taupard | 101 × 127 × 123 (hotte comprise) | 45 | 0,73 s, 100 | 0,47 s, 290 (à quatre pattes) | 11 820 | 1024 |
| Ravaudeur | 293 × 278 × 484 (haut de la couronne vers z = 415, aiguille à 484, traîne 180 derrière) | 95 | 1,60 s, 120 | 0,87 s, 300 | 45 304 | 2048 |

## Attaques

Instant d'impact = temps depuis le début du clip, à vitesse normale.

| Créature | Clip | Geste | Durée | Impact | Portée du geste (depuis l'origine) |
|---|---|---|---|---|---|
| Decousu | Attaque | large coup du long bras, de droite à gauche | 0,90 s | 0,37 s | 119 cm |
| | Attaque2 | les deux bras levés s'abattent au sol | 1,20 s | 0,51 s | 111 cm |
| Flecheur | Attaque | il lève l'arc, tire la corde à la joue, lâche, puis reprend une flèche au carquois | 1,20 s | départ à 0,48 s | la flèche part de x = 60, z = 125 |
| Tisserelle | Attaque | elle se cabre et pique avec ses deux aiguilles, la droite puis la gauche | 0,90 s | 0,37 s, puis 0,40 s | 86 cm |
| | Bond | elle saute de 58 cm (sur place, au jeu d'avancer) | 0,80 s | au retour au sol | – |
| Suintant | Attaque | il se dresse et jette le crâne en avant | 1,00 s | 0,41 s | 94 cm |
| Nocturin | Attaque | il plonge et griffe à la tête | 0,80 s | 0,32 s | 57 cm, z = 55 à 90 |
| Taupard | Attaque | la main droite laboure en travers | 0,90 s | 0,37 s | 87 cm |
| | Attaque2 | les deux pioches s'abattent au sol | 1,20 s | 0,50 s | 82 cm |
| Ravaudeur | Attaque | il se fend, coup d'aiguille droit devant | 1,30 s | 0,55 s | 328 cm (pointe à z = 111) |
| | Attaque2 | l'aiguille fauche tout l'avant, de droite à gauche | 1,60 s | 0,74 s | 290 cm devant (pointe à z = 98) |
| | Bond | il se ramasse, saute à 175 cm, retombe (sur place, au jeu d'avancer) | 1,50 s | 0,93 s | zone sous lui, 200 cm conseillés |
| | Appel | il plante l'aiguille, six fils jaillissent en étoile et se tendent | 2,40 s | plantée à 0,82 s, fils tendus à 1,20 s | fils à 250 cm autour de (118, -40) |

Le Lainier, la Cornebrousse, le Caquet, le Fouisson et le Levraut n'attaquent pas.

## Autres clips

| Créature | Repos | Appel | Mort |
|---|---|---|---|
| Decousu | 4,00 s | 1,60 s (une main perce la terre, il se hisse) | 1,50 s (le long bras se découd, il s'effondre, la tête roule) |
| Flecheur | 4,40 s | 1,50 s (la corne de l'arc sort d'abord, puis la capuche) | 1,50 s (la main lâche avec l'arc, il tombe à la renverse) |
| Lainier | 5,60 s (il broute, puis relève la tête) | – | 1,40 s (sur le flanc) |
| Cornebrousse | 6,00 s (elle broute, puis relève la tête) | – | 1,60 s (sur le flanc) |
| Caquet | 5,00 s (il picore, regarde de côté, gratte la terre) | – | 1,20 s (un bond, trois battements, sur le flanc) |
| Fouisson | 5,00 s (il fouille la terre) | – | 1,40 s (sur le flanc) |
| Levraut | 5,40 s (il se dresse et écoute) | – | 1,10 s (sur le flanc) |
| Tisserelle | 5,00 s (elle tricote) | 1,40 s (la pelote sort de terre, les pattes se déplient) | 1,30 s (sur le dos) |
| Suintant | 4,80 s (il ondule, le crâne balance) | 1,30 s (une flaque qui se dresse) | 1,40 s (il s'étale) |
| Nocturin | 2,00 s (vol sur place) | – | 1,40 s (il tombe en vrille) |
| Taupard | 5,00 s (il hume, frotte ses griffes) | 1,50 s (les pioches, la lampe, puis lui) | 1,50 s (à genoux, puis sur le flanc) |
| Ravaudeur | 5,00 s (appuyé sur l'aiguille, les petites mains cousent) | voir Attaques | 2,60 s (à genoux, l'aiguille tombe, il s'effondre en avant) |

## À savoir pour les brancher dans le jeu

- **Decousu, Flecheur** : pendant `Appel`, ils partent de sous le sol (jusqu'à z = -175). Sur un pont ou un surplomb, on les verrait par-dessous.
- **Tisserelle, Suintant, Taupard** : même chose, plus court (z = -83, -28 et -155).
- **Nocturin** : il vole, son origine reste au sol et son corps à 130 cm ; la barre de vie est à placer vers z = 175. À la mort, il finit à plat au sol.
- **Ravaudeur** : la hampe passe derrière lui de 330 cm ; prévoir une arène dégagée. Les six fils d'`Appel` sont dans le modèle (cachés dans la poitrine le reste du temps) ; ils se plantent à z = -4. L'aiguille s'enfonce de 34 cm dans le sol pendant ce clip.
- **Ravaudeur** : la lumière de la poitrine est dans la texture (canal de lueur) ; une vraie lumière est à poser par le jeu vers (30, 0, 296), sur l'os `Torse`.
- **Flecheur** : la flèche du clip fait 70 cm de vol puis revient au carquois ; le vrai projectile est à faire partir par le jeu à 0,48 s.
- **Decousu** : il boite exprès ; sa jambe droite traîne et glisse un peu à la marche.
