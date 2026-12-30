"""Sound-only regression checks. Use a private disposable directory. No Blender frames render."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import tempfile
import time
import wave
import numpy as np
if __package__:
    from . import HERE,read,cues,navigation,clock,require,wav_hash
    from .mix import compile_mix, digest, verify_media, resolve, validate_cues
    from .packet_audio import verify_film
else:
    from __init__ import HERE,read,cues,navigation,clock,require,wav_hash
    from mix import compile_mix, digest, verify_media, resolve, validate_cues
    from packet_audio import verify_film


def changed(a,b,expected):
    result = dict(first=None,last=None,changed_samples_per_channel=[0,0],worst=0,outside=0)
    with wave.open(str(a),'rb') as x,wave.open(str(b),'rb') as y:
        require(x.getparams() == y.getparams(), 'Changed mix format')
        for i in range(0,x.getnframes(),48000):
            p,q = [np.frombuffer(z.readframes(48000),'<i2').reshape(-1,2) for z in (x,y)]
            d = np.abs(p.astype(np.int32)-q)
            result['worst'] = max(result['worst'], int(d.max()))
            for ix in range(2):
                result['changed_samples_per_channel'][ix] += int(np.count_nonzero(d[:,ix]))
            idx = np.flatnonzero(d.max(axis=1))+i
            if len(idx):
                if result['first'] is None: result['first'] = int(idx[0])
                result['last'] = int(idx[-1])
                inside = np.zeros(len(idx),dtype=bool)
                for start,stop in expected:
                    inside |= (idx>=start)&(idx<stop)
                result['outside'] += int((~inside).sum())
    require(result['outside'] == 0,'Sound changed outside the forecast intervals')
    require(all(result['changed_samples_per_channel']), 'No audible control effect')
    return result


def test():
    spec, block, n = clock()
    manifest = read('stems.json')
    for media in manifest['media']:
        verify_media(media)
    require(wav_hash(HERE/'Chapter2.wav') == read('mix.json')['pcm_sha256'], 'Current WAV differs')
    require(read('gain.json') == read('mix.json')['edits'], 'Unapplied gain changes')
    by_name = validate_cues()
    nav = navigation()
    rows = cues()
    require(len(nav) == 100 and len(rows)==97, 'Clock inventory')
    tally = sum(r['timing']=='authored' for r in rows)
    require(tally==45 and sum(r['kind']=='score' for r in rows)==2, 'Missing original cues')
    require(sum(1 for r in rows if r['timing']=='authored' and
                (r['start_sample']//block+2,r['beat']) in nav)==8, 'Speech rounded to a marker')
    require(by_name['B079.1/01']['start_sample']//block+1==8327 and (8328,'B079.1') in nav,
            'Physical entrance and editorial marker drifted')
    require(by_name['B082.8/01']['start_sample']//block+1==11416, 'Final line')
    report=dict(markers=len(nav),authored=tally,approximate=len(rows)-tally,
                samples=n,first_program_sample=spec['program_offset']*block)
    tests = []
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        dest = work/'trial'
        initial = compile_mix([],dest)
        require(initial['mode']=='cold', 'Expected independent build')
        report['cold'] = initial
        original = digest(dest/'Chapter2.wav')
        edits = [
            dict(track='mix',start_sample=6689603,stop_sample=6713597,gain_db=-2.0,fade_samples=480),
            dict(track='voice',event='B078/01',gain_db=-1.2,fade_samples=512),
            dict(track='score',event='B082.7/01',gain_db=-3,fade_samples=960),
            dict(track='voice',event='B059.1/02',gain_db=-3,fade_samples=512)]
        try:
            compile_mix(edits,dest,fault=True)
            raise AssertionError('Fault did not stop promotion')
        except InterruptedError:
            require(digest(dest/'Chapter2.wav') == original, 'Damaged last approved mix')
        report['interrupted_write_rejected'] = True
        edits.append(dict(track='voice',event='B049/01',gain_db=-2.5,fade_samples=480))
        edits.append(dict(track='score',start_sample=4044624,stop_sample=4150000,gain_db=-2.5,fade_samples=960))
        disabled = dict(track='missing',event='B049/01',gain_db=-1,fade_samples=480)
        for bad in ([disabled],[edits[0],edits[0]], [dict(edits[0],stop_sample=n+1)],
                    [dict(edits[0],gain_db=float('nan'))],[dict(edits[0],fade_samples=2**30)]):
            try:
                resolve(bad)
                raise AssertionError('Unsafe edit accepted')
            except ValueError: pass
        report['invalid_plans_rejected'] = 5
        for change in ([edits[0]],edits):
            forecast = compile_mix(change,dest,dry=True)
            live = compile_mix(change,dest)
            require(live['mode']=='local' and live['picture_frames_to_render']==[] and
                    live['changed_sample_intervals']==forecast['changed_sample_intervals'],'Wrong forecast')
            with tempfile.TemporaryDirectory(dir=work) as cold:
                clean = compile_mix(change,cold)
                require(live['pcm_sha256']==clean['pcm_sha256'],'Incremental result differs from cold')
            cache = compile_mix(change,dest)
            require(cache['mode']=='cached','No cache hit')
            review = {}
            if not read('gain.json'):
                review = changed(HERE/'Chapter2.wav',dest/'Chapter2.wav',
                                 [[x['start_sample'],x['stop_sample']] for x in resolve(change)])
            tests.append(dict(requests=change,forecast=forecast,incremental=live,uncached=clean,cache=cache,
                              comparison=review))
        report['trials']=tests
        report['undo']=compile_mix([],dest)
        require(original==digest(dest/'Chapter2.wav'),'Undo drift')
        with (dest/'Chapter2.wav').open('r+b') as p:
            p.seek(1024*1024)
            c=p.read(1)
            p.seek(-1,1)
            p.write(bytes([c[0]^1]))
        report['same_size_damage_repaired']=compile_mix([],dest)
        require(report['same_size_damage_repaired']['mode']=='cold' and
                digest(dest/'Chapter2.wav')==original,'Bad repair')
    if not read('gain.json') and (HERE/'media/Listening.m4a').is_file():
        report['aac'] = verify_film(HERE/'media/Listening.m4a')
    return report


if __name__ == '__main__':
    print(json.dumps(test(),indent=2))
