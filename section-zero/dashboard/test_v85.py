import json,pathlib,sys
D=pathlib.Path(__file__).parent; s=json.loads((D/"snapshot.json").read_text())
assert s["collector_version"]>=85
# planted: stamp_behind must equal owed, never id-lag
assert s["lessons"]["stamp_behind"]==s["lessons"]["dashboard_missing_count"], s["lessons"]
assert "stamp_lag_ids" in s["lessons"]
# trajectories never bare error when last-good exists
tj=s["trajectories"]; assert "dir" in tj or "stale" in tj, tj
if s["workers"]["running"] is None: assert s["workers"]["running_note"], s["workers"]
assert "takeover" in s["noema_effect"]["verdict"]
assert s["film_pipeline"]["plan_ready_no_build_row_note"]
print("test_v85 ok", s["generated_hm"], "traj_stale", tj.get("stale"), "stamp_behind", s["lessons"]["stamp_behind"])
