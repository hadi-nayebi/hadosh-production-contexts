---
id: N-417
row: DOC-DRIVE-SEARCH
beat: ALL
family: DOC
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:36 EST"
attempts: 1
report: JOB-doc-drive-search-n417.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 3}
start: "17:33"
end: "17:36"
branch: muse/sz-jobs
plan_ready: no
---

# N-417 DOC Drive source search plan — 7 missing packages (read-only grep/read, no code run, no Drive search executed in this job)

ARC: ALL — search plan only; no beat/picture/voice claimed, no package claimed located. Inputs: JOB-doc-source-inventory-n408.md (0/7 located: flower/, workshop/, pair/, comment/, grounded/, five/, continuity/; local assets-intake has only oned/computer/glaze), JOB-doc-skip-inventory-n375.md (beats blocked per package + expected contents), JOB-sync-tarballs-n188.md (precedent: Drive Section Zero folder → `<pkg>.tar.gz` + byte size + sha256), JOB-resource-inventory-n172.md (Drive folder IDs below). Max 3 claims:

1. **Exact queries — run all 5 per package (35 queries), global Drive scope first, then folder-scoped repeats only for hits/ambiguity.** For each `<pkg>` in `flower, workshop, pair, comment, grounded, five, continuity`:
   - Q1 archive: `name = '<pkg>.tar.gz' or name = '<pkg>.zip' or name = '<pkg>.tar'`
   - Q2 name: `name contains '<pkg>'` (catches `<pkg>-source.zip`, `Workshop-…` style names; every hit must be listed, not cherry-picked)
   - Q3 folder: `name = '<pkg>' and mimeType = 'application/vnd.google-apps.folder'`
   - Q4 anchor file (package-specific, from N-375/N-408 expected contents): flower → `name = 'flower.py' or name = 'vessels.json' or name = 'checkpoint38'`; workshop → `name = 'ending.py'`; pair → `name = 'beat41.py'`; comment → `name contains 'comment' and (name contains '87' or name contains '88' or name contains '89')`; grounded → `name contains 'voice8' or name contains 'voice9'` scoped by Q2 hits; five → `name = '092.wav'`; continuity → `name = 'story.py' or name = 'timeline.json' or name = 'wood.wav'`
   - Q5 full-text fallback only if Q1–Q4 all zero: `fullText contains 'assets-intake/<pkg>'` (catches HQ/brief docs naming a path/id not yet in N-408's local grep)
   Known false positive to pre-exclude with reason recorded: `Workshop-glaze-source.zip` id `1KegSRUQGzbfSZ4ZGclpI-VZHA4Dx1vP3` (N-172:40, glaze, superseded by N-188) — a `workshop` Q2 hit that is NOT workshop/.

2. **Exact folders to check — list children of each, in this order, recording folder id + child count + any `<pkg>`-named child.** From N-172 Drive studio row: `Section Zero` `1H7WcTWvJmE_EzMvZiAQPz2TcbNFoERqa` (where oned/computer/glaze tarballs landed per N-188 — check first), `working` `1uXbAfotBjZzkuk0Z75pWkmcpOViMZFdC`, `renders` `1ZZpPUVvfnJNOrjnEygwdf2fC0G36shyr`, `review-clips` `1eyDlvlU6CK5wFUiGTHoGf5u2XzknivUj`, `hq` `1VlWgwfX2ECY0QOWWNggMv0hZlvNi4sVj`, `brief` `1Rdby9kNCsd71VLejiDKZ6pCeqZViwjH_`; plus parent `Hadosh Studio - Muse` (id not in N-172 — resolve via Section Zero's parents, record it) and one `sharedWithMe = true` sweep via Q1/Q2 (Ravi may have shared without filing under Section Zero). Trash excluded (`trashed = false` on every query); if a package is found only in trash, record as FAIL-trashed, do not restore without Ravi.

3. **Evidence needed to close each package — PASS/FAIL per package, no partial credit, reviewer ≠ owner.** Per query: exact query string, timestamp (EST), result count. Per hit: file id, name, mimeType, size bytes, modifiedTime, parents (full path resolved), md5Checksum if Drive returns one. PASS=located only if (a) archive/folder found AND (b) its contents list (archive listing or folder children) contains ≥1 Q4 anchor for that package — a same-named empty/unrelated folder is FAIL-wrong-content, listed with its id. FAIL=not found only after Q1–Q5 zero (or only pre-excluded false positives) AND all 7 folder listings checked — that closes the Drive question N-408 left open ("Ravi machine/Drive contents were not searched") and forces the N-404 fork: Ravi uploads tarballs with size+sha256 as in N-188, or packages reclassify to authoring/ratification. Ambiguous duplicates (≥2 plausible hits): list all ids/sizes/dates, pick none, escalate to Ravi — never sync on a guess. This plan itself locates nothing: gaps_closed=0, plan_ready=no, json_writes=0; execution is a separate ≤5min job per package batch, and sync ranking stays blocked until ≥1 PASS.

Gaps: Drive search not executed in this read-only plan job; all 7 packages still unlocated. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-417,ALL,DOC,17:33,17:36,3,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
