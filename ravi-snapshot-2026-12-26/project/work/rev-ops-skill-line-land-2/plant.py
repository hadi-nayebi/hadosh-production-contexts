import os,shutil,subprocess,tempfile,json
OPS="/home/hatch/workspace/goals/section-zero-blender-film/hidden_files/ops"
tmp=tempfile.mkdtemp()
shutil.copytree(f"{OPS}/skills-audit/round2",f"{tmp}/round2")
p=f"{tmp}/round2/judgments/ops-skill-line-land-2.jsonl"
row=json.loads(open(p).read()); row['class']='right-way'
open(p,'w').write(json.dumps(row)+"\n")
env=dict(os.environ,SKILLS_AUDIT_R2=f"{tmp}/round2",SKILLS_AUDIT_OUT=f"{tmp}/out.md")
r=subprocess.run(["python3","skills-audit/table.py"],cwd=OPS,env=env,capture_output=True,text=True)
print("plant class 'right-way' rc",r.returncode)
print("\n".join(l for l in (r.stdout+r.stderr).splitlines() if 'right-way' in l or 'PROBLEMS' in l))
shutil.rmtree(tmp)
