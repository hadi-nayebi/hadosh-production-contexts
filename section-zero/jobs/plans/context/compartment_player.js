  // ---- compartments: generic timing-chain resolver + visual mapping (no film-specific names) ----
  // A compartment doc is {units:[{id, visual:{assets,carry,background?}, beats:[{id, audio, visual}]}]}
  // (or one unit). Audio is the only stored time source: beat open = previous open + derived length
  // (lead+take+tail, or silent_s) + pause_after_s; a word point = open + lead_s + t0 (end: t1 clamped
  // to the take); voice_end = open + lead_s + max t1. Every visual event is a number (beat-local),
  // {word, off, edge?}, {voice_end, off} or {ref:"<node>.<start|end|peak|key:n>", off}; off is a
  // number or "std:<name>" looked up in the standards table passed in. Refs resolve by memoised DFS;
  // a cycle, a dangling ref, a ref into another beat without a declared carry span, an unknown std
  // name, or a chain ending on "carry" is refused. Pure function of its inputs.
  function compartmentStandards(table) {
    const src = (table && table.standards) || table || {}, out = {};
    for (const [k, v] of Object.entries(src)) out[k] = typeof v === 'number' ? v : v.off_s;
    return out;
  }
  function compartmentAudio(beat) {
    const a = beat.audio || {};
    if (a.silent_s !== undefined || a.hold_s !== undefined)
      return { dur: +(a.silent_s !== undefined ? a.silent_s : a.hold_s), words: {}, voiceEnd: null, pause: a.pause_after_s || 0 };
    const lead = a.lead_s || 0, take = a.take_dur_s || 0, words = {};
    for (const w of ((a.words || {}).items || [])) words[w.id] = [lead + w.t0, lead + Math.min(w.t1, take)];
    const ends = Object.values(words).map(w => w[1]);
    return { dur: lead + take + (a.tail_s || 0), words, voiceEnd: ends.length ? Math.max(...ends) : lead + take, pause: a.pause_after_s || 0 };
  }
  function compartmentMerge(base, over) {  // variant inherits: deep merge, per-key replace
    if (!over || typeof over !== 'object' || Array.isArray(over)) return over === undefined ? base : over;
    const out = Object.assign({}, base);
    for (const [k, v] of Object.entries(over)) if (k !== 'inherits') out[k] = compartmentMerge(out[k], v);
    return out;
  }
  function compartmentVisual(beat) {
    const vis = beat.visual || {}, variants = vis.variants || {};
    let active = vis.active_variant && variants[vis.active_variant];
    if (!active) return vis;
    const chain = [];
    while (active) { chain.unshift(active); active = active.inherits && variants[active.inherits]; }
    let merged = Object.assign({}, vis); delete merged.variants; delete merged.active_variant;
    for (const v of chain) merged = compartmentMerge(merged, v);
    return merged;
  }
  function compartmentPoints(vis) {
    const pts = {};
    for (const l of vis.layers || []) {
      const p = {};
      if (Array.isArray(l.time) && l.time.length === 2) { p.start = l.time[0]; p.end = l.time[1]; }
      if ('at' in l) p.peak = l.at;
      if (l.id !== undefined) pts[l.id] = p;
    }
    if (vis.camera && Array.isArray(vis.camera.keys))
      pts.camera = Object.fromEntries(vis.camera.keys.map((k, i) => ['key:' + i, k.at]).filter(([, v]) => v !== undefined));
    return pts;
  }
  function resolveCompartments(doc, standardsTable) {
    const stds = compartmentStandards(standardsTable);
    const units = doc.units || (doc.unit && doc.unit.beats ? [doc.unit] : [doc]);
    const out = { duration: 0, units: [] };
    let open = 0;
    for (const unit of units) {
      const beats = unit.beats || [], ids = beats.map(b => b.id);
      const audio = {}, points = {}, opens = {}, durations = {};
      for (const b of beats) {
        audio[b.id] = compartmentAudio(b); opens[b.id] = open; durations[b.id] = audio[b.id].dur;
        points[b.id] = compartmentPoints(compartmentVisual(b));
        open += audio[b.id].dur + audio[b.id].pause;
      }
      const carry = ((unit.visual || {}).carry) || [], memo = new Map(), path = [];
      const offOf = v => {
        const o = v && typeof v === 'object' ? (v.off === undefined ? 0 : v.off) : 0;
        if (typeof o === 'string') {
          if (!o.startsWith('std:') || !(o.slice(4) in stds)) throw Error('compartments: unknown offset standard ' + o);
          return stds[o.slice(4)];
        }
        return +o || 0;
      };
      const owner = (bid, node) => {
        if (points[bid] && node in points[bid]) return bid;
        const i = ids.indexOf(bid);
        for (const c of carry)
          if (c.node === node && ids.indexOf(c.from) <= i && i <= ids.indexOf(c.until) && points[c.from] && node in points[c.from]) return c.from;
        if (ids.some(id => node in points[id])) throw Error('compartments: ref to ' + node + ' in another beat without a declared carry span');
        throw Error('compartments: dangling ref ' + node);
      };
      const expr = (bid, v) => {
        if (v === 'carry' || v === undefined || v === null) throw Error('compartments: chain does not terminate at a word / beat open / voice end');
        if (typeof v === 'number') return opens[bid] + v;
        if (v.word !== undefined) {
          const w = audio[bid].words[v.word];
          if (!w) throw Error('compartments: no word ' + v.word + ' in beat ' + bid);
          return opens[bid] + (v.edge === 'end' ? w[1] : w[0]) + offOf(v);
        }
        if (v.voice_end !== undefined)
          return opens[bid] + (audio[bid].voiceEnd || 0) + ('off' in v ? offOf(v) : (typeof v.voice_end === 'number' ? v.voice_end : 0));
        if (v.ref !== undefined) {
          const i = v.ref.lastIndexOf('.');
          return point(owner(bid, v.ref.slice(0, i)), v.ref.slice(0, i), v.ref.slice(i + 1)) + offOf(v);
        }
        throw Error('compartments: unrecognised time expression ' + JSON.stringify(v));
      };
      const point = (bid, node, pt) => {
        const key = bid + '\u0000' + node + '\u0000' + pt;
        if (memo.has(key)) return memo.get(key);
        if (path.includes(key)) throw Error('compartments: timing chain cycle ' + path.concat(key).join(' -> '));
        const pts = (points[bid] || {})[node];
        if (!pts || !(pt in pts)) throw Error('compartments: dangling ref ' + node + '.' + pt);
        path.push(key);
        try { const val = expr(bid, pts[pt]); memo.set(key, val); return val; } finally { path.pop(); }
      };
      const resolvedBeats = {};
      for (const b of beats) {
        const local = {};
        for (const [node, pts] of Object.entries(points[b.id]))
          for (const pt of Object.keys(pts)) if (pts[pt] !== 'carry') local[node + '.' + pt] = point(b.id, node, pt) - opens[b.id];
        resolvedBeats[b.id] = { open: opens[b.id], duration: durations[b.id], points: local };
      }
      out.units.push({ id: unit.id, beats: resolvedBeats });
    }
    out.duration = open;
    return out;
  }
  // Generic mapping to existing node kinds: background/layer asset -> image node, layer with
  // space/prims -> space3d node, layer.node passes through with its resolved time, a pulse layer
  // -> a pulse signal at its peak, camera keys -> a named camera track of [time, pose] keys.
  // A doc without units is returned unchanged (identity: existing scenes render as before).
  function compartmentsToScene(doc, standardsTable) {
    if (!doc || (!doc.units && !(doc.unit && doc.unit.beats))) return doc;
    const resolved = resolveCompartments(doc, standardsTable);
    const units = doc.units || [doc.unit], assets = {}, children = [], signals = {}, cameras = {};
    units.forEach((unit, ui) => {
      for (const [id, a] of Object.entries(((unit.visual || {}).assets) || {})) assets[id] = { src: a.path || a.src, sha256: a.sha256 };
      for (const beat of unit.beats || []) {
        const vis = compartmentVisual(beat), R = resolved.units[ui].beats[beat.id];
        const at = (node, pt, fallback) => R.points[node + '.' + pt] !== undefined ? R.open + R.points[node + '.' + pt] : fallback;
        const bg = vis.background || (unit.visual || {}).background;
        if (bg && bg.asset) children.push({ id: beat.id + ':background', type: 'image', asset: bg.asset, time: [R.open, R.open + R.duration] });
        for (const l of vis.layers || []) {
          const t = [at(l.id, 'start', R.open), at(l.id, 'end', R.open + R.duration)];
          if (l.role === 'pulse' && R.points[l.id + '.peak'] !== undefined)
            signals[l.id] = { type: 'pulse', at: R.open + R.points[l.id + '.peak'] };
          if (l.node) children.push(Object.assign({}, l.node, { id: l.id, time: t }));
          else if (l.space || l.prims) children.push({ id: l.id, type: 'space3d', space: l.space, prims: l.prims, box: l.box, time: t });
          else if (l.asset) children.push({ id: l.id, type: 'image', asset: l.asset, box: l.box, time: t });
        }
        if (vis.camera && Array.isArray(vis.camera.keys))
          cameras[beat.id] = { move: vis.camera.move, keys: vis.camera.keys.map((k, i) => [at('camera', 'key:' + i, R.open), k.pose]) };
      }
    });
    return { format: 'muse-scene/2', fps: doc.fps || 30, size: doc.size || [1920, 1080], duration: resolved.duration,
             background: doc.background || '#000', assets, signals, cameras,
             root: { id: 'root', type: 'group', children }, resolved };
  }
