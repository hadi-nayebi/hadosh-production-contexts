#!/usr/bin/env python3
"""REV-U4-COMPARE-FIX own plants. GEN = v3 slice copies (real copies, own dir).
Cases: unseen name shapes, missing/malformed judge inputs, honest boat/rod
judged (baseline vs displaced head), refusal+geometry-fail coexistence,
missing head never drawn in range, refused shape never drawn."""
import json, os, shutil, subprocess, sys
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(ROOT, 'unit4-build', 'dump', 'v3')
CMP = os.path.join(ROOT, 'unit4-build', 'compare_gen_u4.py')
KB = os.path.join(HERE, 'kb')

h = json.load(open(REF + '.json'))
NF, NO, NC = h['n_frames'], len(h['keys']), len(h['channels'])
D = {'mw': np.fromfile(REF + '.mw.f32', '<f4').reshape(NF, NO, 3, 4),
     'col': np.fromfile(REF + '.col.f32', '<f4').reshape(NF, NO, 4),
     'pres': np.fromfile(REF + '.pres.u8', 'u1').reshape(NF, NO),
     'ch': np.fromfile(REF + '.ch.f32', '<f4').reshape(NF, NC)}
KIDX = {k: i for i, k in enumerate(h['keys'])}

BOAT = {'history_axis': [], 'history_axis_placement': {},
        'map_arrows': {'items': [{'id': 'galleon', 'shaft_d': 0.018,
                                  'length': 1.355, 'surface_z': 0.083}]}}
ROD = {'history_axis': [{'id': 'B023 EARLIER', 'shaft_d': 0.018,
                         'length': 0.852, 'surface_z': 0.083}],
       'history_axis_placement': {}, 'map_arrows': {'items': []}}
EMPTY = {'history_axis': [], 'history_axis_placement': {}, 'map_arrows': {'items': []}}


def write_case(tag, lo, hi, objects, built, arrows, boats, rename=None, displace=None):
    dst = os.path.join(KB, tag)
    shutil.rmtree(dst, ignore_errors=True)
    os.makedirs(os.path.join(dst, 'spec'))
    decl = {'built_names': built, 'replaced_by': {}, 'differences': [
        {'id': 'arrow-world-size', 'objects': objects, 'span': '1-1962'}]}
    for fn, v in {'intended-differences.json': decl,
                  'leaders.json': {'items': [], 'more_items': []},
                  'arrows.json': arrows, 'boats_map.json': {'boats': boats},
                  'sets.json': {'grid': {'instance': {'origin': [0.0, 0.0, 0.0]}}},
                  'look.json': {'params': []}}.items():
        json.dump(v, open(os.path.join(dst, 'spec', fn), 'w'))
    gh = dict(h); gh['frames'] = [lo, hi]; gh['n_frames'] = hi - lo + 1
    if rename:
        keys = [rename.get(k, k) for k in h['keys']]
        gh['keys'] = keys
        gh['types'] = {k: h['types'][o] for k, o in zip(keys, h['keys'])}
    json.dump(gh, open(os.path.join(dst, 'gen.json'), 'w'))
    sl = slice(lo - h['frames'][0], hi - h['frames'][0] + 1)
    for key, suf in (('mw', '.mw.f32'), ('col', '.col.f32'),
                     ('pres', '.pres.u8'), ('ch', '.ch.f32')):
        arr = np.array(D[key][sl])  # real copy, never a view onto the live dump file
        if key == 'mw' and displace:
            for name, dz in displace.items():
                arr[:, KIDX[name], 2, 3] += dz
        np.ascontiguousarray(arr).tofile(os.path.join(dst, 'gen' + suf))
    return dst


def run(dst, tag):
    out = os.path.join(dst, 'proof.json')
    r = subprocess.run([sys.executable, CMP, dst, '--gen', 'gen', '--ref', REF,
                        '--out', out, '--spec', os.path.join(dst, 'spec')],
                       capture_output=True, text=True)
    crash = 'Traceback' in r.stderr
    p = json.load(open(out)) if os.path.exists(out) else None
    shutil.rmtree(dst, ignore_errors=True)
    return r.returncode, p, crash, r.stderr[-400:]


def kinds(p, kind, name=None):
    return [f for f in p['fails'] if f[2] == kind and (name is None or f[1] == name)]


results = []
def report(tag, ok, detail):
    results.append((tag, ok))
    print(('OK  ' if ok else 'BAD '), tag, detail, flush=True)


# --- A: unseen name shapes (not in builder plants) -> refused by name
for tag, gn in [('double-pipe', 'Arrowhead | galleon | extra'),
                ('no-space-pipe', 'Arrowhead|galleon'),
                ('lowercase-prefix', 'arrowhead | galleon'),
                ('underscore-suffix', 'Arrowhead | galleon_1'),
                ('boat-case-variant', 'Arrowhead | Galleon')]:
    dst = write_case(tag, 58, 70, ['Arrowhead'], {'Arrowhead': gn}, BOAT,
                     [{'boat': 'galleon', 'angle_deg': 0.0}], {'Arrowhead': gn})
    rc, p, crash, err = run(dst, tag)
    hit = kinds(p, 'head-geometry-refused', 'Arrowhead') if p else []
    report(tag, rc == 1 and not crash and bool(hit) and gn in str(hit[0][3]),
           'rc=%s crash=%s refusal=%s' % (rc, crash, hit[:1]))

