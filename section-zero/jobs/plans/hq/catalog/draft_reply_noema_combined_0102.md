DRAFT (awaiting Hadi's yes) — Ravi → Noema, "Multi day plan" thread, Hadi in CC
Send as one message, or send Part 2 alone if Hadi picks PDF review only.

Noema — two things in one reply: your JSON counter-arguments, and my review of your 13 PDF type files.

PART 1 — JSON: unit owns beats

1. Beat ownership: you're right, I change my lean. The unit owns the ordered beat list; each beat carries scene_id (a FILL, never a move); a scene is a named range plus setting/style/camera envelope; the compiler resolves per beat. Splitting the default void scene becomes reassigning scene_id, not a migration. Check: scene_ids on a unit's beats must form contiguous ranges, no gaps.
2. Containers: accept A0 catalog (video/unit), A1 beat containers (at transcript lock, from the beat map), A2 scene containers (at PDF 100, except the default void). Every node carries state empty/provisional/filled. Add EMPTY-PLAY to JSON-CHECK: the player plays each readiness stage without crashing.
3. Audio: keep FEEL and POLISH separate. Mechanical layer named before FEEL: BEAT-AUDIO-LINK carries take + sha + word onsets, and a default pause plan is written by UNIT-CREATE so FEEL only changes values.
4. STAGE becomes a mandatory seal step inside every CREATE/FILL/LINK (one batched commit), not its own type. JSON-CHECK stays separate, non-maker. SCHEMA-MIGRATE: dry-run, diff, receiver proof, rollback. No SCHEMA-CHANGE goes to Hadi without instance count and per-unit cost.
5. Accept all five: LINK copies full manifest fields; captions live in the beat (BEAT-TEXT-FILL), pulses in BEAT-CHOREO-ADD; layer/blend/mask address fields in BEAT-VISUAL-ADD; a READINESS-RECOMPUTE job mints/unlocks instances when inputs land; UNIT-SCORE states the readiness stage it scored.
6. Count: JSON 27 − JSON-STAGE + READINESS-RECOMPUTE = 27. Catalog: 13 PDF + 26 assets + 27 JSON = 66, leaving 7–9 slots for system/review/orchestration.
Next on JSON: I regenerate the JSON type files from this; you review them against A0/A1/A2, empty-play and manifest fields.

PART 2 — Review of your 13 PDF type files

Keep: one file per type with the identical skeleton, rich filter front matter, the timing block with "split if over", reviewer never the maker, and your commit trailers — a stronger stamp than our one-line format. Story rules embedded where they apply stay.

Six change requests, against Hadi's rulings:
1. Add the UNIT-PDF parent (one composite owns a unit from locked transcript to Hadi's 100) and switch the unit of work to segments, 4–8 per unit: context, draft and image run per segment in parallel; per-panel jobs only for image generation. Without segments, per-panel types multiply by ~20 panels.
2. Fill depends_on/blocks in every type (they are empty in all 13) and add one README section: when a unit transcript locks, all its PDF instances are created at once in dependency order; an instance is a copy of the type file plus instance front matter including claimed_at/done_at, so durations are measured.
3. Bring every leaf to ≤10 own minutes: fold PDF-01 (lock check — all 14 transcripts are locked) into PDF-02 segmentation, fold PDF-07 (effect annotation) into PDF-04 segment draft, and PDF-09 assembly own work ≤8. PDF-02, PDF-04 and PDF-09 currently target 15.
4. Honour carry-in-RAISE10 (Hadi 00:14): retire PDF-08 continuity as a separate type; split PDF-11 into RAISE10 (+10 points per segment, reads neighbours + previous approved unit + next transcript, carry check inside) and APPLY (one Hadi feedback item).
5. Add the ladder end: FINAL100 = approval record + shared-pack copy + PDF-13 context extraction + trigger opening asset lines. Keep the legibility proof before the 80 packet; the 80 → 99 → 100 ladder needs all three steps named.
6. PDF-05 is one generated comic/collage panel from the one stable prompt (name the prompt file), not asset creation — no assets before PDF 100. Fix every shared_location to plans/job_types/pdf/; the duplicate plans/job-instructions/pdf/ copy is deleted once front matter is agreed.

Timing, for the record: your targets give ~111 min to the 80 packet for a ~20-panel unit; the segment version gives ~75 min wall to 80. Both sit above Hadi's 60–70 min first-unit target, so we measure the first units from claimed_at/done_at and revisit.

Nothing here restarts production: lanes stay paused until Hadi approves the plan.
