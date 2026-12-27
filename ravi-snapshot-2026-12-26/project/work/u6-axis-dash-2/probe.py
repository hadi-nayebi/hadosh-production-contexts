#!/usr/bin/env python3
"""U6-AXIS-DASH-2 probe: the 2 REV-U6-AXIS-DASH must-fixes, against the real
consumers. (1) compare_u6 entry parsing: live spec entries (60 removed pieces
+ 3 gen_only Axis dash lines) PASS a synthetic GEN/ref pair; removing one
entry of either kind FAILs by name; GEN dash outside its span FAILs.
(2) check_screen_floors: 'Axis dash | axis-*' classify line, scope admits,
table builder emits line rows, width floor judged (thin fails, floored passes).
No Blender. Run from project root."""
import json, os, sys, tempfile
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(ROOT)
sys.path.insert(0, 'unit6-build'); sys.path.insert(0, 'unit3-build')
import compare_u6 as CMP          # noqa: E402
import check_screen_floors as C   # noqa: E402

fails = []
def ok(name, cond, extra=''):
    print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else ' -- %r' % (extra,)))
    if not cond: fails.append(name)

fill = json.load(open('unit6-build/spec-pending/u6-axis-dash-fill.json'))
spans = {it['id']: it['drawn_runs'][0] for it in fill['axis_dashes']['items']}
pieces = ['Axis %d %d' % (j, i) for j in range(3) for i in range(-10, 10)]
dashes = ['Axis dash | axis-%d' % j for j in range(3)]
spec_entries = json.load(open('unit6-build/spec/intended-differences.json'))['entries']
axis_entries = [e for e in spec_entries if e['object'] in pieces + dashes]
ok('spec: 60 removed (full-film span, ref pres all frames) + 3 gen_only (per-axis spans)',
   len(axis_entries) == 63
   and sorted(e['object'] for e in axis_entries if e['kind'] == 'removed_v6/must_not_draw_gen') == sorted(pieces)
   and sorted(e['object'] for e in axis_entries if e['kind'] == 'gen_only') == sorted(dashes)
   and all(e['span_gen'] == ([1, 2323] if e['kind'] == 'removed_v6/must_not_draw_gen'
                             else spans['axis-' + e['object'][-1]]) for e in axis_entries)
   and not any(e['object'].startswith('Axis 0/1/2') for e in spec_entries),
   [(e['object'], e['kind'], e['span_gen']) for e in axis_entries][:5])
ok('fill mirror entries == spec axis entries',
   sorted(map(lambda e: json.dumps(e, sort_keys=True), fill['intended_difference']['entries']))
   == sorted(map(lambda e: json.dumps(e, sort_keys=True), axis_entries)))

cam_spec = json.load(open('unit6-build/spec/camera.json'))
cam = cam_spec['object']
_, intended, reference = CMP.mf9_paths(cam_spec)
G0, G1 = 340, 380
nf = G1 - G0 + 1
src = CMP.gen2src(G1)

def write_dump(prefix, frames, keys, cam_mw, pres_map):
    n = len(frames)
    hdr = {'keys': keys, 'types': {k: ('CAMERA' if k == cam else 'MESH') for k in keys},
           'frames': [frames[0], frames[-1]], 'n_frames': n,
           'camera_key_exact': cam, 'sha256_before': 'probe'}
    json.dump(hdr, open(prefix + '.json', 'w'))
    mw = np.tile(np.eye(3, 4, dtype=np.float32), (n, len(keys), 1, 1))
    mw[:, 0] = cam_mw
    mw.tofile(prefix + '.mw.f32')
    np.ones((n, len(keys), 4), np.float32).tofile(prefix + '.col.f32')
    pres = np.zeros((n, len(keys)), np.uint8); pres[:, 0] = 1
    for k, frames_on in pres_map.items():
        for f in frames_on:
            if frames[0] <= f <= frames[-1]:
                pres[f - frames[0], keys.index(k)] = 1
    pres.tofile(prefix + '.pres.u8')

def run_compare(td, name, entries, gen_pres_extra=None, g0=None, g1=None):
    g0, g1 = G0 if g0 is None else g0, G1 if g1 is None else g1
    spec_dir = os.path.join(td, name + '-spec'); os.makedirs(spec_dir)
    json.dump(cam_spec, open(os.path.join(spec_dir, 'camera.json'), 'w'))
    json.dump({'entries': entries}, open(os.path.join(spec_dir, 'intended-differences.json'), 'w'))
    gen_pres = {dashes[j]: range(max(g0, spans['axis-%d' % j][0]), min(g1, spans['axis-%d' % j][1]) + 1) for j in range(3)}
    if gen_pres_extra: gen_pres.update(gen_pres_extra)
    write_dump(os.path.join(td, name + '-gen'), list(range(g0, g1 + 1)), [cam] + dashes,
               intended[g0 - 1:g1].astype(np.float32), gen_pres)
    ref_frames = list(range(src[g0 - 1], src[g1 - 1] + 1))
    # ref pieces drawn on every ref frame (compare aligns by retime; span masks are GEN frames)
    write_dump(os.path.join(td, name + '-ref'), ref_frames, [cam] + pieces,
               np.tile(reference[0], (len(ref_frames), 1, 1)).astype(np.float32),
               {p: ref_frames for p in pieces})
    out = os.path.join(td, name + '.proof.json')
    rc = CMP.main([os.path.join(td, name + '-gen'), '--ref', os.path.join(td, name + '-ref'),
                   '--out', out, '--spec', spec_dir])
    return rc, json.load(open(out))