# trailing space: built-name-shape exclusion, then same-name refusal too?
gn = 'Arrowhead | galleon '
dst = write_case('trailing-space', 58, 70, ['Arrowhead'], {'Arrowhead': gn}, BOAT,
                 [{'boat': 'galleon', 'angle_deg': 0.0}], {'Arrowhead': gn})
rc, p, crash, err = run(dst, 'trailing-space')
report('trailing-space', rc == 1 and not crash and
       bool(kinds(p, 'built-name-shape', 'Arrowhead')),
       'rc=%s crash=%s kinds=%s' % (rc, crash, sorted({f[2] for f in p['fails']})))

# --- B: missing/malformed judge inputs
rod_bad = json.loads(json.dumps(ROD)); del rod_bad['history_axis'][0]['shaft_d']
dst = write_case('rod-spec-missing-shaft_d', 58, 70, ['Arrowhead'],
                 {'Arrowhead': 'Arrowhead | B023 EARLIER'}, rod_bad, [],
                 {'Arrowhead': 'Arrowhead | B023 EARLIER', 'Scale notch': 'Rod | B023 EARLIER'})
rc, p, crash, err = run(dst, 'rod-spec')
hit = kinds(p, 'head-geometry-refused', 'Arrowhead') if p else []
report('rod-spec-missing-shaft_d', rc == 1 and not crash and bool(hit) and 'shaft_d' in str(hit[0][3]),
       'rc=%s crash=%s %s' % (rc, crash, hit[:1]))

boat_bad = json.loads(json.dumps(BOAT)); del boat_bad['map_arrows']['items'][0]['length']
dst = write_case('boat-spec-missing-length', 58, 70, ['Arrowhead'],
                 {'Arrowhead': 'Arrowhead | galleon'}, boat_bad,
                 [{'boat': 'galleon', 'angle_deg': 0.0}], {'Arrowhead': 'Arrowhead | galleon'})
rc, p, crash, err = run(dst, 'boat-spec')
hit = kinds(p, 'head-geometry-refused', 'Arrowhead') if p else []
report('boat-spec-missing-length', rc == 1 and not crash and bool(hit) and 'length' in str(hit[0][3]),
       'rc=%s crash=%s %s' % (rc, crash, hit[:1]))

rod_place = json.loads(json.dumps(ROD))
rod_place['history_axis_placement'] = {'B023 EARLIER': {'start': [0.0, 0.0]}}  # no end
dst = write_case('rod-placement-malformed', 58, 70, ['Arrowhead'],
                 {'Arrowhead': 'Arrowhead | B023 EARLIER'}, rod_place, [],
                 {'Arrowhead': 'Arrowhead | B023 EARLIER', 'Scale notch': 'Rod | B023 EARLIER'})
rc, p, crash, err = run(dst, 'rod-place')
report('rod-placement-malformed', not crash and p is not None and rc == 1,
       'rc=%s crash=%s err=%s' % (rc, crash, err.strip().splitlines()[-1:]))

boat_ov = json.loads(json.dumps(BOAT))
boat_ov['map_arrows']['items'][0]['overlap'] = {'timing': 'static'}  # no factor
dst = write_case('boat-overlap-no-factor', 58, 70, ['Arrowhead'],
                 {'Arrowhead': 'Arrowhead | galleon'}, boat_ov,
                 [{'boat': 'galleon', 'angle_deg': 0.0}], {'Arrowhead': 'Arrowhead | galleon'})
rc, p, crash, err = run(dst, 'boat-ov')
report('boat-overlap-no-factor', not crash and p is not None and rc == 1,
       'rc=%s crash=%s err=%s' % (rc, crash, err.strip().splitlines()[-1:]))

boat_nan = json.loads(json.dumps(BOAT))
boat_nan['map_arrows']['items'][0]['overlap'] = {'timing': 'static', 'factor': float('nan')}
dst = write_case('boat-overlap-nan-factor', 58, 70, ['Arrowhead'],
                 {'Arrowhead': 'Arrowhead | galleon'}, boat_nan,
                 [{'boat': 'galleon', 'angle_deg': 0.0}], {'Arrowhead': 'Arrowhead | galleon'})
rc, p, crash, err = run(dst, 'boat-nan')
hg = p['fails_by_kind'].get('head-geometry', 0) if p else -1
report('boat-overlap-nan-factor', not crash and rc == 1 and hg > 0,
       'rc=%s crash=%s head-geometry fails=%s' % (rc, crash, hg))

