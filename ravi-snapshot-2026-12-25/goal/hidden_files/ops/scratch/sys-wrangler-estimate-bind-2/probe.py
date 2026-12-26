"""SYS-WRANGLER-ESTIMATE-BIND-2 self-probe: known-bad catalogue on the
streak+container check, old-vs-new on the reviewer's known-bads, live
E-0155 silent. Run under cpu.lock beside the render."""
import importlib.util, json, os, sys
OPS = os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS); sys.path.insert(0, os.path.join(OPS, "roles"))
import drift_check, render_wrangler
from known_bad_shapes import probe, assert_all_fail

T0 = 1_798_180_000.0
TOLD = drift_check.parse_t("2026-12-25T04:55")
RP = {"done": 300, "total": 1356, "s_per_frame": 8.5, "last_frame_t": T0 - 20,
      "finish": TOLD + 25 * 60, "unit": "U1", "job": "RENDER-U1"}
REG = {"focus": {"allowed_units": ["U1"]}, "jobs": []}
KEY = "drift:E1@2026-12-25T04:55"
BASE = {"promises": {"items": [{"id": "E1", "kind": "estimate", "tracks": "render",
                                "status": "open", "job": "RENDER-U1", "what": "U1 render",
                                "told_finish": "2026-12-25T04:55"}]},
        "state": {"drift_streak": {KEY: 1}}}

def check(x):
    """True iff prev streak 1 is honoured exactly: wake now, streak 2.
    Any mutant of container/entry/streak that resets, bypasses or
    mis-judges reads False; a crash is a catalogue failure."""
    if not isinstance(x, dict):
        return False
    a, u = render_wrangler.evaluate(T0, True, RP, REG, x.get("promises"), x.get("state"))
    return (any(k.startswith("drift:") for k in a)
            and not any(k.startswith("estimate:") for k in a)
            and list(u["drift_streak"].values()) == [2])

def reason(label):
    if "duplicate" in label:
        return "duplicate entry deduped by seen-key guard; one poll advances streak once (test_roles)"
    if any(t in label for t in ("id ", "id key", "what ", "what key", ".what", "what container")):
        return "label field; drift key text changes, judgement/streak do not"
    if "told_finish string" in label:
        return "padded/case ISO spelling parses to the same told time (parse_t strips)"
    if any(f + " string" in label for f in ("kind", "tracks", "status", "job")):
        return "case/padding spelling normalised by design (test_roles enumeration)"
    if label.endswith("extra entry invented"):
        return "extra fields ignored by design"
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

# Old code = current file with this round's edits reversed (asserted).
src = open(os.path.join(OPS, "roles", "render_wrangler.py")).read()
for new, old in [("0 <= prev <= 10 ** 6", "prev >= 0"),
                 ("if not isinstance(items, list):",
                  "if not isinstance(promises, dict) or (items is not None and not isinstance(items, list)):")]:
    assert src.count(new) >= 1, new
    src = src.replace(new, old)
before = os.path.join(os.path.dirname(os.path.abspath(__file__)), "render_wrangler.before.py")
open(before, "w").write(src)
spec = importlib.util.spec_from_file_location("wrangler_before2", before)
old_mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(old_mod)

EST = BASE["promises"]["items"][0]
for name, promises, state in [
        ("streak 10**9", {"items": [EST]}, {"drift_streak": {KEY: 10 ** 9}}),
        ("streak 10**5000", {"items": [EST]}, {"drift_streak": {KEY: 10 ** 5000}}),
        ("promises {}", {}, {}),
        ("items None", {"items": None}, {}),
        ("reference prev 1", {"items": [EST]}, {"drift_streak": {KEY: 1}})]:
    row = []
    for mod in (old_mod, render_wrangler):
        try:
            a, u = mod.evaluate(T0, True, RP, REG, promises, state)
            row.append((sorted(a), u["drift_streak"]))
        except Exception as e:  # noqa: BLE001 - the crash is the known-bad
            row.append(f"CRASH {type(e).__name__}")
    print(name, "old:", row[0], "new:", row[1])

# Live: E-0155 silent against live promises + far-off Unit 2 finish;
# live container {} named.
promises = json.load(open(os.path.join(OPS, "promises.json")))
rp_live = dict(RP, unit="U2", job="RENDER-U2", done=600, total=2748,
               finish=drift_check.parse_t("2026-12-25T18:00"))
a1, u1 = render_wrangler.evaluate(T0, True, rp_live, REG, promises, {})
a2, _ = render_wrangler.evaluate(T0, True, rp_live, REG, promises, u1)
print("live active keys:", sorted(a2))
assert not any("E-0155" in k for k in a2), a2
a, _ = render_wrangler.evaluate(T0, True, rp_live, REG, {}, {})
assert "estimate:promises.json" in a, a
print("live E-0155 silent + {} named: PASS")
