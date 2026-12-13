/* Video-agnostic player/compiler.
   Reads a video JSON (frame, fps, duration, fonts, assets, camera, root node tree, audio)
   and draws frame t on a 2D canvas. Nothing here knows about any particular film:
   every value comes from the JSON. */
'use strict';
const Player = (() => {
  // ---------- easing ----------
  const E = {
    linear: t => t,
    'in': t => t*t*t,
    'out': t => 1-Math.pow(1-t,3),
    'inout': t => t<.5 ? 4*t*t*t : 1-Math.pow(-2*t+2,3)/2,
    'sine': t => -(Math.cos(Math.PI*t)-1)/2,
    'smoother': t => t*t*t*(t*(t*6-15)+10),
    'back-out': t => { const c1=1.70158*0.6, c3=c1+1; return 1+c3*Math.pow(t-1,3)+c1*Math.pow(t-1,2); },
    'step': t => (t<1?0:1),
    'quint': t => 1-Math.pow(1-t,5),                     // the film's signature ease-out
    'inquint': t => t*t*t*t*t,
    'inoutquint': t => t<.5 ? 16*Math.pow(t,5) : 1-Math.pow(-2*t+2,5)/2,
  };
  const ease = (name) => {
    if (!name) return E.inout;
    if (Array.isArray(name)) { // cubic-bezier [x1,y1,x2,y2]
      const [x1,y1,x2,y2]=name;
      return t => { let lo=0,hi=1,u=t; for(let i=0;i<24;i++){u=(lo+hi)/2; const x=3*(1-u)*(1-u)*u*x1+3*(1-u)*u*u*x2+u*u*u; if(x<t)lo=u; else hi=u;} return 3*(1-u)*(1-u)*u*y1+3*(1-u)*u*u*y2+u*u*u; };
    }
    return E[name] || E.inout;
  };
  // track: [[t, value, ease, interp], ...]; ease applies to the segment ENDING at that key.
  // interp 'log' interpolates in log space (zoom), 'hold' holds.
  function sample(track, t, dflt) {
    if (track === undefined) return dflt;
    if (!Array.isArray(track)) return track;
    if (!track.length) return dflt;
    if (t <= track[0][0]) return track[0][1];
    const last = track[track.length-1];
    if (t >= last[0]) return last[1];
    let i = 1; while (i < track.length && track[i][0] < t) i++;
    const a = track[i-1], b = track[i];
    const u = (t - a[0]) / Math.max(1e-9, b[0]-a[0]);
    const k = ease(b[2])(u);
    const lerp = (x,y) => {
      if (typeof x === 'number') {
        if (b[3] === 'log') return Math.exp(Math.log(x) + (Math.log(y)-Math.log(x))*k);
        if (b[3] === 'hold') return x;
        return x + (y-x)*k;
      }
      if (Array.isArray(x)) return x.map((v,j)=>lerp(v,y[j]));
      return u < 1 ? x : y;
    };
    return lerp(a[1], b[1]);
  }

  class Film {
    constructor(spec, base) {
      this.spec = spec; this.base = base || '';
      this.W = spec.frame[0]; this.H = spec.frame[1];
      this.images = new Map(); this.seqCache = new Map();
    }
    url(src){ return this.base + src; }
    async load(onprogress) {
      const sp = this.spec;
      for (const f of (sp.fonts||[])) {
        const ff = new FontFace(f.family, `url(${this.url(f.src)})`, {weight: String(f.weight||400)});
        await ff.load(); document.fonts.add(ff);
      }
      const ids = Object.keys(sp.assets||{}).filter(k => (sp.assets[k].kind||'image')==='image');
      let n=0;
      await Promise.all(ids.map(async id => {
        const img = new Image(); img.decoding='async'; img.src = this.url(sp.assets[id].src);
        await img.decode(); this.images.set(id, img); n++; onprogress && onprogress(n/ids.length);
      }));
    }
    // sequences load lazily: frames are files src.replace('{n}', zero-padded index)
    async seqFrame(id, i) {
      const a = this.spec.assets[id];
      const idx = Math.max(0, Math.min(a.count-1, i));
      const key = id+'#'+idx;
      if (this.seqCache.has(key)) return this.seqCache.get(key);
      const img = new Image();
      img.src = this.url(a.src.replace('{n}', String(idx+(a.first||0)).padStart(a.pad||4,'0')));
      await img.decode();
      this.seqCache.set(key, img);
      if (this.seqCache.size > (this.spec.seqCache||90)) { const k=this.seqCache.keys().next().value; this.seqCache.delete(k); }
      return img;
    }
    // collect sequence frames needed at time t (so render can await them)
    async prepare(t) {
      const need = [];
      const walk = (n) => {
        if (n.time && (t < n.time[0] || t > n.time[1])) return;
        if (n.type === 'sequence') {
          const a = this.spec.assets[n.asset];
          const fps = n.fps || a.fps || this.spec.fps;
          const i = Math.floor(((t - (n.start ?? n.time[0])) * fps) + 1e-6);
          need.push(this.seqFrame(n.asset, i).then(img => n._img = img));
        }
        (n.children||[]).forEach(walk); (n.layers||[]).forEach(walk);
      };
      walk(this.spec.root);
      await Promise.all(need);
    }
    draw(ctx, t) {
      const sp = this.spec;
      ctx.setTransform(1,0,0,1,0,0); ctx.globalAlpha = 1; ctx.filter='none';
      ctx.fillStyle = sp.background || '#000'; ctx.fillRect(0,0,this.W,this.H);
      this.node(ctx, sp.root, t, 1);
    }
    node(ctx, n, t, parentAlpha) {
      if (n.time && (t < n.time[0] || t > n.time[1])) return;
      const tr = n.tracks || {};
      const g = k => sample(tr[k], t, (n[k] !== undefined ? n[k] : undefined));
      const opacity = sample(tr.opacity, t, n.opacity ?? 1) * parentAlpha;
      if (opacity <= 0.001) return;
      ctx.save();
      // transform: translate(x,y) about anchor, then scale/rotate
      const x = g('x') || 0, y = g('y') || 0;
      const s = g('scale') ?? 1, sx = (g('sx') ?? 1)*s, sy = (g('sy') ?? 1)*s, rot = g('rotate') || 0;
      const [ax, ay] = sample(tr.anchor, t, n.anchor || [this.W/2, this.H/2]);
      ctx.translate(x + ax, y + ay); if (rot) ctx.rotate(rot*Math.PI/180); ctx.scale(sx, sy); ctx.translate(-ax, -ay);
      const blur = g('blur') || 0;
      const fil = (ctx.filter && ctx.filter !== 'none') ? [ctx.filter] : [];   // inherit the parent's filter (a stage's whip blur reaches its plates)
      if (blur > 0.05) fil.push(`blur(${blur}px)`);
      const bright = g('brightness'); if (bright !== undefined && bright !== 1) fil.push(`brightness(${bright})`);
      const sat = g('saturate'); if (sat !== undefined && sat !== 1) fil.push(`saturate(${sat})`);
      ctx.filter = fil.length ? fil.join(' ') : 'none';
      ctx.globalAlpha = opacity;
      if (n.blend) ctx.globalCompositeOperation = n.blend;
      const clip = sample(tr.clip, t, n.clip);
      if (clip) { ctx.beginPath(); ctx.rect(clip[0],clip[1],clip[2],clip[3]); ctx.clip(); }
      const R = Player.renderers[n.type];
      if (R) R.call(this, ctx, n, t, g, opacity);
      for (const c of (n.children||[])) this.node(ctx, c, t, opacity);
      ctx.restore();
    }
  }
  return { Film, sample, ease, renderers: {} };
})();

