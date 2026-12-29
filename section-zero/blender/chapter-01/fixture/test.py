"""Run a complete, isolated proof with python3 fixture/test.py from the chapter root."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

from PIL import Image

SOURCE = Path(__file__).resolve().parent
STUDIO = SOURCE.parent
sys.path.insert(0, str(STUDIO))
from timeline import Production, digest, valid


def proof(project):
    # Use a private copy even if someone has already used the example project.
    for name in ('chapter.json', 'controls.json'):
        shutil.copyfile(SOURCE / name, project / name)
    for name in ('inputs', 'spec'):
        shutil.copytree(SOURCE / name, project / name)
    os.environ['CHAPTER_CACHE'] = str(project / 'cache')
    env = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1', 'OMP_NUM_THREADS': '1', 'OPENBLAS_NUM_THREADS': '1'}
    report = {'steps': [], 'pictures': {}}
    movie = project / 'out/Chapter-1.mp4'

    def run(label, *args):
        start = time.monotonic()
        cmd = [sys.executable, str(STUDIO / 'studio.py'), '--project', str(project), '--threads', '2', *args]
        result = subprocess.check_output(cmd, text=True, env=env)
        row = dict(step=label, command=' '.join(args), seconds=round(time.monotonic()-start, 3))
        if args[0] in ('build', 'resume', 'verify'):
            events = [json.loads(l) for l in result.splitlines() if l.startswith('{')]
            row['stages'] = [e['stage'] for e in events]
            if args[0] != 'verify':
                plan, = [e for e in events if e['stage'] == 'render-plan']
                row.update(rendered=plan['to_render'], hits=plan['cache_hits'], affected=plan['affected'])
                assert sum(e['count'] for e in events if e['stage'] == 'render') == row['rendered']
            if args[0] == 'build':
                assert valid(movie)
                row['movie_sha256'] = digest(movie)
        else:
            row['result'] = json.loads(result)
        report['steps'].append(row)
        print(label, row['seconds'], file=sys.stderr, flush=True)
        return row

    def snapshot(label):
        p = Production(project)
        records = {}
        for layer, f, path in p.tasks(1, p.controls(1)):
            assert layer == 'picture' and valid(path)
            with Image.open(path) as image:
                assert image.size == (480, 270)
                rgb = hashlib.sha256(image.convert('RGB').tobytes()).hexdigest()
            records[f] = dict(file=path.name, png=digest(path), rgb=rgb)
        report['pictures'][label] = records
        return records

    def decoded():
        raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-xerror', '-threads', '1',
                                       '-i', str(movie), '-map', '0:v', '-threads', '1',
                                       '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-'])
        stride = 480*270*3//2
        assert len(raw) == 24*stride
        return [hashlib.sha256(raw[i:i+stride]).hexdigest() for i in range(0, len(raw), stride)]

    assert run('lookup', 'inspect', '13')['result']['cue']['cue'] == 'Response'
    cold = run('cold', 'build')
    assert cold['rendered'] == 8 and 'encode' in cold['stages']
    original = snapshot('cold')
    baseline = decoded()
    assert run('warm', 'build')['rendered'] == 0
    assert snapshot('warm') == original
    edit = run('edit', 'edit', 'call', '2.1', '--apply')['result']
    assert edit['work']['layers']['picture']['local'] == [[4, 12]]
    changed = run('edited', 'build')
    assert changed['rendered'] == 3 and changed['hits'] == 5 and 'encode' in changed['stages']
    assert changed['movie_sha256'] != cold['movie_sha256']
    assert decoded()[6] != baseline[6]
    current = snapshot('edited')
    dirty = [f for f in original if original[f]['rgb'] != current[f]['rgb']]
    assert dirty == [4, 7, 10]
    assert all(original[f] == current[f] for f in original if f not in dirty)
    report['changed_rgb_poses'] = dirty

    run('undo', 'restore')
    restored = run('restored', 'build')
    assert restored['rendered'] == 0 and 'encode' not in restored['stages']
    assert restored['movie_sha256'] == cold['movie_sha256']
    assert decoded() == baseline and snapshot('restored') == original

    p = Production(project)
    path = p.pose(1, p.controls(1), 'picture', 16)
    # Corrupt one byte without changing length, in this private copy only.
    assert path.resolve().is_relative_to(project.resolve())
    with path.open('r+b') as fh:
        fh.seek(40)
        byte = fh.read(1)
        fh.seek(40)
        fh.write(bytes([byte[0] ^ 1]))
    assert not valid(path)
    repair = run('recovery', 'resume')
    assert repair['rendered'] == 1 and repair['affected'] == {'1/picture': [[16, 16]]}
    recovered = snapshot('recovered')
    # A new Cycles render embeds fresh timestamps. Compare its decoded picture.
    assert recovered[16]['rgb'] == original[16]['rgb']
    assert all(recovered[f] == original[f] for f in original if f != 16)
    assert run('repeat', 'build')['rendered'] == 0 and decoded() == baseline
    run('check', 'verify')
    timing = run('times', 'times')['result']
    categories = {(e['group'][2], e['group'][3]) for e in timing['groups']
                  if e['group'][0] == 'build'}
    assert {(8, 'encode-1,mux'), (0, 'reuse'), (3, 'encode-1,mux'), (0, 'mux')} <= categories
    return report


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    with tempfile.TemporaryDirectory(prefix='bounce-') as workspace:
        print(json.dumps(proof(Path(workspace)), indent=2))
