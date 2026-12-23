# Jeu en ligne, serveur et mods : plan retenu

## Principe : le miroir
- **Serveur** = le jeu lancé sans image (`-MobaServeur -nullrhi -nosound`), avec toute la partie : règles, sorts, ordinateur. Aucun joueur local.
- **Client** = le jeu normal. En ligne, son monde est un *miroir* : rien n'y est calculé, les unités sont des pantins placés par les images reçues (30 par seconde), et les ordres partent au serveur.
- **Héberger depuis le jeu** = le client lance lui-même un serveur sans image à côté, puis s'y connecte comme les autres. Un seul chemin à tester : tout le monde est client.
- Vaut pour toutes les cartes : 3v3, 5v5, 1 voie, Dominion, battle royale.

## Fichiers
- `MobaReseau.h/.cpp` : UDP, poignée de main, messages fiables, instantanés compressés. Ne connaît pas le jeu.
- `MobaEnLigne.h/.cpp` : `UMobaEnLigne` (sous-système de l'instance de jeu, survit au changement de carte). Salon, choix, chargement, partie, fin. Côté serveur et côté client.
- `MobaMiroir.cpp` : écriture et lecture des entités, pantins, événements.
- `MobaMods.h/.cpp` : mods.

## Règles de réseau
- Un port UDP (défaut 7780). Poignée de main avec témoin (HMAC de l'adresse) avant toute allocation ; tailles bornées ; tout ce qui vient du réseau est lu par un lecteur qui refuse les dépassements.
- Chaque paquet : signature, clé de connexion, accusés, messages fiables non accusés, puis un morceau d'instantané.
- Instantané : liste d'entités (numéro, sorte, octets). Chaque entité est codée en différence (OU exclusif + suites de zéros) avec le dernier instantané accusé. Découpé en morceaux de 1100 octets.
- Événements (effets, sons, textes flottants) : dans les instantanés, répétés jusqu'à l'accusé ou 0,5 s ; datés, joués quand l'horloge du client y arrive.
- Le client affiche avec ~80 ms de retard et interpole les positions.
- Le serveur n'envoie que ce que l'équipe voit : le brouillard ne se triche pas.
- Déconnexion : l'ordinateur prend le champion ; la même personne peut revenir (identifiant gardé dans les réglages).

## Camp relatif
- `Moba::MonCamp()` : camp du joueur local (bleu en solo). Bleu à l'écran = allié, rouge = ennemi, pour tout le monde.
- Textes à deux points de vue : `AnnonceCamp(Camp, siMien, siAutre)`.

## Mode serveur
- `mode serveur` : `Moba::Serveur()` ; `Moba::Miroir()` côté client en ligne.
- `bPlayer` = champion tenu par une personne (plusieurs possibles). `PlayerHero` nul sur le serveur.
- Un texte ou un son « pour moi » part au seul joueur concerné.

## Serveur à installer
- Dossier `Serveur` : même exécutable, `serveur.json` (nom, port, mot de passe, mode, places, difficulté, mods), `Lancer le serveur.bat`.
- Boucle : salon → choix → chargement → partie → résultats → salon.
- Windows d'abord ; Linux demande le composant Linux d'Unreal (Epic Launcher).

## Mods
- Dossier `Mods\<nom>\mod.json` + données JSON (champions, objets, runes, monstres, cartes, modes) + images PNG, et paquet `.pak` facultatif pour les modèles.
- Le serveur annonce ses mods (nom, version, empreinte). Le client les a déjà ou reçoit les données (JSON et PNG seulement, jamais de programme).

## Décisions d'écriture (23 décembre) — remplacent « Camp relatif »
- **Échange de camps à la lecture** : chez le client, son propre camp devient toujours Bleu. `Camp(T)` : le mien ↔ Bleu (3v3 rouge : Bleu ↔ Rouge ; royale : 3+k ↔ Bleu). Tout le code d'affichage (bleu = nous) reste tel quel. Les tours, fontaines, boutiques et points posés dans la carte sont échangés au lancement (`Moba::GEnvers`), les tableaux [2] de la partie aussi.
- **Places** : chez le client `Heroes[0]` = la personne qui joue, puis ses alliés, puis les adversaires ; `Vers[place serveur] = place client`. En royale : échange de 0 et de ma place.
- **Couleurs** : sur le serveur `Moba::TeamColor(T)` met A = 2 + T ; un effet dont la couleur a A entier >= 2 part comme « couleur du camp T » et se recolore chez chacun.
- **Drapeaux** (MobaData.h) : `Moba::Serveur()`, `Moba::Miroir()`, `Moba::GEnvers`, `FMuet` (n'envoie ni ne joue : effets que les pantins refont eux-mêmes), `FPour(H)` (ne part qu'à la personne qui tient H).
- **Pantins** = les mêmes classes (AMobaHero, AMobaMinion…) avec `Miroir()` : Tick sans calcul, minuteries et apparence seulement ; places posées par le sous-système après le monde ; accélération posée à la main pour les mouvements (ABP_Unarmed la lit).
- **Mort d'un pantin** : `Die(nullptr)` sous `FMuet`, sans NotifyDeath.
- **Vue** : sur le serveur `AMobaUnit::VuPar` (bit 0 bleu, bit 1 rouge) ; royale : `VoitPour(héros, unité)` par personne. Chez le client, visible = présent dans la dernière image.
- **Textes selon le point de vue** : le serveur envoie le fait (élimination, dégâts), le client écrit la phrase ; `AnnonceCamp(camp, siNous, siEux, …)` pour les annonces d'équipe.
- Fin de royale : `EndMatch(W->Team)` ; une personne éliminée reçoit un évènement « fini » pour elle seule.
