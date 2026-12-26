import json, sys, copy, collections
sys.path.insert(0,'kit')
import check_expect as X, blend_census
for unit,spec,lib in [('U2','unit2-build/spec','unit2-build/assets/u2_props.blend'),
                      ('U1','unit1-build/spec',None)]:
    L=lambda n: json.load(open(f'{spec}/{n}.json'))
    assets,layout,anim,look=L('assets'),L('layout'),L('anim'),L('look')
    chans=anim['channels']+anim['static']+look['params']
    members={n for v in assets['groups'].values() for n in v['members']}
    users={}
    for n,o in layout['objects'].items():
        for m in o.get('materials') or []: users.setdefault(m,[]).append(n)
    kinds=collections.Counter(c.get('owner_kind') for c in chans)
    mat_owners=sorted({c['owner'] for c in chans if c.get('owner_kind')=='MATERIAL'})
    scoped=[m for m in mat_owners if users.get(m) and all(u in members for u in users[m])]
    unscoped=[(m,users.get(m)) for m in mat_owners if m not in scoped]
    obj_owners=sorted({c['owner'] for c in chans if c.get('owner_kind')!='MATERIAL'})
    print(unit,'channels',len(chans),'kinds',dict(kinds),'mat_owners',len(mat_owners),'scoped',len(scoped),'unscoped',unscoped)
    print(unit,'obj_owners',len(obj_owners),'non-member',[o for o in obj_owners if o not in members])
    contract=X.spec_contract_census(assets,layout)
    print(unit,'contract problems',X.channel_owner_census_problems(chans,assets,layout,contract))
    if lib:
        live=blend_census.census(lib)
        print(unit,'live census obj/mat/coll',len(live['objects']),len(live['materials']),len(live['collections']),
              'dup obj',[k for k,v in collections.Counter(live['objects']).items() if v>1],
              'dup mat',[k for k,v in collections.Counter(live['materials']).items() if v>1])
        print(unit,'live problems',X.channel_owner_census_problems(chans,assets,layout,live))
        post=dict(live,materials=live['materials']+['Size | smaller','Size | larger'])
        print(unit,'post-fix problems',X.channel_owner_census_problems(chans,assets,layout,post))
        # enumeration: remove/duplicate every scoped owner
        bad=0
        for m in scoped:
            c=dict(live,materials=[x for x in live['materials'] if x!=m]+['Size | smaller','Size | larger'])
            if not any(m in p for p in X.channel_owner_census_problems(chans,assets,layout,c)): bad+=1; print('MISS remove mat',m)
            c=dict(post,materials=post['materials']+[m])
            if not any(m in p for p in X.channel_owner_census_problems(chans,assets,layout,c)): bad+=1; print('MISS dup mat',m)
        scoped_obj=[o for o in obj_owners if o in members]
        for o in scoped_obj:
            c=dict(post,objects=[x for x in live['objects'] if x!=o])
            if not any(o in p for p in X.channel_owner_census_problems(chans,assets,layout,c)): bad+=1; print('MISS remove obj',o)
            c=dict(post,objects=live['objects']+[o])
            if not any(o in p for p in X.channel_owner_census_problems(chans,assets,layout,c)): bad+=1; print('MISS dup obj',o)
        print(unit,'enumeration scoped_obj',len(scoped_obj),'misses',bad)
    # malformed shapes
    for label,ch,cen in [('empty chans',[],contract),('empty census',chans,dict(objects=[],materials=[])),
                         ('unknown kind',[dict(owner='x',owner_kind='WORLD')],contract),
                         ('non-dict ch',['x'],contract),('owner none',[dict(owner=None,owner_kind='OBJECT')],contract),
                         ('census none',chans,None),('census missing mats',chans,dict(objects=['a']))]:
        print(unit,label,'->',X.channel_owner_census_problems(ch,assets,layout,cen))
# census reader fail-closed
for p in ['nope.blend','kit/check_expect.py','']:
    try: blend_census.census(p); print('census',p,'NO RAISE')
    except Exception as e: print('census',repr(p),'raises',e)