# --- C: honest boat/rod judged; displacement changes geometry verdict, no refusal
def honest(tag, built, arrows, boats, rename, displace=None):
    dst = write_case(tag, 58, 70, ['Arrowhead'], built, arrows, boats, rename, displace)
    return run(dst, tag)

rc, p, crash, _ = honest('boat-baseline', {'Arrowhead': 'Arrowhead | galleon'}, BOAT,
                         [{'boat': 'galleon', 'angle_deg': 0.0}],
                         {'Arrowhead': 'Arrowhead | galleon'})
base_hg = p['fails_by_kind'].get('head-geometry', 0)
report('boat-baseline-judged', not crash and p['judged']['head_geometry'] == 13
       and not kinds(p, 'head-geometry-refused'),
       'judged=%s head-geometry=%s verdict=%s' % (p['judged']['head_geometry'], base_hg, p['verdict']))
rc, p2, crash, _ = honest('boat-displaced', {'Arrowhead': 'Arrowhead | galleon'}, BOAT,
                          [{'boat': 'galleon', 'angle_deg': 0.0}],
                          {'Arrowhead': 'Arrowhead | galleon'}, {'Arrowhead': 0.5})
disp = kinds(p2, 'head-geometry', 'Arrowhead')
report('boat-displaced-fails', not crash and len(disp) == 13 and not kinds(p2, 'head-geometry-refused'),
       'head-geometry fails=%s first=%s' % (len(disp), disp[:1]))

rc, p, crash, _ = honest('rod-baseline', {'Arrowhead': 'Arrowhead | B023 EARLIER'}, ROD, [],
                         {'Arrowhead': 'Arrowhead | B023 EARLIER', 'Scale notch': 'Rod | B023 EARLIER'})
report('rod-baseline-judged', not crash and p['judged']['head_geometry'] == 13
       and not kinds(p, 'head-geometry-refused'),
       'judged=%s head-geometry=%s' % (p['judged']['head_geometry'], p['fails_by_kind'].get('head-geometry', 0)))
rc, p2, crash, _ = honest('rod-displaced', {'Arrowhead': 'Arrowhead | B023 EARLIER'}, ROD, [],
                          {'Arrowhead': 'Arrowhead | B023 EARLIER', 'Scale notch': 'Rod | B023 EARLIER'},
                          {'Arrowhead': 0.5})
disp = kinds(p2, 'head-geometry', 'Arrowhead')
report('rod-displaced-fails', not crash and len(disp) == 13 and not kinds(p2, 'head-geometry-refused'),
       'head-geometry fails=%s first=%s' % (len(disp), disp[:1]))

# coexistence: refused same-name head + displaced boat head in one run;
# refusal leads proof list, geometry fail still counted in fails_by_kind
dst = write_case('coexist', 58, 70, ['Arrowhead', 'Scale notch'],
                 {'Arrowhead': 'Arrowhead | galleon'}, BOAT,
                 [{'boat': 'galleon', 'angle_deg': 0.0}],
                 {'Arrowhead': 'Arrowhead | galleon'}, {'Arrowhead': 0.5})
rc, p, crash, _ = run(dst, 'coexist')
report('coexist-refusal+geometry', not crash and rc == 1
       and p['fails'][0][2] == 'head-geometry-refused'
       and p['fails_by_kind'].get('head-geometry-refused') == 1
       and p['fails_by_kind'].get('head-geometry', 0) >= 1
       and sum(p['fails_by_kind'].values()) == p['n_fails'],
       'first=%s by_kind=%s n=%s' % (p['fails'][0][2], p['fails_by_kind'], p['n_fails']))

# --- D: missing head, never drawn in range (pres_frames empty guard)
dst = write_case('missing-never-drawn', 1, 13, ['Arrowhead'],
                 {'Arrowhead': 'Arrowhead | galleon'}, BOAT,
                 [{'boat': 'galleon', 'angle_deg': 0.0}],
                 {'Arrowhead': 'ZZZ missing plant'})
rc, p, crash, err = run(dst, 'missing-never-drawn')
hit = kinds(p, 'missing-in-gen', 'Arrowhead') if p else []
report('missing-never-drawn', not crash and rc == 1 and bool(hit),
       'rc=%s crash=%s %s' % (rc, crash, hit[:1]))

# --- E: refused-shape head not drawn in range: no refusal (nothing drawn to judge)
dst = write_case('refused-not-drawn', 1, 13, ['Arrowhead'], {}, EMPTY, [])
rc, p, crash, err = run(dst, 'refused-not-drawn')
report('refused-not-drawn', not crash and not kinds(p, 'head-geometry-refused'),
       'rc=%s verdict=%s refusal=none judged_head=%s' % (rc, p['verdict'], p['judged']['head_geometry']))

print('SUMMARY', sum(1 for _, ok in results if ok), '/', len(results), 'as expected;',
      'bad:', [t for t, ok in results if not ok])
shutil.rmtree(KB, ignore_errors=True)
