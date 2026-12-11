import asyncio, sys, json, time, os, mimetypes
from urllib.parse import urlparse, unquote
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'site')
from playwright.async_api import async_playwright
URL = sys.argv[1]; OUT = sys.argv[2]; os.makedirs(OUT, exist_ok=True)
modes = sys.argv[3].split(',') if len(sys.argv) > 3 else ['port', 'land']

async def run(p, mode):
    w, h = (412, 915) if mode == 'port' else (915, 412)
    b = await p.chromium.launch(executable_path=os.environ.get('CHROME_BIN'), args=['--autoplay-policy=user-gesture-required', '--no-sandbox'])
    ctx = await b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=2, is_mobile=True, has_touch=True, service_workers='block')
    async def serve(route):
        f = os.path.join(ROOT, unquote(urlparse(route.request.url).path).lstrip('/'))
        if not os.path.isfile(f): return await route.fulfill(status=404, body='nf')
        await route.fulfill(status=200, body=open(f, 'rb').read(), headers={'content-type': mimetypes.guess_type(f)[0] or 'application/octet-stream'})
    await ctx.route('https://muse.test/**', serve)
    if os.environ.get('PROXY'):
        async def prox(route):
            if route.request.url.startswith('https://muse.test/'): return await route.fallback()
            import urllib.request
            req = route.request
            def get():
                q = urllib.request.Request(req.url, headers={'User-Agent': 'Mozilla/5.0', **({'Accept': req.headers['accept']} if 'accept' in req.headers else {})})
                try:
                    with urllib.request.urlopen(q, timeout=60) as r: return r.status, r.read(), dict(r.headers)
                except urllib.error.HTTPError as e: return e.code, e.read(), dict(e.headers)
            try:
                st, body, hd = await asyncio.to_thread(get)
                hd = {k: v for k, v in hd.items() if k.lower() in ('content-type', 'etag', 'last-modified', 'link')}
                hd['access-control-allow-origin'] = '*'; hd['access-control-expose-headers'] = 'Link, ETag'
                await route.fulfill(status=st, body=body, headers=hd)
            except Exception as e:
                await route.abort()
        await ctx.route(lambda u: not u.startswith('https://muse.test/'), prox)
    pg = await ctx.new_page(); log = []
    pg.on('console', lambda m: log.append(m.type + ': ' + m.text))
    pg.on('pageerror', lambda e: log.append('PAGEERROR ' + str(e)))
    t0 = time.time(); await pg.goto(URL)
    await asyncio.sleep(30)
    v = await pg.evaluate("() => (document.getElementById('ver')||{}).textContent || ''")
    await pg.screenshot(path=f'{OUT}/{mode}-header.png')
    print(json.dumps({'mode': mode, 'ver': v, 'cards': await pg.evaluate("document.querySelectorAll('.ml-card').length")}))
    await b.close()

async def main():
    async with async_playwright() as p:
        for m in modes: await run(p, m)
asyncio.run(main())
