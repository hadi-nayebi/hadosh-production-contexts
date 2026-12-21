/* Muse LIVE player (generic, video-agnostic): plays a muse-scene/2 film straight from its HTML player + JSON +
 * assets, in the browser, no MP4. Full-window stage, play/pause, scrub bar with beat markers, jump-to-beat list,
 * keyboard (space, arrows +-5 s, [ ] previous/next beat, f fullscreen), shareable ?t= (seconds or beat id).
 * integration.playUntil (scene JSON, beat id or seconds) ends live playback at the verified prefix; ?full=1 ignores it.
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
  /* loading page (generic): ONE combined progress bar, then a big Play button (never autoplays), and under it the
     video's change-log cards (data from the branch's CHANGELOG.json). Readability follows the British Dyslexia
     Association style guide: plain sans-serif >=18 px, left aligned, ~45-character lines, 1.5 line spacing,
     no italics / underline / all-caps, cream text on warm dark grey, an icon at the start of each line. */
  #ml-load{position:fixed;inset:0;z-index:2147483647;overflow-y:auto;-webkit-overflow-scrolling:touch;overscroll-behavior:contain;
    background:#1c1a17;color:#f3ead8;font:19px/1.5 Verdana,Tahoma,"Segoe UI",system-ui,sans-serif;letter-spacing:.01em;text-align:left}
  #ml-load .top{position:sticky;top:0;z-index:2;background:#1c1a17;padding:calc(14px + env(safe-area-inset-top)) 18px 14px;
    border-bottom:1px solid #3a352d}
  #ml-load .in{max-width:30em;margin:0 auto}
  #ml-load .ver>*{position:static!important;display:block!important;border-radius:8px;margin:0 0 12px;text-align:left;
    font:600 15px/1.4 Verdana,Tahoma,system-ui,sans-serif;padding:6px 10px}
  #ml-load h1{font-size:24px;font-weight:700;margin:0 0 10px;line-height:1.3}
  #ml-load .bar{height:14px;border-radius:7px;background:#3a352d;overflow:hidden}
  #ml-load .bar>i{display:block;height:100%;width:0;background:#e9b35f;transition:width .25s}
  #ml-load-t{margin:8px 0 0;font-size:19px}
  #ml-go{display:none;width:100%;margin:4px 0 0;min-height:64px;border:0;border-radius:14px;background:#e9b35f;color:#1c1a17;
    font:700 24px/1 Verdana,Tahoma,system-ui,sans-serif;cursor:pointer}
  #ml-go:focus-visible{outline:3px solid #fff;outline-offset:3px}
  #ml-load.ready #ml-go{display:block} #ml-load.ready .bar,#ml-load.ready #ml-load-t{display:none}
  /* voice-mode choice (generic: shown only when the scene declares voice_modes and clips carry voice variants) */
  #ml-vm{display:none;margin:12px 0 0;border:0;padding:0} #ml-vm.on{display:block}
  #ml-vm legend{font-size:17px;color:#d8ccb4;margin:0 0 6px;padding:0}
  #ml-vm .opts{display:flex;gap:10px;flex-wrap:wrap}
  #ml-vm button{flex:1 1 9em;min-height:56px;border:2px solid #5a5244;border-radius:12px;background:#2a2621;color:#f3ead8;
    font:600 18px/1.3 Verdana,Tahoma,system-ui,sans-serif;padding:8px 12px;text-align:left;cursor:pointer}
  #ml-vm button[aria-checked="true"]{border-color:#e9b35f;background:#3a3122}
  #ml-vm button[aria-checked="true"]::before{content:"\\2713\\00a0";color:#e9b35f}
  #ml-vm button:focus-visible{outline:3px solid #fff;outline-offset:2px}
  #ml-vm .note{display:block;margin:6px 0 0;font-size:15px;color:#b9ae98;line-height:1.4}
  #ml-voice{display:none} #ml-voice.on{display:inline-block}
  #ml-load-s{display:block;margin:10px 0 0;color:#b9ae98;font-size:14px;line-height:1.4;overflow-wrap:anywhere}
  #ml-log{padding:16px 18px calc(28px + env(safe-area-inset-bottom))}
  #ml-log h2{font-size:21px;font-weight:700;margin:0 0 12px}
  .ml-card{background:#2a2621;border:1px solid #3f392f;border-left:6px solid #e9b35f;border-radius:12px;padding:12px 14px 12px;margin:0 0 14px}
  .ml-card.story{border-left-color:#8fb8de} .ml-card.tool{border-left-color:#a7a097}
  .ml-card .hd{display:flex;flex-wrap:wrap;gap:6px 10px;align-items:center;font-size:16px;color:#d8ccb4}
  .ml-card .tag{font-weight:700;color:#f3ead8;background:#3f392f;border-radius:999px;padding:1px 10px}
  .ml-card .tt{font-size:20px;font-weight:700;margin:6px 0 4px;line-height:1.35}
  .ml-card ul{list-style:none;margin:0;padding:0} .ml-card li{position:relative;padding-left:1.1em;margin:2px 0}
  .ml-card li::before{content:"\\2022";position:absolute;left:.1em;top:0}
  .ml-card .ft{margin-top:6px;font-size:16px;color:#d8ccb4}
  #ml-more{width:100%;min-height:48px;border:1px solid #5a5244;border-radius:12px;background:#2a2621;color:#f3ead8;
    font:600 18px Verdana,Tahoma,system-ui,sans-serif;cursor:pointer}
  #ml-log .none{color:#b9ae98}
  /* short landscape screens: status + Play on the left, cards scroll on the right */
  @media (orientation:landscape) and (max-height:600px){
    #ml-load{display:flex;align-items:flex-start}
    #ml-load .top{width:42%;flex:none;min-height:100%;border-bottom:0;border-right:1px solid #3a352d;padding-left:calc(18px + env(safe-area-inset-left))}
    #ml-log{flex:1;padding-top:14px}
    #ml-load h1{font-size:21px;margin-bottom:8px}}
  body.ml-loading #ml-ui,body.ml-loading #ml-hint,body.ml-loading #ml-badge{display:none}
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
  body.ml-land #ml-voice.on{max-width:11em;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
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
    padding:6px 12px;border-radius:6px;font-size:13px;display:none;max-width:92vw;box-sizing:border-box;text-align:center}
  #ml-msg .note+.note{margin-top:6px;padding-top:6px;border-top:1px solid rgba(255,255,255,.3)}
  #ml-msg .note.tap{cursor:pointer;text-decoration:none;outline:1px solid rgba(255,255,255,.5);outline-offset:3px;border-radius:3px}
  /* A/B versions (generic: shown only when the scene declares "variants"). One small circle per version (A, B, C...),
     never over the picture: portrait = right end of the control row under the video; landscape = bottom-right corner,
     in the letterbox margin when there is one, stacked in a column when the side margin is only one circle wide, else small (26 px, 80 %) inside the bottom 10 % corner. Visual circle
     28-34 px, tap target 44x44 px. The circle that plays if nobody taps carries a thin draining ring + a small number. */
  #ml-altc{display:none;align-items:center;flex:none;margin-left:auto;font-family:Verdana,Tahoma,system-ui,sans-serif}
  #ml-altc.on{display:flex}
  #ml-altc.fx{position:fixed;z-index:2147483647;margin:0} #ml-altc.col{flex-direction:column}
  #ml-altc.idle{opacity:.62} #ml-altc.tight{opacity:.8}
  #ml-altc.hid{opacity:0;pointer-events:none}
  #ml-altc .ml-ak{font:600 11px/1.2 Verdana,Tahoma,system-ui,sans-serif;color:#d8ccb4;margin-right:2px;white-space:nowrap;display:none}
  #ml-altc.keep .ml-ak{display:inline} #ml-altc.col .ml-ak{display:none}
  html body #ml-altc button.c{position:relative;flex:none;width:44px;height:44px;min-height:44px;min-width:0;margin:0;padding:0;border:0;
    border-radius:0;background:transparent;cursor:pointer;-webkit-tap-highlight-color:transparent;touch-action:manipulation;
    -webkit-user-select:none;user-select:none;-webkit-touch-callout:none}
  #ml-altc .ml-ad{position:absolute;left:50%;top:50%;width:28px;height:28px;margin:-14px 0 0 -14px;box-sizing:border-box;border-radius:50%;
    border:1.5px solid rgba(233,179,95,.75);background:rgba(28,26,23,.88);color:#f3ead8;font:700 13px/25px Verdana,Tahoma,system-ui,sans-serif;
    text-align:center;transition:width .2s,height .2s,margin .2s,line-height .2s,background .2s}
  #ml-altc.cue .ml-ad{width:32px;height:32px;margin:-16px 0 0 -16px;font-size:15px;line-height:29px}
  #ml-altc.cue.tight .ml-ad{width:26px;height:26px;margin:-13px 0 0 -13px;font-size:12px;line-height:23px}
  #ml-altc button.cur .ml-ad{background:#e9b35f;color:#1c1a17;border-color:#e9b35f}
  #ml-altc svg{position:absolute;left:50%;top:50%;width:44px;height:44px;margin:-22px 0 0 -22px;transform:rotate(-90deg);pointer-events:none;display:none}
  #ml-altc.cue button.cur svg{display:block} #ml-altc.cue.tight svg{width:36px;height:36px;margin:-18px 0 0 -18px}
  #ml-altc svg circle{fill:none;stroke:#f3ead8;stroke-width:2.6;stroke-linecap:round;stroke-dasharray:125.7;transition:stroke-dashoffset .25s linear}
  #ml-altc .ml-an{position:absolute;right:-2px;top:0;min-width:15px;height:15px;box-sizing:border-box;border-radius:8px;border:1px solid #e9b35f;
    background:#1c1a17;color:#e9b35f;font:700 10px/13px Verdana,Tahoma,system-ui,sans-serif;text-align:center;display:none;pointer-events:none}
  #ml-altc.cue button.cur .ml-an{display:block}
  #ml-altc .ml-as{position:absolute;right:1px;bottom:1px;width:14px;height:14px;border-radius:50%;background:#3d7a4a;color:#fff;
    font:700 9px/14px system-ui,sans-serif;text-align:center;display:none;pointer-events:none}
  #ml-altc button.seen .ml-as{display:block}
  #ml-altc button.kept .ml-ad{box-shadow:0 0 0 2px #1c1a17,0 0 0 3.5px #e9b35f}
  #ml-altc button.c:focus-visible{outline:none} #ml-altc button.c:focus-visible .ml-ad{outline:2px solid #fff;outline-offset:2px}
  #ml-altc.go{animation:ml-altin .3s ease-out}
  @keyframes ml-altin{0%{opacity:0;transform:scale(.85)}100%{opacity:1;transform:none}}
  .ml-sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}`;
  const fmt = t => { t = Math.max(0, t); const m = Math.floor(t / 60), s = t - m * 60; return m + ':' + s.toFixed(1).padStart(4, '0'); };
  const esc = s => String(s).replace(/[&<>"]/g, m => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[m]));

  // captions for the review overlay, grouped by subtitle convention (<=2 lines of <=42 chars, break at
  // sentence ends / pauses). Word timings, in order: legacy spec.words[beat] = [{word,t,end}]; else the
  // beat compartment's words = [{word,onset_s}] (beat-local, so film time = beat start + onset_s, end =
  // next onset, last word ends at the voice clip / beat end); else the narration shared out over that
  // beat's voice clips by word length. Same rule as capture/review.py build_captions(). A partial word
  // table (count != narration tokens) falls back, so no caption text is dropped.
  function captions(spec) {
    const beats = (spec.beats || []).filter(b => 'start' in b && 'end' in b), wt = spec.words || {};
    const voice = (spec.audio || []).filter(c => String(c.id || '').startsWith('voice'));
    const words = [];
    for (const bt of beats) {
      if (wt[bt.id]) { for (const w of wt[bt.id]) words.push([w.word, w.t, w.end]); continue; }
      const text = (((bt.written || {}).narration) || '').split(/\s+/).filter(Boolean);
      let spans = voice.filter(c => bt.start <= (c.time[0] + c.time[1]) / 2 && (c.time[0] + c.time[1]) / 2 < bt.end).map(c => c.time);
      if (!spans.length) spans = [[bt.start, bt.end]];
      const bw = (Array.isArray(bt.words) ? bt.words : []).filter(w => w && w.word && typeof w.onset_s === 'number')
        .slice().sort((p, q) => p.onset_s - q.onset_s);
      if (bw.length && bw.length === text.length) {
        const lastEnd = Math.min(spans[spans.length - 1][1], bt.end);
        bw.forEach((w, i) => {
          const s = bt.start + w.onset_s;
          const e = i + 1 < bw.length ? bt.start + bw[i + 1].onset_s : Math.max(s, lastEnd);
          words.push([w.word, s, e]);
        });
        continue;
      }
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
      lines.push(line); cues.push({ start: cur[0][1], end: cur[cur.length - 1][2] + 0.25, chars: cur.map(x => x[0]).join(' ').length, lines: lines.slice(0, 2) }); cur = [];
    };
    for (const wd of words) {
      if (cur.length && (wd[1] - cur[cur.length - 1][2] > 0.6 || [...cur, wd].map(x => x[0]).join(' ').length > 80)) flush();
      cur.push(wd); if (/[.?!]$/.test(wd[0])) flush();
    }
    flush();
    // min-hold (std.legibility.caption_cps, <=17 CPS target): a cue stays up at least chars/17 s
    // (and at least 1 s), never into the next cue. Same rule as capture/review.py build_captions().
    for (let i = 0; i < cues.length; i++) {
      const c = cues[i], next = cues[i + 1];
      c.end = Math.max(c.end, c.start + 1, c.start + c.chars / 17);
      if (next) c.end = Math.min(c.end, next.start);
      delete c.chars;
    }
    return cues;
  }

  // change-log cards (generic renderer; the words come from the video's CHANGELOG.json)
  const TAGS = { 'LIVE CHANGE': ['live', '\u{1F3AC}', 'Live change'], STORY: ['story', '\u{1F4D6}', 'Story'], TOOL: ['tool', '\u{1F527}', 'Tool'] };
  const ago = d => { const m = Math.round((Date.now() - new Date(d)) / 60000); if (!isFinite(m)) return '';
    if (m < 1) return 'just now'; if (m < 60) return m + ' min ago'; const h = Math.floor(m / 60);
    if (h < 24) return h + ' h ' + (m % 60 ? (m % 60) + ' min ' : '') + 'ago'; const dd = Math.floor(h / 24); return dd === 1 ? 'yesterday' : dd + ' days ago'; };
  const whenTxt = d => { try { return new Date(d).toLocaleString('en-US', { timeZone: 'America/New_York', weekday: 'short', hour: 'numeric', minute: '2-digit' }) + ' EST'; } catch (e) { return String(d); } };
  function renderLog(cl, box) {
    const all = (cl && Array.isArray(cl.entries)) ? cl.entries : [];
    if (!all.length) { box.innerHTML = cl ? '<h2>Recent updates</h2><p class="none">No updates listed yet.</p>' : ''; return; }
    const n0 = Math.max(1, +(cl.show || 5)); let n = n0;
    const card = e => { const [cls, ic, word] = TAGS[e.tag] || ['tool', '\u{1F527}', esc(e.tag || '')];
      const br = e.branch ? ` \u00B7 ${esc(e.branch)}` : '';
      return `<article class="ml-card ${cls}"><div class="hd"><span class="tag">${ic} ${word}</span><b>${esc(e.version || '')}</b></div>
        <div class="hd">\u{1F552} ${esc(whenTxt(e.date))} \u00B7 ${esc(ago(e.date))}</div>
        <div class="tt">${esc(e.title || '')}</div>
        <ul>${(e.bullets || []).slice(0, 3).map(b => `<li>${esc(b)}</li>`).join('')}</ul>
        <div class="ft">\u{1F39E}\uFE0F ${esc(e.beats || '')}${e.timecode && e.timecode !== '\u2014' ? ' \u00B7 ' + esc(e.timecode) : ''}${e.commit ? ' \u00B7 ' + esc(e.commit) + br : ''}</div></article>`; };
    const paint = () => { box.innerHTML = `<h2>\u{1F4CB} Recent updates</h2>` + all.slice(0, n).map(card).join('') +
        (n < all.length ? `<button id="ml-more">Show older updates (${all.length - n})</button>` : '');
      const m = box.querySelector('#ml-more'); if (m) m.onclick = () => { n = all.length; paint(); }; };
    paint();
  }

  async function start(o) {
    const st = document.createElement('style'); st.textContent = css; document.head.append(st);
    document.body.innerHTML = `<div id="ml-wrap"><div id="stage"></div></div>
      <div id="ml-load" role="dialog" aria-label="Loading"><div class="top"><div class="in"><div class="ver"></div><h1 id="ml-load-h"></h1>
        <div class="bar" role="progressbar" aria-valuemin="0" aria-valuemax="100"><i></i></div><div id="ml-load-t">&#9203; Loading 0%</div>
        <button id="ml-go">&#9654;&nbsp; Play</button>
        <fieldset id="ml-vm" role="radiogroup" aria-labelledby="ml-vm-l"><legend id="ml-vm-l">Voice</legend><div class="opts"></div><small class="note"></small></fieldset><small id="ml-load-s"></small></div></div>
        <div id="ml-log"><div class="in" id="ml-log-in"></div></div></div>
      <div id="ml-big" aria-hidden="true"></div><div id="ml-msg"></div><div id="ml-badge"></div><div id="ml-hint">Tap for full screen</div><div id="ml-altsr" class="ml-sr" aria-live="polite"></div>
      <div id="ml-ui" class="hide"><div id="ml-scrub"><div class="track"></div><div class="fill"></div></div>
        <div id="ml-row"><button id="ml-play">&#9654; Play</button><button id="ml-prev" title="previous beat">&#9198;</button>
        <button id="ml-next" title="next beat">&#9197;</button><span id="ml-time">0:00.0</span><span id="ml-beat"></span><span id="ml-altc" role="group" aria-label="Versions"></span>
        <select id="ml-beats"></select><button id="ml-voice" title="voice"></button><button id="ml-fs" title="full screen">&#x26F6;</button></div></div>`;
    const $ = id => document.getElementById(id);
    document.body.classList.add('ml-loading');
    const stage = $('stage'), bar = $('ml-load').querySelector('i'), loadT = $('ml-load-t'), loadS = $('ml-load-s');
    loadS.textContent = o.version || '';
    $('ml-load-h').textContent = o.title || '';
    if (o.badge) $('ml-load').querySelector('.ver').append(o.badge);
    // ONE combined bar: scene 0-5 %, pictures 5-85 %, building the film 85-90 %, sound 90-100 %
    const barBox = $('ml-load').querySelector('.bar');
    const prog = (a, b, f, what) => { const p = Math.round(100 * (a + (b - a) * Math.max(0, Math.min(1, f))));
      bar.style.width = p + '%'; barBox.setAttribute('aria-valuenow', p); loadT.textContent = `\u23F3 Loading ${p}%` + (what ? ` \u00B7 ${what}` : ''); };
    prog(0, .05, 0, 'scene');
    // change log (generic): o.changelog = parsed data, or o.changelogUrl = JSON {show, entries:[{version,date,title,
    // bullets,beats,timecode,tag,commit,branch}]}, newest first. Shown while loading; a failure only hides the cards.
    const logReady = (async () => {
      let cl = o.changelog;
      if (!cl && o.changelogUrl) { try { const r = await fetch(o.changelogUrl, { cache: 'no-store' }); if (r.ok) cl = await r.json(); } catch (e) {} }
      renderLog(cl, $('ml-log-in'));
    })();
    // notices stack: each source (picture loading, sound, voice) keeps its own line, so one never hides another
    const notes = new Map();
    const msg = (s, onTap, key = 'pic') => { const m = $('ml-msg'); if (s) notes.set(key, { s, onTap }); else notes.delete(key);
      m.textContent = ''; m.classList.remove('tap'); m.onclick = null;
      for (const [k, n] of notes) { const d = document.createElement('div'); d.className = 'note' + (n.onTap ? ' tap' : ''); d.dataset.key = k; d.textContent = n.s;
        if (n.onTap) d.onclick = e => { e.stopPropagation(); n.onTap(); }; m.append(d); }
      m.style.display = notes.size ? 'block' : 'none';
      // sit just under the version header so it is never hidden behind it
      let top = 12; for (const b of [$('ml-badge'), o.badge]) if (b && b.getBoundingClientRect) { const r = b.getBoundingClientRect(); if (r.height && r.top < innerHeight / 3) top = Math.max(top, r.bottom + 8); }
      m.style.top = Math.round(top) + 'px'; };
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
    // Preload every image (the player builds node by node, so without this the first open would fetch ~1,300
    // files one after another). Decoded images stay in the browser's memory cache, so the player's own loads are
    // instant. Pass 1 uses 8 parallel downloads; a picture that fails is retried twice (after 0.5 s and 2 s) at
    // lower concurrency (4), because a short network or rate-limit blip fails several neighbours at once. A picture
    // that still fails is asked for once more with a HEAD request: a real 404 means "missing on GitHub", anything
    // else means "could not load" (reload helps). Either way it becomes a transparent pixel, so the film still plays.
    const imgExt = /\.(webp|png|jpe?g|gif|svg|avif)(\?|$)/i, keep = [], missing = [], notLoaded = [];
    const sceneBase = new URL(o.sceneUrl || location.href, location.href);
    const ents = Object.entries(spec0.assets || {}).filter(([, a]) => imgExt.test(a.src));
    const nAssets = ents.length; let seen = 0, failed = 0, retried = 0;
    const tick = () => { seen++; prog(.05, .85, seen / Math.max(1, nAssets), `pictures ${seen} / ${nAssets}`); };
    prog(.05, .85, 0, `pictures 0 / ${nAssets}`);
    const sleep = ms => new Promise(r => setTimeout(r, ms));
    const tryImg = async url => { const im = new Image(); im.decoding = 'async'; im.src = url; await im.decode(); return im; };
    const pool = async (list, n, fn) => { let i = 0; await Promise.all(Array.from({ length: Math.min(n, list.length) }, async () => { while (i < list.length) await fn(list[i++]); })); };
    const urlOf = a => new URL(a.src, sceneBase).href, again = [];
    await pool(ents, 8, async e => { try { keep.push(await tryImg(urlOf(e[1]))); tick(); } catch (x) { again.push(e); } });
    await pool(again, 4, async ([id, a]) => {
      const url = urlOf(a);
      for (const wait of [500, 2000]) { await sleep(wait); retried++;
        try { keep.push(await tryImg(url)); tick(); return; } catch (x) {} }
      let st = 0; try { st = (await fetch(url, { method: 'HEAD', cache: 'no-store' })).status; } catch (x) {}
      failed++; (st === 404 ? missing : notLoaded).push(id);
      a.src = 'data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNkYAAAAAYAAjCB0C8AAAAASUVORK5CYII=';
      tick();
    });
    window.museLiveKeep = keep;
    if (again.length) console.warn('muse live: pictures retried', again.length, 'still failing', failed);
    if (missing.length) console.warn('muse live: missing on GitHub (404)', missing);
    if (notLoaded.length) console.warn('muse live: could not load (not a 404)', notLoaded);
    // the player resolves asset paths against the scene URL: give it the original URL, or a blob of the
    // prepared scene (its asset URLs are absolute then, so the base does not matter)
    // A failed picture was swapped for a transparent pixel in spec0; without o.spec the player would re-fetch the scene
    // and decode the broken file again (which stops the film), so then the prepared scene is handed over as well,
    // with every asset path made absolute first.
    if (!o.spec && failed) for (const a of Object.values(spec0.assets || {})) if (a && a.src) a.src = new URL(a.src, sceneBase).href;
    const loadUrl = (o.spec || failed) ? URL.createObjectURL(new Blob([JSON.stringify(spec0)], { type: 'application/json' })) : o.sceneUrl;
    prog(.85, .9, 0, 'building the film');
    // A/B variants (generic): ?alt=group:option[,group:option] picks versions; none = each group's decided/default
    const qs0 = new URLSearchParams(location.search);
    const film = await MuseScene.load(loadUrl, stage, { alt: MuseScene.parseAlt(qs0.get('alt') || o.alt || '') });
    let spec = film.spec; const fps = film.fps;
    // integration.playUntil (generic): the live page plays only the verified prefix of a longer timeline.
    // A beat id = that beat's end (follows time-inserts), a number = seconds; ?full=1 plays the whole timeline.
    const durOf = spec => {
      const pu = (spec.integration || {}).playUntil, full = new URLSearchParams(location.search).get('full') === '1';
      if (full || pu == null) return spec.duration;
      const b = typeof pu === 'string' ? (spec.beats || []).find(x => x.id === pu) : null;
      const e = b ? b.end : (typeof pu === 'number' ? pu : spec.duration);
      return Math.max(0, Math.min(spec.duration, e));
    };
    let dur = durOf(spec);
    const playSpec = () => dur < spec.duration ? Object.assign({}, spec, { duration: dur }) : spec;
    const specPlay = playSpec();
    // voice mode: ?voice=<mode> or o.voice, else the scene's default (MuseAudio picks one variant per clip)
    // sound streams (generic, MuseAudio opt.stream): only a window of sound files around the playhead is fetched and
    // decoded, so a long film is Play-ready in seconds and a phone never holds the whole film's PCM. ?audio=all (or
    // o.stream === false) loads every file first, the old way. The window starts where the film opens (?t=).
    // (Restored 2026-12-20: the merge onto f2bca33 dropped these options, so every sound file loaded before Play.)
    const q0 = new URLSearchParams(location.search), tq = q0.get('t');
    const startAt = tq == null ? 0 : (isFinite(+tq) ? +tq : (((spec.beats || []).find(b => b.id === tq) || {}).start || 0));
    const stream = q0.get('audio') === 'all' || o.stream === false ? false : (o.stream || spec.audio_stream || true);
    const audio = MuseAudio.create(specPlay, o.sceneUrl || location.href, { voice: q0.get('voice') || o.voice, stream, startAt });
    prog(.9, 1, 0, 'sound');
    film.setVoice(audio.voice);
    await audio.load((d, n) => prog(.9, 1, d / Math.max(1, n), `sound ${d} / ${n}`));
    window.museLive = { loadSeconds: (performance.now() - t0load) / 1000, assets: nAssets, failedFetches: failed, retriedFetches: retried, recovered: again.length - failed, missing, notLoaded };
    let beats = (spec.beats || []).filter(b => 'start' in b && 'end' in b && b.start < dur);
    const review = o.review && window.museReview;
    let capEl = null;
    // overlay box = exactly the letterboxed video frame, so header/captions scale with the picture, not the screen
    const ovBox = document.createElement('div'); ovBox.style.cssText = 'position:fixed;pointer-events:none;z-index:5'; document.body.append(ovBox);
    const reviewInit = () => { if (!review) return; const r = museReview.init({ header: { title: o.title || '', version: o.version || '', section: 'live' }, fps, beats, captions: captions(spec) }, ovBox);
      capEl = r && r.lastElementChild; };
    reviewInit();
    // layout: portrait = badge strip, picture, control bar underneath; landscape = picture fills the screen
    const [W, H] = spec.size;
    const ui = $('ml-ui'), big = $('ml-big'), scrub = $('ml-scrub'), fill = scrub.querySelector('.fill');
    const badge = $('ml-badge'), hint = $('ml-hint');
    const mountBadge = () => { if (o.badge) badge.append(o.badge); };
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
      try { altPlace(); } catch (e) {}
    };
    fit(); addEventListener('resize', fit);
    if (window.ResizeObserver) { const ro = new ResizeObserver(() => fit()); ro.observe(ui); ro.observe(badge); }
    // UI
    const knob = document.createElement('div'); knob.className = 'knob'; scrub.append(knob);
    const sel = $('ml-beats');
    const beatUi = () => {
      scrub.querySelectorAll('.tick').forEach(k => k.remove());
      let lastUnit = null;
      for (const b of beats) {
        const k = document.createElement('div'); k.className = 'tick' + (b.unit !== lastUnit ? ' u' : ''); lastUnit = b.unit;
        k.style.left = (100 * b.start / dur) + '%'; k.title = b.id; scrub.append(k);
      }
      sel.innerHTML = '<option value="">Jump to beat…</option>' + beats.map(b => `<option value="${esc(b.id)}">${esc(b.id)} ${esc(fmt(b.start))} ${esc(b.title || '')}</option>`).join('');
    };
    beatUi();
    const beatAt = t => beats.find(b => t >= b.start && t < b.end) || (t >= dur - 1e-6 ? beats[beats.length - 1] : null);
    let t = 0, playing = false, busy = false, want = null, hideTimer = 0;
    let abTick = null, abEnd = null, abClear = null;  // in-film A/B region circles (set up below, after play/seek exist)
    const capLift = () => { if (!capEl) return; const r = ovBox.getBoundingClientRect(), over = r.bottom - (innerHeight - (ui.classList.contains('hide') ? 0 : ui.offsetHeight));
      capEl.style.bottom = over > 0 ? `calc(3cqh + ${over}px)` : '3cqh'; };
    const hideUi = () => { if (!land()) return; ui.classList.add('hide'); document.body.classList.add('ml-uihide'); capLift(); };
    const show = () => { ui.classList.remove('hide'); document.body.classList.remove('ml-uihide'); capLift(); clearTimeout(hideTimer); if (playing && land()) hideTimer = setTimeout(hideUi, 2800); };
    const paint = () => {
      const p = 100 * t / dur; fill.style.width = p + '%'; knob.style.left = p + '%';
      $('ml-time').textContent = fmt(t) + ' / ' + fmt(dur); const b = beatAt(t);
      $('ml-beat').textContent = b ? b.id + '  ' + (b.title || '') : '';
      if (b && sel.value !== b.id && document.activeElement !== sel) sel.value = b.id;
      $('ml-play').innerHTML = playing ? '&#10074;&#10074; Pause' : '&#9654; Play';
      try { altTick(t); } catch (e) {}                // A/B circles follow every repaint, also when paused or scrubbing
      if (abTick) abTick();                          // in-film A/B region circles (ab_regions)
    };
    const draw = async (tt) => {                     // never overlap two renders; keep only the latest request
      want = tt; if (busy) return; busy = true;
      while (want !== null) { const x = want; want = null; await film.renderTime(x); if (review) museReview.update(x); }
      busy = false;
    };
    const setUrl = () => {
      const q = new URLSearchParams(location.search); const b = beatAt(t);
      q.set('t', b && Math.abs(b.start - t) < 0.05 ? b.id : t.toFixed(2));
      const ch = altChanged(); if (ch) q.set('alt', ch); else q.delete('alt');
      history.replaceState(null, '', '?' + q.toString());
    };
    // Play never waits on sound (generic): if the browser will not start or advance audio (no output device, blocked
    // AudioContext, no AudioWorklet), the picture plays on the wall clock, silently, with an honest tap-to-retry notice.
    // The clock is always anchored to performance.now(): wallT = film time at the anchor, wall0 = performance.now() then.
    // Sound, when it runs, drives the picture via audio.time(), but only while that clock keeps real time: if it stalls
    // or runs off-rate (seen live 04:51: a phone browser's audio clock ran ~1.5x with no audible output), the picture
    // falls back to the wall clock, 1:1 with real time, with the tap-to-retry notice.
    let wall0 = 0, wallT = 0, silent = false, tok = 0, starting = 0, rateA = null, lastT = 0, vmBusy = false;
    const SOUND_MSG = 'Sound couldn\u2019t start in this browser \u2014 playing without sound. Tap here to try sound again.';
    const anchor = x => { wallT = x; wall0 = performance.now(); rateA = null; };
    const goSilent = why => { if (silent) return; silent = true; try { audio.stop(); } catch (e) {} console.warn('muse live: playing without sound:', why);
      msg(SOUND_MSG, () => retrySound(), 'sound'); };
    const clock = () => {
      const now = performance.now(), el = (now - wall0) / 1000, w = Math.min(dur, wallT + el);
      if (silent) return (lastT = w);
      const a = audio.time();
      if (a <= wallT + 1e-3) { if (el > 1.0) { goSilent('audio clock not advancing'); return (lastT = w); } return (lastT = a); }
      if (!vmBusy) {                                  // rate check from the first moment the audio clock moved (any re-anchor resets it)
        if (!rateA) rateA = { a, now };
        else { const span = (now - rateA.now) / 1000;
          if (span > 2.0) { const r = (a - rateA.a) / span;
            // only a FAST clock is wrong: real sound cannot play faster than real time. A slow one (busy device)
            // is real sound running late, and the picture stays with the sound.
            if (r > 1.10) { const keep = lastT; goSilent('audio clock runs at ' + r.toFixed(2) + 'x real time'); anchor(keep); return (lastT = keep); } } }
      }
      return (lastT = a);
    };
    // audio.start calls run one at a time, in order; a start whose play/seek/pause is already stale is skipped,
    // and one that finishes after its moment passed is stopped, so no sound is ever left playing that nothing can stop
    let chain = Promise.resolve();
    const queueStart = (tt, my) => { const job = chain.then(() => my !== tok ? 'stale'
      // audio.start resolves false when the engine superseded it (it already stopped its own nodes)
      : audio.start(tt).then(ok => ok !== false, e => { console.warn('muse live: sound failed to start', e); return false; }));
      // the next start waits for this one, but never longer than its own time-out: a start stuck forever must not block retries
      chain = Promise.race([job.then(() => {}, () => {}), new Promise(r => setTimeout(r, 1600))]); return job; };
    const startSound = (tt, my) => new Promise(res => {
      let done = false; const to = setTimeout(() => { done = true; res(false); }, 1500);
      queueStart(tt, my).then(r => {
        clearTimeout(to);
        if (r === 'stale') { if (!done) { done = true; res(false); } return; }
        if (!done) { done = true; if (my !== tok && r) audio.stop(); res(my === tok && r); return; }
        // sound came up late (after the picture went silent, or after a newer start): it was scheduled from a stale
        // moment, so stop it; if the film is still playing, start sound again at the current moment under the newest token
        if (!r) return;                               // superseded late start: engine discarded it, current sound untouched
        try { audio.stop(); } catch (e) {}
        if (!playing) return;
        const cur = tok, x = clock();
        queueStart(x, cur).then(ok => { if (ok !== true) return; if (cur !== tok || !playing) { audio.stop(); return; }
          anchor(x); silent = false; msg('', null, 'sound'); });
      });
    });
    // retry from the notice: the picture keeps playing silently while sound tries again; one tap is enough
    const retrySound = () => {
      if (!playing) { msg('', null, 'sound'); return; }
      const my = ++tok; const x = clock(); msg('Trying sound\u2026', null, 'sound');
      startSound(x, my).then(ok => {
        if (my !== tok || !playing) { if (ok) audio.stop(); return; }
        if (!ok) { silent = false; goSilentNow(); return; }
        const w = clock();                            // picture moved on while sound started: bring sound to the picture
        if (w - x > 0.25) queueStart(w, my).then(ok2 => { if (my !== tok || !playing) { if (ok2 === true) audio.stop(); return; }
          if (ok2 === true) { anchor(w); silent = false; msg('', null, 'sound'); } else goSilentNow(); });
        else { anchor(x); silent = false; msg('', null, 'sound'); }
      });
    };
    const goSilentNow = () => { silent = false; goSilent('retry failed'); };
    // a sound file that timed out while loading (stalled download / slow decode) can still arrive later: the notice
    // updates, and if the film is playing with sound, sound restarts at the current moment so the new line is heard
    const sndNote = () => { const n = audio.missing.length;
      msg(n ? `${n} sound file${n > 1 ? 's' : ''} couldn\u2019t load \u2014 the film plays without ${n > 1 ? 'them' : 'it'}. Tap to reload.` : '',
        n ? () => location.reload() : null, 'sndload'); };
    audio.onlate = () => {
      if (!document.body.classList.contains('ml-loading')) sndNote();
      if (!playing || silent || starting || vmBusy) return;
      const x = clock(); silent = true; try { audio.stop(); } catch (e) {} anchor(x);   // picture on the wall clock while sound restarts
      retrySound();
    };
    const loop = async () => {
      if (!playing) return;
      t = clock(); paint(); altTick(t);
      if (altBusy) return;
      if (t >= dur - 1 / fps) { pause(); if (abEnd) abEnd(); return; }
      await draw(t); requestAnimationFrame(loop);
    };
    const play = async () => {
      if (playing || starting) return;                // a second tap while sound is starting does nothing
      if (abClear) abClear();
      if (t >= dur - 0.05) t = 0;
      const my = ++tok, from = t; silent = false; starting = my;
      $('ml-play').innerHTML = '&#8987; Starting';
      const ok = await startSound(from, my);
      if (starting === my) starting = 0;
      if (my !== tok) { paint(); return; }            // a newer play/pause/seek happened while sound was starting
      anchor(from); lastT = from; playing = true;
      if (!ok) goSilent('start failed or timed out');
      else msg('', null, 'sound');
      show(); paint(); loop();
    };
    const cancelStart = () => { if (!starting) return false; tok++; starting = 0; return true; };
    const pause = () => { if (cancelStart()) { audio.stop(); paint(); return; }
      if (!playing) return; t = clock(); tok++; audio.stop(); playing = false; paint(); show(); setUrl(); draw(t); };
    const seek = async (tt, keepPlaying = playing || !!starting) => {
      if (abClear) abClear();
      t = Math.max(0, Math.min(dur, tt));
      cancelStart();                                  // a seek during sound start restarts from the new moment
      if (playing) { tok++; audio.stop(); playing = false; }
      paint(); await draw(t); setUrl();
      if (keepPlaying) play();
    };
    const flash = () => { big.innerHTML = playing ? '&#9654;' : '&#10074;&#10074;'; big.classList.remove('flash'); void big.offsetWidth; big.classList.add('flash'); };
    const toggle = async () => { if (playing) pause(); else if (!starting) await play(); flash(); };
    const parseT = v => { if (v == null || v === '') return 0; const b = beats.find(x => x.id.toUpperCase() === String(v).toUpperCase()); return b ? b.start : (parseFloat(v) || 0); };
    $('ml-play').onclick = toggle;
    $('ml-prev').onclick = () => { const i = beats.indexOf(beatAt(t)); const b = beats[Math.max(0, (t - (beats[i] || {}).start > 1 ? i : i - 1))]; if (b) seek(b.start); };
    $('ml-next').onclick = () => { const i = beats.indexOf(beatAt(t)); const b = beats[i + 1]; if (b) seek(b.start); };
    // the list shows the beat on screen (not the "Jump to beat…" placeholder): a closed <select> fires `change` on every
    // arrow key, so after a reset to the placeholder each arrow press jumped to the first beat (live check 06:4x: the
    // film went back to B001 twice); now an arrow key moves one beat from the current one
    sel.onchange = () => { if (sel.value) seek(parseT(sel.value)); };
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
    scrub.addEventListener('pointerdown', e => { dragging = true; wasPlaying = playing || !!starting; if (cancelStart()) audio.stop(); if (playing) { tok++; audio.stop(); playing = false; } scrub.setPointerCapture(e.pointerId); t = fromX(e.clientX); paint(); draw(t); });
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
    // ---- A/B versions (generic; film.variants() lists groups on the viewer timeline). UI = one small circle per version
    // (A, B, C... in option order; the option label is the tooltip / screen-reader name), never over the picture
    // (placement: altPlace). Fork: CUE s before the fork the circles light up and the circle that plays if nobody taps
    // (the current pick = default unless chosen) carries a draining ring CUE->1; tap = that version from the fork.
    // Rejoin: for CUE s after the chosen version ends, the circles light up again with the watched ones ticked; tap
    // another = jump BACK s before the fork on it; no tap = the film just continues. Otherwise the circles of the nearest
    // group stay small and dim (tap = switch version at the same moment). Once every version was watched: press and hold
    // a circle = keep that version -> ?pick= in the URL (send the link to the editor). Switching rebuilds sound + timeline
    // in the page (no reload) and resumes at the right moment.
    const altC = $('ml-altc'), altSr = $('ml-altsr'), CUE = 5, BACK = 4, HOLD = 600, RING = 125.7;
    let altBusy = false, altKey = '', altSeen = {}, altSkipFork = {}, altClosed = {}, altKept = {}, altState = null, altWasOn = false;
    const groups = () => film.variants();
    const letter = i => i < 26 ? String.fromCharCode(65 + i) : String(i + 1);
    const optLabel = (G, id) => { const x = G.options.find(z => z.id === id); return x ? x.label : id; };
    const optLetter = (G, id) => letter(Math.max(0, G.options.findIndex(z => z.id === id)));
    function altChanged() { const c = film.choices(), d = {}; for (const G of groups()) if (c[G.id] !== (G.decided || G.default)) d[G.id] = c[G.id]; return MuseScene.formatAlt(d); }
    { const pk = MuseScene.parseAlt(new URLSearchParams(location.search).get('pick') || ''); for (const k in pk) altKept[k] = pk[k]; }
    const say = s => { altSr.textContent = ''; setTimeout(() => { altSr.textContent = s; }, 30); };
    const allSeen = G => G.options.every(x => altSeen[G.id] && altSeen[G.id].has(x.id));
    const altNear = tt => { let best = null, bd = 1e9;
      for (const G of groups()) { if (G.options.length < 2) continue;
        const d = tt < G.fork ? G.fork - tt : tt > G.rejoin ? tt - G.rejoin : 0; if (d < bd) { bd = d; best = G; } }
      return best; };
    // placement (generic): portrait = in the control row (right end, wraps to the next line when the row is full);
    // landscape = fixed bottom-right, in the right or bottom letterbox margin when one is wide enough, else "tight"
    // (28 px circles, 80 % opacity) inside the bottom 10 % corner; the landscape control row keeps room for it
    function altPlace() {
      if (!altC) return;
      const row = $('ml-row');
      if (!land()) {
        if (altC.parentNode !== row || altC.previousElementSibling !== $('ml-beat')) $('ml-beat').after(altC);
        altC.classList.remove('fx', 'tight', 'col'); altC.style.right = altC.style.bottom = ''; ui.style.paddingRight = ''; return;
      }
      if (altC.parentNode !== document.body) document.body.append(altC);
      altC.classList.add('fx');
      const on = altC.classList.contains('on'), r = ovBox.getBoundingClientRect(), W = innerWidth, H = innerHeight;
      const w = altC.offsetWidth || 84, h = 44, sideFree = W - r.right, botFree = H - r.bottom;
      const nC = altC.querySelectorAll('button.c').length || 2, rowW = nC * 44 + (altC.classList.contains('keep') ? 70 : 0);
      let right = 10, bottom = 4, tight = false, col = false;
      if (sideFree >= rowW + 8) right = Math.max(4, (sideFree - rowW) / 2);                 // a row in the right margin
      else if (sideFree >= 46) { col = true; right = Math.max(1, (sideFree - 44) / 2); bottom = 8; }  // a column in it
      else if (botFree >= h + 4) bottom = Math.max(2, (botFree - h) / 2);                  // a row in the bottom margin
      else { tight = true; bottom = Math.max(0, Math.min(4, H * 0.1 - h)); }               // small, bottom 10 % corner
      altC.classList.toggle('tight', tight); altC.classList.toggle('col', col);
      altC.style.right = `calc(${right}px + env(safe-area-inset-right))`; altC.style.bottom = `calc(${bottom}px + env(safe-area-inset-bottom))`;
      ui.style.paddingRight = !on ? '' : col ? (sideFree - right + 6) + 'px' : (tight || botFree < h + 4) ? (rowW + 16) + 'px' : '';  // controls never run under the circles
    }
    // keep = the editor's decision link (?pick=group:option); the circle gets a gold outline
    function altKeep(G, id) {
      altKept[G.id] = id;
      const q = new URLSearchParams(location.search), pk = MuseScene.parseAlt(q.get('pick') || ''); pk[G.id] = id;
      q.set('pick', MuseScene.formatAlt(pk)); history.replaceState(null, '', '?' + q.toString());
      try { navigator.vibrate && navigator.vibrate(30); } catch (e) {}
      say(`Kept version ${optLetter(G, id)} for ${G.forkBeat || G.id}. The page link now carries the pick.`);
      altKey = ''; if (id !== G.pick) altSwitch(G.id, id, null); else altTick(t);
    }
    function altTap(id, long) {
      const S = altState; if (!S || altBusy) return; const G = S.G;
      if (long) { if (allSeen(G)) altKeep(G, id); return; }
      if (S.mode === 'fork') { if (id === G.pick) { altClosed[G.id + '@f'] = true; altKey = ''; altTick(t); } else altSwitch(G.id, id, G.fork); return; }
      if (S.mode === 'rejoin') { if (id === G.pick) { altClosed[G.id + '@r'] = true; altKey = ''; altTick(t); }
        else altSwitch(G.id, id, Math.max(0, G.fork - BACK), true); return; }
      if (id !== G.pick) altSwitch(G.id, id, null);
    }
    function altPaint(G, mode, n, frac) {
      const showIt = !!G;
      altC.classList.toggle('on', showIt);
      if (!showIt) { altState = null; if (altWasOn) { altWasOn = false; altPlace(); } return; }
      altState = { G, mode };
      const seen = altSeen[G.id] || new Set(), keep = allSeen(G);
      const key = [G.id, mode, G.pick, [...seen].join('.'), altKept[G.id] || '', keep, G.options.length].join('|');
      if (key !== altKey) {
        const fresh = mode !== 'idle' && !altKey.startsWith(G.id + '|' + mode + '|'); altKey = key;
        altC.innerHTML = `<span class="ml-ak" aria-hidden="true">hold&nbsp;=&nbsp;keep</span>` + G.options.map((x, i) => {
          const L = letter(i), cls = ['c', x.id === G.pick ? 'cur' : '', seen.has(x.id) ? 'seen' : '', altKept[G.id] === x.id ? 'kept' : ''].join(' ');
          const nm = `Version ${L}: ${x.label}` + (x.id === G.pick ? ' (playing)' : '') + (seen.has(x.id) ? ', watched' : '') + (altKept[G.id] === x.id ? ', kept' : '');
          return `<button class="${cls}" data-o="${esc(x.id)}" title="${esc(x.label)}" aria-label="${esc(nm)}" aria-pressed="${x.id === G.pick}">` +
            `<svg viewBox="0 0 44 44" aria-hidden="true"><circle cx="22" cy="22" r="20"/></svg><span class="ml-ad" aria-hidden="true">${L}</span>` +
            `<span class="ml-an" aria-hidden="true"></span><span class="ml-as" aria-hidden="true">&#10003;</span></button>`; }).join('');
        altC.querySelectorAll('button.c').forEach(b => {
          let timer = 0, fired = false;
          const down = e => { fired = false; clearTimeout(timer); timer = setTimeout(() => { fired = true; altTap(b.dataset.o, true); }, HOLD); };
          const up = () => clearTimeout(timer);
          b.addEventListener('pointerdown', down); b.addEventListener('pointerup', up); b.addEventListener('pointerleave', up); b.addEventListener('pointercancel', up);
          b.addEventListener('contextmenu', e => e.preventDefault());
          b.addEventListener('click', e => { e.stopPropagation(); if (fired) { fired = false; return; } altTap(b.dataset.o, false); });
        });
        altC.classList.toggle('keep', keep && mode !== 'fork');
        altC.classList.toggle('idle', mode === 'idle'); altC.classList.toggle('cue', mode !== 'idle');
        if (fresh) { altC.classList.remove('go'); void altC.offsetWidth; altC.classList.add('go');
          say(mode === 'fork' ? `${G.options.length} versions of ${G.forkBeat || G.id} coming. Tap a circle to choose; no tap plays ${optLetter(G, G.pick)}.`
            : `Version ${optLetter(G, G.pick)} finished. Tap another circle to watch it from a bit before.`); }
        altWasOn = true; altPlace();
      }
      // landscape: the idle circles hide with the controls; a cue always shows (it is small and in the corner)
      altC.classList.toggle('hid', land() && mode === 'idle' && ui.classList.contains('hide'));
      if (mode !== 'idle') { const cur = altC.querySelector('button.cur');
        if (cur) { cur.querySelector('.ml-an').textContent = n; cur.querySelector('circle').style.strokeDashoffset = (RING * (1 - frac)).toFixed(1); } }
    }
    // switch group g to option id; resume at viewer time `at` (null = same scene moment, or the fork if inside the group)
    async function altSwitch(g, id, at, skipFork) {
      if (altBusy) return; altBusy = true;
      const was = playing || !!starting, G0 = groups().find(x => x.id === g), tb = film.toBase(t), inG = G0 && t >= G0.fork && t < G0.rejoin;
      if (playing) { tok++; audio.stop(); playing = false; } cancelStart();
      say('Loading version ' + optLetter(G0, id));
      try {
        const c = film.choices(); c[g] = id; spec = film.setChoices(c); dur = durOf(spec);
        beats = (spec.beats || []).filter(b => 'start' in b && 'end' in b && b.start < dur);
        beatUi(); reviewInit(); await audio.setSpec(playSpec());
        const G = groups().find(x => x.id === g);
        t = at != null ? at : inG ? G.fork : film.toViewer(tb); t = Math.max(0, Math.min(dur, t));
        if (skipFork) altSkipFork[g] = true;
      } catch (e) { console.warn('muse live: A/B switch failed', e); msg('Could not load that version', null, 'alt'); setTimeout(() => msg('', null, 'alt'), 5000); altBusy = false; return; }
      altBusy = false; altKey = ''; paint(); setUrl(); await draw(t);
      if (was) play();
    }
    function altTick(tt) {
      if (altBusy || !altC) return;
      let G = null, mode = 'idle', n = 0, frac = 0;
      for (const g of groups()) {
        if (g.options.length < 2) continue;
        if (tt >= g.fork - CUE && tt < g.fork && !altSkipFork[g.id] && !altClosed[g.id + '@f']) {
          G = g; mode = 'fork'; n = Math.max(1, Math.ceil(g.fork - tt)); frac = Math.max(0, Math.min(1, (g.fork - tt) / CUE)); break; }
        if (tt >= g.rejoin && tt < g.rejoin + CUE && !altClosed[g.id + '@r']) {
          (altSeen[g.id] = altSeen[g.id] || new Set()).add(g.pick);
          G = g; mode = 'rejoin'; n = Math.max(1, Math.ceil(g.rejoin + CUE - tt)); frac = Math.max(0, Math.min(1, (g.rejoin + CUE - tt) / CUE)); break; }
        if (tt >= g.rejoin + CUE || tt < g.fork - CUE - 1) { if (altSkipFork[g.id] && tt >= g.rejoin + CUE) altSkipFork[g.id] = false;
          delete altClosed[g.id + '@f']; delete altClosed[g.id + '@r']; }
      }
      altPaint(G || altNear(tt), G ? mode : 'idle', n, frac);
    }
    altC.addEventListener('click', e => e.stopPropagation());
    altC.addEventListener('pointerdown', e => e.stopPropagation());
    altTick(t);
    window.museLive.alt = { groups, choices: () => film.choices(), set: altSwitch, tick: altTick, show: tt => { altKey = ''; altTick(tt); },
      tap: (id, long) => altTap(id, long), state: () => altState && { group: altState.G.id, mode: altState.mode, key: altKey } };
    // ---- voice-mode controls (loading page radio pair + paused-controls button); labels come from the scene JSON
    const VM = audio.modes, vmKeys = VM && audio.voice ? Object.keys(VM.modes) : [];
    const vmLabel = k => (VM.modes[k] && VM.modes[k].label) || k;
    const vmNote = () => { const n = audio.fallback.length, s0 = audio.silent.length;
      return (n ? `${n} line${n > 1 ? 's' : ''} not in this voice yet: the other voice fills in.` : '') + (s0 ? ` ${s0} line${s0 > 1 ? 's' : ''} have no take.` : ''); };
    const vmPaint = () => {
      const box = $('ml-vm'); if (box && vmKeys.length > 1) { box.classList.add('on');
        box.querySelector('.opts').innerHTML = vmKeys.map(k => `<button role="radio" data-vm="${esc(k)}" aria-checked="${k === audio.voice}">${esc(vmLabel(k))}</button>`).join('');
        box.querySelector('.note').textContent = vmNote();
        box.querySelectorAll('button').forEach(b => b.onclick = () => setVoice(b.dataset.vm)); }
      const vb = $('ml-voice'); if (vmKeys.length > 1) { vb.classList.add('on'); vb.textContent = '\u{1F5E3}\uFE0F ' + vmLabel(audio.voice); vb.title = 'Voice: tap to switch'; }
    };
    vmBusy = false;
    const setVoice = async (k) => {
      if (vmBusy || !vmKeys.includes(k) || k === audio.voice) return; vmBusy = true;
      const vb = $('ml-voice'); vb.textContent = '\u23F3 ' + vmLabel(k);
      try { await audio.setVoice(k); } catch (e) { msg('Could not load that voice', null, 'voice'); }
      film.setVoice(audio.voice);
      if (!playing) await draw(t);
      vmBusy = false; rateA = null; vmPaint();
      const q = new URLSearchParams(location.search); q.set('voice', audio.voice); history.replaceState(null, '', '?' + q.toString());
    };
    $('ml-voice').onclick = () => { if (vmKeys.length > 1) setVoice(vmKeys[(vmKeys.indexOf(audio.voice) + 1) % vmKeys.length]); };
    vmPaint();
    window.museLive.voice = () => audio.voice; window.museLive.setVoice = setVoice;
    // ---- A/B regions in the film (generic; Hadi 2026-12-19 23:08/23:11). film.ab.regions come from the scene's
    // "ab_regions" (a whole scene, or a whole unit when the change spans scenes). lead_s (5 s) before a region three
    // circles appear in the bottom-right corner of the picture: a countdown (5 4 3 2 1), A and B. No tap = A (the main
    // film). Tapping B (or A) before the region starts picks the version that plays. For lead_s after the region ends
    // the circles come back with a new countdown: tapping the version that did NOT play jumps back to lead_s before
    // the region and plays it; otherwise the film just continues. A region that ends where the film ends gets its
    // after-countdown on the wall clock while the last frame holds. Keys: a / b during a countdown.
    const abAll = () => (film.ab && film.ab.regions || []).filter(r => r.start < dur);   // viewer times (variants may shift them)
    let AB = abAll();
    const abSt = document.createElement('style'); abSt.textContent = `
      #ml-ab{position:absolute;right:2.2%;bottom:3cqh;display:none;gap:1.1cqh;align-items:center;pointer-events:auto;z-index:6;
        font:700 1px/1 Georgia,'Times New Roman',serif;-webkit-tap-highlight-color:transparent;user-select:none}
      #ml-ab.on{display:flex}
      #ml-ab .c{position:relative;width:var(--d);height:var(--d);border-radius:50%;display:flex;align-items:center;justify-content:center;
        font-size:calc(var(--d)*.5);box-sizing:border-box;border:calc(var(--d)*.07) solid #c8a46a;background:#f1ead8;color:#20483f;
        box-shadow:0 calc(var(--d)*.05) calc(var(--d)*.14) rgba(0,0,0,.45);padding:0;margin:0;cursor:pointer;touch-action:manipulation}
      #ml-ab .c[aria-pressed="true"]{background:#20483f;color:#f1ead8;border-color:#e8cf98}
      #ml-ab .t{cursor:default;background:rgba(14,20,18,.78);color:#f1ead8;border-color:rgba(200,164,106,.55)}
      #ml-ab .t svg{position:absolute;inset:calc(var(--d)*-.07);width:calc(100% + var(--d)*.14);height:calc(100% + var(--d)*.14);transform:rotate(-90deg)}
      #ml-ab .t circle{fill:none;stroke:#e8cf98;stroke-linecap:round}
      #ml-ab .t b{position:relative;font-size:calc(var(--d)*.52)}`;
    document.head.append(abSt);
    const abBox = document.createElement('div'); abBox.id = 'ml-ab'; abBox.setAttribute('role', 'group'); abBox.setAttribute('aria-label', 'A/B test');
    abBox.innerHTML = `<div class="c t" aria-live="off"><svg viewBox="0 0 100 100"><circle cx="50" cy="50" r="46" stroke-width="7"/></svg><b>5</b></div>`
      + `<button class="c" data-v="A" aria-label="Watch version A">A</button><button class="c" data-v="B" aria-label="Watch version B">B</button>`;
    ovBox.append(abBox);
    const ring = abBox.querySelector('.t circle'), num = abBox.querySelector('.t b'), RL = 2 * Math.PI * 46;
    ring.style.strokeDasharray = RL.toFixed(2);
    let abEndW = null, abEndTimer = 0;                // {r, t0}: after-countdown on the wall clock at the film's end
    const abWin = tt => {
      AB = abAll();
      if (abEndW) { const left = abEndW.r.lead - (performance.now() - abEndW.t0) / 1000; return left > 0 ? { r: abEndW.r, phase: 'post', left } : null; }
      for (const r of AB) {
        // a region starting less than lead_s into the film has no lead-in: its countdown runs over the film's first
        // lead_s (from the first frame, also while paused there); a pick switches the version at once
        const preEnd = r.start < r.lead ? Math.min(r.lead, r.end) : r.start;
        if (tt >= r.start - r.lead && tt < preEnd) return { r, phase: 'pre', left: preEnd - tt };
        if (tt >= r.end && tt < r.end + r.lead && r.end < dur - 1 / fps) return { r, phase: 'post', left: r.end + r.lead - tt };
      }
      return null;
    };
    let abCur = null;
    abTick = () => {
      const w = abWin(t); abCur = w;
      abBox.classList.toggle('on', !!w);
      if (!w) { if (abEndW) { abEndW = null; clearInterval(abEndTimer); } return; }
      const r = ovBox.getBoundingClientRect(), d = Math.max(44, Math.round(r.height * 0.095));
      abBox.style.setProperty('--d', d + 'px');
      const over = r.bottom - (innerHeight - (ui.classList.contains('hide') ? 0 : ui.offsetHeight));
      const alt = document.getElementById('ml-altc'), altUp = alt && alt.classList.contains('on') && alt.classList.contains('fx') ? alt.offsetHeight + 8 : 0;   // stay above the variants circles
      abBox.style.bottom = (over > 0 || altUp) ? `calc(3cqh + ${Math.max(0, over) + altUp}px)` : '3cqh';
      num.textContent = String(Math.max(1, Math.ceil(w.left - 1e-6)));
      ring.style.strokeDashoffset = (RL * (1 - Math.max(0, Math.min(1, w.left / w.r.lead)))).toFixed(2);
      const side = film.ab.get(w.r.id);
      for (const b of abBox.querySelectorAll('button')) b.setAttribute('aria-pressed', String(b.dataset.v === side));
      abBox.dataset.phase = w.phase; abBox.dataset.region = w.r.id;
    };
    const abPick = v => {
      const w = abCur || abWin(t); if (!w) return;
      const was = film.ab.get(w.r.id); film.ab.set(w.r.id, v);
      if (w.phase === 'pre') { abTick(); draw(t); return; }
      if (v === was) return;                          // after the region: the version just watched = keep going
      if (abEndW) { abEndW = null; clearInterval(abEndTimer); }
      seek(Math.max(0, w.r.start - w.r.lead), true);  // the other version: back to lead_s before the region, play
    };
    for (const b of abBox.querySelectorAll('button')) {
      b.addEventListener('click', e => { e.stopPropagation(); abPick(b.dataset.v); show(); });
      b.addEventListener('pointerdown', e => e.stopPropagation());
    }
    abEnd = () => {                                   // film reached its end: a region ending here gets its after-countdown
      const r = AB.find(x => x.end >= dur - 1 / fps); if (!r) return;
      abEndW = { r, t0: performance.now() }; clearInterval(abEndTimer);
      abEndTimer = setInterval(() => { abTick(); if (!abEndW) clearInterval(abEndTimer); }, 100); abTick();
    };
    abClear = () => { if (abEndW) { abEndW = null; clearInterval(abEndTimer); } };
    addEventListener('keydown', e => { if (e.target.tagName === 'SELECT' || !abCur) return;
      if (e.key === 'a' || e.key === 'A') { e.stopImmediatePropagation(); abPick('A'); } else if (e.key === 'b' || e.key === 'B') { e.stopImmediatePropagation(); abPick('B'); } }, true);
    window.museLive.ab = { regions: AB, get: id => film.ab.get(id), pick: abPick, state: () => abCur && { region: abCur.r.id, phase: abCur.phase, left: +abCur.left.toFixed(2), side: film.ab.get(abCur.r.id) } };
    window.museLive.seek = seek; window.museLive.play = play; window.museLive.pause = pause; window.museLive.time = () => t; window.museLive.clock = () => playing ? clock() : t;
    t = parseT(o.t); await draw(t); paint();
    // loading done: the page stays (cards readable) with a big Play button. Nothing plays until it is tapped.
    // ?log=0 skips the page (old behaviour: paused player at once). museLive.dismiss() closes it without playing.
    const finish = () => { const L = $('ml-load'); if (!L) return; L.remove(); document.body.classList.remove('ml-loading'); mountBadge(); ui.classList.remove('hide'); show(); fit();
      if (!playing && !starting) draw(t);              // paint the paused frame again once the loading page is gone and the stage is fitted
      if (wantFs()) showHint();
      const few = l => l.slice(0, 3).join(', ') + (l.length > 3 ? ', …' : '');
      if (audio.missing.length) sndNote();
      if (notLoaded.length) msg(`${notLoaded.length} picture(s) couldn't load (network) \u2014 tap to reload` + (missing.length ? ` \u00B7 ${missing.length} missing on GitHub` : ''), () => location.reload());
      else if (missing.length) msg(`${missing.length} picture(s) missing on GitHub: shown as gaps (${few(missing)})`); };
    window.museLive.dismiss = finish;
    const skip = new URLSearchParams(location.search).get('log') === '0';
    if (skip) finish();
    else {
      prog(0, 1, 1, ''); $('ml-load').classList.add('ready'); $('ml-load-t').textContent = '';
      const go = $('ml-go'); go.focus({ preventScroll: true });
      go.onclick = async () => { if (touch && land()) enterFs(); finish(); await play(); flash(); };
    }
    window.museLive.ready = true; window.museLive.waitingForPlay = !skip;
  }
  window.MuseLive = { start, captions };
})();
