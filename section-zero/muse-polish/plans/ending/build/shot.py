from playwright.sync_api import sync_playwright
import sys
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/opt/hatch/bin/hatch-chromium-sandbox',args=['--no-sandbox','--disable-dev-shm-usage','--force-color-profile=srgb','--disable-gpu']); pg=b.new_page(viewport={'width':1080,'height':1920})
    for k in 'ABC':
        pg.goto(f'file:///home/hatch/workspace/section-zero/polish/plans/ending/build/option_{k}.html'); pg.wait_for_timeout(300)
        h=pg.evaluate('document.body.scrollHeight'); print(k,h)
        pg.screenshot(path=f'/home/hatch/workspace/your_files/section-zero/ending/ending_option_{k}.png',full_page=True)
    b.close()
