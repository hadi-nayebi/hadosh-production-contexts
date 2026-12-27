"""SYS-MIX-STALE probe: MIX must judge the LIVE register at finding time,
not the auditor snapshot in ctx['reg'].

Known-bad (pre-fix): snapshot says 1 system running, live file says 2 ->
MIX still orders a launch (stale finding, Dec 25 15:29/15:50 shape).
Mirror: snapshot says 2, live says 1 -> MIX silent (false silence).
After fix both directions judge the live file; a corrupt/missing/wrong-shape
live register refuses by name instead of reading as empty lanes.
"""
import json, os, sys, tempfile
OPS = os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import drift_check as D

SK = os.path.expanduser("~/workspace/custom-skills/worker_ops/SKILL.md")
CP = {"scope": "single", "boundary": "fixture only; out of scope: all else",
      "reference": "fixture reference case", "known_bad": "fixture known bad case",
      "live_shape": "fixture live shape case"}


def job(i, kind, status="running"):
    return {"id": i, "type": "build", "kind": kind, "status": status,
            "worker": "abc", "est_min": 10, "skills": [SK], "unit": "U1",
            "started_at": "2026-12-25T01:55", "claim_proof": CP}


def reg(n_sys, ready=0):
    jobs = [job(f"U1-V{k}", "video") for k in range(3)]
    jobs += [job(f"U1-S{k}", "system") for k in range(n_sys)]
    jobs += [job(f"U1-R{k}", "system", "scheduled") for k in range(ready)]
    return {"focus": {"unit": "U1"}, "jobs": jobs}


def mix(snapshot, live, ready=0):
    """r_mix with snapshot in ctx and live register in a temp file."""
    with tempfile.TemporaryDirectory() as td:
        p = os.path.join(td, "jobs.json")
        with open(p, "w") as f:
            json.dump(live, f)
        ctx = {"reg": snapshot, "reg_path": p, "process_review": {}}
        return [f for f in D.r_mix(ctx) if f.get("subject") == "system"]


fails = []
def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + (f"  {detail}" if detail and not cond else ""))
    if not cond:
        fails.append(name)


# stale snapshot short, live full -> silent (the Dec 25 recurrence)
check("stale-short live-full silent", mix(reg(1), reg(2), ready=1) == [],
      str(mix(reg(1), reg(2), ready=1)))
# stale snapshot full, live short -> fires, names the ready job
f = mix(reg(2), reg(1, ready=1))
check("stale-full live-short fires naming ready",
      len(f) == 1 and "U1-R0" in f[0]["order"] and "1 system" in f[0]["evidence"], str(f))
# fresh snapshot == live: short fires, full silent
check("fresh short fires", len(mix(reg(0, ready=1), reg(0, ready=1))) == 1)
check("fresh full silent", mix(reg(3), reg(3)) == [])
# no reg_path (hermetic fixtures): snapshot is the register, unchanged
ctx = {"reg": reg(1, ready=1), "process_review": {}}
check("no reg_path uses ctx reg",
      len([x for x in D.r_mix(ctx) if x.get("subject") == "system"]) == 1)
# hostile live register: refuse by name, never empty-lane MIX
for name, content in [("missing file", None), ("malformed json", "{nope"),
                      ("top-level list", "[]"), ("jobs not a list", '{"jobs": {}}'),
                      ("jobs missing", '{"focus": {}}'),
                      ("job entry not a dict", '{"jobs": [42]}')]:
    with tempfile.TemporaryDirectory() as td:
        p = os.path.join(td, "jobs.json")
        if content is not None:
            with open(p, "w") as fh:
                fh.write(content)
        try:
            D.r_mix({"reg": reg(2), "reg_path": p, "process_review": {}})
            check(f"hostile {name} refuses by name", False, "no refusal")
        except Exception as e:
            check(f"hostile {name} refuses by name",
                  "live register" in str(e), repr(e))
# context() wires the live path (consumer: auditor + dashboard recompute)
src_ctx = {}
orig = (D._load, D.blender_live, D.render_progress, D.read_texts, D.admit_context)
try:
    D._load = lambda name, default: {"jobs": []} if name == "jobs.json" else default
    D.blender_live = lambda: False
    D.render_progress = lambda now=None: {}
    D.read_texts = lambda: {}
    D.admit_context = lambda reg: None
    src_ctx = D.context(now=0)
finally:
    D._load, D.blender_live, D.render_progress, D.read_texts, D.admit_context = orig
check("context() carries reg_path to jobs.json",
      str(src_ctx.get("reg_path", "")).endswith("jobs.json"), str(src_ctx.get("reg_path")))

# Known-bad catalogue on the new check (_live_reg container validation).
# It judges only shape: dict + jobs list of dicts. Field values are judged
# downstream (MIX lane counts, HYGIENE/VOCAB), so value mutants are
# equivalent here; container mutants must refuse.
import known_bad_shapes as K
_base = {"jobs": [{"id": "U1-S0", "kind": "system", "status": "running"}]}
def _check(reg):
    with tempfile.TemporaryDirectory() as td:
        p = os.path.join(td, "jobs.json")
        with open(p, "w") as fh:
            json.dump(reg, fh)
        try:
            D._live_reg({"reg_path": p})
            return True
        except Exception:
            return False
_rep = K.probe(_check, _base)
_reasons = {
    "missing_vs_empty": "empty jobs list is an honest empty register; job field values judged downstream, not by container shape",
    "duplicate_keep_last": "duplicate entries are counted as written by MIX; identity judged by register rules, not container shape",
    "proof_not_content_bound": "no proof field in container check; values judged downstream",
    "enum_and_spelling": "field spellings judged downstream (MIX kind/status counts, VOCAB); container shape only here",
    "set_equality_both_ways": "extra/dropped entries change lane counts downstream; container shape only here",
}
_allows = {(shape, label): _reasons[shape]
           for shape, v in _rep.items() for label in v["passed_wrong"]}
# not-applicable shapes: no such field/shape in a jobs-container base input
_na = [shape for shape, v in _rep.items() if v["not_applicable"]]
try:
    K.assert_all_fail(_check, _base, allow_surviving=_allows,
                      allow_not_applicable=_na)
    _mut = sum(v["mutants"] for v in _rep.values())
    check(f"catalogue _live_reg ({_mut} mutants, {len(_allows)} equivalent allowed)", True)
except AssertionError as e:
    check("catalogue _live_reg", False, str(e)[:300])

print("ALL PASS" if not fails else f"FAILURES: {fails}")
sys.exit(1 if fails else 0)
