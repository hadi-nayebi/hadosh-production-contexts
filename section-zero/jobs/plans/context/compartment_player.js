// ---- compartments/3: generic timing-chain resolver + visual mapping (no film-specific names) ----
// One file per unit: {schema:"compartments/3", unit:{id, visual:{background,assets,nodes?},
// sfx?, nodes?, beats:[{id, audio, sfx?, visual:{background? (override), camera, layers}}]}}
// Root: {schema:"compartments/3", video:{units:[{id, include}], music:{...one track...}}} —
// included unit docs are supplied by the caller (loader callback or id->doc map); this file does
// no I/O. Legacy {units:[<unit>, ...]} inline docs are also accepted.
// Audio is the only stored time source. Beat duration = dur_s if declared, else
// lead_s + take_dur_s + tail_s (silent beat: silent_s); beat open = previous open + duration +
// pause_after_s; units laid end to end in root order. Every time value is a number relative to
// its container (beat element -> beat open, unit element -> unit open) or a pointer to a timed
// element in the SAME unit: {word, edge:onset|end, off}, {take, edge:start|end, off},
// {open, off} (alias ["@<beat>", off]), {voice_end:true, off} (own beat),
// {ref:"<element>.<start|end|at|peak|key:n>", off} (visual layer / SFX / camera event;
// "camera.key:n" is beat-local shorthand). off is a number or "std:<name>" from the standards
// table passed in. Cycles, dangling/wrong-type pointers, unknown standards and chains that
// never reach a timed source are refused (thrown). Pure function of its inputs; resolution
// mirrors the generic core resolver (unit-relative points, beat-local beat points).
function compartmentStandards(table) {
  const src = (table && table.standards) || table || {}, out = {};
  for (const [k, v] of Object.entries(src))
    if (typeof v === 'number') out[k] = v; else if (v && typeof v.off_s === 'number') out[k] = v.off_s;
  return out;
}
function compartmentAudio(beat) {
  const a = beat.audio || {}, pause = a.pause_after_s || 0;
  if (a.silent_s !== undefined)
    return { dur: beat.dur_s !== undefined ? +beat.dur_s : +a.silent_s, lead: 0, takeDur: 0,
             words: {}, voiceEnd: null, pause, silent: true };
  const lead = a.lead_s || 0, take = a.take_dur_s || 0, words = {};
  for (const w of ((a.words || {}).items || [])) words[w.id] = [lead + w.t0, lead + Math.min(w.t1, take)];
  const ends = Object.values(words).map(w => w[1]);
  return { dur: beat.dur_s !== undefined ? +beat.dur_s : lead + take + (a.tail_s || 0), lead,
           takeDur: take, words, voiceEnd: ends.length ? Math.max(...ends) : lead + take,
           pause, silent: false };
}
function compartmentPoints(el, kind) {
  const p = {};
  if (kind === 'visual' || kind === 'node') {
    if (Array.isArray(el.time) && el.time.length === 2) { p.start = el.time[0]; p.end = el.time[1]; }
    if ('at' in el) p.peak = p.at = el.at;
  } else if (kind === 'sfx') {
    if ('at' in el) p.at = p.start = el.at;
    if (el.span && 'end' in el.span) p.end = el.span.end;
  } else if (kind === 'camera') {
    (el.keys || []).forEach((k, i) => { if ('at' in k) p['key:' + i] = k.at; });
  }
  return p;
}
// Normalise any accepted doc shape to {video, unitDocs:[unit,...]}. `loadUnit(entry)` returns a
// unit doc ({unit:{...}} or the unit itself) for a root include entry; a plain id->doc map also works.
function compartmentUnits(doc, loadUnit) {
  const asUnit = d => (d && d.unit && Array.isArray(d.unit.beats)) ? d.unit : d;
  if (doc && doc.video && Array.isArray(doc.video.units))
    return { video: doc.video, units: doc.video.units.map(e => {
      const d = typeof loadUnit === 'function' ? loadUnit(e)
        : loadUnit && (loadUnit[e.id] || loadUnit[e.include]);
      if (!d) throw Error('compartments: no unit doc supplied for include ' + (e.include || e.id));
      return asUnit(d);
    }) };
  if (doc && doc.unit && Array.isArray(doc.unit.beats)) return { video: {}, units: [doc.unit] };
  if (doc && Array.isArray(doc.units)) return { video: doc.video || {}, units: doc.units.map(asUnit) };
  return null;
}
function resolveUnit(unit, stds) {
  const beats = unit.beats || [], audio = {}, opens = {}, words = {};  // words: id -> beat id
  let t = 0;
  for (const b of beats) {
    audio[b.id] = compartmentAudio(b); opens[b.id] = t;
    for (const wid of Object.keys(audio[b.id].words)) words[wid] = b.id;
    t += audio[b.id].dur + audio[b.id].pause;
  }
  const el = {};  // id -> {kind, bid|null, el, pts}
  const add = (id, kind, bid, e) => { if (id !== undefined && !(id in el)) el[id] = { kind, bid, el: e, pts: compartmentPoints(e, kind) }; };
  for (const b of beats) {
    const vis = b.visual || {};
    for (const l of vis.layers || []) add(l.id, 'visual', b.id, l);
    for (const s of b.sfx || []) add(s.id, 'sfx', b.id, s);
    if (vis.camera && typeof vis.camera === 'object') add(b.id + '.camera', 'camera', b.id, vis.camera);
  }
  for (const n of ((unit.visual || {}).nodes || [])) add(n.id, 'node', null, n);
  for (const n of unit.nodes || []) add(n.id, 'node', null, n);
  for (const s of unit.sfx || []) add(s.id, 'sfx', null, s);
  const offOf = v => {
    const o = Array.isArray(v) ? v[1] : (v.off === undefined ? 0 : v.off);
    if (typeof o === 'string') {
      if (!o.startsWith('std:') || !(o.slice(4) in stds)) throw Error('compartments: unknown offset standard ' + o);
      return stds[o.slice(4)];
    }
    if (typeof o !== 'number') throw Error('compartments: offset is not a number or std: name: ' + JSON.stringify(o));
    return o;
  };
  const memo = new Map(), path = [];
  const expr = (bid, v) => {  // -> unit-relative seconds
    const base = bid ? opens[bid] : 0;
    if (typeof v === 'number') return base + v;
    if (Array.isArray(v) && v.length === 2 && typeof v[0] === 'string' && v[0].startsWith('@'))
      v = { open: v[0].slice(1), off: v[1] };
    if (!v || typeof v !== 'object') throw Error('compartments: chain does not terminate at a word / take / beat open / number');
    if ('unit' in v) throw Error('compartments: pointer outside the unit: ' + JSON.stringify(v.unit));
    if (v.word !== undefined) {
      const wb = words[v.word];
      if (!wb) throw Error('compartments: no word ' + v.word + ' in unit ' + unit.id);
      const edge = v.edge || 'onset';
      if (edge !== 'onset' && edge !== 'end') throw Error('compartments: word edge must be onset|end: ' + edge);
      const w = audio[wb].words[v.word];
      return opens[wb] + (edge === 'end' ? w[1] : w[0]) + offOf(v);
    }
    if (v.take !== undefined || v.open !== undefined) {
      const key = v.take !== undefined ? 'take' : 'open', x = v[key];
      if (!(x in opens)) throw Error('compartments: no beat ' + x + ' in unit ' + unit.id);
      if (key === 'open') return opens[x] + offOf(v);
      if (audio[x].silent) throw Error('compartments: take pointer to silent beat ' + x);
      const edge = v.edge || 'start';
      if (edge !== 'start' && edge !== 'end') throw Error('compartments: take edge must be start|end: ' + edge);
      return opens[x] + audio[x].lead + (edge === 'end' ? audio[x].takeDur : 0) + offOf(v);
    }
    if (v.voice_end !== undefined) {
      if (!bid || audio[bid].silent) throw Error('compartments: voice_end outside a speech beat');
      return opens[bid] + audio[bid].voiceEnd + offOf(v);
    }
    if (v.ref !== undefined) {
      const i = typeof v.ref === 'string' ? v.ref.lastIndexOf('.') : -1;
      if (i < 0) throw Error('compartments: ref is not "<element>.<point>": ' + JSON.stringify(v.ref));
      let node = v.ref.slice(0, i); const pt = v.ref.slice(i + 1);
      if (bid && (bid + '.' + node) in el) node = bid + '.' + node;  // beat-local shorthand (camera)
      if (!(node in el)) throw Error('compartments: dangling ref ' + v.ref);
      if (!(pt in el[node].pts)) throw Error('compartments: ref ' + v.ref + ' has no point ' + pt);
      return point(node, pt) + offOf(v);
    }
    throw Error('compartments: unrecognised time expression ' + JSON.stringify(v));
  };
  const point = (eid, pt) => {
    const key = eid + '\u0000' + pt;
    if (memo.has(key)) return memo.get(key);
    if (path.includes(key)) throw Error('compartments: timing chain cycle ' + path.concat(key).join(' -> '));
    path.push(key);
    try { const val = expr(el[eid].bid, el[eid].pts[pt]); memo.set(key, val); return val; }
    finally { path.pop(); }
  };
  const points = {}, resolvedBeats = {};
  for (const [eid, e] of Object.entries(el))
    for (const pt of Object.keys(e.pts)) points[eid + '.' + pt] = point(eid, pt);
  for (const b of beats) {
    const local = {};
    for (const [eid, e] of Object.entries(el)) if (e.bid === b.id)
      for (const pt of Object.keys(e.pts)) {
        const name = eid.startsWith(b.id + '.camera') ? 'camera.' + pt : eid + '.' + pt;
        local[name] = points[eid + '.' + pt] - opens[b.id];
      }
    resolvedBeats[b.id] = { open: opens[b.id], duration: audio[b.id].dur, points: local };
  }
  return { id: unit.id, duration: t, beats: resolvedBeats, points, elements: el, opens, audio };
}
function resolveCompartments(doc, standardsTable, loadUnit) {
  const norm = compartmentUnits(doc, loadUnit);
  if (!norm) throw Error('compartments: not a compartments doc (no unit / video.units)');
  const stds = compartmentStandards(standardsTable), out = { duration: 0, units: [] };
  let open = 0;
  for (const unit of norm.units) {
    const r = resolveUnit(unit, stds);
    r.open = open;  // film time of the unit opening; r.points stay unit-relative
    out.units.push(r); open += r.duration;
  }
  out.duration = open;
  return out;
}
// Generic mapping to existing node kinds. Unit background = one image node per run of beats
// sharing it (a beat background override breaks the run); layer/node asset -> image node,
// space/prims -> space3d node, layer.node passes through with its resolved time, pulse layer ->
// pulse signal at its peak, SFX -> sfx node at its resolved at/end, camera keys -> a named
// camera track of [time, pose] keys, video music -> ONE continuous track whose anchors resolve
// to unit/beat openings (ducking derived, never stored). A doc that is not a compartment doc
// is returned unchanged (identity: existing scenes render as before).
function compartmentsToScene(doc, standardsTable, loadUnit) {
  const norm = compartmentUnits(doc, loadUnit);
  if (!norm) return doc;
  const resolved = resolveCompartments(doc, standardsTable, loadUnit);
  const assets = {}, children = [], signals = {}, cameras = {};
  norm.units.forEach((unit, ui) => {
    const R = resolved.units[ui], film = (eid, pt, fb) =>
      R.points[eid + '.' + pt] !== undefined ? R.open + R.points[eid + '.' + pt] : fb;
    for (const [id, a] of Object.entries(((unit.visual || {}).assets) || {}))
      assets[id] = { src: a.path || a.src, sha256: a.sha256 };
    // background segments: unit-level background, beat override only where it differs
    let seg = null;
    const flush = () => { if (seg) children.push(seg); seg = null; };
    (unit.beats || []).forEach((beat, bi, all) => {
      const bg = (beat.visual || {}).background || (unit.visual || {}).background;
      const b0 = R.open + R.beats[beat.id].open;
      const b1 = bi + 1 < all.length ? R.open + R.beats[all[bi + 1].id].open : R.open + R.duration;
      const bgVisible = bg && bg.asset && bg.state !== 'invisible';
      if (bgVisible && seg && seg.asset === bg.asset && Math.abs(seg.time[1] - b0) < 1e-9) seg.time[1] = b1;
      else { flush(); if (bgVisible) seg = { id: unit.id + ':background', type: 'image', asset: bg.asset, time: [b0, b1] }; }
    });
    flush();
    const layerNode = (l, bid) => {
      const b0 = bid ? R.open + R.beats[bid].open : R.open;
      const b1 = bid ? b0 + R.beats[bid].duration : R.open + R.duration;
      const t = [film(l.id, 'start', b0), film(l.id, 'end', b1)];
      if (l.role === 'pulse' && R.points[l.id + '.peak'] !== undefined)
        signals[l.id] = { type: 'pulse', at: R.open + R.points[l.id + '.peak'] };
      if (l.node) children.push(Object.assign({}, l.node, { id: l.id, time: t }));
      else if (l.space || l.prims) children.push({ id: l.id, type: 'space3d', space: l.space, prims: l.prims, box: l.box, time: t });
      else if (l.asset) children.push({ id: l.id, type: 'image', asset: l.asset, box: l.box, time: t });
      else children.push({ id: l.id, type: 'group', time: t });
    };
    const sfxNode = (s, bid) => {
      const at = film(s.id, 'at', bid ? R.open + R.beats[bid].open : R.open);
      children.push({ id: s.id, type: 'sfx', asset: s.asset, time: [at, film(s.id, 'end', at)] });
    };
    for (const n of ((unit.visual || {}).nodes || [])) layerNode(n, null);
    for (const n of unit.nodes || []) layerNode(n, null);
    for (const s of unit.sfx || []) sfxNode(s, null);
    for (const beat of unit.beats || []) {
      const vis = beat.visual || {};
      for (const l of vis.layers || []) layerNode(l, beat.id);
      for (const s of beat.sfx || []) sfxNode(s, beat.id);
      if (vis.camera && Array.isArray(vis.camera.keys))
        cameras[beat.id] = { move: vis.camera.move,
          keys: vis.camera.keys.map((k, i) => [film(beat.id + '.camera', 'key:' + i, R.open + R.beats[beat.id].open), k.pose]) };
    }
  });
  let music = null;
  const m = norm.video.music;
  if (m && !Array.isArray(m)) {
    const openings = {};
    for (const R of resolved.units) {
      openings[R.id] = R.open;
      for (const [bid, b] of Object.entries(R.beats)) openings[bid] = R.open + b.open;
    }
    music = { asset: m.asset, track: m.track || 'continuous', ducking: 'derived-from-speech',
      anchors: (m.anchors || []).map(a => {
        const id = typeof a.at === 'string' && a.at.startsWith('@') ? a.at.slice(1) : null;
        if (id === null || !(id in openings)) throw Error('compartments: music anchor is not a unit/beat opening: ' + JSON.stringify(a.at));
        return Object.assign({}, a, { at: openings[id] });
      }) };
  } else if (Array.isArray(m)) throw Error('compartments: music must be ONE track at video level');
  const v = norm.video;
  return { format: 'muse-scene/2', fps: doc.fps || v.fps || 30, size: doc.size || v.size || [1920, 1080],
           duration: resolved.duration, background: doc.background || v.background || '#000',
           assets, signals, cameras, music, master: v.master || doc.master || null,
           root: { id: 'root', type: 'group', children }, resolved };
}
if (typeof module !== 'undefined' && module.exports)
  module.exports = { resolveCompartments, compartmentsToScene, compartmentStandards };
if (typeof window !== 'undefined')
  window.MuseScene = Object.assign(window.MuseScene || {}, { resolveCompartments, compartmentsToScene });
