"""Check all delivered samples against decoded RGB pixels and crop coordinates."""
from pathlib import Path
import argparse
import json
from PIL import Image
import numpy as np

here = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('mode', choices=['photos', 'samples', 'renders'])
args = parser.parse_args()

def compare(original, replay):
    with Image.open(original) as a, Image.open(replay) as b:
        m = np.asarray(a.convert('RGB'), dtype='i2')
        n = np.asarray(b.convert('RGB'), dtype='i2')
        assert m.shape == n.shape, replay
        delta = np.abs(m - n)
        print(replay.relative_to(here), 'mean absolute difference', round(delta.mean(), 6),
              'maximum', delta.max())
        return int(delta.max())

errors = []
if args.mode == 'photos':
    for name in ('B033.png','B040.png'):
        if compare(here/name, here/'check'/name):
            errors.append(name)
else:
    for unit in (3, 4):
        folder = f'render{unit}'
        target = (here/'check' if args.mode == 'samples' else here)/folder
        jobs = json.loads((here/f'jobs{unit}.json').read_text())
        poses = (list(map(int, jobs['poses'])) if args.mode == 'renders'
                 else {3:[1376,2981], 4:[1,741]}[unit])
        compared = 0
        for pose in poses:
            name = f'{pose:04d}.png'
            src, dst = here/'reference'/folder/name, target/name
            info = json.loads(dst.with_suffix('.json').read_text())
            with Image.open(dst) as im:
                assert info['frame'] == pose and (info['w'], info['h']) == im.size
                im.verify()
            if src.is_file():
                assert json.loads(src.with_suffix('.json').read_text()) == info, name
                compared += 1
                if compare(src, dst):
                    errors.append(folder+'/'+name)
        print('Unit', unit, 'checked', len(poses), 'coordinate files and PNGs, compared', compared)
if errors:
    raise SystemExit(f'Review renderer or platform differences in {errors}')
