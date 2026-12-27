"""KIT-SDNA-GEN-BLEND-2 in-process probe: the scratch dir is really used during the call
(decompressed .raw present) and gone after it, on success and on every error path."""
import os, sys, tempfile, subprocess
HERE = os.path.expanduser('~/workspace/projects/section-zero-blender/unit3-build')
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'kit'))
import gate_u3_gen as Gate, sdna_u3 as S, screen_floors_geom as G
PROPS = os.path.join(HERE, 'assets', 'u3_props.blend'); GEN = os.path.join(HERE, 'Picture-03-GEN-c01.blend')
seen, fails = [], []
orig = S.open_blend
def spy(path, scratch):
    # record in finally: an error path (truncated zstd) must also show the scratch was written
    try:
        return orig(path, scratch)
    finally:
        seen.append((scratch, sorted(os.listdir(scratch)) if os.path.isdir(scratch) else []))
S.open_blend = spy
def case(label, fn, expect_err):
    seen.clear()
    try:
        fn(); err = None
    except Exception as e:
        err = e
    used = bool(seen) and any(f for _, f in seen)
    gone = all(not os.path.exists(d) for d, _ in seen)
    ok = used and gone and ((err is not None) == expect_err)
    print('%s %s: scratch used=%s (%s) removed=%s err=%s' % ('PASS' if ok else 'FAIL', label, used,
          seen[0][1] if seen else '-', gone, type(err).__name__ if err else None))
    if not ok: fails.append(label)
RIMS = ['Rim | galleon', 'Rim | canoe']
case('success: GEN+props bboxes', lambda: Gate.bboxes_from_blends([GEN, PROPS], RIMS), False)
case('error: missing object (GateError after decompress)', lambda: Gate.bboxes_from_blends([PROPS], ['Rim | no-such-boat']), True)
z = open(PROPS, 'rb').read()
with tempfile.TemporaryDirectory(prefix='sdna2-probe-') as t:
    p = os.path.join(t, 'u3_props_half.blend'); open(p, 'wb').write(z[:len(z) // 2])
    case('error: truncated zstd (ExtractError)', lambda: Gate.bboxes_from_blends([p], RIMS), True)
    # gate run() path: truncated library -> GateError cannot-judge, scratch removed
    S.open_blend = spy
    seen.clear()
    try:
        Gate.run(os.path.join(HERE, 'dump'), 'v6', (2189, 2948), [p]); err = None
    except Exception as e:
        err = e
    gone = all(not os.path.exists(d) for d, _ in seen)
    ok = isinstance(err, Gate.GateError) and 'cannot be judged' in str(err) and gone and seen
    print('%s gate run(): truncated library refused cannot-judge, scratch removed=%s: %s' % ('PASS' if ok else 'FAIL', gone, str(err)[:160]))
    if not ok: fails.append('run refusal')
print('PROBE %s (%d failures)' % ('FAIL' if fails else 'PASS', len(fails)))
sys.exit(1 if fails else 0)