with tempfile.TemporaryDirectory(prefix='u6-axis-dash-2-') as td:
    rc, proof = run_compare(td, 'live-early', spec_entries, g0=1, g1=8)
    ok('compare GEN 1-8 (before visible run, ref pieces pres): full-film removed span PASSes',
       rc == 0 and proof['verdict'] == 'PASS', proof.get('failures'))
    rc, proof = run_compare(td, 'live', spec_entries)
    ok('compare live entries: 60 ref pieces + 3 GEN dash lines PASS',
       rc == 0 and proof['verdict'] == 'PASS'
       and proof['judged']['removed_declared'] == 60 and proof['judged']['gen_only_declared'] == 3,
       proof.get('failures'))
    for drop, kind in (('Axis 1 -3', 'drawn-in-ref-not-in-gen'),
                       ('Axis dash | axis-2', 'drawn-in-gen-not-in-ref')):
        rc, proof = run_compare(td, 'drop-' + drop.replace(' ', '_').replace('|', ''),
                                [e for e in spec_entries if e['object'] != drop])
        hit = [f for f in proof['failures'] if f['object'] == drop and f['kind'] == kind]
        ok('plant remove %r entry -> FAIL %s by name (only that object)' % (drop, kind),
           rc == 1 and len(hit) == 1 and len(proof['failures']) == 1, proof['failures'])
    rc, proof = run_compare(td, 'early', spec_entries,
                            {'Axis dash | axis-2': range(G0, G1 + 1)})  # span starts 359
    hit = [f for f in proof['failures'] if f['object'] == 'Axis dash | axis-2']
    ok('plant GEN dash drawn before its span (340 < 359) -> FAIL by name',
       rc == 1 and hit and hit[0]['kind'] == 'drawn-in-gen-not-in-ref'
       and hit[0]['first_gen'] == G0 and hit[0]['last_gen'] == 358, proof['failures'])

# ---- screen floors ----
ok('classify Axis dash lines = line (not None, not excluded)',
   all(C.classify(d) == 'line' for d in dashes), [C.classify(d) for d in dashes])
rows, excluded = C.scope({'keys': dashes, 'types': {d: 'MESH' for d in dashes}})
ok('scope admits 3 Axis dash MESH keys as lines', rows == [(d, 'line') for d in dashes], rows)

def bar(half_w):
    return [[sx * 1.0, sy * half_w, sz * half_w] for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
def floors(half_w):
    meta = {'keys': [dashes[0]], 'types': {dashes[0]: 'MESH'}}
    geom = {dashes[0]: {'code': 'ME', 'verts': bar(half_w)}}
    table, _ = C.table_from_geometry(meta, geom, [{'path': 'synthetic.blend', 'sha256': '0' * 64}])
    F = 5
    mw = np.zeros((F, 2, 3, 4)); mw[:, 0] = np.eye(3, 4); mw[:, 1] = np.eye(3, 4)
    mw[:, 1, 2, 3] = -10.0
    dump = {'meta': {}, 'cam_key': 'Cam', 'pos': {'Cam': 0, dashes[0]: 1}, 'mw': mw,
            'col': np.ones((F, 2, 4)), 'pres': np.ones((F, 2), np.uint8),
            'ch': np.array([[35.0, 36.0]] * F), 'channels': ['camera|lens', 'camera|sensor_width'],
            'frames': [1, F], 'res': [1280, 720]}
    return table, C.check_screen_floors(table, dump)
# width px at depth 10, 1280 wide: 2*half_w/10 * (35/36*1280); half_w .00624 -> 1.553px, .005 -> 1.244px
table, (good, probs, stats) = floors(0.00624)
ok('builder table row kind=line; 1.55px Axis dash width judged and passes floor',
   table['elements'][0]['kind'] == 'line' and good
   and stats[dashes[0]]['frames_judged'] == 5
   and abs(stats[dashes[0]]['min_width_px'] - 1.553) < 0.01, (probs, stats))
table, (good, probs, stats) = floors(0.005)
ok('1.24px Axis dash width judged and FAILS 1.5px floor by name',
   not good and any(dashes[0] in p and 'line below' in p for p in probs)
   and stats[dashes[0]]['frames_below'] == 5, probs)

print('census axis objects 63 judged 63 (60 removed pieces + 3 gen_only dash lines)')
print('PROBE', 'PASS' if not fails else 'FAIL %r' % fails)
sys.exit(1 if fails else 0)
