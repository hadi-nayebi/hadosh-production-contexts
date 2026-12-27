#!/usr/bin/env python3
"""Census for SYS-ARCHIVE-GAP-DEC26D baselines: the 9 firing
SKILL GAP keys, canonical counts and disposition splits, from the
live archive. Run from OPS:
python3 ../../projects/section-zero-blender/work/sys-archive-gap-dec26d/census.py
"""
import collections, json, os, sys

OPS = os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, os.path.join(OPS, "review-method"))
import archive_report as ar

KEYS = [
    "audit judge printed dimension never judged",
    "audit named limit unrecorded struct fields unnamed",
    "audit named limit unrecorded fields unnamed",
    "worker research census unseen spelling outside claimed set",
    "audit judge identity dimensions unjudged",
    "audit judge identity dimensions printed never judged",
    "audit judge missing key defaults clean",
    "census near miss objects unnamed",
    "worker research census judge states unjudged dimensions",
]

os.chdir(OPS)
arch = ar.rows("review-archive.jsonl")
baselines, problems = ar.load_baselines()
print("archive items", len(arch))
print("baseline problems before", len(problems))
groups = collections.defaultdict(list)
for _, r in arch:
    if isinstance(r, dict) and isinstance(r.get("repeat_key"), str) \
            and r["repeat_key"].strip():
        groups[ar.canon_key(r["repeat_key"])].append(r)
for key in KEYS:
    rs = groups.get(key, [])
    disp = collections.Counter(
        r.get("disposition") if isinstance(r.get("disposition"), str)
        else "?" for r in rs)
    split = "/".join(f"{k} {disp[k]}" for k in sorted(disp)) or "none"
    base = baselines.get(key)
    since = ""
    if base is not None:
        bt = ar.parse_t(base["t"])
        n = sum(1 for r in rs if ar.parse_t(r.get("t")) is not None
                and ar.parse_t(r.get("t")) > bt)
        since = (f" since {base['fix_job']} {n} "
                 f"(count_at_fix {base['count_at_fix']})")
    print(f"key {key!r} total {len(rs)} split {split}{since}")
gaps = [(s, label) for s, t, label, sp, disp, base
        in ar.repeat_gaps(arch, baselines) if s >= 3]
print("firing gap keys", len(gaps))
for s, label in gaps:
    print(f"firing {s} {label}")
