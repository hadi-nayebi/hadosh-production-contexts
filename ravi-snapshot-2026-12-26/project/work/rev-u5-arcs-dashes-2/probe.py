"""REV-U5-ARCS-DASHES-2 reviewer probe: live census + unseen plants.
Independent of builder probe: boats/spans read from live arrows.json,
entries from live intended-differences.json, classify/scope from live
check_screen_floors, bucket kinds checked against compare_u6 source text.
"""
import json, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'unit3-build'))
import check_screen_floors as C
fails = []
def ok(label, cond):
    print(('PASS ' if cond else 'FAIL ') + label)
    if not cond: fails.append(label)

arr = json.load(open(os.path.join(ROOT, 'unit5-build/spec/arrows.json')))
boats = [it['id'] for it in arr['arcs']['items']]
print('census boats from live arrows.json arcs:', len(boats), boats)
ok('13 boats', len(boats) == 13)
for sec in ('arcs', 'dashes', 'glow_runs'):
    ids = [it['id'] for it in arr[sec]['items']]
    ok('%s ids == arc ids' % sec, ids == boats)

# classify every built family for every boat (live census names)
for b in boats:
    ok('Arc | %s excluded' % b, (C.classify('Arc | %s' % b) or '').startswith('excluded:'))
    ok('Dash | %s excluded' % b, (C.classify('Dash | %s' % b) or '').startswith('excluded:'))
    ok('Glow run | %s line' % b, C.classify('Glow run | %s' % b) == 'line')
ok('Common run line', C.classify('Common run') == 'line')
ok('Mean shaft line', C.classify('Mean \u2022 shaft') == 'line')
ok('Mean shaft edge line', C.classify('Mean \u2022 shaft edge') == 'line')
ok('Mean head head', C.classify('Mean \u2022 head') == 'head')
landed = [it['id'] for it in arr['axis_dashes']['items']]
print('census landed ids:', landed)
for nm in landed:
    ok('Axis dash | %s excluded' % nm,
       (C.classify('Axis dash | %s' % nm) or '').startswith('excluded:'))

# scope over built names (types as kit builds: arc/dash/glow/common/mean mesh/curve)
keys, types = [], {}
for b in boats:
    for nm in ('Arc | %s' % b, 'Dash | %s' % b, 'Glow run | %s' % b):
        keys.append(nm); types[nm] = 'MESH'
    for nm in ('Arc | %s | start' % b, 'Glow run | %s | root' % b):
        keys.append(nm); types[nm] = 'EMPTY'
for nm in ['Common run', 'Common run | root', 'Mean \u2022 shaft', 'Mean \u2022 head'] + \
          ['Axis dash | %s' % n for n in landed]:
    keys.append(nm); types[nm] = 'EMPTY' if nm.endswith('| root') else 'MESH'
rows, excluded = C.scope({'keys': keys, 'types': types})
print('scope judged', len(rows), 'excluded', len(excluded))
ok('scope no refusal, judged=16 (13 glow+common+mean shaft+mean head)', len(rows) == 16)
ok('scope excluded=32 (13 arc+13 dash+6 landed)', len(excluded) == 32)

# UNSEEN plants (not in builder probe): case, Blender dup suffix, v7 segment
# name, joined/underscore, wrong receiver, head edge
unseen = ['Glow run | Canoe', 'Glow run | canoe.001', 'Arc | canoe 32',
          'Dash | canoe-2', 'Mean \u2022 head edge', 'Common_run',
          'Arc|canoe', 'Glow run | houseboat2', 'Dash | speed boat']
for nm in unseen:
    c = C.classify(nm)
    print('unseen plant %r classify -> %r scan=%s' % (nm, c, bool(C.SCAN.search(nm))))
    ok('unseen %r not silently judged/excluded' % nm, c is None)
