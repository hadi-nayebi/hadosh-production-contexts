/* Muse scene audio engine (generic, video-agnostic). THE ONLY implementation of a scene's sound mix:
 * the live player plays it in real time and the MP4 recorder (capture/capture2.py) renders it offline
 * through exactly the same graph (buildGraph below) in an OfflineAudioContext. No other mix code exists.
 *
 *   spec.audio  : clips {asset, time:[a,b] (scene s), sourceStart?, gain?, fadeIn?, fadeOut?,
 *                 fadeCurve? ("equalPower" default = quarter-sine, "linear"), gainKeys? [[t,g],...] (scene s)}
 *   spec.music  : one continuous music bus {asset, gain, grid {beat_s, bar_s, downbeat_s, ...},
 *                 edits [{bars:[a,b], at, pre_s?, xfade_beats?, cue? {out_from, in_s?}}], gainKeys? [[t,g],...] (bus level ride, piecewise-linear, held flat outside), fadeOut? {at, dur}, duck? {source, depth_db,
 *                 attack_s, release_s, preroll_s, hold_s, rate_hz}}
 *   spec.master : {gain_db, limiter {ceiling_db, attack_ms, release_ms, oversample?}}
 *   VOICE MODES (generic; doc compiler/v2/VOICE_MODES.md): a clip may carry variants
 *                 voices {<key>: assetId | {asset, gain?, sourceStart?, time?, fadeIn?, fadeOut?, fadeCurve?} | null}
 *                 and spec.voice_modes {default, modes {<mode>: {label, order:[keys tried in turn], expect?: key}}}
 *                 picks one variant per clip (first non-null key of the mode's order; none = clip silent).
 *                 A clip without `voices`, or a scene without `voice_modes`, plays its own `asset` unchanged.
 *
 * Maths:
 *  - Clip: gain x fade-in x fade-out x gainKeys. Fades are 64-point gain tables (quarter-sine for "equalPower",
 *    straight line for "linear") played with setValueCurveAtTime (linear interpolation between points);
 *    gainKeys are piecewise-linear ramps between keys, held flat before the first / after the last key.
 *  - Music bus: segment k plays file time fa - pre .. fb + post placed so bar a's downbeat lands at `at`;
 *    joins are equal-power (64-point quarter-sine) crossfades of xfade_beats beats centred on the join downbeat.
 *    Bus envelope E(t) = gain * gainKeys(t) * 10^(D(t)/20) * fadeOut(t), sampled at duck.rate_hz: D = sidechain-style
 *    auto-duck from the clip spans (merged when closer than hold_s; dB-linear attack after preroll, release),
 *    fadeOut = quarter-sine.
 *  - Master: static gain_db, then a look-ahead brick-wall TRUE-PEAK limiter (AudioWorklet 'muse-limiter'):
 *    peaks are detected on a 4x (oversample) windowed-sinc interpolation of the signal (ITU-R BS.1770 true-peak
 *    style), the gain needed to keep every interpolated peak at or under ceiling_db is held over the look-ahead
 *    window (attack_ms) and smoothed with a box filter of the same length, so the gain is already down when the
 *    delayed peak arrives (never overshoots); recovery is exponential with release_ms. Latency = look-ahead +
 *    interpolator delay; it is compensated (the whole mix is scheduled that much earlier), so picture and sound
 *    stay in sync in both the live player and the render.
 *
 *   Live:    const eng = MuseAudio.create(spec, sceneUrl, {voice?, stream?, startAt?}); await eng.load(onProgress?); await eng.setVoice(mode);
 *            await eng.setSpec(spec1, T?) switches to another timeline of the same scene (A/B variants).
 *            stream: true | {ahead_s, behind_s, first_s, conc, wait_ms} = keep only a window of decoded files around the
 *            playhead (see "streaming" below); startAt = scene time the window starts at before the first start().
 *            eng.missing = sound files not loaded; eng.onlate(id) = called when a timed-out file arrives later (next start uses it)
 *            await eng.start(T) (true; false if superseded); eng.time(); eng.stop(); eng.playing
 *   Offline: const buf = await MuseAudio.renderOffline(spec, sceneUrl, {from?, to?, sampleRate?, voice?});  // AudioBuffer
 *            MuseAudio.wav(buf) -> ArrayBuffer (32-bit float WAV)
 */
