"""Reviewer census + unseen plants for REV-SYS-REDO-THIRD-PATCH-REFUSE.
Run from PROJ: python3 work/rev-sys-redo-third-patch-refuse/census.py
"""
import json, sys
sys.path.insert(0, "/home/hatch/workspace/goals/section-zero-blender-film/hidden_files/ops")
import redo_chain as rc

OPS = "/home/hatch/workspace/goals/section-zero-blender-film/hidden_files/ops"
jobs = json.load(open(OPS + "/jobs.json"))["jobs"]
by = {j["id"]: j for j in jobs}

# Census: decision-ish field spellings outside the claimed set
claimed = {"rescope_decision", "redesign_decision"}
outside = {}
for j in jobs:
    for k in j:
        if ("rescope" in k or "redesign" in k) and k not in claimed:
            outside.setdefault(k, []).append(j["id"])
print("decision spellings outside claimed set:",
      {k: len(v) for k, v in sorted(outside.items())})
print("count_outside", sum(len(v) for v in outside.values()))

# The six live capped chains: closure evidence the predicate does/doesn't read
for base, st in sorted(rc.capped_chains(jobs).items()):
    latest = st["latest"]
    sup = latest.get("superseded_by")
    tgt = by.get(sup) if sup else None
    print(base, "latest", latest["id"], latest.get("status"),
          latest.get("method_verdict"), "| superseded_by", sup,
          (tgt.get("status"), tgt.get("method_verdict")) if tgt else "",
          "| redesign_of on successor", tgt.get("redesign_of") if tgt else None,
          "| decision_on_chain", [j["id"] for j in rc.chains(jobs)[base]
                                  if rc.decision_ok(j)])

def J(i, **kw):
    d = {"id": i, "status": "superseded", "type": "build"}
    d.update(kw); return d

print("--- plants (reviewer, not in builder probe) ---")
# P1 closure by redesign under same base, non-numeric suffix (SYS-CI shape)
reg = [J("X", method_verdict="shortcut"), J("X-2", method_verdict="shortcut",
       superseded_by="X-REDESIGN"), J("X-REDESIGN", status="done",
       method_verdict="right way")]
print("P1 redesign-suffix closed right way, capped:", sorted(rc.capped_chains(reg)))
# P2 closure by redesign under new base with redesign_of back-pointer (KIT shape)
reg = [J("X", method_verdict="shortcut"), J("X-2", method_verdict="shortcut",
       superseded_by="Y"), J("Y", status="done", method_verdict="right way",
       redesign_of="X (2 rejected rounds; change 4)")]
print("P2 new-base redesign closed right way, capped:", sorted(rc.capped_chains(reg)))
# P3 decision on round2 naming round3 redesign, round3 superseded (DASH-DEBT shape)
reg = [J("X", method_verdict="shortcut"),
       J("X-2", method_verdict="shortcut",
         rescope_decision="two rejected rounds; redesign X-3 removes the cause"),
       J("X-3", superseded_by="Y"), J("Y", status="done", method_verdict="shortcut")]
print("P3 decision-on-older naming latest, superseded, capped:",
      sorted(rc.capped_chains(reg)))
# P4 true unresolved: held round3, no decision (CHUNK-MAP shape)
reg = [J("X", method_verdict="shortcut"), J("X-2", method_verdict="shortcut"),
       J("X-3", status="held")]
print("P4 held round3 no decision, capped:", sorted(rc.capped_chains(reg)),
      "| launch refused:", bool(rc.launch_problems(
          reg, [dict(j, status="running") if j["id"] == "X-3" else j for j in reg])))
# P5 unseen decision spellings on the entry: must refuse by name (fail closed)
base_reg = [J("X", method_verdict="shortcut"), J("X-2", method_verdict="shortcut")]
for field in ("rescopeDecision", "Rescope_Decision", "redesign-decision", "rescope"):
    entry = J("X-3", status="scheduled",
              **{field: "redesign removes the named cause entirely"})
    print("P5 entry field", field, "register refused:",
          bool(rc.new_redo_problems(base_reg, base_reg + [entry])))
# P6 verdict spelling variants count as shortcuts
for v in ("Shortcut", "SHORTCUT (superseded)", "wrong way"):
    reg = [J("X", method_verdict=v), J("X-2", method_verdict="shortcut"),
           J("X-3", status="held")]
    print("P6 verdict", repr(v), "capped:", sorted(rc.capped_chains(reg)))
# P7 decision dict removed_cause whitespace-padded short text: not a decision
entry = J("X-3", status="scheduled",
          redesign_decision={"removed_cause": "   short   "})
print("P7 padded-short removed_cause register refused:",
      bool(rc.new_redo_problems(base_reg, base_reg + [entry])))
entry = J("X-3", status="scheduled",
          redesign_decision={"removed_cause": "the hand-listed spelling cause"})
print("P7 real removed_cause register allowed:",
      not rc.new_redo_problems(base_reg, base_reg + [entry]))
