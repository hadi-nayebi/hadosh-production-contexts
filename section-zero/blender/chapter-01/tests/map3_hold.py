"""Check the five-frame hold in the actual Chapter 1 encoder.

From the chapter directory on a disposable project, run
  python3 studio.py pictures --unit 3 --range 401 405
  python3 studio.py edit hold 0.1 --apply
  python3 studio.py pictures --unit 3 --range 401 405
  python3 studio.py restore
  python3 tests/map3_hold.py

Pass --original <401.png> and --insert <403.png> together to test unregistered,
new 960x540 RGB renders instead. Run from an unedited source tree. A temporary
project holds all changed sources, cache entries and media for this check.
"""
from pathlib import Path
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from timeline import Production, digest, write, seal, valid
import media


def decode(path):
    data = subprocess.check_output([
        'ffmpeg', '-v', 'error', '-threads', '1', '-i', str(path), '-an',
        '-pix_fmt', 'gray', '-threads', '1', '-f', 'rawvideo', '-'])
    return np.frombuffer(data, np.uint8).reshape((5, 720, 1280)).astype('i2')


def exercise(real, temporary, sources):
    # Copy the relevant Unit 3 files. The shared mix stays read-only.
    required = {*real.inventory(3), real.units[3]['controls'], 'chapter.json',
                'inputs/cues.json', 'inputs/assets.json'}
    for rel in required:
        dest = temporary / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(real.root / rel, dest)
    # Keep the test cache isolated even if the user normally redirects it.
    os.environ.pop('CHAPTER_CACHE', None)
    p = Production(temporary)
    p.out.mkdir()
    clean = p.controls(3)
    assert clean['hold_shift'] == 0
    alt = dict(clean, hold_shift=.1)
    assert not p.change(3, clean, alt)['exposure']
    for i, settings in [(401, clean), (403, alt)]:
        path = p.pose(3, settings, 'picture', i)
        original = sources.get(i) or real.pose(3, settings, 'picture', i)
        if i not in sources and not valid(original):
            raise FileNotFoundError(f'Missing or stale source pose {i}. See test instructions.')
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(original, path)
        seal(path)
    report = {'unit':3, 'local':[401,405], 'joined':[4505,4509]}
    reference = None
    for label, settings in [('baseline', clean), ('insert', alt), ('rollback', clean)]:
        write(temporary / p.units[3]['controls'], settings)
        p = Production(temporary)   # Each invocation reads a fresh snapshot of controls.
        clock = p.schedule(3, p.controls(3))[400:405]
        assert clock == ([401,401,403,401,401] if label == 'insert' else [401]*5)
        assert all(valid(p.pose(3, settings, 'picture', f)) for f in clock)
        start = time.monotonic()
        segment = media.segment(p, 3, 401, 405)
        dst = temporary / f'{label}.mp4'
        media.merge(p, [segment], [5], dst, real.root / real.data['mix'], 4505)
        elapsed = round(time.monotonic()-start, 3)
        frames = decode(dst)
        if reference is None:
            reference = frames
        counts = (np.abs(frames-reference)>30).sum(axis=(1,2)).tolist()
        report[label] = dict(poses=clock, sha256=digest(dst), difference_over_30=counts,
                             seconds=elapsed, frames=5)
    # Compare a perceptible luma threshold on lossy delivery frames. The restored
    # video should be the exact same file, including its five-frame sound excerpt.
    diff = report['insert']['difference_over_30']
    assert diff[2] > 500 and max(diff[:2]+diff[3:]) < 75, diff
    assert report['rollback']['sha256'] == report['baseline']['sha256']
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--original', type=Path)
    parser.add_argument('--insert', type=Path)
    parser.add_argument('--json', type=Path)
    opts = parser.parse_args()
    if not __debug__ or bool(opts.original) != bool(opts.insert):
        parser.error('Use Python assertions. Supply both pose paths or neither.')
    images = {401:opts.original, 403:opts.insert} if opts.original else {}
    with tempfile.TemporaryDirectory() as folder:
        output = exercise(Production(), Path(folder), images)
    text = json.dumps(output, indent=2)
    if opts.json:
        with opts.json.open('x') as fh:
            fh.write(text+'\n')
    print(text)
