import json, os, shutil, subprocess, sys, tempfile
OPS=os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops")
REPORT=os.path.join(OPS,"review-method","archive_report.py")
def run(mutate=None, extra=""):
    with tempfile.TemporaryDirectory() as td:
        os.mkdir(os.path.join(td,"review-method"))
        for f in ("review-archive.jsonl","review-escapes.jsonl"): shutil.copy(os.path.join(OPS,f),td)
        os.symlink(os.path.join(OPS,"jobs.json"),os.path.join(td,"jobs.json"))
        base=json.load(open(os.path.join(OPS,"review-method","gap-baselines.json")))
        if mutate: mutate(base)
        json.dump(base,open(os.path.join(td,"review-method","gap-baselines.json"),"w"))
        if extra:
            with open(os.path.join(td,"review-archive.jsonl"),"a") as f: f.write(extra)
        p=subprocess.run([sys.executable,REPORT,"--check"],cwd=td,capture_output=True,text=True)
        return p.returncode,p.stdout+p.stderr
ok=True
def check(name,cond,out):
    global ok; ok&=cond; print(("PASS " if cond else "FAIL ")+name)
    if not cond: print(out)
# future-dated baseline t: would hide future rows if accepted
rc,out=run(lambda b: b["worker build rule 1"].update(t="2099-01-01T00:00:00-05:00"))
check("future baseline t refused by name", rc==1 and "BASELINE PROBLEM" in out, out)
# spelling-variant rows after fix x3: canonical merge must re-fire
new="".join(json.dumps({"t":"2026-12-26T09:00:00-05:00","review":"REV-PLANT","finding":"p","repeat_key":"worker_build: rule 1","disposition":"dropped","reason":"p"})+"\n" for _ in range(3))
rc,out=run(extra=new)
check("variant-spelling rows re-fire gap", "SKILL GAP" in out and "rule 1" in out, out)
# baseline t moved before all rows, count_at_fix=0: since=8 must re-fire
rc,out=run(lambda b: b["worker build rule 1"].update(t="2026-12-20T00:00:00-05:00",count_at_fix=0))
check("backdated baseline re-fires (8 since)", "SKILL GAP: worker_build rule 1 seen 8 times since" in out, out)
# fix_job naming a done unrelated job / nonexistent already covered; evidence blank covered.
# count_at_fix as string
rc,out=run(lambda b: b["checked copy vs live source"].update(count_at_fix="3"))
check("string count_at_fix refused by name", rc==1 and "BASELINE PROBLEM" in out, out)
print("PLANTS PASS" if ok else "PLANTS FAIL"); sys.exit(0 if ok else 1)
