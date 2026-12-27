#!/usr/bin/env python3
"""Census for SYS-UNSEEN-SPELLINGS-GAP-2: unseen-spellings archive
rows (total / since the 08:52:19 Dec 26 baseline), done reviews and
how many carry spelling_shape_evidence, review_verdicts carriers by
type. Run from OPS."""
import collections, json, os

OPS = os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops")
rows = [json.loads(l) for l in open(os.path.join(OPS, "review-archive.jsonl"))]
unseen = [r for r in rows
          if r.get("repeat_key") == "worker_review critical: unseen spellings"]
since = [r for r in unseen if r.get("t", "") > "2026-12-26T08:52:19-05:00"]
print(f"unseen spellings rows total {len(unseen)} since baseline {len(since)}")
for r in since:
    print(f"  since {r['t']} {r['review']}")
jobs = json.load(open(os.path.join(OPS, "jobs.json")))["jobs"]
done_reviews = [j for j in jobs
                if j.get("type") == "review" and j.get("status") == "done"]
with_ev = [j for j in done_reviews if "spelling_shape_evidence" in j]
print(f"done reviews {len(done_reviews)} "
      f"with spelling_shape_evidence {len(with_ev)}")
print("review_verdicts carriers by type "
      f"{dict(collections.Counter(j.get('type') for j in jobs if j.get('review_verdicts')))}")
print("method_verdict carriers by type "
      f"{dict(collections.Counter(j.get('type') for j in jobs if j.get('method_verdict')))}")
print("CENSUS PASS")
