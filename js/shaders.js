// Ombrage « gouache » : un seul über-shader décliné par matière
import * as THREE from 'three';
import { U } from './palette.js';
import { CHAP } from './chapitres.js';

export const COMMON = /* glsl */`
uniform float uTime, uFog, uNight, uLamp, uGlow, uGust, uFinal; uniform vec3 uSunDir, uSunCol, uAmb, uGnd, uRim, uFogA, uFogB, uZen, uMid, uHor;
uniform vec4 uWave[4]; uniform vec4 uBub, uCut, uHeart; uniform vec3 uStart, uLow; uniform vec4 uLamps[6]; uniform vec4 uPlayer; uniform sampler2D uBrush;
float h21(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
// vie du monde : x = vivant 0..1, y = lueur du front d'onde, z = unités depuis le passage du front
vec3 lifeAt(vec3 p){
  float n = sin(p.x * .7 + p.y * .4) * .7 + sin(p.z * .9 - p.y * .3) * .7;
  float a = smoothstep(uStart.z + 4., uStart.z, length(p.xz - uStart.xy) + n), since = a * 60., g = 0.;
  for (int i = 0; i < 4; i++) { float d = distance(p, uWave[i].xyz) + n, r = uWave[i].w; if (r <= 0.) continue;
    float in_ = step(-p.z, uCut[i]) * step(d, r); since = max(since, in_ * (r - d)); a = max(a, in_ * smoothstep(0., 3.5, r - d));
    g = max(g, exp(-abs(r - d) * .55) * smoothstep(140., 60., r)); }
  for (int i = 0; i < 4; i++) { float d = distance(p, uWave[i].xyz) + n * 1.2, b = uBub[i]; if (b > 0.) { float w = smoothstep(8.5, 6., d) * b; a = min(a, 1. - w); since = min(since, mix(since, max(0., d - 8.), step(d, 8.))); } }
  return vec3(a, g, since);
}
vec3 windAt(vec3 p){
  vec2 w = p.xz * .035 + uTime * vec2(.055, -.035); float g = textureLod(uBrush, w, 1.).b; float gust = smoothstep(.42, .78, g) + uGust;
  float s = sin(uTime * 1.7 + p.x * .6 + p.z * .5) * .35 + sin(uTime * 3.1 + p.x * 1.7 - p.z) * .15; return vec3((gust * .85 + s * .5 + .12), gust, s);
}`;

