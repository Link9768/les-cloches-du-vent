// Décors propres à chaque chapitre : puits de lumière, neige, aurore, lâcher de lanternes, éclaboussures, souffle du Gardien
import * as THREE from 'three';
import { U } from './palette.js';
import { COMMON, FOGFN } from './shaders.js';
import { CHAP } from './chapitres.js';
import { T3 } from './world.js';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), rnd = (a, b) => a + Math.random() * (b - a), damp = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt));
const add = { transparent: true, depthWrite: false, blending: THREE.AdditiveBlending };
const quads = (n, f) => { const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); const a = {}; for (let i = 0; i < n; i++) for (const [k, v] of Object.entries(f(i))) (a[k] ??= []).push(...v); for (const k in a) g.setAttribute(k, new THREE.InstancedBufferAttribute(new Float32Array(a[k]), a[k].length / n)); return g; };
const pose = (scene, g, m, o) => { const me = new THREE.Mesh(g, m); me.frustumCulled = false; me.renderOrder = o; scene.add(me); return me; };

export class Decor {
  constructor(scene, W, level, fx) {
    this.W = W; this.fx = fx; this.u = { uC: { value: V() }, uK: { value: 0 }, uLache: { value: 0 }, uAur: { value: 0 } }; this.resp = Object.entries(W.groups).filter(([k]) => k.startsWith('resp')).map(e => e[1]); if (level.coeur) { this.coeur = T3(level.coeur); for (const g of this.resp) { for (const c of g.children) c.position.sub(this.coeur); g.position.copy(this.coeur); } }
    if (level.rayons) this.rayons(scene, level.rayons); if (CHAP.neige) this.neige(scene); if (CHAP.aurore) this.aurore(scene); if (CHAP.lampions) this.lampions(scene);
  }
  // colonnes de lumière qui tombent des frondaisons, dans l'axe du soleil
  rayons(scene, L) {
    const g = quads(L.length * 3, i => { const [x, y, z, r, h] = L[Math.floor(i / 3)], k = i % 3; return { iP: [x + (k - 1) * r * .8, z, -y + (k - 1) * r * .5, r * (k === 1 ? 1 : .55)], iS: [h, i * 1.37] }; });
    pose(scene, g, new THREE.ShaderMaterial({ ...add, side: THREE.DoubleSide, uniforms: { ...U }, vertexShader: `${COMMON} attribute vec4 iP; attribute vec2 iS; varying vec2 q; varying float s, d, y; void main(){ q = position.xy; s = iS.y; float t = position.y * .5 + .5; vec3 ax = normalize(vec3(uSunDir.x * .55, 1., uSunDir.z * .55)); vec3 c = iP.xyz + ax * t * iS.x; vec3 f = normalize(cameraPosition - c); vec3 rt = normalize(cross(ax, f)); vec3 p = c + rt * position.x * iP.w * (1.15 - .35 * t); y = t; d = distance(p, cameraPosition); gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.); }`,
      fragmentShader: `${COMMON} varying vec2 q; varying float s, d, y; void main(){ float n = texture2D(uBrush, vec2(q.x * .11 + s, y * .06 + uTime * .006)).r, n2 = texture2D(uBrush, vec2(q.x * .045 - s, uTime * .010)).b; float a = smoothstep(1., .1, abs(q.x)) * smoothstep(0., .22, y) * smoothstep(1., .72, y) * smoothstep(.30, .72, n * .6 + n2 * .55) * smoothstep(3., 9., d) * smoothstep(110., 60., d); gl_FragColor = vec4((uSunCol * .5 + uFogB * .3) * a * .21 * (1. - .45 * uNight), 1.); }` }), 19);
  }
  neige(scene) {
    const g = quads(900, () => ({ iP: [Math.random(), Math.random(), Math.random(), Math.random()] }));
    pose(scene, g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { ...U, ...this.u }, vertexShader: `${COMMON} attribute vec4 iP; uniform vec3 uC; varying vec2 q; varying float k; void main(){ q = position.xy; vec3 B = vec3(46., 26., 46.); vec3 p = iP.xyz * B + uTime * vec3(.9, -1.15 - iP.w * .7, -.5) + vec3(sin(uTime * .8 + iP.w * 40.), 0., cos(uTime * .7 + iP.x * 40.)) * .7; p.xz += uGust * vec2(5., -3.) * sin(uTime + iP.w * 6.); p = mod(p - uC + B * .5, B) - B * .5 + uC; float d = distance(p, cameraPosition); k = smoothstep(.9, 2.6, d) * smoothstep(23., 14., d) * (.55 + .45 * iP.w); vec4 m = viewMatrix * vec4(p, 1.); m.xy += position.xy * (.022 + .036 * iP.w * iP.w); gl_Position = projectionMatrix * m; }`,
      fragmentShader: `${COMMON} varying vec2 q; varying float k; void main(){ float r = length(q); vec3 c = uAmb * 1.1 + uSunCol * .42 + vec3(.06); gl_FragColor = vec4(c, smoothstep(1., .25, r) * k * .92); }` }), 21);
  }
  aurore(scene) {
    const P = [], Q = [], I = [], R = [[620, -1.25, 2.3, 250, 150, 0], [780, -.55, 2.0, 330, 190, 1.7], [520, -2.0, 1.5, 220, 120, 3.9]]; for (const [r, a0, da, y, h, s] of R) { const b = P.length / 3, n = 90; for (let i = 0; i <= n; i++) { const t = i / n, a = a0 + da * t, rr = r * (1 + .10 * Math.sin(t * 9 + s) + .05 * Math.sin(t * 23 + s)); for (const v of [0, 1]) { P.push(25 + Math.sin(a) * rr, y + h * v + 22 * Math.sin(t * 7 + s), -60 - Math.cos(a) * rr); Q.push(t, v, s); } } for (let i = 0; i < n; i++) { const m = b + i * 2; I.push(m, m + 1, m + 2, m + 1, m + 3, m + 2); } }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('iQ', new THREE.Float32BufferAttribute(Q, 3)); g.setIndex(I);
    pose(scene, g, new THREE.ShaderMaterial({ ...add, side: THREE.DoubleSide, uniforms: { ...U, ...this.u }, vertexShader: `${COMMON} attribute vec3 iQ; varying vec3 q; void main(){ q = iQ; vec3 p = position; p.xz += vec2(sin(uTime * .16 + iQ.x * 11. + iQ.z), cos(uTime * .13 + iQ.x * 9.)) * 22.; p.y += sin(uTime * .21 + iQ.x * 14. + iQ.z) * 10.; gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.); }`,
      fragmentShader: `${COMMON} uniform float uAur; varying vec3 q; void main(){ float n = texture2D(uBrush, vec2(q.x * 1.6 + uTime * .010 + q.z, .3 + uTime * .004)).r, f = texture2D(uBrush, vec2(q.x * 6.5 - uTime * .018, q.y * .12 + q.z)).g, w = texture2D(uBrush, vec2(q.x * .55 - uTime * .006, q.z * .3)).b; float v = q.y; float a = smoothstep(0., .10, v) * pow(1. - v, 1.7) * (.35 + 1.1 * smoothstep(.3, .75, f)) * smoothstep(.28, .68, n * .5 + w * .55) * smoothstep(0., .12, q.x) * smoothstep(1., .88, q.x);
        vec3 c = mix(vec3(.10, 1., .55), vec3(.18, .72, 1.), smoothstep(.05, .42, v)); c = mix(c, vec3(.72, .30, 1.), smoothstep(.30, .85, v)); gl_FragColor = vec4(c * a * uAur * 1.05, 1.); }` }), -85);
  }
  // mille lanternes de papier qui montent au dénouement
  lampions(scene) {
    const [cx, cy, cz] = CHAP.lampions, g = quads(520, i => { const a = Math.random() * 6.283, r = 6 + 90 * Math.pow(Math.random(), .7); return { iP: [cx + Math.cos(a) * r, cy + rnd(-46, -6), cz + Math.sin(a) * r, Math.random()], iS: [rnd(.7, 1.35)] }; });
    this.lamp = pose(scene, g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { ...U, ...this.u }, vertexShader: `${COMMON} attribute vec4 iP; attribute float iS; uniform float uLache; varying vec2 q; varying float k, h; void main(){ q = position.xy; h = iP.w; float t = max(uLache - iP.w * 7., 0.); float y = mod(t * (1.5 + iP.w * .9), 118.); vec3 p = iP.xyz + vec3(sin(uTime * .3 + h * 40.) * 1.6, y, cos(uTime * .26 + h * 30.) * 1.6); k = smoothstep(0., 3., t) * smoothstep(0., 8., y) * smoothstep(118., 96., y); vec4 m = viewMatrix * vec4(p, 1.); float a = sin(uTime * .9 + h * 20.) * .10; m.xy += mat2(cos(a), sin(a), -sin(a), cos(a)) * position.xy * vec2(.62, .78) * iS; gl_Position = projectionMatrix * m; }`,
      fragmentShader: `varying vec2 q; varying float k, h; void main(){ vec2 p = q * vec2(1.25, 1.12); float w = .62 + .20 * p.y - .10 * p.y * p.y; float b = smoothstep(.05, .0, abs(p.x) - w) * smoothstep(1., .94, abs(p.y)); float gl = pow(max(1. - length(q), 0.), 2.); float lum = mix(1.9, .75, smoothstep(-.9, .9, p.y)) * (1. - .30 * smoothstep(.2, .65, abs(p.x))); vec3 c = mix(vec3(1., .50, .16), vec3(1., .72, .34), step(.5, fract(h * 7.))); float rib = 1. - .16 * smoothstep(.86, 1., cos(p.y * 16.)); vec3 col = c * lum * rib * 1.5; float a = max(b, gl * .35) * k; if (a < .004) discard; gl_FragColor = vec4(mix(c * 1.2, col, b), a); }` }), 18); this.lamp.visible = false;
  }
  plouf(p) { const y = CHAP.mer.y ?? 0; for (let i = 0; i < 46; i++) { const a = rnd(0, 6.283), s = rnd(.8, 3.4); this.fx.spark(V(p.x, y + .05, p.z), V(Math.cos(a) * s, rnd(3, 8.5), Math.sin(a) * s), rnd(.6, 1.1), rnd(.10, .26), [.9, 1, 1], -15, .5); } for (let i = 0; i < 26; i++) { const a = i / 26 * 6.283; this.fx.spark(V(p.x + Math.cos(a) * .4, y + .1, p.z + Math.sin(a) * .4), V(Math.cos(a) * 4.4, .2, Math.sin(a) * 4.4), 1.0, .34, [.95, 1, 1], 0, .45); } }
  frappe(i) { if (i === CHAP.cloches - 1) this.fin = 1; }
  update(dt, cam, S) {
    const u = this.u; u.uC.value.copy(cam.position).addScaledVector(cam.getWorldDirection(V()), 10);
    const A = CHAP.aurore; if (A) { const want = this.fin ? A[A.length - 1] : A[Math.min(S.rung, A.length - 1)]; u.uAur.value = damp(u.uAur.value, want, .35, dt); }
    if (this.fin && this.lamp) { this.lamp.visible = true; u.uLache.value += dt; }
    const b = Math.sin(U.uTime.value * .9); for (const g of this.resp) g.scale.set(1 + b * .006, 1 + b * .014, 1 + b * .006);
  }
}
