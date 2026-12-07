// Video-agnostic 3D film compiler. Reads a film JSON (units -> scene, camera, lights, objects, tracks)
// and its asset directory, and draws any film time t deterministically: window.film.seek(t).
// Nothing in this file knows what a particular film shows: every placement, timing, word, colour and
// motion is read from JSON; every image, font and sound comes from the asset folder.
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { TextGeometry } from 'three/addons/geometries/TextGeometry.js';
import { TTFLoader } from 'three/addons/loaders/TTFLoader.js';
import { Font } from 'three/addons/loaders/FontLoader.js';
import { mergeVertices } from 'three/addons/utils/BufferGeometryUtils.js';

// ---------------------------------------------------------------- utilities
const D2R = Math.PI / 180;
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, u) => a + (b - a) * u;
const smooth = (a, b, x) => { const u = clamp((x - a) / (b - a)); return u * u * (3 - 2 * u); };
function rng(seed) { let s = (seed >>> 0) || 1; return () => { s ^= s << 13; s >>>= 0; s ^= s >> 17; s ^= s << 5; s >>>= 0; return s / 4294967296; }; }
function hash(i, k = 0) { let x = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return x - Math.floor(x); }

export const EASE = {
  linear: u => u,
  hold: u => (u < 1 ? 0 : 1),
  in: u => u * u * u,
  out: u => 1 - Math.pow(1 - u, 3),
  inOut: u => (u < .5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2),
  inOutSine: u => -(Math.cos(Math.PI * u) - 1) / 2,
  outQuint: u => 1 - Math.pow(1 - u, 5),
  inOutQuint: u => (u < .5 ? 16 * u ** 5 : 1 - Math.pow(-2 * u + 2, 5) / 2),
  outExpo: u => (u >= 1 ? 1 : 1 - Math.pow(2, -10 * u)),
  inExpo: u => (u <= 0 ? 0 : Math.pow(2, 10 * u - 10)),
  outBack: u => { const c = 1.6; return 1 + (c + 1) * Math.pow(u - 1, 3) + c * Math.pow(u - 1, 2); },
  inBack: u => { const c = 1.4; return (c + 1) * u * u * u - c * u * u; },
  // anticipation + overshoot: a small counter-move then a settle (motion craft section 4)
  antic: u => { const c = 1.3; return u < .5 ? (Math.pow(2 * u, 2) * ((c * 1.5 + 1) * 2 * u - c * 1.5)) / 2 : (Math.pow(2 * u - 2, 2) * ((c * 1.5 + 1) * (u * 2 - 2) + c * 1.5) + 2) / 2; },
  bounce: u => { const n = 7.5625, d = 2.75; if (u < 1 / d) return n * u * u; if (u < 2 / d) return n * (u -= 1.5 / d) * u + .75; if (u < 2.5 / d) return n * (u -= 2.25 / d) * u + .9375; return n * (u -= 2.625 / d) * u + .984375; },
};
const ease = (name, u) => (EASE[name] || EASE.inOut)(clamp(u));

const isArr = Array.isArray;
function mixVal(a, b, u) { if (isArr(a)) return a.map((v, i) => lerp(v, b[i], u)); if (typeof a === 'number') return lerp(a, b, u); return u < 1 ? a : b; }
function catmull(p0, p1, p2, p3, u) { const u2 = u * u, u3 = u2 * u; return .5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u2 + (-p0 + 3 * p1 - 3 * p2 + p3) * u3); }

// A track is [[t, value, ease?], ...]; the ease on key i shapes the move from key i-1 to key i.
// A track given as {spline:true, keys:[...]} passes through the keys on a Catmull-Rom curve (arcs, not corners).
function evalTrack(tr, t) {
  const spline = !isArr(tr) && tr.spline; const k = isArr(tr) ? tr : tr.keys;
  if (t <= k[0][0]) return k[0][1];
  if (t >= k[k.length - 1][0]) return k[k.length - 1][1];
  let i = 1; while (k[i][0] < t) i++;
  const a = k[i - 1], b = k[i]; const u = ease(b[2] || 'inOut', (t - a[0]) / (b[0] - a[0] || 1));
  if (!spline || !isArr(a[1])) return mixVal(a[1], b[1], u);
  const p0 = (k[i - 2] || a)[1], p3 = (k[i + 1] || b)[1];
  return a[1].map((_, j) => catmull(p0[j], a[1][j], b[1][j], p3[j], u));
}
const tv = (v, t, d) => (v === undefined ? d : (isArr(v) && isArr(v[0])) || (v && !isArr(v) && v.keys) ? evalTrack(v, t) : v);

// ---------------------------------------------------------------- asset loading
const BASE = new URL('.', document.baseURI).href;
let FILM, ASSETDIR;
const TEX = {}, FONTS3D = {};
const loader = new THREE.TextureLoader();
async function loadFontFace(name, file) { const f = new FontFace(name, `url(${ASSETDIR}${file})`); await f.load(); document.fonts.add(f); }
async function loadFont3D(name, file) {
  const json = await new Promise((res, rej) => new TTFLoader().load(ASSETDIR + file, res, null, rej));
  FONTS3D[name] = new Font(json);
}

