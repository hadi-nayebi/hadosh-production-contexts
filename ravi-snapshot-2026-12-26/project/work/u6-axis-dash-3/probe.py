#!/usr/bin/env python3
"""U6-AXIS-DASH-3 probe: gen_only presence requirement + exact kind +
intended-rotation consumption in compare_u6, against live declarations.
Plants: Axis dash absent / present-undrawn / partial-span, kind
not_gen_only, rotation label facing vs screen-parallel. No Blender.
Run from project root."""
import collections, json, os, sys, tempfile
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
kinds = collections.Counter(e.get('kind') for e in entries)
print('live entries', len(entries), 'kinds', dict(sorted(kinds.items())))
dashes = ['Axis dash | axis-%d' % j for j in range(3)]
gen_only = [e for e in entries if e.get('kind') == 'gen_only']
ok('live gen_only = 3 Axis dash, spans 340-699/349-699/359-699',
   sorted(e['object'] for e in gen_only) == dashes
   and {e['object']: e['span_gen'] for e in gen_only} == {
       dashes[0]: [340, 699], dashes[1]: [349, 699], dashes[2]: [359, 699]},
   gen_only)
overlay = json.load(open(
    'work/kit-text-facing/spec-overlay/intended-differences.json'))['entries']
rot = [e for e in overlay if e.get('channel') == 'rotation'
       and e.get('kind') == 'intended']
print('overlay rotation entries', len(rot),
      'objects', sorted(e['object'] for e in rot))
ok('overlay declares 11 rotation labels, span to 1319',
   len(rot) == 11 and all(e['span_gen'][1] == 1319 for e in rot), rot)

cam_spec = json.load(open('unit6-build/spec/camera.json'))
cam = cam_spec['object']
_, intended, reference = CMP.mf9_paths(cam_spec)
src = CMP.gen2src(1319)

def write_dump(prefix, frames, extra):
    # extra: [(name, type, pres[nf], mw[nf,3,4])]; camera row is extra[0]
    nf = len(frames)
    keys = [x[0] for x in extra]
    hdr = {'keys': keys, 'types': {x[0]: x[1] for x in extra},
           'frames': [frames[0], frames[-1]], 'n_frames': nf,
           'camera_key_exact': cam, 'sha256_before': 'probe'}
    json.dump(hdr, open(prefix + '.json', 'w'))
    mw = np.zeros((nf, len(keys), 3, 4), np.float32)
    pres = np.zeros((nf, len(keys)), np.uint8)
    for i, x in enumerate(extra):
        pres[:, i] = x[2]; mw[:, i] = x[3]
    mw.tofile(prefix + '.mw.f32')
    np.ones((nf, len(keys), 4), np.float32).tofile(prefix + '.col.f32')
    pres.tofile(prefix + '.pres.u8')

def run(td, name, g0, entries_, gen_extra, ref_extra=()):
    nf = 8
    spec_dir = os.path.join(td, name + '-spec'); os.makedirs(spec_dir)
    json.dump(cam_spec, open(os.path.join(spec_dir, 'camera.json'), 'w'))
    json.dump({'entries': entries_},
              open(os.path.join(spec_dir, 'intended-differences.json'), 'w'))
    cam_row = (cam, 'CAMERA', np.ones(nf, np.uint8), intended[g0 - 1:g0 - 1 + nf])
    write_dump(os.path.join(td, name + '-gen'), list(range(g0, g0 + nf)),
               [cam_row] + list(gen_extra))
    ref_frames = list(range(src[g0 - 1], src[g0 + nf - 2] + 1))
    # ref dump must cover retime-mapped frames; pad rows to its frame count
    rnf = len(ref_frames)
    ref_cam = (cam, 'CAMERA', np.ones(rnf, np.uint8),
               np.tile(reference[0], (rnf, 1, 1)))
    padded = []
    for n_, t_, p_, m_ in ref_extra:
        pp = np.ones(rnf, np.uint8)
        mm = np.tile(np.eye(3, 4), (rnf, 1, 1)) if m_ is None else \
            np.concatenate([m_, np.tile(m_[-1:], (rnf - nf, 1, 1))]) \
            if rnf > nf else m_[:rnf]
        padded.append((n_, t_, pp, mm))
    write_dump(os.path.join(td, name + '-ref'), ref_frames, [ref_cam] + padded)
    out = os.path.join(td, name + '.proof.json')
    rc = CMP.main([os.path.join(td, name + '-gen'), '--ref',
                   os.path.join(td, name + '-ref'), '--out', out,
                   '--spec', spec_dir])
    return rc, json.load(open(out))

