#!/usr/bin/env python3
"""Canonical JSON form for scene/unit/object files (Ravi ruling 2026-12-21 00:31; Hadi 23:21 "every edit a minor
change in one JSON place"). Purpose: git diffs stay line-local, so two disjoint edits in one unit file never collide
and every review diff shows exactly the changed value.

Form (video-agnostic, value-preserving):
  - key order is PRESERVED, never sorted (map order can be data: node draw order, include order); writers must keep it
  - 2-space indent, UTF-8, one trailing newline
  - an object is always one key per line (empty object -> {})
  - an array is written on ONE line when it is a value tuple: all scalars (vector, anchor ["@B025", 0.4]) or scalars
    mixed with scalar tuples (keyframe [["@B025", 0.4], 1.0, "smooth"]);
    otherwise one element per line (a track = list of keyframes -> one keyframe per line; lists of nodes/beats)
Identity rules that go with it (checked in structure_gate S7/S8, not here): nodes/beats/scenes/units referenced by id,
never by array position; ids stable (split B025 -> B025 + B025.1, never renumber).

CLI: canon.py --check <files...>   exit 1 if any file is not canonical (prints them)
     canon.py --write <files...>   rewrite in canonical form (values unchanged; verified by re-parse equality)
     canon.py --selftest
"""
import json, sys

def _scalar(v): return not isinstance(v, (list, dict))
def _tuple(v): return isinstance(v, list) and all(_scalar(x) for x in v)

def _inline(a):
    if not a: return True
    if all(_scalar(x) for x in a): return True
    return all(_scalar(x) or _tuple(x) for x in a) and not all(isinstance(x, list) for x in a)

def _s(v): return json.dumps(v, ensure_ascii=False)

def dumps(v, ind=0):
    p, q = '  ' * ind, '  ' * (ind + 1)
    if isinstance(v, dict):
        if not v: return '{}'
        return '{\n' + ',\n'.join(q + _s(k) + ': ' + dumps(x, ind + 1) for k, x in v.items()) + '\n' + p + '}'
    if isinstance(v, list):
        if _inline(v): return '[' + ', '.join(dumps(x, ind + 1) if isinstance(x, list) else _s(x) for x in v) + ']'
        return '[\n' + ',\n'.join(q + dumps(x, ind + 1) for x in v) + '\n' + p + ']'
    return _s(v)

def canonical(data_bytes):
    v = json.loads(data_bytes)
    out = (dumps(v) + '\n').encode('utf-8')
    assert json.loads(out) == v
    return out

def is_canonical(data_bytes):
    try: return canonical(data_bytes) == data_bytes
    except Exception: return False

def _selftest():
    fails = []
    def t(n, c):
        print(('PASS ' if c else 'FAIL ') + n)
        if not c: fails.append(n)
    node = {'id': 'n1', 'object_id': 'runabout', 'time': [['@B025', 0], ['@B025', 'beat_end']],
            'tracks': {'x': [[['@B025', 0.0], 100, 'smooth'], [['@B025', 1.2], 220]], 'opacity': [[0, 0], [0.4, 1]]},
            'pos': [1, 2, 3], 'z': {'b': 1, 'a': 2}}
    out = dumps(node).splitlines()
    t('C1 one keyframe per line', '      [["@B025", 0.0], 100, "smooth"],' in out and '      [0.4, 1]' in out)
    t('C2 anchors/vectors inline', '  "pos": [1, 2, 3],' in out and '    ["@B025", 0],' in out)
    t('C3 key order preserved (z: b before a)', out.index('    "b": 1,') < out.index('    "a": 2'))
    b = canonical(json.dumps(node).encode())
    t('C4 values unchanged, idempotent', json.loads(b) == node and canonical(b) == b and is_canonical(b))
    t('C5 non-canonical detected', not is_canonical(json.dumps(node, indent=1).encode()))
    # C6 line-local: two disjoint keyframe edits touch disjoint single lines
    n2 = json.loads(b); n2['tracks']['x'][1][1] = 230; n3 = json.loads(b); n3['tracks']['opacity'][0][1] = 0.1
    l0, l2, l3 = b.decode().splitlines(), dumps(n2).splitlines(), dumps(n3).splitlines()
    d2 = [i for i, (a, c) in enumerate(zip(l0, l2)) if a != c]; d3 = [i for i, (a, c) in enumerate(zip(l0, l3)) if a != c]
    t('C6 disjoint edits = disjoint single lines', len(d2) == 1 and len(d3) == 1 and d2 != d3)
    return 1 if fails else 0

if __name__ == '__main__':
    a = sys.argv[1:]
    if not a or a[0] == '--selftest': sys.exit(_selftest())
    mode, files = a[0], a[1:]; bad = []
    for f in files:
        d = open(f, 'rb').read()
        if mode == '--check':
            if not is_canonical(d): bad.append(f)
        elif mode == '--write':
            c = canonical(d)
            if c != d: open(f, 'wb').write(c); print('rewrote', f)
    for f in bad: print('not canonical:', f)
    sys.exit(1 if bad else 0)
