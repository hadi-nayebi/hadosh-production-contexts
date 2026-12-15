/* Adapter for the Section Zero launcher (hadi-nayebi.github.io/section-zero/?branch=quadrillions/claude-scale&scene=quadrillion.json).
   The launcher calls MuseLive.start({spec, sceneUrl, title, version, t, badge}). The scene file here only names this branch's
   video JSON; this adapter loads the branch's own engine (engine/*.js) from the same commit and starts its player on that
   video, so the film plays from exactly the JSON and assets on the branch. It knows no film. */
'use strict';
window.MuseLive = {
  async start(o) {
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
