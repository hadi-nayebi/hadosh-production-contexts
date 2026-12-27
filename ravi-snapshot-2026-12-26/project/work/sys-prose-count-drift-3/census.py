"""Live census for SYS-PROSE-COUNT-DRIFT-3.
Run from PROJ: python3 work/sys-prose-count-drift-3/census.py
Universe: every job in jobs.json carrying prose_count_evidence;
judged by recorded shape, shape-None named unjudged."""
import collections, json, os, sys
OPS = os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import jobsdb
d = json.load(open(os.path.join(OPS, "jobs.json")))
recs = [j for j in d["jobs"] if "prose_count_evidence" in j]
shapes = collections.Counter(
    jobsdb._prose_record_shape(j["prose_count_evidence"])
    for j in recs)
judged = shapes["files"] + shapes["none"]
print("source_count", len(recs))
print("judged_count", judged)
print("named_unjudged_count", shapes[None])
print("record shapes", dict(shapes))
invalid = [j["id"] for j in recs
           if jobsdb.prose_count_record_problems(
               j["prose_count_evidence"])]
print("records invalid", len(invalid), invalid)