// Procedural texture generators: generic recipes parameterised entirely by JSON.
const TEXGEN = {
  // grid of cells, each lit or dark: building windows, rack LEDs, keyboard keys...
  cells(p) {
    const c = document.createElement('canvas'); c.width = p.w || 512; c.height = p.h || 512; const g = c.getContext('2d');
    g.fillStyle = p.bg || '#000'; g.fillRect(0, 0, c.width, c.height);
    const R = rng(p.seed || 1); const [nx, ny] = p.grid; const cw = c.width / nx, ch = c.height / ny; const m = p.margin || [.2, .2];
    for (let y = 0; y < ny; y++) for (let x = 0; x < nx; x++) {
      const r = R(); let col = null; let acc = 0;
      for (const [prob, colr] of p.colors) { acc += prob; if (r < acc) { col = colr; break; } }
      if (!col) continue; g.fillStyle = col; g.globalAlpha = p.alphaJitter ? 1 - R() * p.alphaJitter : 1;
      g.fillRect(x * cw + cw * m[0] / 2, y * ch + ch * m[1] / 2, cw * (1 - m[0]), ch * (1 - m[1]));
    }
    return c;
  },
  // fractal value noise in a palette, stretched for grain (wood, paper, concrete)
  noise(p) {
    const W = p.w || 512, H = p.h || 512; const c = document.createElement('canvas'); c.width = W; c.height = H; const g = c.getContext('2d');
    const im = g.createImageData(W, H); const R = rng(p.seed || 3); const N = 64; const grid = Array.from({ length: N * N }, () => R());
    const v = (x, y) => { const xi = Math.floor(x), yi = Math.floor(y), xf = x - xi, yf = y - yi; const s = (i, j) => grid[((j % N + N) % N) * N + ((i % N + N) % N)]; const a = s(xi, yi), b = s(xi + 1, yi), cc = s(xi, yi + 1), d = s(xi + 1, yi + 1); const u = xf * xf * (3 - 2 * xf), w = yf * yf * (3 - 2 * yf); return lerp(lerp(a, b, u), lerp(cc, d, u), w); };
    const [sx, sy] = p.scale || [8, 8]; const cols = p.palette.map(h => new THREE.Color(h));
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
      let n = 0, amp = .5, f = 1; for (let o = 0; o < (p.octaves || 4); o++) { n += amp * v(x / W * sx * f, y / H * sy * f); amp *= .5; f *= 2; }
      if (p.rings) n = (n * p.rings) % 1;
      const t = clamp(n) * (cols.length - 1); const i0 = Math.floor(t), i1 = Math.min(cols.length - 1, i0 + 1); const col = cols[i0].clone().lerp(cols[i1], t - i0);
      const k = (y * W + x) * 4; im.data[k] = col.r * 255; im.data[k + 1] = col.g * 255; im.data[k + 2] = col.b * 255; im.data[k + 3] = 255;
    }
    g.putImageData(im, 0, 0); return c;
  },
  // a tiny 2D drawing language: paper pages, screens, signs. ops: rect, text, line, circle, image, para
  canvas(p) {
    const c = document.createElement('canvas'); c.width = p.w || 1024; c.height = p.h || 1024; const g = c.getContext('2d');
    if (p.bg) { g.fillStyle = p.bg; g.fillRect(0, 0, c.width, c.height); }
    drawOps(g, p.ops || [], 1, c);
    return c;
  },
  // soft radial gradient (glows, light pools, vignettes)
  radial(p) {
    const c = document.createElement('canvas'); c.width = c.height = p.size || 256; const g = c.getContext('2d');
    const gr = g.createRadialGradient(c.width / 2, c.height / 2, 0, c.width / 2, c.height / 2, c.width / 2);
    for (const [o, col] of p.stops) gr.addColorStop(o, col); g.fillStyle = gr; g.fillRect(0, 0, c.width, c.height); return c;
  },
  linear(p) {
    const c = document.createElement('canvas'); c.width = p.w || 4; c.height = p.h || 256; const g = c.getContext('2d');
    const gr = g.createLinearGradient(0, 0, p.horizontal ? c.width : 0, p.horizontal ? 0 : c.height);
    for (const [o, col] of p.stops) gr.addColorStop(o, col); g.fillStyle = gr; g.fillRect(0, 0, c.width, c.height); return c;
  },
};
function wrapText(g, text, maxW) { const words = String(text).split(' '); const lines = []; let line = ''; for (const w of words) { const t = line ? line + ' ' + w : w; if (g.measureText(t).width > maxW && line) { lines.push(line); line = w; } else line = t; } if (line) lines.push(line); return lines; }
function drawOps(g, ops, reveal = 1, c) {
  for (const o of ops) {
    g.save(); g.globalAlpha = o.alpha ?? 1;
    if (o.op === 'rect') { g.fillStyle = o.fill || '#000'; if (o.r) { g.beginPath(); g.roundRect(o.x, o.y, o.w, o.h, o.r); g.fill(); if (o.stroke) { g.strokeStyle = o.stroke; g.lineWidth = o.lw || 2; g.stroke(); } } else { if (o.fill) g.fillRect(o.x, o.y, o.w, o.h); if (o.stroke) { g.strokeStyle = o.stroke; g.lineWidth = o.lw || 2; g.strokeRect(o.x, o.y, o.w, o.h); } } }
    else if (o.op === 'text' || o.op === 'para') {
      g.font = o.font; g.fillStyle = o.fill || '#000'; g.textAlign = o.align || 'left'; g.textBaseline = o.baseline || 'alphabetic';
      if (o.letterSpacing) g.letterSpacing = o.letterSpacing + 'px';
      const lines = o.op === 'para' ? wrapText(g, o.text, o.w) : String(o.text).split('\n');
      lines.forEach((l, i) => g.fillText(l, o.x, o.y + i * (o.lh || 0)));
    }
    else if (o.op === 'line') { g.strokeStyle = o.stroke || '#000'; g.lineWidth = o.lw || 2; g.lineCap = 'round'; g.beginPath(); o.pts.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.stroke(); }
    else if (o.op === 'circle') { g.beginPath(); g.arc(o.x, o.y, o.r, 0, Math.PI * 2); if (o.fill) { g.fillStyle = o.fill; g.fill(); } if (o.stroke) { g.strokeStyle = o.stroke; g.lineWidth = o.lw || 2; g.stroke(); } }
    else if (o.op === 'bars') { const R = rng(o.seed || 9); for (let i = 0; i < o.n; i++) { const h = (o.min + R() * (o.max - o.min)); g.fillStyle = o.fill; g.fillRect(o.x + i * o.step, o.y - h / 2, o.bw, h); } }
    else if (o.op === 'grad') { const gr = g.createLinearGradient(o.x0 || 0, o.y0 || 0, o.x1 || 0, o.y1 ?? c.height); for (const [q, col] of o.stops) gr.addColorStop(q, col); g.fillStyle = gr; g.fillRect(o.x || 0, o.y || 0, o.w || c.width, o.h || c.height); }
    else if (o.op === 'skyline') { const R = rng(o.seed || 3); let x = 0; while (x < c.width) { const w = o.minW + R() * (o.maxW - o.minW), h = o.minH + R() * (o.maxH - o.minH); g.fillStyle = o.fill; g.fillRect(x, o.base - h, w, h); if (o.lit) { g.fillStyle = o.lit; for (let yy = o.base - h + 6; yy < o.base - 4; yy += 9) for (let xx = x + 3; xx < x + w - 3; xx += 7) if (R() < (o.litP || .3)) g.fillRect(xx, yy, 3, 4); } x += w + (o.gap || 1); } }
    else if (o.op === 'image') { const im = TEX[o.src]?.image; if (im) g.drawImage(im, o.x, o.y, o.w, o.h); }
    g.restore();
  }
}
function canvasTex(c, p = {}) { const t = new THREE.CanvasTexture(c); t.colorSpace = p.linear ? THREE.NoColorSpace : THREE.SRGBColorSpace; t.anisotropy = 8; if (p.repeat) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...p.repeat); } return t; }
async function loadTextures(spec) {
  for (const [id, p] of Object.entries(spec || {})) {
    let t;
    if (p.file) { t = await loader.loadAsync(ASSETDIR + p.file); t.colorSpace = p.linear ? THREE.NoColorSpace : THREE.SRGBColorSpace; t.anisotropy = 8; if (p.repeat) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...p.repeat); } }
    else t = canvasTex(TEXGEN[p.gen](p), p);
    TEX[id] = t;
  }
}

// ---------------------------------------------------------------- materials & geometry
function makeMat(m = {}) {
  const T = { std: THREE.MeshStandardMaterial, phys: THREE.MeshPhysicalMaterial, basic: THREE.MeshBasicMaterial, lambert: THREE.MeshLambertMaterial };
  const o = {};
  for (const [k, v] of Object.entries(m)) {
    if (k === 'type' || k === 'fresnel') continue;
    if (['color', 'emissive', 'sheenColor', 'attenuationColor', 'specularColor'].includes(k)) o[k] = new THREE.Color(v);
    else if (k.endsWith('Map') || k === 'map') o[k] = TEX[v];
    else if (k === 'side') o[k] = { double: THREE.DoubleSide, back: THREE.BackSide, front: THREE.FrontSide }[v];
    else if (k === 'blending') o[k] = { add: THREE.AdditiveBlending, normal: THREE.NormalBlending }[v];
    else if (k === 'normalScale') o[k] = new THREE.Vector2(v, v);
    else o[k] = v;
  }
  if (m.fresnel) return fresnelMat(m);
  const mat = new (T[m.type || 'std'])(o);
  return mat;
}
function fresnelMat(m) {
  return new THREE.ShaderMaterial({
    uniforms: { uColor: { value: new THREE.Color(m.color || '#6af') }, uPow: { value: m.power || 3 }, uOpacity: { value: m.opacity ?? 1 } },
    vertexShader: 'varying vec3 vN; varying vec3 vV; void main(){ vec4 mv = modelViewMatrix*vec4(position,1.); vN = normalize(normalMatrix*normal); vV = normalize(-mv.xyz); gl_Position = projectionMatrix*mv; }',
    fragmentShader: 'uniform vec3 uColor; uniform float uPow; uniform float uOpacity; varying vec3 vN; varying vec3 vV; void main(){ float f = pow(1.-abs(dot(vN,vV)), uPow); gl_FragColor = vec4(uColor*f, f*uOpacity); }',
    transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, side: m.side === 'back' ? THREE.BackSide : THREE.FrontSide,
  });
}
function makeGeo(g) {
  const a = g.args || [];
  switch (g.type) {
    case 'box': return new THREE.BoxGeometry(...a);
    case 'roundbox': return new RoundedBoxGeometry(a[0], a[1], a[2], a[4] || 3, a[3] || 0.05);
    case 'sphere': return new THREE.SphereGeometry(a[0], a[1] || 64, a[2] || 32);
    case 'plane': return new THREE.PlaneGeometry(...a);
    case 'cyl': return new THREE.CylinderGeometry(...a);
    case 'cone': return new THREE.ConeGeometry(...a);
    case 'torus': return new THREE.TorusGeometry(...a);
    case 'circle': return new THREE.CircleGeometry(...a);
    case 'ring': return new THREE.RingGeometry(...a);
    case 'lathe': return new THREE.LatheGeometry(g.points.map(([x, y]) => new THREE.Vector2(x, y)), g.segments || 48);
    case 'tube': { const c = new THREE.CatmullRomCurve3(g.points.map(p => new THREE.Vector3(...p))); return new THREE.TubeGeometry(c, g.segments || 64, g.radius || .05, g.radial || 8, false); }
    case 'extrude': { const s = new THREE.Shape(g.points.map(([x, y]) => new THREE.Vector2(x, y))); return new THREE.ExtrudeGeometry(s, { depth: g.depth || .1, bevelEnabled: !!g.bevel, bevelSize: g.bevel || 0, bevelThickness: g.bevel || 0, bevelSegments: 3 }); }
  }
  throw new Error('geo ' + g.type);
}

