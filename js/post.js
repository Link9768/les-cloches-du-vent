// Post-traitement : halo, rayons de soleil, touche « peinture », étalonnage
import * as THREE from 'three';
import { U } from './palette.js';
const VS = `varying vec2 v; void main(){ v = uv; gl_Position = vec4(position.xy, 0., 1.); }`;
export class Post {
  constructor(r) {
    this.r = r; this.cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); this.q = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); this.q.frustumCulled = false; this.paint = 1; this.samples = 4;
    const M = (f, u) => new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: f, uniforms: u, depthTest: false, depthWrite: false });
    this.down = M(`varying vec2 v; uniform sampler2D t; uniform vec2 px; uniform float first; vec3 s(vec2 o){ vec3 c = min(texture2D(t, v + o * px).rgb, 12.); return c; }
      void main(){ vec3 a = s(vec2(-1,-1)), b = s(vec2(1,-1)), c = s(vec2(-1,1)), d = s(vec2(1,1)), e = s(vec2(0)); vec3 k = (a + b + c + d) * .19 + e * .24; if (first > .5) { float l = max(k.r, max(k.g, k.b)); k *= smoothstep(.85, 1.9, l); } gl_FragColor = vec4(k, 1.); }`, { t: { value: null }, px: { value: new THREE.Vector2() }, first: { value: 0 } });
    this.up = M(`varying vec2 v; uniform sampler2D t, h; uniform vec2 px; vec3 s(vec2 o){ return texture2D(t, v + o * px).rgb; } void main(){ vec3 c = s(vec2(0)) * .25 + (s(vec2(1,0)) + s(vec2(-1,0)) + s(vec2(0,1)) + s(vec2(0,-1))) * .125 + (s(vec2(1,1)) + s(vec2(-1,1)) + s(vec2(1,-1)) + s(vec2(-1,-1))) * .0625; gl_FragColor = vec4(c + texture2D(h, v).rgb, 1.); }`, { t: { value: null }, h: { value: null }, px: { value: new THREE.Vector2() } });
    this.mask = M(`varying vec2 v; uniform sampler2D t, d; uniform vec2 sp; uniform float asp; void main(){ float z = texture2D(d, v).r; vec3 c = min(texture2D(t, v).rgb, 3.); float s = step(.99999, z); vec2 q = (v - sp) * vec2(asp, 1.); gl_FragColor = vec4(c * s * exp(-dot(q, q) * 3.2), 1.); }`, { t: { value: null }, d: { value: null }, sp: { value: new THREE.Vector2() }, asp: { value: 1 } });
    this.ray = M(`varying vec2 v; uniform sampler2D t; uniform vec2 sp; uniform float k; void main(){ vec2 d = (sp - v) * k / 10.; vec3 c = vec3(0.); float w = 1., s = 0.; vec2 p = v; for (int i = 0; i < 10; i++) { c += texture2D(t, p).rgb * w; s += w; w *= .93; p += d; } gl_FragColor = vec4(c / s, 1.); }`, { t: { value: null }, sp: { value: new THREE.Vector2() }, k: { value: .5 } });
    // Kuwahara à 8 secteurs légers : aplats et arêtes de pinceau
    this.kuwa = M(`varying vec2 v; uniform sampler2D t; uniform vec2 px; uniform float amt;
      vec3 tm(vec3 c){ return c / (1. + c); } vec3 itm(vec3 c){ return c / max(1. - c, 1e-3); }
      void main(){ vec3 c0 = tm(texture2D(t, v).rgb); vec3 acc = vec3(0.); float wa = 0.; for (int k = 0; k < 8; k++) { float a = float(k) * .785398; vec2 u = vec2(cos(a), sin(a)), w = vec2(-u.y, u.x); vec3 m = c0, s = c0 * c0; vec3 q;
          q = tm(texture2D(t, v + (u * 1.3 + w * .5) * px).rgb); m += q; s += q * q; q = tm(texture2D(t, v + (u * 1.3 - w * .5) * px).rgb); m += q; s += q * q; q = tm(texture2D(t, v + (u * 2.6 + w * .9) * px).rgb); m += q; s += q * q; q = tm(texture2D(t, v + (u * 2.6 - w * .9) * px).rgb); m += q; s += q * q;
          m /= 5.; s = abs(s / 5. - m * m); float g = 1. / (1. + pow(dot(s, vec3(1.)) * 900., 2.2)); acc += m * g; wa += g; } gl_FragColor = vec4(itm(mix(c0, acc / wa, amt)), 1.); }`, { t: { value: null }, px: { value: new THREE.Vector2() }, amt: { value: .85 } });
    this.final = M(`varying vec2 v; uniform sampler2D t, bl, ry; uniform float uExp, uSat, uTime, asp, fade, rk, uNight, foc; uniform vec3 uWarm, uSunCol; uniform sampler2D uBrush;
      float cv(float x){ return (x * (1.9 * x + .22)) / (x * (1.75 * x + .62) + .11); }
      vec3 curve(vec3 x){ float m = max(x.r, max(x.g, x.b)) + 1e-5; vec3 h = x * (cv(m) / m); vec3 p = vec3(cv(x.r), cv(x.g), cv(x.b)); vec3 c = mix(p, h, .62); return mix(c, vec3(1.), smoothstep(1.4, 9., m) * .55); }
      void main(){ vec3 c = texture2D(t, v).rgb; c += texture2D(bl, v).rgb * .075; vec3 ry_ = texture2D(ry, v).rgb; c = c + ry_ * rk * (1. - clamp(c * .35, 0., .8)); c *= uExp * uWarm; float l = dot(c, vec3(.2126, .7152, .0722)); c = max(mix(vec3(l), c, uSat), 0.); c = curve(c);
        vec2 q = (v - .5) * vec2(min(asp, 1.7), 1.); float vg = smoothstep(1.15, .35, length(q)); c *= mix(vec3(.60, .62, .78), vec3(1.), vg); float g = texture2D(uBrush, v * vec2(asp, 1.) * 1.7).g - .5; c *= 1. + g * .045; c = mix(c, vec3(.985, .955, .90), fade);
        c = mix(c * 12.92, 1.055 * pow(max(c, 1e-5), vec3(1. / 2.4)) - .055, step(.0031308, c)); float n = fract(sin(dot(gl_FragCoord.xy, vec2(12.9898, 78.233))) * 43758.5453); gl_FragColor = vec4(c + (n - .5) / 255., 1.); }`,
      { t: { value: null }, bl: { value: null }, ry: { value: null }, asp: { value: 1 }, fade: { value: 0 }, rk: { value: 0 }, foc: { value: 0 }, uExp: U.uExp, uSat: U.uSat, uTime: U.uTime, uWarm: U.uWarm, uSunCol: U.uSunCol, uNight: U.uNight, uBrush: U.uBrush });
  }
  size(w, h) {
    this.w = w; this.h = h; this.dispose(); const o = { type: THREE.HalfFloatType, depthBuffer: false, generateMipmaps: false }; this.hdr = new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, samples: this.samples }); this.hdr.depthTexture = new THREE.DepthTexture(w, h, THREE.UnsignedIntType);
    this.pt = new THREE.WebGLRenderTarget(w, h, o); this.mips = []; this.ups = []; let a = w, b = h; for (let i = 0; i < 6; i++) { a = Math.max(2, a >> 1); b = Math.max(2, b >> 1); this.mips.push(new THREE.WebGLRenderTarget(a, b, o)); if (i < 5) this.ups.push(new THREE.WebGLRenderTarget(a, b, o)); }
    const x = Math.max(2, w >> 2), y = Math.max(2, h >> 2); this.r1 = new THREE.WebGLRenderTarget(x, y, o); this.r2 = new THREE.WebGLRenderTarget(x, y, o);
  }
  dispose() { for (const t of [this.hdr, this.pt, ...(this.mips || []), ...(this.ups || []), this.r1, this.r2]) t?.dispose(); }
  pass(m, target) { this.q.material = m; this.r.setRenderTarget(target); this.r.render(this.q, this.cam); }
  render(scene, camera, fade = 0) {
    const r = this.r; r.setRenderTarget(this.hdr); r.clear(); r.render(scene, camera); let src = this.hdr.texture;
    if (this.paint > 0) { this.kuwa.uniforms.t.value = src; const k = Math.max(1, this.h / 900); this.kuwa.uniforms.px.value.set(k / this.w, k / this.h); this.kuwa.uniforms.amt.value = .85 * this.paint; this.pass(this.kuwa, this.pt); src = this.pt.texture; }
    let t = src, pw = this.w, ph = this.h; this.mips.forEach((m, i) => { this.down.uniforms.t.value = t; this.down.uniforms.px.value.set(1 / pw, 1 / ph); this.down.uniforms.first.value = i ? 0 : 1; this.pass(this.down, m); t = m.texture; pw = m.width; ph = m.height; });
    for (let i = 4; i >= 0; i--) { this.up.uniforms.t.value = i === 4 ? this.mips[5].texture : this.ups[i + 1].texture; this.up.uniforms.h.value = this.mips[i].texture; this.up.uniforms.px.value.set(1 / this.mips[i + 1].width, 1 / this.mips[i + 1].height); this.pass(this.up, this.ups[i]); }
    const s = U.uSunDir.value.clone().multiplyScalar(1000).add(camera.position).project(camera), f = new THREE.Vector3(); camera.getWorldDirection(f); const vis = Math.max(0, f.dot(U.uSunDir.value)); const rk = vis > .1 ? Math.min(1, (vis - .1) * 1.6) * (.22 + U.uNight.value * .05) : 0;
    if (rk > 0) { const sp = new THREE.Vector2(s.x * .5 + .5, s.y * .5 + .5); this.mask.uniforms.t.value = this.hdr.texture; this.mask.uniforms.d.value = this.hdr.depthTexture; this.mask.uniforms.sp.value.copy(sp); this.mask.uniforms.asp.value = this.w / this.h; this.pass(this.mask, this.r1); for (const [k, a, b] of [[.22, this.r1, this.r2], [.5, this.r2, this.r1], [.85, this.r1, this.r2]]) { this.ray.uniforms.t.value = a.texture; this.ray.uniforms.sp.value.copy(sp); this.ray.uniforms.k.value = k; this.pass(this.ray, b); } }
    const F = this.final.uniforms; F.t.value = src; F.bl.value = this.ups[0].texture; F.ry.value = this.r2.texture; F.asp.value = this.w / this.h; F.fade.value = fade; F.rk.value = rk; this.pass(this.final, null);
  }
}
