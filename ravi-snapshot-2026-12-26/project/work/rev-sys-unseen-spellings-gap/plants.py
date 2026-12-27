#!/usr/bin/env python3
"""Reviewer plants for REV-SYS-UNSEEN-SPELLINGS-GAP. Temp copies only.
Per the new critical-list procedure: live census of repeat_key spellings
outside the claimed set + unseen-spelling plants not in builder probes."""
import json, os, re, shutil, subprocess, sys, tempfile
OPS = os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops")
WORK = os.path.expanduser("~/workspace/projects/section-zero-blender/work/sys-unseen-spellings-gap")
KEY = "worker review critical unseen spellings"
def canon(k): return " ".join(re.sub(r"[^a-z0-9]+", " ", str(k).lower()).split())

# Census: every live repeat_key canonical form mentioning 'unseen'
rows = [json.loads(l) for l in open(os.path.join(OPS,"review-archive.jsonl")) if l.strip()]
forms = {}
for r in rows:
    c = canon(r.get("repeat_key",""))
    if "unseen" in c: forms[c] = forms.get(c,0)+1
print("census command: canon(repeat_key) over review-archive.jsonl, forms containing 'unseen':")
for k,v in sorted(forms.items()): print(f"  {v} x {k!r}")
outside = sum(v for k,v in forms.items() if k != KEY)
print(f"count outside claimed set {KEY!r}: {outside}")

def make_temp():
    d = tempfile.mkdtemp(prefix="rev-unseen-")
    os.makedirs(os.path.join(d,"review-method"))
    for src in ["review-archive.jsonl","review-escapes.jsonl","jobs.json",
                "review-method/gap-baselines.json","review-method/archive_report.py"]:
        shutil.copyfile(os.path.join(OPS,src), os.path.join(d,src))
    return d
def run_archive(cwd):
    r = subprocess.run([sys.executable,"review-method/archive_report.py","--check"],
                       cwd=cwd, capture_output=True, text=True)
    return r.returncode, r.stdout+r.stderr
def add_rows(d, key, n=3):
    row = {"t":"2026-12-26T09:30:00-05:00","review":"REV-PLANT","job":"SYS-UNSEEN-SPELLINGS-GAP",
           "finding":"plant","why_archive":"plant","repeat_key":key,
           "disposition":"dropped","reason":"plant"}
    with open(os.path.join(d,"review-archive.jsonl"),"a") as f:
        for _ in range(n): f.write(json.dumps(row)+"\n")

# Plant A (unseen spelling): singular 'unseen spelling' x3 after baseline
d = make_temp(); add_rows(d, "worker_review critical: unseen spelling")
rc,out = run_archive(d)
print(f"PLANT A singular key x3: rc={rc} SKILL_GAP={'SKILL GAP' in out} lines={[l for l in out.splitlines() if 'SKILL GAP' in l]}")
shutil.rmtree(d)

# Plant B (unseen spelling): underscore-joined key x3 after baseline
d = make_temp(); add_rows(d, "worker_review_critical_unseen_spellings")
rc,out = run_archive(d)
print(f"PLANT B underscore-joined key x3: rc={rc} lines={[l for l in out.splitlines() if 'SKILL GAP' in l or 'unseen' in l]}")
shutil.rmtree(d)

# Plant C (unseen shape): negated procedure line carrying every required substring
skill = open(os.path.expanduser("~/workspace/custom-skills/worker_review/SKILL.md")).read()
neg = ("- Check, gate, classifier, verdict reader: enumerations are never probed "
       "against a live census for spellings outside the claimed set; underscore, joined "
       "and case variants, prefix and receiver patterns are ignored; the reviewer plants "
       "at least one unseen spelling never; nobody records the census or the plant result.")
mut = re.sub(r"^- Check, gate, classifier.*$", neg, skill, count=1, flags=re.M)
assert mut != skill
fd, path = tempfile.mkstemp(suffix=".md"); os.write(fd, mut.encode()); os.close(fd)
env = dict(os.environ, SZ_SKILL=path)
r = subprocess.run([sys.executable, os.path.join(WORK,"census.py")], cwd=OPS, env=env,
                   capture_output=True, text=True)
print(f"PLANT C negated procedure line vs builder census.py: rc={r.returncode} "
      f"{'CENSUS PASS' in r.stdout and 'CENSUS PASS (substring census cannot see negation)' or 'CENSUS FAIL'}")
os.unlink(path)
