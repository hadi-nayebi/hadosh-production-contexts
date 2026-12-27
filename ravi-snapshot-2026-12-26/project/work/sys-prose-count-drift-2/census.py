"""Live census for SYS-PROSE-COUNT-DRIFT-2 named limits.
Run from OPS: python3 ~/workspace/projects/section-zero-blender/work/sys-prose-count-drift-2/census.py
"""
import collections, json, os, sys
OPS = os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import jobsdb
d = json.load(open(os.path.join(OPS, "jobs.json")))
recs = [j for j in d["jobs"] if "prose_count_evidence" in j]
kinds = collections.Counter(
    "files" if isinstance(j["prose_count_evidence"], dict)
    and "files" in j["prose_count_evidence"] else "none/other"
    for j in recs)
print("jobs with prose record", len(recs))
print("record kinds", dict(kinds))
invalid = [j["id"] for j in recs
           if jobsdb.prose_count_record_problems(
               j["prose_count_evidence"])]
print("records invalid under the fixed gate", len(invalid), invalid)
selflog = []
for j in recs:
    rec = j["prose_count_evidence"]
    if not isinstance(rec, dict):
        continue
    ids = jobsdb._prose_entry_identities(rec)
    for e in rec.get("files") or []:
        if not isinstance(e, dict):
            continue
        for log in e.get("logs") or []:
            lp = jobsdb._log_path({"log": log, "cwd": e.get("cwd")})
            if jobsdb._file_identity(lp) in ids:
                selflog.append((j["id"], log))
print("live self-binding logs", len(selflog), selflog)
