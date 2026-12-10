/* Muse scene audio engine (generic, video-agnostic) for LIVE playback in the browser.
 * Plays a muse-scene/2 file's sound exactly as its JSON describes it, from ANY start time (seek-safe):
 *   spec.audio  : clips {asset, time:[a,b] (scene s), sourceStart?, gain?, fadeIn?, fadeOut?,
 *                 fadeCurve? ("equalPower" default = quarter-sine, "linear"), gainKeys? [[t,g],...] (scene s)}
 *   spec.music  : one continuous music bus {asset, gain, grid {beat_s, bar_s, downbeat_s, ...},
 *                 edits [{bars:[a,b], at, pre_s?, xfade_beats?}], fadeOut? {at, dur}, duck? {source, depth_db,
 *                 attack_s, release_s, preroll_s, hold_s, rate_hz}}
 *   spec.master : {gain_db, limiter {ceiling_db, attack_ms, release_ms}}
 * The maths is the same as capture/capture2.py (the render reference; see its header): segment placement and
 * equal-power joins on downbeats, sidechain-style auto-duck from the clip spans, quarter-sine fade-out, master gain.
 * Differences, preview only: envelopes are sampled at 100 Hz (duck at its own rate_hz) and the master brick-wall
 * limiter is approximated with a DynamicsCompressor. The MP4 render remains the reference mix.
 *
 *   const eng = MuseAudio.create(spec, sceneUrl);   await eng.load(onProgress?);
 *   await eng.start(T);  eng.time();  eng.stop();    eng.playing
 */