(() => {
  'use strict';
  const RATE = 100;                                   // default duck envelope sample rate (Hz)
  const NPT = 64;                                     // points per fade / crossfade gain table
  const qsin = x => Math.sin(Math.PI / 2 * Math.min(1, Math.max(0, x)));
  const lin = x => Math.min(1, Math.max(0, x));
  const keyGain = (keys, t) => {
    if (t <= keys[0][0]) return keys[0][1];
    for (let i = 1; i < keys.length; i++) if (t < keys[i][0]) {
      const [t0, g0] = keys[i - 1], [t1, g1] = keys[i]; return g0 + (g1 - g0) * (t - t0) / Math.max(1e-6, t1 - t0);
    }
    return keys[keys.length - 1][1];
  };

  function musicSegments(m, dur) {
    // edits[k].cue = {out_from, in_s?} (CUE EDIT, generic): segment k's bar-a downbeat sits at `at` (its own grid, not
    // contiguous with k-1); segment k-1 fades out (equal-power) from its downbeat out_from to 0 at `at`, segment k fades
    // in over in_s (default 0.01 s) centred on `at`. Without cue: equal-power crossfade of xfade_beats centred on the join.
    const g = m.grid, E = m.edits || [], out = [];
    const xf = E.map(e => (e.xfade_beats ?? 1) * g.beat_s);
    const win = k => { const e = E[k]; if (e.cue) { const h = (e.cue.in_s ?? 0.01) / 2; return [e.at - h, e.at + h]; }
                       return [e.at - xf[k] / 2, e.at + xf[k] / 2]; };
    E.forEach((e, k) => {
      const [a, b] = e.bars, fa = g.downbeat_s + (a - 1) * g.bar_s, fb = g.downbeat_s + b * g.bar_s;
      const fin = k ? win(k) : null;
      const pre = e.pre_s ?? (k ? e.at - fin[0] : 0);
      const t0 = e.at - pre, tj = e.at + (fb - fa), nx = E[k + 1];
      const fout = !nx ? null : nx.cue ? [nx.cue.out_from, nx.at] : [tj - xf[k + 1] / 2, tj + xf[k + 1] / 2];
      // A preview can end before later score edits. Clip only the playable span,
      // leaving the original crossfade envelopes unchanged at the cut.
      const t1 = Math.min(dur, fout ? fout[1] : dur), f0 = fa - pre;
      if (t1 > Math.max(0, t0, t0 - f0)) out.push({ t0, t1, f0, fin, fout });
    });
    return out;
  }
  function duckSpans(clips, hold) {
    const sp = clips.map(c => [c.time[0], c.time[1]]).sort((p, q) => p[0] - q[0]), out = [];
    for (const [s0, s1] of sp) {
      if (out.length && s0 - out[out.length - 1][1] < hold) out[out.length - 1][1] = Math.max(out[out.length - 1][1], s1);
      else out.push([s0, s1]);
    }
    return out;
  }
  function musicEnvelope(m, clips) {                  // returns E(t)
    const d = m.duck || null, spans = d ? duckSpans(clips, d.hold_s || 0) : [];
    return t => {
      let D = 0;
      if (d) for (const [s0, s1] of spans) {
        const a0 = s0 - d.preroll_s, a1 = a0 + d.attack_s, r1 = s1 + d.release_s;
        const v = t < a0 ? 0 : t < a1 ? d.depth_db * (t - a0) / d.attack_s : t <= s1 ? d.depth_db
          : t < r1 ? d.depth_db * (1 - (t - s1) / d.release_s) : 0;
        if (v < D) D = v;
      }
      let E = (m.gain ?? 1) * Math.pow(10, D / 20);
      if (m.gainKeys && m.gainKeys.length) E *= keyGain(m.gainKeys, t);   // JSON level-match ride on the bus (e.g. dip at a loud section join, recover over bars)
      const fo = m.fadeOut;
      if (fo && t >= fo.at) E *= qsin((fo.at + fo.dur - t) / fo.dur);
      return E;
    };
  }

  // ------------------------------------------------------------------ true-peak look-ahead limiter (AudioWorklet)
  const TAPS = 12;                                     // interpolator taps per phase (windowed sinc, +-6 samples)
  const LIMITER_SRC = `
  class MuseLimiter extends AudioWorkletProcessor {
    constructor(o) {
      super(); const p = o.processorOptions || {};
      this.c = Math.pow(10, (p.ceiling_db ?? -1) / 20);
      const L = this.L = Math.max(1, Math.round((p.attack_ms ?? 5) / 1000 * sampleRate));   // look-ahead (samples)
      this.rel = Math.exp(-1 / Math.max(1, (p.release_ms ?? 50) / 1000 * sampleRate));
      const os = this.os = Math.max(1, p.oversample ?? 4), T = this.T = ${TAPS};
      this.ph = [];                                   // polyphase windowed-sinc: phase k = point (newest - T/2 + 1 - k/os)
      for (let k = 0; k < os; k++) {
        const h = new Float64Array(T); let s = 0;
        for (let j = 0; j < T; j++) {
          const x = j - T / 2 + k / os;               // distance of tap j from the interpolation point
          const w = 0.5 + 0.5 * Math.cos(Math.PI * x / (T / 2 + 1));
          h[j] = (Math.abs(x) < 1e-9 ? 1 : Math.sin(Math.PI * x) / (Math.PI * x)) * w; s += h[j];
        }
        for (let j = 0; j < T; j++) h[j] /= s; this.ph.push(h);
      }
      // detection index n covers the interval (s, s+1] with s = n - T/2 ... ; audio is delayed by L + T/2 samples so
      // the gain at the output of sample s already bounds the intervals on both sides of it (see header).
      this.N = L + T / 2 + 1; this.di = 0; this.hist = null; this.hi = 0; this.dly = null;
      const W = L + 1, Q = this.Q = W + 2;            // sliding minimum over the last W+1 targets (monotonic deque)
      this.W = W; this.dq = new Float64Array(Q); this.dv = new Float64Array(Q); this.qh = 0; this.qt = 0; this.n = 0;
      this.state = 1; this.box = new Float64Array(L + 1).fill(1); this.bi = 0; this.bsum = L + 1;
    }
    process(inputs, outputs) {
      const inp = inputs[0], out = outputs[0], C = out.length, F = out[0].length, T = this.T, L = this.L, Q = this.Q;
      if (!this.hist) { this.hist = Array.from({ length: C }, () => new Float64Array(2 * T));
                        this.dly = Array.from({ length: C }, () => new Float64Array(this.N)); }
      for (let i = 0; i < F; i++) {
        let pk = 0; const hi = this.hi;
        for (let ch = 0; ch < C; ch++) {
          const x = inp.length ? (inp[Math.min(ch, inp.length - 1)][i] || 0) : 0, h = this.hist[ch];
          h[hi] = x; h[hi + T] = x;                     // doubled ring: h[hi+1 .. hi+T] = last T samples, oldest first
          for (let k = 0; k < this.os; k++) {
            const f = this.ph[k]; let y = 0;
            for (let j = 0; j < T; j++) y += f[j] * h[hi + 1 + j];
            const a = y < 0 ? -y : y; if (a > pk) pk = a;
          }
          this.dly[ch][this.di] = x;
        }
        this.hi = (hi + 1) % T;
        const tg = pk > this.c ? this.c / pk : 1, n = this.n++;
        while (this.qt > this.qh && this.dv[(this.qt - 1) % Q] >= tg) this.qt--;
        this.dq[this.qt % Q] = n; this.dv[this.qt % Q] = tg; this.qt++;
        while (this.dq[this.qh % Q] < n - this.W) this.qh++;
        const hmin = this.dv[this.qh % Q];
        this.state = hmin < this.state ? hmin : hmin + (this.state - hmin) * this.rel;   // instant attack, exp. release
        this.bsum += this.state - this.box[this.bi]; this.box[this.bi] = this.state; this.bi = (this.bi + 1) % (L + 1);
        const g = Math.min(1, this.bsum / (L + 1));
        const ri = (this.di + 1) % this.N;            // oldest = delayed by N - 1 = L + T/2 samples
        for (let ch = 0; ch < C; ch++) out[ch][i] = this.dly[ch][ri] * g;
        this.di = ri;
      }
      return true;
    }
  }
  registerProcessor('muse-limiter', MuseLimiter);`;
  const limiterLatency = (L, sr) => Math.max(1, Math.round((L.attack_ms ?? 5) / 1000 * sr)) + TAPS / 2;  // samples
  const workletReady = new WeakMap();
  async function addLimiter(c) {
    if (!workletReady.has(c)) {
      const url = URL.createObjectURL(new Blob([LIMITER_SRC], { type: 'application/javascript' }));
      workletReady.set(c, c.audioWorklet.addModule(url).finally(() => URL.revokeObjectURL(url)));
    }
    return workletReady.get(c);
  }

  // ------------------------------------------------------------------ the ONE graph builder (live + offline)
  // Builds every node for scene time T onwards; scene time t plays at ctx time c0 + (t - T).
  // Returns {nodes (to stop / disconnect), latency (s, already compensated: sound for scene t leaves at c0+(t-T))}.
  async function buildGraph(c, spec, buffers, T, c0, dest) {
    const clips = spec.audio || [], music = spec.music || null, dur = spec.duration, ms = spec.master || {};
    const nodes = [];
    const out = c.createGain(); out.gain.value = Math.pow(10, (ms.gain_db || 0) / 20); nodes.push(out);
    let lat = 0;
    if (ms.limiter) {
      await addLimiter(c);
      const L = ms.limiter;
      const lim = new AudioWorkletNode(c, 'muse-limiter', { numberOfInputs: 1, numberOfOutputs: 1, outputChannelCount: [2],
        channelCount: 2, channelCountMode: 'explicit', processorOptions: L });
      out.connect(lim); lim.connect(dest); nodes.push(lim);
      lat = limiterLatency(L, c.sampleRate) / c.sampleRate;
    } else out.connect(dest);
    const at = t => c0 - lat + (t - T);                 // scene time -> ctx time (latency-compensated)
    const tableNode = (shape, up, segFrom, segTo, from) => {   // fade over [segFrom, segTo], starting at scene `from`
      const g = c.createGain(), s = (x) => shape(up ? x : 1 - x);
      if (from >= segTo) { g.gain.value = s(1); return g; }
      const tbl = new Float32Array(NPT); for (let i = 0; i < NPT; i++) tbl[i] = s(i / (NPT - 1));
      const val = u => { const p = Math.min(1, Math.max(0, u)) * (NPT - 1), i = Math.min(NPT - 2, Math.floor(p)); return tbl[i] + (tbl[i + 1] - tbl[i]) * (p - i); };
      if (from <= segFrom) {
        g.gain.value = tbl[0]; g.gain.setValueCurveAtTime(tbl, at(segFrom), segTo - segFrom);
      } else {                                         // seek into the middle of a fade: rest of the same table
        const u0 = (from - segFrom) / (segTo - segFrom), m = Math.max(2, Math.ceil(NPT * (1 - u0)));
        const v = new Float32Array(m); for (let i = 0; i < m; i++) v[i] = val(u0 + (1 - u0) * i / (m - 1));
        g.gain.value = v[0]; g.gain.setValueCurveAtTime(v, at(from), segTo - from);
      }
      return g;
    };
    // one clip from scene time T0c on (T0c = T while building; later = the moment a streamed file arrives)
    const addClip = (a, T0c) => {
      const [d0, d1] = a.time; if (d1 <= T0c || !buffers[a.asset]) return null;
      const from = Math.max(d0, T0c), shape = a.fadeCurve === 'linear' ? lin : qsin;
      const src = c.createBufferSource(); src.buffer = buffers[a.asset];
      let node = src;
      const g = c.createGain(); g.gain.value = a.gain ?? 1; node = node.connect(g);
      if (a.fadeIn) node = node.connect(tableNode(shape, true, d0, d0 + Math.min(a.fadeIn, d1 - d0), from));
      if (a.fadeOut) node = node.connect(tableNode(shape, false, d1 - Math.min(a.fadeOut, d1 - d0), d1, from));
      if (a.gainKeys && a.gainKeys.length) {
        const ks = [...a.gainKeys].sort((p, q) => p[0] - q[0]), k = c.createGain();
        k.gain.value = keyGain(ks, from); k.gain.setValueAtTime(keyGain(ks, from), at(from));
        for (const [t, v] of ks) if (t > from && t < d1) k.gain.linearRampToValueAtTime(v, at(t));
        k.gain.linearRampToValueAtTime(keyGain(ks, d1), at(d1));
        node = node.connect(k);
      }
      node.connect(out);
      src.start(at(from), (a.sourceStart || 0) + (from - d0), d1 - from); nodes.push(src);
      return src;
    };
    for (const a of clips) addClip(a, T);
    if (music && buffers[music.asset]) {
      const rate = (music.duck && music.duck.rate_hz) || RATE, E = musicEnvelope(music, clips);
      const bus = c.createGain(), i0 = Math.floor(T * rate), i1 = Math.ceil(dur * rate);
      const v = new Float32Array(Math.max(2, i1 - i0 + 1)); for (let i = 0; i < v.length; i++) v[i] = E((i0 + i) / rate);
      const start = at(i0 / rate);
      if (start < 0) {
        // Offline seeks can start between envelope samples. Interpolate the
        // first partial interval, then keep all later points on their grid.
        const boundary = Math.max(0, at((i0 + 1) / rate));
        bus.gain.setValueAtTime(v[0] + (v[1] - v[0]) * Math.min(1, -start * rate), 0);
        bus.gain.linearRampToValueAtTime(v[1], boundary);
        if (v.length > 2) bus.gain.setValueCurveAtTime(v.subarray(1), boundary, (v.length - 2) / rate);
      } else {
        bus.gain.value = v[0];
        bus.gain.setValueCurveAtTime(v, start, (v.length - 1) / rate);
      }
      bus.connect(out); nodes.push(bus);
      for (const s of musicSegments(music, dur)) {
        if (s.t1 <= T) continue;
        const from = Math.max(s.t0, T, s.t0 - s.f0);   // a segment whose pre-roll reaches before the file's start
        const src = c.createBufferSource(); src.buffer = buffers[music.asset];   // (a join INTO bar 1) waits for file time 0
        let node = src;
        if (s.fin) node = node.connect(tableNode(qsin, true, s.fin[0], s.fin[1], from));
        if (s.fout) node = node.connect(tableNode(qsin, false, s.fout[0], s.fout[1], from));
        node.connect(bus);
        src.start(at(from), s.f0 + (from - s.t0), s.t1 - from); nodes.push(src);
      }
    }
    return { nodes, latency: lat, addClip };
  }

  // ------------------------------------------------------------------ voice modes (variant pick, pure data)
  // Returns {spec: copy whose clips carry the chosen variant (no `voices` key left), mode, fallback: [clip ids that
  // used a key other than the mode's `expect`], silent: [clip ids with no variant at all]}.
  function voiceModes(spec) { const vm = spec.voice_modes; return vm && vm.modes ? vm : null; }
  function applyVoiceMode(spec, mode) {
    const vm = voiceModes(spec), clips = spec.audio || [];
    if (!vm || !clips.some(c => c && c.voices)) return { spec, mode: null, fallback: [], silent: [] };
    if (!vm.modes[mode]) mode = vm.default in vm.modes ? vm.default : Object.keys(vm.modes)[0];
    const M = vm.modes[mode], order = M.order || Object.keys(M), fallback = [], silent = [], out = [];
    for (const c of clips) {
      if (!c || !c.voices) { out.push(c); continue; }
      const key = order.find(k => c.voices[k]);
      const { voices, ...rest } = c;
      if (!key) { silent.push(c.id); continue; }
      const v = c.voices[key], o = typeof v === 'string' ? { asset: v } : v;
      if (M.expect && key !== M.expect) fallback.push(c.id);
      out.push({ ...rest, ...o, voiceKey: key });
    }
    return { spec: { ...spec, audio: out }, mode, fallback, silent };
  }

  const assetIds = spec => [...new Set([...(spec.audio || []).map(c => c.asset), ...(spec.music ? [spec.music.asset] : [])])];
  // Loading never hangs (live 06:4x: a reload sat at "sound 131 / 132" for 3 min): files load 8 at a time; a download
  // that receives no bytes for STALL_MS is aborted, a decode that takes longer than DECODE_MS is given up; each file
  // gets one quick retry. A file that still fails is listed in `missing` and loading finishes, so the film can play.
  // With opt.late, timed-out files keep trying in the background (no time limit, 3 tries) and late(id, buffer) is
  // called when one arrives. Files that really fail (404, undecodable) are not retried.
  const STALL_MS = 20000, DECODE_MS = 30000;
  const withTimeout = (p, ms, why) => new Promise((res, rej) => { const t = setTimeout(() => rej(Object.assign(Error(why), { timeout: true })), ms);
    p.then(v => { clearTimeout(t); res(v); }, e => { clearTimeout(t); rej(e); }); });
  async function fetchBytes(url, stallMs) {             // stallMs = 0: no stall limit
    const ac = window.AbortController ? new AbortController() : null;
    let timer = 0; const arm = () => { if (!stallMs || !ac) return; clearTimeout(timer); timer = setTimeout(() => ac.abort(), stallMs); };
    try {
      arm(); const r = await fetch(url, ac ? { signal: ac.signal } : {});
      if (!r.ok) throw Object.assign(Error('HTTP ' + r.status), { fatal: r.status === 404 });
      if (!r.body || !r.body.getReader) return await r.arrayBuffer();
      const rd = r.body.getReader(), parts = []; let n = 0;
      for (;;) { arm(); const { done, value } = await rd.read(); if (done) break; parts.push(value); n += value.length; }
      const out = new Uint8Array(n); let o = 0; for (const p of parts) { out.set(p, o); o += p.length; }
      return out.buffer;
    } catch (e) { if (ac && ac.signal.aborted) throw Object.assign(Error('download stalled'), { timeout: true }); throw e; }
    finally { clearTimeout(timer); }
  }
  async function loadBuffers(c, spec, sceneUrl, onProgress, opt = {}) {
    const base = new URL(sceneUrl, location.href), buffers = {}, missing = [], timedOut = [], ids = assetIds(spec); let done = 0;
    const stall = opt.stallMs ?? STALL_MS, dec = opt.decodeMs ?? DECODE_MS;
    const one = async (id, limited) => {
      const a = (spec.assets || {})[id]; if (!a) throw Object.assign(Error('unknown audio asset ' + id), { fatal: true });
      const bytes = await fetchBytes(new URL(a.src, base).href, limited ? stall : 0);
      const d = c.decodeAudioData(bytes); return limited ? withTimeout(d, dec, 'decode too slow') : d;
    };
    let i = 0;
    await Promise.all(Array.from({ length: Math.min(8, ids.length) }, async () => {
      while (i < ids.length) {
        const id = ids[i++]; let err = null;
        for (let k = 0; k < 2; k++) {                    // one quick retry
          try { buffers[id] = await one(id, true); err = null; break; }
          catch (e) { err = e; if (e && e.fatal) break; await new Promise(r => setTimeout(r, 800)); }
        }
        if (err) { missing.push(id); if (err.timeout) timedOut.push(id); console.warn('muse audio: sound file not loaded', id, String(err.message || err)); }
        done++; onProgress && onProgress(done, ids.length);
      }
    }));
    if (opt.late) for (const id of timedOut) (async () => {
      for (let k = 0; k < 3; k++) {
        try { const b = await one(id, false); opt.late(id, b); return; } catch (e) { if (e && e.fatal) return; await new Promise(r => setTimeout(r, 2000 * (k + 1))); }
      }
    })();
    return { buffers, missing, timedOut };
  }

  // ------------------------------------------------------------------ streaming (generic, opt.stream)
  // A long film cannot decode every sound file before Play on a phone (download time + decoded PCM in memory).
  // With opt.stream the engine keeps only a WINDOW of files decoded around the playhead:
  //   files of clips overlapping [t - behind_s, t + ahead_s] (+ the music bus file, always) are fetched in time order,
  //   `conc` at a time; decoded files that fall out of [t - behind_s - 30, t + ahead_s + 30] are dropped.
  //   load() waits only for the music + the first `first_s` seconds from opt.startAt (0); start(T) waits (at most
  //   wait_ms) for the files of [T, T + first_s]; a file that arrives while playing is scheduled into the running
  //   mix if its clip has not begun yet (a clip already under way is never started mid-word).
  // Defaults: ahead_s 75, behind_s 10, first_s 10, conc 3, wait_ms 1200 (under live.js's 1.5 s sound-start limit). Offline renders never stream.
  async function loadAsset(c, spec, sceneUrl, id, stallMs = STALL_MS, decodeMs = DECODE_MS) {
    const a = (spec.assets || {})[id]; if (!a) throw Object.assign(Error('unknown audio asset ' + id), { fatal: true });
    const base = new URL(sceneUrl, location.href); let err = null;
    for (let k = 0; k < 2; k++) {
      try { const bytes = await fetchBytes(new URL(a.src, base).href, stallMs);
        return await withTimeout(c.decodeAudioData(bytes), decodeMs, 'decode too slow'); }
      catch (e) { err = e; if (e && e.fatal) break; await new Promise(r => setTimeout(r, 800)); }
    }
    throw err;
  }

  function create(spec0, sceneUrl, opt = {}) {
    let dur = spec0.duration;
    let ctx = null, buffers = {}, live = [], c0 = 0, T0 = 0, G = null;
    let gen = 0;                                       // start generation (see eng.start)
    const kill = ns => { for (const n of ns) { try { n.stop && n.stop(); } catch (e) {} try { n.disconnect(); } catch (e) {} } };
    let R = applyVoiceMode(spec0, opt.voice), spec = R.spec;
    const ST = opt.stream ? Object.assign({ ahead_s: 75, behind_s: 10, first_s: 10, conc: 3, wait_ms: 1200 },
      typeof opt.stream === 'object' ? opt.stream : {}) : null;
    const eng = { playing: false, count: assetIds(spec).length, missing: [], voice: R.mode, fallback: R.fallback, silent: R.silent,
      modes: voiceModes(spec0), streaming: !!ST, decoded: () => Object.keys(buffers).length };
    const context = () => ctx || (ctx = new (window.AudioContext || window.webkitAudioContext)({ sampleRate: 48000 }));
    // ---- streaming window
    const failed = new Set(), inflight = new Map();
    const musicId = () => spec.music ? spec.music.asset : null;
    const idsIn = (a, b) => {                            // asset ids of clips overlapping [a, b], in clip start order
      const out = [], seen = new Set(), m = musicId(); if (m) { out.push(m); seen.add(m); }
      for (const c of [...(spec.audio || [])].sort((p, q) => p.time[0] - q.time[0]))
        if (c.time[1] > a && c.time[0] < b && !seen.has(c.asset)) { seen.add(c.asset); out.push(c.asset); }
      return out;
    };
    const fetchOne = id => {
      if (buffers[id]) return Promise.resolve(buffers[id]);
      if (failed.has(id)) return Promise.resolve(null);
      if (inflight.has(id)) return inflight.get(id);
      const p = loadAsset(context(), spec, sceneUrl, id).then(b => {
        inflight.delete(id); buffers[id] = b;
        if (eng.playing && G) {                          // streamed in while playing: schedule its clips that have not begun
          const now = eng.time() + 0.12;
          for (const c of spec.audio || []) if (c.asset === id && c.time[0] >= now) G.addClip(c, now);
        }
        return b;
      }, e => { inflight.delete(id);                     // a time-out is tried again by the next pump; a real failure is not
        if (!e || !e.timeout) failed.add(id);
        console.warn('muse audio: sound file not loaded', id, String((e && e.message) || e));
        eng.missing = [...failed]; return null; });
      inflight.set(id, p); return p;
    };
    let focus = 0, pumping = false, timer = 0;
    const pump = async () => {                           // keep the window around `focus` (or the playhead) decoded
      if (!ST || pumping) return; pumping = true;
      try {
        const t = eng.playing ? eng.time() : focus, keep0 = t - ST.behind_s - 30, keep1 = t + ST.ahead_s + 30;
        const keep = new Set(idsIn(keep0, keep1));
        for (const id of Object.keys(buffers)) if (!keep.has(id)) delete buffers[id];   // drop decoded PCM far from the playhead
        const want = idsIn(t - ST.behind_s, t + ST.ahead_s).filter(id => !buffers[id] && !failed.has(id));
        while (want.length) await Promise.all(want.splice(0, ST.conc).map(fetchOne));
      } finally { pumping = false; }
    };
    const startPump = () => { if (ST && !timer) timer = setInterval(pump, 1000); };
    const waitWindow = async (T, ms, onProgress) => {    // files of [T, T + first_s] (+ music), at most ms
      const ids = idsIn(T, T + ST.first_s); let n = 0;
      const all = Promise.all(ids.map(id => fetchOne(id).then(() => { n++; onProgress && onProgress(n, ids.length); })));
      await (ms ? Promise.race([all, new Promise(r => setTimeout(r, ms))]) : all);
    };
    const loadMissing = async (onProgress) => {            // only files not decoded yet (a mode switch loads its extra takes)
      if (ST) { focus = Math.max(0, Math.min(dur, opt.startAt || T0 || 0)); await waitWindow(focus, 0, onProgress);
        eng.missing = [...failed]; startPump(); pump(); return; }
      const need = assetIds(spec).filter(id => !buffers[id]);
      const r = await loadBuffers(context(), { ...spec, audio: (spec.audio || []).filter(c => need.includes(c.asset)),
        music: spec.music && need.includes(spec.music.asset) ? spec.music : null }, sceneUrl, onProgress,
        { late: (id, b) => { buffers[id] = b; eng.missing = assetIds(spec).filter(x => !buffers[x]); eng.onlate && eng.onlate(id); } });
      Object.assign(buffers, r.buffers); eng.missing = assetIds(spec).filter(id => !buffers[id]);
    };
    eng.load = loadMissing;
    // switch voice mode: same timeline, other takes. Keeps playing from the same scene time if it was playing.
    eng.setVoice = async (mode, onProgress) => {
      const was = eng.playing, T = eng.time(); if (was) eng.stop();
      R = applyVoiceMode(spec0, mode); spec = R.spec; Object.assign(eng, { voice: R.mode, fallback: R.fallback, silent: R.silent,
        count: assetIds(spec).length });
      T0 = T; await loadMissing(onProgress);
      if (was) await eng.start(T); else T0 = T;
      return eng.voice;
    };
    // switch to another timeline of the same scene (e.g. an A/B variant choice: film.spec after film.setChoices). Keeps
    // the voice mode; loads only takes not decoded yet (streaming: the window at T); restarts at T (viewer seconds) if
    // given, else stays stopped. (From staging audio.js; merged with streaming 2026-12-20.)
    eng.setSpec = async (spec1, T, onProgress) => {
      eng.stop(); spec0 = spec1; dur = spec1.duration;
      R = applyVoiceMode(spec0, eng.voice); spec = R.spec; Object.assign(eng, { fallback: R.fallback, silent: R.silent, count: assetIds(spec).length });
      if (T !== undefined) { T0 = Math.max(0, Math.min(dur, T)); focus = T0; opt.startAt = T0; }
      await loadMissing(onProgress);
      return eng;
    };
    // Every start gets a generation number; stop() and any newer start supersede it. A start that finishes after it was
    // superseded (e.g. resume() stuck, then resolved late) stops its own nodes and resolves false instead of storing them,
    // so the nodes in `live` are always the only ones sounding and stop() always silences everything.
    eng.start = async (T) => {
      eng.stop(); const my = ++gen, c = context();
      if (c.state !== 'running') await c.resume();
      if (my !== gen) return false;
      T = Math.max(0, Math.min(dur, T)); T0 = T;
      if (ST) { focus = T; await waitWindow(T, ST.wait_ms); if (my !== gen) return false; pump(); }
      if (spec.master && spec.master.limiter) await addLimiter(c);
      if (my !== gen) return false;
      const cs = c.currentTime + 0.15;                  // lead so every node is scheduled in time (> limiter latency)
      const g = await buildGraph(c, spec, buffers, T, cs, c.destination), nodes = g.nodes;
      if (my !== gen) { kill(nodes); return false; }
      kill(live); live = nodes; G = g; c0 = cs; eng.playing = true;
      return true;
    };
    eng.time = () => !ctx || !eng.playing ? T0 : Math.min(dur, T0 + Math.max(0, ctx.currentTime - c0));
    eng.stop = () => {
      if (eng.playing) T0 = eng.time();
      gen++; kill(live); live = []; G = null; eng.playing = false;   // also supersedes any start still in flight
      focus = T0;
    };
    return eng;
  }

  // Offline render of [from, to] scene seconds through the same graph. Returns an AudioBuffer (stereo).
  async function renderOffline(spec, sceneUrl, o = {}) {
    spec = applyVoiceMode(spec, o.voice).spec;            // o.voice: voice mode (default = the scene's default mode)
    const sr = o.sampleRate || 48000, from = o.from || 0, to = o.to ?? spec.duration;
    const L = spec.master && spec.master.limiter, pre = L ? limiterLatency(L, sr) : 0;   // samples of limiter latency
    const N = Math.max(1, Math.round((to - from) * sr));
    const c = new OfflineAudioContext({ numberOfChannels: 2, length: N + pre, sampleRate: sr });
    const { buffers, missing } = await loadBuffers(c, spec, sceneUrl, null, { stallMs: 0, decodeMs: 1e9 });   // offline: no time limits
    if (missing.length && !o.allowMissing) throw Error('missing audio assets: ' + missing.join(', '));
    // c0 = latency: scene `from` is fed in at ctx time 0 and leaves the limiter at ctx time `pre` -> trimmed below
    await buildGraph(c, spec, buffers, from, pre / sr, c.destination);
    const full = await c.startRendering();
    const buf = new AudioBuffer({ numberOfChannels: 2, length: N, sampleRate: sr });
    for (let k = 0; k < 2; k++) buf.copyToChannel(full.getChannelData(k).subarray(pre, pre + N), k);
    return buf;
  }
  function wav(buf) {                                   // AudioBuffer -> 32-bit float WAV (ArrayBuffer)
    const C = buf.numberOfChannels, N = buf.length, sr = buf.sampleRate, bytes = N * C * 4;
    const ab = new ArrayBuffer(44 + bytes), v = new DataView(ab);
    const str = (o, s) => { for (let i = 0; i < s.length; i++) v.setUint8(o + i, s.charCodeAt(i)); };
    str(0, 'RIFF'); v.setUint32(4, 36 + bytes, true); str(8, 'WAVE'); str(12, 'fmt '); v.setUint32(16, 16, true);
    v.setUint16(20, 3, true); v.setUint16(22, C, true); v.setUint32(24, sr, true); v.setUint32(28, sr * C * 4, true);
    v.setUint16(32, C * 4, true); v.setUint16(34, 32, true); str(36, 'data'); v.setUint32(40, bytes, true);
    const ch = Array.from({ length: C }, (_, k) => buf.getChannelData(k)), f = new Float32Array(ab, 44);
    for (let i = 0; i < N; i++) for (let k = 0; k < C; k++) f[i * C + k] = ch[k][i];
    return ab;
  }
  window.MuseAudio = { create, renderOffline, wav, buildGraph, musicSegments, musicEnvelope, applyVoiceMode };
})();
