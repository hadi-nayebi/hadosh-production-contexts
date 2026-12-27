"""U1-GEN-EVALDUMP (c) gate proof harness, plain Python.

  python3 unit1-build/gate_ref_proof.py FD WD OUTJSON [--expect pass|fail]

1. Runs the render gate (origin-grid/stability/motion_audit.py, gate mode) from the given frame + world dumps.
2. With --reference (default): the dumps are the approved reference (FIX1, depsgraph): the gate must PASS, AND three
   known-bad copies made from them must FAIL with the expected check:
     KB1 an animated object re-written to ride with the camera (fixed camera-space offset)  -> W1
     KB2 frame dump eval_mode='fcurve' (stored keys)                                     -> G0
     KB3 world dump not_evaluated=['Direction | head']                                   -> G0
   A gate that does not pass the reference and fail every known-bad gives no verdict on GEN (exit 2).
3. With --target: the dumps are GEN: exit 0 only on GATE RESULT PASS.
"""
import json, os, sys, copy, io, contextlib
import numpy as np
ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, os.path.join(ROOT, 'origin-grid', 'stability'))
import motion_audit as MA


def run(fd, wd, tmp, tag):
    pf, pw, po = (os.path.join(tmp, '%s.%s.json' % (tag, x)) for x in ('fd', 'wd', 'gate'))
    json.dump(fd, open(pf, 'w')); json.dump(wd, open(pw, 'w'))
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = MA.main(['--from-frame-dump', pf, '--from-dump', pw, '--out', po])
    out = json.load(open(po))
    return rc, out, [l for l in buf.getvalue().splitlines() if l.startswith(('FAIL', 'GATE RESULT', 'WAIVED', 'PASS G0'))]


def pin_to_camera(wd):
    """KB1: pick an animated object with matrices on the camera-moving frames and make it ride with the camera."""
    cams = {int(f): np.asarray(M, float) for f, M in wd['camera'].items()}
    fs = sorted(cams)
    moving = [f for f0, f in zip(fs, fs[1:]) if np.abs(cams[f] - cams[f0]).max() > 1e-4]
    if len(moving) < 3:
        raise SystemExit('KB1 needs a moving camera in the reference dump')
    name = sorted(wd['objects'])[0]
    ob = wd['objects'][name]
    off = np.array([[1, 0, 0, 0.1], [0, 1, 0, 0.05], [0, 0, 1, -2.0], [0, 0, 0, 1]], float)
    ob['m'] = {str(f): (cams[f] @ off).tolist() for f in fs}
    ob['text'] = False
    return name


def main(argv):
    fd0, wd0, outp = json.load(open(argv[0])), json.load(open(argv[1])), argv[2]
    target = '--target' in argv
    tmp = os.path.join(os.path.dirname(os.path.abspath(outp)), 'gate-proof-tmp'); os.makedirs(tmp, exist_ok=True)
    rows = []
    rc, out, lines = run(fd0, wd0, tmp, 'target' if target else 'reference')
    rows.append(dict(case='GEN gate' if target else 'REFERENCE gate must PASS', rc=rc, result=out['result'],
                     failed=out.get('failed'), ok=(out['result'] == 'PASS'), lines=lines[-12:]))
    if not target:
        for tag, mut, want in (
                ('KB1 object rides with the camera', lambda fd, wd: pin_to_camera(wd), 'W1'),
                ('KB2 frame dump read from stored keys', lambda fd, wd: fd.__setitem__('eval_mode', 'fcurve'), 'G0'),
                ('KB3 world dump has a not-evaluated object', lambda fd, wd: wd.__setitem__('not_evaluated', ['Direction | head']), 'G0')):
            fd, wd = copy.deepcopy(fd0), copy.deepcopy(wd0)
            what = mut(fd, wd)
            rc, out, lines = run(fd, wd, tmp, tag.split()[0])
            hit = any(want in str(x) for x in (out.get('failed') or [])) or any(want in l for l in lines)
            rows.append(dict(case=tag + ' must FAIL ' + want, mutated=what, rc=rc, result=out['result'],
                             failed=out.get('failed'), ok=(out['result'] == 'FAIL' and hit), lines=lines[-6:]))
    ok = all(r['ok'] for r in rows)
    rep = dict(job='U1-GEN-EVALDUMP gate proof', mode='target' if target else 'reference', frame_dump=argv[0], world_dump=argv[1],
               result='PASS' if ok else 'FAIL', rows=rows)
    json.dump(rep, open(outp, 'w'), indent=1, default=str)
    for r in rows:
        print('OK  ' if r['ok'] else 'BAD ', r['case'], '->', r['result'], r.get('failed'))
    print('GATE PROOF', rep['mode'], rep['result'])
    return 0 if ok else (1 if target else 2)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
