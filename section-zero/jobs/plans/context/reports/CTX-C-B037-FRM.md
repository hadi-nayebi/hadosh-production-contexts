# CTX-C-B037-FRM — cut frames + EVENTS table for B037 (split part 1 of C-B037)

Job: CTX-C-B037-FRM (row 1496). Start 12:50:22, end 12:55:40 EST 2026-12-11 (5.3 min — just over the 5-min cap; the overrun was a mis-placed edit that inserted the EVENTS block inside the SOURCES READ table, repaired in the same run; frames + table were done by ~12:54). OBSERVE-only; no scene JSON/fragment/branch/asset written.

## What was done
- 12 fresh ffmpeg frames from review-cut-2e35928.mp4, every 0.5 s over CLOCK.md cut range 244.04–249.82: 244.04, 244.54, 245.04, 245.54, 246.04, 246.54, 247.04, 247.54, 248.04, 248.54, 249.04, 249.54 — saved in plans/jobs/CTX-C-B037-FRM/cut_<t>.jpg + contact_sheet.jpg (4×3). 5 frames read full-res (245.04, 247.04, 247.54, 248.04, 249.54); all 12 read via the sheet.
- Added to B037.md: `## EVENTS` (15 rows, voice-aligned: cut voice start 243.94, live voice start 258.372, film−cut 14.33) and a fresh-frames row in `## SOURCES READ`. CLOCK and SOURCES READ already existed (added by an earlier pass); not duplicated. CONCEPTS/PROPOSED/HADI untouched — follow-up job CTX-C-B037-CTX.
- Cut-keys cross-check: plans/jobs/CTX-B037-038/cut-keys.json covers only cut 249.1–261.1 (idx23–47); idx23 agrees with the fresh 249.54 frame (houseboat at grid height at 249.1, chip [6,2,3], brown + teal arrows). All earlier B037 events come from the fresh frames, not cut-keys.

## Findings (cut vs live)
- Grid lifts 245.04–245.54, full height by ~246.04; SPEED label appears 245.54–246.04; chip 3rd slot 0→2 at 247.04–247.54, 2→3 at 247.54–248.04 (digits rust/red); brown arrow speedboat→axis grows 247.04–248.04; teal SPEED arrow grows down 248.04–249.54; houseboat drops below grid 249.10–249.54; camera fixed whole beat.
- Live matches on timing only for the SPEED label (−0.23 s) and axis onset (+0.13 s). 9 of 15 rows are ⚠ parity gaps: no grid lift, no boat float/drop, no chip changes, no brown/teal arrows in live B037 (live chip stays [6,2,0]; [6,2,3] only appears in B038 at film 267.315–267.515).
- "Reference speed" label: absent in all 12 cut frames — settles the plan_ready open question (it is genuinely not in the cut during B037), but conflicts with the glaze recipe (scene.py/production-notes.md describe one at the grid corner). Flagged in the EVENTS notes for the follow-up pass; not guessed.

## Playbook defect
- muse.edit with old_text "## HADI" matched inside a SOURCES READ table row ("(see ## HADI)") and inserted the EVENTS block mid-table. Fix: anchor edits on a unique longer string (heading + following line), never a bare heading that also appears in table text.

STATS new_items=15 sourced_items=15 events_added=15 gaps_closed=1 duplicates=0 playbook_defects=1 json_writes=0 plan_ready=no

CLAIMS:
1. Grid lifts off the tray between cut 245.04 and 245.54 — src: plans/jobs/CTX-C-B037-FRM/cut_245.04.jpg (grid flat on tray) and cut_245.54.jpg (lifted plane + floating boats).
2. SPEED label absent at cut 245.54, present at cut 246.04 — src: plans/jobs/CTX-C-B037-FRM/cut_245.54.jpg and cut_246.04.jpg (contact_sheet.jpg row 1 col 4 / row 2 col 1).
3. Chip 3rd slot is [6,2,0] at cut 247.04 and [6,2,2] at cut 247.54 — src: plans/jobs/CTX-C-B037-FRM/cut_247.04.jpg and cut_247.54.jpg.
4. Chip 3rd slot is [6,2,3] at cut 248.04 and the brown arrow is full length by then — src: plans/jobs/CTX-C-B037-FRM/cut_248.04.jpg.
5. Houseboat is below the grid plane at cut 249.54 — src: plans/jobs/CTX-C-B037-FRM/cut_249.54.jpg (and cut-keys.json idx23 cut 249.1: houseboat still at grid height).
