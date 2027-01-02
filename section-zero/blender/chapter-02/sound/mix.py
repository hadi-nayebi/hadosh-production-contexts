"""Regenerate the editable chapter soundtrack from the continuous PCM and licensed project recordings.

From the chapter root, run python3 sound/mix.py --plan and python3 sound/mix.py.
Each gain record selects one event or a half-open integer sample range.
The delivery scene always reads one WAV. Mix generation never starts Blender.
"""
from __future__ import annotations
import argparse
import csv
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import time
import wave

import numpy as np

if __package__:
    from . import HERE, read, clock, cues, navigation, require, wav_hash
else:
    from __init__ import HERE, read, clock, cues, navigation, require, wav_hash


def digest(path):
    with path.open('rb') as fp:
        return hashlib.file_digest(fp, 'sha256').hexdigest()


def verify_media(path):
    manifest = read('stems.json')
    h = manifest['media'][path]
    require(digest(HERE / path) == h, f'Source changed or damaged: {path}')
    return HERE / path


def validate_cues():
    spec, block, samples = clock()
    ordered = cues()
    by_name = {}
    boundary = 0
    for row in ordered:
        a, b = row['start_sample'], row['stop_sample']
        name = row['event']
        require(name and name not in by_name and boundary <= a < b <= samples, f'Cue collision: {name}')
        require(row['kind'] in {'speech', 'score'} and row['timing'] in {'authored','approximate'}, name)
        by_name[name] = row
        boundary = b
    marks = navigation()
    require(all(1 <= f <= spec['frames'] and label for f, label in marks), 'Out of range marker')
    return by_name


def resolve(edits):
    """Expand named cue targets once. Timings and tracks are part of the revision identity."""
    registry = validate_cues()
    manifest = read('stems.json')
    spec, block, samples = clock()
    effect = []
    require(type(edits) is list, 'gain.json must contain a list')
    for edit in edits:
        require(type(edit) is dict, 'Expected one record per edit')
        keys = set(edit)
        fields = {'gain_db', 'fade_samples', 'track'}
        require(keys in (fields | {'event'}, fields | {'start_sample','stop_sample'}),
                'Use one event or both sample indices. Supply gain_db, fade_samples and track.')
        x = registry[edit['event']] if 'event' in edit else edit
        a,b = x['start_sample'], x['stop_sample']
        fade, gain, track = edit['fade_samples'], edit['gain_db'], edit['track']
        require(all(type(i) is int for i in (a,b,fade)) and 0 <= a < b <= samples and
                fade >= 0 and fade*2 <= b-a, 'Sample bounds or fade length')
        require(type(gain) in (int, float) and math.isfinite(gain) and -120 <= gain <= 36,
                'Gain must be a finite dB value from -120 to 36')
        require(track in ('mix','voice','score'), 'Unknown track')
        row = dict(start_sample=a, stop_sample=b, gain_db=gain, fade_samples=fade, track=track)
        if track != 'mix':
            candidates = [w for w in manifest['regions']
                          if w['first_editable'] <= a and b <= w['stop_editable']]
            require(len(candidates) == 1, f'No verified standalone {track} for samples {a} to {b}')
            w = candidates[0]
            row.update(source=w[track], first_sample_in_source=a-w['starts'])
        if gain:
            effect.append(row)
    effect.sort(key=lambda x:x['start_sample'])
    for i,j in zip(effect,effect[1:]):
        require(i['stop_sample'] <= j['start_sample'], 'Use disjoint gain windows')
    return effect


def union_windows(records):
    windows = []
    for x in sorted(records, key=lambda x:x['start_sample']):
        start, stop = x['start_sample'],x['stop_sample']
        if windows and start <= windows[-1][1]:
            windows[-1][1] = max(stop,windows[-1][1])
        else:
            windows.append([start,stop])
    return windows


def read_pcm(path, a, b, kind='s16le', channels=2):
    # Decode lossless source at its sample rate. Integer trimming avoids fractional seeks.
    args = ['ffmpeg','-nostdin','-v','error','-xerror','-threads','1','-i',str(path),'-map','0:a:0',
            '-af',f'atrim=start_sample={a}:end_sample={b}', '-f',kind,'-']
    z = subprocess.check_output(args)
    pcm = np.frombuffer(z,dtype={'s16le':'<i2','f32le':'<f4'}[kind])
    require(len(pcm) == channels*(b-a), f'Incorrect sample count in {path.name}')
    return pcm.reshape(-1,channels)


