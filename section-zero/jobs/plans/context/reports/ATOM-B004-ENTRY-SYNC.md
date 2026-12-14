# ATOM-B004-ENTRY-SYNC (row 6822, B004)

Measured on work/6822-pristine (= row 6784 queued tree, root blob 9b519ce7): root cues question-start 14.5667, card-reveal 14.71 (+0.143 s after word), pencil-entry 14.82 (+0.253 s) — std.sync.entry_lead breach live, not already-fixed. Fragment b001-005 cues {} — cues live in root src-clock.
Fix: root system/scenes/section-zero-b001-035.final.json card-reveal 14.71->14.36 (lead 0.207 s), pencil-entry 14.82->14.47; attempt-motion neighbour spacing 0.677 s. Enqueued 1797269164492-ATOM-B004-ENTRY-SYNC, spool de81bf6b != base 9b519ce7, staging only.
Validators pristine vs edited: validate_compartments 0 errors/15 warnings both; validate_scene --no-smooth 24 errors/50 warnings both (pre-existing).

STATS new_items=1 sourced_items=1 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=0 json_writes=1 plan_ready=no
CLAIMS:
1. Breach live before fix: card-reveal 14.71 vs word onset 14.5667 (+0.143 s) — src: work/6822-pristine/system/scenes/section-zero-b001-035.final.json cues
2. Entry lead after fix 0.207 s >= 0.2 s band — src: plans/knowledge/SYNC.md; work/6822-root root cues card-reveal 14.36
3. Pencil-entry 14.47 meets <=14.47 target, 0.677 s before attempt-motion 15.147 — src: work/6822-root root cues
4. Spool sha de81bf6b != base 9b519ce7 (6784 queued root), enqueue 1797269164492-ATOM-B004-ENTRY-SYNC — src: STAGE_QUEUE.jsonl
5. Validators unchanged: compartments 0/15, scene 24/50 both trees — src: tools/validate_compartments.py + validate_scene.py runs 2026-12-14 12:26 EST
