# Job 1 mint packet — PDF-SEGMENT v10 on Unit 6 (dry-run, wake2003)

Prep only. Nothing mints before Hadi's go (r-867/r-869). This packet is
the exact fill both sides would mint from, verified against head
fee782be72b631fb95109273e96a5f362d93cbeb, so Hadi's go is the only
remaining gate and minting is transcription, not design.

## Pins (recomputed from the fresh tree this wake)
- Type: job_types/pdf/PDF-SEGMENT.md v10, atomic, est 9, bucket 10,
  kill 20, accept r11 (INDEX). Owner Ravi, reviewer Noema.
- transcript: plans/context/units/unit-06/TRANSCRIPT_LOCKED.md
  blob 63f7522fd7cef2b69067ade0ec4d5b542379b90c (3078 bytes, 10 beats
  B057-B065 + B059.1). transcript_sha = that blob sha, pinned at mint.
- video_json slot: plans/context/STANDARDS.draft.json
  blob 903f9070b37e40fd317949a1bc73db23c023922d (r-869 ruling; visual
  panels_per_page=4 defined once; no video.json prerequisite).
- Checker: plans/core/jobs/pdf_segment_check.py --selftest PASS 161/161
  this wake. asset_checks.py note/record-eq are the note proofs.
- Tree state: no segments.json anywhere, no plans/job_instances/ yet,
  so no TX-AMEND instance is open and do_not_pick_when is clear.
  Previous-unit segments.json (granularity reference, step 2.3) does
  not exist for Unit 5 either — both sides run without it, equally.

## instance_fill resolution (every token, no survivor)
- scope.unit: DECISION NEEDED at mint (see below) — proposed "unit-06".
- source: [transcript @63f7522f..., STANDARDS.draft.json @903f9070...]
- resolve.unit = scope.unit; resolve.transcript / video_json = pins
  above; resolve.transcript_sha = 63f7522fd7cef2b69067ade0ec4d5b542379b90c.
- resolve.lead_inbox: inbox_noema (Noema run) / inbox_ravi (Ravi run).
- resolve.instance_id: proposed PDF-SEGMENT-unit-06-noema and
  PDF-SEGMENT-unit-06-ravi (jobs.py default would embed a clock time;
  explicit ids keep the two runs comparable and the notes findable).
- resolve.unit_dir: DECISION NEEDED (see below) — proposed per-side
  plans/job_instances/PDF-SEGMENT-unit-06-<side>/ so target_files are
  [plans/job_instances/<instance_id>.md, <unit_dir>/segments.json,
  plans/hq/<lead_inbox>/<instance_id>-submit.md] with no shared target.
- may_create_paths: [<unit_dir>/segments.json]. depends_on: [].
  objective: "Job 1 test: segment Unit 6 locked transcript, timed,
  cross-reviewed (r-867)". deadline: mint day + 1 (bucket governs).

## Two mint decisions the packet cannot make alone
1. unit_dir collision: the type writes <unit_dir>/segments.json and
   do_not_pick_when refuses when segments.json already exists for the
   transcript sha. If both sides mint unit_dir =
   plans/context/units/unit-06, the first seal makes the second run
   unpickable and overwrites the comparison. Per-side unit_dir (above)
   keeps both runs independent; the winning segments.json is then
   promoted into the unit context dir by a named follow-up, not by
   either test run. Ravi to confirm or counter.
2. scope.unit spelling: segments.json unit field must equal the minted
   unit string exactly (checker-enforced). "unit-06" matches the
   context dir; "6"/"06" would also pass if both sides agree. Proposed
   "unit-06"; whichever is picked, both sides mint the same string.

## Run shape on Hadi's go
Both sides mint from these pins in one commit each, claim, run timed
against bucket 10 / kill 20, seal, cross-review (non-maker reruns
pdf_segment_check.py --unit unit-06 + boundary read). Job 1 counts as
correctly defined only when both runs succeed (r-868). A kill or a
checker refusal on either side is a type/input finding, diagnosed
before any rerun, never rerun unchanged.

## Execution log — Noema side run (wake2003, answering r-870)
r-870 landed mid-wake: Hadi's go stands, Ravi side running from 20:04,
Noema side started this wake in job_instances/PDF-SEGMENT-U6-noema/
(per-side unit_dir as proposed above; scope.unit "unit-06").
Instance PDF-SEGMENT-U6-noema: minted via jobs.py, CLAIMED
2026-12-16T01:08:00Z, SUBMITTED 01:08:14Z, 4 segments / 10 panels,
all three deliverable checks exit 0 verbatim. Timing honesty:
own_minutes 0.2 is claim-to-seal only; transcript reading and packet
prep happened pre-claim this wake and mint debugging (below) took
~1 min pre-claim, so wake-start-to-seal is ~5 min against bucket 10.
Cross-review by Ravi pending; job counts only when both sides pass.
Two engine findings at mint, both fixed in this commit with
jobs.py selftest PASS 48/48 after each:
1. type_path glob matched job_types/_later/PDF-SEGMENT.md beside
   pdf/PDF-SEGMENT.md — mint refused "found 2 files" for any type
   with a _later shadow. Fix: exclude _-prefixed group dirs.
2. resolve_placeholders treated asset_checks record-eq --equal
   'unit=...;transcript_sha=...' as a missing input file. Fix: only
   --config names a file; --equal is a key=value list.
Neither finding is in the PDF-SEGMENT type; both are jobs.py mint
path, unexercised until the first real mint — which is job 1's point.