(() => {
  'use strict';
  const RATE = 100;                                   // envelope sample rate (Hz) for clip / segment gains
  const qsin = x => Math.sin(Math.PI / 2 * Math.min(1, Math.max(0, x)));
  const keyGain = (keys, t) => {
    if (t <= keys[0][0]) return keys[0][1];
    for (let i = 1; i < keys.length; i++) if (t < keys[i][0]) {
      const [t0, g0] = keys[i - 1], [t1, g1] = keys[i]; return g0 + (g1 - g0) * (t - t0) / Math.max(1e-6, t1 - t0);
    }
    return keys[keys.length - 1][1];
  };

  function musicSegments(m, dur) {                    // = capture2.music_segments
    const g = m.grid, E = m.edits || [], out = [];
    const xf = E.map(e => (e.xfade_beats ?? 1) * g.beat_s);
    E.forEach((e, k) => {
      const [a, b] = e.bars, fa = g.downbeat_s + (a - 1) * g.bar_s, fb = g.downbeat_s + b * g.bar_s;
      const pre = e.pre_s ?? (k ? xf[k] / 2 : 0);
      const t0 = e.at - pre, tj = e.at + (fb - fa);
      const t1 = k + 1 < E.length ? tj + xf[k + 1] / 2 : dur;
      const fin = k ? [e.at - xf[k] / 2, e.at + xf[k] / 2] : null;
      const fout = k + 1 < E.length ? [tj - xf[k + 1] / 2, tj + xf[k + 1] / 2] : null;
      out.push({ t0, t1, f0: fa - pre, fin, fout });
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
  function musicEnvelope(m, clips, dur) {             // = capture2.music_envelope; returns E(t)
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
      const fo = m.fadeOut;
      if (fo && t >= fo.at) E *= qsin((fo.at + fo.dur - t) / fo.dur);
      return E;
    };
  }

  function create(spec, sceneUrl) {
    const base = new URL(sceneUrl, location.href);
    const url = id => { const a = (spec.assets || {})[id]; if (!a) throw Error('unknown audio asset ' + id); return new URL(a.src, base).href; };
    const clips = spec.audio || [], music = spec.music || null, dur = spec.duration;
    const ids = [...new Set([...clips.map(c => c.asset), ...(music ? [music.asset] : [])])];
    let ctx = null, buffers = {}, live = [], c0 = 0, T0 = 0;
    const eng = { playing: false, count: ids.length, missing: [] };
    const context = () => ctx || (ctx = new (window.AudioContext || window.webkitAudioContext)());

    eng.load = async (onProgress) => {
      const c = context(); let done = 0;
      await Promise.all(ids.map(async id => {
        try {                                       // a missing file is skipped (listed in eng.missing), not fatal
          const r = await fetch(url(id)); if (!r.ok) throw Error(r.status);
          buffers[id] = await c.decodeAudioData(await r.arrayBuffer());
        } catch (e) { eng.missing.push(id); }
        done++; onProgress && onProgress(done, ids.length);
      }));
    };
    // automation helper: one gain node whose gain follows f(t) for scene t in [from, to], placed at ctx time `at`
    const envNode = (f, from, to, at, rate = RATE) => {
      const g = ctx.createGain(), n = Math.max(2, Math.ceil((to - from) * rate) + 1);
      const v = new Float32Array(n); for (let i = 0; i < n; i++) v[i] = f(from + (to - from) * i / (n - 1));
      g.gain.value = v[0];
      if (to - from > 1e-3) g.gain.setValueCurveAtTime(v, at, to - from);
      return g;
    };
    eng.start = async (T) => {
      eng.stop(); const c = context(); if (c.state !== 'running') await c.resume();
      T = Math.max(0, Math.min(dur, T)); T0 = T; c0 = c.currentTime + 0.12;       // small lead so every node is scheduled in time
      const out = c.createGain(); const ms = spec.master || {};
      out.gain.value = Math.pow(10, (ms.gain_db || 0) / 20);
      let tail = out;
      if (ms.limiter) {
        const L = ms.limiter, k = c.createDynamicsCompressor();
        k.threshold.value = L.ceiling_db; k.knee.value = 0; k.ratio.value = 20;
        k.attack.value = (L.attack_ms || 5) / 1000; k.release.value = (L.release_ms || 50) / 1000;
        out.connect(k); tail = k;
      }
      tail.connect(c.destination); live.push(out);
      const at = t => c0 + (t - T);                   // scene time -> ctx time
      for (const a of clips) {
        const [d0, d1] = a.time; if (d1 <= T || !buffers[a.asset]) continue;
        const from = Math.max(d0, T), kind = a.fadeCurve === 'linear' ? (x => Math.min(1, Math.max(0, x))) : qsin;
        const ks = a.gainKeys && a.gainKeys.length ? [...a.gainKeys].sort((p, q) => p[0] - q[0]) : null;
        const f = t => (a.gain ?? 1) * (a.fadeIn ? kind((t - d0) / a.fadeIn) : 1)
          * (a.fadeOut ? kind((d1 - t) / a.fadeOut) : 1) * (ks ? keyGain(ks, t) : 1);
        const src = c.createBufferSource(); src.buffer = buffers[a.asset];
        src.connect(envNode(f, from, d1, at(from))).connect(out);
        src.start(at(from), (a.sourceStart || 0) + (from - d0), d1 - from); live.push(src);
      }
      if (music && buffers[music.asset]) {
        const bus = envNode(musicEnvelope(music, clips, dur), T, dur, at(T), (music.duck && music.duck.rate_hz) || RATE);
        bus.connect(out); live.push(bus);
        for (const s of musicSegments(music, dur)) {
          if (s.t1 <= T) continue;
          const from = Math.max(s.t0, T);
          const f = t => (s.fin ? (t < s.fin[0] ? 0 : qsin((t - s.fin[0]) / (s.fin[1] - s.fin[0]))) : 1)
            * (s.fout ? (t > s.fout[1] ? 0 : t < s.fout[0] ? 1 : qsin(1 - (t - s.fout[0]) / (s.fout[1] - s.fout[0]))) : 1);
          const src = c.createBufferSource(); src.buffer = buffers[music.asset];
          src.connect(envNode(f, from, s.t1, at(from))).connect(bus);
          src.start(at(from), s.f0 + (from - s.t0), s.t1 - from); live.push(src);
        }
      }
      eng.playing = true;
    };
    eng.time = () => !ctx || !eng.playing ? T0 : Math.min(dur, T0 + Math.max(0, ctx.currentTime - c0));
    eng.stop = () => {
      if (eng.playing) T0 = eng.time();
      for (const n of live) { try { n.stop && n.stop(); } catch (e) {} try { n.disconnect(); } catch (e) {} }
      live = []; eng.playing = false;
    };
    return eng;
  }
  window.MuseAudio = { create, musicSegments, musicEnvelope };
})();
