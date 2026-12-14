# UPDF-APPLY-U01-14 (row 7194, B006-B009)

ALREADY-FIXED measured, no enqueue (a no-op spool would be fake landing). Current staging tree work/7188-root: b006-010 blob 22dded00 = stage state.json rem blob at head 78bae243, queue 0 rechecked 2026-12-14 13:06 EST.
Compartments contiguous: B005 src [16.267,20.3] -> B006 [20.3,23.565] -> B007 [23.565,33.478] -> B008 [33.478,38.578] -> B009 [38.578,46.112]. Beat-local speech onsets inside their beats: voice-006 at 0.07, voice-07 at 0.11, voice-09 at 0.2037 (head trims by row34693), so ?t=B006/B007/B009 no longer lands inside the first word. Literal old-form start moves not applied; they would move picture boundaries for no audio gain.
Validators on work/7188-root/system/scenes/section-zero-b001-035.final.json: validate_compartments 0 errors/15 warnings; validate_scene --no-smooth 24 errors/50 warnings (pre-existing, same as row 7188 pristine vs edited).

STATS new_items=0 sourced_items=3 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. b006-010 blob 22dded00 equals stage rem at head 78bae243, queue 0 — src: stage state.json + local blob hash 2026-12-14 13:06 EST
2. B006/B007/B009 onsets 0.07/0.11/0.2037 beat-local, windows contiguous — src: work/7188-root/system/scenes/section-zero/b001-005.json (voice-006) + b006-010.json (beats, voice-07, voice-09)
3. Validators: compartments 0/15, scene 24/50 pre-existing — src: tools/validate_compartments.py + validate_scene.py runs 2026-12-14 13:06 EST
