#!/usr/bin/env node
// Picture audit (STANDARDS R2), video-agnostic. Samples the film every --step seconds through
// window.film.audit(t), which measures what is actually drawn, and checks the thresholds in
// video.json "standards":
//   text size per tier (T1-T3) on effective size, title-safe containment (T5), text overlap and
//   line-like nodes crossing text and particles on its glyphs (I3, standards.particles), stroke floor and primary/secondary minimums (L1-L3).
// Text with role "texture" is exempt from size and safe-area checks. Only moments where a text is
// at least `readableOpacity` visible are checked.
//
// With --contrast it also measures T6 on every readable text (two extra frame draws per sample, STANDARDS R5):
// the figure against the background as seen (with the node's legibility shadow) is checked; the bare figure is
// reported beside it. --contrast-log file.json writes every measurement (id, t, contrast, bare).
//
// With a video.json standards "hero" block it also checks I13 on every drawn hero (dot nodes with role "hero", swarm heroes):
// core radius and amber-field diameter, the field as drawn (glowAlpha × the node's opacity). The field minimum applies to the
// settled hero (opacity ≥ standards.hero.settledOpacity); a draw while the hero fades in or out is logged as fading, and a
// hero held below settled opacity for longer than standards.hero.fadeMax seconds fails. --hero-log file.json writes every measurement.
//
// With a video.json standards "symbol" block it also checks I9 on every image node marked `symbol`: the subject's alpha box
// (alpha > symbol.alpha) as drawn, in effective frame units, on its longer side, at least symbol.min while its line is spoken
// (`symbol.during`; the whole time it is drawn if none) and it is at least `readableOpacity` visible; and, with
// symbol.visibleMin, that share of its subject's mask is not hidden by nodes drawn over it (light layers excepted). --symbol-log file.json
// writes every measurement.
//
//   node tools/audit.mjs [--from s] [--to s] [--step 0.2] [--contrast] [--json report.json] [--hero-log h.json]
// Exit code 1 if anything fails.
import {chromium} from 'playwright';
import {createServer} from 'node:http';
import {readFile, writeFile} from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath} from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const args = process.argv.slice(2), opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const types = {'.html': 'text/html', '.json': 'application/json', '.wav': 'audio/wav', '.otf': 'font/otf', '.ttf': 'font/ttf', '.png': 'image/png', '.jpg': 'image/jpeg', '.svg': 'image/svg+xml', '.webp': 'image/webp'};
const server = createServer(async (req, res) => {
  try { const p = path.join(root, decodeURIComponent(new URL(req.url, 'http://x').pathname)); if (!p.startsWith(root)) throw 0; const body = await readFile(p);
    res.writeHead(200, {'content-type': types[path.extname(p)] || 'application/octet-stream'}); res.end(req.method === 'HEAD' ? undefined : body); }
  catch { res.writeHead(404); res.end(); }
}).listen(0, '127.0.0.1');
await new Promise(r => server.once('listening', r));
const browser = await chromium.launch({executablePath: process.env.CHROME || '/usr/bin/google-chrome', args: ['--force-color-profile=srgb', '--js-flags=--max-old-space-size=8192']});
const page = await browser.newPage({viewport: {width: 640, height: 360}});
page.on('pageerror', e => console.error('page error:', e.message));
await page.goto(`http://127.0.0.1:${server.address().port}/index.html?render${opt('--video') ? '&video=' + encodeURIComponent(opt('--video')) : ''}`);
await page.waitForFunction(() => window.film?.ready || window.filmError, null, {timeout: 600000});
const err = await page.evaluate(() => window.filmError); if (err) { console.error(err); process.exit(1); }
const {duration, S} = await page.evaluate(() => ({duration: window.film.duration, S: window.film.standards}));
if (!S) { console.error('video.json has no "standards" block'); process.exit(1); }
const from = +opt('--from', 0), to = +opt('--to', duration), step = +opt('--step', 0.2);

const fails = new Map(); // key -> {rule, id, msg, t0, t1, worst}
const add = (rule, id, t, msg, val) => { const k = rule + '|' + id; const f = fails.get(k);
  if (f && t - f.t1 <= step * 1.5) { f.t1 = t; if (val != null && (f.worst == null || val < f.worst)) { f.worst = val; f.msg = msg; } }
  else if (!f) fails.set(k, {rule, id, msg, t0: t, t1: t, worst: val}); else { fails.set(k + '|' + t, {rule, id, msg, t0: t, t1: t, worst: val}); } };
