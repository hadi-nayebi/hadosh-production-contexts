# Review method files (SYS-REVIEW-METHOD, Hadi's yes Dec 26, 2026 00:09)

Rule text: ~/workspace/custom-skills/worker_review/SKILL.md "Review method"; builder side: worker_build "How your work is reviewed".

## ops/review-archive.jsonl — one JSON object per line, appended by the reviewer the same hour
{"t": "<ISO America/New_York>", "review": "REV-X", "job": "X", "finding": "one sentence",
 "why_archive": "which of a/b/c is absent and the evidence (consumer grep, live census)",
 "repeat_key": "worker_build rule 5" | "worker_review critical: <item>" | "new: <short>",
 "disposition": "lesson" | "job" | "dropped",
 "target": "<skill path>#<line text start>" | "<register job id>",   (lesson/job)
 "reason": "why dropping is right",                                   (dropped)
 "resolved": {"by": "<owner job id>", "t": "<ISO>", "evidence": "<verified>"}}  (job, after owner done)

A `job` target is the live owner. Owner done + no verified `resolved` record (by == target,
evidence non-empty) = dead target, as are superseded/missing owners and missing lesson paths.
repeat_key spelling variants count once (canonical: lowercase, punctuation runs = one space).

## ops/review-escapes.jsonl — a fault found after a "right way" pass
{"t": ..., "found_by": "hadi" | "<job id>", "job": "<passed job>", "review": "<passing review>",
 "fault": "one sentence", "consequence": "a|b|c", "critical_item_added": "<skill path>: <line>"}

## Report (never a Blender/draft gate): python3 review-method/archive_report.py   (cwd ops)
Default exits 0 always. `--check` exits 1 on any invalid disposition or dead target:
run it right after appending an archive row, so a dead target fails at write time.
## Baseline: python3 review-method/baseline.py [--since ISO]   -> baseline-all.json, baseline-since-dec25-noon.json
