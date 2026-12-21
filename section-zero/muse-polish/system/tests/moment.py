"""Check time-window edits on visible objects. Run python3 tests/moment.py from system/.

Requires Node, Python Playwright with Chromium, and aiohttp. As in seek.py, use
--assets DIR for a local media subset or --out DIR to retain the PNG evidence.
The CLI prints its real plans. Only the loopback server applies them, in memory.
"""
import argparse
import asyncio
import hashlib
import json
import mimetypes
import os
import subprocess
from pathlib import Path

from aiohttp import web
from playwright.async_api import async_playwright

from seek import ROOT, ENTRY, HOOK, RENDER

SCENE = 'section-zero/scenes/U2-S2.json'
CASES = [
    ('galleon', '1:09.392', 0.8, 'comparison-galleon-print', 'comparison-galleon-print-contact-shadow'),
    ('twice', '1:11.855', 0.5, 'u2-twice-token-b014', 'u2-twice-pulse-b014'),
]

# Inspect only the on-screen instance. A previous dissolve may leave a hidden
# second copy of the stage. A layout box alone does not prove the image loaded.
VISIBLE = """ids => ids.map(id => {
  const shown = e => {
    for (let p=e; p; p=p.parentElement) {
      const s = getComputedStyle(p);
      if (s.display==='none' || s.visibility==='hidden' || +s.opacity<=0) return false;
    }
    const r = e.getBoundingClientRect();
    return r.width>0 && r.height>0 && r.left<innerWidth && r.right>0 && r.top<innerHeight && r.bottom>0;
  };
  const nodes = [...document.querySelectorAll('[data-id="'+id+'"]')].filter(shown);
  if (nodes.length!==1) throw Error('Expected one visible ' + id + ', got ' + nodes.length);
  const el = nodes[0], r = el.getBoundingClientRect();
  if (![...el.querySelectorAll('img')].some(im => shown(im) && im.complete && im.naturalWidth))
    throw Error('Missing visible artwork for ' + id);
  return {id, left:r.left, top:r.top, translate:parseFloat(getComputedStyle(el).translate)||0};
})"""


def seconds(clock):
    minutes, seconds = clock.split(':')
    return int(minutes)*60 + float(seconds)


def plan(clock, duration, target, beat_start):
    cmd = ['node', 'tools/at.mjs', str(ROOT / 'scenes' / ENTRY), clock,
           str(duration), target, '{"x":40}']
    operation, = json.loads(subprocess.check_output(cmd, cwd=ROOT))
    if (operation['op'], operation['kind'], operation['id']) != ('replace', 'beat', 'B014'):
        raise AssertionError('Unexpected operation for ' + target)
    doc = json.loads((ROOT / 'scenes' / SCENE).read_text())
    beats = next(s for s in doc if s['id'] == 'U2-S2')['beats']
    index = next(i for i, b in enumerate(beats) if b['id'] == 'B014')
    beats[index] = operation['value']
    if beats[index]['id'] != 'B014' or target not in beats[index]['visual']['adjust']:
        raise AssertionError('Missing adjustment for ' + target)
    tracks = beats[index]['visual']['adjust']
    keys = tracks[target]['x']
    local = seconds(clock) - beat_start
    if keys[0] != [round(local - duration/2, 6), 0] or keys[-1] != [round(local + duration/2, 6), 0]:
        raise AssertionError(('Window edges must return to zero', keys))
    # The compiler resolves both the shared shadow and the local pulse.
    # Editing either parent should emit exactly one authored adjustment.
    if set(tracks) != {target}:
        raise AssertionError(('Unexpected authored adjustment', target, sorted(tracks)))
    return doc


