"""REV-U4-REF-V5-DIFF: re-run write_ref.py's completeness logic (no writes) on real diff-raw.json; plant hidden families; key-level census."""
import json, copy
P='/home/hatch/workspace/projects/section-zero-blender/'
src=open(P+'work/u4-ref-v5-diff/write_ref.py').read()
ns={}; exec(src.split('\nfor g in GROUPS:')[0], ns)
GROUPS, fam, raw = ns['GROUPS'], ns['fam'], ns['raw']
def uncl(groups):
    cov={f.split('(')[0].strip() for g in groups for f in g['families']}
    return [f for f in fam if f not in cov]
print('live unclassified', uncl(GROUPS))
for hide in ('B048 | Interior', 'Fleet | *(cutter)', 'Model | *'):
    g2=copy.deepcopy(GROUPS)
    for g in g2: g['families']=[f for f in g['families'] if f!=hide]
    print('plant hide', repr(hide), '->', uncl(g2))
# unseen shape: a new key inside an already-covered family (family-level check cannot see it)
fam['Vector | *']['keys'].append('Vector | yacht')
print('plant key Vector | yacht in covered family -> unclassified', uncl(GROUPS), '(family-level check blind to keys)')
# key-level census: every live key attributable to a named boat/qualifier of its group
outside=[k['key'] for k in raw['keys'] if k['family'] not in {f.split('(')[0].strip() for g in GROUPS for f in g['families']}]
print('keys outside any group family:', len(outside), outside)
