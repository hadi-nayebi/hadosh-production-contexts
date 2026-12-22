/* World layer (v1): a WebGL 3D world drawn inside the video-agnostic compiler.
   Needs engine/vendor/three.min.js (three.js r170, MIT) and compiler.js. Nothing here knows any film:
   the camera, the city, the lights, the plates and every population of motes come from a "world" node in the JSON.

   Node {type: "world", camera, sky, fog, bloom, city, lights, plates, populations}
   - camera: {pos, target, fov, roll} tracks ([[t, value, ease], ...]).
   - city: generated from rules (block grid, era height rule along x, one documented seed for lot sizes and
     height texture, lit windows by a documented hash). Same city on every render.
   - populations: motes that obey one of three states, each with one meaning (see video.json grammar):
       flock  = an amount: boids, each mote steers by its k nearest neighbours (topological), min/max speed,
                turn limit, soft bound around a centre. No net direction.
       stream = work: laminar flow along a 3D path at constant speed; each mote keeps its own lane, lanes filled by
                a sunflower spiral (golden angle), so a stream reads as one ribbon.
       form   = a stated fact: motes take targets on a shape, arrive on critically damped springs staggered by
                distance, keep a small sway, and leave with an impulse along the shape's edge.
     A population changes state only at a phase ({at, mode, agents, order, stagger, why}).
   The simulation is deterministic: fixed 1/60 s steps from a fixed start, no random numbers, snapshots every
   second so any frame can be reached by seeking.
   2D nodes can be pinned to a 3D point (node type "pin"), placed by the same camera. */
