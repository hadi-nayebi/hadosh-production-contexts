/* Video-agnostic compiler (v3).
   Reads a video JSON (frame, fps, style, beats, units, audio) and a cue sheet, and draws any frame t on a
   2D canvas. Nothing here knows about a particular film: every value comes from the JSON.
   Conventions read from the JSON:
     "@L17.physical#2:end+0.3"  a time anchored to a spoken word (line, word, nth occurrence, start|end, offset)
     "$amber" or "$amber/0.5"   a colour from style.palette (with alpha)
     "tier": "title"            a type tier from style.type
     "dur": "std"               a duration from style.motion.dur
     "in"/"out"                 entrance/exit presets from style.motion.presets
   Generic 3D: node type "space3d" (perspective camera, fog, focus) with entities swarm, panel, label3d, line3d, grid. */
'use strict';
const Q = (() => {
  // ---------- easing ----------
  const springN = (k, w) => { const f = t => 1 - Math.exp(-k*t)*Math.cos(w*t); const e = f(1); return t => f(t)/e; };
  const E = {
    linear: t => t, 'in': t => t*t*t, 'out': t => 1-Math.pow(1-t,3),
    inout: t => t<.5 ? 4*t*t*t : 1-Math.pow(-2*t+2,3)/2,
    sine: t => -(Math.cos(Math.PI*t)-1)/2,
    // glide: speeds up over the first quarter and slows over the last (sine-shaped), at an even speed between; its top speed is 1.33x
    // the average (sine's is 1.57x), for long camera moves that should feel even, not rushed in the middle
    glide: t => { const a = .25, V = 1/(1-a), f = u => V*(u/2 - a/(2*Math.PI)*Math.sin(Math.PI*u/a));
                  return t < a ? f(t) : t > 1-a ? 1 - f(1-t) : V*(a/2 + t - a); },
    quint: t => 1-Math.pow(1-t,5), inquint: t => t*t*t*t*t,
    inoutquint: t => t<.5 ? 16*Math.pow(t,5) : 1-Math.pow(-2*t+2,5)/2,
    back: t => { const c1 = 1.2, c3 = c1+1; return 1+c3*Math.pow(t-1,3)+c1*Math.pow(t-1,2); },
    spring: springN(5.5, 7.5),           // ~10% overshoot, settles by t = 1
    softspring: springN(4.2, 6.2),
    step: t => (t<1?0:1), hold: t => 0,
  };
  const ease = name => {
    if (!name) return E.inoutquint;
    if (typeof name === 'function') return name;
    if (Array.isArray(name)) { const [x1,y1,x2,y2]=name;
      return t => { let lo=0,hi=1,u=t; for(let i=0;i<24;i++){u=(lo+hi)/2; const x=3*(1-u)*(1-u)*u*x1+3*(1-u)*u*u*x2+u*u*u; if(x<t)lo=u; else hi=u;} return 3*(1-u)*(1-u)*u*y1+3*(1-u)*u*u*y2+u*u*u; }; }
    return E[name] || E.inoutquint;
  };
  const clamp = (x,a=0,b=1) => x<a?a:x>b?b:x;
  const lerp = (a,b,k) => a+(b-a)*k;
  const rnd = (i, s=0) => { const x = Math.sin(i*127.1 + s*311.7 + 17.13)*43758.5453; return x - Math.floor(x); };
  const noise1 = (x, s=0) => { const i = Math.floor(x), f = x-i, u = f*f*(3-2*f); return lerp(rnd(i,s)*2-1, rnd(i+1,s)*2-1, u); };
  const norm = w => String(w).toLowerCase().replace(/[^a-z0-9ñáéíóúüß]/g, '');

  // track: [[t, value, ease, interp], ...]; ease applies to the segment ENDING at that key.
  function sample(track, t, dflt) {
    if (track === undefined || track === null) return dflt;
    if (!Array.isArray(track) || !Array.isArray(track[0])) return track;
    if (!track.length) return dflt;
    if (t <= track[0][0]) return track[0][1];
    const last = track[track.length-1]; if (t >= last[0]) return last[1];
    let i = 1; while (i < track.length && track[i][0] < t) i++;
    const a = track[i-1], b = track[i];
    const u = (t - a[0]) / Math.max(1e-9, b[0]-a[0]); const k = ease(b[2])(u);
    const mix = (x,y) => {
      if (typeof x === 'number') { if (b[3] === 'log') return Math.exp(Math.log(x)+(Math.log(y)-Math.log(x))*k); if (b[3]==='hold') return x; return x+(y-x)*k; }
      if (Array.isArray(x)) return x.map((v,j)=>mix(v,y[j]));
      return u < 1 ? x : y;
    };
    return mix(a[1], b[1]);
  }

  // ---------- cue sheet: places voice lines and resolves word-anchored times ----------
  class Cues {
    constructor(cues) {
      this.lines = {}; this.order = [];
      for (const L of cues.lines) {
        const ws = L.words; const s0 = ws[0].s, s1 = ws[ws.length-1].e;
        let start;
        if (L.place.at !== undefined) start = L.place.at;
        else { const p = this.lines[L.place.after]; if (!p) throw new Error('cue '+L.id+': unknown line '+L.place.after); start = p.end + L.place.gap; }
        const c0 = start - s0;
        this.lines[L.id] = {id: L.id, text: L.text, clip: (cues._base || '') + L.clip, gain_db: L.gain_db||0, eq: L.eq||null, span: L.span||null, source: L.source||null, clipStart: c0, start, end: c0+s1,
          words: ws.map(w => ({w: w.w, key: norm(w.w), s: c0+w.s, e: c0+w.e}))};
        this.order.push(L.id);
      }
    }
    time(expr) {
      const m = /^@([A-Za-z][A-Za-z0-9]*)(?:\.([^:#+\-]+?)(?:#(\d+))?)?(?::(start|end))?(?:([+-])(\d*\.?\d+))?$/.exec(expr);
      if (!m) throw new Error('bad time '+expr);
      const off = m[5] ? (m[5]==='-' ? -1 : 1)*parseFloat(m[6]) : 0;
      if (m[1] === 'film') return off;
      const L = this.lines[m[1]]; if (!L) throw new Error('unknown line in '+expr);
      if (!m[2]) return (m[4]==='end' ? L.end : L.start) + off;
      const key = norm(m[2]); let nth = m[3] ? +m[3] : 1;
      for (const w of L.words) if (w.key === key && --nth === 0) return (m[4]==='end' ? w.e : w.s) + off;
      throw new Error('word not found: '+expr);
    }
    // spoken onsets for the words of a display string, matched in order against a line (for captions in sync)
    sync(lineId, text) {
      const L = this.lines[lineId]; const out = []; let j = 0, last = L.start;
      for (const word of text.split(/\s+/).filter(Boolean)) {
        const k = norm(word); let found = -1;
        for (let q = j; q < L.words.length; q++) if (L.words[q].key === k) { found = q; break; }
        if (found >= 0) { last = L.words[found].s; j = found+1; }
        out.push({text: word, t: last});
      }
      return out;
    }
  }

  // ---------- resolve the JSON: times, colours, durations ----------
  function hexA(hex, a) { const h = hex.replace('#',''); const v = parseInt(h.length===3 ? h.split('').map(c=>c+c).join('') : h, 16);
    return `rgba(${(v>>16)&255},${(v>>8)&255},${v&255},${a})`; }
  function resolver(cues, style) {
    const pal = (style && style.palette) || {}; const durs = (style && style.motion && style.motion.dur) || {};
    const R = (v, key) => {
      if (typeof v === 'string') {
        if (v[0] === '@') return cues.time(v);
        if (v[0] === '$') { const [name, a] = v.slice(1).split('/'); const c = pal[name]; if (c === undefined) throw new Error('unknown colour '+v); return a ? hexA(c, +a) : c; }
        if ((key === 'dur' || key === 'stagger') && durs[v] !== undefined) return durs[v];
        return v;
      }
      if (Array.isArray(v)) return v.map(x => R(x));
      if (v && typeof v === 'object') { const o = {}; for (const [k,x] of Object.entries(v)) o[k] = (k==='why'||k==='text'||k==='idea'||k==='note') ? x : R(x, k); return o; }
      return v;
    };
    return R;
  }

  // ---------- the film ----------
  class Film {
    constructor(video, units, cues, base) {
      this.video = video; this.base = base || '';
      this.cues = new Cues(cues);
      const R = resolver(this.cues, video.style);
      this.style = R(video.style || {});
      this.W = video.frame[0]; this.H = video.frame[1]; this.fps = video.fps;
      this.duration = R(video.duration);
      this.assets = {}; for (const [k,a] of Object.entries(video.assets || {})) this.assets[k] = a;
      this.audioSpec = video.audio ? R(video.audio) : null;
      this.root = {type: 'group', children: units.map(u => R(u))};
      this.prepNode(this.root, null);
      this.images = new Map(); this.seqCache = new Map(); this.blurCache = new Map(); this.textCache = new Map();
      this.qa = null;
    }
    url(src) { return this.base + src; }
    // load-time expansion: stagger, captions in sync with the voice
    prepNode(n, parent) {
      if (!n || typeof n !== 'object') return;
      if (n.sync && n.text && !n.words) n.words = this.cues.sync(n.sync, n.text);
      const kids = n.children || n.entities || [];
      if (n.stagger !== undefined) kids.forEach((c, i) => {
        if (c.in && c.in.at !== undefined) c.in = Object.assign({}, c.in, {at: c.in.at + i*n.stagger});
        if (c.out && c.out.at !== undefined && n.staggerOut) c.out = Object.assign({}, c.out, {at: c.out.at + i*n.staggerOut});
      });
      kids.forEach(c => this.prepNode(c, n));
    }
    async load(onprogress) {
      for (const f of (this.video.fonts||[])) { const ff = new FontFace(f.family, `url(${this.url(f.src)})`, {weight: String(f.weight||400)}); await ff.load(); document.fonts.add(ff); }
      const ids = Object.keys(this.assets).filter(k => (this.assets[k].kind||'image') === 'image'); let n = 0;
      await Promise.all(ids.map(async id => { const img = new Image(); img.decoding = 'async'; img.crossOrigin = 'anonymous'; img.src = this.url(this.assets[id].src);
        await img.decode(); this.images.set(id, img); n++; onprogress && onprogress(n/ids.length); }));
    }
    async seqFrame(id, i) {
      const a = this.assets[id]; const idx = Math.max(0, Math.min(a.count-1, i)); const key = id+'#'+idx;
      if (this.seqCache.has(key)) return this.seqCache.get(key);
      const img = new Image(); img.crossOrigin = 'anonymous'; img.src = this.url(a.src.replace('{n}', String(idx+(a.first||0)).padStart(a.pad||4,'0'))); await img.decode();
      this.seqCache.set(key, img); if (this.seqCache.size > 120) this.seqCache.delete(this.seqCache.keys().next().value); return img;
    }
    async prepare(t) {
      const need = [];
      const walk = n => {
        if (n.time && (t < n.time[0] || t > n.time[1])) return;
        if (n.type === 'world') for (const b of (n.backdrops || [])) { b._img = null;   // a world's backdrop frames load like a sequence's
          if (t >= b.time[0] && t < b.time[1]) { const a = this.assets[b.asset]; const i = Math.floor((t - (b.start ?? b.time[0]))*(a.fps || this.fps) + 1e-6); need.push(this.seqFrame(b.asset, i).then(img => b._img = img)); } }
        if (n.type === 'sequence') { const a = this.assets[n.asset]; const fps = n.fps || a.fps || this.fps;
          const i = Math.floor((t - (n.start ?? n.time[0]))*fps + 1e-6); need.push(this.seqFrame(n.asset, i).then(img => n._img = img)); }
        (n.children||[]).forEach(walk); (n.entities||[]).forEach(walk);
      };
      walk(this.root); await Promise.all(need);
    }
    // a sprite pre-blurred to one of a few levels (depth of field without a filter per instance)
    blurred(id, level) {
      if (!level) return this.images.get(id);
      const key = id+'@'+level; if (this.blurCache.has(key)) return this.blurCache.get(key);
      const img = this.images.get(id); const pad = level*3; const c = document.createElement('canvas');
      const S = 128; const h = Math.round(S*img.height/img.width); c.width = S+pad*2; c.height = h+pad*2;
      const x = c.getContext('2d'); x.filter = `blur(${level}px)`; x.drawImage(img, pad, pad, S, h);
      c._pad = pad/S; this.blurCache.set(key, c); return c;
    }
    draw(ctx, t) {
      ctx.setTransform(1,0,0,1,0,0); ctx.globalAlpha = 1; ctx.filter = 'none'; ctx.globalCompositeOperation = 'source-over';
      ctx.fillStyle = this.style.palette && this.style.palette.background || '#000'; ctx.fillRect(0,0,this.W,this.H);
      this.node(ctx, this.root, t, 1);
    }
    typeStyle(n) { const tiers = this.style.type || {}; return Object.assign({}, tiers[n.tier] || {}, n.style || {}); }
    // entrance / exit presets: returns {op, dx, dy, sc, blur}
    life(n, t) {
      const out = {op: 1, dx: 0, dy: 0, sc: 1, blur: 0};
      const M = this.style.motion || {}; const P = M.presets || {};
      const apply = (spec, entering) => {
        if (!spec) return; const pre = Object.assign({}, P[spec.preset || (entering ? 'fade' : 'fade')] || {}, spec.from || {}, spec.to || {});
        const dur = spec.dur ?? (M.dur && M.dur.std) ?? 0.6;
        const raw = clamp((t - spec.at) / Math.max(1e-6, dur));
        const k = entering ? ease(spec.ease || M.enter || 'quint')(raw) : ease(spec.ease || M.exit || 'in')(raw);
        const w = entering ? 1-k : k;   // weight of the preset offset
        if (pre.opacity !== undefined) out.op *= lerp(1, pre.opacity, w);
        out.dx += (pre.x||0)*w; out.dy += (pre.y||0)*w; out.blur += (pre.blur||0)*w;
        if (pre.scale !== undefined) out.sc *= lerp(1, pre.scale, w);
      };
      if (n.in) apply(n.in, true); if (n.out) apply(n.out, false);
      return out;
    }
    node(ctx, n, t, parentAlpha) {
      this._now = t;
      if (n.time && (t < n.time[0] || t > n.time[1])) return;
      if (n.in && t < n.in.at && n.in.hideBefore !== false) return;
      if (n.out && t > n.out.at + (n.out.dur ?? 0.6) + 0.001 && n.out.hideAfter !== false) return;
      const tr = n.tracks || {};
      // mblur: motion blur in px, horizontal by default (a whip pan), or along mblurAngle degrees. The node is drawn once into a layer; the layer is averaged over
      // N positions across the smear (a box shutter) and the average is softened once, so the cost does not grow with the node
      const mb = tr.mblur ? sample(tr.mblur, t, 0) : 0;
      if (mb > 1 && !n._mbPass) { const N = Math.min(24, Math.max(4, Math.ceil(mb/12))); const W = ctx.canvas.width, H = ctx.canvas.height;
        const mk = () => { const c = document.createElement('canvas'); c.width = W; c.height = H; return c; };
        if (!this._mbL || this._mbL.width !== W || this._mbL.height !== H) { this._mbL = mk(); this._mbA = mk(); }
        const L = this._mbL.getContext('2d'), Acc = this._mbA.getContext('2d'); const m = ctx.getTransform();
        L.setTransform(1, 0, 0, 1, 0, 0); L.clearRect(0, 0, W, H); L.setTransform(m); L.filter = 'none'; L.globalAlpha = 1; L.globalCompositeOperation = 'source-over';
        n._mbPass = true; const sm0 = this._smear || 0; this._smear = Math.max(sm0, mb*Math.hypot(m.a*Math.cos((n.mblurAngle||0)*Math.PI/180) + m.c*Math.sin((n.mblurAngle||0)*Math.PI/180), m.b*Math.cos((n.mblurAngle||0)*Math.PI/180) + m.d*Math.sin((n.mblurAngle||0)*Math.PI/180))); try { this.node(L, n, t, parentAlpha); } finally { n._mbPass = false; this._smear = sm0; }
        Acc.setTransform(1, 0, 0, 1, 0, 0); Acc.clearRect(0, 0, W, H); Acc.globalCompositeOperation = 'lighter'; Acc.globalAlpha = 1/N;
        const th = (n.mblurAngle || 0)*Math.PI/180, vx = Math.cos(th), vy = Math.sin(th);   // mblurAngle: smear direction in the node's own axes (0 = horizontal whip, 90 = a vertical fall)
        for (let k = 0; k < N; k++) { const s0 = -mb/2 + mb*k/(N-1); Acc.drawImage(this._mbL, (m.a*vx + m.c*vy)*s0, (m.b*vx + m.d*vy)*s0); }
        Acc.globalCompositeOperation = 'source-over'; Acc.globalAlpha = 1;
        const soft = Math.hypot(m.a, m.b)*mb/N*0.5; const f0 = ctx.filter;
        ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; ctx.globalCompositeOperation = "source-over"; if (soft > 0.5) ctx.filter = (f0 && f0 !== 'none' ? f0 + ' ' : '') + `blur(${soft.toFixed(1)}px)`;
        ctx.drawImage(this._mbA, 0, 0); ctx.restore(); return; }
      const g = k => sample(tr[k], t, n[k]);
      const L = this.life(n, t);
      const opacity = sample(tr.opacity, t, n.opacity ?? 1) * parentAlpha * L.op;
      if (opacity <= 0.002) return;
      ctx.save();
      const x = (g('x') || 0) + L.dx, y = (g('y') || 0) + L.dy;
      const s = (g('scale') ?? 1) * L.sc, sx = (g('sx') ?? 1)*s, sy = (g('sy') ?? 1)*s, rot = g('rotate') || 0;
      const [ax, ay] = g('anchor') || [this.W/2, this.H/2];
      ctx.translate(x + ax, y + ay); if (rot) ctx.rotate(rot*Math.PI/180); ctx.scale(sx, sy); ctx.translate(-ax, -ay);
      const blur = (g('blur') || 0) + L.blur; const fil = (ctx.filter && ctx.filter !== 'none') ? [ctx.filter] : [];
      if (blur > 0.05) fil.push(`blur(${blur}px)`);
      const br = g('brightness'); if (br !== undefined && br !== 1) fil.push(`brightness(${br})`);
      ctx.filter = fil.length ? fil.join(' ') : 'none';
      ctx.globalAlpha = opacity; if (n.blend) ctx.globalCompositeOperation = n.blend;
      const clip = g('clip'); if (clip) { ctx.beginPath(); ctx.rect(clip[0],clip[1],clip[2],clip[3]); ctx.clip(); }
      const Rf = Q.nodes[n.type]; if (Rf) Rf.call(this, ctx, n, t, g, opacity);
      if (n.type !== 'space3d') for (const c of (n.children||[])) this.node(ctx, c, t, opacity);
      ctx.restore();
    }
    // QA: every readable text records its effective size and box (in frame pixels)
    logText(ctx, n, text, size, x, y, w) {
      if (!this.qa) return; const m = ctx.getTransform(); const k = Math.min(Math.hypot(m.a, m.b), Math.hypot(m.c, m.d));   // the smaller axis, so type on a foreshortened face counts at its narrow side
      const p = (px, py) => [m.a*px + m.c*py + m.e, m.b*px + m.d*py + m.f];
      const P = [p(x, y - size*0.78), p(x + w, y - size*0.78), p(x, y + size*0.22), p(x + w, y + size*0.22)];   // all four corners: a skewed word's box is their bounds
      const X = P.map(q => q[0]), Y = P.map(q => q[1]); const x0 = Math.min(...X), y0 = Math.min(...Y);
      this.qa.push({id: n.id || null, tier: n.tier || null, text, texture: n.texture || undefined, px: size*k, alpha: ctx.globalAlpha, box: [x0, y0, Math.max(...X)-x0, Math.max(...Y)-y0], quad: (m.b || m.c) ? [P[0], P[1], P[3], P[2]] : undefined, smear: this._smear || 0, after: (n.readUntil !== undefined && this._now > (typeof n.readUntil === "number" ? n.readUntil : this.cues.time(n.readUntil))) || undefined});   // after: past its declared read window, riding out with its object   // smear: px of whip-pan motion blur on screen
    }
  }

  // ---------- text helpers ----------
  function font(st, size) { return `${st.weight||500} ${size}px ${st.family||'sans-serif'}`; }
  function setText(ctx, st, size) { ctx.font = font(st, size); if ('letterSpacing' in ctx) ctx.letterSpacing = ((st.tracking||0)*size)+'px'; ctx.textBaseline = 'alphabetic'; }
  function shadowOn(ctx, st) { if (st.shadow) { ctx.shadowColor = st.shadow[0]; ctx.shadowBlur = st.shadow[1]; ctx.shadowOffsetY = st.shadow[2]||0; } }

  const nodes = {};
  nodes.group = function(){};
  nodes.image = function(ctx, n, t, g) { const img = this.images.get(n.asset); if (!img) return; const b = g('box') || [0,0,this.W,this.H];
    if (n.crop) ctx.drawImage(img, ...n.crop, ...b); else ctx.drawImage(img, b[0], b[1], b[2], b[3]); };
  nodes.sequence = function(ctx, n) { if (!n._img) return; const b = n.box || [0,0,this.W,this.H]; ctx.drawImage(n._img, b[0], b[1], b[2], b[3]); };
  nodes.rect = function(ctx, n, t, g) { const b = g('box'); ctx.fillStyle = g('fill');
    if (n.shadow) { ctx.shadowColor = n.shadow[0]; ctx.shadowBlur = n.shadow[1]; ctx.shadowOffsetY = n.shadow[2]||0; }
    ctx.beginPath(); ctx.roundRect(b[0],b[1],b[2],b[3], n.radius||0); ctx.fill();
    ctx.shadowColor = 'transparent';
    if (n.stroke) { ctx.strokeStyle = n.stroke; ctx.lineWidth = n.strokeWidth || 3; ctx.stroke(); } };
  nodes.gradient = function(ctx, n, t, g) { const b = n.box || [0,0,this.W,this.H];
    const gr = n.radial ? ctx.createRadialGradient(...n.radial) : ctx.createLinearGradient(...(n.linear||[0,0,0,this.H]));
    for (const [o,c] of (g('stops'))) gr.addColorStop(o,c); ctx.fillStyle = gr; ctx.fillRect(b[0],b[1],b[2],b[3]); };
  nodes.scrim = function(ctx, n, t, g) { const b = g('box'); ctx.filter = `blur(${n.feather||60}px)`; ctx.fillStyle = n.fill || 'rgba(6,8,14,0.6)'; ctx.fillRect(b[0],b[1],b[2],b[3]); ctx.filter = 'none'; };
  // text: words reveal at their own times (spoken onsets when "sync" names a line); optional wrap
  nodes.text = function(ctx, n, t, g, alpha) {
    const st = this.typeStyle(n); const size = g('size') || st.size || 64; setText(ctx, st, size);
    const words = n.words || [{text: n.text, t: n.revealAt ?? -1e9}];
    const lsp = (st.tracking||0)*size; const space = ctx.measureText(' ').width + lsp;
    const widths = words.map(w => ctx.measureText(w.text).width);
    const lines = [[]]; let lw = 0; const wrap = n.wrap || 1e9;
    words.forEach((w,i) => { if (lines[lines.length-1].length && lw + space + widths[i] > wrap) { lines.push([]); lw = 0; }
      lw += (lines[lines.length-1].length ? space : 0) + widths[i]; lines[lines.length-1].push(i); });
    const lh = (st.lineHeight || 1.2)*size; const align = st.align || 'left';
    const at = g('at'); const dur = st.reveal ?? 0.4, rise = (st.rise ?? 0.25)*size;
    // backing: a feathered dark quiet zone behind the whole text block, so type over a busy picture keeps its ground
    // (JSON: "backing": {"fill": "rgba(6,8,14,0.7)", "pad": [x, y], "feather": px}); it reveals with the first word
    if (n.backing) { const B = n.backing; const pad = B.pad || [0.5*size, 0.35*size]; const lw0 = Math.max(...lines.map(li => li.reduce((a,i)=>a+widths[i],0) + space*(li.length-1)));
      const x0 = at[0] - (align==='center' ? lw0/2 : align==='right' ? lw0 : 0) - pad[0]; const y0 = at[1] - 0.8*size - pad[1];
      const k0 = E.quint(clamp((t - Math.min(...words.map(w => w.t)))/dur)); ctx.save(); ctx.globalAlpha = alpha*k0;
      ctx.filter = `blur(${B.feather ?? 0.45*size}px)`; ctx.fillStyle = B.fill || 'rgba(6,8,14,0.7)';
      ctx.fillRect(x0, y0, lw0 + 2*pad[0], 1.0*size + (lines.length-1)*lh + 2*pad[1]); ctx.restore(); }
    lines.forEach((li, r) => {
      const total = li.reduce((a,i)=>a+widths[i],0) + space*(li.length-1);
      let x = at[0] - (align==='center' ? total/2 : align==='right' ? total : 0); const y = at[1] + r*lh;
      for (const i of li) { const w = words[i]; const u = clamp((t - w.t)/dur);
        if (u > 0) { const k = E.quint(u); ctx.save(); ctx.globalAlpha = alpha*k; shadowOn(ctx, st);
          ctx.fillStyle = w.color || g('color') || st.color || '#fff'; ctx.fillText(w.text, x, y + rise*(1-k));
          this.logText(ctx, n, w.text, size, x, y, widths[i]); ctx.restore(); }
        x += widths[i] + space; }
    });
  };
  // counter: a number that rolls between values; formats: scale (3.2 quadrillion), int, fixed, times (×330), year
  function fmtNum(v, f) {
    f = f || {}; const d = f.decimals ?? 1;
    if (f.style === 'scale') { const U = [[1e15,'quadrillion'],[1e12,'trillion'],[1e9,'billion'],[1e6,'million'],[1e3,'thousand']];
      for (const [k,name] of U) if (v >= k*0.9995) return (v/k).toFixed(d).replace(/\.0$/, f.keepZero ? '.0' : '') + ' ' + name; return Math.round(v).toString(); }
    if (f.style === 'times') return '×' + Math.round(v).toLocaleString('en-US');
    if (f.style === 'fixed') return v.toFixed(d);
    if (f.style === 'year') return String(Math.round(v));
    return Math.round(v).toLocaleString('en-US');
  }
  nodes.counter = function(ctx, n, t, g) {
    const st = this.typeStyle(n); const size = g('size') || st.size || 96; setText(ctx, st, size);
    const s = (n.prefix||'') + fmtNum(g('value'), n.format) + (n.suffix||''); const at = g('at');
    ctx.textAlign = st.align || 'left'; shadowOn(ctx, st); ctx.fillStyle = g('color') || st.color || '#fff'; ctx.fillText(s, at[0], at[1]);
    const w = ctx.measureText(s).width; const x0 = st.align === 'center' ? at[0]-w/2 : st.align === 'right' ? at[0]-w : at[0];
    ctx.textAlign = 'left'; this.logText(ctx, n, s, size, x0, at[1], w);
  };
  // typewriter: characters appear at a steady rate from "start" (a time), drawn at "at" (a position, like every 2D node); optional caret
  nodes.typewriter = function(ctx, n, t, g, alpha) {
    const st = this.typeStyle(n); const size = st.size || 64; setText(ctx, st, size);
    const full = n.text; const cps = n.cps || 22; const nch = clamp(Math.floor((t - n.start)*cps), 0, full.length);
    const shown = full.slice(0, nch); const at = g('at'); ctx.fillStyle = st.color || '#fff'; shadowOn(ctx, st);
    // wrap by words on the full text so lines do not jump while typing
    const lines = []; let cur = ''; for (const w of full.split(' ')) { const tryL = cur ? cur+' '+w : w; if (n.wrap && ctx.measureText(tryL).width > n.wrap && cur) { lines.push(cur); cur = w; } else cur = tryL; } lines.push(cur);
    let left = nch; const lh = (st.lineHeight||1.25)*size; let lastX = at[0], lastY = at[1];
    lines.forEach((ln, r) => { const part = ln.slice(0, Math.max(0, left)); left -= ln.length + 1;
      const y = at[1] + r*lh; let x = at[0]; if (st.align === 'center') x -= ctx.measureText(ln).width/2;
      if (part) { ctx.fillText(part, x, y); this.logText(ctx, n, part, size, x, y, ctx.measureText(part).width); }
      if (part.length || r === 0) { lastX = x + ctx.measureText(part).width; lastY = y; } });
    if (n.caret !== false) { const blink = nch < full.length || Math.floor((t - n.start)*2.2) % 2 === 0;
      const hide = n.caretUntil !== undefined && t > n.caretUntil;
      if (blink && !hide && t >= n.start - 0.4) { ctx.fillStyle = n.caretColor || st.color || '#fff'; ctx.fillRect(lastX + 4, lastY - size*0.78, Math.max(3, size*0.07), size*0.95); } }
  };
  // flap: split-flap cells flip from one string to another, left to right
  nodes.flap = function(ctx, n, t, g) {
    const st = this.typeStyle(n); const size = st.size || 72; setText(ctx, st, size); ctx.textAlign = 'center';
    const steps = n.steps || [[-1e9, n.from], [n.start, n.to]];
    const len = Math.max(...steps.map(s => s[1].length)); const cw = n.cell ? n.cell[0] : size*0.68, chh = n.cell ? n.cell[1] : size*1.25, gap = n.gap ?? 6;
    const at = g('at'); const total = len*cw + (len-1)*gap; const x0 = st.align === 'center' ? at[0]-total/2 : at[0];
    const flip = n.flip || 0.16, stag = n.charStagger ?? 0.035;
    for (let i = 0; i < len; i++) {
      let cur = ' ', prev = ' ', u = 1;
      for (let s = 0; s < steps.length; s++) { const ts = steps[s][0] + i*stag; if (t >= ts) { prev = cur; cur = (steps[s][1][i] || ' '); u = clamp((t-ts)/flip); } }
      const cx = x0 + i*(cw+gap); const cy = at[1];
      if (n.cellFill) { ctx.fillStyle = n.cellFill; ctx.beginPath(); ctx.roundRect(cx, cy-chh, cw, chh, 6); ctx.fill(); }
      ctx.fillStyle = st.color || '#fff'; const base = cy - chh*0.28;
      if (u < 1 && prev !== cur) { const k = Math.abs(Math.cos(u*Math.PI)); ctx.save(); ctx.translate(cx+cw/2, cy-chh/2); ctx.scale(1, Math.max(0.02,k)); ctx.translate(-(cx+cw/2), -(cy-chh/2));
        ctx.fillText(u < 0.5 ? prev : cur, cx+cw/2, base); ctx.restore(); }
      else ctx.fillText(cur, cx+cw/2, base);
      if (cur.trim() && u >= 1) this.logText(ctx, n, cur, size, cx, base, cw);
      if (n.cellFill) { ctx.fillStyle = 'rgba(0,0,0,0.35)'; ctx.fillRect(cx, cy-chh/2-1, cw, 2); }
    }
    ctx.textAlign = 'left';
  };
  // bars: labelled horizontal bars whose values are tracks (e.g. next-word probabilities)
  nodes.bars = function(ctx, n, t, g, alpha) {
    const st = this.typeStyle(n); const size = st.size || 56; const at = g('at'); const bh = n.barHeight || size*1.1; const gap = n.gap || 22;
    n.items.forEach((it, i) => {
      const v = sample(it.value, t, 0); const y = at[1] + i*(bh+gap); const hi = sample(it.highlight, t, 0);
      setText(ctx, st, size); ctx.textAlign = 'right'; ctx.fillStyle = hi > 0.5 ? (n.hiText || st.color) : (st.color || '#fff');
      ctx.fillText(it.label, at[0] - 24, y + bh*0.72); this.logText(ctx, n, it.label, size, at[0]-24-ctx.measureText(it.label).width, y+bh*0.72, ctx.measureText(it.label).width);
      ctx.fillStyle = n.track || 'rgba(255,255,255,0.08)'; ctx.beginPath(); ctx.roundRect(at[0], y, n.width, bh, bh/2); ctx.fill();
      ctx.fillStyle = hi > 0.5 ? (n.hiFill || n.fill) : (n.fill || '#f2a64a'); ctx.beginPath(); ctx.roundRect(at[0], y, Math.max(bh, n.width*clamp(v)), bh, bh/2); ctx.fill();
      if (n.showValue) { ctx.textAlign = 'left'; ctx.fillStyle = st.color || '#fff'; const s = Math.round(v*100)+'%'; ctx.fillText(s, at[0] + n.width + 24, y + bh*0.72); this.logText(ctx, n, s, size, at[0]+n.width+24, y+bh*0.72, ctx.measureText(s).width); }
    });
    ctx.textAlign = 'left';
  };
  // waveform: speech-like bars, deterministic in t; amp is a track (0 silent .. 1 loud)
  nodes.waveform = function(ctx, n, t, g) {
    const at = g('at'); const N = n.bars || 48; const w = n.width, h = n.height; const amp = g('amp') ?? 1; const bw = Math.max(4, w/N*0.55);
    ctx.fillStyle = g('color') || '#fff';
    for (let i = 0; i < N; i++) { const x = at[0] + i*w/N; const env = 0.35 + 0.65*Math.abs(noise1(i*0.35 + t*(n.speed||2.2), n.seed||1));
      const syl = 0.5 + 0.5*Math.abs(Math.sin(t*(n.rate||5.1) + i*0.22)); const bhh = Math.max(bw, h*amp*env*syl);
      ctx.beginPath(); ctx.roundRect(x, at[1]-bhh/2, bw, bhh, bw/2); ctx.fill(); }
  };
  // arcs: weighted connections from a target point to earlier points (attention); a pulse travels each arc
  // arcs: one curve from every source point to one target, its width by its weight (weights may be a track). Drawn on from the target
  // back to the sources ('draw' 0..1). beads: {per, rate, size, grow}: an even stream of beads on every arc, travelling source -> target,
  // round(per*weight) beads per arc (at least 1), all arcs on one phase grid (one current), each bead fading in at the source and out at
  // the target. glow: px of soft light around the strokes.
  nodes.arcs = function(ctx, n, t, g) {
    const to = g('to'); const from = n.from; const W = g('weights') || from.map(()=>0); const draw = g('draw') ?? 1;
    const lk = n.liftK ?? 0.12;
    from.forEach((p, i) => { const w = W[i] || 0; if (w < 0.01) return;
      const mx = (p[0]+to[0])/2, my = Math.min(p[1], to[1]) - (n.lift ?? 160) - Math.abs(to[0]-p[0])*lk;
      ctx.strokeStyle = n.color || '#f2a64a'; ctx.lineCap = 'round';
      ctx.lineWidth = (n.minWidth||4) + w*(n.maxWidth||16);
      if (n.glow) { ctx.shadowColor = n.color || '#f2a64a'; ctx.shadowBlur = n.glow; }
      const seg = 40; ctx.beginPath();
      for (let k = 0; k <= seg*draw; k++) { const u = k/seg; const x = (1-u)*(1-u)*to[0] + 2*(1-u)*u*mx + u*u*p[0]; const y = (1-u)*(1-u)*to[1] + 2*(1-u)*u*my + u*u*p[1]; k ? ctx.lineTo(x,y) : ctx.moveTo(x,y); }
      ctx.save(); ctx.globalAlpha *= (n.strokeAlpha ?? 1)*(0.35 + 0.65*w); ctx.stroke(); ctx.restore();
      ctx.shadowColor = 'transparent'; ctx.shadowBlur = 0;
      const B = n.beads;
      if (B && draw >= 1) { const k = Math.max(1, Math.round((B.per || 4)*w));
        for (let j = 0; j < k; j++) { const u = ((t*(B.rate || 0.5) + j/k) % 1 + 1) % 1;
          const x = (1-u)*(1-u)*p[0] + 2*(1-u)*u*mx + u*u*to[0]; const y = (1-u)*(1-u)*p[1] + 2*(1-u)*u*my + u*u*to[1];
          const r = (B.size || 4) + w*(B.grow || 4); const a = Math.sin(Math.PI*u);
          const gr = ctx.createRadialGradient(x, y, 0, x, y, r*2.2); gr.addColorStop(0, B.color || '#ffcf7a'); gr.addColorStop(0.45, B.color || '#ffcf7a'); gr.addColorStop(1, 'rgba(255,207,122,0)');
          ctx.save(); ctx.globalAlpha *= a; ctx.fillStyle = gr; ctx.beginPath(); ctx.arc(x, y, r*2.2, 0, 6.2832); ctx.fill(); ctx.restore(); } }
      if (n.pulse && draw >= 1) { const u = ((t*(n.pulse||0.8) + i*0.17) % 1); const x = (1-u)*(1-u)*p[0] + 2*(1-u)*u*mx + u*u*to[0]; const y = (1-u)*(1-u)*p[1] + 2*(1-u)*u*my + u*u*to[1];
        ctx.fillStyle = n.pulseColor || '#fff3dc'; ctx.beginPath(); ctx.arc(x, y, 5 + w*9, 0, 6.2832); ctx.fill(); }
    });
  };
  // gear: a toothed wheel turning (physical power)
  nodes.gear = function(ctx, n, t, g) {
    const [cx, cy] = g('at'); const r = n.radius, T = n.teeth || 12; const a0 = (g('angle') ?? ((t - (n.t0||0))*(n.speed||30))) * Math.PI/180;
    ctx.fillStyle = g('fill') || '#8d96a3'; ctx.beginPath();
    for (let i = 0; i < T*4; i++) { const a = a0 + i/(T*4)*Math.PI*2; const rr = (i%4 < 2) ? r : r*0.82; ctx.lineTo(cx + rr*Math.cos(a), cy + rr*Math.sin(a)); }
    ctx.closePath(); ctx.fill(); ctx.globalCompositeOperation = 'destination-out'; ctx.beginPath(); ctx.arc(cx, cy, r*0.3, 0, 6.2832); ctx.fill(); ctx.globalCompositeOperation = 'source-over';
    if (n.rim) { ctx.strokeStyle = n.rim; ctx.lineWidth = 3; ctx.beginPath(); ctx.arc(cx, cy, r*0.55, 0, 6.2832); ctx.stroke(); }
  };
  // tiles: a row of token tiles (image + word); per-tile reveal times, highlight tracks, word swaps
  nodes.tiles = function(ctx, n, t, g, alpha) {
    const st = this.typeStyle(n); const img = this.images.get(n.asset); const [tw, th] = n.tile || [200, 110]; const gap = n.gap ?? 18;
    const at = g('at'); const items = n.items; const total = items.reduce((a,it)=>a + (it.w || tw), 0) + gap*(items.length-1);
    let x = (st.align === 'center') ? at[0] - total/2 : at[0];
    n._centers = [];
    items.forEach((it, i) => {
      const w = it.w || tw; const r = clamp((t - (it.at ?? -1e9)) / 0.45); const k = E.spring(r);
      const hi = sample(it.glow, t, 0); const lift = hi*12;
      n._centers.push([x + w/2, at[1] - th/2]);
      if (r > 0) { ctx.save(); ctx.globalAlpha = alpha*clamp(r*3); const cx = x + w/2, cy = at[1] - th/2 - lift + (1-k)*40;
        ctx.translate(cx, cy); const sc = 0.6 + 0.4*k; ctx.scale(sc, sc); ctx.translate(-cx, -cy);
        if (hi > 0.01) { ctx.shadowColor = n.glowColor || 'rgba(255,190,90,0.95)'; ctx.shadowBlur = 40*hi; }
        if (img) ctx.drawImage(img, x, cy - th/2, w, th); else { ctx.fillStyle = it.fill || '#e9a24f'; ctx.beginPath(); ctx.roundRect(x, cy-th/2, w, th, 14); ctx.fill(); }
        ctx.shadowBlur = 0; ctx.shadowColor = 'transparent';
        let word = it.word, swapT = null, prevW = it.word;   /* swap: [t, word] or a list of them */
        const sw = it.swap ? (Array.isArray(it.swap[0]) ? it.swap : [it.swap]) : [];
        for (const [ts, w2] of sw) if (t >= ts) { prevW = word; word = w2; swapT = ts; }
        const dim = sample(it.dim, t, 0);
        setText(ctx, st, st.size || 54); ctx.textAlign = 'center'; ctx.fillStyle = dim > 0.5 ? (n.dimText || 'rgba(40,24,8,0.45)') : (it.color || st.color || '#2a1606');
        if (word) { const flipU = swapT !== null ? clamp((t - swapT)/0.22) : 1; ctx.save(); ctx.translate(cx, cy); ctx.scale(1, Math.max(0.05, Math.abs(Math.cos(flipU*Math.PI))) || 1); ctx.translate(-cx, -cy);
          ctx.globalAlpha = alpha*clamp(r*3)*clamp((sc - 0.955)/0.045);   /* the word lands as the tile settles: never read below 95.5% size */
          ctx.fillText(flipU < 0.5 && swapT !== null ? prevW : word, cx, cy + (st.size||54)*0.34); ctx.restore();
          this.logText(ctx, n, word, (st.size||54), cx - ctx.measureText(word).width/2, cy + (st.size||54)*0.34, ctx.measureText(word).width); }
        ctx.restore(); }
      x += w + gap;
    });
    ctx.textAlign = 'left';
  };
  nodes.path = function(ctx, n, t, g) { const pts = n.tracks && n.tracks.points ? sample(n.tracks.points, t) : n.points; const draw = g('draw') ?? 1;
    ctx.strokeStyle = g('stroke'); ctx.lineWidth = g('width') || 6; ctx.lineCap = 'round'; ctx.lineJoin = 'round'; if (n.dash) ctx.setLineDash(n.dash);
    let L = 0; const seg = []; for (let i=1;i<pts.length;i++){ const d=Math.hypot(pts[i][0]-pts[i-1][0], pts[i][1]-pts[i-1][1]); seg.push(d); L+=d; }
    let left = L*draw; ctx.beginPath(); ctx.moveTo(pts[0][0], pts[0][1]);
    for (let i=1;i<pts.length && left>0;i++){ const f=Math.min(1,left/seg[i-1]); ctx.lineTo(pts[i-1][0]+(pts[i][0]-pts[i-1][0])*f, pts[i-1][1]+(pts[i][1]-pts[i-1][1])*f); left-=seg[i-1]; }
    ctx.stroke(); ctx.setLineDash([]); };
  // motes: slow out-of-focus dust (ambient motion layer)
  nodes.motes = function(ctx, n, t) { const N = n.count || 40, W = this.W, H = this.H; const col = n.rgb || '255,226,190';
    for (let i=0;i<N;i++){ const r = n.size||[3,9]; const rad = r[0]+(r[1]-r[0])*rnd(i+5,3); const sp = (n.speed||12)*(0.5+rnd(i+9,3));
      const x = ((rnd(i,3)*W + t*sp*(rnd(i+2,3)-0.3)*2 + 40*Math.sin(t*0.13+i)) % (W+80) + W+80) % (W+80) - 40;
      const y = ((rnd(i+1,3)*H - t*sp*0.35 + 30*Math.sin(t*0.17+i*1.3)) % (H+80) + H+80) % (H+80) - 40;
      const a = (n.opacity||0.3)*(0.4+0.6*rnd(i+3,3))*(0.75+0.25*Math.sin(t*0.6+i));
      const gr = ctx.createRadialGradient(x,y,0,x,y,rad); gr.addColorStop(0,`rgba(${col},${a})`); gr.addColorStop(1,`rgba(${col},0)`);
      ctx.fillStyle = gr; ctx.beginPath(); ctx.arc(x,y,rad,0,6.2832); ctx.fill(); } };

  // =========================== generic 3D ===========================
  const sub = (a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]], dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
  const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]];
  const nrm = a => { const l = Math.hypot(a[0],a[1],a[2])||1; return [a[0]/l,a[1]/l,a[2]/l]; };
  function camera(film, n, t) {
    const c = n.camera; const p = sample(c.pos, t), tg = sample(c.target, t), fov = sample(c.fov, t, 40), roll = sample(c.roll, t, 0)*Math.PI/180;
    const f = nrm(sub(tg, p)); let r = nrm(cross(f, [0,1,0])); let u = cross(r, f);
    if (roll) { const cr = Math.cos(roll), sr = Math.sin(roll); const r2 = r.map((v,i)=>v*cr + u[i]*sr), u2 = u.map((v,i)=>u[i]*cr - r[i]*sr); r = r2; u = u2; }
    const F = (film.H/2)/Math.tan(fov*Math.PI/360);
    const fog = n.fog || {}; const foc = n.focus || {};
    return {p, f, r, u, F, near: c.near || 0.05, W: film.W, H: film.H,
      fogNear: sample(fog.near, t, 1e9), fogFar: sample(fog.far, t, 2e9), fogMin: fog.min ?? 0,
      focus: sample(foc.dist, t, 0), aperture: sample(foc.aperture, t, 0)};
  }
  function project(cam, q) {
    const d = sub(q, cam.p); const z = dot(d, cam.f); if (z < cam.near) return null;
    const s = cam.F / z; return [cam.W/2 + dot(d, cam.r)*s, cam.H/2 - dot(d, cam.u)*s, z, s];
  }
  const fogK = (cam, z) => cam.fogFar > 1e8 ? 1 : lerp(1, cam.fogMin, clamp((z - cam.fogNear)/(cam.fogFar - cam.fogNear)));
  const coc = (cam, z) => cam.aperture ? cam.aperture * Math.abs(z - cam.focus) / z : 0;   // blur in px

  // formations: deterministic positions for instance i of N at time t
  const shapeCache = new Map();
  function cells(shape) {
    const key = JSON.stringify(shape); if (shapeCache.has(key)) return shapeCache.get(key);
    const out = []; const n = shape.n || 10; const side = shape.side || 1; const h = side/2; const st = side/(n-1 || 1);
    const centers = shape.centers || [shape.center || [0,0,0]];
    for (const c of centers) for (let x=0;x<n;x++) for (let y=0;y<n;y++) for (let z=0;z<n;z++) {
      if (shape.shell !== false && !(x===0||y===0||z===0||x===n-1||y===n-1||z===n-1)) continue;
      out.push([c[0]-h+x*st, c[1]-h+y*st + (shape.sitting ? h : 0), c[2]-h+z*st]); }
    shapeCache.set(key, out); return out;
  }
  // box: a w x h x d lattice of nx x ny x nz points (shell by default), repeated for each centre; offsets relative to the centre
  function boxCells(shape) {
    const key = 'B'+JSON.stringify([shape.size, shape.n, shape.shell, shape.centers ? shape.centers.length : 1]); if (shapeCache.has(key)) return shapeCache.get(key);
    const [w,h,d] = shape.size, [nx,ny,nz] = shape.n; const out = []; const k = shape.centers ? shape.centers.length : 1;
    for (let c = 0; c < k; c++) for (let x=0;x<nx;x++) for (let y=0;y<ny;y++) for (let z=0;z<nz;z++) {
      if (shape.shell !== false && !(x===0||y===0||z===0||x===nx-1||y===ny-1||z===nz-1)) continue;
      out.push([-w/2 + w*x/Math.max(1,nx-1), -h/2 + h*y/Math.max(1,ny-1), -d/2 + d*z/Math.max(1,nz-1)]); }
    shapeCache.set(key, out); return out;
  }
  function textPoints(shape) {
    const key = 'T'+JSON.stringify(shape); if (shapeCache.has(key)) return shapeCache.get(key);
    const c = document.createElement('canvas'); const fs = 120; c.width = 2400; c.height = 200; const x = c.getContext('2d');
    x.font = `700 ${fs}px ${shape.family || 'sans-serif'}`; x.fillStyle = '#fff'; x.textBaseline = 'middle'; x.fillText(shape.string, 10, 100);
    const w = Math.ceil(x.measureText(shape.string).width) + 20; const data = x.getImageData(0,0,c.width,c.height).data; const pts = []; const step = shape.step || 6;
    for (let py = 0; py < 200; py += step) for (let px = 0; px < w; px += step) if (data[(py*c.width + px)*4] > 128) pts.push([px, py]);
    const sc = (shape.height || 1)/fs; const cx = w/2, cy = 100; const ce = shape.center || [0,0,0];
    const out = pts.map(([px,py]) => [ce[0] + (px-cx)*sc, ce[1] - (py-cy)*sc, ce[2]]);
    shapeCache.set(key, out); return out;
  }
  function pathAt(pts, u) {   // u in [0,1] along a polyline by length
    let L = 0; const cum = [0]; for (let i=1;i<pts.length;i++){ L += Math.hypot(...sub(pts[i], pts[i-1])); cum.push(L); }
    const d = u*L; let i = 1; while (i < cum.length-1 && cum[i] < d) i++;
    const f = (d - cum[i-1])/((cum[i]-cum[i-1])||1); const a = pts[i-1], b = pts[i];
    return [[a[0]+(b[0]-a[0])*f, a[1]+(b[1]-a[1])*f, a[2]+(b[2]-a[2])*f], nrm(sub(b,a)), L];
  }
  // inset: the lattice is shrunk by one tile so the drawn outer edge (tile centres plus half a tile each side) equals the stated side
  const insetCache = new WeakMap();
  function insetShape(s) { let d = insetCache.get(s); if (d) return d; d = Object.assign({}, s); delete d.inset;
    if (d.side) d.side = s.side - s.inset; if (Array.isArray(d.size)) d.size = s.size.map(v => v - s.inset); insetCache.set(s, d); return d; }
  function shapeAt(shape, i, N, t, seed) {
    if (shape.inset) shape = insetShape(shape);
    const r1 = rnd(i, seed), r2 = rnd(i+101, seed), r3 = rnd(i+202, seed);
    const yaw = (sample(shape.yaw, t, 0))*Math.PI/180;
    const rot = (p, c) => { if (!yaw) return p; const dx = p[0]-c[0], dz = p[2]-c[2]; return [c[0] + dx*Math.cos(yaw) - dz*Math.sin(yaw), p[1], c[2] + dx*Math.sin(yaw) + dz*Math.cos(yaw)]; };
    switch (shape.kind) {
      case 'point': { const c = sample(shape.center, t); const s = shape.spread || 0; const th = r1*6.2832, ph = Math.acos(2*r2-1), rr = s*Math.cbrt(r3);
        return [c[0]+rr*Math.sin(ph)*Math.cos(th), c[1]+rr*Math.cos(ph), c[2]+rr*Math.sin(ph)*Math.sin(th)]; }
      case 'scatter': { const c = sample(shape.center, t); const s = shape.size; const drift = shape.drift || 0;
        return [c[0]+(r1-0.5)*s[0] + drift*noise1(t*0.3+i, 1), c[1]+(r2-0.5)*s[1] + drift*noise1(t*0.27+i, 2), c[2]+(r3-0.5)*s[2] + drift*noise1(t*0.31+i, 3)]; }
      case 'box': { const C = boxCells(shape); const per = C.length/(shape.centers ? shape.centers.length : 1); const idx = Math.floor(i*C.length/N) % C.length;
        const ci = Math.floor(idx/per); const cs = shape.centers ? sample(shape.centers[ci], t) : sample(shape.center, t, [0,0,0]); const p = C[idx];
        return rot([cs[0]+p[0], cs[1]+p[1], cs[2]+p[2]], cs); }
      case 'cube': case 'cubes': { const C = cells(shape); const idx = N <= C.length ? Math.floor(i*C.length/N) : i % C.length; const p = C[idx];
        const c = (shape.centers ? shape.centers[Math.floor(idx/(C.length/shape.centers.length))] : shape.center) || [0,0,0]; return rot(p, c); }
      case 'grid': { const cols = shape.cols, rows = shape.rows || Math.ceil(N/cols); const gx = shape.gap[0], gy = shape.gap[1]; const c = shape.center;
        const col = i % cols, row = Math.floor(i/cols) % rows; const x = (col - (cols-1)/2)*gx, y = ((rows-1)/2 - row)*gy;
        return shape.plane === 'xz' ? [c[0]+x, c[1], c[2]+y] : [c[0]+x, c[1]+y, c[2]]; }
      case 'list': { const p = shape.points[i % shape.points.length]; return p; }
      case 'ring': { const c = shape.center, R = shape.radius; const a = i/N*6.2832 + (t*(shape.spin||0));
        if (shape.plane === 'xy') return [c[0]+R*Math.cos(a), c[1]+R*Math.sin(a), c[2] + (shape.wobble||0)*Math.sin(a*3+t)];   // an upright wheel facing the camera
        return [c[0]+R*Math.cos(a), c[1] + (shape.wobble||0)*Math.sin(a*3+t), c[2]+R*Math.sin(a)]; }
      case 'text': { const P = textPoints(shape); return P[i % P.length]; }
      case 'path': case 'stream': {
        const loop = shape.kind === 'stream' || shape.loop; const speed = shape.speed || 0; const pts = shape.points;
        let u = (i/N + r1*(shape.jitterU||0.6)/N); if (speed) { const L = pathAt(pts, 0)[2] || 1; u += t*speed/L; }
        if (loop) u = ((u % 1) + 1) % 1; else u = clamp(u);
        // reach / tail: a flow that grows out from its source (reach 0 -> 1) and drains away from it (tail 0 -> 1): tokens
        // outside [tail, reach] along the path are not drawn, so a stream starts and ends as moving matter, not as a fade
        if (shape.reach !== undefined && u > sample(shape.reach, t, 1)) return null;
        if (shape.tail !== undefined && u < sample(shape.tail, t, 0)) return null;
        const [p, dir] = pathAt(pts, u); const sp = sample(shape.spread, t, 0);
        const side = nrm(cross(dir, [0,1,0])); const a = (r2-0.5)*sp, b = (r3-0.5)*sp*(shape.flat ? 0.15 : 1);
        const w = (shape.wave||0)*Math.sin(u*25 - t*3 + i*0.2);
        return [p[0] + side[0]*a, p[1] + b + w, p[2] + side[2]*a]; }
    }
    return [0,0,0];
  }
  const ents = {};
  ents.swarm = function(e, t, cam, items, alpha, ctx) {
    const N = e.count; const F = e.formations; const seed = e.seed || 1; const size = sample(e.size, t, 1);
    const show = sample(e.show, t, 1); const jit = e.jitter || {amp: 0, freq: 0.5};
    const imgId = e.asset; const words = e.words; const film = this;   // e.assets: a list of sprites, spread over the agents (variety, not copies)
    let k = 0; while (k+1 < F.length && t >= F[k+1].at) k++;
    const rankCache = e._rank || (e._rank = {});
    const pos = (tt, i) => {
      let kk = 0; while (kk+1 < F.length && tt >= F[kk+1].at) kk++;
      const fo = F[kk]; let to = shapeAt(fo.shape, i, N, tt, seed); if (!to) return null;
      if (kk > 0 || fo.from) {
        const prevShape = kk > 0 ? F[kk-1].shape : fo.from;
        let rank = i/N; if (fo.order === 'random') rank = rnd(i, seed+9); else if (fo.order === 'reverse') rank = 1 - i/N;
        else if (fo.order === 'distance') { const key = kk; if (!rankCache[key]) { const o = fo.origin || [0,0,0]; const ds = []; for (let q=0;q<N;q++) ds.push(Math.hypot(...sub(shapeAt(fo.shape,q,N,fo.at,seed), o))); const mx = Math.max(...ds)||1; rankCache[key] = ds.map(d=>d/mx); } rank = rankCache[key][i]; }
        const delay = (fo.stagger || 0)*rank; const u = clamp((tt - fo.at - delay)/(fo.dur || 1));
        if (u < 1) { const from = shapeAt(prevShape, i, N, tt, seed) || to; const kE = ease(fo.ease || 'inoutquint')(u);
          to = [lerp(from[0],to[0],kE), lerp(from[1],to[1],kE) + (fo.arc||0)*Math.sin(Math.PI*u)*(0.6+0.8*rnd(i+7,seed)), lerp(from[2],to[2],kE)]; }
      }
      if (jit.amp) { const a = sample(jit.amp, tt, 0); to = [to[0] + a*noise1(tt*jit.freq + i*1.7, 11), to[1] + a*noise1(tt*jit.freq + i*1.3, 12), to[2] + a*noise1(tt*jit.freq + i*0.9, 13)]; }
      return to;
    };
    const nShow = Math.floor(N*show);
    for (let i = 0; i < nShow; i++) {
      const p = pos(t, i); if (!p) continue; const pr = project(cam, p); if (!pr) continue; const [sx, sy, z, s] = pr;
      const px = size*s*(0.92 + 0.16*rnd(i+33, seed)); if (px < 0.7 || sx < -px*4 || sx > cam.W+px*4 || sy < -px*4 || sy > cam.H+px*4) continue;
      const fa = fogK(cam, z); const blurPx = coc(cam, z); const lvl = blurPx < 1.2 ? 0 : blurPx < 3 ? 2 : blurPx < 6 ? 4 : blurPx < 12 ? 8 : 16;
      let streak = null;
      if (e.streak) { const p0 = pos(t - 1/30, i); const pp = p0 && project(cam, p0); if (pp) { const dx = sx - pp[0], dy = sy - pp[1]; if (Math.hypot(dx,dy) > px*(e.streakMin ?? 0.4)) streak = [dx, dy]; } }
      const rotA = (e.spin || 0) * noise1(t*0.4 + i, 5) * Math.PI/180;
      items.push({z, draw: () => {
        ctx.globalAlpha = alpha*fa*(e.opacity ?? 1);
        if (streak) { const L = Math.min(Math.hypot(...streak)*(e.streak||1), px*4); const a = Math.atan2(streak[1], streak[0]);
          const gr = ctx.createLinearGradient(sx - L*Math.cos(a), sy - L*Math.sin(a), sx, sy); gr.addColorStop(0, 'rgba(255,170,70,0)'); gr.addColorStop(1, e.streakColor || 'rgba(255,184,90,0.55)');
          ctx.strokeStyle = gr; ctx.lineWidth = px*0.55; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(sx - L*Math.cos(a), sy - L*Math.sin(a)); ctx.lineTo(sx, sy); ctx.stroke(); }
        // QA: a tile drawn over a word that is already on screen is a crossing (the swarm passes in front of a label)
        if (film.qa && film.qa._words && ctx.globalAlpha > 0.31) { const tb = [sx - px/2, sy - px/2, px, px];
          for (const wb of film.qa._words) { const b = wb.box; const ox = Math.min(tb[0]+tb[2], b[0]+b[2]) - Math.max(tb[0], b[0]), oy = Math.min(tb[1]+tb[3], b[1]+b[3]) - Math.max(tb[1], b[1]);
            if (ox > 8 && oy > 8) film.qa.push({id: e.id, cross: wb.id + ':' + wb.text, text: '', tier: 'cross', px: 999, alpha: 1, box: tb}); } }
        const img = film.blurred(e.assets ? e.assets[Math.floor(rnd(i+51, seed)*e.assets.length) % e.assets.length] : imgId, lvl); const pad = img._pad ? img._pad*px : 0; const h = px*(img.height - (img._pad? 2*img._pad*128 : 0))/(img.width - (img._pad ? 2*img._pad*128 : 0));
        if (rotA) { ctx.save(); ctx.translate(sx, sy); ctx.rotate(rotA); ctx.drawImage(img, -px/2 - pad, -h/2 - pad, px + 2*pad, h + 2*pad); ctx.restore(); }
        else ctx.drawImage(img, sx - px/2 - pad, sy - h/2 - pad, px + 2*pad, h + 2*pad);
        if (words && px >= (e.wordMin || 34) && !lvl) { const w = words[i % words.length]; const fsz = px*(e.wordScale || 0.3);
          ctx.font = `600 ${fsz}px ${e.family || 'sans-serif'}`; ctx.fillStyle = e.wordColor || '#2a1606';
          const mw = ctx.measureText(w).width; const sc = Math.min(1, px*0.84/mw);
          // words read only inside title-safe: they fade in over the last 60 px of the safe box and are logged for the text QA
          const S = film.safe || [96, 54, 1824, 1026]; const hw = mw*sc/2, hh = fsz*sc*0.6;
          const margin = Math.min(sx - hw - S[0], S[2] - (sx + hw), sy - hh - S[1], S[3] - (sy + hh)); const wa = clamp(margin/60)*clamp((px - (e.wordMin || 34))/((e.wordMin || 34)*0.08));
          if (wa > 0) { ctx.save(); ctx.globalAlpha *= wa; ctx.textAlign = 'left'; ctx.translate(sx - hw, sy + fsz*0.34*sc); ctx.scale(sc, sc); ctx.fillText(w, 0, 0);
            film.logText(ctx, {id: e.id, tier: e.wordTier || null}, w, fsz, 0, 0, mw);
            if (film.qa && film.qa.length) { const q = film.qa[film.qa.length-1]; q.swarm = true; (film.qa._words || (film.qa._words = [])).push(q); }
            ctx.restore(); } }
      }});
    }
  };
  // panel: a 2D node tree on a camera-facing card placed in 3D (cards, pages, screens)
  ents.panel = function(e, t, cam, items, alpha, ctx) {
    const at = sample(e.tracks && e.tracks.at || e.at, t); const pr = project(cam, at); if (!pr) return; const [sx, sy, z, s] = pr;
    const [w, h] = e.size; const width = sample(e.tracks && e.tracks.width || e.width, t, 1); const k = width*s/w;
    const blurPx = e.noBlur ? 0 : coc(cam, z); const fa = e.noFog ? 1 : fogK(cam, z); const film = this;
    items.push({z: z - (e.zBias || 0), draw: () => {
      ctx.save(); ctx.globalAlpha = alpha*fa; if (e.blend) ctx.globalCompositeOperation = e.blend; ctx.translate(sx, sy); const rot = sample(e.tracks && e.tracks.rotate || e.rotate, t, 0); if (rot) ctx.rotate(rot*Math.PI/180);
      ctx.scale(k, k); ctx.translate(-w/2, -h/2); if (blurPx > 1) ctx.filter = `blur(${(blurPx/k).toFixed(2)}px)`;
      if (e.fill || e.asset) { if (e.shadow) { ctx.shadowColor = 'rgba(0,0,0,0.55)'; ctx.shadowBlur = 60; ctx.shadowOffsetY = 26; }
        if (e.asset) ctx.drawImage(film.images.get(e.asset), 0, 0, w, h); else { ctx.fillStyle = e.fill; ctx.beginPath(); ctx.roundRect(0,0,w,h, e.radius||0); ctx.fill(); }
        ctx.shadowColor = 'transparent'; ctx.shadowBlur = 0; ctx.shadowOffsetY = 0;
        if (e.stroke) { ctx.strokeStyle = e.stroke; ctx.lineWidth = e.strokeWidth || 4; ctx.beginPath(); ctx.roundRect(0,0,w,h, e.radius||0); ctx.stroke(); } }
      // face: the children are laid out on a flat face of the object (a screen, a page) of size face.w x face.h and mapped
      // through its top-left, top-right and bottom-left corners in plate px, so they sit on an angled surface (exact for an
      // orthographic plate: the map is affine)
      if (e.face) { const F = e.face, a = (F.tr[0]-F.tl[0])/F.w, b = (F.tr[1]-F.tl[1])/F.w, c = (F.bl[0]-F.tl[0])/F.h, d = (F.bl[1]-F.tl[1])/F.h; ctx.transform(a, b, c, d, F.tl[0], F.tl[1]); }
      // mblur on a panel: screen px along mblurAngle (a fast fall or throw), applied to its children as one layer
      const mbE = e.tracks && e.tracks.mblur ? sample(e.tracks.mblur, t, 0) : 0;
      if (mbE > 1) film.node(ctx, {type: 'group', children: e.children || [], tracks: {mblur: [[0, mbE/k]]}, mblurAngle: e.mblurAngle}, t, ctx.globalAlpha);
      else for (const c of (e.children||[])) film.node(ctx, c, t, ctx.globalAlpha);
      ctx.restore();
    }});
  };
  // label3d: type anchored to a 3D point, drawn at a fixed screen size above everything (never drifts)
  ents.label3d = function(e, t, cam, items, alpha, ctx, labels) {
    const at = sample(e.tracks && e.tracks.at || e.at, t); const pr = project(cam, at); if (!pr) return; const film = this;
    labels.push(() => { const node = Object.assign({}, e, {type: e.as || 'text', at: [pr[0] + (e.dx||0), pr[1] + (e.dy||0)], pos: [pr[0] + (e.dx||0), pr[1] + (e.dy||0)], in: undefined, out: undefined, time: undefined});
      if (e.leader) { ctx.save(); ctx.globalAlpha = alpha*0.8; ctx.strokeStyle = e.leaderColor || 'rgba(255,240,220,0.7)'; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(pr[0], pr[1]); ctx.lineTo(pr[0] + (e.dx||0)*0.92, pr[1] + (e.dy||0)*0.8); ctx.stroke(); ctx.restore(); }
      ctx.save(); ctx.globalAlpha = alpha; const R = Q.nodes[node.type]; R.call(film, ctx, node, t, k => sample(node.tracks && node.tracks[k], t, node[k]), alpha); ctx.restore(); });
  };
  ents.line3d = function(e, t, cam, items, alpha, ctx) {
    const pts = e.tracks && e.tracks.points ? sample(e.tracks.points, t) : e.points;   /* a static point list is not a track */ const draw = sample(e.tracks && e.tracks.draw || e.draw, t, 1); const film = this;
    let L = 0; const seg = []; for (let i=1;i<pts.length;i++){ const d = Math.hypot(...sub(pts[i], pts[i-1])); seg.push(d); L += d; }
    let left = L*draw; const P = []; P.push(pts[0]);
    for (let i=1;i<pts.length && left>0;i++){ const f = Math.min(1, left/seg[i-1]); P.push(pts[i-1].map((v,j)=>v + (pts[i][j]-v)*f)); left -= seg[i-1]; }
    const sub2 = []; for (let i=1;i<P.length;i++) for (let q=0;q<8;q++) { sub2.push(P[i-1].map((v,j)=>v+(P[i][j]-v)*q/8)); } sub2.push(P[P.length-1]);
    const sp = sub2.map(p => project(cam, p)); const zs = sp.filter(Boolean).map(p=>p[2]);
    if (!zs.length) return;
    items.push({z: Math.max(...zs) + (e.zBias||0), draw: () => { ctx.save(); ctx.globalAlpha = alpha; ctx.strokeStyle = e.color; ctx.lineWidth = e.width || 6; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
      if (e.glow) { ctx.shadowColor = e.color; ctx.shadowBlur = e.glow; } ctx.beginPath(); let pen = false;
      for (const p of sp) { if (!p) { pen = false; continue; } pen ? ctx.lineTo(p[0], p[1]) : ctx.moveTo(p[0], p[1]); pen = true; } ctx.stroke(); ctx.restore(); }});
  };
  // grid: a ground plane of lines that fade with distance (the floor of the space)
  ents.grid = function(e, t, cam, items, alpha, ctx) {
    const y = e.y || 0, sp = e.spacing || 10, ext = e.extent || 400; const c = e.center || [0,0,0];
    ctx.save(); ctx.lineWidth = e.width || 2; ctx.strokeStyle = e.color || 'rgba(120,140,180,0.25)';
    const segs = 24;
    for (let axis = 0; axis < 2; axis++) for (let v = -ext; v <= ext; v += sp) {
      let prev = null;
      for (let q = 0; q <= segs; q++) { const u = -ext + 2*ext*q/segs; const p = axis ? [c[0]+v, y, c[2]+u] : [c[0]+u, y, c[2]+v]; const pr = project(cam, p);
        if (pr && prev) { const f = fogK(cam, pr[2]); ctx.globalAlpha = alpha*f*(e.opacity ?? 1); ctx.beginPath(); ctx.moveTo(prev[0], prev[1]); ctx.lineTo(pr[0], pr[1]); ctx.stroke(); }
        prev = pr; }
    }
    ctx.restore();
  };
  nodes.space3d = function(ctx, n, t, g, alpha) {
    const cam = camera(this, n, t); const items = [], labels = [];
    for (const e of (n.entities||[])) {
      if (e.time && (t < e.time[0] || t > e.time[1])) continue;
      if (e.in && t < e.in.at) continue; if (e.out && t > e.out.at + (e.out.dur ?? 0.6)) continue;
      const L = this.life(e, t); const a = alpha * L.op * sample(e.tracks && e.tracks.opacity, t, e.opacity ?? 1); if (a <= 0.002) continue;
      ents[e.type].call(this, e, t, cam, items, a, ctx, labels);
    }
    items.sort((p, q) => q.z - p.z);
    ctx.save(); for (const it of items) it.draw(); ctx.restore();
    ctx.save(); for (const l of labels) l(); ctx.restore();
  };

  return { Film, Cues, sample, ease, nodes, ents, fmtNum, norm, project, camera };
})();
if (typeof module !== 'undefined') module.exports = Q;
