import sys, copy, itertools
sys.path.insert(0,'.')
import focus, jobsdb
reg=jobsdb.read()
types=[None,'','build','review','ops','research','publish','research+build','Build','BUILD',' build','build ','Research + Build','build+review','review+build','ops+build','test','draft',['build'],['research','build'],True,False,0,1,3.5,float('nan'),{},('build',),'build+','+build','build++review','researc','reviews','revie']
ABSENT=object()
claims=[None,{}, {'scope':'single','boundary':'b','reference':'r','known_bad':'k','live_shape':'l','enumeration':'test enumeration'}]
disagree=launch_bad=refuse_good=0; cells=0; examples=[]
for t,cp,nrev,kind in itertools.product(types+[ABSENT],claims,[0,3,None],['system','video']):
    j={'id':'PROBE-X','unit':'U3','request':'H148','kind':kind,'status':'scheduled','est_min':5}
    if t is not ABSENT: j['type']=t
    if cp is not None: j['claim_proof']=copy.deepcopy(cp)
    cells+=1
    launched=bool(focus.gated_ready([copy.deepcopy(j)],nrev,reg))
    # validate vocab refusal: scheduled copy in minimal reg
    try:
        jobsdb.validate({'jobs':[dict(copy.deepcopy(j),status='scheduled')],'requests':[]})
        vocab_refused=False
    except Exception as e:
        vocab_refused='type' in str(e)
    if launched and vocab_refused:
        launch_bad+=1; examples.append((t,cp is not None,nrev,kind))
print('cells',cells,'launch-but-validate-refuses-type',launch_bad,examples[:5])
# one-source: widen/narrow jobsdb.TYPES
j={'id':'PROBE-X','kind':'video','status':'scheduled','type':'Build'}
print('Build before',bool(focus.gated_ready([dict(j)],0,reg)))
old=jobsdb.TYPES
try:
    jobsdb.TYPES=old+('Build',); print('Build widened',bool(focus.gated_ready([dict(j)],0,reg)))
    jobsdb.TYPES=tuple(x for x in old if x!='review')
    print('review narrowed',bool(focus.gated_ready([dict(j,type='review')],0,reg)))
finally: jobsdb.TYPES=old
print('restored',jobsdb.TYPES==old)
# absent vs None
base={'id':'PROBE-X','kind':'video','status':'scheduled'}
print('absent launches',bool(focus.gated_ready([dict(base)],0,reg)),'None launches',bool(focus.gated_ready([dict(base,type=None)],0,reg)))
# live register: every scheduled/held job gated_ready subset validate-ok types
live=[j for j in reg['jobs'] if j.get('status') in ('scheduled','held')]
out=focus.gated_ready(live,0,reg)
print('live open',len(live),'gated_ready(0 rev)',len(out),'bad types in out',[j['id'] for j in out if 'type' in j and j['type'] not in jobsdb.TYPES])
