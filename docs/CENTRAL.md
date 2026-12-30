# Le service central

Le service central tient tout ce qui est commun à tous les joueurs : les comptes, les amis, les messages, la recherche de parties, la sélection des champions, les rangs, l'honneur, la liste des serveurs, et le **relais** qui permet d'héberger une partie sans ouvrir de port.

Il est écrit en Go (dossier `Central/`) et range ses données dans **PostgreSQL**.

## Sur un seul PC

Il n'y a rien à faire. Quand le jeu ne trouve pas de service, il lance `Central\central.exe`, qui prépare sa propre base PostgreSQL au premier lancement, n'écoute que sur cette machine, et s'arrête deux minutes après le dernier jeu. Ses données sont dans `Central\donnees`.

Les comptes créés ainsi ne vivent que sur ce PC. Pour jouer avec des personnes d'ailleurs, il faut un service commun, sur une machine toujours allumée.

Le jeu téléchargé par Epicube Hub est déjà relié au service commun, `wss://moba-arena.epicube.ch` : son adresse est dans `service.txt`, à côté de `MobaArena.exe`.

## Avec les comptes Epicube

Le service peut laisser les comptes à Epicube Hub : c'est le cas du service commun. Un seul compte sert alors dans le jeu, dans le launcher et sur le site.

- **Depuis le jeu**, on se connecte et on s'inscrit comme d'habitude : le service passe la demande à Epicube Hub, sans garder le mot de passe.
- **Depuis le launcher**, le jeu reçoit un jeton signé et une clé de session ; il prouve qu'il tient cette clé, et entre sans rien demander.
- Ici ne restent que les amis, les rangs, les parties et la progression, reliés à l'identifiant du compte Epicube.

Deux réglages, qui vont ensemble : `epicube`, la clé publique qui signe les jetons (`GET /api/auth/service-key` sur le Hub), et `epicube_service`, l'adresse du Hub, par exemple `https://epicube.ch`.

## Pour tout le monde : une petite machine louée

Un petit serveur Linux suffit (1 cœur, 1 Go de mémoire, Debian ou Ubuntu). Il ne calcule aucune partie : il fait se rencontrer les joueurs et passe leurs paquets.

**Bande passante.** Le relais voit passer deux fois chaque partie : il la reçoit de la machine qui héberge, puis l'envoie aux joueurs. D'après [les mesures](PERFORMANCE.md), comptez environ 70 Ko/s d'envoi pour une partie à dix joueurs, 400 Ko/s pour une bataille royale à cinquante.

1. Louez la machine, et faites pointer un nom de domaine vers son adresse (un nom gratuit convient).
2. Ouvrez ses ports dans le tableau de bord de l'hébergeur : **7790 en TCP et en UDP**, et **80 en TCP** pour le certificat.
3. Sur ce PC, fabriquez le dossier à envoyer :

   ```powershell
   .\Scripts\central.ps1
   ```

4. Copiez `Distribution\Central-Linux` sur la machine, puis :

   ```sh
   sudo sh installe.sh jeu.exemple.fr
   ```

   Le script installe PostgreSQL, choisit un mot de passe de base au hasard, demande un certificat gratuit, démarre le service avec la machine, et garde une copie de la base par nuit pendant quatorze jours dans `/var/backups/moba`.

5. Dites au jeu où est le service : dans `service.txt`, à côté de `MobaArena.exe`, écrivez son adresse.

   ```
   wss://jeu.exemple.fr:7790
   ```

   Donnez le jeu avec ce fichier : les joueurs n'ont rien à régler.

Relancer `installe.sh` avec un nouveau programme le met à jour sans toucher à la base ni aux réglages.

### Dans un conteneur, derrière un serveur web

`Central/Dockerfile` fabrique une image qui ne contient que le service. Ses réglages passent par l'environnement :