async def run(args):
    media = (args.assets or ROOT / 'scenes/assets').resolve()
    if not media.is_dir():
        raise FileNotFoundError(media)
    if args.out:
        args.out.mkdir(exist_ok=True, parents=True)
    actual, used, errors = {}, set(), []
    replacement = None

    async def serve(request):
        name = request.path
        if name == '/scenes/' + SCENE:
            doc = replacement if replacement is not None else json.loads((ROOT / 'scenes' / SCENE).read_text())
            return web.json_response(doc, headers={'Cache-Control': 'no-store'})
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
        url = f'http://127.0.0.1:{runner.addresses[0][1]}/compiler/v2/player.html?capture=1&scene=../../scenes/{ENTRY}'
        async with async_playwright() as pw:
            browser = await pw.chromium.launch(executable_path=os.getenv('CHROMIUM'),
                                               args=['--force-color-profile=srgb'])
            page = await browser.new_page(viewport={'width': 1280, 'height': 720}, device_scale_factor=1)
            page.on('pageerror', lambda err: errors.append(str(err)))
            init = ''
            if args.assets:
                files = ['/scenes/assets/' + p.relative_to(media).as_posix()
                         for p in media.rglob('*') if p.is_file()]
                init = 'window.inventory=' + json.dumps(files) + ';'
            await page.add_init_script(init + HOOK)

            async def load():
                await page.goto(url, wait_until='domcontentloaded')
                await page.wait_for_function('window.museReady || window.museError', timeout=180000)
                if await page.evaluate('window.museError'):
                    raise RuntimeError(await page.evaluate('museError'))
                return await page.evaluate("""() => {
                  const {assets,beats,audio} = museFilm.spec;
                  return [Object.fromEntries(Object.values(assets).map(a=>['/scenes/'+a.src,a.sha256])),
                    Object.fromEntries(beats.map(b=>[b.id,[b.start,b.end]])), audio];
                }""")

            baseline = await load()
            expected, beats, _ = baseline

            async def sample(case, version):
                name, clock, _, target, attachment = case
                center = seconds(clock)
                if not beats['B014'][0] <= center-.5 < center+.5 < beats['B014'][1]:
                    raise AssertionError('Window outside B014')
                times = {'B013': sum(beats['B013'])/2, 'before': center-.5, 'center': center,
                         'after': center+.5, 'B015': sum(beats['B015'])/2}
                frames, boxes = {}, None
                for i, key in enumerate([*times, 'center', 'before']):
                    label = f'{name}-{version}-{i}-{key}'
                    paths = await page.evaluate(RENDER, [times[key]])
                    bad = [p for p in paths if not expected.get(p) or actual.get(p) != expected[p]]
                    if bad or errors:
                        raise AssertionError((label, bad, errors))
                    used.update(paths)
                    image = await page.screenshot(timeout=120000)
                    if args.out:
                        (args.out / (label + '.png')).write_bytes(image)
                    if key in frames and frames[key] != image:
                        raise AssertionError('Backward seek mismatch at ' + label)
                    frames[key] = image
                    if key == 'center':
                        boxes = await page.evaluate(VISIBLE, [target, attachment])
                return frames, boxes

            originals = {case[0]: await sample(case, 'original') for case in CASES}
            for case in CASES:
                name, clock, duration, target, attachment = case
                replacement = plan(clock, duration, target, beats['B014'][0])
                if await load() != baseline:
                    raise AssertionError('Window edit changed timing, assets or sound')
                tracks = await page.evaluate(
                    "museFilm.spec.beats.find(b => b.id === 'B014').visual.adjust")
                if tracks.get(attachment, {}).get('x') != tracks[target]['x']:
                    raise AssertionError(('Attachment must follow the full window', target, attachment))
                original, before = originals[name]
                changed, after = await sample(case, 'edited')
                different = [k for k in original if original[k] != changed[k]]
                if different != ['center']:
                    raise AssertionError((target, 'expected only the center to change', different))
                moved = {}
                for a, b in zip(before, after, strict=True):
                    dx = b['left'] - a['left']
                    if abs(dx - 40) > .01 or abs(b['top'] - a['top']) > .01 or abs(b['translate'] - a['translate'] - 40) > .01:
                        raise AssertionError((target, 'wrong displacement', a, b))
                    moved[a['id']] = round(dx, 3)
                if abs(moved[target] - moved[attachment]) > .01:
                    raise AssertionError(('Detached visual layer', moved))
                print(clock, 'screen movement in px', moved, 'only center changed. Both reverse seeks matched.', flush=True)
            print('Chromium', browser.version, len(used), 'verified assets. Audio and beat times unchanged.')
            await browser.close()
    finally:
        await runner.cleanup()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--assets', type=Path)
    parser.add_argument('--out', type=Path)
    asyncio.run(run(parser.parse_args()))
