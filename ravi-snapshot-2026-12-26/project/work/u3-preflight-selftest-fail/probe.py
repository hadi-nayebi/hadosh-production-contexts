"""U3-PREFLIGHT-SELFTEST-FAIL probe: blend census through a symlink
(the CI snapshot shape: .blend inputs are symlinked, kit/ci_snapshot.py)
plus hostile census inputs. Run from PROJ: python3 work/u3-preflight-selftest-fail/probe.py
"""
import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import blend_census as B  # noqa: E402

fails = []


def check(name, cond, detail=''):
    print('  %-58s %s %s' % (name, 'PASS' if cond else 'FAIL', str(detail)[:200]))
    if not cond:
        fails.append(name)


real = os.path.join(ROOT, 'kit', 'workshop_set.blend')
with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'work')) as td:
    link = os.path.join(td, 'workshop_set.blend')
    os.symlink(real, link)
    try:
        via_link = B.census(link)
        err = None
    except Exception as e:  # noqa: BLE001 - probe reports the refusal
        via_link, err = None, '%s: %s' % (type(e).__name__, e)
    check('census via symlink (snapshot shape) reads collections',
          via_link is not None and 'Workshop set' in via_link['collections']
          and 'Workshop environment' in via_link['collections'], err or '')
    if via_link is not None:
        direct = B.census(real)
        check('symlink census == real-path census',
              via_link['collections'] == direct['collections']
              and via_link['objects'] == direct['objects']
              and via_link['materials'] == direct['materials'])
    # hostile: truncated zstd, garbage, missing -- refused by name
    trunc = os.path.join(td, 'trunc.blend')
    with open(real, 'rb') as fh:
        head = fh.read(40)
    with open(trunc, 'wb') as fh:
        fh.write(head)
    for name, path, needle in (
            ('truncated zstd refused by name', trunc, 'zstd decompress failed'),
            ('missing library refused by name',
             os.path.join(td, 'nope.blend'), 'library file missing')):
        try:
            B.census(path)
            check(name, False, 'no refusal')
        except ValueError as e:
            check(name, needle in str(e), e)
    garbage = os.path.join(td, 'garbage.blend')
    with open(garbage, 'wb') as fh:
        fh.write(b'hello world, not a blend file at all......')
    try:
        B.census(garbage)
        check('non-blend refused by name', False, 'no refusal')
    except ValueError as e:
        check('non-blend refused by name', 'not a .blend file' in str(e), e)

print('PROBE %s (%d failures)' % ('PASS' if not fails else 'FAIL', len(fails)))
sys.exit(1 if fails else 0)
