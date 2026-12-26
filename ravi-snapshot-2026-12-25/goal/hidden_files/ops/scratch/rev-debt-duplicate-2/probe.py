import sys, os, copy, json, re
sys.path.insert(0, os.path.abspath('.'))
import drift_check as DC, dashboard as DB, request_dup as RD
def reg(reqs, jobs): return {"requests": reqs, "jobs": jobs}
def R(i, **k): d={"id":i,"from":"hadi","source":"main chat","text":i}; d.update(k); return d
def J(i, req, st, **k): d={"id":i,"request":req,"status":st,"type":"build"}; d.update(k); return d
def row(n, ev, st="running"): return {"n":n,"asked":"x","ask":"ask","status":st,"evidence":ev}
def drift(rg, rows):
    f = DC.r_ledger({"reg": rg, "ledger": rows})
    out={}
    for x in f:
        s=json.dumps(x)
        for n in [r["n"] for r in rows]:
            if re.search(rf"\brows?[^\"]*\b{n}\b", x.get("evidence","")): out.setdefault(n,[]).append(x.get("subject"))
    return f, out
def dash(rg): return {r["id"]:r for r in DB.request_rows(rg)}
res=[]
def case(name, rg, rows, expect_drift, expect_dash, note=""):
    f, d = drift(rg, rows); db = dash(rg)
    got_d = {n: sorted(v) for n,v in d.items()}
    got_db = {k:(v["debt"], v["all_done"], v["duplicate_problem"]) for k,v in db.items()}
    ok = (expect_drift is None or got_d==expect_drift) and (expect_dash is None or all(got_db.get(k)[:len(e)]==e for k,e in expect_dash.items()))
    res.append((name, ok)); print(("OK  " if ok else "HOLE"), name, "| drift", got_d, "| dash", {k:got_db[k] for k in (expect_dash or {})}, note)
# V1 row cites duplicate AND target, target running -> no finding; dash dup closed, target not debt
case("V1 dup+target cited, target running", reg([R("H43",duplicate_of="H45"),R("H45")],[J("A","H45","running")]),[row(1,"H43 H45")],{},{"H43":(False,True),"H45":(False,False)})
# V2 row cites only job id of target's job (no H id) -> unaffected
case("V2 job id only", reg([R("H43",duplicate_of="H45"),R("H45")],[J("JOB-A","H45","done")]),[row(1,"JOB-A")],{1:["stale"]},None)
# V3 target job held -> drift live (held) ; dash not debt
case("V3 target held", reg([R("H43",duplicate_of="H45"),R("H45")],[J("A","H45","held",hold_reason="unit turn")]),[row(1,"H43")],None,{"H43":(False,True),"H45":(False,)})
# V4 lowercase marker h45 -> named problem both
case("V4 lowercase marker", reg([R("H43",duplicate_of="h45"),R("H45")],[J("A","H45","running")]),[row(1,"H43")],{1:["debt","duplicate"]},{"H43":(True,False,"duplicate_of 'h45' names missing request h45")})
# V5 chain middle has own running job, end has none -> drift: links end only => debt; dash: H43 closed, H44 closed, H45 debt
case("V5 chain middle own running job", reg([R("H43",duplicate_of="H44"),R("H44",duplicate_of="H45"),R("H45")],[J("A","H44","running")]),[row(1,"H43")],{1:["debt"]},{"H43":(False,True),"H44":(False,True),"H45":(True,False)},"note: running job under a duplicate is invisible to both (flag 2 of previous review)")
# V6 dup's own job running, target none -> drift debt (dup's own job ignored); dash dup closed, target debt
case("V6 dup own running, target none", reg([R("H43",duplicate_of="H45"),R("H45")],[J("A","H43","running")]),[row(1,"H43")],{1:["debt"]},{"H43":(False,True),"H45":(True,False)})
# V7 duplicate_of None value
case("V7 marker None", reg([R("H43",duplicate_of=None),R("H45")],[J("A","H43","running")]),[row(1,"H43")],{1:["duplicate"]},{"H43":(False,False)})
# V8 job uses 'requests' list key for target (drift reads it, dash does not)
case("V8 requests-key job on target", reg([R("H43",duplicate_of="H45"),R("H45")],[{"id":"A","requests":["H45"],"status":"running","type":"build"}]),[row(1,"H43")],{},{"H45":(False,)},"non-duplicate linking difference, out of scope")
# V9 dup of request whose status is done, no jobs (out of scope flag)
case("V9 target status done no jobs", reg([R("H43",duplicate_of="H45"),R("H45",status="done")],[]),[row(1,"H43")],None,None,"out of scope")
f,d=drift(reg([R("H43",duplicate_of="H45"),R("H45",status="done")],[]),[row(1,"H43")]); print("   V9 drift", d, "dash", {k:(v['debt'],v['all_done']) for k,v in dash(reg([R("H43",duplicate_of="H45"),R("H45",status="done")],[])).items()})
# V10 self chain 3-cycle
case("V10 3-cycle", reg([R("H43",duplicate_of="H44"),R("H44",duplicate_of="H45"),R("H45",duplicate_of="H43")],[J("A","H45","running")]),[row(1,"H44")],None,{"H43":(None,False),"H44":(None,False)})
f,d=drift(reg([R("H43",duplicate_of="H44"),R("H44",duplicate_of="H45"),R("H45",duplicate_of="H43")],[J("A","H45","running")]),[row(1,"H44")]); print("   V10 drift",d, [x['evidence'][:120] for x in f])
# V11 live register: run both on real files
reg_live=json.load(open('jobs.json'))
dups=[r['id'] for r in reg_live['requests'] if 'duplicate_of' in r]; print("live duplicates:", dups)
ctx=DC.load_ctx() if hasattr(DC,'load_ctx') else None
print("live H143:", {k:v for k,v in dash(reg_live)['H143'].items() if k in ('debt','all_done','duplicate_problem','duplicate_of')})
print("HOLES:", [n for n,o in res if not o])
