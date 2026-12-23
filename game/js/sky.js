// Ciel peint, mer de nuages, eau, cascades
import * as THREE from 'three';
import { U } from './palette.js';
import { COMMON, FOGFN } from './shaders.js';
import { CHAP } from './chapitres.js';

export function makeSky(scene, cloudsTex, seaTex) {
  const K = CHAP.ciel, [X, Z] = K.c, ctr = `vec2(${X.toFixed(1)}, ${Z.toFixed(1)})`;
  const dome = new THREE.Mesh(new THREE.SphereGeometry(1, 48, 32), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, depthTest: false, uniforms: { ...U },
    vertexShader: `varying vec3 vD; void main(){ vD = position; vec4 p = projectionMatrix * mat4(mat3(viewMatrix)) * vec4(position * 10., 1.); gl_Position = p.xyww; }`,
    fragmentShader: `${COMMON} varying vec3 vD; uniform float uStars;
    void main(){ vec3 d = normalize(vD); float az = atan(d.x, -d.z); vec2 q = vec2(az * .95, d.y * 1.9); vec3 b = texture2D(uBrush, q * vec2(.55, 1.3)).rgb; vec3 b2 = texture2D(uBrush, q * vec2(.2, .55) + .3).rgb;
      float y = d.y + (b.r - .5) * .05 + (b2.b - .5) * .10; float s = max(dot(d, uSunDir), 0.);
      vec3 c = mix(uHor, uMid, smoothstep(-.02, .22, y)); c = mix(c, uZen, smoothstep(.12, .72, y)); vec3 warm = uFogB; c = mix(c, warm, pow(s, 6.) * .55 * smoothstep(.75, .0, y)); c += uSunCol * (pow(s, 24.) * .05 + pow(s, 180.) * .16) * (1. - uNight * .6);
      float cir = smoothstep(.50, .80, texture2D(uBrush, q * vec2(.32, 1.9) + vec2(uTime * .0012, 0.)).r) * smoothstep(.40, .62, texture2D(uBrush, q * vec2(.25, .5) + .6).b) * smoothstep(.10, .32, d.y) * smoothstep(.95, .5, d.y); c = mix(c, mix(uHor, vec3(1.), .35) , cir * .34 * (1. - uNight * .6));
      float disc = smoothstep(.99955, .99975, s); float moon = smoothstep(.9988, .9991, s); c += mix(uSunCol * 2.6 * disc, vec3(1.05, 1.1, 1.0) * 1.5 * moon * (.82 + .3 * b.b), step(.9, uNight));
      if (uStars > .01) { vec2 g = vec2(az * 26. * cos(asin(d.y)), d.y * 34.); vec2 id = floor(g); float h = h21(id); vec2 o = vec2(h21(id + 3.1), h21(id + 7.7)) - .5; float r = length(fract(g) - .5 - o * .7); float tw = .6 + .4 * sin(uTime * (1. + h * 3.) + h * 40.); c += vec3(.85, .93, 1.) * smoothstep(.085 * h + .02, .0, r) * step(.62, h) * tw * uStars * smoothstep(.02, .3, d.y) * 1.8;
        float mw = texture2D(uBrush, vec2(d.x * .5 + d.y * .35, d.y * .4 - d.x * .3)).b * smoothstep(.42, .0, abs(d.x * .62 + d.y * .3 - .12 + (b.b - .5) * .2)); c += vec3(.20, .33, .48) * mw * mw * uStars * 1.0; }
      gl_FragColor = vec4(c, 1.); }` }));
  dome.frustumCulled = false; dome.renderOrder = -100; scene.add(dome);

  // plancher de nuages
  const floor = new THREE.Mesh(new THREE.CircleGeometry(1900, 64).rotateX(-Math.PI / 2), new THREE.ShaderMaterial({ uniforms: { ...U, uSea: { value: seaTex } }, depthWrite: false,
    vertexShader: `varying vec3 vP; void main(){ vec4 w = modelMatrix * vec4(position, 1.); vP = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`,
    fragmentShader: `${COMMON}${FOGFN} varying vec3 vP; uniform sampler2D uSea; uniform vec3 uCLit, uCShade, uFloor;
    void main(){ vec2 p = vP.xz * .0030 + uTime * vec2(.0008, .0004); vec3 t = texture2D(uSea, vec2(p.x, -p.y)).rgb; vec2 q = mat2(.8, .6, -.6, .8) * vP.xz * .00135 + .37 + uTime * vec2(.0005, .0002); vec3 t2 = texture2D(uSea, vec2(q.x, -q.y)).rgb; float big = texture2D(uBrush, vP.xz * .0011).b; t = mix(t, t2, smoothstep(.40, .60, big));
      float e = uSunDir.x, n = -uSunDir.z; float l = (e > 0. ? t.r * e : (.74 - t.r) * -e) + (n > 0. ? t.g * n : (.74 - t.g) * -n) + t.b * (.30 + uSunDir.y * .75); l /= abs(e) * .62 + abs(n) * .62 + .30 + uSunDir.y * .75; float d = distance(vP, cameraPosition);
      vec3 c = mix(uCShade * .92, uCLit, smoothstep(.36, .92, l)); c = mix(c, uFloor, .16); vec3 V = (vP - cameraPosition) / d; c = mix(c, mix(uFogA, uHor, .5), smoothstep(140., 1100., d) * .92); c = mix(c, uFogB, pow(max(dot(V, normalize(vec3(uSunDir.x, 0., uSunDir.z))), 0.), 8.) * .4 * smoothstep(100., 900., d)); gl_FragColor = vec4(c, 1.); }` }));
  floor.position.set(X, K.y, Z); floor.renderOrder = -90; if (K.y > -900) scene.add(floor);

  // cumulus rendus dans Blender, rééclairés
  const L = []; let s = 7; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
  const ring = (n, R0, R1, w0, w1, y0, y1, kinds) => { for (let i = 0; i < n; i++) { const a = (i + r() * .8) / n * 6.283, R = R0 + (R1 - R0) * r(), w = w0 + (w1 - w0) * r(); L.push({ a, R, w, y: y0 + (y1 - y0) * r(), k: kinds[Math.floor(r() * kinds.length)], f: r() < .5 ? 1 : 0 }); } };
  for (const q of K.nuages) ring(...q);
  L.sort((a, b) => b.R - a.R);
  const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-.5, 0, 0, .5, 0, 0, .5, 1, 0, -.5, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]);
  g.setAttribute('iA', new THREE.InstancedBufferAttribute(new Float32Array(L.flatMap(c => [X + Math.sin(c.a) * c.R, c.y, Z - Math.cos(c.a) * c.R, c.w])), 4)); g.setAttribute('iB', new THREE.InstancedBufferAttribute(new Float32Array(L.flatMap(c => [c.k, c.f, c.a, c.R])), 4));
  const clouds = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, premultipliedAlpha: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, uniforms: { ...U, uTex: { value: cloudsTex } },
    vertexShader: `${COMMON} attribute vec4 iA, iB; varying vec2 vUv, vQ; varying vec3 vP; varying vec4 vS; varying float vR;
    void main(){ float a = iB.z + uTime * .00042 * (1300. / iB.w); vec2 o = ${ctr}; vec3 c = vec3(o.x + sin(a) * iB.w, iA.y, o.y - cos(a) * iB.w); vec3 f = normalize(vec3(cameraPosition.x - c.x, 0., cameraPosition.z - c.z)); vec3 rt = vec3(f.z, 0., -f.x); float w = iA.w; vec3 p = c + rt * position.x * w + vec3(0., (position.y - .22) * w * .625, 0.);
      float u = position.x + .5; if (iB.y > .5) u = 1. - u; float col = mod(iB.x, 2.), row = floor(iB.x / 2.); vUv = vec2((col + u) * .5, 1. - (row + 1. - position.y) / 3.); vQ = vec2(position.x + .5, position.y); vP = p; vR = iB.w;
      float sr = dot(uSunDir, rt); if (iB.y > .5) sr = -sr; vS = vec4(max(-sr, 0.), max(uSunDir.y, 0.), max(sr, 0.), dot(uSunDir, f)); gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.); }`,
    fragmentShader: `${COMMON} uniform sampler2D uTex; uniform vec3 uCLit, uCShade, uFloor; varying vec2 vUv, vQ; varying vec3 vP; varying vec4 vS; varying float vR;
    void main(){ vec4 t = texture2D(uTex, vUv); if (t.a < .004) discard; float front = vS.w * .5 + .5; vec3 w = vec3(vS.x * 1.15, .30 + vS.y * .85, vS.z * 1.15); float l = dot(t.rgb, w) / (.35 + dot(w, vec3(.62)));  l = smoothstep(.18, .92, l); float body = mix(l * .72, l, front);
      vec3 c = mix(uCShade, uCLit, body); vec3 V = normalize(vP - cameraPosition); float s = max(dot(V, uSunDir), 0.); c += uSunCol * (1. - t.a) * pow(s, 10.) * .55; c += uSunCol * .06 * pow(s, 5.) * (1. - front);
      c = mix(c, mix(uHor, uFloor, .4), smoothstep(.62, .22, vQ.y) * .62); c = mix(c, uFogA, smoothstep(300., 1500., vR) * .30); c = mix(c, uFogB, pow(s, 7.) * .28); gl_FragColor = vec4(c * t.a, t.a); }` }));
  clouds.frustumCulled = false; clouds.renderOrder = -80; scene.add(clouds);
  return { dome, floor, clouds };
}

