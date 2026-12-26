import copy, math, sys
sys.path.insert(0, '/home/hatch/workspace/goals/section-zero-blender-film/hidden_files/ops')
import known_bad_shapes as kb

fails=[]
def expect(name, cond, extra=''):
    print(('PASS' if cond else 'FAIL'), name, extra)
    if not cond: fails.append(name)

# 1 label uniqueness adversarial fixtures, all shapes
fixtures=[
 {'a.b':'opt','a':{'b':'req'}},
 {'a b':1,'a':{'b':2},'0':3,'x':[10,20],True:4,'True':5,None:6,'None':7},
 {'inf':1,float('inf'):2,'nan':3,float('nan'):4,'-inf':5,float('-inf'):6},
 {"'a.b'":1,'a.b':2,'a':{'b':3},'a\nb':4,'a"b':5,"a'b":6,'café':7,'':8,'<root>':9},
 {'a-b':1,'a':{'b-c':2},'a-':{'b':3},'_':4,'a_b':5},
 {1:[10,20],'b':{1.0:30},1.5:40,'1':50},
 {(1,2):1,'(1, 2)':2,'x':[{'name':'n','v':1},{'name':'m','v':2}]},
 [{'name':'a','v':[1,{'deep':2}]},{'name':'b','v':3}],
 {'proof':{'rows':[{'name':'r1','value':1},{'name':'r2','value':2}]},'gen':{'x':1},'ref':{'x':1},'worst_px':0.1,'limit':3,'start':1,'end':9,'matrix':[[1,0,0],[0,1,0],[0,0,1]]},
 {'a.b':{'c d':[1,2]},'a':{'b':{'c':{'d':[3]}}}},
]
for fi,base in enumerate(fixtures):
    muts=kb.mutations(base)
    seen={}
    dup=[]
    for sid,label,m in muts:
        if (sid,label) in seen: dup.append((sid,label))
        seen[(sid,label)]=m
    expect(f'label-unique fixture{fi}', not dup, f'{len(muts)} mutants dup={dup[:3]}')

# 2 dotted-key allow cannot cover nested (reviewer shape, both directions)
base={'a.b':'opt','a':{'b':'req'}}
def check_req(x):  # HOLE: ignores both optional dotted and required nested
    return True
labels=[l for s,l,m in kb.mutations(base,['missing_vs_empty'])]
print('missing labels',labels)
try:
    kb.assert_all_fail(check_req, base, shapes=['missing_vs_empty'],
        allow_surviving={('missing_vs_empty',"'a.b' set None"):'optional dotted key'})
    expect('dotted allow does not cover nested', False, 'assert passed!')
except AssertionError as e:
    expect('dotted allow does not cover nested', 'a.b set None' in str(e) and "'a.b' set None" not in str(e).split('PASS wrongly:')[1], str(e)[:300])

# 3 malformed allows: every param, named ValueError only
good_check=lambda x: True
base2={'x':1}
bad_values=[123,0,False,1.5,b'x',{'a':1},[123],[None],[['x']],[b'x'],[{'x':1}],object()]
for param in ('allow_not_applicable','allow_unprobed'):
    for bv in bad_values:
        try:
            kb.assert_all_fail(good_check, base2, shapes=['missing_vs_empty'], **{param:bv})
            expect(f'{param}={type(bv).__name__} refused', False,'no raise')
        except ValueError as e:
            expect(f'{param}={bv!r:.30} named ValueError', 'known-bad catalogue' in str(e))
        except Exception as e:
            expect(f'{param}={bv!r:.30} named ValueError', False, f'{type(e).__name__}: {e}')
bad_surviving=[123,0,False,1.5,b'x','x',[123],[None],[['missing_vs_empty']],[('missing_vs_empty','x')],
 [('missing_vs_empty','x','r','extra')],[(['missing_vs_empty'],'x','r')],[('missing_vs_empty',['x'],'r')],
 [('missing_vs_empty','x',123)],[('missing_vs_empty','x','  ')],[('nope','x','r')],
 [{'shape':'missing_vs_empty','label':'x'}],[{'shape':'missing_vs_empty','label':'x','reason':'r','z':1}],
 {123:'r'},{('missing_vs_empty',):'r'},{('missing_vs_empty','x','y'):'r'},{'nolabel':'r'},
 {'nope|x':'r'},{'|x':'r'} ]
