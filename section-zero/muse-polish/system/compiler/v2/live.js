/* Muse LIVE player (generic, video-agnostic): plays a muse-scene/2 film straight from its HTML player + JSON +
 * assets, in the browser, no MP4. Full-window stage, play/pause, scrub bar with beat markers, jump-to-beat list,
 * keyboard (space, arrows +-5 s, [ ] previous/next beat, f fullscreen), shareable ?t= (seconds or beat id).
 * Phone layout: PORTRAIT = optional badge strip on top, picture, control bar always visible underneath.
 * LANDSCAPE = picture fills the screen (Fullscreen API on touch devices: tried on rotation, else the first tap),
 * controls overlay the bottom and auto-hide while playing (tap shows them), badge becomes a small corner chip.
 * o.badge (optional element, e.g. the launcher's version line) is mounted by the player in both layouts.
 * Sound = compiler/v2/audio.js (same maths as the render tool). Review overlay (header + captions) =
 * capture/review-overlay.js, on unless ?review=0.
 *
 * Started by a tiny launcher page that has already loaded player.js + audio.js (+ review-overlay.js):
 *   MuseLive.start({ sceneUrl, title, version, t, review, loadScript })
 */
(() => {
  'use strict';
  const css = `
  *{box-sizing:border-box} html,body{margin:0;height:100%;background:#000;overflow:hidden;color:#fff;
    font-family:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;-webkit-tap-highlight-color:transparent}
  #ml-wrap{position:fixed;inset:0}
  #stage{position:absolute;left:0;top:0;transform-origin:0 0;overflow:hidden;isolation:isolate}
  /* generic scene-node rules, identical to player.html: every node is absolutely placed in the frame */
  .n{position:absolute;left:0;top:0;transform-origin:0 0;pointer-events:none}
  .n>img{width:100%;height:100%;display:block;object-fit:fill;user-select:none}
  #ml-load{position:fixed;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px;
    background:#000;z-index:2147483647;font-size:16px;text-align:center;padding:20px}
  #ml-load .bar{width:min(420px,80vw);height:8px;border-radius:4px;background:#333;overflow:hidden}
  #ml-load .bar>i{display:block;height:100%;width:0;background:#e9b35f;transition:width .2s}
  #ml-load small{color:#aaa;max-width:min(520px,90vw)}
  #ml-ui{position:fixed;left:0;right:0;bottom:0;z-index:2147483647;padding:10px 14px calc(10px + env(safe-area-inset-bottom));
    background:linear-gradient(transparent,rgba(0,0,0,.85) 40%);transition:opacity .25s}
  #ml-ui.hide{opacity:0;pointer-events:none}
  #ml-row{display:flex;align-items:center;gap:10px;flex-wrap:wrap}
  #ml-ui button,#ml-ui select{font:600 15px system-ui;color:#fff;background:rgba(255,255,255,.14);border:1px solid rgba(255,255,255,.25);
    border-radius:8px;padding:8px 12px;min-height:40px}
  #ml-ui select{max-width:min(320px,60vw)}
  #ml-play{min-width:84px}
  #ml-time{font-variant-numeric:tabular-nums;font-size:14px;color:#ddd;white-space:nowrap}
  #ml-beat{font-size:14px;color:#e9b35f;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;flex:1;min-width:120px}
  #ml-scrub{position:relative;height:34px;margin-bottom:6px;touch-action:none;cursor:pointer}
  #ml-scrub .track{position:absolute;left:0;right:0;top:15px;height:5px;border-radius:3px;background:rgba(255,255,255,.25)}
  #ml-scrub .fill{position:absolute;left:0;top:15px;height:5px;border-radius:3px;background:#e9b35f}
  #ml-scrub .knob{position:absolute;top:9px;width:17px;height:17px;margin-left:-8px;border-radius:50%;background:#fff}
  #ml-scrub .tick{position:absolute;top:11px;width:1px;height:13px;background:rgba(255,255,255,.55)}
  #ml-scrub .tick.u{height:19px;top:8px;width:2px;background:#e9b35f}
  /* paused/playing feedback: a small icon that flashes in the middle and fades out (never left over the picture) */
  #ml-big{position:fixed;left:50%;top:50%;width:56px;height:56px;margin:-28px 0 0 -28px;border-radius:50%;z-index:2147483646;
    background:rgba(0,0,0,.45);color:#fff;font-size:22px;line-height:56px;text-align:center;pointer-events:none;opacity:0}
  #ml-big.flash{animation:ml-flash .7s ease-out forwards}
  @keyframes ml-flash{0%{opacity:.85;transform:scale(.9)}100%{opacity:0;transform:scale(1.3)}}
  /* portrait: controls are a solid strip under the picture, never hidden */
  body.ml-port #ml-ui{background:#000;padding-top:6px}
  body.ml-port #ml-ui.hide{opacity:1;pointer-events:auto}
  /* landscape: compact overlay at the bottom over a soft gradient; the middle of the picture stays clear */
  body.ml-land #ml-ui{padding:0 12px calc(6px + env(safe-area-inset-bottom));background:linear-gradient(rgba(0,0,0,0),rgba(0,0,0,.72) 55%)}
  body.ml-land #ml-row{flex-wrap:nowrap;gap:8px}
  body.ml-land #ml-ui button,body.ml-land #ml-ui select{font-size:13px;min-height:32px;padding:4px 10px}
  body.ml-land #ml-play{min-width:72px}
  body.ml-land #ml-beat{min-width:0}
  body.ml-land #ml-scrub{margin-bottom:0}
  /* badge (version line) */
  #ml-badge{position:fixed;left:0;top:0;z-index:2147483647;pointer-events:none;transition:opacity .25s}
  body.ml-port #ml-badge{right:0}
  body.ml-port #ml-badge>*{position:static;display:block;margin:0;border-radius:0;text-align:center;
    padding:calc(6px + env(safe-area-inset-top)) 10px 6px;font:600 15px/1.3 system-ui,sans-serif}
  body.ml-land #ml-badge>*{position:static;display:inline-block;margin:0;border-radius:6px;text-align:left;
    padding:3px 8px;font:600 12px/1.3 system-ui,sans-serif;box-shadow:0 1px 4px rgba(0,0,0,.5)}
  body.ml-land.ml-uihide #ml-badge{opacity:0}
  #ml-hint{position:fixed;left:50%;top:24%;transform:translateX(-50%);z-index:2147483647;pointer-events:none;
    background:rgba(0,0,0,.7);border:1px solid rgba(255,255,255,.3);padding:8px 14px;border-radius:20px;font:600 14px system-ui;display:none}
  #ml-msg{position:fixed;top:12px;left:50%;transform:translateX(-50%);z-index:2147483647;background:rgba(160,60,20,.9);
    padding:6px 12px;border-radius:6px;font-size:13px;display:none}`;
  const fmt = t => { t = Math.max(0, t); const m = Math.floor(t / 60), s = t - m * 60; return m + ':' + s.toFixed(1).padStart(4, '0'); };
  const esc = s => String(s).replace(/[&<>"]/g, m => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[m]));

  // captions for the review overlay: the beat narration shared out over that beat's voice clips by word length,
  // grouped by subtitle convention (<=2 lines of <=42 chars, break at sentence ends / pauses). Same rule as
  // capture/review.py's fallback when no word timings exist; uses spec.words[beat] = [{word,t,end}] when present.
  function captions(spec) {
    const beats = (spec.beats || []).filter(b => 'start' in b && 'end' in b), wt = spec.words || {};
    const voice = (spec.audio || []).filter(c => String(c.id || '').startsWith('voice'));
    const words = [];
    for (const bt of beats) {
      if (wt[bt.id]) { for (const w of wt[bt.id]) words.push([w.word, w.t, w.end]); continue; }
      const text = (((bt.written || {}).narration) || '').split(/\s+/).filter(Boolean);
      let spans = voice.filter(c => bt.start <= (c.time[0] + c.time[1]) / 2 && (c.time[0] + c.time[1]) / 2 < bt.end).map(c => c.time);
      if (!spans.length) spans = [[bt.start, bt.end]];
      const total = spans.reduce((s, [a, b]) => s + b - a, 0), chars = text.reduce((s, w) => s + w.length + 1, 0) || 1;
      const at = u => { for (const [s, e] of spans) { if (u <= e - s) return s + u; u -= e - s; } return spans[spans.length - 1][1]; };
      let acc = 0;
      for (const w of text) { const u0 = acc / chars * total, u1 = (acc + w.length + 1) / chars * total; acc += w.length + 1; words.push([w, at(u0), at(u1)]); }
    }
    words.sort((p, q) => p[1] - q[1]);
    const cues = []; let cur = [];
    const flush = () => {
      if (!cur.length) return; const lines = []; let line = '';
      for (const [w] of cur) { if (line.length + w.length + 1 > 42 && line) { lines.push(line); line = w; } else line = (line + ' ' + w).trim(); }
      lines.push(line); cues.push({ start: cur[0][1], end: cur[cur.length - 1][2] + 0.25, lines: lines.slice(0, 2) }); cur = [];
    };
    for (const wd of words) {
      if (cur.length && (wd[1] - cur[cur.length - 1][2] > 0.6 || [...cur, wd].map(x => x[0]).join(' ').length > 80)) flush();
      cur.push(wd); if (/[.?!]$/.test(wd[0])) flush();
    }
    flush();
    for (let i = 0; i + 1 < cues.length; i++) cues[i].end = Math.min(Math.max(cues[i].end, cues[i].start + 1), cues[i + 1].start);
    return cues;
  }

  async function start(o) {
    const st = document.createElement('style'); st.textContent = css; document.head.append(st);
    document.body.innerHTML = `<div id="ml-wrap"><div id="stage"></div></div>
      <div id="ml-load"><div id="ml-load-t">Loading the scene…</div><div class="bar"><i></i></div><small id="ml-load-s"></small></div>
      <div id="ml-big" aria-hidden="true"></div><div id="ml-msg"></div><div id="ml-badge"></div><div id="ml-hint">Tap for full screen</div>
      <div id="ml-ui" class="hide"><div id="ml-scrub"><div class="track"></div><div class="fill"></div></div>
        <div id="ml-row"><button id="ml-play">&#9654; Play</button><button id="ml-prev" title="previous beat">&#9198;</button>
        <button id="ml-next" title="next beat">&#9197;</button><span id="ml-time">0:00.0</span><span id="ml-beat"></span>
        <select id="ml-beats"></select><button id="ml-fs" title="full screen">&#x26F6;</button></div></div>`;
    const $ = id => document.getElementById(id);
    const stage = $('stage'), bar = $('ml-load').querySelector('i'), loadT = $('ml-load-t'), loadS = $('ml-load-s');
    loadS.textContent = o.version || '';
    const msg = s => { const m = $('ml-msg'); m.textContent = s; m.style.display = s ? 'block' : 'none'; };
    // load progress: count finished resource fetches against the asset count (no player change needed)
    // o.spec (optional): the scene already fetched and with absolute asset URLs (the launcher pins each asset
    // to an immutable commit URL); otherwise the scene is fetched from o.sceneUrl.
    let spec0 = o.spec;
    if (!spec0) { const specR = await fetch(o.sceneUrl); if (!specR.ok) throw Error('scene ' + specR.status); spec0 = await specR.json(); }
    // a scene split into root + fragment files is joined first (generic, MuseScene.resolveIncludes). With a
    // prepared o.spec, fragment-added asset paths are still relative to the root scene: make them absolute.
    spec0 = await MuseScene.resolveIncludes(spec0, o.sceneUrl || location.href);
    if (o.spec) for (const a of Object.values(spec0.assets || {})) if (a && a.src) a.src = new URL(a.src, new URL(o.sceneUrl || location.href, location.href)).href;
    const t0load = performance.now();
    // Preload every image in parallel (the player builds node by node, so without this the first open would
    // fetch ~1,300 files one after another). Decoded images stay in the browser's memory cache, so the
    // player's own loads are instant. A file that fails is replaced by a transparent pixel and listed, so a
    // missing asset shows as a gap with a warning instead of stopping the whole film.
    const imgExt = /\.(webp|png|jpe?g|gif|svg|avif)(\?|$)/i, keep = [], missing = [];
    const sceneBase = new URL(o.sceneUrl || location.href, location.href);
    const ents = Object.entries(spec0.assets || {}).filter(([, a]) => imgExt.test(a.src));
    const nAssets = ents.length; let seen = 0, failed = 0;
    const tick = () => { seen++; bar.style.width = (100 * seen / Math.max(1, nAssets)) + '%'; loadT.textContent = `Loading pictures ${seen} / ${nAssets}`; };
    let next = 0;
    await Promise.all(Array.from({ length: 16 }, async () => {
      while (next < ents.length) {
        const [id, a] = ents[next++]; const im = new Image(); im.decoding = 'async';
        im.src = new URL(a.src, sceneBase).href;
        try { await im.decode(); keep.push(im); }
        catch (e) { failed++; missing.push(id); a.src = 'data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNkYAAAAAYAAjCB0C8AAAAASUVORK5CYII='; }
        tick();
      }
    }));
    window.museLiveKeep = keep;
    if (missing.length) console.warn('muse live: missing assets', missing);
    // the player resolves asset paths against the scene URL: give it the original URL, or a blob of the
    // prepared scene (its asset URLs are absolute then, so the base does not matter)
    const loadUrl = o.spec ? URL.createObjectURL(new Blob([JSON.stringify(spec0)], { type: 'application/json' })) : o.sceneUrl;
    const film = await MuseScene.load(loadUrl, stage);
    const spec = film.spec, dur = spec.duration, fps = film.fps;
    const audio = MuseAudio.create(spec, o.sceneUrl || location.href);
    loadT.textContent = 'Loading sound…';
    await audio.load((d, n) => { loadT.textContent = `Loading sound ${d} / ${n}`; });
    window.museLive = { loadSeconds: (performance.now() - t0load) / 1000, assets: nAssets, failedFetches: failed, missing };
    const beats = (spec.beats || []).filter(b => 'start' in b && 'end' in b && b.start < dur);
    const review = o.review && window.museReview;
    let capEl = null;
    // overlay box = exactly the letterboxed video frame, so header/captions scale with the picture, not the screen
    const ovBox = document.createElement('div'); ovBox.style.cssText = 'position:fixed;pointer-events:none;z-index:5'; document.body.append(ovBox);
    if (review) { const r = museReview.init({ header: { title: o.title || '', version: o.version || '', section: 'live' }, fps, beats, captions: captions(spec) }, ovBox);
      capEl = r && r.lastElementChild; }
    // layout: portrait = badge strip, picture, control bar underneath; landscape = picture fills the screen
    const [W, H] = spec.size;
    const ui = $('ml-ui'), big = $('ml-big'), scrub = $('ml-scrub'), fill = scrub.querySelector('.fill');
    const badge = $('ml-badge'), hint = $('ml-hint');
    if (o.badge) badge.append(o.badge);
    const land = () => innerWidth > innerHeight;
    const fit = () => {
      const L = land(); document.body.classList.toggle('ml-land', L); document.body.classList.toggle('ml-port', !L);
      let top = 0, bottom = innerHeight;
      if (!L) { top = badge.offsetHeight; bottom = innerHeight - ui.offsetHeight; }
      const ah = Math.max(40, bottom - top), s = Math.min(innerWidth / W, ah / H), x = (innerWidth - W * s) / 2, y = top + (ah - H * s) / 2;
      stage.style.transform = `translate(${x}px,${y}px) scale(${s})`;
      Object.assign(ovBox.style, { left: x + 'px', top: y + 'px', width: W * s + 'px', height: H * s + 'px' });
      // landscape chip: top-left corner of the picture, just under the review header strip
      if (L) Object.assign(badge.style, { left: Math.max(x, 0) + 8 + 'px', top: Math.max(y, 0) + H * s * (review ? 0.035 : 0) + 6 + 'px' });
      else Object.assign(badge.style, { left: '0px', top: '0px' });
      try { capLift(); } catch (e) {}
    };
    fit(); addEventListener('resize', fit);
    if (window.ResizeObserver) { const ro = new ResizeObserver(() => fit()); ro.observe(ui); ro.observe(badge); }
    // UI
    const knob = document.createElement('div'); knob.className = 'knob'; scrub.append(knob);
    let lastUnit = null;
    for (const b of beats) {
      const k = document.createElement('div'); k.className = 'tick' + (b.unit !== lastUnit ? ' u' : ''); lastUnit = b.unit;
      k.style.left = (100 * b.start / dur) + '%'; k.title = b.id; scrub.append(k);
    }
    const sel = $('ml-beats');
    sel.innerHTML = '<option value="">Jump to beat…</option>' + beats.map(b => `<option value="${esc(b.id)}">${esc(b.id)} ${esc(fmt(b.start))} ${esc(b.title || '')}</option>`).join('');
    const beatAt = t => beats.find(b => t >= b.start && t < b.end) || (t >= dur - 1e-6 ? beats[beats.length - 1] : null);
    let t = 0, playing = false, busy = false, want = null, hideTimer = 0;
    const capLift = () => { if (!capEl) return; const r = ovBox.getBoundingClientRect(), over = r.bottom - (innerHeight - (ui.classList.contains('hide') ? 0 : ui.offsetHeight));
      capEl.style.bottom = over > 0 ? `calc(3cqh + ${over}px)` : '3cqh'; };
    const hideUi = () => { if (!land()) return; ui.classList.add('hide'); document.body.classList.add('ml-uihide'); capLift(); };
    const show = () => { ui.classList.remove('hide'); document.body.classList.remove('ml-uihide'); capLift(); clearTimeout(hideTimer); if (playing && land()) hideTimer = setTimeout(hideUi, 2800); };
    const paint = () => {
      const p = 100 * t / dur; fill.style.width = p + '%'; knob.style.left = p + '%';
      $('ml-time').textContent = fmt(t) + ' / ' + fmt(dur); const b = beatAt(t);
      $('ml-beat').textContent = b ? b.id + '  ' + (b.title || '') : '';
      $('ml-play').innerHTML = playing ? '&#10074;&#10074; Pause' : '&#9654; Play';
    };
    const draw = async (tt) => {                     // never overlap two renders; keep only the latest request
      want = tt; if (busy) return; busy = true;
      while (want !== null) { const x = want; want = null; await film.renderTime(x); if (review) museReview.update(x); }
      busy = false;
    };
    const setUrl = () => {
      const q = new URLSearchParams(location.search); const b = beatAt(t);
      q.set('t', b && Math.abs(b.start - t) < 0.05 ? b.id : t.toFixed(2)); history.replaceState(null, '', '?' + q.toString());
    };
    const loop = async () => {
      if (!playing) return;
      t = audio.time(); paint();
      if (t >= dur - 1 / fps) { pause(); return; }
      await draw(t); requestAnimationFrame(loop);
    };
    const play = async () => { if (t >= dur - 0.05) t = 0; await audio.start(t); playing = true; show(); paint(); loop(); };
    const pause = () => { if (!playing) return; audio.stop(); t = audio.time(); playing = false; paint(); show(); setUrl(); draw(t); };
    const seek = async (tt, keepPlaying = playing) => {
      t = Math.max(0, Math.min(dur, tt));
      if (playing) { audio.stop(); playing = false; }
      paint(); await draw(t); setUrl();
      if (keepPlaying) play();
    };
    const flash = () => { big.innerHTML = playing ? '&#9654;' : '&#10074;&#10074;'; big.classList.remove('flash'); void big.offsetWidth; big.classList.add('flash'); };
    const toggle = async () => { if (playing) pause(); else await play(); flash(); };
    const parseT = v => { if (v == null || v === '') return 0; const b = beats.find(x => x.id.toUpperCase() === String(v).toUpperCase()); return b ? b.start : (parseFloat(v) || 0); };
    $('ml-play').onclick = toggle;
    $('ml-prev').onclick = () => { const i = beats.indexOf(beatAt(t)); const b = beats[Math.max(0, (t - (beats[i] || {}).start > 1 ? i : i - 1))]; if (b) seek(b.start); };
    $('ml-next').onclick = () => { const i = beats.indexOf(beatAt(t)); const b = beats[i + 1]; if (b) seek(b.start); };
    sel.onchange = () => { if (sel.value) seek(parseT(sel.value)); sel.value = ''; };
    // full screen: touch devices go full screen in landscape and leave it in portrait. Browsers only allow entering
    // full screen from a tap, so a rotation tries once and, if refused, the next tap in landscape enters it.
    const touch = matchMedia('(pointer: coarse)').matches;
    const isFs = () => !!(document.fullscreenElement || document.webkitFullscreenElement);
    const enterFs = () => { const d = document.documentElement, f = d.requestFullscreen || d.webkitRequestFullscreen;
      if (!f || isFs()) return Promise.resolve();
      try { const p = f.call(d, { navigationUI: 'hide' }); return p && p.then ? p.then(() => {}, () => {}) : Promise.resolve(); } catch (e) { return Promise.resolve(); } };
    const exitFs = () => { if (!isFs()) return; try { const p = (document.exitFullscreen || document.webkitExitFullscreen).call(document); if (p && p.catch) p.catch(() => {}); } catch (e) {} };
    let hintTimer = 0;
    const showHint = () => { hint.style.display = 'block'; clearTimeout(hintTimer); hintTimer = setTimeout(() => { hint.style.display = 'none'; }, 4000); };
    const hideHint = () => { hint.style.display = 'none'; };
    const wantFs = () => touch && land() && !isFs();
    let lastLand = land();
    const onLayout = () => {
      const L = land(); if (L === lastLand) return; lastLand = L;
      if (!touch) return;
      if (L) { enterFs().then(() => { if (wantFs()) showHint(); }); show(); }
      else { hideHint(); exitFs(); show(); }
    };
    addEventListener('resize', onLayout);
    if (screen.orientation && screen.orientation.addEventListener) screen.orientation.addEventListener('change', () => setTimeout(onLayout, 50));
    document.addEventListener('fullscreenchange', () => { hideHint(); fit(); });
    $('ml-fs').onclick = () => { isFs() ? exitFs() : enterFs(); };
    ui.addEventListener('click', () => { if (wantFs()) { enterFs(); hideHint(); } }, true);   // any control tap also enters full screen
    const fromX = x => { const r = scrub.getBoundingClientRect(); return dur * Math.min(1, Math.max(0, (x - r.left) / r.width)); };
    let dragging = false, wasPlaying = false;
    scrub.addEventListener('pointerdown', e => { dragging = true; wasPlaying = playing; if (playing) { audio.stop(); playing = false; } scrub.setPointerCapture(e.pointerId); t = fromX(e.clientX); paint(); draw(t); });
    scrub.addEventListener('pointermove', e => { if (!dragging) return; t = fromX(e.clientX); paint(); draw(t); show(); });
    scrub.addEventListener('pointerup', e => { if (!dragging) return; dragging = false; seek(fromX(e.clientX), wasPlaying); });
    // tap the picture: on a phone in landscape the first tap enters full screen and a tap while the controls are
    // hidden shows them; otherwise a tap = play / pause
    $('ml-wrap').addEventListener('click', () => {
      if (wantFs()) { enterFs(); hideHint(); show(); return; }
      if (touch && land() && ui.classList.contains('hide')) { show(); return; }
      toggle(); show();
    });
    addEventListener('pointermove', e => { if (e.pointerType === 'mouse') show(); });
    addEventListener('keydown', e => {
      if (e.target.tagName === 'SELECT') return;
      if (e.key === ' ' || e.key === 'k') { e.preventDefault(); toggle(); }
      else if (e.key === 'ArrowRight') seek(t + 5); else if (e.key === 'ArrowLeft') seek(t - 5);
      else if (e.key === ']') $('ml-next').onclick(); else if (e.key === '[') $('ml-prev').onclick();
      else if (e.key === 'f') $('ml-fs').onclick();
      show();
    });
    window.museLive.seek = seek; window.museLive.play = play; window.museLive.pause = pause; window.museLive.time = () => t;
    t = parseT(o.t); await draw(t); paint();
    $('ml-load').remove(); ui.classList.remove('hide'); show(); fit();
    if (wantFs()) showHint();
    if (failed) msg(`${failed} picture(s) not on GitHub yet: shown as gaps (${missing.slice(0, 3).join(', ')}${missing.length > 3 ? ', …' : ''})`);
    window.museLive.ready = true;
  }
  window.MuseLive = { start, captions };
})();