'use strict';
(() => {
  const T = window.THREE; if (!T) throw new Error('world.js needs three.js');
  const { sample, ease, nodes } = Q;
  const DT = 1/60, SNAP = 1.0;
  const GOLD = 2.399963229728653;   // golden angle (radians)
  const clamp = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x;
  // hash: a documented, fixed function of integers (not a random draw); used only where the JSON names a seed
  const hash = (a, b = 0, c = 0) => { let h = (a*374761393 + b*668265263 + c*2147483647) | 0; h = Math.imul(h ^ (h >>> 13), 1274126177); h ^= h >>> 16; return (h >>> 0)/4294967296; };
  const col = c => new T.Color(c);
  // camera position. A pos key whose fourth field is "dolly" is reached by an orbit-dolly: the camera keeps looking at the target track,
  // its distance to the target changes geometrically (so a move from 300 m to 8 m feels the same speed all the way, the way the eye
  // judges it) and its direction around the target turns smoothly. Any other key is a straight, eased line.
  const camPos = (c, t, tg) => {   // (tg is reassigned to the pivot when the key names one)
    const K = c.pos; if (!Array.isArray(K) || !Array.isArray(K[0]) || t <= K[0][0] || t >= K[K.length-1][0]) return sample(K, t);
    let i = 1; while (i < K.length && K[i][0] < t) i++; const a = K[i-1], b = K[i];
    if (b[3] !== 'dolly') return sample(K, t);
    const pv = b[4];   // optional fixed pivot: the camera dollies around this point while the view (target) may turn on its own
    const ta = pv || sample(c.target, a[0] + 1e-6), tb = pv || sample(c.target, b[0]); if (pv) tg = pv;
    const oa = a[1].map((v, j) => v - ta[j]), ob = b[1].map((v, j) => v - tb[j]);
    const la = Math.hypot(...oa), lb = Math.hypot(...ob); const ua = oa.map(v => v/la), ub = ob.map(v => v/lb);
    const k = ease(b[2])((t - a[0])/Math.max(1e-9, b[0] - a[0])); const d = la*Math.pow(lb/la, k);
    const dot = Math.max(-1, Math.min(1, ua[0]*ub[0] + ua[1]*ub[1] + ua[2]*ub[2])), w = Math.acos(dot);
    const s0 = w < 1e-4 ? 1 - k : Math.sin((1 - k)*w)/Math.sin(w), s1 = w < 1e-4 ? k : Math.sin(k*w)/Math.sin(w);
    return tg.map((v, j) => v + d*(s0*ua[j] + s1*ub[j]));
  };

  // ---------------- shapes: target points for the form state ----------------
  const shapeCache = new Map();
  // a ball filled from its centre outward along a golden spiral (point i at radius cbrt(i/n)); r may be [rx, ry, rz] for an ellipsoid
  function fibBall(n, c, r) { const out = []; const R3 = Array.isArray(r) ? r : [r, r, r]; for (let i = 0; i < n; i++) { const y = 1 - 2*(i + 0.5)/n, rr = Math.sqrt(1 - y*y), th = i*GOLD, k = Math.cbrt((i + 0.5)/n);
    out.push([c[0] + R3[0]*k*rr*Math.cos(th), c[1] + R3[1]*k*y, c[2] + R3[2]*k*rr*Math.sin(th)]); } return out; }
  function shapePoints(s, n) {
    const key = JSON.stringify(s) + '|' + n; if (shapeCache.has(key)) return shapeCache.get(key);
    let P = [];
    const R = s.right || [1, 0, 0], U = s.up || [0, 1, 0], C = s.center || [0, 0, 0];
    if (s.kind === 'ball') P = fibBall(n, C, s.radius);
    else if (s.kind === 'spiralball') {   // filled from the centre outward: point i at radius cbrt(i/n), its direction the R2 low-discrepancy sequence on the sphere, so every first k points are an even, smaller ball
      const R3 = Array.isArray(s.radius) ? s.radius : [s.radius, s.radius, s.radius];
      for (let i = 0; i < n; i++) { const k = Math.cbrt((i + 0.5)/n), y = 1 - 2*(((i + 0.5)*0.7548776662) % 1), rr = Math.sqrt(Math.max(0, 1 - y*y)), th = 6.2831853*(((i + 0.5)*0.5698402910) % 1);   // the R2 sequence (plastic number): even in both coordinates for every prefix; the golden angle with a golden y collapses into one helix
        P.push([C[0] + R3[0]*k*rr*Math.cos(th), C[1] + R3[1]*k*y, C[2] + R3[2]*k*rr*Math.sin(th)]); } }
    else if (s.kind === 'box' && s.fill !== 'lattice' && s.fill !== 'shell') {
      // a solid box, stratified: the lattice of cells for about n points, one point per cell, moved inside its cell by a fixed integer hash of the cell
      // (up to 0.4 of a cell each way). Every region holds its share, but no rows or diagonals line up, so the camera never sees moire stripes or a starburst.
      // The hash is fixed: cell (x, y, z) always puts its point in the same place.
      const [w, h, d] = s.size; const k = Math.cbrt(n/(w*h*d)); const nx = Math.max(1, Math.round(w*k)), ny = Math.max(1, Math.round(h*k)), nz = Math.max(1, Math.round(d*k)); const D = s.depth || [0, 0, 1];
      const hh = (x, y, z, c) => { let v = (Math.imul(x + 1, 73856093) ^ Math.imul(y + 1, 19349663) ^ Math.imul(z + 1, 83492791) ^ Math.imul(c + 1, 2654435761)) >>> 0;
        v = Math.imul(v ^ (v >>> 16), 0x45d9f3b) >>> 0; v = Math.imul(v ^ (v >>> 16), 0x45d9f3b) >>> 0; return ((v ^ (v >>> 16)) >>> 0)/4294967296; };
      for (let x = 0; x < nx; x++) for (let y = 0; y < ny; y++) for (let z = 0; z < nz; z++) {
        const a = -w/2 + w*(x + 0.5 + 0.8*(hh(x, y, z, 0) - 0.5))/nx, b = -h/2 + h*(y + 0.5 + 0.8*(hh(x, y, z, 1) - 0.5))/ny, c = -d/2 + d*(z + 0.5 + 0.8*(hh(x, y, z, 2) - 0.5))/nz;
        P.push([C[0] + R[0]*a + U[0]*b + D[0]*c, C[1] + R[1]*a + U[1]*b + D[1]*c, C[2] + R[2]*a + U[2]*b + D[2]*c]); } }
    else if (s.kind === 'box') {   // an even lattice filling w x h x d (solid, fill 'lattice') or its surface (fill 'shell') with about n points
      const [w, h, d] = s.size; const k = Math.cbrt(n/(w*h*d)); const nx = Math.max(1, Math.round(w*k)), ny = Math.max(1, Math.round(h*k)), nz = Math.max(1, Math.round(d*k));
      for (let x = 0; x < nx; x++) for (let y = 0; y < ny; y++) for (let z = 0; z < nz; z++) {
        if (s.fill === 'shell' && !(x === 0 || y === 0 || z === 0 || x === nx-1 || y === ny-1 || z === nz-1)) continue;
        const a = -w/2 + w*(x + 0.5)/nx, b = -h/2 + h*(y + 0.5)/ny, c = -d/2 + d*(z + 0.5)/nz;
        P.push([C[0] + R[0]*a + U[0]*b + (s.depth || [0, 0, 1])[0]*c, C[1] + R[1]*a + U[1]*b + (s.depth || [0, 0, 1])[1]*c, C[2] + R[2]*a + U[2]*b + (s.depth || [0, 0, 1])[2]*c]); } }
    else if (s.kind === 'text') {   // glyph raster: points on a plane spanned by right and up
      const fs = 200; const cv = document.createElement('canvas'); const x = cv.getContext('2d'); x.font = `${s.weight || 700} ${fs}px ${s.family || 'sans-serif'}`;
      const tw = Math.ceil(x.measureText(s.string).width) + 20; cv.width = tw; cv.height = fs*1.4; x.font = `${s.weight || 700} ${fs}px ${s.family || 'sans-serif'}`; x.fillStyle = '#fff'; x.textBaseline = 'middle'; x.fillText(s.string, 10, cv.height/2);
      const data = x.getImageData(0, 0, cv.width, cv.height).data; let inside = 0; for (let i = 3; i < data.length; i += 4) if (data[i] > 128) inside++;
      const step = Math.max(1, Math.sqrt(inside/n)); const sc = s.height/fs;
      for (let py = step/2; py < cv.height; py += step) for (let px = step/2; px < cv.width; px += step) {
        // rows are offset by half a step (a hexagonal packing reads as an even surface, a square one as a grid)
        const qx = px + ((Math.round(py/step) % 2) ? step/2 : 0); if (qx >= cv.width) continue;
        if (data[(Math.floor(py)*cv.width + Math.floor(qx))*4 + 3] > 128) { const a = (qx - tw/2)*sc, b = -(py - cv.height/2)*sc; P.push([C[0] + R[0]*a + U[0]*b, C[1] + R[1]*a + U[1]*b, C[2] + R[2]*a + U[2]*b]); } } }
    else if (s.kind === 'line') { for (let i = 0; i < n; i++) { const u = n > 1 ? i/(n-1) : 0.5; P.push(s.from.map((v, j) => v + (s.to[j] - v)*u)); } }
    else if (s.kind === 'points') P = s.points.slice();
    shapeCache.set(key, P); return P;
  }

  // ---------------- paths (streams) ----------------
  const pathCache = new Map();
  function getPath(pts) { const key = JSON.stringify(pts); let p = pathCache.get(key); if (p) return p;
    const curve = new T.CatmullRomCurve3(pts.map(q => new T.Vector3(...q)), false, 'centripetal'); const L = curve.getLength();
    // a frame that does not twist: right = tangent x world up, up = right x tangent
    // lanes ride on parallel-transported frames (no flip where the path turns steeply), started from right = tangent x world up
    const NF = 240; const fr = curve.computeFrenetFrames(NF, false);
    { const t0 = curve.getTangentAt(0); const r0 = new T.Vector3().crossVectors(t0, new T.Vector3(0, 1, 0)); if (r0.lengthSq() < 1e-6) r0.set(1, 0, 0); r0.normalize();
      // rotate the transported frame so it starts with right = r0 (the transport keeps the twist-free property)
      const a0 = Math.atan2(fr.binormals[0].dot(r0), fr.normals[0].dot(r0)); fr.rot = a0; }
    p = {curve, L, at(u) { const uc = clamp(u); const q = curve.getPointAt(uc), tg = curve.getTangentAt(uc); const k = Math.min(NF, Math.round(uc*NF));
      const n0 = fr.normals[k], b0 = fr.binormals[k]; const c = Math.cos(fr.rot), s = Math.sin(fr.rot);
      const r = new T.Vector3().copy(n0).multiplyScalar(c).addScaledVector(b0, s).normalize(); const up = new T.Vector3().crossVectors(r, tg).normalize(); return {q, tg, r, up}; }};
    pathCache.set(key, p); return p; }

  // ---------------- population: deterministic simulation ----------------
  class Population {
    constructor(spec, film, world) {
      this.s = spec; this.film = film; this.world = world; const N = this.N = spec.count;
      this.pos = new Float32Array(N*3); this.vel = new Float32Array(N*3); this.alpha = new Float32Array(N); this.size = new Float32Array(N); this.tint = new Float32Array(N);
      this.cur = new Int16Array(N).fill(-1); this.next = new Int16Array(N).fill(-1); this.act = new Float32Array(N).fill(1e9);
      this.slot = new Float32Array(N*4);   // per-agent data for its phase: form target xyz / stream path, lane, offset
      this.slotN = new Float32Array(N*4);  // the same for the phase it will join (written when that phase starts, copied in when the mote joins it)
      this.phases = (spec.phases || []).slice().sort((a, b) => a.at - b.at);
      this.t0 = spec.t0 ?? -6; this.snaps = new Map(); this.reset();
    }
    reset() {
      const s = this.s, N = this.N, st = s.start || {kind: 'ball', center: [0, 0, 0], radius: 10};
      const P = st.kind === 'points' ? null : st.kind === 'facades' ? this.world.facadePoints(st, N) : shapePoints(Object.assign({}, st), N);
      for (let i = 0; i < N; i++) { const p = P ? P[i % P.length] : st.points[i % st.points.length]; this.pos.set(p, i*3);
        // start velocity: a slow swirl about the vertical axis through the centre (the flock starts turning, not still)
        const c = st.center || [0, 0, 0]; const dx = p[0] - c[0], dz = p[2] - c[2]; const v = st.swirl || 0; this.vel.set([-dz*v, 0, dx*v], i*3);
        this.alpha[i] = st.alpha ?? 0; this.size[i] = 1; this.tint[i] = 0; this.cur[i] = -1; this.next[i] = -1; this.act[i] = 1e9; }
      this.t = this.t0; this.pi = 0; this.snaps.clear();
    }
    snapshot() { return {t: this.t, pi: this.pi, pos: this.pos.slice(), vel: this.vel.slice(), alpha: this.alpha.slice(), size: this.size.slice(), tint: this.tint.slice(), rank: this.rank ? this.rank.slice() : null, cur: this.cur.slice(), next: this.next.slice(), act: this.act.slice(), slot: this.slot.slice(), slotN: this.slotN.slice()}; }
    restore(S) { this.t = S.t; this.pi = S.pi; this.pos.set(S.pos); this.vel.set(S.vel); this.alpha.set(S.alpha); this.size.set(S.size); this.tint.set(S.tint); if (S.rank) { if (!this.rank) this.rank = new Float32Array(this.N); this.rank.set(S.rank); } this.cur.set(S.cur); this.next.set(S.next); this.act.set(S.act); this.slot.set(S.slot); this.slotN.set(S.slotN); }
    seek(t) {
      if (t < this.t - 1e-6 || t - this.t > 4) {   // jump: the nearest snapshot at or before t, else the start
        let best = null; for (const [k, S] of this.snaps) if (k <= t + 1e-6 && (!best || k > best.t)) best = S;
        if (best && best.t > this.t0 && (t < this.t || best.t > this.t)) this.restore(best); else if (t < this.t) this.reset(); }
      while (this.t < t - 1e-6) { this.step(); const k = Math.round(this.t/SNAP)*SNAP; if (Math.abs(this.t - k) < DT/2 && !this.snaps.has(k)) this.snaps.set(k, this.snapshot()); }
    }
    // a phase starts: assign its agents, their activation order and per-agent slot
    begin(ph, idx) {
      const N = this.N, P = this.pos; let ids = [];
      // agents: [from, to) by index; {phase: id} the same motes as an earlier phase; {nearest: point, n} the n motes nearest a point now
      const A = ph.agents;
      if (!A) for (let i = 0; i < N; i++) ids.push(i);
      else if (Array.isArray(A)) for (let i = Math.round(A[0]); i < Math.min(Math.round(A[1]), N); i++) ids.push(i);
      else if (A.phase) { const q = this.phases.find(x => x.id === A.phase); ids = q && q._ids ? q._ids.slice() : []; }
      else if (A.nearest) { const c = A.nearest; const d = []; for (let i = 0; i < N; i++) { if (this.next[i] >= 0) continue; d.push([(P[i*3] - c[0])**2 + (P[i*3+1] - c[1])**2 + (P[i*3+2] - c[2])**2, i]); }
        d.sort((a, b) => a[0] - b[0]); ids = d.slice(0, A.n).map(x => x[1]); }
      ph._ids = ids; if (!ids.length) return;
      // order: who goes first. distance: nearest to a point first; axis: furthest along a direction first (an edge drains first)
      const o = ph.order || {by: 'index'}; const key = i => o.by === 'distance' ? Math.hypot(P[i*3] - o.from[0], P[i*3+1] - o.from[1], P[i*3+2] - o.from[2])
        : o.by === 'axis' ? -(P[i*3]*o.axis[0] + P[i*3+1]*o.axis[1] + P[i*3+2]*o.axis[2]) : o.by === 'reverse' ? -i : i;
      const ranked = ids.slice().sort((p, q) => key(p) - key(q)); const M = ranked.length;
      if (!this.rank) this.rank = new Float32Array(N); ph._n = M; if (ph.flock) ph._fl = Object.assign({}, this.s.flock || {}, ph.flock);
      const stp = ph.order && ph.order.steps;   // steps: leave in equal groups (a count you can see), not one by one
      ranked.forEach((i, r) => { this.next[i] = idx; this.rank[i] = r; const fr = M > 1 ? r/(M-1) : 0; this.act[i] = ph.at + (ph.stagger || 0)*(stp ? Math.min(Math.floor(fr*stp), Math.ceil(stp) - 1)/Math.max(1, Math.ceil(stp) - 1) : fr); });
      if (ph.mode === 'form' && ph.keep) { /* keep: each mote keeps the place it already holds (a change of colour, not of shape) */ }
      else if (ph.mode === 'form') {
        const pts = shapePoints(ph.shape, M); const R = ph.shape.right || [1, 0, 0], U = ph.shape.up || [0, 1, 0];
        // agents and targets are both ordered left to right (then bottom to top) along the shape's own axes, so no two paths cross sideways
        const k2 = p => (p[0]*R[0] + p[1]*R[1] + p[2]*R[2]) + 1e-3*(p[0]*U[0] + p[1]*U[1] + p[2]*U[2]);
        // match 'rank': the mote that leaves first takes the shape's first point (a ball fills from its centre out along its spiral)
        const byRank = ph.match === 'rank';
        const ag = byRank ? ranked.slice() : ids.slice().sort((p, q) => k2([P[p*3], P[p*3+1], P[p*3+2]]) - k2([P[q*3], P[q*3+1], P[q*3+2]]));
        const tg = byRank ? pts.slice() : pts.map((p, j) => [k2(p), j]).sort((p, q) => p[0] - q[0]).map(x => pts[x[1]]);
        ph._agentAt = []; ag.forEach((i, j) => { const ti = Math.min(tg.length - 1, Math.floor(j*tg.length/M)); const p = tg[ti]; this.slotN.set([p[0], p[1], p[2], j], i*4); if (ph._agentAt[ti] === undefined) ph._agentAt[ti] = i; });
      } else if (ph.mode === 'stream') {
        // each agent joins the path whose source is nearest to it, then takes the next lane and an even place in time
        const paths = ph.paths.map(pp => getPath(pp.points)); const count = paths.map(() => 0); const lanes = ph.lanes || 24;
        // share: paths take contiguous runs of motes (sorted west to east, then north to south) in proportion to their weight,
        // paths in the same west-to-east order of their sources; otherwise each mote joins the path whose source is nearest
        let shareWhich = null;
        if (ph.paths.some(pp => pp.share !== undefined)) { const ord = ph.paths.map((pp, k) => k).sort((a, b) => (ph.paths[a].points[0][0] - ph.paths[b].points[0][0]) || (ph.paths[a].points[0][2] - ph.paths[b].points[0][2]));
          const wsum = ph.paths.reduce((a, pp) => a + (pp.share ?? 1), 0); const srt = ids.slice().sort((p, q) => (P[p*3] - P[q*3]) || (P[p*3+2] - P[q*3+2]));
          shareWhich = new Map(); let j = 0, acc = 0; ord.forEach(k => { acc += (ph.paths[k].share ?? 1)/wsum; const upto = Math.round(acc*srt.length); for (; j < upto; j++) shareWhich.set(srt[j], k); }); }
        // slow: a stream runs at 'speed' and eases down to slow.speed over its last slow.last metres (work arriving); time -> length table per path
        for (const pth of paths) { const n = 400, L = pth.L; const tab = new Float32Array(n + 1); let tt = 0; tab[0] = 0;
          const v = d => { if (!ph.slow || d < L - ph.slow.last) return ph.speed; const f = (d - (L - ph.slow.last))/ph.slow.last; const e = 0.5 - 0.5*Math.cos(Math.PI*f); return ph.speed + (ph.slow.speed - ph.speed)*e; };
          for (let k = 1; k <= n; k++) { const d = L*(k - 0.5)/n; tt += (L/n)/v(d); tab[k] = tt; }
          // transit: every stream takes the same time from source to mouth (its speed profile is scaled by its length)
          let vs = v; if (ph.transit) { const f = tt/ph.transit; for (let k = 0; k <= n; k++) tab[k] /= f; tt = ph.transit; vs = d => v(d)*f; }
          pth.T = tt; pth.tab = tab; pth.v = vs;
          pth.uAt = dt => { if (dt <= 0) return dt/tt; if (dt >= tt) return 1 + (dt - tt)/tt; let lo = 0, hi = n; while (hi - lo > 1) { const m = (lo + hi) >> 1; if (tab[m] <= dt) lo = m; else hi = m; } return (lo + (dt - tab[lo])/(tab[hi] - tab[lo]))/n; }; }
        const which = shareWhich ? ids.map(i => shareWhich.get(i)) : ids.map(i => { let b = 0, bd = 1e18; paths.forEach((p, k) => { if (ph.paths[k].from !== undefined) return; const q = p.curve.getPointAt(0); const d = (q.x - P[i*3])**2 + (q.y - P[i*3+1])**2 + (q.z - P[i*3+2])**2; if (d < bd) { bd = d; b = k; } }); return ph.assign === 'index' ? ids.indexOf(i) % paths.length : b; });
        ids.forEach((i, j) => { const k = which[j]; const c = count[k]++; this.slotN.set([k, c % lanes, Math.floor(c/lanes), 0], i*4); });
        ph._count = count; ph._paths = paths;
        // activation: agents of one path enter its source evenly spaced in time over one transit (a steady flow, no gaps)
        const byPath = paths.map(() => []); ids.forEach((i, j) => byPath[which[j]].push(i));
        byPath.forEach((list, k) => { const rk = list.slice().sort((p, q) => key(p) - key(q)); const span = ph.fill ?? paths[k].T;
          rk.forEach((i, r) => { this.act[i] = ph.at + span*r/Math.max(1, rk.length); this.slotN[i*4+3] = r/Math.max(1, rk.length); }); });
      }
    }
    step() {
      const N = this.N, P = this.pos, V = this.vel, A = this.alpha, t = this.t + DT, s = this.s;
      while (this.pi < this.phases.length && this.phases[this.pi].at <= t) { this.begin(this.phases[this.pi], this.pi); this.pi++; }
      // switch agents whose activation time has come; leaving a form gives an impulse along the shape's edge
      for (let i = 0; i < N; i++) if (this.next[i] >= 0 && t >= this.act[i]) {
        const prev = this.cur[i] >= 0 ? this.phases[this.cur[i]] : null;
        if (prev && prev.mode === 'form' && prev.release) { const sh = prev.shape; const c = sh.center; const nrm = cross(sh.right || [1, 0, 0], sh.up || [0, 1, 0]);
          const d = [P[i*3] - c[0], P[i*3+1] - c[1], P[i*3+2] - c[2]]; const tg = cross(nrm, d); const l = Math.hypot(...tg) || 1;
          for (let j = 0; j < 3; j++) V[i*3+j] += tg[j]/l*prev.release; }
        this.cur[i] = this.next[i]; this.next[i] = -1;
        if (!(this.phases[this.cur[i]].mode === 'form' && this.phases[this.cur[i]].keep)) for (let j = 0; j < 4; j++) this.slot[i*4+j] = this.slotN[i*4+j];
        // a mote that joins a stream (not 'fly') starts in its own lane at the source, unseen, and fades in over the stream's edge:
        // the form it leaves loses it in place (a layer drains), no mote is seen crossing from the form to the source
        { const sp0 = this.phases[this.cur[i]]; if (sp0.mode === 'stream' && sp0.join !== 'fly') { const k = this.slot[i*4], lane = this.slot[i*4+1]; const path = sp0._paths[k]; const f = path.at(0);
          const lanes = sp0.lanes || 24; const r = sample(sp0.radius, this.t, 2)*(sp0.widthAlong ? sample(sp0.widthAlong, 0, 1) : 1); const rr = Math.sqrt((lane + 0.5)/lanes), th = lane*GOLD;
          const ox = rr*Math.cos(th)*r, oy = rr*Math.sin(th)*r*(sp0.flat ?? 1); P[i*3] = f.q.x + f.r.x*ox + f.up.x*oy; P[i*3+1] = f.q.y + f.r.y*ox + f.up.y*oy; P[i*3+2] = f.q.z + f.r.z*ox + f.up.z*oy;
          const v0 = path.v(0); V[i*3] = f.tg.x*v0; V[i*3+1] = f.tg.y*v0; V[i*3+2] = f.tg.z*v0; A[i] = 0; } }
        // launch: a mote that joins a flock leaves with one shared heading; the spread is a sunflower disc (golden angle by rank), never noise
        const nph = this.phases[this.cur[i]]; if (nph.launch) { const Lv = nph.launch, sp = nph.launchSpread || 0, r = Math.sqrt(((this.rank ? this.rank[i] : i) + 0.5)/Math.max(1, nph._n || N)), a = (this.rank ? this.rank[i] : i)*2.399963;
          const l = Math.hypot(...Lv) || 1, f = [Lv[0]/l, Lv[1]/l, Lv[2]/l]; const p1 = Math.abs(f[1]) < 0.9 ? cross(f, [0, 1, 0]) : cross(f, [1, 0, 0]); const l1 = Math.hypot(...p1); const q1 = [p1[0]/l1, p1[1]/l1, p1[2]/l1]; const q2 = cross(f, q1);
          for (let j = 0; j < 3; j++) V[i*3+j] = Lv[j] + sp*l*r*(Math.cos(a)*q1[j] + Math.sin(a)*q2[j]); } }
      // flocking agents: neighbour grid
      let grid = null; const fl = s.flock || {}; const cell = fl.cell || 6;
      const anyFlock = this.phases.some(p => p.mode === 'flock');
      if (anyFlock) { grid = new Map(); for (let i = 0; i < N; i++) { const ph = this.cur[i] >= 0 ? this.phases[this.cur[i]] : null; if (!ph || ph.mode !== 'flock') continue;
        const k = ((Math.floor(P[i*3]/cell) & 1023) << 20) | ((Math.floor(P[i*3+1]/cell) & 1023) << 10) | (Math.floor(P[i*3+2]/cell) & 1023); let a = grid.get(k); if (!a) grid.set(k, a = []); a.push(i); } }
      const nb = new Int32Array(fl.k || 7), nd = new Float32Array(fl.k || 7);
      // the flock's own centre (every flocking mote): a weak pull toward it keeps one body instead of many small groups
      const gc = [0, 0, 0]; let gn = 0; if (anyFlock && fl.centroid) for (let i = 0; i < N; i++) { const ph = this.cur[i] >= 0 ? this.phases[this.cur[i]] : null; if (ph && ph.mode === 'flock') { gc[0] += P[i*3]; gc[1] += P[i*3+1]; gc[2] += P[i*3+2]; gn++; } }
      if (gn) { gc[0] /= gn; gc[1] /= gn; gc[2] /= gn; }
      for (let i = 0; i < N; i++) {
        const ph = this.cur[i] >= 0 ? this.phases[this.cur[i]] : null; const x = P[i*3], y = P[i*3+1], z = P[i*3+2]; let vx = V[i*3], vy = V[i*3+1], vz = V[i*3+2];
        const aT = ph ? (ph.alpha ?? 1) : (s.start && s.start.alpha) ?? 0; const fade = ph && ph.fade !== undefined ? ph.fade : 0.4; A[i] += clamp(DT/Math.max(1e-3, fade), 0, 1)*(aT - A[i]); this.tint[i] += clamp(DT/Math.max(1e-3, (ph && ph.tintFade) ?? 0.3), 0, 1)*(((ph && ph.tint) ?? 0) - this.tint[i]); this.size[i] += clamp(DT/Math.max(1e-3, (ph && ph.sizeFade) ?? fade), 0, 1)*(((ph && ph.size) ?? 1) - this.size[i]);
        if (!ph) { P[i*3] += vx*DT; P[i*3+1] += vy*DT; P[i*3+2] += vz*DT; continue; }
        if (ph.mode === 'flock') { const F = ph._fl || fl;
          const K = nb.length; let found = 0;
          const cx = Math.floor(x/cell), cy = Math.floor(y/cell), cz = Math.floor(z/cell);
          for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) for (let c = -1; c <= 1; c++) {
            const L = grid.get((((cx + a) & 1023) << 20) | (((cy + b) & 1023) << 10) | ((cz + c) & 1023)); if (!L) continue;
            for (const j of L) { if (j === i) continue; const d = (P[j*3] - x)**2 + (P[j*3+1] - y)**2 + (P[j*3+2] - z)**2;
              if (found < K) { let q = found++; while (q > 0 && nd[q-1] > d) { nd[q] = nd[q-1]; nb[q] = nb[q-1]; q--; } nd[q] = d; nb[q] = j; }
              else if (d < nd[K-1]) { let q = K-1; while (q > 0 && nd[q-1] > d) { nd[q] = nd[q-1]; nb[q] = nb[q-1]; q--; } nd[q] = d; nb[q] = j; } } }
          let ax = 0, ay = 0, az = 0;
          if (found) { let sx = 0, sy = 0, sz = 0, mx = 0, my = 0, mz = 0, px = 0, py = 0, pz = 0; const sep = (F.sep || 2.2)**2;
            for (let q = 0; q < found; q++) { const j = nb[q]; mx += V[j*3]; my += V[j*3+1]; mz += V[j*3+2]; px += P[j*3]; py += P[j*3+1]; pz += P[j*3+2];
              if (nd[q] < sep) { const w = 1/Math.max(0.05, nd[q]); sx += (x - P[j*3])*w; sy += (y - P[j*3+1])*w; sz += (z - P[j*3+2])*w; } }
            const wa = F.align ?? 1.6, wc = F.cohere ?? 0.9, ws = F.separate ?? 14;
            ax += (mx/found - vx)*wa + (px/found - x)*wc + sx*ws; ay += (my/found - vy)*wa + (py/found - y)*wc + sy*ws; az += (mz/found - vz)*wa + (pz/found - z)*wc + sz*ws; }
          if (gn) { const wg = F.centroid; ax += (gc[0] - x)*wg; ay += (gc[1] - y)*wg*(F.flat ?? 1); az += (gc[2] - z)*wg; }
          // soft bound: an ellipsoid around the phase's centre; outside it, a pull back that grows with the distance
          const C = sample(ph.center, t, [0, 0, 0]), Rr = sample(ph.radius, t, [40, 20, 40]); const ex = (x - C[0])/Rr[0], ey = (y - C[1])/Rr[1], ez = (z - C[2])/Rr[2]; const e = Math.hypot(ex, ey, ez);
          if (e > 1) { const k = (F.bound ?? 3)*(e - 1); ax -= ex/e*k*Rr[0]*0.25; ay -= ey/e*k*Rr[1]*0.25; az -= ez/e*k*Rr[2]*0.25; }
          vx += ax*DT; vy += ay*DT; vz += az*DT;
          // speed between min and max; the heading may turn at most turn rad/s
          const sp = Math.hypot(vx, vy, vz) || 1e-6; const [vmin, vmax] = F.speed || [6, 12]; const ns = clamp(sp, vmin, vmax);
          const ox = V[i*3], oy = V[i*3+1], oz = V[i*3+2]; const os = Math.hypot(ox, oy, oz);
          if (os > 1e-6) { const cosA = (vx*ox + vy*oy + vz*oz)/(sp*os); const maxT = (F.turn ?? 3.2)*DT; const ang = Math.acos(clamp(cosA, -1, 1));
            if (ang > maxT) { const f = maxT/ang; vx = ox/os*(1 - f) + vx/sp*f; vy = oy/os*(1 - f) + vy/sp*f; vz = oz/os*(1 - f) + vz/sp*f; const l = Math.hypot(vx, vy, vz) || 1; vx /= l; vy /= l; vz /= l; } else { vx /= sp; vy /= sp; vz /= sp; } }
          else { vx /= sp; vy /= sp; vz /= sp; }
          V[i*3] = vx*ns; V[i*3+1] = vy*ns; V[i*3+2] = vz*ns;
        } else if (ph.mode === 'form' || ph.mode === 'stream') {
          let tx, ty, tz, tvx = 0, tvy = 0, tvz = 0;
          if (ph.mode === 'form') { const j = this.slot[i*4+3]; const sw = ph.sway || 0; const w = ph.swayRate || 0.9;
            // living sway: a slow circle per agent, phase set by its place in the shape (golden angle), so neighbours move together
            const th = t*w*6.2832 + j*GOLD*0.05; tx = this.slot[i*4] + sw*Math.cos(th); ty = this.slot[i*4+1] + sw*Math.sin(th*0.7); tz = this.slot[i*4+2];
            const C = ph.move ? sample(ph.move, t, [0, 0, 0]) : null; if (C) { tx += C[0]; ty += C[1]; tz += C[2]; }
            // spin: the whole shape turns about its own up axis through its centre (a body circulating in place, not motes wandering)
            if (ph.spin) { const c0 = ph.shape.center, a0 = ph.spin*(t - (typeof ph.at === 'number' ? ph.at : 0)), ca = Math.cos(a0), sa = Math.sin(a0); const dx = tx - c0[0], dz = tz - c0[2];
              tx = c0[0] + dx*ca - dz*sa; tz = c0[2] + dx*sa + dz*ca; tvx = -ph.spin*(dx*sa + dz*ca); tvz = ph.spin*(dx*ca - dz*sa); } }
          else { const k = this.slot[i*4], lane = this.slot[i*4+1], ord = this.slot[i*4+3]; const path = ph._paths[k]; const L = path.L;
            const lanes = ph.lanes || 24; const T0 = path.T; const dt0 = t - this.act[i]; const cyc0 = Math.floor(dt0/T0); const u = ph.loop ? cyc0 + path.uAt(dt0 - cyc0*T0) : path.uAt(dt0); const uu = ph.loop ? ((u % 1) + 1) % 1 : u;
            if (!ph.loop && u > 1) { tx = NaN; }
            const um = ph.loop ? uu : clamp(u); const f = path.at(um);
            const rAlong = ph.widthAlong ? sample(ph.widthAlong, um, 1) : 1; const r = sample(ph.radius, t, 2)*rAlong; const rr = Math.sqrt((lane + 0.5)/lanes), th = lane*GOLD;
            const ox = rr*Math.cos(th)*r, oy = rr*Math.sin(th)*r*(ph.flat ?? 1);
            tx = f.q.x + f.r.x*ox + f.up.x*oy; ty = f.q.y + f.r.y*ox + f.up.y*oy; tz = f.q.z + f.r.z*ox + f.up.z*oy;
            const vv = path.v(um*L); tvx = f.tg.x*vv; tvy = f.tg.y*vv; tvz = f.tg.z*vv;
            // a stream mote is seen only inside the stream: it fades in at the source and out at the mouth (absorbed by its destination)
            const edge = ph.edge ?? 0.03; const cyc = Math.floor(u); const first = ph.join === 'fly' && cyc === 0;
            let vis = (first ? 1 : clamp(um/edge))*clamp((1 - um)/edge); if (!ph.loop && (u > 1 || u < 0)) vis = 0;
            // capacity: when the stream is narrower than its widest, the outer lanes are empty (same density, fewer motes)
            if (rr*sample(ph.radius, t, 2)*rAlong > r + 1e-6) vis = 0;
            // round 19: a looping mote that has wrapped is placed at its source (it used to fly back from the mouth on its spring, half lit, drawing a straight dotted line across the frame)
            A[i] = Math.min(A[i], (ph.alpha ?? 1)*vis + 0); if (ph.snap !== false && ((vis === 0 && ((!ph.loop && u > 1) || (!first && um < edge))) || (ph.loop && cyc >= 1 && um < edge))) { P[i*3] = tx; P[i*3+1] = ty; P[i*3+2] = tz; V[i*3] = tvx; V[i*3+1] = tvy; V[i*3+2] = tvz; continue; } }
          if (Number.isNaN(tx)) { A[i] = 0; continue; }
          // critically damped spring toward the moving target (velocity feed-forward), settling in about 'arrive' seconds
          const w = 5.8/(ph.arrive || 0.6); const k = w*w, c = 2*w;
          vx += ((tx - x)*k + (tvx - vx)*c)*DT; vy += ((ty - y)*k + (tvy - vy)*c)*DT; vz += ((tz - z)*k + (tvz - vz)*c)*DT;
          V[i*3] = vx; V[i*3+1] = vy; V[i*3+2] = vz;
        } else if (ph.mode === 'free') { const d = Math.exp(-(ph.drag || 0.5)*DT); V[i*3] *= d; V[i*3+1] *= d; V[i*3+2] *= d; }
        P[i*3] += V[i*3]*DT; P[i*3+1] += V[i*3+1]*DT; P[i*3+2] += V[i*3+2]*DT;
      }
      this.t = t;
    }
  }
  const cross = (a, b) => [a[1]*b[2] - a[2]*b[1], a[2]*b[0] - a[0]*b[2], a[0]*b[1] - a[1]*b[0]];

  // ---------------- shaders ----------------
  // motes: one instanced quad per mote, stretched along its screen velocity (a short streak), soft hot core
  const MOTE_V = `
    attribute vec2 corner; attribute vec3 iPos; attribute vec3 iVel; attribute float iA; attribute float iS; attribute float iT; varying float vT;
    uniform vec2 uRes; uniform float uSize; uniform float uStreak; uniform float uMaxStreak; uniform float uMinPx; uniform float uFog; uniform float uMaxPx; uniform vec2 uNear; uniform float uSoft;
    varying vec2 vL; varying float vLen; varying float vR; varying float vA;
    void main(){
      vec4 ch = projectionMatrix*viewMatrix*vec4(iPos,1.0);
      if (iA < 0.003 || ch.w < 0.1) { gl_Position = vec4(2.0,2.0,2.0,1.0); vA = 0.0; return; }
      vec4 ct = projectionMatrix*viewMatrix*vec4(iPos - iVel*uStreak,1.0);
      vec2 sh = ch.xy/ch.w*uRes*0.5; vec2 st = ct.w > 0.1 ? ct.xy/ct.w*uRes*0.5 : sh;
      float r = iS*uSize*uRes.y*0.5*projectionMatrix[1][1]/ch.w; float dim = 1.0; if (r < uMinPx) { dim = (r*r)/(uMinPx*uMinPx); r = uMinPx; } if (r > uMaxPx*iS) r = uMaxPx*iS; dim *= smoothstep(uNear.x, uNear.y, ch.w);
      vec2 d = sh - st; float L = length(d); vec2 dir = L > 1e-3 ? d/L : vec2(1.0,0.0); L = min(L, r*uMaxStreak); vec2 n = vec2(-dir.y, dir.x);
      // the quad must hold the whole soft falloff: a soft mote (uSoft < 1) fades over more than its radius, so the quad is drawn larger
      // (to where the glow is under 0.4%), else its square edge cuts the glow (a hard-edged band; seen in round 4 frames)
      float K = max(1.0, 1.5/sqrt(max(uSoft, 0.2)));
      vec2 p = (corner.x > 0.0 ? sh + dir*r*K : sh - dir*(L + r*K)) + n*corner.y*r*K;
      vL = vec2(corner.x > 0.0 ? r*K : -(L + r*K), corner.y*r*K); vLen = L; vR = r;
      float fogK = exp(-uFog*uFog*ch.w*ch.w); vA = iA*dim*fogK; vT = iT;
      gl_Position = vec4(p/(uRes*0.5)*ch.w, ch.z, ch.w);
    }`;
  const MOTE_F = `
    uniform vec3 uCol; uniform vec3 uHot; uniform vec3 uTint; uniform vec3 uTintHot; uniform float uGain; uniform float uCore; uniform float uSoft;
    varying vec2 vL; varying float vT; varying float vLen; varying float vR; varying float vA;
    void main(){
      float a = clamp(vL.x, -vLen, 0.0); float dd = length(vec2(vL.x - a, vL.y))/vR;
      float tail = vLen > 0.0 ? 1.0 + 0.75*a/max(vLen, vR) : 1.0;   // the tail is dimmer than the head; a streak shorter than the mote's radius barely dims (else a still mote's back half drew at a quarter, cut on a straight line through its centre)
      float g = exp(-dd*dd*3.2*uSoft)*tail; if (g < 0.004) discard;
      float core = uCore*exp(-dd*dd*14.0);   // uCore 0: no hot centre (a soft round mote); uSoft < 1 widens the falloff
      gl_FragColor = vec4(mix(mix(uCol, uTint, vT), mix(uHot, uTintHot, vT), core)*g*vA*uGain, 1.0);
    }`;
  // buildings: one instanced box per building; windows from a documented hash of (building, floor, column)
  const CITY_V = `
    attribute vec4 iBox; attribute vec4 iInfo;   // iBox: x, z, w, d   iInfo: height, id, district, era
    varying vec3 vW; varying vec3 vN; varying vec4 vI; varying vec2 vSz; varying float vDepth;
    void main(){
      vec3 p = vec3(iBox.x + position.x*iBox.z, position.y*iInfo.x, iBox.y + position.z*iBox.w);
      vW = p; vN = normal; vI = iInfo; vSz = iBox.zw;
      vec4 mv = viewMatrix*vec4(p,1.0); vDepth = -mv.z; gl_Position = projectionMatrix*mv;
    }`;
  const CITY_F = `
    uniform vec3 uWall; uniform vec3 uRoof; uniform vec3 uWin; uniform vec3 uWinB; uniform vec3 uFogC; uniform float uFog;
    uniform float uLit; uniform vec4 uWave; uniform float uWinGain; uniform vec4 uDistGain; uniform float uSeed; uniform vec3 uTint; uniform vec4 uTintZone; uniform float uTintGain; uniform float uWaveCold; uniform float uOnly; uniform float uLitK;
    varying vec3 vW; varying vec3 vN; varying vec4 vI; varying vec2 vSz; varying float vDepth;
    float h(vec3 q){ q = fract(q*0.1031 + uSeed*0.017); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y)*q.z); }
    void main(){
      vec3 c = uWall;
      float face = abs(vN.y) > 0.5 ? 0.0 : 1.0;
      float tz = uTintGain*(1.0 - smoothstep(uTintZone.z, uTintZone.z + uTintZone.w, length(vW.xz - uTintZone.xy)))*(vI.z > 0.5 ? 0.0 : 1.0);
      if (face < 0.5) c = uRoof;
      else {
        float u = abs(vN.x) > 0.5 ? vW.z : vW.x;
        float fl = floor(vW.y/3.4); float cl = floor(u/3.0);
        vec2 gq = vec2(u/3.0, vW.y/3.4); vec2 f = fract(gq);
        // soft windows: the window grid is drawn by this shader, so the 4x MSAA does not smooth it; each edge is a smoothstep over
        // the pixel's own footprint (fwidth), and where a window is smaller than a few pixels the grid is replaced by its average
        // light (lit share x window area), so far blocks glow evenly instead of shimmering like static (r7 review B3)
        vec2 fw = fwidth(gq); vec2 ed = max(fw*0.75, vec2(0.06));   // 0.06 of a bay: a near window's edge is a soft 20 cm ramp, not a cut (r9: near facades read as hard pixel squares)
        float far = smoothstep(0.16, 0.5, max(fw.x, fw.y));
        // facades by era (r8 review B3: every block was the same flat wall, so the city read as dated CG boxes): the west (old) is masonry,
        // a little warmer, with a lighter stone band at each floor line; the east (new) is glass, a little cooler, reflecting more of the
        // sky the higher it goes; between them the materials blend with the era rule (x -1600 to 1600 m). Each building keeps one tone
        // (+-6%, from its id), as real blocks differ by material and age; the bands fade out where they would be under a pixel
        float era = smoothstep(-1600.0, 1600.0, vW.x); float bidT = floor(vI.y + 0.5);
        vec3 stone = uWall*vec3(1.10, 0.98, 0.90)*(1.0 + 0.10*(1.0 - smoothstep(0.0, 0.10, f.y))*(1.0 - far));
        vec3 glassW = uWall*vec3(0.93, 0.98, 1.08) + uFogC*0.07*clamp(vW.y/max(vI.x, 1.0), 0.0, 1.0);
        // stone is laid in courses (a faint joint every 0.85 m, gone where it would be under a pixel); each building keeps one tone, +-10% (r9 review B3: tone too uniform)
        float cq = vW.y/0.85; float cfar = smoothstep(0.2, 0.6, fwidth(cq));
        stone *= 1.0 - 0.07*(1.0 - smoothstep(0.0, 0.10, fract(cq)))*(1.0 - cfar);
        c = mix(stone, glassW, era)*(0.90 + 0.20*h(vec3(bidT + 3.0, 0.5, 0.5)));
        // a stack (plain 2) is brick: warmer and redder than the walls, darker at its foot, with a lighter cap band at the top, so it reads as a chimney of the coal age, not a grey prism (r9 review B2, B3)
        if (vI.w > 1.5) { c = uWall*vec3(1.32, 0.94, 0.78)*(0.80 + 0.25*clamp(vW.y/max(vI.x, 1.0), 0.0, 1.0))*(1.0 - 0.06*(1.0 - smoothstep(0.0, 0.12, fract(vW.y/0.6)))*(1.0 - cfar));
          c *= 1.0 + 0.30*smoothstep(vI.x - 4.2, vI.x - 3.8, vW.y); }
        float mask = step(1.0, fl)*step(vW.y, vI.x - 2.0);
        if ((vI.w > 0.5 && vN.z > 0.5) || vI.w > 1.5) mask = 0.0;   // plain: the street face has no hash windows; plain 2 (a stack, a tower with no rooms): no face has
        // window shape follows the era (r9 review B3: stone and glass could not be told apart): masonry has narrow, tall punched windows; glass has
        // wide bands nearly wall to wall, split by one thin mullion in the middle of each bay
        float wx = mix(0.32, 0.07, era), wy0 = mix(0.22, 0.14, era), wy1 = mix(0.82, 0.90, era);
        float inWin = smoothstep(wx - ed.x, wx + ed.x, f.x)*(1.0 - smoothstep(1.0 - wx - ed.x, 1.0 - wx + ed.x, f.x))*smoothstep(wy0 - ed.y, wy0 + ed.y, f.y)*(1.0 - smoothstep(wy1 - ed.y, wy1 + ed.y, f.y))*mask;
        inWin *= 1.0 - 0.7*era*(1.0 - far)*(1.0 - smoothstep(0.02, 0.02 + ed.x, abs(f.x - 0.5)));
        float dW = length(vW.xz - uWave.xy); float inWave = (1.0 - smoothstep(uWave.z, uWave.z + 60.0, dW))*step(0.0, uWave.z); float lt = mix(uLit, uWave.w, inWave);
        // the cold district keeps its own lit fraction (uDistGain.z), raised when its era is named
        if (vI.z > 0.5) lt = max(lt, uDistGain.z);
        // a zone tint is a soft disc (centre x/z, radius, feather): inside it more windows light and they take the tint colour; nothing else changes, so the blocks keep their form
        lt = mix(lt, max(lt, 0.6), tz);
        // the building id reaches the fragment as an interpolated varying, and interpolation leaves it a few thousandths off its whole value
        // in different pixels; the hash amplifies that into per-pixel noise inside every window (the "static" of r7 review B3), so the id is
        // rounded back to its whole value before it is hashed: one window, one lit/unlit decision, one warmth
        float bid = floor(vI.y + 0.5);
        // round 15 (r14 review B3: a random per-window checker read as dated CG): rooms are lit in blocks of 3 bays by 2 floors, as people
        // live and work, and the JSON lit fraction is scaled by city.windows.litScale (uLitK), the same rule as the rendered city (tools/blender/soft_city.py)
        float ltc = min(lt*uLitK/0.7, 1.0);
        float lit = step(h(vec3(bid + 13.0, floor(fl/2.0), floor(cl/3.0) + (abs(vN.x) > 0.5 ? 100.0 : 0.0))), ltc)*step(h(vec3(bid, fl, cl + (abs(vN.x) > 0.5 ? 100.0 : 0.0))), 0.7);
        float warm = h(vec3(bid + 7.0, fl, cl));
        vec3 wc = vI.z > 0.5 ? uWinB : mix(uWin, uWin*vec3(1.0, 0.86, 0.7), warm);
        vec3 wa = vI.z > 0.5 ? uWinB : uWin*vec3(1.0, 0.93, 0.85);
        // rooms lit by the electric wave take the grid's cold light while electricity is the subject (uWaveCold), then warm again
        float wcold = uWaveCold*inWave*(vI.z > 0.5 ? 0.0 : 1.0); wc = mix(wc, uWinB, wcold); wa = mix(wa, uWinB, wcold);
        wc = mix(wc, uTint, tz); wa = mix(wa, uTint, tz);
        float g = uWinGain*(vI.z > 0.5 ? uDistGain.y : uDistGain.x)*(1.0 + 2.5*tz);
        // an unlit window is still glass: a little darker than the wall, with a faint reflection of the sky's fog colour, so a near facade
        // reads as a building with rooms behind it, not a flat box (r7 review B3); far away it melts into the wall like the lit grid does
        c = mix(c, c*0.55 + uFogC*0.05, inWin*(1.0 - lit)*(1.0 - far));
        // a lit room is brightest low in the window (a lamp below the sill line) and dims toward the top, so a near window reads as a room, not a flat panel (r9)
        float room = 0.80 + 0.20*smoothstep(0.78, 0.36, f.y);
        vec3 lightW = mix(wc*inWin*lit*(0.55 + 0.45*warm)*room, wa*mask*lt*uLitK*0.28*0.775, far)*g;
        c += lightW;
        if (uOnly > 0.5) { float fk0 = 1.0 - exp(-uFog*uFog*vDepth*vDepth); gl_FragColor = vec4(lightW*(1.0 - fk0), 1.0); return; }
        // a facade is lit slightly from below by the street (light falls off with height)
        c += uWall*0.35*exp(-vW.y/12.0);
      }
      // haze on the walls: a low ground mist lifts the foot of every block toward the fog colour (most at the street, gone by about 40 m),
      // so the blocks stand in air instead of on a hard black floor (r8 review B3)
      c = mix(c, uFogC, 0.20*exp(-vW.y/14.0));
      // a lit district also lifts its own block faces a little (light spill), with the same soft edge as its windows, so the district reads as a mass from far away
      c += uTint*tz*0.07*(0.4 + 0.6*face);
      c += uWinB*0.03*max(uDistGain.y - 1.0, 0.0)*vI.z*(0.4 + 0.6*face);
      float fk = 1.0 - exp(-uFog*uFog*vDepth*vDepth);
      if (uOnly > 0.5) { gl_FragColor = vec4(0.0, 0.0, 0.0, 1.0); return; }   // roofs and walls give no light of their own over a backdrop
      gl_FragColor = vec4(mix(c, uFogC, fk), 1.0);
    }`;
  const SKY_V = `varying vec3 vD; void main(){ vD = normalize(position); vec4 p = projectionMatrix*mat4(mat3(viewMatrix))*vec4(position,1.0); gl_Position = p.xyww; }`;
  const SKY_F = `uniform vec3 uFogC; uniform vec3 uTop; uniform vec3 uHorizon; uniform vec3 uGlow; uniform vec3 uGlowDir; varying vec3 vD;
    void main(){ float y = clamp(vD.y, -0.2, 1.0); vec3 c = mix(uHorizon, uTop, pow(clamp(y, 0.0, 1.0), 0.55));
      float g = max(dot(normalize(vD), normalize(uGlowDir)), 0.0); c += uGlow*pow(g, 6.0)*smoothstep(0.35, -0.02, y);
      // the sky meets the fogged ground at the horizon in the fog colour, so the far edge of the ground never shows as a step
      c = mix(c, uFogC, smoothstep(0.06, -0.01, vD.y)); gl_FragColor = vec4(c,1.0); }`;
  // the ground (r9 review B3: a flat dark fill under the city read as a void, and the avenue's lamps as rails floating over it): an asphalt
  // surface with two scales of mottle (repairs, wear), faded out where a mottle would be under a pixel, and a soft pool of lamp light on the
  // street under every street light, so the light rows read as lamps lighting a road; the pools follow the lamps' own gain (uPool)
  const GROUND_F = `uniform vec3 uCol; uniform vec3 uFogC; uniform float uFog; uniform vec4 uGrid; uniform vec3 uPoolC; uniform float uPool; uniform vec4 uLamp; uniform vec2 uLampO; uniform vec2 uAv; uniform float uOnly;
    varying float vDepth; varying vec2 vW;
    float vh(vec2 q){ q = fract(q*vec2(0.1031, 0.1030)); q += dot(q, q.yx + 33.33); return fract((q.x + q.y)*q.x); }
    float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.0 - 2.0*f);
      return mix(mix(vh(i), vh(i + vec2(1.0, 0.0)), f.x), mix(vh(i + vec2(0.0, 1.0)), vh(i + vec2(1.0, 1.0)), f.x), f.y); }
    void main(){
      vec2 q1 = vW/9.0, q2 = vW/2.2; float fw1 = max(fwidth(q1).x, fwidth(q1).y), fw2 = max(fwidth(q2).x, fwidth(q2).y);
      float m = 0.07*(vn(q1) - 0.5)*(1.0 - smoothstep(0.3, 1.0, fw1)) + 0.05*(vn(q2) - 0.5)*(1.0 - smoothstep(0.3, 1.0, fw2));
      vec3 c = uCol*(1.0 + m*2.0);
      // lamp pools: side streets run along x = uGrid.x + k*uGrid.y and z = uGrid.z + k*uGrid.w; a pool is a soft disc (radius uLamp.y) under each lamp (every uLamp.x m)
      float sx = mod(vW.x - uGrid.x + 0.5*uGrid.y, uGrid.y) - 0.5*uGrid.y, sz = mod(vW.y - uGrid.z + 0.5*uGrid.w, uGrid.w) - 0.5*uGrid.w;
      float lz = mod(vW.y - uLampO.y + 0.5*uLamp.x, uLamp.x) - 0.5*uLamp.x, lx = mod(vW.x - uLampO.x + 0.5*uLamp.x, uLamp.x) - 0.5*uLamp.x;
      float r2 = uLamp.y*uLamp.y;
      float pool = max(exp(-(sx*sx + lz*lz)/r2), exp(-(sz*sz + lx*lx)/r2))*smoothstep(uAv.y - 2.0, uAv.y + 2.0, abs(vW.y - uAv.x));   // no side-street pools on the avenue
      float ad1 = vW.y - uLamp.z, ad2 = vW.y - uLamp.w; pool = max(pool, exp(-(min(ad1*ad1, ad2*ad2) + lx*lx)/r2));
      c += uPoolC*pool*uPool;
      float fk = 1.0 - exp(-uFog*uFog*vDepth*vDepth);
      if (uOnly > 0.5) { gl_FragColor = vec4(uPoolC*pool*uPool*(1.0 - fk), 1.0); return; }   // over a backdrop the street adds only its lamp pools
      gl_FragColor = vec4(mix(c, uFogC, fk),1.0); }`;
  const GROUND_V = `varying float vDepth; varying vec2 vW; void main(){ vec4 wp = modelMatrix*vec4(position,1.0); vW = wp.xz; vec4 mv = viewMatrix*wp; vDepth = -mv.z; gl_Position = projectionMatrix*mv; }`;

  // ---------------- figure and ground (round 15, Hadi Dec 19: "your background ... is competing with the visual elements") ----------------
  // JSON world.stage: one grade for everything that is the place (sky, ground, city, the rendered backdrop, and every plate not marked
  // "figure"), applied in each of their shaders: saturation scaled down, values pulled toward one mid tone (a narrow value range), and
  // highlights rolled off early, so no window or lamp in the place is as bright or as saturated as a character. Characters (motes, captions,
  // figure plates) are never graded, so they keep the accent colour, the highest contrast and the sharpest edges.
  const STAGE = {uSSat: {value: 1}, uSCon: {value: 1}, uSMid: {value: null}, uSKnee: {value: 1}, uSSlope: {value: 0.25}, uSSoft: {value: 0}};
  const STAGE_GLSL = `uniform float uSSat; uniform float uSCon; uniform vec3 uSMid; uniform float uSKnee; uniform float uSSlope;
    vec3 stageGrade(vec3 c){ float l = dot(c, vec3(0.2126, 0.7152, 0.0722)); c = mix(vec3(l), c, uSSat); c = uSMid + (c - uSMid)*uSCon;
      vec3 k = vec3(uSKnee); return mix(c, k + (c - k)*uSSlope, step(k, c)); }`;
  // a pass that only ADDS light over the rendered backdrop (the street's lamp pools, uOnly) takes the grade's saturation and contrast scale but
  // not its mid-tone offset: round 15 review B9, the offset added uSMid*(1-contrast) to every street pixel and laid a lavender veil over the render
  const stagedAdd = fs => STAGE_GLSL + '\n' + fs.replace('void main(){', 'void main0(){').replace('void main() {', 'void main0(){') + '\nvoid main(){ main0(); if (uOnly > 0.5) { float l = dot(gl_FragColor.rgb, vec3(0.2126, 0.7152, 0.0722)); gl_FragColor.rgb = mix(vec3(l), gl_FragColor.rgb, uSSat)*uSCon; } else gl_FragColor.rgb = stageGrade(gl_FragColor.rgb); }';
  const staged = fs => STAGE_GLSL + '\n' + fs.replace('void main(){', 'void main0(){').replace('void main() {', 'void main0(){') + '\nvoid main(){ main0(); gl_FragColor.rgb = stageGrade(gl_FragColor.rgb); }';
  const BD_V = 'varying vec2 vU; void main(){ vU = uv; gl_Position = vec4(position.xy, 0.9999, 1.0); }';
  // the backdrop drawn as a full-frame quad instead of scene.background, so it takes the stage grade and a little softness (uSSoft px):
  // the render's fine detail (window grids, brick) is softened so it reads as a place, not as more things to look at
  const BD_F = `uniform sampler2D tMap; uniform float uSSoft; varying vec2 vU;
    void main(){ vec3 c = texture2D(tMap, vU, uSSoft).rgb; gl_FragColor = vec4(pow(c, vec3(2.2)), 1.0); }`;   // uSSoft: a mip bias (1 = half resolution, 2 = a quarter), a true soft blur

  // a full-screen pass in the composer's own protocol (render(renderer, writeBuffer, readBuffer)), so no extra three.js addon is needed
  class GradePass {
    constructor(T, g) { this.enabled = true; this.needsSwap = true; this.clear = false; this.renderToScreen = false; this.g = g;
      this.mat = new T.ShaderMaterial({uniforms: {tDiffuse: {value: null}, uKnee: {value: 0.6}, uLift: {value: new T.Vector3()}, uWarm: {value: new T.Vector3(1,1,1)}, uVig: {value: 0}, uExp: {value: 1}, uRes: {value: new T.Vector2(1,1)}},
        vertexShader: 'varying vec2 vU; void main(){ vU = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }',
        fragmentShader: `uniform sampler2D tDiffuse; uniform float uKnee; uniform vec3 uLift; uniform vec3 uWarm; uniform float uVig; uniform float uExp; varying vec2 vU;
          float sh(float x){ return x < uKnee ? x : uKnee + (1.0 - uKnee)*(1.0 - exp(-(x - uKnee)/(1.0 - uKnee))); }
          void main(){ vec3 c = texture2D(tDiffuse, vU).rgb*uWarm*uExp; c = vec3(sh(c.r), sh(c.g), sh(c.b));
            c = uLift + c*(1.0 - uLift);
            vec2 q = vU - 0.5; c *= 1.0 - uVig*smoothstep(0.25, 0.85, dot(q, q)*2.2);
            gl_FragColor = vec4(c, 1.0); }`, depthTest: false, depthWrite: false});
      this.cam = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1); this.scene = new T.Scene(); this.scene.add(new T.Mesh(new T.PlaneGeometry(2, 2), this.mat)); }
    set(t, g) { const u = this.mat.uniforms; u.uKnee.value = sample(g.knee, t, 0.6); const L = col(g.lift || '#000000'); u.uLift.value.set(L.r, L.g, L.b);
      const Wm = g.warm || [1, 1, 1]; u.uWarm.value.set(Wm[0], Wm[1], Wm[2]); u.uVig.value = sample(g.vignette, t, 0); u.uExp.value = sample(g.exposure, t, 1); }
    setSize() {} dispose() {}
    render(r, w, rd) { this.mat.uniforms.tDiffuse.value = rd.texture; r.setRenderTarget(this.renderToScreen ? null : w); r.render(this.scene, this.cam); }
  }

  // ---------------- the world ----------------
  class World {
    constructor(film, n) {
      this.film = film; this.n = n; const W = film.W, H = film.H;
      this.canvas = document.createElement('canvas'); this.canvas.width = W; this.canvas.height = H;
      const r = this.renderer = new T.WebGLRenderer({canvas: this.canvas, antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance'});
      r.setPixelRatio(1); r.setSize(W, H, false); r.toneMapping = T.NoToneMapping;
      this.scene = new T.Scene(); this.cam = new T.PerspectiveCamera(40, W/H, 0.5, 20000);
      const rt = new T.WebGLRenderTarget(W, H, {type: T.HalfFloatType, samples: n.msaa ?? 4});
      this.composer = new T.EffectComposer(r, rt); this.composer.addPass(new T.RenderPass(this.scene, this.cam));
      const b = n.bloom || {}; this.bloom = new T.UnrealBloomPass(new T.Vector2(W, H), b.strength ?? 0.55, b.radius ?? 0.35, b.threshold ?? 0.2); this.composer.addPass(this.bloom);
      // grade: the film's soft look, applied once to the whole picture (JSON "grade"): highlights roll off below white instead of clipping,
      // exposure (JSON grade.exposure, a track, default 1): a linear gain before the roll-off, for matching the brightness across a cut;
      // the darkest values are lifted toward a tinted grey, a little warmth, and a gentle vignette; all in linear light before the output conversion
      const gr = n.grade; if (gr) { this.grade = new GradePass(T, gr); this.composer.addPass(this.grade); }
      this.composer.addPass(new T.OutputPass());
      const fog = n.fog || {}; this.fogC = col(fog.color || '#0d1426');
      this.buildSky(); this.buildGround(); if (n.city) this.buildCity(n.city);
      this.pops = (n.populations || []).map(p => this.buildPop(p)); this.plates = (n.plates || []).map(p => this.buildPlate(p));
    }
    buildSky() { const s = this.n.sky || {}; this.skyU = {uFogC: {value: this.fogC}, uTop: {value: col(s.top || '#02040a')}, uHorizon: {value: col(s.horizon || '#1a2440')}, uGlow: {value: col(s.glow || '#000000')}, uGlowDir: {value: new T.Vector3(...(s.glowDir || [1, 0, 0]))}};
      const m = new T.Mesh(new T.SphereGeometry(10000, 32, 16), new T.ShaderMaterial({vertexShader: SKY_V, fragmentShader: staged(SKY_F), uniforms: Object.assign(this.skyU, STAGE), side: T.BackSide, depthWrite: false}));
      m.renderOrder = -10; m.frustumCulled = false; this.scene.add(m); this.sky = m; }
    buildGround() { const g = this.n.ground || {}; this.groundU = {uCol: {value: col(g.color || '#05080f')}, uFogC: {value: this.fogC}, uFog: {value: 0}, uGrid: {value: new T.Vector4(0, 1e6, 0, 1e6)}, uPoolC: {value: col(g.poolColor || '#000000')}, uPool: {value: 0}, uLamp: {value: new T.Vector4(14, 1, 1e6, 1e6)}, uLampO: {value: new T.Vector2(0, 0)}, uAv: {value: new T.Vector2(0, -1)}, uOnly: {value: 0}};
      const m = new T.Mesh(new T.PlaneGeometry(20000, 20000), new T.ShaderMaterial({vertexShader: GROUND_V, fragmentShader: stagedAdd(GROUND_F), uniforms: Object.assign(this.groundU, STAGE)}));
      m.rotation.x = -Math.PI/2; m.position.y = g.y || 0; m.renderOrder = -6; this.scene.add(m); this.groundM = m.material; }
    // the city: a block grid; lots and heights follow the JSON rules; a seeded hash only varies lot splits and height around the rule
    buildCity(c) {
      const seed = c.seed || 1; const [x0, x1] = c.x, [z0, z1] = c.z; const [bw, bd] = c.block; const st = c.street; const av = c.avenue || {z: 0, width: st};
      const boxes = [], info = []; let id = 0; this.cityRule = c;
      const hRule = x => sample(c.height.byX, x, 20);
      const inDist = (x, z) => { for (const [k, d] of (c.districts || []).entries()) if (x >= d.x[0] && x <= d.x[1] && z >= d.z[0] && z <= d.z[1]) return {k: k + 1, d}; return null; };
      for (let bx = x0; bx < x1; bx += bw + st) for (let bz = z0; bz < z1; bz += bd + st) {
        // the avenue: blocks that would cover it are kept clear
        if (bz < av.z + av.width/2 && bz + bd > av.z - av.width/2) continue;
        // clear: a block that touches a cleared box is left empty (a hero building stands there instead)
        if ((c.clear || []).some(b => bx < b[1] && bx + bw > b[0] && bz < b[3] && bz + bd > b[2])) continue;
        const ds = inDist(bx + bw/2, bz + bd/2);
        const nx = ds && ds.d.lots ? ds.d.lots[0] : (hash(bx, bz, seed) < 0.5 ? 2 : 3), nz = ds && ds.d.lots ? ds.d.lots[1] : 2;
        for (let i = 0; i < nx; i++) for (let j = 0; j < nz; j++) {
          const gap = c.lotGap ?? 2; const w = bw/nx - gap, d = bd/nz - gap; const x = bx + (i + 0.5)*bw/nx, z = bz + (j + 0.5)*bd/nz;
          const base = ds && ds.d.height !== undefined ? ds.d.height : hRule(x); const sp = c.height.spread ?? 0.4;
          // height texture: the rule times a factor in [1 - spread, 1 + spread], a fixed hash of the lot (documented seed)
          const hf = 1 + sp*(2*hash(Math.round(x), Math.round(z), seed + 1) - 1); const h = Math.max(4, base*hf*(ds && ds.d.heightScale || 1));
          const tall = hash(Math.round(x), Math.round(z), seed + 2) < (c.height.towerShare || 0); const hh = tall ? h*(c.height.towerScale || 2) : h;
          boxes.push(x, z, w, d); info.push(hh, ++id, ds ? (ds.d.cold ? 1 : 0) : 0, 0);
        } }
      // hero buildings: placed by hand; 'plain' keeps the street face free of hash windows (its windows are plates)
      for (const hb of (c.hero || [])) { boxes.push(hb.x, hb.z, hb.w, hb.d); info.push(hb.h, ++id, 0, hb.plain === 2 ? 2 : hb.plain ? 1 : 0); }
      const base = new T.BoxGeometry(1, 1, 1); base.translate(0, 0.5, 0);
      const g = new T.InstancedBufferGeometry(); g.index = base.index; g.setAttribute('position', base.getAttribute('position')); g.setAttribute('normal', base.getAttribute('normal'));
      g.setAttribute('iBox', new T.InstancedBufferAttribute(new Float32Array(boxes), 4)); g.setAttribute('iInfo', new T.InstancedBufferAttribute(new Float32Array(info), 4)); g.instanceCount = info.length/4;
      const w = c.windows || {};
      this.cityU = {uWall: {value: col(c.wall || '#0b1224')}, uRoof: {value: col(c.roof || '#070b16')}, uWin: {value: col(w.color || '#ffd9a0')}, uWinB: {value: col(w.cold || '#8fb3ff')}, uFogC: {value: this.fogC}, uFog: {value: 0},
        uLit: {value: 0.3}, uWave: {value: new T.Vector4(0, 0, -1, 0)}, uWinGain: {value: 1}, uDistGain: {value: new T.Vector4(1, 1, 0, 0)}, uSeed: {value: seed}, uTint: {value: col('#000000')}, uTintZone: {value: new T.Vector4(0, 0, 0, 0)}, uTintGain: {value: 0}, uWaveCold: {value: 0}, uOnly: {value: 0}, uLitK: {value: 1}};
      const m = new T.Mesh(g, new T.ShaderMaterial({vertexShader: CITY_V, fragmentShader: stagedAdd(CITY_F), uniforms: Object.assign(this.cityU, STAGE)})); m.frustumCulled = false; m.renderOrder = -5; this.scene.add(m); this.cityM = m.material;   // first after the sky, so over a backdrop its depth is in place before motes and plates
      this.cityCount = info.length/4; this.buildings = []; for (let k = 0; k < info.length/4; k++) this.buildings.push({x: boxes[k*4], z: boxes[k*4+1], w: boxes[k*4+2], d: boxes[k*4+3], h: info[k*4]});
      // the street lights: one light every 'spacing' metres along every street, as static motes (the electric grid)
      if (c.lights) { const L = c.lights, pts = []; const sp = L.spacing || 14, y = L.y || 6;
        const inAv = z => Math.abs(z - av.z) < av.width/2;   // the avenue is lit only by its own row(s): side-street lamps stop at its kerbs (r9 review B3: they made a grid of dots across it)
        for (let bx = x0 - st/2; bx <= x1; bx += bw + st) for (let z = z0; z <= z1; z += sp) if (!inAv(z)) pts.push([bx, y, z]);
        for (let bz = z0 - st/2; bz <= z1; bz += bd + st) if (!inAv(bz)) for (let x = x0; x <= x1; x += sp) pts.push([x, y, bz]);
        for (let x = x0; x <= x1; x += sp*(L.avenueStep || 0.5)) { if (L.median) pts.push([x, y, av.z]); else { pts.push([x, y, av.z - av.width/2 + (L.inset || 0)]); pts.push([x, y, av.z + av.width/2 - (L.inset || 0)]); } }
        if (this.groundU) { this.groundU.uGrid.value.set(x0 - st/2, bw + st, z0 - st/2, bd + st); this.groundU.uLamp.value.set(sp, (this.n.ground || {}).poolRadius || 5, av.z - av.width/2 + (L.inset || 0), av.z + av.width/2 - (L.inset || 0)); this.groundU.uLampO.value.set(x0, z0); this.groundU.uAv.value.set(av.z, av.width/2); if (L.median) this.groundU.uLamp.value.z = this.groundU.uLamp.value.w = av.z; }
        this.lights = this.buildPop({id: '_lights', count: pts.length, color: L.color || '#8fb3ff', hot: L.hot || '#dfe8ff', size: L.size || 0.5, streak: 0, gain: L.gain, start: {kind: 'points', points: pts, alpha: 1}, static: true}); }
    }
    // points on building faces inside a box (x0, x1, z0, z1), on the face toward 'face' (+z by default): where people's writing comes from
    facadePoints(st, N) {
      const [x0, x1, z0, z1] = st.box; const B = this.buildings.filter(b => b.x >= x0 && b.x <= x1 && b.z >= z0 && b.z <= z1).sort((a, b) => a.x - b.x || a.z - b.z);
      const out = []; const per = Math.ceil(N/Math.max(1, B.length));
      for (let k = 0; k < per; k++) for (const b of B) { const f = (k + 1)/(per + 1); const u = ((k*0.618) % 1) - 0.5;
        out.push([b.x + u*b.w*0.8, Math.max(3, b.h*f), b.z + (st.face || 1)*(b.d/2 + 0.5)]); }
      return out.slice(0, N);
    }
    buildPop(p) {
      const pop = p.static ? null : new Population(p, this.film, this); const N = p.count;
      const q = new T.InstancedBufferGeometry(); q.setAttribute('corner', new T.BufferAttribute(new Float32Array([-1, -1, 1, -1, 1, 1, -1, 1]), 2)); q.setIndex([0, 1, 2, 0, 2, 3]);
      const iPos = new T.InstancedBufferAttribute(new Float32Array(N*3), 3), iVel = new T.InstancedBufferAttribute(new Float32Array(N*3), 3), iA = new T.InstancedBufferAttribute(new Float32Array(N), 1), iS = new T.InstancedBufferAttribute(new Float32Array(N).fill(1), 1), iT = new T.InstancedBufferAttribute(new Float32Array(N), 1);
      iPos.setUsage(T.DynamicDrawUsage); iVel.setUsage(T.DynamicDrawUsage); iA.setUsage(T.DynamicDrawUsage); iS.setUsage(T.DynamicDrawUsage); iT.setUsage(T.DynamicDrawUsage);
      q.setAttribute('iPos', iPos); q.setAttribute('iVel', iVel); q.setAttribute('iA', iA); q.setAttribute('iS', iS); q.setAttribute('iT', iT); q.instanceCount = N;
      if (p.static) { p.start.points.forEach((pt, i) => iPos.setXYZ(i, ...pt)); iA.array.fill(1); }
      const U = {uRes: {value: new T.Vector2(this.film.W, this.film.H)}, uSize: {value: p.size || 0.6}, uStreak: {value: p.streak ?? 0.08}, uMaxStreak: {value: p.maxStreak ?? 6}, uMinPx: {value: p.minPx ?? 1.3}, uMaxPx: {value: p.maxPx ?? 7}, uNear: {value: new T.Vector2(6, 16)}, uFog: {value: 0},
        uCol: {value: col(p.color || '#f2a64a')}, uHot: {value: col(p.hot || '#ffcf7a')}, uTint: {value: col(p.tint || p.color || '#f2a64a')}, uTintHot: {value: col(p.tintHot || p.tint || p.hot || '#ffcf7a')}, uGain: {value: 1}, uCore: {value: p.core ?? 1}, uSoft: {value: p.soft ?? 1}};
      const m = new T.Mesh(q, new T.ShaderMaterial({vertexShader: MOTE_V, fragmentShader: MOTE_F, uniforms: U, transparent: true, depthWrite: false, blending: T.AdditiveBlending}));
      m.frustumCulled = false; m.renderOrder = 5; this.scene.add(m);
      return {spec: p, pop, mesh: m, U, iPos, iVel, iA, iS, iT};
    }
    buildPlate(p) {
      const img = this.film.images.get(p.asset); const tex = new T.Texture(img); tex.colorSpace = T.SRGBColorSpace; tex.needsUpdate = true; tex.anisotropy = 4;
      const m = new T.Mesh(new T.PlaneGeometry(1, 1), new T.MeshBasicMaterial({map: tex, transparent: true, depthWrite: p.depthWrite ?? true, toneMapped: false, alphaTest: p.alphaTest ?? 0.02, color: (p.tint ? new T.Color(p.tint) : new T.Color(1, 1, 1)).multiplyScalar(p.gain ?? 1), fog: p.fog ?? true, blending: p.blend === 'add' ? T.AdditiveBlending : T.NormalBlending}));
      // blend 'add': light that adds to what is behind it (a glow over a lit district), never a surface
      if (!p.figure) m.material.onBeforeCompile = sh => { Object.assign(sh.uniforms, STAGE); sh.fragmentShader = STAGE_GLSL + '\n' + sh.fragmentShader.replace('#include <dithering_fragment>', '#include <dithering_fragment>\n  gl_FragColor.rgb = stageGrade(gl_FragColor.rgb);'); };
      m.scale.set(p.size[0], p.size[1], 1); m.position.set(...p.at);
      // yaw turns the plate about the vertical; pitch tilts it about its own horizontal axis (90: faces down, a ceiling; -90: faces up, a roof)
      if (p.order != null) m.renderOrder = p.order;   // order: draw before (negative) or after other see-through things (a cloud's body drawn under the motes inside it)
      m.rotation.order = 'YXZ'; if (p.yaw) m.rotation.y = p.yaw*Math.PI/180; if (p.pitch) m.rotation.x = p.pitch*Math.PI/180; this.scene.add(m); return {spec: p, mesh: m};
    }
    update(t) {
      const n = this.n, c = n.camera;
      const tg = sample(c.target, t), p = camPos(c, t, tg); this.cam.position.set(...p); this.cam.up.set(0, 1, 0); this.cam.lookAt(...tg);
      const roll = sample(c.roll, t, 0); if (roll) this.cam.rotateZ(roll*Math.PI/180);
      this.cam.fov = sample(c.fov, t, 40); this.cam.updateProjectionMatrix(); this.cam.updateMatrixWorld();
      const fog = n.fog || {}; const fd = sample(fog.density, t, 0.0004);
      this.groundU.uFog.value = fd; if (this.lights) this.groundU.uPool.value = sample(this.lights.spec.gain, t, 1)*((this.n.ground || {}).pool ?? 0);
      if (this.cityU) { const w = (n.city.windows || {}); this.cityU.uFog.value = fd; this.cityU.uWinGain.value = sample(w.gain, t, 1); this.cityU.uLit.value = sample(w.lit, t, 0.3); this.cityU.uLitK.value = w.litScale ?? 1;
        if (w.wave) { const W = w.wave; const c0 = Array.isArray(W.center[0]) ? sample(W.center, t, [0, 0]) : W.center; this.cityU.uWave.value.set(c0[0], c0[1], sample(W.radius, t, -1), sample(W.lit, t, 0.6)); } this.cityU.uWaveCold.value = sample(w.waveCold, t, 0);
        this.cityU.uDistGain.value.set(1, sample(w.coldGain, t, 1), sample(w.coldLit, t, 0), 0);
        const tint = n.city.tint; if (tint) { this.cityU.uTint.value = col(tint.color); this.cityU.uTintZone.value.set(...sample(tint.zone, t, [0, 0, 0, 0])); this.cityU.uTintGain.value = sample(tint.gain, t, 0); } }
      const st = n.stage || {}; STAGE.uSSat.value = sample(st.saturation, t, 1); STAGE.uSCon.value = sample(st.contrast, t, 1); STAGE.uSKnee.value = sample(st.knee, t, 1); STAGE.uSSlope.value = st.kneeSlope ?? 0.25; STAGE.uSSoft.value = sample(st.soften, t, 0);
      if (!STAGE.uSMid.value) STAGE.uSMid.value = col(st.mid || '#808080');
      if (this.grade) this.grade.set(t, n.grade);
      if (n.bloom) { this.bloom.strength = sample(n.bloom.strength, t, 0.55); this.bloom.radius = n.bloom.radius ?? 0.35; this.bloom.threshold = n.bloom.threshold ?? 0.2; }
      const all = this.lights ? this.pops.concat([this.lights]) : this.pops;
      for (const P of all) {
        const s = P.spec; P.U.uFog.value = fd*(s.fogScale ?? 1); P.U.uGain.value = sample(s.gain, t, 1); P.U.uSize.value = sample(s.size, t, 0.6); if (s.near) P.U.uNear.value.set(...sample(s.near, t, [6, 16]));
        P.mesh.visible = P.U.uGain.value > 0.001 && (!s.time || (t >= s.time[0] && t <= s.time[1]));
        if (!P.pop || !P.mesh.visible) continue;
        P.pop.seek(t); P.iPos.array.set(P.pop.pos); P.iVel.array.set(P.pop.vel); P.iA.array.set(P.pop.alpha); P.iS.array.set(P.pop.size); P.iT.array.set(P.pop.tint);
        P.iPos.needsUpdate = P.iVel.needsUpdate = P.iA.needsUpdate = P.iS.needsUpdate = P.iT.needsUpdate = true; }
      // backdrop (JSON "backdrops": [{asset, time: [t0, t1], start}]): a place rendered elsewhere from this same camera (Blender, tools/blender/)
      // shown behind everything; while it shows, the sky is hidden and the city and the street keep their depth (so motes and plates pass
      // behind buildings) but add only their own light (lit windows, lamp pools), which the JSON still animates
      const bd = (n.backdrops || []).find(b => t >= b.time[0] && t < b.time[1] && b._img);
      if (bd && !this.bdQuad) { this.bdTex = new T.Texture(); this.bdTex.colorSpace = T.NoColorSpace; this.bdTex.minFilter = T.LinearMipmapLinearFilter; this.bdTex.generateMipmaps = true;
        this.bdU = Object.assign({tMap: {value: this.bdTex}}, STAGE);
        this.bdQuad = new T.Mesh(new T.PlaneGeometry(2, 2), new T.ShaderMaterial({vertexShader: BD_V, fragmentShader: staged(BD_F), uniforms: this.bdU, depthTest: false, depthWrite: false}));
        this.bdQuad.frustumCulled = false; this.bdQuad.renderOrder = -20; this.scene.add(this.bdQuad); }
      if (bd) { if (this.bdTex.image !== bd._img) { const o = this.bdTex.image; if (o && (o.width !== bd._img.width || o.height !== bd._img.height)) this.bdTex.dispose();   // round 15 review B8: the GPU keeps the first frame's size, so a frame of another size was drawn wrong until the next fresh start; a size change re-allocates
        this.bdTex.image = bd._img; this.bdTex.needsUpdate = true; } this.bdQuad.visible = true; }
      else if (this.bdQuad) this.bdQuad.visible = false;
      this.scene.background = null;
      const only = bd ? 1 : 0; this.sky.visible = !bd;
      if (this.cityU && this.cityU.uOnly.value !== only) { this.cityU.uOnly.value = only; this.cityM.colorWrite = !bd; this.cityM.needsUpdate = true; }   // the render carries the lit rooms (the same JSON tracks drive them in Blender); the city here keeps only its depth
      if (this.groundU.uOnly.value !== only) { this.groundU.uOnly.value = only; this.groundM.blending = bd ? T.AdditiveBlending : T.NormalBlending; this.groundM.transparent = !!bd; this.groundM.needsUpdate = true; }
      for (const L of this.plates) { const s = L.spec; const o = sample(s.opacity, t, 1); L.mesh.visible = o > 0.003; L.mesh.material.opacity = o; if (s.tracks && s.tracks.at) L.mesh.position.set(...sample(s.tracks.at, t));
        // tracks.size [[t, [w, h]], ...]: a plate that grows or shrinks (a cloud swelling); billboard: true turns it to face the camera
        // every frame (a soft body with no sides, such as a cloud, seen from anywhere), keeping its own up as the world's up
        if (s.tracks && s.tracks.size) { const z = sample(s.tracks.size, t); L.mesh.scale.set(z[0], z[1], 1); }
        if (s.billboard && L.mesh.visible) { const cp = this.cam.position, mp = L.mesh.position; L.mesh.rotation.set(0, Math.atan2(cp.x - mp.x, cp.z - mp.z), 0, 'YXZ');
          if (s.billboard === 'full') L.mesh.rotation.x = -Math.atan2(cp.y - mp.y, Math.hypot(cp.x - mp.x, cp.z - mp.z)); } }
    }
    render(t) { this.update(t); this.composer.render(); }
    project(q) { const v = new T.Vector3(...q).project(this.cam); const z = new T.Vector3(...q).applyMatrix4(this.cam.matrixWorldInverse).z;
      if (z > -0.1) return null; return [(v.x + 1)/2*this.film.W, (1 - v.y)/2*this.film.H, -z]; }
    agent(popId, i) { const P = this.pops.find(p => p.spec.id === popId); if (!P) return null; return [P.pop.pos[i*3], P.pop.pos[i*3+1], P.pop.pos[i*3+2], P.pop.alpha[i]]; }
  }

  // node "world": draws the 3D world (full frame) into the 2D canvas, and leaves its camera for "pin" nodes
  nodes.world = function(ctx, n) {
    const t = this._now; if (!n._w) n._w = new World(this, n);
    n._w.render(t); this.world = n._w;
    ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.drawImage(n._w.canvas, 0, 0); ctx.restore();
  };
  // node "pin": its children are drawn with their origin at a 3D point seen by the world camera (labels that stay on things)
  // at3d: a point, a track of points, or {pop, agent} (a mote). scaleWithDepth: [reference distance] scales the children like the world.
  nodes.pin = function(ctx, n, t, g, alpha) {
    const w = this.world; if (!w) return; let q;
    if (n.at3d && !Array.isArray(n.at3d) && n.at3d.pop) {   // (an array has a .pop method, so test for an object first)
      const P = w.pops.find(p => p.spec.id === n.at3d.pop); if (!P) return; let i = n.at3d.agent;
      if (n.at3d.phase) { const ph = P.pop.phases.find(x => x.id === n.at3d.phase); if (!ph || !ph._agentAt) return; i = ph._agentAt[n.at3d.k]; if (i === undefined) return; }
      const a = w.agent(n.at3d.pop, i); if (!a) return; q = a.slice(0, 3); if (n.at3d.offset) q = q.map((v, j) => v + n.at3d.offset[j]); }
    else q = (Array.isArray(n.at3d) && typeof n.at3d[0] === "number") ? n.at3d : sample(n.at3d, t);
    const pr = w.project(q); if (!pr) return;
    ctx.save(); ctx.translate(pr[0], pr[1]); if (n.scaleWithDepth) { const k = n.scaleWithDepth/pr[2]; ctx.scale(k, k); }
    for (const c of (n.pinned || [])) this.node(ctx, c, t, alpha);
    ctx.restore();
  };
  Q.World = World; Q.Population = Population; Q.shapePoints = shapePoints;
})();
