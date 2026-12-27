#!/usr/bin/env python3
"""U6-AXIS-DASH-4 probe: gen_only colour alpha > 0 on every judged
in-span frame in compare_u6 (REV-U6-AXIS-DASH-3 must-fix), against the
live declarations. Plants: Axis dash alpha-0 in span, alpha at the
declared minimum, partial alpha, absent/undrawn regression. Also
evaluates the declared alpha_keys over each span (linear keys, held
ends) to prove the > 0 rule cannot false-fail the fade. No Blender.
Run from project root."""
import json, os, sys, tempfile
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(ROOT)
sys.path.insert(0, 'unit6-build')
import compare_u6 as CMP  # noqa: E402

fails = []
def ok(name, cond, extra=''):
    print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else ' -- %r' % (extra,)))
    if not cond: fails.append(name)

entries = json.load(open('unit6-build/spec/intended-differences.json'))['entries']
dashes = ['Axis dash | axis-%d' % j for j in range(3)]
gen_only = [e for e in entries if e.get('kind') == 'gen_only']
spans = {e['object']: e['span_gen'] for e in gen_only}
print('live gen_only', len(gen_only), 'spans', spans)
ok('live gen_only = 3 Axis dash, spans 340-699/349-699/359-699',
   sorted(spans) == dashes and spans == {dashes[0]: [340, 699],
       dashes[1]: [349, 699], dashes[2]: [359, 699]}, gen_only)

# declared alpha_keys evaluated on every in-span frame: min must be > 0
items = json.load(open('unit6-build/spec/arrows.json'))['axis_dashes']['items']
mins = {}
for it in items:
    lo, hi = spans['Axis dash | ' + it['id']]
    ak = it['alpha_keys']
    vals = np.interp(np.arange(lo, hi + 1), [k[0] for k in ak],
                     [k[1] for k in ak])
    mins[it['id']] = float(vals.min())
print('declared alpha_keys in-span minima', mins,
      'overall min', min(mins.values()))
ok('declared alpha_keys > 0 every in-span frame, overall min 0.0015',
   len(items) == 3 and min(mins.values()) == 0.0015
   and all(v > 0 for v in mins.values()), mins)

cam_spec = json.load(open('unit6-build/spec/camera.json'))
cam = cam_spec['object']
_, intended, reference = CMP.mf9_paths(cam_spec)
src = CMP.gen2src(1319)

def write_dump(prefix, frames, extra):
    # extra: [(name, type, pres[nf], mw[nf,3,4])] or + alpha scalar/[nf]
    nf = len(frames)
    keys = [x[0] for x in extra]
    hdr = {'keys': keys, 'types': {x[0]: x[1] for x in extra},
           'frames': [frames[0], frames[-1]], 'n_frames': nf,
           'camera_key_exact': cam, 'sha256_before': 'probe'}
    json.dump(hdr, open(prefix + '.json', 'w'))
    mw = np.zeros((nf, len(keys), 3, 4), np.float32)
    pres = np.zeros((nf, len(keys)), np.uint8)
    col = np.ones((nf, len(keys), 4), np.float32)
    for i, x in enumerate(extra):
        pres[:, i] = x[2]; mw[:, i] = x[3]
        if len(x) > 4:
            col[:, i, 3] = x[4]
    mw.tofile(prefix + '.mw.f32')
    col.tofile(prefix + '.col.f32')
    pres.tofile(prefix + '.pres.u8')

def run(td, name, g0, gen_extra):
    nf = 8
    cam_row = (cam, 'CAMERA', np.ones(nf, np.uint8), intended[g0 - 1:g0 - 1 + nf])
    write_dump(os.path.join(td, name + '-gen'), list(range(g0, g0 + nf)),
               [cam_row] + list(gen_extra))
    ref_frames = list(range(src[g0 - 1], src[g0 + nf - 2] + 1))
    rnf = len(ref_frames)
    write_dump(os.path.join(td, name + '-ref'), ref_frames,
               [(cam, 'CAMERA', np.ones(rnf, np.uint8),
                 np.tile(reference[0], (rnf, 1, 1)))])
    out = os.path.join(td, name + '.proof.json')
    rc = CMP.main([os.path.join(td, name + '-gen'), '--ref',
                   os.path.join(td, name + '-ref'), '--out', out])
    return rc, json.load(open(out))

ident8 = np.tile(np.eye(3, 4), (8, 1, 1))
with tempfile.TemporaryDirectory(prefix='u6-axis-dash-4-') as td:
    drawn = [(d, 'MESH', np.ones(8, np.uint8), ident8) for d in dashes]
    rc, proof = run(td, 'drawn', 359, drawn)
    ok('gen_only drawn alpha 1 in span 359-366 PASS, declared 3',
       rc == 0 and proof['judged']['gen_only_declared'] == 3,
       proof.get('failures'))
    alpha0 = [(d, 'MESH', np.ones(8, np.uint8), ident8, 0.0) for d in dashes]
    rc, proof = run(td, 'alpha0', 359, alpha0)
    ok('plant alpha-0 in span x3 FAIL gen-only-alpha by name',
       rc == 1 and proof['failure_kinds'] == {'gen-only-alpha': 3}
       and sorted(f['object'] for f in proof['failures']) == dashes
       and all(f['frames'] == 8 for f in proof['failures']),
       proof.get('failures'))
    alpha_min = [(d, 'MESH', np.ones(8, np.uint8), ident8, 0.0015)
                 for d in dashes]
    rc, proof = run(td, 'alpha-min', 359, alpha_min)
    ok('alpha 0.0015 (declared minimum) in span PASS, no fade false-fail',
       rc == 0 and proof['verdict'] == 'PASS', proof.get('failures'))
    partial = [(dashes[0], 'MESH', np.ones(8, np.uint8), ident8),
               (dashes[1], 'MESH', np.ones(8, np.uint8), ident8),
               (dashes[2], 'MESH', np.ones(8, np.uint8), ident8,
                np.array([1, 1, 0, 0, 1, 1, 1, 1], np.float32))]
    rc, proof = run(td, 'alpha-partial', 359, partial)
    ok('plant partial alpha: axis-2 alpha-0 361-362 FAIL only those frames',
       rc == 1 and len(proof['failures']) == 1
       and proof['failures'][0]['kind'] == 'gen-only-alpha'
       and proof['failures'][0]['object'] == dashes[2]
       and proof['failures'][0]['frames'] == 2
       and proof['failures'][0]['first_gen'] == 361
       and proof['failures'][0]['last_gen'] == 362, proof.get('failures'))
    rc, proof = run(td, 'absent', 359, [])
    ok('regression absent Axis dash x3 FAIL gen-only-absent by name',
       rc == 1 and proof['failure_kinds'] == {'gen-only-absent': 3},
       proof.get('failures'))
    rc, proof = run(td, 'undrawn', 359,
                    [(d, 'MESH', np.zeros(8, np.uint8), ident8) for d in dashes])
    ok('regression present-undrawn x3 FAIL gen-only-undrawn by name',
       rc == 1 and proof['failure_kinds'] == {'gen-only-undrawn': 3},
       proof.get('failures'))

print('census gen_only 3 judged 3 alpha_min 0.0015')
print('PROBE', 'PASS' if not fails else 'FAIL %r' % fails)
sys.exit(1 if fails else 0)
