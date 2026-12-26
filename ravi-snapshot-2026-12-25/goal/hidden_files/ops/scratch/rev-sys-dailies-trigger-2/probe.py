import sys, json, math
sys.path.insert(0,'/home/hatch/workspace/goals/section-zero-blender-film/hidden_files/ops')
import focus, renderstat
fails=[]
def chk(name, cond, extra=''):
    print(('PASS' if cond else 'FAIL'), name, extra)
    if not cond: fails.append(name)
reg={'jobs':[{'id':'RENDER-U2','status':'running'},
             {'id':'OPS-DAILIES-0910','status':'held','preview_delivery':True,
              'trigger':{'job':'RENDER-U2','condition':'pass_a_complete'}}]}
job=reg['jobs'][1]
good={'job':'RENDER-U2','total':2748,'odd_done':1374,'even_done':0,'done':1374,'s_per_frame':6.5,'last_frame_t':1798220000}
chk('reference met', focus.trigger_state(job,reg,good)['state']=='met')
chk('reference unmet+eta', focus.preview_state(reg,dict(good,odd_done=318,done=318))['state']=='unmet')
# hole1 identity
chk('dup/out-of-range identity', renderstat.parity_counts([1,1,9999,3],2748)==(2,0), str(renderstat.parity_counts([1,1,9999,3],2748)))
chk('bool/fraction frames', renderstat.parity_counts([True,1.5,2.0],10)==(0,1))
# hole2 job binding
for j in (None,'OTHER',True,42):
    chk(f'render job {j!r} unmet', focus.trigger_state(job,reg,dict(good,job=j))['state']=='unmet')
# hole3 numerics
for field in ('total','odd_done','even_done','done','s_per_frame','last_frame_t'):
    for v in (math.inf,-math.inf,math.nan,True,'1374',1374.5,-1):
        try:
            st=focus.preview_state(reg,dict(good,**{field:v}))
            chk(f'{field}={v!r} no crash, not falsely met unless valid', st['state']!='met' or field in ('even_done','done','s_per_frame','last_frame_t'), st['state'])
        except Exception as e:
            chk(f'{field}={v!r} no crash', False, repr(e))
# huge ints (finite but float-overflow)
for name,fn in [('parity huge frame',lambda:renderstat.parity_counts([10**400,1],2748)),
                ('parity huge total',lambda:renderstat.parity_counts([1],10**400)),
                ('trigger huge odd',lambda:focus.trigger_state(job,reg,dict(good,odd_done=10**400))['state']),
                ('trigger huge total',lambda:focus.trigger_state(job,reg,dict(good,total=10**400))['state'])]:
    try: print('INFO',name,fn())
    except Exception as e: chk(name+' no crash',False,repr(e))
# hole4 shadowing
reg2={'jobs':reg['jobs']+[{'id':'SYS-PREVIEW-CHECK','status':'held','task':'preview check','trigger':{'job':'RENDER-U2','condition':'pass_a_complete'}}]}
chk('mention cannot shadow', focus.preview_job(reg2)['id']=='OPS-DAILIES-0910')
reg3={'jobs':[{'id':'RENDER-U2','status':'running'},{'id':'SYS-PREVIEW-CHECK','status':'held','task':'preview'}]}
chk('no marker -> None/generic', focus.preview_job(reg3) is None and 'DO NOW' in focus.preview_state(reg3,good)['order'])
# flags
print('INFO wrong-total evidence:', focus.trigger_state(job,reg,dict(good,total=2,odd_done=1,even_done=0,done=1))['state'])
reg4={'jobs':[{'id':'RENDER-U2','status':'running'},
  {'id':'REAL','status':'running','preview_delivery':True},
  {'id':'FAKE','status':'held','preview_delivery':True,'trigger':{'job':'RENDER-U2','condition':'pass_a_complete'}}]}
print('INFO two markers held-vs-running picks:', focus.preview_job(reg4)['id'])
# live
live=json.load(open('/home/hatch/workspace/goals/section-zero-blender-film/hidden_files/ops/jobs.json'))
print('INFO live preview_job:', (focus.preview_job(live) or {}).get('id'))
print('FAILS',fails)