| Variable | Valeur |
|---|---|
| `CENTRAL_BASE_FICHIER` | fichier qui contient l'adresse de la base (un secret de Docker), ou `CENTRAL_BASE` pour l'adresse elle-même |
| `CENTRAL_ECOUTE`, `CENTRAL_RELAIS` | `0.0.0.0:7790` et `:7790` |
| `CENTRAL_SANS_CHIFFREMENT` | `true` : c'est le serveur web qui chiffre. Le port du service ne doit alors être joignable que par lui |
| `CENTRAL_MANDATAIRES` | adresse du serveur web, seul cru quand il donne celle du joueur (`X-Forwarded-For`) |
| `CENTRAL_ADRESSE_RELAIS` | nom public du relais |
| `CENTRAL_EPICUBE`, `CENTRAL_EPICUBE_SERVICE` | les comptes Epicube, plus haut |

Le serveur web transmet `/jeu` et `/serveur` (WebSocket), et `/sante`. Le relais, `7790/udp`, ne passe pas par lui : le pare-feu de la machine publique le renvoie tel quel vers le service.

### Sans nom de domaine

`sudo sh installe.sh 203.0.113.7` fabrique un certificat pour cette adresse et l'affiche à la fin. Enregistrez-le dans `Content\Certificates\cacert.pem`, puis refaites le paquet du jeu : il n'acceptera que cette machine. Ne donnez jamais `cle.pem`.

### Sans chiffrement

Le service refuse de s'ouvrir sur Internet sans certificat, et le jeu refuse d'y envoyer un mot de passe : `ws://` n'est accepté que sur ce PC et sur un réseau local.

## Comment une partie se trouve

1. Le groupe choisit un mode et lance la recherche.
2. Dès qu'il y a assez de monde, chacun accepte. En partie rapide, l'ordinateur prend les places vides après 45 secondes ; en classé, jamais.
3. Pendant la sélection des champions, le service cherche une machine : d'abord un serveur public libre, sinon une personne de la partie qui a coché **« J'accepte d'héberger la partie »**.
4. Tout le monde rejoint par le relais. Personne ne voit l'adresse des autres, et personne n'ouvre de port.
5. Quelqu'un qui quitte retrouve sa place tant que la partie dure. Contre l'ordinateur seul, partir arrête la partie : rien n'attend, et l'on peut rejouer aussitôt. Une simple coupure du réseau n'est pas un départ.

**Une seule liste.** Les parties personnalisées publiques, les serveurs publics et les parties hébergées de la recherche sont dans la même liste. La recherche y prend d'abord une partie rapide qui a de la place, ou dont l'ordinateur tient encore des places depuis moins de huit minutes ; la page **Serveurs** montre ces mêmes lignes à qui veut choisir. Une draft ou une classée y apparaît dès que quelqu'un qui héberge la cherche, et l'on y entre d'un clic si les rangs le permettent.

Une partie **privée** n'est visible que des amis de la personne qui l'a ouverte. Le service refuse les autres, et la recherche n'y envoie personne.

Si la machine qui héberge disparaît, la partie s'arrête sans pénalité pour les autres.

### Pourquoi un relais

Une box refuse ce qui arrive de l'extérieur sans avoir été demandé, mais laisse toujours sortir. La machine qui héberge appelle donc elle-même le relais, et les joueurs aussi : le relais n'a plus qu'à passer les paquets de l'un à l'autre. Les parties entre amis sur Steam font de même quand la connexion directe échoue. Les serveurs dédiés de jeux comme Rust demandent, eux, d'ouvrir des ports.

Le prix est un petit détour : choisissez une machine proche des joueurs.

## Serveurs publics

Un serveur dédié (voir [Héberger un serveur](SERVEUR.md)) apparaît dans la liste quand son `serveur.json` contient l'adresse du service :

| Clé | Rôle |
|---|---|
| `central` | adresse du service, par exemple `wss://jeu.exemple.fr:7790` ; vide : on n'y entre que par son adresse |
| `cle_central` | clé donnée par le service ; elle fait du serveur un serveur officiel, qui peut tenir des parties classées |
| `parties_auto` | `true` : le serveur attend les parties trouvées par le service ; `false` : il reste ouvert dans la liste |

La clé se fabrique sur la machine du service, et ne s'affiche qu'une fois :

