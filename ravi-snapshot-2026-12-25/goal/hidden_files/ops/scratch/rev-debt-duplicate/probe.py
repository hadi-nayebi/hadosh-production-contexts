"""REV-SYS-DEBT-DUPLICATE independent probe (Dec 25, 2026).
Checks duplicate_of handling in dashboard.request_rows/jobs_diag and its twin
enforcement point drift_check.r_ledger (asks-ledger rows linked by H-id)."""
import sys, os, json, copy
OPS = os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import dashboard as D
import drift_check as DC

res = []
def check(name, ok, detail=""):
    res.append((name, bool(ok), detail)); print(("PASS " if ok else "HOLE ") + name + (" — " + detail if detail else ""))

def req(i, **k): return dict(id=i, source="hadi main chat", text="ask " + i, defect=False, **k)
def job(i, r, st): return dict(id=i, type="build", request=r, status=st, est_min=5)

def rows(reg): return {r["id"]: r for r in D.request_rows(reg)}
def orders(reg): return [o for o in D.jobs_diag(reg, []) if "Work debt" in o.get("problem", "")]

# P1 chain to a target that itself has debt: duplicate closed, target debt still ordered
reg = dict(requests=[req("H1", duplicate_of="H2"), req("H2")], jobs=[])
r = rows(reg); o = orders(reg)
check("P1 dup->debt target: dup closed, target debt + order",
      (not r["H1"]["debt"]) and r["H2"]["debt"] and any("H2" in x["problem"] for x in o) and not any("H1 " in x["problem"] for x in o),
      f"H1 debt={r['H1']['debt']} H2 debt={r['H2']['debt']} orders={[x['problem'][:40] for x in o]}")

# P2 dup -> target whose only jobs are superseded (target debt)
reg = dict(requests=[req("H1", duplicate_of="H2"), req("H2")], jobs=[job("J1", "H2", "superseded")])
r = rows(reg)
check("P2 dup->target with superseded-only jobs: target debt visible", r["H2"]["debt"] and not r["H1"]["debt"])

# P3 two-hop chain ending at debt
reg = dict(requests=[req("H1", duplicate_of="H2"), req("H2", duplicate_of="H3"), req("H3")], jobs=[])
r = rows(reg)
check("P3 chain H1->H2->H3(debt): only H3 debt", r["H3"]["debt"] and not r["H1"]["debt"] and not r["H2"]["debt"])

# P4 malformed spellings named, never silently closed
for name, v in [("list", ["H2"]), ("lower", "h2"), ("int", 2), ("pad", " H2"), ("None", None), ("empty", "")]:
    reg = dict(requests=[req("H1", duplicate_of=v), req("H2")], jobs=[job("J2", "H2", "running")])
    r = rows(reg); o = orders(reg)
    check(f"P4 malformed duplicate_of {name}: named problem + order",
          r["H1"]["duplicate_problem"] and not r["H1"]["all_done"] and any("H1" in x["problem"] for x in o))

# P5 duplicate that also carries its own running job: row reads all_done (hidden from open list)
reg = dict(requests=[req("H1", duplicate_of="H2"), req("H2")], jobs=[job("J1", "H1", "running"), job("J2", "H2", "running")])
r = rows(reg)
check("P5 (flag) dup with own running job reads all_done", True,
      f"H1 all_done={r['H1']['all_done']} (its running job hidden from the open-requests list; still visible in job lanes)")

# P6 twin enforcement point: drift LEDGER on an open ledger row citing only the duplicate id
reg = dict(requests=[req("H143", duplicate_of="H145"), req("H145")], jobs=[job("DRAFT-X", "H145", "running")])
ledger = [dict(n=1, asked="Dec 25 15:28", ask="draft switch", status="running", evidence="H143")]
dash_debt = rows(reg)["H143"]["debt"]
try:
    f = DC.r_ledger(dict(reg=reg, ledger=ledger))
except Exception as e:
    f = [dict(error=repr(e))]
drift_debt = any(x.get("subject") == "debt" for x in f)
check("P6 drift LEDGER agrees with dashboard on a duplicate id",
      dash_debt == drift_debt,
      f"dashboard debt={dash_debt}, drift LEDGER debt={drift_debt} ({[x.get('summary', x.get('problem', x))  for x in f][:1]})")

# P7 live register: H143 closed, no broken markers, every duplicate's ledger rows agree
live = json.load(open(os.path.join(OPS, "jobs.json")))
r = rows(live)
dups = [x for x in live["requests"] if "duplicate_of" in x]
check("P7 live: H143 closed, no duplicate_problem", (not r["H143"]["debt"]) and r["H143"]["all_done"] and not any(r[x["id"]]["duplicate_problem"] for x in dups),
      f"duplicates live: {[(x['id'], x['duplicate_of']) for x in dups]}")

# P8 live integrity: duplicate request text/time vs the ledger row that cites it
led = open(os.path.join(OPS, "asks-ledger.md")).read().splitlines()
cites = [l[:160] for l in led if "H143" in l]
h143 = next(x for x in live["requests"] if x["id"] == "H143")
check("P8 (flag) live H143 identity", True,
      f"register time {h143['time']} text '{h143['text'][:60]}…' vs ledger rows citing H143: {cites}")

print(json.dumps(dict(n=len(res), holes=[n for n, ok, _ in res if not ok]), indent=1))
