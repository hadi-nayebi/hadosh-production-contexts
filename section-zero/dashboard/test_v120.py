# planted: dead rows in stage denominator + traj lag semantics
from unit_pipeline import _stage
c=_stage([("UPDF-MATCH-U12","duplicate"),("UPDF-MATCH-U12V1","done")])
assert c["stage"]=="done" and c["pct"]==100 and c["total"]==1 and c["excluded_dead"]==1, c
c=_stage([("A","superseded")]); assert c["pct"] is None and c["total"]==0 and c["stage"]=="superseded", c
c=_stage([(str(i),"done") for i in range(26)]); assert c["rows_total"]==26 and c["rows_shown"]==6
src=open("collect.py").read(); assert int(__import__("re").search(r"VERSION = (\d+)",src).group(1))>=120 and "lag_vs_all_files" in src and "universe_delta" in src and "job_rows_running_ids" in src
assert "_r.get('job') or _r.get('row')" in src
print("test_v120 PASS")
