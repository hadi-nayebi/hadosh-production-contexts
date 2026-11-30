// Capture the glyph samples every textPixels swarm source picks, so the film's text-births stop depending on how the
// browser rasterizes words (canvas antialiasing differs between Chromium builds: s-codex-053/054 saw bird 182 born
// elsewhere and crossing "Both"). Builders write the result into each source as `picks`; the compiler then uses it
// instead of glyphSamples() and consumes its RNG exactly as before, so the captured film is reproduced bit for bit.
//   node tools/capture_picks.mjs out.json [--video path] [--unit id]
// Re-capture after any change to a textPixels source's text, font, size, sample step, range or the swarm's seed. Run it
// on sources without picks (strip them first); sources that already carry picks are not re-captured.
import {chromium} from 'playwright';
import {createServer} from 'node:http';
import {readFile, writeFile} from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath} from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const args = process.argv.slice(2), opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const out = args[0]; if (!out || out.startsWith('--')) { console.error('usage: node tools/capture_picks.mjs out.json [--video path] [--unit id]'); process.exit(2); }
const types = {'.html': 'text/html', '.json': 'application/json', '.wav': 'audio/wav', '.otf': 'font/otf', '.ttf': 'font/ttf', '.png': 'image/png', '.jpg': 'image/jpeg', '.svg': 'image/svg+xml', '.webp': 'image/webp'};
const server = createServer(async (req, res) => {
  try { const p = path.join(root, decodeURIComponent(new URL(req.url, 'http://x').pathname)); if (!p.startsWith(root)) throw 0; const body = await readFile(p);
    res.writeHead(200, {'content-type': types[path.extname(p)] || 'application/octet-stream'}); res.end(body); }
  catch { res.writeHead(404); res.end(); }
}).listen(0, '127.0.0.1');
await new Promise(r => server.once('listening', r));
const browser = await chromium.launch({executablePath: process.env.CHROME || '/usr/bin/google-chrome', args: ['--force-color-profile=srgb']});
const page = await browser.newPage({viewport: {width: 640, height: 360}});
await page.goto(`http://127.0.0.1:${server.address().port}/index.html?render${opt('--video') ? '&video=' + encodeURIComponent(opt('--video')) : ''}`);
await page.waitForFunction(() => window.film?.ready || window.filmError, null, {timeout: 600000});
const err = await page.evaluate(() => window.filmError); if (err) { console.error(err); process.exit(1); }
const unit = opt('--unit'), all = await page.evaluate(() => window.film.textPicks()), picks = {};
for (const [k, v] of Object.entries(all)) if (!unit || k.startsWith(unit + '/')) picks[k] = v;
const ua = await page.evaluate(() => navigator.userAgent);
await writeFile(out, JSON.stringify({_about: `Glyph samples ([localX, localY, charIndex] per bird, in order) picked by each textPixels swarm source, keyed unit/swarm/source then text node. Captured with: node tools/capture_picks.mjs ${path.relative(root, path.resolve(out))}${unit ? ' --unit ' + unit : ''} (${browser.version()}). Builders copy each entry into its source as "picks".`, picks}) + '\n');
for (const [k, v] of Object.entries(picks)) console.log(k, Object.values(v).reduce((s, a) => s + a.length, 0));
await browser.close(); server.close();
