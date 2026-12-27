#!/usr/bin/env python3
"""Record census-bound gap baselines for the 9 firing keys
(SYS-ARCHIVE-GAP-DEC26D). count_at_fix is computed from the live
archive at the baseline instant, never typed. Run from OPS:
python3 ../../projects/section-zero-blender/work/sys-archive-gap-dec26d/apply_baselines.py
"""
import collections, datetime, json, os, sys

OPS = os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, os.path.join(OPS, "review-method"))
import archive_report as ar

GATE = ("judged_dimensions gate landed in jobsdb.py "
        "(SYS-ARCHIVE-GAP-DEC26D): a video research AUDIT entering "
        "code-done refuses by name unless every dimension judge() "
        "prints is judged or named unjudged with reason and "
        "consumer (probe-before accepted the neither-list plant, "
        "probe refused it by name; test_judged_dimensions.py ALL "
        "PASS, catalogue 109 mutants); worker_research audit "
        "checklist item (5) states the record where builders read "
        "it, judged same act")
EVIDENCE = {
    "audit judge printed dimension never judged":
        GATE + "; census 25 rows all lesson",
    "audit named limit unrecorded struct fields unnamed":
        GATE + "; checklist item (5): a named limit lists the "
        "unrecorded struct fields by name; census 7 rows all lesson",
    "audit named limit unrecorded fields unnamed":
        GATE + "; checklist item (5): unrecorded fields named, "
        "and the unjudged entry names dimension+reason+consumer; "
        "census 6 rows all lesson",
    "worker research census unseen spelling outside claimed set":
        "spelling_shape_evidence gate (SYS-UNSEEN-SPELLINGS-GAP-2) "
        "plus worker_research audit checklist item (3) unseen-"
        "spelling plant through classify()+judge(); 5 rows since "
        "the DEC26C baseline all lesson with live count_outside 0 "
        "or named-unjudged, re-baselined at the DEC26D code-done "
        "evidence change for the audit class; census 11 rows all "
        "lesson",
    "audit judge identity dimensions unjudged":
        GATE + "; checklist item (5): identity dimensions (users, "
        "duplicate names, sibling sets) are printed dimensions; "
        "census 4 rows all lesson",
    "audit judge identity dimensions printed never judged":
        GATE + "; census 3 rows all lesson",
    "audit judge missing key defaults clean":
        GATE + "; checklist item (5): a missing key never defaults "
        "clean, absent reads UNRECORDED or refuses by name; "
        "census 3 rows all lesson",
    "census near miss objects unnamed":
        "census_evidence gate (SYS-CENSUS-NEARMISS-UNNAMED) plus "
        "worker_research audit checklist item (2) full-source "
        "universe with count_outside and near-miss names "
        "untruncated; 3 rows since the DEC26C baseline, "
        "re-baselined at the DEC26D code-done evidence change "
        "for the audit class; census 15 rows dropped 1/lesson 14",
    "worker research census judge states unjudged dimensions":
        GATE + "; the judged_dimensions record is where judge() "
        "states its unjudged dimensions, with reason and "
        "consumer; census 3 rows all lesson",
}

os.chdir(OPS)
arch = ar.rows("review-archive.jsonl")
now = datetime.datetime.now(
    datetime.timezone(datetime.timedelta(hours=-5)))
t = now.strftime("%Y-%m-%dT%H:%M:%S-05:00")
groups = collections.defaultdict(list)
for _, r in arch:
    if isinstance(r, dict) and isinstance(r.get("repeat_key"), str) \
            and r["repeat_key"].strip():
        groups[ar.canon_key(r["repeat_key"])].append(r)
path = os.path.join("review-method", "gap-baselines.json")
d = json.load(open(path))
print("archive items", len(arch), "baseline t", t)
for key, evidence in EVIDENCE.items():
    assert ar.canon_key(key) == key, key
    n = len(groups.get(key, []))
    d[key] = {"t": t, "count_at_fix": n,
              "fix_job": "SYS-ARCHIVE-GAP-DEC26D",
              "evidence": evidence}
    print(f"baseline {key!r} count_at_fix {n}")
with open(path, "w") as f:
    json.dump(d, f, indent=1, ensure_ascii=False)
    f.write("\n")
print("baselines recorded", len(EVIDENCE))
