"""Insert one approved Patrol-through-speed pickup in a fresh Unit 7 audio tree."""
import argparse, hashlib, json, shutil
from pathlib import Path
import numpy as np
from scipy.io import wavfile
import mix07

ROOT = Path(__file__).resolve().parent
HZ, TICK = 48000, 480
LINE = "Patrol. Other boats point toward sport and transport."
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def read(p):
    return json.loads(p.read_text(encoding='utf8'))

def source(p):
    rate, x = wavfile.read(p)
    assert rate == HZ and x.ndim == 1 and x.dtype.kind == 'i'
    return x.astype(float) / 2**(8*x.itemsize-1)

def quiet(x):
    assert len(x) and np.mean(x*x) < 1.e-5, 'Pick a silent cut, clear of consonants'

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('wav', type=Path, help='trimmed mono 48 kHz integer PCM')
    parser.add_argument('timings', type=Path, help='measured word boundaries and splice points')
    parser.add_argument('out', type=Path, help='new audio-work folder beside the candidate filmwork')
    args = parser.parse_args()
    out = args.out.resolve()
    assert not out.exists() and not out.is_relative_to(ROOT)
    old = read(ROOT/'cues07.json')
    cfg = read(ROOT/'speech.json')
    assert digest(ROOT/'speech.json') == '6b408c82e99282b05f15d3c5c073daee9deadffaaba911f548b82e7df11ffa05'
    assert digest(ROOT/'cues07.json') == '9fa851d135446bb71f62d9656cf417f2f3f7307f9ae84772f43958ccb36c320a'
    assert old['sha256'] == digest(ROOT/'Unit-07.wav')
    a,b,next_beat = old['beats'][15:18]
    assert [z['id'] for z in (a,b,next_beat)] == ['B074','B078','B078.1']
    start = a['start_sample']
    stop = next_beat['start_sample']
    first,second = cfg['beats'][15:17]
    before = first['text'].split()
    assert before[-1] == 'Patrol.' and before[-2].lower() == 'origin.'
    new = read(args.timings)
    assert digest(args.wav) == new['sha256']
    assert new['text'].split() == LINE.split()+second['text'].split()
    words = new['words_10ms']
    assert len(words) == len(new['text'].split())
    body = source(args.wav)
    cursor = 0
    for lo,hi in words:
        assert isinstance(lo,int) and isinstance(hi,int)
        assert cursor <= lo < hi <= len(body)//TICK
        cursor = hi
    split = new['split_tick']
    first_count = len(LINE.split())
    assert words[first_count-1][1] < split < words[first_count][0]
    quiet(body[(split-1)*TICK:(split+1)*TICK])
    retained = new['retain_ticks']
    offset = new['insert_tick']
    assert first['words_10ms'][-2][1] < retained < first['words_10ms'][-1][0]
    assert offset >= retained and start+(offset+split)*TICK < stop
    prior = ROOT/first['path']
    assert digest(prior) == first['sha256']
    prefix = source(prior)[:retained*TICK]
    quiet(prefix[-TICK:])
    quiet(body[:TICK])
    quiet(body[-TICK:])
    prefix[-TICK:] *= np.cos(np.linspace(0,np.pi/2,TICK))**2
    gain = 10**(new.get('trim_db',0.)/20)
    assert np.isfinite(gain) and 0 < gain <= 8
    one = np.concatenate((prefix,np.zeros((offset-retained)*TICK),body[:split*TICK]*gain))
    two = body[split*TICK:]*gain
    size_at = start + len(one)
    # There is no stretch or truncation. A long read needs a fresh timing edit.
    assert stop-size_at-len(two) >= HZ*.28, 'Retain a breath before the water example'
    first['text'] = ' '.join(before[:-1])+' '+LINE
    first['captions'] = [' '.join(before[:-1])+'\nPatrol.', 'Other boats point toward\nsport and transport.']
    first['words_10ms'] = first['words_10ms'][:-1]+[[lo+offset,hi+offset] for lo,hi in words[:first_count]]
    first['after'] = 0.
    second['words_10ms'] = [[lo-split,hi-split] for lo,hi in words[first_count:]]
    second['after'] = (stop-size_at-len(two))/HZ
    second['gain_db'] = first['gain_db']
    assert 71.4 <= size_at/HZ <= 73.0
    assert (size_at+second['words_10ms'][3][0]*TICK)/HZ < 74.04
    shutil.copytree(ROOT,out)
    # Keep the exact source and alignment separate from both edited cues.
    work = out/'pickup'
    work.mkdir()
    shutil.copyfile(args.wav,work/'read.wav')
    shutil.copyfile(args.timings,work/'alignment.json')
    (work/'original-speech.json').write_bytes((ROOT/'speech.json').read_bytes())
    # Preserve the already approved signed stereo score, including its exact
    # rounding. Re-evaluating a cosine envelope may differ at a half-LSB.
    assert digest(ROOT/'Unit-07.wav') == 'e530997f73c19a2e9d98f25cf850f1855b8078eb7d014371d92d0f38e54ba32e'
    assert digest(ROOT/'Unit-07-voice.wav') == '8a86f624a2bbded20474257742a89b3907aab04635a1fd7cee6af052ce0a26e8'
    hz,mix = wavfile.read(ROOT/'Unit-07.wav')
    rate,dry = wavfile.read(ROOT/'Unit-07-voice.wav')
    assert hz == rate == HZ and mix.shape == dry.shape == (3160*1600,2)
    assert mix.dtype == dry.dtype == np.int16
    residual = mix.astype(np.int32) - dry
    assert np.max(np.abs(residual)) < 32768
    packed = residual.astype('<i2').tobytes()
    assert hashlib.sha256(packed).hexdigest() == mix07.SCORE_PCM
    (work/'score.s16le').write_bytes(packed)
    for beat,pcm in [(first,one),(second,two)]:
        assert np.max(np.abs(pcm)) < 1
        dst = work/(beat['id']+'.wav')
        wavfile.write(dst,HZ,np.rint(pcm*2147483647).astype(np.int32))
        beat.update(samples=len(pcm),path=dst.relative_to(out).as_posix(),sha256=digest(dst))
        beat.pop('source_samples',None)
    (out/'speech.json').write_text(json.dumps(cfg,indent=2,ensure_ascii=False)+'\n')
    mix07.HOME = out
    mix07.main()
    timeline = read(out/'cues07.json')
    assert timeline['frames'] == old['frames'] == 3160
    assert timeline['beats'][:15] == old['beats'][:15] and timeline['beats'][17:] == old['beats'][17:]
    assert timeline['beats'][16]['start_sample'] == size_at
    for name in ['Unit-07.wav','Unit-07-voice.wav']:
        hz,x = wavfile.read(ROOT/name)
        rate,y = wavfile.read(out/name)
        assert hz == rate == HZ and x.shape == y.shape == (3160*1600,2)
        assert np.array_equal(x[:start],y[:start]) and np.array_equal(x[stop:],y[stop:])
    print('Two changed cues. Run prep.py in the candidate filmwork folder before building.')

if __name__ == '__main__':
    main()