const [sx0, sy0, sx1, sy1] = S.titleSafe;
let samples = 0;
let dissolveSkips = 0;
const CONTRAST = args.includes('--contrast'), C = S.contrast, clog = [];
if (CONTRAST && !C) { console.error('video.json standards has no "contrast" block'); process.exit(1); }
const SYM = S.symbol || null, slog = []; let symSamples = 0;
const HERO = S.hero || null, hlog = [], heroFade = new Map(); let heroSamples = 0, heroFading = 0;
// A fade is an entrance or exit, not a look: a hero held under settled opacity longer than fadeMax fails I13.
function checkHeroFade(id, r) { const d = r.last - r.first + step; if (d > HERO.fadeMax + 1e-6) add(HERO.rule, id, r.first, `hero below settled opacity for ${d.toFixed(2)} s (${r.first.toFixed(2)}–${(r.last + step).toFixed(2)} s), maximum ${HERO.fadeMax} s`, -d); }
for (let t = from; t < to; t += step) {
  const a = await page.evaluate(([t, c]) => window.film.audit(t, {contrast: c}), [t, CONTRAST]); samples++;
  const readable = a.texts.filter(x => x.role !== 'texture' && x.opacity >= S.readableOpacity && x.chars > 0);
  for (const x of readable) {
    const tier = x.tier || S.defaultTier, R = S.text[tier];
    if (R && x.size < R.min - 1e-6) add(R.rule, x.id, t, `${tier} text at ${x.size.toFixed(1)} u, minimum ${R.min} u`, x.size);
    if (R?.max && x.size > R.max + 1e-6) add(R.rule, x.id, t, `${tier} text at ${x.size.toFixed(1)} u, maximum ${R.max} u`, -x.size);
    const [x0, y0, x1, y1] = x.box;
    if (x0 < sx0 || y0 < sy0 || x1 > sx1 || y1 > sy1) add('T5', x.id, t, `outside title-safe: box ${x.box.map(v => v.toFixed(0)).join(',')}`, null);
    if (CONTRAST && x.contrastSkip && x.opacity >= C.opacity) clog.push({id: x.id, t: +t.toFixed(2), skip: x.contrastSkip});
    if (CONTRAST && x.contrast != null && x.opacity >= C.opacity) { const min = C.titleTiers.includes(tier) ? C.minTitle : C.min; clog.push({id: x.id, t: +t.toFixed(2), contrast: +x.contrast.toFixed(2), bare: +x.contrastBare.toFixed(2), min});
      if (x.contrast < min - 1e-6) add(C.rule, x.id, t, `contrast ${x.contrast.toFixed(2)}:1 as seen (bare ${x.contrastBare.toFixed(2)}:1), minimum ${min}:1`, x.contrast); }
    if (x.dissolving && x.lineCover > S.lineCoverMax) dissolveSkips++;   // the word is coming apart into its own particles (STANDARDS I3): not readable text any more
    else if (x.lineCover > S.lineCoverMax) add('I3', x.id, t, `line-like nodes cover ${(x.lineCover * 100).toFixed(1)}% of the text box`, -x.lineCover);
    if (x.dissolving && x.particleContact > (S.particles?.contactMax ?? 1)) dissolveSkips++;
    else if (S.particles && x.particleContact > S.particles.contactMax) add('I3', x.id, t, `particles on the glyphs: ${x.particleContact} px at (${x.particleAt.map(v => v.toFixed(0)).join(', ')}) u`, -x.particleContact);
  }
  for (let i = 0; i < readable.length; i++) for (let j = i + 1; j < readable.length; j++) { const A = readable[i].box, B = readable[j].box;
    const ox = Math.min(A[2], B[2]) - Math.max(A[0], B[0]), oy = Math.min(A[3], B[3]) - Math.max(A[1], B[1]);
    if (ox > 0 && oy > 0 && readable[i].id !== readable[j].id) add('I3', readable[i].id + '×' + readable[j].id, t, `readable texts overlap (${ox.toFixed(0)}×${oy.toFixed(0)} u)`, null); }
  // I13: the hero's core radius and its amber field (the disc where its glow is at least `fieldAlpha` opaque), effective units.
  // The glow profile is the compiler's glow sprite: alpha 1 at the centre, 0.35 at 0.35 r, 0 at r (linear between).
  // The field is measured as drawn: the renderer lays the glow down at glowAlpha × the node's opacity (s-codex-039).
  if (HERO) for (const h of a.heroes || []) { if (h.opacity < S.readableOpacity) continue; heroSamples++;
    const drawn = h.glowAlpha * h.opacity, fa = HERO.fieldAlpha / drawn, x = fa >= 1 ? 0 : fa >= .35 ? .35 * (1 - fa) / .65 : .35 + .65 * (1 - fa / .35), field = 2 * Math.max(h.core, x * h.glow);
    const fading = h.opacity < HERO.settledOpacity - 1e-6;
    hlog.push({id: h.id, t: +t.toFixed(2), core: +h.core.toFixed(2), field: +field.toFixed(1), opacity: +h.opacity.toFixed(3), fading, at: h.at.map(v => +v.toFixed(1)), moment: h.moment});
    if (fading) { heroFading++; const r = heroFade.get(h.id); if (r && t - r.last <= step * 1.5 + 1e-6) r.last = t; else { if (r) checkHeroFade(h.id, r); heroFade.set(h.id, {first: t, last: t}); } }
    else if (heroFade.has(h.id)) { checkHeroFade(h.id, heroFade.get(h.id)); heroFade.delete(h.id); }
    if (h.core < HERO.coreMin - .01) add(HERO.rule, h.id, t, `hero core radius ${h.core.toFixed(2)} u, minimum ${HERO.coreMin} u`, h.core);
    if (!h.moment && h.core > HERO.coreMax + .01) add(HERO.rule, h.id, t, `hero core radius ${h.core.toFixed(2)} u, maximum ${HERO.coreMax} u (outside a declared heroMoment)`, -h.core);
    if (!fading && field < HERO.fieldMin - .05) add(HERO.rule, h.id, t, `hero amber field ${field.toFixed(1)} u across as drawn, minimum ${HERO.fieldMin} u`, field); }
  // I9: a meaning-carrying object's subject, as drawn, while its line is spoken (STANDARDS I9).
  if (SYM) for (const y of a.symbols || []) { if (!y.spoken || y.opacity < S.readableOpacity) continue; symSamples++;
    slog.push({id: y.id, t: +t.toFixed(2), w: +y.w.toFixed(1), h: +y.h.toFixed(1), size: +y.size.toFixed(1), visible: y.visible != null ? +y.visible.toFixed(3) : null, opacity: +y.opacity.toFixed(3), box: y.box.map(v => +v.toFixed(0))});
    if (SYM.visibleMin != null && y.visible != null && y.visible < SYM.visibleMin - 1e-6) add(SYM.rule, y.id + ' (hidden)', t, `symbol subject ${(y.visible * 100).toFixed(0)}% visible in the frame as composed (${y.maskPx} px mask at 960 px), minimum ${(SYM.visibleMin * 100).toFixed(0)}%`, y.visible);
    if (y.size < SYM.min - 1e-6) add(SYM.rule, y.id, t, `symbol subject ${y.w.toFixed(0)} × ${y.h.toFixed(0)} u as drawn (longer side ${y.size.toFixed(1)} u), minimum ${SYM.min} u while its line is spoken`, y.size); }
  for (const s of a.strokes) { const role = s.role || S.stroke.defaultRole, min = Math.max(S.stroke.floor, S.stroke[role] ?? 0);
    if (s.w < min - 1e-6) add(s.w < S.stroke.floor ? 'L1' : role === 'primary' ? 'L2' : 'L3', s.id, t, `${role} stroke at ${s.w.toFixed(2)} u, minimum ${min} u`, s.w); }
}
if (HERO) for (const [id, r] of heroFade) checkHeroFade(id, r);
await browser.close(); server.close();
const list = [...fails.values()].sort((a, b) => a.t0 - b.t0);
for (const f of list) console.log(`${f.rule.padEnd(3)} ${f.t0.toFixed(1).padStart(6)}–${f.t1.toFixed(1).padEnd(6)} ${f.id}: ${f.msg}`);
const byRule = {}; for (const f of list) byRule[f.rule] = (byRule[f.rule] || 0) + 1;
if (dissolveSkips) console.log(`I3 not applied ${dissolveSkips}× to text already dissolving into its own particles (STANDARDS I3)`);
console.log(`\n${samples} samples, ${from.toFixed(1)}–${to.toFixed(1)} s every ${step} s. ` + (list.length ? 'FAIL: ' + Object.entries(byRule).map(([r, n]) => `${r} ×${n}`).join(', ') : 'PASS'));
if (HERO) console.log(`I13 hero checked in ${heroSamples} draws (${heroFading} fading, field not applied)` + (hlog.length ? `: core ${Math.min(...hlog.map(h => h.core)).toFixed(2)}–${Math.max(...hlog.map(h => h.core)).toFixed(2)} u, field ${Math.min(...hlog.map(h => h.field)).toFixed(1)}–${Math.max(...hlog.map(h => h.field)).toFixed(1)} u` : ''));
if (SYM) { const ids = [...new Set(slog.map(y => y.id))]; console.log(`I9 symbols checked in ${symSamples} draws (${ids.length} nodes)` + (slog.length ? `: smallest ${Math.min(...slog.map(y => y.size)).toFixed(1)} u (${slog.reduce((a, b) => b.size < a.size ? b : a).id})` : '')); }
if (opt('--symbol-log')) await writeFile(opt('--symbol-log'), JSON.stringify(slog));
if (opt('--hero-log')) await writeFile(opt('--hero-log'), JSON.stringify(hlog));
if (opt('--contrast-log')) await writeFile(opt('--contrast-log'), JSON.stringify(clog));
if (opt('--json')) await writeFile(opt('--json'), JSON.stringify({samples, from, to, step, failures: list}, null, 1));
process.exit(list.length ? 1 : 0);
