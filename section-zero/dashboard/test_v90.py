# v90: film_pipeline notes must carry beats_total, never hardcoded 124
import json,pathlib
D=pathlib.Path(__file__).parent
s=(D/"collect.py").read_text(); assert "VERSION = 90" in s
assert "of 124 only" not in s and "the 124 beat ids" not in s  # planted-bad literals refused
snap=json.loads((D/"snapshot.json").read_text())
fp=snap["film_pipeline"]; t=str(fp["beats_total"])
assert t in fp["counts_note"] and t in fp["build_done_not_landed_ids_note"], (t,fp["counts_note"])
print("test_v90 ok beats_total",t)
