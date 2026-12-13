# v91 planted: tombstone dirs, body-claim ghost, sign notes, staged staleness
import json,pathlib,re
D=pathlib.Path(__file__).parent; s=(D/"collect.py").read_text(); assert "VERSION = 91" in s
snap=json.loads((D/"snapshot.json").read_text())
tr=snap["tree"]; assert tr["context_units"]==len(tr["groups"])==tr["beat_units_total"], (tr["context_units"],len(tr["groups"]))
assert str(tr["context_units"]) in tr["units_note"]
for r in snap["swarms"]["running_now"]:
    if r.get("claimed_at") and r.get("fm_updated") and r["claimed_at"]>r["fm_updated"]:
        assert r["since"]==r["claimed_at"][11:16], r
wk=snap["workers"]; d=wk["agents_delta_vs_running"]
assert ("more agents than claimed" in wk["agents_note"])==(d>0), wk["agents_note"]
bt=snap["beats"]; assert bt["credited_gap"]==bt["scorer"]-bt["credited"]
assert ("exceeds scorer" in bt["headline_note"])==(bt["credited_gap"]<0), bt["headline_note"]
fp=snap["film_pipeline"]; assert "staged_age_min" in fp and "staged_stale" in fp
assert fp["staged_stale"]==(fp["staged_age_min"]>30 or (fp.get("staged_head") and fp.get("staging_head") and not str(fp["staging_head"]).startswith(str(fp["staged_head"])) and not str(fp["staged_head"]).startswith(str(fp["staging_head"]))))
q=snap["quality"]; assert "stats_changed_live" in q
# planted bad cases
assert max(["2026-12-12 08:50","2026-12-12 23:12"])=="2026-12-12 23:12"
print("test_v91 ok")
