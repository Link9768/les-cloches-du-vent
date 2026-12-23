// Cinq lumières pour raconter la journée : matin → midi → heure dorée → nuit aux lanternes → aube fleurie
import * as THREE from 'three';
const C = h => new THREE.Color(h);
const dir = (az, el) => { az *= Math.PI / 180; el *= Math.PI / 180; return new THREE.Vector3(Math.cos(el) * Math.sin(az), Math.sin(el), -Math.cos(el) * Math.cos(az)); };
export const TIMES = [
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
export const U = {
  uTime: { value: 0 }, uSunDir: { value: TIMES[0].sun.clone() }, uSunCol: { value: C('#fff') }, uAmb: { value: C('#fff') }, uGnd: { value: C('#fff') }, uRim: { value: C('#fff') },
  uZen: { value: C('#fff') }, uMid: { value: C('#fff') }, uHor: { value: C('#fff') }, uFogA: { value: C('#fff') }, uFogB: { value: C('#fff') }, uFog: { value: .003 },
  uCLit: { value: C('#fff') }, uCShade: { value: C('#fff') }, uFloor: { value: C('#fff') }, uStars: { value: 0 }, uNight: { value: 0 }, uLamp: { value: 0 }, uGlow: { value: 1 },
  uExp: { value: 1 }, uSat: { value: 1 }, uWarm: { value: C('#fff') }, uBrush: { value: null }, uLeaves: { value: null },
  uWave: { value: [0, 1, 2, 3].map(() => new THREE.Vector4(0, 0, 0, 0)) }, uBub: { value: new THREE.Vector4(1, 1, 1, 1) }, uFinal: { value: 0 },
  uLamps: { value: Array.from({ length: 6 }, () => new THREE.Vector4(0, -999, 0, 0)) }, uPlayer: { value: new THREE.Vector4(0, 0, 0, 0) }, uGust: { value: 0 },
};
const KEYS = [['sunCol', 'uSunCol'], ['amb', 'uAmb'], ['gnd', 'uGnd'], ['rim', 'uRim'], ['zen', 'uZen'], ['mid', 'uMid'], ['hor', 'uHor'], ['fogA', 'uFogA'], ['fogB', 'uFogB'], ['cLit', 'uCLit'], ['cShade', 'uCShade'], ['floor', 'uFloor'], ['warm', 'uWarm']];
const NUM = [['fog', 'uFog'], ['stars', 'uStars'], ['night', 'uNight'], ['lamp', 'uLamp'], ['glow', 'uGlow'], ['exp', 'uExp'], ['sat', 'uSat']];
export function setTime(t) {
  t = Math.max(0, Math.min(TIMES.length - 1, t)); const i = Math.min(Math.floor(t), TIMES.length - 2), k = t - i, a = TIMES[i], b = TIMES[i + 1];
  for (const [s, u] of KEYS) U[u].value.lerpColors(a[s], b[s], k);
  for (const [s, u] of NUM) U[u].value = a[s] + (b[s] - a[s]) * k;
  U.uSunDir.value.copy(a.sun).lerp(b.sun, k); if (U.uSunDir.value.y < .12) U.uSunDir.value.y = .12; U.uSunDir.value.normalize();
}
