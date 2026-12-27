import sys
sys.path.insert(0, '/home/hatch/workspace/goals/section-zero-blender-film/hidden_files/ops')
import redo_chain as R
DEC = 'redesign: cause removed, new shape named here'
def chain(latest_extra=None, succ=None, decision_on=None):
    x = {'id':'X','status':'done','method_verdict':'shortcut'}
    x2 = {'id':'X-2','status':'superseded','method_verdict':'shortcut','superseded_by':'Y'}
    if decision_on == 'x': x['rescope_decision'] = DEC
    if decision_on == 'x2': x2['rescope_decision'] = DEC
    if latest_extra: x2.update(latest_extra)
    jobs = [x, x2] + ([succ] if succ else [])
    return sorted(R.capped_chains(jobs)), R.chain_state(R.chains(jobs)['X'], jobs)['closure']
Y = {'id':'Y','status':'done','method_verdict':'right way'}
cases = [
 ('padded superseded_by " Y "', chain({'superseded_by':' Y '}, Y)),
 ('status Superseded capital', chain({'status':'Superseded'}, Y)),
 ('successor verdict Right Way capital', chain(succ={**Y,'method_verdict':'Right Way'})),
 ('successor status Done capital', chain(succ={**Y,'status':'Done'})),
 ('decision + superseded_by own earlier round X', chain({'superseded_by':'X'}, None, 'x')),
 ('decision + superseded_by review-of-other REV-X', chain({'superseded_by':'REV-X'}, {'id':'REV-X','status':'done','method_verdict':'right way','type':'review','reviews':['X']}, 'x')),
 ('decision + superseded_by unrelated scheduled', chain(succ={'id':'Y','status':'scheduled'}, decision_on='x')),
 ('no decision + superseded_by unrelated done right-way, no back-pointer', chain(succ=Y)),
 ('successor X-REDESIGN lowercase redesign suffix', chain({'superseded_by':'X-redesign'}, {'id':'X-redesign','status':'done','method_verdict':'right way'})),
 ('decision dict removed_cause padded short', chain(decision_on=None, succ={'id':'Y','status':'scheduled'}, latest_extra={'rescope_decision':{'removed_cause':'  short  '}})),
]
for name,(capped,closure) in cases:
    print(name, '-> capped', capped, 'closure', closure)
# guard: launch held X-3 in P2/P3-shaped closed chains without decision
for label, jobs in [
  ('launch held in decision+superseded closed chain', [
    {'id':'X','status':'done','method_verdict':'shortcut','rescope_decision':DEC},
    {'id':'X-2','status':'superseded','method_verdict':'shortcut','superseded_by':'Y'},
    {'id':'Y','status':'done','method_verdict':'shortcut'},
    {'id':'X-3','status':'held'}]),
]:
    after = [dict(j) for j in jobs]; after[-1]['status']='running'
    print(label, '-> problems', len(R.launch_problems(jobs, after)))
