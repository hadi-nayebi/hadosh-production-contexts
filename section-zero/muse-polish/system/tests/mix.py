"""Compare two real 48 kHz Web Audio mixes, including the first two seconds of Unit 5.

Use --reference /path/to/Muse/system and optionally --assets /path/to/shared/assets.
Each source is checked against the SHA-256 in the respective cut before rendering.
"""
import argparse
import asyncio
import hashlib
import mimetypes
import os
from pathlib import Path

from aiohttp import web
from playwright.async_api import async_playwright


MIX = """async ([project, mode, probe]) => {
  const url = new URL('/'+project+'/scenes/section-zero-b001-035.final.json', location.href).href;
  const scene = await MuseScene.resolveIncludes(await (await fetch(url)).json(),url);
  const end = scene.beats.find(b=>b.id==='B048').end;
  if (end!==336.307255 || scene.units[3].end!==end) throw Error('Unit 4 handoff');
  const selected = MuseAudio.applyVoiceMode(scene,mode);
  if (selected.silent.length) throw Error('Missing selected voices');
  const limit=end+2, all=selected.spec.audio;
  const prefix=all.filter(c=>c.time[0]<end);
  if (prefix.length!==57 || prefix.filter(c=>c.voiceKey).length!==55) throw Error('Unexpected sound inventory');
  const clips=all.filter(c=>c.time[0]<limit+1);
  if (clips.length!==58) throw Error('Unexpected exit coverage');
  const kept=new Set(clips.map(c=>c.id));
  const restricted={...scene,audio:scene.audio.filter(c=>kept.has(c.id))};
  const fullGain=MuseAudio.musicEnvelope(scene.music,all);
  const cutGain=MuseAudio.musicEnvelope(scene.music,clips);
  for (let i=0; i<=Math.ceil(limit*100); i++)
    if (fullGain(i/100)!==cutGain(i/100)) throw Error('Ducking changed at '+i/100);
  const ids=[...new Set([...clips.map(c=>c.asset),scene.music.asset])];
  if (probe) return ids.map(id=>[scene.assets[id].src,scene.assets[id].sha256]);
  const buf=await MuseAudio.renderOffline(restricted,url,{sampleRate:48000,voice:mode,from:0,to:limit});
  if (buf.numberOfChannels!==2 || buf.sampleRate!==48000 || Math.abs(buf.duration-limit)>1/48000)
    throw Error('Unexpected format or length');
  const results=[];
  for(let i=0;i<2;i++) {
    const pcm=buf.getChannelData(i), original=window.original?.getChannelData(i);
    let peak=0, max=0, sum=0;
    if (original && original.length!==pcm.length) throw Error('Different lengths');
    for (let k=0;k<pcm.length;k++) {
      peak=Math.max(peak,Math.abs(pcm[k]));
      const d=original ? Math.abs(pcm[k]-original[k]) : 0;
      max=Math.max(max,d);
      sum+=d*d;
    }
    if (!(peak>0 && Number.isFinite(peak) && max<=0.000001)) throw Error('Invalid or changed PCM '+max);
    results.push({peak,max,rmsError:Math.sqrt(sum/pcm.length),frames:pcm.length});
  }
  if (!window.original) window.original=buf;
  return results;
}"""


async def run(args):
    roots = {'ref': args.reference.resolve(), 'work': Path(__file__).resolve().parents[1]}
    media = {k: (args.assets or v / 'scenes/assets').resolve() for k,v in roots.items()}

    async def serve(req):
        key, rel = req.match_info['key'], req.match_info['rel']
        if key not in roots:
            raise web.HTTPNotFound()
        if not rel:
            return web.Response(text='<!doctype html><title>Mix check</title>',content_type='text/html')
        if rel.startswith('scenes/assets/'):
            base, rel = media[key], rel.removeprefix('scenes/assets/')
        elif rel.startswith(('scenes/','compiler/v2/')):
            base = roots[key]
        else:
            raise web.HTTPNotFound()
        path = (base / rel).resolve()
        if not path.is_relative_to(base) or not path.is_file():
            raise web.HTTPNotFound()
        return web.Response(body=path.read_bytes(),content_type=mimetypes.guess_type(rel)[0] or 'application/octet-stream')

    app = web.Application()
    app.router.add_get('/{key}/{rel:.*}',serve)
    runner = web.AppRunner(app)
    await runner.setup()
    try:
        await web.TCPSite(runner,'127.0.0.1',0).start()
        async with async_playwright() as pw:
            browser = await pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
            for mode in ['mixed','ravi']:
                page = await browser.new_page()
                await page.goto(f'http://127.0.0.1:{runner.addresses[0][1]}/ref/')
                reference = None
                for key in ['ref','work','ref']:
                    for name in ['player','audio']:
                        await page.add_script_tag(url=f'/{key}/compiler/v2/{name}.js')
                    assets = await page.evaluate(MIX,[key,mode,True])
                    if reference is not None and reference != assets:
                        raise AssertionError('Sound paths or file hashes differ')
                    reference = assets
                    for src,digest in assets:
                        path=(media[key] / src.removeprefix('assets/')).resolve()
                        if not path.is_relative_to(media[key]) or hashlib.sha256(path.read_bytes()).hexdigest()!=digest:
                            raise AssertionError(src)
                    print(mode,key,await page.evaluate(MIX,[key,mode,False]),flush=True)
                await page.close()
            await browser.close()
    finally:
        await runner.cleanup()


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--reference',type=Path,required=True)
    parser.add_argument('--assets',type=Path)
    asyncio.run(run(parser.parse_args()))
