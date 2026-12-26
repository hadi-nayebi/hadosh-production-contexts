import os, sys
OPS = os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import drift_check as D
from known_bad_shapes import probe, assert_all_fail

BASE = {"id": "E1", "kind": "estimate", "tracks": "render", "status": "open",
        "job": "RENDER-U2", "what": "U2 render", "told_finish": "2026-12-25T04:55"}
check = lambda p: D._estimate_judged(p, "RENDER-U2")

# Equivalent survivors, triaged by label pattern (anything else raises):
# id/what are labels eligibility never reads; told_finish validity is
# judged in r_estimate (named finding, test_drift table), not eligibility;
# case/padding spellings of kind/tracks/status/job are normalised by
# design (test_drift table); extra promise fields are ignored by design.
def reason(label):
    if label.startswith(("id ", "id key", "what ", "what key")):
        return "label field; eligibility does not read it"
    if label.startswith("told_finish"):
        return "eligibility does not read told_finish; r_estimate names an unparseable told_finish"
    if any(label.startswith(f + " string") for f in ("kind", "tracks", "status", "job")):
        return "case/padding spelling normalised by design (test_drift enumeration)"
    if label == "<root> extra entry invented":
        return "extra promise fields ignored by design"
    raise AssertionError(f"untriaged survivor: {label}")

rep = probe(check, BASE)
allows, na = {}, []
for sid, r in rep.items():
    if r["not_applicable"]:
        na.append(sid)
    for lab in r["passed_wrong"]:
        allows[(sid, lab)] = reason(lab)
    assert not r["crashed"], (sid, r["crashed_detail"])
out = assert_all_fail(check, BASE, allow_surviving=allows, allow_not_applicable=na)
tot = sum(r["mutants"] for r in out.values())
print(f"catalogue PASS: {tot} mutants, {tot - len(allows)} killed, "
      f"{len(allows)} equivalent survivors allowed by name, "
      f"{len(na)} not-applicable shapes: {sorted(na)}")
