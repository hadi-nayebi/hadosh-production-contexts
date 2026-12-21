// Loader-path smoke test (generic): runs the scene through player.js the way BOTH real entry points do.
//   live.js (the launcher Hadi opens): spec0 = resolveIncludes(raw); ...; load(blob of JSON(spec0)) -> resolveIncludes again
//   player.html: load(url) -> resolveIncludes once
// So every resolve step must be idempotent. Why (E13 2026-12-20 21:00): live 37bc648 passed a single-resolve test but the
// live page threw "node recap-green-canoe has both object_id and asset" because live.js resolves twice.
// Usage: node double_load.js <player.js> <root scene json>   (fragments read relative to the root file)
// Prints "OK double-load: ..." and exits 0, or "FAIL <pass>: <error>" and exits 1.
const fs = require('fs'), path = require('path');
const [playerJs, rootFile] = process.argv.slice(2);
if (!playerJs || !rootFile) { console.log('usage: node double_load.js <player.js> <root.json>'); process.exit(2); }
global.window = global;
global.location = { href: 'https://local.test/scenes/' + path.basename(rootFile) };
global.document = { createElement: () => ({ style: {} }), createElementNS: () => ({ style: {}, setAttribute() {}, append() {} }),
  body: { append() {} }, head: { append() {} } };
eval(fs.readFileSync(playerJs, 'utf8'));
const MS = window.MuseScene;
const dir = path.dirname(path.resolve(rootFile));
const get = async u => {
  const rel = decodeURIComponent(new URL(u).pathname).replace(/^\/scenes\//, '');
  return JSON.parse(fs.readFileSync(path.join(dir, rel), 'utf8'));
};
(async () => {
  let step = 'pass 1 (live.js resolveIncludes)';
  try {
    const raw = JSON.parse(fs.readFileSync(rootFile, 'utf8'));
    const s1 = await MS.resolveIncludes(raw, location.href, get);
    step = 'pass 2 (load() on the resolved JSON, as live.js hands it over)';
    const s2 = await MS.resolveIncludes(JSON.parse(JSON.stringify(s1)), location.href, get);
    step = 'compare';
    const a = JSON.stringify(s1), b = JSON.stringify(s2);
    if (a !== b) throw Error('second resolve changed the scene (' + a.length + ' vs ' + b.length + ' chars): a resolve step is not idempotent');
    const un = []; (function w(v) { if (Array.isArray(v)) return v.forEach(w); if (!v || typeof v !== 'object') return;
      if (typeof v.object_id === 'string' && typeof v.asset !== 'string') un.push(v.id || v.object_id);
      for (const [k, x] of Object.entries(v)) if (k !== 'assets' && k !== 'objects') w(x); })(s2);
    if (un.length) throw Error(un.length + ' object_id node(s) left without an asset (player has no object resolver?): ' + un.slice(0, 5).join(', '));
    console.log('OK double-load: ' + (s1.assets ? Object.keys(s1.assets).length : 0) + ' assets, resolve x2 identical');
  } catch (e) { console.log('FAIL ' + step + ': ' + e.message); process.exit(1); }
})();
