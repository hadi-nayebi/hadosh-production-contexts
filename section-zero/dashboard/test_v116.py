# v116 planted/real: PIPELINE v2 tile reads rows + REF.md line1, parked apart, no-row never 0%
import importlib.util, os, tempfile, json
spec = importlib.util.spec_from_file_location(
    "unit_pipeline", os.path.join(os.path.dirname(__file__), "unit_pipeline.py"))
up = importlib.util.module_from_spec(spec); spec.loader.exec_module(up)

with tempfile.TemporaryDirectory() as d:
    os.makedirs(os.path.join(d, "jobs", "ctx"))
    os.makedirs(os.path.join(d, "context", "units", "unit-02"))
    def row(name, jid, status, extra=""):
        open(os.path.join(d, "jobs", "ctx", name), "w").write(
            "---\nid: %s\nstatus: %s\n%s---\nbody\n" % (jid, status, extra))
    row("1.md", "REF-U02", "done")
    row("2.md", "TX-U02-LOCK", "running")
    row("3.md", "ASSET-U02-X", "done"); row("4.md", "ASSET-U02-Y", "pending")
    row("5.md", "UPDF-APPLY-U02-1", "pending")
    row("6.md", "OBSERVE-OLD", "parked", "parked_reason: PIPELINE_V2\n")
    row("7.md", "REF-U99", "done")  # planted: out-of-range unit must not appear
    open(os.path.join(d, "context", "units", "unit-02", "REF.md"), "w").write(
        "REF Unit 2 · lines 13 · ok 10 · missing 3 · mismatch 0 · built 07:30 EST\n")
    beats = {"total": 195, "hinge_parts": ["B021s1", "B036s1"],
             "units": [{"n": 2, "label": "Unit 2", "title": "t", "state": "locked",
                        "beats": ["B009"] * 12, "chips": ["locked", "PDF v3 94.25"]}]}
    m = up.build(d, beats)
    assert m["units_total"] == 14 and len(m["units"]) == 14
    assert m["transcript_lines_total"] == 197 and m["parked_pipeline_v2"] == 1
    u2 = m["units"][1]
    assert u2["REF"]["pct"] == 77 and "10/13" in u2["REF"]["stage"], u2["REF"]
    assert u2["SKEL-U"]["stage"] == "running"
    assert u2["ASSET"]["pct"] == 50 and u2["APPLY"]["pct"] == 0
    assert u2["UPDF"]["stage"] == "PDF v3 94.25"  # chip, no MATCH row yet
    assert m["units"][0]["REF"]["stage"] == "no row" and m["units"][0]["REF"]["pct"] is None

# real tree
P = os.path.expanduser("~/workspace/section-zero/polish/plans")
snap = json.load(open(os.path.join(os.path.dirname(__file__), "snapshot.json")))
m = up.build(P, snap["beats"])
assert len(m["units"]) == 14 and m["beats_total"] == 195, m["beats_total"]
assert sum(u["beats"] or 0 for u in m["units"]) == 195
assert m["parked_pipeline_v2"] >= 100, m["parked_pipeline_v2"]
assert all(u["REF"]["total"] == 1 for u in m["units"]), [u["REF"] for u in m["units"]]
print("test_v116 PASS: planted REF 10/13=77%%, parked apart, no-row null pct; real 14 units, beats195, parked=%d, REF rows 14/14"
      % m["parked_pipeline_v2"])
for u in m["units"]:
    print(u["unit"], u["beats"], {k: (u[k]["stage"], u[k]["pct"]) for k in ("REF", "SKEL-U", "UPDF", "ASSET", "APPLY")})
