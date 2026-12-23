# Consigne : faire tourner un jeu 3D gourmand dans un simple navigateur

> **Mode d'emploi pour l'humain.** Donne ce fichier à ton agent avec cette phrase :
> « Lis `OPTIMISER-UN-JEU-WEB.md` en entier, puis applique-le à mon jeu. Commence par l'étape 1 et montre-moi tes mesures avant de modifier quoi que ce soit. »

## Ta mission

Tu optimises un jeu 3D qui tourne dans un navigateur (WebGL 2 ou WebGPU). Objectif : qu'il soit fluide sur un PC portable **sans carte graphique dédiée** et sur un téléphone de milieu de gamme, **sans perdre son identité visuelle** sur les bonnes machines.

Règles :

1. **Mesure avant de modifier.** Pas d'optimisation « au cas où ».
2. **Un seul changement à la fois**, mesuré avant et après. S'il ne rapporte rien, annule-le.
3. **Compare l'image.** Même caméra, même instant, capture avant et après. Si la différence se voit en jouant, réserve ce réglage aux modes légers.
4. **Ne touche pas au gameplay** : collisions, vitesses, sauts et niveaux restent identiques.
5. **N'annonce que ce que tu as mesuré**, avec la machine et la résolution. Sinon, écris « non testé ».

Une limite à dire franchement : un navigateur ne supprime pas le besoin de puce graphique, il s'en sert à travers WebGL ou WebGPU. Vise la **puce intégrée**. Sans aucune puce, le processeur dessine tout lui-même, et une scène 3D riche reste injouable.

## Pourquoi c'est possible

À 60 images par seconde, tu as **16,7 ms** par image (33 ms à 30). Le jeu paie quatre factures :

| Facture | Ce qui la fait monter | Le principe pour la réduire |
| --- | --- | --- |
| **Pixels** | Résolution, effets plein écran, transparences empilées, shaders longs | Calculer moins de pixels, puis agrandir l'image |
| **Géométrie** | Triangles, dessinés une deuxième fois pour les ombres | Ne détailler que ce qui est proche |
| **Ordres de dessin** (draw calls) | Nombre d'objets et de matériaux différents | Regrouper : 1 000 arbres = 1 ordre |
| **JavaScript** | Physique, IA, objets créés à chaque image | Calculer moins souvent, ne rien créer pendant le jeu |

Presque toute la « magie » tient en trois idées :

- **Remplacer les données par des maths.** Une mer, un ciel ou de l'herbe calculés dans un shader ne pèsent presque rien à télécharger et ne demandent que quelques ordres de dessin.
- **Calculer une fois, afficher mille fois.** Lumière, ombres fixes et relief sont préparés à l'avance.
- **Tricher là où personne ne regarde** : au loin, sur les bords, pendant les mouvements rapides.

## Étape 1 : mesurer

Choisis 3 vues fixes : une moyenne, la plus chargée, une avec beaucoup d'effets. Relève pour chacune :

- le temps par image, en **médiane** et au **95ᵉ centile** (la moyenne cache les à-coups) ;
- le temps JavaScript par image (`performance.now()` autour de la mise à jour et du rendu) ;
- les triangles et ordres de dessin, ombres et effets compris ;
- la résolution interne réelle, le poids téléchargé et le temps avant de pouvoir jouer.

Avec three.js, un rendu en plusieurs passes fausse le compteur. Fais ceci :

```js
renderer.info.autoReset = false;      // une fois, au démarrage
renderer.info.reset();                // au début de chaque image
// … toutes les passes de rendu …
const { calls, triangles } = renderer.info.render;
```

Trouve ensuite la facture qui bloque :

| Essai rapide | Si le jeu devient nettement plus fluide | Va à |
| --- | --- | --- |
| Diviser la résolution interne par 2 | Les **pixels** bloquent | 2A |
| Couper toutes les ombres | Les **ombres** bloquent | 2B |
| Cacher la moitié des objets | La **géométrie** ou les **ordres de dessin** bloquent | 2C |
| Rien de tout cela ne change grand-chose | Le **JavaScript** bloque | 2D |

