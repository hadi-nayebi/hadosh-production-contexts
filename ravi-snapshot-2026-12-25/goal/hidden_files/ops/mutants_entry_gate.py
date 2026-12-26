"""Mutants of the entry gate on temp copies only; each must make probe_entry_gate.py fail."""
import os, shutil, subprocess, sys
SRC = os.path.dirname(os.path.abspath(__file__))
M = [
 ("jobsdb.py", '        aep = entry_problems(before_jobs, d)\n', '        aep = []\n', "gate call removed"),
 ("jobsdb.py", 'ENTRY_STATUSES = ("scheduled", "held", ', 'ENTRY_STATUSES = (', "scheduled/held dropped"),
 ("jobsdb.py", '        bad = _focus.claim_proof_problems(j, d, register=True)\n', '        bad = _focus.claim_proof_problems(j, d)\n', "register=True dropped at write edge"),
 ("jobsdb.py", '            if not (isinstance(w, str) and w.strip()):', '            if not w:', "worker type/blank check loosened"),
 ("jobsdb.py", '            elif not _focus.claim_proof_problems(p, d, register=True):', '            elif False:', "weakening branch removed"),
 ("jobsdb.py", '                elif isinstance(p.get("worker"), str) and p.get("worker").strip():', '                elif False:', "lose-worker branch removed"),
 ("jobsdb.py", '        entering = p is None or p.get("status") != st\n', '        entering = p is None\n', "status-change entry ignored"),
 ("focus.py", '    if not register and not (j.get("request") or j.get("requests")):\n        return False   # plan block / fixture: not a register entry\n    return job_kind(j, reg) == "system"', '    if not (j.get("request") or j.get("requests")):\n        return False   # plan block / fixture: not a register entry\n    return job_kind(j, reg) == "system"', "plan-block exemption restored in needs_claim_proof"),
]
alive = []
for i, (f, old, new, name) in enumerate(M):
    d = f"/tmp/cpg-mut-{i}"
    shutil.rmtree(d, ignore_errors=True)
    shutil.copytree(SRC, d, ignore=shutil.ignore_patterns("__pycache__", "cpg-mut-*"))
    p = os.path.join(d, f); s = open(p).read()
    assert s.count(old) >= 1, (name, "mutation site not found")
    open(p, "w").write(s.replace(old, new, 1))
    env = dict(os.environ, JOBSDB_PATH=os.path.join(d, "jobs.json"), PROBE_LIVE=os.path.join(d, "jobs.json"))
    r = subprocess.run([sys.executable, os.path.join(d, "probe_entry_gate.py")], env=env, capture_output=True, text=True, timeout=300)
    killed = r.returncode != 0
    print(("KILLED " if killed else "SURVIVED ") + name)
    if not killed: alive.append(name)
    shutil.rmtree(d, ignore_errors=True)
print("ALL KILLED" if not alive else f"SURVIVORS: {alive}")
sys.exit(0 if not alive else 1)
