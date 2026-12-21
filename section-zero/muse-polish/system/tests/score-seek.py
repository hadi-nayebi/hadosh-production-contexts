"""Verify actual score audio at inserted joins. See seek.py for browser setup."""
import argparse
import asyncio
import hashlib
import os
import sys
from pathlib import Path

from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from capture.test_score import player, spec

# A constant source makes every PCM sample equal to the interpolated bus gain.
SEEK = """async () => {
  const music = {asset:'test', grid:{bar_s:1, beat_s:0.25, downbeat_s:0},
    edits:[{at:0, bars:[1,1]}], gainKeys:[[0,.1],[.01,.45],[.02,.2],[.05,.8]]};
  const render = async index => {
    const c = new OfflineAudioContext(1, 2400-index, 48000);
    const test = c.createBuffer(1, 2400, 48000);
    test.getChannelData(0).fill(1);
    await MuseAudio.buildGraph(c, {duration:.05,music}, {test}, index/48000, 0, c.destination);
    return (await c.startRendering()).getChannelData(0);
  };
  const ref = await render(0);
  if (Math.abs(ref[480]-.45)>1e-5) throw Error('silent or invalid reference');
  let worst = 0;
  for (const i of [1, 144, 479, 480, 911, 2352]) {
    const pcm = await render(i);
    for (let j = 0; j < pcm.length; j++) worst = Math.max(worst,Math.abs(pcm[j]-ref[i+j]));
  }
  return worst;
}"""

SEAMS = """async ({audio, voice_modes, music, joins}) => {
  const result = [];
  for (const join of joins) {
    const film = {duration:join+2, music, audio, voice_modes};
    for (const mode of [null, ...Object.keys(voice_modes.modes)]) {
      // Use clip times to drive the actual voice ducking. Decode the score
      // alone so narration and effects cannot mask an accidental drop-out.
      const spec = mode ? MuseAudio.applyVoiceMode(film, mode).spec : {...film, audio:[]};
      const c = new OfflineAudioContext(2, 192000, 48000);
      await MuseAudio.buildGraph(c, spec, {[music.asset]:window.score}, join-2, 0, c.destination);
      const pcm = await c.startRendering(), l = pcm.getChannelData(0), r = pcm.getChannelData(1);
      const rms = (a,b) => {
        let sum = 0;
        for (let i = a; i < b; ++i) sum += l[i]**2 + r[i]**2;
        return 10 * Math.log10(sum / (2 * (b-a)));
      };
      const bins = [];
      for (let i = 0; i < l.length; i += 2400) bins.push(rms(i,i+2400));
      const step = n => rms(96000,96000+n) - rms(96000-n,96000);
      result.push({join, mode, min:Math.min(...bins), step400:step(19200), step1000:step(48000)});
    }
  }
  return result;
}"""


async def run(assets):
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
        page = await browser.new_page()
        await page.add_script_tag(path=ROOT/'compiler/v2/audio.js')
        err = await page.evaluate(SEEK)
        assert err < 1e-5, err
        print('Worst gain error across six seeks', err)
        for extra, count in ((100, 1), (600, 4)):
            film = player(spec(extra))
            music = film['music']
            asset = film['assets'][music['asset']]
            path = assets / Path(asset['src']).relative_to('assets')
            assert hashlib.sha256(path.read_bytes()).hexdigest() == asset['sha256']
            if extra == 100:
                await page.route('https://score.test/source', lambda route: route.fulfill(
                    path=path, headers={'Access-Control-Allow-Origin': '*'}))
                await page.evaluate("""async () => {
                  const c = new OfflineAudioContext(2, 1, 48000);
                  const data = await (await fetch('https://score.test/source')).arrayBuffer();
                  window.score = await c.decodeAudioData(data);
                }""")
            joins = [e['at'] for e in music['edits'][2:2+count]]
            rows = await page.evaluate(SEAMS, dict(audio=film['audio'], voice_modes=film['voice_modes'],
                                                   music=music, joins=joins))
            assert len(rows) == count * (1+len(film['voice_modes']['modes']))
            for row in rows:
                assert row['min'] > -100, row
                if row['mode'] is None:
                    assert max(abs(row['step400']), abs(row['step1000'])) <= 3, row
                    print(f"+{extra}s at {row['join']}s, RMS steps over 400ms and 1s "
                          f"{row['step400']:+.2f} dB and {row['step1000']:+.2f} dB")
        await browser.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--assets', type=Path, default=ROOT/'scenes/assets')
    asyncio.run(run(parser.parse_args().assets.resolve()))
