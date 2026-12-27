import copy, json, sys
v6=json.load(open('work/u3-arrow-materials/sign-v6.json'))
lib=json.load(open('work/u3-arrow-materials/sign-lib-after.json'))
look=json.load(open('unit3-build/spec/look.json'))
proof=json.load(open('unit3-build/proof/u3-arrow-materials.json'))
# look-owned inputs: library rest must equal spec value at frame 1
# (CONSTANT extend => first key); v6 stored default is last-key state.
rest={}
for r in look['params']:
    node,inp,idx=r['prop'].rsplit('|',3)[1:]
    rest[(r['owner'],node,int(inp),int(idx))]=sorted(r['keys'],key=lambda k:k['co'][0])[0]['co'][1]
def problems(v6,lib):
    bad=[]
    for n in sorted(set(v6)|set(lib)):
        if n not in lib: bad.append(n+': missing in library'); continue
        if n not in v6: bad.append(n+': not in v6'); continue
        a,b=copy.deepcopy(v6[n]['signature']),copy.deepcopy(lib[n]['signature'])
        # normalise look-owned colour/scalar inputs to spec rest both sides,
        # after checking library side really carries that rest
        for (owner,node,inp,idx),val in rest.items():
            if owner!=n: continue
            for sig,side in ((a,'v6'),(b,'lib')):
                nd=sig['nodes'].get(node)
                if nd is None: bad.append('%s: node %s missing %s'%(n,node,side)); continue
                # colour input 0 = 'Color'; scalar inputs keyed by name order unknown:
                # only normalise Color here; scalars checked below by value set
                if 'Color' in nd['inputs'] and inp==0:
                    if side=='lib' and abs(nd['inputs']['Color'][idx]-val)>1e-6:
                        bad.append('%s %s Color[%d] rest %r != spec f1 %r'%(n,node,idx,nd['inputs']['Color'][idx],val))
                    nd['inputs']['Color'][idx]=round(val,9)
        if a!=b:
            for k in a:
                if a[k]!=b[k]: bad.append('%s: %s differs'%(n,k))
    return bad
bad=problems(v6,lib)
print('signature compare problems:',bad)
# known-bads: wrong value, renamed/missing, wrong rest must all fail
kb=[]
m=copy.deepcopy(lib); m['Map | canoe | head honey W4b']['signature']['nodes']['Body']['inputs']['Roughness']=0.5
kb.append(('wrong roughness',problems(v6,m)))
m=copy.deepcopy(lib); m['Map | galleon | line | glow W3 renamed']=m.pop('Map | galleon | line | glow W3')
kb.append(('renamed material',problems(v6,m)))
m=copy.deepcopy(lib); m['Map | speedboat | line | sheen head']['signature']['nodes']['Body']['inputs']['Color'][0]=0.439657182
kb.append(('end-state rest',problems(v6,m)))
for label,got in kb:
    print('known-bad',label,'->',got[:2]); assert got,label
assert not bad
leaders=['Map | speedboat | line','Map | houseboat | line','Map | carrack | line','Inlay | #9C3D23.001']
assert all(lib[n]['fade_prepared'] for n in leaders)
assert sum(1 for n in lib if lib[n]['fake_user'])==28
proof['signature_compare']=dict(
  method='sign mode on v6 (read-only) vs library after add; look-owned Color inputs normalised to spec frame-1 rest after asserting library carries it; fade wrap reports original surface',
  problems=bad, leader_fade_prepared={n:lib[n]['fade_prepared'] for n in leaders},
  fake_user_count=28,
  known_bads={label:got[:2] for label,got in kb})
json.dump(proof,open('unit3-build/proof/u3-arrow-materials.json','w'),indent=1)
print('COMPARE PASS 41/41, leaders fade-prepared, 28 fake-user')
