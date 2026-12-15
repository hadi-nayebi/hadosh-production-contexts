/* Video-agnostic sound compiler: mixes the film's sound from the video JSON's "audio" block and the cue sheet,
   so the mix exists only once. Web Audio decodes every asset at the film's rate; the mix, ducking, loudness
   (ITU-R BS.1770-4, gated) and the true-peak limiter are computed here, deterministically.
   audio: {
     sampleRate, voice: {lufs},   each clip is matched to this integrated loudness (after its cue-sheet eq, if any)
     music: {stems:[{asset, gain_db}], edit:{start, pieces:[[a,b]...], xfade}, under_voice_db, duck:{depth, attack, release}, automation:[[t,dB]...]},
     effects: [{asset | source:"music", from, to, reverse, rate, at, under_voice_db}],
     master: {lufs, true_peak}
   } */
'use strict';
const QAudio = (() => {
  async function decode(url, SR) {
    const buf = await (await fetch(url)).arrayBuffer();
    const ctx = new OfflineAudioContext(1, 1, SR); const ab = await ctx.decodeAudioData(buf);
    const out = new Float32Array(ab.length);
    for (let c = 0; c < ab.numberOfChannels; c++) { const d = ab.getChannelData(c); for (let i = 0; i < d.length; i++) out[i] += d[i]/ab.numberOfChannels; }
    return out;
  }
  // ---- ITU-R BS.1770 K-weighting at 48 kHz and gated integrated loudness ----
  function kweight(x) {
    const y = new Float32Array(x.length);
    let [b0,b1,b2,a1,a2] = [1.53512485958697, -2.69169618940638, 1.19839281085285, -1.69065929318241, 0.73248077421585];
    let x1=0,x2=0,y1=0,y2=0; const t = new Float32Array(x.length);
    for (let i=0;i<x.length;i++){ const v = b0*x[i]+b1*x1+b2*x2-a1*y1-a2*y2; x2=x1; x1=x[i]; y2=y1; y1=v; t[i]=v; }
    [b0,b1,b2,a1,a2] = [1, -2, 1, -1.99004745483398, 0.99007225036621]; x1=x2=y1=y2=0;
    for (let i=0;i<x.length;i++){ const v = b0*t[i]+b1*x1+b2*x2-a1*y1-a2*y2; x2=x1; x1=t[i]; y2=y1; y1=v; y[i]=v; }
    return y;
  }
  // channels: number of identical channels the mono signal stands for (2 for a dual-mono stereo master)
  function lufs(x, SR, channels = 1) {
    const k = kweight(x); const blk = Math.round(0.4*SR), hop = Math.round(0.1*SR); const z = [];
    for (let s = 0; s + blk <= k.length; s += hop) { let a = 0; for (let i = s; i < s+blk; i++) a += k[i]*k[i]; z.push(channels*a/blk); }
    const L = v => -0.691 + 10*Math.log10(v + 1e-20);
    let g = z.filter(v => L(v) > -70); if (!g.length) return -99;
    const rel = L(g.reduce((a,b)=>a+b,0)/g.length) - 10; g = g.filter(v => L(v) > rel);
    return L(g.reduce((a,b)=>a+b,0)/g.length);
  }
  // 4x oversampled true peak (windowed-sinc interpolation)
  function truePeak(x) {
    const taps = 12, os = 4; const h = [];
    for (let p = 0; p < os; p++) { const row = []; for (let k = -taps; k <= taps; k++) { const u = k - p/os; const s = u === 0 ? 1 : Math.sin(Math.PI*u)/(Math.PI*u); const w = 0.5+0.5*Math.cos(Math.PI*u/(taps+1)); row.push(s*w); } h.push(row); }
    let m = 0; for (let i = 0; i < x.length; i++) { const a = Math.abs(x[i]); if (a > m) m = a; }
    // only check around samples near the sample peak region (fast): scan blocks whose sample peak > 0.7*m
    let tp = m;
    for (let i = taps; i < x.length - taps; i++) { if (Math.abs(x[i]) < 0.7*m) continue;
      for (let p = 1; p < os; p++) { let v = 0; const r = h[p]; for (let k = -taps; k <= taps; k++) v += x[i+k]*r[k+taps]; const a = Math.abs(v); if (a > tp) tp = a; } }
    return 20*Math.log10(tp + 1e-12);
  }
  // look-ahead peak limiter: gain never lets |x| exceed ceil; 5 ms attack (look-ahead), 120 ms release
  function limit(x, SR, ceilLin) {
    const la = Math.round(0.005*SR), rel = Math.exp(-1/(0.12*SR)); const need = new Float32Array(x.length);
    for (let i = 0; i < x.length; i++) { const a = Math.abs(x[i]); need[i] = a > ceilLin ? ceilLin/a : 1; }
    // minimum over the look-ahead window, then smooth release
    const g = new Float32Array(x.length); let cur = 1; const dq = [];
    for (let i = x.length - 1; i >= 0; i--) { // backward min filter
      while (dq.length && need[dq[dq.length-1]] >= need[i]) dq.pop(); dq.push(i); while (dq[0] > i + la) dq.shift(); g[i] = need[dq[0]]; }
    for (let i = 0; i < x.length; i++) { cur = g[i] < cur ? g[i] : 1 - (1-cur)*rel; if (g[i] < cur) cur = g[i]; x[i] *= cur; }
    return x;
  }
  const db = v => Math.pow(10, v/20);
  // RBJ biquads, used to match a voice take's tone to the others (cue sheet: eq [{type: "peak"|"highshelf", hz, db, q}])
  function biquad(x, SR, e) {
    const A = Math.pow(10, e.db/40), w = 2*Math.PI*e.hz/SR, cw = Math.cos(w); let b, a;
    if (e.type === 'peak') { const al = Math.sin(w)/(2*(e.q||1)); b = [1+al*A, -2*cw, 1-al*A]; a = [1+al/A, -2*cw, 1-al/A]; }
    else { const al = Math.sin(w)/2*Math.SQRT2, sA = 2*Math.sqrt(A)*al;
      b = [A*((A+1)+(A-1)*cw+sA), -2*A*((A-1)+(A+1)*cw), A*((A+1)+(A-1)*cw-sA)]; a = [(A+1)-(A-1)*cw+sA, 2*((A-1)-(A+1)*cw), (A+1)-(A-1)*cw-sA]; }
    const y = new Float32Array(x.length); let x1=0,x2=0,y1=0,y2=0;
    for (let i=0;i<x.length;i++){ const v=(b[0]*x[i]+b[1]*x1+b[2]*x2-a[1]*y1-a[2]*y2)/a[0]; x2=x1; x1=x[i]; y2=y1; y1=v; y[i]=v; }
    return y;
  }
  function shortDb(x, SR, win = 0.4) {   // short-term RMS level per 10 ms hop
    const h = Math.round(SR/100), w = Math.round(win*SR); const c = new Float64Array(x.length+1);
    for (let i=0;i<x.length;i++) c[i+1] = c[i] + x[i]*x[i];
    const out = new Float32Array(Math.ceil(x.length/h));
    for (let j=0;j<out.length;j++){ const i = j*h; const a = Math.max(0, i - (w>>1)), b = Math.min(x.length, i + (w>>1)); out[j] = 10*Math.log10((c[b]-c[a])/Math.max(1,b-a) + 1e-12); }
    return out;
  }
  function curveDb(keys, N, SR, dflt = 0) {   // dB automation, linear in dB between keys
    const g = new Float32Array(N); if (!keys || !keys.length) { g.fill(db(dflt)); return g; }
    let k = 0; for (let i = 0; i < N; i++) { const t = i/SR; while (k+1 < keys.length && keys[k+1][0] <= t) k++;
      let v; if (t <= keys[0][0]) v = keys[0][1]; else if (k+1 >= keys.length) v = keys[keys.length-1][1]; else { const a = keys[k], b = keys[k+1]; v = a[1] + (b[1]-a[1])*(t-a[0])/((b[0]-a[0])||1); }
      g[i] = db(v); }
    return g;
  }

  async function compile(film, onlog = () => {}) {
    const A = film.audioSpec; const SR = A.sampleRate || 48000; const N = Math.ceil(film.duration*SR); const cues = film.cues;
    const url = src => film.url(src); const report = {lines: [], effects: []};
    // ---- voice: every line's clip, loudness-matched, placed by the cue chain ----
    const voice = new Float32Array(N); const gate = new Uint8Array(Math.ceil(N/(SR/100)));
    // a line may be a span of one continuous take (span: [a, b], seconds of the clip): the take is loudness-matched once as a whole, so its
    // lines keep the speaker's own relative levels, and each span gets 40 ms edges so a cut never clicks
    const takes = new Map();
    for (const id of cues.order) { const L = cues.lines[id]; let T = takes.get(L.clip);
      if (!T) { let x = await decode(url(L.clip), SR); for (const e of (L.eq || A.voice.eq && A.voice.eq[L.source] || [])) x = biquad(x, SR, e); T = {x, g: db((A.voice.lufs) - lufs(x, SR))}; takes.set(L.clip, T); }
      const x = T.x; const g = T.g * db(L.gain_db || 0); const i0 = Math.round(L.clipStart*SR);
      const a = L.span ? Math.max(0, Math.round(L.span[0]*SR)) : 0, b = L.span ? Math.min(x.length, Math.round(L.span[1]*SR)) : x.length, ed = Math.round(0.04*SR);
      for (let i = a; i < b && i0+i < N; i++) if (i0+i >= 0) { const w = L.span ? Math.min(1, (i-a)/ed, (b-1-i)/ed) : 1; voice[i0+i] += x[i]*g*w; }
      for (const w of L.words) for (let j = Math.floor((w.s-0.05)*100); j <= Math.ceil((w.e+0.05)*100); j++) if (j >= 0 && j < gate.length) gate[j] = 1;
      onlog('voice '+id); }
    // ---- music: stems, bar-line edit, automation, duck ----
    const M = A.music; const music = new Float32Array(N);
    for (const s of M.stems) { const x = await decode(url(film.assets[s.asset].src), SR); const E = M.edit; const xf = Math.round(E.xfade*SR);
      let pos = Math.round(E.start*SR); let first = true;
      for (const [a, b] of E.pieces) { const i0 = Math.round(a*SR), i1 = Math.min(x.length, Math.round(b*SR)); const n = i1 - i0;
        if (!first) pos -= xf;
        for (let i = 0; i < n; i++) { const o = pos + i; if (o < 0 || o >= N) continue; let w = 1;
          if (!first && i < xf) w = Math.sin(i/xf*Math.PI/2); if (i > n - xf && E.pieces[E.pieces.length-1][0] !== a) w *= Math.cos((i-(n-xf))/xf*Math.PI/2);
          music[o] += x[i0+i]*w*db(s.gain_db||0); }
        pos += n; first = false; }
      onlog('stem '+s.asset); }
    const auto = curveDb(M.automation, N, SR, 0); for (let i = 0; i < N; i++) music[i] *= auto[i];
    const d = M.duck; const blk = SR/100; let s = 0; const ua = 1 - Math.exp(-0.01/d.attack), ur = 1 - Math.exp(-0.01/d.release);
    const duck = new Float32Array(gate.length); for (let j = 0; j < gate.length; j++) { s += (gate[j]-s)*(gate[j] > s ? ua : ur); duck[j] = s; }
    for (let i = 0; i < N; i++) music[i] *= Math.pow(db(-d.depth), duck[Math.floor(i/blk)] || 0);
    // level: the line with the least separation keeps under_voice_db
    const vs = shortDb(voice, SR), ms0 = shortDb(music, SR);
    const sepOf = ms => cues.order.filter(id => cues.lines[id].start < film.duration).map(id => { const L = cues.lines[id]; let a = 0, b = 0, n = 0;
      for (let j = Math.floor(L.start*100); j <= Math.ceil(L.end*100) && j < vs.length; j++) if (gate[j] && vs[j] > -40) { a += vs[j]; b += ms[j]; n++; }
      return {id, voice: a/n, sep: (a-b)/n, n}; }).filter(r => r.n > 0);
    const worst = Math.min(...sepOf(ms0).map(r => r.sep)); const trim = M.under_voice_db - worst; const gm = db(-trim);
    for (let i = 0; i < N; i++) music[i] *= gm;
    report.music_trim_db = -trim;
    // ---- effects (only in speech gaps) ----
    const fx = new Float32Array(N); const vsSorted = Array.from(vs).filter((v,j)=>gate[j] && v > -40).sort((a,b)=>a-b); const vRef = vsSorted[Math.floor(vsSorted.length*0.9)];
    for (const e of (A.effects||[])) { let x;
      if (e.source === 'music') { const a = Math.round(e.from*SR), b = Math.round(e.to*SR); x = music.slice(a, b); } else x = await decode(url(film.assets[e.asset].src), SR);
      if (e.reverse) x.reverse();
      if (e.rate && e.rate !== 1) { const n = Math.floor(x.length/e.rate); const y = new Float32Array(n); for (let i = 0; i < n; i++) { const p = i*e.rate, k = Math.floor(p), f = p-k; y[i] = (x[k]||0)*(1-f) + (x[k+1]||0)*f; } x = y; }
      const fade = Math.round((e.fade||0.08)*SR); for (let i = 0; i < fade && i < x.length; i++) { x[i] *= i/fade; x[x.length-1-i] *= i/fade; }
      // level: the effect's loudest short-term level sits under_voice_db under the voice reference, and, where it overlaps
      // voiced frames, also under_voice_db under the voice in those same frames (the 20 dB rule is local, not average)
      const es0 = shortDb(x, SR), peak = Math.max(...es0); let local = Infinity; const jj = Math.floor(e.at*100);
      for (let k = 0; k < es0.length; k++) { const j = jj + k; if (j >= vs.length) break; if (gate[j] && vs[j] > -40 && es0[k] > peak - 40) local = Math.min(local, vs[j] - es0[k]); }
      const g = db(Math.min(vRef - e.under_voice_db - peak, local - e.under_voice_db)); const i0 = Math.round(e.at*SR);
      for (let i = 0; i < x.length && i0+i < N; i++) fx[i0+i] += x[i]*g;
      const t0 = e.at, t1 = e.at + x.length/SR; let near = 99;
      for (const id of cues.order) for (const w of cues.lines[id].words) near = Math.min(near, Math.max(0, w.s - t1, t0 - w.e));
      // local separation: the effect's own short-term level against the voice's in the same 10 ms frames (voiced frames only),
      // so a soft word under a loud effect shows here even when the voice reference passes
      const es = shortDb(x.map(v => v*g), SR); let lowSep = 99; const j0 = Math.floor(t0*100);
      for (let k = 0; k < es.length; k++) { const j = j0 + k; if (j >= vs.length) break; if (gate[j] && vs[j] > -40 && es[k] > Math.max(...es) - 40) lowSep = Math.min(lowSep, vs[j] - es[k]); }
      report.effects.push({name: e.name, at: t0, end: t1, under_voice_db: e.under_voice_db, nearest_word_s: +near.toFixed(2), lowest_local_sep_db: lowSep === 99 ? null : +lowSep.toFixed(1)}); }
    // ---- sum, loudness, true peak ----
    const mix = new Float32Array(N); for (let i = 0; i < N; i++) mix[i] = voice[i] + music[i] + fx[i];
    const I0 = lufs(mix, SR, 2); const gain = db(A.master.lufs - I0); for (let i = 0; i < N; i++) mix[i] *= gain;
    const ceil = db(A.master.true_peak - 0.3);
    for (let pass = 0; pass < 3; pass++) { if (truePeak(mix) <= A.master.true_peak - 0.05) break; limit(mix, SR, ceil*(1 - 0.03*pass)); }
    report.lufs = +lufs(mix, SR, 2).toFixed(2); report.true_peak = +truePeak(mix).toFixed(2);
    // separation table measured on the final stems (each scaled by the master gain)
    const msF = shortDb(music, SR), fsF = shortDb(fx, SR);
    report.lines = cues.order.filter(id => cues.lines[id].start < film.duration).map(id => { const L = cues.lines[id]; let a = 0, b = 0, c = 0, n = 0, lo = 99, lf = 99; const seps = [];
      for (let j = Math.floor(L.start*100); j <= Math.ceil(L.end*100) && j < vs.length; j++) if (gate[j] && vs[j] > -40) { a += vs[j]; b += msF[j]; c += fsF[j]; n++; lo = Math.min(lo, vs[j]-msF[j]); if (fsF[j] > -90) lf = Math.min(lf, vs[j]-fsF[j]); seps.push(vs[j]-msF[j]); }
      seps.sort((x, y) => x - y);
      return {id, voice_db: +(a/n).toFixed(1), voice_minus_music: +((a-b)/n).toFixed(1), music_p10: +seps[Math.floor(seps.length*0.1)].toFixed(1), lowest_frame: +lo.toFixed(1), voice_minus_effects: +((a-c)/n).toFixed(1), effects_lowest_frame: lf === 99 ? null : +lf.toFixed(1)}; });
    return {SR, data: mix, report};
  }
  return { compile, lufs, truePeak, decode };
})();
if (typeof module !== 'undefined') module.exports = QAudio;
