"""Plain-Python proof for U1-SET-CLEAN: compare evaluated set dumps before/after set_clean.py.
PASS = exactly the 6 beat graphics gone; sign text = Unit 1 truth; lettering colour = Unit 1;
every other object (matrix, visibility, geometry fingerprint, material slots) and every other
material identical. Usage: python3 set_clean_compare.py BEFORE.json AFTER.json"""
import json, sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B, A = (json.load(open(p)) for p in sys.argv[1:3])
T = json.load(open(os.path.join(ROOT, 'unit1-build/spec/sets.json')))['mismatch_pieces']['B007 | LANGUAGE MODELS']['truth']
REMOVE = {'B006 | next step', 'Echo | fork', 'Echo | fork.001', 'Echo | junction', 'Echo | opening', 'B006 | Two possibilities'}
SIGN, MAT = 'B007 | LANGUAGE MODELS', 'Sign | brushed lettering'
fb, fa = (list(x['per_frame'])[0] for x in (B, A))
ob, oa = B['per_frame'][fb]['objects'], A['per_frame'][fa]['objects']
fails = []
if set(ob) - set(oa) != REMOVE: fails.append(('removed set', sorted(set(ob) - set(oa))))
if set(oa) - set(ob): fails.append(('added', sorted(set(oa) - set(ob))))
md = lambda m1, m2: max(abs(x - y) for r1, r2 in zip(m1, m2) for x, y in zip(r1, r2))
for n in set(ob) & set(oa):
    if n == SIGN:
        if md(oa[n]['mw'], T['text_world_matrix_at_rest']) > 2e-6: fails.append(('sign matrix', oa[n]['mw']))
        continue
    for k in ('mw', 'hide', 'geo', 'color'):
        x, y = ob[n].get(k), oa[n].get(k)
        if k == 'mw':
            if md(x, y) > 0: fails.append((n, 'mw', md(x, y)))
        elif x != y: fails.append((n, k, x, y))
    if B['objects'][n].get('mats') != A['objects'][n].get('mats'): fails.append((n, 'mats'))
mb, ma = B['per_frame'][fb]['materials'], A['per_frame'][fa]['materials']
used_kept = {m[0] for n in set(oa) for m in (B['objects'][n].get('mats') or [])}
only_removed = {m[0] for n in REMOVE for m in (B['objects'][n].get('mats') or [])} - used_kept
# Zero-user orphans: Blender purges datablocks with 0 users on save (manual: Blender File > Orphan Data);
# set_clean.py saving the set therefore drops them. Accept only if the BEFORE dump says users == 0
# and no kept object references the material.
orphans = {m for m, v in B['materials'].items() if v.get('users') == 0} - used_kept
purged = sorted(m for m in mb if m in orphans and m not in ma)
for m in mb:
    if m in only_removed and m not in ma: continue
    if m in orphans and m not in ma: continue
    if m == MAT:
        if ma[m]['nodes']['Body']['inputs']['0:Color'] != T['lettering_body_and_bounce_colour']: fails.append(('lettering colour',))
    elif m in ma and mb[m] != ma[m]: fails.append(('material', m))
    elif m not in ma: fails.append(('material gone', m))
print(json.dumps(dict(objects_before=len(ob), objects_after=len(oa), materials_before=len(mb), materials_after=len(ma), purged_zero_user=len(purged), removed_with_objects=sorted(only_removed - set(ma)), fails=fails[:20], n_fails=len(fails)), indent=1))
print('SET CLEAN COMPARE', 'PASS' if not fails else 'FAIL')
sys.exit(0 if not fails else 1)
