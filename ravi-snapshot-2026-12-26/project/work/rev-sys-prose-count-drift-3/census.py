"""Reviewer census: live prose_count_evidence record shapes.
Run from PROJ: python3 work/rev-sys-prose-count-drift-3/census.py
Claimed enumeration: recorded shape files / none (padded none
included); count_outside = records with no recorded strength.
"""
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
types = collections.Counter(str(j.get("type")) for j in recs)
claim_spellings = collections.Counter(
    repr(j["prose_count_evidence"].get("claim"))
    for j in recs if isinstance(j["prose_count_evidence"], dict))
print("source_count", len(recs))
print("record shapes", dict(shapes))
print("carrier types", dict(types))
print("claim spellings", dict(claim_spellings))
print("count_outside", shapes[None])
invalid = [j["id"] for j in recs
           if jobsdb.prose_count_record_problems(
               j["prose_count_evidence"])]
print("records invalid", len(invalid), invalid)