// ---------------------------------------------------------------- token atlas (all tile words of the film)
const ATLAS = { cols: 8, rows: 64, cw: 512, ch: 128, index: new Map(), tex: null, widths: [] };
function buildAtlas(words, style) {
  const c = document.createElement('canvas'); c.width = ATLAS.cols * ATLAS.cw; c.height = ATLAS.rows * ATLAS.ch; const g = c.getContext('2d');
  g.fillStyle = style.face; g.fillRect(0, 0, c.width, c.height);
  let i = 0;
  for (const w of words) {
    if (ATLAS.index.has(w)) continue; if (i >= ATLAS.cols * ATLAS.rows) throw new Error('atlas full');
    const x = (i % ATLAS.cols) * ATLAS.cw, y = Math.floor(i / ATLAS.cols) * ATLAS.ch;
    g.font = style.font; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = style.ink;
    let size = parseFloat(style.font.match(/(\d+(?:\.\d+)?)px/)[1]); const fam = style.font.replace(/^.*?px\s*/, ''); const wt = style.font.split(' ')[0];
    g.font = `${wt} ${size}px ${fam}`; let tw = g.measureText(w).width; const maxW = ATLAS.cw * .9;
    if (tw > maxW) { size *= maxW / tw; g.font = `${wt} ${size}px ${fam}`; tw = g.measureText(w).width; }
    g.fillText(w, x + ATLAS.cw / 2, y + ATLAS.ch / 2 + size * .04);
    ATLAS.index.set(w, i); ATLAS.widths[i] = tw / ATLAS.ch; i++;
  }
  window.__atlas = c; ATLAS.tex = canvasTex(c); ATLAS.tex.generateMipmaps = true; ATLAS.tex.minFilter = THREE.LinearMipmapLinearFilter; ATLAS.tex.anisotropy = 16;
}
function atlasUV(w) { const i = ATLAS.index.get(w) ?? 0; return [(i % ATLAS.cols) / ATLAS.cols, 1 - (Math.floor(i / ATLAS.cols) + 1) / ATLAS.rows, 1 / ATLAS.cols, 1 / ATLAS.rows]; }
// tile aspect (width/height) for a word, from its measured ink width
function tileAspect(w, minA = 1, pad = .55) { const i = ATLAS.index.get(w) ?? 0; return Math.max(minA, (ATLAS.widths[i] || 1) + pad); }

