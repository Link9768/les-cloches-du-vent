// Mina : capsule contre BVH, double saut, planage, écharpe simulée, animations Blender
import * as THREE from 'three';
import { SkeletonUtils } from '../lib/addons.js';
import { mat } from './shaders.js';
import { U } from './palette.js';

const G = 27, RUN = 7.0, JUMP = 9.6, JUMP2 = 9.0, R = .30, H = 1.05, STEP = 1 / 120;
const v1 = new THREE.Vector3(), v2 = new THREE.Vector3(), v3 = new THREE.Vector3(), seg = new THREE.Line3(), box = new THREE.Box3(), nT = new THREE.Vector3();
const damp = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt));
const angd = (a, b) => { let d = (b - a) % (Math.PI * 2); if (d > Math.PI) d -= Math.PI * 2; if (d < -Math.PI) d += Math.PI * 2; return d; };

export class Player {
  constructor(scene, gltf, kit, W) {
    this.W = W; this.pos = new THREE.Vector3(); this.vel = new THREE.Vector3(); this.ground = false; this.coyote = 0; this.buf = 0; this.jumps = 0; this.gliding = false; this.canGlide = false; this.yaw = Math.PI; this.safe = new THREE.Vector3(); this.safeT = 0; this.lock = 0; this.ev = []; this.air = 0; this.acc = 0; this.flip = 0; this.squash = 0; this.lean = 0; this.boost = 0; this.plat = null; this.lastDraft = 0;
    this.root = new THREE.Group(); this.tilt = new THREE.Group(); this.root.add(this.tilt); scene.add(this.root); this.mesh = gltf.scene; this.tilt.add(this.mesh); this.root.scale.setScalar(1.12);
    this.mat = mat('CHAR', { side: THREE.DoubleSide }); this.mesh.traverse(o => { if (o.isMesh) { o.material = this.mat; o.castShadow = o.receiveShadow = true; o.frustumCulled = false; if (o.name.startsWith('roll')) this.roll = o; } });
    this.mix = new THREE.AnimationMixer(this.mesh); this.act = {}; for (const c of gltf.animations) { const a = this.mix.clipAction(c); this.act[c.name] = a; a.play(); a.setEffectiveWeight(c.name === 'idle' ? 1 : 0); if (['jump', 'land', 'ring'].includes(c.name)) { a.setLoop(THREE.LoopOnce); a.clampWhenFinished = true; } } this.w = Object.fromEntries(Object.keys(this.act).map(k => [k, k === 'idle' ? 1 : 0])); this.state = 'idle';
    // feuille-planeur
    this.leaf = new THREE.Group(); const lm = mat('PLANT', { side: THREE.DoubleSide }); for (const p of kit.leafglider) { const m = new THREE.Mesh(p.g, lm); m.castShadow = true; this.leaf.add(m); } this.leaf.position.set(0, 1.28, .02); this.leaf.scale.setScalar(0); this.tilt.add(this.leaf); this.leafS = 0;
    // écharpe : deux chaînes de Verlet
    this.bones = {}; this.mesh.traverse(o => { if (o.isBone) this.bones[o.name] = o; }); this.scarf = [0, 1].map(k => { const n = 9, g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 2 * 3), 3)); g.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(n * 2 * 3).fill(.577), 3)); const c = new Float32Array(n * 6), uv = new Float32Array(n * 4).fill(0), ix = []; for (let i = 0; i < n; i++) for (let s = 0; s < 2; s++) { const t = i / (n - 1), e = t > .86 ? [1, .86, .62] : [.72 - .12 * s + .1 * t, .055 + .03 * t, .04]; c.set(e, (i * 2 + s) * 3); uv.set([1, 0], (i * 2 + s) * 2); } for (let i = 0; i < n - 1; i++) { const a = i * 2; ix.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); } g.setAttribute('color', new THREE.BufferAttribute(c, 3)); g.setAttribute('uv', new THREE.BufferAttribute(uv.slice(), 2)); g.setAttribute('uv1', new THREE.BufferAttribute(uv, 2)); g.setIndex(ix); const m = new THREE.Mesh(g, this.mat); m.frustumCulled = false; m.castShadow = true; scene.add(m); return { m, n, len: .098 + k * -.012, side: k ? -1 : 1, p: Array.from({ length: n }, () => new THREE.Vector3()), o: Array.from({ length: n }, () => new THREE.Vector3()) }; });
  }
  spawn(p, yaw = Math.PI) { this.pos.copy(p); this.safe.copy(p); this.vel.set(0, 0, 0); this.yaw = yaw; this.root.position.copy(p); this.root.updateMatrixWorld(true); this.scarfInit = false; }
  collide() {
    const p = this.pos; let g = false; seg.start.set(p.x, p.y + R, p.z); seg.end.set(p.x, p.y + H - R, p.z);
    for (let it = 0; it < 3; it++) {
      box.makeEmpty(); box.expandByPoint(seg.start); box.expandByPoint(seg.end); box.min.addScalar(-R); box.max.addScalar(R); let hit = false;
      this.W.bvh.shapecast({ intersectsBounds: b => b.intersectsBox(box), intersectsTriangle: t => { const d = t.closestPointToSegment(seg, v1, v2); if (d < R) { const dep = R - d; nT.subVectors(v2, v1); if (nT.lengthSq() < 1e-10) t.getNormal(nT); else nT.normalize(); if (nT.y > .55) { nT.set(0, 1, 0); seg.start.y += dep * 1.02; seg.end.y += dep * 1.02; g = true; if (this.vel.y < 0) this.vel.y = 0; } else { seg.start.addScaledVector(nT, dep); seg.end.addScaledVector(nT, dep); const vn = this.vel.dot(nT); if (vn < 0) this.vel.addScaledVector(nT, -vn); } hit = true; } } }); if (!hit) break;
    }
    p.set(seg.start.x, seg.start.y - R, seg.start.z);
    // plateformes mobiles (disques)
    this.plat = null; for (const m of this.W.movers || []) { if (!m.on) continue; const dx = p.x - m.p.x, dz = p.z - m.p.z, dy = p.y - m.p.y; if (dx * dx + dz * dz < m.r * m.r && dy < .12 && dy > -.45 && this.vel.y <= .5) { p.y = m.p.y; this.vel.y = Math.max(this.vel.y, 0); g = true; this.plat = m; } }
    return g;
  }
  step(dt, inp) {
    const f = this.vel; let mx = inp.x, mz = inp.z, ml = Math.hypot(mx, mz); if (ml > 1) { mx /= ml; mz /= ml; ml = 1; } if (this.lock > 0) { this.lock -= dt; mx = mz = ml = 0; }
    if (this.plat) this.pos.addScaledVector(this.plat.v, dt);
    const sp = RUN * (this.gliding ? 1.12 : 1), k = this.ground ? (ml > .05 ? 11 : 14) : (ml > .05 ? 5.2 : 1.4); f.x = damp(f.x, mx * sp, k, dt); f.z = damp(f.z, mz * sp, k, dt); if (ml > .05) { const t = Math.atan2(mx, mz); this.lean = damp(this.lean, angd(this.yaw, t) * .5, 8, dt); this.yaw += angd(this.yaw, t) * (1 - Math.exp(-(this.ground ? 13 : 8) * dt)); } else this.lean = damp(this.lean, 0, 8, dt);
    this.buf -= dt; this.coyote -= dt; if (inp.jump) { this.buf = .13; inp.jump = false; }
    if (this.buf > 0 && this.lock <= 0) { if (this.ground || this.coyote > 0) { f.y = JUMP; this.jumps = 1; this.buf = this.coyote = 0; this.ground = false; this.ev.push('jump'); this.set('jump'); } else if (this.jumps < 2) { f.y = JUMP2; this.jumps = 2; this.buf = 0; this.flip = 1; this.ev.push('jump2'); this.set('jump'); } }
    if (!inp.hold && f.y > 4.2 && !this.boost) f.y = damp(f.y, 4.2, 14, dt); if (f.y <= 0) this.boost = 0;
    const wasG = this.gliding; this.gliding = this.canGlide && inp.hold && !this.ground && f.y < 1.0 && this.lock <= 0 || (this.gliding && inp.hold && !this.ground);
    // colonnes de vent
    let up = 0; for (const u of this.W.updrafts || []) if (u.on) { const dx = this.pos.x - u.p.x, dz = this.pos.z - u.p.z; if (dx * dx + dz * dz < u.r * u.r && this.pos.y > u.p.y && this.pos.y < u.top) up = Math.max(up, this.gliding ? 1 : .42); }
    const y0 = f.y; f.y -= G * (f.y > 0 ? 1 : 1.12) * dt; if (up) { const tgt = this.gliding ? 9.2 : 2.5; f.y = damp(f.y, Math.max(f.y, tgt), this.gliding ? 7 : 5, dt); if (this.gliding) this.jumps = Math.min(this.jumps, 1); this.lastDraft = .6; } else if (this.gliding && y0 <= 0) f.y = damp(y0, -2.3, 7, dt); this.lastDraft -= dt; this.up = up; f.y = Math.max(f.y, -26);
    if (this.gliding && !wasG) this.ev.push('glide');
    const vy = f.y; this.pos.addScaledVector(f, dt); const g = this.collide();
    for (const b of this.W.bounces || []) { const dx = this.pos.x - b.p.x, dz = this.pos.z - b.p.z, dy = this.pos.y - b.p.y; if (dx * dx + dz * dz < b.r * b.r && dy < .15 && dy > -.7 && vy < 0) { f.y = b.v; this.boost = 1; this.jumps = 1; this.ground = false; b.k = 1; this.pos.y = b.p.y + .16; this.ev.push('bounce'); this.set('jump'); return; } }
    if (g && f.y <= .01) { if (!this.ground) { if (this.air > .18) { this.squash = Math.min(1, -vy / 14); this.ev.push('land'); if (vy < -7) this.set('land'); } } this.ground = true; this.coyote = .11; this.jumps = 0; this.air = 0; this.gliding = false; this.boost = 0; } else { if (this.ground && this.coyote < .1) this.jumps = Math.max(this.jumps, 0); this.ground = false; this.air += dt; if (this.coyote <= 0 && this.jumps === 0) this.jumps = 1; }
  }
  set(s) { if (this.state === s && !['jump', 'land', 'ring'].includes(s)) return; this.state = s; this.stT = 0; const a = this.act[s]; if (['jump', 'land', 'ring'].includes(s)) a.reset().play(); }
  update(dt, inp) {
    this.acc = Math.min(this.acc + dt, .1); while (this.acc >= STEP) { this.step(STEP, inp); this.acc -= STEP; }
    this.stT = (this.stT || 0) + dt; const hs = Math.hypot(this.vel.x, this.vel.z); let s = this.state;
    if (s === 'ring' && this.stT < 1.35) ; else if (this.force) s = this.force; else if (!this.ground) s = this.gliding ? 'glide' : (s === 'jump' && this.vel.y > -3 && this.stT < .9 ? 'jump' : (this.air > .12 || s === 'glide' ? 'fall' : s)); else if (s === 'land' && this.stT < .22 && hs < 3) ; else s = hs > 4.3 ? 'run' : hs > .5 ? 'walk' : (s === 'land' && this.stT < .5 ? 'land' : 'idle'); if (s !== this.state) this.set(s);
    this.act.run.timeScale = Math.max(.6, hs / RUN) * 1.05; this.act.walk.timeScale = Math.max(.6, hs / 2.6); let tot = 0; for (const n in this.w) { this.w[n] = damp(this.w[n], n === this.state ? 1 : 0, this.state === 'jump' || this.state === 'land' ? 22 : 12, dt); tot += this.w[n]; } for (const n in this.w) this.act[n].setEffectiveWeight(this.w[n] / tot); this.mix.update(dt);
    this.root.position.copy(this.pos); this.root.rotation.y = this.yaw; this.squash = damp(this.squash, 0, 9, dt); const q = this.squash * .24 * Math.cos((1 - this.squash) * 9), st = this.ground ? 0 : Math.max(-.05, Math.min(.08, this.vel.y * .007)); this.mesh.scale.set(1 + q * .6 - st * .5, 1 - q + st, 1 + q * .6 - st * .5);
    if (this.flip > 0) { this.flip = Math.max(0, this.flip - dt * 2.3); const e = 1 - this.flip, k = e * e * (3 - 2 * e); this.tilt.rotation.x = k * Math.PI * 2; this.tilt.position.y = Math.sin(k * Math.PI) * .25 ; const c = .55, a = this.tilt.rotation.x; this.tilt.position.y += c - Math.cos(a) * c; this.tilt.position.z = -Math.sin(a) * c; } else { this.tilt.rotation.x = this.gliding ? .16 + .05 * Math.sin(U.uTime.value * 2) : 0; this.tilt.position.set(0, 0, 0); } this.tilt.rotation.z = -this.lean * (this.gliding ? .55 : .28) * Math.min(1, hs / 5);
    this.leafS = damp(this.leafS, this.gliding ? 1 : 0, 14, dt); this.leaf.visible = this.leafS > .03; const ls = this.leafS * (1 + .08 * Math.sin(this.leafS * 9)); this.leaf.scale.set(ls * 1.25, ls * 1.1, ls * 1.05); this.leaf.rotation.set(.10 + .06 * Math.sin(U.uTime.value * 2.3), 0, .07 * Math.sin(U.uTime.value * 1.9)); if (this.roll) this.roll.visible = this.canGlide && this.leafS < .3;
    U.uPlayer.value.set(this.pos.x, this.pos.y, this.pos.z, 0); this.scarfStep(Math.min(dt, .033));
    if (this.ground && !this.plat) { this.safeT += dt; if (this.safeT > .3 && hs < 9) { if (this.nearEdge()) this.safeT = .2; else { this.safe.copy(this.pos); this.safeT = 0; } } } else this.safeT = 0;
  }
  nearEdge() { const d = [[.9, 0], [-.9, 0], [0, .9], [0, -.9]]; const ray = this.ray ??= new THREE.Ray(); ray.direction.set(0, -1, 0); for (const [x, z] of d) { ray.origin.set(this.pos.x + x, this.pos.y + .8, this.pos.z + z); const h = this.W.bvh.raycastFirst(ray, THREE.DoubleSide); if (!h || h.distance > 2.2) return true; } return false; }
  scarfStep(dt) {
    this.root.updateMatrixWorld(true); const c = this.bones.chest; const t = U.uTime.value; for (const s of this.scarf) {
      const a = v1.set(s.side * .035 + .02, .150, -.115); c.localToWorld(a); if (!this.scarfInit) { s.p.forEach((p, i) => { p.copy(a); p.y -= i * .06; s.o[i].copy(p); }); }
      const wind = 1.5 + Math.sin(t * 1.3) * .8, drag = .93; s.p[0].copy(a); for (let i = 1; i < s.n; i++) { const p = s.p[i], o = s.o[i]; v2.subVectors(p, o).multiplyScalar(drag); o.copy(p); p.add(v2); p.y -= 5.0 * dt * dt * 1.6; p.x += (wind * 2.2 + Math.sin(t * 6 + i * .9 + s.side) * 2.4) * dt * dt * 2; p.z += (-wind + Math.cos(t * 5.1 + i * 1.1 + s.side * 2) * 2.4) * dt * dt * 2; p.addScaledVector(this.vel, -dt * dt * 5); if (this.up) p.y += 22 * dt * dt; }
      const bx = -Math.sin(this.yaw), bz = -Math.cos(this.yaw); for (let it = 0; it < 5; it++) { s.p[0].copy(a); for (let i = 1; i < s.n; i++) { v2.subVectors(s.p[i], s.p[i - 1]); const l = v2.length() || 1e-4; v2.multiplyScalar((l - s.len) / l); if (i > 1) { s.p[i].addScaledVector(v2, -.5); s.p[i - 1].addScaledVector(v2, .5); } else s.p[i].addScaledVector(v2, -1); const q = s.p[i]; const dx = q.x - this.pos.x, dz = q.z - this.pos.z, bk = dx * bx + dz * bz, need = q.y < this.pos.y + .95 ? .27 : .17; if (bk < need && q.y > this.pos.y - .1) { q.x += bx * (need - bk) * .6; q.z += bz * (need - bk) * .6; } } }
      const P = s.m.geometry.attributes.position, N = s.m.geometry.attributes.normal; for (let i = 0; i < s.n; i++) { v2.subVectors(s.p[Math.min(i + 1, s.n - 1)], s.p[Math.max(i - 1, 0)]).normalize(); v3.set(Math.cos(this.yaw), 0, -Math.sin(this.yaw)); v3.addScaledVector(v2, -v3.dot(v2)).normalize(); const w = .036 + .026 * i / s.n; P.setXYZ(i * 2, s.p[i].x + v3.x * w, s.p[i].y + v3.y * w, s.p[i].z + v3.z * w); P.setXYZ(i * 2 + 1, s.p[i].x - v3.x * w, s.p[i].y - v3.y * w, s.p[i].z - v3.z * w); v3.cross(v2); N.setXYZ(i * 2, v3.x, v3.y, v3.z); N.setXYZ(i * 2 + 1, v3.x, v3.y, v3.z); } P.needsUpdate = N.needsUpdate = true;
    } this.scarfInit = true;
  }
}
