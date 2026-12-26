import os, sys
OPS = os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import drift_check as D
from known_bad_shapes import probe, assert_all_fail

# Check under catalogue: a told_finish value is accepted only as a finite,
# positive, pre-2100 epoch (numeric) or a parseable ISO string. Base is a
# live-shape epoch float; every mutant must be refused (None), never crash.
BASE = D.parse_t("2026-12-25T16:15")
check = lambda v: D._told_epoch(v) is not None

rep = probe(check, BASE)
allows, na = {}, []
for sid, r in rep.items():
    if r["not_applicable"]:
        na.append(sid)
    for lab in r["passed_wrong"]:
        assert sid == "tolerance_perturbation", (sid, lab)
        allows[(sid, lab)] = ("perturbed epoch x(1+0.0005)/x(1+0.004) is still a "
                              "finite pre-2100 epoch; acceptance is correct, "
                              "drift size is judged in r_estimate")
    assert not r["crashed"], (sid, r["crashed_detail"])
print("survivors:", sorted(allows))
print("not_applicable:", sorted(na))
out = assert_all_fail(check, BASE, allow_surviving=allows,
                      allow_not_applicable=na)
tot = sum(r["mutants"] for r in out.values())
print(f"catalogue PASS: {tot} mutants, {tot - len(allows)} killed, "
      f"{len(allows)} equivalent survivors allowed by name, "
      f"{len(na)} not-applicable shapes: {sorted(na)}")
