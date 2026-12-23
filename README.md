# Les Cloches du Vent

Petit jeu de plateforme 3D dans le navigateur, au rendu gouache. Mina réveille quatre îles volantes en sonnant leurs cloches ; la lumière passe du matin à une aube fleurie.

Tout est fabriqué par script dans Blender (îles, maison, moulin, ruines, Grand Arbre, héroïne et animations, nuages), puis affiché avec three.js (WebGL 2).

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

- `blender/` : scripts Blender. `world.py` (îles et niveau), `kit.py` (arbres, fleurs, objets), `char.py` (Mina et les Bourgeons), `tex_*.py` (textures peintes et nuages).
- `game/` : le jeu. `js/shaders.js` (matières), `js/palette.js` (les cinq lumières de la journée), `js/player.js` (déplacements), `js/main.js` (caméra, cinématiques, interface).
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

Remplacer `world` par `kit`, `char` ou `tex` selon ce qui a changé, puis compresser les modèles pour le jeu :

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

L'étape `r4` affiche `"fini": false` : le robot bute sur la cloche du moulin, son dernier point de passage. L'étape `r5` confirme que la cloche sonne.

## Licences

three.js, three-mesh-bvh et meshoptimizer sont sous licence MIT. Les polices Kaisei Decol et Zen Maru Gothic viennent de Google Fonts.