const VERT = /* glsl */`
#include <common>
#include <skinning_pars_vertex>
#include <shadowmap_pars_vertex>
${COMMON}
attribute vec2 uv1;
varying vec3 vWP, vN, vCol, vLife; varying vec2 vUv, vAux; varying float vFogD, vWind; varying vec3 vOP;
uniform float uSway, uFlap;
#ifdef GRASS
attribute vec4 iPos; attribute vec4 iTint;
#endif
void main(){
  vUv = uv; vAux = uv1; vCol = color.rgb; vec3 transformed = position; vec3 objectNormal = normal; vOP = position; vWind = 0.;
  #include <skinbase_vertex>
  #include <skinnormal_vertex>
  #include <skinning_vertex>
  mat4 im = mat4(1.);
  #ifdef USE_INSTANCING
    im = instanceMatrix;
  #endif
  #ifdef GRASS
    vec3 root = iPos.xyz; vLife = lifeAt(root); float cd = distance(root, cameraPosition);
    float ang = iTint.w * 6.283, cs = cos(ang), sn = sin(ang); float t = uv1.y; float dist = 1. - smoothstep(GFAR * .62, GFAR, cd);
    float sc = iPos.w * smoothstep(.9, 2.7, cd) * mix(.55, 1., vLife.x) * dist * (1. + .35 * vLife.y); transformed.xz = mat2(cs, sn, -sn, cs) * transformed.xz; transformed *= sc * vec3(1. + smoothstep(14., 50., cd) * 1.7, 1., 1. + smoothstep(14., 50., cd) * 1.7);
    vec3 w = windAt(root); float b = t * t * sc; transformed.xz += normalize(vec2(1., -.45)) * w.x * b * .62; transformed.y -= abs(w.x) * b * .16; vWind = w.y * t;
    vec3 dp = root - uPlayer.xyz; float pd = length(dp.xz); float push = (1. - smoothstep(.2, .95, pd)) * step(abs(dp.y), 1.2); transformed.xz += normalize(dp.xz + 1e-4) * push * t * .42; transformed.y *= 1. - .5 * push;
    transformed += root; vCol = iTint.rgb; objectNormal = normalize(vec3(sin(ang * 7.) * .22, 1., cos(ang * 5.) * .22)); vAux = vec2(1., t);
    vec4 wp4 = modelMatrix * vec4(transformed, 1.); vWP = wp4.xyz; vN = objectNormal;
  #else
    vec3 org = (modelMatrix * im * vec4(0., 0., 0., 1.)).xyz;
    #ifdef BLOOM
      vec3 lf = lifeAt(org); float g = clamp((lf.z - h21(org.xz) * 5.) / 5., 0., 1.); float el = g >= 1. ? 1. : 1. + pow(2., -9. * g) * sin((g * 9. - .75) * 2.09) * step(.001, g) - step(g, .001); transformed *= max(el, 0.);
      vec3 wb = windAt(org); transformed.xz += wb.x * .34 * position.y * uv1.y * vec2(1., -.4);
    #endif
    #ifdef FLAP
      float fl = sin(uTime * 2.1 + uFlap * 5. + abs(position.x) * -1.6); transformed.y += fl * position.x * position.x * .42; transformed.y += sin(uTime * 2.1 + uFlap * 5. + position.z * 1.3) * .08; transformed.x *= 1. - .07 * fl * fl;
    #endif
    vec4 wp4 = modelMatrix * im * vec4(transformed, 1.); vN = normalize(mat3(modelMatrix) * mat3(im) * objectNormal);
    #ifdef LEAF
      vec3 w = windAt(wp4.xyz * .6); float k = uv1.y * uSway; vec2 c = vUv * 2. ; c = fract(c) - .5; wp4.xyz += vec3(w.x * .16, sin(uTime * 2.3 + wp4.x * 1.3 + wp4.z) * .05, -w.x * .08) * k; wp4.xyz += (sin(uTime * 3.7 + dot(wp4.xyz, vec3(2.1, 1.3, 1.7))) * .055 * (1. + w.y * 1.6)) * k * vec3(c.y, c.x, -c.y); vWind = w.y;
    #endif
    #ifdef CLOTH
      vec3 w = windAt(wp4.xyz * .3); float k = uv1.y; wp4.xyz += vec3(.5, .10, -.3) * k * (w.x * .8 + sin(uTime * 4.2 + wp4.x * 2.5 + wp4.y * 3.) * .16) ;
    #endif
    vWP = wp4.xyz; vLife = lifeAt(wp4.xyz);
  #endif
  vec4 worldPosition = vec4(vWP, 1.); vec3 transformedNormal = normalize((viewMatrix * vec4(vN, 0.)).xyz); vec4 mvPosition = viewMatrix * worldPosition; vFogD = length(mvPosition.xyz);
  gl_Position = projectionMatrix * mvPosition;
  #include <shadowmap_vertex>
}`;

export const FOGFN = /* glsl */`
vec3 fogCol(vec3 V){ float s = pow(max(dot(V, uSunDir), 0.), 5.); vec3 c = mix(uFogA, uFogB, s * .85); return mix(c, uHor, smoothstep(.0, .25, V.y) * .25); }
vec3 applyFog(vec3 c, vec3 wp, float d){ vec3 V = (wp - cameraPosition) / d; float f = 1. - exp(-max(d - 22., 0.) * uFog); float low = smoothstep(uLow.x, uLow.y, wp.y) ; f = clamp(f + low * uLow.z * smoothstep(8., 60., d), 0., 1.); return mix(c, fogCol(V), min(f, .88)); }`;

