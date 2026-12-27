import sys
sys.path.insert(0, '/home/hatch/workspace/goals/section-zero-blender-film/hidden_files/ops/review-method')
import archive_report as ar
fails=[]
def check(name, cond, detail=''):
    print(('PASS' if cond else 'FAIL'), name, detail)
    if not cond: fails.append(name)
def row(**kw):
    r={'disposition':'job','target':'OWNER','repeat_key':'k'}
    r.update(kw); return r
# done owner, resolution without t: admitted (record shape in docstring includes t)
r=row(resolved={'by':'OWNER','evidence':'proved'})
check('done+resolved-no-t admitted', ar.dead_targets([(1,r)],{'OWNER':{'done'}})==[])
# live owner + resolution record: not dead, but header resolved-count logic counts it
check('scheduled+resolved not dead', ar.dead_targets([(1,r)],{'OWNER':{'scheduled'}})==[])
check('resolution_problem none for live owner (header overcount shape)', ar.resolution_problem(r,'OWNER') is None)
# whitespace evidence dead
r2=row(resolved={'by':'OWNER','t':'x','evidence':'   '})
check('whitespace evidence dead', len(ar.dead_targets([(1,r2)],{'OWNER':{'done'}}))==1)
# code-done / held / waiting owners live
for st in ('code-done','held','waiting_blender_admission','running','scheduled'):
    check(f'{st} owner live', ar.dead_targets([(1,row())],{'OWNER':{st}})==[])
# non-str target no crash, named
# int target: target_of None -> main bad-disposition list catches it, --check rc1
check('int target refused via target_of None', ar.target_of(row(target=123)) is None)
# underscore vs space variants merge; different words do not
arch=[(i,{'repeat_key':k}) for i,k in enumerate(['worker_build: fail closed','worker build fail-closed','WORKER_BUILD fail closed'])]
g=ar.repeat_gaps(arch)
check('underscore/space/case variants merge to 3', len(g)==1 and g[0][0]==3, str(g))
arch=[(i,{'repeat_key':k}) for i,k in enumerate(['fail closed by name','fail open by name','fail closed by name'])]
check('different-word keys not merged', ar.repeat_gaps(arch)==[])
# punctuation-only repeat_keys: canon empty, three make a gap labelled by punctuation
arch=[(i,{'repeat_key':'!!!'}) for i in range(3)]
g=ar.repeat_gaps(arch)
check('punctuation-only keys form gap (shape)', len(g)==1 and g[0][0]==3, str(g))
# resolved.by bool / evidence int dead by name
for res in ({'by':True,'evidence':'x'},{'by':'OWNER','evidence':7}):
    check(f'bad resolved {res} dead', len(ar.dead_targets([(1,row(resolved=res))],{'OWNER':{'done'}}))==1)
print('FAILURES', fails or 'none')
sys.exit(1 if fails else 0)
