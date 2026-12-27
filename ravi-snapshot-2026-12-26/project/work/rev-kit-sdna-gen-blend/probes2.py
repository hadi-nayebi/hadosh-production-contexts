"""REV-KIT-SDNA-GEN-BLEND targeted card plants on a copy of u3_props (Rim | galleon).
Each plant must end in a named refusal (GateError cannot-judge from Gate.run) or a judged
G11 row with correct geometry; never PASS on empty/wrong geometry. Run under cpulock."""
import os, sys, struct, tempfile, shutil, subprocess, math
sys.path.insert(0, 'unit3-build'); sys.path.insert(0, 'unit2-build')
import sdna_u3 as S, gate_u3_gen as Gate
tmp = tempfile.mkdtemp(prefix='rev-sdna2-')
B = S.open_blend('unit3-build/assets/u3_props.blend', tmp); R = S.Reader(B); pb = bytearray(B.b)
NAME = 'Rim | galleon'
ob = [b for b in B.blocks if b['code'] == b'OB\0\0' and R.name(b['data']) == NAME][0]
me = S._mesh_at(R, NAME)
n = R.scalar(me, 'Mesh', 'totvert', 'i')
t, d = R.layers(me, 'vdata')[S.POSITION]
tv_off = me + R.f('Mesh', 'totvert')['off']
dat_off = ob['data'] + R.f('Object', 'data')['off']
name_off = ob['data'] + R.ID['off'] + 2
print('galleon card totvert', n)

def plant(fn):
    b = bytearray(pb); fn(b); return bytes(b)
plants = {
    'positions NaN': plant(lambda b: b.__setitem__(slice(d, d + 12 * n), struct.pack('<%df' % (3 * n), *([math.nan] * 3 * n)))),
    'one vertex inf': plant(lambda b: b.__setitem__(slice(d, d + 4), struct.pack('<f', math.inf))),
    'totvert 0': plant(lambda b: b.__setitem__(slice(tv_off, tv_off + 4), struct.pack('<i', 0))),
    'totvert huge': plant(lambda b: b.__setitem__(slice(tv_off, tv_off + 4), struct.pack('<i', 10**8))),
    'totvert negative': plant(lambda b: b.__setitem__(slice(tv_off, tv_off + 4), struct.pack('<i', -3))),
    'data ptr dangling': plant(lambda b: b.__setitem__(slice(dat_off, dat_off + 8), struct.pack('<Q', 0xdeadbeef0))),
    'object renamed': plant(lambda b: b.__setitem__(slice(name_off, name_off + 3), b'Rix')),
}
bad = 0
for lab, data in plants.items():
    p = os.path.join(tmp, 'p.blend'); open(p, 'wb').write(data)
    try:
        rows, flags = Gate.run('unit3-build/dump', 'v6', (2189, 2948), [p])
        g11 = [r for r in rows if r[0] == 'G11'][0]
        # judged: the G11 row must still be FAIL on v6 (overlaps) -- a PASS would mean geometry lost
        print(('ok   ' if not g11[1] else 'BAD  ') + lab + ' -- judged, G11 ' + ('PASS' if g11[1] else 'FAIL') + ': ' + g11[2][:160])
        if g11[1]: bad += 1
        # also: was the galleon bbox the real one?
        try:
            bb = Gate.bboxes_from_blends([p], [NAME]); print('       bbox', bb[NAME])
        except Exception as e:
            print('       bbox refused', type(e).__name__, str(e)[:120])
    except Gate.GateError as e:
        print('ok   %s -- GateError: %s' % (lab, str(e)[:220]))
    except Exception as e:
        bad += 1; print('BAD  %s -- UNCAUGHT %s: %s' % (lab, type(e).__name__, str(e)[:200]))
    r = subprocess.run([sys.executable, 'unit3-build/gate_u3_gen.py', '--range', '2189-2948', '--dump-dir', 'unit3-build/dump',
                        '--label', 'v6', '--blend', p], capture_output=True, text=True)
    tail = (r.stdout + r.stderr).strip().splitlines()
    print('       CLI rc %d: %s' % (r.returncode, (tail[-1] if tail else '')[:160]))
    if r.returncode == 0: bad += 1
shutil.rmtree(tmp, ignore_errors=True)
print('SUMMARY bad', bad)
