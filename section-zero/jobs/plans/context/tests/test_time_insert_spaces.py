#!/usr/bin/env python3
"""Self-test for TIMEINSERT-SPACES-FIX (row 9221 tool gap, 2026-12-13).
Planted bad case: the pre-fix tool (work/6150/time_insert.py, if present) leaves `spaces` keys behind -> must be
detected as FAIL. The fixed tool (plans/context/time_insert.py) must: shift every space key >= T by N in an
$include fragment (camera tracks, lens, dict points, list points), keep keys < T, refuse (flag, exit 2, no write)
a camera move that plays THROUGH T, and give the files back byte for byte on the matching removal.
Run: python3 plans/context/tests/test_time_insert_spaces.py   -> prints PASS lines, exit 0."""
import json, os, pathlib, shutil, subprocess, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parent
TOOL = HERE.parent / 'time_insert.py'
OLD = HERE.parents[2] / 'work' / '6150' / 'time_insert.py'   # pre-fix tool, planted bad case


def dump(p, d): p.write_text(json.dumps(d, ensure_ascii=False, indent=1) + '\n')


def fixture(dirp, moving_across=False):
    sz = dirp / 'section-zero'; sz.mkdir(parents=True)
    eye = [[1.0, [0, 0, 5]], [2.0, [0, 0, 5]], [4.0, [0, 0, 5]], [6.0, [1, 2, 3]]]
    if moving_across: eye = [[1.0, [0, 0, 5]], [2.0, [0, 0, 5]], [5.0, [1, 2, 3]]]   # 2->5 moves across T=3
    frag = {'beats': [{'id': 'B1', 'start': 0.0, 'end': 3.0}, {'id': 'B2', 'start': 3.0, 'end': 10.0}],
            'spaces': {'s1': {'camera': {'mode': 'lookat',
                                         'lens': {'fovY_deg': {'keys': [[1.0, 40], [4.5, 40], [7.0, 30]]}},
                                         'tracks': {'eye': {'keys': eye}, 'target': {'keys': [[0.5, [0, 0, 0]], [8.0, [0, 0, 0]]]}}},
                              'points': {'p_dict': {'keys': [[2.5, [0, 0, 0]], [3.5, [0, 0, 0]], [9.0, [1, 1, 1]]]},
                                         'p_list': [[2.9, [0, 0, 0]], [3.2, [0, 0, 0]], [5.5, [2, 2, 2]]],
                                         'p_static': [1, 2, 3]}}}}
    root = {'format': 'muse-scene/2', 'fps': 30, 'duration': 10.0,
            'beats': {'$include': 'section-zero/frag.json#/beats'},
            'spaces': {'$include': ['section-zero/frag.json#/spaces']}}
    dump(sz / 'frag.json', frag); dump(dirp / 'root.json', root)
    return dirp / 'root.json', sz / 'frag.json'


def run(tool, root, at, delta):
    r = subprocess.run([sys.executable, str(tool), str(root), '--at', str(at), '--delta', str(delta)], capture_output=True, text=True)
    return r.returncode, r.stdout, r.stderr


def times(frag):
    s = json.loads(frag.read_text())['spaces']['s1']
    return {'eye': [k[0] for k in s['camera']['tracks']['eye']['keys']],
            'target': [k[0] for k in s['camera']['tracks']['target']['keys']],
            'fov': [k[0] for k in s['camera']['lens']['fovY_deg']['keys']],
            'p_dict': [k[0] for k in s['points']['p_dict']['keys']],
            'p_list': [k[0] for k in s['points']['p_list']]}


EXPECT = {'eye': [1.0, 2.0, 6.0, 8.0], 'target': [0.5, 10.0], 'fov': [1.0, 6.5, 9.0],
          'p_dict': [2.5, 5.5, 11.0], 'p_list': [2.9, 5.2, 7.5]}
fails = 0
def check(name, ok, detail=''):
    global fails
    print(('PASS ' if ok else 'FAIL ') + name + (f' ({detail})' if detail else ''))
    fails += 0 if ok else 1

with tempfile.TemporaryDirectory() as td:
    td = pathlib.Path(td)
    # 1. planted bad case: the old tool must be caught leaving space keys behind
    if OLD.exists():
        root, frag = fixture(td / 'old')
        rc, out, err = run(OLD, root, 3.0, 2.0)
        got = times(frag)
        check('planted bad case: pre-fix tool detected (space keys unshifted)', got != EXPECT, f'old tool eye={got["eye"]}')
    else:
        print('SKIP planted bad case: work/6150/time_insert.py not present')
    # 2. fixed tool shifts every space key >= T, keeps keys < T
    root, frag = fixture(td / 'new')
    before = {p: p.read_bytes() for p in (root, frag)}
    rc, out, err = run(TOOL, root, 3.0, 2.0)
    got = times(frag)
    check('fixed tool: insert exit 0', rc == 0, f'rc={rc} {err.strip()[-200:]}')
    check('fixed tool: every space key >= T moved +N, < T kept', got == EXPECT, json.dumps(got))
    rep = json.loads(out) if out.strip().startswith('{') else {}
    check('fixed tool: report counts space keys', any('space keys' in v for v in rep.get('changes', {}).values()), json.dumps(rep.get('changes')))
    # 3. exact inverse
    rc2, out2, err2 = run(TOOL, root, 3.0, -2.0)
    check('removal restores both files byte for byte', rc2 == 0 and all(p.read_bytes() == b for p, b in before.items()), f'rc={rc2}')
    # 4. refuse: a camera move playing through T is flagged, nothing written
    root3, frag3 = fixture(td / 'across', moving_across=True)
    b3 = frag3.read_bytes()
    rc3, out3, _ = run(TOOL, root3, 3.0, 2.0)
    rep3 = json.loads(out3) if out3.strip().startswith('{') else {}
    check('moving-across-T in a space is refused (exit 2, flag, no write)',
          rc3 == 2 and any(f['kind'] == 'moving-across-T' and f['where'].startswith('spaces/') for f in rep3.get('flags', [])) and frag3.read_bytes() == b3,
          f'rc={rc3} flags={[f["where"] for f in rep3.get("flags", [])]}')

print('RESULT', 'PASS' if not fails else f'FAIL ({fails})')
sys.exit(1 if fails else 0)
