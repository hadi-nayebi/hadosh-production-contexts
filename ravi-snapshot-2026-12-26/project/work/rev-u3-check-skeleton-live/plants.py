"""REV-U3-CHECK-SKELETON-LIVE own plants: shapes the builder probe did not try.
Each: new problems beyond live set (CAUGHT) or none (SURVIVED), crashes named."""
import copy, glob, math, os, sys
sys.path.insert(0, 'unit3-build/spec')
import check_skeleton as C
spec = C.load()
u2 = sorted(os.path.basename(p) for p in glob.glob(os.path.join(C.U2, '*.json')))
man = C.manifest_paths()
live = C.check(spec, u2, man)
print('live total', len(live))
owned = [p for p in live if 'known_bad missing' in p or 'pattern missing' in p]
print('owned field gaps', len(owned), sorted(set(owned)))
print('other live', len(live) - len(owned))

def variant(name, fn):
    s = copy.deepcopy(spec)
    try:
        fn(s)
        r = [x for x in C.check(s, u2, man) if x not in live]
        print(('CAUGHT' if r else 'SURVIVED'), name, r[:2])
        return bool(r)
    except Exception as e:
        print('CRASH', name, type(e).__name__, e)
        return False

# declaration-note weakening shapes
variant('_status emptied + _note added (render.json)',
        lambda s: s['render.json'].update(_status='', _note='a long enough note text'))
variant('_status deleted + _note added (render.json)',
        lambda s: (s['render.json'].pop('_status'), s['render.json'].update(_note='a long enough note text')))
variant('_status emptied, no _note (render.json)',
        lambda s: s['render.json'].update(_status=''))
variant('photo _note short', lambda s: s['photo.json'].update(_note='short'))
variant('photo _note NaN-ish non-text', lambda s: s['photo.json'].update(_note=float('nan')))
# leader row shapes
variant('leader row {} appended', lambda s: s['leaders.json']['more_items'].append({}))
variant('leader row material only, no from',
        lambda s: s['leaders.json']['more_items'].append({'id': 'X', 'material': 'Ink'}))
variant('leader from not a dict',
        lambda s: s['leaders.json']['more_items'].append({'id': 'X', 'material': 'Ink', 'from': 'hub'}))
variant('leader from.local text',
        lambda s: s['leaders.json']['more_items'].append(
            {'id': 'X', 'material': 'Ink', 'from': {'local': 'far'}}))
variant('leader from.local NaN',
        lambda s: s['leaders.json']['more_items'].append(
            {'id': 'X', 'material': 'Ink', 'from': {'local': [float('nan')] * 3}}))
variant('leader from.local short [1,2]',
        lambda s: s['leaders.json']['more_items'].append(
            {'id': 'X', 'material': 'Ink', 'from': {'local': [1, 2]}}))
variant('more_items absent entirely', lambda s: s['leaders.json'].pop('more_items'))
variant('items absent', lambda s: s['leaders.json'].pop('items'))
variant('leaders.json not a dict', lambda s: s.update({'leaders.json': []}))
# intended ids both ways
variant('intended entry bead-on-arrow deleted',
        lambda s: s['intended-differences.json'].update(differences=[
            d for d in s['intended-differences.json']['differences'] if d['id'] != 'bead-on-arrow']))
variant('intended entry duplicated',
        lambda s: s['intended-differences.json']['differences'].append(
            dict(s['intended-differences.json']['differences'][0])))
variant('intended differences not a list',
        lambda s: s['intended-differences.json'].update(differences={}))
# INDEX shapes
variant('photo duplicated in INDEX order',
        lambda s: s['INDEX.json']['order'].append('photo'))
variant('counts.static stale 411',
        lambda s: s['INDEX.json']['counts'].update(static=411))
variant('counts.anim_channels text',
        lambda s: s['INDEX.json']['counts'].update(anim_channels='594'))
# honest controls: no new problem expected
variant('CONTROL photo _note reworded long',
        lambda s: s['photo.json'].update(_note='reworded declaration note, still long enough'))
print('PLANTS DONE')
