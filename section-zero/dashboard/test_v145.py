# planted: intentional gates apart, UPDF score bar, stale-claimed ghost, strategy current
import pathlib
D=pathlib.Path(__file__).parent
c=(D/"collect.py").read_text(); u=(D/"unit_pipeline.py").read_text()
assert "VERSION = 145" in c and "gates_intentional_parked" in c and "_intentional" in c
assert "FINAL-RUN" in c.split("def _gate_red_why")[1].split("def ")[0]
assert "stale_claimed" in c and "current_pending_review" in c and "face_label" in c
assert 'updf["score"]' in u and 'updf["row_pct"]' in u
# score parse planted cases
import re
def score(chip):
    m=re.search(r"score\s*(\d+(?:\.\d+)?)",chip) or re.search(r"PDF v\S+ (\d+(?:\.\d+)?)%?",chip)
    s=float(m.group(1)) if m else None
    cap=re.search(r"cap(?:ped)?\s*(\d+)",chip)
    return min(s,float(cap.group(1))) if s is not None and cap else s
assert score("PDF v7 85.0 (pdfscore)")==85.0
assert score("PDF v6e 88.55 capped79")==79.0
assert score("PDF v2 score66 cap79")==66.0
assert score("PDF v5 100% APPROVED")==100.0
print("test_v145 PASS")
