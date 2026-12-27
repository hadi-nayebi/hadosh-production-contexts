"""R3 code verify (read-only): HISTORY peak on rendered1423 "history.", hidden/base
before rise, plateau-end/fall/exit keys untouched, SIZE/SPEED/lift untouched."""
import bpy

WORD = 1423  # rendered "history." (orig 1431)

def act(kind, name):
    idb = bpy.data.objects[name] if kind == 'o' else bpy.data.materials[name].node_tree
    return idb.animation_data.action

def fc(kind, name, path, idx=0):
    c = act(kind, name).fcurves.find(path, index=idx)
    assert c is not None, (name, path, idx)
    return c

fails = []
def check(label, cond, detail=''):
    print(('PASS' if cond else 'FAIL'), label, detail)
    if not cond:
        fails.append(label)

# HISTORY scale envelopes: <100% at word-1, plateau at word, hidden before rise
for name, rise in [('B045 | HISTORY', 1415), ('B045 | history', 1406)]:
    for idx in range(3):
        c = fc('o', name, 'scale', idx)
        check(f'{name} scale[{idx}] peak on word',
              abs(c.evaluate(WORD) - 1) < 1e-6 and c.evaluate(WORD - 1) < 0.999,
              f'v({WORD-1})={c.evaluate(WORD-1):.4f} v({WORD})={c.evaluate(WORD):.4f}')
    c = fc('o', name, 'scale', 0)
    check(f'{name} hidden before rise',
          c.evaluate(rise - 1) < 1e-4 and c.evaluate(1400) < 1e-4 and c.evaluate(1300) < 1e-4,
          f'v({rise-1})={c.evaluate(rise-1):.6f} v(1400)={c.evaluate(1400):.6f}')
    check(f'{name} plateau held to plateau-end',
          all(abs(c.evaluate(f) - 1) < 1e-6 for f in range(WORD, 1430)))

# HISTORY glow colour: base before rise (1407 old start included), peak at word
cs = [fc('m', 'Speed grid | history', 'nodes["Glow"].inputs[0].default_value', i)
      for i in range(3)]
c = max(cs, key=lambda c: abs(c.evaluate(WORD) - c.evaluate(1400)))
base, peak = c.evaluate(1400), c.evaluate(WORD)
check('Speed grid | history glow peak on word',
      abs(c.evaluate(WORD - 1) - peak) > 0.01 * abs(peak - base),
      f'base={base:.4f} v({WORD-1})={c.evaluate(WORD-1):.4f} peak={peak:.4f}')
check('Speed grid | history base before rise (no stale glow)',
      all(abs(c.evaluate(f) - base) < 1e-6 for f in (1300, 1400, 1407, 1411)),
      f'v(1407)={c.evaluate(1407):.4f} v(1411)={c.evaluate(1411):.4f}')

# Exact key frames after fix: rise shifted +5, plateau-end/fall/exit untouched
for kind, name, path, expect in [
        ('o', 'B045 | HISTORY', 'scale', [1415, 1423, 1435, 1442, 1737, 1751]),
        ('o', 'B045 | history', 'scale', [1406, 1423, 1429, 1442]),
        ('m', 'Speed grid | history', 'nodes["Glow"].inputs[0].default_value',
         [1412, 1423, 1431, 1442])]:
    for fcurve in act(kind, name).fcurves:
        ks = [round(k.co.x, 3) for k in fcurve.keyframe_points]
        check(f'{name} {fcurve.data_path}[{fcurve.array_index}] key frames',
              ks == [float(e) for e in expect], str(ks))

# SIZE / SPEED / lift untouched (rendered peaks 1366 / 1472, lift start 1446)
for name, word in [('B045 | SIZE', 1366), ('B045 | size', 1366),
                   ('B045 | SPEED', 1472), ('B045 | speed', 1472)]:
    c = fc('o', name, 'scale', 0)
    check(f'{name} peak unchanged F{word}',
          abs(c.evaluate(word) - 1) < 1e-6 and c.evaluate(word - 1) < 0.999,
          f'v({word-1})={c.evaluate(word-1):.4f}')
y, z = fc('o', 'B044 | Home', 'location', 1), fc('o', 'B044 | Home', 'location', 2)
check('lift untouched: history pos F1445, starts F1446, end F1470 values',
      abs(y.evaluate(1445) + 0.92886) < 1e-4 and abs(y.evaluate(1446) + 0.92886) < 1e-4
      and abs(y.evaluate(1470) + 1.65986) < 1e-4 and abs(z.evaluate(1470) - 0.84966) < 1e-4,
      f'y1446={y.evaluate(1446):.5f} y1470={y.evaluate(1470):.5f} z1470={z.evaluate(1470):.5f}')

print('FAILS', len(fails))
assert not fails, fails
