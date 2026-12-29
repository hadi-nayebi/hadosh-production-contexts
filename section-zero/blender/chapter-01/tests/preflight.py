"""Check known sensitive pictures before reserving a whole-chapter render.

Run python3 tests/preflight.py in the private project. Exit 2 means that
the current renderer or scene cannot reproduce at least one approved pose.
A pass only covers the listed frames. Keep the full acceptance gate.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from timeline import ROOT, Production, digest, load, valid, executable
from picture_audit import REFERENCE
from renderer_probe import EXPECTED
from acceptance import copy_sources


def check(reference, threads):
    if digest(reference) != REFERENCE:
        raise ValueError('Wrong pose index')
    index = load(reference)
    source = Production()
    rev = source.revision()
    for rule in source.rules.values():
        if source.controls(rule['unit'])[rule['key']] != rule['default']:
            raise ValueError('Run on an unedited project')
    probes = {2: [1], 3: [1, 2, *range(119, 131)], 4: [47, 51, 101, 153, 291, 466]}
    started = time.monotonic()
    records = []
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)/'source'
        copy_sources(root)
        p = Production(root)
        if p.revision() != rev:
            raise ValueError('The source-only copy has a different revision')
        for unit, poses in probes.items():
            c = p.controls(unit)
            clock = p.schedule(unit, c)
            if unit != 2 and index[str(unit)]['pose_for_local_frame'] != clock:
                raise ValueError('Unexpected hold map')
            if not set(poses) <= set(clock):
                raise ValueError('Requested probe is absent from this schedule')
            script = ('from engine import execute; from timeline import Production; '
                      f'execute(Production(), [{unit}], selection={{({unit}, "picture"):set({poses})}}, threads={threads})')
            # Use a fresh process with this folder as its only project. No
            # previous scene, picture cache or reference image is copied in.
            subprocess.run([sys.executable, '-E', '-c', script], cwd=root, check=True, stdout=sys.stderr)
            for pose in poses:
                target = p.pose(unit, c, 'picture', pose)
                if not valid(target):
                    raise ValueError('Missing pose receipt')
                with Image.open(target) as im:
                    if im.size != ((1280, 720) if unit == 2 else (960, 540)):
                        raise ValueError('Unexpected picture dimensions')
                    actual = hashlib.sha256(im.convert('RGB').tobytes()).hexdigest()
                expected = EXPECTED if unit == 2 else index[str(unit)]['pose_to_rgb24_sha256'][str(pose)]
                frames = [p.offset[unit]+n for n,f in enumerate(clock,1) if f == pose]
                records.append(dict(unit=unit, pose=pose, joined=frames, exact=actual==expected,
                                    expected=expected, rendered=actual))
    return dict(scope='Sensitive poses only. No release certification.', revision=rev,
                seconds=round(time.monotonic()-started,3), blender_sha256=executable('blender'),
                matches=sum(r['exact'] for r in records), tested=len(records),
                passed=all(r['exact'] for r in records), results=records)


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--reference', type=Path, default=ROOT/'verification/poses.json')
    parser.add_argument('--threads', type=int, default=6)
    args=parser.parse_args()
    os.environ.pop('CHAPTER_CACHE',None)
    result=check(args.reference,args.threads)
    print(json.dumps(result,indent=2))
    sys.exit(0 if result['passed'] else 2)
