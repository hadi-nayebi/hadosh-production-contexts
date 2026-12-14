# UPDF-APPLY-U01-12 (row 7190, B007)

Measured on work/7190-pristine (root JSON blob 69d4a9d9 = stage state.json rem at head 78bae243, queue empty): assets/voice-07-take/note line 7852 still said "B007 line, FINAL take … built on the transformer that researchers at Google introduced" — not already-fixed; no entry with asset=voice-07-take in system/scenes (only previous: history refs).
Fix: system/scenes/section-zero-b001-035.final.json line 7852 note -> "SUPERSEDED 2026-12-11 02:35 by Hadi's revert; not played; kept as history" (asset file and hash untouched). Enqueued 1797271588476-UPDF-APPLY-U01-12 --root work/7190-root --base-from work/7190-pristine --author ravi, spool 73a4f39f != base 69d4a9d9, staging muse/sz-next only, never live.
Validators pristine vs edited identical: validate_compartments 0 errors/15 warnings both; validate_scene --no-smooth 24 errors/50 warnings both (pre-existing, unchanged).

STATS new_items=1 sourced_items=1 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=0 json_writes=1 plan_ready=no
CLAIMS:
1. Mismatch live before fix: voice-07-take note said FINAL take with rejected transformer/Google wording — src: work/7190-pristine/system/scenes/section-zero-b001-035.final.json:7852
2. After fix note is SUPERSEDED 2026-12-11 02:35, "FINAL take" absent from note, no asset=voice-07-take entry — src: work/7190-root/system/scenes/section-zero-b001-035.final.json:7852 + scenes scan
3. Spool sha 73a4f39f != base 69d4a9d9, enqueue 1797271588476-UPDF-APPLY-U01-12, spool note re-verified — src: STAGE_QUEUE.jsonl + spool file
4. Validators unchanged: compartments 0/15, scene 24/50 both trees — src: tools/validate_compartments.py + validate_scene.py runs 2026-12-14 13:06 EST
