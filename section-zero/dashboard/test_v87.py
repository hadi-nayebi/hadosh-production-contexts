import json,pathlib
D=pathlib.Path(__file__).parent; s=json.loads((D/"snapshot.json").read_text())
assert s["collector_version"]>=87
# planted bad case: FLAGS status containing ' | ; moved ...' must not drop the row
line="| dash-flag-x | HQ | 19:44 | what | check by 20:44 | parked (Ravi) | ; moved 21:33 parked Ravi |"
cs=[x.strip() for x in line.strip().strip('|').split('|',5)]
assert len(cs)==6 and 'moved 21:33' in cs[5], cs
f=s["flags"]; ids=[r["id"] for r in f["rows"]]
assert f["dropped_rows"]==[], f["dropped_rows"]
assert "dash-flag-20261212-1944-3" in ids, "parked promotion row dropped again"
assert f["parked"]>=1 and f["open_total"]==f["open"]+f["parked"], (f["open"],f["parked"],f["open_total"])
pr=s["trajectories"]["dir"]["plan_ready"]
assert pr["film_now"]==s["film_pipeline"]["plan_ready"] and pr["lag_vs_film"]==pr["film_now"]-pr["now"], pr
assert s["activity"]["h24"]["durations_scope"]
rows={r["group"]:r for r in s["stretch"]["rows"]}
assert rows["B001-005"]["live_known"] is True
if s["film_pipeline"]["live_frags_read"]!="8/8":
    assert rows["B021-025"]["live_known"] is False, rows["B021-025"]
assert "include list" in s["live"]["fragments_note"]
print("test_v87 ok",s["generated_hm"],"flags open/parked/closed",f["open"],f["parked"],f["closed"],"plan_ready lag",pr["lag_vs_film"])
# (appended asserts run after the print above in file order is fine)
assert all(r["state"]=="closed" for r in f["rows"] if r["id"]=="dash-flag-20261212-1452-1")
bs=s["noema_effect"]["branch_sync"]
if bs.get("fail_reason"): assert "FAILED" in s["noema_effect"]["verdict"] and bs["pulled"] is not None, bs
print("test_v87b ok flags open",f["open"],"branch_sync",bs)
