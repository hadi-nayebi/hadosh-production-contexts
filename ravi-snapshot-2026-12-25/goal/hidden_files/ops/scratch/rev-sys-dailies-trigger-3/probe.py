import sys, json, math
sys.path.insert(0, '.')
import renderstat, focus

fails=[]
def chk(name, cond, extra=''):
    print(('PASS' if cond else 'FAIL'), name, extra)
    if not cond: fails.append(name)

H=10**400
# parity_counts numeric robustness
for fn,total,want in [([H,1],2748,(1,0)),([1],H,(0,0)),([-H,2],2748,(0,1)),([1,3,3,9999],2748,(2,0)),
                      ([True,1.0,2.5,float('inf'),float('nan'),-1,0],2748,(1,0)),
                      ([1,2],2748.0,(1,1)),([1,2],True,(0,0)),([1,2],'2748',(0,0)),
                      ([1,2],10**9+1,(0,0)),([1,2],-5,(0,0)),(None,2748,(0,0)),([],2748,(0,0))]:
    try:
        got=renderstat.parity_counts(fn,total); chk(f'parity {str(fn)[:30]} total={str(total)[:12]}', got==want, f'got {got} want {want}')
    except Exception as e:
        chk(f'parity {str(fn)[:30]}', False, f'raised {type(e).__name__}: {e}')
# stats_from_mtimes huge/str total
for total in (H,'x',True,None,float('nan')):
    try:
        r=renderstat.stats_from_mtimes([1.0,2.0,3.0,4.0],total)
        chk(f'stats total={str(total)[:12]}', r['finish'] is None and r['s_per_frame'] is None)
    except Exception as e:
        chk(f'stats total={str(total)[:12]}', False, f'raised {type(e).__name__}')

def reg(render_total_marker, statuses=('held',)):
    jobs=[{'id':'RENDER-U2','status':'running'},
          {'id':'OPS-DAILIES-0910','status':'held','preview_delivery':True,
           'trigger':{'job':'RENDER-U2','condition':'pass_a_complete'}}]
    if render_total_marker!='MISSING': jobs[0]['render_total']=render_total_marker
    return {'jobs':jobs}
def render(total=2748,odd=1374,even=0,done=1374,job='RENDER-U2'):
    return {'job':job,'total':total,'odd_done':odd,'even_done':even,'done':done,
            's_per_frame':6.0,'last_frame_t':1000.0}
job=lambda r: r['jobs'][1]
# total binding
cases=[(2748,render(),'met'),(2748,render(total=2,odd=1,done=1),'unmet'),
       ('MISSING',render(),'unmet'),(True,render(),'unmet'),(2748.5,render(),'unmet'),
       (H,render(),'unmet'),('2748',render(),'unmet'),(2747,render(),'unmet'),
       (2748.0,render(),'met'),(-2748,render(),'unmet'),(0,render(),'unmet')]
for rt,rend,want in cases:
    r=reg(rt); st=focus.trigger_state(job(r),r,rend,now=1000.0)
    chk(f'total binding rt={str(rt)[:12]} total={rend["total"]}', st['state']==want, st['detail'][:90])
    if want=='unmet': chk(f'  no ETA rt={str(rt)[:12]}', st['eta'] is None)
# huge numerics in render dict: unmet, named, no crash
for field,val in [('total',H),('odd_done',H),('even_done',-H),('done',H),('s_per_frame',H),('last_frame_t',H)]:
    rend=render(odd=100); rend[field]=val
    try:
        r=reg(2748); st=focus.trigger_state(job(r),r,rend,now=1000.0)
        chk(f'render {field}=huge', st['state']=='unmet', st['detail'][:80])
    except Exception as e:
        chk(f'render {field}=huge', False, f'raised {type(e).__name__}: {e}')
# marker ranking all status pairs
order=['running','code-done','held','scheduled','waiting_blender_admission']
for i,a in enumerate(order):
    for b in order[i+1:]:
        r={'jobs':[{'id':'B','status':b,'preview_delivery':True},{'id':'A','status':a,'preview_delivery':True}]}
        chk(f'marker {a} beats {b}', focus.preview_job(r)['id']=='A')
# non-marker / wrong marker never selected; done/superseded marked never selected
r={'jobs':[{'id':'X','status':'held','preview_delivery':1,'task':'preview'},
           {'id':'Y','status':'done','preview_delivery':True},
           {'id':'Z','status':'superseded','preview_delivery':True}]}
chk('marker exact-True + live only', focus.preview_job(r) is None)
# live state
live=json.load(open('jobs.json'))
pj=focus.preview_job(live)
chk('live preview_job', pj and pj['id']=='OPS-DAILIES-0910', str(pj and pj['id']))
ps=focus.preview_state(live, render(odd=362,done=362), now=1000.0)
chk('live preview_state unmet+ETA', ps['state']=='unmet' and ps['eta'] is not None, ps['evidence'][:120])
print('FAILS', fails)
sys.exit(1 if fails else 0)
