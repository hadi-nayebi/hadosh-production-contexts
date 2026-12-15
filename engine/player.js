/* Video-agnostic live player for the compiler (compiler.js + audio.js). It knows no film: it loads the video JSON
   it is given, compiles the picture frame by frame and the sound once, and plays them in the browser.
   QPlayer.start({video: url of video.json, mount: element (default body), title, note, badge: element shown with the note, t: start seconds, warmEvery: seconds between warm-up frames, default 6})
   - Images are requested with CORS, so the pictures can be drawn into WebGL when the files come from another host.
   - The sound is mixed in the browser from the JSON and assets (audio.js) while the pictures load; the picture
     follows the sound's clock, so a slow device drops frames instead of drifting out of sync.
   - Controls: play/pause, seek bar, time, fullscreen; keys: space or k, left/right (5 s), f. They hide while playing.
   - Every file is fetched relative to the video JSON, so the same player runs locally or from any static host. */
'use strict';
const QPlayer = (() => {
  const css = `
.qp{position:fixed;inset:0;background:#000;color:#f3ead8;font:17px/1.45 Verdana,Tahoma,system-ui,sans-serif;user-select:none;-webkit-user-select:none;touch-action:manipulation}
.qp canvas{position:absolute;inset:0;margin:auto;max-width:100%;max-height:100%;width:100%;height:auto;aspect-ratio:16/9;background:#000}
@media (min-aspect-ratio:16/9){.qp canvas{width:auto;height:100%}}
.qp .cover{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px;background:rgba(14,13,11,.86);text-align:center;padding:24px}
.qp .cover h1{margin:0;font-size:clamp(22px,4.2vw,40px);font-weight:700;letter-spacing:.01em}
.qp .cover p{margin:0;color:#cfc4ae;font-size:clamp(14px,2.3vw,18px);max-width:34em}
.qp .big{width:96px;height:96px;border-radius:50%;border:0;background:#f3ead8;color:#141210;font-size:38px;cursor:pointer;display:none;padding-left:8px}
.qp .big:focus-visible,.qp button:focus-visible{outline:3px solid #ffb547;outline-offset:3px}
.qp .bar{position:absolute;left:0;right:0;bottom:0;display:flex;align-items:center;gap:12px;padding:12px 16px calc(12px + env(safe-area-inset-bottom));background:linear-gradient(transparent,rgba(0,0,0,.78));transition:opacity .3s}
.qp .bar.hide{opacity:0;pointer-events:none}
.qp .bar button{flex:none;width:44px;height:44px;border:0;border-radius:8px;background:rgba(255,255,255,.12);color:#fff;font-size:18px;cursor:pointer}
.qp .bar input{flex:1;accent-color:#ffb547;height:28px;min-width:60px}
.qp .bar .tm{flex:none;font:600 14px/1 system-ui,sans-serif;font-variant-numeric:tabular-nums;color:#eee;min-width:92px;text-align:center}
.qp .note{position:absolute;top:8px;left:12px;right:12px;font:12px/1.3 system-ui,sans-serif;color:#bbb;opacity:.85;transition:opacity .3s;pointer-events:none}
.qp .note.hide{opacity:0}`;
  const mmss = s => { s = Math.max(0, Math.floor(s)); return Math.floor(s / 60) + ':' + String(s % 60).padStart(2, '0'); };

  async function start(o) {
    const vurl = o.video, base = vurl.slice(0, vurl.lastIndexOf('/') + 1);
    const get = async p => { const r = await fetch(new URL(p, base).href); if (!r.ok) throw new Error('missing ' + p + ' (' + r.status + ')'); return r.json(); };
    const root = document.createElement('div'); root.className = 'qp';
    const st = document.createElement('style'); st.textContent = css; document.head.append(st);
    root.innerHTML = `<canvas></canvas><div class="note hide"></div>
      <div class="bar hide"><button class="pp" aria-label="Play">▶</button><span class="tm">0:00 / 0:00</span>
      <input class="seek" type="range" min="0" max="1000" value="0" aria-label="Seek"><button class="fs" aria-label="Full screen">⛶</button></div>
      <div class="cover"><h1></h1><p class="msg">Loading…</p><button class="big" aria-label="Play">▶</button><p class="sub"></p></div>`;
    (o.mount || document.body).append(root);
    const $ = s => root.querySelector(s), cv = $('canvas'), cover = $('.cover'), msg = $('.msg'), big = $('.big'), bar = $('.bar'),
      pp = $('.pp'), seek = $('.seek'), tm = $('.tm'), note = $('.note');
    const say = s => { msg.textContent = s; };
    try { return await run(); } catch (e) { say('Could not start: ' + (e.message || e)); throw e; }
    async function run() {
    const video = await get(vurl.slice(vurl.lastIndexOf('/') + 1));
    const title = o.title || video.title || ''; $('h1').textContent = title; if (o.note) { note.textContent = o.note; } if (o.badge) note.append(o.badge);
    say('Loading the film’s decisions…');
    const cues = await get(video.cues); cues._base = video.cues.slice(0, video.cues.lastIndexOf('/') + 1);   // clip paths are relative to the cue sheet
    const units = []; for (const u of video.units) units.push(await get(u.src));
    const film = new Q.Film(video, units, cues, base);
    const [W, H] = video.frame; cv.width = W; cv.height = H; const ctx = cv.getContext('2d');
    const D = film.duration;
    say('Loading pictures and fonts…');
    let sound = null;
    const soundP = QAudio.compile(film, () => {}).then(s => (sound = s));   // the mix runs while pictures load
    await film.load(f => say('Loading pictures… ' + Math.round(f * 100) + '%'));
    let pos = Math.min(D - 0.05, Math.max(0, parseFloat(o.t) || 0));
    const draw = async t => { await film.prepare(t); film.draw(ctx, t); };
    // warm-up: draw a frame every few seconds of the film behind the cover, so each scene's shaders, meshes and
    // textures are built before play; otherwise the first frame of a new scene stalls the picture mid-film
    const every = o.warmEvery || 6;
    for (let t = 0, i = 0, n = Math.ceil(D / every); t < D; t += every, i++) { say('Preparing every scene… ' + Math.round(i / n * 100) + '%'); await draw(t); }
    await draw(pos);
    if (!sound) say('Mixing the sound from its parts…');
    await soundP;
    say(mmss(D) + ' · sound on');
    $('.sub').textContent = 'Space plays and pauses · arrows skip 5 s · F is full screen';
    big.style.display = 'block'; big.focus({preventScroll: true});

    // playback: an AudioBufferSource per run; the picture follows ac.currentTime
    let ac = null, src = null, t0 = 0, playing = false, busy = false, hideT = null, buf = null;
    const now = () => playing ? Math.min(D, ac.currentTime - t0) : pos;
    const ui = () => { const t = now(); tm.textContent = mmss(t) + ' / ' + mmss(D); if (!seeking) seek.value = String(Math.round(t / D * 1000));
      pp.textContent = playing ? '❚❚' : '▶'; pp.setAttribute('aria-label', playing ? 'Pause' : 'Play'); };
    const show = () => { bar.classList.remove('hide'); note.classList.remove('hide'); clearTimeout(hideT);
      if (playing) hideT = setTimeout(() => { bar.classList.add('hide'); note.classList.add('hide'); }, 2500); };
    const stopSrc = () => { if (src) { src.onended = null; try { src.stop(); } catch (e) {} src.disconnect(); src = null; } };
    async function play() {
      if (playing) return;
      if (!ac) { ac = new (window.AudioContext || window.webkitAudioContext)({sampleRate: sound.SR});
        buf = ac.createBuffer(1, sound.data.length, sound.SR); buf.copyToChannel(sound.data, 0); }
      if (ac.state === 'suspended') await ac.resume();
      if (pos >= D - 0.05) pos = 0;
      stopSrc(); src = ac.createBufferSource(); src.buffer = buf; src.connect(ac.destination);
      src.onended = () => { if (playing && now() >= D - 0.1) { playing = false; pos = D; cover.style.display = 'flex'; say('Play again'); big.textContent = '↻'; ui(); show(); } };
      src.start(0, pos); t0 = ac.currentTime - pos; playing = true; cover.style.display = 'none'; big.textContent = '▶'; ui(); show();
    }
    function pause() { if (!playing) return; pos = now(); playing = false; stopSrc(); ui(); show(); }
    const toggle = () => (playing ? pause() : play());
    async function jump(t) { const was = playing; pause(); pos = Math.max(0, Math.min(D - 0.05, t)); if (was) play(); else { ui(); await draw(pos); } }
    let seeking = false;
    seek.addEventListener('input', () => { seeking = true; const t = seek.value / 1000 * D; tm.textContent = mmss(t) + ' / ' + mmss(D); if (!playing) { pos = t; draw(t); } });
    seek.addEventListener('change', () => { seeking = false; jump(seek.value / 1000 * D); });
    big.onclick = e => { e.stopPropagation(); play(); };
    pp.onclick = e => { e.stopPropagation(); toggle(); };
    $('.fs').onclick = e => { e.stopPropagation(); const fe = document.fullscreenElement || document.webkitFullscreenElement;
      if (fe) (document.exitFullscreen || document.webkitExitFullscreen).call(document);
      else { const r = root.requestFullscreen || root.webkitRequestFullscreen; if (r) r.call(root).catch(() => {}); else if (cv.webkitEnterFullscreen) cv.webkitEnterFullscreen(); } };
    cv.onclick = () => { if (cover.style.display === 'none') { if (bar.classList.contains('hide')) show(); else toggle(); } };
    root.addEventListener('pointermove', show);
    addEventListener('keydown', e => {
      if (e.key === ' ' || e.key === 'k') { e.preventDefault(); if (cover.style.display !== 'none' && !playing) play(); else toggle(); }
      else if (e.key === 'ArrowRight') jump(now() + 5); else if (e.key === 'ArrowLeft') jump(now() - 5);
      else if (e.key === 'f') $('.fs').onclick(e);
      show(); });
    document.addEventListener('visibilitychange', () => { if (document.hidden) pause(); });
    // the picture loop: one frame at a time, always at the sound's current time
    const loop = async () => { if (playing && !busy) { busy = true; try { await draw(now()); } finally { busy = false; } }
      if (playing) ui(); requestAnimationFrame(loop); };
    ui(); loop();
    return {film, play, pause, jump, get time() { return now(); }, get playing() { return playing; }};
    }
  }
  return {start};
})();
if (typeof window !== 'undefined') window.QPlayer = QPlayer;