for bv in bad_surviving:
    try:
        kb.assert_all_fail(good_check, base2, shapes=['missing_vs_empty'], allow_surviving=bv)
        expect(f'allow_surviving={bv!r:.40} refused', False,'no raise')
    except ValueError as e:
        expect(f'allow_surviving={bv!r:.40} named', 'known-bad catalogue' in str(e))
    except Exception as e:
        expect(f'allow_surviving={bv!r:.40} named', False, f'{type(e).__name__}: {e}')
# duplicate / unknown / stale shape allows
for name,kw in [('dup na',dict(allow_not_applicable=['matrix_improper','matrix_improper'])),
                ('unknown na',dict(allow_not_applicable=['nope'])),
                ('unknown unprobed',dict(allow_unprobed=['nope'])),
                ('dup surviving spellings',dict(allow_surviving={'missing_vs_empty|x deleted':'r',('missing_vs_empty','x deleted'):'r2'}))]:
    try:
        kb.assert_all_fail(good_check, base2, shapes=['missing_vs_empty'], **kw)
        expect(name+' refused', False,'no raise')
    except ValueError as e:
        expect(name+' refused named', 'known-bad catalogue' in str(e), str(e)[:120])

# 4 mutant independence: container ids disjoint base vs mutant vs siblings, plus deep-corrupt
def corrupt(node):
    if isinstance(node,dict):
        vals=list(node.values()); node['__corrupt__']={'deep':[1]}
        for v in vals: corrupt(v)
    elif isinstance(node,list):
        vals=list(node); node.append({'__corrupt__':1})
        for v in vals: corrupt(v)
def container_ids(node, out=None):
    if out is None: out=set()
    if isinstance(node,(dict,list)):
        if id(node) in out: return out
        out.add(id(node))
        vals=node.values() if isinstance(node,dict) else node
        for v in vals: container_ids(v,out)
        if isinstance(node,dict):
            for k in node: container_ids(k,out)
    return out
for fi,base in enumerate(fixtures):
    orig=copy.deepcopy(base)
    muts=kb.mutations(base)
    base_ids=container_ids(base)
    seen={}
    ok=True
    for sid,label,m in muts:
        ids=container_ids(m)
        if ids & base_ids: ok=False; print('shares container with base',fi,sid,label)
        for prev,(ps,pl) in seen.items():
            pass
        # pairwise: any id already owned by earlier mutant?
        clash=[i for i in ids if i in seen]
        if clash: ok=False; print('shares container with sibling',fi,sid,label,seen[clash[0]])
        for i in ids: seen[i]=(sid,label)
    expect(f'mutant container-id independence fixture{fi}', ok, f'{len(muts)} mutants')
    for sid,label,m in muts: corrupt(m)
    expect(f'deep-corrupt all mutants leaves base fixture{fi}', base==orig)
    muts2=kb.mutations(base); snap2=[copy.deepcopy(m) for _,_,m in muts2]
    corrupt(base)
    expect(f'base-after independence fixture{fi}', [m for _,_,m in muts2]==snap2)
    if isinstance(base,dict): base.clear(); base.update(copy.deepcopy(orig))
    elif isinstance(base,list): base[:]=copy.deepcopy(orig)

# 5 check mutating its input cannot corrupt base / labels stable across runs
base3={'a.b':'opt','a':{'b':'req'},'rows':[{'name':'r','v':1}]}
orig3=copy.deepcopy(base3)
def mutating_check(x):
    corrupt(x); return True
try: kb.assert_all_fail(mutating_check, base3, shapes=['missing_vs_empty'])
except AssertionError: pass
expect('mutating check leaves base intact', base3==orig3)
l1=[(s,l) for s,l,_ in kb.mutations(base3)]; l2=[(s,l) for s,l,_ in kb.mutations(base3)]
expect('labels stable across runs', l1==l2)

# 6 exotic dedupe observations (flag candidates, not counted as fails yet)
base4={'m':[[0.0,0,0],[0,1,0],[0,0,1]]}
labs=[l for s,l,m in kb.mutations(base4,['matrix_improper'])]
print('matrix labels',labs)
print('TOTAL FAILS',len(fails),fails)
