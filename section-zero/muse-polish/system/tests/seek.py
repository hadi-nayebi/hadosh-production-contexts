"""Compare random access with a forward render in Chromium, without an export.

Run from system/ with Python 3.10+, aiohttp and playwright. Set CHROMIUM to a
browser executable or install Playwright Chromium. A full checkout needs no
arguments. --assets DIR accepts an offline subset of scenes/assets: every
presented source must match its declared SHA-256 and the rendered image
must decode. The default compares 49 beat midpoints and one frame on each
side of the four unit exits. Each forward sample advances a short 30 fps
window using the film renderer. This is not a real-time performance test.
"""
import argparse
import asyncio
import hashlib
import json
import mimetypes
import os
from pathlib import Path

from aiohttp import web
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parents[1]
ENTRY = 'section-zero-b001-035.final.json'

# Observe external canvas sources as well as the visible DOM. The partial
# checkout option skips speculative decodes only. The test fails if a skipped
# source is actually presented, even in a frame between screenshots.
HOOK = r"""(() => {
  window.drawn = new Set();
  const draw = CanvasRenderingContext2D.prototype.drawImage;
  CanvasRenderingContext2D.prototype.drawImage = function (im, ...args) {
    if (im.currentSrc || im.src) drawn.add(im.currentSrc || im.src);
    return draw.call(this, im, ...args);
  };
  if (window.inventory) {
    const have = new Set(inventory), decode = HTMLImageElement.prototype.decode;
    HTMLImageElement.prototype.decode = function () {
      const src = decodeURIComponent(new URL(this.src, location.href).pathname);
      return src.startsWith('/scenes/assets/') && !have.has(src)
        ? Promise.resolve() : decode.call(this);
    };
  }
})()"""

RENDER = r"""async times => {
  const used = new Set();
  const visible = el => {
    for (let node = el; node && node !== document; node = node.parentElement) {
      const s = getComputedStyle(node);
      if (s.display === 'none' || s.visibility === 'hidden' || Number(s.opacity) <= 0) return false;
    }
    return true;
  };
  for (const t of times) {
    drawn.clear();
    await museFilm.renderTime(t);
    for (const el of document.querySelectorAll('#stage img, #stage [style*="url("]')) {
      if (el.style.display === 'none' || !visible(el)) continue;
      if (el instanceof HTMLImageElement) {
        if (!el.naturalWidth) throw Error('Undecoded picture at ' + t + ': ' + el.src);
        drawn.add(el.currentSrc || el.src);
      }
      const s = getComputedStyle(el);
      for (const [, url] of (s.backgroundImage + ' ' + s.maskImage).matchAll(/url\("(.*?)"\)/g))
        drawn.add(url);
    }
    for (const url of drawn) used.add(decodeURIComponent(new URL(url, location.href).pathname));
  }
  return [...used];
}"""


