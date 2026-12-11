"""P047 local test: serve the job worktree as https://muse.test/, inject picture failures, check the loader.
usage: shoot_fail.py OUTDIR SCENARIO MODE   SCENARIO = normal | flaky | down | gone ; MODE = port | land
  flaky: the 3 named pictures abort on their first 2 requests, then load  -> expect recovered, no notice
  down : the 3 named pictures always abort (network), HEAD too             -> expect "couldn't load - tap to reload"
  gone : the 3 named pictures always 404 (GET and HEAD)                    -> expect "missing on GitHub"
"""
import asyncio, sys, json, time, os, mimetypes
from urllib.parse import urlparse, unquote
from playwright.async_api import async_playwright
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'site')
OUT, SC, MODE = sys.argv[1], sys.argv[2], sys.argv[3]; os.makedirs(OUT, exist_ok=True)
NAMES = ('badge-open-ink.webp', 'chip-speedboat-amber.webp', 'chip-yacht.webp')
hits = {}
TAG = '-spec' if os.environ.get('SPEC') else ''

async def main():
    async with async_playwright() as p:
        w, h = (412, 915) if MODE == 'port' else (915, 412)
        b = await p.chromium.launch(executable_path=os.environ.get('CHROME_BIN') or '/opt/hatch/bin/hatch-chromium-sandbox', args=['--autoplay-policy=user-gesture-required', '--no-sandbox', '--disable-dev-shm-usage'])
        ctx = await b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=2, is_mobile=True, has_touch=True, service_workers='block')
        async def serve(route):
            req = route.request; path = unquote(urlparse(req.url).path)
            name = path.rsplit('/', 1)[-1]
            if name in NAMES and SC != 'normal':
                k = (name, req.method); hits[k] = hits.get(k, 0) + 1
                if SC == 'gone': return await route.fulfill(status=404, body='nf')
                if SC == 'down' or (SC == 'flaky' and req.method == 'GET' and hits[k] <= 2): return await route.abort('connectionreset')
            f = os.path.join(ROOT, path.lstrip('/'))
            if not os.path.isfile(f): return await route.fulfill(status=404, body='nf')
            await route.fulfill(status=200, body=b'' if req.method == 'HEAD' else open(f, 'rb').read(),
                                headers={'content-type': mimetypes.guess_type(f)[0] or 'application/octet-stream'})
        await ctx.route('https://muse.test/**', serve)
        pg = await ctx.new_page(); log = []
        pg.on('console', lambda m: log.append(m.type + ': ' + m.text))
        pg.on('pageerror', lambda e: log.append('PAGEERROR ' + str(e)))
        t0 = time.time(); await pg.goto('https://muse.test/test.html' + ('?spec=1' if os.environ.get('SPEC') else ''))
        st = {}
        for i in range(500):
            await asyncio.sleep(0.5)
            st = await pg.evaluate("() => ({ready: !!(window.museLive && window.museLive.ready), err: window.museError || null, t: (document.getElementById('ml-load-t')||{}).textContent || ''})")
            if st['err'] or st['ready']: break
        if not st.get('ready'):
            await pg.screenshot(path=f'{OUT}/{SC}-{MODE}{TAG}-STUCK.png')
            print(json.dumps(dict(stuck=st, log=log[-12:]))); await b.close(); return
        load_s = round(time.time() - t0, 1)
        await asyncio.sleep(0.8); await pg.screenshot(path=f'{OUT}/{SC}-{MODE}{TAG}-1-ready.png')
        ml = await pg.evaluate("() => { const m = window.museLive || {}; return {assets: m.assets, failed: m.failedFetches, retried: m.retriedFetches, recovered: m.recovered, missing: m.missing, notLoaded: m.notLoaded, wait: m.waitingForPlay, t: m.time ? m.time() : null}; }")
        await asyncio.sleep(2.0); t_wait = await pg.evaluate("() => window.museLive.time()")
        await pg.tap('#ml-go'); await asyncio.sleep(2.5)
        await pg.screenshot(path=f'{OUT}/{SC}-{MODE}{TAG}-2-playing.png')
        m = await pg.evaluate("() => { const e = document.getElementById('ml-msg'); const r = e.getBoundingClientRect(); return {text: e.textContent, shown: getComputedStyle(e).display, tap: e.classList.contains('tap'), box: [Math.round(r.left), Math.round(r.top), Math.round(r.right), Math.round(r.bottom)]}; }")
        t_play = await pg.evaluate("() => window.museLive.time()")
        reloaded = None
        if m['tap']:
            nav = pg.wait_for_event('framenavigated', timeout=8000)
            await pg.tap('#ml-msg')
            try: await nav; reloaded = True
            except Exception: reloaded = False
        res = dict(spec=bool(TAG), scenario=SC, mode=MODE, load_s=load_s, museLive=ml, t_while_waiting=t_wait, t_after_play=t_play, notice=m,
                   tap_reloaded=reloaded, hits={f'{k[0]} {k[1]}': v for k, v in hits.items()},
                   errors=[l for l in log if 'error' in l.lower() and 'net::' not in l.lower()][:6], warns=[l for l in log if 'muse live' in l][:6])
        print(json.dumps(res))
        await b.close()
asyncio.run(main())
