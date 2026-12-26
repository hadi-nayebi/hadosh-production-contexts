"""REV-U2-COMPARE-CAMERA-FILTER-3 own probes: duplicate channels + res shapes."""
import importlib.util, os, shutil, sys
import numpy as np

ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
spec = importlib.util.spec_from_file_location(
    'cgf', os.path.join(ROOT, 'unit2-build/compare_gen_fix1.py'))
cgf = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cgf)

dd = os.path.join(ROOT, 'unit2-build/scratch/rev-u2-compare-camera-filter-3/dumps')
shutil.rmtree(dd, ignore_errors=True); os.makedirs(dd)
sets = cgf.intended_sets()
F = 2748
kept_cands = sorted(n for n, o in sets['layout'].items()
                    if o['group'].startswith('u2_props')
                    and n not in sets['labels'] and n not in sets['flights']
                    and n not in sets['flight_subtree']
                    and n not in sets['p1_subtree'])
keys = ['Camera | Wide \u2192 Tray', kept_cands[0], kept_cands[1]]
types = {keys[0]: 'CAMERA', keys[1]: 'MESH', keys[2]: 'MESH'}
CHANS = list(cgf.CAMERA_INTRINSICS)
GOOD = [35.0, 36.0, 0.0, 0.0, 0.1, 1000.0]
BAD = {'camera|lens': 99.0, 'camera|sensor_width': 18.0,
       'camera|shift_x': 0.1, 'camera|shift_y': -0.1,
       'camera|clip_start': 0.5, 'camera|clip_end': 500.0}

def case(chans_g=None, chans_r=None, vals_g=None, vals_r=None,
         res_g=(1280.0, 720.0), res_r=(1280.0, 720.0)):
    for label, chans, vals, res in (
            ('fix1', chans_r, vals_r, res_r), ('gen', chans_g, vals_g, res_g)):
        mw = np.tile(np.eye(3, 4), (F, len(keys), 1, 1)).astype(np.float64)
        mw[:, 1, :, 3] = (0, 0, -5); mw[:, 2, :, 3] = (1, 0, -5)
        ch = np.tile(GOOD if vals is None else vals, (F, 1)).astype(np.float64)
        cgf._write_dump(dd, label, keys, types,
                        CHANS if chans is None else chans,
                        mw.reshape(F, len(keys), 12),
                        np.ones((F, len(keys), 4)),
                        np.ones((F, len(keys)), np.uint8), ch, res=res)
    return cgf.compare(dd, sets=sets, require_fixes=False)

results = []
def check(name, rep, want_verdict, *needles, forbid_map=False):
    whys = [f.get('why', '') for f in rep['fails']]
    ok = rep['verdict'] == want_verdict and all(
        any(n in w for w in whys) for n in needles)
    if forbid_map:
        ok = ok and 'U2-CAM-RIG' not in rep['mapped']
    results.append((name, ok, rep['verdict'], whys[:3], sorted(rep['mapped'])))

# positive control
check('control identical passes + maps', case(), 'PASS')
rep = case(); results[-1] = (results[-1][0],
    results[-1][1] and 'U2-CAM-RIG' in rep['mapped'], rep['verdict'],
    [], sorted(rep['mapped']))

# round-2 hole: duplicate intrinsic wrong-first, each side
for side in ('GEN', 'FIX1'):
    kw = dict(chans_g=['camera|lens'] + CHANS, vals_g=[99.0] + GOOD) \
        if side == 'GEN' else \
        dict(chans_r=['camera|lens'] + CHANS, vals_r=[99.0] + GOOD)
    check('dup lens wrong-first %s' % side, case(**kw), 'FAIL',
          side, 'duplicate', 'camera|lens', forbid_map=True)
# duplicate identical both sides at once: both named
check('dup shift_x identical both sides',
      case(chans_g=CHANS + ['camera|shift_x'], vals_g=GOOD + [0.0],
           chans_r=CHANS + ['camera|shift_x'], vals_r=GOOD + [0.0]),
      'FAIL', 'GEN duplicate', 'FIX1 duplicate', forbid_map=True)
# triplicate non-camera GEN, single FIX1
check('triplicate probe|dup GEN',
      case(chans_g=CHANS + ['probe|dup'] * 3, vals_g=GOOD + [1.0] * 3,
           chans_r=CHANS + ['probe|dup'], vals_r=GOOD + [1.0]),
      'FAIL', 'GEN duplicate', 'x3')
# duplicate empty-string channel
check('dup empty-string channel GEN',
      case(chans_g=CHANS + ['', ''], vals_g=GOOD + [1.0, 1.0],
           chans_r=CHANS + [''], vals_r=GOOD + [1.0]),
      'FAIL', 'GEN duplicate')
