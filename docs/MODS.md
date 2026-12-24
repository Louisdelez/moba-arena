# Créer un mod

Champions, objets, runes, monstres, cartes et modes de jeu s'écrivent avec un éditeur de texte et des images. Il n'y a aucune ligne de programme à écrire, et un mod ne peut pas en contenir.

Le guide complet est dans [`Mods/GUIDE.html`](../Mods/GUIDE.html), et en anglais dans [`Mods/GUIDE-EN.html`](../Mods/GUIDE-EN.html). GitHub n'affiche pas les pages HTML : ouvrez le fichier dans votre navigateur après avoir récupéré le projet. Cette page en est le résumé.

## Un premier mod en cinq minutes

1. Dans le jeu, page **Mods**, cliquez sur **Ouvrir le dossier**.
2. Copiez le dossier `_mon-mod` et renommez la copie sans le trait bas, par exemple `chez-lea`.
3. Ouvrez `objets/mon-objet.json` et changez le nom, le prix, les statistiques.
4. Dans le jeu, cliquez sur **Relire**, puis cochez votre mod. L'objet est dans la boutique.

En cas d'erreur, la page Mods indique le fichier et la ligne.

## Le dossier d'un mod

```
Mods/
  chez-lea/          lettres, chiffres et tirets
    mod.json         nom, auteur, version, description
    champions/       un fichier .json par champion, et ses images
    objets/
    runes/
    monstres/
    cartes/
    modes/
    langues/         en.json ou fr.json : « votre texte » : « sa traduction »
```

Les images sont des `.png`, les modèles des `.obj`. Limites : 48 Mo et 400 fichiers par mod, 8 Mo par fichier.

## Une règle, en exemple

```json
"regles": [
  { "quand": "touche", "un_sur": 3, "faire": [
      { "action": "degats", "ses_pv": 0.06, "magie": false },
      { "action": "effet", "vers": "cible", "texte": "eclat" } ] } ]
```

« Une attaque sur trois inflige 6 % des points de vie maximum de la cible. »

## Une carte se dessine

Une carte est une image vue du dessus, au crayon net. Le jeu en tire le relief, les murs, les arbres, le brouillard et la mini-carte.

| Couleur | Sens |
|---|---|
| noir `#000000` | mur |
| blanc `#FFFFFF` | voie |
| gris `#808080` | base |
| brun `#806040` | jungle |
| vert `#00A000` | buisson |
| bleu `#0060FF` | eau peu profonde |
| magenta `#FF00FF` | vide : on n'y va pas, mais on voit à travers |

## Les exemples fournis

| Dossier | Ce qu'il montre |
|---|---|
| `_mon-mod` | le point de départ, à copier |
| `exemple-champion` | un champion complet, avec ses icônes |
| `exemple-objets-et-runes` | trois objets et une voie de runes |
| `exemple-monstre` | un monstre de jungle |
| `exemple-carte` | une carte dessinée, avec un modèle `.obj` |
| `exemple-modes` | deux modes de jeu sur des cartes existantes |

## Partager

Envoyez le dossier du mod : l'autre personne le pose dans son dossier `Mods`. En ligne, les mods du serveur sont envoyés aux joueurs qui se connectent.
