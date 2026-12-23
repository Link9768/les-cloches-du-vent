// Chargement du monde sculpté dans Blender : matières, instances, herbe, collisions
import * as THREE from 'three';
import { GLTFLoader, MeshBVH, MeshoptDecoder } from '../lib/addons.js';
import { U } from './palette.js';
import { mat, MAT } from './shaders.js';
import { waterMat, fallMat } from './sky.js';
import { CHAP } from './chapitres.js';

export const T3 = (p, v = new THREE.Vector3()) => v.set(p[0], p[2], -p[1]);
const CB = new THREE.Matrix4().set(1, 0, 0, 0, 0, 0, 1, 0, 0, -1, 0, 0, 0, 0, 0, 1), CI = CB.clone().invert();
export const instMat = ([x, y, z, rz, s, tx = 0, ty = 0], m = new THREE.Matrix4()) => m.compose(new THREE.Vector3(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(tx, ty, rz, 'ZYX')), new THREE.Vector3(s, s, s)).premultiply(CB).multiply(CI);

export async function fetchBytes(url, onP) {
  const r = await fetch(url); if (!r.ok) throw new Error(url + ' ' + r.status); if (!r.body) { const b = await r.arrayBuffer(); onP?.(b.byteLength); return b; }
  const rd = r.body.getReader(), parts = []; let n = 0; for (;;) { const { done, value } = await rd.read(); if (done) break; parts.push(value); n += value.length; onP?.(value.length); }
  const out = new Uint8Array(n); let o = 0; for (const p of parts) { out.set(p, o); o += p.length; } return out.buffer;
}
// glTF au format JSON : on relit le tampon base64 et on le passe au chargeur sans aucune autre requête
const unb64 = t => { if (Uint8Array.fromBase64) return Uint8Array.fromBase64(t); const s = atob(t), o = new Uint8Array(s.length); for (let i = 0; i < o.length; i++) o[i] = s.charCodeAt(i); return o; };
export async function loadGLB(url, onP) {
  const json = JSON.parse(new TextDecoder().decode(await fetchBytes(url, onP))); const bin = unb64(json.buffers[0].uri.split(',')[1]); delete json.buffers[0].uri;
  let head = new TextEncoder().encode(JSON.stringify(json)); const pad = n => (n + 3) & ~3, hl = pad(head.length), bl = pad(bin.length), out = new Uint8Array(28 + hl + bl).fill(32, 20, 20 + hl), v = new DataView(out.buffer);
  [0x46546c67, 2, out.length, hl, 0x4e4f534a].forEach((x, i) => v.setUint32(i * 4, x, true)); out.set(head, 20); v.setUint32(20 + hl, bl, true); v.setUint32(24 + hl, 0x004e4942, true); out.set(bin, 28 + hl);
  return new Promise((ok, ko) => new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parse(out.buffer, '', ok, ko));
}
// dé-quantifie et fige la transformation du nœud dans la géométrie
export function bake(mesh) {
  mesh.updateWorldMatrix(true, false); const g = mesh.geometry, o = new THREE.BufferGeometry(); for (const [n, a] of Object.entries(g.attributes)) { const k = n === 'color' ? 3 : a.itemSize, f = new Float32Array(a.count * k); for (let i = 0; i < a.count; i++) for (let c = 0; c < k; c++) f[i * k + c] = a.getComponent(i, c); if (n === 'uv' || n === 'uv1') for (let i = 1; i < f.length; i += 2) f[i] = 1 - f[i]; /* glTF retourne V */ o.setAttribute(n, new THREE.BufferAttribute(f, k)); }
  if (g.index) o.setIndex(g.index.clone()); o.applyMatrix4(mesh.matrixWorld); if (!o.attributes.uv1) o.setAttribute('uv1', new THREE.BufferAttribute(new Float32Array(o.attributes.position.count * 2).fill(1), 2)); o.computeBoundingSphere(); return o;
}
const REG = CHAP.zones;
const region = (x, y) => { let b = 'far', d = 1e9; for (const [n, a, c] of REG) { const q = Math.hypot(x - a, y - c); if (q < d && q < 34) { d = q; b = n; } } return b; };
let seed = 1; const rnd = () => { seed = (seed * 48271) % 2147483647; return seed / 2147483647; };

