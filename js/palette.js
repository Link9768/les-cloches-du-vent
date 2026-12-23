// Cinq lumières pour raconter la journée : matin → midi → heure dorée → nuit aux lanternes → aube fleurie
import * as THREE from 'three';
import { CHAP } from './chapitres.js';
const C = h => new THREE.Color(h);
const dir = (az, el) => { az *= Math.PI / 180; el *= Math.PI / 180; return new THREE.Vector3(Math.cos(el) * Math.sin(az), Math.sin(el), -Math.cos(el) * Math.cos(az)); };
const JOURS = {}; JOURS[1] = [
  { // matin d'été
    sun: dir(62, 36), sunCol: C('#ffedc4').multiplyScalar(2.3), amb: C('#6f9fe0').multiplyScalar(.66), gnd: C('#8fae72').multiplyScalar(.46), rim: C('#fff0cc').multiplyScalar(.5),
    zen: C('#1f6fd0'), mid: C('#58a8ea'), hor: C('#cfeaf2'), fogA: C('#a5d2ee'), fogB: C('#fff0cf'), fog: .0027, cLit: C('#fffaf0').multiplyScalar(1.02), cShade: C('#84aede'), floor: C('#e6f3f8'),
    exp: 1.0, sat: 1.12, warm: C('#ffffff'), stars: 0, night: 0, lamp: .0, glow: 1.0 },
  { // plein après-midi
    sun: dir(118, 50), sunCol: C('#fff1cf').multiplyScalar(2.4), amb: C('#6ea6ea').multiplyScalar(.68), gnd: C('#a2b46c').multiplyScalar(.48), rim: C('#fff3d6').multiplyScalar(.45),
    zen: C('#1565cc'), mid: C('#4aa2ec'), hor: C('#d6eff2'), fogA: C('#9fd0f0'), fogB: C('#fdf3d4'), fog: .0024, cLit: C('#fffdf6').multiplyScalar(1.05), cShade: C('#7fb0e4'), floor: C('#eef7fa'),
    exp: 1.0, sat: 1.15, warm: C('#ffffff'), stars: 0, night: 0, lamp: .0, glow: 1.0 },
  { // heure dorée
    sun: dir(-42, 13), sunCol: C('#ffa552').multiplyScalar(2.9), amb: C('#7880d6').multiplyScalar(.66), gnd: C('#c98a5c').multiplyScalar(.50), rim: C('#ffc27a').multiplyScalar(1.15),
    zen: C('#2f6cc0'), mid: C('#c9a9b4'), hor: C('#ffc98a'), fogA: C('#a99ac4'), fogB: C('#ffb469'), fog: .0026, cLit: C('#ffdca6').multiplyScalar(1.25), cShade: C('#a585b0'), floor: C('#f6c79c'),
    exp: 1.02, sat: 1.12, warm: C('#fff6ea'), stars: .0, night: .22, lamp: .55, glow: 1.6 },
  { // nuit aux lanternes
    sun: dir(28, 34), sunCol: C('#9cc4ff').multiplyScalar(1.02), amb: C('#3f62a8').multiplyScalar(.74), gnd: C('#2f6a72').multiplyScalar(.36), rim: C('#9fd0ff').multiplyScalar(.8),
    zen: C('#0a1c4a'), mid: C('#1f4a86'), hor: C('#5f9fb4'), fogA: C('#2c5a8c'), fogB: C('#6fb0c8'), fog: .0022, cLit: C('#a9cdec').multiplyScalar(.82), cShade: C('#2c4a86'), floor: C('#4a7fac'),
    exp: 1.12, sat: 1.12, warm: C('#f4f8ff'), stars: 1, night: 1, lamp: 1, glow: 2.6 },
  { // aube fleurie
    sun: dir(-45, 21), sunCol: C('#ffcfa6').multiplyScalar(2.75), amb: C('#8f8fe0').multiplyScalar(.64), gnd: C('#e0a0a0').multiplyScalar(.5), rim: C('#ffd2b0').multiplyScalar(1.1),
    zen: C('#3f7fd6'), mid: C('#d9b0dc'), hor: C('#ffcfb0'), fogA: C('#b9a8dc'), fogB: C('#ffc29a'), fog: .0024, cLit: C('#ffe3d0').multiplyScalar(1.22), cShade: C('#a792cc'), floor: C('#f8cdd0'),
    exp: 1.05, sat: 1.14, warm: C('#fff8f4'), stars: .18, night: .15, lamp: .7, glow: 1.8 },
];
JOURS[2] = [
  { // brume du matin, rais d'or pâle
    sun: dir(38, 44), sunCol: C('#ffe7b0').multiplyScalar(2.7), amb: C('#5fa39a').multiplyScalar(.74), gnd: C('#5f8a5a').multiplyScalar(.50), rim: C('#f4ffd0').multiplyScalar(.6),
    zen: C('#4fa8a4'), mid: C('#8fd0b8'), hor: C('#e2f3cf'), fogA: C('#8cc4b4'), fogB: C('#f3f2bf'), fog: .0075, cLit: C('#eefbe0'), cShade: C('#8cc4b8'), floor: C('#d4f0dc'),
    exp: 1.06, sat: 1.12, warm: C('#fffdf4'), stars: 0, night: .05, lamp: .35, glow: 1.3 },
  { // fin d'après-midi dorée
    sun: dir(-52, 30), sunCol: C('#ffc46a').multiplyScalar(3.1), amb: C('#5d8f8c').multiplyScalar(.72), gnd: C('#8a8a4a').multiplyScalar(.52), rim: C('#ffe08a').multiplyScalar(1.0),
    zen: C('#5fa08c'), mid: C('#c9cf84'), hor: C('#ffe6a0'), fogA: C('#8fb088'), fogB: C('#ffdc88'), fog: .0055, cLit: C('#fff0b8').multiplyScalar(1.1), cShade: C('#90b08c'), floor: C('#f0e6a8'),
    exp: 1.05, sat: 1.14, warm: C('#fffaf0'), stars: 0, night: .12, lamp: .6, glow: 1.7 },
  { // nuit phosphorescente
    sun: dir(24, 46), sunCol: C('#8fd4ff').multiplyScalar(.95), amb: C('#2f6a94').multiplyScalar(.80), gnd: C('#1f6a68').multiplyScalar(.46), rim: C('#8ff0e8').multiplyScalar(.9),
    zen: C('#071a3c'), mid: C('#0f3f5e'), hor: C('#2f8288'), fogA: C('#123f5a'), fogB: C('#3f9c9c'), fog: .0052, cLit: C('#7fd0cc').multiplyScalar(.75), cShade: C('#1c4c66'), floor: C('#2f8088'),
    exp: 1.18, sat: 1.15, warm: C('#f2faff'), stars: 1, night: 1, lamp: 1, glow: 2.7 },
  { // l'aube du Gardien
    sun: dir(168, 24), sunCol: C('#ffd09a').multiplyScalar(2.9), amb: C('#7f9cc4').multiplyScalar(.74), gnd: C('#a8a070').multiplyScalar(.52), rim: C('#ffe0b0').multiplyScalar(1.1),
    zen: C('#5f9cc4'), mid: C('#e6c0b0'), hor: C('#ffe2b0'), fogA: C('#a4b8b0'), fogB: C('#ffd8a4'), fog: .0050, cLit: C('#ffeccc').multiplyScalar(1.12), cShade: C('#a4b0b4'), floor: C('#fbe0c0'),
    exp: 1.08, sat: 1.14, warm: C('#fff9f2'), stars: .1, night: .15, lamp: .7, glow: 1.9 },
];
JOURS[3] = [
  { // plein soleil d'été
    sun: dir(118, 46), sunCol: C('#fff0d0').multiplyScalar(2.45), amb: C('#74aef0').multiplyScalar(.70), gnd: C('#c8b48a').multiplyScalar(.50), rim: C('#fff4d8').multiplyScalar(.45),
    zen: C('#1262cc'), mid: C('#3f9fea'), hor: C('#cdeef2'), fogA: C('#96cdee'), fogB: C('#f6f3dc'), fog: .0016, cLit: C('#fffdf6').multiplyScalar(1.06), cShade: C('#86b8e6'), floor: C('#dff3f8'),
    exp: 1.0, sat: 1.14, warm: C('#ffffff'), stars: 0, night: 0, lamp: 0, glow: 1.0 },
  { // couchant rose et or
    sun: dir(-48, 15), sunCol: C('#ffa35c').multiplyScalar(2.9), amb: C('#8486dc').multiplyScalar(.70), gnd: C('#d8946c').multiplyScalar(.52), rim: C('#ffc88a').multiplyScalar(1.1),
    zen: C('#3f6ec4'), mid: C('#e2a0b4'), hor: C('#ffcf96'), fogA: C('#bca0c8'), fogB: C('#ffbe7c'), fog: .0018, cLit: C('#ffd6ac').multiplyScalar(1.22), cShade: C('#b088b8'), floor: C('#f8c4a4'),
    exp: 1.03, sat: 1.14, warm: C('#fff6ec'), stars: 0, night: .22, lamp: .6, glow: 1.7 },
  { // pleine lune sur la mer phosphorescente
    sun: dir(-14, 27), sunCol: C('#a8ccff').multiplyScalar(1.10), amb: C('#3c62b0').multiplyScalar(.78), gnd: C('#2f6484').multiplyScalar(.42), rim: C('#a8dcff').multiplyScalar(.85),
    zen: C('#081846'), mid: C('#1a4486'), hor: C('#5f9cc0'), fogA: C('#2a5690'), fogB: C('#7cb4d4'), fog: .0016, cLit: C('#a8ccf0').multiplyScalar(.80), cShade: C('#2a4888'), floor: C('#4a7cb0'),
    exp: 1.14, sat: 1.14, warm: C('#f4f8ff'), stars: 1, night: 1, lamp: 1, glow: 2.6 },
  { // premier matin
    sun: dir(150, 20), sunCol: C('#ffd0a0').multiplyScalar(2.85), amb: C('#86a4e4').multiplyScalar(.68), gnd: C('#dcb090').multiplyScalar(.50), rim: C('#ffdcb8').multiplyScalar(1.0),
    zen: C('#3a80da'), mid: C('#a8c4ec'), hor: C('#ffdcc0'), fogA: C('#a8c4e8'), fogB: C('#ffd4b0'), fog: .0015, cLit: C('#ffeede').multiplyScalar(1.15), cShade: C('#9cace0'), floor: C('#f6dcd8'),
    exp: 1.05, sat: 1.14, warm: C('#fffaf6'), stars: 0, night: .1, lamp: .5, glow: 1.7 },
];
JOURS[4] = [
  { // heure bleue
    sun: dir(-64, 13), sunCol: C('#ffae78').multiplyScalar(1.75), amb: C('#6c8ee2').multiplyScalar(.80), gnd: C('#8c9ce0').multiplyScalar(.56), rim: C('#ffc49a').multiplyScalar(.85),
    zen: C('#1c3f9c'), mid: C('#6f8ad8'), hor: C('#ffc2a0'), fogA: C('#7c94d8'), fogB: C('#eab8b4'), fog: .0026, cLit: C('#ffd0c0').multiplyScalar(1.0), cShade: C('#6c80cc'), floor: C('#a4b0ea'),
    exp: 1.04, sat: 1.12, warm: C('#fffaf6'), stars: .35, night: .30, lamp: .8, glow: 1.9 },
  { // la nuit tombe, les lampions s'allument
    sun: dir(-30, 30), sunCol: C('#b0c4ff').multiplyScalar(1.15), amb: C('#4a64c8').multiplyScalar(.80), gnd: C('#5a6cc8').multiplyScalar(.50), rim: C('#b4ccff').multiplyScalar(.9),
    zen: C('#0c1c5c'), mid: C('#3350a8'), hor: C('#9a92d0'), fogA: C('#3c58b0'), fogB: C('#8a90d4'), fog: .0025, cLit: C('#a8b4f0').multiplyScalar(.85), cShade: C('#34489c'), floor: C('#5468bc'),
    exp: 1.10, sat: 1.12, warm: C('#f8faff'), stars: 1, night: .8, lamp: 1, glow: 2.4 },
  { // nuit profonde sous l'aurore
    sun: dir(16, 34), sunCol: C('#a4e0e8').multiplyScalar(1.10), amb: C('#3a62b4').multiplyScalar(.82), gnd: C('#3e8c9c').multiplyScalar(.46), rim: C('#9cf0e0').multiplyScalar(.9),
    zen: C('#071244'), mid: C('#17407c'), hor: C('#4aa0a8'), fogA: C('#24508c'), fogB: C('#5cb0b4'), fog: .0024, cLit: C('#9cd4e4').multiplyScalar(.80), cShade: C('#26448c'), floor: C('#3c74a4'),
    exp: 1.14, sat: 1.14, warm: C('#f6fbff'), stars: 1, night: 1, lamp: 1, glow: 2.6 },
  { // avant l'aube, rose et vert
    sun: dir(160, 14), sunCol: C('#ffb4a0').multiplyScalar(1.9), amb: C('#6a7ce0').multiplyScalar(.80), gnd: C('#9c94e0').multiplyScalar(.52), rim: C('#ffc8c0').multiplyScalar(1.0),
    zen: C('#16266e'), mid: C('#5c62b8'), hor: C('#ffb8a8'), fogA: C('#6474c4'), fogB: C('#f0a8b0'), fog: .0023, cLit: C('#ffc4c0').multiplyScalar(1.0), cShade: C('#5460b4'), floor: C('#9490d8'),
    exp: 1.08, sat: 1.14, warm: C('#fff8f6'), stars: .8, night: .55, lamp: 1, glow: 2.2 },
];
export const TIMES = JOURS[CHAP.n];
const v3 = a => new THREE.Vector3(...a), v4 = a => new THREE.Vector4(...a), lin = a => typeof a === 'string' ? (c => new THREE.Vector3(c.r, c.g, c.b))(C(a)) : v3(a);
export const U = {
  uTime: { value: 0 }, uSunDir: { value: TIMES[0].sun.clone() }, uSunCol: { value: C('#fff') }, uAmb: { value: C('#fff') }, uGnd: { value: C('#fff') }, uRim: { value: C('#fff') },
  uZen: { value: C('#fff') }, uMid: { value: C('#fff') }, uHor: { value: C('#fff') }, uFogA: { value: C('#fff') }, uFogB: { value: C('#fff') }, uFog: { value: .003 },
  uCLit: { value: C('#fff') }, uCShade: { value: C('#fff') }, uFloor: { value: C('#fff') }, uStars: { value: 0 }, uNight: { value: 0 }, uLamp: { value: 0 }, uGlow: { value: 1 },
  uExp: { value: 1 }, uSat: { value: 1 }, uWarm: { value: C('#fff') }, uBrush: { value: null }, uLeaves: { value: null },
  uWave: { value: [0, 1, 2, 3].map(() => new THREE.Vector4(0, 0, 0, 0)) }, uBub: { value: new THREE.Vector4(1, 1, 1, 1) }, uFinal: { value: 0 },
  uLamps: { value: Array.from({ length: 6 }, () => new THREE.Vector4(0, -999, 0, 0)) }, uPlayer: { value: new THREE.Vector4(0, 0, 0, 0) }, uGust: { value: 0 },
  uStart: { value: v3(CHAP.eveil) }, uCut: { value: v4(CHAP.limites) }, uHeart: { value: v4(CHAP.coeur) }, uLow: { value: v3(CHAP.brume) }, uWet: { value: v4(CHAP.rive) }, uGeo: { value: CHAP.sol.map(lin) }, uBlo: { value: CHAP.fleurs.map(lin) },
};
const KEYS = [['sunCol', 'uSunCol'], ['amb', 'uAmb'], ['gnd', 'uGnd'], ['rim', 'uRim'], ['zen', 'uZen'], ['mid', 'uMid'], ['hor', 'uHor'], ['fogA', 'uFogA'], ['fogB', 'uFogB'], ['cLit', 'uCLit'], ['cShade', 'uCShade'], ['floor', 'uFloor'], ['warm', 'uWarm']];
const NUM = [['fog', 'uFog'], ['stars', 'uStars'], ['night', 'uNight'], ['lamp', 'uLamp'], ['glow', 'uGlow'], ['exp', 'uExp'], ['sat', 'uSat']];
export function setTime(t) {
  t = Math.max(0, Math.min(TIMES.length - 1, t)); const i = Math.min(Math.floor(t), TIMES.length - 2), k = t - i, a = TIMES[i], b = TIMES[i + 1];
  for (const [s, u] of KEYS) U[u].value.lerpColors(a[s], b[s], k);
  for (const [s, u] of NUM) U[u].value = a[s] + (b[s] - a[s]) * k;
  U.uSunDir.value.copy(a.sun).lerp(b.sun, k); if (U.uSunDir.value.y < .12) U.uSunDir.value.y = .12; U.uSunDir.value.normalize();
}