Pièges de mesure :

- L'écran plafonne à 60 images par seconde : « 60 » ne dit pas s'il reste de la marge. Regarde les millisecondes.
- Un navigateur de test sans puce graphique (SwiftShader, llvmpipe) sert à **comparer deux versions**, jamais à prédire la fluidité chez un joueur.
- Ne lance pas deux mesures en même temps sur la même machine.
- Mesure après quelques secondes : les premières images compilent les shaders.

### Budgets de départ

Ce sont des **ordres de grandeur pour démarrer**, pas des limites officielles. Corrige-les avec tes mesures.

| Par image, tout compris | Téléphone | PC à puce intégrée | PC avec carte graphique |
| --- | --- | --- | --- |
| Triangles | 250 000 | 500 000 | 1,5 à 2 millions |
| Ordres de dessin | 100 | 200 | 500 |
| Résolution interne | 720p | 720p à 900p | 1080p à 1440p |
| Ombres dynamiques | Aucune ou 1 × 1024 | 1 × 1024 | 1 × 2048 à 4096 |
| Passes plein écran | 1 ou 2 | 3 | 6 et plus |
| JavaScript | 6 ms | 6 ms | 6 ms |
| Premier téléchargement | 5 Mo | 10 Mo | 10 Mo |

## Étape 2 : réduire ce qui bloque

Dans chaque liste, les premières lignes rapportent en général le plus pour le moins d'effort.

### 2A. Pixels

1. **Plafonne `devicePixelRatio`** : 1 en mode léger, 1,5 en moyen, 2 au maximum. Passer de 2 à 1 divise les pixels par 4.
2. **Résolution adaptative** : la scène 3D baisse à 60-85 % quand la machine peine. L'interface HTML reste nette. Code plus bas.
3. **Effets en petit** : halo lumineux (bloom), rayons, brume et flou en demi ou quart de résolution.
4. **Fusionne les passes** : couleurs, vignette, grain et fondu dans un seul shader final.
5. **Moins de transparences superposées** : particules plus petites, découpées au plus près de leur forme. Pour le feuillage, préfère la découpe franche (`alphaTest`) au mélange.
6. **Allège les shaders** : bruit lu dans une petite texture au lieu d'être calculé, calculs déplacés vers les sommets, version simple au loin.
7. **Dessine l'opaque du plus proche au plus loin**, et le ciel en dernier : ce qui est caché ne coûte presque rien.
8. Sur mobile, évite les relectures de l'image en cours et limite l'anticrénelage MSAA.

### 2B. Ombres et lumière

1. **Précalcule l'immobile** : ombres douces et lumière rebondie dans les couleurs des sommets ou une lightmap (Blender, Cycles). C'est souvent ce qui rend le jeu beau **et** léger.
2. **Une seule lumière à ombres.** Les autres sources sont de simples lueurs dans le shader ou des halos.
3. **Resserre la zone d'ombre** autour du joueur : 1024 bien cadré vaut mieux que 4096 sur toute la carte.
4. **Ne projette que l'utile** : ni herbe, ni petits objets, ni lointain. Utilise des formes simplifiées pour projeter.
5. **Rafraîchis moins souvent**, si les ombres bougent peu :

```js
renderer.shadowMap.autoUpdate = false;
if (numeroImage % 3 === 0) renderer.shadowMap.needsUpdate = true;
```

   Vérifie le personnage : si son ombre traîne, garde-lui une petite ombre ronde sous les pieds.

### 2C. Géométrie et ordres de dessin

