"""Compare the four-unit motion samples with a trusted local Muse system checkout.

Run from system/ with the dependencies in tests/seek.py:
  python tests/motion.py --reference /path/to/muse/system
  python tests/motion.py --reference /path/to/muse/system --starts --repaint-reference-only
  python tests/motion.py --reference /path/to/muse/system --raw
  python tests/motion.py --reference /path/to/muse/system --repaint-reference-only

The default compares content after a synchronous repaint. --raw preserves
each player's normal compositor behavior. --repaint-reference-only checks
whether the candidate reaches the freshly painted reference on its own.
The default sample uses 30 fps positions. --starts checks each beat's exact
start in the first four units, including subframe times. Both versions must
agree on ordered beat IDs and starts. If a layer ends one floating-point
step after a cut, diagnostic samples bracket it without changing the exact
comparison. Loads resolve in request order.
Use tests/seek.py separately for seek history and native decoding behavior.
An optional shared --assets directory can contain only the sampled assets.
No reference or candidate files are modified.
"""
import argparse
import asyncio
import hashlib
import json
import math
import mimetypes
import os
from pathlib import Path

from aiohttp import web
from playwright.async_api import async_playwright

from seek import ENTRY, HOOK, RENDER, ROOT

# One first-use frame per occupied half-second interval of the 30 fps
# image inventory, with extra targets for the CRT exit and B049 handoff.
FRAMES = [
    0, 32, 45, 60, 75, 90, 203, 210, 228, 240, 326, 479, 483, 540, 620, 709, 725, 755, 821, 875,
    893, 901, 951, 1045, 1080, 1095, 1110, 1125, 1164, 1171, 1200, 1216, 1230, 1246, 1260, 1310,
    1327, 1346, 1359, 1380, 1397, 1431, 1445, 1507, 1531, 1617, 1629, 1869, 1880, 1894, 1909,
    2054, 2309, 2422, 2800, 2820, 2985, 3118, 3438, 3521, 3558, 3598, 3643, 3754, 3778, 3877,
    3886, 3906, 3981, 4066, 4124, 4126, 4140, 4155, 4170, 4278, 4513, 4626, 4943, 5467, 5482,
    5498, 5734, 5756, 5965, 6161, 6543, 6555, 6570, 6587, 6608, 6619, 6631, 7011, 7303, 7317,
    7320, 7340, 7355, 8152, 8161, 8178, 8191, 8211, 8222, 8236, 8253, 8280, 8297, 8312, 8333,
    8344, 8361, 8376, 8707, 8723, 8732, 8751, 8761, 8780, 8808, 8884, 9087, 9477, 9697, 9769,
    9969, 9975, 9990, 10005, 10020, 10035, 10050, 10065, 10077, 10090, 10092, 10179,
]

# Decode concurrently. Release each source image's ready promise in request
# order, so a slow read cannot reverse two overlapping views in the reference.
ORDER = r"""(() => {
  const decode = HTMLImageElement.prototype.decode;
  let prior = Promise.resolve();
  HTMLImageElement.prototype.decode = function () {
    const ready = decode.call(this);
    if (this.decoding !== 'sync') return ready;
    const done = prior.then(() => ready);
    prior = done.catch(() => {});
    return done;
  };
})()"""

PAINT = """async () => {
  const host = document.querySelector('#stage > div'), visible = host.style.display;
  host.style.display = 'none';
  void host.offsetWidth;
  host.style.display = visible;
  await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
}"""


