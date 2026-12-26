import sys,os,copy,contextlib,io,importlib.util
K=os.path.expanduser('~/workspace/projects/section-zero-blender/unit3-build/kit-staging'); sys.path.insert(0,K)
import arrow_pair as P, arrow_seat as A, world_sizing as W
src=os.path.expanduser('~/workspace/goals/section-zero-blender-film/hidden_files/ops/scratch/rev-u3-kit-staging-5/probe.py')
s=importlib.util.spec_from_file_location('r5',src); R=importlib.util.module_from_spec(s)
with contextlib.redirect_stdout(io.StringIO()): s.loader.exec_module(R)
res=[]
def case(n,hole,d): res.append((n,hole)); print(('HOLE ' if hole else 'ok   ')+n+' -> '+str(d)[:220])
L0=0.5
def spec_of(rec,id='canoe'): return {'id':id,'shaft_d':rec['shaft_d'],'length':rec.get('length',L0),'overlap':copy.deepcopy(rec.get('overlap')),'head':'standard','sizing':'world','surface_z':0.086,'clearance':0.0}
def bind(sr,wr,id='canoe'):
    sr=copy.deepcopy(sr); wr=copy.deepcopy(wr); sr['id']=id; wr['name']=id
    sr.setdefault('length',L0); wr.setdefault('length',L0); return sr,wr
# Q1: no-overlap arrow; seat head standard, world settled head half size (constant, no anim)
sr,wr=bind(R.seat(1.0,None),R.wrec([x*.5 for x in R.FULL],lambda f:1.0,[],None))
ind_s,ind_w=A.check_arrow(sr),W.check_world_sizing(wr); r=P.check_arrow_pair(spec_of(sr),sr,wr)
case('Q1 no-overlap: seat std head, world settled x0.5 (seat %s, world %s)'%(ind_s==[],ind_w==[]), r==[], r)
# Q1b: same, world settled x0.375
sr,wr=bind(R.seat(1.0,None),R.wrec([x*.375 for x in R.FULL],lambda f:1.0,[],None)); r=P.check_arrow_pair(spec_of(sr),sr,wr)
case('Q1b no-overlap: world settled x0.375', r==[], r)
# Q1c: no-overlap, world settled x2 (doubled head)
sr,wr=bind(R.seat(1.0,None),R.wrec([x*2 for x in R.FULL],lambda f:1.0,[],None)); r=P.check_arrow_pair(spec_of(sr),sr,wr)
case('Q1c no-overlap: world settled x2.0', r==[], r)
# Q2: float stacking at tolerance
sr,wr=bind(R.seat(1.0,None),R.wrec(R.FULL,lambda f:1.0,[],None)); sp=spec_of(sr)
sr['shaft_d']*=1+9e-7; wr['shaft_d']*=1-9e-7; r=P.check_arrow_pair(sp,sr,wr)
case('Q2 seat +9e-7 world -9e-7 (passes, 1.8e-6 apart, harmless)', False, r)
sr['shaft_d']=sp['shaft_d']*(1+2e-6); r=P.check_arrow_pair(sp,sr,wr); case('Q2b seat +2e-6 refused', r==[], r)
# Q3 ids
sr,wr=bind(R.seat(1.0,None),R.wrec(R.FULL,lambda f:1.0,[],None)); sp=spec_of(sr)
r=P.check_unit_arrows([sp],[dict(sr,id='canoe ')],[wr]); case('Q3 seat id trailing space refused', r==[], r)
r=P.check_unit_arrows([sp],[sr],[dict(wr,name='Canoe')]); case('Q3b world name case refused', r==[], r)
r=P.check_unit_arrows([sp,dict(sp)],[sr],[wr]); case('Q3c duplicate spec refused', r==[], r)
# Q4 bool/str numbers
for v in (True,'0.014',float('nan'),float('inf'),10**400):
    s2=dict(sr,shaft_d=v); r=P.check_arrow_pair(sp,s2,wr); case('Q4 seat shaft_d=%r refused, no crash'%(str(v)[:10],), r==[], r)
# Q5 overlap factor int 1 vs 1.0, timing case
o=R.ov('static',.904); sr,wr=bind(R.seat(.904,o),R.wrec([x*.904 for x in R.FULL],lambda f:1.0,[],o)); sp=spec_of(sr)
w2=copy.deepcopy(wr); w2['overlap']['timing']='Static'; r=P.check_arrow_pair(sp,sr,w2); case('Q5 timing case Static refused', r==[], r)
print('HOLES %d of %d'%(sum(h for _,h in res),len(res)))