export const waterMat = () => new THREE.ShaderMaterial({ defines: CHAP.mer ? { MER: 1 } : CHAP.neige ? { GEL: 1 } : {}, transparent: true, uniforms: { ...U, uNear: { value: 0 } },
  vertexShader: `varying vec3 vP; varying vec2 vU; void main(){ vec4 w = modelMatrix * vec4(position, 1.); vP = w.xyz; vU = uv; gl_Position = projectionMatrix * viewMatrix * w; }`,
  fragmentShader: `${COMMON}${FOGFN} varying vec3 vP; varying vec2 vU;
  void main(){ vec2 p = vP.xz; vec3 a = texture2D(uBrush, p * .09 + uTime * vec2(.012, .008)).rgb, b = texture2D(uBrush, p * .16 - uTime * vec2(.010, -.013)).rgb; vec2 r = vec2(a.b - .5, b.b - .5); float dep = clamp(vU.x + r.x * .12, 0., 1.);
    vec3 N = normalize(vec3(r.x * .55, 1., r.y * .55)); vec3 V = normalize(cameraPosition - vP); vec3 R = reflect(-V, N); float fr = pow(1. - max(dot(N, V), 0.), 2.6);
    #ifdef MER
      float big = texture2D(uBrush, p * .013 + uTime * vec2(.002, .0014)).b, D = distance(vP, cameraPosition); vec3 life = lifeAt(vP); N = normalize(mix(N, vec3(0., 1., 0.), smoothstep(20., 160., D) * .8)); R = reflect(-V, N); fr = pow(1. - max(dot(N, V), 0.), 3.2);
      vec3 c = mix(vec3(.46, .92, .78), vec3(.045, .52, .56), smoothstep(.03, .30, dep)); c = mix(c, vec3(.010, .20, .37), smoothstep(.28, .95, dep + (big - .5) * .35)); c = mix(vec3(dot(c, vec3(.3, .5, .2))) * vec3(.86, .88, 1.05), c, .30 + .70 * life.x); c *= uAmb * .85 + uSunCol * .36;
      c += vec3(.10, .55, .50) * (uSunCol * .3) * smoothstep(.62, .78, a.b * .6 + b.r * .4) * smoothstep(.5, .1, dep);
    #else
    vec3 c = mix(vec3(.20, .52, .40), vec3(.010, .125, .175), smoothstep(.03, .62, dep)) * (uAmb * .8 + uSunCol * .34);
    #endif
    vec3 sky = mix(uMid, uZen, smoothstep(.0, .55, R.y)) * .85; sky = mix(sky, uFogB, pow(max(dot(R, uSunDir), 0.), 5.) * .5); float tr = smoothstep(.62, .20, R.y + (a.b - .5) * .8 + sin(p.x * .7 + p.y * .4) * .06);
    #if defined(MER) || defined(GEL)
      tr = 0.;
    #endif
    #ifdef GEL
      c = mix(vec3(.62, .86, .92), vec3(.10, .34, .58), smoothstep(.05, .8, dep)) * (uAmb * .9 + uSunCol * .30); c += vec3(.20, .62, .70) * uNight * .22 * smoothstep(.45, .75, a.g * .6 + b.r * .45);
    #endif
    sky = mix(sky, vec3(.045, .17, .09) * (uAmb + uSunCol * .35), tr * .85); c = mix(c, sky, clamp(.16 + fr * .8, 0., .82));
    c = mix(c, c * 1.22 + .03, smoothstep(.56, .66, a.r) * .5); vec2 sd = normalize(uSunDir.xz + 1e-4), q = vec2(dot(p, sd), dot(p, vec2(-sd.y, sd.x))); vec3 f = texture2D(uBrush, q * vec2(.62, .20) + uTime * vec2(.021, -.009)).rgb, f2 = texture2D(uBrush, q * vec2(.95, .33) - uTime * vec2(.017, .012)).rgb;
    float gz = pow(max(dot(normalize(vec3(R.x, R.y * .8, R.z)), uSunDir), 0.), 6.); float gl = smoothstep(.60, .74, f.r * .42 + f2.g * .38 + a.g * .20 + gz * .05) * gz; c += uSunCol * gl * 1.15; c += uSunCol * gz * .05;
    float sh = smoothstep(.17, .02, vU.x + (b.r - .5) * .12 + sin(uTime * 1.2 + vU.x * 60.) * .012); float ringf = smoothstep(.03, .0, abs(vU.x - .22 - .03 * sin(uTime * .9 + p.x) + (a.r - .5) * .10)) * .5; c = mix(c, (uAmb * .8 + uSunCol * .5), clamp(sh * .85 + ringf, 0., .9) * .9);
    #ifdef MER
      { float wv = texture2D(uBrush, p * vec2(.030, .052) + uTime * vec2(.010, .006)).g, w2 = texture2D(uBrush, p * vec2(.075, .11) - uTime * vec2(.012, .007)).r; float cr = smoothstep(.60, .70, wv * .62 + w2 * .42) * smoothstep(120., 25., D) * smoothstep(.12, .4, dep); c = mix(c, (uAmb * .85 + uSunCol * .5), cr * .26);
        vec2 dp = p - uPlayer.xz; float pr = smoothstep(9., 1., length(dp) + (a.r - .5) * 6.); float bio = uNight * life.x * step(.9, uNight + .0); c += vec3(.06, .85, .78) * bio * (cr * .55 + sh * .75 + ringf * .7 + pr * smoothstep(.48, .66, a.g * .6 + b.r * .45) * .9 + smoothstep(.66, .74, w2) * smoothstep(60., 10., D) * .30); c += vec3(.5, 1., .72) * life.y * .35; }
    #endif
    float d = distance(vP, cameraPosition); c = applyFog(c, vP, d); gl_FragColor = vec4(c, mix(.55, .96, smoothstep(.0, .4, dep)) ); }` });

