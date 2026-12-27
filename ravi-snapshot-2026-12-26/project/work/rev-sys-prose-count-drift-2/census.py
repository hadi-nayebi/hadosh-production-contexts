"""Live census for REV-SYS-PROSE-COUNT-DRIFT-2 spelling evidence.
Run from PROJ: python3 work/rev-sys-prose-count-drift-2/census.py
Claimed set: record shapes {files, claim none} on build/research
jobs; count_outside = prose records on other types or other
shapes, plus self-binding logs live."""
import json, os, sys
OPS = os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import jobsdb
d = json.load(open(os.path.join(OPS, "jobs.json")))
recs = [j for j in d["jobs"] if "prose_count_evidence" in j]
outside = []
for j in recs:
    rec = j["prose_count_evidence"]
    shape = ("files" if isinstance(rec, dict) and "files" in rec
             else "none" if isinstance(rec, dict)
             and str(rec.get("claim", "")).strip() == "none"
             else "other")
    gated = jobsdb._is_build_or_research(j)
    print(j["id"], j.get("type"), j.get("status"), shape,
          "gated" if gated else "NOT-GATED")
    if shape == "other" or not gated:
        outside.append(j["id"])
    if shape == "files":
        ids = jobsdb._prose_entry_identities(rec)
        for e in rec["files"]:
            for lg in e.get("logs", []):
                lp = jobsdb._log_path({"log": lg, "cwd": e.get("cwd")})
                if jobsdb._file_identity(lp) in ids:
                    outside.append(j["id"] + ":self-log")
print("jobs with prose record", len(recs))
print("count_outside", len(outside), outside)