```sh
cd /var/lib/moba && sudo -u moba moba-central cle "Mon serveur"
```

## Ordres

| Ordre | Effet |
|---|---|
| `central` | démarre le service avec `central.json` |
| `central local` | pareil, avec sa propre base sur cette machine |
| `central cle "nom"` | fabrique la clé d'un serveur officiel |
| `central saison` | commence une nouvelle saison classée |
| `central suspend pseudo jours` | suspend un compte ; 0 jour le rétablit |
| `central certificat adresse` | fabrique un certificat pour une machine sans nom de domaine |
| `central sante` | dit si le service de cette machine répond |

Sur un seul PC, ajoutez `local` : `central local suspend pseudo 7`.

## Réglages : `central.json`

| Clé | Rôle |
|---|---|
| `ecoute`, `relais` | port TCP du service, port UDP du relais ; `:7790` ouvre à tout le monde |
| `adresse_relais` | adresse du relais vue par les joueurs, si ce n'est pas celle du service |
| `base` | adresse de la base PostgreSQL |
| `domaine` | nom de domaine : certificat gratuit, renouvelé tout seul |
| `sans_chiffrement` | `true` : derrière un serveur web qui chiffre déjà |
| `mandataires` | adresses de ce serveur web, séparées par des virgules |
| `epicube`, `epicube_service` | laisser les comptes à Epicube Hub |
| `certificat`, `cle` | ou un certificat déjà fait |
| `niveau_draft`, `niveau_classee` | niveau de compte demandé pour ces files |
| `accepter`, `ordinateurs`, `ouverture` | secondes pour accepter, avant de compléter par l'ordinateur, et laissées à un serveur pour s'ouvrir |
| `places_grand_maitre`, `places_challenger` | nombre de places dans ces deux rangs |

Ce fichier contient le mot de passe de la base : il ne se partage pas.

Les 500 000 essences données à chaque nouveau compte ne sont pas un réglage : c'est la valeur par défaut de la table `profils`, posée par `Central/sql/003_essence.sql`. Pour la changer, ajoutez un fichier numéroté à la suite.

## Comptes et sécurité

- Les mots de passe ne sont jamais gardés, seulement leur empreinte (Argon2id). Le code de secours, montré une seule fois, est gardé de la même façon.
- Le jeu ne garde pas le mot de passe non plus, seulement un jeton que « Se déconnecter » annule.
- Les essais de connexion et les créations de comptes sont limités par adresse.
- Aucune adresse électronique n'est demandée. En contrepartie, sans mot de passe ni code de secours, un compte est perdu.
- Avec les comptes Epicube, rien de cela n'est ici : ni mot de passe, ni adresse électronique, ni code de secours. L'oubli se règle par l'e-mail d'Epicube Hub.
- Une personne peut effacer son compte depuis le jeu ; ses amis, ses messages et sa progression partent avec lui.
- Une partie hébergée par un joueur est calculée sur sa machine : elle pourrait mentir. Le service compare donc ce que disent les joueurs, et une partie contestée ne compte pas. Pour un classement sérieux, préférez des serveurs officiels.

## Essayer

| Script | Ce qu'il vérifie |
|---|---|
| `go test ./...` dans `Central\` | les comptes, les amis, les files, la sélection, les rangs, le relais, avec une vraie base jetable |
| `Scripts\essai_compte.ps1` | le parcours complet avec le jeu, sans image : inscription, recherche, sélection, partie hébergée par un joueur, bilan ; `-Coupe` : un joueur plante et retrouve sa partie |
| `Scripts\essai_liste.ps1` | la liste avec le jeu, sans image : `-Partie hote`, une partie ouverte à la main reçoit quelqu'un de la liste et quelqu'un de la recherche ; `-Partie dedie`, un serveur dédié ; `-Partie privee`, personne d'autre que les amis n'entre |
| `Scripts\essai_ecrans.ps1` | photographie les écrans avec un compte rempli |

Ces essais ont leur propre base, dans `Saved\Tests\_central` : vos comptes ne sont pas touchés.