const FRAG = /* glsl */`
#if defined(CHAR) || defined(PLANT) || defined(CLOTH) || defined(METAL)
#define RIMK 1.
#else
#define RIMK .32
#endif
#include <common>
#include <packing>
#include <lights_pars_begin>
#include <shadowmap_pars_fragment>
#include <shadowmask_pars_fragment>
${COMMON}${FOGFN}
uniform sampler2D uLeaves; uniform float uDis, uEmit, uAlpha; uniform vec3 uTint, uGeo[7], uBlo[3]; uniform vec4 uWet;
varying vec3 vWP, vN, vCol, vLife; varying vec2 vUv, vAux; varying float vFogD, vWind; varying vec3 vOP;
vec3 tri(vec3 p, vec3 n, float s){ vec3 w = pow(abs(n), vec3(4.)); w /= w.x + w.y + w.z; return texture2D(uBrush, p.zy * s).rgb * w.x + texture2D(uBrush, p.xz * s).rgb * w.y + texture2D(uBrush, p.xy * s).rgb * w.z; }
vec3 bump(vec3 N, vec3 p, float s, float k){ vec3 a = abs(N); vec3 U_, W_; vec2 q; if (a.y > a.x && a.y > a.z) { q = p.xz; U_ = vec3(1., 0., 0.); W_ = vec3(0., 0., 1.); } else if (a.x > a.z) { q = p.zy; U_ = vec3(0., 0., 1.); W_ = vec3(0., 1., 0.); } else { q = p.xy; U_ = vec3(1., 0., 0.); W_ = vec3(0., 1., 0.); }
  q *= s; float e = .012, h = texture2D(uBrush, q, 1.).r, hu = texture2D(uBrush, q + vec2(e, 0.), 1.).r, hv = texture2D(uBrush, q + vec2(0., e), 1.).r; return normalize(N - ((hu - h) * U_ + (hv - h) * W_) * k * smoothstep(60., 8., vFogD)); }
void main(){
  vec3 N = normalize(vN); vec3 V = normalize(cameraPosition - vWP); vec3 alb = vCol * uTint; float ao = vAux.x, sss = 0., wrap = .0, gloss = 0.; vec3 emit = vec3(0.); float alpha = 1.;
  #ifdef DOUBLE_SIDED
    if (!gl_FrontFacing) N = -N;
  #endif
  #if defined(LEAF) || defined(CORE)   // le feuillage s'efface devant la caméra
    { vec3 cp = uPlayer.xyz + vec3(0., .8, 0.) - cameraPosition, fp = vWP - cameraPosition; float pl = length(cp), al = dot(fp, cp / pl); float rd = length(fp - cp / pl * al); float vis = smoothstep(1.1, 3.4, vFogD); if (pl < 14. && al < pl - .5) vis = min(vis, smoothstep(.55, 1.5, rd)); if (vis < fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))) + .004) discard; }
  #endif
  #if defined(LEAF)
    vec4 tx = texture2D(uLeaves, vUv); alpha = tx.a; float w = fwidth(alpha); alpha = clamp((alpha - .42) / max(w, .0001) + .5, 0., 1.); if (alpha < .5) discard; N = normalize(vN);
    alb *= mix(.52, 1.42, tx.r); alb = mix(alb, alb * vec3(1.16, 1.08, .62), smoothstep(.55, .95, tx.r)); alb *= mix(1.18, 1., smoothstep(0., .5, tx.g)); ao *= mix(.62, 1., tx.b); sss = .85; wrap = .18;
    #ifdef CANOPY
      float ht = clamp((vWP.y - uHeart.y - 3.) / 18., 0., 1.); float tone = clamp(.10 + tx.r * .34 + ht * .34 + N.y * .20 + (texture2D(uBrush, vWP.xz * .045 + vWP.y * .03).r - .5) * .9, 0., 1.); vec3 fl = mix(mix(uBlo[0], uBlo[1], smoothstep(0., .5, tone)), uBlo[2], smoothstep(.42, 1., tone)); alb = mix(alb, fl, uFinal * smoothstep(.0, 1., vLife.x) * step(h21(floor(vWP.xz * .8)), uFinal * 1.02));
    #endif
  #elif defined(GRASS)
    alb *= vec3(.72, .87, 1.05); float t = vAux.y; vec3 g3 = texture2D(uBrush, vWP.xz * .11).rgb; alb *= mix(.44, .84, t) * (.78 + .40 * g3.r); alb = mix(alb, alb * vec3(1.18, 1.06, .80), t * .45); alb += vWind * vec3(.055, .082, .028) * (1. + uNight * -.7); ao = mix(.55, 1., t); sss = .55 * t; wrap = .15; N = normalize(vec3(vN.x, 1., vN.z));
  #elif defined(TERRAIN)
    vec3 b1 = tri(vWP, N, .11), b2 = tri(vWP * vec3(1., .55, 1.), N, .29); float st = b1.r * .65 + b2.r * .35;
    vec3 grass = alb * vec3(.72, .87, 1.05) * (.42 + .44 * st) ; grass = mix(grass, grass * vec3(1.22, 1.12, .7), smoothstep(.5, .8, b2.g) * .5);
    float strata = sin(vWP.y * 1.5 + b1.b * 5. + vWP.x * .12) * .5 + .5; vec3 rock = mix(uGeo[0], uGeo[1], clamp(st * 1.1 - .12 + strata * .22, 0., 1.)); rock = mix(rock, uGeo[2], smoothstep(.56, .86, b2.r + N.y * .22) * .6); rock = mix(rock, uGeo[3], smoothstep(.35, .7, N.y + (b1.g - .5) * .8) * .75);
    vec3 dirt = mix(uGeo[4], uGeo[5], st); dirt = mix(dirt, uGeo[6], smoothstep(.62, .8, b2.g) * .5);
    float pm = smoothstep(.34, .60, vUv.x + (b1.r - .5) * .62 + (b2.g - .5) * .3), rm = smoothstep(.36, .62, vAux.y + (b1.r - .5) * .75 + (b2.r - .5) * .35);
    alb = mix(grass, dirt, pm); alb = mix(alb, alb * vec3(.62, .60, .42), smoothstep(.05, .5, pm) * smoothstep(1., .5, pm) * .6); alb = mix(alb, rock, rm); N = bump(N, vWP * vec3(1., .7, 1.), .16, 2.4 * rm + .5); alb = mix(alb, vec3(.62, .52, .34) * (.6 + .6 * st), smoothstep(uWet.w + .32, uWet.w, vWP.y) * step(distance(vWP.xz, uWet.xy), uWet.z) * (1. - rm * .5));
  #elif defined(PAINT) || defined(CORE)
    vec3 b1 = tri(vWP, N, .21), b2 = tri(vWP, N, .55); float st = b1.r * .55 + b2.r * .45;
    #ifdef CORE
      alb = mix(alb, uBlo[0] * .9, uFinal * vLife.x * step(distance(vWP.xz, uHeart.xz), uHeart.w) * step(uHeart.y, vWP.y));
    #endif
    alb *= .72 + .56 * st; alb = mix(alb, alb * vec3(1.18, 1.08, .86), smoothstep(.55, .8, b2.g) * .55);
    N = bump(N, vWP, .21, 1.25);
    #ifdef SHELFGLOW
      emit += vec3(.25, .95, .82) * vAux.y * (.12 + 1.35 * uNight) * vLife.x;
    #endif
  #elif defined(METAL)
    vec3 R = reflect(-V, N); float s = tri(vOP, N, .8).r; alb *= .75 + .5 * s; float sk = smoothstep(-.3, .6, R.y + (s - .5) * .5); emit += alb * mix(uGnd, uAmb, sk) * .55; gloss = 1.;
  #elif defined(CORRUPT)
    vec3 b1 = tri(vOP, N, .35); float th = b1.b * .6 + b1.r * .4; if (th < uDis * 1.12 - .06) discard; float e = smoothstep(.10, .0, th - uDis * 1.12 + .06) * step(.001, uDis); float pulse = .65 + .35 * sin(uTime * 2.2 + vOP.y * 2.4 + vOP.x); emit += vec3(1., .20, .07) * vAux.y * 2.6 * pulse; emit += vec3(1., .72, .35) * e * 4.; alb *= .6 + .8 * b1.r;
  #elif defined(PLANT)
    alb *= .84 + .32 * texture2D(uBrush, vOP.xz * .7 + vOP.xy * .3).r; sss = .5; wrap = .15; ao = 1.;
  #elif defined(CLOTH)
    alb *= .86 + .28 * tri(vWP, N, .5).r; sss = .6; wrap = .12;
  #elif defined(CHAR)
    vec3 b = tri(vOP * 1.0, N, 1.3); alb *= .90 + .20 * b.r; wrap = .12; sss = .12 ;
  #endif
  #if defined(SNOW) && !defined(CHAR) && !defined(CORRUPT) && !defined(CLOTH) && !defined(PLANT) && !defined(GRASS) && !defined(METAL) && !defined(BLOOM)
    { vec3 q1 = tri(vWP, N, .16), q2 = tri(vWP, N, .47);
    #ifdef TERRAIN
      float th = .46, on = 1. - rm * .55 - pm * .75; 
    #elif defined(LEAF)
      float th = .10, on = .9 * smoothstep(.15, .6, tx.r + .15);
    #else
      float th = .52, on = 1.;
    #endif
      float sn = smoothstep(th, th + .26, normalize(vN).y + (q1.r - .5) * .7 + (q2.g - .5) * .35) * on; vec3 sc = mix(vec3(.50, .64, .90), vec3(.93, .96, 1.), clamp(q1.r * .7 + q2.r * .55 - .02, 0., 1.)); alb = mix(alb, sc, sn); ao = mix(ao, 1., sn * .25);
      vec2 gc = floor(vWP.xz * 46.); float sp = step(.986, h21(gc)) * pow(max(sin(h21(gc + 7.) * 40. + dot(V, vec3(31., 17., 23.))), 0.), 14.); emit += vec3(.8, .92, 1.) * sp * sn * smoothstep(14., 3., vFogD) * (uSunCol * .5 + .12); }
  #endif
  // le monde endormi : mauve brumeux, pâle
  float dead = (1. - vLife.x);
  #if !defined(CHAR) && !defined(CORRUPT)
    float lum = dot(alb, vec3(.3, .59, .11)); vec3 sleep = mix(vec3(.13, .125, .20), vec3(.60, .56, .66), clamp(lum * 1.7, 0., 1.)); alb = mix(alb, mix(sleep, alb, .18), dead * .92);
  #endif
  // lumière
  float br = tri(vWP, N, .17).r - .5; float ndl = dot(N, uSunDir) + wrap; float sh = getShadowMask();
  float cl = texture2D(uBrush, vWP.xz * .0065 + uTime * vec2(.0035, -.002)).b; float cs = mix(1., smoothstep(.36, .56, cl), .55 * (1. - uNight));
  #if defined(LEAF) || defined(GRASS)
    float k = ndl + br * .18;
  #else
    float k = ndl + br * .30;
  #endif
  float lit = smoothstep(-.10, .46, k); float L = lit * sh * cs; float band = smoothstep(-.12, .12, k) * smoothstep(.5, .12, k) * sh;
  vec3 amb = mix(uGnd, uAmb, clamp(N.y * .5 + .5 + br * .3, 0., 1.)) * mix(.30, 1., ao);
  vec3 c = alb * (amb + uSunCol * L * mix(ao, 1., .55)); c += alb * uSunCol * vec3(1., .42, .22) * band * .16 * cs;
  float back = pow(max(dot(-V, uSunDir), 0.), 3.); c += alb * uSunCol * sss * (back * .9 + .10) * mix(.35, 1., sh) * cs * vec3(1.05, 1.0, .55);
  float fr = pow(1. - max(dot(N, V), 0.), 3.); 
  #if !defined(GRASS) && !defined(LEAF)
    c += (alb * .7 + .3 * min(vec3(1.), alb * 3.)) * uRim * fr * (.35 + .65 * max(dot(N, uSunDir) * .5 + .5, 0.)) * mix(.25, 1., sh) * ao * RIMK;
  #endif
  #ifdef METAL
    vec3 H = normalize(uSunDir + V); c += uSunCol * (pow(max(dot(N, H), 0.), 60.) * 1.1 + smoothstep(.86, .95, dot(N, H)) * .22) * sh;
  #endif
  if (uLamp > 0.) for (int i = 0; i < 6; i++) { vec3 d = uLamps[i].xyz - vWP; float r = length(d); float a = uLamps[i].w * uLamp / (1. + r * r * .42) * smoothstep(9., 3., r); c += alb * vec3(1., .56, .22) * a * (clamp(dot(N, d / max(r, .01)) * .6 + .4, 0., 1.)) * 3.4; }
  c += vec3(.55, 1., .72) * vLife.y * (.55 + alb * 1.4) * smoothstep(2., 20., vFogD);
  #ifdef GLOW
    float fl = .9 + .1 * sin(uTime * 7. + vWP.x * 3.) * sin(uTime * 4.3 + vWP.z * 5.); c = c * .35 + vCol * uGlow * fl * 1.35;
  #endif
  #ifdef RUNE
    c = vec3(.30, .95, .86) * (.35 + 1.5 * vLife.x * (.75 + .25 * sin(uTime * 1.6 + vWP.x))) * (1. + uNight * 1.1);
  #endif
  c += emit + uTint * uEmit; c = applyFog(c, vWP, vFogD); gl_FragColor = vec4(c, uAlpha);
}`;

