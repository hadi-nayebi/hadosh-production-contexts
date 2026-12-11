/* Muse scene compiler v2 ("muse-scene/2").
 * Video-agnostic: it knows scenes, layers, tracks, easing, clocks, grades and audio.
 * It knows nothing about any particular film. Every decision is in the scene JSON;
 * every pixel and sound comes from an asset the JSON names.
 *
 * Scene JSON:
 *   format "muse-scene/2", fps, size [w,h], duration (s), background (CSS colour)
 *   assets   {id: {src, sha256?}}            paths relative to the scene file
 *   cues     {name: seconds | [cue, offset]} named times
 *   tracks   {name: value | keys}            shared tracks, referenced as {"use": name}
 *   grade    {matrix: [20 numbers]} or {keys: [[t, [20 numbers], ease?], ...]}
 *            optional (animated) colour matrix, sRGB, over the whole stage
 *   audio    [{asset, time:[a,b], sourceStart?, gain?}]
 *   root     node
 * Node:
 *   id, type: group | image | sequence | atlas | video
 *   box [x,y,w,h] (default whole frame), origin [ox,oy] (fraction of box), style {css}
 *   time [a,b] visible for a <= t < b (times may be cue names)
 *   clock [[t_parent, t_local], ...] piecewise-linear retime of this subtree
 *   tracks {x, y, angle, scale, stretchX, stretchY, turn, pitch, opacity,
 *           revealRight, revealLeft, revealUp, revealDown, blur, brightness, pose, sweep}
 *     sweep: position (0..1 across the box) of a soft band that masks the node, for a glint
 *            passing over it; node sweepShape [angleDeg, softPct, corePct] (default [105, 65, 16])
 *     each a number or keys [[t, value, ease?], ...]; ease names the segment that
 *     ARRIVES at that key: "smooth" (default, smoothstep), "linear", "hold".
 *   image: asset | sequence: frames [[t, asset], ...] | atlas: asset, grid [cols,rows], pose
 *   video: asset (may carry alpha), sourceStart, rate; frame = sourceStart + (t - time[0]) * rate
 *   views: views [[asset, x, y, w, h], ...] registered stills along a camera path; track "pose"
 *          picks one (rounded), or with interpolate "blend" cross-fades neighbours at fractional pose
 *   mask: asset on any node; its alpha masks the node (stretched to the box)
 *   follow {views: id} on any node: the node rides the camera warp of that views layer
 *          (product of its per-view homographies from pose 0); identity while the layer is off
 *   follow {warp: name} on any node: the node rides a named camera warp from the top-level
 *          "warps" section: {pose: track, clock?: [[T, t], ...], mats: [[9 numbers], ...]},
 *          mats[i] = screen-space homography (row-major) from pose 0 to pose i for one plane
 *          (e.g. the table top, or an upright card); fractional poses blend neighbours.
 *          The pose is read on the warp's own clock from global time, so every follower of
 *          one warp moves together exactly (2.5D layer parenting to a camera plane).
 *          (product of its per-view homographies from pose 0); identity while the layer is off
 *   camera: name on any node: the node is filmed through a named shared camera from the top-level
 *          "cameras" section: {clock?: [[T, t], ...], tracks: {x, y, scale}} (a dolly/zoom in screen
 *          space: q -> (x, y) + scale * q). It is applied outermost, in the parent's space, and read on
 *          the camera's own clock from global time, so every node filmed by one camera moves exactly
 *          together (one shared camera for a whole shot; nothing can slide against anything else).
 *   grade [20 numbers] on any node: a colour matrix (sRGB, feColorMatrix order) for that node
 *          and its children only, applied before the stage grade
 *   path: vector stroke drawn from JSON: path {d, strokes:[{color,width,dx?,dy?,blur?,opacity?,cap?,dash?}], fill?}
 *         in box coordinates; track "draw" (0..1) reveals the stroke along its length.
 *         dash "a b": a dashed stroke (in px along the path; then "draw" is not applied to it).
 *         fill {color, opacity?}: the closed shape d is filled underneath the strokes
 *   cord: a loop of string drawn between two other layers (by id): from (where it is tied),
 *         to (where it gets caught), strokes [{color,width,opacity?,dx?,dy?,dash?}], sag (px),
 *         free [fx,fy] direction of the hanging free end (default [-1,-0.6]); tracks
 *         length (free-end distance, px), catch (0 free .. 1 caught on "to"), bow (loop width, px).
 *         Drawn after every layer has moved in that frame, in this node's box coordinates.
 *   motionPath {d, rotate?} (or segment list [{end, c1, c2, to}]) on any node: track "pathProgress" (0..1) moves the node along d
 *         (parent coordinates) and, with rotate, turns it to the path tangent
 *   children [...]
 *
 * Signals (generic procedural curves, evaluated in SCENE time, so retiming clocks
 * never distort them):
 *   signals {name: {type: "bounce", at, height, ratio?, hops?, gravity?, dwell?, squashTime?}}
 *     at: scene time (or cue) of the first contact (the landing).
 *     After it the object hops `hops` more times (default 2). Hop 1 rises `height` px;
 *     each next hop is `ratio` (default 0.3) times the previous height. Each hop is a true
 *     parabola for `gravity` px/s^2 (default 2400); `dwell` s (default 0.04) on the ground
 *     between hops. Outputs:
 *       height  px above the rest position (>= 0)
 *       air     height / first hop height (0..1), e.g. to dim/shrink a contact shadow
 *       impact  squash pulse 0..1 at each contact (1 at the landing, then scaled by the
 *               contact speed), lasting `squashTime` s (default 0.09)
 *   signals {name: {type: "pulse", at, amount?, attack?, release?}}
 *     an emphasis swell, e.g. on a spoken mention. at: scene time, cue, or a LIST of them
 *     (one swell per entry; overlapping swells take the larger value, never add up).
 *     Each swell rises smoothly for `attack` s (default 0.08) to its peak and settles back for
 *     `release` s (default 0.35); zero slope at start, peak and end (no pop). Outputs:
 *       scale   additive scale delta: amount (default 0.15) at the peak, 0 at rest
 *               (use with gain 1 on a scale track: 1 -> 1.15 -> 1)
 *       glow    0..1 envelope of the same swell (e.g. for brightness or a highlight's opacity)
 *   A track may add signals to a base value:
 *     {"base": number | keys | {"use": name}, "add": [{"signal": name, "out": "height", "gain": -1}]}
 *
 * Includes (generic; lets one film be split into a small ROOT file plus FRAGMENT files that can be
 * edited independently, e.g. one per stretch of beats). Resolved before anything else, by
 * MuseScene.resolveIncludes(spec, sceneUrl) (load() does it; the live launcher and audio pages call it):
 *   in an ARRAY:  {"$include": "file.json#/json/pointer"}  is replaced, in place, by the elements of the
 *                 array found at that RFC 6901 pointer (order kept, so z-order and clip order are exact);
 *   in an OBJECT: "$include": "file.json#/ptr" | ["...", ...]  merges the keys of the object(s) found there
 *                 into this object (after its own keys); a key defined twice is an error (one owner).
 *   File paths are relative to the ROOT scene file, in fragments too (asset srcs likewise). Fragments may
 *   include further fragments. A scene without "$include" is returned unchanged.
 */
