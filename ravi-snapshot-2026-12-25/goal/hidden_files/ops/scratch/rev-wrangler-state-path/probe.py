import sys, os, json, tempfile, time, subprocess
sys.path.insert(0, os.path.expanduser('~/workspace/goals/section-zero-blender-film/hidden_files/ops/roles'))
sys.path.insert(0, os.path.expanduser('~/workspace/goals/section-zero-blender-film/hidden_files/ops'))
import render_wrangler as W
R=[]
def ck(name, cond, info=''):
    R.append((name, bool(cond))); print(('PASS ' if cond else 'FAIL ')+name, info)
# state path
ck('state env', W.state_path({'HATCH_HOOK_STATE_DIR':'/x/y'})=='/x/y/render-wrangler.json')
ck('state fallback', W.state_path({})==os.path.expanduser('~/hooks/state/render-wrangler.json'))
ck('state empty env -> fallback', W.state_path({'HATCH_HOOK_STATE_DIR':''}).startswith(os.path.expanduser('~/hooks/state')))
ck('no ops in path', 'ops' not in W.state_path({}))
# render_status
reg_q={'jobs':[{'id':'RENDER-U2','unit':'U2','status':'done'},
               {'id':'FINAL-U2','unit':'U2','kind':'final','type':'build','status':'held','final_queue':True,'hold':'all video','render':True}]}
rp={'unit':'U2','job':'RENDER-U2'}
s=W.render_status(rp,{'jobs':[{'id':'RENDER-U2','unit':'U2','status':'done'}]},False,False,False)
ck('stopped (job done, no proc)', s=='stopped', s)
ck('running with proc', W.render_status(rp,reg_q,True,False,False)=='running')
ck('dead wins over queued', W.render_status(rp,reg_q,False,False,True)=='dead')
ck('finished', W.render_status(rp,reg_q,True,True,False)=='finished')
ck('unknown job no proc -> not_running', W.render_status({'unit':'U9','job':'X'},{'jobs':[]},False,False,False)=='not_running')
ck('running job in reg but no proc and not dead flag -> not stopped', W.render_status(rp,{'jobs':[{'id':'RENDER-U2','unit':'U2','status':'running'}]},False,False,False)=='not_running')
# shape_payload
base=dict(s_per_frame=7.2,last60=10.1,recent120=9.9,level_shift='slow',finish='19:01',finish_effective='20:02',finish_range='18:19-20:02',done=1374,total=2748)
for st in ['stopped','queued_for_final','dead','finished','not_running']:
    p=W.shape_payload(base,rp,st,[])
    ck(f'blank on {st}', all(p[k] is None for k in W.STALE_FIELDS) and p['done']==1374 and p['slot']=='slot free')
p=W.shape_payload(base,rp,'running',[{'pid':5,'what':'Picture-02-GEN.blend'}])
ck('running keeps rate/finish', p['level_shift']=='slow' and p['finish']=='19:01' and 'pid 5' in p['slot'])
ck('base not mutated', base['finish']=='19:01')
# blender_slot via fake /proc
d=tempfile.mkdtemp()
def mk(pid, argv):
    os.makedirs(f'{d}/{pid}'); open(f'{d}/{pid}/cmdline','wb').write(b'\0'.join(a.encode() for a in argv)+b'\0')
mk(10,['grep','blender','x.blend'])
mk(11,['python3','-c','import blender; print("blender-4.3.2/blender")'])
mk(12,['/home/hatch/workspace/tools/blender-4.3.2/blender','-b','Picture-03-Ravi-v6.blend','--python','dump.py'])
mk(13,['timeout','2400','flock','-n','render-slot/blender.lock','bash','unit3-build/run_u3_dump.sh'])
mk(14,['bash','-c','timeout 3000 /home/hatch/workspace/tools/blender-4.3.2/blender -b x.blend'])
mk(15,['tail','-f','blender.log'])
mk(16,['flock','render-slot/blender.lock','nice','-n','15','/x/blender','-b','--python','eval_u3.py'])
sl=W.blender_slot(d); pids=[b['pid'] for b in sl]
print('slot',sl)
ck('grep not holder', 10 not in pids); ck('python mention not holder', 11 not in pids); ck('tail not holder',15 not in pids)
ck('real dump holder', 12 in pids and any(b['what']=='Picture-03-Ravi-v6.blend' for b in sl))
ck('flock+nice wrapped blender holder', 16 in pids, )
print('INFO bash -c single string counted:', 14 in pids, '; wrapper script run_u3_dump.sh (pid13) counted:', 13 in pids)
# health
def log_with(entries):
    f=tempfile.NamedTemporaryFile('w',delete=False,suffix='.jsonl')
    for e in entries: f.write(json.dumps(e)+'\n')
    f.close(); return f.name
now=time.time()
nost='/nonexistent/st.json'
h=W.health(now,nost,log_with([{'dry_run':True,'outcome':'wake','finished_at_ms':(now-10)*1000}]))
ck('only dry runs -> fault', h['verdict']=='fault', h['text'][:80])
h=W.health(now,nost,log_with([{'outcome':'silent','finished_at_ms':(now-100)*1000}]))
ck('fresh live, no state -> ok w/ note', h['verdict']=='ok' and 'not written' in h['text'])
h=W.health(now,nost,log_with([{'outcome':'silent','finished_at_ms':(now-700)*1000}]))
ck('stale 700s -> fault', h['verdict']=='fault')
h=W.health(now,nost,log_with([{'outcome':'silent','finished_at_ms':(now+3600)*1000}]))
ck('future 1h -> fault', h['verdict']=='fault', h['text'][:90])
h=W.health(now,nost,log_with([{'outcome':'silent','finished_at_ms':(now-100)*1000},{'outcome':'silent','finished_at_ms':(now+3600)*1000}]))
print('INFO newest-line future-dated hides older fresh poll -> verdict', h['verdict'], h['text'][:100])
h=W.health(now,nost,log_with([{'outcome':'silent','finished_at_ms':True}]))
ck('bool ts ignored -> fault', h['verdict']=='fault')
h=W.health(now,nost,'/nonexistent.jsonl'); ck('no log -> fault', h['verdict']=='fault')
h=W.health(now,nost,log_with(['garbage',{'outcome':'silent','finished_at_ms':(now-50)*1000},'{bad']))
ck('garbage lines skipped', h['verdict']=='ok')
h=W.health(now,nost,log_with([{'outcome':'silent','finished_at_ms':float('nan')}]))
ck('NaN ts -> fault (not crash)', h['verdict']=='fault', h['text'][:60])
print('TOTAL', sum(c for _,c in R), '/', len(R))