async def run(args):
    media = (args.assets or ROOT / 'scenes/assets').resolve()
    actual, used, skipped, errors = {}, set(), set(), []
    if not media.is_dir():
        raise FileNotFoundError(media)

    async def serve(request):
        name = request.path
        if name.startswith('/scenes/assets/'):
            base, rel = media, name.removeprefix('/scenes/assets/')
        elif name.startswith(('/compiler/v2/', '/scenes/')):
            base, rel = ROOT, name.lstrip('/')
        else:
            raise web.HTTPNotFound()
        path = (base / rel).resolve()
        if not path.is_relative_to(base):
            raise web.HTTPForbidden()
        if not path.is_file():
            if args.assets and base == media and path.suffix.lower() in {'.png', '.jpg', '.jpeg', '.webp', '.svg'}:
                skipped.add(name)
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
        port = runner.addresses[0][1]
        async with async_playwright() as pw:
            browser = await pw.chromium.launch(executable_path=os.getenv('CHROMIUM'),
                                                args=['--force-color-profile=srgb'])
            viewport = {'width': 412, 'height': 890} if args.phone else {'width': 1280, 'height': 720}
            page = await browser.new_page(viewport=viewport, device_scale_factor=1)
            page.on('pageerror', lambda err: errors.append(str(err)))
            if args.assets:
                inventory = ['/scenes/assets/' + p.relative_to(media).as_posix()
                             for p in media.rglob('*') if p.is_file()]
                await page.add_init_script('window.inventory=' + json.dumps(inventory) + ';' + HOOK)
            else:
                await page.add_init_script(HOOK)
            mode = '' if args.phone else 'capture=1&'
            await page.goto(f'http://127.0.0.1:{port}/compiler/v2/player.html?{mode}scene=../../scenes/{ENTRY}',
                            wait_until='domcontentloaded')
            await page.wait_for_function('window.museReady || window.museError', timeout=180000)
            failure = await page.evaluate('window.museError')
            if failure:
                raise RuntimeError(failure)
            if args.phone:
                await page.evaluate('document.getElementById("play").hidden = true')
                await page.wait_for_function('Math.abs(document.getElementById("stage").getBoundingClientRect().width - innerWidth) < 1')
            expected, fps, beats, ends = await page.evaluate("""() => {
              const {assets, units, beats, fps} = museFilm.spec, ids = new Set(units.slice(0,4).map(u => u.id));
              return [Object.fromEntries(Object.values(assets).map(a => ['/scenes/' + a.src, a.sha256])),
                fps, beats.filter(b => ids.has(b.unit)).map(b => [b.id, b.start, b.end]),
                units.slice(0,4).map(u => u.end)];
            }""")
            if len(beats) != 49 or len(ends) != 4 or len(set(b[0] for b in beats)) != len(beats):
                raise AssertionError('Expected the 49 beats of the four-unit reference')
            frame = 1 / fps
            cases = [(name, (a+b)/2, 3) for name, a, b in beats]
            for n, end in enumerate(ends, 1):
                cases += [(f'U{n}-out', end-frame, 3), (f'U{n}-in', end+frame, 12)]
            if args.all_joins:
                for name, _, end in beats:
                    cases.append((f'{name}-cut', end, 3))
                    if end not in ends:
                        cases += [(f'{name}-out', end-frame, 3), (f'{name}-in', end+frame, 3)]
            if args.case:
                cases = [c for c in cases if c[0] in args.case]
                if len(cases) != len(set(args.case)):
                    raise ValueError('Unknown case')
            if args.out:
                args.out.mkdir(exist_ok=True, parents=True)
            print('Chromium', browser.version, len(cases), 'targets', flush=True)
            failures, samples = [], {}
            for name, target, count in cases:
                # Seek across a graded camera move, then approach from the opening.
                # The lead-in includes every intervening 30 fps frame at a unit join.
                direct = [ends[1]+frame if abs(target - ends[1]) > 1 else ends[3]+frame, target]
                forward = [0] + [target - j*frame for j in range(count, -1, -1)]
                shots = []
                samples[name] = {'target': target, 'lead_in': count}
                for label, times in [('seek', direct), ('play', forward)]:
                    paths = await page.evaluate(RENDER, times)
                    bad = [x for x in paths if not expected.get(x) or expected[x] != actual.get(x)]
                    if bad or errors:
                        raise AssertionError((name, label, bad, errors))
                    used.update(paths)
                    picture = await page.screenshot(timeout=120000)
                    if args.out:
                        (args.out / f'{name}-{label}.png').write_bytes(picture)
                    shots.append(picture)
                    samples[name][label] = hashlib.sha256(picture).hexdigest()
                if shots[0] != shots[1]:
                    failures.append(name)
                print(name, round(target, 6), 'match' if shots[0] == shots[1] else 'DIFFERENT', flush=True)
            if args.out:
                result = {'chromium': browser.version, 'viewport': viewport, 'samples': samples,
                          'failures': failures, 'errors': errors, 'skipped_preloads': len(skipped),
                          'assets': {p: actual[p] for p in sorted(used)}}
                (args.out / 'results.json').write_text(json.dumps(result, indent=2) + '\n')
            print(len(used), 'verified assets,', len(skipped), 'unused preloads skipped')
            await browser.close()
            if failures or errors:
                raise AssertionError((failures, errors))
    finally:
        await runner.cleanup()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--all-joins', action='store_true', help='Add every beat boundary and both sides of each')
    parser.add_argument('--phone', action='store_true', help='Use the live player fit at 412 by 890')
    parser.add_argument('--assets', type=Path, help='Optional offline asset subset')
    parser.add_argument('--out', type=Path, help='Keep both PNGs per target for review')
    parser.add_argument('--case', action='append', help='A beat ID or a join such as U3-in. May repeat.')
    asyncio.run(run(parser.parse_args()))
