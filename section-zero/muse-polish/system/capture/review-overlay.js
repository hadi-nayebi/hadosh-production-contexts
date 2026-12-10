/* Muse review overlay (generic, video-agnostic).
 * The burned-in "review copy / dailies" layer: a small header strip (version, section, current beat,
 * running timecode, BEFORE/AFTER label) and subtitles at the bottom. It is NOT part of any scene:
 * the player never loads it on its own; only review renders (capture/review.py) or a live preview
 * opened with ?review=1 add it. Final renders are therefore clean by construction.
 *
 * window.museReview.init(data)  data = {
 *   header: {title, version, section, label?},   // plain strings
 *   fps, beats: [{id, title, start, end}],        // scene seconds
 *   captions: [{start, end, lines: [str, str?]}]  // scene seconds, max 2 lines (subtitling convention)
 * }
 * window.museReview.update(t)   // call after each renderTime(t)
 * window.museReview.init(data, box?)  box = element covering exactly the video frame (default: whole page).
 * Sized in container units of that box (cqh = 1% of the FRAME height), so it scales with the picture, not the
 * screen, and stays small: subtitles ~3.3% of frame height, header ~1.8% (auxiliary, like dailies burn-ins).
 */
(() => {
  'use strict';
  let D = null, root, hdrL, hdrR, cap, lab;
  const tc = (t, fps) => {
    const f = Math.max(0, Math.round(t * fps)), F = f % fps, s = Math.floor(f / fps);
    const p = n => String(n).padStart(2, '0');
    return `${p(Math.floor(s / 3600))}:${p(Math.floor(s / 60) % 60)}:${p(s % 60)}:${p(F)}`;
  };
  const el = (css, parent) => { const e = document.createElement('div'); e.style.cssText = css; parent.append(e); return e; };
  function init(data, box) {
    D = data;
    if (root) root.remove();
    root = el((box ? 'position:absolute;' : 'position:fixed;') + 'inset:0;container-type:size;pointer-events:none;z-index:2147483647;font-family:"Noto Sans",system-ui,sans-serif;color:#fff', box || document.body);
    const bar = el('position:absolute;left:0;right:0;top:0;display:flex;flex-wrap:wrap;justify-content:space-between;align-items:baseline;column-gap:1.2cqh;' +
      'padding:0.35cqh 1cqh;background:rgba(0,0,0,.5);font-size:1.8cqh;line-height:1.3;opacity:.9', root);
    // two lines that never overflow: what (file | version | section) wraps; where (beat + timecode) keeps its own line
    hdrL = el('flex:1 1 60%;min-width:0;overflow-wrap:anywhere', bar);
    hdrR = el('font-variant-numeric:tabular-nums;flex:0 1 auto;margin-left:auto;text-align:right;overflow-wrap:anywhere', bar);
    lab = el('position:absolute;top:6cqh;left:1cqh;padding:0.25cqh 0.8cqh;font-weight:800;font-size:2.2cqh;letter-spacing:.08em;border-radius:.5cqh;display:none', root);
    if (data.header.label) {
      lab.textContent = data.header.label; lab.style.display = 'block';
      lab.style.background = /before/i.test(data.header.label) ? 'rgba(170,40,40,.85)' : 'rgba(30,120,60,.85)';
    }
    cap = el('position:absolute;left:50%;bottom:3cqh;transform:translateX(-50%);max-width:80cqw;width:max-content;text-align:center;' +
      'background:rgba(0,0,0,.55);padding:0.3cqh 1cqh;border-radius:.6cqh;font-size:3.3cqh;line-height:1.3;font-weight:500;white-space:normal;display:none', root);
  }
  function update(t) {
    if (!D) return;
    const b = D.beats.find(x => t >= x.start && t < x.end) || D.beats[D.beats.length - 1];
    const h = D.header;
    hdrL.textContent = `${h.title}  |  ${h.version}  |  ${h.section}`;
    hdrR.textContent = `${b ? b.id + ' ' + b.title : ''}   ${tc(t, D.fps)}`;
    const c = D.captions.find(x => t >= x.start && t < x.end);
    if (c) { cap.innerHTML = c.lines.map(s => s.replace(/[&<>]/g, m => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[m]))).join('<br>'); cap.style.display = 'block'; }
    else cap.style.display = 'none';
  }
  window.museReview = { init: (d, b) => { init(d, b); return root; }, update, tc };
})();