ident8 = np.tile(np.eye(3, 4), (8, 1, 1))
with tempfile.TemporaryDirectory(prefix='u6-axis-dash-3-') as td:
    drawn = [(d, 'MESH', np.ones(8, np.uint8), ident8) for d in dashes]
    rc, proof = run(td, 'drawn', 359, entries, drawn)
    ok('gen_only drawn every judged frame in span PASS, declared 3',
       rc == 0 and proof['judged']['gen_only_declared'] == 3, proof.get('failures'))
    rc, proof = run(td, 'absent', 359, entries, [])
    ok('plant absent Axis dash x3 FAIL gen-only-absent by name',
       rc == 1 and proof['failure_kinds'] == {'gen-only-absent': 3}
       and sorted(f['object'] for f in proof['failures']) == dashes,
       proof.get('failures'))
    rc, proof = run(td, 'undrawn', 359, entries,
                    [(d, 'MESH', np.zeros(8, np.uint8), ident8) for d in dashes])
    ok('plant present-undrawn Axis dash x3 FAIL gen-only-undrawn by name',
       rc == 1 and proof['failure_kinds'] == {'gen-only-undrawn': 3},
       proof.get('failures'))
    partial = [(dashes[0], 'MESH', np.ones(8, np.uint8), ident8),
               (dashes[1], 'MESH', np.ones(8, np.uint8), ident8),
               (dashes[2], 'MESH', np.array([0, 0, 0, 0, 1, 1, 0, 0], np.uint8),
                ident8)]
    rc, proof = run(td, 'partial', 355, entries, partial)
    ok('plant partial-span: axis-2 undrawn 361-362 in span FAIL only, '
       'undrawn before span 355-358 not judged',
       rc == 1 and len(proof['failures']) == 1
       and proof['failures'][0]['object'] == dashes[2]
       and proof['failures'][0]['frames'] == 2
       and proof['failures'][0]['first_gen'] == 361
       and proof['failures'][0]['last_gen'] == 362, proof.get('failures'))
    bad = [dict(e, kind='not_gen_only') if e.get('kind') == 'gen_only' else e
           for e in entries]
    rc, proof = run(td, 'badkind', 359, bad, drawn)
    ok('plant kind not_gen_only refused by name (exact kind match)',
       rc == 2 and 'kind not in vocabulary' in proof.get('input_malformed', ''),
       proof.get('input_malformed'))
    # rotation consumption: live entries + overlay rotation declarations
    merged = [e for e in entries if e.get('channel') != 'rotation'] + rot
    cam82 = intended[81:89]
    # label near camera aim, offset sideways; ref basis = camera basis
    # (screen-parallel), facing +Z to camera deviates ~14deg from ref
    facing = np.zeros((8, 3, 4)); ref_mw = np.zeros((8, 3, 4))
    for i, cm in enumerate(cam82):
        pos = cm[:, 3] - 2.0 * cm[:, 2] + 0.5 * cm[:, 0]
        z = cm[:, 3] - pos; z /= np.linalg.norm(z)
        x = cm[:, 0] - z * float(cm[:, 0] @ z); x /= np.linalg.norm(x)
        facing[i, :, 0], facing[i, :, 1], facing[i, :, 2] = \
            x, np.cross(z, x), z
        facing[i, :, 3] = pos
        ref_mw[i, :, :3] = cm[:, :3]; ref_mw[i, :, 3] = pos
    ref_label = [('ID cutter', 'FONT', np.ones(8, np.uint8), ref_mw)]
    rc, proof = run(td, 'rot-facing', 82, merged,
                    [('ID cutter', 'FONT', np.ones(8, np.uint8), facing)],
                    ref_label)
    ok('rotation label +Z to camera PASS (translation/scale vs ref), '
       'rotation_declared 2 in judged range 82-89 (ID cutter+ID houseboat)',
       rc == 0 and proof['judged']['rotation_declared'] == 2,
       proof.get('failures'))
    rc, proof = run(td, 'rot-parallel', 82, merged,
                    [('ID cutter', 'FONT', np.ones(8, np.uint8), ref_mw)],
                    ref_label)
    ok('plant screen-parallel label FAIL rotation-not-facing-camera by name',
       rc == 1 and 'rotation-not-facing-camera' in proof['failure_kinds'],
       proof.get('failures'))

print('census gen_only 3 judged 3 rotation overlay 11')
print('PROBE', 'PASS' if not fails else 'FAIL %r' % fails)
sys.exit(1 if fails else 0)
