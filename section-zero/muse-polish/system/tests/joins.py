"""Render actual edits in memory using the player, the first four units and real media."""
from seek import ROOT, ENTRY, RENDER, HOOK, argparse, asyncio, hashlib, json, mimetypes, os, Path, web, async_playwright


async def run(args):
    media = (args.assets or ROOT / 'scenes/assets').resolve()
    if args.out:
        args.out.mkdir(exist_ok=True, parents=True)
    actual, used, errors = {}, set(), []
    # Move B043 after B046, remove U4-S5, move a single image on B014.
    scenes = ROOT / 'scenes/section-zero'
    def read(rel):
        return json.loads((scenes / rel).read_text())
    a, b, c, u = [read(p) for p in ('scenes/U4-S3.json', 'scenes/U4-S4.json',
                                     'scenes/U2-S2.json', 'unit-04.json')]
    assert a[0]['beats'][1]['id'] == 'B043'
    b[0]['beats'].insert(1, a[0]['beats'].pop(1))
    assert u['scenes'].pop()['$include'].endswith('/U4-S5.json')
    x = next(t for t in c[0]['beats'] if t['id'] == 'B014')
    x['visual']['adjust'] = {'rank-print-galleon':{'x':[[0,0],[1,50]],'opacity':0.8}}
    edits = {'scenes/U4-S3.json':a, 'scenes/U4-S4.json':b, 'scenes/U2-S2.json':c, 'unit-04.json':u}
    edits = {'/scenes/section-zero/'+key: value for key, value in edits.items()}

    async def serve(request):
        name = request.path
        if name in edits:
            return web.json_response(edits[name])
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
                            headers={'Cache-Control':'public,max-age=300'})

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
            page = await browser.new_page(viewport={'width':1280,'height':720}, device_scale_factor=1)
            page.on('pageerror', lambda err: errors.append(str(err)))
            inventory = ['/scenes/assets/' + p.relative_to(media).as_posix()
                         for p in media.rglob('*') if p.is_file()]
            await page.add_init_script(('window.inventory='+json.dumps(inventory)+';' if args.assets else '')+HOOK)
            await page.goto(f'http://127.0.0.1:{port}/compiler/v2/player.html?capture=1&scene=../../scenes/{ENTRY}',
                            wait_until='domcontentloaded')
            await page.wait_for_function('window.museReady || window.museError', timeout=180000)
            if await page.evaluate('window.museError'):
                raise RuntimeError(await page.evaluate('museError'))
            expected, beats, linked, seam, voices = await page.evaluate("""() => {
              const {assets,beats,audio} = museFilm.spec;
              return [Object.fromEntries(Object.values(assets).map(a=>['/scenes/'+a.src,a.sha256])),
                Object.fromEntries(beats.map(b=>[b.id,b.start])),
                beats.filter(b=>b.timing.blend_s).map(b=>b.id), beats.filter(b=>b.bridge),
                audio.filter(c=>c.beat==='B048')];
            }""")
            assert linked == ['B044','B043','B047'], linked
            assert len(seam)==1 and not voices and seam[0]['bridge']['rig']=='screen-entry'
            assert abs(seam[0]['end'] - beats['B049']) < 1e-6 and beats['B049']==336.307255
            async def render(label,times):
                paths = await page.evaluate(RENDER,times)
                bad = [x for x in paths if not expected.get(x) or expected[x] != actual.get(x)]
                if bad or errors:
                    raise AssertionError((label,bad,errors))
                used.update(paths)
                image = await page.screenshot()
                if args.out:
                    (args.out / (label + '.png')).write_bytes(image)
                return image
            for key in ['B014','B013','B014','B015']:
                await render(key,[beats[key]+1.25])
                value = await page.evaluate("""document.querySelector('[data-id="rank-print-galleon"]').style.translate""")
                assert (value.startswith('50px') if key=='B014' else not value), (key,value)
            for key in linked:
                t = beats[key]
                start = await render(key+'-pre',[t-0.000001])
                first = await render(key+'-start',[t])
                assert first==start, 'hard cut at '+key
                mid = await render(key+'-mid',[t+.04,t+.08,t+.12])
                assert first!=mid
                end = await render(key+'-end',[t+.24])
                assert mid!=end
                again = await render(key+'-seek',[t+2,t+.12])
                assert mid==again, 'seek mismatch at '+key
                print(key,'continuous entry and repeatable dissolve',flush=True)
            for i,dt in enumerate((0,1,2,3,4,4.1)):
                t=seam[0]['start']+dt
                one = await render(f'exit-{i}',[t])
                two = await render(f'exit-{i}-seek',[beats['B042'],t])
                assert one==two, 'bridge seek '+str(i)
            print('Silent screen entry, Unit 5, isolated prop and',len(used),'verified assets passed.')
            await browser.close()
    finally:
        await runner.cleanup()


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--assets',type=Path)
    p.add_argument('--out',type=Path)
    asyncio.run(run(p.parse_args()))
