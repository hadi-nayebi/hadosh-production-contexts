"""Before/after fcurve diff for R3: python3 diff.py (reads dump-before/after.json)."""
import json, os
here = os.path.dirname(os.path.abspath(__file__))
b = json.load(open(os.path.join(here, 'dump-before.json')))
a = json.load(open(os.path.join(here, 'dump-after.json')))
assert set(b) == set(a), (set(a) - set(b), set(b) - set(a))
changed = sorted(k for k in b if b[k] != a[k])
print(f'curves {len(b)} -> {len(a)}, changed {len(changed)}')
for k in changed:
    bk, ak = b[k], a[k]
    assert len(bk) == len(ak), k
    assert all(x[1] == y[1] and x[3] == y[3] and x[5] == y[5]
               for x, y in zip(bk, ak)), ('value changed', k)
    assert [round(y[0] - x[0], 3) for x, y in zip(bk, ak)][:2] == [5, 5], k
    assert all(y[0] == x[0] for x, y in zip(bk[2:], ak[2:])), k
    print(k, 'rise keys', [x[0] for x in bk[:2]], '->', [y[0] for y in ak[:2]],
          'rest frames', [x[0] for x in bk[2:]])
print('OK: only intended curves; first two key frames +5, all other key frames '
      'and every key/handle value unchanged (plateau auto-handles recomputed, '
      'plateau stays constant)')
