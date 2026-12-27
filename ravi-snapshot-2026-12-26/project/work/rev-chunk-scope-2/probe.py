import sys,os,json,shutil,copy,traceback
K=os.path.expanduser('~/workspace/projects/section-zero-blender/kit'); sys.path.insert(0,K)
import chunk_scope as C
U3=os.path.expanduser('~/workspace/projects/section-zero-blender/unit3-build')
DUMP=U3+'/dump'
def fresh(name):
    d='/home/hatch/workspace/projects/section-zero-blender/work/rev-chunk-scope-2/'+name; 
    if os.path.exists(d): shutil.rmtree(d)
    shutil.copytree(U3+'/spec',d+'/spec',ignore=shutil.ignore_patterns('__pycache__','*.log','*.py','*.md','*.tsv'))
    return d+'/spec'
def run(name,mut):
    s=fresh(name)
    try: mut(s)
    except Exception as e: return 'PROBE-ERR', repr(e)[:200]
    try:
        out,rep=C.scope_spec(s,1,842,DUMP,out_dir='/home/hatch/workspace/projects/section-zero-blender/work/rev-chunk-scope-2/'+name+'/out')
        return 'ADMIT', rep
    except C.ScopeError as e: return 'REFUSE', str(e)[:300]
    except Exception as e: return 'CRASH', repr(e)[:300]
def J(s,f): return json.load(open(os.path.join(s,f+'.json')))
def W(s,f,v): json.dump(v,open(os.path.join(s,f+'.json'),'w'),indent=1)
res={}
# P0 baseline equals committed scoped output
r=run('p0',lambda s:None); 
same=all(open('/home/hatch/workspace/projects/section-zero-blender/work/rev-chunk-scope-2/p0/out/'+f,'rb').read()==open(U3+'/spec-chunk-0001-0842/'+f,'rb').read() for f in os.listdir(U3+'/spec-chunk-0001-0842') if f.endswith('.json') and f!='SCOPE.json')
res['P0 baseline']= (r[0], 'byte-identical to committed scoped copy' if same else 'DIFFERS')
# P1 kept leader anchored to skipped arrow head
def m1(s):
    L=J(s,'leaders'); it=[i for i in L['more_items'] if i['id']=='Leader | galleon'][0]
    print('galleon leader keys', {k:it[k] for k in it if k!='material'})
    js=json.dumps(it).replace('Tag | GALLEON','Head | canoe'); L['more_items']=[json.loads(js) if i['id']=='Leader | galleon' else i for i in L['more_items']]; W(s,'leaders',L)
res['P1 kept leader anchored to skipped Head | canoe']=run('p1',m1)[:2]
# P2 hide row on Arrowhead | speedboat (kit name) planted in hide file
def m2(s):
    H=J(s,'u3-hide-render'); print('hide keys', list(H)[:10]); 
    open('/home/hatch/workspace/projects/section-zero-blender/work/rev-chunk-scope-2/hide_shape.txt','w').write(json.dumps(H)[:1500])
res['P2 inspect']=run('p2',m2)[0]
# P3 camera target names unbuilt object
def m3(s):
    c=J(s,'camera'); c['_probe']=1; c['target_probe']='Vector | kayak'; W(s,'camera',c)
res['P3 camera field names Vector | kayak']=run('p3',m3)[:2]
# P4 kept library object (drawn in C1) reparented under skipped arrow in layout -> becomes unbuilt but drawn -> refuse
def m4(s):
    L=J(s,'layout'); objs=L['objects']
    n='Tag | GALLEON' if 'Tag | GALLEON' in objs else list(objs)[0]
    objs[n]['parent']='Vector | canoe'; W(s,'layout',L); print('reparented',n)
res['P4 drawn object reparented under skipped arrow']=run('p4',m4)[:2]
# P5 material used by a kept layout object
def m5(s):
    L=J(s,'layout'); objs=L['objects']
    n=[k for k,v in objs.items() if isinstance(v,dict) and 'materials' in v][0]
    objs[n]['materials']=list(objs[n].get('materials') or [])+['Map | canoe | head honey W4b']; W(s,'layout',L); print('mat on',n)
r5=run('p5',m5); res['P5 arrow material on kept object']=(r5[0], ('Map | canoe | head honey W4b' in r5[1]['unbuilt_materials']) if r5[0]=='ADMIT' else r5[1])
# P6 TODO in range
def m6(s):
    c=J(s,'camera'); c['rig']['lens_probe']='TODO fill'; W(s,'camera',c)
res['P6 in-range TODO']=run('p6',m6)[:2]
# P7 kept row with v6 spelling of skipped rig (Arrowhead.006) in anim
def m7(s):
    a=J(s,'anim'); print('anim type',type(a).__name__, list(a)[:3] if isinstance(a,dict) else a[:1])

A0=json.load(open(U3+'/spec/anim.json')); ch=A0['channels']
print('channels type',type(ch).__name__, (list(ch)[:2] if isinstance(ch,dict) else json.dumps(ch[0])[:300]))
def plant(owner):
    def m(s):
        a=J(s,'anim'); c=a['channels']
        if isinstance(c,list):
            r=copy.deepcopy([x for x in c if x.get('owner_kind') in (None,'OBJECT')][0]); 
            for f in C.OWNER_FIELDS:
                if f in r: r[f]=owner
            c.append(r)
        else:
            k=list(c)[0]; c[owner]=copy.deepcopy(c[k])
        W(s,'anim',a)
    return m
res['P7 kept anim row on v6-only Arrowhead.006']=run('p7',plant('Arrowhead.006'))[:2]
res['P8 kept anim row on unknown Nonexistent | probe']=run('p8',plant('Nonexistent | probe'))[:2]
res['P9 planted anim row Vector | galleon (dropped+declared?)']=(lambda r:(r[0], [x for x in r[1]['owned_rows_dropped'] if x['object']=='Vector | galleon' and x['file']=='anim'][-1:] if r[0]=='ADMIT' else r[1]))(run('p9',plant('Vector | galleon')))

for k,v in res.items(): print(k,'=>',v if not isinstance(v,tuple) or len(str(v))<400 else str(v)[:400])
