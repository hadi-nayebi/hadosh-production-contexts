#!/usr/bin/env python3
"""U4-COMPARE-FIX-REDO plants: nested declaration inputs the head judges
dereference (rod history_axis_placement start/end; boat overlap) refuse by
name as head-geometry-refused, proof written, never a traceback. Honest
shapes still judged. GEN = v3 slice copies f58-70 in throwaway kb/ dirs.

From PROJ: python3 work/u4-compare-fix-redo/plants_nested.py
"""
import copy, json, os, shutil, subprocess, sys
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

BOAT = {'history_axis': [], 'history_axis_placement': {},
        'map_arrows': {'items': [{'id': 'galleon', 'shaft_d': 0.018,
                                  'length': 1.355, 'surface_z': 0.083}]}}
ROD = {'history_axis': [{'id': 'B023 EARLIER', 'shaft_d': 0.018,
                         'length': 0.852, 'surface_z': 0.083}],
       'history_axis_placement': {}, 'map_arrows': {'items': []}}
ROD_RENAME = {'Arrowhead': 'Arrowhead | B023 EARLIER',
              'Scale notch': 'Rod | B023 EARLIER'}
BOAT_RENAME = {'Arrowhead': 'Arrowhead | galleon'}


def write_case(tag, built, arrows, boats, rename):
    dst = os.path.join(KB, tag)
    shutil.rmtree(dst, ignore_errors=True)
    os.makedirs(os.path.join(dst, 'spec'))
    decl = {'built_names': built, 'replaced_by': {}, 'differences': [
        {'id': 'arrow-world-size', 'objects': ['Arrowhead'], 'span': '1-1962'}]}
    for fn, v in {'intended-differences.json': decl,
                  'leaders.json': {'items': [], 'more_items': []},
                  'arrows.json': arrows, 'boats_map.json': {'boats': boats},
                  'sets.json': {'grid': {'instance': {'origin': [0.0, 0.0, 0.0]}}},
                  'look.json': {'params': []}}.items():
        json.dump(v, open(os.path.join(dst, 'spec', fn), 'w'))
    gh = dict(h); gh['frames'] = [58, 70]; gh['n_frames'] = 13
    keys = [rename.get(k, k) for k in h['keys']]
    gh['keys'] = keys
    gh['types'] = {k: h['types'][o] for k, o in zip(keys, h['keys'])}
    json.dump(gh, open(os.path.join(dst, 'gen.json'), 'w'))
    sl = slice(58 - h['frames'][0], 70 - h['frames'][0] + 1)
    for key, suf in (('mw', '.mw.f32'), ('col', '.col.f32'),
                     ('pres', '.pres.u8'), ('ch', '.ch.f32')):
        np.ascontiguousarray(np.array(D[key][sl])).tofile(os.path.join(dst, 'gen' + suf))
    return dst


def run(dst):
    out = os.path.join(dst, 'proof.json')
    r = subprocess.run([sys.executable, CMP, dst, '--gen', 'gen', '--ref', REF,
                        '--out', out, '--spec', os.path.join(dst, 'spec')],
                       capture_output=True, text=True)
    p = json.load(open(out)) if os.path.exists(out) else None
    shutil.rmtree(dst, ignore_errors=True)
    return r.returncode, p, 'Traceback' in r.stderr, r.stderr[-300:]


results = []
def report(tag, ok, detail):
    results.append((tag, ok))
    print(('OK  ' if ok else 'BAD '), tag, detail, flush=True)


def refused(tag, built, arrows, boats, rename, word):
    rc, p, crash, err = run(write_case(tag, built, arrows, boats, rename))
    hit = [f for f in p['fails'] if f[2] == 'head-geometry-refused'
           and f[1] == 'Arrowhead' and word in str(f[3])] if p else []
    report(tag, rc == 1 and not crash and p is not None and bool(hit),
           'rc=%s crash=%s proof=%s refusal=%s' % (rc, crash, p is not None, hit[:1]))


def judged(tag, built, arrows, boats, rename):
    rc, p, crash, err = run(write_case(tag, built, arrows, boats, rename))
    hit = [f for f in p['fails'] if f[2] == 'head-geometry-refused'] if p else [1]
    report(tag, not crash and p is not None and not hit
           and p['judged']['head_geometry'] == 13,
           'rc=%s crash=%s judged=%s refusal=%s'
           % (rc, crash, p['judged']['head_geometry'] if p else None, hit[:1]))


