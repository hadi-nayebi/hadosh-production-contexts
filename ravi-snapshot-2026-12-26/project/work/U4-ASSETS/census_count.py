"""U4-ASSETS census + facts printer (plain Python). Every v3 dump object exactly once in
u4-props-census.json; prints the counts and the facts groups.json notes quote, so each
number is reproducible from this log.
Run: python3 work/U4-ASSETS/census_count.py > work/U4-ASSETS/census.log"""
import collections
import json
import os

P = os.path.expanduser('~/workspace/projects/section-zero-blender')
dump = json.load(open(os.path.join(P, 'unit4-build/dump/dump-v3.json')))
C = json.load(open(os.path.join(P, 'unit4-build/assets/u4-props-census.json')))
G = json.load(open(os.path.join(P, 'unit4-build/assets/groups.json')))
proof = json.load(open(os.path.join(P, 'unit4-build/proof/u4-assets-extract.json')))
keys = json.load(open(os.path.join(P, 'unit4-build/dump/keys-v3.json')))['actions']
names = [o['name'] for o in dump['objects']]
rows = C['rows']
assert len(names) == len(set(names))
assert set(names) == set(rows), sorted(set(names) ^ set(rows))[:5]
cnt = collections.Counter(r['group'].split(':')[0] for r in rows.values())
print('dump objects', len(names))
print('census rows', len(rows))
print('classified', sum(cnt.values()), 'unjudged', len(rows) - sum(cnt.values()))
for k, v in sorted(cnt.items()):
    print('bucket', k, v)
kept = cnt['u4_props']
print('in u4_props', kept, 'excluded kit_built', cnt['excluded'], 'linked set', cnt['static_set'],
      'dictionary rigged_assets', cnt['rigged_assets'], 'camera', cnt['unit_camera'],
      'deleted leftover', cnt['deleted'])
print('sum check', kept + cnt['excluded'] + cnt['static_set'] + cnt['rigged_assets']
      + cnt['unit_camera'] + cnt['deleted'])
cp = [n for n, r in rows.items() if r['group'] == 'deleted:leftover' and n.startswith('Clear plate | ')]
print('clear plate copies not carried', len(cp))
fl = sorted({n for n, r in rows.items() if r['group'] == 'excluded:kit_built' and n.startswith('B039 | Fine leader ')})
print('fine leader roots excluded', len(fl))
ar = sorted({n for n in rows if n.startswith('Vector | ')})
print('boat arrow rigs excluded', len(ar), ' '.join(ar))
print('library kept (extract proof)', proof['kept'], 'fade materials', len(proof['fade_materials']),
      'fade properties', proof['fade_properties'], 'look inputs', proof['look_inputs'],
      'look params', len(G['look_prep']['params']), 'look materials', G['look_prep']['materials'],
      'arrow leader materials', len(proof['arrow_leader_materials']),
      'arrow only fake user', len(proof['arrow_only_fake_user']))
print('camera parent cleared', ' | '.join(proof['camera_parent_cleared']))
print('set reparented', len(proof['reparented_to_linked_set']))
sa = {o['name']: o for o in dump['objects']}['B036 | Speed axis']
print('speed axis world_loc', [round(x, 4) for x in sa['world_loc']])
for fc in keys['B036 | Speed axisAction']:
    if fc['path'] == 'scale' and fc['index'] == 0:
        print('speed axis scale x keys', [(int(k['co'][0]), round(k['co'][1], 3)) for k in fc['keys']])
for fc in keys['Grid \u2022 size and historyAction']:
    if fc['path'] == 'scale' and fc['index'] == 0:
        print('v3 grid root scale x keys', [(int(k['co'][0]), round(k['co'][1], 3)) for k in fc['keys']])
sign = rows['B007 | LANGUAGE MODELS']
print('v3 sign copy visible frames', sign['visible_frames'], 'group', sign['group'])
print('source sha256', C['source_sha256'])
print('U4-ASSETS CENSUS PASS', len(rows), '=', sum(cnt.values()))
