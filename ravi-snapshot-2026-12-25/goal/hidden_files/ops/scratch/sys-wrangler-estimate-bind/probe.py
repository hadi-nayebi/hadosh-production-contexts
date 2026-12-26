import json, os, sys
OPS = os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS); sys.path.insert(0, os.path.join(OPS, "roles"))
import drift_check, render_wrangler
from known_bad_shapes import probe, assert_all_fail

T0 = 1_798_180_000.0
TOLD = drift_check.parse_t("2026-12-25T04:55")
RP = {"done": 300, "total": 1356, "s_per_frame": 8.5, "last_frame_t": T0 - 20,
      "finish": TOLD + 25 * 60, "unit": "U1", "job": "RENDER-U1"}
REG = {"focus": {"allowed_units": ["U1"]}, "jobs": []}
BASE = {"id": "E1", "kind": "estimate", "tracks": "render", "status": "open",
        "job": "RENDER-U1", "what": "U1 render", "told_finish": "2026-12-25T04:55"}

def check(p):
    """True iff the estimate is drift-judged (active drift key on poll 2)."""
    a1, u1 = render_wrangler.evaluate(T0, True, RP, REG, {"items": [p]}, {})
    a2, _ = render_wrangler.evaluate(T0, True, RP, REG, {"items": [p]}, u1)
    return any(k.startswith("drift:") for k in a2)

def reason(label):
    if label.startswith(("id ", "id key", "what ", "what key")):
        return "label field; drift key text changes, judgement does not"
    if label.startswith("told_finish string"):
        return "padded/case ISO spelling parses to the same told time (parse_t strips)"
    if any(label.startswith(f + " string") for f in ("kind", "tracks", "status", "job")):
        return "case/padding spelling normalised by design (test_roles enumeration)"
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

# Old code (before copy) vs new on the known-bads: done + other-job.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib.util
spec = importlib.util.spec_from_file_location(
    "wrangler_before", os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                    "render_wrangler.before.py"))
old = importlib.util.module_from_spec(spec); spec.loader.exec_module(old)
for name, p in [("done E-0155 shape", dict(BASE, status="done")),
                ("other job", dict(BASE, job="RENDER-U2")),
                ("open bound reference", dict(BASE))]:
    def keys(mod):
        a1, u1 = mod.evaluate(T0, True, RP, REG, {"items": [p]}, {})
        a2, _ = mod.evaluate(T0, True, RP, REG, {"items": [p]}, u1)
        return sorted(a2)
    print(name, "old:", keys(old), "new:", keys(render_wrangler))

# Live: E-0155 silent against the live promises + a far-off Unit 2 finish.
promises = json.load(open(os.path.join(OPS, "promises.json")))
rp_live = dict(RP, unit="U2", job="RENDER-U2", done=600, total=2748,
               finish=drift_check.parse_t("2026-12-25T18:00"))
a1, u1 = render_wrangler.evaluate(T0, True, rp_live, REG, promises, {})
a2, _ = render_wrangler.evaluate(T0, True, rp_live, REG, promises, u1)
print("live active keys:", sorted(a2))
assert not any("E-0155" in k for k in a2), a2
print("live E-0155 silent: PASS")