1. **Regroupe** : `InstancedMesh` pour un même objet répété, `BatchedMesh` pour des objets différents au même matériau, fusion pour le décor fixe.
2. **Découpe par zones** de 15 à 40 m. Un `InstancedMesh` est affiché ou caché **en entier** : un seul groupe pour toute la carte est dessiné même quand on lui tourne le dos.
3. **Niveaux de détail** : modèle complet de près, 30 à 50 % des triangles à mi-distance, 5 à 10 % ou une simple image (imposteur) au loin. Prévois une marge entre les seuils, sinon l'objet clignote.
4. **Coupe ce qui ne se voit pas** : distance maximale par type d'objet, brume pour masquer la limite, zones fermées non dessinées.
5. **Réduis la densité au loin** : mélange l'ordre des brins d'herbe une fois, puis baisse le nombre d'instances avec la distance.
6. **Cherche les modèles trop riches** : calcule `triangles du modèle × nombre d'exemplaires` et trie. Une fougère à 1 900 triangles posée 60 fois coûte plus cher que tout un village.
7. **Partage les matériaux** et range les petites textures dans un atlas.

### 2D. JavaScript

1. **Rien de neuf dans la boucle** : pas de `new Vector3()`, de tableau ou de fonction créés à chaque image. Réutilise des objets, avec des réserves pour les particules et projectiles. Sinon le nettoyage mémoire provoque des à-coups.
2. **Physique à pas fixe** (par exemple 60 fois par seconde), avec rattrapage limité à 4 ou 5 pas.
3. **Collisions sur des formes simples**, séparées du décor visible, avec un arbre de recherche (`three-mesh-bvh`).
4. **Ce qui est loin réfléchit moins souvent** : IA et animations 5 à 10 fois par seconde, puis arrêt.
5. **Fige l'immobile** : `objet.matrixAutoUpdate = false` après `objet.updateMatrix()`.
6. **Aucun appel bloquant** pendant le jeu : `readPixels`, `getError`, `getParameter` font attendre le processeur.
7. **Calculs massifs** : shader, WebGPU compute ou Web Worker.

### 2E. Chargement

