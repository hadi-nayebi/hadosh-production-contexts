import sys,os; sys.path.insert(0,os.path.abspath('.')); sys.path.insert(0,os.path.abspath('roles'))
import drift_check as d
T=1798230000.0
told=T+3600
P={'id':'PV','kind':'estimate','tracks':'render-pass-a','status':'open','job':'RENDER-U2','told_finish':told,'what':'pv'}
F=dict(P,id='FU',tracks='render',told_finish=T+4*3600)
def R(**k):
  base=dict(job='RENDER-U2',total=2748,done=1000,odd_done=1000,even_done=0,s_per_frame=6.0,last_frame_t=T,finish=T+4*3600,finish_effective=T+4*3600)
  base.update(k);return base
res=[]
def chk(name,cond):res.append((name,bool(cond)));print(('PASS ' if cond else 'FAIL ')+name)
# incomplete pass A: ETA = last + 6*374
m,_,_,_=d._estimate_meas(P,R(),T); chk('incomplete ETA',abs(m-(T+6*374))<1e-6)
# full judged vs finish_effective, not pass A
m,_,_,_=d._estimate_meas(F,R(),T); chk('full vs finish',m==T+4*3600)
# complete pass A judged at odd_last_t even while pass B advances
r=R(odd_done=1374,even_done=500,done=1874,odd_last_t=T+3600,last_frame_t=T+7000)
m,_,_,_=d._estimate_meas(P,r,T); chk('complete uses odd_last_t',m==T+3600)
# complete, odd_last_t malformed, pass B advancing -> must not judge on last_frame_t
for bad in (None,float('inf'),float('nan'),True,'x',10**400):
  r=R(odd_done=1374,even_done=500,done=1874,odd_last_t=bad,last_frame_t=T+7000)
  try:
    m,_,_,_=d._estimate_meas(P,r,T)
    chk(f'complete odd_last_t={bad!r:.12} not judged on pass-B last_frame_t', m!=T+7000)
  except Exception as e: chk(f'complete odd_last_t={bad!r:.12} no crash ({type(e).__name__})',False)
# drift rule end to end with malformed odd_last_t: false finding after 2 runs?
ctx={'render':r,'promises':{'items':[P]},'state':{'estimate_off':{}},'now':T}
out=d.r_estimate(ctx); key=list(ctx['_next']['estimate_off'].items()); print('streak after bad odd_last_t:',key)
print('fails',sum(1 for _,c in res if not c),'of',len(res))
