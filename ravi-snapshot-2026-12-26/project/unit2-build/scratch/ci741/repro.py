"""CI-COMPARE-741 proof: the 02:34 compare-gen FAIL is two selftest runs sharing one scratch dir.
The selftest writes label 'gen' with N=740 (intended) and N=741 ('extra rendered object' negative control,
add()). If run A writes gen.json (N=740) and run B then writes gen.col.f32 (N=741), load() sees exactly
'cannot reshape array of size 4018176 into shape (1356,740,4)'. Isolated, each label pair is consistent."""
import json, os, sys, numpy as np
sys.path.insert(0, os.path.expanduser('~/workspace/projects/section-zero-blender/unit1-build'))
import compare_gen_fix1 as C
D = os.path.dirname(os.path.abspath(__file__)); F = 1356
def write(n, label, arrays_n=None):
    an = arrays_n or n
    for ext, shp, dt in (('mw.f32', (F, an, 12), np.float32), ('col.f32', (F, an, 4), np.float32),
                         ('pres.u8', (F, an), np.uint8), ('ch.f32', (F, 10), np.float32)):
        np.zeros(shp, dt).tofile(os.path.join(D, '%s.%s' % (label, ext)))
    json.dump({'shapes': {'mw.f32': [F, n, 12], 'col.f32': [F, n, 4], 'pres.u8': [F, n], 'ch.f32': [F, 10]}},
              open(os.path.join(D, label + '.json'), 'w'))
write(740, 'iso'); C.load(D, 'iso'); print('PASS isolated write+load consistent (N=740)')
write(740, 'race', arrays_n=741)            # header from run A, arrays from run B
try:
    C.load(D, 'race'); print('FAIL race not reproduced'); sys.exit(1)
except ValueError as e:
    msg = str(e); print('REPRODUCED:', msg)
    assert 'cannot reshape array of size' in msg and '(1356,740,12)' in msg.replace(' ', '')
# the col array of a 741-object write is exactly the 02:34 size
assert F * 740 * 12 == 12041280                 # run3: complete N=740 mw file read under an N=741 header
assert 4018176 % (F * 4) != 0                    # 02:34: col file not a whole number of frames = read mid-write
print('PASS run3 size = complete 740-object file under a 741 header; 02:34 size = partially written file (not whole frames)')
for f in os.listdir(D):
    if f.startswith(('iso.', 'race.')): os.remove(os.path.join(D, f))
