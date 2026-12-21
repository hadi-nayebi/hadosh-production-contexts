#!/usr/bin/env python3
"""Planted test for dependents.py (anatomy a5 N1): the B014 twice-token / pulse pair.
Uses a scratch copy of the unit-02 file only (no ids in the tool; ids live here, in the test).
  1. find(token) names the pulse (coincident) and the A/B keyed override.
  2. a lone 40 px token move leaves the pulse behind -> fault.
  3. a lone retime of the token pulse to a word leaves the pulse behind -> fault.
  4. moving the token AND re-placing the pulse -> the pulse is not left behind.
  5. a node with no companions has no dependents (no false positive on an unrelated node).
usage: test_dependents.py [scenes_dir]   (default: the a5 cold-check extract)"""
import json, os, sys, shutil, copy
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import dependents as dep
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser(
    '~/workspace/scratch/u1u4lock/structure/infographic/cold/section-zero/muse-polish/system/scenes')
W = os.path.expanduser('~/workspace/scratch/u1u4lock/structure/accept/test_dependents')
TOK, PUL, U = 'u2-twice-token-b014', 'u2-twice-pulse-b014', 'section-zero/unit-02.json'
n = bad = 0
def chk(name, cond, extra=''):
    global n, bad
    n += 1; bad += 0 if cond else 1
    print(('ok   ' if cond else 'FAIL ') + name, extra)
def tree(tag):
    d = os.path.join(W, tag, 'scenes'); shutil.rmtree(os.path.join(W, tag), ignore_errors=True)
    os.makedirs(os.path.join(d, 'section-zero', 'ab'), exist_ok=True)
    shutil.copy(os.path.join(SRC, U), os.path.join(d, U))
    ab = os.path.join(SRC, 'section-zero/ab/ab-u2-1.json')
    if os.path.exists(ab): shutil.copy(ab, os.path.join(d, 'section-zero/ab/ab-u2-1.json'))
    return d
def edit(d, fn):
    p = os.path.join(d, U); j = json.load(open(p))
    def walk(o):
        if isinstance(o, dict):
            if o.get('id') in (TOK, PUL): fn(o)
            for v in o.values(): walk(v)
        elif isinstance(o, list):
            for v in o: walk(v)
    walk(j); json.dump(j, open(p, 'w'), indent=1)
base = tree('base')
f = dep.find(base, TOK)
chk('1 find(token) names the pulse', any(x['id'] == PUL and x['why'].startswith('coincident') for x in f), [x['id'] for x in f])
chk('1 find(token) names the A/B keyed override', any('keyed override' in x['why'] for x in f))
a = tree('move'); edit(a, lambda o: o['id'] == TOK and o['box'].__setitem__(0, o['box'][0] + 40))
lb = dep.left_behind(base, a, TOK)
chk('2 lone 40 px token move leaves the pulse behind', any(x['id'] == PUL for x in lb), [x['id'] for x in lb])
def retime(o):
    if o['id'] == TOK: o['tracks']['scale'] = [[k[0] + 0.25] + k[1:] for k in o['tracks']['scale']]
a = tree('retime'); edit(a, retime)
chk('3 lone token retime leaves the pulse behind', any(x['id'] == PUL for x in dep.left_behind(base, a, TOK)))
def both(o):
    if o['id'] == TOK: o['box'][0] += 40
    if o['id'] == PUL: o.setdefault('offset', [40, 0])
a = tree('both'); edit(a, both)
chk('4 token + pulse moved together: pulse not left behind', not any(x['id'] == PUL for x in dep.left_behind(base, a, TOK)))
# scope correction 01:30: the token is drawn 4x (b013/14/15/16, B016 in another scene) with 3 glow overlays
ids = {x['id'] for x in f}
chk('6 find(token b014) names copy b016 in another scene', 'u2-twice-token-b016' in ids)
chk('6 find(token b014) names all copies b013/b015/b016', {'u2-twice-token-b013', 'u2-twice-token-b015', 'u2-twice-token-b016'} <= ids)
chk('6 find(token b014) names the copies\' overlays pulse-b013/b015', {'u2-twice-pulse-b013', 'u2-twice-pulse-b015'} <= ids)
a = tree('move'); edit(a, lambda o: o['id'] == TOK and o['box'].__setitem__(0, o['box'][0] + 40))
chk('7 lone b014 move leaves copy b016 behind', any(x['id'] == 'u2-twice-token-b016' for x in dep.left_behind(base, a, TOK)))
def every(o):
    pass
p2 = os.path.join(tree('all'), U); jj = json.load(open(p2))
for x in dep._nodes(jj, []):
    if x['id'].startswith('u2-twice-token-b01'): x['box'][0] += 40
    if x['id'].startswith(('u2-twice-pulse-b01', 'u2-twice-link-b01')): x.setdefault('offset', [40, 0])
json.dump(jj, open(p2, 'w'), indent=1)
left = [x['id'] for x in dep.left_behind(base, os.path.dirname(os.path.dirname(p2)), TOK) if 'keyed override' not in x['why']]
chk('8 all copies + overlays moved together: nothing left behind in the unit', not left, left)
j = json.load(open(os.path.join(base, U)))
others = [x for x in dep._nodes(j, []) if x['id'] not in (TOK, PUL) and not dep._key_times(x)]
chk('5 an untimed unrelated node has no coincident dependents',
    bool(others) and not [x for x in dep.find(base, others[0]['id']) if x['why'].startswith('coincident')], others[0]['id'] if others else '')
print(f'{n - bad}/{n} pass'); sys.exit(1 if bad else 0)
