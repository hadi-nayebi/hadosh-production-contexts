# v93 planted: workers-vs-rows scope split
import json,pathlib
D=pathlib.Path(__file__).parent; s=(D/"collect.py").read_text(); assert "VERSION = 93" in s
snap=json.loads((D/"snapshot.json").read_text()); wk=snap["workers"]
assert sum(wk["job_rows_by_swarm"].values())==wk["job_rows_running"], wk
assert "dispatcher slots only" in wk["job_rows_scope_note"]
print("test_v93 ok")
