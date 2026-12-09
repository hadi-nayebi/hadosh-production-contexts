/*
 * Muse scene compiler — video-agnostic.
 * Renders any scene JSON (format "muse-scene/1") onto a canvas, one frame at a time.
 * Nothing in this file knows about Section Zero: every placement, timing, curve,
 * colour, label, stem and shadow comes from the scene JSON, and every image from
 * the assets it points to. "If it is not in the JSON, it doesn't exist."
 *
 * Value forms accepted for any numeric property:
 *   12.5                                  constant
 *   {"track": [[t, v, "interp"], ...]}    keyframes on the film clock (seconds);
 *                                         interp = hold | linear | ease | smootherstep | bezier:x1,y1,x2,y2
 *                                         (interp describes the segment that STARTS at that key)
 *   {"bind": "layerId.anchor", "axis": "x"|"y", "offset": n}
 *                                         follow another layer's anchor point
 *   {"add": [value, value, ...]}          sum of values (e.g. bind + track)
 * Anchors of image layers: top-left, top-center, top-right, center, bottom-left,
 * bottom-center, bottom-right. Arrow/line layers expose start and end.
 */
(function () {
  'use strict';

  function bezier(x1, y1, x2, y2, x) {
    // solve cubic-bezier(x1,y1,x2,y2) for y at x (CSS semantics)
    let lo = 0, hi = 1, t = x;
    for (let i = 0; i < 40; i++) {
      t = (lo + hi) / 2;
      const bx = 3 * (1 - t) * (1 - t) * t * x1 + 3 * (1 - t) * t * t * x2 + t * t * t;
      if (bx < x) lo = t; else hi = t;
    }
    return 3 * (1 - t) * (1 - t) * t * y1 + 3 * (1 - t) * t * t * y2 + t * t * t;
  }

  function ease(kind, u) {
    if (!kind || kind === 'linear') return u;
    if (kind === 'hold') return 0;
    if (kind === 'ease') return u * u * (3 - 2 * u);
    if (kind === 'smootherstep') return u * u * u * (u * (6 * u - 15) + 10);
    if (kind.startsWith('bezier:')) {
      const p = kind.slice(7).split(',').map(Number);
      return bezier(p[0], p[1], p[2], p[3], u);
    }
    throw new Error('unknown interpolation ' + kind);
  }

  function sampleTrack(keys, t) {
    if (t <= keys[0][0]) return keys[0][1];
    for (let i = 0; i < keys.length - 1; i++) {
      const a = keys[i], b = keys[i + 1];
      if (t < b[0]) {
        const u = (t - a[0]) / (b[0] - a[0]);
        return a[1] + (b[1] - a[1]) * ease(a[2], u);
      }
    }
    return keys[keys.length - 1][1];
  }

  class Compiler {
    constructor(canvas) {
      this.canvas = canvas;
      this.ctx = canvas.getContext('2d');
      this.images = {};
    }

    async load(url) {
      const res = await fetch(url);
      if (!res.ok) throw new Error('scene not found: ' + url);
      this.scene = await res.json();
      this.base = new URL('.', new URL(url, location.href));
      const [w, h] = this.scene.size;
      this.canvas.width = w; this.canvas.height = h;
      const assets = this.scene.assets || {};
      await Promise.all(Object.entries(assets).map(([id, a]) => new Promise((ok, bad) => {
        const im = new Image();
        im.onload = () => ok(this.images[id] = im);
        im.onerror = () => bad(new Error('asset failed: ' + a.src));
        im.src = new URL(a.src, this.base).href;
      })));
      return { fps: this.scene.fps, frames: this.scene.frames };
    }

    value(v, t, geo) {
      if (v === undefined || v === null) return undefined;
      if (typeof v === 'number') return v;
      if (Array.isArray(v)) return v.map(x => this.value(x, t, geo));
      if (v.track) return sampleTrack(v.track, t);
      if (v.add) return v.add.reduce((s, x) => s + this.value(x, t, geo), 0);
      if (v.bind) {
        const [id, anchor] = v.bind.split('.');
        const g = geo[id];
        if (!g) { if (this.resolving) return NaN; throw new Error('bind to unknown layer ' + id); }
        const p = g.anchors[anchor];
        if (!p) throw new Error('layer ' + id + ' has no anchor ' + anchor);
        return p[v.axis === 'y' ? 1 : 0] + (v.offset || 0);
      }
      return v;
    }

    color(c, alpha) {
      if (typeof c === 'string') return c;
      const a = (c.length > 3 ? c[3] : 1) * (alpha === undefined ? 1 : alpha);
      return `rgba(${c[0]},${c[1]},${c[2]},${a})`;
    }

    renderFrame(frame) {
      const s = this.scene, ctx = this.ctx, t = frame / s.fps;
      ctx.setTransform(1, 0, 0, 1, 0, 0);
      ctx.clearRect(0, 0, this.canvas.width, this.canvas.height);
      const cam = s.camera || {};
      const zoom = this.value(cam.zoom, t) || 1;
      const cx = this.value(cam.x, t) || 0, cy = this.value(cam.y, t) || 0;
      ctx.setTransform(zoom, 0, 0, zoom, -cx * zoom, -cy * zoom);
      // geometry passes first (no drawing) so a layer may bind to any other layer,
      // including one drawn above it; then one drawing pass in JSON order.
      const geo = {};
      for (let pass = 0; pass < 3; pass++) {
        const drawing = pass === 2;
        this.resolving = !drawing;
        for (const L of s.layers) {
          const from = L.visible ? L.visible[0] : -Infinity, to = L.visible ? L.visible[1] : Infinity;
          const op = this.value(L.opacity, t, geo);
          const opacity = op === undefined ? 1 : op;
          const draw = drawing && frame >= from && frame <= to && opacity > 0.001;
          const fn = this['draw_' + L.type];
          if (!fn) throw new Error('unknown layer type ' + L.type);
          ctx.save();
          ctx.globalAlpha = Math.max(0, Math.min(1, opacity));
          geo[L.id] = fn.call(this, L, t, geo, draw);
          ctx.restore();
        }
      }
      this.resolving = false;
      return true;
    }

    draw_image(L, t, geo, draw) {
      const im = this.images[L.asset];
      const sc = this.value(L.scale, t, geo) ?? 1;
      const w = im.width * sc, h = im.height * sc;
      let x = this.value(L.x, t, geo), y = this.value(L.y, t, geo);
      const an = L.anchor || 'top-left';
      if (an.endsWith('center')) x -= w / 2;
      if (an.endsWith('right')) x -= w;
      if (an.startsWith('bottom')) y -= h;
      if (an === 'center') y -= h / 2;
      const ctx = this.ctx;
      if (draw) {
        if (L.shadow) {
          const sh = L.shadow;
          ctx.shadowColor = this.color(sh.color || [0, 0, 0], this.value(sh.opacity, t, geo) ?? 0.4);
          ctx.shadowBlur = this.value(sh.blur, t, geo) ?? 0;
          ctx.shadowOffsetX = this.value(sh.dx, t, geo) ?? 0;
          ctx.shadowOffsetY = this.value(sh.dy, t, geo) ?? 0;
        }
        ctx.imageSmoothingQuality = 'high';
        ctx.drawImage(im, x, y, w, h);
      }
      const inset = L.inset || [0, 0, 0, 0]; // visible face inside the sprite margin: top,right,bottom,left (unscaled px)
      const fx0 = x + inset[3] * sc, fy0 = y + inset[0] * sc, fx1 = x + w - inset[1] * sc, fy1 = y + h - inset[2] * sc;
      const mx = (fx0 + fx1) / 2, my = (fy0 + fy1) / 2;
      return { anchors: {
        'top-left': [fx0, fy0], 'top-center': [mx, fy0], 'top-right': [fx1, fy0],
        'center': [mx, my], 'bottom-left': [fx0, fy1], 'bottom-center': [mx, fy1], 'bottom-right': [fx1, fy1] } };
    }

    draw_line(L, t, geo, draw) {
      const a = [this.value(L.from[0], t, geo), this.value(L.from[1], t, geo)];
      const b = [this.value(L.to[0], t, geo), this.value(L.to[1], t, geo)];
      const reveal = this.value(L.reveal, t, geo) ?? 1;          // grows from `to` toward `from`
      const s = [b[0] + (a[0] - b[0]) * reveal, b[1] + (a[1] - b[1]) * reveal];
      const ctx = this.ctx;
      if (draw && reveal > 0) {
        ctx.lineCap = L.cap || 'butt';
        const strokes = [];
        if (L.outline) strokes.push([L.outline.color, this.value(L.width, t, geo) + 2 * L.outline.width]);
        strokes.push([L.color, this.value(L.width, t, geo)]);
        if (L.highlight) strokes.push([L.highlight.color, L.highlight.width]);
        for (const [c, w] of strokes) {
          ctx.strokeStyle = this.color(c); ctx.lineWidth = w;
          ctx.beginPath(); ctx.moveTo(s[0], s[1]); ctx.lineTo(b[0], b[1]); ctx.stroke();
        }
        if (L.endCap && reveal >= (L.endCap.minReveal ?? 0.999)) {  // optional bar at the `from` end
          const ec = L.endCap, w = this.value(ec.width, t, geo), hgt = ec.height;
          ctx.fillStyle = this.color(ec.color);
          ctx.fillRect(s[0] - w / 2, s[1], w, hgt);
          if (ec.outline) { ctx.strokeStyle = this.color(ec.outline.color); ctx.lineWidth = ec.outline.width; ctx.strokeRect(s[0] - w / 2, s[1], w, hgt); }
        }
      }
      return { anchors: { start: s, end: b } };
    }

    draw_arrow(L, t, geo, draw) {
      const ox = this.value(L.origin[0], t, geo), oy = this.value(L.origin[1], t, geo);
      const dir = L.direction < 0 ? -1 : 1;
      const len = this.value(L.length, t, geo) ?? 0;
      const gap = this.value(L.gap, t, geo) ?? 0;
      const k = this.value(L.size, t, geo) ?? 1;          // uniform thickness/head scale
      const sh = L.shaft * k, hd = { length: L.head.length * k, halfHeight: L.head.halfHeight * k };
      const tip = ox + dir * len;
      const ctx = this.ctx;
      if (draw && len > gap + 1) {
        const hl = Math.min(hd.length, len - gap);
        const base = tip - dir * hl;
        ctx.beginPath();
        ctx.moveTo(ox + dir * gap, oy - sh);
        ctx.lineTo(base, oy - sh); ctx.lineTo(base, oy - hd.halfHeight);
        ctx.lineTo(tip, oy); ctx.lineTo(base, oy + hd.halfHeight);
        ctx.lineTo(base, oy + sh); ctx.lineTo(ox + dir * gap, oy + sh); ctx.closePath();
        const fo = this.value(L.fillOpacity, t, geo) ?? 1;
        if (fo > 0) { ctx.save(); ctx.globalAlpha *= fo; ctx.fillStyle = this.color(L.fill); ctx.fill(); ctx.restore(); }
        if (L.innerLine && fo < 1) { ctx.save(); ctx.globalAlpha *= (1 - fo); ctx.strokeStyle = this.color(L.innerLine.color); ctx.lineWidth = L.innerLine.width; ctx.beginPath(); ctx.moveTo(ox + dir * gap, oy); ctx.lineTo(tip - dir * 2, oy); ctx.stroke(); ctx.restore(); }
        if (L.outline) { ctx.strokeStyle = this.color(L.outline.color); ctx.lineWidth = L.outline.width; ctx.lineJoin = 'miter'; ctx.stroke(); }
      }
      return { anchors: { start: [ox, oy], end: [tip, oy] } };
    }
  }

  window.MuseCompiler = Compiler;
})();
