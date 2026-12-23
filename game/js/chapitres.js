// Tout ce qui change d'un chapitre à l'autre : lieux, ambiance, mise en scène, textes. Le moteur, lui, est commun.
// Les positions sont en coordonnées Blender [est, nord, haut] sauf « coeur », « eveil », « ciel.c » et « raies » (est, haut, -nord).
export const ROCHE = [[.115, .105, .150], [.40, .345, .305], [.66, .57, .46], [.12, .23, .07], [.40, .235, .115], [.80, .60, .36], [.92, .77, .52]];
const ROSE = [[.60, .11, .27], [.97, .38, .50], [1, .83, .82]];
const NUAGES = [[11, 1050, 1250, 640, 980, -100, -40, [0, 1, 2]], [13, 760, 920, 380, 640, -95, -55, [0, 1, 2, 3]], [20, 480, 640, 260, 420, -88, -62, [3, 4, 5, 1]], [26, 270, 400, 170, 270, -82, -66, [3, 4, 5]], [7, 520, 900, 170, 300, 130, 250, [3, 4, 5]]];
const C = [];
C[1] = {
  nom: 'Le Grand Arbre', texte: 'Depuis que le vent s’est tu, le Grand Arbre dort. Fais sonner les quatre cloches et réveille les îles du ciel.',
  fichier: '', poids: 10.6e6, cloches: 4, planeur: false,
  eveil: [0, 0, 29], limites: [79, 127, 1e4, 1e4], coeur: [30, 43, -165, 24], brume: [-6, -52, .6], rive: [50, -44, 26, 5.2], sol: ROCHE, fleurs: ROSE, canopee: 'D',
  zones: [['A', 0, 0], ['B', 50, 52], ['C', 10, 100], ['D', 30, 162]], ciel: { c: [25, -80], y: -62, nuages: NUAGES }, chute: -34,
  raies: { c: [20, 30, -60], r: 62, y: 30, fin: [30, 30, -165] }, oiseaux: [18, 24, -62],
  titre: { cam: [1.2, -14.0, 1.75], cap: .035, haut: .85, champ: 46, haut_: { cap: .24, haut: 1.3, champ: 62 }, heros: [2.95, -8.5], vue: 3.75 },
  depart: ['La Clairière', 'Là où le vent dormait'], conseil: 'La première cloche t’attend en haut des rochers. Appuie deux fois sur %S pour un double saut.',
  suite: [['L’Étang du Moulin', 'Le vent traverse le ciel'], ['Les Ruines d’Ambre', 'Le soir descend sur les pierres'], ['Le Grand Arbre', 'La nuit allume ses lanternes']],
  dire: [['La feuille est à toi. Garde %S enfoncé en l’air pour planer.', 'Plane dans les colonnes de vent : elles te portent.'], ['Plane jusqu’aux ruines. Les grands champignons rebondissent.'], ['Des pierres-lanternes montent vers le Grand Arbre.']],
  ronces: 'Des ronces barrent la passerelle. Il faut d’abord réveiller la cloche, en haut des rochers.', suivent: 'l’Arbre',
  plans: [{ a: [-3.5, 9, 10.5], b: [1, 5.5, 13], t0: [14, 26, 6], t1: [50, 53, 9], d: 7.5 }, { a: [66, 47, 21], b: [62, 44, 25], t0: [42, 76, 13], t1: [10, 101, 18], d: 7.5 }, { a: [2, 88, 31], b: [6, 84, 33], t0: [16, 124, 28], t1: [30, 163, 42], d: 8 }, { d: 19 }],
  final: { c: [30, 165], cible: 47, monte: 3, r: [46, -8], y: [40, 16], a: [-1.55, 4.4], repos: { a: 2.85, r: 44, y: 47, cible: 49, ecart: 10.5, bas: 9 } },
  merci: ['Le vent est revenu', 'Merci d’avoir réveillé le Grand Arbre.'], flaner: 'Flâner sur les îles', reste: 'Les îles sont à toi. Il reste peut-être des Bourgeons cachés…',
  chant: 0,
};
const VERTE = [[.055, .075, .085], [.20, .23, .23], [.42, .46, .37], [.075, .20, .06], [.16, .105, .065], [.40, .28, .16], [.62, .50, .30]];
C[2] = {
  nom: 'La Forêt des Murmures', texte: 'Au pied des îles, les arbres touchent le ciel et plus rien ne bruisse. Un Gardien s’est endormi là. Trois cloches peuvent le réveiller.',
  fichier: '_2', poids: 9.85e6, cloches: 3, planeur: true,
  eveil: [0, 0, 24], limites: [78, 1e4, 1e4, 1e4], coeur: [0, 12, -113, 16], brume: [2, -20, .92], rive: [0, 0, 0, -99], sol: VERTE, fleurs: [[.75, .32, .12], [1, .72, .30], [1, .95, .74]], canopee: '',
  zones: [['A', 0, 0], ['B', 14, 53], ['C', 0, 110]], ciel: { c: [5, -55], y: -24, nuages: [[18, 300, 420, 190, 300, -40, -26, [3, 4, 5]], [22, 150, 240, 90, 150, -36, -28, [3, 4, 5]]] }, chute: -15,
  raies: { c: [6, 26, -56], r: 44, y: 24, fin: [0, 30, -110] }, oiseaux: [8, 22, -55],
  titre: { cam: [-1.0, -16.5, 1.7], cap: .02, haut: 1.75, champ: 52, haut_: { cap: .05, haut: 2.2, champ: 66 }, heros: [1.5, -11.2], vue: 3.75, sol: 8 },
  depart: ['La Forêt des Murmures', 'Là où les arbres retiennent leur souffle'], conseil: 'Une grande racine monte vers la première cloche. Garde %S enfoncé en l’air pour planer.',
  suite: [['Le Village Perché', 'La lumière descend entre les branches'], ['Le Creux du Gardien', 'La nuit s’allume sous les chapeaux']],
  dire: [['Le tronc creux est ouvert : il mène au village.'], ['Le Gardien dort au bout de la forêt. Plane jusqu’à lui.', 'Sa queue est assez large pour grimper sur son dos.']],
  ronces: 'Des ronces bouchent le tronc creux. La cloche sonne en haut de la grande racine.', suivent: 'le Gardien',
  plans: [{ a: [2, 8, 13], b: [0, 14, 10], t0: [4, 24, 4], t1: [12, 52, 12], d: 7.5 }, { a: [18, 74, 24], b: [10, 78, 20], t0: [4, 92, 12], t1: [0, 112, 13], d: 8 }, { d: 17 }],
  final: { c: [-4, 108], cible: 12.5, monte: 1, r: [27, -7], y: [13.5, 3], a: [2.6, -1.15], repos: { a: 1.72, r: 21, y: 13, cible: 13.5, ecart: 5.5, bas: 4, tourne: .012, arc: 2.1 } },
  merci: ['Le Gardien ouvre les yeux', 'La forêt respire à nouveau.'], flaner: 'Flâner dans la forêt', reste: 'La forêt est à toi. Il reste peut-être des Bourgeons cachés…',
  chant: 1,
};
const SABLE = [[.36, .31, .34], [.74, .67, .58], [.97, .91, .80], [.27, .33, .11], [.74, .57, .38], [.93, .80, .58], [1, .92, .75]];
C[3] = {
  nom: 'La Baie des Géants', texte: 'La mer s’est figée autour des géants de pierre. Sonne les trois cloches du rivage pour que la marée et les songes reviennent.',
  fichier: '_3', poids: 7.95e6, cloches: 3, planeur: true, mer: { y: 0 },
  eveil: [0, 0, 27], limites: [96, 1e4, 1e4, 1e4], coeur: [0, 1e4, -122, 1], brume: [-8, -60, .3], rive: [0, 0, 9999, .16], sol: SABLE, fleurs: ROSE, canopee: '',
  zones: [['A', 0, 0], ['B', 34, 64], ['C', 0, 112]], ciel: { c: [14, -62], y: -999, nuages: [[13, 1050, 1250, 560, 860, -120, -90, [0, 1, 2]], [12, 780, 940, 300, 520, -70, -50, [0, 1, 2, 3]], [8, 560, 900, 170, 300, 120, 240, [3, 4, 5]]] }, chute: -.75,
  raies: { c: [10, 26, -62], r: 66, y: 20, fin: [0, 30, -122] }, oiseaux: [16, 20, -50],
  titre: { cam: [-6.6, -17.5, 2.0], cap: .30, haut: .95, champ: 48, haut_: { cap: .42, haut: 1.5, champ: 64 }, heros: [-3.4, -12.4], vue: 3.6 },
  depart: ['La Crique', 'Là où les vagues ne viennent plus'], conseil: 'La première cloche est sur la grande arche de pierre. Les rochers blancs y montent.',
  suite: [['Le Village Blanc', 'Les tortues reprennent la mer'], ['Le Géant Assis', 'La lune allume les vagues']],
  dire: [['Les tortues te portent sur leur dos. Les méduses, elles, font rebondir.', 'La cloche suivante est tout en haut du village.'], ['Le vent souffle derrière le village. Plane jusqu’à la main ouverte du géant.', 'Il ne dort que d’un œil. Grimpe jusqu’à son chapeau de pins.']],
  ronces: 'Des ronces entourent la cloche.', suivent: 'le Géant',
  plans: [{ a: [8, 10, 14], b: [11, 13, 15.5], t0: [20, 34, 2], t1: [35, 66, 9], d: 7.5 }, { a: [30, 78, 22], b: [24, 84, 19], t0: [14, 96, 8], t1: [0, 120, 17], d: 8 }, { d: 18 }],
  final: { c: [0, 119], cible: 17, monte: 3, r: [47, -8], y: [15, 9], a: [2.75, -1.3], repos: { a: 1.75, r: 45, y: 14, cible: 16, ecart: 11, bas: 8, tourne: .010, arc: 2.1 } },
  merci: ['Le Géant s’éveille', 'La mer se souvient de sa chanson.'], flaner: 'Flâner sur le rivage', reste: 'La baie est à toi. Il reste peut-être des Bourgeons cachés…',
  chant: 2,
};
C[4] = {
  nom: 'Le Sommet des Étoiles', texte: 'Tout là-haut, la neige a étouffé la dernière chanson du vent. Trois cloches encore, et le ciel se rallumera.',
  fichier: '_4', poids: 6.7e6, cloches: 3, planeur: true, neige: true, aurore: [0, .35, .8, 1], lampions: [-4, 24, -122],
  eveil: [0, 0, 25], limites: [86, 1e4, 1e4, 1e4], coeur: [-4, 29, -122, 13], brume: [-3, -30, .9], rive: [0, 0, 0, -99], sol: [[.24, .27, .42], [.45, .49, .64], [.74, .79, .92], [.20, .34, .32], [.40, .42, .58], [.60, .64, .80], [.80, .85, .97]], fleurs: ROSE, canopee: '',
  zones: [['A', 0, 0], ['B', 10, 58], ['C', -4, 122]], ciel: { c: [2, -62], y: -26, nuages: [[18, 300, 420, 190, 300, -44, -30, [3, 4, 5]], [20, 150, 240, 90, 150, -42, -32, [3, 4, 5]]] }, chute: -17,
  raies: { c: [4, 26, -60], r: 60, y: 24, fin: [-4, 40, -122] }, oiseaux: [6, 30, -60],
  titre: { cam: [.8, -19.2, 2.0], cap: .02, haut: 1.4, champ: 52, haut_: { cap: .04, haut: 2.0, champ: 66 }, heros: [2.0, -13.4], vue: 3.7, sol: 8 },
  depart: ['Le Relais des Neiges', 'Où l’on se réchauffe avant de monter au ciel'], conseil: 'Suis les portiques rouges jusqu’à la première cloche.',
  suite: [['Le Lac de Cristal', 'La glace se souvient des étoiles'], ['Le Sommet des Étoiles', 'Le ciel se met à danser']],
  dire: [['Les lanternes volantes se sont rallumées : monte dans une nacelle.', 'Au bord du lac, l’escalier de glace tourne jusqu’à la cloche.'], ['Saute sur les tambours, puis plane jusqu’au sommet.', 'Une dernière spirale de portiques, et tu y es.']],
  ronces: 'Des ronces entourent la cloche.', suivent: 'le Sommet',
  plans: [{ a: [20, 14, 17], b: [14, 24, 13], t0: [10, 34, 9], t1: [12, 60, 14], d: 7.5 }, { a: [30, 78, 30], b: [22, 86, 27], t0: [6, 92, 20], t1: [-4, 122, 27], d: 8 }, { d: 20 }],
  final: { c: [-4, 122], cible: 30, monte: 6, r: [30, -5], y: [35, 4], a: [2.9, -1.3], repos: { a: 1.75, r: 27, y: 32, cible: 35, ecart: 8, bas: 26, tourne: .012, arc: 2.1 } },
  merci: ['Le ciel se rallume', 'Et le vent chante d’un bout du monde à l’autre.'], flaner: 'Flâner sous les étoiles', reste: 'Le sommet est à toi. Il reste peut-être des Bourgeons cachés…',
  chant: 3,
};
export const CHAPITRES = C;
const n = parseInt((typeof location !== 'undefined' && location.hash.match(/chapitre-(\d)/)?.[1]) || '1'); export const CHAP = C[n] || C[1]; CHAP.n = C.indexOf(CHAP);
