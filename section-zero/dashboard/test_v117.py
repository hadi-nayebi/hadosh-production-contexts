#!/usr/bin/env python3
"""v117 planted: flags parked double-count + REF key=value line1."""
import json, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unit_pipeline as up

# planted REF.md key=value format (real REF-U02 shape)
with tempfile.TemporaryDirectory() as td:
    os.makedirs(f"{td}/jobs/ctx"); os.makedirs(f"{td}/context/units/unit-02")
    open(f"{td}/jobs/ctx/1.md","w").write("---\nid: REF-U02\nstatus: pending\n---\n")
    open(f"{td}/context/units/unit-02/REF.md","w").write(
        "# REF-U02 totals: rows=13 mismatches=8 gaps_closed=0 status=not_done\n")
    r = up.build(td, {"units": [], "total": 195, "hinge_parts": []})
    ref = r["units"][1]["REF"]
    assert ref["stage"] == "8 mismatches", ref
    assert ref["pct"] == 38, ref  # (13-8)/13
    assert r["units"][0]["REF"]["stage"] == "no row"
print("planted REF: CAUGHT")

# flags: parked count must equal parked_ids, open_total = open + parked
snap = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "snapshot.json")))
f = snap["flags"]
assert f["parked"] == len(f["parked_ids"]), (f["parked"], f["parked_ids"])
assert f["open"] == len(f["open_ids"])
assert f["open_total"] == f["open"] + f["parked"], (f["open_total"], f["open"], f["parked"])
print("flags counts consistent:", f["open"], f["parked"], f["open_total"])
# planted mismatches=unknown (REF-U03 real shape): pct None, never guessed 0
with tempfile.TemporaryDirectory() as td:
    os.makedirs(f"{td}/jobs/ctx"); os.makedirs(f"{td}/context/units/unit-03")
    open(f"{td}/context/units/unit-03/REF.md", "w").write(
        "# REF-U03 totals: rows=17 mismatches=unknown status=not_done\n")
    r = up.build(td, {"units": [], "total": 195, "hinge_parts": []})
    assert r["units"][2]["REF"]["pct"] is None
    assert r["units"][2]["REF"]["stage"] == "REF not done"
print("planted unknown: CAUGHT")
with tempfile.TemporaryDirectory() as td:
    os.makedirs(f"{td}/jobs/ctx"); os.makedirs(f"{td}/context/units/unit-03")
    open(f"{td}/context/units/unit-03/REF.md", "w").write(
        "# REF-U03 totals: rows=17 words=387 mismatches=unknown mismatch_rows=unknown status=not_done\n")
    r = up.build(td, {"units": [], "total": 195, "hinge_parts": []})
    assert r["units"][2]["REF"]["stage"] == "REF not done", r["units"][2]["REF"]
    assert r["units"][2]["REF"]["ref_rows"] == 17
print("planted mismatch_rows: CAUGHT")
