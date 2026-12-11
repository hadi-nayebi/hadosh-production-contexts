"""P063 phone-size check of the voice-mode controls (loading page + paused controls). Local site, no internet."""
import asyncio, sys, json, time, os, mimetypes
from urllib.parse import urlparse, unquote
from playwright.async_api import async_playwright
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), os.environ.get('SITE', 'site'))
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
modes = sys.argv[2].split(',') if len(sys.argv) > 2 else ['port', 'land']
QS = sys.argv[3] if len(sys.argv) > 3 else ''

async def run(p, mode):
    w, h = (412, 915) if mode == 'port' else (915, 412)
    b = await p.chromium.launch(executable_path=os.environ.get('CHROME_BIN'), args=['--autoplay-policy=no-user-gesture-required', '--no-sandbox'])
    ctx = await b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=2, is_mobile=True, has_touch=True, service_workers='block')
    async def serve(route):
        f = os.path.realpath(os.path.join(ROOT, unquote(urlparse(route.request.url).path).lstrip('/')))
        if not os.path.isfile(f): return await route.fulfill(status=404, body='nf')
        await route.fulfill(status=200, body=open(f, 'rb').read(), headers={'content-type': mimetypes.guess_type(f)[0] or 'application/octet-stream'})
    await ctx.route('https://muse.test/**', serve)
    pg = await ctx.new_page(); log = []
    pg.on('console', lambda m: log.append(m.type + ': ' + m.text))
    pg.on('pageerror', lambda e: log.append('PAGEERROR ' + str(e)))
    t0 = time.time(); await pg.goto('https://muse.test/test.html' + QS)
    for i in range(1200):
        await asyncio.sleep(0.5)
        st = await pg.evaluate("() => ({ready: !!(window.museLive && window.museLive.ready), err: window.museError || null})")
        if st['err'] or st['ready']: break
        if i % 60 == 0: print(mode, 'loading', i // 2, 's', await pg.evaluate("() => (document.getElementById('ml-load-t')||{}).textContent"), flush=True)
    res = {'mode': mode, 'load_s': round(time.time() - t0, 1), 'err': st['err']}
    await asyncio.sleep(0.8)
    q = "() => ({voice: window.museLive.voice(), url: location.search, radios: [...document.querySelectorAll('#ml-vm button')].map(b => [b.textContent, b.getAttribute('aria-checked'), Math.round(b.getBoundingClientRect().height), Math.round(b.getBoundingClientRect().width)]), note: (document.querySelector('#ml-vm .note')||{}).textContent, vbtn: (document.getElementById('ml-voice')||{}).textContent, vbtnShown: getComputedStyle(document.getElementById('ml-voice')).display})"
    res['ready'] = await pg.evaluate(q)
    await pg.screenshot(path=f'{OUT}/{mode}-1-loading.png')
    btn = pg.locator('#ml-vm button[data-vm="ravi"]')
    if await btn.count():
        await btn.tap(); await asyncio.sleep(1.5)
        res['after_tap_ravi'] = await pg.evaluate(q)
        await pg.screenshot(path=f'{OUT}/{mode}-2-ravi-chosen.png')
    res['hit_go'] = await pg.evaluate("() => { const r = document.getElementById('ml-go').getBoundingClientRect(); const e = document.elementFromPoint(r.x + r.width/2, r.y + r.height/2); return [e && (e.id || e.tagName), Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height)]; }")
    try: await pg.tap('#ml-go', timeout=8000); res['go_tap'] = 'tap'
    except Exception as e: res['go_tap'] = 'tap failed: ' + str(e).split(chr(10))[0][:120]; await pg.evaluate("() => document.getElementById('ml-go').click()")
    await asyncio.sleep(2.5)
    res['playing'] = await pg.evaluate("() => ({t: window.museLive.time(), voice: window.museLive.voice()})")
    await pg.evaluate('() => window.museLive.pause()'); await pg.tap('#ml-wrap') if False else None; await asyncio.sleep(0.8)
    await pg.screenshot(path=f'{OUT}/{mode}-3-paused-controls.png')
    res['paused'] = await pg.evaluate(q)
    await pg.tap('#ml-voice', timeout=8000); await asyncio.sleep(1.5)
    res['after_toggle'] = await pg.evaluate(q)
    await pg.screenshot(path=f'{OUT}/{mode}-4-toggled.png')
    # switch while playing: keeps time
    await pg.evaluate('() => window.museLive.play()'); await asyncio.sleep(1.0)
    t1 = await pg.evaluate("() => window.museLive.time()")
    await pg.evaluate("() => window.museLive.setVoice('ravi')"); await asyncio.sleep(1.0)
    t2 = await pg.evaluate("() => window.museLive.time()")
    res['switch_while_playing'] = {'t_before': round(t1, 2), 't_after_1s': round(t2, 2), 'voice': await pg.evaluate("() => window.museLive.voice()")}
    res['log'] = [l for l in log if 'error' in l.lower() or 'PAGEERROR' in l][:8]
    await b.close(); return res

async def main():
    async with async_playwright() as p:
        for m in modes: print(json.dumps(await run(p, m)), flush=True)
asyncio.run(main())
