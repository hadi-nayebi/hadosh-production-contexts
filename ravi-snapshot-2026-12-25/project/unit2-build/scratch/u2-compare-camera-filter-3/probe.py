"""Extra self-probes for U2-COMPARE-CAMERA-FILTER-3 beyond the selftest
enumeration: triplicate, duplicate on both sides, duplicate extra
camera channel, non-string channel name, res shape edges."""
import importlib.util, os, sys, tempfile
import numpy as np

ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
s = importlib.util.spec_from_file_location(
    'c', os.path.join(ROOT, 'unit2-build/compare_gen_fix1.py'))
c = importlib.util.module_from_spec(s); s.loader.exec_module(c)

sets = c.intended_sets()
F = 2748
chans = list(c.CAMERA_INTRINSICS)
good = [35.0, 36.0, 0.0, 0.0, 0.1, 1000.0]
keys = ['Camera | Wide → Tray', 'Ink | probe a', 'Ink | probe b']
types = {keys[0]: 'CAMERA', keys[1]: 'MESH', keys[2]: 'MESH'}
dd = tempfile.mkdtemp(dir=os.path.join(
    ROOT, 'unit2-build/scratch/u2-compare-camera-filter-3'))

def case(chans_g=None, vals_g=None, chans_r=None, vals_r=None,
         res_g=(1280.0, 720.0), res_r=(1280.0, 720.0)):
    for label, cs, vs, res in (
            ('fix1', chans_r or chans, vals_r or good, res_r),
            ('gen', chans_g or chans, vals_g or good, res_g)):
        mw = np.tile(np.eye(3, 4), (F, len(keys), 1, 1)).astype(float)
        mw[:, 1, :, 3] = (0, 0, -5); mw[:, 2, :, 3] = (1, 0, -5)
        c._write_dump(dd, label, keys, types, cs,
                      mw.reshape(F, len(keys), 12),
                      np.ones((F, len(keys), 4)),
                      np.ones((F, len(keys)), np.uint8),
                      np.tile(vs, (F, 1)), res=res)
    return c.compare(dd, sets=sets, require_fixes=False)

def named(rep, *subs):
    return any(all(x in f.get('why', '') for x in subs)
               for f in rep['fails'])

ok = []
# triplicate lens, wrong copy in the middle
rep = case(chans_g=chans + ['camera|lens', 'camera|lens'],
           vals_g=good + [99.0, 35.0])
ok.append(('triplicate GEN lens fails x3 by name, no CAM-RIG map',
           rep['verdict'] == 'FAIL'
           and named(rep, 'GEN', 'duplicate', 'camera|lens', 'x3')
           and 'U2-CAM-RIG' not in rep['mapped']))
# duplicate on both sides, identical correct copies
rep = case(chans_g=['camera|lens'] + chans, vals_g=[35.0] + good,
           chans_r=['camera|lens'] + chans, vals_r=[35.0] + good)
ok.append(('duplicate lens both sides fails both by name',
           rep['verdict'] == 'FAIL'
           and named(rep, 'GEN', 'duplicate', 'camera|lens')
           and named(rep, 'FIX1', 'duplicate', 'camera|lens')))
# duplicate extra (unjudged) camera channel
rep = case(chans_g=chans + ['camera|sensor_height'] * 2,
           vals_g=good + [24.0, 24.0])
ok.append(('duplicate extra camera channel fails by name',
           rep['verdict'] == 'FAIL'
           and named(rep, 'GEN', 'duplicate', 'camera|sensor_height')))
# non-string channel name: named fail, no crash
rep = case(chans_g=chans + [42], vals_g=good + [1.0])
ok.append(('non-string GEN channel name fails by name, no crash',
           rep['verdict'] == 'FAIL'
           and named(rep, 'GEN', 'channel name not a string', '42')))
# res edges through compare
for label, rg, rr, want_fail in (
        ('res negative fractional GEN', [-1280.5, 720.0],
         (1280.0, 720.0), True),
        ('res 1e2 integral but differs', [100.0, 720.0],
         (1280.0, 720.0), True),
        ('res integral floats both', [1280.0, 720.0],
         [1280.0, 720.0], False)):
    rep = case(res_g=rg, res_r=rr)
    ok.append((label, (rep['verdict'] == 'FAIL') == want_fail))
# _valid_res unit edges
for res, want in (([1280.0, 720.0], True), ([1280, 720], True),
                  ([1280.5, 720.5], False), ([True, 720], False),
                  ([float('nan'), 720], False),
                  ([float('inf'), 720], False),
                  ([10 ** 400, 720], False), ([0, 720], False),
                  (['1280', 720], False), (None, False),
                  ([1280.0], False), ([1280.0, 720.0, 3], False)):
    ok.append(('_valid_res(%r) == %r' % (res, want),
               c._valid_res(res) == want))

for name, passed in ok:
    print(('PASS ' if passed else 'FAIL ') + name)
bad = [n for n, p in ok if not p]
print('PROBE %s %d/%d' % ('PASS' if not bad else 'FAIL',
                          len(ok) - len(bad), len(ok)))
sys.exit(1 if bad else 0)
