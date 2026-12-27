import sys, os, json, collections
sys.path.insert(0,'kit'); import blend_census
LIBS=['unit1-build/assets/u1_props.blend','unit2-build/assets/u2_props.blend','unit3-build/assets/u3_props.blend',
 'kit/assets/desk_words.blend','kit/assets/dictionary.blend','kit/assets/grid.blend','kit/workshop_set.blend']
cen={l:blend_census.material_node_trees(l) for l in LIBS}
for l,c in cen.items(): print(l, len(c), 'linked', sum(1 for v in c.values() for t in v if t['library']))
for unit in (1,2,3):
    lk=json.load(open('unit%d-build/spec/look.json'%unit))
    groups={}
    for ch in lk['params']:
        if ch.get('replaced_by'): continue
        node,inp,idx=ch['prop'].rsplit('|',3)[1:]
        groups.setdefault((ch['owner'],node,int(inp)),{})[int(idx)]=ch
    multi={k:v for k,v in groups.items() if set(v)!={0}}
    owners=collections.Counter()
    for (owner,node,inp),g in groups.items():
        hits=[l for l in LIBS if owner in cen[l] and any(t['library'] is None for t in cen[l][owner])]
        owners[tuple(hits)]+=1
    print('unit',unit,'params',len(lk['params']),'groups',len(groups),'multi',len(multi))
    for k,v in owners.most_common(): print('  ',v,k)
