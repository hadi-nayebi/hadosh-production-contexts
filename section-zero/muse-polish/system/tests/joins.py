"""Render actual edits in memory using the player, the first four units and real media."""
from seek import ROOT, ENTRY, RENDER, HOOK, argparse, asyncio, hashlib, json, mimetypes, os, Path, web, async_playwright


async def run(args):
    media = (args.assets or ROOT / 'scenes/assets').resolve()
    if args.out:
        args.out.mkdir(exist_ok=True, parents=True)
    actual, used, errors = {}, set(), []
    # Move B043 after B046, remove U4-S5, move a single image on B014.
    edits = {}
    def read(name):
        url = '/scenes/' + name
        if url not in edits:
            edits[url] = json.loads((ROOT / 'scenes' / name).read_text())
        return edits[url]

    mounts = read(ENTRY)['composition']['units']
    units, scenes = {}, {}
    for i in (1, 3):
        source = mounts[i]['source']
        unit = read(source['$include']) if '$include' in source else source
        units[unit['unit']['id']] = unit
        for entry in unit['scenes']:
            scene, = read(entry['$include']) if '$include' in entry else [entry]
            scenes[scene['id']] = scene
    before, after = scenes['U4-S3']['beats'], scenes['U4-S4']['beats']
    assert before[1]['id'] == 'B043' and after[0]['id'] == 'B046'
    after.insert(1, before.pop(1))
    removed = units['U04']['scenes'].pop()
    assert (read(removed['$include'])[0] if '$include' in removed else removed)['id'] == 'U4-S5'
    x = next(t for t in scenes['U2-S2']['beats'] if t['id'] == 'B014')
    target = 'comparison-galleon-print'
    x['visual']['adjust'] = {target:{'x':[[0,0],[1,50]],'opacity':0.8}}

    async def serve(request):
        name = request.path
        if name in edits:
            return web.json_response(edits[name], headers={'Cache-Control':'no-store'})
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
            async def load():
                await page.goto(f'http://127.0.0.1:{port}/compiler/v2/player.html?capture=1&scene=../../scenes/{ENTRY}',
                                wait_until='domcontentloaded')
                await page.wait_for_function('window.museReady || window.museError', timeout=180000)
                if await page.evaluate('window.museError'):
                    raise RuntimeError(await page.evaluate('museError'))
            await load()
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
            async def prop_frames(label):
                frames = {}
                for key in ['B014','B013','B014','B015']:
                    image = await render(label+'-'+key,[beats[key]+1.25])
                    if key in frames:
                        assert image == frames[key], 'prop seek mismatch on ' + key
                    frames[key] = image
                    if key == 'B014':
                        # A dissolve may leave a second, hidden copy of the stage.
                        box = await page.locator('[data-id="' + target + '"]:visible').bounding_box(timeout=3000)
                        assert box and box['width'] > 0 and box['height'] > 0, 'hidden prop ' + target
                        left = box['x']
                return frames, left

            changed, moved_x = await prop_frames('edited')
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
            # Reload without the local adjustment. A CSS change on a hidden
            # instance can pass a style assertion without changing the picture.
            del x['visual']['adjust']
            await load()
            original, base_x = await prop_frames('original')
            assert abs(moved_x - base_x - 50) < 0.01, ('unexpected prop displacement', moved_x - base_x)
            assert changed['B014'] != original['B014'], 'prop did not move visibly'
            for key in ('B013','B015'):
                assert changed[key] == original[key], 'prop change leaked into ' + key
            print('B014 prop moved',round(moved_x-base_x,3),'screen pixels. B013 and B015 matched.')
            print('Silent screen entry, Unit 5, isolated prop and',len(used),'verified assets passed.')
            await browser.close()
    finally:
        await runner.cleanup()


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--assets',type=Path)
    p.add_argument('--out',type=Path)
    asyncio.run(run(p.parse_args()))
