"""REV-U6-COMPARE-CAM unseen plants, end to end through compare_u6.main
on synthetic dumps in a temp dir. No live files touched."""
import copy, json, os, sys, tempfile
import numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'unit6-build'))
import compare_u6 as C

cam_spec = json.load(open(os.path.join(ROOT, 'unit6-build/spec/camera.json')))
entries0 = json.load(open(os.path.join(
    ROOT, 'unit6-build/spec/intended-differences.json')))
scope, intended, reference = C.mf9_paths(cam_spec)
cam = cam_spec['object']
good = intended[:8].copy()

def write_dump(prefix, frames, cam_mw):
    nf = frames[1] - frames[0] + 1
    hdr = {'keys': [cam, 'Box'], 'types': {cam: 'CAMERA', 'Box': 'MESH'},
           'frames': frames, 'n_frames': nf, 'camera_key_exact': cam,
           'sha256_before': 'probe'}
    json.dump(hdr, open(prefix + '.json', 'w'))
    mw = np.zeros((nf, 2, 3, 4), np.float32)
    mw[:, 0] = cam_mw
    mw[:, 1] = np.eye(3, 4)
    mw.tofile(prefix + '.mw.f32')
    np.tile(np.array([1, 1, 1, 1], np.float32), (nf, 2, 1)).tofile(prefix + '.col.f32')
    np.ones((nf, 2), np.uint8).tofile(prefix + '.pres.u8')

results = []
with tempfile.TemporaryDirectory(prefix='rev-u6-cam-') as td:
    def run(name, gen_cam, mutate=None):
        write_dump(os.path.join(td, name + '-gen'), [1, 8], gen_cam)
        write_dump(os.path.join(td, name + '-ref'), [1, 8],
                   np.tile(reference[0], (8, 1, 1)))
        argv = [os.path.join(td, name + '-gen'), '--ref',
                os.path.join(td, name + '-ref'), '--out',
                os.path.join(td, name + '.proof.json')]
        if mutate:
            sd = os.path.join(td, name + '-spec'); os.makedirs(sd)
            c, e = copy.deepcopy(cam_spec), copy.deepcopy(entries0)
            mutate(c, e)
            json.dump(c, open(os.path.join(sd, 'camera.json'), 'w'))
            json.dump(e, open(os.path.join(sd, 'intended-differences.json'), 'w'))
            argv += ['--spec', sd]
        rc = C.main(argv)
        proof = json.load(open(os.path.join(td, name + '.proof.json')))
        kinds = proof.get('failure_kinds') or proof.get('input_malformed')
        results.append((name, rc, kinds))
        print('PROBE', name, 'rc', rc, kinds)
        return rc, proof

    s = good.copy(); s[:, 0, 3] += 9e-5
    rc, p = run('inside-tol-9e-5', s); assert rc == 0, p
    s = good.copy(); s[:, 0, 3] += 1.1e-4
    rc, p = run('outside-tol-1.1e-4', s)
    assert rc == 1 and 'camera-not-on-mf9-intended-path' in p['failure_kinds'], p
    s = good.copy(); s[2, 0, 3] = np.inf
    rc, p = run('inf-camera', s)
    assert rc == 1 and 'camera-not-on-mf9-intended-path' in p['failure_kinds'], p
    s = good.copy(); s[:, :, 0] *= -1   # mirrored rotation, same position
    rc, p = run('mirrored-camera', s)
    assert rc == 1 and 'camera-not-on-mf9-intended-path' in p['failure_kinds'], p
    # unseen spelling of the declaration: must fail closed as undeclared
    def spell(c, e):
        for x in e['entries']:
            if x['object'] == cam:
                x['kind'] = 'intended '
    rc, p = run('decl-kind-trailing-space', good, spell)
    assert rc == 1 and 'camera-mf9-undeclared' in p['failure_kinds'], p
    def partial(c, e):
        for x in e['entries']:
            if x['object'] == cam:
                x['span_gen'] = [1, 4]
    rc, p = run('decl-partial-span', good, partial)
    assert rc == 1 and 'camera-mf9-undeclared' in p['failure_kinds'], p
    # concurrent gen_only/removed exemption naming the camera cannot exempt it
    def exempt(c, e):
        e['entries'].append({'object': cam, 'channel': 'presence',
                             'span_gen': [1, 1319], 'kind': 'gen_only'})
        e['entries'].append({'object': cam, 'channel': 'presence',
                             'span_gen': [1, 1319],
                             'kind': 'removed_v6/must_not_draw_gen'})
    rc, p = run('camera-exempt-entry-refpath', reference[:8].copy(), exempt)
    assert rc == 1 and 'camera-not-on-mf9-intended-path' in p['failure_kinds'], p
    def deg0(c, e):
        c['rig']['mf9']['orbit_deg'] = 0
    rc, p = run('mf9-orbit-deg-0', good, deg0)
    assert rc == 2 and 'orbit_deg' in p['input_malformed'], p
    def degnan(c, e):
        c['rig']['mf9']['orbit_deg'] = float('nan')
    rc, p = run('mf9-orbit-deg-nan', good, degnan)
    assert rc == 2 and 'orbit_deg' in p['input_malformed'], p

# census: live camera declarations outside the exact claimed spelling
cam_entries = [x for x in entries0['entries'] if x['object'] == cam]
outside = [x for x in cam_entries
           if not (x.get('kind') == 'intended' and x.get('channel') == 'matrix')]
print('CENSUS camera entries', len(cam_entries),
      'outside exact kind=intended/channel=matrix', len(outside),
      'total entries', len(entries0['entries']))
assert len(cam_entries) == 1 and not outside
print('REV-U6-COMPARE-CAM probes PASS', len(results))