export const fallMat = () => new THREE.ShaderMaterial({ transparent: true, side: THREE.DoubleSide, depthWrite: false, uniforms: { ...U },
  vertexShader: `varying vec3 vP; varying vec2 vU; void main(){ vec4 w = modelMatrix * vec4(position, 1.); vP = w.xyz; vU = uv; gl_Position = projectionMatrix * viewMatrix * w; }`,
  fragmentShader: `${COMMON}${FOGFN} varying vec3 vP; varying vec2 vU;
  void main(){ float t = 1. - vU.y; float v = t * 1.6; vec3 a = texture2D(uBrush, vec2(v * .8 - uTime * .55, vU.x * .30)).rgb, b = texture2D(uBrush, vec2(v * 1.7 - uTime * .85, vU.x * .62 + .4)).rgb; float st = a.r * .6 + b.g * .4;
    vec3 L = uAmb * .75 + uSunCol * .34; vec3 c = mix(vec3(.22, .62, .66), vec3(1.), smoothstep(.38, .62, st + t * .16)) * L; c += uFogB * smoothstep(.6, .8, st) * .12; float e = smoothstep(1., .72, abs(vU.x) + (a.b - .5) * .5); float al = e * (1. - smoothstep(.35, 1., t + (st - .5) * .5)) * mix(.95, .55 + .45 * step(.5, st), t); al *= smoothstep(.0, .03, t) * .4 + .6;
    float d = distance(vP, cameraPosition); c = applyFog(c, vP, d); gl_FragColor = vec4(c, al * .94); }` });
