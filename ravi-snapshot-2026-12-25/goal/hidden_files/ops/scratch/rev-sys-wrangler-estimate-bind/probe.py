import sys, os
OPS=os.path.expanduser('~/workspace/goals/section-zero-blender-film/hidden_files/ops')
sys.path.insert(0,OPS); sys.path.insert(0,OPS+'/roles')
import render_wrangler as rw
T0=1798220000.0
rp={'done':100,'total':2748,'job':'RENDER-U2','unit':'U2','finish':T0+7200,'finish_lo':T0+7000,'finish_hi':T0+7400,'s_per_frame':6.0,'last_frame_t':T0}
reg={'jobs':[{'id':'RENDER-U2','status':'running','unit':'U2'}]}
def est(**kw):
    p={'id':'E1','kind':'estimate','tracks':'render','status':'open','job':'RENDER-U2','told_finish':'2026-12-25T04:55'}
    p.update(kw); return p
def ev(promises,state=None,rp_=None):
    return rw.evaluate(T0,True,rp_ or rp,reg,promises,state or {},{'cmdlines':['blender Picture-02-GEN.blend']})
cases=[]
def run(name,fn):
    try:
        a,u=fn(); cases.append((name,sorted(a),u.get('drift_streak')))
    except Exception as e:
        cases.append((name,'CRASH '+type(e).__name__+': '+str(e)[:80],None))
# core
run('reference drift poll1',lambda: ev({'items':[est()]}))
run('done silent',lambda: ev({'items':[est(status='done')]}))
run('closed silent',lambda: ev({'items':[est(status='closed')]}))
run('other job silent',lambda: ev({'items':[est(job='RENDER-U1')]}))
run('no job named',lambda: ev({'items':[est(job=None)]}))
run('target no job named',lambda: ev({'items':[est()]},rp_={k:v for k,v in rp.items() if k!='job'}))
for v in ['prose',None,True,False,float('inf'),float('nan'),10**400,-(10**400),'9'*5000,['x'],{'a':1},0,-5,4102444800,1798220000,1798220000.0,'1798220000']:
    run(f'told {type(v).__name__} {v if not isinstance(v,int) or abs(v)<10**18 else str(v.bit_length())+"bits"}',lambda v=v: ev({'items':[est(told_finish=v)]}))
for v in ['x',{}, {'items':{}},{'items':'x'},{'items':None},{},{'items':[None]},{'items':['E1']},{'items':[{}]},None,[]]:
    run(f'container {str(v)[:25]}',lambda v=v: ev(v))
key='drift:E1@2026-12-25T04:55'
for v in ['x',True,5.0,-3,10**9,10**400,10**5000,None,[]]:
    run(f'streak {type(v).__name__} {v if not isinstance(v,int) or abs(v)<10**18 else str(v.bit_length())+"bits"}',lambda v=v: ev({'items':[est()]},{'drift_streak':{key:v}}))
for v in [float('inf'),float('nan'),'x',10**400,True,None]:
    run(f'finish_effective {str(v)[:15]}',lambda v=v: ev({'items':[est()]},rp_=dict(rp,finish_effective=v)))
for v in ['x',float('nan'),10**400,True,-1]:
    run(f'done {str(v)[:15]}',lambda v=v: ev({'items':[est()]},rp_=dict(rp,done=v)))
run('pid huge int',lambda: ev({'items':[est(id=10**5000,job=None)]}))
run('pid missing no job',lambda: ev({'items':[{k:v for k,v in est(job=None).items() if k!='id'}]}))
run('status list',lambda: ev({'items':[est(status=['open'])]}))
run('job padded',lambda: ev({'items':[est(job=' RENDER-U2 ')]}))
run('job lowercase',lambda: ev({'items':[est(job='render-u2')]}))
for n,a,s in cases: print(n,'=>',a,s)
