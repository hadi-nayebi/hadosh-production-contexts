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
    shots = []; seen_mid = False
    for i in range(900):
        await asyncio.sleep(0.5)
        st = await pg.evaluate("""() => ({ready: !!(window.museLive && window.museLive.ready), err: window.museError || null,
            t: (document.getElementById('ml-load-t')||{}).textContent || '', bar: ((document.querySelector('#ml-load .bar>i')||{}).style||{}).width || '',
            cards: document.querySelectorAll('.ml-card').length})""")
        if st['err']: print(mode, 'ERROR', st['err']); break
        if i == 2:
            await pg.screenshot(path=f'{OUT}/{mode}-1-early.png'); shots.append(('early', st))
        if not seen_mid and '%' in st['t'] and 30 <= int(''.join(c for c in st['t'].split('%')[0] if c.isdigit()) or 0) <= 80:
            seen_mid = True; await pg.screenshot(path=f'{OUT}/{mode}-2-mid.png'); shots.append(('mid', st))
        if st['ready']: break
    load_s = time.time() - t0
    await asyncio.sleep(1.0)
    await pg.screenshot(path=f'{OUT}/{mode}-3-ready.png')
    a = await pg.evaluate("() => ({wait: window.museLive.waitingForPlay, t: window.museLive.time(), go: getComputedStyle(document.getElementById('ml-go')).display, cards: document.querySelectorAll('.ml-card').length, more: !!document.getElementById('ml-more'), ui: getComputedStyle(document.getElementById('ml-ui')).display, ver: (document.getElementById('ver')||{}).textContent || ''})")
    await asyncio.sleep(3.0)
    a2 = await pg.evaluate("() => window.museLive.time()")
    # scroll the card list
    await pg.evaluate("() => { const L = document.getElementById('ml-load'); L.scrollTop = L.scrollHeight; }")
    await asyncio.sleep(0.4); await pg.screenshot(path=f'{OUT}/{mode}-4-scrolled.png')
    if a['more']:
        await pg.tap('#ml-more'); await asyncio.sleep(0.3)
        n_after = await pg.evaluate("() => document.querySelectorAll('.ml-card').length")
        await pg.evaluate("() => { const L = document.getElementById('ml-load'); L.scrollTop = L.scrollHeight; }")
        await asyncio.sleep(0.3); await pg.screenshot(path=f'{OUT}/{mode}-5-older.png')
    else: n_after = None
    await pg.evaluate("() => { document.getElementById('ml-load').scrollTop = 0; }")
    await asyncio.sleep(0.3)
    await pg.tap('#ml-go'); await asyncio.sleep(0.6)
    p1 = await pg.evaluate("() => ({t: window.museLive.time(), load: !!document.getElementById('ml-load'), ui: getComputedStyle(document.getElementById('ml-ui')).display, badge: document.getElementById('ml-badge').children.length})")
    await asyncio.sleep(3.0)
    p2 = await pg.evaluate("() => window.museLive.time()")
    await pg.screenshot(path=f'{OUT}/{mode}-6-playing.png')
    geo = await pg.evaluate("""() => { const r = e => { const b = document.getElementById(e); if (!b) return null; const q = b.getBoundingClientRect(); return [Math.round(q.top), Math.round(q.bottom)]; };
        const s = document.getElementById('stage').getBoundingClientRect(); return {stage: [Math.round(s.top), Math.round(s.bottom)], ui: r('ml-ui'), badge: r('ml-badge'), h: innerHeight}; }""")
    res = dict(mode=mode, load_s=round(load_s, 1), shots=shots, at_ready=a, t_after_3s_waiting=a2, cards_after_more=n_after,
               after_play=p1, t_after_play_3s=p2, geo=geo, errors=[l for l in log if 'error' in l.lower()][:8])
    print(json.dumps(res))
    await b.close()

async def main():
    async with async_playwright() as p:
        for m in modes: await run(p, m)
asyncio.run(main())
