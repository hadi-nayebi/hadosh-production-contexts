import asyncio,time
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/hatch/bin/hatch-chromium-sandbox',args=['--no-sandbox','--disable-dev-shm-usage']); pg=await b.new_page(viewport={'width':412,'height':915},device_scale_factor=1)
        errs=[]; pg.on('pageerror',lambda e: errs.append(str(e))); pg.on('console',lambda m: m.type=='error' and errs.append(m.text))
        t0=time.time(); await pg.goto('https://hadi-nayebi.github.io/section-zero/?t=B024',wait_until='domcontentloaded')
        await pg.wait_for_timeout(8000); await pg.screenshot(path='live_loading.png')
        for i in range(60):
            txt=await pg.evaluate("document.body.innerText")
            btn=await pg.query_selector('text=/^\\s*Play\\s*$/i')
            if btn and await btn.is_visible(): break
            await pg.wait_for_timeout(5000)
        print('load s',round(time.time()-t0),'play visible',bool(btn))
        await pg.screenshot(path='live_ready.png')
        if btn: await btn.click(); await pg.wait_for_timeout(4000); await pg.screenshot(path='live_play1.png'); await pg.wait_for_timeout(3000); await pg.screenshot(path='live_play2.png')
        print('header:',[l for l in (await pg.evaluate("document.body.innerText")).split('\n') if 'v3' in l][:3])
        print('errors',errs[:5]); await b.close()
asyncio.run(main())
