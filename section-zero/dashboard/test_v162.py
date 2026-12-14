import importlib.util,pathlib
D=pathlib.Path(__file__).parent
spec=importlib.util.spec_from_file_location("collect",D/"collect.py"); c=importlib.util.module_from_spec(spec); spec.loader.exec_module(c)
rep="staged window shorter than take; promotion would truncate speech B043/B046/B047"
# planted 1: gap matches row52433 report -> reason named, not bare shrink
s=c._staged_shorter_label(-7.278355, False, rep)
assert "skeleton" in s and "B043/B046/B047" in s and "curated migration" in s, s
# planted 2: gap moved (migration landed) -> generic, no stale truncation claim
s2=c._staged_shorter_label(-2.0, False, rep)
assert s2=="promotion would shrink the film", s2
# planted 3: stale read wins over report
assert "STALE" in c._staged_shorter_label(-7.278355, True, rep)
# planted 4: no report -> generic
assert c._staged_shorter_label(-7.278355, False, "")=="promotion would shrink the film"
src=(D/"collect.py").read_text()
assert "blocks today (AUDIO-BASE-100)" not in src
assert "pending-review {_pend} now (different count)" in src
import json; ue=json.loads((D/"unit_events.json").read_text())
assert "next unit 7" not in ue["unit-05"]["pdf"] and "Unit 6" in ue["unit-05"]["pdf"]
print("test_v162 PASS")