# --- rod placement malformed -> refused by name (reviewer plants first)
for tag, place in [
        ('rod-placement-missing-end', {'B023 EARLIER': {'start': [0.0, 0.0]}}),
        ('rod-placement-missing-start', {'B023 EARLIER': {'end': [0.0, 1.0]}}),
        ('rod-placement-entry-list', {'B023 EARLIER': [[0.0, 0.0], [0.0, 1.0]]}),
        ('rod-placement-entry-none', {'B023 EARLIER': None}),
        ('rod-placement-entry-falsy-list', {'B023 EARLIER': []}),
        ('rod-placement-start-string', {'B023 EARLIER': {'start': 'ab', 'end': [0.0, 1.0]}}),
        ('rod-placement-start-len3', {'B023 EARLIER': {'start': [0.0, 0.0, 0.0], 'end': [0.0, 1.0]}}),
        ('rod-placement-start-nan', {'B023 EARLIER': {'start': [float('nan'), 0.0], 'end': [0.0, 1.0]}}),
        ('rod-placement-end-bool', {'B023 EARLIER': {'start': [0.0, 0.0], 'end': [True, 1.0]}}),
        ('rod-placement-end-huge-int', {'B023 EARLIER': {'start': [0.0, 0.0], 'end': [10 ** 400, 1.0]}}),
        ('rod-placement-start-equals-end', {'B023 EARLIER': {'start': [0.0, 0.0], 'end': [0.0, 0.0]}})]:
    a = copy.deepcopy(ROD); a['history_axis_placement'] = place
    refused(tag, {'Arrowhead': 'Arrowhead | B023 EARLIER'}, a, [], ROD_RENAME,
            'history_axis_placement')
a = copy.deepcopy(ROD); a['history_axis_placement'] = [['B023 EARLIER']]
refused('rod-placement-container-list', {'Arrowhead': 'Arrowhead | B023 EARLIER'},
        a, [], ROD_RENAME, 'history_axis_placement')

# honest rod: live placement pair and absent placement both judged, no refusal
a = copy.deepcopy(ROD)
a['history_axis_placement'] = {'B023 EARLIER': {'start': [0.1, -0.497], 'end': [0.1, 0.355]}}
judged('rod-placement-honest-judged', {'Arrowhead': 'Arrowhead | B023 EARLIER'},
       a, [], ROD_RENAME)
judged('rod-placement-absent-judged', {'Arrowhead': 'Arrowhead | B023 EARLIER'},
       copy.deepcopy(ROD), [], ROD_RENAME)

# --- boat overlap malformed -> refused by name (reviewer plant first)
for tag, ov, word in [
        ('boat-overlap-missing-factor', {'timing': 'static'}, 'factor'),
        ('boat-overlap-list', [{'timing': 'static', 'factor': 0.8}], 'overlap'),
        ('boat-overlap-falsy-list', [], 'overlap'),
        ('boat-overlap-zero', 0, 'overlap'),
        ('boat-overlap-factor-nan', {'timing': 'static', 'factor': float('nan')}, 'factor'),
        ('boat-overlap-factor-inf', {'timing': 'static', 'factor': float('inf')}, 'factor'),
        ('boat-overlap-factor-bool', {'timing': 'static', 'factor': True}, 'factor'),
        ('boat-overlap-factor-string', {'timing': 'static', 'factor': '0.8'}, 'factor'),
        ('boat-overlap-factor-huge-int', {'timing': 'static', 'factor': 10 ** 400}, 'factor'),
        ('boat-overlap-timing-missing', {'factor': 0.8}, 'timing'),
        ('boat-overlap-timing-wrong-type', {'timing': 123, 'factor': 0.8}, 'timing'),
        ('boat-overlap-timing-unknown', {'timing': 'Static', 'factor': 0.8}, 'timing')]:
    a = copy.deepcopy(BOAT); a['map_arrows']['items'][0]['overlap'] = ov
    refused(tag, {'Arrowhead': 'Arrowhead | galleon'}, a,
            [{'boat': 'galleon', 'angle_deg': 0.0}], BOAT_RENAME, word)
a = copy.deepcopy(BOAT); a['map_arrows']['items'][0]['clearance'] = 'high'
refused('boat-clearance-string', {'Arrowhead': 'Arrowhead | galleon'}, a,
        [{'boat': 'galleon', 'angle_deg': 0.0}], BOAT_RENAME, 'clearance')

# honest boat: static factor, episode (factor not dereferenced by this judge),
# overlap None and absent all judged, no refusal
for tag, ov in [('boat-overlap-static-honest-judged', {'timing': 'static', 'factor': 0.826}),
                ('boat-overlap-episode-judged', {'timing': 'episode', 'factor': 0.826}),
                ('boat-overlap-none-judged', None)]:
    a = copy.deepcopy(BOAT); a['map_arrows']['items'][0]['overlap'] = ov
    judged(tag, {'Arrowhead': 'Arrowhead | galleon'}, a,
           [{'boat': 'galleon', 'angle_deg': 0.0}], BOAT_RENAME)
judged('boat-overlap-absent-judged', {'Arrowhead': 'Arrowhead | galleon'},
       copy.deepcopy(BOAT), [{'boat': 'galleon', 'angle_deg': 0.0}], BOAT_RENAME)

print('SUMMARY', sum(1 for _, ok in results if ok), '/', len(results),
      'as expected; bad:', [t for t, ok in results if not ok])
shutil.rmtree(KB, ignore_errors=True)
sys.exit(0 if all(ok for _, ok in results) else 1)
