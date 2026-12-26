import sys, os
OPS=os.path.expanduser('~/workspace/goals/section-zero-blender-film/hidden_files/ops')
sys.path.insert(0,OPS); sys.path.insert(0,OPS+'/roles')
import render_wrangler as rw
B='Atelier-Ravi-GEN.blend'
cases={
 'sha256sum': f'sha256sum unit1-final/{B}',
 'grep-word-blender': f'grep blender unit1-final/{B}',
 'vim-word-blender': f'vim blender unit1-final/{B}',
 'real-blender': f'/home/hatch/workspace/tools/blender-4.3.2/blender -b unit1-final/{B} -a',
 'flock-waiter': f'flock -w 60 render-slot/blender.lock /x/blender -b unit1-final/{B}',
 'timeout-wrapper': f'timeout 10800 flock -w 60 render-slot/blender.lock /x/blender -b unit1-final/{B}',
 'bash-restart': f"bash -c timeout 10800 flock -w 60 render-slot/blender.lock /x/blender -b unit1-final/{B} -a",
 'other-blend': '/x/blender -b unit2/Picture-02.blend -a',
}
for k,v in cases.items(): print(k, rw.is_render_cmdline(v,B))

def ev(done=0, cmds=(), reg=None, state=None, now=100000.0, job='RENDER-S1'):
    rp=dict(unit='U1',done=done,total=1356,blend='unit1-final/'+B,job=job,
            folder='render-gen',placeholders=1,restart_cmd='RESTART',s_per_frame=8.0,
            last_frame_t=now-10,finish=now+3600)
    reg = reg if reg is not None else {'jobs':[{'id':'RENDER-S1','status':'running','unit':'U1'}]}
    return rw.evaluate(now, False, rp, reg, {}, state or {}, {'cmdlines':list(cmds),'boot_t':1})
print('dead@0frames', sorted(ev()[0]))
print('stale-no-job', sorted(ev(reg={'jobs':[]})[0]))
print('named-job-done', sorted(ev(reg={'jobs':[{'id':'RENDER-S1','status':'done','unit':'U1'}]})[0]))
print('fallback-RENDER-U2-job', sorted(ev(job=None,reg={'jobs':[{'id':'RENDER-U2','status':'running','unit':'U1'}]})[0]))
print('alive-real', sorted(ev(cmds=[cases['real-blender']])[0]))
print('masked-by-grep-blender', sorted(ev(cmds=[cases['grep-word-blender']])[0]))
# rewake boundary
st={'active':['dead:U1'],'dead_wake':{'dead:U1':100000.0}}
for dt in (1799,1800,3600):
    a,u=ev(state=dict(st),now=100000.0+dt); print('rewake dt',dt,u['rewake'],u['dead_wake'])
a,u=ev(cmds=[cases['real-blender']],state=dict(st)); print('cleared',u['dead_wake'],u['rewake'])
# finished render, job still running (register lag): no dead?
print('finished', sorted(ev(done=1356)[0]))