1. **Modèles compressés** avec meshopt ou Draco. Exemple : `gltfpack -i modele.glb -o modele.min.glb -cc -si 0.5` (`-si 0.5` garde la moitié des triangles ; à juger à l'œil).
2. **Textures KTX2** (Basis) : contrairement au PNG, au JPEG et au WebP, elles restent compressées dans la mémoire graphique. Évite-les pour les reliefs fins (normal maps) si des défauts apparaissent.
3. **Charge le premier niveau seulement**, le reste pendant qu'on joue.
4. **Prépare les shaders derrière l'écran de chargement** : `await renderer.compileAsync(scene, camera)`. Sinon le jeu se fige à la première apparition d'un objet.
5. **Libère** ce que tu quittes : `geometry.dispose()`, `material.dispose()`, `texture.dispose()`.

## Étape 3 : des modes de qualité qui changent vraiment quelque chose

Trois modes au minimum. Chaque cran doit **au moins diviser par 1,5** le temps par image : vérifie-le. Piège vu sur un vrai projet : un mode « léger » qui réduisait l'herbe mais n'enlevait que 11 % des triangles.

| Réglage | Léger | Moyen | Beau |
| --- | --- | --- | --- |
| `devicePixelRatio` maximal | 1 | 1,5 | 2 |
| Échelle minimale en adaptatif | 0,6 | 0,7 | 0,8 |
| Ombres | Précalculées + rond sous le héros | 1024, 1 image sur 2 | 2048 et plus, chaque image |
| Niveaux de détail | Seuils × 0,5 | × 1 | × 1,5 |
| Herbe et petits objets | 25 % | 60 % | 100 % |
| Effets plein écran | Couleurs seulement | + halo en petit | Tous |

Choix du mode : pars de « Léger » sur téléphone et de « Moyen » ailleurs, mesure 2 secondes de vrai rendu derrière l'écran titre, puis monte ou descends. Le joueur peut toujours choisir lui-même, et son choix est gardé.

**Repérer une machine sans puce graphique**, pour prévenir le joueur au lieu de le laisser devant un diaporama :

```js
export function pucePresente() {
  const c = document.createElement('canvas');
  const gl = c.getContext('webgl2', { failIfMajorPerformanceCaveat: true });
  if (!gl) return false;                                  // WebGL absent, ou rendu par le processeur
  const info = gl.getExtension('WEBGL_debug_renderer_info');
  const nom = String(gl.getParameter(info ? info.UNMASKED_RENDERER_WEBGL : gl.RENDERER));
  gl.getExtension('WEBGL_lose_context')?.loseContext();
  return !/swiftshader|llvmpipe|softpipe|basic render/i.test(nom);
}
```

Si la réponse est `false`, passe en « Léger » et affiche : « L'accélération graphique semble désactivée. Active-la dans les réglages du navigateur. »

**Résolution adaptative**, sans dépendance :

```js
export function creerAdaptation({ cible = 60, min = 0.6, max = 1, appliquer, surcharge = () => {} }) {
  const budget = 1000 / cible, PAS = 0.85;
  let echelle = max, temps = [], total = 0, mauvais = 0, bon = 0, attente = 8, essai = false;
  const regler = e => {
    const v = Math.min(max, Math.max(min, e));
    if (Math.abs(v - echelle) < 0.001) return false;
    echelle = v; appliquer(v); return true;
  };
  return function image(ms) {                              // ms depuis l'image précédente
    if (ms > 3000) return;                                 // retour d'onglet, pas une vraie image
    temps.push(ms); total += ms;
    if (total < 1000 || temps.length < 3) return;          // un avis par seconde environ
    const mediane = temps.sort((a, b) => a - b)[temps.length >> 1];
    temps = []; total = 0;
    if (mediane > budget * 1.25) {
      bon = 0; mauvais++;
      if (!essai && mauvais < 2) return;                   // un seul mauvais moment ne suffit pas
      mauvais = 0;
      if (essai) {                                         // la remontée a échoué : revenir, puis attendre plus
        essai = false; attente = Math.min(attente * 2, 240); regler(echelle * PAS); return;
      }
      const baisse = mediane > budget * 2.5 ? 0.7 : PAS;   // un écran 60 Hz passe d'un coup de 16,7 à 33,3 ms
      if (!regler(echelle * baisse)) { surcharge(); mauvais = -8; }   // déjà au minimum : changer de mode
    } else {
      mauvais = 0; bon++;
      if (essai && bon >= 3) essai = false;                // la remontée tient
      if (bon >= attente && echelle < max) { bon = 0; essai = true; regler(echelle / PAS); }
    }
  };
}
```

Branchement avec three.js :

```js
const adapter = creerAdaptation({
  cible: 60, min: 0.6,
  appliquer: e => { renderer.setPixelRatio(Math.min(devicePixelRatio, plafond) * e); redimensionnerEffets(); },
  surcharge: () => passerAuModeInferieur(),
});
let avant = performance.now();
function boucle(t) {
  requestAnimationFrame(boucle);
  const ms = t - avant; avant = t;
  if (document.hidden) return;
  adapter(ms);
  miseAJourEtRendu(ms);
}
requestAnimationFrame(boucle);
```

`surcharge` est rappelée environ toutes les 10 secondes tant que la machine peine : si tu es déjà dans le mode le plus léger, elle ne doit rien faire.

Trois erreurs classiques que ce code évite : ignorer les images très lentes (la machine la plus faible n'est alors jamais aidée), réagir à un seul à-coup, et faire yoyo entre deux résolutions.

## Étape 4 : les illusions qui font croire à un gros jeu

| On croit voir | Ce qui est vraiment calculé |
| --- | --- |
| Un océan entier | Une grille qui suit la caméra, fine de près et grossière au loin, déformée par des vagues mathématiques (Gerstner, ou FFT si la machine suit), avec des reflets pris dans le ciel |
| Une foule, une forêt | Quelques modèles instanciés avec taille, teinte et rotation variées |
| Des montagnes au loin | Une image ou un décor de quelques centaines de triangles dans la brume |
| De la lumière volumétrique | Quelques plans transparents en dégradé, ou un flou radial en quart de résolution |
| De l'herbe à perte de vue | Des brins sur 30 à 60 m, puis la même couleur peinte au sol |
| Une grande vitesse | Champ de vision élargi, traînées, particules, son : presque gratuit |
| Des reflets réalistes | Une petite image du ciel précalculée, pas un second rendu de la scène |

Un jeu **conçu** léger bat toujours un jeu optimisé après coup. Si tu démarres un nouveau jeu : une seule vedette à l'écran, un style assumé plutôt que du photoréalisme, une caméra qui ne voit pas tout, et de la brume ou un relief pour cacher le reste. Un jeu de surf coche toutes ces cases : une vague, un ciel, un personnage.

## Étape 5 : vérifier

- [ ] Les 3 vues fixes sont mesurées avant et après, sur la même machine, à la même résolution.
- [ ] Les captures avant et après du mode « Beau » sont identiques ou presque.
- [ ] Chaque mode est nettement plus rapide que le mode au-dessus.
- [ ] Le jeu se termine toujours du début à la fin, dans chaque mode.
- [ ] 5 minutes de jeu : la mémoire ne grimpe pas, aucun à-coup régulier.
- [ ] Essai sur un vrai PC à puce intégrée et un vrai téléphone. Si tu n'y as pas accès, **dis-le** et donne au joueur la marche à suivre.

Termine par ce compte rendu :

```text
Machine et navigateur :
Facture qui bloquait :

| Vue | Mode | Temps/image avant | après | Triangles avant | après | Ordres avant | après |

Changements gardés (gain de chacun) :
Essayés puis annulés (pourquoi) :
Différences visibles :
Non testé :
```

## Adapter à un autre moteur

Les étapes restent les mêmes, seuls les noms changent.

| Idée | three.js | Babylon.js | Godot (export web) | Unity (export web) |
| --- | --- | --- | --- | --- |
| Répéter un objet | `InstancedMesh` | Thin instances | `MultiMeshInstance3D` | GPU instancing |
| Niveaux de détail | `LOD`, `BatchedMesh` | `addLODLevel` | LOD automatique, Visibility Range | LOD Group |
| Lumière précalculée | Lightmap ou couleurs de sommets | Lightmap | `LightmapGI` | Lightmapping |
| Résolution interne | `setPixelRatio` | `setHardwareScalingLevel` | `scaling_3d_scale` | Render Scale (URP) |
| Mesurer | `renderer.info` | Inspector | Profileur, Moniteurs | Profiler, Frame Debugger |

**WebGPU ou WebGL ?** WebGPU aide surtout pour les gros calculs (océan FFT, milliers de particules) et les scènes à très nombreux ordres de dessin. Il ne rend pas rapide une scène trop lourde en pixels. Garde une solution de repli en WebGL 2.

## Sources

- [MDN : WebGL best practices](https://developer.mozilla.org/en-US/docs/Web/API/WebGL_API/WebGL_best_practices) (résolution réduite, regroupement, appels bloquants, textures compressées)
- [three.js : BatchedMesh](https://threejs.org/docs/pages/BatchedMesh.html)
- [gltfpack / meshoptimizer](https://github.com/zeux/meshoptimizer/tree/master/gltf) (compression et simplification des modèles)
- [Swash](https://github.com/Zicore/swash) : plage en temps réel avec résolution adaptative, code ouvert
- [web-ocean](https://github.com/noniv/web-ocean) : océan WebGPU, avec ses temps mesurés

Les fonctions three.js citées ont été vérifiées dans la version r188. Vérifie-les si ton projet utilise une autre version.
