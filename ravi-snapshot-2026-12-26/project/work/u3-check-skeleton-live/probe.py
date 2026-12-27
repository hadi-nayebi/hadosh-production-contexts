"""U3-CHECK-SKELETON-LIVE probe: live problems after fix + every mutant attributed."""
import copy, glob, os, sys
sys.path.insert(0, 'unit3-build/spec')
import check_skeleton as C
spec = C.load(); u2 = sorted(os.path.basename(p) for p in glob.glob(os.path.join(C.U2, '*.json')))
man = C.manifest_paths()
live = C.check(spec, u2, man)
print('LIVE problems (%d):' % len(live))
for p in live: print(' ', p)
assert not any('photo' in p or 'INDEX order' in p or 'counts.' in p or 'TODO_DUMP markers' in p
               or 'intended ids' in p for p in live), 'named-scope problem remains'
# remaining live failures: intended-difference field gaps (pinned file, owner
# U3-INTENDED-DIFF-FIELDS) plus any sibling in-flight consumer-scan drift,
# printed above and partitioned here, never silently absorbed
owned = [p for p in live if 'known_bad missing' in p or 'pattern missing' in p]
other = [p for p in live if p not in owned]
print('owned field gaps', len(owned), 'other live (sibling drift)', len(other), other[:2])
n = 0; unattributed = []
for name, s in C.mutants(spec):          # enumeration itself must not crash (more_items)
    n += 1
    r = C.check(s, u2, man)
    new = [x for x in r if x not in live]
    print(('CAUGHT' if new else 'SURVIVED'), name, new[:1])
    if not new: unattributed.append(name)
print('mutants', n, 'unattributed', unattributed)
assert not unattributed
# hostile shapes on the touched paths
def variant(fn):
    s = copy.deepcopy(spec); fn(s); return [x for x in C.check(s, u2, man) if x not in live]
cases = {
 'photo removed from INDEX order': lambda s: s['INDEX.json']['order'].remove('photo'),
 'photo file deleted, order kept': lambda s: s.pop('photo.json'),
 'photo _note deleted': lambda s: s['photo.json'].pop('_note'),
 'photo _note non-text': lambda s: s['photo.json'].__setitem__('_note', ['x']),
 'INDEX _status emptied, no _note': lambda s: s['INDEX.json'].__setitem__('_status', ''),
 'counts.anim_channels stale 610': lambda s: s['INDEX.json']['counts'].__setitem__('anim_channels', 610),
 'more_items not a list': lambda s: s['leaders.json'].__setitem__('more_items', {}),
 'items not a list': lambda s: s['leaders.json'].__setitem__('items', 'x'),
 'leader row not an object': lambda s: s['leaders.json'].__setitem__('more_items', [42]),
 'intended id invented': lambda s: s['intended-differences.json']['differences'].append(
     dict(s['intended-differences.json']['differences'][0], id='bonus-diff-2')),
}
for name, fn in cases.items():
    r = variant(fn); print(('CAUGHT' if r else 'SURVIVED'), 'hostile:', name, r[:1]); assert r, name
# honest empty more_items: no leader problem (live already proves; assert by name)
assert not any('leader row' in p or 'material not a name' in p or 'dead-era' in p for p in live)
print('PROBE ALL PASS')
