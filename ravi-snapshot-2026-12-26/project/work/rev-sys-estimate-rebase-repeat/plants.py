import sys, copy
sys.path.insert(0,'/home/hatch/workspace/goals/section-zero-blender-film/hidden_files/ops')
import jobsdb as J
fails=[]
def chk(name,cond,extra=''):
 print(('PASS' if cond else 'FAIL'),name,extra)
 if not cond: fails.append(name)
def done(id,est,mins,fin='2026-12-26T06:00:00-05:00'):
 from datetime import datetime,timedelta
 f=datetime.fromisoformat(fin); s=f-timedelta(minutes=mins)
 return {'id':id,'status':'done','est_min':est,'started_at':s.isoformat(),'finished_at':f.isoformat()}
def cand(id,est,status='scheduled',**kw):
 d={'id':id,'status':status,'est_min':est}; d.update(kw); return d
S=[done('U3-REBIND-C01-BEAD',15,37.4)]
# family spellings
chk('fam C1=C01',J.estimate_family('X-C1-Y')==J.estimate_family('X-C01-Y'))
chk('fam bare=round2',J.estimate_family('X-FOO')==J.estimate_family('X-FOO-2'))
chk('fam REV distinct',J.estimate_family('REV-X-FOO')!=J.estimate_family('X-FOO'))
chk('fam U3/U4 distinct',J.estimate_family('U3-FOO')!=J.estimate_family('U4-FOO'))
chk('fam 0155 kept',J.estimate_family('OPS-RULES-0155')!=J.estimate_family('OPS-RULES'))
chk('fam C123 kept',J.estimate_family('X-C123-Y')!=J.estimate_family('X-C12-Y'))
chk('fam chunk+round',J.estimate_family('U3-REBIND-C01-BEAD-2')==J.estimate_family('U3-REBIND-C05-BEAD'))
# boundaries
chk('ratio exactly1.5 disarmed',J.estimate_rebase_problem(cand('U3-REBIND-C03-BEAD',10),[done('U3-REBIND-C01-BEAD',20,30)]) is None)
chk('est==actual passes',J.estimate_rebase_problem(cand('U3-REBIND-C03-BEAD',37.4),S) is None)
chk('est just under named',J.estimate_rebase_problem(cand('U3-REBIND-C03-BEAD',37.3),S) is not None)
p=J.estimate_rebase_problem(cand('U3-REBIND-C03-BEAD',30),S)
chk('refusal names sibling/actual/both remedies',all(x in p for x in ('U3-REBIND-C01-BEAD','37.4','rebase','est_rebase_reason')),p)
chk('reason ok exempts',J.estimate_rebase_problem(cand('U3-REBIND-C03-BEAD',30,est_rebase_reason='chunk is half the frames of C01'),S) is None)
chk('reason padded nonsense',J.estimate_rebase_problem(cand('U3-REBIND-C03-BEAD',30,est_rebase_reason='a          b'),S) is None,'(observed)')
# last sibling within ratio disarms even if est<actual
S2=[done('U3-REBIND-C01-BEAD',15,37.4,'2026-12-26T06:00:00-05:00'),done('U3-REBIND-C02-BEAD',40,50,'2026-12-26T07:00:00-05:00')]
chk('last within ratio disarms (est30<50)',J.estimate_rebase_problem(cand('U3-REBIND-C03-BEAD',30),S2) is None,'(observed)')
# transitions
def probs(before,after): return J.estimate_rebase_problems(before,{'jobs':after})
chk('register stale held refused',len(probs(S,S+[cand('U3-REBIND-C03-BEAD',30,'held')]))==1)
chk('register rebased clean',probs(S,S+[cand('U3-REBIND-C03-BEAD',40)])==[])
held=S+[cand('U3-REBIND-C03-BEAD',30,'held')]
chk('held->running refused',len(probs(held,S+[cand('U3-REBIND-C03-BEAD',30,'running')]))==1)
chk('held->scheduled refused',len(probs(held,S+[cand('U3-REBIND-C03-BEAD',30,'scheduled')]))==1)
chk('unrelated edit passes',probs(held,S+[cand('U3-REBIND-C03-BEAD',30,'held',note='x')])==[])
chk('lower est while stale refused',len(probs(held,S+[cand('U3-REBIND-C03-BEAD',20,'held')]))==1)
chk('raise est still stale passes (improving)',probs(held,S+[cand('U3-REBIND-C03-BEAD',35,'held')])==[])
# sibling finishes same edit: before sibling running, candidate scheduled est30; after sibling done
before=[cand('U3-REBIND-C01-BEAD',15,'running'),cand('U3-REBIND-C03-BEAD',30)]
after=[done('U3-REBIND-C01-BEAD',15,37.4),cand('U3-REBIND-C03-BEAD',30)]
chk('sibling finishing same edit does not block',probs(before,after)==[])
chk('...but then named by check',len(J.estimate_rebase_issues({'jobs':after}))==1)
# weakening by own edit: reason removed
before2=S+[cand('U3-REBIND-C03-BEAD',30,'scheduled',est_rebase_reason='chunk is half the frames of C01')]
chk('reason removal refused',len(probs(before2,S+[cand('U3-REBIND-C03-BEAD',30)]))==1)
# done/superseded never refused
chk('register done stale passes',probs(S,S+[cand('U3-REBIND-C03-BEAD',30,'done')])==[])
# hostile candidate shapes no crash
for bad in [None,[],{'id':['x'],'est_min':30},{'id':'U3-REBIND-C03-BEAD','est_min':float('nan')},{'id':'U3-REBIND-C03-BEAD','est_min':True}]:
 try: r=J.estimate_rebase_problem(bad,S); chk(f'hostile {type(bad).__name__} no crash',True,repr(r)[:60])
 except Exception as e: chk(f'hostile {type(bad).__name__}',False,repr(e))
print('FAILURES',fails)
