"""U4-SPEC-FILL reconcile: filled unit4-build/spec vs accepted v3 dump. Read-only; prints every count once."""
import json, os
R = os.path.expanduser('~/workspace/projects/section-zero-blender')
S = os.path.join(R, 'unit4-build', 'spec')
L = lambda f: json.load(open(os.path.join(S, f)))
dump = json.load(open(os.path.join(R, 'unit4-build', 'dump', 'dump-v3.json')))
objs = dump['objects']; names = [o['name'] if isinstance(o, dict) else o for o in objs] if isinstance(objs, list) else list(objs)
idx = L('INDEX.json'); c = idx['counts']; g = c['groups']
lay = L('layout.json')['objects']
dec = L('DECISIONS-APPLIED.json')
deleted = sum(v for k, v in g.items() if k.startswith('deleted'))
excluded = sum(v for k, v in g.items() if k.startswith('excluded'))
kept = sum(v for k, v in g.items() if not k.startswith(('deleted', 'excluded')))
props = sum(v for k, v in g.items() if k.startswith('u4_props'))
assets = json.load(open(os.path.join(R, 'unit4-build', 'assets', 'groups.json')))
amem = set()
for grp in (assets['groups'].values() if isinstance(assets['groups'], dict) else assets['groups']):
    m = grp.get('members') if isinstance(grp, dict) else None
    amem.update(m or [])
print('dump objects', len(names))
print('groups total', sum(g.values()), 'deleted', deleted, 'excluded', excluded, 'kept', kept, 'INDEX kept', c['kept'])
print('kept split static_set', g.get('static_set'), 'dictionary', g.get('rigged_assets:dictionary'), 'u4_props', props, 'camera', g.get('unit_camera'))
print('U4-ASSETS groups.json members', len(amem))
dropped = c.get('dropped_by_decision')
print('layout objects', len(lay), '= kept', kept, '- dropped', dropped, '->', kept - dropped == len(lay))
missing = sorted(set(lay) - set(names)); print('layout names not in dump', len(missing), missing[:5])
print('anim channels', c['anim_channels'], 'static', c['static'], 'look', c['look'], 'decimated', c['decimated_channels'],
      'hide objects', c['hide_objects'], 'always_visible', c['always_visible'], 'always_hidden', c['always_hidden'])
from collections import Counter
disp = Counter(v[0] if isinstance(v, (list, tuple)) else v.get('disposition', '?') for v in dec['rows'].values()) if 'rows' in dec else None
print('decisions dispositions', dict(disp) if disp else {k: dec[k] for k in dec if k != '_status'} and 'see file')
print('intended differences', len(L('intended-differences.json')['differences']))
bm = L('boats_map.json')['boats']; print('boats_map rows', len(bm), 'cutter rows', sum(b['boat'] == 'cutter' for b in bm))
todo = [l.split('\t') for l in open(os.path.join(S, 'TODO-FILL.tsv')) if l.strip()]
print('owned TODO rows', len(todo), dict(Counter(t[2].strip() for t in todo)))
print('census source', len(names), 'judged', sum(g.values()), 'named_unjudged', len(names) - sum(g.values()))