/* ---------- renderers ---------- */
Player.renderers.group = function(){};
Player.renderers.image = function(ctx, n, t, g) {
  const img = this.images.get(n.asset); if (!img) return;
  const b = n.box || [0,0,this.W,this.H];
  const crop = n.crop;
  if (crop) ctx.drawImage(img, crop[0],crop[1],crop[2],crop[3], b[0],b[1],b[2],b[3]);
  else ctx.drawImage(img, b[0], b[1], b[2], b[3]);
};
Player.renderers.sequence = function(ctx, n) {
  if (!n._img) return; const b = n.box || [0,0,this.W,this.H];
  ctx.drawImage(n._img, b[0], b[1], b[2], b[3]);
};
Player.renderers.rect = function(ctx, n, t, g) {
  const b = g('box') || n.box; ctx.fillStyle = g('fill') || n.fill;
  if (n.radius) { ctx.beginPath(); ctx.roundRect(b[0],b[1],b[2],b[3],n.radius); ctx.fill(); }
  else ctx.fillRect(b[0],b[1],b[2],b[3]);
};
Player.renderers.gradient = function(ctx, n, t, g) {
  const b = n.box || [0,0,this.W,this.H];
  const gr = n.radial ? ctx.createRadialGradient(...n.radial) : ctx.createLinearGradient(...(n.linear||[0,0,0,this.H]));
  for (const [o,c] of g('stops') || n.stops) gr.addColorStop(o,c);
  ctx.fillStyle = gr; ctx.fillRect(b[0],b[1],b[2],b[3]);
};
// text: words reveal by time; each word may have its own reveal time (spoken onsets)
Player.renderers.text = function(ctx, n, t, g, alpha) {
  const st = n.style || {};
  const size = g('size') || st.size || 64;
  ctx.font = `${st.weight||500} ${size}px ${st.family||'sans-serif'}`;
  ctx.textBaseline = 'alphabetic';
  const lsp = (st.tracking || 0) * size;
  if ('letterSpacing' in ctx) ctx.letterSpacing = lsp + 'px';
  const words = n.words || [{text: n.text, t: n.time ? n.time[0] : 0}];
  const align = st.align || 'left';
  // measure line
  const space = ctx.measureText(' ').width + lsp;
  const widths = words.map(w => ctx.measureText(w.text).width);
  const total = widths.reduce((a,b)=>a+b,0) + space*(words.length-1);
  let x0 = n.at[0]; if (align==='center') x0 -= total/2; else if (align==='right') x0 -= total;
  const y0 = n.at[1];
  const dur = st.reveal ?? 0.45, rise = (st.rise ?? 0.35)*size;
  let x = x0;
  words.forEach((w,i) => {
    const u = Math.max(0, Math.min(1, (t - w.t) / dur));
    if (u > 0) {
      const k = Player.ease('out')(u);
      ctx.save();
      ctx.globalAlpha = alpha * k;
      if (st.shadow) { ctx.shadowColor = st.shadow[0]; ctx.shadowBlur = st.shadow[1]; ctx.shadowOffsetY = st.shadow[2]||0; }
      ctx.fillStyle = w.color || st.color || '#fff';
      ctx.fillText(w.text, x, y0 + rise*(1-k));
      ctx.restore();
    }
    x += widths[i] + space;
  });
  n._measured = {x0, y0, total, size};
};
// readout: a number that counts between values (mono font), e.g. the scale ruler
Player.renderers.readout = function(ctx, n, t, g, alpha) {
  const st = n.style || {};
  const v = g('value');
  const fmt = n.format || {};
  let s;
  if (fmt.labels) { // pick label by value thresholds [[v,label],...]
    s = fmt.labels[0][1]; for (const [th,l] of fmt.labels) if (v >= th) s = l;
  } else if (fmt.length) { // metres -> '4.2 cm' / '37 m' / '5.3 km', two significant digits
    const u = v < 0.01 ? [1000,'mm'] : v < 1 ? [100,'cm'] : v < 1000 ? [1,'m'] : [0.001,'km'];
    const x = v*u[0]; s = (x < 10 ? x.toFixed(1) : Math.round(x).toString()) + ' ' + u[1];
  } else if (fmt.int) { s = Math.round(v).toLocaleString('en-US'); }
  else s = Number(v).toFixed(fmt.decimals ?? 0);
  ctx.font = `${st.weight||500} ${st.size||48}px ${st.family||'monospace'}`;
  ctx.fillStyle = st.color || '#fff'; ctx.textAlign = st.align || 'left';
  if (st.shadow) { ctx.shadowColor = st.shadow[0]; ctx.shadowBlur = st.shadow[1]; }
  ctx.fillText((fmt.prefix||'') + s + (fmt.suffix||''), n.at[0], n.at[1]);
};
// polyline / path stroke with draw-on
Player.renderers.path = function(ctx, n, t, g) {
  const pts = g('points') || n.points; const draw = g('draw') ?? 1;
  ctx.strokeStyle = g('stroke') || n.stroke; ctx.lineWidth = g('width') || n.width || 4;
  ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  if (n.dash) ctx.setLineDash(n.dash);
  let L = 0; const seg = [];
  for (let i=1;i<pts.length;i++){ const d=Math.hypot(pts[i][0]-pts[i-1][0], pts[i][1]-pts[i-1][1]); seg.push(d); L+=d; }
  let left = L*draw; ctx.beginPath(); ctx.moveTo(pts[0][0], pts[0][1]);
  for (let i=1;i<pts.length && left>0;i++){ const f=Math.min(1,left/seg[i-1]); ctx.lineTo(pts[i-1][0]+(pts[i][0]-pts[i-1][0])*f, pts[i-1][1]+(pts[i][1]-pts[i-1][1])*f); left-=seg[i-1]; }
  ctx.stroke();
};
// flow: sprites travelling along a polyline, deterministic in t (no state), with motion streaks
Player.renderers.flow = function(ctx, n, t, g) {
  const img = this.images.get(n.asset); if (!img) return;
  const pts = n.path; let L=0; const cum=[0];
  for (let i=1;i<pts.length;i++){ L+=Math.hypot(pts[i][0]-pts[i-1][0],pts[i][1]-pts[i-1][1]); cum.push(L); }
  const at = d => { d=((d%L)+L)%L; let i=1; while(i<cum.length-1 && cum[i]<d) i++; const f=(d-cum[i-1])/(cum[i]-cum[i-1]||1); return [pts[i-1][0]+(pts[i][0]-pts[i-1][0])*f, pts[i-1][1]+(pts[i][1]-pts[i-1][1])*f, Math.atan2(pts[i][1]-pts[i-1][1], pts[i][0]-pts[i-1][0])]; };
  const speed = g('speed') ?? n.speed; const density = g('density') ?? n.density ?? 1;
  const count = n.count; const spread = n.spread || 0; const size = n.size || 24;
  const t0 = n.time ? n.time[0] : 0; const travelled = n.integrate ? n._dist(t) : (t - t0) * speed;
  const rnd = i => { const x = Math.sin(i*127.1+311.7)*43758.5453; return x - Math.floor(x); };
  for (let i=0;i<count;i++){
    if (rnd(i+7) > density) continue;
    const d = travelled + (i/count)*L + rnd(i)*L/count;
    if (!n.loop && (d < 0 || d > L)) continue;
    const [x,y,a] = at(d);
    const off = (rnd(i+3)-0.5)*spread; const ox = -Math.sin(a)*off, oy = Math.cos(a)*off;
    const sc = size*(0.85+0.3*rnd(i+11)) * (n.depthScale ? (1 + n.depthScale*(y-this.H/2)/this.H) : 1);
    ctx.save(); ctx.translate(x+ox, y+oy);
    if (n.streak) { // motion streak along travel
      const len = Math.min(n.streak*speed/30, sc*3);
      const gr = ctx.createLinearGradient(-len*Math.cos(a),-len*Math.sin(a),0,0);
      gr.addColorStop(0,'rgba(255,170,60,0)'); gr.addColorStop(1, n.streakColor||'rgba(255,170,60,0.55)');
      ctx.strokeStyle=gr; ctx.lineWidth=sc*0.5; ctx.lineCap='round';
      ctx.beginPath(); ctx.moveTo(-len*Math.cos(a),-len*Math.sin(a)); ctx.lineTo(0,0); ctx.stroke();
    }
    ctx.rotate(n.orient ? a : 0);
    ctx.drawImage(img, -sc/2, -sc/2, sc, sc*(img.height/img.width));
    ctx.restore();
  }
};
// stage: a camera over layered plates. tracks.cam = [x, y, zoom] in stage pixels.
// Each child has `depth` p: background < 1 < foreground. Offset scales with p, zoom with zoom^p.
// Children are drawn by the stage itself (not by the generic walker).
Player.renderers.stage = function(ctx, n, t, g, alpha) {
  const cam = g('cam') || [0,0,1];
  const [cx, cy, z] = cam;
  const W = this.W, H = this.H;
  // smear [dx, dy]: camera motion blur for whips. The frame is the running average of K exposures
  // spread along the move (exposure k drawn at alpha 1/(k+1) averages exactly for opaque plates).
  const sm = g('smear') || [0, 0];
  const K = Math.hypot(sm[0], sm[1]) > 2 ? (n.smearSamples || 7) : 1;
  for (let k = 0; k < K; k++) {
    const f = K > 1 ? (k/(K-1) - 0.5) : 0;
    const ox = sm[0]*f, oy = sm[1]*f;
    for (const c of (n.layers||[])) {
      const p = c.depth ?? 1;
      const zz = Math.pow(z, p);
      ctx.save();
      ctx.translate(W/2, H/2); ctx.scale(zz, zz); ctx.translate(-W/2 - (cx+ox)*p, -H/2 - (cy+oy)*p);
      this.node(ctx, c, t, alpha/(k+1));
      ctx.restore();
    }
  }
};
// flock: token tiles travelling along a path as a living group (P18: tokens move as a flock, not a line).
// Deterministic in t. Each agent: own speed (±speedVar), smooth lateral wander (sum of sines),
// a shared travelling wave that turns the group, and size by depth. Optional streak = motion blur.
Player.renderers.flock = function(ctx, n, t, g, alpha) {
  const img = this.images.get(n.asset); if (!img) return;
  const pts = g('path') || n.path; let L=0; const cum=[0];
  // byIndex: distance is counted in path points, not screen pixels. Points sampled 1 m apart in the
  // world give agents a constant world speed, so they slow and shrink correctly with perspective.
  for (let i=1;i<pts.length;i++){ L += n.byIndex ? 1 : Math.hypot(pts[i][0]-pts[i-1][0],pts[i][1]-pts[i-1][1]); cum.push(L); }
  // a path point may carry a third value: the perspective scale at that point (agents shrink with distance)
  const at = d => { d=Math.max(0,Math.min(L,d)); let i=1; while(i<cum.length-1 && cum[i]<d) i++; const f=(d-cum[i-1])/(cum[i]-cum[i-1]||1);
    const s0 = pts[i-1][2] ?? 1, s1 = pts[i][2] ?? 1;
    return [pts[i-1][0]+(pts[i][0]-pts[i-1][0])*f, pts[i-1][1]+(pts[i][1]-pts[i-1][1])*f, Math.atan2(pts[i][1]-pts[i-1][1], pts[i][0]-pts[i-1][0]), s0+(s1-s0)*f]; };
  const rnd = i => { const x = Math.sin(i*127.1+311.7)*43758.5453; return x - Math.floor(x); };
  const t0 = n.time ? n.time[0] : 0, tt = t - t0;
  const N = n.count || 60, speed = g('speed') ?? n.speed ?? 300, sv = n.speedVar ?? 0.15;
  const width = g('spread') ?? n.spread ?? 60, size = g('size') ?? n.size ?? 24;
  const wave = n.wave || [0.25, 0.6];   // [amplitude as fraction of spread, cycles per second]
  const emit = n.emit ?? 1.2;           // seconds over which agents are released
  const loop = n.loop;
  const head = g('head') ?? 1;           // fraction of path the group may reach (for 'arrive' moves)
  for (let i=0;i<N;i++){
    const ri=rnd(i), rj=rnd(i+17), rk=rnd(i+31);
    const v = speed*(1+(ri-0.5)*2*sv);
    let d = n.even ? tt*v + (i/N)*L + (n.offset||0) : (tt - rj*emit)*v + (n.offset||0);   // even: equally spaced (a mechanical flow)
    if (loop) d = ((d % L) + L) % L; else if (d < 0) continue;
    d = Math.min(d, L*head - rk*width*0.8);
    if (d < 0) continue;
    const [x,y,a,ps] = at(d);
    const lat = ps*width*((rk-0.5) + 0.35*Math.sin(tt*(0.7+ri)*2.1 + i) + wave[0]*Math.sin((d/L)*6.283*2 - tt*6.283*wave[1]));
    const lon = ps*width*0.5*Math.sin(tt*(0.5+rj)*1.7 + i*0.7);
    const ox = -Math.sin(a)*lat + Math.cos(a)*lon, oy = Math.cos(a)*lat + Math.sin(a)*lon;
    const depth = n.depthScale ? (1 + n.depthScale*((y+oy)-this.H/2)/this.H) : 1;
    const sc = size*(0.8+0.4*rnd(i+11))*depth*ps;
    const fade = n.fadeEnds ? Math.min(1, d/(n.fadeEnds), (L-d)/(n.fadeEnds)) : 1;
    ctx.save(); ctx.globalAlpha = alpha*Math.max(0,fade); ctx.translate(x+ox, y+oy);
    if (n.streak) {
      const len = Math.min(n.streak*v/30, sc*2.5);
      const gr = ctx.createLinearGradient(-len*Math.cos(a),-len*Math.sin(a),0,0);
      gr.addColorStop(0, n.streakFade || 'rgba(255,150,50,0)'); gr.addColorStop(1, n.streakColor||'rgba(255,160,60,0.45)');
      ctx.strokeStyle=gr; ctx.lineWidth=sc*0.55; ctx.lineCap='round';
      ctx.beginPath(); ctx.moveTo(-len*Math.cos(a),-len*Math.sin(a)); ctx.lineTo(0,0); ctx.stroke();
    }
    ctx.rotate(a*(n.orient ?? 1));
    ctx.drawImage(img, -sc/2, -sc/2, sc, sc*(img.height/img.width));
    ctx.restore();
  }
};
// scrim: soft dark field behind a label group so contrast holds on any plate (≥ 4.5:1 measured in QA)
Player.renderers.scrim = function(ctx, n, t, g, alpha) {
  const b = g('box') || n.box; const r = n.feather || 60;
  ctx.save(); ctx.filter = `blur(${r}px)`; ctx.fillStyle = n.fill || 'rgba(8,8,12,0.55)';
  ctx.fillRect(b[0], b[1], b[2], b[3]); ctx.restore();
};
// motes: dust in the model room's light, a slow out-of-focus foreground layer (ambient motion + depth).
Player.renderers.motes = function(ctx, n, t, g, alpha) {
  const N = n.count || 40, W = this.W, H = this.H;
  const rnd = i => { const x = Math.sin(i*91.7+17.3)*43758.5453; return x - Math.floor(x); };
  ctx.save();
  for (let i=0;i<N;i++){
    const r = (n.size||[3,9]); const rad = r[0] + (r[1]-r[0])*rnd(i+5);
    const sp = (n.speed||12)*(0.5+rnd(i+9));
    const x = ((rnd(i)*W + t*sp*(rnd(i+2)-0.3)*2 + 40*Math.sin(t*0.13+i)) % (W+80) + W+80) % (W+80) - 40;
    const y = ((rnd(i+1)*H - t*sp*0.35 + 30*Math.sin(t*0.17+i*1.3)) % (H+80) + H+80) % (H+80) - 40;
    const a = (n.opacity||0.35)*(0.4+0.6*rnd(i+3))*(0.75+0.25*Math.sin(t*0.6+i));
    const gr = ctx.createRadialGradient(x,y,0,x,y,rad);
    gr.addColorStop(0,`rgba(255,236,205,${a})`); gr.addColorStop(1,'rgba(255,236,205,0)');
    ctx.fillStyle = gr; ctx.beginPath(); ctx.arc(x,y,rad,0,6.2832); ctx.fill();
  }
  ctx.restore();
};
if (typeof module !== 'undefined') module.exports = Player;
