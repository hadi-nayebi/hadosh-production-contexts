"""Known-bad probes for unit3-build/merge_spec_u3.py (U3-SPEC-MERGE self-probe, Dec 25 2026).
Each mutates a TEMP copy of the live spec and the merge must refuse by name; plus idempotence
(merge twice = byte-identical). Never touches unit3-build/spec.
    python3 unit3-build/test_merge_spec_u3.py
"""
import json, os, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
U3 = os.path.join(ROOT, 'unit3-build')
MERGE = os.path.join(U3, 'merge_spec_u3.py')


def run(spec):
    env = dict(os.environ, SZ_MERGE_SPEC=spec)
    r = subprocess.run([sys.executable, MERGE], env=env, capture_output=True, text=True, timeout=300)
    return r.returncode, r.stdout + r.stderr


def case(label, mutate, expect):
    d = tempfile.mkdtemp(prefix='mergetest-', dir=os.path.join(ROOT, 'work', 'spec-merge'))
    spec = os.path.join(d, 'spec'); shutil.copytree(os.path.join(U3, 'spec'), spec)
    try:
        mutate(spec)
        rc, out = run(spec)
        ok = rc != 0 and expect in out
        print('%-44s %s' % (label, 'REFUSED ok' if ok else 'NOT CAUGHT rc=%d %s' % (rc, out[-300:])))
        return ok
    finally:
        shutil.rmtree(d)


def fixcase(label, mutate, verify):
    """A state the merge must REPAIR (not refuse): rc 0 and verify(spec) true on the merged temp copy."""
    d = tempfile.mkdtemp(prefix='mergetest-', dir=os.path.join(ROOT, 'work', 'spec-merge'))
    spec = os.path.join(d, 'spec'); shutil.copytree(os.path.join(U3, 'spec'), spec)
    try:
        mutate(spec)
        rc, out = run(spec)
        ok = rc == 0 and bool(verify(spec))
        print('%-44s %s' % (label, 'REPAIRED ok' if ok else 'NOT REPAIRED rc=%d %s' % (rc, out[-300:])))
        return ok
    finally:
        shutil.rmtree(d)


def edit(spec, name, fn):
    p = os.path.join(spec, name); d = json.load(open(p)); fn(d); json.dump(d, open(p, 'w'))


def main():
    res = []
    res.append(case('grid origin z 0.086 (old plane)', lambda s: edit(s, 'sets.json',
                    lambda d: d['grid']['instance'].__setitem__('origin', [0.1, -0.58, 0.086])), 'grid origin != reviewed hub'))
    res.append(case('grid pulses as dicts', lambda s: edit(s, 'sets.json',
                    lambda d: d['grid']['instance'].__setitem__('pulses', [{'frame': 1368}])), 'pulses must be frame numbers'))
    res.append(case('marker third value not null', lambda s: edit(s, 'render.json',
                    lambda d: d['markers'][0].__setitem__(slice(2, None), ['cam'])), 'marker third value not null'))
    res.append(case('arrow material renamed', lambda s: edit(s, 'arrows.json',
                    lambda d: d['map_arrows']['items'][0]['material'].__setitem__('head', 'Map | galleon | line | glow W9')),
                    'material'))
    res.append(case('unclassified non-library anim owner', lambda s: edit(s, 'anim.json',
                    lambda d: d['channels'].append(dict(d['channels'][0], owner='Mystery | object'))), 'unclassified anim owner'))
    res.append(case('unclassified non-library hide owner', lambda s: edit(s, 'u3-hide-render.json',
                    lambda d: d['objects'].__setitem__('Mystery | object', {'runs': [[1, 5]]})), 'unclassified hide owner'))
    res.append(case('layout object outside libraries', lambda s: edit(s, 'layout.json',
                    lambda d: d['objects'].__setitem__('Mystery | object', dict(next(iter(d['objects'].values()))))),
                    'layout objects outside every library'))
    # U3-SPEC-MERGE-2 (REV-U3-SPEC-MERGE): dangling layout parents + handle enum vocabulary
    res.append(case('library object parent != census parent', lambda s: edit(s, 'layout.json',
                    lambda d: d['objects']['History axis'].__setitem__('parent', '01 | enamel')),
                    'layout parent != library census parent'))
    res.append(case('key handle outside Blender vocabulary', lambda s: edit(s, 'look.json',
                    lambda d: d['params'][next(i for i, p in enumerate(d['params']) if p.get('keys'))]['keys'][0]
                    .__setitem__('h1', 'ALIGNX')), 'key handle enum not a Blender handle type'))
    res.append(fixcase('dropped parent -> census parent/basis', lambda s: edit(s, 'layout.json',
                       lambda d: d['objects']['History axis'].update(parent='Grid \u2022 size and history',
                                                                     mpi=[[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]],
                                                                     scale=[1.0, 1.0, 1.0])),
                       lambda s: (lambda o: o['parent'] == '03.02   /   Size and history \u2022 origin'
                                  and abs(o['mpi'][2][3] - 0.002) < 1e-6 and o['mpi'][3][2] == 0.0
                                  and o['scale'][0] < 1e-4)(json.load(open(os.path.join(s, 'layout.json')))['objects']['History axis'])))
    res.append(fixcase('dump spelling ALIGN -> ALIGNED', lambda s: edit(s, 'look.json',
                       lambda d: d['params'][next(i for i, p in enumerate(d['params']) if p.get('keys'))]['keys'][0]
                       .__setitem__('h2', 'ALIGN')),
                       lambda s: '"ALIGN"' not in open(os.path.join(s, 'look.json')).read()
                       and json.load(open(os.path.join(s, 'look.json')))['params'][next(
                           i for i, p in enumerate(json.load(open(os.path.join(s, 'look.json')))['params'])
                           if p.get('keys'))]['keys'][0]['h2'] == 'ALIGNED'))
    # idempotence
    d = tempfile.mkdtemp(prefix='mergetest-', dir=os.path.join(ROOT, 'work', 'spec-merge'))
    spec = os.path.join(d, 'spec'); shutil.copytree(os.path.join(U3, 'spec'), spec)
    rc1, _ = run(spec); a = {f: open(os.path.join(spec, f), 'rb').read() for f in os.listdir(spec) if f.endswith('.json')}
    rc2, _ = run(spec); b = {f: open(os.path.join(spec, f), 'rb').read() for f in os.listdir(spec) if f.endswith('.json')}
    idem = rc1 == 0 and rc2 == 0 and a == b
    print('%-44s %s' % ('merge twice = byte-identical', 'ok' if idem else 'FAIL'))
    shutil.rmtree(d)
    res.append(idem)
    print('ALL PASS' if all(res) else 'FAIL %d/%d' % (res.count(False), len(res)))
    return 0 if all(res) else 1


if __name__ == '__main__':
    sys.exit(main())
