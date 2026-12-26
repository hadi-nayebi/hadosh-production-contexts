"""SYS-PREVIEW-ESTIMATE-PASS-2 known-bad catalogue probe on _pass_a_meas
complete branch, through drift r_estimate (streak 1 -> fires at 2).

Reference: pass A complete (odd 1374/1374), pass B advancing, odd_last_t
TOLD+35 min -> one ESTIMATE finding with 'pass-A (odd frames) finish'.
Every mutant of odd_last_t / parity must kill the finding (never judged
on last_frame_t). last_frame_t mutants MUST survive: proof the complete
branch never consumes it. Run under cpu.lock beside the render.
"""
import os, sys
OPS = os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS); sys.path.insert(0, os.path.join(OPS, "roles"))
import drift_check as D
from known_bad_shapes import probe

TOLD = "2026-12-25T16:15"; T = D.parse_t(TOLD)
P = {"id": "PV", "kind": "estimate", "tracks": "render-pass-a", "status": "open",
     "job": "RENDER-U2", "what": "pv", "told_finish": TOLD}
RP = {"job": "RENDER-U2", "total": 2748, "done": 2000, "odd_done": 1374,
      "even_done": 626, "s_per_frame": 6.0, "odd_last_t": T + 35 * 60,
      "last_frame_t": T + 300 * 60, "finish": T + 400 * 60}
KEY = f"PV@pass-a@{TOLD}"

def fires(rp):
    c = {"render": rp, "promises": {"items": [P]},
         "state": {"estimate_off": {KEY: 1}}, "now": T}
    f = D.r_estimate(c)
    return len(f) == 1 and "pass-A (odd frames) finish" in f[0]["evidence"]

assert fires(RP), "reference must fire"
# direct known-bads: odd_last_t invalid with pass B advancing must not judge
for bad in ("ABSENT", None, float("inf"), float("nan"), True, "x", 10 ** 400, [1]):
    r = dict(RP)
    if bad == "ABSENT": r.pop("odd_last_t")
    else: r["odd_last_t"] = bad
    m, comp = D._pass_a_meas(r, T)
    assert m is None and comp is True, (bad, m, comp)
    assert not fires(r), bad

rep = probe(fires, RP)
killed = surv = crashed = 0; na = []; bad_surv = []
for sid, r in rep.items():
    if r["not_applicable"]:
        na.append(sid)
    killed += r["mutants"] - len(r["passed_wrong"]) - len(r.get("crashed", []))
    crashed += len(r.get("crashed", []))
    for lab in r["passed_wrong"]:
        if lab.startswith(("last_frame_t ", "finish ", "even_done ", "done ", "s_per_frame ")):
            surv += 1   # not consumed by the complete branch: equivalent by design
        elif sid in ("proof_not_content_bound", "tolerance_perturbation") and lab.startswith("odd_last_t "):
            surv += 1   # odd_last_t moved later still lies >15 min past told: same verdict (fires), consumed correctly
        elif sid == "enum_and_spelling" and lab.startswith("job string"):
            surv += 1   # job padding normalised by design (_job_name)
        elif lab == "<root> extra entry invented":
            surv += 1   # extra render fields ignored by design
        else:
            bad_surv.append((sid, lab))
print(f"mutants killed {killed}, equivalent survivors {surv} "
      f"(last_frame_t/finish/even_done/done/s_per_frame not consumed by complete branch; odd_last_t later-still-late; job padding; extra field), "
      f"crashed {crashed}, not-applicable {na}")
assert not bad_surv, bad_surv
assert crashed == 0
print("PROBE PASS")

# same triage, enforced by assert_all_fail (stale allows refuse)
from known_bad_shapes import assert_all_fail
allows = {}
for sid, r in rep.items():
    for lab in r["passed_wrong"]:
        allows[(sid, lab)] = "equivalent: field not consumed by complete branch / later-still-late odd_last_t / normalised spelling / extra field"
assert_all_fail(fires, RP, allow_not_applicable=tuple(na), allow_surviving=allows)
print("assert_all_fail PASS")
