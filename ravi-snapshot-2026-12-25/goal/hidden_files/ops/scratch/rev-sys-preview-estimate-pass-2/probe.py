import sys,os,json; sys.path.insert(0,os.path.abspath('.')); sys.path.insert(0,os.path.abspath('roles'))
import drift_check as d, render_wrangler as w
T=1798230000.0
P={'id':'PV','kind':'estimate','tracks':'render-pass-a','status':'open','job':'RENDER-U2','told_finish':T+3600,'what':'pv'}
def R(**k):
  b=dict(job='RENDER-U2',unit='U2',total=2748,done=1874,odd_done=1374,even_done=500,s_per_frame=6.0,last_frame_t=T+7000,finish=T+4*3600,finish_effective=T+4*3600)
  b.update(k);return b
res=[]
def chk(n,c):res.append((n,bool(c)));print(('PASS ' if c else 'FAIL ')+n)
def drift_streak(r,prev=1):
  ctx={'render':r,'promises':{'items':[P]},'state':{'estimate_off':{k:prev for k in ('PV',)}},'now':T}
  out=d.r_estimate(ctx); return out,ctx.get('_next',{}).get('estimate_off',{})
def wr(r,prev=1):
  st={'drift_streak':{}}
  a,u=w.evaluate(T,True,r,{'jobs':[{'id':'RENDER-U2','status':'running','unit':'U2'}]},{'items':[P]},st,{'cmdlines':[]})
  a2,u2=w.evaluate(T+300,True,r,{'jobs':[{'id':'RENDER-U2','status':'running','unit':'U2'}]},{'items':[P]},dict(st,**u),{'cmdlines':[]})
  return a2,u2.get('drift_streak',{})
shapes=[('absent',None,True),('None',None,False),('inf',float('inf'),False),('-inf',float('-inf'),False),('nan',float('nan'),False),('True',True,False),('False',False,False),('str','2026-12-25T15:00',False),('huge',10**400,False),('-huge',-10**400,False),('neg',-5,False),('zero',0,False),('list',[T],False),('dict',{'t':T},False),('2100+',4102444801,False)]
for name,v,absent in shapes:
  for lf in (T+7000,T+9000):
    r=R(last_frame_t=lf)
    if not absent: r['odd_last_t']=v
    try:
      m,b,_,_=d._estimate_meas(P,r,T); chk(f'meas {name} lf={lf-T:.0f} is None',m is None)
      out,nx=drift_streak(r); chk(f'drift {name} no finding+streak not advanced',not out and not any(nx.values()))
      a,s=wr(r); chk(f'wrangler {name} no drift wake+streak 0',not any(k.startswith('drift:') for k in a) and not any(s.values()))
    except Exception as e: chk(f'{name} crash {type(e).__name__}: {e}',False)
# reference: valid odd_last_t judged there, unaffected by pass B
for v in (T+3600, int(T+3600)):
  for lf in (T+7000,T+9000):
    m,_,_,_=d._estimate_meas(P,R(odd_last_t=v,last_frame_t=lf),T); chk(f'valid {type(v).__name__} judged at odd_last_t lf={lf-T:.0f}',m==float(v))
r=R(odd_last_t=T+3600+36*60)
out,nx=drift_streak(r); chk('valid +36 min late: drift streak advances',any(nx.values()))
a,s=wr(r); chk('valid +36 min late: wrangler fires after 2 polls',any(k.startswith('drift:') for k in a))
# over-range parity: odd_done > want, duplicates
for od in (1375,1374.5,True,-1,10**400):
  try:
    m,c=d._pass_a_meas(R(odd_done=od,odd_last_t=T+3600),T); chk(f'odd_done={od!r:.10} unproven (None,False)',m is None and c is False)
  except Exception as e: chk(f'odd_done={od!r:.10} crash {type(e).__name__}',False)
# full estimate still on full finish
F=dict(P,id='FU',tracks='render',told_finish=T+4*3600)
m,_,_,_=d._estimate_meas(F,R(odd_last_t=None),T); chk('full judged on finish_effective',m==T+4*3600)
# live
import renderstat
rp=renderstat.progress(w.target()); pr=json.load(open('promises.json'))
for p in pr.get('items',[]):
  if p.get('status')=='open' and p.get('job')=='RENDER-U2':
    m,b,_,_=d._estimate_meas(p,rp,None); print('LIVE',p.get('id'),p.get('tracks'),b,m and d.clock(m) if hasattr(d,'clock') else m, 'odd',rp.get('odd_done'),rp.get('odd_last_t'))
print('fails',sum(1 for _,c in res if not c),'of',len(res))