# scope must refuse each unseen plant by name when it is a mesh candidate
for nm in unseen:
    if not C.SCAN.search(nm):
        print('note: %r misses SCAN (only CURVE type would candidate it)' % nm)
        continue
    try:
        C.scope({'keys': [nm], 'types': {nm: 'MESH'}})
        ok('scope refuses %r' % nm, False)
    except C.FloorError as e:
        ok('scope refuses %r by name' % nm, nm in str(e))
# CURVE-typed unseen still candidates via type
try:
    C.scope({'keys': ['Common_run'], 'types': {'Common_run': 'CURVE'}})
    ok('scope refuses CURVE Common_run', False)
except C.FloorError as e:
    ok('scope refuses CURVE Common_run by name', 'Common_run' in str(e))

# intended-differences: vocabulary vs real compare_u6 source
src = open(os.path.join(ROOT, 'unit6-build/compare_u6.py')).read()
d = json.load(open(os.path.join(ROOT, 'unit5-build/spec/intended-differences.json')))
entries = d['entries']
print('entries', len(entries))
kinds = set(e['kind'] for e in entries)
print('kinds', kinds)
ok('every kind named in compare_u6 source', all(k in src for k in kinds))
ok('no inert kind (intended absent)', 'intended' not in kinds)
ok('all spans within 1..3380, lo<=hi',
   all(1 <= e['span_gen'][0] <= e['span_gen'][1] <= 3380 for e in entries))
gen = {e['object']: e['span_gen'] for e in entries if e['kind'] == 'gen_only'}
rem = [e for e in entries if e['kind'] == 'removed_v6/must_not_draw_gen']
print('gen_only objects', len(gen), 'removed entries', len(rem),
      'removed objects', len(set(e['object'] for e in rem)))
ok('gen_only 32 objects', len(gen) == 32)
# gen_only spans == live spec drawn runs
for it in arr['arcs']['items']:
    ok('gen_only Arc | %s span == drawn_runs' % it['id'],
       gen.get('Arc | %s' % it['id']) == it['drawn_runs'][0])
for it in arr['dashes']['items']:
    ok('gen_only Dash | %s span == drawn_runs' % it['id'],
       gen.get('Dash | %s' % it['id']) == it['drawn_runs'][0])
for it in arr['axis_dashes']['items']:
    ok('gen_only Axis dash | %s span == drawn_runs' % it['id'],
       gen.get('Axis dash | %s' % it['id']) == it['drawn_runs'][0])
# removed arc segment 32 per boat, span == arc span
for b in boats:
    m = [e for e in rem if e['object'] == 'Arc | %s 32' % b]
    ok('removed Arc | %s 32 declared once, span=arc span' % b,
       len(m) == 1 and m[0]['span_gen'] == gen['Arc | %s' % b])

# alpha-true: interp alpha over every gen_only span from live spec keys
def alpha_min(keys, span):
    pts = [(k[0], k[1][3] if isinstance(k[1], list) else k[1]) for k in keys]
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    return min(float(np.interp(f, xs, ys)) for f in range(span[0], span[1] + 1))
mins = []
for sec, key in (('dashes', 'alpha_keys'), ('axis_dashes', 'alpha_keys'), ('arcs', 'color_keys')):
    for it in arr[sec]['items']:
        mins.append(alpha_min(it[key], it['drawn_runs'][0]))
print('alpha min over gen_only spans', min(mins))
ok('alpha > 0 on every gen_only span frame', min(mins) > 0)
# dash width declared >= floor; common radius lifted value in spec + extractor
ok('dash width_px all 2', all(it['width_px'] == 2 for it in arr['dashes']['items']))
com = arr['arcs'].get('common') or arr.get('common')
print('common spec:', com)
ext = open(os.path.join(ROOT, 'unit5-build/extract_arcs_u5.py')).read()
ok('extractor binds 0.0015 alpha lift', '0.0015' in ext)
ok('extractor binds common radius 0.0007631', '0.0007631' in ext)

print('PROBE', 'PASS' if not fails else 'FAIL %s' % fails)
sys.exit(1 if fails else 0)