'use strict';
(function () {
  const clamp01 = v => Math.max(0, Math.min(1, v));
  // cubic-bezier(x1,y1,x2,y2) as in CSS Easing Functions Level 1: solve x(u)=v by Newton, bisection fallback
  function bezier(x1, y1, x2, y2) {
    const cx = 3 * x1, bx = 3 * (x2 - x1) - cx, ax = 1 - cx - bx, cy = 3 * y1, by = 3 * (y2 - y1) - cy, ay = 1 - cy - by;
    const X = u => ((ax * u + bx) * u + cx) * u, Y = u => ((ay * u + by) * u + cy) * u, dX = u => (3 * ax * u + 2 * bx) * u + cx;
    return v => {
      if (v <= 0) return 0; if (v >= 1) return 1;
      let u = v;
      for (let i = 0; i < 8; i++) { const e = X(u) - v; if (Math.abs(e) < 1e-7) return Y(u); const d = dX(u); if (Math.abs(d) < 1e-6) break; u -= e / d; }
      let lo = 0, hi = 1; u = v;
      for (let i = 0; i < 40; i++) { const x = X(u); if (Math.abs(x - v) < 1e-7) break; if (x < v) lo = u; else hi = u; u = (lo + hi) / 2; }
      return Y(u);
    };
  }
  // trapezoid velocity profile: accelerate over `r` of the time, constant speed, decelerate over the last `r`
  function trapezoid(r) {
    r = Math.max(1e-6, Math.min(0.5, r === undefined ? 0.25 : r));
    const vmax = 1 / (1 - r);
    return v => {
      if (v <= 0) return 0; if (v >= 1) return 1;
      if (v < r) return vmax * v * v / (2 * r);
      if (v <= 1 - r) return vmax * (r / 2 + (v - r));
      const w = 1 - v; return 1 - vmax * w * w / (2 * r);
    };
  }
  const EASE = {
    linear: v => v,
    hold: v => (v >= 1 ? 1 : 0),
    smooth: v => v * v * (3 - 2 * v),
    standard: bezier(0.4, 0, 0.2, 1),      // Material standard
    decelerate: bezier(0, 0, 0.2, 1),
    accelerate: bezier(0.4, 0, 1, 1),
    emphasized: bezier(0.05, 0.7, 0.1, 1), // Material 3 emphasized (decelerate)
  };
  const easeCache = new Map();
  function easeFn(mode) {
    if (mode === undefined || mode === null) return EASE.smooth;
    if (typeof mode === 'string') return EASE[mode] || EASE.smooth;
    if (Array.isArray(mode)) {
      const k = JSON.stringify(mode);
      if (!easeCache.has(k)) {
        if (mode[0] === 'bezier') easeCache.set(k, bezier(mode[1], mode[2], mode[3], mode[4]));
        else if (mode[0] === 'trapezoid') easeCache.set(k, trapezoid(mode[1]));
        else throw Error('unknown ease ' + k);
      }
      return easeCache.get(k);
    }
    throw Error('unknown ease ' + mode);
  }
  const MOTION = ['x', 'y', 'angle', 'scale', 'stretchX', 'stretchY', 'turn', 'pitch'];

  // interpolate one segment: numbers, or vectors (arrays of numbers, element-wise); interp "log" = equal ratios
  function lerpVal(v0, v1, e, log) {
    if (Array.isArray(v0)) return v0.map((a, k) => lerpVal(a, v1[k], e, log));
    if (log) return Math.exp(Math.log(v0) + (Math.log(v1) - Math.log(v0)) * e);
    return v0 + (v1 - v0) * e;
  }
  function sample(track, t, fallback) {
    if (track === undefined) return fallback;
    if (typeof track === 'number') return track;
    let log = false;
    if (track && !Array.isArray(track) && track.keys) { log = track.interp === 'log'; track = track.keys; }
    if (!Array.isArray(track) || !track.length) return fallback;
    if (!Array.isArray(track[0])) return track;          // a constant vector, e.g. [x, y, z]
    if (t <= track[0][0]) return track[0][1];
    for (let i = 1; i < track.length; i++) {
      const [t1, v1, mode] = track[i], [t0, v0] = track[i - 1];
      if (t <= t1) {
        if (!log && typeof v0 === 'number' && (mode === undefined || typeof mode === 'string'))   // the v2 path, unchanged
          return v0 + (v1 - v0) * (EASE[mode || 'smooth'] || EASE.smooth)(clamp01((t - t0) / (t1 - t0)));
        return lerpVal(v0, v1, easeFn(mode)(clamp01((t - t0) / (t1 - t0))), log);
      }
    }
    return track[track.length - 1][1];
  }
  function bounce(p, G, out) {
    const g = p.gravity || 2400, ratio = p.ratio === undefined ? 0.3 : p.ratio, hops = p.hops === undefined ? 2 : p.hops;
    const dwell = p.dwell === undefined ? 0.04 : p.dwell, sq = p.squashTime || 0.09, H1 = p.height;
    let t = G - p.at;
    if (t < 0) return 0;
    let H = H1, amp = 1, h = 0, imp = 0;
    for (let i = 0; i <= hops; i++) {
      if (t < sq) imp = Math.max(imp, amp * Math.sin(Math.PI * t / sq));
      if (i === hops) break;
      const T = 2 * Math.sqrt(2 * H / g);
      if (t < dwell) break;
      if (t < dwell + T) { const u = (t - dwell) / T; h = 4 * H * u * (1 - u); break; }
      t -= dwell + T; amp *= Math.sqrt(ratio); H *= ratio;
    }
    if (out === 'height') return h;
    if (out === 'air') return H1 > 0 ? h / H1 : 0;
    if (out === 'impact') return imp;
    throw Error('unknown signal output ' + out);
  }
  function pulse(p, G, out) {
    const A = p.attack === undefined ? 0.08 : p.attack, R = p.release === undefined ? 0.35 : p.release;
    let env = 0;
    for (const at of p.ats) {
      const t = G - at;
      if (t <= 0 || t >= A + R) continue;
      const u = t < A ? t / A : 1 - (t - A) / R;
      env = Math.max(env, u * u * (3 - 2 * u));
    }
    if (out === 'scale') return (p.amount === undefined ? 0.15 : p.amount) * env;
    if (out === 'glow') return env;
    throw Error('unknown signal output ' + out);
  }
  const SIGNALS = { bounce, pulse };

  function mapClock(map, t) {
    if (!map) return t;
    if (t <= map[0][0]) return map[0][1] + (t - map[0][0]);
    for (let i = 1; i < map.length; i++) {
      const [a, b] = map[i - 1], [c, d] = map[i];
      if (t <= c) return b + (t - a) * (d - b) / (c - a);
    }
    const [a, b] = map[map.length - 1];
    return b + (t - a);
  }

  // 3x3 homography helpers (row-major), shared by "views" and "follow"
  const I3 = [1, 0, 0, 0, 1, 0, 0, 0, 1];
  const mix3 = (p, q, a) => p.map((x, k) => x + (q[k] - x) * a);
  const mul3 = (A, B) => [0, 1, 2].flatMap(r => [0, 1, 2].map(c => A[r * 3] * B[c] + A[r * 3 + 1] * B[3 + c] + A[r * 3 + 2] * B[6 + c]));
  const inv3 = m => {
    const [a, b, c, d, e, f, g, h, i] = m, A = e * i - f * h, B = -(d * i - f * g), C = d * h - e * g;
    const det = a * A + b * B + c * C;
    return [A, -(b * i - c * h), b * f - c * e, B, a * i - c * g, -(a * f - c * d), C, -(a * h - b * g), a * e - b * d].map(x => x / det);
  };
  const css3 = m => 'matrix3d(' + [m[0], m[3], 0, m[6], m[1], m[4], 0, m[7], 0, 0, 1, 0, m[2], m[5], 0, m[8]].map(x => x.toPrecision(10)).join(',') + ') ';

  class Scene {
    constructor(spec, base, stage) {
      this.spec = spec; this.base = base; this.stage = stage;
      this.cues = spec.cues || {}; this.shared = spec.tracks || {};
      this.images = new Map(); this.draws = []; this.warps = {}; this.post = []; this.byId = new Map();
      this.signals = {};
      for (const [k, sp] of Object.entries(spec.signals || {})) {
        if (!SIGNALS[sp.type]) throw Error('unknown signal type ' + sp.type);
        const ats = (Array.isArray(sp.at) && !(sp.at.length === 2 && typeof sp.at[0] === 'string' && typeof sp.at[1] === 'number'))
          ? sp.at.map(a => this.time(a)) : [this.time(sp.at)];
        this.signals[k] = Object.assign({}, sp, { at: ats[0], ats });
      }
    }
    namedWarp(name, G) {  // top-level "warps": camera homographies per pose for one plane
      const sp = (this.spec.warps || {})[name];
      if (!sp) throw Error('unknown warp ' + name);
      if (!sp._tr) { sp._tr = this.track(sp.pose); sp._clock = sp.clock ? sp.clock.map(([a, b]) => [this.time(a), b]) : null; }
      const n = sp.mats.length, p = Math.max(0, Math.min(n - 1, sample(sp._tr, mapClock(sp._clock, G), 0)));
      const i = Math.min(n - 2, Math.floor(p)), a = p - i;
      if (n < 2) return sp.mats[0];
      const M = mix3(sp.mats[i], sp.mats[i + 1], a);
      return M.map(x => x / M[8]);
    }
    namedCamera(name, G) {  // top-level "cameras": one shared screen-space dolly/zoom for many nodes
      const sp = (this.spec.cameras || {})[name];
      if (!sp) throw Error('unknown camera ' + name);
      if (!sp._tr) {
        sp._tr = {}; for (const [k, v] of Object.entries(sp.tracks || {})) sp._tr[k] = this.track(v);
        sp._clock = sp.clock ? sp.clock.map(([a, b]) => [this.time(a), b]) : null;
      }
      const t = mapClock(sp._clock, G), k = sample(sp._tr.scale, t, 1);
      return [k, 0, sample(sp._tr.x, t, 0), 0, k, sample(sp._tr.y, t, 0), 0, 0, 1];
    }
    signal(name, out, G) {
      const sp = this.signals[name];
      if (!sp) throw Error('unknown signal ' + name);
      return SIGNALS[sp.type](sp, G, out);
    }
    time(v, seen = new Set()) {
      if (typeof v === 'number') return v;
      const [name, off = 0] = Array.isArray(v) ? v : [v, 0];
      if (!(name in this.cues) || seen.has(name)) throw Error('unresolved cue ' + name);
      return this.time(this.cues[name], new Set([...seen, name])) + off;
    }
    track(v) {
      if (v && typeof v === 'object' && !Array.isArray(v) && v.use !== undefined) {
        if (!(v.use in this.shared)) throw Error('missing shared track ' + v.use);
        return this.track(this.shared[v.use]);
      }
      if (v && typeof v === 'object' && !Array.isArray(v) && v.base !== undefined)
        return { base: this.track(v.base), add: (v.add || []).map(a => Object.assign({ gain: 1 }, a)) };
      if (v && typeof v === 'object' && !Array.isArray(v) && v.keys !== undefined)
        return { keys: this.track(v.keys), interp: v.interp };
      if (!Array.isArray(v)) return v;
      if (v.length && !Array.isArray(v[0])) return v;     // constant vector
      return v.map(([w, val, mode]) => [this.time(w), val, mode]);
    }
    url(id) {
      const a = (this.spec.assets || {})[id];
      if (!a) throw Error('unknown asset ' + id);
      return new URL(a.src, this.base).href;
    }
    image(id) {
      if (!this.images.has(id)) {
        const im = new Image(); im.decoding = 'sync'; im.src = this.url(id);
        this.images.set(id, im.decode().then(() => im));
      }
      return this.images.get(id);
    }
    async build(n, parent) {
      const [W, H] = this.spec.size;
      const el = document.createElement('div');
      el.className = 'n'; el.dataset.id = n.id || '';
      if (n.id) this.byId.set(n.id, el);
      const [x, y, w, h] = n.box || [0, 0, W, H];
      const org = n.origin || [0, 0];
      Object.assign(el.style, { width: w + 'px', height: h + 'px', transformOrigin: org[0] * 100 + '% ' + org[1] * 100 + '%' }, n.style || {});
      parent.append(el);
      const span = n.time ? n.time.map(v => this.time(v)) : [-Infinity, Infinity];
      const tr = {};
      for (const [k, v] of Object.entries(n.tracks || {})) tr[k] = this.track(v);
      const clock = n.clock ? n.clock.map(([a, b]) => [this.time(a), b]) : null;
      const moves = MOTION.some(k => tr[k] !== undefined) || x || y || n.motionPath;
      const baseFilter = (n.style || {}).filter || '';
      let gradeUrl = '';
      if (n.grade) {
        const ns = 'http://www.w3.org/2000/svg', gid = 'muse-node-grade-' + (this.gradeCount = (this.gradeCount || 0) + 1);
        const svg = document.createElementNS(ns, 'svg'); svg.setAttribute('width', '0'); svg.setAttribute('height', '0'); svg.style.position = 'absolute';
        const fl = document.createElementNS(ns, 'filter'); fl.id = gid; fl.setAttribute('color-interpolation-filters', 'sRGB');
        const cm = document.createElementNS(ns, 'feColorMatrix'); cm.setAttribute('type', 'matrix'); cm.setAttribute('values', n.grade.join(' '));
        fl.append(cm); svg.append(fl); this.stage.append(svg); gradeUrl = 'url(#' + gid + ')';
      }
      const hasReveal = ['revealUp', 'revealRight', 'revealDown', 'revealLeft'].some(k => tr[k] !== undefined);
      let content = null;
      if (n.type === 'image' || n.type === 'sequence') {
        const frames = n.frames ? n.frames.map(([t, id]) => [this.time(t), id]) : [[-Infinity, n.asset]];
        const imgs = await Promise.all(frames.map(async ([t, id]) => {
          const src = await this.image(id);
          const im = document.createElement('img');
          im.src = src.src; im.draggable = false; im.style.display = 'none';
          el.append(im); await im.decode(); return [t, im];
        }));
        let cur = -1;
        content = t => {
          let j = 0; while (j + 1 < imgs.length && imgs[j + 1][0] <= t) j++;
          if (j !== cur) { if (cur >= 0) imgs[cur][1].style.display = 'none'; imgs[j][1].style.display = 'block'; cur = j; }
        };
      } else if (n.type === 'atlas') {
        const [cols, rows] = n.grid;
        const sheet = await this.image(n.asset);
        Object.assign(el.style, { backgroundImage: 'url("' + sheet.src + '")', backgroundSize: cols * 100 + '% ' + rows * 100 + '%', backgroundRepeat: 'no-repeat' });
        content = t => {
          const p = Math.min(cols * rows - 1, Math.max(0, Math.round(sample(tr.pose, t, 0))));
          el.style.backgroundPosition = (p % cols) * 100 / Math.max(1, cols - 1) + '% ' + Math.floor(p / cols) * 100 / Math.max(1, rows - 1) + '%';
        };
      } else if (n.type === 'views') {
        // Registered stills of one object seen along a camera path (e.g. rendered in Blender).
        // views [[asset, x, y, w, h], ...]: each still with its screen rectangle. Track "pose"
        // (0 .. n-1) picks the still. With "interpolate": "blend", a fractional pose cross-fades
        // the two neighbouring stills and slides/scales their rectangles in between, so the
        // camera timing lives entirely in the pose track.
        const vs = await Promise.all(n.views.map(async ([id, vx, vy, vw, vh, H]) => {
          const src = await this.image(id);
          const im = document.createElement('img');
          im.src = src.src; im.draggable = false;
          Object.assign(im.style, { position: 'absolute', display: 'none', left: '0', top: '0', transformOrigin: '0 0' });
          el.append(im); await im.decode(); return [im, vx, vy, vw, vh, H];
        }));
        const blend = n.interpolate === 'blend';
        // optional 6th element H: 3x3 screen-space homography (row-major) carrying still i onto
        // still i+1. When present, a fractional pose warps both stills to the in-between position
        // (still i by lerp(I, H, a), still i+1 by lerp(inv(H), I, a)) before the cross-fade.
        let shown = [];
        content = t => {
          const p = Math.max(0, Math.min(vs.length - 1, sample(tr.pose, t, 0)));
          let i = blend ? Math.floor(p) : Math.round(p), a = blend ? p - i : 0;
          if (i >= vs.length - 1) { i = vs.length - 1; a = 0; }
          const H = a > 1e-4 ? vs[i][5] : null;
          if (vs[0][5]) {  // cumulative camera warp from pose 0, for layers that "follow" this one
            let M = I3;
            for (let k = 0; k < i; k++) M = mul3(vs[k][5], M);
            if (H) M = mul3(mix3(I3, H, a), M);
            this.warps[n.id] = { G: this.now, M };
          }
          const want = a > 1e-4 ? [[i, 1, H ? mix3(I3, H, a) : null], [i + 1, a, H ? mix3(inv3(H), I3, a) : null]] : [[i, 1, null]];
          const lerp = (u, v) => u + (v - u) * a;
          const r = a > 1e-4 && !H ? vs[i].slice(1, 5).map((v, k) => lerp(v, vs[i + 1][k + 1])) : null;
          for (const [im] of shown) im.style.display = 'none';
          shown = [];
          for (const [j, op, W] of want) {
            const [im, vx, vy, vw, vh] = vs[j];
            const rr = r || [vx, vy, vw, vh];
            // place still j so that its own rectangle maps onto rr, then warp (if any)
            const sx = rr[2] / vw, sy = rr[3] / vh;
            Object.assign(im.style, { display: 'block', width: vw + 'px', height: vh + 'px', opacity: String(op),
              transform: (W ? css3(W) : '') + 'translate(' + rr[0].toFixed(3) + 'px,' + rr[1].toFixed(3) + 'px) scale(' + sx.toFixed(6) + ',' + sy.toFixed(6) + ')' });
            shown.push([im]);
          }
        };
      } else if (n.type === 'video') {
        const v = document.createElement('video');
        v.muted = true; v.preload = 'auto'; v.playsInline = true; v.src = this.url(n.asset);
        Object.assign(v.style, { width: '100%', height: '100%', display: 'block' });
        el.append(v);
        await new Promise((ok, bad) => { v.addEventListener('loadeddata', ok, { once: true }); v.addEventListener('error', () => bad(Error('video ' + n.asset)), { once: true }); });
        const s0 = n.sourceStart || 0, rate = n.rate || 1;
        content = async t => {
          const want = Math.max(0, Math.min(v.duration - 1e-3, s0 + (t - span[0]) * rate));
          if (Math.abs(v.currentTime - want) > 1e-3) { v.currentTime = want; await new Promise(r => v.addEventListener('seeked', r, { once: true })); }
        };
      } else if (n.type === 'path') {
        const ns = 'http://www.w3.org/2000/svg';
        const svg = document.createElementNS(ns, 'svg');
        svg.setAttribute('viewBox', '0 0 ' + w + ' ' + h); svg.setAttribute('width', w); svg.setAttribute('height', h);
        svg.style.overflow = 'visible'; svg.style.display = 'block';
        if (n.path.fill) {
          const fe = document.createElementNS(ns, 'path');
          fe.setAttribute('d', n.path.d); fe.setAttribute('fill', n.path.fill.color); fe.setAttribute('stroke', 'none');
          if (n.path.fill.opacity !== undefined) fe.setAttribute('fill-opacity', n.path.fill.opacity);
          svg.append(fe);
        }
        const strokes = (n.path.strokes || []).map((st, i) => {
          const pe = document.createElementNS(ns, 'path');
          pe.setAttribute('d', n.path.d); pe.setAttribute('fill', 'none'); pe.setAttribute('stroke', st.color);
          pe.setAttribute('stroke-width', st.width); pe.setAttribute('stroke-linecap', st.cap || 'round'); pe.setAttribute('stroke-linejoin', 'round');
          if (st.dash) pe.setAttribute('stroke-dasharray', st.dash); else { pe.setAttribute('pathLength', '1'); pe.setAttribute('stroke-dasharray', '1 2'); }
          if (st.opacity !== undefined) pe.setAttribute('opacity', st.opacity);
          pe.setAttribute('transform', 'translate(' + (st.dx || 0) + ',' + (st.dy || 0) + ')');
          if (st.blur) pe.style.filter = 'blur(' + st.blur + 'px)';
          svg.append(pe); return pe;
        });
        el.append(svg);
        content = t => { const d = Math.max(0, Math.min(1, sample(tr.draw, t, 1))); strokes.forEach((pe, k) => { if (!n.path.strokes[k].dash) pe.setAttribute('stroke-dashoffset', (1 - d).toFixed(5)); }); };
      } else if (n.type === 'cord') {
        const ns = 'http://www.w3.org/2000/svg';
        const svg = document.createElementNS(ns, 'svg');
        svg.setAttribute('viewBox', '0 0 ' + w + ' ' + h);
        Object.assign(svg.style, { width: '100%', height: '100%', overflow: 'visible', display: 'block' });
        const strokes = n.strokes.map(st => {
          const pe = document.createElementNS(ns, 'path');
          pe.setAttribute('fill', 'none'); pe.setAttribute('stroke', st.color); pe.setAttribute('stroke-width', st.width);
          pe.setAttribute('stroke-linecap', 'round'); pe.setAttribute('stroke-linejoin', 'round');
          if (st.opacity !== undefined) pe.setAttribute('opacity', st.opacity);
          if (st.dash) pe.setAttribute('stroke-dasharray', st.dash);
          if (st.dx || st.dy) pe.setAttribute('transform', 'translate(' + (st.dx || 0) + ' ' + (st.dy || 0) + ')');
          svg.append(pe); return pe;
        });
        el.append(svg);
        const [fx, fy] = n.free || [-1, -0.6], sag = n.sag || 0;
        content = t => {
          const c = Math.max(0, Math.min(1, sample(tr.catch, t, 0))), L = sample(tr.length, t, 0), bow = sample(tr.bow, t, 0);
          this.post.push(() => {
            const box = el.getBoundingClientRect(), kx = box.width / w, ky = box.height / h;
            if (!kx || !ky) return;
            const mid = id => { const e = this.byId.get(id); if (!e) throw Error('cord ' + n.id + ': unknown layer ' + id);
              const a = e.getBoundingClientRect(); return [(a.left + a.width / 2 - box.left) / kx, (a.top + a.height / 2 - box.top) / ky]; };
            const A = mid(n.from), B = mid(n.to), F = [A[0] + fx * L, A[1] + fy * L];
            const E = [F[0] + (B[0] - F[0]) * c, F[1] + (B[1] - F[1]) * c];
            const dx = E[0] - A[0], dy = E[1] - A[1], dist = Math.max(1, Math.hypot(dx, dy)), nx = -dy / dist, ny = dx / dist;
            const P = (f, q) => [A[0] + f * dx + q * nx, A[1] + f * dy + q * ny + c * sag * 4 * f * (1 - f)].map(z => z.toFixed(2)).join(' ');
            const d = 'M ' + P(0, 0) + ' C ' + P(.24, bow) + ' ' + P(.76, bow) + ' ' + P(1, 2.6) + ' Q ' + P(1.13, 0) + ' ' + P(1, -2.6) +
              ' C ' + P(.73, -bow * .72) + ' ' + P(.18, -bow * .48) + ' ' + P(0, 0);
            for (const pe of strokes) pe.setAttribute('d', d);
          });
        };
      } else if (n.type !== 'group' && n.type !== undefined) throw Error('unknown node type ' + n.type);
      let follow = null;
      if (n.motionPath && Array.isArray(n.motionPath)) {
        // segment form: [{end, c1, c2, to}, ...] cubic Beziers from [0,0]; pathProgress 0..1 is
        // split across segments at their "end" fractions (offset added to x/y, no rotation)
        const segs = n.motionPath;
        follow = p => {
          p = Math.max(0, Math.min(1, p));
          let st = [0, 0], lim = 0;
          for (const s of segs) {
            if (p <= s.end) {
              const q = (p - lim) / (s.end - lim), u = 1 - q;
              const pt = st.map((a, k) => u * u * u * a + 3 * u * u * q * s.c1[k] + 3 * u * q * q * s.c2[k] + q * q * q * s.to[k]);
              return [pt[0], pt[1], 0];
            }
            st = s.to; lim = s.end;
          }
          return [st[0], st[1], 0];
        };
      } else if (n.motionPath) {
        const ns = 'http://www.w3.org/2000/svg';
        const svg = document.createElementNS(ns, 'svg'); svg.style.cssText = 'position:absolute;width:0;height:0';
        const pe = document.createElementNS(ns, 'path'); pe.setAttribute('d', n.motionPath.d); svg.append(pe); document.body.append(svg);
        const L = pe.getTotalLength();
        follow = u => {
          const s = Math.max(0, Math.min(1, u)) * L, a = pe.getPointAtLength(s);
          const b = pe.getPointAtLength(Math.min(L, s + 0.5)), c = pe.getPointAtLength(Math.max(0, s - 0.5));
          return [a.x, a.y, n.motionPath.rotate ? Math.atan2(b.y - c.y, b.x - c.x) * 180 / Math.PI : 0];
        };
      }
      const kids = [];
      if (n.mask) {
        // mask: asset whose alpha masks this node (stretched over its box)
        const mu = 'url("' + (await this.image(n.mask)).src + '")';
        Object.assign(el.style, { webkitMaskImage: mu, maskImage: mu, webkitMaskSize: '100% 100%', maskSize: '100% 100%' });
      }
      for (const c of n.children || []) kids.push(await this.build(c, el));
      return async (T, G) => {
        if (G === undefined) G = T;
        const on = T >= span[0] && T < span[1];
        el.style.display = on ? '' : 'none';
        if (!on) return;
        const t = mapClock(clock, T);
        const v = (k, f) => {
          const q = tr[k];
          if (q && q.base !== undefined && !Array.isArray(q)) {
            let r = sample(q.base, t, f);
            for (const a of q.add) r += a.gain * this.signal(a.signal, a.out || 'height', G);
            return r;
          }
          return sample(q, t, f);
        };
        let warp = '';
        if (n.follow) {  // follow: {views: id} -> ride that views layer's camera warp (identity when it is not on)
          let M = null;
          if (n.follow.warp !== undefined) M = this.namedWarp(n.follow.warp, G);
          else { const w = this.warps[n.follow.views]; if (w && w.G === this.now) M = w.M; }
          if (M) {  // conjugate by the node's transform origin so the warp acts in parent (screen) space
            const o = [org[0] * w, org[1] * h];
            if (o[0] || o[1]) M = mul3([1, 0, -o[0], 0, 1, -o[1], 0, 0, 1], mul3(M, [1, 0, o[0], 0, 1, o[1], 0, 0, 1]));
            warp = css3(M);
          }
          el.style.transform = warp;
        }
        let cam = '';
        if (n.camera !== undefined) {  // camera: name -> filmed through that shared camera (outermost, parent space)
          let M = this.namedCamera(n.camera, G);
          const o = [org[0] * w, org[1] * h];
          if (o[0] || o[1]) M = mul3([1, 0, -o[0], 0, 1, -o[1], 0, 0, 1], mul3(M, [1, 0, o[0], 0, 1, o[1], 0, 0, 1]));
          cam = css3(M);
          if (!moves) el.style.transform = cam + warp;
        }
        if (moves) {
          const [fx, fy, fa] = follow ? follow(v('pathProgress', 0)) : [0, 0, 0];
          el.style.transform = cam + warp + 'translate(' + (v('x', x) + fx).toFixed(3) + 'px,' + (v('y', y) + fy).toFixed(3) + 'px) rotate(' + (v('angle', 0) + fa).toFixed(3) +
            'deg) scale(' + v('scale', 1).toFixed(5) + ') scale(' + v('stretchX', 1).toFixed(6) + ',' + v('stretchY', 1).toFixed(6) +
            ') rotateY(' + v('turn', 0).toFixed(3) + 'deg)' + (tr.pitch !== undefined ? ' rotateX(' + v('pitch', 0).toFixed(3) + 'deg)' : '');
        }
        if (tr.opacity !== undefined) el.style.opacity = v('opacity', 1).toFixed(4);
        if (tr.sweep !== undefined) {
          const [ang, soft, core] = n.sweepShape || [105, 65, 16], m = v('sweep', 0) * 100;
          const g = 'linear-gradient(' + ang + 'deg,transparent ' + (m - soft) + '%,black ' + (m - core) + '%,black ' + (m + core) + '%,transparent ' + (m + soft) + '%)';
          el.style.webkitMaskImage = g; el.style.maskImage = g;
        }
        const ins = [
          tr.revealUp !== undefined ? (1 - v('revealUp', 1)) * 100 : 0,
          tr.revealRight !== undefined ? (1 - v('revealRight', 1)) * 100 : 0,
          tr.revealDown !== undefined ? (1 - v('revealDown', 1)) * 100 : 0,
          tr.revealLeft !== undefined ? (1 - v('revealLeft', 1)) * 100 : 0];
        if (hasReveal) el.style.clipPath = 'inset(' + ins.map(p => p.toFixed(3) + '%').join(' ') + ')';
        const f = [];
        if (tr.blur !== undefined) f.push('blur(' + Math.max(0, v('blur', 0)).toFixed(3) + 'px)');
        if (tr.brightness !== undefined) f.push('brightness(' + v('brightness', 1).toFixed(4) + ')');
        if (gradeUrl) f.unshift(gradeUrl);
        if (f.length) el.style.filter = f.join(' '); else if (baseFilter) el.style.filter = baseFilter;
        if (content) await content(t);
        for (const k of kids) await k(t, G);
      };
    }
  }

  // ---- includes (see header): root file + fragment files -> one scene object ----
  const INC = '$include';
  const isIncObj = v => v && typeof v === 'object' && !Array.isArray(v) && Object.prototype.hasOwnProperty.call(v, INC);
  function collectIncludes(v, out) {
    if (Array.isArray(v)) { for (const e of v) collectIncludes(e, out); }
    else if (v && typeof v === 'object') {
      if (isIncObj(v)) for (const r of [].concat(v[INC])) out.add(r);
      for (const [k, x] of Object.entries(v)) if (k !== INC) collectIncludes(x, out);
    }
    return out;
  }
  async function resolveIncludes(spec, sceneUrl, fetchJson) {
    const base = new URL(sceneUrl, location.href);
    const files = new Map();                                     // absolute url -> parsed JSON
    const fileOf = ref => new URL(String(ref).split('#')[0], base).href;
    const at = ref => {                                          // value at file#pointer (a fresh copy)
      const i = String(ref).indexOf('#'), ptr = i < 0 ? '' : String(ref).slice(i + 1);
      let v = files.get(fileOf(ref));
      for (const p of ptr.split('/').slice(1)) {
        const k = p.replace(/~1/g, '/').replace(/~0/g, '~');
        if (v === null || typeof v !== 'object' || !Object.prototype.hasOwnProperty.call(v, k)) throw Error('include ' + ref + ': no "' + k + '"');
        v = v[k];
      }
      return JSON.parse(JSON.stringify(v));
    };
    const expand = v => {                                        // one level: replace every include by its target
      if (Array.isArray(v)) {
        const out = [];
        for (const e of v) {
          if (isIncObj(e)) { const g = at(e[INC]); if (!Array.isArray(g)) throw Error('include ' + e[INC] + ' inside an array must point at an array'); out.push(...g); }
          else out.push(expand(e));
        }
        return out;
      }
      if (v && typeof v === 'object') {
        const out = {};
        for (const [k, x] of Object.entries(v)) if (k !== INC) out[k] = expand(x);
        if (isIncObj(v)) for (const r of [].concat(v[INC])) {
          const g = at(r);
          if (!g || typeof g !== 'object' || Array.isArray(g)) throw Error('include ' + r + ' inside an object must point at an object');
          for (const [k, x] of Object.entries(g)) { if (Object.prototype.hasOwnProperty.call(out, k)) throw Error('include ' + r + ': "' + k + '" is defined twice'); out[k] = x; }
        }
        return out;
      }
      return v;
    };
    const get = fetchJson || (async u => { const r = await fetch(u); if (!r.ok) throw Error('include ' + u + ' ' + r.status); return r.json(); });
    for (let round = 0; ; round++) {
      const refs = collectIncludes(spec, new Set());
      if (!refs.size) return spec;
      if (round > 16) throw Error('includes nested too deep (a loop?)');
      await Promise.all([...new Set([...refs].map(fileOf))].filter(u => !files.has(u)).map(async u => files.set(u, await get(u))));
      spec = expand(spec);
    }
  }

  async function load(sceneUrl, stage) {
    const spec = await resolveIncludes(await (await fetch(sceneUrl)).json(), sceneUrl);
    if (spec.format !== 'muse-scene/2') throw Error('not a muse-scene/2 file');
    const [W, H] = spec.size;
    Object.assign(stage.style, { width: W + 'px', height: H + 'px', background: spec.background || '#000' });
    const host = document.createElement('div');
    Object.assign(host.style, { position: 'absolute', inset: '0', overflow: 'hidden' });
    stage.append(host);
    let gradeCM = null, gradeKeys = null;
    if (spec.grade && (spec.grade.matrix || spec.grade.keys)) {
      const ns = 'http://www.w3.org/2000/svg';
      const svg = document.createElementNS(ns, 'svg'); svg.setAttribute('width', '0'); svg.setAttribute('height', '0');
      svg.style.position = 'absolute';
      const fl = document.createElementNS(ns, 'filter'); fl.id = 'muse-grade';
      fl.setAttribute('color-interpolation-filters', 'sRGB');
      const cm = document.createElementNS(ns, 'feColorMatrix'); cm.setAttribute('type', 'matrix');
      gradeCM = cm; gradeKeys = spec.grade.keys || [[0, spec.grade.matrix]];
      cm.setAttribute('values', gradeKeys[0][1].join(' '));
      fl.append(cm); svg.append(fl); stage.append(svg);
      host.style.filter = 'url(#muse-grade)';
    }
    const scene = new Scene(spec, new URL(sceneUrl, location.href), stage);
    if (gradeKeys) gradeKeys = gradeKeys.map(([t, m, e]) => [scene.time(t), m, e]);
    const grade = t => {
      if (!gradeCM) return;
      const vals = gradeKeys[0][1].map((_, i) => sample(gradeKeys.map(([kt, m, e]) => [kt, m[i], e]), t, 0));
      gradeCM.setAttribute('values', vals.map(v => v.toFixed(6)).join(' '));
    };
    const draw = await scene.build(spec.root, host);
    const fps = spec.fps || 30;
    const frames = Math.round(spec.duration * fps);
    return {
      spec, fps, frames,
      async renderTime(t) { scene.now = t; scene.post = []; grade(t); await draw(t); for (const f of scene.post) f(); await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))); },
      async renderFrame(i) { await this.renderTime(i / fps); },
    };
  }
  window.MuseScene = { load, sample, mapClock, resolveIncludes };
})();