export function buildWorld(scene, { world, kit, kit2, col, level }, quality) {
  const W = { groups: {}, bells: [], brambles: [], rise: [], grass: [], level, kit: {}, waters: [] }; const grp = n => W.groups[n] ??= (() => { const g = new THREE.Group(); g.name = n; scene.add(g); return g; })();
  const leafDepth = new THREE.MeshDepthMaterial({ map: U.uLeaves.value, alphaTest: .5, side: THREE.DoubleSide });
  const canopy = mat('LEAF', { side: THREE.DoubleSide, defs: { CANOPY: 1 }, uni: { uSway: { value: 1.6 } } });
  for (const q of [kit, kit2]) q && q.scene.traverse(o => { if (o.isMesh) { const [k, m] = o.name.split('__'); (W.kit[k] ??= []).push({ m: m.replace(/_?\d+$/, ''), g: bake(o) }); } });
  const riseOf = Object.fromEntries(level.platforms.filter(p => p.rise).map(p => [p.n, p]));
  const mats = m => m === 'leaf' ? MAT.leaf() : (MAT[m] || MAT.paint)();
  // statique
  const terr = [];
  world.scene.updateMatrixWorld(true); world.scene.traverse(o => {
    if (!o.isMesh) return; const [isl, mRaw] = o.name.split('__'); if (o.name.startsWith('sails')) { (W.sailParts ??= []).push(o); return; }
    const m = (mRaw || 'paint').replace(/_?\d+$/, ''), g = bake(o); let mt;
    if (m === 'water') mt = W.waterMat ??= waterMat(); else if (m === 'fall') mt = W.fallMat ??= fallMat(); else if (m === 'leaf' && isl === CHAP.canopee) mt = canopy; else mt = mats(m);
    const me = new THREE.Mesh(g, mt); me.castShadow = !['water', 'fall', 'glow', 'rune'].includes(m); me.receiveShadow = true; if (m === 'leaf') me.customDepthMaterial = leafDepth; if (m === 'fall') me.renderOrder = 5; if (m === 'water') me.renderOrder = 4; grp(isl).add(me); if (m === 'terrain') terr.push([isl, me]);
  });
  // moulin
  if (level.sails) {  W.sails = new THREE.Group(); T3(level.sails.p, W.sails.position); W.sails.rotation.y = level.sails.rz; W.sailRot = new THREE.Group(); W.sails.add(W.sailRot); scene.add(W.sails);
  for (const o of W.sailParts) { const me = new THREE.Mesh(bake(o), o.name.includes('cloth') ? MAT.cloth() : MAT.paint()); me.castShadow = true; W.sailRot.add(me); } }
  // instances
  const BLOOM = /^(fl_|fern|mush_s|crosse)/;
  for (const [key, list] of Object.entries(level.inst)) {
    const [k, at] = key.split('@'); if (k === 'bramble') { for (const i of list) { const mt = mat('CORRUPT', { side: THREE.DoubleSide, share: false, uni: { uDis: { value: 0 } } }); const g = new THREE.Group(); instMat(i, g.matrix); g.matrix.decompose(g.position, g.quaternion, g.scale); for (const p of W.kit[k]) { const me = new THREE.Mesh(p.g, mt); me.castShadow = true; me.receiveShadow = true; g.add(me); } g.userData = { mt, x: i[0], y: i[1] }; scene.add(g); W.brambles.push(g); } continue; }
    const by = {}; for (const i of list) (by[at || region(i[0], i[1])] ??= []).push(i);
    for (const [r, L] of Object.entries(by)) for (const p of W.kit[k]) {
      const bl = BLOOM.test(k); let mt = bl ? mat(p.m === 'leaf' ? 'LEAF' : p.m === 'plant' ? 'PLANT' : 'PAINT', { side: p.m === 'paint' ? THREE.FrontSide : THREE.DoubleSide, defs: { BLOOM: 1 } }) : mats(p.m); if (/^(shelf|champi)/.test(k)) mt = mat('PAINT', { defs: { SHELFGLOW: 1 } }); if (/^(lantern|lampion)/.test(k) && p.m === 'glow') mt = mat('GLOW', { defs: { LANT: 1 }, uni: { uGlow: W.lantGlow ??= { value: .3 } } });
      const me = new THREE.InstancedMesh(p.g, mt, L.length); L.forEach((i, n) => me.setMatrixAt(n, instMat(i))); me.computeBoundingSphere(); me.castShadow = !bl && p.m !== 'glow' && r !== 'far'; me.receiveShadow = true; if (p.m === 'leaf') me.customDepthMaterial = leafDepth; grp(r).add(me);
    }
  }
  // cloches
  for (const b of level.bells) { const g = new THREE.Group(); const p = T3(b.p); g.position.copy(p); g.rotation.y = b.rz; g.scale.setScalar(b.s); const hang = new THREE.Group(); hang.position.y = 2.12; for (const q of W.kit.bell) { const me = new THREE.Mesh(q.g, MAT.metal()); me.castShadow = true; me.receiveShadow = true; hang.add(me); } g.add(hang); scene.add(g); const c = p.clone(); c.y += 1.2 * b.s; W.bells.push({ g, hang, p, c, i: b.i, rung: false, swing: 0, br: W.brambles.reduce((a, q) => Math.hypot(q.userData.x - b.p[0], q.userData.y - b.p[1]) < 1.5 ? q : a, null) }); }
  W.gateBramble = W.brambles.find(q => !W.bells.some(b => b.br === q));
  // plateformes qui montent la nuit
  for (const [n, p] of Object.entries(riseOf)) { const g = grp(n); g.userData = { rise: p.rise }; W.rise.push(g); }
  // ce qui n'apparaît qu'au dénouement (fin…) ou disparaît alors (avant…)
  const deb = n => Object.entries(W.groups).filter(([k]) => k.startsWith(n)).map(e => e[1]); deb('fin').forEach(g => g.visible = false); W.fin = () => { deb('fin').forEach(g => g.visible = true); deb('avant').forEach(g => g.visible = false); };
  // herbe
  const den = quality.grass, chunks = {}, A = new THREE.Vector3(), B = new THREE.Vector3(), C = new THREE.Vector3(), e1 = new THREE.Vector3(), e2 = new THREE.Vector3();
  for (const [isl, me] of terr) { if (/^d\d/.test(isl)) continue; const P = me.geometry.attributes.position, uv = me.geometry.attributes.uv, cl = me.geometry.attributes.color, ix = me.geometry.index, small = isl[0] === 'p', key0 = riseOf[isl] ? isl : null;
    for (let i = 0; i < ix.count; i += 3) { const a = ix.getX(i), b = ix.getX(i + 1), c = ix.getX(i + 2), d = (uv.getY(a) + uv.getY(b) + uv.getY(c)) / 3; if (d < .06) continue; A.fromBufferAttribute(P, a); B.fromBufferAttribute(P, b); C.fromBufferAttribute(P, c); const ar = e1.subVectors(B, A).cross(e2.subVectors(C, A)).length() / 2; let n = ar * den * d * (small ? 1.5 : 1); n = Math.floor(n) + (rnd() < n % 1 ? 1 : 0);
      for (let k = 0; k < n; k++) { let u = rnd(), v = rnd(); if (u + v > 1) { u = 1 - u; v = 1 - v; } const w = 1 - u - v; const x = A.x * w + B.x * u + C.x * v, y = A.y * w + B.y * u + C.y * v, z = A.z * w + B.z * u + C.z * v; const K = key0 || `${Math.floor(x / 13)},${Math.floor(z / 13)}`; const q = chunks[K] ??= { p: [], c: [], g: key0 }; const cf = .5 + .5 * Math.sin(x * .55 + Math.sin(z * .4) * 2) * Math.sin(z * .47 + 1.3); q.p.push(x, y - .03, z, (.30 + .22 * rnd() + .17 * cf) * (.55 + .45 * Math.min(1, d * 1.3)) * (small ? .85 : 1)); q.c.push(cl.getX(a) * w + cl.getX(b) * u + cl.getX(c) * v, cl.getY(a) * w + cl.getY(b) * u + cl.getY(c) * v, cl.getZ(a) * w + cl.getZ(b) * u + cl.getZ(c) * v, rnd()); } } }
  const tg = W.kit.tuft[0].g; W.grassMat = mat('GRASS', { side: THREE.DoubleSide, defs: { GFAR: quality.gfar.toFixed(1) } }); let tot = 0;
  for (const q of Object.values(chunks)) { const n = q.p.length / 4; tot += n; const g = new THREE.InstancedBufferGeometry(); g.index = tg.index; for (const a of ['position', 'normal', 'uv', 'uv1', 'color']) g.setAttribute(a, tg.attributes[a]); g.setAttribute('iPos', new THREE.InstancedBufferAttribute(new Float32Array(q.p), 4)); g.setAttribute('iTint', new THREE.InstancedBufferAttribute(new Float32Array(q.c), 4)); g.instanceCount = n; const bx = new THREE.Box3(); for (let i = 0; i < n; i++) bx.expandByPoint(A.set(q.p[i * 4], q.p[i * 4 + 1], q.p[i * 4 + 2])); g.boundingSphere = bx.getBoundingSphere(new THREE.Sphere()); g.boundingSphere.radius += 1; const me = new THREE.Mesh(g, W.grassMat); me.receiveShadow = true; me.userData = { n, c: g.boundingSphere.center }; (q.g ? grp(q.g) : scene).add(me); W.grass.push(me); }
  W.nGrass = tot;
  // collisions
  let cm; col.scene.traverse(o => { if (o.isMesh) cm = o; }); const cg = bake(cm); for (const a of Object.keys(cg.attributes)) if (a !== 'position') cg.deleteAttribute(a); W.bvh = new MeshBVH(cg, { maxLeafSize: 8 }); W.colGeo = cg;
  return W;
}
export function grassLOD(W, cam, far) { for (const m of W.grass) { const d = Math.max(0, m.userData.c.distanceTo(cam) - 9); m.visible = d < far; m.geometry.instanceCount = Math.ceil(m.userData.n * Math.max(.16, Math.min(1, 1.25 - d / far * 1.15))); } }
