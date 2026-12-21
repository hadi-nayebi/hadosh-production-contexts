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
 *          picks one (rounded), or with interpolate "blend" cross-fades neighbours at fractional pose,
 *          or with interpolate "warp" shows ONLY the nearest still, warped toward the fractional pose
 *          by its per-view homography (still i by lerp(I, H, a) for a < 0.5, still i+1 by
 *          lerp(inv(H), I, a) from a = 0.5): never two stills at once, so no double image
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
 *     an emphasis swell, e.g. on a spoken mention. at: scene time, cue, a LIST of them, or a
 *     word anchor {beat, word_id, offset_s} (peak = word onset + offset_s; resolveSequence
 *     resolves it against beat.words, so no absolute seconds / say-* cue is stored)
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
 *
 * Objects (generic; one identity per visual object, declared once at its accepted level):
 *   root "objects": {"<object id>": {"asset": "<asset id>", "states": {"<name>": "<asset id>"}, ...}}
 *   A node draws an object with "object_id": "<object id>" (optional "object_state": "<name>") instead of "asset";
 *   resolveIncludes fills its asset from the registry, so changing the object's asset in ONE place changes every
 *   beat, scene and unit that shows it. A node may not carry both "object_id" and "asset" (one owner); an unknown
 *   object or state is an error. Resolution is idempotent: the filled node is marked "_object_filled", so a scene
 *   resolved twice (live.js, then load()) resolves the same way. Other registry keys (level, baked_into, superseded, why) are for the checker.
 *
 * Containers (root "sequence"; nested video -> unit -> scene -> beat, each with visual.nodes in its own clock):
 *   beat   beats[i].visual.nodes   beat-local s (0 = beat start), drawn only during the beat
 *   scene  scenes [{id, unit?, beats: [first, last], title?, src?, visual: {nodes}}]  a run of consecutive
 *          beats (film order) inside its unit; scenes never share a beat; a beat may say scene_id (must agree).
 *          Nodes in scene-local s (0 = first beat start); ["@B", off] / ["@B", "beat_end"] anchors resolve only
 *          to beats inside the scene (any other beat is refused). Drawn only during the scene.
 *   unit   units[i].visual.nodes   unit-local s, "@beat" anchors
 *   z-order: unit < scene < beat. A scene without visual.nodes draws nothing (frames unchanged).
 * Variants (generic A/B versions of one stretch; full doc compiler/v2/VARIANTS.md):
 *   variants {<group id>: {fork_beat, rejoin_beat, default, decided?, options: [
 *   scope: "unit" + unit: "<unit id>" makes the stretch a whole unit: fork_beat = the unit's
 *   first beat, rejoin_beat = its LAST beat, and the rejoin time is that beat's end (the next
 *   unit's hinge); the inline option lists the unit's beats, every other option is a full unit
 *   container. No fork/rejoin seconds are stored either way -- the resolver derives them.
 *              {id, label, inline: true}                                   the stretch as it is in the timeline, or
 *              {id, label, length, picture: "own"|"base", beats, nodes, audio}  a complete container on its OWN clock
 *                                                                          (0 = fork; asset ids from the top-level assets)
 *            ]}}
 *   load(url, stage, {alt: {group: option}}) plays the chosen options; with no choice, `decided` else `default`.
 *   The film then has a VIEWER timeline: before the fork it equals scene time; inside a chosen container the
 *   container's nodes draw at (viewer - fork) and the scene underneath holds at the fork ("own") or is retimed
 *   linearly across the container ("base"); after it, scene time = viewer time - (sum of length differences).
 *   film.spec is the viewer-time copy (beats, audio clips and music edits moved; duration grown) so sound, scrub
 *   bar and captions follow the choice; film.base is the scene as written. When every chosen option is inline
 *   (the default case) nothing is transformed: film.spec is the scene object itself and frames are identical.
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
  // {"interp":"spline","keys":[[t,v],...]}: monotone cubic Hermite (Fritsch–Carlson) through every key.
  // No overshoot, speed stays non-zero through interior keys; slope 0 only at the first and last key (ease in/out).
  // Vector values are splined per component. Per-key ease modes are ignored. Tangents are derived from the keys only
  // (cached on the track object), so frames stay identical however they are rendered.
  function splineTangents(K, c) {
    const n = K.length, d = [], m = new Array(n).fill(0), v = k => (c < 0 ? K[k][1] : K[k][1][c]);
    for (let i = 0; i < n - 1; i++) d.push((v(i + 1) - v(i)) / (K[i + 1][0] - K[i][0]));
    for (let i = 1; i < n - 1; i++) {
      if (d[i - 1] * d[i] <= 0) { m[i] = 0; continue; }
      const h0 = K[i][0] - K[i - 1][0], h1 = K[i + 1][0] - K[i][0], w1 = 2 * h1 + h0, w2 = h1 + 2 * h0;
      m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i]);   // weighted harmonic mean (Fritsch–Butland), monotone
    }
    return m;
  }
  function splineSample(track, t, fallback) {
    const K = track.keys;
    if (!Array.isArray(K) || !K.length) return fallback;
    if (K.length === 1 || t <= K[0][0]) return K[0][1];
    if (t >= K[K.length - 1][0]) return K[K.length - 1][1];
    const vec = Array.isArray(K[0][1]);
    if (!track._m) track._m = vec ? K[0][1].map((_, c) => splineTangents(K, c)) : splineTangents(K, -1);
    let i = 1; while (t > K[i][0]) i++;
    const t0 = K[i - 1][0], t1 = K[i][0], h = t1 - t0, u = (t - t0) / h, u2 = u * u, u3 = u2 * u;
    const h00 = 2 * u3 - 3 * u2 + 1, h10 = u3 - 2 * u2 + u, h01 = -2 * u3 + 3 * u2, h11 = u3 - u2;
    const f = (a, b, ma, mb) => h00 * a + h10 * h * ma + h01 * b + h11 * h * mb;
    if (!vec) return f(K[i - 1][1], K[i][1], track._m[i - 1], track._m[i]);
    return K[i - 1][1].map((a, c) => f(a, K[i][1][c], track._m[c][i - 1], track._m[c][i]));
  }
  function sample(track, t, fallback) {
    if (track === undefined) return fallback;
    if (typeof track === 'number') return track;
    let log = false;
    if (track && !Array.isArray(track) && track.keys) {
      if (track.interp === 'spline') return splineSample(track, t, fallback);
      log = track.interp === 'log'; track = track.keys;
    }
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
  // 4-point homography (row-major 3x3) mapping src[i] -> dst[i]
  function homography(src, dst) {
    const A = [], b = [];
    for (let i = 0; i < 4; i++) { const [x, y] = src[i], [u, v] = dst[i];
      A.push([x, y, 1, 0, 0, 0, -u * x, -u * y]); b.push(u); A.push([0, 0, 0, x, y, 1, -v * x, -v * y]); b.push(v); }
    for (let c = 0; c < 8; c++) {  // Gaussian elimination, partial pivoting
      let piv = c; for (let r = c + 1; r < 8; r++) if (Math.abs(A[r][c]) > Math.abs(A[piv][c])) piv = r;
      [A[c], A[piv]] = [A[piv], A[c]]; [b[c], b[piv]] = [b[piv], b[c]];
      for (let r = 0; r < 8; r++) if (r !== c) { const f = A[r][c] / A[c][c]; for (let k = c; k < 8; k++) A[r][k] -= f * A[c][k]; b[r] -= f * b[c]; }
    }
    return [0, 1, 2, 3, 4, 5, 6, 7].map(i => b[i] / A[i][i]).concat([1]);
  }
  const css3 = m => 'matrix3d(' + [m[0], m[3], 0, m[6], m[1], m[4], 0, m[7], 0, 0, 1, 0, m[2], m[5], 0, m[8]].map(x => x.toPrecision(10)).join(',') + ') ';

  // ---- space3d: generic JSON-driven 3D line layer (TOOL-3DLINE) -------------------------------------
  // Top-level "spaces": {name: {camera, points, clock?}}. A camera projects world points (any units) to the
  // drawing box of a space3d node (px). Modes: "lookat" (eye, target, up?, roll?), "orbit" (target, azimuth,
  // elevation, distance, roll?; z up, azimuth from +x toward +y, degrees), "basis" (eye, right, up, view);
  // focal "f" (px) or "fovY" (deg); "center" principal point (default box centre); "near" (default 0.05).
  // type "affine": screen = scale * (origin + matrix(2x3) . P), no depth (declaration order).
  // "drive": {use: sharedTrack} samples every camera track at q = that track's value (ease lives once, in q).
  // Every camera value and every point is a normal track (number / vector / keys / {keys, interp:"log"}).
  // Point refs: "name" (space point), [x,y,z] literal, {mean:[refs]}, {add:[ref, [dx,dy,dz]]}, "tip:<primId>".
  // Look comes from JSON "styles" (SPACE3D.md §6). Unstyled prims fall back to a neutral mid-grey (#808080), 1.5 px wide
  // (tree highlight: near-black #202020);
  // widths never drawn below minWidth (default 1.5 px, the legibility floor).
  const V3 = {
    sub: (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], add: (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]],
    mul: (a, s) => [a[0] * s, a[1] * s, a[2] * s], dot: (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2],
    cross: (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]],
    len: a => Math.hypot(a[0], a[1], a[2]), lerp: (a, b, u) => [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u],
  };
  V3.norm = a => { const l = V3.len(a) || 1; return V3.mul(a, 1 / l); };
  const D2R = Math.PI / 180;
  // colours: "#rrggbb" keys interpolated in OKLab (Ottosson 2020), output rounded to 8 bit
  const hex = c => { const m = /^#?([0-9a-f]{6})$/i.exec(c); if (!m) throw Error('bad colour ' + c); const n = parseInt(m[1], 16); return [(n >> 16) & 255, (n >> 8) & 255, n & 255]; };
  const s2l = c => { c /= 255; return c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4); };
  const l2s = c => Math.round(255 * Math.max(0, Math.min(1, c <= 0.0031308 ? 12.92 * c : 1.055 * Math.pow(c, 1 / 2.4) - 0.055)));
  function toOklab(rgb) {
    const [r, g, b] = rgb.map(s2l);
    const l = Math.cbrt(0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b), m = Math.cbrt(0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b),
      s = Math.cbrt(0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b);
    return [0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s, 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s, 0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s];
  }
  function fromOklab([L, A, B]) {
    const l = Math.pow(L + 0.3963377774 * A + 0.2158037573 * B, 3), m = Math.pow(L - 0.1055613458 * A - 0.0638541728 * B, 3), s = Math.pow(L - 0.0894841775 * A - 1.2914855480 * B, 3);
    return [l2s(4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s), l2s(-1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s), l2s(-0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s)];
  }
  function sampleColor(track, t, fallback) {
    if (track === undefined) return fallback;
    if (typeof track === 'string') return track;
    if (t <= track[0][0]) return track[0][1];
    for (let i = 1; i < track.length; i++) {
      const [t1, c1, mode] = track[i], [t0, c0] = track[i - 1];
      if (t <= t1) {
        const e = easeFn(mode)(clamp01((t - t0) / (t1 - t0))), a = toOklab(hex(c0)), b = toOklab(hex(c1));
        const [r, g, bl] = fromOklab(a.map((x, k) => x + (b[k] - x) * e));
        return 'rgb(' + r + ',' + g + ',' + bl + ')';
      }
    }
    return track[track.length - 1][1];
  }
  // deterministic PRNG (mulberry32) for seeded layouts: same seed, same picture, every render
  function rng(seed) { let a = seed >>> 0; return () => { a = (a + 0x6D2B79F5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }

  // Equation-driven roads. A curve is P(s) = origin + dir*s + sum_i axis_i * amount_i * f_i((s - shift_i) / scale_i)
  // with f from a fixed generic list (no eval): "atan" (2/pi)atan x, "tanh", "tan" (clamped to |x|<1.55), "sin", "x2" x|x|.
  // atan/tanh terms are asymptotic: the curve bends, then runs parallel to dir forever. s: [s0, s1]; s1 "inf" samples
  // s = s0 + span * tan(u * pi/2) (u in [0, uMax]) and stops at depth "far" (default 2000 world units), so the road
  // visibly runs into its vanishing point. samples default 96.
  const CURVE_FN = { atan: x => 2 / Math.PI * Math.atan(x), tanh: Math.tanh, tan: x => Math.tan(Math.max(-1.55, Math.min(1.55, x))), sin: Math.sin, x2: x => x * Math.abs(x), line: x => x };
  function sParams(p, C) {
    const [s0, s1] = p.s || [0, 'inf'], N = p.samples || 96, out = [];
    if (s1 !== 'inf') { for (let i = 0; i <= N; i++) out.push(s0 + (s1 - s0) * i / N); return out; }
    const span = p.span || 1, uMax = p.uMax || 0.995;
    for (let i = 0; i <= N; i++) out.push(s0 + span * Math.tan(i / N * uMax * Math.PI / 2));
    return out;
  }
  function curveAt(p, space, G, s, O, D) {
    let P = V3.add(O, V3.mul(D, s));
    for (const tm of p.terms || []) { const f = CURVE_FN[tm.fn || 'atan']; if (!f) throw Error('curve: unknown fn ' + tm.fn);
      P = V3.add(P, V3.mul(tm.axis, (tm.amount || 0) * f((s - (tm.shift || 0)) / (tm.scale || 1)))); }
    return P;
  }
  function farCut(P3, C, far) {  // stop sampling past depth "far"
    if (C.affine) return P3; const out = [];
    for (const P of P3) { out.push(P); if (V3.dot(V3.sub(P, C.eye), C.view) > far) break; }
    return out;
  }
  function curveSamples(p, space, G, C) {
    const O = space.point(p.origin || [0, 0, 0], G), D = V3.norm(p.dir || [1, 0, 0]);
    return farCut(sParams(p, C).map(s => curveAt(p, space, G, s, O, D)), C, p.far || 2000);
  }
  // Bundle: N roads merge smoothly into one trunk (origin, dir). Road i starts at "from"; its lateral offset from the
  // trunk decays from its start offset to its lane offset (lane rank - centre) * gap along laneAxis (rank = order of the
  // roads' start offsets along laneAxis, so lanes keep the start order) with
  // m(s) = 0.5(1 - tanh((s - at)/width)) ("tanh", default) or 0.5 - atan((s - at)/width)/pi ("atan"), normalised to 1 at the
  // road's start; optional wiggle {amp, freq, decay}: amp*sin(2pi freq (s-at))*exp(-((s-at)/decay)^2) along laneAxis
  // times (1 - m), so it only appears once a road has joined its lane (the small braid; amp capped at 0.45*gap when gap > 0). trunk: true draws the shared trunk line too. Roads may carry color/strokes/head.
  function bundleRoads(p, space, G, C) {
    const T0 = space.point(p.origin || [0, 0, 0], G), D = V3.norm(p.dir || [1, 0, 0]), M = p.merge || {}, at = M.at || 0, wd = M.width || 1;
    const fnm = M.fn || 'tanh', mf = fnm === 'atan' ? (x => 0.5 - Math.atan(x) / Math.PI) : (x => 0.5 * (1 - Math.tanh(x)));
    const lane = V3.norm(p.laneAxis || V3.cross(D, [0, 0, 1])), n = p.roads.length, gap = p.gap || 0, W = p.wiggle;
    const ss = sParams(p, C), out = [];
    // lanes follow the roads' start order along laneAxis (never array order), so no two roads ever cross;
    // wiggle amplitude is capped below half the lane gap (neighbours with different phases can't touch);
    // with gap 0 all roads wiggle in phase (they share one lane).
    const starts = p.roads.map(rd => { const rel = V3.sub(space.point(rd.from, G), T0); return V3.dot(V3.sub(rel, V3.mul(D, V3.dot(rel, D))), lane); });
    const rank = new Array(n); starts.map((v, i) => [v, i]).sort((a, b) => a[0] - b[0] || a[1] - b[1]).forEach(([, i], r) => { rank[i] = r; });
    const wAmp = W ? (gap > 0 ? Math.min(W.amp || 0, 0.45 * gap) : (W.amp || 0)) : 0;
    p.roads.forEach((rd, i) => {
      const F = space.point(rd.from, G), rel = V3.sub(F, T0), si = V3.dot(rel, D), oi = V3.sub(rel, V3.mul(D, si));
      const gi = V3.mul(lane, (rank[i] - (n - 1) / 2) * gap), m0 = mf((si - at) / wd) || 1e-9, P3 = [];
      const sList = [si].concat(ss.filter(x => x > si));
      for (const sv of sList) {
        // "exp": on-ramp, m = exp(-(s - s_i)/width) from the road's own start: steepest at the start, no inflection,
        // tangent to its lane at infinity (no lane-change S). tanh/atan: centred step at "at" (roads run straight, then shift).
        const m = fnm === 'exp' ? Math.exp(-Math.max(0, sv - si) / wd) : Math.min(1, mf((sv - at) / wd) / m0);
        let P = V3.add(T0, V3.add(V3.mul(D, sv), V3.add(gi, V3.mul(V3.sub(oi, gi), m))));
        if (W) P = V3.add(P, V3.mul(lane, wAmp * (1 - m) * Math.sin(2 * Math.PI * (W.freq || 1) * (sv - at) + (gap > 0 ? rank[i] : 0)) * Math.exp(-Math.pow((sv - at) / (W.decay || wd), 2))));
        P3.push(P);
      }
      out.push({ P3: farCut(P3, C, p.far || 2000), road: Object.assign({ kind: 'road' }, rd) });
    });
    if (p.trunk) out.push({ P3: farCut(ss.filter(x => x >= at).map(sv => V3.add(T0, V3.mul(D, sv))), C, p.far || 2000), road: typeof p.trunk === 'object' ? p.trunk : {} });
    return out;
  }
  class Space3D {
    constructor(scene, name, sp) {
      this.scene = scene; this.name = name; this.sp = sp; const c = sp.camera || {};
      this.cam = c; this.type = c.type || 'perspective';
      this.clock = sp.clock ? sp.clock.map(([a, b]) => [scene.time(a), b]) : null;
      this.ctr = {}; for (const [k, v] of Object.entries(c.tracks || {})) this.ctr[k] = scene.track(v);
      this.pts = {};
      for (const key of sp.data || []) {  // data assets {format:"muse-points/1", points:{name:[x,y,z]}, sets:{name:[point names]}}
        const D = scene.json3d.get(key); if (!D) throw Error('space ' + name + ': data asset not loaded ' + key);
        for (const [k, v] of Object.entries(D.points || {})) { if (this.pts[k] !== undefined) throw Error('space ' + name + ': point ' + k + ' defined twice'); this.pts[k] = v; }
        this.sets = Object.assign(this.sets || {}, D.sets || {});
      }
      for (const [k, v] of Object.entries(sp.points || {})) this.pts[k] = typeof v === 'object' && !Array.isArray(v) && (v.mean || v.add) ? v : scene.track(v);
      this.drive = c.drive ? scene.track(c.drive) : null;
    }
    camera(G, box) {  // camera state at global time G for a drawing box [w, h]
      if (this.scene.joinTime != null && this.scene.spec.sequence?.bridge_spaces?.includes(this.name))
        G = this.scene.joinTime;
      const t = mapClock(this.clock, G), q = this.drive ? sample(this.drive, G, 0) : t, T = this.ctr, s = k => sample(T[k], q, undefined);
      const [w, h] = box;
      if (this.type === 'affine') return { affine: true, M: this.cam.matrix, o: this.cam.origin || [0, 0], k: this.cam.scale === undefined ? 1 : this.cam.scale };
      const mode = this.cam.mode || 'lookat';
      let eye, right, up, view;
      if (mode === 'basis') { eye = s('eye'); right = s('right'); up = s('up'); view = s('view'); }
      else {
        let target = s('target') || [0, 0, 0];
        if (mode === 'orbit') {
          const az = (s('azimuth') || 0) * D2R, el = (s('elevation') || 0) * D2R, d = s('distance');
          eye = V3.add(target, [d * Math.cos(el) * Math.cos(az), d * Math.cos(el) * Math.sin(az), d * Math.sin(el)]);
        } else { eye = s('eye'); }
        view = V3.norm(V3.sub(target, eye));
        let hint = s('up') || [0, 0, 1];
        if (Math.abs(V3.dot(V3.norm(hint), view)) > 0.9999) hint = [0, 1, 0];
        right = V3.norm(V3.cross(view, hint)); up = V3.cross(right, view);
        const roll = (s('roll') || 0) * D2R;
        if (roll) { const c = Math.cos(roll), sn = Math.sin(roll); [right, up] = [V3.add(V3.mul(right, c), V3.mul(up, sn)), V3.sub(V3.mul(up, c), V3.mul(right, sn))]; }
      }
      const fov = s('fovY'), f = s('f') !== undefined ? s('f') : h / 2 / Math.tan((fov === undefined ? 40 : fov) * D2R / 2);
      const ctr = s('center') || [w / 2, h / 2];
      return { eye, right, up, view, f, cx: ctr[0], cy: ctr[1], near: this.cam.near || 0.05 };
    }
    project(C, P) {  // -> [x, y, depth] (depth <= near: behind the camera)
      if (C.affine) { const [a, b] = C.M; return [C.k * (C.o[0] + a[0] * P[0] + a[1] * P[1] + a[2] * P[2]), C.k * (C.o[1] + b[0] * P[0] + b[1] * P[1] + b[2] * P[2]), 1]; }
      const v = V3.sub(P, C.eye), d = V3.dot(v, C.view);
      return [C.cx + C.f * V3.dot(v, C.right) / d, C.cy - C.f * V3.dot(v, C.up) / d, d];
    }
    point(ref, G, ctx, seen) {  // resolve a point reference to world coordinates at global time G
      if (Array.isArray(ref)) return Array.isArray(ref[0]) ? sample(this.scene.track(ref), mapClock(this.clock, G), [0, 0, 0]) : ref;
      if (ref && typeof ref === 'object') {
        if (ref.mean) { const ps = ref.mean.map(r => this.point(r, G, ctx, seen)); return V3.mul(ps.reduce(V3.add, [0, 0, 0]), 1 / ps.length); }
        if (ref.add) return V3.add(this.point(ref.add[0], G, ctx, seen), ref.add[1]);
        throw Error('bad point ref ' + JSON.stringify(ref));
      }
      if (typeof ref === 'string' && ref.startsWith('tip:')) {
        const f = this.scene.tips.get(ref.slice(4)); if (!f) throw Error('unknown tip ' + ref); return f(G);
      }
      seen = seen || new Set(); if (seen.has(ref)) throw Error('point cycle at ' + ref); seen.add(ref);
      const p = this.pts[ref]; if (p === undefined) throw Error('space ' + this.name + ': unknown point ' + ref);
      if (p.mean || p.add) return this.point(p, G, ctx, seen);
      return sample(p, mapClock(this.clock, G), [0, 0, 0]);
    }
  }

  // clip a 3D segment to the near plane; returns [A, B] or null
  function nearClip(C, A, B) {
    if (C.affine) return [A, B];
    const da = V3.dot(V3.sub(A, C.eye), C.view) - C.near, db = V3.dot(V3.sub(B, C.eye), C.view) - C.near;
    if (da < 0 && db < 0) return null;
    if (da >= 0 && db >= 0) return [A, B];
    const u = da / (da - db), M = V3.lerp(A, B, u);
    return da < 0 ? [M, B] : [A, M];
  }

  // R41: seeded branching tree. p: {root, dir?, levels, branch (count or [min,max]), length, decay?, spread (deg),
  // jitter (deg), taper?, seed, maxSegments?}. Each segment {a, b, level, w, path:"0.2.1"}. Deterministic.
  function growTree(p, space, G) {
    const r = rng(p.seed || 1), root = space.point(p.root || [0, 0, 0], G), cap = p.maxSegments || 3000, out = [];
    const decay = p.decay === undefined ? 0.68 : p.decay, taper = p.taper === undefined ? 0.72 : p.taper;
    const spread = (p.spread === undefined ? 38 : p.spread) * D2R, jit = (p.jitter === undefined ? 14 : p.jitter) * D2R;
    const nb = () => Array.isArray(p.branch) ? p.branch[0] + Math.floor(r() * (p.branch[1] - p.branch[0] + 1)) : (p.branch || 3);
    const perp = d => { let u = V3.cross(d, [0, 0, 1]); if (V3.len(u) < 1e-6) u = V3.cross(d, [1, 0, 0]); u = V3.norm(u); return [u, V3.cross(d, u)]; };
    const turn = (d, ang, phi) => { const [u, v] = perp(d), side = V3.add(V3.mul(u, Math.cos(phi)), V3.mul(v, Math.sin(phi)));
      return V3.norm(V3.add(V3.mul(d, Math.cos(ang)), V3.mul(side, Math.sin(ang)))); };
    const rootDirs = p.dirs || (() => { const k = p.trunks || 6, ds = []; for (let i = 0; i < k; i++) { const z = 2 * r() - 1, a = 2 * Math.PI * r(), s = Math.sqrt(1 - z * z); ds.push([s * Math.cos(a), s * Math.sin(a), z]); } return ds; })();
    const grow = (a, d, L, w, level, path) => {
      if (out.length >= cap) return;
      const b = V3.add(a, V3.mul(d, L * (0.8 + 0.4 * r())));
      out.push({ a, b, level, w, path });
      if (level + 1 >= (p.levels || 4)) return;
      const k = nb(), phi0 = r() * 2 * Math.PI;
      for (let i = 0; i < k; i++) grow(b, turn(d, spread * (0.6 + 0.8 * r()) + (r() - 0.5) * jit, phi0 + i * 2 * Math.PI / k + (r() - 0.5) * jit), L * decay, w * taper, level + 1, path + '.' + i);
    };
    rootDirs.forEach((d, i) => grow(root, V3.norm(d), p.length || 1, 1, 0, String(i)));
    out.depthMax = (p.levels || 4) - 1;
    return out;
  }

  // space3d node: draws "prims" of one space on a canvas the size of its box (DPR-aware).
  // Projected points are in the PARENT's px (the frame for top-level nodes); the canvas is offset by the box.
  // Glow (TOOL-GLOW, default off): any stroked prim may carry glow {blur px (6), alpha (0.5), width px (3x width), color?} = additive blurred halo
  // under its strokes; prim kind "dots" may carry glow {blur (6), alpha (0.6), scale (2.5x radius), color?} = glowing dot (e.g. origin).
  // Fan's own glow is a NUMBER (blur px for its fill); an object glow on a fan also gives its strokes the TOOL-GLOW halo.
  // Prim kinds: line, arrow, polyline, fan, rightAngle, grid, polylineSet, frame (3 local axes), sphereDots, tree, leader, sprite.
  // Common prim fields: id, color (#hex or OKLab colour keys), width (px, floor 1.5), opacity, edge {color, width},
  // dash [on, off] (px), depthSort (node level, default true), tracks {draw, opacity, scale, width, color, solid, headOpacity,
  // carry, lift, dim, reduce}. Signals: tracks may be {base, add:[{signal, out}]} as everywhere in the player.
  // Node fields: stagger {tracks:[...], step, order?}; motionBlur {shutter (deg), samples}.
  function buildSpace3D(scene, n, el, w, h) {
    const space = scene.space(n.space), [bx, by] = n.box || [0, 0];  // projection is in parent px; canvas offset by the box
    const cv = document.createElement('canvas');
    const dpr = n.dpr || window.devicePixelRatio || 1;
    cv.width = Math.round(w * dpr); cv.height = Math.round(h * dpr);
    Object.assign(cv.style, { width: w + 'px', height: h + 'px', display: 'block' });
    el.append(cv);
    let ctx = cv.getContext('2d'); const mainCtx = ctx;
    const styles = scene.spec.styles || {};
    // kind "points": {set | names, mode "dots" | "arrows", from (arrows), ...style} expands to one arrow per point
    // (id "<id>:<point>") or draws dots; the set comes from the space's data assets.
    const expanded = [];
    for (const p0 of n.prims || []) {
      if (p0.kind !== 'points') { expanded.push(p0); continue; }
      const names = p0.names || (space.sets || {})[p0.set]; if (!names) throw Error('points: unknown set ' + p0.set);
      if ((p0.mode || 'dots') === 'arrows') names.forEach(nm => expanded.push(Object.assign({}, p0, { kind: 'arrow', id: (p0.id || 'pts') + ':' + nm, to: nm })));
      else expanded.push(Object.assign({}, p0, { kind: 'dots', names }));
    }
    const prims = expanded.map((p0, k) => {
      if (p0.style && !styles[p0.style]) throw Error('unknown style ' + p0.style);
      const p = Object.assign({}, p0.style ? styles[p0.style] : {}, p0);
      const tr = {}; for (const [key, v] of Object.entries(p.tracks || {})) tr[key] = key === 'color' ? (Array.isArray(v) ? v.map(([a, c, e]) => [scene.time(a), c, e]) : v) : scene.track(v);
      return { p, tr, k };
    });
    const stg = n.stagger || null, order = stg && stg.order ? stg.order : null;
    const lag = q => { if (!stg) return 0; const i = order ? order.indexOf(q.p.id) : q.k; return i < 0 ? 0 : i * (stg.step === undefined ? 0.067 : stg.step); };
    const val = (q, key, t, G, f) => {
      const tt = stg && stg.tracks.includes(key) ? t - lag(q) : t, x = q.tr[key];
      if (x && x.base !== undefined && !Array.isArray(x)) { let r = sample(x.base, tt, f); for (const a of x.add) r += a.gain * scene.signal(a.signal, a.out || 'scale', G); return r; }
      return sample(x, tt, f);
    };
    // polyline-set assets are fetched once at build (see build: scene.json3d)
    for (const q of prims) if (q.p.kind === 'polylineSet') q.asset = scene.json3d.get(q.p.asset);
    for (const q of prims) if (q.p.kind === 'plane') q.img = scene.planeImgs.get(q.p.asset);
    // tips of arrows/lines, for "tip:<id>" refs (current drawn end, world units)
    const lineEnds = (q, G, t) => {
      const p = q.p;
      let A = space.point(p.from, G), B = space.point(p.to, G);
      if (p.carry) {  // R33: a parallel copy of another line carried toward a point and lengthened, ONE track
        const src = prims.find(r => r.p.id === p.carry.of); if (!src) throw Error('carry: unknown prim ' + p.carry.of);
        const sA = space.point(src.p.from, G), sB = space.point(src.p.to, G), c = clamp01(val(q, 'carry', t, G, 0));
        const [f0, f1] = p.carry.length || [1, 1], dir = V3.sub(sB, sA);
        A = V3.lerp(sA, space.point(p.carry.to, G), c); B = V3.add(A, V3.mul(dir, f0 + (f1 - f0) * c));
      }
      const d = clamp01(val(q, 'draw', t, G, 1));
      return [A, V3.lerp(A, B, d), B];
    };
    for (const q of prims) if (q.p.id && (q.p.kind === 'arrow' || q.p.kind === 'line'))
      scene.tips.set(q.p.id, G => lineEnds(q, G, mapClock(n.clock ? n.clock.map(([a, b]) => [scene.time(a), b]) : null, G))[1]);
    const geomOut = [];

    // Stroke model = the path node's: a list of passes {color, width, cap, dash ("6 4" or [6,4]), dx, dy, opacity, blur};
    // in 3D, dy is a perpendicular screen offset (px, left of travel), so a "bevel stripe" stays on the same side of a
    // shaft at any angle. Without "strokes", one pass {color, width}. edge {color, width} adds an outline pass below.
    // All widths in screen px, times st.k (depth scaling, see widthMode), floored at minWidth (default 1.5 px).
    const dashArr = d => !d ? [] : (typeof d === 'string' ? d.trim().split(/[ ,]+/).map(Number) : d);
    function offsetPath(P, o) {
      if (!o) return P;
      return P.map((p, i) => { const a = P[Math.max(0, i - 1)], b = P[Math.min(P.length - 1, i + 1)]; let dx = b[0] - a[0], dy = b[1] - a[1]; const l = Math.hypot(dx, dy) || 1;
        return [p[0] + dy / l * o, p[1] - dx / l * o]; });
    }
    function strokePath(pts2, st) {  // pts2: screen points
      if (pts2.length < 2 || st.alpha <= 0) return;
      const k = st.k || 1, floor = st.minWidth === undefined ? 1.5 : st.minWidth;
      const passes = st.strokes ? st.strokes.map(x => Object.assign({ color: st.color }, x)) : [{ color: st.color, width: st.width, dash: st.dash, cap: st.cap }];
      if (st.edge) passes.unshift({ color: st.edge.color, width: (st.width || passes[0].width) + 2 * (st.edge.width || 1), cap: st.cap, dash: st.dash });
      let wmax = 0;
      if (st.glow) {  // TOOL-GLOW: additive blurred halo under the normal passes; prim option glow {blur, alpha, width?, color?}; off when absent
        const g = st.glow, gw = Math.max(floor, (g.width === undefined ? (st.width || passes[0].width || 1.5) * 3 : g.width) * k);
        ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = st.alpha * (g.alpha === undefined ? 0.5 : g.alpha);
        ctx.filter = 'blur(' + ((g.blur === undefined ? 6 : g.blur) * k) + 'px)'; ctx.lineCap = st.cap || 'round'; ctx.lineJoin = 'round'; ctx.setLineDash(dashArr(st.dash));
        ctx.beginPath(); ctx.moveTo(pts2[0][0], pts2[0][1]); for (let i = 1; i < pts2.length; i++) ctx.lineTo(pts2[i][0], pts2[i][1]);
        ctx.strokeStyle = g.color || passes[passes.length - 1].color || st.color; ctx.lineWidth = gw; ctx.stroke(); ctx.restore();
      }
      for (const ps of passes) {
        const P = offsetPath(pts2, (ps.dy || 0) * k), wpx = Math.max(floor, (ps.width === undefined ? 1.5 : ps.width) * k); wmax = Math.max(wmax, wpx);
        ctx.save(); ctx.globalAlpha = st.alpha * (ps.opacity === undefined ? 1 : ps.opacity); ctx.lineCap = ps.cap || st.cap || 'round'; ctx.lineJoin = 'round';
        ctx.setLineDash(ps.dash !== undefined ? dashArr(ps.dash) : dashArr(st.dash)); if (ps.blur) ctx.filter = 'blur(' + ps.blur * k + 'px)';
        ctx.beginPath(); ctx.moveTo(P[0][0] + (ps.dx || 0), P[0][1]); for (let i = 1; i < P.length; i++) ctx.lineTo(P[i][0] + (ps.dx || 0), P[i][1]);
        if (st.shaftFade && /^#[0-9a-f]{6}$/i.test(ps.color)) {  // smooth tip->origin alpha gradient
          const [r, g, b] = hex(ps.color), sf = st.shaftFade;
          const gr = ctx.createLinearGradient(sf.from[0], sf.from[1], sf.to[0], sf.to[1]);
          const rgba = a => 'rgba(' + r + ',' + g + ',' + b + ',' + a + ')';
          gr.addColorStop(0, rgba(1)); gr.addColorStop(Math.min(1, sf.solid), rgba(1));
          gr.addColorStop(Math.min(1, sf.end), rgba(0)); gr.addColorStop(1, rgba(0));
          ctx.strokeStyle = gr;
        } else ctx.strokeStyle = ps.color;
        ctx.lineWidth = wpx; ctx.stroke(); ctx.restore();
      }
      geomOut.push({ kind: 'stroke', pts: pts2.map(p => [+p[0].toFixed(2), +p[1].toFixed(2)]), width: +wmax.toFixed(2) });
    }
    function fillPoly(pts2, color, alpha, blurPx) {
      if (pts2.length < 3 || alpha <= 0) return;
      ctx.save(); ctx.globalAlpha = alpha; ctx.fillStyle = color; if (blurPx) ctx.filter = 'blur(' + blurPx + 'px)';
      ctx.beginPath(); ctx.moveTo(pts2[0][0], pts2[0][1]); for (let i = 1; i < pts2.length; i++) ctx.lineTo(pts2[i][0], pts2[i][1]); ctx.closePath(); ctx.fill();
      ctx.restore();
    }
    // project a 3D polyline (near-clipped per segment) to screen pieces
    function proj3(C, P3) {
      const out = []; let cur = [];
      for (let i = 0; i + 1 < P3.length; i++) {
        const s = nearClip(C, P3[i], P3[i + 1]);
        if (!s) { if (cur.length) out.push(cur); cur = []; continue; }
        const a = space.project(C, s[0]), b = space.project(C, s[1]);
        if (!cur.length) cur.push(a);
        else { const l = cur[cur.length - 1]; if (Math.abs(l[0] - a[0]) > 1e-6 || Math.abs(l[1] - a[1]) > 1e-6) { out.push(cur); cur = [a]; } }
        cur.push(b);
      }
      if (cur.length) out.push(cur);
      return out;
    }
    function trim3(P3, d) {  // keep the first fraction d of a 3D polyline (by 3D length)
      if (d >= 1) return P3; if (d <= 0) return [];
      const L = []; let tot = 0; for (let i = 1; i < P3.length; i++) { const l = V3.len(V3.sub(P3[i], P3[i - 1])); L.push(l); tot += l; }
      let want = tot * d; const out = [P3[0]];
      for (let i = 1; i < P3.length; i++) { if (want >= L[i - 1]) { out.push(P3[i]); want -= L[i - 1]; } else { out.push(V3.lerp(P3[i - 1], P3[i], L[i - 1] ? want / L[i - 1] : 0)); break; } }
      return out;
    }
    function head(C, q, tipW, baseW, st, t, G, s) {  // arrowhead at tip (world), shaft direction from baseW
      const p = q.p, hd = p.head; if (!hd) return;
      const ho = clamp01(val(q, 'headOpacity', t, G, 1)) * st.alpha; if (ho <= 0) return;
      if (hd.shape === 'cone3d') {  // R23: true cone, silhouette = convex hull of apex + base circle; end-on -> disc
        const ax = V3.norm(V3.sub(tipW, baseW)), r = hd.r * s, L = hd.L * s, bc = V3.sub(tipW, V3.mul(ax, L));
        let u = V3.cross(ax, [0, 0, 1]); if (V3.len(u) < 1e-6) u = V3.cross(ax, [0, 1, 0]); u = V3.norm(u); const v = V3.cross(ax, u);
        const pts = [space.project(C, tipW)];
        for (let i = 0; i < 24; i++) { const a = i / 24 * 2 * Math.PI; pts.push(space.project(C, V3.add(bc, V3.add(V3.mul(u, r * Math.cos(a)), V3.mul(v, r * Math.sin(a)))))); }
        if (pts.some(z => z[2] <= C.near)) return;
        const hull = convexHull(pts.map(z => [z[0], z[1]]));
        fillPoly(hull, st.color, ho);
        if (hd.rim) { const ring = pts.slice(1).map(z => [z[0], z[1]]); ring.push(ring[0]); strokePath(ring, { color: hd.rim.color, width: hd.rim.width || 1.5, alpha: ho }); }
        return;
      }
      const a = space.project(C, tipW), b = space.project(C, baseW);
      if (a[2] <= C.near) return;
      let dx = a[0] - b[0], dy = a[1] - b[1]; const l = Math.hypot(dx, dy); if (l < 1e-6) return; dx /= l; dy /= l;
      const sc = (hd.size === 'depth' && !C.affine ? (hd.refDepth || a[2]) / a[2] : 1) * s * (st.k || 1);
      const L = (hd.length || 14) * sc, W = (hd.width || 10) * sc, bx = a[0] - dx * L, by = a[1] - dy * L;
      const tri = [[a[0], a[1]], [bx - dy * W / 2, by + dx * W / 2], [bx + dy * W / 2, by - dx * W / 2]];
      if (hd.shape === 'cone') {  // two-tone faceted cone look: lit half + shaded half
        fillPoly([tri[0], tri[1], [bx, by]], st.color, ho);
        fillPoly([tri[0], [bx, by], tri[2]], hd.shade || st.color, ho);
      } else if (hd.shape === 'open') strokePath([tri[1], tri[0], tri[2]], Object.assign({}, st, { alpha: ho, dash: [] }));
      else {
        fillPoly(tri, hd.fill || st.color, ho);
        if (hd.stroke) { const ring = tri.concat([tri[0]]); strokePath(ring, { color: hd.stroke.color, width: hd.stroke.width || 1, alpha: ho, minWidth: 0, cap: 'butt' }); }
      }
    }
    function convexHull(P) {
      P = P.slice().sort((a, b) => a[0] - b[0] || a[1] - b[1]);
      const cr = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]), lo = [], up = [];
      for (const p of P) { while (lo.length >= 2 && cr(lo[lo.length - 2], lo[lo.length - 1], p) <= 0) lo.pop(); lo.push(p); }
      for (const p of P.slice().reverse()) { while (up.length >= 2 && cr(up[up.length - 2], up[up.length - 1], p) <= 0) up.pop(); up.push(p); }
      return lo.slice(0, -1).concat(up.slice(0, -1));
    }
    const pivotScale = (pts, piv, s) => s === 1 ? pts : pts.map(z => [piv[0] + (z[0] - piv[0]) * s, piv[1] + (z[1] - piv[1]) * s, z[2]]);

    // one prim -> list of draw items {depth, fn}
    // T5: non-even atlas view pick. atlas {frames[], atlasAz[], atlasEl[], pick:"nearest", hysteresisDeg};
    // view from tracks viewAz/viewEl (prim tracks or top-level) else from the scene camera (eye seen from the point,
    // relative to az0 * azDir). Distance sqrt((daz*cos el)^2 + del^2), daz wrapped to +-180. Hysteresis is a pure
    // function of frame time: replay the choice on a fixed 1/fps grid from (t - window) forward, starting from plain
    // nearest, so a frame never depends on what was drawn before it (identity renders stay pixel-identical).
    const atlasView = (q, P, t, G) => {
      const p = q.p, ta = q.tr.viewAz || (p.viewAz !== undefined ? (q._vaz = q._vaz || scene.track(p.viewAz)) : undefined);
      const te = q.tr.viewEl || (p.viewEl !== undefined ? (q._vel = q._vel || scene.track(p.viewEl)) : undefined);
      let az, el;
      if (ta === undefined || te === undefined) {
        const C = space.camera(G, scene.spec.size), e = V3.sub(C.eye, P);
        az = (Math.atan2(e[1], e[0]) * 180 / Math.PI - (p.az0 || 0)) * (p.azDir || 1);
        el = Math.atan2(e[2], Math.hypot(e[0], e[1])) * 180 / Math.PI;
      }
      if (ta !== undefined) az = sample(ta, t, az || 0);
      if (te !== undefined) el = sample(te, t, el || 0);
      return [az, el];
    };
    const atlasDist = (A, i, az, el) => {
      const da = ((((A.atlasAz[i] - az) % 360) + 540) % 360) - 180, de = A.atlasEl[i] - el;
      return Math.hypot(da * Math.cos(el * Math.PI / 180), de);
    };
    const atlasNearest = (A, az, el) => { let b = 0, bd = Infinity; for (let i = 0; i < A.atlasAz.length; i++) { const d = atlasDist(A, i, az, el); if (d < bd) { bd = d; b = i; } } return b; };
    function atlasPick(q, A, P, t, G) {
      const N = Math.min(A.atlasAz.length, A.atlasEl.length, (q.p._imgs || []).length), h = A.hysteresisDeg || 0;
      if (!N) return 0;
      const [az, el] = atlasView(q, P, t, G);
      if (!(h > 0)) return Math.min(atlasNearest(A, az, el), N - 1);
      const dt = 1 / (scene.spec.fps || 30), W = A.hysteresisWindow === undefined ? 2 : A.hysteresisWindow;
      const steps = Math.round(W / dt);
      let cur = -1;
      for (let k = steps; k >= 0; k--) {  // grid anchored to t's frame index so neighbouring frames agree
        const tk = Math.round(t / dt) * dt - k * dt, off = tk - t, [a, e] = k ? atlasView(q, P, t + off, G + off) : [az, el];
        const b = atlasNearest(A, a, e);
        if (cur < 0 || atlasDist(A, b, a, e) < atlasDist(A, cur, a, e) - h) cur = b;
      }
      return Math.min(cur, N - 1);
    }
    function items(q, C, t, G) {
      const p = q.p, out = [];
      const alpha = clamp01(val(q, 'opacity', t, G, p.opacity === undefined ? 1 : p.opacity));
      if (alpha <= 0) return out;
      const color = sampleColor(q.tr.color, t, p.color || '#808080');
      const s = val(q, 'scale', t, G, 1);
      let dash = p.dash || null;
      if (dash && q.tr.solid !== undefined) {  // R34: gaps close in place, pattern period constant
        const so = clamp01(val(q, 'solid', t, G, 0)); dash = so >= 1 ? null : [dash[0] + dash[1] * so, dash[1] * (1 - so)];
      }
      const vst = visualAt(t);
      if (vst && visLayer && p.kind === 'dots' && (p.names || []).includes(visLayer.origin)
          && (vst.hub <= 0 || !vst.oif)) return out;  // no hub / origin out of frame: draw no origin dot
      const st = { color, width: val(q, 'width', t, G, p.width === undefined ? 1.5 : p.width), alpha, dash, edge: p.edge, cap: p.cap, minWidth: p.minWidth,
        glow: p.glow && typeof p.glow === 'object' && (!vst || vst.hub > 0) ? p.glow : undefined,
        strokes: p.strokes && dash !== p.dash ? p.strokes.map(x => Object.assign({}, x, x.dash ? { dash } : {})) : p.strokes };
      // widthMode "depth": thick 3D lines, widths scale by refDepth/depth at the prim's mean depth (clamped to [kMin, kMax])
      const kOf = P3 => { if (p.widthMode !== 'depth' || C.affine) return 1; const d = P3.reduce((a, P) => a + V3.dot(V3.sub(P, C.eye), C.view), 0) / P3.length;
        return d <= C.near ? 1 : Math.max(p.kMin === undefined ? 0.25 : p.kMin, Math.min(p.kMax === undefined ? 4 : p.kMax, (p.refDepth || d) / d)); };
      const depthOf = P3 => C.affine ? 0 : P3.reduce((a, P) => a + V3.dot(V3.sub(P, C.eye), C.view), 0) / P3.length;
      const push = (P3, fn) => { const k = kOf(P3); out.push({ depth: depthOf(P3), fn: () => { st.k = k; fn(); } }); };
      const pivot = p.pivot || (p.kind === 'arrow' ? 'tip' : 'none');
      if (p.kind === 'line' || p.kind === 'arrow') {
        const [A, Bd] = lineEnds(q, G, t);
        if (V3.len(V3.sub(Bd, A)) < 1e-9) return out;
        push([A, Bd], () => {
          for (let seg of proj3(C, [A, Bd])) {
            if (pivot === 'center' && s !== 1) { const m = [(seg[0][0] + seg[seg.length - 1][0]) / 2, (seg[0][1] + seg[seg.length - 1][1]) / 2]; seg = pivotScale(seg, m, s); }
            if (pivot === 'origin' && s !== 1) seg = pivotScale(seg, seg[0], s);
            const shaft = seg;
            if (p.kind === 'arrow' && p.head && p.head.shape !== 'cone3d' && !p.head.overlay) {  // stop the shaft under the head
              const a = shaft[shaft.length - 1], b = shaft[0], l = Math.hypot(a[0] - b[0], a[1] - b[1]), hl = (p.head.length || 14) * (pivot === 'tip' ? s : 1) * 0.6;
              if (l > hl) shaft[shaft.length - 1] = [a[0] + (b[0] - a[0]) * hl / l, a[1] + (b[1] - a[1]) * hl / l, a[2]];
            }
            if (p.kind === 'arrow' && vst && vst.fade && vst.fade[1] < 1) {
              // shaft fade: solid from the tip for fade[0] of tip->origin, gone by fade[1]
              const tip = shaft[shaft.length - 1], org = shaft[0];
              strokePath(shaft, Object.assign({}, st, { shaftFade: { from: tip, to: org, solid: vst.fade[0], end: vst.fade[1] } }));
            } else strokePath(shaft, st);
          }
          if (p.kind === 'arrow') head(C, q, Bd, A, st, t, G, pivot === 'tip' ? s : 1);
        });
      } else if (p.kind === 'polyline') {
        const P3 = trim3(p.points.map(r => space.point(r, G)), clamp01(val(q, 'draw', t, G, 1)));
        if (P3.length > 1) push(P3, () => { for (const seg of proj3(C, P3)) strokePath(seg, st); });
      } else if (p.kind === 'fan') {  // T3: translucent triangle fan from a tip toward 3D points (glow-ready)
        // {tip, points:[...], fill?, fillOpacity? (0.18), glow? (blur px), edges? "rays"|"outer"|"all"|"none" ("all"), closed?}
        // track "draw" grows every ray from the tip (0..1); stroke style = the common prim fields (color, width, edge, strokes)
        const d = clamp01(val(q, 'draw', t, G, 1)), T = space.point(p.tip, G);
        const P3 = p.points.map(r => { const P = space.point(r, G); return V3.add(T, V3.mul(V3.sub(P, T), d)); });
        if (d > 0 && P3.length > 1) push([T].concat(P3), () => {
          const T2 = space.project(C, T), P2 = P3.map(P => space.project(C, P));
          if (T2[2] <= C.near || P2.some(z => z[2] <= C.near)) return;
          const fc = p.fill || color, fa = (p.fillOpacity === undefined ? 0.18 : p.fillOpacity) * alpha;
          const n2 = P2.length - (p.closed ? 0 : 1);
          for (let i = 0; i < n2; i++) { const tri = [T2, P2[i], P2[(i + 1) % P2.length]];
            if (p.glow) fillPoly(tri, fc, fa * 0.6, p.glow); fillPoly(tri, fc, fa); }
          const ed = p.edges || 'all';
          if (ed === 'all' || ed === 'rays') for (const z of P2) strokePath([T2, z], st);
          if (ed === 'all' || ed === 'outer') strokePath(p.closed ? P2.concat([P2[0]]) : P2, st);
        });
      } else if (p.kind === 'rightAngle') {
        const at = space.point(p.at, G), [u, v] = p.axes.map(V3.norm), z = p.size || 0.15;
        const P3 = trim3([V3.add(at, V3.mul(u, z)), V3.add(at, V3.add(V3.mul(u, z), V3.mul(v, z))), V3.add(at, V3.mul(v, z))], clamp01(val(q, 'draw', t, G, 1)));
        if (P3.length > 1) push(P3, () => { for (const seg of proj3(C, P3)) strokePath(seg, Object.assign({}, st, { cap: 'butt' })); });
      } else if (p.kind === 'frame') {  // R39: a local 3-axis frame at a point, only 3 of many axes drawn
        const at = space.point(p.at, G), L = (p.length || 1) * clamp01(val(q, 'draw', t, G, 1));
        const axes = p.axes || [[1, 0, 0], [0, 1, 0], [0, 0, 1]], cols = p.colors || [];
        axes.forEach((ax, i) => { const P3 = [at, V3.add(at, V3.mul(V3.norm(ax), L))];
          push(P3, () => { for (const seg of proj3(C, P3)) strokePath(seg, Object.assign({}, st, { color: cols[i] || color })); }); });
      } else if (p.kind === 'grid') {  // R8: each family fades out where its projected spacing < minSpacingPx
        const o = p.plane.origin || [0, 0, 0], U = p.plane.u, Vv = p.plane.v, [[u0, v0], [u1, v1]] = p.extent, stp = p.step, k = p.subdiv || 16;
        const minS = p.minSpacingPx === undefined ? 6 : p.minSpacingPx, band = p.fadeBandPx === undefined ? 6 : p.fadeBandPx;
        const at = (a, b) => V3.add(o, V3.add(V3.mul(U, a), V3.mul(Vv, b)));
        const fam = (along, isU) => {
          const n0 = Math.ceil((isU ? v0 : u0) / stp - 1e-9), n1 = Math.floor((isU ? v1 : u1) / stp + 1e-9);
          for (let i = n0; i <= n1; i++) {
            const c = i * stp, [a0, a1] = isU ? [u0, u1] : [v0, v1];
            for (let j = 0; j < k; j++) {
              const sA = a0 + (a1 - a0) * j / k, sB = a0 + (a1 - a0) * (j + 1) / k, mid = (sA + sB) / 2;
              const A = isU ? at(sA, c) : at(c, sA), B = isU ? at(sB, c) : at(c, sB);
              push([A, B], () => {
                const seg = nearClip(C, A, B); if (!seg) return;
                const m = isU ? at(mid, c) : at(c, mid), m2 = isU ? at(mid, c + stp) : at(c + stp, mid);
                const pm = space.project(C, m), pn = space.project(C, m2);
                if (pm[2] <= C.near || pn[2] <= C.near) return;
                const sp = Math.hypot(pm[0] - pn[0], pm[1] - pn[1]), x = clamp01((sp - minS) / band), a = x * x * (3 - 2 * x);
                if (a <= 0) return;
                strokePath([space.project(C, seg[0]), space.project(C, seg[1])], Object.assign({}, st, { alpha: st.alpha * a, cap: 'butt' }));
              });
            }
          }
        };
        fam(U, true); fam(Vv, false);
      } else if (p.kind === 'polylineSet') {  // R14/R22: JSON asset {format:"muse-polylines/1", sets, fills}
        const A = q.asset; if (!A) throw Error('polylineSet: asset not loaded ' + p.asset);
        const xf = P => p.at ? V3.add(space.point(p.at, G), V3.mul(P, p.size || 1)) : P;
        const fills = (A.fills || {})[p.set] || {};
        for (const [fname, fo] of Object.entries(p.fills || {})) {
          const poly = fills[fname]; if (!poly) throw Error('polylineSet: no fill ' + fname);
          const ftr = fo._tr || (fo._tr = scene.track((fo.tracks || {}).opacity));
          const fa = clamp01(fo.tracks && fo.tracks.opacity !== undefined ? sample(ftr, t, 1) : (fo.opacity === undefined ? 1 : fo.opacity)) * alpha;
          const P3 = poly.map(xf);
          push(P3, () => { const P2 = P3.map(P => space.project(C, P)); if (P2.some(z => z[2] <= C.near)) return;
            if (fo.glow) fillPoly(P2, fo.color, fa * 0.6, fo.glow); fillPoly(P2, fo.color, fa); });
        }
        for (const line of A.sets[p.set] || []) { const P3 = line.map(xf); push(P3, () => { for (const seg of proj3(C, P3)) strokePath(seg, st); }); }
      } else if (p.kind === 'sphereDots') {  // R36 (+R38 lift, R49 reduce): unit directions on a ball
        const ctr = space.point(p.center || [0, 0, 0], G), R = p.radius || 1, lift = clamp01(val(q, 'lift', t, G, 0));
        if (!q.dirs) {
          q.dirs = [];
          for (const fm of p.families || [{ count: p.count || 200, seed: p.seed || 1 }]) {
            const r = rng(fm.seed || p.seed || 1), list = fm.dirs || Array.from({ length: fm.count || 100 }, () => {  // uniform on the sphere
              const z = 2 * r() - 1, a = 2 * Math.PI * r(), s2 = Math.sqrt(1 - z * z); return [s2 * Math.cos(a), s2 * Math.sin(a), z]; });
            for (const d of list) q.dirs.push({ d: V3.norm(d), color: fm.color, around: fm.around });
          }
          // families may cluster around a direction: pull each dir toward "around" by its "spread"
          for (const e of q.dirs) if (e.around) e.d = V3.norm(V3.add(V3.norm(e.around), V3.mul(e.d, (p.spread === undefined ? 0.45 : p.spread))));
        }
        // R49 reduce: the "reduce" track is the visible count. Dots leave in a seeded shuffled order (reduceSeed, default
        // seed) so the ball thins evenly, never by family/sector. Dot of rank r fades over a count window of length
        // L = max(1, reduceFade * r) (reduceFade default 0.5), window [min(r, N-L), min(N, r+L)]: no pops, all dots full
        // at count N, and the last dots are mostly full at small counts. Without a reduce track every dot is at full alpha.
        const N = q.dirs.length, red = p.tracks && p.tracks.reduce !== undefined;
        if (red && !q.order) { const r = rng(p.reduceSeed || p.seed || 1), o = q.dirs.map((_, i) => i);
          for (let i = N - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); const tmp = o[i]; o[i] = o[j]; o[j] = tmp; }
          q.order = new Array(N); o.forEach((di, rk) => { q.order[di] = rk; }); }
        const keepF = red ? Math.max(0, Math.min(N, val(q, 'reduce', t, G, N))) : N, ff = p.reduceFade === undefined ? 0.5 : p.reduceFade;
        const dot = p.dotPx || 2.2;
        q.dirs.forEach((e, di) => {
          let vis = 1;
          if (red) { const rr = q.order[di], L = Math.max(1, ff * rr), lo = Math.min(rr, N - L), hi = Math.min(N, rr + L); vis = clamp01((keepF - lo) / ((hi - lo) || 1)); }
          if (vis <= 0) return;
          const P = V3.add(ctr, V3.mul(e.d, R)), a2 = alpha * vis;
          push([P], () => {
            const s2 = space.project(C, P); if (s2[2] <= C.near) return;
            const c2 = e.color || color;
            if (lift > 0) { const seg = proj3(C, [ctr, V3.lerp(P, ctr, 1 - lift)])[0]; if (seg) strokePath(seg, Object.assign({}, st, { color: c2, alpha: a2 * 0.8 })); }
            ctx.save(); ctx.globalAlpha = a2; ctx.fillStyle = c2; ctx.beginPath(); ctx.arc(s2[0], s2[1], dot * s, 0, 2 * Math.PI); ctx.fill(); ctx.restore();
          });
        });
      } else if (p.kind === 'tree') {  // R41 seeded branching tree (+R42 highlight path)
        if (!q.segs) { q.segs = growTree(p, space, G); q.depthMax = q.segs.depthMax; }
        const dim = clamp01(val(q, 'dim', t, G, 0)), grow = clamp01(val(q, 'draw', t, G, 1)), hi = new Set((p.highlight || []).map(String));
        const hcol = p.highlightColor || '#202020';
        for (const sg of q.segs) {
          const u = clamp01((grow * (q.depthMax + 1)) - sg.level); if (u <= 0) continue;
          const B = V3.lerp(sg.a, sg.b, u), lit = hi.has(sg.path);
          push([sg.a, B], () => { for (const seg of proj3(C, [sg.a, B])) strokePath(seg, Object.assign({}, st,
            { color: lit ? hcol : color, width: st.width * sg.w, alpha: alpha * (lit ? 1 : 1 - dim * 0.85) })); });
        }
      } else if (p.kind === 'dots') {
        const r0 = p.dotPx || 3;
        for (const nm of p.names) { const P = space.point(nm, G);
          push([P], () => { const z = space.project(C, P); if (z[2] <= C.near) return; const rr = r0 * s * (st.k || 1);
            if (p.glow && typeof p.glow === 'object') { const g = p.glow; ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = alpha * (g.alpha === undefined ? 0.6 : g.alpha);
              ctx.filter = 'blur(' + ((g.blur === undefined ? 6 : g.blur) * (st.k || 1)) + 'px)'; ctx.fillStyle = g.color || p.fill || color; ctx.beginPath();
              ctx.arc(z[0], z[1], rr * (g.scale === undefined ? 2.5 : g.scale), 0, 2 * Math.PI); ctx.fill(); ctx.restore(); }  // TOOL-GLOW dot halo; off when absent
            ctx.save(); ctx.globalAlpha = alpha; ctx.fillStyle = p.fill || color; ctx.beginPath(); ctx.arc(z[0], z[1], rr, 0, 2 * Math.PI); ctx.fill();
            if (p.ring) { ctx.lineWidth = p.ring.width || 1; ctx.strokeStyle = p.ring.color; ctx.stroke(); } ctx.restore(); }); }
      } else if (p.kind === 'curve' || p.kind === 'bundle') {  // R43-family roads (see curveSamples / bundleRoads)
        const roads = p.kind === 'curve' ? [{ P3: curveSamples(p, space, G, C), road: p }] : bundleRoads(p, space, G, C);
        const d = clamp01(val(q, 'draw', t, G, 1));
        for (const rd of roads) {
          if (rd.road.style) { if (!styles[rd.road.style]) throw Error('unknown style ' + rd.road.style); rd.road = Object.assign({}, styles[rd.road.style], rd.road); }
          const P3 = trim3(rd.P3, d); if (P3.length < 2) continue;
          const rst = Object.assign({}, st, rd.road.color ? { color: rd.road.color } : {}, rd.road.strokes ? { strokes: rd.road.strokes } : {});
          // depth-sort road pieces individually so a road running to infinity sorts correctly against nearer prims
          const step = Math.max(1, Math.floor(P3.length / 24));
          for (let i = 0; i + 1 < P3.length; i += step) { const piece = P3.slice(i, Math.min(P3.length, i + step + 1));
            push(piece, () => { const kk = st.k; for (const seg of proj3(C, piece)) strokePath(seg, Object.assign({}, rst, { k: kk, cap: rst.cap || 'round' })); }); }
          if (rd.road.head && d > 0) { const tip = P3[P3.length - 1], back = P3[Math.max(0, P3.length - 3)];
            push([tip], () => head(C, Object.assign({}, q, { p: rd.road }), tip, back, rst, t, G, 1)); }
        }
      } else if (p.kind === 'plane') {  // T6/T8: textured 3D quad {asset, corners:[TL,TR,BR,BL] (point refs), opacity, subdiv (default 12), layer:"ground" (T10: draw under all depth-sorted prims), tracks.blur (px, optional)}
        // subdivided N x N; each cell = two affine-mapped image triangles. T8: cells are drawn at alpha 1 into an offscreen
        // canvas sized to the plane's device bounding box (cell clips overlap ~0.6px there, hiding AA seams), the result is
        // trimmed to the exact plane outline, then composited ONCE with the prim opacity (no double-blending in overlaps).
        const im = q.img, N = Math.max(1, Math.round(p.subdiv || 12)), iw = im.naturalWidth || im.width, ih = im.naturalHeight || im.height;
        const K = p.corners.map(r => space.point(r, G));
        const W3 = (u, v) => V3.add(V3.lerp(K[0], K[1], u), V3.mul(V3.sub(V3.lerp(K[3], K[2], u), V3.lerp(K[0], K[1], u)), v));
        const front = P => C.affine || V3.dot(V3.sub(P, C.eye), C.view) > C.near;
        const cells = [], all3 = [];
        for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
          const uv = [[i / N, j / N], [(i + 1) / N, j / N], [(i + 1) / N, (j + 1) / N], [i / N, (j + 1) / N]];
          const P3 = uv.map(([u, v]) => W3(u, v));
          if (!P3.every(front)) continue;  // cell behind near plane
          cells.push({ uv, P3 }); for (const P of P3) all3.push(P);
        }
        if (cells.length) push(all3, () => {
          const M = ctx.getTransform(), dev = S => [M.a * S[0] + M.c * S[1] + M.e, M.b * S[0] + M.d * S[1] + M.f];
          for (const c of cells) c.S = c.P3.map(P => space.project(C, P));
          let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
          for (const c of cells) for (const S of c.S) { const d = dev(S); x0 = Math.min(x0, d[0]); y0 = Math.min(y0, d[1]); x1 = Math.max(x1, d[0]); y1 = Math.max(y1, d[1]); }
          x0 = Math.max(Math.floor(x0) - 2, -4096); y0 = Math.max(Math.floor(y0) - 2, -4096);
          x1 = Math.min(Math.ceil(x1) + 2, ctx.canvas.width + 4096); y1 = Math.min(Math.ceil(y1) + 2, ctx.canvas.height + 4096);
          // only the part on the target canvas matters
          x0 = Math.max(x0, 0); y0 = Math.max(y0, 0); x1 = Math.min(x1, ctx.canvas.width); y1 = Math.min(y1, ctx.canvas.height);
          const w = x1 - x0, h = y1 - y0; if (w <= 0 || h <= 0) return;
          const oc = q.planeCv || (q.planeCv = document.createElement('canvas')); oc.width = w; oc.height = h;  // resize also clears
          const o = oc.getContext('2d'); o.imageSmoothingEnabled = ctx.imageSmoothingEnabled;
          const base = [M.a, M.b, M.c, M.d, M.e - x0, M.f - y0];
          const tri = (s0, s1, s2, t0, t1, t2) => {  // screen pts s*, image pts t*
            const d = (t1[0] - t0[0]) * (t2[1] - t0[1]) - (t2[0] - t0[0]) * (t1[1] - t0[1]); if (Math.abs(d) < 1e-9) return;
            const ex = [s1[0] - s0[0], s2[0] - s0[0]], ey = [s1[1] - s0[1], s2[1] - s0[1]];
            const ux = [t1[0] - t0[0], t2[0] - t0[0]], uy = [t1[1] - t0[1], t2[1] - t0[1]];
            const a = (ex[0] * uy[1] - ex[1] * uy[0]) / d, c = (ex[1] * ux[0] - ex[0] * ux[1]) / d;
            const b = (ey[0] * uy[1] - ey[1] * uy[0]) / d, dd = (ey[1] * ux[0] - ey[0] * ux[1]) / d;
            const cx = (s0[0] + s1[0] + s2[0]) / 3, cy = (s0[1] + s1[1] + s2[1]) / 3;  // expand clip ~0.6px (safe: alpha 1, trimmed below)
            const g = P => { const dx = P[0] - cx, dy = P[1] - cy, l = Math.hypot(dx, dy) || 1; return [P[0] + dx / l * 0.6, P[1] + dy / l * 0.6]; };
            const A = g(s0), B = g(s1), Cc = g(s2);
            o.save(); o.setTransform(...base); o.beginPath(); o.moveTo(A[0], A[1]); o.lineTo(B[0], B[1]); o.lineTo(Cc[0], Cc[1]); o.closePath(); o.clip();
            o.transform(a, b, c, dd, s0[0] - a * t0[0] - c * t0[1], s0[1] - b * t0[0] - dd * t0[1]);
            o.drawImage(im, 0, 0); o.restore();
          };
          for (const c of cells) {
            const T = c.uv.map(([u, v]) => [u * iw, v * ih]);
            tri(c.S[0], c.S[1], c.S[2], T[0], T[1], T[2]); tri(c.S[0], c.S[2], c.S[3], T[0], T[2], T[3]);
          }
          // fill any residual sub-pixel AA gaps inside the plane: self-composite (same pixels, alpha a -> 1-(1-a)^4)
          o.save(); o.setTransform(1, 0, 0, 1, 0, 0); o.drawImage(oc, 0, 0); o.drawImage(oc, 0, 0); o.restore();
          // trim the expansion back to the exact outline of the visible cells (union of their quads)
          o.save(); o.setTransform(...base); o.globalCompositeOperation = 'destination-in'; o.beginPath();
          for (const c of cells) { o.moveTo(c.S[0][0], c.S[0][1]); for (let k = 1; k < 4; k++) o.lineTo(c.S[k][0], c.S[k][1]); o.closePath(); }
          o.fillStyle = '#000'; o.fill('nonzero'); o.restore();
          ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = alpha;
          const bl = q.tr.blur ? Math.max(0, val(q, 'blur', t, G, 0)) : 0; if (bl > 0.01) ctx.filter = 'blur(' + (bl * Math.hypot(M.a, M.b)).toFixed(3) + 'px)';  // generic: optional plane tracks.blur (px at 1x)
          ctx.drawImage(oc, x0, y0); ctx.restore();
        });
      } else if (p.kind === 'leader') {  // R27: from a 3D point to an anchored node's attach point (screen)
        const P = space.point(p.from, G);
        push([P], () => {
          const a = space.project(C, P), box = scene.anchorBox(p.to.node, G); if (!box || a[2] <= C.near) return;
          const [fx, fy] = p.to.attach || [0.5, 0.5], tx = box[0] + box[2] * fx, ty = box[1] + box[3] * fy;
          strokePath([a, [tx, ty]], st);
        });
      } else if (p.kind === 'sprite') {  // T2: image billboard at a 3D point, scaled by depth; atlas picks a view by camera azimuth
        // {at (point name | [x,y,z]), asset | atlas [ids...], size (world width at the point, default 1),
        //  anchor [ax, ay] (0..1 of image, default [0.5, 1] bottom centre), az0 (deg, azimuth of atlas[0]), azDir (+1 | -1)}
        // atlas may also be {frames, atlasAz, atlasEl, pick:'nearest', hysteresisDeg} (T5, non-even views; see atlasPick)
        // tracks: opacity, scale. Atlas view i covers azimuth az0 + i*360/N (nearest), azimuth = eye seen from the point.
        const P = Array.isArray(p.at) ? p.at : space.point(p.at, G), imgs = p._imgs || [];
        push([P], () => {
          const z = space.project(C, P); if (z[2] <= C.near || !imgs.length) return;
          let im = imgs[0];
          const A = p.atlas && !Array.isArray(p.atlas) ? p.atlas : null;
          if (A && A.atlasAz && A.atlasEl && imgs.length > 1) im = imgs[atlasPick(q, A, P, t, G)];
          else if (imgs.length > 1 && !C.affine) {
            const e = V3.sub(C.eye, P), az = Math.atan2(e[1], e[0]) * 180 / Math.PI;
            const rel = ((((az - (p.az0 || 0)) * (p.azDir || 1)) % 360) + 360) % 360;
            im = imgs[Math.round(rel / (360 / imgs.length)) % imgs.length];
          }
          const R = C.right || [1, 0, 0], z2 = space.project(C, V3.add(P, V3.mul(R, p.size || 1)));
          const wpx = (Math.abs(z2[0] - z[0]) || im.naturalWidth) * s, hpx = wpx * im.naturalHeight / im.naturalWidth;
          const [ax, ay] = p.anchor || [0.5, 1];
          ctx.save(); ctx.globalAlpha = alpha; ctx.drawImage(im, z[0] - ax * wpx, z[1] - ay * hpx, wpx, hpx); ctx.restore();
        });
      } else throw Error('space3d ' + n.id + ': unknown prim kind ' + p.kind);
      return out;
    }

    // Beat visual camera/layer values (generic): a space3d node in a beat may carry the beat's
    // visual.camera {pivot:[x,y,z], keys:[{at, off_axis_deg, eye_scale, hub_glow, origin_in_frame,
    // shaft_fade:[solid,fadeEnd]}]} and visual.layers; the layer whose id starts "arrow-set" may
    // carry {origin:<point name>, shaft_fade:[solid,fadeEnd], hub_glow}. `at` is beat-local seconds
    // or {word:<word id>, off:<s>} resolved from the beat word table. Geometry: off_axis_deg orbits
    // the eye about the camera up axis through pivot (positive = origin side goes left), eye_scale
    // dollies eye<->pivot, shaft_fade keeps arrow shafts solid for that fraction tip->origin then
    // fades them to nothing by fadeEnd (no meeting point drawn), hub_glow 0 / origin_in_frame false
    // suppress the origin dot prim (kind "dots" naming the layer origin) and any prim glow.
    const vis = n._visual || null;
    const visLayer = vis && (vis.layers || []).find(l => String(l.id || l.layer || '').startsWith('arrow-set'));
    const visKeys = (vis && vis.camera && vis.camera.keys || []).map(k => ({
      at: typeof k.at === 'number' ? k.at : ((vis.words || {})[k.at && k.at.word] || 0) + ((k.at && k.at.off) || 0),
      off: k.off_axis_deg, eye: k.eye_scale, hub: k.hub_glow, oif: k.origin_in_frame, fade: k.shaft_fade,
    })).sort((a, b) => a.at - b.at);
    function visualAt(t) {
      if (!vis) return null;
      const out = { off: 0, eye: 1, hub: visLayer && visLayer.hub_glow !== undefined ? visLayer.hub_glow : 1,
        oif: true, fade: visLayer && visLayer.shaft_fade };
      if (!visKeys.length) return out;
      let a = visKeys[0], b = visKeys[visKeys.length - 1];
      if (t <= a.at) b = a; else if (t >= b.at) a = b;
      else for (let i = 1; i < visKeys.length; i++) if (t <= visKeys[i].at) { a = visKeys[i - 1]; b = visKeys[i]; break; }
      const u = a === b ? 0 : clamp01((t - a.at) / (b.at - a.at)), e = u * u * (3 - 2 * u);
      const mix = (x, y, dflt) => x === undefined && y === undefined ? dflt
        : (x === undefined ? y : y === undefined ? x : x + (y - x) * e);
      out.off = mix(a.off, b.off, 0); out.eye = mix(a.eye, b.eye, 1); out.hub = mix(a.hub, b.hub, out.hub);
      out.oif = (t < b.at ? a.oif : b.oif) !== false;
      const fa = a.fade || out.fade, fb = b.fade || out.fade;
      if (fa && fb) out.fade = [fa[0] + (fb[0] - fa[0]) * e, fa[1] + (fb[1] - fa[1]) * e];
      return out;
    }
    function applyVisual(C, t) {
      const v = visualAt(t); if (!v || C.affine) return C;
      const pivot = (vis.camera && vis.camera.pivot) || [0, 0, 0];
      let eye = V3.add(pivot, V3.mul(V3.sub(C.eye, pivot), v.eye));
      const ang = -v.off * D2R;
      if (!ang) return Object.assign({}, C, { eye });
      const axis = V3.norm(C.up), c = Math.cos(ang), sn = Math.sin(ang);
      const rot = x => V3.add(V3.add(V3.mul(x, c), V3.mul(V3.cross(axis, x), sn)), V3.mul(axis, V3.dot(axis, x) * (1 - c)));
      return Object.assign({}, C, { eye: V3.add(pivot, rot(V3.sub(eye, pivot))),
        right: rot(C.right), up: rot(C.up), view: rot(C.view) });
    }
    // camera_turn (generic, video-agnostic): node.camera_turn.turn {keys:[{t,k}], yaw_to, tilt_deg, ease, pivot}
    // rotates the space camera about a fixed pivot so the bundle swings about that point (the pivot projects to
    // the same screen point at every k). k=1 is the space camera as authored; k=0 is tilted tilt_deg away from
    // it about the yaw_to axis ("world.right"=[1,0,0], "world.forward"=[0,1,0], "world.up"=[0,0,1], z-up spaces;
    // or axis:[x,y,z]). pivot: [x,y,z], a space point name, or "junction" = the space point "junction" if it
    // exists, else the world origin (the common arrow origin). Keys are read on the node clock t; ease
    // "smoothstep" = the player's smooth ease. Never put this in node.camera (a named-camera string).
    const turn = n.camera_turn && n.camera_turn.turn;
    function turnK(t) {
      const keys = turn.keys || [];
      if (!keys.length) return 1;
      if (t <= keys[0].t) return keys[0].k;
      for (let i = 1; i < keys.length; i++) {
        if (t <= keys[i].t) {
          const u = clamp01((t - keys[i - 1].t) / (keys[i].t - keys[i - 1].t));
          const e = easeFn(turn.ease === 'smoothstep' ? 'smooth' : turn.ease)(u);
          return keys[i - 1].k + (keys[i].k - keys[i - 1].k) * e;
        }
      }
      return keys[keys.length - 1].k;
    }
    function applyTurn(C, t, G) {
      if (!turn || C.affine) return C;
      const k = clamp01(turnK(t)), ang = (turn.tilt_deg || 0) * (1 - k) * D2R;
      if (!ang) return C;
      const AXES = { 'world.right': [1, 0, 0], 'world.forward': [0, 1, 0], 'world.up': [0, 0, 1] };
      const axis = V3.norm(turn.axis || AXES[turn.yaw_to] || [1, 0, 0]);
      let pivot = turn.pivot;
      if (pivot === 'junction') pivot = space.pts.junction !== undefined ? space.point('junction', G) : [0, 0, 0];
      else if (typeof pivot === 'string') pivot = space.point(pivot, G);
      else if (!Array.isArray(pivot)) pivot = [0, 0, 0];
      // rotate the camera by -ang about (pivot, axis): equivalent to rotating the bundle by +ang about the
      // fixed pivot, so the pivot's screen position never moves. Rodrigues' formula.
      const rot = v => {
        const c = Math.cos(ang), s = Math.sin(ang);
        return V3.add(V3.add(V3.mul(v, c), V3.mul(V3.cross(axis, v), -s)), V3.mul(axis, V3.dot(axis, v) * (1 - c)));
      };
      return Object.assign({}, C, {
        eye: V3.add(pivot, rot(V3.sub(C.eye, pivot))),
        right: rot(C.right), up: rot(C.up), view: rot(C.view),
      });
    }
    function drawAt(G, t) {
      const C = applyVisual(applyTurn(space.camera(G, scene.spec.size), t, G), t); let all = [];
      // T10: prims with layer:"ground" (e.g. a table/floor plane) draw first, in declaration order, under every depth-sorted prim
      for (const q of prims) { const gr = q.p.layer === 'ground' ? 1 : 0; all = all.concat(items(q, C, t, G).map((it, j) => Object.assign(it, { o: q.k * 1e6 + j, gr }))); }
      if (n.depthSort !== false && !C.affine) all.sort((a, b) => (b.gr - a.gr) || (a.gr ? a.o - b.o : 0) || (b.depth - a.depth) || (a.o - b.o));   // painter's order, stable
      else if (all.some(it => it.gr)) all.sort((a, b) => (b.gr - a.gr) || (a.o - b.o));
      for (const it of all) it.fn();
    }
    const mb = n.motionBlur, tmp = mb ? document.createElement('canvas') : null;
    return t => {
      const G = scene.now; geomOut.length = 0;
      ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.clearRect(0, 0, cv.width, cv.height); ctx.setTransform(dpr, 0, 0, dpr, -bx * dpr, -by * dpr);
      if (!mb || !(mb.samples > 1)) drawAt(G, t);
      else {  // R13: deterministic shutter-angle supersampling, running-average weights 1/(k+1) = exact mean
        const S = mb.samples, ex = (mb.shutter === undefined ? 180 : mb.shutter) / 360 / (scene.spec.fps || 30);
        tmp.width = cv.width; tmp.height = cv.height; const sub = tmp.getContext('2d');
        mainCtx.setTransform(1, 0, 0, 1, 0, 0); mainCtx.clearRect(0, 0, cv.width, cv.height);
        for (let k = 0; k < S; k++) {
          const dt = (k / (S - 1) - 0.5) * ex;
          sub.setTransform(1, 0, 0, 1, 0, 0); sub.clearRect(0, 0, tmp.width, tmp.height); sub.setTransform(dpr, 0, 0, dpr, -bx * dpr, -by * dpr);
          ctx = sub; drawAt(G + dt, t + dt); ctx = mainCtx;
          mainCtx.globalAlpha = 1 / (k + 1); mainCtx.drawImage(tmp, 0, 0); mainCtx.globalAlpha = 1;
        }
        mainCtx.setTransform(dpr, 0, 0, dpr, -bx * dpr, -by * dpr);
      }
      scene.geom[n.id || ('space3d#' + scene.geomCount)] = { space: n.space, box: [bx, by, w, h], strokes: geomOut.slice(),
        ...(turn ? { cameraTurnK: +clamp01(turnK(t)).toFixed(6) } : {}),
        ...(vis ? { visual: (() => { const v = visualAt(t); return { offAxisDeg: +v.off.toFixed(3),
          eyeScale: +v.eye.toFixed(4), hubGlow: +v.hub.toFixed(4), originInFrame: v.oif,
          shaftFade: v.fade ? v.fade.map(x => +x.toFixed(4)) : null }; })() } : {}) };
    };
  }

  // The base edit stays immutable. Recompute only the word-triggered pulses on voice switches.
  function pulseStart(b, ref, signal, onset) {
    const base = b.timing?.src?.[0] ?? b.start;
    return Math.round((base + onset + (ref.offset_s ?? 0) - (signal.attack ?? 0.08)) * 1e6) / 1e6;
  }
  function voiceSignals(spec, mode) {
    const vm = spec.voice_modes, base = spec.signals || {};
    const byBeat = spec._voice_onsets?.[vm?.modes?.[mode] ? mode : vm?.default];
    if (!byBeat) return base;
    const out = {...base}, index = new Map(spec.beats.map(b => [b.id, b]));
    for (const [name, signal] of Object.entries(base)) {
      if (signal.type !== 'pulse' || !signal._at_anchor) continue;
      const refs = [].concat(signal._at_anchor);
      if (!refs.some(r => byBeat[r.beat]?.[r.word_id] !== undefined)) continue;
      const times = [].concat(signal.at).map((t, i) => {
        const ref = refs[i], onset = byBeat[ref.beat]?.[ref.word_id];
        return onset === undefined ? t : pulseStart(index.get(ref.beat), ref, signal, onset);
      });
      out[name] = {...signal, at:Array.isArray(signal.at) ? times : times[0]};
    }
    return out;
  }

  // Chromium can reuse raster tiles across a camera cut, a fade to opaque
  // or a stroke reveal. Reset just the affected box before the next paint.
  // An SVG stroke shares its parent's raster. No media is rebuilt or loaded.
  function invalidatePaint(el) {
    const display = el.style.display;
    el.style.display = 'none';
    void el.offsetWidth;
    el.style.display = display;
  }

  class Scene {
    constructor(spec, base, stage, voice) {
      this.spec = spec; this.base = base; this.stage = stage;
      this.cues = spec.cues || {}; this.shared = spec.tracks || {};
      this.images = new Map(); this.draws = []; this.warps = {}; this.post = []; this.byId = new Map();
      this.signals = {};
      this.spaces = {}; this.tips = new Map(); this.json3d = new Map(); this.geom = {}; this.anchorFns = new Map(); this.now = 0;
      this.setVoice(voice);
    }
    setVoice(mode) {
      for (const [k, sp] of Object.entries(voiceSignals(this.spec, mode))) {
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
    async loadJson3d(key, format) {
      if (this.json3d.has(key)) return this.json3d.get(key);
      const r = await fetch(this.url(key)); if (!r.ok) throw Error('3D data asset ' + key + ' ' + r.status);
      const js = await r.json(); if (format && js.format !== format) throw Error('3D data asset ' + key + ': format is not ' + format); this.json3d.set(key, js); return js;
    }
    async loadSpaceData(name) { const sp = (this.spec.spaces || {})[name]; if (!sp) throw Error('unknown space ' + name); for (const k of sp.data || []) await this.loadJson3d(k, 'muse-points/1'); }
    space(name) {  // top-level "spaces" (space3d layer, anchors, plane3d, clip3d)
      if (!this.spaces[name]) { const sp = (this.spec.spaces || {})[name]; if (!sp) throw Error('unknown space ' + name); this.spaces[name] = new Space3D(this, name, sp); }
      return this.spaces[name];
    }
    anchorBox(id, G) { const f = this.anchorFns.get(id); if (!f) throw Error('leader: node ' + id + ' has no anchor'); return f(G); }
    signal(name, out, G) {
      const sp = this.signals[name];
      if (!sp) throw Error('unknown signal ' + name);
      if (this.silent && sp._at_anchor) return 0;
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
      if (v.length && v.every(k => k && typeof k === 'object' && !Array.isArray(k) && 'at' in k && 'value' in k))
        return v.map(k => [this.time(k.at), k.value, k.hold ? 'hold' : k.ease]);   // dict-form keys {at, value, hold?}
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
      const moves = MOTION.some(k => tr[k] !== undefined) || x || y || n.motionPath || n.anchor || n.plane3d;
      const baseFilter = (n.style || {}).filter || '';
      let gradeUrl = '';
      if (n.grade) {
        const ns = 'http://www.w3.org/2000/svg', gid = 'muse-node-grade-' + (this.gradeCount = (this.gradeCount || 0) + 1);
        const svg = document.createElementNS(ns, 'svg'); svg.setAttribute('width', '0'); svg.setAttribute('height', '0'); svg.style.position = 'absolute';
        const fl = document.createElementNS(ns, 'filter'); fl.id = gid; fl.setAttribute('color-interpolation-filters', 'sRGB');
        const cm = document.createElementNS(ns, 'feColorMatrix'); cm.setAttribute('type', 'matrix'); cm.setAttribute('values', n.grade.join(' '));
        fl.append(cm); svg.append(fl); this.stage.append(svg); gradeUrl = 'url(#' + gid + ')';
      }
      let markUrl = '';
      if (n._markOnly) try {  // ab_regions mark: halo-only overlay (glow outside the item's own alpha; the art itself is not drawn)
        const ns = 'http://www.w3.org/2000/svg', gid = 'muse-ab-mark-' + (this.markCount = (this.markCount || 0) + 1), m = n._markOnly;
        const svg = document.createElementNS(ns, 'svg'); svg.setAttribute('width', '0'); svg.setAttribute('height', '0'); svg.style.position = 'absolute';
        const fl = document.createElementNS(ns, 'filter'); fl.id = gid; fl.setAttribute('color-interpolation-filters', 'sRGB');
        for (const [k, v] of [['filterUnits', 'userSpaceOnUse'], ['x', '-4000'], ['y', '-4000'], ['width', '8000'], ['height', '8000']]) fl.setAttribute(k, v);
        const fe = (t, a) => { const e = document.createElementNS(ns, t); for (const [k, v] of Object.entries(a)) e.setAttribute(k, v); fl.append(e); };
        fe('feFlood', { 'flood-color': m.color, 'flood-opacity': String(m.opacity), result: 'c' });
        fe('feComposite', { in: 'c', in2: 'SourceAlpha', operator: 'in', result: 's' });
        fe('feMorphology', { in: 's', operator: 'dilate', radius: String(m.spread), result: 'd' });
        fe('feGaussianBlur', { in: 'd', stdDeviation: String(m.blur), result: 'g' });
        fe('feComposite', { in: 'g', in2: 'SourceAlpha', operator: 'out' });
        svg.append(fl); this.stage.append(svg); markUrl = 'url(#' + gid + ')';
      } catch (e) { markUrl = 'opacity(0)'; console.warn('ab mark halo off: ' + e); }  // never let a marker break the film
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
          await im.decode(); return [im, vx, vy, vw, vh, H];
        }));
        // Two adjacent views can overlap. Paint the later one above the earlier
        // one in source order, independent of download and decode completion.
        for (const [im] of vs) el.append(im);
        const blend = n.interpolate === 'blend', warpOnly = n.interpolate === 'warp';
        // optional 6th element H: 3x3 screen-space homography (row-major) carrying still i onto
        // still i+1. When present, a fractional pose warps both stills to the in-between position
        // (still i by lerp(I, H, a), still i+1 by lerp(inv(H), I, a)) before the cross-fade.
        let shown = [];
        content = t => {
          const p = Math.max(0, Math.min(vs.length - 1, sample(tr.pose, t, 0)));
          let i = blend || warpOnly ? Math.floor(p) : Math.round(p), a = blend || warpOnly ? p - i : 0;
          if (i >= vs.length - 1) { i = vs.length - 1; a = 0; }
          const H = a > 1e-4 ? vs[i][5] : null;
          if (vs[0][5]) {  // cumulative camera warp from pose 0, for layers that "follow" this one
            let M = I3;
            for (let k = 0; k < i; k++) M = mul3(vs[k][5], M);
            if (H) M = mul3(mix3(I3, H, a), M);
            this.warps[n.id] = { G: this.now, M };
          }
          // "warp": one still only, the nearest one, switched at a = 0.5 (both warps meet the same pose)
          const want = !(a > 1e-4) ? [[i, 1, null]]
            : warpOnly ? (a < 0.5 ? [[i, 1, H ? mix3(I3, H, a) : null]] : [[i + 1, 1, H ? mix3(inv3(H), I3, a) : null]])
            : [[i, 1, H ? mix3(I3, H, a) : null], [i + 1, a, H ? mix3(inv3(H), I3, a) : null]];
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
      } else if (n.type === 'space3d') {
        for (const pr of n.prims || []) if (pr.kind === 'polylineSet') await this.loadJson3d(pr.asset, 'muse-polylines/1');
        for (const pr of n.prims || []) if (pr.kind === 'sprite') {  // preload sprite images (asset or atlas views)
          pr._imgs = await Promise.all((pr.atlas ? (Array.isArray(pr.atlas) ? pr.atlas : pr.atlas.frames) : [pr.asset]).map(async id => { const im = new Image(); im.src = (await this.image(id)).src; await im.decode(); return im; }));
        }
        for (const pr of n.prims || []) if (pr.kind === 'plane') { const im = await this.image(pr.asset); (this.planeImgs = this.planeImgs || new Map()).set(pr.asset, im); }
        await this.loadSpaceData(n.space);
        content = buildSpace3D(this, n, el, w, h);
      } else if (n.type === 'text') {
        // text: n.text in the box; style {font, size, word_color [r,g,b], plate {fill [r,g,b,a?],
        // outline [r,g,b], outline_px, radius, padding}} (generic label/plate node)
        const st = n.style || {}, rgba = c => 'rgba(' + c[0] + ',' + c[1] + ',' + c[2] + ',' + (c[3] === undefined ? 1 : c[3] / 255) + ')';
        el.textContent = n.text || '';
        Object.assign(el.style, { fontFamily: st.font || 'sans-serif', fontSize: (st.size || 16) + 'px',
          color: st.word_color ? rgba(st.word_color) : '', whiteSpace: 'nowrap',
          lineHeight: (h || st.size || 16) + 'px', boxSizing: 'border-box' });
        if (st.plate) Object.assign(el.style, { background: st.plate.fill ? rgba(st.plate.fill) : '',
          border: (st.plate.outline_px || 0) + 'px solid ' + (st.plate.outline ? rgba(st.plate.outline) : 'transparent'),
          borderRadius: (st.plate.radius || 0) + 'px', padding: '0 ' + (st.plate.padding || 0) + 'px' });
      } else if (n.type !== 'group' && n.type !== undefined) throw Error('unknown node type ' + n.type);
      for (const g of [n.anchor, n.plane3d, n.clip3d]) if (g) await this.loadSpaceData(g.space);
      // anchor {space, point, offset?, scale?: false | {refDepth, min?, max?}}: the node's origin point sits on a
      // projected 3D point (+offset px), in its parent's px; x/y tracks add on top. Pure: evaluated from G, no draw order.
      const anchorAt = n.anchor ? (G => {
        const A = n.anchor, sp = this.space(A.space), C = sp.camera(G, this.spec.size), q = sp.project(C, sp.point(A.point, G));
        let k = 1; if (A.scale && !C.affine) k = Math.max(A.scale.min === undefined ? 0 : A.scale.min, Math.min(A.scale.max === undefined ? 1e9 : A.scale.max, A.scale.refDepth / q[2]));
        const off = A.offset || [0, 0];
        return { x: q[0] + off[0] - org[0] * w, y: q[1] + off[1] - org[1] * h, k, behind: !C.affine && q[2] <= C.near };
      }) : null;
      if (anchorAt && n.id) this.anchorFns.set(n.id, G => { const a = anchorAt(G); const ox = a.x + org[0] * w, oy = a.y + org[1] * h;
        return [ox - org[0] * w * a.k, oy - org[1] * h * a.k, w * a.k, h * a.k]; });
      // plane3d {space, corners:[P00,P10,P11,P01]}: the box is mapped onto a projected 3D quad (4-point homography)
      const planeAt = n.plane3d ? (G => {
        const sp = this.space(n.plane3d.space), C = sp.camera(G, this.spec.size), c = n.plane3d.corners.map(P => sp.project(C, sp.point(P, G)));
        if (c.some(z => z[2] <= C.near)) return null;
        return homography([[0, 0], [w, 0], [w, h], [0, h]], c.map(z => [z[0], z[1]]));
      }) : null;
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
      const gradedViews = n.grade && (n.children || []).some(c => c.type === 'views');
      let drawnAt;
      return async (T, G) => {
        if (G === undefined) G = T;
        // ab_regions: a node tagged _ab draws only while its region plays that side (default A)
        const on = T >= span[0] && T < span[1] && (!n._ab || ((this.abSel || {})[n._ab.r] || 'A') === n._ab.s);
        if (gradedViews) {
          if (on && drawnAt != null && Math.abs(T - drawnAt) > 2 / (this.spec.fps || 30)) invalidatePaint(el);
          drawnAt = on ? T : null;
        }
        el.style.display = on ? '' : 'none';
        if (!on) return;
        const t = mapClock(clock, T);
        const v = (k, f) => {
          const q = tr[k];
          if (q && q.base !== undefined && !Array.isArray(q)) {
            let r = sample(q.base, t, f);
            for (const a of q.add) r += a.gain * this.signal(a.signal, a.out || 'height', a.clock === 'stage' ? this.now : G);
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
        let anc = null, plane = '';
        if (anchorAt) { anc = anchorAt(G); if (anc.behind) { el.style.display = 'none'; return; } }
        if (planeAt) {
          let M = planeAt(G); if (!M) { el.style.display = 'none'; return; }
          const o = [org[0] * w, org[1] * h];
          if (o[0] || o[1]) M = mul3([1, 0, -o[0], 0, 1, -o[1], 0, 0, 1], mul3(M, [1, 0, o[0], 0, 1, o[1], 0, 0, 1]));
          plane = css3(M);
        }
        if (moves) {
          const priorPath = n.type === 'path' && el.style.transform;
          const scaledTurn = n.type === 'group' && tr.angle !== undefined &&
            this.stage.style.transform && this.stage.style.transform !== 'scale(1)' && el.style.transform;
          const [fx, fy, fa] = follow ? follow(v('pathProgress', 0)) : [0, 0, 0];
          const bx0 = anc ? anc.x + (tr.x !== undefined ? v('x', 0) : 0) : (planeAt ? (tr.x !== undefined ? v('x', 0) : 0) : v('x', x));
          const by0 = anc ? anc.y + (tr.y !== undefined ? v('y', 0) : 0) : (planeAt ? (tr.y !== undefined ? v('y', 0) : 0) : v('y', y));
          el.style.transform = cam + warp + plane + 'translate(' + (bx0 + fx).toFixed(3) + 'px,' + (by0 + fy).toFixed(3) + 'px) rotate(' + (v('angle', 0) + fa).toFixed(3) +
            'deg) scale(' + (v('scale', 1) * (anc ? anc.k : 1)).toFixed(5) + ') scale(' + v('stretchX', 1).toFixed(6) + ',' + v('stretchY', 1).toFixed(6) +
            ') rotateY(' + v('turn', 0).toFixed(3) + 'deg)' + (tr.pitch !== undefined ? ' rotateX(' + v('pitch', 0).toFixed(3) + 'deg)' : '');
          // Subpixel SVG motion can leave the previous antialiased edge.
          if (priorPath && priorPath !== el.style.transform) invalidatePaint(el);
          if (scaledTurn && scaledTurn !== el.style.transform) invalidatePaint(parent);
        }
        if (tr.opacity !== undefined) {
          const alpha = v('opacity', 1).toFixed(4);
          if (n.type === 'path' && +alpha > 0 && el.style.opacity && +alpha !== +el.style.opacity) invalidatePaint(parent);
          else if (+alpha === 1 && +el.style.opacity > 0 && +el.style.opacity < 1) invalidatePaint(el);
          el.style.opacity = alpha;
        }
        if (n.type === 'path' && tr.draw !== undefined) {
          const d = sample(tr.draw, t, 1);
          if (d > 0 && d < 1) invalidatePaint(parent);
        }
        if (tr.sweep !== undefined || n.edgeFade) {
          const masks = [];
          if (tr.sweep !== undefined) {
            const [ang, soft, core] = n.sweepShape || [105, 65, 16], m = v('sweep', 0) * 100;
            masks.push('linear-gradient(' + ang + 'deg,transparent ' + (m - soft) + '%,black ' + (m - core) + '%,black ' + (m + core) + '%,transparent ' + (m + soft) + '%)');
          }
          if (n.edgeFade) {  // edgeFade {left, right, top, bottom} px alpha ramps at the box edges
            const E = n.edgeFade;
            if (E.left || E.right) masks.push('linear-gradient(90deg,transparent 0px,black ' + (E.left || 0) + 'px,black calc(100% - ' + (E.right || 0) + 'px),transparent 100%)');
            if (E.top || E.bottom) masks.push('linear-gradient(180deg,transparent 0px,black ' + (E.top || 0) + 'px,black calc(100% - ' + (E.bottom || 0) + 'px),transparent 100%)');
          }
          const g = masks.join(','); el.style.webkitMaskImage = g; el.style.maskImage = g;
          if (masks.length > 1) { el.style.maskComposite = 'intersect'; el.style.webkitMaskComposite = 'source-in'; }
        }
        if (n.clip3d) {  // clip3d {space, polygon:[3D points], tracks:{open}}: visible only inside the projected outline
          const sp = this.space(n.clip3d.space), C = sp.camera(G, this.spec.size);
          let P2 = n.clip3d.polygon.map(P => sp.project(C, sp.point(P, G)));
          const op = n.clip3d._tr === undefined ? (n.clip3d._tr = this.track((n.clip3d.tracks || {}).open)) : n.clip3d._tr, o = sample(op, t, 0);
          if (o > 0) { const cx = P2.reduce((a, z) => a + z[0], 0) / P2.length, cy = P2.reduce((a, z) => a + z[1], 0) / P2.length, k = 1 + o * 40;
            P2 = P2.map(z => [cx + (z[0] - cx) * k, cy + (z[1] - cy) * k]); }
          el.style.clipPath = o >= 1 ? 'none' : 'polygon(' + P2.map(z => (z[0] - x).toFixed(2) + 'px ' + (z[1] - y).toFixed(2) + 'px').join(',') + ')';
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
        if (markUrl) f.push(markUrl);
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

  // ---- beat compartments (generic; root "sequence"): film time is never stored below the root.
  // Beats are an ordered sequence of closed compartments in beat-local seconds; this derives every
  // film time in memory: beat start = sum of previous durations (src range | hold_s |
  // lead_s + longest-mode take + tail_s, + pause_after_s); a narration clip {beat, at} places every
  // voice mode on the one speech onset `at` (derived from lead_s in audio-layer beats); music edits
  // anchor to beats; beat/unit visual.nodes are compartment-local, ["@B037", 1.2] anchors resolved.
  // Python twin: system/capture/scene_sequence.py -- both must give identical numbers.
  // Compare audible intervals, not file boundaries. Voice selection follows
  // MuseAudio.applyVoiceMode, including fallback. The audit itself is read-only.
  function auditSpeech(spec) {
    const errors = [], modes = spec.voice_modes?.modes || {};
    const narration = (spec.audio || []).filter(c => c.voices != null);
    if (narration.length && !Object.keys(modes).length) return ['sequential speech requires voice modes'];
    for (const [mode, cfg] of Object.entries(modes)) {
      const order = cfg.order || Object.keys(cfg), spans = [];
      for (const c of narration) {
        const id = c.beat + '/' + c.id, tag = mode + ' ' + id;
        const v = c.voices[order.find(k => c.voices[k])];
        if (!v) { errors.push(tag + ': no playable voice take'); continue; }
        const asset = spec.assets?.[v.asset], src = asset?.speech_s, dur = asset?.dur_s;
        if (!Number.isFinite(dur) || !Array.isArray(src) || src.length !== 2 ||
            !src.every(Number.isFinite) || src[0] < 0 || src[1] <= src[0] || src[1] > dur + 1e-6) {
          errors.push(tag + ': invalid speech_s or dur_s for ' + v.asset); continue;
        }
        const trim = 'sourceStart' in v ? v.sourceStart : ('sourceStart' in c ? c.sourceStart : 0);
        const len = 'len' in v ? v.len : dur - trim;
        if (('len' in c && !('len' in v)) || !Number.isFinite(trim) || !Number.isFinite(len) ||
            trim < 0 || len <= 0 || trim + len > dur + 0.0001) {
          errors.push(tag + ': invalid trim. Check sourceStart and len for this take.'); continue;
        }
        const [t0, t1] = v.time || [];
        const start = Math.round(Math.max(t0, t0 + src[0] - trim) * 1e6);
        const end = Math.round(Math.min(t1, t0 + src[1] - trim) * 1e6);
        if (!Number.isFinite(start) || !Number.isFinite(end) || end <= start) {
          errors.push(tag + ': no speech remains inside this trim'); continue;
        }
        // File padding can cross a film edge. Actual selected speech cannot.
        if (start < 0 || end > Math.round(spec.duration * 1e6))
          errors.push(tag + ': speech outside film. Adjust placement, trim or the film boundary.');
        spans.push({id, start, end});
      }
      spans.sort((a,b) => a.start - b.start);
      let active;
      for (const cur of spans) {
        if (active && cur.start < active.end) {
          const overlap = (Math.min(active.end, cur.end) - cur.start) / 1e6;
          errors.push(mode + ': ' + active.id + ' and ' + cur.id + ' overlap by ' +
            overlap.toFixed(6) + ' s. Adjust clip placement or trims and recheck every voice mode.');
        }
        if (!active || cur.end > active.end) active = cur;
      }
    }
    return errors;
  }

  function resolveSequence(spec) {
    if (!spec || !spec.sequence) return spec;
    const assets = spec.assets || {}, beats = spec.beats || [], clips = spec.audio || [];
    const R6 = x => Math.round(x * 1e6) / 1e6;
    const meta = aid => { const a = assets[aid];
      if (!a) throw Error('audio asset ' + aid + ' is not defined');
      if (a.dur_s === undefined) throw Error('audio asset ' + aid + ' has no dur_s (run tools/audio_meta.py --write)');
      return a; };
    const onset = aid => { const a = meta(aid);
      if (!a.speech_s) throw Error('narration asset ' + aid + ' has no speech_s (run tools/audio_meta.py --write)');
      return a.speech_s[0]; };
    const variants = c => Object.entries(c.voices || {}).filter(([, v]) => v)
      .map(([k, v]) => [k, typeof v === 'string' ? { asset: v } : v]);
    const byBeat = {};
    for (const c of clips) if ('beat' in c) (byBeat[c.beat] = byBeat[c.beat] || []).push(c);
    let t = 0; const seq = [], index = {};
    for (const b of beats) {
      const tm = b.timing;
      if (!tm) throw Error('beat ' + b.id + ': no timing');
      let d;
      if (tm.dur_s !== undefined) d = tm.dur_s;
      else if (tm.src) d = tm.src[1] - tm.src[0];
      else if ('hold_s' in tm) d = tm.hold_s;
      else if ('lead_s' in tm) {
        const nar = (byBeat[b.id] || []).filter(c => c.voices !== undefined && c.voices !== null);
        if (nar.length !== 1) throw Error('beat ' + b.id + ': lead/tail timing needs exactly one narration clip, has ' + nar.length);
        const c = nar[0], play = (aid, ss, ln) => ln !== undefined && ln !== null ? ln : meta(aid).dur_s - ss;
        let take = play(c.asset, c.sourceStart || 0, c.len);
        for (const [, v] of variants(c)) take = Math.max(take, play(v.asset, v.sourceStart !== undefined ? v.sourceStart : (c.sourceStart || 0), v.len));
        d = tm.lead_s + take + (tm.tail_s || 0);
      } else throw Error('beat ' + b.id + ': timing needs src, hold_s or lead_s');
      if (!Number.isFinite(d) || d <= 0 || !Number.isFinite(tm.pause_after_s ?? 0) || (tm.pause_after_s ?? 0) < 0)
        throw Error('beat ' + b.id + ': invalid duration or pause');
      d += tm.pause_after_s || 0;
      b.start = R6(t); b.end = R6(t + d); index[b.id] = b;
      const entry = { id: b.id, S: b.start, dur: R6(d), src: tm.src || null };
      if (tm.reverse) entry.reverse = true;
      if (tm.blend_s) entry.blend_s = tm.blend_s;
      seq.push(entry);
      t += d;
    }
    // word-anchored pulses: {beat, word_id, offset_s} -> scene time (peak = onset + offset_s)
    for (const [name, sg] of Object.entries(spec.signals || {})) {
      if (!sg || sg.type !== 'pulse') continue;
      const entries = Array.isArray(sg.at) && sg.at.length && sg.at.every(a => a && typeof a === 'object' && !Array.isArray(a)) ? sg.at : [sg.at];
      if (!entries.every(a => a && typeof a === 'object' && !Array.isArray(a))) continue;
      const resolved = entries.map(a => {
        const b = index[a.beat];
        if (!b) throw Error('pulse ' + name + ': beat ' + a.beat + ' does not exist');
        const w = (b.words || []).find(x => x.id === a.word_id);
        if (!w || typeof w.onset_s !== 'number')
          throw Error('pulse ' + name + ': word_id ' + a.word_id + ' not in beat ' + b.id + ' word table');
        const src = b.timing.src, offset = a.offset_s === undefined ? 0 : a.offset_s;
        const span = b.end - b.start, limit = R6(src ? Math.min(span, src[1] - src[0]) : span);
        // A held picture never reaches a later source cue. Check each selected take.
        const starts = [w.onset_s];
        for (const table of Object.values(spec._voice_onsets || {})) {
          const dt = table[b.id]?.[a.word_id];
          if (dt !== undefined) starts.push(dt);
        }
        if (!Number.isFinite(offset) || !starts.every(dt => {
          const peak = R6(dt + offset);
          return Number.isFinite(peak) && peak >= 0 && peak < limit;
        }))
          throw Error('pulse ' + name + ': ' + b.id + '/' + a.word_id +
            ' peak outside shot. Recheck the word offset or extend the picture.');
        return pulseStart(b, a, sg, w.onset_s);
      });
      sg._at_anchor = sg.at;
      sg.at = resolved.length === 1 && !Array.isArray(sg.at) ? resolved[0] : resolved;
    }
    spec._cached_duration = spec.duration;
    spec.duration = R6(t);
    spec.sequence = Object.assign({}, spec.sequence, { _beats: seq });
    for (const u of spec.units || []) {
      const bb = u.beats || [];
      if (bb.length === 2 && index[bb[0]] && index[bb[1]]) { u.start = index[bb[0]].start; u.end = index[bb[1]].end; }
    }
    // scene containers (see header "Scenes"): a run of consecutive beats inside one unit
    const sceneBeats = resolveScenes(spec, beats, index, R6);
    for (const c of clips) {
      if (!('beat' in c)) throw Error('audio clip ' + c.id + ': no beat (every clip lives in a beat)');
      const b = index[c.beat];
      if (!b) throw Error('audio clip ' + c.id + ': beat ' + c.beat + ' does not exist');
      const S = b.start, tm = b.timing, nar = c.voices !== undefined && c.voices !== null;
      let at;
      if (nar && 'lead_s' in tm) {
        if ('at' in c) throw Error('audio clip ' + c.id + ': stores at, but beat ' + b.id + ' derives it from lead_s');
        at = tm.lead_s + onset(c.asset) - (c.sourceStart || 0);
      } else {
        if (!('at' in c)) throw Error('audio clip ' + c.id + ': no at');
        at = c.at;
      }
      c._at = R6(at);
      const place = (aid, ss, ln) => {
        const t0 = S + at - (nar ? onset(aid) - ss : 0);
        const L = ln !== undefined && ln !== null ? ln : meta(aid).dur_s - ss;
        return [R6(t0), R6(t0 + L)];
      };
      c.time = place(c.asset, c.sourceStart || 0, c.len);
      if (c.voices) {
        const nv = {};
        for (const [k, v] of Object.entries(c.voices)) {
          if (!v) { nv[k] = v; continue; }
          const o = Object.assign({}, typeof v === 'string' ? { asset: v } : v);
          o.time = place(o.asset, o.sourceStart !== undefined ? o.sourceStart : (c.sourceStart || 0), o.len);
          nv[k] = o;
        }
        c.voices = nv;
      }
    }
    const mus = spec.music || {};
    const anchorS = a => {
      if (!index[a[0]] || !Number.isFinite(a[1])) throw Error('unknown timeline anchor ' + JSON.stringify(a));
      return R6(index[a[0]].start + a[1]);
    };
    for (const e of mus.edits || []) {
      if (Array.isArray(e.at)) { e._at_anchor = e.at; e.at = anchorS(e.at); }
      if (e.cue && Array.isArray(e.cue.out_from)) { e.cue._out_from_anchor = e.cue.out_from; e.cue.out_from = anchorS(e.cue.out_from); }
    }
    if (mus.gainKeys) mus.gainKeys = mus.gainKeys.map(([t, g]) => [Array.isArray(t) ? anchorS(t) : t, g]);
    // Optional score fills stay on their own grid. If the next cue arrives
    // before a fill and its level ride can finish, go straight to the cue.
    for (const [i, e] of (mus.edits || []).entries()) {
      if (!e.fill) continue;
      const next = mus.edits[i + 1], levels = e.fill.levels || [];
      if (!next?.cue || !i) throw Error('score fill needs an outgoing track and a following cue');
      const horizon = Math.max(0, ...levels.map(k => k[0]), (e.xfade_beats ?? 1) * mus.grid.beat_s / 2);
      const skip = e.at + horizon >= next.cue.out_from;
      const from = skip ? mus.edits[i-1] : e;
      const srcEnd = mus.grid.downbeat_s + (from.bars[0]-1) * mus.grid.bar_s + next.at - from.at;
      if (R6(srcEnd) > e.fill.source_limit_s) {
        const loop = e.fill.repeat;
        if (skip || !loop) throw Error('score source exhausted before cue at ' + next.at + ' s');
        // Continue the current fill to a permitted downbeat, then return to
        // its first bar. Keep the receiving cue and its fade on the film clock.
        const grid = mus.grid, first = e.bars[0], last = loop.through_bar;
        const cross = loop.xfade_beats * grid.beat_s / 2;
        const span = (last - first + 1) * grid.bar_s;
        const source = grid.downbeat_s + (first - 1) * grid.bar_s;
        const ride = loop.levels === undefined ? [] : loop.levels;
        if (!Number.isInteger(first) || !Number.isInteger(last) || first < 1 || last < first ||
            !Number.isFinite(loop.xfade_beats) || !Number.isFinite(cross) || !(cross > 0) ||
            !Number.isFinite(span) || span <= Math.max(2*cross, horizon+cross) ||
            source < cross || source + span + cross > e.fill.source_limit_s ||
            !Array.isArray(ride) || ride.some((key,k) => !Array.isArray(key) || key.length !== 2 ||
              !key.every(Number.isFinite) || key[1] < 0 || key[0] < -cross || key[0] >= span-cross ||
              (k && key[0] <= ride[k-1][0])))
          throw Error('unsafe score repeat at ' + e.at);
        const limit = Math.max(cross, ...ride.map(k => k[0]));
        // Compare remaining source time on the film's microsecond clock.
        let current = e, k = 0;
        while (R6(srcEnd - k * span) > e.fill.source_limit_s) {
          k++;
          const at = R6(e.at + k * span);
          if (at + limit >= next.cue.out_from) throw Error('score repeat overlaps cue fade');
          current.bars = [first,last];
          current = {at, bars:[first,first+Math.ceil((next.at-at)/grid.bar_s)-1], xfade_beats:loop.xfade_beats};
          mus.edits.splice(i + k, 0, current);
          mus.gainKeys ||= [];
          for (const [dt,g] of ride) mus.gainKeys.push([R6(at + dt),g]);
        }
      }
      if (skip) mus.edits.splice(i, 1);
      else {
        mus.gainKeys = [...(mus.gainKeys || []), ...levels.map(([dt,g]) => [R6(e.at + dt),g])].sort((a,b) => a[0]-b[0]);
        delete e.fill;
      }
    }
    if (mus.fadeOut && Array.isArray(mus.fadeOut.at)) mus.fadeOut.at = anchorS(mus.fadeOut.at);
    const pu = (spec.integration || {}).playUntil;
    if (Array.isArray(pu) && index[pu[0]]) spec.integration._playUntil_s = anchorS(pu);
    else if (typeof pu === 'string' && index[pu]) spec.integration._playUntil_s = index[pu].end;
    const approved = spec.sequence.sfx_approved;
    if (approved !== undefined) {
      if (!Array.isArray(approved) || !approved.every(a => typeof a === 'string' && a))
        throw Error('sfx_approved must list asset IDs');
      // An inserted unit may use a local ID for the exact same sound file.
      const allowed = id => {
        const a = assets[id];
        return approved.includes(id) || (a?.src && a.sha256 && approved.some(k =>
          assets[k]?.src === a.src && assets[k].sha256 === a.sha256));
      };
      for (const c of clips) if (c.voices == null && !allowed(c.asset))
        throw Error(c.id + ': unlisted sound effect ' + c.asset + '. Check voices or sfx_approved.');
    }
    if (spec.sequence.speech_policy === 'sequential') {
      const errors = auditSpeech(spec);
      if (errors.length) throw Error(errors.join('\n'));
    }
    // A/B variants: fork/rejoin seconds + option lengths derived, never stored. Beat scope:
    // fork = fork_beat.start, rejoin = rejoin_beat.start (inline beats run fork..rejoin).
    // scope "unit": fork_beat/rejoin_beat are the unit's first/LAST beats (filled from the unit
    // when omitted, refused when they disagree), rejoin = last beat's end = next unit's hinge,
    // and each non-inline option is a full unit container of beat compartments.
    for (const [gid, g] of Object.entries(Array.isArray(spec.variants) ? {} : (spec.variants || {}))) {
      if (!g || gid[0] === '_' || g.dormant) continue;
      if (g.scope !== undefined && g.scope !== 'beat' && g.scope !== 'unit')
        throw Error('variant ' + gid + ': scope ' + JSON.stringify(g.scope) + ' (only "beat" or "unit")');
      if (g.scope === 'unit') {
        const u = (spec.units || []).find(x => x.id === g.unit);
        if (!u || !u.beats || u.beats.length !== 2) throw Error('variant ' + gid + ': scope unit names no unit ' + JSON.stringify(g.unit));
        if (g.fork_beat && g.fork_beat !== u.beats[0])
          throw Error('variant ' + gid + ': fork_beat ' + g.fork_beat + ' is not unit ' + u.id + ' first beat ' + u.beats[0]);
        if (g.rejoin_beat && g.rejoin_beat !== u.beats[1])
          throw Error('variant ' + gid + ': rejoin_beat ' + g.rejoin_beat + ' is outside unit ' + u.id + ' (its last beat is ' + u.beats[1] + ')');
        g.fork_beat = u.beats[0]; g.rejoin_beat = u.beats[1];
        g.fork = index[g.fork_beat].start; g.rejoin = index[g.rejoin_beat].end;
      } else {
        const fork = g.fork_beat || g.fork, rejoin = g.rejoin_beat || g.rejoin;
        if (index[fork]) g.fork = index[fork].start;
        if (index[rejoin]) g.rejoin = index[rejoin].start;
      }
      for (const o of g.options || []) {
        const obeats = (o.beats || []).filter(b => b && typeof b === 'object');
        const obeat = {};
        if (obeats.length) {
          // option beats are compartments like film beats: src range | hold_s |
          // lead_s + longest-mode take + tail_s, + pause_after_s; option-local from 0
          let t0 = 0;
          for (const b of obeats) {
            const tm = b.timing || {}; let d;
            if (tm.src) d = tm.src[1] - tm.src[0];
            else if ('hold_s' in tm) d = tm.hold_s;
            else if ('lead_s' in tm) {
              const nar = (o.audio || []).filter(c => c.beat === b.id && c.voices !== undefined && c.voices !== null);
              if (nar.length !== 1) throw Error('variant ' + gid + ' option ' + o.id + ' beat ' + b.id + ': lead/tail timing needs exactly one narration clip, has ' + nar.length);
              const c = nar[0], play = (aid, ss, ln) => ln !== undefined && ln !== null ? ln : meta(aid).dur_s - ss;
              let take = play(c.asset, c.sourceStart || 0, c.len);
              for (const [, v] of variants(c)) take = Math.max(take, play(v.asset, v.sourceStart !== undefined ? v.sourceStart : (c.sourceStart || 0), v.len));
              d = tm.lead_s + take + (tm.tail_s || 0);
            } else throw Error('variant ' + gid + ' option ' + o.id + ' beat ' + b.id + ': timing needs src, hold_s or lead_s');
            d += tm.pause_after_s || 0;
            b.start = R6(t0); b.end = R6(t0 + d); obeat[b.id] = b; t0 += d;
          }
          o.length = R6(t0);
        }
        for (const c of o.audio || []) {
          const ob = obeat[c.beat], nar = c.voices !== undefined && c.voices !== null;
          let at;
          if (nar && ob && 'lead_s' in (ob.timing || {})) {
            if ('at' in c) throw Error('variant ' + gid + ' option ' + o.id + ' clip ' + c.id + ': stores at, but beat ' + c.beat + ' derives it from lead_s');
            at = ob.start + ob.timing.lead_s + onset(c.asset) - (c.sourceStart || 0);
          } else {
            if (!('at' in c)) continue;
            at = (ob ? ob.start : 0) + c.at;   // at is beat-local (single-beat options: option-local, as before)
          }
          c._at = R6(at - (ob ? ob.start : 0));
          const oplace = (aid, ss, ln) => { const t0 = at - (nar ? onset(aid) - ss : 0);
            const L = ln !== undefined && ln !== null ? ln : meta(aid).dur_s - ss; return [R6(t0), R6(t0 + L)]; };
          c.time = oplace(c.asset, c.sourceStart || 0, c.len);
          if (c.voices) { const nv = {};
            for (const [k, v] of Object.entries(c.voices)) { if (!v) { nv[k] = v; continue; }
              const oo = Object.assign({}, typeof v === 'string' ? { asset: v } : v);
              oo.time = oplace(oo.asset, oo.sourceStart !== undefined ? oo.sourceStart : (c.sourceStart || 0), oo.len); nv[k] = oo; }
            c.voices = nv; }
        }
        // option picture: its own nodes (option-local) + beat visual.nodes (beat-local) +
        // unit visual.nodes (unit-local, "@beat" anchors into this option's beats)
        const onodes = JSON.parse(JSON.stringify(o.nodes || []));
        const oanchors = (v, zero) => {
          if (Array.isArray(v)) {
            if (v.length === 2 && typeof v[0] === 'string' && v[0][0] === '@' && (typeof v[1] === 'number' || v[1] === 'beat_end')) {
              const bb = obeat[v[0].slice(1)];
              if (!bb) throw Error('variant ' + gid + ' option ' + o.id + ' anchor ' + v[0] + ': beat does not exist in this option');
              return R6((v[1] === 'beat_end' ? bb.end : bb.start + v[1]) - zero);
            }
            return v.map(x => oanchors(x, zero));
          }
          if (v && typeof v === 'object') { const oo = {}; for (const [k, x] of Object.entries(v)) oo[k] = oanchors(x, zero); return oo; }
          if (typeof v === 'string' && v[0] === '@' && obeat[v.slice(1)]) return R6(obeat[v.slice(1)].start - zero);
          return v;
        };
        for (const b of obeats) for (const n of (b.visual && b.visual.nodes) || []) {
          const nn = oanchors(JSON.parse(JSON.stringify(n)), 0);
          if (Array.isArray(nn.time)) nn.time = nn.time.map(x => R6(x + b.start));
          onodes.push(nn);
        }
        for (const n of (o.visual && o.visual.nodes) || []) onodes.push(oanchors(JSON.parse(JSON.stringify(n)), 0));
        o._nodes = onodes;
      }
    }
    for (const a of (mus.plan || {}).anchors || []) if (Array.isArray(a.at))
      a._at_s = R6(index[a.at[0]].start + a.at[1]);
    // scope (scene layers only): {id, set} -- an anchor to a film beat outside the scene is refused
    const anchors = (v, zero, scope) => {
      const inScope = id => { if (scope && !scope.set.has(id)) throw Error('scene ' + scope.id + ' anchor @' + id + ': beat is outside the scene'); };
      if (Array.isArray(v)) {
        if ((v.length === 2 || (v.length === 3 && v[1] === 'beat_end' && Number.isFinite(v[2]))) &&
            typeof v[0] === 'string' && v[0][0] === '@' && (typeof v[1] === 'number' || v[1] === 'beat_end')) {
          const bb = index[v[0].slice(1)];
          if (!bb) throw Error('anchor ' + v[0] + ': beat does not exist');
          inScope(bb.id);
          return R6((v[1] === 'beat_end' ? bb.end + (v[2] ?? 0) : bb.start + v[1]) - zero);
        }
        return v.map(x => anchors(x, zero, scope));
      }
      if (v && typeof v === 'object') { const o = {}; for (const [k, x] of Object.entries(v)) o[k] = anchors(x, zero, scope); return o; }
      if (typeof v === 'string' && v[0] === '@' && index[v.slice(1)]) { inScope(v.slice(1)); return R6(index[v.slice(1)].start - zero); }
      return v;
    };
    const layers = [];
    const withVisual = (ns, vis, zero, words, scope) => anchors(JSON.parse(JSON.stringify(ns)), zero, scope).map(n => {
      if (n.type === 'space3d' && vis && (vis.camera || vis.layers))
        n._visual = { camera: vis.camera || null, layers: vis.layers || [], words: words || {} };
      return n;
    });
    // z-order = build order: unit layers (bottom) < scene layers < beat layers (top)
    for (const u of spec.units || []) {
      const ns = u.visual && u.visual.nodes;
      if (ns && ns.length && u.start !== undefined) layers.push({ unit: u.id, S: u.start,
        dur: R6(u.end - u.start), nodes: withVisual(ns, u.visual, u.start, {}) });
    }
    for (const sc of spec.scenes || []) {
      const ns = sc.visual && sc.visual.nodes;
      if (ns && ns.length) layers.push({ scene: sc.id, S: sc.start, dur: R6(sc.end - sc.start),
        nodes: withVisual(ns, sc.visual, sc.start, {}, { id: sc.id, set: new Set(sceneBeats[sc.id]) }) });
    }
    for (const b of beats) {
      const ns = b.visual && b.visual.nodes;
      if (ns && ns.length) {
        const words = {};
        for (const w of b.words || (b.audio && b.audio.words && b.audio.words.items) || [])
          if (w.id) words[w.id] = w.onset_s !== undefined ? w.onset_s : w.t0;
        layers.push({ beat: b.id, S: b.start, dur: R6(b.end - b.start),
          nodes: withVisual(ns, b.visual, b.start, words) });
      }
    }
    spec._layers = layers;
    return spec;
  }
  // Scenes (generic; Python twin scene_sequence._resolve_scenes gives identical numbers and errors).
  // Sets scene.start/end (film s) and beat._scene; returns {scene id: [beat ids in film order]}.
  function resolveScenes(spec, beats, index, R6) {
    const out = {};
    if (!spec.scenes) return out;
    if (!Array.isArray(spec.scenes)) throw Error('scenes: must be a list');
    const order = {}; beats.forEach((b, i) => { order[b.id] = i; });
    const owner = {};
    for (const sc of spec.scenes) {
      if (!sc || typeof sc !== 'object' || typeof sc.id !== 'string' || !sc.id) throw Error('scene: needs a string id');
      if (out[sc.id]) throw Error('scene ' + sc.id + ': id is defined twice');
      const bb = sc.beats;
      if (!Array.isArray(bb) || bb.length !== 2 || !index[bb[0]] || !index[bb[1]])
        throw Error('scene ' + sc.id + ': beats must be [first beat id, last beat id] of this film');
      const i0 = order[bb[0]], i1 = order[bb[1]];
      if (i0 > i1) throw Error('scene ' + sc.id + ': first beat ' + bb[0] + ' comes after last beat ' + bb[1]);
      if (sc.unit !== undefined) {
        const u = (spec.units || []).find(x => x.id === sc.unit);
        const ub = u && u.beats;
        if (!ub || ub.length !== 2 || order[ub[0]] === undefined || order[ub[1]] === undefined)
          throw Error('scene ' + sc.id + ': unit ' + JSON.stringify(sc.unit) + ' does not exist');
        if (i0 < order[ub[0]] || i1 > order[ub[1]])
          throw Error('scene ' + sc.id + ': beats ' + bb[0] + '..' + bb[1] + ' are outside unit ' + sc.unit + ' (' + ub[0] + '..' + ub[1] + ')');
      }
      const ids = [];
      for (let i = i0; i <= i1; i++) {
        const b = beats[i];
        if (owner[b.id]) throw Error('scene ' + sc.id + ': beat ' + b.id + ' already belongs to scene ' + owner[b.id]);
        if (b.scene_id !== undefined && b.scene_id !== sc.id)
          throw Error('scene ' + sc.id + ': beat ' + b.id + ' says scene_id ' + b.scene_id);
        owner[b.id] = sc.id; ids.push(b.id);
      }
      sc.start = index[bb[0]].start; sc.end = index[bb[1]].end;
      out[sc.id] = ids;
    }
    for (const b of beats) {
      if (b.scene_id !== undefined && owner[b.id] !== b.scene_id)
        throw Error('beat ' + b.id + ': scene_id ' + b.scene_id + ' names no scene that holds it');
      if (owner[b.id]) b._scene = owner[b.id];
    }
    return out;
  }
  // film time -> legacy picture source time (null: this beat shows no legacy picture)
  function contentTime(seq, F) {
    for (let i = 0; i < seq.length; i++) {
      const e = seq[i];
      if (i === seq.length - 1 || F < seq[i+1].S) {
        if (F < e.S && i > 0) continue;
        if (!e.src) return null;
        const delta = Math.min(Math.max(F - e.S, 0), e.src[1] - e.src[0]);
        return e.reverse ? e.src[1] - delta : e.src[0] + delta;
      }
    }
    return null;
  }

  // ---- A/B regions (generic; root "ab_regions"; Hadi 2026-12-19 23:08/23:11): an A/B lives INSIDE the film.
  // A region is one whole scene (kind "scene", the default and smallest) or, when the change spans several
  // scenes, one whole unit (kind "unit"). Each region names its beat range {from, to} (film times are derived,
  // never stored) and its B side as overrides on existing nodes: b.nodes {nodeId: {field: value}} plus any new
  // b.assets. A is the main film, untouched. applyAB clones every overridden node right after itself (same
  // z-order) as "<id>~ab-<region>" tagged _ab {r, s:"B"} and tags the original {r, s:"A"}; Scene.build draws a
  // tagged node only while scene.abSel[region] equals its side (unset = "A", so default playback is the main
  // film). Idempotent. The live shell (live.js) shows the countdown/A/B circles and jumps.
  function applyAB(spec) {
    if (!spec || spec._abApplied || !spec.ab_regions) return spec;
    if (!Array.isArray(spec.ab_regions)) throw Error('ab_regions must be an array');
    if (!spec.ab_regions.length) return spec;
    spec.assets = spec.assets || {};
    const over = new Map(), ids = new Set();
    for (const r of spec.ab_regions) {
      if (!r || typeof r.id !== 'string' || !r.id) throw Error('ab_regions: region without id');
      if (ids.has(r.id)) throw Error('ab_regions: region ' + r.id + ' defined twice'); ids.add(r.id);
      if (!['scene', 'unit'].includes(r.kind || 'scene')) throw Error('ab_regions ' + r.id + ': kind must be scene or unit');
      if ((r.kind || 'scene') === 'unit' && !r.unit) throw Error('ab_regions ' + r.id + ': kind unit needs unit');
      if (!r.from || !r.to) throw Error('ab_regions ' + r.id + ': from/to beat ids required');
      if (r.lead_s !== undefined && !(r.lead_s > 0)) throw Error('ab_regions ' + r.id + ': lead_s must be > 0');
      const b = r.b || {};
      if (!Object.keys(b.nodes || {}).length) throw Error('ab_regions ' + r.id + ': b.nodes is empty (B must change something)');
      for (const [aid, a] of Object.entries(b.assets || {})) {
        if (spec.assets[aid] && JSON.stringify(spec.assets[aid]) !== JSON.stringify(a)) throw Error('ab_regions ' + r.id + ': asset ' + aid + ' differs from the main film');
        spec.assets[aid] = a;
      }
      for (const [nid, o] of Object.entries(b.nodes || {})) {
        if (over.has(nid)) throw Error('ab_regions: node ' + nid + ' is in two regions');
        if (o && ['id', 'time', 'children', 'clock'].some(k => o[k] !== undefined)) throw Error('ab_regions ' + r.id + ': B may not change a node id/time/children/clock (A and B share timing and structure)');
        over.set(nid, { r: r.id, o });
      }
    }
    const done = new Set();
    // nested overrides: a B node inside an overridden ancestor of the same region takes its B fields inside the
    // ancestor's B clone (gated by that clone) and keeps its A fields inside the A original - no extra clone.
    const nestB = (k, r) => { for (const ch of k.children || []) {
      if (ch && typeof ch.id === 'string' && over.has(ch.id) && over.get(ch.id).r === r) Object.assign(ch, JSON.parse(JSON.stringify(over.get(ch.id).o)));
      nestB(ch, r); } };
    const walk = (v, inR) => {
      if (Array.isArray(v)) {
        for (let i = 0; i < v.length; i++) {
          const n = v[i];
          if (n && typeof n === 'object' && !Array.isArray(n) && typeof n.id === 'string' && over.has(n.id) && !n._ab) {
            const { r, o } = over.get(n.id);
            if (done.has(n.id)) throw Error('ab_regions: node id ' + n.id + ' appears twice in the film');
            done.add(n.id);
            if (r === inR) { walk(n, inR); continue; }
            const c = Object.assign(JSON.parse(JSON.stringify(n)), JSON.parse(JSON.stringify(o)));
            c.id = n.id + '~ab-' + r; c._ab = { r, s: 'B' }; n._ab = { r, s: 'A' }; nestB(c, r);
            v.splice(i + 1, 0, c); walk(n, r); i++; continue;
          }
          walk(n, inR);
        }
      } else if (v && typeof v === 'object') { for (const k of Object.keys(v)) if (k !== 'ab_regions' && k !== 'assets') walk(v[k], inR); }
    };
    walk(spec, null);
    for (const nid of over.keys()) if (!done.has(nid)) throw Error('ab_regions ' + over.get(nid).r + ': node ' + nid + ' not found in the film');
    // mark (optional, generic): region.mark = [node ids] -> each marked node (and its B clone) gets a halo-only overlay
    // node "<id>~mark" drawn right before it, same timing/box/tracks and same A/B side, so the viewer sees exactly
    // which items the A/B tests while the region exists in the root; deciding the A/B removes the region and the halo.
    const marks = new Map();
    for (const r of spec.ab_regions) {
      if (r.mark === undefined) continue;
      if (!Array.isArray(r.mark) || !r.mark.every(x => typeof x === 'string' && x)) throw Error('ab_regions ' + r.id + ': mark must be an array of node ids');
      const st = Object.assign({ color: '#ff2bd6', opacity: 0.9, spread: 2, blur: 7 }, r.mark_style || {});
      for (const id of r.mark) { if (marks.has(id)) throw Error('ab_regions: node ' + id + ' marked twice'); marks.set(id, { r: r.id, st }); }
    }
    if (marks.size) {
      const seen = new Set();
      const mwalk = v => {
        if (Array.isArray(v)) {
          for (let i = 0; i < v.length; i++) {
            const n = v[i];
            if (n && typeof n === 'object' && !Array.isArray(n) && typeof n.id === 'string' && !n._markOnly) {
              const base = n.id.split('~ab-')[0], m = marks.get(base);
              if (m && (n.id === base || n.id === base + '~ab-' + m.r)) {
                const c = JSON.parse(JSON.stringify(n));
                c.id = n.id + '~mark'; c._markOnly = m.st; if (c.style) delete c.style.filter;
                const ren = k => { for (const ch of k.children || []) { if (typeof ch.id === 'string') ch.id += '~mark'; ren(ch); } }; ren(c);
                seen.add(base); v.splice(i, 0, c); i++; mwalk(n.children || []); continue;
              }
            }
            mwalk(n);
          }
        } else if (v && typeof v === 'object') { for (const k of Object.keys(v)) if (k !== 'ab_regions' && k !== 'assets') mwalk(v[k]); }
      };
      mwalk(spec);
      for (const id of marks.keys()) if (!seen.has(id)) throw Error('ab_regions ' + marks.get(id).r + ': mark node ' + id + ' not found in the film');
    }
    spec._abApplied = true;
    return spec;
  }
  // region film times from the resolved beats: [start of `from`, end of `to`]
  function abRegions(spec) {
    const beats = spec.beats || [];
    return (spec.ab_regions || []).map(r => {
      const a = beats.find(b => b.id === r.from), z = beats.find(b => b.id === r.to);
      if (!a || !z || !('start' in a) || !('end' in z)) throw Error('ab_regions ' + r.id + ': beat ' + (!a ? r.from : r.to) + ' has no film time');
      if (!(z.end > a.start)) throw Error('ab_regions ' + r.id + ': to ends before from starts');
      return { id: r.id, kind: r.kind || 'scene', scene: r.scene || null, unit: r.unit || null, from: r.from, to: r.to, title: r.title || '', start: a.start, end: z.end, lead: r.lead_s || 5 };
    });
  }

  function resolveObjects(spec) {                                // "object_id" refs -> asset (see header: Objects)
    const reg = spec && spec.objects; if (!reg || typeof reg !== 'object') return spec;
    const walk = v => {
      if (Array.isArray(v)) { v.forEach(walk); return; }
      if (!v || typeof v !== 'object') return;
      if (typeof v.object_id === 'string') {
        const o = reg[v.object_id]; if (!o || typeof o !== 'object') throw Error('object ' + v.object_id + ': not declared in root "objects"');
        // Idempotent by design: a node this pass filled carries _object_filled (== its asset). Loaders may resolve a scene
        // twice (live.js resolves, then hands the resolved JSON to load(), which resolves again); a filled node is
        // re-filled from the registry, never an error. Only an asset written by hand beside object_id is refused.
        if ('asset' in v && v._object_filled !== v.asset) throw Error('node ' + (v.id || '?') + ': has both "object_id" and "asset" (one owner)');
        const st = v.object_state; const a = st ? (o.states || {})[st] : o.asset;
        if (typeof a !== 'string') throw Error('object ' + v.object_id + (st ? ' state ' + st : '') + ': no asset');
        v.asset = a; v._object_filled = a;
      }
      for (const [k, x] of Object.entries(v)) if (k !== 'assets' && k !== 'objects') walk(x);
    };
    walk(spec); return spec;
  }

  // composition/1. Lower the ordered authoring tree once, before objects, variants
  // and the existing sequence pass. Capture twin: capture/compose_units.py.
  // A rig is a reusable stage performance with local time. Camera curves are
  // mounted once. Narrative order is independent of source order.
  function prepareShots(spec, hold) {
    const plan = spec.stage_plan;
    if (!plan) return;
    const units = spec.composition.units, rigs = plan.rigs;
    const round = n => Math.round(n * 1e10) / 1e10;
    const pos = (n, id) => {
      if (!Number.isFinite(n) || n < 0) throw Error(id + ': expected nonnegative seconds');
      return n;
    };
    const graph = new Map(), poses = new Set();
    for (const [id, rig] of Object.entries(rigs)) {
      pos(rig.origin_s, id);
      if (!pos(rig.duration_s, id) || !rig.from || !rig.to) throw Error(id + ': incomplete rig');
      for (const pose of [rig.from,rig.to]) poses.add(pose);
      if (rig.route && (!pos(rig.route.duration_s, id) ||
          pos(rig.route.at_s, id) + rig.route.duration_s > rig.duration_s + 1e-8))
        throw Error(id + ': invalid camera route interval');
      if (rig.route) for (const reverse of (rig.route.reversible ? [false,true] : [false])) {
        const {from,to} = reverse ? {from:rig.to,to:rig.from} : rig;
        if (!graph.has(from)) graph.set(from,[]);
        graph.get(from).push({rig:id, from, to, reverse, at_s:rig.route.at_s, duration_s:rig.route.duration_s});
      }
    }
    for (const {path, segments} of plan.curves || []) {
      const keys = [];
      for (const seg of segments) for (const [t,...rest] of seg.keys) {
        const at = round(pos(seg.origin_s, path) + pos(t, path));
        if (keys.length && keys.at(-1)[0] > at) throw Error('descending camera keys ' + path);
        keys.push([at,...rest]);
      }
      if (!keys.length || !Array.isArray(path) || !path.length ||
          path.some(p => typeof p !== 'string' || ['__proto__','constructor','prototype'].includes(p)))
        throw Error('invalid camera binding');
      let target = spec;
      for (const k of path.slice(0,-1)) {
        if (!Object.hasOwn(target,k)) throw Error('missing camera binding ' + path);
        target = target[k];
      }
      const name = path.at(-1);
      if (Object.hasOwn(target,name)) throw Error('two owners for camera curve ' + path);
      target[name] = keys;
    }
    // Breadth first. Rig order breaks ties, and a missing route is never a cut.
    const route = (a,b) => {
      if (a === null || a === b) return [];
      const queue = [[a,[]]], seen = new Set([a]);
      for (const [here, path] of queue) for (const edge of graph.get(here) || []) {
        if (edge.to === b) return path.concat(edge);
        if (!seen.has(edge.to)) { seen.add(edge.to); queue.push([edge.to,path.concat(edge)]); }
      }
      throw Error('no camera route from ' + a + ' to ' + b);
    };
    let pose = null, last = null, before = null;
    const events = Object.create(null);
    for (const mount of units) {
      const s = mount.source, anchors = new Map();
      function place(b, shot, silent) {
        const r = rigs[shot.rig], t = b.timing;
        if (!r || !t || 'src' in t || 'reverse' in t || 'blend_s' in t || !poses.has(shot.from) || !poses.has(shot.to) ||
            !pos(shot.duration_s,b.id) || pos(shot.at_s,b.id) + shot.duration_s > r.duration_s + 1e-8 ||
            (silent && shot.reverse ? (r.to !== shot.from || r.from !== shot.to) :
              (r.from !== shot.from || r.to !== shot.to || shot.reverse)))
          throw Error(b.id + ': invalid shot or endpoints for ' + shot.rig);
        if (!silent && shot.from !== shot.to && r.route &&
            (shot.at_s > r.route.at_s + 1e-8 ||
             shot.at_s + shot.duration_s < r.route.at_s + r.route.duration_s - 1e-8))
          throw Error(b.id + ': motion cut short. Cover the full camera route.');
        const start = round(r.origin_s + shot.at_s), end = round(start + shot.duration_s);
        t.src = [start,end];
        if (shot.reverse) t.reverse = true;
        if (last !== null && Math.abs(last - (t.reverse ? end : start)) > 1e-7 && plan.blend_s)
          t.blend_s = pos(plan.blend_s,b.id);
        if (!t.reverse && !anchors.has(shot.rig)) anchors.set(shot.rig,b.id);
        if (shot.from !== shot.to) b._motionLength = shot.duration_s;
        if (silent) b.bridge = {rig:shot.rig, from:shot.from, to:shot.to};
        else delete b.visual.shot;
        pose = shot.to;
        last = t.reverse ? start : end;
        before = b.id;
        return b;
      }
      function bridges(next, want) {
        return route(pose,want).map((edge,i) => place({
          id:'~bridge-' + before + '-' + next + '-' + i, timing:{}
        },edge,true));
      }
      for (const sc of s.scenes) {
        if (!sc.beats?.length) throw Error(sc.id + ': empty scene');
        let heldFrame;
        sc.beats = sc.beats.flatMap(b => {
          for (const [name, hit] of Object.entries(b.hits || {})) {
            if (!Object.hasOwn(plan.pulses || {},name)) throw Error(b.id + ': unknown pulse ' + name);
            (events[name] ||= []).push({...hit,beat:b.id});
          }
          delete b.hits;
          // A contact shadow shares its object's local displacement. Resolve
          // once, leaving a single authored set of keys on the primary node.
          const changes = b.visual?.adjust;
          if (changes) for (const [id,props] of Object.entries(changes)) {
            const links = [...(plan.attachments?.[id] || []),
              ...(b.visual.nodes || []).filter(n=>n.relative_to===id).map(n=>n.id)];
            for (const link of links) {
              if (link===id || !link || Object.hasOwn(Object.prototype,link))
                throw Error(b.id + ': invalid attachment ' + link);
              for (const k of ['x','y','opacity']) if (Object.hasOwn(props,k)) {
                const target = changes[link] ??= {};
                if (Object.hasOwn(target,k)) throw Error(b.id + ': conflicting attachment ' + link);
                target[k] = props[k];
              }
            }
          }
          const shot = b.visual?.shot;
          if (!shot) {
            // A plain silent insert inside a shot holds its last visible sample.
            // An authored drawing, an explicit source or a new scene starts fresh.
            const tm = b.timing;
            if (plan.hold_previous && heldFrame != null && tm && 'hold_s' in tm &&
                !b.visual && !b.clips?.length && Object.keys(tm).every(k =>
                  ['hold_s','pause_after_s'].includes(k))) {
              tm.src = [heldFrame,heldFrame];
              tm.dur_s = pos(tm.hold_s,b.id);
              delete tm.hold_s;
            } else heldFrame = null;
            return [b];
          }
          const group = [...bridges(b.id,shot.from),place(b,shot,false)];
          heldFrame = round(last + (shot.reverse ? 1 : -1) * Math.min(1e-6,shot.duration_s));
          return group;
        });
      }
      if (mount === units.at(-1) && plan.exit) {
        const tail = bridges('exit',plan.exit);
        if (tail.length) {
          hold(s.scenes.at(-1).beats.at(-1),mount.hold_after_s);
          delete mount.hold_after_s;
          s.scenes.push({id:'~exit-' + s.unit.id,beats:tail});
        }
      }
      // Unit washes follow the actual motion, even when the narrator is cut.
      function anchor(v) {
        if (Array.isArray(v) && typeof v[0] === 'string' && v[0].startsWith('@motion/')) {
          const name = v[0].slice(8);
          if (!Object.hasOwn(rigs,name)) throw Error('unknown motion ' + name);
          return anchors.has(name) ? ['@' + anchors.get(name),...v.slice(1)] : 0;
        }
        if (v && typeof v === 'object') for (const k of Object.keys(v)) v[k] = anchor(v[k]);
        return v;
      }
      if (s.unit.visual) anchor(s.unit.visual);
    }
    for (const [name, pulse] of Object.entries(plan.pulses || {})) {
      if (name === '__proto__' || Object.hasOwn(spec.signals ||= {},name)) throw Error('duplicate pulse ' + name);
      spec.signals[name] = {...pulse,at:events[name] || []};
    }
    delete spec.stage_plan;
  }

  function composeUnits(spec) {
    if (!spec.composition) return spec;
    const {version, units} = spec.composition;
    if (version !== 1 || !Array.isArray(units)) throw Error('unsupported composition');
    const prefix = {units: [], scenes: [], beats: [], audio: []}, slots = new Map();
    const seen = new Map(Object.keys(prefix).map(k => [k, new Set((spec[k] || []).map(r => r.id))]));
    const add = (kind, item) => {
      if (!item.id || seen.get(kind).has(item.id)) throw Error(kind + ': missing or duplicate ID ' + item.id);
      seen.get(kind).add(item.id);
      prefix[kind].push(item);
    };
    const merge = (kind, values) => {
      for (const [name, value] of Object.entries(values || {})) {
        const map = spec[kind] ||= {};
        if (Object.hasOwn(map, name) || name === '__proto__') throw Error(kind + ': duplicate or invalid key ' + name);
        map[name] = value;
      }
    };
    const seconds = n => {
      if (!Number.isFinite(n)) throw Error('composition: expected finite seconds, got ' + n);
      return Math.round(n * 1e9) / 1e9;
    };
    const hold = (b, t = 0) => {
      if (seconds(t) < 0) throw Error(b.id + ': negative hold');
      if (t) b.timing.pause_after_s = seconds((b.timing.pause_after_s ?? 0) + t);
    };
    function takeOnsets(b, c, w) {
      if (!('take_offsets_s' in w)) return;
      const offsets = w.take_offsets_s, voices = c.voices || {};
      delete w.take_offsets_s;
      if (!offsets || typeof offsets !== 'object' || Array.isArray(offsets))
        throw Error(w.id + ': expected offsets by asset');
      const asset = v => typeof v === 'string' ? v : v?.asset;
      for (const [id, dt] of Object.entries(offsets)) {
        if (!Object.values(voices).some(v => asset(v) === id) || seconds(dt) < 0)
          throw Error(w.id + ': invalid offset for ' + id);
      }
      for (const [mode, cfg] of Object.entries(spec.voice_modes?.modes || {})) {
        const take = voices[(cfg.order || Object.keys(cfg)).find(k => voices[k])];
        const id = asset(take);
        if (!id || !Object.hasOwn(offsets, id)) continue;
        const a = spec.assets?.[id], trim = take.sourceStart ?? c.sourceStart ?? 0;
        if (!a?.speech_s) throw Error(w.id + ': missing speech bounds for ' + id);
        const pos = a.speech_s[0] + offsets[id];
        if (pos < trim || pos >= Math.min(a.speech_s[1], trim + (take.len ?? (a.dur_s - trim))))
          throw Error(w.id + ': outside ' + id + ' speech window');
        const table = spec._voice_onsets ||= Object.create(null);
        const selected = table[mode] ||= Object.create(null);
        (selected[b.id] ||= Object.create(null))[w.id] = seconds(c.at + offsets[id]);
      }
    }
    // The default voice owns the common edit. Changing playback mode alone
    // must not move the camera or the joins. tail_s is signed for audio overlaps.
    function followSpeech(b, clips) {
      const tm = b.timing, rule = tm.follow;
      const kinds = ['hold_s', 'dur_s', 'follow', 'lead_s'].filter(k => k in tm);
      if (kinds.length > 1 || (tm.src && ('hold_s' in tm || 'lead_s' in tm)))
        throw Error(b.id + ': conflicting duration rules');
      if ('src' in tm && (!Array.isArray(tm.src) || tm.src.length !== 2 ||
          !tm.src.every(Number.isFinite) || tm.src[0] < 0 || tm.src[1] < tm.src[0] ||
          (tm.src[0] === tm.src[1] && !rule && !('dur_s' in tm))))
        throw Error(b.id + ': invalid picture source interval');
      if ('lead_s' in tm && seconds(tm.lead_s) < 0) throw Error(b.id + ': negative lead');
      if (tm.pause_after_s !== undefined && seconds(tm.pause_after_s) < 0)
        throw Error(b.id + ': negative pause');
      if (!('follow' in tm)) return;
      if (!rule?.clip_id) throw Error(b.id + ': missing timing clip');
      const c = clips.find(x => x.id === rule.clip_id);
      if (!c) throw Error(b.id + ': unknown timing clip ' + rule.clip_id);
      let take = c;
      if (c.voices != null) {
        const vm = spec.voice_modes, order = vm.modes[vm.default].order;
        take = c.voices[order.find(k => c.voices[k])];
        if (!take) throw Error(c.id + ': no default take');
        if (typeof take === 'string') take = {asset: take};
      }
      const a = spec.assets[take.asset];
      if (!a || !a.speech_s) throw Error(c.id + ': missing speech bounds in ' + take.asset);
      const [on, off] = a.speech_s, trim = take.sourceStart ?? c.sourceStart ?? 0;
      const len = take.len ?? (a.dur_s - trim);
      for (const t of [on, off, trim, len, a.dur_s, c.at, rule.tail_s]) seconds(t);
      if (trim < 0 || len <= 0 || trim + len > a.dur_s + 0.0001)
        throw Error(c.id + ': invalid narration trim');
      const d = seconds(c.at + Math.min(off, trim + len) - on + rule.tail_s);
      if (d <= 0) throw Error(b.id + ': nonpositive audio-derived duration');
      delete tm.follow;
      if (!tm.src || tm.src[0] === tm.src[1] || Math.abs(d - (tm.src[1] - tm.src[0])) > 1e-8) tm.dur_s = d;
      else delete tm.dur_s;
    }
    // Resolve marker offsets inside their scene. Sequence will add beat.start
    // and subtract scene.start exactly once. Plain beat and end anchors pass through.
    const key = (...parts) => JSON.stringify(parts);
    function bind(v, clocks) {
      if (Array.isArray(v)) {
        const [ref, cue] = v;
        if (v.length === 2 && typeof ref === 'string' && ref.startsWith('@') &&
            cue && typeof cue === 'object' && !Array.isArray(cue)) {
          const kinds = ['word_id', 'clip_id'].filter(k => k in cue);
          if (kinds[0] === 'word_id' && trimmedWords.has(key(ref.slice(1),cue.word_id)))
            throw Error(ref + ': ' + cue.word_id + ' outside narration trim');
          const t = clocks.get(key(ref.slice(1), kinds[0], cue[kinds[0]]));
          if (kinds.length !== 1 || t == null) throw Error(ref + ': unknown scene anchor ' + JSON.stringify(cue));
          const offset = cue.offset_s ?? 0;
          seconds(offset);
          return [ref, seconds(t + offset)];
        }
        return v.map(x => bind(x, clocks));
      }
      if (v && typeof v === 'object') for (const k of Object.keys(v)) v[k] = bind(v[k], clocks);
      return v;
    }
    function checkSignals(id, signals, clocks, localBeat) {
      for (const [name, signal] of Object.entries(signals || {})) {
        if (signal.type !== 'pulse') continue;
        for (const a of [].concat(signal.at)) {
          if (a && typeof a === 'object' && !Array.isArray(a)) {
            if ((localBeat && a.beat !== id) || !clocks.has(key(a.beat, 'word_id', a.word_id)))
              throw Error(id + ': invalid word in signal ' + name);
            if ('offset_s' in a) seconds(a.offset_s);
          }
        }
      }
    }
    // A carry or join belongs to its container and follows its current children.
    function boundaries(v, first, last, beats) {
      if (v === (beats ? '@scene_end' : '@unit_end')) return ['@' + last, 'beat_end'];
      if (beats && v === '@scene_start') return ['@' + first, 0];
      if (v === (beats ? '@scene_first' : '@unit_first')) return '@' + first;
      if (v === (beats ? '@scene_last' : '@unit_last')) return '@' + last;
      if (!v || typeof v !== 'object') return v;
      if (beats && '$joins' in v) {
        if (!Array.isArray(v.$joins) || !v.$joins.length || !Array.isArray(v.initial || []))
          throw Error('expected join keys');
        let previous = -Infinity;
        for (const [dt] of v.$joins) {
          if (seconds(dt) < previous) throw Error('unordered join offsets');
          previous = dt;
        }
        return (v.initial || []).concat(beats.slice(1).flatMap(b =>
          v.$joins.map(([dt, ...args]) => [['@' + b.id, dt], ...args])));
      }
      for (const k of Object.keys(v)) v[k] = boundaries(v[k], first, last, beats);
      return v;
    }
    // A transcript can preserve an original onset outside the trimmed take.
    // Such a marker cannot drive a pulse or scene key for a word the viewer won't hear.
    const trimmedWords = new Set();
    function checkMarkers(beat, clip) {
      if (!clip.markers?.length || !clip.voices || spec.sequence?.speech_policy !== 'sequential') return;
      const vm = spec.voice_modes, order = vm?.modes?.[vm.default]?.order || [];
      let take = clip.voices[order.find(k => clip.voices[k])];
      if (typeof take === 'string') take = {asset:take};
      const asset = spec.assets?.[take?.asset];
      if (!asset?.speech_s) throw Error(clip.id + ': missing default recording for markers');
      const trim = take.sourceStart ?? clip.sourceStart ?? 0;
      const end = trim + (take.len ?? asset.dur_s - trim);
      let prev = -Infinity;
      for (const w of clip.markers) {
        const at = seconds(asset.speech_s[0] + seconds(w.offset_s));
        // Allow half a millisecond for inherited rounded transcript onsets.
        if (at < -0.0005 || at >= asset.dur_s || at < prev)
          throw Error(clip.id + '/' + w.id + ': invalid marker position in recording');
        if (at < trim - 0.0005 || at >= end) trimmedWords.add(key(beat.id,w.id));
        prev = at;
      }
    }
    const resources = spec.stage_plan?.resources || [];
    prepareShots(spec,hold);
    const rigIds = new Set();
    for (const r of resources) {
      if (!r.id || rigIds.has(r.id)) throw Error('duplicate or unnamed stage ' + r.id);
      rigIds.add(r.id);
      for (const k of ['assets','signals','tracks','cues','spaces']) merge(k, r[k]);
      for (const [name,nodes] of Object.entries(r.nodes || {})) slots.set(key(r.id,name),nodes);
    }
    // Collect declarations before consumers, including shared media in later units.
    for (const {source: s} of units) {
      add('units', s.unit);
      for (const k of ['assets','signals','tracks','cues','spaces']) merge(k, s[k]);
      for (const [name, nodes] of Object.entries(s.nodes || {})) {
        const id = key(s.unit.id,name);
        if (slots.has(id)) throw Error('duplicate slot ' + id);
        slots.set(id,nodes);
      }
    }
    for (const {source: s, hold_after_s} of units) {
      if (!s.scenes?.length) throw Error(s.unit.id + ': empty unit');
      for (const sc of s.scenes) {
        add('scenes', sc);
        sc.unit = s.unit.id;
        merge('signals', sc.signals);
        const beats = sc.beats, clocks = new Map();
        if (!beats?.length) throw Error(sc.id + ': empty scene');
        for (const b of beats) {
          add('beats', b);
          b.unit = s.unit.id;
          b.scene_id = sc.id;
          // A beat-local overlay may share its sibling's origin, e.g. a label and its glow.
          const nodes = b.visual?.nodes || [];
          for (const n of nodes) if (n.relative_to !== undefined) {
            const targets = nodes.filter(p => p.id === n.relative_to);
            const origin = targets[0];
            if (targets.length !== 1 || origin.relative_to !== undefined ||
                ![origin,n].every(p => Array.isArray(p.box) && p.box.length === 4 && p.box.every(Number.isFinite)) ||
                nodes.some(p => p.relative_to === n.id))
              throw Error(b.id + ': invalid local box anchor ' + n.relative_to);
            for (const i of [0,1]) n.box[i] += origin.box[i];
            delete n.relative_to;
          }
          const words = [], clips = b.clips || [];
          for (const c of clips) {
            add('audio', c);
            if ('len' in c && Object.values(c.voices || {}).some(take => take && take.len === undefined))
              throw Error(c.id + ': trimmed voice needs a length per take');
            if (c.at !== undefined) seconds(c.at);
            c.beat = b.id;
            clocks.set(key(b.id, 'clip_id', c.id), c.at);
            checkMarkers(b,c);
            for (const w of c.markers || []) {
              const k = key(b.id, 'word_id', w.id);
              if (!w.id || clocks.has(k)) throw Error(b.id + ': missing or duplicate word ' + w.id);
              seconds(w.offset_s);
              w.onset_s = seconds(c.at + w.offset_s);
              takeOnsets(b, c, w);
              clocks.set(k, w.onset_s);
              delete w.offset_s;
              words.push(w);
            }
            delete c.markers;
          }
          if (words.length) b.words = words;
          followSpeech(b, clips);
          if (b._motionLength && b.timing.dur_s < b._motionLength - 1e-8)
            throw Error(b.id + ': motion cut short. Keep the travel or choose another route.');
          delete b._motionLength;
          delete b.clips;
          checkSignals(b.id, b.signals, clocks, true);
          merge('signals', b.signals);
          delete b.signals;
        }
        checkSignals(sc.id, sc.signals, clocks, false);
        delete sc.signals;
        if (sc.visual) sc.visual = bind(boundaries(sc.visual, beats[0].id, beats.at(-1).id, beats), clocks);
        hold(beats.at(-1), sc.hold_after_s);
        delete sc.hold_after_s;
        sc.beats = [beats[0].id, beats.at(-1).id];
      }
      hold(prefix.beats.at(-1), hold_after_s);
      s.unit.beats = [s.scenes[0].beats[0], s.scenes.at(-1).beats[1]];
      if (s.unit.visual) boundaries(s.unit.visual, ...s.unit.beats);
    }
    // Keep original draw order for layers embedded in a continuous stage.
    const mounted = new Set();
    function mount(node) {
      if (!node?.children) return;
      node.children = node.children.flatMap(child => {
        if (!child.$slot) { mount(child); return [child]; }
        const id = JSON.stringify(child.$slot), nodes = slots.get(id);
        if (!Array.isArray(child.$slot) || child.$slot.length !== 2 || mounted.has(id))
          throw Error('invalid or repeated slot ' + id);
        mounted.add(id);
        if (child.optional === true && !seen.get('units').has(child.$slot[0])) return [];
        if (!Array.isArray(nodes)) throw Error('unknown or repeated slot ' + id);
        slots.delete(id);
        return nodes;
      });
    }
    mount(spec.root);
    // Preserve the base artwork when an explicitly optional beat effect is removed.
    function checkStage(node) {
      if (!node || typeof node !== 'object') return;
      if (Array.isArray(node.add)) node.add = node.add.filter(a => {
        if (!a || typeof a !== 'object') return true;
        if ((a.requires_beat && !seen.get('beats').has(a.requires_beat)) ||
            (a.requires_scene && !seen.get('scenes').has(a.requires_scene))) return false;
        delete a.requires_beat;
        delete a.requires_scene;
        return true;
      });
      for (const [name, track] of Object.entries(node.tracks || {})) {
        if (Array.isArray(track) && track.every(x => Array.isArray(x) && Number.isFinite(x[0])) &&
            track.some((key,i) => i && key[0] < track[i-1][0]))
          throw Error(node.id + ': descending ' + name + ' times');
      }
      if (typeof node.signal === 'string' && !Object.hasOwn(spec.signals || {}, node.signal))
        throw Error('dangling stage signal ' + node.signal);
      if (typeof node.asset === 'string' && !Object.hasOwn(spec.assets || {}, node.asset))
        throw Error('dangling stage asset ' + node.asset);
      for (const v of Object.values(node)) checkStage(v);
    }
    checkStage(spec.root);
    const modified = prefix.beats.filter(b => b.visual?.adjust);
    if (modified.length) {
      const byId = new Map();
      function index(node) {
        if (node?.id) byId.set(node.id,byId.has(node.id) ? null : node);
        for (const c of node?.children || []) index(c);
      }
      index(spec.root);
      for (const rows of [prefix.units,prefix.scenes,prefix.beats])
        for (const row of rows) for (const node of row.visual?.nodes || []) index(node);
      for (const beat of modified) for (const [id, props] of Object.entries(beat.visual.adjust)) {
        const node = byId.get(id);
        if (!node) throw Error(beat.id + ': unknown or ambiguous stage target ' + id);
        for (const [k,value] of Object.entries(props)) {
          if (k === 'asset') {
            if (node.type !== 'image' || node.frames || !Object.hasOwn(spec.assets,value))
              throw Error(beat.id + ': invalid replacement for ' + id);
            continue;
          }
          const valid = v => Number.isFinite(v) && (k !== 'opacity' || (v >= 0 && v <= 1)) && (k !== 'scale' || v > 0);
          if (!['x','y','scale','angle','opacity'].includes(k) || !(valid(value) ||
              (Array.isArray(value) && value.length && value.every((a,i) => Array.isArray(a) &&
                Number.isFinite(a[0]) && a[0] >= 0 && (!i || a[0] > value[i-1][0]) && valid(a[1])))))
            throw Error(beat.id + ': invalid local ' + k + ' on ' + id);
        }
      }
    }
    if (trimmedWords.size) for (const [name,signal] of Object.entries(spec.signals || {})) {
      if (signal?.type !== 'pulse') continue;
      for (const ref of [].concat(signal.at)) if (ref && trimmedWords.has(key(ref.beat,ref.word_id)))
        throw Error('pulse ' + name + ': ' + ref.word_id + ' outside narration trim');
    }
    if (slots.size) throw Error('unused slots: ' + [...slots.keys()].join(', '));
    for (const k of Object.keys(prefix)) spec[k] = prefix[k].concat(spec[k] || []);
    delete spec.composition;
    return spec;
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
      if (!refs.size) {
        const authored = spec.composition?.units?.length;
        const film = resolveSequence(applyAB(resolveObjects(composeUnits(spec))));
        if (authored) {
          for (const layer of film._layers) {
            for (const n of layer.nodes) {
              for (const keys of Object.values(n.tracks || {})) {
                if (!Array.isArray(keys) || !keys.every(Array.isArray)) continue;
                for (let j = 1; j < keys.length; j++)
                  if (keys[j][0] < keys[j-1][0]) throw Error(n.id + ': descending animation times');
              }
            }
          }
        }
        return film;
      }
      if (round > 16) throw Error('includes nested too deep (a loop?)');
      await Promise.all([...new Set([...refs].map(fileOf))].filter(u => !files.has(u)).map(async u => files.set(u, await get(u))));
      spec = expand(spec);
    }
  }

  // ---- variants (see header and VARIANTS.md): A/B versions of one stretch on a viewer timeline ----
  function variantGroups(spec) {
    return Object.entries(Array.isArray(spec.variants) ? {} : (spec.variants || {})).filter(([k, g]) => k[0] !== '_' && g && !g.dormant && Array.isArray(g.options))
      .map(([id, g]) => Object.assign({ id }, g)).sort((a, b) => a.fork - b.fork);
  }
  function variantPick(g, choices) {
    const ids = g.options.map(o => o.id), c = choices && choices[g.id];
    return ids.includes(c) ? c : (g.decided && ids.includes(g.decided) ? g.decided : g.default);
  }
  function variantPlan(spec, choices) {
    const segs = [], pick = {}; let sh = 0;
    for (const g of variantGroups(spec)) {
      const id = variantPick(g, choices), o = g.options.find(x => x.id === id) || g.options[0]; pick[g.id] = o.id;
      const Lb = g.rejoin - g.fork;
      if (o.inline) { segs.push({ g, o, inline: true, b0: g.fork, b1: g.rejoin, v0: g.fork + sh, v1: g.rejoin + sh, L: Lb, Lb }); continue; }
      segs.push({ g, o, b0: g.fork, b1: g.rejoin, v0: g.fork + sh, v1: g.fork + sh + o.length, L: o.length, Lb, own: o.picture !== 'base' });
      sh += o.length - Lb;
    }
    const act = segs.filter(s => !s.inline);
    const shiftAt = t => act.reduce((d, s) => t >= s.b1 - 1e-9 ? d + s.L - s.Lb : d, 0);       // scene t at/after rejoins
    const toBase = v => { let d = 0; for (const s of act) { if (v < s.v0) break;
      if (v < s.v1) return s.own ? s.b0 : s.b0 + (v - s.v0) * s.Lb / s.L; d += s.L - s.Lb; } return v - d; };
    const toViewer = t => { for (const s of act) if (t >= s.b0 && t < s.b1) return s.v0 + (t - s.b0) * s.L / s.Lb; return t + shiftAt(t); };
    return { segs, act, pick, shift: sh, toBase, toViewer, shiftAt };
  }
  function variantView(spec, P) {
    if (!P.act.length) return spec;                     // all inline: the scene itself, untouched
    const inWin = t => P.act.some(s => t >= s.b0 - 1e-6 && t < s.b1 - 1e-6), mv = P.toViewer;
    const clip = (c, f) => { const o = Object.assign({}, c, { time: c.time.map(f) });
      if (c.gainKeys) o.gainKeys = c.gainKeys.map(([t, g]) => [f(t), g]);
      if (c.voices) { o.voices = {}; for (const [k, v] of Object.entries(c.voices)) o.voices[k] = v && typeof v === 'object' && v.time ? Object.assign({}, v, { time: v.time.map(f) }) : v; }
      return o; };
    const beats = [];
    for (const b of spec.beats || []) {
      if (!('start' in b)) { beats.push(b); continue; }
      if (inWin(b.start)) continue;                     // owned by the inline option of an active group
      beats.push(Object.assign({}, b, { start: mv(b.start), end: mv(b.end) }));
    }
    for (const s of P.act) for (const b of s.o.beats || []) beats.push(Object.assign({}, b, { start: b.start + s.v0, end: b.end + s.v0, variant: s.g.id + ':' + s.o.id }));
    beats.sort((p, q) => ('start' in p ? p.start : -1) - ('start' in q ? q.start : -1));
    const audio = [];
    for (const c of spec.audio || []) { if (inWin((c.time[0] + c.time[1]) / 2)) continue; audio.push(clip(c, mv)); }
    for (const s of P.act) for (const c of s.o.audio || []) audio.push(clip(c, t => t + s.v0));
    let music = spec.music;
    if (music && music.edits && music.grid) {           // later edits move with the film; a segment spanning a changed
      const E0 = music.edits, E = E0.map(e => Object.assign({}, e, { at: e.at + P.shiftAt(e.at) }));   // stretch keeps meeting
      for (let k = 0; k + 1 < E.length; k++) { const d = (E[k + 1].at - E[k].at) - (E0[k + 1].at - E0[k].at);   // the next one
        if (Math.abs(d) > 1e-6) E[k].bars = [E[k].bars[0], E[k].bars[1] + d / music.grid.bar_s]; }      // (fractional bar: viewer only)
      music = Object.assign({}, music, { edits: E });
      if (music.fadeOut) music.fadeOut = Object.assign({}, music.fadeOut, { at: mv(music.fadeOut.at) });
    }
    const integ = spec.integration && typeof spec.integration.playUntil === 'number'
      ? Object.assign({}, spec.integration, { playUntil: mv(spec.integration.playUntil) }) : spec.integration;
    return Object.assign({}, spec, { duration: spec.duration + P.shift, beats, audio, music, integration: integ });
  }
  function parseAlt(q) {                                // "group:option,group2:option" (URL ?alt=) -> {group: option}
    const o = {}; for (const p of String(q || '').split(',')) { const i = p.indexOf(':'); if (i > 0) o[p.slice(0, i).trim()] = p.slice(i + 1).trim(); }
    return o;
  }
  const formatAlt = c => Object.entries(c || {}).map(([g, o]) => g + ':' + o).join(',');

  async function load(sceneUrl, stage, opt = {}) {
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
    const scene = new Scene(spec, new URL(sceneUrl, location.href), stage, opt.voice);
    scene.abSel = {};
    if (gradeKeys) gradeKeys = gradeKeys.map(([t, m, e]) => [scene.time(t), m, e]);
    const grade = t => {
      if (!gradeCM) return;
      const vals = gradeKeys[0][1].map((_, i) => sample(gradeKeys.map(([kt, m, e]) => [kt, m[i], e]), t, 0));
      gradeCM.setAttribute('values', vals.map(v => v.toFixed(6)).join(' '));
    };
    const draw = await scene.build(spec.root, host);
    const rootEl = host.lastChild;
    const seqBeats = spec.sequence && spec.sequence._beats;
    const bridges = new Set((spec.beats || []).filter(b => b.bridge).map(b => b.id));
    const layerDraws = [];
    for (const L of spec._layers || []) {
      const d = await scene.build({ id: 'layer-' + (L.beat || L.scene || L.unit), children: L.nodes }, host);
      layerDraws.push({ draw: d, el: host.lastChild, S: L.S, dur: L.dur });
    }
    // variant containers: built lazily, only when an option is actually chosen and on screen, on its own
    // clock (hidden unless chosen). Building every A/B option at load makes the default film fail on an
    // unchosen option's missing asset (row 60164: alt captions absent from the capture tree).
    const optDraws = [];
    for (const g of variantGroups(spec)) for (const o of g.options) if (!o.inline)
      optDraws.push({ g: g.id, o: o.id, build: () => scene.build({ id: 'variant-' + g.id + '-' + o.id, type: 'group', time: [0, o.length], children: o._nodes || o.nodes || [] }, host) });
    const fps = spec.fps || 30;
    let P = variantPlan(spec, opt.alt), view = variantView(spec, P);
    // A beat can art-direct one instance of a shared prop. Restore its inline
    // values even on a backward seek or a jump out of an inactive subtree.
    const directions = new Map();
    for (const b of spec.beats || []) if (b.visual?.adjust) directions.set(b.id,b.visual.adjust);
    function resetProps(owner) {
      for (const undo of owner.propReset || []) undo();
      owner.propReset = [];
    }
    async function adjust(owner, entry, t) {
      const changes = entry && directions.get(entry.id);
      if (!changes) return;
      for (const [id, props] of Object.entries(changes)) {
        const el = owner.byId.get(id);
        if (!el) throw Error(entry.id + ': no element ' + id);
        const style = el.style;
        const prev = {translate:style.translate, scale:style.scale, rotate:style.rotate, opacity:style.opacity};
        owner.propReset.push(() => Object.assign(style,prev));
        const value = (k,d) => typeof props[k] === 'number' ? props[k] : sample(props[k],t-entry.S,d);
        const x = value('x',0), y = value('y',0), scale = value('scale',1);
        const angle = value('angle',0), alpha = value('opacity',1);
        // Identity transforms can create a new compositing layer. Leave the
        // original styles completely untouched outside a local interval.
        if (x || y) style.translate = x + 'px ' + y + 'px';
        if (scale !== 1) style.scale = String(scale);
        if (angle) style.rotate = angle + 'deg';
        if (alpha !== 1) style.opacity = String(alpha * Number(prev.opacity || 1));
        if (props.asset) {
          const img = el.querySelector(':scope > img'), replacement = await owner.image(props.asset);
          const old = img.src;
          if (old !== replacement.src) {
            img.src = replacement.src;
            await img.decode();
            owner.propReset.push(() => { img.src = old; });
          }
        }
      }
    }
    // Dissolve only across discontinuities introduced by the edit. Evaluate
    // the outgoing scene at its own last instant even on a cold seek. No frame
    // capture, prior playback state, or extra length on the voice/music clock.
    // Both sets of props must project through ONE interpolated view. Fading
    // two independently aimed cameras produces double labels during a move.
    function joinTime(entry,source,t) {
      if (!entry?.blend_s || source === null) return null;
      const u = (t-entry.S) / Math.min(entry.dur,entry.blend_s);
      if (u >= 1) return null;
      const prior = contentTime(seqBeats,entry.S-1e-6);
      return prior === null ? null : prior + (source-prior)*u*u*(3-2*u);
    }
    // Titles on independent planes leave before the new labels arrive.
    function titleFade(owner, value) {
      for (const id of spec.sequence.join_titles || []) {
        const el = owner.byId.get(id);
        if (!el) continue;
        const old = el.style.opacity;
        owner.propReset.push(() => { el.style.opacity = old; });
        el.style.opacity = String(Number(old || 1)*value);
      }
    }
    let outgoing;
    async function prepareDissolve() {
      if (seqBeats?.some(e => e.blend_s)) {
        const el = document.createElement('div');
        Object.assign(el.style,{display:'none',position:'absolute',inset:'0',pointerEvents:'none',background:spec.background || '#000'});
        host.append(el);
        const other = new Scene(spec,scene.base,stage);
        other.signals = scene.signals;
        other.images = scene.images;
        other.gradeCount = scene.gradeCount || 0;
        other.markCount = scene.markCount || 0;
        other.abSel = scene.abSel;
        const root = await other.build(spec.root,el), picture = el.lastChild, layers = [];
        for (const l of spec._layers || []) {
          const draw = await other.build({children:l.nodes},el);
          layers.push({draw,el:el.lastChild,S:l.S,dur:l.dur});
        }
        outgoing = {el,other,root,picture,layers};
      }
    }
    await prepareDissolve();
    async function dissolve(entry,t) {
      const span = entry && Math.min(entry.blend_s || 0,entry.dur);
      if (!span || t >= entry.S + span) {
        if (outgoing) outgoing.el.style.display = 'none';
        return;
      }
      const {el,other,root,picture,layers} = outgoing;
      const at = entry.S - 1e-6, previous = seqBeats.findLast(e => e.S <= at);
      const source = contentTime(seqBeats,at);
      other.now = source ?? at;
      other.joinTime = scene.joinTime;
      other.silent = previous && bridges.has(previous.id);
      other.post = []; other.geom = {};
      resetProps(other);
      el.style.display = '';
      picture.style.display = source === null ? 'none' : '';
      if (source !== null) await root(source);
      for (const l of layers) {
        const on = at >= l.S && at < Math.round((l.S+l.dur)*1e6)/1e6;
        l.el.style.display = on ? '' : 'none';
        if (on) await l.draw(at-l.S);
      }
      await adjust(other,previous,at);
      for (const f of other.post) f();
      const u = Math.max(0,(t-entry.S)/span);
      const ease = x => x*x*(3-2*x);
      titleFade(other,1-ease(clamp01(u*3)));
      titleFade(scene,ease(clamp01(u*3-2)));
      el.style.opacity = String(1-ease(u));
    }
    let paintedAt;
    const film = {
      get spec() { return view; }, base: spec, fps, get frames() { return Math.round(view.duration * fps); },
      // A/B: groups on the viewer timeline (fork/rejoin in viewer seconds) and the current pick
      variants() { return P.segs.map(s => ({ id: s.g.id, scope: s.g.scope || 'beat', unit: s.g.unit || null, fork: s.v0, rejoin: s.v1, pick: s.o.id, decided: s.g.decided || null, default: s.g.default,
        forkBeat: s.g.fork_beat, rejoinBeat: s.g.rejoin_beat, options: s.g.options.map(o => ({ id: o.id, label: o.label || o.id, inline: !!o.inline })) })); },
      choices() { return Object.assign({}, P.pick); },
      // A/B regions (applyAB; AB_REGIONS.md): base-time regions + viewer-time start/end; set(id,'A'|'B') applies on the next renderTime
      ab: (() => { const R = abRegions(spec); return { base: R, get regions() { return R.map(r => Object.assign({}, r, { start: P.toViewer(r.start), end: P.toViewer(r.end) })); },
        get: id => scene.abSel[id] || 'A', set: (id, side) => { scene.abSel[id] = side === 'B' ? 'B' : 'A'; } }; })(),
      setVoice(mode) { scene.setVoice(mode); },
      setChoices(c) { P = variantPlan(spec, c); view = variantView(spec, P); return view; },
      toBase: v => P.toBase(v), toViewer: t => P.toViewer(t),
      async renderTime(v) {
        const t = P.act.length ? P.toBase(v) : v;
        // A large or backward seek must not reuse the previous graded
        // surface. Normal forward playback keeps its incremental paint.
        const current = seqBeats?.findLast(e => e.S <= t);
        const jumped = paintedAt != null && (v < paintedAt || v - paintedAt > 2 / fps + 1e-6);
        if (gradeCM && (jumped || (outgoing && current?.blend_s && t < current.S + current.blend_s)))
          invalidatePaint(host);
        paintedAt = v;
        scene.post = []; scene.geom = {};
        if (seqBeats) {
          resetProps(scene);
          const C = contentTime(seqBeats, t);
          scene.silent = current && bridges.has(current.id);
          scene.joinTime = joinTime(current,C,t);
          scene.now = C === null ? t : C;
          grade(C === null ? t : C);
          rootEl.style.display = C === null ? 'none' : '';
          if (C !== null) await draw(C);
          for (const L of layerDraws) {
            const underOwn = P.act.some(s => s.own && L.S < s.b1 - 1e-6 && L.S + L.dur > s.b0 + 1e-6);
            const on = !underOwn && t >= L.S && t < Math.round((L.S+L.dur)*1e6)/1e6;
            L.el.style.display = on ? '' : 'none';
            if (on) await L.draw(t - L.S);
          }
          await adjust(scene,current,t);
          await dissolve(current,t);
        } else { scene.now = t; grade(t); await draw(t); }
        for (const d of optDraws) { const s = P.act.find(x => x.g.id === d.g && x.o.id === d.o && v >= x.v0 && v < x.v1);
          if (s && !d.draw) d.draw = await d.build();
          if (d.draw) { const u = s ? v - s.v0 : -1; await d.draw(u, u); } }
        for (const f of scene.post) f(); await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))); },
      async renderFrame(i) { await this.renderTime(i / fps); },
      // read-only debug export (probes): per space3d node its strokes in frame px; per anchored node its box
      async geometry(t) { await this.renderTime(t); const a = {}; for (const [id, f] of scene.anchorFns) a[id] = f(t).map(z => +z.toFixed(2)); return { t, spaces: JSON.parse(JSON.stringify(scene.geom)), anchors: a }; },
    };
    return film;
  }
  window.MuseScene = { createSampler: (spec,base,voice) => new Scene(spec,base,null,voice), voiceSignals, auditSpeech, _space3d: { Space3D, curveSamples, bundleRoads }, load, sample, mapClock, resolveIncludes, variantPlan, variantView, parseAlt, formatAlt, resolveSequence, contentTime, applyAB, abRegions };
})();
