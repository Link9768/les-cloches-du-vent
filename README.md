# Les Cloches du Vent

Petit jeu de plateforme 3D dans le navigateur, au rendu gouache. Mina réveille des mondes endormis en sonnant leurs cloches ; à chaque cloche, la couleur revient et la lumière change.

| Chapitre | Cloches | Ce qu'on y trouve |
| --- | --- | --- |
| I. Le Grand Arbre | 4 | Îles volantes, moulin, ruines, cerisier géant |
| II. La Forêt des Murmures | 3 | Arbres immenses, village perché, champignons qui font rebondir, Gardien endormi |
| III. La Baie des Géants | 3 | Mer, village blanc, tortues à chevaucher, géant de pierre à escalader |
| IV. Le Sommet des Étoiles | 3 | Neige, auberge, lanternes volantes, tambours, aurore boréale |

Tous les chapitres sont ouverts dès le départ, depuis l'écran titre. Chacun a sa musique et huit Bourgeons cachés.

Tout est fabriqué par script dans Blender, puis affiché avec three.js (WebGL 2).

## Jouer sur son PC Windows

Télécharger le [zip du projet](https://github.com/Link9768/les-cloches-du-vent/archive/refs/heads/main.zip), tout extraire, puis double-cliquer sur `Jouer.bat`. Le jeu s'ouvre dans le navigateur ; laisser la fenêtre noire ouverte pendant qu'on joue.

## Jouer

En ligne : https://link9768.github.io/les-cloches-du-vent/

En local :

```bash
npm run jouer
```

Puis ouvrir http://localhost:8000. Il faut un petit serveur : ouvrir `index.html` directement ne marche pas.

| Action | Clavier et souris |
| --- | --- |
| Marcher | ZQSD ou flèches |
| Regarder | Souris |
| Sauter, double saut | Espace |
| Planer (après la première cloche) | Garder Espace en l'air |
| Pause, son | Échap, M |

## Contenu

- `blender/` : scripts Blender. `world.py` (chapitre I), `foret.py` (II), `baie.py` (III), `sommet.py` (IV), `atelier.py` (outils communs : îles, ponts, maisons, collisions, export), `kit.py` (arbres, fleurs, objets), `char.py` (Mina et les Bourgeons), `tex_*.py` (textures peintes et nuages).
- `game/` : le jeu. `js/shaders.js` (matières), `js/chapitres.js` (textes, règles et mise en scène de chaque chapitre), `js/palette.js` (lumières), `js/audio.js` (musiques et sons), `js/decor.js` (rayons, neige, aurore, lanternes), `js/player.js` (déplacements), `js/main.js` (caméra, cinématiques, interface).
- `game/assets/*.glb` : modèles sortis de Blender, à ouvrir avec Fichier > Importer > glTF 2.0. Le jeu lit les `.json` du même nom, qui sont leur version compressée.
- `game/preview.html`, `game/preview_char.html` : pages de travail, inutiles pour jouer.
- `outils/` : empaquetage des modèles et robot de test.

## Modifier

Refaire les modèles (macOS ou Linux, Python compatible avec `bpy` 5.3.1) :

```bash
pip install bpy==5.3.1 numpy scipy pillow
```

```bash
./build.sh world
```

Remplacer `world` par `foret`, `baie`, `sommet`, `kit`, `char` ou `tex` selon ce qui a changé, puis compresser les modèles pour le jeu :

```bash
npm install && npm run modeles
```

## Mettre à jour le site

Le site est servi par GitHub Pages depuis la branche `gh-pages`, qui contient seulement le jeu. Après une modification :

```bash
npm run publier
```

## Tester

Un robot parcourt le jeu du départ à l'écran de fin et affiche le résultat de chaque étape (`npx playwright install chromium` la première fois) :

```bash
npm test
```

Les étapes `r4` (chapitre I), `t0` et `t5` (chapitre II) affichent `"fini": false` : le robot bute sur la cloche, son dernier point de passage. L'étape suivante confirme que la cloche sonne.

## Licences

three.js, three-mesh-bvh et meshoptimizer sont sous licence MIT. Les polices Kaisei Decol et Zen Maru Gothic viennent de Google Fonts.
