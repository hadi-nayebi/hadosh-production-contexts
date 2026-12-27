import json, os, subprocess, sys, tempfile
SRC='/home/hatch/workspace/goals/section-zero-blender-film/hidden_files/ops/review-method/archive_report.py'
def run(arch, jobs, esc=''):
    with tempfile.TemporaryDirectory() as td:
        open(os.path.join(td,'review-archive.jsonl'),'w').write(arch)
        open(os.path.join(td,'review-escapes.jsonl'),'w').write(esc)
        open(os.path.join(td,'jobs.json'),'w').write(jobs if isinstance(jobs,str) else json.dumps(jobs))
        p=subprocess.run([sys.executable,SRC],cwd=td,capture_output=True,text=True)
        return p.returncode, p.stdout+p.stderr
good=json.dumps({'disposition':'job','target':'J1','repeat_key':'k1'})+'\n'
cases=[]
def case(name, arch, jobs, needle):
    rc,out=run(arch,jobs)
    ok = rc==0 and 'Traceback' not in out and needle in out
    cases.append(ok); print(('PASS' if ok else 'FAIL'),name,'rc',rc, '' if ok else out[:300])
case('status bool',good,{'jobs':[{'id':'J1','status':True}]},"unknown status '!non-str:bool'")
case('status None',good,{'jobs':[{'id':'J1','status':None}]},"unknown status '!non-str:NoneType'")
case('status int',good,{'jobs':[{'id':'J1','status':3}]},"unknown status '!non-str:int'")
case('job entries non-dict/id-list',good,{'jobs':[42,'x',{'id':['J1'],'status':'running'},{'id':'J1','status':'running'}]},'dead disposition targets 0')
case('jobs.json top list',good,'[1,2]','TARGET CHECK UNAVAILABLE')
case('jobs.json garbage',good,'{bad','TARGET CHECK UNAVAILABLE')
case('disposition bool',json.dumps({'disposition':True,'target':'J1','repeat_key':'k'})+'\n',{'jobs':[]},'without valid disposition 1')
case('repeat_key bool',json.dumps({'disposition':'dropped','reason':'r','repeat_key':True})+'\n',{'jobs':[]},'without valid disposition 1')
case('row int/str/null','42\n"s"\nnull\n',{'jobs':[]},'without valid disposition 3')
case('target int',json.dumps({'disposition':'job','target':7,'repeat_key':'k'})+'\n',{'jobs':[]},'without valid disposition 1')
case('honest still clean',good,{'jobs':[{'id':'J1','status':'running'}]},'without valid disposition 0 []')
print('FAILURES', 'none' if all(cases) else cases, f'{sum(cases)}/{len(cases)}')