# case-variant extra channel one side (not a duplicate, must not pass)
check('extra Camera|lens GEN only',
      case(chans_g=CHANS + ['Camera|lens'], vals_g=GOOD + [35.0]),
      'FAIL')
# non-string channel names per side / shape
for side, badname in (('GEN', 42), ('FIX1', None), ('GEN', ['x'])):
    kw = dict(chans_g=CHANS + [badname], vals_g=GOOD + [1.0]) \
        if side == 'GEN' else dict(chans_r=CHANS + [badname], vals_r=GOOD + [1.0])
    check('non-string channel %r %s' % (badname, side), case(**kw), 'FAIL',
          side, 'not a string')
# duplicate copy carrying NaN
check('dup lens NaN copy GEN',
      case(chans_g=CHANS + ['camera|lens'], vals_g=GOOD + [float('nan')]),
      'FAIL', 'GEN duplicate', forbid_map=True)

# res shapes
check('res fractional both', case(res_g=[1280.5, 720.5], res_r=[1280.5, 720.5]),
      'FAIL', 'GEN res', 'FIX1 res')
check('res tiny fraction GEN', case(res_g=[1280.0000001, 720.0]),
      'FAIL', 'GEN res')
check('res 0.5 width GEN', case(res_g=[0.5, 720.0]), 'FAIL', 'GEN res')
check('res negative GEN', case(res_g=[-1280.0, 720.0]), 'FAIL', 'GEN res')
check('res ints vs floats pass', case(res_g=[1280, 720]), 'PASS')
check('res len3 GEN', case(res_g=[1280.0, 720.0, 3.0]), 'FAIL', 'GEN res')
check('res string GEN', case(res_g='1280'), 'FAIL', 'GEN res')
check('res None entry GEN', case(res_g=[None, 720.0]), 'FAIL', 'GEN res')
check('res nested list GEN', case(res_g=[[1280], 720.0]), 'FAIL', 'GEN res')
check('res dict entry GEN', case(res_g=[{'w': 1280}, 720.0]), 'FAIL', 'GEN res')
check('res 10**400 GEN', case(res_g=[10 ** 400, 720.0]), 'FAIL', 'GEN res')
check('res inf GEN', case(res_g=[float('inf'), 720.0]), 'FAIL', 'GEN res')
check('res fractional FIX1 only named',
      case(res_r=[1280.5, 720.0]), 'FAIL', 'FIX1 res')
check('res huge integral both (absolute res out of scope)',
      case(res_g=[1e20, 720.0], res_r=[1e20, 720.0]), 'PASS')
check('res 1e308 both fails named, no crash',
      case(res_g=[1e308, 720.0], res_r=[1e308, 720.0]), 'FAIL')

bad = 0
for name, ok, verdict, whys, mapped in results:
    print(('OK  ' if ok else 'MISS'), name, '->', verdict,
          '' if ok else (whys, mapped))
    bad += 0 if ok else 1
print('%d/%d as expected' % (len(results) - bad, len(results)))
# exit removed for follow-up probes

# --- follow-up: one-sided unknown channels generally ---
results.clear()
check('extra probe|extra GEN only',
      case(chans_g=CHANS + ['probe|extra'], vals_g=GOOD + [1.0]), 'FAIL')
check('extra probe|extra FIX1 only',
      case(chans_r=CHANS + ['probe|extra'], vals_r=GOOD + [1.0]), 'FAIL')
check('extra probe|extra NaN GEN only',
      case(chans_g=CHANS + ['probe|extra'], vals_g=GOOD + [float('nan')]),
      'FAIL')
check('extra camera|extra GEN only (known round-2 behaviour)',
      case(chans_g=CHANS + ['camera|extra'], vals_g=GOOD + [1.0]),
      'FAIL', 'camera|extra')
for name, ok, verdict, whys, mapped in results:
    print(('OK  ' if ok else 'MISS'), name, '->', verdict,
          '' if ok else (whys, mapped))

results.clear()
check('probe|extra both sides differing values',
      case(chans_g=CHANS + ['probe|extra'], vals_g=GOOD + [1.0],
           chans_r=CHANS + ['probe|extra'], vals_r=GOOD + [2.0]), 'FAIL')
check('probe|extra both sides identical',
      case(chans_g=CHANS + ['probe|extra'], vals_g=GOOD + [1.0],
           chans_r=CHANS + ['probe|extra'], vals_r=GOOD + [1.0]), 'PASS')
for name, ok, verdict, whys, mapped in results:
    print(('OK  ' if ok else 'MISS'), name, '->', verdict,
          '' if ok else (whys, mapped))
