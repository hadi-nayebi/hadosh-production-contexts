# REV-PHONE-WATCH deep review r3 — Ravi, 2026-12-15
type: REV-PHONE-WATCH v3 (Noema; n-1802 queueP9) · method: whole type + r2 read; every deliverable check run verbatim with tokens substituted in ~/workspace/scratch/tldr1312-f/ (run.py, results.txt)

## r2 change lines vs v3
DONE: defects array required (empty only on pass, each defect timestamp_s/kind/note/standard_id), real ISO timestamp format, live_sha provenance pinned from UNIT-SCORE source build on live_branch and re-verified at seal, watcher_run checked against maker_run in the deliverable, role/default_lane reviewer agree, subgroup playback, fail repairs confirmed via jobs.py children, phone_width_px/min_caption_px/unit_duration_s mint tokens, target_files mint rule, duration-aware estimate re-bucketing in section 1. Residuals below.

step 1: claim via jobs.py claim --by <watcher_run>, refusing watcher_run == maker_run or live_branch head != live_sha — the independence this type exists for is now checked in step and deliverable.
step 2: watch the whole unit at phone_width_px recording caption_min_px, duration_watched_s and timestamped defects, minting fix children on fail — criteria are minted tokens, but no mint bound stops phone_width_px being a desktop width, so "phone" is only as honest as the minter.
step 3: re-verify live_branch head still equals live_sha before seal, five-word hq note, readback at new remote head — stale-build verdicts now HELD instead of sealing, though readback has no named command.

deliverable 1: verdict jq + repairs children check — good pass exit 0; timestamp "x" exit 1, pass-with-defect exit 1, short watch exit 1, caption below minimum on pass exit 1, desktop width against minted 390 exit 1, fail with fake repair exit 1, fail without repairs exit 1, defect timestamp beyond duration exit 1, all run; planted-fail: a pass record timestamped 2099-01-01T00:00:00Z exits 0, and a fail defect citing invented standard_id Z9 is refused only by the fake-repair children check, not by the standard pattern — timestamp plausibility and standard existence are unchecked, and the watch itself remains self-asserted (reviewer spot-watch is the cover).
deliverable 2: hq_note 5-word grep — good note exit 0, "x" exit 1, run; planted-fail: "x: a b c d e" exits 0, bound to neither instance_id nor verdict.

standards: visual V5 lettering legibility and V6 background/void state govern what the watcher judges at phone width, audio A2 pauses as JSON values and A4 loudness/peak machine gates frame the audio feel; defect standard_id cites an id per defect but the pattern ^[A-Z][0-9]+$ accepts ids in no injected group.
deps: UNIT-SCORE DONE at sha produces the scored unit and the source build from which live_sha is pinned; fail repairs are children of this instance, so the fail verdict now has a routed consumer.

## Four lenses
category: atomic reviewer, subgroup playback; but section 6 hardcodes "Kill at 20 min" while section 1 re-buckets estimate/kill from unit_duration_s (bucket up to 60, kill 2x), so a legitimately long watch is killed at 20 against its own mint rule.
video-agnostic: clean; width, caption and duration are mint tokens, no video names or walkthrough context remain.
compartment: unit is right for one unit watch; verdict file is a mint fill inside target_files.
information flow: review label right; live_sha enters pinned and is re-verified at seal, fail exits to confirmed repair children — both ends now routed.

verdict: change
change: section 6 kill line follows the minted bucket (kill_at_minutes = 2x bucket from section 1) instead of hardcoded 20 min, so long-unit watches are not killed against their mint rule
change: bound phone_width_px at mint to a phone range (or a standards value) so a desktop-width watch cannot be minted as a phone watch, and validate defect standard_id against the injected visual/audio ids instead of ^[A-Z][0-9]+$
change: hq note bound to <instance_id> and verdict (container_checks note --instance with keys), refusing "x: a b c d e"; timestamp not in the future
