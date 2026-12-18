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
      '#wv video{width:100%;max-width:calc((100vh - 140px)*16/9);aspect-ratio:16/9;background:#000;display:block}' +
      '#wv p{margin:10px 14px 0;max-width:900px;color:#b7ad9c;font-size:13px;text-align:center}#wv a{color:#e9b35f}';
    document.head.append(st);
    const d = document.createElement('div'); d.id = 'wv';
    d.innerHTML = '<h1>' + esc(o.spec.title) + '</h1>' +
      '<video controls playsinline preload="metadata"' + (w.poster ? ' poster="' + esc(at(w.poster)) + '"' : '') + '>' +
      '<source src="' + esc(at(w.src)) + '" type="video/mp4"></video>' +
      '<p>' + esc(w.label || '') + (m[2] ? ' · branch ' + esc(m[1]) + ' @ ' + esc(m[2].slice(0, 7)) : '') +
      ' · <a href="' + esc(live.href) + '">open the live compiler</a></p>';
    document.body.append(d);
    // the launcher's version line names Section Zero's own numbering, so it is kept out of view here too
    const holder = document.createElement('div'); holder.id = 'ml-badge'; holder.style.display = 'none'; if (o.badge) holder.append(o.badge); document.body.append(holder);
    const keep = () => { if (document.title !== o.spec.title) document.title = o.spec.title; };
    keep(); new MutationObserver(keep).observe(document.querySelector('title') || document.head, {childList: true, subtree: true, characterData: true});
    const v = d.querySelector('video'); const t = parseFloat(o.t); if (t > 0) v.addEventListener('loadedmetadata', () => { v.currentTime = t; }, {once: true});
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