def overlay(pcm, item):
    """Use source deltas so all unedited samples retain their approved mastering."""
    n = len(pcm)
    source = pcm
    if item['track'] != 'mix':
        start = item['first_sample_in_source']
        source = read_pcm(verify_media(item['source']), start, start+n,
                          'f32le', 1 if item['track']=='voice' else 2)
    gain = 10**(item['gain_db']/20.) - 1.
    fade = item['fade_samples']
    lo,hi = 0,0
    for i in range(0,n,48000):
        stop = min(i+48000,n)
        v = source[i:stop].astype(np.float64)
        if item['track'] != 'mix':
            v *= 32768.
        env = gain
        if fade:
            j = np.arange(i,stop)
            env = (gain * (.5 - .5*np.cos(np.pi*np.minimum(np.minimum(j+1,n-j)/fade,1.))))[:,None]
        mix = np.rint(pcm[i:stop] + env*v)
        lo,hi = min(lo,int(mix.min())),max(hi,int(mix.max()))
        if lo < -32768 or hi > 32767:
            raise OverflowError(f'Clipping at edit {item["start_sample"]}. Reduce gain.')
        pcm[i:stop] = mix.astype('<i2')
    return lo,hi


def prior_mix(directory, manifest):
    target, meta = directory/'Chapter2.wav', directory/'mix.json'
    try:
        r = json.loads(meta.read_text())
        if (r['source_pcm'] == manifest['pcm_sha256'] and r['pcm_sha256'] == wav_hash(target)
                and r.get('recipe') == digest(HERE/'mix.py') and r.get('stems') == digest(HERE/'stems.json')):
            return r
    except (OSError, ValueError, KeyError, EOFError, wave.Error):
        pass
    return None


def prepare(requests, destination):
    manifest = read('stems.json')
    data = resolve(requests)
    cache = prior_mix(destination, manifest)
    old = cache['applied'] if cache else []
    changed = [x for x in old if x not in data]+[x for x in data if x not in old]
    windows = union_windows(changed)
    return (dict(mode='cold' if cache is None else 'local' if changed else 'cached',
                 changed_sample_intervals=windows, picture_frames_to_render=[]),data)


def compile_mix(requests, destination=HERE, dry=False, fault=False):
    """Build a checked, replaceable listening derivative. The immutable FLAC is rollback authority."""
    then = time.monotonic()
    destination = Path(destination)
    destination.mkdir(parents=True,exist_ok=True)
    spec, _, count = clock()
    manifest = read('stems.json')
    base = verify_media(manifest['baseline'])
    plan, data = prepare(requests,destination)
    for src in {x.get('source') for x in data} - {None}:
        verify_media(src)
    if dry: return plan
    target, receipt = destination/'Chapter2.wav', destination/'mix.json'
    if plan['mode'] == 'cached' and json.loads(receipt.read_text())['edits'] == requests:
        return dict(**plan, elapsed_s=round(time.monotonic()-then,5))
    with tempfile.TemporaryDirectory(dir=destination,prefix='.mix-') as tmp:
        temp = Path(tmp)/target.name
        if plan['mode'] == 'cold':
            with wave.open(str(temp),'wb') as out:
                out.setparams((2,2,spec['rate'],count,'NONE','not compressed'))
                out.writeframes(read_pcm(base,0,count).tobytes())
            require(wav_hash(temp) == manifest['pcm_sha256'], 'Baseline PCM mismatch')
            windows = union_windows(data)
        else:
            shutil.copyfile(target,temp)
            windows = plan['changed_sample_intervals']
        if windows:
            with temp.open('r+b') as fp:
                require(fp.read(4) == b'RIFF', 'Mix must be a canonical PCM WAV')
                fp.seek(36)
                require(fp.read(4) == b'data', 'Unexpected WAV header. Rebuild from empty.')
                for a,b in windows:
                    x = read_pcm(base,a,b).copy()
                    for item in data:
                        start,stop = item['start_sample'],item['stop_sample']
                        if a <= start and stop <= b:
                            overlay(x[start-a:stop-a],item)
                    fp.seek(44+4*a)
                    fp.write(x.tobytes())
                fp.flush()
                os.fsync(fp.fileno())
        h = wav_hash(temp)
        if not data:
            require(h == manifest['pcm_sha256'], 'Unmodified mix drift')
        entry = dict(pcm_sha256=h,source_pcm=manifest['pcm_sha256'],edits=requests,
                     applied=data,recipe=digest(HERE/'mix.py'),stems=digest(HERE/'stems.json'))
        ticket = Path(tmp)/receipt.name
        ticket.write_text(json.dumps(entry,indent=2,ensure_ascii=False)+'\n')
        if fault: raise InterruptedError('Simulated interruption before promotion')
        temp.replace(target)
        ticket.replace(receipt)
    return dict(**plan,pcm_sha256=h,elapsed_s=round(time.monotonic()-then,5))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--plan',action='store_true',help='Show affected sample intervals only')
    args = parser.parse_args()
    print(json.dumps(compile_mix(read('gain.json'), dry=args.plan),indent=2))