async def render(browser, label, root, args):
    root = root.resolve()
    media = (args.assets or root / 'scenes/assets').resolve()
    if not media.is_dir() or not (root / 'compiler/v2/player.html').is_file():
        raise FileNotFoundError(f'Check the system and media paths for {label}')
    actual, errors, samples = {}, [], {}

    async def serve(request):
        name = request.path
        if name.startswith('/scenes/assets/'):
            base, rel = media, name.removeprefix('/scenes/assets/')
        elif name.startswith(('/compiler/v2/', '/scenes/')):
            base, rel = root, name.lstrip('/')
        else:
            raise web.HTTPNotFound()
        path = (base / rel).resolve()
        if not path.is_relative_to(base):
            raise web.HTTPForbidden()
        if not path.is_file():
            if args.assets and base == media and path.suffix.lower() in {'.png', '.jpg', '.jpeg', '.webp', '.svg'}:
                return web.Response(status=204)
            raise web.HTTPNotFound()
        data = path.read_bytes()
        if base == media:
            actual[name] = hashlib.sha256(data).hexdigest()
        return web.Response(body=data, content_type=mimetypes.guess_type(name)[0] or 'application/octet-stream',
                            headers={'Cache-Control': 'public,max-age=300'})

    app = web.Application()
    app.router.add_get('/{path:.*}', serve)
    runner = web.AppRunner(app)
    await runner.setup()
    try:
        await web.TCPSite(runner, '127.0.0.1', 0).start()
        url = f'http://127.0.0.1:{runner.addresses[0][1]}'
        page = await browser.new_page(viewport={'width': 1280, 'height': 720}, device_scale_factor=1)
        page.on('pageerror', lambda err: errors.append(str(err)))
        inventory = ''
        if args.assets:
            have = ['/scenes/assets/' + p.relative_to(media).as_posix() for p in media.rglob('*') if p.is_file()]
            inventory = 'window.inventory=' + json.dumps(have) + ';'
        await page.add_init_script(inventory + HOOK + ';' + ORDER)
        await page.goto(url + f'/compiler/v2/player.html?capture=1&scene=../../scenes/{ENTRY}',
                        wait_until='domcontentloaded')
        await page.wait_for_function('window.museReady || window.museError', timeout=180000)
        if await page.evaluate('window.museError'):
            raise RuntimeError(await page.evaluate('window.museError'))
        expected, fps, size = await page.evaluate("""() => {
          const {assets, fps, size} = museFilm.spec;
          return [Object.fromEntries(Object.values(assets).map(a => ['/scenes/' + a.src, a.sha256])), fps, size];
        }""")
        if fps != 30 or size != [1280, 720]:
            raise AssertionError((label, fps, size))
        controls = {}
        if args.starts:
            targets = await page.evaluate("""() => {
              const {units, beats} = museFilm.spec;
              const scope = new Set(units.slice(0, 4).map(u => u.id));
              return beats.filter(b => scope.has(b.unit)).map(b => [b.id, b.start]);
            }""")
            if len(targets) != 49 or len({name for name, _ in targets}) != 49:
                raise AssertionError(f'{label}: expected 49 unique beats in Units 1–4')
            # A sum of decimal seconds may keep an outgoing layer alive
            # for exactly one representable instant at the incoming cut.
            ends = await page.evaluate("""() => (museFilm.spec._layers || []).map(l =>
              [l.beat || l.scene || l.unit, l.S + l.dur])""")
            for name, time in targets:
                ids = [key for key, end in ends if end == math.nextafter(time, math.inf)]
                if ids:
                    controls[name] = ids
        else:
            targets = [(index, index / fps) for index in (args.frames or FRAMES)]
        async def capture(index, time, key):
            paths = sorted(await page.evaluate(RENDER, [time]))
            bad = [p for p in paths if not expected.get(p) or actual.get(p) != expected[p]]
            if bad or errors:
                raise AssertionError((label, index, bad, errors))
            if not args.raw and (label == 'reference' or not args.repaint_reference_only):
                await page.evaluate(PAINT)
            picture = await page.screenshot(timeout=120000, animations='disabled')
            if args.out:
                (args.out / f'{label}-{key}.png').write_bytes(picture)
            row = {'png': hashlib.sha256(picture).hexdigest(),
                   'media': {p: actual[p] for p in paths}}
            if args.starts:
                row['time'] = time
            if index in controls:
                row['active_layers'] = await page.evaluate("""() =>
                    [...document.querySelectorAll('#stage [data-id^="layer-"]')]
                    .filter(el => getComputedStyle(el).display !== 'none')
                    .map(el => el.dataset.id)""")
            return row

        for ordinal, (index, time) in enumerate(targets, 1):
            key = f'start-{ordinal:03d}' if args.starts else f'{index:05d}'
            row = await capture(index, time, key)
            if args.starts:
                row['start'] = row.pop('time')
            samples[index] = row

        # Run controls last. They must not change the original seek order.
        for ordinal, (index, ids) in enumerate(controls.items(), 1):
            row = samples[index]
            row['layer_ends_one_step_late'] = ids
            for side, direction in [('before', -math.inf), ('after', math.inf)]:
                t = math.nextafter(row['start'], direction)
                row[side] = await capture(index, t, f'control-{ordinal:03d}-{side}')
            print(label, index, 'adjacent layer ends', ids, 'active at cut', row['active_layers'],
                  'PNG before, exact, after', row['before']['png'][:12], row['png'][:12], row['after']['png'][:12])
        if errors:
            raise AssertionError(errors)
        await page.close()
        return samples
    finally:
        await runner.cleanup()