const pool = {};
export function mat(kind, { defs = {}, side = THREE.FrontSide, uni = {}, share = true, transparent = false } = {}) {
  const key = kind + JSON.stringify(defs) + side + transparent; if (share && pool[key]) return pool[key];
  const defines = { [kind]: 1, ...defs, ...(CHAP.neige ? { SNOW: 1 } : {}) };
  const m = new THREE.ShaderMaterial({ vertexShader: VERT, fragmentShader: FRAG, defines, vertexColors: true, lights: true, side, transparent,
    uniforms: { ...THREE.UniformsUtils.clone(THREE.UniformsLib.lights), ...U, uSway: { value: 1 }, uFlap: { value: 0 }, uDis: { value: 0 }, uEmit: { value: 0 }, uAlpha: { value: 1 }, uTint: { value: new THREE.Color(1, 1, 1) }, ...uni } });
  if (share) pool[key] = m; return m;
}
export const MAT = {
  terrain: () => mat('TERRAIN'), paint: () => mat('PAINT'), core: () => mat('CORE'), leaf: () => mat('LEAF', { side: THREE.DoubleSide }), plant: () => mat('PLANT', { side: THREE.DoubleSide }),
  cloth: () => mat('CLOTH', { side: THREE.DoubleSide }), glow: () => mat('GLOW'), rune: () => mat('RUNE'), metal: () => mat('METAL'),
};
