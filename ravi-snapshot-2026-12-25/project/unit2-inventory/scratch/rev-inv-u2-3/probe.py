"""REV-INV-U2-3 independent probe: exec confirm_dump.py truncated before pacing
(so nothing is written), then probe interval_rows with fakes the builder did not use."""
import os
P = os.path.expanduser('~/workspace/projects/section-zero-blender/')
src = open(P + 'unit2-inventory/confirm_dump.py').read()
cut = src.index("# ---------- pacing")
g = {'__name__': 'probe'}
exec(compile(src[:cut], 'confirm_dump_truncated', 'exec'), g)
interval_rows, inv, trace = g['interval_rows'], g['inv'], g['trace']
byid = {r['id']: r for r in inv['animation_rows']}
print('trace', trace['intervals_total'], trace['intervals_mapped'], trace['intervals_uncovered'],
      trace['mapped_by_construction'], 'clear', trace['clear_intervals'])

# 1. wrong-channel inside a row, channel the builder did not use (rotation_euler on U2-03)
r = byid['U2-03']; fr = r.get('fix1') or r['final']
owner = g['row_drivers'](r)[0]
for path in ('rotation_euler', 'hide_viewport'):
    fake = dict(owner=owner, kind='object', path=path, idx=0, a=fr[0], b=fr[1])
    print('wrong-chan', path, 'on', owner, fr, '->', interval_rows(fake))
    assert interval_rows(fake) == []

# 2. hide_render mid-row (not boundary) on a non-exit identity: pick a long row
long_rows = [x for x in inv['animation_rows'] if x['layer'] not in ('timing','exit')
             and ((x.get('fix1') or x['final'])[1] - (x.get('fix1') or x['final'])[0]) > 60]
found = None
for r in long_rows:
    fr = r.get('fix1') or r['final']; mid = (fr[0] + fr[1]) // 2
    for drv in g['row_drivers'](r):
        fake = dict(owner=drv, kind='object', path='hide_render', idx=0, a=mid, b=mid)
        if interval_rows(fake) == []:
            found = (r['id'], drv, fr, mid); break
    if found: break
print('mid-row hide_render uncovered example:', found)
assert found, 'no mid-row hide_render fake was uncovered'

# 3. U2-99 bound boundary: exit identity at row_end+25 maps, +26 and f2700 do not (via U2-99)
for rid, gi in g['EXIT_ROW'].items():
    r = byid[rid]; end = (r.get('fix1') or r['final'])[1]
    owner = g['EXIT_GROUPS'][gi]['assets'][0]
    for delta in (25, 26):
        fake = dict(owner=owner, kind='object', path='hide_render', idx=0, a=end+delta, b=end+delta)
        got = interval_rows(fake)
        print('exit', rid, 'end', end, '+', delta, owner, '->', got)
        assert ('U2-99' in got) == (delta == 25), (rid, delta, got)
    fake = dict(owner=owner, kind='object', path='hide_render', idx=0, a=2700, b=2700)
    assert 'U2-99' not in interval_rows(fake)

# 4. override rows: scale interval inside U2-42/U2-70/U2-86 maps to that row
for rid in ('U2-42', 'U2-70', 'U2-86'):
    r = byid[rid]; fr = r.get('fix1') or r['final']
    owner = g['row_drivers'](r)[0]
    fake = dict(owner=owner, kind='object', path='scale', idx=0, a=fr[0], b=fr[1])
    got = interval_rows(fake)
    print('override scale', rid, owner, fr, '->', got)
    assert rid in got
print('PROBE PASS')
