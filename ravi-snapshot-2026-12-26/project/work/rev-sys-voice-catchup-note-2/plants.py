"""Reviewer unseen-shape plants for REV-SYS-VOICE-CATCHUP-NOTE-2."""
import copy, os, sys
OPS = os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import drift_check as D
OUTAGE = {"id": "V-0855", "start": "2026-12-26T08:55:00-05:00",
          "end": "2026-12-26T09:16:00-05:00", "disclosed": True,
          "catchup": {"t": "2026-12-26T09:18:00-05:00",
                      "path": "~/workspace/your_files/voice/ravi-2026-12-26-0917-catchup.mp3",
                      "covers_start": "2026-12-26T08:55:00-05:00",
                      "covers_end": "2026-12-26T09:16:00-05:00"}}
def run(outages, t="2026-12-26T08:58:00-05:00"):
    return D.r_voice({"chat": [{"role": "assistant", "kind": "message", "t": t,
                                "text": "text only reply"}], "voice_outages": outages})
def variant(field, value):
    o = copy.deepcopy(OUTAGE)
    if field.startswith("catchup."): o["catchup"][field.split(".",1)[1]] = value
    else: o[field] = value
    return {"items": [o]}
cases = []
for name, outages, want in [
    ("start '1e400' exponent string", variant("start", "1e400"), 2),
    ("start '+1798293300' signed epoch string", variant("start", "+1798293300"), 2),
    ("start list time", variant("start", [1798293300]), 2),
    ("catchup.t dict time", variant("catchup.t", {"epoch": 1798294680}), 2),
    ("end False bool", variant("end", False), 2),
    ("covers_end 'Infinity' string", variant("catchup.covers_end", "Infinity"), 2),
]:
    try:
        got = run(outages); ok = len(got) == want
        print(f"{'PASS' if ok else 'FAIL'} {name}: findings={len(got)} want={want} [{got[0]['evidence'][:80]}]")
    except Exception as e:
        ok = False; print(f"FAIL {name}: RAISED {type(e).__name__}: {e}")
    cases.append(ok)
# huge-int chat times: rule must not die; reply still fires
for name, t in [("reply t huge-int", 10**400), ("reply t inf", float("inf"))]:
    try:
        got = run({"items": [OUTAGE]}, t=t); ok = len(got) == 1
        print(f"{'PASS' if ok else 'FAIL'} {name}: findings={len(got)} want=1")
    except Exception as e:
        ok = False; print(f"FAIL {name}: RAISED {type(e).__name__}: {e}")
    cases.append(ok)
print(f"PLANTS {'PASS' if all(cases) else 'FAIL'} {sum(cases)}/{len(cases)}")
sys.exit(0 if all(cases) else 1)
