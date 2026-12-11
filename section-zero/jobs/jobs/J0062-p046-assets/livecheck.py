import asyncio, json, sys
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/opt/hatch/bin/hatch-chromium-sandbox', args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu'])
        pg = await b.new_page(viewport={'width':412,'height':915}, device_scale_factor=1)
        fails=[]
        pg.on('requestfailed', lambda r: fails.append(('FAILED', r.url[-110:], r.failure)))
        pg.on('response', lambda r: fails.append((r.status, r.url[-110:])) if r.status>=400 else None)
        await pg.goto('https://hadi-nayebi.github.io/section-zero/' + (sys.argv[1] if len(sys.argv)>1 else ''), timeout=60000, wait_until='domcontentloaded')
        for i in range(60):
            await asyncio.sleep(5)
            ml = await pg.evaluate('window.museLive || null')
            if ml: break
        await asyncio.sleep(3)
        await pg.screenshot(path='loaded.png')
        msg = await pg.evaluate("(document.getElementById('ml-msg')||{}).textContent || ''")
        print(json.dumps({'museLive': ml, 'msg': msg, 'bad': fails[:20], 'nbad': len(fails)}, indent=1))
        await b.close()
asyncio.run(main())
