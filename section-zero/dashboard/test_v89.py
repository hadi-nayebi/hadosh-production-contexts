# v89: exact gap + named not-active + workers/rows delta + 1dp pct + credited gap
import json,pathlib
D=pathlib.Path(__file__).parent
s=(D/"collect.py").read_text(); assert "VERSION = 89" in s
snap=json.loads((D/"snapshot.json").read_text())
fp=snap["film_pipeline"]; assert abs(fp["runtime_gap_s"]-(fp["staged_seconds"]-fp["live_seconds"]))<0.11, fp.get("runtime_gap_s")
assert fp["runtime_gap"] in fp["red_why"]
og=snap["origins"]; assert og["active_count"]+len(og["not_active"])==og["total_count"]==len(og["rows"])
assert all(x["origin"] in og["headline_note"] for x in og["not_active"])
wk=snap["workers"]; assert wk["workers_vs_rows_delta"]==wk["running"]-wk["job_rows_running"]
q=snap["quality"]; assert q["reviewed_pct"]==round(100*q["reviewed"]/q["rows"],1)
assert q["pending_review"]==0 or q["reviewed_pct"]<100
bt=snap["beats"]; assert bt["credited_gap"]==bt["scorer"]-bt["credited"]
# planted bad case: rounded subtraction must differ-check
assert round(797.3-278.9,1)==518.4
assert ("no claimed worker" in wk["workers_vs_rows_note"]) == (wk["workers_vs_rows_delta"]<0)
print("test_v89 ok")
