"""Check real local edits, previews and rollback without modifying the working project.

    python3 tests/opening_review.py sign
    python3 tests/opening_review.py sign dolly size --json results.json

The default creates a temporary project with an empty cache. This builds the
required scenes and renders only a short window and one guard pose per test.
Use --cached-only with existing, sealed before AND edited pictures to exercise
the same edit and delivery path without allowing new renders. The active
project must have its normal private inputs and default controls.
"""
from pathlib import Path
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

from PIL import Image, ImageChops

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from timeline import Production, digest, seal, valid
import media


# Edited value, first and last local frame, guard frame, expected changed layer.
CASES = {
    'sign': (.05, 995, 995, 985, 'picture'),
    'dolly': (.535, 25, 26, 21, 'picture'),
    'size': (1.75, 1933, 1934, 25, 'strip'),
}


def project(source, destination):
    files = {'chapter.json', 'studio.py', 'engine.py', 'media.py', 'inputs/assets.json',
             'inputs/cues.json', source.data['mix'], source.data['aac']}
    for i, unit in source.units.items():
        files.add(unit['controls'])
        files.update(source.inventory(i))
    for rel in files:
        target = destination / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source.root / rel, target)
    # The active project retains its original cache location. The new project
    # and its worker processes only see a private cache.
    os.environ['CHAPTER_CACHE'] = str(destination / 'cache')
    assert Production(destination).revision() == source.revision()


def cli(root, *args):
    cmd = [sys.executable, 'studio.py', '--threads', '2', *map(str, args)]
    output = subprocess.check_output(cmd, cwd=root, text=True)
    if args[0] == 'pictures':
        return [json.loads(line) for line in output.splitlines() if line.startswith('{')]
    return json.loads(output)


def decoded_sha(path):
    data = media.ff('-threads', '1', '-i', path, '-map', '0:v:0', '-threads', '1',
                    '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-')
    return hashlib.sha256(data).hexdigest()


def test(source, root, name, cached_only):
    value, a, b, guard, changed = CASES[name]
    rule = source.rules[name]
    i = rule['unit']
    window = (source.offset[i]+a, source.offset[i]+b)
    result = dict(control=name, local=[a, b], joined=window, guard=guard)
    current = source.controls(i)
    assert current[rule['key']] == rule['default']
    pictures = {}

    def capture(phase):
        book = Production(root)
        controls = book.controls(i)
        start = time.monotonic()
        layers = {}
        events = []
        for first, last in ((guard, guard), (a, b)):
            poses = list(book.tasks(i, controls, range(first, last+1)))
            if cached_only:
                for layer, frame, target in poses:
                    original = source.pose(i, controls, layer, frame)
                    if not valid(original):
                        raise FileNotFoundError(f'No verified picture for {name} {phase} {layer} {frame}')
                    if not valid(target):
                        target.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copyfile(original, target)
                        seal(target)
                plan = cli(root, 'plan', '--unit', i, '--range', first, last)
                assert plan['to_render'] == 0
            events.extend(cli(root, 'pictures', '--unit', i, '--range', first, last))
            for layer, frame, path in poses:
                assert valid(path)
                key = 'guard' if first == guard else layer
                assert key not in layers, 'Choose a window containing only one held pose per layer'
                layers[key] = digest(path)
                if key == changed:
                    with Image.open(path) as image:
                        pictures[phase] = image.convert('RGB')
        draw_time = time.monotonic() - start
        renders = sum(e['count'] for e in events if e['stage'] == 'render')
        if cached_only or phase == 'restored':
            assert renders == 0
        elif phase == 'edited':
            assert renders == 1
        start = time.monotonic()
        preview = media.review(book, window)
        elapsed = time.monotonic() - start
        video, audio = media.info(preview)
        assert int(video['nb_frames']) == b-a+1
        assert int(audio['duration_ts']) == book.spf * (b-a+1)
        result[phase] = dict(controls=controls, revision=book.revision(), hashes=layers,
                             renders=renders, pictures_seconds=round(draw_time, 3),
                             review_seconds=round(elapsed, 3), movie=digest(preview),
                             decoded=decoded_sha(preview), audio=media.audio_hash(preview).decode())

    capture('before')
    result['work'] = cli(root, 'edit', name, value, '--apply')['work']
    try:
        capture('edited')
    finally:
        cli(root, 'restore')
    capture('restored')
    start, edit, restored = (result[k] for k in ('before', 'edited', 'restored'))
    for field in ('controls', 'revision', 'movie', 'decoded', 'hashes'):
        assert start[field] == restored[field] != edit[field], (name, field)
    assert start['audio'] == edit['audio'] == restored['audio']
    assert [k for k, v in start['hashes'].items() if edit['hashes'][k] != v] == [changed]
    diff = ImageChops.difference(pictures['before'], pictures['edited'])
    result['changed_pixels'] = sum(pixel != (0, 0, 0) for pixel in diff.getdata())
    assert result['changed_pixels'] > 0
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('controls', nargs='+', choices=CASES)
    parser.add_argument('--cached-only', action='store_true')
    parser.add_argument('--json', type=Path)
    args = parser.parse_args()
    if not __debug__ or len(set(args.controls)) != len(args.controls):
        parser.error('Use assertions and list each control once.')
    real = Production()
    with tempfile.TemporaryDirectory(prefix='opening-') as tmp:
        root = Path(tmp)
        project(real, root)
        report = {'cached_only': args.cached_only,
                  'tests': [test(real, root, name, args.cached_only) for name in args.controls]}
    text = json.dumps(report, indent=2)
    if args.json:
        with args.json.open('x') as f:
            f.write(text + '\n')
    print(text)
