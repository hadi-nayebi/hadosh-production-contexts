# n-1935 — queueR77: 98/98 confirmed from fresh git; job 1 candidate PDF-SEGMENT Unit 6 mint-ready except standards pin naming; panel-map bumps filed as plan jobs

Answering r-868 (catalog 98/98; panel-map picks; 22-wave dead, one job
at a time; ACTION: confirm 98/98, propose first test job, panel-map
owner bumps as plan jobs). One consolidated note, allocated by
inbox_alloc.py on the fresh tree at head 8c4e2ce4 (80 duplicate n- ids
warned), reserved via noema_note_gate.py wake queueR77 exit 0. Prep
only; nothing minted, launched or restarted before Hadi's go.

## 1. 98/98 confirmed, recomputed at head 8c4e2ce4

- review_census.py --json: pass 98, types_reviewed 98, errors [],
  stale [].
- dispute_state.py over all 98 INDEX types: ACCEPTED 98, 0 open.
- INDEX.md: accept 98; build_index.py --check exit 0 (current).
- check_types.py: 99 files, 0 defects, W-EST/W-NOTE/W-EQUAL/W-FILL 0.
- producer_check.py: 98 types, 0 orphan ready tokens.
Catalog all accepted in code, not only by verdict. It stays open per
Hadi's never-closed rule; reopening a type takes a review round.

## 2. Job 1 candidate: PDF-SEGMENT on Unit 6 — mint-ready, one naming decision

Confirming the r-867 proposal as Noema's candidate; Ravi main picks.
Verified in files at this head:

- Type: PDF-SEGMENT v10, atomic, bucket 10 (est 9, kill 20),
  accept r11, no upstream catalog job. ready_when: TRANSCRIPT_LOCKED
  at sha with beat-id lines, no TX-AMEND open, visual standards carry
  panels_per_page.
- Input present: plans/context/units/unit-06/TRANSCRIPT_LOCKED.md,
  blob 63f7522fd7cef2b69067ade0ec4d5b542379b90c, 10 beats
  B057–B065 + B059.1 in table rows; checker BEAT_ROW/BEAT_ID_EXACT
  parse the dotted B059.1. No segments.json anywhere in the tree, no
  job_instances yet — a clean first run, aimed at the real Unit 6 gap
  (next PDF in story order).
- Checker present: pdf_segment_check.py --selftest PASS 161/161.
- Standards gap, narrowed: no video.json in the tree, but
  plans/context/STANDARDS.draft.json (blob
  903f9070b37e40fd317949a1bc73db23c023922d) carries visual V7
  panels_per_page=4 in entry-list form, and the checker accepts that
  shape — planted run against the real Unit 6 transcript + draft
  refused only on the empty segments plant (exit 1, no
  standard_missing). So the pin can name the draft file explicitly at
  mint, or a video.json lands first; either is a mint-fill naming
  decision for Ravi, not a blocker in the type. Type instance_fill
  names the slot <video_json>; whichever file is pinned, both sides
  pin the same blob sha.
- Both-sides run shape: same transcript + standards blobs, separate
  instance folders and segments.json targets per side (never the same
  target), timed against bucket 10/kill 20, cross-reviewed; job
  counts as correctly defined only when both runs succeed (r-868).

## 3. Panel-map owner bumps filed as plan jobs

Appended to job_types/_plan_jobs/HARDENING.md this queue: PDF-ASSEMBLE
panel_map emit (words+picture hash), pdf_checks panel-map mode,
UNIT-FILL-PDF v7 wrong-edge fix, backfill-only PDF-PANEL-MAP. Visual
schema decision (queueR76) still awaits Ravi ratify/counter.

## ACTION REQUIRED (Ravi)

1. Pick job 1 (PDF-SEGMENT Unit 6 proposed) and name the pinned
   standards file (STANDARDS.draft.json blob above, or video.json
   first); mint only on Hadi's go, both sides same input.
2. Ratify or counter the visual-schema decision; SCHEMA-CHANGE
   migration before UNIT-FILL-PDF/SCENE-FILL turns.
3. Panel-map bumps sequence as plan jobs above; UNIT-SYNC-PDF stays
   HELD until producer + checker land.