// InstancedMesh of rounded tiles whose +z face shows a word from the atlas. Per instance: uv rect, glow, alpha.
function tileMesh(n, style) {
  const geo = new RoundedBoxGeometry(1, 1, style.depth || .22, 3, style.bevel || .08);
  const iuv = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4); const iglow = new THREE.InstancedBufferAttribute(new Float32Array(n * 2), 2);
  geo.setAttribute('iUV', iuv); geo.setAttribute('iGlow', iglow);
  const mat = new THREE.MeshStandardMaterial({ map: ATLAS.tex, color: new THREE.Color(style.tint || '#ffffff'), roughness: style.roughness ?? .45, metalness: style.metalness ?? 0, emissive: new THREE.Color(style.glow || '#ff9a2e'), emissiveIntensity: 1, transparent: true, envMapIntensity: style.env ?? 1 });
  const edge = new THREE.Color(style.edge || '#ffb347');
  mat.onBeforeCompile = sh => {
    sh.uniforms.uEdge = { value: edge };
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 iUV; attribute vec2 iGlow; varying vec4 vUVr; varying vec2 vGlow; varying float vFace; varying vec2 vLocal;')
      .replace('#include <uv_vertex>', '#include <uv_vertex>\n vUVr = iUV; vGlow = iGlow; vFace = normal.z; vLocal = position.xy;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nuniform vec3 uEdge; varying vec4 vUVr; varying vec2 vGlow; varying float vFace; varying vec2 vLocal;')
      .replace('#include <map_fragment>', `
        float face = step(0.7, vFace);
        vec2 fuv = clamp(vLocal + 0.5, 0.0, 1.0);
        vec4 tx = texture2D(map, vUVr.xy + fuv * vUVr.zw);
        diffuseColor.rgb *= mix(uEdge, tx.rgb, face);
        diffuseColor.a *= vGlow.y; if (diffuseColor.a < 0.02) discard;`)
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
        float ink = 1.0 - smoothstep(0.15, 0.6, dot(tx.rgb, vec3(0.333)) );
        totalEmissiveRadiance *= vGlow.x * mix(1.0, 0.55*(1.0-ink), face);`);
  };
  mat.customProgramCacheKey = () => 'tile';
  const m = new THREE.InstancedMesh(geo, mat, n); m.castShadow = !!style.shadow; m.receiveShadow = false; m.frustumCulled = false;
  m.userData.iuv = iuv; m.userData.iglow = iglow;
  return m;
}
const _m4 = new THREE.Matrix4(), _q = new THREE.Quaternion(), _e = new THREE.Euler(), _v = new THREE.Vector3(), _s = new THREE.Vector3();
function setTile(m, i, pos, rot, scl, word, glow, alpha) {
  _e.set(rot[0], rot[1], rot[2]); _q.setFromEuler(_e); _s.set(scl[0], scl[1], scl[2]);
  _m4.compose(_v.set(pos[0], pos[1], pos[2]), _q, _s); m.setMatrixAt(i, _m4);
  if (word !== undefined) {
    // show only the centre of the word's atlas cell that matches the tile's own aspect, so letters keep their shape
    const uv = atlasUV(word); const cellA = ATLAS.cw / ATLAS.ch; const a = Math.min(cellA, scl[0] / Math.max(1e-6, scl[1]));
    const f = a / cellA; uv[0] += uv[2] * (1 - f) / 2; uv[2] *= f; m.userData.iuv.setXYZW(i, ...uv);
  }
  m.userData.iglow.setXY(i, glow, alpha);
}
function tileDone(m) { m.instanceMatrix.needsUpdate = true; m.userData.iuv.needsUpdate = true; m.userData.iglow.needsUpdate = true; }

// rasterise text to target points (for swarms forming words or numbers)
function textPoints(text, font, n, width, seed = 7) {
  const c = document.createElement('canvas'); const g = c.getContext('2d'); g.font = font;
  const lines = text.split('\n'); const lh = parseFloat(font.match(/(\d+)px/)[1]) * 1.05;
  c.width = Math.ceil(Math.max(...lines.map(l => g.measureText(l).width)) + lh); c.height = Math.ceil(lh * (lines.length + 1));
  g.fillStyle = '#000'; g.fillRect(0, 0, c.width, c.height); g.fillStyle = '#fff'; g.font = font; g.textAlign = 'center'; g.textBaseline = 'middle';
  lines.forEach((l, i) => g.fillText(l, c.width / 2, c.height / 2 + (i - (lines.length - 1) / 2) * lh));
  const d = g.getImageData(0, 0, c.width, c.height).data; const pts = []; let minx = 1e9, maxx = -1e9, miny = 1e9, maxy = -1e9;
  const step = 4;
  for (let y = 0; y < c.height; y += step) for (let x = 0; x < c.width; x += step) if (d[(y * c.width + x) * 4] > 128) { pts.push([x, y]); minx = Math.min(minx, x); maxx = Math.max(maxx, x); miny = Math.min(miny, y); maxy = Math.max(maxy, y); }
  const R = rng(seed); const sc = width / (maxx - minx); const cx = (minx + maxx) / 2, cy = (miny + maxy) / 2;
  const out = []; for (let i = 0; i < n; i++) { const p = pts[Math.floor(R() * pts.length)]; out.push([(p[0] - cx) * sc, -(p[1] - cy) * sc, (R() - .5) * sc * 6]); }
  return out;
}

// ---------------------------------------------------------------- builders (generic components)
const BUILD = {};
// a single mesh
BUILD.mesh = (o) => { const m = new THREE.Mesh(makeGeo(o.geo), makeMat(o.mat)); m.castShadow = !!o.castShadow; m.receiveShadow = !!o.receiveShadow; return { obj: m }; };
BUILD.group = () => ({ obj: new THREE.Group() });

// instanced set laid out on a grid (racks, books, buildings, blocks of tokens).
// p.reveal (0..1) shows instances in p.order; p.grow raises them out of the floor.
BUILD.inst = (o) => {
  const L = o.layout; const R = rng(o.seed || 11); const items = [];
  const [nx, ny, nz] = L.grid; const [sx, sy, sz] = L.spacing;
  for (let z = 0; z < nz; z++) for (let y = 0; y < ny; y++) for (let x = 0; x < nx; x++) {
    if (L.skip && L.skip.some(([a, b, c, d]) => x >= a && x <= b && z >= c && z <= d)) continue;
    if (L.keep !== undefined && R() > L.keep) continue;
    const size = o.size.map((v, i) => v * (1 + (o.sizeJitter ? (R() * 2 - 1) * o.sizeJitter[i] : 0)));
    const pos = [(x - (nx - 1) / 2) * sx + (L.jitter ? (R() - .5) * L.jitter[0] : 0), y * sy + (L.base === 'center' ? -(ny - 1) / 2 * sy : size[1] / 2), (z - (nz - 1) / 2) * sz + (L.jitter ? (R() - .5) * L.jitter[2] : 0)];
    items.push({ pos, size, x, y, z, r: R(), col: o.palette ? o.palette[Math.floor(R() * o.palette.length)] : null, rotY: o.rotJitter ? (R() - .5) * o.rotJitter * D2R : 0 });
  }
  const geo = makeGeo(o.geo || { type: 'box', args: [1, 1, 1] }); const mat = makeMat(o.mat);
  const m = new THREE.InstancedMesh(geo, mat, items.length); m.castShadow = !!o.castShadow; m.receiveShadow = !!o.receiveShadow;
  if (o.palette) items.forEach((it, i) => m.setColorAt(i, new THREE.Color(it.col)));
  const order = o.order || 'y';
  const key = it => order === 'random' ? it.r : order === 'x' ? it.x / nx + it.r * .01 : order === 'z' ? it.z / nz : order === 'dist' ? Math.hypot(it.pos[0], it.pos[2]) : it.y / ny + it.x / nx * .01 + it.z / nz * .001;
  const sorted = items.map((it, i) => [key(it), i]).sort((a, b) => a[0] - b[0]); const rank = new Array(items.length); sorted.forEach(([, i], r) => (rank[i] = r / Math.max(1, items.length - 1)));
  const update = (t, P) => {
    const rev = P.reveal ?? 1, grow = P.grow ?? 1, soft = P.soft ?? .08;
    items.forEach((it, i) => {
      const u = clamp((rev * (1 + soft) - rank[i]) / soft); const e = ease('out', u);
      const g = it.size[1] * grow; _s.set(it.size[0] * (e > 0 ? 1 : 1e-4), Math.max(1e-4, g) * e, it.size[2] * (e > 0 ? 1 : 1e-4));
      _q.setFromEuler(_e.set(0, it.rotY, 0)); _m4.compose(_v.set(it.pos[0], it.pos[1] - it.size[1] / 2 + g * e / 2, it.pos[2]), _q, _s); m.setMatrixAt(i, _m4);
    }); m.instanceMatrix.needsUpdate = true;
  };
  return { obj: m, update };
};

// token tiles in a row (a sentence): each word drops/rises in at its time, can flip to another word, can leave.
BUILD.tiles = (o) => {
  const W = o.words; const n = W.length; const m = tileMesh(n, o.style || FILM.tileStyle);
  const h = o.height || 1, gap = o.gap ?? .25; const widths = W.map(w => (o.fixedWidth || tileAspect(w.to ? (tileAspect(w.to) > tileAspect(w.w) ? w.to : w.w) : w.w, o.minAspect || 1.2)) * h);
  let total = widths.reduce((a, b) => a + b, 0) + gap * (n - 1); let x = o.align === 'left' ? 0 : -total / 2; const xs = widths.map(w => { const c = x + w / 2; x += w + gap; return c; });
  const update = (t, P) => {
    W.forEach((w, i) => {
      const at = w.at ?? o.at ?? 0, dur = w.dur ?? o.dur ?? .6; const u = clamp((t - at) / dur); const ent = w.enter || o.enter || 'drop';
      let p = [w.p ? w.p[0] : xs[i], w.p ? w.p[1] : 0, w.p ? w.p[2] : 0], r = [0, 0, 0], s = 1, a = 1, word = w.w;
      if (ent === 'drop') { p[1] += (1 - ease('bounce', u)) * (o.dropH || 3) * h; r[0] = (1 - ease('out', u)) * -0.6; a = smooth(0, .15, u); }
      else if (ent === 'rise') { p[1] -= (1 - ease('outBack', u)) * 1.2 * h; a = smooth(0, .3, u); }
      else if (ent === 'pop') { s = ease('outBack', u); a = smooth(0, .2, u); }
      else if (ent === 'fly') { const f = w.from || o.from || [0, 0, 8]; const e = ease('outQuint', u); p = p.map((v, j) => lerp(f[j] + (hash(i, j) - .5) * 4, v, e)); r = [(1 - e) * 3 * (hash(i, 5) - .5), (1 - e) * 4 * (hash(i, 6) - .5), 0]; a = smooth(0, .2, u); }
      if (u <= 0) a = 0;
      if (w.flipAt !== undefined) { const fu = clamp((t - w.flipAt) / (o.flipDur || .5)); r[0] += ease('inOut', fu) * Math.PI * 2; if (fu > .5) word = w.to; }
      if (w.outAt !== undefined || o.outAt !== undefined) { const oa = w.outAt ?? o.outAt; const ou = clamp((t - oa) / (o.outDur || .5)); const e = ease('in', ou); p[1] += e * (o.outDy ?? 2) * h; p[2] += e * (o.outDz ?? 0); a *= 1 - e; }
      const glow = (w.glow ?? o.glow ?? .25) * (P.glow ?? 1) + (w.hiAt !== undefined ? smooth(w.hiAt, w.hiAt + .2, t) * (1 - smooth(w.hiAt + (w.hiDur || 1.2), w.hiAt + (w.hiDur || 1.2) + .4, t)) * 2.5 : 0);
      setTile(m, i, p, r, [widths[i] * s, h * s, h * s], word, glow, a * (P.opacity ?? 1));
    }); tileDone(m);
  };
  return { obj: m, update, xs, widths, height: h };
};

// a stream of tiles flowing along a curve (the token stream). Deterministic in t.
BUILD.stream = (o) => {
  const curve = new THREE.CatmullRomCurve3(o.points.map(p => new THREE.Vector3(...p)), !!o.closed); const len = curve.getLength();
  const n = o.count; const m = tileMesh(n, o.style || FILM.tileStyle); const h = o.height || .25; const words = o.words; const R = rng(o.seed || 5);
  const lane = Array.from({ length: n }, () => [(R() - .5) * (o.spread?.[0] ?? .3), (R() - .5) * (o.spread?.[1] ?? .1)]);
  const wob = Array.from({ length: n }, () => R() * 6.28);
  const wd = Array.from({ length: n }, (_, i) => words[i % words.length]);
  const aspect = wd.map(w => tileAspect(w, 1.2) * h);
  const tan = new THREE.Vector3(), nrm = new THREE.Vector3(), bin = new THREE.Vector3(), up = new THREE.Vector3(0, 1, 0), q = new THREE.Quaternion(), mtx = new THREE.Matrix4();
  const update = (t, P) => {
    // distance travelled is the integral of speed, so it is computed from the flow track (keys), not sampled state
    const travel = P.travel ?? (t * (o.speed || 2));
    for (let i = 0; i < n; i++) {
      let u = ((i / n) + travel / len) % 1; if (u < 0) u += 1; if (!o.closed && o.oneShot && (i / n + travel / len) > 1) { setTile(m, i, [0, -999, 0], [0, 0, 0], [1e-4, 1e-4, 1e-4], undefined, 0, 0); continue; }
      const p = curve.getPointAt(u); curve.getTangentAt(u, tan);
      bin.crossVectors(tan, up).normalize(); if (bin.lengthSq() < .01) bin.set(1, 0, 0); nrm.crossVectors(bin, tan).normalize();
      const wl = Math.sin(t * 1.3 + wob[i]) * (o.wobble ?? .02);
      p.addScaledVector(bin, lane[i][0]).addScaledVector(nrm, lane[i][1] + wl);
      // the word faces whichever side of the stream the camera is on, and always reads left to right
      const zf = bin.clone(); if (CUR_CAM && zf.dot(_v.copy(CUR_CAM.position).sub(p)) < 0) zf.negate();
      if (o.faceUp) zf.copy(nrm);
      const yf = o.faceUp ? tan.clone().negate() : nrm.clone(); const xf = yf.clone().cross(zf);
      mtx.makeBasis(xf, yf, zf); q.setFromRotationMatrix(mtx);
      _e.setFromQuaternion(q);
      const fadeEnds = smooth(0, .04, u) * (1 - smooth(.96, 1, u));
      const vis = o.closed ? 1 : fadeEnds; const dens = (P.density ?? 1) >= hash(i, 3) ? 1 : 0;
      setTile(m, i, [p.x, p.y, p.z], [_e.x, _e.y, _e.z], [aspect[i], h, h], wd[i], (o.glow ?? 1) * (P.glow ?? 1), vis * dens * (P.opacity ?? 1));
    } tileDone(m);
  };
  return { obj: m, update, curve };
};

// a swarm of tiles that leaves a source volume and forms text (numbers, words), then can scatter again.
BUILD.swarm = (o) => {
  const n = o.count; const m = tileMesh(n, o.style || FILM.tileStyle); const R = rng(o.seed || 21); const h = o.height || .12;
  const target = textPoints(o.text, o.font, n, o.width, o.seed || 7);
  const src = Array.from({ length: n }, () => o.from.box ? [lerp(o.from.box[0][0], o.from.box[1][0], R()), lerp(o.from.box[0][1], o.from.box[1][1], R()), lerp(o.from.box[0][2], o.from.box[1][2], R())] : [0, 0, 0]);
  const delay = target.map(p => (o.stagger || .8) * (o.staggerBy === 'x' ? (p[0] / o.width + .5) : R()));
  const ctrl = src.map((s, i) => [lerp(s[0], target[i][0], .5) + (R() - .5) * (o.arc || 3), Math.max(s[1], target[i][1]) + (o.lift ?? 2) + R() * 2, lerp(s[2], target[i][2], .5) + (R() - .5) * (o.arc || 3)]);
  const words = o.words; const spin = src.map(() => [R() * 6, R() * 6, R() * 6]);
  const update = (t, P) => {
    const F = P.form ?? 0, S = P.scatter ?? 0;
    for (let i = 0; i < n; i++) {
      const u = ease('inOutQuint', clamp((F * (1 + (o.stagger || .8)) - delay[i]))); const b = (1 - u);
      const s = src[i], c = ctrl[i], g = target[i];
      // quadratic Bezier: tiles travel on arcs (motion craft: arcs)
      let p = [0, 1, 2].map(j => b * b * s[j] + 2 * b * u * c[j] + u * u * g[j]);
      const jit = (o.live ?? .03) * u; p = p.map((v, j) => v + Math.sin(t * 1.7 + i * .37 + j * 2) * jit);
      if (S > 0) { const e = ease('in', clamp(S * 1.3 - hash(i, 9) * .3)); const d = [g[0] * .3 + (hash(i, 1) - .5) * 30, (hash(i, 2) - .2) * 18, (hash(i, 4) - .5) * 30]; p = p.map((v, j) => v + d[j] * e); }
      const r = spin[i].map(v => v * b + (S > 0 ? v * S * 2 : 0));
      const a = (P.opacity ?? 1) * (o.from.hidden ? smooth(0, .08, F * (1 + (o.stagger || .8)) - delay[i]) : 1) * (1 - smooth(.7, 1, S));
      setTile(m, i, p, r, [h * (o.aspect || 1.6), h, h * .5], words[i % words.length], (o.glow ?? 1.4) * (P.glow ?? 1), a);
    } tileDone(m);
  };
  return { obj: m, update };
};

// extruded 3D type (titles, hero numbers). p.reveal staggers the letters in.
BUILD.text3d = (o) => {
  const font = FONTS3D[o.font]; const grp = new THREE.Group(); const mat = makeMat(o.mat); const letters = [];
  const lines = String(o.text).split('\n'); const lh = o.size * (o.lineHeight || 1.15);
  lines.forEach((line, li) => {
    const geos = []; let x = 0; const chars = [...line];
    const full = new TextGeometry(line, { font, size: o.size, depth: o.depth || o.size * .2, curveSegments: 6, bevelEnabled: true, bevelThickness: o.bevel ?? o.size * .03, bevelSize: o.bevel ?? o.size * .02, bevelSegments: 3 }); full.computeBoundingBox(); const W = full.boundingBox.max.x - full.boundingBox.min.x; full.dispose();
    let off = o.align === 'left' ? 0 : o.align === 'right' ? -W : -W / 2;
    for (let k = 0; k < chars.length; k++) {
      const pre = new TextGeometry(line.slice(0, k + 1), { font, size: o.size, depth: .001, curveSegments: 2, bevelEnabled: false }); pre.computeBoundingBox();
      const ch = chars[k]; if (ch === ' ') { pre.dispose(); continue; }
      const g = new TextGeometry(ch, { font, size: o.size, depth: o.depth || o.size * .2, curveSegments: 6, bevelEnabled: true, bevelThickness: o.bevel ?? o.size * .03, bevelSize: o.bevel ?? o.size * .02, bevelSegments: 3 }); g.computeBoundingBox();
      const cw = g.boundingBox.max.x - g.boundingBox.min.x; const right = pre.boundingBox.max.x; pre.dispose();
      g.translate(-g.boundingBox.min.x - cw / 2, 0, -(o.depth || o.size * .2) / 2);
      const mesh = new THREE.Mesh(g, mat); mesh.castShadow = !!o.castShadow; const home = [off + right - cw / 2, -li * lh, 0];
      mesh.position.set(...home); grp.add(mesh); letters.push({ mesh, home, k: letters.length });
    }
  });
  const N = letters.length;
  const update = (t, P) => {
    const rev = P.reveal ?? 1; const st = o.stagger ?? .6;
    letters.forEach((L, i) => {
      const u = clamp((rev * (1 + st) - (i / Math.max(1, N - 1)) * st)); const e = ease(o.ease || 'outBack', u);
      L.mesh.visible = u > 0; L.mesh.scale.setScalar(Math.max(1e-4, e));
      L.mesh.position.set(L.home[0], L.home[1] + (1 - ease('out', u)) * (o.rise ?? o.size * .8), L.home[2]);
      L.mesh.rotation.x = (1 - ease('out', u)) * (o.tilt ?? -1.2);
    });
  };
  return { obj: grp, update };
};

// flat readable text on a plane (labels, captions inside the scene). Height in world units; p.reveal types it on.
BUILD.label = (o) => {
  const px = o.px || 160; const c = document.createElement('canvas'); const g = c.getContext('2d');
  const font = `${o.weight || 600} ${px}px ${o.family || 'Inter'}`; g.font = font; const lines = String(o.text).split('\n');
  const tw = Math.max(...lines.map(l => g.measureText(l).width)); const pad = px * (o.pad ?? .35); const lh = px * 1.2;
  c.width = Math.ceil(tw + pad * 2); c.height = Math.ceil(lh * lines.length + pad * 2);
  const tex = canvasTex(c); const aspect = c.width / c.height; const hWorld = o.height * c.height / lh; const wWorld = hWorld * aspect;
  const geo = new THREE.PlaneGeometry(wWorld, hWorld);
  const mat = new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false, toneMapped: false, side: THREE.DoubleSide });
  const mesh = new THREE.Mesh(geo, mat); if (o.anchor === 'left') geo.translate(wWorld / 2 - pad / c.height * hWorld, 0, 0); if (o.anchor === 'right') geo.translate(-wWorld / 2 + pad / c.height * hWorld, 0, 0);
  mesh.renderOrder = o.renderOrder ?? 10; if (o.depthTest !== true) mat.depthTest = false;
  let last = -1;
  const draw = (rev) => {
    g.clearRect(0, 0, c.width, c.height);
    if (o.bg && rev > 0) { g.save(); g.globalAlpha = Math.min(1, rev * 6); g.fillStyle = o.bg; g.beginPath(); g.roundRect(0, 0, c.width, c.height, px * .3); g.fill(); g.restore(); }
    g.font = font; g.textBaseline = 'middle'; g.textAlign = o.anchor === 'left' ? 'left' : o.anchor === 'right' ? 'right' : 'center';
    const total = lines.join('').length; let shown = Math.round(rev * total);
    lines.forEach((l, i) => {
      const s = l.slice(0, Math.max(0, shown)); shown -= l.length;
      const x = o.anchor === 'left' ? pad : o.anchor === 'right' ? c.width - pad : c.width / 2; const y = pad + lh * (i + .5);
      if (o.shadow) { g.fillStyle = o.shadow; g.fillText(s, x + px * .04, y + px * .05); }
      g.fillStyle = (o.colors && o.colors[i]) || o.color || '#fff';
      if (o.anchor === 'right' && rev < 1) { g.textAlign = 'left'; g.fillText(s, c.width - pad - g.measureText(l).width, y); g.textAlign = 'right'; } else if (o.anchor !== 'left' && rev < 1) { g.textAlign = 'left'; g.fillText(s, (c.width - g.measureText(l).width) / 2, y); g.textAlign = 'center'; } else g.fillText(s, x, y);
    });
    tex.needsUpdate = true;
  };
  draw(1);
  const update = (t, P) => { const r = Math.round((P.reveal ?? 1) * 200) / 200; if (r !== last) { draw(r); last = r; } mat.opacity = P.opacity ?? 1; if (o.billboard && CUR_CAM) mesh.quaternion.copy(CUR_CAM.quaternion); };
  return { obj: mesh, update };
};

BUILD.card = (o) => {
  const px = o.px || 120; const c = document.createElement('canvas'); const g = c.getContext('2d'); const font = `${o.weight || 600} ${px}px ${o.family || 'Inter Display'}`;
  g.font = font; const lines = String(o.text).split('\n'); const lh = px * 1.22; const pad = px * .55;
  const tw = Math.max(...lines.map(l => g.measureText(l).width)); c.width = Math.ceil(Math.max(tw + pad * 2, (o.minWidthPx || 0))); c.height = Math.ceil(lh * lines.length + pad * 1.6);
  g.fillStyle = o.paper || '#f3ead8'; g.fillRect(0, 0, c.width, c.height);
  if (o.rule) { g.fillStyle = o.rule; g.fillRect(pad * .5, c.height - pad * .45, c.width - pad, Math.max(3, px * .05)); }
  g.font = font; g.textBaseline = 'middle'; g.textAlign = o.align === 'left' ? 'left' : 'center';
  lines.forEach((l, i) => { g.fillStyle = (o.colors && o.colors[i]) || o.ink || '#22201c'; g.fillText(l, o.align === 'left' ? pad : c.width / 2, pad * .8 + lh * (i + .5)); });
  const tex = canvasTex(c); const H = o.height * c.height / lh; const W = H * c.width / c.height; const T = o.thick || H * .02;
  const face = new THREE.MeshStandardMaterial({ map: tex, roughness: .85 }); const side = new THREE.MeshStandardMaterial({ color: new THREE.Color(o.paper || '#f3ead8').multiplyScalar(.8), roughness: .9 });
  const geo = new THREE.BoxGeometry(W, H, T); geo.translate(0, H / 2, 0);
  const card = new THREE.Mesh(geo, [side, side, side, side, face, side]); card.castShadow = true; card.receiveShadow = true;
  const pivot = new THREE.Group(); pivot.add(card);
  if (o.pole) { const pl = new THREE.Mesh(new THREE.CylinderGeometry(H * .03, H * .03, o.pole, 10), new THREE.MeshStandardMaterial({ color: o.poleColor || '#b08a5a', roughness: .6 })); pl.position.set(0, -o.pole / 2, -T); pl.castShadow = true; pivot.add(pl); }
  else if (o.stand !== false) { const st = new THREE.Mesh(new THREE.BoxGeometry(W * .35, H * .05, H * .3), new THREE.MeshStandardMaterial({ color: o.standColor || '#2a2622', roughness: .5, metalness: .3 })); st.position.set(0, H * .025, -T * 2); st.castShadow = true; pivot.add(st); card.position.y = H * .04; }
  const update = (t, P) => { const u = P.show ?? 1; const e = ease('outBack', u); card.rotation.x = -(1 - e) * 1.45 + (o.lean ?? -0.12); card.scale.setScalar(Math.max(1e-4, Math.min(1, u * 4))); pivot.visible = u > 0.001; };
  return { obj: pivot, update };
};
// a set of arcs between points (attention weights, routes). Each arc draws on, thickness from its weight.
BUILD.arcs = (o, ctx) => {
  const grp = new THREE.Group(); const arcs = [];
  const T = o.anchorTiles ? ctx.byId[o.anchorTiles] : null; const th = T ? T.height : 0;
  for (const a of o.arcs) {
    const A = new THREE.Vector3(...(T ? [T.xs[a.fromIndex], th * 0.55, th * 0.2] : a.from)), B = new THREE.Vector3(...(T ? [T.xs[o.toIndex], th * 0.55, th * 0.2] : a.to)); const mid = A.clone().add(B).multiplyScalar(.5); const up = a.up ? new THREE.Vector3(...a.up) : new THREE.Vector3(0, 1, 0);
    mid.addScaledVector(up, a.height ?? A.distanceTo(B) * .4);
    const curve = new THREE.QuadraticBezierCurve3(A, mid, B); const seg = 96;
    const geo = new THREE.TubeGeometry(curve, seg, (a.width ?? o.width ?? .04) / 2, 10, false);
    const mat = makeMat({ type: 'basic', color: a.color || o.color || '#ffb347', transparent: true, toneMapped: false, ...(o.mat || {}) });
    const mesh = new THREE.Mesh(geo, mat); grp.add(mesh); arcs.push({ mesh, geo, a, count: geo.index.count, seg });
  }
  const update = (t, P) => {
    arcs.forEach(({ mesh, geo, a, count }, i) => {
      const at = a.at ?? o.at ?? 0, dur = a.dur ?? o.dur ?? .8; const u = ease('inOut', (t - at) / dur);
      const draw = (P.draw ?? 1) * u; const n = Math.floor(count * draw / 6) * 6; geo.setDrawRange(0, n); mesh.visible = n > 0;
      mesh.material.opacity = (P.opacity ?? 1) * (a.opacity ?? 1);
    });
  };
  return { obj: grp, update };
};

// a cable along a curve with pulses travelling on it (electricity, fibre). p.flow sets travel.
BUILD.flowline = (o) => {
  const curve = new THREE.CatmullRomCurve3(o.points.map(p => new THREE.Vector3(...p)));
  const geo = new THREE.TubeGeometry(curve, o.segments || 200, o.radius || .03, 8, false);
  const mat = new THREE.ShaderMaterial({
    uniforms: { uT: { value: 0 }, uCol: { value: new THREE.Color(o.color || '#6cf') }, uBase: { value: new THREE.Color(o.base || '#112') }, uDash: { value: o.dashes || 40 }, uDuty: { value: o.duty || .15 }, uOp: { value: 1 }, uGain: { value: o.gain || 3 } },
    vertexShader: 'varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
    fragmentShader: 'uniform float uT,uDash,uDuty,uOp,uGain; uniform vec3 uCol,uBase; varying vec2 vUv; void main(){ float f=fract(vUv.x*uDash-uT); float p=smoothstep(0.,uDuty*.3,f)*(1.-smoothstep(uDuty*.3,uDuty,f)); gl_FragColor=vec4(mix(uBase,uCol*uGain,p),uOp); }',
    transparent: true, toneMapped: false,
  });
  const mesh = new THREE.Mesh(geo, mat);
  const update = (t, P) => { mat.uniforms.uT.value = P.travel ?? t * (o.speed || 1); mat.uniforms.uOp.value = P.opacity ?? 1; mat.uniforms.uGain.value = (o.gain || 3) * (P.glow ?? 1); };
  return { obj: mesh, update };
};

// a field of points (stars, dust motes in light).
BUILD.points = (o) => {
  const R = rng(o.seed || 31); const n = o.count; const pos = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) { if (o.shell) { const th = R() * 6.283, ph = Math.acos(2 * R() - 1), r = o.shell * (1 + R() * .1); pos.set([r * Math.sin(ph) * Math.cos(th), r * Math.cos(ph), r * Math.sin(ph) * Math.sin(th)], i * 3); } else pos.set([lerp(o.box[0][0], o.box[1][0], R()), lerp(o.box[0][1], o.box[1][1], R()), lerp(o.box[0][2], o.box[1][2], R())], i * 3); }
  const base = pos.slice(); const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const mat = new THREE.PointsMaterial({ color: new THREE.Color(o.color || '#fff'), size: o.size || 2, sizeAttenuation: o.attenuate ?? false, transparent: true, opacity: o.opacity ?? 1, map: o.map ? TEX[o.map] : null, depthWrite: false, blending: o.additive ? THREE.AdditiveBlending : THREE.NormalBlending, toneMapped: false });
  const pts = new THREE.Points(geo, mat);
  const update = (t, P) => {
    if (o.drift) { for (let i = 0; i < n; i++) { pos[i * 3] = base[i * 3] + Math.sin(t * .2 + i) * o.drift; pos[i * 3 + 1] = base[i * 3 + 1] + ((t * (o.rise || 0) + hash(i)) % 1) * (o.riseRange || 0); } geo.attributes.position.needsUpdate = true; }
    mat.opacity = (o.opacity ?? 1) * (P.opacity ?? 1);
  };
  return { obj: pts, update };
};

// screen/card: a plane whose canvas is redrawn from JSON ops with a timed sequence (typing, lines appearing)
BUILD.screen = (o) => {
  const c = document.createElement('canvas'); c.width = o.w || 1024; c.height = o.h || 640; const g = c.getContext('2d'); const tex = canvasTex(c);
  const mat = new THREE.MeshBasicMaterial({ map: tex, toneMapped: true, transparent: true, color: new THREE.Color(o.brightness || '#c8c8c8') });
  const mesh = new THREE.Mesh(new THREE.PlaneGeometry(o.size[0], o.size[1]), mat); let last = '';
  const update = (t, P) => {
    // every op may carry at (appear time) and type (characters per second) for typing, and until
    const key = o.ops.map(op => (op.at === undefined || t >= op.at) && (op.until === undefined || t < op.until) ? (op.type ? Math.floor((t - (op.at || 0)) * op.type) : 1) : 0).join(',');
    if (key !== last) {
      last = key; g.clearRect(0, 0, c.width, c.height); if (o.bg) { g.fillStyle = o.bg; g.beginPath(); g.roundRect(0, 0, c.width, c.height, o.radius || 0); g.fill(); }
      const live = o.ops.filter(op => (op.at === undefined || t >= op.at) && (op.until === undefined || t < op.until)).map(op => op.type ? { ...op, text: String(op.text).slice(0, Math.floor((t - op.at) * op.type)) } : op);
      drawOps(g, live); tex.needsUpdate = true;
    }
    mat.opacity = P.opacity ?? 1;
  };
  return { obj: mesh, update };
};

// ---------------------------------------------------------------- scene assembly
let CUR_CAM = null;
function applyCommon(o, obj) {
  if (o.p) obj.position.set(...o.p); if (o.r) obj.rotation.set(...o.r.map(v => v * D2R)); if (o.s !== undefined) isArr(o.s) ? obj.scale.set(...o.s) : obj.scale.setScalar(o.s);
  if (o.renderOrder !== undefined) obj.renderOrder = o.renderOrder;
}
function setOpacity(obj, a) {
  obj.traverse(ch => { if (ch.material && !ch.userData.ownOpacity) { const ms = isArr(ch.material) ? ch.material : [ch.material]; for (const m of ms) { if (m.userData.baseOp === undefined) m.userData.baseOp = m.opacity; m.transparent = true; m.opacity = m.userData.baseOp * a; if (m.uniforms?.uOp) m.uniforms.uOp.value = a; if (m.uniforms?.uOpacity) m.uniforms.uOpacity.value = a; } } });
  obj.visible = a > 0.002;
}

class Unit {
  constructor(u) {
    this.u = u; this.scene = new THREE.Scene(); this.items = []; this.byId = {};
    const S = u.scene || {};
    this.scene.background = S.background ? (S.background.startsWith('#') ? new THREE.Color(S.background) : TEX[S.background]) : new THREE.Color('#000');
    if (S.fog) this.scene.fog = S.fog.density ? new THREE.FogExp2(S.fog.color, S.fog.density) : new THREE.Fog(S.fog.color, S.fog.near, S.fog.far);
    if (S.env !== false) { this.scene.environment = ENVTEX; this.scene.environmentIntensity = S.envIntensity ?? 1; }
    const C = u.camera; this.cam = new THREE.PerspectiveCamera(C.fov || 35, FILM.width / FILM.height, C.near || .05, C.far || 2000);
    for (const L of u.lights || []) this.addLight(L);
    for (const o of u.objects || []) this.add(o, this.scene);
  }
  addLight(L) {
    let l; const col = new THREE.Color(L.color || '#fff');
    if (L.type === 'ambient') l = new THREE.AmbientLight(col, L.intensity);
    else if (L.type === 'hemi') l = new THREE.HemisphereLight(col, new THREE.Color(L.ground || '#000'), L.intensity);
    else if (L.type === 'dir') { l = new THREE.DirectionalLight(col, L.intensity); l.target.position.set(...(L.target || [0, 0, 0])); this.scene.add(l.target); }
    else if (L.type === 'point') l = new THREE.PointLight(col, L.intensity, L.distance || 0, L.decay ?? 2);
    else if (L.type === 'spot') { l = new THREE.SpotLight(col, L.intensity, L.distance || 0, (L.angle || 30) * D2R, L.penumbra ?? .5, L.decay ?? 2); l.target.position.set(...(L.target || [0, 0, 0])); this.scene.add(l.target); }
    if (L.p) l.position.set(...L.p);
    if (L.castShadow) { l.castShadow = true; const sz = L.shadow?.size || 2048; l.shadow.mapSize.set(sz, sz); l.shadow.bias = L.shadow?.bias ?? -0.0005; l.shadow.normalBias = L.shadow?.normalBias ?? .02; l.shadow.radius = L.shadow?.radius ?? 4; if (l.shadow.camera.isOrthographicCamera) { const a = L.shadow?.area || 20; Object.assign(l.shadow.camera, { left: -a, right: a, top: a, bottom: -a, near: .5, far: L.shadow?.far || 200 }); } }
    this.scene.add(l); this.items.push({ o: L, obj: l, light: true });
  }
  add(o, parent) {
    const b = BUILD[o.type](o, this); if (o.id) this.byId[o.id] = b; const obj = b.obj; obj.name = o.id || ''; applyCommon(o, obj); parent.add(obj);
    const it = { o, obj, update: b.update, base: { p: o.p, r: o.r, s: o.s } }; this.items.push(it);
    for (const ch of o.children || []) this.add(ch, obj);
    return it;
  }
  seek(t) {
    const C = this.u.camera; CUR_CAM = this.cam;
    const cp = tv(C.position, t); this.cam.position.set(...cp); const tg = tv(C.target, t, [0, 0, 0]);
    if (C.shake) { const a = tv(C.shake.amp, t, 0), f = C.shake.freq || .5; const n = k => Math.sin(t * f * 6.283 + k) * .6 + Math.sin(t * f * 2.3 * 6.283 + k * 3) * .4; this.cam.position.x += n(1) * a; this.cam.position.y += n(2) * a; }
    this.cam.up.set(0, 1, 0); this.cam.lookAt(...tg); const roll = tv(C.roll, t, 0); if (roll) this.cam.rotateZ(roll * D2R);
    const fov = tv(C.fov, t, 35); if (fov !== this.cam.fov) { this.cam.fov = fov; this.cam.updateProjectionMatrix(); }
    const S = this.u.scene || {};
    if (this.scene.fog && S.fog.density !== undefined) this.scene.fog.density = tv(S.fog.density, t);
    if (S.envIntensity !== undefined) this.scene.environmentIntensity = tv(S.envIntensity, t);
    if (S.bgColor) this.scene.background = new THREE.Color(...tv(S.bgColor, t));
    for (const it of this.items) {
      const o = it.o, tr = o.tracks || {};
      if (it.light) { if (tr.intensity) it.obj.intensity = tv(tr.intensity, t); if (tr.p) it.obj.position.set(...tv(tr.p, t)); if (tr.color) it.obj.color.setRGB(...tv(tr.color, t));
        if (tr.target && it.obj.target) { const tg = tv(tr.target, t); it.obj.target.position.set(...tg); if (o.follow) it.obj.position.set(tg[0] + o.follow[0], tg[1] + o.follow[1], tg[2] + o.follow[2]); it.obj.target.updateMatrixWorld(); }
        if (tr.area && it.obj.shadow?.camera?.isOrthographicCamera) { const a = tv(tr.area, t); Object.assign(it.obj.shadow.camera, { left: -a, right: a, top: a, bottom: -a }); it.obj.shadow.camera.updateProjectionMatrix(); }
        continue; }
      if (tr.p) it.obj.position.set(...tv(tr.p, t)); if (tr.r) it.obj.rotation.set(...tv(tr.r, t).map(v => v * D2R));
      if (tr.s !== undefined) { const s = tv(tr.s, t); isArr(s) ? it.obj.scale.set(...s) : it.obj.scale.setScalar(Math.max(1e-4, s)); }
      if (o.spin) it.obj.rotation.y = (o.r ? o.r[1] * D2R : 0) + t * o.spin * D2R;
      const P = {}; for (const [k, v] of Object.entries(tr)) if (k.startsWith('p.')) P[k.slice(2)] = tv(v, t);
      if (tr.opacity !== undefined) P.opacity = tv(tr.opacity, t);
      if (tr.emissive !== undefined) it.obj.traverse(ch => { if (ch.material?.emissiveIntensity !== undefined) ch.material.emissiveIntensity = tv(tr.emissive, t); });
      if (it.update) it.update(t, P);
      if (tr.opacity !== undefined && !it.update) setOpacity(it.obj, P.opacity);
      if (tr.opacity !== undefined && it.update && o.type !== 'tiles' && o.type !== 'stream' && o.type !== 'swarm' && o.type !== 'label' && o.type !== 'screen') setOpacity(it.obj, P.opacity);
      if (tr.visible !== undefined) it.obj.visible = !!tv(tr.visible, t);
    }
    return this.cam;
  }
}

// ---------------------------------------------------------------- post: grade, vignette, grain, directional blur, transition mix
const GradeShader = {
  uniforms: { tDiffuse: { value: null }, uVig: { value: .35 }, uGrain: { value: .04 }, uT: { value: 0 }, uBlur: { value: 0 }, uDir: { value: new THREE.Vector2(1, 0) }, uLift: { value: new THREE.Vector3(0, 0, 0) }, uGain: { value: new THREE.Vector3(1, 1, 1) }, uFade: { value: 0 }, uFadeCol: { value: new THREE.Color(0, 0, 0) }, uAb: { value: .0015 } },
  vertexShader: 'varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
  fragmentShader: `uniform sampler2D tDiffuse; uniform float uVig,uGrain,uT,uBlur,uFade,uAb; uniform vec2 uDir; uniform vec3 uLift,uGain,uFadeCol; varying vec2 vUv;
  float h(vec2 p){ return fract(sin(dot(p,vec2(12.9898,78.233))+uT*61.7)*43758.5453); }
  void main(){
    vec3 c = vec3(0.); float w = 0.;
    if (uBlur < 1e-5) { c = vec3(texture2D(tDiffuse,vUv+(vUv-.5)*uAb).r, texture2D(tDiffuse,vUv).g, texture2D(tDiffuse,vUv-(vUv-.5)*uAb).b); w = 1.; }
    else for(int i=-8;i<=8;i++){ float k=float(i)/8.; float wt=1.-abs(k)*.5; vec2 o=uDir*k*uBlur; c += wt*vec3(texture2D(tDiffuse,vUv+o*1.0+ (vUv-.5)*uAb).r, texture2D(tDiffuse,vUv+o).g, texture2D(tDiffuse,vUv+o-(vUv-.5)*uAb).b); w+=wt; }
    c/=w; c = c*uGain + uLift*(1.-c);
    float d = length((vUv-.5)*vec2(1.0,.78)); c *= 1. - uVig*smoothstep(.35,.95,d);
    c += (h(vUv*1000.)-.5)*uGrain;
    c = mix(c, uFadeCol, uFade);
    gl_FragColor = vec4(c,1.);
  }`,
};
const TiltShader = {
  uniforms: { tDiffuse: { value: null }, uDir: { value: new THREE.Vector2(1, 0) }, uFocus: { value: .5 }, uWidth: { value: .12 }, uFall: { value: .35 }, uMax: { value: 0 } },
  vertexShader: 'varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
  fragmentShader: `uniform sampler2D tDiffuse; uniform vec2 uDir; uniform float uFocus,uWidth,uFall,uMax; varying vec2 vUv;
  void main(){ float d = abs(vUv.y-uFocus); float r = uMax*smoothstep(uWidth, uWidth+uFall, d);
    if (r < 0.25) { gl_FragColor = texture2D(tDiffuse,vUv); return; }
    vec4 c = vec4(0.); float w = 0.;
    for (int i=-6;i<=6;i++){ float k=float(i)/6.; float g=exp(-k*k*2.); c += g*texture2D(tDiffuse, vUv + uDir*k*r); w += g; }
    gl_FragColor = c/w; }`,
};
const MixShader = {
  uniforms: { tA: { value: null }, tB: { value: null }, uMix: { value: 0 }, uMode: { value: 0 } },
  vertexShader: 'varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.,1.); }',
  fragmentShader: `uniform sampler2D tA,tB; uniform float uMix; uniform int uMode; varying vec2 vUv;
  void main(){ vec4 a=texture2D(tA,vUv), b=texture2D(tB,vUv); float m=uMix;
    if(uMode==1){ // through light: bright parts of the incoming frame arrive first, like a glow taking over
      float l=dot(b.rgb,vec3(.3,.59,.11)); m=smoothstep(0.,1.,uMix*1.6-(1.-l)*.6); vec3 burn=a.rgb+vec3(1.,.75,.45)*sin(uMix*3.1416)*.25; gl_FragColor=vec4(mix(burn,b.rgb,m),1.); return; }
    gl_FragColor=mix(a,b,m); }`,
};

let tiltH, tiltV, renderer, composer, bloom, grade, ENVTEX, units = [], rtA, rtB, mixQuad, fsScene, fsCam;
export async function load(filmUrl) {
  FILM = await (await fetch(filmUrl)).json(); const SC = +(new URLSearchParams(location.search).get('scale') || 1); FILM.width = Math.round(FILM.width * SC); FILM.height = Math.round(FILM.height * SC); ASSETDIR = new URL(FILM.assets || 'assets/', new URL(filmUrl, BASE)).href;
  renderer = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
  renderer.setPixelRatio(1); renderer.setSize(FILM.width, FILM.height); renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1; renderer.outputColorSpace = THREE.SRGBColorSpace;
  document.body.appendChild(renderer.domElement);
  ENVTEX = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), .04).texture;
  for (const [n, f] of Object.entries(FILM.fonts || {})) await loadFontFace(n, f);
  for (const [n, f] of Object.entries(FILM.fonts3d || {})) await loadFont3D(n, f);
  await loadTextures(FILM.textures);
  // collect every tile word in the film for the shared atlas
  const words = new Set(); const walk = o => { if (o.words) o.words.forEach(w => { words.add(typeof w === 'string' ? w : w.w); if (w.to) words.add(w.to); }); (o.children || []).forEach(walk); };
  FILM.units.forEach(u => (u.objects || []).forEach(walk)); buildAtlas([...words], FILM.tileStyle);
  units = FILM.units.map(u => new Unit(u));
  const rtOpts = { type: THREE.HalfFloatType, samples: FILM.msaa ?? 4 };
  composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(FILM.width, FILM.height, rtOpts));
  composer.addPass(new RenderPass(units[0].scene, units[0].cam));
  // a single NaN/Inf pixel (degenerate normal, half-float overflow) would be smeared by the bloom mips into a black
  // rectangle; clamp it to a finite value before any blur
  composer.addPass(new ShaderPass({ uniforms: { tDiffuse: { value: null } }, vertexShader: 'varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
    fragmentShader: 'uniform sampler2D tDiffuse; varying vec2 vUv; void main(){ vec4 c=texture2D(tDiffuse,vUv); if (any(isnan(c)) || any(isinf(c))) c=vec4(0.,0.,0.,1.); gl_FragColor=vec4(min(c.rgb,vec3(64.)),c.a); }' }));
  bloom = new UnrealBloomPass(new THREE.Vector2(FILM.width, FILM.height), .6, .5, .85); composer.addPass(bloom);
  tiltH = new ShaderPass(TiltShader); tiltH.uniforms.uDir.value.set(1 / FILM.width, 0); composer.addPass(tiltH);
  tiltV = new ShaderPass(TiltShader); tiltV.uniforms.uDir.value.set(0, 1 / FILM.height); composer.addPass(tiltV);
  grade = new ShaderPass(GradeShader); composer.addPass(grade); composer.addPass(new OutputPass());
  composer.renderToScreen = false;
  rtA = new THREE.WebGLRenderTarget(FILM.width, FILM.height); rtB = new THREE.WebGLRenderTarget(FILM.width, FILM.height);
  fsScene = new THREE.Scene(); fsCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); mixQuad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial(MixShader)); fsScene.add(mixQuad);
  return FILM;
}
function post(u, t) {
  const P = u.u.post || {}; const S = u.u.scene || {};
  renderer.toneMappingExposure = tv(S.exposure, t, 1);
  bloom.strength = tv(P.bloom, t, .6); bloom.radius = tv(P.bloomRadius, t, .5); bloom.threshold = tv(P.bloomThreshold, t, .85);
  for (const tp of [tiltH, tiltV]) { const u = tp.uniforms; u.uMax.value = tv(P.tiltBlur, t, 0); u.uFocus.value = tv(P.tiltFocus, t, .5); u.uWidth.value = tv(P.tiltWidth, t, .12); u.uFall.value = tv(P.tiltFall, t, .35); tp.enabled = u.uMax.value > 0.01; }
  const g = grade.uniforms; g.uVig.value = tv(P.vignette, t, .35); g.uGrain.value = tv(P.grain, t, .035); g.uT.value = t;
  g.uBlur.value = tv(P.blur, t, 0); const dir = tv(P.blurDir, t, [1, 0]); g.uDir.value.set(dir[0], dir[1]);
  g.uLift.value.set(...tv(P.lift, t, [0, 0, 0])); g.uGain.value.set(...tv(P.gain, t, [1, 1, 1])); g.uFade.value = tv(P.fade, t, 0); g.uFadeCol.value.set(P.fadeColor || '#000'); g.uAb.value = tv(P.aberration, t, .0012);
}
function renderUnit(u, t, target) {
  const cam = u.seek(t); composer.passes[0].scene = u.scene; composer.passes[0].camera = cam; post(u, t);
  composer.render(); // into composer.readBuffer after swap; OutputPass writes to readBuffer when renderToScreen false
  renderer.setRenderTarget(target); mixQuad.material.uniforms.tA.value = composer.readBuffer.texture; mixQuad.material.uniforms.tB.value = composer.readBuffer.texture; mixQuad.material.uniforms.uMix.value = 0; mixQuad.material.uniforms.uMode.value = 0; renderer.render(fsScene, fsCam);
}
export function seek(t) {
  const active = FILM.units.map((u, i) => [u, i]).filter(([u]) => t >= u.start - (u.in?.dur || 0) && t < u.end);
  if (active.length === 1) { renderUnit(units[active[0][1]], t, rtA); }
  else {
    const [[ua, ia], [ub, ib]] = active; renderUnit(units[ia], t, rtA); renderUnit(units[ib], t, rtB);
    const tr = ub.in; const m = clamp((t - (ub.start - tr.dur)) / tr.dur); const uni = mixQuad.material.uniforms;
    uni.tA.value = rtA.texture; uni.tB.value = rtB.texture; uni.uMix.value = ease(tr.ease || 'inOut', m); uni.uMode.value = tr.mode === 'light' ? 1 : 0;
    renderer.setRenderTarget(rtA === null ? null : null); renderer.render(fsScene, fsCam); return;
  }
  const uni = mixQuad.material.uniforms; uni.tA.value = rtA.texture; uni.tB.value = rtA.texture; uni.uMix.value = 0; uni.uMode.value = 0;
  renderer.setRenderTarget(null); renderer.render(fsScene, fsCam);
}
export const film = () => FILM;
