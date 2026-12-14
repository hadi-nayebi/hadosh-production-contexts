# planted: gate named at <=60m, approved PDFs only, REF stale no bar, review universe label
import pathlib, re
D=pathlib.Path(__file__).parent
c=(D/"collect.py").read_text(); u=(D/"unit_pipeline.py").read_text()
assert "VERSION = 146" in c
gate=c.split("def _gate_red_why")[1].split("\ndef ")[0]
assert "unchanged_min<=60" not in gate and "if not blocking: return ''" in gate
assert "approved_units/*.pdf" in c and "approved_units_count" in c
assert "ref_pct_stale" in u and 'ref["pct"] = None' in u
assert "rows_defs universe, not pending_review alone" in c
assert "minutes=15" in c and "min_ago1438" in c
print("test_v146 PASS")