async def run(args):
    if args.out:
        args.out.mkdir(exist_ok=True, parents=True)
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(executable_path=os.getenv('CHROMIUM'),
                                           args=['--force-color-profile=srgb'])
        ref = await render(browser, 'reference', args.reference, args)
        test = await render(browser, 'candidate', args.candidate, args)
        await browser.close()
        if args.starts:
            def starts(samples):
                return [(key, data['start']) for key, data in samples.items()]
            if starts(ref) != starts(test):
                raise AssertionError({'reference_starts': starts(ref), 'candidate_starts': starts(test)})
        # A matching neighbour explains a discrepancy. Only the exact
        # target PNG and its source set determine the comparison below.
        for i, row in ref.items():
            if 'after' in row:
                print(i, 'candidate exact matches reference one step later:',
                      test[i]['png'] == row['after']['png'] and test[i]['media'] == row['after']['media'])
        media = [i for i in ref if ref[i]['media'] != test[i]['media']]
        pixels = [i for i in ref if ref[i]['png'] != test[i]['png']]
        count = len({p for v in ref.values() for p in v['media']})
        mode = 'raw' if args.raw else ('reference-only' if args.repaint_reference_only else 'repainted')
        print('Chromium', browser.version, mode,
              len(test), 'beat starts' if args.starts else 'frames', count, 'reference image paths')
        if args.out:
            result = {'chromium': browser.version, 'mode': mode, 'starts': args.starts, 'raw': args.raw, 'reference': ref, 'candidate': test,
                      'different_media': media, 'different_png': pixels}
            (args.out / 'motion.json').write_text(json.dumps(result, indent=2) + '\n')
        if media or pixels:
            raise AssertionError({'different_media': media, 'different_png': pixels})
        print('Every selected media set and PNG matched.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--reference', type=Path, required=True)
    parser.add_argument('--candidate', type=Path, default=ROOT)
    parser.add_argument('--assets', type=Path, help='Shared offline scenes/assets directory')
    paint = parser.add_mutually_exclusive_group()
    paint.add_argument('--raw', action='store_true', help='Skip the forced compositor repaint')
    paint.add_argument('--repaint-reference-only', action='store_true',
                       help='Compare a freshly painted reference with unassisted candidate rendering')
    samples = parser.add_mutually_exclusive_group()
    samples.add_argument('--starts', action='store_true', help='Check all 49 exact beat starts in Units 1–4')
    samples.add_argument('--frames', nargs='+', type=int, help='Check only these 30 fps positions, in order')
    parser.add_argument('--out', type=Path, help='Save paired PNG files and a motion.json report')
    asyncio.run(run(parser.parse_args()))
