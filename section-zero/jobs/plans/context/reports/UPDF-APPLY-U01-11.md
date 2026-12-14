# UPDF-APPLY-U01-11 (row 7188, B007)

Measured on work/7188-pristine (= work/6822-pristine copy; b006-010 blob c4c4ff60 = stage state.json rem blob at head b7b3f19f, queue empty): B007 narration_source line 88 still said "final take B007_voice_language-models.wav (Hadi approved 2026-12-10 12:09)" while the played clip src is assets/audio/voice/placeholder-ravi/B007_ravi.wav — not already-fixed.
Fix: system/scenes/section-zero/b006-010.json line 88 narration_source -> "Ravi placeholder B007_ravi.wav (Hadi revert 2026-12-11 02:35; plays until the clone take)". Enqueued 1797271185682-UPDF-APPLY-U01-11 --root work/7188-root --base-from work/7188-pristine, spool 22dded00 != base c4c4ff60, staging muse/sz-next only, never live.
Validators pristine vs edited: validate_compartments 0 errors/15 warnings both; validate_scene --no-smooth 24 errors/50 warnings both (pre-existing, unchanged).

STATS new_items=1 sourced_items=1 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=0 json_writes=1 plan_ready=no
CLAIMS:
1. Mismatch live before fix: narration_source named rejected B007_voice_language-models.wav, played src B007_ravi.wav — src: work/7188-pristine/system/scenes/section-zero/b006-010.json:88 + clip src line 5562
2. After fix narration_source names B007_ravi.wav + Hadi revert 2026-12-11 02:35, "final take B007_voice" grep count 0 — src: work/7188-root/system/scenes/section-zero/b006-010.json:88
3. Spool sha 22dded00 != base c4c4ff60, enqueue 1797271185682-UPDF-APPLY-U01-11 — src: STAGE_QUEUE.jsonl
4. Validators unchanged: compartments 0/15, scene 24/50 both trees — src: tools/validate_compartments.py + validate_scene.py runs 2026-12-14 12:59 EST
