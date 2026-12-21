/* Adapter for the Section Zero launcher (hadi-nayebi.github.io/section-zero/?branch=quadrillions/claude-scale&scene=quadrillion.json).
   The launcher calls MuseLive.start({spec, sceneUrl, title, version, t, badge}). The scene file here names this branch's
   video JSON and, when there is one, the render the compiler made from it.

   Two ways to watch (Dec 18, Hadi's phone stopped at "Loading pictures 98%"):
   - default: the film as the compiler rendered it (scene "watch"), in a plain video element. The live compiler builds
     every scene of this film in the browser (a 3D city, about 26,000 simulated motes, the sound mixed from its stems);
     measured on a desktop CPU that is 20 to 50 ms of script per frame before any drawing, so a phone cannot play it
     at full speed, and on a phone the page froze while it prepared. The render is the same compiler on the same JSON.
   - ?live=1: the live compiler, exactly as before, which plays from the JSON and assets at the same commit.
   It knows no film: every film-specific value comes from the scene file. */
'use strict';
(function () {   // this film has no unit PDFs; the launcher's PDFs menu belongs to Section Zero, so it is kept out of view
  const s = document.createElement('style'); s.textContent = '#up-btn,#up-panel{display:none!important}'; document.head.append(s);
})();
window.MuseLive = {
  async start(o) {
    const q = new URLSearchParams(location.search);
    if (o.spec.watch && q.get('live') !== '1') return this.watch(o);
    return this.live(o);
  },
  watch(o) {
    const w = o.spec.watch, at = u => new URL(u, o.sceneUrl).href;
    const m = /raw\.githubusercontent\.com\/([^/]+\/[^/]+)\/([^/]+)\//.exec(o.sceneUrl) || [];
    document.title = o.spec.title;
    const live = new URL(location.href); live.searchParams.set('live', '1');
    const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;');
    document.body.innerHTML = '';
    const st = document.createElement('style');
    st.textContent = 'html,body{margin:0;background:#0d0c0f;color:#e9e1d3;font:15px/1.45 system-ui,sans-serif}' +
      '#wv{display:flex;flex-direction:column;align-items:center;min-height:100vh;box-sizing:border-box;padding:12px 0 24px}' +
      '#wv h1{font:600 19px system-ui;margin:4px 14px 10px;text-align:center}' +
      '#wb{width:100%;max-width:calc((100vh - 150px)*16/9);background:#000}' +
      '#wb:fullscreen{max-width:none;display:flex;flex-direction:column;justify-content:center}' +
      '#wb video{width:100%;aspect-ratio:16/9;background:#000;display:block;max-height:calc(100vh - 64px)}' +
      '#wc{display:flex;align-items:center;gap:6px;padding:6px 8px 8px;background:#16141a;user-select:none;-webkit-user-select:none}' +
      '#wc button{flex:none;min-width:44px;height:44px;border:0;border-radius:8px;background:#26222b;color:#e9e1d3;font:600 15px system-ui;padding:0 8px;touch-action:manipulation}' +
      '#wc button:active{background:#3a3440}#wc .tm{flex:none;font:13px ui-monospace,monospace;color:#b7ad9c;min-width:86px;text-align:center}' +
      '#ws{position:relative;flex:1;height:44px;touch-action:none;cursor:pointer}' +
      '#ws .tr,#ws .bf,#ws .pl{position:absolute;left:0;top:19px;height:6px;border-radius:3px}' +
      '#ws .tr{right:0;background:#3a3440}#ws .bf{background:#5a5262;width:0}#ws .pl{background:#e9b35f;width:0}' +
      '#ws .kn{position:absolute;top:12px;width:20px;height:20px;margin-left:-10px;border-radius:50%;background:#f3d29a;left:0}' +
      '#ws .tip{position:absolute;bottom:42px;transform:translateX(-50%);background:#26222b;padding:2px 6px;border-radius:5px;font:12px ui-monospace,monospace;display:none}' +
      '#wv p{margin:10px 14px 0;max-width:900px;color:#b7ad9c;font-size:13px;text-align:center}#wv a{color:#e9b35f}';
    document.head.append(st);
    // Dec 21, why seeking failed on Hadi's phone: the launcher's service worker (sw.js) keeps every file under a
    // commit-pinned raw URL in its cache and answers each request with the whole file (status 200), so a video loaded
    // from such a URL has no byte ranges and the browser marks it unseekable. The film is read from this branch's
    // name instead (the worker leaves branch URLs alone), where GitHub answers range requests (206). Each round has its
    // own file name, so the branch URL never serves an older film under this round's name.
    const br = new URLSearchParams(location.search).get('branch');
    const vsrc = br ? at(w.src).replace(/(raw\.githubusercontent\.com\/[^/]+\/[^/]+\/)[0-9a-f]{40}\//, (_, p) => p + br.split('/').map(encodeURIComponent).join('/') + '/') : at(w.src);
    const d = document.createElement('div'); d.id = 'wv';
    // Dec 21: on Hadi's Android phone the browser's own controls would not let him seek. The player now has its own
    // controls below the picture: a seek bar made for a finger (44 px tall, drag or tap anywhere on it), 10 s back and
    // forward, the time, play and full screen. The film is served with byte ranges and a key frame every second,
    // so a seek plays from the right frame without loading the whole file first.
    d.innerHTML = '<h1>' + esc(o.spec.title) + '</h1>' +
      '<div id="wb"><video playsinline preload="metadata"' + (w.poster ? ' poster="' + esc(at(w.poster)) + '"' : '') + '>' +
      '<source src="' + esc(vsrc) + '" type="video/mp4"></video>' +
      '<div id="wc"><button id="wpp" aria-label="Play">▶</button><button id="wbk" aria-label="Back 10 seconds">−10</button>' +
      '<div id="ws" role="slider" aria-label="Seek" tabindex="0"><div class="tr"></div><div class="bf"></div><div class="pl"></div><div class="kn"></div><div class="tip"></div></div>' +
      '<button id="wfw" aria-label="Forward 10 seconds">+10</button><span class="tm" id="wtm">0:00 / 0:00</span>' +
      '<button id="wfs" aria-label="Full screen">⛶</button></div></div>' +
      '<p>' + esc(w.label || '') + (m[2] ? ' · branch ' + esc(m[1]) + ' @ ' + esc(m[2].slice(0, 7)) : '') +
      ' · <a href="' + esc(live.href) + '">open the live compiler</a></p>';
    document.body.append(d);
    // the launcher's version line names Section Zero's own numbering, so it is kept out of view here too
    const holder = document.createElement('div'); holder.id = 'ml-badge'; holder.style.display = 'none'; if (o.badge) holder.append(o.badge); document.body.append(holder);
    const keep = () => { if (document.title !== o.spec.title) document.title = o.spec.title; };
    keep(); new MutationObserver(keep).observe(document.querySelector('title') || document.head, {childList: true, subtree: true, characterData: true});
    const v = d.querySelector('video'), $ = id => d.querySelector(id);
    const bar = $('#ws'), pl = bar.querySelector('.pl'), bf = bar.querySelector('.bf'), kn = bar.querySelector('.kn'), tip = bar.querySelector('.tip');
    const fmt = s => { s = Math.max(0, Math.floor(s || 0)); return Math.floor(s / 60) + ':' + String(s % 60).padStart(2, '0'); };
    const dur = () => (isFinite(v.duration) && v.duration > 0) ? v.duration : 0;
    let drag = null;                                   // the time under the finger while dragging, else null
    const draw = () => {
      const D = dur(), t = drag != null ? drag : v.currentTime, f = D ? Math.min(1, t / D) : 0;
      pl.style.width = (f * 100) + '%'; kn.style.left = (f * 100) + '%';
      let b = 0; for (let i = 0; i < v.buffered.length; i++) if (v.buffered.start(i) <= v.currentTime + 0.5) b = Math.max(b, v.buffered.end(i));
      bf.style.width = (D ? Math.min(1, b / D) * 100 : 0) + '%';
      $('#wtm').textContent = fmt(t) + ' / ' + fmt(D);
      $('#wpp').textContent = v.paused ? '▶' : '❚❚'; $('#wpp').setAttribute('aria-label', v.paused ? 'Play' : 'Pause');
      bar.setAttribute('aria-valuenow', Math.round(t)); bar.setAttribute('aria-valuemax', Math.round(D));
    };
    const seek = t => { const D = dur(); if (!D) return; v.currentTime = Math.max(0, Math.min(D - 0.05, t)); draw(); };
    const at_x = e => { const r = bar.getBoundingClientRect(); return Math.max(0, Math.min(1, (e.clientX - r.left) / r.width)) * dur(); };
    let lastSet = 0;
    bar.addEventListener('pointerdown', e => {
      if (!dur()) return; e.preventDefault(); bar.setPointerCapture(e.pointerId);
      drag = at_x(e); tip.style.display = 'block'; tip.style.left = (drag / dur() * 100) + '%'; tip.textContent = fmt(drag); draw();
    });
    bar.addEventListener('pointermove', e => {
      if (drag == null) return; drag = at_x(e); tip.style.left = (drag / dur() * 100) + '%'; tip.textContent = fmt(drag); draw();
      const now = performance.now(); if (now - lastSet > 120) { lastSet = now; if (v.fastSeek) v.fastSeek(drag); else v.currentTime = drag; }   // live preview while dragging
    });
    const end = () => { if (drag == null) return; const t = drag; drag = null; tip.style.display = 'none'; seek(t); };
    bar.addEventListener('pointerup', end); bar.addEventListener('pointercancel', end); bar.addEventListener('lostpointercapture', end);
    const toggle = () => { if (v.paused) v.play(); else v.pause(); };
    $('#wpp').onclick = toggle; v.addEventListener('click', toggle);
    $('#wbk').onclick = () => seek(v.currentTime - 10); $('#wfw').onclick = () => seek(v.currentTime + 10);
    $('#wfs').onclick = () => { const b = $('#wb');
      if (document.fullscreenElement) document.exitFullscreen();
      else if (b.requestFullscreen) b.requestFullscreen().catch(() => v.webkitEnterFullscreen && v.webkitEnterFullscreen());
      else if (v.webkitEnterFullscreen) v.webkitEnterFullscreen(); };
    document.addEventListener('keydown', e => {
      if (e.target.closest && e.target.closest('a,input,textarea')) return;
      if (e.key === ' ' || e.key === 'k') { e.preventDefault(); toggle(); }
      else if (e.key === 'ArrowLeft') { e.preventDefault(); seek(v.currentTime - (e.shiftKey ? 10 : 5)); }
      else if (e.key === 'ArrowRight') { e.preventDefault(); seek(v.currentTime + (e.shiftKey ? 10 : 5)); }
      else if (e.key === 'f') $('#wfs').onclick();
    });
    for (const ev of ['timeupdate', 'progress', 'play', 'pause', 'seeked', 'loadedmetadata', 'durationchange']) v.addEventListener(ev, draw);
    const t = parseFloat(o.t); if (t > 0) v.addEventListener('loadedmetadata', () => { v.currentTime = t; }, {once: true});
    window.__wv = v;                                   // for the phone test
    if (new URLSearchParams(location.search).get('dbg') === '1') {                      // a line of media state for testing seeks on a phone
      const dl = document.createElement('pre'); dl.style.cssText = 'font:11px monospace;color:#9f9;white-space:pre-wrap;margin:6px'; d.append(dl);
      const rs = r => { const a = []; for (let i = 0; i < r.length; i++) a.push(r.start(i).toFixed(1) + '-' + r.end(i).toFixed(1)); return a.join(','); };
      const log = []; const orig = Object.getOwnPropertyDescriptor(HTMLMediaElement.prototype, 'currentTime');
      Object.defineProperty(v, 'currentTime', {get() { return orig.get.call(this); }, set(x) { log.push('set ' + (+x).toFixed(1) + ' by ' + ((new Error).stack.split('\n')[2] || '').trim().slice(0, 60)); log.splice(0, log.length - 6); orig.set.call(this, x); }});
      let probe = 'probe…'; fetch(v.currentSrc || at(w.src), {headers: {Range: 'bytes=1000-1099'}}).then(r => { probe = 'fetch range -> ' + r.status + ' ' + (r.headers.get('content-range') || ''); }).catch(e => { probe = 'fetch err ' + e; });
      setInterval(() => { dl.textContent = 'sw=' + (navigator.serviceWorker && navigator.serviceWorker.controller ? navigator.serviceWorker.controller.scriptURL : 'none') + ' ' + probe + '\nt=' + orig.get.call(v).toFixed(2) + ' rs=' + v.readyState + ' ns=' + v.networkState + ' err=' + (v.error && v.error.code) + ' seekable=' + rs(v.seekable) + ' buf=' + rs(v.buffered) + ' src=' + v.currentSrc.slice(0, 90) + '\n' + log.join('\n'); }, 300);
    }
    return {video: v};
  },
  async live(o) {
    const at = new URL('.', o.sceneUrl);                          // .../<commit>/section-zero/muse-polish/system/scenes/
    const video = new URL(o.spec.video, o.sceneUrl).href;         // the branch's video JSON, at the same commit
    const root = new URL(o.spec.engine || '../../../../engine/', at.href);
    const run = async p => { const r = await fetch(new URL(p, root).href); if (!r.ok) throw Error('engine/' + p + ' ' + r.status);
      const u = URL.createObjectURL(new Blob([await r.text()], {type: 'text/javascript'}));   // raw serves text/plain + nosniff
      await new Promise((ok, no) => { const s = document.createElement('script'); s.src = u; s.onload = ok; s.onerror = () => no(Error(p)); document.head.append(s); }); };
    const boot = document.getElementById('boot'); if (boot) boot.textContent = 'Loading the player…';
    for (const p of ['vendor/three.min.js', 'compiler.js', 'world.js', 'audio.js', 'player.js']) await run(p);
    if (boot) boot.remove();
    // the launcher's version line (its numbering and title belong to Section Zero) is kept out of view; the note names
    // the branch and commit this film was compiled from, so what is watched can always be traced to its JSON
    const holder = document.createElement('div'); holder.id = 'ml-badge'; holder.style.display = 'none';
    if (o.badge) holder.append(o.badge);
    document.body.append(holder);
    const m = /raw\.githubusercontent\.com\/([^/]+\/[^/]+)\/([^/]+)\//.exec(o.sceneUrl) || [];
    const p = await QPlayer.start({video, t: o.t, note: o.spec.title + (m[2] ? ' · ' + m[1] + ' @ ' + m[2].slice(0, 7) : '')});
    const keep = () => { if (document.title !== o.spec.title) document.title = o.spec.title; };
    keep(); new MutationObserver(keep).observe(document.querySelector('title') || document.head, {childList: true, subtree: true, characterData: true});
    return p;
  }
};
